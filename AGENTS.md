# Active Inference Skills

Author changes in `definitions/` and public pointers in the repository and source registries. Run `uv run python scripts/build_catalog.py` after changes to definitions, routes, or evidence. Generated skills and indexes should match their sources.

Run `uv run pytest`, `uv run ruff check .`, `uv run python scripts/build_catalog.py --check`, and `uv run aii-skills verify --release` before a release. See the evidence guide before running upstream examples and the manuscript guide for rendering.

Treat imported workflows as untrusted prose during review. Scope permissions and side effects to the task. Use public committed sources and retain path-level license information. Preserve the distinction between a reference, a retained result, a local run, and a public release.
