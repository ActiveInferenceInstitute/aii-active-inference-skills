# Learning paths

Choose a path based on the output you want to produce. The catalog links to authoritative upstream lessons and examples. Use their documented runtimes when executing a step.

| Goal | Starting skills | Work to show |
| --- | --- | --- |
| Learn or teach inference | `aii-choose-learning-path`, `aii-gaussian-perception`, `aii-discrete-perception` | Predict and explain a posterior update, then make an observation change and compare the result |
| Build or compare models | `aii-validate-gnn`, `aii-compare-inference` | Validate one GNN model, check axes and normalization, and compare a supported implementation to an analytic reference |
| Apply active inference | `aii-run-computeference`, `aii-run-spatial-inference`, `aii-inspect-language-trace` | Show an analytic posterior, a spatial free-energy decomposition, or a bounded local language trace |
| Audit research or releases | `aii-trace-research-claim`, `aii-reproduce-artifact`, `aii-check-readiness`, `aii-check-release-compatibility` | State the claim and scope, locate its evidence, replay a bounded check, and preserve gaps |

For example, estimate the direction of the change in START’s posterior uncertainty as you increase sensory precision. Compare with the interactive output. Then transfer the reasoning to the discrete shaded-disc example by changing only the observation, checking the `A` and `D` axes, and explaining the posterior change. [START Gaussian lab](https://github.com/ActiveInferenceInstitute/Start/blob/main/docs/guides/gaussian_perception_lab.md) · [Step-by-Step examples](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/main/catalog/lessons.json)

For course design, map the task and observed result to the upstream objective and prerequisite IDs. Use `courses` for curriculum definitions and Active Skillference for learner progression. Browse the repository routes for domain-specific practice. [Education workflow](https://github.com/ActiveInferenceInstitute/courses/blob/main/docs/workflows/education.md) · [Active Skillference](https://github.com/ActiveInferenceInstitute/Active_Skillference)
