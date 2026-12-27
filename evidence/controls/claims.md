# When does a second report add evidence?

A result can be arithmetically correct and still be used outside its
scope. Start with the [structured inputs](claim-inputs.json). Write down
your answers to the three questions below before checking the
[expected answers](claim-expected.json) and [observed values](claim-observed.json).

## Which denominator supports the citation?

In the [maze example](../../definitions/cogsec-evidence/aii-cogsec-citation-integrity/references/maze-generalization.md),
the first three mazes contribute 9, 8 and 10 successes in ten trials each.
Both pooling and averaging give 90%. Now weight the two smaller examples.

| Estimand | Calculation for the unequal groups | Answer |
| --- | --- | --- |
| Success of a uniformly selected observed trial | (8 + 1) / (10 + 2) | 75% |
| Mean success rate when each maze gets equal weight | (8/10 + 1/2) / 2 | 65% |

A citation that claims 75% should name the population of trials. The
equally weighted mean answers a different question. With no counts,
the script returns null. The result says nothing about unseen mazes.

## Which statements have distinct origins?

Start from [the shared-run exercise](../../definitions/cogsec-evidence/aii-cogsec-claim-provenance/references/shared-run.md).
The structured variant makes the review cite the lab note, which cites
run R17 on fixture F2. Those three records have one identifiable origin.
The variant also introduces a hypothetical R18 on fixture F3 and an
unattributed copy. All five notes report 0.80.

| Observation | Interpretation |
| --- | --- |
| Two named runs | The fixtures differ. Record both scopes before evaluating a replication claim. |
| One unattributed copy | The matching value alone cannot identify its origin. |
| A review changed to 0.81 | Report a conflict with the named origin. Keep the original attribution. |

Follow each explicit citation back to its run. A missing citation and
a broken reference require different treatment. Null leaves the origin
unresolved. A dangling identifier or cycle invalidates the exercise.
The result compares each attributable statement with its origin and
flags differences from the anchor fixture. It does not infer authorship
or statistical independence.

## What does a reproducible setup establish?

[The release example](../../definitions/cogsec-evidence/aii-cogsec-source-credibility/references/simulation-release.md)
reports a seed, dependency pins, inputs and a command. The script
checks the presence of these fields. It never executes the command.
Without a held-out table the performance difference is unknown.

In the second scenario, accuracy of 0.78 versus 0.76 gives **two percentage
points** across two reported environments. The supplied table has no
uncertainty estimates. An absent threshold leaves the criterion unresolved.
For practice, compare a threshold of 0.78 with one of 0.79. The rule is
accuracy greater than or equal to the stated threshold. This exercise
cannot establish statistical significance or performance on other tasks.

## Reproduce and test the judgments

From the repository root, run the following commands in the locked environment.

```sh
uv run --locked python -B scripts/replay_claim_controls.py
uv run --locked pytest -q tests/test_claim_controls.py
```

The [December 27 replay receipt](claim-run-2026-12-27.json) binds the current lock,
program, inputs and both answer files. The [December 22 receipt](claim-run-2026-12-22.json)
retains the previous lock and checker digests. The [original run record](claim-run.json)
retains the historical digests and can be replayed in its
[reviewed checkout](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/457569ea302bb8e776fa773e4202cda7a6b93f58).
The [program](../../scripts/replay_claim_controls.py) checks the edition's
digests before comparing exact fractions against both answer files. The
[negative controls](../../tests/test_claim_controls.py) modify disposable copies.
The [v0.4.0 receipt](claim-run-v0.4.0.json) records the original lock.

These structured fixtures were transcribed and extended by hand. They
exercise arithmetic and explicit attribution. Text interpretation,
genuine replication, human performance and the truth of a publication
require their own evidence.
