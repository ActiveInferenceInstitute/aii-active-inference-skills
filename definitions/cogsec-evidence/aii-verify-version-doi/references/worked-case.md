# Worked case for verify a release version doi

Use local synthetic metadata with the identifiers `version-record` and `concept-record`. The version record is published, has the intended version, and carries the digest of the supplied example.

A concept identifier or an unpublished record fails even when the title and attached bytes look right. These identifiers are fixture labels.

```pycon
>>> def verified(identifier, record, digest):
...     return (
...         identifier == record["version_id"]
...         and record["published"]
...         and record["version"] == "4.0"
...         and record["digest"] == digest
...     )
>>> record = {
...     "version_id": "version-record",
...     "concept_id": "concept-record",
...     "published": True,
...     "version": "4.0",
...     "digest": "fixture-digest",
... }
>>> verified("version-record", record, "fixture-digest")
True
>>> verified("concept-record", record, "fixture-digest")
False
>>> verified("version-record", {**record, "published": False}, "fixture-digest")
False

```

This is an original, synthetic exercise. The [pinned public entry point](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/blob/761c730cfb47d6cc0b775033f49716ba019447a8/docs/reference/release.md) supplies project context for the method. Execute a native path separately if a claim depends on that path.
