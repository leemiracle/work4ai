# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [pydantic_settings/__init__.py](pydantic_settings/__init__.py)
- [pydantic_settings/version.py](pydantic_settings/version.py)
- [pyproject.toml](pyproject.toml)

</details>



Pydantic-Settings is a Python library that provides settings management capabilities using Pydantic's data validation features. It serves as the official home for Pydantic's `BaseSettings` functionality, allowing developers to define strongly-typed configuration classes that can automatically load values from multiple sources including environment variables, configuration files, secret management services, and command-line interfaces. [README.md:10-12](), [pyproject.toml:9-10]()

This overview page introduces the core concepts and architecture of the `pydantic-settings` library. For detailed information about specific components, please refer to their respective pages:
- For detailed coverage of the `BaseSettings` class, see **2.1 BaseSettings** [pydantic_settings/main.py:161-161]()
- For configuration options, see **2.2 SettingsConfigDict** [pydantic_settings/main.py:46-46]()
- For information about settings sources, see **3 Settings Sources** [pydantic_settings/sources.py:1-1]()
- For CLI capabilities, see **4 CLI Support** [pydantic_settings/main.py:756-756]()

Sources: [README.md:10-16](), [pyproject.toml:9-10](), [pydantic_settings/main.py:46-46](), [pydantic_settings/main.py:161-161](), [pydantic_settings/main.py:756-756]()

## Key Features

Pydantic-Settings provides the following key capabilities:

1.  **Type-validated settings**: Define configuration models with full type hints that are validated upon instantiation. [docs/index.md:10-20]()
2.  **Multiple sources**: Load settings from environment variables, `.env` files, JSON/YAML/TOML files, cloud secret stores, and CLI arguments. [pydantic_settings/__init__.py:3-31]()
3.  **Validation of Defaults**: Unlike standard Pydantic models, `BaseSettings` validates default values by default. [docs/index.md:107-112]()
4.  **Flexible configuration**: Extensive options for customizing behavior via `SettingsConfigDict`, such as `env_prefix` and `env_nested_delimiter`. [docs/index.md:141-157]()
5.  **CLI application support**: Run Pydantic models as command-line applications using `CliApp`. [pydantic_settings/main.py:756-756]()

Sources: [docs/index.md:10-20](), [docs/index.md:107-112](), [docs/index.md:141-157](), [pydantic_settings/__init__.py:3-31](), [pydantic_settings/main.py:756-756]()

## System Architecture

### High-Level Architecture

The following diagram illustrates the core components of `pydantic-settings` and their relationships, mapping natural language concepts to code entities:

```mermaid
graph TD
    subgraph "Core Components"
        BaseSettings["BaseSettings (pydantic_settings.main)"]
        SettingsConfigDict["SettingsConfigDict (pydantic_settings.main)"]
        CliApp["CliApp (pydantic_settings.main)"]
    end

    subgraph "Settings Sources (pydantic_settings.sources)"
        EnvSource["EnvSettingsSource"]
        DotEnvSource["DotEnvSettingsSource"]
        JsonSource["JsonConfigSettingsSource"]
        YamlSource["YamlConfigSettingsSource"]
        TomlSource["TomlConfigSettingsSource"]
        SecretsSource["SecretsSettingsSource"]
        CliSource["CliSettingsSource"]
    end

    BaseSettings --> SettingsConfigDict
    BaseSettings --> EnvSource
    BaseSettings --> DotEnvSource
    BaseSettings --> JsonSource
    BaseSettings --> YamlSource
    BaseSettings --> TomlSource
    BaseSettings --> SecretsSource
    
    CliApp --> CliSource
    CliApp --> BaseSettings
```

Sources: [pydantic_settings/main.py:46-46](), [pydantic_settings/main.py:161-161](), [pydantic_settings/main.py:756-756](), [pydantic_settings/sources.py:1-31]()

### Settings Sources Hierarchy

The settings sources follow a hierarchical structure, with all sources inheriting from a common base class. This ensures a consistent interface for the `BaseSettings` loader.

```mermaid
classDiagram
    class PydanticBaseSettingsSource {
        <<abstract>>
        +get_field_value()
        +prepare_field_value()
        +__call__()
    }
    
    PydanticBaseSettingsSource <|-- InitSettingsSource
    PydanticBaseSettingsSource <|-- EnvSettingsSource
    PydanticBaseSettingsSource <|-- DotEnvSettingsSource
    PydanticBaseSettingsSource <|-- SecretsSettingsSource
    PydanticBaseSettingsSource <|-- CliSettingsSource
    
    EnvSettingsSource <|-- AWSSecretsManagerSettingsSource
    EnvSettingsSource <|-- AzureKeyVaultSettingsSource
    EnvSettingsSource <|-- GoogleSecretManagerSettingsSource

    PydanticBaseSettingsSource <|-- JsonConfigSettingsSource
    PydanticBaseSettingsSource <|-- YamlConfigSettingsSource
    PydanticBaseSettingsSource <|-- TomlConfigSettingsSource
    PydanticBaseSettingsSource <|-- PyprojectTomlConfigSettingsSource
```

Sources: [pydantic_settings/sources.py:1-31](), [pydantic_settings/__init__.py:3-31]()

## Settings Loading Process

When a `BaseSettings` class is instantiated, it calls `_settings_build_values` to aggregate data from all configured sources. The order of these sources determines the priority of values.

```mermaid
flowchart TD
    subgraph "Settings Loading Flow"
        Start["BaseSettings() Call"] --> Build["_settings_build_values()"]
        Build --> Custom["settings_customise_sources()"]
        Custom --> Loop["Iterate Sources"]
        
        Loop --> Init["InitSettingsSource (highest priority)"]
        Init --> Env["EnvSettingsSource"]
        Env --> DotEnv["DotEnvSettingsSource"]
        DotEnv --> File["File Sources (JSON/YAML/TOML)"]
        File --> Secrets["SecretsSettingsSource"]
        Secrets --> Default["Default Values (lowest priority)"]
        
        Default --> Merge["Merge values into dict"]
        Merge --> Validate["Pydantic Validation"]
        Validate --> Instance["Return BaseSettings Instance"]
    end
```

The default order of sources (from lowest to highest priority) is:
1.  Default values defined in the model.
2.  Values from secret stores (e.g., `/run/secrets`).
3.  Values from `.env` files.
4.  Environment variables.
5.  Values passed as initialization arguments (`InitSettingsSource`).

This order can be customized by overriding the `settings_customise_sources` method in your class. [docs/index.md:384-427]()

Sources: [docs/index.md:384-427](), [pydantic_settings/main.py:161-250]()

## Usage Example

The following example demonstrates how `BaseSettings` integrates with `SettingsConfigDict` to load data.

```python
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Configuration via SettingsConfigDict
    model_config = SettingsConfigDict(
        env_prefix='MY_APP_', 
        env_file='.env',
        validate_default=True
    )
    
    # Fields mapped to environment variables (e.g., MY_APP_DATABASE_URL)
    database_url: str = 'sqlite:///db.sqlite'
    api_key: str = Field(..., alias='my_api_key') 
    debug: bool = False

# Instantiation triggers the source loading process
settings = Settings()
```

Sources: [docs/index.md:22-106](), [docs/index.md:141-157]()

## Installation

Installation is performed via pip. Optional dependencies are required for specific sources like YAML, TOML, or Cloud Secret Managers. [pyproject.toml:49-56]()

```bash
pip install pydantic-settings
```

| Extra | Dependency |
| :--- | :--- |
| `yaml` | `pyyaml` |
| `toml` | `tomli` (for Python < 3.11) |
| `azure-key-vault` | `azure-keyvault-secrets`, `azure-identity` |
| `aws-secrets-manager` | `boto3` |
| `gcp-secret-manager` | `google-cloud-secret-manager` |

Sources: [docs/index.md:1-8](), [pyproject.toml:49-56]()

## Current Version

The current version of `pydantic-settings` is `2.14.1`.

Sources: [pydantic_settings/version.py:1]()

---

# Page: Core Components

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

# Page: BaseSettings

# BaseSettings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [pydantic_settings/main.py](pydantic_settings/main.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



The `BaseSettings` class is the foundational component of `pydantic-settings`, providing automatic configuration loading from multiple sources including environment variables, `.env` files, command-line arguments, and cloud secret managers. It extends Pydantic's `BaseModel` with settings-specific functionality for production-ready configuration management. [pydantic_settings/main.py:132-137]()

For information about specific source implementations, see [Settings Sources](#3). For CLI-specific functionality, see [CliApp](#4.1). For configuration options, see [SettingsConfigDict](#2.2).

## Class Definition and Inheritance

`BaseSettings` inherits from Pydantic's `BaseModel` and adds settings-specific functionality through a sophisticated source loading system. The class maintains backward compatibility with `BaseModel` while extending it with configuration management capabilities. [pydantic_settings/main.py:132-132]()

### Entity Relationship Diagram
This diagram bridges the natural language concept of "Settings Management" to the code entities defined in `pydantic_settings/main.py` and `pydantic_settings/sources/`.

```mermaid
classDiagram
    BaseModel <|-- BaseSettings
    BaseSettings <|-- UserSettings
    SettingsConfigDict --o BaseSettings : "model_config"
    PydanticBaseSettingsSource <|-- InitSettingsSource
    PydanticBaseSettingsSource <|-- EnvSettingsSource
    PydanticBaseSettingsSource <|-- DotEnvSettingsSource
    PydanticBaseSettingsSource <|-- SecretsSettingsSource
    PydanticBaseSettingsSource <|-- DefaultSettingsSource
    BaseSettings --> PydanticBaseSettingsSource : "uses multiple sources"
    
    class BaseSettings {
        +SettingsConfigDict model_config
        +__init__(**values)
        +settings_customise_sources() tuple
        +_settings_build_values() dict
    }
    
    class UserSettings {
        +field1 str
        +field2 int
    }
    
    class PydanticBaseSettingsSource {
        <<abstract>>
        +__call__() dict
        +get_field_value() tuple
    }
```
Sources: [pydantic_settings/main.py:132-132](), [pydantic_settings/main.py:49-121](), [pydantic_settings/main.py:22-42]()

## Initialization and Source Loading Process

The `BaseSettings` initialization process orchestrates multiple configuration sources to build the final field values. Unlike a standard `BaseModel`, the initializer attempts to determine values of any fields not passed as keyword arguments by reading from the environment and other sources. [docs/index.md:11-13]()

### Logic Flow of `_settings_build_values`
The following diagram illustrates the data flow from various `PydanticBaseSettingsSource` implementations into the final model state.

```mermaid
flowchart TD
    UserInit["BaseSettings.__init__"] --> BuildValues["_settings_build_values()"]
    BuildValues --> ConfigSources["Instantiate Built-in Sources"]
    
    ConfigSources --> InitSource["InitSettingsSource"]
    ConfigSources --> EnvSource["EnvSettingsSource"]
    ConfigSources --> DotEnvSource["DotEnvSettingsSource"]
    ConfigSources --> SecretsSource["SecretsSettingsSource"]
    
    InitSource --> CustomizeHook["settings_customise_sources()"]
    EnvSource --> CustomizeHook
    DotEnvSource --> CustomizeHook
    SecretsSource --> CustomizeHook
    
    CustomizeHook --> SourceLoop["For each source in priority order"]
    
    SourceLoop --> CallSource["source()"]
    CallSource --> DeepUpdate["deep_update(source_state, state)"]
    DeepUpdate --> NextSource["Next Source"]
    NextSource --> SourceLoop
    
    DeepUpdate --> FinalState["Final merged state"]
    FinalState --> PydanticInit["BaseModel.__init__(**state)"]
```

The initialization process follows these key steps:
1. **Parameter Resolution**: Resolve configuration parameters from both `__init__` arguments (prefixed with `_`) and `model_config`. [pydantic_settings/main.py:280-352]()
2. **Source Configuration**: Create instances of built-in source classes with resolved parameters. [pydantic_settings/main.py:355-408]()
3. **Source Customization**: Call `settings_customise_sources()` to allow user modification of source order and types. [pydantic_settings/main.py:410-418]()
4. **Source Execution**: Execute each source in priority order, merging results with `deep_update`. [pydantic_settings/main.py:430-441]()
5. **Validation**: Pass merged state to Pydantic's `BaseModel.__init__` for validation. [pydantic_settings/main.py:261-261]()

Sources: [pydantic_settings/main.py:249-444](), [docs/index.md:11-13]()

## Configuration System Architecture

The `BaseSettings` configuration system centers around `SettingsConfigDict`. This dictionary extends Pydantic's `ConfigDict` with keys specific to environment variables, CLI parsing, and file loading. [pydantic_settings/main.py:49-121]()

### Configuration Categories

| Category | Key Configuration Options |
|----------|---------------------------|
| **Environment** | `env_prefix`, `env_file`, `env_nested_delimiter`, `env_ignore_empty`, `env_prefix_target` |
| **CLI** | `cli_parse_args`, `cli_prog_name`, `cli_kebab_case`, `cli_implicit_flags`, `cli_show_env_vars` |
| **Files** | `secrets_dir`, `json_file`, `yaml_file`, `toml_file`, `pyproject_toml_table_header` |
| **Validation** | `validate_default`, `case_sensitive`, `nested_model_default_partial_update`, `enable_decoding` |

Unlike `BaseModel`, default values of `BaseSettings` fields are validated by default. This behavior can be toggled using `validate_default=False` in the `model_config`. [docs/index.md:109-112]()

Sources: [pydantic_settings/main.py:49-121](), [docs/index.md:109-112]()

## Source Customization System

The `settings_customise_sources` method provides a powerful hook for customizing the source loading behavior. Users can modify source order, add custom sources, or remove built-in sources entirely. [pydantic_settings/main.py:225-247]()

```python
@classmethod
def settings_customise_sources(
    cls,
    settings_cls: type[BaseSettings],
    init_settings: PydanticBaseSettingsSource,
    env_settings: PydanticBaseSettingsSource,
    dotenv_settings: PydanticBaseSettingsSource,
    file_secret_settings: PydanticBaseSettingsSource,
) -> tuple[PydanticBaseSettingsSource, ...]:
    return init_settings, env_settings, dotenv_settings, file_secret_settings
```

By default, the priority (from highest to lowest) is:
1. Arguments passed to the class initializer (`InitSettingsSource`).
2. Environment variables (`EnvSettingsSource`).
3. Variables loaded from a dotenv file (`DotEnvSettingsSource`).
4. Variables loaded from the secrets directory (`SecretsSettingsSource`).
5. Field default values (`DefaultSettingsSource`). [pydantic_settings/main.py:410-418](), [pydantic_settings/main.py:440-441]()

Sources: [pydantic_settings/main.py:225-247](), [pydantic_settings/main.py:410-441]()

## Field Value Processing

`BaseSettings` supports complex field name resolution via aliases and prefixes.

*   **Prefixes**: The `env_prefix` config setting allows setting a prefix for all environment variables. [docs/index.md:103-105]()
*   **Aliases**: Environment variable names can be overridden using `Field(validation_alias=...)` or `Field(alias=...)`. [docs/index.md:85-93]()
*   **Alias Choices**: `AliasChoices` allows multiple environment variable names for a single field, using the first one found. [docs/index.md:95-98]()
*   **Prefix Targets**: Using `env_prefix_target`, the prefix can be applied to variable names only (default), aliases only, or both. [docs/index.md:172-176]()

Sources: [docs/index.md:85-176](), [tests/test_settings.py:156-222]()

## Integration with CLI and Advanced Features

`BaseSettings` integrates with the CLI system through `CliSettingsSource`. If `_cli_parse_args` is provided during initialization (or `cli_parse_args` is set in config), a `CliSettingsSource` is automatically injected into the source list. [pydantic_settings/main.py:419-428]()

The `CliApp` utility can also be used to run a `BaseSettings` class as a full command-line application, supporting both synchronous and asynchronous execution. [pydantic_settings/main.py:517-687]()

Sources: [pydantic_settings/main.py:419-428](), [pydantic_settings/main.py:517-687]()

---

# Page: SettingsConfigDict

# SettingsConfigDict

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [pydantic_settings/main.py](pydantic_settings/main.py)
- [pydantic_settings/sources/__init__.py](pydantic_settings/sources/__init__.py)
- [pydantic_settings/sources/types.py](pydantic_settings/sources/types.py)

</details>



`SettingsConfigDict` is the primary configuration class that controls how `BaseSettings` models load, parse, and validate configuration data from multiple sources. It defines the behavior of environment variable parsing, file loading, CLI argument handling, and validation rules across all settings sources. It inherits from Pydantic's `ConfigDict` and adds settings-specific fields [pydantic_settings/main.py:49-120]().

For information about the BaseSettings class itself, see [BaseSettings](#2.1). For details about the underlying settings sources system, see [Settings Sources](#3).

## Role in Settings Architecture

`SettingsConfigDict` acts as the central configuration hub that governs how all settings sources operate. It provides a unified interface for configuring behavior across environment variables, dotenv files, secrets, CLI arguments, and configuration files.

### Configuration Flow Architecture

```mermaid
graph TB
    subgraph "Settings Model Definition"
        SM["BaseSettings Model"]
        SCD["SettingsConfigDict"]
        SM --> SCD
    end
    
    subgraph "Settings Sources"
        ENV["EnvSettingsSource"]
        DOT["DotEnvSettingsSource"]
        SEC["SecretsSettingsSource"] 
        CLI["CliSettingsSource"]
        INIT["InitSettingsSource"]
    end
    
    subgraph "Configuration Categories"
        ENV_CONFIG["Environment Config<br/>env_prefix, case_sensitive<br/>env_nested_delimiter"]
        FILE_CONFIG["File Config<br/>env_file, secrets_dir<br/>env_file_encoding"]
        CLI_CONFIG["CLI Config<br/>cli_parse_args, cli_prog_name<br/>cli_implicit_flags"]
        PARSE_CONFIG["Parsing Config<br/>validate_default<br/>nested_model_default_partial_update"]
    end
    
    SCD --> ENV_CONFIG
    SCD --> FILE_CONFIG  
    SCD --> CLI_CONFIG
    SCD --> PARSE_CONFIG
    
    ENV_CONFIG --> ENV
    ENV_CONFIG --> DOT
    FILE_CONFIG --> DOT
    FILE_CONFIG --> SEC
    CLI_CONFIG --> CLI
    PARSE_CONFIG --> INIT
    PARSE_CONFIG --> ENV
    PARSE_CONFIG --> DOT
```

Sources: [pydantic_settings/main.py:49-120](), [docs/index.md:67-105]()

## Configuration Categories

`SettingsConfigDict` organizes configuration options into several functional categories, each controlling different aspects of the settings loading process.

### Configuration Options by Source

```mermaid
graph LR
    subgraph "SettingsConfigDict Options"
        subgraph "Environment Variables"
            ENV_PREFIX["env_prefix"]
            CASE_SENS["case_sensitive"]
            ENV_NESTED_DELIM["env_nested_delimiter"]
            ENV_NESTED_MAX["env_nested_max_split"]
            ENV_IGNORE["env_ignore_empty"]
            ENV_PARSE_ENUMS["env_parse_enums"]
            ENV_PARSE_NONE["env_parse_none_str"]
        end
        
        subgraph "File Sources"
            ENV_FILE["env_file"]
            ENV_FILE_ENC["env_file_encoding"]
            SECRETS_DIR["secrets_dir"]
            JSON_FILE["json_file"]
            YAML_FILE["yaml_file"]
            TOML_FILE["toml_file"]
        end
        
        subgraph "CLI Arguments"
            CLI_PARSE["cli_parse_args"]
            CLI_PROG["cli_prog_name"]
            CLI_IMPLICIT["cli_implicit_flags"]
            CLI_KEBAB["cli_kebab_case"]
            CLI_EXIT["cli_exit_on_error"]
        end
        
        subgraph "Validation & Processing"
            VALIDATE_DEFAULT["validate_default"]
            NESTED_PARTIAL["nested_model_default_partial_update"]
            ENABLE_DECODING["enable_decoding"]
        end
    end
```

Sources: [pydantic_settings/main.py:49-120](), [docs/index.md:120-176]()

## Environment Variable Configuration

These options control how environment variables are discovered, parsed, and processed.

### Core Environment Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `env_prefix` | `str` | `''` | Prefix for all environment variable names [pydantic_settings/main.py:52]() |
| `env_prefix_target` | `EnvPrefixTarget` | `'variable'` | Targets to which `env_prefix` is applied (`variable`, `alias`, or `all`) [pydantic_settings/main.py:53]() |
| `case_sensitive` | `bool` | `False` | Whether environment variable names are case-sensitive [pydantic_settings/main.py:50]() |
| `env_ignore_empty` | `bool` | `False` | Whether to ignore empty environment variable values [pydantic_settings/main.py:57]() |

**Example Usage:**
```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix='myapp_',
        env_prefix_target='all',
        case_sensitive=True
    )
```

Sources: [pydantic_settings/main.py:49-57](), [docs/index.md:141-176]()

### Nested Environment Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `env_nested_delimiter` | `str \| None` | `None` | Delimiter for nested environment variables (e.g., `__`) [pydantic_settings/main.py:58]() |
| `env_nested_max_split` | `int \| None` | `None` | Maximum number of splits when parsing nested variables [pydantic_settings/main.py:59]() |

Sources: [pydantic_settings/main.py:58-59]()

### Environment Parsing Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `env_parse_enums` | `bool \| None` | `None` | Whether to parse enum field names to values [pydantic_settings/main.py:61]() |
| `env_parse_none_str` | `str \| None` | `None` | String value that should be parsed into `None` [pydantic_settings/main.py:60]() |
| `enable_decoding` | `bool` | `True` | Whether to enable decoding of field values [pydantic_settings/main.py:120]() |

Sources: [pydantic_settings/main.py:60-120]()

## File Configuration

These options control loading from dotenv files, secrets, and structured configuration files (JSON, YAML, TOML).

### File Source Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `env_file` | `DotenvType \| None` | `None` | Path(s) to dotenv files [pydantic_settings/main.py:54]() |
| `env_file_encoding` | `str \| None` | `None` | Encoding for dotenv files [pydantic_settings/main.py:55]() |
| `secrets_dir` | `PathType \| None` | `None` | Directory(s) containing secret files [pydantic_settings/main.py:77]() |
| `json_file` | `ConfigFileSourceType \| None` | `None` | Path(s) to JSON config files [pydantic_settings/main.py:78]() |
| `yaml_file` | `ConfigFileSourceType \| None` | `None` | Path(s) to YAML config files [pydantic_settings/main.py:80]() |
| `toml_file` | `ConfigFileSourceType \| None` | `None` | Path(s) to TOML config files [pydantic_settings/main.py:111]() |

### Advanced File Parsing

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `yaml_config_section` | `str \| None` | `None` | Specific section in YAML file to load [pydantic_settings/main.py:82]() |
| `toml_table_header` | `tuple[str, ...]` | `()` | Header of the TOML table to use [pydantic_settings/main.py:113]() |
| `pyproject_toml_depth` | `int` | `0` | Levels up to search for pyproject.toml [pydantic_settings/main.py:91]() |

Sources: [pydantic_settings/main.py:77-119](), [pydantic_settings/sources/types.py:41-48]()

## CLI Configuration

These options control command-line argument parsing and behavior via `CliSettingsSource`.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `cli_parse_args` | `bool \| list[str] \| tuple[str, ...] \| None` | `None` | Whether/how to parse CLI arguments [pydantic_settings/main.py:63]() |
| `cli_prog_name` | `str \| None` | `None` | Program name for help text [pydantic_settings/main.py:62]() |
| `cli_kebab_case` | `bool \| Literal['all', 'no_enums'] \| None` | `None` | Use kebab-case for CLI arguments [pydantic_settings/main.py:75]() |
| `cli_implicit_flags` | `bool \| Literal['dual', 'toggle'] \| None` | `None` | Behavior for boolean flags [pydantic_settings/main.py:73]() |
| `cli_exit_on_error` | `bool` | `True` | Whether to exit on parsing errors [pydantic_settings/main.py:70]() |
| `cli_show_env_vars` | `bool` | `False` | Show associated env vars in help [pydantic_settings/main.py:69]() |

Sources: [pydantic_settings/main.py:62-76]()

## Validation and Processing Configuration

These options control how values are validated and processed across all sources.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `validate_default` | `bool` | `True` | Whether to validate default field values (inherited from Pydantic, but enabled by default in `BaseSettings`) [docs/index.md:109-110]() |
| `nested_model_default_partial_update` | `bool \| None` | `None` | Allow partial updates on nested model default fields [pydantic_settings/main.py:51]() |

Sources: [pydantic_settings/main.py:50-51](), [docs/index.md:107-120]()

## Configuration Precedence

`SettingsConfigDict` settings can be provided in three ways, with the following precedence order:

```mermaid
graph TD
    subgraph "Precedence Order"
        P1["1. Initialization Keywords<br/>Settings(_env_prefix='dev_')"]
        P2["2. Class Keyword Arguments<br/>class Settings(BaseSettings, env_prefix='...')"]  
        P3["3. model_config Attribute<br/>model_config = SettingsConfigDict(...)"]
    end
    
    P1 -->|Overrides| P2
    P2 -->|Overrides| P3
```

The library extends Pydantic's `config_keys` to ensure all `SettingsConfigDict` annotations are recognized as valid configuration parameters during model construction [pydantic_settings/main.py:123-129]().

Sources: [pydantic_settings/main.py:123-172](), [docs/index.md:145-156]()

---

# Page: Settings Sources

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

# Page: Environment Variables and .env Files

# Environment Variables and .env Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [pydantic_settings/exceptions.py](pydantic_settings/exceptions.py)
- [pydantic_settings/sources/providers/dotenv.py](pydantic_settings/sources/providers/dotenv.py)
- [pydantic_settings/sources/providers/env.py](pydantic_settings/sources/providers/env.py)
- [pydantic_settings/sources/providers/pyproject.py](pydantic_settings/sources/providers/pyproject.py)
- [pydantic_settings/sources/providers/secrets.py](pydantic_settings/sources/providers/secrets.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



Environment variables and .env files are the primary configuration sources in `pydantic-settings`. The `EnvSettingsSource` and `DotEnvSettingsSource` classes handle loading configuration data from these sources, with support for complex nested structures, type conversion, and flexible field mapping.

## Overview

The environment variable system is implemented through source classes that extend `PydanticBaseEnvSettingsSource`. These classes provide comprehensive support for reading from OS environment variables and `.env` files.

**Environment Variable Loading Flow**
```mermaid
flowchart TD
    BaseSettings["BaseSettings"] --> sources_method["settings_customise_sources()"]
    sources_method --> EnvSettingsSource["EnvSettingsSource"]
    sources_method --> DotEnvSettingsSource["DotEnvSettingsSource"]
    
    EnvSettingsSource --> os_environ["os.environ"]
    DotEnvSettingsSource --> dotenv_files[".env files"]
    
    os_environ --> parse_env_vars["parse_env_vars()"]
    dotenv_files --> dotenv_values["dotenv_values()"]
    dotenv_values --> parse_env_vars
    
    parse_env_vars --> get_field_value["get_field_value()"]
    get_field_value --> prepare_field_value["prepare_field_value()"]
    prepare_field_value --> explode_env_vars["explode_env_vars()"]
    explode_env_vars --> field_data["Field Data"]
    field_data --> BaseSettings
```

Sources: [pydantic_settings/sources/providers/env.py:47-84](), [pydantic_settings/sources/providers/dotenv.py:32-71]()

## Core Components

The environment variable and .env file handling is built around two main source classes that inherit from `PydanticBaseEnvSettingsSource`.

**Class Hierarchy**
```mermaid
classDiagram
    PydanticBaseSettingsSource <|-- PydanticBaseEnvSettingsSource
    PydanticBaseEnvSettingsSource <|-- EnvSettingsSource
    EnvSettingsSource <|-- DotEnvSettingsSource
    
    class PydanticBaseEnvSettingsSource {
        +case_sensitive: bool
        +env_prefix: str
        +env_ignore_empty: bool
        +env_parse_none_str: str
        +env_parse_enums: bool
        +_extract_field_info()
        +field_is_complex()
        +decode_complex_value()
    }
    
    class EnvSettingsSource {
        +env_nested_delimiter: str
        +env_nested_max_split: int
        +env_vars: Mapping
        +_load_env_vars()
        +get_field_value()
        +prepare_field_value()
        +explode_env_vars()
        +next_field()
    }
    
    class DotEnvSettingsSource {
        +env_file: DotenvType
        +env_file_encoding: str
        +dotenv_filtering: DotenvFiltering
        +_read_env_files()
        +_read_env_file()
        +_static_read_env_file()
    }
```

### EnvSettingsSource
The `EnvSettingsSource` class [pydantic_settings/sources/providers/env.py:47-49]() loads configuration from `os.environ`. Key functionality includes:
- `_load_env_vars()` [pydantic_settings/sources/providers/env.py:86-94](): Parses OS environment variables using `parse_env_vars`. It automatically handles case-insensitivity on Windows [pydantic_settings/sources/providers/env.py:38-44]().
- `get_field_value()` [pydantic_settings/sources/providers/env.py:96-115](): Extracts values for specific fields by iterating through aliases and names.
- `prepare_field_value()` [pydantic_settings/sources/providers/env.py:117-162](): Handles type coercion, enum parsing, and JSON decoding for complex fields.

### DotEnvSettingsSource
The `DotEnvSettingsSource` class [pydantic_settings/sources/providers/dotenv.py:32-35]() extends `EnvSettingsSource` to read from `.env` files:
- `_read_env_files()` [pydantic_settings/sources/providers/dotenv.py:100-120](): Processes multiple files in order, where later files override earlier ones.
- `dotenv_filtering` [pydantic_settings/sources/providers/dotenv.py:124-141](): Allows filtering values to `only_existing` fields or those that `match_prefix`.

Sources: [pydantic_settings/sources/providers/env.py:47-162](), [pydantic_settings/sources/providers/dotenv.py:32-141]()

## Configuration Options

Settings are controlled via `SettingsConfigDict` or arguments to the source constructors.

| Option | Description | Source |
|--------|-------------|--------|
| `env_prefix` | Prefix added to environment variable names | [pydantic_settings/sources/providers/env.py:56]() |
| `env_prefix_target` | Whether prefix applies to 'variable', 'alias', or 'all' | [pydantic_settings/sources/providers/env.py:57]() |
| `env_nested_delimiter` | Delimiter for nested model field names | [pydantic_settings/sources/providers/env.py:58]() |
| `env_ignore_empty` | Whether to ignore empty strings (treating as unset) | [pydantic_settings/sources/providers/env.py:60]() |
| `env_parse_none_str` | String value to be treated as `None` | [pydantic_settings/sources/providers/env.py:61]() |
| `env_parse_enums` | Whether to parse strings into Enum members | [pydantic_settings/sources/providers/env.py:62]() |
| `env_file` | Path(s) to `.env` file(s) | [pydantic_settings/sources/providers/dotenv.py:53]() |

Sources: [pydantic_settings/sources/providers/env.py:52-64](), [pydantic_settings/sources/providers/dotenv.py:37-52]()

## Field Value Resolution Process

The resolution follows a specific algorithm to determine which environment variable maps to which Pydantic field.

**Field Value Resolution Algorithm**
```mermaid
flowchart TD
    get_field_value["get_field_value()"] --> _extract_field_info["_extract_field_info()"]
    _extract_field_info --> check_env_vars["Check env_vars mapping"]
    check_env_vars --> found{"Value found?"}
    
    found -->|Yes| prepare_field_value["prepare_field_value()"]
    found -->|No| explode_env_vars["explode_env_vars()"]
    
    prepare_field_value --> _field_is_complex["_field_is_complex()"]
    _field_is_complex --> complex{"Is complex type?"}
    
    complex -->|Yes| decode_complex_value["decode_complex_value()"]
    complex -->|No| return_simple["Return simple value"]
    
    explode_env_vars --> env_nested_delimiter{"env_nested_delimiter set?"}
    env_nested_delimiter -->|Yes| split_keys["Split on delimiter"]
    env_nested_delimiter -->|No| return_none["Return None"]
    
    decode_complex_value --> deep_update["deep_update() with exploded vars"]
    deep_update --> final_value["Final field value"]
```

### Complex Types and JSON Parsing
`EnvSettingsSource` detects complex types (models, lists, dicts) and attempts to parse the environment variable string as JSON [pydantic_settings/sources/providers/env.py:148-154](). If parsing fails and the field is not strictly complex, it may fall back to the raw string.

### Nested Variables with Delimiters
The `explode_env_vars` method allows populating nested models using flattened environment variables [pydantic_settings/sources/providers/env.py:144](). For example, with `env_nested_delimiter='__'`, an environment variable `DB__PORT=5432` can populate a `port` field inside a `db` sub-model.

Sources: [pydantic_settings/sources/providers/env.py:134-162](), [docs/index.md:63-65]()

## .env File Processing

`DotEnvSettingsSource` uses `python-dotenv` to read files.

### Multiple Files and Precedence
Multiple files can be provided as a list. Later files in the list override values from earlier files [pydantic_settings/sources/providers/dotenv.py:116](). However, values already present in the OS environment typically take precedence over `.env` files depending on the source order in `settings_customise_sources`.

### Encoding and Filtering
- **Encoding**: Defaults to `utf8` but can be configured via `env_file_encoding` [pydantic_settings/sources/providers/dotenv.py:85]().
- **Filtering**: The `dotenv_filtering` option [pydantic_settings/sources/providers/dotenv.py:124-141]() determines if variables not defined in the model are kept (if `extra='allow'`) or if only variables matching the `env_prefix` are processed.

Sources: [pydantic_settings/sources/providers/dotenv.py:88-120](), [pydantic_settings/sources/providers/dotenv.py:122-178]()

## Special Handling: Enums and None

- **Enums**: If `env_parse_enums` is `True`, the source attempts to match the environment string to Enum member names [pydantic_settings/sources/providers/env.py:135-137]().
- **None Values**: The `env_parse_none_str` configuration allows defining a specific string (e.g., `"null"` or `"None"`) that should be interpreted as a Python `None` object [pydantic_settings/sources/providers/env.py:94]().
- **Empty Values**: `env_ignore_empty` allows skipping environment variables that are set to an empty string, effectively letting the field fall back to its default value [tests/test_settings.py:118-128]().

Sources: [pydantic_settings/sources/providers/env.py:94](), [pydantic_settings/sources/providers/env.py:135-137](), [tests/test_settings.py:118-128]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_settings/exceptions.py](pydantic_settings/exceptions.py)
- [pydantic_settings/sources/providers/dotenv.py](pydantic_settings/sources/providers/dotenv.py)
- [pydantic_settings/sources/providers/json.py](pydantic_settings/sources/providers/json.py)
- [pydantic_settings/sources/providers/pyproject.py](pydantic_settings/sources/providers/pyproject.py)
- [pydantic_settings/sources/providers/secrets.py](pydantic_settings/sources/providers/secrets.py)
- [pydantic_settings/sources/providers/toml.py](pydantic_settings/sources/providers/toml.py)
- [pydantic_settings/sources/providers/yaml.py](pydantic_settings/sources/providers/yaml.py)
- [tests/test_source_json.py](tests/test_source_json.py)
- [tests/test_source_toml.py](tests/test_source_toml.py)
- [tests/test_source_yaml.py](tests/test_source_yaml.py)

</details>



This document covers the configuration file support in `pydantic-settings`, which allows loading settings from structured file formats including JSON, YAML, TOML, and `pyproject.toml`. These sources provide a convenient way to manage complex configuration data with nested structures and type validation.

For loading settings from environment variables and `.env` files, see [Environment Variables and .env Files](#3.1). For cloud-based secret management, see [Cloud Secret Managers](#3.3).

## Supported File Formats

`pydantic-settings` supports four primary configuration file formats through dedicated source classes:

| Format | Source Class | Configuration Key | Optional Dependency |
|--------|-------------|-------------------|-------------------|
| JSON | `JsonConfigSettingsSource` | `json_file` | None |
| YAML | `YamlConfigSettingsSource` | `yaml_file` | PyYAML |
| TOML | `TomlConfigSettingsSource` | `toml_file` | tomli (Python < 3.11) |
| pyproject.toml | `PyprojectTomlConfigSettingsSource` | N/A | tomli (Python < 3.11) |

**File Format Support Architecture**
```mermaid
graph TB
    subgraph "BaseSettings Integration"
        BS["BaseSettings"]
        SCD["SettingsConfigDict"]
        SOURCES["settings_customise_sources()"]
    end
    
    subgraph "File Source Classes"
        JSON["JsonConfigSettingsSource"]
        YAML["YamlConfigSettingsSource"] 
        TOML["TomlConfigSettingsSource"]
        PYPROJECT["PyprojectTomlConfigSettingsSource"]
    end
    
    subgraph "Base Infrastructure"
        CFMIXIN["ConfigFileSourceMixin"]
        INITSRC["InitSettingsSource"]
        PBS["PydanticBaseSettingsSource"]
    end
    
    subgraph "File System"
        JSONF["config.json"]
        YAMLF["config.yaml"]
        TOMLF["config.toml"] 
        PYPROJECTF["pyproject.toml"]
    end
    
    BS --> SCD
    BS --> SOURCES
    SOURCES --> JSON
    SOURCES --> YAML
    SOURCES --> TOML
    SOURCES --> PYPROJECT
    
    JSON --> CFMIXIN
    YAML --> CFMIXIN
    TOML --> CFMIXIN
    PYPROJECT --> CFMIXIN
    
    CFMIXIN --> INITSRC
    INITSRC --> PBS
    
    JSON --> JSONF
    YAML --> YAMLF
    TOML --> TOMLF
    PYPROJECT --> PYPROJECTF
```

Sources: [pydantic_settings/sources/providers/json.py:23-26](), [pydantic_settings/sources/providers/yaml.py:36-39](), [pydantic_settings/sources/providers/toml.py:48-51](), [pydantic_settings/sources/providers/pyproject.py:17-20]()

## Configuration Options

### JSON Configuration

JSON files are loaded using the standard `json` module. Configuration is specified via `SettingsConfigDict` or directly in the source constructor.

**JSON Source Implementation**
```mermaid
graph LR
    subgraph "JsonConfigSettingsSource"
        INIT["__init__()"]
        READ["_read_file()"]
        REPR["__repr__()"]
    end
    
    subgraph "Configuration"
        JSONFILE["json_file parameter"]
        MODELCONFIG["model_config.json_file"]
    end
    
    subgraph "File Processing"
        JSONLOAD["json.load()"]
        MULTIFILE["_read_files() call"]
    end
    
    INIT --> JSONFILE
    INIT --> MODELCONFIG
    READ --> JSONLOAD
    INIT --> MULTIFILE
```

Sources: [pydantic_settings/sources/providers/json.py:23-50](), [tests/test_source_json.py:32-63]()

### YAML Configuration

YAML support requires PyYAML and includes advanced path traversal for nested sections:

| Option | Purpose | Default |
|--------|---------|---------|
| `yaml_file` | File path(s) | `DEFAULT_PATH` |
| `yaml_file_encoding` | File encoding | `None` |
| `yaml_config_section` | Nested section key (supports dot notation) | `None` |
| `deep_merge` | Whether to merge nested dictionaries across files | `False` |

**YAML Source Processing Flow**
```mermaid
flowchart TD
    START["YamlConfigSettingsSource.__init__()"] --> IMPORT["import_yaml()"]
    IMPORT --> CHECK{"PyYAML installed?"}
    CHECK -->|No| ERROR["ImportError: install pydantic-settings[yaml]"]
    CHECK -->|Yes| READFILES["_read_files()"]
    READFILES --> LOAD["yaml.safe_load()"]
    LOAD --> SECTION{"yaml_config_section?"}
    SECTION -->|Yes| TRAVERSE["_traverse_nested_section()"]
    SECTION -->|No| COMPLETE["Complete YAML data"]
    TRAVERSE --> VALIDATE{"Section exists & is dict?"}
    VALIDATE -->|No| TYPEERR["TypeError or KeyError"]
    VALIDATE -->|Yes| COMPLETE
    COMPLETE --> SUPER["super().__init__()"]
```

Sources: [pydantic_settings/sources/providers/yaml.py:41-84](), [pydantic_settings/sources/providers/yaml.py:86-141](), [tests/test_source_yaml.py:215-230]()

### TOML Configuration

TOML support handles `toml_table_header` for extracting specific subsets of the TOML file.

**TOML Import Strategy**
```mermaid
graph TD
    IMPORT["import_toml()"] --> PYVERSION{"Python >= 3.11?"}
    PYVERSION -->|Yes| BUILTIN["import tomllib"]
    PYVERSION -->|No| EXTERNAL["import tomli"]
    EXTERNAL --> INSTALLED{"tomli available?"}
    INSTALLED -->|No| ERROR["ImportError: install pydantic-settings[toml]"]
    INSTALLED -->|Yes| TOMLI["Use tomli.load()"]
    BUILTIN --> TOMLLIB["Use tomllib.load()"]
    TOMLI --> BINARY["Read file in binary mode"]
    TOMLLIB --> BINARY
```

Sources: [pydantic_settings/sources/providers/toml.py:32-46](), [pydantic_settings/sources/providers/toml.py:75-80](), [tests/test_source_toml.py:189-214]()

### Pyproject.toml Configuration

`PyprojectTomlConfigSettingsSource` automatically searches for `pyproject.toml` and defaults to the `[tool.pydantic-settings]` table.

| Option | Purpose | Default |
|--------|---------|---------|
| `pyproject_toml_depth` | Parent directories to search | `0` |
| `pyproject_toml_table_header` | TOML table path | `('tool', 'pydantic-settings')` |

**Pyproject.toml Discovery Process**
```mermaid
flowchart TD
    START["PyprojectTomlConfigSettingsSource.__init__()"] --> PICK["_pick_pyproject_toml_file()"]
    PICK --> EXPLICIT{"Provided Path?"}
    EXPLICIT -->|Yes| RESOLVE["provided.resolve()"]
    EXPLICIT -->|No| SEARCH["Search from Path.cwd()"]
    SEARCH --> DEPTH{"depth reached?"}
    DEPTH -->|No| CHECKF{"File exists?"}
    CHECKF -->|Yes| RETURN["Return path"]
    CHECKF -->|No| UP["Move to parent.parent"]
    UP --> DEPTH
    RETURN --> LOAD["_read_files()"]
    LOAD --> EXTRACT["Extract table_header"]
```

Sources: [pydantic_settings/sources/providers/pyproject.py:17-37](), [pydantic_settings/sources/providers/pyproject.py:39-61]()

## Multiple File Support and Merging

All file-based sources inherit from `ConfigFileSourceMixin`, which provides the `_read_files` method for handling sequences of paths and optional deep merging.

```python
# Example of multiple file loading with deep merge
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        json_file=['base.json', 'override.json']
    )

    @classmethod
    def settings_customise_sources(cls, settings_cls, **kwargs):
        return (JsonConfigSettingsSource(settings_cls, deep_merge=True),)
```

**Multiple File Processing**
```mermaid
graph LR
    subgraph "ConfigFileSourceMixin._read_files()"
        LOOP["Iterate over paths"]
        READ["_read_file()"]
        MERGE{"deep_merge?"}
        UPDATE["dict.update()"]
        DEEP["deep_update()"]
    end
    
    PATHS["Sequence[Path]"] --> LOOP
    LOOP --> READ
    READ --> MERGE
    MERGE -->|No| UPDATE
    MERGE -->|Yes| DEEP
    UPDATE --> RESULT["Final Data Map"]
    DEEP --> RESULT
```

Sources: [pydantic_settings/sources/providers/json.py:42](), [pydantic_settings/sources/providers/yaml.py:61](), [pydantic_settings/sources/providers/toml.py:65](), [tests/test_source_json.py:113-143]()

## Integration Patterns

### Custom Source Order

Integration typically involves overriding `settings_customise_sources` to insert file sources at the desired priority level.

```python
class AppSettings(BaseSettings):
    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (
            init_settings,
            YamlConfigSettingsSource(settings_cls),
            env_settings,
        )
```

**Settings Source Integration**
```mermaid
graph TB
    subgraph "BaseSettings Resolution"
        BS["BaseSettings()"]
        CUSTOM["settings_customise_sources()"]
    end
    
    subgraph "Priority Stack (Highest to Lowest)"
        P1["1. Arguments (init_settings)"]
        P2["2. Config Files (YamlConfigSettingsSource)"]
        P3["3. Environment (env_settings)"]
    end
    
    BS --> CUSTOM
    CUSTOM --> P1
    CUSTOM --> P2
    CUSTOM --> P3
```

Sources: [tests/test_source_yaml.py:77-87](), [tests/test_source_toml.py:52-61](), [tests/test_source_json.py:49-58]()

---

# Page: Cloud Secret Managers

# Cloud Secret Managers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [pydantic_settings/sources/providers/aws.py](pydantic_settings/sources/providers/aws.py)
- [pydantic_settings/sources/providers/azure.py](pydantic_settings/sources/providers/azure.py)
- [pydantic_settings/sources/providers/gcp.py](pydantic_settings/sources/providers/gcp.py)
- [tests/test_source_aws_secrets_manager.py](tests/test_source_aws_secrets_manager.py)
- [tests/test_source_azure_key_vault.py](tests/test_source_azure_key_vault.py)
- [tests/test_source_gcp_secret_manager.py](tests/test_source_gcp_secret_manager.py)
- [tests/test_source_pyproject_toml.py](tests/test_source_pyproject_toml.py)

</details>



This document describes the integration of `pydantic-settings` with various cloud-based secret management services. The library provides built-in support for three major cloud secret management services: AWS Secrets Manager, Azure Key Vault, and Google Cloud Secret Manager. These integrations allow you to securely load sensitive configuration values from cloud platforms while keeping them out of your source code and environment variables.

For information about other settings sources like environment variables or configuration files, see [Environment Variables and .env Files](#3.1) and [Configuration Files](#3.2).

## Supported Cloud Secret Managers

`pydantic-settings` supports three popular cloud secret manager services through specialized settings source classes:

```mermaid
classDiagram
    class PydanticBaseSettingsSource {
        <<abstract>>
        +get_field_value()
        +prepare_field_value()
        +__call__()
    }
    
    class EnvSettingsSource {
        +_load_env_vars()
        +_field_env_vars()
        +explode_env_vars()
    }
    
    class AWSSecretsManagerSettingsSource {
        -_secret_id: str
        -_secretsmanager_client: SecretsManagerClient
        +_load_env_vars()
    }
    
    class GoogleSecretManagerSettingsSource {
        -_credentials: Credentials
        -_secret_client: SecretManagerServiceClient
        -_project_id: str
        +_load_env_vars()
    }
    
    class AzureKeyVaultSettingsSource {
        -_url: str
        -_credential: TokenCredential
        +_load_env_vars()
    }

    PydanticBaseSettingsSource <|-- EnvSettingsSource
    EnvSettingsSource <|-- AWSSecretsManagerSettingsSource
    EnvSettingsSource <|-- GoogleSecretManagerSettingsSource
    EnvSettingsSource <|-- AzureKeyVaultSettingsSource
```

**Cloud Secret Manager Settings Sources Class Hierarchy**

Sources:
- [pydantic_settings/sources/providers/aws.py:30-33]()
- [pydantic_settings/sources/providers/gcp.py:157-161]()
- [pydantic_settings/sources/providers/azure.py:106-109]()

## Installation Requirements

Each cloud secret manager integration requires additional dependencies. The library uses lazy imports to ensure these dependencies are only required if the specific source is used.

```mermaid
graph TD
    A["pydantic-settings"] --> B["Base Package"]
    A --> C["Optional Extras"]
    C --> D["[aws-secrets-manager]"]
    C --> E["[azure-key-vault]"]
    C --> F["[gcp-secret-manager]"]
    
    D --> G["boto3"]
    E --> I["azure-keyvault-secrets"]
    E --> J["azure-identity"]
    F --> K["google-cloud-secretmanager"]
    F --> L["google-auth"]
```

**Cloud Secret Manager Dependencies**

Sources:
- [pydantic_settings/sources/providers/aws.py:19-27]()
- [pydantic_settings/sources/providers/gcp.py:27-42]()
- [pydantic_settings/sources/providers/azure.py:26-38]()

You can install these dependencies using:

```bash
pip install pydantic-settings[aws-secrets-manager]
pip install pydantic-settings[azure-key-vault]
pip install pydantic-settings[gcp-secret-manager]
```

## AWS Secrets Manager Integration

AWS Secrets Manager allows you to store, distribute, and rotate sensitive information. The `AWSSecretsManagerSettingsSource` expects the secret to be stored as a JSON string in AWS.

### Implementation Details

The `AWSSecretsManagerSettingsSource` class:
- Extends `EnvSettingsSource` [pydantic_settings/sources/providers/aws.py:30]().
- Uses `boto3` to interact with the AWS API [pydantic_settings/sources/providers/aws.py:49]().
- Loads a single `SecretId` and parses its `SecretString` as JSON [pydantic_settings/sources/providers/aws.py:64-76]().
- Supports versioning via `version_id` [pydantic_settings/sources/providers/aws.py:45]().
- Defaults to a nested delimiter of `--` [pydantic_settings/sources/providers/aws.py:42]().

Sources:
- [pydantic_settings/sources/providers/aws.py:30-82]()
- [tests/test_source_aws_secrets_manager.py:67-90]()

## Azure Key Vault Integration

Azure Key Vault integration provides a mapping between Key Vault secrets and Pydantic model fields.

### Implementation Details

The `AzureKeyVaultSettingsSource` class:
- Utilizes `AzureKeyVaultMapping` to fetch secrets [pydantic_settings/sources/providers/azure.py:141-146]().
- Filters for enabled secrets only during discovery [pydantic_settings/sources/providers/azure.py:62]().
- Supports `snake_case_conversion` to map Vault names (e.g., `MySecret`) to Pythonic names (e.g., `my_secret`) [pydantic_settings/sources/providers/azure.py:65-72]().
- Allows translating dashes to underscores via `dash_to_underscore` [pydantic_settings/sources/providers/azure.py:153-154]().
- Uses `__` as a nested delimiter when `snake_case_conversion` is enabled, otherwise defaults to `--` [pydantic_settings/sources/providers/azure.py:132]().

Sources:
- [pydantic_settings/sources/providers/azure.py:41-160]()
- [tests/test_source_azure_key_vault.py:80-106]()

## Google Cloud Secret Manager Integration

Google Cloud Secret Manager integration allows loading secrets from a specific GCP project.

### Implementation Details

The `GoogleSecretManagerSettingsSource` class:
- Extends `EnvSettingsSource` [pydantic_settings/sources/providers/gcp.py:157]().
- Lazily resolves the `project_id` using `google.auth.default()` if not explicitly provided [pydantic_settings/sources/providers/gcp.py:204-209]().
- Can dynamically determine the `project_id` from a field populated by a higher-priority source using `project_id_field` [pydantic_settings/sources/providers/gcp.py:181-187]().
- Uses `GoogleSecretManagerMapping` to handle case-insensitive lookups and secret collisions [pydantic_settings/sources/providers/gcp.py:68-104]().
- Accesses the `latest` version of secrets by default [pydantic_settings/sources/providers/gcp.py:113]().

Sources:
- [pydantic_settings/sources/providers/gcp.py:54-219]()
- [tests/test_source_gcp_secret_manager.py:139-160]()

## Implementation Architecture

The following diagram bridges the high-level cloud services to the internal classes and methods that handle the data flow.

```mermaid
graph TD
    subgraph "BaseSettings Entry"
        BS["BaseSettings"] -- calls --> BCS["settings_customise_sources"]
    end

    subgraph "AWS Data Flow"
        AWS_S["AWSSecretsManagerSettingsSource"] -- "_load_env_vars()" --> AWS_C["SecretsManagerClient"]
        AWS_C -- "get_secret_value()" --> AWS_J["json.loads()"]
        AWS_J -- "parse_env_vars()" --> AWS_RES["Field Values"]
    end

    subgraph "Azure Data Flow"
        AZ_S["AzureKeyVaultSettingsSource"] -- "_load_env_vars()" --> AZ_M["AzureKeyVaultMapping"]
        AZ_M -- "list_properties_of_secrets()" --> AZ_DISC["Secret Discovery"]
        AZ_M -- "get_secret().value" --> AZ_RES["Field Values"]
    end

    subgraph "GCP Data Flow"
        GCP_S["GoogleSecretManagerSettingsSource"] -- "__call__()" --> GCP_M["GoogleSecretManagerMapping"]
        GCP_M -- "list_secrets()" --> GCP_MAP["_secret_name_map"]
        GCP_M -- "access_secret_version()" --> GCP_RES["Field Values"]
    end

    BCS --> AWS_S
    BCS --> AZ_S
    BCS --> GCP_S
```

**Cloud Secret Manager Integration Architecture**

Sources:
- [pydantic_settings/sources/providers/aws.py:63-76]()
- [pydantic_settings/sources/providers/azure.py:58-97]()
- [pydantic_settings/sources/providers/gcp.py:131-148]()

## Common Usage Patterns

### Nested Settings and Delimiters

Cloud secret managers often store secrets as flat key-value pairs or named entities. Pydantic-settings uses delimiters to reconstruct nested models.

| Source | Default Delimiter | Nested Mapping Example |
| :--- | :--- | :--- |
| **AWS** | `--` | `{"DB--USER": "admin"}` -> `db: {user: "admin"}` |
| **Azure** | `--` or `__` | `DB--USER` secret -> `db: {user: "admin"}` |
| **GCP** | `--` | `DB--USER` secret -> `db: {user: "admin"}` |

Sources:
- [pydantic_settings/sources/providers/aws.py:42]()
- [pydantic_settings/sources/providers/azure.py:132]()
- [pydantic_settings/sources/providers/gcp.py:192]()

### Customizing Source Priority

Cloud sources are typically injected via the `settings_customise_sources` method. This allows you to define whether cloud secrets override or are overridden by environment variables.

```python
class MySettings(BaseSettings):
    api_key: str

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (
            init_settings,
            env_settings,
            AWSSecretsManagerSettingsSource(settings_cls, secret_id='prod/api'),
            file_secret_settings,
        )
```

Sources:
- [tests/test_source_aws_secrets_manager.py:142-150]()
- [tests/test_source_azure_key_vault.py:121-133]()
- [tests/test_source_gcp_secret_manager.py:228-239]()

---

# Page: CLI Support

# CLI Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [pydantic_settings/main.py](pydantic_settings/main.py)
- [pydantic_settings/sources/providers/cli.py](pydantic_settings/sources/providers/cli.py)

</details>



The CLI Support system provides comprehensive command-line interface integration for `pydantic-settings`, allowing Pydantic models to be run as CLI applications with automatic argument parsing, validation, and help generation. This system transforms `BaseSettings` models into full-featured CLI tools with support for nested models, subcommands, positional arguments, and various argument types.

For information about the underlying settings sources architecture, see [Settings Sources](#3). For details about the `BaseSettings` class configuration, see [BaseSettings](#2.1).

## Core CLI Architecture

The CLI integration relies on the `CliSettingsSource` to bridge Pydantic model definitions with the standard library `argparse.ArgumentParser`.

```mermaid
graph TD
    subgraph "CLI Entry Points"
        CliApp["CliApp"]
        run_method["CliApp.run()"]
        run_subcommand["CliApp.run_subcommand()"]
    end
    
    subgraph "Settings Integration"
        BaseSettings["BaseSettings"]
        SettingsConfigDict["SettingsConfigDict"]
        cli_parse_args["cli_parse_args"]
    end
    
    subgraph "CLI Source System"
        CliSettingsSource["CliSettingsSource"]
        ArgumentParser["argparse.ArgumentParser"]
        parsed_args["Parsed Arguments"]
    end
    
    subgraph "CLI Annotations"
        CliPositionalArg["_CliPositionalArg"]
        CliSubCommand["_CliSubCommand"]
        CliImplicitFlag["_CliImplicitFlag"]
        CliExplicitFlag["_CliExplicitFlag"]
        CliUnknownArgs["_CliUnknownArgs"]
        CliMutuallyExclusiveGroup["CliMutuallyExclusiveGroup"]
    end
    
    run_method --> BaseSettings
    BaseSettings --> SettingsConfigDict
    SettingsConfigDict --> cli_parse_args
    BaseSettings --> CliSettingsSource
    CliSettingsSource --> ArgumentParser
    ArgumentParser --> parsed_args
    
    CliPositionalArg --> CliSettingsSource
    CliSubCommand --> CliSettingsSource
    CliImplicitFlag --> CliSettingsSource
    CliExplicitFlag --> CliSettingsSource
    
    run_subcommand --> CliSubCommand
```

**Sources:** [pydantic_settings/main.py:517-672](), [pydantic_settings/sources/providers/cli.py:51-62]()

## CliApp - CLI Application Runner

The `CliApp` class serves as the primary entry point for running Pydantic models as CLI applications. It provides static methods for executing models with CLI argument parsing and command execution.

### Key CliApp Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `run()` | Execute a model as CLI application | `model_cls`, `cli_args`, `cli_settings_source`, `cli_exit_on_error` |
| `run_subcommand()` | Execute a model's subcommand | `model`, `cli_exit_on_error`, `cli_cmd_method_name` |

The `run()` method automatically wraps non-`BaseSettings` models with a dynamically created `BaseSettings` subclass and handles both synchronous and asynchronous command methods [pydantic_settings/main.py:543-586]().

For details, see [CliApp](#4.1).

**Sources:** [pydantic_settings/main.py:517-687]()

## CLI Configuration Options

The CLI system is configured through `SettingsConfigDict` with extensive CLI-specific options:

### Core CLI Settings

| Setting | Type | Default | Purpose |
|---------|------|---------|---------|
| `cli_prog_name` | `str \| None` | `None` | Program name for help text [pydantic_settings/main.py:62]() |
| `cli_parse_args` | `bool \| list[str] \| tuple[str, ...] \| None` | `None` | CLI arguments to parse [pydantic_settings/main.py:63]() |
| `cli_exit_on_error` | `bool` | `True` | Exit on parsing errors [pydantic_settings/main.py:70]() |
| `cli_enforce_required` | `bool` | `False` | Enforce required fields at CLI [pydantic_settings/main.py:67]() |
| `cli_implicit_flags` | `bool \| Literal['dual', 'toggle'] \| None` | `None` | Auto-convert bool fields to flags [pydantic_settings/main.py:73]() |

### CLI Formatting and Display

| Setting | Type | Default | Purpose |
|---------|------|---------|---------|
| `cli_hide_none_type` | `bool` | `False` | Hide `None` in help text [pydantic_settings/main.py:65]() |
| `cli_avoid_json` | `bool` | `False` | Avoid JSON in help text [pydantic_settings/main.py:66]() |
| `cli_use_class_docs_for_groups` | `bool` | `False` | Use class docstrings for group help [pydantic_settings/main.py:68]() |
| `cli_kebab_case` | `bool \| Literal['all', 'no_enums'] \| None` | `None` | Use kebab-case for arguments [pydantic_settings/main.py:75]() |

**Sources:** [pydantic_settings/main.py:49-82]()

## CLI Argument Types and Annotations

The CLI system supports specialized annotations for different argument types defined in `pydantic_settings.sources.types`.

### CLI Argument Type Hierarchy

```mermaid
graph TB
    subgraph "Positional Arguments"
        CliPositionalArg["CliPositionalArg[T]"]
        positional_single["Single Value"]
        positional_list["CliPositionalArg[list[T]]"]
    end
    
    subgraph "Optional Arguments"
        CliImplicitFlag["CliImplicitFlag[bool]"]
        CliExplicitFlag["CliExplicitFlag[bool]"]
        standard_arg["Standard Arguments"]
    end
    
    subgraph "Subcommands"
        CliSubCommand["CliSubCommand[T]"]
        subcommand_union["CliSubCommand[Union[A, B, C]]"]
        nested_subcommands["Nested Subcommands"]
    end
    
    subgraph "Special Annotations"
        CliSuppress["CliSuppress[T]"]
        CliMutuallyExclusiveGroup["CliMutuallyExclusiveGroup"]
        CliUnknownArgs["CliUnknownArgs"]
    end
    
    CliPositionalArg --> positional_single
    CliPositionalArg --> positional_list
    
    CliSubCommand --> subcommand_union
    CliSubCommand --> nested_subcommands
    
    CliMutuallyExclusiveGroup --> CliExplicitFlag
    CliMutuallyExclusiveGroup --> CliImplicitFlag
```

### CLI Annotation Behaviors

| Annotation | Behavior | Source Type |
|------------|----------|-------------|
| `CliPositionalArg[T]` | Creates positional argument | `_CliPositionalArg` [pydantic_settings/sources/types.py:101]() |
| `CliSubCommand[T]` | Creates subcommand | `_CliSubCommand` [pydantic_settings/sources/types.py:129]() |
| `CliImplicitFlag[bool]` | Auto flag (--flag/--no-flag) | `_CliImplicitFlag` [pydantic_settings/sources/types.py:66]() |
| `CliExplicitFlag[bool]` | Explicit bool flag | `_CliExplicitFlag` [pydantic_settings/sources/types.py:76]() |
| `CliUnknownArgs` | Capture extra arguments | `_CliUnknownArgs` [pydantic_settings/sources/types.py:139]() |

For details, see [CLI Argument Types](#4.2).

**Sources:** [pydantic_settings/sources/types.py:44-142](), [pydantic_settings/sources/providers/cli.py:51-62]()

## BaseSettings CLI Integration

`BaseSettings` automatically integrates CLI parsing when CLI-related configuration is provided. The `CliSettingsSource` is instantiated during the settings loading process if `cli_parse_args` is set [pydantic_settings/main.py:249-278]().

### CLI Integration Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant BS as "BaseSettings"
    participant CSS as "CliSettingsSource"
    participant AP as "ArgumentParser"
    participant Val as "Validator"
    
    App->>BS: "__init__(cli_parse_args=True)"
    BS->>BS: "_settings_build_values()"
    BS->>CSS: "CliSettingsSource(model, ...)"
    CSS->>AP: "Configure ArgumentParser"
    
    Note over CSS,AP: Add arguments based on model fields
    
    CSS->>AP: "parse_args()"
    AP->>CSS: "Parsed Namespace"
    CSS->>BS: "Field values dict"
    BS->>Val: "Validate with Pydantic"
    Val->>BS: "Validated model instance"
    BS->>App: "Configured settings"
```

### CLI Source Priority

CLI arguments are processed as a high-priority settings source. In the default source priority, `CliSettingsSource` values can override environment variables and configuration files [pydantic_settings/main.py:249-278]().

**Sources:** [pydantic_settings/main.py:249-278](), [pydantic_settings/sources/providers/cli.py:79-88]()

## Advanced CLI Features

### Subcommand Support

The CLI system supports complex nested subcommand structures via `CliSubCommand`. The system uses `get_subcommand` to resolve which subcommand was invoked [pydantic_settings/sources/providers/cli.py:41]().

### Command Method Execution

Models can define `cli_cmd()` methods that are automatically executed by `CliApp.run()`. The system supports both synchronous and asynchronous command methods with automatic event loop handling for `async def cli_cmd()` [pydantic_settings/main.py:543-586]().

### Mutually Exclusive Groups

The `CliMutuallyExclusiveGroup` base class creates argument groups where only one argument can be specified [pydantic_settings/sources/providers/cli.py:90-91]().

**Sources:** [pydantic_settings/main.py:543-586](), [pydantic_settings/sources/providers/cli.py:90-91]()

---

# Page: CliApp

# CliApp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [pydantic_settings/main.py](pydantic_settings/main.py)
- [tests/test_source_cli.py](tests/test_source_cli.py)

</details>



## Purpose and Scope

The `CliApp` class is a utility for running Pydantic models as Command Line Interface (CLI) applications. It provides a way to transform `BaseSettings`, `BaseModel`, or Pydantic dataclasses into fully functional CLI applications with command-line argument parsing, subcommand support, and asynchronous command execution. This page covers the functionality, usage, and integration points of the `CliApp` class. For information about CLI-specific argument types, see [CLI Argument Types](4.2).

## Architecture

The `CliApp` class serves as a bridge between Pydantic models and command-line interfaces, making it easy to create CLI applications with strong type validation and rich configuration options.

### System Architecture

```mermaid
graph TD
    subgraph "CliApp_System"
        [CliApp] -->|runs| [PydanticModel]
        [CliApp] -->|uses| [CliSettingsSource]
        [CliApp] -->|handles| [CommandExecution]
        [CommandExecution] -->|sync| [SyncCommand]
        [CommandExecution] -->|async| [AsyncCommand]
        [CliApp] -->|works_with| [Subcommands]
    end
    
    [PydanticModel] -->|can_be| [BaseSettings]
    [PydanticModel] -->|can_be| [BaseModel]
    [PydanticModel] -->|can_be| [PydanticDataclass]
    
    [CliSettingsSource] -->|parses| [CLI_Arguments]
    [Subcommands] -->|retrieves| [get_subcommand]
```

Sources: [pydantic_settings/main.py:465-516](), [pydantic_settings/sources/__init__.py:41-41]()

### Integration with CLI System

```mermaid
graph TD
    subgraph "CLI_Execution_Flow"
        [CliApp.run] -->|creates_or_uses| [ModelInstance]
        [ModelInstance] -->|executes| [cli_cmd_Method]
        [CliApp] -->|handles| [ArgumentParsing]
        [ArgumentParsing] -->|uses| [CliSettingsSource]
        [CliApp] -->|supports| [CliApp.run_subcommand]
    end
    
    subgraph "CLI_Argument_Types"
        [CliPositionalArg]
        [CliSubCommand]
        [CliExplicitFlag]
        [CliImplicitFlag]
        [CliUnknownArgs]
        [CliSuppress]
        [CliMutuallyExclusiveGroup]
    end
    
    [ArgumentParsing] -->|works_with| [CliArgumentTypes]
    [CliArgumentTypes] --> [CliPositionalArg]
    [CliArgumentTypes] --> [CliSubCommand]
    [CliArgumentTypes] --> [CliExplicitFlag]
    [CliArgumentTypes] --> [CliImplicitFlag]
    [CliArgumentTypes] --> [CliUnknownArgs]
    [CliArgumentTypes] --> [CliSuppress]
    [CliArgumentTypes] --> [CliMutuallyExclusiveGroup]
    
    [CliApp.run_subcommand] -->|retrieves| [get_subcommand]
```

Sources: [pydantic_settings/main.py:465-516](), [pydantic_settings/sources/__init__.py:24-57]()

## Key Features

### Model Execution as CLI Application

The `CliApp` class enables execution of Pydantic models as CLI applications through its `run` method [pydantic_settings/main.py:517-517](). The class looks for a `cli_cmd` method (configurable via `cli_cmd_method_name`) in the model class, which serves as the entry point for the CLI application [pydantic_settings/main.py:531-532]().

```mermaid
sequenceDiagram
    participant User
    participant CliApp
    participant Model
    participant CliSettingsSource
    
    User->>CliApp: run(Model, cli_args=[...])
    CliApp->>CliSettingsSource: Parse CLI arguments
    CliSettingsSource-->>CliApp: Parsed arguments
    CliApp->>Model: Create instance with parsed arguments
    CliApp->>Model: Execute cli_cmd method
    Model-->>CliApp: Command result
    CliApp-->>User: Model instance
```

Sources: [pydantic_settings/main.py:517-587]()

### Asynchronous Command Execution

The `CliApp` class handles both synchronous and asynchronous command execution in the `_run_cli_cmd` helper [pydantic_settings/main.py:471-471](). For asynchronous commands, it provides special handling depending on whether an event loop is already running [pydantic_settings/main.py:494-510]().

```mermaid
flowchart TD
    [Start] --> [Check_if_command_exists]
    [Check_if_command_exists] -->|No| [ReturnModel]
    [Check_if_command_exists] -->|Yes| [IsAsync]
    
    [IsAsync] -->|No| [CallDirectly]
    [IsAsync] -->|Yes| [CheckEventLoop]
    
    [CheckEventLoop] -->|Running| [ThreadExecution]
    [CheckEventLoop] -->|Not_running| [DirectAsync]
    
    [ThreadExecution] --> [ReturnModel]
    [DirectAsync] --> [ReturnModel]
    [CallDirectly] --> [ReturnModel]
```

Sources: [pydantic_settings/main.py:471-515]()

### Subcommand Support

The `CliApp` class provides support for CLI subcommands through the `run_subcommand` method [pydantic_settings/main.py:589-589](), which works in conjunction with the `get_subcommand` function to identify and execute the appropriate subcommand [pydantic_settings/main.py:609-610]().

```mermaid
sequenceDiagram
    participant User
    participant CliApp
    participant Model
    participant SubcommandFinder as "get_subcommand()"
    
    User->>CliApp: run_subcommand(model)
    CliApp->>SubcommandFinder: get_subcommand(model, is_required=true)
    SubcommandFinder-->>CliApp: Subcommand model
    CliApp->>CliApp: _run_cli_cmd(subcommand)
    CliApp-->>User: Executed subcommand model
```

Sources: [pydantic_settings/main.py:589-612](), [pydantic_settings/sources/__init__.py:41-41]()

## Implementation Details

### Model Type Normalization

`CliApp.run` handles different types of Pydantic models by wrapping them in a temporary `CliAppBaseSettings` class if they do not already inherit from `BaseSettings` [pydantic_settings/main.py:568-582]().

| Model Type | Handling |
|------------|----------|
| `BaseSettings` | Used directly; CLI parsing configuration is read from its `model_config` [pydantic_settings/main.py:557-562](). |
| `BaseModel` | Wrapped in `CliAppBaseSettings` which inherits from `BaseSettings` and the provided `BaseModel` [pydantic_settings/main.py:573-577](). |
| Pydantic dataclass | Wrapped in `CliAppBaseSettings` which inherits from `BaseSettings` and the dataclass [pydantic_settings/main.py:573-577](). |

Sources: [pydantic_settings/main.py:568-582]()

### Configuration Parameters

The `CliApp.run` method accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_cls` | `type[T]` | The Pydantic model or dataclass to run [pydantic_settings/main.py:518](). |
| `cli_args` | `list[str] \| Namespace \| Mapping[str, Any] \| None` | Arguments to parse. If `None`, uses `sys.argv[1:]` [pydantic_settings/main.py:519-523](). |
| `cli_settings_source` | `CliSettingsSource \| None` | Custom source instance for parsing [pydantic_settings/main.py:524-526](). |
| `cli_exit_on_error` | `bool` | Whether to exit the process on parsing/validation errors [pydantic_settings/main.py:527-530](). |
| `cli_cmd_method_name` | `str` | Name of the method to execute (default: `"cli_cmd"`) [pydantic_settings/main.py:531-532](). |
| `model_init_data` | `Mapping[str, Any] \| None` | Additional data passed to the model constructor [pydantic_settings/main.py:533-535](). |

Sources: [pydantic_settings/main.py:517-536]()

### Async Loop Handling

When executing an `async` command method, `CliApp` checks for an existing loop:
- If no loop is running, it uses `asyncio.run(coro)` [pydantic_settings/main.py:507-508]().
- If a loop is already running (e.g., in a Jupyter notebook or another async framework), it executes the coroutine in a new thread using `threading.Thread` and a private event loop to avoid blocking the current loop [pydantic_settings/main.py:495-505]().

Sources: [pydantic_settings/main.py:494-510]()

## Integration with Other Components

`CliApp` is the high-level entry point that orchestrates several lower-level components:

```mermaid
classDiagram
    class CliApp {
        +run(model_cls, cli_args) static
        +run_subcommand(model) static
        -_run_cli_cmd(model) static
    }
    
    class BaseSettings {
        +model_config: SettingsConfigDict
        +settings_customise_sources()
    }
    
    class CliSettingsSource {
        +get_subcommand(model)
        +__call__()
    }
    
    CliApp ..> BaseSettings : instantiates
    CliApp ..> CliSettingsSource : utilizes
    BaseSettings ..> CliSettingsSource : registers in sources
```

Sources: [pydantic_settings/main.py:132-132](), [pydantic_settings/main.py:465-465](), [pydantic_settings/sources/__init__.py:24-24]()

---

# Page: CLI Argument Types

# CLI Argument Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_settings/sources/__init__.py](pydantic_settings/sources/__init__.py)
- [pydantic_settings/sources/providers/cli.py](pydantic_settings/sources/providers/cli.py)
- [pydantic_settings/sources/types.py](pydantic_settings/sources/types.py)
- [tests/test_source_cli.py](tests/test_source_cli.py)

</details>



This document covers the specialized type annotations used in `pydantic-settings` to define different types of command-line interface arguments. These annotations control how Pydantic model fields are converted into CLI arguments when using the CLI integration features.

For information about the broader CLI integration system, see [CliApp](#4.1). For details about the internal settings source architecture, see [Settings Source Hierarchy](#5.1).

## Overview

The `pydantic-settings` library provides several specialized type annotations that allow fine-grained control over how model fields are exposed as command-line arguments. These annotations leverage Python's `typing.Annotated` to attach metadata that instructs the `CliSettingsSource` [pydantic_settings/sources/providers/cli.py:20]() on how to configure the underlying `argparse` parser.

## CLI Argument Type Annotations

### CliPositionalArg

The `CliPositionalArg[T]` annotation converts a field into a positional command-line argument. Unlike optional arguments that use flags (e.g., `--flag value`), positional arguments are specified by position without a flag prefix.

```python
class MySettings(BaseSettings):
    input_file: CliPositionalArg[str]
    output_file: CliPositionalArg[str]
    
# Usage: python script.py input.txt output.txt
```

Positional arguments support variadic forms using list types:
```python
class MySettings(BaseSettings):
    files: CliPositionalArg[list[str]]  # Accepts multiple positional args
```

**Key Characteristics:**
- Converted to `argparse` positional arguments without flag prefixes.
- Required by default unless a default value is provided.
- Support variadic collection types (list, set) for multiple values via `nargs` [pydantic_settings/sources/providers/cli.py:842-849]().
- Cannot have multiple aliases - generates validation error if attempted.

Sources: [pydantic_settings/sources/types.py:61-62](), [pydantic_settings/sources/providers/cli.py:58](), [tests/test_source_cli.py:1325-1362]()

### CliSubCommand  

The `CliSubCommand[T]` annotation enables nested command structures where `T` must be a Pydantic model or dataclass representing the subcommand's arguments.

```python
class InitCommand(BaseModel):
    directory: CliPositionalArg[str]
    bare: bool = False

class CloneCommand(BaseModel): 
    repository: CliPositionalArg[str]
    directory: CliPositionalArg[str]
    
class GitSettings(BaseSettings):
    init: CliSubCommand[InitCommand]
    clone: CliSubCommand[CloneCommand]

# Usage: python git.py init --bare /path/to/repo
# Usage: python git.py clone https://github.com/user/repo.git /local/path
```

Subcommands support Union types for multiple command variants:
```python
class Settings(BaseSettings):
    command: CliSubCommand[Union[InitCommand, CloneCommand]]
```

**Key Characteristics:**
- Creates `argparse` subparsers for nested command structures via `_add_parser_submodels` [pydantic_settings/sources/providers/cli.py:898-974]().
- Must be typed with `BaseModel` or pydantic dataclass types.
- Cannot have default values - generates validation error if attempted.
- Cannot have multiple aliases - generates validation error if attempted.
- Mutually exclusive with variadic positional arguments.

Sources: [pydantic_settings/sources/types.py:57-58](), [pydantic_settings/sources/providers/cli.py:59](), [tests/test_source_cli.py:1020-1213]()

### Boolean Flag Types

#### CliImplicitFlag / CliToggleFlag / CliDualFlag

These annotations create boolean flags that don't require explicit values. The presence of the flag sets it to `True`.

- **CliImplicitFlag**: The base for implicit boolean flags.
- **CliToggleFlag**: Creates a flag and its negation (e.g., `--flag` and `--no-flag`) using `BooleanOptionalAction` [pydantic_settings/sources/providers/cli.py:14]().
- **CliDualFlag**: Similar to toggle flags, allowing both positive and negative flag variants.

```python
class Settings(BaseSettings):
    verbose: CliToggleFlag[bool] = False
    
# Usage: python script.py --verbose      # verbose=True
# Usage: python script.py --no-verbose  # verbose=False
```

#### CliExplicitFlag

The `CliExplicitFlag[bool]` annotation creates boolean flags that require explicit `true`/`false` values.

```python
class Settings(BaseSettings):
    debug: CliExplicitFlag[bool] = False
    
# Usage: python script.py --debug=true
# Usage: python script.py --debug false
```

**Key Characteristics:**
- Both must be annotated with `bool` type only.
- `CliToggleFlag` uses `argparse.BooleanOptionalAction` [pydantic_settings/sources/providers/cli.py:864-866]().
- Global `cli_implicit_flags` setting in `SettingsConfigDict` affects default behavior for all boolean fields.

Sources: [pydantic_settings/sources/types.py:65-75](), [pydantic_settings/sources/providers/cli.py:55-60](), [tests/test_source_cli.py:1521-1555]()

### CliMutuallyExclusiveGroup

The `CliMutuallyExclusiveGroup` is a base class used to create groups of arguments where only one can be specified at a time.

```python
class SizeOptions(CliMutuallyExclusiveGroup):
    width: int | None = None
    height: int | None = None
    area: int | None = None

class Settings(BaseSettings):
    size: SizeOptions
    
# Usage: python script.py --size.width=100     # OK
# Usage: python script.py --size.width=100 --size.height=200  # ERROR
```

**Key Characteristics:**
- Inherits from `BaseModel` [pydantic_settings/sources/providers/cli.py:90]().
- All fields must be `Optional`.
- Creates `argparse` mutually exclusive groups via `add_mutually_exclusive_group()` [pydantic_settings/sources/providers/cli.py:785-787]().

Sources: [pydantic_settings/sources/providers/cli.py:90-91](), [tests/test_source_cli.py:2238-2373]()

### CliSuppress

The `CliSuppress[T]` annotation hides fields from CLI argument generation while preserving them in the model.

```python
class Settings(BaseSettings):
    visible_arg: str
    hidden_arg: CliSuppress[str] = "default_value"
```

Alternative syntax using the `CLI_SUPPRESS` constant:
```python
class Settings(BaseSettings):
    hidden_arg: str = Field(default="value", description=CLI_SUPPRESS)
```

**Key Characteristics:**
- Uses `argparse.SUPPRESS` constant internally [pydantic_settings/sources/providers/cli.py:12]().
- Fields remain part of the model but don't generate CLI arguments.

Sources: [pydantic_settings/sources/providers/cli.py:14-22](), [tests/test_source_cli.py:2193-2236]()

### CliUnknownArgs

The `CliUnknownArgs` annotation captures unknown command-line arguments that don't match any defined fields.

```python
class Settings(BaseSettings):
    known_arg: str = "default"
    unknown_args: CliUnknownArgs
    
# Usage: python script.py --known_arg=value --unknown-flag unknown_pos_arg
# Result: unknown_args = ["--unknown-flag", "unknown_pos_arg"]
```

**Key Characteristics:**
- Must be typed as `list[str]`.
- Requires `cli_ignore_unknown_args=True` in model configuration.
- Uses `argparse.ArgumentParser.parse_known_args()` internally [pydantic_settings/sources/providers/cli.py:557]().

Sources: [pydantic_settings/sources/types.py:81-82](), [pydantic_settings/sources/providers/cli.py:61](), [tests/test_source_cli.py:1769-1793]()

## CLI Argument Type Architecture

The following diagram shows how CLI argument type annotations relate to the core components:

**CLI Entity Mapping**
```mermaid
graph TB
    subgraph "Type Annotations (Code Entity Space)"
        CPA["CliPositionalArg[T]"]
        CSC["CliSubCommand[T]"]
        CIF["CliImplicitFlag[bool]"]
        CEF["CliExplicitFlag[bool]"]
        CS["CliSuppress[T]"]
        CUA["CliUnknownArgs"]
        CMEG["CliMutuallyExclusiveGroup"]
    end
    
    subgraph "Internal Marker Types (Natural Language Space)"
        _CPA["_CliPositionalArg"]
        _CSC["_CliSubCommand"] 
        _CIF["_CliImplicitFlag"]
        _CEF["_CliExplicitFlag"]
        _CUA["_CliUnknownArgs"]
        SUPPRESS["CLI_SUPPRESS"]
    end
    
    subgraph "Processing Components"
        CSS["CliSettingsSource"]
        PARSER["_CliInternalArgParser"]
        ARGPARSE["argparse.ArgumentParser"]
    end
    
    CPA --> _CPA
    CSC --> _CSC
    CIF --> _CIF  
    CEF --> _CEF
    CS --> SUPPRESS
    CUA --> _CUA
    CMEG --> CSS
    
    _CPA --> CSS
    _CSC --> CSS
    _CIF --> CSS
    _CEF --> CSS
    SUPPRESS --> CSS
    _CUA --> CSS
    
    CSS --> PARSER
    PARSER --> ARGPARSE
```

Sources: [pydantic_settings/sources/types.py:57-82](), [pydantic_settings/sources/providers/cli.py:55-61](), [pydantic_settings/sources/providers/cli.py:79-88]()

## Argument Processing Flow

The following diagram illustrates how CLI arguments are processed from type annotations to final parsed values:

**CLI Data Flow**
```mermaid
graph TB
    subgraph "Model Definition"
        MODEL["BaseSettings Model"]
        FIELDS["Model Fields with CLI Annotations"]
    end
    
    subgraph "CLI Source Processing" 
        CSS["CliSettingsSource"]
        PARSE_ENV["parse_env_vars()"]
        GET_FIELDS["_get_model_fields()"]
    end
    
    subgraph "Parser Configuration"
        ADDARGS["_add_parser_args()"]
        SUBPARSERS["add_subparsers()"]
        ARGGROUPS["add_argument_group()"]
    end
    
    subgraph "Argument Types"
        POS["Positional Args"]
        SUB["Subcommands"]  
        OPT["Optional Args"]
        FLAGS["Boolean Flags"]
    end
    
    subgraph "argparse Integration"
        PARSER["_CliInternalArgParser"]
        PARSE["parse_args()"]
        NAMESPACE["argparse.Namespace"]
    end
    
    MODEL --> CSS
    FIELDS --> GET_FIELDS
    GET_FIELDS --> CSS
    
    CSS --> ADDARGS
    ADDARGS --> SUBPARSERS
    ADDARGS --> ARGGROUPS
    
    ADDARGS --> POS
    ADDARGS --> SUB
    ADDARGS --> OPT  
    ADDARGS --> FLAGS
    
    POS --> PARSER
    SUB --> PARSER
    OPT --> PARSER
    FLAGS --> PARSER
    
    PARSER --> PARSE
    PARSE --> NAMESPACE
    NAMESPACE --> CSS
```

Sources: [pydantic_settings/sources/providers/cli.py:536-579](), [pydantic_settings/sources/providers/cli.py:726-829](), [pydantic_settings/sources/providers/cli.py:71-72]()

## Integration with argparse

Each CLI argument type annotation maps to specific `argparse` constructs and configurations:

| CLI Annotation | argparse Mapping | Key Properties |
|----------------|------------------|----------------|
| `CliPositionalArg[T]` | Positional argument | No flag prefix, position-based |
| `CliPositionalArg[list[T]]` | `nargs` ('+', '*', or N) | Variadic positional |  
| `CliSubCommand[T]` | `add_subparsers()` | Nested command structure |
| `CliToggleFlag[bool]` | `BooleanOptionalAction` | `--flag/--no-flag` syntax |
| `CliExplicitFlag[bool]` | Standard argument | Requires `true/false` values |
| `CliMutuallyExclusiveGroup` | `add_mutually_exclusive_group()` | Exclusive argument groups |
| `CliSuppress[T]` | `argparse.SUPPRESS` | Hidden from CLI |
| `CliUnknownArgs` | `parse_known_args()` | Captures unrecognized args |

The `CliSettingsSource` class orchestrates this mapping through methods like `_convert_positional_arg()` [pydantic_settings/sources/providers/cli.py:836-869]() and `_convert_bool_flag()` [pydantic_settings/sources/providers/cli.py:851-869]().

Sources: [pydantic_settings/sources/providers/cli.py:836-869](), [pydantic_settings/sources/providers/cli.py:898-974](), [pydantic_settings/sources/providers/cli.py:785-787]()

---

# Page: Internal Architecture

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

# Page: Settings Source Hierarchy

# Settings Source Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_settings/exceptions.py](pydantic_settings/exceptions.py)
- [pydantic_settings/sources/__init__.py](pydantic_settings/sources/__init__.py)
- [pydantic_settings/sources/base.py](pydantic_settings/sources/base.py)
- [pydantic_settings/sources/providers/__init__.py](pydantic_settings/sources/providers/__init__.py)
- [pydantic_settings/sources/providers/dotenv.py](pydantic_settings/sources/providers/dotenv.py)
- [pydantic_settings/sources/providers/pyproject.py](pydantic_settings/sources/providers/pyproject.py)
- [pydantic_settings/sources/providers/secrets.py](pydantic_settings/sources/providers/secrets.py)
- [pydantic_settings/sources/types.py](pydantic_settings/sources/types.py)

</details>



This document describes the abstract base classes and inheritance hierarchy that defines the settings source system in `pydantic-settings`. It covers the core architectural patterns used to implement different types of configuration sources and how they integrate into the settings loading process.

For information about how sources are loaded and merged, see [Settings Loading Process](5.2). For details about specific source implementations, see [Settings Sources](3).

## Abstract Base Class Architecture

The settings source system is built on a hierarchical architecture of abstract base classes that define common interfaces and behaviors. All settings sources inherit from `PydanticBaseSettingsSource`, with specialized intermediate base classes providing functionality for specific source categories.

### Core Base Class Hierarchy

```mermaid
classDiagram
    class PydanticBaseSettingsSource {
        <<abstract>>
        +settings_cls: type[BaseSettings]
        +config: SettingsConfigDict
        +_current_state: dict
        +_settings_sources_data: dict
        +get_field_value(field, field_name)* tuple[Any, str, bool]
        +field_is_complex(field) bool
        +prepare_field_value(field_name, field, value, value_is_complex) Any
        +decode_complex_value(field_name, field, value) Any
        +__call__()* dict[str, Any]
    }

    class ConfigFileSourceMixin {
        <<abstract>>
        +_read_files(files) dict[str, Any]
        +_read_file(path)* dict[str, Any]
    }

    class PydanticBaseEnvSettingsSource {
        <<abstract>>
        +case_sensitive: bool
        +env_prefix: str
        +env_ignore_empty: bool
        +env_parse_none_str: str
        +env_parse_enums: bool
        +_apply_case_sensitive(value) str
        +_extract_field_info(field, field_name) list[tuple]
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

    PydanticBaseSettingsSource <|-- PydanticBaseEnvSettingsSource
    PydanticBaseSettingsSource <|-- DefaultSettingsSource
    PydanticBaseSettingsSource <|-- InitSettingsSource
    PydanticBaseSettingsSource <|-- ConfigFileSourceMixin
```

**Sources**: [pydantic_settings/sources/base.py:106-109](), [pydantic_settings/sources/base.py:236-238](), [pydantic_settings/sources/base.py:277-279](), [pydantic_settings/sources/base.py:321-323](), [pydantic_settings/sources/base.py:534-536]()

### Concrete Source Implementation Hierarchy

```mermaid
graph TD
    PBSS["PydanticBaseSettingsSource"] --> PBESS["PydanticBaseEnvSettingsSource"]
    PBSS --> CSS["CliSettingsSource"]
    PBSS --> AWS["AWSSecretsManagerSettingsSource"]
    PBSS --> Azure["AzureKeyVaultSettingsSource"]
    PBSS --> GCP["GoogleSecretManagerSettingsSource"]
    
    PBESS --> ESS["EnvSettingsSource"]
    PBESS --> DESS["DotEnvSettingsSource"]
    PBESS --> SSS["SecretsSettingsSource"]
    
    PBSS --> CFSM["ConfigFileSourceMixin"]
    CFSM --> JCSS["JsonConfigSettingsSource"]
    CFSM --> YCSS["YamlConfigSettingsSource"]
    CFSM --> TCSS["TomlConfigSettingsSource"]
    TCSS --> PTCSS["PyprojectTomlConfigSettingsSource"]
```

**Sources**: [pydantic_settings/sources/__init__.py:3-34](), [pydantic_settings/sources/providers/dotenv.py:32-32](), [pydantic_settings/sources/providers/secrets.py:27-27](), [pydantic_settings/sources/providers/pyproject.py:17-17]()

## Core Abstract Interface

### PydanticBaseSettingsSource

The `PydanticBaseSettingsSource` class serves as the foundational abstract base class for all settings sources [pydantic_settings/sources/base.py:106-109](). It defines the core interface that all sources must implement and provides common functionality for field value processing.

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `get_field_value()` | `tuple[Any, str, bool]` | Abstract method to retrieve field value, key for model creation, and complexity flag [pydantic_settings/sources/base.py:147-160]() |
| `__call__()` | `dict[str, Any]` | Abstract method to return all settings data from the source [pydantic_settings/sources/base.py:232-233]() |
| `field_is_complex()` | `bool` | Determines if field requires JSON parsing based on type annotation [pydantic_settings/sources/base.py:162-172]() |
| `prepare_field_value()` | `Any` | Processes and decodes field values before validation [pydantic_settings/sources/base.py:174-189]() |
| `decode_complex_value()` | `Any` | Handles JSON decoding for complex field types [pydantic_settings/sources/base.py:191-202]() |

#### State Management

The base class maintains state information to support coordination between sources during the loading process:

- `_current_state`: Contains settings values from all previous sources [pydantic_settings/sources/base.py:133-137]()
- `_settings_sources_data`: Contains raw data from each individual source by name [pydantic_settings/sources/base.py:139-144]()
- `settings_cls`: Reference to the `BaseSettings` class being configured [pydantic_settings/sources/base.py:113-113]()
- `config`: The `SettingsConfigDict` configuration object [pydantic_settings/sources/base.py:114-114]()

**Sources**: [pydantic_settings/sources/base.py:111-144]()

### ConfigFileSourceMixin

The `ConfigFileSourceMixin` provides a standard interface for file-based configuration sources. It handles reading multiple configuration files and delegates the parsing of individual files to concrete implementations through the `_read_file` abstract method [pydantic_settings/sources/base.py:236-275]().

```mermaid
flowchart TD
    A["_read_files(files)"] --> B{"files is None?"}
    B -->|Yes| C["Return {}"]
    B -->|No| D["Normalize files to list"]
    D --> E["For each file in files"]
    E --> F["Path(file).expanduser()"]
    F --> G{"path.is_file()?"}
    G -->|Yes| H["_read_file(path)"]
    G -->|No| I["Log Debug/Skip"]
    H --> J["deep_update(data, file_data)"]
    J --> E
    I --> E
    E --> K["Return data"]
```

**Sources**: [pydantic_settings/sources/base.py:236-275]()

## Specialized Base Classes

### PydanticBaseEnvSettingsSource

This abstract base class extends `PydanticBaseSettingsSource` to provide specialized functionality for environment-based sources [pydantic_settings/sources/base.py:534-536](). It implements common patterns for handling environment variables, case sensitivity, and nested model field resolution.

#### Key Capabilities

- **Alias Resolution**: The `_extract_field_info` method resolves field aliases including `AliasChoices` and `AliasPath` to determine the expected environment variable name [pydantic_settings/sources/base.py:657-703]().
- **Case Sensitivity**: The `_apply_case_sensitive` method converts keys based on the `case_sensitive` configuration [pydantic_settings/sources/base.py:651-655]().
- **Field Extraction**: Supports extracting values from nested structures using delimiters [pydantic_settings/sources/base.py:727-774]().

**Sources**: [pydantic_settings/sources/base.py:534-807]()

### Built-in Source Implementations

#### DefaultSettingsSource

Handles default values defined in the Pydantic model field definitions [pydantic_settings/sources/base.py:277-279](). It supports partial updates for nested models through the `nested_model_default_partial_update` configuration option [pydantic_settings/sources/base.py:284-284]().

**Sources**: [pydantic_settings/sources/base.py:277-319]()

#### InitSettingsSource

Processes arguments passed to the `BaseSettings` constructor [pydantic_settings/sources/base.py:321-323](). It normalizes field names using alias resolution and supports the same nested model handling as `DefaultSettingsSource` [pydantic_settings/sources/base.py:343-346]().

**Sources**: [pydantic_settings/sources/base.py:321-370]()

## Source Registration and Discovery

### Available Source Types

The source system organizes implementations into logical categories:

| Category | Sources | Base Class |
|----------|---------|------------|
| Environment | `EnvSettingsSource`, `DotEnvSettingsSource`, `SecretsSettingsSource` | `PydanticBaseEnvSettingsSource` |
| Configuration Files | `JsonConfigSettingsSource`, `YamlConfigSettingsSource`, `TomlConfigSettingsSource`, `PyprojectTomlConfigSettingsSource` | `PydanticBaseSettingsSource` + `ConfigFileSourceMixin` |
| Cloud Secrets | `AWSSecretsManagerSettingsSource`, `AzureKeyVaultSettingsSource`, `GoogleSecretManagerSettingsSource` | `PydanticBaseSettingsSource` |
| Command Line | `CliSettingsSource` | `PydanticBaseSettingsSource` |

**Sources**: [pydantic_settings/sources/__init__.py:3-34](), [pydantic_settings/sources/providers/__init__.py:3-23]()

### Type System Integration

#### Field Complexity Detection

The `field_is_complex` method uses `_annotation_is_complex` to determine whether a field type requires decoding (e.g., from a JSON string in an environment variable) [pydantic_settings/sources/base.py:162-172]().

```mermaid
graph TD
    Start["field_is_complex(field)"] --> Metadata{"NoDecode in metadata?"}
    Metadata -->|Yes| Simple["Return False"]
    Metadata -->|No| Annotation{"Is complex annotation?"}
    Annotation -->|Yes| Complex["Return True"]
    Annotation -->|No| Simple
```

**Sources**: [pydantic_settings/sources/base.py:162-172](), [pydantic_settings/sources/utils.py:43-88]()

#### Utility Functions

The source system relies on several utility functions for model introspection:
- `_get_model_fields`: Extracts field definitions from models or dataclasses [pydantic_settings/sources/utils.py:130-141]().
- `_get_alias_names`: Determines all possible alias names for a field [pydantic_settings/sources/utils.py:144-162]().
- `get_subcommand`: Identifies CLI subcommands within a model [pydantic_settings/sources/base.py:49-103]().

**Sources**: [pydantic_settings/sources/utils.py:130-162](), [pydantic_settings/sources/base.py:49-103]()

---

# Page: Settings Loading Process

# Settings Loading Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_settings/main.py](pydantic_settings/main.py)
- [pydantic_settings/sources/base.py](pydantic_settings/sources/base.py)
- [tests/test_precedence_and_merging.py](tests/test_precedence_and_merging.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



This page documents the internal mechanics of how `pydantic-settings` loads, merges, validates, and processes configuration values from multiple sources. It covers the orchestration logic in `BaseSettings`, the source priority system, field resolution algorithms, and the validation pipeline.

For information about individual settings sources and their configuration options, see [Settings Sources](#3). For details about the source hierarchy and inheritance structure, see [Settings Source Hierarchy](#5.1).

## Overview

The settings loading process is a multi-stage pipeline that combines configuration values from various sources (environment variables, files, CLI arguments, etc.) into a validated settings model. The process is orchestrated by the `BaseSettings` class and follows these main phases:

1.  **Configuration Resolution** - Extract settings configuration from model config and initialization parameters.
2.  **Source Instantiation** - Create instances of all configured settings sources.
3.  **Source Ordering** - Determine the priority order of sources via `settings_customise_sources`.
4.  **Field Processing** - Each source extracts and processes field values.
5.  **State Management** - Track cumulative state across sources for context-aware processing.
6.  **Deep Merging** - Combine values from all sources using priority-based merging.
7.  **Validation** - Final Pydantic validation of the merged configuration.

## Settings Loading Flow

The main loading process is controlled by `BaseSettings._settings_build_values()` which orchestrates the entire pipeline. It iterates through the sources provided by `settings_customise_sources`, injecting the current accumulated state into each subsequent source.

**Natural Language to Code Entity Space: Orchestration**

```mermaid
flowchart TD
    Start["BaseSettings.__init__"] --> BuildValues["BaseSettings._settings_build_values"]
    
    BuildValues --> ConfigRes["Extract SettingsConfigDict"]
    ConfigRes --> CreateSources["Instantiate PydanticBaseSettingsSource subclasses"]
    CreateSources --> CustomOrder["BaseSettings.settings_customise_sources"]
    CustomOrder --> CLICheck["Handle CliSettingsSource"]
    CLICheck --> SourceLoop["Source Processing Loop"]
    
    SourceLoop --> SetState["source._set_current_state(state)"]
    SetState --> SetSourcesData["source._set_settings_sources_data(sources_data)"]
    SetSourcesData --> CallSource["source.__call__()"]
    CallSource --> DeepMerge["deep_update(source_state, state)"]
    DeepMerge --> NextSource{"More Sources?"}
    NextSource -->|Yes| SetState
    NextSource -->|No| Return["Return Final State"]
    
    Return --> PydanticInit["BaseModel.__init__(**state)"]
    PydanticInit --> End["Validated Settings Model"]
```

**Sources**: [pydantic_settings/main.py:249-444](), [pydantic_settings/sources/base.py:118-130]()

## Source Processing and Field Resolution

Each settings source implements the `PydanticBaseSettingsSource` interface. The `__call__` method in the base class iterates over model fields and uses `get_field_value` to retrieve data.

**Natural Language to Code Entity Space: Field Extraction**

```mermaid
flowchart TD
    SourceCall["PydanticBaseSettingsSource.__call__"] --> FieldLoop["For Each Field in _get_model_fields"]
    
    FieldLoop --> GetFieldValue["source.get_field_value(field, field_name)"]
    GetFieldValue --> PrepareValue["source.prepare_field_value"]
    PrepareValue --> CheckComplex{"source.field_is_complex?"}
    
    CheckComplex -->|Yes| DecodeComplex["source.decode_complex_value"]
    CheckComplex -->|No| DirectValue["Use Value Directly"]
    
    DecodeComplex --> CheckDecode{"NoDecode in field.metadata?"}
    CheckDecode -->|No| JSONParse["json.loads(value)"]
    CheckDecode -->|Yes| SkipDecode["Return Raw Value"]
    
    JSONParse --> ProcessValue["Post-processing"]
    SkipDecode --> ProcessValue
    DirectValue --> ProcessValue
    
    ProcessValue --> CaseSensitive{"SettingsConfigDict['case_sensitive']"}
    CaseSensitive -->|False| ReplaceNames["_replace_field_names_case_insensitively"]
    CaseSensitive -->|True| StoreValue["Store in data dict"]
    ReplaceNames --> StoreValue
    
    StoreValue --> NextField{"More Fields?"}
    NextField -->|Yes| FieldLoop
    NextField -->|No| ReturnData["Return Field Data"]
```

**Sources**: [pydantic_settings/sources/base.py:483-516](), [pydantic_settings/sources/base.py:153-189](), [pydantic_settings/sources/base.py:191-224]()

## State Management and Context

The settings loading system maintains state context that allows sources to make decisions based on previously loaded values. This is achieved through `_set_current_state` and `_set_settings_sources_data` which are called by the build orchestrator before invoking a source.

```mermaid
flowchart LR
    subgraph "Source Processing Context"
        CurrentState["current_state<br/>(Values from previous sources)"]
        SourcesData["settings_sources_data<br/>(Map of source name to data)"]
        ModelFields["settings_cls.model_fields"]
    end
    
    subgraph "Source Instance"
        SetCurrentState["PydanticBaseSettingsSource._set_current_state"]
        SetSourcesData["PydanticBaseSettingsSource._set_settings_sources_data"]
        GetFieldValue["get_field_value"]
    end
    
    CurrentState --> SetCurrentState
    SourcesData --> SetSourcesData
    SetCurrentState --> GetFieldValue
    SetSourcesData --> GetFieldValue
    ModelFields --> GetFieldValue
```

**Sources**: [pydantic_settings/sources/base.py:111-144](), [pydantic_settings/main.py:430-434]()

## Field Value Extraction and Processing

The field processing pipeline handles complex type detection, JSON parsing, alias resolution, and case sensitivity.

| Processing Stage | Purpose | Key Methods / Functions |
|------------------|---------|-------------|
| **Field Discovery** | Enumerate fields for the current model | `_get_model_fields` [pydantic_settings/sources/utils.py:126-135]() |
| **Value Retrieval** | Get raw value from source (Env, File, etc.) | `get_field_value` [pydantic_settings/sources/base.py:147-160]() |  
| **Complexity Check** | Determine if JSON parsing is required | `field_is_complex` [pydantic_settings/sources/base.py:162-172]() |
| **Value Preparation** | Parse JSON, handle encoding, or `ForceDecode` | `prepare_field_value` [pydantic_settings/sources/base.py:174-189]() |
| **Alias Resolution** | Resolve field name using `AliasChoices` or `AliasPath` | `_get_alias_names` [pydantic_settings/sources/utils.py:43-88]() |
| **None Handling** | Process strings like "null" into `None` | `_replace_env_none_type_values` [pydantic_settings/sources/base.py:518-535]() |

**Sources**: [pydantic_settings/sources/base.py:321-366](), [pydantic_settings/sources/utils.py:43-88]()

## Deep Merging and Priority Resolution

Values from multiple sources are combined using Pydantic's `deep_update` utility. The order returned by `settings_customise_sources` defines the priority: sources appearing earlier in the list have higher priority and will overwrite values from later sources.

```mermaid
flowchart TD
    Sources["Source Priority Order<br/>(e.g., Init, Env, DotEnv, Secrets, Default)"]
    
    Sources --> State1["state = {}"]
    State1 --> Source1["source_state = init_settings()"]
    Source1 --> Merge1["state = deep_update(source_state, state)"]
    
    Merge1 --> Source2["source_state = env_settings()"] 
    Source2 --> Merge2["state = deep_update(source_state, state)"]
    
    Merge2 --> Source3["source_state = dotenv_settings()"]
    Source3 --> Merge3["state = deep_update(source_state, state)"]
    
    Merge3 --> MoreSources["... other sources ..."]
    MoreSources --> FinalState["Final Merged State"]
    
    subgraph "Merging Logic"
        Priority["Earlier source in tuple<br/>overwrites later source"]
        DeepUpdate["deep_update recursively<br/>merges dictionaries"]
    end
```

**Sources**: [pydantic_settings/main.py:427-440](), [tests/test_precedence_and_merging.py:84-121]()

## Source Instantiation and Configuration

`BaseSettings._settings_build_values` creates instances of built-in sources using configuration from `SettingsConfigDict` and `__init__` arguments.

```mermaid
graph TD
    ModelConfig["SettingsConfigDict"] --> ConfigExtract["Extract Source Configurations"]
    InitParams["BaseSettings.__init__ arguments"] --> ConfigExtract
    
    ConfigExtract --> InitSource["InitSettingsSource"] 
    ConfigExtract --> EnvSource["EnvSettingsSource"]
    ConfigExtract --> DotEnvSource["DotEnvSettingsSource"]
    ConfigExtract --> SecretsSource["SecretsSettingsSource"]
    ConfigExtract --> DefaultSource["DefaultSettingsSource"]
    
    subgraph "Key Config Options"
        CaseSens["case_sensitive"]
        Prefix["env_prefix"] 
        EnvFile["env_file"]
        Secrets["secrets_dir"]
        NestedDelim["env_nested_delimiter"]
    end
    
    CaseSens --> EnvSource
    Prefix --> EnvSource
    EnvFile --> DotEnvSource
    Secrets --> SecretsSource
    NestedDelim --> EnvSource
```

**Sources**: [pydantic_settings/main.py:354-396](), [pydantic_settings/main.py:49-120]()

## Error Handling and Validation

The loading process includes comprehensive error handling. If a source fails to retrieve or parse a value, it raises a `SettingsError`. If the final merged data does not match the model definition, Pydantic raises a `ValidationError`.

```mermaid
flowchart TD
    FieldProcessing["Field Processing"] --> GetValueError{"get_field_value Exception?"}
    GetValueError -->|Yes| SettingsErrorGet["SettingsError: error getting value"]
    GetValueError -->|No| PrepareValue["prepare_field_value"]
    
    PrepareValue --> PrepareError{"prepare_field_value ValueError?"}
    PrepareError -->|Yes| SettingsErrorParse["SettingsError: error parsing value"]
    PrepareError -->|No| StoreValue["Store Field Value"]
    
    StoreValue --> PydanticValidation["BaseModel.__init__"]
    PydanticValidation --> ValidationError{"ValidationError?"}
    ValidationError -->|Yes| UserError["ValidationError raised to user"]
    ValidationError -->|No| ValidModel["Instantiated BaseSettings"]
```

**Sources**: [pydantic_settings/sources/base.py:487-499](), [pydantic_settings/main.py:442-444]()

## Customization Hooks

The `settings_customise_sources` class method is the primary entry point for users to modify the loading process, such as changing source order or adding custom file loaders.

```mermaid
graph LR
    BaseSettings["BaseSettings"] --> CustomizeCall["settings_customise_sources"]
    
    subgraph "Default Arguments"
        InitSrc["init_settings"]
        EnvSrc["env_settings"] 
        DotEnvSrc["dotenv_settings"]
        SecretsSrc["file_secret_settings"]
    end
    
    InitSrc --> CustomizeCall
    EnvSrc --> CustomizeCall
    DotEnvSrc --> CustomizeCall
    SecretsSrc --> CustomizeCall
    
    CustomizeCall --> CustomOrder["User-defined Tuple"]
    CustomOrder --> FinalSources["Final Source List used in Loop"]
```

**Sources**: [pydantic_settings/main.py:225-247](), [pydantic_settings/main.py:389-396]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_settings/exceptions.py](pydantic_settings/exceptions.py)
- [pydantic_settings/sources/providers/dotenv.py](pydantic_settings/sources/providers/dotenv.py)
- [pydantic_settings/sources/providers/nested_secrets.py](pydantic_settings/sources/providers/nested_secrets.py)
- [pydantic_settings/sources/providers/pyproject.py](pydantic_settings/sources/providers/pyproject.py)
- [pydantic_settings/sources/providers/secrets.py](pydantic_settings/sources/providers/secrets.py)
- [pydantic_settings/sources/utils.py](pydantic_settings/sources/utils.py)
- [pydantic_settings/utils.py](pydantic_settings/utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_source_nested_secrets.py](tests/test_source_nested_secrets.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document covers the utility functions and helper classes that support the core functionality of `pydantic-settings`. These utilities handle type system operations, path validation, environment variable processing, and field resolution that enable the main settings sources to function correctly.

## Overview

The `pydantic-settings` library includes several categories of utility functions organized across multiple modules:

```mermaid
graph TB
    subgraph "Core Utilities [pydantic_settings.utils]"
        PATH_UTILS["Path Utilities"]
        DEBUG_UTILS["Debug Helpers"]
        TYPE_HELPERS["Type Helpers"]
    end
    
    subgraph "Source Utilities [pydantic_settings.sources.utils]"
        ENV_UTILS["Env Processing"]
        COMPLEX_UTILS["Complexity Analysis"]
        ALIAS_UTILS["Type Alias Resolution"]
        WARN_UTILS["Validation Warnings"]
    end
    
    subgraph "Integration"
        NESTED_SECRETS["Nested Secrets Helpers<br/>pydantic_settings.sources.providers.nested_secrets"]
    end
    
    PATH_UTILS --> NESTED_SECRETS
    DEBUG_UTILS --> ENV_UTILS
    COMPLEX_UTILS --> ENV_UTILS
    ALIAS_UTILS --> COMPLEX_UTILS
```

Sources: [pydantic_settings/utils.py:1-56](), [pydantic_settings/sources/utils.py:1-177](), [pydantic_settings/sources/providers/nested_secrets.py:1-120]()

## Path and Debug Utilities

The path utilities provide functionality for identifying file system objects, primarily used for validating secrets directories and configuration files.

### Path Labeling
The `path_type_label()` function identifies the specific nature of a `pathlib.Path` object using the `_PATH_TYPE_LABELS` mapping [pydantic_settings/utils.py:17-38]().

| Method | Label |
| :--- | :--- |
| `Path.is_dir` | "directory" |
| `Path.is_file` | "file" |
| `Path.is_mount` | "mount point" |
| `Path.is_symlink` | "symlink" |
| `Path.is_fifo` | "FIFO" |

### Debug Mode
Settings source debugging can be enabled via the `PYDANTIC_SETTINGS_DEBUG` environment variable. The helper `_settings_debug_enabled()` checks for truthy values like `1`, `true`, `yes`, or `on` [pydantic_settings/utils.py:12-14]().

Sources: [pydantic_settings/utils.py:9-38]()

## Type System Utilities

These internal helpers allow the settings sources to inspect Pydantic field annotations to decide how to parse incoming strings (e.g., as raw strings or as JSON).

### Type Alias and TypeVar Resolution
`_resolve_type_alias` and `_substitute_typevars` are used to unpack `TypeAliasType` and replace generic `TypeVar` placeholders with concrete types before complexity analysis [pydantic_settings/sources/utils.py:77-113]().

### Annotation Complexity Analysis
The `_annotation_is_complex()` function determines if a field's type requires complex parsing (like JSON) rather than simple string assignment [pydantic_settings/sources/utils.py:116-149]().

```mermaid
graph TD
    START["_annotation_is_complex(annotation)"] --> ALIAS["_resolve_type_alias"]
    ALIAS --> ROOT_CHECK{"Is RootModel?"}
    ROOT_CHECK -- Yes --> EXTRACT_ROOT["Use root field annotation"]
    EXTRACT_ROOT --> JSON_META
    ROOT_CHECK -- No --> JSON_META{"Has Json metadata?"}
    
    JSON_META -- Yes --> RET_FALSE["Return False"]
    JSON_META -- No --> ORIGIN["get_origin(annotation)"]
    
    ORIGIN --> ANNOTATED{"Is Annotated?"}
    ANNOTATED -- Yes --> RECURSE["Recurse on inner type"]
    ANNOTATED -- No --> INNER_CHECK["_annotation_is_complex_inner"]
    
    INNER_CHECK -- True --> RET_TRUE["Return True"]
    INNER_CHECK -- False --> SCHEMA_CHECK{"Has __pydantic_core_schema__?"}
    
    SCHEMA_CHECK -- Yes --> RET_TRUE
    SCHEMA_CHECK -- No --> RET_FALSE
```

**Complex types include:** `BaseModel`, `Mapping`, `Sequence`, `tuple`, `set`, `frozenset`, `deque`, and standard `dataclasses` [pydantic_settings/sources/utils.py:161-167]().

Sources: [pydantic_settings/sources/utils.py:77-170](), [pydantic_settings/utils.py:43-51]()

## Environment Variable Helpers

These functions process raw environment data into the format expected by `BaseSettings`.

### Env Parsing
`parse_env_vars` iterates through a mapping (like `os.environ`) to normalize keys and handle empty/null values [pydantic_settings/sources/utils.py:64-74]().

*   **Key Normalization:** `_get_env_var_key` converts keys to lowercase unless `case_sensitive` is `True` [pydantic_settings/sources/utils.py:56-57]().
*   **None Handling:** `_parse_env_none_str` converts specific strings (e.g., `"null"`) to `EnvNoneType` [pydantic_settings/sources/utils.py:60-61]().

### Forward Reference Warnings
To prevent silent failures, `_warn_if_field_info_incomplete` tracks `FieldInfo` instances that contain unresolved forward references using an `InitState` object [pydantic_settings/sources/utils.py:25-53](). It emits an `IncompleteFieldDefinitionWarning` if `model_rebuild()` has not been called [pydantic_settings/sources/utils.py:32-53]().

Sources: [pydantic_settings/sources/utils.py:25-74](), [pydantic_settings/exceptions.py:7-14]()

## Provider-Specific Helpers

### Nested Secrets Validation
The `NestedSecretsSettingsSource` utilizes several helpers for secure path traversal:

*   **`validate_secrets_path`**: Checks if the directory exists and ensures the total size of secrets does not exceed `SECRETS_DIR_MAX_SIZE` (default 16 MiB) [pydantic_settings/sources/providers/nested_secrets.py:20-66, 138-154]().
*   **`_iter_secret_files`**: A specialized iterator that safely walks directory trees. It skips symbolic links that resolve outside the base `secrets_dir` to prevent directory traversal attacks [pydantic_settings/sources/providers/nested_secrets.py:156-168]().

### Pyproject.toml Discovery
`PyprojectTomlConfigSettingsSource` includes `_pick_pyproject_toml_file`, which searches up the directory tree (up to a configured `depth`) to find a `pyproject.toml` file [pydantic_settings/sources/providers/pyproject.py:39-61]().

Sources: [pydantic_settings/sources/providers/nested_secrets.py:20-168](), [pydantic_settings/sources/providers/pyproject.py:39-61]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of the development environment, tools, and processes for contributing to the `pydantic-settings` library. It covers the essential information needed to understand the project's development infrastructure and how to participate in its development.

For detailed setup instructions, see [Development Setup](#6.1). For information about the automated testing and release processes, see [CI/CD Pipeline](#6.2). For guidance on contributing to documentation, see [Documentation](#6.3).

## Development Environment Overview

The `pydantic-settings` project uses a modern Python development stack with comprehensive tooling for code quality, testing, and documentation. The project is configured to support Python 3.10+ and uses `uv` as the primary dependency management and task runner [[pyproject.toml:41-46]]().

### Development Toolchain Architecture

```mermaid
graph TB
    subgraph "Package Management"
        UV["uv"]
        PYPROJECT["pyproject.toml"]
        LOCKFILE["uv.lock"]
    end
    
    subgraph "Code Quality Tools"
        RUFF["ruff"]
        MYPY["mypy"] 
        PRECOMMIT["pre-commit"]
    end
    
    subgraph "Testing Framework"
        PYTEST["pytest"]
        COVERAGE["coverage"]
        PYTEST_EXAMPLES["pytest-examples"]
        PYTEST_MOCK["pytest-mock"]
        MOTO["moto[secretsmanager]"]
    end
    
    subgraph "Build System"
        HATCHLING["hatchling"]
        VERSION_PY["pydantic_settings/version.py"]
    end
    
    subgraph "Development Automation"
        MAKEFILE["Makefile"]
        HOOKY["hooky"]
    end
    
    UV --> PYPROJECT
    UV --> LOCKFILE
    PYPROJECT --> HATCHLING
    PYPROJECT --> RUFF
    PYPROJECT --> MYPY
    PYPROJECT --> PYTEST
    PYPROJECT --> COVERAGE
    
    HATCHLING --> VERSION_PY
    
    MAKEFILE --> UV
    MAKEFILE --> RUFF
    MAKEFILE --> MYPY
    MAKEFILE --> PYTEST
    MAKEFILE --> COVERAGE
    
    HOOKY --> PYPROJECT
```

Sources: [[pyproject.toml:1-182]](), [[Makefile:1-38]]()

### Project Structure and Dependencies

The project follows standard Python packaging conventions with configuration centralized in `pyproject.toml`. Key dependency categories include:

| Category | Purpose | Key Dependencies |
|----------|---------|-----------------|
| **Core Runtime** | Essential functionality | `pydantic>=2.7.0`, `python-dotenv>=0.21.0`, `typing-inspection>=0.4.0` [[pyproject.toml:42-46]]() |
| **Optional Features** | Extended functionality | `pyyaml`, `tomli`, `azure-keyvault-secrets`, `boto3`, `google-cloud-secret-manager` [[pyproject.toml:49-56]]() |
| **Development** | Code quality and linting | `ruff`, `mypy`, `pre-commit`, `black` [[pyproject.toml:65-74]]() |
| **Testing** | Test execution and coverage | `pytest`, `coverage`, `moto`, `pytest-mock`, `diff-cover` [[pyproject.toml:75-84]]() |

The project uses `hatchling` as its build backend [[pyproject.toml:1-3]]() and supports dynamic versioning through `pydantic_settings/version.py` [[pyproject.toml:5-6]]().

Sources: [[pyproject.toml:8-84]]()

## Development Tools Configuration

### Code Quality and Linting

The project uses `ruff` as the primary linter and formatter, configured with specific rules for code quality and consistency:

- **Line length**: 120 characters [[pyproject.toml:131]]()
- **Target Python version**: 3.10+ [[pyproject.toml:132]]()
- **Quote style**: Single quotes for inline, double quotes for multiline [[pyproject.toml:139]]()
- **Import sorting**: First-party packages include `pydantic_settings` and `tests` [[pyproject.toml:140]]()
- **Complexity limit**: Maximum McCabe complexity of 14 [[pyproject.toml:141]]()

Type checking is handled by `mypy` with strict configuration [[pyproject.toml:147-164]]() including:
- Strict optional checking
- No implicit re-exports
- Disallowed untyped definitions (`disallow_untyped_defs = true`)
- Warning for unused configurations and redundant casts

Sources: [[pyproject.toml:130-164]]()

### Testing Configuration

Testing uses `pytest` with comprehensive coverage reporting [[pyproject.toml:86-127]]():

- **Test directory**: `tests/` [[pyproject.toml:87]]()
- **Coverage requirements**: Branch coverage enabled [[pyproject.toml:100]]()
- **Coverage reporting**: Skip covered lines, show missing lines, and precision of 2 [[pyproject.toml:103-107]]()
- **Excluded lines**: Pragma comments, abstract methods, type checking blocks, and `ImportError` blocks [[pyproject.toml:108-123]]()

Sources: [[pyproject.toml:85-127]]()

## Development Workflows

### Core Development Commands

```mermaid
graph LR
    INSTALL["make install"]
    FORMAT["make format"] 
    LINT["make lint"]
    MYPY["make mypy"]
    TEST["make test"]
    TESTCOV["make testcov"]
    ALL["make all"]
    
    INSTALL --> FORMAT
    FORMAT --> LINT
    LINT --> MYPY
    MYPY --> TEST
    TEST --> TESTCOV
    
    ALL --> LINT
    ALL --> MYPY
    ALL --> TESTCOV
    
    subgraph "UV Commands"
        UV_SYNC["uv sync --all-extras --all-groups"]
        UV_LOCK["uv lock -U"]
        UV_RUN["uv run"]
    end
    
    INSTALL --> UV_SYNC
    FORMAT --> UV_RUN
    LINT --> UV_RUN
    MYPY --> UV_RUN
    TEST --> UV_RUN
    TESTCOV --> UV_RUN
```

Sources: [[Makefile:1-38]]()

The development workflow consists of these primary commands defined in the `Makefile`:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `make install` | Install all dependencies and extras | `uv sync --all-extras --all-groups` [[Makefile:5-6]]() |
| `make format` | Auto-format code | `uv run ruff check --fix` + `uv run ruff format` [[Makefile:14-16]]() |
| `make lint` | Check code quality | `uv run ruff check` + `uv run ruff format --check` [[Makefile:19-21]]() |
| `make mypy` | Type checking | `uv run mypy pydantic_settings` [[Makefile:24-25]]() |
| `make test` | Run tests with coverage | `uv run coverage run -m pytest` [[Makefile:28-29]]() |
| `make testcov` | Generate coverage report | `make test` + `uv run coverage html` [[Makefile:31-34]]() |
| `make all` | Complete validation pipeline | `lint` + `mypy` + `testcov` [[Makefile:36-37]]() |

Sources: [[Makefile:4-37]]()

### Repository Management

The project uses several tools for repository management and automation:

- **Git ignore patterns**: Standard Python patterns plus project-specific exclusions for `.coverage`, `.mypy_cache`, and `uv.lock` [[.gitignore:1-31]]().
- **Hooky integration**: Automated assignment and review management for maintainers like `samuelcolvin` and `hramezani` [[pyproject.toml:179-181]]().
- **CI/CD Pipeline**: Automated testing across multiple Python versions (3.10-3.14) and OS (Ubuntu, MacOS, Windows) using GitHub Actions [[.github/workflows/ci.yml:40-53]]().

Sources: [[.gitignore:1-31]](), [[pyproject.toml:179-181]](), [[.github/workflows/ci.yml:1-185]]()

## Contribution Guidelines

### Development Environment Setup

Contributors should:

1. Use `uv` for dependency management and task execution.
2. Install all development dependencies: `make install` [[Makefile:5-6]]().
3. Run the complete validation pipeline: `make all` [[Makefile:36-37]]().
4. Ensure all tests pass with a coverage report (targeting at least 98% in CI) [[.github/workflows/ci.yml:136]]().

### Code Quality Standards

All contributions must meet these standards:

- **Formatting**: Code must pass `ruff` formatting and linting checks [[Makefile:18-21]]().
- **Type checking**: Full `mypy` compliance with strict settings [[pyproject.toml:147-164]]().
- **Testing**: Maintain or improve test coverage; CI enforces failures if coverage drops below 98% [[.github/workflows/ci.yml:136]]().
- **CI Compatibility**: Code must pass on Python 3.10 through 3.14 [[.github/workflows/ci.yml:46]]().

### Supported Python Versions

The project officially supports Python 3.10 through 3.14 [[pyproject.toml:23-27]]() [[.github/workflows/ci.yml:46]]().

Sources: [[pyproject.toml:23-27]](), [[.github/workflows/ci.yml:46]](), [[pyproject.toml:147]]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [tests/test_docs.py](tests/test_docs.py)
- [uv.lock](uv.lock)

</details>



This document provides instructions for setting up a local development environment for `pydantic-settings`, including installing dependencies, configuring development tools, and understanding the development workflow.

For information about the CI/CD pipeline and automated testing, see [CI/CD Pipeline](#6.2). For documentation contribution guidelines, see [Documentation](#6.3).

## Prerequisites and Environment Requirements

The `pydantic-settings` project requires Python 3.10 or higher [pyproject.toml:41-41]() and uses `uv` as the package manager for dependency management and virtual environment handling [uv.lock:1-10]().

**Supported Python Versions:**
- Python 3.10  
- Python 3.11
- Python 3.12
- Python 3.13
- Python 3.14 (experimental/future support) [pyproject.toml:23-27]()

The project uses `uv` for fast dependency resolution and package management instead of traditional `pip` and `venv` workflows.

**Development Environment Setup Diagram:**

```mermaid
flowchart TD
    subgraph "Local Environment"
    DEV["Developer Machine"] --> UV["uv package manager"]
    UV --> VENV[".venv/"]
    UV --> LOCK["uv.lock"]
    
    VENV --> MAIN_DEPS["Main Dependencies"]
    VENV --> DEV_DEPS["Dependency Groups"]
    
    MAIN_DEPS --> PYDANTIC["pydantic>=2.7.0"]
    MAIN_DEPS --> DOTENV["python-dotenv>=0.21.0"]
    MAIN_DEPS --> TYPING_INSP["typing-inspection>=0.4.0"]
    
    DEV_DEPS --> LINT_GROUP["linting group"]
    DEV_DEPS --> TEST_GROUP["testing group"]
    
    LINT_GROUP --> RUFF["ruff"]
    LINT_GROUP --> MYPY["mypy"]
    LINT_GROUP --> PRECOMMIT["pre-commit"]
    
    TEST_GROUP --> PYTEST["pytest"]
    TEST_GROUP --> COVERAGE["coverage[toml]"]
    TEST_GROUP --> MOTO["moto[secretsmanager]"]
    end
    
    LOCK --> EXACT_VERSIONS["Pinned Dependency Versions"]
```

Sources: [pyproject.toml:41-46](), [pyproject.toml:65-83](), [uv.lock:1-10]()

## Project Installation

### Basic Installation

To set up the development environment, use the `uv` package manager to install all dependencies including optional extras and development groups:

```bash
uv sync --all-extras --all-groups
```

This command:
- Creates a virtual environment if one doesn't exist.
- Installs all main dependencies from `pyproject.toml` [pyproject.toml:42-46]().
- Installs all optional dependency groups (yaml, toml, cloud providers) [pyproject.toml:49-57]().
- Installs development dependency groups (linting, testing) [pyproject.toml:65-84]().
- Uses the exact versions pinned in `uv.lock` [uv.lock:1-10]().

### Manual Installation Steps

If you need to install `uv` first:

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone https://github.com/pydantic/pydantic-settings.git
cd pydantic-settings

# Install all dependencies using the Makefile shortcut
make install
```

Sources: [Makefile:4-6](), [pyproject.toml:49-57]()

## Development Dependencies Structure

The project organizes dependencies into multiple groups defined in `pyproject.toml`:

**Development Dependency Groups:**

| Group | Purpose | Key Tools |
|-------|---------|-----------|
| `linting` | Code quality and formatting | `black`, `mypy`, `pre-commit`, `ruff` [pyproject.toml:66-71]() |
| `testing` | Test execution and coverage | `pytest`, `coverage`, `moto`, `pytest-examples` [pyproject.toml:75-84]() |

**Optional Feature Dependencies:**

| Extra | Purpose | Dependencies |
|-------|---------|--------------|
| `yaml` | YAML configuration support | `pyyaml>=6.0.1` [pyproject.toml:50-50]() |
| `toml` | TOML configuration support | `tomli>=2.0.1` [pyproject.toml:51-51]() |
| `azure-key-vault` | Azure Key Vault integration | `azure-keyvault-secrets`, `azure-identity` [pyproject.toml:52-52]() |
| `aws-secrets-manager` | AWS Secrets Manager integration | `boto3` [pyproject.toml:53-53]() |
| `gcp-secret-manager` | Google Cloud Secret Manager integration | `google-cloud-secret-manager` [pyproject.toml:54-56]() |

Sources: [pyproject.toml:49-84]()

## Development Tools Configuration

The project includes comprehensive configuration for development tools in `pyproject.toml`:

**Development Tools Configuration Diagram:**

```mermaid
flowchart LR
    PYPROJECT["pyproject.toml"] --> TOOL_CONFIG["[tool.*] sections"]
    
    TOOL_CONFIG --> PYTEST_CONFIG["[tool.pytest.ini_options]"]
    TOOL_CONFIG --> COV_CONFIG["[tool.coverage.*]"]
    TOOL_CONFIG --> RUFF_CONFIG["[tool.ruff.*]"]
    TOOL_CONFIG --> MYPY_CONFIG["[tool.mypy]"]
    
    PYTEST_CONFIG --> TESTPATHS["testpaths = 'tests'"]
    PYTEST_CONFIG --> FILTERWARNINGS["filterwarnings"]
    
    COV_CONFIG --> COV_RUN["[tool.coverage.run]"]
    COV_CONFIG --> COV_REPORT["[tool.coverage.report]"]
    
    COV_RUN --> INCLUDE["include pydantic_settings/"]
    COV_RUN --> BRANCH["branch = true"]
    
    RUFF_CONFIG --> LINT_RULES["extend-select = ['Q', 'RUF100', 'C90', 'UP', 'I']"]
    RUFF_CONFIG --> LINE_LENGTH["line-length = 120"]
    RUFF_CONFIG --> TARGET_VERSION["target-version = 'py310'"]
    
    MYPY_CONFIG --> STRICT_OPTS["disallow_untyped_defs = true"]
    MYPY_CONFIG --> PYTHON_VER["python_version = '3.10'"]
```

### Key Tool Configurations:

**Ruff (Linting and Formatting):**
- Line length: 120 characters [tool.ruff:131-131]().
- Target Python version: 3.10+ [tool.ruff:132-132]().
- Enabled rule sets: `Q` (quotes), `RUF100`, `C90` (complexity), `UP` (pyupgrade), `I` (isort) [tool.ruff.lint:138-138]().
- Quote style: single quotes for inline, double quotes for multiline [tool.ruff.format:145-145]().

**MyPy (Type Checking):**
- Python version: 3.10 [tool.mypy:148-148]().
- Strict mode enabled with comprehensive type checking options [tool.mypy:149-164]().
- Disallows untyped definitions (`disallow_untyped_defs = true`) [tool.mypy:164-164]().
- Ignores missing imports for `dotenv` [tool.mypy.overrides:172-176]().

**Coverage (Test Coverage):**
- Branch coverage enabled [tool.coverage.run:100-100]().
- Include paths: `pydantic_settings/`, `tests/` [tool.coverage.run:96-99]().
- Precision: 2 decimal places [tool.coverage.report:107-107]().
- Excludes common patterns like `if TYPE_CHECKING:` or `raise NotImplementedError` [tool.coverage.report:108-123]().

**Pytest (Testing):**
- Test path: `tests/` [tool.pytest.ini_options:87-87]().
- Configured warning filters to ignore specific Pydantic or Botocore warnings [tool.pytest.ini_options:88-92]().

Sources: [pyproject.toml:86-177]()

## Development Workflow and Commands

The project uses a `Makefile` to provide convenient development commands:

**Development Command Flow:**

```mermaid
flowchart TD
    MAKE_ALL["make all"] --> LINT["make lint"]
    MAKE_ALL --> MYPY["make mypy"] 
    MAKE_ALL --> TESTCOV["make testcov"]
    
    LINT --> RUFF_CHECK["uv run ruff check pydantic_settings tests"]
    LINT --> RUFF_FORMAT_CHECK["uv run ruff format --check pydantic_settings tests"]
    
    MYPY --> MYPY_RUN["uv run mypy pydantic_settings"]
    
    TESTCOV --> TEST["make test"]
    TEST --> COVERAGE_RUN["uv run coverage run -m pytest"]
    TESTCOV --> COV_HTML["uv run coverage html"]
    
    FORMAT["make format"] --> RUFF_FIX["uv run ruff check --fix"]
    FORMAT --> RUFF_FORMAT["uv run ruff format"]
    
    INSTALL["make install"] --> UV_SYNC["uv sync --all-extras --all-groups"]
    
    REFRESH["make refresh-lockfiles"] --> UV_LOCK["uv lock -U"]
```

### Available Make Commands:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `make install` | Install all dependencies | `uv sync --all-extras --all-groups` [Makefile:5-6]() |
| `make format` | Auto-fix and format code | `ruff check --fix` + `ruff format` [Makefile:13-16]() |
| `make lint` | Check code quality | `ruff check` + `ruff format --check` [Makefile:18-21]() |
| `make mypy` | Run type checking | `mypy pydantic_settings` [Makefile:23-25]() |
| `make test` | Run tests with coverage | `coverage run -m pytest` [Makefile:27-29]() |
| `make testcov` | Run tests and generate HTML coverage report | `test` + `coverage html` [Makefile:31-34]() |
| `make all` | Run full quality pipeline | `lint` + `mypy` + `testcov` [Makefile:36-37]() |
| `make refresh-lockfiles` | Update dependency lock file | `uv lock -U` [Makefile:8-11]() |

### Documentation Testing:
The project uses `pytest-examples` to validate code snippets in the documentation. This is handled by `tests/test_docs.py`, which finds examples in the `docs/` directory [tests/test_docs.py:13-13](), checks their formatting [tests/test_docs.py:85-89](), and executes them to verify output [tests/test_docs.py:104-109]().

Sources: [Makefile:1-38](), [tests/test_docs.py:1-118]()

## File Structure and Git Configuration

The development environment excludes certain files and directories from version control:

**Excluded Development Files:**
- Virtual environments: `.venv/`, `venv/`, `env/` [.gitignore:2-5]()
- IDE files: `.idea/`, `.vscode/` [.gitignore:1-24]()
- Build artifacts: `*.egg-info/`, `build/`, `dist/` [.gitignore:11-13]()
- Cache directories: `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/` [.gitignore:15-30]()
- Coverage reports: `.coverage`, `htmlcov/` [.gitignore:17-19]()
- Python bytecode: `*.py[cod]` [.gitignore:10-10]()

**Included Lock Files:**
- `uv.lock` is explicitly tracked to ensure reproducible dependency resolution across environments [.gitignore:9-9]().

The project structure supports development with clear separation between:
- Source code: `pydantic_settings/` directory [Makefile:2-2]()
- Tests: `tests/` directory [Makefile:2-2]()
- Configuration: Root-level configuration files (`pyproject.toml`, `uv.lock`)
- Documentation: `docs/` directory [tests/test_docs.py:13-13]()

Sources: [.gitignore:1-31](), [Makefile:2-2](), [pyproject.toml:95-97]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.yamlfmt.yaml](.yamlfmt.yaml)
- [tests/test_docs.py](tests/test_docs.py)
- [uv.lock](uv.lock)

</details>



This document covers the continuous integration and continuous deployment (CI/CD) infrastructure for `pydantic-settings`, including automated testing, code quality checks, coverage reporting, and release processes. For development environment setup, see [Development Setup](#6.1).

## Pipeline Overview

The CI/CD pipeline is implemented through GitHub Actions and consists of multiple interconnected jobs that ensure code quality, comprehensive testing, and automated releases. The pipeline is triggered on pushes to the `main` branch, tag creation, and pull requests [[.github/workflows/ci.yml:3-9]]().

```mermaid
flowchart TD
    subgraph "Triggers"
        PUSH["Push to main"]
        TAG["Tag creation"]
        PR["Pull Request"]
    end
    
    subgraph "CI Jobs"
        LINT["lint job"]
        TEST["test job"]
        COVERAGE["coverage job"]
        CHECK["check job"]
    end
    
    subgraph "Release"
        RELEASE["release job"]
        PYPI["PyPI Publication"]
    end
    
    subgraph "Quality Gates"
        PRECOMMIT["pre-commit hooks"]
        MATRIX["Test Matrix"]
        COV_THRESHOLD["98% Coverage"]
    end
    
    PUSH --> LINT
    PUSH --> TEST
    PR --> LINT
    PR --> TEST
    TAG --> LINT
    TAG --> TEST
    
    LINT --> CHECK
    TEST --> COVERAGE
    COVERAGE --> CHECK
    
    CHECK --> RELEASE
    RELEASE --> PYPI
    
    LINT --> PRECOMMIT
    TEST --> MATRIX
    COVERAGE --> COV_THRESHOLD
    
    PRECOMMIT --> CHECK
    MATRIX --> CHECK
    COV_THRESHOLD --> CHECK
```

**Pipeline Architecture**

The pipeline implements a parallel execution model where linting and testing run concurrently, followed by coverage analysis and a final check job that gates the release process [[.github/workflows/ci.yml:13-185]]().

Sources: [[.github/workflows/ci.yml:1-185]]()

## Job Definitions

### Lint Job

The `lint` job runs code quality checks using `pre-commit` hooks. It utilizes `uv` for environment setup and installs dependencies from the `linting` group [[.github/workflows/ci.yml:14-39]]().

```mermaid
flowchart LR
    subgraph "Lint Job Execution"
        CHECKOUT["actions/checkout@v7"]
        UV_SETUP["astral-sh/setup-uv@v8"]
        DEPS["uv sync --group linting"]
        PIP_INSTALL["uv pip install pip"]
        PRECOMMIT["pre-commit/action@v3.0.1"]
    end
    
    CHECKOUT --> UV_SETUP
    UV_SETUP --> DEPS
    DEPS --> PIP_INSTALL
    PIP_INSTALL --> PRECOMMIT
```

The job explicitly installs `pip` to support the `pre-commit` action [[.github/workflows/ci.yml:31]]().

Sources: [[.github/workflows/ci.yml:14-39]]()

### Test Job

The `test` job executes a comprehensive test matrix across multiple Python versions and operating systems. It supports Python versions 3.10 through 3.14 on Ubuntu, macOS, and Windows [[.github/workflows/ci.yml:40-92]]().

```mermaid
flowchart TD
    subgraph "Test Matrix Configuration"
        OS_MATRIX["OS Matrix<br/>ubuntu-latest<br/>macos-latest<br/>windows-latest"]
        PY_MATRIX["Python Matrix<br/>3.10, 3.11, 3.12, 3.13, 3.14"]
    end
    
    subgraph "Test Execution Flow"
        SETUP["Setup Environment"]
        INSTALL_DEPS["uv sync --group testing --all-extras"]
        RUN_TESTS["make test"]
        UNINSTALL["uv pip uninstall PyYAML"]
        TEST_NO_DEPS["make test (without deps)"]
        UPLOAD["Upload Coverage Artifacts"]
    end
    
    OS_MATRIX --> SETUP
    PY_MATRIX --> SETUP
    SETUP --> INSTALL_DEPS
    INSTALL_DEPS --> RUN_TESTS
    RUN_TESTS --> UNINSTALL
    UNINSTALL --> TEST_NO_DEPS
    TEST_NO_DEPS --> UPLOAD
```

The test job includes dependency testing by running `make test` both with all extras and after uninstalling `PyYAML` to ensure the library handles missing optional dependencies gracefully [[.github/workflows/ci.yml:71-85]]().

Sources: [[.github/workflows/ci.yml:40-92]]()

### Coverage Job

The `coverage` job aggregates coverage data from all test matrix runs and generates comprehensive reports. It enforces a strict 98% coverage threshold [[.github/workflows/ci.yml:93-137]]().

```mermaid
flowchart LR
    subgraph "Coverage Processing"
        DOWNLOAD["Download All Artifacts"]
        COMBINE["uv run coverage combine"]
        HTML["uv run coverage html"]
        XML["uv run coverage xml"]
        DIFF_COV["uv run diff-cover"]
        THRESHOLD["uv run coverage report --fail-under 98"]
    end
    
    subgraph "Outputs"
        HTML_REPORT["HTML Coverage Report"]
        DIFF_REPORT["Diff Coverage Report"]
        PASS_FAIL["Pass/Fail Status"]
    end
    
    DOWNLOAD --> COMBINE
    COMBINE --> HTML
    COMBINE --> XML
    XML --> DIFF_COV
    HTML --> HTML_REPORT
    DIFF_COV --> DIFF_REPORT
    COMBINE --> THRESHOLD
    THRESHOLD --> PASS_FAIL
```

The job also runs `diff-cover` to compare the coverage against the base branch, generating an `index.html` report [[.github/workflows/ci.yml:128-135]]().

Sources: [[.github/workflows/ci.yml:93-137]]()

## Documentation Testing

Documentation examples are validated via `pytest` using `pytest-examples` [[tests/test_docs.py:9]](). The `test_docs_examples` function scans the `docs` directory and executes code snippets to ensure they are functional and correctly formatted [[tests/test_docs.py:60-118]]().

| Function/Class | Role |
|------|---------|
| `test_docs_examples` | Parametrized test that runs every example found in documentation [[tests/test_docs.py:60]]() |
| `GroupModuleGlobals` | Manages shared state between related documentation code blocks [[tests/test_docs.py:24]]() |
| `print_callback` | Normalizes printed output, such as Pydantic error URLs, for comparison [[tests/test_docs.py:46]]() |

Sources: [[tests/test_docs.py:1-118]]()

## Release Process

The release job is triggered automatically when tags are pushed and the `check` job (which aggregates results from `lint`, `test`, and `coverage`) succeeds [[.github/workflows/ci.yml:153-185]]().

```mermaid
flowchart TD
    subgraph "Release Triggers"
        TAG_PUSH["Tag Push (refs/tags/**)"]
        CHECK_SUCCESS["check job success"]
    end
    
    subgraph "Release Steps"
        CHECKOUT_REL["actions/checkout@v7"]
        PYTHON_SETUP["actions/setup-python@v6"]
        INSTALL_BUILD["pip install -U build"]
        VERSION_CHECK["samuelcolvin/check-python-version@v5"]
        BUILD_LIB["python -m build"]
        PUBLISH["pypa/gh-action-pypi-publish@v1.14.0"]
    end
    
    TAG_PUSH --> CHECK_SUCCESS
    CHECK_SUCCESS --> CHECKOUT_REL
    CHECKOUT_REL --> PYTHON_SETUP
    PYTHON_SETUP --> INSTALL_BUILD
    INSTALL_BUILD --> VERSION_CHECK
    VERSION_CHECK --> BUILD_LIB
    BUILD_LIB --> PUBLISH
```

The release process includes a version consistency check using `samuelcolvin/check-python-version` against `pydantic_settings/version.py` [[.github/workflows/ci.yml:176-179]](). Publication to PyPI uses OpenID Connect (OIDC) authentication [[.github/workflows/ci.yml:160]]().

Sources: [[.github/workflows/ci.yml:153-185]]()

## Automated Maintenance

The project uses `dependabot` to manage dependency updates for both the `uv` ecosystem and GitHub Actions [[.github/dependabot.yml:1-25]]().

| Ecosystem | Frequency | Grouping |
|-----------|-----------|----------|
| `uv` | Weekly | `python-packages` [[.github/dependabot.yml:3-14]]() |
| `github-actions` | Monthly | `github-actions` [[.github/dependabot.yml:15-24]]() |

Sources: [[.github/dependabot.yml:1-25]]()

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extra/terminal.css](docs/extra/terminal.css)
- [docs/extra/tweaks.css](docs/extra/tweaks.css)
- [mkdocs.yml](mkdocs.yml)
- [tests/test_docs.py](tests/test_docs.py)
- [uv.lock](uv.lock)

</details>



This document covers the documentation system used by `pydantic-settings`, including its architecture, tools, content organization, and automated testing of documentation examples. It serves as a guide for both understanding how the documentation works and contributing to it.

For information about the core `pydantic-settings` components and usage, see [Core Components](#2). For development setup and contribution guidelines beyond documentation, see [Development Setup](#6.1) and [CI/CD Pipeline](#6.2).

## Documentation Architecture

The `pydantic-settings` documentation system is built using **MkDocs** with the **Material** theme, providing a modern, responsive documentation site. The system transforms Markdown content into a static website with search functionality and theme customization.

```mermaid
graph TB
    subgraph "Content Sources"
        MD_FILES["`docs/*.md`"]
        MKDOCS_CONFIG["`mkdocs.yml`"]
        THEME_FILES["`docs/theme/`"]
        ASSETS["`docs/extra/`"]
    end
    
    subgraph "Build System"
        MKDOCS["`mkdocs`"]
        MATERIAL_THEME["`material`"]
        PLUGINS["`mike`, `search`, `exclude`"]
        MARKDOWN_EXT["`pymdownx`, `admonition`, `tables`"]
    end
    
    subgraph "Output"
        STATIC_SITE["`Static HTML Site`"]
        SEARCH_INDEX["`Search Index`"]
        VERSIONED_DOCS["`Versioned Documentation`"]
    end
    
    subgraph "Deployment"
        GITHUB_PAGES["`GitHub Pages`"]
        DOMAIN["`docs.pydantic.dev`"]
    end
    
    MD_FILES --> MKDOCS
    MKDOCS_CONFIG --> MKDOCS
    THEME_FILES --> MATERIAL_THEME
    ASSETS --> MKDOCS
    
    MKDOCS --> STATIC_SITE
    MATERIAL_THEME --> STATIC_SITE
    PLUGINS --> SEARCH_INDEX
    PLUGINS --> VERSIONED_DOCS
    MARKDOWN_EXT --> STATIC_SITE
    
    STATIC_SITE --> GITHUB_PAGES
    GITHUB_PAGES --> DOMAIN
```

Sources: [mkdocs.yml:1-69]()

## Documentation Tools and Technologies

The documentation stack consists of several integrated tools and extensions that work together to produce the final documentation site.

### Configuration Details

The documentation system is configured through `mkdocs.yml` with the following key settings:

| Configuration | Value | Purpose |
|--------------|--------|---------|
| `site_name` | `pydantic` | Site title [mkdocs.yml:1]() |
| `site_url` | `https://docs.pydantic.dev/` | Canonical URL [mkdocs.yml:4]() |
| `theme.name` | `material` | Theme framework [mkdocs.yml:7]() |
| `repo_url` | `https://github.com/pydantic/pydantic` | GitHub repository [mkdocs.yml:33]() |
| `strict` | `true` | Strict mode for warnings [mkdocs.yml:3]() |

### Styling and Theme Overrides
Custom CSS is used to enhance the visual presentation of terminal outputs and specific UI elements:
- `docs/extra/terminal.css`: Defines styles for `.terminal` and `.ansi*` classes to simulate command-line outputs [docs/extra/terminal.css:1-40]().
- `docs/extra/tweaks.css`: Contains layout adjustments for sponsor grids and blog-style asides [docs/extra/tweaks.css:1-78]().

Sources: [mkdocs.yml:1-69](), [docs/extra/terminal.css:1-40](), [docs/extra/tweaks.css:1-78]()

## Automated Documentation Testing

A critical component of the `pydantic-settings` documentation is ensuring that all code examples are functional and follow style guidelines. This is achieved through `pytest-examples`.

### The `test_docs_examples` Function
The test suite includes a specialized test function, `test_docs_examples`, which iterates through all Markdown files in the `docs/` directory to find and validate Python code blocks [tests/test_docs.py:60-62]().

```mermaid
graph TD
    subgraph "Natural Language Space (Docs)"
        DOC_MD["`docs/*.md`"]
        SNIPPET["`Python Code Block`"]
    end

    subgraph "Code Entity Space (Test Suite)"
        FIND_EX["`find_examples()`"]
        TEST_DOCS["`test_docs_examples()`"]
        EVAL_EX["`EvalExample.run_print_check()`"]
        GLOB_MGR["`GroupModuleGlobals`"]
    end

    DOC_MD -->|Scanned by| FIND_EX
    SNIPPET -->|Input to| TEST_DOCS
    TEST_DOCS -->|Validation| EVAL_EX
    EVAL_EX -->|State Persistence| GLOB_MGR
```

### Key Testing Features
- **Global State Management**: The `GroupModuleGlobals` class allows sharing state between different code examples within the same documentation group [tests/test_docs.py:24-39]().
- **Formatting Validation**: Examples are checked for formatting using `black_format` via the `eval_example.lint(example)` call [tests/test_docs.py:53](), [tests/test_docs.py:89]().
- **Version Compatibility**: Examples can specify a required Python version using a `requires` prefix; the test suite skips these if the current environment does not meet the requirement [tests/test_docs.py:71-75]().
- **Environment Constraints**: Documentation tests are restricted to `CPython` on `Linux` or `macOS` [tests/test_docs.py:16-22]().

Sources: [tests/test_docs.py:1-118]()

## Build and Deployment Process

The documentation build process transforms Markdown content into a deployable static site using MkDocs and its associated plugins.

### Version Management
The documentation uses the `mike` plugin for version management [mkdocs.yml:62]():
- **Version Aliases**: Creates symbolic links for version references (e.g., `latest`) [mkdocs.yml:63]().
- **Canonical Version**: The `latest` version serves as the canonical reference [mkdocs.yml:64]().

### Development Workflow
For local development and testing:
1. **Local Build**: Run `mkdocs serve` for live preview during development.
2. **Content Validation**: MkDocs strict mode catches broken links and issues [mkdocs.yml:3]().
3. **Example Testing**: Run `pytest tests/test_docs.py` to ensure all documentation code snippets are valid and produce the expected output.

Sources: [mkdocs.yml:3-69](), [tests/test_docs.py:59-62]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [pydantic_settings/main.py](pydantic_settings/main.py)
- [pydantic_settings/sources/__init__.py](pydantic_settings/sources/__init__.py)
- [pydantic_settings/sources/base.py](pydantic_settings/sources/base.py)
- [pydantic_settings/sources/providers/cli.py](pydantic_settings/sources/providers/cli.py)
- [pydantic_settings/sources/types.py](pydantic_settings/sources/types.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



This glossary defines technical terms, domain-specific jargon, and core entities used within the `pydantic-settings` codebase. It serves as a reference for onboarding engineers to understand the internal architecture and configuration mechanics.

## Core Concepts

### BaseSettings
The primary entry point for users of the library. It is a subclass of Pydantic's `BaseModel` that adds logic to automatically load field values from external sources (environment variables, files, etc.) during initialization [pydantic_settings/main.py:132-135]().

### Settings Source
An object responsible for retrieving configuration data from a specific location or format. All sources must inherit from the abstract base class `PydanticBaseSettingsSource` [pydantic_settings/sources/base.py:106-109]().

### SettingsConfigDict
A specialized TypedDict used to configure the behavior of a `BaseSettings` class. It extends Pydantic's `ConfigDict` with settings-specific keys like `env_prefix`, `env_file`, and `cli_parse_args` [pydantic_settings/main.py:49-120]().

### Complex Field
A field whose type annotation is considered "complex" (e.g., `dict`, `list`, or nested `BaseModel`). By default, `pydantic-settings` attempts to parse the string values retrieved from environment variables or CLI arguments as JSON for these fields [pydantic_settings/sources/base.py:162-172]().

---

## Domain Jargon

| Term | Definition |
| :--- | :--- |
| **Dotenv Filtering** | The process of restricting which variables are loaded from a `.env` file, either by matching a prefix or checking for existing environment variables [pydantic_settings/sources/types.py:48-48](). |
| **Env Prefix Target** | Determines if the `env_prefix` is applied to the raw variable name, the field alias, or both [pydantic_settings/sources/types.py:40-40](). |
| **Init State** | A dictionary representing the initial keyword arguments passed to the `BaseSettings` constructor, used to influence how sources resolve values [pydantic_settings/sources/utils.py:43-43](). |
| **Kebab Case** | A naming convention where words are separated by hyphens (e.g., `my-setting`). Often used in CLI argument generation [pydantic_settings/sources/providers/cli.py:187-188](). |

**Sources:**
- [pydantic_settings/sources/types.py:40-48]()
- [pydantic_settings/sources/utils.py:43-43]()
- [pydantic_settings/sources/providers/cli.py:187-188]()

---

## Technical Entities and Data Flow

### Source Hierarchy and Execution
The following diagram illustrates the relationship between the base classes and concrete implementations, and how data flows through the `__call__` method of a source.

**Natural Language to Code Entity: Settings Sources**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Base Source Definition"]
        B["Environment Loader"]
        C["File Loader"]
        D["CLI Loader"]
    end

    subgraph "Code Entity Space"
        A --- E["PydanticBaseSettingsSource"]
        B --- F["EnvSettingsSource"]
        C --- G["JsonConfigSettingsSource"]
        D --- H["CliSettingsSource"]
    end

    E -.->|"defines"| I["get_field_value()"]
    F -->|"implements"| I
    G -->|"implements"| I
    H -->|"implements"| I

    J["BaseSettings.__init__"] -->|"calls"| K["settings_customise_sources"]
    K -->|"returns list of"| E
```
**Sources:**
- [pydantic_settings/sources/base.py:106-160]()
- [pydantic_settings/main.py:132-135]()
- [pydantic_settings/sources/__init__.py:3-34]()

### Internal CLI Mapping
The CLI integration uses internal markers to differentiate between different types of command-line arguments.

**Natural Language to Code Entity: CLI Argument Types**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Arg["Positional Argument"]
        Flag["Boolean Flag"]
        Sub["Sub-command"]
        Unk["Unknown Collector"]
    end

    subgraph "Code Entity Space"
        Arg --- P["_CliPositionalArg"]
        Flag --- F["_CliImplicitFlag"]
        Sub --- S["_CliSubCommand"]
        Unk --- U["_CliUnknownArgs"]
    end

    P --- FieldInfo["FieldInfo.metadata"]
    F --- FieldInfo
    S --- FieldInfo
    U --- FieldInfo
```
**Sources:**
- [pydantic_settings/sources/types.py:57-82]()
- [pydantic_settings/sources/providers/cli.py:51-62]()

---

## Key Class/Function Definitions

### `PydanticBaseSettingsSource`
The abstract base class.
*   **`get_field_value`**: The core method every source must implement to return `(value, key, is_complex)` [pydantic_settings/sources/base.py:147-160]().
*   **`decode_complex_value`**: Handles JSON parsing of strings for nested models or collections [pydantic_settings/sources/base.py:191-202]().

### `CliSettingsSource`
Manages the integration with `argparse`.
*   **`_CliInternalArgParser`**: A custom `ArgumentParser` that can be configured to raise `SettingsError` instead of exiting the process on parse failure [pydantic_settings/sources/providers/cli.py:79-88]().
*   **`_CliArg`**: An internal helper class that encapsulates the metadata for a single CLI argument, including aliases and kebab-case transformations [pydantic_settings/sources/providers/cli.py:137-185]().

### `EnvSettingsSource`
The default source for environment variables.
*   **`env_prefix`**: A string prepended to field names when searching environment variables [pydantic_settings/main.py:52-52]().
*   **`env_nested_delimiter`**: If set, allows environment variables to populate nested models using a separator (e.g., `APP__DATABASE__PORT`) [pydantic_settings/main.py:58-58]().

### `get_subcommand`
A utility function that inspects a `BaseSettings` instance to identify which field was populated by a CLI sub-command [pydantic_settings/sources/base.py:49-103]().

**Sources:**
- [pydantic_settings/sources/base.py:49-202]()
- [pydantic_settings/sources/providers/cli.py:79-185]()
- [pydantic_settings/main.py:52-58]()