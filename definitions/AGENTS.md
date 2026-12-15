# Maintaining skill definitions

Use [skill authoring](../CONTRIBUTING.md) for changes to a workflow or task profile. Put required behavior and safety boundaries in the workflow and detailed cases in linked references. Record stable skill IDs, supported runtimes, and hard prerequisites in the manifest. Keep route evidence attached to the specific profile and run that established it.

Regenerate with `uv run --locked python scripts/build_catalog.py`. Check the generated changes and run the [routing tests](../tests/test_routing.py).

Maintain one [procedure review](procedure-review.md) row per stable ID.
Link to its workflow and give a concrete check with a contrasting case.
Keep the [worked-case tests](../tests/test_worked_skill_cases.py) aligned
with executable examples and retain source-specific evidence separately.
