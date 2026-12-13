# Replay the public application examples

These are the public CPU application checks for Computeference, GEO-INFER, and AILM. Refer to the ledger for each upstream revision, command, fixture, and runtime before comparing a replay.

Use separate Git checkouts at the revisions in the [application receipts](../application-runs.json). Each checkout supplies its own committed `uv.lock` and local `.venv`. Prepare the recorded CPU environments from the respective checkout roots.

| Checkout | Environment command |
| --- | --- |
| Active Computeference | `uv sync --locked --no-dev --python 3.14` |
| GEO-INFER | `uvx --from uv==0.13.7 uv sync --locked --no-dev --package geo-infer-act --package geo-infer-space` |
| Active Inference Language Model | `uv sync --locked --no-dev` |

Run from the Active Inference Skills root. Substitute paths to those checkouts for the example paths.

```sh
python scripts/qualify_applications.py \
  --computeference ../active-computeference \
  --geo ../GEO_INFER \
  --ailm ../active_inference_language_model \
  --output /tmp/application-runs.json
```

The runner verifies revision and tracked-file cleanliness before executing each example. The fixture digest covers the declared inputs, lockfile, and relevant source-bound fixture bytes. Compare the numerical observations with the checked-in receipts while preserving each run's exact runtime and revision.

- **Active Computeference** checks GNN source binding, exact conjugate inference, and model-to-bundle closure in an isolated local store.
- **GEO-INFER** runs a single synthetic categorical step and evaluates a separate free-energy decomposition from fixed inputs. The H3 tile labels the result.
- **AILM** checks a retained gate table against its ledger and records a fresh local phoneme trace. The gate rows retain their original evidence status.
