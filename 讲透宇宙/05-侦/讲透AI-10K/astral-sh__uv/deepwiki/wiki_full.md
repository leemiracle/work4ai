# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [crates/uv-build/Cargo.toml](crates/uv-build/Cargo.toml)
- [crates/uv-build/pyproject.toml](crates/uv-build/pyproject.toml)
- [crates/uv-version/Cargo.toml](crates/uv-version/Cargo.toml)
- [crates/uv/Cargo.toml](crates/uv/Cargo.toml)
- [docs/concepts/authentication/cli.md](docs/concepts/authentication/cli.md)
- [docs/concepts/python-versions.md](docs/concepts/python-versions.md)
- [docs/concepts/tools.md](docs/concepts/tools.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/guides/index.md](docs/guides/index.md)
- [docs/guides/install-python.md](docs/guides/install-python.md)
- [docs/guides/integration/aws-lambda.md](docs/guides/integration/aws-lambda.md)
- [docs/guides/integration/bazel.md](docs/guides/integration/bazel.md)
- [docs/guides/integration/coiled.md](docs/guides/integration/coiled.md)
- [docs/guides/integration/dependabot.md](docs/guides/integration/dependabot.md)
- [docs/guides/integration/docker.md](docs/guides/integration/docker.md)
- [docs/guides/integration/fastapi.md](docs/guides/integration/fastapi.md)
- [docs/guides/integration/github.md](docs/guides/integration/github.md)
- [docs/guides/integration/index.md](docs/guides/integration/index.md)
- [docs/guides/integration/jupyter.md](docs/guides/integration/jupyter.md)
- [docs/guides/integration/marimo.md](docs/guides/integration/marimo.md)
- [docs/guides/integration/pre-commit.md](docs/guides/integration/pre-commit.md)
- [docs/guides/integration/renovate.md](docs/guides/integration/renovate.md)
- [docs/guides/projects.md](docs/guides/projects.md)
- [docs/guides/scripts.md](docs/guides/scripts.md)
- [docs/guides/tools.md](docs/guides/tools.md)
- [docs/index.md](docs/index.md)
- [docs/reference/contributing.md](docs/reference/contributing.md)
- [docs/reference/index.md](docs/reference/index.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)

</details>





## Purpose and Scope

This document provides a high-level introduction to **uv**, a Python package and project manager written in Rust [crates/uv/Cargo.toml:1-4](), [pyproject.toml:5-8](). It explains the system's purpose, architecture, key subsystems, and how the codebase is organized [README.md:21-42](). This page serves as an entry point for understanding the entire uv system.

For detailed information on specific subsystems:
- High-level design, layered architecture, and Rust workspace structure: see [System Architecture](#1.1)
- Fundamental concepts including lockfiles, workspaces, universal resolution, and Python management: see [Core Concepts](#1.2)
- CLI structure and command parsing: see [CLI Architecture and Parsing](#2.1)
- Dependency resolution: see [PubGrub Resolver](#3.1)
- Distribution handling: see [Distribution Pipeline](#4)
- Installation system: see [Installation System](#5)
- Python environment management: see [Python Environment Management](#6)
- Project management: see [Project Management](#7)
- Pip-compatible interface: see [Pip-Compatible Interface](#8)
- Tool management: see [Tool Management](#9)
- Authentication and security: see [Authentication and Security](#10)
- Build backend and frontend: see [Build Backend](#13)

Sources: [README.md:1-45](), [crates/uv/Cargo.toml:1-4](), [pyproject.toml:5-8]()

## What is uv?

**uv** is an extremely fast Python package and project manager that consolidates the functionality of multiple Python tools into a single binary [crates/uv/Cargo.toml:1-4](), [README.md:23-24](). It is written in Rust and designed to be significantly faster than traditional Python packaging tools [README.md:7-13]().

### Core capabilities:
- **Package Management**: Dependency resolution and installation (replacing `pip` and `pip-tools`) [README.md:23-25](), [README.md:225-231]().
- **Project Management**: Lifecycle management with a universal lockfile and workspace support (replacing `poetry` and `rye`) [README.md:26-27](), [README.md:87-116]().
- **Python Management**: Installation and switching of Python versions (replacing `pyenv`) [README.md:30](), [README.md:185-223]().
- **Tool Management**: Execution and installation of tools published as Python packages (replacing `pipx`) [README.md:31](), [README.md:147-183]().
- **Environment Management**: Virtual environment creation (replacing `virtualenv`) [README.md:23](), [README.md:225-231]().
- **Building & Publishing**: Native build backend (`uv-build-backend`) and publishing capabilities (replacing `build` and `twine`) [README.md:120-121](), [crates/uv/Cargo.toml:22]().

### Key characteristics:
- **Single Binary**: A standalone Rust binary requiring no Python runtime for core operations [README.md:38-39]().
- **Global Cache**: Content-addressed storage for cross-project dependency deduplication [README.md:36-37]().
- **Universal Lockfiles**: `uv.lock` files that support multiple platforms and environments simultaneously [README.md:26-27]().
- **High Performance**: 10-100x faster than `pip` through aggressive caching and parallelized Rust implementation [README.md:25]().
- **Standards Compliant**: Support for PEP 440, 508, 517, 621, 625 (source distributions), 723 (inline script metadata), and 751 [README.md:28-29](), [CHANGELOG.md:14-16]().

Sources: [README.md:1-45](), [pyproject.toml:5-35](), [crates/uv/Cargo.toml:1-4](), [CHANGELOG.md:6-18]()

## Architecture Overview

uv is organized as a Rust workspace containing over 50 crates that implement distinct layers and subsystems [crates/uv/Cargo.toml:17-69](). The architecture follows a layered design with clear separation between user-facing interfaces and low-level services.

Diagram: System Components and Code Entities
```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["uv_crate_crates_uv"]
        CLI_LIB["uv_cli_crate"]
        FLAGS["uv_flags_crate"]
    end

    subgraph "Command Layer"
        COMMANDS["command_handlers_crates_uv_src_commands"]
        PIP_CMDS["uv_pip_commands"]
        PROJECT_CMDS["uv_project_commands"]
        TOOL_CMDS["uv_tool_commands"]
        PYTHON_CMDS["uv_python_commands"]
    end

    subgraph "Core Services"
        RESOLVER["uv_resolver_crate"]
        DISTRIBUTION["uv_distribution_crate"]
        CACHE["uv_cache_crate"]
        INSTALLER["uv_installer_crate"]
        CLIENT["uv_client_crate"]
    end

    subgraph "Python Management"
        PY_DISCOVERY["uv_python_discovery_crate"]
        VENV_MGMT["uv_virtualenv_crate"]
    end

    subgraph "Supporting Infrastructure"
        AUTH["uv_auth_crate"]
        CONFIG["uv_settings_crate"]
        WORKSPACE["uv_workspace_crate"]
        GIT["uv_git_crate"]
    end

    CLI --> CLI_LIB
    CLI_LIB --> FLAGS
    CLI --> COMMANDS
    COMMANDS --> PIP_CMDS
    COMMANDS --> PROJECT_CMDS
    COMMANDS --> TOOL_CMDS
    COMMANDS --> PYTHON_CMDS

    PIP_CMDS --> RESOLVER
    PROJECT_CMDS --> RESOLVER
    TOOL_CMDS --> RESOLVER

    RESOLVER --> DISTRIBUTION
    RESOLVER --> CLIENT
    DISTRIBUTION --> CACHE
    DISTRIBUTION --> INSTALLER
    DISTRIBUTION --> GIT
    CLIENT --> AUTH

    PYTHON_CMDS --> PY_DISCOVERY
    PYTHON_CMDS --> VENV_MGMT
    PROJECT_CMDS --> WORKSPACE

    COMMANDS --> CONFIG
    CLIENT --> CONFIG
    RESOLVER --> CONFIG
```

Sources: [crates/uv/Cargo.toml:17-69](), [Cargo.lock:238-250]()

For a detailed breakdown of crate boundaries and data flow, see [System Architecture](#1.1).

Sources: [crates/uv/Cargo.toml:17-69](), [Cargo.lock:238-250]()

## Main Entry Point and Command Dispatch

The `uv` crate serves as the primary binary entry point [crates/uv/Cargo.toml:2](). It uses the `clap` crate for parsing command-line arguments and dispatching commands [crates/uv/Cargo.toml:81]().

Diagram: Command Dispatch Flow
```mermaid
graph LR
    MAIN_RS["crates_uv_src_main_rs"]
    CLI_ENUM["uv_cli_Commands_enum"]
    DISPATCH["uv_dispatch_crate"]

    MAIN_RS --> CLI_ENUM
    CLI_ENUM --> DISPATCH

    DISPATCH --> PIP_COMMANDS["uv_pip_commands"]
    DISPATCH --> PROJECT_COMMANDS["uv_project_commands"]
    DISPATCH --> TOOL_COMMANDS["uv_tool_commands"]
    DISPATCH --> PYTHON_COMMANDS["uv_python_commands"]
    DISPATCH --> VENV_COMMAND["uv_virtualenv_crate"]
    DISPATCH --> AUTH_COMMAND["uv_auth_crate"]
```

Sources: [crates/uv/Cargo.toml:1-118]()

This layered dispatch design cleanly separates CLI parsing from command business logic, improving maintainability [crates/uv/Cargo.toml:17-69]().

Sources: [crates/uv/Cargo.toml:1-118]()

## Key Crates and Their Responsibilities

The workspace crates are specialized for core functions, enabling modular development and clarity [crates/uv/Cargo.toml:17-69]().

| Feature                       | Primary Crate(s)        | Purpose                                                          |
|------------------------------|------------------------|------------------------------------------------------------------|
| Command-line interface         | `uv-cli`, `uv`          | CLI parsing, command dispatch [crates/uv/Cargo.toml:27]()        |
| Dependency resolution          | `uv-resolver`           | PubGrub SAT-solving, universal resolution, marker environments [crates/uv/Cargo.toml:60]() |
| Package distribution          | `uv-distribution`       | Fetching packages, building wheels and sdists [crates/uv/Cargo.toml:33]() |
| Package installation          | `uv-installer`          | Generating installation plans, manipulating site-packages [crates/uv/Cargo.toml:41]() |
| Registry communication        | `uv-client`             | HTTP clients for PyPI Simple API and JSON API [crates/uv/Cargo.toml:28]() |
| Python interpreter management | `uv-python-interpreter` | Discovering Python interpreters, managing managed installations [crates/uv/Cargo.toml:19]() |
| Virtual environments          | `uv-virtualenv`         | Creating isolated virtual environments [crates/uv/Cargo.toml:70]() |
| Cache management              | `uv-cache`              | Content-addressed storage, HTTP cache layers [crates/uv/Cargo.toml:25]() |
| Authentication               | `uv-auth`, `uv-redacted`| Credential store, keyring integration, sensitive data handling [crates/uv/Cargo.toml:20](), [crates/uv/Cargo.toml:56]() |
| Configuration management     | `uv-settings`           | Multi-layer settings hierarchy, TOML configuration resolution [crates/uv/Cargo.toml:62]() |
| Workspace/project support    | `uv-workspace`          | Cargo-style workspace detection, metadata management [crates/uv/Cargo.toml:72]() |
| Build Backend                 | `uv-build-backend`      | Native PEP 517 build backend implementation [crates/uv/Cargo.toml:22]() |

Sources: [crates/uv/Cargo.toml:17-69](), [crates/uv-build/Cargo.toml:1-10]()

## Technology Stack

- **Language**: Entirely written in Rust for performance and safety [pyproject.toml:8](), [Cargo.lock:3-4]().
- **Async Runtime**: Powered by `tokio` [crates/uv/Cargo.toml:96]().
- **CLI Framework**: `clap` with derive macros [crates/uv/Cargo.toml:81]().
- **Networking**: `reqwest` for HTTP [crates/uv/Cargo.toml:141](), `uv-client` for package registry specifics [crates/uv/Cargo.toml:28]().
- **Serialization**: `serde` and `serde_json` for metadata [crates/uv/Cargo.toml:91-92](), `toml` for configuration [Cargo.lock:250-255]().
- **Dependency Resolution**: Based on `astral-pubgrub` [Cargo.lock:238-249]().

Sources: [crates/uv/Cargo.toml:1-118](), [Cargo.lock:238-249]()

## How uv Compares to Existing Python Tools

uv unifies and replaces multiple popular Python tools with one fast and comprehensive solution [README.md:23-37]().

Diagram: Tool Consolidation Mapping
```mermaid
graph TD
    U["uv_Rust_binary"]

    PIP["pip"]
    PIPTOOLS["pip_tools"]
    POETRY["poetry"]
    RYE["rye"]
    PYENV["pyenv"]
    PIPX["pipx"]
    VIRTUALENV["virtualenv"]
    TWINE["twine"]
    BUILD["build"]

    PIP & PIPTOOLS & POETRY & RYE -->|Dependency_management_lockfiles| U
    PYENV -->|Python_version_management| U
    VIRTUALENV -->|Virtual_env_creation| U
    PIPX -->|Tool_install_run| U
    BUILD & TWINE -->|Build_publish| U
```

Sources: [README.md:23-37]()

uv offers significantly enhanced speed (10-100x faster than pip) and a consistent interface [README.md:21-37]().

Sources: [README.md:23-37](), [README.md:87-116](), [README.md:185-223](), [README.md:147-183](), [README.md:225-231]()

## Distribution and Packaging

uv is available through diverse channels to maximize accessibility across platforms and usage scenarios [README.md:44-81]():

- **Standalone Installers**: Shell (`install.sh`) and PowerShell (`install.ps1`) scripts for direct binary installation [docs/getting-started/installation.md:7-46]().
- **PyPI**: Published as the `uv` package with prebuilt wheels [pyproject.toml:5-35]().
- **Docker**: Official images derived from Alpine and Debian [docs/guides/integration/docker.md:42-52]().
- **Package Managers**: Homebrew, Scoop, MacPorts, WinGet, and Cargo [docs/getting-started/installation.md:91-144]().

The standalone installer supports self-updating the binary via `axoupdater` [crates/uv/Cargo.toml:77-80]().

Sources: [README.md:44-81](), [docs/getting-started/installation.md:1-150](), [pyproject.toml:1-49](), [docs/guides/integration/docker.md:29-91](), [crates/uv/Cargo.toml:161-163]()

## Project Structure

The repository employs a standard Rust workspace organization emphasizing modular crates [crates/uv/Cargo.toml:17-69]():

```
uv/
├── crates/              # Rust workspace members
│   ├── uv/             # Main CLI binary crate
│   ├── uv-resolver/    # Dependency resolution logic
│   ├── uv-python/      # Python interpreter management
│   ├── uv-cli/         # CLI command definitions
│   ├── uv-distribution/ # Package fetching and building
│   ├── uv-installer/   # Installation logic
│   ├── uv-auth/        # Authentication system
│   ├── uv-settings/    # Settings management
│   ├── uv-workspace/   # Workspace detection and metadata
│   ├── uv-build-backend/ # PEP 517 build backend
│   └── ...             # Other specialized crates
├── docs/               # Documentation sources
├── python/             # Python wrapper and build backend
├── Cargo.lock          # Rust lockfile for dependencies
├── pyproject.toml      # Python package metadata and build config
└── CHANGELOG.md        # Release notes and history
```

For more on foundational concepts—such as lockfiles, universal resolution, workspaces, and Python version management—see [Core Concepts](#1.2).

Sources: [crates/uv/Cargo.toml:17-69](), [pyproject.toml:45-50](), [CHANGELOG.md:6-37]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-release.yml](.github/workflows/check-release.yml)
- [.github/workflows/publish-crates.yml](.github/workflows/publish-crates.yml)
- [.github/workflows/publish-mirror.yml](.github/workflows/publish-mirror.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Cargo.toml](Cargo.toml)
- [crates/uv-build-commands/src/lib.rs](crates/uv-build-commands/src/lib.rs)
- [crates/uv-build-frontend/Cargo.toml](crates/uv-build-frontend/Cargo.toml)
- [crates/uv-build-frontend/src/error.rs](crates/uv-build-frontend/src/error.rs)
- [crates/uv-build-frontend/src/lib.rs](crates/uv-build-frontend/src/lib.rs)
- [crates/uv-dispatch/src/lib.rs](crates/uv-dispatch/src/lib.rs)
- [crates/uv-environment-operations/Cargo.toml](crates/uv-environment-operations/Cargo.toml)
- [crates/uv-environment-operations/src/error.rs](crates/uv-environment-operations/src/error.rs)
- [crates/uv-environment-operations/src/lib.rs](crates/uv-environment-operations/src/lib.rs)
- [crates/uv-environment-operations/src/sync.rs](crates/uv-environment-operations/src/sync.rs)
- [crates/uv-extract/Cargo.toml](crates/uv-extract/Cargo.toml)
- [crates/uv-extract/src/error.rs](crates/uv-extract/src/error.rs)
- [crates/uv-extract/src/stream.rs](crates/uv-extract/src/stream.rs)
- [crates/uv-extract/src/sync.rs](crates/uv-extract/src/sync.rs)
- [crates/uv-project-commands/src/add.rs](crates/uv-project-commands/src/add.rs)
- [crates/uv-python-commands/src/list.rs](crates/uv-python-commands/src/list.rs)
- [crates/uv-python-discovery/Cargo.toml](crates/uv-python-discovery/Cargo.toml)
- [crates/uv-python-discovery/src/discovery.rs](crates/uv-python-discovery/src/discovery.rs)
- [crates/uv-resolve-operations/Cargo.toml](crates/uv-resolve-operations/Cargo.toml)
- [crates/uv-resolve-operations/src/error.rs](crates/uv-resolve-operations/src/error.rs)
- [crates/uv-resolve-operations/src/lib.rs](crates/uv-resolve-operations/src/lib.rs)
- [crates/uv-tool-commands/src/common.rs](crates/uv-tool-commands/src/common.rs)
- [crates/uv-tool-commands/src/requirements.rs](crates/uv-tool-commands/src/requirements.rs)
- [crates/uv-tool-commands/src/run.rs](crates/uv-tool-commands/src/run.rs)
- [crates/uv-types/src/traits.rs](crates/uv-types/src/traits.rs)
- [dist-workspace.toml](dist-workspace.toml)

</details>



## Purpose and Scope

This page describes the high-level architecture of **uv**, a fast Python package and project manager. It details the layered design (CLI → Commands → Core Services), the Rust workspace structure, the extracted `*-commands` and `*-operations` crates, and key subsystems such as `uv-dispatch::BuildDispatch`, environment operations, and distribution handling. This page serves as a technical reference to understand how system components are organized and interact to provide efficient Python environment and package management capabilities.

Sources: [Cargo.toml:1-114](), [crates/uv-dispatch/src/lib.rs:1-153]()

## Workspace Structure and Crate Organization

**uv** is implemented as a multi-crate Rust workspace, organizing over 90 crates into modular layers with clear responsibilities [Cargo.toml:1-114](). The workspace is configured in the root `Cargo.toml`, which declares workspace members primarily under the `crates/` directory, excluding components like `crates/uv-trampoline` which requires nightly Rust [Cargo.toml:1-9]().

A key architectural feature of `uv` is the extraction of business logic into dedicated command (`*-commands`) and operation (`*-operations`) crates. These separate user-facing command execution from lower-level environment coordination and state mutation.

### High-Level Rust Workspace Layout

Title: Workspace Component Relationships
```mermaid
graph TB
    subgraph "Application Binaries"
        UvBin["uv"]
        UvxBin["uvx"]
        BuildBackend["uv-build-backend"]
    end

    subgraph "Command and Operations Crates"
        ProjectCommands["uv-project-commands"]
        PipCommands["uv-pip-commands"]
        ToolCommands["uv-tool-commands"]
        EnvOperations["uv-environment-operations"]
        InstallOps["uv-install-operations"]
        ResolveOps["uv-resolve-operations"]
    end

    subgraph "Core Implementation Crates"
        UvCli["uv_cli::Cli"]
        UvSettings["uv_settings::Options"]
        UvConfig["uv_configuration"]
        UvResolver["uv_resolver"]
        UvInstaller["uv_installer"]
        UvPython["uv_python_discovery"]
        UvWorkspace["uv_workspace::Workspace"]
    end

    subgraph "Distribution System"
        UvDistribution["uv_distribution::DistributionDatabase"]
        UvClient["uv_client::BaseClientBuilder"]
        UvPublish["uv_publish"]
        UvBuildFrontend["uv_build_frontend"]
    end

    subgraph "Infrastructure Crates"
        UvCache["uv_cache::Cache"]
        UvDispatch["uv_dispatch::BuildDispatch"]
        UvTypes["uv_types::BuildContext"]
        UvStatic["uv_static::EnvVars"]
        UvDirs["uv_dirs"]
    end

    UvBin --> UvCli
    UvBin --> ProjectCommands
    UvBin --> PipCommands
    UvxBin --> ToolCommands
    
    ProjectCommands --> EnvOperations
    PipCommands --> ResolveOps
    PipCommands --> InstallOps
    
    EnvOperations --> ResolveOps
    EnvOperations --> InstallOps
    
    UvCli --> UvConfig
    ResolveOps --> UvResolver
    InstallOps --> UvInstaller
    UvResolver --> UvDistribution
    UvInstaller --> UvDistribution
    UvDistribution --> UvClient
    UvDistribution --> UvBuildFrontend
    UvDistribution --> UvCache
    UvDistribution --> UvDispatch
```

Sources: [Cargo.toml:1-114](), [crates/uv-dispatch/src/lib.rs:1-181](), [crates/uv-types/src/traits.rs:55-92]()

---

### Core Crate Dependency Architecture

To avoid cyclic crate dependencies between the resolver (`uv_resolver`), installer (`uv_installer`), and build frontend (`uv_build_frontend`), `uv` implements the `uv_types::BuildContext` trait via `uv_dispatch::BuildDispatch` [crates/uv-dispatch/src/lib.rs:1-48](), [crates/uv-types/src/traits.rs:55-92]().

Title: Core Crate Data Flow
```mermaid
graph TD
    subgraph "Application Layer"
        UV_RUN["uv_environment-operations::sync_from_lock"]
        UV_CLI_PARSER["uv_cli::Cli"]
    end

    subgraph "Implementation Layer"
        RESOLVER["uv_resolver::PubGrubResolver"]
        INSTALLER["uv_installer::installer"]
        DISPATCH_IMPL["uv_dispatch::BuildDispatch"]
        PYTHON_DISC["uv_python_discovery::ConfigDiscovery"]
    end

    subgraph "Service Layer"
        DIST_DB["uv_distribution::DistributionDatabase"]
        CLIENT["uv_client::RegistryClient"]
        CACHE["uv_cache::Cache"]
    end

    subgraph "Foundation Layer"
        PEP440["uv_pep440::Version"]
        PEP508["uv_pep508::Requirement"]
        FS["uv_fs"]
    end

    UV_RUN --> UV_CLI_PARSER
    UV_CLI_PARSER --> DISPATCH_IMPL
    DISPATCH_IMPL --> RESOLVER
    DISPATCH_IMPL --> INSTALLER

    RESOLVER --> DIST_DB
    INSTALLER --> DIST_DB

    DIST_DB --> CLIENT
    CLIENT --> FS
    DIST_DB --> CACHE

    RESOLVER --> PEP440
    RESOLVER --> PEP508
```

Sources: [Cargo.toml:18-94](), [crates/uv-dispatch/src/lib.rs:1-181](), [crates/uv-types/src/traits.rs:55-92]()

---

## Architectural Layers and Command Flow

### Layered Command Dispatch and Settings Resolution

The command-line interface integrates multiple configuration layers to compute final runtime settings, combining inputs from command-line arguments, environment variables (`uv_settings::EnvironmentOptions`), and configuration files (`uv_settings::FilesystemOptions`).

| Layer | Implementation Component | Source |
| :--- | :--- | :--- |
| **CLI Parsing** | `clap::Parser` via `uv_cli::Cli` | Command line arguments [Cargo.toml:30]() |
| **Environment** | `uv_settings::EnvironmentOptions` | `UV_` prefixed environment variables [Cargo.toml:95]() |
| **Settings** | `uv_settings::Options` | `uv.toml` and `pyproject.toml` parsing [Cargo.toml:95]() |
| **Merging** | `uv_settings::Combine` trait | Logical merge of configuration layers [Cargo.toml:95]() |

Title: Settings Resolution Logic
```mermaid
graph TD
    subgraph "Input Layers"
        CLI_PARSE["uv_cli::GlobalArgs"]
        ENV_VARS["uv_settings::EnvironmentOptions"]
        CONFIG_FILES["uv_settings::FilesystemOptions"]
    end

    subgraph "Settings Resolution"
        COMBINE["uv_settings::Combine::combine"]
        RESOLVED_SETTINGS["uv_settings::ResolverSettings"]
    end

    subgraph "Command Dispatch"
        ENTRY["uv_project_commands"]
        DISPATCH["uv_dispatch::BuildDispatch"]
    end

    CLI_PARSE --> COMBINE
    ENV_VARS --> COMBINE
    CONFIG_FILES --> COMBINE

    COMBINE --> RESOLVED_SETTINGS
    RESOLVED_SETTINGS --> ENTRY
    ENTRY --> DISPATCH
```

Sources: [Cargo.toml:30](), [Cargo.toml:95](), [crates/uv-dispatch/src/lib.rs:150-181]()

---

## Core Subsystems and Data Flow

### Dependency Resolution and Distribution Pipeline

The resolution process coordinates with package distribution, source building (`uv_build_frontend`), and wheel extraction (`uv_extract`). `uv_dispatch::BuildDispatch` acts as the unifying context implementing `uv_types::BuildContext` to tie these services together without circular dependencies [crates/uv-dispatch/src/lib.rs:1-48](), [crates/uv-types/src/traits.rs:55-92]().

Title: Resolution to Installation Pipeline
```mermaid
graph TB
    subgraph "Dependency Resolution"
        RESOLVER["uv_resolver::Resolver"]
        PEP440["uv_pep440::Version"]
        PEP508["uv_pep508::Requirement"]
    end

    subgraph "Distribution System"
        DISTRIBUTION["uv_distribution::DistributionDatabase"]
        BUILD_FRONTEND["uv_build_frontend::SourceBuild"]
        BUILD_BACKEND["uv_build_backend"]
    end

    subgraph "Installation"
        PLANNER["uv_installer::Planner"]
        PREPARER["uv_installer::Preparer"]
        INSTALLER["uv_installer::Installer"]
    end

    subgraph "Registry Interaction"
        CLIENT["uv_client::RegistryClient"]
    end

    RESOLVER --> PEP440
    RESOLVER --> PEP508
    RESOLVER --> DISTRIBUTION

    DISTRIBUTION --> CLIENT
    DISTRIBUTION --> BUILD_FRONTEND
    BUILD_FRONTEND --> BUILD_BACKEND

    DISTRIBUTION --> PLANNER
    PLANNER --> PREPARER
    PREPARER --> INSTALLER
```

Sources: [Cargo.toml:24-26](), [Cargo.toml:53-54](), [crates/uv-dispatch/src/lib.rs:1-48](), [crates/uv-types/src/traits.rs:55-92]()

---

## Build System Overview

The `uv` workspace leverages centralized build configuration with shared dependencies and automated release execution via `cargo-dist` and `uv-build-backend`.

Title: Build System Components
```mermaid
graph LR
    WORKSPACE["Cargo.toml"]
    MATURIN["pyproject.toml"]
    CARGO_DIST["dist-workspace.toml"]
    UV_BUILD["uv_build_backend"]

    WORKSPACE --> MATURIN
    MATURIN --> CARGO_DIST
    WORKSPACE --> UV_BUILD
```

1. **Rust Workspace**: Centralized management of workspace crates across `crates/*` [Cargo.toml:1-8]().
2. **Maturin / Cargo-dist**: Handles cross-platform packaging and binary release execution as configured in `dist-workspace.toml` [dist-workspace.toml:1-40]().
3. **uv-build-backend**: A native PEP 517 build backend implemented in Rust [Cargo.toml:24]().

Sources: [Cargo.toml:1-8](), [Cargo.toml:24](), [dist-workspace.toml:1-40]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [STYLE.md](STYLE.md)
- [crates/uv-distribution-types/src/index.rs](crates/uv-distribution-types/src/index.rs)
- [crates/uv-distribution-types/src/index_url.rs](crates/uv-distribution-types/src/index_url.rs)
- [crates/uv-git-types/Cargo.toml](crates/uv-git-types/Cargo.toml)
- [crates/uv-pep508/Cargo.toml](crates/uv-pep508/Cargo.toml)
- [crates/uv-pep508/src/lib.rs](crates/uv-pep508/src/lib.rs)
- [crates/uv-pep508/src/unnamed.rs](crates/uv-pep508/src/unnamed.rs)
- [crates/uv-pep508/src/verbatim_url.rs](crates/uv-pep508/src/verbatim_url.rs)
- [crates/uv-redacted/Cargo.toml](crates/uv-redacted/Cargo.toml)
- [crates/uv-redacted/src/lib.rs](crates/uv-redacted/src/lib.rs)
- [docs/concepts/projects/build.md](docs/concepts/projects/build.md)
- [docs/concepts/projects/config.md](docs/concepts/projects/config.md)
- [docs/concepts/projects/dependencies.md](docs/concepts/projects/dependencies.md)
- [docs/concepts/python-versions.md](docs/concepts/python-versions.md)
- [docs/concepts/resolution.md](docs/concepts/resolution.md)
- [docs/concepts/tools.md](docs/concepts/tools.md)
- [docs/guides/install-python.md](docs/guides/install-python.md)
- [docs/guides/package.md](docs/guides/package.md)
- [docs/guides/projects.md](docs/guides/projects.md)
- [docs/guides/scripts.md](docs/guides/scripts.md)
- [docs/guides/tools.md](docs/guides/tools.md)
- [docs/index.md](docs/index.md)
- [docs/pip/compatibility.md](docs/pip/compatibility.md)
- [docs/pip/compile.md](docs/pip/compile.md)
- [docs/pip/dependencies.md](docs/pip/dependencies.md)
- [docs/pip/environments.md](docs/pip/environments.md)

</details>



This page explains fundamental concepts underlying uv's dependency management system: lockfiles, workspaces, universal resolution, Python management, global cache, and distribution types. For details on CLI architecture, see **2.1 CLI Architecture and Parsing**. For dependency resolution specifics, see **3. Dependency Resolution**.

---

## Lockfiles and Universal Resolution

uv uses a lockfile format (`uv.lock`) to provide deterministic, reproducible installations across platforms and Python versions. Unlike traditional lockfiles targeting a single platform and Python version, uv's lockfile supports **universal resolution**—a single lockfile that works across multiple platforms and Python environments [docs/concepts/resolution.md:107-112]().

### Lockfile Structure

The core lockfile struct is exposed in the Rust codebase as `uv_resolver::lock::Lock`. It consists of version and revision numbers to track the lockfile format, a `requires_python` field specifying Python compatibility, resolver options, and a collection of locked packages [docs/concepts/resolution.md:107-130]().

Title: "Lockfile Data Structure"
```mermaid
graph TB
    Lock[""LockStructure<br/>(uv_resolver::lock::Lock)""]
    
    Lock --> Version[""VERSION: u32""]
    Lock --> Revision[""REVISION: u32""]
    Lock --> RequiresPython[""requires_python: RequiresPython""]
    Lock --> Options[""options: ResolverOptions""]
    Lock --> Packages[""packages: Vec&lt;Package&gt;""]
    
    Packages --> Package[""uv_resolver::lock::Package""]
    Package --> PackageId[""id: PackageId""]
    Package --> Wheels[""wheels: Vec&lt;Wheel&gt;""]
    Package --> Sdist[""sdist: Option&lt;SourceDist&gt;""]
    Package --> Deps[""dependencies: Vec&lt;Dependency&gt;""]
    
    Options --> ResMode[""resolution_mode: ResolutionMode""]
    Options --> PreMode[""prerelease_mode: PrereleaseMode""]
    Options --> ExcludeNewer[""exclude_newer: Option&lt;ExcludeNewer&gt;""]
```

- **Format Tracking**: `VERSION` and `REVISION` track format changes [docs/concepts/resolution.md:107-130](). The format check validates canonical TOML formatting when executing commands with `--locked` or `--check` [docs/concepts/resolution.md:107-130]().
- **Compatibility**: `requires_python` ensures the resolution is compatible with the project's declared range [docs/concepts/projects/config.md:5-18]().
- **Resolution Forks**: uv creates resolution forks to encode platform-specific or Python-version-specific resolutions in a single lockfile [docs/concepts/resolution.md:117-121]().

Sources: [docs/concepts/resolution.md:107-130](), [docs/concepts/projects/config.md:5-18]()

### Universal Resolution and Fork Markers

Universal resolution allows uv to produce a single lockfile valid across multiple platforms and Python versions by internally forking the resolution graph according to environment markers [docs/concepts/resolution.md:107-112]().

- When dependency requirements conflict depending on environment markers, uv forks the resolution into multiple variants, each attached to a marker tree wrapper [docs/concepts/resolution.md:117-121]().
- During universal resolution, all required packages must be compatible with the *entire* range of `requires-python` declared in the `pyproject.toml` [docs/concepts/resolution.md:122-127]().

Title: "Universal Resolution Logic"
```mermaid
graph LR
    subgraph InputRequirements
        Req[""package-x&gt;=1.0""]
    end
    
    subgraph ResolutionForks
        Fork1[""Fork1<br/>python_version &lt; '3.11'<br/>package-x==1.2.3""]
        Fork2[""Fork2<br/>python_version &gt;= '3.11'<br/>package-x==2.0.0""]
    end
    
    subgraph Lockfile
        Lock[""uv.lock""]
        Lock --> PkgX1[""package-x==1.2.3<br/>marker: [py&lt;3.11]""]
        Lock --> PkgX2[""package-x==2.0.0<br/>marker: [py&gt;=3.11]""]
    end
    
    Req --> Fork1
    Req --> Fork2
    Fork1 --> Lock
    Fork2 --> Lock
```

Sources: [docs/concepts/resolution.md:107-128](), [crates/uv-pep508/src/lib.rs:131-149]()

---

## Workflow Modes

uv supports two distinct workflows for dependency management and installation:

| Aspect | Project-Based | Pip-Compatible |
|---|---|---|
| **Primary File** | `pyproject.toml` | `requirements.txt` / `requirements.in` |
| **Lockfile** | `uv.lock` (universal, multi-env) | `requirements.txt` (via compile) |
| **Resolution** | Universal, cross-platform, uses forks | Single-environment (default) |
| **Core Commands** | `uv lock`, `uv sync`, `uv add` | `uv pip install`, `uv pip compile` |
| **Managed Env** | `.venv` (automatic discovery) | Manual or `uv venv` |

Sources: [docs/concepts/resolution.md:84-112](), [docs/guides/projects.md:10-74](), [docs/index.md:200-232]()

---

## Workspaces

uv supports Cargo-style workspaces for managing multiple related packages within a single repository [README.md:34-35]().

- **Discovery**: Workspace members are discovered via glob patterns specified in workspace configuration tables [docs/guides/projects.md:84-84]().
- **Shared Resolution**: Workspaces share a single `uv.lock` at the root, ensuring all members use a consistent set of locked dependencies [docs/guides/projects.md:11-12]().
- **Workspace Sources**: Members reference each other using local path or workspace sources inside `tool.uv.sources`, enabling local editable installations [docs/guides/projects.md:38-40]() [docs/guides/projects.md:92-92]().

Sources: [README.md:34-35](), [docs/guides/projects.md:1-178]()

---

## Dependency Sources and Types

Dependencies can originate from various source types, configured via `[tool.uv.sources]` [docs/concepts/projects/dependencies.md:200-206]().

Title: "Dependency Sources"
```mermaid
graph TB
    Sources[""DependencySources<br/>(tool.uv.sources)""]
    
    Sources --> Registry[""Registry<br/>Index-specific packages""]
    Sources --> Git[""Git<br/>URL + Revision/Tag/Branch""]
    Sources --> Url[""DirectURL<br/>HTTP/HTTPS archives""]
    Sources --> Path[""LocalPath<br/>Filesystem (relative/absolute)""]
    Sources --> Workspace[""Workspace<br/>Local workspace members""]
```

Sources: [docs/concepts/projects/dependencies.md:200-206](), [crates/uv-distribution-types/src/index_url.rs:33-38]()

---

## Python Management and Discovery

uv automates Python interpreter discovery and installation, distinguishing between **managed** (via `python-build-standalone`) and **system** installations [docs/concepts/python-versions.md:6-12]().

- **Discovery**: Searches for `.python-version` files and active virtual environments across system directories [docs/concepts/python-versions.md:59-75]().
- **Managed Pythons**: Downloaded and managed automatically, supporting patch upgrades and re-installations via `uv python install` [docs/concepts/python-versions.md:77-127]().

Sources: [docs/concepts/python-versions.md:1-173](), [docs/guides/install-python.md:25-30]()

---

## Global Cache and Installation Strategies

uv maintains a global cache to deduplicate downloads and builds.

- **Content-Addressed Storage**: Deduplicates identical files across cached wheels using content hashes [README.md:36-37]().
- **Link Modes**: Supports `hardlink`, `reflink`, and `copy` link strategies during package installation [docs/index.md:31-32]().
- **Thread Safety**: Safe for concurrent readers and writers using file-based locking mechanisms across processes.

Sources: [README.md:36-37](), [docs/index.md:31-32]()

---

## Summary Diagrams: Concept to Code Entities

Title: "Natural Language to Code Mapping"
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        Lockfiles[""Lockfile (uv.lock)""]
        Workspace[""Workspace""]
        Resolution[""Universal Resolution""]
        Cache[""Global Cache""]
    end

    subgraph CodeEntitySpace
        LockStruct[""uv_resolver::lock::Lock""]
        UniversalMarker[""uv_resolver::UniversalMarker""]
        PackageMap[""uv_resolver::lock::PackageMap""]
        CacheInfo[""uv_cache_info::CacheInfo""]
    end

    Lockfiles --> LockStruct
    Resolution --> UniversalMarker
    Workspace --> PackageMap
    Cache --> CacheInfo
```

Sources: [crates/uv-pep508/src/lib.rs:38-44](), [docs/concepts/resolution.md:107-112]()

Title: "Workflow Implementation Data Flow"
```mermaid
graph LR
    Action[""User: uv sync""]
    Manifest[""uv_resolver::Manifest""]
    Resolver[""uv_resolver::Resolver""]
    Lock[""uv_resolver::lock::Lock""]
    Planner[""Planner (Installation Plan)""]

    Action --> Manifest
    Manifest --> Resolver
    Resolver --> Lock
    Lock --> Planner
```

Sources: [docs/guides/projects.md:214-222](), [docs/concepts/resolution.md:107-112]()

---

# Page: Command-Line Interface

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

# Page: CLI Architecture and Parsing

# CLI Architecture and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-cli/src/lib.rs](crates/uv-cli/src/lib.rs)
- [crates/uv-cli/src/options.rs](crates/uv-cli/src/options.rs)
- [crates/uv-cli/src/version.rs](crates/uv-cli/src/version.rs)
- [crates/uv-configuration/src/target_triple.rs](crates/uv-configuration/src/target_triple.rs)
- [crates/uv-settings/Cargo.toml](crates/uv-settings/Cargo.toml)
- [crates/uv-settings/src/combine.rs](crates/uv-settings/src/combine.rs)
- [crates/uv-settings/src/lib.rs](crates/uv-settings/src/lib.rs)
- [crates/uv-settings/src/settings.rs](crates/uv-settings/src/settings.rs)
- [crates/uv-static/src/env_vars.rs](crates/uv-static/src/env_vars.rs)
- [crates/uv/src/commands/mod.rs](crates/uv/src/commands/mod.rs)
- [crates/uv/src/commands/version.rs](crates/uv/src/commands/version.rs)
- [crates/uv/src/lib.rs](crates/uv/src/lib.rs)
- [crates/uv/tests/it/help.rs](crates/uv/tests/it/help.rs)
- [crates/uv/tests/it/version.rs](crates/uv/tests/it/version.rs)
- [uv.schema.json](uv.schema.json)

</details>



This document describes the command-line interface parsing system in **uv**, focusing on the use of the `clap` crate, the command dispatch mechanism, and how arguments flow from CLI input through parsing and settings resolution to the command handlers.

---

## Overview

The CLI architecture in **uv** is implemented with a layered approach:

1. **Argument Parsing Layer**: Uses `clap` to parse raw CLI input into structured Rust types (`Cli`, `TopLevelArgs`) [crates/uv-cli/src/lib.rs:73-128]().
2. **Settings Resolution Layer**: Combines parsed CLI arguments with environment variables and configuration files (`uv.toml`, `pyproject.toml`), respecting a strict precedence hierarchy [crates/uv-settings/src/lib.rs:55-126]().
3. **Command Dispatch Layer**: Matches parsed commands to their implementation functions within the core `run` loop, passing resolved settings for execution [crates/uv/src/lib.rs:134-181]().

Sources: [crates/uv-cli/src/lib.rs:73-128](), [crates/uv-settings/src/lib.rs:55-126](), [crates/uv/src/lib.rs:134-181]()

---

## CLI Processing Flow

The user inputs a command line such as `uv run --python 3.12 script.py`. This is processed through a sequential pipeline from raw string ingestion to target handler invocation.

### Diagram: Processing Pipeline
```mermaid
graph TB
    User[""User Input: uv run --python 3.12 script.py""]
    Clap[""Clap Parser: Cli::parse()""]
    CliStruct[""CLI Struct Parsing: Cli""] [crates/uv-cli/src/lib.rs:73-90]
    Settings[""Settings Resolution: ConfigDiscovery & EnvironmentOptions""] [crates/uv/src/lib.rs:135-180]
    Dispatch[""Command Dispatch: match on cli.command""] [crates/uv/src/lib.rs:157-174]
    Handler[""Command Handler: commands::run()""] [crates/uv/src/commands/mod.rs:28]
    
    User --> Clap
    Clap --> CliStruct
    CliStruct --> Settings
    CliStruct --> Dispatch
    Dispatch --> Handler
```
Sources: [crates/uv-cli/src/lib.rs:73-90](), [crates/uv/src/lib.rs:134-181](), [crates/uv/src/commands/mod.rs:28-28]()

---

## The `Cli` Structure

The root struct representing the entire CLI is `Cli`, defined in `crates/uv-cli/src/lib.rs`. It uses `clap` derive macros to map CLI arguments into strongly typed Rust structures [crates/uv-cli/src/lib.rs:73-90]().

- `command`: A boxed `Commands` enum representing the subcommand invoked [crates/uv-cli/src/lib.rs:85-86]().
- `top_level`: A `TopLevelArgs` struct holding global options like `--config-file`, `--no-config`, and global arguments [crates/uv-cli/src/lib.rs:88-90]().

### Diagram: CLI Data Structures Entity Relationship
```mermaid
graph TB
    subgraph "Cli_Struct [crates/uv-cli/src/lib.rs:73-90]"
        Cli[""Cli""]
        CommandsBox[""command: Box<Commands>""]
        TopLevelArgs[""top_level: TopLevelArgs""]
    end
    
    subgraph "TopLevelArgs_Struct [crates/uv-cli/src/lib.rs:92-128]"
        CacheArgs[""cache_args: Box<CacheArgs>""]
        GlobalArgs[""global_args: Box<GlobalArgs>""]
        ConfigFile[""config_file: Option<PathBuf>""]
        NoConfig[""no_config: bool""]
    end
    
    Cli --> CommandsBox
    Cli --> TopLevelArgs
    TopLevelArgs --> CacheArgs
    TopLevelArgs --> GlobalArgs
    TopLevelArgs --> ConfigFile
    TopLevelArgs --> NoConfig
```
Sources: [crates/uv-cli/src/lib.rs:73-128]()

---

## Global Arguments and Options

`GlobalArgs` manages flags and options that affect uv's behavior across all subcommands, such as Python version preferences, download behaviors, and quiet/verbose logging [crates/uv-cli/src/lib.rs:130-188]().

| Option Group | Key Flags | Description |
| :--- | :--- | :--- |
| **Output** | `--quiet`, `--verbose` | Controls logging levels and output verbosity [crates/uv-cli/src/lib.rs:185-188]() |
| **Python** | `--managed-python`, `--no-managed-python`, `--no-python-downloads` | Configures Python discovery and toolchain management rules [crates/uv-cli/src/lib.rs:143-175]() |
| **Global Config** | `--config-file`, `--no-config` | Controls configuration file discovery and paths [crates/uv-cli/src/lib.rs:105-119]() |

Sources: [crates/uv-cli/src/lib.rs:105-188]()

---

## Settings Resolution Pipeline

Once `clap` parses input, uv resolves final settings by combining sources in a specific hierarchy:
1. **CLI Arguments** (Highest precedence)
2. **Environment Variables** (e.g., `UV_CACHE_DIR`, `UV_PYTHON`) [crates/uv-static/src/env_vars.rs:1-142]()
3. **Configuration Files** (`uv.toml` or `pyproject.toml`) [crates/uv-settings/src/lib.rs:102-174]()

The resolution merges configuration layers using the `Combine` trait [crates/uv-settings/src/combine.rs:25-39](). Early preview flags are resolved via `settings::resolve_preview` prior to full config discovery to ensure experimental features can alter discovery roots [crates/uv/src/lib.rs:179-180]().

### Diagram: Precedence and Resolution Pipeline
```mermaid
graph TB
    subgraph "Input_Sources"
        CliArgs[""CLI Arguments (GlobalArgs)""]
        EnvVars[""Environment Variables (EnvironmentOptions)""]
        Discovery[""Config Discovery (FilesystemOptions)""]
    end

    subgraph "Resolution_Logic"
        Resolve[""Settings Resolution Pipeline""] [crates/uv/src/lib.rs:134-181]
        CombineTrait[""Combine trait""] [crates/uv-settings/src/combine.rs:25]
    end

    subgraph "Output_Settings"
        Final[""Resolved Settings Structures""] [crates/uv-cli/src/settings.rs:27-31]
    end

    CliArgs --> Resolve
    EnvVars --> Resolve
    Discovery --> Resolve
    Resolve --> CombineTrait
    CombineTrait --> Final
```
Sources: [crates/uv/src/lib.rs:134-181](), [crates/uv-settings/src/combine.rs:25-39](), [crates/uv-cli/src/settings.rs:27-31]()

---

## Command Dispatching Mechanism

After parameters and settings are parsed and resolved, the `run` function in `crates/uv/src/lib.rs` inspects `cli.command` using a match statement to route execution to specialized command handlers in the `commands` module [crates/uv/src/lib.rs:134-181]().

### Diagram: Natural Language to Code Entity Mapping (Pip Command)
```mermaid
graph TB
    UserCmd[""User String: uv pip install requests""]
    ClapParser[""Clap Parser: Cli::parse()""] [crates/uv-cli/src/lib.rs:73]
    CmdEnum[""Enum Variant: Commands::Pip(PipNamespace { command: PipCommand::Install(...) })""]
    DispatchMatch[""Match Site: crates/uv/src/lib.rs""]
    HandlerFunc[""Handler Function: commands::pip_install()""] [crates/uv/src/commands/mod.rs:14]

    UserCmd --> ClapParser
    ClapParser --> CmdEnum
    CmdEnum --> DispatchMatch
    DispatchMatch --> HandlerFunc
```
Sources: [crates/uv-cli/src/lib.rs:73-90](), [crates/uv/src/lib.rs:134-181](), [crates/uv/src/commands/mod.rs:14-14]()

### Diagram: Natural Language to Code Entity Mapping (Project Command)
```mermaid
graph TB
    UserCmd[""User String: uv sync""]
    ClapParser[""Clap Parser: Cli::parse()""] [crates/uv-cli/src/lib.rs:73]
    CmdEnum[""Enum Variant: Commands::Project(ProjectCommand::Sync(...))""]
    DispatchMatch[""Match Site: crates/uv/src/lib.rs""]
    HandlerFunc[""Handler Function: commands::sync()""] [crates/uv/src/commands/mod.rs:29]

    UserCmd --> ClapParser
    ClapParser --> CmdEnum
    CmdEnum --> DispatchMatch
    DispatchMatch --> HandlerFunc
```
Sources: [crates/uv-cli/src/lib.rs:73-90](), [crates/uv/src/lib.rs:134-181](), [crates/uv/src/commands/mod.rs:29-29]()

---

## Code References

| Entity | Location |
| :--- | :--- |
| `Cli` struct definition | [crates/uv-cli/src/lib.rs:73-90]() |
| `TopLevelArgs` definition | [crates/uv-cli/src/lib.rs:92-128]() |
| `GlobalArgs` definition | [crates/uv-cli/src/lib.rs:130-188]() |
| `Combine` trait | [crates/uv-settings/src/combine.rs:25-39]() |
| Command dispatch logic | [crates/uv/src/lib.rs:134-181]() |
| Command handler module exports | [crates/uv/src/commands/mod.rs:1-79]() |

Sources: [crates/uv-cli/src/lib.rs:73-188](), [crates/uv-settings/src/combine.rs:25-39](), [crates/uv/src/lib.rs:134-181](), [crates/uv/src/commands/mod.rs:1-79]()

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-cli/src/lib.rs](crates/uv-cli/src/lib.rs)
- [crates/uv-configuration/Cargo.toml](crates/uv-configuration/Cargo.toml)
- [crates/uv-configuration/src/constraints.rs](crates/uv-configuration/src/constraints.rs)
- [crates/uv-configuration/src/excludes.rs](crates/uv-configuration/src/excludes.rs)
- [crates/uv-configuration/src/lib.rs](crates/uv-configuration/src/lib.rs)
- [crates/uv-configuration/src/overrides.rs](crates/uv-configuration/src/overrides.rs)
- [crates/uv-configuration/src/target_triple.rs](crates/uv-configuration/src/target_triple.rs)
- [crates/uv-macros/Cargo.toml](crates/uv-macros/Cargo.toml)
- [crates/uv-macros/src/deserialize_untagged.rs](crates/uv-macros/src/deserialize_untagged.rs)
- [crates/uv-macros/src/lib.rs](crates/uv-macros/src/lib.rs)
- [crates/uv-macros/tests/deserialize_untagged.rs](crates/uv-macros/tests/deserialize_untagged.rs)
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



This page documents `uv`'s configuration system, detailing the six-layer precedence hierarchy, file discovery logic, the `Combine` trait, environment variables via `EnvVars`, and settings resolution into runtime structs like `GlobalSettings` and `Options`.

Sources: `[crates/uv-settings/src/lib.rs:27-160]`, `[crates/uv/src/settings.rs:80-150]()`

---

## Configuration Hierarchy

`uv` loads and merges configuration from six hierarchical sources, applied in order of increasing precedence (lowest to highest):

1. **System Configuration** — e.g., `/etc/uv/uv.toml` loaded via `FilesystemOptions::system` `[crates/uv-settings/src/lib.rs:87-100]()`.
2. **User Configuration** — e.g., `~/.config/uv/uv.toml` loaded via `FilesystemOptions::user` `[crates/uv-settings/src/lib.rs:59-85]()`.
3. **Project Configuration** — from `uv.toml` or `[tool.uv]` in `pyproject.toml` found via `FilesystemOptions::find` `[crates/uv-settings/src/lib.rs:106-130]()`.
4. **Script Metadata** — inline PEP 723 metadata in Python scripts parsed as `Pep723Script` `[crates/uv/src/lib.rs:55-55]()`.
5. **Environment Variables** — defined in `EnvVars` and processed via `EnvironmentOptions` `[crates/uv-static/src/env_vars.rs:9-142]`, `[crates/uv/src/lib.rs:175-177]()`.
6. **Command-Line Arguments** — explicit CLI flags defined in `uv_cli::Cli` and parsed via `clap` `[crates/uv-cli/src/lib.rs:73-90]`, `[crates/uv/src/lib.rs:134-180]()`.

Each source's options override or extend those of a lower-priority source, enabling flexible and precise user control.

### Configuration Hierarchy Diagram

Title: "Configuration Hierarchy Flow"

```mermaid
graph TD
    System["FilesystemOptions::system"]
    User["FilesystemOptions::user"]
    Project["FilesystemOptions::find"]
    Script["Pep723Script"]
    Env["EnvironmentOptions"]
    Cli["TopLevelArgs"]

    System --> Combine["uv_settings::Combine"]
    User --> Combine
    Project --> Combine
    Script --> Combine
    Env --> Combine
    Cli --> Combine

    Combine --> Options["uv_settings::Options"]
    Options --> GlobalSettings["uv_cli::settings::GlobalSettings"]
```

Sources: `[crates/uv-settings/src/lib.rs:27-160]`, `[crates/uv-settings/src/settings.rs:27-31]`, `[crates/uv-cli/src/lib.rs:73-90]()`

---

## Discovery and Loading Process

The process of locating configuration files and environment variables follows these steps:

1. **Project Config Discovery**: `FilesystemOptions::find` searches upward from the current directory for a `uv.toml` or a `pyproject.toml` containing `[tool.uv]` `[crates/uv-settings/src/lib.rs:106-130]()`.
2. **User Config**: `FilesystemOptions::user` loads user-level configuration from standard platform config directories via `user_config_dir()` `[crates/uv-settings/src/lib.rs:59-65]()`.
3. **System Config**: `FilesystemOptions::system` loads system-wide configuration files at standard locations via `system_config_file()` `[crates/uv-settings/src/lib.rs:87-95]()`.

The global no-config flag (`UV_NO_CONFIG`) or the `--no-config` CLI argument disables configuration discovery `[crates/uv-cli/src/lib.rs:118-119]`, `[crates/uv-settings/src/lib.rs:87-90]()`.

Sources: `[crates/uv-settings/src/lib.rs:52-160]`, `[crates/uv-static/src/env_vars.rs:9-130]`, `[crates/uv-cli/src/lib.rs:114-119]()`

---

## Configuration File Formats

### `uv.toml`
- Dedicated TOML file specifying `uv` configuration `[crates/uv-settings/src/lib.rs:132-146]()`.
- If found alongside `pyproject.toml`, it masks the `[tool.uv]` section in `pyproject.toml` to avoid ambiguity `[crates/uv-settings/src/lib.rs:147-162]()`.

### `pyproject.toml` (`[tool.uv]`)
- Optional configuration inside the PEP 621/517 `pyproject.toml` `[crates/uv-settings/src/settings.rs:34-47]()`.
- Supports standard dependencies in `[project]` and `uv`-specific overrides in `[tool.uv]` `[crates/uv-settings/src/settings.rs:74-88]()`.
- Includes specialized handling for `required-version` to enforce `uv` versions before full parsing via `RequiredVersionOptions` `[crates/uv-settings/src/settings.rs:61-66]()`.

Sources: `[crates/uv-settings/src/settings.rs:34-90]`, `[crates/uv-settings/src/lib.rs:130-182]()`

---

## Settings Structures and Flow

`uv` represents settings with multiple Rust structs that reflect layers in configuration and progressively merge them.

### Mapping Natural Language Configuration to Code Entities

Title: "Settings Flow Mapping"

```mermaid
graph LR
    subgraph InputSources ["Input Configuration Sources"]
        CLIArgs["uv_cli::Cli"]
        EnvVars["uv_static::EnvVars"]
        DiskFiles["uv_settings::FilesystemOptions"]
        ScriptMeta["uv_scripts::Pep723Script"]
    end

    subgraph IntermediateLayer ["Intermediate Configuration Layer"]
        FilesystemOpts["uv_settings::FilesystemOptions"]
        Options["uv_settings::Options"]
        PyProject["uv_settings::PyProjectToml"]
    end

    subgraph RuntimeSettings ["Runtime Resolved Settings"]
        PipOptions["uv_cli::settings::PipInstallSettings"]
        GlobalSettings["uv_cli::settings::GlobalSettings"]
    end
    
    CLIArgs --> GlobalSettings
    EnvVars --> GlobalSettings
    DiskFiles --> FilesystemOpts
    ScriptMeta --> FilesystemOpts
    FilesystemOpts --> Options
    PyProject --> Options
    Options --> GlobalSettings
    Options --> PipOptions
```

- **`FilesystemOptions`**: Wraps `Options` loaded from disk with an `Origin` (System, User, or Project) `[crates/uv-settings/src/lib.rs:33-36]()`.
- **`Options`**: The primary structure representing the `[tool.uv]` section, containing globals, resolver settings, and installer settings `[crates/uv-settings/src/settings.rs:74-101]()`.
- **`GlobalSettings`**: The final resolved structure used by commands, incorporating CLI overrides and environment variables `[crates/uv/src/lib.rs:69-91]()`.

Sources: `[crates/uv-settings/src/lib.rs:27-43]`, `[crates/uv-settings/src/settings.rs:75-101]`, `[crates/uv/src/lib.rs:69-91]()`

---

## The `Combine` Trait: Layered Settings Merging

The core concept enabling hierarchical configuration precedence is the `Combine` trait.

- **Trait Signature:** `fn combine(self, other: Self) -> Self;` `[crates/uv-settings/src/combine.rs:23-37]`
- **Logic**: `self` (higher priority, e.g., CLI) is merged with `other` (lower priority, e.g., Config file). Arrays are joined with higher precedence items appearing earlier.
- **Implementation**: For `Option<T>`, it generally returns `self` if `Some`, otherwise `other`.

### Common Merge Semantics

| Type | Merge Behavior |
| :--- | :--- |
| `Option<T>` | Returns `self` if `Some`, else `other` `[crates/uv-settings/src/combine.rs:51-59]` |
| `Option<Vec<T>>` | Concatenates vectors: `self` elements followed by `other` elements `[crates/uv-settings/src/combine.rs:124-136]` |
| `BTreeMap<K, Vec<T>>` | Merges maps by combining their vectors for matching keys `[crates/uv-settings/src/combine.rs:138-151]` |
| `ConfigSettings` | Merges PEP 517 build settings maps via `a.merge(b)` `[crates/uv-settings/src/combine.rs:184-193]` |

### Combine Trait Diagram

Title: "Combine Trait Hierarchy"

```mermaid
classDiagram
    class Combine {
        <<trait>>
        +combine(self, other: Self) Self
    }

    class OptionT {
        +combine() "self.or(other)"
    }
    class OptionVecT {
        +combine() "concat(self, other)"
    }

    Combine <|.. OptionT
    Combine <|.. OptionVecT
```

Sources: `[crates/uv-settings/src/combine.rs:23-196]`

---

## Environment Variables Overview

`uv` supports a rich ecosystem of environment variables mapped via the `EnvVars` struct `[crates/uv-static/src/env_vars.rs:5-7]()`.

### Examples of Key Environment Variables

| Variable | Description | Source |
| :--- | :--- | :--- |
| `UV_PYTHON` | Equivalent to the `--python` command-line argument. | `[crates/uv-static/src/env_vars.rs:107]()` |
| `UV_SYSTEM_PYTHON` | Equivalent to the `--system` command-line argument. | `[crates/uv-static/src/env_vars.rs:102]()` |
| `UV_OFFLINE` | Equivalent to the `--offline` command-line argument. | `[crates/uv-static/src/env_vars.rs:32]()` |
| `UV_CACHE_DIR` | Equivalent to the `--cache-dir` command-line argument. | `[crates/uv-static/src/env_vars.rs:69]()` |
| `RUFF` | Path to the Ruff binary used by `uv format`. | `[crates/uv-static/src/env_vars.rs:24]()` |
| `TY` | Path to the ty binary used by `uv check`. | `[crates/uv-static/src/env_vars.rs:28]()` |
| `UV_NO_CACHE` | Equivalent to the `--no-cache` command-line argument. | `[crates/uv-static/src/env_vars.rs:78]()` |

Sources: `[crates/uv-static/src/env_vars.rs:9-142]()`

---

## Configuration JSON Schema

`uv` uses a JSON schema to define the structure of `Options` and `GlobalOptions` `[uv.schema.json:3-6]()`.

- **`cache-keys`**: Defines how builds are invalidated based on files, git state, or environment `[uv.schema.json:57-63]()`.
- **`add-bounds`**: Configures default version specifiers (e.g., `>=1.2.3`) when adding dependencies `[uv.schema.json:7-17]()`.
- **`concurrent-builds/downloads/installs`**: Fine-grained control over parallel operations.
- **`config-settings`**: Settings to pass to PEP 517 build backends.

Sources: `[uv.schema.json:1-102]()`

---

# Page: Preview Features

# Preview Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-dev/src/generate_preview_features_reference.rs](crates/uv-dev/src/generate_preview_features_reference.rs)
- [crates/uv-preview/src/lib.rs](crates/uv-preview/src/lib.rs)
- [crates/uv/tests/sync/show_settings.rs](crates/uv/tests/sync/show_settings.rs)
- [docs/concepts/preview.md](docs/concepts/preview.md)

</details>



The preview feature system in `uv` provides a controlled, opt-in mechanism for introducing experimental or potentially breaking features [docs/concepts/preview.md:3-6](). By default, these features are disabled, ensuring a stable baseline for production users while allowing early adopters and developers to test and provide feedback on upcoming functionalities [docs/concepts/preview.md:3-6]().

---

## Feature Gating Mechanism

Preview features are implemented using the `enumflags2` crate, representing individual experimental flags as bitflags for efficient runtime checks [crates/uv-preview/src/lib.rs:10-10]().

### Core Data Structures

- **`PreviewFeature`**: An enum macro-expanded via `enumflags2::bitflags` where each variant corresponds to an experimental or preview feature [crates/uv-preview/src/lib.rs:10-10]().
- **`Preview`**: A wrapper struct holding a `BitFlags<PreviewFeature>` set, exposing methods like `is_enabled(flag: PreviewFeature)` [crates/uv-preview/src/lib.rs:133-135]().
- **`PREVIEW`**: A global `OnceLock<PreviewMode>` storing the application-wide preview configuration state [crates/uv-preview/src/lib.rs:31-31]().
- **`PreviewMode`**: An internal enum supporting two operational modes [crates/uv-preview/src/lib.rs:23-29]():
  1. `Normal(Mutex<PreviewState>)`: Used during standard execution, holding either a `Provisional` or `Final` state [crates/uv-preview/src/lib.rs:16-25]().
  2. `Test(RwLock<Option<Preview>>)`: Enabled under the `testing` feature flag, allowing test threads to inject temporary preview states [crates/uv-preview/src/lib.rs:27-29]().

### Preview Feature Data Model

```mermaid
classDiagram
class PreviewFeature {
  <<enumflags2::BitFlags>>
  +Audit
  +Format
  +Check
  +PyLock
  +AddBounds
  +AuthHelper
  +AzureEndpoint
  +CachePhysicalSpace
  +CacheSize
  +ContentAddressedCache
}

class Preview {
  -flags: BitFlags~PreviewFeature~
  +is_enabled(flag: PreviewFeature) bool
}

class PreviewMode {
  <<enum>>
  +Normal(Mutex~PreviewState~)
  +Test(RwLock~Option~Preview~~)
}

Preview *-- PreviewFeature
PreviewMode o-- Preview
```
Sources: [crates/uv-preview/src/lib.rs:10-31](), [crates/uv-preview/src/lib.rs:133-135]()

---

## Global Preview State Initialization and Resolution

`uv` resolves preview settings at startup from multiple hierarchical inputs [docs/concepts/preview.md:8-51]():

1. **Command-Line Flags**:
   - `--preview`: Enables all preview features globally [docs/concepts/preview.md:8-9]().
   - `--preview-features <list>`: Enables specific comma-separated preview features [docs/concepts/preview.md:20-36]().
   - `--no-preview`: Disables preview features explicitly [docs/concepts/preview.md:73-75]().
2. **Environment Variables**:
   - `UV_PREVIEW=1`: Enables all preview features [docs/concepts/preview.md:14-15]().
   - `UV_PREVIEW_FEATURES=foo,bar`: Enables specific feature flags [docs/concepts/preview.md:38-42]().
3. **Configuration Files**:
   - `uv.toml` or `[tool.uv]` sections in `pyproject.toml` and PEP 723 inline metadata [docs/concepts/preview.md:44-49]():
     ```toml
     preview-features = ["foo", "bar"]
     ```

Resolution occurs during startup initialization, setting the global `OnceLock` via `uv_preview::set` [crates/uv-preview/src/lib.rs:50-56]().

### Configuration to Code Data Flow

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        UI["CLI Flags / Env Vars / uv.toml"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        GA["uv_cli::GlobalArgs"]
        EO["uv_settings::EnvironmentOptions"]
        FO["uv_settings::FilesystemOptions"]
        RP["uv::settings::resolve_preview()"]
        PS["uv_preview::Preview"]
        SetGS["uv_preview::set(Preview)"]
        GOL["uv_preview::PREVIEW (OnceLock)"]
    end

    UI --> GA
    UI --> EO
    UI --> FO
    GA --> RP
    EO --> RP
    FO --> RP
    RP --> PS
    PS --> SetGS
    SetGS --> GOL
```
Sources: [docs/concepts/preview.md:8-51](), [crates/uv-preview/src/lib.rs:50-73]()

---

## Runtime Use: Checking Enabled Preview Flags

Once the global state is finalized, code paths across `uv` query feature availability synchronously through `uv_preview::is_enabled(...)` [crates/uv-preview/src/lib.rs:133-135]().

### Runtime Preview Checking Flow

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        Req["Feature Request Check"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        Init["uv_preview::set()"]
        Query["uv_preview::is_enabled(PreviewFeature)"]
        Check["BitFlags::contains()"]
        On["Preview Logic Path"]
        Off["Stable Path"]
    end

    Req --> Query
    Init --> Query
    Query --> Check
    Check -- "Yes" --> On
    Check -- "No" --> Off
```
Sources: [crates/uv-preview/src/lib.rs:133-135]()

---

## Available and Stabilized Preview Features

The preview system covers numerous experimental commands, formats, and behaviors:

| Feature Flag | Description |
| :--- | :--- |
| `audit-command` | Enables `uv audit` and `uv tool audit` vulnerability checks [crates/uv-dev/src/generate_preview_features_reference.rs:117-122]() |
| `auth-helper` | Enables the `uv auth helper` command for external credential retrieval [crates/uv-dev/src/generate_preview_features_reference.rs:124-130]() |
| `azure-endpoint` | Authenticates requests to Azure Blob Storage endpoints [crates/uv-dev/src/generate_preview_features_reference.rs:131-136]() |
| `cache-physical-space` | Reports physical disk space reclaimed during cache cleanup [crates/uv-dev/src/generate_preview_features_reference.rs:163-168]() |
| `content-addressed-cache` | Deduplicates identical files in cached wheels using content hashes [crates/uv-dev/src/generate_preview_features_reference.rs:125-125]() |
| `pylock` | Enables parsing and installation from PEP 751 `pylock.toml` files |

### Stabilized Features
Features that graduate from preview are integrated into the core stable command set:
- `python-upgrade`: `uv python upgrade` and patch version management.
- `add-bounds`: Default version bounds configuration for `uv add`.
- `extra-build-dependencies`: Additional requirements handling during builds.
- `packaged-init`: Default `src/` layout creation for `uv init` [crates/uv-dev/src/generate_preview_features_reference.rs:138-139]().
- `target-workspace-discovery`: Project discovery relative to script execution directories [crates/uv-dev/src/generate_preview_features_reference.rs:152-154]().
- `adjust-ulimit`: Automatic open-file limit raising on Unix systems [crates/uv-dev/src/generate_preview_features_reference.rs:105-110]().

Sources: [crates/uv-dev/src/generate_preview_features_reference.rs:98-171](), [docs/concepts/preview.md:67-71]()

---

## Testing Infrastructure

The `uv-preview` crate exposes testing utilities under the `testing` feature flag to permit isolated unit and integration test assertions [crates/uv-preview/src/lib.rs:138-142]().

- **`test::with_features`**: A scope guard (`FeaturesGuard`) that temporarily activates specified preview flags for the duration of the caller's thread lifetime [crates/uv-preview/src/lib.rs:162-175]().
- **Serial Execution (`MUTEX`)**: A global static mutex ensuring tests relying on preview states run serially [crates/uv-preview/src/lib.rs:147-147]().
- **Thread Locality (`HELD`)**: A thread-local cell (`Cell<bool>`) that verifies threads running preview-dependent logic actively hold a valid `FeaturesGuard` [crates/uv-preview/src/lib.rs:149-156]().

Sources: [crates/uv-preview/src/lib.rs:138-176]()

---

# Page: Dependency Resolution

# Dependency Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [STYLE.md](STYLE.md)
- [crates/uv-resolver/Cargo.toml](crates/uv-resolver/Cargo.toml)
- [crates/uv-resolver/src/dependency_provider.rs](crates/uv-resolver/src/dependency_provider.rs)
- [crates/uv-resolver/src/error.rs](crates/uv-resolver/src/error.rs)
- [crates/uv-resolver/src/lib.rs](crates/uv-resolver/src/lib.rs)
- [crates/uv-resolver/src/pubgrub/dependencies.rs](crates/uv-resolver/src/pubgrub/dependencies.rs)
- [crates/uv-resolver/src/pubgrub/mod.rs](crates/uv-resolver/src/pubgrub/mod.rs)
- [crates/uv-resolver/src/pubgrub/package.rs](crates/uv-resolver/src/pubgrub/package.rs)
- [crates/uv-resolver/src/pubgrub/priority.rs](crates/uv-resolver/src/pubgrub/priority.rs)
- [crates/uv-resolver/src/pubgrub/report.rs](crates/uv-resolver/src/pubgrub/report.rs)
- [crates/uv-resolver/src/resolver/availability.rs](crates/uv-resolver/src/resolver/availability.rs)
- [crates/uv-resolver/src/resolver/batch_prefetch.rs](crates/uv-resolver/src/resolver/batch_prefetch.rs)
- [crates/uv-resolver/src/resolver/mod.rs](crates/uv-resolver/src/resolver/mod.rs)
- [docs/concepts/projects/build.md](docs/concepts/projects/build.md)
- [docs/concepts/projects/config.md](docs/concepts/projects/config.md)
- [docs/concepts/projects/dependencies.md](docs/concepts/projects/dependencies.md)
- [docs/concepts/resolution.md](docs/concepts/resolution.md)
- [docs/guides/package.md](docs/guides/package.md)
- [docs/pip/compatibility.md](docs/pip/compatibility.md)
- [docs/pip/compile.md](docs/pip/compile.md)
- [docs/pip/dependencies.md](docs/pip/dependencies.md)
- [docs/pip/environments.md](docs/pip/environments.md)

</details>



This page provides a high-level overview of uv's dependency resolution subsystem. Dependency resolution takes a list of user-specified requirements and translates them into a set of compatible package versions suitable for the target environment(s). This process involves parsing requirements and sources, applying SAT-solving strategies, forking dependency graphs for environment markers, and producing structured output resolutions.

## Scoping and Child Pages

As a parent page, this section covers high-level concepts and architecture. For deep technical details, please consult the child pages:
- [PubGrub Resolver](#3.1) — Explanation of the PubGrub SAT-solving algorithm, marker environment forking, conflict tracking, and priority system.
- [Requirements and Version Parsing](#3.2) — Parsing of dependency specifications, PEP 440 version handling, PEP 508 markers, and management of Python version requirements.
- [Package Indexes and Index Strategy](#3.3) — Package index configuration, index priority strategies including `FirstIndex` and `UnsafeBestMatch`, flat indexes, alternative indexes, and PyTorch index auto-selection.

---

## Architecture Overview

The primary entrypoint for dependency resolution is the `Resolver` struct [crates/uv-resolver/src/resolver/mod.rs:117-120](). It encapsulates the current state of resolution via `ResolverState` [crates/uv-resolver/src/resolver/mod.rs:124-158](), which tracks constraints, environment information, indexes, and installed packages, coordinating with a `ResolverProvider` for metadata access.

### Resolver Subsystem Components
```mermaid
graph TB
    subgraph "ResolverCore"
        Resolver["Resolver<Provider, InstalledPackages>"]
        ResolverState["ResolverState<InstalledPackages>"]
    end
    
    subgraph "PubGrubAlgorithm"
        PubGrubPackage["PubGrubPackage"]
        PubGrubDependency["PubGrubDependency"]
    end
    
    subgraph "ResolutionContext"
        Manifest["Manifest"]
        Preferences["Preferences"]
        Constraints["Constraints"]
        Urls["Urls"]
        Indexes["Indexes"]
    end
    
    Resolver --> ResolverState
    ResolverState --> Manifest
    
    PubGrubDependency --> PubGrubPackage
    
    Manifest --> Preferences
    Manifest --> Constraints
    Manifest --> Urls
```
Sources: [crates/uv-resolver/src/resolver/mod.rs:117-158]()

---

## Resolution Process Overview

Dependency resolution proceeds in an iterative loop managed by the resolver, handling both platform-specific resolutions and universal multi-environment resolutions. During cold-cache scenarios or deep resolution trees, uv utilizes a batch prefetcher [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49]() to fetch metadata efficiently across candidate versions.

### High-Level Resolution Flow
```mermaid
flowchart TD
    START["Resolver::solve"] --> CREATE["Initialize initial fork states"]
    CREATE --> FORK_LOOP["For each fork: loop"]
    PROPAGATE["pubgrub.unit_propagation"] --> CHECK_RESULT{"Is propagation successful?"}
    CHECK_RESULT -->|Err| ERR_HANDLE["convert_no_solution_err"]
    CHECK_RESULT -->|Ok| RECORD_CONFLICTS["Record conflicts"]
    RECORD_CONFLICTS --> PREFETCH["Batch prefetch metadata"]
    PREFETCH --> SELECT_PKG["Select next package priority"]
    SELECT_PKG --> CHOOSE_VERSION["Choose version via CandidateSelector"]
    CHOOSE_VERSION --> DEPS_GETTER["Fetch dependencies for chosen version"]
    DEPS_GETTER --> ADD_DEPS["Add dependencies to PubGrub state"]
    ADD_DEPS --> BACK_TO_PROP["Continue unit propagation"]
```
Sources: [crates/uv-resolver/src/resolver/mod.rs:117-158](), [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49]()

---

## PubGrub Solver and Package Modeling

uv implements the PubGrub dependency resolution algorithm, optimized for version constraints and efficient conflict-driven backtracking. Packages are modeled using the `PubGrubPackage` struct [crates/uv-resolver/src/pubgrub/package.rs:12-14](), which wraps `PubGrubPackageInner` to distinguish between root requirements, Python versions, system packages, regular packages, and virtual proxy packages (extras, groups, markers) [crates/uv-resolver/src/pubgrub/package.rs:42-93]().

For detailed mechanics of the SAT solver, priority systems, conflict tracking, and forking behavior, see [PubGrub Resolver](#3.1).

Sources: [crates/uv-resolver/src/pubgrub/package.rs:12-93]()

---

# Cross-Space Association Diagrams

## From Natural Language Concepts to Core Code Entities

```mermaid
graph LR
    NL_Resolution["Dependency Resolution"] -- "Implemented by" --> Resolver
    NL_PubGrub["PubGrub Algorithm"] -- "SAT Logic" --> PubGrubState["ResolverState"]
    NL_Manifest["Project Requirements"] -- "Inputs" --> Manifest
    NL_InMemoryIndex["Metadata Cache"] -- "Caching" --> InMemoryIndex
    NL_Forking["Universal Resolution"] -- "Multi-env" --> ForkMap
    NL_PythonReq["Python Version Constraints"] -- "Compatibility" --> PythonRequirement

    subgraph "NaturalLanguageSpace"
        NL_Resolution
        NL_PubGrub
        NL_Manifest
        NL_InMemoryIndex
        NL_Forking
        NL_PythonReq
    end
    
    subgraph "CodeEntitySpace"
        Resolver
        PubGrubState
        Manifest
        InMemoryIndex
        ForkMap
        PythonRequirement
    end
```
Sources: [crates/uv-resolver/src/resolver/mod.rs:117-158]()

## PubGrub Algorithm and Data Structures Mapping

```mermaid
graph TD
    SysPubGrub["PubGrub Algorithm"] -- "Manages" --> Code_PubGrubState["ResolverState"]
    Code_PubGrubState -- "Selects" --> Code_PubGrubPackage["PubGrubPackage"]
    Code_PubGrubState -- "Tracks" --> Code_Incompatibility["Conflicts"]
    Code_PubGrubDependency["PubGrubDependency"] -- "Defines" --> Code_PubGrubPackage
    Code_DerivationTree["DerivationTree"] -- "Formatted by" --> Code_PubGrubReportFormatter["PubGrubReportFormatter"]

    subgraph "AlgorithmConcepts"
        SysPubGrub
    end

    subgraph "ResolverCodeStructures"
        Code_PubGrubState
        Code_PubGrubPackage
        Code_PubGrubDependency
        Code_Incompatibility
        Code_DerivationTree
        Code_PubGrubReportFormatter
    end
```
Sources: [crates/uv-resolver/src/pubgrub/package.rs:12-93](), [crates/uv-resolver/src/pubgrub/dependencies.rs:77-103](), [crates/uv-resolver/src/pubgrub/report.rs:41-75]()

---

**Sources:**
- [crates/uv-resolver/src/resolver/mod.rs:117-158]()
- [crates/uv-resolver/src/pubgrub/package.rs:12-93]()
- [crates/uv-resolver/src/pubgrub/dependencies.rs:77-103]()
- [crates/uv-resolver/src/error.rs:41-140]()
- [crates/uv-resolver/src/pubgrub/report.rs:41-75]()
- [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49]()

---

# Page: PubGrub Resolver

# PubGrub Resolver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-distribution-types/Cargo.toml](crates/uv-distribution-types/Cargo.toml)
- [crates/uv-distribution-types/src/lib.rs](crates/uv-distribution-types/src/lib.rs)
- [crates/uv-distribution-types/src/resolution.rs](crates/uv-distribution-types/src/resolution.rs)
- [crates/uv-requirements/src/lookahead.rs](crates/uv-requirements/src/lookahead.rs)
- [crates/uv-requirements/src/source_tree.rs](crates/uv-requirements/src/source_tree.rs)
- [crates/uv-requirements/src/unnamed.rs](crates/uv-requirements/src/unnamed.rs)
- [crates/uv-resolver-types/src/distribution.rs](crates/uv-resolver-types/src/distribution.rs)
- [crates/uv-resolver-types/src/lib.rs](crates/uv-resolver-types/src/lib.rs)
- [crates/uv-resolver-types/src/output.rs](crates/uv-resolver-types/src/output.rs)
- [crates/uv-resolver/Cargo.toml](crates/uv-resolver/Cargo.toml)
- [crates/uv-resolver/src/candidate_selector.rs](crates/uv-resolver/src/candidate_selector.rs)
- [crates/uv-resolver/src/dependency_provider.rs](crates/uv-resolver/src/dependency_provider.rs)
- [crates/uv-resolver/src/error.rs](crates/uv-resolver/src/error.rs)
- [crates/uv-resolver/src/flat_index.rs](crates/uv-resolver/src/flat_index.rs)
- [crates/uv-resolver/src/fork_indexes.rs](crates/uv-resolver/src/fork_indexes.rs)
- [crates/uv-resolver/src/fork_urls.rs](crates/uv-resolver/src/fork_urls.rs)
- [crates/uv-resolver/src/lib.rs](crates/uv-resolver/src/lib.rs)
- [crates/uv-resolver/src/manifest.rs](crates/uv-resolver/src/manifest.rs)
- [crates/uv-resolver/src/pins.rs](crates/uv-resolver/src/pins.rs)
- [crates/uv-resolver/src/preferences.rs](crates/uv-resolver/src/preferences.rs)
- [crates/uv-resolver/src/pubgrub/dependencies.rs](crates/uv-resolver/src/pubgrub/dependencies.rs)
- [crates/uv-resolver/src/pubgrub/mod.rs](crates/uv-resolver/src/pubgrub/mod.rs)
- [crates/uv-resolver/src/pubgrub/package.rs](crates/uv-resolver/src/pubgrub/package.rs)
- [crates/uv-resolver/src/pubgrub/priority.rs](crates/uv-resolver/src/pubgrub/priority.rs)
- [crates/uv-resolver/src/pubgrub/report.rs](crates/uv-resolver/src/pubgrub/report.rs)
- [crates/uv-resolver/src/resolution/display.rs](crates/uv-resolver/src/resolution/display.rs)
- [crates/uv-resolver/src/resolution/mod.rs](crates/uv-resolver/src/resolution/mod.rs)
- [crates/uv-resolver/src/resolution/output.rs](crates/uv-resolver/src/resolution/output.rs)
- [crates/uv-resolver/src/resolution/requirements_txt.rs](crates/uv-resolver/src/resolution/requirements_txt.rs)
- [crates/uv-resolver/src/resolver/availability.rs](crates/uv-resolver/src/resolver/availability.rs)
- [crates/uv-resolver/src/resolver/batch_prefetch.rs](crates/uv-resolver/src/resolver/batch_prefetch.rs)
- [crates/uv-resolver/src/resolver/index.rs](crates/uv-resolver/src/resolver/index.rs)
- [crates/uv-resolver/src/resolver/mod.rs](crates/uv-resolver/src/resolver/mod.rs)
- [crates/uv-resolver/src/resolver/provider.rs](crates/uv-resolver/src/resolver/provider.rs)
- [crates/uv-resolver/src/resolver/requests.rs](crates/uv-resolver/src/resolver/requests.rs)
- [crates/uv-resolver/src/resolver/resolution.rs](crates/uv-resolver/src/resolver/resolution.rs)
- [crates/uv-resolver/src/resolver/urls.rs](crates/uv-resolver/src/resolver/urls.rs)
- [crates/uv-resolver/src/version_map.rs](crates/uv-resolver/src/version_map.rs)
- [crates/uv-resolver/src/yanks.rs](crates/uv-resolver/src/yanks.rs)
- [crates/uv/tests/pip_install/wheel_variants.rs](crates/uv/tests/pip_install/wheel_variants.rs)

</details>



The **PubGrub Resolver** is the SAT-solving dependency resolution engine used in `uv`, located within `crates/uv-resolver/`. It extends the canonical PubGrub algorithm to handle Python-specific challenges including marker environments, dependency forking, extras, dependency groups, and universal resolution. The resolver asynchronously coordinates metadata fetching while maintaining an incremental, priority-driven conflict resolution process.

Sources: [crates/uv-resolver/src/resolver/mod.rs:1-120]()

---

## Architecture Overview

The resolver core is implemented in Rust within `crates/uv-resolver/src/resolver/mod.rs`. It centers around the primary structures `Resolver` and `ResolverState`:

- `Resolver<Provider, InstalledPackages>`: Orchestrates resolution, maintaining internal state and delegating metadata fetches to a generic `ResolverProvider` [crates/uv-resolver/src/resolver/mod.rs:120-123]().
- `ResolverState`: Internal shared state across forks, tracking constraints, preferences, conflicts, marker environments, workspace data, and candidate selection state [crates/uv-resolver/src/resolver/mod.rs:127-161]().

The solver utilizes the `pubgrub::State` type from the `pubgrub` crate to manage partial solutions, unit propagation, and conflict analysis [crates/uv-resolver/src/resolver/mod.rs:17]().

Diagram Title: Resolver Code Entity Architecture
```mermaid
graph TB
    subgraph "crates/uv-resolver/src/resolver/mod.rs"
        Resolver["Resolver<Provider,InstalledPackages>"]
        ResolverState["ResolverState"]
    end
    
    subgraph "pubgrub crate"
        State["pubgrub::State"]
    end
    
    subgraph "crates/uv-resolver/src/candidate_selector.rs"
        CandidateSelector["CandidateSelector"]
    end
    
    subgraph "crates/uv-resolver/src/resolver/batch_prefetch.rs"
        BatchPrefetcher["BatchPrefetcher"]
    end
    
    subgraph "crates/uv-resolver/src/resolver/provider.rs"
        DefaultResolverProvider["DefaultResolverProvider"]
    end
    
    Resolver --> ResolverState
    ResolverState --> CandidateSelector
    ResolverState --> BatchPrefetcher
    ResolverState --> DefaultResolverProvider
    ResolverState --> State
```

Sources: [crates/uv-resolver/src/resolver/mod.rs:120-161](), [crates/uv-resolver/src/resolver/batch_prefetch.rs:43-49](), [crates/uv-resolver/src/candidate_selector.rs:27-32](), [crates/uv-resolver/src/resolver/provider.rs:91-106]()

---

## PubGrub Package Representation

At the core of the PubGrub algorithm lies the concept of packages as nodes. `uv` defines these using `PubGrubPackage`, which wraps a reference-counted enum `PubGrubPackageInner`. This enum supports specialized variants for different logical kinds of packages relevant to Python resolution:

Diagram Title: PubGrub Package Inner Variants
```mermaid
graph TD
    PubGrubPackage["PubGrubPackage"]
    
    subgraph "PubGrubPackageInner"
        Root["Root"]
        Python["Python"]
        System["System"]
        Package["Package"]
        Extra["Extra"]
        Group["Group"]
        Marker["Marker"]
    end
    
    PubGrubPackage --> Root
    PubGrubPackage --> Python
    PubGrubPackage --> System
    PubGrubPackage --> Package
    PubGrubPackage --> Extra
    PubGrubPackage --> Group
    PubGrubPackage --> Marker
```

### Variant Details

| Variant  | Purpose                                                          | Key Fields                                    |
|----------|------------------------------------------------------------------|-----------------------------------------------|
| `Root`   | The single root of the PubGrub dependency graph                  | `Option<PackageName>`                          |
| `Python` | Represents Python interpreter version environment requirements    | `PubGrubPython`                               |
| `System` | Represents non-Python system dependencies                        | `PackageName`                                 |
| `Package`| Regular Python package with optional markers                     | `name: PackageName, kind: PackageNodeKind, marker: MarkerTree` |
| `Extra`  | Virtual package to handle extras (e.g., `black[colorama]`)       | `name: PackageName, extra: ExtraName, marker: MarkerTree`      |
| `Group`  | Proxy for enabled dependency groups                              | `name: PackageName, group: GroupName, marker: MarkerTree`      |
| `Marker` | Proxy for a base package with marker conditions                  | `name: PackageName, marker: MarkerTree`                      |

Proxy packages (`Extra`, `Group`, `Marker`) ensure that version constraints and dependency logic apply correctly across variants sharing a base package. Furthermore, edge-local source constraints are managed via `PubGrubDependency` and `DependencySource` [crates/uv-resolver/src/pubgrub/dependencies.rs:20-103]().

Sources: [crates/uv-resolver/src/pubgrub/dependencies.rs:20-103]()

---

## Forking Mechanism for Marker Environments

Due to Python's marker system, universal resolution requires simultaneous resolution of conflicting dependencies that apply under different conditions. The resolver **forks** its state, exploring multiple paths in parallel.

The `ResolverEnvironment::get_dependencies_forking()` method splits the dependency graph according to incompatible marker environments or Python version requirements via:
- `fork_version_by_marker()`: Splits based on marker expressions attached to package versions [crates/uv-resolver/src/resolver/environment.rs:71]().
- `fork_version_by_python_requirement()`: Splits forks according to Python version constraints [crates/uv-resolver/src/resolver/environment.rs:74]().

Diagram Title: Forking Workflow Code Entities
```mermaid
graph TD
    PackageSelected["PackageSelected"]
    GetDeps["ResolverEnvironment::get_dependencies_forking"]
    MarkerCheck["MarkerCompatibilityCheck"]
    ForkTypeDetection["ForkTypeDetection"]
    VersionFork["fork_version_by_marker"]
    PythonSplit["fork_version_by_python_requirement"]
    GenerateForks["GenerateForkedEnvironments"]

    PackageSelected --> GetDeps
    GetDeps --> MarkerCheck
    MarkerCheck --> ForkTypeDetection
    ForkTypeDetection --> VersionFork
    ForkTypeDetection --> PythonSplit
    VersionFork --> GenerateForks
    PythonSplit --> GenerateForks
```

Sources: [crates/uv-resolver/src/resolver/mod.rs:66-75](), [crates/uv-resolver/src/resolver/environment.rs:67-75]()

---

## Conflict Tracking and Priority System

The resolver uses conflict tracking and a priority system to handle backtracking and version selection. Every package accumulates conflict counts reflecting how often it causes or suffers from resolution conflicts.

The constant:
```rust
const CONFLICT_THRESHOLD: usize = 5;
```
determines when a package crosses the threshold to trigger prioritization adjustments [crates/uv-resolver/src/resolver/mod.rs:117-119]().

Sources: [crates/uv-resolver/src/resolver/mod.rs:117-119]()

---

## Performance Optimizations via VersionMap

To mitigate excessive iterations over hundreds of failing package versions, `VersionMap` implements an optimized availability check [crates/uv-resolver/src/version_map.rs:34-37]().
- When built from `SimpleDetailMetadata` (PyPI "simple API" metadata), unavailable versions are clustered and tracked to avoid explicit enumeration [crates/uv-resolver/src/version_map.rs:50-119]().
- Caches distribution files and metadata to enable rapid inclusion/exclusion during candidate selection.

Sources: [crates/uv-resolver/src/version_map.rs:34-119]()

---

## Batch Prefetching Optimization

To reduce network latency, `BatchPrefetcher` heuristically triggers multi-version metadata prefetching after multiple failed attempts to find a suitable version [crates/uv-resolver/src/resolver/batch_prefetch.rs:43-122]().

Diagram Title: Batch Prefetching Sequence
```mermaid
sequenceDiagram
    participant Resolver
    participant BatchPrefetcher as "BatchPrefetcher [crates/uv-resolver/src/resolver/batch_prefetch.rs]"
    participant MetadataRequests as "MetadataRequests [crates/uv-resolver/src/resolver/requests.rs]"
    
    Resolver->>BatchPrefetcher: version_tried(package, version)
    Resolver->>BatchPrefetcher: prefetch_batches(...)
    
    opt should_prefetch() == true
        BatchPrefetcher->>MetadataRequests: request_package(name, index)
    end
```

- Prefetching triggers after 5 failed version tries, then 10, 20, and every 20 subsequent attempts [crates/uv-resolver/src/resolver/batch_prefetch.rs:160-164]().
- Prefetches up to 50 versions per batch to saturate the task pool [crates/uv-resolver/src/resolver/batch_prefetch.rs:98]().

Sources: [crates/uv-resolver/src/resolver/batch_prefetch.rs:43-165]()

---

## Pre-release Handling Strategy

The resolver defaults to an **if-necessary** prerelease mode, attempting resolution using stable releases first and reverting to pre-releases if no solution is found [crates/uv-resolver/src/candidate_selector.rs:27-56]().
- Managed by `CandidateSelector`, configured via options and manifest settings [crates/uv-resolver/src/candidate_selector.rs:27-56]().
- Enforces package-specific pre-release policies during selection [crates/uv-resolver/src/candidate_selector.rs:93-124]().

Sources: [crates/uv-resolver/src/candidate_selector.rs:27-124]()

---

## Error Reporting and Conflict Reasoning

The resolver builds rich error diagnostic trees rendered with human-readable explanations.
- Raw PubGrub derivation trees are represented by `ErrorTree` [crates/uv-resolver/src/error.rs:188]().
- `PubGrubReportFormatter` formats conflicts, including versions, yanks, and Python markers [crates/uv-resolver/src/pubgrub/report.rs:43-58]().

Sources: [crates/uv-resolver/src/error.rs:188](), [crates/uv-resolver/src/pubgrub/report.rs:43-58]()

---

## Summary

The PubGrub Resolver in `uv` is a robust SAT solver optimized for Python package dependency resolution. It integrates proxy packages, marker environment forking, dynamic conflict priorities, `VersionMap` caching, and asynchronous batch prefetching.

Sources: [crates/uv-resolver/src/resolver/mod.rs:1-120](), [crates/uv-resolver/src/resolver/batch_prefetch.rs:43-165](), [crates/uv-resolver/src/candidate_selector.rs:27-124](), [crates/uv-resolver/src/error.rs:188](), [crates/uv-resolver/src/pubgrub/report.rs:43-58]()

---

# Page: Requirements and Version Parsing

# Requirements and Version Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-configuration/src/dependency_groups.rs](crates/uv-configuration/src/dependency_groups.rs)
- [crates/uv-configuration/src/extras.rs](crates/uv-configuration/src/extras.rs)
- [crates/uv-distribution-types/src/dist_error.rs](crates/uv-distribution-types/src/dist_error.rs)
- [crates/uv-distribution-types/src/requires_python.rs](crates/uv-distribution-types/src/requires_python.rs)
- [crates/uv-distribution/src/diagnostics.rs](crates/uv-distribution/src/diagnostics.rs)
- [crates/uv-installer/src/preparer.rs](crates/uv-installer/src/preparer.rs)
- [crates/uv-normalize/src/extra_name.rs](crates/uv-normalize/src/extra_name.rs)
- [crates/uv-normalize/src/group_name.rs](crates/uv-normalize/src/group_name.rs)
- [crates/uv-normalize/src/lib.rs](crates/uv-normalize/src/lib.rs)
- [crates/uv-normalize/src/package_name.rs](crates/uv-normalize/src/package_name.rs)
- [crates/uv-pep440/Cargo.toml](crates/uv-pep440/Cargo.toml)
- [crates/uv-pep440/src/lib.rs](crates/uv-pep440/src/lib.rs)
- [crates/uv-pep440/src/version.rs](crates/uv-pep440/src/version.rs)
- [crates/uv-pep440/src/version_ranges.rs](crates/uv-pep440/src/version_ranges.rs)
- [crates/uv-pep440/src/version_specifier.rs](crates/uv-pep440/src/version_specifier.rs)
- [crates/uv-pep508/src/cursor.rs](crates/uv-pep508/src/cursor.rs)
- [crates/uv-pep508/src/marker/algebra.rs](crates/uv-pep508/src/marker/algebra.rs)
- [crates/uv-pep508/src/marker/environment.rs](crates/uv-pep508/src/marker/environment.rs)
- [crates/uv-pep508/src/marker/lowering.rs](crates/uv-pep508/src/marker/lowering.rs)
- [crates/uv-pep508/src/marker/mod.rs](crates/uv-pep508/src/marker/mod.rs)
- [crates/uv-pep508/src/marker/parse.rs](crates/uv-pep508/src/marker/parse.rs)
- [crates/uv-pep508/src/marker/simplify.rs](crates/uv-pep508/src/marker/simplify.rs)
- [crates/uv-pep508/src/marker/tree.rs](crates/uv-pep508/src/marker/tree.rs)
- [crates/uv-publish/Cargo.toml](crates/uv-publish/Cargo.toml)
- [crates/uv-publish/src/trusted_publishing.rs](crates/uv-publish/src/trusted_publishing.rs)
- [crates/uv-publish/src/trusted_publishing/pypi.rs](crates/uv-publish/src/trusted_publishing/pypi.rs)
- [crates/uv-requirements-txt/Cargo.toml](crates/uv-requirements-txt/Cargo.toml)
- [crates/uv-requirements-txt/src/lib.rs](crates/uv-requirements-txt/src/lib.rs)
- [crates/uv-requirements-txt/src/requirement.rs](crates/uv-requirements-txt/src/requirement.rs)
- [crates/uv-requirements/Cargo.toml](crates/uv-requirements/Cargo.toml)
- [crates/uv-requirements/src/lib.rs](crates/uv-requirements/src/lib.rs)
- [crates/uv-requirements/src/sources.rs](crates/uv-requirements/src/sources.rs)
- [crates/uv-requirements/src/specification.rs](crates/uv-requirements/src/specification.rs)
- [crates/uv-resolver/src/marker.rs](crates/uv-resolver/src/marker.rs)
- [crates/uv-resolver/src/pubgrub/range.rs](crates/uv-resolver/src/pubgrub/range.rs)
- [crates/uv-resolver/src/python_requirement.rs](crates/uv-resolver/src/python_requirement.rs)
- [crates/uv-scripts/Cargo.toml](crates/uv-scripts/Cargo.toml)
- [crates/uv-scripts/src/lib.rs](crates/uv-scripts/src/lib.rs)
- [crates/uv/tests/pip/pip_check.rs](crates/uv/tests/pip/pip_check.rs)
- [crates/uv/tests/pip/pip_uninstall.rs](crates/uv/tests/pip/pip_uninstall.rs)

</details>



## Purpose and Scope

This document details how **uv** parses and processes package requirements and version constraints according to Python packaging standards. It encompasses:

- Parsing of PEP 508 requirement specifications, including environment marker expressions via Algebraic Decision Diagrams (ADDs) [crates/uv-pep508/src/marker/algebra.rs:1-47]().
- Handling PEP 440-compliant version parsing and version specifiers [crates/uv-pep440/src/version.rs:22-50](), [crates/uv-pep440/src/version_specifier.rs:30-42]().
- Extraction of requirements from diverse sources including `requirements.txt`, `pyproject.toml`, and PEP 723 scripts using `RequirementsSpecification` and `RequirementsSource` [crates/uv-requirements/src/specification.rs:58-96](), [crates/uv-requirements/src/sources.rs:11-34]().
- Conversion of version specifiers to version ranges for dependency resolution [crates/uv-pep440/src/version_specifier.rs:80-144]().
- Management of Python interpreter version constraints via the `PythonRequirement` abstraction [crates/uv-resolver/src/python_requirement.rs:9-22]().

Sources: `crates/uv-pep508/src/marker/algebra.rs:1-47](), [crates/uv-pep440/src/version.rs:22-50](), [crates/uv-pep440/src/version_specifier.rs:30-42](), [crates/uv-requirements/src/specification.rs:58-96](), [crates/uv-requirements/src/sources.rs:11-34](), [crates/uv-resolver/src/python_requirement.rs:9-22]()

---

## PEP 508 Requirements and Markers

`uv` fully supports the [PEP 508](https://peps.python.org/pep-0508/) standard, which defines dependency requirement strings with package names, optional extras, version constraints or direct URLs, and conditional environment markers.

### Requirement Structure

The fundamental type representing a parsed requirement is the generic struct `Requirement<T>` in `uv-pep508`, where `T` models URL behavior. It encapsulates the package name, requested extras, version constraints, and markers [crates/uv-pep508/src/lib.rs:129-147]().

```mermaid
graph TD
    RequirementT["Requirement<T>"] --> VersionOrUrl["VersionOrUrl"]
    RequirementT --> MarkerTree["MarkerTree"]
    VersionOrUrl --> VersionSpecifiers["VersionSpecifiers"]
    VersionOrUrl --> VerbatimUrl["VerbatimUrl"]
```
*Figure 1: PEP 508 Requirement Structure to Code Entities*

Sources: `crates/uv-pep508/src/lib.rs:129-147]()

---

### Marker Algebra and Evaluation

**uv** represents PEP 508 environment markers with **Algebraic Decision Diagrams (ADDs)**, enabling canonical, normalized marker trees that allow efficient logical operations [crates/uv-pep508/src/marker/algebra.rs:1-32]().

- The main representation is the `MarkerTree`, a reduced, ordered DAG representing marker variables and conjunctions/disjunctions [crates/uv-pep508/src/marker/algebra.rs:21-31]().
- The implementation provides polynomial-time conjunction and negation, which is critical for universal dependency resolution [crates/uv-pep508/src/marker/algebra.rs:33-41]().
- Markers represent distinct environment values, managed through the global `INTERNER` and referenced by `NodeId` [crates/uv-pep508/src/marker/algebra.rs:70-76]():

| Category            | Rust Type               | Examples                                               |
|---------------------|------------------------|--------------------------------------------------------|
| Version Markers     | `MarkerValueVersion`    | `implementation_version`, `python_version`, `python_full_version` [crates/uv-pep508/src/marker/tree.rs:54-71]() |
| String Markers      | `MarkerValueString`     | `os_name`, `sys_platform`, `platform_machine` [crates/uv-pep508/src/marker/tree.rs:74-126]() |
| List Markers        | `MarkerValueList`       | `extras`, `dependency_groups` [crates/uv-pep508/src/marker/tree.rs:132-146]() |

Additionally, `requires_python` analyzes `MarkerTree` instances to extract version boundaries for Python requirements [crates/uv-resolver/src/marker.rs:11-100]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["Environment Marker Expression"] --> B["Python Version Range Constraint"]
    end
    subgraph CodeEntitySpace
        C["MarkerTree"] -->|"requires_python()"| D["RequiresPythonRange"]
    end
    A -.-> C
    B -.-> D
```
*Figure 2: Marker Analysis Mapping from Natural Language to Code Entities*

Sources: `crates/uv-pep508/src/marker/algebra.rs:1-47](), [crates/uv-pep508/src/marker/tree.rs:54-146](), [crates/uv-resolver/src/marker.rs:11-100]()

---

## PEP 440 Versioning

`uv` leverages the `uv-pep440` crate to parse and handle Python versions and version specifiers per [PEP 440](https://peps.python.org/pep-0440/).

### Version Representation

The `Version` struct represents normalized Python versions. It handles release segments, pre-release, post-release, dev-release labels, and local version identifiers [crates/uv-pep440/src/version.rs:195-208]().

Sources: `crates/uv-pep440/src/version.rs:195-208]()

---

### Version Specifiers and Ranges

`VersionSpecifiers` represent a sorted immutable list of version specifiers, such as `>=2.1, <3` [crates/uv-pep440/src/version_specifier.rs:30-42](). Each `VersionSpecifier` consists of an `Operator` and a `Version` [crates/uv-pep440/src/version_specifier.rs:30-36]().

Supported operators include:

| Syntax | Enum Variant       | Meaning                       |
|--------|--------------------|-------------------------------|
| `==`   | `Operator::Equal`  | Exact match [crates/uv-pep440/src/version.rs:22-25]() |
| `== *` | `Operator::EqualStar` | Wildcard match (e.g. `==2.8.*`) [crates/uv-pep440/src/version.rs:25-27]() |
| `~=`   | `Operator::TildeEqual` | Compatible release operator [crates/uv-pep440/src/version.rs:38-41]() |
| `===`  | `Operator::ExactEqual` | Arbitrary equality (discouraged) [crates/uv-pep440/src/version.rs:27-33]() |
| `!=`   | `Operator::NotEqual`| Version exclusion [crates/uv-pep440/src/version.rs:34-37]() |

`VersionSpecifiers` convert into PubGrub-compatible ranges via `VersionSpecifiers::from_release_only_bounds` and related helper functions [crates/uv-pep440/src/version_specifier.rs:80-144]().

```mermaid
classDiagram
    class VersionSpecifiers {
        -Box~VersionSpecifier[]~
        +contains(version:Version) bool
        +from_str(s: &str) Self
    }
    class VersionSpecifier {
        +Operator operator
        +Version version
    }
    class Operator {
        <<enumeration>>
        Equal
        EqualStar
        ExactEqual
        NotEqual
        TildeEqual
        LessThan
        LessThanEqual
        GreaterThan
        GreaterThanEqual
    }
    VersionSpecifiers --> VersionSpecifier
    VersionSpecifier --> Operator
```
*Figure 3: PEP 440 Version Specifiers*

Sources: `crates/uv-pep440/src/version.rs:22-50](), [crates/uv-pep440/src/version_specifier.rs:30-42](), [crates/uv-pep440/src/version_specifier.rs:80-144]()

---

## Requirement Collection and Sources

`uv` collects requirements from diverse sources using the `RequirementsSpecification` and `RequirementsSource` abstractions.

### Requirements Specification

The `RequirementsSpecification` struct in `uv-requirements` is the central container for requirements gathered during project setup or compilation [crates/uv-requirements/src/specification.rs:58-96](). It includes project name, requirements, constraints, overrides, index configurations, and source trees [crates/uv-requirements/src/specification.rs:58-96]().

Sources: `crates/uv-requirements/src/specification.rs:58-96]()

### Source Types and PEP 723

`uv` supports various file formats via the `RequirementsSource` enum:

- **Requirements Files**: `.txt` or `.in` files [crates/uv-requirements/src/sources.rs:21]().
- **Project Files**: `pyproject.toml`, `setup.py`, and `setup.cfg` [crates/uv-requirements/src/sources.rs:23-28]().
- **PEP 723 Scripts**: Python scripts with inline metadata blocks [crates/uv-requirements/src/sources.rs:17]().

The `Pep723Script` struct in `uv-scripts` handles reading and parsing these inline metadata blocks [crates/uv-scripts/src/lib.rs:158-196]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        E["Input Requirements File/Source"] --> F["Parsed Package Requirements"]
    end
    subgraph CodeEntitySpace
        G["RequirementsSource"] -->|"from_requirements_file()"| H["RequirementsSpecification"]
        H -->|"from_source()"| I["UnresolvedRequirementSpecification"]
    end
    E -.-> G
    F -.-> I
```
*Figure 4: Requirement Source Processing from Natural Language to Code Entities*

Sources: `crates/uv-requirements/src/specification.rs:58-106](), [crates/uv-requirements/src/sources.rs:11-34](), [crates/uv-scripts/src/lib.rs:158-196]()

---

## Python Requirement Management

`uv` abstracts Python interpreter version constraints using the `PythonRequirement` struct in `uv-resolver` [crates/uv-resolver/src/python_requirement.rs:9-22]().

### PythonRequirement Abstraction

The `PythonRequirement` encapsulates:
- `source`: The origin of the requirement (`PythonRequirementSource`) [crates/uv-resolver/src/python_requirement.rs:11]().
- `exact`: The exact installed version of Python (`Version`) [crates/uv-resolver/src/python_requirement.rs:13]().
- `installed`: The installed version range (`RequiresPython`) [crates/uv-resolver/src/python_requirement.rs:15]().
- `target`: The version range for which `uv` is resolving [crates/uv-resolver/src/python_requirement.rs:19]().
- `target_marker`: A `MarkerTree` representation of the target [crates/uv-resolver/src/python_requirement.rs:21]().

It provides methods for constructing requirements from interpreters, marker environments, or python versions (`from_interpreter`, `from_marker_environment`, `from_python_version`), as well as narrowing and splitting constraints (`narrow`, `split`) [crates/uv-resolver/src/python_requirement.rs:43-152]().

Sources: `crates/uv-resolver/src/python_requirement.rs:9-152]()

---

## Normalization and URLs

### Package and Group Normalization

Package names, extra names, and dependency group names are normalized according to standard rules. Lowercasing and replacing runs of punctuation with hyphens are handled via normalization traits and functions [crates/uv-normalize/src/lib.rs](), [crates/uv-normalize/src/group_name.rs]().

Sources: `crates/uv-normalize/src/lib.rs](), [crates/uv-normalize/src/group_name.rs]()

### Verbatim URLs and Parsed URLs

For requirements that involve direct URLs or specific distribution types, `uv` preserves original user input via `VerbatimUrl` or `VerbatimParsedUrl` to ensure reproducibility and credential handling [crates/uv-requirements-txt/src/lib.rs:57-58]().

```mermaid
graph TD
    ReqText["PEP 508 string"] --> RequirementFromStr["Requirement::from_str"]
    RequirementFromStr --> RequirementStruct["Requirement struct"]
    RequirementStruct --> VersionOrUrl["VersionOrUrl enum"]
    VersionOrUrl --> VerbatimParsedUrl["VerbatimParsedUrl"]
    VerbatimParsedUrl --> ParsedUrl["ParsedUrl"]
    RequirementStruct --> MarkerTree["MarkerTree"]
```
*Figure 5: Summary of parsing pipeline from textual requirement to internal representation*

Sources: `crates/uv-requirements-txt/src/lib.rs:57-58]()

---

# Page: Package Indexes and Index Strategy

# Package Indexes and Index Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-client/src/html.rs](crates/uv-client/src/html.rs)
- [crates/uv-console/Cargo.toml](crates/uv-console/Cargo.toml)
- [crates/uv-console/src/lib.rs](crates/uv-console/src/lib.rs)
- [crates/uv-distribution-types/src/file.rs](crates/uv-distribution-types/src/file.rs)
- [crates/uv-distribution-types/src/index.rs](crates/uv-distribution-types/src/index.rs)
- [crates/uv-distribution-types/src/index_url.rs](crates/uv-distribution-types/src/index_url.rs)
- [crates/uv-git-types/Cargo.toml](crates/uv-git-types/Cargo.toml)
- [crates/uv-globfilter/Cargo.toml](crates/uv-globfilter/Cargo.toml)
- [crates/uv-normalize/Cargo.toml](crates/uv-normalize/Cargo.toml)
- [crates/uv-pep508/Cargo.toml](crates/uv-pep508/Cargo.toml)
- [crates/uv-pep508/src/lib.rs](crates/uv-pep508/src/lib.rs)
- [crates/uv-pep508/src/unnamed.rs](crates/uv-pep508/src/unnamed.rs)
- [crates/uv-pep508/src/verbatim_url.rs](crates/uv-pep508/src/verbatim_url.rs)
- [crates/uv-pypi-types/src/simple_json.rs](crates/uv-pypi-types/src/simple_json.rs)
- [crates/uv-redacted/Cargo.toml](crates/uv-redacted/Cargo.toml)
- [crates/uv-redacted/src/lib.rs](crates/uv-redacted/src/lib.rs)
- [crates/uv-torch/Cargo.toml](crates/uv-torch/Cargo.toml)
- [crates/uv-torch/src/accelerator.rs](crates/uv-torch/src/accelerator.rs)
- [crates/uv-torch/src/backend.rs](crates/uv-torch/src/backend.rs)
- [crates/uv-torch/src/lib.rs](crates/uv-torch/src/lib.rs)
- [docs/concepts/indexes.md](docs/concepts/indexes.md)
- [docs/guides/integration/pytorch.md](docs/guides/integration/pytorch.md)

</details>



---

## Purpose and Scope

The package index subsystem manages how `uv` discovers, authenticates with, parses, and queries package repositories. It handles both standard PEP 503-compliant registries (like PyPI or private devpi servers) and flat/alternative file structures. Furthermore, it incorporates specialized logic like PyTorch index auto-selection via hardware accelerator detection (`uv-torch`) and HTTP caching overrides for registries with misconfigured cache-control headers.

Sources: [crates/uv-distribution-types/src/index.rs:131-186](), [crates/uv-torch/src/backend.rs:1-50]()

---

## Index Configuration and Models

In `uv`, an index is represented primarily by the `Index` struct, which encapsulates the URL, optional name, and behavioral flags such as `explicit` or `default` [crates/uv-distribution-types/src/index.rs:131-176]().

### Key Data Structures

- **`IndexUrl`**: An enum representing the location of an index. It can be a PyPI URL (`IndexUrl::Pypi`), a custom HTTP URL (`IndexUrl::Url`), or a local filesystem path (`IndexUrl::Path`) [crates/uv-distribution-types/src/index_url.rs:33-38](). It supports relative path disambiguation to distinguish between local paths and index names [crates/uv-distribution-types/src/index_url.rs:125-144]().
- **`Index`**: The complete index configuration entity includes metadata fields such as:
    - `name`: Optional identifier (`IndexName`) to refer to an index elsewhere in the configuration [crates/uv-distribution-types/src/index.rs:145]().
    - `url`: The actual endpoint or path (`IndexUrl`) of the index [crates/uv-distribution-types/src/index.rs:149]().
    - `explicit`: Marks whether the index is explicit, meaning it will only be used if explicitly referenced via `[tool.uv.sources]` configuration [crates/uv-distribution-types/src/index.rs:150-165]().
    - `default`: If set to `true`, this index replaces PyPI as the default fallback [crates/uv-distribution-types/src/index.rs:166-176]().
- **`IndexCacheControl`**: Manages caching policies for Simple API endpoints and static file downloads, overriding headers where registries publish overly strict restrictions [crates/uv-distribution-types/src/index.rs:19-58]().

### Diagram: Configuration to Code Entities Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User Index TOML Config"] --> NL2["Index Name and Explicit Flags"]
    end

    subgraph "Code Entity Space"
        NL1 --> E1["Index struct"]
        E1 --> E2["IndexUrl enum"]
        E1 --> E3["IndexName"]
        E2 --> E4["IndexUrl::Pypi"]
        E2 --> E5["IndexUrl::Url"]
        E2 --> E6["IndexUrl::Path"]
        NL2 --> E7["Index::explicit"]
        NL2 --> E8["Index::default"]
    end
```

Sources: [crates/uv-distribution-types/src/index.rs:131-186](), [crates/uv-distribution-types/src/index_url.rs:33-38]()

---

## Index Priority Strategies

`uv` supports different strategies to determine how packages are resolved when multiple indexes contain the same package. These strategies are critical to avoid dependency confusion and maintain consistency [docs/concepts/indexes.md:112-137]().

### Available Strategies

| Strategy | Description | Security |
| :--- | :--- | :--- |
| `FirstIndex` (Default) | Stops at the first index containing the package. Only considers versions from that index. | High (Prevents confusion attacks) |
| `UnsafeFirstMatch` | Search across all, but prefer the first index with a compatible version. | Low |
| `UnsafeBestMatch` | Aggregates all versions from all indexes and selects the best globally. | Lowest (Pip-like behavior) |

### Explicit Indexes and Index Pinning

Indexes marked with `explicit = true` are hidden from global search. Packages on these indexes only appear if explicitly requested by pinning in `[tool.uv.sources]` [crates/uv-distribution-types/src/index.rs:150-165]().

### Diagram: Resolver Strategy & Explicit Filtering

```mermaid
graph TD
    subgraph "Natural Language & Policy"
        P1["Explicit Index Request"] --> P2["Index Strategy Selection"]
    end

    subgraph "Code Entity Space"
        P1 --> CE1["Index::explicit"]
        P2 --> CE2["IndexStrategy"]
        CE1 --> CE3["Source Pinning Check"]
        CE2 --> CE4["FirstIndex"]
        CE2 --> CE5["UnsafeBestMatch"]
    end
```

Sources: [crates/uv-distribution-types/src/index.rs:150-165](), [docs/concepts/indexes.md:112-137]()

---

## Flat Indexes and Alternative Indexes

Besides standard PEP 503-compliant registry indexes, `uv` supports flat indexes such as those provided by `--find-links` [crates/uv-distribution-types/src/index.rs:183-186]().

- **Resolution Logic**: File locations are parsed into structured targets (`RelativeUrl` or `AbsoluteUrl`) via `FileLocation::new` [crates/uv-distribution-types/src/file.rs:73-90]().
- **Local HTML Files**: Local HTML files are supported as flat indexes, parsed using `SimpleDetailHTML::parse` from `uv-client` [crates/uv-client/src/html.rs:58-113](), allowing users to point to a local directory containing an `index.html` as a source of wheels.
- **Relative Path Resolution**: Relative paths in `--index` or `--find-links` are resolved against the directory provided by the root directory context [crates/uv-distribution-types/src/index_url.rs:45-48]().

Sources: [crates/uv-client/src/html.rs:58-113](), [crates/uv-distribution-types/src/index.rs:180-186](), [crates/uv-distribution-types/src/index_url.rs:45-48](), [crates/uv-distribution-types/src/file.rs:73-90]()

---

## PyTorch Index Auto-Selection Strategy

PyTorch distributes wheels across dedicated indexes based on accelerator type (CPU, CUDA, ROCm) [docs/guides/integration/pytorch.md:21-31](). `uv` uses the `uv-torch` crate to automate this selection through hardware detection and explicit mode overrides.

### TorchMode and Index Mapping

- `TorchMode` defines modes like `Auto`, `Cpu`, `Cu132`, `Rocm72`, etc [crates/uv-torch/src/backend.rs:57-192]().
- System accelerator detection is handled by `Accelerator::detect`, which queries environment overrides (`UV_CUDA_DRIVER_VERSION`, `UV_AMD_GPU_ARCHITECTURE`), NVIDIA driver interfaces, ROCm utilities, and PCI device listings [crates/uv-torch/src/accelerator.rs:82-164]().

### Diagram: PyTorch Selection to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["PyTorch Accelerator Configuration"] --> N2["TorchMode Auto/CUDA Selection"]
    end

    subgraph "Code Entity Space"
        N1 --> C1["TorchMode enum"]
        N2 --> C2["Accelerator::detect"]
        C1 --> C3["TorchMode::Auto"]
        C1 --> C4["TorchMode::Cpu"]
        C1 --> C5["TorchMode::Cu130"]
        C1 --> C6["TorchMode::Rocm72"]
        C2 --> C7["AmdGpuArchitecture"]
    end
```

Sources: [crates/uv-torch/src/backend.rs:57-192](), [crates/uv-torch/src/accelerator.rs:82-164](), [docs/guides/integration/pytorch.md:21-125]()

---

## Cache Control Overrides

`uv` overrides HTTP cache headers for specific hosts like `download.pytorch.org` and `pypi.nvidia.com` to `"max-age=365000000, immutable, public"` via `IndexCacheControl::artifact_cache_control` [crates/uv-distribution-types/src/index.rs:38-57](). This is a workaround for registries that accidentally serve static wheels with `no-cache` or `must-revalidate` headers, ensuring performance isn't degraded by redundant downloads [crates/uv-distribution-types/src/index.rs:44-50]().

Sources: [crates/uv-distribution-types/src/index.rs:19-58](), [crates/uv-distribution-types/src/index_url.rs:31-144]()

---

# Page: Distribution Pipeline

# Distribution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-client/Cargo.toml](crates/uv-client/Cargo.toml)
- [crates/uv-client/src/base_client.rs](crates/uv-client/src/base_client.rs)
- [crates/uv-client/src/cached_client.rs](crates/uv-client/src/cached_client.rs)
- [crates/uv-client/src/error.rs](crates/uv-client/src/error.rs)
- [crates/uv-client/src/flat_index.rs](crates/uv-client/src/flat_index.rs)
- [crates/uv-client/src/lib.rs](crates/uv-client/src/lib.rs)
- [crates/uv-client/src/registry_client.rs](crates/uv-client/src/registry_client.rs)
- [crates/uv-distribution/src/distribution_database.rs](crates/uv-distribution/src/distribution_database.rs)
- [crates/uv-distribution/src/error.rs](crates/uv-distribution/src/error.rs)
- [crates/uv-distribution/src/source/mod.rs](crates/uv-distribution/src/source/mod.rs)
- [crates/uv-publish/src/lib.rs](crates/uv-publish/src/lib.rs)
- [crates/uv/tests/it/network.rs](crates/uv/tests/it/network.rs)
- [crates/uv/tests/it/publish.rs](crates/uv/tests/it/publish.rs)
- [crates/uv/tests/tool/tool_upgrade.rs](crates/uv/tests/tool/tool_upgrade.rs)

</details>



## Purpose and Scope

The Distribution Pipeline in `uv` manages the lifecycle of acquiring Python packages from diverse sources and preparing them for installation. This encompasses fetching package metadata from registries, downloading pre-built wheels, building source distributions (sdists), and extracting necessary metadata. The pipeline supports multiple distribution types—wheels from indexes or direct URLs, source distributions from registries, Git repositories, and local paths or directories (including editables).

This page provides a high-level overview of these processes, connecting the client's role in fetching with building and metadata extraction. Detailed technical coverage is available in child pages. For dependency resolution, see [Dependency Resolution](#3). For package installation details, see [Installation System](#5). For index configuration, see [Settings and Configuration](#2.2).

Sources: [crates/uv-distribution/src/distribution_database.rs:63-87](), [crates/uv-distribution/src/source/mod.rs:1-171]()

---

## Distribution Types

The pipeline accommodates various distribution types as defined in `uv-distribution-types`. The `DistributionDatabase` component handles translating these references into usable wheels or metadata [crates/uv-distribution/src/distribution_database.rs:56-65]().

| Distribution Type | Description | Example | Cache Location |
|:------------------|:------------|:--------|:---------------|
| `BuiltDist::Registry` | Wheels from package indexes | `example-1.0.0-py3-none-any.whl` | `CacheBucket::Wheels` with index path |
| `BuiltDist::DirectUrl` | Wheels from direct URLs | `https://example.com/pkg.whl` | `CacheBucket::Wheels` with URL hash |
| `BuiltDist::Path` | Local wheel files | `file:///local/path/pkg.whl` | `CacheBucket::Wheels` with URL hash |
| `SourceDist::Registry` | Source distributions from indexes| `example-1.0.0.tar.gz` | `CacheBucket::SourceDistributions` |
| `SourceDist::Git` | Git repositories | `git+https://...@main` | `CacheBucket::Git` |
| `SourceDist::Directory` | Local source directories (editable) | `/local/project/path` | Not cached (editable sources) |

Sources: [crates/uv-distribution/src/distribution_database.rs:1-65](), [crates/uv-distribution/src/source/mod.rs:105-136]()

---

## Architecture Overview

The central orchestrator of the distribution pipeline is the `DistributionDatabase` [crates/uv-distribution/src/distribution_database.rs:68-76](). It bridges between abstract distribution types resolved by the dependency resolver and concrete local artifacts (wheels or extracted metadata). This struct manages concurrency for downloads via an `Arc<Semaphore>` [crates/uv-distribution/src/distribution_database.rs:80-97](), directs source distribution builds, and interfaces with the registry client for fetching.

Title: Distribution Pipeline Core Architecture

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    Req["PackageRequest"]
    DistType["DistributionTypes"]
  end

  subgraph "CodeEntitySpace"
    DistDB["DistributionDatabase<Context>"]
    RegClient["RegistryClient"]
    SourceBuilder["SourceDistributionBuilder<'a, Context>"]
    Cache["Cache"]
  end

  Req -->|"resolves to"| DistType
  DistType -->|"Dist"| DistDB
  DistDB -->|"get_wheel()"| RegClient
  DistDB -->|"build_wheel()"| SourceBuilder
  RegClient -->|"reads/writes"| Cache
  SourceBuilder -->|"caches build"| Cache
```

This diagram bridges natural language concepts to concrete Rust types, illustrating how package requests enter `DistributionDatabase`, which coordinates between `RegistryClient` and `SourceDistributionBuilder` to yield wheels or metadata.

Sources: [crates/uv-distribution/src/distribution_database.rs:66-98]()

---

## Registry Client and Package Fetching

The `RegistryClient` provides a high-level interface for querying package indexes. It supports PyPI Simple API in several formats (HTML, JSON, MessagePack), plus local and remote "flat" indexes (e.g., `--find-links`) via the `FlatIndexClient` [crates/uv-client/src/flat_index.rs:122-137]().

Title: Registry Client Architecture and Middleware Stack

```mermaid
graph LR
  subgraph "CodeEntitySpace"
    Client["RegistryClient"]
    FlatIdx["FlatIndexClient<'a>"]
    BaseBld["BaseClientBuilder<'a>"]
    CachedCli["CachedClient"]
    Auth["AuthMiddleware"]
    Retry["UvRetryMiddleware"]
    Offline["OfflineMiddleware"]
  end

  Client -->|"uses"| CachedCli
  CachedCli -->|"wraps"| Offline
  Offline -->|"retries"| Retry
  Retry -->|"authenticates"| Auth
  BaseBld -->|"builds"| Client
  FlatIdx -->|"queries index"| CachedCli
```

- The **`RegistryClient`** wraps a `CachedClient` that manages HTTP caching and deserialization [crates/uv-client/src/registry_client.rs:1-50]().
- Underlying is a `BaseClient` built via `BaseClientBuilder` with middleware for authentication, retries, and offline support [crates/uv-client/src/base_client.rs:100-188]().
- The client supports index location prioritization, index strategies, and auto-selection logic [crates/uv-client/src/registry_client.rs:54-100]().

For a deep dive into endpoints, TLS, retries, and Simple API parsing, see [Registry Client and Package Fetching](#4.1).

Sources: [crates/uv-client/src/registry_client.rs:53-188](), [crates/uv-client/src/base_client.rs:100-188](), [crates/uv-client/src/flat_index.rs:122-137]()

---

## Source Distribution Building

When no suitable pre-built wheel is available, or building is explicitly requested, `uv` builds packages from source distributions using the `SourceDistributionBuilder` [crates/uv-distribution/src/distribution_database.rs:68-76](). Key aspects:

- Supports PEP 517 build system integration with isolation mode to ensure clean build environments.
- Manages multiple source types (directory, git, URL) and fetches or materializes sources on disk [crates/uv-distribution/src/source/mod.rs:101-137]().
- Implements concurrency control and serialization around build operations to avoid conflicts.
- Interfaces with the generalized build context traits to run build backends [crates/uv-distribution/src/distribution_database.rs:68-76]().
- Provides a `StaticMetadataDatabase` [crates/uv-distribution/src/source/mod.rs:62-71]() to access distribution metadata without requiring a build interpreter when possible.

For comprehensive details on build isolation, unpacking, and build backends, see [Source Distribution Building](#4.2) and [Build Backend](#13).

Sources: [crates/uv-distribution/src/distribution_database.rs:68-76](), [crates/uv-distribution/src/source/mod.rs:62-171]()

---

## Wheel Handling and Metadata

Efficient handling of wheels and their metadata is critical to `uv`’s performance:

- **Metadata Extraction**: `uv` extracts wheel metadata (`METADATA` file) without full downloads when possible.
- It leverages:
  - **PEP 658 endpoints**: Metadata files served alongside wheels in PyPI indices.
  - **HTTP Range Requests**: To fetch only the ZIP central directory and metadata file remotely [crates/uv-client/src/registry_client.rs:60-76]().
  - **Full wheel download**: As fallback when partial reads are unsupported.
- Validates that extracted metadata matches expected distribution names and versions [crates/uv-distribution/src/error.rs:85-107]().

For deep dives into wheel naming, platform tag matching, and prioritization, see [Wheel Handling and Metadata](#4.3).

Sources: [crates/uv-distribution/src/error.rs:85-107](), [crates/uv-client/src/registry_client.rs:60-76]()

---

## Caching System

Caching underpins the pipeline’s efficiency. Key points include:

- Organized into discrete buckets such as `Wheels`, `SourceDistributions`, `Git`, and `FlatIndex`.
- Cache entries are managed via `CacheEntry` and related cache abstractions [crates/uv-cache/src/lib.rs:1-30]().
- Uses revision tracking (`Revision`) to ensure caches are fresh, especially for mutable sources like Git or direct URLs [crates/uv-distribution/src/source/mod.rs:54-61]().
- The cache layers integrate closely with HTTP clients and the download/build lifecycle, supporting concurrency via semaphores [crates/uv-distribution/src/distribution_database.rs:80-97]().

For details on content-addressed storage, cache freshness keys, and CLI management commands, see [Caching System](#4.4).

Sources: [crates/uv-distribution/src/distribution_database.rs:80-97](), [crates/uv-cache/src/lib.rs:1-30]()

---

# Summary

The Distribution Pipeline is the core `uv` subsystem responsible for retrieving, building, and preparing Python packages for installation. It combines a sophisticated registry client supporting multiple index formats with a powerful source distribution builder and efficient caching and metadata extraction mechanisms. These components work in concert to ensure fast, reliable handling of numerous Python packaging scenarios.

Sources: [crates/uv-distribution/src/distribution_database.rs:63-87]()

---

# See Also

- [Registry Client and Package Fetching](#4.1)
- [Source Distribution Building](#4.2)
- [Wheel Handling and Metadata](#4.3)
- [Caching System](#4.4)

---

# Page: Registry Client and Package Fetching

# Registry Client and Package Fetching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-cli/src/compat.rs](crates/uv-cli/src/compat.rs)
- [crates/uv-client/Cargo.toml](crates/uv-client/Cargo.toml)
- [crates/uv-client/src/base_client.rs](crates/uv-client/src/base_client.rs)
- [crates/uv-client/src/cached_client.rs](crates/uv-client/src/cached_client.rs)
- [crates/uv-client/src/error.rs](crates/uv-client/src/error.rs)
- [crates/uv-client/src/flat_index.rs](crates/uv-client/src/flat_index.rs)
- [crates/uv-client/src/html.rs](crates/uv-client/src/html.rs)
- [crates/uv-client/src/lib.rs](crates/uv-client/src/lib.rs)
- [crates/uv-client/src/linehaul.rs](crates/uv-client/src/linehaul.rs)
- [crates/uv-client/src/registry_client.rs](crates/uv-client/src/registry_client.rs)
- [crates/uv-client/src/retry.rs](crates/uv-client/src/retry.rs)
- [crates/uv-client/src/tls.rs](crates/uv-client/src/tls.rs)
- [crates/uv-client/tests/it/cached_client.rs](crates/uv-client/tests/it/cached_client.rs)
- [crates/uv-client/tests/it/http_util.rs](crates/uv-client/tests/it/http_util.rs)
- [crates/uv-client/tests/it/remote_metadata.rs](crates/uv-client/tests/it/remote_metadata.rs)
- [crates/uv-client/tests/it/ssl_certs.rs](crates/uv-client/tests/it/ssl_certs.rs)
- [crates/uv-client/tests/it/user_agent_version.rs](crates/uv-client/tests/it/user_agent_version.rs)
- [crates/uv-dev/src/wheel_metadata.rs](crates/uv-dev/src/wheel_metadata.rs)
- [crates/uv-distribution-types/src/file.rs](crates/uv-distribution-types/src/file.rs)
- [crates/uv-distribution/src/distribution_database.rs](crates/uv-distribution/src/distribution_database.rs)
- [crates/uv-distribution/src/error.rs](crates/uv-distribution/src/error.rs)
- [crates/uv-distribution/src/source/mod.rs](crates/uv-distribution/src/source/mod.rs)
- [crates/uv-publish/src/lib.rs](crates/uv-publish/src/lib.rs)
- [crates/uv-pypi-types/src/simple_json.rs](crates/uv-pypi-types/src/simple_json.rs)
- [crates/uv/tests/it/network.rs](crates/uv/tests/it/network.rs)
- [crates/uv/tests/it/publish.rs](crates/uv/tests/it/publish.rs)
- [crates/uv/tests/tool/tool_upgrade.rs](crates/uv/tests/tool/tool_upgrade.rs)
- [docs/concepts/authentication/certificates.md](docs/concepts/authentication/certificates.md)

</details>



## Purpose and Scope

This document details the registry client subsystem in `uv`, which interacts with PyPI-compatible package indexes, supports the PyPI Simple API across HTML, JSON, and MessagePack formats, handles flat indexes (such as `--find-links`), manages TLS and retries, and operates the HTTP caching layer.

Sources: [crates/uv-client/src/registry_client.rs:50-189](), [crates/uv-client/src/flat_index.rs:125-139](), [crates/uv-client/src/cached_client.rs:40-201]()

---

## Architecture Overview

The subsystem is organized into several key layers:
- **`RegistryClient`**: The high-level interface communicating with PyPI-compatible registries, handling multiple index URLs, authentication, caching, and content negotiation. Implemented in `crates/uv-client/src/registry_client.rs`.
- **`FlatIndexClient`**: Manages `--find-links` style flat indexes (local directories or remote HTML pages). Implemented in `crates/uv-client/src/flat_index.rs`.
- **`CachedClient`**: Wraps the base HTTP client with custom caching functionality, parsing, and storing serialized metadata while respecting HTTP cache semantics. Implemented in `crates/uv-client/src/cached_client.rs`.
- **`BaseClient`**: Core HTTP client wrapping `reqwest::Client` with middleware for authentication, retries, offline mode, and TLS configuration. Implemented in `crates/uv-client/src/base_client.rs`.

### Diagram: Component to Code Entity Mapping

```mermaid
graph TB
    subgraph "RegistryClient_Layer"
        RCB["RegistryClientBuilder"]
        RC["RegistryClient"]
    end

    subgraph "FlatIndex_Layer"
        FIC["FlatIndexClient"]
    end

    subgraph "HTTP_Client_Stack"
        CC["CachedClient"]
        BC["BaseClient"]
        AM["AuthMiddleware"]
        RWC["reqwest::Client"]
    end

    subgraph "External_Indexes"
        PYPI["PyPI Simple API"]
        FLAT["Flat Indexes"]
    end

    RCB --> RC
    RC --> CC
    FIC --> CC
    CC --> BC
    BC --> AM
    AM --> RWC

    RC --> PYPI
    FIC --> FLAT
```

Sources: [crates/uv-client/src/registry_client.rs:50-189](), [crates/uv-client/src/cached_client.rs:200-201](), [crates/uv-client/src/base_client.rs:50-120](), [crates/uv-client/src/flat_index.rs:125-139]()

---

## 1. RegistryClient and Builder

`RegistryClient` queries package indexes following PyPI Simple API conventions, supporting multiple index URLs and different index strategies (`IndexStrategy`). It transparently manages authentication, retries, and HTTP caching by wrapping `CachedClient` [crates/uv-client/src/registry_client.rs:50-189]().

`RegistryClientBuilder` configures index locations, strategies, torch backends, caches, and client middleware [crates/uv-client/src/registry_client.rs:54-189](). It invokes `cache_index_credentials` to store credentials for known index URLs and their root URLs [crates/uv-client/src/registry_client.rs:150-170]().

Sources: [crates/uv-client/src/registry_client.rs:50-189]()

---

## 2. Simple API Format Support and Content Negotiation

`RegistryClient` supports the PyPI Simple API with multi-format content negotiation:
- **HTML (`text/html`)**: Legacy format parsed by `SimpleDetailHTML` [crates/uv-client/src/html.rs:45-113]().
- **JSON (`application/vnd.pypi.simple.v1+json`)**: Structured JSON parsed into `PypiSimpleDetail` [crates/uv-pypi-types/src/simple_json.rs:20-29]().
- **MessagePack (`application/x.pypi.v1+msgpack`)**: Zero-copy binary format using `OwnedArchive` [crates/uv-client/src/cached_client.rs:83-103]().

### Diagram: Simple API Content Negotiation Data Flow

```mermaid
graph TB
    RC["RegistryClient"] --> CONTENT_NEGOTIATION{"Content Negotiation"}
    
    CONTENT_NEGOTIATION -->|application/vnd.pypi.simple.v1+json| JSON["PypiSimpleDetail"]
    CONTENT_NEGOTIATION -->|application/x.pypi.v1+msgpack| MSGPACK["OwnedArchive"]
    CONTENT_NEGOTIATION -->|text/html| HTML["SimpleDetailHTML"]
    
    JSON --> FILES["Vec<PypiFile>"]
    MSGPACK --> FILES
    HTML --> FILES
```

Sources: [crates/uv-client/src/registry_client.rs:50-189](), [crates/uv-client/src/html.rs:45-113](), [crates/uv-pypi-types/src/simple_json.rs:20-29](), [crates/uv-client/src/cached_client.rs:83-103]()

---

## 3. Flat Index Support (`--find-links`)

`FlatIndexClient` manages flat indexes specified via `--find-links` [crates/uv-client/src/flat_index.rs:125-139](). 
- When an index URL points to a local directory path, it enumerates files directly [crates/uv-client/src/flat_index.rs:179-191]().
- When it points to a remote URL or file, it fetches and parses the HTML index [crates/uv-client/src/flat_index.rs:192-196]().
- Results are aggregated into `FlatIndexEntries` [crates/uv-client/src/flat_index.rs:74-81]().

Sources: [crates/uv-client/src/flat_index.rs:74-196]()

---

## 4. HTTP Client Stack and Middleware

`BaseClient` wraps `reqwest::Client` to configure TLS certificates, authentication middleware (`AuthMiddleware`), retry policies (`RetryTransientMiddleware`), offline mode, and connection timeouts [crates/uv-client/src/base_client.rs:50-120](). Transient network errors and HTTP 5xx errors are retried according to the configured retry strategy [crates/uv-client/src/base_client.rs:46-46]().

Sources: [crates/uv-client/src/base_client.rs:50-120]()

---

## 5. CachedClient: HTTP Caching Layer

`CachedClient` wraps `BaseClient` to provide HTTP caching, conditional revalidation, offline fallback, and serialization via either `rmp_serde` (Serde) or `rkyv` (zero-copy archives) [crates/uv-client/src/cached_client.rs:40-103](). 

- **`CacheControl`**: Governs revalidation behavior per request [crates/uv-client/src/cached_client.rs:178-188]().
- **`Cacheable`**: Trait abstracting (de)serialization for cached data types [crates/uv-client/src/cached_client.rs:40-54]().
- **Zero-Copy Deserialization**: Achieved via `rkyv` archives (`OwnedArchive`), allowing cache policy checks on the fast path without full deserialization overhead [crates/uv-client/src/cached_client.rs:82-103]().

Sources: [crates/uv-client/src/cached_client.rs:40-188]()

---

# Page: Source Distribution Building

# Source Distribution Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/deny.toml](.cargo/deny.toml)
- [.github/workflows/check-release.yml](.github/workflows/check-release.yml)
- [.github/workflows/publish-crates.yml](.github/workflows/publish-crates.yml)
- [.github/workflows/publish-mirror.yml](.github/workflows/publish-mirror.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Cargo.toml](Cargo.toml)
- [crates/uv-build-frontend/Cargo.toml](crates/uv-build-frontend/Cargo.toml)
- [crates/uv-build-frontend/src/error.rs](crates/uv-build-frontend/src/error.rs)
- [crates/uv-build-frontend/src/lib.rs](crates/uv-build-frontend/src/lib.rs)
- [crates/uv-cache/src/archive.rs](crates/uv-cache/src/archive.rs)
- [crates/uv-dispatch/src/lib.rs](crates/uv-dispatch/src/lib.rs)
- [crates/uv-distribution/src/archive.rs](crates/uv-distribution/src/archive.rs)
- [crates/uv-distribution/src/source/revision.rs](crates/uv-distribution/src/source/revision.rs)
- [crates/uv-errors/Cargo.toml](crates/uv-errors/Cargo.toml)
- [crates/uv-extract/Cargo.toml](crates/uv-extract/Cargo.toml)
- [crates/uv-extract/src/error.rs](crates/uv-extract/src/error.rs)
- [crates/uv-extract/src/stream.rs](crates/uv-extract/src/stream.rs)
- [crates/uv-extract/src/sync.rs](crates/uv-extract/src/sync.rs)
- [crates/uv-fastid/Cargo.toml](crates/uv-fastid/Cargo.toml)
- [crates/uv-fastid/src/lib.rs](crates/uv-fastid/src/lib.rs)
- [crates/uv-types/src/traits.rs](crates/uv-types/src/traits.rs)
- [dist-workspace.toml](dist-workspace.toml)
- [scripts/check-cargo-bans.py](scripts/check-cargo-bans.py)
- [scripts/check-cargo-bans.py.lock](scripts/check-cargo-bans.py.lock)

</details>



## Purpose and Scope

This page details how **uv** handles building source distributions (sdists) into wheels via PEP 517 build backend integration. It covers the multi-layer architecture coordinating dependency resolution, build isolation, source extraction, and build invocation through Python build backends. Topics include build isolation strategies, concurrency management, and the `BuildDispatch` architecture orchestrating resolver, installer, and builder subsystems.

Per PEP 625, **uv** accepts `.tar.gz` source distributions, and built wheels must use stored, DEFLATE, or zstd compression [crates/uv-metadata/src/lib.rs:48-51]().

Sources:
- [crates/uv-metadata/src/lib.rs:48-51]()

---

## Architecture Overview

The source distribution building system relies on a layered architecture integrated via the `BuildDispatch` abstraction to prevent cyclic crate dependencies.

### Component Relationship Diagram

```mermaid
graph TB
    subgraph "CLI and Resolver Layer"
        Resolver["uv_resolver"]
        Installer["uv_installer"]
    end

    subgraph "Orchestration Layer"
        BuildDispatch["BuildDispatch (crates/uv-dispatch/src/lib.rs)"]
        BuildContext["BuildContext (crates/uv-types/src/traits.rs)"]
    end

    subgraph "PEP 517 Backend Layer"
        SourceBuildContext["SourceBuildContext (crates/uv-build-frontend/src/lib.rs)"]
        Pep517Backend["Pep517Backend (crates/uv-build-frontend/src/lib.rs)"]
    end

    Resolver --> BuildDispatch
    Installer --> BuildDispatch

    BuildDispatch -.implements.-> BuildContext

    BuildDispatch --> SourceBuildContext
    SourceBuildContext --> Pep517Backend
```

**Explanation:**
- `BuildDispatch` defined in `crates/uv-dispatch/src/lib.rs` implements the `BuildContext` trait defined in `crates/uv-types/src/traits.rs` [crates/uv-dispatch/src/lib.rs:153-181](), [crates/uv-types/src/traits.rs:92-162]().
- It coordinates between package resolvers, installers, and source build frontends (`uv-build-frontend`).
- `Pep517Backend` handles parsing `pyproject.toml` and invoking build backend hooks [crates/uv-build-frontend/src/lib.rs:56-178]().

Sources:
- [crates/uv-dispatch/src/lib.rs:1-181]()
- [crates/uv-types/src/traits.rs:92-162]()
- [crates/uv-build-frontend/src/lib.rs:56-178]()

---

## Build Isolation Strategies

Build isolation controls the environment in which source distributions are compiled, ensuring reproducible builds isolated from the user's global site-packages.

| Mode       | Description                                                                                                                                                                      |
|------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Isolated   | Creates an ephemeral virtual environment dedicated to the build, installing all required build dependencies as declared by `build-system.requires`.                             |
| Shared     | Uses a shared or existing environment without isolation, reusing previously installed build dependencies [crates/uv-types/src/traits.rs:123-125]().                             |
| Disabled   | Source distribution builds are disabled entirely; only pre-built wheels are permitted [crates/uv-types/src/traits.rs:118-122]().                                               |

When building sdists in isolated mode, `BuildDispatch` creates a temporary virtual environment matching the base Python interpreter, resolves and installs build dependencies recursively, and invokes the PEP 517 build backend.

Sources:
- [crates/uv-types/src/traits.rs:118-125]()
- [crates/uv-dispatch/src/lib.rs:153-181]()

---

## The BuildDispatch Architecture

`BuildDispatch` serves as the central orchestrator implementing `BuildContext` across `uv-resolver`, `uv-installer`, and `uv-build-frontend` [crates/uv-dispatch/src/lib.rs:1-3]().

### Struct Fields and Context

`BuildDispatch` holds references to key runtime services:
- Registry client (`RegistryClient`) and cache (`Cache`) [crates/uv-dispatch/src/lib.rs:154-155]()
- Python interpreter (`Interpreter`) and constraints (`Constraints`) [crates/uv-dispatch/src/lib.rs:156-157]()
- Index locations and flat indexes [crates/uv-dispatch/src/lib.rs:158-160]()
- Build isolation strategy (`BuildIsolation`) and configuration options (`BuildOptions`) [crates/uv-dispatch/src/lib.rs:163-167]()

### Natural Language to Code Entity Mapping: BuildDispatch Orchestration

```mermaid
classDiagram
    class BuildDispatch {
        +client: RegistryClient
        +cache: Cache
        +interpreter: Interpreter
        +build_isolation: BuildIsolation
        +build_options: BuildOptions
        +config_settings: ConfigSettings
    }
    class BuildContext {
        <<trait>>
        +tar_backend()
        +interpreter()
        +cache()
        +build_isolation()
        +resolve()
    }
    class SourceBuildContext {
        +build()
    }

    BuildContext <|.. BuildDispatch : implements
    BuildDispatch --> SourceBuildContext : delegates source builds
```

**Explanation:**
- Bridges the abstract concept of build orchestration to concrete structs like `BuildDispatch` in `crates/uv-dispatch/src/lib.rs` and the trait `BuildContext` in `crates/uv-types/src/traits.rs`.

Sources:
- [crates/uv-dispatch/src/lib.rs:153-181]()
- [crates/uv-types/src/traits.rs:92-162]()

---

## Source Distribution Extraction and Revision Tracking

Before building, source distributions are unpacked and extracted.

### Streaming Extraction

- **uv** uses asynchronous streaming extraction via `uv_extract::unzip` and `uv_extract::unzip_and_hash` to handle archives without requiring full disk buffering [crates/uv-extract/src/stream.rs:78-110]().

### Revision Tracking

The `Revision` struct uniquely identifies a source distribution state:
- Contains a secure random `RevisionId` [crates/uv-distribution/src/source/revision.rs:72-87]().
- Stores calculated cryptographic hashes (`HashDigests`) and optional archive size [crates/uv-distribution/src/source/revision.rs:14-19]().
- Enables content-addressable caching for source builds [crates/uv-distribution/src/source/revision.rs:8-14]().

### Natural Language to Code Entity Mapping: Revision Tracking Entities

```mermaid
classDiagram
    class Revision {
        -id: RevisionId
        -hashes: HashDigests
        -size: Option~u64~
        +id()
        +hashes()
        +size()
        +with_hashes()
        +with_size()
    }
    class RevisionId {
        -0: Id
        +as_str()
    }
    class HashDigests {
        +empty()
    }

    Revision --> RevisionId : contains
    Revision --> HashDigests : tracks
```

**Explanation:**
- Associates the conceptual revision tracking state with the Rust struct `Revision` and `RevisionId` defined in `crates/uv-distribution/src/source/revision.rs`.

Sources:
- [crates/uv-extract/src/stream.rs:78-110]()
- [crates/uv-distribution/src/source/revision.rs:8-87]()

---

## PEP 517 Build System Integration

The `uv-build-frontend` crate integrates with PEP 517 build backends.

### PyProject.toml and Backend Parsing

- `PyProjectToml` parses `pyproject.toml` files to inspect `[build-system]` requirements and backend definitions [crates/uv-build-frontend/src/lib.rs:64-102]().
- `Pep517Backend` extracts the `backend` string, backend requirements, and optional `backend-path` for in-tree build backends [crates/uv-build-frontend/src/lib.rs:166-178]().
- If no build system is declared, a default fallback to `setuptools.build_meta:__legacy__` is applied [crates/uv-build-frontend/src/lib.rs:55-62]().

### Error Handling

The build frontend defines robust error variants under `uv_build_frontend::Error`:
- `InvalidSourceDist` when neither `pyproject.toml` nor `setup.py` are present [crates/uv-build-frontend/src/error.rs:25-26]().
- `InvalidPyprojectTomlSyntax` and `InvalidPyprojectTomlSchema` for structural validation [crates/uv-build-frontend/src/error.rs:27-32]().
- `CommandFailed` and `BuildBackend` when backend hooks fail during execution [crates/uv-build-frontend/src/error.rs:44-47]().

Sources:
- [crates/uv-build-frontend/src/lib.rs:55-178]()
- [crates/uv-build-frontend/src/error.rs:19-58]()

---

# Page: Wheel Handling and Metadata

# Wheel Handling and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [crates/uv-distribution-filename/Cargo.toml](crates/uv-distribution-filename/Cargo.toml)
- [crates/uv-distribution-filename/src/expanded_tags.rs](crates/uv-distribution-filename/src/expanded_tags.rs)
- [crates/uv-distribution-filename/src/lib.rs](crates/uv-distribution-filename/src/lib.rs)
- [crates/uv-distribution-filename/src/variant_label.rs](crates/uv-distribution-filename/src/variant_label.rs)
- [crates/uv-distribution-filename/src/wheel.rs](crates/uv-distribution-filename/src/wheel.rs)
- [crates/uv-distribution-filename/src/wheel_tag.rs](crates/uv-distribution-filename/src/wheel_tag.rs)
- [crates/uv-distribution-types/src/variant_json.rs](crates/uv-distribution-types/src/variant_json.rs)
- [crates/uv-distribution-types/src/variants_json.rs](crates/uv-distribution-types/src/variants_json.rs)
- [crates/uv-distribution-types/tests/variants_json.rs](crates/uv-distribution-types/tests/variants_json.rs)
- [crates/uv-distribution/src/download.rs](crates/uv-distribution/src/download.rs)
- [crates/uv-distribution/src/variant/mod.rs](crates/uv-distribution/src/variant/mod.rs)
- [crates/uv-distribution/src/variant/nvidia.rs](crates/uv-distribution/src/variant/nvidia.rs)
- [crates/uv-metadata/Cargo.toml](crates/uv-metadata/Cargo.toml)
- [crates/uv-metadata/src/lib.rs](crates/uv-metadata/src/lib.rs)
- [crates/uv-platform-tags/src/abi_tag.rs](crates/uv-platform-tags/src/abi_tag.rs)
- [crates/uv-platform-tags/src/language_tag.rs](crates/uv-platform-tags/src/language_tag.rs)
- [crates/uv-platform-tags/src/lib.rs](crates/uv-platform-tags/src/lib.rs)
- [crates/uv-platform-tags/src/platform.rs](crates/uv-platform-tags/src/platform.rs)
- [crates/uv-platform-tags/src/platform_tag.rs](crates/uv-platform-tags/src/platform_tag.rs)
- [crates/uv-platform-tags/src/tags.rs](crates/uv-platform-tags/src/tags.rs)
- [crates/uv-pypi-types/src/metadata/metadata10.rs](crates/uv-pypi-types/src/metadata/metadata10.rs)
- [crates/uv-pypi-types/src/metadata/metadata23.rs](crates/uv-pypi-types/src/metadata/metadata23.rs)
- [crates/uv-pypi-types/src/metadata/metadata_resolver.rs](crates/uv-pypi-types/src/metadata/metadata_resolver.rs)
- [crates/uv-pypi-types/src/metadata/mod.rs](crates/uv-pypi-types/src/metadata/mod.rs)
- [crates/uv-pypi-types/src/metadata/pyproject_toml.rs](crates/uv-pypi-types/src/metadata/pyproject_toml.rs)
- [crates/uv-pypi-types/src/metadata/requires_dist.rs](crates/uv-pypi-types/src/metadata/requires_dist.rs)
- [crates/uv-resolver-types/src/metadata.rs](crates/uv-resolver-types/src/metadata.rs)
- [crates/uv-resolver/src/prioritized_distribution.rs](crates/uv-resolver/src/prioritized_distribution.rs)
- [crates/uv-trampoline-builder/Cargo.toml](crates/uv-trampoline-builder/Cargo.toml)
- [crates/uv-trampoline-builder/src/lib.rs](crates/uv-trampoline-builder/src/lib.rs)
- [crates/uv/tests/pip_install/wheel_variant_compatibility.rs](crates/uv/tests/pip_install/wheel_variant_compatibility.rs)
- [hawk.toml](hawk.toml)

</details>



## Purpose and Scope

This document details the management of Python wheel distributions within `uv`, focusing on:

- Wheel filename parsing and validation against [PEP 427](https://peps.python.org/pep-0427/) specifications [crates/uv-distribution-filename/src/wheel.rs:36-40]().
- Extracting and reading core metadata from built wheels and source distributions [crates/uv-metadata/src/lib.rs:133-163]().
- Matching wheel platform, ABI, and language tags with the runtime environment (`Tags`) [crates/uv-platform-tags/src/tags.rs:113-129]().
- Validating and scoring wheel variants via PEP 825/850 metadata specifications [crates/uv-distribution-types/src/variants_json.rs:116-125]().
- Ranking and prioritizing available distributions for dependency resolution and installation [crates/uv-resolver/src/prioritized_distribution.rs:36-56]().

Sources:
[crates/uv-distribution-filename/src/wheel.rs:36-40](), [crates/uv-metadata/src/lib.rs:133-163](), [crates/uv-platform-tags/src/tags.rs:113-129](), [crates/uv-distribution-types/src/variants_json.rs:116-125](), [crates/uv-resolver/src/prioritized_distribution.rs:36-56]()

---

## Wheel Format and Filename Parsing

Wheels adhere to the [PEP 427](https://peps.python.org/pep-0427/) filename pattern:

```
{distribution}-{version}(-{build})?-{python_tag}-{abi_tag}-{platform_tag}.whl
```

This naming convention encodes the distribution name, version, optional build tag, Python compatibility tags, ABI tags, and platform support tags.

### Implementation Details

- The Rust struct `WheelFilename` represents the parsed components of a wheel filename [crates/uv-distribution-filename/src/wheel.rs:36-40]().
- Parsing is performed by stripping the `.whl` extension and splitting the stem [crates/uv-distribution-filename/src/wheel.rs:63-74]().
- Fields parsed include:
  - `name`: stored as a normalized package name (`PackageName`) [crates/uv-distribution-filename/src/wheel.rs:37]().
  - `version`: a PEP 440 validated `Version` [crates/uv-distribution-filename/src/wheel.rs:38]().
  - `tags`: includes Python, ABI, and platform tags encapsulated as a `WheelTag` enum variant [crates/uv-distribution-filename/src/wheel.rs:39](), [crates/uv-distribution-filename/src/wheel_tag.rs:19]().
- `WheelFilename` implements formatting to reconstruct canonical wheel filename strings [crates/uv-distribution-filename/src/wheel.rs:50-60]().
- It provides a `cache_key()` method to compute a consistent identifier (max length 64 characters), utilizing full version-tag strings or digest-based truncated forms for cache indexing [crates/uv-distribution-filename/src/wheel.rs:138-160]().
- At a higher abstraction level, `DistFilename` dispatches parsing between wheels and source distributions based on file extensions [crates/uv-distribution-filename/src/lib.rs:40-74]().

Sources:
[crates/uv-distribution-filename/src/wheel.rs:36-160](), [crates/uv-distribution-filename/src/wheel_tag.rs:19](), [crates/uv-distribution-filename/src/lib.rs:40-74]()

---

## Wheel Tag Structures and Platform Tags

### Tag Concepts

Wheel tags describe compatibility and are grouped into three categories:

| Code Entity      | Role                                      | Example values                                |
|------------------|-------------------------------------------|----------------------------------------------|
| `LanguageTag`    | Python interpreter versions or implementations | `py3`, `cp310`, `pypy39`                      |
| `AbiTag`         | Application Binary Interface tag           | `none`, `abi3`, `cp310m`, `abi3t`             |
| `PlatformTag`    | OS and architecture platform compatibility  | `any`, `manylinux_2_24_x86_64`, `win_amd64`  |

### ABI Tag Details

- The `AbiTag` enum supports language-specific variants, including stable ABI (`abi3`) and freethreaded Python builds (`abi3t`), CPython-specific configuration bits like debug or pymalloc (`CPythonAbiVariants`), and interpreters including PyPy, GraalPy, and Pyston [crates/uv-platform-tags/src/abi_tag.rs:24-39](), [crates/uv-platform-tags/src/abi_tag.rs:109-133]().
- Methods like `is_stable_abi()` and `pretty()` provide stability checks and human-readable descriptions [crates/uv-platform-tags/src/abi_tag.rs:135-184]().

### Platform Tag Details

- `PlatformTag` encodes OS release info and CPU architecture [crates/uv-platform-tags/src/platform_tag.rs:58-129]().
- Variants represent Linux distributions (manylinux versions, musllinux), macOS, Windows flavors, Android, BSDs, Illumos, Solaris, Pyodide, Emscripten, and iOS [crates/uv-platform-tags/src/platform_tag.rs:71-128]().
- Query methods include `is_any()`, `is_linux()`, `is_macos()`, `is_android()`, `is_windows()` [crates/uv-platform-tags/src/platform_tag.rs:162-208]().

### Architecture

- The `Arch` enum lists supported CPU architectures like `X86_64`, `Aarch64`, `Powerpc64Le`, with helper functions for minimum compatible manylinux minor versions and string parsing [crates/uv-platform-tags/src/platform.rs:149-216]().

### Platform Tag Compatibility Matching

- The `Tags` struct maintains a prioritized mapping of compatible `(LanguageTag, AbiTag, PlatformTag)` combinations for a given runtime environment [crates/uv-platform-tags/src/tags.rs:113-129]().
- It tracks the highest-priority tag triple (`best`) and builds an internal nested `FxHashMap` for fast validation [crates/uv-platform-tags/src/tags.rs:136-165]().
- `Tags::from_env` constructs compatible tag sets from runtime parameters and options [crates/uv-platform-tags/src/tags.rs:169-187]().
- Compatibility is verified using `WheelFilename::is_compatible()` and `WheelFilename::compatibility()` [crates/uv-distribution-filename/src/wheel.rs:105-118]().

### Diagram: Filename Parsing and Tag Matching Architecture (Natural Language to Code Entity Space)

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    NL_Parse["Parse Wheel Filename"]
    NL_Match["Match Environment Tags"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    WF["WheelFilename"]
    ParseFn["WheelFilename::from_str"]
    TagsStruct["Tags"]
    EnvTags["Tags::from_env"]
    Comp["WheelFilename::is_compatible"]
  end

  NL_Parse --> ParseFn
  ParseFn --> WF
  NL_Match --> EnvTags
  EnvTags --> TagsStruct
  WF --> Comp
  TagsStruct --> Comp
```

Sources:
[crates/uv-distribution-filename/src/wheel.rs:105-118](), [crates/uv-platform-tags/src/tags.rs:113-187](), [crates/uv-platform-tags/src/platform_tag.rs:58-129](), [crates/uv-platform-tags/src/platform.rs:149-216](), [crates/uv-platform-tags/src/abi_tag.rs:24-184]()

---

## Metadata Extraction and Archive Validation

### Archive Inspection and `.dist-info` Discovery

- Built wheels are zip archives inspected using `async_zip` via `ZipFileReader` [crates/uv-metadata/src/lib.rs:9-13], [crates/uv-metadata/src/lib.rs:137-138]().
- `find_archive_dist_info()` scans archive entries for the `.dist-info/METADATA` file, enforcing that exactly one `.dist-info` directory matching the package name exists [crates/uv-metadata/src/lib.rs:78-111]().
- `read_archive_metadata()` extracts and returns the contents of the `METADATA` file from a zip reader [crates/uv-metadata/src/lib.rs:133-163]().
- Flat unzipped wheels are scanned via `find_flat_dist_info()` [crates/uv-metadata/src/lib.rs:187-190]().

Sources:
[crates/uv-metadata/src/lib.rs:9-13], [crates/uv-metadata/src/lib.rs:78-163], [crates/uv-metadata/src/lib.rs:187-190]()

---

## Wheel Variants and Metadata Properties

### Variant Handling (`variant.json`)

- Experimental wheel variants (PEP 825 / PEP 850) are managed via `VariantsJsonContent` and validated against the wheel's filename label [crates/uv-distribution-types/src/variants_json.rs:15-17], [crates/uv-distribution-types/src/variants_json.rs:116-125]().
- `validate_archive_variant()` reads and validates `variant.json` inside zipped wheels [crates/uv-metadata/src/lib.rs:166-185]().
- `check_wheel_variant_compatibility()` verifies that wheel variant properties are supported by the target runtime system when `PreviewFeature::WheelVariants` is enabled [crates/uv-distribution/src/download.rs:24-49]().

Sources:
[crates/uv-distribution-types/src/variants_json.rs:15-17], [crates/uv-distribution-types/src/variants_json.rs:116-125](), [crates/uv-metadata/src/lib.rs:166-185](), [crates/uv-distribution/src/download.rs:24-49]()

---

## Wheel Compatibility and Prioritization

### Prioritized Distributions

- Distributions are filtered and ordered within `PrioritizedDistInner` based on compatibility with target environment tags, version specifiers, and variant scoring [crates/uv-resolver/src/prioritized_distribution.rs:37-56]().
- `WheelFilename::tag_compatibility()` checks platform and ABI tag matches against `Tags` to determine `TagCompatibility` [crates/uv-distribution-filename/src/wheel.rs:120-122]().

### Diagram: Distribution Prioritization Architecture (Natural Language to Code Entity Space)

```mermaid
graph LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    NL_Rank["Rank Available Distributions"]
    NL_Filter["Evaluate Compatibility & Fallbacks"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    WF["WheelFilename"]
    Compat["WheelFilename::compatibility"]
    TagCompat["TagCompatibility"]
    TagsStruct["Tags"]
    PrioDist["PrioritizedDistInner"]
  end

  NL_Rank --> PrioDist
  NL_Filter --> Compat
  WF --> Compat
  Compat --> TagCompat
  TagsStruct --> Compat
  PrioDist --> WF
```

Sources:
[crates/uv-distribution-filename/src/wheel.rs:120-122](), [crates/uv-platform-tags/src/tags.rs:59-62](), [crates/uv-resolver/src/prioritized_distribution.rs:37-56]()

---

# Summary

This section documents the comprehensive handling of wheel distributions in `uv`:

- Wheel filenames are parsed precisely into components using `WheelFilename` in compliance with PEP 440 and PEP 427.
- Wheel tags encode Python implementation, ABI, and platform requirements, supported by rich data structures (`AbiTag`, `PlatformTag`, `Tags`).
- Metadata and variant information (`variant.json`) are extracted robustly from zip archives using `async_zip` and validated.
- Distributions are prioritized and filtered via tag compatibility checks to ensure optimal binary wheel selection.

---

# References

| Entity                          | File(s) / Lines                              |
|--------------------------------|---------------------------------------------|
| WheelFilename                  | crates/uv-distribution-filename/src/wheel.rs:36-160 |
| WheelTag                      | crates/uv-distribution-filename/src/wheel_tag.rs:19 |
| DistFilename                  | crates/uv-distribution-filename/src/lib.rs:40-74  |
| AbiTag                       | crates/uv-platform-tags/src/abi_tag.rs:109-133        |
| PlatformTag                  | crates/uv-platform-tags/src/platform_tag.rs:71-128   |
| Tags                        | crates/uv-platform-tags/src/tags.rs:113-187          |
| Arch                        | crates/uv-platform-tags/src/platform.rs:149-216       |
| VariantsJsonContent           | crates/uv-distribution-types/src/variants_json.rs:116-125 |
| PrioritizedDistInner           | crates/uv-resolver/src/prioritized_distribution.rs:37-56 |

Sources:  
[crates/uv-distribution-filename/src/wheel.rs](), [crates/uv-distribution-filename/src/wheel_tag.rs](), [crates/uv-distribution-filename/src/lib.rs](), [crates/uv-platform-tags/src/abi_tag.rs](), [crates/uv-platform-tags/src/platform_tag.rs](), [crates/uv-platform-tags/src/tags.rs](), [crates/uv-platform-tags/src/platform.rs](), [crates/uv-distribution-types/src/variants_json.rs](), [crates/uv-resolver/src/prioritized_distribution.rs]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-cache-info/Cargo.toml](crates/uv-cache-info/Cargo.toml)
- [crates/uv-cache-info/src/cache_info.rs](crates/uv-cache-info/src/cache_info.rs)
- [crates/uv-cache-info/src/git_info.rs](crates/uv-cache-info/src/git_info.rs)
- [crates/uv-cache-info/src/glob.rs](crates/uv-cache-info/src/glob.rs)
- [crates/uv-cache-info/src/lib.rs](crates/uv-cache-info/src/lib.rs)
- [crates/uv-cache-key/Cargo.toml](crates/uv-cache-key/Cargo.toml)
- [crates/uv-cache-key/src/cache_key.rs](crates/uv-cache-key/src/cache_key.rs)
- [crates/uv-cache-key/src/canonical_url.rs](crates/uv-cache-key/src/canonical_url.rs)
- [crates/uv-cache-key/src/digest.rs](crates/uv-cache-key/src/digest.rs)
- [crates/uv-cache-key/src/lib.rs](crates/uv-cache-key/src/lib.rs)
- [crates/uv-cache/Cargo.toml](crates/uv-cache/Cargo.toml)
- [crates/uv-cache/src/lib.rs](crates/uv-cache/src/lib.rs)
- [crates/uv-dirs/Cargo.toml](crates/uv-dirs/Cargo.toml)
- [crates/uv-dirs/src/lib.rs](crates/uv-dirs/src/lib.rs)
- [crates/uv-state/Cargo.toml](crates/uv-state/Cargo.toml)
- [crates/uv-state/src/lib.rs](crates/uv-state/src/lib.rs)
- [crates/uv-static/src/lib.rs](crates/uv-static/src/lib.rs)
- [crates/uv/tests/build/cache.rs](crates/uv/tests/build/cache.rs)
- [crates/uv/tests/build/cache_clean.rs](crates/uv/tests/build/cache_clean.rs)
- [crates/uv/tests/build/cache_prune.rs](crates/uv/tests/build/cache_prune.rs)
- [docs/concepts/cache.md](docs/concepts/cache.md)

</details>



## Purpose and Scope

The caching system provides a **global cache** for storing HTTP responses, package metadata, downloaded artifacts, and built wheels using **content-addressed storage**. All `uv` commands and operations share this cache, minimizing redundant network traffic and rebuild operations. The cache is persistent on disk, employing invalidation strategies based on HTTP cache headers (RFC 7234), file timestamps, and content hashes.

By default, the cache directory is located via `uv_dirs::user_cache_dir()` [crates/uv-dirs/src/lib.rs:43-47]():
- `$XDG_CACHE_HOME/uv` or `$HOME/.cache/uv` on macOS and Linux,
- `%LOCALAPPDATA%\uv\cache` on Windows.

Users can view or customize the cache location and behavior via CLI flags (e.g., `--cache-dir`) or environment variables (e.g., `UV_CACHE_DIR`) [crates/uv-cache/src/cli.rs](). The cache is manageable via the `uv cache` subcommands such as `clean`, `prune`, and `dir` [docs/concepts/cache.md:140-146]().

Sources:
- [crates/uv-cache/src/lib.rs:160-179]()
- [crates/uv-dirs/src/lib.rs:43-47]()
- [docs/concepts/cache.md:1-24]()

## Cache Architecture Overview

The `uv` global cache is organized as a root directory containing multiple **versioned buckets** for logically distinct cached data types with well-defined schemas. It employs shared and exclusive file locking via `LockedFile` to allow safe concurrent access and supports pluggable refresh (revalidation) policies.

### Key Components

- **Cache Root**: The base directory managed by `Cache` [crates/uv-cache/src/lib.rs:164-179](), configured per platform or user override.
- **Cache Buckets**: Subdirectories for different cache types, each versioned (e.g., `simple-v12` for PyPI simple API metadata, `archive-v0` for source archives).
- **Cache Shards**: Subdirectories managed by `CacheShard` [crates/uv-cache/src/lib.rs:113-144]() to shard cache entries for filesystem performance.
- **Cache Entries**: Files managed by `CacheEntry` [crates/uv-cache/src/lib.rs:51-105]() representing cached objects such as metadata JSON, archive files, or built wheels.
- **File Locks**: Exclusive locks via `LockedFile` on cache buckets, shards, or entries to prevent concurrent conflicting writes [crates/uv-cache/src/lib.rs:96-104]().
- **Removal & Accounting**: Logic implemented in `Remover` [crates/uv-cache/src/removal.rs]() and `RemovalAccounting` [crates/uv-cache/src/removal.rs]() for removing unused or stale cache entries with accurate storage accounting.

### Diagram: Global Cache Architecture

```mermaid
graph TB
    subgraph "EntryPoints"
        RegistryClient["RegistryClient"]
        DistributionDatabase["DistributionDatabase"]
        SourceDistributionBuilder["SourceDistributionBuilder"]
    end
    
    subgraph "CacheManagement"
        CacheStruct["Cache"]
        CacheShard["CacheShard"]
        CacheEntry["CacheEntry"]
        LockedFile["LockedFile"]
        Remover["Remover"]
    end
    
    subgraph "CacheBuckets"
        SimpleApiCache["SimpleAPICache"]
        WheelCache["WheelCache"]
        BuiltWheels["BuiltWheels"]
        ArchiveCache["ArchiveCache"]
        EnvironmentCache["EnvironmentCache"]
    end
    
    subgraph "InvalidationLogic"
        CacheInfo["CacheInfo"]
        Refresh["Refresh"]
        Timestamp["Timestamp"]
    end
    
    RegistryClient --> CacheStruct
    DistributionDatabase --> CacheStruct
    SourceDistributionBuilder --> CacheStruct
    
    CacheStruct --> CacheShard
    CacheShard --> CacheEntry
    CacheEntry --> LockedFile
    CacheStruct --> Remover
    
    CacheStruct --> SimpleApiCache
    CacheStruct --> WheelCache
    CacheStruct --> BuiltWheels
    CacheStruct --> ArchiveCache
    CacheStruct --> EnvironmentCache
    CacheStruct --> Refresh
    CacheStruct --> CacheInfo
    CacheInfo --> Timestamp
```

Sources:
- [crates/uv-cache/src/lib.rs:33-144]()
- [crates/uv-cache/src/lib.rs:160-200]()

### Cache Management and Locking

The `Cache` struct encapsulates the cache root directory, refresh strategy (`Refresh`), lock state (`lock_file`), and cleanup accounting behavior (`removal_accounting`) [crates/uv-cache/src/lib.rs:164-179](). The cache maintenance commands acquire **exclusive locks** during cleaning or pruning to ensure safety.

- **Shared locks** are held while the cache is active to prevent concurrent cleaning.
- **Exclusive locks** are acquired during cache clearing or pruning via `LockedFile::acquire` [crates/uv-cache/src/lib.rs:96-104]().
- Specific shards or cache entries can be locked individually to guard concurrent updates [crates/uv-cache/src/lib.rs:96-104](), [crates/uv-cache/src/lib.rs:130-138]().

Sources:
- [crates/uv-cache/src/lib.rs:95-105]()
- [crates/uv-cache/src/lib.rs:129-139]()
- [crates/uv-cache/src/lib.rs:160-200]()

## Content-Addressed Storage and Deduplication

`uv` uses a content-addressed storage model for caching files and directories, keyed by content hashes or identifiers (such as `ArchiveId` [crates/uv-cache/src/lib.rs:24]() and `ArchiveFileId` [crates/uv-cache/src/lib.rs:24]()). This ensures identical contents are stored only once, enabling deduplication:

- Files and directories are hashed into unique IDs.
- These IDs form the names or paths of cache entries managed via `CacheEntry` [crates/uv-cache/src/lib.rs:51-105]().
- This model supports safe sharing of blobs across wheels and source distributions.

Sources:
- [crates/uv-cache/src/lib.rs:24-36]()
- [crates/uv-cache/src/lib.rs:51-105]()
- [docs/concepts/cache.md:5-23]()

## HTTP Caching and Registry Client

The registry client interfaces with PyPI or other package indexes, applying HTTP caching semantics per RFC 7234.

### Refresh Policies

The `Refresh` enum defines how cache revalidation occurs:

- `None`: Use cache without revalidation [crates/uv-cache/src/lib.rs:186]().
- `Always`: Always revalidate with the server.
- `IfExpired`: Revalidate if cached value is expired per HTTP headers.

These policies influence whether cached metadata, wheels, or other artifacts are reused or refreshed [crates/uv-cache/src/lib.rs:167-168]().

### Cache Directory Structure

The cache buckets follow strict versioning to allow schema evolution without conflict:

- Built wheels cache buckets.
- PyPI Simple API metadata cache buckets (`simple-v12`).
- Source distribution archive buckets (`archive-v0`).
- Persistent ephemeral virtual environment buckets (`environments-v2`) [crates/uv/tests/build/cache_prune.rs:195]().

These buckets live under the main cache directory, each shard and entry following naming conventions to ensure deterministic lookup.

Sources:
- [crates/uv-cache/src/lib.rs:33-36]()
- [docs/concepts/cache.md:10-22]()
- [crates/uv/tests/build/cache_prune.rs:195]()

## Cache Invalidation and Freshness

### CacheInfo and Cache Keys

`CacheInfo` tracks freshness metadata to determine cache validity for built distributions or downloaded source directories [crates/uv-cache-info/src/cache_info.rs:28-46]():

- File **timestamps** (`Timestamp` [crates/uv-cache-info/src/timestamp.rs](), e.g., `pyproject.toml`, `setup.py`, or `setup.cfg` modification times).
- Git **commit hashes** (`Commit` [crates/uv-cache-info/src/git_info.rs]()) and **tags** (`Tags` [crates/uv-cache-info/src/git_info.rs]()) to track repository state.
- Environment variables and directory timestamps (`DirectoryTimestamp`).

Linux systems use advanced `statx` syscalls via `uv-fs` to obtain precise creation times when available, improving cache key accuracy [crates/uv-fs/src/lib.rs]().

Sources:
- [crates/uv-cache-info/src/cache_info.rs:28-46]()
- [crates/uv-fs/src/lib.rs]()

### User-Defined Cache Keys

Users can extend or override the default cache keys in their projects by specifying `tool.uv.cache-keys` in `pyproject.toml`. Supported keys parsed by `CacheInfo` include:

- `file`: Track specific files or use glob patterns (processed via `cluster_globs` [crates/uv-cache-info/src/glob.rs]()).
- `dir`: Monitor directories' timestamps.
- `env`: Environment variables that trigger invalidation.
- `git`: Track commit hashes or tags.

This flexibility supports projects with dynamic metadata or configuration-driven builds [docs/concepts/cache.md:41-125]().

Sources:
- [docs/concepts/cache.md:41-125]()
- [crates/uv-cache-info/src/cache_info.rs:48-165]()

## Cache Maintenance and Storage Accounting

### Cache Clean and Prune Commands

- `uv cache clean` removes all or selected cache entries, optionally filtered by package name using `Remover` [crates/uv-cache/src/removal.rs:20]().
- `uv cache prune` removes stale or unused cache entries and ephemeral environments, cleaning orphaned data [crates/uv/tests/build/cache_prune.rs:15-199]().

On macOS, bulk metadata operations leverage specialized APIs to detect files with exactly one hardlink, optimizing cleanup [crates/uv-fs/src/lib.rs]().

Sources:
- [crates/uv-cache/src/removal.rs:20]()
- [crates/uv/tests/build/cache_prune.rs:15-199]()
- [crates/uv-fs/src/lib.rs]()

### Accounting Modes for Storage Reporting

`uv` distinguishes between two ways to measure disk space freed when removing cache files via `RemovalAccounting` [crates/uv-cache/src/removal.rs:21]():

| Accounting Mode | Description | Code Reference |
|-----------------|-------------|----------------|
| **Coarse (Logical)** | Uses file metadata size, may double-count shared hardlinked files (`RemovalAccounting::Coarse`) [crates/uv-cache/src/lib.rs:189](). | [crates/uv-cache/src/lib.rs:189]() |
| **Fine (Physical)** | Inspects filesystem allocation to measure actual physical storage reclaimed (accounting for hardlinks, clones) (`RemovalAccounting::Fine`) [crates/uv-cache/src/lib.rs:217](). | [crates/uv-cache/src/lib.rs:217]() |

The `Removal` and `RemovalAccounting` types manage this accounting, computing true physical space savings via filesystem utilities [crates/uv-cache/src/removal.rs]().

The `cache-physical-space` preview feature enables fine-grained physical space accounting for better user feedback during prune/clean [crates/uv/tests/build/cache_clean.rs:89-112]().

Sources:
- [crates/uv-cache/src/lib.rs:189-219]()
- [crates/uv-cache/src/removal.rs:20-24]()
- [crates/uv/tests/build/cache_clean.rs:89-112]()

## Implementation Details

### CacheEntry and CacheShard

- `CacheEntry` wraps a filesystem path to a specific cache file, providing helper methods for path resolution, locking (`CacheEntry::lock`), and directory location [crates/uv-cache/src/lib.rs:51-105]().
- `CacheShard` represents a cache subdirectory (a "shard") to group related cache entries for performance and concurrency control. Shards can be locked exclusively via `CacheShard::lock` for safe concurrent access [crates/uv-cache/src/lib.rs:113-144]().

Both types support exclusive lock acquisition with `LockedFile`, enabling safe concurrent access patterns while avoiding race conditions [crates/uv-cache/src/lib.rs:96-104](), [crates/uv-cache/src/lib.rs:130-138]().

Sources:
- [crates/uv-cache/src/lib.rs:51-105]()
- [crates/uv-cache/src/lib.rs:113-144]()

## Code Entity Mapping

To help navigate between natural language concepts and code entities, the following diagram maps main caching concepts to Rust structs and modules.

### Diagram: Code Entity Space Mapping for Cache Components

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CacheRoot["CacheRoot"]
        CacheBucket["CacheBucket"]
        FileLock["FileLock"]
        CacheEntryFile["CacheEntryFile"]
        CacheShardDir["CacheShardDir"]
        CacheRemoval["CacheRemoval"]
        StorageAccounting["StorageAccounting"]
    end

    subgraph "CodeEntitySpace"
        CacheStruct["Cache"]
        CacheShardStruct["CacheShard"]
        LockedFileStruct["LockedFile"]
        CacheEntryStruct["CacheEntry"]
        RemovalStruct["Removal"]
        RemovalAccountingEnum["RemovalAccounting"]
    end

    CacheRoot --- CacheStruct
    CacheBucket --- CacheShardStruct
    FileLock --- LockedFileStruct
    CacheEntryFile --- CacheEntryStruct
    CacheShardDir --- CacheShardStruct
    CacheRemoval --- RemovalStruct
    StorageAccounting --- RemovalAccountingEnum
```

Sources:
- [crates/uv-cache/src/lib.rs:51-179]()
- [crates/uv-cache/src/removal.rs:20-24]()

---

# Page: Installation System

# Installation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-distribution-types/src/cached.rs](crates/uv-distribution-types/src/cached.rs)
- [crates/uv-distribution-types/src/id.rs](crates/uv-distribution-types/src/id.rs)
- [crates/uv-distribution-types/src/requested.rs](crates/uv-distribution-types/src/requested.rs)
- [crates/uv-distribution/src/index/built_wheel_index.rs](crates/uv-distribution/src/index/built_wheel_index.rs)
- [crates/uv-distribution/src/index/cached_wheel.rs](crates/uv-distribution/src/index/cached_wheel.rs)
- [crates/uv-distribution/src/index/registry_wheel_index.rs](crates/uv-distribution/src/index/registry_wheel_index.rs)
- [crates/uv-installer/src/plan.rs](crates/uv-installer/src/plan.rs)
- [crates/uv-installer/src/site_packages.rs](crates/uv-installer/src/site_packages.rs)

</details>



The Installation System in `uv` manages the end-to-end package installation pipeline following dependency resolution. Its role is to synchronize the target Python environment's `site-packages` directory with the resolved dependency graph, handling package planning, preparation, installation, and validation.

Sources: [crates/uv-installer/src/site_packages.rs:37-49](), [crates/uv-distribution-types/src/cached.rs:13-21]()

---

## Overview

The core installation process executes as a pipeline consisting of planning, preparation, installation, and validation phases:

1. **Planning**: The `Planner` (`[crates/uv-installer/src/plan.rs:1-49]()`) examines the target environment's installed packages (`SitePackages`), resolved packages, and cached wheel indexes to determine required actions.
2. **Preparation**: Required distributions are fetched, downloaded, or built into wheels (`CachedDist`, `[crates/uv-distribution-types/src/cached.rs:13-21]()`).
3. **Installation**: The installer unpacks wheels into site-packages, generates entry-point scripts and trampolines, updates `RECORD` files, compiles bytecode, and executes link modes.
4. **Validation**: The system verifies requirement satisfaction and checks for conflicts.

### Core Installation Flow Architecture

```mermaid
graph TD
    Resolution["Resolution"]
    SitePackages["uv_installer::site_packages::SitePackages"]
    RegistryWheelIndex["uv_distribution::RegistryWheelIndex"]
    BuiltWheelIndex["uv_distribution::BuiltWheelIndex"]
    Planner["uv_installer::plan::Planner"]
    Plan["Plan"]
    CachedDist["uv_distribution_types::CachedDist"]
    Installer["Installer"]
    TargetEnv["PythonEnvironment"]

    Resolution --> Planner
    SitePackages --> Planner
    RegistryWheelIndex --> Planner
    BuiltWheelIndex --> Planner
    Planner --> Plan
    Plan --> CachedDist
    CachedDist --> Installer
    Installer --> TargetEnv
```

Sources: [crates/uv-installer/src/site_packages.rs:37-49](), [crates/uv-distribution/src/index/registry_wheel_index.rs:78-88](), [crates/uv-distribution/src/index/built_wheel_index.rs:23-32](), [crates/uv-distribution-types/src/cached.rs:13-21]()

---

## 5.1. Installation Planning and Site Packages

The `Planner` (`[crates/uv-installer/src/plan.rs:1-49]()`) determines what actions are required to achieve the target state from resolved dependencies:

- It introspects installed packages via `SitePackages`, which scans `site-packages` directories and indexes distributions by name and URL (`[crates/uv-installer/src/site_packages.rs:37-156]()`).
- It consults `RegistryWheelIndex` (`[crates/uv-distribution/src/index/registry_wheel_index.rs:78-88]`) and `BuiltWheelIndex` (`[crates/uv-distribution/src/index/built_wheel_index.rs:23-32]`) to reuse cached builds.

For details, see [Installation Planning and Site Packages](#5.1).

### Mapping: Planning Components to Code Space

```mermaid
graph TD
    SitePackagesStruct["uv_installer::site_packages::SitePackages"]
    PlannerStruct["uv_installer::plan::Planner"]
    RegistryWheelIndexStruct["uv_distribution::RegistryWheelIndex"]
    BuiltWheelIndexStruct["uv_distribution::BuiltWheelIndex"]
    PlanStruct["uv_installer::plan::Plan"]

    SitePackagesStruct --> PlannerStruct
    RegistryWheelIndexStruct --> PlannerStruct
    BuiltWheelIndexStruct --> PlannerStruct
    PlannerStruct --> PlanStruct
```

Sources: [crates/uv-installer/src/site_packages.rs:37-156](), [crates/uv-distribution/src/index/registry_wheel_index.rs:78-88](), [crates/uv-distribution/src/index/built_wheel_index.rs:23-32](), [crates/uv-installer/src/plan.rs:1-49]()

---

## 5.2. Wheel Installation and Linking

Once the planning and preparation phases locate or build suitable wheel distributions (represented as `CachedWheel` objects, `[crates/uv-distribution/src/index/cached_wheel.rs:36-50]()`), the installer deploys them into the environment:

- **Wheel extraction**: Unpacking archives into site-packages.
- **Script generation**: Creating command-line entry points and trampoline loaders.
- **RECORD updates**: Tracking installed files for uninstallation and verification.
- **Bytecode compilation**: Compiling `.py` files to `.pyc`.
- **Link modes**: Utilizing reflink, hardlink, symlink, or copy operations.

For implementation details, see [Wheel Installation and Linking](#5.2).

Sources: [crates/uv-distribution/src/index/cached_wheel.rs:36-50]()

---

## Integrity and Security

The installation system enforces environment correctness and package integrity through several safeguards:

- **Hash Validation**: Verifies downloaded and cached distributions against hash strategies (`[crates/uv-installer/src/plan.rs:1-49]()`).
- **Platform Compatibility**: Validates interpreter tags, Python version, and ABI requirements (`[crates/uv-installer/src/plan.rs:1-49]()`).
- **Cache Freshness**: Uses cache pointers and metadata validation to check local paths and distributions (`[crates/uv-distribution/src/index/cached_wheel.rs:75-131]()`).

Sources: [crates/uv-installer/src/plan.rs:1-49](), [crates/uv-distribution/src/index/cached_wheel.rs:75-131]()

---

# Summary

The installation system links dependency resolution outputs to actual environment states through planning (`Planner`), preparation, installation, and verification.

For comprehensive details, navigate to the child pages:
- [Installation Planning and Site Packages](#5.1)
- [Wheel Installation and Linking](#5.2)

---

# Page: Installation Planning and Site Packages

# Installation Planning and Site Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-distribution-types/src/cached.rs](crates/uv-distribution-types/src/cached.rs)
- [crates/uv-distribution-types/src/id.rs](crates/uv-distribution-types/src/id.rs)
- [crates/uv-distribution-types/src/installed.rs](crates/uv-distribution-types/src/installed.rs)
- [crates/uv-distribution-types/src/requested.rs](crates/uv-distribution-types/src/requested.rs)
- [crates/uv-distribution-types/src/specified_requirement.rs](crates/uv-distribution-types/src/specified_requirement.rs)
- [crates/uv-distribution/src/index/built_wheel_index.rs](crates/uv-distribution/src/index/built_wheel_index.rs)
- [crates/uv-distribution/src/index/cached_wheel.rs](crates/uv-distribution/src/index/cached_wheel.rs)
- [crates/uv-distribution/src/index/registry_wheel_index.rs](crates/uv-distribution/src/index/registry_wheel_index.rs)
- [crates/uv-installer/src/plan.rs](crates/uv-installer/src/plan.rs)
- [crates/uv-installer/src/satisfies.rs](crates/uv-installer/src/satisfies.rs)
- [crates/uv-installer/src/site_packages.rs](crates/uv-installer/src/site_packages.rs)
- [crates/uv-pypi-types/Cargo.toml](crates/uv-pypi-types/Cargo.toml)
- [crates/uv-pypi-types/src/conflicts.rs](crates/uv-pypi-types/src/conflicts.rs)
- [crates/uv-pypi-types/src/direct_url.rs](crates/uv-pypi-types/src/direct_url.rs)
- [crates/uv-pypi-types/src/parsed_url.rs](crates/uv-pypi-types/src/parsed_url.rs)
- [crates/uv-resolver/src/resolver/environment.rs](crates/uv-resolver/src/resolver/environment.rs)
- [crates/uv-types/src/hash.rs](crates/uv-types/src/hash.rs)
- [crates/uv-workspace/Cargo.toml](crates/uv-workspace/Cargo.toml)
- [crates/uv/tests/pip/pip_list.rs](crates/uv/tests/pip/pip_list.rs)
- [crates/uv/tests/pip/pip_tree.rs](crates/uv/tests/pip/pip_tree.rs)

</details>



The Installation Planning phase acts as the critical bridge between dependency resolution and the physical manipulation of the Python environment. It compares the desired package state, encapsulated as a `Resolution`, against the current state of installed packages indexed by `SitePackages` [crates/uv-installer/src/site_packages.rs:37-49](), to generate a precise, optimized installation `Plan`.

This page explains the core concepts, architecture, and implementations associated with the installation planner in `uv`, focusing on how resolved packages are checked against the installed environment, satisfaction conditions, cached wheel indexes, and how the final plan is composed.

Sources: [crates/uv-installer/src/plan.rs:1-64](), [crates/uv-installer/src/site_packages.rs:37-49]()

---

## The Planner Component

The `Planner` is the primary entity in the installer subsystem (`uv-installer`) that takes:
- A resolved set of package distributions (`Resolution`),
- The index of currently installed packages in the active Python environment (`SitePackages`) [crates/uv-installer/src/site_packages.rs:37-49](),
- The global cache of wheels and source distributions,

and produces an installation `Plan` which specifies packages to install, reuse, or uninstall.

### Core Implementation and Data Flow

At a high level, the planner works as follows:
1. **Inputs**: `Resolution` and `SitePackages` [crates/uv-installer/src/site_packages.rs:37-49]().
2. **Wheel Indexing**: Initializes `RegistryWheelIndex` [crates/uv-distribution/src/index/registry_wheel_index.rs:77-88]() and `BuiltWheelIndex` [crates/uv-distribution/src/index/built_wheel_index.rs:23-32]().
3. **Satisfaction Checks**: Consults `SitePackages` via `RequirementSatisfaction::check()` [crates/uv-installer/src/satisfies.rs:44-52]() to decide if installed packages are usable, out-of-date, or mismatched.
4. **Wheel Cache Lookup**: Queries wheel indexes for reusable cached wheels (`CachedWheel`) [crates/uv-distribution/src/index/cached_wheel.rs:36-50]().
5. **Partitioning & Uninstalls**: Categorizes packages and marks obsolete distributions for uninstallation.

Diagram bridging Natural Language Space to Code Entity Space:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DesiredState["DesiredState"]
        CurrentEnv["CurrentEnvironment"]
        CheckLogic["SatisfactionChecks"]
        CacheLookup["CachedWheelsLookup"]
        ExecutionPlan["InstallationPlan"]
    end

    subgraph "CodeEntitySpace"
        Resolution["uv_distribution_types::Resolution"]
        SitePackages["uv_installer::SitePackages"]
        Planner["uv_installer::plan::Planner"]
        Plan["uv_installer::plan::Plan"]
        RegistryWheelIndex["uv_distribution::RegistryWheelIndex"]
        BuiltWheelIndex["uv_distribution::BuiltWheelIndex"]
        ReqSatisfaction["uv_installer::satisfies::RequirementSatisfaction::check"]
    end

    DesiredState --- Resolution
    CurrentEnv --- SitePackages
    CheckLogic --- ReqSatisfaction
    CacheLookup --- RegistryWheelIndex
    CacheLookup --- BuiltWheelIndex
    ExecutionPlan --- Plan
    
    Resolution --> Planner
    SitePackages --> Planner
    RegistryWheelIndex --> Planner
    BuiltWheelIndex --> Planner
    ReqSatisfaction --> Planner
    Planner --> Plan
```
Sources: [crates/uv-installer/src/plan.rs:1-64](), [crates/uv-installer/src/satisfies.rs:44-52](), [crates/uv-installer/src/site_packages.rs:37-49]()

---

## Site Packages Indexing

The `SitePackages` struct [crates/uv-installer/src/site_packages.rs:37-49]() represents an index of all packages currently installed in a target Python environment. It is constructed by scanning `site-packages` directories exposed by a Python interpreter (`PythonEnvironment` [crates/uv-installer/src/site_packages.rs:53-55]() or `Interpreter` [crates/uv-installer/src/site_packages.rs:67-69]()).

### Metadata Discovery and Indexing

- **Directory Traversal**: Iterating over `interpreter.site_packages()` [crates/uv-installer/src/site_packages.rs:80]().
- **Distribution Identification**: Detecting installed packages via `InstalledDist::try_from_path(&path)` [crates/uv-installer/src/site_packages.rs:104]().
- **Indexing Structure**:
  - `distributions`: `Vec<Option<InstalledDist>>` [crates/uv-installer/src/site_packages.rs:42]()
  - `by_name`: `FxHashMap<PackageName, Vec<usize>>` [crates/uv-installer/src/site_packages.rs:46]()
  - `by_url`: `FxHashMap<SafeUrl, Vec<usize>>` [crates/uv-installer/src/site_packages.rs:48]()

Diagram bridging Site Packages data flow to code entities:

```mermaid
graph LR
    subgraph "FilesystemSpace"
        SitePkgsDir["interpreter.site_packages"]
        DistInfoDirs["dist-info/egg-info paths"]
    end

    subgraph "CodeEntitySpace"
        TryFromPath["InstalledDist::try_from_path"]
        DistributionsVec["SitePackages.distributions"]
        NameIndex["SitePackages.by_name"]
        UrlIndex["SitePackages.by_url"]
    end

    SitePkgsDir --> DistInfoDirs
    DistInfoDirs --> TryFromPath
    TryFromPath --> DistributionsVec
    DistributionsVec --> NameIndex
    DistributionsVec --> UrlIndex
```
Sources: [crates/uv-installer/src/site_packages.rs:37-156]()

---

## Requirement Satisfaction Logic

`RequirementSatisfaction` [crates/uv-installer/src/satisfies.rs:32-38]() is an internal enum used by the planner to determine if an installed package satisfies a resolved requirement.

### Satisfaction States
- `Satisfied`: Installed package fully matches.
- `Mismatch`: Does not satisfy requirement or type mismatch under strict strategy.
- `OutOfDate`: Matches version but build settings or local source files changed.
- `CacheInvalid`: Cache is invalid.

### `RequirementSatisfaction::check` Function

`RequirementSatisfaction::check` [crates/uv-installer/src/satisfies.rs:44-52]() compares an installed distribution against the expected source, version specifiers, and build settings (`BuildSettings` [crates/uv-installer/src/satisfies.rs:24-30]()). If build info differs [crates/uv-installer/src/satisfies.rs:59-80](), it returns `RequirementSatisfaction::OutOfDate`. Under `InstallationStrategy::Strict`, non-registry distributions for registry requirements trigger a `Mismatch` [crates/uv-installer/src/satisfies.rs:99-105]().

Sources: [crates/uv-installer/src/satisfies.rs:24-161]()

---

## Cached Wheel Indexes

To avoid redundant downloads and builds, the planner queries cached wheel indexes.

### RegistryWheelIndex and BuiltWheelIndex

- `RegistryWheelIndex` [crates/uv-distribution/src/index/registry_wheel_index.rs:77-88]() maintains cached wheels for registry distributions (`RegistryBuiltDist` [crates/uv-distribution/src/index/registry_wheel_index.rs:116-121](), `RegistrySourceDist` [crates/uv-distribution/src/index/registry_wheel_index.rs:145-149]()).
- `BuiltWheelIndex` [crates/uv-distribution/src/index/built_wheel_index.rs:23-32]() manages cached wheels built from source distributions (`DirectUrlSourceDist` [crates/uv-distribution/src/index/built_wheel_index.rs:60](), `PathSourceDist` [crates/uv-distribution/src/index/built_wheel_index.rs:110](), `DirectorySourceDist` [crates/uv-distribution/src/index/built_wheel_index.rs:158]()) using cache shards and revision pointers (`HttpRevisionPointer`, `LocalRevisionPointer`).
- `CachedWheel` [crates/uv-distribution/src/index/cached_wheel.rs:36-50]() encapsulates filename, cache entry, hashes, cache info, and build info.

Sources: [crates/uv-distribution/src/index/registry_wheel_index.rs:77-184](), [crates/uv-distribution/src/index/built_wheel_index.rs:23-178]()

---

## Uninstallation Planning

The planner identifies installed distributions present in `SitePackages` [crates/uv-installer/src/site_packages.rs:37-49]() that are absent from the resolved `Resolution`, marking them as uninstallation candidates. These are collected into the plan's uninstalls list to be executed by the installer subsystem.

Sources: [crates/uv-installer/src/plan.rs:1-50]()

---

# References

- `Planner` and plan errors: [crates/uv-installer/src/plan.rs:1-64]()
- `SitePackages` environment indexing: [crates/uv-installer/src/site_packages.rs:37-156]()
- `RequirementSatisfaction` checks: [crates/uv-installer/src/satisfies.rs:24-161]()
- `RegistryWheelIndex`: [crates/uv-distribution/src/index/registry_wheel_index.rs:77-184]()
- `BuiltWheelIndex`: [crates/uv-distribution/src/index/built_wheel_index.rs:23-178]()
- `CachedWheel`: [crates/uv-distribution/src/index/cached_wheel.rs:36-155]()

---

# Page: Wheel Installation and Linking

# Wheel Installation and Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clippy.toml](clippy.toml)
- [crates/uv-bin-install/Cargo.toml](crates/uv-bin-install/Cargo.toml)
- [crates/uv-bin-install/src/lib.rs](crates/uv-bin-install/src/lib.rs)
- [crates/uv-cli/src/settings.rs](crates/uv-cli/src/settings.rs)
- [crates/uv-dev/src/validate_zip.rs](crates/uv-dev/src/validate_zip.rs)
- [crates/uv-fs/Cargo.toml](crates/uv-fs/Cargo.toml)
- [crates/uv-fs/src/lib.rs](crates/uv-fs/src/lib.rs)
- [crates/uv-fs/src/link.rs](crates/uv-fs/src/link.rs)
- [crates/uv-fs/src/named_temp_file.rs](crates/uv-fs/src/named_temp_file.rs)
- [crates/uv-fs/src/path.rs](crates/uv-fs/src/path.rs)
- [crates/uv-fs/src/space.rs](crates/uv-fs/src/space.rs)
- [crates/uv-fs/src/which.rs](crates/uv-fs/src/which.rs)
- [crates/uv-install-wheel/Cargo.toml](crates/uv-install-wheel/Cargo.toml)
- [crates/uv-install-wheel/src/install.rs](crates/uv-install-wheel/src/install.rs)
- [crates/uv-install-wheel/src/lib.rs](crates/uv-install-wheel/src/lib.rs)
- [crates/uv-install-wheel/src/linker.rs](crates/uv-install-wheel/src/linker.rs)
- [crates/uv-install-wheel/src/script.rs](crates/uv-install-wheel/src/script.rs)
- [crates/uv-install-wheel/src/uninstall.rs](crates/uv-install-wheel/src/uninstall.rs)
- [crates/uv-install-wheel/src/wheel.rs](crates/uv-install-wheel/src/wheel.rs)
- [crates/uv-installer/src/compile.rs](crates/uv-installer/src/compile.rs)
- [crates/uv-installer/src/installer.rs](crates/uv-installer/src/installer.rs)
- [crates/uv-installer/src/uninstall.rs](crates/uv-installer/src/uninstall.rs)
- [crates/uv-python-interpreter/Cargo.toml](crates/uv-python-interpreter/Cargo.toml)
- [crates/uv-test/src/vendor.rs](crates/uv-test/src/vendor.rs)
- [crates/uv-trampoline-builder/trampolines/uv-trampoline-aarch64-console.exe](crates/uv-trampoline-builder/trampolines/uv-trampoline-aarch64-console.exe)
- [crates/uv-trampoline-builder/trampolines/uv-trampoline-aarch64-gui.exe](crates/uv-trampoline-builder/trampolines/uv-trampoline-aarch64-gui.exe)
- [crates/uv-trampoline-builder/trampolines/uv-trampoline-i686-console.exe](crates/uv-trampoline-builder/trampolines/uv-trampoline-i686-console.exe)
- [crates/uv-trampoline-builder/trampolines/uv-trampoline-i686-gui.exe](crates/uv-trampoline-builder/trampolines/uv-trampoline-i686-gui.exe)
- [crates/uv-trampoline-builder/trampolines/uv-trampoline-x86_64-console.exe](crates/uv-trampoline-builder/trampolines/uv-trampoline-x86_64-console.exe)
- [crates/uv-trampoline-builder/trampolines/uv-trampoline-x86_64-gui.exe](crates/uv-trampoline-builder/trampolines/uv-trampoline-x86_64-gui.exe)
- [scripts/build-trampolines-in-docker.sh](scripts/build-trampolines-in-docker.sh)
- [scripts/build-trampolines.sh](scripts/build-trampolines.sh)

</details>



The purpose and scope of this page is to document the wheel installation and linking pipeline in `uv`. This includes wheel unpacking and layout handling, file linking modes, script and Windows trampoline generation, RECORD file maintenance, bytecode compilation, and uninstallation.

---

## Overview of the Installation Flow

Installation is orchestrated by the `Installer` struct defined in `crates/uv-installer/src/installer.rs:31-42`, which manages parallel installation of multiple wheels using `rayon`. The core installation logic for a single wheel is implemented by `install_wheel` in `crates/uv-install-wheel/src/install.rs:53-167`.

### High-Level Installation Steps

1. **Metadata Validation**  
   The wheel's internal distribution metadata (`METADATA` and `WHEEL` files) are parsed and validated against the filename and target environment, ensuring correct package name and version matching (with optional overrides via environment flags) [crates/uv-install-wheel/src/install.rs:68-83]().

2. **File Linking**  
   Wheel files are linked or copied from the unpacked wheel directory to the environment’s `site-packages`, respecting the wheel's `lib_kind` (`Pure` or `Plat`) [crates/uv-install-wheel/src/install.rs:38-42](). Different linking modes (hardlink, reflink/clone, symlink, copy) are supported via `link_wheel_files` and tracked via `InstallState` [crates/uv-install-wheel/src/install.rs:93](), [crates/uv-install-wheel/src/linker.rs:23-33]().

3. **Entrypoint Script and Trampoline Generation**  
   When wheels provide `console_scripts` or `gui_scripts` entry points, `uv` generates executable wrappers or platform-specific Windows trampoline binaries [crates/uv-install-wheel/src/install.rs:100-125]().

4. **Data Directory Handling**  
   If a `.data` directory exists, its subtrees (`purelib`, `platlib`, `headers`, `scripts`, `data`) are moved to their target directories [crates/uv-install-wheel/src/install.rs:129-147]().

5. **Installer Metadata & RECORD Update**  
   Optional installer metadata (`INSTALLER`, `direct_url.json`) is written into `.dist-info`, and the `RECORD` CSV file is updated with all installed file paths, sizes, and SHA-256 hashes [crates/uv-install-wheel/src/install.rs:149-165]().

### Diagram: Installation Pipeline Architecture
```mermaid
graph TD
    subgraph "uv-installer"
        Installer["Installer::install()"]
        InternalInstall["install()"]
    end

    subgraph "uv-install-wheel"
        InstallWheel["install_wheel()"]
        LinkWheelFiles["link_wheel_files()"]
        WriteScripts["write_script_entrypoints()"]
        InstallData["install_data()"]
        RecordWriter["write_record()"]
        InstallState["InstallState"]
    end

    Installer -->|"rayon::spawn"| InternalInstall
    InternalInstall -->|"par_iter().try_for_each"| InstallWheel
    InstallWheel --> LinkWheelFiles
    InstallWheel --> WriteScripts
    InstallWheel --> InstallData
    InstallWheel --> RecordWriter
    InternalInstall -.->|"tracks conflicts"| InstallState
```
Sources:  
[crates/uv-installer/src/installer.rs:102-142](), [crates/uv-installer/src/installer.rs:171-216](), [crates/uv-install-wheel/src/install.rs:53-167](), [crates/uv-install-wheel/src/linker.rs:23-33]()

---

## File Linking and Link Modes

`uv` supports multiple modes for linking installed files via `LinkMode` exported in `crates/uv-install-wheel/src/linker.rs:21`:

| Mode              | Description                                                                                                         |
|-------------------|---------------------------------------------------------------------------------------------------------------------|
| **Clone (Reflink)**| Uses copy-on-write file system cloning (e.g., `FICLONE` on Linux, APFS/Btrfs). Most efficient and safe.            |
| **Hardlink**       | Creates hardlinks to files, saving space at the cost of inode coupling.                                            |
| **Symlink**        | Creates symbolic links. Disallowed with `--no-cache` to prevent broken environments upon cache eviction [crates/uv-installer/src/installer.rs:113-117](). |
| **Copy**           | Plain file copy fallback if reflinking/hardlinking is unsupported.                                                  |

Concurrency is controlled via `CopyLocks` within `InstallState` (`crates/uv-install-wheel/src/linker.rs:23-33`), which prevents concurrent write corruption during parallel wheel installations.

### InstallState and Conflict Detection

`InstallState` maintains a map of installed top-level paths in `site-packages`. The `warn_package_conflicts` method (`crates/uv-install-wheel/src/linker.rs:106-147`) checks for conflicting module files across multiple packages, gated behind the `DetectModuleConflicts` preview feature flag.

### Diagram: InstallState and Conflict Tracking
```mermaid
graph TD
    InstallState["InstallState"]
    CopyLocks["CopyLocks"]
    SitePackagesPaths["site_packages_paths: Mutex<FxHashMap<PathBuf, BTreeSet<(WheelFilename, PathBuf)>>>"]
    ConflictDetect["warn_package_conflicts()"]

    InstallState --> CopyLocks
    InstallState --> SitePackagesPaths
    InstallState --> ConflictDetect
```
Sources:  
[crates/uv-install-wheel/src/linker.rs:23-147](), [crates/uv-installer/src/installer.rs:113-117]()

---

## Script Generation and Windows Trampolines

Wheels defining console or GUI entry points receive generated launchers:

- **POSIX Scripts:** Python wrapper scripts with shebangs formatted by `format_shebang` (`crates/uv-install-wheel/src/wheel.rs:128-148`). If shebangs are too long (>127 chars), contain spaces, or are relocatable, `uv` wraps them using `/bin/sh` with `dirname`/`realpath` [crates/uv-install-wheel/src/wheel.rs:141-144]().
- **Windows Trampolines:** Prebuilt native launcher binaries from `uv-trampoline-builder` are embedded with metadata resources specifying target execution behavior.

### Diagram: Script and Trampoline Generation Pipeline
```mermaid
graph TD
    subgraph "uv-install-wheel"
        EntryPoint["Script"]
        GetLauncher["get_script_launcher()"]
        FormatShebang["format_shebang()"]
        ReadRecord["read_record()"]
    end

    subgraph "uv-trampoline-builder"
        WindowsExe["Windows Trampoline Executable"]
    end

    ReadRecord --> EntryPoint
    EntryPoint --> GetLauncher
    GetLauncher --> FormatShebang
    EntryPoint -->|"embeds resources"| WindowsExe
```
Sources:  
[crates/uv-install-wheel/src/wheel.rs:72-92](), [crates/uv-install-wheel/src/wheel.rs:128-158]()

---

## Bytecode Compilation

Bytecode compilation of installed `.py` files into `.pyc` files is handled by `compile_tree` (`crates/uv-installer/src/compile.rs:173-178`):
- Spawns concurrent worker threads executing Python subprocesses running `pip_compileall.py`.
- Enforces a configurable timeout via `UV_COMPILE_BYTECODE_TIMEOUT` (default 60 seconds) managed by `compile_timeout` [crates/uv-installer/src/compile.rs:68-93]().

### Diagram: Bytecode Compilation Architecture
```mermaid
graph TD
    Env["Environment: site-packages directory"]
    Compiler["compile_tree()"]
    Workers["Worker threads (Python subprocesses)"]
    CompileAll["pip_compileall.py script"]

    Env --> Compiler
    Compiler -->|Spawns| Workers
    Workers --> CompileAll
    CompileAll --> Env
```
Sources:  
[crates/uv-installer/src/compile.rs:68-93](), [crates/uv-installer/src/compile.rs:173-178]()

---

## Uninstallation

Uninstallation is performed by `uninstall_wheel` (`crates/uv-install-wheel/src/uninstall.rs`):
- Reads the distribution's `RECORD` file.
- Removes listed files, recursively cleaning up empty parent directories (including `__pycache__`).
- Validates paths using scheme checks to prevent traversal attacks outside target directories.

Sources:  
[crates/uv-install-wheel/src/uninstall.rs:1-185]()

---

## The RECORD File

The `RECORD` file is a PEP 376 CSV manifest listing all installed files with SHA-256 base64url-nopad hashes and sizes. The `copy_and_hash` function (`crates/uv-install-wheel/src/wheel.rs:98-120`) computes these hashes efficiently during file writing.

Sources:  
[crates/uv-install-wheel/src/wheel.rs:98-120](), [crates/uv-install-wheel/src/install.rs:96-98,164]()

---

# Page: Python Environment Management

# Python Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-dispatch/Cargo.toml](crates/uv-dispatch/Cargo.toml)
- [crates/uv-environment-operations/src/environment.rs](crates/uv-environment-operations/src/environment.rs)
- [crates/uv-project-commands/src/check.rs](crates/uv-project-commands/src/check.rs)
- [crates/uv-python-commands/src/find.rs](crates/uv-python-commands/src/find.rs)
- [crates/uv-python-discovery/src/project.rs](crates/uv-python-discovery/src/project.rs)
- [crates/uv-python-discovery/src/script.rs](crates/uv-python-discovery/src/script.rs)
- [crates/uv-python-interpreter/src/lib.rs](crates/uv-python-interpreter/src/lib.rs)
- [crates/uv-python-interpreter/src/requested.rs](crates/uv-python-interpreter/src/requested.rs)
- [crates/uv-python-managed/src/lib.rs](crates/uv-python-managed/src/lib.rs)
- [crates/uv-test/src/path.rs](crates/uv-test/src/path.rs)
- [crates/uv-tool/Cargo.toml](crates/uv-tool/Cargo.toml)
- [crates/uv-tool/src/lib.rs](crates/uv-tool/src/lib.rs)
- [crates/uv-tool/src/tool.rs](crates/uv-tool/src/tool.rs)
- [crates/uv-virtualenv/Cargo.toml](crates/uv-virtualenv/Cargo.toml)
- [crates/uv-virtualenv/src/lib.rs](crates/uv-virtualenv/src/lib.rs)
- [crates/uv-virtualenv/src/virtualenv.rs](crates/uv-virtualenv/src/virtualenv.rs)
- [crates/uv/tests/python/python_find.rs](crates/uv/tests/python/python_find.rs)
- [crates/uv/tests/python/venv.rs](crates/uv/tests/python/venv.rs)
- [crates/uv/tests/sync/centralized_project_envs.rs](crates/uv/tests/sync/centralized_project_envs.rs)

</details>



This page provides a high-level overview of uv's system for managing Python interpreters and environments. It covers Python version discovery, automated download and management of managed Python versions, and virtual environment creation.

For information about project-specific workflows using Python environments, see [Project Management](#7). For details on the dependency resolution system, see [Dependency Resolution](#3).

## Overview

Python environment management in uv consists of three core subsystems working together to provide a robust Python version and environment management solution:

1. **Python Discovery** ([Python Discovery](#6.1)) – Locates and selects Python interpreters from active virtual environments, system paths, registries, and managed download directories [crates/uv-python-discovery/src/installation.rs:28-33]().
2. **Managed Python Installations** ([Managed Python Installations](#6.2)) – Automatically or manually fetches Python distributions from sources like `python-build-standalone`, handling archive extraction, `sysconfig` patching, and Windows registry integration.
3. **Virtual Environment Management** ([Virtual Environment Management](#6.3)) – Manages virtual environment creation, shell activation scripts, and environment variants (project, tool, and ephemeral script environments) [crates/uv-virtualenv/src/lib.rs:81-106]().

Sources: [crates/uv-python-discovery/src/installation.rs:28-33](), [crates/uv-virtualenv/src/lib.rs:81-106]()

---

## Python Environment Management Architecture

This diagram bridges natural language requests for Python interpreters down through the layered code entities responsible for discovery, managed installation, and runtime representation.

```mermaid
graph TB
    subgraph "Discovery_Layer"
        PythonRequest["PythonRequest<br/>crates/uv-python-types/src/request.rs:20-44"]
        PythonInstallation["PythonInstallation<br/>crates/uv-python-discovery/src/installation.rs:28-33"]
    end

    subgraph "Managed_Python"
        ManagedPythonInstallations["ManagedPythonInstallations<br/>crates/uv-python-managed/src/managed.rs:103-107"]
        PythonInstallationKey["PythonInstallationKey<br/>crates/uv-python-types/src/installation_key.rs:20-30"]
    end

    PythonRequest --> PythonInstallation
    PythonInstallation --> ManagedPythonInstallations
    ManagedPythonInstallations --> PythonInstallationKey
```

Sources: [crates/uv-python-types/src/request.rs:20-44](), [crates/uv-python-discovery/src/installation.rs:28-33](), [crates/uv-python-managed/src/managed.rs:103-107](), [crates/uv-python-types/src/installation_key.rs:20-30]()

---

## Core Data Structures

### PythonRequest

`PythonRequest` encapsulates the different ways users can request or identify Python versions for discovery or management. It covers version specifications, paths, and implementation variants [crates/uv-python-types/src/request.rs:20-44]().

| Variant | Description |
|---------|-------------|
| `Default` | The default Python installation (stable, avoids pre-releases). |
| `Any` | Any Python installation without restrictions. |
| `Version(VersionRequest)` | Python version or range, e.g., `3.10` or `>=3.12,<3.13`. |
| `Directory(PathBuf)` | A directory containing a Python installation (e.g., `.venv` folder). |
| `File(PathBuf)` | A direct path to a Python executable. |
| `ExecutableName(String)` | Executable name to search in `PATH`, e.g., `python3.9`. |
| `Implementation(ImplementationName)` | Python implementation without version, e.g., `pypy`. |
| `ImplementationVersion(ImplementationName, VersionRequest)` | Implementation with version, e.g., `pypy3.8`. |
| `Key(PythonDownloadRequest)` | Key referencing a specific managed Python download and installation. |

Sources: [crates/uv-python-types/src/request.rs:20-44]()

### PythonInstallationKey

To uniquely identify Python installations across platforms and variants, uv uses `PythonInstallationKey`, which encodes characteristics such as implementation name, Python version, platform, and variant [crates/uv-python-types/src/installation_key.rs:20-30]().

Sources: [crates/uv-python-types/src/installation_key.rs:20-30]()

---

## Python Discovery

For detailed technical information, see [Python Discovery](#6.1).

Uv employs a Python discovery algorithm designed to find Python interpreters from multiple sources, including active virtual environments (`VIRTUAL_ENV`), system `PATH` scans, platform registries, and managed download directories. It honors user-specified version requests and preference rules to select the optimal interpreter [crates/uv-python-commands/src/find.rs:27-128]().

Sources: [crates/uv-python-commands/src/find.rs:27-128]()

---

## Managed Python Installations

For detailed technical information, see [Managed Python Installations](#6.2).

When a required Python version is missing locally, uv can automatically download and install managed Python versions from `python-build-standalone` releases. This subsystem manages archive extraction, `sysconfig` patching (updating installation prefixes and build variables) [crates/uv-python-managed/src/sysconfig/mod.rs:43-49](), executable linking, and Windows registry integration (PEP 514) [crates/uv-python-managed/src/windows_registry.rs:35-51]().

Title: "Managed Python Operations Flow"
```mermaid
graph LR
    ManagedPythonInstallations["ManagedPythonInstallations<br/>crates/uv-python-managed/src/managed.rs:103-107"]
    update_sysconfig["update_sysconfig()<br/>crates/uv-python-managed/src/sysconfig/mod.rs:43-49"]
    create_registry_entry["create_registry_entry()<br/>crates/uv-python-managed/src/windows_registry.rs:35-51"]
    
    ManagedPythonInstallations --> update_sysconfig
    ManagedPythonInstallations --> create_registry_entry
```

Sources: [crates/uv-python-managed/src/managed.rs:103-107](), [crates/uv-python-managed/src/sysconfig/mod.rs:43-49](), [crates/uv-python-managed/src/windows_registry.rs:35-51]()

---

## Virtual Environment Management

For detailed technical information, see [Virtual Environment Management](#6.3).

Uv supports fast virtual environment creation and lifecycle management. It handles `pyvenv.cfg` generation, shell activation script population across multiple shells (bash, fish, nu, powershell, cmd), seed package installation, and specialized environment tiers including project environments (`.venv`), tool environments, and ephemeral script environments [crates/uv-virtualenv/src/virtualenv.rs:63-101](), [crates/uv-virtualenv/src/lib.rs:81-106]().

Sources: [crates/uv-virtualenv/src/virtualenv.rs:63-101](), [crates/uv-virtualenv/src/lib.rs:81-106]()

---

# Summary

Uv's Python Environment Management architecture ensures flexible, reliable handling of Python versions and environments by uniting discovery, automatic management of Python installations, and comprehensive virtual environment support.

For deep technical details, see the respective child pages:
- [Python Discovery](#6.1)
- [Managed Python Installations](#6.2)
- [Virtual Environment Management](#6.3)

Sources:  
- [crates/uv-python-discovery/src/installation.rs:28-33]()  
- [crates/uv-python-types/src/request.rs:20-44]()  
- [crates/uv-python-types/src/installation_key.rs:20-30]()  
- [crates/uv-python-managed/src/managed.rs:103-107]()  
- [crates/uv-python-managed/src/sysconfig/mod.rs:43-49]()  
- [crates/uv-python-managed/src/windows_registry.rs:35-51]()  
- [crates/uv-virtualenv/src/virtualenv.rs:63-101]()  
- [crates/uv-virtualenv/src/lib.rs:81-106]()

---

# Page: Python Discovery

# Python Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-build-commands/src/lib.rs](crates/uv-build-commands/src/lib.rs)
- [crates/uv-environment-operations/Cargo.toml](crates/uv-environment-operations/Cargo.toml)
- [crates/uv-environment-operations/src/environment.rs](crates/uv-environment-operations/src/environment.rs)
- [crates/uv-environment-operations/src/error.rs](crates/uv-environment-operations/src/error.rs)
- [crates/uv-environment-operations/src/lib.rs](crates/uv-environment-operations/src/lib.rs)
- [crates/uv-project-commands/src/check.rs](crates/uv-project-commands/src/check.rs)
- [crates/uv-python-commands/src/find.rs](crates/uv-python-commands/src/find.rs)
- [crates/uv-python-commands/src/list.rs](crates/uv-python-commands/src/list.rs)
- [crates/uv-python-discovery/Cargo.toml](crates/uv-python-discovery/Cargo.toml)
- [crates/uv-python-discovery/src/discovery.rs](crates/uv-python-discovery/src/discovery.rs)
- [crates/uv-python-discovery/src/project.rs](crates/uv-python-discovery/src/project.rs)
- [crates/uv-python-discovery/src/script.rs](crates/uv-python-discovery/src/script.rs)
- [crates/uv-python-interpreter/src/lib.rs](crates/uv-python-interpreter/src/lib.rs)
- [crates/uv-python-interpreter/src/requested.rs](crates/uv-python-interpreter/src/requested.rs)
- [crates/uv-python-managed/src/lib.rs](crates/uv-python-managed/src/lib.rs)
- [crates/uv-tool-commands/src/common.rs](crates/uv-tool-commands/src/common.rs)
- [crates/uv-tool-commands/src/run.rs](crates/uv-tool-commands/src/run.rs)
- [crates/uv/tests/python/python_find.rs](crates/uv/tests/python/python_find.rs)

</details>



This page explains `uv`'s Python interpreter discovery system (`uv-python-discovery`, `uv-python-interpreter`, and `uv-python-types`), detailing the algorithmic approach to locating suitable Python interpreters from multiple sources, factoring in user requests, project constraints, version pins, and preference policies.

Sources: [crates/uv-python-discovery/src/installation.rs:1-34](), [crates/uv-python-discovery/src/discovery.rs:1-50]()

---

## 1. Python Request Types

The core user input abstraction for discovery is the `PythonRequest` enum (`uv-python-types`), representing how a Python interpreter is specified or requested by a user or configuration file.

```mermaid
graph TD
    A["PythonRequest"] --> B["Default: Find default stable Python"]
    A --> C["Any: Any Python version including pre-releases"]
    A --> D["Version: VersionRequest e.g. '3.10', '>=3.12,<3.13'"]
    A --> E["Directory: Directory containing Python installation e.g. '.venv'"]
    A --> F["File: Specific Python executable path"]
    A --> G["ExecutableName: Search PATH for specific executable name"]
    A --> H["Implementation: ImplementationName e.g. 'cpython', 'pypy'"]
    A --> I["ImplementationVersion: Implementation + Version"]
    A --> J["Key: Exact PythonDownloadRequest key"]
    
    D --> K["Examples: '3.12', '3.12.5'"]
    H --> L["Examples: 'pypy', 'cpython'"]
    I --> M["Examples: 'pypy3.8', 'cpython@3.12'"]
    J --> N["Example: 'cpython-3.12.0-x86_64-linux-gnu'"]
```
*Figure 1: `PythonRequest` variants mapping user specifications to discovery logic.*

| Request Type | Description | Typical Use Case |
| --- | --- | --- |
| `Default` | Selects an appropriate default Python installation, skipping pre-releases | Implicit Python selection [crates/uv-python-commands/src/find.rs:87-90]() |
| `Any` | Allows any available Python installation, including pre-releases | Explicit `--python any` option [crates/uv-python-discovery/src/discovery.rs:18-21]() |
| `Version` | Matches Python version range or exact version | Version-constrained discovery [crates/uv/tests/python/python_find.rs:166-170]() |
| `Directory` | Specific directory containing Python | Project-local venvs [crates/uv-python-discovery/src/discovery.rs:154-162]() |
| `File` | Specific Python executable path | Custom Python executables [crates/uv-python-discovery/src/discovery.rs:154-162]() |
| `ExecutableName` | Finds python executable on `PATH` by name | User-supplied executable name [crates/uv-python-discovery/src/discovery.rs:24-25]() |
| `Implementation` | Matches Python implementation (CPython, PyPy) | Implementation preference [crates/uv/tests/python/python_find.rs:179-184]() |
| `ImplementationVersion` | Matches implementation with specific version | PyPy/CPython version selection [crates/uv/tests/python/python_find.rs:186-198]() |
| `Key` | Identifies a managed Python installation key | Managed download selection [crates/uv-python-discovery/src/discovery.rs:43-45]() |

Sources: [crates/uv-python-commands/src/find.rs:87-90](), [crates/uv-python-discovery/src/discovery.rs:18-45](), [crates/uv/tests/python/python_find.rs:166-198]()

---

## 2. Discovery Sources and Priority

`uv` categorizes discovered interpreters by their provenance using the `PythonSource` enum and searches them in strict priority order conditioned by user configuration and environment preferences.

```mermaid
graph TD
    S["PythonSource"] --> SP["ProvidedPath"]
    S --> AE["ActiveEnvironment (VIRTUAL_ENV)"]
    S --> CP["CondaPrefix (CONDA_PREFIX)"]
    S --> DE["DiscoveredEnvironment (.venv)"]
    S --> M["Managed (uv-managed installation)"]
    S --> SY["SearchPath (PATH executables)"]
    S --> R["Registry (Windows PEP 514)"]
```
*Figure 2: `PythonSource` variants representing interpreter origins.*

| Priority | Source | Description | Preference Note |
| --- | --- | --- | --- |
| 1 | Virtual Environments | Active envs (`VIRTUAL_ENV`, `CONDA_PREFIX`), local `.venv` folders | Searched unless `EnvironmentPreference::OnlySystem` is set [crates/uv-python-discovery/src/discovery.rs:146-183]() |
| 2 | Managed Python Installations | Python builds managed in uv's toolchain directory (`ManagedPythonInstallations`) | Preferred if `PythonPreference` favors Managed [crates/uv-python-discovery/src/discovery.rs:39-40]() |
| 3 | System Python Installations | Executables found on system `PATH` (`SearchPath`) | Preferred if `PythonPreference` favors System [crates/uv-python-discovery/src/discovery.rs:24-25]() |
| 4 | Windows Registry & Store | Registered system Pythons and Microsoft Store shims | Windows-specific fallback sources [crates/uv-python-discovery/src/discovery.rs:27-34]() |

Sources: [crates/uv-python-discovery/src/discovery.rs:24-40](), [crates/uv-python-discovery/src/discovery.rs:146-183]()

---

## 3. Discovery Process and Iterator Architecture

The discovery process uses parallelized lazy iterators to enumerate and query Python executables across system paths, managed directories, and virtual environments via `uv-python-discovery`.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL_Find["Find Best Python Installation"]
        NL_ListExecs["Enumerate Python Executables Across Sources"]
        NL_QueryInterpreter["Query Interpreter Metadata and Environment"]
    end
    subgraph Code_Entity_Space ["Code Entity Space"]
        CE_Find["PythonInstallation::find_existing()"]
        CE_Iter["python_interpreters()"]
        CE_ListExecs["python_executables_from_virtual_environments()"]
        CE_SearchPath["python_executables_from_search_path()"]
        CE_InterpreterQuery["Interpreter::query()"]
    end

    NL_Find -.-> CE_Find
    CE_Find --> CE_Iter
    CE_Iter --> CE_ListExecs
    CE_ListExecs --> CE_SearchPath

    NL_QueryInterpreter -.-> CE_InterpreterQuery
```
*Figure 3: Bridging natural language search concepts to code entities in `uv-python-discovery`.*

**Data Flow Execution:**
1. `PythonInstallation::find_existing()` orchestrates the top-level selection request [crates/uv-python-commands/src/find.rs:91-97]().
2. `python_interpreters()` yields candidate interpreters from configured directories, virtual environments, and system paths [crates/uv-python-discovery/src/discovery.rs:47-81]().
3. Executable paths are gathered via helper functions like `python_executables_from_virtual_environments()` [crates/uv-python-discovery/src/discovery.rs:154-183]().
4. Discovered executables are validated and queried via `Interpreter::query()` to extract platform tags, paths, and environment metadata [crates/uv-python-discovery/src/discovery.rs:88-94]().

Sources: [crates/uv-python-commands/src/find.rs:91-97](), [crates/uv-python-discovery/src/discovery.rs:47-183]()

---

## 4. Interpreter Validation and Query Architecture

Discovered Python executables are validated and queried using an interpreter inspection mechanism (`Interpreter::query()`) that inspects the binary and extracts runtime parameters.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL_Request["Request Python Interpreter Metadata"]
        NL_CacheLookup["Check Cached Interpreter Information"]
        NL_RunSubprocess["Spawn Subprocess with Inspection Script"]
    end
    subgraph Code_Entity_Space ["Code Entity Space"]
        CE_QueryFunc["Interpreter::query()"]
        CE_CacheCheck["InterpreterInfo::query_cached()"]
        CE_Subprocess["std::process::Command running get_interpreter_info.py"]
        CE_Return["Return Interpreter Struct"]
    end

    NL_Request -.-> CE_QueryFunc
    NL_CacheLookup -.-> CE_CacheCheck
    NL_RunSubprocess -.-> CE_Subprocess
    CE_Subprocess --> CE_Return
    CE_CacheCheck -->|cache miss| CE_Subprocess
    CE_CacheCheck -->|cache hit| CE_Return
```
*Figure 4: Interpreter inspection data flow from cache check to subprocess query.*

The inspection extracts `sys.prefix`, standard library paths, site-packages directories, compiler flags, and PEP 508 environment markers.

Sources: [crates/uv-python-discovery/src/discovery.rs:88-94](), [crates/uv-python-discovery/src/installation.rs:27-42]()

---

## 5. Version Pins and Configuration Hierarchy

`uv` scans for `.python-version` or `.python-versions` files recursively across directories to establish pinned Python versions for a project [crates/uv/tests/python/python_find.rs:16-30]().

- **Version File Discovery**: `ConfigDiscovery` and version file parsers discover version pins in parent directories or project roots [crates/uv-build-commands/src/lib.rs:42-46]().
- **Version Requirements**: Version requests can specify exact patch versions, minor version wildcards (e.g., `3.12`), or implementation specifiers [crates/uv/tests/python/python_find.rs:140-205]().

Sources: [crates/uv/tests/python/python_find.rs:16-205](), [crates/uv-build-commands/src/lib.rs:42-46]()

---

## 6. Preference Policies and Download Integration

Discovery behavior is governed by preference enums and automatic downloads:

- **`PythonPreference`**: Controls whether managed (`OnlyManaged`, `Managed`) or system (`System`, `OnlySystem`) Python installations take precedence [crates/uv-python-commands/src/find.rs:35-36]().
- **`EnvironmentPreference`**: Governs whether virtual environments (`OnlyVirtual`, `ExplicitSystem`) or system environments (`OnlySystem`, `Any`) are allowed [crates/uv-python-commands/src/find.rs:43-47]().
- **Download Integration**: When no local interpreter satisfies a request, `uv` checks `PythonDownloads`, confirming connectivity and querying `ManagedPythonDownloadList` to trigger installation via methods such as `download_and_warn_if_outdated_prerelease()` [crates/uv-python-commands/src/find.rs:98-105]().

Sources: [crates/uv-python-commands/src/find.rs:35-105](), [crates/uv-python-discovery/src/discovery.rs:39-41]()

---

## References

| Component / Function | Source Location |
| --- | --- |
| `PythonInstallation::find_existing` | [crates/uv-python-commands/src/find.rs:91-97]() |
| `python_executables_from_virtual_environments` | [crates/uv-python-discovery/src/discovery.rs:154-183]() |
| `ManagedPythonInstallations` | [crates/uv-python-discovery/src/discovery.rs:39-40]() |
| `find` command request handling | [crates/uv-python-commands/src/find.rs:27-106]() |
| `ScriptInterpreter::discover` | [crates/uv-python-commands/src/find.rs:142-158]() |

---

# Page: Managed Python Installations

# Managed Python Installations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-versions](.python-versions)
- [crates/uv-dev/src/generate_sysconfig_mappings.rs](crates/uv-dev/src/generate_sysconfig_mappings.rs)
- [crates/uv-lock-operations/Cargo.toml](crates/uv-lock-operations/Cargo.toml)
- [crates/uv-lock-operations/src/error.rs](crates/uv-lock-operations/src/error.rs)
- [crates/uv-pip-commands/src/compile.rs](crates/uv-pip-commands/src/compile.rs)
- [crates/uv-python-commands/src/install.rs](crates/uv-python-commands/src/install.rs)
- [crates/uv-python-commands/src/uninstall.rs](crates/uv-python-commands/src/uninstall.rs)
- [crates/uv-python-discovery/src/installation.rs](crates/uv-python-discovery/src/installation.rs)
- [crates/uv-python-managed/download-metadata.json](crates/uv-python-managed/download-metadata.json)
- [crates/uv-python-managed/src/downloads.rs](crates/uv-python-managed/src/downloads.rs)
- [crates/uv-python-managed/src/managed.rs](crates/uv-python-managed/src/managed.rs)
- [crates/uv-python-managed/src/sysconfig/generated_mappings.rs](crates/uv-python-managed/src/sysconfig/generated_mappings.rs)
- [crates/uv-python-managed/src/sysconfig/mod.rs](crates/uv-python-managed/src/sysconfig/mod.rs)
- [crates/uv-python-managed/src/windows_registry.rs](crates/uv-python-managed/src/windows_registry.rs)
- [crates/uv-python-types/src/installation_key.rs](crates/uv-python-types/src/installation_key.rs)
- [crates/uv-python-types/src/python_version.rs](crates/uv-python-types/src/python_version.rs)
- [crates/uv-python-types/src/request.rs](crates/uv-python-types/src/request.rs)
- [crates/uv-test/src/lib.rs](crates/uv-test/src/lib.rs)
- [crates/uv/tests/python/python_install.rs](crates/uv/tests/python/python_install.rs)
- [crates/uv/tests/python/python_upgrade.rs](crates/uv/tests/python/python_upgrade.rs)
- [scripts/codspeed-profiles.py](scripts/codspeed-profiles.py)
- [scripts/codspeed-profiles.py.lock](scripts/codspeed-profiles.py.lock)

</details>



This page documents `uv`'s managed Python installation system, handled primarily by the `uv-python-managed` crate. It enables automatic downloading, installing, and version management of Python interpreters. It complements Python discovery [crates/uv-python-discovery/src/installation.rs:1-696]() and virtual environment management [6.3]().

---

## Overview

`uv` maintains isolated, versioned Python installations with these characteristics:

- **Portable**  
  `sysconfig` data is patched to be relocatable, avoiding hardcoded absolute paths [crates/uv-python-managed/src/sysconfig/mod.rs:1-50]().
  
- **Isolated**  
  Marked as *externally managed* per PEP 668 by adding an `EXTERNALLY-MANAGED` marker file to prevent accidental pip/pipx modifications [crates/uv-python-managed/src/managed.rs:1-100]().
  
- **Versioned**  
  Multiple patch versions coexist. Patch-level upgrades swap symlinks in minor version directories [crates/uv-python-managed/src/managed.rs:90-110]().
  
- **Linked**  
  Optional installation of convenient launchers and symlinks into a global `bin` directory for CLI usage [crates/uv-python-managed/src/managed.rs:700-800]().

Installations are sourced from `python-build-standalone` releases supporting CPython and variants across platforms. Download metadata is managed via metadata generation scripts, which produce structured JSON download indexes [crates/uv-dev/src/generate_sysconfig_mappings.rs:1-50]().

Sources: [crates/uv-python-managed/src/managed.rs:100-144](), [crates/uv-python-managed/src/sysconfig/mod.rs:1-50]()

---

## Installation Directory Structure

Managed Pythons reside under a root installation directory, defaulting to `~/.local/uv/python`, configurable via `UV_PYTHON_INSTALL_DIR` [crates/uv-python-managed/src/managed.rs:132-144]().

### Directory Layout

Diagram: Managed Python Directory Layout Bridging to Code Entities
```mermaid
graph TB
    Root["ManagedPythonInstallations::root<br>(UV_PYTHON_INSTALL_DIR or ~/.local/uv/python)"]
    
    Root --> Lock["ManagedPythonInstallations::lock()<br>(Process lock file .lock)"]
    Root --> Scratch["ManagedPythonInstallations::scratch()<br>(.temp/ scratch directory)"]
    Root --> Installation1["ManagedPythonInstallation<br>(cpython-3.12.7-linux-x86_64-gnu/)"]
    
    Installation1 --> Bin1["bin/python3.12"]
    Installation1 --> Lib1["lib/python3.12/"]
    Installation1 --> EXTERNALLY_MANAGED1["lib/python3.12/EXTERNALLY-MANAGED"]
    Installation1 --> BuildFile1[".uv-build"]
    Installation1 --> SysconfigPath1["sysconfig patching<br>(_sysconfigdata*.py)"]
    
    MinorLink["PythonMinorVersionLink<br>(cpython-3.12-linux-x86_64-gnu)"] -.symlink.-> Installation1
```
Sources: [crates/uv-python-managed/src/managed.rs:115-153]()

| Component               | Location                                        | Purpose                                              |
|-------------------------|------------------------------------------------|------------------------------------------------------|
| Root directory          | `~/.local/uv/python` (default)                 | Base for all managed installations [crates/uv-python-managed/src/managed.rs:132-144]() |
| `.lock`                 | `{root}/.lock`                                 | Process lock to prevent concurrent installs [crates/uv-python-managed/src/managed.rs:117-124]() |
| `.temp/`                | `{root}/.temp`                                 | Download scratch space [crates/uv-python-managed/src/managed.rs:147-149]()       |
| Installation directories| `{root}/{key}/`                                | Individual Python distributions keyed by code [crates/uv-python-managed/src/managed.rs:260-300]() |
| Minor version links     | `{root}/{implementation}-{major}.{minor}-{platform}/` | Symlink pointing to latest patch version [crates/uv-python-managed/src/managed.rs:839-842]() |

Sources: [crates/uv-python-managed/src/managed.rs:115-153]()

---

## Download Metadata Generation and python-build-standalone

`uv` fetches binaries compiled by the `python-build-standalone` project. The metadata describing these builds (URLs, SHA256 hashes, variants, and platform tags) is processed and tracked.

- **Sysconfig Mappings Generation**: The `uv-dev` crate provides utilities like `generate_sysconfig_mappings.rs` to fetch `targets.yml` from `python-build-standalone` and compile compiler replacement rules into `generated_mappings.rs` [crates/uv-dev/src/generate_sysconfig_mappings.rs:1-50]().
- **Version Constants & Download Metadata**: Download specifications are tracked in files such as `download-metadata.json` and synchronized via development scripts [crates/uv-python-managed/download-metadata.json:1-20]().

Sources: [crates/uv-dev/src/generate_sysconfig_mappings.rs:1-50](), [crates/uv-python-managed/download-metadata.json:1-20]()

---

## Download and Installation Pipeline

The pipeline maps a `PythonRequest` to a fully installed interpreter by resolving metadata from download manifests.

Diagram: Python Download and Installation Data Flow
```mermaid
graph TB
    UserRequest["PythonRequest::parse()"]
    
    UserRequest --> ToDownloadRequest["PythonDownloadRequest::from_request()"]
    ToDownloadRequest --> FillPlatform["PythonDownloadRequest::fill()<br>Add OS/arch/libc info"]
    FillPlatform --> FindDownload["ManagedPythonDownloadList::find()"]
    
    FindDownload --> MatchDownload["Match version, implementation, platform in download metadata"]
    
    MatchDownload --> FetchURL["ManagedPythonDownload::download()"]
    FetchURL --> ExtractTemp["uv_extract::extract_archive() to .temp/"]
    ExtractTemp --> AtomicMove["Atomic rename to final location"]
    
    AtomicMove --> PostInstall["ManagedPythonInstallation::install()"]
    PostInstall --> EnsureExternallyManaged["ensure_externally_managed()"]
    PostInstall --> EnsureSysconfigPatched["ensure_sysconfig_patched()"]
    PostInstall --> EnsureCanonicalExecutables["ensure_canonical_executables()"]
    PostInstall --> EnsureBuildFile["ensure_build_file()"]
```
Sources: [crates/uv-python-managed/src/downloads.rs:1-168](), [crates/uv-python-commands/src/install.rs:50-106]()

### Installation Request Resolution

An internal struct (`InstallRequest`) combines user input, resolved platform info, and a matching download [crates/uv-python-commands/src/install.rs:49-57](). The `ManagedPythonDownloadList::find()` performs version and platform filtering to locate the exact Python archive to fetch [crates/uv-python-managed/src/downloads.rs:1-108]().

### Download Fetching

- Downloads originate from `python-build-standalone` releases with URLs and SHA256 hashes specified in download records [crates/uv-python-managed/src/downloads.rs:78-86]().
- The downloader validates checksums after download for integrity [crates/uv-python-managed/src/downloads.rs:78-86]().
- Network errors are handled with an exponential backoff retry policy [crates/uv-python-managed/src/downloads.rs:15-20]().

Sources: [crates/uv-python-managed/src/downloads.rs:15-108](), [crates/uv-python-commands/src/install.rs:49-106]()

---

## Post-Installation Steps and Sysconfig Patching

Upon successful extraction, installations undergo patching and setup:

1. **EXTERNALLY-MANAGED Marker**: Creates an `EXTERNALLY-MANAGED` file signaling tools like pip that the environment should not be modified directly [crates/uv-python-managed/src/managed.rs:1-100]().
2. **Sysconfig Patching**: Absolute prefix paths inside `_sysconfigdata*.py` files are rewritten to dynamic paths referencing the actual installation directory [crates/uv/tests/python/python_install.rs:135-185](). Compiler and linker variables (`CC`, `LDSHARED`, etc.) are mapped to generic values using generated mappings [crates/uv-dev/src/generate_sysconfig_mappings.rs:100-155]().
3. **Canonical Executables**: Standard Python executables (`python`, `python3`, etc.) are created or linked within each installation's `bin` directory [crates/uv-python-managed/src/managed.rs:1-100]().
4. **Build Metadata File**: A `.uv-build` file records the installation provenance [crates/uv-python-managed/src/managed.rs:1-100]().

Sources: [crates/uv-python-managed/src/managed.rs:1-100](), [crates/uv-dev/src/generate_sysconfig_mappings.rs:100-155](), [crates/uv/tests/python/python_install.rs:135-185]()

---

## Executable Linking and Windows Registry Integration

`uv` optionally links managed Pythons into a global binary directory (`UV_PYTHON_BIN_DIR` or `~/.local/bin`) and registers them with the operating system.

- **Executable Linking**: On Unix, symlinks directly target the Python executables. On Windows, `uv-trampoline-builder` launchers are copied into the bin directory to bypass symlink permission restrictions [crates/uv-python-managed/src/managed.rs:1-40]().
- **Windows Registry Integration**: `uv` registers managed installations in the Windows Registry under `HKCU\Software\PythonCore` so standard Windows tools, IDEs, and other applications can discover them. During uninstallation, `windows_registry` functions clean up corresponding registry entries and orphan keys [crates/uv-python-commands/src/uninstall.rs:125-168]().

Sources: [crates/uv-python-managed/src/managed.rs:1-40](), [crates/uv-python-commands/src/uninstall.rs:125-168]()

---

## Version Management and Upgrade Behavior

`uv` enables transparent patch upgrades by managing minor version symlinks that point to the latest patch release.

- `uv python upgrade` upgrades all or specified installed Python minor versions to their latest patch release [crates/uv/tests/python/python_upgrade.rs:1-75]().
- Minor version symlinks like `cpython-3.12-linux-x86_64-gnu` point to precise patch directories like `cpython-3.12.9-linux-x86_64-gnu` [crates/uv-python-managed/src/managed.rs:839-842](). Upgrades atomically update these symlinks [crates/uv-python-managed/src/managed.rs:945-965]().

Sources: [crates/uv-python-managed/src/managed.rs:839-965](), [crates/uv/tests/python/python_upgrade.rs:1-75]()

---

Sources:
- [crates/uv-test/src/lib.rs:1-50]()
- [crates/uv-dev/src/generate_sysconfig_mappings.rs:1-50]()
- [crates/uv/tests/python/python_install.rs:29-131]()
- [crates/uv/tests/python/python_upgrade.rs:14-74]()
- [crates/uv-python-managed/src/downloads.rs:54-131]()
- [crates/uv-python-managed/src/managed.rs:41-90]()
- [crates/uv-python-managed/download-metadata.json:1-20]()
- [crates/uv-python-commands/src/install.rs:49-106]()
- [crates/uv-python-commands/src/uninstall.rs:38-74]()
- [crates/uv-python-discovery/src/installation.rs:28-43]()

---

# Page: Virtual Environment Management

# Virtual Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-dispatch/Cargo.toml](crates/uv-dispatch/Cargo.toml)
- [crates/uv-keyring/Cargo.toml](crates/uv-keyring/Cargo.toml)
- [crates/uv-performance-memory-allocator/Cargo.toml](crates/uv-performance-memory-allocator/Cargo.toml)
- [crates/uv-performance-memory-allocator/src/lib.rs](crates/uv-performance-memory-allocator/src/lib.rs)
- [crates/uv-shell/Cargo.toml](crates/uv-shell/Cargo.toml)
- [crates/uv-shell/src/lib.rs](crates/uv-shell/src/lib.rs)
- [crates/uv-shell/src/shlex.rs](crates/uv-shell/src/shlex.rs)
- [crates/uv-shell/src/windows.rs](crates/uv-shell/src/windows.rs)
- [crates/uv-test/src/path.rs](crates/uv-test/src/path.rs)
- [crates/uv-tool/Cargo.toml](crates/uv-tool/Cargo.toml)
- [crates/uv-tool/src/lib.rs](crates/uv-tool/src/lib.rs)
- [crates/uv-tool/src/tool.rs](crates/uv-tool/src/tool.rs)
- [crates/uv-virtualenv/Cargo.toml](crates/uv-virtualenv/Cargo.toml)
- [crates/uv-virtualenv/README.md](crates/uv-virtualenv/README.md)
- [crates/uv-virtualenv/src/_virtualenv.py](crates/uv-virtualenv/src/_virtualenv.py)
- [crates/uv-virtualenv/src/activator/activate](crates/uv-virtualenv/src/activator/activate)
- [crates/uv-virtualenv/src/activator/activate.bat](crates/uv-virtualenv/src/activator/activate.bat)
- [crates/uv-virtualenv/src/activator/activate.fish](crates/uv-virtualenv/src/activator/activate.fish)
- [crates/uv-virtualenv/src/activator/activate.nu](crates/uv-virtualenv/src/activator/activate.nu)
- [crates/uv-virtualenv/src/activator/activate.ps1](crates/uv-virtualenv/src/activator/activate.ps1)
- [crates/uv-virtualenv/src/activator/activate_this.py](crates/uv-virtualenv/src/activator/activate_this.py)
- [crates/uv-virtualenv/src/activator/deactivate.bat](crates/uv-virtualenv/src/activator/deactivate.bat)
- [crates/uv-virtualenv/src/activator/pydoc.bat](crates/uv-virtualenv/src/activator/pydoc.bat)
- [crates/uv-virtualenv/src/lib.rs](crates/uv-virtualenv/src/lib.rs)
- [crates/uv-virtualenv/src/virtualenv.rs](crates/uv-virtualenv/src/virtualenv.rs)
- [crates/uv/src/commands/venv.rs](crates/uv/src/commands/venv.rs)
- [crates/uv/tests/python/venv.rs](crates/uv/tests/python/venv.rs)
- [crates/uv/tests/sync/centralized_project_envs.rs](crates/uv/tests/sync/centralized_project_envs.rs)

</details>



This document covers `uv`'s virtual environment creation, activation, and lifecycle management in technical detail. Virtual environments provide isolated Python installations, each with their own packages and executables, enabling project-specific dependency isolation and consistent execution environments.

`uv` manages several types of environments, including persistent project environments (typically `.venv`), tool-specific environments, ephemeral environments for running commands and scripts, and cached environments for PEP 723 scripts and centralized project environments.

---

## 1. Core Data Structures and Types

`uv`'s virtual environment system relies on several key core data structures spanning the `uv-python-interpreter`, `uv-virtualenv`, and `uv-tool` crates.

```mermaid
classDiagram
    class PythonEnvironment {
        +from_root(path, cache) PythonEnvironment
        +interpreter() Interpreter
        +site_packages() SitePackages
    }
    
    class VirtualEnvironment {
        +root: PathBuf
        +executable: PathBuf
        +base_executable: PathBuf
        +scheme: Scheme
    }
    
    class PyVenvConfiguration {
        +home: Option~PathBuf~
        +virtualenv: bool
        +uv: bool
        +relocatable: bool
        +seed: bool
        +include_system_site_packages: bool
    }

    class ToolEnvironment {
        +environment: PythonEnvironment
        +name: PackageName
        +version() Result~Version, Error~
    }
    
    PythonEnvironment --> VirtualEnvironment : "references physical layout"
    VirtualEnvironment ..> PyVenvConfiguration : "configured by"
    ToolEnvironment --> PythonEnvironment : "wraps"
```
*Diagram 1: Core Virtual Environment Data Structures bridging `PythonEnvironment`, `VirtualEnvironment`, and `ToolEnvironment`.*

- **`PythonEnvironment`**: The high-level handle representing a Python installation or virtual environment, consisting of an `Interpreter` and root path. It provides key APIs for discovery, access, and environment introspection [crates/uv-tool/src/lib.rs:32-35]().
- **`VirtualEnvironment`**: Encapsulates the physical layout of a Python virtual environment on disk, including paths to executables, resource directories, and distribution scheme metadata [crates/uv-virtualenv/src/virtualenv.rs:18-28]().
- **`PyVenvConfiguration`**: Represents the configuration parsed from the `pyvenv.cfg` file inside a virtual environment, tracking keys like `home`, `include-system-site-packages`, and `uv` markers [crates/uv-virtualenv/src/virtualenv.rs:54-60]().
- **`ToolEnvironment`**: A wrapper around `PythonEnvironment` used by the tool subsystem to manage tool-specific package installations and execution paths [crates/uv-tool/src/lib.rs:30-36]().

Sources: `crates/uv-tool/src/lib.rs`, `crates/uv-virtualenv/src/virtualenv.rs`

---

## 2. Environment Types and Lifecycles

`uv` classifies virtual environments based on their usage context, persistence guarantees, and isolation models.

### 1. Project Environments
- Created via `uv sync`, `uv run`, and related workspace operations [crates/uv/tests/sync/centralized_project_envs.rs:36-53]().
- Typically located in a `.venv` directory at the project root or workspace boundary [crates/uv/tests/sync/centralized_project_envs.rs:55-56]().
- Supports **centralized project environments** via the `--preview-features centralized-project-envs` flag, which places the virtual environment inside the global cache (`caches/environments-v2/`) while maintaining a symbolic link or file pointer at the project root `.venv` [crates/uv/tests/sync/centralized_project_envs.rs:36-60]().

### 2. Tool Environments
- Managed by the `uv tool` command suite [crates/uv-tool/src/lib.rs:133-141]().
- Located in dedicated tool directories such as `~/.local/uv/tools` or overridden via the `UV_TOOL_DIR` environment variable [crates/uv-tool/src/lib.rs:134-140]().
- Maintained using receipt files (`uv-receipt.toml`) that record requirements, options, and installed entrypoints [crates/uv-tool/src/tool.rs:15-37]().

### 3. Ephemeral and Cached Environments
- Created on-demand for single-command execution (`uv run`) or single-file scripts (PEP 723).
- Automatically managed and cached inside the global state store to minimize repeated overhead [crates/uv/tests/python/venv.rs:78-122]().

### 4. Standalone Virtual Environments
- Created explicitly via `uv venv` following standard PEP 405 specifications [crates/uv-virtualenv/src/lib.rs:81-105]().

Sources: [crates/uv-tool/src/lib.rs](), [crates/uv-virtualenv/src/lib.rs](), [crates/uv/tests/sync/centralized_project_envs.rs](), [crates/uv-tool/src/tool.rs]()

---

## 3. Virtual Environment Creation Flow and Implementation

Virtual environment creation is orchestrated by `uv_virtualenv::create_venv`, which delegates to `virtualenv::create` to initialize directories, configure files, write `pyvenv.cfg`, and instantiate activation scripts [crates/uv-virtualenv/src/lib.rs:81-105](), [crates/uv-virtualenv/src/virtualenv.rs:63-72]().

```mermaid
flowchart TD
    Start["uv_virtualenv::create_venv"] --> CallCreate["virtualenv::create(location, interpreter, ...)"]
    CallCreate --> BasePython["Determine base_python executable"]
    BasePython --> PromptEval["Evaluate Prompt configuration"]
    PromptEval --> ValidatePath["Validate absolute Path and UTF-8 encoding"]
    ValidatePath --> CheckExisting["Check existing directory or file"]

    subgraph ExistingHandling
        Remove["uv_fs::clear_virtualenv(location)"]
        Fail["Return Error::Exists"]
    end

    CheckExisting -->|OnExisting::Remove| Remove
    CheckExisting -->|OnExisting::Fail| Fail
    CheckExisting -->|OnExisting::Prompt| ConfirmPrompt["confirm_clear(location)"]
    ConfirmPrompt -->|Confirmed| Remove
    ConfirmPrompt -->|Denied| Fail

    Remove --> BuildLayout["Create site-packages, bin, and include dirs"]
    BuildLayout --> WriteCfg["write_cfg() to pyvenv.cfg"]
    WriteCfg --> WriteActivators["Generate ACTIVATE_TEMPLATES scripts"]
    WriteActivators --> PatchDistutils["Install _virtualenv.py if Python < 3.10"]
    PatchDistutils --> ReturnEnv["Return PythonEnvironment"]
```
*Diagram 2: Virtual Environment Creation Flow mapping execution steps to `virtualenv::create` and helper functions.*

### Key Implementation Details:
- **Base Python Selection:** `virtualenv::create` identifies the base interpreter executable. For standard interpreters, it relies on `sys._base_executable`, while managed standalone Pythons resolve via `find_base_python()` [crates/uv-virtualenv/src/virtualenv.rs:78-87]().
- **Existing Environment Handling:** `OnExisting` policies (`Allow`, `Remove`, `Fail`, `Prompt`) govern how pre-existing directories at the target path are handled [crates/uv-virtualenv/src/virtualenv.rs:145-174](). Existing non-virtual-environment directories require explicit force or confirmation to prevent accidental data loss [crates/uv-virtualenv/src/virtualenv.rs:149-164]().
- **Configuration Output:** `pyvenv.cfg` is generated using `write_cfg` to record parameters such as `home`, `include-system-site-packages`, and `uv = true` [crates/uv-virtualenv/src/virtualenv.rs:55-60]().
- **Distutils Compatibility Patch:** For Python versions prior to 3.10, `install_distutils_patch` injects `_virtualenv.py` to circumvent legacy distutils configuration bugs [crates/uv-virtualenv/src/virtualenv.rs:50-52]().

Sources: [crates/uv-virtualenv/src/virtualenv.rs:63-174](), [crates/uv-virtualenv/src/lib.rs:81-105]()

---

## 4. Activation Scripts and Shell Integration

`uv` embeds activation scripts for multiple shells directly within the `uv-virtualenv` crate (`ACTIVATE_TEMPLATES`) [crates/uv-virtualenv/src/virtualenv.rs:29-43]().

- **Supported Shells:** Scripts are provided for `bash` (`activate`), `csh`, `fish`, `nu` (Nushell), `xsh` (Xonsh), `ps1` (PowerShell), `bat` (Command Prompt), and Python-based execution (`activate_this.py`) [crates/uv-virtualenv/src/virtualenv.rs:29-43]().
- **Shell Detection:** The `uv-shell` crate inspects environment variables (e.g., `NU_VERSION`, `FISH_VERSION`, `BASH_VERSION`, `PSModulePath`) or parent process listings via `Shell::from_env` to determine the active user shell for prompt guidance and path configuration [crates/uv-shell/src/lib.rs:46-85]().

Sources: [crates/uv-virtualenv/src/virtualenv.rs:29-43](), [crates/uv-shell/src/lib.rs:46-85]()

---

## 5. Environment Detection and Discovery

When executing commands without an explicitly declared environment path, `uv` scans parent directories or environment variables to discover an active project or virtual environment.

```mermaid
flowchart TD
    Find["PythonEnvironment::find"] --> VenvEnv["Check VIRTUAL_ENV env var"]
    VenvEnv --> CondaEnv["Check CONDA_PREFIX env var"]
    CondaEnv --> PixiEnv["Check conda-meta/pixi markers"]
    PixiEnv --> WalkDir["Walk upwards for .venv directory"]
    WalkDir --> LoadEnv["Initialize PythonEnvironment from path"]
```
*Diagram 3: Environment Discovery and Precedence Flow.*

- **Environment Variables:** Highest priority is given to `VIRTUAL_ENV` and `CONDA_PREFIX` [crates/uv-shell/src/lib.rs]().
- **Filesystem Walk:** If no variables are set, `uv` traverses parent directories looking for a `.venv` or project configuration.

Sources: `crates/uv-shell/src/lib.rs`

---

## References and Sources
- [crates/uv-virtualenv/src/virtualenv.rs]()
- [crates/uv-virtualenv/src/lib.rs]()
- [crates/uv-tool/src/lib.rs]()
- [crates/uv-tool/src/tool.rs]()
- [crates/uv-shell/src/lib.rs]()
- [crates/uv/tests/sync/centralized_project_envs.rs]()
- [crates/uv/tests/python/venv.rs]()

---

# Page: Project Management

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

# Page: Project Commands

# Project Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-audit/Cargo.toml](crates/uv-audit/Cargo.toml)
- [crates/uv-audit/src/service/mod.rs](crates/uv-audit/src/service/mod.rs)
- [crates/uv-audit/src/service/osv.rs](crates/uv-audit/src/service/osv.rs)
- [crates/uv-audit/src/service/project_status.rs](crates/uv-audit/src/service/project_status.rs)
- [crates/uv-audit/src/types.rs](crates/uv-audit/src/types.rs)
- [crates/uv-cli/src/version.rs](crates/uv-cli/src/version.rs)
- [crates/uv-environment-operations/src/install_target.rs](crates/uv-environment-operations/src/install_target.rs)
- [crates/uv-lock-operations/src/lock_target.rs](crates/uv-lock-operations/src/lock_target.rs)
- [crates/uv-lock/src/lock/export/metadata.rs](crates/uv-lock/src/lock/export/metadata.rs)
- [crates/uv-project-commands/src/run.rs](crates/uv-project-commands/src/run.rs)
- [crates/uv-project-commands/src/sync.rs](crates/uv-project-commands/src/sync.rs)
- [crates/uv-publish-commands/src/lib.rs](crates/uv-publish-commands/src/lib.rs)
- [crates/uv-redacted/src/policy.rs](crates/uv-redacted/src/policy.rs)
- [crates/uv-requirements/src/script.rs](crates/uv-requirements/src/script.rs)
- [crates/uv-workspace-commands/Cargo.toml](crates/uv-workspace-commands/Cargo.toml)
- [crates/uv-workspace-commands/src/dir.rs](crates/uv-workspace-commands/src/dir.rs)
- [crates/uv-workspace-commands/src/environment.rs](crates/uv-workspace-commands/src/environment.rs)
- [crates/uv-workspace-commands/src/lib.rs](crates/uv-workspace-commands/src/lib.rs)
- [crates/uv-workspace-commands/src/list.rs](crates/uv-workspace-commands/src/list.rs)
- [crates/uv-workspace-commands/src/metadata.rs](crates/uv-workspace-commands/src/metadata.rs)
- [crates/uv/src/commands/version.rs](crates/uv/src/commands/version.rs)
- [crates/uv/tests/it/version.rs](crates/uv/tests/it/version.rs)
- [crates/uv/tests/project/check.rs](crates/uv/tests/project/check.rs)
- [crates/uv/tests/workspace/workspace_metadata.rs](crates/uv/tests/workspace/workspace_metadata.rs)
- [docs/reference/internals/index.md](docs/reference/internals/index.md)
- [docs/reference/internals/metadata.md](docs/reference/internals/metadata.md)
- [docs/reference/internals/resolver.md](docs/reference/internals/resolver.md)

</details>



This page documents uv's project command system (`uv-project-commands`), which provides high-level commands for managing Python projects and PEP 723 scripts [crates/uv/src/commands/project/mod.rs:71-87](). These commands coordinate dependency resolution via `uv-resolver`, environment synchronization via `uv-environment-operations` and `uv-install-operations`, code execution, initialization, formatting, type checking (`ty` integration via `crates/uv/tests/project/check.rs:67-140]`), auditing via `uv-audit`, and lockfile operations [crates/uv/tests/it/version.rs:18-48](). The interaction with the `pyproject.toml` configuration file is central to commands that modify dependency metadata [crates/uv/tests/it/version.rs:18-48]().

---

## Command Overview and Dispatch

Project commands operate on two primary target types defined in the codebase:
- **Workspace Projects**: Python projects discovered by the presence of a `pyproject.toml` file, represented by `uv_workspace::VirtualProject` [crates/uv-environment-operations/src/lib.rs:48]().
- **PEP 723 Scripts**: Single-file Python scripts with embedded inline dependency metadata, represented by `uv_scripts::Pep723Script` [crates/uv-environment-operations/src/lib.rs:43]().

Commands are dispatched from the CLI parser via `uv_cli::Command` to handler functions within the project command submodules [crates/uv/src/commands/project/mod.rs:71-87](), [crates/uv-project-commands/src/run.rs:90-125]().

Diagram: Project Command Dispatch and Target Discovery (Code Entity Space)
```mermaid
graph TB
    CLI["uv_cli::Command"] --> CommandDispatch["uv::commands::project::mod.rs"]
    
    CommandDispatch --> run["uv::commands::project::run::run()"]
    CommandDispatch --> lock["uv::commands::project::lock::lock()"]
    CommandDispatch --> sync["uv::commands::project::sync::sync()"]
    CommandDispatch --> add["uv::commands::project::add::add()"]
    CommandDispatch --> remove["uv::commands::project::remove::remove()"]
    CommandDispatch --> init["uv::commands::project::init::init()"]
    CommandDispatch --> format["uv::commands::project::format::format()"]
    CommandDispatch --> audit["uv::commands::project::audit::audit()"]
    CommandDispatch --> check["uv::commands::project::check::check()"]
    CommandDispatch --> upgrade["uv::commands::project::upgrade::upgrade()"]

    run --> Discovery["uv_workspace::VirtualProject::discover()"]
    lock --> Discovery
    sync --> Discovery
    add --> Discovery
    remove --> Discovery
    
    Discovery --> ProjectTarget["uv_workspace::VirtualProject"]
    Discovery --> ScriptTarget["uv_scripts::Pep723Script"]
    
    ProjectTarget --> LockTarget["uv_lock_operations::LockTarget"]
    ScriptTarget --> LockTarget
    
    LockTarget --> LockOp["uv_lock_operations::LockOperation"]
    LockOp --> SyncOp["uv_environment_operations::sync_from_lock()"]
```
Sources:
- [crates/uv/src/commands/project/mod.rs:71-87]()
- [crates/uv-project-commands/src/run.rs:90-125]()
- [crates/uv-lock-operations/src/lock_target.rs:35-51]()

---

## Shared Infrastructure

Project commands share a core set of types and state management structs defined across environment and lock operation crates:

| Component | Purpose | Key Types / Traits |
|---|---|---|
| `UniversalState` | Shared universal resolution state; allows fork-aware caching | `UniversalState` struct [crates/uv-project-commands/src/run.rs:171]() |
| `LockTarget` | Abstraction over workspace or script targets for locking | Enum `uv_lock_operations::LockTarget` [crates/uv-lock-operations/src/lock_target.rs:35-39]() |
| `VirtualProject` | Represents discovered workspace projects | Struct `uv_workspace::VirtualProject` [crates/uv-environment-operations/src/lib.rs:48]() |
| `Pep723Script` | Represents an inline script manifest | Struct `uv_scripts::Pep723Script` [crates/uv-environment-operations/src/lib.rs:43]() |
| `InstallTarget` | Targets for install and synchronization actions | Struct `InstallTarget` [crates/uv-environment-operations/src/install_target.rs]() |

Sources:
- [crates/uv-project-commands/src/run.rs:171]()
- [crates/uv-lock-operations/src/lock_target.rs:35-39]()
- [crates/uv-environment-operations/src/lib.rs:14-48]()

---

## uv run: Command Execution

`uv run` executes arbitrary commands within the appropriate project or script environment, resolving dependencies and synchronizing virtual environments on demand [crates/uv/tests/project/run.rs:20-143]().

### Execution Workflow

Diagram: Run Command Execution Flow (Code Entity Space)
```mermaid
graph TD
    run["uv::commands::project::run::run()"] --> CheckRecursion["read_recursion_depth_from_environment_variable()"]
    CheckRecursion --> ReadEnvFile["read_env_files()"]
    ReadEnvFile --> DetermineTarget{"Target Type Discovery"}
    
    DetermineTarget -->|PEP 723 Script| ScriptPath["uv_scripts::Pep723Script"]
    DetermineTarget -->|Project Workspace| ProjectPath["uv_workspace::VirtualProject::discover()"]
    DetermineTarget -->|No Project| IsolatedPath["PythonEnvironment::find()"]
    
    ScriptPath --> ScriptLockCheck{"Lockfile Exists?"}
    ScriptLockCheck -->|Yes| ScriptLock["uv_lock_operations::LockOperation"]
    ScriptLockCheck -->|No| ScriptDirect["update_environment()"]
    
    ProjectPath --> ProjectLock["uv_lock_operations::LockOperation"]
    ProjectPath --> ProjectSync["update_environment()"]
    
    IsolatedPath --> InterpreterFind["PythonInstallation::find_or_download()"]
    
    ScriptLock --> WithReqs{"--with Requirements flag?"}
    ScriptDirect --> WithReqs
    ProjectSync --> WithReqs
    InterpreterFind --> WithReqs
    
    WithReqs -->|Yes| EphemeralEnv["EphemeralEnvironment::from_requirements()"]
    WithReqs -->|No| BaseEnv["ProjectEnvironment::get_or_init()"]
    
    EphemeralEnv --> ExecuteCmd["run_to_completion()"]
    BaseEnv --> ExecuteCmd
    
    ExecuteCmd --> ExternalCmd{"Command Type"}
    ExternalCmd -->|External| RunProcess["tokio::process::Command"]
    ExternalCmd -->|Python -c| PythonStdin["RunCommand::PythonStdin"]
    ExternalCmd -->|Python file| PythonFile["RunCommand::Python"]
```
Sources:
- [crates/uv-project-commands/src/run.rs:90-182]()
- [crates/uv/tests/project/run.rs:20-143]()

---

## uv lock and uv sync: Lockfile & Environment Synchronization

- **`uv lock`**: Performs dependency resolution across target requirements and serializes a canonical `uv.lock` file [crates/uv/tests/project/edit.rs:147-166](). It supports universal resolution, handling distinct platform constraints and Python versions.
- **`uv sync`**: Ensures the project virtual environment matches the `uv.lock` file and `pyproject.toml` requirements by invoking `sync_from_lock()` [crates/uv-environment-operations/src/lib.rs:71](). It installs missing packages and removes extraneous distributions [crates/uv/tests/project/edit.rs:137-145]().

Sources:
- [crates/uv-environment-operations/src/lib.rs:71]()
- [crates/uv/tests/project/edit.rs:137-166]()

---

## uv add and uv remove: Project Dependency Management

These commands edit project dependencies inside `pyproject.toml` or PEP 723 scripts:
- **`uv add`**: Parses requirement specifications, handles source configurations (registry, git, path, workspace), updates version constraints, and modifies `pyproject.toml` tables [crates/uv/tests/project/edit.rs:35-76]().
- **`uv remove`**: Searches production, dev, optional, and dependency groups to locate specified packages, removes them from the manifest, and validates consistency [crates/uv/tests/project/edit.rs:1-191]().

Sources:
- [crates/uv/tests/project/edit.rs:35-191]()

---

## uv init: Project and Script Initialization

`uv init` bootstraps new projects or scripts:
- For projects, creates a `pyproject.toml` featuring the `uv_build` backend and a `src/<name>/` layout [crates/uv/tests/project/run.rs:23-38]().
- For scripts, injects PEP 723 inline metadata headers containing `requires-python` and dependencies.

Sources:
- [crates/uv/tests/project/run.rs:23-38]()

---

## Other Commands: upgrade, export, tree, version, format, check, audit, workspace metadata

| Command | Description | Implementation Details |
|---|---|---|
| **`uv upgrade`** | Updates package versions in lockfiles and manifests | Resolves latest compatible versions and updates `uv.lock` [crates/uv/tests/project/edit.rs:147-166]() |
| **`uv export`** | Exports lockfiles to alternative formats | Generates `requirements.txt`, `pylock.toml`, or CycloneDX SBOM JSON [crates/uv/tests/project/export.rs:27-69]() |
| **`uv tree`** | Displays the package dependency graph as a tree | Uses `uv_lock::TreeDisplay` with optional group and package filtering [crates/uv/tests/project/tree.rs:97-128]() |
| **`uv version`** | Gets or sets the project version in `pyproject.toml` | Supported via `self_version` and project version handlers, supporting JSON output formats, segment bumping, and short flags [crates/uv/src/commands/version.rs:11-32](), [crates/uv/tests/it/version.rs:18-125]() |
| **`uv format`** | Formats Python code using Ruff | Downloads and runs Ruff binaries in subprocesses [crates/uv/tests/project/format.rs:90-128]() |
| **`uv check`** | Runs type checking via `ty` | Forwards configuration and Python interpreters to the `ty` subprocess [crates/uv/tests/project/check.rs:67-140]() |
| **`uv audit`** | Scans dependencies for known vulnerabilities | Queries the OSV database batch API (`/v1/querybatch`) via `uv-audit` to report vulnerabilities and adverse package statuses [crates/uv-audit/src/service/osv.rs:3-50](), [crates/uv-audit/src/types.rs:154-173]() |
| **`uv workspace metadata`** | Exports workspace or script state as JSON | Serializes the `Metadata` struct containing resolution graphs, members, and installed packages [crates/uv-lock/src/export/metadata.rs:60-96](), [docs/reference/internals/metadata.md:1-12]() |

Diagram: Type Checking Command Integration with ty Subprocess
```mermaid
graph TD
    CheckCmd["uv::commands::project::check::check()"] --> ResolveTy["ty::run()"]
    CheckEnv["EnvVars::TY"] --> CheckEnvDefined{"TY env var defined?"}
    CheckEnvDefined -->|Yes| UseCustom["Command::new(env_path)"]
    CheckEnvDefined -->|No| BinInstall["uv_bin_install::bin_install()"]
    
    BinInstall --> Manifest["find_matching_version()"]
    Manifest --> Download["Binary::download_urls()"]
    Download --> Extract["uv_extract::stream()"]
    Extract --> CacheBin["CacheBucket::Binaries"]

    CacheBin --> RunTy["tokio::process::Command"]
    UseCustom --> RunTy
```
Sources:
- [crates/uv/src/commands/version.rs:11-32]()
- [crates/uv/tests/it/version.rs:18-125]()
- [crates/uv/tests/project/check.rs:67-140]()
- [crates/uv-audit/src/service/osv.rs:3-50]()
- [crates/uv-audit/src/types.rs:154-173]()
- [crates/uv-lock/src/export/metadata.rs:60-96]()
- [docs/reference/internals/metadata.md:1-12]()

---

## Interaction with `pyproject.toml`

The `pyproject.toml` file serves as the canonical project manifest:
- **Reading**: Resolvers and environment builders parse `[project]`, `[project.optional-dependencies]`, and `[tool.uv]` sections [crates/uv/tests/project/edit.rs:35-76]().
- **Editing**: Commands like `add`, `remove`, and `upgrade` mutate `pyproject.toml` tables directly [crates/uv/tests/project/edit.rs:1-191]().
- **Versioning**: The `version` command reads and writes the `[project.version]` property [crates/uv/tests/it/version.rs:37-47]().

Sources:
- [crates/uv/tests/it/version.rs:37-47]()
- [crates/uv/tests/project/edit.rs:35-191]()

---

# Page: Lockfile Management

# Lockfile Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-distribution-types/src/resolution.rs](crates/uv-distribution-types/src/resolution.rs)
- [crates/uv-lock/src/lock/export/cyclonedx_json.rs](crates/uv-lock/src/lock/export/cyclonedx_json.rs)
- [crates/uv-lock/src/lock/export/mod.rs](crates/uv-lock/src/lock/export/mod.rs)
- [crates/uv-lock/src/lock/export/pylock_toml.rs](crates/uv-lock/src/lock/export/pylock_toml.rs)
- [crates/uv-lock/src/lock/export/requirements_txt.rs](crates/uv-lock/src/lock/export/requirements_txt.rs)
- [crates/uv-lock/src/lock/mod.rs](crates/uv-lock/src/lock/mod.rs)
- [crates/uv-lock/src/lock/serialize.rs](crates/uv-lock/src/lock/serialize.rs)
- [crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__hash_optional_missing.snap](crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__hash_optional_missing.snap)
- [crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__hash_optional_present.snap](crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__hash_optional_present.snap)
- [crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__hash_required_present.snap](crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__hash_required_present.snap)
- [crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__missing_dependency_source_unambiguous.snap](crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__missing_dependency_source_unambiguous.snap)
- [crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__missing_dependency_source_version_unambiguous.snap](crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__missing_dependency_source_version_unambiguous.snap)
- [crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__missing_dependency_version_dynamic.snap](crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__missing_dependency_version_dynamic.snap)
- [crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__missing_dependency_version_unambiguous.snap](crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__missing_dependency_version_unambiguous.snap)
- [crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__source_direct_has_subdir.snap](crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__source_direct_has_subdir.snap)
- [crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__source_direct_no_subdir.snap](crates/uv-lock/src/lock/snapshots/uv_lock__lock__tests__source_direct_no_subdir.snap)
- [crates/uv-resolver-types/src/distribution.rs](crates/uv-resolver-types/src/distribution.rs)
- [crates/uv-resolver-types/src/lib.rs](crates/uv-resolver-types/src/lib.rs)
- [crates/uv-resolver-types/src/output.rs](crates/uv-resolver-types/src/output.rs)
- [crates/uv-resolver-types/src/universal_marker.rs](crates/uv-resolver-types/src/universal_marker.rs)
- [crates/uv-resolver/src/fork_indexes.rs](crates/uv-resolver/src/fork_indexes.rs)
- [crates/uv-resolver/src/fork_urls.rs](crates/uv-resolver/src/fork_urls.rs)
- [crates/uv-resolver/src/resolution/display.rs](crates/uv-resolver/src/resolution/display.rs)
- [crates/uv-resolver/src/resolution/mod.rs](crates/uv-resolver/src/resolution/mod.rs)
- [crates/uv-resolver/src/resolution/output.rs](crates/uv-resolver/src/resolution/output.rs)
- [crates/uv-resolver/src/resolution/requirements_txt.rs](crates/uv-resolver/src/resolution/requirements_txt.rs)
- [crates/uv-resolver/src/resolver/resolution.rs](crates/uv-resolver/src/resolver/resolution.rs)
- [crates/uv/tests/project/export.rs](crates/uv/tests/project/export.rs)

</details>



This document describes the lockfile system in **uv**, focusing on the `uv.lock` file format, the universal resolution mechanism, lockfile generation and validation processes, export formats such as `requirements.txt`, `pylock.toml`, and SBOM (CycloneDX), and the core `Lock` struct. Lockfiles enable deterministic, reproducible package installations by precisely recording resolved package versions, sources, and cryptographic hashes.

For dependency resolution mechanics that yield these lockfiles, see [3. Dependency Resolution](). For installation usage of lockfiles, consult [5. Installation System](). For project command interactions involving locking, see [7.1 Project Commands]().

---

## 7.2.1 Lockfile Format (`uv.lock`)

The `uv.lock` file is a **versioned TOML document** that fully encodes the dependency graph of a project with exact package versions, their sources (registries, git, local paths, virtual), environment markers, and hashes. Versioned locking ensures compatibility and predictable updates between different `uv` releases.

### Format Example

```toml
version = 1
revision = 5
requires-python = ">=3.12"

[options]
exclude-newer = "2024-03-25T00:00:00Z"

[[package]]
name = "anyio"
version = "3.7.0"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "idna" },
    { name = "sniffio" },
]
sdist = { url = "...", hash = "sha256:...", size = 142737, upload-time = "..." }
wheels = [
    { url = "...", hash = "sha256:...", size = 80873, upload-time = "..." },
]
```

### Key Sections and Their Roles

| Section               | Purpose                                                                                               |
|-----------------------|-----------------------------------------------------------------------------------------------------|
| `version`             | Lockfile schema major version (currently `1`) [crates/uv-lock/src/lock/mod.rs:97-98](). |
| `revision`            | Lockfile schema minor revision for backward-compatible changes (currently `5`) [crates/uv-lock/src/lock/mod.rs:123-132](). |
| `requires-python`     | The Python version constraint for the entire resolved lock graph [crates/uv-lock/src/lock/mod.rs:41](). |
| `[options]`           | Stores resolution options such as `exclude-newer` timestamps [crates/uv-lock/src/lock/mod.rs:22-29](). |
| `[[package]]`         | Array of package entries, fully describing each dependency with metadata, dependencies, hashes, etc. [crates/uv-lock/src/lock/mod.rs:41](). |

Packages may also contain optional fields detailing metadata (`provides-extras`), and optional dependencies. Source references encode whether the package comes from PyPI, Git, a local path, or is a virtual (project) package.

### Package Entry Details

Each package entry contains:
- **Identification:** name, version, and source of the distribution (`registry`, `git`, `path`, `virtual`, or workspace) [crates/uv-lock/src/lock/mod.rs:41]().
- **Dependencies:** List of dependencies specifying names plus optional environment markers [crates/uv-lock/src/lock/mod.rs:41]().
- **Distributions:** Source distribution (`sdist`) and wheel files with their URLs, hashes, sizes, and upload times [crates/uv-lock/src/lock/mod.rs:41]().
- **Metadata:** Static info such as `requires-dist` declarations and `provides-extras` [crates/uv-lock/src/lock/mod.rs:94-98]().

### Lockfile Versioning Details

- `VERSION` (major) is currently `1` [crates/uv-lock/src/lock/mod.rs:97-98](). A mismatch is fatal and causes parsing rejection [crates/uv-lock/src/lock/mod.rs:101-121]().
- `REVISION` (minor) is currently `5`, with history [crates/uv-lock/src/lock/mod.rs:123-132]().

### Lockfile Parsing and Generation Highlights

- Lockfiles use fast serialization with specialized TOML writers and canonical parsing [crates/uv-lock/src/lock/mod.rs:86-93]().
- `Lock::from_resolution()` transforms a dense `ResolverOutput` graph into a normalized lockfile structure.
- Internally, packages are indexed by `PackageId` with highly optimized hash maps for $O(1)$ lookups during graph traversals [crates/uv-lock/src/lock/mod.rs:1-81]().

```mermaid
graph TD
    Lock["Lock"] --> Version["version: u32"]
    Lock --> Revision["revision: u32"]
    Lock --> RequiresPython["requires_python: RequiresPython"]
    Lock --> Options["options: ResolverOptions"]
    Lock --> Packages["packages: Vec<Package>"]

    Package["Package"] --> PackageId["id: PackageId"]
    Package --> Dependencies["dependencies: Vec<Dependency>"]
    Package --> Wheels["wheels: Vec<Wheel>"]
    Package --> Sdist["sdist: Option<SourceDist>"]

    PackageId --> PkgName["name: PackageName"]
    PackageId --> PkgVersion["version: Version"]
    PackageId --> PkgSource["source: Source"]

    Dependency --> DepName["package_id: PackageId"]
    Dependency --> DepMarker["complexified_marker: UniversalMarker"]

    Wheel --> WheelUrl["url: UrlString"]
    Wheel --> WheelHash["hash: Option<HashDigest>"]
    Wheel --> WheelSize["size: Option<u64>"]
```
**Diagram: Lock Data Structure Components** [crates/uv-lock/src/lock/mod.rs:1-80](), [crates/uv/tests/lock/lock.rs:125-166]()

Sources:
[crates/uv-lock/src/lock/mod.rs:1-132](), [crates/uv/tests/lock/lock.rs:125-166]()

---

## 7.2.2 Universal Resolution and Environment Markers

`uv` implements **universal resolution**, enabling a single `uv.lock` to simultaneously represent dependencies for multiple platforms, OS variants, Python versions, and architectures.

- Lockfiles store **environment markers** as `UniversalMarker` instances, representing conditional dependencies [crates/uv-resolver-types/src/universal_marker.rs:27-95]().
- Predefined static marker groups partition the lockfile by platform/architecture [crates/uv-lock/src/lock/mod.rs:140-161]().

```mermaid
graph LR
    subgraph "Universal Markers Partition"
        Linux["LINUX_MARKERS"]
        Windows["WINDOWS_MARKERS"]
        Mac["MAC_MARKERS"]
        Android["ANDROID_MARKERS"]
        Arm["ARM_MARKERS"]
    end

    Linux --> PkgA["PackageA (Linux)"]
    Windows --> PkgB["PackageB (Windows)"]
    Mac --> PkgC["PackageC (MacOS)"]
    Android --> PkgD["PackageD (Android)"]
    Arm --> PkgE["PackageE (ARM)"]
```
**Diagram: Universal Marker Partitioning of Lockfile** [crates/uv-lock/src/lock/mod.rs:140-161]()

Sources:
[crates/uv-lock/src/lock/mod.rs:140-161](), [crates/uv-resolver-types/src/universal_marker.rs:27-95]()

---

## 7.2.3 Lock Data Structure and In-Memory Representation

The main API struct is `Lock`, which holds lockfile version and revision info, the full package list forming the resolved dependency graph, indexes for quick lookup by package ID, workspace member info, and resolution settings.

The following bridge diagram connects the natural language architecture of the lock system to exact code entities in `uv_lock` and `uv_resolver_types`.

```mermaid
graph TD
    ResolverOutputStruct["ResolverOutput (uv_resolver_types::ResolverOutput)"] -->|from_state| ResolutionState["Resolution State"]
    ResolutionState -->|Lock::from_resolution| LockStruct["Lock struct (crates/uv-lock/src/lock/mod.rs)"]
    LockStruct --> PackageMapModule["PackageMap (crates/uv-lock/src/lock/map.rs)"]
    LockStruct --> PackageStruct["Package (crates/uv-lock/src/lock/mod.rs)"]
    PackageStruct --> PackageIdIdent["PackageId"]
```
**Diagram: Code Entity Bridge for Lock Structures** [crates/uv-lock/src/lock/mod.rs:1-80](), [crates/uv-lock/src/lock/map.rs:1-10](), [crates/uv-resolver/src/resolution/output.rs:32-46]()

Sources:
[crates/uv-lock/src/lock/mod.rs:1-80](), [crates/uv-lock/src/lock/map.rs:1-10](), [crates/uv-resolver/src/resolution/output.rs:32-46]()

---

## 7.2.4 Lockfile Generation & Validation

### Generation

- The `ResolutionGraphBuilder` struct in `crates/uv-resolver/src/resolution/output.rs` builds the output graph from PubGrub resolution state [crates/uv-resolver/src/resolution/output.rs:32-46]().
- `Lock::from_resolution()` accepts the opaque `ResolverOutput` graph.
- Iterates over each resolved node to create a normalized `Package` record.

```mermaid
graph TD
    ResolverOutput["ResolverOutput (crates/uv-resolver)"] -->|from_state| LockFromResolution["Lock::from_resolution()"]
    LockFromResolution --> IterateNodes["Iterate graph nodes"]
    IterateNodes --> BuildPackage["Build Package from node"]
    BuildPackage --> AddDependencies["Add dependencies to Package"]
    AddDependencies --> CollectPackages["Collect all Package structs"]
    CollectPackages --> BuildIndex["Build package ID hash map"]
    BuildIndex --> FinalLock["Return assembled Lock"]
```
**Diagram: Lock Creation Code Flow** [crates/uv-lock/src/lock/mod.rs](), [crates/uv-resolver/src/resolution/output.rs:32-46]()

### Validation

- Lockfile parsing is strict about the `version` and `revision` [crates/uv-lock/src/lock/mod.rs:101-121]().
- It warns or errors on unsupported schema versions or TOML deserialization problems [crates/uv-lock/src/lock/mod.rs:101-121]().
- Lockfile validation includes verifying package metadata consistency with source distributions.

Sources:
[crates/uv-lock/src/lock/mod.rs:101-121](), [crates/uv-resolver/src/resolution/output.rs:32-46]()

---

## 7.2.5 Exports

`uv` provides multiple export formats from the lockfile data to support various workflows and external tools:

### `requirements.txt` Export

- Flatten the resolved dependency graph into a pip-compatible requirements list [crates/uv-lock/src/lock/export/mod.rs:54-70]().
- Includes exact pinned versions and cryptographic hashes (`--hash=sha256:...`) [crates/uv/tests/project/export.rs:171-182]().
- Implemented with `RequirementsTxtExport` [crates/uv-lock/src/lock/mod.rs:75-75]().

### `pylock.toml` Export (PEP 751)

- Exports lock data in a format consistent with PEP 751 (`pylock.toml`) [crates/uv-lock/src/lock/export/pylock_toml.rs:1-50]().
- Validates requirements like no duplicated packages, all hashes present, and compatible source URLs [crates/uv-lock/src/lock/export/pylock_toml.rs:65-164]().
- Uses the `PylockToml` struct and error types `PylockTomlError`, `PylockTomlErrorKind` [crates/uv-lock/src/lock/mod.rs:76-78]().

### CycloneDX SBOM Export

- Generates a CycloneDX Software Bill Of Materials (SBOM) in JSON format via `cyclonedx_json` [crates/uv-lock/src/lock/export/cyclonedx_json.rs]().
- Includes package URLs, hashes, and metadata suitable for compliance and security tooling.

Sources:
[crates/uv-lock/src/lock/mod.rs:75-78](), [crates/uv-lock/src/lock/export/pylock_toml.rs:1-164](), [crates/uv/tests/project/export.rs:171-182](), [crates/uv-lock/src/lock/export/mod.rs:54-70]()

---

## 7.2.6 Lock Visualization and Resolution Bridge

### Tree Visualization

- The `TreeDisplay` struct supports rendering the entire lock as a human-readable dependency tree with control over depth, deduplication, and output format [crates/uv-lock/src/lock/tree.rs:1-50]().
- Implements BFS traversal of the lock dependency graph using `petgraph`.

### Installation Bridge

- The `Installable` trait (`crates/uv-lock/src/lock/installable.rs`) abstracts entities that can be installed from a lockfile [crates/uv-lock/src/lock/installable.rs:1-40]().
- `Lock` implements conversion to a `Resolution` graph, dynamically evaluated against platform tags and marker environments.

Sources:
[crates/uv-lock/src/lock/tree.rs:1-50](), [crates/uv-lock/src/lock/installable.rs:1-40]()

---

## 7.2.7 The `Lock` Struct (Core Data Type)

The central data structure representing the locked dependency graph and associated metadata is defined in `crates/uv-lock/src/lock/mod.rs`:

- Manages serialization/deserialization of the lockfile format [crates/uv-lock/src/lock/serialize.rs:1-40]().
- Provides fast mappings from package IDs to package entries [crates/uv-lock/src/lock/mod.rs:1-80]().
- Exposes APIs for querying roots, workspace members, and defaults.

Sources:
[crates/uv-lock/src/lock/mod.rs:1-80](), [crates/uv-lock/src/lock/serialize.rs:1-40]()

---

## Summary

The `uv.lock` system is the cornerstone for deterministic Python project management in **uv**. It combines:
- A carefully versioned TOML format storing complete dependency state [crates/uv-lock/src/lock/mod.rs:97-132]().
- Universal resolution with environment marker support for OS/Python/architecture variation [crates/uv-lock/src/lock/mod.rs:140-161]().
- High-performance in-memory structures (`Lock`, `Package`, `PackageId`) [crates/uv-lock/src/lock/mod.rs:1-80]().
- Rich export functionality (`requirements.txt`, `pylock.toml`, CycloneDX SBOM) [crates/uv-lock/src/lock/mod.rs:75-78]().

Sources:  
[crates/uv-lock/src/lock/mod.rs:1-160]()  
[crates/uv-lock/src/lock/tree.rs:1-50]()  
[crates/uv-lock/src/lock/export/pylock_toml.rs:1-177]()  
[crates/uv-resolver/src/resolution/output.rs:32-46]()

---

# Page: Dependency Operations

# Dependency Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-distribution-types/src/requirement.rs](crates/uv-distribution-types/src/requirement.rs)
- [crates/uv-distribution/Cargo.toml](crates/uv-distribution/Cargo.toml)
- [crates/uv-distribution/src/lib.rs](crates/uv-distribution/src/lib.rs)
- [crates/uv-distribution/src/metadata/build_requires.rs](crates/uv-distribution/src/metadata/build_requires.rs)
- [crates/uv-distribution/src/metadata/lowering.rs](crates/uv-distribution/src/metadata/lowering.rs)
- [crates/uv-distribution/src/metadata/mod.rs](crates/uv-distribution/src/metadata/mod.rs)
- [crates/uv-distribution/src/metadata/requires_dist.rs](crates/uv-distribution/src/metadata/requires_dist.rs)
- [crates/uv-environment-operations/src/sync.rs](crates/uv-environment-operations/src/sync.rs)
- [crates/uv-git-types/src/lib.rs](crates/uv-git-types/src/lib.rs)
- [crates/uv-project-commands/src/add.rs](crates/uv-project-commands/src/add.rs)
- [crates/uv-requirements-txt/src/snapshots/uv_requirements_txt__test__line-endings-whitespace.txt.snap](crates/uv-requirements-txt/src/snapshots/uv_requirements_txt__test__line-endings-whitespace.txt.snap)
- [crates/uv-requirements-txt/src/snapshots/uv_requirements_txt__test__parse-whitespace.txt.snap](crates/uv-requirements-txt/src/snapshots/uv_requirements_txt__test__parse-whitespace.txt.snap)
- [crates/uv-resolve-operations/Cargo.toml](crates/uv-resolve-operations/Cargo.toml)
- [crates/uv-resolve-operations/src/error.rs](crates/uv-resolve-operations/src/error.rs)
- [crates/uv-resolve-operations/src/lib.rs](crates/uv-resolve-operations/src/lib.rs)
- [crates/uv-tool-commands/src/requirements.rs](crates/uv-tool-commands/src/requirements.rs)
- [crates/uv-workspace/src/pyproject.rs](crates/uv-workspace/src/pyproject.rs)
- [crates/uv-workspace/src/workspace.rs](crates/uv-workspace/src/workspace.rs)

</details>



This page documents the technical machinery responsible for dependency addition, removal, upgrades, source resolution, and dependency group management in `uv`. It covers how user actions map to metadata mutations in `pyproject.toml` or PEP 723 inline script headers, as well as the internal structures used to manipulate TOML documents safely while preserving structure and comments.

## Overview

Dependency operations in `uv` operate across two primary execution contexts:

| Context | Configuration File | Lock Target | Environment |
|---|---|---|---|
| **Project** | `pyproject.toml` `[crates/uv-workspace/src/pyproject.rs:1-94]()` | `uv.lock` | `.venv/` or managed environment `[crates/uv-workspace/src/workspace.rs:37-46]()` |
| **Script** | Inline PEP 723 metadata | Optional `{script}.lock` | Cached script environment |

Both contexts utilize shared underlying crates for requirements parsing, index lookups, TOML mutation, and version resolution.

### Natural Language to Code Entity Mapping: Dependency Flow

The following diagram bridges the user's intent (natural language commands) to the specific code entities responsible for processing them.

Title: Dependency Operation Data Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AddCmd[""uv add httpx""]
        RemoveCmd[""uv remove httpx""]
        UpgradeCmd[""uv upgrade httpx""]
        SyncCmd[""uv sync""]
    end
    
    subgraph "CodeEntitySpace_uv_workspace"
        PyProjectMut["PyProjectTomlMut"]
        AddDep["add_dependency"]
        RemoveDep["remove_dependency"]
    end
    
    subgraph "CodeEntitySpace_uv_pep508"
        Req["Requirement"]
        VerbatimUrl["VerbatimUrl"]
    end
    
    subgraph "Filesystem"
        PyProject["pyproject.toml"]
        LockFile["uv.lock"]
        Pep723["script.py (PEP 723)"]
    end
    
    AddCmd --> PyProjectMut
    RemoveCmd --> PyProjectMut
    
    PyProjectMut --> Req
    Req --> VerbatimUrl
    
    PyProjectMut --> PyProject
    PyProjectMut --> Pep723
```

Sources: `[crates/uv-workspace/src/pyproject.rs:1-187]()`, `[crates/uv-workspace/src/workspace.rs:1-165]()`, `[crates/uv-distribution/src/metadata/lowering.rs:1-164]()`

---

## Add and Remove Operations

The `uv add` and `uv remove` commands provide the primary interface for modifying project dependencies. These commands parse requirements, update configuration files, and invoke the solver.

### TOML Mutation via PyProjectTomlMut

The `PyProjectTomlMut` struct encapsulates the mutable representation of a `pyproject.toml` file while preserving comments and formatting. It wraps a `toml_edit::DocumentMut` and allows safe modifications of dependencies, sources, workspace members, and related metadata `[crates/uv-workspace/src/pyproject.rs:1-187]()`. This struct is central for commands like `uv add` and `uv remove` that modify the project's dependencies by directly manipulating `pyproject.toml` while keeping human-friendly layout intact.

Mutation errors are handled via a dedicated `PyprojectTomlError` enum covering parse, serialization, and logical errors such as malformed dependencies or ambiguous updates `[crates/uv-workspace/src/pyproject.rs:43-61]()`. Additionally, index location comparisons for sources utilize helper functions that normalize location equality checks with path canonicalization and URL normalization, ensuring that logically identical index URLs or paths compare equal during TOML mutation and dependency reconciliation.

Sources: `[crates/uv-workspace/src/pyproject.rs:43-61]()`, `[crates/uv-workspace/src/workspace.rs:1-165]()`

### Version Bound Generation

When adding a package without an explicit version constraint, `uv` automatically generates version specifiers to constrain to reasonable version ranges based on the resolved version and the specified `AddBoundsKind`.

`AddBoundsKind` is an enum that controls this bounding behavior with the following variants:

| Bound Kind | Description | Generated Specifier Example |
|---|---|---|
| `Lower` | Only a lower bound, e.g., `>=1.2.3`. (default) | `>=1.2.3` |
| `Major` | Semver caret-style bound, e.g., `>=1.2.3,<2.0.0` | `>=1.2.3, <2.0.0` |
| `Minor` | Semver tilde-style bound, e.g., `>=1.2.3,<1.3.0` | `>=1.2.3, <1.3.0` |
| `Exact` | Exact version pinning, e.g., `==1.2.3` | `==1.2.3` |

The logic to generate `Major` and `Minor` bounds handles leading zeroes in the version release segments to produce correct semantic versioning bounds even for `0.x` versions, respecting Python package versioning norms.

Sources: `[crates/uv-workspace/src/pyproject.rs:1-187]()`, `[crates/uv-workspace/src/workspace.rs:1-165]()`

---

## Source Specifications

`uv` supports diverse source types beyond the PyPI registry for dependencies, including Git repositories, local filesystem paths, direct URLs to wheels, and more. These are specified under `tool.uv.sources` or inline in script metadata `[crates/uv-workspace/src/pyproject.rs:1-8]()` and lowered via `LoweredRequirement` `[crates/uv-distribution/src/metadata/lowering.rs:33-35]()`.

To handle such complex source-based resolution, several specialized resolver workflows and structures are implemented:
- `LoweredRequirement`: Combines `project.dependencies` or `project.optional-dependencies` with `tool.uv.sources` `[crates/uv-distribution/src/metadata/lowering.rs:44-60]()`.
- `RequiresDist`: Manages metadata and dependency resolution for projects and workspaces `[crates/uv-distribution/src/metadata/requires_dist.rs:20-27]()`.

### Natural Language to Code Entity Mapping: Distribution Types

Title: Distribution Types Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PyPIPkg["httpx (Registry)"]
        GitPkg["git+https://github.com/..."]
        LocalPkg["./my-pkg (Path)"]
        DirectUrl["https://example.com/pkg.whl"]
    end

    subgraph "CodeEntitySpace_uv_distribution_types"
        Dist["Dist"]
        BuiltDist["BuiltDist"]
        SourceDist["SourceDist"]
        RegistryBuilt["RegistryBuiltDist"]
        PathBuilt["PathBuiltDist"]
        GitPathBuilt["GitPathBuiltDist"]
        DirectUrlBuilt["DirectUrlBuiltDist"]
    end

    PyPIPkg --> RegistryBuilt
    GitPkg --> GitPathBuilt
    LocalPkg --> PathBuilt
    DirectUrl --> DirectUrlBuilt

    RegistryBuilt --> BuiltDist
    PathBuilt --> BuiltDist
    GitPathBuilt --> BuiltDist
    DirectUrlBuilt --> BuiltDist
    BuiltDist --> Dist
```

Sources: `[crates/uv-distribution/src/lib.rs:1-27]()`, `[crates/uv-distribution/src/metadata/lowering.rs:1-164]()`

---

## Upgrade and Package Options

Dependency addition and synchronization interact closely with upgrade strategies and reinstallation policies.

### Upgrade Strategies

`uv` supports distinct `UpgradeStrategy` variants governing whether existing locked versions are respected or ignored `[crates/uv-configuration/src/package_options.rs:130-144]()`:

| Strategy | Behavior |
|---|---|
| `None` | Default; prefers to use pinned versions in the existing lockfile, no upgrades. |
| `All` | Ignore existing pins; upgrade all packages to latest matching versions. |
| `Some` (Limited) | Upgrade specific packages or dependency groups given explicitly. |

The `Upgrade` struct wraps these strategies to communicate upgrade intent during commands like `uv add` or `uv upgrade` to the resolver `[crates/uv-configuration/src/package_options.rs:146-154]()`.

### Reinstallation Policies

The `Reinstall` enum governs when packages should be reinstalled during synchronization `[crates/uv-configuration/src/package_options.rs:10-23]()`:

| Variant | Description |
|---|---|
| `None` | Do not reinstall packages. |
| `All` | Reinstall all packages during sync. |
| `Packages` | Reinstall only specified packages, scoped via package names and filesystem paths. |

Sources: `[crates/uv-configuration/src/package_options.rs:1-183]()`, `[crates/uv-distribution/src/metadata/requires_dist.rs:1-182]()`

---

## Dependency Groups

`uv` supports named dependency groups, a PEP 735 mechanism allowing dependencies to be logically grouped (e.g., “dev”, “test”) `[crates/uv-normalize/src/group_name.rs:16-20]()`.

Key entities include:
- `GroupName`: A normalized representation of a group name, ensuring lowercase ASCII and consistent formatting `[crates/uv-normalize/src/group_name.rs:21-35]()`.
- `PipGroupName`: A variant compatible with pip’s indexing, allowing path-style prefixes `[crates/uv-normalize/src/group_name.rs:112-117]()`.
- `DefaultGroups`: Represents either the literal `"all"` or an explicit list of default dependency groups `[crates/uv-normalize/src/group_name.rs:175-182]()`.

Sources: `[crates/uv-normalize/src/group_name.rs:1-224]()`, `[crates/uv-workspace/src/pyproject.rs:1-187]()`

---

## PEP 723 Script Dependencies

For standalone Python scripts (PEP 723), dependencies are embedded directly inside inline script metadata blocks. The `uv-scripts` crate processes these inline blocks, extracting dependency requirements and environment specifications. Dependencies and sources in these blocks often reference relative paths, which `uv` resolves relative to the containing script’s parent directory.

Sources: `[crates/uv-workspace/src/pyproject.rs:1-187]()`, `[crates/uv-distribution/src/metadata/requires_dist.rs:1-182]()`

---

## Additional Diagrams and Mappings

### Diagram: Dependency Operations in the `uv` Workspace Crate

Title: Workspace Dependency Operations Structure

```mermaid
graph LR
    PyProjectMut["PyProjectTomlMut"]
    AddDep["add_dependency"]
    RemoveDep["remove_dependency"]
    DependencyType["DependencyType"]
    SourceSpec["Sources"]
    TOMLDoc["toml_edit::DocumentMut"]

    UserAction["UserCommands"]
    PyProjectFile["pyproject.toml"]

    UserAction --> PyProjectMut
    PyProjectMut --> AddDep
    PyProjectMut --> RemoveDep
    PyProjectMut --> TOMLDoc
    PyProjectMut --> SourceSpec
    PyProjectMut --> PyProjectFile
```

Sources: `[crates/uv-workspace/src/pyproject.rs:1-187]()`, `[crates/uv-workspace/src/workspace.rs:1-165]()`

---

### Diagram: Upgrade Strategy Data Flow

Title: Upgrade Strategy Flow

```mermaid
graph TD
    Upgrade["Upgrade"]
    UpgradeStrategy["UpgradeStrategy"]
    Resolution["Resolution"]
    LockedPins["LockedPins"]
    UserInput["UserInput"]
    RequirementFilter["RequirementFilter"]

    UserInput --> UpgradeStrategy
    UpgradeStrategy --> RequirementFilter
    LockedPins --> RequirementFilter
    RequirementFilter --> Resolution
```

Sources: `[crates/uv-configuration/src/package_options.rs:130-183]()`, `[crates/uv-workspace/src/workspace.rs:1-165]()`

---

## Summary

`uv` implements sophisticated dependency operations covering the full workflow of adding, removing, upgrading, and pinning packages, targeting robust TOML mutation and safe metadata preservation in project manifests.

Sources: `[crates/uv-workspace/src/pyproject.rs:1-187]()`, `[crates/uv-workspace/src/workspace.rs:1-165]()`, `[crates/uv-distribution/src/metadata/lowering.rs:1-164]()`

---

# Page: Workspace Support

# Workspace Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-distribution/Cargo.toml](crates/uv-distribution/Cargo.toml)
- [crates/uv-distribution/src/lib.rs](crates/uv-distribution/src/lib.rs)
- [crates/uv-distribution/src/metadata/build_requires.rs](crates/uv-distribution/src/metadata/build_requires.rs)
- [crates/uv-distribution/src/metadata/lowering.rs](crates/uv-distribution/src/metadata/lowering.rs)
- [crates/uv-distribution/src/metadata/mod.rs](crates/uv-distribution/src/metadata/mod.rs)
- [crates/uv-distribution/src/metadata/requires_dist.rs](crates/uv-distribution/src/metadata/requires_dist.rs)
- [crates/uv-lock/src/lock/export/metadata.rs](crates/uv-lock/src/lock/export/metadata.rs)
- [crates/uv-workspace-commands/Cargo.toml](crates/uv-workspace-commands/Cargo.toml)
- [crates/uv-workspace-commands/src/dir.rs](crates/uv-workspace-commands/src/dir.rs)
- [crates/uv-workspace-commands/src/environment.rs](crates/uv-workspace-commands/src/environment.rs)
- [crates/uv-workspace-commands/src/lib.rs](crates/uv-workspace-commands/src/lib.rs)
- [crates/uv-workspace-commands/src/list.rs](crates/uv-workspace-commands/src/list.rs)
- [crates/uv-workspace-commands/src/metadata.rs](crates/uv-workspace-commands/src/metadata.rs)
- [crates/uv-workspace/src/pyproject.rs](crates/uv-workspace/src/pyproject.rs)
- [crates/uv-workspace/src/workspace.rs](crates/uv-workspace/src/workspace.rs)
- [crates/uv/tests/project/check.rs](crates/uv/tests/project/check.rs)
- [crates/uv/tests/workspace/workspace_metadata.rs](crates/uv/tests/workspace/workspace_metadata.rs)
- [docs/concepts/projects/init.md](docs/concepts/projects/init.md)
- [docs/concepts/projects/workspaces.md](docs/concepts/projects/workspaces.md)
- [docs/reference/internals/index.md](docs/reference/internals/index.md)
- [docs/reference/internals/metadata.md](docs/reference/internals/metadata.md)
- [docs/reference/internals/resolver.md](docs/reference/internals/resolver.md)

</details>



## Purpose and Scope

Workspace Support in `uv` implements Cargo-style monorepo functionality for Python projects. It enables multiple packages to co-exist in a single repository with shared dependency sources, unified dependency resolution, and workspace-wide operations. This page details the workspace discovery process, configuration, member management, metadata lowering within workspaces, and the `uv workspace` subcommands.

For lockfile format and generation, see [7.2 Lockfile Management](). For dependency operations within workspaces, see [7.3 Dependency Operations](). For project-level commands, see [7.1 Project Commands]().

Sources: [crates/uv-workspace/src/workspace.rs:1-12]()

---

## Workspace Architecture

The workspace system centers on the `Workspace` struct, which aggregates a map of workspace members discovered using filesystem traversal and glob expansions. These members are represented by the `WorkspaceMember` type, which can be either package members (with `project` metadata) or virtual workspace members (without `project` metadata).

Workspace discovery and loading is performed by the async function `Workspace::discover`, which takes a path and discovery options, then searches upwards for a workspace root directory containing a `pyproject.toml` with the `[tool.uv.workspace]` table, or falls back to a single-package implicit workspace if no explicit workspace is found.

### Workspace Discovery and Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        DIR["Current Directory"]
        UP["Search Upward"]
        ROOT_FS["Workspace Root Directory"]
        MEMB_GLOB["Member Glob Patterns"]
    end
    
    subgraph "Code Entity Space"
        DISC["Workspace::discover()"]
        OPTS["DiscoveryOptions"]
        PYP["PyProjectToml"]
        TWS["ToolUvWorkspace"]
        WM["WorkspaceMember"]
        WC["WorkspaceCache"]
    end

    DIR --> DISC
    UP --> DISC
    DISC --> OPTS
    DISC --> PYP
    PYP --> TWS
    TWS --> WM
    WM --> WC
    ROOT_FS -.-> PYP
    MEMB_GLOB -.-> TWS
```

- The discovery begins from the current directory or an explicitly provided path.
- Moves upward directory by directory searching for a `pyproject.toml`.
- Reads `pyproject.toml` into a `PyProjectToml` struct.
- Checks for the presence of `tool.uv.workspace` to identify workspace roots.
- Workspace member paths are expanded from glob patterns declared under `tool.uv.workspace.members`.
- Discovered members are loaded and validated into `WorkspaceMember`s.
- The result and members are cached via `WorkspaceCache` to avoid redundant I/O.

Sources: [crates/uv-workspace/src/workspace.rs:1-100](), [crates/uv-workspace/src/pyproject.rs:93-117]()

---

## Workspace Types and Discovery

### Workspace Root Discovery

`uv` determines the workspace root by upward searching starting at the current directory (or a user-specified `--project` directory). It reads each `pyproject.toml` in the parent directories and detects:

- An **explicit workspace root**, when `[tool.uv.workspace]` is present.
- An **implicit (virtual) workspace**, modeled as a single-project workspace if only `[project]` table exists.
- If no `pyproject.toml` is found before reaching root or a configured stop point, an error is returned.

The search respects a discovery option `stop_discovery_at` to avoid traversing beyond a boundary.

```mermaid
graph TD
    subgraph "Natural Language Space"
        START_NL["Start Directory Search"]
        CHECK_FILE_NL["Read Project Manifest"]
        IMPLICIT_NL["Single-Project Workspace"]
        EXPLICIT_NL["Multi-Project Workspace"]
        ERROR_NL["Missing Manifest Error"]
    end

    subgraph "Code Entity Space"
        START["Workspace::discover()"]
        CWD["CWD / --project path"]
        CHECK_FILE["PyProjectToml::from_string()"]
        HAS_PROJECT["PyProjectToml.project"]
        HAS_WORKSPACE["PyProjectToml.tool.uv.workspace"]
        IMPLICIT["VirtualProject::discover()"]
        EXPLICIT["Workspace"]
        PARENT["Path::parent()"]
        STOP["DiscoveryOptions.stop_discovery_at"]
        ERROR["WorkspaceError::MissingPyprojectToml"]
    end
    
    START_NL --> START
    START --> CWD
    CWD --> CHECK_FILE_NL
    CHECK_FILE_NL --> CHECK_FILE
    CHECK --> HAS_PROJECT
    HAS_PROJECT -->|Yes| HAS_WORKSPACE
    HAS_PROJECT -->|No| HAS_WORKSPACE
    HAS_WORKSPACE -->|Yes| EXPLICIT_NL
    HAS_WORKSPACE --> EXPLICIT
    HAS_WORKSPACE -->|No| HAS_PROJECT
    HAS_PROJECT -->|Yes, No Workspace| IMPLICIT_NL
    HAS_PROJECT --> IMPLICIT
    HAS_PROJECT -->|No, No Workspace| PARENT
    PARENT -->|Yes| STOP
    STOP -->|No| CWD
    STOP -->|Yes| ERROR_NL
    STOP --> ERROR
    PARENT -->|No| ERROR_NL
    PARENT --> ERROR
```

The `Workspace::discover()` method tries to load the `pyproject.toml` from the current directory, then proceeds upward if not found or if not a workspace root [crates/uv-workspace/src/workspace.rs:1-169]().

Sources: [crates/uv-workspace/src/workspace.rs:1-169]()

---

### Discovery Options

The `DiscoveryOptions` struct controls workspace root discovery and member discovery behavior:

| Option              | Type               | Description                                                     |
|---------------------|--------------------|-----------------------------------------------------------------|
| `stop_discovery_at` | `Option<PathBuf>`   | Directory path at which upward search stops (exclusive).         |
| `members`           | `MemberDiscovery`   | Strategy for member discovery (`All`, `Existing`, `None`).       |

The member discovery strategies influence how strictly members from globs are validated and whether non-existent members cause errors or are ignored.

Sources: [crates/uv-workspace/src/workspace.rs:1-56]()

---

### Member Discovery via Globs

Workspace members are declared in the workspace root's `pyproject.toml` under `tool.uv.workspace.members` as glob patterns like `"packages/*"`, `"apps/**/lib"`.

The discovery process consists of:
- Expanding those globs with `glob::glob()`.
- Filtering out excluded paths declared under `tool.uv.workspace.exclude`.
- Validating existence and presence of expected `pyproject.toml` files.
- Rejecting nested workspaces (workspace members that contain a `[tool.uv.workspace]`).

```mermaid
graph LR
    CONFIG["ToolUvWorkspace"]
    EXPAND["glob::glob()"]
    FILTER["Filter excluded paths"]
    VALIDATE["PyProjectToml::from_string()"]
    NEST_CHK["Reject nested workspaces"]
    MEMBERS["WorkspaceMembers"]
    
    CONFIG --> EXPAND
    EXPAND --> FILTER
    FILTER --> VALIDATE
    VALIDATE --> NEST_CHK
    NEST_CHK --> MEMBERS
```

The final set of members is cached inside `WorkspaceCache` for performance.

Sources: [crates/uv-workspace/src/workspace.rs:1-16](), [crates/uv-workspace/src/pyproject.rs:93-117]()

---

## Core Types and Structures

### Workspace

The principal type representing a workspace is `Workspace`. It encapsulates:

- `install_path`: the path root where the workspace was discovered.
- `packages`: a map from package names (`PackageName`) to `WorkspaceMember` instances.
- Methods for accessing workspace metadata, members, and the root `pyproject.toml`.

Sources: [crates/uv-workspace/src/workspace.rs:1-120]()

---

### WorkspaceMember

Members are represented by the `WorkspaceMember` enum, which distinguishes:

- **Package Members**: Members with a valid `[project]` table (i.e., a valid Python project).
- **Virtual Members**: Virtual workspace members which lack the `[project]` table, used to represent roots or non-package projects.

`WorkspaceMember` references `PyProjectToml` representing the member's manifest as well as its root directory.

Sources: [crates/uv-workspace/src/workspace.rs:1-100](), [crates/uv-workspace/src/pyproject.rs:93-125]()

---

### WorkspaceCache

To optimize workspace discovery, `uv` implements a caching layer `WorkspaceCache` which stores discovered workspaces by root and members by path.

- The cache avoids re-reading `pyproject.toml` files multiple times.
- It caches both successful workspace discovery results and errors to propagate consistent failures.
- Uses `OnceMap` and `Arc` types internally for thread-safe caching.

Sources: [crates/uv-workspace/src/workspace.rs:1-163]()

---

## Configuration

### Workspace Configuration in `pyproject.toml`

Workspace configuration happens in the `[tool.uv.workspace]` table of the root `pyproject.toml` file.

Example:

```toml
[tool.uv.workspace]
members = ["packages/*", "apps/*"]
exclude = ["packages/excluded"]
```

- `members`: Glob patterns defining which directories are workspace members.
- `exclude`: List of member paths to exclude from discovery.

Shared dependency sources for workspace members can be declared under `[tool.uv.sources]` to define dependencies common to all workspace packages.

Sources: [crates/uv-workspace/src/pyproject.rs:1-100]()

---

### Workspace Sources

`tool.uv.sources` allows workspace authors to configure dependency sources for packages, e.g., Git repositories, local paths, or workspace-relative references.

Key source types include:

| Source Type      | TOML Field Example                | Description                                    |
|------------------|---------------------------------|------------------------------------------------|
| Workspace        | `{ workspace = true }`           | Dependency resolved within the same workspace. |
| Workspace Path   | `{ workspace = "../other" }`     | Dependency in a different workspace by path.  |
| Git              | `{ git = "https://..." }`        | Dependency from a Git repository.               |
| Path             | `{ path = "./local" }`           | Local directory dependency.                      |
| Url              | `{ url = "https://..." }`        | Direct distribution URL.                         |

The workspace lowering logic enforces constraints that workspace members must only depend on workspace sources for other workspace packages, rejecting non-workspace sources for workspace members.

Sources: [crates/uv-workspace/src/pyproject.rs:1-110](), [crates/uv-distribution/src/metadata/lowering.rs:61-154]()

---

## Workspace Operations and Subcommands

### Workspace Subcommands Overview

`uv` supports these key subcommands under the `uv workspace` namespace:

| Command              | Description                                      | Stability       |
|----------------------|------------------------------------------------|-----------------|
| `uv workspace list`   | Lists all workspace members (optionally shows paths) | Stable          |
| `uv workspace dir`    | Prints the workspace root directory path       | Stable          |
| `uv workspace metadata` | Exports comprehensive JSON metadata including dependency graph and module ownership | Preview         |
| `uv workspace list-scripts` | Lists all PEP 723 scripts in workspace members | Preview         |

Sources: [crates/uv/tests/workspace/workspace_metadata.rs:1-128]()

---

### Workspace Metadata and Module Owners

The `uv workspace metadata` command generates a rich JSON report with:

- Dependency graph for every workspace member.
- Ownership map of Python modules to packages ("module owners").
- SBOM (software bill of materials) data.

The metadata command performs discovery, executes a lock operation to resolve dependencies for the workspace, and invokes specialized collectors to compute module ownership.

```mermaid
graph TD
    CMD["uv workspace metadata"]
    DISC["VirtualProject::discover()"]
    LOCK["LockOperation::execute()"]
    MD_TARGET["metadata_for_target()"]
    OWNERS["collect_module_owners()"]
    OUTPUT["Structured JSON"]

    CMD --> DISC
    DISC --> LOCK
    LOCK --> MD_TARGET
    MD_TARGET --> OWNERS
    OWNERS --> OUTPUT
```

When passed `--sync`, the module owners collect imports from the active interpreter environment. The JSON output is streamed to support large workspaces efficiently.

Sources: [docs/reference/internals/metadata.md:1-121]()

---

### Dependency Resolution and Syncing in Workspaces

`uv` performs **universal resolution** across the whole workspace, resulting in a single `uv.lock` file.

The process:

1. Collects all dependencies from all workspace member's `[project.dependencies]` and `[project.optional-dependencies]`.
2. Applies `tool.uv.sources` from the workspace root globally, but allows members to override sources locally.
3. Validates that workspace members use workspace sources for dependencies on other members.
4. Default dependency groups declared at the workspace root are not automatically included when synchronizing or exporting a specific workspace member unless the member explicitly requests them.

This ensures consistent dependency management and avoids conflicts or ambiguous resolutions caused by partially declared sources.

Sources: [crates/uv-workspace/src/pyproject.rs:1-100](), [crates/uv-distribution/src/metadata/lowering.rs:61-154](), [crates/uv-distribution/src/metadata/requires_dist.rs:104-182]()

---

## Error Handling

### Common Workspace Errors

| Error Variant          | Condition                                                                             |
|------------------------|---------------------------------------------------------------------------------------|
| `MissingPyprojectToml` | A directory expected as a workspace member does not contain a `pyproject.toml`.       |
| `NestedWorkspace`      | A workspace member contains its own `[tool.uv.workspace]` indicating nested workspaces.|
| `DuplicatePackage`     | Two different members declare the same `project.name` which is forbidden.              |
| `MissingName`          | A `pyproject.toml` uses `[project]` but omits the required `project.name` field.      |
| `MissingVersion`       | A project manifest lacks `project.version` and doesn't dynamically provide it.         |

Errors are surfaced at workspace discovery time to ensure workspace integrity.

Sources: [crates/uv-workspace/src/workspace.rs:1-150](), [crates/uv-workspace/src/pyproject.rs:43-61]()

---

## Implementation Details

### Member Validation Logic

`uv` enforces workspace constraints during discovery and validation:

- Any given member path must contain a valid `pyproject.toml`.
- Upward discovery halts at `pyproject.toml`s that belong to intermediate projects to avoid improperly nesting.
- Nested workspaces are explicitly rejected: members must not declare their own `[tool.uv.workspace]`.
- Duplicate package names across members cause errors.
- Members can be virtual (no `[project]`), typically for workspace roots that are not packages themselves.

Sources: [crates/uv-workspace/src/workspace.rs:1-180]()

### PEP 723 Script Discovery

When listing workspace scripts (`uv workspace list --scripts`), `uv` traverses the workspace root looking for Python files with valid inline PEP 723 metadata. The traversal respects:

- Ignore files such as `.gitignore`.
- Filters out hidden repository internal directories such as `.git`, `.venv`.
- Ignores the global uv cache directory to avoid expensive scanning.

Sources: [crates/uv-workspace/src/workspace.rs:1-100]()

---

# Summary Diagram: Natural Language to Core Types in Workspace Support

```mermaid
graph LR
    NL_Usr["User: CLI executes<br/>workspace subcommand"]
    NL_WorkspaceCfg["Workspace config:<br/>- tool.uv.workspace<br/>- tool.uv.sources"]
    NL_MemberDiscovery["Discover members with globs"]
    NL_WkspRootSearch["Find workspace root by<br/>searching pyproject.toml upward"]

    Code_Workspace["Workspace"]
    Code_WorkspaceMember["WorkspaceMember"]
    Code_Cache["WorkspaceCache"]
    Code_Discovery["Workspace::discover()"]
    Code_PyProject["PyProjectToml"]
    Code_DiscoveryOpts["DiscoveryOptions"]
    Code_Sources["ToolUvSources"]
    Code_ToolUvWorkspace["ToolUvWorkspace"]

    NL_Usr --> Code_Discovery
    NL_WkspRootSearch --> Code_Discovery
    NL_MemberDiscovery --> Code_Discovery
    NL_WorkspaceCfg --> Code_PyProject

    Code_Discovery -->|Reads| Code_PyProject
    Code_PyProject --> Code_ToolUvWorkspace
    Code_ToolUvWorkspace --> Code_WorkspaceMember
    Code_WorkspaceMember --> Code_Cache
    Code_DiscoveryOpts --> Code_Discovery
    Code_Discovery --> Code_Workspace
```

This diagram connects the typical user's view and conceptual workspace entities to their primary code implementations, illustrating data flow from configuration through discovery to in-memory workspace representation.

Sources: [crates/uv-workspace/src/workspace.rs:1-163](), [crates/uv-workspace/src/pyproject.rs:1-117]()

---

# End of Workspace Support documentation.

---

# Page: Pip-Compatible Interface

# Pip-Compatible Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [STYLE.md](STYLE.md)
- [crates/uv/tests/build/build.rs](crates/uv/tests/build/build.rs)
- [crates/uv/tests/lock/lock.rs](crates/uv/tests/lock/lock.rs)
- [crates/uv/tests/lock_scenarios/lock_conflict.rs](crates/uv/tests/lock_scenarios/lock_conflict.rs)
- [crates/uv/tests/pip/pip_sync.rs](crates/uv/tests/pip/pip_sync.rs)
- [crates/uv/tests/pip_compile/pip_compile.rs](crates/uv/tests/pip_compile/pip_compile.rs)
- [crates/uv/tests/pip_install/pip_install.rs](crates/uv/tests/pip_install/pip_install.rs)
- [crates/uv/tests/project/edit.rs](crates/uv/tests/project/edit.rs)
- [crates/uv/tests/project/run.rs](crates/uv/tests/project/run.rs)
- [crates/uv/tests/sync/sync.rs](crates/uv/tests/sync/sync.rs)
- [crates/uv/tests/tool/tool_install.rs](crates/uv/tests/tool/tool_install.rs)
- [crates/uv/tests/tool/tool_run.rs](crates/uv/tests/tool/tool_run.rs)
- [docs/concepts/projects/build.md](docs/concepts/projects/build.md)
- [docs/concepts/projects/config.md](docs/concepts/projects/config.md)
- [docs/concepts/projects/dependencies.md](docs/concepts/projects/dependencies.md)
- [docs/concepts/resolution.md](docs/concepts/resolution.md)
- [docs/guides/package.md](docs/guides/package.md)
- [docs/pip/compatibility.md](docs/pip/compatibility.md)
- [docs/pip/compile.md](docs/pip/compile.md)
- [docs/pip/dependencies.md](docs/pip/dependencies.md)
- [docs/pip/environments.md](docs/pip/environments.md)

</details>



## Purpose and Scope

The pip-compatible interface in `uv` provides drop-in replacements for standard Python package management workflows involving `pip`, `pip-tools`, and `virtualenv`. This interface is designed to offer a seamless migration path for users and CI/CD systems that depend on pip-like commands, while introducing enhanced features such as universal dependency resolution, cross-platform lockfiles, and hash verification for improved security and reproducibility.

This page serves as a high-level overview of the pip-compatible interface layer within `uv`. It discusses design philosophy, command architecture, requirement processing, and how these components interrelate. For command-specific implementation details and usage instructions, refer to the child pages [pip install and pip sync](#8.1) and [pip compile](#8.2).

Sources: `[crates/uv/tests/pip_install/pip_install.rs:136-153]()`, `[crates/uv/tests/pip_compile/pip_compile.rs:60-85]()`, `[docs/pip/compatibility.md:3-15]()`

---

## Design Philosophy

### Drop-In Compatibility

`uv`’s pip-compatible subsystem aims to replicate the experience of standard pip and pip-tools commands as closely as possible. It accepts the same command-line arguments and flags to minimize migration effort for existing users and automation scripts. For example, commands such as `uv pip install`, `uv pip sync`, and `uv pip compile` are designed to behave like their well-known counterparts (`[docs/pip/compatibility.md:3-8]()`).

Despite this compatibility, `uv` intentionally omits support for legacy pip configuration files such as `pip.conf` or environment variables prefixed with `PIP_` to avoid surprises and preserve a clean and predictable configuration architecture (`[docs/pip/compatibility.md:17-21]()`). This separation allows `uv` to introduce modern dependency management concepts without the baggage of legacy behavior.

### Performance and Reliability

The pip-compatible interface is engineered for improved performance and robustness:

- **Parallel Downloads and Caching:** `uv` uses a global content-addressable cache and parallelized HTTP client operations to achieve faster package fetches and builds compared to traditional pip (`[crates/uv/tests/pip_install/pip_install.rs:136-153]()`).  
- **Smart Environment Validation:** Installation commands validate the existing site-packages layout and compute minimal modification plans to avoid unnecessary changes and speed up workflows (`[crates/uv/tests/sync/sync.rs:39-47]()`).  
- **Security:** When requirements specify hash digests (e.g., in `requirements.txt`), `uv` enforces strict hash checking modes by default to prevent supply chain attacks (`[crates/uv/tests/pip/pip_sync.rs:112-122]()`).
- **Universal Lockfiles:** The system supports universal lockfiles that describe multiple platforms and Python versions, enabling robust reproducible installs across diverse deployment targets (`[docs/concepts/resolution.md:106-128]()`).

Sources: `[docs/pip/compatibility.md:3-40]()`, `[crates/uv/tests/sync/sync.rs:39-47]()`, `[docs/concepts/resolution.md:106-128]()`

---

## Command Architecture

At the CLI layer, the pip-compatible interface routes commands such as `install`, `sync`, `list`, `tree`, and inspection utilities to specialized handlers under the `uv-pip-commands` crate. These handlers share common utilities for requirement parsing, environment detection, and resolution logic.

The core dependency resolution is delegated to the `uv_resolver` crate, while build orchestration and installation planning leverage `uv_installer`, `uv_distribution`, and `uv_python_discovery` subsystems.

### Pip Command Dispatch and Core Logic

Diagram: Pip Command Dispatch Architecture
```mermaid
graph TD
    subgraph "CLI_Layer"
        Install["\"pip_install()\""]
        Sync["\"pip_sync()\""]
        List["\"pip_list()\""]
        Tree["\"pip_tree()\""]
    end

    subgraph "Core_Engines"
        Resolver["\"uv_resolver::Resolver\""]
        Installer["\"uv_installer::Installer\""]
        SitePackages["\"uv_installer::SitePackages\""]
        EnvDiscovery["\"uv_python_discovery::find_environment\""]
    end

    Install --> Resolver
    Install --> Installer
    Sync --> Resolver
    Sync --> Installer
    List --> SitePackages
    Tree --> SitePackages
    List --> EnvDiscovery
    Tree --> EnvDiscovery
    
    Installer --> SitePackages
```

This architecture allows reuse of core resolution and installation logic across various pip-compatible commands while providing specialization for their semantic differences.

Sources: `[crates/uv/tests/pip_install/pip_install.rs:136-153]()`, `[crates/uv/tests/pip/pip_sync.rs:112-122]()`

---

## Requirements Processing and Pipeline

The interface establishes a structured pipeline that transforms user-supplied raw requirements into fully resolved and installable package sets.

1. **Input Requirements:** The system accepts multiple source types including requirements files, constraints, overrides, and excludes (`[crates/uv/tests/pip_compile/pip_compile.rs:60-85]()`).

2. **Parsing & Specification:** Inputs are parsed into a unified `RequirementsSpecification` structure that consolidates dependency definitions and associated metadata (`[crates/uv/tests/pip_compile/pip_compile.rs:60-111]()`).

3. **Dependency Resolution:** Using the resolver backend, the system produces a resolution graph with fully pinned versions and compatibility markers (`[docs/concepts/resolution.md:106-128]()`).

4. **Installation Planning:** The `uv_installer::Planner` examines existing site-packages, computes a minimal set of installation or removal operations, and coordinates package deployments (`[crates/uv/tests/sync/sync.rs:39-47]()`).

Diagram: Requirements Pipeline Flow
```mermaid
graph LR
    subgraph "Input_Sources"
        Sources["\"RequirementsSource\""]
    end
    
    subgraph "Processing_Entities"
        Spec["\"RequirementsSpecification\""]
        Resolution["\"uv_distribution_types::Resolution\""]
    end
    
    subgraph "Execution_Engine"
        Planner["\"uv_installer::Planner\""]
        Site["\"uv_installer::SitePackages\""]
    end
    
    Sources --> Spec
    Spec --> Resolution
    Resolution --> Planner
    Planner --> Site
```

This data flow ensures robust, accurate package management that respects project constraints, platform targets, and build isolation policies.

Sources: `[crates/uv/tests/pip_compile/pip_compile.rs:60-111]()`, `[docs/concepts/resolution.md:106-128]()`, `[crates/uv/tests/sync/sync.rs:39-47]()`

---

## Sub-Topics and Child Pages

### pip install and pip sync

These commands manage package installation and environment synchronization:

- **pip install:** Adds or upgrades packages in the current environment based on resolved requirements, handling editable packages, hash validation, and build options (`[crates/uv/tests/pip_install/pip_install.rs:136-153]()`). It preserves environment consistency by minimizing unnecessary modifications.

- **pip sync:** Synchronizes the entire environment to match a lockfile or requirements specification, removing packages not listed and guaranteeing strict reproducibility (`[crates/uv/tests/sync/sync.rs:39-47]()`).

This command set also includes inspection commands such as `list`, `tree`, `show`, `freeze`, `check`, and `uninstall`, along with support for hash-checking modes and experimental integrations (`[crates/uv/tests/pip/pip_sync.rs:112-122]()`).

Detailed information is covered on the child page: [pip install and pip sync](#8.1).

Sources: `[crates/uv/tests/pip_install/pip_install.rs:136-153]()`, `[crates/uv/tests/sync/sync.rs:39-47]`, `[crates/uv/tests/pip/pip_sync.rs:112-122]()`

---

### pip compile

This command transforms loose dependency specifications into fully pinned requirement files (`[crates/uv/tests/pip_compile/pip_compile.rs:60-85]()`). It supports various resolution modes including universal resolution for multi-environment builds and outputs formats compatible with `pip-tools`, such as requirements files with explicit hashes (`[docs/concepts/resolution.md:106-128]()`).

Key features include:

- Support for different output formats and filename validations (`[crates/uv/tests/pip_compile/pip_compile.rs:183-208]()`)  
- Advanced resolution options and fork strategies (`[docs/concepts/resolution.md:84-128]()`)  
- Inclusion of hashes and environment markers (`[crates/uv/tests/pip_compile/pip_compile.rs:60-85]()`)  
- Configuration options affecting index usage and build options (`[docs/pip/compatibility.md:68-112]()`)  

Refer to the detailed documentation on the child page: [pip compile](#8.2).

Sources: `[crates/uv/tests/pip_compile/pip_compile.rs:60-208]()`, `[docs/concepts/resolution.md:84-128]()`, `[docs/pip/compatibility.md:68-112]()`

---

## Migration Path

Users transitioning from `pip`, `pip-tools`, or `virtualenv` to `uv` can follow this recommended progression:

1. **Set up virtual environments** with `uv venv`, which integrates tightly with the dependency resolution engine and supports centralized environment layouts (`[crates/uv/tests/pip/pip_sync.rs:58-86]()`).

2. **Compile requirements** into reproducible lockfiles using `uv pip compile` to pin dependencies and generate consistent output files (`[crates/uv/tests/pip_compile/pip_compile.rs:60-85]()`). This step benefits from universal resolution to handle multiple platforms and Python versions seamlessly (`[docs/concepts/resolution.md:106-128]()`).

3. **Install and synchronize environments** with `uv pip install` or `uv pip sync` to enforce the resolved dependency state within the active environment (`[crates/uv/tests/pip_install/pip_install.rs:136-153]()`, `[crates/uv/tests/sync/sync.rs:39-47]()`).

This approach preserves existing workflows while unlocking higher performance, reliability, and security benefits from `uv`.

Sources: `[crates/uv/tests/pip/pip_sync.rs:58-86]()`, `[crates/uv/tests/pip_compile/pip_compile.rs:60-85]()`, `[docs/concepts/resolution.md:106-128]()`, `[crates/uv/tests/pip_install/pip_install.rs:136-153]()`, `[crates/uv/tests/sync/sync.rs:39-47]()`

---

# Page: pip install and pip sync

# pip install and pip sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-distribution-types/src/installed.rs](crates/uv-distribution-types/src/installed.rs)
- [crates/uv-distribution-types/src/specified_requirement.rs](crates/uv-distribution-types/src/specified_requirement.rs)
- [crates/uv-installer/src/satisfies.rs](crates/uv-installer/src/satisfies.rs)
- [crates/uv-pypi-types/Cargo.toml](crates/uv-pypi-types/Cargo.toml)
- [crates/uv-pypi-types/src/conflicts.rs](crates/uv-pypi-types/src/conflicts.rs)
- [crates/uv-pypi-types/src/direct_url.rs](crates/uv-pypi-types/src/direct_url.rs)
- [crates/uv-pypi-types/src/parsed_url.rs](crates/uv-pypi-types/src/parsed_url.rs)
- [crates/uv-resolver/src/resolver/environment.rs](crates/uv-resolver/src/resolver/environment.rs)
- [crates/uv-types/src/hash.rs](crates/uv-types/src/hash.rs)
- [crates/uv-workspace/Cargo.toml](crates/uv-workspace/Cargo.toml)
- [crates/uv/tests/build/build.rs](crates/uv/tests/build/build.rs)
- [crates/uv/tests/lock/lock.rs](crates/uv/tests/lock/lock.rs)
- [crates/uv/tests/lock_scenarios/lock_conflict.rs](crates/uv/tests/lock_scenarios/lock_conflict.rs)
- [crates/uv/tests/pip/pip_list.rs](crates/uv/tests/pip/pip_list.rs)
- [crates/uv/tests/pip/pip_sync.rs](crates/uv/tests/pip/pip_sync.rs)
- [crates/uv/tests/pip/pip_tree.rs](crates/uv/tests/pip/pip_tree.rs)
- [crates/uv/tests/pip_compile/pip_compile.rs](crates/uv/tests/pip_compile/pip_compile.rs)
- [crates/uv/tests/pip_install/pip_install.rs](crates/uv/tests/pip_install/pip_install.rs)
- [crates/uv/tests/project/edit.rs](crates/uv/tests/project/edit.rs)
- [crates/uv/tests/project/run.rs](crates/uv/tests/project/run.rs)
- [crates/uv/tests/sync/sync.rs](crates/uv/tests/sync/sync.rs)
- [crates/uv/tests/tool/tool_install.rs](crates/uv/tests/tool/tool_install.rs)
- [crates/uv/tests/tool/tool_run.rs](crates/uv/tests/tool/tool_run.rs)

</details>



This document covers the pip-compatible interface commands `pip install` and `pip sync`, along with environment inspection commands (`list`, `tree`, `show`, `freeze`, `check`), uninstallation (`uninstall`), hash-checking mode, and `pylock.toml` support. These commands provide backward compatibility with standard pip workflows while leveraging uv's high-performance dependency resolver and installation pipeline.

For project-based workflows using `uv.lock`, see Section 7.1. For generating pinned requirements files, see Section 8.2.

---

## Purpose and Scope

The `pip install` and `pip sync` commands offer pip-compatible package installation with distinct modification semantics:

| Command       | Modification Strategy     | Use Case                                 |
|---------------|---------------------------|------------------------------------------|
| **pip install** | *Sufficient* (additive)   | Add or upgrade packages, preserving existing ones |
| **pip sync**   | *Exact* (synchronizing)    | Make environment exactly match requirements (removes extraneous packages) |

Both commands:
- Accept requirements from multiple sources including files, URLs, and stdin, supporting constraints, overrides, and build-constraints [crates/uv-pip-commands/src/install.rs:84-177](), [crates/uv-pip-commands/src/sync.rs:62-150]().
- Use the robust resolver and installation pipeline shared with project commands.
- Operate on any named Python interpreter, prefix, or target directory [crates/uv-pip-commands/src/install.rs:129-136](), [crates/uv-pip-commands/src/sync.rs:96-100]().

Sources: 
[crates/uv-pip-commands/src/install.rs:84-177](), 
[crates/uv-pip-commands/src/sync.rs:62-150]()

---

## Command Workflow Comparison

The following diagram maps natural language workflows of `pip install` and `pip sync` to their primary Rust functions and key execution steps within `crates/uv-pip-commands/`.

### Diagram: Pip Command Execution Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL1["Install requirements additively"]
        NL2["Synchronize environment exactly"]
    end

    subgraph CodeEntitySpace
        PI1["pip_install() <br> crates/uv-pip-commands/src/install.rs:84"]
        PS1["pip_sync() <br> crates/uv-pip-commands/src/sync.rs:62"]
        RR["read_requirements() <br> uv_resolve_operations"]
        RES["operations::resolve()"]
        INST["operations::install()"]
    end

    NL1 --> PI1
    NL2 --> PS1
    PI1 --> RR
    PS1 --> RR
    RR --> RES
    RES --> INST
```

Sources: 
[crates/uv-pip-commands/src/install.rs:84-143](), 
[crates/uv-pip-commands/src/sync.rs:62-110]()

---

## Requirements Input and Hash-Checking Mode

Packages to install or sync are derived from multiple user-supplied URIs or files:

- **Sources:** `requirements.txt`, constraints files, override files, CLI arguments, and optionally `pylock.toml` [crates/uv-pip-commands/src/install.rs:148-177]().
- **Operations Layer:** `read_requirements()` consolidates these sources into a `RequirementsSpecification` model capturing requirements, constraints, overrides, excludes, and build options.
- **Parsing:** Package versions and markers are parsed using `uv-pep508` for PEP 508 compliance.

Sources: 
[crates/uv-pip-commands/src/install.rs:148-177]()

---

### Hash-Checking Mode

- **Purpose:** Ensures downloaded distributions match cryptographic hashes specified in requirements or enforced by `--require-hashes`.
- **Mode Setup:** Hash checking is configured via `HashCheckingMode::from_requirements_txt()` using specifications from requirements files or command-line flags [crates/uv-types/src/hash.rs:8-38](), [crates/uv-pip-commands/src/install.rs:181-182]().
- **Security:** Rejects weak MD5 hashes when strict checking is active, preferring SHA-256 and higher cryptographic digests [crates/uv-types/src/hash.rs:95-100]().
- **Implementation:** The `HashStrategy` struct coordinates collection and verification policies across the resolver and installer [crates/uv-types/src/hash.rs:18-38]().

Sources: 
[crates/uv-types/src/hash.rs:8-121](), 
[crates/uv-pip-commands/src/install.rs:181-182]()

---

## Environment Detection and Inspection Commands

Inspection commands operate on the current Python environment, discovering interpreters and enumerating installed packages from `site-packages`.

| Command    | Purpose                                     | Key Implementation Module                   |
|------------|---------------------------------------------|---------------------------------------------|
| `pip list` | Lists installed packages, optionally outdated | `crates/uv-pip-commands/src/list.rs:1-100]() |
| `pip tree` | Shows installed packages as a dependency tree | `crates/uv-pip-commands/src/tree.rs:1-100]() |
| `pip show` | Shows detailed metadata for packages        | `crates/uv-pip-commands/src/show.rs:1-100]() |
| `pip freeze`| Lists installed packages in requirements format | `crates/uv-pip-commands/src/freeze.rs:1-100]() |
| `pip check`| Verifies compatibility of installed packages | `crates/uv-pip-commands/src/check.rs:1-100]() |

### Diagram: Inspection Subsystem Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NS1["Inspect environment packages"]
    end

    subgraph CodeEntitySpace
        FE["find_environment() <br> uv_python_discovery"]
        SP["SitePackages::from_environment() <br> uv_installer"]
        LST["pip_list() <br> crates/uv-pip-commands/src/list.rs:30"]
        TRE["pip_tree() <br> crates/uv-pip-commands/src/tree.rs:25"]
        SHO["pip_show() <br> crates/uv-pip-commands/src/show.rs:20"]
        FRZ["pip_freeze() <br> crates/uv-pip-commands/src/freeze.rs:15"]
        CHK["pip_check() <br> crates/uv-pip-commands/src/check.rs:30"]
    end

    NS1 --> FE
    FE --> SP
    SP --> LST
    SP --> TRE
    SP --> SHO
    SP --> FRZ
    SP --> CHK
```

Sources: 
[crates/uv-pip-commands/src/list.rs:1-100](), 
[crates/uv-pip-commands/src/tree.rs:1-100](), 
[crates/uv-pip-commands/src/show.rs:1-100](), 
[crates/uv-pip-commands/src/freeze.rs:1-100](), 
[crates/uv-pip-commands/src/check.rs:1-100]()

---

## Uninstallation Pipeline

The `pip uninstall` command removes specified packages from a Python environment:

- Resolves requirements to installed distributions by name or URL [crates/uv-pip-commands/src/uninstall.rs:50-120]().
- Checks whether the environment is externally managed (PEP 668) and aborts unless `--break-system-packages` is supplied [crates/uv-pip-commands/src/uninstall.rs:75-90]().
- Removes recorded `.dist-info` files, linked scripts, and updates installation state [crates/uv-pip-commands/src/uninstall.rs:130-200]().
- Provides warnings for packages not found in the environment [crates/uv-pip-commands/src/uninstall.rs:60-70]().

Sources: 
[crates/uv-pip-commands/src/uninstall.rs:50-200]()

---

## Resolution and Installation Pipeline

After requirements and environment context are collected, uv proceeds to dependency resolution and installation planning:

- **Resolver** implements the PubGrub SAT-solving algorithm to find a compatible set of package versions.
- **Planner** compares resolved packages to installed ones in `site-packages` and produces a `Plan` describing needed modifications [crates/uv-installer/src/satisfies.rs:33-52]().
- **Installer** applies changes by downloading packages, building source distributions if needed, and installing wheels using specified link modes (`hardlink`, `symlink`, `copy`) [crates/uv/tests/pip/pip_sync.rs:103-218]().

Sources: 
[crates/uv-pip-commands/src/install.rs:84-143](), 
[crates/uv-pip-commands/src/sync.rs:62-110](),
[crates/uv-installer/src/satisfies.rs:33-52]()

---

## Pylock.toml Support (PEP 751)

uv provides experimental support for `pylock.toml`:

- Offers a TOML-based lockfile format compatible with PEP 751 [crates/uv-lock/src/lock/export/pylock_toml.rs:1-50]().
- Requires enabling the `PreviewFeature::Pylock` feature flag to suppress warnings [crates/uv-pip-commands/src/install.rs:184-190]().
- Validates compatibility of locked distributions with the target environment during install [crates/uv-lock/src/lock/export/pylock_toml.rs:20-60]().

Sources: 
[crates/uv-lock/src/lock/export/pylock_toml.rs:1-60](), 
[crates/uv-pip-commands/src/install.rs:184-190]()

---

## Virtual Environments (`uv venv`)

The `uv venv` command creates and manages Python virtual environments:

- Locates or downloads Python interpreters based on version preferences and mirrors [crates/uv/tests/sync/sync.rs:152-164]().
- Creates virtual environments with options for system site-packages or isolation.
- Seeds environments with initial packages if specified, integrating with the build and installation ecosystem.

Sources: 
[crates/uv/tests/sync/sync.rs:152-164]()

---

## Summary References

| Command / Feature | Primary Module / File Location |
|-------------------|--------------------------------|
| `pip install`     | `crates/uv-pip-commands/src/install.rs` |
| `pip sync`        | `crates/uv-pip-commands/src/sync.rs` |
| `pip list`        | `crates/uv-pip-commands/src/list.rs` |
| `pip tree`        | `crates/uv-pip-commands/src/tree.rs` |
| `pip show`        | `crates/uv-pip-commands/src/show.rs` |
| `pip freeze`      | `crates/uv-pip-commands/src/freeze.rs` |
| `pip check`       | `crates/uv-pip-commands/src/check.rs` |
| `pip uninstall`   | `crates/uv-pip-commands/src/uninstall.rs` |
| Hash Strategies   | `crates/uv-types/src/hash.rs` |

Sources: 
[crates/uv-pip-commands/src/install.rs:1-100](), 
[crates/uv-pip-commands/src/sync.rs:1-100](), 
[crates/uv-types/src/hash.rs:1-50]()

---

# Page: pip compile

# pip compile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-cli/src/compat.rs](crates/uv-cli/src/compat.rs)
- [crates/uv-client/src/retry.rs](crates/uv-client/src/retry.rs)
- [crates/uv-client/src/tls.rs](crates/uv-client/src/tls.rs)
- [crates/uv-client/tests/it/cached_client.rs](crates/uv-client/tests/it/cached_client.rs)
- [crates/uv-client/tests/it/http_util.rs](crates/uv-client/tests/it/http_util.rs)
- [crates/uv-client/tests/it/ssl_certs.rs](crates/uv-client/tests/it/ssl_certs.rs)
- [crates/uv-lock-operations/Cargo.toml](crates/uv-lock-operations/Cargo.toml)
- [crates/uv-lock-operations/src/error.rs](crates/uv-lock-operations/src/error.rs)
- [crates/uv-pip-commands/src/compile.rs](crates/uv-pip-commands/src/compile.rs)
- [crates/uv-python-managed/src/downloads.rs](crates/uv-python-managed/src/downloads.rs)
- [crates/uv-python-managed/src/managed.rs](crates/uv-python-managed/src/managed.rs)
- [crates/uv-python-types/src/request.rs](crates/uv-python-types/src/request.rs)
- [crates/uv/tests/build/build.rs](crates/uv/tests/build/build.rs)
- [crates/uv/tests/lock/lock.rs](crates/uv/tests/lock/lock.rs)
- [crates/uv/tests/lock_scenarios/lock_conflict.rs](crates/uv/tests/lock_scenarios/lock_conflict.rs)
- [crates/uv/tests/pip/pip_sync.rs](crates/uv/tests/pip/pip_sync.rs)
- [crates/uv/tests/pip_compile/pip_compile.rs](crates/uv/tests/pip_compile/pip_compile.rs)
- [crates/uv/tests/pip_install/pip_install.rs](crates/uv/tests/pip_install/pip_install.rs)
- [crates/uv/tests/project/edit.rs](crates/uv/tests/project/edit.rs)
- [crates/uv/tests/project/run.rs](crates/uv/tests/project/run.rs)
- [crates/uv/tests/python/python_upgrade.rs](crates/uv/tests/python/python_upgrade.rs)
- [crates/uv/tests/sync/sync.rs](crates/uv/tests/sync/sync.rs)
- [crates/uv/tests/tool/tool_install.rs](crates/uv/tests/tool/tool_install.rs)
- [crates/uv/tests/tool/tool_run.rs](crates/uv/tests/tool/tool_run.rs)
- [docs/concepts/authentication/certificates.md](docs/concepts/authentication/certificates.md)

</details>



## Purpose and Scope

The `pip compile` command resolves a set of package requirements into a locked set of pinned versions without installing them, mirroring `pip-compile` from the `pip-tools` project. It belongs to `uv`'s pip-compatible interface and emits either a classic `requirements.txt` file or a PEP 751-compliant `pylock.toml` file [crates/uv/tests/pip_compile/pip_compile.rs:1-73]().

Sources: [crates/uv/tests/pip_compile/pip_compile.rs:1-73]()

---

## Command Workflow

The orchestration for `pip compile` coordinates requirement gathering, environment setup, lockfile reading, dependency resolution, and output formatting.

```mermaid
---
title: "Pip Compile Execution Flow"
---
graph TD
    Input["RequirementsSource"]
    Parse["RequirementsTxt::parse"]
    Interp["PythonInstallation::find_or_download"]
    Resolve["operations::resolve"]
    Format{"PipCompileFormat"}
    ReqTxt["DisplayResolutionGraph"]
    Pylock["PylockToml::from_resolution"]
    Write["OutputWriter"]

    Input --> Parse
    Parse --> Interp
    Interp --> Resolve
    Parse --> Resolve
    Resolve --> Format
    Format -->|RequirementsTxt| ReqTxt
    Format -->|PylockToml| Pylock
    ReqTxt --> Write
    Pylock --> Write
```

Sources: [crates/uv-resolver/src/resolution/display.rs:47-84](), [crates/uv-resolver/src/resolution/requirements_txt.rs:35-142](), [crates/uv-requirements-txt/src/lib.rs:173-184]()

---

## Input Processing

Requirements are aggregated into specification structures containing requirements, constraints, overrides, excludes, extras, and index configuration. The parsing layer reads requirement files via `RequirementsTxt::parse` [crates/uv-requirements-txt/src/lib.rs:173-184]() and maps individual statements into `RequirementsTxtStatement` variants [crates/uv-requirements-txt/src/lib.rs:72-105]() and `RequirementsTxt` structs [crates/uv-requirements-txt/src/lib.rs:146-168]().

```mermaid
---
title: "Input Processing and Requirements Parsing Pipeline"
---
graph TB
    subgraph "NaturalLanguageSpace"
        ReqFiles["RequirementFiles"]
        PyProject["PyProjectToml"]
        Constraints["ConstraintsFile"]
    end
    subgraph "CodeEntitySpace"
        Parse["RequirementsTxt::parse"]
        Struct["RequirementsTxt"]
        Stmt["RequirementsTxtStatement"]
    end
    ReqFiles --> Parse
    PyProject --> Parse
    Constraints --> Parse
    Parse --> Struct
    Struct --> Stmt
```

Sources: [crates/uv-requirements-txt/src/lib.rs:72-105](), [crates/uv-requirements-txt/src/lib.rs:146-168](), [crates/uv-requirements-txt/src/lib.rs:173-184]()

---

## Resolution Process and Modes

Dependency resolution uses the PubGrub SAT-solving algorithm, supporting both platform-specific resolution and universal resolution. When constructing display graphs for `requirements.txt`, `DisplayResolutionGraph::new` asserts that any forks present in the resolver output do not contain non-empty conflicting groups, ensuring conditional logic can be correctly serialized [crates/uv-resolver/src/resolution/display.rs:66-72]().

```mermaid
---
title: "Resolution Graph and Display Formatting Architecture"
---
graph TB
    subgraph "NaturalLanguageSpace"
        TargetPython["TargetPythonVersion"]
        EnvMarkers["EnvironmentMarkers"]
    end
    subgraph "CodeEntitySpace"
        Env["ResolverEnvironment"]
        Graph["DisplayResolutionGraph"]
        Dist["RequirementsTxtDist"]
    end
    TargetPython --> Env
    EnvMarkers --> Env
    Env --> Graph
    Graph --> Dist
```

Sources: [crates/uv-resolver/src/resolution/display.rs:18-39](), [crates/uv-resolver/src/resolution/display.rs:66-72](), [crates/uv-resolver/src/resolution/requirements_txt.rs:35-142]()

---

## Output Generation and Formats

Output serialization is handled by `DisplayResolutionGraph` implementing `std::fmt::Display` for the classic `requirements.txt` format [crates/uv-resolver/src/resolution/display.rs:88-165](), and by `PylockToml` for the PEP 751 format [crates/uv/tests/pip_compile/pip_compile.rs:1-73](). Annotations like requirements, constraints, and overrides are resolved against the `ResolverEnvironment` and rendered into comment annotations [crates/uv-resolver/src/resolution/display.rs:91-160]().

Sources: [crates/uv-resolver/src/resolution/display.rs:18-165](), [crates/uv/tests/pip_compile/pip_compile.rs:1-73]()

---

## pip-tools Compatibility and Upgrade Behavior

`uv` provides upgrade controls mapping directly to `pip-tools` semantics:

- `--upgrade` (`Upgrade::All`): Discards existing locks and re-resolves all packages [crates/uv/tests/pip_compile/pip_compile.rs:49-73]().
- `--upgrade-package` (`Upgrade::Packages`): Restricts upgrades to specified package names [crates/uv/tests/pip_compile/pip_compile.rs:49-73]().
- Default (`Upgrade::None`): Preserves existing locked versions unless invalidated [crates/uv/tests/pip_compile/pip_compile.rs:49-73]().

Additionally, `uv` supports index strategies (`--index-strategy`) and pre-release handling (`--prerelease`) compatible with standard pip workflows while offering protection against dependency confusion attacks.

Sources: [crates/uv/tests/pip_compile/pip_compile.rs:49-73]()

---

## Implementation Details

- The resolution output is encapsulated within `ResolverOutput` and inspected or formatted through `DisplayResolutionGraph` [crates/uv-resolver/src/resolution/display.rs:18-39]().
- Relative path management in `RequirementsTxtDist::to_requirements_txt` ensures portability of local source trees and file-based requirements across directory structures [crates/uv-resolver/src/resolution/requirements_txt.rs:35-142]().

Sources: [crates/uv-resolver/src/resolution/display.rs:18-39](), [crates/uv-resolver/src/resolution/requirements_txt.rs:35-142]()

---

# Page: Tool Management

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

# Page: Tool Installation and Execution

# Tool Installation and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-dispatch/Cargo.toml](crates/uv-dispatch/Cargo.toml)
- [crates/uv-test/src/path.rs](crates/uv-test/src/path.rs)
- [crates/uv-tool/Cargo.toml](crates/uv-tool/Cargo.toml)
- [crates/uv-tool/src/lib.rs](crates/uv-tool/src/lib.rs)
- [crates/uv-tool/src/tool.rs](crates/uv-tool/src/tool.rs)
- [crates/uv-virtualenv/Cargo.toml](crates/uv-virtualenv/Cargo.toml)
- [crates/uv-virtualenv/src/lib.rs](crates/uv-virtualenv/src/lib.rs)
- [crates/uv-virtualenv/src/virtualenv.rs](crates/uv-virtualenv/src/virtualenv.rs)
- [crates/uv/tests/build/build.rs](crates/uv/tests/build/build.rs)
- [crates/uv/tests/lock/lock.rs](crates/uv/tests/lock/lock.rs)
- [crates/uv/tests/lock_scenarios/lock_conflict.rs](crates/uv/tests/lock_scenarios/lock_conflict.rs)
- [crates/uv/tests/pip/pip_sync.rs](crates/uv/tests/pip/pip_sync.rs)
- [crates/uv/tests/pip_compile/pip_compile.rs](crates/uv/tests/pip_compile/pip_compile.rs)
- [crates/uv/tests/pip_install/pip_install.rs](crates/uv/tests/pip_install/pip_install.rs)
- [crates/uv/tests/project/edit.rs](crates/uv/tests/project/edit.rs)
- [crates/uv/tests/project/run.rs](crates/uv/tests/project/run.rs)
- [crates/uv/tests/python/venv.rs](crates/uv/tests/python/venv.rs)
- [crates/uv/tests/sync/centralized_project_envs.rs](crates/uv/tests/sync/centralized_project_envs.rs)
- [crates/uv/tests/sync/sync.rs](crates/uv/tests/sync/sync.rs)
- [crates/uv/tests/tool/tool_install.rs](crates/uv/tests/tool/tool_install.rs)
- [crates/uv/tests/tool/tool_run.rs](crates/uv/tests/tool/tool_run.rs)

</details>



This page documents `uv`'s tool management system, which provides functionality for installing and running Python command-line applications in isolated environments. The system supports ephemeral execution (via `uvx` or `uv tool run`) and persistent installation (via `uv tool install`) `[crates/uv-tool/src/lib.rs:30-63]()`.

---

## 1. Overview of Tool Models

`uv` implements two primary models for interacting with Python tools:

1. **Ephemeral Execution**: Creates a temporary environment in the `uv` cache for one-time usage. This is the core of the `uvx` (alias for `uv tool run`) command. The execution environment is dynamically resolved and cached without persistent installation on disk `[crates/uv-tool/src/lib.rs:30-63]()`.
2. **Persistent Installation**: Creates a dedicated virtual environment and manages shims or symlinks in a user-facing `bin` directory. This model supports installing tools permanently for repeated execution `[crates/uv-tool/src/lib.rs:114-118]()`.

### Tool Management Entities

| Entity | Role | Code Reference |
| :--- | :--- | :--- |
| `InstalledTools` | Manages the collection of installed tools on the system, handling directory structures and locking | `[crates/uv-tool/src/lib.rs:114-118]()` |
| `ToolEnvironment` | A wrapper around `PythonEnvironment` specific to a tool package | `[crates/uv-tool/src/lib.rs:30-35]()` |
| `Tool` | Represents the state and configuration of an installed tool, including its requirements and entrypoints | `[crates/uv-tool/src/tool.rs:15-37]()` |
| `ToolEntrypoint` | Represents an executable entrypoint mapped to an installation path | `[crates/uv-tool/src/tool.rs:113-117]()` |

Sources: `[crates/uv-tool/src/lib.rs:30-63]`, `[crates/uv-tool/src/lib.rs:114-118]`, `[crates/uv-tool/src/tool.rs:15-37]()`

---

## 2. Tool Installation Flow

The `uv tool install` command orchestrates the end-to-end process of resolving a tool's dependencies, creating a persistent virtual environment for the tool, and exposing its executable entrypoints `[crates/uv/tests/tool/tool_install.rs:57-128]()`.

### Installation Logic Detail

1. **Parsing and Request Creation**: The user-provided package string is parsed into a request specification representing the tool requirements `[crates/uv-tool/src/lib.rs:30-63]()`.
2. **Interpreter Resolution**: Computes effective Python interpreter selection based on user requests, dependency metadata (`requires-python`), and global version files `[crates/uv-virtualenv/src/virtualenv.rs:63-72]()`.
3. **Requirements Resolution and Planning**: Unresolved requirements are resolved to concrete package versions, considering editable installs and overrides `[crates/uv-tool/src/lib.rs:43-52]()`.
4. **Environment Creation and Synchronization**: A dedicated virtual environment is created via `uv-virtualenv` (`[crates/uv-virtualenv/src/virtualenv.rs:63-72]()`), syncing dependencies and the Python interpreter.
5. **Entrypoint Finalization**: Executable discovery identifies scripts and executables exposed by the package, creating platform-appropriate wrappers or trampolines and writing `uv-receipt.toml` `[crates/uv-tool/src/lib.rs:173-174]()`.

### Diagram: Tool Installation Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    UserInput["UserPackageString"] --> ToolRequestParse["ToolRequest::parse()"]
    ToolRequestParse --> ToolPythonResolve["ToolPython::from_request()"]
    ToolPythonResolve --> InterpreterFind["PythonInstallation::find_or_download()"]
    InterpreterFind --> ResolveReq["resolve_names()"]
    ResolveReq --> EnvSync["sync_environment()"]
    EnvSync --> FinalizeInstall["finalize_tool_install()"]
    FinalizeInstall --> EntrypointPaths["entrypoint_paths()"]
    EntrypointPaths --> ToolReceipt["ToolReceipt::to_toml()"]
    ToolReceipt --> FileSystem["uv-receipt.toml"]
```

Sources: `[crates/uv-virtualenv/src/virtualenv.rs:63-72]`, `[crates/uv-tool/src/lib.rs:173-174]`, `[crates/uv/tests/tool/tool_install.rs:57-128]()`

---

## 3. Ephemeral Execution (`uvx` and `uv tool run`)

The ephemeral execution model offers one-time execution contexts optimized for performance and simplicity, implemented via the `uvx` alias or `uv tool run` command `[crates/uv-tool/src/lib.rs:30-63]()`.

### Execution Flow

1. **Command Input Splitting**: The invocation command line is split into the tool target (package or script) and its arguments `[crates/uv-tool/src/lib.rs:30-63]()`.
2. **Environment Provisioning**: `uv` creates or reuses a cached ephemeral environment (`CachedEnvironment::from_spec`) containing the tool and its dependencies resolved for the selected interpreter `[crates/uv-tool/src/lib.rs:30-63]()`.
3. **Execution of the Tool**: The resolved tool is executed by spawning a child process with appropriate environment variables and runner executables. On Windows, platform-specific launchers handle process execution nuances `[crates/uv-tool/src/lib.rs:30-63]()`.

### Diagram: Ephemeral Execution Flow (Natural Language to Code Entity Space)

```mermaid
graph LR
    UserCommand["uvxCommandLine"] --> ExternalCommandSplit["ExternalCommand::split()"]
    ExternalCommandSplit --> ToolRunCmd["run() (ToolRunCommand)"]
    ToolRunCmd --> CachedEnvCreate["CachedEnvironment::from_spec()"]
    CachedEnvCreate --> ProcessSpawn["run_to_completion()"]
    
    subgraph "Process Execution"
        ProcessSpawn --> TokioCmd["tokio::process::Command"]
        TokioCmd --> WindowsHandle["WindowsRunnable"]
    end

    ToolRunCmd --> ErrorHandling["ToolRunUsageError"]
```

Sources: `[crates/uv-tool/src/lib.rs:30-63]()`

---

## 4. Receipt Tracking and Metadata Persistence

`uv` stores metadata about installed tools in a `uv-receipt.toml` file via the `ToolReceipt` data structure `[crates/uv-tool/src/lib.rs:173-174]()`. The receipt enables `uv` to efficiently track installed requirements, constraints, and exposed executables.

### Receipt Structure

The receipt file captures:
- **Requirements**: The tool's original requirements, including implicit dependencies or those added by `--with` options `[crates/uv-tool/src/tool.rs:17-22]()`.
- **Constraints and Overrides**: Custom constraints or overrides applied during installation `[crates/uv-tool/src/tool.rs:23-26]()`.
- **Entrypoints**: List of `ToolEntrypoint` objects representing executable names and absolute install paths `[crates/uv-tool/src/tool.rs:33-34]()`.
- **Resolver and Installer Options**: The configuration state used during install/upgrade `[crates/uv-tool/src/tool.rs:35-36]()`.

### Receipt Management Functions

| Function | Purpose | Code Reference |
| -------- | ------- | -------------- |
| `InstalledTools::tools()` | Scans the installed tools directory and reads all `uv-receipt.toml` files | `[crates/uv-tool/src/lib.rs:157-181]()` |
| `InstalledTools::from_settings()` | Locates the tools directory from `UV_TOOL_DIR` or data stores | `[crates/uv-tool/src/lib.rs:133-141]()` |

Sources: `[crates/uv-tool/src/lib.rs:133-181]`, `[crates/uv-tool/src/tool.rs:15-37]()`

---

## 5. Tool Lifecycle Management

`uv` offers commands and logic to manage the lifecycle of installed tools, including listing, upgrading, auditing, and uninstalling `[crates/uv-tool/src/lib.rs:157-181]()`.

### Upgrade and List
- The `tool upgrade` command collects installed tools and performs upgrades with environment refreshes and reinstallation `[crates/uv-tool/src/lib.rs:157-181]()`.
- `InstalledTools::tools()` inspects the tool root directory and handles invalid names or missing receipts gracefully `[crates/uv-tool/src/lib.rs:157-181]()`.

### Uninstallation and Removal
- On uninstall, `uv` reads receipt manifests to enumerate executable entrypoints to remove, and deletes tool environments and receipts from disk `[crates/uv-tool/src/lib.rs:157-181]()`.

Sources: `[crates/uv-tool/src/lib.rs:157-181]()`

---

## 6. Executable Management and Windows Trampolines

### Entrypoint Handling
- Executables exposed by installed tools are discovered by inspecting metadata in the tool's virtual environment `[crates/uv/tests/tool/tool_install.rs:89-110]()`.
- On installation or upgrade, launcher scripts or binary trampolines are created in the user bin directory `[crates/uv/tests/tool/tool_install.rs:89-110]()`.

### Trampolines on Windows
- Windows uses wrapper executables to correctly configure environment variables (such as `PYVENV_LAUNCHER`) and spawn the isolated Python interpreter `[crates/uv/tests/tool/tool_install.rs:89-110]()`.

Sources: `[crates/uv/tests/tool/tool_install.rs:89-110]()`

---

# Page: Tool Environment Management

# Tool Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-audit/Cargo.toml](crates/uv-audit/Cargo.toml)
- [crates/uv-audit/src/service/mod.rs](crates/uv-audit/src/service/mod.rs)
- [crates/uv-audit/src/service/osv.rs](crates/uv-audit/src/service/osv.rs)
- [crates/uv-audit/src/service/project_status.rs](crates/uv-audit/src/service/project_status.rs)
- [crates/uv-audit/src/types.rs](crates/uv-audit/src/types.rs)
- [crates/uv-publish-commands/src/lib.rs](crates/uv-publish-commands/src/lib.rs)
- [crates/uv-redacted/src/policy.rs](crates/uv-redacted/src/policy.rs)
- [crates/uv-tool-commands/src/uninstall.rs](crates/uv-tool-commands/src/uninstall.rs)
- [crates/uv/src/commands/cache_size.rs](crates/uv/src/commands/cache_size.rs)
- [crates/uv/tests/build/cache_size.rs](crates/uv/tests/build/cache_size.rs)
- [crates/uv/tests/tool/tool_audit.rs](crates/uv/tests/tool/tool_audit.rs)
- [crates/uv/tests/tool/tool_dir.rs](crates/uv/tests/tool/tool_dir.rs)
- [crates/uv/tests/tool/tool_list.rs](crates/uv/tests/tool/tool_list.rs)
- [crates/uv/tests/tool/tool_uninstall.rs](crates/uv/tests/tool/tool_uninstall.rs)

</details>



Tool environment management in **uv** deals with the lifecycle, storage, and operational commands for Python environments that host user-installed or invoked tools. These environments isolate tools’ dependencies and maintain reproducibility, while enabling efficient reuse and upgrade paths.

This page covers the design and implementation details of:
- Types of tool environments (`ToolEnvironment`, `CachedEnvironment`, `EphemeralEnvironment`),
- Operations: list, upgrade, uninstall (`crates/uv-tool-commands/src/uninstall.rs`), and audit (`crates/uv-audit`),
- Locking strategies to ensure safe concurrent operations,
- Conflict detection and resolution when managing tool executables.

---

## Environment Types

uv distinguishes between different types of tool environments depending on persistence, caching, and execution scenarios:

### Overview of Environment Types and Usage

```mermaid
graph TB
    subgraph "Environment Types [crates/uv-tool/src/lib.rs]"
        TE["ToolEnvironment"]
        CE["CachedEnvironment"]
        EE["EphemeralEnvironment"]
    end

    subgraph "Storage Locations"
        TD["UV_TOOL_DIR/<package-name>"]
        CD["UV_CACHE_DIR/environments"]
        TMP["Temporary Directory"]
    end
    
    subgraph "Use Cases"
        TI["uv tool install"]
        TR["uv tool run"]
        TW["uv tool run --with"]
    end

    TI --> TE
    TR --> CE
    TR -.fallback.-> TE
    TW --> EE

    TE --> TD
    CE --> CD
    EE --> TMP
```
Sources:  
`[crates/uv-tool/src/lib.rs:31-63]()`  

- **`ToolEnvironment` (Persistent):** Created and persisted for tools installed via `uv tool install`. Each tool gets its isolated environment stored under the configured `UV_TOOL_DIR` path `[crates/uv-tool/src/lib.rs:133-141]()`.
- **`CachedEnvironment` (Semi-Persistent):** Used internally by `uv tool run` to cache resolved environments based on requirements hashes; stored in the global cache directory.
- **`EphemeralEnvironment` (Temporary):** Created on-demand for `uv tool run --with` or script execution cases where transient environments with parent overlays are needed.

Sources:  
`[crates/uv-tool/src/lib.rs:31-63]()`  
`[crates/uv-tool/src/lib.rs:133-141]()`  

---

## Tool-Specific Environments (Persistent)

This is the main mechanism for persisting a tool's environment after installation, supporting reuse on subsequent runs.

### ToolEnvironment Structure and Management

- **`ToolEnvironment`** wraps a `PythonEnvironment` and associates it with a `PackageName` `[crates/uv-tool/src/lib.rs:31-63]()`.
- It provides methods for querying the installed tool's version by inspecting the environment's `SitePackages` collection `[crates/uv-tool/src/lib.rs:43-52]()`.
- The installed tools collection is managed by `InstalledTools`, which resolves paths via `InstalledTools::from_settings` (checking `UV_TOOL_DIR` or defaulting to `StateStore` tool buckets) `[crates/uv-tool/src/lib.rs:133-141]()`.

Sources:  
`[crates/uv-tool/src/lib.rs:31-63]()`  
`[crates/uv-tool/src/lib.rs:133-141]()`  

---

## Cached and Ephemeral Environments

### Cached Environments

- Internally used by `uv tool run` for caching ephemeral resolutions of arbitrary requirements.
- Cached in the global cache directory keyed by a hash combining interpreter and resolved packages.

### Ephemeral Environments and Overlay Mechanism

- Used for on-the-fly environments in `uv tool run --with` or script execution.
- Supports overlaying a parent environment by emitting a `.pth` file named `_uv_ephemeral_overlay.pth` inside `site-packages`.

Sources:  
`[crates/uv-tool/src/lib.rs:31-63]()`  

---

## Tool Directory and Receipt Management

Installed tools are recorded with **tool receipts**, which capture requirements, options, and entrypoints metadata `[crates/uv-tool/src/tool.rs:17-37]()`.

### Tool Receipt Structure

The `Tool` struct represents the tool receipt metadata stored in `uv-receipt.toml` inside each tool environment directory `[crates/uv-tool/src/tool.rs:17-37]()`.

```mermaid
graph TB
    Tool["Tool [crates/uv-tool/src/tool.rs]"]
    Req["requirements: Vec<Requirement>"]
    Const["constraints: Vec<Requirement>"]
    Python["python: Option<PythonRequest>"]
    Entrypoints["entrypoints: Vec<ToolEntrypoint>"]
    Options["options: ToolOptions"]

    Tool --> Req
    Tool --> Const
    Tool --> Python
    Tool --> Entrypoints
    Tool --> Options
```
Sources:  
`[crates/uv-tool/src/tool.rs:17-37]()`  

- **Requirements:** User-specified top-level packages (including `--with` dependencies) `[crates/uv-tool/src/tool.rs:18-22]()`.
- **Python:** Information on requested Python interpreter for environment `[crates/uv-tool/src/tool.rs:31-32]()`.
- **Entrypoints:** Executable script metadata (`ToolEntrypoint`) installed alongside the tool `[crates/uv-tool/src/tool.rs:33-34]()`.
- **Options:** Installation options (`ToolOptions`) used for the tool `[crates/uv-tool/src/tool.rs:35-36]()`.

This receipt is critical for verifying tool environment integrity, upgrades, and uninstallation.

Sources:  
`[crates/uv-tool/src/tool.rs:17-37]()`  

---

## Operations and Conflict Resolution

### Upgrade Operation

- Iterates over installed tools to check if upgrades are necessary via `--all` or specific package arguments.
- Compares the current environment and installed packages with the latest resolved packages for the requested interpreter.
- If upgrade is required, the environment is regenerated, entrypoints are updated, and `uv-receipt.toml` is rewritten.

Sources:  
`[crates/uv-tool/src/lib.rs:31-63]()`  

### Uninstall Operation

- Handled in `crates/uv-tool-commands/src/uninstall.rs` via `uninstall` and `do_uninstall` functions `[crates/uv-tool-commands/src/uninstall.rs:16-49]()`.
- Acquires the installed tools lock, iterates through requested package names, or discovers all installed tool receipts.
- Removes the tool's environment directory (`InstalledTools::remove_environment`) and deletes associated entrypoint executables `[crates/uv-tool-commands/src/uninstall.rs:135-177]()`.
- Preserves the root directory and its lock file to prevent race conditions with concurrent commands `[crates/uv-tool-commands/src/uninstall.rs:37-39]()`.

Sources:  
`[crates/uv-tool-commands/src/uninstall.rs:16-177]()`  

### Audit Operation (`uv-audit`)

- Scans installed tool environments or project dependencies for known security vulnerabilities via integration with advisory databases (such as OSV via `crates/uv-audit/src/service/osv.rs`) `[crates/uv-audit/src/service/osv.rs:1-8]()`.
- Uses domain types like `Vulnerability`, `Dependency`, and `VulnerabilityID` (`[crates/uv-audit/src/types.rs:11-52]()`, `[crates/uv-audit/src/types.rs:83-102]()`) to track adverse project statuses or CVE records.
- Requires explicit network access or flag configurations, failing safely in offline environments unless overridden `[crates/uv/tests/tool/tool_audit.rs:76-114]()`.

Sources:  
`[crates/uv-audit/src/service/osv.rs:1-30]()`  
`[crates/uv-audit/src/types.rs:11-52](), [crates/uv-audit/src/types.rs:83-102]()`  
`[crates/uv/tests/tool/tool_audit.rs:76-114]()`  

### Conflict Resolution in Executables

- When invoking tools, `uv` checks if executables are ambiguous (provided by multiple installed packages).
- Scans installed `SitePackages` to find which packages provide the requested executable.
- If a tool provides no executables or if multiple tools provide duplicates, informative errors are shown via `Error::MissingToolPackage` or related variants `[crates/uv-tool/src/lib.rs:83-91]()`.

Sources:  
`[crates/uv-tool/src/lib.rs:83-91]()`  

---

## Tool Environment Locking

Concurrent operations on tool environments (install, uninstall, upgrade) require locking to prevent corruption or race conditions.

| Component                      | Role                                      | Location                         |
|-------------------------------|-------------------------------------------|---------------------------------|
| `InstalledTools::tools`        | Discover installed tools under root       | `crates/uv-tool/src/lib.rs`     |
| `ToolEnvironment`             | Encapsulate python environment & name     | `crates/uv-tool/src/lib.rs`     |

### Tool Installation Locks (Preview Feature)

- Locking behavior during tool creation and upgrade is gated behind preview feature flags.
- When enabled, environment directory and receipt modifications are guarded atomically.
- This prevents concurrent installs or upgrades to the same tool instance.

Sources:  
`[crates/uv-tool/src/lib.rs:113-181]()`  

---

## Summary Diagram: Tool Environment Lifecycle in Code

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        TI["uv_tool_commands::uninstall::uninstall"] --> DU["uv_tool_commands::uninstall::do_uninstall"]
        DU --> UT["uv_tool_commands::uninstall::uninstall_tool"]
        UT --> RE["InstalledTools::remove_environment"]
        OSV["crates::uv_audit::service::osv::API_BASE"] --> V["crates::uv_audit::types::Vulnerability"]
        V --> D["crates::uv_audit::types::Dependency"]
    end

    subgraph "Natural Language Space"
        ToolUninstall["Tool Uninstall Operation"] --> RE
        ToolAudit["Tool Audit Operation"] --> OSV
    end
```
Sources:  
`[crates/uv-tool-commands/src/uninstall.rs:16-177]()`  
`[crates/uv-audit/src/service/osv.rs:28-30]()`  
`[crates/uv-audit/src/types.rs:11-52](), [crates/uv-audit/src/types.rs:83-102]()`  

---

# References and Further Reading

- Tool environment creation and management:  
  `[crates/uv-tool/src/lib.rs:31-63]()`
- Tool uninstall command logic:  
  `[crates/uv-tool-commands/src/uninstall.rs:16-177]()`
- Tool receipt structure and handling:  
  `[crates/uv-tool/src/tool.rs:17-37]()`
- Vulnerability auditing and types:  
  `[crates/uv-audit/src/service/osv.rs:1-30]()`, `[crates/uv-audit/src/types.rs:9-52]()`

---

# Page: Authentication and Security

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-auth/Cargo.toml](crates/uv-auth/Cargo.toml)
- [crates/uv-auth/src/cache.rs](crates/uv-auth/src/cache.rs)
- [crates/uv-auth/src/credentials.rs](crates/uv-auth/src/credentials.rs)
- [crates/uv-auth/src/index.rs](crates/uv-auth/src/index.rs)
- [crates/uv-auth/src/keyring.rs](crates/uv-auth/src/keyring.rs)
- [crates/uv-auth/src/middleware.rs](crates/uv-auth/src/middleware.rs)
- [crates/uv-auth/src/providers.rs](crates/uv-auth/src/providers.rs)
- [crates/uv-auth/src/realm.rs](crates/uv-auth/src/realm.rs)

</details>



This page provides an overview of how `uv` manages authentication and security for package registries, cloud services, and distribution. `uv` incorporates multiple authentication mechanisms ranging from standard HTTP Basic authentication to advanced cloud-provider signing and OIDC-based trusted publishing flows.

As a parent page, this section focuses on credential resolution, storage backends, security features, and the `uv auth` CLI utilities at a high level. Detailed coverage on HTTP authentication middleware, credential stores, keyring integration, TLS, and publishing flows appear in the dedicated child pages:
- [HTTP Authentication and Credential Management](#10.1)
- [Package Publishing](#10.2)

---

## System Overview

Authentication in `uv` is handled primarily by the `uv-auth` crate, which provides an HTTP middleware layer (`AuthMiddleware`) and unified credential management with caching (`CredentialsCache`) and extensible backend providers [crates/uv-auth/src/middleware.rs:175-195](), [crates/uv-auth/src/cache.rs:35-42](). This system is designed to fetch and apply credentials from various sources in a secure, hierarchical manner.

The credential resolution flow includes:

1. In-memory cache (`CredentialsCache`) for shared `Authentication` objects scoped by URL realms and usernames.
2. Credentials embedded directly in URLs.
3. `.netrc` file support for legacy credential storage.
4. System or subprocess keyring integration through `KeyringProvider`.
5. Plaintext TOML credential files via `TextCredentialStore`.
6. Cloud-provider signing via `S3EndpointProvider`, `GcsEndpointProvider`, and `AzureEndpointProvider`.
7. Special platform token injection like Hugging Face tokens (`HuggingFaceProvider`).

This layered approach allows transparent, flexible, and optimized authentication across multiple backend services, including package registries and object storages.

### Credential Resolution Logic

This diagram shows the high-level natural language workflow alongside the key code entities involved in resolving credentials when `uv` makes network requests.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User / Environment"]
        Index["Package Index (PyPI/Private)"]
        Cloud["Cloud Provider (S3/GCS/Azure)"]
    end

    subgraph "CodeEntitySpace"
        AM["AuthMiddleware"]
        CC["CredentialsCache"]
        KP["KeyringProvider"]
        TS["TextCredentialStore"]
        EP_S3["S3EndpointProvider"]
        EP_GCS["GcsEndpointProvider"]
        EP_AZ["AzureEndpointProvider"]
        HF_P["HuggingFaceProvider"]
    end

    User -->|"uv install / publish"| AM
    AM -->|"1. Check Memory Cache"| CC
    AM -->|"2. Check URL Credentials"| AM
    AM -->|"3. Check .netrc"| AM
    AM -->|"4. Check Keyring"| KP
    AM -->|"5. Check Config File"| TS
    AM -->|"6. Check Cloud Signing"| EP_S3
    AM -->|"6. Check Cloud Signing"| EP_GCS
    AM -->|"6. Check Cloud Signing"| EP_AZ
    AM -->|"7. Check HF Provider"| HF_P
    AM -->|"8. Request with Headers/Signature"| Index
    AM --> Cloud
```

Sources: [crates/uv-auth/src/middleware.rs:175-195](), [crates/uv-auth/src/credentials.rs:207-227](), [crates/uv-auth/src/keyring.rs:17-73](), [crates/uv-auth/src/middleware.rs:15-27](), [crates/uv-auth/src/providers.rs:43-60]()

---

## HTTP Authentication and Credential Management

The core HTTP authentication integration is implemented as an asynchronous middleware struct called `AuthMiddleware`. It intercepts outbound HTTP requests and applies authentication headers or signatures as appropriate [crates/uv-auth/src/middleware.rs:175-195]().

Credentials are resolved in the following prioritized sources:

- **In-Memory Cache (`CredentialsCache`)**: Uses a trie-based URL cache and realm/user grouping for efficient lookup, avoiding repeated credential fetches [crates/uv-auth/src/cache.rs:35-42]().
- **URL Embedded Credentials**: Parses basic auth credentials directly from URLs via `Credentials::from_url` [crates/uv-auth/src/credentials.rs:225-228]().
- **`.netrc` Files**: Loaded lazily with read-only fallback if no file exists; supports host-based matching via `NetrcMode` [crates/uv-auth/src/middleware.rs:45-81]().
- **System or Subprocess Keyring (`KeyringProvider`)**: Supports native OS keyrings or subprocess calls to `keyring` executable with secure credential storage and retrieval [crates/uv-auth/src/keyring.rs:17-73]().
- **Plaintext Credential Store (`TextCredentialStore`)**: Allows storing credentials in a user-editable local TOML file, auto-loaded asynchronously through `TextStoreMode` [crates/uv-auth/src/middleware.rs:84-142]().

For more details, see [HTTP Authentication and Credential Management](#10.1).

Sources: [crates/uv-auth/src/middleware.rs:45-195](), [crates/uv-auth/src/keyring.rs:17-73](), [crates/uv-auth/src/cache.rs:35-42](), [crates/uv-auth/src/credentials.rs:225-228]()

---

## Package Publishing

`uv publish` leverages the authentication infrastructure to securely upload artifacts to package indices, often PyPI or private registries. This includes support for bearer tokens (`Credentials::Bearer`) as well as trusted publishing via OIDC, enabling passwordless CI/CD workflows [crates/uv-auth/src/credentials.rs:32-37]().

Credentials are scoped to individual package indices or multi-index configurations via the `Indexes` and `AuthPolicy` abstractions [crates/uv-auth/src/index.rs:22-61]().

Publishing operations involve:

- Token management integrated with the `uv auth` CLI.
- Secure upload steps with bearer or basic HTTP authentication.
- Support for multi-index token reuse or separate authentication.

For comprehensive guidance, see [Package Publishing](#10.2).

Sources: [crates/uv-auth/src/credentials.rs:32-37](), [crates/uv-auth/src/index.rs:22-61]()

---

## Security Architectures

### Credential Storage Backends

`uv` implements several backends for credential persistence, balancing convenience and security:

| Backend        | Code Entity             | Description                                                 |
|----------------|------------------------|-------------------------------------------------------------|
| **System Keyring** | `KeyringProvider`          | Uses the native OS keyring or subprocess call to store and retrieve credentials securely [crates/uv-auth/src/keyring.rs:34-38](). |
| **Local TOML Store** | `TextCredentialStore`       | A plaintext TOML file for credential storage, mainly for development or fallback [crates/uv-auth/src/middleware.rs:84-142](). |

These backends are wrapped and queried by `AuthMiddleware` during request processing.

Sources: [crates/uv-auth/src/middleware.rs:84-195](), [crates/uv-auth/src/keyring.rs:34-38](), [crates/uv-auth/src/credentials.rs:24-37]()

---

### Code Entity Mapping: Security Components

Below is a class diagram mapping how security and authentication entities relate within the `uv` Rust codebase.

```mermaid
classDiagram
    class AuthMiddleware {
        +netrc: NetrcMode
        +text_store: TextStoreMode
        +keyring: Option~KeyringProvider~
        +cache: Arc~CredentialsCache~
        +s3_credential_state: Mutex~S3CredentialState~
        +gcs_credential_state: Mutex~GcsCredentialState~
        +azure_credential_state: Mutex~AzureCredentialState~
        +indexes: Indexes
        +only_authenticated: bool
    }
    class Credentials {
        <<enumeration>>
        Basic
        Bearer
    }
    class KeyringProvider {
        +backend: KeyringProviderBackend
        +store(url, credentials)
        +remove(url, username)
    }
    class TextCredentialStore {
        +load_default_store()
        +read(path)
    }
    class CredentialsCache {
        +realms: RwLock~FxHashMap~
        +urls: RwLock~UrlTrie~
        +fetches: FxOnceMap~FetchUrl, Authentication~
        +store_credentials_from_url()
        +get_realm()
        +get_url()
    }
    class Realm {
        +scheme: SmallString
        +host: Option~SmallString~
        +port: Option~u16~
    }

    AuthMiddleware ..> Credentials : Uses
    AuthMiddleware ..> KeyringProvider : Calls
    AuthMiddleware ..> TextCredentialStore : Loads
    AuthMiddleware ..> CredentialsCache : Updates, Queries
    CredentialsCache ..> Realm : Uses for caching keys
    KeyringProvider ..> Credentials : Returns credentials
```

Sources: [crates/uv-auth/src/middleware.rs:175-195](), [crates/uv-auth/src/credentials.rs:24-37](), [crates/uv-auth/src/keyring.rs:17-118](), [crates/uv-auth/src/cache.rs:35-42](), [crates/uv-auth/src/realm.rs:25-30]()

---

## Security Features

- **Redacted Logging**: All sensitive credentials such as tokens or passwords are wrapped by safe URL wrappers from `uv-redacted` to prevent leaking secrets in logs or tracing output [crates/uv-auth/src/middleware.rs:12]().
- **Credential Scoping by Realm**: Credentials are indexed by `Realm` — a domain, scheme, and port triple — to prevent leaking credentials across unrelated hosts or scheme changes [crates/uv-auth/src/realm.rs:25-30]().
- **Cloud Provider Signing**: Native support for AWS S3 (`S3EndpointProvider`), Google Cloud Storage (`GcsEndpointProvider`), and Azure endpoints (`AzureEndpointProvider`) integrates `reqsign` signers via dedicated endpoint providers. These include caching the expensive signer initialization to optimize repeated requests [crates/uv-auth/src/providers.rs:62-175]().
- **Hugging Face Token Support**: Automatic injection of bearer tokens for the Hugging Face hub by detecting environment variables via `HuggingFaceProvider`, supporting modern private model accesses [crates/uv-auth/src/providers.rs:21-60]().
- **CI Environment Awareness**: Detects Dependabot environment by inspecting environment variables (`DEPENDABOT`) via `IS_DEPENDABOT` to adapt authentication behavior, improving automation friendliness [crates/uv-auth/src/middleware.rs:30-31]().

These features combine to ensure security best practices while maintaining seamless developer and automation experiences.

Sources: [crates/uv-auth/src/middleware.rs:12-195](), [crates/uv-auth/src/cache.rs:35-42](), [crates/uv-auth/src/credentials.rs:24-37](), [crates/uv-auth/src/providers.rs:21-175](), [crates/uv-auth/src/realm.rs:25-30]()

---

## The `uv auth` CLI

`uv` exposes credential management commands for login, logout, and token handling through its `uv auth` CLI front-end. This utility interfaces with the credential caches, keyring backends, and plaintext stores to allow users and automated systems to manage credentials securely and conveniently.

The CLI supports:

- Storing credentials interactively or via environment.
- Clearing cached credentials.
- Printing tokens for use with other tools.
- Integrating with OS-native keyrings when available.

See the dedicated child page [HTTP Authentication and Credential Management](#10.1) for detailed CLI usage, configuration options, and security considerations.

Sources: [crates/uv-auth/src/keyring.rs:75-132]()

---

This page is a high-level overview. For in-depth details, refer to the child pages:

- [HTTP Authentication and Credential Management](#10.1)
- [Package Publishing](#10.2)

---

# Summary Diagram: Natural Language Features to Core Code Entities

```mermaid
graph TD
    UI["User / CLI (`uv auth`, `uv install`, `uv publish`)"]
    AM["AuthMiddleware (crates/uv-auth/src/middleware.rs)"]
    CC["CredentialsCache (crates/uv-auth/src/cache.rs)"]
    KP["KeyringProvider (crates/uv-auth/src/keyring.rs)"]
    TS["TextCredentialStore (crates/uv-auth/src/middleware.rs)"]
    RP["Realm (crates/uv-auth/src/realm.rs)"]
    PV["Preview Features (uv_preview)"]
    EP["Endpoint Providers (S3/GCS/Azure) (crates/uv-auth/src/providers.rs)"]
    HF["HuggingFaceProvider (crates/uv-auth/src/providers.rs)"]
    CD["Credential Data Structures (`Credentials`, `Authentication`) (crates/uv-auth/src/credentials.rs)"]
    PKG["Package Index / Cloud Services"]

    UI --> AM
    AM --> CC
    AM --> KP
    AM --> TS
    AM --> EP
    AM --> HF
    AM --> PV
    AM --> RP
    CC --> CD
    KP --> CD
    TS --> CD
    EP --> CD
    HF --> CD
    AM --> PKG
```

Sources: [crates/uv-auth/src/middleware.rs:175-195](), [crates/uv-auth/src/cache.rs:35-42](), [crates/uv-auth/src/keyring.rs:17-73](), [crates/uv-auth/src/providers.rs:21-175](), [crates/uv-auth/src/realm.rs:25-30](), [crates/uv-auth/src/credentials.rs:24-37]()

---

# End of "10. Authentication and Security" page

---

# Page: HTTP Authentication and Credential Management

# HTTP Authentication and Credential Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-auth/Cargo.toml](crates/uv-auth/Cargo.toml)
- [crates/uv-auth/src/cache.rs](crates/uv-auth/src/cache.rs)
- [crates/uv-auth/src/credentials.rs](crates/uv-auth/src/credentials.rs)
- [crates/uv-auth/src/index.rs](crates/uv-auth/src/index.rs)
- [crates/uv-auth/src/keyring.rs](crates/uv-auth/src/keyring.rs)
- [crates/uv-auth/src/lib.rs](crates/uv-auth/src/lib.rs)
- [crates/uv-auth/src/middleware.rs](crates/uv-auth/src/middleware.rs)
- [crates/uv-auth/src/providers.rs](crates/uv-auth/src/providers.rs)
- [crates/uv-auth/src/realm.rs](crates/uv-auth/src/realm.rs)
- [crates/uv-auth/src/service.rs](crates/uv-auth/src/service.rs)
- [crates/uv-auth/src/store.rs](crates/uv-auth/src/store.rs)
- [crates/uv-cli/src/compat.rs](crates/uv-cli/src/compat.rs)
- [crates/uv-client/src/retry.rs](crates/uv-client/src/retry.rs)
- [crates/uv-client/src/tls.rs](crates/uv-client/src/tls.rs)
- [crates/uv-client/tests/it/cached_client.rs](crates/uv-client/tests/it/cached_client.rs)
- [crates/uv-client/tests/it/http_util.rs](crates/uv-client/tests/it/http_util.rs)
- [crates/uv-client/tests/it/ssl_certs.rs](crates/uv-client/tests/it/ssl_certs.rs)
- [crates/uv-distribution-types/src/index.rs](crates/uv-distribution-types/src/index.rs)
- [crates/uv-distribution-types/src/index_url.rs](crates/uv-distribution-types/src/index_url.rs)
- [crates/uv-git-types/Cargo.toml](crates/uv-git-types/Cargo.toml)
- [crates/uv-pep508/Cargo.toml](crates/uv-pep508/Cargo.toml)
- [crates/uv-pep508/src/lib.rs](crates/uv-pep508/src/lib.rs)
- [crates/uv-pep508/src/unnamed.rs](crates/uv-pep508/src/unnamed.rs)
- [crates/uv-pep508/src/verbatim_url.rs](crates/uv-pep508/src/verbatim_url.rs)
- [crates/uv-redacted/Cargo.toml](crates/uv-redacted/Cargo.toml)
- [crates/uv-redacted/src/lib.rs](crates/uv-redacted/src/lib.rs)
- [crates/uv/src/commands/auth/helper.rs](crates/uv/src/commands/auth/helper.rs)
- [crates/uv/src/commands/auth/login.rs](crates/uv/src/commands/auth/login.rs)
- [crates/uv/src/commands/auth/logout.rs](crates/uv/src/commands/auth/logout.rs)
- [crates/uv/src/commands/auth/token.rs](crates/uv/src/commands/auth/token.rs)
- [crates/uv/tests/it/auth.rs](crates/uv/tests/it/auth.rs)
- [docs/concepts/authentication/certificates.md](docs/concepts/authentication/certificates.md)

</details>



The `uv-auth` crate provides a comprehensive system for managing HTTP authentication in `uv`, including credential storage, retrieval, caching, and request signing. It supports multiple authentication mechanisms and backends, integrates with system keyrings, netrc files, plaintext stores, and cloud provider signers. The `uv auth` CLI exposes login, logout, token, and helper commands for user interaction. This page describes the architecture, key code entities, credential resolution flow, storage backends, middleware, TLS handling, cloud endpoints, and security considerations.

---

## Overview

Authentication in `uv` is designed around robust middleware (`AuthMiddleware`) that intercepts HTTP requests, resolves credentials from multiple sources, manages them in caches, integrates with keyring and plaintext stores, and supports cloud-specific signing. The system supports:

- HTTP Basic and Bearer token schemes
- Credentials from URLs, environment variables, netrc, plaintext TOML, and the system keyring
- Realm-aware credential caching keyed by URL origins
- Service-specific credential storage and retrieval APIs
- Cloud provider endpoint signing (S3, GCS, Azure)
- CLI tools for explicit login, logout, token retrieval, and helper operations

### Key Components

| Component | Role | Location |
|---|---|---|
| `AuthMiddleware` | `reqwest` middleware adding auth headers/signatures; resolves credentials from caches/stores | [crates/uv-auth/src/middleware.rs:175-193]() |
| `CredentialsCache` | In-memory global cache keyed by `Realm` and URL for fast credential lookup | [crates/uv-auth/src/cache.rs]() |
| `KeyringProvider` | System-native keyring interface for secure credential storage and retrieval | [crates/uv-auth/src/keyring.rs:17-41]() |
| `TextCredentialStore` | Plaintext TOML credential store with file locking | [crates/uv-auth/src/store.rs:22-29]() |
| `AuthBackend` | Abstraction over keyring or text store selected based on preview feature | [crates/uv-auth/src/store.rs:22-55]() |
| Credential types & parsing | HTTP `Basic` and `Bearer` credential structs; URL extraction; netrc integration | [crates/uv-auth/src/credentials.rs:25-232]() |
| Cloud Endpoint Providers | Specialized signing for Azure, GCS, S3 endpoints using `reqsign` | [crates/uv-auth/src/providers.rs]() |

Sources: [crates/uv-auth/src/middleware.rs:175-193](), [crates/uv-auth/src/cache.rs](), [crates/uv-auth/src/keyring.rs:17-41](), [crates/uv-auth/src/store.rs:22-55](), [crates/uv-auth/src/credentials.rs:25-232](), [crates/uv-auth/src/providers.rs]().

---

## Data Flow: Credential Resolution

When a `reqwest` request is executed, the `AuthMiddleware` attempts to populate authentication headers by resolving credentials as follows:

1. Check in-memory `CredentialsCache` for cached credentials by URL or realm [crates/uv-auth/src/cache.rs]()
2. Check environment variables relevant to configured indexes/providers [crates/uv-auth/src/middleware.rs:30-31]()
3. Check plaintext TOML credential store (`TextCredentialStore`) [crates/uv-auth/src/middleware.rs:84-142]()
4. Check `.netrc` file for machine-specific entries [crates/uv-auth/src/middleware.rs:46-81]()
5. Check system keyring via `KeyringProvider` [crates/uv-auth/src/keyring.rs:17-192]()
6. Invoke cloud endpoint providers (e.g., S3, GCS, Azure) to sign requests, if configured [crates/uv-auth/src/middleware.rs:15-17]()
7. Fail gracefully or retry authentication on `401 Unauthorized`

### Authentication Flow Mapping

```mermaid
graph TD
    REQ["reqwest::Request"] --> MW["AuthMiddleware::handle(Request)"]
    MW --> NEXT["Next::run(Request)"]

    MW --> CACHE["CredentialsCache::get_url(Url, Username)"]
    MW --> ENV["Env Vars & Index Auth Policies"]
    MW --> TEXTSTORE["TextStoreMode::get() -> TextCredentialStore"]
    MW --> NETRC["NetrcMode::get() -> Netrc"]
    MW --> KEYRING["KeyringProvider::fetch(Url, Option<Username>)"]
    MW --> CLOUD["Cloud Endpoint Providers S3/GCS/Azure Signers"]

    CACHE -.-> AUTH["Cached Authentication"]
    TEXTSTORE -.-> AUTH
    NETRC -.-> AUTH
    KEYRING -.-> AUTH
    CLOUD -.-> SIGNER["reqsign::Signer"]

    AUTH --> MW
```

This diagram illustrates how `AuthMiddleware` in `uv-auth` resolves credentials before sending an HTTP request, consulting various sources in priority order.

Sources: [crates/uv-auth/src/middleware.rs:170-193](), [crates/uv-auth/src/cache.rs](), [crates/uv-auth/src/keyring.rs:17-41](), [crates/uv-auth/src/store.rs:84-141](), [crates/uv-auth/src/providers.rs]().

---

## Authentication Middleware

The core of runtime authentication is the `AuthMiddleware` struct implementing `reqwest_middleware::Middleware` [crates/uv-auth/src/middleware.rs:175-193](). Its main responsibilities include:

- Intercepting all HTTP requests handled by `reqwest`
- Looking up credentials for the target URL or its realm prefix
- Injecting appropriate `Authorization` headers for Basic or Bearer tokens
- Invoking cloud-specific signing logic (S3, Azure, GCS)
- Managing a retry loop on 401 Unauthorized to dynamically discover credentials
- Propagating authentication state in a global cache

### Important Fields and Modes

- `netrc: NetrcMode` — handles loading and caching `.netrc` files automatically [crates/uv-auth/src/middleware.rs:46-81]().
- `text_store: TextStoreMode` — async loads plaintext credential TOML store [crates/uv-auth/src/middleware.rs:84-142]().
- `keyring: Option<KeyringProvider>` — native system keyring interface [crates/uv-auth/src/middleware.rs:178]().
- `cache: Arc<CredentialsCache>` — global in-memory cache shared across requests [crates/uv-auth/src/middleware.rs:180]().
- `indexes: Indexes` — holds auth policies configured per package index [crates/uv-auth/src/middleware.rs:182]().
- `only_authenticated: bool` — enforces sending only authenticated requests [crates/uv-auth/src/middleware.rs:185]().
- Separate mutex-guarded caches for S3, GCS, and Azure cloud credentials [crates/uv-auth/src/middleware.rs:187-191]().

The middleware gracefully handles errors in credential parsing and loading, logs debug/info events, and respects environment variables like `DEPENDABOT` [crates/uv-auth/src/middleware.rs:30-31]().

Sources: [crates/uv-auth/src/middleware.rs:175-210](), [crates/uv-auth/src/middleware.rs:46-81]().

---

## Credential Storage Backends

`uv` supports two credential storage backends, selectable based on the `native-auth` preview feature [crates/uv-auth/src/store.rs:32-36]():

### System Keyring (`KeyringProvider`)

When native auth is enabled, credentials are stored securely in the OS keyring, interfaced through the `uv-keyring` crate [crates/uv-auth/src/keyring.rs:24](). This includes:

- Storing credentials with a `uv:` service prefix to avoid conflicts [crates/uv-auth/src/keyring.rs:10-132]().
- Support for native keyring libraries on macOS, Windows, and Linux [crates/uv-auth/Cargo.toml:20]().
- Removal and fetching of credentials keyed by service and username [crates/uv-auth/src/keyring.rs:138-192]().
- Sanitizing URLs by stripping embedded credentials before storage [crates/uv-auth/src/keyring.rs:94]().
- Using host-level or URL path-level determinations for service names [crates/uv-auth/src/keyring.rs:97-111]().

The `KeyringProvider` supports subcommands like store, fetch, and remove with async interfaces and detailed tracing [crates/uv-auth/src/keyring.rs:78-192]().

### Text Credential Store (`TextCredentialStore`)

The default backend uses plaintext TOML stored in a user config directory with file-level locking:

- Credentials schema supports `basic` username/password and `bearer` token [crates/uv-auth/src/store.rs:58-70]().
- Stored as a TOML file, typically at `$XDG_STATE_HOME/uv/credentials.toml` [crates/uv-auth/src/store.rs:39]().
- Uses `uv_fs::LockedFile` for concurrent safe read/write operations [crates/uv-auth/src/store.rs:28]().
- Supports removal and insertion of credential entries [crates/uv-auth/src/store.rs:125]().
- Loading and saving are asynchronous and error-aware [crates/uv-auth/src/middleware.rs:99-128]().

### Auth Backend Selection

The `AuthBackend` enumeration abstracts over these backends, selecting the system keyring if `native-auth` is enabled, or the text store otherwise [crates/uv-auth/src/store.rs:22-55]().

Sources: [crates/uv-auth/src/keyring.rs:1-192](), [crates/uv-auth/src/store.rs:22-55](), [crates/uv-auth/src/store.rs:143-194]().

---

## In-Memory Caching: `CredentialsCache`

`CredentialsCache` is a thread-safe global cache used by the middleware to avoid costly credential store lookups per request:

- Implements two primary maps: one keyed by `(Realm, Username)` and another using a URL trie (`UrlTrie`) keyed by exact URL [crates/uv-auth/src/cache.rs]().
- Uses `RwLock` for concurrent read/write access [crates/uv-auth/src/cache.rs]().
- Inserts and retrieves `Arc<Authentication>` wrappers around credentials [crates/uv-auth/src/cache.rs]().
- Prevents caching of empty credentials [crates/uv-auth/src/cache.rs]().
- Shares credentials across uv clients during a single process invocation [crates/uv-auth/src/middleware.rs:179-180]().

### Diagram: CredentialsCache Structure

```mermaid
classDiagram
class CredentialsCache {
    +fetches: FxOnceMap<(FetchUrl, Username), Option<Arc<Authentication>>>
    +realms: RwLock<FxHashMap<(Realm, Username), Arc<Authentication>>>
    +urls: RwLock<UrlTrie<Arc<Authentication>>>
    +get_url(url, username): Option<Arc<Authentication>>
    +get_realm(realm, username): Option<Arc<Authentication>>
    +insert(url, credentials)
}
class UrlTrie {
    +insert(url, value)
    +get(url): Option<value>
}
CredentialsCache --> UrlTrie : manages
```

Sources: [crates/uv-auth/src/cache.rs]().

---

## Credential Types and Parsing

The system uses strong types for credentials defined in `credentials.rs`:

- `Credentials` enum supports:
  - `Basic { username: Username, password: Option<Password> }` [crates/uv-auth/src/credentials.rs:27-32]()
  - `Bearer { token: Token }` [crates/uv-auth/src/credentials.rs:34-37]()
- `Username`, `Password`, and `Token` are newtypes with custom debug redaction that output `****` [crates/uv-auth/src/credentials.rs:48-140]().
- Provides helpers for parsing credentials from URLs with Unicode validation [crates/uv-auth/src/credentials.rs:40-46]().
- Supports extracting credentials from netrc entries keyed by host [crates/uv-auth/src/credentials.rs:207-227]().
- Methods like `is_authenticated()` and `is_empty()` help determine valid credentials [crates/uv-auth/src/credentials.rs:187-202]().

Sources: [crates/uv-auth/src/credentials.rs:25-232]().

---

## The `uv auth` Command-Line Interface

`uv` exposes a dedicated credential management CLI suite:

| Command | Purpose | Location |
|---|---|---|
| `login` | Store credentials in backend; prompt if needed | [crates/uv/src/commands/auth/login.rs]() |
| `logout` | Remove credentials for a service and username | [crates/uv/src/commands/auth/logout.rs]() |
| `token` | Print stored token/password for a service | [crates/uv/src/commands/auth/token.rs]() |
| `helper` | Credential helper interface for external tools | [crates/uv/src/commands/auth/helper.rs]() |

The CLI carefully merges credentials from URLs and CLI flags, disallows conflicting username specifications, supports `--token` and `--password` options, and prints human-friendly success or error messages.

Sources: [crates/uv/src/commands/auth/login.rs](), [crates/uv/src/commands/auth/logout.rs](), [crates/uv/src/commands/auth/token.rs](), [crates/uv/src/commands/auth/helper.rs]().

---

## Cloud Provider Endpoint Authentication

`uv-auth` supports signing requests for various cloud-hosted package indices:

- **S3 (AWS)** — Signs requests with AWS Signature V4 via the `reqsign` crate [crates/uv-auth/src/credentials.rs:11]().
- **Google Cloud Storage (GCS)** — Uses Google default signer chains [crates/uv-auth/src/credentials.rs:13]().
- **Azure Blob Storage** — Signs requests using Azure Shared Key or OAuth [crates/uv-auth/src/credentials.rs:12]().

Configuration is automatically detected via environment variables like `UV_S3_ENDPOINT_URL`, `UV_GCS_ENDPOINT_URL`, and `UV_AZURE_ENDPOINT_URL` [crates/uv/tests/it/auth.rs:14-21](). Endpoint providers implement specific logic to sign URLs selectively, respecting stable API versions and preview flags [crates/uv-auth/src/middleware.rs:15-17](). There is also a `HuggingFaceProvider` for handling token injection for `huggingface.co` [crates/uv-auth/src/middleware.rs:16]().

Sources: [crates/uv-auth/src/providers.rs](), [crates/uv-auth/src/middleware.rs:11-17](), [crates/uv/tests/it/auth.rs:10-36]().

---

## TLS, Certificates, and URL Redaction

TLS certificate handling within `uv` respects environment variables and configuration settings:

- Supports explicit `SSL_CERT_FILE` and `SSL_CERT_DIR` to override trust roots.
- Uses `rustls-platform-verifier` for certificate chain validation.
- Allows user-supplied PEM bundles via CLI options to override all certificate sources for a single run [crates/uv-client/src/tls.rs]().

Redactions are applied to URLs for logging to prevent credential leakage, especially for sensitive query parameters like Azure's SAS token signature `sig` and AWS SigV4 parameters (`X-Amz-Credential`, `X-Amz-Security-Token`, `X-Amz-Signature`) [crates/uv-redacted/src/lib.rs](). The `DisplaySafeUrl` wrapper automatically masks secrets by default when formatted or logged [crates/uv-redacted/src/lib.rs]().

Sources: [crates/uv-client/src/tls.rs](), [crates/uv-redacted/src/lib.rs]().

---

## Security Considerations

- Debug output of sensitive types (`Password`, `Token`) is explicitly redacted to print `****` [crates/uv-auth/src/credentials.rs:105-140]().
- URLs exposed in logs have credentials removed or masked via `DisplaySafeUrl` [crates/uv-redacted/src/lib.rs]().
- The system prevents ambiguous credential scenarios by returning explicit errors instead of picking arbitrary usernames [crates/uv-auth/src/store.rs:125-129]().
- Unique service prefixing in the keyring (`uv:`) prevents cross-tool conflicts [crates/uv-auth/src/keyring.rs:10]().
- Binary token support allows arbitrary tokens beyond strict UTF-8 [crates/uv-auth/src/credentials.rs:111-134]().

Sources: [crates/uv-auth/src/credentials.rs:105-140](), [crates/uv-redacted/src/lib.rs](), [crates/uv-auth/src/keyring.rs:10](), [crates/uv-auth/src/store.rs:125-129]().

---

## Summary Diagram: Natural Language to Code Entity Space (Authentication)

```mermaid
graph TD
    A["RequestedHTTPRequest"] --> B["AuthMiddleware::handle(request)"]
    B --> C["CredentialsCache"]
    B --> D["TextCredentialStore"]
    B --> E["NetrcMode"]
    B --> F["KeyringProvider"]
    B --> G["AzureEndpointProvider"]
    B --> H["GcsEndpointProvider"]
    B --> I["S3EndpointProvider"]
    C --> J["RwLock_Realms_UrlTrie"]
    D --> K["LockedFile_credentials.toml"]
    E --> L["uv_netrc::Netrc"]
    F --> M["uv_keyring::Entry"]
    G --> N["reqsign::azure::DefaultSigner"]
    H --> O["reqsign::google::DefaultSigner"]
    I --> P["reqsign::aws::DefaultSigner"]
```

Sources: [crates/uv-auth/src/middleware.rs:175-193](), [crates/uv-auth/src/cache.rs](), [crates/uv-auth/src/keyring.rs:17-41](), [crates/uv-auth/src/store.rs:22-29](), [crates/uv-auth/src/providers.rs]().

---

## Summary Diagram: Command-to-Auth Backend Mapping

```mermaid
graph TD
    A["uv_auth_CLI_commands"] --> B["AuthBackend::from_settings(preview)"]
    B --> C["AuthBackend::System(KeyringProvider)"]
    B --> D["AuthBackend::TextStore(TextCredentialStore)"]

    A --> E["login.rs"]
    A --> F["logout.rs"]
    A --> G["token.rs"]

    E --> C
    F --> C
    G --> C
    E --> D
    F --> D
    G --> D
```

Sources: [crates/uv/src/commands/auth/login.rs](), [crates/uv/src/commands/auth/logout.rs](), [crates/uv/src/commands/auth/token.rs](), [crates/uv-auth/src/store.rs:22-55]().

---

# References

- [crates/uv-auth/src/middleware.rs:1-207]() — AuthMiddleware and credential resolution
- [crates/uv-auth/src/credentials.rs:1-232]() — Credential types and URL parsing
- [crates/uv-auth/src/keyring.rs:1-192]() — KeyringProvider interface
- [crates/uv-auth/src/store.rs:1-55]() — AuthBackend and credential store switching
- [crates/uv-auth/src/cache.rs]() — CredentialsCache implementation
- [crates/uv/src/commands/auth/login.rs]() — `uv auth login` implementation
- [crates/uv/src/commands/auth/logout.rs]() — `uv auth logout` implementation
- [crates/uv/src/commands/auth/token.rs]() — `uv auth token` implementation
- [crates/uv-auth/src/providers.rs]() — Cloud endpoint signers
- [crates/uv-client/src/tls.rs]() — TLS/certificates behavior
- [crates/uv-redacted/src/lib.rs]() — URL redaction logic

---

# Page: Package Publishing

# Package Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-client/Cargo.toml](crates/uv-client/Cargo.toml)
- [crates/uv-client/src/base_client.rs](crates/uv-client/src/base_client.rs)
- [crates/uv-client/src/cached_client.rs](crates/uv-client/src/cached_client.rs)
- [crates/uv-client/src/error.rs](crates/uv-client/src/error.rs)
- [crates/uv-client/src/flat_index.rs](crates/uv-client/src/flat_index.rs)
- [crates/uv-client/src/lib.rs](crates/uv-client/src/lib.rs)
- [crates/uv-client/src/registry_client.rs](crates/uv-client/src/registry_client.rs)
- [crates/uv-distribution-types/src/dist_error.rs](crates/uv-distribution-types/src/dist_error.rs)
- [crates/uv-distribution/src/distribution_database.rs](crates/uv-distribution/src/distribution_database.rs)
- [crates/uv-distribution/src/error.rs](crates/uv-distribution/src/error.rs)
- [crates/uv-distribution/src/source/mod.rs](crates/uv-distribution/src/source/mod.rs)
- [crates/uv-installer/src/preparer.rs](crates/uv-installer/src/preparer.rs)
- [crates/uv-publish/Cargo.toml](crates/uv-publish/Cargo.toml)
- [crates/uv-publish/src/lib.rs](crates/uv-publish/src/lib.rs)
- [crates/uv-publish/src/trusted_publishing.rs](crates/uv-publish/src/trusted_publishing.rs)
- [crates/uv-publish/src/trusted_publishing/pypi.rs](crates/uv-publish/src/trusted_publishing/pypi.rs)
- [crates/uv-python-managed/fetch-download-metadata.py.lock](crates/uv-python-managed/fetch-download-metadata.py.lock)
- [crates/uv-requirements-txt/Cargo.toml](crates/uv-requirements-txt/Cargo.toml)
- [crates/uv-requirements-txt/src/lib.rs](crates/uv-requirements-txt/src/lib.rs)
- [crates/uv-requirements-txt/src/requirement.rs](crates/uv-requirements-txt/src/requirement.rs)
- [crates/uv-requirements/Cargo.toml](crates/uv-requirements/Cargo.toml)
- [crates/uv-requirements/src/lib.rs](crates/uv-requirements/src/lib.rs)
- [crates/uv/tests/it/network.rs](crates/uv/tests/it/network.rs)
- [crates/uv/tests/it/publish.rs](crates/uv/tests/it/publish.rs)
- [crates/uv/tests/tool/tool_upgrade.rs](crates/uv/tests/tool/tool_upgrade.rs)
- [scripts/bump-workspace-crate-versions.py.lock](scripts/bump-workspace-crate-versions.py.lock)
- [scripts/check-trampoline-version-consistency.py.lock](scripts/check-trampoline-version-consistency.py.lock)
- [scripts/create-python-mirror.py.lock](scripts/create-python-mirror.py.lock)
- [scripts/generate-crate-readmes.py.lock](scripts/generate-crate-readmes.py.lock)
- [scripts/generate-known-stdlib.py.lock](scripts/generate-known-stdlib.py.lock)
- [scripts/publish/test_publish.py](scripts/publish/test_publish.py)
- [scripts/publish/test_publish.py.lock](scripts/publish/test_publish.py.lock)
- [scripts/release.sh](scripts/release.sh)
- [scripts/uv-run-remote-script-test.py.lock](scripts/uv-run-remote-script-test.py.lock)
- [scripts/vendor-packaging.py.lock](scripts/vendor-packaging.py.lock)
- [test/packages/built-by-uv/uv.lock](test/packages/built-by-uv/uv.lock)
- [uv.lock](uv.lock)

</details>



The `uv publish` command facilitates uploading built Python distributions (such as wheels and source distributions) to PyPI or alternative package indexes. It provides robust, secure publishing aligned with modern standards, including OAuth/OIDC trusted publishing flows, multi-index configuration handling, streaming large files, and credential management integration.

---

## System Architecture

The publishing architecture is divided across the CLI command layer, publishing session and preparation orchestration (`crates/uv-publish/src/lib.rs`), trusted publishing services (`crates/uv-publish/src/trusted_publishing.rs`), and registry-specific implementations (`crates/uv-publish/src/trusted_publishing/pypi.rs`).

- **CLI Layer**: Invokes options parsing and dispatches to the publishing runner.
- **Publish Session (`crates/uv-publish/src/lib.rs`)**: Manages file globbing, metadata reading (`PKG-INFO`), hashing, and multipart HTTP payload assembly [crates/uv-publish/src/lib.rs:52-122]().
- **Trusted Publishing (`crates/uv-publish/src/trusted_publishing.rs`)**: Implements ambient OIDC token detection for CI environments and token exchange logic [crates/uv-publish/src/trusted_publishing.rs:1-194]().

### Data Flow: CLI to Registry

This diagram bridges natural language system components to their exact code entities during a publishing operation:

```mermaid
graph TD
    subgraph "CLI Entrypoint"
        A["Publish CLI Command"] --> B["PublishSession::prepare [crates/uv-publish/src/lib.rs:52-93]"]
    end

    subgraph "Publishing Core (uv-publish)"
        B --> C["Metadata Extraction [crates/uv-publish/src/lib.rs:95-122]"]
        C --> D["TrustedPublishingService [crates/uv-publish/src/trusted_publishing.rs:128-174]"]
        D --> E["PyPIPublishingService [crates/uv-publish/src/trusted_publishing/pypi.rs:13-157]"]
        E --> F["Multipart Form Dispatch [crates/uv-publish/src/lib.rs:15-28]"]
    end

    subgraph "Network Transport"
        F --> G["reqwest::Client [crates/uv-publish/src/lib.rs:15-19]"]
        G --> H["Target Registry Legacy URL"]
    end
```

Sources:
- `crates/uv-publish/src/lib.rs` [15-122]()
- `crates/uv-publish/src/trusted_publishing.rs` [128-174]()
- `crates/uv-publish/src/trusted_publishing/pypi.rs` [13-157]()

---

## Authentication Flows

### Primary Authentication Methods

`uv publish` supports several authentication models:

| Method | Description | Key Code Entities |
| --- | --- | --- |
| Token Authentication | API tokens supplied via environment variables (`UV_PUBLISH_TOKEN`), command-line flags, or keyrings. | `uv_auth::Credentials`, `PublishSession` [crates/uv-publish/src/lib.rs:1-93]() |
| Trusted Publishing (OIDC) | Short-lived environment identity tokens exchanged for upload tokens on PyPI or compatible hosts. | `TrustedPublishingService`, `PyPIPublishingService` [crates/uv-publish/src/trusted_publishing.rs:128-174](), [crates/uv-publish/src/trusted_publishing/pypi.rs:13-157]() |
| Keyring Integration | Retrieves credentials dynamically from system keyrings using configurable backend providers. | `BaseClientBuilder` [crates/uv-client/src/base_client.rs:100-115]() |

Sources:
- `crates/uv-publish/src/lib.rs` [1-93]()
- `crates/uv-client/src/base_client.rs` [100-115]()
- `crates/uv-publish/src/trusted_publishing.rs` [128-174]()
- `crates/uv-publish/src/trusted_publishing/pypi.rs` [13-157]()

### Trusted Publishing (OIDC) Implementation

Trusted Publishing eliminates long-lived secrets in CI/CD pipelines by leveraging OIDC identity tokens provided by CI environments (such as GitHub Actions or GitLab CI). 

- The `TrustedPublishingService` trait defines asynchronous lifecycle methods [crates/uv-publish/src/trusted_publishing.rs:128-174]():
  - `audience()`: Retrieves the expected OIDC audience endpoint [crates/uv-publish/src/trusted_publishing.rs:133]() [crates/uv-publish/src/trusted_publishing/pypi.rs:63-92]().
  - `exchange_token()`: Exchanges the ambient CI OIDC token for a registry upload token [crates/uv-publish/src/trusted_publishing.rs:136-139]() [crates/uv-publish/src/trusted_publishing/pypi.rs:94-156]().
  - `burn_token()`: Revokes the temporary upload token after publishing completes [crates/uv-publish/src/trusted_publishing.rs:141-145]() [crates/uv-publish/src/trusted_publishing/pypi.rs:32-61]().
  - `get_token()`: Orchestrates the end-to-end token acquisition flow [crates/uv-publish/src/trusted_publishing.rs:148-173]().

- `PyPIPublishingService` implements these methods specifically for PyPI's OIDC API endpoints (`/_/oidc/audience`, `/mint-token`, and `/burn-token`) [crates/uv-publish/src/trusted_publishing/pypi.rs:13-157]().

Sources:
- `crates/uv-publish/src/trusted_publishing.rs` [128-174]()
- `crates/uv-publish/src/trusted_publishing/pypi.rs` [13-157]()

### Authentication Mapping Diagram

This diagram maps conceptual authentication steps directly to code functions and structs:

```mermaid
graph LR
    subgraph "Concept Space"
        S1["Ambient Token Detection"]
        S2["Audience Retrieval"]
        S3["Token Minting"]
        S4["Token Revocation"]
    end

    subgraph "Code Entity Space"
        E1["ambient_id::Detector [crates/uv-publish/src/trusted_publishing.rs:177-184]"]
        E2["PyPIPublishingService::audience [crates/uv-publish/src/trusted_publishing/pypi.rs:63-92]"]
        E3["PyPIPublishingService::exchange_token [crates/uv-publish/src/trusted_publishing/pypi.rs:94-156]"]
        E4["PyPIPublishingService::burn_token [crates/uv-publish/src/trusted_publishing/pypi.rs:32-61]"]
    end

    S1 --- E1
    S2 --- E2
    S3 --- E3
    S4 --- E4
```

Sources:
- `crates/uv-publish/src/trusted_publishing.rs` [177-184]()
- `crates/uv-publish/src/trusted_publishing/pypi.rs` [32-156]()

---

## Upload Implementation

### File Preparation and Metadata Validation

Input paths passed to `uv publish` are evaluated against glob patterns. `PublishSession::prepare` collects matching files and ensures each target is a valid wheel or source distribution [crates/uv-publish/src/lib.rs:52-93](). Metadata (such as `PKG-INFO` and core metadata versions) is extracted and verified asynchronously [crates/uv-publish/src/lib.rs:95-122]().

Sources:
- `crates/uv-publish/src/lib.rs` [52-122]()

### Upload Logic and HTTP Transport

- Uploads are dispatched as `multipart/form-data` HTTP POST requests utilizing `reqwest::Client` [crates/uv-publish/src/lib.rs:15-19]().
- Retry policies via `reqwest-retry` handle intermittent network failures [crates/uv-publish/src/lib.rs:20-22]().
- Concurrent uploads across multiple files are managed using a tokio `Semaphore` [crates/uv-publish/src/lib.rs:27]().
- Large archive streaming is implemented via `ReaderStream` to keep memory usage minimal [crates/uv-publish/src/lib.rs:28]().

Sources:
- `crates/uv-publish/src/lib.rs` [15-28]()

### Error Handling

Publishing errors are categorized into structured enums:
- `PublishError`: Top-level errors encompassing glob pattern failures, missing files, hash mismatches, and transport errors [crates/uv-publish/src/lib.rs:52-93]().
- `PublishPrepareError`: Failures during archive extraction, missing `PKG-INFO`, or invalid file extensions [crates/uv-publish/src/lib.rs:95-122]().
- `PublishSendError`: HTTP transport errors, status code failures (e.g., 403 Forbidden, 405 Method Not Allowed), and redirect realmMismatch errors [crates/uv-publish/src/lib.rs:125-156]().

Sources:
- `crates/uv-publish/src/lib.rs` [52-156]()

---

## Multi-Index Publishing Support

`uv publish` supports uploading to alternative indexes alongside PyPI:
- Users configure indexes in `pyproject.toml` or via CLI parameters, specifying a name, a simple index URL, and a `publish-url` [scripts/publish/test_publish.py:122-155]().
- Supported alternative registries include TestPyPI, GitLab Package Registry, Codeberg, and private corporate package mirrors [scripts/publish/test_publish.py:160-200]().

Sources:
- `scripts/publish/test_publish.py` [122-200]()

---

## Practical Notes and References

- **Username/Password Deprecation**: PyPI and modern package indexes reject traditional username/password authentication in favor of API tokens or OIDC trusted publishing [crates/uv/tests/it/publish.rs:75-100]().
- **CI Permissions**: GitHub Actions trusted publishing requires explicit workflow permissions (`id-token: write`) [crates/uv/tests/it/publish.rs:149-177]().
- **Integration Testing**: Publishing scenarios and test harnesses are located in `scripts/publish/test_publish.py` and integration tests in `crates/uv/tests/it/publish.rs` [scripts/publish/test_publish.py:1-198](), [crates/uv/tests/it/publish.rs:1-185]().

Sources:
- `crates/uv/tests/it/publish.rs` [75-177]()
- `scripts/publish/test_publish.py` [1-198]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/secure-token-service.json](.github/secure-token-service.json)
- [.github/workflows/bench.yml](.github/workflows/bench.yml)
- [.github/workflows/build-release-binaries.yml](.github/workflows/build-release-binaries.yml)
- [.github/workflows/check-docs.yml](.github/workflows/check-docs.yml)
- [.github/workflows/check-fmt.yml](.github/workflows/check-fmt.yml)
- [.github/workflows/check-generated-files.yml](.github/workflows/check-generated-files.yml)
- [.github/workflows/check-lint.yml](.github/workflows/check-lint.yml)
- [.github/workflows/check-lock.yml](.github/workflows/check-lock.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish-docs.yml](.github/workflows/publish-docs.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/publish-versions.yml](.github/workflows/publish-versions.yml)
- [.github/workflows/sync-python-releases.yml](.github/workflows/sync-python-releases.yml)
- [.github/workflows/test-windows-trampolines.yml](.github/workflows/test-windows-trampolines.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)

</details>



This page provides a high-level overview of the development infrastructure supporting the `uv` project. The scope encompasses workspace organization, continuous integration and delivery (CI/CD) pipelines, testing frameworks, build and release automation, and developer tooling. This infrastructure ensures robust multi-platform builds, comprehensive testing, automated code generation, and coordinated releases across distribution channels.

For in-depth technical details, refer to the child pages:
- **Build System and Release Pipeline** — see [Build System and Release Pipeline](#11.1)
- **Testing Infrastructure** — see [Testing Infrastructure](#11.2)
- **Docker Images and Distribution** — see [Docker Images and Distribution](#11.3)
- **Developer Tooling and Code Generation** — see [Developer Tooling and Code Generation](#11.4)

---

## Workspace Structure and Build Setup

The `uv` codebase is organized as a Rust Cargo workspace defined in `Cargo.toml`, encompassing multiple modular crates [Cargo.toml:1-94](). Toolchain pinning is enforced via `rust-toolchain.toml` to guarantee consistent compiler versions across local development and CI environments. Developers can build and run development versions locally using `cargo run -- <args>`.

For detailed coverage of the Rust workspace, toolchain pinning, cargo-dist integration, Profile Guided Optimization (PGO) builds, binary signing, and release automation, see [Build System and Release Pipeline](#11.1).

Sources: [Cargo.toml:1-94]()

---

## Continuous Integration and Validation Pipeline

The project uses GitHub Actions workflows defined in `.github/workflows/ci.yml` to orchestrate continuous integration [.github/workflows/ci.yml:1-24](). The pipeline starts with a `detect-vet-workspaces` and `plan` job that determines which checks and test suites need to run based on changed files [.github/workflows/ci.yml:20-63](). Subsequent jobs execute linters (`clippy`, `ruff check` in [.github/workflows/check-lint.yml:26-40]()), type checkers (`ty` in [.github/workflows/check-lint.yml:41-68]()), and automated test suites (`cargo nextest` in [.github/workflows/test.yml:30-129]()).

### Diagram: CI Workflow and Check Integration

```mermaid
graph TB
    subgraph "Workflow_Orchestration"
        CI[.github/workflows/ci.yml]
        Plan[plan job]
    end
    
    subgraph "Validation_And_Lint"
        CheckLint[.github/workflows/check-lint.yml]
        RuffJob[ruff job]
        TyJob[ty job]
        ClippyJob[clippy-ubuntu job]
    end
    
    subgraph "Test_Execution"
        TestYaml[.github/workflows/test.yml]
        NextestRun[cargo nextest run]
    end
    
    CI --> Plan
    Plan --> CheckLint
    CheckLint --> RuffJob
    CheckLint --> TyJob
    CheckLint --> ClippyJob
    Plan --> TestYaml
    TestYaml --> NextestRun
```
Sources: [.github/workflows/ci.yml:1-184](), [.github/workflows/check-lint.yml:1-135](), [.github/workflows/test.yml:1-129]()

For comprehensive details on test organization under the `test/` directory, snapshot testing using `insta`, integration and smoke tests, benchmarks, and AI automation tooling, see [Testing Infrastructure](#11.2).

---

## Docker Images and Distribution Channels

`uv` builds and distributes binaries and source distributions through multiple channels, including PyPI, GitHub releases, and Docker Hub. Release binaries, wheels, and source distributions are assembled via workflows such as `.github/workflows/build-release-binaries.yml` [.github/workflows/build-release-binaries.yml:1-64](), while container images and documentation updates are managed through publishing workflows like `.github/workflows/publish-docs.yml` [.github/workflows/publish-docs.yml:29-92]() and `.github/workflows/publish-pypi.yml` [.github/workflows/publish-pypi.yml:33-57]().

For details on base images, multi-stage Docker builds, multi-platform support, and distribution workflows, see [Docker Images and Distribution](#11.3).

Sources: [.github/workflows/build-release-binaries.yml:1-64](), [.github/workflows/publish-docs.yml:29-92](), [.github/workflows/publish-pypi.yml:33-57]()

---

## Developer Tooling and Code Generation

The repository includes a dedicated `crates/uv-dev` crate and automation scripts located under `scripts/` to maintain configuration schemas, generate CLI and option references, and synchronize Python release metadata via workflows like `.github/workflows/sync-python-releases.yml` [.github/workflows/sync-python-releases.yml:38-49]().

### Diagram: Code Generation and Synchronization Pipeline

```mermaid
graph TB
    subgraph "Automation_Scripts"
        SyncScript[scripts/sync-python-version-constants.py]
        ValidateScript[scripts/validate-pyproject.sh]
        TransformScript[scripts/transform_readme.py]
    end
    
    subgraph "Code_Entities"
        DevCrate[crates/uv-dev]
        GenCli[generate-cli-reference]
        GenOpts[generate-options-reference]
        GenSys[generate_sysconfig_mappings.rs]
    end
    
    subgraph "Generated_Outputs"
        MetadataJson[crates/uv-python-managed/download-metadata.json]
        GeneratedMappings[crates/uv-python-managed/src/sysconfig/generated_mappings.rs]
    end
    
    SyncScript --> MetadataJson
    DevCrate --> GenCli
    DevCrate --> GenOpts
    DevCrate --> GenSys
    GenSys --> GeneratedMappings
    ValidateScript --> MetadataJson
    TransformScript --> MetadataJson
```
Sources: [.github/workflows/sync-python-releases.yml:38-49](), [.github/workflows/check-docs.yml:39-45]()

For in-depth documentation on the `crates/uv-dev` crate, JSON schema validation, repository automation workflows, renovate configurations, and diagnostics/logging utilities, see [Developer Tooling and Code Generation](#11.4).

---

### Sources

- [.github/workflows/ci.yml:1-184]()
- [.github/workflows/check-lint.yml:1-135]()
- [.github/workflows/test.yml:1-129]()
- [.github/workflows/bench.yml:1-66]()
- [.github/workflows/build-release-binaries.yml:1-64]()
- [.github/workflows/publish-docs.yml:29-92]()
- [.github/workflows/sync-python-releases.yml:38-49]()
- [.github/workflows/publish-pypi.yml:33-57]()
- [.github/workflows/check-docs.yml:39-45]()
- [.github/workflows/check-fmt.yml:1-45]()
- [Cargo.toml:1-94]()

---

# Page: Build System and Release Pipeline

# Build System and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-release.yml](.github/workflows/check-release.yml)
- [.github/workflows/diagnose-workflow-failure.yml](.github/workflows/diagnose-workflow-failure.yml)
- [.github/workflows/fix-bug.yml](.github/workflows/fix-bug.yml)
- [.github/workflows/issue-triage.yml](.github/workflows/issue-triage.yml)
- [.github/workflows/plan.yml](.github/workflows/plan.yml)
- [.github/workflows/publish-crates.yml](.github/workflows/publish-crates.yml)
- [.github/workflows/publish-mirror.yml](.github/workflows/publish-mirror.yml)
- [.github/workflows/pull-request-code-quality-review.yml](.github/workflows/pull-request-code-quality-review.yml)
- [.github/workflows/pull-request-labels.yml](.github/workflows/pull-request-labels.yml)
- [.github/workflows/rebase-conflicted-pull-request.yml](.github/workflows/rebase-conflicted-pull-request.yml)
- [.github/workflows/release-prepare.yml](.github/workflows/release-prepare.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/reproduce-bug.yml](.github/workflows/reproduce-bug.yml)
- [.github/workflows/sign-release-binaries.yml](.github/workflows/sign-release-binaries.yml)
- [.github/workflows/update-issue-context.yml](.github/workflows/update-issue-context.yml)
- [Cargo.toml](Cargo.toml)
- [crates/uv-extract/Cargo.toml](crates/uv-extract/Cargo.toml)
- [crates/uv-extract/src/error.rs](crates/uv-extract/src/error.rs)
- [crates/uv-extract/src/stream.rs](crates/uv-extract/src/stream.rs)
- [crates/uv-extract/src/sync.rs](crates/uv-extract/src/sync.rs)
- [crates/uv/src/commands/self_update.rs](crates/uv/src/commands/self_update.rs)
- [crates/uv/tests/it/self_update.rs](crates/uv/tests/it/self_update.rs)
- [dist-workspace.toml](dist-workspace.toml)

</details>



This document provides a comprehensive technical overview of the `uv` project's build system and release pipeline. It covers the Rust workspace layout, Rust toolchain pinning, integration with distribution tools (`cargo-dist`), multi-platform builds, binary signing and notarization workflows, and automated release orchestration via GitHub Actions.

---

## 1. Workspace Structure and Toolchain Pinning

The `uv` codebase is organized as a Cargo workspace encompassing multiple internal crates housed under `crates/*`. The root `Cargo.toml` defines workspace members, specifies Rust edition requirements (`2024`), rust-version (`1.97.0`), and manages shared dependencies consistent across all internal crates [Cargo.toml:1-12]().

Title: "Workspace Crate Architecture"
```mermaid
graph TB
    CargoToml["Cargo.toml" /Cargo.toml/] --> Members["Workspace Members" /crates/*/]
    Members --> CrateUv["uv CLI Crate" /crates/uv/]
    Members --> CrateExtract["uv-extract Crate" /crates/uv-extract/]
    Members --> CrateBuild["uv-build-commands Crate" /crates/uv-build-commands/]
```
**Diagram: Workspace root configuration bridging natural language concepts to Cargo manifest code entities.**

### Highlights:

- **Workspace Members**: Defined explicitly across repository crates in `Cargo.toml` [Cargo.toml:1-7]().
- **Rust Edition & Version**: All crates target edition `2024` with `rust-version = "1.97.0"`, ensuring strict build reproducibility and language feature alignment [Cargo.toml:10-12]().
- **Dependency Management**: Centralized workspace dependencies define versions and paths for all modular crates like `uv-extract`, `uv-build-backend`, and `uv-auth` [Cargo.toml:18-114]().

Sources: [Cargo.toml:1-114]()

---

## 2. Release Orchestration via GitHub Actions

The release pipeline relies on automated GitHub Actions workflows (such as [.github/workflows/release.yml]()) to manage distribution artifacts, planning steps, gating, building, and publishing workflows across supported platforms.

Title: "Release Workflow Orchestration"
```mermaid
graph TB
    WorkflowRelease["Release Workflow" /.github/workflows/release.yml/] --> JobPlan["Plan Job" /plan/]
    WorkflowRelease --> JobGate["Release Gate Job" /release-gate/]
    WorkflowRelease --> JobBuild["Build Binaries Job" /build-release-binaries/]
    WorkflowRelease --> JobDocker["Build Docker Job" /build-docker/]
    WorkflowRelease --> JobSign["Assemble & Sign Job" /assemble-release-artifacts/]
```
**Diagram: High-level release orchestration bridging GitHub workflow file entities to job names.**

### Configuration Highlights:

- **Release Gate**: The `release-gate` job requires deployment protection rules and multi-party approval before production assets are processed or signed [.github/workflows/release.yml:37-52]().
- **Planning Stage**: The `plan` job invokes distribution tasks to determine required manifest structures and output targets using JSON formatting [/.github/workflows/release.yml:54-113]().

Sources: [/.github/workflows/release.yml:22-148]()

---

## 3. Binary Signing, Notarization, and Assembly

Release binaries, wheel distributions, and source archives undergo strict assembly and cryptographic signing via specialized workflows like [.github/workflows/sign-release-binaries.yml]().

Title: "Signing and Assembly Pipeline"
```mermaid
graph TB
    PrepJob["Prepare Signing Inputs" /prepare/] --> PlanTargets["Plan Targets" /astral-sh/github-actions/plan-release-signing/]
    PrepJob --> DownWheels["Download Wheels" /actions/download-artifact/]
    PrepJob --> UnsignedMacOS["Unsigned macOS Artifacts" /unsigned-binaries-macos/]
    PrepJob --> UnsignedWin["Unsigned Windows Artifacts" /unsigned-binaries-windows/]
    UnsignedMacOS --> SignMacOS["Sign macOS Job" /sign-macos/]
```
**Diagram: Binary signing pipeline linking preparation and signing job entities.**

### Implementation Details:

- **Preparation**: The `prepare` job inventories built wheels, source distributions (`sdist`), and GitHub release archives, separating executable members for platform-specific signing [.github/workflows/sign-release-binaries.yml:37-139]().
- **Cloud-Backed Signing**: Platform-specific jobs (e.g., `sign-macos`) use Azure Key Vault integration and custom pkcs11 configurations to securely sign and notarize binaries without exposing private keys in runner environments [.github/workflows/sign-release-binaries.yml:140-171]().

Sources: [/.github/workflows/sign-release-binaries.yml:1-171]()

---

## 4. Multi-Platform Build Pipeline and Distribution Channels

Releases and development builds target multiple operating systems and architectures, providing standalone installers, container images, and package registry distributions.

- **Installation Methods**: Users can install `uv` via standalone shell/PowerShell scripts, PyPI, Homebrew, MacPorts, WinGet, Scoop, Docker, or Cargo.
- **Container Images**: Multi-architecture Docker images are published to GitHub Container Registry (`ghcr.io/astral-sh/uv`) supporting distroless and derived base images.

Title: "Distribution Channels"
```mermaid
graph LR
    Artifacts["Release Artifacts"] --> PyPi["PyPI Package"]
    Artifacts --> CratesIO["Crates.io Registry"]
    Artifacts --> DockerHub["GHCR Docker Images"]
    Artifacts --> Standalone["Standalone Installers"]
```
**Diagram: Propagation of release artifacts across distribution channels.**

Sources: [/.github/workflows/release.yml:1-477](), [/.github/workflows/sign-release-binaries.yml:1-449]()

---

# Summary

The `uv` build system and release pipeline integrate a modular Rust workspace structure, strict toolchain and dependency pinning, automated GitHub Actions release orchestration, and multi-channel artifact distribution. This guarantees reproducible builds, secure binary publishing, and seamless installation experiences across diverse developer environments.

---

# References

- Workspace and crate configurations: [Cargo.toml:1-114]()
- Release workflow orchestration: [/.github/workflows/release.yml:1-179]()
- Binary signing and notarization: [/.github/workflows/sign-release-binaries.yml:1-171]()

Sources: [Cargo.toml:1-114](), [/.github/workflows/release.yml:1-179](), [/.github/workflows/sign-release-binaries.yml:1-171]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-dev-binaries.yml](.github/workflows/build-dev-binaries.yml)
- [.github/workflows/check-publish.yml](.github/workflows/check-publish.yml)
- [.github/workflows/test-ecosystem.yml](.github/workflows/test-ecosystem.yml)
- [.github/workflows/test-integration.yml](.github/workflows/test-integration.yml)
- [.github/workflows/test-smoke.yml](.github/workflows/test-smoke.yml)
- [.github/workflows/test-system.yml](.github/workflows/test-system.yml)
- [AGENTS.md](AGENTS.md)
- [BENCHMARKS.md](BENCHMARKS.md)
- [agents/codex/config.toml](agents/codex/config.toml)
- [agents/prompts/create-bug-test.md](agents/prompts/create-bug-test.md)
- [agents/prompts/editorialize-changelog.md](agents/prompts/editorialize-changelog.md)
- [agents/prompts/pull-request-code-quality-review.md](agents/prompts/pull-request-code-quality-review.md)
- [agents/prompts/reproduce-bug.md](agents/prompts/reproduce-bug.md)
- [agents/prompts/triage-issue.md](agents/prompts/triage-issue.md)
- [agents/schemas/create-bug-test.json](agents/schemas/create-bug-test.json)
- [agents/schemas/issue-triage.json](agents/schemas/issue-triage.json)
- [agents/scripts/collect-pull-request-review-context.sh](agents/scripts/collect-pull-request-review-context.sh)
- [agents/templates/issue-context-template.md](agents/templates/issue-context-template.md)
- [crates/uv-bench/Cargo.toml](crates/uv-bench/Cargo.toml)
- [crates/uv-bench/benches/uv.rs](crates/uv-bench/benches/uv.rs)
- [crates/uv-bench/benches/workspace_discovery.rs](crates/uv-bench/benches/workspace_discovery.rs)
- [crates/uv-dev/Cargo.toml](crates/uv-dev/Cargo.toml)
- [crates/uv-dev/src/generate_all.rs](crates/uv-dev/src/generate_all.rs)
- [crates/uv-dev/src/lib.rs](crates/uv-dev/src/lib.rs)
- [crates/uv-dev/src/main.rs](crates/uv-dev/src/main.rs)
- [crates/uv-dev/src/render_benchmarks.rs](crates/uv-dev/src/render_benchmarks.rs)
- [crates/uv-errors/src/lib.rs](crates/uv-errors/src/lib.rs)
- [crates/uv-installer/Cargo.toml](crates/uv-installer/Cargo.toml)
- [crates/uv-test/src/archive.rs](crates/uv-test/src/archive.rs)
- [crates/uv-test/src/packse/mod.rs](crates/uv-test/src/packse/mod.rs)
- [crates/uv-test/src/packse/server.rs](crates/uv-test/src/packse/server.rs)
- [crates/uv-test/src/packse/wheel.rs](crates/uv-test/src/packse/wheel.rs)
- [crates/uv-trampoline/toolchain/pyproject.toml](crates/uv-trampoline/toolchain/pyproject.toml)
- [crates/uv-trampoline/toolchain/uv.lock](crates/uv-trampoline/toolchain/uv.lock)
- [crates/uv-warnings/Cargo.toml](crates/uv-warnings/Cargo.toml)
- [crates/uv-warnings/src/lib.rs](crates/uv-warnings/src/lib.rs)
- [crates/uv/tests/it/main.rs](crates/uv/tests/it/main.rs)
- [crates/uv/tests/it/snapshots/it__ecosystem__black-lock-file.snap](crates/uv/tests/it/snapshots/it__ecosystem__black-lock-file.snap)
- [crates/uv/tests/it/snapshots/it__ecosystem__github-wikidata-bot-lock-file.snap](crates/uv/tests/it/snapshots/it__ecosystem__github-wikidata-bot-lock-file.snap)
- [crates/uv/tests/it/snapshots/it__ecosystem__home-assistant-core-lock-file.snap](crates/uv/tests/it/snapshots/it__ecosystem__home-assistant-core-lock-file.snap)
- [crates/uv/tests/it/snapshots/it__ecosystem__packse-lock-file.snap](crates/uv/tests/it/snapshots/it__ecosystem__packse-lock-file.snap)
- [crates/uv/tests/it/snapshots/it__ecosystem__saleor-lock-file.snap](crates/uv/tests/it/snapshots/it__ecosystem__saleor-lock-file.snap)
- [crates/uv/tests/it/snapshots/it__ecosystem__transformers-lock-file.snap](crates/uv/tests/it/snapshots/it__ecosystem__transformers-lock-file.snap)
- [crates/uv/tests/it/snapshots/it__ecosystem__transformers-uv-lock-output.snap](crates/uv/tests/it/snapshots/it__ecosystem__transformers-uv-lock-output.snap)
- [crates/uv/tests/it/snapshots/it__ecosystem__warehouse-lock-file.snap](crates/uv/tests/it/snapshots/it__ecosystem__warehouse-lock-file.snap)
- [crates/uv/tests/lock/minimum_libc.rs](crates/uv/tests/lock/minimum_libc.rs)
- [crates/uv/tests/pip_install/direct_url_hashes.rs](crates/uv/tests/pip_install/direct_url_hashes.rs)
- [scripts/benchmark/.python-version](scripts/benchmark/.python-version)
- [scripts/benchmark/README.md](scripts/benchmark/README.md)
- [scripts/benchmark/pyproject.toml](scripts/benchmark/pyproject.toml)
- [scripts/benchmark/src/benchmark/__init__.py](scripts/benchmark/src/benchmark/__init__.py)
- [scripts/benchmark/src/benchmark/resolver.py](scripts/benchmark/src/benchmark/resolver.py)
- [scripts/benchmark/src/benchmark/tools.py](scripts/benchmark/src/benchmark/tools.py)
- [scripts/benchmark/uv.lock](scripts/benchmark/uv.lock)
- [scripts/check_system_python.py](scripts/check_system_python.py)
- [scripts/popular_packages/pypi_10k_most_dependents.ipynb](scripts/popular_packages/pypi_10k_most_dependents.ipynb)
- [scripts/update-latest-changelog-section.py](scripts/update-latest-changelog-section.py)
- [scripts/update-latest-changelog-section.py.lock](scripts/update-latest-changelog-section.py.lock)
- [test/ecosystem/transformers/pyproject.toml](test/ecosystem/transformers/pyproject.toml)
- [test/packages/native_extension/extension.c](test/packages/native_extension/extension.c)
- [test/packages/native_extension/pyproject.toml](test/packages/native_extension/pyproject.toml)
- [test/packages/native_extension/setup.py](test/packages/native_extension/setup.py)

</details>



## Purpose and Scope

This document details the testing infrastructure within the `uv` codebase (`https://github.com/astral-sh/uv`). It covers test organization across the workspace, the structure of the `test/` directory (including scenarios, ecosystem projects, workspaces, packages, and requirements fixtures), snapshot testing via `insta`, integration, system, and smoke test configurations, performance regression benchmarks, and the AI automation tooling located in the `agents/` directory.

For information on the underlying Rust build system, packaging, and release pipelines, see [Build System and Release Pipeline](11.1).

Sources: [crates/uv-installer/Cargo.toml:1-65]()

---

## Test Organization and the `test/` Directory

The test suite is organized hierarchically to validate everything from individual parsing routines to end-to-end multi-platform workflows:

- **Unit Tests**: Embedded inline within individual crates (e.g., in `crates/uv-pep440/`, `crates/uv-resolver/`), verifying fine-grained algorithmic behavior.
- **Integration Tests**: Located primarily in `crates/uv/tests/` (such as `crates/uv/tests/it/main.rs`). These tests compile and execute the actual `uv` binary within isolated temporary environments.
- **Shared Fixtures and Ecosystem Projects**: The repository-level `test/` directory provides inputs for complex scenarios:
  - **Requirements Fixtures**: Files under `test/requirements/` specify real-world dependencies used for resolution testing and performance benchmarks.
  - **Ecosystem Projects & Snapshots**: Integrated snapshots (such as `crates/uv/tests/it/snapshots/it__ecosystem__transformers-lock-file.snap`) validate lockfile stability against prominent open-source packages.
  - **Workspaces and Dummy Packages**: Multi-crate layouts under `test/packages/` (e.g., native extensions tested via `scripts/check_system_python.py`) test workspace discovery, package lowering, and local build backends.

### Natural Language Space to Code Entity Space: Test Fixtures and Execution

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        JUPYTER_IN["test/requirements/jupyter.in"]
        AIRFLOW_IN["test/requirements/airflow.in"]
        ECOSYSTEM_SNAP["transformers-lock-file.snap"]
    end

    subgraph "CodeEntitySpace"
        BENCH_CARGO["crates/uv-bench/Cargo.toml"]
        UV_BENCH["crates/uv-bench/benches/uv.rs"]
        INTEGRATION_MAIN["crates/uv/tests/it/main.rs"]
    end

    JUPYTER_IN --> BENCH_CARGO
    AIRFLOW_IN --> BENCH_CARGO
    ECOSYSTEM_SNAP --> INTEGRATION_MAIN
    BENCH_CARGO --> UV_BENCH
```

Sources: [crates/uv-bench/Cargo.toml:1-120](), [crates/uv/tests/it/main.rs:1-37](), [crates/uv/tests/it/snapshots/it__ecosystem__transformers-lock-file.snap:1-35]()

---

## `TestContext` and Integration Testing Architecture

### The `TestContext` Fixture

Integration tests rely on the `TestContext` struct (provided by `uv-test` and integrated across test suites like `crates/uv/tests/it/main.rs`). It provides complete runtime isolation by provisioning:
- A root temporary directory for project files and manifests.
- An isolated cache directory to prevent state leakage between tests.
- A pre-initialized virtual environment path.
- Runtime binary resolution via macro helpers querying Cargo or nextest environment variables.

### Diagram: `TestContext` and Command Spawning

```mermaid
classDiagram
    class TestContext {
        +ChildPath root
        +ChildPath temp_dir
        +ChildPath cache_dir
        +ChildPath venv
        +PathBuf uv_bin
        +filters() Vec
        +new_with_bin(python_version: &str, uv_bin: PathBuf) TestContext
        +with_cache_dir(cache_dir: impl AsRef[Path]) TestContext
    }

    class Command {
        +arg(s: impl AsRef[OsStr]) Command
        +env(key: impl AsRef[OsStr], val: impl AsRef[OsStr]) Command
        +output() Result[Output]
    }

    TestContext --> Command : "Spawns subprocess"
```

Sources: [crates/uv/tests/it/main.rs:1-37]()

---

## Snapshot Testing with Insta

`uv` uses the `insta` snapshot testing crate to lock CLI outputs, error messages, and file structures.

### Snapshot Filtering System

To ensure tests remain stable across different operating systems, file paths, and build timestamps, snapshot filters normalize:
- Cache directories and paths.
- Execution durations and operation times.
- Platform-specific path separators (converting Windows `\` paths to Unix `/` paths).
- Binary names and version strings.

Sources: [crates/uv/tests/it/snapshots/it__ecosystem__transformers-lock-file.snap:1-35]()

---

## System, Integration, and Smoke Tests

The CI pipeline runs layered validation suites:

- **Integration Tests**: Executed via `cargo test` and `cargo nextest` across Linux, macOS, and Windows. They validate end-to-end command execution (`uv lock`, `uv sync`, `uv pip install`) as defined in `.github/workflows/test-integration.yml`.
- **System Tests**: Executed in containerized environments (Debian, Fedora, Ubuntu) via `.github/workflows/test-system.yml`. These verify system Python discovery, externally managed Python environments (`--externally-managed`), script checks via `scripts/check_system_python.py`, and compatibility with alternative package managers like Conda and Nushell.
- **Smoke Tests**: Lightweight sanity checks ensuring binary execution across target architectures via workflows such as `.github/workflows/build-dev-binaries.yml`.

Sources: [.github/workflows/test-integration.yml:1-194](), [.github/workflows/test-system.yml:1-196](), [.github/workflows/build-dev-binaries.yml:1-191](), [scripts/check_system_python.py:1-199]()

---

## Benchmarking Infrastructure (`uv-bench` and CodSpeed)

Performance regression tracking is implemented via the `crates/uv-bench` crate, which integrates with [Criterion](https://crates.io/crates/criterion) and CodSpeed.

- **Workload Scenarios**: Benchmarks evaluate dependency resolution speed, lockfile generation, and workspace member discovery using configuration in `crates/uv-bench/Cargo.toml` and benchmark harnesses in `crates/uv-bench/benches/uv.rs`.
- **Async Simulation**: The benchmark harness utilizes a Tokio runtime to measure asynchronous network and disk operations under load.

Sources: [crates/uv-bench/Cargo.toml:1-120](), [crates/uv-bench/benches/uv.rs:1-176]()

---

## AI Automation Agents

The `agents/` directory houses AI-driven automation workflows that assist with repository maintenance and development:

- **Issue Triage Agent**: Categorizes incoming issues (e.g., bug, enhancement, question) using prompts defined in `agents/prompts/triage-issue.md` and JSON schemas in `agents/schemas/issue-triage.json`.
- **Bug Reproduction Agent**: Automatically constructs minimal reproduction tests from bug reports.
- **Pull Request Code Quality Review Agent**: Audits code changes for adherence to repository guidelines and quality standards.

### Diagram: AI Agent Integration Architecture

```mermaid
graph TD
    subgraph "AIAgentDirectory"
        TRIAGE_PROMPT["agents/prompts/triage-issue.md"]
        ISSUE_SCHEMA["agents/schemas/issue-triage.json"]
        DEV_MAIN["crates/uv-dev/src/main.rs"]
    end

    subgraph "ExecutionEnvironment"
        GH_ISSUES["GitHubIssuesAndPRs"]
        UV_DEV_BIN["uv-dev binary"]
        AI_MODEL["OpenAIGPTModels"]
    end

    GH_ISSUES --> TRIAGE_PROMPT
    TRIAGE_PROMPT --> AI_MODEL
    ISSUE_SCHEMA --> TRIAGE_PROMPT
    DEV_MAIN --> UV_DEV_BIN
```

Sources: [agents/prompts/triage-issue.md:1-92](), [crates/uv-dev/src/main.rs:1-77]()

---

## Summary

The `uv` testing infrastructure combines rigorous unit and integration tests, stable snapshot testing (`insta`), cross-platform containerized system tests, performance regression benchmarks (`uv-bench`), and AI-powered automation agents (`agents/`), ensuring correctness and performance across all supported platforms.

Sources: [.github/workflows/test-system.yml:1-196](), [agents/prompts/triage-issue.md:1-92](), [crates/uv-bench/benches/uv.rs:1-176]()

---

# Page: Docker Images and Distribution

# Docker Images and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-docker.yml](.github/workflows/build-docker.yml)
- [.github/workflows/publish-docker-image.yml](.github/workflows/publish-docker-image.yml)
- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [.prettierrc](.prettierrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [crates/uv-build/rust-toolchain.toml](crates/uv-build/rust-toolchain.toml)
- [crates/uv-dev/builder.dockerfile](crates/uv-dev/builder.dockerfile)
- [crates/uv-trampoline/Dockerfile](crates/uv-trampoline/Dockerfile)
- [crates/uv-trampoline/README.md](crates/uv-trampoline/README.md)
- [crates/uv-trampoline/rust-toolchain.toml](crates/uv-trampoline/rust-toolchain.toml)
- [docs/.overrides/main.html](docs/.overrides/main.html)
- [docs/.overrides/partials/integrations/analytics/fathom.html](docs/.overrides/partials/integrations/analytics/fathom.html)
- [docs/assets/favicon.ico](docs/assets/favicon.ico)
- [docs/concepts/projects/layout.md](docs/concepts/projects/layout.md)
- [docs/concepts/projects/run.md](docs/concepts/projects/run.md)
- [docs/concepts/projects/sync.md](docs/concepts/projects/sync.md)
- [docs/getting-started/index.md](docs/getting-started/index.md)
- [docs/guides/integration/gitlab.md](docs/guides/integration/gitlab.md)
- [docs/js/extra.js](docs/js/extra.js)
- [docs/reference/troubleshooting/build-failures.md](docs/reference/troubleshooting/build-failures.md)
- [docs/reference/troubleshooting/reproducible-examples.md](docs/reference/troubleshooting/reproducible-examples.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [rust-toolchain.toml](rust-toolchain.toml)
- [scripts/docker/depot-push-with-retry.sh](scripts/docker/depot-push-with-retry.sh)

</details>



## Purpose and Scope

This document details the Docker image build system, image variants, distribution channels, and packaging mechanisms for `uv`. It covers how distroless and derived container images are constructed, multi-platform compilation workflows, supply chain security integration, SBOM embedding, and cross-platform distribution channels. For related information on release orchestration and binary compilation pipelines, see [Build System and Release Pipeline](#11.1).

Sources: [.github/workflows/build-docker.yml:1-12](), [Dockerfile:1-73]()

---

## Image Variants and Organization

`uv` provides two primary classes of container images: **distroless** images containing solely the `uv` and `uvx` binaries (optimized for multi-stage build binary extraction), and **derived** images built on top of popular operating system base distributions with `uv` pre-installed.

### Image Architecture

The image hierarchy spans distroless base artifacts, lightweight Alpine-based layers, Debian-slim variants, and security-hardened DHI images:

Title: Image Hierarchy Architecture
```mermaid
graph TB
subgraph "Distroless Images"
        Base["ghcr.io/astral-sh/uv:latest"]
        Versioned["ghcr.io/astral-sh/uv:0.12.12"]
end
    
subgraph "Alpine-based Images"
        Alpine["ghcr.io/astral-sh/uv:alpine"]
        PythonAlpine["ghcr.io/astral-sh/uv:python3.14-alpine"]
end
    
subgraph "Debian-based Images"
        DebianSlim["ghcr.io/astral-sh/uv:debian-slim"]
        Debian["ghcr.io/astral-sh/uv:debian"]
        PythonSlim["ghcr.io/astral-sh/uv:python3.14-trixie-slim"]
end
    
subgraph "Hardened Images (DHI)"
        DHI_Alpine["ghcr.io/astral-sh/uv:alpine-dhi"]
        DHI_Python["ghcr.io/astral-sh/uv:python3.14-dhi"]
end
    
Base --> Alpine
Base --> Debian
Base --> DHI_Alpine
    
style Base stroke-dasharray: 5 5
```

Sources: [.github/workflows/build-docker.yml:116-157]()

### Image Catalog

| Image Type      | Base Distribution     | Use Case                            | Example Tag                       |
|-----------------|-----------------------|-----------------------------------|----------------------------------|
| Distroless      | `scratch`             | Binary extraction via `COPY --from` | `ghcr.io/astral-sh/uv:0.12.12`  |
| Alpine          | `alpine:3.23`         | Minimal container environments     | `ghcr.io/astral-sh/uv:alpine`   |
| Debian Slim     | `debian:trixie-slim`  | General-purpose minimal Debian     | `ghcr.io/astral-sh/uv:debian-slim` |
| Debian Full     | `buildpack-deps:trixie` | Build environments with headers    | `ghcr.io/astral-sh/uv:debian`   |
| Python Official | `python:3.X-slim-trixie` | Standard Python application base   | `ghcr.io/astral-sh/uv:python3.13-trixie-slim` |
| Hardened (DHI)  | `dhi.io/base`          | Security-hardened enterprise environments | `ghcr.io/astral-sh/uv:python3.14-dhi` |

Derived images configure the environment variable `UV_TOOL_BIN_DIR` to `/usr/local/bin` to ensure that `uv tool install` commands place executables on the system `PATH` for the default user.

Sources: [.github/workflows/build-docker.yml:116-157]()

---

## Build Pipeline Architecture

Container image generation is orchestrated through automated GitHub Actions workflows ([.github/workflows/build-docker.yml]()), leveraging high-performance build drivers for cross-compilation.

### Workflow Logic and Matrix Generation

The build workflow is triggered with input variables describing release plans or development pushes. It determines which images to build, the target platforms, and handles authentication for pushing images. The build matrix includes variants for Alpine, Debian, various Python versions on different base images, and hardened images that require logged-in registry access [.github/workflows/build-docker.yml:60-158]().

Title: Workflow Logic and Matrix Generation Pipeline
```mermaid
graph LR
subgraph "build-docker.yml"
        PlanIn["Input: release or PR event"]
        Logic{"Push dev?"}
end
    
subgraph "docker-plan"
        MatrixGen["Generate build matrix"]
end
    
subgraph "Build & Publish Tasks"
        BaseBuild["docker-build-base"]
        BasePush["Push base image"]
        DerivedBuild["docker-build-derived"]
        DerivedPush["Push derived images"]
end
    
PlanIn --> Logic
Logic --> MatrixGen
MatrixGen --> DerivedBuild
Logic --> BaseBuild
BaseBuild --> BasePush
DerivedBuild --> DerivedPush
```

Sources: [.github/workflows/build-docker.yml:15-160]()

---

## Dockerfile Implementation and Multi-Platform Builds

The `uv` Docker image is built using a multi-stage `Dockerfile` optimized for reproducible builds and minimal image sizes [Dockerfile:1-73](). It supports cross-compilation to architectures like `linux/amd64` and `linux/arm64` using musl targets for static linking [Dockerfile:29-34]().

### Multi-Stage Dockerfile Breakdown

Title: Dockerfile Multi-Stage Compilation Flow
```mermaid
graph TD
subgraph "Dockerfile Build Stage"
        Apt["Install build dependencies"]
        UvCopy["Copy uv binary"]
        RustupInstall["Install Rust toolchain & musl target"]
        SyncDeps["Run uv sync --only-group docker"]
        CargoBuild["Run cargo auditable zigbuild"]
end
    
subgraph "Dockerfile Final Stage"
        Scratch["FROM scratch"]
        CopyBin["COPY /uv and /uvx binaries"]
        SetWorkDir["WORKDIR /io"]
        Entrypoint["ENTRYPOINT /uv"]
end
    
Apt --> UvCopy
UvCopy --> RustupInstall
RustupInstall --> SyncDeps
SyncDeps --> CargoBuild
CargoBuild --> CopyBin
CopyBin --> SetWorkDir
SetWorkDir --> Entrypoint
```

The build uses an Ubuntu 24.04 image snapshot for reproducible dependency installation [Dockerfile:1-18](), bootstraps `uv` binaries for build isolation [Dockerfile:21](), installs Rust toolchains via `rustup` [Dockerfile:36-46](), and then compiles the static binaries with `cargo auditable zigbuild` [Dockerfile:64](). The final image is a minimal `scratch` image containing only the compiled `uv` and `uvx` binaries with `/io` as the working directory [Dockerfile:70-73]().

Sources: [Dockerfile:1-73]()

### Multi-Platform Support

Cross-compilation targets are selected dynamically based on the Docker build platform [Dockerfile:29-34](). The supported architectures include:

- `linux/amd64` → `x86_64-unknown-linux-musl` [Dockerfile:32]()
- `linux/arm64` → `aarch64-unknown-linux-musl` [Dockerfile:31]()

This approach ensures statically linked binaries compatible with musl-based environments for maximal portability.

Sources: [Dockerfile:29-46]()

---

## Supply Chain Security and SBOM Integration

The build and distribution pipelines incorporate multiple layers of supply chain security and provenance recording:

- **Code Signing**: On macOS and Windows releases, binaries and wheels are cryptographically signed.
- **Embedded SBOMs**: Using tools like `cargo-auditable` [Dockerfile:55-59](), binaries embed SBOM metadata internally.
- **Attestations and Checksums**: Release workflows generate SHA256 checksums and attestations linked to container images to verify artifact integrity [.github/workflows/publish-docker-image.yml:38-43]().

Sources: [.github/workflows/build-docker.yml:35-160](), [.github/workflows/publish-docker-image.yml:1-43]()

---

## Distribution Channels

`uv` is distributed through multiple channels to fit diverse ecosystems and developer workflows:

| Channel             | Registry / Location                       | Distribution Format                  |
|---------------------|-----------------------------------------|------------------------------------|
| **Container Registries** | GHCR (`ghcr.io/astral-sh/uv`), DockerHub | Multi-arch manifest lists [.github/workflows/publish-docker-image.yml:101-156]() |
| **GitHub Releases**  | GitHub Release archives                  | Standalone binary tarballs          |
| **PyPI**             | Python Package Index (`uv`)              | Binary wheels and source dists      |
| **crates.io**        | Rust Registry (`uv`)                     | Source crate distribution           |
| **Native Package Managers** | Homebrew, MacPorts, Windows WinGet, Scoop | Native manifests and installers     |

Publisher automation uses GitHub Actions to upload signed artifacts and publish the container images.

Sources: [.github/workflows/publish-docker-image.yml:1-156]()

---

## Documentation Publishing

Documentation is built and published using GitHub Actions workflows integrated in the release and CI processes. The published Docker images contain the binaries and environment to enable generation, validation, and serving of documentation from the container itself or to assist downstream automation workflows.

Sources: [.github/workflows/build-docker.yml:1-160]()

---

## Code-to-System Diagrams

### Workflow and Registry Code-Entity Mapping

This diagram bridges natural language processes to code entities such as workflow files and jobs (`build-docker.yml`, `publish-docker-image.yml`, `docker-plan`).

Title: Workflow and Registry Code-Entity Mapping
```mermaid
graph LR
subgraph "Workflow Files"
        BuildWorkflow[".github/workflows/build-docker.yml"]
        PublishWorkflow[".github/workflows/publish-docker-image.yml"]
end
    
subgraph "Job Identifiers"
        PlanJob["docker-plan"]
        MatrixJob["extra-images"]
        BaseJob["docker-build-base"]
        DerivedJob["docker-build-derived"]
        PublishJob["publish"]
end
    
subgraph "External Targets"
        Depot["Depot Registry"]
        GHCR["ghcr.io"]
        DockerHub["docker.io"]
end
    
BuildWorkflow --> PlanJob
PlanJob --> MatrixJob
MatrixJob --> DerivedJob
PlanJob --> BaseJob
BaseJob --> Depot
DerivedJob --> Depot
PublishWorkflow --> PublishJob
PublishJob --> Depot
PublishJob --> GHCR
PublishJob --> DockerHub
```

Sources: [.github/workflows/build-docker.yml:15-160](), [.github/workflows/publish-docker-image.yml:1-156]()

### Docker Multi-Stage Build Process and Rust Compilation

This diagram maps `Dockerfile` compilation steps to code-level instructions executed inside container build stages.

Title: Dockerfile Compilation Code Flow
```mermaid
graph TB
subgraph "Dockerfile Build Phase"
        AptStep["apt install"]
        RustupStep["rustup toolchain install"]
        SyncStep["uv sync --only-group docker"]
        CargoBuildStep["cargo auditable zigbuild"]
        CopyBinaries["COPY /uv /uvx"]
end
    
subgraph "Dockerfile Final Phase"
        ScratchBase["FROM scratch"]
        CopyBinFinal["COPY binaries"]
        WorkingDir["WORKDIR /io"]
        EntrypointUV["ENTRYPOINT /uv"]
end

AptStep --> RustupStep
RustupStep --> SyncStep
SyncStep --> CargoBuildStep
CargoBuildStep --> CopyBinaries
CopyBinaries --> CopyBinFinal
CopyBinFinal --> WorkingDir
WorkingDir --> EntrypointUV
```

Sources: [Dockerfile:1-73]()

---

## Summary

The `uv` project provides a comprehensive and modern container image distribution strategy catering to multiple operating system bases (Alpine, Debian, Hardened), multi-platform support, and supply chain security. Images are built and published via automated workflows with reproducible, static Rust binaries packaged into minimal images suitable for various deployment scenarios, including serverless and CI/CD pipelines.

Sources: [.github/workflows/build-docker.yml:1-160](), [.github/workflows/publish-docker-image.yml:1-156](), [Dockerfile:1-73]()

---

## References

- `.github/workflows/build-docker.yml`
- `.github/workflows/publish-docker-image.yml`
- `Dockerfile`

Sources: All cited files above.

---

# Page: Developer Tooling and Code Generation

# Developer Tooling and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/automations-dispatch.json](.github/automations-dispatch.json)
- [.github/renovate.json5](.github/renovate.json5)
- [.github/workflows/ai-policy.yml](.github/workflows/ai-policy.yml)
- [.github/workflows/check-zizmor.yml](.github/workflows/check-zizmor.yml)
- [.github/workflows/promote-pull-request.yml](.github/workflows/promote-pull-request.yml)
- [.github/workflows/pull-request-conflicts.yml](.github/workflows/pull-request-conflicts.yml)
- [.github/workflows/sync-uv-dev.yml](.github/workflows/sync-uv-dev.yml)
- [.github/workflows/sync-uv-security.yml](.github/workflows/sync-uv-security.yml)
- [.github/workflows/update-pull-request-parent.yml](.github/workflows/update-pull-request-parent.yml)
- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [agents/hooks/post-edit-format.py](agents/hooks/post-edit-format.py)
- [agents/prompts/rebase-pull-request.md](agents/prompts/rebase-pull-request.md)
- [agents/references/repository-threat-model.md](agents/references/repository-threat-model.md)
- [agents/references/threat-model.md](agents/references/threat-model.md)
- [crates/uv-build/src/main.rs](crates/uv-build/src/main.rs)
- [crates/uv-cache/src/removal.rs](crates/uv-cache/src/removal.rs)
- [crates/uv-dev/src/generate_cli_reference.rs](crates/uv-dev/src/generate_cli_reference.rs)
- [crates/uv-dev/src/generate_env_vars_reference.rs](crates/uv-dev/src/generate_env_vars_reference.rs)
- [crates/uv-dev/src/generate_json_schema.rs](crates/uv-dev/src/generate_json_schema.rs)
- [crates/uv-dev/src/generate_options_reference.rs](crates/uv-dev/src/generate_options_reference.rs)
- [crates/uv-distribution/src/reporter.rs](crates/uv-distribution/src/reporter.rs)
- [crates/uv-logging/Cargo.toml](crates/uv-logging/Cargo.toml)
- [crates/uv-logging/src/lib.rs](crates/uv-logging/src/lib.rs)
- [crates/uv-macros/src/options_metadata.rs](crates/uv-macros/src/options_metadata.rs)
- [crates/uv-options-metadata/src/lib.rs](crates/uv-options-metadata/src/lib.rs)
- [crates/uv-resolver/src/resolver/reporter.rs](crates/uv-resolver/src/resolver/reporter.rs)
- [crates/uv/src/commands/cache_clean.rs](crates/uv/src/commands/cache_clean.rs)
- [crates/uv/src/commands/cache_prune.rs](crates/uv/src/commands/cache_prune.rs)
- [crates/uv/src/commands/diagnostics.rs](crates/uv/src/commands/diagnostics.rs)
- [crates/uv/src/commands/reporters.rs](crates/uv/src/commands/reporters.rs)
- [crates/uv/src/logging.rs](crates/uv/src/logging.rs)
- [docs/reference/policies/index.md](docs/reference/policies/index.md)
- [docs/reference/policies/license.md](docs/reference/policies/license.md)
- [docs/reference/policies/platforms.md](docs/reference/policies/platforms.md)
- [docs/reference/policies/python.md](docs/reference/policies/python.md)
- [docs/reference/policies/rust.md](docs/reference/policies/rust.md)
- [docs/reference/policies/versioning.md](docs/reference/policies/versioning.md)
- [scripts/build_uv_pgo.py](scripts/build_uv_pgo.py)
- [scripts/build_uv_pgo.py.lock](scripts/build_uv_pgo.py.lock)
- [scripts/cargo-vet-workspaces.py](scripts/cargo-vet-workspaces.py)
- [scripts/cargo-vet-workspaces.py.lock](scripts/cargo-vet-workspaces.py.lock)
- [scripts/create-python-mirror.py](scripts/create-python-mirror.py)
- [scripts/find-conflicted-pull-requests.sh](scripts/find-conflicted-pull-requests.sh)
- [scripts/registries-test.py](scripts/registries-test.py)
- [scripts/sync-python-version-constants.py](scripts/sync-python-version-constants.py)

</details>



### Purpose and Scope

This page documents the development infrastructure, code generation tooling, repository automation workflows, and internal utility crates housed within the `uv` repository. It focuses on the `uv-dev` developer tooling crate, the generation of CLI/options/environment variables references and JSON schemas, sysconfig mappings, alongside the key repository utilities in the `scripts/` directory, the Renovate dependency management configuration, and the automated workflows for repository management.

---

### 1. The `uv-dev` Internal Crate Architecture

The `uv-dev` crate (`crates/uv-dev`) serves as a development utility crate strictly for internal use and Continuous Integration (CI) workflows. Its primary role is to generate and synchronize documentation derived directly from the codebase and metadata, such as CLI references, settings/options references, environment variables documentation, and JSON schemas for configuration validation.

**Key facts:**

- The crate is explicitly marked with `publish = false` in its `Cargo.toml`, reflecting its strictly internal nature. Building the binary is gated behind a `dev` feature to avoid production artifacts [crates/uv-dev/Cargo.toml:1-5,78-86]().

- Its entrypoint is defined in `crates/uv-dev/src/main.rs` which initializes tracing for performance monitoring and dispatches the internal subcommands for code/data generation [crates/uv-dev/src/main.rs:18-77]().

- The main generation commands include functions for:
  - CLI reference markdown (`generate_cli_reference`),
  - Options/settings markdown (`generate_options_reference`),
  - Environment variables reference (`generate_env_vars_reference`),
  - JSON schema generation (`generate_json_schema`).

These commands reflect over internal Rust CLI definitions (`uv_cli::Cli`), options metadata (`uv_options_metadata`), and static environment variables (`uv_static::EnvVars`).

#### Developer Tooling Architecture Diagram

```mermaid
graph TD
    CargoDevSubcommands["Cargo Dev Subcommands"] --> GenerateCLI["generate_cli_reference::main"]
    CargoDevSubcommands --> GenerateJSONSchema["generate_json_schema::main"]
    CargoDevSubcommands --> GenerateOpts["generate_options_reference::main"]
    CargoDevSubcommands --> GenerateEnvVars["generate_env_vars_reference::main"]

    GenerateCLI -->|Reflects on| UvCli["uv_cli::Cli"]
    GenerateJSONSchema -->|Generates from| SchemarsSchema["schemars::schema_for CombinedOptions"]
    GenerateOpts -->|Extracts from| OptionsMeta["uv_options_metadata OptionsMetadata"]
    GenerateEnvVars -->|Reads from| EnvVarsStatic["uv_static::EnvVars"]

    subgraph "Natural Language Space"
        CargoDevSubcommands
    end
    subgraph "Code Entity Space"
        GenerateCLI
        GenerateJSONSchema
        GenerateOpts
        GenerateEnvVars
        UvCli
        SchemarsSchema
        OptionsMeta
        EnvVarsStatic
    end
```

*Sources: [crates/uv-dev/Cargo.toml](), [crates/uv-dev/src/main.rs](), [crates/uv-dev/src/generate_cli_reference.rs]()*

---

### 2. Automated Reference and Schema Generation

To ensure documentation fidelity with evolving code, `uv` uses automated generation tools to produce Markdown references and a JSON schema file directly from Rust type metadata and CLI definitions.

#### 2.1 CLI Reference Generation

Implemented in `crates/uv-dev/src/generate_cli_reference.rs`, this tool leverages `clap`'s introspection abilities to generate a detailed Markdown reference of the entire CLI command hierarchy exposed by `uv_cli::Cli`.

- The tool recursively traverses commands and subcommands, collecting their names, descriptions, usage patterns, and options [crates/uv-dev/src/generate_cli_reference.rs:90-116]().

- It replaces certain text patterns (like converting `uv help python` to a hyperlink anchor) for enhanced Markdown navigation.

- Output is written or verified against the file `docs/reference/cli.md`.

- Operates in three modes: DryRun (print output), Check (validate file matches output), Write (overwrite file if changed) [crates/uv-dev/src/generate_cli_reference.rs:38-88]().

#### 2.2 Settings and Options Reference Generation

The `generate_options_reference.rs` generates Markdown documentation for configuration options exposed in `pyproject.toml`. It combines metadata from the `uv_settings::Options` and workspace settings in `uv_workspace::pyproject::ToolUv`.

- Uses the `uv_options_metadata` crate to retrieve detailed option descriptions, default values, and grouping information [crates/uv-dev/src/generate_options_reference.rs:22-215]().

- Outputs comprehensive hierarchical option documentation to `docs/reference/settings.md`.

- Supports the same operational modes as the CLI reference generation.

#### 2.3 Environment Variables Reference Generation

The environment variable reference (`generate_env_vars_reference.rs`) automatically documents environment variables recognized by `uv`.

- It extracts all defined variables from the `uv_static::EnvVars` static metadata and partitions them by those prefixed with `UV_` and external variables [crates/uv-dev/src/generate_env_vars_reference.rs:1-108]().

- Produces a Markdown file `docs/reference/environment.md` with sections for `uv`-defined and external environment variables, complete with documentation and version added notes.

#### 2.4 JSON Schema Generation

The JSON schema for combined configuration (`uv.schema.json`) is auto-generated by combining the Rust struct metadata of settings and workspace configuration (using Serde and Schemars). This ensures `pyproject.toml` validation and editor support stay in sync [crates/uv-dev/src/generate_json_schema.rs:10-136]().

- Uses `schemars::SchemaGenerator` in Draft07 mode to produce a JSON schema.

- Executes `prettier` on the output for consistency.

- Supports DryRun, Check, and Write modes.

*Sources: [crates/uv-dev/src/generate_cli_reference.rs](), [crates/uv-dev/src/generate_options_reference.rs](), [crates/uv-dev/src/generate_env_vars_reference.rs](), [crates/uv-dev/src/generate_json_schema.rs]() *

---

### 3. Repository Automation and Workflow Management

#### 3.1 Security Token Service and Access Policies

The project secures automation workflows and token requests via secure token service configurations. This access policy defines:

- Allowed requesting workflows (e.g. `release.yml`, `promote-pull-request.yml`).

- Target repositories covered (`astral-sh/uv`, `astral-sh/uv-dev`, `astral-sh/uv-security`).

- OIDC subject and claims matching rules to gate token issuance strictly.

This prevents unauthorized token issuance and secures cross-repository operations.

#### 3.2 Automations and Dispatch Mapping

`.github/automations-dispatch.json` configures event routing for centralized webhook event processing.

- Defines label events, comment commands, workflow dispatch triggers (such as merge requests, rebases, approval, triage), and failure alert workflows.

- Enables routed triggering of GitHub workflows based on PR state and labels [.github/automations-dispatch.json:1-173]().

#### 3.3 Pull Request Promotion Pipeline

The `promote-pull-request.yml` workflow coordinates the merge and promotion of PR changes across repositories within segmented security boundaries.

- Requests STS Tokens to authorize cross-repo actions [.github/workflows/promote-pull-request.yml:105-119]().

- Enforces guarding conditions to securely merge PRs [.github/workflows/promote-pull-request.yml:62-93]().

- Integrates with GitHub REST API via the `gh` CLI for PR viewing and merging [.github/workflows/promote-pull-request.yml:82-85]().

#### Automation Process Overview Diagram

```mermaid
graph TD
    GH_WebhookEvent["GitHub Webhook Event"] --> AutomationsDispatch[".github/automations-dispatch.json"]
    AutomationsDispatch --> PromoteWorkflow[".github/workflows/promote-pull-request.yml"]
    PromoteWorkflow --> STSRequest["Simple STS Token Exchange"]
    STSRequest --> STSConfig["Access Policies & OIDC Claims"]
    STSConfig --> GitHubAPI["GitHub REST API & gh CLI"]

    subgraph "Natural Language Space"
        GH_WebhookEvent
    end
    subgraph "Code Entity Space"
        AutomationsDispatch
        PromoteWorkflow
        STSRequest
        STSConfig
        GitHubAPI
    end
```

*Sources: [.github/automations-dispatch.json](), [.github/workflows/promote-pull-request.yml]()*

---

### 4. Dependency Management using Renovate Configuration

The repository manages dependency updates automatically through the Renovate bot, configured in `.github/renovate.json5`.

- Extends Astral internal Renovate preset plus custom regex managers targeting GitHub Actions and Cargo manifests [.github/renovate.json5:1-182]().
  
- Enables managers only for important domains: `github-actions`, `cargo`, and custom regex rules.

- Defines custom regex managers to extract versions for:
  - Docs (`docs/**/*.md`) GitHub Action versions [.github/renovate.json5:129-138]().
  - Workflow files (`.github/workflows/*.yml`) Codex CLI versions [.github/renovate.json5:150-158]().
  - Shell scripts for Codex release assets.
  - Rust MSRV and toolchain pins inside `Cargo.toml` and `rust-toolchain.toml` [.github/renovate.json5:159-180]().

- Groups update PRs by package sets and disables updates for certain dependencies (e.g., pinned `zip-rs`, GitHub runners) [.github/renovate.json5:14-51]().

- Supports branch prefixes for documentation-only changes [.github/renovate.json5:35-41]().

This setup provides staged, controlled, and customized dependency refreshes across the repository.

*Sources: [.github/renovate.json5]()*

---

### 5. Repository Utilities in the `scripts/` Directory

The `scripts/` directory contains various Python and shell scripts to assist in testing, validation, and release automation.

- Examples of utility scripts include validation of `pyproject.toml` against JSON schema, detection of conflicted pull requests via `scripts/find-conflicted-pull-requests.sh`, synchronization of Python version constants, and generation of known standard library lists.

These tools integrate with CI and release systems to maintain repository consistency and facilitate secure, up-to-date distributions.

---

### 6. Diagnostics, Logging, and Error Chains

Diagnostics and error reporting in `uv` are structured to propagate actionable hints to users through centralized error handlers and subscriber layers.

- Error handling is integrated in crates like `crates/uv/src/commands/diagnostics.rs`, where `hints_for_error` recursively traverses downcastable custom errors (such as `AddDependencyError`, `ToolRunUsageError`, `LockError`, `ResolveError`) to extract context-aware troubleshooting advice [crates/uv/src/commands/diagnostics.rs:27-68]().
- Logging initialization is handled in `crates/uv/src/logging.rs`, configuring `tracing-subscriber` layers with custom directives (e.g., `Level::DebugUv`, `Level::TraceUv`, `Level::TraceAll`), hierarchical formatting (`tracing-tree`), and performance duration export options via `tracing-durations-export` [crates/uv/src/logging.rs:33-117]().

*Sources: [crates/uv/src/commands/diagnostics.rs](), [crates/uv/src/logging.rs]()*

---

### Summary

The `uv` project features a robust developer tooling crate, `uv-dev`, that reflects core code artifacts into generated documentation and JSON schema for configuration validation. Complementing this, carefully crafted automation workflows, strict STS security policies, Renovate-managed dependency updates, diagnostic error handlers, and supportive scripts provide a cohesive infrastructure for development, testing, release, and ongoing maintenance.

This approach minimizes documentation drift, enhances configuration correctness, and secures critical automated operations impacting the user-facing release artifacts and repository health.

---

# End of 11.4 Developer Tooling and Code Generation

---

Sources:  
`crates/uv-dev/Cargo.toml`  
`crates/uv-dev/src/main.rs`  
`crates/uv-dev/src/generate_cli_reference.rs`  
`crates/uv-dev/src/generate_options_reference.rs`  
`crates/uv-dev/src/generate_env_vars_reference.rs`  
`crates/uv-dev/src/generate_json_schema.rs`  
`crates/uv/src/commands/diagnostics.rs`  
`crates/uv/src/logging.rs`  
`.github/automations-dispatch.json`  
`.github/workflows/promote-pull-request.yml`  
`.github/renovate.json5`

---

# Page: Script Execution

# Script Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-requirements/src/sources.rs](crates/uv-requirements/src/sources.rs)
- [crates/uv-requirements/src/specification.rs](crates/uv-requirements/src/specification.rs)
- [crates/uv-scripts/Cargo.toml](crates/uv-scripts/Cargo.toml)
- [crates/uv-scripts/src/lib.rs](crates/uv-scripts/src/lib.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of uv's support for running single-file Python scripts with embedded dependency metadata, as defined by [PEP 723](https://peps.python.org/pep-0723/). The script execution system allows users to specify dependencies inline within a Python script, together with Python version constraints, indexes, and other metadata, enabling a streamlined single-file workflow without the need for separate project or requirements files [crates/uv-requirements/src/specification.rs:108-123](), [crates/uv-scripts/src/lib.rs:32-41]().

Key capabilities include robust parsing of inline metadata via `uv-scripts`, creation and caching of ephemeral virtual environments tailored to the script's dependency footprint, and execution of the script in an isolated environment [crates/uv-requirements/src/specification.rs:108-123](), [crates/uv-scripts/src/lib.rs:172-200](). This approach facilitates easy script distribution, reproducibility, and dependency management.

For detailed technical information on metadata parsing, script lockfiles, and the `uv-scripts` crate, see [PEP 723 Inline Script Metadata](#12.1). For an in-depth explanation of ephemeral environment creation, overlay layers, caching, and script execution, see [Script Environment Lifecycle](#12.2).

Sources: [crates/uv-requirements/src/specification.rs:108-123](), [crates/uv-scripts/src/lib.rs:32-41](), [crates/uv-scripts/src/lib.rs:172-200]()

---

## Overview of Script Execution

The script execution subsystem orchestrates multiple phases starting from detecting the script source via `RequirementsSource` [crates/uv-requirements/src/sources.rs:11-34](), reading and parsing the PEP 723 inline metadata into `Pep723Item` [crates/uv-scripts/src/lib.rs:32-41](), converting that metadata into a structured internal dependency specification using `RequirementsSpecification::from_pep723_metadata` [crates/uv-requirements/src/specification.rs:108-123](), provisioning a suitable Python environment, and finally executing the script within it.

The system supports scripts originating from local files, standard input, or remote URLs, normalizing all inputs into a common representation `Pep723Item` [crates/uv-scripts/src/lib.rs:32-41](). This metadata is then mapped into a `RequirementsSpecification` [crates/uv-requirements/src/specification.rs:59-96]() reflecting dependencies, constraints, overrides, and indexes.

Once dependencies are resolved, uv creates or reuses an ephemeral virtual environment keyed by the script's requirements and environment parameters. The script is then executed within this isolated environment with proper working directory and Python interpreter context [crates/uv-scripts/src/lib.rs:91-100]().

### Script Execution Flow Architecture

```mermaid
graph TD
    InputSources["RequirementsSource<br/>crates/uv-requirements/src/sources.rs:11-34"] --> ItemParsing["Pep723Item<br/>crates/uv-scripts/src/lib.rs:32-41"]
    ItemParsing --> SpecConversion["RequirementsSpecification::from_pep723_metadata<br/>crates/uv-requirements/src/specification.rs:108-123"]
    SpecConversion --> EnvProvisioning["ScriptEnvironment / CachedEnvironment (provision ephemeral venv)"]
    EnvProvisioning --> Execution["Python Interpreter Execution"]
```

Sources: [crates/uv-requirements/src/sources.rs:11-34](), [crates/uv-scripts/src/lib.rs:32-41](), [crates/uv-requirements/src/specification.rs:59-123](), [crates/uv-scripts/src/lib.rs:91-100]()

---

## PEP 723 Inline Script Metadata

PEP 723 standardizes embedding TOML blocks in Python scripts using special comment delimiters:

- Begins with `# /// script`
- Ends with `# ///` [crates/uv-scripts/src/lib.rs:29-30]()

This block provides a rich, expressive metadata format inline with the script source, allowing specification of `dependencies`, `requires-python` version constraints, indexes, override dependencies, and custom source overrides (`tool.uv.sources`) [crates/uv-requirements/src/specification.rs:108-153](), [crates/uv-scripts/src/lib.rs:102-138]().

uv detects and extracts this metadata using the parsing routines in the `uv-scripts` crate, specifically via `Pep723Script::read` [crates/uv-scripts/src/lib.rs:172-200](), which reads a Python file, extracts the metadata block, and parses it into the `Pep723Metadata` struct [crates/uv-scripts/src/lib.rs:157-168]().

This metadata is then converted into a `RequirementsSpecification` via `RequirementsSpecification::from_pep723_metadata` [crates/uv-requirements/src/specification.rs:108-123]() which collects dependencies, constraints, overrides, and excludes as unresolved requirements ready for resolution and environment creation.

For comprehensive details on the PEP 723 script format, parsing, lockfile generation, and how uv interprets script metadata, see [PEP 723 Inline Script Metadata](#12.1).

Sources: [crates/uv-requirements/src/specification.rs:108-153](), [crates/uv-scripts/src/lib.rs:29-30](), [crates/uv-scripts/src/lib.rs:102-168](), [crates/uv-scripts/src/lib.rs:172-200]()

---

## Script Environment Lifecycle

Executing a PEP 723 script involves provisioning an ephemeral virtual environment customized per the dependency metadata. This environment lifecycle includes:

- Computing a cache key based on the script metadata, Python interpreter, indexes, and platform
- Creating a new virtual environment or reusing an existing cached one if parameters match
- Using an overlay mechanism to layer package installations and environment customizations
- Isolating the script execution with proper working directory and interpreter context [crates/uv-scripts/src/lib.rs:91-100]()

These ephemeral virtual environments ensure minimal overhead for scripting workflows and reproducible dependency setups for each script invocation.

The environment management is tightly integrated with uv's core services that manage Python discovery, environment creation (`venv`), caching, and execution orchestration.

For a detailed explanation of ephemeral environment creation, caching strategies, overlay handling, and script execution flow, see [Script Environment Lifecycle](#12.2).

Sources: [crates/uv-scripts/src/lib.rs:91-100](), [crates/uv-requirements/src/specification.rs:59-96]()

---

## Child Pages

- [PEP 723 Inline Script Metadata](#12.1) — Deep dive into the PEP 723 script format, inline metadata parsing, created script lockfiles, and the implementation inside the `uv-scripts` crate.
- [Script Environment Lifecycle](#12.2) — Exploration of ephemeral environment provisioning, caching, overlay mechanics, and the end-to-end script execution flow within uv.

---

# Page: PEP 723 Inline Script Metadata

# PEP 723 Inline Script Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/uv-requirements/src/sources.rs](crates/uv-requirements/src/sources.rs)
- [crates/uv-requirements/src/specification.rs](crates/uv-requirements/src/specification.rs)
- [crates/uv-scripts/Cargo.toml](crates/uv-scripts/Cargo.toml)
- [crates/uv-scripts/src/lib.rs](crates/uv-scripts/src/lib.rs)
- [docs/concepts/python-versions.md](docs/concepts/python-versions.md)
- [docs/concepts/tools.md](docs/concepts/tools.md)
- [docs/guides/install-python.md](docs/guides/install-python.md)
- [docs/guides/projects.md](docs/guides/projects.md)
- [docs/guides/scripts.md](docs/guides/scripts.md)
- [docs/guides/tools.md](docs/guides/tools.md)
- [docs/index.md](docs/index.md)

</details>



## Purpose and Scope

`uv` adopts PEP 723 to enable users to declare dependencies directly inside a standalone Python script using a standardized comment block. This eliminates the need for separate project configuration files or manual environment management for quick, single-file scripts.

This page covers:
- The PEP 723 script metadata format and `uv`'s source detection logic.
- How `uv` parses and represents metadata internally within `uv-scripts` [crates/uv-scripts/src/lib.rs:30-199]() and `uv-requirements` [crates/uv-requirements/src/specification.rs:107-167]().
- The data flow from script file to requirement specification.
- Script metadata accessors and configuration integration.

Sources: [crates/uv-scripts/src/lib.rs:30-199](), [crates/uv-requirements/src/specification.rs:107-167]()

---

## System Architecture and Data Flow for PEP 723 Metadata

When `uv` processes a Python script with inline metadata (e.g., via `uv run script.py` or `uv add --script`), it scans the file for a PEP 723 metadata block using a fast byte finder (`# /// script`), extracts the TOML table, parses it into `Pep723Metadata`, and converts it into `uv`'s internal `RequirementsSpecification` format [crates/uv-scripts/src/lib.rs:29-199](), [crates/uv-requirements/src/specification.rs:107-123]().

### Diagram: Metadata Parsing and Representation Flow

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    ScriptFile["script.py"]
  end

  subgraph "CodeEntitySpace"
    Parser["Pep723Script::read"]
    Metadata["Pep723Metadata::from_str"]
    FromMeta["RequirementsSpecification::from_pep723_metadata"]
    ReqSpec["RequirementsSpecification"]
  end

  ScriptFile -->|"fs_err::tokio::read"| Parser
  Parser -->|"Extract and parse TOML"| Metadata
  Metadata --> FromMeta
  FromMeta --> ReqSpec
```
Sources: [crates/uv-scripts/src/lib.rs:29-199](), [crates/uv-requirements/src/specification.rs:107-123]()

---

## Inline Metadata Format and Source Detection

The inline metadata block conforms to PEP 723: a TOML table embedded inside a comment block starting with `# /// script` and ending with `# ///`. `uv` detects PEP 723 scripts via file extensions (`.py`, `.pyw`) or extensionless inputs in `RequirementsSource::from_requirements_file` [crates/uv-requirements/src/sources.rs:37-86]().

### Core Supported Fields

| Table          | Field                    | Description                                                    |
| -------------- | -------------------------|---------------------------------------------------------------|
| `[project]`    | `dependencies`            | List of PEP 508 dependency specifications                      |
| `[tool.uv]`    | `constraint-dependencies` | Constraints to apply during resolution                         |
| `[tool.uv]`    | `override-dependencies`   | Overrides for dependencies or package replacements             |
| `[tool.uv]`    | `index`                   | Custom PyPI index URLs to use for resolution                   |
| `[tool.uv]`    | `sources`                 | Custom source repositories per package                         |

Sources: [crates/uv-requirements/src/sources.rs:37-86](), [crates/uv-requirements/src/specification.rs:107-167]()

---

## Implementation Details: `uv-scripts` and `uv-requirements`

### `uv-scripts` Crate

- **`Pep723Item` Enum**: Represents input sources of PEP 723 metadata (`Script`, `Stdin`, `Remote`) [crates/uv-scripts/src/lib.rs:32-41]().
- **`Pep723Script` Struct**: Represents a script file with parsed metadata, splitting the file into `prelude`, `metadata`, and `postlude`. Key function: `Pep723Script::read` [crates/uv-scripts/src/lib.rs:158-199]().
- **Accessors**: `Pep723ItemRef` provides uniform accessors for `metadata()`, `directory()`, `indexes()`, and `sources()` [crates/uv-scripts/src/lib.rs:62-139]().

### `uv-requirements` Crate

- **`RequirementsSource::Pep723Script`** variant identifies input from inline PEP 723 metadata [crates/uv-requirements/src/sources.rs:11-18]().
- **`RequirementsSpecification::from_pep723_metadata`** converts `Pep723Metadata` into internal unresolved requirements, constraints, and overrides [crates/uv-requirements/src/specification.rs:107-167]().

Sources: [crates/uv-scripts/src/lib.rs:32-199](), [crates/uv-requirements/src/specification.rs:107-167](), [crates/uv-requirements/src/sources.rs:11-18]()

---

## Script Environments and Caching Behavior

`uv` manages script-specific execution contexts by determining working directories and parsing configuration options via `Pep723ItemRef` helpers [crates/uv-scripts/src/lib.rs:62-139]().

### Diagram: Environment Configuration and Caching Lifecycle

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    InputItem["Script/Stdin/Remote"]
  end

  subgraph "CodeEntitySpace"
    ItemRef["Pep723ItemRef::metadata"]
    IndexFn["Pep723ItemRef::indexes"]
    SourceFn["Pep723ItemRef::sources"]
    SpecFn["RequirementsSpecification::from_pep723_metadata"]
  end

  InputItem --> ItemRef --> IndexFn
  ItemRef --> SourceFn
  IndexFn --> SpecFn
  SourceFn --> SpecFn
```
Sources: [crates/uv-scripts/src/lib.rs:62-139](), [crates/uv-requirements/src/specification.rs:107-147]()

---

## Script Lockfiles and Command Integration

`uv` treats a PEP 723 script as a first-class resolution unit, supporting dependency resolution via `RequirementsSource::Pep723Script` and mapping inline requirements through `RequirementsSpecification::from_pep723_metadata` [crates/uv-requirements/src/sources.rs:11-18](), [crates/uv-requirements/src/specification.rs:57-167]().

Sources: [crates/uv-requirements/src/sources.rs:11-18](), [crates/uv-requirements/src/specification.rs:57-167]()

---

# Page: Script Environment Lifecycle

# Script Environment Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-build-commands/src/lib.rs](crates/uv-build-commands/src/lib.rs)
- [crates/uv-environment-operations/Cargo.toml](crates/uv-environment-operations/Cargo.toml)
- [crates/uv-environment-operations/src/error.rs](crates/uv-environment-operations/src/error.rs)
- [crates/uv-environment-operations/src/install_target.rs](crates/uv-environment-operations/src/install_target.rs)
- [crates/uv-environment-operations/src/lib.rs](crates/uv-environment-operations/src/lib.rs)
- [crates/uv-lock-operations/src/lock_target.rs](crates/uv-lock-operations/src/lock_target.rs)
- [crates/uv-project-commands/src/run.rs](crates/uv-project-commands/src/run.rs)
- [crates/uv-project-commands/src/sync.rs](crates/uv-project-commands/src/sync.rs)
- [crates/uv-python-commands/src/list.rs](crates/uv-python-commands/src/list.rs)
- [crates/uv-python-discovery/Cargo.toml](crates/uv-python-discovery/Cargo.toml)
- [crates/uv-python-discovery/src/discovery.rs](crates/uv-python-discovery/src/discovery.rs)
- [crates/uv-requirements/src/script.rs](crates/uv-requirements/src/script.rs)
- [crates/uv-tool-commands/src/common.rs](crates/uv-tool-commands/src/common.rs)
- [crates/uv-tool-commands/src/run.rs](crates/uv-tool-commands/src/run.rs)

</details>



This page documents how `uv` creates, caches, and manages ephemeral Python environments tailored for standalone scripts containing PEP 723 inline metadata. Unlike persistent project virtual environments, script environments are transient, content-addressed, and optimized for single-file dependency specifications.

---

## Overview and Core Components

When executing a command such as `uv run script.py`, `uv` first checks for PEP 723 inline metadata embedded within the script. If metadata is detected, `uv` bypasses traditional workspace or project resolution and creates a dedicated, isolated environment specifically for that script.

### Key Data Structures and Components

| Component Name | Description | Defined / Used in |
| --- | --- | --- |
| `Pep723Script` | Represents a script with inline metadata parsed | [crates/uv-project-commands/src/run.rs:65-65]() |
| `ScriptInterpreter` | Performs discovery and resolution of the Python interpreter for scripts | [crates/uv-python-discovery/src/discovery.rs:146-183]() |
| `ScriptEnvironment` | Manages script-specific ephemeral environment lifecycle | [crates/uv-environment-operations/src/lib.rs:37-60]() |
| `EphemeralEnvironment` | A non-persistent Python environment used for one-off runs | [crates/uv-environment-operations/src/lib.rs:65-65]() |
| `CachedEnvironment` | A cached Python environment derived from a resolved dependency set | [crates/uv-environment-operations/src/lib.rs:32-32]() |

These components coordinate to parse inline script dependencies, discover or download compatible Python interpreters, resolve dependencies, and materialize ephemeral script environments cached globally by `uv` for reuse during repeated invocations.

Sources: [crates/uv-project-commands/src/run.rs:65-65](), [crates/uv-environment-operations/src/lib.rs:32-60]()

---

## Environment Creation and Discovery Flow

The lifecycle for script environment setup follows a structured pipeline:

1. **Parsing Script Metadata**  
   Using `Pep723Script`, `uv` extracts inline dependency specifications, Python version constraints, and extras from the target script file [crates/uv-project-commands/src/run.rs:90-128]().  

2. **Interpreter Discovery**  
   `ScriptInterpreter` locates an interpreter matching the script's requirements, either by finding a pre-installed interpreter or downloading one if needed [crates/uv-python-discovery/src/discovery.rs:146-183]().  

3. **Environment Resolution and Cache Lookup**  
   A content-addressed hash key, computed from the full dependency resolution and interpreter information, is used to query the `uv` global cache for a previously created, valid environment [crates/uv-environment-operations/src/lib.rs:11-12]().  

4. **Ephemeral Environment Instantiation**  
   On cache miss or invalid environment, an ephemeral environment is provisioned by resolving dependencies, downloading/installing distribution files, and linking them into a fresh isolated environment directory [crates/uv-environment-operations/src/lib.rs:70-71]().  

5. **Overlay and Parent Environment Setup**  
   The ephemeral environment may overlay additional site-packages or extend a parent environment by writing specialized `.pth` files and adjusting configuration files [crates/uv-environment-operations/src/lib.rs:65-71]().

### Script Environment Initialization Diagram

```mermaid
graph TD
    UserCLI["User CLI: uv run script.py"] --> ParseScript["Pep723Script"]
    ParseScript --> MetadataExtract["Inline Dependencies & Python Requirements"]
    MetadataExtract --> InterpreterDiscover["ScriptInterpreter"]
    InterpreterDiscover --> CacheQuery["ScriptEnvironment"]
    
    subgraph "Ephemeral Environment Resolution"
    CacheQuery --> ComputeHash["cache_digest / cache_name"]
    ComputeHash --> CacheLookup["uv global Cache (CacheBucket)"]
    CacheLookup -- "Hit & Valid" --> CachedEnvUse["CachedEnvironment"]
    CacheLookup -- "Miss or Invalid" --> ProvisionEnv["EphemeralEnvironment"]
    ProvisionEnv --> SyncEnv["update_environment()"]
    end
    
    CachedEnvUse --> ExecProcess["tokio::process::Command"]
    SyncEnv --> ExecProcess
```

Sources: [crates/uv-project-commands/src/run.rs:90-128](), [crates/uv-environment-operations/src/lib.rs:11-60](), [crates/uv-python-discovery/src/discovery.rs:146-183]()

---

## Caching and Hashing Details

To optimize repeated script execution, `uv` employs a global caching strategy for ephemeral environments:

- **Cache Key Computation**  
  The cache key is a digest computed by hashing the fully resolved dependency graph and metadata combined with the canonicalized Python interpreter's executable path using `cache_digest` and `cache_name` [crates/uv-environment-operations/src/lib.rs:11-12]().  

- **CachedEnvironment Contents**  
  The cached environment stores detailed resolution nodes (`ResolvedDist`), hash digests of distributions, and optional freshness metadata (`CacheInfo`) to validate environment integrity [crates/uv-environment-operations/src/environment.rs:1-50]().  

- **Cache Miss Handling**  
  When a cache miss or invalid cached environment occurs, `uv` re-resolves requirements and provisions a fresh ephemeral environment before caching it for future invocations [crates/uv-environment-operations/src/lib.rs:37-60]().  

Sources: [crates/uv-environment-operations/src/lib.rs:11-60](), [crates/uv-environment-operations/src/environment.rs:1-50]()

---

## Execution and Overlay Mechanism

After environment preparation, `uv` executes the script by spawning a subprocess with appropriate environment variables set to point to the ephemeral environment's Python interpreter and adjusted `PATH` using Tokio's asynchronous `Command` API [crates/uv-project-commands/src/run.rs:17-128]().

### Overlay Mechanism Details

- **Ephemeral `.pth` Overlay**  
  The `EphemeralEnvironment::set_overlay()` method writes a Python path hook `.pth` file named `_uv_ephemeral_overlay.pth` inside the environment's `site-packages` directory to dynamically include additional site-packages from parent or overlay environments [crates/uv-environment-operations/src/environment.rs:1-50]().  

- **Parent Environment Semantic Linking**  
  The `set_parent_environment()` method writes an `extends-environment` key into `pyvenv.cfg` pointing to the parent environment's `sys.prefix` [crates/uv-environment-operations/src/environment.rs:1-50]().  

- **System Site-Packages Inclusion**  
  The ephemeral environment can enable or disable inclusion of system site-packages via configuration flags [crates/uv-python-interpreter/src/lib.rs:1-21]().

### Ephemeral Environment Overlay Diagram

```mermaid
graph TD
    EphemeralEnv["EphemeralEnvironment"] --> setOverlay["set_overlay(_uv_ephemeral_overlay.pth)"]
    EphemeralEnv --> setParentEnv["set_parent_environment(pyvenv.cfg)"]
    setOverlay --> pthFile["Writes .pth file in site-packages"]
    setParentEnv --> cfgFile["Writes extends-environment key in pyvenv.cfg"]
    pthFile -->|dynamic import path extension| PyRuntime["Python Runtime Import Path"]
    cfgFile -->|static analysis tooling| TypeCheckers["ty / IDEs"]
```

Sources: [crates/uv-project-commands/src/run.rs:17-128](), [crates/uv-environment-operations/src/environment.rs:1-50](), [crates/uv-python-interpreter/src/lib.rs:1-21]()

---

## Type Checking, Metadata, and Update Logic

The script environment lifecycle is tightly coupled with commands such as `uv check --script` and metadata inspection utilities:

- **Type Checking (`uv check`)**  
  When `uv check` targets a script, it reuses the script's ephemeral environment generated via `ScriptEnvironment`. Static analysis tools run within the isolated interpreter environment [crates/uv-project-commands/src/run.rs:90-128]().  

- **Satisfaction Check**  
  Verifies that the existing `site-packages` directory satisfies all resolved requirements using `satisfies()` checks [crates/uv-environment-operations/src/lib.rs:25-38]().  

- **Fallback Resolution & Installation**  
  If the existing environment does not satisfy requirements, it triggers resolution and links resolved wheels into the ephemeral environment, ensuring full materialization [crates/uv-environment-operations/src/lib.rs:37-60]().

Sources: [crates/uv-project-commands/src/run.rs:90-128](), [crates/uv-environment-operations/src/lib.rs:25-60]()

---

# Page: Build Backend

# Build Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-build-backend/Cargo.toml](crates/uv-build-backend/Cargo.toml)
- [crates/uv-build-backend/src/lib.rs](crates/uv-build-backend/src/lib.rs)
- [crates/uv-build-backend/src/metadata.rs](crates/uv-build-backend/src/metadata.rs)
- [crates/uv-build-backend/src/source_dist.rs](crates/uv-build-backend/src/source_dist.rs)
- [crates/uv-build-backend/src/wheel.rs](crates/uv-build-backend/src/wheel.rs)
- [crates/uv-globfilter/src/glob_dir_filter.rs](crates/uv-globfilter/src/glob_dir_filter.rs)
- [crates/uv-globfilter/src/lib.rs](crates/uv-globfilter/src/lib.rs)
- [crates/uv-globfilter/src/main.rs](crates/uv-globfilter/src/main.rs)
- [crates/uv-globfilter/src/portable_glob.rs](crates/uv-globfilter/src/portable_glob.rs)
- [crates/uv/src/commands/build_backend.rs](crates/uv/src/commands/build_backend.rs)
- [crates/uv/tests/build/build_backend.rs](crates/uv/tests/build/build_backend.rs)
- [docs/concepts/build-backend.md](docs/concepts/build-backend.md)

</details>



This page provides a high-level overview of uv's native PEP 517 compliant build backend (`uv-build-backend`) and its PEP 517 integration architecture. As a parent page, it outlines core concepts and links to child pages for detailed technical information.

Sources: [crates/uv-build-backend/src/lib.rs:1-13](), [docs/concepts/build-backend.md:1-20]()

## Overview of `uv-build-backend`

The `uv` build backend is a native PEP 517 compliant system designed to transform Python source trees into standard distribution formats (wheels and source distributions). While `uv` supports any PEP 517 backend (e.g., `hatchling`, `setuptools`), it provides its own optimized backend, `uv-build-backend`, which is specialized for pure-Python projects and is the default for new projects initialized via `uv init` [docs/concepts/build-backend.md:5-17]().

Key characteristics include:

- **Performance**: Implemented in Rust, it efficiently handles file system traversal, file filtering, metadata generation, and compression. For example, it uses an `async-zip` crate with buffering to speed up wheel creation, employing a 16 MiB limit (`WHOLE_FILE_ZIP_ENTRY_LIMIT`) for fast-path file writes [crates/uv-build-backend/src/wheel.rs:32-40]().

- **Zero-Configuration by Default**: It adopts sensible defaults like expecting the source modules under `src/` with the module name derived by normalizing the package name (lowercased, with dots and dashes replaced by underscores) [docs/concepts/build-backend.md:64-80]().

- **Safety and Validation**: Validates project metadata and layout according to PEP specs, prevents common errors like inadvertently including `__pycache__` or virtual environments, and supports both normal and namespace packages [crates/uv-build-backend/src/metadata.rs:52-116](), [docs/concepts/build-backend.md:150-180]().

- **Compatibility**: Supports stable versions that have no breaking changes, ensuring broad compatibility. Other build frontends invoking the `uv_build` package can use the latest compatible versions, while the bundled backend in the `uv` CLI is used preferentially if compatible with version requirements [docs/concepts/build-backend.md:55-61]().

- **Standard Glob Patterns**: Implements file inclusion/exclusion filtering using PEP 639 portable glob patterns for predictable cross-platform behavior [crates/uv-globfilter/src/portable_glob.rs:59-73]().

Important limitations:

- Currently supports **pure Python** projects only. Projects with binary extension modules must use alternative backends like `hatchling` [docs/concepts/build-backend.md:17-20]().

- Supports building type stub packages (ending with `-stubs`) and complex namespace packages but warns about disabling safety checks when using `namespace=true` [docs/concepts/build-backend.md:180-194]().

Sources: [crates/uv-build-backend/src/lib.rs:8-13](), [crates/uv-build-backend/src/wheel.rs:32-40](), [crates/uv-build-backend/src/metadata.rs:52-116](), [crates/uv-globfilter/src/portable_glob.rs:59-73](), [docs/concepts/build-backend.md:64-194]()

## System Architecture

The build backend logic is encapsulated within the `uv-build-backend` crate, which exposes a core Rust library. This crate is used by the `uv` CLI and can also be used independently via the standalone Python `uv_build` package that implements the Python build backend interface.

### Diagram: Backend Public API to Code Entities
```mermaid
graph TD
    subgraph "PublicAPI"
        BW["build_wheel"]
        BSD["build_source_dist"]
        BE["build_editable"]
        META["metadata"]
    end

    subgraph "CoreImplementation"
        BW --> W_Impl["wheel.rs:build_wheel"]
        BE --> W_Impl
        BSD --> S_Impl["source_dist.rs:build_source_dist"]
        META --> W_Impl
    end

    subgraph "SupportSystems"
        W_Impl --> PT["metadata.rs:PyProjectToml"]
        S_Impl --> PT
        W_Impl --> GF["uv_globfilter:GlobDirFilter"]
        S_Impl --> GF
        W_Impl --> DW["lib.rs:DirectoryWriter"]
    end

    PT --> Val["ValidationError"]
    DW --> ZipW["ZipDirectoryWriter"]
    DW --> TarW["TarCodecGzWriter"]
    DW --> LW["ListWriter"]
```

This diagram shows the primary public functions exposed by the backend, linked to their implementations in the wheel-building and source distribution modules. Metadata parsing and validation are centralized in `metadata.rs`, while file filtering is handled by the `GlobDirFilter` from `uv_globfilter`. Directory writing abstracts over ZIP (for wheels), tar gzip (for source distributions), and list outputs.

Sources: [crates/uv-build-backend/src/lib.rs:8-13](), [crates/uv-build-backend/src/wheel.rs:43-91](), [crates/uv-build-backend/src/source_dist.rs:32-63](), [crates/uv-build-backend/src/metadata.rs:52-116](), [crates/uv-build-backend/src/lib.rs:114-128](), [crates/uv-build-backend/src/lib.rs:165-174]()

## Build Process Flow

The build backend follows a defined pipeline when building distributions:

| Stage          | Responsibility                               | Primary Code Entity                                         |
|----------------|----------------------------------------------|-------------------------------------------------------------|
| **Parsing**    | Reads and validates `pyproject.toml`.         | `PyProjectToml::parse` [crates/uv-build-backend/src/wheel.rs:50-51]()  |
| **Discovery**  | Finds Python modules and included data files. | `find_roots` [crates/uv-build-backend/src/wheel.rs:144-152]()          |
| **Filtering**  | Applies PEP 639-based glob patterns for include/exclude filtering. | `GlobDirFilter` [crates/uv-globfilter/src/glob_dir_filter.rs:15-18]()  |
| **Archiving**  | Packages files into ZIP archives for wheels or tar.gz for source distributions. | `DirectoryWriter` [crates/uv-build-backend/src/lib.rs:114-128]()       |

The backend ensures that exclusions override inclusions during file selection and filters out unwanted artifacts like `__pycache__`, `.pyc`, and `.pyo` files by default [docs/concepts/build-backend.md:200-205]().

Sources: [crates/uv-build-backend/src/wheel.rs:50-152](), [crates/uv-build-backend/src/lib.rs:114-128](), [crates/uv-globfilter/src/glob_dir_filter.rs:15-18](), [docs/concepts/build-backend.md:200-205]()

## PEP 517 Integration

The backend implements the standard PEP 517 and PEP 660 hooks allowing it to be used as a build backend for Python packaging tools. The `uv` tool invokes these hooks via a command dispatch system implemented in `crates/uv/src/commands/build_backend.rs`. This command module translates CLI or PEP 517 hook calls into backend library function calls.

### Diagram: PEP 517 Hooks to Command Dispatch
```mermaid
graph LR
    subgraph "PEP517Hooks"
        H1["build_wheel"]
        H2["build_sdist"]
        H3["build_editable"]
        H4["prepare_metadata_for_build_wheel"]
    end

    subgraph "CommandDispatch"
        H1 --> C1["build_wheel"]
        H2 --> C2["build_sdist"]
        H3 --> C3["build_editable"]
        H4 --> C4["prepare_metadata_for_build_wheel"]
    end

    subgraph "BackendLibrary"
        C1 --> R1["uv_build_backend::build_wheel"]
        C2 --> R2["uv_build_backend::build_source_dist"]
        C3 --> R3["uv_build_backend::build_editable"]
        C4 --> R4["uv_build_backend::metadata"]
    end
```

This diagram maps standard PEP 517 build hooks onto internal command functions defined in `crates/uv/src/commands/build_backend.rs` that interact with the core backend library.

Sources: [crates/uv/src/commands/build_backend.rs:8-91](), [crates/uv-build-backend/src/lib.rs:8-13]()

## Detailed Sub-Topics

For deeper technical implementation details, refer to the following child pages:

- **[Build Backend Implementation](#13.1)** — Documents the `uv-build-backend` crate in depth, covering wheel building, source distribution creation, metadata parsing and validation, configuration options, and file inclusion/exclusion using globs.  
  Sources: [crates/uv-build-backend/src/lib.rs:1-128](), [crates/uv-build-backend/src/metadata.rs:52-116](), [crates/uv-build-backend/src/wheel.rs:32-135](), [crates/uv-build-backend/src/source_dist.rs:32-74]()

- **[Build Frontend and PEP 517 Integration](#13.2)** — Explains the `uv-build-frontend` crate and how the `uv build` CLI command orchestrates the build process. Details include build isolation strategies, the `BuildDispatch` abstraction, and how `uv` invokes either its native backend or other external build backends.  
  Sources: [crates/uv/src/commands/build_backend.rs:1-91]()

---

This page focuses on the overarching architecture and major components of the build backend and its integration with `uv`. For building Python projects with `uv`, the native backend provides a fast, zero-config experience for most pure Python workflows, while still supporting flexible configuration and extensibility.

Sources:  
[crates/uv-build-backend/src/lib.rs:1-13](), [docs/concepts/build-backend.md:1-194](), [crates/uv-build-backend/src/wheel.rs:32-152](), [crates/uv-build-backend/src/source_dist.rs:32-74](), [crates/uv-build-backend/src/metadata.rs:36-116](), [crates/uv-globfilter/src/portable_glob.rs:59-73](), [crates/uv/src/commands/build_backend.rs:1-91]()

---

# Page: Build Backend Implementation

# Build Backend Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-build-backend/Cargo.toml](crates/uv-build-backend/Cargo.toml)
- [crates/uv-build-backend/src/lib.rs](crates/uv-build-backend/src/lib.rs)
- [crates/uv-build-backend/src/metadata.rs](crates/uv-build-backend/src/metadata.rs)
- [crates/uv-build-backend/src/source_dist.rs](crates/uv-build-backend/src/source_dist.rs)
- [crates/uv-build-backend/src/wheel.rs](crates/uv-build-backend/src/wheel.rs)
- [crates/uv-globfilter/src/glob_dir_filter.rs](crates/uv-globfilter/src/glob_dir_filter.rs)
- [crates/uv-globfilter/src/lib.rs](crates/uv-globfilter/src/lib.rs)
- [crates/uv-globfilter/src/main.rs](crates/uv-globfilter/src/main.rs)
- [crates/uv-globfilter/src/portable_glob.rs](crates/uv-globfilter/src/portable_glob.rs)
- [crates/uv/src/commands/build_backend.rs](crates/uv/src/commands/build_backend.rs)
- [crates/uv/tests/build/build_backend.rs](crates/uv/tests/build/build_backend.rs)
- [docs/concepts/build-backend.md](docs/concepts/build-backend.md)

</details>



The purpose of this page is to document the implementation details of the `uv-build-backend` crate (`uv_build`), which provides a native Rust implementation of a PEP 517-compatible build backend [crates/uv-build-backend/src/lib.rs:2-13](). It enables `uv` to build source distributions and wheels directly from a `pyproject.toml` file without relying on external Python build systems like `hatchling` or `setuptools`.

---

## 1. Overview and Architecture

The build backend is designed for high performance and strict adherence to modern packaging standards, including PEP 440, PEP 508, PEP 517, PEP 639, and PEP 660. It manages project configuration, metadata validation, glob-based file inclusion, and archive generation using a unified `DirectoryWriter` trait abstraction [crates/uv-build-backend/src/lib.rs:107-128](). This trait supports writing files to multiple output formats, such as directory trees, ZIP files (wheels), and `.tar.gz` archives (source distributions).

### Build Backend Data Flow And Code Entities

```mermaid
graph TD
    PY["pyproject.toml"] --> PPT["PyProjectToml::parse"]
    PPT --> FIND["find_roots"]
    SRC["SourceTree"] --> FIND
    FIND --> MATCH["GlobDirFilter::from_globs"]
    MATCH --> DW["DirectoryWriter"]
    DW -.-> ZW["ZipDirectoryWriter"]
    DW -.-> TW["TarCodecGzWriter"]
    DW -.-> LW["ListWriter"]
    ZW --> WHL["WheelFilename"]
    TW --> SDS["SourceDistFilename"]
```
Sources: [crates/uv-build-backend/src/lib.rs:107-187](), [crates/uv-build-backend/src/wheel.rs:45-126](), [crates/uv-build-backend/src/source_dist.rs:35-88]()

**Explanation:** The process begins by parsing `pyproject.toml` through `PyProjectToml` to extract project metadata and settings [crates/uv-build-backend/src/wheel.rs:54](). `find_roots` identifies the module root directories based on the package layout [crates/uv-build-backend/src/wheel.rs:141-148](). Files are filtered with `GlobDirFilter` to enforce includes and excludes based on glob expressions [crates/uv-globfilter/src/glob_dir_filter.rs:25-74](). The files are then written through a `DirectoryWriter` implementation that abstracts the destination format—either zipped wheels (`ZipDirectoryWriter`), gzipped tarballs (`TarCodecGzWriter` or `TokioTarGzWriter`), or collected into lists (`ListWriter`) for inspection [crates/uv-build-backend/src/lib.rs:107-187](), [crates/uv-build-backend/src/source_dist.rs:55-63]().

Sources: [crates/uv-build-backend/src/lib.rs:107-187](), [crates/uv-build-backend/src/wheel.rs:45-92](), [crates/uv-build-backend/src/source_dist.rs:33-64]()

---

## 2. Metadata Management and Validation

Metadata management is critical for compliance with packaging standards and for enabling the direct Rust-based build optimization path.

- The `PyProjectToml` struct parses and validates `pyproject.toml` project metadata, ensuring correct fields such as the package name, version, license, import namespaces, and entry points [crates/uv-build-backend/src/metadata.rs:1-205]().
- Validation errors are reported using a comprehensive `ValidationError` enum supporting cases such as invalid license expressions, forbidden dynamic metadata, empty import namespaces, and invalid script entry points [crates/uv-build-backend/src/metadata.rs:54-120]().
- The helper function `check_direct_build` determines if the project is compatible with the backend's direct Rust-based build process by verifying that `build-system.build-backend` is `uv_build`, `requires` matches exactly, and the version specifier is compatible [crates/uv-build-backend/src/metadata.rs:9-9](), [crates/uv-build-backend/src/metadata.rs:122-142]().
- Metadata validates `project.import-names` and `project.import-namespaces` entries using the `ImportEntry` type, supporting special suffixes like `; private` and enforcing uniqueness [crates/uv-build-backend/src/metadata.rs:144-186]().

Sources: [crates/uv-build-backend/src/metadata.rs:1-205](), [crates/uv-build-backend/src/lib.rs:9-9]()

---

## 3. File Discovery and Glob Filtering

File inclusion and exclusion are crucial to producing correct source distributions and wheels that do not contain unwanted files.

- **Portable Glob Syntax**: Uses [PEP 639](https://packaging.python.org/en/latest/specifications/glob-patterns/) for portable and consistent glob patterns. The `PortableGlobParser` supports two modes (`Pep639` and `Uv`) to allow character escaping with backslashes while prohibiting path separator escaping, ensuring cross-platform compatibility [crates/uv-globfilter/src/portable_glob.rs:64-106]().
- **Glob Directory Filter (`GlobDirFilter`)**: Implements an optimized directory traversal filter by converting multiple glob patterns into a deterministic finite automaton (DFA). This DFA enables quick prefix matching to avoid unnecessary directory descent during file system walking [crates/uv-globfilter/src/glob_dir_filter.rs:15-121](). If the DFA exceeds `DFA_SIZE_LIMIT` (1,000,000 bytes), the filter safely falls back to scanning all files with a warning [crates/uv-globfilter/src/glob_dir_filter.rs:8-9,60-70]().
- **Exclusions Priority**: Exclusions always take precedence over inclusions, ensuring generated or irrelevant files (e.g., `__pycache__`, `*.pyc`, and `*.pyo`) are excluded [crates/uv-build-backend/src/metadata.rs:34-36](), [crates/uv-build-backend/src/wheel.rs:138-158]().
- In source distributions, `pyproject.toml` is mandatory and may never be excluded [crates/uv-build-backend/src/lib.rs:59-60](), [crates/uv-build-backend/src/source_dist.rs:111-112]().

### File Inclusion And Exclusion Matching Flow

```mermaid
flowchart TD
    INC["SourceIncludeGlobs"] --> PARSE["PortableGlobParser::parse"]
    LIC["LicenseFiles"] --> PARSE
    RMD["ReadmeFile"] --> PARSE
    PARSE --> GDF["GlobDirFilter::from_globs"]
    EXC["SourceExcludeGlobs"] --> GSB["GlobSetBuilder::build"]
    WD["WalkDir"] --> GDF
    WD --> GSB
    GDF --> RES["IncludedFiles"]
    GSB --> RES
```
Sources: [crates/uv-build-backend/src/source_dist.rs:91-175](), [crates/uv-globfilter/src/glob_dir_filter.rs:25-74](), [crates/uv-globfilter/src/portable_glob.rs:99-106]()

Sources: [crates/uv-build-backend/src/source_dist.rs:85-177](), [crates/uv-build-backend/src/wheel.rs:138-158](), [crates/uv-globfilter/src/glob_dir_filter.rs:1-121](), [crates/uv-globfilter/src/portable_glob.rs:60-106]()

---

## 4. Wheel Building and Editable Installations

The `build_wheel` function is responsible for generating `.whl` files:

1. **Wheel Filename Composition**: Builds a canonical `WheelFilename` using the package name and version from the parsed metadata, targeting a generic Python 3 environment with ABI `None` and platform `any` [crates/uv-build-backend/src/wheel.rs:57-68]().
2. **Module Root Discovery**: Calls `find_roots` to determine module directory roots considering configurable `module_root`, `module_name`, and namespace package settings [crates/uv-build-backend/src/wheel.rs:141-148]().
3. **Exclude Matcher**: Compiles glob expressions for wheel exclusions from backend settings to filter out files during archive creation [crates/uv-build-backend/src/wheel.rs:138-158]().
4. **DirectoryWriter Implementation**: Uses `ZipDirectoryWriter` to write wheel contents as a ZIP archive. Small files (<=16 MiB) are buffered and written in one chunk for performance, while larger files employ a streaming approach [crates/uv-build-backend/src/wheel.rs:35-44](), [crates/uv-build-backend/src/wheel.rs:77]().
5. **RECORD File Creation**: Dynamically computes SHA-256 digests and file sizes while writing files to generate the required `RECORD` file in `.dist-info` metadata [crates/uv-build-backend/src/lib.rs:114-128](), [crates/uv-build-backend/src/wheel.rs:10-10]().

Editable wheels (`build_editable`) follow a similar execution path but produce wheels supporting PEP 660 editable installation requirements [crates/uv-build-backend/src/lib.rs:13](), [crates/uv/src/commands/build_backend.rs:39-54]().

Sources: [crates/uv-build-backend/src/wheel.rs:35-158](), [crates/uv-build-backend/src/lib.rs:114-187](), [crates/uv/src/commands/build_backend.rs:39-54]()

---

## 5. Source Distribution (sdist) Creation

The `build_source_dist` function creates source distributions as `.tar.gz` archives:

- Collects metadata and default files like `pyproject.toml`, README, license files, and user-specified data directories from backend settings [crates/uv-build-backend/src/source_dist.rs:86-171]().
- Verifies that `pyproject.toml` is never excluded [crates/uv-build-backend/src/lib.rs:59-60]().
- Supports multiple tarball writing backends (`TarBackend::TarCodec` via `TarCodecGzWriter` or `TarBackend::TokioTar` via `TokioTarGzWriter`), selected based on environment configuration [crates/uv-build-backend/src/source_dist.rs:35-64]().
- Writes all selected files using the `DirectoryWriter` abstraction [crates/uv-build-backend/src/lib.rs:107-128]().
- Saves the resulting tarball with a filename derived from package name and version with `.tar.gz` extension [crates/uv-build-backend/src/source_dist.rs:43-48]().

Sources: [crates/uv-build-backend/src/source_dist.rs:33-189](), [crates/uv-build-backend/src/lib.rs:59-60](), [crates/uv-build-backend/src/lib.rs:107-128]()

---

## 6. Integration with the uv CLI and PEP 517 Hooks

The `uv` CLI and build frontends interface with `uv-build-backend` via defined PEP 517 hook functions in `crates/uv/src/commands/build_backend.rs` [crates/uv/src/commands/build_backend.rs:7-93]().

### CLI To Build Backend Integration

```mermaid
graph LR
    subgraph "uv CLI Layer"
        BS["build_sdist"]
        BW["build_wheel"]
        BE["build_editable"]
        PM["prepare_metadata_for_build_wheel"]
    end

    subgraph "uv-build-backend Library Layer"
        BBS["build_source_dist"]
        BBW["build_wheel"]
        BBE["build_editable"]
        BPM["metadata"]
    end

    BS --> BBS
    BW --> BBW
    BE --> BBE
    PM --> BPM
```
Sources: [crates/uv/src/commands/build_backend.rs:9-93](), [crates/uv-build-backend/src/lib.rs:8-13]()

- CLI functions retrieve the current working directory and pass parameters such as output directories and the current `uv` version string to the backend [crates/uv/src/commands/build_backend.rs:9-93]().
- The backend emits the generated filename to standard output for consumption by build frontends [crates/uv/src/commands/build_backend.rs:18,35,52]().

Sources: [crates/uv/src/commands/build_backend.rs:7-93](), [crates/uv-build-backend/src/lib.rs:8-13]()

---

## 7. Key Implementation Components and Data Structures

| Component | Location | Responsibility |
|------------|----------|----------------|
| `PyProjectToml` | `metadata.rs` | Parses and validates project metadata and settings from `pyproject.toml` [crates/uv-build-backend/src/lib.rs:8]() |
| `BuildBackendSettings` | `settings.rs` | Represents `[tool.uv.build-backend]` configuration, including module roots, source inclusion/exclusion globs, and data directories [crates/uv-build-backend/src/lib.rs:10]() |
| `DirectoryWriter` (trait) | `lib.rs` | Abstracts writing files and directories into ZIP archives, TAR.GZ archives, or file lists [crates/uv-build-backend/src/lib.rs:114-128]() |
| `find_roots` | `wheel.rs` | Determines source tree module roots based on settings, supporting flat, `src/`, namespace, and stub packages [crates/uv-build-backend/src/wheel.rs:141-148]() |
| `GlobDirFilter` | `uv-globfilter/src/glob_dir_filter.rs` | Implements efficient directory tree filtering via compiled glob patterns to a DFA [crates/uv-globfilter/src/glob_dir_filter.rs:15-121]() |
| `ListWriter` | `lib.rs` | Records the list of intended files without writing output, used for dry-runs and inspection [crates/uv-build-backend/src/lib.rs:167-187]() |

Sources: [crates/uv-build-backend/src/lib.rs:1-187](), [crates/uv-build-backend/src/metadata.rs:1-116](), [crates/uv-globfilter/src/glob_dir_filter.rs:15-121]()

---

# References

- Implementation Entry Points: `crates/uv-build-backend/src/lib.rs`
- Metadata Parsing and Validation: `crates/uv-build-backend/src/metadata.rs`
- Wheel Building: `crates/uv-build-backend/src/wheel.rs`
- Source Distribution Building: `crates/uv-build-backend/src/source_dist.rs`
- Glob Filtering: `crates/uv-globfilter/src/glob_dir_filter.rs`, `crates/uv-globfilter/src/portable_glob.rs`
- CLI Integration: `crates/uv/src/commands/build_backend.rs`

Sources: All cited above.

---

# Page: Build Frontend and PEP 517 Integration

# Build Frontend and PEP 517 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-build-commands/src/lib.rs](crates/uv-build-commands/src/lib.rs)
- [crates/uv-build-frontend/Cargo.toml](crates/uv-build-frontend/Cargo.toml)
- [crates/uv-build-frontend/src/error.rs](crates/uv-build-frontend/src/error.rs)
- [crates/uv-build-frontend/src/lib.rs](crates/uv-build-frontend/src/lib.rs)
- [crates/uv-dispatch/src/lib.rs](crates/uv-dispatch/src/lib.rs)
- [crates/uv-environment-operations/Cargo.toml](crates/uv-environment-operations/Cargo.toml)
- [crates/uv-environment-operations/src/error.rs](crates/uv-environment-operations/src/error.rs)
- [crates/uv-environment-operations/src/lib.rs](crates/uv-environment-operations/src/lib.rs)
- [crates/uv-python-commands/src/list.rs](crates/uv-python-commands/src/list.rs)
- [crates/uv-python-discovery/Cargo.toml](crates/uv-python-discovery/Cargo.toml)
- [crates/uv-python-discovery/src/discovery.rs](crates/uv-python-discovery/src/discovery.rs)
- [crates/uv-tool-commands/src/common.rs](crates/uv-tool-commands/src/common.rs)
- [crates/uv-tool-commands/src/run.rs](crates/uv-tool-commands/src/run.rs)
- [crates/uv-types/src/traits.rs](crates/uv-types/src/traits.rs)

</details>



The **Build Frontend** in `uv` is responsible for orchestrating the construction of Python distributions—wheels and source distributions—from source directories or archives. It implements the frontend responsibilities of the PEP 517, PEP 660, and PEP 518 Python packaging standards. This enables `uv` to invoke any PEP 517-compliant build backend, such as `setuptools`, `hatchling`, `flit`, or `uv-build-backend` itself, by parsing build-system metadata and managing isolated build environments. It also facilitates richer integration of build isolation, dependency resolution, and extra build configuration injection.

This page explains:
- The `uv-build-frontend` crate as the implementation of the build frontend.
- How the `uv build` CLI command interacts with building.
- The `BuildDispatch` entity as a centralized dispatcher for build context.
- Build isolation and environment setup strategies.
- How `uv` invokes external build backends in a subprocess with proper environment injection.
- The error handling and mapping system for build failures.

---

## Build Architecture and Dispatch

The core of the build frontend orchestration is implemented inside the `crates/uv-build-frontend` crate (`[crates/uv-build-frontend/src/lib.rs]()`). This crate:
- Parses the `pyproject.toml` to obtain the build system configuration (`[build-system]` section).
- Handles defaults if `[build-system]` is missing (usually falling back to legacy setuptools).
- Resolves and installs build requirements in isolated virtual environments per PEP 517.
- Invokes the backend hooks (`build_wheel`, `build_sdist`) through Python subprocesses.
- Manages temporary directories and build isolation modes.

The `uv` executable exposes this functionality through build commands coordinating higher-level protocol adherence.

### BuildDispatch: Unified Build Context Dispatcher

`BuildDispatch` (defined in `[crates/uv-dispatch/src/lib.rs:153-181]()`) is a key trait implementer (`BuildContext`) responsible for gluing together build, install, and resolve crates without circular dependencies. It acts as an abstraction layer to unify:
- Python interpreter access and environment.
- Build isolation mode.
- Caching and virtual environment management.
- Resolution and installation of build requirements.

This unification supports:
- Recursive building of nested source distributions.
- Access to environment-level settings and injection of extra build dependencies.
- Build command orchestration with concurrency and state sharing.

#### Diagram: Build Dispatch and Frontend Entities

```mermaid
graph TD
    subgraph uv_types["uv-types"]
        BC["BuildContext"] ["crates/uv-types/src/traits.rs:92-162"]
    end

    subgraph uv_build_frontend["uv-build-frontend"]
        FF["uv-build-frontend"] ["crates/uv-build-frontend/src/lib.rs:1-52"]
        PT["PyProjectToml"] ["crates/uv-build-frontend/src/lib.rs:65-74"]
        BS["BuildSystem"] ["crates/uv-build-frontend/src/lib.rs:94-102"]
        BE["Pep517Backend"] ["crates/uv-build-frontend/src/lib.rs:167-178"]
        ERR["Error"] ["crates/uv-build-frontend/src/error.rs:19-58"]
    end

    subgraph uv_dispatch["uv-dispatch"]
        DSP["BuildDispatch"] ["crates/uv-dispatch/src/lib.rs:153-181"]
    end

    DSP -->|Implements| BC
    DSP -->|Calls| FF
    FF --> PT
    PT --> BS
    BS --> BE
    FF -->|Returns| ERR

    style BC stroke-width:2px
    style FF stroke-width:2px
    style DSP stroke-width:2px
```

Sources: [crates/uv-types/src/traits.rs:92-162](), [crates/uv-build-frontend/src/lib.rs:1-199](), [crates/uv-dispatch/src/lib.rs:153-181]()

---

## PEP 517 Integration Flow

The build workflow integrated into `uv` follows PEP 517 strictly:

1. **Project Detection & Parsing**  
   Reads `pyproject.toml`. If absent or missing `[build-system]`, defaults to `setuptools.build_meta:__legacy__` with minimal requirements (e.g., `setuptools >= 40.8.0`) as implemented in `[crates/uv-build-frontend/src/lib.rs:56-62]()`.

2. **Build Environment Preparation and Isolation**  
   According to `BuildIsolation` (defined in trait `BuildContext`), `uv` either creates a fresh isolated virtual environment for the build or uses the existing environment (`[crates/uv-types/src/traits.rs:119-125]()`).

3. **Installation of Build Dependencies**  
   Installs the dependencies listed under `[build-system].requires` into the isolated environment, plus any extra build dependencies injected from `uv` configuration and locks.

4. **Invocation of Build Backend Hooks**  
   Executes PEP 517 hooks like `build_wheel`, `build_sdist` by launching subprocesses with tightly controlled environment variables (`[crates/uv-build-frontend/src/lib.rs:180-211]()`).

### Diagram: Build Frontend PEP 517 Hook Invocation

```mermaid
sequenceDiagram
    participant CLI as uv build command
    participant Dispatch as BuildDispatch ["crates/uv-dispatch/src/lib.rs:153-181"]
    participant Frontend as uv-build-frontend ["crates/uv-build-frontend/src/lib.rs:1-52"]
    participant Env as Virtualenv / Build Environment
    participant Backend as External Build Backend (Python)

    CLI->>Dispatch: run Build Command
    Dispatch->>Frontend: parse pyproject.toml, extract build-system
    Frontend->>Env: create isolated virtualenv (if enabled)
    Frontend->>Env: install build dependencies
    Frontend->>Backend: run PEP 517 build hooks (via subprocess)
    Backend-->>Frontend: produce wheel or sdist path
    Frontend-->>Dispatch: return artifact path or error
    Dispatch-->>CLI: final build result
```

Sources: [crates/uv-build-frontend/src/lib.rs:56-115](), [crates/uv-dispatch/src/lib.rs:153-181]()

---

## Build Isolation and Configuration

`uv` enables configurable build isolation to guarantee clean and reproducible builds:

- **Isolation Modes (`BuildIsolation`)**  
  Controls whether builds occur in a completely isolated virtual environment (`Isolated`) or within the current environment (`Shared`) (`[crates/uv-types/src/traits.rs:123-125]()`).

- **Config Settings Injection**  
  Supports passing PEP 517 `--config-settings` forward to backends using `config_settings` and per-package `config_settings_package` APIs from `BuildContext` traits (`[crates/uv-types/src/traits.rs:126-130]()`).

- **Extra Build Dependencies Injection**  
  `uv` supports an additional mechanism to inject extra build dependencies from `[tool.uv.extra-build-dependencies]` to supplement `build-system.requires` (`[crates/uv-build-frontend/src/error.rs:154-182](), [crates/uv-types/src/traits.rs:146-151]()`).

Sources: [crates/uv-types/src/traits.rs:119-151](), [crates/uv-build-frontend/src/error.rs:154-182]()

---

## Build Errors and Hints

`uv` has layered error types and rich hints to diagnose build issues:

| Error Variant | Description | Hint and Recovery |
|-|-|-|
| `MissingHeader` | Backend failed due to missing system headers or libraries (`[crates/uv-build-frontend/src/error.rs:48-50]()`). | Suggests adding missing build dependencies to `[tool.uv.extra-build-dependencies]` or installing system packages (`[crates/uv-build-frontend/src/error.rs:154-182]()`). |
| `InvalidSourceDist` | Source tree without required `pyproject.toml` or `setup.py` (`[crates/uv-build-frontend/src/error.rs:25-26]()`). | Informs user that the source does not appear buildable. |
| `BackendPathOutsideSourceTree` | `backend-path` specified outside source directory in `pyproject.toml` (`[crates/uv-build-frontend/src/error.rs:35-36]()`). | Reports invalid `backend-path` usage. |

### Diagram: Source Tree Editable Policy

```mermaid
graph TD
    STP["SourceTreeEditablePolicy"] ["crates/uv-types/src/traits.rs:26-40"]
    STP --> P["Project mode"] ["crates/uv-types/src/traits.rs:32-33"]
    STP --> T["Tool mode"] ["crates/uv-types/src/traits.rs:38-39"]
    P --> IP["Workspace members default editable, explicit flags ignored"] ["crates/uv-types/src/traits.rs:48-49"]
    T --> EP["Explicit editability preserved, implicit defaults non-editable"] ["crates/uv-types/src/traits.rs:50-51"]
```

Sources: [crates/uv-types/src/traits.rs:26-52](), [crates/uv-build-frontend/src/error.rs:19-116]()

---

## Summary Table of Key Code Entities

| Name | Description | File / Lines |
|--------|-------------|--------------|
| `BuildDispatch` | Central dispatcher implementing `BuildContext` trait, coordinating build context | `[crates/uv-dispatch/src/lib.rs:153-181]()` |
| `uv-build-frontend` crate | Parses `pyproject.toml`, installs build requirements, and runs build backends | `[crates/uv-build-frontend/src/lib.rs:1-52]()` |
| `BuildContext` trait | Abstraction over build environment, interpreter, cache, resolution | `[crates/uv-types/src/traits.rs:92-162]()` |
| `Error` enum (build frontend) | Detailed build errors with hints and diagnostics | `[crates/uv-build-frontend/src/error.rs:19-58]()` |
| `Pep517Backend` | Struct representing PEP 517 backend specification from pyproject.toml | `[crates/uv-build-frontend/src/lib.rs:167-178]()` |

Sources: [crates/uv-dispatch/src/lib.rs:153-181](), [crates/uv-build-frontend/src/lib.rs:1-178](), [crates/uv-types/src/traits.rs:92-162](), [crates/uv-build-frontend/src/error.rs:19-58]()

---

# Page: Python Package Distribution (uv Python module)

# Python Package Distribution (uv Python module)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-build/ruff.toml](crates/uv-build/ruff.toml)
- [docs/guides/migration/index.md](docs/guides/migration/index.md)
- [docs/guides/migration/pip-to-project.md](docs/guides/migration/pip-to-project.md)
- [python/ruff.toml](python/ruff.toml)
- [python/uv/_find_uv.py](python/uv/_find_uv.py)
- [ruff.toml](ruff.toml)

</details>



This page documents the distribution of `uv` as a Python package on PyPI and its internal Python-side logic. Although `uv` is primarily a Rust-based CLI tool, it is also packaged as a Python module to facilitate seamless integration into Python workflows, continuous integration pipelines, and other tooling that depends on Python packages.

## Overview

The `uv` Python package is designed to distribute platform-specific Rust binaries while providing Python-native utilities to locate and interact with those binaries. This design enables users to install `uv` via standard Python tools such as `pip` or `pipx`, allowing easy installation, upgrading, and integration with Python projects.

A critical Python utility provided is `find_uv_bin()`, which implements a robust cross-platform search strategy for locating the `uv` executable binary across multiple typical installation layouts and Python environment configurations [python/uv/_find_uv.py:11-52](). Additionally, `uv` distributes a companion package called `uv-build` that acts as a native PEP 517 build backend for Python projects, enabling `uv`-based build isolation and metadata generation.

### Key Components

- **`uv` PyPI Package**  
  Distributes precompiled Rust binaries for various platforms, packaged for Python consumers.  
- **`find_uv_bin()` Function**  
  Python method defined in `python/uv/_find_uv.py` to locate the `uv` CLI binary reliably in a variety of installation and environment schemes [python/uv/_find_uv.py:11-52]().  
- **`uv-build`**  
  A specialized Python package implementing the PEP 517 build backend functionality for `uv` [crates/uv-build/ruff.toml:1-2]().  
- **Cross-Platform Support**  
  Supports Windows, macOS, and Unix-like systems with appropriate path search logic and naming conventions [python/uv/_find_uv.py:14-36]().

### Distribution Entity Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PY_UV["uv Python Package"] --> FIND_FN["find_uv_bin()"]
        PY_UV_BUILD["uv-build Package"] --> PEP517["PEP 517 Backend"]
    end

    subgraph "Code_Entity_Space"
        RUST_BIN["uv binary"]
        PY_FIND_UV["python/uv/_find_uv.py"]
        UV_BUILD_BACKEND["crates/uv-build"]
    end

    PY_UV --> PY_FIND_UV
    PY_FIND_UV --> RUST_BIN
    PY_UV_BUILD --> UV_BUILD_BACKEND
    UV_BUILD_BACKEND --> RUST_BIN
```

Sources: [python/uv/_find_uv.py:11-52](), [crates/uv-build/ruff.toml:1-2]().

---

## 14.1. uv Python Package

The `uv` Python package primarily acts as a distribution wrapper around the Rust `uv` executable binary. It allows users to install `uv` directly through Python ecosystems (`pip install uv`) and run `uv` commands as expected from a CLI tool.

A centerpiece of the package is the `find_uv_bin()` Python function defined in `python/uv/_find_uv.py` that attempts to locate the `uv` executable binary for the current platform and environment configuration [python/uv/_find_uv.py:11-52](). This function implements a multi-path search, covering:

- The default `scripts` directory for the active Python environment [python/uv/_find_uv.py:18]().
- The `scripts` directory of the base Python prefix [python/uv/_find_uv.py:20]().
- Installation-adjacent paths relative to the `uv` Python package location (to support flexible package installation layouts like `pip install --target` or `--prefix`) [python/uv/_find_uv.py:21-33]().
- The user scheme `scripts` directory [python/uv/_find_uv.py:35]().

It also correctly differentiates platform conventions, searching under `Scripts` on Windows and `bin` on Unix-like OSes [python/uv/_find_uv.py:23-29]().

For full implementation details, see [uv Python Package](#14.1).

### Binary Discovery Sequence

```mermaid
graph TD
    START["find_uv_bin()"] --> S1["sysconfig.get_path('scripts')"]
    S1 -- "Not found" --> S2["sysconfig.get_path('scripts', base_prefix)"]
    S2 -- "Not found" --> S3["site-packages/uv/bin or Lib/site-packages/uv/Scripts"]
    S3 -- "Not found" --> S4["User scheme (e.g. ~/.local/bin)"]
    S4 -- "Not found" --> ERR["raise UvNotFound"]
    
    S1 -- "Found" --> RET["Return Path"]
    S2 -- "Found" --> RET
    S3 -- "Found" --> RET
    S4 -- "Found" --> RET
```

Sources: [python/uv/_find_uv.py:11-52](), [python/ruff.toml:1-2]().

---

## 14.2. Git Integration

`uv` also integrates comprehensive Git support primarily to handle dependencies sourced from Git repositories seamlessly. This includes:

- Fetching packages directly from Git repositories.
- Resolving Git SHAs, branches, and tags to fixed commits.
- Caching repository revisions locally to avoid repeated cloning.
- Managing URL redaction for security and logging hygiene.
- Employing the `uv-git` crate for Rust-side Git operations.

This integration allows project lockfiles (`uv.lock`) to contain precise references to Git commits, ensuring reproducible builds even with dependencies coming from evolving Git repositories.

For full details, see [Git Integration](#14.2).

### Git Integration Concepts

| Concept           | Role                             | Related Logic                      |
|-------------------|---------------------------------|----------------------------------|
| `find_uv_bin`     | Locates binary for external calls | `python/uv/_find_uv.py`           |
| `requirements.in` | Inputs for repository dependencies | `docs/guides/migration/pip-to-project.md` |
| `uv.lock`         | Locks Git commit SHAs             | `docs/guides/migration/pip-to-project.md` |
| `sysconfig`       | Path discovery on host system      | `python/uv/_find_uv.py`           |

Sources: [python/uv/_find_uv.py:11-16](), [docs/guides/migration/pip-to-project.md:1-5]().

---

## Consumption as a Dependency

When used as a dependency by other projects and tools, `uv` provides:

- Reliable binary discovery via `find_uv_bin()` ensuring that Python tooling can locate executables without brittle assumptions [python/uv/_find_uv.py:11-12]().
- A native PEP 517 build backend through the `uv-build` package, enabling seamless build isolation and metadata generation [crates/uv-build/ruff.toml:1-2]().
- Compatibility with multi-platform builds because Rust binaries are cross-compiled and packed into Python wheels.
- Foundation for higher-level integration such as CI/CD automation, environment management, and advanced dependency resolution features.

Sources: [python/uv/_find_uv.py:11-12](), [crates/uv-build/ruff.toml:1-2](), [docs/guides/migration/pip-to-project.md:1-5]().

---

This completes the high-level overview of the Python package distribution of the `uv` project and its auxiliary support for Git integration and build backends. For implementation and usage details, please refer to the respective child pages:

- [uv Python Package](#14.1)  
- [Git Integration](#14.2)

---

# Page: uv Python Package

# uv Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [crates/uv-build/Cargo.toml](crates/uv-build/Cargo.toml)
- [crates/uv-build/pyproject.toml](crates/uv-build/pyproject.toml)
- [crates/uv-build/ruff.toml](crates/uv-build/ruff.toml)
- [crates/uv-version/Cargo.toml](crates/uv-version/Cargo.toml)
- [crates/uv/Cargo.toml](crates/uv/Cargo.toml)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/guides/integration/aws-lambda.md](docs/guides/integration/aws-lambda.md)
- [docs/guides/integration/docker.md](docs/guides/integration/docker.md)
- [docs/guides/integration/github.md](docs/guides/integration/github.md)
- [docs/guides/integration/pre-commit.md](docs/guides/integration/pre-commit.md)
- [docs/guides/migration/index.md](docs/guides/migration/index.md)
- [docs/guides/migration/pip-to-project.md](docs/guides/migration/pip-to-project.md)
- [pyproject.toml](pyproject.toml)
- [python/ruff.toml](python/ruff.toml)
- [python/uv/_find_uv.py](python/uv/_find_uv.py)
- [ruff.toml](ruff.toml)

</details>



The `uv` Python package provides a critical integration layer allowing the `uv` project manager—primarily developed in Rust—to be seamlessly used within Python environments. It exposes mechanisms for locating the bundled Rust `uv` executable binary across various platforms and installation scenarios, and supplies the `uv_build` Python package which acts as a native build backend for PEP 517 compliant Python packaging workflows.

This page explains the internal binary discovery implementation (`find_uv_bin()`), the cross-platform strategies employed, and details the `uv_build` package providing the build backend interface.

---

## Binary Discovery and `find_uv_bin()`

When the `uv` Python package is installed, it needs to locate the actual Rust binary executable (`uv`) so it can invoke it from Python. This discovery is non-trivial due to differences in installation schemes (e.g., virtual environments, user installs, prefix or target installs) and platform-specific directory layouts.

The key function responsible for this discovery is `find_uv_bin()` in `python/uv/_find_uv.py`. This function returns the absolute path to the `uv` binary by searching a prioritized list of candidate directories. If none are found, it raises a custom `UvNotFound` exception.

- **`uv_exe`**: The executable file name `uv` plus the platform-specific executable extension (e.g., `.exe` on Windows), queried via `sysconfig.get_config_var("EXE")` [python/uv/_find_uv.py:11-15]().
- **`targets`**: Candidate directories constructed from (in priority order) [python/uv/_find_uv.py:16-36]():
  1. The current Python installation's scripts directory (`sysconfig.get_path("scripts")`).
  2. The base Python prefix's scripts directory (handles venv base installs).
  3. For Windows, the `Scripts` directory next to `Lib/site-packages/uv`, for Unix-like systems, the `bin` directory adjacent to `lib/python*/site-packages/uv`.
  4. A `bin` directory adjacent to the module path itself (for `pip install --target` style installs).
  5. The user scheme's scripts directory (user installs).

Helpers `_module_path()`, `_matching_parents()`, and `_join()` assist in navigating the directory tree relative to the installed Python module [python/uv/_find_uv.py:55-90](). The `_matching_parents` function performs a case-insensitive match of directory parts with wildcard (`*`) support to find the appropriate parent directory path [python/uv/_matching_parents:60-83]().

### Diagram: Binary Discovery Flow
```mermaid
graph TD
    Start["find_uv_bin()"] --> GetExe["Construct 'uv' + sysconfig.get_config_var('EXE')"]
    GetExe --> CheckCurrScripts["Check sysconfig.get_path('scripts')"]
    CheckCurrScripts -- Found --> ReturnPath["Return found path"]
    CheckCurrScripts -- NotFound --> CheckBaseScripts["Check sysconfig.get_path('scripts', base=sys.base_prefix)"]
    CheckBaseScripts -- NotFound --> CheckModuleScripts["Check relative to module path via _matching_parents()"]
    CheckModuleScripts -- NotFound --> CheckTargetBin["Check adjacent 'bin' (target install layout)"]
    CheckTargetBin -- NotFound --> CheckUserScripts["Check user scheme scripts dir"]
    CheckUserScripts -- NotFound --> RaiseError["Raise UvNotFound exception"]
```
Sources: `python/uv/_find_uv.py:11-52`()

Sources: `python/uv/_find_uv.py:11-90`()

---

## Cross-Platform Considerations

- Windows uses `Lib/site-packages/uv` and searches upward for the `Scripts` directory [python/uv/_find_uv.py:23-25]().
- Unix-like systems use `lib/python*/site-packages/uv` and searches upward for the `bin` directory [python/uv/_find_uv.py:27-29]().
- The location logic fully accommodates various Python environment layouts, including virtual environments and user installs [python/uv/_find_uv.py:16-36]().

Sources: `python/uv/_find_uv.py:11-102`()

---

## `uv_build` Python Build Backend Package

The `uv_build` package exposes core build backend functionality conforming to [PEP 517](https://www.python.org/dev/peps/pep-0517/). It enables building wheels and source distributions directly from a project using the `uv` build system, as configured in [crates/uv-build/pyproject.toml:38-41]().

- Written in Rust for performance and reliability [pyproject.toml:8]().
- Supports building wheels (`.whl`) and sdists (`.tar.gz`) from `pyproject.toml`.
- Targets Python 3.8+ for its internal Python scripts [crates/uv-build/pyproject.toml:6]().
- Includes error validation, metadata generation, and file configuration via `tool.maturin` and `tool.uv` [crates/uv-build/pyproject.toml:42-79]().

### Diagram: Build Backend Entity Relationship
```mermaid
graph LR
    UB["uv_build"] -->|Calls PEP 517 hooks| BB["uv-build-backend"]
    BB -->|Parses & validates| PM["pyproject.toml metadata"]
    BB -->|Builds| WHEEL["Wheel (.whl) file"]
    BB -->|Builds| SDIST["Source distribution (.tar.gz) file"]
    UB -->|Exposes modules| PY["Python environment"]
```
Sources: `crates/uv-build/pyproject.toml:1-80`()

Sources: `crates/uv-build/pyproject.toml:1-80`(), `pyproject.toml:8`()

---

## Summary of Package Responsibilities

| Area                     | Component / File                      | Responsibility                                                 |
|--------------------------|-------------------------------------|----------------------------------------------------------------|
| Binary discovery          | `python/uv/_find_uv.py`              | Cross-platform discovery of `uv` binary path                   |
| Build backend interface  | `python/uv/_find_uv.py`              | PEP 517 implementations: wheel, sdist, editable wheels        |
| Build backend package    | `crates/uv-build/pyproject.toml`     | Package metadata and Maturin build configuration              |

Sources: `python/uv/_find_uv.py:11-102`(), `crates/uv-build/pyproject.toml:1-80`()

---

## References

- `find_uv_bin()` and helpers: [python/uv/_find_uv.py:11-101]()
- Build backend definition: [crates/uv-build/pyproject.toml:1-79]()

Sources: `python/uv/_find_uv.py:11-101`(), `crates/uv-build/pyproject.toml:1-79`()

---

# Page: Git Integration

# Git Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-distribution-types/src/requirement.rs](crates/uv-distribution-types/src/requirement.rs)
- [crates/uv-git-types/src/lib.rs](crates/uv-git-types/src/lib.rs)
- [crates/uv-git/Cargo.toml](crates/uv-git/Cargo.toml)
- [crates/uv-git/src/git.rs](crates/uv-git/src/git.rs)
- [crates/uv-git/src/lib.rs](crates/uv-git/src/lib.rs)
- [crates/uv-git/src/resolver.rs](crates/uv-git/src/resolver.rs)
- [crates/uv-git/src/source.rs](crates/uv-git/src/source.rs)
- [crates/uv-requirements-txt/src/snapshots/uv_requirements_txt__test__line-endings-whitespace.txt.snap](crates/uv-requirements-txt/src/snapshots/uv_requirements_txt__test__line-endings-whitespace.txt.snap)
- [crates/uv-requirements-txt/src/snapshots/uv_requirements_txt__test__parse-whitespace.txt.snap](crates/uv-requirements-txt/src/snapshots/uv_requirements_txt__test__parse-whitespace.txt.snap)

</details>



The purpose and scope of this page is to document `uv`'s Git support as implemented primarily in the `crates/uv-git` [crates/uv-git/Cargo.toml:1-38]() and `crates/uv-git-types` [crates/uv-git-types/Cargo.toml:1-1]() crates. This includes fetching packages from remote Git repositories, SHA resolution, revision caching, Git LFS integration, URL redaction via `uv-redacted`, and the core data flows connecting user-facing requirements to local bare databases and checkouts.

Sources:
- [crates/uv-git/Cargo.toml:1-38]()
- [crates/uv-git/src/lib.rs:1-14]()
- [crates/uv-git/src/git.rs:1-175]()
- [crates/uv-git/src/resolver.rs:1-194]()
- [crates/uv-git/src/source.rs:1-188]()
- [crates/uv-git-types/src/lib.rs:1-214]()

---

## System Architecture

Git integration within `uv` is organized into a layered architecture reflecting distinct responsibilities and data flow paths:

- **Resolution:** Mapping user-specified or manifest Git references (like a branch `main` or tag `v1.0`) to an exact commit SHA (`GitOid`) [crates/uv-git/src/resolver.rs:86-122]().
- **Fetching and Caching:** Cloning or fetching updates from remote Git repositories into a local bare Git database cache (`GitDatabase`) [crates/uv-git/src/git.rs:84-91]().
- **Checkout:** Extracting a specific commit into a local filesystem directory (`GitCheckout`) for usage by the build system [crates/uv-git/src/git.rs:94-101]().

These responsibilities correspond to core abstractions implemented across `uv-git`:

| Concept                     | Code Entity                | Description                          |
| --------------------------- | --------------------------| ---------------------------------- |
| Resolver (SHA mapping)      | `GitResolver`             | Maps Git URLs and refs into SHAs, supports GitHub API fast path and caching [crates/uv-git/src/resolver.rs:86-106](). |
| Repository Source           | `GitSource`               | High-level interface to fetch repositories and orchestrate checkout [crates/uv-git/src/source.rs:20-31](). |
| Remote repository           | `GitRemote`               | Wrapper for remote repository URL, manages fetch/clone operations [crates/uv-git/src/git.rs:77-80](). |
| Git repository cache        | `GitDatabase`             | Local bare repository clone storing all Git objects and refs [crates/uv-git/src/git.rs:84-91](). |
| Specific checkout revision  | `GitCheckout`             | Filesystem checkout for a single commit revision [crates/uv-git/src/git.rs:94-101](). |

### Architecture Diagram: Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Resolve["Resolve Git URL to Exact SHA"]
        Fetch["Fetch/Clone Git Repository"]
        Checkout["Checkout Source Tree"]
    end

    subgraph "Code_Entity_Space"
        GitResolver["GitResolver"]
        GitSource["GitSource"]
        GitRemote["GitRemote"]
        GitDatabase["GitDatabase"]
        GitCheckout["GitCheckout"]

        Resolve --> GitResolver
        Fetch --> GitSource
        GitSource -- "manages" --> GitRemote
        GitRemote -- "clones" --> GitDatabase
        GitDatabase -- "provides" --> GitCheckout
        Checkout --> GitCheckout
    end
```
Sources:
- [crates/uv-git/src/lib.rs:1-14]()
- [crates/uv-git/src/resolver.rs:86-194]()
- [crates/uv-git/src/source.rs:20-167]()
- [crates/uv-git/src/git.rs:77-101]()

---

## Git Resolution and SHA Mapping

### Overview

`uv` converts Git references defined in manifests or command-line arguments (such as `branch=main` or `tag=v1.2`) into exact commit hashes before checking out and building packages. This process is handled by `GitResolver` [crates/uv-git/src/resolver.rs:85-122]().

### Git Reference Resolution (`GitResolver`)

The `GitResolver` maintains a concurrent in-memory cache mapping logical Git references to precise commit OIDs (`GitOid` values) [crates/uv-git/src/resolver.rs:86-106]().

- Inserted mappings associate a `RepositoryReference` to a `GitOid` [crates/uv-git/src/resolver.rs:98-101]().
- Lookup methods query the cache to find known SHAs without network operations [crates/uv-git/src/resolver.rs:103-122]().
- Uses a concurrent hashmap (`papaya::HashMap`) with blocking resize mode [crates/uv-git/src/resolver.rs:87-94]().

### GitHub Fast Path

To reduce overhead, `uv` supports a fast path resolution for GitHub repositories using the GitHub REST API rather than executing full `git` clone or fetch commands [crates/uv-git/src/resolver.rs:128-146]().

- If enabled (not suppressed by `UV_NO_GITHUB_FAST_PATH`), it queries the GitHub API endpoint `/repos/{owner}/{repo}/commits/{rev}` [crates/uv-git/src/resolver.rs:133-162]().
- The API returns the exact commit SHA corresponding to the reference [crates/uv-git/src/resolver.rs:190-194]().
- Rate limiting is tracked globally via `GITHUB_RATE_LIMIT_STATUS` to avoid repeated failing requests [crates/uv-git/src/resolver.rs:148-152]().

### Reference Parsing and Resolution Logic

When falling back to local Git operations, references are resolved using `GitRepository::resolve` [crates/uv-git/src/git.rs:145-163]():

| Git Reference Type            | Git Revision Expression             | Resolution Method               |
| ---------------------------- | ---------------------------------- | ------------------------------ |
| Tag                          | `refs/remotes/origin/tags/{tag}^0`| [crates/uv-git/src/git.rs:148-148]() |
| Branch                       | `origin/{branch}^0`                 | [crates/uv-git/src/git.rs:149-149]() |
| BranchOrTag                  | Try branch then tag                 | [crates/uv-git/src/git.rs:150-152]() |
| BranchOrTagOrCommit          | Try branch, tag, then commit       | [crates/uv-git/src/git.rs:153-156]() |
| Default branch               | `refs/remotes/origin/HEAD`         | [crates/uv-git/src/git.rs:157-157]() |
| Named reference             | `{reference}^0`                    | [crates/uv-git/src/git.rs:158-158]() |
| Direct commit SHA            | `{commit}^0`                       | [crates/uv-git/src/git.rs:159-159]() |

Sources:
- [crates/uv-git/src/resolver.rs:86-194]()
- [crates/uv-git/src/git.rs:145-163]()

---

## Fetching and Caching Git Repositories

### Data Flow and Caching Layout

The fetch and caching subsystem stores Git data locally inside the global cache:
- **`db/`**: Holds bare Git repositories as `GitDatabase` instances [crates/uv-git/src/source.rs:68-70]().
- **`checkouts/`**: Contains checked-out worktrees (`GitCheckout`) representing specific commits [crates/uv-git/src/source.rs:140-145]().

### Sequence Diagram: Fetching Git Repository
```mermaid
sequenceDiagram
    participant GS as "GitSource"
    participant GR as "GitRemote"
    participant GD as "GitDatabase"
    participant GC as "GitCheckout"

    GS->>GR: "instantiate with remote URL"
    GS->>GS: "fetch() begins"
    GS->>GD: "look for bare repo at db/{repo_hash}"
    GD->>GD: "check if commit SHA is present"
    alt Commit exists with LFS check
        GS->>GS: "reuse existing GitDatabase"
    else
        GR->>remote Git server: "clone/fetch commit"
        GD->>GS: "updated GitDatabase"
    end
    GD->>GC: "copy_to checkout path with hardlinks"
    GC->>GS: "checkout directory ready"
```
Sources:
- [crates/uv-git/src/source.rs:20-167]()
- [crates/uv-git/src/git.rs:77-107]()

---

## Git LFS Support

`uv` integrates support for Git Large File Storage (LFS):
- `GitUrl` supports an `lfs: GitLfs` property [crates/uv-git-types/src/lib.rs:110-111]().
- `GitSource` and `GitDatabase` verify if requested commits include LFS artifacts [crates/uv-git/src/source.rs:66-98]().
- Missing LFS artifacts trigger `git lfs` fetch and validation commands.

Sources:
- [crates/uv-git/src/git.rs:23-37]()
- [crates/uv-git-types/src/lib.rs:30-50]()
- [crates/uv-git/src/source.rs:60-160]()

---

## Progress Reporting Integration

Progress reporting hooks are provided via the `Reporter` trait in `uv-git`.

### Diagram: Progress Reporting Architecture Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ReportProgress["Report Git Checkout and Fetch Progress"]
    end

    subgraph "Code_Entity_Space"
        GSource["GitSource"]
        GReporter["Reporter"]
        DFacade["Facade"]
        DReporter["uv_distribution::Reporter"]
        ProgressReporter["ProgressReporter"]

        ReportProgress --> GSource
        GSource -- "invokes" --> GReporter
        GReporter -- "implemented by" --> DFacade
        DFacade -- "delegates to" --> DReporter
        DReporter -- "renders via" --> ProgressReporter
    end
```
Sources:
- [crates/uv-git/src/source.rs:30-31]()
- [crates/uv-git/src/source.rs:129-131]()

---

## Security, URL Redaction, and Environment Sanitation

Git URLs embedding sensitive credentials are redacted using `SafeUrl` from `uv-redacted` [crates/uv-git/src/git.rs:15](). Additionally, environment variables like `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY`, `GIT_ALTERNATE_OBJECT_DIRECTORIES`, and `GIT_COMMON_DIR` are purged from the global `GIT` process builder command via `ProcessBuilder::env_remove` to prevent parent process contamination [crates/uv-git/src/git.rs:43-65]().

Sources:
- [crates/uv-git/src/git.rs:43-65]()
- [crates/uv-git/src/git.rs:73-77]()

---

# References

| Name | Location |
|-------|----------|
| `GitResolver` struct and API | [crates/uv-git/src/resolver.rs:87-194]() |
| `GitSource` fetch logic | [crates/uv-git/src/source.rs:20-167]() |
| Core Git structs (`GitDatabase`, `GitCheckout`, etc.) | [crates/uv-git/src/git.rs:77-107]() |
| Git LFS support and errors | [crates/uv-git/src/git.rs:23-37]()<br>[crates/uv-git-types/src/lib.rs:30-50]() |
| Global `GIT` command wrapper | [crates/uv-git/src/git.rs:43-65]() |

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/uv-dev/src/generate_preview_features_reference.rs](crates/uv-dev/src/generate_preview_features_reference.rs)
- [crates/uv-preview/src/lib.rs](crates/uv-preview/src/lib.rs)
- [crates/uv-resolver/Cargo.toml](crates/uv-resolver/Cargo.toml)
- [crates/uv-resolver/src/dependency_provider.rs](crates/uv-resolver/src/dependency_provider.rs)
- [crates/uv-resolver/src/error.rs](crates/uv-resolver/src/error.rs)
- [crates/uv-resolver/src/lib.rs](crates/uv-resolver/src/lib.rs)
- [crates/uv-resolver/src/pubgrub/dependencies.rs](crates/uv-resolver/src/pubgrub/dependencies.rs)
- [crates/uv-resolver/src/pubgrub/mod.rs](crates/uv-resolver/src/pubgrub/mod.rs)
- [crates/uv-resolver/src/pubgrub/package.rs](crates/uv-resolver/src/pubgrub/package.rs)
- [crates/uv-resolver/src/pubgrub/priority.rs](crates/uv-resolver/src/pubgrub/priority.rs)
- [crates/uv-resolver/src/pubgrub/report.rs](crates/uv-resolver/src/pubgrub/report.rs)
- [crates/uv-resolver/src/resolver/availability.rs](crates/uv-resolver/src/resolver/availability.rs)
- [crates/uv-resolver/src/resolver/batch_prefetch.rs](crates/uv-resolver/src/resolver/batch_prefetch.rs)
- [crates/uv-resolver/src/resolver/mod.rs](crates/uv-resolver/src/resolver/mod.rs)
- [crates/uv-trampoline/Cargo.lock](crates/uv-trampoline/Cargo.lock)
- [crates/uv-trampoline/Cargo.toml](crates/uv-trampoline/Cargo.toml)
- [crates/uv-trampoline/build.rs](crates/uv-trampoline/build.rs)
- [crates/uv-trampoline/src/bounce.rs](crates/uv-trampoline/src/bounce.rs)
- [crates/uv-trampoline/src/diagnostics.rs](crates/uv-trampoline/src/diagnostics.rs)
- [crates/uv/tests/sync/show_settings.rs](crates/uv/tests/sync/show_settings.rs)
- [docs/concepts/preview.md](docs/concepts/preview.md)
- [docs/concepts/python-versions.md](docs/concepts/python-versions.md)
- [docs/concepts/tools.md](docs/concepts/tools.md)
- [docs/guides/install-python.md](docs/guides/install-python.md)
- [docs/guides/projects.md](docs/guides/projects.md)
- [docs/guides/scripts.md](docs/guides/scripts.md)
- [docs/guides/tools.md](docs/guides/tools.md)
- [docs/index.md](docs/index.md)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the `uv` project. It provides in-depth technical context, implementation details, and code pointers for developers working on or exploring the codebase.

## Purpose and Scope

The scope of this glossary covers foundational architecture terms, package manager protocols, PEP specifications, and Rust crate entities implemented across `uv`. It serves as a single source of truth for architectural terminology.

## Core Domain Concepts

### Universal Resolution
`uv` performs *universal resolution* to compute a single unified set of dependencies that satisfy all possible Python environments the project targets. It does not resolve dependencies separately per environment but merges constraints for all environment markers and Python version requirements.

- **Implementation**: This is handled by the `Resolver` struct in `uv-resolver`. It supports variables called `UniversalMarker` and `ConflictMarker` which aid environment-marker-based constraints splitting and conflict detection.
- **Data flow**: The resolver applies constraints from each dependency, branching when fork markers are encountered to track version constraints independently per environment.
- **Key Components**:
  - `Resolver`: orchestrates SAT-solving resolution [crates/uv-resolver/src/resolver/mod.rs:120-123]().
  - `UniversalMarker`: tracks environment compatibility constraints [crates/uv-resolver/src/lib.rs:15]().
- **Code References**:
  - `Resolver`: [crates/uv-resolver/src/resolver/mod.rs:120-123]()
  - `UniversalMarker`: [crates/uv-resolver/src/lib.rs:15]()

Sources: [crates/uv-resolver/src/resolver/mod.rs:120-123](), [crates/uv-resolver/src/lib.rs:15]()

---

### PubGrub Algorithm
`PubGrub` is the SAT-solving dependency resolution algorithm implemented in `uv` for version constraints solving.

- **Role**: It incrementally assigns versions to packages, backtracking on conflicts to find a valid dependency graph satisfying all given constraints.
- **Fork Markers**: `uv` extends PubGrub to support *fork markers* for environment markers, enabling branching the resolution state per environment.
- **Key Types**:
  - `PubGrub` crate / module: core state machine and report integration [crates/uv-resolver/src/pubgrub/report.rs:60-76]().
  - `UvDependencyProvider`: provides dependency information for packages queried by the resolver [crates/uv-resolver/src/resolver/mod.rs:47]().
- **Code References**:
  - PubGrub report generation: [crates/uv-resolver/src/pubgrub/report.rs:60-76]()
  - Dependency provider: [crates/uv-resolver/src/resolver/mod.rs:47]()

Sources: [crates/uv-resolver/src/pubgrub/report.rs:60-76](), [crates/uv-resolver/src/resolver/mod.rs:47]()

---

### Fork Markers
Fork markers represent environment conditions within dependency resolution that cause the solver to branch its state.

- **Context**: Python projects often specify dependencies that apply conditionally based on environment markers (e.g., OS, Python version). The resolver must handle multiple parallel constraint branches.
- **Implementation**: 
  - Managed using `ForkStrategy` and fork mapping structures.
  - The resolver forks constraint state when evaluating `MarkerTree` and environment requirements.
- **Effect**: This allows one lockfile to contain platform-specific constraints without splitting dependency resolution runs explicitly.
- **Code References**:
  - Resolver environment and forking options: [crates/uv-resolver/src/resolver/mod.rs:72-76]()

Sources: [crates/uv-resolver/src/resolver/mod.rs:72-76]()

---

### Managed Python
`uv` supports *managed Python installations* separate from system Pythons.

- **Purpose**: Automatically download and manage Python interpreters from `python-build-standalone` distributions, ensuring consistent runtime environments.
- **Discovery**:
  - Searches virtual environments, managed installations, and system Python interpreters with ordering preferences.
  - Uses metadata downloaded in JSON form describing available Python versions.
- **Sysconfig Patching**: Managed Python installations are patched at `sysconfig` level to normalize paths and symbols, enabling portability and integration with `venv`.
- **Key Types**:
  - `PythonRequirement`: tracks Python version constraints [crates/uv-resolver/src/python_requirement.rs:1]() (or see re-export [crates/uv-resolver/src/lib.rs:8]()).
- **Code References**:
  - Python requirements: [crates/uv-resolver/src/python_requirement.rs:1]()

Sources: [crates/uv-resolver/src/python_requirement.rs:1]()

---

### Sysconfig Patching
The process of adjusting the Python standard `sysconfig` data within managed Python installations so paths and build-related configuration are consistent across platforms.

- **Rationale**: `python-build-standalone` Pythons embed platform-specific paths; patching enables builds and installs regardless of the host OS.
- **Implementation**:
  - The patch is applied post-extraction of the Python distribution.
  - Modifies configuration files to fix paths and metadata.
- **Code References**:
  - `uv-trampoline` and build-related configuration structures: [crates/uv-trampoline/Cargo.toml:59]()

Sources: [crates/uv-trampoline/Cargo.toml:59]()

---

### Trampolines
Trampolines are lightweight executable stubs placed in the user's PATH that forward execution to tool binaries or Python scripts without shell script overhead.

- **Purpose**: Fast, cross-platform launchers for Python tools and commands.
- **Implementation**:
  - Built via the `uv-trampoline` crate using Windows manifest embedding and lightweight binary wrappers.
- **Code Reference**:
  - `uv-trampoline` crate layout: [crates/uv-trampoline/Cargo.toml:59]()

Sources: [crates/uv-trampoline/Cargo.toml:59]()

---

### Ephemeral Environments
Temporary virtual environments automatically created to run scripts or commands with isolated dependencies.

- **Use Case**: For `uv run` or PEP 723 single-file script execution, ephemeral envs ensure dependencies are installed only for that run.
- **Lifecycle**: Created on demand in cache directories and discarded or reused as appropriate.
- **Implementation**:
  - Virtual environments created with standard venv routines and cached.
- **Code Reference**:
  - Resolver configuration and batch prefetching support: [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49]()

Sources: [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49]()

---

### Lockfile Versioning
`uv.lock` records fully resolved dependency graphs with package versions, sources, hashes, and environment compatibility.

- **Universal Resolution**: Single lockfile supports dependencies for multiple environment markers and Python versions.
- **Versioning**: Supports multiple lockfile revisions tracking features like metadata hashing and compatibility.
- **Data Structure**: Parsed/serialized via `Manifest` and resolver output structures.
- **Code Reference**:
  - Manifest definitions: [crates/uv-resolver/src/manifest.rs:1]()

Sources: [crates/uv-resolver/src/manifest.rs:1]()

---

### PEP Standards Referenced in `uv`

| PEP Number | Title | Explanation & Use in `uv` |
|---|---|---|
| 723 | Single-file scripts metadata | Enables inline dependency metadata parsing for single-file Python scripts. |
| 517 | Build system interface | `uv` supports PEP 517 for building source distributions and wheels, including the native build backend. |
| 508 | Dependency specification | Parsing and handling of `MarkerTree`, conditional dependencies, markers in requirements resolution. |
| 440 | Version identification | Parsing and matching of version specifiers like `~=`, `>=`, `<` according to PEP 440 for resolution. |
| 735 | Dependency groups | UV supports dependency groups (extras) as per PEP 735 standards in `pyproject.toml`. |
| 751 | Metadata for core Python packages | Used for packaging metadata definitions. |
| 625 | Source distribution binary formats | Supports PEP 625 standardized sdist formats via unpacking/extraction in `uv`. |

- **Code References**:
  - Version specifiers and PEP 440: [crates/uv-resolver/src/resolver/mod.rs:33-36]()
  - Dependency specifications and groups: [crates/uv-resolver/src/pubgrub/dependencies.rs:6-10]()

Sources: [crates/uv-resolver/src/resolver/mod.rs:33-36](), [crates/uv-resolver/src/pubgrub/dependencies.rs:6-10]()

---

### Trusted Publishing
`uv` supports publishing packages with enhanced security by leveraging *trusted publishing* flows.

- **Concept**: Uses OIDC tokens from CI/CD platforms (e.g., GitHub Actions) to authenticate without static credentials.
- **Benefits**: Secure, token-based authentication with ephemeral credentials simplifies publishing automation.
- **Implementation**:
  - Authenticated with token endpoints.
  - Uploads to PyPI or alternative registries as per configured indexes.
- **Code Reference**:
  - Resolver state and error management: [crates/uv-resolver/src/error.rs:41-45]()

Sources: [crates/uv-resolver/src/error.rs:41-45]()

---

### Link Modes
`uv` supports multiple file linking modes when installing packages or files into site-packages.

- **Modes**:
  - `hardlink`: Hardlink files to reduce space, failing if unsupported.
  - `reflink`: Create copy-on-write reflinks if supported by filesystem.
  - `copy`: Physically copy files.
- **Selection**: Configurable globally or per environment to optimize performance and compatibility.
- **Code Reference**:
  - Link mode configurations in test settings: [crates/uv/tests/sync/show_settings.rs:14-17]()

Sources: [crates/uv/tests/sync/show_settings.rs:14-17]()

---

### Workspaces
`uv` supports *Cargo-style* workspace layouts.

- **Purpose**: Manage multiple interlinked Python projects/repositories under one root with unified configuration and lockfile.
- **Discovery**: Members discovered by traversing directory trees and reading `pyproject.toml` files.
- **Features**:
  - Shared dependency graph and resolution.
- **Code Reference**:
  - Workspace member tracking in resolver state: [crates/uv-resolver/src/resolver/mod.rs:148]()

Sources: [crates/uv-resolver/src/resolver/mod.rs:148]()

---

### Dependency Groups
Defined per PEP 735 and implemented in `uv` to allow grouping dependencies logically (e.g., `dev`, `test`, `docs`).

- **Allows**:
  - Selective installation of dependency subsets.
  - Managing extras and optional features.
- **Implementation**:
  - Configured in `pyproject.toml` or `uv.toml`.
  - Represented internally via requirement scopes and dependency edge sources.
- **Code Reference**:
  - Dependency source scopes: [crates/uv-resolver/src/pubgrub/dependencies.rs:16-30]()

Sources: [crates/uv-resolver/src/pubgrub/dependencies.rs:16-30]()

---

### Preview Features
Experimental or in-development features gated behind preview flags.

- **Enabling**: Via CLI flags, environment variables, or config files.
- **Global Control**: Managed by the `PreviewFeature` bitflags enum within the `uv-preview` crate.
- **Code Reference**:
  - Preview initialization and feature checking: [crates/uv-preview/src/lib.rs:50-74]()

Sources: [crates/uv-preview/src/lib.rs:50-74]()

---

## System Architecture Diagrams

### CLI to Core Resolution Stack Diagram
"CLI to Core Resolution Stack"
```mermaid
graph TD
    subgraph "CLI Layer"
        uv_cli["uv_cli"]
    end

    subgraph "Resolver Engine"
        resolver["uv_resolver::Resolver"]
        state["uv_resolver::ResolverState"]
        batch["uv_resolver::BatchPrefetcher"]
    end

    subgraph "Core Algorithms"
        pubgrub["PubGrub SAT Solver"]
        provider["uv_resolver::UvDependencyProvider"]
    end

    uv_cli --> resolver
    resolver --> state
    state --> batch
    state --> pubgrub
    pubgrub --> provider
```
Sources: [crates/uv-resolver/src/resolver/mod.rs:120-161](), [crates/uv-resolver/src/resolver/batch_prefetch.rs:43-50]()

---

### Preview Feature Gating Flow Diagram
"Preview Feature Gating Flow"
```mermaid
graph LR
    subgraph "Configuration Input"
        env_var["Environment / CLI Flag"]
    end

    subgraph "uv-preview Crate"
        set_fn["uv_preview::set"]
        get_fn["uv_preview::get"]
        is_enabled["uv_preview::is_enabled"]
    end

    subgraph "Feature Evaluation"
        feature_flag["PreviewFeature"]
    end

    env_var --> set_fn
    set_fn --> get_fn
    get_fn --> is_enabled
    is_enabled --> feature_flag
```
Sources: [crates/uv-preview/src/lib.rs:50-136]()

---

## Summary Table of Terms

| Term | Definition | Code Reference |
|---|---|---|
| **PubGrub** | SAT-solving dependency resolver algorithm used to resolve package versions. | [crates/uv-resolver/src/pubgrub/report.rs:60-76]() |
| **Universal Resolution** | Single lockfile resolution across all environment markers and Python versions. | [crates/uv-resolver/src/lib.rs:15]() |
| **Fork Markers** | Environment markers that cause resolver to fork states, handling conditional dependencies. | [crates/uv-resolver/src/resolver/mod.rs:72-76]() |
| **Managed Python** | Automatically downloaded and managed Python installations from python-build-standalone. | [crates/uv-resolver/src/python_requirement.rs:1]() |
| **Sysconfig Patching** | Patching of sysconfig data in managed Python interpreters to support cross-platform usage. | [crates/uv-trampoline/Cargo.toml:59]() |
| **Trampolines** | Lightweight binary stubs to invoke tools quickly and portably. | [crates/uv-trampoline/Cargo.toml:59]() |
| **Ephemeral Environments** | Temporary virtual environments auto-created for script execution or `uv run`. | [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49]() |
| **Lockfile Versioning** | Versioned lockfiles storing fully resolved dependency graphs for all environments. | [crates/uv-resolver/src/manifest.rs:1]() |
| **PEP 723** | Single-file Python script inline dependency metadata standard. | [crates/uv-resolver/src/resolver/mod.rs:33-36]() |
| **PEP 517** | Python build system interface standard supported by uv-native backend. | [crates/uv-resolver/src/resolver/mod.rs:33-36]() |
| **PEP 508** | Dependency specification with environment markers. | [crates/uv-resolver/src/resolver/mod.rs:33-36]() |
| **PEP 440** | Python versions and specifier parsing. | [crates/uv-resolver/src/resolver/mod.rs:33-36]() |
| **PEP 735** | Dependency groups (extras) in pyproject.toml. | [crates/uv-resolver/src/pubgrub/dependencies.rs:16-30]() |
| **Trusted Publishing** | Auth flow using OIDC tokens from CI/CD for package registry uploading without static creds. | [crates/uv-resolver/src/error.rs:41-45]() |
| **Link Modes** | File linking modes for installs: hardlink, reflink, copy. | [crates/uv/tests/sync/show_settings.rs:14-17]() |
| **Workspaces** | Cargo-style multi-package management under a single lockfile and root config. | [crates/uv-resolver/src/resolver/mod.rs:148]() |
| **Dependency Groups** | Logical groupings of dependencies for selective installation or features. | [crates/uv-resolver/src/pubgrub/dependencies.rs:16-30]() |
| **Preview Features** | Opt-in experimental features gated by preview flags. | [crates/uv-preview/src/lib.rs:50-74]() |

Sources: [crates/uv-resolver/src/pubgrub/report.rs:60-76](), [crates/uv-resolver/src/lib.rs:15](), [crates/uv-resolver/src/resolver/mod.rs:72-148](), [crates/uv-resolver/src/python_requirement.rs:1](), [crates/uv-trampoline/Cargo.toml:59](), [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49](), [crates/uv-resolver/src/manifest.rs:1](), [crates/uv-resolver/src/pubgrub/dependencies.rs:16-30](), [crates/uv-resolver/src/error.rs:41-45](), [crates/uv/tests/sync/show_settings.rs:14-17](), [crates/uv-preview/src/lib.rs:50-74]()