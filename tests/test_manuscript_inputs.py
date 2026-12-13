"""Check portable visual inputs without launching a renderer or rerunning exercises."""

from __future__ import annotations

import importlib
import json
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

    language = rows["aii-inspect-language-trace"]
    connected = next(
        profile for profile in language["profiles"] if profile["id"] == "ailm-connected-trace"
    )
    assert connected["qualification"] == "reference"
    assert not connected["evidence"]
    assert language["checks"] == [{"id": "ailm-public-quickstart", "status": "pass"}]
    assert "scripts/manuscript_skill_inventory.py" in manuscript.inputs
