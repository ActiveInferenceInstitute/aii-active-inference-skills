---
name: aii-author-skill
description: "Turn an existing public Institute workflow into an installable agent skill, choose reference versus adaptation terms, or validate a proposed manifest, prerequisite, source pin, and evidence claim."
---


# Author a reusable Institute skill

Budget 30 minutes to draft a skill with an existing reviewed source. Pick one task that an agent can recognize and one observable result a user can verify. For example, “predict what happens when sensory precision rises in the START Gaussian lab” has a concrete fixture, a documented output, and a narrow scope. [START Gaussian lab](https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/docs/guides/gaussian_perception_lab.md)

## Procedure

1. Check the catalogue for an existing solution. If the upstream procedure needs correction, update it at the source.
2. Resolve the input to a public commit and path. Record ownership, path-level terms, and evidence scope. Preserve notices and upstream identifiers when approved for adaptation.
3. Preview the draft in the Skills checkout. Give it a recognizable entrypoint and put longer commands or examples in linked reference files. Check that a standalone export contains all required files.
4. Test an in-scope request and a nearby out-of-scope request. Preserve actual observations separately from expected results.

## Check whether the task belongs in the catalogue

Compare “predict whether the posterior narrows when sensory precision rises” with “validate the GNN file used in my simulation.” The first belongs in the Gaussian lesson and the second belongs in model validation. Improve an existing entry when it already returns the needed result. A new entry needs a distinct input, procedure or output that a user can recognize.

Return the proposed intent, a nearby request that should select another skill, the pinned source and rights decision, the expected result, and the export check. The dry run establishes scaffold contents. A fixture result, a packaged file check, and a client discovery result each require their own observation.

## First check

Preview a draft for the existing Gaussian precision exercise. Compare its expected outputs against the installed Gaussian skill before adding an entry. If both return the same prediction and calculation, improve the existing procedure or its references. For a genuinely distinct operation, return the source and rights decision, the new output, a nearby request routed elsewhere, and the standalone export check.

## Choose a reference

- [Preview and qualify a skill draft](references/scaffold-and-check.md). Open for the exact scaffold command and native discovery checks.

## Inputs

- One reusable task and observable output
- Public source URL pinned to a reviewed revision
- Existing workflow, prerequisites, and path-level permissions

## Expected outputs

- Skill manifest and workflow draft for review
- Source and licensing decision
- Reproducible check or explicit reference qualification

## Sources

- <https://agentskills.io/specification>
- <https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/docs/workflows/education.md>
- <https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/docs/guides/gaussian_perception_lab.md>
