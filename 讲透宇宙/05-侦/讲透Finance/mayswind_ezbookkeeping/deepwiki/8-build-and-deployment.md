<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · page 8 Build and Deployment · fetched 2026-11-12 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitea/workflows/docker-release.yml](.gitea/workflows/docker-release.yml)
- [.gitea/workflows/docker-snapshot.yml](.gitea/workflows/docker-snapshot.yml)
- [.github/actions/build-freebsd-backend/action.yml](.github/actions/build-freebsd-backend/action.yml)
- [.github/actions/build-freebsd-package/action.yml](.github/actions/build-freebsd-package/action.yml)
- [.github/actions/build-linux-docker-and-package/action.yml](.github/actions/build-linux-docker-and-package/action.yml)
- [.github/actions/build-macos-backend/action.yml](.github/actions/build-macos-backend/action.yml)
- [.github/actions/build-macos-package/action.yml](.github/actions/build-macos-package/action.yml)
- [.github/actions/build-windows-backend/action.yml](.github/actions/build-windows-backend/action.yml)
- [.github/workflows/build-non-main-branch.yml](.github/workflows/build-non-main-branch.yml)
- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/build-snapshot.yml](.github/workflows/build-snapshot.yml)
- [Dockerfile](Dockerfile)
- [build.bat](build.bat)
- [build.ps1](build.ps1)
- [build.sh](build.sh)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [third-party-dependencies.json](third-party-dependencies.json)

</details>



This page provides a high-level overview of the build pipeline, dependency management, CI workflows, database schema management, deployment options, and testing infrastructure for ezBookkeeping. 

ezBookkeeping combines a Go backend binary with a Vite-compiled Vue.js frontend [README.md](). Both parts are built and packaged together for distribution via standalone archives or Docker containers [build.sh:228-266](), [Dockerfile:1-58]().

Sources: [build.sh:228-266](), [Dockerfile:1-58]()

---

## Overview

The build and deployment lifecycle encompasses source code compilation, third-party dependency resolution, database schema migrations, multi-platform container packaging, and automated test execution. Cross-platform build scripts (`build.sh`, `build.bat`, `build.ps1`) orchestrate linting, unit testing, and artifact assembly for development and production environments [build.sh:31-50](), [build.bat:45-62]().

```text
ezbookkeeping/
├── ezbookkeeping          # Go backend binary (statically linked)
├── dist/                  # Vite-compiled frontend assets
├── conf/                  # Default configuration files
├── templates/             # Email and HTML templates
└── docker/                # Container entrypoints and scripts
```

Sources: [build.sh:228-266](), [Dockerfile:40-58]()

---

## Build System

The project provides cross-platform build scripts supporting four primary execution types: `backend`, `frontend`, `package`, and `docker` [build.sh:37-41](). These scripts automate toolchain validation, linting (`go vet`, `eslint`), unit testing (`go test`, `vitest`), and binary compilation with embedded version metadata (`main.Version`, `main.CommitHash`, `main.BuildUnixTime`) [build.sh:109-192](), [build.sh:194-226]().

For details on Vite scripts, TypeScript compilation, CI workflows, and optimization flags, see [Build System](#8.1).

### Build Script Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
    Start["StartBuildProcess"]
    End["ArtifactsReady"]
    end

    subgraph "Code Entity Space"
    Script["build.sh / build.bat / build.ps1"]
    ParseArgs["parse_args()"]
    CheckDeps["check_type_dependencies()"]
    SetParams["set_build_parameters()"]
    
    BuildBackend["build_backend()"]
    BuildFrontend["build_frontend()"]
    BuildPackage["build_package()"]
    BuildDocker["build_docker()"]
    
    BackendBinary["ezbookkeeping"]
    FrontendDist["dist/"]
    PackageArchive["ezbookkeeping-*.tar.gz"]
    DockerImage["ezbookkeeping:latest"]
    end

    Start --> Script
    Script --> ParseArgs
    ParseArgs --> CheckDeps
    CheckDeps --> SetParams
    SetParams --> BuildBackend
    SetParams --> BuildFrontend
    SetParams --> BuildPackage
    SetParams --> BuildDocker
    
    BuildBackend --> BackendBinary
    BuildFrontend --> FrontendDist
    BuildPackage --> BackendBinary
    PackageArchive --> End
    DockerImage --> End
```
Sources: [build.sh:37-51](), [build.sh:53-97](), [build.sh:228-266](), [build.bat:45-62](), [build.bat:71-91]()

---

## Dependency Management

Dependencies are strictly managed for both runtime environments. Backend dependencies are defined in `go.mod` targeting Go 1.27.3 [go.mod:3](), leveraging modules like `github.com/gin-gonic/gin` and `xorm.io/xorm` [go.mod:16](), [go.mod:39](). Frontend dependencies are governed by `package.json`, incorporating Vue 3, Pinia, Vuetify, and Framework7 [package.json:21-52]().

For details on version locking, third-party attributions, and dependency update pipelines, see [Dependency Management](#8.2).

Sources: [go.mod:3](), [go.mod:16](), [go.mod:39](), [package.json:21-52]()

---

## Database Schema Management

ezBookkeeping uses Xorm ORM to interact with supported relational databases (SQLite, MySQL, and PostgreSQL). Schema initialization and upgrades are handled automatically during application startup via Xorm's `SyncStructs` mechanism, while administrative CLI commands support manual schema validation and data integrity checks. The Docker entrypoint script executes the main application binary, which handles schema synchronization [docker/docker-entrypoint.sh:14]().

For details on migration commands and schema definitions, see [Database Schema Management](#8.3).

Sources: [docker/docker-entrypoint.sh:14]()

---

## Deployment Options

The application supports multiple deployment strategies, including standalone binary execution, systemd service configuration, and Docker containerization. The `Dockerfile` implements a multi-stage build pipeline to separate build-time toolchains from the lean production runtime image [Dockerfile:1-58](). The `docker-entrypoint.sh` script handles initial configuration and starts the `ezbookkeeping` server [docker/docker-entrypoint.sh:11-14]().

For details on container volumes, environment variables, systemd files, and storage backends, see [Deployment Options](#8.4).

### Docker Build Multi-Stage Pipeline
```mermaid
flowchart LR
    subgraph "Natural Language Space"
    SourceCode["SourceCodeRepository"]
    Container["ProductionContainer"]
    end

    subgraph "Code Entity Space"
    S1["be-builder<br/>golang:1.27.3-alpine3.24"]
    S2["fe-builder<br/>node:26.13.0-alpine3.24"]
    S3["COPY --from=be-builder /go/src/github.com/mayswind/ezbookkeeping/ezbookkeeping"]
    S4["COPY --from=fe-builder /go/src/github.com/mayswind/ezbookkeeping/dist"]
    S5["ENTRYPOINT /docker-entrypoint.sh"]
    end

    SourceCode --> S1
    SourceCode --> S2
    S1 -->|"ezbookkeeping"| S3
    S2 -->|"dist/"| S4
    S3 --> Container
    S4 --> Container
    S5 --> Container
```
Sources: [Dockerfile:1-58](), [docker/docker-entrypoint.sh:1-15]()

---

## Testing Infrastructure

The testing subsystem ensures code quality across both backend and frontend codebases. Go unit tests cover core business logic, converters, exchange rates, and utilities utilizing fixtures under `testdata/`. Frontend unit tests use `vitest` to validate components and stores under `src/lib/__tests__` and `src/core/__tests__` [package.json:19](). The `build.sh` script includes steps to execute both backend (`go test`) and frontend (`npm run test`) unit tests, which can be skipped using the `--no-test` option or `SKIP_TESTS` environment variable [build.sh:75-76](), [build.sh:158-173](), [build.sh:208-217]().

For details on test fixtures, execution flags, and CI test pipelines, see [Testing Infrastructure](#8.5).

Sources: [package.json:19](), [build.sh:75-76](), [build.sh:158-173](), [build.sh:208-217]()

---

