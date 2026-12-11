---
name: aii-check-finite-evolution
description: "Independently check FEP Evolution’s finite-population transition probabilities and selection-mutation expectations. Trace the scope of the corresponding mathematical and Lean evidence."
---


# Check a finite evolutionary model

Locate the pinned FEP Evolution release cut, its finite-population implementation, and the repository runtime selection. Run the numerical tests in the locked environment.

```sh
uv sync --locked
uv run --locked python -m pytest -q tests/test_synthesis_finite_population.py
```

1. Name the count-state enumeration and its type ordering. For a neutral, two-ancestral-individual population with equal type frequency, compute the destination probabilities independently from two Bernoulli draws. Compare the mixed row with `[0.25, 0.5, 0.25]` and check that both single-type states are absorbing.
2. For the three-individual selection-and-mutation fixture, start with frequencies `[1/3, 2/3]` and growth factors `[3, 1]`. Normalize the selected frequencies to `[0.6, 0.4]` and apply the declared column-stochastic mutation kernel to obtain `[0.52, 0.48]`. Match the enumerated conditional mean and check transition rows sum to one.
3. When mapping arrays to Lean kernels, write down which dimension is the source and which is the destination. Preserve the distinction between observed, latent and evaluated quantities and the conditions on the admitted finite law.

Report the test scope, source revision, fixture and runtime. A separate theorem compilation report requires the exact formal source, Lean, Mathlib and named declarations from the formal guide. If that environment is unavailable, retain the numerical outcome and state the formal status accordingly.

## Inputs

- Pinned FEP Evolution source checkout and lockfile
- Population size, growth rates, type order, and mutation convention
- Pinned Lean and Mathlib only for a separate formal run

## Expected outputs

- Exact or tolerance-bounded probability and moment checks
- Separate numerical and formal evidence with declared assumptions

## Skill prerequisites

- aii-compare-inference

## Sources

- <https://github.com/ActiveInferenceInstitute/FEP_Evolution/blob/d17fa377da6127a43fcd21a81638bbfe37209493/tests/test_synthesis_finite_population.py>
- <https://github.com/ActiveInferenceInstitute/FEP_Evolution/blob/d17fa377da6127a43fcd21a81638bbfe37209493/docs/reproduction/formal-synthesis-crosswalk.md>
- <https://github.com/ActiveInferenceInstitute/FEP_Evolution/blob/d17fa377da6127a43fcd21a81638bbfe37209493/docs/reproduction/current-reproduction.md>
