# Four checks that distinguish plausible answers

The [answer key](expected.json) and [observed values](observed.json) use the same field names. Compare the prediction before reading the result. The [checker](../../scripts/replay_controls.py) reads three pinned Git blobs, verifies their SHA-256 digests and compares every observed field with the key. It uses the Python standard library and local Git. It never executes the upstream blobs.

## Reproduce from a checkout

Place existing clones of Generalized_Notation_Notation, Active_Chessference and act_inf_metaanalysis under a common directory. Each must contain the listed public commit and blob. An incomplete or shallow clone may lack that history. Use Git with support for `--no-lazy-fetch`. From the skills repository run

```sh
uv run --locked python -B scripts/replay_controls.py --sources /path/to/ActiveInferenceInstitute
uv run --locked pytest -q tests/test_controlled_replay.py
```

The first command needs the local objects. The second runs without other repositories. A missing object, digest mismatch or changed answer stops the comparison. No network, study participants, private text or credentials are needed for either check once dependencies and data are available.

| Question and exercise | Evidence and interpretation |
| --- | --- |
| [Does a second report use the first update?](../../definitions/core/aii-qualify-learning-exercise/references/synthetic-check.md) | Synthetic two-report exercise. The conditional prediction is 15/28 and the joint probability is 3/16. No human assessment was conducted. |
| [Does turning off an information term change a choice?](../../definitions/applications/aii-audit-game-decisions/references/chessference.md) | Recheck the [recorded move](../application-v02/chess-decision.json) separately from the four synthetic scores. Compare against the [pinned scoring definition](https://github.com/ActiveInferenceInstitute/Active_Chessference/blob/3c19fe9d064980dacaff1fcbcc83cdec0c03f479/src/gnn_chess/aif/efe.py). Only the final comparison favors A. No new match was played. |
| [Can the same posterior hide a different cue probability?](../../definitions/core/aii-compare-inference/references/transition-axes.md) | One update in the [GNN Homeward model](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/e84e9d83830a208d5ce20198702f80db3361c5c1/tests/export/cascadia/smith_river_homing.geo-infer.json) and one constructed change of prior. Both cue probabilities and posterior coordinates use rational arithmetic. |
| [How many papers do these assertions identify?](../../definitions/research-audit/aii-audit-nanopublications/references/rdf-and-scoring.md) | The [public Meta-Analysis ledger](https://github.com/ActiveInferenceInstitute/act_inf_metaanalysis/blob/65088ea45924297694ff65d5e838540fdd381d27/output/data/nanopublications.jsonl) has 2,561 assertion IDs and 1,071 paper IDs. Agreement of identifiers tests internal consistency. It cannot verify the truth of a claim. |

The game profile and score are historical observations from the [game run record](../application-v02-runs.json). The synthetic check exercises the equation separately. In the retained profile the parameter term is enabled with a value of zero and the state term is disabled. The scorer digest binds the cited convention. Reproducing the game requires the upstream workflow.

## Sources and scope

The Institute’s [GNN export](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/tree/e84e9d83830a208d5ce20198702f80db3361c5c1) and the [Meta-Analysis project](https://github.com/ActiveInferenceInstitute/act_inf_metaanalysis/tree/65088ea45924297694ff65d5e838540fdd381d27) supply the numerical model and provenance records. See the [GNN license](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/e84e9d83830a208d5ce20198702f80db3361c5c1/LICENSE) and [Meta-Analysis attribution terms](https://github.com/ActiveInferenceInstitute/act_inf_metaanalysis/blob/65088ea45924297694ff65d5e838540fdd381d27/LICENSE). Only derived comparisons, counts and identifiers are retained here. Rights in the underlying papers remain separate.

[The December 27 replay](run-2026-12-27.json) binds this checkout’s lock to the three pinned Git objects and the local comparisons. Replaying the same inputs checks reproducibility, not independent replication. The [December 22 replay](run-2026-12-22.json), [v0.4.0 execution record](run-v0.4.0.json) and [earlier record](run.json) describe their original revisions.

## When does a second report add evidence?

Try the [three synthetic claim exercises](claims.md) with only this checkout.
Change the trial counts, attribution or evaluation table. Check which
conclusions change, then compare the results with the separate answer key.
