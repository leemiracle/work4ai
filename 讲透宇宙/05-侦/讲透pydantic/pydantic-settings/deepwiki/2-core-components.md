<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-settings · page 2 Core Components · fetched 2026-11-25 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [pydantic_settings/main.py](pydantic_settings/main.py)

</details>



This document covers the fundamental classes and configuration objects that form the foundation of `pydantic-settings`. It focuses on `BaseSettings` and `SettingsConfigDict` — the primary interfaces developers interact with when building settings-driven applications.

For detailed information about the various settings sources (environment variables, files, cloud services), see [Settings Sources](#3). For CLI-specific functionality and argument handling, see [CLI Support](#4).

## Core Architecture Overview

The `pydantic-settings` framework centers around two primary components that work together to provide a flexible configuration management system:

```mermaid
graph TD
    User["User Application"]
    
    subgraph "Core_Entities [Code Entity Space]"
        BS["BaseSettings (pydantic_settings/main.py)"]
        SCD["SettingsConfigDict (pydantic_settings/main.py)"]
    end
    
    subgraph "Settings_Sources_System [Code Entity Space]"
        PSS["PydanticBaseSettingsSource"]
        IS["InitSettingsSource"]
        ES["EnvSettingsSource"]
        DS["DotEnvSettingsSource"]
        SS["SecretsSettingsSource"]
        CS["CliSettingsSource"]
        DefS["DefaultSettingsSource"]
    end
    
    subgraph "External_Data_Sources [Natural Language Space]"
        ENV["Environment Variables"]
        FILES["Configuration Files (.env, JSON, YAML, TOML)"]
        CLI["Command Line Arguments"]
        SECRETS["Secret Directories / Files"]
    end
    
    User --> BS
    BS --> SCD
    BS --> PSS
    
    PSS <|-- IS
    PSS <|-- ES  
    PSS <|-- DS
    PSS <|-- SS
    PSS <|-- CS
    PSS <|-- DefS
    
    ES --> ENV
    DS --> FILES
    CS --> CLI
    SS --> SECRETS
```

**Core Components Architecture**

Sources: [pydantic_settings/main.py:132-515](), [pydantic_settings/main.py:49-121](), [pydantic_settings/sources/__init__.py:1-42]()

## BaseSettings Class

`BaseSettings` is the primary class that applications inherit from to create configurable settings models. It extends Pydantic's `BaseModel` [pydantic_settings/main.py:132]() with the ability to load configuration from multiple sources. Unlike a standard `BaseModel`, `BaseSettings` validates default values by default [docs/index.md:109-111]().

### Key Responsibilities

The `BaseSettings` class orchestrates the entire settings loading process through several key methods:

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `__init__` | Processes initialization parameters and builds settings values | [pydantic_settings/main.py:163-223]() |
| `settings_customise_sources` | Defines the order and selection of settings sources | [pydantic_settings/main.py:225-247]() |
| `_settings_build_values` | Coordinates loading from all configured sources | [pydantic_settings/main.py:249-444]() |

For more details, see [BaseSettings](#2.1).

Sources: [pydantic_settings/main.py:132-515](), [docs/index.md:109-111]()

## SettingsConfigDict Configuration

`SettingsConfigDict` is a TypedDict that extends Pydantic's `ConfigDict` [pydantic_settings/main.py:49]() with settings-specific configuration options. It allows developers to control how settings are discovered and parsed.

### Configuration Categories

| Category | Key Options | Purpose |
|----------|-------------|---------|
| **Environment** | `env_prefix`, `env_nested_delimiter`, `env_ignore_empty` | Controls environment variable parsing [pydantic_settings/main.py:52-58]() |
| **Files** | `env_file`, `json_file`, `yaml_file`, `toml_file` | Specifies configuration file sources [pydantic_settings/main.py:54-81]() |
| **CLI** | `cli_prog_name`, `cli_parse_args`, `cli_kebab_case` | Controls command-line interface generation [pydantic_settings/main.py:62-75]() |
| **Secrets** | `secrets_dir` | Configures secret file directory locations [pydantic_settings/main.py:77]() |

For a complete list of options, see [SettingsConfigDict](#2.2).

Sources: [pydantic_settings/main.py:49-121](), [docs/index.md:67-67]()

## Settings Loading Process

The settings loading process involves coordination between `BaseSettings`, configuration sources, and Pydantic's internal validation:

```mermaid
sequenceDiagram
    participant User
    participant BS as "BaseSettings"
    participant SCD as "SettingsConfigDict" 
    participant Sources as "PydanticBaseSettingsSource"
    
    User->>BS: __init__(_env_file=..., **kwargs)
    BS->>BS: _settings_build_values()
    Note over BS: Extracts model_config
    BS->>BS: settings_customise_sources()
    
    loop For each source in priority order
        BS->>Sources: source_instance()
        Sources-->>BS: dict of values
        Note over BS: deep_update(current_values, source_values)
    end
    
    BS->>BS: super().__init__(**merged_values)
    Note over BS: Triggers Pydantic Validation
    BS-->>User: Configured settings instance
```

**Settings Loading Sequence**

### Source Priority and Merging

The default source priority (highest to lowest) is established in `settings_customise_sources` [pydantic_settings/main.py:225-247]():

1. `InitSettingsSource` - Direct arguments passed to the class constructor.
2. `EnvSettingsSource` - Environment variables.
3. `DotEnvSettingsSource` - Values from `.env` files.
4. `SecretsSettingsSource` - Files located in a secrets directory.
5. `DefaultSettingsSource` - Default values defined on the model fields.

Higher priority sources override values from lower priority sources using a deep update mechanism [pydantic_settings/main.py:354-396]().

Sources: [pydantic_settings/main.py:225-247](), [pydantic_settings/main.py:249-444](), [pydantic_settings/main.py:354-396]()

---

