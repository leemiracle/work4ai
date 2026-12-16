<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/quickwit · page 4 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/quickwit.yaml](config/quickwit.yaml)
- [docs/configuration/node-config.md](docs/configuration/node-config.md)
- [docs/operating/data-directory.md](docs/operating/data-directory.md)
- [docs/overview/architecture.md](docs/overview/architecture.md)
- [docs/overview/concepts/deletes.md](docs/overview/concepts/deletes.md)
- [docs/overview/concepts/indexing.md](docs/overview/concepts/indexing.md)
- [docs/overview/concepts/querying.md](docs/overview/concepts/querying.md)
- [quickwit/quickwit-config/resources/tests/node_config/quickwit.json](quickwit/quickwit-config/resources/tests/node_config/quickwit.json)
- [quickwit/quickwit-config/resources/tests/node_config/quickwit.toml](quickwit/quickwit-config/resources/tests/node_config/quickwit.toml)
- [quickwit/quickwit-config/resources/tests/node_config/quickwit.yaml](quickwit/quickwit-config/resources/tests/node_config/quickwit.yaml)
- [quickwit/quickwit-config/src/config_value.rs](quickwit/quickwit-config/src/config_value.rs)
- [quickwit/quickwit-config/src/qw_env_vars.rs](quickwit/quickwit-config/src/qw_env_vars.rs)
- [quickwit/quickwit-config/src/storage_config.rs](quickwit/quickwit-config/src/storage_config.rs)
- [quickwit/quickwit-config/src/templating.rs](quickwit/quickwit-config/src/templating.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/publish_tracker.rs](quickwit/quickwit-ingest/src/ingest_v2/publish_tracker.rs)

</details>



This document provides an overview of Quickwit's configuration system, including the configuration file formats, structure, validation, and how configuration affects different components in the system. Configuration in Quickwit is divided into node-level settings that control service behavior and infrastructure, and index-level settings that control document mapping and indexing behavior.

For specific configuration options, see:
- [Node Configuration](#4.1) — Document NodeConfig: service selection, network settings (REST/gRPC), IndexerConfig, SearcherConfig, IngestApiConfig, and resource limits
- [Index Configuration](#4.2) — Detail IndexConfig: doc_mapping (field types, tokenizers), indexing_settings (commit timeout, merge policy), search_settings, and retention policy
- [Source Configuration](#4.3) — Document SourceConfig: source types (Kafka, Kinesis, Pulsar, Ingest API), parameters, checkpoints, transforms (VRL), and input formats
- [Storage Configuration](#4.4) — Explain storage backend configuration: S3, GCS, Azure, local file system, and storage URIs

## Configuration Architecture

Quickwit employs a hierarchical configuration system where node-level configuration controls cluster membership, service enablement, and resource allocation, while index-level configuration is specific to each index and controls document schema and indexing behavior.

Title: Configuration Flow and Code Entities
```mermaid
graph TB
    subgraph "Configuration Files"
        NodeConfigFile["quickwit.yaml"]
        IndexConfigFile["index_config.yaml"]
    end
    
    subgraph "Configuration Loading Logic"
        TemplateRenderer["render_config()<br/>templating.rs"]
        ConfigValue["ConfigValue<br/>config_value.rs"]
        NodeConfigParser["load_node_config_with_env()"]
    end
    
    subgraph "Configuration Structures"
        NodeConfig["NodeConfig<br/>node_config/mod.rs"]
        IndexerConfig["IndexerConfig"]
        SearcherConfig["SearcherConfig"]
        IngestApiConfig["IngestApiConfig"]
        
        DocMapper["DocMapper<br/>quickwit-doc-mapper/src/lib.rs"]
        StorageConfigs["StorageConfigs<br/>storage_config.rs"]
    end
    
    NodeConfigFile --> TemplateRenderer
    TemplateRenderer --> NodeConfigParser
    NodeConfigParser --> NodeConfig
    
    NodeConfig --> IndexerConfig
    NodeConfig --> SearcherConfig
    NodeConfig --> IngestApiConfig
    NodeConfig --> StorageConfigs
    
    IndexConfigFile --> DocMapper
```

Sources: [quickwit/quickwit-config/src/node_config/mod.rs:565-587](), [quickwit/quickwit-config/src/templating.rs:32-88](), [quickwit/quickwit-config/src/storage_config.rs:68-69]()

## Configuration File Formats

Quickwit configuration primarily uses YAML format, but the system is tested against JSON and TOML for compatibility.

| Configuration Type | Scope | Format |
|-------------------|-------|--------|
| Node Configuration | Cluster-wide node settings | YAML (standard), JSON, TOML |
| Index Configuration | Index-specific schema and settings | YAML/JSON |
| Storage Configuration | Storage backend settings | YAML subsection |

### File Format Versioning

Configuration files include a `version` field to support schema evolution. The current version is `0.8`, with backward compatibility for `0.7` and `0.5`.

```yaml
version: 0.8
```

Sources: [docs/configuration/node-config.md:22-22](), [quickwit/quickwit-config/resources/tests/node_config/quickwit.yaml:1-1](), [quickwit/quickwit-config/resources/tests/node_config/quickwit.json:3-3](), [quickwit/quickwit-config/resources/tests/node_config/quickwit.toml:1-1]()

## Environment Variable Templating

Quickwit supports environment variable substitution in configuration files using the `${VAR_NAME}` or `${VAR_NAME:-default_value}` syntax. This is processed before the YAML is parsed into Rust structures.

Title: Templating Engine Logic
```mermaid
graph LR
    ConfigFile["YAML with ${ENV_VAR}"]
    Regex["TEMPLATE_ENV_VAR_CAPTURE<br/>templating.rs"]
    EnvLookup["std::env::var()"]
    DefaultValue["Default Capture"]
    Rendered["Rendered String"]
    
    ConfigFile --> Regex
    Regex --> EnvLookup
    EnvLookup -->|"Not Found"| DefaultValue
    DefaultValue --> Rendered
    EnvLookup -->|"Found"| Rendered
```

The templating system is implemented in `quickwit/quickwit-config/src/templating.rs`. It uses a regular expression to find patterns and replaces them with environment values or provided defaults.

Example from `config/quickwit.yaml`:
```yaml
indexer:
  enable_otlp_endpoint: ${QW_ENABLE_OTLP_ENDPOINT:-true}
```

Sources: [quickwit/quickwit-config/src/templating.rs:27-30](), [quickwit/quickwit-config/src/templating.rs:58-73](), [config/quickwit.yaml:121-121]()

## Configuration Loading and Overrides

Quickwit uses a `ConfigValue<T, E>` wrapper to handle the precedence between configuration files and environment variables.

### Precedence Rules
1. **Environment Variables**: Variables like `QW_LISTEN_ADDRESS` take top priority and override any file setting.
2. **Configuration File**: Values explicitly set in the YAML/JSON/TOML file.
3. **System Defaults**: Hardcoded defaults used if neither of the above is provided.

The resolution logic is found in `ConfigValue::resolve_optional`:
[quickwit/quickwit-config/src/config_value.rs:65-94]()

Sources: [quickwit/quickwit-config/src/config_value.rs:25-31](), [docs/configuration/node-config.md:20-34]()

## Node Configuration Structure

The `NodeConfig` struct is the root for all node-level settings, including network, storage, and service-specific configurations.

### Key Configuration Sections

- **Common Settings**: `cluster_id`, `node_id`, `enabled_services`, and `data_dir`.
- **Network**: `listen_address`, `advertise_address`, and port settings for REST, gRPC, and Gossip.
- **Storage**: Backend-specific settings for `s3`, `azure`, `google`, and `file`.
- **Service Configs**:
    - **IndexerConfig**: Controls `split_store_max_num_bytes` and `max_concurrent_split_uploads`.
    - **SearcherConfig**: Controls `fast_field_cache_capacity` and `split_footer_cache_capacity`.
    - **IngestApiConfig**: Controls `max_queue_disk_usage` and `replication_factor`.

Title: NodeConfig and Service Association
```mermaid
graph TD
    NC["NodeConfig"]
    NC --> ST["StorageConfigs<br/>storage_config.rs"]
    NC --> IC["IndexerConfig<br/>indexer section"]
    NC --> SC["SearcherConfig<br/>searcher section"]
    NC --> IA["IngestApiConfig<br/>ingest_api section"]
    
    ST --> S3["S3StorageConfig"]
    ST --> AZ["AzureStorageConfig"]
    
    IC --> SSM["split_store_max_num_bytes"]
    SC --> FFC["fast_field_cache_capacity"]
```

Sources: [quickwit/quickwit-config/src/node_config/mod.rs:565-587](), [quickwit/quickwit-config/src/storage_config.rs:161-169](), [docs/configuration/node-config.md:6-15](), [config/quickwit.yaml:120-153]()

## Storage and Metastore Configuration

Quickwit separates the location of data (URI) from the credentials/settings of the backend.

- **Metastore**: Can be `file-backed` (local or S3) or `PostgreSQL`. PostgreSQL settings include connection pool tuning like `max_connections` and `acquire_connection_timeout`.
- **Storage**: Supports multiple backends simultaneously. The `StorageConfigs` struct validates that each backend is defined only once.

Sources: [quickwit/quickwit-config/src/storage_config.rs:90-105](), [docs/configuration/node-config.md:118-135](), [config/quickwit.yaml:109-115]()

## Validation and Data Directory

Quickwit performs validation on the configuration during startup. One critical setting is the `data_dir`, which defaults to `./qwdata`. This directory is used for:
- **WAL**: Write Ahead Logs for the Ingest API.
- **Indexing**: Intermediate data structures during split creation.
- **Cache**: Local split cache to reduce object storage IOPS.

For details on managing the data directory, see [Data Directory](#operating/data-directory.md).

Sources: [docs/operating/data-directory.md:6-10](), [docs/operating/data-directory.md:15-32](), [docs/configuration/node-config.md:31-31]()

---

