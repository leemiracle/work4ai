<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/quickwit · page 5 Development and Deployment · fetched 2026-11-19 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/fmt/SKILL.md](.claude/skills/fmt/SKILL.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/dependency.yml](.github/workflows/dependency.yml)
- [.github/workflows/publish_cross_images.yml](.github/workflows/publish_cross_images.yml)
- [.github/workflows/publish_docker_images.yml](.github/workflows/publish_docker_images.yml)
- [.github/workflows/publish_lambda.yaml](.github/workflows/publish_lambda.yaml)
- [.github/workflows/publish_nightly_packages.yml](.github/workflows/publish_nightly_packages.yml)
- [.github/workflows/publish_release_packages.yml](.github/workflows/publish_release_packages.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/ui-ci.yml](.github/workflows/ui-ci.yml)
- [.localstack/init.sh](.localstack/init.sh)
- [Makefile](Makefile)
- [docker-compose.yml](docker-compose.yml)
- [quickwit/CLAUDE.md](quickwit/CLAUDE.md)
- [quickwit/Makefile](quickwit/Makefile)
- [quickwit/diesel-guard.toml](quickwit/diesel-guard.toml)

</details>



This document provides comprehensive guidance for developers and operators working with the Quickwit codebase. It covers local development environment setup, build processes, testing infrastructure, continuous integration/continuous deployment (CI/CD) pipelines, and production deployment strategies.

For configuration details, see [Configuration](#4). For information about the internal service architecture, see [Core Services](#2).

---

## Development Environment Setup

Quickwit provides a complete local development environment using Docker Compose, which provisions all external dependencies required for development and testing.

### Docker Compose Services

The [docker-compose.yml:1-234]() file defines a comprehensive set of services for local development:

```mermaid
graph TB
    subgraph "Core Dependencies"
        postgres["postgres<br/>Container: postgres<br/>Image: postgres:12.17-alpine<br/>Port: 5432<br/>Profile: all, postgres"]
        localstack["localstack<br/>Container: localstack<br/>Image: localstack/localstack:3.5.0<br/>Ports: 4566, 4571, 8080<br/>Profile: all, localstack"]
    end
    
    subgraph "Message Brokers"
        kafka["kafka-broker<br/>Container: kafka-broker<br/>Image: confluentinc/confluent-local:7.4.11<br/>Port: 9092<br/>Profile: all, kafka"]
        pulsar["pulsar-broker<br/>Container: pulsar-broker<br/>Image: apachepulsar/pulsar:3.0.0<br/>Port: 6650, 8081<br/>Profile: all, pulsar"]
        gcppubsub["gcp-pubsub-emulator<br/>Container: gcp-pubsub-emulator<br/>Image: thekevjames/gcloud-pubsub-emulator:550.0.0<br/>Port: 8681<br/>Profile: all, gcp-pubsub"]
    end
    
    subgraph "Cloud Storage Emulators"
        azurite["azurite<br/>Container: azurite<br/>Image: mcr.microsoft.com/azure-storage/azurite:3.24.0<br/>Port: 10000<br/>Profile: all, azurite"]
        fakegcs["fake-gcs-server<br/>Container: fake-gcs-server<br/>Image: fsouza/fake-gcs-server:1.47.7<br/>Port: 4443<br/>Profile: all, fake-gcs-server"]
    end
    
    subgraph "Observability Stack"
        prometheus["prometheus<br/>Container: prometheus<br/>Image: prom/prometheus:v2.43.0<br/>Port: 9090<br/>Profile: prometheus, monitoring"]
        grafana["grafana<br/>Container: grafana<br/>Image: grafana/grafana-oss:10.4.1<br/>Port: 3000<br/>Profile: grafana, monitoring"]
        jaeger["jaeger<br/>Container: jaeger<br/>Image: jaegertracing/all-in-one:1.48.0<br/>Port: 16686<br/>Profile: jaeger, monitoring"]
        otel["otel-collector<br/>Container: otel-collector<br/>Image: otel/opentelemetry-collector:0.84.0<br/>Ports: 4317, 4318<br/>Profile: otel, monitoring"]
    end
    
    Developer["Developer<br/>localhost"] -.-> postgres
    Developer -.-> localstack
    Developer -.-> kafka
    Developer -.-> pulsar
```

**Service Profiles**: The Docker Compose setup uses profiles defined via `COMPOSE_PROFILES` environment variable [docker-compose.yml:35-37]():
- `all` - Starts all core services (postgres, localstack, kafka, pulsar, azurite, fake-gcs-server, gcp-pubsub)
- Individual profiles: `postgres`, `localstack`, `kafka`, `pulsar`, `azurite`, `fake-gcs-server`
- `monitoring` - Starts observability stack (grafana, prometheus, jaeger, otel-collector) [docker-compose.yml:161-161]()

**Network Configuration** ([docker-compose.yml:19-25]()):
- Network name: `quickwit-network`
- Subnet: `172.16.7.0/24`

**Sources**: [docker-compose.yml:1-234](), [docker-compose.yml:19-25](), [docker-compose.yml:227-233]()

### Starting Development Services

Use the `Makefile` targets to manage Docker services:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `make docker-compose-up` | Start all services | `COMPOSE_PROFILES=all docker compose up -d --wait` [Makefile:25-27]() |
| `make docker-compose-up DOCKER_SERVICES='kafka,postgres'` | Start specific services | `COMPOSE_PROFILES=kafka,postgres docker compose up -d --wait` [Makefile:25-27]() |
| `make docker-compose-down` | Stop all services | `docker compose down --remove-orphans` [Makefile:29-30]() |
| `make docker-compose-monitoring` | Start monitoring stack | `COMPOSE_PROFILES=monitoring docker compose up -d` [Makefile:35-36]() |

For details on tool installation and environment variables, see [Development Environment](#5.1).

**Sources**: [Makefile:22-37](), [docker-compose.yml:29-48]()

---

## Build System and Packaging

Quickwit uses a multi-stage build process to handle UI assets and cross-platform Rust compilation.

### Build Process Overview

```mermaid
graph LR
    subgraph "UI Build [quickwit/quickwit-ui]"
        YarnInstall["yarn install"]
        YarnBuild["yarn build"]
        UIAssets["Embedded UI Assets"]
    end
    
    subgraph "Rust Build [quickwit]"
        CargoFeatures["Feature Selection<br/>release-feature-set<br/>postgres,metrics"]
        CrossCompile["cross build<br/>Multi-Platform"]
        QuickwitBinary["quickwit binary"]
    end
    
    subgraph "Packaging"
        Archive["Archive Creation<br/>tar.gz"]
        DockerImage["Docker Image<br/>Multi-Arch"]
    end
    
    YarnInstall --> YarnBuild
    YarnBuild --> UIAssets
    UIAssets --> CargoFeatures
    CargoFeatures --> CrossCompile
    CrossCompile --> QuickwitBinary
    QuickwitBinary --> Archive
    QuickwitBinary --> DockerImage
```

**Sources**: [Makefile:77-107](), [quickwit/Makefile:43-68](), [.github/workflows/ui-ci.yml:92-106]()

### Makefile Targets

| Target | Description | Source |
|--------|-------------|--------|
| `make build` | Build UI and Rust binary | [Makefile:80-82]() |
| `make build-ui` | Build React UI using Yarn | [quickwit/Makefile:77-79]() |
| `make docker-build` | Build multi-arch Docker image | [Makefile:15-20]() |
| `make archive` | Package binary, license, and config into tar.gz | [Makefile:89-98]() |

### Cross-Compilation

Quickwit uses `cross` with custom Docker images for multi-platform builds. The custom images are managed via `make cross-images` [Makefile:72-77]().

**Supported Targets**:
- `x86_64-unknown-linux-gnu`
- `aarch64-unknown-linux-gnu`
- `x86_64-unknown-linux-musl`
- `aarch64-unknown-linux-musl`

For details, see [Building and Packaging](#5.2).

**Sources**: [Makefile:67-74](), [quickwit/Makefile:56-68]()

---

## Testing Infrastructure

Quickwit employs a "simulation-first" strategy, combining unit tests, integration tests, and deterministic simulation testing (DST).

### Test Execution Architecture

```mermaid
graph TB
    subgraph "CI Environment"
        Postgres["postgres:latest<br/>Port 5432"]
        Localstack["localstack/localstack<br/>S3, Kinesis, SQS"]
        Kafka["confluentinc/confluent-local<br/>KRaft Broker"]
    end
    
    subgraph "Test Runners"
        Nextest["cargo nextest run<br/>Parallel Execution"]
        LLVMCov["cargo llvm-cov<br/>Coverage Reports"]
        PythonTests["pipenv run python3<br/>REST API tests"]
    end
    
    Nextest --> Postgres
    Nextest --> Localstack
    PythonTests --> Nextest
```

**Key Testing Commands**:
- **Unit & Integration**: `cargo nextest run --features=postgres,metrics` [.github/workflows/ci.yml:113-116]()
- **Coverage**: `cargo llvm-cov nextest --all-features` [.github/workflows/coverage.yml:171]()
- **REST API**: `python3 ./run_tests.py --binary ../target/debug/quickwit` [.github/workflows/ci.yml:123-126]()
- **Failpoints**: `cargo nextest run --test failpoints --features fail/failpoints` [quickwit/Makefile:50-51]()

For details on the testing stack, see [Testing](#5.3).

**Sources**: [.github/workflows/ci.yml:31-126](), [.github/workflows/coverage.yml:165-174](), [quickwit/Makefile:40-51]()

---

## Deployment Options

Quickwit is designed to be cloud-native and supports multiple deployment strategies.

### Docker and Kubernetes
Multi-arch Docker images are published to `quickwit/quickwit` [.github/workflows/publish_docker_images.yml:21](). Manifest lists are created to support both `amd64` and `arm64` [.github/workflows/publish_docker_images.yml:155-159]().

### CI/CD Release Pipeline
Quickwit automates releases via GitHub Actions:
- **Nightly Builds**: Scheduled daily builds for Linux and macOS [.github/workflows/publish_nightly_packages.yml:1-46]().
- **Release Packages**: Triggered by version tags (e.g., `v0.9.0`), producing binaries for multiple architectures [.github/workflows/publish_release_packages.yml:1-50]().

For details on production deployment, see [Deployment Options](#5.4).

**Sources**: [.github/workflows/publish_docker_images.yml:1-163](), [.github/workflows/publish_release_packages.yml:1-50]()

---

## UI Development

The Quickwit UI is a React application built with Vite/Yarn.

### UI Development Workflow
1. **Setup**: `yarn --cwd quickwit-ui install` [.github/workflows/ui-ci.yml:31-33]()
2. **Dev Server**: Standard React development workflow with hot reloading.
3. **Tests**:
   - **Lint/Unit**: `yarn --cwd quickwit-ui lint` and `yarn --cwd quickwit-ui test` [.github/workflows/ui-ci.yml:34-42]()
   - **E2E**: Playwright-based end-to-end tests [.github/workflows/ui-ci.yml:44-106]()

The UI is embedded into the Rust binary during the build process using the `build-ui` target [quickwit/Makefile:77-79]().

For details, see [UI Development](#5.5).

**Sources**: [.github/workflows/ui-ci.yml:1-106](), [quickwit/Makefile:77-79]()

---

