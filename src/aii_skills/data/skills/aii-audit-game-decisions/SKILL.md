---
name: aii-audit-game-decisions
description: "Explain why a simulated chess or card agent chose a legal action. Inspect expected free energy, replay a seeded episode, or compare policies on matched deals."
---


# Audit a simulated game decision

Use this workflow for a legal action, confidence, or policy comparison in a public game simulation. Select the game and model profile before interpreting a score. A Chessference analysis describes one position. A Cardference replay describes one deal. A paired benchmark estimates a contrast on its declared set of deals.

## Procedure

1. Freeze the position or deal, seat or player, model variant, and runtime. For a comparison, pair the same deals and rules across policies.
2. Confirm legal actions and terminal status where available. Preserve the sign and scope of the emitted scores before explaining the selected action.
3. Retain source, fixture, traces and budget alongside model-specific measurements. Match hardware, workload and timing scope when comparing speed.

## First check

Start with the fixed-FEN Chessference case or the single Kuhn deal in the linked references. Return the selected action, its legal-action check, and the corresponding trace row. If the rules, seat, or position differ, qualify the single replay first and defer the paired comparison.

## Choose a reference

- [Audit a Chessference position](references/chessference.md). Inspect a legal move and reconstruct its policy scores under the declared full-board model.
- [Replay a Cardference deal or compare paired policies](references/cardference.md). Check a single Kuhn deal’s replay or compare agents across declared identical deals.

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
