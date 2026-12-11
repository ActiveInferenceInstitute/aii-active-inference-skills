"""Check the Step-by-Step explore-exploit lesson's emitted native traces."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from check_exercises import check_close

EXPECTED_REVISION = "30c25a2a730e639c97858b286b447e9e711d46cd"
EXPECTED_ACTIONS = {"explore-averse": ["hint", "left"], "explore-seeking": ["right", "start"]}


def verify(root: Path) -> dict:
    manifest = json.loads((root / "artifacts.json").read_text(encoding="utf-8"))
    if manifest["revision"] != EXPECTED_REVISION or not manifest["source_clean"]:
        raise ValueError("Run the lesson from the exact clean source revision")
    for relative, expected in manifest["files"].items():
        path = (root / relative).resolve()
        if not path.is_relative_to(root):
            raise ValueError(f"Artifact path leaves the lesson directory: {relative}")
        raw = path.read_bytes()
        if len(raw) != expected["bytes"] or hashlib.sha256(raw).hexdigest() != expected["sha256"]:
            raise ValueError(f"Artifact checksum mismatch: {relative}")

    metrics = {}
    for name, actions in EXPECTED_ACTIONS.items():
        trace = (root / "traces" / f"{name}.jsonl").read_text(encoding="utf-8")
        steps = [json.loads(line) for line in trace.splitlines()]
        if [step["action"] for step in steps] != actions:
            raise ValueError(f"Unexpected conditioned trajectory: {name}")
        for step in steps:
            action_probabilities = step["action_probabilities"]
            check_close(math.fsum(action_probabilities), 1.0)
            check_close(math.fsum(step["policy_before_choice"]), 1.0)
            check_close(math.fsum(step["policy_posterior"]), 1.0)
            check_close(step["p_action"], action_probabilities[step["action_index"]])
        if steps[0]["observation_epoch"] != 2 or steps[1]["observation_epoch"] != 3:
            raise ValueError(f"Unexpected observation times: {name}")
        metrics[name] = {
            "actions": actions,
            "first_action_probability": steps[0]["p_action"],
            "trace_records": len(steps),
        }

    trace = (root / "traces" / "policy-precision-hint.jsonl").read_text(encoding="utf-8")
    updates = [json.loads(line) for line in trace.splitlines()]
    if len(updates) != 16:
        raise ValueError("The isolated precision exercise should record 16 updates")
    for index, update in enumerate(updates, start=1):
        if update["iteration"] != index or update["gamma_after"] <= 0:
            raise ValueError("Precision update has invalid index or value")
        check_close(math.fsum(update["policy_prior"]), 1.0)
        check_close(math.fsum(update["policy_posterior"]), 1.0)

    source_paths = (
        "catalog/lessons.json",
        "models/explore_exploit.md",
        "models/paper_hint_precision.md",
    )
    source_hashes = {path: manifest["source_sha256"][path] for path in source_paths}
    return {
        "source_revision": manifest["revision"],
        "runtime": manifest["runtime"],
        "source_hashes": source_hashes,
        "fixture_sha256": hashlib.sha256(
            json.dumps(source_hashes, sort_keys=True).encode()
        ).hexdigest(),
        "traces": metrics,
        "precision_updates": len(updates),
        "initial_gamma_after": updates[0]["gamma_after"],
        "final_gamma_after": updates[-1]["gamma_after"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson_output", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.lesson_output.resolve()), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
