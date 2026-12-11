---
name: aii-discrete-perception
description: "Use the Step-by-Step shaded-disc lesson to calculate a categorical Bayes update, change one observation in a model copy, and explain the trace difference."
---


# Run a discrete perception model

Use the `foundations` lesson and its `perception` scenario in the Step-by-Step lesson registry. A learner should be able to interpret conditional probability and normalize positive weights. Use `cognitive/bayesian_inference` and `cognitive/generative_model` for terminology. [Lesson registry](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/catalog/lessons.json) · [Cognitive Bayesian inference](https://github.com/ActiveInferenceInstitute/cognitive/blob/ed2259834f590634ee69590824c0e89e2423dda3/knowledge_base/cognitive/bayesian_inference.md) · [Cognitive generative model](https://github.com/ActiveInferenceInstitute/cognitive/blob/ed2259834f590634ee69590824c0e89e2423dda3/knowledge_base/cognitive/generative_model.md)

## Predict and run

1. At the pinned Step-by-Step revision, read the shaded-disc GNN model. Identify hidden causes, observed categories, `D` (prior), `A` (likelihood), and the declared observation. For each hidden cause, multiply its prior weight by the likelihood of the observed category. Sum the products to obtain model evidence, then normalize each by that sum.
2. Run the baseline, keeping its exact inputs and outputs. Use a clean checkout or fresh output paths for each run.

```sh
uv python install 3.14
uv sync --locked
uv run --locked step-by-step validate
uv run --locked step-by-step lesson foundations --output output/foundations
```

3. In a copy of `models/perception.md`, change only `ObservedOutcomes={(0)}` to `ObservedOutcomes={(1)}`. Predict and recalculate the posterior before running the edited case.

```sh
cp models/perception.md output/disc.md
uv run --locked gnn validate --strict output/disc.md
uv run --locked step-by-step run --scenario perception --model output/disc.md --output output/disc-lab
uv run --locked step-by-step compare output/foundations output/disc-lab
```

4. Inspect `output/foundations/summaries/perception.csv` and the comparison report. Upstream documents evidence `0.46` for the baseline and the concave posterior changing from approximately `0.8804` to `0.0833`. Compare the two normalized posterior vectors and identify the changed likelihood row. Retain the original model, edited model, validation result, summary, and comparison report. [Shaded-disc model](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/models/perception.md) · [Step-by-Step commands and expected results](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/README.md)

## Scope the result

The parser checks model structure and types. The Step-by-Step trace records results from its own runner for the given scenario. The lesson demonstrates one categorical update. The [numerical parity evidence](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/docs/reproducibility/numerical-parity.md) describes separately verified Octave/SPM witnesses and their tolerances.

If a learner wants to use the model in another simulator, continue with `aii-validate-gnn` and `aii-compare-inference`. The course's [GNN syntax lab](https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/course_development/gnn/01_gnn_syntax/lab.md) provides a larger set of packaged exemplars.

## Inputs

- Basic conditional probability
- Step-by-Step source checkout
- Python 3.14 and uv for the native exercise

## Expected outputs

- Hand-calculated prior-times-likelihood update
- Strict validation result and baseline versus edited-model trace

## Sources

- <https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/README.md>
- <https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/catalog/lessons.json>
- <https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/models/perception.md>
- <https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/course_development/gnn/01_gnn_syntax/lab.md>
