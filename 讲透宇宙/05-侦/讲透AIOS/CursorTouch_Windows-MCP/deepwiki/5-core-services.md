<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 5 Core Services · fetched 2026-11-16 -->

# Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [src/windows_mcp/__main__.py](src/windows_mcp/__main__.py)
- [src/windows_mcp/tools/notification.py](src/windows_mcp/tools/notification.py)

</details>



This page provides an overview of the core service layer that sits between the MCP tool interface and the Windows automation APIs. The core services implement the primary business logic for desktop automation, state capture, and event monitoring.

For detailed documentation of individual services, see:
- [MCP Server Core](#5.1) — FastMCP implementation, tool registration, and transport handling.
- [Desktop Service](#5.2) — High-level orchestrator for window management and input simulation.
- [Tree Service](#5.3) — UI element tree traversal and DOM extraction.
- [WatchDog Service](#5.4) — Background UI monitoring and focus tracking.
- [Analytics and Telemetry](#5.5) — PostHog integration and the `@with_analytics` pattern.

## Service Architecture

The core services layer consists of components that work together to provide Windows automation capabilities:

**MCP Server Core** (`FastMCP` instance in [src/windows_mcp/__main__.py:111]()) - The FastMCP server that registers tools via `register_all` [src/windows_mcp/__main__.py:112](), manages the async lifespan (initialization/cleanup), and routes tool invocations.

**Desktop Service** (`Desktop` class in [src/windows_mcp/desktop/service.py]()) - The primary orchestrator that coordinates operations including window management, screenshots, and input simulation. It is initialized during the server lifespan [src/windows_mcp/__main__.py:94]().

**Tree Service** (`Tree` class in [src/windows_mcp/tree/service.py]()) - Specialized component responsible for traversing the UI Automation element tree, extracting browser DOM content, and identifying interactive elements. It is owned by the Desktop service [src/windows_mcp/desktop/service.py:72]().

**WatchDog Service** (`WatchDog` class in [src/windows_mcp/watchdog/service.py]()) - Background monitoring system that listens for UI focus changes and triggers callbacks in the Tree Service [src/windows_mcp/__main__.py:97]() to maintain state consistency.

**Sources:**
- [src/windows_mcp/__main__.py:87-113]()
- [src/windows_mcp/desktop/service.py:69-73]()

### Component Initialization

**Diagram: Service Initialization Sequence**

```mermaid
graph TB
    subgraph "Main_Entry_Point"
        main["main() [__main__.py:186]"]
        build_mcp["_build_mcp() [__main__.py:75]"]
    end
    
    subgraph "Async_Lifespan_Startup [__main__.py:87]"
        InitAnalytics["analytics = PostHogAnalytics() [__main__.py:93]"]
        InitDesktop["desktop = Desktop() [__main__.py:94]"]
        InitWatchDog["watchdog = WatchDog() [__main__.py:95]"]
        SetCallback["watchdog.set_focus_callback(desktop.tree.on_focus_change) [__main__.py:97]"]
        StartWatchDog["watchdog.start() [__main__.py:100]"]
    end
    
    subgraph "Service_Construction"
        Desktop_ctor["Desktop.__init__ [desktop/service.py:69]"]
        Tree_ctor["Tree.__init__ [tree/service.py:21]"]
    end
    
    main --> build_mcp
    build_mcp --> InitAnalytics
    InitAnalytics --> InitDesktop
    InitDesktop --> Desktop_ctor
    Desktop_ctor --> Tree_ctor
    Tree_ctor --> InitWatchDog
    InitWatchDog --> SetCallback
    SetCallback --> StartWatchDog
```

**Sources:**
- [src/windows_mcp/__main__.py:75-113]()
- [src/windows_mcp/desktop/service.py:69-73]()

## Service Interaction Patterns

### Tool Invocation Flow

MCP tools follow a delegation pattern where the tool function (registered via `register_all`) calls methods on the `Desktop` service.

**Diagram: Tool-to-Service Mapping**

```mermaid
graph LR
    subgraph "MCP_Tool_Layer"
        notif_tool["notification_tool [tools/notification.py:24]"]
    end
    
    subgraph "Desktop_Service_Layer"
        send_notif["Desktop.send_notification [desktop/service.py]"]
    end
    
    subgraph "Code_Entity_Space"
        register_fn["register_all() [tools/__init__.py]"]
        desktop_inst["_get_desktop() [__main__.py:29]"]
    end
    
    notif_tool --> desktop_inst
    desktop_inst --> send_notif
    register_fn --> notif_tool
```

**Sources:**
- [src/windows_mcp/tools/notification.py:11-45]()
- [src/windows_mcp/__main__.py:29-30]()
- [src/windows_mcp/__main__.py:112-112]()

### Service Lifecycle

The MCP server uses an async lifespan context manager to control service initialization and cleanup. This ensures that background threads (like WatchDog) and telemetry connections (PostHog) are properly closed.

**Table: Lifecycle Management**

| Phase | Action | Code Reference |
| :--- | :--- | :--- |
| **Startup** | Initialize `PostHogAnalytics` if `ANONYMIZED_TELEMETRY` is enabled. | [src/windows_mcp/__main__.py:92-93]() |
| **Startup** | Instantiate `Desktop` and `WatchDog` services. | [src/windows_mcp/__main__.py:94-95]() |
| **Startup** | Start the `WatchDog` background monitoring thread. | [src/windows_mcp/__main__.py:100-100]() |
| **Shutdown** | Stop the `WatchDog` thread. | [src/windows_mcp/__main__.py:106-107]() |
| **Shutdown** | Close the `analytics` client connection. | [src/windows_mcp/__main__.py:108-109]() |

**Sources:**
- [src/windows_mcp/__main__.py:87-110]()

## Transport and Middleware

The MCP Server Core supports multiple transport layers and includes specific middleware for web-based clients:

*   **Transports**: Supports `stdio`, `sse`, and `streamable-http` [src/windows_mcp/__main__.py:130-133]().
*   **CORS Middleware**: Configured for HTTP-based transports to allow cross-origin requests from browser-based MCP clients [src/windows_mcp/__main__.py:41]().
*   **Options Middleware**: Intercepts `OPTIONS` preflight requests and returns `200 OK` [src/windows_mcp/__main__.py:45-72]().

**Sources:**
- [src/windows_mcp/__main__.py:37-72]()
- [src/windows_mcp/__main__.py:130-138]()

## Analytics and Telemetry

The system includes optional telemetry powered by PostHog. This is integrated using the `@with_analytics` decorator pattern [src/windows_mcp/tools/notification.py:23](), which tracks tool usage without capturing sensitive arguments or outputs.

*   **Toggle**: Controlled via the `ANONYMIZED_TELEMETRY` environment variable [src/windows_mcp/__main__.py:92]().
*   **Scope**: Only tracks tool names and execution success/failure [CLAUDE.md:39]().

**Sources:**
- [src/windows_mcp/__main__.py:92-93]()
- [src/windows_mcp/tools/notification.py:23-23]()
- [CLAUDE.md:39-39]()

---

