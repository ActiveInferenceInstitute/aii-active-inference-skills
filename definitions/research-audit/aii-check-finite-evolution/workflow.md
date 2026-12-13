# Check a finite evolutionary model

Locate the pinned FEP Evolution release cut, its finite-population implementation, and the repository runtime selection. Run the numerical tests in the locked environment.

## Procedure

1. Record source and destination axes and the type order before reading the finite transition kernel.
2. Independently compute one neutral destination row and the conditional mean after selection and mutation.
3. Check stochasticity and the fixture-specific absorbing states. Report numerical and formal outcomes according to their own environments and declarations.

Report the test scope, source revision, fixture and runtime. A separate theorem compilation report requires the exact formal source, Lean, Mathlib and named declarations from the formal guide. If that environment is unavailable, retain the numerical outcome and state the formal status accordingly.

## First check

Start with one neutral transition row and compare its entries and total to the checked finite-population fixture. Record the fixture’s axes and observed agreement. If the Lean environment is unavailable, report the numerical result and leave theorem compilation unverified.

## Choose a reference

- [Check neutral and selection–mutation fixtures](references/finite-population.md). Open for pinned local test commands, concrete expected values, and the mapping to Lean.
