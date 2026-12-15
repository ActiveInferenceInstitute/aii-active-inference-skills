# Audit finite policy coupling

Check the independence baseline for a two-stream joint policy posterior by reconstructing its marginals and dependence on the declared support.

## Procedure

1. Bind rows and columns to distinct policy labels. Verify finite nonnegative masses, rectangular shape and a unit sum. Distinguish forbidden cells from missing data and observed zeros.
2. Compute the two marginals and their full outer product. Compare every cell on the Cartesian product, including forbidden pairs. If a forbidden pair has positive product mass, exact independence is impossible under these marginals.
3. Report the largest absolute residual, the policy labels and any support constraints. Separate measured dependence from the effect of a coupling parameter. Test that effect with just the coupling setting changed.

## Stop condition

Stop on incomplete or invalid tables, incompatible labels or other changes to the causal comparison. A masked and renormalized product is a different comparison.

## Worked case

Use the [worked case](references/worked-case.md) to distinguish product independence from equality after masking forbidden pairs.
