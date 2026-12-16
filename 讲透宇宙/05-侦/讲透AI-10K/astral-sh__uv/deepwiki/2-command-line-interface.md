<!-- source: DeepWiki mcp.deepwiki.com · repo astral-sh/uv · page 2 Command-Line Interface · fetched 2026-11-19 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-cli/src/lib.rs](crates/uv-cli/src/lib.rs)
- [crates/uv-configuration/src/target_triple.rs](crates/uv-configuration/src/target_triple.rs)
- [crates/uv-settings/Cargo.toml](crates/uv-settings/Cargo.toml)
- [crates/uv-settings/src/combine.rs](crates/uv-settings/src/combine.rs)
- [crates/uv-settings/src/lib.rs](crates/uv-settings/src/lib.rs)
- [crates/uv-settings/src/settings.rs](crates/uv-settings/src/settings.rs)
- [crates/uv-static/src/env_vars.rs](crates/uv-static/src/env_vars.rs)
- [crates/uv/src/commands/mod.rs](crates/uv/src/commands/mod.rs)
- [crates/uv/src/lib.rs](crates/uv/src/lib.rs)
- [crates/uv/tests/it/help.rs](crates/uv/tests/it/help.rs)
- [uv.schema.json](uv.schema.json)

</details>



This document provides a high-level overview of uv's Command-Line Interface (CLI) system, outlining the command structure, common patterns, and user-facing interface design. As a parent page, it introduces core concepts and links out to detailed child pages for parsing, configuration, and preview features.

For detailed explanations on the CLI’s internal architecture and argument parsing, see [CLI Architecture and Parsing](#2.1). For information about the layered configuration system, see [Settings and Configuration](#2.2). To explore the preview feature system for experimental flags, see [Preview Features](#2.3).

---

## CLI Architecture Overview

uv’s CLI is built using the Rust `clap` library with derive macros, enabling concise definition of commands, subcommands, and strongly typed arguments [crates/uv-cli/src/lib.rs:10](). The CLI execution lifecycle proceeds through argument parsing into a `Cli` struct [crates/uv-cli/src/lib.rs:84-90](), followed by settings resolution [crates/uv/src/lib.rs:135-180](), and command dispatch to asynchronous handler functions in the `commands` module [crates/uv/src/lib.rs:134-200](), [crates/uv/src/commands/mod.rs:13-78]().

### Diagram: CLI Execution Flow to Code Entities

```mermaid
graph TD
    Run["run() crates/uv/src/lib.rs"]
    Parse["Cli::parse() crates/uv-cli/src/lib.rs"]
    CliStruct["Cli struct crates/uv-cli/src/lib.rs"]
    TopLevel["TopLevelArgs crates/uv-cli/src/lib.rs"]
    Global["GlobalArgs crates/uv-cli/src/lib.rs"]
    Settings["ConfigDiscovery / EnvironmentOptions crates/uv/src/lib.rs"]
    Dispatch["Commands match crates/uv-cli/src/lib.rs"]
    Handlers["commands module crates/uv/src/commands/mod.rs"]

    Run --> Parse
    Parse --> CliStruct
    CliStruct --> TopLevel
    TopLevel --> Global
    Run --> Settings
    Run --> Dispatch
    Dispatch --> Handlers
```

Sources: [crates/uv-cli/src/lib.rs:84-90](), [crates/uv/src/lib.rs:134-200](), [crates/uv/src/commands/mod.rs:13-78]()

---

## Core CLI Entities

The user-facing interface is modeled via several primary structs defined using `clap`:

| Entity (Code)       | CLI Role                                      | File Reference                        |
|---------------------|-----------------------------------------------|-------------------------------------|
| `Cli`               | Root command parser and entry point            | [crates/uv-cli/src/lib.rs:84-90]()  |
| `TopLevelArgs`      | Common CLI arguments applicable across commands| [crates/uv-cli/src/lib.rs:92-128]() |
| `GlobalArgs`        | Cross-cutting flags like verbosity and managed python preferences | [crates/uv-cli/src/lib.rs:130-188]()|
| `Commands`          | Enumeration covering all top-level CLI commands | [crates/uv-cli/src/lib.rs:85]()     |

Sources: [crates/uv-cli/src/lib.rs:84-188]()

---

## Command Structure and Namespaces

uv organizes its functionality into distinct namespaces (e.g., `uv pip`, `uv python`, `uv tool`, `uv auth`) alongside flattened project management commands (e.g., `uv run`, `uv add`, `uv sync`, `uv init`) for rapid execution.

### Diagram: Command Namespace Mapping to Code Modules

```mermaid
graph TD
    CommandsEnum["Commands enum crates/uv-cli/src/lib.rs"]
    
    CommandsEnum --> PipNs["PipNamespace crates/uv-cli/src/lib.rs"]
    CommandsEnum --> PythonNs["PythonNamespace crates/uv-cli/src/lib.rs"]
    CommandsEnum --> ToolNs["ToolNamespace crates/uv-cli/src/lib.rs"]
    CommandsEnum --> AuthNs["AuthNamespace crates/uv-cli/src/lib.rs"]
    CommandsEnum --> ProjectNs["ProjectCommand crates/uv-cli/src/lib.rs"]

    PipNs --> PipMod["uv_pip_commands crates/uv/src/commands/mod.rs"]
    PythonNs --> PythonMod["uv_python_commands crates/uv/src/commands/mod.rs"]
    ToolNs --> ToolMod["uv_tool_commands crates/uv/src/commands/mod.rs"]
    AuthNs --> AuthMod["auth module crates/uv/src/commands/mod.rs"]
    ProjectNs --> ProjectMod["uv_project_commands crates/uv/src/commands/mod.rs"]
```

Sources: [crates/uv-cli/src/lib.rs:85](), [crates/uv/src/commands/mod.rs:13-78]()

---

## Settings and Configuration

uv implements a robust configuration hierarchy ranging from system-wide options down to explicit command-line arguments. Each configuration layer implements the `Combine` trait [crates/uv-settings/src/combine.rs:25-37](), allowing lower-priority values to be overridden by higher-priority inputs (such as project `uv.toml` [crates/uv-settings/src/lib.rs:106-166](), environment variables [crates/uv-static/src/env_vars.rs:1-142](), or CLI flags).

For detailed mechanics of configuration discovery, loading, and merging, see [Settings and Configuration](#2.2).

Sources: [crates/uv-settings/src/combine.rs:25-37](), [crates/uv-settings/src/lib.rs:106-166](), [crates/uv-static/src/env_vars.rs:1-142]()

---

## Preview Features

Experimental features are gated behind a preview system. Users can enable preview behavior globally via flags or environment variables [crates/uv/src/lib.rs:180-181](). Individual features are checked at runtime to allow safe iteration on upcoming capabilities.

For a complete list of current preview features and stabilization timelines, see [Preview Features](#2.3).

Sources: [crates/uv/src/lib.rs:180-181]()

---

## Summary and Navigation

This page provided a high-level overview of the CLI system, command namespaces, configuration layering, and preview gating. For comprehensive technical details, please refer to the child pages:

- [CLI Architecture and Parsing](#2.1) — Detailed usage of `clap` parsing and argument flow.
- [Settings and Configuration](#2.2) — Deep dive into the configuration hierarchy and the `Combine` trait.
- [Preview Features](#2.3) — Documentation of experimental feature gating.

---

_End of page._

# Sources

- [crates/uv-cli/src/lib.rs:10]()
- [crates/uv-cli/src/lib.rs:84-90]()
- [crates/uv-cli/src/lib.rs:92-128]()
- [crates/uv-cli/src/lib.rs:130-188]()
- [crates/uv/src/lib.rs:134-200]()
- [crates/uv/src/commands/mod.rs:13-78]()
- [crates/uv-settings/src/combine.rs:25-37]()
- [crates/uv-settings/src/lib.rs:106-166]()
- [crates/uv-static/src/env_vars.rs:1-142]()

---

