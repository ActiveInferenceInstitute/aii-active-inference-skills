# Architecture and evidence

`definitions/<pack>/<id>/` holds each skill’s manifest and workflow. The catalog generator validates IDs, resolves hard prerequisites, renders standard frontmatter, and inserts sources and expected outputs. All installable forms use the same rendered files.

## Catalog records

Repository entries live in `src/aii_skills/data/repositories.json`. A public upstream row has an immutable GitHub repository ID, full name, default branch, reviewed commit, status, category, path, task, prerequisites, expected output, qualification, and related skills. The self row represents this catalog. For a full inventory refresh, paginate the organization’s public repository API, compare IDs, review changes with the default-branch trees, and regenerate the index. The local verifier checks record consistency and the packaged content digests.

Skill manifests carry an ID, title, description, category, keyword list, prerequisites, inputs, outputs, and sources. The package contains core and optional CogSec Evidence packs. The CLI uses these terms for offline ranking.

## Modular intake

`src/aii_skills/data/sources.json` records approved public sources with commit and path pins, checksums, license evidence, and a mode.

| Mode | Use |
| --- | --- |
| Reference | Keep a reviewable pointer to the upstream procedure |
| Vendor | Include approved upstream material and its original terms |
| Adapt | Retain the approved source snapshot, describe the changes, and publish the adapted skill with attribution |

Run `aii-skills sources plan --online` to compare public GitHub metadata with the lock. Inspect proposed changes and review both text and terms before refreshing a pin. During review, read upstream files as source material. Use the user’s invocation and the local project’s policy to authorize operations. If a source disappears or stops being public, mark the affected route unavailable in the next revision and review any packaged copy.

## Evidence

A repository route points to a documented task. A run record gives a specific result at a specified revision. A run can pass, fail, or be unavailable. Each record identifies the input digest, command, runtime, observed outcome, and what was expected. A catalog check, parser acceptance, native execution, evidence retained upstream, and a publication receipt each address different claims.

The [launch evidence](../../evidence/README.md) explains how to replay the examples. Use the manuscript’s coverage figures to see the distribution of catalog entries and the scope of exercised workflows.
