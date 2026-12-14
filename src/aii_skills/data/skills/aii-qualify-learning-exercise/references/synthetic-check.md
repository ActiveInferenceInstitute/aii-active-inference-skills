# Recompute a synthetic exercise and inspect its rubric

Use the teaching objective “predict how sensory precision changes a Gaussian posterior, then check the prediction by calculation.” Start with prior mean `-0.25`, prior precision `2`, observation `-1.5` and sensory precisions `3` and `6`. The posterior precision is the sum of the prior and sensory precisions. The posterior mean is their precision-weighted mean of the prior mean and observation. Its variance is the inverse posterior precision.

| Sensory precision | Posterior precision | Mean | Variance |
| --- | ---: | ---: | ---: |
| 3 | 5 | -1.0 | 0.2 |
| 6 | 8 | -1.1875 | 0.125 |

The answer should predict the direction of the shift toward the observation and the narrowing, calculate both means and widths, and connect both changes to the relative precision. Use the variance or its square root according to the question. Require the explanation separately from the arithmetic.

In the reviewed Skills checkout, verify the finite Gaussian, categorical and policy exercises against the retained result. Use a checked copy of the College 101 worksheet with `--worksheet PATH` only when reviewing that worksheet edition.

```sh
python evidence/learning-v02/check_exercises.py --check
```

Record the fixture source, values, tolerance `1e-12`, result and scope. The numerical check qualifies the synthetic key and its stated assumptions. Publish learner results only if obtained through a separately authorized assessment.

## Check the rubric against a plausible wrong answer

For a two-state update with prior `[0.25, 0.75]` and observation likelihood `[0.8, 0.2]`, require the normalized posterior `[4/7, 3/7]` and its weights. An explanation that uses only the likelihood identifies the favored cue but misses the update objective. Mark the two rubric criteria separately so the next step addresses the actual gap.
