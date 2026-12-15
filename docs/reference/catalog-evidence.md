# Skills and recorded evidence

<!-- Generated from the validated catalog by scripts/build_catalog.py. -->

26 of 113 routes have a recorded pass in their linked observations. The ledger has 38 runs associated with 31 of 43 skills.

The ledger tracks observations at a specific revision, input, command, and runtime. Use the result for that scope. A skill can reference a published method without having a recorded run.

[Browse routes](repository-routes.md) · [Full machine-readable ledger](../../evidence/runs.json) · [Replay guide](../../evidence/README.md)

## Skills by pack

### applications

- [aii-audit-game-decisions](../../src/aii_skills/data/skills/aii-audit-game-decisions/SKILL.md) · Explain why a simulated chess or card agent chose a legal action. Inspect expected free energy, replay a seeded episode, or compare policies on matched deals. Recorded runs · [card-replay](catalog-evidence.md#run-card-replay), [chess-decision](catalog-evidence.md#run-chess-decision)
- [aii-audit-waypoint-trace](../../src/aii_skills/data/skills/aii-audit-waypoint-trace/SKILL.md) · Trace a synthetic waypoint result through its fixture observations, chosen actions and stopping condition using local records. No linked run in this ledger.
- [aii-plan-policy-power-replay](../../src/aii_skills/data/skills/aii-plan-policy-power-replay/SKILL.md) · Plan a bounded active-inference power simulation and verify that the reported decision rate uses the intended independent repetitions and success rule. No linked run in this ledger.
- [aii-replay-federated-beliefs](../../src/aii_skills/data/skills/aii-replay-federated-beliefs/SKILL.md) · Compare categorical belief aggregation in Active Fedference and verify agreement across direct, local process, and loopback round adapters with an offline replay receipt. Recorded runs · [fedference](catalog-evidence.md#run-fedference)
- [aii-run-ecological-control](../../src/aii_skills/data/skills/aii-run-ecological-control/SKILL.md) · Execute Biofirm’s offline synthetic ecological control notebook and explain how observations, inferred state, and actions relate over a short trajectory. Recorded runs · [ecological-control](catalog-evidence.md#run-ecological-control)

### cogsec-evidence

- [aii-cogsec-citation-integrity](../../src/aii_skills/data/skills/aii-cogsec-citation-integrity/SKILL.md) · Audit whether a citation supports a sentence by comparing its wording, quantities, scope, and attribution with supplied public excerpts. Use for manuscript edits, quote checking, and numerical citation review. Recorded runs · [maze-weight-control](catalog-evidence.md#run-maze-weight-control)
- [aii-cogsec-claim-provenance](../../src/aii_skills/data/skills/aii-cogsec-claim-provenance/SKILL.md) · Trace a public claim through supplied dated excerpts and identify its earliest observed source, changes in wording, and independent or shared evidence. Use for repeated research findings and claims of replication. Recorded runs · [source-stream-control](catalog-evidence.md#run-source-stream-control)
- [aii-cogsec-source-credibility](../../src/aii_skills/data/skills/aii-cogsec-source-credibility/SKILL.md) · Assess a public source's reliability and the strength of its specific claim as separate judgments using supplied excerpts. Use when evaluating publication evidence, research claims, or apparently corroborating sources. Recorded runs · [setup-outcome-control](catalog-evidence.md#run-setup-outcome-control)
- [aii-verify-version-doi](../../src/aii_skills/data/skills/aii-verify-version-doi/SKILL.md) · Verify that a public version DOI resolves to one identified release whose archived file bytes match its manifest. No linked run in this ledger.

### core

- [aii-audit-efe-terms](../../src/aii_skills/data/skills/aii-audit-efe-terms/SKILL.md) · Reconstruct a policy score from its signed expected-free-energy components and test an ablation without changing predictions or the action set. No linked run in this ledger.
- [aii-audit-policy-ensemble](../../src/aii_skills/data/skills/aii-audit-policy-ensemble/SKILL.md) · Check the independence baseline for a two-stream joint policy posterior by reconstructing its marginals and dependence on the declared support. No linked run in this ledger.
- [aii-audit-route-evidence](../../src/aii_skills/data/skills/aii-audit-route-evidence/SKILL.md) · Audit an Active Inference Skills task profile and check whether its bound receipts support the advertised route qualification. Compare route IDs, exact revisions, runtimes and run outcomes without transferring evidence between adjacent profiles. Recorded runs · [route-revision-control](catalog-evidence.md#run-route-revision-control)
- [aii-author-skill](../../src/aii_skills/data/skills/aii-author-skill/SKILL.md) · Turn an existing public Institute workflow into an installable agent skill, choose reference versus adaptation terms, or validate a proposed manifest, prerequisite, source pin, and evidence claim. Recorded runs · [portable-author-control](catalog-evidence.md#run-portable-author-control)
- [aii-check-bayes-normalizer](../../src/aii_skills/data/skills/aii-check-bayes-normalizer/SKILL.md) · Calculate the prior predictive probability of a categorical observation and test whether matching posteriors conceal a change in evidence. No linked run in this ledger.
- [aii-check-categorical-sequent](../../src/aii_skills/data/skills/aii-check-categorical-sequent/SKILL.md) · Interpret a categorical GNN sequent verdict for the declared arithmetic using a boundary counterexample and the matching claim register. No linked run in this ledger.
- [aii-check-gnn-belief-routing](../../src/aii_skills/data/skills/aii-check-gnn-belief-routing/SKILL.md) · Validate a GNN router topology, independently reproduce its label-aligned weighted belief, and trace a delivery back to the contributing evidence. Recorded runs · [gnn-router-thermometer-controls](catalog-evidence.md#run-gnn-router-thermometer-controls)
- [aii-check-gnn-roundtrip-fidelity](../../src/aii_skills/data/skills/aii-check-gnn-roundtrip-fidelity/SKILL.md) · Check whether a pinned GNN connector preserves DOT graph structure and account for stage losses separately from visual or byte fidelity. Recorded runs · [gnn-dot-roundtrip-controls](catalog-evidence.md#run-gnn-dot-roundtrip-controls)
- [aii-check-readiness](../../src/aii_skills/data/skills/aii-check-readiness/SKILL.md) · Measure documentation, agent, repository metadata, and local gate readiness for a public Institute repository using the organization standard. Recorded runs · [fep-formal-institute-readiness](catalog-evidence.md#run-fep-formal-institute-readiness)
- [aii-check-release-compatibility](../../src/aii_skills/data/skills/aii-check-release-compatibility/SKILL.md) · Review a new GNN or Institute software release against an importing repo, find pin drift, and qualify compatible consumer runtimes before recommending an update. Recorded runs · [router-wheel-control](catalog-evidence.md#run-router-wheel-control)
- [aii-check-variational-bound](../../src/aii_skills/data/skills/aii-check-variational-bound/SKILL.md) · Evaluate the discrete variational free-energy identity on fixed observations and test the gap above marginal surprisal. No linked run in this ledger.
- [aii-choose-learning-path](../../src/aii_skills/data/skills/aii-choose-learning-path/SKILL.md) · Choose an Active Inference course level, find a short beginner activity that needs no install, or plan a perception-to-action study sequence for a learner, class, or reading group. Recorded runs · [learning-perception-transfer](catalog-evidence.md#run-learning-perception-transfer)
- [aii-compare-inference](../../src/aii_skills/data/skills/aii-compare-inference/SKILL.md) · Check whether a PyMDP round trip, RxInfer calculation, or another active inference implementation agrees with a reference on the same declared model and observations. Recorded runs · [gnn-transition-axis-parity](catalog-evidence.md#run-gnn-transition-axis-parity), [pymdp-gnn-belief-parity](catalog-evidence.md#run-pymdp-gnn-belief-parity), [pymdp-gnn-publish](catalog-evidence.md#run-pymdp-gnn-publish), [rxinfer-coin-flip](catalog-evidence.md#run-rxinfer-coin-flip)
- [aii-discrete-perception](../../src/aii_skills/data/skills/aii-discrete-perception/SKILL.md) · Use the Step-by-Step shaded-disc lesson to calculate a categorical Bayes update, change one observation in a model copy, and explain the trace difference. Recorded runs · [step-by-step-shaded-disc](catalog-evidence.md#run-step-by-step-shaded-disc)
- [aii-explain-policy-selection](../../src/aii_skills/data/skills/aii-explain-policy-selection/SKILL.md) · Teach or work a College 101 exercise on expected free energy, exploration versus exploitation, policy precision, or how posterior policy probabilities determine action probabilities. Recorded runs · [college101-policy-selection](catalog-evidence.md#run-college101-policy-selection), [college101-worksheet-merged](catalog-evidence.md#run-college101-worksheet-merged), [step-by-step-policy-trace](catalog-evidence.md#run-step-by-step-policy-trace)
- [aii-gaussian-perception](../../src/aii_skills/data/skills/aii-gaussian-perception/SKILL.md) · Compute and explain a Gaussian Bayesian percept, compare prior and sensory precision, or distinguish surprisal from variational free energy in the START lab. Recorded runs · [start-gaussian](catalog-evidence.md#run-start-gaussian)
- [aii-inspect-language-trace](../../src/aii_skills/data/skills/aii-inspect-language-trace/SKILL.md) · Run the offline AILM demo or connected language runtime and interpret trace events, local predictions, and out-of-vocabulary handling. Recorded runs · [ailm-public-quickstart](catalog-evidence.md#run-ailm-public-quickstart)
- [aii-plan-repository-skill-bundle](../../src/aii_skills/data/skills/aii-plan-repository-skill-bundle/SKILL.md) · Select and preview the skill bundle for an exact public Institute repository. Inspect task profiles, prerequisite closure, export layout and managed-file conflicts before staging an installation. Recorded runs · [repository-preview-control](catalog-evidence.md#run-repository-preview-control)
- [aii-qualify-gnn-native-execution](../../src/aii_skills/data/skills/aii-qualify-gnn-native-execution/SKILL.md) · Bind an original two-state GNN model record to a native worker admission plan, then verify optional local execution against an independent posterior. Recorded runs · [gnn-two-state-admission-controls](catalog-evidence.md#run-gnn-two-state-admission-controls)
- [aii-qualify-learning-exercise](../../src/aii_skills/data/skills/aii-qualify-learning-exercise/SKILL.md) · Review a synthetic active inference exercise, its stated objective, and answer key. Independently calculate the worked values, verify tolerance and scoring criteria, and report fixture validity separately from learner outcomes. Recorded runs · [sequential-learning-control](catalog-evidence.md#run-sequential-learning-control)
- [aii-reproduce-artifact](../../src/aii_skills/data/skills/aii-reproduce-artifact/SKILL.md) · Verify a public artifact against an archive or rerun a source-bound scientific build to reproduce a figure, manuscript, or numerical output. Recorded runs · [fep-formal-catalogue](catalog-evidence.md#run-fep-formal-catalogue), [power-reference-example](catalog-evidence.md#run-power-reference-example)
- [aii-review-gnn-structural-trace](../../src/aii_skills/data/skills/aii-review-gnn-structural-trace/SKILL.md) · Inspect a GNN coordinator's structural trace and cross-check offline delivery lineage and report metadata before sharing scope-limited provenance. Recorded runs · [gnn-viz-beacon-trace-controls](catalog-evidence.md#run-gnn-viz-beacon-trace-controls)
- [aii-run-computeference](../../src/aii_skills/data/skills/aii-run-computeference/SKILL.md) · Install the public Active Computeference release, validate its bundled GNN models, or run its pure analytic Bayesian examples on offline inputs. Recorded runs · [computeference-public-quickstart](catalog-evidence.md#run-computeference-public-quickstart)
- [aii-run-spatial-inference](../../src/aii_skills/data/skills/aii-run-spatial-inference/SKILL.md) · Index a public or synthetic location with H3, run a categorical GEO-INFER belief update, or inspect a spatial free-energy decomposition. Recorded runs · [geo-public-quickstart](catalog-evidence.md#run-geo-public-quickstart)
- [aii-trace-research-claim](../../src/aii_skills/data/skills/aii-trace-research-claim/SKILL.md) · Audit a quantitative claim, theorem, figure, or reported count by following it from a versioned paper to its supporting data, code, declaration, or primary source. Recorded runs · [attribution-count-control](catalog-evidence.md#run-attribution-count-control)
- [aii-validate-gnn](../../src/aii_skills/data/skills/aii-validate-gnn/SKILL.md) · Strictly validate or type-check a Generalized Notation Notation model, resolve model-kind and parser-version mismatches, or distinguish validation from backend execution. Recorded runs · [gnn-strict-validation](catalog-evidence.md#run-gnn-strict-validation)
- [aii-validate-gnn-model-record](../../src/aii_skills/data/skills/aii-validate-gnn-model-record/SKILL.md) · Check the GNN model-record JSON product at a pinned reader revision. Verify the source digest, packaged schema when advertised, readability, compliance, type checking, and extraction metadata. Recorded runs · [gnn-model-record-installed-wheel](catalog-evidence.md#run-gnn-model-record-installed-wheel)

### research-audit

- [aii-audit-field-transfer](../../src/aii_skills/data/skills/aii-audit-field-transfer/SKILL.md) · Verify the FieldShifter Zenodo deposit and recalculate ordered-pair coverage, stage completion, or draft length summaries from the public numerical evidence. Recorded runs · [field-aggregate](catalog-evidence.md#run-field-aggregate)
- [aii-audit-figure-derivation](../../src/aii_skills/data/skills/aii-audit-figure-derivation/SKILL.md) · Verify that a rendered figure, plotted table and specification are bound to the same trusted numerical inputs and generation manifest. No linked run in this ledger.
- [aii-audit-nanopublications](../../src/aii_skills/data/skills/aii-audit-nanopublications/SKILL.md) · Trace Active Inference Meta-Analysis assertions to a scholarly identifier and attribution, inspect RDF provenance graphs, and reproduce citation-weighted hypothesis scores. Recorded runs · [nanopublication](catalog-evidence.md#run-nanopublication)
- [aii-check-finite-evolution](../../src/aii_skills/data/skills/aii-check-finite-evolution/SKILL.md) · Independently check FEP Evolution’s finite-population transition probabilities and selection-mutation expectations. Trace the scope of the corresponding mathematical and Lean evidence. Recorded runs · [finite-evolution](catalog-evidence.md#run-finite-evolution)
- [aii-index-evidence-impact](../../src/aii_skills/data/skills/aii-index-evidence-impact/SKILL.md) · Identify the claims and derived artefacts that require review after a source changes, following declared necessary dependency links. No linked run in this ledger.
- [aii-preflight-mathematical-edition](../../src/aii_skills/data/skills/aii-preflight-mathematical-edition/SKILL.md) · Check a prepared mathematical edition for duplicate labels, missing references, and unresolved targets before rendering. No linked run in this ledger.
- [aii-verify-pinned-sources](../../src/aii_skills/data/skills/aii-verify-pinned-sources/SKILL.md) · Verify that public source pins resolve to the exact byte digests declared for an auditable claim, with local immutable Git objects. No linked run in this ledger.

## Recorded runs

<a id="run-ailm-public-quickstart"></a>

### ailm-public-quickstart

- **Skill and status** — [aii-inspect-language-trace](../../src/aii_skills/data/skills/aii-inspect-language-trace/SKILL.md) · Recorded pass.
- **Revision and fixture** — `4362573bdd4f6738f06b634a0e70f180d3b8062d` · SHA-256 `cd5c3246791b135d9e6b1cb61ecd9652651ddb0858d823bc038c3948f748e657`.
- **Runtime and command** — CPython 3.12.15, Linux x86\_64, ailm 1.0.0, jax 0.4.38, inferactively-pymdp 1.0.4, CPU backend · python scripts/qualify\_applications.py --ailm CHECKOUT.
- **Expected** — Read eight retained gate rows, cross-check the Stage 1 baseline against its ledger, and perform live CPU inference for all seven letter positions of 'science'.
- **Observed** — Read 8 retained gate rows with Stage 1 ledger agreement. Live Stage 2B trace for science produced top phones S K IY AH N K EH over 7 positions.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/active_inference_language_model/tree/4362573bdd4f6738f06b634a0e70f180d3b8062d) · [Replay guide](../../evidence/application/README.md)

<a id="run-attribution-count-control"></a>

### attribution-count-control

- **Skill and status** — [aii-trace-research-claim](../../src/aii_skills/data/skills/aii-trace-research-claim/SKILL.md) · Recorded pass.
- **Revision and fixture** — `457569ea302bb8e776fa773e4202cda7a6b93f58` · SHA-256 `292ebe04668832f7aed8e9db033b2bdee89d4615683d076eebb076799ebe78b2`.
- **Runtime and command** — CPython 3.14.10 and 3.15.2, macOS arm64, locked development environment · python scripts/replay\_controls.py --sources /path/to/ActiveInferenceInstitute.
- **Expected** — Count records, unique assertions and distinct papers separately in the pinned attribution data.
- **Observed** — The census recovered 2,561 records and 2,561 assertions from 1,071 papers. Counts alone do not establish independent replications.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/457569ea302bb8e776fa773e4202cda7a6b93f58) · [Replay guide](../../evidence/README.md)

<a id="run-card-replay"></a>

### card-replay

- **Skill and status** — [aii-audit-game-decisions](../../src/aii_skills/data/skills/aii-audit-game-decisions/SKILL.md) · Recorded pass.
- **Revision and fixture** — `193612180aa939c694251c421fde23404876d015` · SHA-256 `6e4ede647cd85095b7b3f2815ddfe21cf2798316d87c20e9bc0dd3c32dac6e15`.
- **Runtime and command** — CPython 3.14.10 on Linux x86\_64, gnn-cards 0.2.0 source, numpy 2.5.5, hash-pinned GNN 6.0.0 parser wheel · python -B "$SKILLS/scripts/qualify\_applications\_v02.py" cards.
- **Expected** — Run Kuhn deal zero at seed 7. The GNN agent makes legal decisions with normalized policy and state posteriors. Replay matches its terminal digest and zero-sum payoff.
- **Observed** — Recorded two legal GNN decisions, starting with pass. Terminal replay matched its state digest and reproduced payoffs -1 and +1.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/Active_Cardference/tree/193612180aa939c694251c421fde23404876d015) · [Replay guide](../../evidence/application-v02/README.md)

<a id="run-chess-decision"></a>

### chess-decision

- **Skill and status** — [aii-audit-game-decisions](../../src/aii_skills/data/skills/aii-audit-game-decisions/SKILL.md) · Recorded pass.
- **Revision and fixture** — `3c19fe9d064980dacaff1fcbcc83cdec0c03f479` · SHA-256 `fe0b06d085849a99777bfa326af0971a226e04bd08bbec941ac7210dbb1cc56e`.
- **Runtime and command** — CPython 3.14.10 on Linux x86\_64, gnn-chess 0.2.0 source, numpy 2.5.5, hash-pinned GNN 6.0.0 parser wheel · python -B "$SKILLS/scripts/qualify\_applications\_v02.py" chess.
- **Expected** — Check every policy from a public FEN against its model-specific expected-free-energy terms. The selected move is legal and the opponent belief and outcome distributions are normalized.
- **Observed** — Evaluated all 20 legal moves. The selected move was a1a8 with G=1.9715181794422119. Opponent belief sums to 1 with zero decomposition residual.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/Active_Chessference/tree/3c19fe9d064980dacaff1fcbcc83cdec0c03f479) · [Replay guide](../../evidence/application-v02/README.md)

<a id="run-college101-policy-selection"></a>

### college101-policy-selection

- **Skill and status** — [aii-explain-policy-selection](../../src/aii_skills/data/skills/aii-explain-policy-selection/SKILL.md) · Recorded pass.
- **Revision and fixture** — `86eeddc24e8ce491a628be59a5ed732ede608d2e` · SHA-256 `6c01f27bc6a9c6963e90799bcae334d1c08882eb05ecfb2ae9d4e854ca4a6c8f`.
- **Runtime and command** — CPython 3.14.10, Linux x86\_64, Python standard library only · python evidence/learning-v02/check\_exercises.py --check.
- **Expected** — Use both preference and information terms, compare three finite predictions, and normalize policy probabilities at three policy precisions.
- **Observed** — Independent toy fixture returned exploit, exploit, explore. Softmax preferred-policy probabilities increased from about 0.5498 through 0.8808 to 0.999999998 and each distribution summed to one.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/courses/tree/86eeddc24e8ce491a628be59a5ed732ede608d2e) · [Replay guide](../../evidence/learning-v02/README.md)

<a id="run-college101-worksheet-merged"></a>

### college101-worksheet-merged

- **Skill and status** — [aii-explain-policy-selection](../../src/aii_skills/data/skills/aii-explain-policy-selection/SKILL.md) · Recorded pass.
- **Revision and fixture** — `e3876ad422df4d2c3be34d10a513cae2d5ac652a` · SHA-256 `dd02bf6065ceb5ebd9cd14fa4b74c8ecc55ed3f8630229be5952f612ed709731`.
- **Runtime and command** — CPython 3.14.10, Linux x86\_64, Python standard library only · Courses: ./run.sh contract specs/education/active-inference.json specs/education/examples/reference.json. Skills: python evidence/learning-v02/check\_exercises.py --check --worksheet COURSE\_LAB\_PATH..
- **Expected** — Match the merged worksheet bytes and its three rows to the independent fixture. Pass the native Courses education schema and authored export freshness check on the exact proposed tree.
- **Observed** — All three worksheet rows matched. Exploration cost was -1.6931471805599454. The native check passed both bundles and reported the authored export current. The reviewed PR head and merged commit have the same Git tree.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/courses/tree/e3876ad422df4d2c3be34d10a513cae2d5ac652a) · [Replay guide](../../evidence/learning-v02/README.md)

<a id="run-computeference-public-quickstart"></a>

### computeference-public-quickstart

- **Skill and status** — [aii-run-computeference](../../src/aii_skills/data/skills/aii-run-computeference/SKILL.md) · Recorded pass.
- **Revision and fixture** — `9d9b017c8b035f0936f1922228960639e1ae249a` · SHA-256 `867c0a8bfd38f90d25fb10469338baa73f3a8604292d20fd9ff3a634bfe1033c`.
- **Runtime and command** — CPython 3.14.10, Linux x86\_64, active-computeference 1.0.0, numpy 2.5.5, scipy 1.18.1 · python scripts/qualify\_applications.py --computeference CHECKOUT.
- **Expected** — HMM source binding verifies, and the exact Beta(2,3) update for 1,0,1 is Beta(4,4). The resource-control policy is a proposal and its exported bundle verifies offline.
- **Observed** — HMM binding verified. Exact Beta(4,4) mean 0.5. Policy proposed action 1 and executed none. Bundle and artifact closure verified.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/active-computeference/tree/9d9b017c8b035f0936f1922228960639e1ae249a) · [Replay guide](../../evidence/application/README.md)

<a id="run-ecological-control"></a>

### ecological-control

- **Skill and status** — [aii-run-ecological-control](../../src/aii_skills/data/skills/aii-run-ecological-control/SKILL.md) · Recorded pass.
- **Revision and fixture** — `e7cf4e54e1c48da54d8c2d9fbfad44b04896a340` · SHA-256 `e5c472e46b4fcff03fbd862cab99d13e189e6e15cf06dbe0d8ce498113f54478`.
- **Runtime and command** — CPython 3.14.10 on Linux x86\_64, CPU JAX and jaxlib 0.12.1, inferactively-pymdp 1.0.5, numpy 2.5.5, scipy 1.18.1 · python -B -m pytest -q tests/test\_notebook.py && python -B "$SKILLS/scripts/qualify\_applications\_v02.py" bio.
- **Expected** — Execute the checked-in notebook test and the same packaged seed-7 simulation. Record 10 steps and 11 records, including timestep zero.
- **Observed** — Notebook test passed (1 test). Live CPU inference produced 10 steps and 11 records. Terminal biodiversity, soil moisture and water quality were 46.9638, 48.3035 and 47.0691 in the model’s configured units.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/Biofirm/tree/e7cf4e54e1c48da54d8c2d9fbfad44b04896a340) · [Replay guide](../../evidence/application-v02/README.md)

<a id="run-fedference"></a>

### fedference

- **Skill and status** — [aii-replay-federated-beliefs](../../src/aii_skills/data/skills/aii-replay-federated-beliefs/SKILL.md) · Recorded pass.
- **Revision and fixture** — `9480527e5b412264bfb84281f1cca21a0defe376` · SHA-256 `e67fbf5a8d1b48f78f1c83a271cec94412f59f33210f1d2c73a6fd41f1c1edfe`.
- **Runtime and command** — CPython 3.14.10 on Linux x86\_64, active-fedference 1.1.0, numpy 2.4.6, scipy 1.18.0 · python -B "$SKILLS/scripts/qualify\_applications\_v02.py" fed.
- **Expected** — Demonstrate zero-robustness recovery and bitwise parity of direct, spawned-process and loopback adapters. Verify nominal solver replay with no findings.
- **Observed** — All three local adapters were bit-identical to the reference. The installed replay reported valid integrity, a nominal solver, and no findings.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/Active_Fedference/tree/9480527e5b412264bfb84281f1cca21a0defe376) · [Replay guide](../../evidence/application-v02/README.md)

<a id="run-fep-formal-catalogue"></a>

### fep-formal-catalogue

- **Skill and status** — [aii-reproduce-artifact](../../src/aii_skills/data/skills/aii-reproduce-artifact/SKILL.md) · Recorded pass.
- **Revision and fixture** — `2c013aaf8797791644d837c5d8396e446cf7b529` · SHA-256 `e3efd344e7cc207e5e587a1c0ee8f96418b951b6c7956ebdde36c494c4fb0627`.
- **Runtime and command** — CPython 3.14.10, Linux x86\_64, uv 0.13.7, fep-formal 2.2.0 · bash scripts/setup\_checkout.sh --catalogue-only.
- **Expected** — Complete the upstream catalogue-only setup and check atlas and dashboard projections. The catalogue arm reports zero Lean-verified topics.
- **Observed** — Setup exited 0 with 168 catalogue topics and current atlas and dashboard projections. The run processed zero Lean topics and reported verification capability false.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/fep_formal/tree/2c013aaf8797791644d837c5d8396e446cf7b529) · [Replay guide](../../evidence/audit/README.md)

<a id="run-fep-formal-institute-readiness"></a>

### fep-formal-institute-readiness

- **Skill and status** — [aii-check-readiness](../../src/aii_skills/data/skills/aii-check-readiness/SKILL.md) · Recorded pass.
- **Revision and fixture** — `2c013aaf8797791644d837c5d8396e446cf7b529` · SHA-256 `7bd1d9ac6f09c1a0ac1c58e842df618e7b742490fb20c9561ea34a43b43182c1`.
- **Runtime and command** — CPython 3.15.2, Linux x86\_64, uv 0.13.9, AII readiness standard 1.1.0 · uv run --locked --no-dev python scripts/check\_readiness.py --repo ActiveInferenceInstitute/fep\_formal --path CHECKOUT --json.
- **Expected** — Produce a deterministic per-criterion report for the exact checkout, preserving unavailable checks and distinguishing an executed audit from a passing target gate.
- **Observed** — Two reports were byte-identical. The target gate exited 3 with 3 blocking failures, 12 total failures, 29 passes, 4 unavailable and 42 not applicable.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/fep_formal/tree/2c013aaf8797791644d837c5d8396e446cf7b529) · [Replay guide](../../evidence/audit/README.md)

<a id="run-field-aggregate"></a>

### field-aggregate

- **Skill and status** — [aii-audit-field-transfer](../../src/aii_skills/data/skills/aii-audit-field-transfer/SKILL.md) · Recorded pass.
- **Revision and fixture** — `8ec2501ba25c100b8163cd53c2376c3b4da65789` · SHA-256 `e0fae7352ee3923bc27340c1ecdcd1b6764e59ada800a0c6d624bf5fe9a66c48`.
- **Runtime and command** — CPython 3.14.10 standard library on Linux x86\_64, public versioned Zenodo archive · python -B "$SKILLS/scripts/qualify\_applications\_v02.py" field --archive FieldShifter-study.zip.
- **Expected** — Verify the public deposit hash and matrix binding, 961 unique ordered pairs including 31 diagonal pairs, four complete stages, and the rounded matched length correlation.
- **Observed** — Archive and matrix digests verified. All 961 ordered pairs and all four completed stages close. Independently recomputed Pearson r=0.24090223421677023, which rounds to the deposited 0.24.
- [Pinned public source or deposit](https://doi.org/10.5281/zenodo.24878255) · [Replay guide](../../evidence/application-v02/README.md)

<a id="run-finite-evolution"></a>

### finite-evolution

- **Skill and status** — [aii-check-finite-evolution](../../src/aii_skills/data/skills/aii-check-finite-evolution/SKILL.md) · Recorded pass.
- **Revision and fixture** — `d17fa377da6127a43fcd21a81638bbfe37209493` · SHA-256 `85303c8c4ec3e015faf991fedf8e2a0fc785b2610cfd3ccddf26e7346b69bdd5`.
- **Runtime and command** — CPython 3.15.2 on Linux x86\_64, source checkout with locked numpy 2.5.4 and scipy 1.18.1 · python -B "$SKILLS/scripts/qualify\_applications\_v02.py" evolution.
- **Expected** — Check the neutral mixed row \[0.25, 0.5, 0.25\], selected mutation mean \[0.52, 0.48\], and row sums to 1e-15 absolute tolerance.
- **Observed** — Generated the neutral row and independently checked the selected mean. Largest row-sum residual was 4.44e-16. This receipt covers the finite numerical case.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/FEP_Evolution/tree/d17fa377da6127a43fcd21a81638bbfe37209493) · [Replay guide](../../evidence/application-v02/README.md)

<a id="run-geo-public-quickstart"></a>

### geo-public-quickstart

- **Skill and status** — [aii-run-spatial-inference](../../src/aii_skills/data/skills/aii-run-spatial-inference/SKILL.md) · Recorded pass.
- **Revision and fixture** — `c105c88f22e72c63eaaf9d9a08befb03a2064151` · SHA-256 `935f5d8cc9ac826d108390994b21abca2365d5c7c082ad428be0d471aba4e011`.
- **Runtime and command** — CPython 3.12.15, Linux x86\_64, geo-infer-act 0.5.1, geo-infer-space 0.5.1, h3 4.5.0, numpy 2.5.5 · python scripts/qualify\_applications.py --geo CHECKOUT.
- **Expected** — Resolve the documented WGS84 point to H3 cell 89283082803ffff, check normalized categorical beliefs, and verify finite F = complexity - accuracy within 1e-12.
- **Observed** — H3 89283082803ffff, action survey, normalized beliefs. F 0.918079690, complexity 0.022730255, accuracy -0.895349435, residual 0.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/GEO_INFER/tree/c105c88f22e72c63eaaf9d9a08befb03a2064151) · [Replay guide](../../evidence/application/README.md)

<a id="run-gnn-dot-roundtrip-controls"></a>

### gnn-dot-roundtrip-controls

- **Skill and status** — [aii-check-gnn-roundtrip-fidelity](../../src/aii_skills/data/skills/aii-check-gnn-roundtrip-fidelity/SKILL.md) · Recorded pass.
- **Revision and fixture** — `b23441bad67923ffe88e8929321f59476eff71ab` · SHA-256 `f9cb7e58f5013ce93c8d95a7f46b9c10cd9d24b3d7ca1635b441e935853dfe68`.
- **Runtime and command** — CPython 3.14.10, Darwin arm64, pinned gnn-connector source CLI · gnn-connector roundtrip dot.graph sample.dot; gnn-connector import dot.graph styled.dot --loss connector-style-loss.json; gnn-connector roundtrip dot.graph styled.dot; gnn-connector roundtrip dot.graph malformed.dot.
- **Expected** — The two-node baseline and styled twin pass L1. The import records style loss and a malformed graph fails.
- **Observed** — Both structural comparisons report L1 with no differences. Import reported the loss of color. The malformed edge exited 1 with a parse diagnostic.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/gnn-connector/tree/b23441bad67923ffe88e8929321f59476eff71ab) · [Replay guide](../../evidence/README.md)

<a id="run-gnn-model-record-installed-wheel"></a>

### gnn-model-record-installed-wheel

- **Skill and status** — [aii-validate-gnn-model-record](../../src/aii_skills/data/skills/aii-validate-gnn-model-record/SKILL.md) · Recorded pass.
- **Revision and fixture** — `677207b09f88e02ec843f9927ffb5e037b0b1eaf` · SHA-256 `e0d5c9850aca787b8fd8345e0b6f095e625ec2e49fa189afe806e93c5b66dc26`.
- **Runtime and command** — Linux x86\_64, CPython 3.14.10, uv 0.13.9, GNN 6.0.0 candidate wheel installed from the built artifact · python "$SKILLS/evidence/model-v02/verify\_record.py" "$GNN" "$INSTALLED\_WHEEL\_PREFIX".
- **Expected** — Installed capability and schema IDs match. A compliant fixture exits 0, a readable incomplete fixture exits 1, and a missing input exits 1 with a separate error. Both readable records carry independently verified byte identities.
- **Observed** — Installed wheel exits 0, 1, and 1 for the three fixtures. The schema accepted the two readable records. The missing path reported FileNotFoundError with no source or model record. The archive installation reported a null VCS commit.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/tree/677207b09f88e02ec843f9927ffb5e037b0b1eaf) · [Replay guide](../../evidence/model-v02/README.md)

<a id="run-gnn-router-thermometer-controls"></a>

### gnn-router-thermometer-controls

- **Skill and status** — [aii-check-gnn-belief-routing](../../src/aii_skills/data/skills/aii-check-gnn-belief-routing/SKILL.md) · Recorded pass.
- **Revision and fixture** — `41ac8f1b6983fbe1f797afee4d5c1bf0d4cac2d0` · SHA-256 `0565078775a60b0766c24f7ea550424dc576118584dc69ada991642e1aba9f8b`.
- **Runtime and command** — CPython 3.14.10, Darwin arm64, pinned gnn-router source CLI · gnn-router validate examples/thermometers.json; gnn-router explain examples/thermometers.json --messages \< examples/thermometer-messages.json; gnn-router route examples/thermometers.json \< examples/thermometer-messages.json.
- **Expected** — The destination receives a 3:1 mixture aligned to cold, warm with two contributors. Reordering an input preserves the belief and duplicate labels are rejected.
- **Observed** — The mixture matched (0.75, 0.25), the two contributor IDs persisted through reorder, and exact replay matched the delivery digest. Duplicate labels exited 2.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/gnn-router/tree/41ac8f1b6983fbe1f797afee4d5c1bf0d4cac2d0) · [Replay guide](../../evidence/README.md)

<a id="run-gnn-strict-validation"></a>

### gnn-strict-validation

- **Skill and status** — [aii-validate-gnn](../../src/aii_skills/data/skills/aii-validate-gnn/SKILL.md) · Recorded pass.
- **Revision and fixture** — `ea5132424026d2d3659acff06abbc2eba990fb67` · SHA-256 `ea58f38a031aab36ebf44078ebcdcc2a2ca5594a32c9a8ed92e0f09d61f579bf`.
- **Runtime and command** — uv 0.13.9, CPython 3.14.10, Linux x86\_64, GNN 6.0.0 from checkout · uv run --frozen --no-sync gnn validate input/gnn\_files/discrete/actinf\_pomdp\_agent.md --strict.
- **Expected** — Strict parser exits zero and reports a valid maintained discrete-POMDP model.
- **Observed** — Valid model with 13 variables and 11 connections. This command validates the specification.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/tree/ea5132424026d2d3659acff06abbc2eba990fb67) · [Replay guide](../../evidence/model/README.md)

<a id="run-gnn-transition-axis-parity"></a>

### gnn-transition-axis-parity

- **Skill and status** — [aii-compare-inference](../../src/aii_skills/data/skills/aii-compare-inference/SKILL.md) · Recorded pass.
- **Revision and fixture** — `574a43ed25670d52e1e6c0a8418ab25cb2f47041` · SHA-256 `a184fed13b7a446e8193549c206ade9f485cd99034097c3e67277a03fc3cab3d`.
- **Runtime and command** — Linux x86\_64, CPython 3.14.10, PyMDP 1.0.5, CPU JAX 0.12.1, Julia 1.13.3, GNN's pinned RxInfer 6.1.0 · PYTHONPATH="$GNN/src" "$GNN/.venv/bin/python" "$SKILLS/evidence/model-v02/verify\_axis.py" "$GNN" axis-pymdp.json && julia --compiled-modules=existing --pkgimages=existing --startup-file=no --project="$GNN/src/gnn/execute/rxinfer" "$SKILLS/evidence/model-v02/verify\_axis.jl" axis-pymdp.json.
- **Expected** — After strict extraction and canonical axis permutation, both native filters match the exact three-step trajectory within 1e-6. Swapping the two action slices preserves normalization but changes the inferred trajectory by more than 0.1.
- **Observed** — Analytic left-state posteriors 0.800000, 0.368421, 0.865065. Maximum absolute backend difference 7.4e-08. Both backend trajectories detect the action swap with error above 0.2255.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/tree/574a43ed25670d52e1e6c0a8418ab25cb2f47041) · [Replay guide](../../evidence/model-v02/README.md)

<a id="run-gnn-two-state-admission-controls"></a>

### gnn-two-state-admission-controls

- **Skill and status** — [aii-qualify-gnn-native-execution](../../src/aii_skills/data/skills/aii-qualify-gnn-native-execution/SKILL.md) · Recorded pass.
- **Revision and fixture** — `3b26a3f93fe602fbca75062df69f22ed5569d2cc` · SHA-256 `4c5d690755c1986c2a292648c5b44e3d0a80730d6a939855291c303ec2121798`.
- **Runtime and command** — CPython 3.14.10, Darwin arm64, pinned gnn-execute source CLI · gnn-execute plan record.json --source model.md --catalog catalog.json --backend pymdp --observation 0; repeat for observation 1, out-of-range observation 2, and altered source bytes.
- **Expected** — Two-state plans bind the exact exported model and expected posterior. Reject a mismatched source and out-of-range observation.
- **Observed** — Both plans bound all three inputs. The planned posterior matched finite Bayes for each observation; each negative control exited 2. No worker was invoked.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/gnn-execute/tree/3b26a3f93fe602fbca75062df69f22ed5569d2cc) · [Replay guide](../../evidence/README.md)

<a id="run-gnn-viz-beacon-trace-controls"></a>

### gnn-viz-beacon-trace-controls

- **Skill and status** — [aii-review-gnn-structural-trace](../../src/aii_skills/data/skills/aii-review-gnn-structural-trace/SKILL.md) · Recorded pass.
- **Revision and fixture** — `e751f89d80c50beb675455053b910375d66f1868` · SHA-256 `be11f7f703cc220535dd508c9a2d2a8a9fba541e4beda78e601a955dbbd41c4d`.
- **Runtime and command** — CPython 3.14.10, Darwin arm64, pinned gnn-viz source CLI · gnn-viz trace examples/beacon-trace.json --out build/beacon; repeat with a different run ID and invalid schema in fresh output paths.
- **Expected** — Raw fixture and report agree on four deliveries across three ticks, including input and output digests and contributor evidence IDs.
- **Observed** — Verified four delivery rows across three ticks and all five artifact digests. Relabelling preserved counts and changed the bound input. Invalid schema exited 2. This checks the public visualizer fixture.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/gnn-viz/tree/e751f89d80c50beb675455053b910375d66f1868) · [Replay guide](../../evidence/README.md)

<a id="run-learning-perception-transfer"></a>

### learning-perception-transfer

- **Skill and status** — [aii-choose-learning-path](../../src/aii_skills/data/skills/aii-choose-learning-path/SKILL.md) · Recorded pass.
- **Revision and fixture** — `01c1af532416a4519daa5186b1f609bdba87f33e` · SHA-256 `6c01f27bc6a9c6963e90799bcae334d1c08882eb05ecfb2ae9d4e854ca4a6c8f`.
- **Runtime and command** — CPython 3.14.10, Linux x86\_64, Python standard library only · python evidence/learning-v02/check\_exercises.py --check.
- **Expected** — An alternate Gaussian observation yields means -1 and -1.1875. A held-out asymmetric sensor yields normalized posteriors (0.5, 0.5) and (1/22, 21/22).
- **Observed** — Alternate Gaussian means, uncertainties, categorical evidence, and both posterior vectors agreed with the independent fixture within 1e-12.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/Start/tree/01c1af532416a4519daa5186b1f609bdba87f33e) · [Replay guide](../../evidence/learning-v02/README.md)

<a id="run-maze-weight-control"></a>

### maze-weight-control

- **Skill and status** — [aii-cogsec-citation-integrity](../../src/aii_skills/data/skills/aii-cogsec-citation-integrity/SKILL.md) · Recorded pass.
- **Revision and fixture** — `457569ea302bb8e776fa773e4202cda7a6b93f58` · SHA-256 `b8bb79abf1fc6de637f57a0844f3c7a705c7b8af86617b3194cabdc26458335c`.
- **Runtime and command** — CPython 3.14.10 and 3.15.2, macOS arm64, locked development environment · python scripts/replay\_claim\_controls.py.
- **Expected** — Compare equally weighted mazes with pooled trials. Withhold the estimate without counts.
- **Observed** — Synthetic unequal trials gave 13/20 per maze and 3/4 per trial. Both equal-trial estimates were 9/10. Missing counts gave no estimate.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/457569ea302bb8e776fa773e4202cda7a6b93f58) · [Replay guide](../../evidence/README.md)

<a id="run-nanopublication"></a>

### nanopublication

- **Skill and status** — [aii-audit-nanopublications](../../src/aii_skills/data/skills/aii-audit-nanopublications/SKILL.md) · Recorded pass.
- **Revision and fixture** — `65088ea45924297694ff65d5e838540fdd381d27` · SHA-256 `9c80e9566f65fc64798408c3ea489ffbc77bfb099c38b211751d2ca4613d438d`.
- **Runtime and command** — CPython 3.12.15 on Linux x86\_64, act\_inf\_metaanalysis 2.0.6 source, rdflib 7.6.0 and locked offline import dependencies · python -B "$SKILLS/scripts/qualify\_applications\_v02.py" meta.
- **Expected** — Trace a retained DOI to the exact RDF primary-source link and four named graphs. Compare the citation-weighted score with independent arithmetic and distinguish balanced from empty zero scores.
- **Observed** — A retained assertion resolves to DOI 10.1109/LRA.2025.3636032 with recorded attribution and four named graphs. The weighted score was 0.22336711705247547. Balanced and empty cases had counts two and zero.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/act_inf_metaanalysis/tree/65088ea45924297694ff65d5e838540fdd381d27) · [Replay guide](../../evidence/application-v02/README.md)

<a id="run-portable-author-control"></a>

### portable-author-control

- **Skill and status** — [aii-author-skill](../../src/aii_skills/data/skills/aii-author-skill/SKILL.md) · Recorded pass.
- **Revision and fixture** — `457569ea302bb8e776fa773e4202cda7a6b93f58` · SHA-256 `8b424eed8363acc28180dc0362a5e1bae9d8500a49f06e12f9e9395a64a6a879`.
- **Runtime and command** — CPython 3.14.10 and 3.15.2, macOS arm64, locked development environment · python -m pytest -q -o addopts= tests/test\_author.py.
- **Expected** — Keep dry runs empty, export a reviewed reference and preserve existing files on conflicts.
- **Observed** — The reviewed draft preserved the reference bytes. Invalid inputs, a symbolic link and a collision were refused in temporary projects.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/457569ea302bb8e776fa773e4202cda7a6b93f58) · [Replay guide](../../evidence/README.md)

<a id="run-power-reference-example"></a>

### power-reference-example

- **Skill and status** — [aii-reproduce-artifact](../../src/aii_skills/data/skills/aii-reproduce-artifact/SKILL.md) · Recorded pass.
- **Revision and fixture** — `291d701449020475e95c704a82a17a44b6e448ea` · SHA-256 `1addce89ae353ecc09a38dac4b55eb7a4c5a2b505bc6f8c086a6b7000a1a0f33`.
- **Runtime and command** — CPython 3.12.15, Linux x86\_64, active-inference-power 1.0.0, JAX 0.11.0, inferactively-pymdp 1.0.5, CPU backend · JAX\_PLATFORMS=cpu .venv/bin/python examples/01\_reference\_power.py --profile fast --workers 1 --seed 0 --output-root NEW\_OUTPUT\_DIRECTORY.
- **Expected** — The standalone fast reference example generates operating-characteristic rows for seven policies, each with eight seeded replications.
- **Observed** — One reference action-loop scenario, seven policies, and eight seeded replications per policy. This is scoped to the standalone example and its finite simulation design.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/active_inference_power/tree/291d701449020475e95c704a82a17a44b6e448ea) · [Replay guide](../../evidence/README.md)

<a id="run-pymdp-gnn-belief-parity"></a>

### pymdp-gnn-belief-parity

- **Skill and status** — [aii-compare-inference](../../src/aii_skills/data/skills/aii-compare-inference/SKILL.md) · Recorded pass.
- **Revision and fixture** — `1c160ae37133c4002689d1334ff69696354995fd` · SHA-256 `82bab697c4c4bb8fb516d3240614d39ed32b4df5539ec984cecf4e12e571f7d8`.
- **Runtime and command** — uv 0.13.9, CPython 3.14.10, Linux x86\_64, PyMDP 1.0.5, JAX and jaxlib 0.12.1 CPU, PyYAML 6.0.4, pytest 9.2.0 · PYMDP\_GNN\_ROOT="$GNN\_PIN/src" PYTHONPATH="$GNN\_PIN/src" JAX\_PLATFORMS=cpu uv run --no-sync python -m pytest -o addopts= test/test\_gnn\_bridge.py::TestGNNExecutorRoundTrip::test\_beliefs\_match\_pymdp\_inference -q.
- **Expected** — The GNN-native PyMDP rollout and direct PyMDP replay agree for the same observation/action sequence at each of four timesteps (NumPy assert\_allclose with atol=1e-6).
- **Observed** — The pinned GNN renderer and executor round-trip belief-parity test passed.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/pymdp/tree/1c160ae37133c4002689d1334ff69696354995fd) · [Replay guide](../../evidence/model/README.md)

<a id="run-pymdp-gnn-publish"></a>

### pymdp-gnn-publish

- **Skill and status** — [aii-compare-inference](../../src/aii_skills/data/skills/aii-compare-inference/SKILL.md) · Recorded pass.
- **Revision and fixture** — `1c160ae37133c4002689d1334ff69696354995fd` · SHA-256 `effb041d230a0b3396ede5456248c5ad4884a3fcb95ca762bea7091176f02691`.
- **Runtime and command** — uv 0.13.9, CPython 3.14.10, Linux x86\_64, PyMDP 1.0.5, JAX and jaxlib 0.12.1, NumPy 2.5.5 · PYMDP\_GNN\_ROOT="$GNN\_PIN/src" uv run --no-sync python examples/gnn/publish\_gnn\_spec.py --out-dir ../pymdp-output.
- **Expected** — The pinned GNN parser accepts emitted sections, tensor shapes, numerical values, and axis declaration.
- **Observed** — Validation passed for GNN v6.0.0 pin with A (3, 3), B (3, 3, 3), and C/D/E (3,). B uses next-state, previous-state, action order.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/pymdp/tree/1c160ae37133c4002689d1334ff69696354995fd) · [Replay guide](../../evidence/model/README.md)

<a id="run-repository-preview-control"></a>

### repository-preview-control

- **Skill and status** — [aii-plan-repository-skill-bundle](../../src/aii_skills/data/skills/aii-plan-repository-skill-bundle/SKILL.md) · Recorded pass.
- **Revision and fixture** — `457569ea302bb8e776fa773e4202cda7a6b93f58` · SHA-256 `17ed2665ccb4eed60e5f3af959fe4942860e585b6ba1855105d26278e14afd30`.
- **Runtime and command** — CPython 3.14.10 and 3.15.2, macOS arm64, locked development environment · python -m pytest -q -o addopts= tests/test\_repository\_export.py::test\_repository\_export\_installs\_declared\_workflows\_and\_scopes\_evidence.
- **Expected** — Select two direct skills plus two prerequisites for Active\_Cardference. Write nothing in preview.
- **Observed** — Preview and installation agreed on all four skills in a disposable project. The unrelated skill remained intact.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/457569ea302bb8e776fa773e4202cda7a6b93f58) · [Replay guide](../../evidence/README.md)

<a id="run-route-revision-control"></a>

### route-revision-control

- **Skill and status** — [aii-audit-route-evidence](../../src/aii_skills/data/skills/aii-audit-route-evidence/SKILL.md) · Recorded pass.
- **Revision and fixture** — `457569ea302bb8e776fa773e4202cda7a6b93f58` · SHA-256 `5961247ad93bc76eda86c9d86d7999765e4f8f8decb607419afdee1a81385274`.
- **Runtime and command** — CPython 3.14.10 and 3.15.2, macOS arm64, locked development environment · python -m pytest -q -o addopts= tests/test\_routing.py::test\_route\_evidence\_stays\_with\_the\_executed\_profile.
- **Expected** — Only the executed offline language profile carries its receipt. Reject a mismatched revision.
- **Observed** — Offline had one linked run, connected had none and the modified revision failed verification. No new language model run.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/457569ea302bb8e776fa773e4202cda7a6b93f58) · [Replay guide](../../evidence/README.md)

<a id="run-router-wheel-control"></a>

### router-wheel-control

- **Skill and status** — [aii-check-release-compatibility](../../src/aii_skills/data/skills/aii-check-release-compatibility/SKILL.md) · Recorded pass.
- **Revision and fixture** — `e458a96595744d28c207769bda8125302a3f105f` · SHA-256 `8b4c9e2757a5d89ae5c09ca2255d1a5c880ba05013b0631ef5b1f76daf87dab4`.
- **Runtime and command** — Linux x86\_64, CPython 3.14.10 and 3.15.2, locally built wheels in separate environments · python examples/acceptance/demonstrate.py evidence --output OUTPUT.
- **Expected** — At both router revisions observe five deliveries, posterior (1/9, 8/9) and mixture (7/30, 23/30) with the same coordinator fixture.
- **Observed** — Four isolated installed pairs matched within 1e-12 and returned identical JSON. This checks one valid fixture across source builds with the same package version. No published release was tested.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/gnn-orchestrate/tree/e458a96595744d28c207769bda8125302a3f105f) · [Replay guide](../../evidence/README.md)

<a id="run-rxinfer-coin-flip"></a>

### rxinfer-coin-flip

- **Skill and status** — [aii-compare-inference](../../src/aii_skills/data/skills/aii-compare-inference/SKILL.md) · Recorded pass.
- **Revision and fixture** — `a51bae85139ba1e2a60b56de5b4e2f48da03c422` · SHA-256 `5230036d9351a5a96097a451a2d872982c8f3e3393bef38dc8d8fd1007fb4fc0`.
- **Runtime and command** — Julia 1.13.3, RxInfer 6.1.1, ReactiveMP 7.0.1, Linux x86\_64 · julia --project=. --startup-file=no examples/coin\_flip.jl.
- **Expected** — Message-passing posterior agrees with the Beta-Bernoulli conjugate mean and SD to 1e-12, and its 95% credible interval contains the fixed true bias 0.75.
- **Observed** — 500 observations, 371 successes. Inferred and analytic mean 0.7400793650793651; SD 0.01951703487781785; 95% credible interval \[0.70094837, 0.77740577\].
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/ActInf_RxInfer/tree/a51bae85139ba1e2a60b56de5b4e2f48da03c422) · [Replay guide](../../evidence/model/README.md)

<a id="run-sequential-learning-control"></a>

### sequential-learning-control

- **Skill and status** — [aii-qualify-learning-exercise](../../src/aii_skills/data/skills/aii-qualify-learning-exercise/SKILL.md) · Recorded pass.
- **Revision and fixture** — `457569ea302bb8e776fa773e4202cda7a6b93f58` · SHA-256 `292ebe04668832f7aed8e9db033b2bdee89d4615683d076eebb076799ebe78b2`.
- **Runtime and command** — CPython 3.14.10 and 3.15.2, macOS arm64, locked development environment · python scripts/replay\_controls.py --sources /path/to/ActiveInferenceInstitute.
- **Expected** — Check the conditional probability of a second observation against the joint probability of both.
- **Observed** — In the learning fixture the first evidence was 7/20, the next conditional was 15/28 and the joint was 3/16. The final left belief was 1/5.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/457569ea302bb8e776fa773e4202cda7a6b93f58) · [Replay guide](../../evidence/README.md)

<a id="run-setup-outcome-control"></a>

### setup-outcome-control

- **Skill and status** — [aii-cogsec-source-credibility](../../src/aii_skills/data/skills/aii-cogsec-source-credibility/SKILL.md) · Recorded pass.
- **Revision and fixture** — `457569ea302bb8e776fa773e4202cda7a6b93f58` · SHA-256 `b8bb79abf1fc6de637f57a0844f3c7a705c7b8af86617b3194cabdc26458335c`.
- **Runtime and command** — CPython 3.14.10 and 3.15.2, macOS arm64, locked development environment · python scripts/replay\_claim\_controls.py.
- **Expected** — Separate documentation of setup from a quantitative comparison and an explicit decision threshold.
- **Observed** — Only the synthetic table supported a difference of 1/50 across two environments. Both cases lacked a threshold decision.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/457569ea302bb8e776fa773e4202cda7a6b93f58) · [Replay guide](../../evidence/README.md)

<a id="run-source-stream-control"></a>

### source-stream-control

- **Skill and status** — [aii-cogsec-claim-provenance](../../src/aii_skills/data/skills/aii-cogsec-claim-provenance/SKILL.md) · Recorded pass.
- **Revision and fixture** — `457569ea302bb8e776fa773e4202cda7a6b93f58` · SHA-256 `b8bb79abf1fc6de637f57a0844f3c7a705c7b8af86617b3194cabdc26458335c`.
- **Runtime and command** — CPython 3.14.10 and 3.15.2, macOS arm64, locked development environment · python scripts/replay\_claim\_controls.py.
- **Expected** — Group repeated reports of one synthetic run, retain a contrasting run and isolate unattributed text.
- **Observed** — Three references resolved to R17. R18 used a different scope. The unattributed copy contributed no independent observation.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/457569ea302bb8e776fa773e4202cda7a6b93f58) · [Replay guide](../../evidence/README.md)

<a id="run-start-gaussian"></a>

### start-gaussian

- **Skill and status** — [aii-gaussian-perception](../../src/aii_skills/data/skills/aii-gaussian-perception/SKILL.md) · Recorded pass.
- **Revision and fixture** — `01c1af532416a4519daa5186b1f609bdba87f33e` · SHA-256 `493d171a9fbab682eaecb465cc76dda2b220b670be84e7a1a7536f0e919b51e1`.
- **Runtime and command** — Node 24.22.3, Playwright 1.62.1, Chromium 156.0.8078.79, HTTP requests blocked · CHROMIUM\_PATH=/usr/bin/chromium node evidence/model/verify-start.cjs "$START/examples/vfe/vfe-compiled.html".
- **Expected** — Baseline mean 4/3 and SD 1/sqrt(3); at precision 4 mean 8/5 and SD 1/sqrt(5). Manual mean 1 preserves baseline surprise and adds 1/6 to free energy, within 0.0001 of displayed values.
- **Observed** — Mean 1.3333 to 1.6000; SD 0.5774 to 0.4472. Manual mean 1.0000 gives free energy 2.6217 and unchanged surprise 2.4550. The numeric UI ran with a missing Tailwind CDN styling warning.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/Start/tree/01c1af532416a4519daa5186b1f609bdba87f33e) · [Replay guide](../../evidence/model/README.md)

<a id="run-step-by-step-policy-trace"></a>

### step-by-step-policy-trace

- **Skill and status** — [aii-explain-policy-selection](../../src/aii_skills/data/skills/aii-explain-policy-selection/SKILL.md) · Recorded pass.
- **Revision and fixture** — `30c25a2a730e639c97858b286b447e9e711d46cd` · SHA-256 `afe40a3e95119897120b5b95d201f2ff7824abd1b52fe55d55d4d8b42af155c8`.
- **Runtime and command** — CPython 3.14.10, Linux x86\_64, Step by Step GNN 1.0.0, GNN 6.0.0, NumPy 2.5.5, SciPy 1.18.1 · uv run --locked --no-sync step-by-step lesson explore-exploit --output OUTPUT\_DIR; python evidence/learning-v02/check\_native\_policy.py OUTPUT\_DIR.
- **Expected** — Verify the native artifact manifest, two conditioned action sequences, normalized action and policy distributions, and 16 normalized policy precision updates.
- **Observed** — The controlled traces contained hint then left and right then start. Four decision rows passed normalized-policy and normalized-action checks, and the precision exercise returned 16 valid updates.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/tree/30c25a2a730e639c97858b286b447e9e711d46cd) · [Replay guide](../../evidence/learning-v02/README.md)

<a id="run-step-by-step-shaded-disc"></a>

### step-by-step-shaded-disc

- **Skill and status** — [aii-discrete-perception](../../src/aii_skills/data/skills/aii-discrete-perception/SKILL.md) · Recorded pass.
- **Revision and fixture** — `30c25a2a730e639c97858b286b447e9e711d46cd` · SHA-256 `1571c1fdb26254c944e2cc4c556edc335ff3821083bb61cffe7cbdbf1d7a7d6b`.
- **Runtime and command** — uv 0.13.9, CPython 3.14.10, Linux x86\_64, step-by-step-gnn 1.0.0, GNN v6.0.0 at 574a43ed25670d52e1e6c0a8418ab25cb2f47041 · uv run --frozen --no-sync step-by-step lesson foundations --output ../disc-baseline && uv run --frozen --no-sync gnn validate --strict ../disc-edited.md && uv run --frozen --no-sync step-by-step run --scenario perception --model ../disc-edited.md --output ../disc-alternate && uv run --frozen --no-sync step-by-step compare ../disc-baseline ../disc-alternate.
- **Expected** — Changing observation 0 to 1 moves the concave posterior from (0.45 × 0.9) / 0.46 to (0.45 × 0.1) / 0.54 within 1e-12. Posterior rows sum to one.
- **Observed** — Concave posterior 0.8804347826086957 to 0.08333333333333334; evidence 0.46 to 0.54. Both posteriors normalize. GNN strict validation accepted the edited model.
- [Pinned public source or deposit](https://github.com/ActiveInferenceInstitute/Step_By_Step_Active_Inference/tree/30c25a2a730e639c97858b286b447e9e711d46cd) · [Replay guide](../../evidence/model/README.md)
