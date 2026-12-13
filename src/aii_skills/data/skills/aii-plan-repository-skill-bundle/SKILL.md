---
name: aii-plan-repository-skill-bundle
description: "Select and preview the skill bundle for an exact public Institute repository. Inspect task profiles, prerequisite closure, export layout and managed-file conflicts before staging an installation."
---


# Plan a repository skill bundle

Use the installed catalogue or a reviewed local Skills checkout. Identify the exact public Institute repository, the target client and the intended destination. For an archived, unknown or unlisted repository, inspect the source separately before authoring a route.

## Procedure

1. Preview the exact repository export with `--repository`, `--dry-run` and `--json`. Inspect `repository_selection` for the catalogue revision, route IDs, direct skills and additional prerequisites. Review each route's qualification within its own runtime.

2. Use `--status --json` to inspect an existing destination. Preserve modified and conflicting files. Use the documented upgrade operation only for a reviewed managed selection, or choose an empty staging project.

3. If the user requested an installation, apply the reviewed selection to the intended target. Verify the managed manifest and selected paths, then use client discovery when available.

## First check

Preview FEP Evolution and inspect how the finite-population skill brings in the comparison and GNN validation prerequisites. Report direct selection and transitive prerequisites separately. Installation establishes the procedures and local modules available to the client. Route qualification still depends on the associated receipts.

## Choose a reference

- [Preview and stage an exact repository selection](references/selected-bundle.md). Use the command sequence, report fields and collision cases.

## Inputs

- Canonical public Institute repository in OWNER/REPO form
- Reviewed Skills catalogue edition, target client and destination directory

## Expected outputs

- Direct skills, required prerequisite skills and route qualifications for the named repository
- Per-path export status and a verified staged bundle or documented conflicts

## Sources

- <https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/42fc7fab55144616457e82c4e5cfa20d7a72bc00/docs/guides/installation.md>
- <https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/42fc7fab55144616457e82c4e5cfa20d7a72bc00/src/aii_skills/catalog.py>
- <https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/42fc7fab55144616457e82c4e5cfa20d7a72bc00/src/aii_skills/export.py>
