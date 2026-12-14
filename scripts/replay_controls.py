"""Reproduce the four controls from fixed, local Git objects. Never import upstream code."""

import argparse
import json
import math
import subprocess
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "evidence/controls/expected.json"
MODEL = (
    "Generalized_Notation_Notation",
    "e84e9d83830a208d5ce20198702f80db3361c5c1",
    "tests/export/cascadia/smith_river_homing.geo-infer.json",
    "8217ca5703bf7198748d490e1e18e5f9db12a9626d500d82913172d1b5885a13",
)
PAPERS = (
    "act_inf_metaanalysis",
    "65088ea45924297694ff65d5e838540fdd381d27",
    "output/data/nanopublications.jsonl",
    "406d3aacac011516129bca132f07e5cfd3501c887fb8f832f02ed30b5f75f2c4",
)
SCORER = (
    "Active_Chessference",
    "3c19fe9d064980dacaff1fcbcc83cdec0c03f479",
    "src/gnn_chess/aif/efe.py",
    "42b3610ed3498249cb3c1b0c532113f71b857d0569c554de1be339f445bcfa49",
)
CHESS = ROOT / "evidence/application-v02/chess-decision.json"
CHESS_DIGEST = "b5ce62124e01b44240d6048fb9d847e355f6c465f7cc15736a3eab8f8e43d32c"


def verify_bytes(raw, digest):
    if sha256(raw).hexdigest() != digest:
        raise ValueError("source digest mismatch")
    return raw


def blob(sources, pin):
    repo, commit, path, digest = pin
    cmd = [
        "git",
        "--no-replace-objects",
        "--no-lazy-fetch",
        "-C",
        str(sources / repo),
        "cat-file",
        "blob",
        f"{commit}:{path}",
    ]
    return verify_bytes(subprocess.check_output(cmd), digest)


def condition(prior, likelihood):
    """Priors have unit mass. A row of a conditional sensor need not."""
    if sum(prior) != 1 or any(not 0 <= p <= 1 for p in (*prior, *likelihood)):
        raise ValueError("invalid probability")
    weights = [F(p) * F(a) for p, a in zip(prior, likelihood, strict=True)]
    evidence = sum(weights)
    if not evidence:
        raise ValueError("impossible cue")
    return evidence, tuple(x / evidence for x in weights)


def transfer():
    prior = (F(1, 5), F(4, 5))
    z1, q1 = condition(prior, (F(3, 4), F(1, 4)))
    z2, q2 = condition(q1, (F(1, 4), F(3, 4)))
    return {
        "first_evidence": str(z1),
        "first_left": str(q1[0]),
        "second_given_first": str(z2),
        "both": str(z1 * z2),
        "final_left": str(q2[0]),
    }


def sensors(model):
    ids = model["space"]["state_ids"]
    a = model["matrices"]["A"]
    d = model["matrices"]["D"]
    if (
        len(ids) != 26
        or len(set(ids)) != 26
        or len(a) != 12
        or any(len(r) != 26 for r in a)
        or any(min(column) < 0 or sum(column) != 1 for column in zip(*a, strict=True))
        or d != [F(3, 4), F(1, 4)] + [0] * 24
    ):
        raise ValueError("unexpected Homeward axes, prior or normalization")
    # Cue 1 is marine/faint. The weak law retains habitat mass and puts 1/4 on faint.
    marine_faint = [sum(col) / 4 for col in zip(*a[:3], strict=True)]
    rows = {}
    for name, other, prior in [("original", 1, d[:2]), ("alternate", 17, [F(1, 25), F(24, 25)])]:
        rows[name] = {"states": [ids[0], ids[other]]}
        for sensor, likelihood in [("reference", a[1]), ("weak", marine_faint)]:
            z, q = condition(prior, (likelihood[0], likelihood[other]))
            rows[name][sensor] = {"evidence": str(z), "posterior": list(map(str, q))}
    return rows


def check_score(observed, cost, future, *, parameter_gain, state_gain):
    expected = cost + future - parameter_gain - state_gain
    if not math.isclose(observed, expected, rel_tol=0, abs_tol=1e-12):
        raise ValueError("score decomposition mismatch")
    return expected


def game():
    record = json.loads(verify_bytes(CHESS.read_bytes(), CHESS_DIGEST))
    if (
        not record["use_parameter_information"]
        or record["use_state_information"]
        or record["epistemic"] != 0
    ):
        raise ValueError("unexpected scoring profile")
    score = check_score(
        record["selected_G"],
        record["expected_cost"],
        record["future"],
        parameter_gain=0,
        state_gain=0,
    )
    scores = {}
    for setting, parameter, state in [
        ("neither", False, False),
        ("parameter", True, False),
        ("state", False, True),
        ("both", True, True),
    ]:
        pg = F(1, 2) * F(3, 4) if parameter else 0
        sg = F(7, 8) - F(5, 8) if state else 0
        scores[setting] = F(2) + F(1, 4) - pg - sg
    return {
        "retained_move": record["selected_move"],
        "retained_cost": score,
        "synthetic": {k: str(v) for k, v in scores.items()},
        "choice_vs_7_over_4": ["A" if x < F(7, 4) else "B" for x in scores.values()],
    }


def census(records):
    ids, assertions, papers = set(), set(), set()
    for line, row in enumerate(records, 1):
        token = row["nanopub_id"]
        key = row["assertion"]["assertion_id"]
        paper = row["assertion"]["paper_id"]
        if any(not isinstance(v, str) or not v.strip() for v in (token, key, paper)):
            raise ValueError(f"empty identifier at record {line}")
        if token in ids or key in assertions:
            raise ValueError(f"repeated identifier at record {line}")
        if row["provenance"].get("paper_id") != paper:
            raise ValueError(f"source mismatch at record {line}")
        ids.add(token)
        assertions.add(key)
        papers.add(paper)
    return {"records": len(ids), "assertions": len(assertions), "papers": len(papers)}


def compare(observed, expected, field="report"):
    if isinstance(expected, dict) and isinstance(observed, dict):
        if observed.keys() != expected.keys():
            raise ValueError(f"{field} fields differ")
        for key in expected:
            compare(observed[key], expected[key], f"{field}.{key}")
    elif json.dumps(observed, allow_nan=False) != json.dumps(expected, allow_nan=False):
        raise ValueError(f"{field} differs")


def replay(sources):
    blob(sources, SCORER)
    observed = {
        "learning": transfer(),
        "game": game(),
        "inference": sensors(json.loads(blob(sources, MODEL), parse_float=F)),
        "provenance": census(json.loads(line) for line in blob(sources, PAPERS).splitlines()),
    }
    compare(observed, json.loads(REPORT.read_bytes()))
    return observed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sources", type=Path, required=True, help="Parent of the three pinned Git repositories"
    )
    result = replay(parser.parse_args().sources)
    print(json.dumps(result, sort_keys=True, indent=2))
