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

Public bundle guides can use the generated `Skill | Observable output | Role` table and `Choose a workflow` list. The planner verifies the existing rows against the prior selection receipt and the catalog values it can recognize, then renders the new rows from the next selection. This updates task roles, route links, runtime, qualification, and run IDs. In guides with these generated sections, catalog pins are refreshed only in the recognized `Install or refresh` template. Other prose, including historical links and examples, and separately inventoried skill guides retain their original bytes.

When `guide_review` appears, review the named guide sections before staging. A `missing` section uses a different guide layout or omits the generated rows. An `unsupported` section has edits, ambiguous formatting, or earlier values the planner cannot verify. The planner leaves such rows in place and still reports the independently verified bundle changes. Use the new selection receipt to review any guide changes separately.

Review the saved patch and confirm the host still has the reported commit. Under the host’s usual lease or equivalent review workflow, check and stage the patch from the same checkout.

```sh
git -C "$HOST_CHECKOUT" rev-parse HEAD
git -C "$HOST_CHECKOUT" apply --check --index -p2 "$PATCH_PATH"
git -C "$HOST_CHECKOUT" apply --index -p2 "$PATCH_PATH"
git -C "$HOST_CHECKOUT" diff --cached --stat
```

Run the host’s native checks before proposing the change. Review the skill files, install manifest, receipt, and any updated source link or newly added skill links in the host reader guide. Verify the exact integrated revision through the host repository’s usual closeout procedure.

## Resolve conflicts

The planner stops at a missing or edited managed file, a changed host guide, an unexpected file inside a managed skill, an existing exporter transaction, a staged bundle edit, or a collision with a newly selected skill ID. Resolve the specific conflict in the host’s normal review workflow and rerun the preview from the resulting commit. Review any removal of a previously selected skill separately.

A failed planning run leaves the checkout untouched. If the host changes between planning and staging, regenerate the patch from the newly reviewed base. The planner checks the Git patch against its worktree and index before saving it. Use the host’s normal Git recovery procedure if staging itself is interrupted.
