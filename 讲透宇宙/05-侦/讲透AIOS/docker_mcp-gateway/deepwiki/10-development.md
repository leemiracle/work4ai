<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 10 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docker-bake.hcl](docker-bake.hcl)
- [docs/database/README.md](docs/database/README.md)
- [pkg/db/db.go](pkg/db/db.go)
- [pkg/db/db_test.go](pkg/db/db_test.go)
- [pkg/db/migration_test.go](pkg/db/migration_test.go)
- [pkg/db/testdata/migrations/001_create_users.up.sql](pkg/db/testdata/migrations/001_create_users.up.sql)
- [pkg/db/testdata/migrations/002_create_posts.up.sql](pkg/db/testdata/migrations/002_create_posts.up.sql)
- [pkg/db/testdata/migrations/003_add_email.up.sql](pkg/db/testdata/migrations/003_add_email.up.sql)

</details>



This page covers the development workflow, build system, testing infrastructure, database management, and CI/CD pipeline for the Docker MCP Gateway project. It provides guidance for contributors on building, testing, and releasing the software.

For deployment instructions, see [Deployment](#11). For detailed build configuration reference, see [Configuration Reference](#13).

---

## Build System Architecture

The build system uses a combination of GNU Make, Docker multi-stage builds, and Docker Bake for cross-platform compilation and image generation.

```mermaid
graph TB
    subgraph "Local Development"
        Make["Makefile"]
        Docker["Dockerfile"]
        Bake["docker-bake.hcl"]
    end
    
    subgraph "Build Targets"
        CLI["docker-mcp CLI Binary"]
        Gateway["mcp-gateway Image"]
        DinD["mcp-gateway-dind Image"]
        Tools["Supporting Tools<br/>jcat, l4proxy, l7proxy, dns-forwarder"]
    end
    
    subgraph "Build Stages"
        Base["base Stage<br/>golang:1.25.5-alpine"]
        Lint["lint Stage<br/>golangci-lint"]
        Test["test Stage<br/>go test"]
        Format["format Stage<br/>goimports, gofumpt"]
        Build["build-docker-mcp Stage"]
        Package["package-docker-mcp Stage"]
    end
    
    subgraph "Outputs"
        Binaries["dist/<br/>Platform Binaries"]
        Images["Docker Images<br/>Registry"]
        Plugin["~/.docker/cli-plugins/<br/>docker-mcp"]
    end
    
    Make --> Docker
    Make --> Bake
    
    Docker --> Base
    Base --> Lint
    Base --> Test
    Base --> Format
    Base --> Build
    Build --> Package
    
    Make -. "make docker-mcp" .-> CLI
    Make -. "make docker-mcp-cross" .-> CLI
    Make -. "make push-mcp-gateway" .-> Gateway
    Make -. "make push-mcp-gateway" .-> DinD
    Bake -. "bake targets" .-> Tools
    
    Package --> Binaries
    Gateway --> Images
    DinD --> Images
    CLI --> Plugin
    
    style Make fill:#e1f5ff
    style Docker fill:#fff4e1
    style Package fill:#ffe1e1
```

**Sources:** [Makefile:1-82](), [Dockerfile:1-171](), [docker-bake.hcl:1-113]()

---

## Local Development Workflow

### Quick Build for Development

The fastest way to build the CLI for local development:

```bash
make docker-mcp
```

This target:
1. Builds the `docker-mcp` binary using `CGO_ENABLED=0` for static linking [Dockerfile:93]().
2. Applies the development version tag (`v0.0.0-dev` by default) [Makefile:3]().
3. Installs the binary to `~/.docker/cli-plugins/docker-mcp` [Makefile:67]().

**Key implementation details:**
- Binary location: `./dist/docker-mcp` (or `.exe` on Windows) [Makefile:65]().
- Installation path determined by OS: `DOCKER_MCP_CLI_PLUGIN_DST` variable [Makefile:10-13]().
- Version is set via Go linker flags: `-X $(MODULE)/cmd/docker-mcp/version.Version=$(DEV_VERSION)` [Makefile:65]().

**Sources:** [Makefile:64-68](), [Dockerfile:93]()

### Platform-Specific Builds

Build for a specific platform:

```bash
make docker-mcp-linux   # Linux amd64 and arm64
make docker-mcp-darwin  # macOS amd64 and arm64
make docker-mcp-windows # Windows amd64 and arm64
```

These targets output binaries to `./dist/<platform>_<arch>/docker-mcp` [Makefile:35-36]().

**Sources:** [Makefile:35-36]()

### Cross-Platform Build

Build binaries for all supported platforms:

```bash
make docker-mcp-cross
```

This builds for `linux/amd64`, `linux/arm64`, `darwin/amd64`, `darwin/arm64`, `windows/amd64`, and `windows/arm64` [Makefile:33]().

**Sources:** [Makefile:32-33](), [Dockerfile:85-114]()

---

## Database Management

The Gateway uses an embedded SQLite database for managing profiles and catalogs. For a deep dive, see [Database Management](#10.4).

### Schema and Migrations
The database schema is managed via `golang-migrate`. Migrations are embedded in the binary and run automatically on startup [pkg/db/db.go:41-42]().

### Concurrent Access Handling
To prevent race conditions during migration when multiple processes start (e.g., CLI and Gateway), the system uses an OS-level file lock located at `~/.docker/mcp/.mcp-toolkit-migration.lock` [pkg/db/db.go:167-168]().

```mermaid
graph TD
    Start["New() Called"] --> Lock["Acquire File Lock<br/>.mcp-toolkit-migration.lock"]
    Lock --> Check["Check Version & Dirty State"]
    Check --> Migrate["Run mig.Up()"]
    Migrate --> Unlock["Release File Lock"]
    Unlock --> Ready["Database Ready"]
```

**Sources:** [pkg/db/db.go:160-223](), [docs/database/README.md:32-82]()

---

## Testing Strategy

The project maintains a rigorous testing strategy including unit and integration tests. For details, see [Testing Strategy](#10.2).

### Unit Tests
Run via `make test`, which executes `go test -short` inside a Docker container [Dockerfile:69]().

### Integration Tests
Run via `make integration`, which targets functions matching `TestIntegration` [Makefile:62]().

### Migration Tests
Specific tests ensure that concurrent migrations do not result in a "dirty" database state [pkg/db/migration_test.go:89-140]().

**Sources:** [Makefile:58-63](), [pkg/db/migration_test.go:1-252]()

---

## CI/CD Pipeline

The project uses GitHub Actions for continuous validation and deployment. For details, see [CI/CD Pipeline](#10.3).

- **CI Workflow**: Validates PRs by running linting and tests across Linux, Darwin, and Windows [ .github/workflows/ci.yml:12-36]().
- **Main Workflow**: Runs on merges to `main`, performing cross-platform builds and pushing images to Docker Hub [ .github/workflows/main.yml:12-43]().
- **Validate Workflow**: Ensures documentation is up to date with the CLI command structure [ .github/workflows/validate.yml:19-53]().

**Sources:** [.github/workflows/ci.yml:1-36](), [.github/workflows/main.yml:1-43](), [.github/workflows/validate.yml:1-53]()

---

## Documentation Generation

The project auto-generates CLI reference documentation.

Update documentation files locally:
```bash
make docs
```

This uses a custom `docsgen` tool built from `docs/generator/generate.go` to produce Markdown and YAML reference files [Dockerfile:13-17]().

**Sources:** [Makefile:38-44](), [Dockerfile:13-31]()

---

## Child Pages
- [Build System](#10.1) — Explain Makefile targets, Docker build process, and cross-compilation
- [Testing Strategy](#10.2) — Document unit tests, integration tests, and testing infrastructure
- [CI/CD Pipeline](#10.3) — Explain GitHub Actions workflows for CI, release, and validation
- [Database Management](#10.4) — Document SQLite schema, migrations, and DAO layer
- [MCP Protocol SDK](#10.5) — Document the vendored MCP Go SDK and protocol implementation
- [Module Dependencies](#10.6) — List and explain major Go module dependencies

---

