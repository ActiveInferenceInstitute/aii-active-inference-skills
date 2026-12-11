---
name: aii-run-ecological-control
description: "Execute Biofirm’s offline synthetic ecological control notebook and explain how observations, inferred state, and actions relate over a short trajectory."
---


# Run a seeded ecological control walkthrough

Use Biofirm's pinned source, packaged configuration and offline notebook. Record the Python, JAX, PyMDP, and lockfile versions. Before executing a notebook, inspect its source and verify it has no credentials, sensitive location inputs, shell escapes, or external provider calls. Use the documented test to run it in an isolated process.

```sh
uv sync --locked --extra dev
uv run --locked python -m pytest -q tests/test_notebook.py
```

1. Open the notebook and trace the configuration into the package's simulation call. Locate the random seed and the state, observation and control components defined by the model.
2. Read the returned simulation summary and records. The upstream fixture expects 10 simulation steps and 11 records including the initial state. Use a separately authorized replay if examining or modifying a new configuration.
3. Explain one transition using the actual recorded values. Identify what the agent observed, what it inferred, and which action was simulated. State the difference between the model's generated ecological quantities and empirical observations.

Preserve the notebook and configuration identities, runtime and test output. A passing run qualifies the seeded offline simulation for its own inputs. Live biological or regional research has separate evidence and access requirements.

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
