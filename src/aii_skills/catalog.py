"""Read and verify the offline skills, repository routes, and evidence."""

from __future__ import annotations

import difflib
import hashlib
import json
import re
from collections import Counter
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
from urllib.parse import quote, urlsplit

from aii_skills.routing import AUDIENCES, RUNTIMES, RouteFilters, qualification, relevance

DATA = Path(__file__).with_name("data")
SKILL_ID = re.compile(r"aii-[a-z0-9]+(?:-[a-z0-9]+)*\Z")
REPOSITORY = re.compile(r"ActiveInferenceInstitute/[A-Za-z0-9_.-]+\Z")
REVISION = re.compile(r"[a-f0-9]{40}\Z")
DIGEST = re.compile(r"[a-f0-9]{64}\Z")
TASK_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
REFERENCE = re.compile(r"references/[a-z0-9]+(?:-[a-z0-9]+)*\.md")
_REFERENCE_LINK = re.compile(r"\]\((?:\./)?(references/[^)\s]+)\)")
_REPOSITORY_GUIDES = {"README.md", "AGENTS.md"}
CATEGORIES = ("learn", "model", "apply", "audit", "maintain")


def load_json(path: Path, schema: str) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"{path}: {error}") from error
    if not isinstance(value, dict) or value.get("schema") != schema:
        raise ValueError(f"{path}: expected schema {schema}")
    return value


def rows(data_dir: Path, name: str, schema: str, key: str) -> list[dict]:
    values = load_json(data_dir / name, schema).get(key)
    if not isinstance(values, list) or any(not isinstance(row, dict) for row in values):
        raise ValueError(f"{name}: expected an array of {key}")
    return values


def _string(row: dict, field: str) -> str:
    value = row.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{row.get('id') or row.get('name')}: missing {field}")
    return value


def _strings(row: dict, field: str) -> list[str]:
    value = row.get(field)
    if not isinstance(value, list) or any(not isinstance(s, str) or not s.strip() for s in value):
        raise ValueError(f"{row.get('id') or row.get('name')}: expected an array of {field}")
    return value


def validate_skill(skill: dict) -> None:
    slug = _string(skill, "id")
    description = _string(skill, "description")
    _string(skill, "title")
    if skill.get("draft"):
        raise ValueError(f"{slug}: finish draft before generation")
    if not SKILL_ID.fullmatch(slug) or len(slug) > 64:
        raise ValueError(f"Invalid Agent Skills identifier: {slug}")
    if len(description) > 1024 or "\n" in description or "\r" in description:
        raise ValueError(f"{slug}: description must be a single line of at most 1024 characters")
    if skill.get("category") not in CATEGORIES:
        raise ValueError(f"{slug}: unknown category")
    for field in ("inputs", "outputs", "keywords", "sources", "prerequisites"):
        _strings(skill, field)
    for field in ("inputs", "outputs", "keywords", "sources"):
        if not skill[field]:
            raise ValueError(f"{slug}: {field} must be nonempty")
    for source in skill["sources"]:
        url = urlsplit(source)
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError(f"{slug}: invalid public source URL {source}")


def reference_paths(skill_dir: Path) -> dict[str, Path]:
    """Find authored or packaged reference modules and exclude repository guides."""
    directory = skill_dir / "references"
    if skill_dir.is_symlink() or directory.is_symlink():
        raise ValueError(f"Symbolic link in skill reference path: {directory}")
    if not directory.exists():
        return {}
    if not directory.is_dir():
        raise ValueError(f"Expected a references directory: {directory}")
    paths = {}
    for path in sorted(directory.iterdir()):
        name = f"references/{path.name}"
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Expected a regular reference file: {path}")
        if path.name in _REPOSITORY_GUIDES:
            continue
        if not REFERENCE.fullmatch(name):
            raise ValueError(f"Invalid skill reference path: {path}")
        paths[name] = path
    return paths


def verify_reference_links(content: str, names: set[str], source: Path) -> None:
    links = set(_REFERENCE_LINK.findall(content))
    if links != names:
        raise ValueError(
            f"{source}: skill reference link mismatch "
            f"(missing files: {sorted(links - names)}, unlinked files: {sorted(names - links)})"
        )


def repository_url(row: dict) -> str:
    name = row["name"]
    if row.get("revision"):
        return f"https://github.com/{name}/blob/{row['revision']}/{quote(row['path'])}"
    return f"https://github.com/{name}"


def evidence_repository(run: dict) -> str:
    source = urlsplit(_string(run, "source"))
    if source.scheme == "https" and source.netloc == "github.com":
        repository = "/".join(source.path.split("/")[1:3])
    elif source.scheme == "https" and source.netloc == "doi.org" and source.path.startswith("/10."):
        repository = _string(run, "repository")
    else:
        raise ValueError(f"{run['id']}: invalid evidence source URL")
    if not REPOSITORY.fullmatch(repository):
        raise ValueError(f"{run['id']}: invalid evidence repository identity")
    return repository


class Catalog:
    def __init__(self, data_dir: Path = DATA) -> None:
        self.data_dir = data_dir
        manifest = load_json(data_dir / "skills.json", "aii-skills/v1")
        self.skills: list[dict] = manifest["skills"]
        self.repositories = rows(
            data_dir, "repositories.json", "aii-repositories/v1", "repositories"
        )
        self.runs = rows(data_dir, "runs.json", "aii-evidence/v1", "runs")
        self.by_id = {skill["id"]: skill for skill in self.skills}
        self.packs: dict[str, list[str]] = manifest["packs"]
        self.repo_by_name = {row["name"].casefold(): row for row in self.repositories}
        self.task_profiles = rows(data_dir, "routes.json", "aii-routes/v1", "routes")
        self.profiles_by_id = {profile["id"]: profile for profile in self.task_profiles}

    def skill_path(self, skill_id: str) -> Path:
        if skill_id not in self.by_id:
            raise ValueError(f"Unknown skill: {skill_id}")
        return self.data_dir / "skills" / skill_id / "SKILL.md"

    def skill_references(self, skill_id: str) -> dict[str, bytes]:
        """Read exactly the bundled reference bytes verified by the catalog."""
        hashes = self.by_id[skill_id].get("reference_sha256", {})
        if not isinstance(hashes, dict) or any(
            not REFERENCE.fullmatch(name)
            or not isinstance(digest, str)
            or not DIGEST.fullmatch(digest)
            for name, digest in hashes.items()
        ):
            raise ValueError(f"{skill_id}: invalid reference checksums")
        paths = reference_paths(self.skill_path(skill_id).parent)
        if paths.keys() != hashes.keys():
            raise ValueError(f"{skill_id}: reference paths differ from catalog")
        references = {}
        for name, path in paths.items():
            content = path.read_bytes()
            if hashlib.sha256(content).hexdigest() != hashes[name]:
                raise ValueError(f"{skill_id}: {name} differs from catalog")
            if not content.decode("utf-8").strip():
                raise ValueError(f"{skill_id}: empty reference {name}")
            references[name] = content
        return references

    def skill_reference(self, skill_id: str, name: str) -> dict[str, str]:
        """Return the named portable reference after verifying its catalog checksum."""
        if skill_id not in self.by_id:
            raise ValueError(f"No skill named {skill_id!r}")
        path = f"references/{name}.md"
        if not REFERENCE.fullmatch(path):
            raise ValueError("Provide a reference name without an extension")
        if (content := self.skill_references(skill_id).get(path)) is None:
            raise ValueError(f"{skill_id}: unknown reference {name!r}")
        return {
            "skill_id": skill_id,
            "reference": name,
            "sha256": hashlib.sha256(content).hexdigest(),
            "markdown": content.decode("utf-8"),
        }

    def selected(self, packs: list[str], skill_ids: list[str]) -> list[dict]:
        selected_ids = set(skill_ids)
        if not packs and not selected_ids:
            packs = ["core"]
        for pack in packs:
            if pack not in self.packs:
                raise ValueError(f"Unknown pack: {pack}")
            selected_ids.update(self.packs[pack])
        pending = list(selected_ids)
        while pending:
            slug = pending.pop()
            if slug not in self.by_id:
                raise ValueError(f"Unknown skill: {slug}")
            missing = set(self.by_id[slug]["prerequisites"]) - selected_ids
            selected_ids.update(missing)
            pending.extend(missing)
        return [self.by_id[slug] for slug in sorted(selected_ids)]

    def repository_bundle(self, name: str) -> tuple[list[dict], dict]:
        """Select skills and scoped evidence for one exact active repository."""
        owner, _, repository_name = name.partition("/")
        if not owner or not repository_name or "/" in repository_name:
            raise ValueError("--repository requires a full OWNER/REPO name")
        repository = self.show(name)
        if repository["status"] != "active":
            raise ValueError(f"{repository['name']}: repository bundles require an active entry")

        routes = repository["routes"]
        direct = set(repository["skills"])
        for route in routes:
            direct.update(route["skills"])
        if not routes or not direct:
            raise ValueError(f"{repository['name']}: no matching task routes and skills")

        selected = self.selected([], sorted(direct))
        return selected, {
            "repository": repository["name"],
            "revision": repository["revision"],
            "url": repository["url"],
            "direct_skills": sorted(direct),
            "prerequisite_skills": [skill["id"] for skill in selected if skill["id"] not in direct],
            "routes": [
                {
                    "route_id": route["route_id"],
                    "revision": route["revision"],
                    "url": route["url"],
                    "runtime": route.get("runtime"),
                    "skills": route["skills"],
                    "qualification": route["qualification"],
                    "run_ids": route["evidence"],
                }
                for route in routes
            ],
        }

    def task(self, profile: dict) -> dict:
        row = self.repo_by_name[profile["repository"].casefold()]
        runs = {run["id"]: run for run in self.runs}
        selected = [runs[run_id] for run_id in profile["evidence"]]
        return {
            **row,
            **{key: value for key, value in profile.items() if key != "id"},
            "route_id": profile["id"],
            "qualification": qualification(run["status"] for run in selected),
            "runs": selected,
            "url": repository_url({**row, **profile}),
        }

    def show(self, name: str) -> dict:
        if name in self.by_id:
            skill = self.by_id[name]
            return {**skill, "runs": [run for run in self.runs if run["skill_id"] == name]}
        if name in self.profiles_by_id:
            return self.task(self.profiles_by_id[name])
        full_name = name if "/" in name else f"ActiveInferenceInstitute/{name}"
        if row := self.repo_by_name.get(full_name.casefold()):
            return {
                **row,
                "url": repository_url(row),
                "routes": [
                    self.task(profile)
                    for profile in self.task_profiles
                    if profile["repository"] == row["name"]
                ],
            }
        raise ValueError(f"No skill or repository named {name!r}")

    def route(
        self,
        task: str,
        category: str | None,
        limit: int,
        *,
        filters: RouteFilters | None = None,
        explain: bool = False,
    ) -> list[dict]:
        filters = filters or RouteFilters()
        if not task.strip():
            raise ValueError("Provide a task with a repository name or a few keywords")
        if filters.pack not in {"all", *self.packs}:
            raise ValueError(f"Unknown pack: {filters.pack}")
        matches = []
        profiles = [
            profile
            for profile in self.task_profiles
            if filters.allows(profile)
            and any(filters.pack in {"all", self.by_id[slug]["pack"]} for slug in profile["skills"])
        ]
        for skill in self.skills:
            if filters.kind == "repositories" or (category and skill["category"] != category):
                continue
            if filters.pack not in {"all", skill["pack"]}:
                continue
            associated = [profile for profile in profiles if skill["id"] in profile["skills"]]
            if filters.uses_profile and not associated:
                continue
            aliases = skill["keywords"] + skill.get("aliases", [])
            score, why = relevance(task, skill["id"], aliases, skill["title"])
            if score:
                match = self.show(skill["id"])
                if filters.uses_profile:
                    match["routes"] = [self.task(profile) for profile in associated]
                    eligible = {run_id for profile in associated for run_id in profile["evidence"]}
                    match["runs"] = [run for run in match["runs"] if run["id"] in eligible]
                matches.append((score, "skill", skill["id"], match, why))
        if filters.kind != "skills":
            for profile in profiles:
                if category and profile["category"] != category:
                    continue
                score, why = relevance(task, profile["id"], profile["aliases"], profile["task"])
                short = profile["repository"].rsplit("/", 1)[-1]
                if profile["id"].startswith("repo-") and task.casefold() in {
                    short.casefold(),
                    profile["repository"].casefold(),
                }:
                    score, why = 120, [profile["repository"]]
                if score:
                    matches.append((score, "repository", profile["id"], self.task(profile), why))
        matches.sort(key=lambda match: (-match[0], match[1] != "skill", match[2].casefold()))
        results = []
        for score, kind, _, match, why in matches[:limit]:
            row = {"type": kind, "match": match}
            if explain:
                row["explanation"] = {"score": score, "terms": why}
            results.append(row)
        return results

    def verify(self) -> dict:
        if len(self.by_id) != len(self.skills):
            raise ValueError("Duplicate skill identifiers")
        graph: dict[str, list[str]] = {}
        expected_paths = set()
        for skill in self.skills:
            validate_skill(skill)
            slug = skill["id"]
            graph[slug] = skill["prerequisites"]
            unknown = set(graph[slug]) - self.by_id.keys()
            if unknown:
                raise ValueError(f"{slug}: unknown prerequisites {sorted(unknown)}")
            path = self.skill_path(slug)
            expected_paths.add(path)
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"{slug}: missing portable SKILL.md")
            content = path.read_bytes()
            if hashlib.sha256(content).hexdigest() != skill.get("sha256"):
                raise ValueError(f"{slug}: portable file differs from catalog")
            if not content.startswith(f"---\nname: {slug}\n".encode()):
                raise ValueError(f"{slug}: portable frontmatter name mismatch")
            references = self.skill_references(slug)
            verify_reference_links(content.decode("utf-8"), set(references), path)
        actual_paths = set((self.data_dir / "skills").glob("*/SKILL.md"))
        if expected_paths != actual_paths:
            raise ValueError("Unexpected portable skill files")
        try:
            tuple(TopologicalSorter(graph).static_order())
        except CycleError as error:
            raise ValueError("Cycle in skill prerequisites") from error
        if "core" not in self.packs or not self.packs["core"]:
            raise ValueError("Missing core skills")
        all_packed = [slug for members in self.packs.values() for slug in members]
        if Counter(all_packed) != Counter(self.by_id.keys()):
            raise ValueError("Every skill must belong to exactly one pack")
        for pack, members in self.packs.items():
            if any(self.by_id[slug].get("pack") != pack for slug in members):
                raise ValueError(f"{pack}: mismatched skill membership")
        self._verify_repositories()
        self._verify_runs()
        self._verify_tasks()
        return {
            "skills": len(self.skills),
            "packs": {pack: len(members) for pack, members in self.packs.items()},
            "repositories": dict(Counter(row["status"] for row in self.repositories)),
            "runs": dict(Counter(run["status"] for run in self.runs)),
            "task_routes": len(self.task_profiles),
        }

    def _verify_repositories(self) -> None:
        names: set[str] = set()
        ids: set[int] = set()
        self_count = 0
        for row in self.repositories:
            name = _string(row, "name")
            if not REPOSITORY.fullmatch(name) or name.casefold() in names:
                raise ValueError(f"Bad or duplicate repository: {name}")
            names.add(name.casefold())
            status = row.get("status")
            if (
                status not in {"active", "archived", "self"}
                or row.get("category") not in CATEGORIES
            ):
                raise ValueError(f"{name}: invalid status or category")
            if status == "self":
                self_count += 1
                if name != "ActiveInferenceInstitute/aii-active-inference-skills":
                    raise ValueError(f"{name}: invalid self record")
            else:
                if not isinstance(row.get("id"), int) or row["id"] < 1 or row["id"] in ids:
                    raise ValueError(f"{name}: bad or duplicate GitHub repository ID")
                ids.add(row["id"])
                if not REVISION.fullmatch(_string(row, "revision")):
                    raise ValueError(f"{name}: expected a full commit SHA")
            for key in ("default_branch", "description", "task", "expected", "qualification"):
                _string(row, key)
            path = _string(row, "path")
            if path.startswith("/") or "\\" in path or set(path.split("/")) & {"", ".", ".."}:
                raise ValueError(f"{name}: unsafe repository path")
            _strings(row, "prerequisites")
            skills = _strings(row, "skills")
            if (not skills and status != "archived") or set(skills) - self.by_id.keys():
                raise ValueError(f"{name}: missing or unknown route skills")
        if self_count != 1:
            raise ValueError("Expected one self record")

    def _verify_runs(self) -> None:
        ids = set()
        for run in self.runs:
            key = _string(run, "id")
            if key in ids or run.get("skill_id") not in self.by_id:
                raise ValueError(f"Invalid or duplicate evidence run: {key}")
            ids.add(key)
            if run.get("status") not in {"pass", "fail", "unavailable"}:
                raise ValueError(f"{key}: invalid evidence status")
            for field in ("command", "runtime", "expected", "observed"):
                _string(run, field)
            if not REVISION.fullmatch(_string(run, "revision")):
                raise ValueError(f"{key}: invalid evidence revision")
            repository = self.repo_by_name.get(evidence_repository(run).casefold())
            if repository is None or repository["status"] == "archived":
                raise ValueError(f"{key}: evidence must identify an active public repository")
            if run["status"] == "pass" and not DIGEST.fullmatch(_string(run, "fixture_sha256")):
                raise ValueError(f"{key}: missing valid input digest")

    def _verify_tasks(self) -> None:
        if len(self.profiles_by_id) != len(self.task_profiles):
            raise ValueError("Duplicate task route IDs")
        runs = {run["id"]: run for run in self.runs}
        covered = set()
        for profile in self.task_profiles:
            route_id = _string(profile, "id")
            if not TASK_ID.fullmatch(route_id):
                raise ValueError(f"Invalid task route ID: {route_id}")
            repository = _string(profile, "repository")
            row = self.repo_by_name.get(repository.casefold())
            if row is None or row["name"] != repository or row["status"] == "archived":
                raise ValueError(f"{route_id}: route requires an active public repository")
            covered.add(repository)
            if profile.get("category") not in CATEGORIES:
                raise ValueError(f"{route_id}: bad category")
            for key in ("aliases", "prerequisites", "skills", "evidence", "audiences"):
                _strings(profile, key)
            if not profile["skills"] or set(profile["skills"]) - self.by_id.keys():
                raise ValueError(f"{route_id}: bad skill references")
            if set(profile["audiences"]) - set(AUDIENCES):
                raise ValueError(f"{route_id}: unknown audience")
            minutes = profile.get("minutes")
            if minutes is not None and (type(minutes) is not int or minutes < 1):
                raise ValueError(f"{route_id}: expected positive minutes")
            if profile.get("runtime") is not None and profile["runtime"] not in RUNTIMES:
                raise ValueError(f"{route_id}: unknown runtime")
            if row["status"] != "self" and not REVISION.fullmatch(_string(profile, "revision")):
                raise ValueError(f"{route_id}: expected full revision")
            for key in ("task", "expected", "path"):
                _string(profile, key)
            path = profile["path"]
            if "\\" in path or set(path.split("/")) & {"", ".", ".."}:
                raise ValueError(f"{route_id}: unsafe source path")
            for run_id in profile["evidence"]:
                run = runs.get(run_id)
                run_repo = evidence_repository(run) if run else ""
                if (
                    not run
                    or run_repo.casefold() != repository.casefold()
                    or run["revision"] != profile["revision"]
                    or run["skill_id"] not in profile["skills"]
                ):
                    raise ValueError(
                        f"{route_id}: evidence does not bind this source, revision and skill: {run_id}"
                    )
        if covered != {row["name"] for row in self.repositories if row["status"] != "archived"}:
            raise ValueError("Every active repository needs a task route")


def compare_generated(path: Path, content: str) -> str:
    previous = path.read_text(encoding="utf-8") if path.is_file() else ""
    return "".join(
        difflib.unified_diff(previous.splitlines(True), content.splitlines(True), tofile=str(path))
    )
