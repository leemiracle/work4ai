<!-- source: DeepWiki mcp.deepwiki.com · repo meilisearch/meilisearch · page 6 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.toml](config.toml)
- [crates/index-scheduler/src/features.rs](crates/index-scheduler/src/features.rs)
- [crates/meilisearch-types/src/features.rs](crates/meilisearch-types/src/features.rs)
- [crates/meilisearch/src/analytics/segment_analytics.rs](crates/meilisearch/src/analytics/segment_analytics.rs)
- [crates/meilisearch/src/option.rs](crates/meilisearch/src/option.rs)
- [crates/meilisearch/src/routes/features.rs](crates/meilisearch/src/routes/features.rs)

</details>



This document provides an overview of Meilisearch's configuration system, covering both server-level and index-level settings. It explains how configuration options are loaded, processed, and applied throughout the system.

For detailed server configuration options and environment variables, see [Server Configuration](#6.1). For index-specific settings including embedders and search parameters, see [Index Settings](#6.2).

## Configuration Overview

Meilisearch uses a two-tier configuration system:

| Configuration Level | Scope | Examples |
|-------------------|--------|----------|
| **Server Configuration** | Instance-wide settings that affect the entire Meilisearch server | Database path, HTTP address, master key, SSL settings |
| **Index Configuration** | Index-specific settings that control search behavior and document processing | Embedders, filterable attributes, ranking rules, search settings |

Server configuration is applied at startup and affects global behavior, while index configuration can be modified per-index during runtime through the API.

## Configuration Sources

Meilisearch loads configuration from multiple sources in order of precedence:

```mermaid
graph TD
    CLI["Command Line Arguments<br/>(Highest Priority)"]
    ENV["Environment Variables<br/>(MEILI_*)"]
    CONFIG["config.toml File<br/>(Default: ./config.toml)"]
    DEFAULTS["Built-in Defaults<br/>(Lowest Priority)"]
    
    CLI --> ConfigLoader["Configuration Loader"]
    ENV --> ConfigLoader
    CONFIG --> ConfigLoader
    DEFAULTS --> ConfigLoader
    
    ConfigLoader --> ServerConfig["Opt Struct"]
    ConfigLoader --> IndexConfig["Settings Struct"]
    
    ServerConfig --> ActixWebServer["actix_web Server"]
    ServerConfig --> IndexScheduler["IndexScheduler"]
    ServerConfig --> AuthController["AuthController"]
    
    IndexConfig --> SearchEngine["milli::Index"]
    IndexConfig --> VectorEngine["arroy / IndexerConfig"]
```

Sources: [crates/meilisearch/src/option.rs:28-114](), [crates/meilisearch/src/option.rs:150-180]()

## Configuration Categories

### Server Configuration Categories

The server configuration is organized into logical groups within the `Opt` struct:

| Category | Purpose | Key Settings |
|----------|---------|-------------|
| **Core Server** | Basic server operation | `db_path`, `env`, `http_addr`, `master_key` |
| **HTTP Settings** | Request handling and limits | `http_payload_size_limit` |
| **Indexing** | Resource limits for indexing operations | `max_indexing_memory`, `max_indexing_threads` |
| **Logging** | Debug and monitoring output | `log_level`, `experimental_logs_mode` |
| **Data Management** | Backup and restore operations | `dump_dir`, `snapshot_dir`, `schedule_snapshot` |
| **Security** | SSL/TLS and authentication | `ssl_cert_path`, `ssl_require_auth` |
| **Experimental** | Beta features and optimizations | `experimental_enable_metrics`, `experimental_contains_filter` |

Sources: [crates/meilisearch/src/option.rs:28-93](), [config.toml:4-135]()

### Configuration Mapping to Code Entities

The following diagram bridges natural language configuration concepts to the specific code structures used for enforcement.

```mermaid
graph LR
    subgraph "Natural Language Space"
        SrvOpt["Server Options"]
        FeatFlag["Experimental Features"]
        RuntimeFeat["Runtime Toggles"]
    end

    subgraph "Code Entity Space"
        OptStruct["crate::option::Opt"]
        InstFeat["InstanceTogglableFeatures"]
        RunFeat["RuntimeTogglableFeatures"]
        FeatData["index_scheduler::features::FeatureData"]
    end

    SrvOpt -.-> OptStruct
    FeatFlag -.-> InstFeat
    RuntimeFeat -.-> RunFeat
    InstFeat --> FeatData
    RunFeat --> FeatData
```

Sources: [crates/meilisearch/src/option.rs:120-148](), [crates/meilisearch-types/src/features.rs:11-39](), [crates/index-scheduler/src/features.rs:25-30]()

### Configuration Processing Flow

```mermaid
sequenceDiagram
    participant Startup as "Meilisearch Startup"
    participant ConfigLoader as "Opt::parse (clap)"
    participant EnvParser as "std::env"
    participant FileParser as "toml-rs"
    participant Validator as "Opt::validate"
    participant Components as "IndexScheduler / AuthController"

    Startup->>ConfigLoader: "Load Configuration"
    
    ConfigLoader->>EnvParser: "Parse MEILI_* variables"
    EnvParser-->>ConfigLoader: "Environment config"
    
    ConfigLoader->>FileParser: "Parse config.toml"
    FileParser-->>ConfigLoader: "File config"
    
    ConfigLoader->>ConfigLoader: "Merge with defaults & CLI args"
    ConfigLoader->>Validator: "Check paths & constraints"
    
    alt Configuration Valid
        Validator-->>ConfigLoader: "Valid Opt struct"
        ConfigLoader->>Components: "Initialize with Opt"
        Components-->>Startup: "Ready"
    else Configuration Invalid
        Validator-->>Startup: "Panic / Error Exit"
    end
```

Sources: [crates/meilisearch/src/option.rs:28-114](), [crates/meilisearch/src/analytics/segment_analytics.rs:120-181]()

## Experimental Features

Meilisearch distinguishes between configuration that must be set at startup and features that can be toggled at runtime via the API.

1.  **Instance Features**: Set via environment variables or CLI flags (e.g., `MEILI_EXPERIMENTAL_ENABLE_METRICS`). These are captured in `InstanceTogglableFeatures`.
2.  **Runtime Features**: Can be modified via the `PATCH /experimental-features` endpoint. These are stored in the `IndexScheduler` using the `FeatureData` structure and persisted in LMDB.

Sources: [crates/meilisearch-types/src/features.rs:11-39](), [crates/index-scheduler/src/features.rs:25-30](), [crates/meilisearch/src/routes/features.rs:80-129]()

## Default Configuration File

Meilisearch includes a comprehensive `config.toml` that documents all available server options. This file is parsed during initialization if present.

```toml
# Example from config.toml
db_path = "./data.ms"
env = "development"
http_addr = "localhost:7700"
http_payload_size_limit = "100 MB"
log_level = "INFO"
dump_dir = "dumps/"
snapshot_dir = "snapshots/"
```

Sources: [config.toml:1-135]()

## Runtime Configuration Changes

While server configuration (the `Opt` struct) requires a restart to take effect, index configuration and certain experimental features can be modified at runtime:

- **Server settings**: Applied at startup, immutable during the process lifecycle.
- **Experimental Features**: Toggled via `ExperimentalFeaturesApi`.
- **Index settings**: Updated via the `/settings` endpoint, handled by the `IndexScheduler` as asynchronous tasks.

Sources: [crates/meilisearch/src/routes/features.rs:15-27](), [crates/index-scheduler/src/features.rs:37-53]()

---

