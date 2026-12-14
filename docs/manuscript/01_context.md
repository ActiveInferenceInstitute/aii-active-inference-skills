# Scientific background and related work {#sec:context}

Active inference is a family of approaches to perception and action under generative models. Process accounts connect variational belief updating with the evaluation of future policies. Discrete-state treatments provide an explicit setting in which to inspect assumptions about latent states, observations, actions, and preferences [@friston2017active; @dacosta2020discrete; @parr2022active]. This manuscript takes the discrete formulation as its main reference point. Its contribution is a library of auditable procedures for doing particular tasks with such models.

## From generative model to observable check

Consider a discrete hidden state $s_t$, observation $o_t$, and previous action $a_{t-1}$. One common convention uses $A_{os}=p(o_t=o\mid s_t=s)$, $B^a_{ss'}=p(s_t=s\mid s_{t-1}=s',a_{t-1}=a)$, and an initial distribution $D_s=p(s_1=s)$. The first observation gives $q_1(s)\propto A_{o_1s}D_s$. For $t\geq 2$, a filtering reference calculation propagates the previous belief through the transition, multiplies by the likelihood, and normalizes over states. Each update requires a positive normalizer.

$$
q_t(s) =
\frac{A_{o_t s}\sum_{s'} B^{a_{t-1}}_{ss'}q_{t-1}(s')}
     {\sum_{u} A_{o_t u}\sum_{s'} B^{a_{t-1}}_{us'}q_{t-1}(s')}.
$$ {#eq:controlled-bayes-filter}

Here $q_t$ denotes the finite-state filtering posterior under this convention. The equation defines the comparison in @sec:workflows. It requires state and observation labels, a declared tensor order, a prior, an observation tape, and the actions associated with successive transitions. Normalization is only one check. A permutation can preserve normalization and change the interpretation of every column. Comparing exact or independently computed posterior entries exposes additional errors.

Variational free energy for an observed outcome can be written as $F[q;o]=\mathbb{E}_q[\log q(s)-\log p(o,s)]$. For a normalized model with $p(o)>0$, its gap from surprisal $-\log p(o)$ is $D_{\mathrm{KL}}(q(s)\Vert p(s\mid o))$. Expected free energy for policy evaluation instead involves predictions about future states and outcomes. The assumed predictive distribution and preferences determine how its epistemic and pragmatic contributions are interpreted [@dacosta2020discrete; @millidge2021whence]. A report about policy selection should identify the objective, horizon, candidate policies, preferences, policy prior or habits where used, and the precision with which policy scores become probabilities. A fixed-action filtering check supports a different claim. Empirical use also calls for simulation, fitting, and model or parameter recovery appropriate to the question [@smith2022tutorial; @wilson2019rules].

## Representation, execution, and procedure

The Generalized Notation Notation (GNN) project supplies a structured representation for inspecting model declarations [@smekal2023gnn; @gnn]. PyMDP implements discrete active inference in Python [@heins2022pymdp]. RxInfer is a Julia framework for reactive Bayesian inference on factor graphs [@bagaev2023rxinfer]. Earlier work derived messages for deep temporal active inference in Forney-style factor graphs and demonstrated an implementation using variational message passing [@devries2017factor; @vandelaar2019simulating]. A factorization specifies conditional relationships. An inference algorithm specifies an approximation and an update schedule. An executable implementation adds choices about shape, labels, floating-point precision, and stopping criteria. At each transition a test should identify the part that is expected to stay invariant.

The Agent Skills specification defines a small distributable unit with named metadata, instructions, and optional resources [@agentskills]. Progressive disclosure informs the design of a short entry point that links working examples and decision rules. The source-owned organization also follows CogSecSkills [@cogsecskills]. This library adds an explicit connection from a task description to an upstream procedure, its execution conditions, and any qualifying observations. A reader can therefore identify which check supports a particular task profile and which checks still need to be run.

## Evidence standards and prior agent evaluation

Software citation principles motivate source attribution and version-specific identifiers, while FAIR emphasizes findability and reuse through appropriate metadata [@smith2016software; @wilkinson2016fair]. PROV-O makes a distinction among the entities used or produced, the activities that produce them, and the agents responsible for the activity [@prov2013]. In the library, the versioned skill and input fixture are entities, execution of a command is an activity, and the source maintainer or runner is responsible for different parts of the record. This mapping guides the catalogue's local schema and the evidence audit in @sec:evidence.

Two preprints give contrasting empirical precedents for measuring the contribution of a skill. SkillsBench reports a mean improvement from 33.9% to 50.5% on its matched evaluation across 87 tasks and 18 model–harness configurations [@li2026skillsbench]. SWE-Skills-Bench reports a change from 76.6% to 76.9% in average requirement pass ratio in its software-engineering evaluation [@han2026sweskillsbench]. The studies use different task sets and success measures. Their observations apply to their sampled skills, configurations, and verifiers. They motivate a controlled comparison for this library in @sec:limitations. Discovery and receipt checks serve as prerequisites for that experiment.
