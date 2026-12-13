"""Exercise staged validation and retirement at the catalog authoring boundary."""

import importlib
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = Path("src/aii_skills/data")


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    builder = importlib.import_module("build_catalog")
    for source in (Path("definitions"), DATA):
        shutil.copytree(ROOT / source, tmp_path / source)
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    for ledger in (ROOT / "evidence").glob("*-runs.json"):
        shutil.copyfile(ledger, evidence / ledger.name)
    shutil.copyfile(ROOT / "LICENSE", tmp_path / "LICENSE")
    return tmp_path, builder


def test_invalid_candidate_never_replaces_generated_files(checkout):
    root, builder = checkout
    definition = root / "definitions/core/aii-validate-gnn/skill.json"
    skill = json.loads(definition.read_bytes())
    skill["prerequisites"] = [skill["id"]]
    definition.write_text(json.dumps(skill), encoding="utf-8")
    generated = root / DATA / "skills.json"
    before = generated.read_bytes()
    with pytest.raises(ValueError, match="Cycle in skill prerequisites"):
        builder.build(root, check=False)
    assert generated.read_bytes() == before
    assert not (root / "evidence/runs.json").exists()


@pytest.mark.parametrize("locally_edited", [False, True])
def test_reference_rename_removes_only_verified_old_bytes(checkout, locally_edited):
    root, builder = checkout
    skill = root / "definitions/core/aii-validate-gnn"
    old = next(path for path in (skill / "references").glob("*.md") if path.name.islower())
    moved = old.with_name("renamed-reference.md")
    old.rename(moved)
    workflow = skill / "workflow.md"
    workflow.write_text(workflow.read_text().replace(old.name, moved.name), encoding="utf-8")
    packaged = root / DATA / "skills" / skill.name / "references"
    if locally_edited:
        edited = packaged / old.name
        edited.write_text("private edit", encoding="utf-8")
        with pytest.raises(ValueError, match="preserve unverified obsolete file"):
            builder.build(root, check=False)
        assert edited.read_text() == "private edit"
        assert not (packaged / moved.name).exists()
    else:
        with pytest.raises(ValueError, match="obsolete .*/references/"):
            builder.build(root, check=True)
        assert (packaged / old.name).is_file()
        builder.build(root, check=False)
        assert (packaged / moved.name).read_bytes() == moved.read_bytes()
        assert not (packaged / old.name).exists()
        builder.build(root, check=True)


def test_publish_reverts_earlier_replacements_on_write_failure(checkout, monkeypatch):
    root, _ = checkout
    output = importlib.import_module("catalog_output")
    first = root / "first.md"
    second = root / "second.md"
    first.write_bytes(b"previous")
    second.write_bytes(b"do not change")
    replace = Path.replace

    def fail_second(self, path):
        if self.name == "1.new":
            raise OSError("simulated filesystem failure")
        return replace(self, path)

    monkeypatch.setattr(Path, "replace", fail_second)
    plan = [
        output.Change(first, b"previous", b"new"),
        output.Change(second, b"do not change", b"new"),
    ]
    with pytest.raises(OSError, match="simulated filesystem failure"):
        output.apply(root, plan)
    assert first.read_bytes() == b"previous"
    assert second.read_bytes() == b"do not change"
    assert not list(root.glob(".catalog-update-*"))
