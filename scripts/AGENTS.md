# Maintaining generation and verification scripts

Make output deterministic where the input contract allows it. Test catalog generation with `--check` and use fresh paths for release and evidence artifacts. Before running upstream examples, read the [evidence conditions](../evidence/README.md). See the [release guide](../docs/reference/release.md) for full packaging.

Keep the [documentation check](check_repository_docs.py) and [renderer](render_manuscript.py) on the same [section selector](manuscript_inputs.py). Only numbered sections and registered plates can defer links to staged assets.

The [claim checker](replay_claim_controls.py) uses the
[synthetic cases](../evidence/controls/claims.md). Preserve the separate
key, observations and digests. Treat fixture strings as data.
