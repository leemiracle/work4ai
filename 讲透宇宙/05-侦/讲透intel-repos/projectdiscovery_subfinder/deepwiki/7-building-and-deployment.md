<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · page 7 Building and Deployment · fetched 2026-11-19 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [Dockerfile](Dockerfile)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/runner/stats.go](pkg/runner/stats.go)

</details>



This document provides an overview of how subfinder is built from source, containerized for distribution, and automatically deployed through CI/CD pipelines. It covers the build process, multi-stage Docker containerization, GitHub Actions workflows for testing and releases, and the various deployment artifacts produced.

For detailed information about Docker containerization, see [Docker Build Process](#7.1). For comprehensive CI/CD workflow documentation, see [CI/CD Pipeline](#7.2). For details on the testing infrastructure, see [Testing Infrastructure](#7.3). For information on contributing and project metadata, see [Contributing and Project Meta](#7.4).

## Build Process Overview

Subfinder can be built from source using standard Go tooling. The build process compiles the main executable from the `cmd/subfinder` package and produces a single statically-linked binary.

### Local Build

The standard Go build command compiles subfinder:

```bash
go build ./cmd/subfinder
```

This produces a `subfinder` executable in the current directory. The build process:
1. Downloads dependencies via `go mod tidy` [.goreleaser.yml:5]()
2. Compiles the main package at `cmd/subfinder/main.go` [.goreleaser.yml:27]()
3. Links all dependencies into a single binary
4. Outputs to `.gitignore`-excluded paths: `cmd/subfinder/subfinder`, `v2/cmd/subfinder/subfinder`, or `v2/subfinder` [.gitignore:2-6]()

### Build Environments

The project supports builds across multiple operating systems and architectures, as configured in `.goreleaser.yml` [.goreleaser.yml:10-18]():

| Platform | `goos` | `goarch` | Support Level |
|----------|--------|----------|---------------|
| Linux    | `linux`  | `amd64`, `386`, `arm`, `arm64` | Primary |
| macOS    | `darwin` | `amd64`, `arm64` | Primary |
| Windows  | `windows`| `amd64`, `386` | Primary |

**Sources:** [.goreleaser.yml:10-18](), [.gitignore:1-11]()

## Docker Containerization Strategy

Subfinder uses a **multi-stage Docker build** to create minimal container images. This approach separates the build environment from the runtime environment, significantly reducing final image size.

```mermaid
graph TB
    subgraph BuildStage["GoReleaser Build (Internal)"]
        GoModTidy["go mod tidy"]
        Compile["go build -o subfinder cmd/subfinder/main.go"]
        Binary["subfinder binary"]
    end
    
    subgraph RuntimeStage["Dockerfile: alpine:latest"]
        BaseImage[alpine:latest]
        LabelMetadata["LABEL org.opencontainers.image.*"]
        InstallDeps["RUN apk add bind-tools ca-certificates"]
        CopyBinary["COPY $TARGETPLATFORM/subfinder /usr/local/bin/"]
        Entrypoint["ENTRYPOINT [\"subfinder\"]"]
    end
    
    GoModTidy --> Compile
    Compile --> Binary
    Binary -.->|"provided by GoReleaser"| CopyBinary
    
    BaseImage --> LabelMetadata
    LabelMetadata --> InstallDeps
    InstallDeps --> CopyBinary
    CopyBinary --> Entrypoint
```

**Diagram: Docker Image Build Flow**

The `Dockerfile` defines the runtime environment [Dockerfile:1-15]():

1.  **Base Image**: `alpine:latest` is used for a minimal footprint [Dockerfile:1]().
2.  **Metadata**: Open Container Initiative (OCI) labels are applied for image description and authorship [Dockerfile:3-7]().
3.  **Dependencies**: `bind-tools` (for DNS utilities) and `ca-certificates` are installed [Dockerfile:9-10]().
4.  **Binary Copy**: The pre-compiled `subfinder` binary (provided by GoReleaser for specific `TARGETPLATFORM`) is copied into `/usr/local/bin/` [Dockerfile:12-13]().
5.  **Entrypoint**: The container is configured to run `subfinder` directly [Dockerfile:15]().

This process, orchestrated by GoReleaser, produces a minimal container with only essential runtime dependencies.

**Sources:** [Dockerfile:1-15](), [.goreleaser.yml:37-57]()

## Continuous Integration Pipeline

The CI/CD system uses GitHub Actions to automate testing, building, and releasing. The pipeline ensures code quality before any deployment occurs. For detailed information, see [CI/CD Pipeline](#7.2).

```mermaid
graph LR
    subgraph Triggers["Trigger Events"]
        PullRequest["Pull Request<br/>*.go, *.mod files"]
        ManualDispatch["workflow_dispatch<br/>Manual trigger"]
        GitTag["Git tag push<br/>v*"]
    end
    
    subgraph BuildTest["build-test.yml"]
        LintJob["Lint Job<br/>golangci-lint"]
        BuildMatrix["Build Matrix<br/>ubuntu/windows/macOS"]
        UnitTests["Unit Tests<br/>with API keys"]
        RaceDetection["Race Detection<br/>go build -race"]
        ExampleRun["Example Execution"]
    end
    
    subgraph Release["release.yml"]
        Checkout["Checkout code"]
        GoSetup["Setup Go"]
        DockerLogin["Login to DockerHub"]
        GoReleaserAction["Create release on GitHub<br/>(GoReleaser)"]
    end
    
    subgraph Artifacts["Deployment Artifacts"]
        GitHubRelease["GitHub Release<br/>multi-platform binaries"]
        DockerHub["DockerHub Images<br/>multi-arch"]
    end
    
    PullRequest --> BuildTest
    ManualDispatch --> BuildTest
    BuildTest --> Release
    GitTag --> Release
    
    Release --> GitHubRelease
    Release --> DockerHub
```

**Diagram: High-Level CI/CD Pipeline**

### Build and Test Workflow

The `build-test.yml` workflow handles linting, building, and testing across various platforms. This workflow ensures code quality and functional correctness. For details, see [CI/CD Pipeline](#7.2) and [Testing Infrastructure](#7.3).

### Release Process

The release pipeline is triggered by Git tags matching the pattern `v*` or via manual workflow dispatch [.github/workflows/release.yml:4-7](). This workflow uses GoReleaser to automate the creation of GitHub releases, multi-platform binaries, and Docker images.

```mermaid
graph TD
    TagPush["Git Tag Push<br/>v2.x.x"]
    ManualTrigger["Manual Workflow Dispatch"]
    
    subgraph ReleaseJob["release job: ubuntu-latest-16-cores"]
        CheckoutFull["actions/checkout@v6<br/>fetch-depth: 0"]
        SetupGo["projectdiscovery/actions/setup/go@v1"]
        DockerLogin["docker/login-action@v4<br/>DockerHub credentials"]
        GoReleaserAction["projectdiscovery/actions/goreleaser@v1<br/>release: true"]
    end
    
    subgraph Secrets["Environment Secrets"]
        GitHubToken["GITHUB_TOKEN<br/>Release creation"]
        DockerUsername["DOCKER_USERNAME"]
        DockerToken["DOCKER_TOKEN"]
        SlackWebhook["RELEASE_SLACK_WEBHOOK<br/>Notifications"]
        DiscordID["DISCORD_WEBHOOK_ID"]
        DiscordToken["DISCORD_WEBHOOK_TOKEN"]
    end
    
    subgraph Outputs["Release Outputs"]
        GitHubReleasePage["GitHub Release Page<br/>Changelog + Binaries"]
        MultiPlatformBins["Platform-Specific Binaries<br/>linux/windows/darwin<br/>amd64/arm64/arm"]
        Checksums["Checksums File<br/>SHA256 hashes"]
        DockerHubImages["DockerHub Images<br/>projectdiscovery/subfinder"]
    end
    
    TagPush --> CheckoutFull
    ManualTrigger --> CheckoutFull
    CheckoutFull --> SetupGo
    SetupGo --> DockerLogin
    DockerLogin --> GoReleaserAction
    
    GitHubToken -.->|"auth"| GoReleaserAction
    DockerUsername -.->|"auth"| DockerLogin
    DockerToken -.->|"auth"| DockerLogin
    SlackWebhook -.->|"notify"| GoReleaserAction
    DiscordID -.->|"notify"| GoReleaserAction
    DiscordToken -.->|"notify"| GoReleaserAction
    
    GoReleaserAction --> GitHubReleasePage
    GoReleaserAction --> MultiPlatformBins
    GoReleaserAction --> Checksums
    GoReleaserAction --> DockerHubImages
```

**Diagram: Release Workflow Details**

The `release.yml` workflow [.github/workflows/release.yml:1-34]() performs the following steps:
1.  **Checkout Code**: Fetches the full Git history using `actions/checkout@v6` [].github/workflows/release.yml:13-16]().
2.  **Setup Go**: Configures the Go environment using `projectdiscovery/actions/setup/go@v1` [.github/workflows/release.yml:18]().
3.  **Docker Login**: Authenticates with DockerHub using provided secrets [.github/workflows/release.yml:20-24]().
4.  **Create Release**: Executes GoReleaser to build binaries, create GitHub releases, and publish Docker images [.github/workflows/release.yml:26-34](). This step also handles notifications to Slack and Discord.

**Sources:** [.github/workflows/release.yml:1-34](), [.goreleaser.yml:37-67]()

## Deployment Artifacts

The release process produces multiple deployment artifacts for different consumption methods:

### GitHub Release Binaries

GoReleaser generates pre-compiled binaries for various platforms and architectures, as defined in `.goreleaser.yml` [.goreleaser.yml:10-18](). These are packaged into zip archives [.goreleaser.yml:29-32]().
-   **Naming**: `subfinder_<version>_<os>_<arch>.zip` [.goreleaser.yml:32]()
-   **Checksums**: SHA256 checksums are generated for all artifacts [.goreleaser.yml:34-35]().

### Docker Images

Docker images are built and pushed to DockerHub under the `projectdiscovery/subfinder` repository [.goreleaser.yml:38-39]().
-   **Tags**: `latest`, `v<major>`, `v<major>.<minor>`, and the full Git tag `{{ .Tag }}` are applied [.goreleaser.yml:40-43]().
-   **Platforms**: Images are built for `linux/amd64`, `linux/arm64`, and `linux/arm/v6` [.goreleaser.yml:50-52]().
-   **Labels**: OCI image labels are applied, including creation date, version, and commit hash [.goreleaser.yml:45-49]().

### Distribution Channels

| Artifact Type | Location | Update Frequency |
|---------------|----------|------------------|
| Source Code   | GitHub repository | Every commit |
| Binary Releases | GitHub Releases | Tagged versions |
| Docker Images | DockerHub | Tagged versions + latest |
| Go Module     | pkg.go.dev | Automatic via proxy |

**Sources:** [Dockerfile:10-15](), [.github/workflows/release.yml:26-34](), [.goreleaser.yml:10-57]()

## Build Requirements

### Local Development Build

Minimum requirements for building from source:

| Component | Requirement |
|-----------|-------------|
| Go Version | 1.26.0 or later [go.mod:3]() |
| OS | Linux, macOS, or Windows |
| RAM | 2GB minimum (4GB recommended) |
| Disk Space | 500MB for dependencies and build |

### Docker Build

Docker build requirements (handled by GitHub Actions for releases):
-   Docker Engine 18.09+ (for multi-stage builds)
-   BuildKit support (for efficient layer caching)
-   1GB RAM for build container
-   Network access for `go mod tidy`

### CI/CD Requirements

GitHub Actions runner specifications:
-   **Build/Test**: Standard runners (ubuntu/windows/macOS-latest)
-   **Release**: 16-core runner (`ubuntu-latest-16-cores`) for faster multi-platform compilation [.github/workflows/release.yml:11]()

**Sources:** [go.mod:3](), [.github/workflows/release.yml:11](), [Dockerfile:1-15]()

---

