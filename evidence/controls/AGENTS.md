# Maintaining the comparison exercises

Follow the [evidence guidance](../AGENTS.md). Keep the synthetic answer key separate from [the observations](observed.json). Recompute the fractions independently before changing the key. Verify every input digest and rerun [the checker](../../scripts/replay_controls.py) and [negative tests](../../tests/test_controlled_replay.py). Preserve the earlier game record and the individual catalog runs. Do not count a second reading of the same file as another upstream execution.

For [the claim exercises](claims.md), keep the answer key independent of
the structured inputs. Treat R18 as a constructed contrast. Verify the
digests of the exact exercise revision, record each interpreter, and rerun
[the claim tests](../../tests/test_claim_controls.py) and the original
comparison suite. Changes to teaching cases never supersede historical
measurements.
