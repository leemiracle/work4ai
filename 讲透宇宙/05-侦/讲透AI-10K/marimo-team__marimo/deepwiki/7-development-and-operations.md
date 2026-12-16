<!-- source: DeepWiki mcp.deepwiki.com · repo marimo-team/marimo · page 7 Development and Operations · fetched 2026-11-19 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/discord-release.yml](.github/workflows/discord-release.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/link-check.yml](.github/workflows/link-check.yml)
- [.github/workflows/notify-readme-owners.yml](.github/workflows/notify-readme-owners.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [.github/workflows/release-dev.yml](.github/workflows/release-dev.yml)
- [.github/workflows/release-marimo-base.yml](.github/workflows/release-marimo-base.yml)
- [.github/workflows/release-prod.yml](.github/workflows/release-prod.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test_be.yaml](.github/workflows/test_be.yaml)
- [.github/workflows/test_cli.yaml](.github/workflows/test_cli.yaml)
- [.github/workflows/test_fe.yaml](.github/workflows/test_fe.yaml)
- [.github/workflows/test_marimo_lsp.yaml](.github/workflows/test_marimo_lsp.yaml)
- [.github/workflows/test_no_build.yaml](.github/workflows/test_no_build.yaml)
- [.github/workflows/test_schemas.yaml](.github/workflows/test_schemas.yaml)
- [.github/workflows/test_typos.yaml](.github/workflows/test_typos.yaml)
- [packages/pytest_changed/__init__.py](packages/pytest_changed/__init__.py)
- [tests/_sql/test_engine_utils.py](tests/_sql/test_engine_utils.py)

</details>



## Purpose and Scope

This page presents a high-level overview of marimo's development and operations ecosystem. It summarizes the development practices, testing methodology, continuous integration and deployment (CI/CD) workflows, and the software release process. The goal is to show the interconnected workflow from writing code to shipping releases while maintaining quality and stability.

For exact commands, configurations, and technical details, please follow the child pages:

- [Development Workflow](#7.1) — Setup, tooling, code quality measures, and code generation  
- [Testing Infrastructure](#7.2) — Details on backend/frontend tests, fixtures, and e2e testing  
- [CI/CD Pipeline](#7.3) — GitHub Actions workflows, test filtering, and matrices  
- [Release and Distribution](#7.4) — Release workflows, packaging, Docker, and versioning  
- [Documentation, Tutorials, and Examples](#7.5) — MkDocs, tutorials, and examples management  

---

## Testing Strategy

Marimo employs a comprehensive testing framework to verify correctness across components and environments. Different builds and tests target backend Python code, frontend TypeScript, CLI commands, and browser-based scenarios.

- **Backend Python Tests:** Run on Ubuntu, macOS, and Windows platforms supporting Python 3.10 to 3.14. Tests consider both core and optional dependencies to maximize compatibility coverage.  
- **Frontend Tests:** TypeScript unit tests use Vitest along with linting and type checking in the Node.js environment on Ubuntu.  
- **CLI Tests:** Cover the command-line interface functionality and packaging. Executed across Linux, macOS 14, and Windows for Python 3.12.  
- **Playwright End-to-End Tests:** Run UI tests and visual regression testing in a dedicated Docker container (Playwright image) on Ubuntu.  
- **Pyodide Acceptance Tests:** Validate WebAssembly-based Python runtime compatibility in Node.js environments.

Testing is organized by groups in `uv` to isolate features, and tests are conditionally executed based on code changes for optimized CI duration.

### Test Matrix Configuration

| Test Type   | Operating Systems           | Python Versions             | Dependencies                     |
|-------------|----------------------------|-----------------------------|---------------------------------|
| Backend     | ubuntu, macos, windows      | 3.10, 3.11, 3.12, 3.13, 3.14| `core`, `core,optional`, `minimal` |
| Frontend    | ubuntu                     | N/A (Node.js 22+)            | pnpm workspaces                 |
| CLI         | ubuntu, macos-14, windows  | 3.12                        | `test-optional`, `dev`          |
| Playwright  | ubuntu                     | 3.12                        | `test-optional`                 |
| Pyodide     | ubuntu (Node.js 24)         | N/A                         | WASM wheel                     |

### Path-Based Test Filtering

To prevent redundant CI executions, workflows use path filters implemented via the `dorny/paths-filter` GitHub Action. This enables tests to run selectively based on which code areas have changed, reducing build time and resource consumption.

Example filter definitions:

```yaml
backend:
  - 'marimo/**'
  - 'tests/**'
  - 'pyproject.toml'

frontend:
  - 'frontend/**'
  - 'packages/**'

cli:
  - 'marimo/**'
  - 'tests/_cli/**'
  - '.github/workflows/test_cli.yaml'
```

This approach enhances CI efficiency by skipping unrelated workflow jobs when non-pertinent files change.

**Sources:**  
[`.github/workflows/test_be.yaml:1-150`](), [`.github/workflows/test_cli.yaml:1-192`](), [`.github/workflows/test_fe.yaml:1-178`]()

---

## CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["git push<br/>(main branch)"]
        PR["Pull Request"]
        Tag["Tag Push<br/>(X.Y.Z)"]
        Comment["Issue Comment<br/>(/marimo command)"]
    end
    
    subgraph "Quality Gates"
        PathFilter["Path Filter<br/>(dorny/paths-filter@v3)"]
        Changes["changes job<br/>outputs: backend/frontend/cli"]
    end
    
    subgraph "Test Workflows"
        TestBE["test_be.yaml<br/>test_python job"]
        TestFE["test_fe.yaml<br/>lint/test/build jobs"]
        TestCLI["test_cli.yaml<br/>build_wheel/test_cli jobs"]
        Playwright["playwright.yml<br/>test job"]
    end
    
    subgraph "Build Artifacts"
        BuildWheel["uv build --wheel"]
        BuildFrontend["./scripts/buildfrontend.sh"]
        BuildDocs["uv run mkdocs build"]
    end
    
    subgraph "Release Workflows"
        ReleaseProd["release-prod.yml<br/>(on tag)"]
        ReleaseDev["release-dev.yml<br/>(on main)"]
        ReleaseBase["release-marimo-base.yml<br/>(on tag)"]
        MarimoBot["marimo-bot.yml<br/>(test releases)"]
    end
    
    subgraph "Deployment Targets"
        PyPI["PyPI<br/>(production)"]
        TestPyPI["TestPyPI<br/>(dev/test releases)"]
        NPM["npm<br/>(@marimo-team/frontend)"]
        GHCR["ghcr.io<br/>(Docker images)"]
    end
    
    Push --> PathFilter
    PR --> PathFilter
    PathFilter --> Changes
    
    Changes -->|backend==true| TestBE
    Changes -->|frontend==true| TestFE
    Changes -->|cli==true| TestCLI
    Changes -->|frontend==true| Playwright
    
    TestCLI --> BuildWheel
    TestBE --> BuildFrontend
    TestFE --> BuildFrontend
    
    Tag --> ReleaseProd
    Push --> ReleaseDev
    Tag --> ReleaseBase
    Comment --> MarimoBot
    
    ReleaseProd --> PyPI
    ReleaseProd --> NPM
    ReleaseProd --> GHCR
    ReleaseDev --> TestPyPI
    ReleaseBase --> PyPI
    MarimoBot --> TestPyPI
```

The CI/CD system is implemented with GitHub Actions. Key points:

- **Triggering:** CI runs on pushes to `main`, pull requests, and tag pushes. Issue comments may trigger test builds.  
- **Path Filters:** Selectively run jobs according to changed components (backend, frontend, CLI).  
- **Testing Workflows:** Include backend, frontend, CLI, and Playwright workflows with their respective jobs and matrices.  
- **Build Artifacts:** The system builds frontend assets and Python wheels for distribution.  
- **Release Workflows:** Separate workflows for production tag releases, main branch dev releases, and minimal base release (`marimo-base`).  
- **Deployment:** Releases publish to PyPI, TestPyPI, npm, and GitHub Container Registry (GHCR) for Docker images.  

This architecture ensures efficient validation and automated promotion from development to stable releases.

**Sources:**  
[`.github/workflows/release.yml:1-180`](), [`.github/workflows/test_be.yaml:1-146`](), [`.github/workflows/test_fe.yaml:1-178`](), [`.github/workflows/test_cli.yaml:1-192`]()

---

## Core Testing Workflows

### Backend Testing (`test_be.yaml`)

```mermaid
graph LR
    subgraph "test_be.yaml Jobs"
        Changes["changes"]
        TestCheck["test_check<br/>(lint/typecheck)"]
        TestPython["test_python<br/>(matrix)"]
    end
    
    Changes -->|backend==true| TestCheck
    Changes -->|backend==true| TestPython
    
    TestCheck --> Lint["uv run ruff check"]
    TestCheck --> Typecheck["uv run mypy marimo"]
    
    TestPython --> CoreDeps["uv run pytest --group core"]
    TestPython --> OptionalDeps["uv run pytest --group core,optional"]
```

- The `changes` job determines if backend code has been modified.  
- `test_check` runs static code analysis with `ruff` and type checking with `mypy`.  
- `test_python` runs pytest suites under varied Python versions and dependency sets (`core`, `core,optional`, `minimal`).  
- Documentation build is also incorporated in backend validation.

**Sources:**  
[`.github/workflows/test_be.yaml:38-100`]()

### Frontend Testing (`test_fe.yaml`)

```mermaid
graph TB
    subgraph "test_fe.yaml Jobs"
        LintFE["lint_frontend"]
        TestFE["test_frontend"]
        BuildFE["build_frontend"]
    end
    
    LintFE --> TurboLint["pnpm turbo lint"]
    TestFE --> Typecheck["pnpm turbo typecheck"]
    TestFE --> UnitTests["pnpm turbo test"]
    BuildFE --> TurboBuild["pnpm turbo build"]
```

- Frontend jobs perform linting (ESLint), type checking (TypeScript), and unit testing (Vitest).  
- The `pnpm turbo` task runner manages the monorepo pipeline.  
- Tests run on Ubuntu with Node.js (v22+).

**Sources:**  
[`.github/workflows/test_fe.yaml:1-178`]()

### CLI Testing (`test_cli.yaml`)

```mermaid
graph TB
    subgraph "test_cli.yaml Jobs"
        BuildWheel["build_wheel"]
        TestPyodide["test_pyodide"]
        TestCLI["test_cli"]
    end
    
    BuildWheel --> BuildFE["Build frontend"]
    BuildFE --> UVBuild["uv build --wheel"]
    UVBuild --> ValidateWheel["Verify _static/, _lsp/ in wheel"]
    
    ValidateWheel --> TestPyodide
    TestPyodide --> PyodideAcceptance["node test_pyodide_acceptance.mjs"]
    
    ValidateWheel --> TestCLI
    TestCLI --> RunCLITests["uv run pytest tests/_cli/"]
```

- CLI workflow builds a Python wheel containing frontend static assets and language server files for all platforms.  
- Wheel validation checks presence of critical resources like `marimo/_static/` and `marimo/_lsp/`.  
- Pyodide acceptance tests run to check WASM compatibility.  
- CLI command tests run on Ubuntu, macOS-14, and Windows.

**Sources:**  
[`.github/workflows/test_cli.yaml:34-136`]()

---

## Automated Test Release System

A specialized GitHub Actions workflow `marimo-bot.yml` enables maintainers to trigger test releases by commenting `/marimo create-test-release` on issues or pull requests.

```mermaid
sequenceDiagram
    participant Maintainer
    participant Bot as "marimo-bot.yml"
    participant TestPyPI
    participant NPM
    
    Maintainer->>Bot: Comment "/marimo create-test-release"
    Bot->>Bot: Patch version: X.Y.Z-dev9{random}
    Bot->>Bot: uv build
    Bot->>TestPyPI: Upload marimo wheel
    Bot->>NPM: Publish @marimo-team/frontend (dev tag)
    Bot->>Maintainer: Post PR comment with link
```

This process pushes a development build to TestPyPI and publishes frontend packages with a dev tag to npm, supporting quick feedback loops for review builds without affecting stable channels.

**Sources:**  
[`.github/workflows/marimo-bot.yml:1-188`]()

---

## Release Orchestration

The top-level workflow `release.yml` orchestrates stable and development releases:

- **Production Releases:** Triggered by semver tag pushes (e.g., `1.2.3`), they invoke the `release-prod.yml` workflow which builds marimo and publishes to PyPI, npm, and Docker registries on GHCR.  
- **Development Releases:** Triggered on pushes to `main`, these invoke `release-dev.yml` to produce development builds with patched versions (appending `-dev{n}` suffix) published to TestPyPI and npm under the `dev` tag.  
- **Marimo-base Releases:** A minimal marimo distribution is built and published in `release-marimo-base.yml` on tag pushes.  
- The release process includes Slack notifications to alert maintainers of release results.

Versioning logic adapts build metadata dynamically to prevent conflicts and ensure stable version management.

**Sources:**  
[`.github/workflows/release.yml:1-180`](), [`.github/workflows/release-marimo-base.yml:1-86`]()

---

## Build and Setup Reference

### Development Prerequisites

- **uv:** Used for dependency management, building wheels, running tests, and other Python environment tasks [Makefile:19-43]()  
- **Node.js:** Minimum version 22+ for frontend build and test environments [Makefile:34-35]()  
- **pnpm:** Manages JavaScript monorepo workspace and task orchestration [Makefile:32-33]()  

### Key Development Makefile Commands

| Command           | Category     | Description                                               |
| ----------------- | ------------| ---------------------------------------------------------|
| `make install-all`  | Setup       | Installs all Python and frontend dependencies [Makefile:26-27]() |
| `make check-prereqs`| Setup       | Validates presence of required development tools [Makefile:30-37]() |
| `make py`           | Setup       | Installs Python dependencies in editable mode [Makefile:41-43]() |
| `make fe`           | Build       | Builds frontend assets [Makefile:54-59]() |
| `make dev`          | Development | Runs backend and frontend dev servers concurrently [Makefile:61-67]() |
| `make test`         | Testing     | Runs backend, frontend, and e2e tests [Makefile:81-82]() |
| `make check`        | Quality     | Runs lint and typecheck on backend and frontend code [Makefile:85-86]() |

Pre-commit hooks are configured to enforce code quality and standards automatically on commits.

**Sources:**  
[Makefile:19-138](), [CONTRIBUTING.md:1-143]()

---

By following these structured practices for development, testing, integration, and releases, marimo continuously maintains code quality, cross-platform stability, and streamlined deployment pipelines.

For actionable details, please consult the child pages:

- [Development Workflow](#7.1)  
- [Testing Infrastructure](#7.2)  
- [CI/CD Pipeline](#7.3)  
- [Release and Distribution](#7.4)  
- [Documentation, Tutorials, and Examples](#7.5)  

---

**Sources:**  
- `.github/workflows/test_be.yaml:1-150`  
- `.github/workflows/test_cli.yaml:1-192`  
- `.github/workflows/test_fe.yaml:1-178`  
- `.github/workflows/playwright.yml:1-158`  
- `.github/workflows/release.yml:1-180`  
- `.github/workflows/marimo-bot.yml:1-188`  
- `.github/workflows/release-marimo-base.yml:1-86`  
- `Makefile:19-138`  
- `CONTRIBUTING.md:1-143`

---

