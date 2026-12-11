---
name: aii-choose-learning-path
description: "Choose an Active Inference course level, find a short beginner activity that needs no install, or plan a perception-to-action study sequence for a learner, class, or reading group."
---


# Choose a learning path

Start with one outcome the learner can demonstrate, such as using a prior and a likelihood to explain a change in belief. Ask about mathematical preparation, available time, and whether they want a conceptual discussion, an interactive activity, or a program they can run.

## Choose the first lesson

| Learner goal | First stop | Checkpoint |
|---|---|---|
| Talk through a first example with minimal mathematics | Choose the Elementary, Family, or Middle School track appropriate to the audience and use its Systems or Perception activity. | Explain the difference between what was observed and what the observer inferred. [Course catalogue](https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/software/docs/COURSE_CATALOG.md) |
| Explain precision and belief updating in 20 minutes | Use the START Gaussian perception lab on paper or open the bundled simulator in a browser. The calculations work offline after acquiring the HTML file. | Predict how the same observation gains weight as sensory precision rises and compare the posterior widths. [START lab](https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/docs/guides/gaussian_perception_lab.md) |
| Build a first discrete model | Choose College 101 or the relevant mathematics and computer science units, then follow the Step-by-Step foundations lesson. | Label the meanings and dimensions of the likelihood and prior, calculate a posterior, and compare it with a recorded output. [Course catalogue](https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/software/docs/COURSE_CATALOG.md) · [Step-by-Step lesson registry](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/catalog/lessons.json) |
| Prepare an advanced reading group or learn research methods | Choose Advanced 401, the Core mathematics units, or a worked example from Fundamentals. | Identify the assumptions in a chosen derivation and verify a limited numerical case. [Course catalogue](https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/software/docs/COURSE_CATALOG.md) · [Fundamentals](https://github.com/ActiveInferenceInstitute/fundamentals/blob/e409b2e30bcf0a4f3530489fd50a6b91c089e0ec/README.md) |

## Assemble a sequence

1. Follow the `education-contract/v1` member registry to the qualification details and authored unit. Keep the upstream unit ID, objective ID, source path, and revision together. Select the audience level independently of the topic or pedagogical stratum.
2. Add missing hard prerequisites before the target lesson. Offer soft prerequisites only where they help. If a repository has no qualified education bundle, mark the proposed order as a recommendation and cite the authors' lesson or guide directly.
3. Give the learner a first activity, a way to check their answer, and a next skill. Where the activity needs a runtime, provide an alternate reading path and state which result the learner can still check by hand.

## Move from perception to action

1. Start with the START unit `start-gaussian-perception-lab`. Have the learner predict both posterior location and width for the `predict-precision-effects` objective. Change the observation as a transfer check after the learner finishes the source example. [START education bundle](https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/specs/education/gaussian-perception.json)
2. In Active Skillference, use the `vm_bayes_worked` noisy-sensor example. Its quickstart shows how to check the objective and direct prerequisites in the app's validated graph. An asymmetric sensor lets the same prior yield different posterior confidence for different observations. [Noisy-sensor exercise](https://github.com/ActiveInferenceInstitute/Active_Skillference/blob/8d43314db5930f038a5e6cce377ec5884559c514/docs/guides/quickstart.md#find-a-route-into-the-noisy-sensor-exercise)
3. In Step-by-Step, use `foundations` and the `perception` scenario. Read the categorical likelihood `A` and prior `D`, make one observation change on a model copy, and compare the posterior with the baseline. Use the paper walkthrough or the pinned native runner. [Step-by-Step lesson registry](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/catalog/lessons.json)
4. For a learner familiar with conditional probability and the exponential function, allow 45 minutes for College 101 Action and `aii-explain-policy-selection`. Estimate the costs of two policies, compute normalized probabilities, and explain how policy precision affects the result. The native Step-by-Step `explore-exploit` scenario extends this to a trial trace. [College 101 Action lab](https://github.com/ActiveInferenceInstitute/courses/blob/e3876ad422df4d2c3be34d10a513cae2d5ac652a/course_development/active_inference_101/03_mathematical_frameworks/05_action/lab.md)

## Report the path

Write the goal and estimated time for each activity, then link to its source. Keep the learner result separate from the published expected answer. Use paths such as `cognitive/bayesian_inference` and `cognitive/generative_model` as glossary cross-references, and leave course, START, and cognitive glossary identities in their own source namespaces. The MIT Press textbook route uses the publisher's edition and original learning notes. [Education contract](https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/docs/workflows/education.md) · [Active Skillference pointer policy](https://github.com/ActiveInferenceInstitute/Active_Skillference/blob/8d43314db5930f038a5e6cce377ec5884559c514/data/course_material_sources.yaml) · [Cognitive glossary](https://github.com/ActiveInferenceInstitute/cognitive/blob/ed2259834f590634ee69590824c0e89e2423dda3/knowledge_base/glossary.md) · [MIT Press textbook](https://doi.org/10.7551/mitpress/12441.001.0001)

## Inputs

- Learning goal and available time
- Current mathematics and programming experience
- Preferred format or accessibility needs

## Expected outputs

- Short lesson sequence with exact source links
- Prerequisites and a learner checkpoint

## Sources

- <https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/docs/workflows/education.md>
- <https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/software/docs/COURSE_CATALOG.md>
- <https://github.com/ActiveInferenceInstitute/Active_Skillference/blob/8d43314db5930f038a5e6cce377ec5884559c514/data/course_material_sources.yaml>
- <https://github.com/ActiveInferenceInstitute/cognitive/blob/ed2259834f590634ee69590824c0e89e2423dda3/knowledge_base/glossary.md>
- <https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/specs/education/gaussian-perception.json>
- <https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/blob/30c25a2a730e639c97858b286b447e9e711d46cd/catalog/lessons.json>
