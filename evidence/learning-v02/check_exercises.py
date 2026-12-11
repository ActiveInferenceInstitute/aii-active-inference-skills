"""Replay the transfer fixtures with the Python standard library."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOLERANCE = 1e-12
WORKSHEET_SHA256 = "dd02bf6065ceb5ebd9cd14fa4b74c8ecc55ed3f8630229be5952f612ed709731"
WORKSHEET_ROW = re.compile(
    r"^\| (\d+)% \| \+(\d+(?:\.\d+)?) \| \+1 \| ln\(2\) \| \|$", re.MULTILINE
)


def check_close(observed: float, expected: float) -> None:
    if not math.isclose(observed, expected, rel_tol=0.0, abs_tol=TOLERANCE):
        raise ValueError(f"Observed {observed}, expected {expected}")


def gaussian(fixture: dict) -> list[dict]:
    rows = []
    peak = fixture["prior_precision"] * fixture["prior_mean"]
    for sensory, expected_mean, expected_var in zip(
        fixture["sensory_precisions"],
        fixture["expected_means"],
        fixture["expected_variances"],
        strict=True,
    ):
        total_precision = fixture["prior_precision"] + sensory
        mean = (peak + sensory * fixture["observation"]) / total_precision
        variance = 1 / total_precision
        check_close(mean, expected_mean)
        check_close(variance, expected_var)
        rows.append({"precision": sensory, "mean": mean, "standard_deviation": math.sqrt(variance)})
    return rows


def categorical(fixture: dict) -> list[dict]:
    rows = []
    prior = fixture["prior"]
    likelihood = fixture["likelihood"]
    for values in zip(*likelihood, strict=True):
        check_close(math.fsum(values), 1.0)
    for index, (values, expected_evidence, expected_posterior) in enumerate(
        zip(likelihood, fixture["expected_evidence"], fixture["expected_posteriors"], strict=True)
    ):
        joint = [probability * weight for probability, weight in zip(values, prior, strict=True)]
        evidence = math.fsum(joint)
        posterior = [weight / evidence for weight in joint]
        check_close(evidence, expected_evidence)
        check_close(math.fsum(posterior), 1.0)
        for observed, expected in zip(posterior, expected_posterior, strict=True):
            check_close(observed, expected)
        rows.append({"observation": index, "evidence": evidence, "posterior": posterior})
    return rows


def policy(fixture: dict) -> dict:
    def expected_score(food: float) -> float:
        return fixture["food_score"] * food + fixture["no_food_score"] * (1 - food)

    context_prior = fixture["revealed_context_prior"]
    check_close(math.fsum(context_prior), 1.0)
    information_gain = -math.fsum(weight * math.log(weight) for weight in context_prior)
    check_close(information_gain, math.log(2.0))
    exploration_score = expected_score(fixture["exploration_food_probability"]) + information_gain
    comparisons = []
    for food, expected in zip(
        fixture["exploitation_food_probabilities"],
        fixture["expected_preferred_policies"],
        strict=True,
    ):
        exploitation_score = expected_score(food)
        preferred = "exploit" if exploitation_score > exploration_score else "explore"
        if exploitation_score == exploration_score or preferred != expected:
            raise ValueError(f"Unexpected policy at {food}: {preferred}")
        comparisons.append(
            {
                "exploitation_food_probability": food,
                "exploitation_cost": -exploitation_score,
                "exploration_cost": -exploration_score,
                "preferred": preferred,
            }
        )

    precision_sweep = []
    for precision, expected in zip(
        fixture["policy_precisions"],
        fixture["expected_preferred_policy_probabilities"],
        strict=True,
    ):
        scores = [-precision * cost for cost in fixture["precision_exercise_costs"]]
        shift = max(scores)
        weights = [math.exp(score - shift) for score in scores]
        total = math.fsum(weights)
        probabilities = [weight / total for weight in weights]
        check_close(math.fsum(probabilities), 1.0)
        check_close(probabilities[0], expected)
        if precision_sweep and probabilities[0] <= precision_sweep[-1]["probabilities"][0]:
            raise ValueError("Preferred policy probability must increase in this fixture")
        precision_sweep.append({"policy_precision": precision, "probabilities": probabilities})
    return {
        "exploration_information_gain_nats": information_gain,
        "comparisons": comparisons,
        "precision_sweep": precision_sweep,
    }


def check_worksheet(path: Path, comparisons: list[dict]) -> None:
    contents = path.read_bytes()
    if hashlib.sha256(contents).hexdigest() != WORKSHEET_SHA256:
        raise ValueError("The worksheet bytes do not match the reviewed public edition")
    rows = WORKSHEET_ROW.findall(contents.decode("utf-8"))
    for (percent, score), comparison in zip(rows, comparisons, strict=True):
        check_close(float(percent) / 100, comparison["exploitation_food_probability"])
        check_close(float(score), -comparison["exploitation_cost"])
        check_close(comparison["exploration_cost"], -(1 + math.log(2)))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the recorded output")
    parser.add_argument("--worksheet", type=Path, help="also check the reviewed College 101 lab")
    args = parser.parse_args()
    fixtures = json.loads((HERE / "fixtures.json").read_text(encoding="utf-8"))
    result = {
        "schema": "aii-learning-exercise-observation/v1",
        "gaussian": gaussian(fixtures["gaussian"]),
        "categorical": categorical(fixtures["categorical"]),
        "policy": policy(fixtures["policy"]),
        "absolute_tolerance": TOLERANCE,
    }
    if args.check:
        observed = json.loads((HERE / "observed.json").read_text(encoding="utf-8"))
        if observed != result:
            parser.error("computed values differ from the recorded output")
    if args.worksheet:
        check_worksheet(args.worksheet, result["policy"]["comparisons"])
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
