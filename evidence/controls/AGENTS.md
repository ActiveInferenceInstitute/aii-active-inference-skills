# Maintaining the comparison exercises

Follow the [evidence guidance](../AGENTS.md). Keep the synthetic answer key separate from [the observations](observed.json). Recompute the fractions independently before changing the key. Verify every input digest and rerun [the checker](../../scripts/replay_controls.py) and [negative tests](../../tests/test_controlled_replay.py). Preserve the earlier game record and the individual catalog runs. Do not count a second reading of the same file as another upstream execution.
