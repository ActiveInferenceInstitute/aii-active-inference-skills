# Maintaining replay evidence

- Preserve retained observations at their recorded source revisions. For new runs record the fixture digest, exact command and runtime, expected and observed values, and execution status.
- Treat assumptions, archived artifacts, and upstream claims as distinct from a locally executed result. Label scope restrictions and unavailable checks in the ledger.
- Use disposable outputs and exact public pins for upstream replays. Read the local replay guide before starting its command.
- After a reviewed ledger change, rebuild the catalog and run `uv run --locked aii-skills verify --release` and `uv run --locked python scripts/render_manuscript.py --check`.
