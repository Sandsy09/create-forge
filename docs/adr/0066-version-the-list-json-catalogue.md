# 66. Version the list JSON catalogue

## Status

Accepted

## Context

Scripts and editor integrations need the IDs exposed by `create-forge list`.
The terminal table can wrap text, and its presentation can change. The
engine and the legacy registry also expose different kinds of entries.
[Issue #273](https://github.com/Sandsy09/create-forge/issues/273)

## Decision

Add `list --json` for both routes. The version 1 document contains a numeric
`schema_version`, a `source` of `engine` or `legacy`, and a `components`
array. Each entry has an `id`, `kind`, `name` and `description`. Engine
records come from the existing discovery path and use its component kinds.
Legacy records come from the bundled registry and use kind `template`.

Print one JSON document on stdout on success. Keep failures on stderr
with the current exit codes. The terminal table remains the default.

## Consequences

Clients can read the version and route before consuming the records. Changing
the meaning or type of a field, or removing a field, requires a new schema
version. The detected catalogue can evolve as the provider ships components.
[Catalogue JSON schema](../cli-command-map.md#catalogue-json-schema)
