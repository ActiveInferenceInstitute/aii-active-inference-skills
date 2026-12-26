"""Stage and upgrade portable skills in a project's requested discovery layout."""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from collections.abc import Collection
from pathlib import Path

from aii_skills.catalog import DIGEST, REFERENCE, SKILL_ID, Catalog
from aii_skills.host_evidence import declaration
from aii_skills.host_receipts import (
    _PRIVATE,
    _PRIVATE_RECEIPT,
    _PUBLIC_RECEIPT,
    _WRAPPED,
    _guides,
    _legacy_evidence,
    _legacy_run_owners,
    _legacy_run_skills,
    _public_selection,
)
from aii_skills.routing import qualification

TARGETS = {
    "portable": Path("skills"),
    "codex": Path(".agents/skills"),
    "claude": Path(".claude/skills"),
}
_MANIFEST = ".aii-skills-install.json"
_PENDING = ".aii-skills-transaction"
_SCHEMA = "aii-skills-install/v1"
_EXPORT_FILE = re.compile(r"SKILL\.md|LICENSE|UPSTREAM-LICENSE(?:-[a-z0-9]+(?:-[a-z0-9]+)*)?")


def _reject_symlinks(path: Path) -> None:
    for parent in (*reversed(path.parents), path):
        if parent.is_symlink():
            raise ValueError(f"Export path contains a symbolic link: {parent}")


def _json_bytes(value: dict) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def _read_json(path: Path) -> dict:
    _reject_symlinks(path)
    if not path.is_file():
        raise ValueError(f"Invalid install record: {path}")
    value = json.loads(path.read_bytes())
    if not isinstance(value, dict):
        raise ValueError(f"Invalid install record: {path}")
    return value


def _valid_files(files: object) -> bool:
    return (
        isinstance(files, dict)
        and {"SKILL.md", "LICENSE"} <= files.keys()
        and all(
            isinstance(name, str)
            and (_EXPORT_FILE.fullmatch(name) or REFERENCE.fullmatch(name))
            and isinstance(digest, str)
            and DIGEST.fullmatch(digest)
            for name, digest in files.items()
        )
    )


def _valid_evidence(evidence: object, skills: dict) -> bool:
    return isinstance(evidence, dict) and all(
        isinstance(binding, dict)
        and isinstance(run := binding.get("run"), dict)
        and run.get("id") == run_id
        and isinstance(slug := run.get("skill_id"), str)
        and slug in skills
        and _valid_files(binding.get("files"))
        for run_id, binding in evidence.items()
    )


def _validate_manifest(manifest: dict, target: str) -> dict:
    skills = manifest.get("skills")
    if (
        manifest.get("schema") != _SCHEMA
        or manifest.get("target") != target
        or not isinstance(skills, dict)
        or any(
            not SKILL_ID.fullmatch(slug) or len(slug) > 64 or not _valid_files(files)
            for slug, files in skills.items()
        )
        or not _valid_evidence(manifest.get("evidence", {}), skills)
    ):
        raise ValueError(f"Invalid managed install manifest for {target}")
    return manifest


def _manifest(root: Path, target: str) -> dict | None:
    path = root / _MANIFEST
    _reject_symlinks(path)
    if not path.exists():
        return None
    return _validate_manifest(_read_json(path), target)


def _host_metadata(
    catalog: Catalog,
    root: Path,
    target: str,
    manifest: dict | None,
) -> tuple[dict, dict, set[str] | None]:
    if target != "portable" or manifest is None:
        return {}, {}, None
    path = root / _PUBLIC_RECEIPT
    if not path.exists(follow_symlinks=False):
        return {}, {}, None

    receipt = _read_json(path)
    # Ownership belongs to the destination, independent of --repository, --pack or --skill.
    wrapped = receipt.get("schema") == _WRAPPED
    owner = receipt.get("host_repository" if wrapped else "repository")
    if not isinstance(owner, str) or not owner.strip():
        raise ValueError("Missing repository identity in the host receipt")
    host_selection, revision, selected_ids = _public_selection(receipt, owner)
    installed = manifest["skills"]
    if not selected_ids <= installed.keys():
        raise ValueError("Public repository selection differs from the managed manifest")
    guides = {}
    if wrapped and "host_guides" in receipt:
        guides = _guides(receipt["host_guides"], {slug: installed[slug] for slug in selected_ids})
    # Only host refresh can retire a selection's original run claims. The
    # distinction between an empty managed history and no history matters.
    legacy = None
    if "evidence" not in manifest:
        routes = host_selection.get("routes", [])
        owners = _legacy_run_owners(catalog.data_dir, revision, routes)
        legacy = {
            slug
            for route in routes
            for run_id in route["run_ids"]
            for slug in _legacy_run_skills(route, run_id, owners)
        }
    return _legacy_evidence(host_selection), guides, legacy


def _file_digest(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _matches(path: Path, files: dict[str, str]) -> bool:
    if path.is_symlink() or not path.is_dir():
        return False

    flat = {name for name in files if "/" not in name}
    references = files.keys() - flat
    expected = flat | ({"references"} if references else set())
    if {item.name for item in path.iterdir()} != expected:
        return False
    if references:
        directory = path / "references"
        if directory.is_symlink() or not directory.is_dir():
            return False
        if {f"references/{item.name}" for item in directory.iterdir()} != references:
            return False
    for name, digest in files.items():
        current = path / name
        if current.is_symlink() or not current.is_file() or _file_digest(current) != digest:
            return False
    return True


def _bundle(catalog: Catalog, skills: list[dict], sources: dict) -> dict[str, dict[str, bytes]]:
    catalog.verify()
    selected = {skill["id"] for skill in skills}
    licenses: dict[str, dict[str, bytes]] = {}
    for row in sources["sources"]:
        if row["mode"] in {"adapt", "vendor"} and row["skill_id"] in selected:
            parts = licenses.setdefault(row["skill_id"], {})
            parts[row["id"]] = (catalog.data_dir / row["license_file"]).read_bytes()
    own_license = (catalog.data_dir / "LICENSE").read_bytes()
    content = {}
    for slug in sorted(selected):
        files = {"SKILL.md": catalog.skill_path(slug).read_bytes(), "LICENSE": own_license}
        files.update(catalog.skill_references(slug))
        upstream = licenses.get(slug, {})
        if len(upstream) == 1:
            files["UPSTREAM-LICENSE"] = next(iter(upstream.values()))
        else:
            files.update({f"UPSTREAM-LICENSE-{key}": value for key, value in upstream.items()})
        content[slug] = files
    return content


def _prepare(
    root: Path,
    target: str,
    content: dict,
    before: dict | None,
    *,
    guides: dict | None = None,
    legacy: set[str] | None = None,
) -> tuple[dict, dict, dict]:
    managed = before["skills"] if before else {}
    after: dict = {"schema": _SCHEMA, "target": target, "skills": dict(managed)}
    if before and "evidence" in before:
        after["evidence"] = before["evidence"]
    entries = {}
    changes = {}
    for slug, files in content.items():
        path = root / slug
        old = managed.get(slug)
        wanted = {name: hashlib.sha256(value).hexdigest() for name, value in files.items()}
        if path.is_symlink():
            status = "conflict"
        elif old is not None:
            expected = {**old, **guides[slug]} if guides and slug in guides else old
            if not _matches(path, expected):
                status = "modified" if path.exists() else "missing"
            elif old == wanted:
                status = "unchanged"
            elif (guides and slug in guides) or (legacy and slug in legacy):
                status = "host-refresh"
            else:
                status = "upgradable"
        elif not path.exists():
            status = "new"
        else:
            status = "legacy" if _matches(path, wanted) else "conflict"
        entries[slug] = status
        if status in {"new", "upgradable"}:
            after["skills"][slug] = wanted
            changes[slug] = files
    return entries, changes, after


def _run_inputs(run: dict) -> str:
    fields = ("skill_id", "source", "revision", "command", "runtime", "fixture_sha256")
    return json.dumps([run.get(field) for field in fields], sort_keys=True)


def _review_selection(
    catalog: Catalog,
    selection: dict | None,
    entries: dict,
    manifest: dict,
    *,
    propose: bool = True,
    retired: Collection[str] = (),
) -> dict:
    if selection is None:
        return {}

    # A catalog run is an observation, not a fresh validation of the exported files.
    runs = {run["id"]: run for run in catalog.runs}
    recorded = manifest.get("evidence", {})
    history = dict(recorded) if propose else recorded
    eligible_states = {"new", "unchanged", "upgradable"} if propose else {"unchanged"}
    inputs: dict | None = None
    routes = []
    for route in selection["routes"]:
        compatible = []
        for run_id in route["run_ids"]:
            if run_id in retired:
                continue
            run = runs[run_id]
            slug = run["skill_id"]
            if entries[slug] not in eligible_states:
                continue
            files = manifest["skills"][slug]
            prior = history.get(run_id)
            if prior is not None:
                if prior["run"] != run or prior["files"] != files:
                    continue
            elif propose:
                if inputs is None:
                    inputs = {
                        _run_inputs(prior["run"]): prior["files"] for prior in history.values()
                    }
                reviewed_files = inputs.get(_run_inputs(run))
                if reviewed_files is not None and reviewed_files != files:
                    continue
                history[run_id] = {"run": run, "files": files}
            else:
                continue
            compatible.append(run_id)
        routes.append(
            {
                **route,
                "run_ids": compatible,
                "qualification": qualification(runs[run_id]["status"] for run_id in compatible),
            }
        )

    if propose and history:
        manifest["evidence"] = history
    return {
        "repository_selection": {**selection, "routes": routes},
        "evidence_history": {
            run_id: binding
            for run_id, binding in history.items()
            if binding["run"]["skill_id"] in entries
        },
    }


def _new_evidence(before: dict | None, after: dict) -> dict:
    old = (before or {}).get("evidence")
    new = after.get("evidence", {})
    if not isinstance(new, dict):
        raise ValueError("Invalid evidence in the pending export")
    if old is None:
        return new
    if "evidence" not in after or any(
        new.get(run_id) != binding for run_id, binding in old.items()
    ):
        raise ValueError("Pending export replaces recorded evidence")
    return {run_id: binding for run_id, binding in new.items() if run_id not in old}


def _new_evidence_skills(before: dict | None, after: dict) -> set[str]:
    return {binding["run"]["skill_id"] for binding in _new_evidence(before, after).values()}


def _initializes_evidence(before: dict | None, after: dict) -> bool:
    return "evidence" not in (before or {}) and "evidence" in after


def _manifest_pin(root: Path) -> Path | None:
    private = root.parent / _PRIVATE_RECEIPT
    if private.exists(follow_symlinks=False) and _read_json(private).get("schema") == _PRIVATE:
        return private
    pins = root / "refresh-pins.json"
    if pins.exists(follow_symlinks=False):
        _reject_symlinks(pins)
        if not pins.is_file():
            raise ValueError(f"Invalid host pin declaration: {pins}")
        if "manifest" in declaration(pins.read_bytes())["fields"]:
            return pins
    return None


def _check_host_transaction(
    catalog: Catalog,
    root: Path,
    target: str,
    before: dict | None,
    after: dict,
    affected: Collection[str],
) -> None:
    if target != "portable":
        return
    public = root / _PUBLIC_RECEIPT
    if public.exists(follow_symlinks=False):
        if before is None or _initializes_evidence(before, after):
            raise ValueError(f"Use host-refresh to preserve the legacy claims in {public}")
        if affected:
            _, guides, legacy = _host_metadata(catalog, root, target, before)
            blocked = sorted(
                slug for slug in affected if slug in guides or (legacy and slug in legacy)
            )
            if blocked:
                raise ValueError(f"Use host-refresh for receipt-owned skills: {', '.join(blocked)}")
    # Resolving legacy owners can involve Git. Read the pin after that work.
    if pin := _manifest_pin(root):
        raise ValueError(f"Use host-refresh to preserve the manifest pin in {pin}")


def _inspect_pending(root: Path, target: str) -> dict | None:
    pending = root / _PENDING
    _reject_symlinks(pending)
    if not pending.exists():
        return None
    journal = _read_json(pending / "journal.json")
    before = journal.get("before")
    after = journal.get("after")
    changes = journal.get("changes")
    promotion = journal.get("promotion", [])
    if (
        journal.get("schema") != "aii-skills-transaction/v1"
        or (before is not None and not isinstance(before, dict))
        or not isinstance(after, dict)
        or not isinstance(changes, list)
        or not isinstance(promotion, list)
    ):
        raise ValueError(f"Invalid pending export: {pending}")
    if before is not None:
        _validate_manifest(before, target)
    _validate_manifest(after, target)
    old_skills = before["skills"] if before else {}
    changed = {slug for slug, files in after["skills"].items() if old_skills.get(slug) != files}
    evidence = _new_evidence(before, after)
    if (
        sorted(changed) != changes
        or not old_skills.keys() <= after["skills"].keys()
        or not (changes or evidence or promotion)
        or (promotion and not _initializes_evidence(before, after))
        or any(
            not isinstance(slug, str) or slug not in old_skills or slug in changed
            for slug in promotion
        )
        or any(
            after["skills"][binding["run"]["skill_id"]] != binding["files"]
            for binding in evidence.values()
        )
    ):
        raise ValueError(f"Invalid pending export changes: {pending}")
    return journal


def _recover(catalog: Catalog, root: Path, target: str, journal: dict) -> None:
    """Finish an interrupted install after checking both old and staged bytes."""
    pending = root / _PENDING
    before = journal["before"]
    after = journal["after"]
    old_skills = before["skills"] if before else {}
    if _manifest(root, target) not in (before, after):
        raise ValueError(f"Install manifest changed during export: {root / _MANIFEST}")
    changed = journal["changes"]
    reviewed = _new_evidence_skills(before, after)
    reviewed.update(journal.get("promotion", ()))
    affected = reviewed.union(changed)
    _check_host_transaction(catalog, root, target, before, after, affected)
    for slug in sorted(reviewed.difference(changed)):
        if not _matches(root / slug, after["skills"][slug]):
            raise ValueError(f"Export collision during recovery at {root / slug}")
    remaining = []
    for slug in changed:
        path = root / slug
        backup = pending / "previous" / slug
        staged = pending / "next" / slug
        for candidate in (path, backup, staged):
            _reject_symlinks(candidate)
        wanted = after["skills"][slug]
        old = old_skills.get(slug)
        if _matches(path, wanted):
            if backup.exists() and (not old or not _matches(backup, old)):
                raise ValueError(f"Previous export changed during recovery: {backup}")
            continue
        if not _matches(staged, wanted):
            raise ValueError(f"Staged export differs from its recorded hashes: {staged}")
        if path.exists():
            if not old or backup.exists() or not _matches(path, old):
                raise ValueError(f"Export collision during recovery at {path}")
        elif old and not _matches(backup, old):
            raise ValueError(f"Previous export differs from its recorded hashes: {backup}")
        remaining.append((path, backup, staged, old))
    for path, backup, staged, old in remaining:
        # An earlier handoff can change the host's receipt or pin declaration.
        replacing = path.exists() or path.is_symlink()
        if replacing:
            if not old or not _matches(path, old):
                raise ValueError(f"Export collision during recovery at {path}")
            _check_host_transaction(catalog, root, target, before, after, (path.name,))
            path.replace(backup)
        try:
            if old and not _matches(backup, old):
                raise ValueError(f"Previous export changed during recovery: {backup}")
            if path.exists() or path.is_symlink():
                raise ValueError(f"Export collision during recovery at {path}")
            _check_host_transaction(catalog, root, target, before, after, (path.name,))
        except OSError, ValueError:
            if replacing and not path.exists(follow_symlinks=False):
                backup.rename(path)
            raise
        staged.rename(path)
    for slug in changed:
        backup = pending / "previous" / slug
        old = old_skills.get(slug)
        if backup.exists() and (not old or not _matches(backup, old)):
            raise ValueError(f"Previous export changed during recovery: {backup}")
    if _manifest(root, target) not in (before, after):
        raise ValueError(f"Install manifest changed during export: {root / _MANIFEST}")
    with tempfile.TemporaryDirectory(prefix=".aii-skills-manifest-", dir=root) as directory:
        receipt = Path(directory) / "manifest.json"
        receipt.write_bytes(_json_bytes(after))
        _check_host_transaction(catalog, root, target, before, after, affected)
        receipt.replace(root / _MANIFEST)
    with tempfile.TemporaryDirectory(prefix=".aii-skills-complete-", dir=root) as directory:
        pending.replace(Path(directory) / "transaction")


def _commit(
    catalog: Catalog,
    root: Path,
    target: str,
    before: dict | None,
    after: dict,
    changes: dict,
    promotion: list[str],
) -> None:
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".aii-skills-stage-", dir=root) as directory:
        stage = Path(directory) / "transaction"
        (stage / "previous").mkdir(parents=True)
        (stage / "next").mkdir()
        for slug, files in changes.items():
            skill = stage / "next" / slug
            skill.mkdir()
            for name, content in files.items():
                path = skill / name
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(content)
        journal = {
            "schema": "aii-skills-transaction/v1",
            "before": before,
            "after": after,
            "changes": sorted(changes),
        }
        if promotion:
            journal["promotion"] = promotion
        (stage / "journal.json").write_bytes(_json_bytes(journal))
        stage.rename(root / _PENDING)
    _recover(catalog, root, target, journal)


def _destination(target: str, out: Path) -> Path:
    if target not in TARGETS:
        raise ValueError(f"Unknown export target: {target}")
    root = Path(os.path.abspath(out)) / TARGETS[target]
    _reject_symlinks(root)
    return root


def _report(root: Path, target: str, entries: dict, *, dry_run: bool, pending: bool) -> dict:
    return {
        "target": target,
        "paths": [str(root / slug) for slug in entries],
        "new": sum(status == "new" for status in entries.values()),
        "updated": sum(status == "upgradable" for status in entries.values()),
        "dry_run": dry_run,
        "pending_recovery": pending,
        "entries": [{"skill_id": slug, "status": status} for slug, status in entries.items()],
    }


def export_status(
    catalog: Catalog,
    target: str,
    out: Path,
    skills: list[dict],
    sources: dict,
    *,
    selection: dict | None = None,
) -> dict:
    """Inspect selected skill installations without changing the destination."""
    root = _destination(target, out)
    pending = _inspect_pending(root, target) is not None
    before = _manifest(root, target)
    retired, guides, legacy = _host_metadata(catalog, root, target, before)
    entries, changes, _ = _prepare(
        root, target, _bundle(catalog, skills, sources), before, guides=guides, legacy=legacy
    )
    if changes and target == "portable" and _manifest_pin(root):
        entries.update(dict.fromkeys(changes, "host-refresh"))
    return {
        **_report(root, target, entries, dry_run=True, pending=pending),
        **_review_selection(
            catalog, selection, entries, before or {}, propose=False, retired=retired
        ),
    }


def export_skills(
    catalog: Catalog,
    target: str,
    out: Path,
    skills: list[dict],
    sources: dict,
    *,
    dry_run: bool = False,
    upgrade: bool = False,
    selection: dict | None = None,
) -> dict:
    root = _destination(target, out)
    content = _bundle(catalog, skills, sources)
    journal = _inspect_pending(root, target)
    if journal is not None:
        if dry_run:
            return export_status(catalog, target, out, skills, sources, selection=selection)
        _recover(catalog, root, target, journal)
    before = _manifest(root, target)
    retired, guides, legacy = _host_metadata(catalog, root, target, before)
    entries, changes, after = _prepare(root, target, content, before, guides=guides, legacy=legacy)
    for slug, state in entries.items():
        if state in {"conflict", "modified", "missing", "host-refresh"}:
            raise ValueError(f"Export collision at {root / slug}: {state}")
        if state == "upgradable" and not upgrade:
            raise ValueError(f"Export collision at {root / slug}: use --upgrade for managed files")
    review = _review_selection(
        catalog, selection, entries, after, propose=legacy is None, retired=retired
    )
    if selection is not None and legacy is None and (changes or "unchanged" in entries.values()):
        after.setdefault("evidence", {})
    if changes or (before or {}).get("evidence") != after.get("evidence"):
        # Recovery verifies newly bound payload even when no skill files are staged.
        affected = _new_evidence_skills(before, after)
        affected.update(changes)
        _check_host_transaction(catalog, root, target, before, after, affected)
        if not dry_run:
            # A newly managed selection may rely on payload that is not staged or run-bound.
            promotion = (
                [slug for slug, state in entries.items() if state == "unchanged"]
                if _initializes_evidence(before, after)
                else []
            )
            _commit(catalog, root, target, before, after, changes, promotion)
    return {**_report(root, target, entries, dry_run=dry_run, pending=False), **review}
