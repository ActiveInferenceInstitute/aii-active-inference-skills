# Learning paths

Choose a path based on the output you want to produce. The catalog links to authoritative upstream lessons and examples. Use their documented runtimes when executing a step.

| Goal | Starting skills | Work to show |
| --- | --- | --- |
| Learn or teach inference | `aii-choose-learning-path`, `aii-gaussian-perception`, `aii-discrete-perception`, `aii-explain-policy-selection` | Explain a posterior update, compare the result after changing an observation, then compare two candidate policies |
| Build or compare models | `aii-validate-gnn`, `aii-compare-inference` | Validate one GNN model, check axes and normalization, and compare a supported implementation to an analytic reference |
| Apply active inference | `aii-run-computeference`, `aii-run-spatial-inference`, `aii-inspect-language-trace` | Show an analytic posterior, a spatial free-energy decomposition, or a bounded local language trace |
| Audit research or releases | `aii-trace-research-claim`, `aii-reproduce-artifact`, `aii-check-readiness`, `aii-check-release-compatibility` | State the claim and scope, locate its evidence, replay a bounded check, and preserve gaps |
| Contribute a workflow | `aii-author-skill` | Prepare a reviewed manifest, a source and licensing decision, and a result another user can check |

## From perception to policy selection

| Stage | Access | Assessment |
| --- | --- | --- |
| **Gaussian perception.** Use START’s `start-gaussian-perception-lab` unit. | 20 minutes, paper or a local HTML file in a browser. | Hold the prior and observation fixed. Predict how greater sensory precision changes the posterior mean and width. [Lab](https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/docs/guides/gaussian_perception_lab.md) · [Objectives](https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/specs/education/gaussian-perception.json) |
| **Noisy-sensor practice.** Use Active Skillference’s `vm_bayes_worked` exercise and inspect its direct prerequisites as needed. | Paper reasoning with an optional local graph lookup. | Keep a prior fixed and compare how two observations from an asymmetric sensor change posterior confidence. [Noisy-sensor exercise](https://github.com/ActiveInferenceInstitute/Active_Skillference/blob/8d43314db5930f038a5e6cce377ec5884559c514/docs/guides/quickstart.md#find-a-route-into-the-noisy-sensor-exercise) |
| **Discrete perception.** Use Step-by-Step `foundations` and its `perception` scenario. | Paper walkthrough or native replay with Python 3.14 and uv. | Locate the `A` and `D` axes, change one observation, and explain the direction of the posterior change. [Lesson registry](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/catalog/lessons.json) |
| **Policy selection.** Use College 101 Action and proceed to Step-by-Step `explore-exploit` if a native trace is useful. | 45 minutes for the paper exercise, plus optional local Python replay. | Explain the outcome and information terms, state the cost convention, normalize policy probabilities, and distinguish policy precision from sensory precision. [College 101 Action lab](https://github.com/ActiveInferenceInstitute/courses/blob/e3876ad422df4d2c3be34d10a513cae2d5ac652a/course_development/active_inference_101/03_mathematical_frameworks/05_action/lab.md) · [Native trace walkthrough](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/docs/manuscript/30_policy_inference.md) |

Instructors can pause after any stage. Give the learner the transfer prompt before showing the check values, then record a prediction, calculation, and explanation. The fixed [transfer exercise](../../evidence/learning-v02/README.md) provides an independent worked check and scoring rubric. Its computed results qualify the fixtures. Human learning outcomes need a separate assessment.

Use the [worked visual exercises](worked-visuals.md) for a prediction, numeric check, and discussion prompt at each stage.

For course design, map the task and observed result to the upstream objective and prerequisite IDs. Use `courses` for curriculum definitions and Active Skillference for learner progression. Browse the repository routes for domain-specific practice. [Education workflow](https://github.com/ActiveInferenceInstitute/courses/blob/main/docs/workflows/education.md) · [Active Skillference](https://github.com/ActiveInferenceInstitute/Active_Skillference)
