---
name: aii-inspect-language-trace
description: "Run the offline AILM demo or connected language runtime and interpret trace events, local predictions, and out-of-vocabulary handling."
---


# Inspect an active inference language-model trace

Use the pinned Active Inference Language Model source and its documented project interpreter. Familiarity with a prior, a predicted observation, and a posterior helps. Use `aii-discrete-perception` as an optional exercise. Start with synthetic, non-sensitive text. [AILM quickstart](https://github.com/ActiveInferenceInstitute/active_inference_language_model/blob/4362573bdd4f6738f06b634a0e70f180d3b8062d/docs/guides/quickstart.md)

## Select the local execution path

From the source checkout, follow the maintained exact Python and uv setup in the quickstart, then run the locked install. Use the project interpreter explicitly so the source checkout's dependency pins apply.

```sh
uv sync --locked
.venv/bin/python -m ailm
.venv/bin/python scripts/run_connected_ailm.py --text "the man." --trace
```

The first invocation shows the repository's retained Stage 1–6 gate table and a new local grapheme-to-phoneme decode. The second produces new connected-runtime events for the specified input. Record the command and distinguish those three evidence streams. [AILM quickstart](https://github.com/ActiveInferenceInstitute/active_inference_language_model/blob/4362573bdd4f6738f06b634a0e70f180d3b8062d/docs/guides/quickstart.md)

The catalogue evidence record `ailm-public-quickstart` records the offline demo, including the retained Stage 1 ledger check and local grapheme-to-phoneme output for `science`. The connected-runtime command above is a separate upstream example.

## Interpret a trace

1. Pick one event and identify its prior, prediction, observation, and posterior. Describe the observation visible at that event, the level or clock, and what changed. Record the event count and token coverage alongside the excerpt.
2. Where the trace provides separate letter loss and word loss, identify their own scopes. For an out-of-vocabulary token the full word loss can be `null` with `word_loss_status: infinite_oov`. Retain that status in the report and avoid averaging only covered tokens unless the measure explicitly asks for that.
3. For structured input, use only lowercase ASCII word forms and optional upper-level tags available before the spelling observation. Record whether you supplied tags. When comparing raw and structured traces, apply the same declared information boundary to both. [Connected input and clock contract](https://github.com/ActiveInferenceInstitute/active_inference_language_model/blob/4362573bdd4f6738f06b634a0e70f180d3b8062d/docs/design/connected_runtime.md)

Report the source revision, local runtime, input mode, and run scope. This exercise uses the offline model and can establish the shown local trace. The project has separate environment, source, formal verification, corpus, and publication gates with their own qualification requirements. [AILM release checklist](https://github.com/ActiveInferenceInstitute/active_inference_language_model/blob/4362573bdd4f6738f06b634a0e70f180d3b8062d/docs/method/release_checklist.md)

## Inputs

- AILM source checkout and documented environment
- Synthetic text or structured observations

## Expected outputs

- Local trace showing prior, prediction, observation, and posterior
- Interpretation of coverage and any unmeasured scores

## Sources

- <https://github.com/ActiveInferenceInstitute/active_inference_language_model/blob/4362573bdd4f6738f06b634a0e70f180d3b8062d/docs/guides/quickstart.md>
- <https://github.com/ActiveInferenceInstitute/active_inference_language_model/blob/4362573bdd4f6738f06b634a0e70f180d3b8062d/docs/design/connected_runtime.md>
- <https://github.com/ActiveInferenceInstitute/active_inference_language_model/blob/4362573bdd4f6738f06b634a0e70f180d3b8062d/docs/method/release_checklist.md>
