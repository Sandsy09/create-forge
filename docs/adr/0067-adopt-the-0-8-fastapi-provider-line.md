# 67. Adopt the 0.8 FastAPI provider line

Date: 2026-12-09

## Status

Accepted. Implements [create-forge #274](https://github.com/Sandsy09/create-forge/issues/274).

## Context

[forge-template 0.8.0](https://pypi.org/project/forge-template/0.8.0/)
publishes the FastAPI Service archetype. Its provider contract declares a
Boolean `enable_docs` option with a default of `true`. The provider renders
the ASGI package, health endpoint, development run task, and tests.
The CLI already discovers archetypes and collects typed component options.

## Decision

Adopt `forge-template>=0.8,<0.9` and lock to the published `0.8.0`. Apply
that range to installed and isolated providers through the existing
compatibility check. Keep ProjectSpec protocol 1, manifest protocols 1–3,
and generation metadata version 1.

The shared archetype prompt offers FastAPI and uses the provider's option
description and default for the confirmation. Non-interactive callers can
set `--component-option fastapi.enable_docs=false`. Both forms write the
Boolean answer to ProjectSpec and leave selection, rendering, and
generated-route behavior to the provider.

## Consequences

The installed candidate lists FastAPI through its existing catalogue.
Tests exercise the interactive confirmation and install the candidate
wheel with the published provider to generate a service and run its checks.
A comparison with released create-forge 0.6.1 and its 0.7 provider verifies
the existing archetypes. Engines outside the 0.8 line fail compatibility
checks before generation.
