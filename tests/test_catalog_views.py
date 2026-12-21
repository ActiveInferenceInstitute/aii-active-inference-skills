"""Exercise the offline destinations and link checking against the source catalog."""

import importlib
import os
import re
import subprocess
from dataclasses import replace
from pathlib import Path

from aii_skills.catalog import Catalog

ROOT = Path(__file__).resolve().parents[1]


def test_explorer_contains_the_same_catalog_and_scoped_runs(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    projections = importlib.import_module("catalog_views")
    explorer = importlib.import_module("build_skill_explorer")
    catalog = Catalog(ROOT / "src/aii_skills/data")
    catalog.verify()
    view = projections.project(catalog, ROOT)
    page = explorer.explorer_html(view, "test")
    assert page == explorer.explorer_html(view, "test")

    # These rows are in the original markup, so the catalog also works without scripts.
    assert len(re.findall(r'<tr id="route-', page)) == len(catalog.task_profiles)
    assert len(re.findall(r'<article id="skill-', page)) == len(catalog.skills)
    assert len(re.findall(r'<article id="run-', page)) == len(catalog.runs)
    assert not re.search(r"<(?:script|link|img|iframe)\b[^>]*\b(?:src|href)=", page)
    assert len(set(re.findall(r'\bid="([^"]+)"', page))) == len(re.findall(r'\bid="([^"]+)"', page))
    connected = re.search(r'<tr id="route-ailm-connected-trace"[^>]*>.*?</tr>', page)
    assert connected
    assert 'data-status="reference"' in connected[0]
    assert 'data-runs=""' in connected[0]
    assert "ailm-public-quickstart" not in connected[0]
    assert 'id="run-ailm-public-quickstart"' in page

    index = projections.markdown_evidence(view)
    routes = projections.markdown_routes(view)
    assert all(f'id="run-{run["id"]}"' in index for run in catalog.runs)
    assert all(f'id="route-{route["id"]}"' in routes for route in catalog.task_profiles)
    assert "catalog-evidence.md#run-ailm-public-quickstart" in routes


def test_maintained_guide_links_are_checked(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    checker = importlib.import_module("check_repository_docs")
    (tmp_path / "PKG-INFO").touch()
    (tmp_path / "README.md").touch()
    (tmp_path / "AGENTS.md").touch()
    guides = tmp_path / "docs/guides"
    guides.mkdir(parents=True)
    for directory in (guides, guides.parent):
        (directory / "README.md").touch()
        (directory / "AGENTS.md").touch()
    guide = guides / "standalone.md"
    guide.write_text("[Missing](missing.md)\n", encoding="utf-8")
    _, issues = checker.verify(tmp_path)
    assert issues == ["docs/guides/standalone.md: missing checkout target: missing.md"]
    guide.write_text("## A worked case\n[Jump](#a-worked-case)\n", encoding="utf-8")
    _, issues = checker.verify(tmp_path)
    assert issues == []


def test_only_rendered_sections_defer_staged_links(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    checker = importlib.import_module("check_repository_docs")
    plates = importlib.import_module("manuscript_plates").PLATES
    for key in list(os.environ):
        if key.startswith("GIT_"):
            monkeypatch.delenv(key)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_SYSTEM", os.devnull)

    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True)

    docs = tmp_path / "docs"
    manuscript = docs / "manuscript"
    figures = docs / "figures"
    for directory in (tmp_path, docs, manuscript, figures):
        directory.mkdir(exist_ok=True)
        for guide in ("README.md", "AGENTS.md"):
            (directory / guide).touch()
    for plate, name in plates.items():
        (manuscript / plate).write_text(f"![plate](../figures/{name}.png)\n", encoding="utf-8")
    links = "![](../figures/plot.png)\n[checks](../runs.json)\n"
    downloads = "[plot](../figures/plot.png?download=1)\n[checks](../runs.json?download=1)\n"
    (manuscript / "04_evidence.md").write_text(links + downloads, encoding="utf-8")
    pages = ("AGENTS.md", "README.md", "notes.md", "preamble.md")
    for page in pages:
        (manuscript / page).write_text(links, encoding="utf-8")
    (manuscript / "README.md").write_text(
        '<img src="../figures/plot.png">\n<a href="../runs.json">Open the ledger</a>\n',
        encoding="utf-8",
    )
    targets = ("../figures/plot.png", "../runs.json")
    missing = [
        f"docs/manuscript/{page}: missing checkout target: {target}"
        for page in pages
        for target in targets
    ]

    # An unpacked sdist has the shipped files but no Git index.
    (tmp_path / "PKG-INFO").touch()
    assert checker.verify(tmp_path)[1] == missing
    for target in targets:
        (manuscript / target).touch()
    assert checker.verify(tmp_path)[1] == []
    git("init", "--quiet", "--template=")
    assert checker.verify(tmp_path)[1] == [
        "AGENTS.md: missing folder guide",
        "README.md: missing folder guide",
    ]
    git("add", ".")
    assert checker.verify(tmp_path)[1] == []
    git("rm", "--cached", "--quiet", "docs/figures/plot.png", "docs/runs.json")
    assert checker.verify(tmp_path)[1] == missing
    with monkeypatch.context() as caller:
        caller.setenv("GIT_INDEX_FILE", str(tmp_path / "other-index"))
        assert checker.verify(tmp_path)[1] == missing
    plot = figures / "plot.png"
    plot.unlink()
    plot.symlink_to("README.md")
    assert checker.verify(tmp_path)[1] == missing
    plot.unlink()
    plot.touch()
    git("add", ".")
    for target in targets:
        (manuscript / target).unlink()
    plot.mkdir()  # Keep the pathname present with the wrong file type.
    assert checker.verify(tmp_path)[1] == missing


def test_guide_links_distinguish_visible_html_examples_and_directory_urls(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    checker = importlib.import_module("check_repository_docs")
    source = Path("README.md")
    target = Path("docs/guide.md")
    (tmp_path / target.parent).mkdir()
    (tmp_path / target).write_text("# Overview\n", encoding="utf-8")
    (tmp_path / source).write_text(
        "[Directory](docs/)\n[File](docs/guide.md/)\n"
        "[Also a directory](docs/guide.md/folder/..)\n"
        "<a\n href='docs/guide.md#overview'>Guide</a>\n"
        '<img alt="example" src="docs/missing.png">\n'
        '<a href="file:///local/guide.md">Local copy</a>\n'
        '<a href="https://example.org/">External</a>\n'
        '<!-- <img src="comment.png"> -->\n'
        "`![](literal.png)` and <!-- ![](comment.png) -->\n"
        '`<img src="literal.png">` and ``<a href="literal.md">``\n'
        '```html\n<a href="example.md">Example</a>\n```\n',
        encoding="utf-8",
    )
    assert checker.links_in(tmp_path, source, {source, target}, {target.parent}) == [
        "README.md: missing checkout target: docs/guide.md/",
        "README.md: missing checkout target: docs/guide.md/folder/..",
        "README.md: missing checkout target: docs/missing.png",
        "README.md: machine-local file URL: file:///local/guide.md",
    ]


def test_guide_code_spans_respect_escapes_and_block_boundaries(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    checker = importlib.import_module("check_repository_docs")
    guide = tmp_path / "README.md"
    guide.write_text(
        "Type \\` before [ledger](../runs.json) and \\` after.\n\n"
        "One unmatched ` delimiter.\n\n[visible](other.md)\n\nAnother ` delimiter.\n\n"
        "\\[literal](example.md) and \\\\[visible](even.md)\n\n"
        "A ``multiline ` example\n[ignored](example.md)`` within one paragraph.\n\n"
        "An unmatched ` before a fence\n```text\n[ignored](example.md)\n```\n"
        "[after](after.md) and another ` delimiter.\n",
        encoding="utf-8",
    )
    assert checker.destinations(guide) == ["../runs.json", "other.md", "even.md", "after.md"]


def test_missing_fixture_for_unavailable_record_is_visible(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    projections = importlib.import_module("catalog_views")
    explorer = importlib.import_module("build_skill_explorer")
    catalog = Catalog(ROOT / "src/aii_skills/data")
    record = {**catalog.runs[0], "id": "unavailable-fixture", "status": "unavailable"}
    record.pop("fixture_sha256")
    catalog.runs.append(record)
    assert catalog.verify()["runs"]["unavailable"] == 1

    view = projections.project(catalog, ROOT)
    unavailable = projections.markdown_evidence(view).split("### unavailable-fixture", 1)[1]
    assert "SHA-256 `Not recorded`" in unavailable
    html_record = explorer.explorer_html(view, "test").split('id="run-unavailable-fixture"', 1)[1]
    assert "Fixture SHA-256</strong> · <code>Not recorded</code>" in html_record


def test_manuscript_and_explorer_share_contrast_and_keyboard_styles(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    explorer = importlib.import_module("build_skill_explorer")
    renderer = importlib.import_module("render_manuscript")
    palette = importlib.import_module("visual_theme")

    def luminance(color):
        scaled = (int(color[index : index + 2], 16) / 255 for index in (1, 3, 5))
        linear = (
            value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
            for value in scaled
        )
        return sum(
            weight * value for weight, value in zip((0.2126, 0.7152, 0.0722), linear, strict=True)
        )

    for foreground in (palette.BLACK, palette.GRAY, palette.RED):
        for background in (palette.WHITE, palette.PALE):
            assert (luminance(background) + 0.05) / (luminance(foreground) + 0.05) >= 4.5

    original = "<head><style>a { color: #5b6ee0; } code span.at { color: #1f6f8b; }</style></head>"
    manuscript = renderer.publication_html_theme(original)
    assert "#5b6ee0" not in manuscript and "#1f6f8b" not in manuscript
    assert "code.sourceCode span { color: var(--ink); }" in manuscript
    assert "code.sourceCode span.co { color: var(--muted); }" in manuscript
    assert ".toc a, #TOC a, #TOC a:not(:hover)" in manuscript
    for page in (explorer.STYLE, manuscript):
        assert palette.HTML_PALETTE in page
        assert "text-decoration: underline" in page
        assert ":focus-visible { outline: 3px solid var(--accent); outline-offset: 3px; }" in page


def test_unfiltered_workflow_links_include_packs_without_routes(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    projections = importlib.import_module("catalog_views")
    explorer = importlib.import_module("build_skill_explorer")
    view = projections.project(Catalog(ROOT / "src/aii_skills/data"), ROOT)
    view = replace(
        view,
        routes=tuple(route for route in view.routes if "cogsec-evidence" not in route["packs"]),
    )
    page = explorer.explorer_html(view, "test")
    for pack in view.packs:
        count = sum(s["pack"] == pack for s in view.skills)
        noun = "workflow" if count == 1 else "workflows"
        link = f'<a href="#pack-{pack}" data-pack="{pack}">{pack} · {count} {noun}</a>'
        assert page.count(link) == 1
        assert page.count(f'id="pack-{pack}"') == 1
    assert 'href="#pack-cogsec-evidence"' in page
