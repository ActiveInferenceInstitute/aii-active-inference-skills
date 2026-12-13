#!/usr/bin/env python3
"""Build and verify the PDF and HTML manuscript with the pinned Template renderer."""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib
import importlib.metadata
import json
import math
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from collections import Counter
from dataclasses import dataclass
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.parse import unquote, urlsplit

from manuscript_plates import (
    GNN_ROUTE,
    GNN_RUN,
    PLATES,
    FigureDescription,
    draw_graphical_abstracts,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "manuscript"
CATALOGUE = ROOT / "src" / "aii_skills" / "data" / "repositories.json"
EVIDENCE = ROOT / "evidence" / "runs.json"
ROUTES = ROOT / "src/aii_skills/data/routes.json"
SKILLS = ROOT / "src/aii_skills/data/skills.json"
COVER = Path("assets/cover.png")
PROJECT = ROOT / "pyproject.toml"
OUTPUT = ROOT / "dist" / "manuscript"
PDF_COMPILER = "lualatex"
TEMPLATE_VERSION = "5.0.0"
TEMPLATE_COMMIT = "e932a5d2a4f5c75f354352b43e54039eac9f63cf"
TOKEN = re.compile(r"\{\{([^{}\n]+)\}\}")
SECTION = re.compile(r"^# .+ \{#(sec:[a-z-]+)(?: \.unnumbered)?\}$", re.MULTILINE)
CITE = re.compile(r"@([a-zA-Z][a-zA-Z0-9_-]+)")
HEX_DIGEST = re.compile(r"[a-f0-9]{64}")
PANDOC_POLYFILL = re.compile(
    r'(?m)^[ \t]*<script src="https://polyfill\.io/v3/polyfill\.min\.js\?features=es6">'
    r"</script>\n?"
)
LOCAL_MATHJAX = re.compile(
    r'(?P<src>src="(?P<path>assets/mathjax-[0-9.]+/mathjax/tex-chtml\.js)")'
    r' integrity="sha384-(?P<integrity>[A-Za-z0-9+/=]+)" crossorigin="anonymous"'
)
REPO_CATEGORIES = ("learn", "model", "apply", "audit", "maintain")
REPO_STATES = ("active", "archived", "self")


@dataclass(frozen=True)
class Manuscript:
    """One snapshot of source, metadata, and inputs for both output formats."""

    contents: dict[str, str]
    repositories: list[dict]
    runs: list[dict]
    skills: list[dict]
    gnn_route: dict
    gnn_run: dict
    cover: bytes
    json_assets: dict[str, bytes]
    version: str
    inputs: dict[str, str]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_records(data: bytes, schema: str, key: str, identifier: str) -> list[dict]:
    payload = json.loads(data)
    if not isinstance(payload, dict) or payload.get("schema") != schema:
        raise ValueError(f"{key} must declare {schema}")
    records = payload.get(key)
    if not isinstance(records, list) or not records:
        raise ValueError(f"{key} must be a nonempty array")
    ids = set()
    for record in records:
        if not isinstance(record, dict):
            raise ValueError(f"{key} records must be objects")
        value = record.get(identifier)
        if not isinstance(value, str) or not value.strip() or value in ids:
            raise ValueError(f"{key} contains a missing or repeated {identifier}: {value!r}")
        ids.add(value)
    return records


def verify_runs(runs: list[dict]) -> None:
    fields = ("skill_id", "status", "revision", "command", "runtime")
    for run in runs:
        for field in fields:
            if not isinstance(run.get(field), str) or not run[field].strip():
                raise ValueError(f"{run['id']} requires a nonempty {field}")
        fixture = run.get("fixture_sha256")
        if not isinstance(fixture, str) or not HEX_DIGEST.fullmatch(fixture):
            raise ValueError(f"{run['id']} requires a SHA-256 fixture digest")
        if "expected" not in run or "observed" not in run:
            raise ValueError(f"{run['id']} requires explicit expected and observed entries")


def language_trace(runs: list[dict]) -> tuple[str, list[str], list[float]]:
    trace = next((run for run in runs if run["id"] == "ailm-public-quickstart"), None)
    if trace is None or trace["status"] not in {"pass", "passed"}:
        raise ValueError("the manuscript requires the passing language-model trace")
    metrics = trace["metrics"]
    word = metrics["word"]
    phones = metrics["top_phones"]
    probabilities = metrics["top_probabilities"]
    if (
        not isinstance(word, str)
        or not word
        or not isinstance(phones, list)
        or not isinstance(probabilities, list)
        or len(word) != metrics["live_positions"]
        or len(phones) != len(word)
        or len(probabilities) != len(word)
        or not all(isinstance(phone, str) and phone for phone in phones)
        or not all(
            type(value) in (float, int) and math.isfinite(value) and 0 <= value <= 1
            for value in probabilities
        )
    ):
        raise ValueError(
            "invalid recorded word, phones, or probabilities for the language-model figure"
        )
    return word, phones, probabilities


def table_cell(value: str) -> str:
    """Emit authored strings as literal text in a Pandoc table cell."""

    return re.sub(r"([\\|*_~&#<>\[\]\x60])", r"\\\1", " ".join(value.split()))


def run_table(runs: list[dict]) -> str:
    heading = ["| Check | Skill | Outcome |", "|:---|:---|:---|"]
    rows = [
        "| " + " | ".join(table_cell(run[field]) for field in ("id", "skill_id", "status")) + " |"
        for run in runs
    ]
    return "\n".join([*heading, *rows])


def strict_parser_example(
    routes: list[dict], runs: list[dict], skills: list[dict]
) -> tuple[dict, dict]:
    """Bind frontmatter claims to a passing route, skill, and recorded result."""
    route = next((record for record in routes if record["id"] == GNN_ROUTE), None)
    run = next((record for record in runs if record["id"] == GNN_RUN), None)
    if (
        route is None
        or run is None
        or run["status"] != "pass"
        or run["id"] not in route["evidence"]
        or run["skill_id"] not in route["skills"]
        or run["skill_id"] not in {skill["id"] for skill in skills}
        or run["revision"] != route["revision"]
        or not re.fullmatch(r"[a-f0-9]{40}", run["revision"])
    ):
        raise ValueError("the graphical abstracts require a matching passing strict GNN check")
    for metric in ("variables", "connections"):
        value = run["metrics"].get(metric)
        if type(value) is not int or value < 0:
            raise ValueError(f"the recorded strict GNN check requires a nonnegative {metric} count")
    return route, run


def load_manuscript() -> Manuscript:
    inputs = {file: file.read_bytes() for file in (PROJECT, CATALOGUE, EVIDENCE, ROUTES, SKILLS)}
    version = tomllib.loads(inputs[PROJECT].decode())["project"]["version"]
    repositories = read_records(inputs[CATALOGUE], "aii-repositories/v1", "repositories", "name")
    runs = read_records(inputs[EVIDENCE], "aii-evidence/v1", "runs", "id")
    verify_runs(runs)
    routes = read_records(inputs[ROUTES], "aii-routes/v1", "routes", "id")
    passed = {run["id"] for run in runs if run["status"] == "pass"}
    qualified = sum(
        bool(route["evidence"]) and set(route["evidence"]) <= passed for route in routes
    )
    language_trace(runs)
    skills = read_records(inputs[SKILLS], "aii-skills/v1", "skills", "id")
    if {skill["pack"] for skill in skills} != {
        "core",
        "applications",
        "research-audit",
        "cogsec-evidence",
    }:
        raise ValueError("update the skill packaging plate when the pack roster changes")
    gnn_route, gnn_run = strict_parser_example(routes, runs, skills)
    cover_path = SOURCE / COVER
    if cover_path.is_symlink() or not cover_path.is_file():
        raise ValueError(f"the manuscript cover must be a regular source file: {COVER}")
    cover = cover_path.read_bytes()
    if not cover.startswith(bytes.fromhex("89504e470d0a1a0a")):
        raise ValueError("the manuscript cover must be a PNG")
    inputs[cover_path] = cover
    for name in ("LICENSE", "NOTICE"):
        path = ROOT / name
        inputs[path] = path.read_bytes()
    for record in repositories:
        if record.get("category") not in REPO_CATEGORIES or record.get("status") not in REPO_STATES:
            raise ValueError(f"{record['name']} has an unknown repository category or status")
    states = Counter(record["status"] for record in repositories)
    values = {
        "PACKAGE_VERSION": version,
        "TEMPLATE_VERSION": TEMPLATE_VERSION,
        "REPOSITORY_COUNT": str(len(repositories)),
        "ACTIVE_COUNT": str(states["active"]),
        "ARCHIVED_COUNT": str(states["archived"]),
        "SELF_COUNT": str(states["self"]),
        "RUN_COUNT": str(len(runs)),
        "TASK_ROUTE_COUNT": str(len(routes)),
        "QUALIFIED_ROUTE_COUNT": str(qualified),
        "PASS_COUNT": str(sum(run["status"] in {"pass", "passed"} for run in runs)),
        "EVIDENCED_SKILL_COUNT": str(len({run["skill_id"] for run in runs})),
        "RUN_TABLE": run_table(runs),
        "SKILL_COUNT": str(len(skills)),
        "GNN_VARIABLES": str(gnn_run["metrics"]["variables"]),
        "GNN_CONNECTIONS": str(gnn_run["metrics"]["connections"]),
        "GNN_COMMAND": gnn_run["command"],
    }

    sections = sorted(path for path in SOURCE.glob("*.md") if re.match(r"^\d\d_", path.name))
    if (
        len(sections) < 2
        or sections[0].name != "00_abstract.md"
        or not sections[-1].name.startswith("99_")
    ):
        raise ValueError(
            "numbered manuscript sources must start with the abstract and end with references"
        )
    plates = [SOURCE / name for name in PLATES]
    labels = set()
    citations = set()
    contents = {}
    used = set()

    def inject(match: re.Match[str]) -> str:
        name = match[1]
        if name not in values:
            raise ValueError(f"unknown manuscript variable {name!r}")
        used.add(name)
        return values[name]

    supplemental = [SOURCE / name for name in ("config.yaml", "preamble.md", "references.bib")]
    for path in [*plates, *sections, *supplemental]:
        inputs[path] = path.read_bytes()
        source = inputs[path].decode()
        if path.suffix == ".bib":
            contents[path.name] = source
            continue
        contents[path.name] = TOKEN.sub(inject, source)
        if TOKEN.search(contents[path.name]):
            raise ValueError(f"unexpected variable in hydrated {path.name}")
        if path in sections:
            headings = SECTION.findall(contents[path.name])
            if len(headings) != 1 or headings[0] in labels:
                raise ValueError(f"{path.name} requires exactly one unique section label")
            labels.update(headings)
            citations.update(CITE.findall(contents[path.name]))
        if path in plates:
            figure = PLATES[path.name]
            if not re.fullmatch(
                r"#[^\n]+\n\n!\[[^\n]+\]\(\.\./figures/"
                + re.escape(figure)
                + r"\.png\)\{#fig:"
                + re.escape(figure)
                + r"\}\s*",
                contents[path.name],
            ):
                raise ValueError(
                    f"{path.name} requires one heading and one labeled {figure} figure"
                )
    if unused := values.keys() - used:
        raise ValueError(f"unused manuscript variables: {', '.join(sorted(unused))}")
    bibliography = re.findall(r"@\w+\{([^,\s]+),", contents["references.bib"])
    if len(set(bibliography)) != len(bibliography) or citations != set(bibliography):
        raise ValueError(
            f"citation or bibliography mismatch: {sorted(citations ^ set(bibliography))}"
        )
    for path in (
        Path(__file__).resolve(),
        Path(__file__).with_name("manuscript_plates.py").resolve(),
    ):
        inputs[path] = path.read_bytes()
    return Manuscript(
        contents,
        repositories,
        runs,
        skills,
        gnn_route,
        gnn_run,
        cover,
        {path.name: inputs[path] for path in (CATALOGUE, EVIDENCE, ROUTES, SKILLS)},
        version,
        {str(path.relative_to(ROOT)): digest(data) for path, data in sorted(inputs.items())},
    )


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def draw_figures(manuscript: Manuscript, directory: Path) -> dict[str, FigureDescription]:
    matplotlib = importlib.import_module("matplotlib")
    matplotlib.use("Agg")
    plt = importlib.import_module("matplotlib.pyplot")
    directory.mkdir(parents=True)
    colors = {"active": "#0E685F", "archived": "#1F4774", "self": "#8C421B"}
    canvas = "#F6F8FC"
    ink = "#18263C"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "text.color": ink})

    def panel(title: str, subtitle: str, height: float):
        figure, axes = plt.subplots(figsize=(8.4, height), facecolor=canvas)
        axes.set_facecolor(canvas)
        figure.subplots_adjust(left=0.17, top=0.68, right=0.92, bottom=0.19)
        figure.text(0.035, 0.92, title, size=19, weight="bold", va="top")
        figure.text(0.035, 0.79, subtitle, size=10.5, va="top")
        axes.spines[["top", "right", "left", "bottom"]].set_visible(False)
        axes.tick_params(axis="both", length=0, labelcolor=ink)
        axes.set_axisbelow(True)
        axes.grid(axis="x", color="#CCD6E1", linewidth=0.65)
        return figure, axes

    def save(figure, filename: str) -> None:
        figure.savefig(directory / filename, dpi=240, facecolor=canvas)
        plt.close(figure)

    counts = Counter((record["category"], record["status"]) for record in manuscript.repositories)
    figure, axes = panel(
        "Public repository inventory",
        f"{len(manuscript.repositories)} entries by primary category and catalogue status",
        4.1,
    )
    axes.invert_yaxis()
    categories = [category.title() for category in REPO_CATEGORIES]
    left = [0] * len(categories)
    for state in REPO_STATES:
        widths = [counts[category, state] for category in REPO_CATEGORIES]
        bars = axes.barh(categories, widths, left=left, color=colors[state], label=state.title())
        for bar, width in zip(bars, widths, strict=True):
            if width:
                axes.text(
                    bar.get_x() + width / 2,
                    bar.get_y() + bar.get_height() / 2,
                    str(width),
                    ha="center",
                    va="center",
                    color="white",
                    size=10,
                    weight="bold",
                )
        left = [subtotal + width for subtotal, width in zip(left, widths, strict=True)]
    axes.legend(loc="upper center", bbox_to_anchor=(0.5, -0.19), ncols=3, frameon=False)
    axes.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    save(figure, "repository-coverage.png")

    word, phones, probabilities = language_trace(manuscript.runs)
    figure, axes = panel(
        f'Inference trace for "{word}"',
        "Highest-probability phone, by letter position, from the recorded CPU run",
        5.2,
    )
    figure.subplots_adjust(left=0.15, top=0.73, right=0.85, bottom=0.13)
    axes.invert_yaxis()
    axes.set_xlim(0, 1)
    axes.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0", "0.25", "0.50", "0.75", "1.00"])
    axes.set_xlabel("Top phone probability", labelpad=8)
    bars = axes.barh(
        [f"{index}  {letter}" for index, letter in enumerate(word.upper(), 1)],
        probabilities,
        color=colors["active"],
        height=0.60,
    )
    axes.bar_label(
        bars,
        labels=[
            f"{phone}  {value:.3f}" for phone, value in zip(phones, probabilities, strict=True)
        ],
        padding=7,
        color=ink,
        fontweight="bold",
    )
    save(figure, "language-trace.png")

    descriptions = draw_graphical_abstracts(
        directory, route=manuscript.gnn_route, run=manuscript.gnn_run, skills=manuscript.skills
    )
    descriptions.update(
        {
            "repository-coverage": {
                "alt_text": "Stacked bars show repository entries by primary category and catalog status.",
                "long_description": ". ".join(
                    f"{category.title()}: "
                    + ", ".join(f"{counts[category, state]} {state}" for state in REPO_STATES)
                    for category in REPO_CATEGORIES
                )
                + ".",
            },
            "language-trace": {
                "alt_text": f"Horizontal bars show the highest-probability phone per position in {word}.",
                "long_description": f"For {word}: "
                + ", ".join(
                    f"position {index} {letter.upper()} yields {phone} at {probability:.3f}"
                    for index, (letter, phone, probability) in enumerate(
                        zip(word, phones, probabilities, strict=True), 1
                    )
                )
                + ".",
            },
        }
    )
    write_json(
        directory / "figure_registry.json",
        {
            "figures": [
                {"label": f"fig:{name}", "filename": f"{name}.png", **description}
                for name, description in descriptions.items()
            ],
        },
    )
    return descriptions


def command_output(*command: str) -> str:
    return subprocess.check_output(command, text=True, stderr=subprocess.STDOUT, timeout=30).strip()


def load_template(path: Path):
    pin = command_output("git", "-C", str(path), "rev-parse", "HEAD")
    if pin != TEMPLATE_COMMIT:
        raise ValueError(f"expected Template commit {TEMPLATE_COMMIT}, got {pin}")
    if command_output("git", "-C", str(path), "status", "--porcelain", "--", "infrastructure"):
        raise ValueError("Template infrastructure checkout contains uncommitted changes")
    sys.path.insert(0, str(path))
    rendering = importlib.import_module("infrastructure.rendering")
    if not Path(rendering.__file__).resolve().is_relative_to(path):
        raise ValueError("imported Template renderer does not come from the pinned checkout")
    return rendering


class WebAssets(HTMLParser):
    """Read the active resource references of the rendered manuscript."""

    def __init__(self, root: Path):
        super().__init__()
        self.root = root
        self.ids: list[str] = []
        self.images: dict[str, str] = {}
        self.text: list[str] = []

    def handle_data(self, data: str) -> None:
        self.text.append(data)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if identifier := attributes.get("id"):
            self.ids.append(identifier)
        if tag == "img" and (source := attributes.get("src")):
            self.images[source] = attributes.get("alt") or ""
        for key, value in attrs:
            if value is None or (key != "src" and (tag, key) != ("link", "href")):
                continue
            resource = urlsplit(value)
            target = (self.root / "web" / unquote(resource.path)).resolve()
            if resource.scheme or resource.netloc or not target.is_relative_to(self.root):
                raise ValueError(f"HTML references a nonlocal asset: {value}")
            if not target.is_file():
                raise ValueError(f"HTML references a missing asset: {value}")


def prepare_offline_html(html: Path) -> None:
    """Check Template's local MathJax checksum and enable direct file opening."""

    def local_script(match: re.Match[str]) -> str:
        script = (html.parent / match["path"]).read_bytes()
        sha384 = base64.b64encode(hashlib.sha384(script).digest()).decode("ascii")
        if sha384 != match["integrity"]:
            raise ValueError("Template's local MathJax file does not match its integrity digest")
        # File URLs have opaque origins. SRI-bearing scripts require a CORS response
        # even when the script is in the same unzipped artifact.
        return match["src"]

    rendered = PANDOC_POLYFILL.sub("", html.read_text(encoding="utf-8"))
    rendered, substitutions = LOCAL_MATHJAX.subn(local_script, rendered)
    if substitutions != 1:
        raise ValueError("could not verify the one local MathJax resource")
    html.write_text(rendered, encoding="utf-8")


def verify_pdf_figure_tags(pdf, figures: dict[str, FigureDescription], cover_alt: str) -> None:
    root = pdf.root_object
    marked = root["/MarkInfo"].get("/Marked") if "/MarkInfo" in root else None
    if not getattr(marked, "value", False) or "/StructTreeRoot" not in root:
        raise ValueError("PDF structure tags are missing")

    first_pages = {cover_alt: pdf.pages[0].indirect_reference}
    first_pages.update(
        {
            figures[name]["alt_text"]: pdf.pages[index].indirect_reference
            for index, name in enumerate(PLATES.values(), 1)
        }
    )
    found = []
    nodes = [root["/StructTreeRoot"]]
    while nodes:
        node = nodes.pop().get_object()
        if isinstance(node, list):
            nodes.extend(reversed(node))
        elif isinstance(node, dict):
            if node.get("/S") == "/Figure":
                alt = node.get("/Alt")
                if not isinstance(alt, str) or not alt.strip():
                    raise ValueError("a PDF figure tag lacks alternative text")
                found.append(alt)
                if alt in first_pages:
                    content = node["/K"]
                    if not isinstance(content, dict) or (
                        "/Pg" not in content or content.raw_get("/Pg") != first_pages[alt]
                    ):
                        raise ValueError(f"PDF figure tag is missing its expected page: {alt}")
            if "/K" in node:
                nodes.append(node["/K"])
    expected = [cover_alt, *(figure["alt_text"] for figure in figures.values())]
    if found != expected:
        raise ValueError(
            "PDF figures lack the exact ordered alternative text in the structure tree"
        )


def verify_bundle(
    bundle: Path,
    manuscript: Manuscript,
    figures: dict[str, FigureDescription],
    cover_alt: str,
) -> int:
    pypdf = importlib.import_module("pypdf")
    image = importlib.import_module("PIL.Image")
    pdf = pypdf.PdfReader(bundle / "active-inference-skills.pdf")
    if len(pdf.pages) < 5:
        raise ValueError("PDF does not contain the cover, three plates, and the written abstract")
    verify_pdf_figure_tags(pdf, figures, cover_alt)
    raw_pages = [page.extract_text() for page in pdf.pages]
    page_text = [" ".join(text.split()) for text in raw_pages]
    for token in ("Active Inference Skills", "Active Inference Institute", "A portable library"):
        if token not in page_text[0]:
            raise ValueError(f"PDF cover is missing selectable text: {token}")
    if len(pdf.pages[0].images) != 1:
        raise ValueError("PDF cover must contain one illustration")
    actual_cover = pdf.pages[0].images[0].image.convert("RGB")
    with image.open(BytesIO(manuscript.cover)) as authored_cover:
        expected_cover = authored_cover.convert("RGB")
    if (
        actual_cover.size != expected_cover.size
        or actual_cover.tobytes() != expected_cover.tobytes()
    ):
        raise ValueError("PDF does not embed the authored cover illustration")
    for index, (source, name) in enumerate(PLATES.items(), 1):
        heading = (
            manuscript.contents[source].splitlines()[0].removeprefix("# ").removesuffix(" {-}")
        )
        caption = manuscript.contents[source].split("![", 1)[1].split("](", 1)[0]
        if (
            heading not in page_text[index]
            or caption not in page_text[index]
            or len(pdf.pages[index].images) != 1
        ):
            raise ValueError(f"PDF page {index + 1} is missing its plate or caption: {heading}")
        actual = pdf.pages[index].images[0].image.convert("RGB")
        with image.open(bundle / "figures" / f"{name}.png") as source_image:
            expected = source_image.convert("RGB")
        if actual.size != expected.size or actual.tobytes() != expected.tobytes():
            raise ValueError(f"PDF page {index + 1} does not embed the staged plate: {name}")
    abstract_start = " ".join(manuscript.contents["00_abstract.md"].split("\n\n")[1].split()[:6])
    if "Abstract" not in page_text[4] or abstract_start not in page_text[4]:
        raise ValueError("the written abstract must start on physical PDF page 5")
    if not pdf.outline:
        raise ValueError("PDF section bookmarks are missing")
    raw_pdf = "\n".join(raw_pages)
    trace_position = raw_pdf.find("Top inferred phone and probability")
    references = re.search(r"^(?:\d+\s+)?References[ \t]*$", raw_pdf, re.MULTILINE)
    if references is None or not 0 <= trace_position < references.start():
        raise ValueError("the language trace figure must appear before the references")
    pdf_text = " ".join(page_text)

    html = (bundle / "web" / "index.html").read_text(encoding="utf-8")
    web = WebAssets(bundle)
    web.feed(html)
    web.close()
    ordered = (
        "paper-cover",
        "paper-frontmatter-1",
        "paper-frontmatter-2",
        "paper-frontmatter-3",
        "TOC",
        "paper-body",
        "sec:abstract",
    )
    if any(web.ids.count(identifier) != 1 for identifier in ordered) or [
        identifier for identifier in web.ids if identifier in ordered
    ] != list(ordered):
        raise ValueError("HTML cover, plates, navigation, and body are missing or out of order")
    if (
        web.images.get("assets/paper-cover.png") != cover_alt
        or (bundle / "web" / "assets" / "paper-cover.png").read_bytes() != manuscript.cover
    ):
        raise ValueError("HTML cover is missing its illustration or alternative text")
    text = " ".join(" ".join(web.text).split())
    for name, description in figures.items():
        if web.images.get(f"../figures/{name}.png") != description["alt_text"] or (
            description["long_description"] not in text
        ):
            raise ValueError(
                f"HTML is missing the local figure, alt text, or description for {name}"
            )
    for artifact in (pdf_text, html):
        if "Recorded checks" not in artifact or TOKEN.search(artifact):
            raise ValueError(
                "rendered manuscript lacks expected text or contains unresolved variables"
            )
    return len(pdf.pages)


def source_state() -> dict[str, str | bool | None]:
    if not (ROOT / ".git").exists():
        return {"revision": None, "dirty": None}
    return {
        "revision": command_output("git", "-C", str(ROOT), "rev-parse", "HEAD"),
        "dirty": bool(command_output("git", "-C", str(ROOT), "status", "--porcelain")),
    }


def build(manuscript: Manuscript, template_dir: Path, source: dict[str, str | bool | None]) -> None:
    rendering = load_template(template_dir)
    for tool in ("pandoc", "pandoc-crossref", PDF_COMPILER, "bibtex"):
        if shutil.which(tool) is None:
            raise ValueError(f"required manuscript tool is missing: {tool}")
    if not (template_dir / "node_modules" / "mathjax" / "tex-chtml.js").is_file():
        raise ValueError("prepare the Template's locked Node dependencies to render offline HTML")
    OUTPUT.parent.mkdir(exist_ok=True)
    # The Template local asset writer confines HTML output within its checkout.
    with (
        tempfile.TemporaryDirectory(prefix=".skills-manuscript-", dir=template_dir) as work,
        tempfile.TemporaryDirectory(prefix=".manuscript-", dir=OUTPUT.parent) as publication,
    ):
        stage = Path(work)
        sources = stage / "docs" / "manuscript"
        sources.mkdir(parents=True)
        for name, content in manuscript.contents.items():
            (sources / name).write_text(content, encoding="utf-8")
        (sources / COVER).parent.mkdir()
        (sources / COVER).write_bytes(manuscript.cover)
        yaml = importlib.import_module("yaml")
        settings = yaml.safe_load(manuscript.contents["config.yaml"])
        if settings["metadata"].get("tagged_pdf") is not True:
            raise ValueError("enable Template's tagged PDF configuration")
        paper = settings["paper"]
        if (
            tuple(paper["frontmatter"]) != tuple(PLATES)
            or paper["cover"]["image"] != COVER.as_posix()
        ):
            raise ValueError(
                "Template cover and frontmatter must match the admitted source inventory"
            )
        cover_alt = paper["cover"]["alt"]
        if not isinstance(cover_alt, str) or not cover_alt.strip():
            raise ValueError("Template cover requires authored alternative text")
        figures = stage / "output" / "figures"
        figure_descriptions = draw_figures(manuscript, figures)
        config = rendering.RenderingConfig(
            manuscript_dir=str(sources),
            output_dir=str(stage / "output"),
            figures_dir=str(figures),
            pdf_dir=str(stage / "output" / "pdf"),
            web_dir=str(stage / "output" / "web"),
            template_dir=str(template_dir / "infrastructure" / "rendering" / "templates"),
            web_asset_mode="local",
            enable_slides=False,
        )
        manager = rendering.RenderManager(config, manuscript_dir=sources, figures_dir=figures)
        sections = [
            sources / name
            for name in manuscript.contents
            if name in PLATES or re.match(r"^\d\d_", name)
        ]
        pdf_path = manager.render_combined_pdf(sections, sources, "active-inference-skills")
        web_path = manager.render_combined_web(sections, sources, "active-inference-skills")
        bundle = Path(publication) / "bundle"
        bundle.mkdir()
        shutil.copy2(pdf_path, bundle / "active-inference-skills.pdf")
        shutil.copytree(
            web_path.parent, bundle / "web", ignore=shutil.ignore_patterns("_*.md", "*.log")
        )
        prepare_offline_html(bundle / "web" / "index.html")
        shutil.copytree(figures, bundle / "figures")
        licenses = bundle / "licenses"
        licenses.mkdir()
        shutil.copy2(ROOT / "LICENSE", licenses / "institute-apache-2.0.txt")
        shutil.copy2(ROOT / "NOTICE", licenses / "institute-notice.txt")
        shutil.copy2(
            template_dir
            / "infrastructure"
            / "rendering"
            / "assets"
            / "fonts"
            / "liberation"
            / "OFL.txt",
            licenses / "liberation-ofl.txt",
        )
        shutil.copy2(
            template_dir / "node_modules" / "mathjax" / "LICENSE",
            licenses / "mathjax-apache-2.0.txt",
        )
        for name, data in manuscript.json_assets.items():
            (bundle / name).write_bytes(data)
        pages = verify_bundle(bundle, manuscript, figure_descriptions, cover_alt)
        if source_state() != source or load_manuscript().inputs != manuscript.inputs:
            raise ValueError("manuscript source changed during rendering; build again")
        artifacts = {
            path.relative_to(bundle).as_posix(): digest(path.read_bytes())
            for path in sorted(bundle.rglob("*"))
            if path.is_file()
        }
        write_json(
            bundle / "render-receipt.json",
            {
                "schema": "aii-manuscript-render/v1",
                "version": manuscript.version,
                "source": source,
                "template": {"version": TEMPLATE_VERSION, "commit": TEMPLATE_COMMIT},
                "toolchain": {
                    "python": platform.python_version(),
                    "matplotlib": importlib.metadata.version("matplotlib"),
                    "pandoc": command_output("pandoc", "--version").splitlines()[0],
                    "pandoc-crossref": command_output("pandoc-crossref", "--version").splitlines()[
                        0
                    ],
                    "lualatex": command_output(PDF_COMPILER, "--version").splitlines()[0],
                },
                "inputs": manuscript.inputs,
                "artifacts": artifacts,
                "pdf_pages": pages,
            },
        )
        install_bundle(bundle, Path(publication) / "previous")
    print(f"Rendered {pages} PDF pages and local HTML in {OUTPUT.relative_to(ROOT)}")


def install_bundle(bundle: Path, previous: Path) -> None:
    if OUTPUT.is_symlink() or (OUTPUT.exists() and not (OUTPUT / "render-receipt.json").is_file()):
        raise ValueError(f"refusing to replace an unrecognized output at {OUTPUT}")
    if OUTPUT.exists():
        OUTPUT.rename(previous)
    try:
        bundle.rename(OUTPUT)
    except OSError:
        if previous.is_dir():
            previous.rename(OUTPUT)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="check manuscript inputs without rendering"
    )
    parser.add_argument(
        "--template-dir", type=Path, help=f"checkout of docxology/template v{TEMPLATE_VERSION}"
    )
    args = parser.parse_args()
    if not args.check and args.template_dir is None:
        parser.error("rendering requires --template-dir")
    try:
        source = source_state() if not args.check else {}
        manuscript = load_manuscript()
        if args.check:
            print(
                f"Verified manuscript inputs for v{manuscript.version} and {len(manuscript.runs)} checks"
            )
        else:
            build(manuscript, args.template_dir.resolve(), source)
    except (
        ImportError,
        KeyError,
        OSError,
        RuntimeError,
        ValueError,
        subprocess.SubprocessError,
    ) as exc:
        print(f"render_manuscript: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
