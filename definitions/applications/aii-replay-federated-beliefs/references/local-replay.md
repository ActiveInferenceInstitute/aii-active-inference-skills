# Fedference aggregation and transcript replay

```sh
uv sync --locked
uv run --locked python examples/02_compare_aggregation_methods.py

FED_RUN="$(mktemp -d)"
uv run --locked python examples/03_federation_boundaries.py --output-dir "$FED_RUN/round"
uv run --locked fedference replay --replay "$FED_RUN/round/replay.json" \
  --beliefs "$FED_RUN/round/beliefs.json" --consensus "$FED_RUN/round/consensus.json" \
  --json --require-nominal-solver
```

1. Compare the naive, robust, and variational outputs with the documented normalized consensus vectors. Explain why normalized weight diagnostics may differ from the coefficients supplied to the log pool.
2. Check the implemented zero-robustness identity. The robust rule and the variational rule with the specified entropy weight both reduce to the project's categorical log pool.
3. Check that the direct, spawned-process, and loopback adapters agree with the canonical aggregate. Explain why the direct per-recipient result omits its own broadcast.
4. Check the replay result has `integrity_valid` and `nominal_solver` true with empty findings. Retain the configuration, input and transcript hashes, and the solver result.
