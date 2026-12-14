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
