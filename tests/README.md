# Repository tests

The Python tests cover CLI behavior, skill authoring, provenance intake, managed export upgrades, and route ranking. [Fixtures](fixtures/README.md) contain the fixed routing benchmark. Run the full suite with `uv run --locked pytest` or use `uv run --locked pytest tests/test_routing.py` for route changes.
