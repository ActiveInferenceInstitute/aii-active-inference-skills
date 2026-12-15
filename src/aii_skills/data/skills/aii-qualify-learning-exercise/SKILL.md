---
name: aii-qualify-learning-exercise
description: "Review a synthetic active inference exercise, its stated objective, and answer key. Independently calculate the worked values, verify tolerance and scoring criteria, and report fixture validity separately from learner outcomes."
---


# Qualify a learning exercise

Use this procedure for an authored exercise with a checkable skill objective. Bring the exact prompt, synthetic input, answer key, scoring rule and expected tolerance. Keep calculations tied to the worksheet edition or fixture digest.

## Procedure

1. Write down the capability to demonstrate. Check that the prompt exposes the required variables and assumptions and that each scoring item is observable in the answer.

2. Calculate the answer independently before opening the key. Keep intermediate values and verify normalization, units, numerical tolerance and the required explanation.

3. Compare the key and scoring rules against that result. Record mismatches, ambiguous prompts and uncovered objectives separately. Learner outcomes require a separate observed assessment.

## First check

Recompute the synthetic Gaussian fixture and score an answer that gives the two expected means but claims the same width. Record the correct mean criterion alongside a failed uncertainty criterion. If the prompt requests standard deviation but the key gives variance, identify the mismatch before scoring any learner response. Use the documented precision and tolerance for the numerical checks.

## Choose a reference

- [Recompute a synthetic exercise and inspect its rubric](references/synthetic-check.md). Work the finite Gaussian case and check the retained exercise bundle offline.

## Inputs

- Versioned exercise, objective, synthetic fixture and authored answer key
- Scoring criteria, units and tolerance declared for the exercise

## Expected outputs

- Independently calculated values, comparison with the answer key, and a verdict on arithmetic and exercise scope
- Separate report of observable checkpoints and any unmeasured outcomes

## Sources

- <https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/42fc7fab55144616457e82c4e5cfa20d7a72bc00/evidence/learning-v02/README.md>
- <https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/42fc7fab55144616457e82c4e5cfa20d7a72bc00/evidence/learning-v02/fixtures.json>
- <https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/42fc7fab55144616457e82c4e5cfa20d7a72bc00/evidence/learning-v02/check_exercises.py>
