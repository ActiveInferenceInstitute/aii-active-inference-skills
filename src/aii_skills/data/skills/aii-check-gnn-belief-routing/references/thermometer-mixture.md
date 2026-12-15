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
fixed exact batch, compare replays' delivery digests.

For the nearby control, copy the topology. Reverse the labels on the
`indoor.belief` port to `["cold", "warm"]`. Copy the messages and reverse
only the `reading-B` numeric payload to `[0.6, 0.4]` so the same values stay
bound to the same labels. Route both copies together with
`gnn-router route thermometers-reordered.json < thermometer-messages-reordered.json`.
Check the same two contributors and destination belief `[0.75, 0.25]`. Its
input identity can change.

For the rejected control, copy the topology and set the `indoor.belief` labels
to `["cold", "cold"]`. Run `gnn-router validate thermometers-duplicate.json`.
The pinned command exits `2` and reports that labels must be unique nonempty
strings. Retain that exit and diagnostic with the replay.

## Explain normalization and contributor identity separately

For each contributor, record its source evidence ID and one labelled probability map alongside the topology weight. Compute the destination numerator and total weight independently. If both cases yield the same normalized vector, compare their contributor lists and destination route as well. Equal vectors can result from different source records. The reordered-copy check preserves the labelled values and may change the input digest.

## Which reduction did the destination request?

The [pinned reducer](https://github.com/ActiveInferenceInstitute/gnn-router/blob/41ac8f1b6983fbe1f797afee4d5c1bf0d4cac2d0/src/gnn_router/routing.py)
distinguishes `mixture` from `bayes`. After moving reading B from warm-first
to cold-first order, the two rows in this fixture are (0.8, 0.2) and
(0.6, 0.4). Reproduce the declared 3:1 mixture. Scaling all the weights
by their largest value leaves the result unchanged and prevents a sum
of very large finite weights from overflowing.

For a separate synthetic contrast, suppose these same numeric rows are
likelihoods of two conditionally independent readings given the state.
Take a uniform prior. This changes the meaning of the inputs. The product
update has no mixture weights. Two normalized posteriors alone would not
justify this likelihood interpretation.

```pycon
>>> from fractions import Fraction as Q
>>> a, b = (Q(4, 5), Q(1, 5)), (Q(3, 5), Q(2, 5))
>>> mixture = tuple((3 * x + y) / 4 for x, y in zip(a, b, strict=True))
>>> def posterior(left, right):
...     mass = [Q(1, 2) * x * y for x, y in zip(left, right, strict=True)]
...     total = sum(mass)
...     return tuple(x / total for x in mass) if total else None
>>> mixture, posterior(a, b)
((Fraction(3, 4), Fraction(1, 4)), (Fraction(6, 7), Fraction(1, 7)))
>>> sum(mixture) == sum(posterior(a, b)) == 1
True
>>> posterior((1, 0), (0, 1)) is None
True

```

Both valid answers sum to one. Only the mixture answers the original
question. The final likelihood pair gives zero joint evidence and leaves
the posterior undefined. The arithmetic here does not execute a router.
