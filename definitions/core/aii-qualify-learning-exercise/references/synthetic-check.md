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

## Transfer the update to two observations

Hold the state fixed. Start with left mass 1/5. A positive report has probability 3/4 on the left and 1/4 on the right. Two reports are independent conditional on the state. Observe positive, then negative. Predict the second report after the first and give the probability of the complete sequence.

Award one point each for the first update, the conditional prediction, the joint probability and an explanation of why the final posterior returns to the prior. Require exact fractions or absolute error at most 1e−12. Score the explanation separately from the numbers.

- The positive report has probability 7/20 and raises the left mass to 3/7.
- The conditional probability of a negative report is 15/28. The sequence has probability 3/16.
- Each state assigns the sequence likelihood 3/16. The final left mass is 1/5.

Using the original prior twice gives 13/20 for the second prediction. The distinction tests whether the answer carries information forward. A correct key alone gives no evidence of learning by a person.

## Check measurement language in the key

For variance 0.125 in the second Gaussian setting, the corresponding standard deviation is about 0.353553. Check which quantity the exercise requests before applying the tolerance or judging the answer. A response can therefore receive credit for the mean and for the direction of change while giving the wrong requested measure of width. Fix ambiguous key labels before interpreting a learner's rubric result.
