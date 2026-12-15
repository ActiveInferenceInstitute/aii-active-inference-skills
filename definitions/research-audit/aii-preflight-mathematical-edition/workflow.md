# Preflight a mathematical edition

Check a prepared mathematical edition for duplicate labels, missing references, and unresolved targets before rendering.

## Procedure

1. Collect labels and targets from the trusted source, retaining file and line locators. Confirm which enumerated statement types require explicit labels.
2. Flag duplicate label definitions before resolving references. Resolve a reference only when exactly one eligible definition exists.
3. Report the edition check and its file set. Run bibliography, rendering, and mathematical verification separately where required.

## Stop condition

Block numbering signoff when a required label is missing or when a label has more than one definition.

## Worked case

Use the [worked case](references/worked-case.md) to check a known input and see how the result changes under the negative control.
