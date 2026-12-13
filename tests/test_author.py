"""Check draft skill authoring without changing the installed catalog."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from aii_skills.author import scaffold_skill
from aii_skills.catalog import Catalog
from aii_skills.export import export_skills
from aii_skills.intake import validate_sources

ROOT = Path(__file__).resolve().parents[1]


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
    assert planned["paths"] == written["paths"]
    assert {Path(name).relative_to(draft).as_posix() for name in written["paths"]} == {
        "skill.json",
        "workflow.md",
        "README.md",
        "AGENTS.md",
        "references/worked-example.md",
        "references/README.md",
        "references/AGENTS.md",
    }
    assert all(Path(name).is_file() for name in written["paths"])
    manifest = json.loads((draft / "skill.json").read_text())
    assert manifest["draft"]
    assert manifest["id"] == written["id"]
    assert (draft / "workflow.md").read_text().startswith("# Trial route\n")
    assert "(references/worked-example.md)" in (draft / "workflow.md").read_text()


def test_reviewed_draft_generates_a_portable_reference(tmp_path):
    checkout = tmp_path / "source"
    shutil.copytree(
        ROOT,
        checkout,
        ignore=shutil.ignore_patterns(
            ".git", ".venv", ".pytest_cache", ".ruff_cache", ".mypy_cache", "__pycache__", "dist"
        ),
    )
    draft = _scaffold(
        checkout,
        source=(
            "https://github.com/ActiveInferenceInstitute/Start/blob/"
            "01c1af532416a4519daa5186b1f609bdba87f33e/docs/guides/gaussian_perception_lab.md"
        ),
    )
    manifest = Path(draft["paths"][0])
    skill = json.loads(manifest.read_text(encoding="utf-8"))
    del skill["draft"]
    manifest.write_text(json.dumps(skill), encoding="utf-8")
    subprocess.run(
        [sys.executable, "scripts/build_catalog.py"],
        cwd=checkout,
        check=True,
        capture_output=True,
        text=True,
    )
    catalog = Catalog(checkout / "src/aii_skills/data")
    project = tmp_path / "project"
    export_skills(
        catalog,
        "portable",
        project,
        catalog.selected([], [skill["id"]]),
        validate_sources(catalog.data_dir),
    )
    installed = project / "skills" / skill["id"]
    assert "(references/worked-example.md)" in (installed / "SKILL.md").read_text()
    example = (manifest.parent / "references/worked-example.md").read_bytes()
    assert (installed / "references/worked-example.md").read_bytes() == example
    assert {path.name for path in (installed / "references").iterdir()} == {"worked-example.md"}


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
