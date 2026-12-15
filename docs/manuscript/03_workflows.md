# Worked cases across the four packs {#sec:workflows}

These cases start from a question a reader can ask of the library. The modeling, application, and research audit cases use retained, revision-bound computations. The CogSec evidence case uses synthetic excerpts to illustrate a review artifact.

## Core specification validation and belief parity

A researcher who wants to catch structural errors before running inference can start with `aii-validate-gnn`. The `gnn-strict-parser` profile points to the reviewed GNN checkout and the strict validation command. Substitute the pinned fixture path for the placeholder before running it:

```sh
{{GNN_COMMAND}}
```

The retained check reports a valid model with **{{GNN_VARIABLES}}** variables and **{{GNN_CONNECTIONS}}** connections. Its output is parser acceptance under the recorded source and fixture. To inspect a numerical result, the next question is whether the assumptions survive translation into an execution engine. The `aii-compare-inference` skill declares `aii-validate-gnn` as a prerequisite and calls for naming the states, observations, action sequence, tensor axes, and tolerances before comparing beliefs.

The transition-axis receipt implements the finite filtering reference in @sec:context. It uses a fixed action and observation tape so that an action-selection mechanism cannot explain differences between the outputs. Under its pinned fixture, the independently calculated left-state posterior sequence is {{AXIS_POSTERIORS}}. The largest absolute difference between the backend outputs is approximately ${{AXIS_ERROR}}$ against a declared tolerance of ${{AXIS_TOLERANCE}}$. Reversing the transition tensor's two action slices while keeping the observed action tape fixed makes the deviation exceed {{AXIS_SWAP_BOUND}} in both tested backends. The negative control matters because normalization alone cannot detect an action-axis permutation. This comparison establishes agreement for the stated action tape and tensor convention. A planning comparison would additionally align preferences, the horizon and feasible policies, the objective, any policy prior, and policy precision. A model fitting comparison would need to specify the observation model and evaluate recovery [@smith2022tutorial; @wilson2019rules].

## Core: separate interchange, execution admission, routing, and reporting

The small GNN procedures can also be exercised at boundaries where end-to-end success would hide the origin of an error. The following observations are projected from the named passing records. Each uses its own positive or changed-input check and a rejected input. Job scheduling, parsing, belief arithmetic, and review of a presentation artifact are distinct operations.

{{GNN_CONTROL_MATRIX}}

In the routing case the independent reference aligns each component's state labels before evaluating the weighted average. Arrival order and stable contributor identifiers belong to delivery provenance. In the visualizer case the raw delivery ticks and digests establish agreement with the retained trace fixture. The same procedure can be applied to a coordinator trace supplied by a reader, with its custody and validation recorded separately.

## Applications and legal game replay

A practitioner who asks why a simulated policy selected a move can use `aii-audit-game-decisions`. The skill asks for the state and available actions, model variant, and rules of the game. Its replay procedure records the seed and reconstructs the terminal state so that the chosen action and its consequences can be inspected. The `card-replay` receipt for seed {{CARD_SEED}} records {{CARD_DECISIONS}} legal GNN-driven decisions, with `{{CARD_FIRST_ACTION}}` as the first action. The replay matched the terminal state digest and both payoffs (${{CARD_PAYOFF_ZERO}}$ and ${{CARD_PAYOFF_ONE}}$).

Replay answers a different question from comparative evaluation. Reaching the same terminal state shows that the recorded trace reproduces under the same conditions. A policy comparison would match deals and rules across policy variants and report the sample, metric, and uncertainty. A single replay does not provide such a comparison. The skill's declared dependency on `aii-discrete-perception` gives a reader a small task for inspecting the belief changes that precede a decision.

## Research audit of a deposited statistic

A reviewer can use `aii-audit-field-transfer` to determine whether a released FieldShifter aggregate can be recovered from the deposited matrix, independently of running the upstream generation pipeline. The skill starts by checking the archive and matrix digests and asks the reviewer to define the population and the unit of analysis before computing a summary. The `field-aggregate` receipt identifies {{FIELD_PAIRS}} unique ordered pairs, including {{FIELD_DIAGONAL}} diagonal entries, and reports counts for all {{FIELD_STAGE_COUNT}} recorded stages. The retained computation gives Pearson's $r \approx {{FIELD_CORRELATION}}$ for the specified matched length correlation and agrees with the deposited value to two decimal places.

The prepared output consists of the two digests, the pair and stage counts, the correlation, and the interpretation scope. Agreement establishes that this summary can be recalculated from the named public inputs. It does not identify why the observed lengths are associated, establish transfer quality, or evaluate any generation process outside the released aggregate. Keeping the archive-integrity checks and the numerical comparison separate shows which parts of the claim can be revised if one link fails.

## CogSec evidence and claim tracing

A manuscript says that a calculation was verified independently. In a constructed example, the supplied first excerpt states that one team checked a single fixture. A later excerpt quotes that statement and says the method works on any fixture. The `aii-cogsec-claim-provenance` output records two excerpts, one directly observed quotation link, and a scope change between them. A claim of independent verification would require another execution, comparison, or original data source. No such link appears in the supplied excerpts. The companion `aii-cogsec-citation-integrity` skill can mark the broad sentence as unsupported by the excerpts and propose narrower wording about the one observed check.

This example is illustrative and is outside the retained run ledger. It demonstrates a review artifact rather than a measured evaluation of citation-auditing performance. The research-audit skill `aii-audit-nanopublications` applies a related distinction to structured data. A nanopublication can bind a small assertion to provenance and publication information [@groth2010nanopublication]. The retained catalogue check exercises that binding and recalculates a scoped citation-weighted score. It does not determine whether the assertion is true.

## Follow a changed result through the Homeward claim index

The [Homeward comparison](https://github.com/ActiveInferenceInstitute/aii-config/blob/ddd4deff759261422808647a03f7a43c109ec025/docs/conditioning.md) exhibits two sensor models with the same posterior for a fixed prior and cue. The prior places $3/4$ mass at sea and $1/4$ at the outlet. With cue likelihoods $(9/16,3/32)$, the predictive probability is $57/128$ and the posterior is $(18/19,1/19)$. Scaling both likelihoods by one third changes the predictive probability to $19/128$. Bayes' rule cancels that factor in the posterior. The cue's surprisal increases by $\log 3$ nats. This example lets a reviewer change the evidence result while retaining a location conclusion with its own derivation.

The [pinned impact-index profile](https://github.com/ActiveInferenceInstitute/aii-evidence/blob/06f6617c8aff1a2fbf625a419daf0e8dd2398edb/README.md) uses `aii-trace-research-claim` to distinguish required premises from background citations. In the pinned checkout, after the frozen environment is available, run these offline commands. The second selects a deliberately absent record and should end with exit status 2 and empty standard output.

```sh
uv run --offline --frozen aii-evidence index examples/homeward.json \
  --changed weak/evidence@1
uv run --offline --frozen aii-evidence index examples/homeward.json \
  --changed unknown/claim@1
```

| Record or control | Expected observation | Reason |
|:---|:---|:---|
| `weak/evidence@1` | Review | It is the selected change |
| `comparison/surprisal@1` and `edition/figure@1` | Review | The comparison uses the changed probability and the figure uses the comparison |
| `comparison/location@1` | Unflagged | Its derivation has separate required inputs |
| `guide/definition@1` | Unflagged | Its relation to the changed result is a citation |
| `unknown/claim@1` | Refused before producing an index | The selected record is absent from the input graph |

The author replay used Python 3.11.18 and observed three review flags among nine records, six unflagged records, and the expected refusal. The input SHA-256 is `edcff5140a49b4fad30905674460e6afa8a3e25b73b0753edc53bf5365a8a097`. The full positive-result JSON written to standard output has SHA-256 `2b63df48d8f151da256a8af06077b701ab96e9e9cf38a2d57a584b2819bae1ff`. This is an illustrative replay of a reference profile, outside the ledger totals. It verifies the indexer's response to the recorded edges. A scientific review of the source and dependencies remains a separate step.
