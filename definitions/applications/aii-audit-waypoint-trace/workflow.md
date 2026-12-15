# Audit a fixture waypoint trace

Trace a synthetic waypoint result through its fixture observations, chosen actions and stopping condition using local records.

## Procedure

1. Identify the fixture and reported run in the manifest. Record the required events, expected target and terminal rule for this fixture.
2. Walk events in recorded order. Key IDs by kind. Reject repeated IDs, unknown events and actions that precede their referenced observations. Check the target and verify that no events follow the terminal one.
3. Return the missing, repeated or misordered records. Bind any success claim to the checked trace and state sequence. Keep simulator and real-world evidence separate.

## Stop condition

Stop the fixture claim when a required record is missing, repeated, malformed or out of order. A terminal label alone cannot establish a valid trace.

## Worked case

Use the [worked case](references/worked-case.md) to detect duplicate events and an arrival unsupported by earlier actions.
