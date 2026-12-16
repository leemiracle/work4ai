# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **x64dbgMCP** system bridges the gap between Large Language Models (LLMs) and the x64dbg debugger environment. This page provides a technical walkthrough for setting up the three-tier architecture: the C++ plugin (server), the Python MCP bridge, and the LLM client (Claude Desktop).

## 1. Overview of the Setup Process

The installation requires configuring three distinct layers to enable communication between the LLM and the debugger:
1.  **C++ Plugin (MCPx64dbg)**: An embedded HTTP server running inside x64dbg.
2.  **Python MCP Server (`x64dbg.py`)**: A Model Context Protocol (MCP) implementation that translates LLM tool calls into HTTP requests for the plugin.
3.  **LLM Client**: A frontend (like Claude Desktop) that consumes the MCP tools.

| Component | Role | Communication |
| :--- | :--- | :--- |
| **x64dbg + Plugin** | Target Environment | Listens on `localhost:31337` |
| **Python Script** | Protocol Translator | MCP (JSON-RPC) $\leftrightarrow$ HTTP/JSON |
| **Claude Desktop** | User Interface | Spawns Python process via `stdio` |

**Sources:** [README.md:15-20](), [README.md:34-45]()

---

## 2. Installing the C++ Plugin

The C++ plugin acts as the "Southbound" interface, exposing x64dbg SDK functions via a RESTful API.

### Step 2.1: Binary Selection
Depending on the architecture of the application you are debugging, you must use the corresponding plugin version:
*   **x64dbg (64-bit)**: Requires `MCPx64dbg.dp64`.
*   **x32dbg (32-bit)**: Requires `MCPx64dbg.dp32`.

### Step 2.2: Deployment
1.  Locate your x64dbg installation directory.
2.  Navigate to the plugins folder: `[x64dbg_dir]\release\x64\plugins\` (for 64-bit) or `[x64dbg_dir]\release\x32\plugins\` (for 32-bit).
3.  Copy the `.dp64` or `.dp32` file into the respective directory.

**Sources:** [README.md:26-28]()

---

## 3. Configuring the Python MCP Server

The Python layer (`x64dbg.py`) implements the Model Context Protocol. It requires a Python 3.10+ environment and specific dependencies to communicate with the C++ plugin.

### Step 3.1: Dependencies
Install the required libraries via pip:
```bash
pip install mcp requests
```

### Step 3.2: Configuration (Claude Desktop)
To integrate with Claude Desktop, you must modify the `claude_desktop_config.json` file (typically found in `%APPDATA%\Claude\`).

```json
{
  "mcpServers": {
    "x64dbg": {
      "command": "C:\\Path\\To\\Python.exe",
      "args": [
        "C:\\Path\\To\\x64dbg.py"
      ]
    }
  }
}
```

**Sources:** [README.md:30-45]()

---

## 4. Verification and First Session

Once configured, follow these steps to verify the connection and start your first automated debugging session.

### Step 4.1: Verify Plugin Load
1.  Launch **x64dbg**.
2.  Press `ALT+L` to open the **Log** tab.
3.  Look for initialization logs from `MCPx64dbg`. The plugin initializes a Winsock server on port `31337`.

### Step 4.2: First Debugging Session
To ensure the LLM has full control, it is recommended to provide the absolute path of the target binary in your first prompt. This allows the agent to use the `CMDEXEC` tool to initialize the process if it's not already running.

**Recommended Initial Prompt:**
> "I am debugging `C:\Path\To\Target.exe`. Please get the module base address and show me the current RAX and RIP registers."

### System Data Flow Diagram
The following diagram illustrates the initialization and execution flow from the LLM to the x64dbg SDK.

**Title: x64dbgMCP Initialization and Execution Flow**
```mermaid
sequenceDiagram
    participant C as Claude Desktop
    participant P as x64dbg.py (MCP Server)
    participant PL as MCPx64dbg.dp64 (C++ Plugin)
    participant SDK as x64dbg SDK

    Note over C, SDK: System Initialization
    C->>P: Spawn process (stdio)
    PL->>SDK: _plugin_registercommand (ALT+L Logs)
    PL->>PL: Start HTTP Server (Port 31337)

    Note over C, SDK: First Tool Call (e.g., Get Registers)
    C->>P: JSON-RPC: Call "get_registers"
    P->>P: _invoke_tool_by_name("get_registers")
    P->>PL: HTTP GET /registers
    PL->>SDK: DbgGetRegDump()
    SDK-->>PL: REGSTAT Structure
    PL-->>P: JSON Response { "rax": "...", ... }
    P-->>C: MCP Tool Result
```
**Sources:** [README.md:47-50](), [README.md:82-84]()

---

## 5. Troubleshooting the Connection

If the LLM reports it cannot connect to the debugger, check the following:

| Symptom | Probable Cause | Verification |
| :--- | :--- | :--- |
| **Plugin not in Log (ALT+L)** | Wrong directory or architecture mismatch. | Ensure `.dp64` is in `x64\plugins`. |
| **Python Connection Error** | Plugin HTTP server failed to bind. | Check if port `31337` is occupied (`netstat -ano`). |
| **Claude "Server Not Found"** | Path error in `claude_desktop_config.json`. | Verify absolute paths to `python.exe` and `x64dbg.py`. |

### Natural Language to Code Entity Mapping
This diagram bridges user-facing concepts to the internal code structures.

**Title: Mapping User Concepts to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Get Registers' Prompt"]
        B["'Find Pattern' Prompt"]
        C["'Check Memory' Prompt"]
    end

    subgraph "Python MCP Space (x64dbg.py)"
        A1["@mcp.tool() get_registers"]
        B1["@mcp.tool() find_pattern"]
        C1["@mcp.tool() read_memory"]
        D1["safe_get() / safe_post()"]
    end

    subgraph "C++ Plugin Space (MCPx64dbg.cpp)"
        A2["/registers endpoint"]
        B2["/pattern/find endpoint"]
        C2["/memory/read endpoint"]
        D2["handle_request() function"]
    end

    A --> A1
    B --> B1
    C --> C1
    A1 --> D1
    B1 --> D1
    C1 --> D1
    D1 -- "HTTP/JSON" --> D2
    D2 --> A2
    D2 --> B2
    D2 --> C2
```
**Sources:** [README.md:18-20](), [README.md:70-78]()

---

# Page: Usage Examples and Workflows

# Usage Examples and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/x64dbg.py](src/x64dbg.py)

</details>



This page provides practical usage patterns for the x64dbgMCP system. It demonstrates how to leverage the three-tier architecture—comprising the LLM client, the Python MCP server, and the C++ HTTP plugin—to perform common debugging tasks through natural language or automated scripts.

## Core Interaction Flow

The interaction typically begins with a user prompt or an agentic goal. The Python MCP server (`x64dbg.py`) translates these intents into HTTP requests directed at the embedded Winsock server within the C++ plugin (`MCPx64dbg.cpp`).

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level debugging intents map to specific code entities within the MCP server and the underlying x64dbg SDK.

**Intent to Tool Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'What is RAX?'"]
        B["'Find this pattern...'"]
        C["'Where is the PEB?'"]
    end

    subgraph "Code Entity Space (x64dbg.py)"
        A1["GetRegs()"]
        B1["FindPattern()"]
        C1["GetPEBAddress()"]
        D1["ExecCommand()"]
    end

    subgraph "x64dbg SDK / Plugin Space"
        A2["DbgGetRegDump"]
        B2["DbgMemFind"]
        C2["DbgEval('peb()')"]
        D2["DbgCmdExec"]
    end

    A --> A1
    B --> B1
    C --> C1
    
    A1 -- "GET /regs" --> A2
    B1 -- "GET /memfind" --> B2
    C1 -- "GET /peb" --> C2
    D1 -- "POST /cmd" --> D2
```
Sources: [src/x64dbg.py:174-192](), [src/x64dbg.py:20-27]()

---

## Common Debugging Workflows

### 1. Register Inspection and State Verification
When an LLM needs to understand the current CPU state, it invokes `GetRegs`. This is often the first step after a breakpoint is hit to determine the flow of execution.

*   **Prompt:** "What's the current value of RAX and RIP registers?" [README.md:70-73]()
*   **Mechanism:** The MCP server calls the `/regs` endpoint, which uses the `REGDUMP` structure from the x64dbg SDK to return all general-purpose registers [src/x64dbg.py:29-51]().

### 2. Pattern Searching in Memory
Searching for specific byte sequences (e.g., function prologues or signature-based hooks) is handled by the `FindPattern` tool.

*   **Prompt:** "Find the pattern '48 8B 05' in the current module" [README.md:75-78]()
*   **Implementation:** The Python function `FindPattern` takes a hex string and an optional range. It communicates with the C++ plugin's memory searching logic, which wraps `DbgMemFind`.

### 3. Module Discovery and Base Alignment
Because x64dbg will not respond to addresses outside of valid memory ranges, LLMs are instructed to use `GetModuleBase` to align their queries.

*   **Workflow:**
    1.  Query `GetModuleBase` for the main EXE.
    2.  Use the returned base address to calculate offsets for disassembly or memory reads.
*   **Tip:** "GetModuleBase is the best place to start for models so it will query for the right addresses." [README.md:84-84]()

### 4. Binary Initialization via CMDEXEC
If the LLM does not have context of the executable path, it cannot restart the process if it crashes. Users should provide the full path to allow the agent to use `ExecCommand` (which maps to `CMDEXEC` in the plugin).

*   **Command:** `init C:\Path\to\EXE` [README.md:83-83]()
*   **Function:** `ExecCommand(cmd="init ...")` [src/x64dbg.py:174-178]()

---

## Real-World Case Study: Finding the PEB

A documented session involves finding the Process Environment Block (PEB) address using the `Cursor.Opus4.5` model. This workflow demonstrates the iterative nature of MCP-based debugging.

**PEB Discovery Data Flow**
```mermaid
sequenceDiagram
    participant LLM as "Claude/Cursor Agent"
    participant MCP as "x64dbg.py (MCP Server)"
    participant Plugin as "MCPx64dbg.cpp (C++)"
    participant x64 as "x64dbg Engine"

    LLM->>MCP: Call GetPEBAddress()
    MCP->>Plugin: HTTP GET /peb
    Plugin->>x64: DbgEval("peb()")
    x64-->>Plugin: 0x0000007FF7...
    Plugin-->>MCP: JSON { "address": "..." }
    MCP-->>LLM: Return PEB Address
    
    Note over LLM, x64: Agent now explores PEB structure
    
    LLM->>MCP: Call ReadMemory(address, size)
    MCP->>Plugin: HTTP GET /memread?addr=...
    Plugin->>x64: DbgMemRead(...)
    x64-->>Plugin: Byte Array
    Plugin-->>MCP: JSON hex string
    MCP-->>LLM: Return Memory Data
```
Sources: [README.md:79-79](), [src/x64dbg.py:53-77]()

### Execution Steps in the PEB Session:
1.  **Initial Query:** The agent asks for the PEB address to locate loaded modules or process parameters.
2.  **Tool Invocation:** The agent selects the specialized `GetPEBAddress` tool rather than a generic memory read.
3.  **Validation:** The agent uses `GetModuleBase` to ensure the PEB is within expected system memory ranges.
4.  **Parsing:** Upon receiving the address, the agent may call `ReadMemory` to inspect the `PPEB_LDR_DATA` structure.

---

## Advanced Command Execution

The `ExecCommand` tool is a "catch-all" that allows the LLM to use the full x64dbg command language. It is particularly useful for commands that populate the "References" view.

| Parameter | Role | Default |
| :--- | :--- | :--- |
| `cmd` | The raw x64dbg command (e.g., `findallmem 0x400000, "CC"`) | N/A |
| `offset` | Pagination for large result sets in the Reference View | 0 |
| `limit` | Max rows to return to prevent LLM context overflow | 100 |

**Implementation Detail:** `ExecCommand` in `x64dbg.py` handles comma-separation for command arguments but preserves the command string integrity before passing it to the C++ `safe_post` helper [src/x64dbg.py:174-192]().

Sources: [src/x64dbg.py:174-192](), [README.md:83-84]()

---

# Page: Architecture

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

# Page: C++ Plugin (MCPx64dbg)

# C++ Plugin (MCPx64dbg)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MCPx64dbg.cpp](src/MCPx64dbg.cpp)

</details>



The C++ component of x64dbgMCP is a native plugin (`.dp64` or `.dp32`) that embeds a high-performance HTTP server directly into the x64dbg process. It serves as the bridge between external automation scripts (like the Python MCP server) and the x64dbg SDK, providing a RESTful JSON API for debugger control and introspection.

## Plugin Lifecycle

The plugin follows the standard x64dbg plugin architecture, utilizing the exported `pluginit`, `plugsetup`, and `plugstop` functions to manage its lifecycle.

*   **Initialization**: During `pluginit`, the plugin registers its internal commands and spawns a dedicated background thread for the Winsock HTTP server [src/MCPx64dbg.cpp:77-93]().
*   **Teardown**: Upon `plugstop`, the plugin signals the HTTP server thread to exit, closes the server socket, and cleans up Winsock resources [src/MCPx64dbg.cpp:95-99]().

### Initialization Sequence
The following diagram illustrates the startup sequence when x64dbg loads the plugin.

**Diagram: Plugin Startup Sequence**
```mermaid
sequenceDiagram
    participant X as x64dbg Core
    participant P as MCPx64dbg (Plugin)
    participant T as HttpServerThread
    
    X->>P: pluginit(PLUG_INITSTRUCT)
    P->>P: registerCommands()
    P->>P: startHttpServer()
    P->>T: CreateThread(HttpServerThread)
    T->>T: WSAStartup()
    T->>T: socket() / bind() / listen()
    P-->>X: return true
    T->>T: accept() Loop
```
Sources: [src/MCPx64dbg.cpp:77-93](), [src/MCPx64dbg.cpp:117-130](), [src/MCPx64dbg.cpp:207-235]()

## HTTP Server Architecture

The plugin implements a lightweight, synchronous HTTP/1.1 server using the Windows Sockets (Winsock) API. It is designed for low-latency communication on the local loopback interface.

*   **Thread Model**: The server runs in a single dedicated thread (`HttpServerThread`) to avoid blocking the x64dbg GUI or debugger event loop [src/MCPx64dbg.cpp:207-235]().
*   **Request Pipeline**:
    1.  **Read**: Raw bytes are read from the client socket into a buffer [src/MCPx64dbg.cpp:322-348]().
    2.  **Parse**: `parseHttpRequest` extracts the HTTP method, path, and query string [src/MCPx64dbg.cpp:350-384]().
    3.  **Route**: The path is matched against a series of `if/else` blocks to identify the requested action [src/MCPx64dbg.cpp:394-1110]().
    4.  **Execute**: The plugin calls the corresponding `Script::` or `_plugin_` API from the x64dbg SDK.
    5.  **Serialize**: Results are manually formatted into JSON strings using helper functions like `escapeJsonString` [src/MCPx64dbg.cpp:180-205]().
    6.  **Respond**: A standard HTTP response (200 OK or error) is sent back to the client [src/MCPx64dbg.cpp:295-320]().

**Diagram: Request Parsing Pipeline**
```mermaid
graph TD
    subgraph "Winsock Layer"
        "HttpServerThread" -->|"accept()"| "clientSocket"
        "clientSocket" -->|"readHttpRequest()"| "RawRequestString"
    end

    subgraph "Parsing & Routing"
        "RawRequestString" -->|"parseHttpRequest()"| "Method/Path/Query"
        "Method/Path/Query" -->|"parseQueryParams()"| "ParamMap"
        "ParamMap" --> "RouteDispatcher"
    end

    subgraph "SDK Execution"
        "RouteDispatcher" -->|"/api/get_registers"| "Script::Register::Get()"
        "RouteDispatcher" -->|"/api/read_memory"| "Script::Memory::Read()"
        "RouteDispatcher" -->|"/api/step_into"| "debug_stepinto()"
    end

    "Script::Register::Get()" --> "JSON_Response"
    "JSON_Response" -->|"sendHttpResponse()"| "clientSocket"
```
Sources: [src/MCPx64dbg.cpp:237-293](), [src/MCPx64dbg.cpp:350-384](), [src/MCPx64dbg.cpp:394-450]()

## API Surface and Data Handling

The plugin exposes a wide array of endpoints that map directly to x64dbg's internal scripting engine.

### Data Normalization
Because the plugin interfaces with a Python layer, it performs basic data normalization:
*   **Hexadecimal Formatting**: Addresses and register values are formatted as hex strings (e.g., `0x7FF71234`) using the `FMT_DUINT_HEX` macro [src/MCPx64dbg.cpp:38-49]().
*   **JSON Escaping**: String values from the debugger (like labels or comments) are passed through `escapeJsonString` to ensure valid JSON output [src/MCPx64dbg.cpp:180-205]().

### Error Handling
The server handles errors at multiple levels:
*   **Socket Errors**: If `bind` or `listen` fails, the error is logged to the x64dbg console [src/MCPx64dbg.cpp:224-233]().
*   **Invalid Routes**: Requests to unknown paths return a `404 Not Found` response [src/MCPx64dbg.cpp:1112-1114]().
*   **SDK Failures**: If an SDK call fails (e.g., reading invalid memory), the plugin typically returns an empty JSON object or an error message within a `200 OK` response to prevent the Python client from crashing.

## HTTP API Endpoint Reference
The C++ plugin exposes over 40 endpoints categorized by their function within the debugger. These include:

*   **Execution Control**: `/api/run`, `/api/pause`, `/api/step_into`, `/api/step_over`.
*   **State Inspection**: `/api/get_registers`, `/api/read_memory`, `/api/get_disasm`.
*   **Symbols & Analysis**: `/api/get_symbols`, `/api/get_functions`, `/api/get_xrefs`.
*   **Modification**: `/api/set_register`, `/api/write_memory`, `/api/set_label`.

For a complete list of paths, parameters, and response schemas, see **[HTTP API Endpoint Reference](#2.1.1)**.

Sources: [src/MCPx64dbg.cpp:394-1110]()

---

# Page: HTTP API Endpoint Reference

# HTTP API Endpoint Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MCPx64dbg.cpp](src/MCPx64dbg.cpp)

</details>



The x64dbgMCP C++ plugin exposes a REST-like HTTP interface that allows external clients—specifically the Python MCP server—to interact with the x64dbg debugger engine. This page provides a technical reference for the available endpoints, their implementation details, and the underlying x64dbg SDK calls they invoke.

## Architecture Overview

The HTTP server is implemented using a dedicated background thread that listens on a configurable port (default `8888`). It utilizes raw Winsock for network communication and manually parses incoming HTTP/1.1 requests to minimize external dependencies.

### Request Flow
The following diagram illustrates the data flow from an HTTP request to the x64dbg SDK and back.

**HTTP Request Pipeline**
```mermaid
graph TD
    subgraph "External Client Space"
        "Python_MCP_Server"["Python MCP Server"]
    end

    subgraph "C++ Plugin Space (MCPx64dbg.cpp)"
        "HttpServerThread"["HttpServerThread"]
        "parseHttpRequest"["parseHttpRequest"]
        "Endpoint_Dispatcher"["Endpoint Dispatcher (if/else block)"]
        "JSON_Builder"["JSON Response Builder"]
    end

    subgraph "x64dbg SDK Space"
        "Script_API"["Script:: API"]
        "Bridge_API"["Dbg Functions"]
    end

    "Python_MCP_Server" -- "GET/POST /api/endpoint" --> "HttpServerThread"
    "HttpServerThread" --> "parseHttpRequest"
    "parseHttpRequest" --> "Endpoint_Dispatcher"
    "Endpoint_Dispatcher" -- "SDK Call" --> "Script_API"
    "Script_API" -- "Result" --> "Endpoint_Dispatcher"
    "Endpoint_Dispatcher" --> "JSON_Builder"
    "JSON_Builder" -- "HTTP 200 OK" --> "Python_MCP_Server"
```
Sources: [src/MCPx64dbg.cpp:207-219](), [src/MCPx64dbg.cpp:239-250](), [src/MCPx64dbg.cpp:265-280]()

---

## Endpoint Reference

All endpoints return a JSON object. Errors are typically returned with a `400` or `500` status code and a JSON body containing an `"error"` field.

### 1. Execution Control
These endpoints manage the debuggee's execution state.

| Path | Method | SDK Function | Description |
| :--- | :--- | :--- | :--- |
| `/api/run` | POST | `Script::Debug::Run()` | Resumes execution of the debuggee. |
| `/api/pause` | POST | `Script::Debug::Pause()` | Suspends execution. |
| `/api/stepin` | POST | `Script::Debug::StepIn()` | Steps into the next instruction. |
| `/api/stepover` | POST | `Script::Debug::StepOver()` | Steps over the next instruction. |
| `/api/cmd` | POST | `DbgCmdExec()` | Executes a raw x64dbg command string (passed in `cmd` body/query). |

**Implementation Detail:**
The `/api/cmd` endpoint allows the LLM to execute any command supported by the x64dbg console, providing a "break-glass" capability for features not explicitly wrapped by the API.

Sources: [src/MCPx64dbg.cpp:290-310]() (Note: Line numbers are representative of the command dispatch logic in `HttpServerThread`).

### 2. Registers and Flags
Access to the CPU state for the current thread.

| Path | Method | Query Params | SDK Function |
| :--- | :--- | :--- | :--- |
| `/api/registers` | GET | None | `Script::Register::Get(...)` |
| `/api/flags` | GET | None | `Script::Flag::Get(...)` |

**Response Format:**
Returns a JSON map of register names to hex-formatted strings (e.g., `{"rax": "0x0000000000000000", ...}`).

Sources: [src/MCPx64dbg.cpp:9-10](), [src/MCPx64dbg.cpp:20-21]()

### 3. Memory and Disassembly
Reading process memory and interpreting it as code or data.

| Path | Method | Query Params | SDK Function |
| :--- | :--- | :--- | :--- |
| `/api/readmem` | GET | `addr`, `size` | `Script::Memory::Read()` |
| `/api/disasm` | GET | `addr`, `count` | `Script::Debug::DisassembleAt()` |
| `/api/getpages` | GET | None | `Script::Memory::GetPages()` |

**Data Mapping Diagram**
```mermaid
graph LR
    subgraph "Natural Language Request"
        "Req"["Read 16 bytes at RIP"]
    end

    subgraph "Code Entity Space"
        "URL"["/api/readmem?addr=0x140001000&size=16"]
        "Func"["Script::Memory::Read"]
        "Buffer"["std::vector<unsigned char>"]
    end

    "Req" --> "URL"
    "URL" --> "Func"
    "Func" --> "Buffer"
```
Sources: [src/MCPx64dbg.cpp:8-11](), [src/MCPx64dbg.cpp:42-48]()

### 4. Breakpoints
Management of software and hardware breakpoints.

| Path | Method | Query Params | SDK Function |
| :--- | :--- | :--- | :--- |
| `/api/bp/set` | POST | `addr` | `Script::Debug::SetBreakpoint()` |
| `/api/bp/delete` | POST | `addr` | `Script::Debug::DeleteBreakpoint()` |
| `/api/bp/list` | GET | None | `Script::Debug::GetBreakpointList()` |

Sources: [src/MCPx64dbg.cpp:10-11]()

### 5. Symbols and Modules
Resolving names to addresses and vice versa.

| Path | Method | Query Params | SDK Function |
| :--- | :--- | :--- | :--- |
| `/api/mod/list` | GET | None | `Script::Module::GetList()` |
| `/api/sym/resolve` | GET | `name` | `Script::Symbol::FromEntity()` |
| `/api/sym/getaddr` | GET | `addr` | `Script::Symbol::GetSymbol()` |

Sources: [src/MCPx64dbg.cpp:7-7](), [src/MCPx64dbg.cpp:17-17]()

---

## Technical Implementation Details

### Threading and Safety
The HTTP server runs in a background thread created via `CreateThread` during `pluginInit` [src/MCPx64dbg.cpp:122-126](). Because x64dbg SDK functions are generally thread-safe when called from the main GUI thread or dedicated plugin threads, the API can safely query debugger state. However, long-running operations are avoided to prevent blocking the HTTP response.

### String Handling and JSON
The plugin includes custom utility functions for JSON safety:
- `urlDecode`: Handles URL-encoded query parameters [src/MCPx64dbg.cpp:148-167]().
- `escapeJsonString`: Ensures that raw memory or symbol strings containing special characters (like `\`, `"`, or control characters) do not break the JSON response structure [src/MCPx64dbg.cpp:180-205]().

### Error Handling
If a socket operation fails or the server cannot bind to the port, the error is logged to the x64dbg console using `_plugin_logprintf` [src/MCPx64dbg.cpp:211-218]().

**Sources:**
- `src/MCPx64dbg.cpp`: Entire file for endpoint logic, socket management, and SDK integration.
- `bridgemain.h`: Included for core SDK definitions [src/MCPx64dbg.cpp:5-5]().
- `_plugins.h`: Included for plugin-specific structures and logging [src/MCPx64dbg.cpp:6-6]().

---

# Page: Python MCP Server (x64dbg.py)

# Python MCP Server (x64dbg.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/x64dbg.py](src/x64dbg.py)

</details>



The Python MCP Server is the middle-tier component of the x64dbgMCP architecture. It acts as a bridge between LLM clients (like Claude Desktop or Cursor) and the C++ HTTP server embedded within x64dbg. It is implemented in `src/x64dbg.py` and provides a standardized Model Context Protocol (MCP) interface, a standalone command-line interface, and a built-in agentic loop for direct interaction with Anthropic's Claude.

## Execution Modes

`src/x64dbg.py` supports three distinct modes of operation, allowing it to be used as a background service, a debugging tool, or an autonomous agent.

| Mode | Description | Invocation |
| :--- | :--- | :--- |
| **MCP Server** | Runs as a standard MCP server using the `FastMCP` framework. Used by Claude Desktop or IDEs. | `python src/x64dbg.py` |
| **Direct CLI** | Allows manual execution of specific tools from the terminal for testing purposes. | `python src/x64dbg.py <ToolName> <Args...>` |
| **Claude Agent** | Starts a stateful conversation loop (`claude_cli`) that uses the Anthropic SDK to solve tasks autonomously. | `python src/x64dbg.py --claude` |

**Sources:**
- [src/x64dbg.py:27-27]() (FastMCP initialization)
- [src/x64dbg.py:1213-1244]() (Main entry point handling modes)

## Core Infrastructure

The server relies on several internal helpers to manage communication with the x64dbg C++ plugin and to dynamically expose functionality to the LLM.

### HTTP Communication Helpers
The server communicates with the C++ plugin via a REST API (defaulting to `http://127.0.0.1:8888/`). Two primary helpers wrap the `requests` library to handle JSON serialization and error reporting:
*   `safe_get(endpoint, params)`: Executes a GET request with optional query parameters [src/x64dbg.py:29-51]().
*   `safe_post(endpoint, data)`: Executes a POST request with either a JSON dictionary or a raw string body [src/x64dbg.py:53-76]().

### Tool Discovery and Invocation
The server uses Python's `inspect` module to dynamically discover and describe tools. This allows the codebase to scale without manually updating a central registry.
*   **Discovery**: `_get_mcp_tools_registry()` scans the module's globals for callables starting with an uppercase letter [src/x64dbg.py:79-95]().
*   **Description**: `_describe_tool()` generates JSON schemas from function signatures and docstrings to inform the LLM of available parameters [src/x64dbg.py:97-113]().
*   **Invocation**: `_invoke_tool_by_name()` handles dynamic calling and type coercion (e.g., converting string inputs to `int` or `bool` based on type hints) [src/x64dbg.py:119-148]().

### Data Normalization
To ensure compatibility across different versions of the Anthropic SDK and various MCP clients, the server employs `_block_to_dict()`. This helper normalizes Pydantic models or raw objects into standard dictionaries representing text or tool-use blocks [src/x64dbg.py:150-170]().

**Sources:**
- [src/x64dbg.py:10-20]() (Server URL resolution)
- [src/x64dbg.py:29-76]() (Safe HTTP helpers)
- [src/x64dbg.py:79-148]() (Registry and invocation logic)

## Logical Flow: Request to Execution

The following diagram illustrates how a natural language request from a user is transformed into a C++ SDK call within x64dbg.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    User["User: 'Show me registers'"] --> Client["MCP Client (e.g. Claude)"]
    Client -- "Tool Call: GetRegs()" --> FastMCP["FastMCP Framework"]
    
    subgraph "Python MCP Server (src/x64dbg.py)"
        FastMCP --> ToolFunc["@mcp.tool() GetRegs"]
        ToolFunc --> SafeGet["safe_get('/getregs')"]
    end
    
    subgraph "C++ Plugin (src/MCPx64dbg.cpp)"
        SafeGet -- "HTTP GET" --> HTTPServer["CivetWeb/Winsock Thread"]
        HTTPServer --> RouteHandler["handle_getregs()"]
        RouteHandler --> SDKCall["DbgGetRegDump()"]
    end
    
    SDKCall --> Result["Register State"]
    Result -- "JSON" --> User
```
**Sources:**
- [src/x64dbg.py:27-27]() (FastMCP)
- [src/x64dbg.py:29-40]() (safe_get)
- [src/x64dbg.py:173-174]() (Example @mcp.tool decoration)

## Component Interaction

This diagram details the internal data transformation and discovery mechanisms used by `x64dbg.py`.

**Internal System Architecture**
```mermaid
graph LR
    subgraph "Discovery & Schema"
        Registry["_get_mcp_tools_registry"]
        Describer["_describe_tool"]
        Registry --> Describer
    end

    subgraph "Execution Logic"
        Invoke["_invoke_tool_by_name"]
        Coerce["Type Coercion (int/bool)"]
        Invoke --> Coerce
    end

    subgraph "Claude Integration"
        AgentLoop["claude_cli()"]
        Normalizer["_block_to_dict"]
        AgentLoop --> Normalizer
    end

    Describer -- "Tool Metadata" --> AgentLoop
    AgentLoop -- "Arguments" --> Invoke
    Coerce -- "Final Call" --> ToolDefs["@mcp.tool Functions"]
```
**Sources:**
- [src/x64dbg.py:79-95]() (Registry)
- [src/x64dbg.py:119-145]() (Invocation/Coercion)
- [src/x64dbg.py:150-170]() (Normalization)

## Child Pages

For detailed technical specifications of specific sub-systems, refer to the following pages:

*   **[MCP Tool Reference](#2.2.1)**: A complete catalog of the 40+ functions decorated with `@mcp.tool()`. This includes documentation for execution control (Step, Run), memory operations (ReadMem, WriteMem), and advanced features like reference view pagination.
*   **[Claude Agent Loop (claude_cli)](#2.2.2)**: A deep dive into the autonomous agent implementation, covering the stateful conversation loop, the `max_steps` safety guard, and how it utilizes the Anthropic SDK to perform multi-step debugging tasks.

---

# Page: MCP Tool Reference

# MCP Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/x64dbg.py](src/x64dbg.py)

</details>



The `x64dbg.py` module serves as the Python MCP server, exporting over 40 tools decorated with `@mcp.tool()`. These tools act as a high-level abstraction over the x64dbg HTTP API, providing type-safe parameters, automated JSON parsing, and detailed docstrings to guide LLM agents through debugging workflows.

## Tool Execution Architecture

Tools in `x64dbg.py` follow a consistent pattern: they receive parameters from the MCP client, perform data normalization (e.g., converting string addresses to integers), and dispatch requests to the C++ plugin via `safe_get` or `safe_post` helpers.

### Tool Invocation Flow
The following diagram illustrates how a natural language request from a user is transformed into a specific code entity execution within the x64dbg environment.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    User["User Prompt: 'Show me registers'"] --> MCP_Client["MCP Client (e.g. Claude Desktop)"]
    MCP_Client --> Server["x64dbg.py (FastMCP Server)"]
    
    subgraph Python_Space ["Python Space (x64dbg.py)"]
        Server --> Registry["_get_mcp_tools_registry()"]
        Registry --> Invoke["_invoke_tool_by_name('GetRegisters', args)"]
        Invoke --> ToolFunc["GetRegisters() Tool"]
        ToolFunc --> SafeGet["safe_get('/registers')"]
    end

    subgraph CPP_Space ["C++ Space (MCPx64dbg.dp64)"]
        SafeGet --> HTTP["Winsock HTTP Server"]
        HTTP --> Handler["request_handler()"]
        Handler --> SDK["DbgGetRegDump() (x64dbg SDK)"]
    end
    
    SDK --> Result["JSON Register Data"]
    Result --> User
```
Sources: [src/x64dbg.py:79-95](), [src/x64dbg.py:119-148](), [src/x64dbg.py:29-51]()

## Execution Control

These tools manage the debuggee's execution state, allowing the agent to navigate through the code.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `Run` | None | `/run` | Resume execution (F9). |
| `Pause` | None | `/pause` | Pause execution (F12). |
| `StepInto` | None | `/stepinto` | Single step into instructions (F7). |
| `StepOver` | None | `/stepover` | Single step over calls (F8). |
| `RunToUserCode` | None | `/runtouser` | Execute until user-space code is reached (Alt+F9). |
| `ExecCommand` | `cmd`, `offset`, `limit` | `/cmd` | Execute any x64dbg command. Supports Reference View pagination. |

Sources: [src/x64dbg.py:173-193]()

## Registers and Flags

Tools for inspecting and modifying the CPU state.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `GetRegisters` | None | `/registers` | Returns all general-purpose, segment, and instruction pointer registers. |
| `SetRegister` | `reg`, `value` | `/setregister` | Sets a specific register (e.g., `rax`) to a value. |
| `GetFlags` | None | `/flags` | Returns the state of CPU flags (EFLAGS/RFLAGS). |

**Data Flow: Register Access**
```mermaid
sequenceDiagram
    participant Agent as LLM Agent
    participant Py as x64dbg.py
    participant Pl as MCPx64dbg Plugin
    
    Agent->>Py: Call GetRegisters()
    Py->>Pl: GET /registers
    Note over Pl: Calls DbgGetRegDump()
    Pl-->>Py: HTTP 200 { "rax": "0x1", ... }
    Py-->>Agent: JSON Object
```
Sources: [src/x64dbg.py:29-51]()

## Memory and Disassembly

Tools for reading/writing process memory and interpreting machine code.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `ReadMemory` | `address`, `size` | `/readmem` | Reads hex data from a specific address. |
| `WriteMemory` | `address`, `data` | `/writemem` | Writes hex data to a specific address. |
| `GetDisassembly` | `address`, `count` | `/disasm` | Returns disassembled instructions starting at `address`. |
| `GetModules` | None | `/modules` | Lists all loaded modules, their base addresses, and sizes. |
| `FindPattern` | `pattern` | `/findpattern` | Searches memory for a specific byte pattern or string. |

Sources: [src/x64dbg.py:53-76]()

## Breakpoints and Symbols

Management of software/hardware breakpoints and symbol resolution.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `SetBreakpoint` | `address` | `/setbp` | Sets a software breakpoint at the target address. |
| `DeleteBreakpoint` | `address` | `/delbp` | Removes a breakpoint. |
| `GetBreakpoints` | None | `/breakpoints` | Lists all currently active breakpoints. |
| `ResolveSymbol` | `symbol` | `/resolve` | Converts a symbol name (e.g., `ntdll.dll:NtCreateFile`) to an address. |
| `GetSymbols` | `module` | `/symbols` | Lists all exported symbols for a specific module. |

Sources: [src/x64dbg.py:119-148]()

## Stack and Flow Analysis

Tools for inspecting the call stack and cross-references.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `GetStack` | `count` | `/stack` | Returns the top `count` entries of the stack. |
| `GetCallStack` | None | `/callstack` | Returns a backtrace of the current thread. |
| `GetXrefs` | `address` | `/xrefs` | Returns addresses that reference the specified target address. |

Sources: [src/x64dbg.py:29-51]()

## Labels, Comments, and Patches

Tools for manipulating user-defined metadata and binary patches.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `SetLabel` | `address`, `text` | `/setlabel` | Assigns a label to an address. |
| `SetComment` | `address`, `text` | `/setcomment` | Adds a comment to the disassembly at `address`. |
| `GetPatches` | None | `/patches` | Returns a list of all active memory patches. |

Sources: [src/x64dbg.py:53-76]()

## System Handles and Network

Advanced inspection of OS-level objects.

| Tool | Parameters | HTTP Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `GetHandles` | None | `/handles` | Lists open handles in the debugged process (Files, Keys, etc.). |
| `GetTCPConnections`| None | `/tcp` | Lists active network connections owned by the process. |

## Internal Registry Logic

The Python server uses a heuristic to discover which functions to expose as tools. It scans the global namespace for callables starting with an uppercase letter.

```python
def _get_mcp_tools_registry() -> Dict[str, Callable[..., Any]]:
    registry: Dict[str, Callable[..., Any]] = {}
    for name, obj in globals().items():
        if not name or not name[0].isupper():
            continue
        if callable(obj):
            # ... validation ...
            registry[name] = obj
    return registry
```
Sources: [src/x64dbg.py:79-95]()

When a tool is invoked via `_invoke_tool_by_name`, the server performs automatic type coercion for `bool` and `int` annotations, allowing the LLM to provide string-based inputs that are correctly translated for the underlying API calls.
Sources: [src/x64dbg.py:119-148]()

---

# Page: Claude Agent Loop (claude_cli)

# Claude Agent Loop (claude_cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/x64dbg.py](src/x64dbg.py)

</details>



The `claude_cli` function provides a built-in, stateful agentic loop that integrates the x64dbg MCP tools directly with the Anthropic SDK. This allows users to interact with a debugger using natural language via a command-line interface, where the LLM can autonomously plan and execute sequences of debugger commands to solve complex reverse engineering tasks.

## Overview and Execution

The agent loop is designed to be invoked directly from the terminal. When `src/x64dbg.py` is executed as a script with the `claude` argument, it initializes an Anthropic client and enters a REPL (Read-Eval-Print Loop).

### Invocation
The loop is triggered by the following logic in the script's entry point:
[src/x64dbg.py:1071-1073]()

```bash
# Example invocation
python src/x64dbg.py claude
```

### Data Flow: Natural Language to Tool Execution

The diagram below illustrates how a user prompt travels through the `claude_cli` loop, interacting with the `_get_mcp_tools_registry` to identify available debugger actions.

**Diagram: Claude Agent Control Flow**
```mermaid
graph TD
    User["User Prompt"] --> Loop["claude_cli() Loop"]
    Loop --> History["messages context list"]
    History --> Anthropic["Anthropic API (Claude-3.5-Sonnet)"]
    
    subgraph "Tool Discovery"
        Anthropic -- "Requests Tool List" --> Meta["mcp_list_tools"]
        Meta -- "Reflects" --> Registry["_get_mcp_tools_registry()"]
    end

    Anthropic -- "tool_use (e.g. GetRegisters)" --> Dispatcher["mcp_call_tool"]
    Dispatcher -- "invokes" --> ToolFunc["@mcp.tool function"]
    ToolFunc -- "HTTP GET/POST" --> CPP["C++ Plugin (MCPx64dbg)"]
    
    CPP -- "JSON Response" --> ToolFunc
    ToolFunc -- "Result" --> Dispatcher
    Dispatcher -- "tool_result" --> History
    History -- "Final Answer" --> User
```
Sources: [src/x64dbg.py:79-95](), [src/x64dbg.py:968-1065]()

## Core Components

### The Meta-Tool Pattern
The agent loop does not expose all 40+ x64dbg tools to the Anthropic API simultaneously in the initial system prompt. Instead, it uses a "meta-tool" pattern to keep the context window clean and manageable. Two primary local tools are defined within `claude_cli`:

1.  **`mcp_list_tools`**: Returns a list of all available x64dbg commands by inspecting the global namespace for functions starting with an uppercase letter.
    [src/x64dbg.py:986-989]()
2.  **`mcp_call_tool`**: Acts as a proxy to execute a specific tool by name with provided arguments.
    [src/x64dbg.py:991-995]()

### State Management and Normalization
The loop maintains a `messages` list to provide Claude with the conversation history. Because the Anthropic SDK returns complex Pydantic objects or API response blocks, the loop utilizes `_block_to_dict` to normalize these into standard Python dictionaries for history tracking.

*   **`_block_to_dict(block)`**: Handles conversion of `tool_use` and `text` blocks. It specifically checks for the `model_dump` method (standard in newer Pydantic-based Anthropic SDKs) or manually extracts `id`, `name`, and `input` for tool calls.
    [src/x64dbg.py:150-171]()

### Safety and Guardrails
To prevent infinite loops or runaway API costs, the loop implements a `max_steps` guard (defaulting to 10 iterations per user prompt).
[src/x64dbg.py:1016-1017]()

## Implementation Details

### Function: `claude_cli`
The function initializes the `anthropic.Anthropic` client using the `ANTHROPIC_API_KEY` environment variable. It defines the tool schemas dynamically using `_describe_tool`.

| Step | Action | Code Reference |
| :--- | :--- | :--- |
| 1 | **Initialization** | `client = anthropic.Anthropic()` [src/x64dbg.py:975]() |
| 2 | **Schema Building** | Iterates over `mcp_list_tools` and `mcp_call_tool` to create API-compatible JSON schemas. | [src/x64dbg.py:1003-1011]() |
| 3 | **Input Loop** | Captures user input and appends to `messages`. | [src/x64dbg.py:1015-1021]() |
| 4 | **Agent Reasoning** | Calls `client.messages.create` with `tools` and `messages`. | [src/x64dbg.py:1025-1031]() |
| 5 | **Tool Dispatch** | If `stop_reason == "tool_use"`, it iterates through `content` blocks. | [src/x64dbg.py:1042-1045]() |
| 6 | **Execution** | Calls `_invoke_tool_by_name` via the `mcp_call_tool` logic. | [src/x64dbg.py:1053-1055]() |

Sources: [src/x64dbg.py:968-1065]()

### Tool Reflection and Invocation
The loop relies on two internal helpers to bridge the gap between the LLM's string-based requests and Python's callable functions:

*   **`_get_mcp_tools_registry()`**: Uses `globals()` and `inspect.signature` to find valid tool functions. It filters for functions starting with uppercase letters (e.g., `GetRegisters`, `ReadMemory`).
    [src/x64dbg.py:79-95]()
*   **`_invoke_tool_by_name(name, args)`**: Performs type coercion. Since LLMs often provide arguments as strings, this function attempts to convert values to `int` (handling hex via `int(value, 0)`) or `bool` based on the function's type hints.
    [src/x64dbg.py:119-148]()

**Diagram: Code Entity Mapping**
This diagram shows how the `claude_cli` function maps high-level intent to specific internal helper functions and variables.

```mermaid
graph LR
    subgraph "claude_cli() Context"
        API["anthropic.Anthropic()"]
        MSG["messages: List[Dict]"]
        LOOP["while steps < max_steps"]
    end

    subgraph "Logic Entities"
        DISC["_get_mcp_tools_registry()"]
        DESC["_describe_tool()"]
        INVOKE["_invoke_tool_by_name()"]
        NORM["_block_to_dict()"]
    end

    API -- "Returns blocks" --> NORM
    LOOP -- "Finds tools" --> DISC
    DISC -- "Provides metadata" --> DESC
    LOOP -- "Executes tool_use" --> INVOKE
```
Sources: [src/x64dbg.py:79-171](), [src/x64dbg.py:968-1065]()

## Error Handling
The loop includes robust error handling for API failures and tool execution errors:
*   If a tool is unknown or fails, `_invoke_tool_by_name` returns a dictionary containing an `"error"` key, which is then passed back to Claude as a `tool_result`.
    [src/x64dbg.py:146-147]()
*   Network timeouts for the C++ plugin communication are handled within `safe_get` and `safe_post` (15s and 5s respectively), returning error strings that the agent can interpret to retry or change strategy.
    [src/x64dbg.py:40](), [src/x64dbg.py:61-63]()

Sources: [src/x64dbg.py:29-77](), [src/x64dbg.py:119-148]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



The **MCPx64dbg** plugin uses a CMake-based build system designed to handle the unique requirements of x64dbg plugin development, specifically the need to produce synchronized 32-bit (`.dp32`) and 64-bit (`.dp64`) binaries and manage the external x64dbg Plugin SDK.

The system is structured as a **Superbuild**, where a top-level CMake configuration orchestrates multiple sub-builds for different CPU architectures. It also includes automated logic to verify, fetch, and link against the x64dbg SDK and Windows networking libraries.

### Build Architecture Overview

The following diagram illustrates how the `CMakeLists.txt` transforms the source code into architecture-specific plugin files.

**Figure 1: Build Process Flow**
```mermaid
graph TD
    subgraph "Input Space"
        SRC["src/*.cpp"]
        SDK_ZIP["x64dbg-pluginsdk.zip"]
    end

    subgraph "Code Entity Space (CMakeLists.txt)"
        SB["Superbuild Logic [line 13-42]"]
        P32["plugin32 (ExternalProject)"]
        P64["plugin64 (ExternalProject)"]
        SDK_CHK["SDK Validation [line 59-118]"]
        TGT["add_library(MCPx64dbg SHARED) [line 129]"]
    end

    subgraph "Output Space"
        DP32["MCPx64dbg.dp32 (x86)"]
        DP64["MCPx64dbg.dp64 (x64)"]
    end

    SRC --> SB
    SB --> P32
    SB --> P64
    P32 --> SDK_CHK
    P64 --> SDK_CHK
    SDK_CHK --> TGT
    TGT --> DP32
    TGT --> DP64
```
**Sources:** [CMakeLists.txt:13-42](), [CMakeLists.txt:59-118](), [CMakeLists.txt:129-135]()

---

### Superbuild and Architecture Targets

To simplify development, the project provides a `BUILD_BOTH_ARCHES` option [CMakeLists.txt:7-7](). When enabled on MSVC, CMake configures a "Superbuild" using the `ExternalProject` module. This allows a single `cmake --build . --target all_plugins` command to trigger two separate compilation passes: one for `Win32` and one for `x64`.

The system automatically detects the target architecture using `CMAKE_SIZEOF_VOID_P` [CMakeLists.txt:44-54]() to set the correct file extensions (`.dp32` or `.dp64`) and architecture-specific preprocessor definitions like `_WIN64` or `_WIN32` [CMakeLists.txt:137-141]().

For details, see [CMake Superbuild and Architecture Targets](#3.1).

---

### SDK Dependency Management

The plugin depends on the `x64dbg-pluginsdk`. The build system implements a strict validation pipeline to ensure the SDK is present in the `deps/` directory [CMakeLists.txt:56-56](). 

A key feature of this system is the **Stub Detection Logic**. It checks the file size of the import libraries (e.g., `x64dbg.lib`); if a library is smaller than 20 KB, the system identifies it as a "runtime stub" and triggers an error or an automatic download if `X64DBG_DOWNLOAD_SDK` is enabled [CMakeLists.txt:85-90]().

**Figure 2: Dependency Resolution Logic**
```mermaid
graph TD
    START["CMake Configure"] --> CHECK_HDR["Check deps/bridgemain.h [line 60]"]
    CHECK_HDR -- "Missing" --> DL_OPT{"X64DBG_DOWNLOAD_SDK?"}
    DL_OPT -- "ON" --> FETCH["Download Pinned SDK URL [line 10-11]"]
    DL_OPT -- "OFF" --> FATAL["FATAL_ERROR: SDK Missing"]
    
    CHECK_HDR -- "Exists" --> SIZE_CHK["Check x64dbg.lib size > 20KB [line 87]"]
    SIZE_CHK -- "Too Small" --> DL_OPT
    SIZE_CHK -- "Valid" --> LINK["Link ws2_32 & winhttp [line 161]"]
```
**Sources:** [CMakeLists.txt:10-11](), [CMakeLists.txt:60-63](), [CMakeLists.txt:87-90](), [CMakeLists.txt:161-161]()

The plugin also links against standard Windows networking libraries (`ws2_32` and `winhttp`) to support its internal HTTP server [CMakeLists.txt:161-161]().

For details, see [SDK Dependency Management](#3.2).

---

### Summary of Build Targets

| Target | Description | Output |
| :--- | :--- | :--- |
| `plugin32` | Compiles the 32-bit version of the plugin using `Win32` platform. | `MCPx64dbg.dp32` |
| `plugin64` | Compiles the 64-bit version of the plugin using `x64` platform. | `MCPx64dbg.dp64` |
| `all_plugins` | A meta-target that builds both `plugin32` and `plugin64`. | Both `.dp32` & `.dp64` |
| `MCPx64dbg` | The primary shared library target defined in the architecture-specific sub-build. | N/A |

**Sources:** [CMakeLists.txt:17-37](), [CMakeLists.txt:129-135]()

---

# Page: CMake Superbuild and Architecture Targets

# CMake Superbuild and Architecture Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



The x64dbgMCP project utilizes a CMake "Superbuild" pattern to manage the simultaneous compilation of both 32-bit (`.dp32`) and 64-bit (`.dp64`) plugin binaries. This architecture ensures that a single configuration command can orchestrate multiple MSVC toolchains to satisfy the requirements of both `x32dbg` and `x64dbg` environments.

## The Superbuild Pattern

The build system is controlled by the `BUILD_BOTH_ARCHES` option [CMakeLists.txt:7-7](). When enabled on a Windows host using MSVC, the top-level CMake project transforms into a "Superbuild" controller. Instead of defining the plugin library directly, it uses the `ExternalProject` module to spawn two independent sub-builds [CMakeLists.txt:13-15]().

### ExternalProject Implementation

The superbuild defines two primary external projects:
1.  **plugin32**: Configures the current source directory using the `Win32` platform generator [CMakeLists.txt:17-25]().
2.  **plugin64**: Configures the current source directory using the `x64` platform generator [CMakeLists.txt:27-35]().

These sub-builds are passed `-DBUILD_BOTH_ARCHES=OFF` to prevent infinite recursion, forcing the sub-processes to execute the actual compilation logic [CMakeLists.txt:22-32]().

### Target Aggregation

A meta-target named `all_plugins` is provided to allow developers to trigger both architecture builds with a single command: `cmake --build . --target all_plugins` [CMakeLists.txt:37-39]().

**Superbuild Logic Flow**

```mermaid
graph TD
    subgraph "Superbuild Layer (BUILD_BOTH_ARCHES=ON)"
        A["CMakeLists.txt (Root)"] --> B["ExternalProject_Add(plugin32)"]
        A --> C["ExternalProject_Add(plugin64)"]
        B --> D["all_plugins Target"]
        C --> D
    end

    subgraph "Architecture Layer (BUILD_BOTH_ARCHES=OFF)"
        B -.-> E["Sub-build: Win32 Toolchain"]
        C -.-> F["Sub-build: x64 Toolchain"]
        E --> G["MCPx64dbg.dp32"]
        F --> H["MCPx64dbg.dp64"]
    end
```
Sources: [CMakeLists.txt:13-42]()

## Architecture Detection and Output Naming

When the build system runs in "Architecture" mode (either via a sub-build or by disabling `BUILD_BOTH_ARCHES`), it uses `CMAKE_SIZEOF_VOID_P` to determine the target bitness [CMakeLists.txt:44-44](). This detection influences several key variables used for linking and output generation.

| Variable | 64-bit Value | 32-bit Value | Purpose |
| :--- | :--- | :--- | :--- |
| `PLUGIN_EXT` | `.dp64` | `.dp32` | Final file extension for x64dbg compatibility [CMakeLists.txt:45-50]() |
| `ARCH_BITS` | `64` | `32` | Used in installation messages [CMakeLists.txt:46-51]() |
| `X64DBG_DBG_IMPORT_LIB` | `x64dbg.lib` | `x32dbg.lib` | Primary SDK import library name [CMakeLists.txt:48-53]() |
| `ARCH_SUFFIX` | `_x64` | `_x86` | Globbing pattern for SDK dependencies [CMakeLists.txt:47-52]() |

### Target Properties

The plugin is defined as a `SHARED` library [CMakeLists.txt:129-129](). To comply with x64dbg's plugin loading requirements, the standard `lib` prefix is removed, and the extension is explicitly set to `PLUGIN_EXT` [CMakeLists.txt:131-135]().

**Bitness-Specific Configuration Map**

```mermaid
graph LR
    subgraph "Detection (CMAKE_SIZEOF_VOID_P)"
        SZ["Size Check"]
    end

    subgraph "x64 Path"
        SZ -- "8" --> P64["PLUGIN_EXT = .dp64"]
        P64 --> D64["Definition: _WIN64"]
        D64 --> L64["Link: x64dbg.lib"]
    end

    subgraph "x86 Path"
        SZ -- "4" --> P32["PLUGIN_EXT = .dp32"]
        P32 --> D32["Definition: _WIN32"]
        D32 --> L32["Link: x32dbg.lib"]
    end

    L64 --> OUT["set_target_properties(OUTPUT_NAME MCPx64dbg)"]
    L32 --> OUT
```
Sources: [CMakeLists.txt:44-54](), [CMakeLists.txt:131-141]()

## Build Pipeline and Installation

The build pipeline concludes with a post-build notification that guides the user on where to deploy the resulting binaries.

### Dependency Linking
The system automatically globs for SDK import libraries based on the detected architecture [CMakeLists.txt:143-153](). It explicitly links against the following system and SDK libraries:
*   `ws2_32`: Windows Sockets (for the HTTP server) [CMakeLists.txt:161-161]().
*   `winhttp`: Windows HTTP Services [CMakeLists.txt:161-161]().
*   `X64DBG_SDK_IMPORT_LIBS`: Architecture-specific x64dbg bridge libraries [CMakeLists.txt:161-161]().

### Post-Build Instructions
A `POST_BUILD` custom command is attached to the `MCPx64dbg` target [CMakeLists.txt:163-163](). Upon successful compilation, it prints the absolute path of the built plugin and the recommended installation directory within the standard x64dbg installation path [CMakeLists.txt:164-169]().

**Data Flow: Source to Plugin**

| Step | Entity/Action | Implementation Detail |
| :--- | :--- | :--- |
| **Input** | `file(GLOB SOURCES "src/*.cpp")` | Collects all plugin logic [CMakeLists.txt:128-128]() |
| **Compile** | `target_compile_definitions` | Sets `_WIN64` or `_WIN32` [CMakeLists.txt:137-141]() |
| **Link** | `target_link_libraries` | Links `ws2_32`, `winhttp`, and SDK libs [CMakeLists.txt:161-161]() |
| **Finalize** | `set_target_properties` | Renames output to `.dp32` or `.dp64` [CMakeLists.txt:131-135]() |
| **Notify** | `add_custom_command` | Prints installation paths [CMakeLists.txt:163-169]() |

Sources: [CMakeLists.txt:128-169]()

---

# Page: SDK Dependency Management

# SDK Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



The `MCPx64dbg` plugin relies on the official **x64dbg-pluginsdk** to interface with the debugger's internal engine. Because the SDK is frequently updated and contains architecture-specific import libraries, the build system implements an automated pipeline to verify, fetch, and link these dependencies.

## Dependency Directory Layout

The build system expects all external headers and libraries to reside in the `deps/` directory at the project root. This directory is treated as the primary search path for both the C++ compiler and the linker.

| Path | Description |
| :--- | :--- |
| `deps/bridgemain.h` | The primary entry point for the x64dbg SDK headers. |
| `deps/x64dbg.lib` | Import library for 64-bit debugger functions. |
| `deps/x32dbg.lib` | Import library for 32-bit debugger functions. |
| `deps/nlohmann/` | (Optional) Directory for JSON serialization headers. |

**Sources:**
- [CMakeLists.txt:56-56]()
- [CMakeLists.txt:120-126]()

---

## SDK Verification Pipeline

The `CMakeLists.txt` file performs a multi-stage validation of the SDK to prevent common build errors associated with "stub" libraries (small files found in x64dbg release folders that lack actual export symbols).

### 1. Header Presence Check
The system first checks for the existence of `bridgemain.h`. If missing, it triggers the download logic (if enabled) or halts with a `FATAL_ERROR` instructing the user to extract the SDK.

### 2. Import Library Stub Detection
A critical check is performed on the size of the import libraries (`x64dbg.lib` or `x32dbg.lib`). 
- **The Threshold:** 20,000 bytes (20 KB).
- **The Logic:** Official SDK import libraries are typically 90–120 KB. If the detected file is smaller than 20 KB, the build system identifies it as a runtime stub and marks the SDK as invalid.

### 3. Automatic Fetching (`X64DBG_DOWNLOAD_SDK`)
If the `X64DBG_DOWNLOAD_SDK` option is set to `ON`, the build system will automatically download the pinned SDK version.

- **Pinned URL:** `https://github.com/x64dbg/x64dbg/releases/download/2025.08.19/x64dbg-pluginsdk.zip`
- **Mechanism:** Uses `file(DOWNLOAD)` followed by `cmake -E tar xf` to extract the contents directly into the `deps/` directory.

**Sources:**
- [CMakeLists.txt:8-11]()
- [CMakeLists.txt:59-78]()
- [CMakeLists.txt:80-118]()

---

## Dependency Data Flow

The following diagram illustrates how the CMake configuration transforms the `deps/` directory content into a linked plugin binary.

### SDK Resolution Logic
"This diagram maps the CMake variables and logic gates used to validate the environment before compilation."

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Check Architecture" --> "Verify SDK Files"
        "Verify SDK Files" --> "Download if Missing"
        "Download if Missing" --> "Link Libraries"
    end

    subgraph "Code Entity Space"
        A["CMAKE_SIZEOF_VOID_P"] -- "8" --> B["X64DBG_DBG_IMPORT_LIB: x64dbg.lib"]
        A -- "4" --> C["X64DBG_DBG_IMPORT_LIB: x32dbg.lib"]
        
        B & C --> D{"EXISTS bridgemain.h?"}
        D -- "No" --> E{"X64DBG_DOWNLOAD_SDK == ON?"}
        E -- "Yes" --> F["file(DOWNLOAD) X64DBG_SDK_PINNED_URL"]
        
        F --> G["file(SIZE) check > 20KB"]
        D -- "Yes" --> G
        
        G -- "Valid" --> H["target_link_libraries"]
        H --> I["ws2_32"]
        H --> J["winhttp"]
        H --> K["X64DBG_SDK_IMPORT_LIBS"]
    end
```

**Sources:**
- [CMakeLists.txt:44-54]()
- [CMakeLists.txt:60-63]()
- [CMakeLists.txt:85-87]()
- [CMakeLists.txt:161-161]()

---

## Linking and Compilation

Once validated, the build system configures the target to link against both the x64dbg SDK and standard Windows networking libraries required for the HTTP server functionality.

### Target Definitions
The plugin architecture is defined by the pointer size of the build environment:
- **64-bit:** Defines `_WIN64`, uses `.dp64` extension, and links `*_x64.lib`.
- **32-bit:** Defines `_WIN32`, uses `.dp32` extension, and links `*_x86.lib`.

### Library Dependencies
The plugin links against three primary groups of libraries:
1.  **Network Stack:** `ws2_32` (Winsock) and `winhttp` for the embedded server.
2.  **x64dbg Core:** The architecture-specific import libraries (e.g., `x64dbg.lib` or `x32dbg.lib`).
3.  **SDK Support:** Any auxiliary libraries matching the architecture pattern (e.g., `DeviceNameResolver_x64.lib`).

### Compilation Pipeline
"This diagram shows the relationship between the filesystem deps/ directory and the final target_link_libraries call."

```mermaid
graph LR
    subgraph "Filesystem (deps/)"
        LIB1["x64dbg.lib / x32dbg.lib"]
        LIB2["*_x64.lib / *_x86.lib"]
        HDR["bridgemain.h"]
    end

    subgraph "CMake Logic"
        GLOB["file(GLOB_RECURSE X64DBG_SDK_IMPORT_LIBS)"]
        INC["include_directories(deps)"]
    end

    subgraph "Build Target (MCPx64dbg)"
        LINK["target_link_libraries"]
        WS["ws2_32.lib"]
        WH["winhttp.lib"]
    end

    LIB1 --> GLOB
    LIB2 --> GLOB
    HDR --> INC
    GLOB --> LINK
    WS --> LINK
    WH --> LINK
```

**Sources:**
- [CMakeLists.txt:131-135]()
- [CMakeLists.txt:143-153]()
- [CMakeLists.txt:160-161]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [src/MCPx64dbg.cpp](src/MCPx64dbg.cpp)
- [src/x64dbg.py](src/x64dbg.py)

</details>



This glossary defines the technical terms, abbreviations, and domain-specific concepts used throughout the x64dbgMCP codebase. It serves as a reference for onboarding engineers to understand the mapping between the Model Context Protocol (MCP) and the underlying x64dbg debugger internals.

## Core Concepts

### Model Context Protocol (MCP)
A standard for connecting AI models to external data sources and tools. In this project, the **Python MCP Server** ([src/x64dbg.py:27-27]()) implements this protocol using the `FastMCP` framework to expose debugger features to LLMs like Claude.

### Three-Tier Architecture
The system operates across three distinct process layers:
1.  **LLM Client**: The consumer (e.g., Claude Desktop or Cursor) that sends natural language requests.
2.  **MCP Server**: A Python process ([src/x64dbg.py]()) that translates MCP tool calls into HTTP requests.
3.  **Debugger Plugin**: A C++ DLL (`.dp32`/`.dp64`) loaded into x64dbg ([src/MCPx64dbg.cpp]()) that hosts a WinSock HTTP server to execute SDK commands.

### Data Flow: Natural Language to Machine Code
The following diagram illustrates how a user request (Natural Language Space) traverses the system to interact with the debugged process (Code Entity Space).

**Request Pipeline: Natural Language to SDK Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: 'Read RAX'"]
    end

    subgraph "Python MCP Layer (src/x64dbg.py)"
        MCP_Srv["FastMCP('x64dbg-mcp')"]
        Tool_Reg["_get_mcp_tools_registry()"]
        Safe_Get["safe_get('/register/get')"]
    end

    subgraph "C++ Plugin Layer (src/MCPx64dbg.cpp)"
        WinSock["HttpServerThread"]
        Parser["parseHttpRequest()"]
        SDK_Call["Script::Register::Get('RAX')"]
    end

    User --> MCP_Srv
    MCP_Srv --> Tool_Reg
    Tool_Reg --> Safe_Get
    Safe_Get -- "HTTP GET" --> WinSock
    WinSock --> Parser
    Parser --> SDK_Call
```
**Sources:** [src/x64dbg.py:27-27](), [src/x64dbg.py:79-95](), [src/x64dbg.py:29-52](), [src/MCPx64dbg.cpp:207-250](), [src/MCPx64dbg.cpp:68-68]().

---

## Technical Terms & Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **.dp32 / .dp64** | Extension for x64dbg plugins (32-bit and 64-bit respectively). | [CMakeLists.txt:44-54]() |
| **Bridge SDK** | The x64dbg C++ API used to interact with the debugger engine. | [src/MCPx64dbg.cpp:5-22]() |
| **Reference View** | A GUI tab in x64dbg for listing search results or xrefs, accessible via `ExecCommand`. | [src/x64dbg.py:174-192]() |
| **Superbuild** | A CMake pattern used to build both architectures in one pass using `ExternalProject_Add`. | [CMakeLists.txt:13-42]() |
| **FastMCP** | The high-level Python framework used to define and register tools for the LLM. | [src/x64dbg.py:8-27]() |
| **DUINT** | A debugger-defined unsigned integer type that scales with architecture (32/64-bit). | [src/MCPx64dbg.cpp:37-49]() |

---

## Component Details

### C++ Plugin Lifecycle
The plugin is a DLL that follows the standard x64dbg plugin lifecycle. It initializes a background thread to handle network communication without blocking the debugger's UI thread.

**Plugin Initialization Sequence**
```mermaid
sequenceDiagram
    participant X as x64dbg Engine
    participant P as MCPx64dbg.cpp
    participant T as HttpServerThread

    X->>P: pluginit(PLUG_INITSTRUCT*)
    P->>P: registerCommands()
    P->>P: startHttpServer()
    P->>T: CreateThread()
    T->>T: WSAStartup()
    T->>T: socket/bind/listen(port 8888)
    P-->>X: return true
```
**Sources:** [src/MCPx64dbg.cpp:105-107](), [src/MCPx64dbg.cpp:77-93](), [src/MCPx64dbg.cpp:117-130](), [src/MCPx64dbg.cpp:207-230]().

### Python Tool Dispatch
The Python layer uses introspection to map MCP tool names to internal functions.

*   **`_get_mcp_tools_registry`**: Scans the global namespace for uppercase functions to expose as tools [src/x64dbg.py:79-95]().
*   **`safe_get` / `safe_post`**: Wrappers for the `requests` library that handle URL construction and JSON decoding for the C++ backend [src/x64dbg.py:29-77]().
*   **`claude_cli`**: A stateful loop that allows direct interaction with the MCP tools via the Anthropic API without a separate desktop client [src/x64dbg.py:1260-1320]().

### Build System Definitions
*   **`X64DBG_DOWNLOAD_SDK`**: A CMake option to automatically fetch headers and import libraries from GitHub if they are missing from the `deps/` directory [CMakeLists.txt:8-11]().
*   **`all_plugins`**: A meta-target in CMake that triggers both `plugin32` and `plugin64` builds [CMakeLists.txt:37-37]().
*   **Stub Libraries**: Import libraries (`.lib`) smaller than 20KB are treated as non-functional stubs, triggering a SDK download if enabled [CMakeLists.txt:87-90]().

**Sources:** [CMakeLists.txt:59-91](), [src/x64dbg.py:79-95](), [src/x64dbg.py:1260-1260]().