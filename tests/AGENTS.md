# Maintaining repository tests

Use committed fixtures and disposable project directories. For export changes, check both first-time installs and upgrades with existing receipts, including modified files and interrupted writes. Keep unit tests offline and run optional native discovery through the [separate client probe](../scripts/check_client_discovery.py).

For link regressions, leave generated files on disk when testing removal from the index. Withhold staged assets only in a disposable bundle.

For [claim controls](test_claim_controls.py), exercise both valid variations
and deliberate failures. Keep changed records in memory or temporary paths.
