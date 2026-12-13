# Perception and policy selection exercises

Use this folder to administer the independent perception and policy exercises and inspect the companion native lesson trace. Compare each response with its stated scoring criterion.

The [finite fixtures](fixtures.json) include a Gaussian observation separate from START's example, two observations from an asymmetric categorical sensor, and a two-policy comparison. The synthetic fixtures test whether the computations generalize to different inputs. The native Step-by-Step trace checks the companion implementation's documented `explore-exploit` lesson.

## Give the exercise before the answers

| Stage | Prompt for the learner | Score one point for each criterion |
| --- | --- | --- |
| Gaussian | Give the prior mean, prior precision, observation, and the two sensory precisions in the fixture. Ask the learner to predict the direction of change in the posterior and compute both means and standard deviations. | Correct direction for mean and uncertainty. Correct numerical values for both cases. Explanation of why increasing observation precision moves the estimate towards the observation. |
| Categorical | Give the learner the prior and both rows of the likelihood. Ask them to predict which observation makes the result more decisive and compute the posteriors with the same prior. | Correct axis and normalization. Correct evidence and posterior for each observation. Explanation using both prior and likelihood. |
| Policies | Give the two outcome scores and the predicted probabilities. Stipulate that the exploration cue reveals an otherwise uniform binary hidden context. Ask the learner to compare costs and then normalize policy probabilities at three precisions. | Uses outcome score and expected information gain for each policy. Identifies the lower-cost policy with the declared sign convention. Normalizes probabilities and explains what policy precision changes. |

The fixture file includes exact reference values. In a teaching session, share the inputs and prompts first. A reviewer can score each stage from zero to three using the criteria above. Publish only aggregate assessment results if learners have agreed to participate. No learner responses were gathered for this release.

## Replay the independent calculations

```sh
python evidence/learning-v02/check_exercises.py --check
```

The retained [computed output](observed.json) passed on CPython 3.14.10. The exercises check the alternate values within absolute tolerance `1e-12`. The policy example uses a uniformly distributed binary context and a perfectly revealing cue, so its information gain is `ln(2)` nats. Outcome scores and information gain have equal numerical weights for this fixture.

To compare the published College 101 lab's table with the finite fixture, pass `--worksheet PATH_TO_LAB` with the file at the reviewed revision. The [worksheet record](merged-worksheet.json) shows the exact SHA-256, shared candidate and merged Git tree, native education contract output, and the checked cases. [Merged worksheet](https://github.com/ActiveInferenceInstitute/courses/blob/e3876ad422df4d2c3be34d10a513cae2d5ac652a/course_development/active_inference_101/03_mathematical_frameworks/05_action/lab.md)

## Replay the native policy trace

In a clean Step-by-Step checkout at `30c25a2a730e639c97858b286b447e9e711d46cd`, prepare the locked environment and use a fresh output location.

```sh
uv sync --locked
uv run --locked --no-sync step-by-step lesson explore-exploit --output /path/to/new/lesson-output
```

From the Skills checkout, check the artifact hashes, both action sequences, normalization, recorded action probabilities and precision updates.

```sh
python evidence/learning-v02/check_native_policy.py /path/to/new/lesson-output
```

The [native result](native-observed.json) records the source input hashes and the observed runtime. Its paths are two scenarios conditioned on the documented observations, as well as a separate precision calculation. They illustrate how to read a trial without estimating the frequency of those decisions across new simulations. [Step-by-Step policy inference chapter](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/docs/manuscript/30_policy_inference.md)

## Upstream adoption

Courses merged the worksheet correction independently of the Skills release. Once the Skills release URL resolves publicly, the surrounding learning projects can link to the verified learning path from four maintained entry points. START can offer it as the next step in the Gaussian lab, Courses can cross-reference it in the course catalogue, Active Skillference can offer it beside the noisy-sensor exercise, and Step-by-Step can offer the teaching rubric beside its lesson registry. Verify the public URL and the linked section under each owner's documentation check before merging a reference. [START lab](https://github.com/ActiveInferenceInstitute/Start/blob/main/docs/guides/gaussian_perception_lab.md) · [Course catalogue](https://github.com/ActiveInferenceInstitute/courses/blob/main/software/docs/COURSE_CATALOG.md) · [Active Skillference quickstart](https://github.com/ActiveInferenceInstitute/Active_Skillference/blob/main/docs/guides/quickstart.md#find-a-route-into-the-noisy-sensor-exercise) · [Step-by-Step lessons](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/main/catalog/lessons.json)
