---
name: aii-audit-nanopublications
description: "Trace Active Inference Meta-Analysis assertions to a scholarly identifier and attribution, inspect RDF provenance graphs, and reproduce citation-weighted hypothesis scores."
---


# Audit a nanopublication and its evidence score

Run from the pinned public Meta-Analysis checkout. Use the retained assertion ledger for source tracing and the offline knowledge-graph tests for computations. The configured hypotheses and weighting mode are part of the result identity.

## Procedure

1. Select a DOI-linked assertion and compare the claimed relation against its source. Report when only identifier and provenance can be checked.
2. Verify the RDF’s graph roles and attribution links for the controlled fixture.
3. Recompute the score with its declared weights and inspect the supporting and opposing counts alongside any zero score.

Keep retained-snapshot arithmetic separate from live literature acquisition and a new analysis. The offline tests require neither a provider credential nor a locally running model.

## First check

Start with one DOI-linked assertion and the controlled RDF fixture. Return the assertion identifier, source linkage and score with its support and opposition counts. If the source text is unavailable, restrict the finding to attribution and keep assertion support unresolved.

## Choose a reference

- [Inspect RDF provenance and reproduce the offline score](references/rdf-and-scoring.md). Open for the retained ledger, RDF checks, exact scoring formula, controls, and offline tests.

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
