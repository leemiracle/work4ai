<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 14 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [manifest.json](manifest.json)
- [src/windows_mcp/__main__.py](src/windows_mcp/__main__.py)
- [src/windows_mcp/tools/notification.py](src/windows_mcp/tools/notification.py)
- [src/windows_mcp/tree/service.py](src/windows_mcp/tree/service.py)
- [src/windows_mcp/uia/core.py](src/windows_mcp/uia/core.py)
- [uv.lock](uv.lock)

</details>



This glossary provides definitions for codebase-specific terms, jargon, and domain concepts used within the Windows-MCP project. It is intended to help onboarding engineers navigate the intersection of the Model Context Protocol (MCP) and the Windows UI Automation (UIA) framework.

## Core Concepts

### Model Context Protocol (MCP)
The architectural standard that enables AI models (LLMs) to interact with external tools and data sources. In this codebase, the server implementation uses the `FastMCP` framework [src/windows_mcp/__main__.py:3-3]() to expose Windows OS capabilities as structured tools.

### UI Automation (UIA)
The Microsoft framework used to provide programmatic access to UI elements on the Windows desktop. The codebase wraps the native COM-based `IUIAutomation` interface [src/windows_mcp/uia/core.py:71-74]() to enable discovery and interaction with applications.

### Single-Threaded Apartment (STA)
A COM threading model where all calls to a component must occur on the same thread that initialized it. The `Tree` service processes windows sequentially [src/windows_mcp/tree/service.py:138-145]() to avoid deadlocks caused by cross-apartment marshaling when interacting with UIA.

---

## Technical Terms & Code Entities

### Analytics Decorator (`@with_analytics`)
A Python decorator used to wrap MCP tool functions. it captures anonymized telemetry (tool name and success/failure) via PostHog [src/windows_mcp/analytics.py:7-7](). It is applied to tools during registration [src/windows_mcp/tools/notification.py:23-23]().

### Automation Client (`_AutomationClient`)
A singleton class that manages the lifecycle of the `IUIAutomation` COM object. It performs `CoInitialize` and retrieves the `RawViewWalker` used for tree traversal [src/windows_mcp/uia/core.py:52-77]().

### Bounding Box (`BoundingBox`)
A data structure representing the rectangular area of a UI element (top, left, bottom, right, width, height) [src/windows_mcp/tree/views.py:4-4](). It is used for coordinate resolution during mouse actions like `Click` or `Move`.

### Cache Request (`CacheRequestFactory`)
A utility to optimize UIA performance by pre-fetching multiple properties and patterns in a single COM round-trip [src/windows_mcp/tree/cache_utils.py:5-5](). This significantly reduces the latency of building the UI tree.

### Desktop Service (`Desktop`)
The high-level orchestrator class that serves as the primary interface for all MCP tools. It manages window state, input simulation, and coordinates with the `Tree` service [src/windows_mcp/desktop/service.py:83-83]().

### DOM Mode (`use_dom`)
A specialized state-capture mode that focuses on web content within browsers (Chrome, Edge, Firefox). When enabled, the `Tree` service extracts the internal document structure, filtering out browser chrome (address bars, tabs) for cleaner LLM context [src/windows_mcp/tree/service.py:56-70]().

### Semantic Node (`SemanticNode`)
A hierarchical representation of the UI that prunes "structural" or "informative" noise (like container panes) to provide the LLM with a cleaner, action-oriented view of interactive elements [src/windows_mcp/tree/views.py:4-4]().

### WatchDog
A background service that monitors Windows OS events, specifically focus changes. It triggers callbacks to update the internal `Tree` state when a user or the agent switches active windows [src/windows_mcp/watchdog/service.py:85-85]().

---

## System Mappings

### Natural Language to Code Entity Space
The following diagram illustrates how high-level system concepts map to specific classes and files within the codebase.

**System Concept Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["UI Interaction"]
        B["State Capture"]
        C["Background Monitoring"]
        D["System Integration"]
    end

    subgraph "Code Entity Space"
        A1["Desktop Class"]
        A2["uia/controls.py"]
        B1["Tree Service"]
        B2["TreeState Model"]
        C1["WatchDog Service"]
        D1["FastMCP Instance"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    D --> D1
```
**Sources:** [src/windows_mcp/desktop/service.py:83-83](), [src/windows_mcp/tree/service.py:43-43](), [src/windows_mcp/watchdog/service.py:85-85](), [src/windows_mcp/__main__.py:111-111]().

### Tool Execution Flow
This diagram shows the path from an MCP Tool request (Natural Language Space) to the underlying Windows API calls (Code Entity Space).

**Tool Flow Mapping**
```mermaid
sequenceDiagram
    participant LLM as "MCP Client (Claude)"
    participant Tool as "tools/snapshot.py"
    participant Service as "desktop/service.py"
    participant UIA as "uia/core.py"
    participant WinAPI as "Windows OS (COM)"

    LLM->>Tool: Call "Snapshot"
    Tool->>Service: desktop.get_state()
    Service->>UIA: _AutomationClient.instance()
    UIA->>WinAPI: IUIAutomation::GetRootElement()
    WinAPI-->>UIA: Raw Element Pointer
    UIA-->>Service: Control Object
    Service-->>Tool: TreeState Data
    Tool-->>LLM: JSON/Image Response
```
**Sources:** [src/windows_mcp/tools/snapshot.py:1-20](), [src/windows_mcp/desktop/service.py:83-100](), [src/windows_mcp/uia/core.py:52-77]().

---

## Environment Variables Reference

| Variable | Default | Description |
| :--- | :--- | :--- |
| `ANONYMIZED_TELEMETRY` | `true` | Toggles PostHog analytics tracking [src/windows_mcp/__main__.py:92-93](). |
| `WINDOWS_MCP_DEBUG` | `false` | Enables verbose logging for troubleshooting [src/windows_mcp/config.py:2-2](). |
| `WINDOWS_MCP_PROFILE_SNAPSHOT` | `false` | Enables per-stage timing logs for tree capture [src/windows_mcp/tree/service.py:21-23](). |
| `WINDOWS_MCP_SCREENSHOT_BACKEND` | `auto` | Selects the capture engine (DXGI, MSS, or Pillow) [manifest.json:54-60](). |

**Sources:** [src/windows_mcp/__main__.py:92-109](), [src/windows_mcp/tree/service.py:21-23](), [manifest.json:30-37]().