# Public coverage and recorded observations {#sec:evidence}

The snapshot contains **{{ACTIVE_COUNT}}** active, **{{ARCHIVED_COUNT}}** archived, and **{{SELF_COUNT}}** self entries. The per-category distribution reflects the catalogue's assigned primary use for each repository. A single repository can support multiple audiences, skills, and tasks despite appearing in one category.

![Repository entries by assigned category and recorded status. The source is the packaged public repository catalogue.](../figures/repository-coverage.png){#fig:repository-coverage width=90%}

```{=latex}
\FloatBarrier
```

## Recorded checks

The ledger contains **{{RUN_COUNT}}** checks owned by **{{EVIDENCED_SKILL_COUNT}}** unique skills. A pass means that the observed result met the expectation written for that check. The readiness example makes the distinction concrete. The retained check showed that two reports agreed byte for byte and successfully recorded a blocking gate outcome for the target repository. The check passing is compatible with the target repository failing its own readiness gate.

{{RUN_SUMMARY}}

These units have different denominators. Skill counts describe breadth of the catalogue. Profile counts describe task-specific pointers and their bound outcomes. Run counts describe retained observations. The profiles and fixtures were selected for release qualification, not randomly sampled from the ecosystem or its users. A skill without a run may still offer a useful documentary procedure. It should be evaluated at the scope of the evidence supplied by the reader.

The selected CPU language-model run illustrates how a numerical output can carry several distinct claims. The trace for the letters of “science” records the top inferred phone and its probability at each input position. The values show differences in model confidence across the positions of one word. A pronunciation score, model calibration estimate, or generalization result would need labeled data and a separately defined sampling and comparison procedure. The connected language workflow is a reference-only profile. The offline word trace cannot supply the missing connected result.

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

The two kinds of release verification also differ. Catalogue tests check assembly, link and digest integrity, routing, and the behavior of readers and exports. The selected domain checks exercise upstream models or research workflows under their declared conditions. Passing one kind cannot substitute for passing the other.
