<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-settings · page 7 Glossary · fetched 2026-11-25 -->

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