<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/GhidraMCP · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to GhidraMCP, explaining its purpose as a Model Context Protocol (MCP) server that exposes Ghidra reverse-engineering capabilities to Large Language Models (LLMs) and AI agents. It summarizes the core operating modes, repository layout, and links to detailed child pages for setup and configuration.

For installation prerequisites and setup, see [Installation and Setup](#1.1). For Ghidra plugin installation, see [Plugin Installation in Ghidra](#1.2). For MCP client configuration, see [MCP Client Configuration](#1.3).

**Sources:** [README.md:11-12]()

## What is GhidraMCP

GhidraMCP is an MCP server implementation that enables LLMs and AI agents to autonomously perform reverse engineering tasks within Ghidra `[README.md:11-12]()`. The system bridges MCP-compatible clients with Ghidra's deep analysis engine, exposing core functionalities like decompilation, disassembly, symbol renaming, and cross-reference analysis `[README.md:17-23]`.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["LLM / AI Agent"]
        Client["MCP Client<br/>(Claude, Cline, VS Code)"]
    end

    subgraph ProtocolSpace["Transport Layer"]
        Transport["stdio / streamable-http"]
    end

    subgraph CodeEntitySpace["GhidraMCP Backend"]
        PythonServer["src/ghidra_mcp/server.py<br/>FastMCP Server"]
        JavaPlugin["extension/src/main/java/ghidra/ghidramcp/GhidraMCPPlugin.java<br/>BackendHttpServer"]
        GhidraCore["Ghidra 12.1.4 API<br/>DecompInterface / SymbolTable"]
    end

    Client -->|"MCP Requests"| Transport
    Transport -->|"JSON-RPC / HTTP"| PythonServer
    PythonServer -->|"HTTP / PyGhidra"| JavaPlugin
    JavaPlugin -->|"Java API Calls"| GhidraCore
```

**Diagram: GhidraMCP System Architecture Bridge**

**Sources:** [README.md:11-23](), [README.md:53-78]()

## Operating Modes

GhidraMCP supports two primary operating modes to fit different reverse engineering workflows:

1. **GUI Plugin Mode (HTTP)**: The Java plugin (`GhidraMCPPlugin.java`) runs inside a live interactive Ghidra GUI instance, exposing an embedded HTTP server (`BackendHttpServer.java`) on port 8080. The Python MCP server (`src/ghidra_mcp/server.py`) talks to this HTTP server to query and mutate the active program `[README.md:33-40]`, `[README.md:53-69]`.
2. **Headless Mode (PyGhidra)**: GhidraMCP can import, analyze, and manipulate binaries entirely headlessly using `PyGhidra` (`headless.py`), without requiring a running Ghidra GUI. This mode boots Ghidra in-process via Python 3.10–3.13 and loads the extension JAR `[README.md:107-115]`.

**Sources:** [README.md:33-40](), [README.md:107-115]()

## Repository Layout

The codebase is organized into three primary directories:

| Directory | Role & Contents |
|-----------|-----------------|
| `extension/` | Java source code for the Ghidra plugin, Gradle build scripts (`build.gradle`), and HTTP server components `[README.md:116-121]()`. |
| `src/ghidra_mcp/` | Python package implementing the FastMCP server (`server.py`), CLI (`__main__.py`), backend client (`client.py`), and headless runner (`headless.py`). |
| `tests/` | Pytest suite containing unit tests, integration tests, and sample binary fixtures. |

**Sources:** [README.md:116-128]()

## Child Pages

For comprehensive details on specific topics, refer to the following child pages:
- [Installation and Setup](#1.1) — Guide users through installing the Ghidra extension and the `ghidra-mcp` Python package (`uvx`/`pip`), system prerequisites (Ghidra 12.1.4, Java 21, Python 3.10–3.13), and verification steps.
- [Plugin Installation in Ghidra](#1.2) — Step-by-step instructions for installing and enabling the GhidraMCP extension in Ghidra (`File` > `Install Extensions`, `Configure` > `Developer`) and configuring the HTTP server port.
- [MCP Client Configuration](#1.3) — Configure MCP clients (VS Code, Claude Code/Desktop, Cline, 5ire) for `stdio` and `streamable-http` transports.

**Sources:** [README.md:24-115]()

---

