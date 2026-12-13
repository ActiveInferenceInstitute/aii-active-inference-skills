# Learning, application, and review workflows {#sec:workflows}

**Learn with a small, inspectable model.** Begin with a two-state example and articulate the role of the likelihood, transition, and prior. Specify an observation and update the belief over states. Record the posterior, then vary one likelihood column and explain the resulting change. A lesson that includes a normalization check and the direction of the expected update gives learners a way to detect matrix orientation mistakes. The learning journey extends this exercise to choosing an action by comparing expected costs and information gain. A finite example asks learners to predict which policy the model prefers and to explain how policy precision affects the normalized distribution.

**Route a model validation task.** The question “validate a discrete GNN model” leads to the `gnn-strict-parser` route and its `aii-validate-gnn` skill. Read the pinned quickstart, prepare the declared local environment, and use the recorded command from the GNN checkout:

```sh
{{GNN_COMMAND}}
```

The retained check reported a valid model with {{GNN_VARIABLES}} variables and {{GNN_CONNECTIONS}} connections. That is a check of the specification under the pinned parser and fixture. Testing the model's behavior requires a separate check against expected outputs.

**Build and compare models.** Choose a representation that encodes the question under test. Record finite state and observation spaces, label tensor axes, and state where each stochastic column is normalized. Use a controlled example to check a single inference step before composing a long trajectory. When translating a specification across repos or backends, compare the represented assumptions, selected policy convention, and numerical tolerance before drawing conclusions from two superficially similar outputs.

**Apply and communicate results.** Identify which outputs respond to the initial question and which depend on selected parameters. Keep observations, inferences, and intervention decisions separately identifiable in any report. For a consequential domain, document that a synthetic or selected fixture checks a narrow workflow and include the additional validation needed for the intended population or deployment.

**Audit claims and software together.** Label the exact claim, record the supporting passage or executable artifact, and ask whether the scope of the evidence matches the claim. For a reproducibility claim, the inputs, toolchain, and source revision must be recoverable. Report an unavailable dependency or permission as a gap to resolve. A surviving benchmark figure or healthy README alone cannot establish which code produced a result.
