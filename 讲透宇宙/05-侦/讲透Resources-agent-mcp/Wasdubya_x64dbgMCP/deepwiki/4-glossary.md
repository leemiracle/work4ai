<!-- source: DeepWiki mcp.deepwiki.com · repo Wasdubya/x64dbgMCP · page 4 Glossary · fetched 2026-11-16 -->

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