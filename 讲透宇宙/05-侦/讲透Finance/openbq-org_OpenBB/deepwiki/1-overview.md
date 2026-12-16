<!-- source: DeepWiki mcp.deepwiki.com · repo openbq-org/OpenBB · page 1 Overview · fetched 2026-11-12 -->

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/README.md](cli/README.md)
- [openbb_platform/CONTRIBUTING.md](openbb_platform/CONTRIBUTING.md)
- [openbb_platform/README.md](openbb_platform/README.md)
- [openbb_platform/core/README.md](openbb_platform/core/README.md)
- [openbb_platform/core/openbb/assets/reference.json](openbb_platform/core/openbb/assets/reference.json)
- [openbb_platform/core/openbb_core/app/deprecation.py](openbb_platform/core/openbb_core/app/deprecation.py)
- [openbb_platform/core/pyproject.toml](openbb_platform/core/pyproject.toml)
- [openbb_platform/core/tests/app/test_deprecation.py](openbb_platform/core/tests/app/test_deprecation.py)
- [openbb_platform/extensions/README.md](openbb_platform/extensions/README.md)
- [openbb_platform/extensions/devtools/pyproject.toml](openbb_platform/extensions/devtools/pyproject.toml)
- [openbb_platform/obbject_extensions/charting/examples.md](openbb_platform/obbject_extensions/charting/examples.md)
- [openbb_platform/pyproject.toml](openbb_platform/pyproject.toml)

</details>





The **OpenBB Open Data Platform (ODP)** is an open-source data integration layer designed to unify proprietary, licensed, and public financial and economic data sources into a single, typed Python client and expose them through multiple consumption surfaces including REST APIs, command-line interfaces, and desktop applications. It enables the "connect once, consume everywhere" paradigm for data engineers, analysts, quants, and AI systems—serving as a backend foundation for AI copilots, research dashboards, and enterprise analytics.

---

## Purpose and Scope

ODP consolidates heterogeneous datasets through a modular and extensible architecture, providing consistent data models and unified command surfaces exposed via Python, API, CLI, and desktop app interfaces. It supports integration with OpenBB Workspace—the enterprise UI for analysts—and AI agent servers via the MCP protocol.

This page gives a high-level introduction to the ODP, explaining the repository layout, main components, and how users consume the platform. Follow links to child pages for detailed installation instructions, usage examples, and developer workflows.

---

## Repository Layout and Main Components

The repository at https://github.com/openbq-org/OpenBB is organized into several key folders and packages corresponding to the core platform, CLI, desktop app, extension scaffolding, and example usage:

```mermaid
flowchart TD
    subgraph Repo ["OpenBB GitHub Repository"]
        direction TB
        OP["openbb_platform"]
        CLI["cli"]
        DESKTOP["desktop"]
        COOKIECUTTER["cookiecutter"]
        EXAMPLES["examples"]
    end

    OP --> CORE["openbb_core: core runtime, extension loader, FastAPI app"]
    OP --> EXTENSIONS["extensions: routers, providers, obbject extensions, API launcher, MCP server, dev tools"]
    OP --> DEV_INSTALL["dev_install.py: editable install script for development"]

    classDef folder fill:#f9f9f9,stroke:#333,stroke-width:1px;

    class OP,CLI,DESKTOP,COOKIECUTTER,EXAMPLES folder;
```

- **openbb_platform/**  
  The main Python platform codebase, consisting of:
  - `openbb-core`: Core runtime responsible for loading installed extensions, creating the unified typed Python client namespace (`from openbb import obb`), orchestrating command execution, and serving the REST API.
  - Extensions directory within it contains routers (command namespaces like equity, economy), providers (data integrations), and obbject extensions (result accessors like charting).
  - `dev_install.py` is a Python script that installs all packages in editable mode to ease local development workflows.

- **cli/**  
  Contains the `openbb-cli` command-line interface tool. It provides multiple dispatch modes including local in-process execution, remote REST API invocation, OpenAPI spec file execution, and generic OpenAPI compatibility.

- **desktop/**  
  Houses the React + Rust Tauri-based desktop application that provides a cross-platform UI frontend to the platform commands and data.

- **cookiecutter/**  
  Templates for generating new extensions (router, provider, or obbject extensions) for rapid scaffolding and project setup.

- **examples/**  
  Various usage examples including notebooks, scripts for the Python interface, a Streamlit app, and an Apache Beam pipeline demonstrating advanced workflows.

---

## Components & Their Roles

### 1. Core Runtime: `openbb-core`

- Discovers installed router, provider, and obbject extensions through setuptools entry points.
- Dynamically constructs the typed `openbb` package exposing commands through a unified `obb` namespace.
- Serves a FastAPI REST API based on the loaded routers and commands.
- Coordinates command execution: resolves provider fetchers for requested models and executes them.
- Wraps results in a consistent `OBBject` with metadata, charting accessors, and warnings.
- Manages system/user settings, credentials, authentication, and logging.

### 2. Extension Categories

- **Routers**  
  Define command namespaces like `obb.equity` or `obb.economy` grouping related financial/economic commands.

- **Providers**  
  Implement those commands by fetching and normalizing data from backend sources. Examples: `openbb-fred`, `openbb-sec`.

- **OBBject Extensions**  
  Add post-command result accessors or hooks, e.g., the `openbb-charting` extension that enables native plotting capabilities on results.

### 3. Consumption Surfaces

- **Python Interface**  
  The typed client is imported as `from openbb import obb`, enabling Python scripts and notebooks to query data with autocompletion and Pydantic models.

- **REST API**  
  The FastAPI server is launched by the `openbb-api` CLI tool, serving all routers and commands with OpenAPI docs and JSON Schema.

- **CLI Interface**  
  `openbb-cli` command line client with one-shot, batch, and interactive REPL modes, capable of dispatching commands locally or remotely.

- **MCP Server**  
  Model Context Protocol (MCP) server exposing commands as tools consumable by AI agents.

- **Desktop Application**  
  React+Rust Tauri desktop GUI provides interactive exploration and command execution leveraging the REST API and CLI under the hood.

---

## How the Pieces Fit Together

```mermaid
flowchart TD
    NatLang["Natural Language Space: User Interfaces"] -->|Python calls| PythonClient["`from openbb import obb`"]
    NatLang -->|CLI commands| CLI["`openbb-cli`"]
    NatLang -->|REST requests| RESTAPI["FastAPI `(openbb-api)`"]
    NatLang -->|AI agents| MCP["MCP Server"]
    NatLang -->|GUI| DesktopApp["Desktop Application (Tauri)"]

    PythonClient -->|Invocation| CoreRuntime["`openbb-core` runtime"]
    CLI -->|Command Dispatch| CoreRuntime
    RESTAPI -->|API Endpoints| CoreRuntime
    MCP -->|Expose AI tools| CoreRuntime
    DesktopApp -->|Uses CLI + API| RESTAPI & CLI

    CoreRuntime -->|Loads routers| Routers["Router Extensions (e.g. `openbb-equity`)"]
    CoreRuntime -->|Loads providers| Providers["Provider Extensions (e.g. `openbb-fred`)"]
    CoreRuntime -->|Runs post-hooks| OBBjectExt["OBBject Extensions (`openbb-charting` etc.)"]

    Routers -->|Define commands| Commands["Commands/Namespaces"]
    Providers -->|Fetch normalized data| DataSources["Various Financial/Economic Datasets"]

    style NatLang fill:#fff,stroke:#000,stroke-width:2px
    style CoreRuntime fill:#f9f9f9,stroke:#000
```

This architecture diagram shows the flow from user interfaces expressing natural language-like commands to the typed Python client, CLI, REST API, and AI surfaces. All consumption surfaces invoke the centralized `openbb-core` runtime that dynamically assembles installed routers, providers, and obbject extensions. The runtime selects the appropriate provider fetchers, runs commands, and applies any post-execution hooks, then returns standardized results. This enables consistent usage "connect once, consume everywhere".

---

## Summary of Key Namespaces and Packages

```mermaid
flowchart TD
    subgraph UserFacingNames ["User-Facing Namespaces"]
        PYOBB["`openbb.obb` Python client"]
        CLI["`openbb-cli` command-line"]

        RESTAPI["`openbb-api` REST service"]
        MCP["MCP server for AI agents"]
        DESKTOP["Desktop Application (Tauri)"]
    end

    subgraph Backend ["Platform Backend"]
        CORE["`openbb-core` runtime & assembly"]
        ROUTERS["Router Extensions (e.g. `openbb-equity`)"]
        PROVIDERS["Provider Extensions (e.g. `openbb-fred`)"]
        OBBJECT_EXT["OBBject Extensions (e.g. `openbb-charting`)"]
    end

    PYOBB --> CORE
    CLI --> CORE
    RESTAPI --> CORE
    MCP --> CORE
    DESKTOP --> RESTAPI & CLI

    CORE --> ROUTERS
    CORE --> PROVIDERS
    CORE --> OBBJECT_EXT
```

- **`openbb.obb`** — the dynamic, typed Python client exposed by `openbb-core` constructed from installed extensions.
- **Routers** provide logical namespaces grouping related commands.
- **Providers** implement commands by fetching data from real sources, supporting multiple interchangeable providers.
- **OBBject Extensions** add transformations or accessors on command results post execution.
- **REST API and CLI** surface commands for external applications, scripting, and shell usage.
- **MCP** server exposes commands as AI agent tools.
- **Desktop app** is a GUI client interacting via REST API and CLI mechanisms.

---

## Getting Started and Examples

- For installation, development workflow including `dev_install.py`, optional dependency groups, packaging layout, and API server launch, see the child page **[Getting Started & Installation](#1.1)**.

- To explore example scripts, Jupyter notebooks, a Streamlit app demo, and an Apache Beam pipeline integration, see **[Examples & Notebooks](#1.2)**.

---

## Concluding Notes

OpenBB ODP offers a modular, extensible, and unified ecosystem for financial and economic data integration, standardization, and consumption. By cleanly separating the core runtime, routers, providers, and result extensions, it enables plugging in new data sources and commands without breaking clients. Multiple consumption surfaces (Python API, REST, CLI, AI, Desktop) share the same backend runtime, embodying the "connect once, consume everywhere" approach.

This overview provides a platform foundation. Detailed technical coverage for command execution, router extensions, provider framework, CLI operation, and developer guides is provided in dedicated child pages.

---

### Sources

- README.md: lines 18-80  
- openbb_platform/README.md: lines 1-181  
- cli/README.md: lines 7-124  
- openbb_platform/core/README.md: lines 1-168

---

