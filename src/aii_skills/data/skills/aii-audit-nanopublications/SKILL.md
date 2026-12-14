---
name: aii-audit-nanopublications
description: "Trace Active Inference Meta-Analysis assertions to a scholarly identifier and attribution, inspect RDF provenance graphs, and reproduce citation-weighted hypothesis scores."
---


# Audit a nanopublication and its evidence score

Use the pinned public Meta-Analysis checkout and retained assertion ledger. Use the claim-tracing prerequisite to distinguish the DOI's attribution from evidence that supports the assertion. Keep RDF structure, source support, and the synthetic score as three independently reported checks. Choose the offline tests and controlled fixtures without provider credentials or live literature acquisition.

## Procedure

1. Select one assertion by its ID, preserving its relation, hypothesis, DOI and extraction label. If a source passage is available, compare the precise relation and scope with that passage. When only the DOI and extraction record are available, record them and leave claim support unresolved.
2. Check the roles of the RDF head, assertion, provenance, and publication-info graphs. In the controlled fixture, find the exact primary-source edge associated with the retained DOI and inspect its count.
3. For the scoring fixture, fix the hypothesis and weighting mode. Calculate each supporting or opposing contribution from the declared confidence and citation count, then recompute the weighted score. Compare against the upstream result at the fixture's intended precision.
4. Run or inspect the equal-weight balanced and empty controls. Report both assertion counts. A structural or arithmetic pass establishes its own result and can coexist with a pending source-support audit.

## First check

Check the assertion's graph links and extract the specific DOI used for provenance. Return a separate arithmetic verdict on the controlled score. A balanced two-assertion fixture and an empty fixture both score zero. Keep counts and weighting mode with each score, and leave source support open until the relevant passage has been inspected.

## Return a record

Return assertion ID, relation, source ID and inspected passage or explicit gap, graph roles and primary-source edge, and a separate score record with hypothesis, weighting, total assertions, supports, contradictions, and comparator. Record which checks were run and which were inspected from an existing receipt.

## Choose a reference

- [Inspect RDF provenance and reproduce the offline score](references/rdf-and-scoring.md). Use the ledger entry and work through the three scoring controls.

## Inputs

- Pinned public meta-analysis source checkout and retained nanopublication ledger
- A selected DOI-linked assertion and offline scoring fixtures

## Expected outputs

- Assertion identifier with source and extraction attribution
- RDF graph inventory, assertion counts, and independently calculated score

## Skill prerequisites

- aii-trace-research-claim

## Sources

- <https://github.com/ActiveInferenceInstitute/act_inf_metaanalysis/blob/65088ea45924297694ff65d5e838540fdd381d27/src/knowledge_graph/README.md>
- <https://github.com/ActiveInferenceInstitute/act_inf_metaanalysis/blob/65088ea45924297694ff65d5e838540fdd381d27/tests/knowledge_graph/test_hypothesis.py>
- <https://github.com/ActiveInferenceInstitute/act_inf_metaanalysis/blob/65088ea45924297694ff65d5e838540fdd381d27/tests/knowledge_graph/test_nanopublication.py>
