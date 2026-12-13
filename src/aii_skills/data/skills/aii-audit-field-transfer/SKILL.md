---
name: aii-audit-field-transfer
description: "Verify the FieldShifter Zenodo deposit and recalculate ordered-pair coverage, stage completion, or draft length summaries from the public numerical evidence."
---


# Audit FieldShifter’s public aggregate evidence

Obtain the original study ZIP from the versioned Zenodo record. Work with original bytes in your own analysis workspace. The repository rights notice reserves the original manuscript, figures and study material. Cite the deposit and retain derived totals and digests in the audit.

## Procedure

1. Verify the versioned ZIP and raw matrix digest. Distinguish study revision from the repository checkout.
2. Check ordered pair coverage, counts for each stage, and one length summary over its exact deposited population.
3. Retain the sample definition, units, aggregation method, tolerance, and observed totals.

Treat stored text artifact hashes as identifiers. Use the public numerical fields for the audit. External model execution and regeneration of the underlying grant or dissertation drafts require separate access and evidence.

## First check

For an aggregate audit, start with the deposited matrix and compare the verified archive and matrix digests, the 961 ordered pairs including 31 diagonal pairs, and the rounded correlation of 0.24. If either digest disagrees, stop and record the mismatching member before examining the totals.

## Choose a reference

- [Audit the deposited transfer matrix](references/deposited-matrix.md). Open for the inspected archive digest, member paths, and pair-count checks.

## Inputs

- Exact downloaded FieldShifter study archive from the versioned Zenodo record
- Archive digest and declared matrix source revision

## Expected outputs

- Verified matrix binding and expected unique-pair counts
- One recalculated aggregate with its analysis population and scope

## Skill prerequisites

- aii-reproduce-artifact

## Sources

- <https://github.com/ActiveInferenceInstitute/FieldShifter/blob/8ec2501ba25c100b8163cd53c2376c3b4da65789/README.md>
- <https://github.com/ActiveInferenceInstitute/FieldShifter/blob/8ec2501ba25c100b8163cd53c2376c3b4da65789/RIGHTS.md>
- <https://doi.org/10.5281/zenodo.24878255>
