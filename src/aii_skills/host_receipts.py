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
_PRIVATE_RECEIPT = "bundle-receipt.json"
_WRAPPED = "aii-host-skill-bundle/v1"
_PRIVATE = "aii-private-supplement/v1"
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
    routes = selection.get("routes", [])
    if not isinstance(routes, list) or any(
        not isinstance(route, dict)
        or not isinstance(run_ids := route.get("run_ids"), list)
        or not all(isinstance(run, str) and run for run in run_ids)
        or (run_ids and not _ids(route.get("skills")))
        for route in routes
    ):
        raise ValueError("Invalid public receipt routes")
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


def _legacy_run_owners(data_dir: Path, revision: str, routes: list[dict]) -> dict[str, str]:
    """Resolve each claim from its pinned owner or the intersection of its prior routes."""
    pinned = _pinned_run_owners(data_dir, revision, routes)
    possible: dict[str, set[str]] = {}
    for route in routes:
        for run_id in route["run_ids"]:
            if run_id in possible:
                possible[run_id].intersection_update(route["skills"])
            else:
                possible[run_id] = set(route["skills"])
    owners = {}
    for run_id, skills in possible.items():
        owner = pinned.get(run_id)
        if owner is not None and owner in skills:
            owners[run_id] = owner
        elif owner is None and len(skills) == 1:
            owners[run_id] = next(iter(skills))
    return owners


def _legacy_run_skills(route: dict, run_id: str, owners: dict[str, str]) -> list[str]:
    """When the prior claim cannot identify the skill, protect the whole route."""
    owner = owners.get(run_id)
    if owner is not None:
        return [owner]
    skills = route.get("skills")
    if not isinstance(skills, list) or not all(isinstance(skill, str) for skill in skills):
        raise ValueError("Invalid skills in a host route")
    return skills


def _legacy_evidence(selection: dict) -> dict:
    history = selection.get("legacy_evidence", {})
    if not isinstance(history, dict):
        raise ValueError("Invalid retired legacy evidence in the bundle receipt")  # noqa: TRY004
    for run_id, claim in history.items():
        if (
            not isinstance(claim, dict)
            or not isinstance(revision := claim.get("catalog_revision"), str)
            or not _COMMIT.fullmatch(revision)
            or not isinstance(host_commit := claim.get("host_commit"), str)
            or not _COMMIT.fullmatch(host_commit)
            or ("route" in claim) == ("routes" in claim)
        ):
            raise ValueError(f"Invalid retired legacy claim: {run_id}")
        routes = [claim["route"]] if "route" in claim else claim["routes"]
        if not isinstance(routes, list) or len(routes) < (1 if "route" in claim else 2):
            raise ValueError(f"Invalid retired legacy routes: {run_id}")
        seen = set()
        for route in routes:
            if (
                not isinstance(route, dict)
                or not isinstance(route_id := route.get("route_id"), str)
                or not route_id
                or route_id in seen
                or not isinstance(route.get("run_ids"), list)
                or run_id not in route["run_ids"]
            ):
                raise ValueError(f"Invalid retired legacy route: {run_id}")
            seen.add(route_id)
    return history
