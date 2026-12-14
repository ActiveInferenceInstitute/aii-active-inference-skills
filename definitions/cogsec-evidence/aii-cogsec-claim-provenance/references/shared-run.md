# Worked provenance audit for a shared run

This is a synthetic exercise. The dates and identifiers below are supplied exercise inputs.

- **Run note, 4 March 2026.** “Run R17 recorded posterior 0.80 for state A on fixture F2.”
- **Lab summary, 6 March 2026.** “Posterior for A was 0.80, reprinted from run R17.”
- **Review note, 10 March 2026.** “We use R17’s posterior 0.80.” The review calls the lab summary and review note “independent confirmations.”

| Supplied item | Origin explicitly named | Evidence role |
| --- | --- | --- |
| Run note | Run R17 on F2 | Earliest supplied account of the result |
| Lab summary | Run R17 | Repeats the run result |
| Review note | Run R17 | Reuses the same reported result |

Count one observed evidence stream. The two later notes establish attribution to the same run. To assess independent replication, request a different run artifact with its own fixture, input digest, environment, and observed result.

## Check an unresolved branch

Replace the review note with “A later audit found posterior 0.80 for A” and omit its link and fixture details. Its relation to R17 becomes unresolved. The earliest supplied R17 remains on 4 March, the lab summary still belongs to R17, and the review could refer to either the same run or a new one. Keep one verified evidence stream and a possible second stream pending attribution.

A claim such as “posterior 0.80 on all fixtures” would expand the scope from F2. Record that wording change on the link where it appears. Request the separate fixture identifiers and results needed to assess the added scope.

## Compare a versioned result with a summary copy

Suppose a report attributes result R17 to fixture F2, and a later article repeats R17. Group both under one observed evidence stream. If a third source reports R18 on a different fixture, record the two identifiable streams and compare the actual scopes before calling them corroborating observations. Leave an unattributed copy unresolved.

## Identify a possible independent replication

Extend the synthetic review with a conclusion attributed to R21. If its fixture, source, and results are missing, record R21 as a second named observation with unresolved independence. If it retraces R17's stored outputs, count one evidence stream. If it documents a distinct execution with identifiable methods and results, record what it independently tests and whether that scope matches F2. Document which supplied passage decides between the two cases.
