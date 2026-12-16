<!-- source: DeepWiki mcp.deepwiki.com · repo whoisqwerz/pocket_disasm · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_disasm/__init__.py](pocket_disasm/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



Pocket Disasm is a lightweight, agent-first control layer designed for headless binary analysis via the IDA Pro MCP toolset [README.md:5-10]. It exposes a single unified HTTP-based Model Context Protocol (MCP) endpoint (`/mcp`) that multiplexes requests across multiple isolated IDALib worker processes [README.md:25-27, 78-82]. By wrapping IDALib and a pinned revision of `mrexodia/ida-pro-mcp`, Pocket Disasm enables coding agents to concurrently open, analyze, switch, save, and close multiple binaries without launching interactive GUI windows for each file [README.md:25-33, 65].

The system architecture bridges client-facing MCP tools (`idb_open`, `idb_select`, `decompile`, etc.) to dedicated background workers, isolating process memory spaces and managing analysis lifecycles [README.md:124-147].

```mermaid
flowchart TD
    Client[""Coding Agent / MCP Client""] -->|"HTTP POST /mcp"| Router[""UnifiedMcpRouter<br/>pocket_disasm.router""]
    Router -->|"Session Binding"| Supervisor[""MultiSessionSupervisor<br/>pocket_disasm.supervisor""]
    Supervisor -->|"Spawns Process"| Worker1[""BackendProcess (IDALib)<br/>Binary A""]
    Supervisor -->|"Spawns Process"| Worker2[""BackendProcess (IDALib)<br/>Binary B""]

    subgraph CodeSpace ["Code Entity Space"]
        Router
        Supervisor
        Worker1
        Worker2
    end
```
**Sources:** `README.md:25-33`, `pyproject.toml:13-18`

---

## Code Entity Mapping & System Topology

To bridge natural language concepts to the codebase, the following diagram maps high-level system components to their corresponding Python package modules, entry points, and configuration files defined in `pyproject.toml` and the package structure.

```mermaid
flowchart LR
    CLI[""pocket (CLI Entrypoint)<br/>pocket_disasm.cli""] --> App[""TUI Control Center<br/>pocket_disasm.tui""]
    CLI --> Daemon[""Background Daemon<br/>pocket_disasm.daemon""]
    Daemon --> Supervisor[""MultiSessionSupervisor<br/>pocket_disasm.supervisor""]
    Supervisor --> Worker[""BackendProcess<br/>pocket_disasm.backend""]
    Pkg[""Project Configuration<br/>pyproject.toml""] -.-> CLI

    subgraph PkgScope ["pyproject.toml"]
        Pkg
    end

    subgraph RuntimeScope ["pocket_disasm Package"]
        CLI
        App
        Daemon
        Supervisor
        Worker
    end
```
**Sources:** `pyproject.toml:20-22`, `pocket_disasm/__init__.py:1-4`, `README.md:111-122`

---

## 1.1. Getting Started & Installation

Pocket Disasm provides automated provisioning via PowerShell installation scripts (`install.cmd` and `install.ps1`) that establish an isolated Python virtual environment under `%LOCALAPPDATA%\PocketDisasm`, install pinned dependencies, register executable shims (`pocket` and `pocket-disasm`), and update the user `PATH` [README.md:39-56]. Post-installation diagnostics and doctor checks validate the local Python runtime, IDA directory structure, and `idalib.dll` accessibility.

For detailed instructions on installation scripts, virtual environment provisioning, doctor diagnostics, uninstall/repair workflows, and IDA path configuration, see [Getting Started & Installation](#1.1).

**Sources:** `README.md:39-56`, `pyproject.toml:13-18`

---

## 1.2. Packaging & Project Configuration

The project metadata, dependencies, build system requirements, and console scripts are defined in `pyproject.toml` [pyproject.toml:1-29]. Pocket Disasm pins critical upstream dependencies including a specific commit archive of `ida-pro-mcp` and `idapro==0.0.7`, alongside Textual and Rich for the terminal control center [pyproject.toml:13-18]. Entry points map the `pocket` and `pocket-disasm` commands to `pocket_disasm.cli:main` [pyproject.toml:20-22]. Package assets such as ASCII art templates are bundled via package data configurations [pyproject.toml:27-28].

For complete details on project metadata, pinned package versions, script entrypoints, packaging assets, and repository conventions (`.gitattributes`, `.gitignore`, `LICENSE`), see [Packaging & Project Configuration](#1.2).

**Sources:** `pyproject.toml:1-29`, `pocket_disasm/__init__.py:1-4`

---

