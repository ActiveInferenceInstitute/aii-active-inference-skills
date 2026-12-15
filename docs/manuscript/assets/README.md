# Manuscript artwork

[cover.png](cover.png) depicts a perception–action loop and the artifacts used to inspect it. The solid arrows carry the observation, posterior and selected action across the loop. The dashed arrow marks where the posterior can enter a trace. The lower row connects model specifications, action and belief traces, and evidence for a scoped claim. This schematic shows roles and relationships without inventing measurements.

Regenerate it from the pinned Template Python environment with `../template/.venv/bin/python scripts/manuscript_cover.py`. The [source diagram](../../../scripts/manuscript_cover.py) uses white, neutral ink, and red to emphasize the selected action and artifact handoffs.

Template adds the title, subtitle, and author details as selectable text. [Publication settings](../config.yaml) carry the alternative text. The render receipt identifies the exact input PNG by SHA-256.

The offline HTML includes the MathJax New Computer Modern web fonts. The
[bundled attribution](mathjax-newcm-notice.txt) distinguishes the WOFF2
glyphs from the JavaScript package. The
[GUST Font License](gust-font-license.txt) and the
[LaTeX Project Public License 1.3c](lppl-1.3c.txt) accompany the fonts in
the bundle's `licenses/` directory, with their original full text.
