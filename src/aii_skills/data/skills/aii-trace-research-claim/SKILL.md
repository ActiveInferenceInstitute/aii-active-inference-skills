---
name: aii-trace-research-claim
description: "Audit a quantitative claim, theorem, figure, or reported count by following it from a versioned paper to its supporting data, code, declaration, or primary source."
---


# Trace a research claim to its evidence

Start with the exact statement, figure label, or table cell. Record its manuscript version, citation, page or heading, units, conditions, and the population or model to which it refers. Rewrite the claim as something the cited evidence could support or contradict.

## Follow the evidence

1. Open the corresponding versioned source. Find the claim key, code or data producer, and rendered output. Use exact commit paths and artifact digests where available. Record the named model or dataset, runtime, seed, and scope when the claim depends on measurements.
2. Classify support by what you inspected. A published statement verifies attribution. A retained result supports the reported run. A new controlled execution tests reproducibility at the selected revision. A native proof compilation supports the exact declaration under its imported assumptions. Cite the strongest evidence you actually obtained.
3. Check denominator, units, inputs, selection or preprocessing, and assumptions. For a visual result, follow the figure registry to its data and generator and compare what the figure displays with what the caption claims.
4. Inspect contradictions and missing links separately. A missing receipt is an unresolved evidence link. A contradictory reported value warrants a comparison under the exact same conditions and an issue scoped to the discrepancy.

## Use the upstream receipts

- Active Skillference generates `output/data/claims.json`, `manuscript_claim_support.json`, and `manuscript_artifacts.json`. Trace a manuscript claim token to its recorded value, units and source, then follow its evidence class and figure registration where present. Obtain retained records from their documented public surface or rerun the qualified generator under the project's instructions. [Active Skillference evidence guide](https://github.com/ActiveInferenceInstitute/Active_Skillference/blob/8d43314db5930f038a5e6cce377ec5884559c514/docs/guides/quickstart.md)
- FEP_Formal distinguishes a deterministic catalogue, compiled Lean declarations, and an external run with its own receipt. Check the named topic, declaration, assumptions, source pair and toolchain. For a bridge claim keep GNN runner results and Lean proof evidence in separate fields. [FEP_Formal assessment](https://github.com/ActiveInferenceInstitute/fep_formal/blob/2c013aaf8797791644d837c5d8396e446cf7b529/ISA.md) · [GNN bridge evidence](https://github.com/ActiveInferenceInstitute/fep_formal/blob/2c013aaf8797791644d837c5d8396e446cf7b529/docs/design/gnn-bridge/README.md)
- FEP Evolution distinguishes exact finite calculations, Lean-checked statements, simulation results and one comparison with recorded behavior. Identify the evidence type before applying the claim to a broader setting. [FEP Evolution evidence overview](https://github.com/ActiveInferenceInstitute/FEP_Evolution/blob/d17fa377da6127a43fcd21a81638bbfe37209493/README.md)
- FieldShifter's public deposit supplies pair-level measurements and digests for published summaries, with the full generated texts, deployment files and original archival software outside the public snapshot. Use deposited measurements and respect the stated use rights. [FieldShifter study companion](https://doi.org/10.5281/zenodo.24878255) · [FieldShifter rights](https://github.com/ActiveInferenceInstitute/FieldShifter/blob/8ec2501ba25c100b8163cd53c2376c3b4da65789/RIGHTS.md)

## Write the audit result

Report the claim, exact source edition, evidence type, locator, checked conditions, and a plain-language assessment. Point to the first unresolved link when evidence is partial. A recommendation to rerun the result belongs in the next step, with the `aii-reproduce-artifact` if appropriate.

## Inputs

- Exact claim text or figure identifier
- Public manuscript edition and supporting source

## Expected outputs

- Versioned source-to-claim evidence trail
- Assessment of support, scope, and unresolved links

## Sources

- <https://github.com/ActiveInferenceInstitute/Active_Skillference/blob/8d43314db5930f038a5e6cce377ec5884559c514/docs/guides/quickstart.md>
- <https://github.com/ActiveInferenceInstitute/fep_formal/blob/2c013aaf8797791644d837c5d8396e446cf7b529/ISA.md>
- <https://github.com/ActiveInferenceInstitute/fep_formal/blob/2c013aaf8797791644d837c5d8396e446cf7b529/docs/design/gnn-bridge/README.md>
- <https://github.com/ActiveInferenceInstitute/FEP_Evolution/blob/d17fa377da6127a43fcd21a81638bbfe37209493/README.md>
- <https://github.com/ActiveInferenceInstitute/FieldShifter/blob/8ec2501ba25c100b8163cd53c2376c3b4da65789/RIGHTS.md>
