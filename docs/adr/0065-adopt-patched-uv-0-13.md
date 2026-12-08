# 65. Adopt the patched uv 0.13 line

## Status

Accepted

## Context

The dependency audit reports [GHSA-hq85-5cpj-mr62](https://github.com/advisories/GHSA-hq85-5cpj-mr62)
in the locked `uv 0.12.23`. Its bundled TLS trust store contains the affected
certificate authority. The client uses uv to resolve generated project
lockfiles and install providers into isolated environments. The first
patched release is `0.13.4`, outside the range set by
[ADR 0063](0063-raise-the-uv-floor-to-0-12-18.md).

## Decision

Declare `uv>=0.13.4,<0.14` as a runtime dependency and refresh the lockfile.
Supersede the version range in ADR 0063 and continue to review each new uv
minor line under [ADR 0038](0038-dependency-floor-review.md).

Use the dependency-floor job to check the minimum and the installed
generation and update suites to check lock creation and provider
installation. Check the built wheel's dependency metadata as well.

## Consequences

Installing the next client release upgrades a resolved uv older than
`0.13.4`. The client continues to use the same uv commands for lock
creation and provider installation. The separate audit scanner version is
managed under the [dependency audit contract](../dependency-audit.md#maintaining-the-pin).
