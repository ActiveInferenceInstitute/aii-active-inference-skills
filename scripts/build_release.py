"""Build, validate, and checksum the first-party distribution artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile
from pathlib import Path

from check_client_discovery import check_client
from render_manuscript import load_manuscript

from aii_skills.catalog import Catalog
from aii_skills.export import TARGETS

ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = ROOT / "dist/manuscript"


def run(*args: str, cwd: Path = ROOT, capture: bool = False) -> str:
    result = subprocess.run(args, cwd=cwd, check=True, text=True, capture_output=capture)
    return result.stdout.strip() if capture else ""


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def archive(source: Path, destination: Path) -> None:
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as release:
        for path in sorted(source.rglob("*")):
            if path.is_symlink():
                raise ValueError(f"Unexpected symlink in release content: {path}")
            if path.is_file():
                entry = zipfile.ZipInfo(path.relative_to(source).as_posix())
                entry.external_attr = 0o100644 << 16
                release.writestr(entry, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(destination) as release:
        if release.testzip():
            raise ValueError(f"Invalid ZIP: {destination}")


def verify_manuscript(version: str, revision: str) -> None:
    receipt_path = MANUSCRIPT / "render-receipt.json"
    receipt = json.loads(receipt_path.read_bytes())
    current = load_manuscript()
    if receipt["version"] != version or receipt["inputs"] != current.inputs:
        raise ValueError("Manuscript inputs changed after rendering. Render again before release.")
    if receipt.get("source") != {"revision": revision, "dirty": False}:
        raise ValueError("The manuscript must be rendered from the clean release revision")
    files = {
        path.relative_to(MANUSCRIPT).as_posix(): digest(path)
        for path in MANUSCRIPT.rglob("*")
        if path.is_file() and path != receipt_path
    }
    if files != receipt["artifacts"]:
        raise ValueError("Manuscript output differs from its render receipt")


def wheel_smoke(wheel: Path, work: Path, version: str) -> None:
    for python_version in ("3.14", "3.15"):
        environment = work / f"install-{python_version}"
        run("uv", "venv", "--offline", "--python", python_version, str(environment))
        python = str(environment / "bin/python")
        run("uv", "pip", "install", "--offline", "--python", python, str(wheel))
        observed = run(python, "-I", "-m", "aii_skills", "--version", cwd=work, capture=True)
        if observed != version:
            raise ValueError(f"Python {python_version}: unexpected wheel version {observed}")
        run(python, "-I", "-m", "aii_skills", "verify", "--release", cwd=work)


def build_skill_bundles(work: Path, deliverables: Path, version: str) -> dict:
    catalog = Catalog()
    bundles = {}
    for target, layout in TARGETS.items():
        for pack in sorted(catalog.packs):
            stage = work / f"{target}-{pack}"
            run(
                sys.executable,
                "-m",
                "aii_skills",
                "export",
                "--target",
                target,
                "--out",
                str(stage),
                "--pack",
                pack,
            )
            # Individual archive installs can be combined in any order. The CLI
            # owns the single managed project manifest when users install with it.
            (stage / layout / ".aii-skills-install.json").unlink(missing_ok=True)
            suffix = target if pack == "core" else f"{target}-{pack}"
            path = deliverables / f"aii-active-inference-skills-{version}-{suffix}.zip"
            archive(stage, path)
            selected = catalog.selected([pack], [])
            manifests = {f"{layout}/{row['id']}/SKILL.md": row["sha256"] for row in selected}
            references = {
                f"{layout}/{row['id']}/{name}": checksum
                for row in selected
                for name, checksum in row.get("reference_sha256", {}).items()
            }
            with zipfile.ZipFile(path) as package:
                members = {
                    name: hashlib.sha256(package.read(name)).hexdigest()
                    for name in sorted(package.namelist())
                }
            if {
                name: checksum
                for name, checksum in members.items()
                if name.endswith("/SKILL.md") or "/references/" in name
            } != manifests | references:
                raise ValueError(f"Unexpected installed skill files in {path.name}")
            if any(Path(name).name in {"README.md", "AGENTS.md"} for name in members):
                raise ValueError(f"Repository guides leaked into {path.name}")
            bundles[path.name] = {"target": target, "pack": pack, "files": members}
    return bundles


def validate_source_archive(wheel: Path, source: Path, work: Path) -> None:
    rebuild = work / "rebuilt"
    run("uv", "build", "--no-sources", "--wheel", str(source), "--out-dir", str(rebuild), cwd=work)
    (rebuilt,) = rebuild.glob("*.whl")
    if digest(wheel) != digest(rebuilt):
        raise ValueError("Wheel rebuilt from the shipped source archive differs")


def build(out: Path, clients: dict[str, str | None]) -> None:
    if out.exists() or out.is_symlink():
        raise ValueError(f"Release destination already exists: {out}")
    if run("git", "status", "--porcelain", capture=True):
        raise ValueError("Commit and verify the release source before building artifacts")
    revision = run("git", "rev-parse", "HEAD", capture=True)
    version = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    verify_manuscript(version, revision)
    run(sys.executable, "scripts/build_catalog.py", "--check")
    run(sys.executable, "-m", "aii_skills", "verify", "--release")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".release-", dir=out.parent) as temporary:
        work = Path(temporary)
        deliverables = work / "assets"
        deliverables.mkdir()
        run("uv", "build", "--no-sources", "--sdist", "--out-dir", str(deliverables))
        (source,) = deliverables.glob("*.tar.gz")
        run("uv", "build", "--no-sources", "--wheel", str(source), "--out-dir", str(deliverables))
        (deliverables / ".gitignore").unlink(missing_ok=True)
        (wheel,) = deliverables.glob("*.whl")
        validate_source_archive(wheel, source, work)
        wheel_smoke(wheel, work, version)
        bundles = build_skill_bundles(work, deliverables, version)
        checks = []
        for target, binary in clients.items():
            if binary:
                archives = tuple(
                    deliverables / name
                    for name, pack in bundles.items()
                    if pack["target"] == target
                )
                checks.append(check_client(target, binary, work / f"{target}-discovery", archives))
        shutil.copy2(
            MANUSCRIPT / "active-inference-skills.pdf",
            deliverables / "active-inference-skills.pdf",
        )
        archive(MANUSCRIPT, deliverables / "active-inference-skills-manuscript.zip")
        explorer = deliverables / "active-inference-skills-explorer.html"
        run(sys.executable, "scripts/build_skill_explorer.py", "--out", str(explorer))
        (deliverables / "release.json").write_text(
            json.dumps(
                {
                    "version": version,
                    "revision": revision,
                    "skill_bundles": bundles,
                    "client_discovery": checks,
                    "catalog_explorer": {"file": explorer.name, "sha256": digest(explorer)},
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        checksums = [
            f"{digest(path)}  {path.name}\n"
            for path in sorted(deliverables.iterdir())
            if path.is_file()
        ]
        (deliverables / "SHA256SUMS").write_text("".join(checksums), encoding="utf-8")
        deliverables.rename(out)
    print(f"Built and verified release assets in {out}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist/release")
    parser.add_argument("--codex", default=shutil.which("codex"), help="path to Codex CLI")
    parser.add_argument("--claude", default=shutil.which("claude"), help="path to Claude Code CLI")
    args = parser.parse_args()
    try:
        build(args.out.absolute(), {"codex": args.codex, "claude": args.claude})
    except (KeyError, OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"build_release: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
