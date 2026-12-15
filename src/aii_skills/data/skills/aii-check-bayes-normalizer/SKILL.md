---
name: aii-check-bayes-normalizer
description: "Calculate the prior predictive probability of a categorical observation and test whether matching posteriors conceal a change in evidence."
---


# Check a Bayes normalizer

Calculate the prior predictive probability of a categorical observation and test whether matching posteriors conceal a change in evidence.

## Procedure

1. Align the prior and cue likelihoods by state label. Require finite, nonnegative probabilities, unit prior mass and one likelihood in [0, 1] per state. The likelihoods of one fixed cue need not sum to one across states.
2. Multiply each prior mass by its cue likelihood. Sum the joint masses and report this marginal before dividing. For a positive total, normalize and check that the posterior sums to one.
3. Compare cue probabilities as well as posterior coordinates. Record the cue, state order and prior. If priors differ, separate that change from the effect of changing the sensor.

## Stop condition

Reject invalid probabilities or mismatched states before normalization. If the cue has zero probability, report an impossible observation and leave the posterior undefined.

## Worked case

Use the [worked case](references/worked-case.md) to separate a prior mismatch, malformed input and a cue impossible on the prior support.

## Inputs

- Named states with a normalized prior
- A named cue and its conditional likelihood in each state

## Expected outputs

- Prior predictive cue probability and a posterior over the same ordered states
- An impossible-cue or prior-mismatch diagnostic

## Sources

- <https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/e84e9d83830a208d5ce20198702f80db3361c5c1/tests/export/cascadia/smith_river_homing.geo-infer.json>
