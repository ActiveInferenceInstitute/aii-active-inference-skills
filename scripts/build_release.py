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

from render_manuscript import load_manuscript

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


def verify_manuscript(version: str) -> None:
    receipt_path = MANUSCRIPT / "render-receipt.json"
    receipt = json.loads(receipt_path.read_bytes())
    current = load_manuscript()
    if receipt["version"] != version or receipt["inputs"] != current.inputs:
        raise ValueError("Manuscript inputs changed after rendering. Render again before release.")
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
        observed = run(python, "-m", "aii_skills", "--version", cwd=work, capture=True)
        if observed != version:
            raise ValueError(f"Python {python_version}: unexpected wheel version {observed}")
        run(python, "-m", "aii_skills", "verify", "--release", cwd=work)


def build(out: Path) -> None:
    if out.exists() or out.is_symlink():
        raise ValueError(f"Release destination already exists: {out}")
    if run("git", "status", "--porcelain", capture=True):
        raise ValueError("Commit and verify the release source before building artifacts")
    revision = run("git", "rev-parse", "HEAD", capture=True)
    version = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    verify_manuscript(version)
    run(sys.executable, "scripts/build_catalog.py", "--check")
    run(sys.executable, "-m", "aii_skills", "verify", "--release")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".release-", dir=out.parent) as temporary:
        work = Path(temporary)
        deliverables = work / "assets"
        deliverables.mkdir()
        run("uv", "build", "--no-sources", "--out-dir", str(deliverables))
        (deliverables / ".gitignore").unlink(missing_ok=True)
        (wheel,) = deliverables.glob("*.whl")
        wheel_smoke(wheel, work, version)
        for target in ("portable", "codex", "claude"):
            stage = work / target
            run(
                sys.executable,
                "-m",
                "aii_skills",
                "export",
                "--target",
                target,
                "--out",
                str(stage),
            )
            archive(stage, deliverables / f"aii-active-inference-skills-{version}-{target}.zip")
        shutil.copy2(
            MANUSCRIPT / "active-inference-skills.pdf",
            deliverables / "active-inference-skills.pdf",
        )
        archive(MANUSCRIPT, deliverables / "active-inference-skills-manuscript.zip")
        (deliverables / "release.json").write_text(
            json.dumps({"version": version, "revision": revision}, indent=2) + "\n",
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
    args = parser.parse_args()
    try:
        build(args.out.absolute())
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"build_release: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
