# Which repetitions belong in the denominator?

Use one policy at a time. The plan here uses positive integer repeat IDs
and literal Boolean decisions. Validate the planned sequence before
turning it into a set. Repetition identifiers say nothing about statistical
independence by themselves.

```pycon
>>> from fractions import Fraction as Q
>>> from collections import Counter
>>> def decision_rate(rows, repeats):
...     if not repeats or any(type(i) is not int or i < 1 for i in repeats):
...         raise ValueError("invalid planned roster")
...     planned = set(repeats)
...     if len(planned) != len(repeats):
...         raise ValueError("duplicate planned repeat")
...     counts = Counter()
...     successes = 0
...     for i, outcome in rows:
...         if type(i) is not int or i < 1 or type(outcome) is not bool:
...             raise ValueError(f"invalid decision record for {i!r}")
...         counts[i] += 1
...         successes += outcome
...     duplicate = sorted(i for i, count in counts.items() if count > 1)
...     if duplicate or set(counts) != planned:
...         return {
...             "duplicates": duplicate,
...             "missing": sorted(planned - counts.keys()),
...             "unexpected": sorted(counts.keys() - planned),
...         }
...     return Q(successes, len(planned))
>>> rows = [(1, True), (2, False), (3, True)]
>>> decision_rate(rows, [1, 2, 3])
Fraction(2, 3)
>>> decision_rate([rows[0], rows[0], rows[2]], [1, 2, 3])
{'duplicates': [1], 'missing': [2], 'unexpected': []}
>>> decision_rate([(4, True)], [1])
{'duplicates': [], 'missing': [1], 'unexpected': [4]}
>>> def rejected(rows, plan):
...     try:
...         decision_rate(rows, plan)
...     except ValueError:
...         return True
...     return False
>>> all(rejected([(i, s)], [1]) for i, s in [(1, 3), (1, None), (True, True)])
True
>>> rejected([], []) and rejected(rows, [1, 1, 2])
True

```

A duplicate and a missing ID can preserve the total row count. A value
of three in the success column could even produce a rate above one without
the type check. Neither error should count as a failed trial.

This is an original, synthetic exercise. The [pinned public entry point](https://github.com/ActiveInferenceInstitute/active_inference_power/blob/291d701449020475e95c704a82a17a44b6e448ea/examples/01_reference_power.py) supplies project context for the method. Execute a native path separately if a claim depends on that path.
