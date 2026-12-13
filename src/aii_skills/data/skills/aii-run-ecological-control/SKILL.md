---
name: aii-run-ecological-control
description: "Execute Biofirm’s offline synthetic ecological control notebook and explain how observations, inferred state, and actions relate over a short trajectory."
---


# Run a seeded ecological control walkthrough

Use Biofirm's pinned source, packaged configuration and offline notebook. Record the Python, JAX, PyMDP, and lockfile versions. Before executing a notebook, inspect its source and verify it has no credentials, sensitive location inputs, shell escapes, or external provider calls. Use the documented test to run it in an isolated process.

## Procedure

1. Inspect the model configuration alongside the notebook before running the maintained test.
2. Compare the simulation summary with the expected step and record counts. If you want a different configuration, scope it as a separate replay.
3. Explain one transition in terms of observation, inference and simulated action.

Preserve the notebook and configuration identities, runtime and test output. A passing run qualifies the seeded offline simulation for its own inputs. Live biological or regional research has separate evidence and access requirements.

## First check

Start with the pinned seeded notebook when asked to explain a simulated policy decision. Check its 10 time steps and 11 records including the initial state, then annotate one observation and ensuing action. If the reviewed notebook or the pinned runtime is unavailable, inspect the retained summary and label it as a recorded result.

## Choose a reference

- [Inspect and run the seeded Biofirm notebook](references/seeded-notebook.md). Open for the official locked test, exact expected counts, and entrypoint checks.

## Inputs

- Pinned public Biofirm source, notebook, and locked development environment
- Packaged configuration and declared deterministic seed

## Expected outputs

- A short trajectory with simulation step and record counts
- An explanation of the observed input, state estimate, and control action

## Skill prerequisites

- aii-discrete-perception

## Sources

- <https://github.com/ActiveInferenceInstitute/Biofirm/blob/e7cf4e54e1c48da54d8c2d9fbfad44b04896a340/docs/guides/notebooks/README.md>
- <https://github.com/ActiveInferenceInstitute/Biofirm/blob/e7cf4e54e1c48da54d8c2d9fbfad44b04896a340/docs/guides/notebooks/ActInf_BioFirm_v_011.ipynb>
- <https://github.com/ActiveInferenceInstitute/Biofirm/blob/e7cf4e54e1c48da54d8c2d9fbfad44b04896a340/tests/test_notebook.py>
- <https://github.com/ActiveInferenceInstitute/Biofirm/blob/e7cf4e54e1c48da54d8c2d9fbfad44b04896a340/docs/gate.md>
