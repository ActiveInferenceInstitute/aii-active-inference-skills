---
name: aii-audit-field-transfer
description: "Verify the FieldShifter Zenodo deposit and recalculate ordered-pair coverage, stage completion, or draft length summaries from the public numerical evidence."
---


# Audit FieldShifter’s public aggregate evidence

Obtain the original study ZIP from the versioned Zenodo record. Work with original bytes in your own analysis workspace. The repository rights notice reserves the original manuscript, figures and study material. Cite the deposit and retain derived totals and digests in the audit.

1. Record the exact DOI and ZIP filename, byte count, and SHA-256. The inspected deposit had SHA-256 `e0fae7352ee3923bc27340c1ecdcd1b6764e59ada800a0c6d624bf5fe9a66c48`. Stop if the bytes differ from the intended deposit so the discrepancy can be reviewed.
2. Read `data/matrix_summary.json`, `data/evidence.json` and `data/length_structure.json` directly from the archive. Confirm that the raw matrix digest matches the evidence record. Record the upstream study revision independently of the repository checkout.
3. Confirm the matrix contains one row for each ordered pair of the 31 field IDs, including all 31 diagonal pairs. Check type and presence of per-stage measurements and compare derived completion counts for shift, outline, dissertation, and grant with the evidence report.
4. Independently compute one length summary over the exact matched population defined in the deposit. Include the sample count, units, aggregation method, and tolerance. Keep reciprocal pairs and shared field membership in mind when interpreting an aggregate.

Treat stored text artifact hashes as identifiers. Use the public numerical fields for the audit. External model execution and regeneration of the underlying grant or dissertation drafts require separate access and evidence.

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
