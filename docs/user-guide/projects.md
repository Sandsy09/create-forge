# Choose a project type

`create-forge new` uses the engine by default. Pick an archetype, add
capabilities if you need them, and `update` works the same way afterward.
The direct Copier route (`--legacy`) remains available and fully
supported, unaffected by any of this.

| Archetype | Generated starting point | Template updates |
| --- | --- | --- |
| [Library](library.md) | Installable package, configurable packaging, Git hooks | `create-forge update` |
| [CLI Application](cli-application.md) | Typer command, `python -m` entry point, command tests | `create-forge update` |
| [Data Science](data-science.md) | Package, starter notebook, ignored working-data paths | `create-forge update` |
| [Streamlit](streamlit.md) | Package, Streamlit application entry point, a test that renders the starter page | `create-forge update` |
| [Batch Job](batch.md) | Package, job entry point (console script and `python -m`), tracked sample input, a test that runs the job | `create-forge update` |
| [Legacy Copier library](library.md#legacy-copier-library-legacy) | Installable package, shared checks, three packaging modes | `create-forge update` (Copier route) |

## FastAPI service

With a client that supports `forge-template>=0.8,<0.9`, choose **FastAPI
Service** interactively. This command generates a service with API docs disabled.

```bash
create-forge new "Weather API" --archetype fastapi --yes \
  --data license=mit --component-option fastapi.enable_docs=false
cd weather-api
uv run --locked poe check
uv run poe run
```

The local server answers `GET /health` at `http://127.0.0.1:8000/health`.
Generated API documentation is enabled by default. Run `create-forge doctor`
to see the provider range your installed client supports.

## What every archetype shares

Every archetype includes a `src/` package, `pyproject.toml`, `uv.lock`,
Ruff, mypy, pytest, and Poe tasks, plus README, contribution, and security
guidance. Each adds its own project structure on top.

`new` resolves the engine, renders the project, creates `uv.lock`, then
initialises Git, makes the initial commit, and — if a `.pre-commit-config.yaml`
was rendered — installs pre-commit hooks. The first `uv run --locked poe
check` installs remaining development dependencies and runs checks.

The Library archetype's packaging choice is a component option (see
below); CLI Application, Data Science, Streamlit, and Batch Job are currently
optionless beyond their capabilities.

## Add capabilities

| Capability | Useful when | Adds |
| --- | --- | --- |
| Jupyter | You explore a package or analyse data in notebooks | JupyterLab, a Python kernel, notebook checks and tasks |
| Scientific Python | Your project uses numerical or tabular analysis | NumPy, pandas, Matplotlib, scikit-learn, and an import test |

Either capability can accompany any archetype. Data Science requires
Jupyter; it is not added silently to non-interactive commands. Scientific
Python remains independently optional. Jupyter alone does not create a
starter notebook; Data Science supplies that file.

Choose one archetype interactively:

```bash
uvx create-forge new
```

The CLI offers the archetypes, capabilities, and platforms supplied by the
installed engine — run `create-forge list` to see the discovered catalogue.
`list --legacy` shows the separate, bundled Copier registry. The catalogue's
one platform, `github`, adds a GitHub repository, CI workflow, and
issue/pull-request templates; see [Add capabilities](capabilities.md) for how
to select it.

Non-interactive recipes explicitly choose a license with `--data license=mit`.
Replace it with `proprietary` or `apache-2.0` to match your project.
Under `--yes`, an omitted license answer is not filled in for you.

Follow the [capability recipes](capabilities.md) for explicit selections.
