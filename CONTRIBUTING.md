# Contributing

Start from the [architecture and evidence guide](docs/reference/architecture.md). Improve the existing upstream entry point if its procedure is inaccurate. Contribute a skill here when users need a reusable method or a clear way to select and combine upstream tools.

To preview a new draft using an already-reviewed public pin, use `uv run --locked aii-skills author <skill-id> --title TITLE --category model --source PINNED_GITHUB_BLOB_URL --dry-run`. Run the command again without the preview flag to write it. Add a reviewed source and clear its draft status before generation.

1. Add or update `skill.json` and `workflow.md` under an [authored pack](definitions/README.md). Keep task selection, inputs, permissions, core steps, and result limits in the workflow. Put optional commands, examples, and alternative cases in linked `references/<name>.md` files. Use stable identifiers and declare hard prerequisites in the manifest.
2. Add the public source and a repository route where relevant. Verify the entry-point path at the exact revision. For a renamed repository, keep its GitHub ID and update the display name and reference. For archived repositories, use a historical route and cite a successor when available.
3. Review license terms at the path. Use reference mode when copying rights are uncertain. For an adaptation, identify the changes, preserve the copyright and notices, and review the approved text before rendering it into an agent skill.
4. Add or update a replay record if the procedure has been executed. Include the exact source revision, command, toolchain, input digest, expected result, and observed output. Describe external requirements when a run is unavailable.
5. Add or update the local README and AGENTS guides for affected directories. Regenerate with `uv run --locked python scripts/build_catalog.py`. The generated files show what a client will read. Run the [checkout checks](README.md#check-the-checkout) and review the source and generated changes together before opening a PR.

When you rename or remove a reference, update the workflow links and remove the old generated module under `src/aii_skills/data/skills/<skill-id>/references/` before regenerating. The catalog check flags stale modules in the package.

Use the repository and task as the title for follow-up issues. State the user goal, current public route, relevant pins, missing evidence, a reproducible check, and acceptance criteria.
