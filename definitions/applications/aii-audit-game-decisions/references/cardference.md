# Replay a Cardference deal or compare paired policies

Use the pinned checkout, committed lock, and README's public Kuhn example. Build the seat-zero `build_game_gnn_agent("kuhn", seat=0, players=2)`, pair it with `RandomAgent()`, initialize `Orchestrator` with `SeedTree(7)`, and play deal 0. Feed the returned episode to `engine.replay(result)`. Check that the last state is terminal, the replayed state equals the recorded final state, and the two Kuhn payoffs sum to zero. For each decision inspect the action and legal set, the finite posterior, the policy posterior normalization and the declared sign of `neg_efe`.

To compare policies, use identical deals and declared seats with explicit budgets. Write new artifacts to a fresh directory.

```sh
CARD_RUN="$(mktemp -d)"
uv run --locked python -m gnn_cards.bench.compare --game kuhn \
  --agents random,first-legal --reference random --deals 20 --root-seed 7 \
  --out "$CARD_RUN/kuhn.json" --report "$CARD_RUN/kuhn.md"
```

Retain the input, model and environment pins, numeric observations, and route outcome. Preserve per-deal pairs when recomputing intervals. Compare timings only after checking matching hardware, workload, warmup, legal actions, and timing scope.
