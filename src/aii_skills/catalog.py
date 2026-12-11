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

DATA = Path(__file__).with_name("data")
SKILL_ID = re.compile(r"aii-[a-z0-9]+(?:-[a-z0-9]+)*\Z")
REPOSITORY = re.compile(r"ActiveInferenceInstitute/[A-Za-z0-9_.-]+\Z")
REVISION = re.compile(r"[a-f0-9]{40}\Z")
DIGEST = re.compile(r"[a-f0-9]{64}\Z")
WORDS = re.compile(r"[a-z0-9]+")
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


def repository_url(row: dict) -> str:
    name = row["name"]
    if row.get("revision"):
        return f"https://github.com/{name}/blob/{row['revision']}/{quote(row['path'])}"
    return f"https://github.com/{name}"


def _keywords(value: str) -> set[str]:
    return set(WORDS.findall(value.lower()))


def _normalized(value: str) -> str:
    return " ".join(WORDS.findall(value.lower()))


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

    def skill_path(self, skill_id: str) -> Path:
        if skill_id not in self.by_id:
            raise ValueError(f"Unknown skill: {skill_id}")
        return self.data_dir / "skills" / skill_id / "SKILL.md"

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

    def show(self, name: str) -> dict:
        if name in self.by_id:
            skill = self.by_id[name]
            return {**skill, "runs": [run for run in self.runs if run["skill_id"] == name]}
        for row in self.repositories:
            if name.casefold() in {row["name"].casefold(), row["name"].split("/", 1)[1].casefold()}:
                return {**row, "url": repository_url(row)}
        raise ValueError(f"No skill or repository named {name!r}")

    def route(self, task: str, category: str | None, limit: int) -> list[dict]:
        query = _keywords(task)
        if not query:
            raise ValueError("Provide a task with a repository name or a few keywords")
        phrase = f" {_normalized(task)} "
        matches = []
        skip = {"a", "an", "and", "for", "i", "in", "of", "the", "to", "want", "with"}
        intent = query - skip
        for skill in self.skills:
            if category and skill["category"] != category:
                continue
            words = set().union(*(_keywords(word) for word in skill["keywords"]))
            literal = sum(
                len(_keywords(word))
                for word in skill["keywords"]
                if len(_keywords(word)) > 1 and f" {_normalized(word)} " in phrase
            )
            score = 4 * len(intent & words) + 4 * literal
            score += len(intent & _keywords(skill["description"]))
            score += 2 * len(intent & _keywords(skill["title"]))
            if _normalized(task).split()[0] == _normalized(skill["title"]).split()[0]:
                score += 5
            if _normalized(skill["id"]) == phrase.strip():
                score += 100
            if score:
                matches.append((score, "skill", skill["id"], self.show(skill["id"])))
        for row in self.repositories:
            if row["status"] == "archived" or (category and row["category"] != category):
                continue
            short_name = row["name"].split("/", 1)[1]
            name_words = _keywords(short_name)
            exact = f" {_normalized(short_name)} " in phrase
            if exact and (len(name_words) > 1 or short_name.lower() not in {"start", "courses"}):
                score = 30
            elif exact and len(query) == 1:
                score = 30
            else:
                score = 3 * len(intent & name_words) + len(intent & _keywords(row["task"]))
            if score >= 3:
                matches.append((score, "repository", row["name"], self.show(row["name"])))
        matches.sort(key=lambda match: (-match[0], match[1], match[2].casefold()))
        return [{"type": kind, "match": item} for _, kind, _, item in matches[:limit]]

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
        return {
            "skills": len(self.skills),
            "packs": {pack: len(members) for pack, members in self.packs.items()},
            "repositories": dict(Counter(row["status"] for row in self.repositories)),
            "runs": dict(Counter(run["status"] for run in self.runs)),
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
            source = urlsplit(_string(run, "source"))
            if source.scheme != "https" or source.netloc != "github.com":
                raise ValueError(f"{key}: invalid evidence repository URL")
            if run["status"] == "pass" and not DIGEST.fullmatch(_string(run, "fixture_sha256")):
                raise ValueError(f"{key}: missing valid input digest")


def compare_generated(path: Path, content: str) -> str:
    previous = path.read_text(encoding="utf-8") if path.is_file() else ""
    return "".join(
        difflib.unified_diff(previous.splitlines(True), content.splitlines(True), tofile=str(path))
    )
