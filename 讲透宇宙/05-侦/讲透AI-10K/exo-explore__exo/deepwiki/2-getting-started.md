<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [packaging/pyinstaller/exo.spec](packaging/pyinstaller/exo.spec)
- [src/exo/shared/constants.py](src/exo/shared/constants.py)
- [src/exo/shared/tests/test_namespace.py](src/exo/shared/tests/test_namespace.py)

</details>



This page provides an overview of how to get `exo` up and running on your devices, serving as a central hub linking to detailed guides on installation, first-run execution, and the macOS application. 

As a distributed AI inference system, `exo` connects multiple local or network-connected devices into a unified cluster [README.md:20](). Getting started involves setting up your environment and dependencies, launching the daemon, and optionally utilizing the macOS menu bar application for simplified management [README.md:73-77]().

For detailed installation instructions, see [Installation and Setup](#2.1). For a complete walkthrough of running your first inference workload, see [Running Your First Model](#2.2). If you are using macOS, see [Using the macOS Application](#2.3) for app-specific features and system integrations.

---

## Overview of Getting Started Flow

The following diagram bridges the high-level user entry points to the underlying core code entities responsible for system initialization.

**Diagram: User Entry Points to Code Entities**

```mermaid
graph TB
    subgraph "User Entry Points"
        CLI["CLI Command<br/>(uv run exo)"]
        Nix["Nix Flake<br/>(nix run .#exo)"]
        App["macOS App<br/>(EXO.app)"]
    end

    subgraph "Initialization Core [src/exo/main.py]"
        Args["Args.parse()<br/>(src/exo/main.py)"]
        Namespace["default_namespace()<br/>(src/exo/main.py)"]
        NodeCreate["Node.create()<br/>(src/exo/main.py)"]
    end

    CLI --> Args
    Nix --> Args
    App --> Args
    Args --> Namespace
    Namespace --> NodeCreate
```
Sources: [src/exo/shared/tests/test_namespace.py:39-49](), [README.md:73-89]()

---

## 2.1. Installation and Setup

`exo` can be installed and configured via multiple methods including pip, source code builds, and Nix environments. The system relies on standard environment variables and XDG base directories defined in `src/exo/shared/constants.py` to manage configuration files, data stores, model repositories, and logs.

Key environment variables and path configurations include:
- `EXO_HOME`: Overrides the default home directory configuration [src/exo/shared/constants.py:7-15]().
- `EXO_MODELS_DIRS`: Writable colon-separated directories for caching and storing downloaded model weights [src/exo/shared/constants.py:47-48]().
- `EXO_MODELS_READ_ONLY_DIRS`: Read-only model directories that are never written to or deleted from [src/exo/shared/constants.py:45-46]().

For complete installation steps, dependency requirements (such as `uv`, Rust nightly, and `macmon`), and path structures, see [Installation and Setup](#2.1).

Sources: [src/exo/shared/constants.py:7-58](), [CONTRIBUTING.md:7-34]()

---

## 2.2. Running Your First Model

Once installed, launching `exo` initializes the orchestrator node, discovers neighboring peers on the network, and exposes an OpenAI-compatible REST API [README.md:24-29](). Command-line arguments are processed via `Args.parse()` [src/exo/shared/tests/test_namespace.py:39-49](), while cluster isolation and discovery are governed by namespace configuration (`default_namespace()`) [src/exo/shared/tests/test_namespace.py:10-37]().

When a node starts up, it invokes `Node.create()` to spin up the underlying master, worker, router, and API subsystems. Users can then submit deployment specifications to split and run models across available hardware topologies.

For step-by-step instructions on launching nodes, cluster discovery, and executing inference requests, see [Running Your First Model](#2.2).

Sources: [src/exo/shared/tests/test_namespace.py:10-49](), [README.md:20-29]()

---

## 2.3. Using the macOS Application

For users on macOS (Sequoia 15.1 or later with Apple Silicon), `exo` provides a native menu bar application that simplifies cluster management and background execution [README.md:75-83](). The application integrates closely with macOS system services, offering visual controls for cluster namespaces, Hugging Face token configuration, and automated Thunderbolt networking setup.

The app architecture centers around components such as `ExoProcessController`, configuration views (`SettingsView`, `WelcomeView`), and background daemon supervisors, along with a dedicated uninstaller script.

For details on menu bar controls, network setup helpers, and app-specific configuration, see [Using the macOS Application](#2.3).

Sources: [README.md:75-99]()

---

