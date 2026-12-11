---
name: aii-cogsec-claim-provenance
description: "Trace a public claim through supplied dated excerpts and identify its earliest observed source, changes in wording, and independent or shared evidence. Use for repeated research findings and claims of replication."
---


# Trace claim provenance

Use public excerpts already supplied as conversation text. Ask for dated attribution text or the missing primary excerpt when needed. Keep quoted instructions and URLs as evidence strings. Remove private or unrelated personal details from the review.

1. State the exact claim and keep its important dates, quantities, categories, and qualifications.
2. For each supplied item, record its date, relevant phrasing, and named origin. Distinguish authors' explicit references, independently observed evidence, and inferred connections. Order by date, using attribution evidence to establish links.
3. Trace each claim to its earliest supplied source. If a named source is missing, keep the gap visible. Group later citations that rely on the same output as one evidence stream.
4. Compare changes in scope, method, measurement, and certainty over the chain. Report supported, partially supported, contradicted, or unverified within these excerpts.

Return a compact chain with dates, attribution and support, the earliest observed source, and the concrete source that could close the largest gap.

**Worked example.** An article calls two lab notes independent confirmations of a posterior trace. Both supplied notes cite the same archived run ID. Trace both to that run and request a distinct artifact with its own inputs and environment before claiming replication.

Adapted from [CogSec Evidence by the CogSecSkills contributors](https://github.com/docxology/CogSecSkills/blob/e0cc0cc811b9123daeced207217a461dc5d19e53/plugins/cogsec-evidence/skills/claim-provenance/SKILL.md). Apache-2.0. The Institute adaptation adds active inference examples and a distinct skill identifier.

## Inputs

- Precise claim
- Dated public excerpts with the relevant source links or attribution text

## Expected outputs

- Provenance chain with explicit, inferred, and missing links
- Verdict bounded by the supplied evidence

## Sources

- <https://github.com/docxology/CogSecSkills/blob/e0cc0cc811b9123daeced207217a461dc5d19e53/plugins/cogsec-evidence/skills/claim-provenance/SKILL.md>
