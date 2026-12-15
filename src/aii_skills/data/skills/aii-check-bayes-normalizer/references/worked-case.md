# When do two cues give the same posterior but different evidence?

A fixed cue has a likelihood conditional on each state. Two likelihood
vectors can be proportional while their cue probabilities differ. Use
exact rational input in the same state order as the prior.

```pycon
>>> from fractions import Fraction as Q
>>> prior = (Q(1, 2), Q(1, 2))
>>> def update(likelihood, prior=prior):
...     if not prior or len(prior) != len(likelihood):
...         raise ValueError("align the states")
...     if any(type(v) not in (int, Q) or not 0 <= v <= 1 for v in (*prior, *likelihood)):
...         raise ValueError("expected rational probabilities")
...     if sum(prior) != 1:
...         raise ValueError("normalize the prior")
...     joint = tuple(Q(p) * l for p, l in zip(prior, likelihood, strict=True))
...     cue = sum(joint)
...     return cue, tuple(x / cue for x in joint) if cue else None
>>> a, b = update((Q(1, 4), Q(3, 4))), update((Q(1, 8), Q(3, 8)))
>>> a, b
((Fraction(1, 2), (Fraction(1, 4), Fraction(3, 4))), (Fraction(1, 4), (Fraction(1, 4), Fraction(3, 4))))
>>> update((0, 0))
(Fraction(0, 1), None)
>>> update((0, 1), prior=(1, 0))
(Fraction(0, 1), None)
>>> update((1, 1), prior=(1, 0))
(Fraction(1, 1), (Fraction(1, 1), Fraction(0, 1)))
>>> def rejected(likelihood, p=prior):
...     try:
...         update(likelihood, p)
...     except ValueError:
...         return True
...     return False
>>> all(rejected(l) for l in [(-1, 2), (2, 0), (0,), (), (True, 1)])
True
>>> rejected((1, 0), (1, 1)) and rejected((1, 0), (-1, 2))
True

```

The second impossible example assigns positive likelihood only to a
state excluded by the prior. A zero likelihood on a single state is
harmless when other supported states give the cue positive probability.

This is an original, synthetic exercise. The [pinned public entry point](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/e84e9d83830a208d5ce20198702f80db3361c5c1/tests/export/cascadia/smith_river_homing.geo-infer.json) supplies project context for the method. Execute a native path separately if a claim depends on that path.
