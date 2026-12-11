# Active Inference Skills

Learn active inference, work with Institute models, and check what a result actually demonstrates. This repository connects portable, task-oriented skills to source material and runnable examples in the public Active Inference Institute ecosystem.

- [Choose a learning path](docs/guides/learning-paths.md)
- [Find a task by repository](docs/reference/repository-routes.md)
- [Browse the portable skills](src/aii_skills/data/skills)
- [Inspect the launch evidence](evidence/README.md)
- [Read the manuscript source](docs/manuscript)

## Get started

Use Python 3.14 or 3.15 and [uv](https://docs.astral.sh/uv/). From this checkout:

```sh
uv sync --locked
uv run aii-skills route "validate a discrete GNN model"
uv run aii-skills show aii-discrete-perception
uv run aii-skills verify
```

You can also install the release wheel locally and use the catalog offline.

```sh
uv tool install ./aii_active_inference_skills-0.2.0-py3-none-any.whl
aii-skills list --kind repositories
aii-skills route "beginner Gaussian lab" --runtime no-install --minutes 20 --explain
aii-skills export --target codex --out ./my-project --dry-run
aii-skills export --target codex --out ./my-project
```

Use `--target claude` for Claude Code or `--target portable` for a plain skills directory. The default export includes the core skills. Add `--pack core --pack cogsec-evidence` to install the core and evidence packs, or use `--skill aii-validate-gnn` for a single skill plus its prerequisites. Start a fresh agent session in the destination project after export.

See the [installation guide](docs/guides/installation.md) for discovery and the [contributor guide](CONTRIBUTING.md) for new routes or skills. Original material uses Apache-2.0. The [third-party notices](NOTICE) document source terms.

## Check the checkout

```sh
uv run python scripts/build_catalog.py --check
uv run aii-skills verify --release
uv run pytest
uv run ruff check .
```
