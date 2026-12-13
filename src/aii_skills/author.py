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

Start with the [worked example](references/worked-example.md). State when to
stop, what can still be checked from retained evidence, and which input or
runtime would allow the full procedure.
"""
_REFERENCE = """# Worked example

Describe the smallest source-bound input and its required setup. Record the
source revision and command or steps, then state the expected observable
result and how to compare it with what you obtain.
"""
_SKILL_README = """# {title}

Review the [manifest](skill.json) and [workflow](workflow.md).
Finalize the draft after reviewing the [worked example](references/worked-example.md).
"""
_SKILL_AGENTS = """# Maintain this skill

Define when to use the skill in [workflow.md](workflow.md). Keep longer checks
in [references](references/README.md), and preserve the exact source and any
permissions or limits needed to interpret the result.
"""
_REF_README = """# Supporting references

The [skill workflow](../workflow.md) explains when to use the
[worked example](worked-example.md).
"""
_REF_AGENTS = """# Maintain supporting references

Review each reference against its pinned source and keep all linked files
inside this skill. Put the conditions for executing a procedure in the
[workflow](../workflow.md).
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
    files = {
        "skill.json": json.dumps(skill, indent=2) + "\n",
        "workflow.md": _WORKFLOW.format(title=title),
        "README.md": _SKILL_README.format(title=title),
        "AGENTS.md": _SKILL_AGENTS,
        "references/worked-example.md": _REFERENCE,
        "references/README.md": _REF_README,
        "references/AGENTS.md": _REF_AGENTS,
    }
    if not dry_run:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(
            prefix=".aii-skill-draft-", dir=destination.parent
        ) as root:
            stage = Path(root) / skill_id
            for name, content in files.items():
                path = stage / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            if destination.exists() or destination.is_symlink():
                raise ValueError(f"Skill authoring collision at {destination}")
            stage.rename(destination)
    return {
        "id": skill_id,
        "pack": pack,
        "draft": True,
        "paths": [str(destination / name) for name in files],
        "dry_run": dry_run,
    }
