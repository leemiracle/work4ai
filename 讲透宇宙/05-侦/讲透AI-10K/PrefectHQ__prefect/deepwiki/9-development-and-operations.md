<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/prefect · page 9 Development and Operations · fetched 2026-11-19 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agents-md-sync/SKILL.md](.claude/skills/agents-md-sync/SKILL.md)
- [.claude/skills/document-changes/SKILL.md](.claude/skills/document-changes/SKILL.md)
- [.github/codeql-config.yml](.github/codeql-config.yml)
- [.github/workflows/agents-md-update.yml](.github/workflows/agents-md-update.yml)
- [.github/workflows/api-compatibility-tests.yaml](.github/workflows/api-compatibility-tests.yaml)
- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/codspeed-benchmarks.yaml](.github/workflows/codspeed-benchmarks.yaml)
- [.github/workflows/docker-images.yaml](.github/workflows/docker-images.yaml)
- [.github/workflows/docs-broken-links.yaml](.github/workflows/docs-broken-links.yaml)
- [.github/workflows/docs-update.yml](.github/workflows/docs-update.yml)
- [.github/workflows/helm-chart-release.yaml](.github/workflows/helm-chart-release.yaml)
- [.github/workflows/integration-package-release.yaml](.github/workflows/integration-package-release.yaml)
- [.github/workflows/integration-package-tests.yaml](.github/workflows/integration-package-tests.yaml)
- [.github/workflows/integration-tests.yaml](.github/workflows/integration-tests.yaml)
- [.github/workflows/k8s-integration-tests.yaml](.github/workflows/k8s-integration-tests.yaml)
- [.github/workflows/markdown-tests.yaml](.github/workflows/markdown-tests.yaml)
- [.github/workflows/nightly-release.yaml](.github/workflows/nightly-release.yaml)
- [.github/workflows/notify-on-failure.yaml](.github/workflows/notify-on-failure.yaml)
- [.github/workflows/npm_update_latest_prefect.yaml](.github/workflows/npm_update_latest_prefect.yaml)
- [.github/workflows/prefect-aws-docker-images.yaml](.github/workflows/prefect-aws-docker-images.yaml)
- [.github/workflows/prefect-aws-docker-test.yaml](.github/workflows/prefect-aws-docker-test.yaml)
- [.github/workflows/prefect-azure-docker-images.yaml](.github/workflows/prefect-azure-docker-images.yaml)
- [.github/workflows/prefect-azure-docker-test.yaml](.github/workflows/prefect-azure-docker-test.yaml)
- [.github/workflows/prefect-client-publish.yaml](.github/workflows/prefect-client-publish.yaml)
- [.github/workflows/prefect-client.yaml](.github/workflows/prefect-client.yaml)
- [.github/workflows/prefect-gcp-docker-images.yaml](.github/workflows/prefect-gcp-docker-images.yaml)
- [.github/workflows/prefect-gcp-docker-test.yaml](.github/workflows/prefect-gcp-docker-test.yaml)
- [.github/workflows/proxy-test.yaml](.github/workflows/proxy-test.yaml)
- [.github/workflows/python-package.yaml](.github/workflows/python-package.yaml)
- [.github/workflows/python-tests.yaml](.github/workflows/python-tests.yaml)
- [.github/workflows/sqlite-builder.yaml](.github/workflows/sqlite-builder.yaml)
- [.github/workflows/static-analysis.yaml](.github/workflows/static-analysis.yaml)
- [.github/workflows/time-docker-build.yaml](.github/workflows/time-docker-build.yaml)
- [.github/workflows/ui-tests.yml](.github/workflows/ui-tests.yml)
- [.github/workflows/ui-v2-checks.yml](.github/workflows/ui-v2-checks.yml)
- [.github/workflows/validate_worker_metadata.yaml](.github/workflows/validate_worker_metadata.yaml)
- [.github/workflows/windows-tests.yaml](.github/workflows/windows-tests.yaml)
- [Dockerfile](Dockerfile)
- [Dockerfile.sqlite-builder](Dockerfile.sqlite-builder)
- [benches/README.md](benches/README.md)
- [benches/bench_cli.py](benches/bench_cli.py)
- [benches/bench_flows.py](benches/bench_flows.py)
- [benches/bench_import.py](benches/bench_import.py)
- [benches/bench_tasks.py](benches/bench_tasks.py)
- [benches/cli-bench.toml](benches/cli-bench.toml)
- [client/Dockerfile](client/Dockerfile)
- [client/prefect-cli-stub](client/prefect-cli-stub)
- [scripts/run-integration-flows.py](scripts/run-integration-flows.py)
- [scripts/validate_collection_view_content.py](scripts/validate_collection_view_content.py)
- [src/integrations/prefect-azure/Dockerfile](src/integrations/prefect-azure/Dockerfile)
- [src/integrations/prefect-gcp/Dockerfile](src/integrations/prefect-gcp/Dockerfile)
- [src/prefect/cli/__init__.py](src/prefect/cli/__init__.py)
- [tests/test_import_smoke.py](tests/test_import_smoke.py)

</details>





This page provides an overview of the development and operations infrastructure used to develop, test, and release Prefect. The system encompasses four major areas:

- **CI/CD Pipeline** ([CI/CD Pipeline](#9.1)): GitHub Actions workflows for automated testing, building, and publishing.
- **Development Tools** ([Development Tools](#9.2)): Local development tools including the `prefect dev` CLI, hot-reloading, and environment management.
- **Testing Infrastructure** ([Testing Infrastructure](#9.3)): Pytest-based infrastructure with specialized fixtures for databases, clients, and API servers.
- **Documentation System** ([Documentation System](#9.4)): MkDocs and Mintlify-based documentation with automated API reference and schema generation.

These systems work together to ensure code quality, enable rapid development, and automate the distribution of Prefect artifacts.

## System Architecture

The development lifecycle is anchored by `uv` for dependency management and GitHub Actions for validation. Local development is supported by native CLI commands that orchestrate UI and API services.

**Development Lifecycle Architecture**

```mermaid
graph TB
    subgraph "Local Development"
        DEV["Developer"]
        PRECOMMIT["pre-commit hooks"]
        PREFECT_DEV["prefect dev commands"]
    end
    
    subgraph "CI/CD Pipeline (9.1)"
        TESTS["python-tests.yaml"]
        STATIC["static-analysis.yaml"]
        INTEGRATION["integration-tests.yaml"]
        DOCKER["docker-images.yaml"]
        PYPI["python-package.yaml"]
    end
    
    subgraph "Development Tools (9.2)"
        JUST["justfile tasks"]
        UV["uv dependency manager"]
        SCRIPTS["scripts/ utilities"]
    end
    
    subgraph "Testing (9.3)"
        CONFTEST["conftest.py fixtures"]
        DB_FIX["database fixtures"]
        CLIENT_FIX["client fixtures"]
    end
    
    subgraph "Documentation (9.4)"
        MINTLIFY["Mintlify / MkDocs"]
        SCHEMA_GEN["OpenAPI generation"]
    end
    
    DEV --> PRECOMMIT
    DEV --> PREFECT_DEV
    PRECOMMIT --> TESTS
    
    TESTS --> PYPI
    DOCKER --> IMAGES["Docker Hub"]
    
    PREFECT_DEV --> UV
    UV --> TESTS
    PYTEST["pytest"] --> TESTS
    CONFTEST --> PYTEST
    
    PREFECT_DEV --> SCHEMA_GEN
    SCHEMA_GEN --> MINTLIFY
```

**Sources:** [.github/workflows/python-tests.yaml:1-34](), [.github/workflows/static-analysis.yaml:1-25](), [.github/workflows/benchmarks.yaml:40-49]()

## CI/CD Pipeline Overview

The CI/CD pipeline consists of multiple GitHub Actions workflows that run on pull requests and releases. For details, see [CI/CD Pipeline](#9.1).

| Workflow | Purpose | Trigger |
|----------|---------|---------|
| `python-tests.yaml` | Unit and integration tests across Python 3.10-3.14 | PR, push to main [.github/workflows/python-tests.yaml:8-30]() |
| `static-analysis.yaml` | Pre-commit checks and Pyright type checking | PR, push to main [.github/workflows/static-analysis.yaml:3-9]() |
| `integration-tests.yaml` | End-to-end flow and client compatibility tests | PR, push to main [.github/workflows/integration-tests.yaml:4-25]() |
| `docker-images.yaml` | Build multi-arch images for `prefect` and `prefect-client` | Release events [.github/workflows/docker-images.yaml:3-20]() |
| `benchmarks.yaml` | Performance regression and CLI startup benchmarks | PR, push to main [.github/workflows/benchmarks.yaml:6-18]() |
| `nightly-release.yaml` | Automated development releases | Daily schedule [.github/workflows/nightly-release.yaml:3-7]() |
| `windows-tests.yaml` | Windows-specific tests, including UNC paths | PR, workflow_dispatch [.github/workflows/windows-tests.yaml:3-27]() |
| `integration-package-tests.yaml` | Tests for integration packages (e.g., `prefect-aws`, `prefect-dbt`) | PR, push to main [.github/workflows/integration-package-tests.yaml:3-15]() |

**Sources:** [.github/workflows/python-tests.yaml:151-160](), [.github/workflows/static-analysis.yaml:69-96](), [.github/workflows/docker-images.yaml:22-40](), [.github/workflows/benchmarks.yaml:1-25](), [.github/workflows/windows-tests.yaml:3-27](), [.github/workflows/integration-package-tests.yaml:3-15]()

## Development Tools Overview

The `prefect dev` CLI provides commands for local development, including hot-reloading for both the API and UI. For details, see [Development Tools](#9.2).

**prefect dev Command Structure**

```mermaid
graph TB
    subgraph "prefect dev [command]"
        BUILD_UI["build-ui"]
        UI_DEV["ui"]
        API_DEV["api"]
        START["start"]
        BUILD_IMAGE["build-image"]
    end
    
    subgraph "UI Tooling"
        NPM_CI["npm ci"]
        VITE["Vite / npm run build"]
    end
    
    subgraph "API Tooling"
        UVICORN["uvicorn --factory"]
        WATCH["watchfiles"]
        SERVER_FACTORY["prefect.server.api.server:create_app"]
    end
    
    BUILD_UI --> NPM_CI
    UI_DEV --> VITE
    
    API_DEV --> UVICORN
    UVICORN --> WATCH
    WATCH --> SERVER_FACTORY
    
    START --> UI_DEV
    START --> API_DEV
```

**Sources:** [Dockerfile:40-45](), [Dockerfile:65-70](), [.github/workflows/python-package.yaml:43-47](), [.github/workflows/integration-package-tests.yaml:87-89]()

## Testing Infrastructure Overview

Prefect utilizes a comprehensive testing suite powered by `pytest`. The infrastructure provides fixtures for ephemeral API servers, database sessions, and authenticated clients. For details, see [Testing Infrastructure](#9.3).

The test suite is partitioned to allow parallel execution in CI:
- **Server Tests**: Core API logic and background services [.github/workflows/python-tests.yaml:88-89]().
- **Database Tests**: SQLAlchemy models and migrations across SQLite and Postgres [.github/workflows/python-tests.yaml:90-91]().
- **Orchestration Tests**: State machine transitions and orchestration policies [.github/workflows/python-tests.yaml:92-95]().
- **Client Tests**: SDK functionality and CLI commands [.github/workflows/python-tests.yaml:96-150]().
- **Windows Tests**: Specific tests for Windows compatibility, including UNC paths [.github/workflows/windows-tests.yaml:69-78]().
- **Integration Package Tests**: Tests for individual integration packages, run conditionally based on changes [.github/workflows/integration-package-tests.yaml:61-182]().

**Sources:** [.github/workflows/python-tests.yaml:87-150](), [.github/workflows/integration-tests.yaml:101-108](), [.github/workflows/windows-tests.yaml:67-71](), [.github/workflows/integration-package-tests.yaml:61-182]()

## Documentation System Overview

The documentation system manages both user-facing guides and technical API references. For details, see [Documentation System](#9.4).

Automated documentation tasks include:
1. **Static Analysis**: Documentation consistency is checked during pre-commit [.github/workflows/static-analysis.yaml:54-56]().
2. **Schema Generation**: OpenAPI schemas are generated to support Mintlify/MkDocs builds.
3. **Markdown Validation**: Workflows verify link integrity and formatting [.github/workflows/markdown-tests.yaml:1-10]().

**Sources:** [.github/workflows/static-analysis.yaml:48-56](), [.github/workflows/markdown-tests.yaml:1-10]()

## Build and Release Artifacts

The release process produces multiple artifacts distributed through PyPI and Docker Hub.

**Artifact Distribution Mapping**

| Artifact | Source File / Workflow | Destination |
|----------|------------------------|-------------|
| `prefect` (sdist/wheel) | `.github/workflows/python-package.yaml` | PyPI [.github/workflows/python-package.yaml:53-65]() |
| `prefect-client` (sdist/wheel) | `.github/workflows/prefect-client-publish.yaml` | PyPI |
| `prefecthq/prefect` (Docker) | `Dockerfile` | Docker Hub [.github/workflows/docker-images.yaml:123-142]() |
| `prefecthq/prefect-client` (Docker) | `client/Dockerfile` | Docker Hub [.github/workflows/docker-images.yaml:127-127]() |
| Integration Packages | `.github/workflows/integration-package-release.yaml` | PyPI [.github/workflows/integration-package-release.yaml:100-118]() |

**Sources:** [.github/workflows/python-package.yaml:60-64](), [.github/workflows/docker-images.yaml:123-141](), [.github/workflows/integration-package-release.yaml:1-7](), [Dockerfile:1-24](), [client/Dockerfile:1-10]()

---

