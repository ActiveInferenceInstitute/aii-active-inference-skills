# AILM quickstart and local connected-runtime example

## Select the local execution path

From the source checkout, follow the maintained exact Python and uv setup in the quickstart, then run the locked install. Use the project interpreter explicitly so the source checkout's dependency pins apply.

```sh
uv sync --locked
.venv/bin/python -m ailm
.venv/bin/python scripts/run_connected_ailm.py --text "the man." --trace
```

The first invocation shows the repository's retained Stage 1–6 gate table and a new local grapheme-to-phoneme decode. The second produces new connected-runtime events for the specified input. Record the command and distinguish those three evidence streams. [AILM quickstart](https://github.com/ActiveInferenceInstitute/active_inference_language_model/blob/4362573bdd4f6738f06b634a0e70f180d3b8062d/docs/guides/quickstart.md)

The catalogue evidence record `ailm-public-quickstart` records the offline demo, including the retained Stage 1 ledger check and local grapheme-to-phoneme output for `science`. The connected-runtime command above is a separate upstream example.
