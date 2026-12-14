# Check a finite categorical sequent

Interpret a categorical GNN sequent verdict for the declared arithmetic using a boundary counterexample and the matching claim register.

## Procedure

1. Write the premises, conclusion, quantifier and arithmetic signature. Bind every symbol to its declared carrier.
2. For a failing verdict, substitute the reported assignment and check that all premises hold while the conclusion fails. For finite exhaustive checking, record the domain.
3. Use the claim register to locate the checked proposition. Match assumptions and scope before describing a named proof.

## Stop condition

Withhold a general theorem claim when the evidence covers only one arithmetic, one finite model, or a differently typed statement.

## Worked case

Use the [worked case](references/worked-case.md) to check a known input and see how the result changes under the negative control.
