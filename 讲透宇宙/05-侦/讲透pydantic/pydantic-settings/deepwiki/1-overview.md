<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-settings · page 1 Overview · fetched 2026-11-25 -->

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

