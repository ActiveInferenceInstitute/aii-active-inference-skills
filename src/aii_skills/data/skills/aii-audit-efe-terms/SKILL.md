---
name: aii-audit-efe-terms
description: "Reconstruct a policy score from its signed expected-free-energy components and test an ablation without changing predictions or the action set."
---


# Audit expected-free-energy terms

Reconstruct a policy score from its signed expected-free-energy components and test an ablation without changing predictions or the action set.

## Procedure

1. Record the pinned scorer, horizon, units, sign convention and choice rule. Distinguish a past variational term, a one-step expected cost and a policy-prior penalty. Name what each information term measures.
2. Reconstruct each total from the signed components. A cost written as outcome risk plus conditional entropy can already include the information incentive. Check for a duplicated term before interpreting an ablation. Keep missing, disabled and enabled zero terms separate.
3. Disable just the named component while holding predictions, preferences, priors and actions fixed. Return the before and after totals and every tied optimum. A ranking can stay unchanged. Report the comparison even when no winner changes.

## Stop condition

Stop if a required term is missing or an undeclared change alters predictions, candidates, objective or units. Return the unresolved components and the comparisons still supported.

## Worked case

Use the [worked case](references/worked-case.md) to detect double counting and distinguish a tie, an unchanged ranking and a reversal.

## Inputs

- Frozen candidate actions and their predictions
- Signed scoring equation and before-and-after component values

## Expected outputs

- Per-policy reconciliation with the documented score and all winners before and after a named ablation
- An explicit record of disabled, zero-valued and unavailable terms

## Sources

- <https://github.com/ActiveInferenceInstitute/Active_Chessference/blob/3c19fe9d064980dacaff1fcbcc83cdec0c03f479/docs/theory.md>
