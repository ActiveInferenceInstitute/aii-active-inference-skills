#!/usr/bin/env python3
"""Build and verify the PDF and HTML manuscript with the pinned Template renderer."""

from __future__ import annotations

import argparse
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
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "manuscript"
CATALOGUE = ROOT / "src" / "aii_skills" / "data" / "repositories.json"
EVIDENCE = ROOT / "evidence" / "runs.json"
ROUTES = ROOT / "src/aii_skills/data/routes.json"
PROJECT = ROOT / "pyproject.toml"
OUTPUT = ROOT / "dist" / "manuscript"
TEMPLATE_VERSION = "5.0.0"
TEMPLATE_COMMIT = "e932a5d2a4f5c75f354352b43e54039eac9f63cf"
TOKEN = re.compile(r"\{\{([^{}\n]+)\}\}")
SECTION = re.compile(r"^# .+ \{#(sec:[a-z-]+)\}$", re.MULTILINE)
CITE = re.compile(r"@([a-zA-Z][a-zA-Z0-9_-]+)")
HEX_DIGEST = re.compile(r"[a-f0-9]{64}")
PANDOC_POLYFILL = re.compile(
    r'(?m)^[ \t]*<script src="https://polyfill\.io/v3/polyfill\.min\.js\?features=es6">'
    r"</script>\n?"
)
REPO_CATEGORIES = ("learn", "model", "apply", "audit", "maintain")
REPO_STATES = ("active", "archived", "self")


@dataclass(frozen=True)
class Manuscript:
    """One snapshot of source, metadata, and inputs for both output formats."""

    contents: dict[str, str]
    repositories: list[dict]
    runs: list[dict]
    catalogue_json: bytes
    evidence_json: bytes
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


def load_manuscript() -> Manuscript:
    inputs = {file: file.read_bytes() for file in (PROJECT, CATALOGUE, EVIDENCE, ROUTES)}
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
    }

    sections = sorted(path for path in SOURCE.glob("*.md") if re.match(r"^\d\d_", path.name))
    if len(sections) < 2 or not sections[-1].name.startswith("99_"):
        raise ValueError("the numbered manuscript must end with a references section")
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
    for path in [*sections, *supplemental]:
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
    if unused := values.keys() - used:
        raise ValueError(f"unused manuscript variables: {', '.join(sorted(unused))}")
    bibliography = re.findall(r"@\w+\{([^,\s]+),", contents["references.bib"])
    if len(set(bibliography)) != len(bibliography) or citations != set(bibliography):
        raise ValueError(
            f"citation or bibliography mismatch: {sorted(citations ^ set(bibliography))}"
        )
    inputs[Path(__file__).resolve()] = Path(__file__).read_bytes()
    return Manuscript(
        contents,
        repositories,
        runs,
        inputs[CATALOGUE],
        inputs[EVIDENCE],
        version,
        {str(path.relative_to(ROOT)): digest(data) for path, data in sorted(inputs.items())},
    )


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def draw_figures(manuscript: Manuscript, directory: Path) -> dict[str, str]:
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

    descriptions = {
        "repository-coverage": ". ".join(
            f"{category.title()}: "
            + ", ".join(f"{counts[category, state]} {state}" for state in REPO_STATES)
            for category in REPO_CATEGORIES
        ),
        "language-trace": f"For {word}: "
        + ", ".join(
            f"position {index} {letter.upper()} yields {phone} at {probability:.3f}"
            for index, (letter, phone, probability) in enumerate(
                zip(word, phones, probabilities, strict=True), 1
            )
        )
        + ".",
    }
    write_json(
        directory / "figure_registry.json",
        {
            "figures": [
                {"label": f"fig:{name}", "filename": f"{name}.png", "alt_text": alt}
                for name, alt in descriptions.items()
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

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for key, value in attrs:
            if value is None or (key != "src" and (tag, key) != ("link", "href")):
                continue
            resource = urlsplit(value)
            target = (self.root / "web" / unquote(resource.path)).resolve()
            if resource.scheme or resource.netloc or not target.is_relative_to(self.root):
                raise ValueError(f"HTML references a nonlocal asset: {value}")
            if not target.is_file():
                raise ValueError(f"HTML references a missing asset: {value}")


def verify_bundle(bundle: Path, figure_alts: dict[str, str]) -> int:
    pypdf = importlib.import_module("pypdf")
    pdf = pypdf.PdfReader(bundle / "active-inference-skills.pdf")
    pdf_text = " ".join(page.extract_text() for page in pdf.pages)
    html = (bundle / "web" / "index.html").read_text(encoding="utf-8")
    WebAssets(bundle).feed(html)
    for name, alt in figure_alts.items():
        if f"../figures/{name}.png" not in html or alt not in html:
            raise ValueError(f"HTML is missing the local path or alt text for {name}")
    for text in (pdf_text, html):
        if (
            "Active Inference Skills" not in text
            or "Recorded checks" not in text
            or TOKEN.search(text)
        ):
            raise ValueError(
                "rendered manuscript lacks expected text or contains unresolved variables"
            )
    return len(pdf.pages)


def build(manuscript: Manuscript, template_dir: Path) -> None:
    rendering = load_template(template_dir)
    for tool in ("pandoc", "pandoc-crossref", "xelatex", "bibtex"):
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
        figures = stage / "output" / "figures"
        figure_alts = draw_figures(manuscript, figures)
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
        sections = [sources / name for name in manuscript.contents if re.match(r"^\d\d_", name)]
        pdf_path = manager.render_combined_pdf(sections, sources, "active-inference-skills")
        web_path = manager.render_combined_web(sections, sources, "active-inference-skills")
        bundle = Path(publication) / "bundle"
        bundle.mkdir()
        shutil.copy2(pdf_path, bundle / "active-inference-skills.pdf")
        shutil.copytree(
            web_path.parent, bundle / "web", ignore=shutil.ignore_patterns("_*.md", "*.log")
        )
        html = bundle / "web" / "index.html"
        # Pandoc 3.1 emits this legacy external script alongside local MathJax.
        html.write_text(PANDOC_POLYFILL.sub("", html.read_text(encoding="utf-8")), encoding="utf-8")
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
        (bundle / "repositories.json").write_bytes(manuscript.catalogue_json)
        (bundle / "runs.json").write_bytes(manuscript.evidence_json)
        pages = verify_bundle(bundle, figure_alts)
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
                "template": {"version": TEMPLATE_VERSION, "commit": TEMPLATE_COMMIT},
                "toolchain": {
                    "python": platform.python_version(),
                    "matplotlib": importlib.metadata.version("matplotlib"),
                    "pandoc": command_output("pandoc", "--version").splitlines()[0],
                    "pandoc-crossref": command_output("pandoc-crossref", "--version").splitlines()[
                        0
                    ],
                    "xelatex": command_output("xelatex", "--version").splitlines()[0],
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
        manuscript = load_manuscript()
        if args.check:
            print(
                f"Verified manuscript inputs for v{manuscript.version} and {len(manuscript.runs)} checks"
            )
        else:
            build(manuscript, args.template_dir.resolve())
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
