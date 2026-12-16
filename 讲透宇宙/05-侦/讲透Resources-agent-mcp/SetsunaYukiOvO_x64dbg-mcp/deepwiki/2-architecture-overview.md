<!-- source: DeepWiki mcp.deepwiki.com · repo SetsunaYukiOvO/x64dbg-mcp · page 2 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PluginEntry.cpp](src/PluginEntry.cpp)
- [src/core/MethodDispatcher.cpp](src/core/MethodDispatcher.cpp)

</details>



The **x64dbg-mcp** plugin follows a strictly layered architecture designed to bridge the gap between modern AI-driven Model Context Protocol (MCP) clients and the low-level x64dbg debugger SDK. The system transforms high-level JSON-RPC requests into precise debugger actions, ensuring thread safety and permission validation at every step.

### Layered Hierarchy

The architecture is divided into five primary layers:

1.  **Plugin Entry & Lifecycle**: Manages the integration with the x64dbg plugin system, handling exports like `pluginit` and `plugsetup`.
2.  **Communication Layer**: Handles external connectivity via HTTP/SSE or raw TCP.
3.  **Core Infrastructure**: Provides the "brain" of the plugin, including the JSON-RPC dispatcher, permission checking, and MCP registries.
4.  **Handler Layer**: Translates JSON-RPC parameters into C++ types and delegates to the business logic.
5.  **Business Logic Layer**: Wraps the x64dbg SDK (`_dbgfunctions.h`, etc.) into high-level manager classes.

### Request Flow Diagram

The following diagram illustrates how a request (e.g., `memory.read`) flows from an external MCP client through the system to the x64dbg engine and back.

**Data Flow: Client Request to Debugger Execution**
```mermaid
graph TD
    subgraph "External Space"
        Client["MCP Client (Claude/VSCode)"]
    end

    subgraph "Communication Layer"
        HTTPServer["MCPHttpServer (POST /message)"]
        SSE["SSE Stream (Notifications)"]
    end

    subgraph "Core Infrastructure"
        Parser["JSONRPCParser"]
        Dispatcher["MethodDispatcher"]
        Perms["PermissionChecker"]
    end

    subgraph "Handler Layer"
        MemHandler["MemoryHandler::Read"]
    end

    subgraph "Business Logic Layer"
        MemMgr["MemoryManager::Read"]
        SDK["x64dbg SDK (DbgMemRead)"]
    end

    Client -->|JSON-RPC| HTTPServer
    HTTPServer --> Parser
    Parser --> Dispatcher
    Dispatcher -->|Check| Perms
    Dispatcher --> MemHandler
    MemHandler --> MemMgr
    MemMgr --> SDK
    SDK --> MemMgr
    MemMgr -->|Bytes| MemHandler
    MemHandler -->|Hex String| Dispatcher
    Dispatcher --> HTTPServer
    HTTPServer -->|JSON Response| Client
```
**Sources:** [src/communication/MCPHttpServer.cpp:1-50](), [src/core/MethodDispatcher.cpp:31-54](), [src/handlers/MemoryHandler.cpp:10-30]()

### Component Mapping

This diagram maps high-level architectural concepts to the specific code entities that implement them.

**Architecture to Code Mapping**
```mermaid
classDiagram
    class "Plugin Entry" {
        PluginEntry.cpp
        pluginit()
        plugsetup()
    }
    class "Core Infrastructure" {
        MethodDispatcher
        PermissionChecker
        MCPToolRegistry
    }
    class "Business Logic" {
        DebugController
        MemoryManager
        DumpManager
    }
    class "Communication" {
        MCPHttpServer
        TCPServer
    }

    "Plugin Entry" ..> "Communication" : Starts/Stops
    "Communication" ..> "Core Infrastructure" : Dispatches to
    "Core Infrastructure" ..> "Business Logic" : Handlers call
```
**Sources:** [src/PluginEntry.cpp:94-124](), [src/core/MethodDispatcher.cpp:74-108](), [src/business/DebugController.cpp:1-20]()

---

### Subsystems

#### 2.1 Plugin Entry Point and Lifecycle
The entry point manages the plugin's visibility within x64dbg. It initializes the `ConfigManager` [src/PluginEntry.cpp:104-105](), sets up the UI menus [src/PluginEntry.cpp:51-58](), and hooks into debugger events like `CB_Breakpoint` and `CB_Exception` [src/PluginEntry.cpp:149-185](). It is responsible for starting the `MCPHttpServer` either manually via the menu or automatically based on configuration.

For details, see [Plugin Entry Point and Lifecycle](#2.1).

#### 2.2 Core Infrastructure
The core layer contains the logic for routing and validation. The `MethodDispatcher` [src/core/MethodDispatcher.cpp:9-12]() maintains a registry of all available JSON-RPC methods. Before any method is executed, the `PermissionChecker` [src/core/MethodDispatcher.cpp:36-38]() verifies that the operation is allowed under the current security policy (e.g., blocking memory writes or script execution). This layer also manages the `MCPToolRegistry`, which exposes the plugin's capabilities to LLMs in a standardized format.

For details, see [Core Infrastructure](#2.2).

#### Communication Layer
This layer abstracts the transport mechanism. The primary transport is `MCPHttpServer` [src/communication/MCPHttpServer.cpp](), which provides an HTTP POST endpoint for requests and a Server-Sent Events (SSE) stream for asynchronous debugger notifications (like hitting a breakpoint). A legacy `TCPServer` is also available for raw socket communication.

#### Business Logic Layer
The business layer consists of singleton "Managers" that encapsulate x64dbg SDK complexity. For example, `MemoryManager` [src/business/MemoryManager.cpp]() handles hex/base64 encoding and address parsing, while `DumpManager` [src/business/DumpManager.cpp]() implements complex multi-step workflows like OEP detection and PE import fixing.

#### Handler Layer
Handlers act as the "glue" between the JSON-RPC interface and the Business Managers. Each handler class (e.g., `DebugHandler`, `RegisterHandler`) defines a set of static methods that validate incoming JSON `params` [src/core/MethodDispatcher.cpp:138-144](), call the appropriate Manager, and package the return value into a JSON object.

---
**Sources:**
- [src/PluginEntry.cpp:1-200]()
- [src/core/MethodDispatcher.cpp:1-150]()
- [src/core/PermissionChecker.cpp:1-50]()
- [src/communication/MCPHttpServer.cpp:1-100]()

---

