<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-settings · page 3 Settings Sources · fetched 2026-11-25 -->

# Settings Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [pydantic_settings/sources/__init__.py](pydantic_settings/sources/__init__.py)
- [pydantic_settings/sources/base.py](pydantic_settings/sources/base.py)
- [pydantic_settings/sources/types.py](pydantic_settings/sources/types.py)
- [pydantic_settings/sources/utils.py](pydantic_settings/sources/utils.py)

</details>



This document provides a comprehensive overview of the Settings Sources system in `pydantic-settings`, which is responsible for loading configuration values from various sources. Settings Sources determine how configuration values are retrieved, parsed, and prioritized when using the `BaseSettings` class. For details on how to use the `BaseSettings` class itself, see [BaseSettings](#2.1).

## Overview

Settings Sources are the backbone of the `pydantic-settings` library, providing a flexible and extensible way to load configuration values from multiple locations. The library includes several built-in sources for common configuration patterns and allows you to define custom sources for specialized needs.

**Settings Sources Class Hierarchy**

```mermaid
classDiagram
    class PydanticBaseSettingsSource {
        <<abstract>>
        +get_field_value(field, field_name)
        +prepare_field_value(field_name, field, value, value_is_complex)
        +decode_complex_value(field_name, field, value)
        +__call__()
    }
    
    class ConfigFileSourceMixin {
        <<mixin>>
        +_read_files(files)
        +_read_file(file_path)
    }
    
    class PydanticBaseEnvSettingsSource {
        +env_prefix: str
        +env_prefix_target: EnvPrefixTarget
        +_apply_case_sensitive(settings_dict)
        +_extract_field_info(field, field_name)
    }
    
    PydanticBaseSettingsSource <|-- DefaultSettingsSource
    PydanticBaseSettingsSource <|-- InitSettingsSource
    PydanticBaseSettingsSource <|-- PydanticBaseEnvSettingsSource
    
    PydanticBaseEnvSettingsSource <|-- EnvSettingsSource
    PydanticBaseEnvSettingsSource <|-- DotEnvSettingsSource
    PydanticBaseEnvSettingsSource <|-- CliSettingsSource
    PydanticBaseEnvSettingsSource <|-- SecretsSettingsSource
    
    ConfigFileSourceMixin <|-- JsonConfigSettingsSource
    ConfigFileSourceMixin <|-- YamlConfigSettingsSource  
    ConfigFileSourceMixin <|-- TomlConfigSettingsSource
    ConfigFileSourceMixin <|-- PyprojectTomlConfigSettingsSource
    
    PydanticBaseSettingsSource <|-- JsonConfigSettingsSource
    PydanticBaseSettingsSource <|-- YamlConfigSettingsSource
    PydanticBaseSettingsSource <|-- TomlConfigSettingsSource
    PydanticBaseSettingsSource <|-- PyprojectTomlConfigSettingsSource
```

Sources: [pydantic_settings/sources/__init__.py:1-88](), [pydantic_settings/sources/base.py:106-160](), [pydantic_settings/sources/base.py:174-208]()

## Default Settings Sources

By default, `BaseSettings` uses the following sources in order of priority (highest to lowest):

1. **InitSettingsSource**: Values passed during class initialization.
2. **EnvSettingsSource**: Environment variables.
3. **DotEnvSettingsSource**: Values from `.env` files.
4. **SecretsSettingsSource**: Values from secrets directories (if configured).
5. **DefaultSettingsSource**: Default values defined in the model.

This means that environment variables can override default values, but values passed in the constructor (`InitSettingsSource`) have the highest precedence.

**Source Priority and Data Flow**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
    NL_INIT["Constructor Arguments"]
    NL_ENV["Environment Variables"]
    NL_DOTENV[".env Files"]
    NL_DEF["Code Defaults"]
    end

    subgraph "Code Entity Space"
    CE_INIT["InitSettingsSource"]
    CE_ENV["EnvSettingsSource"]
    CE_DOT["DotEnvSettingsSource"]
    CE_DEF["DefaultSettingsSource"]
    CE_BS["BaseSettings"]
    end

    NL_INIT --> CE_INIT
    NL_ENV --> CE_ENV
    NL_DOTENV --> CE_DOT
    NL_DEF --> CE_DEF

    CE_INIT -- "1st Priority" --> CE_BS
    CE_ENV -- "2nd Priority" --> CE_BS
    CE_DOT -- "3rd Priority" --> CE_BS
    CE_DEF -- "Last Priority" --> CE_BS
```

Sources: [pydantic_settings/sources/base.py:211-248](), [pydantic_settings/sources/base.py:251-293](), [docs/index.md:11-19]()

## Core Settings Source Classes

### PydanticBaseSettingsSource
This is the abstract base class [pydantic_settings/sources/base.py:106-106]() that all settings sources must extend. It defines the interface for retrieving and processing values. It includes logic to determine if a field is "complex" (e.g., a `BaseModel` or `dict`) via `field_is_complex` [pydantic_settings/sources/base.py:162-172](), in which case it attempts to decode the value (usually from JSON) via `decode_complex_value` [pydantic_settings/sources/base.py:191-202]().

### InitSettingsSource
Handles values provided during initialization of a settings class [pydantic_settings/sources/base.py:251-251](). These are the keyword arguments passed directly to the `BaseSettings` constructor [docs/index.md:11-13]().

### DefaultSettingsSource
Handles default values defined in the settings class [pydantic_settings/sources/base.py:211-211](). Unlike standard Pydantic models, `BaseSettings` validates default values by default [docs/index.md:109-112]().

Sources: [pydantic_settings/sources/base.py:106-293](), [docs/index.md:109-112]()

## Environment and Dotenv Sources

### PydanticBaseEnvSettingsSource
The base class for all environment-like sources [pydantic_settings/sources/base.py:295-295](). it manages prefixes via `env_prefix` and determines whether prefixes apply to field names or aliases using `env_prefix_target` [pydantic_settings/sources/types.py:40-40]().

- **EnvSettingsSource**: Loads values from `os.environ` [pydantic_settings/sources/providers/env.py:30-30](). For details, see [Environment Variables and .env Files](#3.1).
- **DotEnvSettingsSource**: Reads variables from files (defaulting to `.env`) using `read_env_file` [pydantic_settings/sources/providers/dotenv.py:26-26](). For details, see [Environment Variables and .env Files](#3.1).

Sources: [pydantic_settings/sources/base.py:295-506](), [pydantic_settings/sources/providers/env.py:30-30](), [docs/index.md:141-174]()

## Configuration File Sources

`pydantic-settings` provides several sources for loading data from structured files. These typically use the `ConfigFileSourceMixin` [pydantic_settings/sources/base.py:193-193]() to handle file path resolution.

- **JsonConfigSettingsSource**: Parses JSON files [pydantic_settings/sources/providers/json.py:13-13]().
- **YamlConfigSettingsSource**: Parses YAML files [pydantic_settings/sources/providers/yaml.py:15-15]().
- **TomlConfigSettingsSource**: Parses TOML files [pydantic_settings/sources/providers/toml.py:14-14]().
- **PyprojectTomlConfigSettingsSource**: Specifically looks for configuration under the `[tool.pydantic-settings]` section of a `pyproject.toml` [pydantic_settings/sources/providers/pyproject.py:16-16]().

For details, see [Configuration Files](#3.2).

## Cloud and Secret Sources

These sources are designed to pull sensitive information from external managers or specific filesystem locations:

- **SecretsSettingsSource**: Loads secrets from a local directory (often used in Docker/Kubernetes) [pydantic_settings/sources/providers/secrets.py:13-13]().
- **Cloud Providers**: Integration for AWS, Azure, and Google Cloud secret managers [pydantic_settings/sources/__init__.py:11-28]().

For details, see [Cloud Secret Managers](#3.3).

## CLI-Based Source

### CliSettingsSource
The `CliSettingsSource` [pydantic_settings/sources/providers/cli.py:65-65]() allows `BaseSettings` to be populated via command-line arguments. It supports subcommands via `get_subcommand` [pydantic_settings/sources/base.py:49-54]() and various flag types like `CliToggleFlag` or `CliPositionalArg` [pydantic_settings/sources/types.py:61-82](). For details, see [CLI Support](#4).

## Customizing Sources

Users can override the source priority or add custom sources by implementing the `settings_customise_sources` method on their `BaseSettings` class.

**Settings Resolution Logic**

```mermaid
sequenceDiagram
    participant App as "BaseSettings.__init__"
    participant Build as "_settings_build_values"
    participant Custom as "settings_customise_sources"
    participant Source as "PydanticBaseSettingsSource"

    App->>Build: Start building values
    Build->>Custom: Request source list
    Custom-->>Build: Return List[Source]
    
    loop For each Source in List
        Build->>Source: __call__()
        Source->>Source: get_field_value()
        Source->>Source: prepare_field_value()
        Source-->>Build: Return source_data dict
        Build->>Build: deep_update(accumulated_data, source_data)
    end
    
    Build-->>App: Final merged data
```

Sources: [pydantic_settings/sources/base.py:106-190](), [pydantic_settings/sources/utils.py:116-148](), [docs/index.md:67-70]()

For more detailed information about specific settings sources, see:
- [Environment Variables and .env Files](#3.1)
- [Configuration Files](#3.2)
- [Cloud Secret Managers](#3.3)

---

