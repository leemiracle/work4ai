<!-- source: DeepWiki mcp.deepwiki.com · repo syrizelink/OpenFic · page 8 Infrastructure & CI/CD · fetched 2026-11-12 -->

# Infrastructure & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/package-check.yml
- .github/workflows/package.yml
- .github/workflows/pr-check.yml
- .github/workflows/pr-template.yml
- .github/workflows/release.yml
- backend/tests/agent_runtime/runner/test_session_runner_persistence.py
- desktop/tests/main/runtime-smoke.mjs
- release-please-config.json

</details>



This section provides a high-level overview of the OpenFic release pipeline, automated testing strategies, and the containerization infrastructure. The project utilizes a monorepo structure, requiring coordinated workflows to build backend (Python/FastAPI), frontend (React/Vite), and desktop (Electron) artifacts.

For detailed documentation on specific workflows and test suites, see the following child pages:
*   [Release Pipeline & CI Workflows](#8.1) — Covers `release-please` automation, artifact building, and commit conventions.
*   [Testing Infrastructure](#8.2) — Covers `pytest` backend suites, `Playwright` E2E tests, and desktop smoke tests.

## CI/CD Pipeline Overview

OpenFic uses GitHub Actions to manage the lifecycle of the application, from pull request validation to multi-platform releases. The pipeline is divided into three main stages: validation, packaging, and release.

### Workflow Orchestration

The system uses specific triggers to ensure code quality and automate versioning:

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| `PR Check` | `pull_request` | Lints, type checks, and runs unit/integration tests for affected components. |
| `Package Check` | `pull_request` | Verifies that Docker images, Python wheels, and Desktop installers build correctly. |
| `Release` | `push` to `main` | Uses `release-please` to manage versioning and generate changelogs. |
| `Package` | `push` tags (`v*`) | Builds and publishes final artifacts to PyPI, GHCR, and GitHub Releases. |

**Sources:**
*   [.github/workflows/pr-check.yml:1-6]()
*   [.github/workflows/package-check.yml:1-6]()
*   [.github/workflows/release.yml:1-5]()
*   [.github/workflows/package.yml:1-5]()

### Release Automation
OpenFic implements `release-please` to automate versioning across the monorepo. It synchronizes versions in `backend/pyproject.toml`, `frontend/package.json`, and `desktop/package.json` based on Conventional Commits.

**Sources:**
*   [release-please-config.json:17-40]()
*   [.github/workflows/pr-template.yml:25-46]()

---

## Build & Artifact Infrastructure

The build system produces three primary distribution formats: a Python Package (PyPI), a Docker Image (GHCR), and Desktop Installers (Windows/macOS/Linux).

### Code Entity to Artifact Mapping

The following diagram illustrates how source directories are processed into distributable artifacts through the CI pipeline.

```mermaid
graph TD
    subgraph "Source Space"
        B["backend/"]
        F["frontend/"]
        D["desktop/"]
    end

    subgraph "Build Process"
        UV["uv build"]
        PNPM["pnpm build"]
        EB["electron-builder"]
        DB["docker buildx"]
    end

    subgraph "Artifact Space"
        WHL["openfic-*.whl (PyPI)"]
        IMG["ghcr.io/openfic:latest (Docker)"]
        EXE["OpenFic-Setup.exe (Desktop)"]
    end

    B --> UV
    F --> PNPM
    PNPM --> WHL
    UV --> WHL
    WHL --> DB
    DB --> IMG
    PNPM --> EB
    EB --> EXE
    
    style WHL stroke-dasharray: 5 5
    style IMG stroke-dasharray: 5 5
    style EXE stroke-dasharray: 5 5
```

**Sources:**
*   [.github/workflows/package.yml:67-75]() (Frontend build)
*   [.github/workflows/package.yml:140-142]() (Backend `uv build`)
*   [.github/workflows/package.yml:190-199]() (Docker build-push)
*   [.github/workflows/package-check.yml:164-166]() (Electron-builder)

---

## Testing Infrastructure

Testing is categorized into unit tests, integration tests, and smoke tests to ensure stability across the distributed architecture.

### Backend & Integration Testing
The backend uses `pytest` with `pytest-asyncio` for asynchronous testing. A critical component is the `isolated_db` fixture, which sets up an in-memory SQLite database using `StaticPool` to allow for rapid, isolated testing of ORM models and the `SessionRunner` persistence logic.

**Sources:**
*   [backend/tests/agent_runtime/runner/test_session_runner_persistence.py:97-112]() (`isolated_db` fixture)
*   [backend/tests/agent_runtime/runner/test_session_runner_persistence.py:154-179]() (Integration test example)

### Desktop Runtime Smoke Tests
Because the desktop application bundles a portable Python environment, the CI pipeline includes a specialized `runtime-smoke.mjs` test. This script:
1.  Downloads/extracts `Portable Python` via `ensurePortablePython`.
2.  Installs the generated `.whl` artifact using `uv`.
3.  Launches the `startLocalOpenFicBackend` to verify API availability.

**Sources:**
*   [desktop/tests/main/runtime-smoke.mjs:79-88]()
*   [.github/workflows/package-check.yml:159-163]()

### Test Component Relationship

This diagram bridges the test suites (Natural Language) to the code entities they exercise.

```mermaid
graph LR
    subgraph "Test Suites"
        PYT["Pytest Suite"]
        SMK["Desktop Smoke Test"]
        PRC["PR Check"]
    end

    subgraph "Code Entities"
        SR["SessionRunner"]
        DB["app.storage.database"]
        EPP["ensurePortablePython"]
        RUF["ruff / pyright"]
    end

    PYT -- "validates" --> SR
    PYT -- "mocks" --> DB
    SMK -- "calls" --> EPP
    PRC -- "executes" --> RUF

    classDef entity font-family:monospace;
    class SR,DB,EPP,RUF entity;
```

**Sources:**
*   [backend/tests/agent_runtime/runner/test_session_runner_persistence.py:24-25]()
*   [desktop/tests/main/runtime-smoke.mjs:8]()
*   [.github/workflows/pr-check.yml:91-96]()

For details on test fixtures and Playwright configuration, see [Testing Infrastructure](#8.2).

---

