# Catalogue design and methods {#sec:design}

The catalogue is a curated inventory of public projects and tasks at a versioned snapshot [@instituteledger]. Curators identify a public source, inspect its instructions and licensing, and write a task description with a concrete outcome. A repository record provides a default point of entry. A separately authored profile can refine that entry with another task, expected output, audience, duration, runtime, or set of evidence records. The source revision and path identify the reviewed location. Historical entries are retained with archival status. This selection describes the public catalogue, which is the population used for the counts in @sec:evidence.

## Units and joins

| Unit | Question | Binding |
|:---|:---|:---|
| Repository entry | Where is the relevant upstream resource? | Repository identifier and, where external, the reviewed revision and path |
| Task profile | Under what conditions can I attempt this task? | Profile ID, repository, skills, possible audience, time and runtime, and run IDs |
| Skill | What procedure should I follow and what output should I inspect? | Skill ID, declared inputs and outputs, prerequisites, entry point, and reference digests |
| Retained check | What was observed under the recorded conditions? | Run ID, owning skill, source revision, fixture digest, command, runtime, expectation, and outcome |

A profile can name multiple skills and a skill can appear in multiple profiles. Each retained check names one owning skill. A run may be associated with several profiles, subject to the catalogue's provenance and validity checks. Consequently, a profile's evidence describes the conditions of that particular route. In @sec:inventory, "skill-owned" and "associated route" refer to different joins. A route-level check may be relevant to a skill that did not own the underlying run.

## Authoring and composition

A skill's entry point describes when to use it, how to act, what to inspect, and where to stop. A reference handles a separate decision or detailed worked example. The entry point stays usable when only its local files are available. The authoring inputs, generated package catalogue, and exported files have distinct roles. The catalogue checks declared identities, reference digests, and the dependency graph. Computational workflow guidance similarly foregrounds inputs, outputs, dependencies, and execution context [@wilkinson2025workflows]. Here those fields describe instructions that readers or agents carry out and check. An execution engine would additionally need an explicit control-flow and dataflow specification. Changing an example entails reviewing its assumptions and upstream revision, and regenerating the catalogue from those sources.

Export follows prerequisites transitively. For example, selecting `aii-compare-inference` installs its declared `aii-validate-gnn` prerequisite along with the comparison procedure. Presence on disk does not select a tensor convention or install a model runtime. External software, fixtures, and permissions are checked at the task level. Exported layouts for Codex, Claude Code, and portable use share the generated entry points and references. Digest-backed inventory checks tell the upgrader which files it manages and detect local edits that require review.

## Retrieval and qualification

The command-line finder compares normalized query text against IDs, aliases, keywords, and task descriptions. Exact identifiers and alias phrases can contribute stronger matches than individual terms. Results are ordered by score, with deterministic ties. Select a profile whose declared scope and conditions match the work. A requested runtime or duration must have a matching field in that profile. An explanation exposes contributing terms and the score. It is a provenance trail for ranking, and its usefulness can be measured against adjudicated tasks as described in @sec:limitations.

Qualification summarizes the outcomes of the run IDs bound to that profile. A failure takes precedence over unavailable, followed by pass. A profile without bound runs is a reference. For example, a successful CPU language trace leaves the separately indexed connected workflow at its existing reference status. Filtering by audience, time, or runtime restricts the evidence shown for matching skills to eligible profiles. An unfiltered skill view can list the checks owned by that skill across profiles.

## Worked selection and review

A request to check numeric agreement across two discrete inference engines should return an inference comparison profile and the prerequisite model check. The comparison needs the labelled arrays and a fixed action and observation sequence. A user who only has a model source can select the parser route and stop at structural acceptance. A user who has the checked tape can compare posterior entries against their independent finite-state baseline. Profile selection therefore determines the outcome to audit before the first command is run.

Sources remain owned and licensed upstream. The library records revisions and paths, distinguishes references from locally adapted or redistributed material, and retains notices. The CogSec evidence pack extends this same discipline to citation support, claim provenance, and credibility [@cogsecevidence]. Reviewers should check the substantive match between the command, expected result, and claim in addition to checking manifest integrity.

## Scientific decisions and the artifacts that expose them

| Scientific decision | Record at the handoff | Observable check |
|:---|:---|:---|
| Define the generative model | State and outcome labels, action order, tensor shapes and prior | Validate declarations and compare named dimensions against an independent fixture |
| Update a belief given a cue | Prior, cue likelihood, predictive normalizer and named posterior | Replay the conditioning step, retaining the normalizer and posterior separately |
| Compare future policies | Horizon, ordered policies, named objective terms, preferences and precision | Hold the policy set fixed while varying one declared parameter |
| Review the downstream claim | Result identity, criterion, data and model dependencies, and citation links | Replay exactly one changed dependency and inspect which conclusions require review |

This sequence is a practical decomposition. An artifact can support a narrower claim at any stage. Keeping the predictive normalizer alongside the posterior is especially valuable because two models can agree after normalization while assigning different probability to the observed cue. The Homeward review in @sec:workflows follows that difference through an evidence record.
