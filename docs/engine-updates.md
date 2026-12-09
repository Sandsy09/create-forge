# Template-Engine Dependency Update Policy

This is the living contributor contract for how `create-forge` adopts updates
to its **compatibility-line dependency** — the one dependency whose version
range defines a supported integration line with `forge-template`.
[ADR 0010](adr/0010-public-engine-integration-contract.md) chose bounded
package ranges; [ADR 0011](adr/0011-engine-source-and-version-resolution.md)
defined how that dependency is resolved; [ADR 0012](adr/0012-engine-dependency-update-policy.md)
records the decision this document keeps current: how a compatible update is
adopted, how a breaking line is crossed, and what automated tooling may never
do on its own. Like [`docs/engine-resolution.md`](engine-resolution.md), the
*rules* below are the contract — today's mechanisms will change as the
engine cutover approaches.

## Status

`forge-template` is a real, released, installable dependency -- required
since CF-18.01 ([ADR 0040](adr/0040-engine-default-selection-and-source-resolution.md),
[ADR 0042](adr/0042-engine-cutover-acceptance-and-support-policy.md)),
previously the optional `engine` extra (#9,
[ADR 0018](adr/0018-pypi-distribution-and-the-first-engine-range.md)) reachable
only via the hidden `new --engine-preview` flag -- and now the default `new`
path. Its range has crossed three compatibility lines since it was assigned:
[ADR 0026](adr/0026-adopt-the-0-4-engine-compatibility-line.md) moved it from
`>=0.3.1,<0.4` to `>=0.4,<0.5` following the procedure below; CF-14.01
([ADR 0031](adr/0031-adopt-the-reviewed-forge-template-0-4-1-release.md))
adopted the reviewed `0.4.1` patch by raising the lower bound to
`>=0.4.1,<0.5`; CF-18.01 then adopted the reviewed engine-default cutover
release, moving it to `>=0.5,<0.6`; and CF-21.01
([ADR 0050](adr/0050-adopt-the-0-6-streamlit-provider-line.md)) adopted the
reviewed `0.6.0` Streamlit provider release, moving it to `>=0.6,<0.7`
(released as `create-forge 0.5.0` by CF-21.03, [ADR 0056](adr/0056-publish-create-forge-0-5-0.md);
`create-forge 0.4.0` keeps declaring `>=0.5,<0.6`); and CF-29.01
([ADR 0061](adr/0061-adopt-the-0-7-batch-provider-line.md)) adopted the
reviewed `0.7.0` batch provider release, moving it to `>=0.7,<0.8` (released as
`create-forge 0.6.0` by CF-29.03, [ADR 0064](adr/0064-publish-create-forge-0-6-0.md);
`create-forge 0.5.0` keeps declaring `>=0.6,<0.7`). `copier`
is now the compatibility-line dependency for the `--legacy` path instead,
behind its own optional extra. **Two**
compatibility-line dependencies exist simultaneously, each governing its
own path.

## What the compatibility line is

| create-forge line | Compatibility-line dependency | Declared range | Status |
| --- | --- | --- | --- |
| v0.7.x default `new` (required) | `forge-template` | `>=0.8,<0.9` | FastAPI release candidate (ADRs 0067 and 0068) |
| v0.6.x default `new` (required) | `forge-template` | `>=0.7,<0.8` | Published Batch client line (ADR 0064) |
| v0.5.x default `new` (required) | `forge-template` | `>=0.6,<0.7` | Superseded by v0.6.x (ADR 0064); the Streamlit client release, adopting the `0.6` provider line (ADR 0050, CF-21.01), published as `create-forge 0.5.0` (ADR 0056, CF-21.03) |
| v0.4.x default `new` (required) | `forge-template` | `>=0.5,<0.6` | Superseded by v0.5.x (ADR 0056); the engine-default cutover release, published as `create-forge 0.4.0` (ADR 0042, CF-18.01; ADR 0049, CF-18.07) |
| v0.3.x default `new` | `copier` | `>=9.16,<10` | Now the `--legacy` route's dependency, behind the optional `legacy` extra (floor raised to 9.15.2 by ADR 0038, then to 9.16 by ADR 0039 on required-behaviour evidence) |
| v0.3.x `engine` extra (`--engine-preview`) | `forge-template` | `>=0.4.1,<0.5` | Superseded by v0.4.x (ADR 0042) |
| v0.2.x `engine` extra (`--engine-preview`) | `forge-template` | `>=0.3.1,<0.4` | Superseded by v0.3.x (ADR 0018) |

Both rows are live at once: `forge-template` governs the default `new` path,
`copier` governs `--legacy`, and each has its own Dependabot gate below. The
engine cutover CF-18.01 implemented moved `forge-template` into
`[project.dependencies]` and `copier` into the optional `legacy` extra (both
keep their compatibility-line gates) — filed as
[CF-EPIC-18](https://github.com/Sandsy09/create-forge/issues/153),
[ADR 0040](adr/0040-engine-default-selection-and-source-resolution.md).
CF-16.03
([ADR 0042](adr/0042-engine-cutover-acceptance-and-support-policy.md),
canonical [engine-default cutover acceptance contract](engine-cutover-acceptance.md))
fixes that release as **`create-forge 0.4.0`**, adopting
`forge-template>=0.5,<0.6` — the same deliberate line crossing this document
governs, performed by
[CF-18.01](https://github.com/Sandsy09/create-forge/issues/158). CF-21.01
([ADR 0050](adr/0050-adopt-the-0-6-streamlit-provider-line.md)) crossed the
next line, to `>=0.6,<0.7`, the same way, and CF-29.01
([ADR 0061](adr/0061-adopt-the-0-7-batch-provider-line.md)) crossed the one
after, to `>=0.7,<0.8`.
[ADR 0067](adr/0067-adopt-the-0-8-fastapi-provider-line.md) adopts
`>=0.8,<0.9` from the published FastAPI release. `typer`, `questionary`,
`pydantic`, and `rich` remain ordinary dependencies: unbounded above, freely
updated by Dependabot, out of scope for everything below. `platformdirs`
([ADR 0039](adr/0039-copier-cache-diagnostics.md)) is likewise ordinary —
`runner.py` uses it to resolve Copier's cache directory by Copier's own rule —
but its floor is deliberately held at `>=4.3.6`, the exact bound Copier itself
declares, so the CI `floor` job resolves the version Copier's own floor would.

`uv` (on the `engine` extra, [ADR 0021](adr/0021-client-finalises-engine-lockfiles.md))
is a **bounded ordinary** dependency, a category
[ADR 0038](adr/0038-dependency-floor-review.md) introduced. It is not a
compatibility-line dependency — no integration contract turns on its version,
and `create-forge` calls only `uv lock`, stable across `0.12.x` — so Dependabot
freely proposes updates inside `<0.13`. But the `<0.13` bound is real: a
pre-1.0 minor is itself a line, so adopting `0.13` is a human decision that
moves the bound, not an automatic merge. It carries no Dependabot `ignore`
rule, deliberately — `<0.13` already fails the build if crossed, and an
`ignore` rule would hide that a new line exists.

## Adopting a compatible update

A release of the compatibility-line dependency inside its declared range is
an ordinary dependency bump, mergeable once the repository's required
`All checks passed` check is green. That check's `network` job is what makes
the bump trustworthy rather than merely passing: it runs
[`tests/test_drift.py`](../tests/test_drift.py) and
[`tests/test_update_network.py`](../tests/test_update_network.py) — a real
registry/`copier.yml` drift check and a real scaffold-then-update against
`forge-template`'s published tags. Once the engine exists, contract and
end-to-end tests exercising the exact supported package/protocol pair join
that job under the same rule: a compatibility-line PR is not mergeable on the
fast unit suite alone.

Adopting a compatible update never widens the declared bound. Widening the
bound is a line crossing, covered next.

CF-14.01 is the worked compatible-adoption example: provider review published
`0.4.1` without changing production source or protocols, so ADR 0031 raises
the lower bound from `>=0.4,<0.5` to `>=0.4.1,<0.5` while retaining the same
compatibility line and strict upper bound.

## Crossing a compatibility line

Automated tooling may propose updates *inside* the declared range only.
`.github/dependabot.yml`'s `uv` entry ignores `version-update:semver-major`
for `copier`, and, separately, both `version-update:semver-major` and
`version-update:semver-minor` for `forge-template` -- pre-1.0, a minor
version is itself a compatibility line, exactly the case ADR 0012 already
anticipated for whichever dependency occupied this role while still below
1.0. Crossing either line is a deliberate, human-authored pull request that
changes the declared bound, the code depending on it (`runner.py` for
`copier`; `src/create_forge/compat.py` for `forge-template`, and `engine.py`
only if the negotiation logic itself changes), and the documented
compatibility table in the same change.
[ADR 0026](adr/0026-adopt-the-0-4-engine-compatibility-line.md) is the
worked example: it moved `forge-template` from `>=0.3.1,<0.4` to
`>=0.4,<0.5` with no `engine.py` edit, because `0.4.0` preserved both
protocol tuples and every public signature.
[ADR 0050](adr/0050-adopt-the-0-6-streamlit-provider-line.md) then moved `forge-template` from `>=0.5,<0.6` to `>=0.6,<0.7` for the Streamlit
provider release, again with no `engine.py` edit, because `0.6.0` changed
neither protocol tuple nor the public facade -- its source diff over the
facade is empty.
[ADR 0061](adr/0061-adopt-the-0-7-batch-provider-line.md) repeats it for
`>=0.6,<0.7` to `>=0.7,<0.8` (the batch provider release): the facade diff is
empty again and no protocol tuple moved, though the provider's `engine.py` was
split into private modules behind that frozen facade. It also made `doctor`'s
`engine` row apply this range -- a pre-existing gap (it checked presence
only) that the provider's hand-off recorded.
[ADR 0067](adr/0067-adopt-the-0-8-fastapi-provider-line.md) crosses to
`>=0.8,<0.9` with the existing facade and protocols. Its tests cover the
FastAPI option flow and installed generation against the published provider.

Breaking changes then follow the sequence the
[integration contract](integration-contract.md#release-coordination) already
defines: release a new `forge-template` compatibility line, publish
compatibility and migration notes, prove ProjectSpec/discovery/rendering/
update paths against the exact pair, then release the adopting `create-forge`
line with matching bounds. This document does not restate that sequence in
full — it supplies the rule that keeps automation from bypassing its first
step.

## What automation may and may not do

| Surface | Automated by | Compatibility-line gate |
| --- | --- | --- |
| `github-actions` | Dependabot | None needed — not a compatibility-line dependency |
| `uv` (`pyproject.toml` / `uv.lock`) | Dependabot | separate `ignore` rules block a major bump on `copier` and a major-or-minor bump on `forge-template` (pre-1.0) |
| `.pre-commit-config.yaml` pinned hook revisions | Maintainers | Reviewed and updated manually; closed [issue #17](https://github.com/Sandsy09/create-forge/issues/17) records why Dependabot does not cover this file |

Pinned pre-commit hook revisions remain a manual maintenance surface.
Dependabot covers GitHub Actions and uv dependencies, but not
`.pre-commit-config.yaml`; closed issue #17 records that deliberate tooling
choice and its history. Hook updates are reviewed alongside the corresponding
development dependency when their behaviour must stay aligned.

## Reviewing a dependency floor

Everything above is about the *upper* bound — which new releases may be
adopted. The **lower** bound is a separate question with its own rule, set by
[ADR 0038](adr/0038-dependency-floor-review.md):

- A floor moves only on **advisory or required-behaviour evidence**. A newer
  release, or a Dependabot lockfile bump, is not evidence — the lock tracking
  `copier 9.18.2` is not a reason to advertise `>=9.18.2`.
- The `copier` floor is `>=9.16`. It clears every published GitHub advisory
  (five *safe*-template destination escapes `create-forge` is directly
  exposed to, fixed by `9.14.1`; the rest concern Copier's trust prefix, which
  `unsafe=True` means this client never relies on — [ADR 0038](adr/0038-dependency-floor-review.md)
  has the full reasoning). It was then raised from `9.15.2` to `9.16` because
  `9.16.0` is the first release with the git-mirror cache and
  `COPIER_CACHE_DIR` that `runner.py` models and `doctor` reports — a
  required-behaviour move, [ADR 0039](adr/0039-copier-cache-diagnostics.md).
- Re-verify the advisory claim before changing a bound, because it is only as
  good as the day it was last checked:

  ```bash
  gh api graphql -f query='{ securityVulnerabilities(first: 20, ecosystem: PIP, package: "copier") { nodes { advisory { ghsaId severity } vulnerableVersionRange firstPatchedVersion { identifier } } } }'
  ```

- The CI `floor` job is the standing proof the advertised floors still
  resolve and pass: it runs the fast suite under
  `uv sync --resolution lowest-direct`, so `>=9.16` and the `engine` extra's
  `forge-template` / `uv` floors are tested, not assumed.
- The [dependency audit](dependency-audit.md) (ADR 0059) is the standing
  advisory evidence for the *locked* graph, alongside the manual `copier`
  probe above. A `[runtime]`/`[legacy]` audit finding starts this floor
  review; per that contract's [lower-bound
  review](dependency-audit.md#lower-bound-review), fixing the lock
  (`uv lock --upgrade-package`) is never automatically a floor change on its
  own.

## Existing generated projects

A compatibility-line adoption, inside a line or crossing one, requires a
supported `create-forge update` path or an explicit, tested migration for
projects generated under the prior line.
[`tests/test_update_network.py`](../tests/test_update_network.py) is the
standing evidence for that path today: it scaffolds at `forge-template`'s
first tag and updates to its second, against the real registry. Dropping the
update path without a tested migration is not an acceptable adoption,
whether proposed by a human or by automation.

This rule binds the `--legacy` path, whose generated projects track a
`forge-template` Copier tag and update through `create-forge update --legacy`
(`runner.update`). The default engine `new` path has no equivalent obligation
yet: before CF-18.01 it was a hidden, dev-only `--engine-preview` flag that
had never been the default and wrote no engine answers file, so there were
no released engine-generated projects to migrate; CF-18.01 made it the
default `new` path, CF-18.03
([ADR 0045](adr/0045-engine-generation-lifecycle-and-staging-exclusions.md))
made it commit `.forge/generation.json`, and CF-18.04
([ADR 0046](adr/0046-engine-native-update-application.md)) has since made
`create-forge update` route to it. ADR
0026's move to the 0.4 line was therefore vacuously compliant here; the
engine-first cutover
([CF-EPIC-16](https://github.com/Sandsy09/create-forge/issues/152) /
[CF-EPIC-18](https://github.com/Sandsy09/create-forge/issues/153)) is what
gives the engine path its own update contract.
[ADR 0040](adr/0040-engine-default-selection-and-source-resolution.md) fixes
the selection and source-resolution half; CF-16.02
([ADR 0041](adr/0041-engine-project-lifecycle-and-update-dispatch.md),
canonical [engine project lifecycle contract](engine-project-lifecycle.md))
fixes the update half — `create-forge update` routes to an engine-native
Git-backed three-way merge when the project holds a committed
`.forge/generation.json`, to `copier update` when it holds only
`.copier-answers.yml`, and `update --legacy` forces the latter. Existing
direct-Copier projects keep exactly the route this section describes; the
engine-native route was decided by CF-16.02 and shipped by
[CF-18.04](https://github.com/Sandsy09/create-forge/issues/161)
([ADR 0046](adr/0046-engine-native-update-application.md)).

## Where the supported range is recorded

[`docs/integration-contract.md`](integration-contract.md)'s compatibility
table is the single canonical record of the accepted range and protocol
version. A release's own notes narrate a change; they are not a second
source of truth the table can drift from.

The engine-default cutover's own acceptance — the release that performs it
(`create-forge 0.4.0`), its cross-repository acceptance matrix and release
gates, its release-rollback rule, and the `create-forge 0.3.x` support and
deprecation windows — is recorded in the canonical
[engine-default cutover acceptance contract](engine-cutover-acceptance.md)
(CF-16.03, [ADR 0042](adr/0042-engine-cutover-acceptance-and-support-policy.md)).

## Executable examples

- [`tests/test_engine_contract.py`](../tests/test_engine_contract.py) —
  `test_compatibility_line_dependency_keeps_a_strict_upper_bound` and
  `test_automation_cannot_cross_the_copier_compatibility_line` characterize
  the `copier` gate; `test_forge_template_compatibility_line_keeps_a_strict_upper_bound`
  and `test_automation_cannot_cross_the_forge_template_compatibility_line`
  characterize the `forge-template` gate the same way, now that #9
  ([ADR 0018](adr/0018-pypi-distribution-and-the-first-engine-range.md)) has
  declared it. `test_copier_floor_clears_the_published_advisories` pins the
  `copier` *lower* bound at `>=9.16,<10` by exact string (ADR 0038, ADR 0039).
- `.github/workflows/ci.yml`'s `floor` job runs the fast suite under
  `uv --resolution lowest-direct`, so the advertised floors are exercised and
  not merely asserted. It feeds the protected `all-green` aggregate check.

When a change alters one of the rules above, update this document and its
characterization tests in the same pull request.
