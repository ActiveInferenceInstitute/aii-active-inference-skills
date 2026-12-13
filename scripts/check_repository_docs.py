#!/usr/bin/env python3
"""Check source-directory guides and local links in maintained Markdown."""

from __future__ import annotations

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILLS = Path("src/aii_skills/data/skills")
GUIDES = {"README.md", "AGENTS.md"}
UPSTREAM = Path("src/aii_skills/data/upstream")
MANUSCRIPT = Path("docs/manuscript")
MANUSCRIPT_FIGURE = re.compile(r"\.\./figures/[a-z0-9]+(?:-[a-z0-9]+)*\.png")
SOURCE_DIRS = {".aii", "definitions", "docs", "evidence", "scripts", "src", "tests"}
LINK = re.compile(r"\[[^\]\n]+\]\(\s*(?:<([^<>\n]+)>|([^\s)]+))(?:\s+\"[^\"\n]*\")?\s*\)")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$")
HTML_ID = re.compile(r"""\b(?:id|name)=['"]([^'"]+)['"]""")
HEADING_ID = re.compile(r"\s+\{#([^}]+)\}$")


def indexed_paths(root: Path) -> set[Path]:
    if (root / ".git").exists():
        raw = subprocess.check_output(
            ["git", "ls-files", "--cached", "--full-name", "-z"], cwd=root
        )
        return {Path(name.decode()) for name in raw.split(b"\0") if name}
    if not (root / "PKG-INFO").is_file():
        raise ValueError("expected a Git checkout or an unpacked source distribution")
    # Source distributions omit Git metadata. Limit the scan to source trees so
    # installing or running tools in an unpacked distribution leaves the check usable.
    paths = {path.relative_to(root) for path in root.iterdir() if path.is_file()}
    for name in SOURCE_DIRS:
        for directory, children, files in (root / name).walk():
            children[:] = [child for child in children if child != "__pycache__"]
            paths.update((directory / file).relative_to(root) for file in files)
    return paths


def content_lines(path: Path) -> list[str]:
    lines = []
    fence = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        match = FENCE.match(line)
        if fence:
            if match and match[1].startswith(fence) and not line[match.end() :].strip():
                fence = ""
        elif match:
            fence = match[1]
        else:
            lines.append(line)
    return lines


def anchors(path: Path) -> set[str]:
    known = set()
    repeated: Counter[str] = Counter()
    for line in content_lines(path):
        known.update(HTML_ID.findall(line))
        heading = HEADING.fullmatch(line)
        if not heading:
            continue
        title = heading[1]
        if explicit := HEADING_ID.search(title):
            known.add(explicit[1])
            title = title[: explicit.start()]
        slug = re.sub(r"[^\w\s-]", "", title.casefold()).replace(" ", "-")
        count = repeated[slug]
        known.add(f"{slug}-{count}" if count else slug)
        repeated[slug] += 1
    return known


def installed_skill_root(path: Path) -> Path | None:
    if not path.is_relative_to(SKILLS) or path.name in GUIDES:
        return None
    parts = path.relative_to(SKILLS).parts
    if len(parts) < 2 or (parts[1] != "references" and parts[1:] != ("SKILL.md",)):
        return None
    return SKILLS / parts[0]


def links_in(root: Path, source: Path, paths: set[Path], directories: set[Path]) -> list[str]:
    issues = []
    skill = installed_skill_root(source)
    for line in content_lines(root / source):
        for match in LINK.finditer(line):
            destination = match[1] or match[2]
            url = urlsplit(destination)
            if url.scheme or url.netloc:
                continue
            # Template stages these confined assets outside the markup directory.
            # Its source and bundle checks verify that each referenced asset exists.
            if (
                source.parent == MANUSCRIPT
                and source.name not in GUIDES
                and (
                    MANUSCRIPT_FIGURE.fullmatch(url.path)
                    or url.path in {"../runs.json", "../skill-inventory.json"}
                )
            ):
                continue
            local = (
                (root / source.parent / unquote(url.path)).resolve() if url.path else root / source
            )
            if not local.is_relative_to(root):
                issues.append(f"{source}: escapes checkout: {destination}")
                continue
            target = local.relative_to(root)
            if skill is not None and (
                not target.is_relative_to(skill) or target.name in GUIDES or target not in paths
            ):
                issues.append(f"{source}: link outside the installed skill payload: {destination}")
            elif (target not in paths and target not in directories) or not local.exists():
                issues.append(f"{source}: missing checkout target: {destination}")
            elif url.fragment:
                page = local / "README.md" if local.is_dir() else local
                if page.suffix.lower() == ".md" and (
                    not page.is_file() or unquote(url.fragment) not in anchors(page)
                ):
                    issues.append(f"{source}: missing heading: {destination}")
    return issues


def verify(root: Path) -> tuple[int, list[str]]:
    paths = indexed_paths(root)
    directories = {parent for path in paths for parent in path.parents}
    issues = []
    for directory in sorted(directories):
        for name in sorted(GUIDES):
            guide = directory / name
            if guide not in paths or not (root / guide).is_file():
                issues.append(f"{guide}: missing folder guide")
    for path in sorted(paths):
        if path.name in GUIDES or (path.suffix == ".md" and not path.is_relative_to(UPSTREAM)):
            if (root / path).is_file():
                issues.extend(links_in(root, path, paths, directories))
            else:
                issues.append(f"{path}: missing Markdown file")
    return len(directories), issues


def main() -> int:
    try:
        count, issues = verify(ROOT)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"Documentation check failed: {exc}", file=sys.stderr)
        return 1
    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    print(f"Checked folder guides and maintained Markdown links across {count} source directories.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
