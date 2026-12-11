---
name: aii-compare-inference
description: "Check whether a PyMDP round trip, RxInfer calculation, or another active inference implementation agrees with a reference on the same declared model and observations."
---


# Compare inference results

Compare a specific numerical quantity such as a posterior vector for an identical observation and prior. Establish the category order, array axes, normalization convention, horizon, selected action sequence, seed or draw tape, and supplied evidence. Use `aii-validate-gnn` if the model is represented in GNN.

## Choose a native comparison

### PyMDP to GNN and back

Use the Institute fork's GNN interoperability guide. Its example exports one hidden-state factor and one observation modality. Check that the model's `B` tensor explicitly uses the order `next_state_previous_state_action`. Keep program and specification representations of the same time horizon.

```sh
uv sync --group test --extra gnn
PYMDP_GNN_CHECKOUT=/path/to/Generalized_Notation_Notation ./gate.sh gnn
```

Run these steps from the pinned PyMDP checkout after preparing an admitted GNN checkout that contains the bridge's locked parser revision. The gate covers pin and pointer checks, then the native round-trip test. Read the comparison receipt, including whether render and execute ran. The upstream test compares recorded beliefs for the same action/observation sequence within `1e-6`. A model outside the supported factor or modality scope belongs in a separately documented factored route. [PyMDP interoperability and test scope](https://github.com/ActiveInferenceInstitute/pymdp/blob/1c160ae37133c4002689d1334ff69696354995fd/docs-mkdocs/guides/gnn-interoperability.md)

### RxInfer and a closed-form reference

Use ActInf_RxInfer's bundled coin-flip example in a separate Julia project environment. Record the Julia version and actual resolved package versions because the example has compatibility bounds without a committed `Manifest.toml`.

```sh
julia --project=. -e 'using Pkg; Pkg.instantiate(); Pkg.status()'
julia --project=. examples/coin_flip.jl
```

Read the GNN prior, seeded observation count, and observed successes. The Beta posterior parameters are `α + successes` and `β + failures`. Independently compute the posterior mean from those parameters. Compare the RxInfer result with that reference, using the tolerance of the pinned test suite or declaring your own before execution. The documented run at that revision uses 371 successes in 500 trials and reports mean `0.7400793650793651`. [ActInf_RxInfer example and runtime scope](https://github.com/ActiveInferenceInstitute/ActInf_RxInfer/blob/a51bae85139ba1e2a60b56de5b4e2f48da03c422/README.md)

### PyMDP and RxInfer on a shared observation and action tape

Use the v6.0.0 GNN two-state bistable fixture to guard a transition-axis change. First run `gnn validate input/gnn_files/discrete/two_state_bistable.md --strict` in the pinned environment. Use `extract_pomdp_from_file(..., strict_validation=True, strict_probabilities=True, on_error="raise")` to recover the authored matrices. Check the explicit `action_next_state_previous_state` declaration and preserve the original values. `canonicalize_pomdp()` returns a separate tensor ordered `next_state_previous_state_action`. Verify that the new tensor is the declared permutation and that each column sums to one over the next-state axis.

Use observations `[0, 1, 0]` and actions `[0, 1]` with the checked-in prior. After each action, propagate the previous posterior with that action's transition matrix before scoring the next observation. The exact left-state posteriors are `4/5`, `7/19`, and `468/541`. Compare PyMDP's native filtering with the terminal state marginal of each observation prefix in GNN's committed Julia `GnnRxInferModels.pomdp_model` environment. Convert state, observation, and action indices at the Python-to-Julia boundary. Declare the absolute tolerance `1e-6` before comparing. Report full-sequence smoothing as a separate quantity.

Swap the two action slices while keeping the original labels and evidence tape. Verify the swapped tensor still has the original shape and stochastic columns, then require the analytic comparison to detect the changed result. Two backends can still agree after they receive the same incorrectly oriented tensor. See the replay commands and receipts under `evidence/model-v02/`. [Pinned bistable fixture](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/574a43ed25670d52e1e6c0a8418ab25cb2f47041/input/gnn_files/discrete/two_state_bistable.md) · [Native RxInfer model tests](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/574a43ed25670d52e1e6c0a8418ab25cb2f47041/src/gnn/execute/rxinfer/test_models.jl)

## Report agreement and scope

Record which model and outputs each path actually used, the absolute or relative difference, maximum difference for vector quantities, the preselected threshold, and any skips. Report the PyMDP and RxInfer exercises as distinct comparisons unless you run both on a single shared model with comparable outputs. The same numerical result on a controlled fixture supports agreement for the checked quantities and inputs. The [downstream adoption guide](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/574a43ed25670d52e1e6c0a8418ab25cb2f47041/docs/gnn/integration/downstream_adoption.md) describes different proof obligations for a runtime import, a compiled artifact, and a structural declaration.

## Inputs

- Model and observations shared by the compared runs
- Native runtime and parser version for each route
- Reference quantity and tolerance

## Expected outputs

- Comparison table with input identity and tolerances
- Scoped result for numerical agreement or explanation of mismatch

## Skill prerequisites

- aii-validate-gnn

## Sources

- <https://github.com/ActiveInferenceInstitute/pymdp/blob/1c160ae37133c4002689d1334ff69696354995fd/docs-mkdocs/guides/gnn-interoperability.md>
- <https://github.com/ActiveInferenceInstitute/ActInf_RxInfer/blob/a51bae85139ba1e2a60b56de5b4e2f48da03c422/README.md>
- <https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/574a43ed25670d52e1e6c0a8418ab25cb2f47041/docs/gnn/integration/downstream_adoption.md>
- <https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/574a43ed25670d52e1e6c0a8418ab25cb2f47041/input/gnn_files/discrete/two_state_bistable.md>
