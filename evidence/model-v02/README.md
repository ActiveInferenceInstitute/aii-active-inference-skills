# Replay the GNN model qualification

The recorded model checks cover shared action-axis parity and the CLI and schema packaged in the candidate GNN model-record wheel.

The [run ledger](../model-v02-runs.json) records the model bytes, source revisions, observed outcomes, and runtime identities. Use disposable output directories and the exact GNN revision identified for each run.

## Shared transition-axis trace

Use GNN v6.0.0 at commit `574a43ed25670d52e1e6c0a8418ab25cb2f47041`. From that checkout, install its locked Python environment and instantiate the committed Julia project.

```sh
uv sync --frozen --no-dev
julia --startup-file=no --project=src/gnn/execute/rxinfer \
  -e 'using Pkg; Pkg.instantiate()'
```

From a fresh output directory, point `$GNN` at that checkout and `$SKILLS` at this repo.

```sh
"$GNN/.venv/bin/gnn" validate \
  "$GNN/input/gnn_files/discrete/two_state_bistable.md" --strict
PYTHONPATH="$GNN/src" JAX_PLATFORMS=cpu "$GNN/.venv/bin/python" \
  "$SKILLS/evidence/model-v02/verify_axis.py" "$GNN" axis-pymdp.json
julia --compiled-modules=existing --pkgimages=existing --startup-file=no \
  --project="$GNN/src/gnn/execute/rxinfer" \
  "$SKILLS/evidence/model-v02/verify_axis.jl" axis-pymdp.json > axis-rxinfer.json
```

The two native filters use the same categorical state labels, observation tape `[0,1,0]`, and action tape `[0,1]`. Each RxInfer run interprets only a prefix and contributes its terminal marginal. The [PyMDP receipt](axis-pymdp.json) includes the strict extraction, canonical tensor, Fraction-based reference, and swapped-action control. The [RxInfer receipt](axis-rxinfer.json) checks both native traces against the shared reference. Julia 1.13.3 emitted a Reseau world-age warning while importing dependencies and completed both numerical checks.

## Installed model-record interface

The [GNN model-record pull request](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/pull/592) qualified source commit `677207b09f88e02ec843f9927ffb5e037b0b1eaf`. The [merged main commit](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/commit/f6e09960b6ff855437989a323b17f25b74f4d0d9) has the same source tree. Set `$GNN` to the pinned checkout, `$SKILLS` to this repo, and `$OUTPUT` to an empty absolute path outside both.

```sh
(
  cd "$GNN"
  UV_PROJECT_ENVIRONMENT="$OUTPUT/runtime" uv sync --frozen --no-dev --no-install-project
  uv build --wheel --out-dir "$OUTPUT"
)
uv pip install --python "$OUTPUT/runtime/bin/python" --no-deps \
  "$OUTPUT/generalized_notation_notation-6.0.0-py3-none-any.whl"
cd "$OUTPUT"
"$OUTPUT/runtime/bin/python" "$SKILLS/evidence/model-v02/verify_record.py" \
  "$GNN" "$OUTPUT/runtime"
```

The verifier rejects an import from the source checkout. It checks the advertised schema ID and readable schema, recomputes each source digest, and probes the missing-file error. The [installed report](installed-record.json) records the three independent exits and the wheel's version and VCS identity. The run ledger binds the tested wheel by SHA-256.
