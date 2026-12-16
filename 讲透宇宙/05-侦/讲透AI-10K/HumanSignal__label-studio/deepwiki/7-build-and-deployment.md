<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSignal/label-studio · page 7 Build and Deployment · fetched 2026-11-19 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/bandit.yml](.github/workflows/bandit.yml)
- [.github/workflows/build_pypi.yml](.github/workflows/build_pypi.yml)
- [.github/workflows/build_pypi_nightly.yml](.github/workflows/build_pypi_nightly.yml)
- [.github/workflows/cicd_pipeline.yml](.github/workflows/cicd_pipeline.yml)
- [.github/workflows/delete_pr_branch.yml](.github/workflows/delete_pr_branch.yml)
- [.github/workflows/docker-build-ontop.yml](.github/workflows/docker-build-ontop.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/docker-release-promote.yml](.github/workflows/docker-release-promote.yml)
- [.github/workflows/gitleaks.yml](.github/workflows/gitleaks.yml)
- [.github/workflows/invite-check.yml](.github/workflows/invite-check.yml)
- [.github/workflows/release-cut-off-release-branch.yml](.github/workflows/release-cut-off-release-branch.yml)
- [.github/workflows/release-pipeline.yml](.github/workflows/release-pipeline.yml)
- [.github/workflows/release-set-version.yml](.github/workflows/release-set-version.yml)
- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/submodules-validator.yml](.github/workflows/submodules-validator.yml)
- [.github/workflows/test_conda.yml](.github/workflows/test_conda.yml)
- [.github/workflows/test_migrations.yml](.github/workflows/test_migrations.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/update_pip_dependency.yml](.github/workflows/update_pip_dependency.yml)
- [Dockerfile](Dockerfile)

</details>



This document explains how Label Studio is built, packaged, and deployed across different environments. It provides a high-level overview of the build system architecture, Docker multi-stage builds, CI/CD pipelines, Docker deployments, release processes, and Kubernetes deployment. Each section links to child pages for detailed technical information.

For information about local development setup and building from source, see [Development Environment Setup](#6.1). For testing infrastructure, see [Testing Infrastructure](#6.4).

---

## Build System Overview

Label Studio uses a modular multi-stage build system separating the concerns of frontend compilation, backend packaging, and production image assembly. The build produces:

- **Docker Images:** Container images for running Label Studio in various environments.
- **PyPI Packages:** Python distribution archives for pip-based installation.
- **Static Assets:** Compiled frontend bundles served by Django's staticfiles.

This design facilitates efficient caching, clean layering, and reproducible builds that ensure consistent deployments.

```mermaid
graph TB
    subgraph "Source Code"
        FRONTEND["Frontend Monorepo<br/>web/"]
        BACKEND["Backend Python<br/>label_studio/"]
        DOCKER_FILES["Docker Build Files<br/>Dockerfile, deploy/"]
    end

    subgraph "Build Stages"
        FRONTEND_BUILD["frontend-builder<br/>Node 22 + Bun"]
        BACKEND_BUILD["venv-builder<br/>Python 3.13 + uv"]
        VERSION_GEN["Version Generators<br/>version_.py, version.json"]
    end

    subgraph "Artifacts"
        DOCKER_IMAGE["Docker Image<br/>heartexlabs/label-studio"]
        PYPI_PACKAGE["PyPI Package<br/>label-studio-*.tar.gz"]
        STATIC_ASSETS["Static Assets<br/>web/dist/"]
    end

    FRONTEND --> FRONTEND_BUILD
    BACKEND --> BACKEND_BUILD
    DOCKER_FILES --> FRONTEND_BUILD
    DOCKER_FILES --> BACKEND_BUILD

    FRONTEND_BUILD --> VERSION_GEN
    BACKEND_BUILD --> VERSION_GEN

    VERSION_GEN --> DOCKER_IMAGE
    VERSION_GEN --> PYPI_PACKAGE
    FRONTEND_BUILD --> STATIC_ASSETS
```

**Sources:** [Dockerfile:8-159](), [.github/workflows/docker-build.yml:1-204](), [.github/workflows/build_pypi.yml:1-201]()

---

## Docker Multi-Stage Build

Label Studio's Dockerfile employs multi-stage builds, each responsible for a distinct part of the build and packaging process. This approach helps optimize image size and build time.

### Build Stage Architecture

```mermaid
graph TB
    subgraph "Stage 1: frontend-builder"
        FB_BASE["FROM oven/bun:1.3-alpine"]
        FB_INSTALL["bun install --frozen-lockfile"]
        FB_BUILD["bun run build"]
        FB_OUTPUT["Output: /label-studio/label_studio/core/static/js/manifest.json + web/dist/"]
    end

    subgraph "Stage 2: venv-builder"
        VB_BASE["FROM python:3.13-alpine"]
        VB_DEP_INSTALL["uv sync --frozen --no-dev --extra uwsgi"]
        VB_SOURCE_COPY["Copy label_studio source"]
        VB_STATIC_COLLECT["collectstatic --no-input"]
        VB_OUTPUT["Output: .venv/ environment"]
    end

    subgraph "Stage 3: version-generator"
        VG_RUN["python label_studio/core/version.py"]
        VG_OUTPUT["Output: version_.py"]
    end

    subgraph "Stage 4: production"
        PROD_BASE["FROM python:3.13-alpine"]
        PROD_PACK["Copy venv, static assets, version files"]
        PROD_NGINX["Nginx configuration and permissions"]
        PROD_RUN["User 1001, expose 8080, entrypoint: docker-entrypoint.sh"]
    end

    FB_BASE --> FB_INSTALL --> FB_BUILD --> FB_OUTPUT
    VB_BASE --> VB_DEP_INSTALL --> VB_SOURCE_COPY --> VB_STATIC_COLLECT --> VB_OUTPUT
    VG_RUN --> VG_OUTPUT
    
    FB_OUTPUT --> PROD_PACK
    VB_OUTPUT --> PROD_PACK
    VG_OUTPUT --> PROD_PACK

    PROD_BASE --> PROD_PACK --> PROD_NGINX --> PROD_RUN
```

### Stage 1: Frontend Builder
- Based on `oven/bun:1.3-alpine` for fast JavaScript and asset compilation.
- Installs frontend dependencies with `bun install --frozen-lockfile`.
- Builds static assets into the `web/dist/` directory and generates a manifest for Django [Dockerfile:22-47]().

### Stage 2: Python Virtual Environment Builder
- Uses the official Python 3.13 Alpine image.
- Installs OS-level build dependencies (e.g., `build-base`, `python3-dev`) and `uv` Python environment manager.
- Copies Label Studio Python source code.
- Installs production dependencies with `uv sync --frozen --no-dev --extra uwsgi`.
- Runs Django’s `collectstatic` command to gather static assets for production [Dockerfile:48-104]().

### Stage 3: Version Generator
- Executes Python script `label_studio/core/version.py` to generate build metadata (`version_.py`) embedding versions, commit info, and timestamps [Dockerfile:141-152]().

### Stage 4: Production Image Assembly
- Starts from Python 3.13 Alpine minimal image.
- Adds Label Studio code, Python virtual environment, frontend static files, and version metadata.
- Installs required packages including Nginx for production static file serving.
- Configures file ownership and permissions (user `1001`).
- Exposes port `8080` and sets `docker-entrypoint.sh` as entrypoint to launch the server [Dockerfile:105-159]().

**Sources:** [Dockerfile:1-159]()

---

## CI/CD Pipeline Architecture

Label Studio’s automated CI/CD pipeline runs on GitHub Actions and orchestrates testing, building, lint checks, and release preparation.

### Key Features

- **Change Detection:** Uses `dorny/paths-filter` to detect what parts of the codebase changed and trigger only relevant jobs for backend, frontend, Docker, or database migrations.
- **Linting and Static Analysis:** Runs `bandit` for security checks, `ruff` for Python code styles, and `biome` for frontend linting.
- **Testing:** Executes tests with pytest on multiple Python versions and databases (SQLite, PostgreSQL), also runs Windows tests and Conda environment tests.
- **Docker Builds:** Triggers multi-architecture (`amd64` and `arm64`) Docker image builds with build caching and metadata injection.
- **Artifact Publishing:** Pushes Docker images to Docker Hub, uploads Python packages to PyPI, and attaches artifacts to GitHub releases [cicd_pipeline.yml:25-210](), [.github/workflows/docker-build.yml:1-204](), [.github/workflows/tests.yml:1-194]().

```mermaid
graph TB
    CHANGES["PathChanges Detector<br/>dorny/paths-filter"]
    LINTERS["Bandit, Ruff, Biome"]
    TESTS["Pytest on SQLite/PostgreSQL, Conda, Windows"]
    DOCKER_BUILD["Docker multi-arch Build"]
    ARTIFACTS["Docker Hub, PyPI, GitHub Releases"]

    CHANGES --> LINTERS
    CHANGES --> TESTS
    CHANGES --> DOCKER_BUILD
    DOCKER_BUILD --> ARTIFACTS
    TESTS --> ARTIFACTS
```

**Sources:** [.github/workflows/cicd_pipeline.yml:25-210](), [.github/workflows/docker-build.yml:1-204](), [.github/workflows/tests.yml:1-194]()

---

## Docker Deployment

Label Studio supports flexible Docker-based deployment options for local development, staging, or production environments.

- **Docker Compose Setup:** The provided `docker-compose.yml` orchestrates services for Label Studio backend (uWSGI), Nginx as reverse proxy, and PostgreSQL database.
- **Environment Variables:** Supports configuration of ports, database URLs, cache, and data volumes.
- **Entrypoint Scripts:** Initialize the environment and launch Label Studio via `docker-entrypoint.sh`.
- **Production Image:** Optimized via multi-stage build with static asset serving by Nginx, correct file ownership, and minimal runtime dependencies.

These deployment strategies simplify running Label Studio across different infrastructures including local machines, cloud VMs, or container orchestration systems.

For in-depth deployment instructions with environment variable options, volume mounts, and Nginx configuration, see the [Docker Deployment](#7.2) child page.

**Sources:** [Dockerfile:105-159](), [.github/workflows/docker-build.yml:80-160]()

---

## Release Process

Label Studio’s release workflows are managed via GitHub Actions to automate versioning, artifactory updates, and cross-channel distribution.

### Main Components

1. **Docker Image Promotion:**  
   - Uses `docker-release-promote.yml` to retag, verify, and publish Docker images for multiple architectures under official release tags.

2. **PyPI Package Build and Upload:**  
   - Employs `build_pypi.yml` to update version metadata, build frontend assets and Python source/binary distributions, optionally upload to PyPI or Test PyPI, and upload artifacts to GitHub releases.

3. **Homebrew Tap Update:**  
   - Automatically triggers Homebrew formula updates for MacOS package managers on release completion.

4. **Helm Chart Version Bumping:**  
   - Synchronizes Kubernetes Helm charts with Docker image tags via an automated workflow.

5. **Nightly Builds:**  
   - Builds nightly prerelease versions reflecting latest code from default branch with changelog and prerelease flags for early testing.

6. **Notifications:**  
   - Failure notifications are sent to Slack channels for operational awareness.

This comprehensive pipeline ensures reliable release automation, version consistency, and artifact traceability across distributions.

For the detailed release workflow and versioning mechanisms, see the [Release Process](#7.4) child page.

**Sources:** [.github/workflows/release-pipeline.yml:1-179](), [.github/workflows/build_pypi_nightly.yml:1-150](), [.github/workflows/docker-release-promote.yml:1-199]()

---

## Kubernetes Deployment

Label Studio supports scalable deployment on Kubernetes clusters using Helm charts.

- Helm packages all necessary components such as deployments, services, ingress rules, persistent volume claims, and config maps.
- Charts allow customization for ingress controllers, TLS, storage backends, and airgapped installation scenarios.
- Enterprise options include multi-tenancy, high availability, and monitoring integration.
- The release pipeline automatically updates Helm chart versions synchronized with Docker image releases.

For detailed Helm chart usage, configuration options, and deployment guides, see the [Kubernetes Deployment](#7.5) child page.

**Sources:** [.github/workflows/release-pipeline.yml:147-155]()

---

## Child Pages

For comprehensive technical details on specific build and deployment topics, see the following child pages:

- [Build System](#7.1) — Multi-stage Dockerfile breakdown, frontend build with Bun, Python packaging with uv, version generation, and build optimization.
- [Docker Deployment](#7.2) — Docker Compose setup, environment variables, entrypoint scripts, Nginx configuration, cloud image variants, and production deployment instructions.
- [CI/CD Pipeline](#7.3) — GitHub Actions workflows for code linting, tests, multi-arch Docker builds, quality gates, and artifact publishing.
- [Release Process](#7.4) — Release branch workflow, version management, changelog generation, PyPI publishing, Docker image promotion, Homebrew taps, and Helm chart updates.
- [Kubernetes Deployment](#7.5) — Helm chart installation, customization through values, ingress setup, persistent storage, airgapped installs, and enterprise deployment patterns.

---

This high-level overview connects build and deployment subsystems, showing Label Studio’s journey from source code through automated pipelines to diverse production deployment targets.

---

Sources:  
[Dockerfile:1-159](), [.github/workflows/docker-build.yml:1-204](), [.github/workflows/docker-release-promote.yml:1-199](), [.github/workflows/build_pypi.yml:1-201](), [.github/workflows/release-pipeline.yml:1-179](), [.github/workflows/cicd_pipeline.yml:25-210](), [.github/workflows/tests.yml:1-194](), [.github/workflows/build_pypi_nightly.yml:1-150]()

---

