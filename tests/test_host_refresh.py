import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from aii_skills import cli, export
from aii_skills.catalog import Catalog
from aii_skills.export import export_skills, export_status
from aii_skills.host_refresh import _git, _publish_patch, plan_refresh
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
        env={
            **{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
        },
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


def explicit_receipt(root, wanted, guides):
    manifest_path = root / ".aii-skills-install.json"
    skills = read_json(manifest_path)["skills"]
    return {
        "schema": "aii-private-supplement/v1",
        "source": {"repository": SOURCE_URL, "revision": OLD},
        "selected_skills": wanted,
        "resolved_skills": sorted(skills),
        "profile_qualification": "manual-public-procedure-selection",
        "run_ids": [],
        "managed_manifest_sha256": digest(manifest_path),
        "files": {
            f"{slug}/{name}": sha for slug, files in skills.items() for name, sha in files.items()
        },
        "host_guides": guides,
    }


def fixture(
    tmp_path,
    kind,
    *,
    subset=False,
    repository=REPOSITORY,
    new_route_skill=None,
    catalog=None,
    managed_evidence=False,
):
    legacy_payload = catalog is None
    if catalog is None:
        catalog = Catalog()
    host = tmp_path / "checkout"
    host.mkdir()
    git(host, "init", "--quiet")
    git(host, "config", "core.autocrlf", "false")
    git(host, "remote", "add", "origin", f"git@github.com:{repository}.git")
    base = {"legacy": "docs", "wrapped": "", "explicit": "institute-skills"}[kind]
    parent = host / base
    root = parent / "skills"
    skills, selection = catalog.repository_bundle(repository)
    if new_route_skill:
        skills = [skill for skill in skills if skill["id"] != new_route_skill]
        selection = {
            **selection,
            "direct_skills": [
                slug for slug in selection["direct_skills"] if slug != new_route_skill
            ],
            "routes": [
                {
                    **route,
                    "qualification": "reference",
                    "run_ids": [],
                    "skills": [slug for slug in route["skills"] if slug != new_route_skill],
                }
                if new_route_skill in route["skills"]
                else route
                for route in selection["routes"]
            ],
        }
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
    installed = export_skills(
        catalog,
        "portable",
        parent,
        skills,
        validate_sources(catalog.data_dir),
        selection=selection if managed_evidence else None,
    )
    selection = installed.get("repository_selection", selection)
    manifest_path = root / ".aii-skills-install.json"
    manifest = read_json(manifest_path)
    slug = skills[0]["id"]
    if legacy_payload:
        run_ids = {run_id for route in selection["routes"] for run_id in route["run_ids"]}
        qualified = {run["skill_id"] for run in catalog.runs if run["id"] in run_ids}
        slug = next((skill["id"] for skill in skills if skill["id"] not in qualified), slug)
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
            "host_repository": repository,
            "host_baseline": "c" * 40,
            "skills_source": {"repository": SOURCE, "commit": OLD},
            "selected_ids": sorted(manifest["skills"]),
            "selection": selection,
            "host_guides": extra_guides,
            "review_note": "Maintain repository context",
        }
    elif kind == "explicit":
        receipt_path = parent / "bundle-receipt.json"
        receipt = explicit_receipt(root, wanted, extra_guides)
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


def test_git_invocations_are_bounded_and_isolated(tmp_path, monkeypatch):
    seen = {}

    def timeout(*args, **kwargs):
        seen.update(kwargs)
        raise subprocess.TimeoutExpired(args[0], kwargs["timeout"])

    monkeypatch.setattr(subprocess, "run", timeout)
    with pytest.raises(ValueError, match="timed out"):
        _git(tmp_path, "ls-tree")
    assert isinstance(seen["timeout"], (int, float)) and seen["timeout"] > 0
    assert seen["stdin"] is subprocess.DEVNULL
    assert seen["env"]["GIT_ALLOW_PROTOCOL"] == ""
    assert seen["env"]["GIT_NO_LAZY_FETCH"] == "1"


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


def declare_host_pins(host, root, receipt):
    validator = host / "check.py"
    validator.write_text(
        f'SELECTION_SHA256 = "{digest(receipt)}"\n'
        f'INSTALL_SHA256 = "{digest(root / ".aii-skills-install.json")}"\n'
        'raise RuntimeError("The planner must never execute this program.")\n'
    )
    config = root / "refresh-pins.json"
    write_json(
        config,
        {
            "schema": "aii-host-pins/v1",
            "path": "check.py",
            "format": "python-constants",
            "fields": {"manifest": "INSTALL_SHA256", "receipt": "SELECTION_SHA256"},
            "command": ["python", "check.py"],
        },
    )
    return config, validator


def pinned_fixture(tmp_path):
    catalog, host, root, receipt, _guide, _slug, _ = fixture(tmp_path, "wrapped")
    config, validator = declare_host_pins(host, root, receipt)
    return catalog, host, root, receipt, config, validator


def test_reviewed_host_pins(tmp_path):
    catalog, host, root, receipt, _config, validator = pinned_fixture(tmp_path)
    validator.chmod(0o755)
    head = commit(host)
    old = digest(receipt)
    (host / "notes.md").write_text("Local note")
    report, patch = plan(catalog, host, root, head)
    assert report["host_pins"]["command"] == ["python", "check.py"]
    pair = report["host_pins"]["pins"]["receipt"]
    assert old == pair["previous"] == digest(receipt) and old != pair["candidate"]
    assert "check.py" in report["changed_paths"] and pair["candidate"] not in validator.read_text()
    git(host, "apply", "--index", "-p2", "-", patch=patch)
    assert b"100755" in patch
    assert validator.stat().st_mode & 0o111
    assert digest(receipt) == pair["candidate"] and digest(receipt) in validator.read_text()
    assert digest(root / ".aii-skills-install.json") in validator.read_text()
    assert (host / "notes.md").read_text() == "Local note"
    _, patch = plan(catalog, host, root, commit(host))
    assert not patch


def test_stale_or_undeclared_pin(tmp_path):
    catalog, host, root, receipt, config, validator = pinned_fixture(tmp_path)
    validator.write_text(validator.read_text().replace(digest(receipt), "0" * 64))
    with pytest.raises(ValueError, match="stale"):
        plan(catalog, host, root, commit(host))
    config.unlink()
    report, _ = plan(catalog, host, root, commit(host))
    assert report["host_pins"] == {"status": "undeclared"}
    assert "check.py" not in report["changed_paths"]


@pytest.mark.parametrize("fmt", ["json-fields", "python-constants"])
def test_pin_replacement_must_update_the_effective_top_level_field(tmp_path, fmt):
    catalog, host, root, receipt, config, validator = pinned_fixture(tmp_path)
    old = digest(receipt)
    if fmt == "json-fields":
        source = f'{{"\\u0064igest":"{old}","example":{{"digest":"{old}"}}}}\n'
        field = "digest"
    else:
        source = f'PIN = ("{old}")\nEXAMPLE = """\nPIN = "{old}"\n"""\n'
        field = "PIN"
    write_json(config, {**read_json(config), "format": fmt, "fields": {"receipt": field}})
    validator.write_text(source)
    head = commit(host)
    with pytest.raises(ValueError, match="top-level field"):
        plan(catalog, host, root, head)
    assert validator.read_text() == source
    assert git(host, "diff", "--cached") == b""


def reader_table(root, data):
    selection = data.get("selection", data)
    lines = ["| Skill | Observable output | Role |", "| --- | --- | --- |"]
    for name in sorted(selection["direct_skills"] + selection["prerequisite_skills"]):
        skill = (root / name / "SKILL.md").read_text()
        title = next(line[2:] for line in skill.splitlines() if line.startswith("# "))
        output = skill.split("## Expected outputs\n\n- ")[1].splitlines()[0]
        role = "Task skill" if name in selection["direct_skills"] else "Prerequisite"
        lines.append(f"| [{title}]({name}/SKILL.md) | {output} | {role} |")
    return lines


def without_card_replay(catalog, directory):
    shutil.copytree(catalog.data_dir, directory)
    routes_path = directory / "routes.json"
    routes = read_json(routes_path)
    first = next(row for row in routes["routes"] if row["id"] == "cardference-kuhn-replay")
    first["evidence"].remove("card-replay")
    write_json(routes_path, routes)
    runs_path = directory / "runs.json"
    runs = read_json(runs_path)
    runs["runs"] = [run for run in runs["runs"] if run["id"] != "card-replay"]
    write_json(runs_path, runs)
    return Catalog(directory)


def test_unrelated_upgrade_preserves_the_original_receipts_replay(tmp_path):
    candidate = Catalog()
    old_data = tmp_path / "old-catalog"
    shutil.copytree(candidate.data_dir, old_data)
    slug = candidate.show("cardference-kuhn-replay")["runs"][0]["skill_id"]
    relative = "references/cardference.md"
    reference = old_data / "skills" / slug / relative
    reference.write_bytes(reference.read_bytes() + b"\nEarlier review.\n")
    skills_path = old_data / "skills.json"
    metadata = read_json(skills_path)
    skill = next(item for item in metadata["skills"] if item["id"] == slug)
    skill["reference_sha256"][relative] = digest(reference)
    write_json(skills_path, metadata)
    previous, host, root, receipt, _, _, _ = fixture(tmp_path, "legacy", catalog=Catalog(old_data))
    manifest_path = root / ".aii-skills-install.json"
    manifest = read_json(manifest_path)
    other = "aii-reproduce-artifact"
    workflow = root / other / "SKILL.md"
    workflow.write_bytes(workflow.read_bytes() + b"\nPrevious instructions.\n")
    manifest["skills"][other]["SKILL.md"] = digest(workflow)
    write_json(manifest_path, manifest)
    prior = read_json(receipt)
    commit(host)

    intermediate = without_card_replay(previous, tmp_path / "intermediate")
    skills, selection = intermediate.repository_bundle(REPOSITORY)
    args = intermediate, "portable", root.parent, skills, validate_sources(intermediate.data_dir)
    report = export_skills(*args, upgrade=True, selection=selection)
    assert report["updated"] == 1
    assert workflow.read_bytes() == intermediate.skill_path(other).read_bytes()
    assert "evidence" not in read_json(manifest_path)
    assert read_json(receipt) == prior

    skills, selection = candidate.repository_bundle(REPOSITORY)
    args = candidate, "portable", root.parent, skills, validate_sources(candidate.data_dir)
    state = export_status(*args, selection=selection)
    assert {"skill_id": slug, "status": "host-refresh"} in state["entries"]
    assert state["updated"] == 0
    with pytest.raises(ValueError, match="host-refresh"):
        export_skills(*args, upgrade=True, selection=selection)
    # Explicit skills and packs do not pass a selection. Neither may erase the same history.
    manual = candidate, "portable", root.parent, candidate.selected([], [slug]), args[-1]
    assert {"skill_id": slug, "status": "host-refresh"} in export_status(*manual)["entries"]
    with pytest.raises(ValueError, match="host-refresh"):
        export_skills(*manual, upgrade=True)
    head = commit(host)
    _, patch = plan(candidate, host, root, head)
    git(host, "apply", "--index", "-p2", "-", patch=patch)
    result = read_json(receipt)
    assert result["routes"][0]["qualification"] == "reference"
    assert result["routes"][0]["run_ids"] == []
    assert result["legacy_evidence"]["card-replay"]["route"] == prior["routes"][0]
    assert (root / slug / relative).read_bytes() == candidate.skill_references(slug)[relative]


@pytest.mark.parametrize(
    "case",
    [
        "pinned",
        "unavailable",
        "reassigned",
        "reassigned-current",
        "reassigned-exported",
        "reassigned-unavailable",
        "outside",
        "missing",
    ],
)
def test_legacy_upgrade_respects_coverage_within_a_multi_skill_route(tmp_path, case):
    repo = "ActiveInferenceInstitute/gnn-router"
    source = tmp_path / "source"
    data = source / "src/aii_skills/data"
    shutil.copytree(Catalog().data_dir, data)
    git(source, "init", "--quiet")
    revision = commit(source)
    catalog, host, root, receipt, _, _, _ = fixture(
        tmp_path, "legacy", repository=repo, catalog=Catalog(data)
    )
    prior = read_json(receipt)
    run_id = "gnn-router-thermometer-controls"
    route = next(row for row in prior["routes"] if run_id in row["run_ids"])
    unavailable = case in {"unavailable", "reassigned-unavailable"}
    prior["catalog_revision"] = OLD if unavailable else revision
    if case in {"outside", "missing"}:
        route["run_ids"] = ["card-replay" if case == "outside" else "retired"]
    write_json(receipt, prior)
    other = "aii-reproduce-artifact"
    if case.startswith("reassigned"):
        runs = read_json(data / "runs.json")
        run = next(row for row in runs["runs"] if row["id"] == run_id)
        old_owner, run["skill_id"] = run["skill_id"], other
        if case == "reassigned":
            other = old_owner
        write_json(data / "runs.json", runs)
        catalog = Catalog(data)
    assert other in route["skills"]
    workflow = root / other / "SKILL.md"
    manifest_path = root / ".aii-skills-install.json"
    manifest = read_json(manifest_path)
    if case != "reassigned-unavailable":
        workflow.write_bytes(workflow.read_bytes() + b"\nPrevious instructions.\n")
        manifest["skills"][other]["SKILL.md"] = digest(workflow)
        write_json(manifest_path, manifest)
    skills, selection = catalog.repository_bundle(repo)
    args = catalog, "portable", root.parent, skills, validate_sources(catalog.data_dir)
    status = export_status(*args, selection=selection)
    if case in {"pinned", "reassigned-current", "reassigned-exported"}:
        assert {"skill_id": other, "status": "upgradable"} in status["entries"]
        if case != "reassigned-current":
            assert export_skills(*args, upgrade=True, selection=selection)["updated"] == 1
            assert workflow.read_bytes() == catalog.skill_path(other).read_bytes()
    elif case == "reassigned-unavailable":
        assert {entry["status"] for entry in status["entries"]} == {"unchanged"}
    else:
        assert {"skill_id": other, "status": "host-refresh"} in status["entries"]
        with pytest.raises(ValueError, match="host-refresh"):
            export_skills(*args, upgrade=True, selection=selection)
        assert digest(workflow) == manifest["skills"][other]["SKILL.md"]
    assert read_json(receipt) == prior
    assert "evidence" not in read_json(manifest_path)
    if case.startswith("reassigned"):
        head = commit(host)
        payload = workflow.read_bytes()
        report, patch = plan_refresh(
            catalog, host, root.relative_to(host).as_posix(), repo, head, commit(source)
        )
        if case == "reassigned-unavailable":
            assert set(report["changed_paths"]) == {
                receipt.relative_to(host).as_posix(),
                (root / "README.md").relative_to(host).as_posix(),
            }
        assert workflow.read_bytes() == payload
        assert read_json(receipt) == prior
        assert git(host, "diff", "--cached") == b""
        git(host, "apply", "--index", "-p2", "-", patch=patch)
        selection = read_json(receipt)
        assert selection["legacy_evidence"][run_id] == {
            "host_commit": head,
            "catalog_revision": prior["catalog_revision"],
            "route": route,
        }
        assert all(run_id not in row["run_ids"] for row in selection["routes"])
        updated_route = next(
            row for row in selection["routes"] if row["route_id"] == route["route_id"]
        )
        assert updated_route["qualification"] == "reference"
        assert workflow.read_bytes() == catalog.skill_path(other).read_bytes()
        assert "evidence" not in read_json(manifest_path)


_SHARED_REPO = "ActiveInferenceInstitute/gnn-router"
_SHARED_RUN = "gnn-router-thermometer-controls"
_OTHER_SKILL = "aii-reproduce-artifact"


def shared_legacy_bundle(tmp_path, extra_skills):
    source = tmp_path / "source"
    data = source / "src/aii_skills/data"
    shutil.copytree(Catalog().data_dir, data)
    git(source, "init", "--quiet")
    routes_path = data / "routes.json"
    routes = read_json(routes_path)
    multi = next(row for row in routes["routes"] if _SHARED_RUN in row["evidence"])
    routes["routes"].append(
        {
            **multi,
            "id": "shared-thermometer-check",
            "skills": ["aii-check-gnn-belief-routing", *extra_skills],
        }
    )
    write_json(routes_path, routes)
    revision = commit(source)
    catalog, host, root, receipt, _, _, head = fixture(
        tmp_path, "legacy", repository=_SHARED_REPO, catalog=Catalog(data)
    )
    return catalog, source, host, root, receipt, head, revision


def prior_other_workflow(root, slug=_OTHER_SKILL):
    workflow = root / slug / "SKILL.md"
    manifest_path = root / ".aii-skills-install.json"
    manifest = read_json(manifest_path)
    workflow.write_bytes(workflow.read_bytes() + b"\nPrevious instructions.\n")
    manifest["skills"][slug]["SKILL.md"] = digest(workflow)
    write_json(manifest_path, manifest)
    return workflow, manifest_path


@pytest.mark.parametrize(
    "extra_skills", [[], ["aii-trace-research-claim"]], ids=["singleton", "overlapping-multi"]
)
def test_shared_legacy_run_keeps_owner_when_prior_route_intersection_is_exact(
    tmp_path, extra_skills
):
    catalog, _, host, root, receipt, head, revision = shared_legacy_bundle(tmp_path, extra_skills)
    prior = read_json(receipt)
    assert prior["catalog_revision"] == OLD
    qualified = {route["route_id"] for route in prior["routes"] if _SHARED_RUN in route["run_ids"]}
    assert qualified == {"gnn-router-weighted-beliefs", "shared-thermometer-check"}

    report, patch = plan_refresh(
        catalog, host, root.relative_to(host).as_posix(), _SHARED_REPO, head, revision
    )
    assert set(report["changed_paths"]) == {
        receipt.relative_to(host).as_posix(),
        (root / "README.md").relative_to(host).as_posix(),
    }
    git(host, "apply", "--index", "-p2", "-", patch=patch)
    assert read_json(receipt) == {**prior, "catalog_revision": revision}


@pytest.mark.parametrize("case", ["removed", "unrouted", "ambiguous"])
def test_retired_shared_run_preserves_all_routes_and_blocks_later_reuse(tmp_path, case):
    extra = _OTHER_SKILL if case == "ambiguous" else "aii-trace-research-claim"
    catalog, source, host, root, receipt, head, revision = shared_legacy_bundle(tmp_path, [extra])
    prior = read_json(receipt)
    original_routes = [route for route in prior["routes"] if _SHARED_RUN in route["run_ids"]]
    data = catalog.data_dir
    routes_path, runs_path = data / "routes.json", data / "runs.json"
    routes, runs = read_json(routes_path), read_json(runs_path)
    profiles = [route for route in routes["routes"] if _SHARED_RUN in route["evidence"]]
    run = next(run for run in runs["runs"] if run["id"] == _SHARED_RUN)
    if case != "ambiguous":
        prior_other_workflow(root)
        head = commit(host)
        for profile in profiles:
            profile["evidence"].remove(_SHARED_RUN)
        write_json(routes_path, routes)
        if case == "removed":
            write_json(runs_path, {**runs, "runs": [row for row in runs["runs"] if row != run]})
        revision = commit(source)

    def refresh(head, revision):
        current = Catalog(data)
        _, patch = plan_refresh(
            current, host, root.relative_to(host).as_posix(), _SHARED_REPO, head, revision
        )
        git(host, "apply", "--index", "-p2", "-", patch=patch)
        return read_json(receipt)

    retired = {"host_commit": head, "catalog_revision": OLD, "routes": original_routes}
    first = refresh(head, revision)
    assert first["legacy_evidence"] == {_SHARED_RUN: retired}
    assert all(_SHARED_RUN not in route["run_ids"] for route in first["routes"])

    run["skill_id"] = _OTHER_SKILL
    for profile in profiles:
        profile["evidence"] = (
            [_SHARED_RUN] if profile["id"] == "gnn-router-weighted-beliefs" else []
        )
    write_json(runs_path, runs)
    write_json(routes_path, routes)
    later = refresh(commit(host), commit(source))
    assert later["legacy_evidence"] == first["legacy_evidence"]
    assert all(_SHARED_RUN not in route["run_ids"] for route in later["routes"])

    if case == "ambiguous":
        later["legacy_evidence"][_SHARED_RUN]["routes"] = [original_routes[0]] * 2
        write_json(receipt, later)
        with pytest.raises(ValueError, match="Invalid retired legacy route"):
            export_status(
                Catalog(data),
                "portable",
                root.parent,
                catalog.selected([], [_OTHER_SKILL]),
                validate_sources(data),
            )


def test_direct_upgrade_preserves_declared_manifest_pin(tmp_path):
    catalog, _, host, root, receipt, _, _ = shared_legacy_bundle(
        tmp_path, ["aii-trace-research-claim"]
    )
    workflow, manifest = prior_other_workflow(root)
    config, validator = declare_host_pins(host, root, receipt)
    args = (
        catalog,
        "portable",
        root.parent,
        catalog.selected([], [_OTHER_SKILL]),
        validate_sources(catalog.data_dir),
    )
    before = {p: p.read_bytes() for p in (workflow, manifest, validator, receipt)}
    assert {"skill_id": _OTHER_SKILL, "status": "host-refresh"} in export_status(*args)["entries"]
    for dry_run in (True, False):
        with pytest.raises(ValueError, match="host-refresh.*manifest pin"):
            export_skills(*args, upgrade=True, dry_run=dry_run)
    assert all(path.read_bytes() == content for path, content in before.items())
    assert not (root / ".aii-skills-transaction").exists()

    # A receipt-only declaration does not pin the installation manifest.
    pins = read_json(config)
    del pins["fields"]["manifest"]
    write_json(config, pins)
    export_skills(*args, upgrade=True)
    assert manifest.read_bytes() != before[manifest]
    assert workflow.read_bytes() == catalog.skill_path(_OTHER_SKILL).read_bytes()
    assert receipt.read_bytes() == before[receipt]


@pytest.mark.parametrize(
    "interruption",
    [
        "first-install",
        "second-backup",
        "malformed-route",
        "manifest-pin",
        "pin-at-backup",
        "pin-at-commit",
    ],
)
def test_recovery_honors_ownership_between_skill_writes(tmp_path, monkeypatch, interruption):
    second = "aii-trace-research-claim"
    catalog, _, host, root, receipt, _, _ = shared_legacy_bundle(tmp_path, [second])
    first, manifest = prior_other_workflow(root)
    protected, _ = prior_other_workflow(root, second)
    old = protected.read_bytes()
    baseline = manifest.read_bytes()
    original = receipt.read_bytes()
    restricted = read_json(receipt)
    restricted["routes"] = [
        route for route in restricted["routes"] if route["route_id"] == "shared-thermometer-check"
    ]
    args = (
        catalog,
        "portable",
        root.parent,
        catalog.selected([], [_OTHER_SKILL, second]),
        validate_sources(catalog.data_dir),
    )
    rename, replace, load = Path.rename, Path.replace, export._read_json
    phase = None

    def read_receipt(path):
        value = load(path)
        if path == receipt and phase == interruption:
            declare_host_pins(host, root, receipt)
        return value

    def install(path, target):
        nonlocal phase
        result = rename(path, target)
        if target == first.parent:
            if interruption == "manifest-pin":
                declare_host_pins(host, root, receipt)
            elif interruption == "first-install":
                write_json(receipt, restricted)
        if target == protected.parent:
            phase = "pin-at-commit"
        return result

    def back_up(path, target):
        nonlocal phase
        result = replace(path, target)
        if path == protected.parent:
            phase = "pin-at-backup"
            if interruption == "second-backup":
                write_json(receipt, restricted)
            elif interruption == "malformed-route":
                write_json(receipt, {**restricted, "routes": [{}]})
        return result

    with monkeypatch.context() as changed:
        changed.setattr(Path, "rename", install)
        changed.setattr(Path, "replace", back_up)
        changed.setattr(export, "_read_json", read_receipt)
        error = (
            "Invalid public receipt routes" if interruption == "malformed-route" else "host-refresh"
        )
        with pytest.raises(ValueError, match=error):
            export_skills(*args, upgrade=True)
    assert first.read_bytes() == catalog.skill_path(_OTHER_SKILL).read_bytes()
    expected = catalog.skill_path(second).read_bytes() if interruption == "pin-at-commit" else old
    assert protected.read_bytes() == expected
    assert manifest.read_bytes() == baseline
    if interruption in {"manifest-pin", "pin-at-backup", "pin-at-commit"}:
        (root / "refresh-pins.json").unlink()
    else:
        receipt.write_bytes(original)
    assert export_status(*args)["pending_recovery"]
    export_skills(*args, upgrade=True)
    assert protected.read_bytes() == catalog.skill_path(second).read_bytes()
    assert not export_status(*args)["pending_recovery"]


@pytest.mark.parametrize("receipt_change", ["before-resume", "before-handoff"])
def test_pending_upgrade_rechecks_changed_public_receipt(tmp_path, monkeypatch, receipt_change):
    catalog, _, _, root, receipt, _, _ = shared_legacy_bundle(
        tmp_path, ["aii-trace-research-claim"]
    )
    workflow, manifest = prior_other_workflow(root)
    payload_before, manifest_before = workflow.read_bytes(), manifest.read_bytes()
    original_receipt = receipt.read_bytes()
    restricted = read_json(receipt)
    restricted["routes"] = [
        route for route in restricted["routes"] if route["route_id"] != "shared-thermometer-check"
    ]
    args = (
        catalog,
        "portable",
        root.parent,
        catalog.selected([], [_OTHER_SKILL]),
        validate_sources(catalog.data_dir),
    )

    replace = Path.replace

    def interrupt_upgrade(path, target):
        if path == workflow.parent:
            raise OSError("staged before replacement")
        return replace(path, target)

    with monkeypatch.context() as blocked:
        blocked.setattr(Path, "replace", interrupt_upgrade)
        with pytest.raises(OSError, match="staged before replacement"):
            export_skills(*args, upgrade=True)

    pending = root / ".aii-skills-transaction"
    journal = (pending / "journal.json").read_bytes()
    assert workflow.read_bytes() == payload_before
    if receipt_change == "before-resume":
        write_json(receipt, restricted)
    else:
        rename = Path.rename

        def restore_before_manifest(path, target):
            renamed = rename(path, target)
            if target == workflow.parent:
                write_json(receipt, restricted)
            return renamed

        with monkeypatch.context() as changed:
            changed.setattr(Path, "rename", restore_before_manifest)
            with pytest.raises(ValueError, match=f"host-refresh.*{_OTHER_SKILL}"):
                export_skills(*args, upgrade=True)
        assert (pending / "previous" / _OTHER_SKILL / "SKILL.md").read_bytes() == payload_before

    # Retrying never writes under the now-protected receipt, even after a partial installation.
    before_retry = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    with pytest.raises(ValueError, match=f"host-refresh.*{_OTHER_SKILL}"):
        export_skills(*args, upgrade=True)
    assert {path: path.read_bytes() for path in root.rglob("*") if path.is_file()} == before_retry
    assert manifest.read_bytes() == manifest_before
    assert (pending / "journal.json").read_bytes() == journal

    receipt.write_bytes(original_receipt)
    export_skills(*args, upgrade=True)
    assert not pending.exists()
    assert workflow.read_bytes() == catalog.skill_path(_OTHER_SKILL).read_bytes()
    assert receipt.read_bytes() == original_receipt


@pytest.mark.parametrize("changed_addition", [False, True], ids=["matching", "changed"])
def test_refresh_reconciles_a_committed_export_addition(tmp_path, capsys, changed_addition):
    added = "aii-reproduce-artifact"
    prior_catalog = Catalog()
    _, host, root, receipt, guide, _, _ = fixture(
        tmp_path, "legacy", catalog=prior_catalog, new_route_skill=added
    )
    old_receipt = receipt.read_bytes()
    manifest = root / ".aii-skills-install.json"
    assert added not in read_json(manifest)["skills"]
    args = [
        "export",
        "--target",
        "portable",
        "--out",
        str(root.parent),
        "--repository",
        REPOSITORY,
        "--upgrade",
        "--json",
    ]
    assert cli.main(args) == 0
    exported = json.loads(capsys.readouterr().out)
    assert [row["skill_id"] for row in exported["entries"] if row["status"] == "new"] == [added]
    assert not any(row["run_ids"] for row in exported["repository_selection"]["routes"])
    assert receipt.read_bytes() == old_receipt
    assert "evidence" not in read_json(manifest)
    head = commit(host)

    run = prior_catalog.show("cardference-kuhn-replay")["runs"][0]
    slug = run["skill_id"]
    relative = "references/cardference.md"
    data = tmp_path / "next-catalog"
    shutil.copytree(prior_catalog.data_dir, data)
    metadata = read_json(data / "skills.json")
    changed = {slug: relative}
    if changed_addition:
        changed[added] = "references/step-by-step.md"
    for skill_id, name in changed.items():
        file = data / "skills" / skill_id / name
        file.write_bytes(file.read_bytes() + b"\nRevised reference.\n")
        skill = next(row for row in metadata["skills"] if row["id"] == skill_id)
        skill["reference_sha256"][name] = digest(file)
    write_json(data / "skills.json", metadata)
    candidate = Catalog(data)
    skills, selection = candidate.repository_bundle(REPOSITORY)
    sources = validate_sources(data)

    before = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    with pytest.raises(ValueError, match="host-refresh"):
        export_skills(
            candidate, "portable", root.parent, skills, sources, upgrade=True, selection=selection
        )
    if changed_addition:
        with pytest.raises(ValueError, match=f"outside the public receipt separately: {added}"):
            plan(candidate, host, root, head)
    else:
        report, patch = plan(candidate, host, root, head)
        assert {host / path for path in report["changed_paths"]} == {
            manifest,
            receipt,
            guide,
            root / slug / relative,
        }
    assert before == {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    assert git(host, "diff", "--cached") == b""
    if changed_addition:
        return

    git(host, "apply", "--index", "-p2", "-", patch=patch)
    result = read_json(receipt)
    prior_route = next(
        row for row in json.loads(old_receipt)["routes"] if run["id"] in row["run_ids"]
    )
    assert result["legacy_evidence"][run["id"]] == {
        "catalog_revision": OLD,
        "host_commit": head,
        "route": prior_route,
    }
    assert all(
        not row["run_ids"] and row["qualification"] == "reference" for row in result["routes"]
    )
    assert added in result["direct_skills"]
    assert "evidence" not in read_json(manifest)
    assert (root / slug / relative).read_bytes() == candidate.skill_references(slug)[relative]
    assert f"]({added}/SKILL.md)" in guide.read_text()


def test_changed_payload_with_intact_host_guides_requires_host_refresh(tmp_path):
    catalog, host, root, receipt, _, slug, head = fixture(tmp_path, "wrapped")
    skills, selection = catalog.repository_bundle(REPOSITORY)
    args = catalog, "portable", root.parent, skills, validate_sources(catalog.data_dir)
    state = export_status(*args, selection=selection)
    assert {"skill_id": slug, "status": "host-refresh"} in state["entries"]
    assert state["updated"] == 0
    for dry_run in (True, False):
        with pytest.raises(ValueError, match="host-refresh"):
            export_skills(*args, upgrade=True, dry_run=dry_run, selection=selection)
    guides = read_json(receipt)["host_guides"]
    _, patch = plan(catalog, host, root, head)
    git(host, "apply", "--index", "-p2", "-", patch=patch)
    assert all(digest(root / path) == checksum for path, checksum in guides.items())
    state = export_status(*args, selection=selection)
    assert {"skill_id": slug, "status": "unchanged"} in state["entries"]


def test_wrapped_export_with_host_guides_is_a_noop(tmp_path):
    catalog, _, root, _, _, _, _ = fixture(tmp_path, "wrapped", catalog=Catalog())
    skills, selection = catalog.repository_bundle(REPOSITORY)
    args = catalog, "portable", root.parent, skills, validate_sources(catalog.data_dir)
    before = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    expected = {skill["id"]: "unchanged" for skill in skills}
    status = export_status(*args, selection=selection)
    assert {entry["skill_id"]: entry["status"] for entry in status["entries"]} == expected
    report = export_skills(*args, selection=selection)
    assert {entry["skill_id"]: entry["status"] for entry in report["entries"]} == expected
    assert before == {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}


@pytest.mark.parametrize(
    ("layout", "managed"),
    [("legacy", True), ("legacy", False), ("wrapped", True)],
    ids=["managed", "unmanaged", "wrapped"],
)
def test_refresh_records_first_run_without_changing_payload(tmp_path, layout, managed):
    candidate = Catalog()
    previous = without_card_replay(candidate, tmp_path / "previous-catalog")
    _, host, root, receipt, guide, _, _ = fixture(
        tmp_path, layout, catalog=previous, managed_evidence=managed
    )
    manifest_path = root / ".aii-skills-install.json"
    before = manifest_path.read_bytes()
    prior = json.loads(before)
    if managed:
        assert prior["evidence"] == {}
    else:
        assert "evidence" not in prior
    data = read_json(receipt)
    route, other = data.get("selection", data)["routes"]
    assert route["qualification"] == other["qualification"] == "reference"
    guide.write_text(
        "\n".join(reader_table(root, data))
        + "\n\n## Choose a workflow\n\n"
        + f"- [{route['route_id']}]({route['url']}) uses `local`. "
        "Catalog status `reference`. Documentary route.\n"
        + f"- [{other['route_id']}]({other['url']}) uses `unspecified runtime`. "
        "Catalog status `reference`. Documentary route.\n"
    )
    head = commit(host)
    guide_before = guide.read_bytes()
    receipt_before = receipt.read_bytes()
    skills, selection = candidate.repository_bundle(REPOSITORY)
    sources = validate_sources(candidate.data_dir)

    def status():
        return export_status(
            candidate, "portable", root.parent, skills, sources, selection=selection
        )

    if layout == "wrapped":
        run = candidate.show("cardference-kuhn-replay")["runs"][0]
        guided = run["skill_id"]
        assert f"{guided}/README.md" in data["host_guides"]
        assert {"skill_id": guided, "status": "unchanged"} in status()["entries"]
        for dry_run in (True, False):
            with pytest.raises(ValueError, match=rf"host-refresh.*{guided}"):
                export_skills(
                    candidate,
                    "portable",
                    root.parent,
                    skills,
                    sources,
                    selection=selection,
                    dry_run=dry_run,
                )
            assert not status()["pending_recovery"]
            assert manifest_path.read_bytes() == before
            assert receipt.read_bytes() == receipt_before
            assert all(digest(root / path) == sha for path, sha in data["host_guides"].items())

    preview, patch = plan(candidate, host, root, head)
    assert preview["reader_rows"] == "updated"
    assert manifest_path.read_bytes() == before
    assert guide.read_bytes() == guide_before and receipt.read_bytes() == receipt_before
    assert git(host, "diff", "--cached") == b""
    assert status()["repository_selection"]["routes"] == data.get("selection", data)["routes"]
    changed = {receipt, guide, manifest_path} if managed else {receipt, guide}
    assert {host / path for path in preview["changed_paths"]} == changed

    git(host, "apply", "--index", "-p2", "-", patch=patch)
    receipt_after = read_json(receipt)
    selection_after = receipt_after.get("selection", receipt_after)
    installed = read_json(manifest_path)
    assert installed["skills"] == prior["skills"]
    assert selection_after["routes"][0]["qualification"] == "pass"
    assert selection_after["routes"][0]["run_ids"] == ["card-replay"]
    assert selection_after["routes"][1] == other
    assert "Catalog status `pass`. Recorded run IDs `card-replay`." in guide.read_text()
    assert "Catalog status `reference`. Documentary route." in guide.read_text()

    if managed:
        state = status()
        assert state["repository_selection"]["routes"] == selection_after["routes"]
        run = candidate.show("cardference-kuhn-replay")["runs"][0]
        binding = {"run": run, "files": prior["skills"][run["skill_id"]]}
        assert state["evidence_history"] == preview["evidence_history"] == {"card-replay": binding}
        assert installed["evidence"] == state["evidence_history"]
    else:
        assert "evidence_history" not in preview
        assert manifest_path.read_bytes() == before
        assert status()["repository_selection"]["routes"] == data["routes"]

    repeated, patch = plan(candidate, host, root, commit(host))
    assert repeated["reader_rows"] == "unchanged" and not patch

    if layout == "wrapped":
        slug = run["skill_id"]
        assert all(entry["status"] == "unchanged" for entry in state["entries"])
        (root / slug / "references" / "README.md").write_text("# Edited local guide\n")
        modified = status()
        assert {"skill_id": slug, "status": "modified"} in modified["entries"]
        assert modified["repository_selection"]["routes"][0]["qualification"] == "reference"
        assert modified["evidence_history"] == state["evidence_history"]


def test_documentary_repository_export_initializes_evidence_after_manual_install(tmp_path):
    catalog = Catalog()
    out = tmp_path / "portable"
    sources = validate_sources(catalog.data_dir)
    manual = catalog.selected([], ["aii-reproduce-artifact"])
    export_skills(catalog, "portable", out, manual, sources)
    manifest = out / "skills" / ".aii-skills-install.json"
    assert "evidence" not in read_json(manifest)

    skills, selection = catalog.repository_bundle("ActiveInferenceInstitute/aii-publish")
    report = export_skills(catalog, "portable", out, skills, sources, selection=selection)
    assert {entry["skill_id"] for entry in report["entries"] if entry["status"] == "new"} == {
        skill["id"] for skill in skills
    } - {skill["id"] for skill in manual}
    routes = report["repository_selection"]["routes"]
    assert {route["qualification"] for route in routes} == {"reference"}
    assert read_json(manifest)["evidence"] == {}


@pytest.mark.parametrize("interference", ["none", "payload", "legacy", "explicit"])
def test_documentary_export_promotes_unchanged_manual_install(tmp_path, monkeypatch, interference):
    candidate = Catalog()
    documentary = without_card_replay(candidate, tmp_path / "documentary")
    out = tmp_path / "portable"
    skills, selection = documentary.repository_bundle(REPOSITORY)
    sources = validate_sources(documentary.data_dir)
    manual = documentary.selected([], selection["direct_skills"])
    export_skills(documentary, "portable", out, manual, sources)

    root = out / "skills"
    manifest = root / ".aii-skills-install.json"
    before = manifest.read_bytes()
    assert "evidence" not in json.loads(before)
    args = documentary, "portable", out, skills, sources
    export_skills(*args, selection=selection, dry_run=True)
    assert manifest.read_bytes() == before
    payload = {
        path: path.read_bytes() for path in root.rglob("*") if path.is_file() and path != manifest
    }

    public = root / "repository-selection.json"
    private = out / "bundle-receipt.json"
    if interference == "explicit":
        write_json(private, explicit_receipt(root, selection["direct_skills"], {}))
        private_before = private.read_bytes()
        for dry_run in (True, False):
            with pytest.raises(ValueError, match="host-refresh.*manifest pin"):
                export_skills(*args, selection=selection, dry_run=dry_run)
        assert manifest.read_bytes() == before and private.read_bytes() == private_before
        assert not export_status(*args, selection=selection)["pending_recovery"]
        private.unlink()

    replace = Path.replace

    def interrupt_manifest(path, target):
        if target == manifest:
            raise OSError("interrupted manifest promotion")
        return replace(path, target)

    with monkeypatch.context() as blocked:
        blocked.setattr(Path, "replace", interrupt_manifest)
        with pytest.raises(OSError, match="interrupted manifest promotion"):
            export_skills(*args, selection=selection)

    assert manifest.read_bytes() == before
    assert export_status(*args, selection=selection)["pending_recovery"]

    if interference != "none":
        if interference == "payload":
            touched = root / skills[0]["id"] / "SKILL.md"
            touched.write_bytes(payload[touched] + b"\nLocal edit.\n")
            error = "collision during recovery"
        elif interference == "legacy":
            _, legacy = candidate.repository_bundle(REPOSITORY)
            write_json(public, {**legacy, "catalog_revision": OLD})
            touched, error = public, "host-refresh.*legacy claims"
        else:
            private.write_bytes(private_before)
            touched, error = private, "host-refresh.*manifest pin"
        installed_before = {path: path.read_bytes() for path in out.rglob("*") if path.is_file()}
        with pytest.raises(ValueError, match=error):
            export_skills(*args, selection=selection)
        assert {
            path: path.read_bytes() for path in out.rglob("*") if path.is_file()
        } == installed_before
        if interference == "payload":
            touched.write_bytes(payload[touched])
        else:
            touched.unlink()

    installed = export_skills(*args, selection=selection)
    assert {entry["status"] for entry in installed["entries"]} == {"unchanged"}
    assert read_json(manifest) == {**json.loads(before), "evidence": {}}
    assert not export_status(*args, selection=selection)["pending_recovery"]
    assert {path: path.read_bytes() for path in payload} == payload

    write_json(public, {**installed["repository_selection"], "catalog_revision": OLD})
    receipt_before = public.read_bytes()
    skills, selection = candidate.repository_bundle(REPOSITORY)
    args = candidate, "portable", out, skills, validate_sources(candidate.data_dir)
    export_skills(*args, selection=selection)

    run = candidate.show("cardference-kuhn-replay")["runs"][0]
    binding = {"run": run, "files": json.loads(before)["skills"][run["skill_id"]]}
    state = export_status(*args, selection=selection)
    assert state["evidence_history"] == read_json(manifest)["evidence"] == {run["id"]: binding}
    assert public.read_bytes() == receipt_before


@pytest.mark.parametrize("kind", ["managed", "wrapped", "legacy"])
def test_refresh_retains_old_review_without_qualifying_changed_reference(tmp_path, kind):
    candidate = Catalog()
    run = candidate.show("cardference-kuhn-replay")["runs"][0]
    slug = run["skill_id"]
    previous_data = tmp_path / "previous-catalog"
    shutil.copytree(candidate.data_dir, previous_data)
    manifest_file = previous_data / "skills.json"
    manifest = read_json(manifest_file)
    skill = next(item for item in manifest["skills"] if item["id"] == slug)
    workflow = previous_data / "skills" / slug / "SKILL.md"
    if kind == "managed":
        relative = "references/previous-review.md"
        reference = workflow.parent / relative
        reference.write_text("# Prior synthetic review input\n")
        workflow.write_bytes(workflow.read_bytes() + f"\n[Previous input]({relative})\n".encode())
        skill["sha256"] = digest(workflow)
    else:
        # Keep the catalog workflow bytes and change only its tracked reference.
        relative = "references/cardference.md"
        reference = workflow.parent / relative
        reference.write_bytes(reference.read_bytes() + b"\nPrior scientific reference text.\n")
    skill["reference_sha256"][relative] = digest(reference)
    write_json(manifest_file, manifest)

    _, host, root, receipt, guide, _, _ = fixture(
        tmp_path,
        "wrapped" if kind == "managed" else kind,
        catalog=Catalog(previous_data),
        managed_evidence=kind == "managed",
    )
    installed_manifest = root / ".aii-skills-install.json"
    prior_install = read_json(installed_manifest)
    data = read_json(receipt)
    route, other = data.get("selection", data)["routes"]
    guide.write_text(
        guide.read_text()
        + "\n"
        + "\n".join(reader_table(root, data))
        + "\n\n## Choose a workflow\n\n"
        + f"- [{route['route_id']}]({route['url']}) uses `local`. "
        "Catalog status `pass`. Recorded run IDs `card-replay`.\n"
        + f"- [{other['route_id']}]({other['url']}) uses `unspecified runtime`. "
        "Catalog status `reference`. Documentary route.\n"
    )

    head = commit(host)
    report, patch = plan(candidate, host, root, head)
    assert (root / slug / relative).read_bytes() == reference.read_bytes()
    git(host, "apply", "--index", "-p2", "-", patch=patch)
    data = read_json(receipt)
    selected = data.get("selection", data)
    if kind == "managed":
        history = prior_install["evidence"]["card-replay"]
        assert report["evidence_history"]["card-replay"] == history
        assert not (root / slug / relative).exists()
        assert read_json(installed_manifest)["evidence"]["card-replay"] == history
    else:
        assert (root / slug / relative).read_bytes() == candidate.skill_references(slug)[relative]
        assert "evidence" not in read_json(installed_manifest)
        assert selected["legacy_evidence"]["card-replay"] == {
            "catalog_revision": OLD,
            "host_commit": head,
            "route": route,
        }
    assert not selected["routes"][0]["run_ids"]
    assert selected["routes"][0]["qualification"] == "reference"
    assert report["reader_rows"] == "updated"
    assert "Catalog status `pass`" not in guide.read_text()
    repeated, patch = plan(candidate, host, root, commit(host))
    assert not patch
    if kind == "managed":
        assert repeated["evidence_history"]["card-replay"] == history
    elif kind == "legacy":
        skills, selection = candidate.repository_bundle(REPOSITORY)
        sources = validate_sources(candidate.data_dir)
        manifest_before = installed_manifest.read_bytes()
        receipt_before = receipt.read_bytes()
        upgraded = export_skills(
            candidate, "portable", root.parent, skills, sources, upgrade=True, selection=selection
        )
        status = export_status(
            candidate, "portable", root.parent, skills, sources, selection=selection
        )
        assert upgraded["repository_selection"]["routes"] == selected["routes"]
        assert status["repository_selection"]["routes"] == selected["routes"]
        assert installed_manifest.read_bytes() == manifest_before
        assert receipt.read_bytes() == receipt_before


@pytest.mark.parametrize("edited", [False, True])
def test_keep_reader_evidence_consistent(tmp_path, edited):
    catalog, host, root, receipt, guide, slug, _ = fixture(tmp_path, "wrapped")
    data = read_json(receipt)
    selection = data["selection"]
    first, second = selection["routes"]
    first.update(qualification="reference", run_ids=[])
    write_json(receipt, data)
    lines = reader_table(root, data)
    old = f"- [{first['route_id']}]({first['url']}) uses `local`. Catalogue status `reference`. Documentary route."
    if edited:
        old += " Local annotation."
    unchanged = f"- [{second['route_id']}]({second['url']}) uses `unspecified runtime`. Catalogue status `reference`. Documentary route."
    guide.write_text(
        guide.read_text()
        + "\n"
        + "\n".join(lines)
        + "\n\n## Choose a workflow\n\n"
        + old
        + "\n"
        + unchanged
        + "\n\n## Local details\n\nHost prose.\n"
    )
    prior = guide.read_text()
    report, patch = plan(catalog, host, root, commit(host))
    assert guide.read_text() == prior
    assert report["reader_rows"] == ("review-format" if edited else "updated")
    local = (root / slug / "README.md").read_bytes()
    git(host, "apply", "--index", "-p2", "-", patch=patch)
    assert (root / slug / "README.md").read_bytes() == local
    actual = guide.read_text()
    expected = unchanged if edited else unchanged.replace("Catalogue status", "Catalog status")
    assert actual.endswith(expected + "\n\n## Local details\n\nHost prose.\n")
    if edited:
        assert old in actual
    else:
        assert old not in actual
        assert "Catalog status `pass`. Recorded run IDs `card-replay`." in actual
        second_report, diff = plan(catalog, host, root, commit(host))
        assert second_report["reader_rows"] == "unchanged" and not diff


@pytest.mark.parametrize(
    ("host_name", "new_skill", "run"),
    [
        ("gnn-router", "aii-check-gnn-belief-routing", "gnn-router-thermometer-controls"),
        ("gnn-viz", "aii-review-gnn-structural-trace", "gnn-viz-beacon-trace-controls"),
    ],
)
@pytest.mark.parametrize("layout", ["active", "comment", "fence"])
def test_refresh_preserves_crlf_gnn_reader_guides(tmp_path, host_name, new_skill, run, layout):
    repo = f"ActiveInferenceInstitute/{host_name}"
    catalog, host, root, receipt, guide, _, _ = fixture(
        tmp_path, "wrapped", repository=repo, new_route_skill=new_skill
    )
    prior = read_json(receipt)["selection"]
    first, other = prior["routes"]
    guide_lines = [
        f"# Active Inference Skills for {host_name}",
        "",
        "| Skill | Observable output | Role |",
        "| --- | --- | --- |",
    ]
    direct = prior["direct_skills"]
    for slug in sorted(direct + prior["prerequisite_skills"]):
        skill = (root / slug / "SKILL.md").read_text()
        title = next(line[2:] for line in skill.splitlines() if line.startswith("# "))
        output = skill.split("## Expected outputs\n\n- ")[1].splitlines()[0]
        role = "Task skill" if slug in direct else "Prerequisite"
        guide_lines.append(f"| [{title}]({slug}/SKILL.md) | {output} | {role} |")
    old_route = (
        f"- [{first['route_id']}]({first['url']}) uses `local`. "
        "Catalogue status `reference`. Documentary route."
    )
    unchanged_route = (
        f"- [{other['route_id']}]({other['url']}) uses `unspecified runtime`. "
        "Catalogue status `reference`. Documentary route."
    )
    install_lines = [
        (
            f"Use the [pinned Active Inference Skills source]({SOURCE_URL}/tree/{OLD}) "
            "with Python 3.14 or 3.15. Set the source and destination to your checkouts. "
            "Review the dry run before installing in a project."
        ),
        "",
        "```sh",
        "skills_source=/path/to/aii-active-inference-skills",
        "project=/path/to/agent-project",
        f'test "$(git -C "$skills_source" rev-parse HEAD)" = "{OLD}" && \\',
        'PYTHONPATH="$skills_source/src" python3 -m aii_skills export \\',
        f'  --target codex --out "$project" --repository {repo} --dry-run',
        "```",
    ]
    guide_lines.extend(
        (
            "",
            "## Choose a workflow",
            "",
            old_route,
            unchanged_route,
            "",
            "## Install or refresh",
            "",
        )
    )
    guide_lines.extend(install_lines)
    if layout == "comment":
        guide_lines = ["<!-- Preserved guide example", *guide_lines, "-->"]
    elif layout == "fence":
        guide_lines = ["~~~~md", *guide_lines, "~~~~"]
    notes = (
        "\r\n## Local notes\r\n\r\n"
        f"Use this [historical source]({SOURCE_URL}/tree/{OLD}) for the old run.\r\n\r\n"
        "```sh\r\n"
        f'test "$(git -C "$skills_source" rev-parse HEAD)" = "{OLD}"\r\n'
        "<!-- Example literal inside the shell block\r\n"
        "```\r\n"
    ).encode()
    original = ("\r\n".join(guide_lines) + "\r\n").encode() + notes
    guide.write_bytes(original)
    report, patch = plan_refresh(catalog, host, "skills", repo, commit(host), NEW)
    assert guide.read_bytes() == original
    git(host, "apply", "--index", "-p2", "-", patch=patch)
    actual = guide.read_bytes()
    assert actual.endswith(notes)
    if layout == "active":
        assert report["reader_rows"] == "updated" and "reader_guide_review" not in report
        assert f"]({new_skill}/SKILL.md)".encode() in actual
        assert f"Catalog status `pass`. Recorded run IDs `{run}`.".encode() in actual
        assert (
            unchanged_route.replace("Catalogue status", "Catalog status") + "\r\n"
        ).encode() in actual
        expected_install = "\r\n".join(install_lines).replace(OLD, NEW).encode()
        assert expected_install in actual
    else:
        assert report["reader_rows"] == "review-format"
        assert report["reader_guide_review"] == {
            "path": "skills/README.md",
            "skills": "missing",
            "routes": "missing",
            "install": "missing",
        }
        assert "skills/README.md" not in report["changed_paths"]
        assert actual == original


def test_json_host_preserves_layout_and_rejects_ambiguity(tmp_path):
    catalog, host, root, receipt, config, validator = pinned_fixture(tmp_path)
    declaration = read_json(config)
    declaration.update(format="json-fields", fields={"receipt": "digest"})
    write_json(config, declaration)
    prior = '{"digest" : "' + digest(receipt) + '", "note": "keep"}\r\n'
    validator.write_bytes(prior.encode())
    report, patch = plan(catalog, host, root, commit(host))
    assert report["host_pins"]["status"] == "review"
    git(host, "apply", "--index", "-p2", "-", patch=patch)
    assert (
        validator.read_bytes()
        == prior.replace(
            report["host_pins"]["pins"]["receipt"]["previous"], digest(receipt)
        ).encode()
    )
    validator.write_text('{"digest":"old","digest":"' + digest(receipt) + '"}')
    with pytest.raises(ValueError, match="Duplicate"):
        plan(catalog, host, root, commit(host))


@pytest.mark.parametrize("path", ["../check.py", "skills/README.md", ".git/config", "untracked"])
def test_host_pin_is_a_separate_tracked_host_file(tmp_path, path):
    catalog, host, root, _receipt, config, _validator = pinned_fixture(tmp_path)
    write_json(config, {**read_json(config), "path": path})
    with pytest.raises(ValueError, match="bundle path|separate host|tracked regular"):
        plan(catalog, host, root, commit(host))


def test_reject_reassigned_python_pin(tmp_path):
    catalog, host, root, _receipt, _config, validator = pinned_fixture(tmp_path)
    validator.write_text(validator.read_text() + 'SELECTION_SHA256: str = "override"\n')
    with pytest.raises(ValueError, match="stale|Ambiguous"):
        plan(catalog, host, root, commit(host))


@pytest.mark.parametrize("mixed", [False, True])
def test_language_bundle_preserves_evidence_and_upgrades_only_complete_route_blocks(
    tmp_path, mixed
):
    repo = "ActiveInferenceInstitute/active_inference_language_model"
    catalog, host, root, receipt, guide, _, _ = fixture(tmp_path, "wrapped", repository=repo)
    data = read_json(receipt)
    rows = reader_table(root, data)
    rows.extend(["", "## Choose a workflow", ""])
    for route in data["selection"]["routes"]:
        runtime = route["runtime"] or "unspecified runtime"
        label = "Catalog" if mixed and route["run_ids"] else "Catalogue"
        suffix = (
            "Recorded run IDs `ailm-public-quickstart`."
            if route["run_ids"]
            else "Documentary route."
        )
        rows.append(
            f"- [{route['route_id']}]({route['url']}) uses `{runtime}`. {label} status `{route['qualification']}`. {suffix}"
        )
    before = "\n".join(rows) + "\n"
    guide.write_text(before)
    report, patch = plan_refresh(catalog, host, "skills", repo, commit(host), NEW)
    git(host, "apply", "--index", "-p2", "-", patch=patch)
    if mixed:
        assert report["reader_rows"] == "review-format"
        assert guide.read_text() == before
        return
    assert report["reader_rows"] == "updated"
    assert guide.read_text() == before.replace("Catalogue status", "Catalog status")
    for path in root.rglob("*.md"):
        assert "catalogue" not in path.read_text().lower(), path
    example = (root / "aii-trace-research-claim/references/upstream-receipts.md").read_text()
    assert "evidence/runs.json#L274-L308" in example and "zero Lean topics" in example
    second, diff = plan_refresh(catalog, host, "skills", repo, commit(host), NEW)
    assert second["reader_rows"] == "unchanged" and not diff
