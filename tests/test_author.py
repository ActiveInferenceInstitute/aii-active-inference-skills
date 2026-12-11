"""Check draft skill authoring without changing the installed catalog."""

import json

import pytest

from aii_skills.author import scaffold_skill


@pytest.fixture
def checkout(tmp_path):
    (tmp_path / "definitions").mkdir()
    (tmp_path / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
    return tmp_path


def _scaffold(checkout, **overrides):
    options = {
        "pack": "core",
        "skill_id": "aii-trial-route",
        "title": "Trial route",
        "category": "learn",
        "source": "https://github.com/ActiveInferenceInstitute/Start",
    }
    return scaffold_skill(checkout, **(options | overrides))


def test_dry_run_and_draft_creation(checkout):
    draft = checkout / "definitions/core/aii-trial-route"
    planned = _scaffold(checkout, dry_run=True)
    assert planned["draft"]
    assert not draft.parent.exists()
    written = _scaffold(checkout)
    manifest = json.loads((draft / "skill.json").read_text())
    assert manifest["draft"]
    assert manifest["id"] == written["id"]
    assert (draft / "workflow.md").read_text().startswith("# Trial route\n")


def test_cross_pack_conflict_protects_existing_authoring(checkout):
    _scaffold(checkout)
    draft = checkout / "definitions/core/aii-trial-route/workflow.md"
    original = draft.read_bytes()
    with pytest.raises(ValueError, match="already exists"):
        _scaffold(checkout, pack="another-pack")
    assert draft.read_bytes() == original


@pytest.mark.parametrize(
    "overrides",
    [
        {"skill_id": "../untrusted"},
        {"pack": "../elsewhere"},
        {"source": "http://github.com/unsafe"},
        {"source": "https://secret@github.com/untrusted"},
    ],
)
def test_invalid_authoring_inputs_do_not_create_files(checkout, overrides):
    with pytest.raises(ValueError):
        _scaffold(checkout, **overrides)
    assert list((checkout / "definitions").iterdir()) == []


def test_pack_symlink_is_rejected(checkout):
    other = checkout / "other"
    other.mkdir()
    (checkout / "definitions/core").symlink_to(other, target_is_directory=True)
    with pytest.raises(ValueError, match="symbolic link"):
        _scaffold(checkout)
    assert list(other.iterdir()) == []
