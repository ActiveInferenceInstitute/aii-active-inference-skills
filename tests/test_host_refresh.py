import hashlib
import json
import os
import subprocess

import pytest

from aii_skills.catalog import Catalog
from aii_skills.export import export_skills
from aii_skills.host_refresh import _publish_patch, plan_refresh
from aii_skills.intake import validate_sources

REPOSITORY = "ActiveInferenceInstitute/Active_Cardference"
SOURCE = "ActiveInferenceInstitute/aii-active-inference-skills"
SOURCE_URL = f"https://github.com/{SOURCE}"
OLD = "a" * 40
NEW = "b" * 40


def git(host, *args, patch=None):
    return subprocess.run(
        [
            "git",
            "-C",
            str(host),
            "-c",
            "core.hooksPath=/dev/null",
            "-c",
            "commit.gpgSign=false",
            *args,
        ],
        input=patch,
        check=True,
        capture_output=True,
        env={**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull},
    ).stdout


def commit(host):
    git(host, "add", ".")
    git(
        host,
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.test",
        "commit",
        "-qm",
        "Bundle",
    )
    return git(host, "rev-parse", "HEAD").decode().strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def read_json(path):
    return json.loads(path.read_bytes())


def fixture(tmp_path, kind, *, subset=False):
    catalog = Catalog()
    host = tmp_path / "checkout"
    host.mkdir()
    git(host, "init", "--quiet")
    git(host, "remote", "add", "origin", f"git@github.com:{REPOSITORY}.git")
    base = {"legacy": "docs", "wrapped": "", "explicit": "institute-skills"}[kind]
    parent = host / base
    root = parent / "skills"
    skills, selection = catalog.repository_bundle(REPOSITORY)
    if kind == "explicit":
        wanted = [skills[-1]["id"]]
        skills = catalog.selected([], wanted)
    if subset:
        single = next(skill for skill in skills if not skill["prerequisites"])
        skills = [single]
        selection = {
            **selection,
            "direct_skills": [single["id"]],
            "prerequisite_skills": [],
            "routes": [],
        }
    export_skills(catalog, "portable", parent, skills, validate_sources(catalog.data_dir))
    manifest_path = root / ".aii-skills-install.json"
    manifest = read_json(manifest_path)
    slug = skills[0]["id"]
    old_skill = root / slug / "SKILL.md"
    old_skill.write_bytes(old_skill.read_bytes() + b"\nOld, reviewed paragraph.\n")
    manifest["skills"][slug]["SKILL.md"] = digest(old_skill)
    omitted = root / slug / "references" / "retired.md"
    omitted.parent.mkdir(exist_ok=True)
    omitted.write_text("# Prior portable reference\n")
    manifest["skills"][slug]["references/retired.md"] = digest(omitted)
    write_json(manifest_path, manifest)

    extra_guides = {}
    if kind != "legacy":
        for path in ("README.md", "AGENTS.md", "references/README.md", "references/AGENTS.md"):
            guide = root / slug / path
            guide.write_text(f"# Local instruction for {path}\n")
            extra_guides[f"{slug}/{path}"] = digest(guide)
    if kind == "wrapped":
        receipt_path = root / "repository-selection.json"
        receipt = {
            "schema": "aii-host-skill-bundle/v1",
            "host_repository": REPOSITORY,
            "host_baseline": "c" * 40,
            "skills_source": {"repository": SOURCE, "commit": OLD},
            "selected_ids": sorted(manifest["skills"]),
            "selection": selection,
            "host_guides": extra_guides,
            "review_note": "Maintain repository context",
        }
    elif kind == "explicit":
        receipt_path = parent / "bundle-receipt.json"
        receipt = {
            "schema": "aii-private-supplement/v1",
            "source": {"repository": SOURCE_URL, "revision": OLD},
            "selected_skills": wanted,
            "resolved_skills": sorted(manifest["skills"]),
            "profile_qualification": "manual-public-procedure-selection",
            "run_ids": [],
            "managed_manifest_sha256": digest(manifest_path),
            "files": {
                f"{slug}/{name}": sha
                for slug, files in manifest["skills"].items()
                for name, sha in files.items()
            },
            "host_guides": extra_guides,
        }
    else:
        receipt_path = root / "repository-selection.json"
        receipt = {**selection, "catalog_revision": OLD}
    write_json(receipt_path, receipt)
    guide_path = (parent if kind == "explicit" else root) / "README.md"
    prefix = "skills/" if kind == "explicit" else ""
    label = {
        "legacy": f"Skills revision {OLD[:12]}",
        "wrapped": f"Catalog `{OLD[:12]}`",
        "explicit": "Reviewed source",
    }[kind]
    guide_path.write_text(
        f"# Host guide\n\n[{label}]({SOURCE_URL}/tree/{OLD})\n"
        f"[Original example {OLD[:12]}](https://example.test/revision)\n"
        f"[First procedure]({prefix}{slug}/SKILL.md)\n"
    )
    (root / "NOTICE").write_text("Host licensing notice remains in effect.\n")
    (root / "local-procedure").mkdir()
    (root / "local-procedure" / "SKILL.md").write_text("# Local skill\n")
    head = commit(host)
    (root / "local-procedure" / "untracked.txt").write_text("Leave this file here.\n")
    return catalog, host, root, receipt_path, guide_path, slug, head


def plan(catalog, host, root, head):
    return plan_refresh(catalog, host, root.relative_to(host).as_posix(), REPOSITORY, head, NEW)


@pytest.mark.parametrize("kind", ["legacy", "wrapped", "explicit"])
def test_refresh_preserves_layout_guides_and_local_skills(tmp_path, kind):
    catalog, host, root, receipt_path, guide_path, slug, head = fixture(tmp_path, kind)
    before = {file: file.read_bytes() for file in root.rglob("*") if file.is_file()}
    old_receipt = read_json(receipt_path)
    report, patch = plan(catalog, host, root, head)
    assert before == {file: file.read_bytes() for file in root.rglob("*") if file.is_file()}
    assert patch and report["host_commit"] == head
    assert report["catalog_commit"] == NEW
    assert git(host, "diff", "--cached") == b""
    git(host, "apply", "--index", "-p2", "-", patch=patch)

    manifest = read_json(root / ".aii-skills-install.json")
    receipt = read_json(receipt_path)
    label = {
        "legacy": f"Skills revision {NEW[:12]}",
        "wrapped": f"Catalog `{NEW[:12]}`",
        "explicit": "Reviewed source",
    }[kind]
    guide = guide_path.read_text()
    assert f"[{label}]({SOURCE_URL}/tree/{NEW})" in guide
    assert f"[Original example {OLD[:12]}](https://example.test/revision)" in guide
    assert (root / "NOTICE").read_bytes() == before[root / "NOTICE"]
    assert (root / "local-procedure" / "SKILL.md").read_bytes() == before[
        root / "local-procedure" / "SKILL.md"
    ]
    assert (root / "local-procedure" / "untracked.txt").read_text() == "Leave this file here.\n"
    assert (root / slug / "SKILL.md").read_bytes() == catalog.skill_path(slug).read_bytes()
    assert not (root / slug / "references" / "retired.md").exists()
    for name, checksum in old_receipt.get("host_guides", {}).items():
        assert receipt["host_guides"][name] == checksum == digest(root / name)
    if kind == "legacy":
        assert receipt["catalog_revision"] == NEW and "schema" not in receipt
    elif kind == "explicit":
        assert receipt["source"]["revision"] == NEW
        assert receipt["run_ids"] == []
        assert receipt["managed_manifest_sha256"] == digest(root / ".aii-skills-install.json")
        assert receipt["selected_skills"] == old_receipt["selected_skills"]
        assert all(digest(root / name) == checksum for name, checksum in receipt["files"].items())
    else:
        assert receipt["skills_source"]["commit"] == NEW
        assert receipt["review_note"] == old_receipt["review_note"]
        assert receipt["host_baseline"] == head
        assert receipt["selection"]["routes"] == catalog.repository_bundle(REPOSITORY)[1]["routes"]
    assert report["skill_ids"] == sorted(manifest["skills"])
    next_head = commit(host)
    unchanged, empty = plan(catalog, host, root, next_head)
    assert unchanged["changed_paths"] == [] and empty == b""


@pytest.mark.parametrize(
    ("problem", "message"),
    [
        ("managed edit", "differ from their prior inventory"),
        ("extra file", "differ from their prior inventory"),
        ("host guide edit", "differ from their prior inventory"),
        ("staged guide deletion", "index already contains changes"),
        ("manifest rewrite", "differs from the reviewed checkout"),
        ("transaction", "Recover the existing exporter transaction"),
    ],
)
def test_existing_ownership_fails_closed(tmp_path, problem, message):
    catalog, host, root, _, _, slug, head = fixture(tmp_path, "wrapped")
    if problem == "managed edit":
        (root / slug / "SKILL.md").write_text("Changed locally\n")
    elif problem == "extra file":
        (root / slug / "local.md").write_text("Host notes\n")
    elif problem == "host guide edit":
        (root / slug / "README.md").write_text("Revised host guide\n")
    elif problem == "staged guide deletion":
        relative = (root / slug / "README.md").relative_to(host).as_posix()
        git(host, "rm", "--cached", relative)
    elif problem == "manifest rewrite":
        manifest = root / ".aii-skills-install.json"
        manifest.write_bytes(manifest.read_bytes() + b"\n")
    else:
        (root / ".aii-skills-transaction").mkdir()
    before = git(host, "status", "--porcelain")
    with pytest.raises(ValueError, match=message):
        plan(catalog, host, root, head)
    assert git(host, "status", "--porcelain") == before


def test_new_skill_collision_blocked_then_adds_without_claiming_local_skill(tmp_path):
    catalog, host, root, _, guide, slug, head = fixture(tmp_path, "legacy", subset=True)
    new_skill = next(
        skill["id"] for skill in catalog.repository_bundle(REPOSITORY)[0] if skill["id"] != slug
    )
    collision = root / new_skill.swapcase()
    collision.symlink_to(root / "absent")
    with pytest.raises(ValueError, match="collides with a local path"):
        plan(catalog, host, root, head)
    assert collision.is_symlink()
    collision.unlink()
    _, patch = plan(catalog, host, root, head)
    git(host, "apply", "--index", "-p2", "-", patch=patch)
    assert f"]({new_skill}/SKILL.md)" in guide.read_text()
    assert (root / "local-procedure" / "untracked.txt").is_file()


@pytest.mark.parametrize(
    "bundle", ["../skills", "docs/../skills", "/skills", ".git/skills", "docs//skills"]
)
def test_traversal_and_git_metadata_paths_are_rejected(tmp_path, bundle):
    host = tmp_path / "checkout"
    host.mkdir()
    git(host, "init", "--quiet")
    git(host, "remote", "add", "origin", f"https://github.com/{REPOSITORY}.git")
    (host / ".gitignore").touch()
    head = commit(host)
    with pytest.raises(ValueError, match="Invalid checkout-relative bundle path"):
        plan_refresh(Catalog(), host, bundle, REPOSITORY, head, NEW)


def test_patch_conflicts_and_publication_failure_are_recoverable(tmp_path, monkeypatch):
    catalog, host, root, _, _, slug, head = fixture(tmp_path, "legacy")
    _, patch = plan(catalog, host, root, head)
    managed = root / slug / "SKILL.md"
    prior = managed.read_bytes()
    managed.write_bytes(prior + b"\nEdit after the patch was planned.\n")
    with pytest.raises(subprocess.CalledProcessError):
        git(host, "apply", "--check", "--index", "-p2", "-", patch=patch)
    assert git(host, "diff", "--cached") == b""
    managed.write_bytes(prior)
    destination = tmp_path / "upgrade.patch"
    with pytest.raises(ValueError, match="outside both checkouts"):
        _publish_patch(host / "patch", patch, (host,))
    with monkeypatch.context() as transient:

        def interrupted(*args):
            raise OSError("interrupted")

        transient.setattr("aii_skills.host_refresh.os.link", interrupted)
        with pytest.raises(OSError, match="interrupted"):
            _publish_patch(destination, patch, (host,))
    assert not destination.exists() and not list(tmp_path.glob(".aii-host-refresh-*"))
    _publish_patch(destination, patch, (host,))
    with pytest.raises(FileExistsError):
        _publish_patch(destination, b"unexpected", (host,))
    assert destination.read_bytes() == patch
    assert git(host, "diff", "--cached") == b""
