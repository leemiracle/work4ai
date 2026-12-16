<!-- source: DeepWiki mcp.deepwiki.com · repo Wasdubya/x64dbgMCP · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/MCPx64dbg.cpp](src/MCPx64dbg.cpp)
- [src/x64dbg.py](src/x64dbg.py)

</details>



The x64dbgMCP system follows a three-tier architecture designed to bridge the gap between High-Level Language Models (LLMs) and the low-level x64dbg debugger environment. The system translates natural language intent into structured tool calls, which are then dispatched as HTTP requests to a specialized C++ plugin running inside the debugger process.

### System Overview

The architecture consists of three primary layers:
1.  **LLM Client**: An external interface (like Claude Desktop or Cursor) that consumes the Model Context Protocol (MCP) schema.
2.  **Python MCP Server (`x64dbg.py`)**: A middleware layer that translates MCP tool requests into RESTful HTTP calls.
3.  **C++ Plugin (`MCPx64dbg.dll`)**: A native x64dbg plugin that hosts a Winsock HTTP server and executes SDK commands on behalf of the client.

### Component Communication Flow

The following diagram illustrates the lifecycle of a request from a user prompt to the debugger's response.

**Data Flow: Prompt to Debugger Action**
```mermaid
sequenceDiagram
    participant U as "User / LLM"
    participant P as "Python MCP (x64dbg.py)"
    participant C as "C++ Plugin (MCPx64dbg)"
    participant S as "x64dbg SDK"

    U->>P: Tool Call (e.g., GetRegisters)
    P->>P: _invoke_tool_by_name("GetRegisters", args)
    P->>C: HTTP GET /registers
    C->>C: HttpServerThread parses request
    C->>S: Script::Register::Get(REG_IP)
    S-->>C: Register Values (DUINT)
    C-->>P: JSON Response {"rax": "0x...", ...}
    P-->>U: Formatted Tool Result
```
**Sources:** [src/x64dbg.py:119-145](), [src/MCPx64dbg.cpp:207-230](), [src/MCPx64dbg.cpp:77-93]()

---

### The Three Tiers

#### 1. C++ Plugin (MCPx64dbg)
The native component is a standard x64dbg plugin that initializes during the debugger's `pluginit` phase. It spawns a background thread (`HttpServerThread`) using Winsock2 to listen for incoming connections on a configurable port (default `8888`). It acts as the "Source of Truth," interacting directly with the `_scriptapi` headers of the x64dbg SDK to read/write memory, registers, and execution state.

*   **Key File**: `src/MCPx64dbg.cpp`
*   **Key Function**: `HttpServerThread` [src/MCPx64dbg.cpp:207-250]()
*   **For details, see [C++ Plugin (MCPx64dbg)](#2.1)**

#### 2. Python MCP Server (x64dbg.py)
This layer uses the `FastMCP` framework to expose debugger functionality as discoverable "tools" for LLMs. It handles the complexity of data normalization—such as converting hex strings to integers and vice-versa—and provides a resilient communication layer using `requests`. It supports three execution modes: a standard MCP server for Claude Desktop, a standalone CLI for manual testing, and a built-in Claude Agent loop.

*   **Key File**: `src/x64dbg.py`
*   **Key Class**: `FastMCP("x64dbg-mcp")` [src/x64dbg.py:27]()
*   **For details, see [Python MCP Server (x64dbg.py)](#2.2)**

#### 3. LLM Client Integration
The LLM (typically Claude) perceives the debugger as a set of structured functions (e.g., `ReadMemory`, `SetBreakpoint`). The integration is facilitated by a `claude_desktop_config.json` file that points to the Python script.

*   **Configuration**: `claude_desktop_config.json` [README.md:34-45]()

---

### Code Entity Mapping

This diagram maps high-level system concepts to the specific code entities that implement them, bridging the gap between natural language commands and the C++ implementation.

**Architecture Mapping: Logic to Code Entities**
```mermaid
graph TD
    subgraph "Python Layer (x64dbg.py)"
        T1["@mcp.tool() GetRegisters"]
        T2["@mcp.tool() ExecCommand"]
        H1["safe_get() / safe_post()"]
    end

    subgraph "C++ Layer (MCPx64dbg.cpp)"
        R1["/registers (Route)"]
        R2["/cmd (Route)"]
        S1["HttpServerThread"]
        J1["escapeJsonString()"]
    end

    subgraph "x64dbg SDK Space"
        SDK1["Script::Register::Get"]
        SDK2["_plugin_menuaddentry"]
    end

    T1 -->|HTTP GET| R1
    T2 -->|HTTP POST| R2
    R1 --> SDK1
    H1 --> S1
    S1 --> J1
```
**Sources:** [src/x64dbg.py:29-76](), [src/MCPx64dbg.cpp:207-250](), [src/MCPx64dbg.cpp:180-205]()

### Communication Protocol
The system uses a simplified REST-over-HTTP protocol:
| Component | Responsibility | Implementation |
| :--- | :--- | :--- |
| **Transport** | TCP/IP Loopback | `AF_INET`, `INADDR_LOOPBACK` [src/MCPx64dbg.cpp:222-223]() |
| **Format** | JSON | Custom C++ serialization [src/MCPx64dbg.cpp:180-205]() |
| **Methods** | GET / POST | `parseHttpRequest` [src/MCPx64dbg.cpp:266-284]() |
| **Encoding** | URL & UTF-8 | `urlDecode` [src/MCPx64dbg.cpp:148-167]() |

**Sources:** [src/MCPx64dbg.cpp:51-62](), [src/x64dbg.py:10-20]()

---

