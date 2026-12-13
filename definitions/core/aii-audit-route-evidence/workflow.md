# Audit route evidence coverage

Use this workflow when deciding whether a catalogue route's recorded evidence covers a requested operation. Pin the catalogue edition and choose an exact task profile. Keep the repository, skill and route IDs separate.

## Procedure

1. Read the named profile and each bound run. Match the upstream repository, exact source revision, and owning skill. Compare the recorded fixture, command and runtime to the requested operation. Keep a missing field visible.

2. Derive route qualification from its bound runs. Failure takes precedence over unavailable, then pass. An empty set of bound runs qualifies as a reference. State whether a qualification is computed by the catalogue or independently verified in this audit.

3. Return the route ID, source, runtime, matched run IDs and outcomes, qualification and evidence gap. Identify any difference between these records and the scope the user asked about.

## First check

Compare `ailm-offline-g2p` and `ailm-connected-trace`. The recorded offline decode supports only the offline route at its recorded revision and input. The connected profile has instructions and no bound receipt in the reviewed catalogue. A connected trace needs its own corresponding evidence.

## Choose a reference

- [Review two profiles that share a skill](references/profile-evidence.md). Use the direct catalogue commands and result table.
