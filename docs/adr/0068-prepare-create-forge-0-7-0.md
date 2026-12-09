# 68. Prepare the create-forge 0.7.0 release

Date: 2026-12-09

## Status

Accepted for release preparation.

## Context

[ADR 0067](0067-adopt-the-0-8-fastapi-provider-line.md) adopted the published
`forge-template 0.8.0` provider. The client line tracks the provider's minor
compatibility boundary. The release also includes the versioned JSON
catalogue, the PATH-based uv check in `doctor`, and protected CI evidence
for publication.

## Decision

Prepare `create-forge 0.7.0` with integration line `v0.7.x-engine` and provider
range `forge-template>=0.8,<0.9`. Include FastAPI in the changelog. The original
adoption merge title falls outside the Conventional Commits parser used by
git-cliff, so the release PR uses a feature title that identifies FastAPI.

Review the version-bump PR and validate the exact merged commit through
protected CI. Record candidate evidence for that commit and review the
release dry run before any real dispatch. Verify the PyPI distributions
before advancing the public installation examples.

## Consequences

The installed candidate exposes FastAPI and its provider-defined docs option.
The release will pair the new client minor line with the published provider.
The candidate evidence identifies the tested wheel, source distribution,
provider artifacts, and update-safety sources.
