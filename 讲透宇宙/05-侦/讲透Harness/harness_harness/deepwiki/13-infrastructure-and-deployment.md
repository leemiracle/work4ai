<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 13 Infrastructure and Deployment · fetched 2026-11-13 -->

# Infrastructure and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/workflows/ci-lint.yml](.github/workflows/ci-lint.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.uiv2](Dockerfile.uiv2)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [app/api/request/context.go](app/api/request/context.go)
- [app/services/importer/provider.go](app/services/importer/provider.go)
- [app/services/importer/provider_test.go](app/services/importer/provider_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [go.tool.mod](go.tool.mod)
- [go.tool.sum](go.tool.sum)
- [ssh/log.go](ssh/log.go)
- [ssh/middleware.go](ssh/middleware.go)
- [ssh/server.go](ssh/server.go)
- [ssh/wire.go](ssh/wire.go)
- [types/enum/user_test.go](types/enum/user_test.go)
- [version/version.go](version/version.go)

</details>



The Harness Gitness platform is designed as a portable, high-performance DevOps platform. The infrastructure supports multiple deployment modes, ranging from single-binary local execution to containerized orchestration via Kubernetes. This section documents the build system, containerization strategies, and developer tooling that facilitate the platform's lifecycle.

## Deployment Infrastructure

Gitness is primarily distributed as a multi-architecture Docker image. The deployment strategy focuses on an "all-in-one" approach where the frontend, backend, and integrated services (like the Git engine and SSH server) are bundled together.

### Containerization
The platform utilizes multi-stage Dockerfiles to produce lean production images.
*   **Web Build**: Compiles the React frontend using Node 16 [Dockerfile:4-17]().
*   **Go Builder**: Compiles the backend binary with `CGO_ENABLED=1` for SQLite support and injects versioning metadata (Git commit, major/minor/patch versions) via `LDFLAGS` [Dockerfile:21-62]().
*   **Final Image**: Uses an `alpine/git:2.49.1` base to provide necessary Git binaries, exposes ports `3000` (HTTP) and `3022` (SSH), and sets default environment variables for database and storage paths [Dockerfile:72-96]().
*   **UIv2 Support**: An alternative `Dockerfile.uiv2` exists to build images using the `harness/opensource-ui` standalone assets [Dockerfile.uiv2:6-31]().

### Environment Configuration
The application is configured via environment variables. For local development, these are typically stored in a `.local.env` file and loaded via the `Makefile` [Makefile:11-14](). Key configurations include:
*   **Database**: Selection between `sqlite3` and `postgres` drivers [Dockerfile:81-82]().
*   **Storage**: Configuration for the Git root and registry filesystem root [Dockerfile:79-80]().
*   **SSH**: Settings for the internal SSH server used for Git operations [ssh/server.go:88-108]().

For details on Kubernetes deployment and advanced Docker configurations, see [Docker and Helm Deployment](#13.1).

## Build System and Developer Tooling

The Gitness build system is centered around a `Makefile` that orchestrates code generation, linting, and binary compilation.

### Build Pipeline and Tools
The system relies on several Go-based tools for code generation and maintenance:
*   **Wire**: Used for compile-time dependency injection [Makefile:171-173]().
*   **Dbmate**: Manages database migrations [Makefile:175-177]().
*   **Golangci-lint**: Executes the linting suite during CI and local development [Makefile:120-131]().
*   **Mockery**: Generates mocks for controller testing [Makefile:140-141]().

### Local Development Workflow
Developers can run the full suite of services locally by compiling the binary directly [Makefile:45-48]().
*   **Git Hooks**: The project uses `.githooks` to enforce pre-commit checks and standard commit message templates [Makefile:24-26]().
*   **CI Linter**: A GitHub Actions workflow (`ci-lint.yml`) runs `golangci-lint` and `yarn check:all` on every pull request [.github/workflows/ci-lint.yml:1-30]().
*   **Dependency Management**: Dependencies are managed via `go.mod` [go.mod:1-102]() and `go.tool.mod` for build-time tools [go.tool.mod:1-8]().

For details on Makefile targets and environment setup, see [Build System and Developer Tooling](#13.2).

## System Component Mapping

The following diagram bridges the high-level infrastructure concepts to the specific code entities and files that implement them.

### Infrastructure to Code Mapping
| Infrastructure Concept | Code Entity / File | Description |
| :--- | :--- | :--- |
| **Main Entrypoint** | `cmd/gitness` | The primary package for the all-in-one binary [Dockerfile:62](). |
| **SSH Server** | `ssh.Server` | Internal SSH server for Git protocol support [ssh/server.go:88](). |
| **Dependency Injection** | `cmd/gitness/wire_gen.go` | Generated wiring for all system components [Makefile:146-152](). |
| **Version Metadata** | `version.GitCommit` | Variables populated during build time via `LDFLAGS` [Dockerfile:59](). |
| **SCM Provider Logic** | `importer.getScmClientWithTransport` | Factory for creating SCM clients (GitHub, GitLab, etc.) [app/services/importer/provider.go:141](). |

### Build and Execution Flow
This diagram illustrates how the `Makefile` and `Dockerfile` interact with the source code to produce the final executable.

```mermaid
graph TD
    subgraph "Source_Space"
        A["cmd/gitness/wire.go"]
        B["web/package.json"]
        C[".local.env"]
    end

    subgraph "Build_Space_Makefile"
        D["make_wire"] --> E["wire_gen.go"]
        F["make_web-build"] --> G["web/dist/"]
        H["make_build"] --> I["gitness_binary"]
    end

    subgraph "Runtime_Space"
        I --> J["gitness_server_cmd"]
        J --> K["ssh_Server_Listen"]
        J --> L["http_Handler"]
    end

    A -- "Wire_Tool" --> E
    B -- "Yarn_Build" --> G
    E -- "Go_Build" --> I
    G -- "Docker_COPY" --> I
    C -- "Load_Env" --> J
```
**Sources:** [Makefile:41-48](), [Dockerfile:41-62](), [ssh/server.go:137-177]().

## Deployment Logic Association
The following diagram maps deployment configurations to the specific logic in the codebase that consumes them.

```mermaid
graph LR
    subgraph "Configuration_Environment"
        V1["GITNESS_DATABASE_DRIVER"]
        V2["GITNESS_SSH_ENABLE"]
        V3["GITNESS_GIT_ROOT"]
    end

    subgraph "Code_Logic"
        L1["cmd/gitness/main"]
        L2["ssh_Server_sanitize"]
        L3["Dockerfile_ENV"]
    end

    V1 --> L1
    V2 --> L2
    V3 --> L3

    L1 -- "Selects" --> D1["sqlite3_or_postgres"]
    L2 -- "Configures" --> D2["ssh_internal_server"]
    L3 -- "Sets_Defaults" --> D3["/data_volume"]
```
**Sources:** [ssh/server.go:110-135](), [Dockerfile:78-89](), [go.mod:54-65]().

---

**Child Pages:**
*   [Docker and Helm Deployment](#13.1)
*   [Build System and Developer Tooling](#13.2)

---

