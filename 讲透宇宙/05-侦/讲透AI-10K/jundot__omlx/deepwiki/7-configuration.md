<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 7 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/config.py](omlx/config.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/settings.py](omlx/settings.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



## Purpose and Scope

This page covers the configuration mechanisms used across oMLX, including command-line arguments, environment variables, persistent JSON files (`settings.json`), and the priority hierarchy that governs setting resolution. 

As a parent page, this section provides a high-level architectural overview of configuration stores and resolution paths. For granular technical details, refer to the child pages:
- Server-wide configuration: [Global Settings](#7.1)
- Model-specific parameters and overrides: [Per-Model Settings](#7.2)
- Live updates versus restart requirements: [Runtime Settings Application](#7.3)

---

## Configuration Stores and Architecture

oMLX separates system-wide environment configuration from model-specific behaviors using two distinct persistent stores located within a unified base directory (defaulting to `~/.omlx`, managed by `resolve_default_base_path()` in `omlx/settings.py`) [omlx/settings.py:52-71]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["User Base Directory (~/.omlx)"] --> B["Global Server Settings"]
    A --> C["Model-Specific Overrides"]
  end

  subgraph "Code Entity Space"
    B --> D["GlobalSettings\n[omlx/settings.py]"]
    C --> E["ModelSettingsManager\n[omlx/model_settings.py]"]
    D --> F["ServerSettings\n[omlx/settings.py]"]
    E --> G["ModelSettings\n[omlx/model_settings.py]"]
  end
```

Sources: [omlx/settings.py:44-71](), [omlx/settings.py:189-206](), [omlx/model_settings.py:1-20]()

---

## Priority Hierarchy

When `init_settings()` runs, configuration parameters are resolved through a strict hierarchical precedence stack [omlx/settings.py:15](). Each layer overrides values defined in preceding layers, culminating in runtime options supplied via command-line flags.

```mermaid
flowchart TD
  subgraph "Resolution Hierarchy"
    P1["Hardcoded Defaults\n[Dataclass Fields]"] --> P2["Persistent Storage\n[settings.json]"]
    P2 --> P3["Environment Variables\n[OMLX_*]"]
    P3 --> P4["Command-Line Arguments\n[CLI Parser]"]
  end

  subgraph "Code Mapping"
    P1 --> C1["GlobalSettings Defaults\n[omlx/settings.py]"]
    P2 --> C2["GlobalSettings.load()\n[omlx/settings.py]"]
    P3 --> C3["OS Environment Mapping\n[omlx/config.py]"]
    P4 --> C4["CLI Flag Handlers\n[omlx/config.py]"]
  end
```

Sources: [omlx/settings.py:15](), [omlx/config.py:7-43](), [omlx/settings.py:52-71]()

---

## Global Settings Overview

Global settings govern server-wide operational parameters such as network bindings, log levels, memory allocation limits, and caching policies. These configurations are encapsulated by the `GlobalSettings` class and persisted in `settings.json`.

For deep technical documentation regarding host/port bindings, memory utilization caps, scheduler configurations, and authentication, see [Global Settings](#7.1).

Sources: [omlx/settings.py:189-206]()

---

## Per-Model Settings Overview

Model-specific configuration handles individual inference behaviors, including model aliases, sampling overrides, context TTLs, model pinning, profiles, and chat template keyword arguments. These settings are tracked and modified via `ModelSettingsManager`.

For full details on configuring individual model instances and profiles, see [Per-Model Settings](#7.2).

Sources: [omlx/model_settings.py:1-18]()

---

## Runtime Settings Application

Certain oMLX configuration options can be adjusted dynamically at runtime via the admin routes or API calls, while others require a full server restart to take effect. The engine pool and associated workers monitor configuration shifts to apply changes where hot-reloading is supported.

For a breakdown of hot-reloadable properties versus restart-required fields, see [Runtime Settings Application](#7.3).

Sources: [omlx/admin/routes.py:1-10](), [omlx/engine_pool.py:1-12]()

---

