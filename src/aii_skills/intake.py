"""Validate and compare reviewed public skill sources without running upstream code."""

import hashlib
import json
import re
from functools import cache
from pathlib import Path, PurePosixPath
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener

_IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_REPOSITORY = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+")
_PATH_SEGMENT = re.compile(r"[A-Za-z0-9_.-]+")
_LICENSE = re.compile(r"[A-Za-z0-9-.]+")
_MAX_LOCAL_BYTES = 1024 * 1024
_MAX_RESPONSE_BYTES = 32 * 1024 * 1024
_COPY_MODES = {"adapt", "vendor"}
_APPROVED_COPY_LICENSES = {"Apache-2.0", "CC-BY-4.0", "MIT"}


def _require_string(row, key, pattern):
    value = row.get(key)
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(f"Invalid source {key}: {value!r}")
    return value


def _safe_path(value):
    if not isinstance(value, str) or any(
        part in {"", ".", ".."} or not _PATH_SEGMENT.fullmatch(part) for part in value.split("/")
    ):
        raise ValueError(f"Unsafe source path: {value!r}")
    return PurePosixPath(value)


def _digest(row, key, length):
    return _require_string(row, key, re.compile(f"[0-9a-f]{{{length}}}"))


def _read_local(root, path):
    location = root
    for component in path.parts:
        location /= component
        if location.is_symlink():
            raise ValueError(f"Symlink in intake data: {path}")
    if not location.is_file():
        raise ValueError(f"Missing intake file: {path}")
    with location.open("rb") as handle:
        contents = handle.read(_MAX_LOCAL_BYTES + 1)
    if len(contents) > _MAX_LOCAL_BYTES:
        raise ValueError(f"Intake file exceeds the size limit: {path}")
    return contents


def _check_payload(data_dir, path, sha256, blob_sha1):
    contents = _read_local(data_dir, path)
    git_header = f"blob {len(contents)}\0".encode("ascii")
    actual_blob = hashlib.sha1(git_header + contents, usedforsecurity=False).hexdigest()
    if hashlib.sha256(contents).hexdigest() != sha256 or actual_blob != blob_sha1:
        raise ValueError(f"Checksum mismatch: {path}")


def _validate_source(row, data_dir):
    if not isinstance(row, dict):
        raise ValueError("Each source must be a JSON object")
    _require_string(row, "id", _IDENTIFIER)
    repository = _require_string(row, "repository", _REPOSITORY)
    _safe_path(repository)
    _digest(row, "revision", 40)
    _safe_path(row.get("path"))
    _safe_path(row.get("license_path"))
    sha256 = _digest(row, "sha256", 64)
    blob_sha1 = _digest(row, "git_blob_sha1", 40)
    license_sha256 = _digest(row, "license_sha256", 64)
    license_blob_sha1 = _digest(row, "license_git_blob_sha1", 40)
    license_id = _require_string(row, "license", _LICENSE)
    pack = _require_string(row, "pack", _IDENTIFIER)
    _require_string(row, "skill_id", _IDENTIFIER)
    if not isinstance(row.get("review"), str) or not row["review"].strip():
        raise ValueError(f"Source review is missing: {row['id']}")

    mode = row.get("mode")
    if mode == "reference":
        if {"payload", "license_file"} & row.keys():
            raise ValueError(f"Reference source contains copied material: {row['id']}")
        return
    if not isinstance(mode, str) or mode not in _COPY_MODES:
        raise ValueError(f"Invalid intake mode: {mode!r}")
    if license_id not in _APPROVED_COPY_LICENSES:
        raise ValueError(f"Intake copies require a reviewed redistribution license: {row['id']}")

    payload = _safe_path(row.get("payload"))
    license_file = _safe_path(row.get("license_file"))
    for path in (payload, license_file):
        if len(path.parts) < 3 or path.parts[:2] != ("upstream", pack):
            raise ValueError(f"Intake file is outside its pack: {path}")
    if payload == license_file:
        raise ValueError(f"Source payload and license must be distinct: {row['id']}")
    _check_payload(data_dir, payload, sha256, blob_sha1)
    _check_payload(data_dir, license_file, license_sha256, license_blob_sha1)


def validate_sources(data_dir: Path) -> dict:
    """Return the parsed lock after checking pins, rights fields, and copied bytes."""
    lock = json.loads(_read_local(data_dir, PurePosixPath("sources.json")))
    if not isinstance(lock, dict) or lock.get("schema") != "aii-sources/v1":
        raise ValueError("Unsupported source lock schema")
    sources = lock.get("sources")
    if not isinstance(sources, list):
        raise ValueError("Source lock must contain a sources array")

    ids = set()
    pins = set()
    for row in sources:
        _validate_source(row, data_dir)
        pin = (row["repository"].casefold(), row["revision"], row["path"])
        if row["id"] in ids or pin in pins:
            raise ValueError(f"Duplicate source ID or pinned path: {row['id']}")
        ids.add(row["id"])
        pins.add(pin)
    return lock


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class _PublicMetadata:
    """Read public GitHub metadata with a short-lived per-request cache."""

    def __init__(self):
        self.opener = build_opener(_NoRedirect())
        self.get = cache(self._get)

    def _get(self, path):
        request = Request(
            f"https://api.github.com/{path}",
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "aii-skills-public-source-review",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        try:
            with self.opener.open(request, timeout=10) as response:
                content = response.read(_MAX_RESPONSE_BYTES + 1)
        except HTTPError as error:
            raise ValueError(f"GitHub metadata request failed (HTTP {error.code})") from error
        except (OSError, URLError) as error:
            raise ValueError("GitHub metadata request was unavailable") from error
        if len(content) > _MAX_RESPONSE_BYTES:
            raise ValueError("GitHub metadata response exceeded its size limit")
        data = json.loads(content)
        if not isinstance(data, dict):
            raise ValueError("Invalid GitHub metadata response")
        return data

    def public_head(self, repository):
        metadata = self.get(f"repos/{repository}")
        if (
            metadata.get("private") is not False
            or str(metadata.get("full_name", "")).casefold() != repository.casefold()
            or metadata.get("visibility") != "public"
        ):
            raise ValueError("Repository visibility or identity could not be confirmed")
        branch = _safe_path(metadata.get("default_branch"))
        head = self.get(f"repos/{repository}/git/ref/heads/{quote(str(branch), safe='/')}")
        ref = head.get("object")
        if not isinstance(ref, dict) or ref.get("type") != "commit":
            raise ValueError("GitHub did not return a default-branch commit")
        return _digest(ref, "sha", 40)

    def _walk_tree(self, endpoint, path):
        parent = self.get(endpoint)
        entry = None
        parts = PurePosixPath(path).parts
        for index, part in enumerate(parts):
            entry = next((item for item in parent["tree"] if item["path"] == part), None)
            if entry is None or index == len(parts) - 1:
                break
            if entry.get("type") != "tree":
                return None
            sha = _digest(entry, "sha", 40)
            endpoint = f"{endpoint.rsplit('/', 1)[0]}/{sha}"
            parent = self.get(endpoint)
        return entry

    def blob(self, repository, revision, path):
        endpoint = f"repos/{repository}/git/trees/{revision}"
        tree = self.get(f"{endpoint}?recursive=1")
        if tree.get("truncated"):
            entry = self._walk_tree(endpoint, path)
        else:
            entry = next((item for item in tree["tree"] if item["path"] == path), None)
        if entry is None:
            raise ValueError(f"Source path is unavailable at {revision}: {path}")
        if entry.get("type") != "blob" or entry.get("mode") != "100644":
            raise ValueError(f"Source path is not a regular, non-executable file: {path}")
        return _digest(entry, "sha", 40)


def _compare_source(row, api):
    repository = row["repository"]
    head = api.public_head(repository)
    candidates = {}
    changed_paths = []
    for path_key, digest_key in (
        ("path", "git_blob_sha1"),
        ("license_path", "license_git_blob_sha1"),
    ):
        path = row[path_key]
        pinned = api.blob(repository, row["revision"], path)
        if pinned != row[digest_key]:
            return {"status": "rejected", "detail": f"Pinned Git object differs: {path}"}
        candidate = api.blob(repository, head, path)
        candidates[path_key] = candidate
        if candidate != pinned:
            changed_paths.append(path)

    status = "unchanged"
    if changed_paths:
        status = "review-required"
    elif head != row["revision"]:
        status = "same-content"
    return {
        "status": status,
        "candidate_revision": head,
        "candidate_blobs": candidates,
        "changed_paths": changed_paths,
    }


def plan_sources(data_dir: Path, *, online: bool = False) -> dict:
    """Describe pinned sources or compare them to current public metadata."""
    lock = validate_sources(data_dir)
    api = _PublicMetadata() if online else None
    entries = []
    for row in lock["sources"]:
        entry = {
            key: row[key]
            for key in ("id", "repository", "revision", "path", "license", "mode", "pack")
        }
        entry["status"] = "pinned"
        if api is not None:
            try:
                entry.update(_compare_source(row, api))
            except (KeyError, TypeError, ValueError) as error:
                entry.update(status="unavailable", detail=str(error))
        entries.append(entry)
    return {"schema": "aii-source-plan/v1", "online": online, "sources": entries}
