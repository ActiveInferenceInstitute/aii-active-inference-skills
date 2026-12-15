"""Project the validated skill catalogue into a readable and machine-readable inventory."""

from __future__ import annotations

import re
from collections import Counter, defaultdict

PACKS = {
    "core": "Core",
    "applications": "Applications",
    "research-audit": "Research audit",
    "cogsec-evidence": "CogSec evidence",
}
OUTCOMES = ("pass", "fail", "unavailable")
SKILLS_REPOSITORY = "https://github.com/ActiveInferenceInstitute/aii-active-inference-skills"


def skill_inventory(skills: list[dict], profiles: list[dict], runs: list[dict]) -> list[dict]:
    """Index a run by its declared owner and a profile by each skill it names."""
    profiles_by_skill: defaultdict[str, list[dict]] = defaultdict(list)
    for profile in profiles:
        for skill_id in profile["skills"]:
            profiles_by_skill[skill_id].append(
                {
                    "id": profile["route_id"],
                    "repository": profile["repository"],
                    "runtime": profile.get("runtime"),
                    "qualification": profile["qualification"],
                    "evidence": profile["evidence"],
                    "source": profile["url"],
                }
            )
    runs_by_skill: defaultdict[str, list[dict]] = defaultdict(list)
    for run in runs:
        runs_by_skill[run["skill_id"]].append({"id": run["id"], "status": run["status"]})

    def row(skill: dict) -> dict:
        skill_id = skill["id"]
        return {
            **{
                key: skill[key]
                for key in (
                    "id",
                    "title",
                    "pack",
                    "category",
                    "description",
                    "inputs",
                    "outputs",
                    "prerequisites",
                    "sources",
                )
            },
            "references": sorted(skill.get("reference_sha256", {})),
            "entrypoint": f"src/aii_skills/data/skills/{skill_id}/SKILL.md",
            "profiles": sorted(profiles_by_skill[skill_id], key=lambda profile: profile["id"]),
            "checks": sorted(runs_by_skill[skill_id], key=lambda run: run["id"]),
        }

    return [row(skill) for skill in sorted(skills, key=lambda skill: skill["id"])]


def pack_groups(rows: list[dict]) -> list[tuple[str, str, list[dict]]]:
    """Keep familiar packs first and include every other populated pack."""
    members: defaultdict[str, list[dict]] = defaultdict(list)
    for row in rows:
        members[row["pack"]].append(row)
    return [
        (key, PACKS.get(key, key.replace("-", " ").capitalize()), members[key])
        for key in (*PACKS, *sorted(members.keys() - PACKS.keys()))
        if key in members
    ]


def pack_matrix(inventory: list[dict]) -> str:
    lines = [
        "| Pack | Skills | References | Skills with checks | Checks |",
        "|:---|---:|---:|---:|---:|",
    ]
    for _, label, rows in pack_groups(inventory):
        references = sum(len(row["references"]) for row in rows)
        checked = sum(bool(row["checks"]) for row in rows)
        checks = sum(len(row["checks"]) for row in rows)
        lines.append(f"| {label} | {len(rows)} | {references} | {checked} | {checks} |")
    return "\n".join(lines)


def markdown_text(value: str) -> str:
    return re.sub(r"([\\`*_{}\[\]<>$])", r"\\\1", value)


def inventory_markdown(inventory: list[dict], source_revision: str = "main") -> str:
    """Show the same fields per skill in a page-breakable layout for PDF and HTML."""
    groups = []
    for _, label, rows in pack_groups(inventory):
        cards = [f"## {label}"]
        for row in rows:
            prerequisites = ", ".join(row["prerequisites"]) or "None from this library"
            counts = Counter(run["status"] for run in row["checks"])
            verdicts = [f"{counts[state]} {state}" for state in OUTCOMES if counts[state]]
            checked = ", ".join(verdicts) or "No skill-owned check in the ledger"
            inputs = ". ".join(markdown_text(item).rstrip(".") for item in row["inputs"])
            outputs = ". ".join(markdown_text(item).rstrip(".") for item in row["outputs"])
            linked = sum(profile["qualification"] == "pass" for profile in row["profiles"])
            profiles = (
                f"{linked} of {len(row['profiles'])} associated profiles pass"
                if row["profiles"]
                else "No associated task profile"
            )
            owned = {run["id"] for run in row["checks"]}
            examples = sorted(
                row["profiles"],
                key=lambda profile: (
                    not any(run in owned for run in profile["evidence"]),
                    profile["qualification"] != "pass",
                    profile["id"],
                ),
            )[:2]
            route_links = ", ".join(
                f"[`{profile['id']}`]({profile['source']}) ({profile['qualification']})"
                for profile in examples
            )
            run_ids = ", ".join(f"`{run['id']}`" for run in row["checks"][:2])
            if run_ids:
                checked += f" ({run_ids})"
            entrypoint = f"{SKILLS_REPOSITORY}/blob/{source_revision}/{row['entrypoint']}"
            cards.append(f"### {markdown_text(row['title'])}")
            cards.append(
                "\n".join(
                    (
                        f"[`{row['id']}`]({entrypoint})  ",
                        f"**Task.** {markdown_text(row['description'])}  ",
                        f"**Required inputs.** {inputs}.  ",
                        f"**Observable output.** {outputs}.  ",
                        f"**Declared skill prerequisites.** {prerequisites}.  ",
                        f"**Profile evidence.** {profiles}."
                        + (f" Examples: {route_links}.  " if route_links else "  "),
                        f"**References.** {len(row['references'])}. **Skill-owned checks.** {checked}.",
                    )
                )
            )
        groups.append("\n\n".join(cards))
    return "\n\n".join(groups)
