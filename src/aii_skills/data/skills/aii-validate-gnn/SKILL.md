---
name: aii-validate-gnn
description: "Strictly validate or type-check a Generalized Notation Notation model, resolve model-kind and parser-version mismatches, or distinguish validation from backend execution."
---


# Validate a GNN model

Use this workflow for a model declared in Generalized Notation Notation. The [course GNN syntax lab](https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/course_development/gnn/01_gnn_syntax/lab.md) teaches how a generative model's declarations, parameter values, and observation axes fit together. For terminology, see `cognitive/generative_model`. [Cognitive generative model](https://github.com/ActiveInferenceInstitute/cognitive/blob/ed2259834f590634ee69590824c0e89e2423dda3/knowledge_base/cognitive/generative_model.md)

## Establish the model and runtime

1. Record the author repository, source revision, document path and digest. Record the declared model kind, model syntax version, and parser release separately. For an importing repo, start from its exact pin or source-pair contract and use its native conformance gate. The instructions below use the standalone GNN release as an exemplar.
2. Read the declared state space, axes, connections, time, and initial parameters. Find where the model documents normalization and category order. Compare required sections and accepted conventions with the pinned syntax guide. Note any structural contract or runtime assumption the parser alone cannot establish.
3. For the standalone GNN v6.0.0 example at revision `574a43ed25670d52e1e6c0a8418ab25cb2f47041`, use the release checkout's root and locked Python 3.14 environment. Start with a maintained fixture.

```sh
uv sync --frozen --python 3.14
uv run --frozen --no-sync gnn preflight
uv run --frozen --no-sync gnn validate input/gnn_files/discrete/actinf_pomdp_agent.md --strict
```

Use `gnn validate --strict` on the user model after the fixture. Put only intended files in the input directory for a multi-file check. For the parser and type-checker pipeline, choose an isolated output directory and select steps `3,5` as in the GNN course lab. Retain the report and the exact exit status. [GNN quickstart](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/574a43ed25670d52e1e6c0a8418ab25cb2f47041/docs/quickstart.md) · [GNN syntax](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/574a43ed25670d52e1e6c0a8418ab25cb2f47041/docs/gnn/gnn_syntax.md) · [Downstream adoption](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/574a43ed25670d52e1e6c0a8418ab25cb2f47041/docs/gnn/integration/downstream_adoption.md)

## Read diagnostics and qualify the result

- Resolve the first source diagnostic, then rerun on the same pin. Preserve failed and repaired inputs separately if reporting both. Distinguish an incomplete declaration, invalid parameter shape or orientation, and backend rejection.
- Treat optional preflight warnings and missing runtimes as separate findings. For a requested execution, identify a public renderer for that model kind, then check whether the intended runner completed on this model. An unsupported renderer, missing dependency, or rendered script without an execution receipt leaves native execution unverified.
- Report parser, type checker, renderer, native executor, and numerical comparison separately. Include relevant warnings, output paths, and revision-specific scope. An independently verified runtime comparison can follow `aii-compare-inference`.

## Inputs

- GNN document or exemplar and model kind
- Owning repository and consumer parser pin if applicable

## Expected outputs

- Strict parser and type-check diagnostics
- Source and runtime record with separate backend execution status

## Sources

- <https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/574a43ed25670d52e1e6c0a8418ab25cb2f47041/docs/quickstart.md>
- <https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/574a43ed25670d52e1e6c0a8418ab25cb2f47041/docs/gnn/gnn_syntax.md>
- <https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/574a43ed25670d52e1e6c0a8418ab25cb2f47041/docs/gnn/integration/downstream_adoption.md>
- <https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/course_development/gnn/01_gnn_syntax/lab.md>
