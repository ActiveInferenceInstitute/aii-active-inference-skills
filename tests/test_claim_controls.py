"""Exercise arithmetic and attribution independently of free-text interpretation."""

import importlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evidence" / "controls"


@pytest.fixture
def controls(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return importlib.import_module("replay_claim_controls")


def cases():
    return json.loads((DATA / "claim-inputs.json").read_bytes())


def test_counts_are_weighted_by_trials(controls):
    assert controls.rates([[9, 10], [8, 10], [10, 10]]) == {"per_trial": "9/10", "per_maze": "9/10"}
    unequal = [[8, 10], [1, 2]]
    assert controls.rates(unequal) == {"per_trial": "3/4", "per_maze": "13/20"}
    assert controls.rates(unequal) == controls.rates(unequal[::-1])
    assert controls.rates(None) is None


@pytest.mark.parametrize(
    "rows", [[], [[2, 1]], [[0, 0]], [[True, 2]], [[-1, 2]], [[1.5, 3]], [[1, 2, 3]]]
)
def test_invalid_counts(controls, rows):
    with pytest.raises(ValueError):
        controls.rates(rows)


def test_reprints_and_distinct_runs_do_not_prove_replication(controls):
    notes = cases()["notes"]
    answer = controls.origins(notes)
    assert answer == controls.origins(notes[::-1])
    assert answer["streams"] == {"R17": ["lab", "review", "run"], "R18": ["other"]}
    assert answer["unattributed"] == ["copy"]
    assert answer["scope_changes"] == ["other"]
    assert answer["conflicts"] == []
    notes[2]["posterior"] = "0.81"
    assert controls.origins(notes)["conflicts"] == ["review"]
    notes[2]["posterior"] = "4/5"
    assert controls.origins(notes)["conflicts"] == []


@pytest.mark.parametrize("source", ["absent", "review"])
def test_dangling_or_cyclic_copy(controls, source):
    notes = cases()["notes"]
    notes[1]["cites"] = source
    with pytest.raises(ValueError):
        controls.origins(notes)


def test_repeated_labels_are_ambiguous(controls):
    notes = cases()["notes"]
    with pytest.raises(ValueError):
        controls.origins(notes + [notes[0]])
    notes[3]["run"] = "R17"
    with pytest.raises(ValueError):
        controls.origins(notes)


def test_setup_and_accuracy_are_independent(controls):
    data = cases()["release"]
    full = controls.performance(data)
    assert full["difference"] == "1/50" and full["setup_documented"] is True
    assert full["meets_threshold"] is None
    data["threshold"] = "0.79"
    assert controls.performance(data)["meets_threshold"] is False
    data["threshold"] = "0.78"
    assert controls.performance(data)["meets_threshold"] is True
    data["seed"] = None
    assert controls.performance(data)["setup_documented"] is False
    data["held_out"] = None
    absent = controls.performance(data)
    assert absent["difference"] is None and absent["meets_threshold"] is None


@pytest.mark.parametrize("value", ["1.3", "-1/2", True, 0.8, "1/0"])
def test_no_silent_numeric_conversion(controls, value):
    data = cases()["release"]
    data["held_out"]["accuracy"] = value
    with pytest.raises((TypeError, ValueError)):
        controls.performance(data)


def test_replay_matches_separate_key_and_retained_result(controls):
    actual = controls.replay(cases())
    assert actual == json.loads((DATA / "claim-expected.json").read_bytes())
    assert actual == json.loads((DATA / "claim-observed.json").read_bytes())
    controls.verify()


def test_digest_failure_blocks_inference(controls, tmp_path, monkeypatch):
    monkeypatch.setattr(controls, "ROOT", tmp_path)
    monkeypatch.setattr(controls, "DATA", DATA)
    with pytest.raises(ValueError, match="digest"):
        controls.verify()


def test_distinguish_an_unresolved_chain_and_a_changed_fixture(controls):
    notes = cases()["notes"]
    notes[2]["cites"] = "copy"
    notes[1]["fixture"] = "F9"
    result = controls.origins(notes)
    assert result["scope_changes"] == ["lab", "other"]
    assert result["unattributed"] == ["copy", "review"]
    assert result["streams"]["R17"] == ["lab", "run"]


def test_manifest_must_cover_all_inputs(controls, tmp_path, monkeypatch):
    monkeypatch.setattr(controls, "DATA", tmp_path)
    (tmp_path / "claim-run.json").write_text('{"sha256":{}}')
    with pytest.raises(ValueError, match="incomplete digest"):
        controls.verify()


@pytest.mark.parametrize("key", ["id", "run", "fixture", "cites"])
def test_ambiguous_identifier(controls, key):
    notes = cases()["notes"]
    note = next(note for note in notes if key in note)
    note[key] += " "
    with pytest.raises(ValueError):
        controls.origins(notes)


@pytest.mark.parametrize(
    "record",
    ['{"sha256":{},"sha256":{"x":"a"}}', '{"release":{"threshold":"0.9","threshold":null}}'],
)
def test_duplicate_facts_never_override_answers(controls, record, tmp_path):
    path = tmp_path / "facts.json"
    path.write_text(record)
    with pytest.raises(ValueError, match="duplicate"):
        controls.load(path)
