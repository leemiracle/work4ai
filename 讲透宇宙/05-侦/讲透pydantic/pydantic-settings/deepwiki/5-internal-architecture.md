<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-settings · page 5 Internal Architecture · fetched 2026-11-25 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_settings/main.py](pydantic_settings/main.py)
- [pydantic_settings/sources/base.py](pydantic_settings/sources/base.py)

</details>



This page documents the internal architecture and design of the `pydantic-settings` library. It provides a detailed view of how the various components interact, the data flow through the system, and the extension mechanisms that enable the library's flexibility.

## Core Architecture Overview

The `pydantic-settings` library is built on a modular architecture with clear separation of concerns. The main building blocks include:

1.  **BaseSettings**: The central class that end users extend to create settings models [pydantic_settings/main.py:132-211]().
2.  **Settings Sources**: Pluggable components that retrieve settings from different locations [pydantic_settings/sources/base.py:106-192]().
3.  **Settings Configuration**: Controls settings behavior via the `SettingsConfigDict` [pydantic_settings/main.py:49-121]().
4.  **CLI Support**: Optional functionality for command-line interface integration [pydantic_settings/main.py:517-687]().

The architecture follows a source-based design pattern where different sources of configuration are queried in a specific order, with later sources able to override earlier ones.

### High-Level Component Relationship
```mermaid
graph TB
    subgraph "Core Architecture"
        BS["BaseSettings"] -- "extends" --> PM["pydantic.main.BaseModel"]
        BS -- "uses" --> SC["SettingsConfigDict"]
        BS -- "loads from" --> SS["Settings Sources"]
        BS -- "customized by" --> CSF["settings_customise_sources()"]
        
        SS -- "implements" --> PBSS["PydanticBaseSettingsSource"]
        PBSS -- "extends" --> IS["InitSettingsSource"]
        PBSS -- "extends" --> ES["EnvSettingsSource"]
        PBSS -- "extends" --> DES["DotEnvSettingsSource"]
        PBSS -- "extends" --> CSS["CliSettingsSource"]
        PBSS -- "extends" --> SSS["SecretsSettingsSource"]
        PBSS -- "extends" --> DS["DefaultSettingsSource"]
        
        CA["CliApp"] -- "works with" --> BS
    end
```
Sources: [pydantic_settings/main.py:132-192](), [pydantic_settings/sources/base.py:106-192]()

## Settings Source Hierarchy

At the core of `pydantic-settings` is an extensible hierarchy of settings sources. All sources inherit from `PydanticBaseSettingsSource`, which defines the common interface for retrieving settings values. For details, see [Settings Source Hierarchy](#5.1).

### Class Hierarchy
```mermaid
classDiagram
    class PydanticBaseSettingsSource {
        <<abstract>>
        +settings_cls: type[BaseSettings]
        +config: SettingsConfigDict
        +_current_state: dict[str, Any]
        +_settings_sources_data: dict[str, dict[str, Any]]
        +get_field_value(field, field_name)* tuple[Any, str, bool]
        +prepare_field_value(field_name, field, value, value_is_complex) Any
        +field_is_complex(field) bool
        +decode_complex_value(field_name, field, value) Any
        +_set_current_state(state) None
        +_set_settings_sources_data(states) None
        +__call__()* dict[str, Any]
    }
    
    class DefaultSettingsSource {
        +get_field_value(field, field_name) tuple[Any, str, bool]
        +__call__() dict[str, Any]
    }
    
    class InitSettingsSource {
        +init_kwargs: dict[str, Any]
        +get_field_value(field, field_name) tuple[Any, str, bool]
        +__call__() dict[str, Any]
    }
    
    class PydanticBaseEnvSettingsSource {
        +case_sensitive: bool
        +env_prefix: str
        +_apply_case_sensitive(value) str
        +_extract_field_info(field, field_name) list[tuple[str, str, bool]]
        +_get_resolved_field_value(field, field_name) tuple[Any, str, bool]
    }
    
    PydanticBaseSettingsSource <|-- DefaultSettingsSource
    PydanticBaseSettingsSource <|-- InitSettingsSource
    PydanticBaseSettingsSource <|-- PydanticBaseEnvSettingsSource
```
Sources: [pydantic_settings/sources/base.py:106-192](), [pydantic_settings/sources/base.py:195-210](), [pydantic_settings/sources/base.py:213-250](), [pydantic_settings/sources/base.py:297-516]()

The abstract `PydanticBaseSettingsSource` defines the core contract that all sources must implement:
- **`get_field_value()`**: Retrieves the raw value for a field from the source [pydantic_settings/sources/base.py:147-160]().
- **`prepare_field_value()`**: Processes the raw value (e.g., parsing JSON) [pydantic_settings/sources/base.py:174-189]().
- **`field_is_complex()`**: Determines if a field needs complex processing [pydantic_settings/sources/base.py:162-172]().
- **`__call__()`**: Collects all settings values from the source.

## Settings Loading Process

When a `BaseSettings` instance is created, the `_settings_build_values` method orchestrates the loading process [pydantic_settings/main.py:249-444](). This method manages the instantiation and execution of sources. For details, see [Settings Loading Process](#5.2).

### Loading Sequence
```mermaid
flowchart TD
    subgraph "Settings Loading Process"
        A["BaseSettings.__init__"] --> B["_settings_build_values"]
        B --> C["Resolve config parameters"]
        C --> D["Create built-in sources"]
        D --> E["settings_customise_sources"]
        E --> F["Add CLI source if configured"]
        F --> G["Process sources in order"]
        
        G --> H1["CliSettingsSource()"]
        H1 --> H2["InitSettingsSource()"]
        H2 --> H3["EnvSettingsSource()"]
        H3 --> H4["DotEnvSettingsSource()"]
        H4 --> H5["SecretsSettingsSource()"]
        H5 --> H6["DefaultSettingsSource()"]
        
        H6 --> I["deep_update() merge values"]
        I --> J["Return merged state"]
        J --> K["BaseModel.__init__"]
    end
```
Sources: [pydantic_settings/main.py:249-444](), [pydantic_settings/main.py:226-247]()

### Source Communication and State Management

Sources can access data from previously processed sources through mechanisms implemented in `PydanticBaseSettingsSource`:
1. **`current_state`**: The merged state from all previous sources [pydantic_settings/sources/base.py:132-137]().
2. **`settings_sources_data`**: The individual state from each previous source [pydantic_settings/sources/base.py:139-144]().

This allows sources to make decisions based on what's already been loaded, enabling complex interactions between sources [pydantic_settings/sources/base.py:118-130]().

## Environment Variable Processing

Environment variables are processed by sources extending `PydanticBaseEnvSettingsSource` [pydantic_settings/sources/base.py:297-516](). This includes:
- **Prefix handling**: Applying `env_prefix` to variable names [pydantic_settings/sources/base.py:321-366]().
- **Case sensitivity**: Managing case via `_apply_case_sensitive()` [pydantic_settings/sources/base.py:318-319]().
- **Complexity**: Detecting complex types (like models or lists) that require JSON decoding [pydantic_settings/sources/base.py:162-172]().

### Field Value Resolution Flow
```mermaid
flowchart TB
    subgraph "Field Resolution"
        A["Iterate model_fields"] --> B["_get_resolved_field_value()"]
        B --> C["get_field_value()"]
        C --> D["prepare_field_value()"]
        
        D --> E{"is_complex?"}
        E -- "Yes" --> F["decode_complex_value()"]
        E -- "No" --> G["Use raw value"]
        
        F --> H["json.loads()"]
        H --> I["_replace_env_none_type_values()"]
        G --> I
        I --> J["Add to data dict"]
    end
```
Sources: [pydantic_settings/sources/base.py:460-516](), [pydantic_settings/sources/base.py:174-192]()

## CLI Integration Architecture

The CLI support is built around the `CliApp` class, which provides functionality for running Pydantic models as CLI applications [pydantic_settings/main.py:517-687]().

Key features include:
- **Subcommand support**: Recursive subcommand processing via `get_subcommand` [pydantic_settings/sources/base.py:49-103]().
- **Async handling**: Supporting async command methods via `_run_cli_cmd` which detects running event loops [pydantic_settings/main.py:543-586]().
- **Serialization**: Converting model instances back to CLI args via `serialize` [pydantic_settings/main.py:588-616]().

## Utilities and Helpers

The library contains various internal helper functions that support the core functionality, such as type introspection and metadata extraction. For details, see [Utilities and Helpers](#5.3).

| Function | Description | Source |
|----------|-------------|--------|
| `_annotation_is_complex` | Determines if a field needs JSON parsing | [pydantic_settings/sources/utils.py:43-73]() |
| `_get_alias_names` | Extracts aliases for a field with case handling | [pydantic_settings/sources/utils.py:140-176]() |
| `_get_model_fields` | Safely extracts fields from Pydantic models/dataclasses | [pydantic_settings/sources/utils.py:179-191]() |
| `deep_update` | Merges dictionaries from different sources | [pydantic_settings/main.py:17]() |

Sources: [pydantic_settings/sources/utils.py:43-191](), [pydantic_settings/main.py:17]()

---

