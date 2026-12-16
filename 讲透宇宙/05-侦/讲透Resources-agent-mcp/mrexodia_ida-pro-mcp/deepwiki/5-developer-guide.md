<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/ida-pro-mcp · page 5 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [pyproject.toml](pyproject.toml)
- [src/ida_pro_mcp/ida_mcp/_sigmaker.py](src/ida_pro_mcp/ida_mcp/_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/api_sigmaker.py](src/ida_pro_mcp/ida_mcp/api_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/tests/__init__.py](src/ida_pro_mcp/ida_mcp/tests/__init__.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py](src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py)

</details>



This document provides high-level technical information for developers who want to understand, modify, or extend the `ida-pro-mcp` codebase. It outlines project organization, dependencies, core extension patterns, development environments, and testing methodologies. 

As a parent overview, this page summarizes the development ecosystem and links to dedicated child pages for deep dives into specific topics.

## System Architecture for Developers

The `ida-pro-mcp` system implements a multi-component architecture bridging AI assistants with IDA Pro through the Model Context Protocol (MCP). The architecture supports both a GUI proxy/plugin model and a headless supervisor/worker topology using `idalib`.

**Code Entity Mapping: Development Overview**
```mermaid
graph TB
    subgraph "Entry Points [pyproject.toml]"
        Server["ida-pro-mcp<br/>(ida_pro_mcp.server:main)"]
        Idalib["idalib-mcp<br/>(ida_pro_mcp.idalib_supervisor:main)"]
        Test["ida-mcp-test<br/>(ida_pro_mcp.test:main)"]
    end
    
    subgraph "Core Infrastructure [src/ida_pro_mcp/]"
        RPC["rpc.py<br/>MCP Registry"]
        Sync["sync.py<br/>@idasync / @tool_timeout"]
        Compat["compat.py<br/>Cross-Version Bridge"]
    end
    
    subgraph "API Modules [src/ida_pro_mcp/ida_mcp/]"
        Core["api_core.py"]
        Analysis["api_analysis.py"]
        Modify["api_modify.py"]
        Sigmaker["api_sigmaker.py"]
    end
    
    Server --> RPC
    Idalib --> RPC
    Test --> Core
    RPC --> Sync
    Sync --> Core
    Sync --> Analysis
    Compat --> Core
    
    classDef entry fill:#ffffff,stroke:#333,stroke-width:2px
    classDef infra fill:#ffffff,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
    classDef api fill:#ffffff,stroke:#333,stroke-width:1px
    
    class Server,Idalib,Test entry
    class RPC,Sync,Compat infra
    class Core,Analysis,Modify,Sigmaker api
```
**Sources:** [pyproject.toml:42-46](), [src/ida_pro_mcp/server.py:1-10](), [src/ida_pro_mcp/idalib_supervisor.py:1-10]()

---

## 5.1 Project Structure
The repository is organized into a proxy server package (`src/ida_pro_mcp/`) that delegates to either an IDA GUI plugin (`src/ida_pro_mcp/ida_mcp/`) or a headless supervisor/worker architecture (`idalib_supervisor.py`, `idalib_server.py`). Additional directories include support profiles, developer docs, and test fixtures.

For repository layout, module roles, and the IDAPython skills reference docs, see [Project Structure](#5.1).
**Sources:** [pyproject.toml:1-60](), [CLAUDE.md:1-25]()

---

## 5.2 Dependencies
Dependency management relies on `uv` and `pyproject.toml`, maintaining locked versions for reproducible builds. Key runtime dependencies include `idapro` (for headless SDK access) and `tomli-w`, alongside vendored MCP transport components (`zeromcp`).

For uv-based dependency management and key packages, see [Dependencies](#5.2).
**Sources:** [pyproject.toml:21-32](), [src/ida_pro_mcp/ida_mcp/zeromcp/README.md:1-10]()

---

## 5.3 Decorator Pattern and Type System
Exposing tools to LLMs relies on a strict decorator chain (`@tool` → `@idasync`/`@tool_timeout` → `@unsafe`) to ensure thread safety against IDA's single-threaded API. API contracts are formalized via `TypedDict` annotations, while `compat.py` bridges differences between IDA 8.x and 9.x SDK versions.

For details on the decorator chain, TypedDict contracts, and cross-version abstraction, see [Decorator Pattern and Type System](#5.3).
**Sources:** [src/ida_pro_mcp/ida_mcp/compat.py:1-200](), [CLAUDE.md:26-69]()

---

## 5.4 Adding New Functionality
Adding new tools or resources follows standard conventions: batch-first designs, robust input normalization via `utils.py`, and structured docstrings that serve as LLM tool descriptions. Modern modules like `api_survey.py` and `api_sigmaker.py` provide clear examples of compound analysis tools.

For a step-by-step guide to adding API tools and resources, see [Adding New Functionality](#5.4).
**Sources:** [CLAUDE.md:41-57](), [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:112-166]()

---

## 5.5 Building and Packaging
Distribution is managed via standard `setuptools` build configurations, helper scripts like `uv-package.sh`, and plugin definition files (`ida-plugin.json`) required by IDA Pro to load the extension properly.

For build config, packaging scripts, and release processes, see [Building and Packaging](#5.5).
**Sources:** [pyproject.toml:38-40](), [CLAUDE.md:86-90]()

---

## 5.6 Development Environment
Setting up an effective development loop involves symlink-based plugin installation, hot-reload capabilities, the MCP Inspector for interactive protocol debugging, and local linting/type-checking configurations.

For symlink installation, hot-reload, and the MCP Inspector, see [Development Environment](#5.6).
**Sources:** [CLAUDE.md:70-91]()

---

## 5.7 Testing Infrastructure
The project includes a custom test harness (`framework.py`, `ida-mcp-test`) that runs suite-based regressions against standardized fixtures (`crackme03.elf`, `typed_fixture.elf`). Tests validate semantic round-trips and error handling across both GUI and headless modes.

For the custom test framework, runner options, and pytest suites, see [Testing Infrastructure](#5.7).
**Sources:** [CLAUDE.md:92-127](), [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py:1-61]()

---

