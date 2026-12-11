---
name: aii-run-spatial-inference
description: "Index a public or synthetic location with H3, run a categorical GEO-INFER belief update, or inspect a spatial free-energy decomposition."
---


# Run a spatial active inference example

This exercise uses the public exports of GEO-INFER-SPACE and GEO-INFER-ACT. The learner should be able to interpret a categorical distribution and mark which quantities are agent beliefs, observations, actions, and evaluator outcomes. [First spatial inference analysis](https://github.com/ActiveInferenceInstitute/GEO_INFER/blob/c105c88f22e72c63eaaf9d9a08befb03a2064151/GEO-INFER-INTRA/docs/getting_started/first_analysis.md)

## Complete the official first analysis

1. From the pinned GEO-INFER checkout, prepare the upstream workspace with `uv sync --all-packages`. Use `uv run --all-packages` for the walkthrough snippets as specified by the guide, and record the actual locked interpreter and dependency versions used.
2. Pass the documented WGS84 point `(37.7749, -122.4194)` to `geo_infer_space.latlng_to_cell` at resolution `9`, with latitude first. Round-trip the cell to its center with `cell_to_latlng`. Record the center and CRS with the cell because the center is a discretized spatial representation.
3. In `geo_infer_act`, run the documented 3-state, 3-observation `GenerativeModel`, deterministic `ActiveInferenceModel` seeded with `42`, and observation `[1.0, 0.0, 0.0]` with proposed actions `survey` and `wait`. Use `return_result=True` for the typed step result.
4. Compute the guide's separate categorical free-energy decomposition fixture through `FreeEnergyCalculator`. Check the value is finite and equals `complexity - accuracy` within the chosen numeric tolerance. Keep the decomposition fixture separate from the step result's own free-energy value.
5. Attach the result's beliefs, selected action label, and free energy to the H3 cell. Run the named contract checks once the workspace supplies both ACT and SPACE.

```sh
uv run python GEO-INFER-TEST/validate_active_inference_contract.py
uv run python GEO-INFER-TEST/validate_h3_active_inference_contract.py
uv run python -m pytest GEO-INFER-ACT/tests/unit/test_h3_active_inference.py -q
```

For the narrower ACT/SPACE fixture, this catalogue also records a run using a locked package selection with CPython 3.12.15 and uv 0.13.7. The fixture setup was:

```sh
uvx --from uv==0.13.7 uv sync --locked --no-dev --package geo-infer-act --package geo-infer-space
```

The evidence record `geo-public-quickstart` records this profile's observed H3 cell `89283082803ffff`, categorical free energy about `0.918079690`, and zero residual for the decomposition check. These observed values apply to the recorded fixture, and the full upstream test commands have their own scope.

## Interpret the output

Record the source revision, H3 resolution and coordinate order, state and observation dimensions, seed, action selection mode, input class, and the shape and finite values actually returned. The example indexes an isolated demonstration point and evaluates an abstract action label. Multi-cell or hierarchical results use additional typed interfaces and require appropriate H3 adjacency and resolution checks. Use public or synthetic coordinates in shared outputs. [GEO-INFER-ACT agent skill](https://github.com/ActiveInferenceInstitute/GEO_INFER/blob/c105c88f22e72c63eaaf9d9a08befb03a2064151/GEO-INFER-ACT/SKILL.md)

## Inputs

- GEO-INFER source checkout and locked environment
- Public or synthetic WGS84 coordinates
- Categorical observation and action labels

## Expected outputs

- H3 cell record with beliefs and proposed action
- Free-energy decomposition and native check status

## Skill prerequisites

- aii-discrete-perception

## Sources

- <https://github.com/ActiveInferenceInstitute/GEO_INFER/blob/c105c88f22e72c63eaaf9d9a08befb03a2064151/GEO-INFER-INTRA/docs/getting_started/first_analysis.md>
- <https://github.com/ActiveInferenceInstitute/GEO_INFER/blob/c105c88f22e72c63eaaf9d9a08befb03a2064151/GEO-INFER-ACT/SKILL.md>
- <https://github.com/ActiveInferenceInstitute/GEO_INFER/blob/c105c88f22e72c63eaaf9d9a08befb03a2064151/README.md>
