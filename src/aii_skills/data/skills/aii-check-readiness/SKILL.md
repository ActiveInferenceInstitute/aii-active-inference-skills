---
name: aii-check-readiness
description: "Measure documentation, agent, repository metadata, and local gate readiness for a public Institute repository using the organization standard."
---


# Check Institute repository readiness

Use the Institute's organization-wide criterion catalogue and checker from a pinned `.github` checkout. For a current audit, inspect the target repo's actual tracked files and `.aii/readiness.json` declarations. Identify the public target, revision, checkout state, relevant assessment date, and catalogue revision. Check local commands only for reviewed public source in a suitable isolated environment. [Readiness standard](https://github.com/ActiveInferenceInstitute/.github/blob/4c20bcb63022cff16614cc6568ce71f4a2b8f4a6/docs/reference/standard.md)

## Measure one repository

Run from the standards checkout after following its locked setup. Replace the owner/repo and path with the reviewed target identity. A report command describes the measured criteria. The gate command gives an independent verdict.

```sh
uv sync --frozen
uv run --frozen python scripts/check_readiness.py --repo OWNER/REPO --path PATH_TO_REPO --json
uv run --frozen python scripts/check_readiness.py --repo OWNER/REPO --path PATH_TO_REPO --check
```

Where GitHub criteria are allowed and relevant, add `--github` to admit the authenticated read of configured endpoints and document its effect. Record whether those criteria were measured. Pass an explicit `--today YYYY-MM-DD` when reproducing the status of dated waivers. [Checker commands and exit codes](https://github.com/ActiveInferenceInstitute/.github/blob/4c20bcb63022cff16614cc6568ce71f4a2b8f4a6/docs/reference/checker.md)

## Read the findings

| Outcome | What it records |
|---|---|
| `pass` | The declared criterion was measured and satisfied. |
| `fail` | The criterion was measured and its requirement failed. |
| `waived` | An applicable, valid recorded waiver converted a failure. |
| `not-applicable` | The catalogue excludes the criterion for this assessment. |
| `unavailable` | The checker lacks a required measurement. Report the reason and whether it blocks gate certification. |

The `--check` gate documents exit `0` for satisfied, waived or inapplicable blocking criteria, `1` for failure, `2` for usage or configuration error, and `3` for unavailable evaluation that blocks certification. Distinguish hosting availability from actual local command results. If the target's native local gates were requested, record their commands, exit outcomes and source revision separately from the readiness checker. [Criterion and gate reference](https://github.com/ActiveInferenceInstitute/.github/blob/4c20bcb63022cff16614cc6568ce71f4a2b8f4a6/docs/reference/checker.md)

## Keep the public report scoped

The published ledger is a dated snapshot. Follow its generation and boundary rules if an authorized operator prepares an updated public projection. A single-repository audit can cite the public ledger and exact local findings without copying raw fleet data. For each actionable criterion, record the path and a concise next change the repository owner can test. [Public ledger](https://github.com/ActiveInferenceInstitute/.github/blob/4c20bcb63022cff16614cc6568ce71f4a2b8f4a6/standards/public-ledger.json) · [Ledger publication and scope](https://github.com/ActiveInferenceInstitute/.github/blob/4c20bcb63022cff16614cc6568ce71f4a2b8f4a6/docs/reference/ledger.md)

## Inputs

- Public repository identity and checkout path
- Pinned readiness catalogue and evaluation date
- Optional public GitHub access for API criteria

## Expected outputs

- Readiness report by criterion and tier
- Gate verdict with failures, waivers, and unavailable checks

## Sources

- <https://github.com/ActiveInferenceInstitute/.github/blob/4c20bcb63022cff16614cc6568ce71f4a2b8f4a6/docs/reference/standard.md>
- <https://github.com/ActiveInferenceInstitute/.github/blob/4c20bcb63022cff16614cc6568ce71f4a2b8f4a6/docs/reference/checker.md>
- <https://github.com/ActiveInferenceInstitute/.github/blob/4c20bcb63022cff16614cc6568ce71f4a2b8f4a6/docs/reference/ledger.md>
- <https://github.com/ActiveInferenceInstitute/.github/blob/4c20bcb63022cff16614cc6568ce71f4a2b8f4a6/standards/public-ledger.json>
