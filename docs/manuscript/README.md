# Active Inference Skills manuscript

*A portable library for learning, modeling, application, and audit* explains how a reader can choose a procedure, run it at a known revision, and inspect the evidence behind its result. Read the [published PDF](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/releases/download/v0.2.0/active-inference-skills.pdf) or the [published offline HTML bundle](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/releases/download/v0.2.0/active-inference-skills-manuscript.zip). To preview this source revision, build it using the instructions below.

| PDF page | Source | What it shows |
| --- | --- | --- |
| 1 | [Cover illustration](assets/cover.png) and [publication settings](config.yaml) | The observation and action loop, with selectable title and author text |
| 2 | [From a question to a workflow](00a_workflow.md) | Routing a discrete GNN validation question to a pinned procedure |
| 3 | [How the skill packs connect](00b_package.md) | Pack sizes and declared links to prerequisite skills |
| 4 | [From a run to a claim](00c_evidence.md) | How the retained perception transfer record supports a fixture-bound claim |
| 5 | [Written abstract](00_abstract.md) | The library's scope, contribution, and evidence limits |

Continue with [library design](02_design.md), [workflows](03_workflows.md), [recorded observations](04_evidence.md), [reproduction](05_reproduction.md), and [limitations](06_limitations.md). The [run ledger](../../evidence/runs.json) carries the exact records underlying the selected figures. [Plate source](../../scripts/manuscript_plates.py) generates their images and descriptions at render time.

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

The builder stages the sources and figures, then runs Template's native PDF and HTML writers. It verifies the first five PDF pages, the figure alternative text in the tagged PDF, and the local resources and alternatives in the HTML. Open `dist/manuscript/web/index.html` with `web/` and `figures/` kept together. The PDF, catalog and route snapshots, complete linked ledger, retained learning fixture and observation, and licenses are also under `dist/manuscript/`. See the [worked visual guide](../guides/worked-visuals.md) to interpret the three learning examples. The render receipt records the source revision and worktree state when available, the toolchain, and SHA-256 hashes of inputs and artifacts.

To enable the local MathJax speech worker in Chromium when reviewing the offline HTML, serve the extracted bundle on loopback and open `http://127.0.0.1:8000/web/index.html`. The worker uses files from the bundle.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist/manuscript
```
