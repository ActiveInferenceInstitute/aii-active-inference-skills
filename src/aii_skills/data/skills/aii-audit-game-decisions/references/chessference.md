# Audit a Chessference position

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
