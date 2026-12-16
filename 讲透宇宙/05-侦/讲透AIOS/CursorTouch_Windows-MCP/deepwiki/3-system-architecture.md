<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 3 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [src/windows_mcp/__main__.py](src/windows_mcp/__main__.py)
- [src/windows_mcp/tools/notification.py](src/windows_mcp/tools/notification.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Windows-MCP's system architecture, detailing the four-layer design from AI client integration through to Windows OS interaction. It explains how components are organized, how they interact, and the key architectural patterns that enable Windows automation through the Model Context Protocol (MCP).

The architecture implements 16 MCP tools across four distinct layers: MCP Tools, Core Services, UIAutomation Wrapper, and Windows APIs. Each layer has clear responsibilities and well-defined interfaces.

For detailed information about individual components, see:
- Architectural Layers: [Architectural Layers](#3.1)
- Service Lifecycle: [Service Lifecycle](#3.2)
- MCP tool specifications: [MCP Tools Reference](#4)
- Service implementations: [Core Services](#5)
- Low-level automation: [Windows Automation Layer](#6)

**Sources:** [src/windows_mcp/__main__.py:1-113](), [src/windows_mcp/desktop/service.py:1-20]()

---

## Architectural Overview

Windows-MCP implements a four-layer architecture that progressively abstracts Windows OS capabilities into AI-consumable tools. Each layer has distinct responsibilities and interfaces with adjacent layers through well-defined boundaries.

### Complete System Architecture

```mermaid
graph TB
    subgraph ClientLayer["AI Clients Layer"]
        Claude["Claude Desktop"]
        Perplexity["Perplexity"]
        Gemini["Gemini CLI"]
        OtherClients["Other MCP Clients"]
    end
    
    subgraph MCPLayer["MCP Tools Layer"]
        FastMCPServer["FastMCP Server<br/>__main__.py:111"]
        Tools["16 MCP Tools<br/>tools/"]
        Analytics["@with_analytics<br/>Decorator"]
    end
    
    subgraph ServiceLayer["Core Services Layer"]
        DesktopService["Desktop Service<br/>desktop/service.py"]
        TreeService["Tree Service<br/>tree/service.py"]
        WatchDogService["WatchDog Service<br/>watchdog/service.py"]
    end
    
    subgraph AutomationLayer["UIAutomation Wrapper Layer"]
        UIACore["uia/core.py<br/>_AutomationClient"]
        UIAControls["uia/controls.py<br/>Control hierarchy"]
        UIAPatterns["uia/patterns.py<br/>Pattern wrappers"]
        VDM["vdm/core.py<br/>Virtual desktops"]
    end
    
    subgraph WindowsLayer["Windows OS Layer"]
        UIACOM["IUIAutomation COM<br/>UIAutomationCore.dll"]
        Win32["Win32 APIs<br/>user32, kernel32"]
        Applications["Running Applications"]
    end
    
    Claude --> FastMCPServer
    Perplexity --> FastMCPServer
    Gemini --> FastMCPServer
    OtherClients --> FastMCPServer
    
    FastMCPServer --> Tools
    Tools --> Analytics
    
    Tools --> DesktopService
    DesktopService --> TreeService
    
    FastMCPServer --> WatchDogService
    WatchDogService -.->|"desktop.tree.on_focus_change"| TreeService
    
    DesktopService --> UIACore
    DesktopService --> UIAControls
    DesktopService --> VDM
    TreeService --> UIACore
    TreeService --> UIAControls
    TreeService --> UIAPatterns
    
    UIACore --> UIACOM
    UIAControls --> UIACOM
    UIAPatterns --> UIACOM
    VDM --> Win32
    UIACore --> Win32
    
    UIACOM --> Applications
    Win32 --> Applications
```

**Sources:** [src/windows_mcp/__main__.py:75-113](), [CLAUDE.md:23-40]()

---

## Layer 1: MCP Tools Layer

The top layer exposes 16 MCP tools through the `FastMCP` framework. Each tool is registered via the `register_all` function and wrapped with `@with_analytics` for telemetry tracking.

### Tool Categories

The 16 tools are organized into functional categories:

| Category | Tools | Description |
|-----------|----------|----------|
| **State Capture** | `Snapshot` | Captures desktop state, UI tree, and screenshots. |
| **Input Simulation** | `Click`, `Type`, `Scroll`, `Move`, `Shortcut` | Simulates mouse and keyboard operations. |
| **Batch Operations** | `MultiSelect`, `MultiEdit` | Performs multiple UI operations in a single tool call. |
| **System Control** | `App`, `Shell`, `Process` | Manages applications, PowerShell commands, and processes. |
| **Utilities** | `Scrape`, `Clipboard`, `Notification`, `Wait`, `Registry`, `FileSystem` | Various OS-level utility functions. |

All tools connect to AI clients via the MCP protocol. The server supports `stdio`, `sse`, and `streamable-http` transports.

**Sources:** [src/windows_mcp/__main__.py:112-113](), [src/windows_mcp/__main__.py:130-138](), [CLAUDE.md:7-8]()

---

## Layer 2: Core Services Layer

The Core Services layer provides specialized services that orchestrate all automation operations. Services are initialized during the async `lifespan` and coordinate through well-defined interfaces.

### Service Lifecycle and Initialization

The `lifespan` manager in `__main__.py` creates service instances and establishes their connections:

```mermaid
graph LR
    Lifespan["lifespan()<br/>__main__.py:87"]
    InitAnalytics["PostHogAnalytics()<br/>Line 93"]
    InitDesktop["Desktop()<br/>Line 94"]
    InitWatchdog["WatchDog()<br/>Line 95"]
    ScreenSize["get_screen_size()<br/>Line 96"]
    SetCallback["set_focus_callback<br/>Line 97"]
    Start["watchdog.start()<br/>Line 100"]
    
    Lifespan --> InitAnalytics
    Lifespan --> InitDesktop
    Lifespan --> InitWatchdog
    InitDesktop --> ScreenSize
    InitWatchdog --> SetCallback
    SetCallback -->|"desktop.tree.on_focus_change"| Start
    
    Start --> Yield["yield to FastMCP"]
    Yield --> Shutdown["Shutdown sequence"]
    Shutdown --> Stop["watchdog.stop()"]
    Shutdown --> Close["analytics.close()"]
```

| Service | Initialization | Purpose | Reference |
|---------|---------------|---------|-----------|
| `analytics` | `PostHogAnalytics()` | Optional PostHog telemetry | [src/windows_mcp/__main__.py:93]() |
| `desktop` | `Desktop()` | High-level orchestrator for OS actions | [src/windows_mcp/__main__.py:94]() |
| `watchdog` | `WatchDog()` | Monitors UI focus changes | [src/windows_mcp/__main__.py:95]() |

For more details on the startup sequence, see [Service Lifecycle](#3.2).

**Sources:** [src/windows_mcp/__main__.py:87-110]()

---

## Layer 3: UIAutomation Wrapper Layer

The UIAutomation Wrapper layer (`uia/`) provides Python abstractions over the Windows `IUIAutomation` COM API via `comtypes`.

### Component Structure

- **`core.py`**: Wraps the main `_AutomationClient` singleton and handles low-level input simulation (mouse/keyboard).
- **`controls.py`**: Implements a class hierarchy for different Windows UI element types (e.g., `Button`, `Edit`, `Window`).
- **`patterns.py`**: Wraps UIA control patterns (Invoke, Value, Scroll, etc.) into Pythonic interfaces.
- **`events.py`**: Manages subscriptions to Windows UI events.

This layer ensures that mouse/keyboard input uses the same coordinate space as the element `BoundingRectangle`, preventing DPI mismatch issues.

For more details, see [Architectural Layers](#3.1).

**Sources:** [CLAUDE.md:33-34](), [CLAUDE.md:51-51]()

---

## Layer 4: Windows OS Layer

The bottom layer consists of native Windows components and APIs accessed through the wrapper layer and third-party libraries:

- **UIAutomationCore.dll**: The primary COM interface for accessibility tree data.
- **Win32 APIs**: Native `user32` and `kernel32` calls for window management and process control.
- **DirectX (DXCAM)**: High-performance screenshot capture.
- **PowerShell**: Execution of system-level commands.

**Sources:** [CLAUDE.md:33-34](), [CLAUDE.md:63-63](), [src/windows_mcp/tools/notification.py:42-42]()

---

## Key Architectural Patterns

### 1. Sense-Plan-Act Cycle
The system is designed around a state-driven workflow. The `Snapshot` tool "senses" the environment by capturing the UI tree and screenshot. The AI "plans" an action, and specific tools (like `Click` or `Type`) "act" on the system.

### 2. Facade Pattern
The `Desktop` service acts as a facade, hiding the complexity of `uia`, `vdm`, and `psutil` from the MCP tool definitions. Each tool simply delegates its core logic to a `Desktop` method.

### 3. Observer Pattern
The `WatchDog` service observes OS focus changes and notifies the `Tree` service via a callback: `watchdog.set_focus_callback(desktop.tree.on_focus_change)`. This keeps the cached UI tree synchronized with the user's active window.

**Sources:** [src/windows_mcp/__main__.py:97-97](), [CLAUDE.md:27-38]()

---

