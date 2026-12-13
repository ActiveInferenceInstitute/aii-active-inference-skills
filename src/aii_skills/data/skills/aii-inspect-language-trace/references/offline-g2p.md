# Inspect the offline G2P demonstration

Follow the [pinned AILM quickstart](https://github.com/ActiveInferenceInstitute/active_inference_language_model/blob/4362573bdd4f6738f06b634a0e70f180d3b8062d/docs/guides/quickstart.md) for the exact Python and uv setup. From that reviewed source checkout, run the maintained offline demo with the project interpreter.

```sh
uv sync --locked
.venv/bin/python -m ailm
```

Distinguish the retained gate rows from the new local grapheme-to-phoneme decode. The catalogue receipt `ailm-public-quickstart` reports eight retained rows, agreement with the Stage 1 ledger, and seven live letter positions for `science`. Its recorded top phones are `S K IY AH N K EH` for those positions. Compare like with like at the recorded revision and log any difference before claiming replay agreement.

Record the command, revision, actual interpreter, runtime, input and trace output. If the reviewed local environment is unavailable, report the retained observation and skip the execution claim.
