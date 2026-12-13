# FEP Formal audit examples

The two receipts distinguish the FEP Formal catalogue run from the Institute readiness assessment. Use the catalogue to inspect generated projections and the readiness report to inspect specific blockers.

Both runs use a public checkout of `ActiveInferenceInstitute/fep_formal` at `2c013aaf8797791644d837c5d8396e446cf7b529`. The catalog and readiness checker answer different questions about that revision. [Pinned checkout](https://github.com/ActiveInferenceInstitute/fep_formal/tree/2c013aaf8797791644d837c5d8396e446cf7b529)

## Reproduce the formalism catalog

With uv 0.13.7, run this command from the FEP Formal checkout.

```bash
bash scripts/setup_checkout.sh --catalogue-only
```

Inspect `summary.json` in the `run_dir` printed by the command. The run completed with 168 topics, current atlas and dashboard projections, and `verified_topics: 0`. The `Gauss Sessions` stage was `not_run`. The fixture digest is the upstream `catalogue_sources_sha256` value. [Recorded results](fep-formal-catalogue.json)

## Evaluate repository readiness

Use the Institute's public `.github` checkout at `4c20bcb63022cff16614cc6568ce71f4a2b8f4a6`. Set `FEP_CHECKOUT` to the local, pinned FEP Formal checkout. Run these commands from the `.github` checkout.

```bash
uv sync --locked --no-dev --python 3.15
uv run --locked --no-dev python scripts/check_readiness.py \
  --repo ActiveInferenceInstitute/fep_formal --path "$FEP_CHECKOUT" --json
uv run --locked --no-dev python scripts/check_readiness.py \
  --repo ActiveInferenceInstitute/fep_formal --path "$FEP_CHECKOUT" --check
```

The JSON report reproduced byte-for-byte on a second run. The blocking gate exited 3. It flagged `PY-COVERAGE-RUN`, `PY-RUFF-CI`, and `PY-UVLOCK-CHECK` under standard 1.1.0. These criteria match declared workflow text. The report marks `actionlint` unavailable because the command was absent during that run and marks three GitHub inheritance checks unavailable because API checks were disabled. The fixture digest covers the standard's `tiers.yaml`. [Recorded report](fep-formal-readiness.json) · [Pinned standard](https://github.com/ActiveInferenceInstitute/.github/tree/4c20bcb63022cff16614cc6568ce71f4a2b8f4a6/standards)
