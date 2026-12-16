<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/katana · page 8 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/dockerhub-push.yml](.github/workflows/dockerhub-push.yml)
- [.github/workflows/release-binary.yml](.github/workflows/release-binary.yml)
- [Dockerfile](Dockerfile)
- [SECURITY.md](SECURITY.md)

</details>



This page documents the various methods for deploying Katana, a fast web crawling system, in different environments. It covers installation options, containerization strategies, and deployment considerations. For information about Katana's architecture and components, see [Architecture](#2).

## Installation Methods

Katana can be deployed through multiple methods, each suited for different environments and use cases.

```mermaid
flowchart TD
    subgraph "DeploymentOptions"
        A["Binary Installation"] --> A1["Pre-built Binaries"]
        A --> A2["Build from Source"]
        B["Container Deployment"] --> B1["Docker"]
        C["CI/CD Integration"] --> C1["GitHub Actions"]
    end
```

Sources: [Dockerfile](), [.github/workflows/release-binary.yml](), [.github/workflows/dockerhub-push.yml]()

### Binary Installation

Pre-built binaries are available for various operating systems:

| Operating System | Architectures | Release Workflow |
|------------------|---------------|------------------|
| Linux            | amd64, arm64  | goreleaser       |
| macOS            | amd64, arm64  | goreleaser       |
| Windows          | amd64         | goreleaser       |

To install Katana from binaries:

1. Download the appropriate binary for your system from the [GitHub Releases page](https://github.com/projectdiscovery/katana/releases)
2. Extract the archive
3. Move the binary to a location in your PATH

Sources: [.github/workflows/release-binary.yml:9-82]()

### Docker Deployment

Katana provides official Docker images that include all necessary dependencies, including Chromium for headless browsing capability.

#### Docker Image Structure

```mermaid
flowchart TD
    subgraph "KatanaDockerImage"
        A["Alpine Base Image"] --> B["Installed Dependencies"]
        B --> B1["bind-tools"]
        B --> B2["ca-certificates"]
        B --> B3["chromium"]
        A --> C["Katana Binary"]
        C --> D["ENTRYPOINT"]
    end
```

Sources: [Dockerfile:8-12]()

#### Basic Docker Usage

```bash
# Basic usage
docker run projectdiscovery/katana -u https://example.com

# With volume mounting for output
docker run -v $(pwd):/output projectdiscovery/katana -u https://example.com -o /output/results.txt
```

Sources: [Dockerfile]()

## Docker Image Architecture

The Katana Docker image uses a multi-stage build process to create an optimized container:

```mermaid
flowchart TD
    subgraph "BuildStage"
        A["golang:1.23-alpine"] --> B["Install Build Dependencies"]
        B --> B1["git"]
        B --> B2["gcc"]
        B --> B3["musl-dev"]
        B --> C["Copy Source Code"]
        C --> D["Download Go Modules"]
        D --> E["Build Katana Binary"]
    end
    
    subgraph "FinalStage"
        F["alpine:3.20.3"] --> G["Install Runtime Dependencies"]
        G --> G1["bind-tools"]
        G --> G2["ca-certificates"]
        G --> G3["chromium"]
        E --> H["Copy Binary from Build Stage"]
        H --> I["Set ENTRYPOINT to katana"]
    end
```

Sources: [Dockerfile:1-12]()

The multi-stage build approach provides several advantages:
- Smaller final image size
- Only necessary runtime dependencies included
- Separation of build and runtime environments

## CI/CD Pipeline

Katana employs GitHub Actions for continuous integration and delivery, automatically building and publishing releases.

```mermaid
flowchart TD
    A["New Git Tag (v*)"] --> B["Release Binary Workflow"]
    B --> C1["Build for Linux"]
    B --> C2["Build for macOS"]
    B --> C3["Build for Windows"]
    C1 --> D["GitHub Release"]
    C2 --> D
    C3 --> D
    D --> E["Docker Push Workflow"]
    E --> F["Build Multi-architecture Images"]
    F --> G["Push to Docker Hub"]
    G --> G1["Tag: latest"]
    G --> G2["Tag: version specific"]
```

Sources: [.github/workflows/release-binary.yml:1-82](), [.github/workflows/dockerhub-push.yml:1-40]()

### Binary Release Process

The binary release workflow:
1. Triggers when a new tag with pattern "v*" is pushed
2. Builds executables for multiple platforms (Linux, macOS, Windows)
3. Uses goreleaser to package and publish releases to GitHub
4. Supports both amd64 and arm64 architectures for Linux and macOS

Sources: [.github/workflows/release-binary.yml:9-82]()

### Docker Image Publication

The Docker publication workflow:
1. Triggers after the binary release workflow completes
2. Builds multi-architecture Docker images (amd64, arm64)
3. Publishes images to Docker Hub with appropriate tags
4. Uses the version from the GitHub release as the Docker image tag

Sources: [.github/workflows/dockerhub-push.yml:1-40]()

## Deployment Considerations

### System Requirements

Minimum requirements for running Katana:

| Deployment Method | CPU     | RAM   | Storage | Notes                                |
|-------------------|---------|-------|---------|--------------------------------------|
| Binary            | 1 core  | 512MB | 100MB   | More resources needed for large crawls |
| Docker            | 2 cores | 1GB   | 500MB   | Includes Docker overhead and Chromium |

### Headless Browser Support

When deploying Katana with headless browser support:

1. For binary installations, ensure Chromium/Chrome is installed on the host system
2. For Docker deployment, Chromium is pre-installed in the container

The Docker image includes Chromium by default, making it ready for headless browser crawling without additional configuration.

Sources: [Dockerfile:9]()

### Security Considerations

For secure deployment:

1. Run with appropriate permissions
2. Follow the security policy for reporting vulnerabilities
3. Keep Katana and its dependencies updated

Sources: [SECURITY.md:1-5]()

## Dependency Management

Katana uses GitHub's Dependabot for automatic dependency updates:

- Go modules are updated weekly
- Docker base images are updated weekly
- GitHub Actions dependencies are maintained automatically

This ensures that deployments remain secure and up-to-date with the latest dependency versions.

Sources: [.github/dependabot.yml:1-45]()

## Related Pages

- For understanding Katana's architecture and components, see [Architecture](#2)
- For configuration options, see [Configuration](#4)
- For using Katana as a library in your applications, see [Using Katana as a Library](#10)

---

