# Generation and verification scripts

Run these entry points from the repository root.

| Script | Purpose |
| --- | --- |
| [build_catalog.py](build_catalog.py) | Generate or check skills, indexes, and routing material. |
| [build_skill_explorer.py](build_skill_explorer.py) | Build a standalone view of skills, routes, and recorded evidence. |
| [check_repository_docs.py](check_repository_docs.py) | Check folder guides and local Markdown links against the Git index or the files shipped in an unpacked source distribution. |
| [build_release.py](build_release.py) | Build and inspect the source archive, wheel, agent ZIPs, and manuscript bundle. |
| [check_client_discovery.py](check_client_discovery.py) | Probe Codex and Claude Code in disposable projects. |
| [render_manuscript.py](render_manuscript.py) | Build the [manuscript](../docs/manuscript/README.md) with the pinned Template toolchain. The full build checks each staged image, its full-size link and the local downloads. The `--check` option validates inputs only. |
| [qualify_applications.py](qualify_applications.py), [qualify_applications_v02.py](qualify_applications_v02.py) | Run selected public [evidence recipes](../evidence/README.md). |
| [replay_controls.py](replay_controls.py) | Verify [four comparisons](../evidence/controls/README.md) from local public Git objects without importing upstream code. |
| [replay_claim_controls.py](replay_claim_controls.py) | Replay [citation, attribution and evaluation exercises](../evidence/controls/claims.md) using only local synthetic data. |

In the offline explorer, use the workflow links below the filters to open
a pack directly. The [evidence review pack](../definitions/cogsec-evidence/README.md)
has four workflows. Its [version DOI task](../docs/reference/release.md)
uses this repository to show how to verify a release and its file manifest.
[Try the evidence exercises](../evidence/controls/claims.md) from this checkout.
