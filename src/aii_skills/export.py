"""Stage portable skills in a project's requested discovery layout."""

from __future__ import annotations

import os
from pathlib import Path

from aii_skills.catalog import Catalog

TARGETS = {
    "portable": Path("skills"),
    "codex": Path(".agents/skills"),
    "claude": Path(".claude/skills"),
}


def _reject_symlinks(path: Path) -> None:
    for parent in (*reversed(path.parents), path):
        if parent.is_symlink():
            raise ValueError(f"Export path contains a symbolic link: {parent}")


def _compatible(path: Path, files: dict[str, bytes]) -> bool:
    if not path.exists():
        return False
    if not path.is_dir() or set(item.name for item in path.iterdir()) != files.keys():
        raise ValueError(f"Export collision at {path}")
    for name, content in files.items():
        current = path / name
        if current.is_symlink() or not current.is_file() or current.read_bytes() != content:
            raise ValueError(f"Export collision at {current}")
    return True


def export_skills(
    catalog: Catalog,
    target: str,
    out: Path,
    skills: list[dict],
    sources: dict,
    *,
    dry_run: bool = False,
) -> dict:
    if target not in TARGETS:
        raise ValueError(f"Unknown export target: {target}")
    root = Path(os.path.abspath(out)) / TARGETS[target]
    _reject_symlinks(root)
    catalog.verify()
    licenses: dict[str, dict[str, bytes]] = {}
    for row in sources["sources"]:
        if row["mode"] in {"adapt", "vendor"}:
            parts = licenses.setdefault(row["skill_id"], {})
            parts[row["id"]] = (catalog.data_dir / row["license_file"]).read_bytes()
    own_license = catalog.data_dir / "LICENSE"
    paths = []
    new_files = {}
    for skill in skills:
        slug = skill["id"]
        destination = root / slug
        _reject_symlinks(destination)
        files = {
            "SKILL.md": catalog.skill_path(slug).read_bytes(),
            "LICENSE": own_license.read_bytes(),
        }
        upstream = licenses.get(slug, {})
        if len(upstream) == 1:
            files["UPSTREAM-LICENSE"] = next(iter(upstream.values()))
        else:
            files.update({f"UPSTREAM-LICENSE-{key}": value for key, value in upstream.items()})
        if not _compatible(destination, files):
            new_files[destination] = files
        paths.append(str(destination))
    created: list[tuple[Path, list[Path]]] = []
    if not dry_run and new_files:
        root.mkdir(parents=True, exist_ok=True)
        try:
            for destination, files in new_files.items():
                destination.mkdir()
                written: list[Path] = []
                created.append((destination, written))
                for name, content in files.items():
                    path = destination / name
                    with path.open("xb") as stream:
                        written.append(path)
                        stream.write(content)
        except OSError:
            for destination, written in reversed(created):
                for path in written:
                    path.unlink(missing_ok=True)
                if not any(destination.iterdir()):
                    destination.rmdir()
            raise
    return {"target": target, "paths": paths, "new": len(new_files), "dry_run": dry_run}
