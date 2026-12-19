"""Test exact repository selection and route evidence through project exports."""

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
