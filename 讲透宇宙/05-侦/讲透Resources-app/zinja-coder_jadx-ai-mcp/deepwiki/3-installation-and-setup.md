<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/jadx-ai-mcp · page 3 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.md](docs/examples.md)
- [docs/installation.md](docs/installation.md)
- [docs/license.md](docs/license.md)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This document provides comprehensive instructions for installing and configuring the JADX-AI-MCP system. The system enhances the JADX decompiler with AI-powered analysis capabilities through the Model Context Protocol (MCP).

For details on the underlying architecture, see [System Architecture](#2).

## System Components Overview

The JADX-AI-MCP system consists of a Java-based plugin for JADX and a Python-based MCP server. These components communicate over HTTP to bridge the decompiler with an LLM client.

### Natural Language to Code Mapping
The following diagram illustrates how user-facing installation concepts map to specific code entities and configurations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Install Plugin'"] 
        B["'Configure MCP Server'"]
        C["'Connect LLM'"]
    end

    subgraph "Code Entity Space"
        A1["JadxAIMCPPlugin.java"]
        A2["HttpServer.java"]
        B1["jadx_mcp_server.py"]
        B2["FastMCP Instance"]
        C1["claude_desktop_config.json"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
```
Sources: [src/main/java/com/github/zinjacoder/jadx_ai_mcp/JadxAIMCPPlugin.java:1-30](), [src/main/java/com/github/zinjacoder/jadx_ai_mcp/server/HttpServer.java:1-20](), [docs/installation.md:136-149]()

## Prerequisites

Ensure your environment meets these requirements before proceeding:

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| **Java**    | 11+             | Required for JADX and the Java plugin [docs/installation.md:10]() |
| **Python**  | 3.10+           | Required for the MCP Python server [docs/installation.md:11]() |
| **JADX**    | 1.5.1+ (r2333+) | Base decompiler [docs/installation.md:12]() |
| **uv**      | Latest          | Recommended Python package manager [docs/installation.md:82]() |

Sources: [docs/installation.md:7-12](), [docs/installation.md:80-90]()

## Installation Workflow

The setup process involves two primary stages: installing the JADX plugin and configuring the MCP server to talk to your LLM client (e.g., Claude Desktop).

```mermaid
sequenceDiagram
    participant User
    participant JADX as "JADX GUI"
    participant MCPS as "JADX MCP Server"
    participant LLM as "LLM Client (Claude)"

    Note over User, LLM: 1. Plugin Setup
    User->>JADX: Install jadx-ai-mcp.jar
    JADX->>JADX: Start HttpServer (Port 8650)

    Note over User, LLM: 2. Server Setup
    User->>MCPS: Install dependencies (uv)
    User->>LLM: Update config with server path

    Note over User, LLM: 3. Verification
    LLM->>MCPS: Initialize via stdio/HTTP
    MCPS->>JADX: Health Check (GET /)
```
Sources: [docs/installation.md:224-229](), [docs/installation.md:136-149]()

### 1. Plugin Installation
The plugin exposes JADX's internal state via a REST API. You can install it via the JADX command line, the GUI plugin manager, or by building from source.

*   **One-Line Install:** `jadx plugins --install "github:zinja-coder:jadx-ai-mcp"` [docs/installation.md:34]()
*   **Manual Install:** Download the `.jar` and use **Plugins → Install Plugin** in JADX GUI [docs/installation.md:47-48]().

For detailed steps, see [Plugin Installation](#3.1).

### 2. MCP Server Setup
The Python server (`jadx_mcp_server.py`) acts as the bridge. It translates MCP tool calls from the LLM into HTTP requests for the JADX plugin.

*   **Dependency Management:** It is highly recommended to use the `uv` package manager for a fast and isolated setup [docs/installation.md:82-90]().
*   **Running the Server:** The server can run in `stdio` mode (default for local LLM clients) or `--http` mode for remote access [docs/installation.md:233-245]().

For detailed configuration (including `uv` setup and CLI flags), see [Server Setup](#3.2).

### 3. LLM Client Configuration
To use the tools, you must register the MCP server with an LLM client.

*   **Claude Desktop:** Requires editing `claude_desktop_config.json` to point to your `uv` executable and the `jadx_mcp_server.py` script [docs/installation.md:136-149]().
*   **Other Clients:** Supports Cherry Studio and LM Studio via similar configuration patterns [docs/installation.md:180-214]().

## Network Configuration Reference

The system utilizes two distinct communication channels. Understanding these is critical for remote or containerized setups.

| Connection | Protocol | Default Port | Controlled By |
|------------|----------|--------------|---------------|
| **LLM ↔ MCP Server** | stdio or HTTP | `8651` | `--port` [docs/installation.md:235]() |
| **MCP Server ↔ JADX** | HTTP | `8650` | `--jadx-port` [docs/installation.md:237]() |

### Remote Access
If JADX is running on a different machine than the MCP server, use the `--jadx-host` flag [docs/installation.md:276](). If the MCP server needs to be accessible over the network, use `--host 0.0.0.0` [docs/installation.md:257]().

> [!DANGER]
> Binding to `0.0.0.0` exposes the server without authentication. Ensure you are on a trusted network [docs/installation.md:263-268]().

Sources: [docs/installation.md:219-238](), [docs/installation.md:253-268]()

---

