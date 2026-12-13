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
