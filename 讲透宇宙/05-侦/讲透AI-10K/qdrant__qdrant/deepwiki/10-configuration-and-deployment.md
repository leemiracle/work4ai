<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · page 10 Configuration and Deployment · fetched 2026-11-19 -->

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [docs/redoc/master/openapi.json](docs/redoc/master/openapi.json)
- [lib/api/src/grpc/proto/collections.proto](lib/api/src/grpc/proto/collections.proto)
- [lib/api/src/grpc/qdrant.rs](lib/api/src/grpc/qdrant.rs)
- [lib/collection/src/common/snapshots_manager.rs](lib/collection/src/common/snapshots_manager.rs)
- [lib/common/common/src/flags.rs](lib/common/common/src/flags.rs)
- [lib/segment/src/data_types/collection_defaults.rs](lib/segment/src/data_types/collection_defaults.rs)
- [lib/storage/src/content_manager/collection_meta_ops.rs](lib/storage/src/content_manager/collection_meta_ops.rs)
- [lib/storage/src/content_manager/consensus_state_machine/mod.rs](lib/storage/src/content_manager/consensus_state_machine/mod.rs)
- [lib/storage/src/content_manager/toc/collection_meta_ops.rs](lib/storage/src/content_manager/toc/collection_meta_ops.rs)
- [lib/storage/src/content_manager/toc/mod.rs](lib/storage/src/content_manager/toc/mod.rs)
- [lib/storage/src/dispatcher.rs](lib/storage/src/dispatcher.rs)

</details>



This page guides configuring, building, and deploying Qdrant across various environments. It covers the configuration architecture, container deployment strategies, CI/CD and build workflows, and observability setups. 

As a parent page, this document provides a high-level architectural overview. For deep technical details, refer to the child pages:
- For configuration loading precedence, files, environment variables, inference, GPU, audit, quotas, and feature flags, see [Configuration System](#10.1).
- For Docker images (CPU, GPU, unprivileged), multi-stage build processes, and container configurations, see [Docker Deployment](#10.2).
- For build pipelines, feature flags, cross-compilation, GitHub Actions workflows, testing pipelines, and release artifacts, see [Building and CI/CD](#10.3).
- For telemetry collection, metrics endpoints, logging/tracing, hardware counters, and debugging tools, see [Monitoring and Observability](#10.4).

## Configuration Architecture

Qdrant utilizes a hierarchical configuration system that merges compile-time defaults, YAML configuration files, custom paths via CLI flags, and environment variables. The startup sequence instantiates `Settings` inside `Settings::new()` [src/settings.rs:236](), validating options before initializing core services.

### Configuration Hierarchy and Sources

Configuration sources are evaluated in a specific precedence order where later sources override earlier ones. Compile-time defaults are defined via `DEFAULT_CONFIG` [src/settings.rs:22](), followed by `config/config.yaml` [config/config.yaml:1](), environment-specific files, local overrides, custom paths provided by `--config-path` [src/main.rs:113](), and environment variables prefixed with `QDRANT__` [src/settings.rs:286]().

Diagram: Configuration Loading Hierarchy
```mermaid
graph TD
    subgraph "Natural Language Space"
        NC1["Compile-time Defaults"]
        NC2["Main Configuration File"]
        NC3["Environment-specific Config"]
        NC4["Local Overrides"]
        NC5["Custom CLI Config Path"]
        NC6["Environment Variables"]
    end

    subgraph "Code Entity Space"
        CE1["DEFAULT_CONFIG<br/>src/settings.rs:22"]
        CE2["File::with_name('config/config')<br/>src/settings.rs:266"]
        CE3["File::with_name('config/{RUN_MODE}')<br/>src/settings.rs:249"]
        CE4["File::with_name('config/local')<br/>src/settings.rs:271"]
        CE5["--config-path argument<br/>src/main.rs:113"]
        CE6["Environment::with_prefix('QDRANT')<br/>src/settings.rs:286"]
    end

    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
    NC4 --> CE4
    NC5 --> CE5
    NC6 --> CE6

    CE1 --> SETTINGS_NEW["Settings::new()<br/>src/settings.rs:236"]
    CE2 --> SETTINGS_NEW
    CE3 --> SETTINGS_NEW
    CE4 --> SETTINGS_NEW
    CE5 --> SETTINGS_NEW
    CE6 --> SETTINGS_NEW
```
Sources: `src/settings.rs:22-291`, `src/main.rs:113-118`, `config/config.yaml:1-172`

For detailed information on all configuration fields, feature flags in `FeatureFlags` [lib/common/common/src/flags.rs:11](), and environment overrides, see [Configuration System](#10.1).

Sources: `src/settings.rs:214-291`, `lib/common/common/src/flags.rs:1-125`

## Container and Docker Deployment

Qdrant provides official container images supporting CPU-only, NVIDIA GPU (`nvidia/opengl`), and AMD GPU (`rocm/dev-ubuntu-22.04`) architectures. These images are constructed using multi-stage Dockerfiles leveraging `cargo-chef` for efficient dependency caching and `xx` for multi-platform cross-compilation [Dockerfile:1-187]().

Diagram: Deployment and Initialization Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Application Entry Point"]
        NL2["Settings & Feature Flags Initialization"]
        NL3["Runtime Allocation"]
        NL4["Core Storage Engine"]
        NL5["API Dispatcher"]
    end

    subgraph "Code Entity Space"
        CE1["main()<br/>src/main.rs:141"]
        CE2["Settings::new() & init_feature_flags()<br/>lib/common/common/src/flags.rs:1"]
        CE3["runtimes::create_high_cpu_search_runtime()<br/>lib/storage/src/content_manager/toc/mod.rs:139"]
        CE4["TableOfContent::new()<br/>lib/storage/src/content_manager/toc/mod.rs:118"]
        CE5["Dispatcher::new()<br/>lib/storage/src/dispatcher.rs:33"]
    end

    NL1 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    CE4 --> CE5
```
Sources: `src/main.rs:141-655`, `lib/storage/src/content_manager/toc/mod.rs:118-144`, `lib/storage/src/dispatcher.rs:25-39`, `lib/common/common/src/flags.rs:1-125`

Containerized deployments configure resource limits, volume mounts for `storage_path` [config/config.yaml:20]() and `snapshots_path` [config/config.yaml:23](), and health check endpoints. For full details on build arguments, rootless/unprivileged containers, and orchestration best practices, see [Docker Deployment](#10.2).

Sources: `Dockerfile:1-187`, `config/config.yaml:18-88`

## Building, CI/CD, and Release Artifacts

The compilation and release pipeline relies on Cargo workspaces, custom feature flags, and GitHub Actions workflows. Optimization tools such as the `mold` linker and `cargo-chef` ensure rapid build iterations and clean caching boundaries across CI agents.

Feature flags (such as those managed in `FeatureFlags` [lib/common/common/src/flags.rs:11]()) gate experimental storage layouts, async IO backends like `io_uring`, and serverless-compatible persistence modes. For specifics on cross-compilation, testing pipelines, and artifact generation, see [Building and CI/CD](#10.3).

Sources: `lib/common/common/src/flags.rs:1-125`, `Dockerfile:19-130`

## Monitoring and Observability

Qdrant exposes comprehensive metrics endpoints, structured logging/tracing, telemetry collectors (`TocTelemetryCollector` [lib/storage/src/content_manager/toc/telemetry/mod.rs]()), and hardware counters (`HwSharedDrain` [lib/storage/src/content_manager/toc/mod.rs:107]()) to track resource utilization, active collections, and slow query executions.

These telemetry subsystems hook into the main service loops to provide visibility into cluster health, Raft consensus status, and storage performance. For comprehensive documentation on metrics schemas, tracing configurations, and debugging utilities, see [Monitoring and Observability](#10.4).

Sources: `lib/storage/src/content_manager/toc/mod.rs:106-114`, `config/config.yaml:1-16`

---

