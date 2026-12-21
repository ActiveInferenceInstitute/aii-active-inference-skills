"""Check portable visual inputs without launching a renderer or rerunning exercises."""

from __future__ import annotations

import importlib
import json
import re
from dataclasses import replace
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def test_manuscript_frozen_visual_inputs(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    inputs = importlib.import_module("manuscript_inputs")
    plates = importlib.import_module("manuscript_plates")
    manuscript = inputs.load_manuscript()
    assert manuscript.learning_run["id"] == "learning-perception-transfer"
    assert [row["mean"] for row in manuscript.lessons.gaussian] == [-1, -1.1875]
    assert manuscript.lessons.categorical[-1]["posterior"] == pytest.approx([1 / 22, 21 / 22])
    assert [row["policy_precision"] for row in manuscript.lessons.policy] == [0.1, 1, 10]
    assert ("aii-run-ecological-control", "aii-discrete-perception") in plates.prerequisite_edges(
        manuscript.skills
    )
    for name in (
        "scripts/manuscript_inputs.py",
        "scripts/manuscript_figures.py",
        "scripts/manuscript_plates.py",
        "scripts/worked_visuals.py",
        "evidence/learning-v02/observed.json",
    ):
        assert name in manuscript.inputs


def test_rejects_observations_that_disagree_with_fixture(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    lesson = importlib.import_module("worked_visuals")
    observations = json.loads(lesson.OBSERVATIONS.read_bytes())
    observations["gaussian"][0]["mean"] = -1.1
    with pytest.raises(ValueError, match="differs from the fixture"):
        lesson.load_lessons(lesson.FIXTURE.read_bytes(), json.dumps(observations).encode())


def test_inventory_covers_every_skill_and_does_not_transfer_profile_evidence(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    manuscript = importlib.import_module("manuscript_inputs").load_manuscript()
    inventory = json.loads(manuscript.json_assets["skill-inventory.json"])
    rows = {row["id"]: row for row in inventory["skills"]}
    assert set(rows) == {skill["id"] for skill in manuscript.skills}
    assert sum(len(row["checks"]) for row in rows.values()) == len(manuscript.runs)
    assert sum(len(row["references"]) for row in rows.values()) == sum(
        len(skill["reference_sha256"]) for skill in manuscript.skills
    )
    assert all(f"`{skill_id}`" in manuscript.contents["07_skill_inventory.md"] for skill_id in rows)
    assert "**Required inputs.**" in manuscript.contents["07_skill_inventory.md"]
    assert "**Profile evidence.**" in manuscript.contents["07_skill_inventory.md"]

    language = rows["aii-inspect-language-trace"]
    connected = next(
        profile for profile in language["profiles"] if profile["id"] == "ailm-connected-trace"
    )
    assert connected["qualification"] == "reference"
    assert not connected["evidence"]
    assert language["checks"] == [{"id": "ailm-public-quickstart", "status": "pass"}]
    assert "scripts/manuscript_skill_inventory.py" in manuscript.inputs
    assert (
        language["entrypoint"] == "src/aii_skills/data/skills/aii-inspect-language-trace/SKILL.md"
    )
    assert "/blob/" in connected["source"]
    assert "`ailm-public-quickstart`" in manuscript.contents["07_skill_inventory.md"]


def test_inventory_links_edition_source_when_rendering_a_clean_commit(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    inputs = importlib.import_module("manuscript_inputs")
    revision = "c" * 40
    manuscript = inputs.load_manuscript(revision)
    inventory = json.loads(manuscript.json_assets["skill-inventory.json"])
    text = manuscript.contents["07_skill_inventory.md"]
    for skill in inventory["skills"]:
        assert f"/blob/{revision}/{skill['entrypoint']})" in text


def test_archive_identifiers_use_exact_https_links(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    renderer = importlib.import_module("render_manuscript")
    assert renderer.archive_statement(renderer.archive_dois({})) == ""
    settings = {
        "publication": {
            "doi": "10.5281/zenodo.1",
            "version_doi": "10.5281/zenodo.2",
            "version_record": "https://zenodo.org/records/2",
        }
    }
    statement = renderer.archive_statement(renderer.archive_dois(settings))
    assert "This edition [10.5281/zenodo.2](https://doi.org/10.5281/zenodo.2)" in statement
    assert "All editions [10.5281/zenodo.1](https://doi.org/10.5281/zenodo.1)" in statement
    settings["publication"]["version_record"] = "https://zenodo.org/records/3"
    with pytest.raises(ValueError, match="exact Zenodo edition"):
        renderer.archive_dois(settings)
    with pytest.raises(ValueError, match="production Zenodo DOI"):
        renderer.archive_dois({"publication": {"version_doi": "10.5072/zenodo.2"}})


def test_atlas_summarizes_catalog_growth_and_the_inventory_lists_every_skill(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    plates = importlib.import_module("manuscript_plates")
    projection = importlib.import_module("manuscript_skill_inventory")
    manuscript = importlib.import_module("manuscript_inputs").load_manuscript()
    pack_sizes = {
        "core": 24,
        "applications": 9,
        "research-audit": 9,
        "cogsec-evidence": 9,
        "extensions": 6,
    }
    skills = [
        {**manuscript.skills[0], "id": f"growth-fixture-{pack}-{index}", "pack": pack}
        for pack, count in pack_sizes.items()
        for index in range(count)
    ]
    messages = []

    class RecordedPlate:
        def __init__(self, kicker, title, premise, *, height):
            messages.append(title)

        def text(self, x, y, message, **kwargs):
            messages.append(message)

        def rule(self, *args, **kwargs):
            pass

        vertical = bar = rule

        def save(self, directory, name):
            assert directory == tmp_path
            assert name == "question-to-workflow"

    monkeypatch.setattr(plates, "Plate", RecordedPlate)
    summary = plates._atlas(tmp_path, skills)
    assert summary["alt_text"].startswith("An atlas summarizes 57 skills across 5 packs")
    assert "Core contains 24 skills" in summary["long_description"]
    assert "Applications contains 9 skills" in summary["long_description"]
    assert "Research audit contains 9 skills" in summary["long_description"]
    assert "CogSec evidence (9), Extensions (6)" in summary["long_description"]
    assert {"24 skills", "9 skills", "15 skills", "2 packs in this group"}.issubset(messages)

    long_pack = "long-lived-research-methods-and-reproducibility-audit"
    four_packs = [
        {**manuscript.skills[0], "id": f"growth-fixture-{pack}", "pack": pack}
        for pack in ("core", "applications", "research-audit", long_pack)
    ]
    messages.clear()
    four_pack_summary = plates._atlas(tmp_path, four_packs)
    assert "LONG LIVED RESEARCH ME…" in messages
    assert (
        "Long lived research methods and reproducibility audit"
        in (four_pack_summary["long_description"])
    )

    inventory = projection.skill_inventory(skills, [], [])
    assert "| Extensions | 6 |" in projection.pack_matrix(inventory)
    inventory_text = projection.inventory_markdown(inventory)
    assert "## Extensions" in inventory_text
    assert all(f"`{skill['id']}`" in inventory_text for skill in skills)


def test_boundary_matrix_requires_a_passing_receipt_for_each_case(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    inputs = importlib.import_module("manuscript_inputs")
    manuscript = inputs.load_manuscript()
    run_id = "gnn-two-state-admission-controls"
    rendered = manuscript.contents["03_workflows.md"]
    assert f"`{run_id}`" in rendered
    assert "No worker was invoked" in rendered

    runs = [
        {**row, "status": "unavailable"} if row["id"] == run_id else row for row in manuscript.runs
    ]
    with pytest.raises(ValueError, match=run_id):
        inputs.boundary_case_matrix(runs)


def test_offline_bundle_carries_newcm_font_attribution_and_terms(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    inputs = importlib.import_module("manuscript_inputs")
    renderer = importlib.import_module("render_manuscript")
    manuscript = inputs.load_manuscript()
    template = tmp_path / "template"
    for name in (
        "infrastructure/rendering/assets/fonts/liberation/OFL.txt",
        "node_modules/mathjax/LICENSE",
    ):
        license_path = template / name
        license_path.parent.mkdir(parents=True, exist_ok=True)
        license_path.write_text(name, encoding="utf-8")

    licenses = tmp_path / "bundle-licenses"
    renderer.copy_bundle_licenses(licenses, template)
    for name, source in inputs.MANUSCRIPT_LICENSES.items():
        assert (licenses / name).read_bytes() == source.read_bytes()
        assert manuscript.inputs[str(source.relative_to(inputs.ROOT))] == inputs.digest(
            source.read_bytes()
        )

    notice = (licenses / "mathjax-newcm-notice.txt").read_text(encoding="utf-8")
    assert "Antonis Tsolomitis" in notice and "MathJax, Inc." in notice
    assert "GUST Font License" in (licenses / "gust-font-license.txt").read_text(encoding="utf-8")
    assert "LPPL Version 1.3c" in (licenses / "lppl-1.3c.txt").read_text(encoding="utf-8")
    assert (licenses / "liberation-ofl.txt").is_file()
    assert (licenses / "mathjax-apache-2.0.txt").is_file()


def test_offline_mathjax_loads_dynamic_fonts_from_the_document(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    renderer = importlib.import_module("render_manuscript")
    prefix = 'dynamicPrefix: "assets/mathjax-4.0.0/newcm/chtml/dynamic"'
    resolved = renderer.resolve_dynamic_fonts(f"{{{prefix}}}")
    assert resolved == (
        '{dynamicPrefix: new URL("assets/mathjax-4.0.0/newcm/chtml/dynamic", document.baseURI).href}'
    )
    for invalid in ("", prefix + prefix, prefix.replace("assets/", "https://example.org/")):
        with pytest.raises(ValueError, match="dynamic"):
            renderer.resolve_dynamic_fonts(invalid)


def test_template_downloads_round_trip_the_authored_links(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    renderer = importlib.import_module("render_manuscript")
    manuscript = renderer.load_manuscript()
    sources = manuscript.contents.copy()
    web = tmp_path / "web"
    staged = renderer.stage_web_downloads(web, manuscript)
    assert manuscript.contents == sources
    for asset, section in renderer.HTML_DOWNLOADS.items():
        chapter = next(name for name, text in sources.items() if f"{{#{section}}}" in text)
        href = f'href="../{asset}"'
        local = f'href="{asset}"'
        assert href in sources[chapter]
        assert staged[chapter] == sources[chapter].replace(href, local)
        assert (web / asset).read_bytes() == manuscript.json_assets[asset]
        assert (
            renderer.relocate_download_links(
                f'<a title="See {asset}" href="../{asset}?download=1#records">Save</a>',
                {f"../{asset}": asset},
            )
            == f'<a title="See {asset}" href="{asset}?download=1#records">Save</a>'
        )
        broken = {**sources, chapter: sources[chapter].replace(href, local)}
        with pytest.raises(ValueError, match=asset):
            renderer.stage_web_downloads(
                tmp_path / "bad" / asset, replace(manuscript, contents=broken)
            )

    page = (
        '<title>Active Inference Skills</title><img src="../figures/example.png">'
        '<a href="runs.json">Ledger</a><a href="skill-inventory.json">Inventory</a>'
        '<a title="runs.json" href="runs.json?download=1#records">Save</a>'
        '<a href="https://doi.org/10.5281/zenodo.1">Archive</a>'
    )
    final = renderer.restore_bundle_downloads(web, page)
    assert final == page.replace('href="runs.json', 'href="../runs.json').replace(
        'href="skill-inventory.json', 'href="../skill-inventory.json'
    )
    for asset in renderer.HTML_DOWNLOADS:
        assert not (web / asset).exists()
        assert (tmp_path / asset).read_bytes() == manuscript.json_assets[asset]
        incomplete = tmp_path / "incomplete" / asset / "web"
        renderer.stage_web_downloads(incomplete, manuscript)
        (incomplete / asset).unlink()
        with pytest.raises(FileNotFoundError, match=asset):
            renderer.restore_bundle_downloads(incomplete, page)


def test_staged_figures_and_downloads_require_their_files_and_links(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    renderer = importlib.import_module("render_manuscript")
    manuscript = renderer.load_manuscript()
    names = [
        name
        for source in manuscript.contents.values()
        for name in re.findall(r"\{#fig:([\w-]+)", source)
    ]
    assert names and set(renderer.PLATES.values()) < set(names)
    bundle = tmp_path.resolve() / "bundle"
    web = bundle / "web"
    web.mkdir(parents=True)
    (bundle / "figures").mkdir()
    markup = []
    pairs = {}
    for name in names:
        url = f"../figures/{name}.png"
        (web / url).write_bytes(name.encode())
        pairs[name] = f'<a href="{url}"><img src="{url}" alt="{name}"></a>'
        markup.append(f'<figure id="fig:{name}">{pairs[name]}</figure>')
    for asset, section in (("runs.json", "evidence"), ("skill-inventory.json", "inventory")):
        (bundle / asset).write_bytes(manuscript.json_assets[asset])
        markup.append(f'<section id="sec:{section}"><a href="../{asset}">Download</a></section>')
    markup.extend(
        [
            '<a href="../runs.json?download=1">Save</a>',
            '<a href="https://example.org/">Reference</a>',
            '<a href="mailto:author@example.org">Email</a>',
            '<a href="#section">Section</a>',
        ]
    )
    html = "\n".join(markup)
    index = web / "index.html"

    def check(page=html):
        index.write_text(page, encoding="utf-8")
        renderer.verify_staged_links(bundle, manuscript, set(names))

    with pytest.raises(FileNotFoundError, match="index.html"):
        renderer.verify_staged_links(bundle, manuscript, set(names))
    check()
    for name in names:
        url = f"../figures/{name}.png"
        image = web / url
        held = image.rename(tmp_path / image.name)
        with pytest.raises(ValueError, match=re.escape(f"missing asset: {url}")):
            check()
        held.rename(image)
        check()
        with pytest.raises(ValueError, match=re.escape(url)):
            check(html.replace(f'src="{url}"', ""))
        with pytest.raises(ValueError, match=re.escape(url)):
            check(html.replace(f'href="{url}"', ""))

    def swap(first, second):
        return html.replace(first, "SWAP").replace(second, first).replace("SWAP", second)

    # Swapping two links or complete pairs leaves the URL sets unchanged.
    first, second = (f'href="../figures/{name}.png"' for name in names[:2])
    with pytest.raises(ValueError, match="full-size"):
        check(swap(first, second))
    with pytest.raises(ValueError, match="authored figure"):
        check(swap(pairs["repository-coverage"], pairs["language-trace"]))
    with pytest.raises(ValueError, match="sec:evidence"):
        check(swap("../runs.json", "../skill-inventory.json"))
    with pytest.raises(ValueError, match="sec:evidence"):
        check(html.replace('href="../runs.json"', "") + '<a href="../runs.json">Moved</a>')
    check()
    with pytest.raises(ValueError, match="authored"):
        renderer.verify_staged_links(bundle, manuscript, set(names[1:]))
    with pytest.raises(ValueError, match="no authored"):
        renderer.verify_staged_links(bundle, replace(manuscript, contents={}), set())
    for invalid in (
        '<a href="../runs.json/">Directory</a>',
        '<a href="../runs.json/d/..">Parent directory</a>',
        '<a href="file:///private/ledger.json">Local file</a>',
        '<base href="https://example.invalid/">',
        '<base href="https://example.invalid/" href="">',
    ):
        with pytest.raises(ValueError, match="HTML"):
            check(invalid + html)
    for asset in ("runs.json", "skill-inventory.json"):
        link = f'<a href="../{asset}">Download</a>'
        check(html.replace(link, link.replace("Download", "<em>Download</em>")))
        section = renderer.HTML_DOWNLOADS[asset]
        for tag in ("section", "h1"):
            with pytest.raises(ValueError, match="duplicate id"):
                check(
                    html.replace(f'<section id="{section}">', f'<{tag} id="wrong" id="{section}">')
                )
        for invalid in (
            link + link,
            link + f'<a href="https://example.org/{asset}">Wrong source</a>',
            link.replace("<a ", '<a href="https://example.org/" '),
            link.replace("<a ", "<a hidden "),
            link.replace("Download", "") + "Download",
            link.replace("Download", "") + '<a href="https://example.org/">Download</a>',
            link.replace("Download", " &nbsp; "),
            link.replace("Download", "<span hidden>Download</span>"),
            link.replace("Download", "<script>Download</script>"),
            link.replace("Download", '<a href="#">Nested</a>'),
            link.removesuffix("</a>"),
            f"<div inert>{link}</div>",
            f"<template>{link}</template>",
            f"<!-- {link} -->",
        ):
            with pytest.raises(ValueError, match="HTML"):
                check(html.replace(link, invalid))
        (web / "copies").mkdir(exist_ok=True)
        for copy in (web / asset, web / "copies" / asset):
            copy.write_bytes(manuscript.json_assets[asset])
            with pytest.raises(ValueError, match="active local download"):
                check(html + f'<a href="{copy.relative_to(web)}">Wrong directory</a>')
            with pytest.raises(ValueError, match=asset):
                check()
            copy.unlink()
            check()
        with pytest.raises(ValueError, match=asset):
            check(html.replace(f'href="../{asset}"', ""))
        (bundle / asset).unlink()
        with pytest.raises(ValueError, match=asset):
            check()
        (bundle / asset).write_bytes(b"wrong edition")
        with pytest.raises(ValueError, match=asset):
            check()
        (bundle / asset).write_bytes(manuscript.json_assets[asset])
    check()


def test_pdf_requires_all_plate_and_body_tags_below_one_document(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    renderer = importlib.import_module("render_manuscript")
    plate = {"/S": "/text-minipage"}
    body = {"/S": "/text-block"}
    document = {"/S": "/Document", "/K": [plate, body]}
    for children in (document, [document]):
        assert renderer.pdf_document_element({"/K": children}) is document
    with pytest.raises(ValueError, match="one Document"):
        renderer.pdf_document_element({})
    for children in ([], [document, plate, body], [plate], body, None):
        with pytest.raises(ValueError, match="one Document"):
            renderer.pdf_document_element({"/K": children})
