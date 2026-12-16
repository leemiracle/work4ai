<!-- source: DeepWiki mcp.deepwiki.com · repo Wasdubya/x64dbgMCP · extra page HTTP API Endpoint Reference · fetched 2026-11-16 -->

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

