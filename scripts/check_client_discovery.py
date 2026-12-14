"""Check native skill discovery without sending a model prompt."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TIMEOUT = 15


async def receive(
    stdout: asyncio.StreamReader,
    key: str,
    expected: int | str,
) -> dict:
    while line := await stdout.readline():
        payload = json.loads(line)
        event = payload.get("response", {}) if key == "request_id" else payload
        if event.get(key) == expected:
            return event
    raise ValueError(f"Client closed before replying to {key} {expected}")


async def send(stdin: asyncio.StreamWriter, message: dict) -> None:
    stdin.write((json.dumps(message) + "\n").encode())
    await stdin.drain()


async def discover(
    client: str, binary: str, project: Path, environment: dict[str, str]
) -> dict[str, str]:
    if client == "codex":
        trust = f'projects.{json.dumps(str(project))}.trust_level="trusted"'
        argv = [binary, "app-server", "-c", trust, "-c", "analytics.enabled=false"]
    else:
        argv = [
            binary,
            "--print",
            "--verbose",
            "--input-format",
            "stream-json",
            "--output-format",
            "stream-json",
            "--strict-mcp-config",
        ]
    process = await asyncio.create_subprocess_exec(
        *argv,
        cwd=project,
        env=environment,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
        limit=1_000_000,
    )
    assert process.stdin is not None and process.stdout is not None
    try:
        async with asyncio.timeout(TIMEOUT):
            if client == "codex":
                await send(
                    process.stdin,
                    {
                        "id": 1,
                        "method": "initialize",
                        "params": {
                            "clientInfo": {"name": "aii_skills_validation", "version": "1.0.0"}
                        },
                    },
                )
                initialization = await receive(process.stdout, "id", 1)
                if "result" not in initialization:
                    raise ValueError("Codex initialize did not succeed")
                await send(process.stdin, {"method": "initialized"})
                await send(
                    process.stdin,
                    {
                        "id": 2,
                        "method": "skills/list",
                        "params": {"cwds": [str(project)], "forceReload": True},
                    },
                )
                reply = await receive(process.stdout, "id", 2)
                if "result" not in reply:
                    raise ValueError("Codex skills/list did not succeed")
                entries = reply["result"]["data"]
                if len(entries) != 1 or entries[0]["errors"]:
                    raise ValueError(
                        "Codex reported discovery errors or an unexpected project count"
                    )
                return {
                    row["name"]: row["description"]
                    for row in entries[0]["skills"]
                    if row["enabled"]
                    and row["scope"] == "repo"
                    and Path(row["path"]).is_relative_to(project / ".agents/skills")
                }

            await send(
                process.stdin,
                {
                    "type": "control_request",
                    "request_id": "aii-discovery",
                    "request": {"subtype": "initialize", "hooks": {}},
                },
            )
            reply = await receive(process.stdout, "request_id", "aii-discovery")
            if reply.get("subtype") != "success":
                raise ValueError("Claude Code initialize did not succeed")
            return {
                row["name"]: row["description"].removesuffix(" (project)")
                for row in reply["response"]["commands"]
                if row.get("descriptionEnding") == " (project)"
            }
    finally:
        process.stdin.close()
        try:
            await asyncio.wait_for(process.wait(), timeout=2)
        except TimeoutError:
            process.kill()
            await process.wait()


def extract_bundles(archives: tuple[Path, ...], project: Path) -> None:
    """Combine independently staged skill archives, allowing identical prerequisites."""
    for archive in archives:
        with zipfile.ZipFile(archive) as package:
            for member in package.infolist():
                path = Path(member.filename)
                if path.is_absolute() or ".." in path.parts or member.is_dir():
                    raise ValueError(f"Unexpected skill archive member: {member.filename}")
                destination = project / path
                contents = package.read(member)
                if destination.is_file() and destination.read_bytes() != contents:
                    raise ValueError(f"Release archives disagree on {member.filename}")
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(contents)


def check_client(client: str, binary: str, project: Path, archives: tuple[Path, ...] = ()) -> dict:
    project.mkdir()
    environment = {"PATH": os.environ["PATH"]}
    subprocess.run(["git", "init", "-q", str(project)], env=environment, check=True)
    if client == "codex":
        codex_config = project.parent / "codex-config"
        codex_config.mkdir()
        environment["CODEX_HOME"] = str(codex_config)
    elif client == "claude":
        environment.update(
            {
                "CLAUDE_CONFIG_DIR": str(project.parent / "claude-config"),
                "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
            }
        )
    version = subprocess.check_output(
        [binary, "--version"], cwd=project, env=environment, text=True, timeout=TIMEOUT
    ).strip()

    source_environment = {**environment, "PYTHONPATH": str(ROOT / "src")}
    cli = [sys.executable, "-m", "aii_skills"]
    rows = json.loads(
        subprocess.check_output(
            [*cli, "list", "--json"], cwd=ROOT, env=source_environment, text=True, timeout=TIMEOUT
        )
    )
    expected = {row["id"]: row["description"] for row in rows}
    if archives:
        extract_bundles(archives, project)
    else:
        packs = sorted({row["pack"] for row in rows})
        pack_flags = [part for pack in packs for part in ("--pack", pack)]
        subprocess.run(
            [*cli, "export", "--target", client, "--out", str(project), *pack_flags],
            cwd=ROOT,
            env=source_environment,
            stdout=subprocess.DEVNULL,
            check=True,
            timeout=TIMEOUT,
        )
    folder = ".agents" if client == "codex" else ".claude"
    exported = {path.parent.name for path in (project / folder / "skills").glob("*/SKILL.md")}
    if exported != expected.keys():
        raise ValueError(f"{client}: exported skill names differ from the catalog")

    observed = asyncio.run(discover(client, binary, project, environment))
    if observed != expected:
        missing = sorted(expected.keys() - observed.keys())
        extra = sorted(observed.keys() - expected.keys())
        mismatched = sorted(
            name for name in expected.keys() & observed.keys() if expected[name] != observed[name]
        )
        raise ValueError(
            f"{client}: missing {missing}, extra {extra}, different descriptions {mismatched}"
        )
    return {
        "client": client,
        "version": version,
        "skills": sorted(observed),
        "count": len(observed),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", help="path to Codex CLI", default=shutil.which("codex"))
    parser.add_argument("--claude", help="path to Claude Code CLI", default=shutil.which("claude"))
    args = parser.parse_args()
    clients = [(name, binary) for name, binary in vars(args).items() if binary]
    if not clients:
        parser.error("no supported client found")
    try:
        with tempfile.TemporaryDirectory(prefix="aii-client-discovery-") as temporary:
            root = Path(temporary).resolve()
            results = [check_client(name, binary, root / name) for name, binary in clients]
    except (OSError, ValueError, KeyError, TimeoutError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Client discovery check failed: {error}\n")
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
