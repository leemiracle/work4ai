<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 12 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose-slim.yml](docker-compose-slim.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile-armv7](docker/Dockerfile-armv7)
- [docker/Dockerfile-slim](docker/Dockerfile-slim)
- [docker/supervisor-api.conf](docker/supervisor-api.conf)
- [docker/supervisor.conf](docker/supervisor.conf)
- [docker/update.sh](docker/update.sh)
- [etc/tool/update.py](etc/tool/update.py)

</details>



This document covers the deployment infrastructure and release processes for the g4f system. It explains the CI/CD pipelines, build processes for multiple platforms and architectures, Docker image variants, package distribution channels, and the auto-update mechanism for live deployments. 

For information about running the system locally or in development mode, see [Android App](#13.2). For details about environment variables and configuration options, see [Environment Configuration](#12.3).

## Overview

The g4f project supports multiple deployment strategies across different platforms and architectures. The deployment system produces artifacts for several primary distribution channels: PyPI packages for Python environments, standalone executables for Windows/Linux/macOS (via `g4f-go` and Nuitka), Docker images for containerized deployments, and system package managers like WinGet and Debian (`.deb`). All deployments are orchestrated through GitHub Actions workflows that trigger on version tags or manual dispatch.

## Build & Release Pipeline

The build and release process is orchestrated through GitHub Actions workflows that form a continuous integration and deployment pipeline. For details, see [Build & Release Pipeline](#12.2).

### Workflow Architecture

```mermaid
graph TB
    subgraph "Triggers"
        PushMain["Push to main branch"]
        PullRequest["Pull Request opened/sync"]
        VersionTag["Version Tag Push<br/>(refs/tags/*)"]
        ManualDispatch["workflow_dispatch<br/>Manual trigger"]
    end
    
    subgraph "CI Workflows"
        Unittest["unittest.yml<br/>Python 3.8 & 3.12"]
        Stale["close-inactive-issues.yml"]
    end
    
    subgraph "Build Workflows"
        BuildPackages[".github/workflows/build-packages.yml<br/>Multi-platform builds"]
        PublishPyPI[".github/workflows/publish-to-pypi.yml<br/>PyPI publishing"]
    end
    
    subgraph "Build Jobs (build-packages.yml)"
        Prepare["prepare job<br/>Determine version"]
        BuildPyPI["build-pypi job<br/>sdist + wheel"]
        BuildG4fGo["build-g4f-go job<br/>Cross-compile launchers"]
        BuildDocker["build-docker job<br/>Multi-arch images"]
        CreateRelease["create-release job<br/>GitHub Release Assets"]
    end
    
    PushMain --> Unittest
    PullRequest --> Unittest
    
    VersionTag --> BuildPackages
    VersionTag --> PublishPyPI
    ManualDispatch --> BuildPackages
    
    BuildPackages --> Prepare
    Prepare --> BuildPyPI
    Prepare --> BuildG4fGo
    Prepare --> BuildDocker
    BuildPyPI --> CreateRelease
    BuildG4fGo --> CreateRelease
    
    PublishPyPI --> PyPIRegistry["PyPI Registry<br/>pip install g4f"]
```
**Sources:** [.github/workflows/build-packages.yml:1-210](), [.github/workflows/publish-to-pypi.yml:1-51](), [.github/workflows/close-inactive-issues.yml:1-31]()

### Version Determination

The build pipeline begins with a `prepare` job that determines the version string based on the trigger type. The version is propagated to all downstream jobs and embedded into images and executables via the `G4F_VERSION` environment variable [.github/workflows/build-packages.yml:22-37]().

**Sources:** [.github/workflows/build-packages.yml:15-41](), [docker/Dockerfile:3-4]()

## Docker Deployment

The project provides several Docker image variants to balance between feature completeness and image size. For details, see [Docker Deployment](#12.1).

### Image Variants

| Image Tag | Dockerfile | Base Image | Purpose |
|-----------|-----------|------------|---------|
| `hlohaus789/g4f:latest` | `docker/Dockerfile` [docker/Dockerfile:1]() | `selenium/node-chrome` | Full image for browser-based providers [docker/Dockerfile:1]() |
| `hlohaus789/g4f:latest-slim` | `docker/Dockerfile-slim` [docker/Dockerfile-slim:2]() | `python:slim-bookworm` | Minimal image for API usage [docker/Dockerfile-slim:2]() |
| `hlohaus789/g4f:latest-armv7` | `docker/Dockerfile-armv7` [docker/Dockerfile-armv7:1]() | `python:slim-bookworm` | Optimized for 32-bit ARM/Raspberry Pi [docker/Dockerfile-armv7:1]() |

### Container Orchestration

The `docker-compose.yml` file defines the standard deployment, exposing ports `8080` (API), `1337` (GUI/API), and `7900` (VNC for the full image) [docker-compose.yml:10-13](). It maps local volumes for persistence and configures `OLLAMA_HOST` for local inference integration [docker-compose.yml:8-15]().

**Sources:** [docker-compose.yml:1-15](), [docker-compose-slim.yml:1-13](), [docker/Dockerfile:53-54]()

## Auto-Update System

Docker deployments support live updates via a polling mechanism or startup synchronization. For details, see [Auto-Update System](#12.4).

The `etc/tool/update.py` module handles the logic for synchronizing the codebase with the remote repository. It performs a `git fetch`, `git reset --hard`, and `git pull origin main` to ensure the local environment matches the repository state [etc/tool/update.py:9-14](). This is triggered if the `G4F_LIVE` environment variable is set [etc/tool/update.py:6-8]().

**Sources:** [etc/tool/update.py:1-19]()

## Package Distribution

The g4f system is distributed through multiple channels. For details, see [Package Distribution](#12.5).

### PyPI and Executables

The project is published to PyPI using `twine` [.github/workflows/build-packages.yml:62](). Standalone executables for Windows, Linux, Darwin, and FreeBSD are built using the `g4f-go` cross-compiler, which fetches and merges Python runtimes for each platform [.github/workflows/build-packages.yml:74-114](). 

### Debian Packages

A dedicated script `scripts/build-deb.sh` handles the creation of `.deb` packages for Debian-based systems. It sets up the package directory structure, creates control files with dependencies like `python3-aiohttp` and `python3-requests`, and defines `postinst` scripts to symlink the `g4f` command [scripts/build-deb.sh:6-54]().

**Sources:** [.github/workflows/build-packages.yml:43-120](), [scripts/build-deb.sh:1-108](), [g4f_cli.py:1-14]()

## Environment Configuration

Deployment behavior is heavily influenced by environment variables, particularly for Docker and process management. For details, see [Environment Configuration](#12.3).

### Deployment Process Mapping

```mermaid
graph LR
    subgraph "Environment Configuration"
        G4F_LIVE["G4F_LIVE"] --> UpdateLogic["etc/tool/update.py"]
        G4F_DIR["G4F_DIR"] --> WorkDir["WORKDIR /app"]
        OLLAMA_HOST["OLLAMA_HOST"] --> API["g4f.api"]
    end
    
    subgraph "Process Management (Supervisor)"
        API_Conf["docker/supervisor-api.conf"] -- "executes" --> CLI_API["python -m g4f api --port 8080"]
        VNC_Conf["docker/supervisor.conf"] -- "manages" --> Xvfb["/opt/bin/start-xvfb.sh"]
    end

    UpdateLogic -- "syncs" --> Git["git pull origin main"]
    CLI_API -- "listens on" --> Port8080["Port 8080"]
    g4f_cli["g4f_cli.py"] -- "invokes" --> g4f_main["g4f.cli.main()"]
```

**Sources:** [docker/Dockerfile:7-8](), [docker/supervisor-api.conf:1-7](), [docker/supervisor.conf:1-50](), [etc/tool/update.py:6-8](), [docker-compose.yml:14-15](), [g4f_cli.py:13-14]()

---

