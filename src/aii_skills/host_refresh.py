"""Build a reviewed refresh patch for an existing portable repository bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path, PurePosixPath

from aii_skills.catalog import DIGEST, SKILL_ID, Catalog
from aii_skills.export import (
    _MANIFEST,
    _PENDING,
    _json_bytes,
    _manifest,
    _matches,
    _read_json,
    _reject_symlinks,
    _review_selection,
    export_skills,
)
from aii_skills.host_evidence import declaration, pin_preview
from aii_skills.host_guides import guide_rows
from aii_skills.intake import validate_sources
from aii_skills.routing import qualification

_SOURCE = "ActiveInferenceInstitute/aii-active-inference-skills"
_SOURCE_URL = f"https://github.com/{_SOURCE}"
_COMMIT = re.compile(r"[0-9a-f]{40}")
_REPOSITORY = re.compile(r"[\w.-]+/[\w.-]+", re.ASCII)
_GUIDES = {"README.md", "AGENTS.md", "references/README.md", "references/AGENTS.md"}


def _git(checkout: Path, *args: str, patch: bytes | None = None, accepted=(0,)) -> bytes:
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    result = subprocess.run(
        ["git", "-C", str(checkout), *args],
        input=patch,
        capture_output=True,
        env={**env, "GIT_OPTIONAL_LOCKS": "0"},
        check=False,
    )
    if result.returncode not in accepted:
        raise ValueError(f"Git {args[0]} failed: {result.stderr.decode(errors='replace').strip()}")
    return result.stdout


def _checkout(path: Path, commit: str) -> Path:
    _reject_symlinks(path.absolute())
    checkout = path.resolve(strict=True)
    if (
        not _COMMIT.fullmatch(commit)
        or Path(os.fsdecode(_git(checkout, "rev-parse", "--show-toplevel").rstrip())) != checkout
        or _git(checkout, "rev-parse", "HEAD").decode().strip() != commit
    ):
        raise ValueError(f"Use the checkout root at the exact reviewed revision: {path}")
    return checkout


def _bundle_path(value: str) -> PurePosixPath:
    path = PurePosixPath(value)
    if (
        not path.parts
        or path.is_absolute()
        or path.as_posix() != value
        or any(part.casefold() in {"..", ".git"} for part in path.parts)
        or "\\" in value
        or any(ord(character) < 32 or ord(character) == 127 for character in value)
    ):
        raise ValueError(f"Invalid checkout-relative bundle path: {value!r}")
    return path


def _tracked_files(
    host: Path, prefixes: set[str], *, allow_executable: bool = False
) -> dict[str, bytes]:
    records = _git(
        host, "--literal-pathspecs", "ls-tree", "-r", "-z", "HEAD", "--", *sorted(prefixes)
    )
    tracked = {}
    for record in records.rstrip(b"\0").split(b"\0"):
        header, _, path = record.partition(b"\t")
        if header.startswith(b"100644 blob ") or (
            allow_executable and header.startswith(b"100755 blob ")
        ):
            tracked[os.fsdecode(path)] = header.split()[-1]
    return tracked


def _read_base(host: Path, path: str, tracked: dict[str, bytes]) -> bytes:
    candidate = host / path
    _reject_symlinks(candidate)
    if path not in tracked or not candidate.is_file():
        raise ValueError(f"Expected a tracked regular file: {path}")
    live = candidate.read_bytes()
    blob = f"blob {len(live)}\0".encode() + live
    if hashlib.sha1(blob, usedforsecurity=False).hexdigest().encode() != tracked[path]:
        raise ValueError(f"File differs from the reviewed checkout: {path}")
    return live


def _ids(value: object) -> set[str]:
    if not isinstance(value, list) or not all(
        isinstance(slug, str) and SKILL_ID.fullmatch(slug) for slug in value
    ):
        raise ValueError("Invalid receipt skill IDs")
    if len(set(value)) != len(value):
        raise ValueError("Duplicate receipt skill IDs")
    return set(value)


def _flat(skills: dict) -> dict[str, str]:
    return {
        f"{slug}/{name}": digest for slug, files in skills.items() for name, digest in files.items()
    }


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


def _public_selection(receipt: dict, repository: str, prior_ids: set[str]) -> str:
    if receipt.get("schema") == "aii-host-skill-bundle/v1":
        selection = receipt.get("selection")
        source = receipt.get("skills_source")
        if (
            str(receipt.get("host_repository")).casefold() != repository.casefold()
            or not _COMMIT.fullmatch(str(receipt.get("host_baseline")))
            or not isinstance(source, dict)
            or source.get("repository") != _SOURCE
            or not isinstance(selection, dict)
            or _ids(receipt.get("selected_ids")) != prior_ids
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
    if (
        str(selection.get("repository")).casefold() != repository.casefold()
        or direct & prerequisites
        or direct | prerequisites != prior_ids
    ):
        raise ValueError("Public repository selection differs from the managed manifest")
    return old_commit


def _selection(
    catalog: Catalog, repository: str, receipt: dict, private: bool, manifest: bytes, prior: dict
) -> tuple[list[dict], dict, str]:
    if private:
        source = receipt.get("source")
        selected = _ids(receipt.get("selected_skills"))
        if (
            receipt.get("schema") != "aii-private-supplement/v1"
            or not isinstance(source, dict)
            or source.get("repository") != _SOURCE_URL
            or receipt.get("profile_qualification") != "manual-public-procedure-selection"
            or receipt.get("run_ids") != []
            or receipt.get("managed_manifest_sha256") != hashlib.sha256(manifest).hexdigest()
            or receipt.get("files") != _flat(prior)
            or _ids(receipt.get("resolved_skills")) != set(prior)
            or not selected
            or not selected <= prior.keys()
        ):
            raise ValueError("Explicit-selection bundle receipt differs from the managed payload")
        return catalog.selected([], sorted(selected)), {}, source.get("revision", "")
    old_commit = _public_selection(receipt, repository, set(prior))
    skills, selection = catalog.repository_bundle(repository)
    return skills, selection, old_commit


def _review_legacy_selection(
    catalog: Catalog,
    previous: dict,
    selection: dict,
    manifest: dict,
    next_skills: dict,
    *,
    host_commit: str,
    old_commit: str,
) -> dict:
    history = previous.get("legacy_evidence", {})
    changed = (
        {slug for slug, files in manifest["skills"].items() if next_skills[slug] != files}
        if "evidence" not in manifest
        else set()
    )
    if not changed and not history:
        return selection

    runs = {run["id"]: run for run in catalog.runs}
    if changed:
        # The old receipt names the runs but not their full inputs. Keep its claims
        # at their original pins rather than constructing managed bindings from a new catalog.
        history = dict(history)
        for route in previous.get("routes", []):
            if changed.isdisjoint(route["skills"]):
                continue
            for run_id in route["run_ids"]:
                run = runs.get(run_id)
                if (
                    run is None
                    or run["skill_id"] in changed
                    or run["skill_id"] not in route["skills"]
                ):
                    history.setdefault(
                        run_id,
                        {
                            "host_commit": host_commit,
                            "catalog_revision": old_commit,
                            "route": route,
                        },
                    )
    if not history:
        return selection

    routes = []
    for route in selection["routes"]:
        compatible = [run_id for run_id in route["run_ids"] if run_id not in history]
        routes.append(
            {
                **route,
                "run_ids": compatible,
                "qualification": qualification(runs[run_id]["status"] for run_id in compatible),
            }
        )
    return {**selection, "routes": routes, "legacy_evidence": history}


def _new_receipt(
    receipt: dict,
    selection: dict,
    host_commit: str,
    catalog_commit: str,
    manifest: bytes,
    skills: dict,
) -> bytes:
    if receipt.get("schema") == "aii-private-supplement/v1":
        updated = {
            **receipt,
            "source": {**receipt["source"], "revision": catalog_commit},
            "resolved_skills": sorted(skills),
            "managed_manifest_sha256": hashlib.sha256(manifest).hexdigest(),
            "files": _flat(skills),
        }
    elif receipt.get("schema") == "aii-host-skill-bundle/v1":
        updated = {
            **receipt,
            "skills_source": {**receipt["skills_source"], "commit": catalog_commit},
            "selected_ids": sorted(skills),
            "selection": {**receipt["selection"], **selection},
        }
        if updated != receipt:
            updated["host_baseline"] = host_commit
    else:
        updated = {**receipt, **selection, "catalog_revision": catalog_commit}
    return _json_bytes(updated) if updated != receipt else b""


def _updated_guide(
    content: bytes, old_commit: str, catalog_commit: str, prefix: str, added: list[dict]
) -> bytes:
    source = f"{_SOURCE_URL}/tree/"
    old_link, new_link = source + old_commit, source + catalog_commit
    guide = content.decode()
    for length in (12, 40):
        label = re.compile(
            rf"(?<![a-zA-Z0-9])(?P<tick>`?){old_commit[:length]}(?P=tick)\]\({re.escape(old_link)}\)"
        )
        guide = label.sub(rf"\g<tick>{catalog_commit[:length]}\g<tick>]({new_link})", guide)
    guide = guide.replace(old_link, new_link)
    guide = guide.replace(f'= "{old_commit}"', f'= "{catalog_commit}"')
    links = []
    for skill in added:
        path = f"{prefix}{skill['id']}/SKILL.md"
        if f"]({path})" not in guide:
            links.append(f"- [{skill['title']}]({path})")
    if links:
        heading = "\n## Additional procedures\n\n"
        if heading in guide:
            guide = guide.replace(heading, heading + "\n".join(links) + "\n", 1)
        else:
            guide = guide.rstrip() + "\n" + heading + "\n".join(links) + "\n"
    return guide.encode()


def _review_patch(
    scratch: Path, host: Path, before: dict[str, bytes], after: dict[str, bytes]
) -> tuple[list[str], bytes]:
    changed = sorted(
        path for path in before.keys() | after.keys() if before.get(path) != after.get(path)
    )
    if not changed:
        return [], b""
    for name, files in (("old", before), ("new", after)):
        (scratch / name).mkdir()
        for path in changed:
            if path in files:
                destination = scratch / name / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(files[path])
                if path in before and (host / path).stat().st_mode & 0o100:
                    destination.chmod(0o755)
    patch = _git(
        scratch,
        "-c",
        "core.autocrlf=false",
        "diff",
        "--no-index",
        "--binary",
        "--full-index",
        "--no-ext-diff",
        "--no-textconv",
        "--no-renames",
        "--src-prefix=a/",
        "--dst-prefix=b/",
        "--",
        "old",
        "new",
        accepted=(1,),
    )
    _git(host, "apply", "--check", "--index", "-p2", "-", patch=patch)
    return changed, patch


def plan_refresh(
    catalog: Catalog,
    checkout: Path,
    bundle: str,
    repository: str,
    host_commit: str,
    catalog_commit: str,
) -> tuple[dict, bytes]:
    """Verify the existing bundle and produce a patch without editing the checkout."""
    host = _checkout(checkout, host_commit)
    origin = _git(host, "config", "--get", "remote.origin.url").decode().strip()
    remote = re.fullmatch(r"(?:https://github\.com/|git@github\.com:)(.+?)(?:\.git)?/?", origin)
    if (
        not _REPOSITORY.fullmatch(repository)
        or not remote
        or remote[1].casefold() != repository.casefold()
    ):
        raise ValueError("The requested repository must match the checkout's GitHub origin")
    if not _COMMIT.fullmatch(catalog_commit):
        raise ValueError("Specify the full Skills catalog revision")

    relative = _bundle_path(bundle)
    root = host / relative
    _reject_symlinks(root)
    pending = root / _PENDING
    if pending.exists(follow_symlinks=False):
        raise ValueError(f"Recover the existing exporter transaction first: {pending}")

    private_receipt = relative.parent / "bundle-receipt.json"
    public_receipt = relative / "repository-selection.json"
    public = (host / public_receipt).exists(follow_symlinks=False)
    private = (host / private_receipt).exists(follow_symlinks=False)
    if public == private:
        raise ValueError(
            "Expected exactly one existing public or explicit-selection bundle receipt"
        )
    receipt_path = str(private_receipt if private else public_receipt)
    guide_path = str((relative.parent if private else relative) / "README.md")
    manifest_path = str(relative / _MANIFEST)
    pin_path = str(PurePosixPath(guide_path).with_name("refresh-pins.json"))
    tracked = _tracked_files(host, {bundle, receipt_path, guide_path, pin_path})
    config = None
    if pin_path in tracked or (host / pin_path).exists(follow_symlinks=False):
        config = declaration(_read_base(host, pin_path, tracked))
        validator = _bundle_path(config["path"])
        if validator.is_relative_to(relative) or str(validator) in {
            pin_path,
            guide_path,
            receipt_path,
        }:
            raise ValueError("Declare a separate host validation file outside the payload")
        tracked.update(_tracked_files(host, {str(validator)}, allow_executable=True))
    prior_receipt = _read_base(host, receipt_path, tracked)
    manifest = _read_base(host, manifest_path, tracked)
    receipt = _read_json(host / receipt_path)
    prior_manifest = _manifest(root, "portable")
    if prior_manifest is None or not prior_manifest["skills"]:
        raise ValueError("Expected a nonempty managed portable payload")
    prior = prior_manifest["skills"]
    selected, selection, old_commit = _selection(
        catalog, repository, receipt, private, manifest, prior
    )
    if not isinstance(old_commit, str) or not _COMMIT.fullmatch(old_commit):
        raise ValueError("Invalid prior catalog revision in the bundle receipt")
    guides = _guides(receipt.get("host_guides", {}), prior)
    before = {manifest_path: manifest, receipt_path: prior_receipt}
    owned = {*before, pin_path}
    if config:
        owned.add(config["path"])
    for slug, files in prior.items():
        expected = {**files, **guides.get(slug, {})}
        if not _matches(root / slug, expected):
            raise ValueError(
                f"Managed files or host guides differ from their prior inventory: {bundle}/{slug}"
            )
        for name in expected:
            path = f"{bundle}/{slug}/{name}"
            content = _read_base(host, path, tracked)
            if name in files:
                before[path] = content
            owned.add(path)

    selected_ids = {skill["id"] for skill in selected}
    if removed := prior.keys() - selected_ids:
        raise ValueError(f"Review managed skill removal separately: {', '.join(sorted(removed))}")
    added = [skill for skill in selected if skill["id"] not in prior]
    occupied = {path.name.casefold() for path in root.iterdir()}
    for skill in added:
        if skill["id"].casefold() in occupied:
            raise ValueError(f"New skill collides with a local path: {root / skill['id']}")
    if (host / guide_path).exists(follow_symlinks=False):
        owned.add(guide_path)
    if _git(
        host, "--literal-pathspecs", "diff", "--cached", "--name-only", "HEAD", "--", *sorted(owned)
    ):
        raise ValueError("The index already contains changes to the existing bundle")

    with tempfile.TemporaryDirectory(prefix="aii-host-refresh-") as temporary:
        scratch = Path(temporary).resolve()
        export_skills(
            catalog, "portable", scratch / "payload", selected, validate_sources(catalog.data_dir)
        )
        exported = scratch / "payload" / "skills"
        next_manifest = (exported / _MANIFEST).read_bytes()
        next_install = _manifest(exported, "portable")
        assert next_install is not None
        next_skills = next_install["skills"]
        if public:
            selection = _review_legacy_selection(
                catalog,
                receipt.get("selection", receipt),
                selection,
                prior_manifest,
                next_skills,
                host_commit=host_commit,
                old_commit=old_commit,
            )
        review = {}
        # An empty history still marks an install as managed.
        if "evidence" in prior_manifest:
            next_install["evidence"] = prior_manifest["evidence"]
            review = _review_selection(
                catalog, selection or None, dict.fromkeys(next_skills, "unchanged"), next_install
            )
            selection = review.get("repository_selection", selection)
            next_manifest = _json_bytes(next_install)
        after = {
            **{f"{bundle}/{path}": (exported / path).read_bytes() for path in _flat(next_skills)},
            manifest_path: next_manifest,
            receipt_path: _new_receipt(
                receipt, selection, host_commit, catalog_commit, next_manifest, next_skills
            )
            or before[receipt_path],
        }
        pins = {"status": "undeclared"}
        if config:
            path = config["path"]
            before[path] = _read_base(host, path, tracked)
            pins, after[path] = pin_preview(
                config,
                before[path],
                {
                    "manifest": (manifest, next_manifest),
                    "receipt": (prior_receipt, after[receipt_path]),
                },
            )
        status = "absent"
        guide_review = None
        if (host / guide_path).exists(follow_symlinks=False):
            before[guide_path] = _read_base(host, guide_path, tracked)
            status, rows, guide_review = guide_rows(
                before[guide_path],
                bundle,
                receipt.get("selection", receipt),
                selection,
                before,
                after,
                (old_commit, catalog_commit),
            )
            after[guide_path] = (
                rows
                if guide_review is not None
                else _updated_guide(
                    rows,
                    old_commit,
                    catalog_commit,
                    f"{relative.name}/" if private else "",
                    added,
                )
            )
        changed, patch = _review_patch(scratch, host, before, after)
    return {
        "repository": repository,
        "bundle": bundle,
        "host_commit": host_commit,
        "catalog_commit": catalog_commit,
        "skill_ids": sorted(selected_ids),
        "changed_paths": changed,
        "host_pins": pins,
        "reader_rows": status,
        **review,
        **({"reader_guide_review": {"path": guide_path, **guide_review}} if guide_review else {}),
    }, patch


def _publish_patch(path: Path, patch: bytes, checkouts: tuple[Path, ...]) -> None:
    _reject_symlinks(path.absolute())
    destination = path.resolve()
    if any(destination.is_relative_to(checkout.resolve()) for checkout in checkouts):
        raise ValueError("Choose a scratch patch path outside both checkouts")
    with tempfile.TemporaryDirectory(
        prefix=".aii-host-refresh-", dir=destination.parent
    ) as directory:
        staged = Path(directory) / "patch"
        staged.write_bytes(patch)
        os.link(staged, destination)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, required=True)
    parser.add_argument(
        "--bundle", required=True, help="Portable payload path relative to the host checkout"
    )
    parser.add_argument(
        "--repository", required=True, help="GitHub OWNER/REPO matching the host origin"
    )
    parser.add_argument("--host-commit", required=True)
    parser.add_argument("--catalog-commit", required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--dry-run",
        action="store_true",
        help="Print verified changes without writing a patch (default)",
    )
    mode.add_argument("--patch", type=Path, help="Write a new patch outside both checkouts")
    args = parser.parse_args()
    try:
        source = _checkout(Path(__file__).resolve().parents[2], args.catalog_commit)
        if _git(source, "status", "--porcelain", "--untracked-files=normal"):
            raise ValueError("Use a clean Skills source checkout")
        report, patch = plan_refresh(
            Catalog(),
            args.checkout,
            args.bundle,
            args.repository,
            args.host_commit,
            args.catalog_commit,
        )
        if _checkout(source, args.catalog_commit) != source or _git(
            source, "status", "--porcelain", "--untracked-files=normal"
        ):
            raise ValueError("The reviewed Skills source changed during refresh planning")
        if args.patch and patch:
            _publish_patch(args.patch, patch, (source, args.checkout))
            report["patch"] = str(args.patch)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Host refresh stopped: {error}\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
