# Active Inference Skills manuscript

*A portable library for learning, modeling, application, and audit* describes the design of the reference library, the kinds of work each pack supports, and the evidence a reader needs to evaluate a result. This edition is authored by Daniel Ari Friedman, Active Inference Institute. [ORCID record](https://orcid.org/0000-0001-6232-9096)

The public release includes a [published PDF](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/releases/download/v0.2.0/active-inference-skills.pdf) and [offline HTML bundle](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/releases/download/v0.2.0/active-inference-skills-manuscript.zip). Build this edition using the instructions below.

| PDF page | Source | What it shows |
| --- | --- | --- |
| 1 | [Cover illustration](assets/cover.png) and [publication settings](config.yaml) | A perception–action loop leads from specification to trace and a scoped claim |
| 2 | [Skill atlas](00a_workflow.md) | Pack sizes, declared prerequisites, and examples of what each pack produces |
| 3 | [Workflow comparison](00b_package.md) | How two task requests select, compose, and hand off different skills |
| 4 | [Evidence coverage](00c_evidence.md) | How to read the ledger denominators, distinguish trace routes and follow a changed premise |
| 5 | [Written abstract](00_abstract.md) | The library's scope, contribution, and evidence limits |

Continue with [library design](02_design.md), [worked cases](03_workflows.md), and the [skill-by-skill inventory](07_skill_inventory.md) for the inputs, outputs, prerequisites, linked routes and recorded checks of every skill. The [background](01_context.md) grounds the filtering example in active inference and message passing. The [evidence synthesis](04_evidence.md) explains the catalogue denominators, and the [evaluation protocol](06_limitations.md) specifies outcomes for future retrieval, execution, and transfer studies. The [run ledger](../../evidence/runs.json) carries the records underlying the selected figures. The [plate source](../../scripts/manuscript_plates.py) generates their images and descriptions at render time. The [cover source](../../scripts/manuscript_cover.py) regenerates the authored cover with the same plotting environment.

## Check and render

Run the source check from the skills checkout. It validates source and figure bindings, checks the evidence records, and resolves manuscript values from package and evidence data.

```sh
uv run python scripts/render_manuscript.py --check
```

Use [Template v5.0.0](https://github.com/docxology/template/releases/tag/v5.0.0), Pandoc and a pandoc-crossref built for that Pandoc version, LuaLaTeX with PDF tagging support, BibTeX, and Node.js 24. The tagged PDF build was verified with TeX Live 2026. From the skills checkout, prepare a clean Template checkout with its locked dependencies.

```sh
git clone --depth 1 --branch v5.0.0 https://github.com/docxology/template.git ../template
uv sync --project ../template --locked --no-default-groups --no-install-project
npm exec --yes --package npm@11.20.0 -- npm ci --ignore-scripts --prefix ../template
../template/.venv/bin/python scripts/render_manuscript.py --template-dir ../template
```

The builder stages the sources and figures, then runs Template's native PDF and HTML writers. It verifies the first five PDF pages, the tagged figure descriptions, and the author details and local resources in the HTML. Open `dist/manuscript/web/index.html` with `web/` and `figures/` kept together. The bundle includes the PDF, the full run ledger, catalog and route snapshots, a machine-readable `skill-inventory.json`, the retained learning fixture and observation, and licenses. See the [worked visual guide](../guides/worked-visuals.md) to interpret the three learning examples. The render receipt records the source revision, toolchain, and SHA-256 hashes of inputs and artifacts.

For an archived edition, set Template's `publication.version_doi` and `version_record` to the edition record, and `publication.doi` to the concept DOI when assigned. Rendering checks the resulting PDF and HTML links and records the identifiers in the receipt. Confirm public resolution against the archived artifact manifest as part of the edition's release review.

To enable the local MathJax speech worker in Chromium when reviewing the offline HTML, serve the extracted bundle on loopback and open `http://127.0.0.1:8000/web/index.html`. The worker uses files from the bundle.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist/manuscript
```

## Check the PDF structure after rendering

The builder requires one document element containing the cover, all three
plates and the body. Each of the six figures must retain its authored
description in reading order. A tagging flag alone cannot reveal whether
plates and body text accidentally became siblings of the document.

Inspect the delivered edition with Poppler after a renderer change. Keep
the listing separate from the PDF and review any diagnostics on standard
error.

```sh
pdfinfo -struct dist/manuscript/active-inference-skills.pdf > dist/structure.txt
```

The [PDF preamble](preamble.md) accounts for the renderer placing each
plate in a minipage inside a horizontal box. There is no outer paragraph
for that minipage to close. Paragraph tagging resumes inside the plate.
The replay steps have decimal markers and the bibliography has no visible
markers. Review these list attributes again when adding a new list style.

Compare selectable text, page images, bookmark destinations and the six
figure descriptions against the previous edition. Check the headings,
links and mathematics with an assistive reader. A clean structure listing
cannot establish the quality of the reading experience.
