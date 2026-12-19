"""Exercise managed installation and recovery independently of package release fixtures."""

import json
from pathlib import Path

import pytest

from aii_skills.export import export_skills, export_status

_FIRST = "aii-test-first"
_SECOND = "aii-test-second"
_PENDING = ".aii-skills-transaction"
_MANIFEST = ".aii-skills-install.json"
_REFERENCE = "references/example.md"


class _Catalog:
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.data_dir.mkdir()
        self.references = {}
        (self.data_dir / "LICENSE").write_text("test license", encoding="utf-8")
        for name in (_FIRST, _SECOND):
            self.write(name, "old")

    def skill_path(self, name):
        return self.data_dir / name

    def skill_references(self, name):
        return self.references.get(name, {})

    def write(self, name, text):
        self.skill_path(name).write_text(text, encoding="utf-8")

    def verify(self):
        return {}


@pytest.fixture
def project(tmp_path):
    directory = tmp_path / "project"
    layout = directory / ".agents/skills"
    catalog = _Catalog(tmp_path / "catalog")
    args = (catalog, "codex", directory, [{"id": _FIRST}, {"id": _SECOND}], {"sources": []})
    return catalog, layout, args


def test_managed_upgrade_requires_confirmation_and_dry_run_writes_nothing(project):
    catalog, layout, args = project
    assert export_skills(*args)["new"] == 2
    before = (layout / _MANIFEST).read_bytes()
    catalog.write(_FIRST, "new")
    status = export_status(*args)
    assert status["entries"][0] == {"skill_id": _FIRST, "status": "upgradable"}
    with pytest.raises(ValueError, match="use --upgrade"):
        export_skills(*args)
    assert export_skills(*args, upgrade=True, dry_run=True)["updated"] == 1
    assert (layout / _MANIFEST).read_bytes() == before
    assert (layout / _FIRST / "SKILL.md").read_text() == "old"
    assert export_skills(*args, upgrade=True)["updated"] == 1
    assert (layout / _MANIFEST).read_bytes() != before
    assert (layout / _FIRST / "SKILL.md").read_text() == "new"
    assert export_skills(*args, upgrade=True)["updated"] == 0


def test_managed_user_edits_and_untracked_files_prevent_partial_upgrade(project):
    catalog, layout, args = project
    export_skills(*args)
    user_copy = layout / _SECOND / "SKILL.md"
    user_copy.write_text("personal version", encoding="utf-8")
    catalog.write(_FIRST, "new")
    assert export_status(*args)["entries"][1]["status"] == "modified"
    with pytest.raises(ValueError, match="modified"):
        export_skills(*args, upgrade=True)
    assert (layout / _FIRST / "SKILL.md").read_text() == "old"
    assert user_copy.read_text() == "personal version"


def test_identical_legacy_files_are_preserved_without_adoption(project):
    catalog, layout, args = project
    legacy = layout / _FIRST
    legacy.mkdir(parents=True)
    (legacy / "SKILL.md").write_text("old", encoding="utf-8")
    (legacy / "LICENSE").write_text("test license", encoding="utf-8")
    assert export_skills(*args)["entries"][0]["status"] == "legacy"
    assert _FIRST not in (layout / _MANIFEST).read_text()
    catalog.write(_FIRST, "new")
    with pytest.raises(ValueError, match="collision"):
        export_skills(*args, upgrade=True)
    assert (legacy / "SKILL.md").read_text() == "old"


def test_interrupted_upgrade_rolls_forward_using_verified_staged_bytes(project, monkeypatch):
    catalog, layout, args = project
    export_skills(*args)
    catalog.write(_FIRST, "new")
    catalog.write(_SECOND, "new")
    catalog.references[_FIRST] = {_REFERENCE: b"new example"}
    rename = Path.rename

    def interrupt_before_promotion(path, target):
        if path.parent.name == "next" and path.name == _FIRST:
            raise OSError("interrupted")
        return rename(path, target)

    with monkeypatch.context() as blocked:
        blocked.setattr(Path, "rename", interrupt_before_promotion)
        with pytest.raises(OSError, match="interrupted"):
            export_skills(*args, upgrade=True)
    pending = layout / _PENDING
    assert (pending / "previous" / _FIRST / "SKILL.md").read_text() == "old"
    assert (pending / "next" / _FIRST / "SKILL.md").read_text() == "new"
    assert (pending / "next" / _FIRST / _REFERENCE).read_bytes() == b"new example"
    assert export_status(*args)["pending_recovery"]
    assert export_skills(*args, upgrade=True, dry_run=True)["pending_recovery"]
    export_skills(*args, upgrade=True)
    assert not pending.exists()
    for slug in (_FIRST, _SECOND):
        assert (layout / slug / "SKILL.md").read_text() == "new"
    assert (layout / _FIRST / _REFERENCE).read_bytes() == b"new example"


@pytest.mark.parametrize("damage", ["edited", "missing", "extra", "file-link", "directory-link"])
def test_reference_changes_block_managed_upgrades(project, tmp_path, damage):
    catalog, layout, args = project
    export_skills(*args)
    catalog.references[_FIRST] = {_REFERENCE: b"new example"}
    export_skills(*args, upgrade=True)
    paths = json.loads((layout / _MANIFEST).read_bytes())["skills"][_FIRST]
    assert _REFERENCE in paths
    catalog.write(_SECOND, "new")

    reference = layout / _FIRST / _REFERENCE
    if damage == "edited":
        reference.write_bytes(b"user changes")
    elif damage == "missing":
        reference.unlink()
    elif damage == "extra":
        reference.with_name("notes.md").write_text("user notes", encoding="utf-8")
    elif damage == "file-link":
        target = tmp_path / reference.name
        reference.rename(target)
        reference.symlink_to(target)
    else:
        target = tmp_path / "references"
        reference.parent.rename(target)
        reference.parent.symlink_to(target, target_is_directory=True)

    catalog.references[_FIRST] = {_REFERENCE: b"new scientific reference"}
    receipt = (layout / _MANIFEST).read_bytes()
    assert export_status(*args)["entries"][0]["status"] == "modified"
    with pytest.raises(ValueError, match="modified"):
        export_skills(*args, upgrade=True)
    assert (layout / _MANIFEST).read_bytes() == receipt
    assert not (layout / _PENDING).exists()
    assert (layout / _SECOND / "SKILL.md").read_text() == "old"
    if damage == "edited":
        assert reference.read_bytes() == b"user changes"


@pytest.mark.parametrize(
    "name", ["references/../escape.md", "references/nested/other.md", "references/AGENTS.md"]
)
def test_managed_manifest_refuses_out_of_scope_reference_paths(project, name):
    _, layout, args = project
    export_skills(*args)
    path = layout / _MANIFEST
    record = json.loads(path.read_bytes())
    record["skills"][_FIRST][name] = "0" * 64
    path.write_text(json.dumps(record), encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid managed install manifest"):
        export_skills(*args, upgrade=True)
