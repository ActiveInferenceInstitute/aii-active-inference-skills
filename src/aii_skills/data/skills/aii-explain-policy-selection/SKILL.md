---
name: aii-explain-policy-selection
description: "Teach or work a College 101 exercise on expected free energy, exploration versus exploitation, policy precision, or how posterior policy probabilities determine action probabilities."
---


# Explain policy selection and exploration

Allow about 45 minutes for the paper exercise. Begin after the learner can normalize a prior-times-likelihood update. The College 101 Action lab provides the pedagogical entry point. The Step-by-Step `explore-exploit` lesson adds an executable generative model and policy trace. [College 101 Action lab](https://github.com/ActiveInferenceInstitute/courses/blob/e3876ad422df4d2c3be34d10a513cae2d5ac652a/course_development/active_inference_101/03_mathematical_frameworks/05_action/lab.md) · [Step-by-Step lesson registry](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/catalog/lessons.json)

## Compare two policies on paper

1. Define a hidden binary context and the outcomes that can be observed. Give food a score of `3` and no food a score of `-1`. Set the exploitation policy's predicted probability of food to `1.0`, `0.7`, and `0.5` in three comparisons. Its cue is uninformative, so its information gain about context is zero.
2. Set the exploration policy's food probability to `0.5`. Give exploration a separate observation that perfectly reveals an initially uniform binary context. The expected information gain about that context is `ln(2)` nats. This example stipulates equal numerical weights for natural-log information gain and the outcome score. The expectation over food is `3p - (1-p)`; compute it for both policies.
3. Use the toy cost `G = -(expected outcome score + expected information gain)`. The lower cost is preferred. Exploration's score is `1 + ln(2)`, so exploitation is preferred at `1.0` and `0.7`, and exploration is preferred at `0.5`. Specify whether a tabulation shows costs to minimize or scores to maximize.
4. For a separate precision exercise, fix policy costs to `[-5, -3]` and equal prior policy weights. Compute the probabilities with `softmax(-gamma * G)` at `gamma = 0.1, 1, 10`. Verify that they sum to one and that the lower-cost policy gains probability as `gamma` rises. Policy precision scales the preference among policies. Sensory precision changes how strongly observations affect inference.

Ask the learner to predict outcomes before checking the calculations. The catalogue records an independent finite exercise under `college101-policy-selection`. This fixture checks the arithmetic under its stated toy assumptions. The upstream model uses separate time-indexed policy distributions and a richer generative model.

## Trace one native decision

Use the Step-by-Step repository's pinned source and locked Python 3.14 environment. Choose a fresh output directory.

```sh
uv sync --locked
uv run --locked step-by-step lesson explore-exploit --output output/explore-exploit
```

Open the trial traces beside `models/explore_exploit.md`. Identify the context and location factors, the cue and reward modalities, the observation time, and one possible action. Read one policy column in `V` or `V_controls` and name the immediate action it prescribes. Find the policy beliefs before and after the cue where applicable. Sum the policy masses sharing the same immediate action before applying action precision. Preserve the distinction between the probability of a whole policy and the marginal probability of its first action. [Native policy-inference chapter](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/docs/manuscript/30_policy_inference.md)

## Check transfer

Give the learner an unfamiliar predicted food probability or change the initial context uncertainty. Ask them to report expected outcome score, information gain, cost-sign convention, normalized policy probabilities, and which assumptions changed. In the native case, ask them to label one observed variable and one hidden variable. Assess the result against the declared inputs. Label any native replay with source, environment and trace path, and distinguish it from a paper exercise.

## Inputs

- A categorical belief update and familiarity with the exponential function
- Outcome preferences and predictive distributions for each policy
- A declared expected free-energy cost convention and precision

## Expected outputs

- Policy comparison with a scope and sign convention
- Normalized action or policy probabilities
- Explanation of the value of an informative observation

## Skill prerequisites

- aii-discrete-perception

## Sources

- <https://github.com/ActiveInferenceInstitute/courses/blob/e3876ad422df4d2c3be34d10a513cae2d5ac652a/course_development/active_inference_101/03_mathematical_frameworks/05_action/lab.md>
- <https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/catalog/lessons.json>
- <https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/docs/manuscript/30_policy_inference.md>
