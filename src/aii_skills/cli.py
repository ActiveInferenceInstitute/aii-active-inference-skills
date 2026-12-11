"""Command-line access to the offline catalog and project-local exports."""

from __future__ import annotations

import argparse
import json
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from aii_skills.catalog import CATEGORIES, Catalog, repository_url
from aii_skills.export import TARGETS, export_skills
from aii_skills.intake import plan_sources, validate_sources

RELEASE_RUNS = {
    "start-gaussian": "aii-gaussian-perception",
    "step-by-step-shaded-disc": "aii-discrete-perception",
    "gnn-strict-validation": "aii-validate-gnn",
    "pymdp-gnn-publish": "aii-compare-inference",
    "pymdp-gnn-belief-parity": "aii-compare-inference",
    "rxinfer-coin-flip": "aii-compare-inference",
    "computeference-public-quickstart": "aii-run-computeference",
    "geo-public-quickstart": "aii-run-spatial-inference",
    "ailm-public-quickstart": "aii-inspect-language-trace",
}


def _version() -> str:
    try:
        return version("aii-active-inference-skills")
    except PackageNotFoundError:
        return "source checkout"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="aii-skills", description=__doc__)
    parser.add_argument("--version", action="version", version=_version())
    commands = parser.add_subparsers(dest="action", required=True)
    listing = commands.add_parser("list", help="List skills or repositories")
    listing.add_argument("--kind", choices=("skills", "repositories"), default="skills")
    listing.add_argument("--category", choices=CATEGORIES)
    listing.add_argument("--include-archived", action="store_true")
    listing.add_argument("--pack", default="all")
    listing.add_argument("--json", action="store_true")
    routing = commands.add_parser("route", help="Find matches for a task or repository")
    routing.add_argument("task", nargs="+")
    routing.add_argument("--category", choices=CATEGORIES)
    routing.add_argument("--limit", type=int, choices=range(1, 21), default=5)
    routing.add_argument("--json", action="store_true")
    showing = commands.add_parser("show", help="Show a skill or repository route")
    showing.add_argument("name")
    showing.add_argument("--json", action="store_true")
    checking = commands.add_parser("verify", help="Check the installed payload")
    checking.add_argument("--release", action="store_true", help="also require launch evidence")
    checking.add_argument("--json", action="store_true")
    source = commands.add_parser("sources", help="Inspect modular source pins")
    source_commands = source.add_subparsers(dest="source_action", required=True)
    plan = source_commands.add_parser("plan", help="Report locked sources and reviewable updates")
    plan.add_argument("--online", action="store_true", help="check public GitHub metadata")
    exporting = commands.add_parser("export", help="Stage skills in a project directory")
    exporting.add_argument("--target", choices=TARGETS, required=True)
    exporting.add_argument("--out", type=Path, required=True)
    exporting.add_argument("--pack", action="append", default=[])
    exporting.add_argument("--skill", action="append", default=[])
    exporting.add_argument("--dry-run", action="store_true")
    exporting.add_argument("--json", action="store_true")
    return parser


def _json(value: object) -> None:
    print(json.dumps(value, indent=2, ensure_ascii=False))


def _listing(catalog: Catalog, args: argparse.Namespace) -> None:
    if args.kind == "repositories":
        rows = [
            {**row, "url": repository_url(row)}
            for row in catalog.repositories
            if (row["status"] != "archived" or args.include_archived)
            and (not args.category or row["category"] == args.category)
        ]
        if args.json:
            _json(rows)
        else:
            for row in rows:
                print(f"{row['name']} [{row['status']}]  {row['task']}")
        return
    if args.pack != "all" and args.pack not in catalog.packs:
        raise ValueError(f"Unknown pack: {args.pack}")
    rows = [
        skill
        for skill in catalog.skills
        if (not args.category or skill["category"] == args.category)
        and args.pack in {"all", skill["pack"]}
    ]
    if args.json:
        _json(rows)
    else:
        for row in rows:
            print(f"{row['id']} [{row['pack']}]  {row['title']}")


def _route(catalog: Catalog, args: argparse.Namespace) -> None:
    matches = catalog.route(" ".join(args.task), args.category, args.limit)
    if args.json:
        _json(matches)
        return
    if not matches:
        print(
            "No matching route. Try a repository name or browse the catalog with aii-skills list."
        )
    for entry in matches:
        match = entry["match"]
        if entry["type"] == "skill":
            outcomes = ", ".join(f"{run['id']}={run['status']}" for run in match["runs"])
            prerequisites = ", ".join(match["prerequisites"]) or "none"
            print(f"{match['id']}  {match['description']}")
            print(f"  Prerequisites: {prerequisites} | Evidence: {outcomes or 'reference'}")
        else:
            print(f"{match['name']} [{match['qualification']}]  {match['task']}")
            print(f"  Prerequisites: {', '.join(match['prerequisites']) or 'none'}")
            print(f"  {match['url']}")


def _verify(catalog: Catalog, *, release: bool) -> dict:
    summary = catalog.verify()
    sources = validate_sources(catalog.data_dir)
    for source in sources["sources"]:
        skill = catalog.by_id.get(source["skill_id"])
        if skill is None or skill["pack"] != source["pack"]:
            raise ValueError(f"{source['id']}: source must link to a skill in its declared pack")
    summary["locked_sources"] = len(sources["sources"])
    if release:
        passed = {run["id"]: run["skill_id"] for run in catalog.runs if run["status"] == "pass"}
        missing = [run_id for run_id, skill in RELEASE_RUNS.items() if passed.get(run_id) != skill]
        if missing:
            raise ValueError(f"Release requires passing evidence for {', '.join(missing)}")
    return summary


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        catalog = Catalog()
        if args.action == "list":
            _listing(catalog, args)
        elif args.action == "route":
            _route(catalog, args)
        elif args.action == "show":
            item = catalog.show(args.name)
            if args.json or args.name not in catalog.by_id:
                _json(item)
            else:
                print(catalog.skill_path(args.name).read_text(encoding="utf-8"), end="")
        elif args.action == "verify":
            result = _verify(catalog, release=args.release)
            _json(result)
        elif args.action == "sources":
            _json(plan_sources(catalog.data_dir, online=args.online))
        elif args.action == "export":
            sources = validate_sources(catalog.data_dir)
            result = export_skills(
                catalog,
                args.target,
                args.out,
                catalog.selected(args.pack, args.skill),
                sources,
                dry_run=args.dry_run,
            )
            if args.json:
                _json(result)
            else:
                verb = "Would stage" if args.dry_run else "Staged"
                print(f"{verb} {result['new']} skills in {args.out} for {args.target}.")
    except (OSError, ValueError, KeyError) as error:
        print(f"aii-skills: {error}", file=sys.stderr)
        return 1
    return 0
