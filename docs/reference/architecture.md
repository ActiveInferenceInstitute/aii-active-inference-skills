# Architecture and evidence

`definitions/<pack>/<id>/` holds each skill’s manifest, workflow, and `references/` modules. The catalog generator validates IDs, resolves hard prerequisites, renders standard frontmatter, and inserts sources and expected outputs. All installable forms carry the same generated entry point and reference content. Project README and AGENTS files guide source maintenance. The wheel and export payloads include the workflow and its references.

## Catalog records

Repository entries live in `src/aii_skills/data/repositories.json`. A public upstream row has an immutable GitHub repository ID, full name, default branch, reviewed commit, status, category, path, task, prerequisites, expected output, qualification, and related skills. The self row represents this catalog. For a full inventory refresh, paginate the organization’s public repository API, compare IDs, review changes with the default-branch trees, and regenerate the index. The local verifier checks record consistency and packaged content digests. Run `aii-skills repositories plan --online` to preview additions, renames, archival changes, and unavailable repository IDs without changing the reviewed inventory.

The task profiles in `definitions/routing.json` add specific workflows alongside each repository’s general entry. Each profile declares its access requirements and estimated duration when known. A qualified profile identifies the run, exact upstream revision, and observable check. For example, the AILM offline profile links its CPU G2P run and the connected profile links its own entry point.

Skill manifests carry an ID, title, description, category, keyword list, prerequisites, inputs, outputs, and sources. The core pack covers learning and common workflows. CogSec Evidence, applications, and research audit are optional packs. The CLI uses these terms for offline ranking.

### Shared catalog views

The [route index](repository-routes.md), [skill and evidence index](catalog-evidence.md), and [offline explorer](README.md#open-the-offline-explorer) are generated from the same validated catalog projection. A route displays its own linked runs. Filtering a skill search by runtime, audience, or time leaves only observations linked to eligible routes. The skill’s full run history is available without those filters through `aii-skills show`.

## Modular intake

`src/aii_skills/data/sources.json` records approved public sources with commit and path pins, checksums, license evidence, and a mode.

| Mode | Use |
| --- | --- |
| Reference | Keep a reviewable pointer to the upstream procedure |
| Vendor | Include approved upstream material and its original terms |
| Adapt | Retain the approved source snapshot, describe the changes, and publish the adapted skill with attribution |

Run `aii-skills sources plan --online --strict` to compare public GitHub metadata with the lock. Strict mode reports a failing exit when a source has drifted, is rejected, or cannot be checked. The lock follows stable GitHub repository IDs and pins the specific rights evidence used in each source decision. Inspect proposed changes and review both text and terms before refreshing a pin. During review, read upstream files as source material. Use the user’s invocation and the local project’s policy to authorize operations. If a source disappears or stops being public, mark the affected route unavailable in the next revision and review any packaged copy.

## Evidence

A repository route points to a documented task. A run record gives a specific result at a specified revision. A run can pass, fail, or be unavailable. Each record identifies the input digest, command, runtime, observed outcome, and what was expected. A catalog check, parser acceptance, native execution, evidence retained upstream, and a publication receipt each address different claims.

The [launch evidence](../../evidence/README.md) explains how to replay the examples. Use the manuscript’s coverage figures to see the distribution of catalog entries and the scope of exercised workflows.
