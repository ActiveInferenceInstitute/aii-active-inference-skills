---
name: aii-author-skill
description: "Turn an existing public Institute workflow into an installable agent skill, choose reference versus adaptation terms, or validate a proposed manifest, prerequisite, source pin, and evidence claim."
---


# Author a reusable Institute skill

Budget 30 minutes to draft a skill with an existing reviewed source. Pick one task that an agent can recognize and one observable result a user can verify. For example, “predict what happens when sensory precision rises in the START Gaussian lab” has a concrete fixture, a documented output, and a narrow scope. [START Gaussian lab](https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/docs/guides/gaussian_perception_lab.md)

## Choose a source and scope

1. Check the catalogue for an existing workflow. Update the upstream project if its own procedure needs correction. Use a library skill to route users, explain a recurring task, or compose existing procedures.
2. Resolve the reviewed source to a public commit and path. Record the source owner, reviewed revision, path-level terms, and the claims its available evidence supports.
3. Use a reference when a link and an original task summary are sufficient. Review the exact path-level permissions before adapting or vendoring content. Preserve required notices and original attribution for approved reuse. For teaching material, cite the upstream unit and objective identifiers when the owner publishes them. [Education contract](https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/docs/workflows/education.md)

## Draft and preview

Inside the Skills checkout, use the local scaffold to preview a new skill's paths.

```sh
aii-skills author aii-example-perception --title "Explain a perception result" --category learn --source https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/docs/guides/gaussian_perception_lab.md --dry-run
```

Run the same command without `--dry-run` after reviewing the destination. Edit its `skill.json` and `workflow.md` under `definitions/<pack>/<id>/`. Describe when to use the skill, the inputs required, hard prerequisites, the exact upstream entry point, the expected result, and the interpretation the evidence supports. Keep workflows usable when exported individually. Teach from a small fixture and tell the reader which steps are optional or need another runtime, network access, authorization, or original input. [Agent Skills specification](https://agentskills.io/specification)

## Check the draft

- Test a representative natural-language request and an out-of-scope request. Confirm the user can distinguish the skill from a nearby workflow.
- Verify each source by commit and path. Use the catalogue source review for external pins and record the disposition for each imported source.
- If you execute the exercise, preserve its exact inputs, versions, native status and observed output. Record expected results as expectations until observed. Unavailable tools remain explicit in the report.
- Generate the catalogue from the authored files. Run its validation and export a copy to a fresh project. Where available, use the native discovery check to confirm the client reads the skill's name and description. Review generated changes and send the proposed addition through the repository's contribution process.

## Inputs

- One reusable task and observable output
- Public source URL pinned to a reviewed revision
- Existing workflow, prerequisites, and path-level permissions

## Expected outputs

- Skill manifest and workflow draft for review
- Source and licensing decision
- Reproducible check or explicit reference qualification

## Sources

- <https://agentskills.io/specification>
- <https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/docs/workflows/education.md>
- <https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/docs/guides/gaussian_perception_lab.md>
