# How to review a skill before using its conclusion

Choose a row by the question you need to answer. Open the linked workflow,
then its worked reference. Follow the prerequisites in the skill manifest
before running the check. An empty prerequisite list still leaves the
workflow's input and runtime requirements in force.

The comparison column names a result to inspect. The last column tests a
nearby situation in which the same result could be misleading. For a tentative
conclusion, return the verified portion and the missing observation.
Use the [route register](../docs/reference/repository-routes.md) and
[evidence register](../docs/reference/catalog-evidence.md) for exact source
and run identities. No entry in this checklist constitutes a new execution.

## Modeling, learning and maintenance

| Workflow | Comparison to return | When to narrow the conclusion |
| --- | --- | --- |
| [Audit expected-free-energy terms](core/aii-audit-efe-terms/workflow.md) | Reconcile signed components and retain every minimizing policy. | Check for duplicated information. A disabled term and a sign reversal differ. |
| [Audit finite policy coupling](core/aii-audit-policy-ensemble/workflow.md) | Compare a joint table against the full product of marginals. | Flag structural zeros before crediting a coupling parameter. |
| [Audit route evidence coverage](core/aii-audit-route-evidence/workflow.md) | Match the task, revision, runtime and fixture to each attached run. | Keep a reference-only route visible when no bound run qualifies it. |
| [Author a reusable Institute skill](core/aii-author-skill/workflow.md) | Preview a reusable task and check source terms before exporting. | Use a reference link when copying rights are unclear. |
| [Check a Bayes normalizer](core/aii-check-bayes-normalizer/workflow.md) | Compute cue evidence with the supplied prior, then normalize. | Reject invalid probabilities. A zero marginal leaves the posterior undefined. |
| [Check a finite categorical sequent](core/aii-check-categorical-sequent/workflow.md) | Check premises and conclusion under the declared arithmetic and domain. | A finite counterexample refutes that statement. A search miss supplies no proof. |
| [Check GNN belief routing](core/aii-check-gnn-belief-routing/workflow.md) | Check the reducer, label order, contributor IDs and weighted result. | A normalized vector alone does not identify the reducer or origin. |
| [Check GNN roundtrip fidelity](core/aii-check-gnn-roundtrip-fidelity/workflow.md) | Compare retained structure and losses before and after a style change. | Exclude lost fields from the claimed round trip even if parsing succeeds. |
| [Check Institute repository readiness](core/aii-check-readiness/workflow.md) | Read the tier, criterion measurement, date and waiver status together. | Report unavailable criteria separately from failures and native outcomes. |
| [Check release and consumer compatibility](core/aii-check-release-compatibility/workflow.md) | Replay the same declared consumer capability under both pins. | List skipped adapters. A successful parser check cannot qualify execution. |
| [Check a variational bound](core/aii-check-variational-bound/workflow.md) | Reconcile free energy, surprisal and KL on a fixed observation. | Distinguish zero evidence from infinite KL at positive evidence. |
| [Choose a learning path](core/aii-choose-learning-path/workflow.md) | Link a learner objective to a source unit and testable checkpoint. | When no registered path exists, label the suggested order as a recommendation. |
| [Compare inference results](core/aii-compare-inference/workflow.md) | Match axes, prior and observation tape before comparing posterior parameters. | Try a swapped action. A shared axis error can preserve backend agreement. |
| [Run a discrete perception model](core/aii-discrete-perception/workflow.md) | Recompute both prior-weighted likelihood rows after changing the observation. | A normalized likelihood row can still give the wrong posterior. |
| [Explain policy selection and exploration](core/aii-explain-policy-selection/workflow.md) | Group posterior mass by first action and compare with the best policy. | An action trace alone cannot identify the policy posterior. |
| [Explain Gaussian perception and precision](core/aii-gaussian-perception/workflow.md) | Compare exact and manual beliefs under fixed sensory precision. | Changing the precision also changes the model and can change surprisal. |
| [Inspect an active inference language-model trace](core/aii-inspect-language-trace/workflow.md) | Separate a retained result, local synthetic decode and connected event. | Without authorization, restrict evaluation to local or retained data. |
| [Plan a repository skill bundle](core/aii-plan-repository-skill-bundle/workflow.md) | Preview direct skills, added dependencies and existing managed files. | Preserve modified files and stage a separate preview if needed. |
| [Qualify GNN native execution](core/aii-qualify-gnn-native-execution/workflow.md) | Bind the model and receipt to the same input and verify one update. | When the worker is unavailable, return an admission plan only. |
| [Qualify a learning exercise](core/aii-qualify-learning-exercise/workflow.md) | Work out the answer before reviewing the key and scoring rule. | An arithmetic pass leaves actual learner performance unmeasured. |
| [Reproduce a research artifact](core/aii-reproduce-artifact/workflow.md) | Check archived bytes separately from a fresh reconstruction. | If hashes differ, report the discrepancy before judging numerical agreement. |
| [Review a GNN structural trace](core/aii-review-gnn-structural-trace/workflow.md) | Reconcile deliveries and contributors against the identified journal. | A chart without source bytes cannot verify the journal digest. |
| [Run public Active Computeference examples](core/aii-run-computeference/workflow.md) | Check one posterior against a closed form and identify the installation. | A checkout run alone leaves the released wheel untested. |
| [Run a spatial active inference example](core/aii-run-spatial-inference/workflow.md) | Check coordinate order and H3 resolution before joining the action record. | Keep the separate free-energy example bound to its own fixture. |
| [Trace a research claim to its evidence](core/aii-trace-research-claim/workflow.md) | Follow one statement through its source, producer and output. | A published sentence establishes attribution without reproducing its result. |
| [Validate a GNN model](core/aii-validate-gnn/workflow.md) | Compare parser and type diagnostics on a known fixture and the target. | Withhold backend claims until the selected runtime is actually exercised. |
| [Validate a GNN model record](core/aii-validate-gnn-model-record/workflow.md) | Match raw source bytes, extraction and flags to the consumer contract. | Keep missing input distinct from readable but incomplete input. |

## Applications

| Workflow | Comparison to return | When to narrow the conclusion |
| --- | --- | --- |
| [Audit a simulated game decision](applications/aii-audit-game-decisions/workflow.md) | Reconcile one legal choice and signed score on a fixed board or deal. | With a different seat, variant or seed, retain separate traces. |
| [Audit a fixture waypoint trace](applications/aii-audit-waypoint-trace/workflow.md) | Match the arrival to the expected cue and action IDs in order. | Report missing or repeated records even when the arrival label matches. |
| [Plan a seeded policy power replay](applications/aii-plan-policy-power-replay/workflow.md) | Verify one Boolean decision per planned policy repetition. | Withhold the rate on invalid or incomplete records. Keep a timing run separate. |
| [Replay federated belief aggregation](applications/aii-replay-federated-beliefs/workflow.md) | Align categorical support and compare consensus, solver and replay status. | When a broadcast is excluded, recompute on the recipient's own inputs. |
| [Run a seeded ecological control walkthrough](applications/aii-run-ecological-control/workflow.md) | Count the initial state and connect one cue to its simulated successor. | Mark an omitted transition field unknown. Do not claim field efficacy. |

## Research audits

| Workflow | Comparison to return | When to narrow the conclusion |
| --- | --- | --- |
| [Audit FieldShifter’s public aggregate evidence](research-audit/aii-audit-field-transfer/workflow.md) | Reconcile each directed field pair against the bound raw matrix. | A repeated pair can mask an omission even at the expected total count. |
| [Audit a figure derivation](research-audit/aii-audit-figure-derivation/workflow.md) | Check input, table and rendering digests and one plotted value with units. | Matching bytes alone cannot validate axis interpretation. |
| [Audit a nanopublication and its evidence score](research-audit/aii-audit-nanopublications/workflow.md) | Locate the source relation and separate assertion and provenance graphs. | With only the DOI, retain attribution and leave textual support open. |
| [Check a finite evolutionary model](research-audit/aii-check-finite-evolution/workflow.md) | Check the neutral transition row and selected conditional mean by type. | Preserve numerical results separately from any Lean comparison. |
| [Index evidence change impact](research-audit/aii-index-evidence-impact/workflow.md) | Follow required dependencies once per changed version and record paths. | A contextual citation is not a required edge. Review flags need a disposition. |
| [Preflight a mathematical edition](research-audit/aii-preflight-mathematical-edition/workflow.md) | Require unique statement targets and give file and line locations. | Report duplicate labels before resolution. Cross-references do not prove theorems. |
| [Verify pinned claim sources](research-audit/aii-verify-pinned-sources/workflow.md) | Hash the raw blob at the named revision without a working-tree conversion. | Report a missing object separately from a digest mismatch. |

## Citation and source checks

| Workflow | Comparison to return | When to narrow the conclusion |
| --- | --- | --- |
| [Audit citation integrity](cogsec-evidence/aii-cogsec-citation-integrity/workflow.md) | Compute pooled trial success and the equally weighted maze mean. | If denominators are missing, withhold the rate and ask for the table. |
| [Trace claim provenance](cogsec-evidence/aii-cogsec-claim-provenance/workflow.md) | Follow explicit attributions to each named run and compare fixture IDs. | Keep a matching but unattributed number unresolved. A reprint adds no new run. |
| [Assess source credibility](cogsec-evidence/aii-cogsec-source-credibility/workflow.md) | Separate reported setup, measured improvement and the chosen threshold. | Without a held-out table, leave the accuracy comparison open. |
| [Verify a release version DOI](cogsec-evidence/aii-verify-version-doi/workflow.md) | Compare the version record, creator, asset list and file digests. | A series DOI alone leaves this specific edition unverified. |

## Recheck the examples

From the checkout, run the [route tests](../tests/test_routing.py), the
[worked examples](../tests/test_worked_skill_cases.py) and the
[synthetic citation tests](../tests/test_claim_controls.py).

```sh
uv run --locked pytest -q tests/test_routing.py tests/test_worked_skill_cases.py tests/test_claim_controls.py
uv run --locked python -B scripts/replay_claim_controls.py
```

The routing benchmark checks task selection against nearby requests.
The executable examples check only their constructed inputs. The
[three claim exercises](../evidence/controls/claims.md) use one shared
synthetic input set. None of these local checks can replace independent
experiments or evidence from the target deployment.
