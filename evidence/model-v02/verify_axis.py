"""Extract the frozen GNN model and verify its transition axes with PyMDP."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from fractions import Fraction
from pathlib import Path

import gnn
import jax.numpy as jnp
import numpy as np
from gnn.extract.pomdp_extractor import canonicalize_pomdp, extract_pomdp_from_file
from pymdp.agent import Agent

REVISION = "574a43ed25670d52e1e6c0a8418ab25cb2f47041"
FIXTURE = Path("input/gnn_files/discrete/two_state_bistable.md")
OBSERVATIONS = (0, 1, 0)
ACTIONS = (0, 1)
ATOL = 1e-6


def exact_posteriors(a: list, b: list, d: list) -> np.ndarray:
    """Compute the Bayes filter with exact decimal inputs."""
    prior = [Fraction(str(p)) for p in d]
    trace = []
    for step, obs in enumerate(OBSERVATIONS):
        weighted = [Fraction(str(like)) * p for like, p in zip(a[obs], prior, strict=True)]
        posterior = [weight / sum(weighted) for weight in weighted]
        trace.append([float(p) for p in posterior])
        if step < len(ACTIONS):
            action = ACTIONS[step]
            prior = [
                sum(
                    Fraction(str(transition[action])) * p
                    for transition, p in zip(row, posterior, strict=True)
                )
                for row in b
            ]
    return np.asarray(trace)


def pymdp_posteriors(
    a: np.ndarray,
    b: np.ndarray,
    c: np.ndarray,
    d: np.ndarray,
) -> np.ndarray:

    agent = Agent(
        A=[jnp.asarray(a)], B=[jnp.asarray(b)], C=[jnp.asarray(c)], D=[jnp.asarray(d)], batch_size=1
    )
    prior = agent.D
    trace = []
    for step, obs in enumerate(OBSERVATIONS):
        beliefs, _ = agent.infer_states(
            [jnp.array([obs], dtype=jnp.int32)],
            empirical_prior=prior,
            return_info=True,
        )
        trace.append(np.asarray(beliefs[0][0, -1], dtype=np.float64))
        if step < len(ACTIONS):
            prior = agent.update_empirical_prior(jnp.array([[ACTIONS[step]]]), beliefs)
    return np.asarray(trace)


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("gnn_root", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    root = args.gnn_root.resolve()
    revision = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()
    if revision != REVISION or not Path(gnn.__file__).resolve().is_relative_to(root / "src"):
        cli.error("select the v6.0.0 checkout and add its src directory to PYTHONPATH")

    fixture = root / FIXTURE
    source = extract_pomdp_from_file(
        fixture,
        strict_validation=True,
        strict_probabilities=True,
        on_error="raise",
    )
    assert source is not None
    stored_b = np.array(source.B_matrix)
    method = source.matrix_provenance["B"]
    assert method["declared_order"] == ["action", "next_state", "previous_state"]
    assert method["declared_order_explicit"] and not method["contradiction"]
    canonical = canonicalize_pomdp(source)
    assert canonical is not source
    assert canonical.model_parameters["b_tensor_order"] == "next_state_previous_state_action"
    np.testing.assert_array_equal(source.B_matrix, stored_b)

    a, b, c, d = (
        np.asarray(value, dtype=np.float64)
        for value in (
            canonical.A_matrix,
            canonical.B_matrix,
            canonical.C_vector,
            canonical.D_vector,
        )
    )
    assert b.shape == (2, 2, 2) and np.all(np.isfinite(b)) and np.all(b >= 0)
    np.testing.assert_array_equal(b, np.transpose(stored_b, (1, 2, 0)))
    np.testing.assert_allclose(b.sum(axis=0), 1.0, atol=1e-15, rtol=0)

    oracle = exact_posteriors(a.tolist(), b.tolist(), d.tolist())
    np.testing.assert_allclose(oracle[:, 0], [4 / 5, 7 / 19, 468 / 541], atol=1e-15, rtol=0)
    native = pymdp_posteriors(a, b, c, d)
    np.testing.assert_allclose(native, oracle, atol=ATOL, rtol=0)

    # Every column still sums to one when action slices are swapped. The shared
    # observation/action tape exposes the numerical error despite that invariant.
    swapped = b[:, :, ::-1]
    np.testing.assert_allclose(swapped.sum(axis=0), 1.0, atol=1e-15, rtol=0)
    bad = pymdp_posteriors(a, swapped, c, d)
    negative_difference = float(np.max(np.abs(bad - oracle)))
    assert negative_difference > 0.1

    report = {
        "gnn_revision": REVISION,
        "fixture": str(FIXTURE),
        "fixture_sha256": hashlib.sha256(fixture.read_bytes()).hexdigest(),
        "source_order": method["declared_order"],
        "canonical_order": canonical.matrix_provenance["B"]["canonical_order"],
        "a": a.tolist(),
        "b": b.tolist(),
        "d": d.tolist(),
        "observations": OBSERVATIONS,
        "actions": ACTIONS,
        "expected": oracle.tolist(),
        "atol": ATOL,
        "pymdp": native.tolist(),
        "pymdp_max_abs_error": float(np.max(np.abs(native - oracle))),
        "swapped": swapped.tolist(),
        "pymdp_swapped": bad.tolist(),
        "pymdp_swapped_max_abs_error": negative_difference,
    }
    with args.output.open("x", encoding="utf-8") as output:
        print(json.dumps(report, indent=2), file=output)


if __name__ == "__main__":
    main()
