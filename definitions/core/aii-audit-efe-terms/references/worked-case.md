# Which information term is already in the policy score?

## Reconcile two one-step formulas

Fix a finite joint forecast for a state S and an outcome O. Let q be the
forecast of O and p the preferred outcome law, positive on the support of q.
In one log base, the one-step cost to minimize satisfies

$$
D_{\rm KL}(q\Vert p)+H(O\mid S)
= -\mathbb E_q\log p(O)-I(S;O).
$$

Expand the divergence as cross entropy minus $H(O)$, then use
$I(S;O)=H(O)-H(O\mid S)$. A second subtraction of the same information
on the left would change the cost. The comparison holds the forecasts
fixed. It omits past variational terms, prior penalties and information
about uncertain parameters.

For a concrete test, use bits and a sensor with two deterministic states
and a third state emitting a fair coin. Policy X predicts equal mass on the
first two states. Policy Y predicts only the third. Both predict a fair
outcome, which is also the preference. Each has zero risk and one bit of
cross entropy. Only X reveals a bit of state information.

```pycon
>>> def decompositions(conditional_entropy):
...     risk, cross_entropy, outcome_entropy = 0, 1, 1
...     information = outcome_entropy - conditional_entropy
...     cost = risk + conditional_entropy
...     return cost, cross_entropy - information, cost - information
>>> decompositions(0)  # X, with a duplicated information term in column three
(0, 0, -1)
>>> decompositions(1)  # Y alone cannot expose the mistake
(1, 1, 1)

```

## Test an independently specified bonus

Now consider a separate synthetic scorer whose three columns are *cost,
penalty, bonus*. Its rule is cost plus penalty minus a weighted bonus.
This checks signs and ablations without assuming a particular scientific
meaning for the bonus. Disable it with weight zero. A sign reversal is a
different intervention even if the winner agrees.

```pycon
>>> from fractions import Fraction as Q
>>> terms = {"A": (Q(12, 10), Q(1, 10), Q(8, 10)), "B": (Q(7, 10), Q(1, 10), Q(1, 10))}
>>> def scores(weight):
...     return {key: cost + penalty - weight * bonus for key, (cost, penalty, bonus) in terms.items()}
>>> def winners(values):
...     best = min(values.values())
...     return sorted(key for key, value in values.items() if value == best)
>>> before, ablated, flipped = scores(1), scores(0), scores(-1)
>>> winners(before), winners(ablated), winners(flipped)
(['A'], ['B'], ['B'])
>>> before["A"], ablated["A"], flipped["A"]
(Fraction(1, 2), Fraction(13, 10), Fraction(21, 10))
>>> winners(scores(Q(5, 7)))
['A', 'B']
>>> winners(scores(Q(1, 2))) == winners(ablated)
True

```

The tie occurs when the extra half unit of cost for A equals its extra
seven tenths of bonus times the weight. At one half, disabling the bonus
changes the values but leaves B preferred.

This is an original, synthetic exercise. The [pinned public entry point](https://github.com/ActiveInferenceInstitute/Active_Chessference/blob/3c19fe9d064980dacaff1fcbcc83cdec0c03f479/docs/theory.md) supplies project context for the method. Execute a native path separately if a claim depends on that path.
