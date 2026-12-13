# Audit the deposited transfer matrix

1. Record the exact DOI and ZIP filename, byte count, and SHA-256. The inspected deposit had SHA-256 `e0fae7352ee3923bc27340c1ecdcd1b6764e59ada800a0c6d624bf5fe9a66c48`. Stop if the bytes differ from the intended deposit so the discrepancy can be reviewed.
2. Read `data/matrix_summary.json`, `data/evidence.json` and `data/length_structure.json` directly from the archive. Confirm that the raw matrix digest matches the evidence record. Record the upstream study revision independently of the repository checkout.
3. Confirm the matrix contains one row for each ordered pair of the 31 field IDs, including all 31 diagonal pairs. Check type and presence of per-stage measurements and compare derived completion counts for shift, outline, dissertation, and grant with the evidence report.
4. Independently compute one length summary over the exact matched population defined in the deposit. Include the sample count, units, aggregation method, and tolerance. Keep reciprocal pairs and shared field membership in mind when interpreting an aggregate.
