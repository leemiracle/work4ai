<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 7 Configuration System · fetched 2026-11-22 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.template](.env.template)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [cognee/api/v1/recall/query_router.py](cognee/api/v1/recall/query_router.py)
- [cognee/api/v1/recall/recall.py](cognee/api/v1/recall/recall.py)
- [cognee/base_config.py](cognee/base_config.py)
- [cognee/modules/observability/__init__.py](cognee/modules/observability/__init__.py)
- [cognee/modules/observability/exceptions/__init__.py](cognee/modules/observability/exceptions/__init__.py)
- [cognee/modules/observability/exceptions/exceptions.py](cognee/modules/observability/exceptions/exceptions.py)
- [cognee/modules/observability/get_observe.py](cognee/modules/observability/get_observe.py)
- [cognee/modules/observability/logs.py](cognee/modules/observability/logs.py)
- [cognee/modules/observability/metrics.py](cognee/modules/observability/metrics.py)
- [cognee/modules/observability/observers.py](cognee/modules/observability/observers.py)
- [cognee/modules/observability/trace_context.py](cognee/modules/observability/trace_context.py)
- [cognee/modules/observability/tracing.py](cognee/modules/observability/tracing.py)
- [cognee/tests/test_remember_session_dataset_creation.py](cognee/tests/test_remember_session_dataset_creation.py)
- [cognee/tests/unit/api/recall/test_recall_search_type_default.py](cognee/tests/unit/api/recall/test_recall_search_type_default.py)
- [cognee/tests/unit/api/v1/recall/test_query_router.py](cognee/tests/unit/api/v1/recall/test_query_router.py)
- [cognee/tests/unit/api/v1/session/test_session_memory_flows.py](cognee/tests/unit/api/v1/session/test_session_memory_flows.py)
- [cognee/tests/unit/modules/observability/test_get_observe.py](cognee/tests/unit/modules/observability/test_get_observe.py)
- [cognee/tests/unit/modules/observability/test_langfuse_otel.py](cognee/tests/unit/modules/observability/test_langfuse_otel.py)
- [cognee/tests/unit/modules/observability/test_memory_semconv.py](cognee/tests/unit/modules/observability/test_memory_semconv.py)
- [cognee/tests/unit/modules/observability/test_tracing_kill_switch_and_batching.py](cognee/tests/unit/modules/observability/test_tracing_kill_switch_and_batching.py)
- [docs/recall-vs-search.md](docs/recall-vs-search.md)

</details>



This document describes Cognee's configuration architecture, which manages environment-based settings for all components including LLM providers, database connections, storage backends, security policies, and system directories. The configuration system uses `pydantic-settings` to load, validate, and provide type-safe access to environment variables throughout the application [cognee/base_config.py:7-23]().

For detailed configuration of environment variables, see [Environment Variables Reference](#7.1). For security-related settings, see [Security Configuration](#7.2). For storage backend setup, see [Storage Configuration](#7.3). For runtime modification via API, see [Runtime Settings API](#7.4).

## Configuration Architecture

Cognee's configuration system is organized into specialized configuration classes that inherit from Pydantic's `BaseSettings` [cognee/base_config.py:7-23](). Each class manages a specific domain and automatically loads values from the environment or `.env` files.

### Configuration Data Flow and Code Mapping

The following diagram bridges natural language configuration concepts to the underlying code entities that implement configuration loading, coercion, and persistence.

Title: Configuration System Architecture Bridge
```mermaid
graph TB
    subgraph "Natural Language Space"
        EnvFile["DotEnv File"]
        EnvironmentVariables["EnvironmentVariables"]
        CoercedSettings["RuntimeSettingsAPI"]
    end

    subgraph "Code Entity Space"
        EnvFile -- "Resolved by" --> _persist_env_var["_persist_env_var"]
        EnvironmentVariables -- "Parsed by" --> BaseConfig["BaseConfig"]
        BaseConfig -- "Coerced via" --> _coerce_for_field["_coerce_for_field"]
        _coerce_for_field -- "Managed by" --> config_namespace["config"]
        CoercedSettings -- "Exposed via" --> get_settings_router["get_settings_router"]
    end
```

Sources: [cognee/base_config.py:7-23]()

## Configuration Classes and Coercion

The configuration namespace [cognee/base_config.py:23-61]() provides static methods to view, update, and persist configuration attributes. Type coercion helpers ensure that string inputs are properly converted to their declared Pydantic types.

### BaseConfig Attributes

The `BaseConfig` class manages system directories, OpenTelemetry tracing flags, and retrieval/personalization weights [cognee/base_config.py:23-61](). Key fields include:
- `data_root_directory`: Default storage path for user data [cognee/base_config.py:24]().
- `system_root_directory`: Storage path for system internals and databases [cognee/base_config.py:25]().
- `cache_root_directory`: Cache storage path [cognee/base_config.py:26]().
- `personalization_enabled`: Toggle for user preference personalization [cognee/base_config.py:53-57]().

Path validation logic in `validate_paths` ensures that all configured root directories are absolute paths and automatically configures S3 paths when `STORAGE_BACKEND=s3` [cognee/base_config.py:80-99]().

Sources: [cognee/base_config.py:23-99]()

## Context and Global State Management

Cognee leverages `ContextVar` to manage runtime configuration state safely across asynchronous tasks, enabling multi-user and multi-tenant configurations without global state collisions.

### Multi-Tenant Configuration Resolution

The following diagram bridges natural language multi-tenancy concepts to the underlying database and configuration context classes.

Title: Multi-Tenant Configuration Resolution Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
        TenantIsolation["MultiTenantIsolation"]
        DatabaseSelection["DatabaseSelection"]
    end

    subgraph "Code Entity Space"
        TenantIsolation -- "Implemented by" --> DatasetDatabase_Model["DatasetDatabase"]
        DatasetDatabase_Model -- "Managed in" --> DatabaseContextManager["DatabaseContextManager"]
        DatabaseSelection -- "Stored in" --> vector_db_config_ContextVar["vector_db_config"]
        DatabaseSelection -- "Stored in" --> graph_db_config_ContextVar["graph_db_config"]
    end
```

Sources: [cognee/base_config.py:7-23]()

For details on dataset isolation, see [Multi-Tenant Access Control](#5.5).

## Observability and Tracing Configuration

Tracing is controlled via configuration flags such as `cognee_tracing_enabled` in `BaseConfig` [cognee/base_config.py:127]() and utility methods in the observability module. 

Key tracing and monitoring capabilities include:
- `enable_tracing()` / `disable_tracing()`: Toggle OpenTelemetry tracing, metrics, and log bridging [cognee/modules/observability/trace_context.py:18-46]().
- `redact_secrets()`: Automatically masks API keys and sensitive credentials in telemetry payloads [cognee/modules/observability/tracing.py:90-97]().
- `_tracing_explicitly_disabled()`: Ensures that an explicit `COGNEE_TRACING_ENABLED=false` overrides automatic activation flags (such as those triggered by Langfuse keys) [cognee/base_config.py:16-20]().

Sources: [cognee/base_config.py:16-20](), [cognee/modules/observability/tracing.py:82-97](), [cognee/modules/observability/trace_context.py:18-46]()

## Runtime Settings API

Cognee exposes a runtime settings API via the `/v1/settings` router to inspect and update LLM and vector database configurations dynamically. 

For full details on endpoint operations, see [Runtime Settings API](#7.4).

Sources: [cognee/base_config.py:23-61]()

## Child Pages

- [Environment Variables Reference](#7.1) — Reference of all environment variables: LLM, embedding, database, security, storage, observability, tuning flags.
- [Security Configuration](#7.2) — REQUIRE_AUTHENTICATION, ENABLE_BACKEND_ACCESS_CONTROL, ACCEPT_LOCAL_FILE_PATH, ALLOW_HTTP_REQUESTS, ALLOW_CYPHER_QUERY, path safety.
- [Storage Configuration](#7.3) — Storage backends, data_root_directory, system_root_directory, S3 integration, file metadata and path resolution.
- [Runtime Settings API](#7.4) — The settings module and /v1/settings router for viewing/saving LLM and vector DB configuration at runtime, plus dataset-level configuration.

---

