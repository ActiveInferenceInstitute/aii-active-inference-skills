# Contributing

Start from the [architecture and evidence guide](docs/reference/architecture.md). Improve the existing upstream entry point if its procedure is inaccurate. Contribute a skill here when users need a reusable method or a clear way to select and combine upstream tools.

To preview a new draft using an already-reviewed public pin, use `aii-skills author <skill-id> --title TITLE --category model --source PINNED_GITHUB_BLOB_URL --dry-run`. Run the command again without the preview flag to write it. Add a reviewed source and clear its draft status before generation.

1. Add or update a manifest and workflow under an authored pack in `definitions/`. Describe when to use it, the required inputs, an observable output, and what the result supports. Use stable, descriptive identifiers and put hard prerequisites in the manifest.
2. Add the public source and a repository route where relevant. Verify the entry-point path at the exact revision. For a renamed repository, keep its GitHub ID and update the display name and reference. For archived repositories, use a historical route and cite a successor when available.
3. Review license terms at the path. Use reference mode when copying rights are uncertain. For an adaptation, identify the changes, preserve the copyright and notices, and review the approved text before rendering it into an agent skill.
4. Add or update a replay record if the procedure has been executed. Include the exact source revision, command, toolchain, input digest, expected result, and observed output. Describe external requirements when a run is unavailable.
5. Regenerate with `uv run python scripts/build_catalog.py`. Run the [checkout checks](README.md#check-the-checkout) and review generated changes before opening a PR.

Use the repository and task as the title for follow-up issues. State the user goal, current public route, relevant pins, missing evidence, a reproducible check, and acceptance criteria.
