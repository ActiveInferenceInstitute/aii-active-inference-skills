"""Qualify GNN's packaged model-record product from a neutral directory."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from gnn import model_record
from gnn.capabilities import capabilities
from jsonschema import Draft202012Validator


def read_fixture(path: Path, expected_exit: int) -> dict:
    process = subprocess.run(
        [sys.executable, "-m", "gnn.model_record", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if process.returncode != expected_exit:
        raise RuntimeError(f"{path.name}: exit {process.returncode}, expected {expected_exit}")
    return json.loads(process.stdout)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("installed_prefix", type=Path)
    args = parser.parse_args()
    checkout = args.checkout.resolve()
    reader = Path(model_record.__file__).resolve()
    if not reader.is_relative_to(args.installed_prefix.resolve()) or reader.is_relative_to(
        checkout
    ):
        parser.error("select the installed wheel and run from outside the checkout")
    if Path.cwd().resolve().is_relative_to(checkout):
        parser.error("run from outside the checkout")

    schema = model_record.model_record_schema()
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    assert capabilities()["contracts"]["model_record_schema_id"] == schema["$id"]
    passing = checkout / "input/gnn_files/discrete/simple_mdp.md"
    incomplete = checkout / "examples/model_records/incomplete.md"
    missing = checkout / "examples/model_records/missing-qualification-input.md"
    cases = []
    for file, expected_exit in ((passing, 0), (incomplete, 1)):
        record = read_fixture(file, expected_exit)
        validator.validate(record)
        content = file.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        assert record["source"]["sha256"] == f"sha256:{digest}"
        assert record["source"]["bytes"] == len(content)
        assert record["parse"]["success"]
        assert record["typecheck"]["valid"]
        assert record["compliance"]["valid"] == (expected_exit == 0)
        assert record["compliant"] == (expected_exit == 0)
        if expected_exit:
            assert any(
                "Required section missing" in error for error in record["compliance"]["errors"]
            )
        else:
            assert record["model_kinds"] == ["flat"]
            assert not record["extraction_errors"]
            transition = record["extraction"]["matrix_provenance"]["B"]
            assert transition["canonical_order"] == ["next_state", "previous_state", "action"]
            assert not transition["contradiction"]
        cases.append(
            {
                "file": file.relative_to(checkout).as_posix(),
                "exit": expected_exit,
                "sha256": digest,
                "parse": record["parse"]["success"],
                "compliant": record["compliant"],
                "typecheck": record["typecheck"]["valid"],
                "schema": record["schema"],
                "reader": record["gnn"],
            }
        )

    error = read_fixture(missing, 1)
    assert error["status"] == "error"
    assert error["error"]["type"] == "FileNotFoundError"
    assert "source" not in error and "model" not in error and "schema" not in error
    cases.append({"kind": "missing", "exit": 1, "error_type": error["error"]["type"]})
    print(json.dumps({"schema_id": schema["$id"], "cases": cases}, indent=2))


if __name__ == "__main__":
    main()
