# Index evidence change impact

Identify the claims and derived artefacts that require review after a source changes, following declared necessary dependency links.

## Procedure

1. Find each changed record by ID and version. Reject unknown versions and confirm the study scope.
2. Traverse from each changed record to the claims and artefacts that need it. Record the triggering chain while visiting each affected ID once.
3. Keep contextual citations visible in the audit. A review flag identifies the need for new judgment. A separate disposition records confirmation or restoration.

## Stop condition

Stop automatic propagation across missing record IDs or ambiguous relationship types. Report the unresolved links and retain the reachable review set.

## Worked case

Use the [worked case](references/worked-case.md) to check a known input and see how the result changes under the negative control.
