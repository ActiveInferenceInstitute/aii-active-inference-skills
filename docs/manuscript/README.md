# Manuscript

*Active Inference Skills* documents the public skills library, its source and provenance model, and the observations supporting a release. The numbered Markdown sections and the bibliography are the canonical manuscript sources. The companion PDF and HTML are rendered into `dist/manuscript/`.

Validate sources and data bindings with `uv run python scripts/render_manuscript.py --check`. The check reads the project version in `pyproject.toml`, the public inventory in `src/aii_skills/data/repositories.json`, and the recorded observations in `evidence/runs.json`. It checks section order, cross-references, citation keys, and replacement of all manuscript variables. Changes to data require regenerating the manuscript, figures, and receipt.

For PDF and HTML, prepare the [released Template v5.0.0](https://github.com/docxology/template/releases/tag/v5.0.0), Pandoc and its matching pandoc-crossref filter, XeLaTeX, BibTeX, and Node.js 24. From the skills checkout, prepare the Template checkout's locked toolchain and run the manuscript script with its interpreter.

```bash
git clone --depth 1 --branch v5.0.0 https://github.com/docxology/template.git ../template
uv sync --project ../template --locked --no-default-groups --no-install-project
npm exec --yes --package npm@11.20.0 -- npm ci --ignore-scripts --prefix ../template
../template/.venv/bin/python scripts/render_manuscript.py --template-dir ../template
```

The renderer checks the exact Template revision and stages sources and figures outside the canonical manuscript directory. Keep `web/` and `figures/` together when distributing the local HTML bundle. `render-receipt.json` records input and artifact SHA-256 checksums, software versions, and the manuscript toolchain. The recorded runs are also included with the bundle so readers can inspect exact expected and observed values.

Read [Reproduction](05_reproduction.md) for what each evidence field means and [Limitations](06_limitations.md) for the evidence boundaries.
