# Replay the model qualification runs

Start with the model ledger to choose the START Gaussian, shaded-disc, strict GNN, PyMDP, or RxInfer example. Treat each as a separate check with its own setup.

[Model run ledger](../model-runs.json) identifies each source revision and fixture
checksum. Check out the exact public revisions before running these steps.
Use a fresh output location for each replay. Model recipes have independent
toolchains and are also useful separately.

## START perception dashboard

Install Node.js and Playwright (the recorded run used 24.22.3 and 1.62.1).
From the skill repo, point the test at the compiled page in the verified
START checkout. Set `CHROMIUM_PATH` to an installed browser or provision
Playwright's managed Chromium before the run.

```sh
PLAYWRIGHT_TOOLS="$(mktemp -d)"
npm install --prefix "$PLAYWRIGHT_TOOLS" playwright@1.62.1
NODE_PATH="$PLAYWRIGHT_TOOLS/node_modules" CHROMIUM_PATH=/usr/bin/chromium \
  node evidence/model/verify-start.cjs "$START/examples/vfe/vfe-compiled.html"
```

The test blocks HTTP requests, moves the sensory-precision slider, then
overrides the belief mean. It checks displayed values to an absolute tolerance
of 0.0001. Tailwind styling may be unavailable in this offline mode. See the
[headless run result](start-gaussian.json).

## Step by Step shaded-disc model

Use CPython 3.14 and run from the Step by Step checkout. Its lock pins the GNN
edition used by the lesson.

```sh
uv sync --locked --python 3.14
uv run --frozen --no-sync step-by-step validate
uv run --frozen --no-sync step-by-step lesson foundations --output ../disc-baseline
python - <<'PY'
from pathlib import Path

source = Path("models/perception.md").read_text()
old = "ObservedOutcomes={(0)}"
assert source.count(old) == 1
Path("../disc-edited.md").write_text(source.replace(old, "ObservedOutcomes={(1)}"))
PY
uv run --frozen --no-sync gnn validate --strict ../disc-edited.md
uv run --frozen --no-sync step-by-step run --scenario perception \
  --model ../disc-edited.md --output ../disc-alternate
uv run --frozen --no-sync step-by-step compare ../disc-baseline ../disc-alternate
```

Compare the [baseline](disc-baseline.csv) and [modified](disc-alternate.csv)
summary, using 0.45 × 0.9 / 0.46 and 0.45 × 0.1 / 0.54 as the analytic
concave posteriors. The recorded check accepted absolute differences of at
most 1e-12.

## Strict GNN validation

Use CPython 3.14 and run from the GNN checkout listed in the ledger.

```sh
uv sync --locked --python 3.14 --no-dev
uv run --frozen --no-sync gnn validate \
  input/gnn_files/discrete/actinf_pomdp_agent.md --strict
```

The [strict validator output](gnn-strict.txt) reports 13 variables and 11
connections. The test scope is the parser and its validation rules.

## PyMDP publishing and native inference parity

The PyMDP source must match its ledger revision. Export its declared GNN
dependency into an empty directory using a GNN checkout that contains the pin.

```sh
GNN_PIN="$(mktemp -d)"
git -C "$GNN_CHECKOUT" archive 574a43ed25670d52e1e6c0a8418ab25cb2f47041 src |
  tar -x -C "$GNN_PIN"
export PYMDP_GNN_ROOT="$GNN_PIN/src"
```

From the PyMDP checkout, recreate the recorded environment. Here `$SKILLS`
is the absolute path to the skills repo.

```sh
uv venv --python 3.14 .venv
uv pip install --python .venv/bin/python -r "$SKILLS/evidence/model/pymdp-requirements.txt"
uv pip install --python .venv/bin/python --no-deps --editable .
.venv/bin/python examples/gnn/publish_gnn_spec.py --out-dir ../pymdp-output
PYTHONPATH="$GNN_PIN/src" JAX_PLATFORMS=cpu .venv/bin/python -m pytest \
  -o addopts= test/test_gnn_bridge.py::TestGNNExecutorRoundTrip::test_beliefs_match_pymdp_inference -q
```

The [publishing report](pymdp-parser.txt) verifies the emitted single-factor
model against the pin. The [inference parity test](pymdp-parity.txt) compares
a separate four-step rollout with direct PyMDP inference. Its absolute
tolerance is 1e-6. The [bridge suite](pymdp-bridge-suite.txt) passed 32 tests and 28
subtests with the same parser pin and the public GNN checkout supplied as
`PYMDP_GNN_CHECKOUT`.

## RxInfer Beta-Bernoulli coin flip

Use Julia 1.13.3 in a disposable ActInf_RxInfer checkout. The upstream
`Project.toml` declares compatible dependencies. The captured environment
supplies exact package versions for the example.

```sh
cp "$SKILLS/evidence/model/rxinfer-Manifest.toml" Manifest.toml
julia --project=. --startup-file=no -e 'using Pkg; Pkg.instantiate()'
julia --project=. --startup-file=no examples/coin_flip.jl
```

Compare the posterior mean and standard deviation with the analytic
Beta-Bernoulli result at tolerance 1e-12. Check that the simulated true bias
0.75 lies within the reported 95% credible interval.
