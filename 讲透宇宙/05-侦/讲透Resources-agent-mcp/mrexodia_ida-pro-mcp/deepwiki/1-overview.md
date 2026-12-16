<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/ida-pro-mcp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a high-level introduction to `ida-pro-mcp`, a Model Context Protocol (MCP) server designed to enable LLM-assisted reverse engineering ("vibe reversing") in IDA Pro [README.md:1-8](). The system bridges natural language MCP clients (such as Claude, VS Code, and Cursor) with IDA Pro's powerful binary analysis engine, supporting both interactive GUI workflows and headless automation [README.md:14-42](), [README.md:155-163]().

For detailed installation prerequisites and client configuration generation, see [Installation and Setup](#1.1). For instructions on starting the server, security profiles, and interacting with databases, see [Basic Usage Guide](#1.2).

## Purpose and Scope

The `ida-pro-mcp` project exposes IDA Pro's rich API to AI assistants, allowing LLMs to inspect, analyze, and modify binaries securely. Key capabilities include:

- **Analysis & Disassembly**: Decompiling functions, retrieving disassembly listings, querying cross-references, and examining control flow [README.md:114-120]().
- **Database Modification**: Renaming variables and functions, updating data types, applying patches, and adding comments [README.md:116-119]().
- **Triage & Exploration**: Automated surveys of database segments, imports, strings, and functions [README.md:114-120]().
- **Advanced Operations**: Arbitrary Python execution in the IDA context and debugging controls (protected by `@unsafe` security profiles).

The server supports over 30 MCP clients via standard transport layers (stdio and HTTP/SSE) [README.md:14-44](), [README.md:155-163]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Claude["ClaudeDesktop"]
        VSCode["VSCodeCline"]
        Cursor["CursorIDE"]
        OtherClients["OtherClients"]
    end
    
    subgraph "CodeEntitySpace"
        Server["server.py"]
        IdaPlugin["ida_mcp.py"]
        IdalibSupervisor["idalib_supervisor.py"]
        IdalibServer["idalib_server.py"]
    end
    
    Claude -->|"stdio/http"| Server
    VSCode -->|"stdio/http"| Server
    Cursor -->|"stdio/http"| Server
    OtherClients -->|"stdio/http"| Server
    
    Server -->|"dispatch_proxy"| IdaPlugin
    Server -->|"idalib-mcp"| IdalibSupervisor
    IdalibSupervisor -->|"spawns worker"| IdalibServer
```

**Sources**: [README.md:1-44](), [pyproject.toml:42-46]()

## Architecture Overview

The system utilizes two primary architectural patterns to interact with IDA Pro:

1. **Proxy/Plugin Dual-Process Model (Interactive GUI)**: A lightweight proxy server (`src/ida_pro_mcp/server.py`) handles incoming MCP protocol messages over `stdio` and forwards IDA-specific operations via HTTP JSON-RPC to the IDA plugin loader (`src/ida_pro_mcp/ida_mcp.py`) running inside the IDA Pro GUI [README.md:101-105](), [pyproject.toml:42-43]().
2. **Headless Supervisor/Worker Architecture (Automation)**: For automated environments, `idalib-mcp` (`src/ida_pro_mcp/idalib_supervisor.py`) manages headless worker processes (`src/ida_pro_mcp/idalib_server.py`) using `idalib`, enabling concurrent or isolated database sessions without requiring the IDA Pro graphical interface [README.md:46-55](), [pyproject.toml:44-44]().

For detailed architectural breakdowns, see system architecture and core components.

```mermaid
graph TB
    subgraph "InteractiveMode"
        ProxyProc["server.py"]
        PluginProc["ida_mcp.py"]
        ProxyProc -->|"HTTP JSON-RPC"| PluginProc
    end
    
    subgraph "HeadlessMode"
        Supervisor["idalib_supervisor.py"]
        Worker["idalib_server.py"]
        Supervisor -->|"spawns/manages"| Worker
    end
```

**Sources**: [pyproject.toml:42-44]()

## Installation and Client Support

The project provides automated installation routines to configure supported MCP clients and set up the IDA Pro plugin loader [README.md:101-105](). Running `ida-pro-mcp --install` generates the necessary JSON configuration snippets for clients and deploys plugin files [README.md:101-105]().

For step-by-step installation instructions, environment prerequisites, `uv` configuration, and client-specific setup guides, see [Installation and Setup](#1.1).

**Sources**: [README.md:14-108]()

## Basic Usage

Once installed, the server can be launched either as an interactive companion to the IDA Pro GUI or as a headless supervisor managing database sessions [README.md:46-105](). Users interact with the AI assistant through their preferred MCP client, issuing natural language commands that translate into batch-first API calls against the active IDA database [README.md:14-42](), [README.md:114-125]().

For details on starting the server, selecting security profiles, opening IDBs, and working with tool invocation, see [Basic Usage Guide](#1.2).

**Sources**: [README.md:14-125](), [pyproject.toml:42-46]()

---

