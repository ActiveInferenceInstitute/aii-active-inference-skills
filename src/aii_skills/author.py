"""Create a draft skill in a source checkout without changing installed data."""

from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path

from aii_skills.catalog import validate_skill

_PACK = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_WORKFLOW = """# {title}

## Use this workflow when

Describe the concrete user goal and identifying details.

## Procedure

1. Specify the inputs, prerequisites, and approved scope.
2. Cite the upstream entry point and state what to observe when it runs.
3. Explain how to interpret a result and what makes the evidence unavailable.

## Worked example

Provide a source-bound example with an expected outcome and a way to check it.
"""


def _source_root(project: Path) -> Path:
    root = Path(os.path.abspath(project))
    if not (root / "pyproject.toml").is_file() or not (root / "definitions").is_dir():
        raise ValueError(f"Expected an Active Inference Skills source checkout: {root}")
    return root


def scaffold_skill(
    project: Path,
    *,
    pack: str,
    skill_id: str,
    title: str,
    category: str,
    source: str,
    dry_run: bool = False,
) -> dict:
    """Propose or create an editable draft with a canonical manifest and workflow."""
    if not _PACK.fullmatch(pack) or pack == "all":
        raise ValueError(f"Invalid authoring pack: {pack}")
    if "\n" in title or "\r" in title:
        raise ValueError("Skill title must be a single line")
    skill: dict = {
        "id": skill_id,
        "title": title,
        "description": f"Identify when to use the {title.strip()} workflow and what it produces.",
        "category": category,
        "keywords": title.lower().split(),
        "prerequisites": [],
        "inputs": ["Describe a concrete user or repository input."],
        "outputs": ["Describe an observable output and a way to check it."],
        "sources": [source],
    }
    validate_skill(skill)
    skill["draft"] = True
    destination = _source_root(project) / "definitions" / pack / skill_id
    for path in (destination, *destination.parents):
        if path.is_symlink():
            raise ValueError(f"Authoring path contains a symbolic link: {path}")
    if destination.exists():
        raise ValueError(f"Skill authoring collision at {destination}")
    definitions = destination.parent.parent
    for other_pack in definitions.iterdir():
        if other_pack.is_symlink():
            raise ValueError(f"Authoring path contains a symbolic link: {other_pack}")
        other = other_pack / skill_id
        if other.exists() or other.is_symlink():
            raise ValueError(f"Skill ID already exists: {other}")
    filenames = ("skill.json", "workflow.md")
    if not dry_run:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(
            prefix=".aii-skill-draft-", dir=destination.parent
        ) as root:
            stage = Path(root) / skill_id
            stage.mkdir()
            (stage / filenames[0]).write_text(json.dumps(skill, indent=2) + "\n", encoding="utf-8")
            (stage / filenames[1]).write_text(_WORKFLOW.format(title=title), encoding="utf-8")
            if destination.exists() or destination.is_symlink():
                raise ValueError(f"Skill authoring collision at {destination}")
            stage.rename(destination)
    return {
        "id": skill_id,
        "pack": pack,
        "draft": True,
        "paths": [str(destination / filename) for filename in filenames],
        "dry_run": dry_run,
    }
