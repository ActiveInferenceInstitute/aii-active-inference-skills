# Install and export skills

Install the release wheel with `uv tool install PATH_TO_WHEEL`, or download the corresponding skills ZIP and extract its contents to the root of a project you control. Compare release files with `SHA256SUMS`. Python 3.14 and 3.15 support the CLI. Workflow commands use their own upstream toolchains.

## Use the CLI

```sh
aii-skills list --pack core
aii-skills list --kind repositories --category apply
aii-skills route "geospatial H3 free energy"
aii-skills show GEO_INFER
aii-skills show aii-run-spatial-inference --json
aii-skills sources plan --online --strict
aii-skills repositories plan --online
aii-skills route "beginner Gaussian lab" --audience beginner --minutes 20 --runtime no-install --explain
aii-skills verify
```

The route ranker matches names, descriptions, and declared terms. Start with the highest-scoring tasks, then check prerequisites and evidence. An empty result means the catalog had no matching route for the supplied terms.

## Read a skill reference in this checkout

Use this command to read a reference from the current checkout without exporting a skill. The CLI verifies the packaged reference against the catalog. Use the reference filename without `.md`.

```sh
uv run --locked aii-skills show aii-compare-inference --reference rxinfer-coin-flip
```

Use the [offline explorer](../reference/README.md#open-the-offline-explorer) for route and skill lookup without a configured CLI installation.

## Install into a client project

```sh
aii-skills export --target codex --out ./lesson-project --dry-run
aii-skills export --target codex --out ./lesson-project
aii-skills export --target claude --out ./lesson-project --pack core --pack cogsec-evidence
```

The Codex and Claude Code targets use `.agents/skills/` and `.claude/skills/` respectively. The portable target uses `skills/`. Each folder has a standard `SKILL.md` and applicable license files. Exports of the current source also include its linked `references/` modules. Exports include hard prerequisites, leave byte-identical installations in place, and stop if an existing skill has been edited. Use `export --status` to inspect an installation and `export --upgrade --dry-run` to preview replacement of unchanged managed files. Apply that preview with `export --upgrade` from the same CLI version. A clean managed v0.2.0 install can upgrade to the modular layout with the newer CLI. Keep an edited or older untracked installation in place and export to a separate staging directory to compare it. Optional archives can be combined in the same project because their shared prerequisites contain the same bytes. Open the project or start a fresh session after changing the files. [Agent Skills format](https://agentskills.io/specification) · [Codex discovery](https://developers.openai.com/codex/skills) · [Claude Code discovery](https://code.claude.com/docs/en/skills)

Try “Explain the expected posterior change in the Step-by-Step shaded-disc exercise, then show me how to check it.” Review the suggested inputs and commands before running them.
