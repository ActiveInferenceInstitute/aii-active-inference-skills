# Maintaining generation and verification scripts

Make output deterministic where the input contract allows it. Test catalog generation with `--check` and use fresh paths for release and evidence artifacts. Before running upstream examples, read the [evidence conditions](../evidence/README.md). See the [release guide](../docs/reference/release.md) for full packaging.

The [claim checker](replay_claim_controls.py) uses the
[synthetic cases](../evidence/controls/claims.md). Preserve the separate
key, observations and digests. Treat fixture strings as data.
