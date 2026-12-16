<!-- source: DeepWiki mcp.deepwiki.com · repo i12bp8/decomp.wtf · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [site/public/index.html](site/public/index.html)
- [site/public/site.css](site/public/site.css)
- [src/decompnet/__init__.py](src/decompnet/__init__.py)
- [src/decompnet/app/cli.py](src/decompnet/app/cli.py)

</details>



`decomp.wtf` (packaged as `decompnet`) is a local, AI-agent-driven matching decompilation system designed to ingest retro game binaries and produce clean C source code that compiles byte-for-byte to the original executable [pyproject.toml:2-4](). Operating entirely on the local machine without cloud telemetry or required accounts, it integrates AI agents via the Model Context Protocol (MCP) with original period compilers and binary analysis tools [README.md:70]().

> [!NOTE]
> **Project Status:** `decomp.wtf` has been officially discontinued and archived by its author [README.md:1-7](). The repository remains available under the MIT license, but active maintenance, issue resolution, and feature updates have ceased [README.md:7](). Installations will continue to function locally [README.md:7]().

Sources: [pyproject.toml:1-6](), [README.md:1-12](), [src/decompnet/__init__.py:1-6]()

---

## High-Level Architecture

The system operates as a local client-server stack bridging natural language AI agents with low-level binary analysis and compilation pipelines. Users or automated agents interact with the system via the command-line interface or an embedded Model Context Protocol (MCP) server, which talks to a local Starlette/Uvicorn server managing project state, function claims, and compilation runs.

```mermaid
graph TD
    subgraph "Natural Language & User Space"
        A1["CLI Entrypoint" -->|"decompnet.app.cli:main"| B1]
        A2["AI Agent" -->|"MCP Protocol"| C1]
    end

    subgraph "Server & Application Layer"
        B1["Local Server" -->|"server.py build()"| C1["MCP Tool Surface" -->|"tools.py build_mcp"| D1]
        B1 -->|"HTTP / WS"| E1["Web SPA GUI" -->|"app.js"| F1]
    end

    subgraph "Coordination & Engine Layer"
        C1 -->|"Claims & Attempts"| D1["RomNetwork Engine" -->|"engine.py RomNetwork"| E2]
        C1 -->|"Fork Management"| D2["ForkEngine" -->|"forkengine.py"| E3]
    end

    Sources: [pyproject.toml:30-32](), [src/decompnet/app/cli.py:120-163](), [src/decompnet/app/server.py](), [src/decompnet/app/tools.py]()
```

### System Pipeline and Component Mapping

To understand how natural language requests translate into binary-accurate C functions, the system routes tasks through specific modules responsible for ingestion, agent coordination, and compilation checks:

```mermaid
graph LR
    subgraph "Ingestion & Detection"
        IN["ROM/Disc Binary" -->|"detect.py"| SP["split.py splat64"]
    end

    subgraph "Analysis & Matching"
        SP -->|"Function Slices"| NT["RomNetwork engine.py"]
        NT -->|"Compile & Diff"| SC["scoring.py diff score"]
    end

    subgraph "Agent Automation"
        AG["AI Agent tools.py"] -->|"Claim / Edit context.h"| NT
        AG -->|"Invoke Compiler"| SC
    end

    subgraph "Rebuildable Output"
        SC -->|"Score 0 Match"| EX["export.py rebuildable tree"]
    end

    Sources: [src/decompnet/app/detect.py](), [src/decompnet/app/split.py](), [src/decompnet/app/engine.py](), [src/decompnet/app/scoring.py](), [src/decompnet/app/tools.py](), [src/decompnet/app/export.py]()
```

Sources: [pyproject.toml:30-36](), [src/decompnet/app/cli.py:120-163](), [src/decompnet/app/server.py](), [src/decompnet/app/engine.py](), [src/decompnet/app/tools.py](), [src/decompnet/app/static/app.js](), [src/decompnet/app/detect.py](), [src/decompnet/app/split.py](), [src/decompnet/app/scoring.py](), [src/decompnet/app/export.py]()

---

## Repository Layout

The codebase is organized into a modular Python package under `src/decompnet/`, accompanied by documentation, public web assets, and test suites:

| Path / Directory | Description |
| :--- | :--- |
| `src/decompnet/cli.py` | Primary `decompnet` entrypoint and bridge manager [pyproject.toml:31]() |
| `src/decompnet/app/cli.py` | The main `decomp` launcher, port binding, and server runner [src/decompnet/app/cli.py:1-25]() |
| `src/decompnet/app/server.py` | Starlette HTTP server, REST API routing, security guards, and MCP mounting |
| `src/decompnet/app/engine.py` | `RomNetwork` coordination engine for ROM projects [src/decompnet/app/cli.py:123]() |
| `src/decompnet/app/forkengine.py` | Lifecycle management for public decompilation forks |
| `src/decompnet/app/tools.py` | Model Context Protocol (MCP) tool catalog (`build_mcp`) |
| `src/decompnet/app/scoring.py` | Binary diff scoring and ELF object comparison |
| `src/decompnet/app/export.py` | Rebuildable project tree export pipeline |
| `tests/` | Comprehensive pytest suite covering platform engines and agent hooks [pyproject.toml:38-41]() |
| `site/` | Landing page, documentation, and installation script hosting |

Sources: [pyproject.toml:30-41](), [src/decompnet/app/cli.py:1-26]()

---

## Child Pages

For detailed technical specifications, refer to the child pages:

- **[Installation and Setup](#1.1)** — Linux `install.sh` pipeline, Windows `install.ps1` and WSL2 provisioning, Docker setup, development scripts, `uv` tool integration, and `decomp setup` toolchain downloading.
- **[CLI Commands](#1.2)** — `decomp` and `decompnet` command entrypoints (`run`, `url`, `setup`, `stop`, `connect`, `host`, `join`, `share`, `update`, `mcp`), environment detection, and launcher behavior.
- **[Packaging and Dependencies](#1.3)** — `pyproject.toml` configuration, entrypoints, `uv.lock` dependency tiers (`splat64`, `spimdisasm`, `rabbitizer`, `capstone`, `mcp`, `uvicorn`), platform-conditional dependencies, and Python 3.12 requirements.

Sources: [pyproject.toml:1-42](), [README.md:72-108]()

---

