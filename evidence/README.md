# Recorded evidence and replay guides

[Try four controlled comparisons](controls/README.md) to check sequential learning, game scoring, cue probabilities and paper attribution. Each exercise separates an answer key from the observation and includes a way to detect a wrong answer.

Open [runs.json](runs.json) for the generated run register. Individual ledgers contain the observed values, expectation, source revision, runtime, and input digest. The catalog packages the same run register for offline inspection.

Run commands from a fresh checkout of the recorded upstream revision. Commands that reference a runner in this repository take the upstream checkout as an explicit input. Inspect the command and its requirements before running it. Where the fixture is upstream, use the recorded path or command to recover it from the pinned revision. The package release verifies the records independently of upstream execution.

The application lane exercises a public Computeference host-only model, a bounded GEO-INFER H3 example, and AILM’s offline demo. The model lane exercises a Gaussian perception lab, a discrete observation change, strict GNN validation, and backend examples. Read each row for the specific claim tested. Retained evidence described in a row remains attributable to its original run.

The v0.2 application and audit pack uses bounded public replays. The model extension checks a shared action-axis fixture on two native backends and verifies a model-record wheel at its tested revision. The learning extension records an independent transfer exercise, a live policy trace, and the College 101 worksheet at its merged revision. [Application replays](application-v02/README.md) · [Model replays](model-v02/README.md) · [Learning replays](learning-v02/README.md)

The [GNN control runs](gnn-runs.json) bind the DOT roundtrip, two-state admission, weighted routing, and public beacon report to their separate upstream revisions. The admission row tests the local planner. The beacon row tests a public structural report. For a multi-file fixture, the recorded digest is the SHA-256 of the input files' individual lowercase SHA-256 values, each followed by a newline, in the order shown in the command or its linked case.

## Find a check

| Question | Record and replay guide |
| --- | --- |
| What skill, source, fixture, and outcome were recorded? | [Run register](runs.json) |
| How do I work the perception and policy exercises? | [Learning exercises](learning-v02/README.md) |
| How were GNN interchange, admission, routing and visualization checked? | [GNN control runs](gnn-runs.json) and the linked skill procedures |
| Which models, parsers, or runtimes were exercised? | [Model checks](model/README.md) and [action-axis and model-record checks](model-v02/README.md) |
| Which public application or research results were replayed? | [Core applications](application/README.md) and [application and audit checks](application-v02/README.md) |
| What did the FEP Formal audit cover? | [FEP Formal checks](audit/README.md) |
| Which native clients discovered the historical release skills? | [Client discovery](client/README.md) |

## Replaying the review and compatibility checks

The [nine review entries](review-runs.json) address nine different questions. Several of them reuse the same command. Count a shared execution once when assessing independence. None of these checks grants a pass to a task profile that lacks its own qualifying record.

For the first eight, use [the reviewed skills checkout](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/457569ea302bb8e776fa773e4202cda7a6b93f58) and its locked development environment on CPython 3.14.10 or 3.15.2. Run each recorded command at that revision. The three tests for routing, authorship and installation hash their own test module. The three [claim checks](controls/claims.md) hash [the shared input record](controls/claim-run.json). The learning and attribution checks hash [the comparison record](controls/run.json), which also identifies the required public Git objects. Those record digests cover the lists of upstream and local inputs. Use a fresh destination for each export.

### Compare the router wheels on one coordinator fixture

These are locally built wheels. Both router builds declare the same version. Build each revision with `uv build --wheel` in its own checkout. Install the coordinator and one router wheel into a fresh environment for each pair and interpreter. Keep the environment first on PATH. Use the coordinator checkout as the working directory. The fixture digest in the ledger identifies `examples/acceptance/fixtures.py`. The wheel digests identify the files observed in this experiment. A rebuild can produce different wheel bytes.

| Source revision | Observed wheel SHA-256 |
| --- | --- |
| [Coordinator](https://github.com/ActiveInferenceInstitute/gnn-orchestrate/tree/e458a96595744d28c207769bda8125302a3f105f) | `2d187c78179285b76bca442daa82f4df1b26f15a969eab8e93ce5e97c8afb8d9` |
| [Baseline router](https://github.com/ActiveInferenceInstitute/gnn-router/tree/1ca5a3d24f1899546cbad8dae2c164d67920c721) | `e9156baee62a5e80038bc9f6c81968e0ae324e80af5ceab03bba8dbb1bba6133` |
| [Candidate router](https://github.com/ActiveInferenceInstitute/gnn-router/tree/9083644c8a249dc9451edfccf683be69a947e4e2) | `158e94ed23506236c2f25e2719d1e87ad9b114eb9f9f87c7e0fdcfdc8ba9cfa0` |

```sh
command -v gnn-router
command -v gnn-orchestrate
python -VV
python examples/acceptance/demonstrate.py evidence --output "$(mktemp -d)/run"
```

Use Linux x86_64 with both Python versions above. Compare the five deliveries, posterior, mixture and extension in the JSON output. The extension should give 0.2 and 0.8. Use the stated absolute tolerance for each component. A missing executable, a different fixture or a mismatch in state order leaves the comparison unresolved. The check does not qualify a published release, a new policy or malformed inputs.
