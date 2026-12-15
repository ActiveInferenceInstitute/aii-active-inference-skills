---
name: aii-verify-version-doi
description: "Verify that a public version DOI resolves to one identified release whose archived file bytes match its manifest."
---


# Verify a release version DOI

Verify that a public version DOI resolves to one identified release whose archived file bytes match its manifest.

## Procedure

1. Resolve the supplied version DOI via the public resolver and inspect the destination record. Read the actual version and publication state.
2. Confirm title, creator, version and source revision against the intended release. Record the concept DOI as a distinct series identity when available.
3. Compare the deposited asset list and independently hash the obtained files against the agreed release manifest. Report mismatches by name.

## Stop condition

Withhold verification if the DOI is reserved, points to the concept or a different version, or if the declared file bytes cannot be checked.

## Worked case

Use the [worked case](references/worked-case.md) to check a known input and see how the result changes under the negative control.

## Inputs

- Exact intended release version, revision and expected asset inventory
- Public DOI landing record and read-only access to archived files

## Expected outputs

- Version DOI, concept DOI when available, record ID, metadata match and file-digest comparison
- A disposition for reserved, mismatched or unverifiable records

## Sources

- <https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/761c730cfb47d6cc0b775033f49716ba019447a8/docs/reference/release.md>
- <https://zenodo.org/help/versioning>
- <https://help.zenodo.org/docs/deposit/about-records/>
