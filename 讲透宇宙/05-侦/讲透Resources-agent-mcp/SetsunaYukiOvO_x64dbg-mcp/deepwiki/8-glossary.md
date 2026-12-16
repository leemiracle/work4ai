<!-- source: DeepWiki mcp.deepwiki.com · repo SetsunaYukiOvO/x64dbg-mcp · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PluginEntry.cpp](src/PluginEntry.cpp)
- [src/business/DumpManager.cpp](src/business/DumpManager.cpp)
- [src/communication/ConnectionManager.cpp](src/communication/ConnectionManager.cpp)
- [src/communication/MCPHttpServer.cpp](src/communication/MCPHttpServer.cpp)
- [src/core/ConfigManager.cpp](src/core/ConfigManager.cpp)
- [src/core/MCPPromptRegistry.cpp](src/core/MCPPromptRegistry.cpp)
- [src/core/MethodDispatcher.cpp](src/core/MethodDispatcher.cpp)
- [src/handlers/DisassemblyHandler.cpp](src/handlers/DisassemblyHandler.cpp)
- [src/handlers/DumpHandler.cpp](src/handlers/DumpHandler.cpp)
- [src/handlers/MemoryHandler.cpp](src/handlers/MemoryHandler.cpp)
- [src/handlers/ScriptHandler.cpp](src/handlers/ScriptHandler.cpp)
- [src/handlers/ScriptHandler.h](src/handlers/ScriptHandler.h)

</details>



This page provides a comprehensive reference of domain-specific terms, architectural concepts, and technical abbreviations used throughout the `x64dbg-mcp` codebase. It is intended to bridge the gap between high-level debugger concepts and their concrete implementations.

## Core MCP Concepts

### MCP (Model Context Protocol)
The open standard used to connect AI models (like Claude) to external tools and data sources. In this project, the plugin acts as an **MCP Server**, and the AI/IDE acts as the **MCP Client**.
*   **Implementation**: `MCPHttpServer` provides the transport layer [src/communication/MCPHttpServer.cpp:216-221]().

### Tool
An executable function exposed to the LLM. Tools are defined with a JSON schema describing their parameters.
*   **Registry**: `MCPToolRegistry` [src/PluginEntry.cpp:5]().
*   **Definition**: `MCPToolDefinition` and `MCPToolParameter`.

### Resource
Static or dynamic data that the LLM can read (e.g., current registers, memory regions). Resources are identified by URIs like `debugger://state/current`.
*   **Registry**: `MCPResourceRegistry` [src/PluginEntry.cpp:6]().

### Prompt
Pre-defined templates that guide the LLM in performing complex tasks like "analyze-crash" or "unpack-binary".
*   **Registry**: `MCPPromptRegistry` [src/core/MCPPromptRegistry.cpp:6]().
*   **Logic**: `GeneratePrompt` function [src/core/MCPPromptRegistry.cpp:34-158]().

## Architectural Components

### Method Dispatcher
The central routing hub that receives JSON-RPC requests and maps them to the appropriate C++ handler functions. It also enforces the permission model.
*   **Class**: `MethodDispatcher` [src/core/MethodDispatcher.cpp:9-12]().
*   **Key Function**: `Dispatch` [src/core/MethodDispatcher.cpp:31-54]().

### Permission Checker
A security singleton that validates whether a requested operation (like writing to memory or executing a script) is allowed based on the user's `config.json`.
*   **Class**: `PermissionChecker` [src/core/PermissionChecker.cpp]().
*   **Key Functions**: `IsMethodAllowed` [src/core/MethodDispatcher.cpp:36-38](), `IsMemoryWriteAllowed` [src/core/ConfigManager.cpp:213-215]().

### SSE (Server-Sent Events)
The primary transport mechanism for real-time notifications from the debugger to the client (e.g., "breakpoint hit").
*   **Implementation**: `MCPHttpServer::BroadcastNotification` [src/communication/MCPHttpServer.cpp:227-243]().

## Code Entity Mapping

The following diagram illustrates the relationship between the Natural Language Space (the concepts an engineer thinks about) and the Code Entity Space (the actual classes and files).

### System Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["JSON-RPC Request"]
        B["Security Policy"]
        C["Debugger Command"]
        D["Event Notification"]
    end

    subgraph "Code Entity Space"
        A1["JSONRPCParser"]
        A2["MethodDispatcher"]
        B1["PermissionChecker"]
        B2["ConfigManager"]
        C1["DbgCmdExec"]
        C2["DebugController"]
        D1["EventCallbackHandler"]
        D2["MCPHttpServer::BroadcastNotification"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B1 --- B2
    C --- C2
    C2 --- C1
    D --- D1
    D1 --- D2
```
**Sources:** [src/core/MethodDispatcher.cpp:31-54](), [src/core/ConfigManager.cpp:9-12](), [src/handlers/ScriptHandler.cpp:34](), [src/communication/MCPHttpServer.cpp:227-243]().

### Request Flow Entity Map
```mermaid
sequenceDiagram
    participant Client as "MCP Client (External)"
    participant Server as "MCPHttpServer"
    participant Dispatcher as "MethodDispatcher"
    participant Handler as "DumpHandler / MemoryHandler"
    participant Manager as "DumpManager / MemoryManager"
    participant SDK as "x64dbg SDK (DbgMemRead/Write)"

    Client->>Server: POST /message (JSON-RPC)
    Server->>Dispatcher: Dispatch(request)
    Dispatcher->>Handler: ExecuteMethod(params)
    Handler->>Manager: DumpModule / Read
    Manager->>SDK: DbgMemRead
    SDK-->>Manager: raw bytes
    Manager-->>Handler: processed data
    Handler-->>Dispatcher: nlohmann::json
    Dispatcher-->>Server: JSONRPCResponse
    Server-->>Client: HTTP 200 OK
```
**Sources:** [src/communication/MCPHttpServer.cpp:216-221](), [src/core/MethodDispatcher.cpp:123-147](), [src/handlers/DumpHandler.cpp:88](), [src/business/DumpManager.cpp:73]().

## Domain-Specific Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **OEP** | Original Entry Point. The actual start of a program's code after a packer has finished decompressing it. | `DumpManager::DetectOEP` [src/business/DumpManager.cpp](), `DumpHandler::DetectOEP` [src/handlers/DumpHandler.cpp:20]() |
| **Batch Request** | Multiple JSON-RPC requests sent in a single array to reduce latency. | `MethodDispatcher::DispatchBatch` [src/core/MethodDispatcher.cpp:56-72]() |
| **Context Snapshot** | A captured state of registers and basic memory at a specific point in time for comparison later. | `ContextHandler::get_snapshot` [src/PluginEntry.cpp:19]() |
| **Script Command** | A native x64dbg command (e.g., `asm`, `bp`, `mov`) executed via the plugin. | `ScriptHandler::execute` [src/handlers/ScriptHandler.cpp:15-65]() |
| **Module Query** | A string used to find a module by name, path, or base address, supporting wildcards. | `ModuleMatchesQuery` [src/business/DumpManager.cpp:174-218]() |

## Technical Abbreviations

*   **JSON-RPC**: A stateless, light-weight remote procedure call (RPC) protocol.
*   **SSE**: Server-Sent Events.
*   **PE**: Portable Executable (Windows binary format).
*   **RVA**: Relative Virtual Address (offset from the module base).
*   **GPR**: General Purpose Registers (RAX, RBX, etc.).
*   **duint**: Debugger Unsigned Integer (size-agnostic address type in x64dbg SDK).

**Sources:** [src/core/MethodDispatcher.cpp:31-54](), [src/business/DumpManager.cpp:38](), [src/handlers/RegisterHandler.h](), [src/utils/StringUtils.h]().