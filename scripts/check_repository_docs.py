#!/usr/bin/env python3
"""Check source-directory guides and local links in maintained Markdown."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from manuscript_inputs import FIGURE_PATH, HTML_DOWNLOADS, is_rendered_section

ROOT = Path(__file__).resolve().parents[1]
SKILLS = Path("src/aii_skills/data/skills")
GUIDES = {"README.md", "AGENTS.md"}
UPSTREAM = Path("src/aii_skills/data/upstream")
MANUSCRIPT = Path("docs/manuscript")
MANUSCRIPT_DOWNLOADS = {f"../{name}" for name in HTML_DOWNLOADS}
SOURCE_DIRS = {".aii", "definitions", "docs", "evidence", "scripts", "src", "tests"}
LINK = re.compile(r"\[[^\]\n]*\]\(\s*(?:<([^<>\n]+)>|([^\s)]+))(?:\s+\"[^\"\n]*\")?\s*\)")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
# Consume escapes and comments before interpreting the next delimiter. A code
# span can cross a soft line break, but cannot close in another paragraph.
LITERAL = re.compile(
    r"\\[\\`<\[]"
    r"|<!--.*?(?:-->|\Z)"
    r"|(?<!`)(`+)(?!`)(?:[^\n]|\n(?![ \t]*\n))*?(?<!`)\1(?!`)",
    re.DOTALL,
)
HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$")
HTML_ID = re.compile(r"""\b(?:id|name)=['"]([^'"]+)['"]""")
HEADING_ID = re.compile(r"\s+\{#([^}]+)\}$")


def indexed_paths(root: Path) -> set[Path]:
    if (root / ".git").exists():
        # A caller in another worktree may have exported its own index or repository.
        env = os.environ.copy()
        for key in ("GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            env.pop(key, None)
        raw = subprocess.check_output(
            ["git", "ls-files", "--cached", "--full-name", "-z"], cwd=root, env=env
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
            lines.append("")  # Preserve the block boundary when dropping fenced examples.
        elif HEADING.fullmatch(line):
            lines.extend(("", line, ""))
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


class HTMLLinks(HTMLParser):
    """Collect active anchors and images embedded in a Markdown page."""

    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for key, value in attrs:
            if value and (tag, key) in {("a", "href"), ("img", "src")}:
                self.links.append(value)


def destinations(path: Path) -> list[str]:
    text = LITERAL.sub(" ", "\n".join(content_lines(path)))
    html = HTMLLinks()
    html.feed(text)
    html.close()
    return [match[1] or match[2] for match in LINK.finditer(text)] + html.links


def links_in(root: Path, source: Path, paths: set[Path], directories: set[Path]) -> list[str]:
    issues = []
    skill = installed_skill_root(source)
    for destination in destinations(root / source):
        url = urlsplit(destination)
        if url.scheme == "file":
            issues.append(f"{source}: machine-local file URL: {destination}")
            continue
        if url.scheme or url.netloc:
            continue
        # Only pages actually passed to Template can use its staged assets.
        if (
            source.parent == MANUSCRIPT
            and is_rendered_section(source.name)
            and (FIGURE_PATH.fullmatch(url.path) or url.path in MANUSCRIPT_DOWNLOADS)
        ):
            continue
        # A generated symlink to a tracked file is still absent from a fresh checkout.
        path = unquote(url.path)
        requested = Path(os.path.normpath(source.parent / path)) if path else source
        local = (root / requested).resolve()
        if not local.is_relative_to(root):
            issues.append(f"{source}: escapes checkout: {destination}")
            continue
        target = local.relative_to(root)
        if skill is not None and (
            not target.is_relative_to(skill) or target.name in GUIDES or target not in paths
        ):
            issues.append(f"{source}: link outside the installed skill payload: {destination}")
        elif (requested not in paths and requested not in directories) or not (
            (target in paths and not path.endswith(("/", "/.", "/..")) and local.is_file())
            or (target in directories and local.is_dir())
        ):
            issues.append(f"{source}: missing checkout target: {destination}")
        elif url.fragment:
            page = local / "README.md" if local.is_dir() else local
            if page.suffix.lower() == ".md" and (
                not page.is_file() or unquote(url.fragment) not in anchors(page)
            ):
                issues.append(f"{source}: missing heading: {destination}")
    return issues


def verify(root: Path) -> tuple[int, list[str]]:
    root = root.resolve()
    paths = indexed_paths(root)
    directories = {Path(".")} | {parent for path in paths for parent in path.parents}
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
