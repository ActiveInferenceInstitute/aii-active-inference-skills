"""Review and install the validated catalog's generated file changes."""

from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from tempfile import mkdtemp


@dataclass(frozen=True)
class Change:
    path: Path
    before: bytes | None
    after: bytes | None

    @property
    def action(self) -> str:
        if self.after is None:
            return "obsolete"
        return "missing" if self.before is None else "changed"


def managed_path(root: Path, path: Path, *, directory: bool = False) -> None:
    """Refuse symlinks or unexpected object types in generated output paths."""
    relative = path.relative_to(root)
    if ".." in relative.parts:
        raise ValueError(f"Unsafe catalog output path: {relative}")
    for index, part in enumerate(relative.parts, 1):
        root = root / part
        needs_directory = directory or index < len(relative.parts)
        if root.is_symlink() or (
            root.exists() and not (root.is_dir() if needs_directory else root.is_file())
        ):
            raise ValueError(f"Unsafe catalog output path: {relative}")


def current(path: Path) -> bytes | None:
    return path.read_bytes() if path.is_file() else None


def changes(
    root: Path,
    outputs: dict[Path, str],
    stale: set[Path],
    prior_hashes: dict[Path, str],
) -> tuple[list[Change], list[Path]]:
    plan = []
    protected = []
    for path, content in sorted(outputs.items()):
        managed_path(root, path)
        before = current(path)
        after = content.encode("utf-8")
        if before != after:
            plan.append(Change(path, before, after))
    for path in sorted(stale):
        managed_path(root, path)
        before = path.read_bytes()
        if prior_hashes.get(path) == hashlib.sha256(before).hexdigest():
            plan.append(Change(path, before, None))
        else:
            protected.append(path)
    return plan, protected


def apply(root: Path, plan: list[Change]) -> None:
    """Stage replacements and rollback ordinary I/O failures in this tree."""
    if not plan:
        return
    staging = Path(mkdtemp(prefix=".catalog-update-", dir=root))
    completed: list[Change] = []
    keep_recovery = False
    try:
        (staging / "paths.json").write_text(
            json.dumps([item.path.relative_to(root).as_posix() for item in plan], indent=2),
            encoding="utf-8",
        )
        for index, item in enumerate(plan):
            mode = None
            if item.before is not None:
                old = staging / f"{index}.old"
                old.write_bytes(item.before)
                mode = item.path.stat().st_mode & 0o777
                old.chmod(mode)
            if item.after is not None:
                new = staging / f"{index}.new"
                new.write_bytes(item.after)
                if mode is not None:
                    new.chmod(mode)
        for index, item in enumerate(plan):
            managed_path(root, item.path)
            if current(item.path) != item.before:
                raise ValueError(
                    f"Catalog output changed since planning: {item.path.relative_to(root)}"
                )
            if item.after is None:
                item.path.unlink()
            else:
                item.path.parent.mkdir(parents=True, exist_ok=True)
                (staging / f"{index}.new").replace(item.path)
            completed.append(item)
    except OSError, ValueError, KeyboardInterrupt:
        try:
            for index, item in reversed(list(enumerate(completed))):
                managed_path(root, item.path)
                if current(item.path) != item.after:
                    raise OSError(
                        f"Catalog output changed during rollback: {item.path.relative_to(root)}"
                    )
                if item.before is None:
                    item.path.unlink()
                else:
                    (staging / f"{index}.old").replace(item.path)
        except (OSError, ValueError) as error:
            keep_recovery = True
            raise OSError(f"Catalog rollback failed. Recovery files are in {staging}") from error
        raise
    finally:
        if not keep_recovery:
            shutil.rmtree(staging)
