# Worked visuals for perception and policy selection

Predict each change before opening the worked check. These illustrations use a fixed, independently checked exercise. The [replay guide](../../evidence/learning-v02/README.md), [fixture](../../evidence/learning-v02/fixtures.json), and [retained values](../../evidence/learning-v02/observed.json) document the exact inputs and outputs.

## Gaussian perception

The prior mean is −0.25 with precision 2. The observation stays at −1.5. Increase sensory precision from 3 to 6. Predict whether the posterior mean moves toward the observation or back toward the prior, and whether the posterior interval gets narrower or wider.

<details>
<summary>Show the checked Gaussian results</summary>

![Both posterior intervals are centered between the prior and observation. Precision 6 puts the mean closer to the observation and narrows the one-standard-deviation interval.](assets/gaussian-precision.png)

| Sensory precision | Posterior mean | Posterior variance | Posterior standard deviation |
| --- | --- | --- | --- |
| 3 | −1 | 0.2 | 0.447214 |
| 6 | −1.1875 | 0.125 | 0.353553 |

The higher sensory precision moves the posterior mean toward −1.5 and reduces its variance. The plotted intervals show one posterior standard deviation on either side of the mean.

</details>

## Categorical perception

The prior probabilities of states 0 and 1 are 0.25 and 0.75. The likelihoods of observation 0 are 0.9 and 0.3 in those states. For observation 1 they are 0.1 and 0.7. Predict which observation will favor state 1 and whether either observation makes the two states equally probable.

<details>
<summary>Show the checked category probabilities</summary>

![Observation 0 assigns half of the posterior probability to each state. Observation 1 assigns 1/22 to state 0 and 21/22 to state 1.](assets/categorical-observations.png)

| Observation | Marginal probability | Posterior state 0 | Posterior state 1 |
| --- | --- | --- | --- |
| 0 | 0.45 | 1/2 | 1/2 |
| 1 | 0.55 | 1/22 | 21/22 |

Multiply each likelihood by the prior of its state. Sum those products to get the observation's marginal probability. Divide each product by that sum to get the posterior.

</details>

## Policy precision

The two expected costs are fixed at −5 and −3, with lower cost preferred. At policy precisions 0.1, 1, and 10, predict whether the preferred policy changes and whether the probability difference grows or shrinks.

<details>
<summary>Show the checked policy probabilities</summary>

![As policy precision rises from 0.1 to 10, the probability of the lower-cost policy rises toward one and the other probability falls toward zero. Costs stay fixed.](assets/policy-precision.png)

| Policy precision | Probability of lower-cost policy | Probability of higher-cost policy |
| --- | --- | --- |
| 0.1 | 0.549834 | 0.450166 |
| 1 | 0.880797 | 0.119203 |
| 10 | 0.99999999794 | 0.00000000206 |

The preferred policy stays the same. Increasing precision puts more probability on that policy. This fixture changes policy precision while holding the costs constant. The Gaussian fixture changes observation precision and has a different interpretation.

</details>

To redraw the figures from the retained values, run the following command from the repository root with the [pinned manuscript toolchain](../manuscript/README.md#check-and-render).

```sh
../template/.venv/bin/python scripts/worked_visuals.py
```
