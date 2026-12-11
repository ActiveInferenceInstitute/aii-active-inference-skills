---
name: aii-audit-game-decisions
description: "Explain why a simulated chess or card agent chose a legal action. Inspect expected free energy, replay a seeded episode, or compare policies on matched deals."
---


# Audit a simulated game decision

Use this workflow for a legal action, confidence, or policy comparison in a public game simulation. Select the game and model profile before interpreting a score. A Chessference analysis describes one position. A Cardference replay describes one deal. A paired benchmark estimates a contrast on its declared set of deals.

## Chessference

Use the pinned source and its locked Python 3.12–3.14 environment. Analyze the fixed public position from the repository README.

```sh
uv sync --locked
uv run --locked --no-sync gnn-chess analyze --fen "6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1"
uv run --locked --no-sync python -m pytest -q tests/test_efe.py
```

1. Record the FEN, player to move, agent model and selected move. Confirm that the move is in the legal set.
2. Inspect the available policy scores and whether the agent uses state information gain, parameter information gain or a future term. Reconstruct the emitted total using the profile recorded for the analyzed position.
3. For the full-board model's default formula, start with expected preference cost, subtract the weighted parameter information gain, then add the future term. When state information gain is enabled, also subtract outcome entropy minus ambiguity. Preserve the source definition of each field.
4. Report why the action is selected under this model. Rank and explain close alternatives using the emitted components. If a client only reports the selected move, use the documented `GNNChessAgent` decision history to get the remaining trace.

## Cardference

Use the pinned checkout, committed lock, and README's public Kuhn example. Build the seat-zero `build_game_gnn_agent("kuhn", seat=0, players=2)`, pair it with `RandomAgent()`, initialize `Orchestrator` with `SeedTree(7)`, and play deal 0. Feed the returned episode to `engine.replay(result)`. Check that the last state is terminal, the replayed state equals the recorded final state, and the two Kuhn payoffs sum to zero. For each decision inspect the action and legal set, the finite posterior, the policy posterior normalization and the declared sign of `neg_efe`.

To compare policies, use identical deals and declared seats with explicit budgets. Write new artifacts to a fresh directory.

```sh
CARD_RUN="$(mktemp -d)"
uv run --locked python -m gnn_cards.bench.compare --game kuhn \
  --agents random,first-legal --reference random --deals 20 --root-seed 7 \
  --out "$CARD_RUN/kuhn.json" --report "$CARD_RUN/kuhn.md"
```

Retain the input, model and environment pins, numeric observations, and route outcome. Preserve per-deal pairs when recomputing intervals. Compare timings only after checking matching hardware, workload, warmup, legal actions, and timing scope.

## Inputs

- Pinned public Chessference or Cardference source checkout
- Offline FEN position or seeded Kuhn deal
- The source project's locked Python environment

## Expected outputs

- Legal action trace, policy probabilities, and model-specific score terms
- A replay-verified terminal state or a matched-deal comparison with scope

## Skill prerequisites

- aii-discrete-perception

## Sources

- <https://github.com/ActiveInferenceInstitute/Active_Chessference/blob/3c19fe9d064980dacaff1fcbcc83cdec0c03f479/README.md>
- <https://github.com/ActiveInferenceInstitute/Active_Chessference/blob/3c19fe9d064980dacaff1fcbcc83cdec0c03f479/src/gnn_chess/aif/efe.py>
- <https://github.com/ActiveInferenceInstitute/Active_Chessference/blob/3c19fe9d064980dacaff1fcbcc83cdec0c03f479/tests/test_efe.py>
- <https://github.com/ActiveInferenceInstitute/Active_Cardference/blob/193612180aa939c694251c421fde23404876d015/README.md>
- <https://github.com/ActiveInferenceInstitute/Active_Cardference/blob/193612180aa939c694251c421fde23404876d015/docs/benchmarks/reproduction.md>
