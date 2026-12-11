"""Generate portable skills, offline catalog data, and the browsable repository index."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aii_skills.catalog import (  # noqa: E402
    CATEGORIES,
    Catalog,
    compare_generated,
    repository_url,
    rows,
    validate_skill,
)


def json_document(value: object) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n"


def markdown_skill(skill: dict, workflow: str) -> str:
    description = json.dumps(skill["description"], ensure_ascii=False)
    fields = [f"---\nname: {skill['id']}\ndescription: {description}\n---\n"]
    fields.append(workflow.strip())
    for header, field in (
        ("Inputs", "inputs"),
        ("Expected outputs", "outputs"),
        ("Skill prerequisites", "prerequisites"),
    ):
        if skill[field]:
            fields.append(f"## {header}\n\n" + "\n".join(f"- {item}" for item in skill[field]))
    fields.append("## Sources\n\n" + "\n".join(f"- <{url}>" for url in skill["sources"]))
    return "\n\n".join(fields) + "\n"


def markdown_catalog(repositories: list[dict]) -> str:
    sections = [
        "# Public repository routes\n",
        "Each route names a task and points to a source at a reviewed revision. "
        "Use the linked skills to plan the work and open their evidence records for observed results.\n",
    ]
    titles = {
        "learn": "Learn and teach",
        "model": "Model and implement",
        "apply": "Apply active inference",
        "audit": "Research and audit",
        "maintain": "Maintain the ecosystem",
    }
    for category in CATEGORIES:
        sections.append(f"## {titles[category]}\n")
        for row in repositories:
            if row["status"] == "archived" or row["category"] != category:
                continue
            name = row["name"].split("/", 1)[1]
            links = ", ".join(f"`{skill}`" for skill in row["skills"])
            sections.append(
                f"- **{name}**. {row['task']} {row['expected']} "
                f"Skills {links}. [Source]({repository_url(row)})"
            )
        sections.append("")
    sections.append("## Historical repositories\n")
    for row in repositories:
        if row["status"] == "archived":
            migration = f" [Successor]({row['migration_url']})" if row.get("migration_url") else ""
            sections.append(
                f"- {row['name'].split('/', 1)[1]}. [Archived source]({repository_url(row)}){migration}"
            )
    return "\n".join(sections) + "\n"


def build(root: Path, *, check: bool) -> None:
    data = root / "src/aii_skills/data"
    outputs: dict[Path, str] = {}
    packs: dict[str, list[str]] = {
        folder.name: [] for folder in sorted((root / "definitions").iterdir()) if folder.is_dir()
    }
    for pack in packs:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", pack) or pack == "all":
            raise ValueError(f"Invalid pack name: {pack}")
    skills = []
    for pack, members in packs.items():
        for manifest in sorted((root / "definitions" / pack).glob("*/skill.json")):
            skill = json.loads(manifest.read_text(encoding="utf-8"))
            validate_skill(skill)
            if skill["id"] != manifest.parent.name:
                raise ValueError(f"{manifest}: folder must match the skill ID")
            workflow = manifest.with_name("workflow.md").read_text(encoding="utf-8")
            if not workflow.strip():
                raise ValueError(f"{manifest}: empty workflow")
            content = markdown_skill(skill, workflow)
            path = data / "skills" / skill["id"] / "SKILL.md"
            if path in outputs:
                raise ValueError(f"Duplicate skill: {skill['id']}")
            outputs[path] = content
            members.append(skill["id"])
            skills.append(
                {
                    **skill,
                    "pack": pack,
                    "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
                }
            )
        if not members:
            raise ValueError(f"Empty definitions for {pack}")
    outputs[data / "skills.json"] = json_document(
        {"schema": "aii-skills/v1", "packs": packs, "skills": sorted(skills, key=lambda s: s["id"])}
    )
    evidence = root / "evidence"
    runs = []
    for ledger in sorted(evidence.glob("*-runs.json")):
        runs.extend(rows(evidence, ledger.name, "aii-evidence/v1", "runs"))
    if not runs:
        raise ValueError("No evidence ledgers found")
    run_data = json_document(
        {"schema": "aii-evidence/v1", "runs": sorted(runs, key=lambda r: r["id"])}
    )
    outputs[evidence / "runs.json"] = run_data
    outputs[data / "runs.json"] = run_data
    repositories = rows(data, "repositories.json", "aii-repositories/v1", "repositories")
    outputs[root / "docs/reference/repository-routes.md"] = markdown_catalog(repositories)
    outputs[data / "LICENSE"] = (root / "LICENSE").read_text(encoding="utf-8")
    for path, content in outputs.items():
        if check:
            diff = compare_generated(path, content)
            if diff:
                raise ValueError(f"Generated file is stale\n{diff[:4000]}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    print(json.dumps(Catalog(data).verify(), sort_keys=True))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        build(ROOT, check=args.check)
    except (ValueError, OSError, KeyError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
