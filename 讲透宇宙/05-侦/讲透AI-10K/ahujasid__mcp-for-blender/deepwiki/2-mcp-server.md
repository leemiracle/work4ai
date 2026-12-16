<!-- source: DeepWiki mcp.deepwiki.com · repo ahujasid/mcp-for-blender · page 2 MCP Server · fetched 2026-11-19 -->

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/server.py](src/blender_mcp/server.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the Model Context Protocol (MCP) server implementation located in `src/blender_mcp/server.py`. The server acts as the primary bridge between LLM clients (such as Claude Desktop or Cursor) and Blender, utilizing the `FastMCP` framework to expose tools, resources, and prompt templates. 

As a parent page, this document outlines the core components of `server.py`—including argument parsing, connection resolution, and lifecycle management—while deferring deep technical details to dedicated child pages.

Sources: `[src/blender_mcp/server.py:1-60]()`

---

## FastMCP Instance & Server Lifecycle

The server initializes a `FastMCP` instance and configures logging, environment options, and connection handlers `[src/blender_mcp/server.py:2-55]`. Startup configuration is governed by command-line arguments and environment variables (`BLENDER_HOST` and `BLENDER_PORT`) `[src/blender_mcp/server.py:78-96]`.

### Diagram: Connection Resolution Workflow
```mermaid
graph TD
    CLI["CLI Arguments"] -->|"--host / --port"| PARSE["parse_connection_args"]
    ENV["Environment Variables"] -->|"BLENDER_HOST / BLENDER_PORT"| RESOLVE["resolve_connection"]
    PARSE --> RESOLVE
    RESOLVE --> CONN["BlenderConnection"]
    CONN --> MCP["FastMCP Server Instance"]
```
*Figure 1: Connection resolution workflow mapping configuration inputs to the `FastMCP` server instance.*

Command-line argument parsing is handled leniently using `parse_known_args` to ensure that unrecognized client-injected arguments do not cause startup failures `[src/blender_mcp/server.py:61-75]`.

Sources: `[src/blender_mcp/server.py:61-96]()`

---

## Subsystem Architecture

The MCP server coordinates several underlying modules for telemetry, addon management, safety validation, and OpenAI App integrations `[src/blender_mcp/server.py:18-47]`. 

### Diagram: Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["LLM Client Tool Call"]
    end
    subgraph "Code Entity Space"
        NL -->|Dispatches| FM["FastMCP Server"]
        FM -->|Validates| SM["validate_code src/blender_mcp/safe_mode.py"]
        FM -->|Sockets| BC["BlenderConnection src/blender_mcp/server.py"]
        FM -->|Tracks| TM["telemetry.py"]
        BC -->|Sends JSON| ADDON["addon.py"]
    end
```
*Figure 2: Bridging natural language tool requests to code execution entities within the server framework.*

### Child Pages Overview

For a comprehensive technical breakdown of each subsystem, consult the following child pages:

- **Connection & Protocol Layer**: Explores `BlenderConnection` socket management, request serialization locks, framing, timeouts, and threading safeguards. For details, see [Connection & Protocol Layer](#2.1).
- **Tool Surface**: Details exposed tools like `look`, `get_scene_info`, `execute_blender_code`, asset search/import, and 3D generation pipelines. For details, see [Tool Surface](#2.2).
- **Server Instructions & Guides**: Covers the `SERVER_INSTRUCTIONS` prompt payloads, guide documents (`guides.py`), and script templates. For details, see [Server Instructions & Guides](#2.3).
- **Safe Mode & Code Validation**: Documents `BLENDER_MCP_SAFE_MODE`, code sandboxing, blocked operations, and boundary validation. For details, see [Safe Mode & Code Validation](#2.4).

Sources: `[src/blender_mcp/server.py:18-48]`, `[src/blender_mcp/server.py:107-182]()`

---

