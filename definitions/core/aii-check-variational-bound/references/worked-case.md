# Distinguishing an impossible observation from an infinite variational gap

Fix an observation and let `joint` contain its joint probability with each
state. For (0.1, 0.3) the observation has probability 0.4 and its posterior
is (0.25, 0.75). Compare a uniform trial distribution with this posterior.

Read the result as free energy, marginal surprisal and KL divergence in
nats. The identity is $F = -\log p(o) + D_{\mathrm{KL}}(q \Vert p(\cdot \mid o))$.
This discrete example accepts nonempty, aligned probability vectors whose
trial masses sum to one under `fsum`. It works in log space so products of
tiny masses need never be formed.

```pycon
>>> from math import fsum, inf, isclose, isfinite, log
>>> def gap(joint, q):
...     if not joint or len(joint) != len(q):
...         raise ValueError("align the state spaces")
...     if any(not isfinite(x) or not 0 <= x <= 1 for x in (*joint, *q)):
...         raise ValueError("invalid probability")
...     evidence = fsum(joint)
...     if evidence > 1 or fsum(q) != 1:
...         raise ValueError("check the observation and trial masses")
...     if evidence == 0:
...         return None
...     log_z = log(evidence)
...     active = [(j, p) for j, p in zip(joint, q, strict=True) if p > 0]
...     if any(j == 0 for j, p in active):
...         return inf, -log_z, inf
...     f = fsum(p * (log(p) - log(j)) for j, p in active)
...     kl = fsum(p * (log(p) - (log(j) - log_z)) for j, p in active)
...     return f, -log_z, kl
>>> f, surprise, kl = gap((0.1, 0.3), (0.5, 0.5))
>>> isclose(kl, 0.5 * log(4 / 3)) and isclose(f - surprise, kl, abs_tol=1e-12)
True
>>> f, surprise, kl = gap((0.1, 0.3), (0.25, 0.75))
>>> isclose(f, surprise, abs_tol=1e-12) and isclose(kl, 0, abs_tol=1e-12)
True
>>> isclose(surprise, -log(0.4)) and isclose(f, -log(0.4))
True

```

Now give the second state zero joint mass while retaining positive trial
mass there. The observation is still possible. Its surprisal is finite
and the gap is infinite. With zero evidence the posterior is undefined,
so the example returns `None` for the whole identity. A trial mass of zero
contributes zero even when its joint mass is also zero.

```pycon
>>> f, surprise, kl = gap((0.1, 0), (0.5, 0.5))
>>> (f, isclose(surprise, -log(0.1)), kl)
(inf, True, inf)
>>> gap((0, 0), (0.5, 0.5)) is None
True
>>> gap((1, 0), (1, 0)) == (0, 0, 0)
True
>>> f, surprise, kl = gap((0.5, 0.5), (1, 0))
>>> isclose(f, log(2)) and surprise == 0 and isclose(kl, log(2))
True
>>> f, surprise, kl = gap((5e-324, 5e-324), (0.5, 0.5))
>>> isclose(f, surprise, abs_tol=1e-12) and isclose(kl, 0, abs_tol=1e-12)
True

```

Reject malformed inputs before interpreting any result as impossible.

```pycon
>>> invalid = [
...     ((0.5,), (0.5, 0.5)),
...     ((0.2, -0.1), (0.5, 0.5)),
...     ((0.5, 0.5), (0.4, 0.4)),
...     ((0.5, 0.5), (1.1, -0.1)),
...     ((0.8, 0.6), (0.5, 0.5)),
...     ((float("nan"),), (1,)),
...     ((0.1,), (float("inf"),)),
...     ((), ()),
... ]
>>> def rejected(joint, q):
...     try:
...         gap(joint, q)
...     except ValueError:
...         return True
...     return False
>>> all(rejected(*pair) for pair in invalid)
True

```

This is an original, synthetic exercise. The [pinned public entry point](https://github.com/ActiveInferenceInstitute/aii-visualize/blob/ca218e3a2160955c3c9bd07b132f4b7ac8453231/README.md) supplies project context for the method. Execute a native path separately if a claim depends on that path.
