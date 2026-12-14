# Check a finite evolutionary model

Choose the pinned FEP Evolution release cut and its locked numerical environment. Apply the inference-comparison prerequisite by establishing source and destination axes, state enumeration, and tolerances before reading the transition matrix. Treat the Lean and Mathlib crosswalk as a separate verification task with its own pins and declaration names.

## Procedure

1. Write down population size, the count-state enumeration, type order, growth rates, and the direction of the mutation matrix. Identify which axis receives the current state and which lists the next state.
2. Compute the two-individual neutral row independently using the binomial mass. Compare the entries, stochasticity, and the absorbing pure states under neutral evolution without mutation.
3. For the three-individual selection fixture, normalize fecundity-weighted frequencies and apply the declared mutation kernel. Independently calculate the conditional mean by weighting the model's destination states under its emitted transition row. Compare the two mean vectors in the same order.
4. Record the largest normalization and numeric comparison residuals and the tolerance. Keep formal execution and numerical evidence as separate rows. If a formal environment is available, specify the declaration and its assumptions before reporting any formal outcome.

## First check

Use the two-individual neutral fixture and return the directed row for the mixed population with an independent binomial calculation. Compare pure-state absorption and also inspect a directional mutation control before accepting an axis convention. A normalized mean in the wrong type order fails the labelled comparison. Preserve the numerical result separately from the formal verification status.

## Return a record

Include source and fixture identities, state and type order, growth and mutation conventions, expected and observed probabilities and means, tolerance and residual, and observed numerical and formal statuses. The checked values describe these finite fixtures under their stated assumptions.

## Choose a reference

- [Check neutral and selection–mutation fixtures](references/finite-population.md). Open for the local test, hand calculation, and formal mapping.
