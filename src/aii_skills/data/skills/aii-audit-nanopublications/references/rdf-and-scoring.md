# Inspect RDF provenance and reproduce the offline score

```sh
uv sync --locked --extra dev
uv run --locked python -m pytest -q \
  tests/knowledge_graph/test_hypothesis.py tests/knowledge_graph/test_nanopublication.py
```

1. Select one DOI-linked entry in `output/data/nanopublications.jsonl`. Record its assertion ID, scholarly identifier, source endpoint or attribution, hypothesis and extraction provenance available in the row. Read the source and independently check whether it supports the extracted relation. If the source text is unavailable, limit the result to identifier and provenance inspection.
2. Serialize a controlled example with `nanopub_to_rdf`. Confirm the HEAD, ASSERTION, PROVENANCE and PUBINFO graphs and the subject-to-source linkage expected by the upstream tests.
3. Recompute a score for a declared default weighting fixture. Use `log(1 + citations) × confidence` for each assertion and divide signed support-minus-contradiction by total weight. Compare it with `score_hypothesis`. Pair an equal-support-and-contradiction fixture with an empty fixture and report assertion counts alongside both zero scores.
4. Record DOI, attribution, evidence scope, lockfile, count of supporting and opposing assertions, and the weighting scheme. Treat extraction, retrieval, and hypothesis triage as separate procedures. A repeatable computational score can guide source review.

## Work through the separate observations

The `nanopublication` receipt at `65088ea45924297694ff65d5e838540fdd381d27` lists `nanopub:39807e325794`, assertion `llm_doi:10.1109/LRA.2025.3636032_FEP_UNIVERSALITY`, and extraction attribution `pipeline_2.0.6:v2.0.6`. It verifies an exact `prov:hadPrimarySource` edge and the four populated graph roles. Record the source proposition as unverified if the text supporting the relation is unavailable.

For the independent synthetic calculation, give a supporting assertion confidence 1.0 with 10 citations, and an opposing assertion confidence 0.5 with 20 citations. Their weights are `log1p(10)` and `0.5 × log1p(20)`. The difference divided by their sum gives about `0.2233671171`. Replacing the opposing weight with one equal to the supporting weight yields a balanced zero with two assertions. An empty input yields a zero with no assertions. List those different counts and attach the fixture, hypothesis, and weighting scheme to the numerical observation.

## Keep identifier provenance separate from claim support

Compare two fixture nanopublications that both carry the same DOI. Validate each primary-source edge by its declared RDF predicate. If the public passage supports scope A and an assertion claims scope B, the source edge can remain valid while support for B is insufficient. Report identity, graph validity and support separately from either weighted score.

## Distinguish assertions from independent sources

Use the [pinned public export](https://github.com/ActiveInferenceInstitute/act_inf_metaanalysis/blob/65088ea45924297694ff65d5e838540fdd381d27/output/data/nanopublications.jsonl). Verify SHA-256 `406d3aacac011516129bca132f07e5cfd3501c887fb8f832f02ed30b5f75f2c4` on the raw bytes. Require distinct nanopublication and assertion identifiers and a nonempty paper ID that agrees between assertion and provenance in each row.

The 2,561 rows contain 2,561 distinct assertion identifiers and 1,071 distinct paper identifiers. Two assertions may share one paper. In a disposable pair, duplicate the assertion ID, then separately change one provenance paper ID. Each mutation should fail. Distinct paper identifiers alone cannot establish independent samples, correct attribution in the original publication or support for an extracted claim.

## Locate which graph establishes each claim

Record the assertion triple separately from the provenance relation that points to a source. If the source identifier is present only in publication information, its presence cannot fill the missing primary-source relation. Preserve the graph observation and request the passage for any content claim. Likewise an independently recomputed score belongs to its weighting case even when the provenance record is incomplete.
