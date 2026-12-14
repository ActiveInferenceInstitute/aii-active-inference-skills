# Public coverage and recorded observations {#sec:evidence}

The snapshot contains **{{ACTIVE_COUNT}}** active, **{{ARCHIVED_COUNT}}** archived, and **{{SELF_COUNT}}** self entries. The per-category distribution reflects the catalogue's assigned primary use for each repository. A single repository can support multiple audiences, skills, and tasks despite appearing in one category.

![Repository entries by assigned category and recorded status. The source is the packaged public repository catalogue.](../figures/repository-coverage.png){#fig:repository-coverage width=90%}

```{=latex}
\FloatBarrier
```

## Recorded checks and their denominators

The ledger contains **{{RUN_COUNT}}** checks owned by **{{EVIDENCED_SKILL_COUNT}}** unique skills. A pass means that the observed result met the expectation written for that check. The readiness example makes the distinction concrete. The retained check showed that two reports agreed byte for byte and successfully recorded a blocking gate outcome for the target repository. The check passing is compatible with the target repository failing its own readiness gate.

{{RUN_SUMMARY}}

At this snapshot, **{{QUALIFIED_ROUTE_COUNT}}** of **{{TASK_ROUTE_COUNT}}** task profiles are marked pass by the catalogue rule in @sec:design.

These units have different denominators. Skill counts describe breadth of the catalogue. Profile counts describe task-specific pointers and their bound outcomes. Run counts describe retained observations. The profiles and fixtures were curated for release qualification. Published counts apply to this catalogue and have no sampling interpretation over other projects or users. A skill without a run may still offer a useful documentary procedure. It should be evaluated at the scope of the evidence supplied by the reader.

The selected CPU language-model run illustrates how a numerical output can carry several distinct claims. The trace for the letters of “science” records the top inferred phone and its probability at each input position. The values show differences in model confidence across the positions of one word. A pronunciation score, model calibration estimate, or generalization result would need labeled data and a separately defined sampling and comparison procedure. The connected language workflow is a reference-only profile. The offline word trace cannot supply the missing connected result.

```{=latex}
\clearpage
```

![Top inferred phone and probability at each position of the recorded language-model trace.](../figures/language-trace.png){#fig:language-trace width=88%}

```{=latex}
\FloatBarrier
```

```{=html}
<p><a href="../runs.json">Open the complete run ledger</a> for each check's exact source, fixture digest, expected result, and observation.</p>
```

```{=latex}
Open \href{runs.json}{the complete run ledger} in the same artifact bundle for each check's exact source, fixture digest, expected result, and observation.
```

## Interpreting what passed

The readiness run passes when it faithfully reports a blocking gate for the target. In the axis example, an intentionally changed transition action triggers a detectable mismatch. The three relevant propositions are the condition being tested, the expected response, and the observed result. A pass belongs to the comparison between expectation and observation.

Catalogue tests check assembly, links and digests, deterministic routing, and exporter behavior. Domain checks exercise a specified upstream model or research workflow. Independent comparisons add another execution or recomputation with its own recorded method and uncertainty. Report these as separate forms of evidence so that a failure can be attributed to the part of the procedure it tests. The per-skill inventory in @sec:inventory shows where the ledger records a skill-owned check and where an eligible profile may supply a route-level evidence link.
