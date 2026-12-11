# Release procedure

Run the checkout checks on Python 3.14 and 3.15. The release gate requires specific named launch runs, including independent PyMDP and RxInfer evidence. Review the source pins and evidence at the exact revisions in the ledger.

1. Update package and citation metadata and regenerate with `uv run python scripts/build_catalog.py`.
2. Complete the checks, record the readiness baseline, and commit the reviewed source on `main`.
3. Render the manuscript using the [pinned Template toolchain](../manuscript/README.md).
4. Run `uv run python scripts/build_release.py` from the clean checkout. The builder checks the manuscript receipt, builds the wheel and source distribution, smoke-tests the wheel offline on both Python versions, stages the three core skill bundle layouts, and writes checksums.
5. Compare the checksums and package version with the intended tag. Publish the tag, release notes, and the contents of `dist/release/` through the Institute’s GitHub repository. Link the exact release artifacts and the evidence register in the release notes.

The wheel includes the optional CogSec Evidence pack. Use `aii-skills export --pack cogsec-evidence` to stage that pack. The three ZIPs contain the core skills for a direct install.
