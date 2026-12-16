<!-- source: DeepWiki mcp.deepwiki.com · repo heroiclabs/nakama · page 10 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/Dockerfile
- build/Dockerfile.dsym
- build/Dockerfile.local
- build/pluginbuilder/Dockerfile
- docker-compose-postgres.yml
- docker-compose-tests.yml
- docker-compose.yml

</details>



This page documents deployment strategies for Nakama, focusing on containerized and orchestrated environments. It covers Docker images, Docker Compose orchestration, database integration, plugin build environments, and production considerations. For server configuration, see page [2.1].

## Deployment Overview

Nakama is distributed as Docker images and is designed to run alongside a supported database (CockroachDB or PostgreSQL). Docker-based deployment is recommended for both development and production.

### Supported Deployment Modes

```mermaid
flowchart TB
    subgraph "DeploymentModes"
        DockerSingle["Docker Container"]
        DockerCompose["Docker Compose"]
        Kubernetes["Kubernetes (external)"]
    end

    subgraph "DatabaseBackends"
        CockroachDB["CockroachDB"]
        PostgreSQL["PostgreSQL"]
    end

    DockerSingle --> Nakama["nakama"]
    DockerCompose --> Nakama
    Kubernetes --> Nakama

    Nakama --> CockroachDB["cockroachdb/cockroach"]
    Nakama --> PostgreSQL["postgres"]
```

Sources: [docker-compose.yml:1-76](), [docker-compose-postgres.yml:1-53]()

## Docker Deployment

Nakama is distributed as Docker images via Docker Hub and the Heroic Labs registry. The images are based on Debian and include the full Nakama server. For details, see [Docker](#10.1).

### Official Docker Images

| Image | Description |
|-------|-------------|
| `heroiclabs/nakama` | Standard Nakama server image |
| `registry.heroiclabs.com/heroiclabs/nakama` | Alternative registry for the standard image |
| `heroiclabs/nakama-pluginbuilder` | Go plugin build environment |

### Container Ports

The Nakama container exposes the following ports:

| Port  | Purpose         |
|-------|-----------------|
| 7349  | gRPC API        |
| 7350  | HTTP API        |
| 7351  | Console UI      |

### Container and Code Entity Mapping

**Diagram: Nakama Container and Code Entities**

```mermaid
flowchart LR
    subgraph "NakamaContainer"
        NakamaBinary["/nakama/nakama (binary)"]
        DataVolume["/nakama/data (volume)"]
    end

    Client1["Game Client"] --> HttpApi["HTTP API (port 7350)"]
    Client2["Game Client"] --> GrpcApi["gRPC API (port 7349)"]
    Admin["Admin User"] --> Console["Console UI (port 7351)"]

    HttpApi --> NakamaBinary
    GrpcApi --> NakamaBinary
    Console --> NakamaBinary

    NakamaBinary <--> DataVolume
    NakamaBinary --> Database[("Database (CockroachDB/PostgreSQL)")]
```

Sources: [build/Dockerfile:58-61]()

### Docker Image Build Process

The Nakama Docker image uses a multi-stage build:

1. **Builder stage**: Compiles the Nakama binary from source using Go `1.26.3-bookworm`.
2. **Runtime stage**: Copies the binary into a minimal `debian:bookworm-slim` image.

The image includes a health check using the `nakama healthcheck` command.

Sources: [build/Dockerfile:18-65](), [build/Dockerfile.dsym:15-62]()

## Docker Compose Deployment

Docker Compose is recommended for orchestrating Nakama with its database and optional monitoring. For details, see [Docker Compose](#10.2).

### CockroachDB Example

The default `docker-compose.yml` uses CockroachDB and Prometheus:

**Diagram: docker-compose.yml Service Relationships**

```mermaid
flowchart TB
    subgraph "docker-compose.yml"
        CockroachDB["cockroachdb (service)"]
        CRDBData["data (volume)"]
        Nakama["nakama (service)"]
        NakamaData["/nakama/data (volume)"]
        Prometheus["prometheus (service)"]
    end

    Nakama -- "SQL (root@cockroachdb:26257)" --> CockroachDB
    CockroachDB <--> CRDBData
    Nakama <--> NakamaData
    Nakama -- "Prometheus metrics (9100)" --> Prometheus
    Prometheus -- "scrape_configs.nakama" --> Nakama

    Client["Game Client"] -- "API (7350/7349)" --> Nakama
```

- CockroachDB runs as a single node with persistent storage.
- Nakama mounts the local directory as `/nakama/data`.
- Prometheus scrapes Nakama metrics via `metrics.prometheus_port 9100`.

Sources: [docker-compose.yml:1-76]()

### PostgreSQL Example

The `docker-compose-postgres.yml` provides a PostgreSQL-based setup:

**Diagram: docker-compose-postgres.yml Service Relationships**

```mermaid
flowchart TB
    subgraph "docker-compose-postgres.yml"
        PostgreSQL["postgres (service)"]
        PgData["data (volume)"]
        Nakama["nakama (service)"]
        NakamaData["/nakama/data (volume)"]
    end

    Nakama -- "SQL (postgres:localdb@postgres:5432/nakama)" --> PostgreSQL
    PostgreSQL <--> PgData
    Nakama <--> NakamaData

    Client["Game Client"] -- "API (7350/7349)" --> Nakama
```

Sources: [docker-compose-postgres.yml:1-53]()

### Configuration via Entrypoint

Compose files configure Nakama using the `entrypoint` to perform migrations and set runtime flags:

- `migrate up`: Runs database migrations before starting the server.
- `--database.address`: Connection string for the DB backend.
- `--logger.level`: Verbosity of server logs.

Sources: [docker-compose.yml:21-26](), [docker-compose-postgres.yml:24-29]()

## Plugin Build Environment

For building Go plugins for Nakama's runtime, use the `heroiclabs/nakama-pluginbuilder` Docker image. This image provides the correct Go toolchain and dependencies for plugin compatibility.

**Diagram: Plugin Build and Load Flow with Code Entities**

```mermaid
flowchart LR
    subgraph "PluginBuild"
        PluginSource["Go source code (*.go)"]
        PluginBuilder["heroiclabs/nakama-pluginbuilder (Docker)"]
        GoCompiler["go build -buildmode=plugin"]
        PluginSO["plugin .so file"]
    end

    subgraph "NakamaServer"
        NakamaBinary["/nakama/nakama"]
        PluginLoader["Go runtime loader"]
    end

    PluginSource --> PluginBuilder
    PluginBuilder --> GoCompiler
    GoCompiler --> PluginSO
    PluginSO --> NakamaBinary
    NakamaBinary --> PluginLoader
```

- The plugin builder image uses `CGO_ENABLED=1` to support shared object compilation.
- Plugins must be built with the same Go version and OS/arch as the Nakama server image to avoid ABI mismatches.

Sources: [build/pluginbuilder/Dockerfile:18-44]()

## Testing Deployment

A dedicated Docker Compose file (`docker-compose-tests.yml`) is provided for integration and unit testing. It sets up:

- A PostgreSQL database (`db`)
- A Nakama server instance (`nakama`)
- A Go test runner container (`test`) using `golang:1.26.3`

**Diagram: Test Environment Service and Code Mapping**

```mermaid
flowchart TB
    subgraph "docker-compose-tests.yml"
        DB["db (PostgreSQL)"]
        Nakama["nakama (built from build/Dockerfile)"]
        TestRunner["test (golang:1.26.3)"]
    end

    TestRunner -- "go test ./..." --> Nakama
    TestRunner -- "TEST_DB_URL" --> DB
    Nakama -- "--database.address" --> DB
```

Sources: [docker-compose-tests.yml:1-67]()

## Production Deployment Considerations

### High Availability
- Use a clustered database (CockroachDB or PostgreSQL with replication).
- Deploy multiple Nakama instances behind a load balancer.
- Ensure all Nakama instances share the same database and configuration.

### Monitoring
- Nakama exposes Prometheus metrics on a configurable port (default `9100` in compose).
- The `docker-compose.yml` includes a Prometheus configuration to scrape the `/` path on the Nakama metrics port.

Sources: [docker-compose.yml:51-74]()

### Debugging Deployments
For debugging issues in production, a special Docker image with debug symbols (`Dockerfile.dsym`) is available. This image uses `-gcflags "all=-N -l"` to disable optimizations and inlining, facilitating easier stack trace analysis and debugging.

Sources: [build/Dockerfile.dsym:15-62]()

---

