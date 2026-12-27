"""Discriminate normalized but wrong answers from a reproduced result."""

import importlib
from fractions import Fraction as F
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def controls(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return importlib.import_module("replay_controls")


def test_transfer_tracks_conditional_and_joint_probabilities(controls):
    assert controls.transfer() == {
        "first_evidence": "7/20",
        "first_left": "3/7",
        "second_given_first": "15/28",
        "both": "3/16",
        "final_left": "1/5",
    }


@pytest.mark.parametrize(
    "prior,likelihood",
    [
        ((1, 1), (1, 0)),
        ((-1, 2), (1, 1)),
        ((1, 0), (0, 1)),
        ((1, 0), (1,)),
        ((1, 0), (1, -1)),
        ((1, 0), (1, 2)),
    ],
)
def test_malformed_or_impossible_observation(controls, prior, likelihood):
    with pytest.raises(ValueError):
        controls.condition(prior, likelihood)


def test_location_agreement_can_hide_evidence_disagreement(controls):
    prior = (F(3, 4), F(1, 4))
    za, a = controls.condition(prior, (F(9, 16), F(3, 32)))
    zb, b = controls.condition(prior, (F(3, 16), F(1, 32)))
    assert a == b == (F(18, 19), F(1, 19))
    assert za == 3 * zb == F(57, 128)
    # Holding labels fixed and swapping two likelihoods still gives a law.
    _, wrong = controls.condition(prior, (F(1, 32), F(3, 16)))
    assert sum(wrong) == 1 and wrong != b


def test_two_informative_game_terms_change_minimizer(controls):
    assert controls.game()["synthetic"] == {
        "neither": "9/4",
        "parameter": "15/8",
        "state": "2",
        "both": "13/8",
    }
    assert controls.game()["choice_vs_7_over_4"] == ["B", "B", "B", "A"]
    with pytest.raises(ValueError, match="score"):
        controls.check_score(1.75, 2, 0.25, parameter_gain=0.375, state_gain=0.25)


def record(i="a", source="s"):
    return {
        "nanopub_id": i,
        "assertion": {"assertion_id": i + "-claim", "paper_id": source},
        "provenance": {"paper_id": source},
    }


def test_multiple_assertions_can_share_one_source(controls):
    assert controls.census([record(), record("b")]) == {"records": 2, "assertions": 2, "papers": 1}


@pytest.mark.parametrize("change", ["paper", "missing", "assertion", "id", "blank"])
def test_reject_misattribution_and_duplicate_keys(controls, change):
    row = record("b")
    if change == "paper":
        row["provenance"]["paper_id"] = "other"
    elif change == "missing":
        del row["provenance"]["paper_id"]
    elif change == "assertion":
        row["assertion"]["assertion_id"] = "a-claim"
    elif change == "id":
        row["nanopub_id"] = "a"
    else:
        row["assertion"]["paper_id"] = row["provenance"]["paper_id"] = " "
    with pytest.raises(ValueError):
        controls.census([record(), row])


def test_changed_input_rejected_before_parsing(controls):
    with pytest.raises(ValueError, match="digest"):
        controls.verify_bytes(b"{}", "0" * 64)


def test_observation_law_is_checked_as_well_as_location(controls):
    result = {"posterior": ["18/19", "1/19"], "evidence": "57/128"}
    with pytest.raises(ValueError, match="evidence"):
        controls.compare(result, dict(result, evidence="19/128"))


def test_observed_results_and_run_record_are_bound_to_local_inputs(controls):
    import json
    from hashlib import sha256

    load = importlib.import_module("replay_claim_controls").load
    record = load(ROOT / "evidence/controls/run-2026-12-27.json")
    expected_key = "evidence/controls/expected.json"
    observed_key = "evidence/controls/observed.json"
    assert record["expected"] == expected_key == controls.REPORT.relative_to(ROOT).as_posix()
    assert record["observed"] == observed_key
    assert set(record["local_sha256"]) == {
        "evidence/application-v02/chess-decision.json",
        expected_key,
        observed_key,
        "scripts/replay_controls.py",
        "uv.lock",
    }
    for path, digest in record["local_sha256"].items():
        assert sha256((ROOT / path).read_bytes()).hexdigest() == digest
    assert record["upstream"] == [
        {"repo": name, "revision": commit, "path": path, "sha256": digest}
        for name, commit, path, digest in (controls.MODEL, controls.SCORER, controls.PAPERS)
    ]
    observed = json.loads((ROOT / observed_key).read_bytes())
    controls.compare(observed, json.loads(controls.REPORT.read_bytes()))
    controls.compare(controls.game(), observed["game"])
    controls.compare(controls.transfer(), observed["learning"])


def test_exact_cue_calculation_uses_columns_and_checks_mass(controls):
    # Synthetic columns preserve only the first marine triple in the two study cases.
    matrix = [[F(0) for _ in range(26)] for _ in range(12)]
    for j in range(26):
        matrix[3][j] = F(1)
    for j, total, faint in [
        (0, F(3, 4), F(9, 16)),
        (1, F(1, 8), F(3, 32)),
        (17, F(1, 8), F(1, 64)),
    ]:
        matrix[0][j] = total - faint
        matrix[1][j] = faint
        matrix[3][j] = 1 - total
    model = {
        "matrices": {"A": matrix, "D": [F(3, 4), F(1, 4)] + [0] * 24},
        "space": {"state_ids": list(range(26))},
    }
    result = controls.sensors(model)
    assert result["original"]["weak"]["evidence"] == "19/128"
    assert result["alternate"]["weak"]["posterior"] == ["1/5", "4/5"]
    assert result["alternate"]["reference"]["posterior"] == ["3/5", "2/5"]
    matrix[0][17] += F(1, 1000)
    with pytest.raises(ValueError, match="normalization"):
        controls.sensors(model)
