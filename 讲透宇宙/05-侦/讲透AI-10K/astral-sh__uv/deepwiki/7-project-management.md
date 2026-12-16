<!-- source: DeepWiki mcp.deepwiki.com · repo astral-sh/uv · page 7 Project Management · fetched 2026-11-19 -->

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-environment-operations/src/install_target.rs](crates/uv-environment-operations/src/install_target.rs)
- [crates/uv-lock-operations/src/lock_target.rs](crates/uv-lock-operations/src/lock_target.rs)
- [crates/uv-project-commands/src/run.rs](crates/uv-project-commands/src/run.rs)
- [crates/uv-project-commands/src/sync.rs](crates/uv-project-commands/src/sync.rs)
- [crates/uv-requirements/src/script.rs](crates/uv-requirements/src/script.rs)
- [docs/concepts/projects/init.md](docs/concepts/projects/init.md)
- [docs/concepts/projects/workspaces.md](docs/concepts/projects/workspaces.md)

</details>



## Purpose and Scope

This page provides a high-level overview of uv's project management system, which implements modern Python project workflows centered around `pyproject.toml` [crates/uv-workspace/src/pyproject.rs:76-94]() and `uv.lock`. The system manages the complete project lifecycle: initialization, dependency management, locking, and synchronization.

Project management coordinates across several uv subsystems:
- For project command implementations, see [Project Commands](#7.1)
- For lockfile structures and universal resolution, see [Lockfile Management](#7.2)
- For dependency additions, removals, and TOML manipulation via `PyProjectTomlMut`, see [Dependency Operations](#7.3)
- For multi-package workspace structures and discovery, see [Workspace Support](#7.4)

Sources: [crates/uv-workspace/src/pyproject.rs:76-94]()

## Project Lifecycle Overview

uv's project management system orchestrates the stages of a Python project lifecycle. The flow moves from initial project setup, through dependency editing, locking resolved dependencies, synchronizing with virtual environments, to project execution [docs/concepts/projects/init.md:1-25] [docs/concepts/projects/workspaces.md:1-17].

Diagram: Project Lifecycle Flow
```mermaid
graph LR
    Init[""init::init()""] --> AddRemove[""add::add() / remove::add()""]
    AddRemove --> Lock[""lock::lock()""]
    Lock --> Sync[""sync::sync()""]
    Sync --> Run[""run::run()""]
    Run --> AddRemove

    Init -.creates.-> PyProject[""pyproject.toml""]
    AddRemove -.updates.-> PyProject
    Lock -.generates.-> LockFile[""uv.lock""]
    Sync -.installs.-> Venv["".venv/""]
    Run -.executes.-> Venv
```
Sources: [docs/concepts/projects/init.md:1-25](), [docs/concepts/projects/workspaces.md:1-17](), [crates/uv-project-commands/src/run.rs:90-128]()

| Stage                | Command            | Primary Function                   | Key Output                   |
|----------------------|--------------------|----------------------------------|------------------------------|
| Initialization       | `uv init`          | Create project structure          | `pyproject.toml` with `[project]` table |
| Dependency Management | `uv add`, `uv remove` | Modify dependency declarations | Updated `pyproject.toml`      |
| Locking               | `uv lock`          | Resolve dependencies to locked versions | `uv.lock` with pinned versions and hashes |
| Synchronization       | `uv sync`          | Install the resolved packages     | Virtual environment (`.venv/`) with installed packages |
| Execution             | `uv run`           | Run commands within project environment | Process execution           |

Sources: [docs/concepts/projects/init.md:1-50](), [docs/concepts/projects/workspaces.md:1-20]()

## System Architecture

The project management subsystem integrates several components to discover project structure via `VirtualProject` [crates/uv-workspace/src/workspace.rs:37-46](), safely update dependency declarations, resolve and lock dependencies universally via `LockTarget` [crates/uv-lock-operations/src/lock_target.rs:34-51](), and synchronize environments via `InstallTarget` [crates/uv-environment-operations/src/install_target.rs:31-67]().

Key architectural elements:
- **Workspace and Project Discovery**: `DiscoveredProject::discover` determines project structure and membership based on `pyproject.toml` and workspace metadata [crates/uv-project-commands/src/sync.rs:115-124]().
- **Safe TOML Mutation**: `PyProjectTomlMut` enables programmatic adds/removes of dependencies while preserving formatting and comments.
- **Lock Operations**: `LockTarget` represents entities (`Workspace` or `Pep723Script`) that can be resolved into a lockfile [crates/uv-lock-operations/src/lock_target.rs:34-51]().
- **Sync Operations**: `InstallTarget` handles targets installed from a lockfile into a `ProjectEnvironment` [crates/uv-environment-operations/src/install_target.rs:31-67]().
- **Metadata Lowering**: `script_specification` translates dependency specifications and sources into concrete requirements [crates/uv-requirements/src/script.rs:36-43]().

Diagram: Project Subsystem Entity Mapping
```mermaid
graph TB
    subgraph Discovery[""Workspace Discovery Module workspace.rs""]
    VP[""VirtualProject""]
    WS[""Workspace""]
    Cache[""WorkspaceCache""]
    end

    subgraph Operations[""Project Command Subsystem sync.rs""]
    Sync[""sync::sync()""]
    Run[""run::run()""]
    end

    subgraph CoreEntities[""Core Data Structures pyproject.rs""]
    PTM[""PyProjectTomlMut""]
    LT[""LockTarget""]
    IT[""InstallTarget""]
    end

    VP --> WS
    WS --> Cache
    Sync --> IT
    Run --> LT
    IT --> LT
    PTM --> WS
```
Sources: [crates/uv-workspace/src/workspace.rs:37-46](), [crates/uv-lock-operations/src/lock_target.rs:34-51](), [crates/uv-environment-operations/src/install_target.rs:31-67](), [crates/uv-project-commands/src/sync.rs:115-124]()

---

## Sub-Topics and Child Pages

### 7.1 Project Commands

uv exposes a rich set of project-related commands within its project module. These commands cover the entire lifecycle of a project:

- **Initialization**: `uv init` creates the initial `pyproject.toml` with appropriate tables [docs/concepts/projects/init.md:1-25]().
- **Dependency Management**: `uv add` and `uv remove` safely mutate dependency declarations in `pyproject.toml`.
- **Lockfile Management**: `uv lock` resolves dependencies and generates `uv.lock`.
- **Environment Synchronization**: `uv sync` installs packages according to the lockfile, ensuring local environments match the resolved state [crates/uv-project-commands/src/sync.rs:54-85]().
- **Execution**: `uv run` runs commands or scripts inside the project environment [crates/uv-project-commands/src/run.rs:90-128]().
- Additional commands for export, auditing, formatting, upgrading, and inspecting dependencies are also available.

For comprehensive command details and interactions with `pyproject.toml`, see [Project Commands](#7.1).

Sources: [docs/concepts/projects/init.md:1-50](), [crates/uv-project-commands/src/sync.rs:54-85](), [crates/uv-project-commands/src/run.rs:90-128]()

### 7.2 Lockfile Management

The lockfile `uv.lock` encodes a fully pinned dependency graph generated via universal resolution. It records:

- Precise version pins, hashes, and source metadata for each dependency.
- Platform-agnostic metadata to support reproducible installs across different Python platforms and versions.
- Metadata about dependency groups and environments to support multi-target resolution.
- Verification of Python version and platform compatibility against the lockfile.

The `Lock` struct and associated helpers handle reading, writing, validation, and exporting lock data in various formats like `requirements.txt`, `pylock.toml`, and SBOM (Software Bill of Materials).

For in-depth details on lockfile format, resolution, locking modes, updates, and exports, see [Lockfile Management](#7.2).

Sources: [docs/concepts/projects/workspaces.md:1-20](), [crates/uv-lock-operations/src/lock_target.rs:34-51]()

### 7.3 Dependency Operations

Adding or removing dependencies modifies the `pyproject.toml` contents safely and systematically through `PyProjectTomlMut`, which supports:

- Maintaining original formatting, comments, and TOML structure while applying edits.
- Managing standard, development, optional, and group dependencies per PEP 735.
- Handling various source specifications (`ToolUvSources`, PyPI, Git, path, editable) [docs/concepts/projects/workspaces.md:60-89]().
- Managing upgrade options and package selection restrictions.

This subsystem ensures dependency declarations remain consistent and valid before triggering a lock or sync.

For specifics about dependency parsing, source handling, and TOML mutation logic, see [Dependency Operations](#7.3).

Sources: [docs/concepts/projects/workspaces.md:60-89](), [crates/uv-requirements/src/script.rs:36-43]()

### 7.4 Workspace Support

uv supports Cargo-style workspaces for multi-package Python projects [docs/concepts/projects/workspaces.md:1-15], with features such as:

- Workspace member discovery via glob patterns and heuristics.
- Tracking a workspace root with shared dependencies and a single unified lockfile [docs/concepts/projects/workspaces.md:10-17].
- Lowering complex workspace metadata into standardized data consumable by other subsystems.
- Workspace-enabled commands respect shared state and resolve dependencies in workspace context.

Workspaces enable efficient development and consistent environments for larger codebases with multiple interrelated packages.

For detailed workspace root discovery, member management, metadata, and the `uv workspace` subcommands, see [Workspace Support](#7.4).

Sources: [docs/concepts/projects/workspaces.md:1-50](), [crates/uv-workspace/src/workspace.rs:37-46]()

---

This completes the high-level overview of uv's Project Management domain, covering how it initializes projects, manages dependencies and lockfiles, synchronizes environments, and supports multi-package workspaces. For detailed technical descriptions and usage, please refer to the specific child pages listed above.

---

