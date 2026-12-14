# Check GNN belief routing

Use this when several publishers contribute distributions to one declared destination. Align each vector by its category labels and examine the routing explanation before comparing values.

## Procedure

1. Validate the topology at the pinned router revision. Identify the destination schema, source weight for each input, and contribution policy.
2. Read the labelled inputs and convert each vector to destination order. For each destination category, sum weight times belief and divide by total weight; check normalization.
3. Compare the independent values, contributor IDs, destination and delivery digest with the native output. Replay one identical input batch to check determinism.
4. Run a representation control with topology labels and corresponding message values moved together, and reject a topology with a repeated port label. Record the observed routing outcome and source identity.

## Boundary

If the topology or message schema is rejected, stop before interpreting the resulting belief. Explain when a numeric agreement alone cannot establish contributor lineage.

## First check

Use the [two-publisher example](references/thermometer-mixture.md). Report the destination label order, two evidence IDs, and weighted belief. Compare a copy in which one publisher's labels and values are permuted together. If only its labels move, the numbers now denote different events. Treat that as a changed input and recompute before interpreting the result.
