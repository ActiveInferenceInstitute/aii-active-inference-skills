# Preview and qualify a skill draft

## Choose a source and scope

1. Check the catalogue for an existing workflow. Update the upstream project if its own procedure needs correction. Use a library skill to route users, explain a recurring task, or compose existing procedures.
2. Resolve the reviewed source to a public commit and path. Record the source owner, reviewed revision, path-level terms, and the claims its available evidence supports.
3. Use a reference when a link and an original task summary are sufficient. Review the exact path-level permissions before adapting or vendoring content. Preserve required notices and original attribution for approved reuse. For teaching material, cite the upstream unit and objective identifiers when the owner publishes them. [Education contract](https://github.com/ActiveInferenceInstitute/courses/blob/86eeddc24e8ce491a628be59a5ed732ede608d2e/docs/workflows/education.md)

## Draft and preview

Inside the Skills checkout, use the local scaffold to preview a new skill's paths.

```sh
uv run --locked aii-skills author aii-example-perception --title "Explain a perception result" --category learn --source https://github.com/ActiveInferenceInstitute/Start/blob/01c1af532416a4519daa5186b1f609bdba87f33e/docs/guides/gaussian_perception_lab.md --dry-run
```

Run the same command without `--dry-run` after reviewing the destination. Edit its `skill.json` and `workflow.md` under `definitions/<pack>/<id>/`. The draft also creates reader and maintainer guides for the skill and its references, with one linked example to replace with your worked case. Describe when to use the skill, the inputs required, hard prerequisites, the exact upstream entry point, the expected result, and the interpretation the evidence supports. Keep workflows usable when exported individually. Teach from a small fixture and tell the reader which steps are optional or need another runtime, network access, authorization, or original input. [Agent Skills specification](https://agentskills.io/specification)

## Check the draft

- Test a representative natural-language request and an out-of-scope request. Confirm the user can distinguish the skill from a nearby workflow.
- Verify each source by commit and path. Use the catalogue source review for external pins and record the disposition for each imported source.
- If you execute the exercise, preserve its exact inputs, versions, native status and observed output. Record expected results as expectations until observed. Unavailable tools remain explicit in the report.
- Generate the catalogue from the authored files. Run its validation and export a copy to a fresh project. Where available, use the native discovery check to confirm the client reads the skill's name and description. Review generated changes and send the proposed addition through the repository's contribution process.

## When two names describe one operation

Try the same real request against the proposed workflow and its nearest existing skill. If the input, action and success check are shared, add a route or reference module to the existing skill. An alias may help route common wording but should still select the same ID. Retain a second skill when it needs a distinct permission boundary, support matrix or acceptance record. Use the neighboring skill as a negative routing example.

## Test discovery in a fresh export

Use an empty destination and retain the installed skill's trigger description, entrypoint and linked reference listing. Try two task descriptions that differ in the requested output. “Explain why the Gaussian mean moves” should point to the existing lab. “Check whether an initial lesson fits a twenty-minute offline session” should point to learning-path selection. If the wording routes both tasks to one draft, revise the trigger before sharing it.
