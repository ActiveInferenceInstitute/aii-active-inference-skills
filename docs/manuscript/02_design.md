# Library design and catalogue methods {#sec:design}

The corpus is the Institute's public repository inventory at the catalogue snapshot [@instituteledger]. Each repository entry records a task-oriented description, relevant path, expected result, and status. External repository entries also record the reviewed source revision. Further task profiles add distinctions that a repository-level listing would obscure. A single project can expose both an offline run and a connected workflow with different prerequisites and evidence. Archived projects remain identifiable and can support historical interpretation. The library's own entry identifies the catalogue as a resource.

## Units of description and validation

| Unit | Question it answers | Fields to inspect |
|:---|:---|:---|
| Repository entry | Where is the upstream resource? | Repository, category, path, status, and external source revision |
| Task profile | Which procedure fits the question and execution conditions? | Profile ID, skills, runtime, audience, duration, and bound run IDs |
| Skill | What should a reader or agent do, produce, and verify? | Entry point, scope, inputs, outputs, direct prerequisites, and references |
| Retained check | What actually happened under these conditions? | Run ID, skill ID, source revision, fixture digest, command, runtime, expected and observed outcomes |

Each installed skill is a directory with a concise `SKILL.md` and optional local reference files. The entry point describes applicability, the smallest reasonable procedure, an output to inspect, and when to stop. Longer examples and decision rules belong in the references. This arrangement makes the instructions portable and lets a reader inspect them without a networked agent service. The released package exposes the same generated entry points and references through Codex, Claude Code, or a plain skills directory. Harness discovery establishes that the assets are visible to the checked versions. Actual execution still depends on user permissions, software and data availability, and the scope of the task.

The source catalogue rejects duplicate identities, unresolved prerequisite IDs, and cycles. An export calculates the transitive closure of the requested skills and includes those requirements in the package. Installation can therefore be resolved before a reader invokes an upstream procedure. Some instructions also name software, model files, or operating conditions. Those are external prerequisites even when a skill declares no dependency on another skill in the library. The catalogue checks that each reference resolves inside its skill and that a read reference agrees with its recorded digest. A managed upgrade distinguishes unchanged exports from user edits that may conflict with replacement.

## Retrieval and evidence scope

The command-line catalogue identifies candidates by normalized text. It recognizes exact identifiers, scores alias phrases and discriminative terms, and applies a deterministic tie order. Explicit audience, time, and runtime filters constrain eligible profiles. A route cannot meet a stated runtime or duration constraint when its field is absent. Explanations show why a question matched. The profile records the expected output and source so that a reader can verify applicability beyond the text match.

Qualification is calculated from each profile's bound runs. A recorded failure takes precedence, followed by an unavailable outcome and then a pass. A profile without bound runs is marked as a reference. When a skill is returned by an audience, time, or runtime filter, the result shows evidence only from eligible associated profiles. An unfiltered skill view can instead list all runs owned by the skill. For example, the offline CPU AILM check cannot qualify a separate connected workflow. The two share an entry point and retain distinct profiles and evidence.

Across v**{{PACKAGE_VERSION}}**, **{{QUALIFIED_ROUTE_COUNT}}** of **{{TASK_ROUTE_COUNT}}** task profiles are marked pass under this rule. The count is over profiles. A run can support more than one profile, and a profile can name more than one skill. These associations cannot be summed to estimate independent experiments or covered users. The inventory appendix instead counts checks by the skill ID named in each receipt.

## Source ownership and review

Public sources remain owned and licensed upstream. The library records the reviewed revision and path and distinguishes a reference from a locally adapted or redistributed artifact. The CogSec evidence pack preserves source attribution while exposing procedures for citation integrity, claim provenance, and source credibility [@cogsecevidence]. Catalogue validation is distinct from author review. A mechanically sound manifest still needs review of its descriptions, requirements, the scope of its evidence, and any change to the commands. Rerunning a changed procedure at a different revision produces a new observation with its own identity.
