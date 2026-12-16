<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/mcpo · page 5 Deployment · fetched 2026-11-16 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [Dockerfile](Dockerfile)

</details>



This page covers the various methods and environments for deploying MCPO, including local development setups, containerized deployments, and production configurations. For information about Docker containerization specifics, see [Docker Deployment](#5.1). For details about the automated build and publishing system, see [CI/CD & Release Process](#5.2).

## Deployment Methods Overview

MCPO supports multiple deployment approaches to accommodate different use cases, from local development to production environments. The system is designed to be deployment-agnostic while providing standardized packaging and distribution mechanisms.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        DevLocal["Local Development<br/>uv run mcpo"]
        DevConfig["config.json<br/>Hot-reload enabled"]
    end
    
    subgraph "Package Distribution"
        PyPI["PyPI Package<br/>pip install mcpo"]
        UVX["UV Global Tools<br/>uvx mcpo"]
        SourceInstall["Source Installation<br/>uv pip install ."]
    end
    
    subgraph "Container Registry"
        GHCR["ghcr.io/open-webui/mcpo<br/>Multi-arch images"]
        DockerTags["Tags: main, dev, vX.Y.Z<br/>Platforms: linux/amd64, linux/arm64"]
    end
    
    subgraph "Runtime Environments"
        LocalDev["Local Runtime<br/>uvicorn server on port 8000"]
        DockerRun["Docker Container<br/>ENTRYPOINT mcpo"]
        ProdDeploy["Production Deployment<br/>SSL, Auth, CORS configured"]
    end
    
    DevLocal --> DevConfig
    
    PyPI --> LocalDev
    UVX --> LocalDev
    SourceInstall --> DevLocal
    
    GHCR --> DockerRun
    DockerTags --> DockerRun
    
    LocalDev --> ProdDeploy
    DockerRun --> ProdDeploy
```

Sources: [Dockerfile:1-42](), [README.md:28-94]()

## Local Development Deployment

For local development and testing, MCPO provides several installation methods that integrate with modern Python tooling.

### UV-based Installation

The recommended approach uses `uv` for fast, isolated package management:

```bash
# Global installation via uvx
uvx mcpo --port 8000 --api-key "top-secret" -- your_mcp_server_command

# Development installation from source
git clone https://github.com/open-webui/mcpo.git
cd mcpo
uv pip install .
uv run mcpo --port 8000 -- your_mcp_server_command
```

### Traditional pip Installation

For environments without UV, standard pip installation is supported:

```bash
pip install mcpo
mcpo --port 8000 --api-key "top-secret" -- your_mcp_server_command
```

### Configuration-based Deployment

Multi-server deployments use configuration files with optional hot-reload capabilities:

```bash
# Static configuration
mcpo --config /path/to/config.json

# Hot-reload enabled (development)
mcpo --config /path/to/config.json --hot-reload
```

Sources: [README.md:28-94](), [README.md:135-171]()

## Container Deployment

MCPO provides pre-built Docker images with multi-architecture support through automated CI/CD pipelines.

### Container Runtime Architecture

```mermaid
graph TB
    subgraph "Base Image Layer"
        BaseImage["python:3.12-slim-bookworm"]
        SystemDeps["System Dependencies<br/>git, curl, ca-certificates"]
        NodeJS["Node.js 22.x<br/>npm package manager"]
    end
    
    subgraph "UV Installation Layer"
        UVBinary["UV Binary<br/>--from=ghcr.io/astral-sh/uv:latest"]
        VirtualEnv["Virtual Environment<br/>VIRTUAL_ENV=/app/.venv"]
        MCPOInstall["MCPO Installation<br/>uv pip install ."]
    end
    
    subgraph "Runtime Configuration"
        Entrypoint["ENTRYPOINT ['mcpo']"]
        DefaultCmd["CMD ['--help']"]
        ExposedPort["EXPOSE 8000"]
        WorkingDir["WORKDIR /app"]
    end
    
    subgraph "Registry Distribution"
        GHCRMain["ghcr.io/open-webui/mcpo:main"]
        GHCRTags["Tags: dev, vX.Y.Z, git-SHA"]
        MultiArch["linux/amd64, linux/arm64"]
    end
    
    BaseImage --> SystemDeps
    SystemDeps --> NodeJS
    NodeJS --> UVBinary
    
    UVBinary --> VirtualEnv
    VirtualEnv --> MCPOInstall
    
    MCPOInstall --> Entrypoint
    Entrypoint --> DefaultCmd
    DefaultCmd --> ExposedPort
    ExposedPort --> WorkingDir
    
    WorkingDir --> GHCRMain
    GHCRMain --> GHCRTags
    GHCRTags --> MultiArch
```

Sources: [Dockerfile:1-42]()

### Container Usage

Pull and run pre-built images directly from the GitHub Container Registry:

```bash
# Latest main branch
docker run -p 8000:8000 ghcr.io/open-webui/mcpo:main --api-key "top-secret" -- your_mcp_server_command
```

The container includes both Python and Node.js runtimes to support diverse MCP server implementations, with `uv` providing efficient package management. For details, see [Docker Deployment](#5.1).

Sources: [Dockerfile:6-18](), [Dockerfile:38-42]()

## CI/CD & Release Process

MCPO's deployment pipeline automates building, testing, and publishing across multiple architectures and environments.

### Automated Build Pipeline

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["Push to main branch"]
        PushDev["Push to dev branch"] 
        TagPush["Tag push (v*)"]
        ManualTrigger["workflow_dispatch"]
    end
    
    subgraph "Build Matrix"
        AMD64["linux/amd64<br/>ubuntu-latest"]
        ARM64["linux/arm64<br/>ubuntu-24.04-arm"]
    end
    
    subgraph "Image Operations"
        BuildPush["docker/build-push-action@v5"]
        DigestExport["Export build digests<br/>/tmp/digests"]
    end
    
    subgraph "Manifest Creation"
        MergeImages["merge-main-images job"]
        CreateManifest["docker buildx imagetools create"]
        PushRegistry["Push to ghcr.io"]
    end
    
    subgraph "Release Process"
        PyProject["pyproject.toml version check"]
        GitHubRelease["Create GitHub release"]
        Changelog["Extract CHANGELOG.md notes"]
    end
    
    PushMain --> AMD64
    PushDev --> ARM64
    TagPush --> AMD64
    ManualTrigger --> ARM64
    
    AMD64 --> BuildPush
    ARM64 --> BuildPush
    
    BuildPush --> DigestExport
    DigestExport --> MergeImages
    
    MergeImages --> CreateManifest
    CreateManifest --> PushRegistry
    
    PushMain --> PyProject
    PyProject --> Changelog
    Changelog --> GitHubRelease
```

Sources: [.github/workflows/docker-build.yaml:1-166](), [.github/workflows/build-release.yml:1-63]()

### Release Automation

The release workflow is triggered on pushes to the `main` branch [.github/workflows/build-release.yml:3-6](). It performs the following steps:
1.  **Version Detection**: Extracts the version number from `pyproject.toml` [.github/workflows/build-release.yml:23-28]().
2.  **Changelog Extraction**: Parses the latest entry from `CHANGELOG.md` to use as release notes [.github/workflows/build-release.yml:30-37]().
3.  **Release Creation**: Uses the GitHub API to create a new release with the detected version tag [.github/workflows/build-release.yml:39-52]().
4.  **Artifact Upload**: Packages the repository content and uploads it to the release [.github/workflows/build-release.yml:54-63]().

For details, see [CI/CD & Release Process](#5.2).

Sources: [.github/workflows/build-release.yml:1-63]()

---

