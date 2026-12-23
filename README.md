# Active Inference Skills

Find a public active inference workflow, install it in an agent project, and see what the available evidence supports. The Active Inference Institute maintains this library for learners, modelers, practitioners, and reviewers. Its offline catalog connects 43 portable skills to public repositories, prerequisites, and recorded checks. Use the [route index](docs/reference/repository-routes.md) to choose a procedure and the [skill and evidence index](docs/reference/catalog-evidence.md) to check what was observed.

| What do you want to do? | Start here |
| --- | --- |
| Learn how observations change beliefs or how agents select policies | [Choose a learning path](docs/guides/learning-paths.md) or try the [worked visual exercises](docs/guides/worked-visuals.md). |
| Validate a model or compare inference results | [Find a model workflow](docs/reference/repository-routes.md) for GNN validation, model records, PyMDP, or RxInfer. |
| Apply a workflow to a concrete example | Explore the [applications pack](definitions/applications/README.md) for simulated games, federated beliefs, and seeded ecological control. |
| Audit a claim, dataset, or reproducibility receipt | Use the [research audit](definitions/research-audit/README.md) and [CogSec evidence](definitions/cogsec-evidence/README.md) packs and consult the [recorded evidence](evidence/README.md). |

## Choose a version

| Goal | Use | How to check |
| --- | --- | --- |
| Get the v0.4.0 CLI, bundles, manuscript or explorer | [v0.4.0 Zenodo edition](https://doi.org/10.5281/zenodo.25216384) | Compare the download with `SHA256SUMS` and the archive manifest |
| Install the earlier GitHub release | [v0.2.0 release](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/releases/tag/v0.2.0) | Compare the download with that release's checksums |
| Try reference lookup, the offline explorer or repository-specific exports | [Current checkout](#work-from-source) | Run `uv run --locked aii-skills --version` at the repository root and record the Git commit |

A checkout can be ahead of the published wheel. The [project metadata](pyproject.toml) identifies its version. Use the same CLI version for an export preview and the export itself. For an edited installation, compare against a fresh staging directory first.

## Install a release

Use Python 3.14 or 3.15 and [uv](https://docs.astral.sh/uv/). Download the wheel from the [v0.4.0 Zenodo edition](https://doi.org/10.5281/zenodo.25216384), compare its SHA-256 with `SHA256SUMS` from that edition, and install it from the download directory.

```sh
uv tool install ./aii_active_inference_skills-0.4.0-py3-none-any.whl
aii-skills --version
aii-skills verify
```

The same edition provides ZIPs that unpack directly into a client project and a standalone explorer that opens offline. See the [installation and discovery guide](docs/guides/installation.md) for each path.

## Find and install a workflow

Say you have a discrete Generalized Notation Notation (GNN) model and want to check it before inference. Use the route command to find the task, read the skill, then preview and install it in your own project.

```sh
aii-skills route "validate a discrete GNN model" --explain
aii-skills show aii-validate-gnn
aii-skills export --target codex --out ./model-project --skill aii-validate-gnn --dry-run
aii-skills export --target codex --out ./model-project --skill aii-validate-gnn
```

The export includes the skill's required prerequisites. Open or restart the agent in `model-project` to discover it. From the project, ask the agent to validate the model and explain the parser result. The skill points to the upstream validator and records what its checks cover.

Export refuses a destination with any symlinked component. On macOS pass the resolved path, for example `/private/tmp/...` rather than `/tmp/...`.

| Target | Discovery directory |
| --- | --- |
| `codex` | `.agents/skills/` |
| `claude` | `.claude/skills/` |
| `portable` | `skills/` |

Catalog lookup and export use bundled data offline. Individual workflows may require a specific toolchain, upstream checkout, or public input. Read the route and its prerequisites before running its commands.

## Prepare a bundle for an Institute repository

Use the current checkout to see which skills apply to a given repository and which prerequisites they include. Start with an empty staging directory and review the selection before making project changes.

```sh
uv run --locked aii-skills export --repository ActiveInferenceInstitute/ActInf_RxInfer \
  --target portable --out ./review/rxinfer --dry-run --json
```

The selection lists the repository's reviewed source revision, the direct and prerequisite skills, and the recorded checks associated with its task profiles. Unqualified profiles remain available as references. The [installation guide](docs/guides/installation.md) covers Codex, Claude Code, portable exports, and safe upgrades.

## Explore offline

Build the current checkout's interactive preview and open the resulting HTML file in a browser.

```sh
uv run --locked python scripts/build_skill_explorer.py --out dist/explorer/index.html
```

Filter routes by pack, runtime, and evidence status. Follow a route into its skill or exact run. The full tables are available with JavaScript disabled. The [static indexes](docs/reference/README.md) cover the same data.

## Browse the four packs

| Pack | Includes |
| --- | --- |
| [`core`](definitions/core/README.md) | Learning paths, perception and policy exercises, GNN modeling, mathematical checks, and repository bundles. |
| [`applications`](definitions/applications/README.md) | Seeded games, federated beliefs, ecological control, power replays, and waypoint trace audits. |
| [`research-audit`](definitions/research-audit/README.md) | Field-study aggregates, nanopublications, finite evolutionary models, source pins, figures, and evidence impact. |
| [`cogsec-evidence`](definitions/cogsec-evidence/README.md) | Citation integrity, claim provenance, source credibility, and version DOI verification. |

Export with no pack flags to install core. Select additional packs with repeated flags such as `--pack core --pack applications`. Use `aii-skills list --pack applications` to browse one pack. Each portable workflow has an entry-point `SKILL.md` and applicable license files. The current source also supplies local `references/` modules for specific commands, cases, and examples.

## Read the evidence and manuscript

[Try four controlled comparisons](evidence/controls/README.md) to check sequential learning, game scoring, cue probabilities and paper attribution. Each exercise separates an answer key from the observation and includes a way to detect a wrong answer.

A route identifies a relevant public procedure. A recorded check reports observations from a particular revision, input, and runtime. Read the supporting receipt before transferring a result to a new model, fixture, or environment. The [evidence guide](evidence/README.md) links to the ledger, replay instructions, and scope of recorded runs.

The companion manuscript explains how the library connects tasks, skills, and evidence. The [v0.4.0 Zenodo edition](https://doi.org/10.5281/zenodo.25216384) contains the tagged PDF, offline HTML bundle, and verified build assets. Use the [manuscript sources and render instructions](docs/manuscript/README.md) to rebuild it. The [concept DOI](https://doi.org/10.5281/zenodo.25216383) identifies the version family.

## Work from source

Use a trusted clone with Python 3.14 or 3.15. This example reads the bundled coin-flip reference without installing an agent skill or running the upstream inference model.

```sh
uv sync --locked
uv run --locked aii-skills --version
uv run --locked aii-skills list
uv run --locked aii-skills show aii-compare-inference --reference rxinfer-coin-flip
```

| Directory | Purpose |
| --- | --- |
| [`definitions/`](definitions/README.md) | Author skill metadata, workflows, reference modules, and routing rules here. |
| [`src/`](src/README.md) | CLI, installer, embedded catalog, and generated skill files. |
| [`docs/`](docs/README.md) | User guides, maintainer references, and manuscript sources. |
| [`evidence/`](evidence/README.md) | Public run records, replay recipes, and observed outputs. |
| [`scripts/`](scripts/README.md) and [`tests/`](tests/README.md) | Generation, qualification, packaging, and regression checks. |

See the [contributor guide](CONTRIBUTING.md) for the authoring and review workflow. Original material uses [Apache-2.0](LICENSE). The [third-party notices](NOTICE) identify source terms.

## Check the checkout

Run from the repository root with the locked development environment.

```sh
uv lock --check
uv run --locked python scripts/build_catalog.py --check
uv run --locked python scripts/check_repository_docs.py
uv run --locked python scripts/render_manuscript.py --check
uv run --locked python scripts/build_skill_explorer.py --out dist/explorer/index.html
uv run --locked aii-skills verify --release
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src
uv run --locked pytest --cov=aii_skills
```
