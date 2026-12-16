<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 11 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/uv-python-install/action.yaml](.github/actions/uv-python-install/action.yaml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [backend/build.py](backend/build.py)
- [backend/chainlit/sample/hello.py](backend/chainlit/sample/hello.py)
- [cypress/support/run.ts](cypress/support/run.ts)

</details>



This document provides technical guidance for developers contributing to the Chainlit framework. It covers local development setup, testing strategies, build system internals, CI/CD workflows, and release procedures.

## Overview

Chainlit uses a monorepo structure with a Python backend (`backend/`) and TypeScript frontend packages (`frontend/`, `libs/`). The development workflow requires coordinating between both ecosystems using `uv` for Python dependency management and `pnpm` for JavaScript/TypeScript packages.

**Key Development Tools:**

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `uv` | Python package manager | [backend/pyproject.toml:1-100]() |
| `pnpm` | JavaScript package manager | [package.json:1-50](), [pnpm-workspace.yaml:1-4]() |
| `ruff` | Python linting/formatting | [CONTRIBUTING.md:132-140]() |
| `mypy` | Python type checking | [CONTRIBUTING.md:139-140]() |
| `eslint` | TypeScript linting | [package.json:28-29]() |
| `cypress` | E2E testing | [cypress/support/run.ts:9-74]() |

### Developer Workflow

```mermaid
graph TB
    Fork["Fork Repository"]
    Clone["git clone"]
    Setup["uv sync + pnpm install"]
    Develop["Code Changes"]
    
    subgraph "Local Testing"
        PytestLocal["uv run pytest"]
        CypressLocal["pnpm test:e2e:interactive"]
        BuildLocal["pnpm build"]
    end
    
    subgraph "Code Quality"
        FormatPy["uv run scripts/format.py"]
        LintPy["uv run scripts/lint.py"]
        LintUI["pnpm lint"]
    end
    
    PR["Create Pull Request"]
    
    subgraph "CI Pipeline"
        CIWorkflow[".github/workflows/ci.yaml"]
        CheckBackend["check-backend.yaml"]
        CheckFrontend["check-frontend.yaml"]
        TestsCI["tests.yaml"]
        E2ECI["e2e-tests.yaml"]
    end
    
    Fork --> Clone
    Clone --> Setup
    Setup --> Develop
    Develop --> PytestLocal
    Develop --> CypressLocal
    Develop --> BuildLocal
    
    Develop --> FormatPy
    FormatPy --> LintPy
    Develop --> LintUI
    
    Develop --> PR
    
    PR --> CIWorkflow
    CIWorkflow --> CheckBackend
    CIWorkflow --> CheckFrontend
    CIWorkflow --> TestsCI
    CIWorkflow --> E2ECI
```
Sources: [CONTRIBUTING.md:1-188](), [.github/workflows/ci.yaml:1-42](), [.github/copilot-instructions.md:9-105]()

## Repository Structure

Chainlit uses a monorepo with the Python backend in `backend/` and TypeScript frontend packages managed by `pnpm` workspaces.

### Monorepo Layout

```mermaid
graph TB
    Root["/"]
    
    Backend["backend/"]
    ChainlitPkg["backend/chainlit/"]
    BackendTests["backend/tests/"]
    PyprojectToml["backend/pyproject.toml"]
    
    Frontend["frontend/"]
    
    Libs["libs/"]
    ReactClient["libs/react-client/"]
    Copilot["libs/copilot/"]
    
    Cypress["cypress/"]
    
    GitHub[".github/"]
    Workflows[".github/workflows/"]
    Actions[".github/actions/"]
    
    Config["Configuration"]
    PnpmLock["pnpm-lock.yaml"]
    PackageJson["package.json"]
    
    Root --> Backend
    Root --> Frontend
    Root --> Libs
    Root --> Cypress
    Root --> GitHub
    Root --> Config
    
    Backend --> ChainlitPkg
    Backend --> BackendTests
    Backend --> PyprojectToml
    
    Libs --> ReactClient
    Libs --> Copilot
    
    GitHub --> Workflows
    GitHub --> Actions
    
    Config --> PnpmLock
    Config --> PackageJson
```

### Key Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `backend/chainlit/` | Python package source | `server.py`, `socket.py` |
| `backend/tests/` | Python unit/integration tests | `test_*.py` |
| `frontend/` | Main React application | `src/`, `package.json` |
| `libs/react-client/` | WebSocket client library | `src/`, `package.json` |
| `libs/copilot/` | Embeddable widget | `src/`, `package.json` |
| `cypress/` | End-to-end test specs | `e2e/`, `support/` |
| `.github/workflows/` | CI/CD pipelines | `ci.yaml`, `publish.yaml` |

Sources: [.github/copilot-instructions.md:106-125](), [CONTRIBUTING.md:147-178]()

## Package Management

### Python Dependencies (uv)

Python dependencies are managed with `uv`. The `backend/pyproject.toml` defines core dependencies and development extras.

**Installation Extras:**
* `tests`: Testing frameworks (pytest, pytest-cov)
* `mypy`: Type checking tools
* `dev`: Development utilities
* `custom-data`: Database backends (SQLAlchemy, DynamoDB)

Sources: [.github/copilot-instructions.md:26-27](), [CONTRIBUTING.md:78-79]()

### JavaScript Dependencies (pnpm)

Frontend packages use `pnpm` workspaces. Dependencies are installed from the root to ensure workspace linking.

**Installation Command:**
```bash
pnpm install --frozen-lockfile
```
Sources: [CONTRIBUTING.md:33-36](), [.github/actions/pnpm-node-install/action.yaml:24-26](), [.github/copilot-instructions.md:30-31]()

## Build System

Chainlit's build system embeds frontend assets into the Python package distribution. The `CustomBuildHook` in `backend/build.py` orchestrates the frontend build and asset copying during the Python package build process.

### Build Process Flow

```mermaid
graph TD
    A[Python Package Build Triggered] --> B{Hatchling CustomBuildHook};
    B --> C[backend/build.py::build() called];
    C --> D{Check for package.json};
    D -- If not found --> E[Skip Frontend Build (sdist)];
    D -- If found --> F[Find pnpm executable];
    F --> G[pnpm install --frozen-lockfile];
    G --> H[pnpm build];
    H --> I[copy_frontend(project_root)];
    H --> J[copy_copilot(project_root)];
    I --> K[Copy frontend/dist to backend/chainlit/frontend/dist];
    J --> L[Copy libs/copilot/dist to backend/chainlit/copilot/dist];
    K --> M[Frontend assets embedded];
    L --> M;
    M --> N[Python Package Finalized];

    subgraph "Frontend Build Details"
        H --> H1["pnpm build (root script)"];
        H1 --> H2["pnpm --filter @chainlit/react-client build"];
        H1 --> H3["cd frontend && pnpm run build"];
    end
```

**Key Build Commands:**
* `pnpm build`: Root script to build all UI components.
* `uv build`: Packages the backend and triggers the `CustomBuildHook` to include the built frontend assets.

For details, see [Build System](#11.3).

Sources: [backend/build.py:1-110](), [.github/workflows/publish.yaml:55-65](), [.github/workflows/publish-libs.yaml:47-49]()

## Testing

Chainlit uses `pytest` for Python unit/integration tests and `cypress` for end-to-end testing.

### Backend Tests (pytest)

Backend tests verify the FastAPI server and core logic.

**Running Backend Tests:**
```bash
cd backend
uv run pytest --cov=chainlit/
```
Sources: [CONTRIBUTING.md:151-154](), [.github/copilot-instructions.md:39-43]()

### End-to-End Tests (Cypress)

E2E tests verify the interaction between the React frontend and the Python backend by spawning real Chainlit processes. The `cypress/support/run.ts` script is responsible for starting the Chainlit backend for E2E tests.

**Running E2E Tests:**
```bash
# From root
pnpm test:e2e # will do cypress run
pnpm test:e2e:interactive # runs `cypress open` for debugging
```
Sources: [CONTRIBUTING.md:171-186](), [cypress/support/run.ts:9-74]()

For details, see [Testing](#11.2).

## CI/CD Pipeline

Chainlit uses GitHub Actions for continuous integration and deployment.

### Workflow Architecture

| Workflow | Purpose | Trigger |
|----------|---------|---------|
| `ci.yaml` | Main CI gate; aggregates all checks | PR, Push to main/dev |
| `tests.yaml` | Runs backend unit tests | Workflow Call |
| `e2e-tests.yaml` | Runs Cypress tests across OS matrix | Workflow Call |
| `publish.yaml` | Builds and uploads to PyPI | Release, Manual |
| `publish-libs.yaml` | Publishes libraries to npm | Release, Manual |

Sources: [.github/workflows/ci.yaml:1-35](), [.github/workflows/publish.yaml:1-12](), [.github/workflows/e2e-tests.yaml:1-41]()

For details, see [CI/CD Pipeline](#11.4).

## Release Process

The release process involves semantic versioning and automated publishing.

**Release Steps:**
1. **Bump version**: Update `backend/chainlit/version.py` and `libs/*/package.json`.
2. **Update Changelog**: Merge a PR with `CHANGELOG.md` updates.
3. **Draft Release**: Use GitHub UI to create a new tag and release.
4. **Automated Publish**: The `publish.yaml` workflow handles PyPI upload via Trusted Publishing.

For details, see [Release Process](#11.5).

Sources: [RELENG.md:1-43](), [.github/workflows/publish.yaml:43-46]()

## AI Agent Tooling and Internal Docs

The repository includes configurations and documentation to support AI agent-assisted development. This includes specific files for different agents and internal notes.

**Key Files:**
* `.claude/`: Configuration for Claude AI agent.
* `.cursor/`: Configuration for Cursor AI agent.
* `.shared/`: Shared configurations for AI agents.
* `AGENTS.md`: General documentation for AI agents.
* `CLAUDE.md`: Specific documentation for Claude AI agent usage.
* `docs/`: Contains research and plan notes.
* `.github/ISSUE_TEMPLATE/`: Issue templates for consistent bug reports and feature requests.
* `.github/CODEOWNERS`: Defines code owners for different parts of the codebase, facilitating review processes.

For details, see [AI Agent Tooling and Internal Docs](#11.6).

## Child Pages
- [Development Setup](#11.1) — Guide for setting up local development environment with uv, pnpm, and running from source
- [Testing](#11.2) — Document pytest setup, Cypress E2E tests, test organization, and running tests
- [Build System](#11.3) — Explain the build pipeline: pnpm buildUi, uv build, CustomBuildHook, tsconfig/vite/tailwind setup, and frontend asset integration
- [CI/CD Pipeline](#11.4) — Document GitHub Actions workflows (tests, check-backend, check-frontend, e2e-tests), matrix testing, lint-staged hooks, and quality gates
- [Release Process](#11.5) — Explain the release workflow: version bumping, changelog updates, GitHub releases, and publishing to PyPI/npm
- [AI Agent Tooling and Internal Docs](#11.6) — Document the repository's agent-assist configuration (.claude, .cursor, .shared, AGENTS.md, CLAUDE.md), docs/ research and plan notes, and issue templates/CODEOWNERS conventions

---

