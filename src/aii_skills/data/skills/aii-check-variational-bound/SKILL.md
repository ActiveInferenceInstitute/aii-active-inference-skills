---
name: aii-check-variational-bound
description: "Evaluate the discrete variational free-energy identity on fixed observations and test the gap above marginal surprisal."
---


# Check a variational bound

Evaluate the discrete variational free-energy identity on fixed observations and test the gap above marginal surprisal.

## Procedure

1. Align the states and check that all masses are finite and nonnegative. Require a unit sum for q and a joint sum at most one. Record the joint sum as the observation probability. Only normalize the joint when that sum is positive.
2. Calculate negative log marginal probability, free energy as the expectation of log q minus log joint mass, and KL from q to the exact posterior.
3. Use a numerical tolerance suited to the arithmetic. Compare the residual of the identity and verify that the posterior assignment attains the bound.

## Stop condition

If the observation has zero probability, report that its posterior is undefined and stop. Otherwise, if q assigns positive mass where the joint is zero, report finite surprisal, infinite free energy and infinite KL. Skip the residual in both cases. States with zero trial mass contribute zero.

## Worked case

Use the [worked case](references/worked-case.md) to check a known input and see how the result changes under the negative control.

## Inputs

- Joint masses for the fixed observation
- A normalized variational probability vector with explicit support

## Expected outputs

- Free energy, marginal surprisal, divergence and the identity residual in one log base
- Support mismatch diagnostic

## Sources

- <https://github.com/ActiveInferenceInstitute/aii-visualize/blob/ca218e3a2160955c3c9bd07b132f4b7ac8453231/README.md>
