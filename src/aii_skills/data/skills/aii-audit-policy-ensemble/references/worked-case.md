# How can forbidden pairs create dependence?

Two normalized tables can have identical one-stream marginals. Compare
each cell with the full product of marginals. Use exact rational inputs.
The first index identifies the row policy and the second the column policy.

```pycon
>>> from fractions import Fraction as Q
>>> def residual(table):
...     if not table or not table[0] or any(len(row) != len(table[0]) for row in table):
...         raise ValueError("expected a nonempty rectangular table")
...     if any(type(v) not in (int, Q) or not 0 <= v <= 1 for row in table for v in row):
...         raise ValueError("invalid mass")
...     rows = [sum(row) for row in table]
...     if sum(rows) != 1:
...         raise ValueError("expected unit mass")
...     cols = [sum(col) for col in zip(*table, strict=True)]
...     error = max(abs(table[i][j] - p * q) for i, p in enumerate(rows) for j, q in enumerate(cols))
...     return rows, cols, error
>>> independent = ((Q(1, 4), Q(1, 4)),) * 2
>>> associated = ((Q(9, 20), Q(1, 20)), (Q(1, 20), Q(9, 20)))
>>> a, b = residual(independent), residual(associated)
>>> a[:2] == b[:2], a[2], b[2]
(True, Fraction(0, 1), Fraction(1, 5))
>>> constrained = ((Q(1, 2), 0), (0, Q(1, 2)))
>>> rows, cols, error = residual(constrained)
>>> rows[0] * cols[1], error
(Fraction(1, 4), Fraction(1, 4))
>>> residual(((1, 0, 0), (0, 0, 0)))[2]
0
>>> def rejected(table):
...     try:
...         residual(table)
...     except ValueError:
...         return True
...     return False
>>> all(rejected(table) for table in [(), ((),), ((1,), (0, 0)), ((-1, 1), (1, 0)), ((1, 1),)])
True

```

Suppose only matching pairs are legal in the constrained table. Masking
out both forbidden cells in the product and rescaling the other two to
one half each reproduces the table exactly. Reporting zero residual
after this step would hide the dependence. A forbidden pair with a
zero-mass row or column has zero product mass and need not prevent
independence, as the last rectangular example shows.

This is an original, synthetic exercise. The [pinned public entry point](https://github.com/ActiveInferenceInstitute/policy_entanglement/blob/8a1147edb9c6481dc4e02cbc54bb0a46ada9b1ee/docs/CONCEPTS.md) supplies project context for the method. Execute a native path separately if a claim depends on that path.
