"""Replay the structured synthetic cases accompanying three evidence review skills."""

import json
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evidence/controls"
RECEIPT = "claim-run-2026-12-22.json"
INPUTS = {
    "scripts/replay_claim_controls.py",
    "evidence/controls/claim-inputs.json",
    "evidence/controls/claim-expected.json",
    "evidence/controls/claim-observed.json",
    "uv.lock",
    "definitions/cogsec-evidence/aii-cogsec-citation-integrity/references/maze-generalization.md",
    "definitions/cogsec-evidence/aii-cogsec-claim-provenance/references/shared-run.md",
    "definitions/cogsec-evidence/aii-cogsec-source-credibility/references/simulation-release.md",
}


def probability(value):
    """Read the stated decimal or ratio without a binary float intermediate."""
    if not isinstance(value, str):
        raise TypeError("use a decimal or fraction string")
    try:
        result = Fraction(value)
    except ZeroDivisionError as error:
        raise ValueError("undefined fraction") from error
    if not 0 <= result <= 1:
        raise ValueError("probability outside the unit interval")
    return result


def rates(rows):
    """Return pooled success and the equally weighted mean of individual rates."""
    if rows is None:
        return None
    if not rows:
        raise ValueError("no observed mazes")
    hits = trials = 0
    total = Fraction(0)
    for count, size in rows:
        if type(count) is not int or type(size) is not int or not (0 <= count <= size and size):
            raise ValueError("invalid trial counts")
        hits += count
        trials += size
        total += Fraction(count, size)
    return {"per_trial": str(Fraction(hits, trials)), "per_maze": str(total / len(rows))}


def identifier(value):
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError("missing identifier")
    return value


def origins(notes, anchor="run"):
    """Follow explicit citations to a named measurement. Equal values imply no link."""
    index = {}
    runs = set()
    for note in notes:
        key = identifier(note["id"])
        if key in index or ("run" in note) == ("cites" in note):
            raise ValueError("ambiguous note")
        if "run" in note:
            run = identifier(note["run"])
            identifier(note["fixture"])
            if run in runs:
                raise ValueError("ambiguous run")
            runs.add(run)
        if "fixture" in note:
            identifier(note["fixture"])
        probability(note["posterior"])
        index[key] = note
    if anchor not in index or "run" not in index[anchor]:
        raise ValueError("anchor must be a run note")
    fixture = index[anchor]["fixture"]
    streams = {}
    unresolved, changed, conflicts = [], [], []
    for key, original in sorted(index.items()):
        item = original
        visited = set()
        while "run" not in item:
            target = item["cites"]
            if target is None:
                unresolved.append(key)
                break
            if identifier(target) not in index or target in visited:
                raise ValueError("invalid citation chain")
            visited.add(target)
            item = index[target]
        else:
            streams.setdefault(item["run"], []).append(key)
            if probability(item["posterior"]) != probability(original["posterior"]):
                conflicts.append(key)
            if (
                item["fixture"] != fixture
                or original.get("fixture", item["fixture"]) != item["fixture"]
            ):
                changed.append(key)
    return {
        "streams": streams,
        "unattributed": unresolved,
        "scope_changes": changed,
        "conflicts": conflicts,
    }


def performance(release):
    """The numeric comparison only describes the supplied held-out table."""
    documented = (
        all(
            isinstance(release.get(k), str) and release[k].strip()
            for k in ("pins", "inputs", "command")
        )
        and type(release.get("seed")) is int
    )
    table = release["held_out"]
    threshold = release["threshold"]
    if threshold is not None:
        threshold = probability(threshold)
    difference = meets = environments = None
    if table is not None:
        environments = table["environments"]
        if type(environments) is not int or environments < 1:
            raise ValueError("missing environment count")
        accuracy = probability(table["accuracy"])
        difference = str(accuracy - probability(table["baseline"]))
        if threshold is not None:
            meets = accuracy >= threshold
    return {
        "setup_documented": documented,
        "environments": environments,
        "difference": difference,
        "meets_threshold": meets,
    }


def replay(data):
    return {
        "citation": {
            "equal_trials": rates(data["equal_trials"]),
            "unequal_trials": rates(data["unequal_trials"]),
            "missing_table": rates(None),
        },
        "provenance": origins(data["notes"], data["anchor"]),
        "credibility": {
            "setup_only": performance({**data["release"], "held_out": None}),
            "with_table": performance(data["release"]),
        },
    }


def load(path):
    """Do not let JSON member order select between conflicting observations."""

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate input field")
            result[key] = value
        return result

    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def verify():
    record = load(DATA / RECEIPT)
    if set(record["sha256"]) != INPUTS:
        raise ValueError("incomplete digest list")
    for path, digest in record["sha256"].items():
        file = ROOT / path
        if not file.is_file() or sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"input digest mismatch for {path}")
    result = replay(load(DATA / "claim-inputs.json"))
    for target in ["claim-expected.json", "claim-observed.json"]:
        if json.dumps(result, sort_keys=True) != json.dumps(load(DATA / target), sort_keys=True):
            raise ValueError(f"unexpected result for {target}")
    return result


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True, indent=2))
