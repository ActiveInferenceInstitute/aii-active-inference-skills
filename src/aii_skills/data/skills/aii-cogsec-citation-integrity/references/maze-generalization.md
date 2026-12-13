# Worked citation audit for a maze result

This is a synthetic exercise. Treat the following sentences as the supplied evidence. No source lookup is required.

- **Draft paragraph, version D1.** “The agent completed 90% of trials and generalizes across all environments [T1].”
- **Table T1, version A1.** “Success counts in simulated mazes A, B, and C were 9/10, 8/10, and 10/10. All used observation model O1.”

| Claim | Evidence and scope | Judgment | Edit |
| --- | --- | --- | --- |
| The agent completed 90% of trials. | T1 A1 records 27 successes across 30 trials, pooled across A, B, and C under O1. | Supported for these simulated trials. | State the counts, environment set, and observation model. |
| The agent generalizes across all environments. | T1 A1 covers three mazes under one observation model. An evaluation on different environment classes was not supplied. | Insufficient evidence. | Remove the generalization or request the held-out evaluation. |

Revised wording: “The agent completed 27 of 30 trials across simulated mazes A, B, and C under observation model O1.”
