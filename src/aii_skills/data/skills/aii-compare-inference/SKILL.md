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
