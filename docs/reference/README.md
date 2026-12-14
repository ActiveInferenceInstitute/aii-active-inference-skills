# Catalog and release references

- [Public repository routes](repository-routes.md) lists each task, access requirements, expected output, and related skills.
- [Skills and recorded evidence](catalog-evidence.md) traces a result to its run, pinned source, and replay instructions.
- [Architecture](architecture.md) explains the catalog data and source intake. Follow the [release procedure](release.md) to build a candidate.

## Open the offline explorer

Run this from the checkout and open `dist/explorer/index.html` in a browser. You can move that single file to another machine.

```sh
uv run --locked python scripts/build_skill_explorer.py --out dist/explorer/index.html
```

The page contains all route, skill, and evidence records at build time. The filters only change which routes are visible. A passing route, a skill with recorded runs, and a run are separate measures. The page works without a connection and provides the unfiltered catalog with JavaScript disabled.

[Follow-up work](follow-up.md) collects open qualification proposals.

[Refresh an existing repository skill bundle](host-bundle-refresh.md) using the tracked file inventory and the host’s review workflow.
