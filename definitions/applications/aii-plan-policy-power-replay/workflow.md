# Plan a seeded policy power replay

Plan a bounded active-inference power simulation and verify that the reported decision rate uses the intended independent repetitions and success rule.

## Procedure

1. Record the profile and exact suite version. Fix all simulated design inputs, stopping criteria and repetition count before looking at results.
2. Identify the independent experimental unit. Group terminal results by policy and repetition ID, treating duplicate IDs or absent repeats as incomplete evidence.
3. Use the small profile for timing and data-shape checks. For inferential reporting, carry the prespecified repetition count and interval appropriate to the study design.

## Stop condition

Stop the decision-rate calculation when repeat identities are duplicated or missing. Return the mismatch and report which policy and repeat is affected.

## Worked case

Use the [worked case](references/worked-case.md) to check a known input and see how the result changes under the negative control.
