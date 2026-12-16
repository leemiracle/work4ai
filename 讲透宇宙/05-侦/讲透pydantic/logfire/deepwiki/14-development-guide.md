<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 14 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/help.md](docs/help.md)
- [docs/how-to-guides/detect-service-is-down.md](docs/how-to-guides/detect-service-is-down.md)
- [docs/how-to-guides/query-api.md](docs/how-to-guides/query-api.md)
- [docs/images/guide/link-to-github.gif](docs/images/guide/link-to-github.gif)
- [docs/release-notes.md](docs/release-notes.md)
- [docs/roadmap.md](docs/roadmap.md)
- [tests/test_db_api.py](tests/test_db_api.py)
- [tests/test_query_client.py](tests/test_query_client.py)

</details>



This document provides technical guidance for contributing to the Logfire SDK and documentation. It covers the CI/CD pipeline, local development workflow, release process, and documentation system. For information about testing utilities and fixtures, see [Testing Utilities](#13). For information about the overall architecture and how components fit together, see [Architecture Overview](#1.1).

## CI/CD Pipeline

The Logfire project uses GitHub Actions for continuous integration and deployment. The main workflow is defined in [.github/workflows/main.yml:1-370]() and orchestrates linting, testing, documentation building, coverage reporting, and releases.

### Workflow Overview

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["push to main"]
        PR["pull_request"]
        MergeGroup["merge_group"]
        Tag["tag: v*.*.*"]
    end

    subgraph "Parallel Jobs"
        Lint["lint job<br/>ruff + pyright + docs nav check"]
        MinimalInstall["minimal-install job<br/>Smoke tests for logfire-sdk & logfire meta-package"]
        EditorToolingInstall["editor-tooling-install job<br/>Test SDK with editor tooling"]
        UpgradeInstall["upgrade-install job<br/>Test upgrade from old versions"]
        Test["test job<br/>Matrix: Python 3.10-3.14<br/>Pydantic 2<br/>OTel 1"]
        Coverage["coverage job<br/>Combine + Upload<br/>Enforce 100%"]
        Pyodide["test-pyodide job<br/>Browser environment"]
    end

    subgraph "Release Job"
        VersionCheck["check-python-version<br/>Verify tag matches pyproject.toml"]
        Build["uv build --all<br/>Build wheels + sdist"]
        PyPI["PyPI Publish<br/>logfire + logfire-api"]
    end

    Push --> Lint
    Push --> MinimalInstall
    Push --> EditorToolingInstall
    Push --> UpgradeInstall
    Push --> Test
    PR --> Lint
    PR --> MinimalInstall
    PR --> EditorToolingInstall
    PR --> UpgradeInstall
    PR --> Test
    MergeGroup --> Lint
    MergeGroup --> MinimalInstall
    MergeGroup --> EditorToolingInstall
    MergeGroup --> UpgradeInstall
    MergeGroup --> Test
    Tag --> Lint
    Tag --> MinimalInstall
    Tag --> EditorToolingInstall
    Tag --> UpgradeInstall
    Tag --> Test

    Test --> Coverage

    Lint --> ReleaseTrigger
    MinimalInstall --> ReleaseTrigger
    EditorToolingInstall --> ReleaseTrigger
    UpgradeInstall --> ReleaseTrigger
    Coverage --> ReleaseTrigger
    Pyodide --> ReleaseTrigger

    ReleaseTrigger(Release Trigger)
    ReleaseTrigger -->|Tag + All Pass| VersionCheck
    VersionCheck --> Build
    Build --> PyPI
```
**Sources:** [.github/workflows/main.yml:1-191]()

### Test Matrix

The `test` job runs a comprehensive matrix of Python versions, Pydantic versions, and OpenTelemetry SDK versions to ensure broad compatibility:

| Dimension | Values | Notes |
|-----------|--------|-------|
| Python | 3.10, 3.11, 3.12, 3.13, 3.14 | All versions tested with latest Pydantic/OTel |
| Pydantic | 2 (latest), 2.4 | Python 3.12 also tests Pydantic 2.4 |
| OpenTelemetry | 1 (latest), 1.39 | Python 3.14 also tests OTel 1.39 |

The matrix configuration is defined at [.github/workflows/main.yml:164-174](). Each combination installs dependencies using `uv sync` and then overrides specific package versions. The `upgrade-install` job also tests various OS and installer combinations for upgrade scenarios [.github/workflows/main.yml:110-157]().

**Sources:** [.github/workflows/main.yml:110-174]()

### Coverage Requirements

The `test` job runs tests and the `coverage` job enforces 100% test coverage:

1.  **Collect Coverage Files**: Downloads coverage artifacts from all test matrix combinations.
2.  **Combine Coverage**: Merges coverage data from all test runs using `coverage combine`.
3.  **Upload to Codecov**: Sends combined coverage to Codecov for tracking.
4.  **Enforce 100%**: Fails if coverage drops below 100% using `coverage report --fail-under 100`.

The `coverage` job is configured in [.github/workflows/main.yml:300-320]().

**Sources:** [.github/workflows/main.yml:300-320]()

### Daily Dependency Testing

A separate workflow (`.github/workflows/daily_deps_test.yml`) runs daily at midnight UTC to test against:

-   **Pydantic `main` branch**: Tests against the development version of Pydantic to catch breaking changes early.
-   **Multiple Pydantic versions**: Tests 2.4 through 2.11 to ensure compatibility.
-   **Multiple OTel versions**: Tests 1.35, 1.36, 1.37 to ensure compatibility with newer OpenTelemetry versions.

The workflow uses `uv sync --upgrade` to pull the latest versions of all dependencies. If any tests fail, it sends a Slack notification to maintainers.

**Sources:** [.github/workflows/main.yml:1-370]()

### Lint and Typecheck Jobs

The `lint` job runs code quality checks:

-   **Ruff linting**: Checks code style and common errors using `make lint` ([.github/workflows/main.yml:40-42]()).
-   **Ruff formatting**: Verifies code is formatted correctly using `ruff format --check --diff` ([Makefile:25]()).
-   **Pyright**: Performs static type checking using `make typecheck` ([.github/workflows/main.yml:40-42]()).
-   **Docs Navigation Check**: Ensures documentation navigation links are valid using `pytest .github/workflows/scripts/test_docs_navigation_workflow.py` ([.github/workflows/main.yml:37]()).

**Sources:** [.github/workflows/main.yml:20-44](), [Makefile:22-29]()

### Pyodide Testing

The `test-pyodide` job verifies that Logfire works in browser environments:

1.  **Build Package**: Runs `uv build` to create distribution packages ([Makefile:51]()).
2.  **Run Tests**: Executes `make test-pyodide` which runs browser-based tests ([Makefile:55]()).

The `test-pyodide` job is defined in [.github/workflows/main.yml:322-335]().

**Sources:** [.github/workflows/main.yml:322-335](), [Makefile:49-52]()

## Local Development

Local development uses `uv` for fast package management and `make` for task automation.

### Development Environment Setup

```mermaid
graph LR
    subgraph "Initial Setup"
        UV["uv --version<br/>Check uv installed"]
        PreCommit["pre-commit -V<br/>Check pre-commit installed"]
    end

    subgraph "Installation"
        Sync["uv sync --frozen<br/>Install dependencies"]
        APIInstall["uv pip install -e logfire-api<br/>Install logfire-api editable"]
        Hooks["pre-commit install --install-hooks<br/>Install git hooks"]
    end

    subgraph "Development Tools"
        Format["make format<br/>ruff format + ruff check --fix"]
        Lint["make lint<br/>ruff check + format --check"]
        Typecheck["make typecheck<br/>pyright"]
        Test["make test<br/>uv run pytest"]
        GenerateStubs["make generate-stubs<br/>Generate stubs for logfire-api"]
    end

    UV --> Sync
    PreCommit --> Hooks
    Sync --> APIInstall
    APIInstall --> Format
    Format --> Lint
    Lint --> Typecheck
    Typecheck --> Test
    Test --> GenerateStubs
```
**Sources:** [Makefile:1-16]()

### Makefile Targets

The [Makefile:1-69]() provides convenient targets for common development tasks:

| Target | Command | Description |
|--------|---------|-------------|
| `install` | `make install` | Install package, dependencies, and pre-commit hooks |
| `format` | `make format` | Format code using `ruff format` and `ruff check --fix` |
| `lint` | `make lint` | Check code style using `ruff check` and `ruff format --check` |
| `typecheck` | `make typecheck` | Run static type checking using `pyright` |
| `test` | `make test` | Run tests using `pytest` |
| `test-update-examples` | `make test-update-examples` | Update examples in documentation |
| `generate-stubs` | `make generate-stubs` | Generate type stubs for `logfire-api` |
| `testcov` | `make testcov` | Run tests and generate an HTML coverage report |
| `test-pyodide` | `make test-pyodide` | Check Logfire runs with Pyodide |
| `docs` | `make docs` | Build documentation (handled by `pydantic/unified-docs`) |
| `docs-serve` | `make docs-serve` | Preview documentation with `pydantic/unified-docs` |
| `all` | `make all` | Run format, lint, and test |

**Sources:** [Makefile:1-69]()

### Using uv

The project uses [`uv`](https://docs.astral.sh/uv/) for fast, reliable package management:

-   **Install dependencies**: `uv sync --frozen` installs exact versions from `uv.lock` ([.github/workflows/main.yml:34]()).
-   **Run commands**: `uv run <command>` runs commands in the virtual environment ([Makefile:19]()).
-   **No-sync runs**: `uv run --no-sync <command>` skips dependency sync for faster execution ([Makefile:33]()).
-   **Add packages**: `uv add <package>` adds new dependencies.

The `.uv` Makefile target checks if `uv` is installed ([Makefile:3-5]()).

**Sources:** [Makefile:3-29](), [.github/workflows/main.yml:28-34]()

### Pre-commit Hooks

The project uses [pre-commit](https://pre-commit.com/) to run checks before commits:

-   **Installation**: `pre-commit install --install-hooks` installs hooks ([Makefile:15]()).
-   **Manual run**: `pre-commit run --all-files` runs all hooks manually.
-   **Configuration**: Pre-commit configuration is stored in [.pre-commit-config.yaml:1-37]().

The `.pre-commit` Makefile target verifies pre-commit is installed ([Makefile:7-9]()).

**Sources:** [Makefile:7-15](), [.pre-commit-config.yaml:1-37]()

### Running Tests

Tests are run using `pytest` with coverage tracking:

```bash
# Run tests
make test

# Generate HTML coverage report
make testcov
```

The test configuration uses:
-   **Parallel execution**: `-n logical --dist=loadgroup` runs tests in parallel grouped by module ([Makefile:33]()).
-   **Coverage tracking**: `coverage run -m pytest` tracks code coverage ([Makefile:49]()).

**Sources:** [Makefile:31-54]()

### Stub Generation for `logfire-api`

The `logfire-api` package is a no-op shim for libraries to depend on without a hard dependency on Logfire. Its `.pyi` stubs are autogenerated using the `generate-stubs` Makefile target ([Makefile:39-46]()):

1.  `uv run stubgen -p logfire --include-docstrings --no-analysis`: Generates stubs for the `logfire` package.
2.  `rsync -a out/logfire/ logfire-api/logfire_api/`: Copies generated stubs to the `logfire-api` directory.
3.  `rm -rf out`: Cleans up temporary files.
4.  `uv run pytest ./tests/test_logfire_api.py::test_override_init_pyi`: Runs tests to ensure the generated stubs are correct and `__init__.pyi` is properly overridden.

**Sources:** [Makefile:39-46](), [CLAUDE.md:101-104]()

## Release Process

Releases are automatically triggered when a tag matching `v*.*.*` is pushed to the repository. The release process is defined in [.github/workflows/main.yml:337-370]().

### Release Workflow

```mermaid
graph TB
    subgraph "Trigger"
        Tag["Git tag pushed<br/>refs/tags/v*.*.*"]
    end

    subgraph "Prerequisites"
        AllJobsPass["All CI jobs pass<br/>lint, minimal-install, editor-tooling-install, upgrade-install, test, coverage, pyodide"]
    end

    subgraph "Release Steps"
        Checkout["Checkout code<br/>actions/checkout@v6.0.2"]
        UV["Install uv<br/>version 0.11.1"]
        VersionCheck["check-python-version<br/>Verify tag matches pyproject.toml"]
        Build["Build artifacts<br/>uv build --all --no-sources<br/>logfire + logfire-api wheels + sdist"]
        Publish["Publish to PyPI<br/>pypa/gh-action-pypi-publish@release/v1<br/>Trusted publishing (OIDC)"]
    end

    Tag --> AllJobsPass
    AllJobsPass -->|Success| Checkout
    Checkout --> UV
    UV --> VersionCheck
    VersionCheck --> Build
    Build --> Publish
```
**Sources:** [.github/workflows/main.yml:337-370]()

### Version Checking

The `check-python-version` action ([.github/workflows/main.yml:359-362]()) ensures the Git tag matches the version in `pyproject.toml`:

-   **Action**: `samuelcolvin/check-python-version@v4.1`.
-   **Input**: `version_file_path: pyproject.toml`.
-   **Behavior**: Fails the workflow if versions don't match.

This prevents accidental releases with mismatched versions.

**Sources:** [.github/workflows/main.yml:359-362]()

### Building Packages

The `uv build --all --no-sources` command ([.github/workflows/main.yml:364-365]()) builds distribution packages:

-   **Builds both packages**: Creates wheels and source distributions for both `logfire` and `logfire-api`.
-   **Output directory**: Built artifacts are placed in `dist/`.
-   **Formats**: Generates both `.whl` (wheel) and `.tar.gz` (source distribution) formats.

**Sources:** [.github/workflows/main.yml:364-365]()

### PyPI Publishing

Publishing to PyPI uses trusted publishing (OIDC) for security:

-   **Action**: `pypa/gh-action-pypi-publish@release/v1` ([.github/workflows/main.yml:367-370]()).
-   **Authentication**: Uses GitHub OIDC token (no manual API keys needed).
-   **Permissions**: Requires `id-token: write` permission ([.github/workflows/main.yml:344]()).
-   **Environment**: Runs in `release` environment ([.github/workflows/main.yml:341]()).
-   **Options**: `skip-existing: true` allows re-running without errors ([.github/workflows/main.yml:370]()).

The workflow publishes both `logfire` and `logfire-api` packages in a single step.

**Sources:** [.github/workflows/main.yml:337-370]()

### Multi-Package Release Strategy

The Logfire repository manages multiple Python packages: `logfire` (meta-package), `logfire-sdk` (actual SDK source), and `logfire-api` (no-op shim). The release process builds and publishes all of them. The `logfire-api` package is designed to be a minimal dependency for other libraries, providing a no-op implementation if Logfire is not installed [CLAUDE.md:101-104]().

**Sources:** [CLAUDE.md:101-104]()

## Documentation System

The documentation is built using [MkDocs](https://www.mkdocs.org/) with the [Material theme](https://squidfunk.github.io/mkdocs-material/) and custom plugins. The documentation source is located in the `docs/` directory.

### Docs Directory Layout

The `docs/` directory contains the source Markdown files and configuration for the documentation.

```
docs/
├── index.md                 # Main landing page
├── navigation.yml           # Defines the sidebar navigation and URL mapping
├── plugins/                 # Custom MkDocs plugins
│   └── main.py              # Custom hooks for dynamic content generation
├── overrides/               # Custom Jinja2 templates for MkDocs Material
├── extra/                   # Additional assets like CSS, JS, images
│   ├── tweaks.css
│   └── ...
├── how-to-guides/           # Task-oriented guides
├── reference/               # API reference and advanced topics
├── integrations/            # Integration-specific documentation
├── roadmap.md               # Project roadmap
├── release-notes.md         # Changelog
└── ...
```
**Sources:** [CLAUDE.md:52-56](), [docs/roadmap.md:1-11](), [docs/release-notes.md:1-5]()

### `navigation.yml`

The `docs/navigation.yml` file defines the public sidebar and route map for the documentation. This manifest is crucial for linking between pages and ensures that published routes can differ from source paths. When adding, moving, or removing a public docs page, this file must be updated in the same PR [CLAUDE.md:16-22]().

**Sources:** [CLAUDE.md:16-22]()

### Docs Tests (`test_docs.py`)

The CI pipeline includes a test to ensure the docs navigation dispatcher contract is met. This test is run by `uv run pytest .github/workflows/scripts/test_docs_navigation_workflow.py` during the `lint` job [.github/workflows/main.yml:37]().

**Sources:** [.github/workflows/main.yml:37]()

### Style Guide

The full documentation style guide is located at `dev-docs/documentation-style-guide.md`. It covers page templates, terminology, a pre-publish checklist, anti-patterns, and rules for AI-assisted authoring. The core principle is to make documentation accessible to non-experts, explaining acronyms and terms in plain language at first use [CLAUDE.md:25-33]().

**Sources:** [CLAUDE.md:25-33]()

### Hyperlint Config

While not explicitly mentioned as `hyperlint`, the project uses `ruff` for linting, which includes checks for documentation style and formatting. The `lint` Makefile target runs `ruff check` and `ruff format --check --diff` ([Makefile:22-25]()).

**Sources:** [Makefile:22-25]()

### Documentation Build/Serve Process

The documentation is built and served through the `pydantic/unified-docs` pipeline. This means that `mkdocs` is not run directly within this repository for deployment.

-   **Build**: The `docs` Makefile target simply prints a message indicating that docs are built by `pydantic/unified-docs` ([Makefile:61-63]()).
-   **Serve Locally**: For local preview, `make docs-serve` can be used. This command runs `uv run --no-project python scripts/docs_serve.py` ([Makefile:66]()), which likely interfaces with the `pydantic/unified-docs` system for local serving. Local preview requires Node.js 24, pnpm, uv, and access to the private `pydantic/unified-docs` repository [CONTRIBUTING.md:21-23]().

**Sources:** [Makefile:61-66](), [CLAUDE.md:13-14](), [CONTRIBUTING.md:21-23]()

---

