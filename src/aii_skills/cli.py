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
from aii_skills.routing import AUDIENCES, KINDS, RUNTIMES, RouteFilters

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
    "learning-perception-transfer": "aii-choose-learning-path",
    "college101-policy-selection": "aii-explain-policy-selection",
    "college101-worksheet-merged": "aii-explain-policy-selection",
    "step-by-step-policy-trace": "aii-explain-policy-selection",
    "gnn-transition-axis-parity": "aii-compare-inference",
    "gnn-model-record-installed-wheel": "aii-validate-gnn-model-record",
    "chess-decision": "aii-audit-game-decisions",
    "card-replay": "aii-audit-game-decisions",
    "fedference": "aii-replay-federated-beliefs",
    "ecological-control": "aii-run-ecological-control",
    "finite-evolution": "aii-check-finite-evolution",
    "field-aggregate": "aii-audit-field-transfer",
    "nanopublication": "aii-audit-nanopublications",
}


def _version() -> str:
    try:
        return version("aii-active-inference-skills")
    except PackageNotFoundError:
        return "source checkout"


def positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("expected a positive number of minutes")
    return number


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
    routing.add_argument("--kind", choices=KINDS)
    routing.add_argument("--pack", default="all")
    routing.add_argument("--audience", choices=AUDIENCES)
    routing.add_argument("--minutes", type=positive_int)
    routing.add_argument("--runtime", choices=RUNTIMES)
    routing.add_argument("--explain", action="store_true")
    routing.add_argument("--json", action="store_true")
    showing = commands.add_parser("show", help="Show a skill or repository route")
    showing.add_argument("name")
    showing.add_argument("--reference", help="show a skill reference by name, without .md")
    showing.add_argument("--json", action="store_true")
    checking = commands.add_parser("verify", help="Check the installed payload")
    checking.add_argument("--release", action="store_true", help="also require launch evidence")
    checking.add_argument("--json", action="store_true")
    source = commands.add_parser("sources", help="Inspect modular source pins")
    source_commands = source.add_subparsers(dest="source_action", required=True)
    plan = source_commands.add_parser("plan", help="Report locked sources and reviewable updates")
    plan.add_argument("--online", action="store_true", help="check public GitHub metadata")
    plan.add_argument("--strict", action="store_true", help="fail on pins that require review")
    repositories = commands.add_parser("repositories", help="Inspect public repository inventory")
    repository_commands = repositories.add_subparsers(dest="repository_action", required=True)
    inventory = repository_commands.add_parser("plan", help="Preview public inventory changes")
    inventory.add_argument("--online", required=True, action="store_true")
    author = commands.add_parser("author", help="Scaffold a reviewed skill draft")
    author.add_argument("skill_id")
    author.add_argument("--project", type=Path, default=Path.cwd())
    author.add_argument("--pack", default="core")
    author.add_argument("--title", required=True)
    author.add_argument("--category", required=True, choices=CATEGORIES)
    author.add_argument("--source", required=True)
    author.add_argument("--dry-run", action="store_true")
    exporting = commands.add_parser("export", help="Stage skills in a project directory")
    exporting.add_argument("--target", choices=TARGETS, required=True)
    exporting.add_argument("--out", type=Path, required=True)
    exporting.add_argument("--pack", action="append", default=[])
    exporting.add_argument("--skill", action="append", default=[])
    exporting.add_argument(
        "--repository", metavar="OWNER/REPO", help="select skills for one active catalog repository"
    )
    export_mode = exporting.add_mutually_exclusive_group()
    export_mode.add_argument("--dry-run", action="store_true")
    export_mode.add_argument("--status", action="store_true")
    exporting.add_argument("--upgrade", action="store_true")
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
    filters = RouteFilters(
        kind=args.kind,
        pack=args.pack,
        audience=args.audience,
        minutes=args.minutes,
        runtime=args.runtime,
    )
    matches = catalog.route(
        " ".join(args.task), args.category, args.limit, filters=filters, explain=args.explain
    )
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
            print(f"  {match['route_id']} | {match['url']}")
        if args.explain:
            terms = ", ".join(entry["explanation"]["terms"])
            print(f"  Matched {terms} ({entry['explanation']['score']})")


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
        if args.action == "author":
            from aii_skills.author import scaffold_skill

            _json(
                scaffold_skill(
                    args.project,
                    pack=args.pack,
                    skill_id=args.skill_id,
                    title=args.title,
                    category=args.category,
                    source=args.source,
                    dry_run=args.dry_run,
                )
            )
            return 0
        catalog = Catalog()
        if args.action == "list":
            _listing(catalog, args)
        elif args.action == "route":
            _route(catalog, args)
        elif args.action == "show":
            if args.reference is not None:
                reference = catalog.skill_reference(args.name, args.reference)
                if args.json:
                    _json(reference)
                else:
                    print(reference["markdown"], end="")
            elif args.json or args.name not in catalog.by_id:
                _json(catalog.show(args.name))
            else:
                print(catalog.skill_path(args.name).read_text(encoding="utf-8"), end="")
        elif args.action == "verify":
            result = _verify(catalog, release=args.release)
            _json(result)
        elif args.action == "sources":
            if args.strict and not args.online:
                raise ValueError("--strict requires --online")
            result = plan_sources(catalog.data_dir, online=args.online)
            _json(result)
            if args.strict:
                from aii_skills.intake import source_plan_failed

                return int(source_plan_failed(result))
        elif args.action == "repositories":
            from aii_skills.inventory import plan_inventory

            _json(plan_inventory(catalog.data_dir))
        elif args.action == "export":
            selection = None
            if args.repository is not None:
                if args.pack or args.skill:
                    raise ValueError("--repository cannot be combined with --pack or --skill")
                selected, selection = catalog.repository_bundle(args.repository)
            else:
                selected = catalog.selected(args.pack, args.skill)
            sources = validate_sources(catalog.data_dir)
            if args.status:
                from aii_skills.export import export_status

                result = export_status(
                    catalog, args.target, args.out, selected, sources, selection=selection
                )
            else:
                result = export_skills(
                    catalog,
                    args.target,
                    args.out,
                    selected,
                    sources,
                    dry_run=args.dry_run,
                    upgrade=args.upgrade,
                    selection=selection,
                )
            if args.status or args.json:
                _json(result)
            else:
                verb = "Would stage" if args.dry_run else "Staged"
                updated = result.get("updated", 0)
                print(f"{verb} {result['new']} skills in {args.out} for {args.target}.")
                if updated:
                    print(
                        f"{'Would update' if args.dry_run else 'Updated'} {updated} managed skills."
                    )
    except (OSError, ValueError, KeyError) as error:
        print(f"aii-skills: {error}", file=sys.stderr)
        return 1
    return 0
