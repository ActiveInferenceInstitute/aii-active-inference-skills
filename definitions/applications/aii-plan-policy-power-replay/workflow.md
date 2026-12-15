# Plan a seeded policy power replay

Plan a bounded active-inference power simulation and verify that the reported decision rate uses the intended independent repetitions and success rule.

## Procedure

1. Record the profile, exact suite version, root seed and independent unit. Fix the design, success rule, stopping criteria and nonempty roster of expected repeat IDs before looking at results.
2. Group terminal records by policy. Verify one Boolean success for each declared repeat. Report missing, unexpected and repeated IDs separately from invalid outcomes. Divide by the planned count only after reconciliation.
3. Use the small profile for timing and data-shape checks. For inference, preserve the planned design and report an interval appropriate to the independent units. A shared random seed across policies may call for a paired comparison.

## Stop condition

Withhold the rate if the expected roster is invalid or a repeat is duplicated, absent, unexpected or lacks a valid binary decision. Identify the policy and affected records.

## Worked case

Use the [worked case](references/worked-case.md) to check planned IDs and reject invalid outcomes before reporting a rate.
