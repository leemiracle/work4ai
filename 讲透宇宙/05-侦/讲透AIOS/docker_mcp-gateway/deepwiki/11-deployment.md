<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 11 Deployment · fetched 2026-11-16 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/container/README.md](examples/container/README.md)
- [examples/docker-in-docker/README.md](examples/docker-in-docker/README.md)
- [examples/minimal-compose/README.md](examples/minimal-compose/README.md)

</details>



This page describes how to deploy the Docker MCP Gateway in various environments, including building binaries, deploying as a Docker Desktop CLI plugin, running the gateway as a standalone container, and operating in Docker-in-Docker mode. It covers the build system, release pipeline, and runtime deployment configurations.

For information about using the gateway after deployment, see [Getting Started](#2). For development and local builds, see [Build System](#10.1).

---

## Overview of Deployment Modes

The Docker MCP Gateway supports multiple deployment configurations depending on the use case:

| Deployment Mode | Use Case | Components | Details |
|----------------|----------|------------|---------|
| **Docker Desktop Plugin** | Standard user installation | CLI binary installed to `~/.docker/cli-plugins/` | See [Docker Desktop Integration](#11.2) |
| **Standalone Gateway Container** | Gateway running as container | `docker/mcp-gateway:v2` image | See [Standalone Gateway Deployment](#11.1) |
| **Docker-in-Docker Gateway** | Gateway with isolated Docker daemon | `docker/mcp-gateway:dind` image | See [Docker-in-Docker (DinD) Mode](#11.4) |
| **Remote Gateway** | Gateway accessed over network | Gateway container with SSE/HTTP transport | See [Container Configuration](#11.3) |

### Deployment Architecture

```mermaid
graph TB
    subgraph "Build Artifacts"
        CLI["CLI Binary<br/>docker-mcp"]
        GatewayImage["Gateway Image<br/>docker/mcp-gateway:v2"]
        DinDImage["DinD Image<br/>docker/mcp-gateway:dind"]
    end
    
    subgraph "Distribution Channels"
        DockerHub["Docker Hub<br/>Image Registry"]
        GitHubReleases["GitHub Releases<br/>Binary Downloads"]
        DesktopBundle["Docker Desktop<br/>Bundled Plugin"]
    end
    
    subgraph "Deployment Targets"
        LocalPlugin["Local Plugin<br/>~/.docker/cli-plugins/"]
        StandaloneContainer["Standalone Container<br/>docker run"]
        DinDContainer["DinD Container<br/>Isolated Docker"]
        RemoteGateway["Remote Gateway<br/>Network Access"]
    end
    
    CLI --> GitHubReleases
    CLI --> DesktopBundle
    CLI --> LocalPlugin
    
    GatewayImage --> DockerHub
    DinDImage --> DockerHub
    
    DockerHub --> StandaloneContainer
    DockerHub --> DinDContainer
    DockerHub --> RemoteGateway
    
    GitHubReleases --> LocalPlugin
    DesktopBundle --> LocalPlugin
```

**Deployment Flow Diagram**

Sources: [Makefile:1-82](), [Dockerfile:1-171](), [docker-bake.hcl:1-113]()

---

## Build System

The build system uses a combination of Make, Docker multi-stage builds, and Docker Bake to produce cross-platform binaries and container images.

### Build Targets

```mermaid
graph TB
    subgraph "Local Development"
        MakeDev["make docker-mcp"]
        LocalBuild["CGO_ENABLED=0<br/>go build"]
        LocalInstall["Install to<br/>~/.docker/cli-plugins/"]
    end
    
    subgraph "Cross-Platform Build"
        MakeCross["make docker-mcp-cross"]
        DockerBuildx["docker buildx build<br/>--platform=multi"]
        DistOutput["./dist/<br/>platform-specific binaries"]
    end
    
    subgraph "Gateway Images"
        MakeGateway["make push-mcp-gateway"]
        DockerBake["docker buildx bake"]
        GatewayTargets["mcp-gateway<br/>mcp-gateway-dind"]
    end
    
    subgraph "Packaging"
        MakePackage["make mcp-package"]
        TarGz["Platform-specific<br/>.tar.gz archives"]
    end
    
    MakeDev --> LocalBuild
    LocalBuild --> LocalInstall
    
    MakeCross --> DockerBuildx
    DockerBuildx --> DistOutput
    
    MakeGateway --> DockerBake
    DockerBake --> GatewayTargets
    
    DistOutput --> MakePackage
    MakePackage --> TarGz
```

**Build Pipeline Architecture**

The build system supports the following platforms:

| Platform | Architectures | Binary Name |
|----------|--------------|-------------|
| Linux | amd64, arm64 | `docker-mcp` |
| Darwin (macOS) | amd64, arm64 | `docker-mcp` |
| Windows | amd64, arm64 | `docker-mcp.exe` |

### Local Development Build

For local development, the `docker-mcp` target builds a native binary and installs it as a CLI plugin: [Makefile:64-68]().

Key characteristics:
- **CGO disabled**: Static binary with no external dependencies.
- **Trimpath**: Reproducible builds by removing file system paths.
- **Direct installation**: Copied to Docker CLI plugin directory.

The plugin binary location varies by platform:
- **Unix/macOS**: `$HOME/.docker/cli-plugins/docker-mcp`
- **Windows**: `%USERPROFILE%\.docker\cli-plugins\docker-mcp.exe`

Sources: [Makefile:8-14](), [Makefile:64-68]()

---

## Gateway Container Images

The gateway is distributed as multi-platform container images built using Docker Bake [docker-bake.hcl:77-95]().

### Image Variants

```mermaid
graph TB
    subgraph "Base Components"
        GoBuilder["golang:1.25.5-alpine<br/>Go build environment"]
        Alpine["alpine:3.23<br/>Runtime base"]
        DinDBase["docker:dind<br/>Docker-in-Docker base"]
    end
    
    subgraph "Build Stages"
        BuildGateway["build-mcp-gateway<br/>Compile gateway binary"]
        BuildBridge["build-mcp-bridge<br/>Compile bridge binary"]
    end
    
    subgraph "Image Targets"
        Gateway["mcp-gateway<br/>Standard gateway image"]
        GatewayDinD["mcp-gateway-dind<br/>DinD gateway image"]
    end
    
    GoBuilder --> BuildGateway
    GoBuilder --> BuildBridge
    
    Alpine --> Gateway
    DinDBase --> GatewayDinD
    
    BuildGateway --> Gateway
    BuildGateway --> GatewayDinD
    BuildBridge --> Gateway
```

**Gateway Image Build Architecture**

### Standard Gateway Image

The `docker/mcp-gateway:v2` image is built from the `mcp-gateway` target [Dockerfile:130-137](). It includes the `docker-mcp-bridge` binary in `/misc/` to facilitate communication with containerized MCP servers.

Key components:
- **Base**: Alpine Linux 3.23.
- **Runtime dependencies**: `docker-cli`, `socat`, and `jq`.
- **Environment**: `DOCKER_MCP_IN_CONTAINER=1` enables container-aware behavior.

Sources: [Dockerfile:130-137](), [docker-bake.hcl:77-86]()

---

## Deployment Scenarios

### Standalone Gateway Deployment
Instructions for running the gateway as a standalone process. This involves running the `docker/mcp-gateway` image and mounting the Docker socket to allow the gateway to manage server containers.
For details, see [Standalone Gateway Deployment](#11.1).

### Docker Desktop Integration
Explains how the gateway integrates with Docker Desktop, including differences between Docker Desktop and Community Edition (CE) modes regarding feature flag defaults and configuration storage.
For details, see [Docker Desktop Integration](#11.2).

### Container Configuration
Document Docker container configuration for MCP servers, including environment variables, volume mounts, and transport settings (stdio, SSE, streaming).
For details, see [Container Configuration](#11.3).

### Docker-in-Docker (DinD) Mode
Explains the DinD gateway image (`docker/mcp-gateway:dind`) and use cases where an isolated Docker daemon is required within the gateway container itself.
For details, see [Docker-in-Docker (DinD) Mode](#11.4).

---

## Release Pipeline

The release pipeline automates building, testing, and publishing artifacts.

### CI Pipeline

Pull request validation runs across all platforms using GitHub Actions [.github/workflows/ci.yml:10-36](). Each PR is validated by linting, unit testing (on Linux), and platform-specific builds.

### Main Branch Pipeline

When code is merged to main, the full release pipeline executes [.github/workflows/main.yml:11-43](). It performs cross-platform builds and pushes multi-platform images to Docker Hub.

```mermaid
graph LR
    Merge["Merge to main"] --> Lint["Lint<br/>All platforms"]
    Lint --> Test["Test<br/>All tests"]
    Test --> Build["Build<br/>Cross-platform binaries"]
    Build --> Login["Docker Hub Login"]
    Login --> Push["Push Images<br/>mcp-gateway, mcp-gateway-dind"]
    
    Push --> Latest["docker/mcp-gateway:latest"]
    Push --> V2["docker/mcp-gateway:v2"]
    Push --> DinD["docker/mcp-gateway:dind"]
```

**Main Branch Release Flow**

Sources: [.github/workflows/ci.yml:10-36](), [.github/workflows/main.yml:11-43](), [.github/workflows/validate.yml:19-53]()

---

