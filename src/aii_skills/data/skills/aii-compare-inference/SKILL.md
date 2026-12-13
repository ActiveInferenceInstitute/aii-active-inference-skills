---
name: aii-compare-inference
description: "Check whether a PyMDP round trip, RxInfer calculation, or another active inference implementation agrees with a reference on the same declared model and observations."
---


# Compare inference results

Compare a specific numerical quantity such as a posterior vector for an identical observation and prior. Establish the category order, array axes, normalization convention, horizon, selected action sequence, seed or draw tape, and supplied evidence. Use `aii-validate-gnn` if the model is represented in GNN.

## Procedure

1. Select the quantity to compare and document axis ordering and indexing at every runtime boundary.
2. For a transition-axis change, check the authored declaration and use an analytic result plus an intentionally swapped action control. Backend agreement alone cannot catch a shared orientation error.
3. Run only the native profile that matches the requested comparison. Record both outputs and the declared tolerance.

## Report agreement and scope

Record which model and outputs each path actually used, the absolute or relative difference, maximum difference for vector quantities, the preselected threshold, and any skips. Report the PyMDP and RxInfer exercises as distinct comparisons unless you run both on a single shared model with comparable outputs. The same numerical result on a controlled fixture supports agreement for the checked quantities and inputs. The [downstream adoption guide](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/574a43ed25670d52e1e6c0a8418ab25cb2f47041/docs/gnn/integration/downstream_adoption.md) describes different proof obligations for a runtime import, a compiled artifact, and a structural declaration.

## First check

For a first single-runtime check, compare the RxInfer coin-flip posterior to the fixture’s analytic Beta parameters. Report the observed parameters and comparison tolerance. If the inputs, priors, or axis order cannot be matched, stop the cross-runtime claim and identify which single-runtime comparison remains supported.

## Choose a reference

- [PyMDP to GNN and back](references/pymdp-round-trip.md). Check native rendering and execution for the single-factor, single-modality interop fixture.
- [RxInfer and a closed-form reference](references/rxinfer-coin-flip.md). Compare the bundled coin-flip posterior with independently computed Beta parameters.
- [PyMDP and RxInfer on a shared observation and action tape](references/transition-axes.md). Check canonical tensor orientation and an action-swap control against an analytic posterior.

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
