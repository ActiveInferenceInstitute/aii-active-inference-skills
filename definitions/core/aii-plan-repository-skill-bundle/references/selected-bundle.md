# Preview and stage an exact repository selection

Start from a reviewed catalogue and an empty staging directory. Choose `codex` for `.agents/skills`, `claude` for `.claude/skills`, or `portable` for `skills`. An exact repository selection already chooses the seed skills and their required closure.

```sh
aii-skills export --target portable --out ./review-bundle \
  --repository ActiveInferenceInstitute/FEP_Evolution --dry-run --json
```

Read `repository_selection` before acting. Record the repository and snapshot revision, `direct_skills`, `prerequisite_skills`, and the route IDs with their revision, runtime, qualification and `run_ids`. A missing route runtime stays unspecified. A route with no bound run remains a reference even if another route uses the same skill successfully.

| Destination state | Action |
| --- | --- |
| New or unchanged | Review the selected paths and apply when requested. |
| Upgradable managed files | Inspect the proposed edition and preview with `--upgrade`. |
| Modified, missing or conflicting files | Keep the destination intact and reconcile or stage a separate copy. |
| Pending recovery | Inspect the recorded state and use the documented managed installer path for recovery. |

For an authorized staged installation, repeat the reviewed command without `--dry-run`. Check the manifest's selected `SKILL.md`, reference and license hashes against the staged files. Count client discovery as a separate check. Existing unrelated skills can remain in the client directory.

## When a destination contains local material

Preview a second install over the same managed bundle and find one unchanged item, one proposed managed update, and any local skill that has no matching published ID. Compare their ownership and actual digests. If a managed reference was edited in place, stop before replacing it and document its path and difference. Record repository and skill IDs independently of the install folder.

## Check an upgrade that keeps all selected IDs

Record a previous receipt and a preview from a new catalogue edition for the same repository. Compare the direct and prerequisite IDs, the individual path digests, and the selected catalogue identity separately. Equal IDs mean the selection is stable. A changed reference digest still needs a managed update and verification. If the destination's actual digest differs from its last receipt, preserve the local edit and review the difference before applying an upgrade.
