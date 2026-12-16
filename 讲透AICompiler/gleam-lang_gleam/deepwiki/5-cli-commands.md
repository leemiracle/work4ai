<!-- source: DeepWiki mcp.deepwiki.com · repo gleam-lang/gleam · page 5 CLI Commands · fetched 2026-11-17 -->

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [changelog/v1.1.md](changelog/v1.1.md)
- [changelog/v1.12.md](changelog/v1.12.md)
- [changelog/v1.13.md](changelog/v1.13.md)
- [changelog/v1.3.md](changelog/v1.3.md)
- [changelog/v1.5.md](changelog/v1.5.md)
- [changelog/v1.6.md](changelog/v1.6.md)
- [compiler-cli/src/add.rs](compiler-cli/src/add.rs)
- [compiler-cli/src/lib.rs](compiler-cli/src/lib.rs)
- [compiler-cli/src/remove.rs](compiler-cli/src/remove.rs)
- [compiler-cli/test/hello_world/gleam.toml](compiler-cli/test/hello_world/gleam.toml)
- [compiler-core/src/analyse/imports.rs](compiler-core/src/analyse/imports.rs)
- [compiler-core/src/derivation_tree.rs](compiler-core/src/derivation_tree.rs)
- [compiler-core/src/lib.rs](compiler-core/src/lib.rs)
- [compiler-core/src/reference.rs](compiler-core/src/reference.rs)
- [compiler-core/src/version.rs](compiler-core/src/version.rs)
- [compiler-wasm/README.md](compiler-wasm/README.md)
- [docs/compiler/README.md](docs/compiler/README.md)
- [docs/incident-response-plan.md](docs/incident-response-plan.md)
- [docs/threat-model.md](docs/threat-model.md)
- [images/lucy.png](images/lucy.png)
- [language-server/src/code_action.rs](language-server/src/code_action.rs)
- [language-server/src/engine.rs](language-server/src/engine.rs)
- [language-server/src/lib.rs](language-server/src/lib.rs)
- [language-server/src/reference.rs](language-server/src/reference.rs)
- [language-server/src/rename.rs](language-server/src/rename.rs)
- [language-server/src/tests/action.rs](language-server/src/tests/action.rs)
- [language-server/src/tests/document_highlight.rs](language-server/src/tests/document_highlight.rs)
- [language-server/src/tests/reference.rs](language-server/src/tests/reference.rs)
- [language-server/src/tests/rename.rs](language-server/src/tests/rename.rs)

</details>



This page provides an overview of the command-line interface (CLI) provided by the `gleam-cli` crate. The CLI is the primary user-facing interface for interacting with the Gleam compiler, build system, and package manager. It provides commands for building projects, managing dependencies, publishing packages, generating documentation, and more.

For detailed information about specific command categories, see:
- Build and run operations: [Build and Run Commands](#5.1)
- Package dependency management: [Dependency Management Commands](#5.2)
- Creating new projects: [Project Creation](#5.3)
- Publishing to Hex.pm: [Publishing Packages](#5.4)
- HTML documentation: [Documentation Generation](#5.5)
- Code formatting and exports: [Format and Export Commands](#5.6)

## CLI Architecture

The Gleam CLI is implemented in the `compiler-cli` crate. It uses the `clap` crate with derive macros to define the command-line interface structure, including arguments and subcommands [compiler-cli/src/lib.rs:135-150]().

| Component | Role |
|-------|---------|
| `Command` | Enum defining all available subcommands (Build, Check, Publish, etc.) [compiler-cli/src/lib.rs:151-160]() |
| `UpdateOptions` | Configuration for dependency updates [compiler-cli/src/lib.rs:104-110]() |
| `TreeOptions` | Configuration for viewing dependency trees [compiler-cli/src/lib.rs:112-133]() |

Sources: [compiler-cli/src/lib.rs:104-160]()

## Natural Language to Code Entity Mapping

The following diagram maps high-level developer tasks to the specific Rust modules and functions within `compiler-cli` that implement them.

```mermaid
graph LR
    subgraph "Developer Task"
        TaskNew["Create Project"]
        TaskRun["Execute Code"]
        TaskPub["Publish to Hex"]
        TaskDep["Manage Deps"]
        TaskFix["Fix Deprecations"]
    end

    subgraph "Code Entity (compiler-cli/src/)"
        ModNew["new.rs<br/>Creator::run"]
        ModRun["run::command"]
        ModPub["publish::command"]
        ModAdd["add::command"]
        ModFix["fix::command"]
    end

    TaskNew --> ModNew
    TaskRun --> ModRun
    TaskPub --> ModPub
    TaskDep --> ModAdd
    TaskFix --> ModFix
```

Sources: [compiler-cli/src/lib.rs:62-85](), [compiler-cli/src/add.rs:20-102](), [compiler-cli/src/lib.rs:151-241]()

## Command Execution Flow

Most CLI commands follow a standard lifecycle: validating project configuration via `root_config`, ensuring dependencies are resolved, and then performing the requested action.

### System Architecture: CLI Dispatcher

This diagram illustrates how a command flows from the user into the internal logic of the compiler, using `gleam add` as an example for dependency management.

```mermaid
flowchart TD
    User["User: 'gleam add package'"]
    Dispatcher["compiler-cli Dispatcher"]
    
    subgraph "Logic Execution"
        AddCmd["add::command"]
        Config["config::root_config"]
        Resolve["dependencies::resolve_and_download"]
        WriteConfig["fs::write (gleam.toml)"]
    end

    User --> Dispatcher
    Dispatcher --> AddCmd
    AddCmd --> Config
    AddCmd --> Resolve
    Resolve --> WriteConfig
```

Sources: [compiler-cli/src/add.rs:20-42](), [compiler-cli/src/add.rs:98-99](), [compiler-cli/src/lib.rs:87-88]()

## Configuration and State

The CLI interacts with several configuration and state files defined in the `ProjectPaths` struct:

| File | Code Reference | Purpose |
|------|--------|---------|
| `gleam.toml` | `paths.root_config()` | Root package configuration [compiler-cli/src/add.rs:45-45]() |
| `manifest.toml` | `paths.manifest()` | Locked dependency versions [compiler-cli/src/add.rs:46-46]() |

Sources: [compiler-cli/src/add.rs:45-46](), [compiler-core/src/lib.rs:89-89]()

## Core Subsystems

### Dependency Management
The CLI manages dependencies by updating `gleam.toml` and `manifest.toml`. 
- **Adding**: `add::command` parses specifiers, resolves versions using the manifest, and updates the configuration with version ranges (e.g., `>= 1.2.3 and < 2.0.0`) [compiler-cli/src/add.rs:20-68]().
- **Removing**: `remove::command` handles the cleanup of dependencies from the project configuration.

### Hex.pm Integration
Gleam integrates with Hex.pm for package distribution.
- **Publishing**: `Publish` command allows users to push their projects to Hex, with options to `replace` existing releases [compiler-cli/src/lib.rs:191-198]().
- **Retirement**: Support for retiring packages with specific reasons like `Security` or `Deprecated` [compiler-cli/src/lib.rs:99-99]().

### Project Maintenance
- **Fix**: The `gleam fix` command helps automate the migration of code, such as updating deprecated syntax [compiler-cli/src/lib.rs:72-72]().
- **Docs**: `gleam docs` handles HTML documentation generation, supporting configuration for repository links and custom pages [compiler-cli/src/lib.rs:200-227]().

Sources: [compiler-cli/src/add.rs:20-102](), [compiler-cli/src/lib.rs:151-241](), [compiler-core/src/lib.rs:108-109]()

---

