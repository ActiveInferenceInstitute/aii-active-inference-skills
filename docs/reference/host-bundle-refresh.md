# Refresh an existing repository skill bundle

Use the maintained catalog exporter to refresh a tracked portable bundle through the host repository’s normal review workflow. The planner compares SHA-256 digests against the prior tracked install manifest. It verifies separately inventoried host guides and leaves their contents and digests intact. Host notices, local skills outside managed directories, and other client discovery directories stay in place.

The planner supports a public repository-selection receipt beside the managed payload, including the original flat receipts and receipts with host metadata. It also supports an explicit-selection receipt beside a nested payload, such as `institute-skills/bundle-receipt.json` alongside `institute-skills/skills/`. The latter refreshes the recorded explicit skill IDs and their prerequisites. It carries forward the procedure-selection qualification and empty run list. The host keeps its current discovery path, including layouts such as `skills/` or `docs/skills/`.

## Prepare and verify

Start from a clean, reviewed Active Inference Skills source checkout. Use the full reviewed Git commits for the Skills source and the host checkout. For a managed repository, prepare and review the change in its authorized linked worktree. Run from the Skills source root.

```sh
uv run --locked python -m aii_skills.host_refresh \
  --checkout "$HOST_CHECKOUT" --bundle "$PORTABLE_PATH" \
  --repository "$OWNER_AND_REPOSITORY" \
  --host-commit "$HOST_COMMIT" --catalog-commit "$SKILLS_COMMIT" \
  --dry-run
```

Inspect the reported skill IDs and changed paths. A dry run reads both checkouts and verifies the patch in scratch. It requires no network and leaves the host’s files and index untouched. To save the checked patch, repeat the command with `--patch "$PATCH_PATH"` in place of `--dry-run`. Choose a new scratch path outside both checkouts. An unchanged bundle produces no patch.

Review the saved patch and confirm the host still has the reported commit. Under the host’s usual lease or equivalent review workflow, check and stage the patch from the same checkout.

```sh
git -C "$HOST_CHECKOUT" rev-parse HEAD
git -C "$HOST_CHECKOUT" apply --check --index -p2 "$PATCH_PATH"
git -C "$HOST_CHECKOUT" apply --index -p2 "$PATCH_PATH"
git -C "$HOST_CHECKOUT" diff --cached --stat
```

Run the host’s native checks before proposing the change. Review the skill files, install manifest, receipt, and any updated source link or newly added skill links in the host reader guide. Verify the exact integrated revision through the host repository’s usual closeout procedure.

## Resolve conflicts

`export --status` marks a changed skill as `host-refresh` instead of counting it as a direct upgrade when its directory includes intact host guides or its previous run is held only in a legacy selection receipt. This applies to `--repository`, `--pack` and `--skill`. Use the host planner to preserve those guides and reconcile the original evidence.

Use the host planner when `refresh-pins.json` declares a `manifest` field or an explicit-selection `skills/` bundle has a sibling `bundle-receipt.json`. A direct export cannot change a pinned install manifest, even if no skill files would change. A receipt-only pin does not block changes that leave the receipt intact. If a receipt or pin is restored during an interrupted export, recovery checks ownership before replacing each remaining skill and the manifest. Review the pending transaction in the host's normal recovery procedure before planning a refresh.

On a multi-skill route, the run belongs to the skill recorded in the host's **original catalog revision**, not a later use of its run ID. The planner and exporter read only local Git history. Without that revision (including when running from a wheel), a shared run can still identify its owner when exactly one skill appears on every prior route that lists it. Otherwise the whole route is protected, and a current run with the same ID does not establish ownership. Upgrading a different skill does not turn a legacy receipt into managed evidence.

If an earlier public export added a skill to the tracked manifest but not the selection receipt, the planner can reconcile the receipt when that skill is still selected and its tracked files match the current catalog exactly. Upgrade any differing skill outside the receipt separately before planning. The host planner does not overwrite such a skill.

The planner stops at a missing or edited managed file, a changed host guide, an unexpected file inside a managed skill, an existing exporter transaction, a staged bundle edit, or a collision with a newly selected skill ID. Resolve the specific conflict in the host’s normal review workflow and rerun the preview from the resulting commit. Review any removal of a previously selected skill separately.

A failed planning run leaves the checkout untouched. If the host changes between planning and staging, regenerate the patch from the newly reviewed base. The planner checks the Git patch against its worktree and index before saving it. Use the host’s normal Git recovery procedure if staging itself is interrupted.

## Review workflow evidence in the reader guide

Check `reader_rows` alongside the patch. The planner matches the skill table and the **Choose a workflow** list against the prior payload and selection. When both match, it derives titles, the first expected output, roles, URLs, runtime, qualification and recorded runs from the new export. A route can change from a documentary reference to a checked run while a second route stays documentary.

For a bundle with [managed export evidence](../guides/installation.md#prepare-a-repository-specific-bundle), the preview also shows `evidence_history`. A new repository install records an empty `evidence` object in the install manifest if every route is documentary. A later refresh can record the first compatible run and update the receipt and generated guide rows without changing any skill files. Once the patch is applied, `export --status --repository` reports that association from the updated manifest.

Changed reference bytes do not keep an earlier pass; the earlier result stays in the managed manifest at its original source revision. For an older bundle whose manifest has no `evidence` key, the planner does not reconstruct managed bindings from the selection receipt. If covered files change, the run no longer appears on any selected route, or its owner is different or unconfirmed, the original claim remains under `legacy_evidence` with every original route, catalog revision, and host commit. A retired run ID does not qualify the current workflow, even if a later catalog reuses it.

Generated workflow rows now use `Catalog status` to meet the language model project's spelling check. An exact prior block using `Catalogue status` upgrades on refresh. A mixed block or a locally annotated row stays in place for review. Compare run identifiers and commands with the pinned evidence when checking wording changes.

- `updated` or `unchanged` means the two generated sections were recognized. Review the changed rows against the new receipt.
- `review-format` leaves these rows for a maintainer to reconcile. Check any locally edited evidence text before merging. Legacy guides keep their existing source revision and additional procedure link updates.
- `absent` means there is no reader guide. `explicit-selection` means the selection has no repository route table.

For generated guides, the planner updates the catalog pin only in an exact **Install or refresh** template. `reader_guide_review` identifies sections that are missing or need a maintainer’s review. Commented and fenced examples, historical links, host-authored paragraphs, and separately inventoried local guides retain their bytes.

## Declare host-owned digest pins

If a native audit pins the manifest or selection receipt, commit a reviewed `refresh-pins.json` beside the bundle reader guide before previewing. For example, a repository with a public `skills/README.md` can add `skills/refresh-pins.json` with the following content.

```json
{
  "schema": "aii-host-pins/v1",
  "path": "tools/audit_folder_docs.py",
  "format": "python-constants",
  "fields": {"manifest": "INSTALL_SHA256", "receipt": "SELECTION_SHA256"},
  "command": ["python", "tools/audit_folder_docs.py"]
}
```

The path identifies one tracked regular file from the repository root, outside the payload. Declare either or both fields. Choose `python-constants` for unique top-level literal assignments or `json-fields` for unique top-level string entries. Use plain identifiers and lowercase SHA-256 hex strings. Unsupported syntax, stale digests, duplicate keys and local edits to the validator stop planning.

Inspect each `host_pins.pins` pair. The previous digest must match the actual tracked bytes. The candidate reflects the exact proposed manifest or receipt. The planner parses the candidate again and stops if the effective top-level pin differs from the proposed digest. Status `review` includes the literal replacements in the patch. Status `unchanged` needs no pin change. Status `undeclared` means the planner has no authority to change a validator.

The command is display-only. Read the native audit and review its command before running it in the staged host. Compare the staged changes, rerun the native audit and check that a modified portable file still fails in a disposable fixture. The planner never imports or executes host code.
