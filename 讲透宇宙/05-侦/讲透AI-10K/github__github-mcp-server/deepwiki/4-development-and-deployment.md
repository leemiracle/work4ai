<!-- source: DeepWiki mcp.deepwiki.com · repo github/github-mcp-server · page 4 Development and Deployment · fetched 2026-11-19 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/code-scanning.yml](.github/workflows/code-scanning.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/docs-check.yml](.github/workflows/docs-check.yml)
- [.github/workflows/goreleaser.yml](.github/workflows/goreleaser.yml)
- [.github/workflows/license-check.yml](.github/workflows/license-check.yml)
- [.github/workflows/mcp-diff.yml](.github/workflows/mcp-diff.yml)
- [.github/workflows/moderator.yml](.github/workflows/moderator.yml)
- [.github/workflows/registry-releaser.yml](.github/workflows/registry-releaser.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)
- [docs/tool-renaming.md](docs/tool-renaming.md)
- [internal/buildinfo/buildinfo.go](internal/buildinfo/buildinfo.go)
- [pkg/github/deprecated_tool_aliases.go](pkg/github/deprecated_tool_aliases.go)
- [server.json](server.json)

</details>



This document covers the development, build, and deployment processes for the GitHub MCP Server. It explains the CI/CD pipeline architecture, multi-stage Docker build process, MCP Registry publication workflow, and local development setup. For information about server initialization and configuration, see [Configuration](#1.3). For details about the remote GitHub-hosted deployment, see [Deployment Models](#1.2).

## Overview

The GitHub MCP Server uses a sophisticated build and deployment pipeline that supports multiple distribution channels:

- **Docker images**: Multi-platform (`linux/amd64`, `linux/arm64`) images published to `ghcr.io/github/github-mcp-server`.
- **MCP Registry**: Metadata published to the MCP Registry for client discovery.
- **Local builds**: Direct Go compilation for development.
- **Signed artifacts**: All published images are signed with Sigstore `cosign`.

The build process incorporates a multi-stage Docker build that compiles both the UI (Node.js/Vite) and the server (Go), then packages them into a minimal distroless runtime image.

**Sources:** [Dockerfile:1-48](), [server.json:1-49](), [.github/workflows/docker-publish.yml:1-135]()

## CI/CD Pipeline Architecture

The deployment pipeline consists of two primary GitHub Actions workflows that execute in sequence: `docker-publish.yml` builds and publishes Docker images, while `registry-releaser.yml` publishes metadata to the MCP Registry.

```mermaid
graph TB
    subgraph "Trigger Events"
        TagPush["Git Tag Push<br/>(v*.*.*)"]
        BranchPush["Branch Push<br/>(main, next)"]
        Schedule["Daily Schedule<br/>(0:27 UTC)"]
        Manual["Manual Dispatch<br/>(workflow_dispatch)"]
    end
    
    subgraph "docker-publish.yml Workflow"
        Checkout1["Checkout<br/>actions/checkout@v7"]
        CosignInstall["Install Cosign<br/>sigstore/cosign-installer"]
        BuildxSetup["Setup Docker Buildx<br/>docker/setup-buildx-action"]
        Login["Login to ghcr.io<br/>docker/login-action"]
        Metadata["Extract Metadata<br/>docker/metadata-action"]
        Cache["Setup Go Build Cache<br/>actions/cache@v6"]
        CacheDance["Inject Cache<br/>buildkit-cache-dance"]
        Build["Build Multi-Platform Image<br/>docker/build-push-action"]
        Sign["Sign with Cosign<br/>cosign sign --yes"]
    end
    
    subgraph "registry-releaser.yml Workflow"
        Checkout2["Checkout<br/>actions/checkout@v7"]
        GoSetup["Setup Go<br/>actions/setup-go@v7"]
        FetchTags["Fetch Git Tags<br/>git fetch --tags"]
        WaitDocker["Wait for Docker Image<br/>docker manifest inspect"]
        InstallPublisher["Install MCP Publisher<br/>Clone & Build"]
        UpdateVersion["Update server.json<br/>sed VERSION substitution"]
        Validate["Validate JSON<br/>python3 -m json.tool"]
        OIDCLogin["OIDC Login<br/>mcp-publisher login"]
        Publish["Publish to Registry<br/>mcp-publisher publish"]
    end
    
    subgraph "Artifacts"
        DockerImage["ghcr.io/github/github-mcp-server<br/>Tags: latest, semver, sha, branch"]
        Signature["Cosign Signature<br/>Rekor Transparency Log"]
        RegistryEntry["MCP Registry Entry<br/>io.github.github/github-mcp-server"]
    end
    
    TagPush --> Checkout1
    BranchPush --> Checkout1
    Schedule --> Checkout1
    Manual --> Checkout1
    
    Checkout1 --> CosignInstall
    CosignInstall --> BuildxSetup
    BuildxSetup --> Login
    Login --> Metadata
    Metadata --> Cache
    Cache --> CacheDance
    CacheDance --> Build
    Build --> Sign
    
    Sign --> DockerImage
    Sign --> Signature
    
    TagPush --> Checkout2
    Manual --> Checkout2
    
    Checkout2 --> GoSetup
    GoSetup --> FetchTags
    FetchTags --> WaitDocker
    WaitDocker --> InstallPublisher
    InstallPublisher --> UpdateVersion
    UpdateVersion --> Validate
    Validate --> OIDCLogin
    OIDCLogin --> Publish
    
    Publish --> RegistryEntry
    
    DockerImage -.->|waits for| WaitDocker
```

**Diagram: CI/CD Pipeline Workflow Orchestration**

### Docker Build Workflow

The `docker-publish.yml` workflow [.github/workflows/docker-publish.yml:1-135]() handles the complete Docker image build, push, and signing process:

| Stage | Action | Purpose |
|-------|--------|---------|
| **Checkout** | `actions/checkout@v7` | Retrieve source code |
| **Cosign Installation** | `sigstore/cosign-installer` | Install image signing tool (skipped on PRs) [.github/workflows/docker-publish.yml:47-51]() |
| **Buildx Setup** | `docker/setup-buildx-action` | Enable multi-platform builds [.github/workflows/docker-publish.yml:56-57]() |
| **Registry Login** | `docker/login-action` | Authenticate to `ghcr.io` [.github/workflows/docker-publish.yml:61-67]() |
| **Metadata Extraction** | `docker/metadata-action` | Generate Docker tags and labels [.github/workflows/docker-publish.yml:71-87]() |
| **Cache Setup** | `actions/cache@v6` + `buildkit-cache-dance` | Persist Go build cache across builds [.github/workflows/docker-publish.yml:89-103]() |
| **Build & Push** | `docker/build-push-action` | Build for `linux/amd64` and `linux/arm64` [.github/workflows/docker-publish.yml:107-117]() |
| **Signing** | `cosign sign --yes` | Sign image with ephemeral certificate [.github/workflows/docker-publish.yml:126-134]() |

For details, see [CI/CD Pipeline and Docker Build](#4.1).

**Sources:** [.github/workflows/docker-publish.yml:1-135]()

### MCP Registry Publication Workflow

The `registry-releaser.yml` workflow [.github/workflows/registry-releaser.yml:1-83]() publishes server metadata to the MCP Registry for client-side discovery. It includes a critical synchronization step [.github/workflows/registry-releaser.yml:32-49]() that waits for the Docker image to become available before publishing metadata.

The `server.json` template [server.json:1-49]() uses `${VERSION}` placeholders that are replaced during publication [.github/workflows/registry-releaser.yml:57-68]().

For details, see [CI/CD Pipeline and Docker Build](#4.1).

**Sources:** [.github/workflows/registry-releaser.yml:1-83](), [server.json:1-49]()

## Multi-Stage Docker Build

The Dockerfile [Dockerfile:1-48]() implements a three-stage build process that separates UI compilation, Go compilation, and runtime packaging:

```mermaid
graph TB
    subgraph "Stage 1: ui-build (Node.js)"
        NodeBase["node:26-alpine<br/>Base Image"]
        UIWorkdir["WORKDIR /app"]
        CopyPackage["COPY ui/package*.json<br/>./ui/"]
        NPMInstall["RUN npm ci<br/>Install dependencies"]
        CopyUI["COPY ui/<br/>./ui/"]
        MkdirDist["RUN mkdir -p<br/>pkg/github/ui_dist"]
        ViteBuild["RUN npm run build<br/>Vite compilation"]
    end
    
    subgraph "Stage 2: build (Go)"
        GoBase["golang:1.25.13-alpine<br/>Base Image"]
        BuildWorkdir["WORKDIR /build"]
        ApkGit["RUN apk add git<br/>with cache mount"]
        CopySource["COPY .<br/>Copy all source"]
        CopyUIArtifacts["COPY --from=ui-build<br/>/app/pkg/github/ui_dist/*<br/>./pkg/github/ui_dist/"]
        GoBuild["RUN go build<br/>CGO_ENABLED=0<br/>-ldflags with version info<br/>-o /bin/github-mcp-server"]
    end
    
    subgraph "Stage 3: runtime (Distroless)"
        DistrolessBase["gcr.io/distroless/base-debian12<br/>Minimal runtime"]
        MCPLabel["LABEL io.modelcontextprotocol.server.name"]
        RuntimeWorkdir["WORKDIR /server"]
        CopyBinary["COPY --from=build<br/>/bin/github-mcp-server<br/>."]
        ExposePort["EXPOSE 8082"]
        EntryPoint["ENTRYPOINT ['/server/github-mcp-server']<br/>CMD ['stdio']"]
    end
    
    NodeBase --> UIWorkdir
    UIWorkdir --> CopyPackage
    CopyPackage --> NPMInstall
    NPMInstall --> CopyUI
    CopyUI --> MkdirDist
    MkdirDist --> ViteBuild
    
    GoBase --> BuildWorkdir
    BuildWorkdir --> ApkGit
    ApkGit --> CopySource
    CopySource --> CopyUIArtifacts
    ViteBuild -.->|artifacts| CopyUIArtifacts
    CopyUIArtifacts --> GoBuild
    
    DistrolessBase --> MCPLabel
    MCPLabel --> RuntimeWorkdir
    RuntimeWorkdir --> CopyBinary
    GoBuild -.->|binary| CopyBinary
    CopyBinary --> ExposePort
    ExposePort --> EntryPoint
```

**Diagram: Multi-Stage Docker Build Process**

The final runtime stage [Dockerfile:38-52]() creates a minimal production image using `gcr.io/distroless/base-debian12`. It includes the required MCP server annotation `io.modelcontextprotocol.server.name` [Dockerfile:41]().

**Sources:** [Dockerfile:1-52]()

## Local Development and Testing

The project requires Go and `golangci-lint` for local development [CONTRIBUTING.md:28-33](). Developers should follow the submission process which includes running tests and the linter [CONTRIBUTING.md:35-47]().

### Testing Infrastructure

The server uses a comprehensive testing strategy including unit tests and snapshot testing for tool definitions.
- **Tool Snapshots**: The `UPDATE_TOOLSNAPS=true` environment variable is used to update snapshots of tool definitions [CONTRIBUTING.md:43](). These snapshots (e.g., `pkg/github/__toolsnaps__/get_me.snap`) verify the schema and metadata exposed by tools.
- **Linter**: Scripts like `script/lint` ensure code quality [CONTRIBUTING.md:42]().
- **MCP Server Diff**: The `.github/workflows/mcp-diff.yml` workflow [.github/workflows/mcp-diff.yml:1-140]() automatically runs `mcp-server-diff` to detect changes in the server's exposed capabilities between branches. This includes both `stdio` and `http` transports.

For details, see [Testing Infrastructure](#4.3).

**Sources:** [CONTRIBUTING.md:1-58](), [.github/workflows/mcp-diff.yml:1-140]()

### Tool Management

When modifying existing tools, developers must follow specific procedures to maintain backward compatibility.
- **Renaming**: If a tool is renamed, a deprecation alias must be added to `pkg/github/deprecated_tool_aliases.go` [CONTRIBUTING.md:45](). This ensures that older configurations using the deprecated name continue to function by silently resolving to the new canonical name [docs/tool-renaming.md:6-11](). The `DeprecatedToolAliases` map [docs/tool-renaming.md:16-19]() facilitates this process.

For details, see [Tool Deprecation and Renaming](#4.4).

**Sources:** [CONTRIBUTING.md:45](), [docs/tool-renaming.md:1-74]()

### Local Setup

Developers can run the server locally using the binary or Docker.
- **Binary**: `go build -o github-mcp-server ./cmd/github-mcp-server` [Dockerfile:34-35]().
- **Docker**: Build the image using the provided `Dockerfile` [Dockerfile:1-52]().

For details, see [Local Development Setup](#4.2).

**Sources:** [CONTRIBUTING.md:1-58](), [Dockerfile:1-52]()

---

