---
name: aii-run-computeference
description: "Install the public Active Computeference release, validate its bundled GNN models, or run its pure analytic Bayesian examples on offline inputs."
---


# Run public Active Computeference examples

Use the new public Active Computeference reference for local model validation and analytic Bayesian computation. The software release described by these instructions is `1.0.0`, and the separately citable manuscript edition is `1.0.2`. Select the software DOI for executable artifact identity and the manuscript DOI for the scientific text. [Public software](https://doi.org/10.5281/zenodo.25071355) · [Manuscript and model atlas](https://doi.org/10.5281/zenodo.25091625)

## Install the released software

Obtain the wheel and published `SHA256SUMS` from the software deposit. Compare the downloaded bytes against the wheel's specific checksum before installing in an isolated Python 3.13 or newer environment. Record the distribution checksum, version, and interpreter.

```sh
python -m pip install ./active_computeference-1.0.0-py3-none-any.whl
computeference --version
computeference --help
computeference validate models/examples/hmm.gnn.md
```

Follow the released README's working-directory guidance. Use a matching public fixture from the software archive if the CLI reports that the example path cannot be found. Record the validation result and the actual model source. The GNN source declares the parameters and topology. Its adjacent stack sidecar binds the source digest and supplies contracts. [Public README](https://github.com/ActiveInferenceInstitute/active-computeference/blob/9d9b017c8b035f0936f1922228960639e1ae249a/README.md) · [First model tutorial](https://github.com/ActiveInferenceInstitute/active-computeference/blob/9d9b017c8b035f0936f1922228960639e1ae249a/docs/tutorials/first-model.md)

## Compute an analytic posterior

In the same environment, run the documented pure Python API with a synthetic series.

```python
from active_computeference.inference import infer

result = infer("beta_bernoulli", {"alpha": 2, "beta": 3}, [1, 0, 1])
print(result["posterior"]["mean"])
```

Explain the expected result independently. Two successes and one failure update the prior `Beta(2, 3)` to `Beta(4, 4)`, with mean `0.5`. Retain the input, actual posterior value, release identity and any validation diagnostics.

The catalogue evidence record `computeference-public-quickstart` records the source-checkout model binding and analytic results separately from the released-wheel installation procedure.

## Scope the evidence

The packaged parser, pure posterior, and reference software report only the checked artifact and synthetic inputs. Hardware calibration, native lab receipts, and claims about an observed system require separately governed evidence. If the request needs that unavailable evidence, report which part was outside the public release's verification scope and link the public manuscript. [Compatibility](https://github.com/ActiveInferenceInstitute/active-computeference/blob/9d9b017c8b035f0936f1922228960639e1ae249a/docs/compatibility.md)

## Inputs

- Python 3.13 or later
- Checksum-verified public software distribution
- Bundled model or synthetic analytic input

## Expected outputs

- Model validation status and software identity
- Computed analytic posterior and scope

## Sources

- <https://github.com/ActiveInferenceInstitute/active-computeference/blob/9d9b017c8b035f0936f1922228960639e1ae249a/README.md>
- <https://github.com/ActiveInferenceInstitute/active-computeference/blob/9d9b017c8b035f0936f1922228960639e1ae249a/docs/tutorials/first-model.md>
- <https://github.com/ActiveInferenceInstitute/active-computeference/blob/9d9b017c8b035f0936f1922228960639e1ae249a/docs/compatibility.md>
- <https://doi.org/10.5281/zenodo.25071355>
- <https://doi.org/10.5281/zenodo.25091625>
