---
name: aii-audit-route-evidence
description: "Audit an Active Inference Skills task profile and check whether its bound receipts support the advertised route qualification. Compare route IDs, exact revisions, runtimes and run outcomes without transferring evidence between adjacent profiles."
---


# Audit route evidence coverage

Use this workflow when deciding whether a catalogue route's recorded evidence covers a requested operation. Pin the catalogue edition and choose an exact task profile. Keep the repository, skill and route IDs separate.

## Procedure

1. Read the named profile and each bound run. Match the upstream repository, exact source revision, and owning skill. Compare the recorded fixture, command and runtime to the requested operation. Keep a missing field visible.

2. Derive route qualification from its bound runs. Failure takes precedence over unavailable, then pass. An empty set of bound runs qualifies as a reference. State whether a qualification is computed by the catalogue or independently verified in this audit.

3. Return the route ID, source, runtime, matched run IDs and outcomes, qualification and evidence gap. Identify any difference between these records and the scope the user asked about.

## First check

Compare the offline G2P profile with the connected trace profile and record the exact route and each bound receipt. Then keep the offline route ID and change the requested input from its recorded word to an arbitrary corpus. Preserve the catalogue qualification at its recorded scope and return an evidence gap for the requested corpus. There is no need to downgrade or borrow a sibling's result.

## Choose a reference

- [Review two profiles that share a skill](references/profile-evidence.md). Use the direct catalogue commands and result table.

## Inputs

- Reviewed Skills catalogue edition and one or more exact route IDs
- Requested runtime, operation and any run IDs claimed in support

## Expected outputs

- Route-by-route report with pinned source, runtime, bound run IDs and observed outcomes
- Recomputed qualification and the smallest evidence gap that affects the requested claim

## Sources

- <https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/42fc7fab55144616457e82c4e5cfa20d7a72bc00/docs/reference/architecture.md>
- <https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/42fc7fab55144616457e82c4e5cfa20d7a72bc00/src/aii_skills/catalog.py>
- <https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/42fc7fab55144616457e82c4e5cfa20d7a72bc00/src/aii_skills/routing.py>
- <https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/42fc7fab55144616457e82c4e5cfa20d7a72bc00/evidence/runs.json>
