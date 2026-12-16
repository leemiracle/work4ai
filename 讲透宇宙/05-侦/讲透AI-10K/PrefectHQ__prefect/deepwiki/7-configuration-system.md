<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/prefect · page 7 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v3/api-ref/rest-api/server/schema.json](docs/v3/api-ref/rest-api/server/schema.json)
- [docs/v3/api-ref/settings-ref.mdx](docs/v3/api-ref/settings-ref.mdx)
- [schemas/settings.schema.json](schemas/settings.schema.json)
- [src/prefect/cli/_app.py](src/prefect/cli/_app.py)
- [src/prefect/settings/__init__.py](src/prefect/settings/__init__.py)
- [src/prefect/settings/_types.py](src/prefect/settings/_types.py)
- [src/prefect/settings/base.py](src/prefect/settings/base.py)
- [src/prefect/settings/legacy.py](src/prefect/settings/legacy.py)
- [src/prefect/settings/models/experiments.py](src/prefect/settings/models/experiments.py)
- [src/prefect/settings/models/root.py](src/prefect/settings/models/root.py)
- [src/prefect/settings/models/server/services.py](src/prefect/settings/models/server/services.py)
- [src/prefect/settings/profiles.py](src/prefect/settings/profiles.py)
- [src/prefect/settings/profiles.toml](src/prefect/settings/profiles.toml)
- [src/prefect/settings/sources.py](src/prefect/settings/sources.py)
- [tests/test_settings.py](tests/test_settings.py)
- [ui-v2/src/api/prefect.ts](ui-v2/src/api/prefect.ts)
- [ui-v2/src/components/schemas/types/errors.ts](ui-v2/src/components/schemas/types/errors.ts)

</details>



## Purpose and Scope

This document provides an overview of Prefect's configuration system, which manages how Prefect is configured and how configuration data flows through the application. The system comprises four interconnected subsystems:

1.  **Settings and Profiles** - Global configuration through environment variables, TOML files, and named profiles (see [Settings and Profiles](#7.1)).
2.  **Context Management** - Thread-safe runtime context propagation for flows, tasks, and settings (see [Context Management](#7.2)).
3.  **Block System** - Schema-driven configuration for external service integrations (see [Block System](#7.3)).
4.  **Concurrency Management** - Global and task-level execution limits and lease coordination (see [Concurrency Management](#7.4)).

This page focuses on the high-level architecture and how these systems interact. For detailed information on execution contexts within flows and tasks, see [Execution Engine and State Management](#3.2).

## Configuration Architecture Overview

The configuration system provides multiple layers of configuration that are resolved at different points in the application lifecycle.

### Natural Language to Code Entity Mapping: Configuration

The following diagram maps high-level configuration concepts to their specific implementations in the Prefect codebase.

```mermaid
graph TB
    subgraph "Configuration_Sources"
        A["Environment Variables"]
        B["prefect.toml"]
        C["pyproject.toml"]
        D["Profiles (profiles.toml)"]
        E[".env file"]
    end
    
    subgraph "Settings_Layer"
        F["Settings Model<br/>(prefect.settings.Settings)"]
        G["SettingsContext<br/>(prefect.context.SettingsContext)"]
        H["Profile<br/>(prefect.settings.Profile)"]
    end
    
    subgraph "Runtime_Context_Layer"
        I["prefect.context.FlowRunContext"]
        J["prefect.context.TaskRunContext"]
        K["prefect.context.TagsContext"]
        L["prefect.context.AssetContext"]
    end
    
    subgraph "Block_System"
        M["prefect.blocks.core.Block"]
        N["prefect.client.schemas.BlockDocument"]
        O["prefect.client.schemas.BlockSchema"]
        P["prefect.types.SecretDict"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> H
    E --> F
    
    H --> F
    F --> G
    
    G --> I
    G --> J
    
    I --> K
    I --> L
    J --> K
    J --> L
    
    M --> O
    O --> N
    P --> M
    
    F -.influences.-> M
```

**Configuration Resolution Priority:**

| Priority | Source | When Applied | Scope |
| :--- | :--- | :--- | :--- |
| 1 (Highest) | Environment Variables | Process startup | Global |
| 2 | `.env` file | Process startup | Global |
| 3 | `prefect.toml` | Working directory | Project-specific |
| 4 | `pyproject.toml` | Working directory | Project-specific |
| 5 | Active Profile | Profile activation | Context-specific |
| 6 (Lowest) | Defaults | Always | Fallback |

Sources: [src/prefect/settings/sources.py:11-45](), [tests/test_settings.py:55-65](), [docs/v3/api-ref/settings-ref.mdx:6-41]()

## Settings System Architecture

The settings system uses Pydantic models to define, validate, and access configuration values. Settings are organized hierarchically and accessed through typed properties. The root `Settings` model contains sub-models for specific functional areas.

**Key Setting Categories:**

| Category | Model Class | Purpose | Example Settings |
| :--- | :--- | :--- | :--- |
| API | `APISettings` | Server connection | `PREFECT_API_URL`, `PREFECT_API_KEY` |
| Server | `ServerSettings` | Server configuration | `PREFECT_SERVER_API_HOST`, DB URLs |
| Client | `ClientSettings` | Client behavior | `PREFECT_CLIENT_MAX_RETRIES` |
| Logging | `LoggingSettings` | Log configuration | `PREFECT_LOGGING_LEVEL` |
| Results | `ResultsSettings` | Result storage | `PREFECT_RESULTS_PERSIST_BY_DEFAULT` |

Sources: [src/prefect/settings/models/root.py:15-110](), [tests/test_settings.py:73-83](), [schemas/settings.schema.json:3-104]()

## Context Management Architecture

Context management uses Python's `contextvars` module to provide thread-safe, async-compatible context isolation. All contexts inherit from a base `ContextModel`.

```mermaid
graph TB
    subgraph "Context_Hierarchy"
        A["prefect.context.ContextModel"]
        B["prefect.context.RunContext"]
        C["prefect.context.SettingsContext"]
        D["prefect.context.TagsContext"]
        
        H["prefect.context.FlowRunContext"]
        I["prefect.context.TaskRunContext"]
    end
    
    subgraph "Context_Operations"
        J["__enter__()/__exit__()"]
        K["get_run_context()"]
        L["serialize_context()"]
        M["hydrated_context()"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> H
    B --> I
    
    A --> J
    K --> B
    L --> M
```

Sources: [tests/test_settings.py:18-19](), [src/prefect/serializers.py:109-150]()

## Block System Architecture

The Block system provides a type-safe way to configure external service integrations with automatic schema generation, validation, and secret handling. Blocks are registered with the server to enable UI-based configuration.

### Natural Language to Code Entity Mapping: Blocks

```mermaid
graph LR
    subgraph "Block_Definitions"
        A["prefect.blocks.core.Block"]
        B["prefect.blocks.system.Secret"]
        C["prefect.blocks.webhook.Webhook"]
    end
    
    subgraph "Internal_Logic"
        D["_collect_secret_fields()"]
        E["_to_block_schema()"]
        F["register_type_and_schema()"]
    end
    
    subgraph "Persistence"
        G["prefect.client.schemas.BlockDocument"]
        H["Block.load()"]
        I["Block.save()"]
    end
    
    A --> E
    A --> D
    E --> G
    A --> F
    H --> A
    I --> G
```

**Block Secret Handling:**
Blocks identify secret fields using types like `SecretStr`, `SecretBytes`, and `SecretDict`. These are identified during schema generation via `_collect_secret_fields` [src/prefect/blocks/core.py:164-216]() and handled during serialization to ensure sensitive data is not exposed [src/prefect/blocks/core.py:71-72]().

Sources: [src/prefect/blocks/core.py:263-312](), [src/prefect/cli/block.py:137-151](), [tests/blocks/test_core.py:18-28]()

## Concurrency Management

Prefect manages execution limits through a unified system that handles both task-level concurrency and global server-side limits.

*   **ConcurrencyLimitV2**: The core model for managing global concurrency slots.
*   **Lease Storage**: Backends manage the state of active execution slots, supporting sync and async operations.
*   **Repossessor**: A background service that cleans up expired or abandoned concurrency leases.

For details, see [Concurrency Management](#7.4).

## Configuration CLI and Management

Prefect provides a comprehensive CLI for managing settings, profiles, and blocks.

| Command Group | Module | Purpose |
| :--- | :--- | :--- |
| `prefect config` | `prefect.cli.config` | View, set, and validate settings. |
| `prefect profile` | `prefect.cli.profile` | Manage named configuration profiles. |
| `prefect block` | `prefect.cli.block` | Register and manage Block types and documents [src/prefect/cli/block.py:31-46](). |

Sources: [src/prefect/cli/block.py:161-243](), [tests/cli/test_block.py:105-152]()

## Testing and Temporary Configuration

The configuration system provides utilities for testing and temporary overrides, primarily used in the Prefect test suite.

*   **`temporary_settings`**: A context manager to temporarily override settings for the duration of a block [tests/test_settings.py:59-60]().
*   **`CycloptsCliRunner`**: An in-process test runner for isolating CLI global state between test invocations [src/prefect/testing/cli.py:66-85]().
*   **`_TTYStringIO`**: Emulates a TTY for testing interactive CLI prompts [src/prefect/testing/cli.py:30-42]().

Sources: [src/prefect/testing/cli.py:87-101](), [tests/test_settings.py:1-60]()

---

