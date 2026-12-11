"""Replay the three application examples using prepared, pinned public checkouts."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import re
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

SCRIPT = Path(__file__).resolve()
APPLICATIONS = {
    "computeference": (
        "active-computeference",
        "9d9b017c8b035f0936f1922228960639e1ae249a",
        "aii-run-computeference",
        "HMM source binding verifies, and the exact Beta(2,3) update for 1,0,1 is Beta(4,4). "
        "The resource-control policy is a proposal and its exported bundle verifies offline.",
    ),
    "geo": (
        "GEO_INFER",
        "c105c88f22e72c63eaaf9d9a08befb03a2064151",
        "aii-run-spatial-inference",
        "Resolve the documented WGS84 point to H3 cell 89283082803ffff, check normalized "
        "categorical beliefs, and verify finite F = complexity - accuracy within 1e-12.",
    ),
    "ailm": (
        "active_inference_language_model",
        "4362573bdd4f6738f06b634a0e70f180d3b8062d",
        "aii-inspect-language-trace",
        "Read eight retained gate rows, cross-check the Stage 1 baseline against its ledger, "
        "and perform live CPU inference for all seven letter positions of 'science'.",
    ),
}


def execute(argv: list[str], cwd: Path) -> str:
    environment = os.environ.copy()
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["JAX_PLATFORMS"] = "cpu"
    result = subprocess.run(
        argv,
        cwd=cwd,
        env=environment,
        text=True,
        capture_output=True,
        timeout=180,
    )
    if result.returncode:
        raise RuntimeError(
            f"{Path(argv[0]).name} exited {result.returncode}: {result.stderr.strip()}"
        )
    return result.stdout


def digest_fixture(specification: dict, *paths: str) -> str:
    inputs = {path: hashlib.sha256(Path(path).read_bytes()).hexdigest() for path in paths}
    data = json.dumps({"inputs": inputs, "specification": specification}, sort_keys=True)
    return hashlib.sha256(data.encode()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def runtime(*packages: str) -> str:
    packages_found = ", ".join(f"{name} {version(name)}" for name in packages)
    return f"CPython {platform.python_version()}, {platform.system()} {platform.machine()}, {packages_found}"


def computeference() -> dict:
    from active_computeference.inference import infer
    from active_computeference.inference.planning import plan_discrete
    from active_computeference.notation import load_model, revalidate_compiled
    from active_computeference.operations import Client

    hmm = "models/examples/hmm.gnn.md"
    resource_control = "models/examples/resource_control.gnn.md"
    prior = {"alpha": 2, "beta": 3}
    observations = [1, 0, 1]
    result = infer("beta_bernoulli", prior, observations)
    posterior = result["posterior"]
    require(
        result["executed"]
        and result["used_backend"] == "analytic"
        and (posterior["alpha"], posterior["beta"], posterior["mean"]) == (4, 4, 0.5),
        "Expected an executed exact Beta(4,4) update with mean 0.5",
    )

    model = revalidate_compiled(load_model(Path(resource_control)))
    plan = plan_discrete(**model["parameters"], horizon=2)
    require(
        plan["status"] == "completed" and plan["executed_action"] is False,
        "Expected a policy proposal",
    )
    with tempfile.TemporaryDirectory() as temporary:
        with Client(Path(temporary) / "state") as client:
            validated = client.call("validate-model", {"model": hmm})
            artifact = client.store.publish({"model": resource_control, "plan": plan})
            inspected = client.call("inspect-evidence", {"artifact_id": artifact})
            bundle = client.call(
                "export-bundle",
                {
                    "destination": temporary,
                    "run_ids": [validated["run_id"], inspected["run_id"]],
                    "include_source": False,
                },
            )
            verified = client.call("verify-bundle", {"path": bundle["path"]})

    binding = validated["model"]["source_revalidation"]["status"]
    require(binding == "verified", "Expected verified HMM source binding")
    require(
        verified["verified"] and verified["artifact_closure_verified"], "Bundle verification failed"
    )
    return {
        "runtime": runtime("active-computeference", "numpy", "scipy"),
        "fixture_sha256": digest_fixture(
            {"prior": prior, "observations": observations, "horizon": 2},
            hmm,
            "models/examples/hmm.stack.yaml",
            resource_control,
            "models/examples/resource_control.stack.yaml",
            "uv.lock",
        ),
        "observed": f"HMM binding {binding}. Exact Beta(4,4) mean {posterior['mean']}. "
        f"Policy proposed action {plan['selected_action']} and executed none. Bundle and artifact closure verified.",
        "metrics": {
            "posterior_alpha": posterior["alpha"],
            "posterior_beta": posterior["beta"],
            "posterior_mean": posterior["mean"],
            "posterior_variance": posterior["variance"],
            "selected_action": plan["selected_action"],
            "executed_action": plan["executed_action"],
            "bundle_verified": verified["verified"],
            "artifact_closure_verified": verified["artifact_closure_verified"],
        },
    }


def geo() -> dict:
    import numpy as np
    from geo_infer_act import ActiveInferenceModel, FreeEnergyCalculator, GenerativeModel
    from geo_infer_space import cell_to_latlng, latlng_to_cell

    location = (37.7749, -122.4194)
    resolution = 9
    observation = (1.0, 0.0, 0.0)
    actions = ["survey", "wait"]
    priors = {
        "beliefs": [0.7, 0.2, 0.1],
        "observations": [0.8, 0.15, 0.05],
        "preferences": [0.6, 0.25, 0.15],
    }
    cell = latlng_to_cell(*location, resolution=resolution)
    center = cell_to_latlng(cell)
    model = GenerativeModel("categorical", {"state_dim": 3, "obs_dim": 3})
    agent = ActiveInferenceModel(
        model_type="categorical", policy_selection_mode="deterministic", random_seed=42
    )
    agent.set_generative_model(model)
    step = agent.step(np.array(observation), available_actions=actions, return_result=True)
    breakdown = FreeEnergyCalculator().compute_categorical_free_energy(
        **{term: np.array(values) for term, values in priors.items()},
        return_breakdown=True,
    )
    residual = float(breakdown.free_energy - (breakdown.complexity - breakdown.accuracy))
    states = step.beliefs["states"]
    require(
        cell == "89283082803ffff" and all(map(math.isfinite, center)),
        "Unexpected H3 indexing result",
    )
    require(np.all(states >= 0) and math.isclose(sum(states), 1.0), "Beliefs must be normalized")
    require(
        step.action in actions and math.isfinite(step.free_energy),
        "Invalid deterministic model step",
    )
    require(abs(residual) <= 1e-12, "Free-energy decomposition does not close")
    return {
        "runtime": runtime("geo-infer-act", "geo-infer-space", "h3", "numpy"),
        "fixture_sha256": digest_fixture(
            {
                "location": location,
                "resolution": resolution,
                "observation": observation,
                "actions": actions,
                "prior_terms": priors,
                "seed": 42,
            },
            "GEO-INFER-INTRA/docs/getting_started/first_analysis.md",
            "uv.lock",
        ),
        "observed": f"H3 {cell}, action {step.action}, normalized beliefs. "
        f"F {breakdown.free_energy:.9f}, complexity {breakdown.complexity:.9f}, "
        f"accuracy {breakdown.accuracy:.9f}, residual {residual:.2g}.",
        "metrics": {
            "h3_cell": cell,
            "center": center,
            "states": states.tolist(),
            "action": step.action,
            "step_free_energy": float(step.free_energy),
            "free_energy": float(breakdown.free_energy),
            "complexity": float(breakdown.complexity),
            "accuracy": float(breakdown.accuracy),
            "residual": residual,
        },
    }


def ailm(output: str) -> dict:
    word = "science"
    report = "output/reports/gate_audit.json"
    rows = json.loads(Path(report).read_text(encoding="utf-8"))
    for row in rows:
        require(row["gate_id"] in output, f"Gate {row['gate_id']} was absent from displayed output")
    trace = re.findall(
        r"^\s*\[\s*(\d+)\]\s+'([a-z])' ->\s+([A-Z]+)\s+(\d\.\d+)", output, re.MULTILINE
    )
    require(len(rows) == 8 and "(agree)" in output, "Retained table or ledger cross-check changed")
    require(
        [int(row[0]) for row in trace] == list(range(len(word)))
        and "".join(row[1] for row in trace) == word
        and all(0.0 <= float(row[3]) <= 1.0 for row in trace),
        "Expected valid live filtering output for every letter",
    )
    phones = [row[2] for row in trace]
    return {
        "runtime": runtime("ailm", "jax", "inferactively-pymdp") + ", CPU backend",
        "fixture_sha256": digest_fixture(
            {"word": word, "top_k": 3},
            report,
            "data/claims.json",
            "vendor/cmudict_counts.json",
            "uv.lock",
        ),
        "observed": f"Read {len(rows)} retained gate rows with Stage 1 ledger agreement. "
        f"Live Stage 2B trace for {word} produced top phones {' '.join(phones)} over {len(trace)} positions.",
        "metrics": {
            "retained_gate_rows": len(rows),
            "ledger_agrees": True,
            "word": word,
            "live_positions": len(trace),
            "top_phones": phones,
            "top_probabilities": [float(row[3]) for row in trace],
        },
    }


def replay(kind: str, checkout: Path) -> dict:
    repo, revision, skill_id, expected = APPLICATIONS[kind]
    head = execute(["git", "rev-parse", "HEAD"], checkout).strip()
    require(head == revision, f"Expected {repo} at {revision} but found {head}")
    tracked_changes = execute(["git", "status", "--porcelain", "--untracked-files=no"], checkout)
    require(not tracked_changes.strip(), f"{repo} has local modifications to tracked files")
    interpreter = str(checkout / ".venv" / "bin" / "python")
    prefix = [interpreter, "-I", "-B"]
    worker = [*prefix, str(SCRIPT), "--worker", kind]
    if kind == "ailm":
        output = execute([*prefix, "-m", "ailm"], checkout)
        outcome = json.loads(
            subprocess.run(
                worker,
                cwd=checkout,
                text=True,
                input=output,
                capture_output=True,
                check=True,
                timeout=180,
            ).stdout
        )
    else:
        outcome = json.loads(execute(worker, checkout))
    return {
        "id": f"{kind}-public-quickstart",
        "skill_id": skill_id,
        "status": "pass",
        "source": f"https://github.com/ActiveInferenceInstitute/{repo}/tree/{revision}",
        "revision": revision,
        "command": f"python scripts/qualify_applications.py --{kind} CHECKOUT",
        "expected": expected,
        **outcome,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for kind in APPLICATIONS:
        parser.add_argument(
            f"--{kind}", type=Path, help=f"path to the pinned {kind} source checkout"
        )
    parser.add_argument("--output", type=Path, help="write the JSON evidence receipt to this file")
    parser.add_argument("--worker", choices=APPLICATIONS, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        runners = {
            "computeference": computeference,
            "geo": geo,
            "ailm": lambda: ailm(sys.stdin.read()),
        }
        print(json.dumps(runners[args.worker](), allow_nan=False))
        return
    selected = [(kind, path.resolve()) for kind in APPLICATIONS if (path := getattr(args, kind))]
    if not selected:
        parser.error("supply at least one pinned source checkout")
    result = {"schema": "aii-evidence/v1", "runs": [replay(kind, path) for kind, path in selected]}
    report = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
