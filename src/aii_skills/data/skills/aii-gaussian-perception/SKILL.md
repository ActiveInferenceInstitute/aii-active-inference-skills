---
name: aii-gaussian-perception
description: "Compute and explain a Gaussian Bayesian percept, compare prior and sensory precision, or distinguish surprisal from variational free energy in the START lab."
---


# Explain Gaussian perception and precision

Use the authored START unit `start-gaussian-perception-lab`. Its three objectives cover posterior calculation, changing sensory precision, and distinguishing model evidence from belief changes. Prerequisites are basic familiarity with means and variance. For background, use the cognitive knowledge-base references `cognitive/bayesian_inference` and `cognitive/variational_free_energy`. Keep START's lab-specific glossary IDs, such as `gaussian-precision`, with the lab record. [START education bundle](https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/specs/education/gaussian-perception.json) · [Cognitive Bayesian inference](https://github.com/ActiveInferenceInstitute/cognitive/blob/ed2259834f590634ee69590824c0e89e2423dda3/knowledge_base/cognitive/bayesian_inference.md) · [Cognitive variational free energy](https://github.com/ActiveInferenceInstitute/cognitive/blob/ed2259834f590634ee69590824c0e89e2423dda3/knowledge_base/cognitive/variational_free_energy.md)

## Work the fixture

1. At the referenced START revision, open `examples/vfe/vfe-compiled.html` from the local checkout in a browser. Use the local copy for the no-provider path. The numerical controls operate offline. Styling can depend on an external Tailwind script, so a blocked request may affect presentation. Set observation to `2`, prior mean to `0`, prior precision to `1`, and sensory precision to `2`. Leave the optimal belief override off.
2. Compute posterior precision `τ = τ_prior + τ_sensory`, posterior mean `(τ_prior × μ_prior + τ_sensory × observation) / τ`, and posterior standard deviation `1 / sqrt(τ)`. Use the same positive precisions in the hand calculation and simulator.
3. Predict the result if sensory precision increases to `4`, then compare it with the simulator. Restore sensory precision to `2` and override only the belief mean to `1`. The simulator keeps the belief standard deviation fixed. Compare both free energy and surprisal.

The authored checks give the expected results below. Record any differences between actual simulator output and these rounded values. [Gaussian perception lab](https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/docs/guides/gaussian_perception_lab.md)

| Setting | Posterior or proposed belief mean | Belief standard deviation | Variational free energy minus surprisal |
|---|---:|---:|---:|
| Sensory precision 2, exact posterior | 1.333 | 0.577 | 0.000 |
| Sensory precision 4, exact posterior | 1.600 | 0.447 | 0.000 |
| Sensory precision 2, manual mean 1 | 1.000 | 0.577 | 0.167 |

## Explain the result

Higher precision gives the observation more weight and narrows the posterior. For the fixed model and observation in the manual comparison, surprisal stays about `2.455`. The extra free energy is the KL divergence from the proposed belief to the exact posterior and equals `1/6` for the specified equal variances. These results describe this Gaussian likelihood, prior, and observation. Cite them as expected values if you checked the guide or worked the arithmetic without opening the simulator.

Record the source revision, input settings, predictions, measured values if available, and the learner's explanation. To move from a continuous to a categorical belief update, follow `aii-discrete-perception`.

## Inputs

- Basic means and variances
- START Gaussian perception fixture or explicitly specified Gaussian inputs

## Expected outputs

- Hand calculation and simulator comparison
- Explanation of surprise and free-energy change

## Sources

- <https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/docs/guides/gaussian_perception_lab.md>
- <https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/specs/education/gaussian-perception.json>
- <https://github.com/ActiveInferenceInstitute/cognitive/blob/ed2259834f590634ee69590824c0e89e2423dda3/knowledge_base/cognitive/variational_free_energy.md>
