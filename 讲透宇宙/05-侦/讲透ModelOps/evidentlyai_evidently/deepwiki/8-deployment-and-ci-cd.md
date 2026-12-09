<!-- source: DeepWiki mcp.deepwiki.com · repo evidentlyai/evidently · page 8 Deployment and CI/CD · fetched 2026-11-28 -->

# Deployment and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/share-actions/generate-api-reference/action.yml](.github/share-actions/generate-api-reference/action.yml)
- [.github/share-actions/get-bikes-dataset-cached/action.yml](.github/share-actions/get-bikes-dataset-cached/action.yml)
- [.github/share-actions/get-scipy-datasets/action.yml](.github/share-actions/get-scipy-datasets/action.yml)
- [.github/share-actions/ui-node-pnpm-install/action.yml](.github/share-actions/ui-node-pnpm-install/action.yml)
- [.github/share-actions/ui-types-from-backend/action.yml](.github/share-actions/ui-types-from-backend/action.yml)
- [.github/workflows/deploy-artifacts-to-github-pages.yml](.github/workflows/deploy-artifacts-to-github-pages.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/examples.yml](.github/workflows/examples.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [docker/Dockerfile.service](docker/Dockerfile.service)
- [docker/Dockerfile.service.dev](docker/Dockerfile.service.dev)
- [requirements.dev.txt](requirements.dev.txt)
- [requirements.min.txt](requirements.min.txt)
- [src/evidently/ui/utils.py](src/evidently/ui/utils.py)
- [tests/test_setup.py](tests/test_setup.py)

</details>



This document covers the deployment and continuous integration/continuous deployment (CI/CD) infrastructure for Evidently. It details the automated build pipelines, Docker containerization, package distribution, and release management processes.

For information about the command line interface for local development and deployment operations, see [Command Line Interface](#7). For development setup and contribution workflows, see [Developer Guide](#9).

## CI/CD Pipeline Architecture

Evidently uses GitHub Actions for all CI/CD operations, with multiple specialized workflows handling different aspects of the build and deployment process.

```mermaid
graph TB
    subgraph "Trigger Events"
        A["push_to_main"]
        B["pull_request"]
        C["tag_push (v**)"]
        D["schedule_daily"]
        E["manual_dispatch"]
    end
    
    subgraph "CI Workflows [.github/workflows/]"
        F["main.yml"]
        G["ui.yml"] 
        H["examples.yml"]
    end
    
    subgraph "Release & Deployment"
        I["release.yml"]
        J["docker.yml"]
        K["deploy-artifacts-to-github-pages.yml"]
    end
    
    subgraph "Build Outputs"
        L["PyPI Package"]
        M["Docker Images"]
        N["GitHub Releases"]
        O["API Reference (GH Pages)"]
    end
    
    A --> F
    B --> F
    B --> G
    C --> I
    D --> H
    E --> J
    F --> K
    
    I --> L
    I --> M
    I --> N
    I --> O
    J --> M
    K --> O
```

**Main CI/CD Pipeline Architecture**

The system implements a multi-stage pipeline with the following key workflows:

- **`main.yml`**: Primary CI pipeline for Python code testing, linting, and building [.github/workflows/main.yml:1-187]().
- **`ui.yml`**: UI-specific testing, type checking, and asset building [.github/workflows/ui.yml:1-238]().
- **`release.yml`**: Automated release to PyPI and Docker Hub on version tags [.github/workflows/release.yml:1-181]().
- **`docker.yml`**: Manual Docker image publishing [.github/workflows/docker.yml:1-26]().
- **`examples.yml`**: Daily testing of example notebooks [.github/workflows/examples.yml:1-52]().
- **`deploy-artifacts-to-github-pages.yml`**: Deploys documentation and test reports [.github/workflows/deploy-artifacts-to-github-pages.yml:1-87]().

For details, see [CI/CD Pipelines](#8.1).

Sources: [.github/workflows/main.yml:1-187](), [.github/workflows/release.yml:1-181](), [.github/workflows/examples.yml:1-52](), [.github/workflows/docker.yml:1-26](), [.github/workflows/deploy-artifacts-to-github-pages.yml:1-87]()

## Docker and Production Deployment

Evidently provides official Docker images for the monitoring service. The build process uses `docker/Dockerfile.service` as the primary production target.

```mermaid
graph LR
    subgraph "Source Entities"
        PY["pyproject.toml"]
        SRC["src/evidently"]
        APP["app/ (Working Dir)"]
    end

    subgraph "Docker Build Process [Dockerfile.service]"
        B1["FROM python:3.11-slim"]
        B2["pip install .[sql]"]
        B3["ENTRYPOINT evidently ui"]
    end

    subgraph "Deployment Environments"
        D1["Local Docker"]
        D2["Kubernetes / Cloud"]
        D3["Docker Hub (evidently/evidently-service)"]
    end

    PY --> B2
    SRC --> B2
    B1 --> B2
    B2 --> B3
    B3 --> D1
    B3 --> D2
    B3 --> D3
```

**Docker Build and Deployment Flow**

### Docker Configuration
- **Production Image**: Uses `python:3.11-slim-bookworm` as the base [docker/Dockerfile.service:1](). It installs the package with extras like `[sql]` for database support [docker/Dockerfile.service:5-25]().
- **Entrypoint**: The container runs `evidently ui --host 0.0.0.0` by default [docker/Dockerfile.service:32]().
- **Development Image**: A separate `docker/Dockerfile.service.dev` exists for local testing with build tools included [docker/Dockerfile.service.dev:1-30]().

### Deployment Links
The UI utility functions provide templates for generating links to running services and reports, which are often used in CI/CD comments or internal dashboards [src/evidently/ui/utils.py:78-138]().

Sources: [docker/Dockerfile.service:1-33](), [docker/Dockerfile.service.dev:1-31](), [src/evidently/ui/utils.py:78-138]()

## Release Management

The release process is triggered by pushing a version tag (e.g., `v0.5.0`). 

1. **Version Verification**: The `check` job ensures the Git tag matches the version in `src/evidently/_version.py` [.github/workflows/release.yml:20-29]().
2. **Distribution**: Uses `uv build` to create binary wheels and source tarballs [.github/workflows/release.yml:43-46]().
3. **Publishing**: 
    - **PyPI**: Published via `pypa/gh-action-pypi-publish` [.github/workflows/release.yml:72-73]().
    - **Docker Hub**: Multi-platform images (`linux/amd64`, `linux/arm64`) are pushed to `evidently/evidently-service` [.github/workflows/release.yml:108-111]().
4. **Documentation**: Triggers the API reference generation and deployment to GitHub Pages [.github/workflows/release.yml:113-158]().

Sources: [.github/workflows/release.yml:1-181](), [src/evidently/_version.py]()

## API Reference Generation

Evidently maintains technical documentation via automated API reference generation. This process uses `pdoc` to extract documentation from the Python source code and applies a custom theme.

- **Automation**: The `generate-api-reference` job runs during releases and CI [.github/workflows/release.yml:113-133]().
- **Deployment**: Artifacts are uploaded and deployed to the `gh-pages` branch [.github/workflows/deploy-artifacts-to-github-pages.yml:24-31]().

For details, see [API Reference Generation](#8.2).

Sources: [.github/workflows/release.yml:113-158](), [.github/workflows/deploy-artifacts-to-github-pages.yml:1-87]()

## Dependency Specifications

The project maintains separate requirement files to ensure stability across different environments:

- **`requirements.min.txt`**: Defines the absolute minimum versions for core functionality, including `pandas`, `scikit-learn`, and `pydantic` [requirements.min.txt:1-37]().
- **`requirements.dev.txt`**: Includes testing and linting tools like `pytest`, `mypy`, and `ruff` [requirements.dev.txt:1-30]().

Sources: [requirements.min.txt:1-37](), [requirements.dev.txt:1-30]()

---

