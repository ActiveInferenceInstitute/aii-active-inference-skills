# Check release and consumer compatibility

Use this workflow when a release or toolchain upgrade affects an importer. Set a compatibility goal for each consumer, such as source parse and K-dimensional array parity, generated program replay, or exact Lean/GNN bridge proof under a new source pair.

## Procedure

1. Pin the release and asset digests, then identify the consumer revision, pin file, dependencies, installation method, and requested model capability.
2. Run the declared conformance check in separate current and candidate environments. Record what the gate actually exercised, including optional backends or skips.
3. Compare outcomes from equivalent fixtures. Keep parser acceptance, numerical agreement, formal proof, and publication status as separate findings.

## Decide the proposed update

Identify the supported version range, observed capability, exact tested pair, release constraint, and remaining gaps. For a version bump, the reviewed candidate should couple pin, lock, compatibility tests and changed documentation to the same consumer revision. When a required native runtime or asset is unavailable, preserve the last reviewed pin for published guidance and describe which check would permit reevaluation.

## Compare the exact source pairs

For a proposed parser upgrade in a PyMDP consumer, retain the consumer checkout and capability, current and candidate parser IDs, the fixed input digest and the exact native test selected by the consumer. Report separate results for parsing and for comparing beliefs. Check that both executions use the declared tensor axes and tolerance before evaluating a numeric difference.

A passing baseline and a failing candidate under equivalent conditions identify a candidate-specific compatibility issue for that fixture. If the baseline also fails, first locate the common fixture or runtime problem. If the native backend is skipped, retain any parser finding and mark the native comparison unavailable.

## First check

Run the same native GNN fixture through one consumer under its old and proposed pins. Return two source-pair records and a comparison at the declared tolerance. If the candidate parser accepts the fixture but the bridge skips native execution, record the parse result and leave numerical compatibility open. Keep the previous recommendation until the skipped check is measured.

## Choose a reference

- [Compare producer and consumer revisions](references/consumer-checks.md). Open for the PyMDP, FEP Formal, and AILM compatibility checks.
