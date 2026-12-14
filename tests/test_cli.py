"""Exercise the installed CLI surface using the packaged catalog."""

import json
import shutil

import pytest

from aii_skills import cli
from aii_skills.catalog import Catalog


def _json_command(capsys, *args):
    assert cli.main([*args, "--json"]) == 0
    result = capsys.readouterr()
    assert result.err == ""
    return json.loads(result.out)


def test_catalog_order_and_pack_selection(capsys):
    skills = _json_command(capsys, "list")
    identifiers = [skill["id"] for skill in skills]
    assert identifiers == sorted(set(identifiers))
    core = _json_command(capsys, "list", "--pack", "core")
    evidence = _json_command(capsys, "list", "--pack", "cogsec-evidence")
    assert {skill["pack"] for skill in core} == {"core"}
    assert {skill["pack"] for skill in evidence} == {"cogsec-evidence"}
    assert {skill["id"] for skill in evidence} == {
        "aii-cogsec-citation-integrity",
        "aii-cogsec-claim-provenance",
        "aii-cogsec-source-credibility",
        "aii-verify-version-doi",
    }
    assert {row["pack"] for row in skills} >= {
        "applications",
        "cogsec-evidence",
        "core",
        "research-audit",
    }
    assert len(core) == len(Catalog().packs["core"])

    active = _json_command(capsys, "list", "--kind", "repositories")
    historical = _json_command(capsys, "list", "--kind", "repositories", "--include-archived")
    assert {row["status"] for row in active} == {"active", "self"}
    assert {row["status"] for row in historical} == {"active", "archived", "self"}
    assert [row["name"] for row in historical] == sorted(
        {row["name"] for row in historical}, key=str.casefold
    )


def test_deterministic_routing_and_empty_matches(capsys):
    prompt = "How does sensory precision change a Gaussian posterior mean?"
    first = _json_command(capsys, "route", prompt, "--category", "learn")
    second = _json_command(capsys, "route", prompt, "--category", "learn")
    assert first == second
    assert first[0]["type"] == "skill"
    assert first[0]["match"]["id"] == "aii-gaussian-perception"
    assert first[0]["match"]["category"] == "learn"
    assert _json_command(capsys, "route", "qzxphantomtopicqzx") == []

    project = _json_command(capsys, "show", "geO_infer")
    assert project["name"] == "ActiveInferenceInstitute/GEO_INFER"
    assert project["revision"] in project["url"]
    assert project["prerequisites"]


def test_filtered_skill_reports_only_evidence_bound_to_eligible_routes(capsys):
    slug = "aii-inspect-language-trace"
    base = ["route", slug, "--kind", "skills"]
    connected = _json_command(capsys, *base, "--runtime", "connected")[0]["match"]
    assert connected["id"] == slug
    assert connected["runs"] == []
    assert [(row["route_id"], row["qualification"]) for row in connected["routes"]] == [
        ("ailm-connected-trace", "reference")
    ]
    assert cli.main([*base, "--runtime", "connected"]) == 0
    reported = capsys.readouterr().out
    assert "Evidence: reference" in reported
    assert "ailm-public-quickstart" not in reported
    advanced = _json_command(capsys, *base, "--audience", "advanced")[0]["match"]
    assert advanced["runs"] == []
    assert advanced["routes"] == connected["routes"]

    local = _json_command(capsys, *base, "--runtime", "local")[0]["match"]
    assert [run["id"] for run in local["runs"]] == ["ailm-public-quickstart"]
    assert local["routes"][0]["qualification"] == "pass"
    within_budget = _json_command(capsys, *base, "--minutes", "30")[0]["match"]
    assert within_budget["runs"] == local["runs"]
    assert within_budget["routes"] == local["routes"]
    assert _json_command(capsys, *base, "--runtime", "no-install") == []
    history = _json_command(capsys, "show", slug)
    assert history["runs"] == local["runs"]


def test_show_portable_reference_in_text_and_json(capsys):
    slug = "aii-compare-inference"
    args = ["show", slug, "--reference", "transition-axes"]
    result = _json_command(capsys, *args)
    hashes = Catalog().by_id[slug]["reference_sha256"]
    assert result["sha256"] == hashes["references/transition-axes.md"]
    assert result["skill_id"] == slug
    assert result["reference"] == "transition-axes"
    assert cli.main(args) == 0
    assert capsys.readouterr().out == result["markdown"]


@pytest.mark.parametrize("name", ["../../LICENSE", "transition-axes.md", "missing-reference"])
def test_show_rejects_invalid_or_unknown_reference(capsys, name):
    assert cli.main(["show", "aii-compare-inference", "--reference", name]) == 1
    result = capsys.readouterr()
    assert result.out == ""
    assert "reference" in result.err


@pytest.mark.parametrize(
    ("target", "discovery"), [("portable", ""), ("codex", ".agents"), ("claude", ".claude")]
)
def test_target_exports_include_prerequisites_and_respect_dry_runs(
    capsys, tmp_path, target, discovery
):
    args = [
        "export",
        "--target",
        target,
        "--out",
        str(tmp_path),
        "--skill",
        "aii-compare-inference",
    ]
    planned = _json_command(capsys, *args, "--dry-run")
    assert planned["new"] >= 2
    assert not (tmp_path / discovery / "skills").exists()

    staged = _json_command(capsys, *args)
    assert staged["new"] == planned["new"]
    assert staged["paths"] == planned["paths"]
    directory = tmp_path / discovery / "skills"
    catalog = Catalog()
    for slug in ("aii-compare-inference", "aii-validate-gnn"):
        skill_dir = directory / slug
        portable_skill = skill_dir / "SKILL.md"
        assert portable_skill.read_text(encoding="utf-8").startswith(f"---\nname: {slug}\n")
        assert (skill_dir / "LICENSE").is_file()
        files = catalog.skill_references(slug)
        assert files
        assert {
            f"references/{path.name}": path.read_bytes()
            for path in (skill_dir / "references").iterdir()
        } == files
        assert not (skill_dir / "AGENTS.md").exists()
        assert not (skill_dir / "README.md").exists()
    assert _json_command(capsys, *args)["new"] == 0


def test_collision_preserves_edits_and_prevents_partial_export(capsys, tmp_path):
    root = tmp_path / ".agents/skills"
    user_skill = root / "aii-validate-gnn"
    user_skill.mkdir(parents=True)
    user_file = user_skill / "SKILL.md"
    user_file.write_text("user-authored entry\n", encoding="utf-8")
    result = cli.main(
        ["export", "--target", "codex", "--out", str(tmp_path), "--skill", "aii-compare-inference"]
    )
    assert result == 1
    assert "collision" in capsys.readouterr().err.lower()
    assert user_file.read_text(encoding="utf-8") == "user-authored entry\n"
    assert not (root / "aii-compare-inference").exists()


def test_optional_export_preserves_license_and_attribution(capsys, tmp_path):
    staged = _json_command(
        capsys, "export", "--target", "claude", "--out", str(tmp_path), "--pack", "cogsec-evidence"
    )
    assert staged["new"] == 4
    root = tmp_path / ".claude/skills"
    upstream_license = (Catalog().data_dir / "upstream/cogsec-evidence/LICENSE").read_bytes()
    directories = {path.name for path in root.iterdir() if path.is_dir()}
    assert directories == {
        "aii-cogsec-citation-integrity",
        "aii-cogsec-claim-provenance",
        "aii-cogsec-source-credibility",
        "aii-verify-version-doi",
    }
    for name in sorted(directories - {"aii-verify-version-doi"}):
        directory = root / name
        assert (directory / "UPSTREAM-LICENSE").read_bytes() == upstream_license
        assert "CogSecSkills contributors" in (directory / "SKILL.md").read_text(encoding="utf-8")
    original = root / "aii-verify-version-doi"
    assert (original / "LICENSE").read_bytes() == (Catalog().data_dir / "LICENSE").read_bytes()
    assert not (original / "UPSTREAM-LICENSE").exists()


def test_core_adaptation_exports_its_mit_license(capsys, tmp_path):
    result = _json_command(
        capsys,
        "export",
        "--target",
        "codex",
        "--out",
        str(tmp_path),
        "--skill",
        "aii-reproduce-artifact",
    )
    assert result["new"] == 2
    skill = tmp_path / ".agents/skills/aii-reproduce-artifact"
    license_text = (skill / "UPSTREAM-LICENSE").read_text(encoding="utf-8")
    assert license_text.startswith("MIT License")
    assert "Daniel Ari Friedman" in license_text
    assert "Active Inference Power publication workflow" in (skill / "SKILL.md").read_text(
        encoding="utf-8"
    )


def test_catalog_refuses_tampered_reference(tmp_path, capsys, monkeypatch):
    data = tmp_path / "data"
    shutil.copytree(Catalog().data_dir, data)
    catalog = Catalog(data)
    assert all(catalog.skill_references(skill["id"]) for skill in catalog.skills)
    slug = "aii-compare-inference"
    wrong_reference = catalog.skill_path(slug).parent / "references/transition-axes.md"
    wrong_reference.write_text("changed input", encoding="utf-8")
    with pytest.raises(ValueError, match="transition-axes.md differs from catalog"):
        catalog.verify()
    monkeypatch.setattr(cli, "Catalog", lambda: catalog)
    assert cli.main(["show", slug, "--reference", "transition-axes"]) == 1
    result = capsys.readouterr()
    assert result.out == ""
    assert "transition-axes.md differs from catalog" in result.err


def test_release_gate_requires_passing_runs_for_each_launch_skill(capsys, monkeypatch):
    catalog = Catalog()
    monkeypatch.setattr(cli, "Catalog", lambda: catalog)
    result = _json_command(capsys, "verify", "--release")
    assert result["runs"]["pass"] >= len(cli.RELEASE_RUNS)
    prior_unavailable = result["runs"].get("unavailable", 0)

    target = next(run for run in catalog.runs if run["id"] == "rxinfer-coin-flip")
    target["status"] = "unavailable"
    assert cli.main(["verify", "--release"]) == 1
    assert "Release requires passing evidence for rxinfer-coin-flip" in capsys.readouterr().err
    assert _json_command(capsys, "verify")["runs"]["unavailable"] == prior_unavailable + 1
