---
name: aii-audit-nanopublications
description: "Trace Active Inference Meta-Analysis assertions to a scholarly identifier and attribution, inspect RDF provenance graphs, and reproduce citation-weighted hypothesis scores."
---


# Audit a nanopublication and its evidence score

Run from the pinned public Meta-Analysis checkout. Use the retained assertion ledger for source tracing and the offline knowledge-graph tests for computations. The configured hypotheses and weighting mode are part of the result identity.

```sh
uv sync --locked --extra dev
uv run --locked python -m pytest -q \
  tests/knowledge_graph/test_hypothesis.py tests/knowledge_graph/test_nanopublication.py
```

1. Select one DOI-linked entry in `output/data/nanopublications.jsonl`. Record its assertion ID, scholarly identifier, source endpoint or attribution, hypothesis and extraction provenance available in the row. Read the source and independently check whether it supports the extracted relation. If the source text is unavailable, limit the result to identifier and provenance inspection.
2. Serialize a controlled example with `nanopub_to_rdf`. Confirm the HEAD, ASSERTION, PROVENANCE and PUBINFO graphs and the subject-to-source linkage expected by the upstream tests.
3. Recompute a score for a declared default weighting fixture. Use `log(1 + citations) × confidence` for each assertion and divide signed support-minus-contradiction by total weight. Compare it with `score_hypothesis`. Pair an equal-support-and-contradiction fixture with an empty fixture and report assertion counts alongside both zero scores.
4. Record DOI, attribution, evidence scope, lockfile, count of supporting and opposing assertions, and the weighting scheme. Treat extraction, retrieval, and hypothesis triage as separate procedures. A repeatable computational score can guide source review.

Keep retained-snapshot arithmetic separate from live literature acquisition and a new analysis. The offline tests require neither a provider credential nor a locally running model.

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
