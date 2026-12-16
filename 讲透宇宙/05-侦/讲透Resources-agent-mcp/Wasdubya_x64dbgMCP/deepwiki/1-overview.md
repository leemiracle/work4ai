<!-- source: DeepWiki mcp.deepwiki.com · repo Wasdubya/x64dbgMCP · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)

</details>



The **x64dbgMCP** project provides a bridge between Large Language Models (LLMs) and the **x64dbg** debugger. By implementing the Model Context Protocol (MCP), it allows agents like Claude or Cursor to directly inspect registers, manipulate memory, set breakpoints, and control execution flow through natural language prompts.

## Purpose and Scope

The primary goal of x64dbgMCP is to automate complex reverse engineering and debugging tasks. Instead of manually navigating through disassembly, a researcher can ask an LLM to "Find the PEB" or "Trace the decryption loop," and the agent will invoke the necessary debugger tools to provide the answer.

- **40+ Debugger Tools**: Exposure of nearly the entire x64dbg SDK functionality to the LLM [README.md:18-18]().
- **Cross-Architecture**: Native support for both `x64dbg` (64-bit) and `x32dbg` (32-bit) [README.md:19-19]().
- **Multi-Client**: Compatible with Claude Desktop, Cursor, or direct command-line interaction [README.md:15-15]().

## Three-Tier Architecture

The system operates through a three-tier communication stack that translates high-level LLM tool calls into low-level debugger commands.

### Logical Component Flow
This diagram illustrates how a natural language request moves from the user's interface into the debugger's engine.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        LLM["LLM (Claude/Cursor)"]
    end

    subgraph "Python MCP Server (x64dbg.py)"
        FastMCP["FastMCP Instance"]
        Tools["@mcp.tool() Definitions"]
        HttpClient["safe_get / safe_post"]
    end

    subgraph "C++ Plugin (MCPx64dbg)"
        HttpServer["Winsock HTTP Server Thread"]
        ReqHandler["handle_request()"]
        SDK["x64dbg SDK Calls"]
    end

    User --> LLM
    LLM -- "MCP Tool Call" --> FastMCP
    FastMCP --> Tools
    Tools --> HttpClient
    HttpClient -- "HTTP/JSON (Port 8000)" --> HttpServer
    HttpServer --> ReqHandler
    ReqHandler --> SDK
    SDK -- "Internal API" --> X64["x64dbg Engine"]
```
**Sources:** [README.md:30-45](), [src/x64dbg.py:1-50](), [src/MCPx64dbg.cpp:1-100]()

### Technical Entity Mapping
This diagram maps the specific code entities responsible for bridging the protocol gap between the Python MCP layer and the C++ Debugger layer.

```mermaid
graph LR
    subgraph "Python Entity Space (x64dbg.py)"
        PY_TOOL["@mcp.tool: read_registers"]
        PY_REQ["requests.get('http://localhost:8000/registers')"]
    end

    subgraph "C++ Entity Space (MCPx64dbg.cpp)"
        CPP_ROUTE["if (path == '/registers')"]
        CPP_SDK["DbgGetRegDump(&regDump)"]
        CPP_JSON["nlohmann::json response"]
    end

    PY_TOOL --> PY_REQ
    PY_REQ -- "JSON over TCP" --> CPP_ROUTE
    CPP_ROUTE --> CPP_SDK
    CPP_SDK --> CPP_JSON
    CPP_JSON -- "HTTP Response" --> PY_REQ
```
**Sources:** [src/x64dbg.py:120-140](), [src/MCPx64dbg.cpp:450-500]()

## Component Overview

### 1. The C++ Plugin (`MCPx64dbg`)
The plugin is the "server" residing inside the x64dbg process. It initializes a background thread using Winsock to listen for HTTP requests on port 8000. It acts as a translation layer, converting incoming JSON requests into direct calls to the x64dbg SDK.
*   For details, see [C++ Plugin (MCPx64dbg)](#2.1).

### 2. The Python MCP Server (`x64dbg.py`)
This script acts as the intermediary. It uses the `FastMCP` framework to expose debugger functions as tools that an LLM can understand. It handles data normalization, ensuring that the complex structures returned by the C++ plugin are formatted into clean text or JSON for the LLM.
*   For details, see [Python MCP Server (x64dbg.py)](#2.2).

### 3. The LLM Client
The client (such as Claude Desktop) runs the Python script as a subprocess. It uses the tool definitions provided by the Python layer to decide which debugger actions to take based on the user's prompt.
*   For details, see [Getting Started](#1.1).

## Navigation

To begin using or developing for x64dbgMCP, please refer to the following pages:

*   **[Getting Started](#1.1)**: Step-by-step guide to installing the `.dp64`/`.dp32` plugins and configuring your `claude_desktop_config.json`.
*   **[Usage Examples and Workflows](#1.2)**: Examples of how to prompt the LLM for register inspection, memory searching, and complex tasks like finding the Process Environment Block (PEB).
*   **[Architecture](#2)**: Deep dive into the internal communication protocols and API endpoints.

**Sources:** [README.md:24-51](), [README.md:67-85]()

---

