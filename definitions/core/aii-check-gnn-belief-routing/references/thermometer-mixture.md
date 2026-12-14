# Check GNN belief routing with a pinned fixture

From the pinned `gnn-router` checkout, use the example topology and records.

```sh
gnn-router validate examples/thermometers.json
gnn-router explain examples/thermometers.json --messages < examples/thermometer-messages.json
gnn-router route examples/thermometers.json < examples/thermometer-messages.json
```

Write each contribution as a label-to-probability map, reorder it to the
destination labels, and compute the weighted normalized mixture manually.
Check that the reported delivery includes both source evidence IDs. For a
fixed exact batch, compare replays' delivery digests. Permute labels and
associated probabilities together in one copy and compare the numeric
result. Its input identity can change. Duplicate one label in another copy
and check for structured rejection or exclusion of that invalid contribution.
Record the observed behavior and the delivery evidence in both cases.
