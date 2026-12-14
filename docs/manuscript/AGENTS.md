# Manuscript editing

Edit the numbered Markdown sections, figure captions, bibliography, and publication settings in this directory. Template reads the plate order from [config.yaml](config.yaml). Each plate source contains one heading and one labeled, captioned image reference. Keep the written abstract on physical PDF page 5 and keep figure labels stable.

Derive numerical claims from the admitted [repository inventory](../../src/aii_skills/data/repositories.json), [routes](../../src/aii_skills/data/routes.json), [skill catalog](../../src/aii_skills/data/skills.json), or [evidence ledger](../../evidence/runs.json). Treat the GNN example as a recorded specification check for one fixture and toolchain. Treat the perception transfer example as a check of the retained numerical fixture. Keep prerequisites and qualification derived from the validated catalog. Edit the [plate generator](../../scripts/manuscript_plates.py) for changes to plot content or accessible descriptions.

Run the source check and pinned PDF and HTML builds in the [manuscript guide](README.md). Check cover placement and selectable text, each plate and caption, the written abstract, citations, and offline HTML navigation. Distribute artifacts with their render receipt.

Regenerate the cover from [its script](../../scripts/manuscript_cover.py) in the pinned plotting environment after editing the artwork. Reserve or read back publication identifiers through the approved release workflow before adding them to Template settings. Check the version DOI against the deposited manifest.
