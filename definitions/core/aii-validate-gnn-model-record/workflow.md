# Validate a GNN model record

Use GNN's JSON reader when an application needs the original model's identity, validation findings, or a typed extraction. Pin the reader and its dependency environment before generating a record. Record the source checkout commit independently for a source run. A wheel installed from an archive can report its distribution version with a null VCS commit. A VCS installation can report a commit when its distribution owns the module that executed.

## Procedure

1. Select an isolated checkout, wheel, or VCS installation. Record the actual interpreter and executable module location.
2. Collect a compliant, incomplete, and unreadable fixture. Preserve their raw JSON and exit outcomes, then apply the contract checks below.
3. Admit only an identity-matched record whose validated schema and declared extraction match the consumer’s requirements.

Check the advertised schema and digest, then inspect the independent parse, compliance and type-check flags before relying on extraction. Preserve the original axis declaration and the provenance fields your consumer uses.

## Decide what can enter a downstream pipeline

In the retained wheel check, the compliant fixture exits `0` and can be considered for typed extraction after its declared fields are validated. The readable incomplete fixture exits `1` and retains source identity and diagnostics. A missing path also exits `1` and returns `FileNotFoundError` without an input record.

Preserve stdout, the exit status and the observed schema or error type separately. Admit an extraction only after comparing the independent source digest, parse, compliance and type checks, and the fields the consumer needs. Preserve an advertised null reader commit for a wheel unless a separately verified install record establishes another identity.

## First check

Compare the compliant output with the incomplete and unreadable controls from the same installed reader. Return an exit, input identity and relevant flags for each. If a well-formed record points to a different source hash, keep the record for diagnosis and reject it for this consumer. A readable incomplete input and a missing file can share a nonzero exit while leaving different evidence.

## Choose a reference

- [Run the installed model-record reader](references/installed-reader.md). Open for the CLI, reference fixtures, and complete exit and error expectations.
