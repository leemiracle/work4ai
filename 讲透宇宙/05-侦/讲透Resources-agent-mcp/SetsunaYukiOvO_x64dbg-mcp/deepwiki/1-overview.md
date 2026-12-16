<!-- source: DeepWiki mcp.deepwiki.com · repo SetsunaYukiOvO/x64dbg-mcp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/PluginEntry.cpp](src/PluginEntry.cpp)

</details>



The **x64dbg-mcp** plugin is a Model Context Protocol (MCP) server implementation for the x64dbg and x32dbg debuggers [README.md:1-7](). It exposes the internal state and control mechanisms of the debugger through a standardized JSON-RPC 2.0 interface [README.md:5-16](). This allows external applications, such as AI agents (e.g., Claude), IDEs, or custom scripts, to perform complex debugging tasks, binary analysis, and automated unpacking programmatically.

The plugin bridges the gap between high-level natural language reasoning and low-level debugger execution by providing a rich set of tools, resources, and workflow prompts.

### Key Capabilities

*   **69 Tools**: AI-invokable functions for execution control, memory manipulation, register access, breakpoint management, and advanced PE unpacking [README.md:19-29]().
*   **15 Resources**: Read-only context providers for debugger state, memory maps, thread lists, and disassembly [README.md:31-34]().
*   **10 Prompts**: Pre-defined workflow templates for common tasks like crash analysis, vulnerability hunting, and binary unpacking [README.md:36-40]().
*   **Dual-Architecture Support**: Native support for both `x64` (x64dbg) and `x86` (x32dbg) through architecture-aware register handling and SDK integration [CHANGELOG.md:74-83]().

### High-Level Architecture

The system is structured into layers that transition from the external communication protocols down to the x64dbg SDK calls.

**Natural Language to Code Entity Mapping**
The following diagram illustrates how external MCP requests are routed through the system's core components.

```mermaid
graph TD
    subgraph "External Space (MCP Client)"
        Client["AI Agent / IDE"]
    end

    subgraph "Communication Layer"
        HttpServer["MCP::MCPHttpServer"]
        SSE["Server-Sent Events (SSE)"]
    end

    subgraph "Core Infrastructure"
        Dispatcher["MCP::MethodDispatcher"]
        ToolReg["MCP::MCPToolRegistry"]
        Perms["MCP::PermissionChecker"]
    end

    subgraph "Business & Handler Layer"
        Handler["MCP::DebugHandler / MCP::DumpHandler"]
        Manager["MCP::DebugController / MCP::DumpManager"]
    end

    Client -->|POST /message| HttpServer
    HttpServer -->|JSON-RPC| Dispatcher
    Dispatcher -->|Validate| Perms
    Dispatcher -->|Lookup| ToolReg
    Dispatcher -->|Invoke| Handler
    Handler -->|Execute| Manager
    Manager -->|SDK Calls| x64dbg["x64dbg Engine"]
```
Sources: [src/PluginEntry.cpp:1-22](), [README.md:11-30](), [CHANGELOG.md:138-144]()

### Major Subsystems

#### 1. Core Infrastructure
The core layer manages the lifecycle of the plugin and the dispatching of requests. The `MethodDispatcher` [src/PluginEntry.cpp:3]() acts as the central hub, routing JSON-RPC calls to the appropriate handlers after verifying permissions via the `PermissionChecker` [src/PluginEntry.cpp:4]().

#### 2. Business Logic & Handlers
Functionality is divided into specialized managers (e.g., `DumpManager`, `MemoryManager`) that interact directly with the x64dbg SDK [CHANGELOG.md:111-112](). Handlers (e.g., `DumpHandler`, `RegisterHandler`) act as adapters, translating JSON parameters into manager calls [src/PluginEntry.cpp:9-20]().

#### 3. Communication Layer
The plugin primarily uses an HTTP server with Server-Sent Events (SSE) via `MCPHttpServer` [src/PluginEntry.cpp:46]() to maintain a persistent, bidirectional link with MCP clients [README.md:17]().

**System Component Interaction**
This diagram maps the logical flow of a "Dump Module" request to the specific code entities involved.

```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as MCP::MCPHttpServer
    participant D as MCP::MethodDispatcher
    participant H as MCP::DumpHandler
    participant M as MCP::DumpManager
    participant X as x64dbg SDK

    C->>S: POST /message (dump.module)
    S->>D: Dispatch("dump.module", params)
    D->>H: HandleRequest(params)
    H->>M: DumpModule(moduleBase)
    M->>X: DbgMemRead / ScyllaRebuildImports
    X-->>M: Raw Data / Success
    M-->>H: DumpResult
    H-->>D: JSON Response
    D-->>S: JSON-RPC Result
    S-->>C: HTTP 200 OK
```
Sources: [src/PluginEntry.cpp:21](), [CHANGELOG.md:85-112](), [README.md:27-29]()

### Detailed Documentation Sections

*   **[Getting Started](#1.1)**: Instructions for building the plugin using `build.bat` or `CMake`, and installing the resulting `.dp64` or `.dp32` files into the x64dbg `plugins` directory.
*   **[Configuration Reference](#1.2)**: Details on managing `config.json`, including server settings (address/port) and the permission-based access control system.

Sources: [README.md:78-115](), [README.md:168-196](), [src/PluginEntry.cpp:71-92]()

---

