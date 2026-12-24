"""Distinguish questions about shared inputs from independent executions."""

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from aii_skills import cli
from aii_skills.catalog import Catalog

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"


def test_review_checks_are_packaged_without_changing_route_qualification():
    catalog = Catalog()
    entries = json.loads((EVIDENCE / "review-runs.json").read_bytes())["runs"]
    packaged = {record["id"]: record for record in catalog.runs}
    for record in entries:
        assert packaged[record["id"]] == record
    profile = catalog.show("ailm-connected-trace")
    assert profile["qualification"] == "reference"
    assert profile["runs"] == []


def test_shared_exercises_have_common_inputs_and_reproduce_the_reported_quantities():
    records = {row["id"]: row for row in Catalog().runs}
    for group in [
        ["maze-weight-control", "source-stream-control", "setup-outcome-control"],
        ["sequential-learning-control", "attribution-count-control"],
    ]:
        assert len({records[key]["skill_id"] for key in group}) == len(group)
        for field in ("command", "revision", "fixture_sha256", "source", "runtime"):
            assert len({records[key][field] for key in group}) == 1

    result = json.loads((EVIDENCE / "controls/claim-observed.json").read_bytes())
    rates = result["citation"]["unequal_trials"]
    gap = Fraction(rates["per_trial"]) - Fraction(rates["per_maze"])
    assert gap == Fraction(str(records["maze-weight-control"]["metrics"]["weight_gap"]))
    assert (
        len(result["provenance"]["streams"]["R17"])
        == records["source-stream-control"]["metrics"]["r17_mentions"]
    )
    decisions = sum(x["meets_threshold"] is not None for x in result["credibility"].values())
    assert decisions == records["setup-outcome-control"]["metrics"]["threshold_decisions"]
    exercise = json.loads((EVIDENCE / "controls/observed.json").read_bytes())
    assert exercise["provenance"] == records["attribution-count-control"]["metrics"]


_STUDY = "ActiveInferenceInstitute/SyntheticStudy"
_SELF = "ActiveInferenceInstitute/aii-active-inference-skills"
_SKILL = "aii-synthetic-study"
_CONTROL = "aii-synthetic-control"
_REVISION = "a" * 40
_REFERENCE = "references/study.md"


def _catalog_revision(root, reference, run_id, fixture, revision=_REVISION):
    """Write a minimal offline catalog whose skill and run records pass normal verification."""
    source = f"https://github.com/{_STUDY}/tree/{_REVISION}"
    skills = []
    for slug in (_SKILL, _CONTROL):
        path = root / "skills" / slug
        (path / "references").mkdir(parents=True)
        content = f"---\nname: {slug}\n---\n[Study]({_REFERENCE})\n".encode()
        ref = reference if slug == _SKILL else b"# Unchanged control reference\n"
        (path / "SKILL.md").write_bytes(content)
        (path / _REFERENCE).write_bytes(ref)
        skills.append(
            {
                "id": slug,
                "description": "Synthetic qualification fixture.",
                "title": "Synthetic study",
                "pack": "core",
                "category": "audit",
                "inputs": ["Synthetic observation"],
                "outputs": ["Synthetic result"],
                "keywords": ["study"],
                "sources": [source],
                "prerequisites": [],
                "sha256": hashlib.sha256(content).hexdigest(),
                "reference_sha256": {_REFERENCE: hashlib.sha256(ref).hexdigest()},
            }
        )
    common = {
        "revision": revision,
        "category": "audit",
        "path": "README.md",
        "task": "Audit the synthetic observation",
        "expected": "Retain the scoped result",
        "prerequisites": [],
    }
    repositories = [
        {
            **common,
            "default_branch": "main",
            "description": "Synthetic fixture",
            "qualification": "reference",
            "name": name,
            "status": status,
            "id": i,
            "skills": [_SKILL],
        }
        for i, (name, status) in enumerate([(_STUDY, "active"), (_SELF, "self")], 1)
    ]
    routes = [
        {
            **common,
            "revision": revision if id_ == "study" else _REVISION,
            "id": id_,
            "repository": repository,
            "aliases": [],
            "audiences": [],
            "skills": [slug],
            "evidence": evidence,
        }
        for id_, repository, slug, evidence in [
            ("study", _STUDY, _SKILL, [run_id]),
            ("control", _STUDY, _CONTROL, ["control-run"]),
            ("self", _SELF, _SKILL, []),
        ]
    ]
    runs = [
        {
            "id": key,
            "skill_id": slug,
            "status": "pass",
            "source": f"https://github.com/{_STUDY}/tree/{recorded_revision}",
            "revision": recorded_revision,
            "command": "compare the synthetic observations",
            "runtime": "synthetic fixture",
            "expected": "Match the declared fixture",
            "observed": "Declared synthetic outcome",
            "fixture_sha256": digest,
        }
        for key, slug, digest, recorded_revision in [
            (run_id, _SKILL, fixture, revision),
            ("control-run", _CONTROL, "c" * 64, _REVISION),
        ]
    ]
    for name, doc in {
        "skills": {
            "schema": "aii-skills/v1",
            "skills": skills,
            "packs": {"core": [_SKILL, _CONTROL]},
        },
        "repositories": {"schema": "aii-repositories/v1", "repositories": repositories},
        "routes": {"schema": "aii-routes/v1", "routes": routes},
        "runs": {"schema": "aii-evidence/v1", "runs": runs},
        "sources": {"schema": "aii-sources/v1", "sources": []},
    }.items():
        (root / f"{name}.json").write_text(json.dumps(doc), encoding="utf-8")
    (root / "LICENSE").write_text("Synthetic fixture only\n", encoding="utf-8")
    return Catalog(root)


@pytest.mark.parametrize(
    ("changed_reference", "candidate_run", "fixture_digest", "eligible"),
    [
        (False, "study-run", "a" * 64, ["study-run"]),
        (True, "study-run", "a" * 64, []),
        (True, "renamed-run", "a" * 64, []),
        (False, "study-run", "b" * 64, []),
        (False, "fresh-run", "b" * 64, ["fresh-run"]),
        (True, "fresh-run", "b" * 64, ["fresh-run"]),
    ],
    ids=[
        "identical",
        "changed-reference",
        "renamed-run",
        "changed-input",
        "new-run",
        "new-revision",
    ],
)
def test_managed_repository_export_keeps_scoped_evidence(
    tmp_path, monkeypatch, capsys, changed_reference, candidate_run, fixture_digest, eligible
):
    old_text = b"# Study\nExpected rate: 1/2.\n"
    next_text = b"# Study\nExpected rate: 1/3.\n" if changed_reference else old_text
    catalog = _catalog_revision(tmp_path / "original", old_text, "study-run", "a" * 64)
    monkeypatch.setattr(cli, "Catalog", lambda: catalog)
    project = tmp_path / "project"
    args = ["export", "--target", "portable", "--out", str(project), "--repository", _STUDY]

    def export(*options):
        assert cli.main([*args, *options, "--json"]) == 0
        return json.loads(capsys.readouterr().out)

    installation = project / "skills"
    receipt = installation / ".aii-skills-install.json"
    reference = installation / _SKILL / _REFERENCE
    original = export()
    history = original["evidence_history"]["study-run"]
    assert history["run"]["revision"] == _REVISION
    assert history["run"]["fixture_sha256"] == "a" * 64
    assert history["files"][_REFERENCE] == hashlib.sha256(old_text).hexdigest()
    receipt_before = receipt.read_bytes()

    revision = "b" * 40 if changed_reference and eligible else _REVISION
    catalog = _catalog_revision(
        tmp_path / "candidate", next_text, candidate_run, fixture_digest, revision
    )
    pending_status = export("--status")
    preview = export("--upgrade", "--dry-run")
    assert pending_status["evidence_history"] == original["evidence_history"]
    pending_routes = {r["route_id"]: r for r in pending_status["repository_selection"]["routes"]}
    assert pending_routes["study"]["run_ids"] == (
        ["study-run"] if eligible == ["study-run"] else []
    )
    assert receipt.read_bytes() == receipt_before
    assert reference.read_bytes() == old_text

    applied = export("--upgrade")
    status = export("--status")
    assert preview["updated"] == applied["updated"] == int(changed_reference)
    assert reference.read_bytes() == next_text
    assert json.loads(receipt.read_bytes())["evidence"] == applied["evidence_history"]
    for result in (preview, applied, status):
        routes = {r["route_id"]: r for r in result["repository_selection"]["routes"]}
        assert routes["study"]["run_ids"] == eligible
        assert routes["study"]["qualification"] == ("pass" if eligible else "reference")
        assert routes["study"]["revision"] == revision
        assert routes["control"]["run_ids"] == ["control-run"]
        assert result["evidence_history"]["study-run"] == history
    if not changed_reference and candidate_run == "study-run":
        assert receipt.read_bytes() == receipt_before

    assert cli.main(["show", "study", "--json"]) == 0
    raw = json.loads(capsys.readouterr().out)
    assert raw["runs"][0]["id"] == candidate_run
    assert raw["qualification"] == "pass"
