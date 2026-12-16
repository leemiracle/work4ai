<!-- source: DeepWiki mcp.deepwiki.com · repo alfredxw/denova · page 8 Infrastructure & Build Pipeline · fetched 2026-11-12 -->

# Infrastructure & Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/release.yml
- cmd/denova/main.go
- cmd/denova/main_test.go
- internal/api/handler_lore_classification_test.go
- internal/api/server.go
- internal/app/image/interactive_test.go
- npm/.gitignore
- scripts/bootstrap.sh
- scripts/build-github-release.sh
- scripts/build-npm-package.mjs
- scripts/install.sh
- scripts/install_test.sh
- scripts/restart-backend.sh
- scripts/restart-dev.ps1

</details>



The Denova infrastructure encompasses the complete lifecycle of the application, from local development and automated testing to cross-platform release packaging and in-app updates. The pipeline is designed to ensure consistency across Go and Node.js environments while providing a robust distribution mechanism for end-users.

### Pipeline Overview

The infrastructure is centered around GitHub Actions for CI/CD, with local shell and PowerShell scripts facilitating development workflows. The build process unifies the Go backend and Vite-based React frontend into a single distributable archive.

Denova Build Hierarchy:
1.  **Validation**: Linting, i18n key checks, and unit tests for both Go and TypeScript.
2.  **Frontend Build**: Production compilation of the React application via Vite.
3.  **Backend Compilation**: Cross-platform Go builds with version metadata injection.
4.  **Packaging**: Bundling binaries, assets, and skills into platform-specific archives (tar.gz/zip).
5.  **Distribution**: GitHub Release assets and `npm` package publishing.

### CI/CD & Release Process

Automated workflows handle the verification of every pull request and the generation of production releases. The release pipeline performs rigorous metadata validation to ensure that `package.json` versions, `CHANGELOG.md` entries, and Git tags are perfectly synchronized before artifacts are published [.github/workflows/release.yml:49-61]().

For details on GitHub Actions, cross-platform compilation, and the npm distribution, see **[CI/CD & Release Process](#8.1)**.

### In-App Update System

Denova includes a self-updating mechanism that allows users to upgrade to the latest version directly from the UI. This system relies on a secondary `denova-updater` binary that manages the process of downloading, verifying checksums, and replacing the application files while the main process is staged for restart [scripts/build-github-release.sh:190-192]().

For details on the update manifest, verification logic, and the updater binary, see **[In-App Update System](#8.2)**.

### Development Environment Tools

To maintain high developer velocity, the codebase includes scripts to manage the dual-process (Go + Vite) architecture. These tools handle port conflict resolution, LAN access configuration, and clean process termination.

| Script | Platform | Purpose |
| :--- | :--- | :--- |
| `bootstrap.sh` | Linux/macOS | Starts backend (Go) and frontend (Vite) concurrently [.scripts/bootstrap.sh:247-253](). |
| `restart-dev.ps1` | Windows | Safely stops existing Denova/Vite processes and restarts the environment [.scripts/restart-dev.ps1:116-141](). |
| `install.sh` | POSIX | One-command installation script for end-users [.scripts/install.sh:1-6]() |

### Build Pipeline Logic

The following diagram illustrates how the build scripts bridge the gap between source code and the final distribution artifacts.

**Build Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Source Space"
        SRC_GO["cmd/denova/*.go"]
        SRC_TS["web/src/**/*"]
        SKILLS["skills/"]
    end

    subgraph "Build Entity Space (Code)"
        B_SH["build-github-release.sh"]
        B_INFO["internal/buildinfo"]
        VITE["pnpm build (Vite)"]
    end

    subgraph "Artifact Space"
        BIN_DENOVA["denova binary"]
        BIN_UPDATER["denova-updater binary"]
        DIST_WEB["web/dist/"]
        ARCHIVE["denova-{version}-{platform}.tar.gz"]
    end

    SRC_GO -->|go build -ldflags| BIN_DENOVA
    SRC_GO -->|go build| BIN_UPDATER
    B_INFO -->|Injected Version| BIN_DENOVA
    SRC_TS --> VITE --> DIST_WEB
    
    B_SH --> BIN_DENOVA
    B_SH --> BIN_UPDATER
    B_SH --> DIST_WEB
    B_SH --> SKILLS
    
    BIN_DENOVA --> ARCHIVE
    BIN_UPDATER --> ARCHIVE
    DIST_WEB --> ARCHIVE
    SKILLS --> ARCHIVE

    Sources: [scripts/build-github-release.sh:179-228](), [internal/buildinfo/buildinfo.go:1-7]()
```

### System Process Management

During development and installation, the system must manage process lifecycles to avoid port collisions and stale instances. The `reserveBackendListener` function in the backend ensures that the HTTP port is claimed atomically before the server starts [cmd/denova/main.go:240-244]().

**Process & Port Management**
```mermaid
sequenceDiagram
    participant Script as scripts/bootstrap.sh
    participant Main as cmd/denova/main.go
    participant Net as internal/api/server.go
    participant Vite as Vite Dev Server

    Script->>Main: go run (with --dev)
    Main->>Main: reserveBackendListener()
    Note over Main: Claims port (default 8080)
    Main->>Vite: startViteDev(frontendPort, backendPort)
    Main->>Net: NewServerWithListener()
    Vite->>Main: Proxy requests to backendPort
    Net->>Net: srv.Run()
    Note over Net: Hertz starts on reserved listener
```
Sources: [cmd/denova/main.go:59-64](), [cmd/denova/main.go:122-126](), [internal/api/server.go:32-34]()

---
**Sources:**
- [scripts/build-github-release.sh:1-239]()
- [.github/workflows/ci.yml:1-118]()
- [.github/workflows/release.yml:1-61]()
- [cmd/denova/main.go:26-140]()
- [scripts/bootstrap.sh:1-253]()
- [scripts/install.sh:1-222]()
- [scripts/restart-dev.ps1:13-141]()

---

