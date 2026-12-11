---
name: aii-replay-federated-beliefs
description: "Compare categorical belief aggregation in Active Fedference and verify agreement across direct, local process, and loopback round adapters with an offline replay receipt."
---


# Replay federated belief aggregation

Use the default locked public environment with the committed categorical inputs. It includes the local example ladder. Record the source revision, interpreter, lock digest, and example configuration.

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

The example uses synthetic beliefs and local transports. Its receipt covers code paths and solver behavior for that explicit configuration. Confirmatory conclusions require the separate, source-bound research profiles described upstream.

## Inputs

- Pinned public Active Fedference source checkout and default locked environment
- Categorical belief vectors with shared support
- New local output directory

## Expected outputs

- Consensus vectors and effective weight diagnostics
- Replay integrity result with solver status and transport scope

## Skill prerequisites

- aii-gaussian-perception

## Sources

- <https://github.com/ActiveInferenceInstitute/Active_Fedference/blob/9480527e5b412264bfb84281f1cca21a0defe376/examples/README.md>
- <https://github.com/ActiveInferenceInstitute/Active_Fedference/blob/9480527e5b412264bfb84281f1cca21a0defe376/examples/02_compare_aggregation_methods.py>
- <https://github.com/ActiveInferenceInstitute/Active_Fedference/blob/9480527e5b412264bfb84281f1cca21a0defe376/examples/03_federation_boundaries.py>
