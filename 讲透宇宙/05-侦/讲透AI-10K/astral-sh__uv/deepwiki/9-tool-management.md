<!-- source: DeepWiki mcp.deepwiki.com · repo astral-sh/uv · page 9 Tool Management · fetched 2026-11-19 -->

# Tool Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/uv-dispatch/Cargo.toml](crates/uv-dispatch/Cargo.toml)
- [crates/uv-test/src/path.rs](crates/uv-test/src/path.rs)
- [crates/uv-tool/Cargo.toml](crates/uv-tool/Cargo.toml)
- [crates/uv-tool/src/lib.rs](crates/uv-tool/src/lib.rs)
- [crates/uv-tool/src/tool.rs](crates/uv-tool/src/tool.rs)
- [crates/uv-virtualenv/Cargo.toml](crates/uv-virtualenv/Cargo.toml)
- [crates/uv-virtualenv/src/lib.rs](crates/uv-virtualenv/src/lib.rs)
- [crates/uv-virtualenv/src/virtualenv.rs](crates/uv-virtualenv/src/virtualenv.rs)
- [crates/uv/tests/python/venv.rs](crates/uv/tests/python/venv.rs)
- [crates/uv/tests/sync/centralized_project_envs.rs](crates/uv/tests/sync/centralized_project_envs.rs)
- [docs/concepts/python-versions.md](docs/concepts/python-versions.md)
- [docs/concepts/tools.md](docs/concepts/tools.md)
- [docs/guides/install-python.md](docs/guides/install-python.md)
- [docs/guides/projects.md](docs/guides/projects.md)
- [docs/guides/scripts.md](docs/guides/scripts.md)
- [docs/guides/tools.md](docs/guides/tools.md)
- [docs/index.md](docs/index.md)

</details>



The tool management system in `uv` provides high-performance functionality for installing, running, and managing Python command-line tools in isolated environments, serving as a drop-in, highly optimized alternative to `pipx` [crates/uv-tool/src/lib.rs:31-36](). Tools can be installed persistently via `uv tool install` or executed ephemerally via `uv tool run` (and its alias `uvx`), ensuring that package dependencies remain sandboxed and do not conflict with project or system environments.

This parent page outlines the high-level architecture and core concepts of tool management. For deep technical details on installation workflows, executable management, and entrypoint handling, see [Tool Installation and Execution](#9.1). For details on environment lifecycles, upgrades, uninstallation, listing, and auditing, see [Tool Environment Management](#9.2).

Sources: [crates/uv-tool/src/lib.rs:31-36]()

## Comparison to `pipx`

While sharing similar user-facing workflows with `pipx`, `uv` leverages its global cache, content-addressed storage, and universal resolution engine to accelerate tool operations significantly:

| Feature | `uv` Tools | `pipx` |
|---------|----------|------|
| **Persistent Installation** | `uv tool install <package>` | `pipx install <package>` |
| **Ephemeral Execution** | `uv tool run <command>` / `uvx <command>` | `pipx run <command>` |
| **Upgrade** | `uv tool upgrade [<package>]` | `pipx upgrade [<package>]` |
| **Environment Caching** | Content-addressed caching and reuse for ephemeral runs and persistent installs | No caching for ephemeral `run` |
| **Performance** | Up to 10-100x faster resolution and installation via caching and lockfile usage | Standard `pip` resolution and installation speed |
| **Additional Dependencies** | Supports `--with <package>` for both install and run to add dependencies | Supports `--with` for install only |
| **Python Version Selection** | `--python <version>` option with robust interpreter discovery | `--python <version>` option |
| **Tool Auditing** | `uv tool audit` | Not natively supported |

Sources: [crates/uv-tool/src/lib.rs:133-140]()

## Core Concepts

### Tools

A tool in the `uv` ecosystem is a Python package that provides command-line executables. Each tool is installed into an isolated virtual environment and represented by the `Tool` struct [crates/uv-tool/src/tool.rs:15-37](). The `Tool` structure tracks user-requested requirements (the target package plus any supplementary packages supplied via `--with`), version constraints, overrides, and executable entrypoints [crates/uv-tool/src/tool.rs:15-37]().

Sources: [crates/uv-tool/src/tool.rs:15-37]()

### Environments

Tools execute within isolated Python environments managed by the `ToolEnvironment` struct, which wraps a `PythonEnvironment` and associates it with a target `PackageName` [crates/uv-tool/src/lib.rs:31-36](). Persistent tools reside under the directory configured by `InstalledTools::from_settings()` [crates/uv-tool/src/lib.rs:133-140](), whereas ephemeral runs leverage content-addressed cache buckets.

Sources: [crates/uv-tool/src/lib.rs:31-36](), [crates/uv-tool/src/lib.rs:133-140]()

### Receipts

Each installed persistent tool environment maintains a `uv-receipt.toml` metadata file [crates/uv-tool/src/lib.rs:173](). This file stores a serialized record of installed packages, versions, and installation options tracked via the `ToolReceipt` struct [crates/uv-tool/src/lib.rs:24](), enabling verification and reproducible reinstallation or auditing.

Sources: [crates/uv-tool/src/lib.rs:24](), [crates/uv-tool/src/lib.rs:173]()

### Entrypoints

Tools expose command-line binaries via standard Python package entrypoints, modeled as `ToolEntrypoint` [crates/uv-tool/src/tool.rs:111-117](). During installation, `uv` processes these entrypoints and creates executable wrappers or trampolines in the user's binary directory.

Sources: [crates/uv-tool/src/tool.rs:111-117]()

## System Architecture

The following diagram maps high-level user tool operations to their corresponding internal code entities in the codebase.

Diagram: Tool Management Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TN["ToolInstallation"]
        TRun["ToolExecution"]
        TUp["ToolUpgrade"]
    end
    
    subgraph "CodeEntitySpace"
        IT["InstalledTools"]
        TE["ToolEnvironment"]
        T["Tool"]
        TR["ToolReceipt"]
        TEP["ToolEntrypoint"]
    end
    
    TN --> IT
    TN --> TR
    TRun --> TE
    TUp --> IT
    IT --> T
    T --> TEP
```

Sources: [crates/uv-tool/src/lib.rs:24-36](), [crates/uv-tool/src/tool.rs:15-37](), [crates/uv-tool/src/lib.rs:114-119]()

## Tool Operations Overview

- **Installation (`uv tool install`)**: Installs a tool persistently by resolving dependencies, creating a dedicated virtual environment, and recording a receipt. For full details, see [Tool Installation and Execution](#9.1).
- **Execution (`uv tool run` / `uvx`)**: Executes a tool in an ephemeral or cached environment, supporting transient dependencies via `--with`. For full details, see [Tool Installation and Execution](#9.1).
- **Environment Operations (Upgrade, Uninstall, List, Audit)**: Manages updates, removal of persistent environments, listing installed tools, and inspecting security/version status. For full details, see [Tool Environment Management](#9.2).

Sources: [crates/uv-tool/src/lib.rs:133-140]()

## Storage Organization

The following diagram connects filesystem paths and storage structures to the Rust components responsible for parsing and managing them.

Diagram: Storage and Code Entities

```mermaid
graph TB
    subgraph "FileSystemSpace"
        ToolDir["UV_TOOL_DIR/<package-name>/"]
        ReceiptFile["uv-receipt.toml"]
    end
    
    subgraph "CodeEntitySpace"
        IT["InstalledTools"]
        TR["ToolReceipt"]
        T["Tool"]
    end
    
    IT -->|"manages"| ToolDir
    IT -->|"reads/writes"| ReceiptFile
    TR -->|"serializes"| ReceiptFile
    IT -->|"inspects"| T
```

Sources: [crates/uv-tool/src/lib.rs:114-173](), [crates/uv-tool/src/tool.rs:15-37]()

---

## Child Pages

- [Tool Installation and Execution](#9.1) — Document tool install, tool run, and uvx: entrypoint handling, receipt tracking, and executable management
- [Tool Environment Management](#9.2) — Explain tool environments: persistent vs ephemeral, upgrade/uninstall/list/audit operations, locks, and conflict resolution

---

