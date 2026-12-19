"""Validate the host-owned metadata accompanying a portable skill bundle."""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from aii_skills.catalog import DIGEST, SKILL_ID

_SOURCE = "ActiveInferenceInstitute/aii-active-inference-skills"
_COMMIT = re.compile(r"[0-9a-f]{40}")
_PUBLIC_RECEIPT = "repository-selection.json"
_WRAPPED = "aii-host-skill-bundle/v1"
_GUIDES = {"README.md", "AGENTS.md", "references/README.md", "references/AGENTS.md"}


def _ids(value: object) -> set[str]:
    if not isinstance(value, list) or not all(
        isinstance(slug, str) and SKILL_ID.fullmatch(slug) for slug in value
    ):
        raise ValueError("Invalid receipt skill IDs")
    if len(set(value)) != len(value):
        raise ValueError("Duplicate receipt skill IDs")
    return set(value)


def _guides(value: object, skills: dict) -> dict[str, dict]:
    if not isinstance(value, dict):
        raise ValueError("Invalid host guide inventory")  # noqa: TRY004
    guides: dict[str, dict] = {}
    for path, digest in value.items():
        slug, _, name = path.partition("/")
        if (
            slug not in skills
            or name not in _GUIDES
            or name in skills[slug]
            or not isinstance(digest, str)
            or not DIGEST.fullmatch(digest)
        ):
            raise ValueError(f"Invalid separately hashed host guide: {path}")
        guides.setdefault(slug, {})[name] = digest
    for slug, files in guides.items():
        for first, second in (
            ("README.md", "AGENTS.md"),
            ("references/README.md", "references/AGENTS.md"),
        ):
            if (first in files) != (second in files):
                raise ValueError(f"Incomplete host guide pair: {slug}/{first}")
    return guides


def _public_selection(receipt: dict, repository: str) -> tuple[dict, str, set[str]]:
    if receipt.get("schema") == _WRAPPED:
        selection = receipt.get("selection")
        source = receipt.get("skills_source")
        if (
            str(receipt.get("host_repository")).casefold() != repository.casefold()
            or not _COMMIT.fullmatch(str(receipt.get("host_baseline")))
            or not isinstance(source, dict)
            or source.get("repository") != _SOURCE
            or not isinstance(selection, dict)
        ):
            raise ValueError("Public bundle receipt does not describe this checkout")
        old_commit = source.get("commit", "")
    elif "schema" not in receipt:
        selection = receipt
        old_commit = receipt.get("catalog_revision", "")
    else:
        raise ValueError("Unsupported public bundle receipt schema")
    direct = _ids(selection.get("direct_skills"))
    prerequisites = _ids(selection.get("prerequisite_skills"))
    selected_ids = direct | prerequisites
    if (
        str(selection.get("repository")).casefold() != repository.casefold()
        or direct & prerequisites
        or (receipt.get("schema") == _WRAPPED and _ids(receipt.get("selected_ids")) != selected_ids)
    ):
        raise ValueError("Inconsistent public repository selection")
    if not isinstance(old_commit, str) or not _COMMIT.fullmatch(old_commit):
        raise ValueError("Invalid prior catalog revision in the bundle receipt")
    return selection, old_commit, selected_ids


def _pinned_run_owners(data_dir: Path, revision: str, routes: list[dict]) -> dict[str, str]:
    """Resolve multi-skill run ownership from the original local catalog when available."""
    if (
        not any(route["run_ids"] and len(route["skills"]) > 1 for route in routes)
        or data_dir.parts[-3:] != ("src", "aii_skills", "data")
        or not _COMMIT.fullmatch(revision)
    ):
        return {}
    checkout = data_dir.parents[2]
    if not (checkout / ".git").exists():
        return {}
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    try:
        result = subprocess.run(
            [
                "git",
                "--no-replace-objects",
                "cat-file",
                "blob",
                f"{revision}:src/aii_skills/data/runs.json",
            ],
            cwd=checkout,
            env={
                **env,
                "GIT_NO_LAZY_FETCH": "1",
                "GIT_ALLOW_PROTOCOL": "",
                "GIT_OPTIONAL_LOCKS": "0",
            },
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=5,
            check=False,
        )
        if result.returncode:
            return {}
        catalog = json.loads(result.stdout)
    except OSError, subprocess.TimeoutExpired, ValueError:
        return {}
    if not isinstance(catalog, dict) or catalog.get("schema") != "aii-evidence/v1":
        return {}
    runs = catalog.get("runs")
    if not isinstance(runs, list):
        return {}
    owners: dict[str, str] = {}
    for run in runs:
        if (
            not isinstance(run, dict)
            or not isinstance(run.get("id"), str)
            or run["id"] in owners
            or not isinstance(run.get("skill_id"), str)
        ):
            return {}
        owners[run["id"]] = run["skill_id"]
    return owners


def _legacy_run_skills(route: dict, run_id: str, owners: dict[str, str]) -> list[str]:
    """When the old catalog cannot identify the skill, protect the whole route."""
    owner = owners.get(run_id)
    if owner is not None and owner in route["skills"]:
        return [owner]
    return route["skills"]


def _legacy_evidence(selection: dict) -> dict:
    history = selection.get("legacy_evidence", {})
    if not isinstance(history, dict):
        raise ValueError("Invalid retired legacy evidence in the bundle receipt")  # noqa: TRY004
    return history
