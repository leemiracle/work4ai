<!-- source: DeepWiki mcp.deepwiki.com · repo crissyfield/super-trouper · page 4 Build, Release & Distribution · fetched 2026-11-16 -->

# Build, Release & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [etc/docker/Dockerfile](etc/docker/Dockerfile)
- [etc/homebrew/generate-cask.sh](etc/homebrew/generate-cask.sh)
- [etc/mcp-registry/server.json](etc/mcp-registry/server.json)

</details>



This page provides a high-level overview of how Super Trouper is built, released, and distributed. It covers the continuous integration (CI) pipeline, the packaging of release artifacts, and the various channels through which users can obtain the software. Detailed information for each topic is provided in the linked child pages.

## Release Pipeline & Cross-Compilation

The release pipeline for Super Trouper is managed through GitHub Actions, triggered on version tags [`.github/workflows/release.yml:4-6`](). This workflow handles the compilation of the `super-trouper` binary for various operating systems and architectures. A key aspect of this process is cross-compilation, which involves fetching Frida DevKits for different targets and utilizing tools like GoReleaser-cross and the Zig toolchain. The macOS arm64 build is handled on a dedicated `macos-15` runner due to specific linker requirements [`.github/workflows/release.yml:14-16`](), while other targets are built using GoReleaser within a Docker container on an `ubuntu-24.04` runner [`.github/workflows/release.yml:56-58`](). The process also includes building and publishing a multi-architecture Docker image [`.goreleaser.yaml:135-141`]().

For details, see [Release Pipeline & Cross-Compilation](#4.1).

### Release Pipeline Overview

```mermaid
graph TD
    A[Push Tag v*] --> B{GitHub Actions Workflow};
    B --> C{Build macOS ARM64};
    C --> D[Upload macOS ARM64 Artifact];
    B --> E{Build with GoReleaser};
    E --> F[Download macOS ARM64 Artifact];
    E --> G[Download Frida DevKits];
    E --> H[Download Zig Toolchain];
    E --> I[Run GoReleaser-cross in Docker];
    I --> J[Build Binaries for Linux/macOS x86_64/ARM64];
    I --> K[Generate Checksums];
    I --> L[Build Docker Images];
    J --> M[Create GitHub Release];
    K --> M;
    L --> M;
    D --> F;

    subgraph "GitHub Actions - release.yml"
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
        L
        M
    end
```
Sources: [`.github/workflows/release.yml:1-266`](), [`.goreleaser.yaml:1-141`]()

### Frida DevKit and Toolchain Integration

The build process dynamically fetches Frida Core DevKits for each target platform [`.github/workflows/release.yml:95-122`](). These devkits provide the necessary headers and static libraries for CGO compilation. The Zig toolchain is used to provide cross-compilers for `x86` and `musl` targets that are not natively available in the GoReleaser-cross base image [`.github/workflows/release.yml:125-135`](), [`.goreleaser.yaml:30-32`]().

```mermaid
graph TD
    A[GoReleaser Build Target] --> B{Environment Variables};
    B -- CGO_ENABLED=1 --> C[Go Compiler];
    B -- CC=cross-compiler --> C;
    B -- CGO_CFLAGS=-I${DEVKIT_INCLUDE} --> C;
    B -- CGO_LDFLAGS=-L${DEVKIT_LIB} --> C;
    C --> D[super-trouper Binary];

    subgraph "Frida DevKit & Toolchain"
        G[Frida DevKit]
        H[Zig Toolchain]
        G -- frida-core.h --> B;
        G -- libfrida-core.a --> B;
        H -- zig cc --> B;
    end

    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [`.github/workflows/release.yml:95-135`](), [`.goreleaser.yaml:15-90`]()

## Distribution Channels

Super Trouper is distributed through several channels to maximize accessibility. An npm launcher package `@crissyfield/super-trouper` is published to npm [etc/mcp-registry/server.json:12-17](), providing a convenient way for JavaScript/TypeScript developers to install and run the server. For macOS users, a Homebrew cask is generated [etc/homebrew/generate-cask.sh:38-62]() to allow installation via `brew install --cask super-trouper`. Additionally, the server is listed in the MCP Registry via `server.json` [etc/mcp-registry/server.json:1-20](), making it discoverable by MCP clients.

For details, see [Distribution Channels](#4.2).

### Distribution Channel Overview

```mermaid
graph TD
    A[GitHub Release] --> B[npm Registry];
    A --> C[Homebrew Tap];
    A --> D[MCP Registry];
    B --> E[npm install @crissyfield/super-trouper];
    C --> F[brew install --cask super-trouper];
    D --> G[MCP Client Discovery];
```
Sources: [etc/mcp-registry/server.json:1-20](), [etc/homebrew/generate-cask.sh:1-63]()

## Developer Tooling & Conventions

This section outlines the tools and conventions used during development to ensure code quality, consistency, and maintainability. It covers the management of Go module dependencies, the configuration for `golangci-lint` for static analysis, the `.gitignore` file for version control hygiene, and the `AGENTS.md` document which specifies contributor rules and guidelines. Adhering to these conventions helps streamline development and collaboration.

For details, see [Developer Tooling & Conventions](#4.3).

---

