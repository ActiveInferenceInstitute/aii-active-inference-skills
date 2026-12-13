# Inspect and run the seeded Biofirm notebook

```sh
uv sync --locked --extra dev
uv run --locked python -m pytest -q tests/test_notebook.py
```

1. Open the notebook and trace the configuration into the package's simulation call. Locate the random seed and the state, observation and control components defined by the model.
2. Read the returned simulation summary and records. The upstream fixture expects 10 simulation steps and 11 records including the initial state. Use a separately authorized replay if examining or modifying a new configuration.
3. Explain one transition using the actual recorded values. Identify what the agent observed, what it inferred, and which action was simulated. State the difference between the model's generated ecological quantities and empirical observations.
