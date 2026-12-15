# Repository tests

The Python tests cover CLI behavior, skill authoring, provenance intake, managed export upgrades, and route ranking. [Fixtures](fixtures/README.md) contain the fixed routing benchmark. Run the full suite with `uv run --locked pytest` or use `uv run --locked pytest tests/test_routing.py` for route changes.

[Exercise controls](test_controlled_replay.py) cover updates under conditional independence, score decomposition, paired sensors and source attribution. Run these tests offline. [The companion replay](../evidence/controls/README.md) verifies the full public inputs separately.

[Claim controls](test_claim_controls.py) cover denominators, citation
chains, conflicting copies and missing evaluation data. Try the
[worked exercises](../evidence/controls/claims.md) before the replay.

[Worked case tests](test_worked_skill_cases.py) exercise the Python
examples in the authored reference modules and check coverage of the
[procedure review](../definitions/procedure-review.md). The review also
names controls for workflows that require other software or evidence.
