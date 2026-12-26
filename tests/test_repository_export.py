"""Test exact repository selection and route evidence through project exports."""

import hashlib
import json
import os
import subprocess

import pytest

from aii_skills import cli
from aii_skills.catalog import Catalog


def test_repository_export_installs_declared_workflows_and_scopes_evidence(capsys, tmp_path):
    args = [
        "export",
        "--target",
        "codex",
        "--out",
        str(tmp_path),
        "--repository",
        "activeinferenceinstitute/active_cardference",
    ]
    destination = tmp_path / ".agents/skills"
    assert cli.main([*args, "--status"]) == 0
    empty_status = json.loads(capsys.readouterr().out)
    assert empty_status["evidence_history"] == {}
    assert all(
        not route["run_ids"] and route["qualification"] == "reference"
        for route in empty_status["repository_selection"]["routes"]
    )
    assert not destination.exists()

    assert cli.main([*args, "--dry-run", "--json"]) == 0
    planned = json.loads(capsys.readouterr().out)
    assert not destination.exists()
    assert (
        planned["repository_selection"]["repository"]
        == "ActiveInferenceInstitute/Active_Cardference"
    )
    assert planned["repository_selection"]["direct_skills"] == [
        "aii-audit-game-decisions",
        "aii-reproduce-artifact",
    ]
    assert planned["repository_selection"]["prerequisite_skills"] == [
        "aii-discrete-perception",
        "aii-trace-research-claim",
    ]
    assert {
        route["route_id"]: route["run_ids"] for route in planned["repository_selection"]["routes"]
    } == {"cardference-kuhn-replay": ["card-replay"], "repo-1483750852": []}

    unrelated = destination / "project-local/SKILL.md"
    unrelated.parent.mkdir(parents=True)
    unrelated.write_text("Existing project skill\n", encoding="utf-8")
    assert cli.main([*args, "--json"]) == 0
    installed = json.loads(capsys.readouterr().out)
    assert installed["repository_selection"] == planned["repository_selection"]
    expected_ids = {
        "aii-audit-game-decisions",
        "aii-reproduce-artifact",
        "aii-discrete-perception",
        "aii-trace-research-claim",
    }
    assert {row["skill_id"] for row in installed["entries"]} == expected_ids
    assert {file.parent.name for file in destination.glob("aii-*/SKILL.md")} == expected_ids
    assert unrelated.read_text(encoding="utf-8") == "Existing project skill\n"

    assert cli.main([*args, "--status"]) == 0
    status = json.loads(capsys.readouterr().out)
    assert status["repository_selection"] == planned["repository_selection"]
    assert {row["status"] for row in status["entries"]} == {"unchanged"}


def test_discovered_cardference_task_exports_its_reference_to_codex(capsys, tmp_path):
    route_id = "cardference-kuhn-replay"
    skill_id = "aii-audit-game-decisions"
    run_id = "card-replay"
    reference = "references/cardference.md"
    query = ["route", "seeded card replay", "--kind", "repositories", "--runtime", "local"]

    def routes_within(minutes):
        assert cli.main([*query, "--minutes", str(minutes), "--json"]) == 0
        return {row["match"]["route_id"]: row for row in json.loads(capsys.readouterr().out)}

    assert route_id not in routes_within(24)
    result = routes_within(25)[route_id]
    assert result["type"] == "repository"
    discovered = result["match"]
    repository = discovered["repository"]
    assert repository == "ActiveInferenceInstitute/Active_Cardference"

    export = ["export", "--target", "codex", "--out", str(tmp_path)]
    assert cli.main([*export, "--repository", repository.lower(), "--json"]) == 0
    selection = json.loads(capsys.readouterr().out)["repository_selection"]
    assert selection["repository"] == repository
    exported = {row["route_id"]: row for row in selection["routes"]}[route_id]
    assert exported["revision"] == discovered["revision"]
    assert skill_id in exported["skills"]

    destination = tmp_path / ".agents/skills"
    receipt = json.loads((destination / ".aii-skills-install.json").read_bytes())
    source = Catalog().skill_references(skill_id)[reference]
    assert (destination / skill_id / reference).read_bytes() == source
    digest = hashlib.sha256(source).hexdigest()
    assert receipt["skills"][skill_id][reference] == digest

    # This is the retained replay associated with the installed reference, not a new run.
    replay = next(run for run in discovered["runs"] if run["id"] == run_id)
    assert replay["skill_id"] == skill_id
    assert replay["revision"] == discovered["revision"]
    assert run_id in exported["run_ids"]
    assert exported["qualification"] == "pass"
    binding = receipt["evidence"][run_id]
    assert binding["run"] == replay
    assert binding["files"][reference] == digest


def test_documentary_repository_export_records_an_empty_managed_history(capsys, tmp_path):
    subprocess.run(
        ["git", "init", "--quiet", "--template=", str(tmp_path)],
        check=True,
        env={
            **{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
        },
    )
    args = [
        "export",
        "--target",
        "portable",
        "--out",
        str(tmp_path),
        "--repository",
        "ActiveInferenceInstitute/aii-publish",
    ]
    assert cli.main([*args, "--json"]) == 0
    installed = json.loads(capsys.readouterr().out)
    manifest = json.loads((tmp_path / "skills" / ".aii-skills-install.json").read_bytes())
    assert manifest["evidence"] == {}
    assert cli.main([*args, "--status"]) == 0
    status = json.loads(capsys.readouterr().out)
    routes = status["repository_selection"]["routes"]
    assert routes and routes == installed["repository_selection"]["routes"]
    assert all(route["qualification"] == "reference" and not route["run_ids"] for route in routes)
    assert status["evidence_history"] == {}


@pytest.mark.parametrize(
    ("extra", "error"),
    [
        (["Active_Cardference"], "requires a full OWNER/REPO"),
        (["ActiveInferenceInstitute/unknown-catalogue-repo"], "No skill or repository named"),
        (["ActiveInferenceInstitute/Bots"], "require an active entry"),
        (["ActiveInferenceInstitute/aii-active-inference-skills"], "require an active entry"),
        (["ActiveInferenceInstitute/Active_Cardference", "--pack", "core"], "cannot be combined"),
        (
            ["ActiveInferenceInstitute/Active_Cardference", "--skill", "aii-validate-gnn"],
            "cannot be combined",
        ),
    ],
)
def test_bad_repository_selection_creates_no_export(capsys, tmp_path, extra, error):
    args = ["export", "--target", "portable", "--out", str(tmp_path), "--repository", *extra]
    assert cli.main(args) == 1
    output = capsys.readouterr()
    assert output.out == ""
    assert error in output.err
    assert list(tmp_path.iterdir()) == []


def test_repository_without_a_matching_route_never_falls_back_to_core(
    monkeypatch, capsys, tmp_path
):
    catalog = Catalog()
    name = "ActiveInferenceInstitute/Active_Cardference"
    catalog.task_profiles = [
        profile for profile in catalog.task_profiles if profile["repository"] != name
    ]
    monkeypatch.setattr(cli, "Catalog", lambda: catalog)

    assert (
        cli.main(["export", "--target", "portable", "--out", str(tmp_path), "--repository", name])
        == 1
    )
    assert "no matching task routes" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []
