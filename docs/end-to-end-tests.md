# End-to-End Tests

This is the living contributor contract for how `create-forge` is tested as
users actually experience it. [ADR 0016](adr/0016-end-to-end-reference-client-tests.md)
records the decision this document keeps current.

## Status

Eight `e2e`-marked modules cover both generation paths, the installed
Data Science release-candidate boundary, the installed rollout regression
matrix, the installed cutover acceptance matrix, the installed Streamlit
boundary, the installed update-safety boundary, and the installed console
encoding boundary. `tests/test_e2e_generation.py`
runs the real `create-forge` console script against `forge-template`'s latest
released tag, then the generated project's own `uv run poe check` — the
Copier path (CF-07.06, [ADR 0016](adr/0016-end-to-end-reference-client-tests.md)).
`tests/test_e2e_engine_generation.py` does the same for the default engine
path (first reachable only via the hidden `--engine-preview` flag, now the
default since CF-18.01), against the real installed `forge-template>=0.8,<0.9`
engine (CF-08.04, [ADR 0020](adr/0020-engine-path-end-to-end-tests.md)), with
client-owned lock finalisation from
[ADR 0021](adr/0021-client-finalises-engine-lockfiles.md), which
had no coverage here until this range existed to install
([#9](https://github.com/Sandsy09/create-forge/issues/9),
[ADR 0018](adr/0018-pypi-distribution-and-the-first-engine-range.md)). It
covers every archetype the catalogue discovers; CF-13.05
([ADR 0030](adr/0030-data-science-preview-pipeline-validation.md)) added the
Data Science composition — `data-science` with its `jupyter` and
`scientific-python` capabilities — alongside `library` and `cli`.
CF-14.02 ([ADR 0032](adr/0032-validate-installed-data-science-generation.md))
adds `tests/test_e2e_installed_data_science.py`: it builds and installs the
create-forge `0.3.0` candidate wheel with the published `forge-template 0.4.1`
engine, then validates both accepted Data Science compositions. CF-14.03
([ADR 0033](adr/0033-complete-rollout-regression-validation.md)) adds
`tests/test_e2e_installed_rollout.py`, which reuses that wheel for everything
CF-14.02 left out: the Library and CLI Application engine paths, the default
Copier path in a wheel with no engine installed, a real out-of-range engine,
and the full selection / option / destination / lock / cleanup failure matrix.
CF-18.05 ([ADR 0047](adr/0047-legacy-copier-retention-and-preview-transition.md))
adds `tests/test_e2e_installed_cutover.py` for the retained legacy Copier
route and the rejected preview-project transition; CF-18.06
([ADR 0048](adr/0048-installed-cutover-acceptance-evidence.md)) extends it to
the rest of the installed cutover acceptance matrix. CF-21.02
([ADR 0051](adr/0051-validate-installed-streamlit-generation.md)) adds
`tests/test_e2e_installed_streamlit.py`, which reuses the same wheel to validate
the four accepted Streamlit compositions and their failure cases. CF-23.02
([ADR 0057](adr/0057-prove-the-installed-console-under-non-utf8-windows-settings.md))
adds `tests/test_e2e_installed_encoding.py`, which reuses the same wheel to
prove the installed console under a verified non-UTF-8 Windows setting. See
[the engine path](#the-engine-path),
[the installed Data Science path](#the-installed-data-science-path),
[the installed rollout path](#the-installed-rollout-path),
[the installed cutover path](#the-installed-cutover-path),
[the installed Streamlit path](#the-installed-streamlit-path), and
[the installed console encoding path](#the-installed-console-encoding-path)
below.

## The three-tier test split

| Tier | Marker | What it owns | Cost |
| --- | --- | --- | --- |
| Fast | *(none)* | Resolved values and in-memory behaviour — `ScaffoldRequest` construction, staging/finalisation bytes, prompt flow, registry validation. No network, no subprocess beyond what a test fakes. | Seconds; runs on every `poe check`. |
| Network | `network` | `forge-template`'s `copier.yml` matches `templates.toml` (the drift guard, invariant 1 in `CLAUDE.md`); a real `update()` between two released tags. Clones a repository or drives Copier's Python API in-process. | Seconds to low tens of seconds. |
| End-to-end | `e2e` | The real console script for both generation paths, installed-candidate Data Science validation, and each generated project's own checks. | Minutes rather than seconds. The existing engine suite's happy path needs no network; the installed-candidate suite resolves the reviewed engine from PyPI, restores scientific-Python and Jupyter dependency trees, and executes live notebooks across the Python handoff matrix; CF-14.03's rollout suite adds three more installed environments and an engine-less Copier generation on top. The CI job's budget is 60 minutes. |

`poe test` (the fast suite `uv run poe check` runs) excludes both `network`
and `e2e`: `pytest -m 'not network and not e2e'`. `uv run pytest -m network`
and `uv run poe test:e2e` run each tier standalone. `pytest -m network` and
`-m e2e` are equivalent to the poe tasks and useful for a single focused run.

## Linux CI lanes

The Linux workflow checks one wheel and uploads it for both end-to-end jobs.
Each job downloads that run's wheel and passes its path through
`CREATE_FORGE_CANDIDATE_WHEEL`. The wheel and end-to-end jobs can start
independently of lint. All are required by protected Linux CI.

One job runs the default-engine generation and installed Streamlit modules.
The second uses the same file list as exclusions and runs every other
`e2e` case, including cases in new modules. The full marker still runs
through `uv run poe test:e2e` locally. The protected workflow and the canary
use the same split on each of their triggers.

## The Copier path

`tests/test_e2e_generation.py`'s session-scoped fixture scaffolds exactly one
real project through `new --legacy` (the direct-Copier route since ADR 0040 /
CF-18.01 made the engine the default) — every test in the module asserts
against that one result rather than paying for its own clone:

- **The command succeeds** against a real, unmocked destination.
- **The generated tree has the expected shape**, including `.git/` and
  `uv.lock` — proof `copier.yml`'s `_tasks` actually ran, not just Copier's
  own file rendering.
- **The answers round-trip.** `test_drift.py` proves every registry prompt
  key exists in `copier.yml`; this proves the *values* passed on the command
  line land unchanged in `.copier-answers.yml`, catching invariant 1's silent
  failure mode (an unrecognised `data` key vanishes with no error) from the
  user's own side, not just the schema side.
- **The generated project passes its own canonical check** —
  `uv run poe check` inside it, exit `0`.
- **A non-empty destination is refused** by the real binary, with nothing
  written — cheap, since `staging.ensure_available` fails before any clone.

Deliberately not proven here: **answer-combination coverage**
(`forge-template` owns that via its own `poe combos` — see
`docs/cross-repository-workflow.md`; one representative answer set is in
scope, a matrix would duplicate a responsibility CF-07.06's own issue text
assigns elsewhere) and **Windows** (the e2e CI job runs on the pinned Ubuntu
baseline, `docs/ci-runner-baseline.md`, only; the existing `windows` CI job covers the fast suite on Windows, and
running the full e2e suite there is a manual step before a PR touching
`cli.py`, `runner.py`, or `staging.py`).

## The engine path

`tests/test_e2e_engine_generation.py` covers the default `new` path (no flag
needed since ADR 0040 / CF-18.01; reachable only via the hidden
`--engine-preview` flag before that) against the real installed
`forge-template>=0.8,<0.9` engine (CF-08.04,
[ADR 0020](adr/0020-engine-path-end-to-end-tests.md); range moved by
[ADR 0026](adr/0026-adopt-the-0-4-engine-compatibility-line.md), then by
[ADR 0031](adr/0031-adopt-the-reviewed-forge-template-0-4-1-release.md), then
to the cutover release by
[ADR 0042](adr/0042-engine-cutover-acceptance-and-support-policy.md), then to
the Streamlit provider release by
[ADR 0050](adr/0050-adopt-the-0-6-streamlit-provider-line.md)). It
differs from the Copier suite in ways worth being explicit about:

- **No `_tasks` run.** The engine path creates `uv.lock` as a client
  finalisation artefact before the atomic rename, then proves it with
  `uv lock --check` and `uv run --locked poe check`. It still creates no
  `.git`, `.venv`, hooks, or pre-commit installation. The suite asserts those
  boundaries explicitly rather than leaving them implicit.
- **The happy path needs no network.** `forge-template` is a required,
  installed package resolved once whenever `uv sync` runs, not a template
  cloned per test session — generating through it is as deterministic as any
  other in-process call.
- **Every discovered archetype is covered**, each with a current lock and a
  full `uv run --locked poe check`, parametrised over an `_ARCHETYPES` module
  constant. `library` and `cli` are equally production since
  `forge-template 0.3.0`, and the suite proves `cli`'s console-script entry
  point derives from `ProjectSpec.project.repository_name` — the end-to-end
  counterpart to CF-08.03's in-memory proof
  ([ADR 0019](adr/0019-cli-archetype-parity-review.md)). CF-13.05
  ([ADR 0030](adr/0030-data-science-preview-pipeline-validation.md)) added
  `data-science`, generated with its `jupyter` and `scientific-python`
  capabilities (an `_EXTRA_ARGS` entry supplies the flags), so its own
  `notebook:check` runs as part of the generated project's `poe check`. The
  fast-suite composition proofs live in
  [`tests/test_data_science_pipeline.py`](../tests/test_data_science_pipeline.py)
  and are mapped to the epic acceptance checklist by the canonical
  [Data Science preview-pipeline validation](data-science-preview-validation.md)
  record.
- **The compatibility-boundary proof uses two real isolated venvs, not a
  monkeypatched `EngineInfo`.** `test_an_out_of_range_engine_is_rejected_before_any_write`
  installs this checkout normally, then force-reinstalls `forge-template`
  from git tag `v0.3.0` — a real release genuinely below
  `compat.SUPPORTED_ENGINE_RANGE`'s lower bound, and one that stays out of
  bounds however far that bound is raised ([ADR 0020](adr/0020-engine-path-end-to-end-tests.md)
  pre-authorised this) — and asserts exit status `3` with nothing written.
  `test_a_broken_install_with_no_engine_is_rejected_before_any_write` installs
  this checkout, then uninstalls `forge-template` (the only way to reach a
  missing engine now that ADR 0040 / CF-18.01 made it a required dependency —
  a single conflicting-pin install would fail the resolver outright) and
  asserts exit status `3` with nothing written; it needs no network at all,
  unlike the out-of-range test above, which needs GitHub reachable to fetch
  the `v0.3.0` tag and so skips (not fails) when it is not.

## The installed Data Science path

`tests/test_e2e_installed_data_science.py` closes the installed-distribution
gap left deliberately by CF-13.05 and the provider's release audit. It builds
a fresh create-forge candidate wheel, installs it into a temporary Python 3.13
environment — `forge-template` resolves alongside it automatically as a
required dependency (ADR 0040 / CF-18.01), pinned to exactly the published
`forge-template 0.8.0` — and uses that environment's console script and `uv`
executable throughout.

Both accepted Data Science compositions generate twice. Every rendered file
is matched byte-for-byte to the installed pipeline's Foundation/component
ownership plan, every selected component contributes, and the two complete
trees — including client-owned `uv.lock` — are byte-identical. Each project
then restores from the lock, passes its own canonical check and explicit
notebook execution, builds a wheel and sdist with no ignored working-tree
payload, and installs independently with neither Forge distribution present.
The full Scientific Python composition also runs its generated smoke test and
repeats the locked check/notebook path at Python 3.11 and 3.14.

The canonical
[installed Data Science validation](installed-data-science-validation.md)
record maps every #112 acceptance criterion to a named test. This suite does
not replace or broaden the existing Library, CLI Application, Copier, or
failure-path suites — [the installed rollout path](#the-installed-rollout-path)
below covers those at the same boundary.

## The installed rollout path

`tests/test_e2e_installed_rollout.py` (CF-14.03,
[ADR 0033](adr/0033-complete-rollout-regression-validation.md)) closes the
regression and failure matrix CF-14.02 deliberately deferred. It reuses
`tests/conftest.py`'s session `candidate_wheel` — one `uv build` shared with
the Data Science suite — and installs it three ways: with the `legacy` extra
and `forge-template 0.8.0` pinned alongside it, with the `legacy` extra but
`forge-template` uninstalled afterward, and with a real `forge-template 0.3.2`
from PyPI forced in afterward that sits permanently below
`compat.SUPPORTED_ENGINE_RANGE` (ADR 0040 / CF-18.01 made `forge-template` a
required dependency, so a plain install always resolves a compatible engine
now — both broken states are reached by breaking a normal install
afterward, not by omitting an extra).

- **Library and CLI Application generate through the installed engine console**
  — project shape, a current lock, every rendered byte matched to the
  installed pipeline's own Foundation/component ownership plan, no Forge
  distribution anywhere, the `cli` console-script name, and
  `uv run --locked poe check`. The same environment's `--legacy` route is
  exercised too, since both routes now share one install.
- **The `--legacy` Copier path runs from a wheel with no engine installed** —
  one real generation with `_tasks`, `.copier-answers.yml` round-tripping
  every answer, `.git` and `uv.lock`, and `uv run poe check`. `--version`,
  `list --legacy` (proving the bundled `templates.toml` shipped),
  `doctor --json`, and the default `new` path's exit-`3` rejection with no
  engine installed are checked in the same environment.
- **The compatibility boundary uses the real out-of-range install** —
  `new --archetype library` exits `3` naming both `0.3.2` and the supported
  range, with nothing written; `doctor --json` reports the out-of-range
  package without crashing (a too-old `EngineInfo` is missing newer
  attributes like `metadata_version`, so the negotiation check catches that
  and reports one failed row rather than propagating the exception).
- **The failure matrix runs through the installed console**, parametrised:
  every documented exit status (`docs/cli-conventions.md`'s table), an
  actionable message, the destination absent or byte-identical, and no
  surviving `.create-forge-*` staging sibling. One case exercises a real
  emptied-`PATH` lock failure — `staging.staged()`'s cleanup for real, not a
  faked `create_uv_lock`.

The canonical
[rollout regression and failure validation](rollout-regression-validation.md)
record maps every #113 acceptance criterion, and the epic criteria it
discharges, to a named test.

## The installed cutover path

`tests/test_e2e_installed_cutover.py` (CF-18.05, extended by CF-18.06,
[ADR 0047](adr/0047-legacy-copier-retention-and-preview-transition.md) /
[ADR 0048](adr/0048-installed-cutover-acceptance-evidence.md)) proves the
installed cutover acceptance matrix's own rows: the retained legacy Copier
route and rejected pre-cutover `--engine-preview` transition (CF-18.05), then
the four contractual install modes, the cutover-specific slice of the
incompatible/invalid/failure/boundary matrix (the rest is
`tests/test_e2e_installed_rollout.py`'s, mapped rather than repeated), and
the documented recipes exercised through the installed console (CF-18.06).
It reuses `tests/installed_client.py`'s `build_client` plus two small local
helpers for `uvx --from <wheel>` and `uv tool install <wheel>` — shapes
`build_client` does not express, kept local since only this suite needs
them.

The canonical
[engine-default cutover installed validation](engine-cutover-validation.md)
record maps every CF-18.06 acceptance criterion, including rows the rollout
suite's own pre-existing coverage discharges, to a named test.

## The installed Streamlit path

`tests/test_e2e_installed_streamlit.py` (CF-21.02,
[ADR 0051](adr/0051-validate-installed-streamlit-generation.md)) reuses
`tests/installed_client.py` and the session `installed_client` fixture --
the candidate wheel with exactly the published `forge-template 0.8.0` -- and
proves only what the client owns: the four accepted Streamlit compositions each
generate twice with byte-identical output including the client-finalised lock,
match the installed pipeline's own ownership plan, restore from the committed
lock, and pass the generated project's `poe check` and its `tests/test_app.py`
smoke under the provider's 600-second bound (the full composition again at
Python 3.11 and 3.14); a real previous-line `forge-template 0.5.0` is rejected
at exit `3`; the provider's rejection matrix, a non-empty destination, and a
real lock failure each leave nothing behind; and the recipes in
`docs/user-guide/streamlit.md` run verbatim through the installed console.
Wheel and sdist contents, the `run` task, secret handling, and the listen guard
are provider-owned and deliberately not re-audited here.

The canonical
[installed Streamlit validation](installed-streamlit-validation.md) record maps
every CF-21.02 acceptance criterion to a named test.

## The installed batch path

`tests/test_e2e_installed_batch.py` (CF-29.02,
[ADR 0062](adr/0062-validate-batch-through-the-installed-candidate.md)) reuses
`tests/installed_client.py` and the session `installed_client` fixture -- the
candidate wheel with exactly the published `forge-template 0.8.0` -- and proves
only what the client owns: the provider's four accepted batch compositions each
generate twice with byte-identical output including the client-finalised lock,
match the installed pipeline's own ownership plan, restore from the committed
lock, and pass the generated project's `poe check` and its `tests/test_job.py`
smoke under the provider's 600-second bound (the full composition again at
Python 3.11 and 3.14); the example job then runs through both its console script
and `python -m`; an older `forge-template 0.6.0` is rejected at exit
`3` by `new` and at exit `1` by `doctor`; the provider's rejection matrix, a
non-empty destination, a real lock failure and `--legacy --archetype batch` each
leave nothing behind; and the recipes in `docs/user-guide/batch.md` run verbatim
through the installed console, including the terminating `run` task. The job's
transformation, idempotency and fail-fast contract, and the wheel and sdist
contents, are provider-owned and deliberately not re-audited here.

The same issue's second pull request adds the cross-cutting evidence around that
suite, each piece in the module that already owns its mechanism:
`test_install_modes_select_batch_generically` and the two `--engine-source` cases
(the immutable public `v0.8.0` tag generates, `v0.7.0` exits `3`) in
`tests/test_e2e_installed_cutover.py`;
`test_batch_generation_and_job_survive_every_lane` in
`tests/test_e2e_installed_encoding.py`; the `test_batch_*` update cases in
`tests/test_e2e_installed_update_safety.py`; and
`tests/test_e2e_installed_cross_line.py`, which now includes Batch among the
shared selections across the 0.7 and 0.8 provider lines. The Windows job names
an "Installed batch tests" step
(the `alone` composition plus the fast tests), and
`tests/test_installed_batch_evidence.py` fails the fast suite if it is dropped.

The canonical
[installed batch validation](installed-batch-validation.md) record maps every
CF-29.02 acceptance criterion to a named test.

## The installed FastAPI path

`tests/test_fastapi_adoption.py` answers the interactive questions through
Questionary and checks the Boolean value in ProjectSpec.
`tests/test_e2e_installed_fastapi.py` discovers the archetype through the
installed console's `list --json`, runs `new` with API documentation disabled,
and runs the generated project's locked checks. The generated tests exercise
`/health` and the three disabled documentation routes.

`tests/test_e2e_installed_cross_line.py` compares the five shared archetypes
with released `create-forge 0.6.1` on its 0.7 provider. It compares rendered
bytes and generation metadata after normalising the provider version.

## The installed update-safety path

`tests/test_e2e_installed_update_safety.py` (CF-22.03,
[ADR 0054](adr/0054-verify-installed-update-safety-on-the-release-candidate.md))
reuses the same candidate wheel and the published `forge-template 0.8.0` to
prove CF-22.01's containment and CF-22.02's recovery through the installed
console rather than through `create_forge.update`'s own functions. One project
is generated by the console and copied per scenario, beside an outside directory
holding a sentinel file no update may touch. The suite covers the normal route
(a no-op update, a committed local edit preserved, `--dry-run`); the degraded
route with a real changed, removed and added target staged by the real `git add
-A`; `--dry-run` on both routes leaving the tree, index and status
byte-identical; containment refusals (a recorded target outside the project, a
recorded Git-hook target, an invalid late target beside a valid changed one, a
symlinked parent), each with the sentinel unchanged and nothing changed; and
both Git recovery states — a completed staged update and an interrupted one —
recovered by the commands the console *prints*, pasted from outside the
repository, plus a dirty tree refused with no command offered.

The console cannot produce a changed update offline on its own (with the
recorded provider equal to the installed one every target classifies
`unchanged`) and a subprocess offers no failure injection, so the suite edits
the recorded per-target digests in the committed `.forge/generation.json` to
make `update --degraded` see a pristine, changed, removed and added target, and
uses a pre-existing `.git/index.lock` to make the real `git add -A` fail. It
runs in the Linux lifecycle and compatibility lane and on Windows in
`e2e-windows`, which names it
explicitly because that job's test list is hand-picked; the symlinked-parent
case is POSIX-only. Not covered installed: the normal route's real three-way
merge (`tests/test_update_engine.py` proves it) and renames
([#209](https://github.com/Sandsy09/create-forge/issues/209)). CF-29.02 extends
the suite with batch cases (a no-op update, a preserved local `job.py` edit and
git-ignored output, `--dry-run`, and a changed degraded target); batch's real
merge waits for a batch change in an `0.7.x` patch, since `0.7.0` is its first
render.

The canonical [update-safety validation](update-safety-validation.md) record
maps every CF-22.03 acceptance criterion to a named test, and binds the evidence
to the candidate with `uv run poe evidence:candidate`.

## The installed console encoding path

`tests/test_e2e_installed_encoding.py` (CF-23.02,
[ADR 0057](adr/0057-prove-the-installed-console-under-non-utf8-windows-settings.md))
reuses the same candidate wheel, at the interpreter `CREATE_FORGE_E2E_PYTHON`
names, to prove the installed console under a *verified* non-UTF-8 Windows
setting -- `tests/encoding_lanes.py`'s `ambient`/`utf8-off`/`utf8-on` lanes,
each checked against a probe rather than assumed. Non-ASCII generation,
`doctor`, and `update`; a real, not-injected non-ASCII `git` identity; invalid
diagnostic bytes from a real `git`/`uv` fault-injection shim
(`tests/fake_tools.py`); the engine-source worker's strict protocol rejecting a
corrupted response from a hand-built `forge_template` look-alike, for each of
the four ways it can be malformed; a real failing `git commit` and a real
engine-source connection failure, both showing only the fixed message. It runs
on Windows in a dedicated CI job at the supported Python window's edges plus
the default (3.11/3.13/3.14), and in the Linux lifecycle and compatibility lane
as a UTF-8 control, where the two Windows-only lanes skip.

The canonical
[installed encoding validation](installed-encoding-validation.md) record maps
every acceptance criterion to a named test, and records the two correctness
fixes this issue found (a console crash on a path outside its codepage, and an
`--engine-source` provisioning failure that escaped as a raw traceback) and the
disposition of five previously reported failures.

## How the harness decodes child output

Every capturing subprocess call in the test suite decodes with an encoding it
names (CF-23.01, [ADR 0055](adr/0055-capture-subprocess-output-as-bytes-and-decode-by-rule.md),
[subprocess output contract](subprocess-output.md)). `tests/process.py::run_text`,
which `installed_client.run`, `legacy_template.git` and the e2e modules use,
captures bytes and decodes them as UTF-8 with replacement, so a decode can never
raise and leave `stdout`/`stderr` as `None`, which is what `text=True` did under
a non-UTF-8 Windows console. Children disagree about encodings — `git` and `uv`
write UTF-8, a Python child writes the locale's — so a test that deliberately
runs a child under a non-UTF-8 setting passes `encoding=` for what that child
writes. `tests/test_subprocess_policy.py` fails any other text-mode capture that
does not name its encoding. `PYTHONUTF8=1` is not part of the harness and is not
needed for correctness.

## Running it

```bash
uv run poe test:e2e     # equivalent: uv run pytest -m e2e
```

`tests/test_e2e_engine_generation.py` skips itself entirely when the
`engine` extra is not installed (`uv sync` without `--all-extras`); its two
negative tests, and the whole of `tests/test_e2e_generation.py`, skip (do not
fail) when GitHub is unreachable, the same way `test_drift.py` and
`test_update_network.py` do. Determinism holds within a run for every session
fixture, but the Copier suite resolves `forge-template`'s *latest* released
tag rather than a pin, the same deliberate exposure `test_drift.py` accepts:
it tests what a real `uvx create-forge new` gives a user today, and the
Monday cron surfaces template breakage independent of any push to this
repository.

The installed Data Science and rollout suites do not import the engine from the
parent test environment and do not skip an unavailable published package:
resolving the reviewed PyPI release (and, for the rollout suite, the
deliberately out-of-range `forge-template 0.3.2`) is part of the proof. All of
their candidate builds, environments, projects, and artefacts live in
context-managed temporary roots that clean up for both successful and failing
tests. The rollout suite's engine-less Copier generation still needs GitHub, so
it skips rather than fails when GitHub is unreachable.

## Executable examples

- [`tests/test_e2e_generation.py`](../tests/test_e2e_generation.py) — the
  Copier-path suite.
- [`tests/test_e2e_engine_generation.py`](../tests/test_e2e_engine_generation.py) —
  the engine-path suite, parametrised over every discovered archetype.
- [`tests/test_e2e_installed_data_science.py`](../tests/test_e2e_installed_data_science.py) —
  CF-14.02's candidate-wheel suite for both accepted Data Science compositions,
  deterministic locks, the Python handoff matrix, built artefacts, and
  Forge-free isolated installs.
- [`tests/test_e2e_installed_rollout.py`](../tests/test_e2e_installed_rollout.py) —
  CF-14.03's candidate-wheel suite for the Library / CLI Application engine
  paths, the engine-less default Copier path, the real out-of-range engine,
  and the parametrised selection / option / destination / lock / cleanup
  failure matrix.
- [`tests/installed_client.py`](../tests/installed_client.py) — the shared
  harness: the wheel build, the `build_client` environment context manager,
  and the installed-pipeline ownership probe both installed suites use.
- [`tests/test_data_science_pipeline.py`](../tests/test_data_science_pipeline.py) —
  CF-13.05's fast-suite composition proofs against the real installed engine:
  component-owner attribution, the optional-capability render differential,
  the `spec.components` round-trip, staging/lock/finalisation, five
  no-partial-project failure cases, dry-run, and interactive
  required-capability pre-locking.
- [`tests/conftest.py`](../tests/conftest.py) — the `create_forge_command`
  and `e2e_child_env` fixtures both suites share.
- [`tests/commands/test_new_copier_route.py`](../tests/commands/test_new_copier_route.py) —
  `test_new_rejects_a_non_empty_destination_before_copier`,
  `test_new_removes_a_destination_it_created_on_failure`, and
  `test_new_leaves_a_pre_existing_destination_untouched_on_failure` prove the
  same conflict/cleanup behaviour at the CLI layer, with only `runner.run_copy`
  faked, for a cost this fast suite can afford on every run.
  [`tests/commands/test_new_engine_route.py`](../tests/commands/test_new_engine_route.py) —
  `test_new_exits_3_on_incompatible_engine` and
  `test_new_fails_closed_when_the_engine_cannot_be_imported` prove the engine
  path's equivalent boundaries the same cheap way.
- [`tests/test_e2e_installed_cutover.py`](../tests/test_e2e_installed_cutover.py) —
  CF-18.05's retained legacy Copier route and rejected preview-project
  transition, extended by CF-18.06's install-mode, cutover-specific
  failure/boundary, and documented-recipe evidence.
- [`.github/workflows/linux-checks.yml`](../.github/workflows/linux-checks.yml)
  defines the Linux end-to-end matrix and its separate network job.
  [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)'s `e2e-windows` job
  runs the installed cutover suite's install-mode and legacy cases on
  `windows-latest` (CF-18.06).

When end-to-end behaviour or its CI placement changes, update this contract
and its executable examples in the same pull request.
