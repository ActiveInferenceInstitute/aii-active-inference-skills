#!/usr/bin/env python3
"""Build a self-contained offline HTML view of the verified skill catalog."""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from catalog_views import QUALIFICATIONS, CatalogView, project  # noqa: E402
from visual_theme import HTML_PALETTE  # noqa: E402

from aii_skills.catalog import Catalog  # noqa: E402

STYLE = (
    HTML_PALETTE
    + """
:root { font: 100%/1.55 system-ui, sans-serif; }
* { box-sizing: border-box; }
[hidden] { display: none !important; }
body { margin: 0; background: var(--paper); color: var(--ink); }
main, .wrap { width: min(100% - 2.5rem, 80rem); margin: auto; }
a { overflow-wrap: anywhere; }
.skip { position: absolute; left: .75rem; transform: translateY(-200%); padding: .5rem; background: var(--paper); }
.skip:focus { transform: translateY(0); z-index: 1; }
header { padding: 2.7rem 0 2.3rem; border-top: .25rem solid var(--accent);
  border-bottom: 1px solid var(--line); }
header nav { display: flex; flex-wrap: wrap; gap: .5rem 1.5rem; margin-bottom: 2.3rem; }
header p { color: var(--muted); max-width: 56ch; margin: .75rem 0 0; }
h1, h2, h3 { line-height: 1.2; letter-spacing: -.025em; margin: 0; }
h1 { font-size: clamp(2rem, 6vw, 4.1rem); max-width: 15ch; }
h2 { font-size: clamp(1.65rem, 3vw, 2.45rem); }
h3 { font-size: 1.14rem; }
h4 { margin: 1.2rem 0 .3rem; }
main > section { margin: 3rem 0; scroll-margin-top: 1.5rem; }
.deck { color: var(--muted); max-width: 75ch; }
.metrics { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .8rem; padding: 0; }
.metrics div { background: var(--paper); border: 1px solid var(--line); padding: 1rem; }
.metrics dt { font-weight: bold; }
.metrics dd { margin: .2rem 0 0; color: var(--muted); }
.metrics strong { display: block; font-size: 1.85rem; color: var(--accent); }
.filters { border: 1px solid var(--line); background: var(--surface); padding: .85rem 1rem 1rem; }
.filters legend { padding: 0 .35rem; font-weight: 650; }
.filter-row { display: flex; flex-wrap: wrap; gap: .65rem 1rem; align-items: end; }
.filter-row label { display: grid; gap: .2rem; font-weight: 600; }
select, button { min-height: 2.75rem; border: 1px solid var(--muted); padding: .35rem .6rem; font: inherit; }
select { background: var(--paper); color: inherit; accent-color: var(--accent); }
button { background: var(--ink); border-color: var(--ink); color: var(--paper); cursor: pointer; }
button:hover { background: var(--accent); border-color: var(--accent); }
#workflow-links { display: flex; flex-wrap: wrap; gap: .5rem 1.5rem; margin: .5rem 0 1.25rem; }
#workflow-links a { font-weight: 600; text-underline-offset: .2em; }
.table-region { overflow: auto; }
table { width: 100%; min-width: 44rem; border-collapse: collapse; text-align: left; background: var(--paper); }
caption { text-align: left; padding: 0 0 .6rem; font-weight: bold; }
th, td { vertical-align: top; padding: .75rem; border-bottom: 1px solid var(--line); }
thead th { background: var(--surface); }
tbody th { min-width: 15rem; font-weight: 600; }
tr:nth-child(even) { background: var(--surface); }
.cell-detail { display: block; color: var(--muted); margin-top: .3rem; font-weight: normal; }
.qualification { font-weight: 660; }
[data-status="fail"] .qualification, [data-status="unavailable"] .qualification { color: var(--accent); }
details { margin-top: .45rem; }
summary { cursor: pointer; font-weight: 620; }
.details-note { margin: .55rem 0; }
.cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .85rem; }
article { background: var(--paper); border: 1px solid var(--line); padding: 1rem; overflow-wrap: anywhere; }
article p { margin: .55rem 0; }
article ul { padding-inline-start: 1.2rem; margin: .25rem 0 .7rem; }
pre { white-space: pre-wrap; overflow-wrap: anywhere; padding: .75rem; background: var(--surface); }
:target { outline: 2px solid var(--accent); outline-offset: 2px; }
.archive-list { columns: 2; padding-inline-start: 1.4rem; }
@media (max-width: 52rem) { .cards { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 36rem) {
  main, .wrap { width: min(100% - 1.4rem, 80rem); }
  header { padding: 1.8rem 0; }
  .cards, .metrics { grid-template-columns: 1fr; }
  .metrics strong { display: inline; margin-inline-end: .3em; }
  .archive-list { columns: 1; }
}
@media print { header { padding: 0; border: 0; }
  header nav, .filters { display: none; } .table-region { overflow: visible; }
}
"""
)

INTERACTION = r"""
const form = document.getElementById("filters");
const status = document.getElementById("filter-results");
const routes = [...document.querySelectorAll("tbody tr[data-packs]")];
function updateRoutes() {
  const pack = form.elements.pack.value;
  const runtime = form.elements.runtime.value;
  const qualification = form.elements.qualification.value;
  for (const link of document.querySelectorAll("#workflow-links [data-pack]")) {
    link.hidden = Boolean(pack) && link.dataset.pack !== pack;
  }
  let shown = 0;
  let passing = 0;
  const runs = new Set();
  for (const row of routes) {
    const visible = (!pack || row.dataset.packs.split(" ").includes(pack))
      && (!runtime || row.dataset.runtime === runtime)
      && (!qualification || row.dataset.status === qualification);
    row.hidden = !visible;
    if (!visible) continue;
    shown += 1;
    passing += Number(row.dataset.status === "pass");
    for (const run of row.dataset.runs.split(" ")) if (run) runs.add(run);
  }
  status.textContent = shown
    ? `${shown} of ${routes.length} routes match. ${passing} of these routes have a recorded pass.
         ${runs.size} distinct run records are linked.`.replace(/\s+/g, " ")
    : `0 of ${routes.length} routes match. Browse the workflows below or clear the route filters.`;
}
form.addEventListener("change", updateRoutes);
form.addEventListener("reset", () => setTimeout(updateRoutes, 0));
form.hidden = false;
updateRoutes();
"""


def _text(value: object) -> str:
    return escape(str(value))


def _links(ids: list[str], prefix: str) -> str:
    return ", ".join(f'<a href="#{prefix}-{_text(slug)}">{_text(slug)}</a>' for slug in ids)


def _paragraph_list(items: list[str]) -> str:
    return "<ul>" + "".join(f"<li>{_text(item)}</li>" for item in items) + "</ul>"


def _select(label: str, name: str, all_label: str, options: dict[str, str]) -> str:
    choices = "".join(
        f'<option value="{_text(value)}">{_text(text)}</option>' for value, text in options.items()
    )
    return (
        f'<label>{label}<select name="{name}"><option value="">'
        f"{all_label}</option>{choices}</select></label>"
    )


def _workflow_links(view: CatalogView) -> str:
    """Count workflows independently of repository routes and retained runs."""
    links = []
    for label in view.packs:
        count = sum(skill["pack"] == label for skill in view.skills)
        noun = "workflow" if count == 1 else "workflows"
        pack = _text(label)
        links.append(f'<a href="#pack-{pack}" data-pack="{pack}">{pack} · {count} {noun}</a>')
    return "".join(links)


def _route_rows(view: CatalogView) -> str:
    rows = []
    for route in view.routes:
        route_id = route["route_id"]
        label = route["repository"].split("/", 1)[1] if route_id.startswith("repo-") else route_id
        duration = (
            f"{route['minutes']} min" if route["minutes"] is not None else "Duration unspecified"
        )
        requirements = _paragraph_list(route["prerequisites"]) if route["prerequisites"] else ""
        evidence = _links(route["run_ids"], "run")
        rows.append(
            f'<tr id="route-{_text(route_id)}" data-packs="{_text(" ".join(route["packs"]))}" '
            f'data-runtime="{_text(route["runtime"])}" data-status="{_text(route["qualification"])}" '
            f'data-runs="{_text(" ".join(route["run_ids"]))}">'
            f'<th scope="row">{_text(label)}<span class="cell-detail">{_text(route["task"])}</span>'
            "<details><summary>Expected output and access</summary>"
            f'<p class="details-note">{_text(route["expected"])}</p>{requirements}'
            f'<p><a href="{_text(route["url"])}" rel="noreferrer">Pinned procedure</a></p>'
            "</details></th>"
            f'<td>{_text(route["runtime"])}<span class="cell-detail">{duration}</span></td>'
            f'<td>{_links(route["skills"], "skill")}<span class="cell-detail">'
            f"{_text(', '.join(route['packs']))}</span></td>"
            f'<td><span class="qualification">{QUALIFICATIONS[route["qualification"]]}</span>'
            + (f'<span class="cell-detail">{evidence}</span>' if evidence else "")
            + "</td></tr>"
        )
    return "\n".join(rows)


def _skill_cards(view: CatalogView) -> str:
    cards = []
    for pack in view.packs:
        cards.append(f'<h3 id="pack-{_text(pack)}">{_text(pack)}</h3><div class="cards">')
        for skill in view.skills:
            if skill["pack"] != pack:
                continue
            slug = skill["id"]
            runs = [run["id"] for run in view.runs if run["skill_id"] == slug]
            prerequisites = _links(skill["prerequisites"], "skill") or "None declared"
            sources = "".join(
                f'<li><a rel="noreferrer" href="{_text(url)}">{_text(url)}</a></li>'
                for url in skill["sources"]
            )
            refs = sorted(Path(name).stem for name in skill.get("reference_sha256", {}))
            ref_help = _paragraph_list(
                [f"aii-skills show {slug} --reference {name}" for name in refs]
            )
            cards.append(
                f'<article id="skill-{_text(slug)}"><h4>{_text(skill["title"])}</h4>'
                f"<p><code>{_text(slug)}</code></p><p>{_text(skill['description'])}</p>"
                f"<p><strong>Prerequisites</strong> · {prerequisites}</p>"
                f"<p><strong>Recorded runs</strong> · {_links(runs, 'run') or 'None in this ledger'}</p>"
                "<details><summary>Inputs, outputs, sources, and local references</summary>"
                f"<h5>Inputs</h5>{_paragraph_list(skill['inputs'])}"
                f"<h5>Outputs</h5>{_paragraph_list(skill['outputs'])}"
                f"<h5>Pinned sources</h5><ul>{sources}</ul><h5>Reference commands</h5>{ref_help}"
                "</details></article>"
            )
        cards.append("</div>")
    return "\n".join(cards)


def _run_cards(view: CatalogView) -> str:
    cards = []
    for run in view.runs:
        fixture = run.get("fixture_sha256") or "Not recorded"
        cards.append(
            f'<article id="run-{_text(run["id"])}"><h3>{_text(run["id"])}</h3>'
            f"<p>{QUALIFICATIONS[run['status']]} · {_links([run['skill_id']], 'skill')}</p>"
            f"<p>{_text(run['observed'])}</p>"
            "<details><summary>Recorded inputs, command, and result</summary>"
            f"<p><strong>Expected</strong> · {_text(run['expected'])}</p>"
            f"<p><strong>Runtime</strong> · {_text(run['runtime'])}</p>"
            f"<p><strong>Command</strong> · <code>{_text(run['command'])}</code></p>"
            f"<p><strong>Revision</strong> · <code>{_text(run['revision'])}</code></p>"
            f"<p><strong>Fixture SHA-256</strong> · <code>{_text(fixture)}</code></p>"
            f'<p><a href="{_text(run["pinned_url"])}" rel="noreferrer">Pinned public source or deposit</a></p>'
            f'<p><a href="https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/main/'
            f'{_text(run["replay_guide"])}" rel="noreferrer">Replay guide</a></p>'
            f"<pre>{_text(json.dumps(run.get('metrics', {}), ensure_ascii=False, indent=2, sort_keys=True))}</pre>"
            "</details></article>"
        )
    return "\n".join(cards)


def explorer_html(view: CatalogView, version: str) -> str:
    real_passes = sum(row["qualification"] == "pass" for row in view.routes)
    skills_with_runs = len({row["skill_id"] for row in view.runs})
    runtime_options = {
        runtime: runtime for runtime in sorted({row["runtime"] for row in view.routes})
    }
    pack_options = {pack: pack for pack in view.packs}
    filters = (
        _select("Pack", "pack", "All packs", pack_options)
        + _select("Runtime", "runtime", "All runtimes", runtime_options)
        + _select("Evidence", "qualification", "All statuses", QUALIFICATIONS)
    )
    historical = "".join(
        f'<li><a rel="noreferrer" href="{_text(row["url"])}">{_text(row["name"])}</a>'
        + (
            f' · <a rel="noreferrer" href="{_text(row["migration_url"])}">Successor</a>'
            if row.get("migration_url")
            else ""
        )
        + "</li>"
        for row in view.repositories
        if row["status"] == "archived"
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Active Inference Skills Explorer</title>
<style>{STYLE}</style></head><body>
<a class="skip" href="#main">Skip to catalog</a>
<header><div class="wrap">
<nav aria-label="Explorer"><a href="#routes">Routes</a><a href="#skills">Skills</a>
<a href="#runs">Recorded runs</a><a href="#history">Historical sources</a></nav>
<h1>Active Inference Skills Explorer</h1>
<p>Compare public workflows, access requirements, and the observations that support a specific route.</p>
<p>Catalog version {_text(version)} · Available offline</p>
</div></header>
<main id="main" tabindex="-1">
<dl class="metrics">
<div><dt>Skill workflows</dt><dd><strong>{len(view.skills)}</strong> {len(view.packs)} packs</dd></div>
<div><dt>Routes with a recorded pass</dt>
<dd><strong>{real_passes} of {len(view.routes)}</strong> Linked route evidence</dd></div>
<div><dt>Recorded runs</dt><dd><strong>{len(view.runs)}</strong> Covering {skills_with_runs} distinct skills</dd></div>
</dl>
<section id="routes"><h2>Find a route</h2>
<p class="deck">A reference-only route points to a procedure without a linked observation.
An unspecified runtime still needs checking in the source. Results apply to their recorded scope.</p>
<form id="filters" hidden><fieldset class="filters"><legend>Filter the route table</legend>
<div class="filter-row">{filters}<button type="reset">Clear filters</button></div></fieldset></form>
<p id="filter-results" role="status" aria-live="polite">{len(view.routes)} routes shown.</p>
<p>Workflows can exist without a repository route. Runtime and evidence filters apply only to the table.</p>
<nav id="workflow-links" aria-label="Browse workflows by pack">{_workflow_links(view)}</nav>
<div class="table-region" tabindex="0" role="region" aria-label="Route table">
<table><caption>Public task profiles</caption>
<thead><tr><th scope="col">Task</th><th scope="col">Runtime</th>
<th scope="col">Skills and packs</th><th scope="col">Evidence status</th></tr></thead>
<tbody>{_route_rows(view)}</tbody></table></div></section>
<section id="skills"><h2>Skill workflows</h2>
<p class="deck">Each skill describes a bounded procedure. Open a card for the inputs, outputs, and reference commands.</p>
{_skill_cards(view)}</section>
<section id="runs"><h2>Recorded runs</h2>
<p class="deck">The ledger records what was expected and what happened on a named input, source revision, and environment.</p>
<div class="cards">{_run_cards(view)}</div></section>
<section id="history"><h2>Historical sources</h2>
<p class="deck">Archived repositories are listed here separately from active task profiles.</p>
<ul class="archive-list">{historical}</ul></section>
</main><script>{INTERACTION}</script></body></html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "dist/explorer/index.html",
        help="path of the single generated HTML file",
    )
    options = parser.parse_args()
    try:
        catalog = Catalog()
        catalog.verify()
        version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"][
            "version"
        ]
        content = explorer_html(project(catalog), version)
        options.out.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=options.out.parent, prefix=".explorer-", delete=False
        ) as draft:
            draft.write(content)
        draft_path = Path(draft.name)
        try:
            draft_path.replace(options.out)
        finally:
            draft_path.unlink(missing_ok=True)
    except (OSError, ValueError, KeyError) as error:
        print(f"Explorer build failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
