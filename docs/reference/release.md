# Release procedure

Run the checkout checks on Python 3.14 and 3.15. The release gate requires specific named launch runs, including independent PyMDP and RxInfer evidence. Review the source pins and evidence at the exact revisions in the ledger.

1. Update package and citation metadata and regenerate with `uv run python scripts/build_catalog.py`.
2. Complete the checks, record the readiness baseline, and commit the reviewed source on `main`.
3. Render the manuscript using the [pinned Template toolchain](../manuscript/README.md).
4. Run `uv run python scripts/build_release.py --out dist/release --codex PATH_TO_CODEX --claude PATH_TO_CLAUDE` from the clean checkout. The builder checks the manuscript receipt, builds the wheel and source distribution, smoke-tests the wheel offline on both Python versions, and rebuilds it from the shipped source archive. It stages each pack for all three layouts and includes the tagged PDF, offline manuscript bundle, and standalone catalog explorer. It records member checksums and native discovery in the resulting release manifest.
5. Compare the checksums and package version with the intended edition. For a GitHub release, publish the reviewed tag, release notes, and the contents of `dist/release/` through the Institute’s repository. Link the exact artifacts and the evidence register in the release notes.

## Archive a manuscript edition on Zenodo

Reserve the production version DOI before committing the final manuscript metadata. Keep Template's concept DOI on the cover and the exact edition DOI in the availability statement and preferred citation. Render and package the merged commit with the recorded Template revision. Confirm the complete deposit file list, sizes, and checksums before publishing the deposit. After Zenodo registers the DOI, verify that it resolves to the intended edition and compare the public downloads with the SHA-256 manifest. [Zenodo DOI reservation and registration](https://help.zenodo.org/docs/deposit/describe-records/reserve-doi/)

The [v0.4.0 edition](https://doi.org/10.5281/zenodo.25216384) binds the manuscript, explorer, bundles, wheel, and source distribution to one reviewed Git commit. Its archive manifest identifies that commit and the pinned Template revision.

The wheel includes the optional CogSec Evidence pack. Use `aii-skills export --pack cogsec-evidence` to stage that pack. Use the three base ZIPs for a direct core install. ZIPs with a pack suffix add that pack and its prerequisites. The release manifest records the pack, target, and member digests of each archive.
