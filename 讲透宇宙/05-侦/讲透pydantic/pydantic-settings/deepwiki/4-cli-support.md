<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-settings · page 4 CLI Support · fetched 2026-11-25 -->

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

