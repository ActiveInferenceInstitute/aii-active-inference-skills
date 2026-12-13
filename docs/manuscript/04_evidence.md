# Public coverage and recorded observations {#sec:evidence}

The current inventory records **{{ACTIVE_COUNT}}** active, **{{ARCHIVED_COUNT}}** archived, and **{{SELF_COUNT}}** self entries. The per-category distribution below reflects the assigned catalogue category for each public repository. Studies, software, and curricula can span several uses even though the catalogue groups each repository under one primary path.

![Repository entries by assigned category and recorded status. The source is the packaged public repository catalogue.](../figures/repository-coverage.png){#fig:repository-coverage width=90%}

```{=latex}
\FloatBarrier
```

## Recorded checks

The evidence ledger contains **{{RUN_COUNT}}** recorded checks spanning **{{EVIDENCED_SKILL_COUNT}}** distinct skill IDs. Every pass summarizes an observed match under a recorded fixture and environment. The tested cases represent the selected release checks, so this count has no statistical interpretation as a population estimate. The full ledger provides both expected and observed values, including recorded failures or unavailable checks when present.

The active-inference language model trace gives one example of what a recorded result contains. For each input position it retains the top inferred phone and its probability on the selected CPU run. The scores show how confidence can vary across positions in one word. Interpreting them against a phoneme label set or using them as corpus-level accuracy would require a separate comparison.

![Top inferred phone and probability at each position of the recorded language-model trace.](../figures/language-trace.png){#fig:language-trace width=88%}

```{=latex}
\FloatBarrier
```

{{RUN_SUMMARY}}

```{=html}
<p><a href="../runs.json">Open the complete run ledger</a> for each check's exact source, fixture digest, expected result, and observation.</p>
```

```{=latex}
Open \href{runs.json}{the complete run ledger} in the same artifact bundle for each check's exact source, fixture digest, expected result, and observation.
```

The figures and their descriptions, the catalog snapshot, and the ledger are distributed with the artifact bundle. The public source includes the figure generation code. Technical outcomes are limited to the dated or revision-specific run records. Comparisons across libraries require aligning model assumptions, fixtures, and output criteria before interpreting results.
