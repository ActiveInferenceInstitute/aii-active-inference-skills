# Audit finite policy coupling

Check the independence baseline for a two-stream joint policy posterior by reconstructing its marginals and dependence on the declared support.

## Procedure

1. Bind each row and column to a policy label. Check normalization and record forbidden cells consistently in both tables.
2. Sum each axis to obtain the marginals and form their outer product. Compare identically labeled entries and report the maximum residual.
3. If the joint has measured dependence, separate it from any causal claim about the coupling parameter. Change only the coupling setting in a causal comparison.

## Stop condition

Stop if the marginals use a different support or the comparison changes policies, prior or objective together with the coupling setting.

## Worked case

Use the [worked case](references/worked-case.md) to check a known input and see how the result changes under the negative control.
