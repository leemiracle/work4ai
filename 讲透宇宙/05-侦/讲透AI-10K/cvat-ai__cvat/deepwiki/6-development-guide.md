<!-- source: DeepWiki mcp.deepwiki.com · repo cvat-ai/cvat · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-yarn/action.yml](.github/actions/setup-yarn/action.yml)
- [.github/workflows/cache.yml](.github/workflows/cache.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/comment.yml](.github/workflows/comment.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/finalize-release.yml](.github/workflows/finalize-release.yml)
- [.github/workflows/full.yml](.github/workflows/full.yml)
- [.github/workflows/generate-allure-report.yml](.github/workflows/generate-allure-report.yml)
- [.github/workflows/linters.yml](.github/workflows/linters.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/prepare-release.yml](.github/workflows/prepare-release.yml)
- [.github/workflows/publish-artifacts.yml](.github/workflows/publish-artifacts.yml)
- [.github/workflows/schedule.yml](.github/workflows/schedule.yml)
- [.github/workflows/trigger-cvat-models-images-build.yml](.github/workflows/trigger-cvat-models-images-build.yml)
- [.github/workflows/trigger-dependent-repo-update.yml](.github/workflows/trigger-dependent-repo-update.yml)
- [.github/workflows/update-python-requirements.yml](.github/workflows/update-python-requirements.yml)
- [.vscode/launch.json](.vscode/launch.json)
- [.zizmor.yml](.zizmor.yml)
- [Dockerfile.ci](Dockerfile.ci)
- [docker-compose.ci.yml](docker-compose.ci.yml)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [site/content/en/docs/api_sdk/sdk/developer-guide.md](site/content/en/docs/api_sdk/sdk/developer-guide.md)
- [site/content/en/docs/contributing/development-environment.md](site/content/en/docs/contributing/development-environment.md)
- [site/content/en/docs/contributing/running-tests.md](site/content/en/docs/contributing/running-tests.md)

</details>



This guide provides an overview of the development process for contributing to CVAT, including architecture, tooling, build processes, and development workflows. It is intended for developers who want to understand how to set up a development environment, make changes to the codebase, and contribute to the project.

For detailed instructions on setting up your local development environment, see [Development Environment Setup](#6.1). For testing practices and running tests, see [Testing Guide](#6.2). For CI/CD processes and release procedures, see [CI/CD Pipeline](#6.3). For code quality standards and linting tools, see [Code Quality and Standards](#6.4).

---

## Development Architecture

CVAT follows a three-tier architecture. During development, the environment is typically managed via Docker Compose using `docker-compose.yml` and `docker-compose.dev.yml` [[docker-compose.dev.yml:1-122]]().

### Natural Language to Code Entity Mapping

The following diagram bridges conceptual system components to their specific code representations.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Frontend Space"
        UI["cvat-ui (React App)"] --> Core["cvat-core (API Wrapper)"]
        Canvas["cvat-canvas (2D)"] -.-> UI
        Canvas3D["cvat-canvas3d (3D)"] -.-> UI
    end

    subgraph "Backend Space (Django)"
        Server["cvat_server"] --> Engine["cvat.apps.engine"]
        Engine --> Models["models.py (Task, Job, Project)"]
        Engine --> ViewSets["views.py (REST Endpoints)"]
        IAM["cvat.apps.iam"] --> OPA["cvat_opa (Rego Policies)"]
    end

    subgraph "Task Queue Space (RQ)"
        Worker["cvat_worker_*"] --> SimpleWorker["cvat.rqworker.SimpleWorker"]
        SimpleWorker --> Export["export_job"]
        SimpleWorker --> Import["import_job"]
    end

    UI -- "REST API" --> ViewSets
    ViewSets -- "Enqueue" --> Worker
```
**Sources:** [[.vscode/launch.json:198-207]](), [[docker-compose.dev.yml:8-92]]()

---

## Technology Stack

### Frontend Stack

| Technology | Purpose | Configuration |
|------------|---------|---------------|
| **TypeScript** | Type-safe development | `cvat-ui/tsconfig.json` |
| **React** | UI framework | [[cvat-ui/package.json:118]]() |
| **Yarn 4** | Package manager | [[site/content/en/docs/contributing/development-environment.md:69]]() |
| **Webpack 5** | Module bundler | `cvat-ui/webpack.config.js` |

The frontend is modularized into several packages managed via Yarn workspaces [[package.json:10-16]]().

### Backend Stack

| Technology | Purpose | Version/Reference |
|------------|---------|---------|
| **Python 3.10** | Primary language | [[site/content/en/docs/contributing/development-environment.md:86]]() |
| **Django** | Web framework | `cvat/requirements/base.txt` |
| **Redis** | In-memory cache/queue | [[docker-compose.dev.yml:111]]() |
| **PostgreSQL** | Primary database | [[docker-compose.dev.yml:9]]() |
| **Kvrocks** | On-disk Redis-compatible | [[docker-compose.dev.yml:115]]() |

**Sources:** [[site/content/en/docs/contributing/development-environment.md:86-90]](), [[docker-compose.dev.yml:8-122]]()

---

## Development Workflow

Developers typically use VS Code with pre-configured debug targets. The `.vscode/launch.json` file contains configurations for attaching to the server, workers, and the UI debugger [[.vscode/launch.json:1-210]]().

### Code-to-Workflow Integration
```mermaid
graph LR
    subgraph "Local Iteration"
        Edit["Edit Code"] --> Migrate["python manage.py migrate"]
        Migrate --> Run["yarn run start:cvat-ui"]
    end

    subgraph "Verification"
        Pytest["pytest tests/python"] --> Cypress["yarn run cypress:run"]
    end

    subgraph "CI/CD (GitHub Actions)"
        Main["main.yml"] --> Build["docker-build-push"]
        Build --> Test["rest_api_testing"]
    end

    Edit --> Pytest
    Cypress --> Main
```
**Sources:** [[.github/workflows/main.yml:1-138]](), [[site/content/en/docs/contributing/running-tests.md:60-80]]()

---

## Build and Packaging System

### Backend Docker Build
The backend build is a multi-stage process defined in the main `Dockerfile`. It involves compiling native dependencies like FFmpeg to support video processing [[site/content/en/docs/contributing/development-environment.md:120-140]]().

### SDK Generation
The CVAT Python SDK is automatically generated from the OpenAPI schema using `cvat-sdk/gen/generate.sh`. This is a critical step in the CI/CD pipeline to ensure the SDK remains in sync with the server API [[.github/workflows/main.yml:90-94]]().

```bash
# Manual SDK generation
./cvat-sdk/gen/generate.sh
```
**Sources:** [[.github/workflows/main.yml:93]](), [[site/content/en/docs/contributing/running-tests.md:49-54]]()

---

## Dependency Management

### Backend
Backend dependencies are split into logical groups within `cvat/requirements/`.
- `base.txt`: Core runtime requirements.
- `development.txt`: Tools for local development [[site/content/en/docs/contributing/development-environment.md:100]]().
- `testing.txt`: Requirements for running the test suite [[site/content/en/docs/contributing/running-tests.md:148]]().

### Frontend
Managed by Yarn 4 with `corepack` enabled.
```bash
corepack enable yarn
yarn --immutable
```
**Sources:** [[site/content/en/docs/contributing/development-environment.md:196-198]]()

---

## Testing Infrastructure Overview

CVAT utilizes several testing frameworks:
1.  **Pytest**: Used for REST API and SDK testing [[site/content/en/docs/contributing/running-tests.md:63]]().
2.  **Cypress**: Used for end-to-end UI testing [[site/content/en/docs/contributing/running-tests.md:41]]().
3.  **Django Test**: Used for internal app unit tests [[site/content/en/docs/contributing/running-tests.md:162]]().
4.  **OPA Test**: Rego policy testing for the IAM system [[.github/workflows/schedule.yml:133-139]]().

For more details, see the [Testing Guide](#6.2).

---

## CI/CD Overview

The CI/CD pipeline is implemented via GitHub Actions:
-   **Main CI** (`main.yml`): Runs on every PR to `develop`/`master`. Covers building, schema verification, and REST API testing [[.github/workflows/main.yml:1-8]]().
-   **Nightly CI** (`schedule.yml`): Runs daily. Performs exhaustive testing including OPA, unit tests, and E2E specs [[.github/workflows/schedule.yml:1-187]]().
-   **Publishing** (`publish-artifacts.yml`): Handles releases, pushing Docker images to Docker Hub, and publishing the SDK and CLI to PyPI [[.github/workflows/publish-artifacts.yml:1-61]]().

For more details, see the [CI/CD Pipeline](#6.3).

---

## Code Quality and Standards

CVAT enforces strict code quality through:
-   **Version Consistency**: The CI verifies version strings across the codebase [[.github/workflows/main.yml:37-39]]().
-   **Changelog Fragments**: The CI checks for the presence of changelog fragments [[.github/workflows/main.yml:40-42]]().
-   **Schema Consistency**: The CI verifies that `cvat/schema.yml` matches the current code [[.github/workflows/main.yml:97-112]]().
-   **Linters**: A suite of linters including `pylint`, `black`, `isort`, `eslint`, and `regal` for Rego policies [[.github/workflows/linters.yml:1-223]]().

For more details, see [Code Quality and Standards](#6.4).

**Sources:** [[.github/workflows/main.yml:38-42]](), [[.github/workflows/linters.yml:1-223]]()

---

