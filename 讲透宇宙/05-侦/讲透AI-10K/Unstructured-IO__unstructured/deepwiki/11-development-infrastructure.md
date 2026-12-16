<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 11 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/base-cache/action.yml](.github/actions/base-cache/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/ingest-test-fixtures-update-pr.yml](.github/workflows/ingest-test-fixtures-update-pr.yml)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [scripts/docker-build.sh](scripts/docker-build.sh)
- [scripts/docker-smoke-test.sh](scripts/docker-smoke-test.sh)
- [scripts/performance/benchmark-local.sh](scripts/performance/benchmark-local.sh)
- [scripts/performance/benchmark.sh](scripts/performance/benchmark.sh)
- [scripts/performance/get-stats-name.sh](scripts/performance/get-stats-name.sh)
- [scripts/setup_al2.sh](scripts/setup_al2.sh)
- [scripts/setup_ubuntu.sh](scripts/setup_ubuntu.sh)
- [scripts/shellcheck.sh](scripts/shellcheck.sh)
- [scripts/version-sync.sh](scripts/version-sync.sh)
- [test_unstructured_ingest/.gitignore](test_unstructured_ingest/.gitignore)

</details>



## Purpose and Scope

This document provides an overview of the development, build, and deployment infrastructure for the `unstructured` repository. It covers the dependency management system using `uv`, build automation via `Makefile`, CI/CD pipelines implemented in GitHub Actions, and the Docker containerization strategy. For detailed information on specific topics, see:

*   **[Dependency Management](#11.1)** — `pyproject.toml` structure, core vs. optional dependencies (extras system), `uv.lock` for reproducibility, and `requires_dependencies` decorator.
*   **[Build System and CI/CD](#11.2)** — `Makefile` targets, GitHub Actions workflows (setup, lint, test matrices), Python version testing, and evaluation-metrics integration.
*   **[Docker and Deployment](#11.3)** — `Dockerfile` structure with `wolfi-base`, `docker-build`/`docker-test` scripts, `docker-smoke-test` validation, multi-arch builds, and Quay.io publishing.
*   **[Environment Setup Scripts](#11.4)** — `setup_ubuntu.sh` and `setup_al2.sh` for provisioning development environments with `pyenv`, Tesseract, LibreOffice, and other system dependencies.

## Infrastructure Architecture

The development infrastructure consists of interconnected layers that support local development, automated testing, and production deployment. The system uses `uv` for fast dependency resolution and locking [Makefile:15-21](), comprehensive testing across Python versions 3.11, 3.12, and 3.13 [.github/workflows/ci.yml:17-19](), and automated multi-architecture Docker builds [.github/workflows/docker-publish.yml:23-31]().

**Infrastructure Architecture Diagram**

```mermaid
graph TB
    subgraph LocalDev["Local Development"]
        MAKE["Makefile targets"]
        UV["uv package manager"]
        VENV[".venv/ virtual environment"]
        
        MAKE --> UV
        UV --> VENV
    end
    
    subgraph DepMgmt["Dependency Management"]
        PYPROJECT["pyproject.toml"]
        UV_LOCK["uv.lock"]
        EXTRAS["optional-dependencies"]
        
        PYPROJECT --> UV_LOCK
        PYPROJECT --> EXTRAS
    end
    
    subgraph CICD["CI/CD Pipeline (.github/workflows/ci.yml)"]
        SETUP_JOB["setup"]
        LINT_JOB["lint (ruff)"]
        TEST_UNIT["test_unit"]
        TEST_EXTRAS["test_unit_dependency_extras"]
        TEST_INGEST["test_ingest_src"]
        
        SETUP_JOB --> LINT_JOB
        LINT_JOB --> TEST_UNIT
        LINT_JOB --> TEST_INGEST
        TEST_UNIT --> TEST_EXTRAS
    end
    
    subgraph DockerEnv["Docker & Deployment"]
        DOCKERFILE["Dockerfile (Wolfi-base)"]
        QUAY["quay.io/unstructured-io/unstructured"]
        SMOKE["docker-smoke-test.sh"]
        
        DOCKERFILE --> SMOKE
        SMOKE --> QUAY
    end
    
    UV_LOCK --> MAKE
    MAKE --> DOCKERFILE
```

**Sources:** [Makefile:1-201](), [.github/workflows/ci.yml:1-110](), [Dockerfile:1-119](), [.github/workflows/docker-publish.yml:9-11]()

## Dependency Management with uv

The project utilizes `uv` for high-performance dependency management. All requirements are defined in `pyproject.toml`. The system differentiates between core requirements, optional extras (e.g., `pdf`, `docx`, `xlsx`), and specialized test groups. CI workflows use `uv sync --locked` to ensure environment reproducibility across different matrix jobs [.github/workflows/ci.yml:135-136]().

**Dependency and Build Entity Mapping**

```mermaid
graph TD
    subgraph ConfigFiles["Configuration Files"]
        PYPROJ["pyproject.toml"]
        UVLOCK["uv.lock"]
        RENOVATE["renovate.json5"]
    end

    subgraph BuildCommands["Build Commands (Makefile)"]
        INSTALL["make install (uv sync)"]
        LOCK["make lock (uv lock --upgrade)"]
    end

    subgraph CI_Actions["CI Actions"]
        BASE_CACHE[".github/actions/base-cache"]
        UV_SETUP["astral-sh/setup-uv"]
    end

    PYPROJ --> UVLOCK
    UVLOCK --> INSTALL
    RENOVATE --> PYPROJ
    UV_SETUP --> BASE_CACHE
    BASE_CACHE --> INSTALL
```

**Sources:** [Makefile:13-22](), [.github/actions/base-cache/action.yml:10-22](), [.github/workflows/ci.yml:123-136]()

For details, see **[Dependency Management](#11.1)**.

## Build System and CI/CD

The `Makefile` serves as the primary interface for development tasks, wrapping `uv` commands for installation, linting, and testing [Makefile:13-134](). The CI pipeline in `.github/workflows/ci.yml` executes these targets across a matrix of Python versions and dependency configurations [.github/workflows/ci.yml:73-77]().

### Key Makefile Targets
*   `make install`: Synchronizes the environment with all extras and groups [Makefile:15-16]().
*   `make test`: Runs the full suite using `pytest -n auto` for parallelism [Makefile:32-36]().
*   `make check`: Executes `ruff` for linting and formatting, and verifies version synchronization [Makefile:94-95]().
*   `make version-sync`: Updates `unstructured/__version__.py` based on `CHANGELOG.md` [Makefile:125-128]().

**Sources:** [Makefile:1-134](), [.github/workflows/ci.yml:41-101](), [scripts/version-sync.sh:1-172]()

For details, see **[Build System and CI/CD](#11.2)**.

## Docker and Deployment

The project provides a production-ready `Dockerfile` based on `cgr.dev/chainguard/wolfi-base` [Dockerfile:1](). It includes system dependencies like `tesseract`, `poppler`, and `libreoffice` [Dockerfile:17-19](). A significant optimization involves replacing standard OpenCV wheels with a custom build to mitigate CVEs [Dockerfile:80-114]().

### Deployment Workflow
1.  **Build**: `scripts/docker-build.sh` creates the image using BuildKit with platform support [scripts/docker-build.sh:7-15]().
2.  **Verify**: `scripts/docker-smoke-test.sh` starts the container and runs local ingest tests to ensure runtime stability [scripts/docker-smoke-test.sh:17-47]().
3.  **Publish**: Multi-arch manifests (amd64/arm64) are pushed to Quay.io, tagged with the short SHA and package version [.github/workflows/docker-publish.yml:99-107]().

**Sources:** [Dockerfile:1-119](), [scripts/docker-build.sh:1-19](), [scripts/docker-smoke-test.sh:1-48](), [.github/workflows/docker-publish.yml:1-108]()

For details, see **[Docker and Deployment](#11.3)**.

## Environment Setup Scripts

To facilitate onboarding, the repository includes shell scripts to provision system-level dependencies on various Linux distributions. These scripts install necessary binary packages such as `libmagic`, `poppler-utils`, and `tesseract-ocr` [scripts/setup_ubuntu.sh:82-95]().

*   `scripts/setup_ubuntu.sh`: Configures Ubuntu environments, including `pyenv` for Python version management and PPA repositories for Tesseract 5 [scripts/setup_ubuntu.sh:50-77, 91]().
*   `scripts/setup_al2.sh`: Provides similar provisioning for Amazon Linux 2 environments.
*   `scripts/initialize-libreoffice.sh`: A helper used during Docker builds to ensure `soffice` works correctly for non-root users [Dockerfile:64-66]().

**Sources:** [scripts/setup_ubuntu.sh:1-101](), [Dockerfile:46, 64-66]()

For details, see **[Environment Setup Scripts](#11.4)**.

---

