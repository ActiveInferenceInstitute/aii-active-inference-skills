# Maintaining skill definitions

Use [skill authoring](../CONTRIBUTING.md) for changes to a workflow or task profile. Put required behavior and safety boundaries in the workflow and detailed cases in linked references. Record stable skill IDs, supported runtimes, and hard prerequisites in the manifest. Keep route evidence attached to the specific profile and run that established it.

Regenerate with `uv run --locked python scripts/build_catalog.py`. Check the generated changes and run the [routing tests](../tests/test_routing.py).
