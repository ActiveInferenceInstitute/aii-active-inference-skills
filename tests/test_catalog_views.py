"""Exercise the offline destinations and link checking against the source catalog."""

import importlib
import re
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
