#!/usr/bin/env python3
"""Build and verify the PDF and HTML manuscript with the pinned Template renderer."""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib
import importlib.metadata
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from html import escape
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.parse import unquote, urlsplit

from manuscript_figures import draw_figures, write_json
from manuscript_inputs import (
    COVER,
    FIGURE_PATH,
    HTML_DOWNLOADS,
    MANUSCRIPT_LICENSES,
    ROOT,
    SECTION,
    TEMPLATE_COMMIT,
    TEMPLATE_VERSION,
    TOKEN,
    Manuscript,
    digest,
    is_rendered_section,
    load_manuscript,
)
from manuscript_plates import PLATES, FigureDescription
from visual_theme import HTML_PALETTE, RED

OUTPUT = ROOT / "dist" / "manuscript"
PDF_COMPILER = "lualatex"
FIGURE_IMAGE = re.compile(rf"!\[[^\n]*?\]\(({FIGURE_PATH.pattern})\)")
# Skip quoted attributes before the href so a title can mention a file literally.
ANCHOR_PATH = re.compile(
    r"""(<a\b(?:[^"'<>]|"[^"]*"|'[^']*')*?\shref\s*=\s*["'])([^"'?#]+)""", re.IGNORECASE
)
VOID_ELEMENTS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}
PANDOC_POLYFILL = re.compile(
    r'(?m)^[ \t]*<script src="https://polyfill\.io/v3/polyfill\.min\.js\?features=es6">'
    r"</script>\n?"
)
LOCAL_MATHJAX = re.compile(
    r'(?P<src>src="(?P<path>assets/mathjax-[0-9.]+/mathjax/tex-chtml\.js)")'
    r' integrity="sha384-(?P<integrity>[A-Za-z0-9+/=]+)" crossorigin="anonymous"'
)


@dataclass(frozen=True, slots=True)
class PaperAuthor:
    name: str
    affiliation: str
    email: str
    orcid: str

    @property
    def orcid_url(self) -> str:
        return f"https://orcid.org/{self.orcid}"


def author_details(settings: dict) -> PaperAuthor:
    authors = settings.get("authors")
    if not isinstance(authors, list) or len(authors) != 1 or not isinstance(authors[0], dict):
        raise ValueError("the manuscript requires one corresponding author")
    row = authors[0]
    keys = ("name", "affiliation", "email", "orcid")
    if any(not isinstance(row.get(key), str) or not row[key].strip() for key in keys):
        raise ValueError("the author requires a name, affiliation, email, and ORCID")
    if not re.fullmatch(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", row["orcid"]):
        raise ValueError("the author ORCID must be in its canonical form")
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", row["email"]):
        raise ValueError("the corresponding author's email is invalid")
    return PaperAuthor(*(row[key] for key in keys))


def archive_dois(settings: dict) -> dict[str, str]:
    """Read the optional Template concept and edition identifiers."""
    publication = settings.get("publication", {})
    identifiers = {}
    for key in ("doi", "version_doi"):
        value = publication.get(key)
        if value is not None and value != "":
            if not isinstance(value, str) or not re.fullmatch(r"10\.5281/zenodo\.[1-9]\d*", value):
                raise ValueError(f"publication.{key} requires a production Zenodo DOI")
            identifiers[key] = value
    if len(identifiers) == 2 and identifiers["doi"] == identifiers["version_doi"]:
        raise ValueError("Zenodo concept and version DOIs must differ")
    if record := publication.get("version_record"):
        version_doi = identifiers.get("version_doi")
        if (
            not version_doi
            or record != f"https://zenodo.org/records/{version_doi.rsplit('.', 1)[1]}"
        ):
            raise ValueError("the version record must identify the exact Zenodo edition")
    return identifiers


def archive_statement(identifiers: dict[str, str]) -> str:
    links = [
        f"- {label} [{identifiers[key]}](https://doi.org/{identifiers[key]})"
        for key, label in (("version_doi", "This edition"), ("doi", "All editions"))
        if key in identifiers
    ]
    if not links:
        return ""
    return "\n\n## Archive identifiers\n\n" + "\n".join(links) + "\n"


def command_output(*command: str) -> str:
    return subprocess.check_output(command, text=True, stderr=subprocess.STDOUT, timeout=30).strip()


def load_template(path: Path):
    pin = command_output("git", "-C", str(path), "rev-parse", "HEAD")
    if pin != TEMPLATE_COMMIT:
        raise ValueError(f"expected Template commit {TEMPLATE_COMMIT}, got {pin}")
    if command_output("git", "-C", str(path), "status", "--porcelain", "--", "infrastructure"):
        raise ValueError("Template infrastructure checkout contains uncommitted changes")
    sys.path.insert(0, str(path))
    rendering = importlib.import_module("infrastructure.rendering")
    if not Path(rendering.__file__).resolve().is_relative_to(path):
        raise ValueError("imported Template renderer does not come from the pinned checkout")
    return rendering


class WebAssets(HTMLParser):
    """Read the active resource references of the rendered manuscript."""

    def __init__(self, root: Path):
        super().__init__()
        self.root = root
        self.ids: list[str] = []
        self.hrefs: set[str] = set()
        self.anchor: str | None = None
        self.section: str | None = None
        self.parents: list[str | None] = []
        self.downloads: dict[str, list[str | None]] = {name: [] for name in HTML_DOWNLOADS}
        self.download: tuple[str, str | None] | None = None
        self.has_label = False
        self.inactive: list[str] = []
        self.figure: str | None = None
        self.figure_images: set[tuple[str | None, str]] = set()
        self.images: dict[str, str] = {}
        self.text: list[str] = []
        self.author: str | None = None

    def handle_data(self, data: str) -> None:
        self.text.append(data)
        if self.download and not self.inactive and data.strip():
            self.has_label = True

    def handle_endtag(self, tag: str) -> None:
        if self.inactive and tag == self.inactive[-1]:
            self.inactive.pop()
        if tag == "a":
            if self.download:
                asset, section = self.download
                if not self.has_label:
                    raise ValueError(f"HTML download needs a visible label: {asset}")
                self.downloads[asset].append(section)
                self.download = None
            self.anchor = None
        elif tag == "figure":
            self.figure = None
        elif tag == "section" and self.parents:
            self.section = self.parents.pop()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        # Track hidden ancestors so an inert link cannot satisfy a download requirement.
        if tag not in VOID_ELEMENTS and (
            tag in {"template", "noscript", "textarea", "title", "script", "style"}
            or "hidden" in attributes
            or "inert" in attributes
            or (self.inactive and self.inactive[-1] == tag)
        ):
            self.inactive.append(tag)
        if tag == "base" and "href" in attributes:
            raise ValueError("HTML base href would redirect the offline manuscript links")
        if tag in {"h1", "section", "figure"} and sum(key == "id" for key, _ in attrs) > 1:
            raise ValueError(f"HTML {tag} has duplicate id attributes")
        if tag == "section":
            self.parents.append(self.section)
        if tag == "figure":
            self.figure = attributes.get("id")
        if identifier := attributes.get("id"):
            self.ids.append(identifier)
            if tag in {"h1", "section"} and identifier.startswith("sec:") and not self.inactive:
                self.section = identifier
        if tag == "a":
            if self.download:
                raise ValueError("HTML download contains a nested anchor")
            if sum(key == "href" for key, _ in attrs) > 1:
                raise ValueError("HTML anchor has duplicate href attributes")
            self.anchor = attributes.get("href")
            if self.anchor:
                self.hrefs.add(self.anchor)
        if tag == "meta" and attributes.get("name") == "author":
            self.author = attributes.get("content")
        if tag == "img" and (source := attributes.get("src")):
            if FIGURE_PATH.fullmatch(source) and self.anchor != source:
                raise ValueError(f"HTML figure needs its own full-size link: {source}")
            self.figure_images.add((self.figure, source))
            self.images[source] = attributes.get("alt") or ""
        for key, value in attrs:
            anchor = (tag, key) == ("a", "href")
            if value is None or (key != "src" and (tag, key) != ("link", "href") and not anchor):
                continue
            resource = urlsplit(value)
            path = unquote(resource.path)
            if anchor and (asset := Path(path).name) in self.downloads:
                if (
                    self.inactive
                    or resource.scheme
                    or resource.netloc
                    or resource.path != f"../{asset}"
                ):
                    raise ValueError(f"HTML needs an active local download: {value}")
                if value == f"../{asset}":
                    self.download = (asset, self.section)
                    self.has_label = False
            if (
                anchor
                and resource.scheme != "file"
                and (resource.scheme or resource.netloc or not resource.path)
            ):
                continue
            if resource.scheme or resource.netloc or Path(path).is_absolute():
                raise ValueError(f"HTML references a nonlocal asset: {value}")
            target = (self.root / "web" / path).resolve()
            if not target.is_relative_to(self.root):
                raise ValueError(f"HTML references a nonlocal asset: {value}")
            if path.endswith(("/", "/.", "/..")) or not target.is_file():
                raise ValueError(f"HTML references a missing asset: {value}")


def verify_staged_links(
    bundle: Path, manuscript: Manuscript, figure_names: set[str]
) -> tuple[str, WebAssets]:
    """Match authored figures to the generator and the actual offline page."""
    authored = {
        url
        for name, content in manuscript.contents.items()
        if is_rendered_section(name)
        for url in FIGURE_IMAGE.findall(content)
    }
    generated = {f"../figures/{name}.png" for name in figure_names}
    if not authored:
        raise ValueError("no authored manuscript figures")
    if authored != generated:
        raise ValueError(f"generated and authored figures differ: {sorted(authored ^ generated)}")
    html = (bundle / "web" / "index.html").read_text(encoding="utf-8")
    web = WebAssets(bundle)
    web.feed(html)
    web.close()
    if web.download:
        raise ValueError(f"HTML download anchor was not closed: {web.download[0]}")
    for url in sorted(authored):
        if (f"fig:{Path(url).stem}", url) not in web.figure_images:
            raise ValueError(f"HTML is missing the image in its authored figure: {url}")
    for asset, section in HTML_DOWNLOADS.items():
        if (
            web.downloads[asset] != [section]
            or any((bundle / "web").rglob(asset))
            or (bundle / asset).read_bytes() != manuscript.json_assets[asset]
        ):
            raise ValueError(
                f"the manuscript HTML must link the complete local {asset} in {section}"
            )
    return html, web


def publication_html_theme(html: str) -> str:
    """Recolor the pinned Template and Pandoc styles without changing layout or resources."""
    brand_colors = {"#5b6ee0", "#7e8ce8", "#1f6f8b", "#3498db"}

    def neutralize(match: re.Match[str]) -> str:
        color = match[0].lower()
        if color in brand_colors:
            return RED
        red, green, blue = bytes.fromhex(color[1:])
        if green == blue and red >= green:
            return color
        gray = round(0.2126 * red + 0.7152 * green + 0.0722 * blue)
        return f"#{gray:02x}{gray:02x}{gray:02x}"

    def style(match: re.Match[str]) -> str:
        return re.sub(r"#[a-fA-F0-9]{6}\b", neutralize, match[0])

    html = re.sub(r"<style>.*?</style>", style, html, flags=re.DOTALL)
    theme = (
        "<style>"
        + HTML_PALETTE
        + """
:root {
  color: var(--ink); background: var(--paper);
  --brand-1: var(--accent); --web-bg: var(--paper); --web-surface: var(--paper);
  --web-text: var(--ink); --web-border: var(--line);
}
/* Pandoc suppresses contents link underlines unless they are hovered. */
.toc a, #TOC a, #TOC a:not(:hover) {
  color: var(--accent); text-decoration: underline;
}
code { color: var(--ink); }
pre.sourceCode { background: var(--surface); color: var(--ink); }
code.sourceCode span { color: var(--ink); }
code.sourceCode span.kw { color: var(--accent); }
code.sourceCode span.co { color: var(--muted); }
</style>
"""
    )
    if html.count("</head>") != 1:
        raise ValueError("could not identify the Template HTML head")
    return html.replace("</head>", f"{theme}</head>", 1)


def resolve_dynamic_fonts(rendered: str) -> str:
    """Resolve NewCM modules against the page, independently of the MathJax loader."""
    path = '"assets/mathjax-4.0.0/newcm/chtml/dynamic"'
    setting = f"dynamicPrefix: {path}"
    if rendered.count(setting) != 1:
        raise ValueError("expected one local dynamic font path from the pinned template")
    # A relative component name is appended to the MathJax library directory,
    # repeating assets/mathjax-4.0.0 when a glyph needs an extra module.
    return rendered.replace(setting, f"dynamicPrefix: new URL({path}, document.baseURI).href")


def relocate_download_links(text: str, paths: dict[str, str]) -> str:
    """Change just the path in a download anchor, preserving queries and fragments."""
    return ANCHOR_PATH.sub(lambda m: m[1] + paths.get(m[2], m[2]), text)


def stage_web_downloads(web: Path, manuscript: Manuscript) -> dict[str, str]:
    """Template keeps downloads local only when they exist under its web directory."""
    web.mkdir(parents=True)
    sections = {
        label: text
        for name, text in manuscript.contents.items()
        if is_rendered_section(name)
        for label in SECTION.findall(text)
    }
    paths = {f"../{name}": name for name in HTML_DOWNLOADS}
    for asset, section in HTML_DOWNLOADS.items():
        if f'href="../{asset}"' not in sections.get(section, ""):
            raise ValueError(f"missing authored download for {asset} in {section}")
        (web / asset).write_bytes(manuscript.json_assets[asset])
    return {
        name: relocate_download_links(text, paths) if is_rendered_section(name) else text
        for name, text in manuscript.contents.items()
    }


def restore_bundle_downloads(web: Path, html: str) -> str:
    """Move the files that Template checked to their shared PDF and HTML location."""
    for name in HTML_DOWNLOADS:
        (web / name).rename(web.parent / name)
    return relocate_download_links(html, {name: f"../{name}" for name in HTML_DOWNLOADS})


def prepare_offline_html(html: Path, author: PaperAuthor) -> None:
    """Verify MathJax and prepare the local script, downloads and author links."""

    def local_script(match: re.Match[str]) -> str:
        script = (html.parent / match["path"]).read_bytes()
        sha384 = base64.b64encode(hashlib.sha384(script).digest()).decode("ascii")
        if sha384 != match["integrity"]:
            raise ValueError("Template's local MathJax file does not match its integrity digest")
        # File URLs have opaque origins. SRI-bearing scripts require a CORS response
        # even when the script is in the same unzipped artifact.
        return match["src"]

    rendered = PANDOC_POLYFILL.sub("", html.read_text(encoding="utf-8"))
    rendered, substitutions = LOCAL_MATHJAX.subn(local_script, rendered)
    if substitutions != 1:
        raise ValueError("could not verify the one local MathJax resource")
    rendered = resolve_dynamic_fonts(rendered)
    rendered = restore_bundle_downloads(html.parent, rendered)
    heading = f'<p class="author">{escape(author.name)}</p>'
    if rendered.count(heading) != 1:
        raise ValueError("could not identify the Template HTML author block")
    author_contact = (
        f'{heading}\n<p id="paper-author-contact">{escape(author.affiliation)}<br>\n'
        f'<a href="mailto:{escape(author.email)}">{escape(author.email)}</a><br>\n'
        f'<a href="{escape(author.orcid_url)}">ORCID {escape(author.orcid)}</a></p>'
    )
    rendered = rendered.replace(heading, author_contact, 1)
    html.write_text(publication_html_theme(rendered), encoding="utf-8")


def pdf_document_element(tree: dict) -> dict:
    """Require one Document parent for the cover, plates, and body."""

    def resolve(value):
        return value.get_object() if hasattr(value, "get_object") else value

    child = resolve(tree.get("/K"))
    if isinstance(child, list):
        child = resolve(child[0]) if len(child) == 1 else None
    if not isinstance(child, dict) or child.get("/S") != "/Document":
        raise ValueError("PDF structure must have exactly one Document element at the root")
    return child


def verify_pdf_figure_tags(pdf, figures: dict[str, FigureDescription], cover_alt: str) -> None:
    root = pdf.root_object
    marked = root["/MarkInfo"].get("/Marked") if "/MarkInfo" in root else None
    if not getattr(marked, "value", False) or "/StructTreeRoot" not in root:
        raise ValueError("PDF structure tags are missing")

    first_pages = {cover_alt: pdf.pages[0].indirect_reference}
    first_pages.update(
        {
            figures[name]["alt_text"]: pdf.pages[index].indirect_reference
            for index, name in enumerate(PLATES.values(), 1)
        }
    )
    found = []
    nodes = [pdf_document_element(root["/StructTreeRoot"])]
    while nodes:
        node = nodes.pop().get_object()
        if isinstance(node, list):
            nodes.extend(reversed(node))
        elif isinstance(node, dict):
            if node.get("/S") == "/Figure":
                alt = node.get("/Alt")
                if not isinstance(alt, str) or not alt.strip():
                    raise ValueError("a PDF figure tag lacks alternative text")
                found.append(alt)
                if alt in first_pages:
                    content = node["/K"]
                    if not isinstance(content, dict) or (
                        "/Pg" not in content or content.raw_get("/Pg") != first_pages[alt]
                    ):
                        raise ValueError(f"PDF figure tag is missing its expected page: {alt}")
            if "/K" in node:
                nodes.append(node["/K"])
    expected = [cover_alt, *(figure["alt_text"] for figure in figures.values())]
    if found != expected:
        raise ValueError(
            "PDF figures lack the exact ordered alternative text in the structure tree"
        )


def verify_pdf_image_bounds(pdf) -> None:
    """Check the page-level image placements emitted by the pinned PDF renderer."""
    for number, page in enumerate(pdf.pages, 1):
        resources = page["/Resources"].get("/XObject", {})
        images = {name for name in resources if resources[name].get("/Subtype") == "/Image"}
        if not images:
            continue
        left, bottom, right, top = page.cropbox
        transform = (1, 0, 0, 1, 0, 0)
        saved = []
        for arguments, operator in page.get_contents().operations:
            if operator == b"q":
                saved.append(transform)
            elif operator == b"Q":
                transform = saved.pop()
            elif operator == b"cm":
                a, b, c, d, e, f = arguments
                x, y, z, w, tx, ty = transform
                transform = (
                    a * x + b * z,
                    a * y + b * w,
                    c * x + d * z,
                    c * y + d * w,
                    e * x + f * z + tx,
                    e * y + f * w + ty,
                )
            elif operator == b"Do" and arguments[0] in images:
                a, b, c, d, e, f = transform
                xs = (e, e + a, e + c, e + a + c)
                ys = (f, f + b, f + d, f + b + d)
                if min(xs) < left or max(xs) > right or min(ys) < bottom or max(ys) > top:
                    raise ValueError(f"PDF page {number} has an image outside the visible page")


def verify_bundle(
    bundle: Path,
    manuscript: Manuscript,
    figures: dict[str, FigureDescription],
    cover_alt: str,
    author: PaperAuthor,
    identifiers: dict[str, str],
) -> int:
    pypdf = importlib.import_module("pypdf")
    image = importlib.import_module("PIL.Image")
    pdf = pypdf.PdfReader(bundle / "active-inference-skills.pdf")
    if len(pdf.pages) < 5:
        raise ValueError("PDF does not contain the cover, three plates, and the written abstract")
    verify_pdf_figure_tags(pdf, figures, cover_alt)
    verify_pdf_image_bounds(pdf)
    raw_pages = [page.extract_text() for page in pdf.pages]
    page_text = [" ".join(text.split()) for text in raw_pages]
    if pdf.metadata.author != author.name:
        raise ValueError("PDF author metadata differs from the manuscript byline")
    for token in (
        "Active Inference Skills",
        "A portable library",
        author.name,
        author.affiliation,
        author.email,
        author.orcid,
    ):
        if token not in page_text[0]:
            raise ValueError(f"PDF cover is missing selectable text: {token}")
    if len(pdf.pages[0].images) != 1:
        raise ValueError("PDF cover must contain one illustration")
    actual_cover = pdf.pages[0].images[0].image.convert("RGB")
    with image.open(BytesIO(manuscript.cover)) as authored_cover:
        expected_cover = authored_cover.convert("RGB")
    if (
        actual_cover.size != expected_cover.size
        or actual_cover.tobytes() != expected_cover.tobytes()
    ):
        raise ValueError("PDF does not embed the authored cover illustration")
    for index, (source, name) in enumerate(PLATES.items(), 1):
        heading = (
            manuscript.contents[source].splitlines()[0].removeprefix("# ").removesuffix(" {-}")
        )
        caption = manuscript.contents[source].split("![", 1)[1].split("](", 1)[0]
        if (
            heading not in page_text[index]
            or caption not in page_text[index]
            or len(pdf.pages[index].images) != 1
        ):
            raise ValueError(f"PDF page {index + 1} is missing its plate or caption: {heading}")
        actual = pdf.pages[index].images[0].image.convert("RGB")
        with image.open(bundle / "figures" / f"{name}.png") as source_image:
            expected = source_image.convert("RGB")
        if actual.size != expected.size or actual.tobytes() != expected.tobytes():
            raise ValueError(f"PDF page {index + 1} does not embed the staged plate: {name}")
    abstract_start = " ".join(manuscript.contents["00_abstract.md"].split("\n\n")[1].split()[:6])
    if "Abstract" not in page_text[4] or abstract_start not in page_text[4]:
        raise ValueError("the written abstract must start on physical PDF page 5")
    if not pdf.outline:
        raise ValueError("PDF section bookmarks are missing")
    raw_pdf = "\n".join(raw_pages)
    trace_position = raw_pdf.find("Top inferred phone and probability")
    references = re.search(r"^(?:\d+\s+)?References[ \t]*$", raw_pdf, re.MULTILINE)
    if references is None or not 0 <= trace_position < references.start():
        raise ValueError("the language trace figure must appear before the references")
    pdf_text = " ".join(page_text)

    html, web = verify_staged_links(bundle, manuscript, set(figures))
    if identifiers:
        doi_urls = {f"https://doi.org/{doi}" for doi in identifiers.values()}
        pdf_links = set()
        for page in pdf.pages:
            for ref in page.get("/Annots", []):
                action = ref.get_object().get("/A", {})
                if uri := action.get("/URI"):
                    pdf_links.add(uri)
        if doi_urls - web.hrefs or doi_urls - pdf_links:
            raise ValueError("PDF and HTML must link every configured archive DOI")
        if "doi" in identifiers and identifiers["doi"] not in page_text[0]:
            raise ValueError("the Zenodo concept DOI must appear on the PDF cover")
    ordered = (
        "paper-cover",
        "paper-frontmatter-1",
        "paper-frontmatter-2",
        "paper-frontmatter-3",
        "TOC",
        "paper-body",
        "sec:abstract",
    )
    if any(web.ids.count(identifier) != 1 for identifier in ordered) or [
        identifier for identifier in web.ids if identifier in ordered
    ] != list(ordered):
        raise ValueError("HTML cover, plates, navigation, and body are missing or out of order")
    if (
        web.images.get("assets/paper-cover.png") != cover_alt
        or (bundle / "web" / "assets" / "paper-cover.png").read_bytes() != manuscript.cover
    ):
        raise ValueError("HTML cover is missing its illustration or alternative text")
    text = " ".join(" ".join(web.text).split())
    if (
        web.author != author.name
        or web.ids.count("paper-author-contact") != 1
        or author.affiliation not in text
        or {f"mailto:{author.email}", author.orcid_url} - web.hrefs
    ):
        raise ValueError("the manuscript HTML is missing the author byline or contact details")
    for name, description in figures.items():
        if web.images.get(f"../figures/{name}.png") != description["alt_text"] or (
            description["long_description"] not in text
        ):
            raise ValueError(
                f"HTML is missing the local figure, alt text, or description for {name}"
            )
    for artifact in (pdf_text, html):
        if "Recorded checks" not in artifact or TOKEN.search(artifact):
            raise ValueError(
                "rendered manuscript lacks expected text or contains unresolved variables"
            )
    return len(pdf.pages)


def source_state() -> dict[str, str | bool | None]:
    if not (ROOT / ".git").exists():
        return {"revision": None, "dirty": None}
    return {
        "revision": command_output("git", "-C", str(ROOT), "rev-parse", "HEAD"),
        "dirty": bool(command_output("git", "-C", str(ROOT), "status", "--porcelain")),
    }


def copy_bundle_licenses(directory: Path, template_dir: Path) -> None:
    """Distribute the notices and exact license texts for the local assets."""
    template_fonts = template_dir / "infrastructure" / "rendering" / "assets" / "fonts"
    sources = {
        **MANUSCRIPT_LICENSES,
        "liberation-ofl.txt": template_fonts / "liberation" / "OFL.txt",
        "mathjax-apache-2.0.txt": template_dir / "node_modules" / "mathjax" / "LICENSE",
    }
    directory.mkdir()
    for name, source in sources.items():
        shutil.copy2(source, directory / name)


def build(manuscript: Manuscript, template_dir: Path, source: dict[str, str | bool | None]) -> None:
    rendering = load_template(template_dir)
    for tool in ("pandoc", "pandoc-crossref", PDF_COMPILER, "bibtex"):
        if shutil.which(tool) is None:
            raise ValueError(f"required manuscript tool is missing: {tool}")
    if not (template_dir / "node_modules" / "mathjax" / "tex-chtml.js").is_file():
        raise ValueError("prepare the Template's locked Node dependencies to render offline HTML")
    OUTPUT.parent.mkdir(exist_ok=True)
    # The Template local asset writer confines HTML output within its checkout.
    with (
        tempfile.TemporaryDirectory(prefix=".skills-manuscript-", dir=template_dir) as work,
        tempfile.TemporaryDirectory(prefix=".manuscript-", dir=OUTPUT.parent) as publication,
    ):
        stage = Path(work)
        sources = stage / "docs" / "manuscript"
        sources.mkdir(parents=True)
        yaml = importlib.import_module("yaml")
        settings = yaml.safe_load(manuscript.contents["config.yaml"])
        identifiers = archive_dois(settings)
        web = stage / "output" / "web"
        for name, content in stage_web_downloads(web, manuscript).items():
            if name == "05_reproduction.md":
                content += archive_statement(identifiers)
            (sources / name).write_text(content, encoding="utf-8")
        (sources / COVER).parent.mkdir()
        (sources / COVER).write_bytes(manuscript.cover)
        author = author_details(settings)
        if settings["metadata"].get("tagged_pdf") is not True:
            raise ValueError("enable Template's tagged PDF configuration")
        paper = settings["paper"]
        if (
            tuple(paper["frontmatter"]) != tuple(PLATES)
            or paper["cover"]["image"] != COVER.as_posix()
        ):
            raise ValueError(
                "Template cover and frontmatter must match the admitted source inventory"
            )
        cover_alt = paper["cover"]["alt"]
        if not isinstance(cover_alt, str) or not cover_alt.strip():
            raise ValueError("Template cover requires authored alternative text")
        figures = stage / "output" / "figures"
        figure_descriptions = draw_figures(manuscript, figures)
        config = rendering.RenderingConfig(
            manuscript_dir=str(sources),
            output_dir=str(stage / "output"),
            figures_dir=str(figures),
            pdf_dir=str(stage / "output" / "pdf"),
            web_dir=str(web),
            template_dir=str(template_dir / "infrastructure" / "rendering" / "templates"),
            web_asset_mode="local",
            enable_slides=False,
        )
        manager = rendering.RenderManager(config, manuscript_dir=sources, figures_dir=figures)
        sections = [sources / name for name in manuscript.contents if is_rendered_section(name)]
        pdf_path = manager.render_combined_pdf(sections, sources, "active-inference-skills")
        web_path = manager.render_combined_web(sections, sources, "active-inference-skills")
        bundle = Path(publication) / "bundle"
        bundle.mkdir()
        shutil.copy2(pdf_path, bundle / "active-inference-skills.pdf")
        shutil.copytree(
            web_path.parent, bundle / "web", ignore=shutil.ignore_patterns("_*.md", "*.log")
        )
        prepare_offline_html(bundle / "web" / "index.html", author)
        shutil.copytree(figures, bundle / "figures")
        copy_bundle_licenses(bundle / "licenses", template_dir)
        for name, data in manuscript.json_assets.items():
            if name not in HTML_DOWNLOADS:
                (bundle / name).write_bytes(data)
        pages = verify_bundle(
            bundle, manuscript, figure_descriptions, cover_alt, author, identifiers
        )
        if source_state() != source or load_manuscript().inputs != manuscript.inputs:
            raise ValueError("manuscript source changed during rendering; build again")
        artifacts = {
            path.relative_to(bundle).as_posix(): digest(path.read_bytes())
            for path in sorted(bundle.rglob("*"))
            if path.is_file()
        }
        write_json(
            bundle / "render-receipt.json",
            {
                "schema": "aii-manuscript-render/v1",
                "version": manuscript.version,
                "author": {
                    "name": author.name,
                    "affiliation": author.affiliation,
                    "email": author.email,
                    "orcid": author.orcid_url,
                },
                "source": source,
                "publication": identifiers,
                "template": {"version": TEMPLATE_VERSION, "commit": TEMPLATE_COMMIT},
                "toolchain": {
                    "python": platform.python_version(),
                    "matplotlib": importlib.metadata.version("matplotlib"),
                    "pandoc": command_output("pandoc", "--version").splitlines()[0],
                    "pandoc-crossref": command_output("pandoc-crossref", "--version").splitlines()[
                        0
                    ],
                    "lualatex": command_output(PDF_COMPILER, "--version").splitlines()[0],
                },
                "inputs": manuscript.inputs,
                "artifacts": artifacts,
                "pdf_pages": pages,
            },
        )
        install_bundle(bundle, Path(publication) / "previous")
    print(f"Rendered {pages} PDF pages and local HTML in {OUTPUT.relative_to(ROOT)}")


def install_bundle(bundle: Path, previous: Path) -> None:
    if OUTPUT.is_symlink() or (OUTPUT.exists() and not (OUTPUT / "render-receipt.json").is_file()):
        raise ValueError(f"refusing to replace an unrecognized output at {OUTPUT}")
    if OUTPUT.exists():
        OUTPUT.rename(previous)
    try:
        bundle.rename(OUTPUT)
    except OSError:
        if previous.is_dir():
            previous.rename(OUTPUT)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="check manuscript inputs without rendering"
    )
    parser.add_argument(
        "--template-dir", type=Path, help=f"checkout of docxology/template v{TEMPLATE_VERSION}"
    )
    args = parser.parse_args()
    if not args.check and args.template_dir is None:
        parser.error("rendering requires --template-dir")
    try:
        source = source_state() if not args.check else {}
        revision = source.get("revision")
        manuscript = load_manuscript(
            revision if isinstance(revision, str) and not source.get("dirty") else "main"
        )
        if args.check:
            print(
                f"Verified manuscript inputs for v{manuscript.version} and {len(manuscript.runs)} checks"
            )
        else:
            build(manuscript, args.template_dir.resolve(), source)
    except (
        ImportError,
        KeyError,
        OSError,
        RuntimeError,
        ValueError,
        subprocess.SubprocessError,
    ) as exc:
        print(f"render_manuscript: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
