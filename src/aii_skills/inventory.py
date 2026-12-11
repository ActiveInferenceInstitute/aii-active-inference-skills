"""Compare the installed repository catalog with GitHub's public inventory."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from aii_skills.catalog import REPOSITORY, rows
from aii_skills.intake import _PublicMetadata

_ORGANIZATION = "ActiveInferenceInstitute"
_PAGE_SIZE = 100
_MAX_PAGES = 20


def _public_inventory(api: _PublicMetadata) -> dict[int, dict]:
    inventory: dict[int, dict] = {}
    for page in range(1, _MAX_PAGES + 1):
        endpoint = (
            f"orgs/{_ORGANIZATION}/repos?type=public&sort=full_name"
            f"&per_page={_PAGE_SIZE}&page={page}"
        )
        records = api.get(endpoint, allow_list=True)
        for record in records:
            if not isinstance(record, dict):
                raise ValueError("Invalid public repository metadata")
            identifier = record.get("id")
            name = record.get("full_name")
            archived = record.get("archived")
            default_branch = record.get("default_branch")
            if (
                type(identifier) is not int
                or identifier < 1
                or identifier in inventory
                or not isinstance(name, str)
                or not REPOSITORY.fullmatch(name)
                or record.get("private") is not False
                or record.get("visibility") != "public"
                or type(archived) is not bool
                or not isinstance(default_branch, str)
                or not default_branch
            ):
                raise ValueError("Public repository metadata identity or visibility check failed")
            inventory[identifier] = {
                "id": identifier,
                "name": name,
                "status": "archived" if archived else "active",
                "default_branch": default_branch,
            }
        if len(records) < _PAGE_SIZE:
            return inventory
    raise ValueError("Public inventory exceeded the pagination limit")


def plan_inventory(data_dir: Path) -> dict:
    """Return a read-only review plan using immutable public repository IDs."""
    installed = rows(data_dir, "repositories.json", "aii-repositories/v1", "repositories")
    known = {row["id"]: row for row in installed if row["status"] != "self"}
    observed = _public_inventory(_PublicMetadata())
    self_entry = next(row for row in installed if row["status"] == "self")
    changes: list[dict] = []
    for identifier, current in observed.items():
        previous = known.get(identifier)
        if previous is None:
            status = "self-available" if current["name"] == self_entry["name"] else "new"
            changes.append({"status": status, "current": current})
            continue
        fields = [
            key for key in ("name", "status", "default_branch") if current[key] != previous[key]
        ]
        if fields:
            changes.append(
                {
                    "status": "changed",
                    "fields": fields,
                    "current": current,
                    "previous": {key: previous[key] for key in current},
                }
            )
    for identifier in known.keys() - observed.keys():
        previous = known[identifier]
        changes.append(
            {
                "status": "missing",
                "previous": {
                    key: previous[key] for key in ("id", "name", "status", "default_branch")
                },
            }
        )
    changes.sort(
        key=lambda change: (change.get("current") or change["previous"])["name"].casefold()
    )
    return {
        "schema": "aii-repository-plan/v1",
        "organization": _ORGANIZATION,
        "public_repositories": len(observed),
        "summary": dict(sorted(Counter(change["status"] for change in changes).items())),
        "changes": changes,
    }
