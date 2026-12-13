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
