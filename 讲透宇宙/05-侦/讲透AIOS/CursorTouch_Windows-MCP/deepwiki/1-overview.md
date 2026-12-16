<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [manifest.json](manifest.json)
- [pyproject.toml](pyproject.toml)

</details>



Windows-MCP is a lightweight, open-source Model Context Protocol (MCP) server that bridges AI agents with the Windows operating system. It enables LLMs to perform complex desktop automation tasks including file navigation, application control, UI interaction, and system management.

The server is built using the `FastMCP` framework [src/windows_mcp/__main__.py:72](), exposing 17 specialized tools that allow agents to interact with Windows as a human user would, but with the speed and precision of native APIs.

## Key Features

-   **Native Windows Integration**: Directly interacts with Windows UI elements, manages application lifecycles, and simulates precise user input via UI Automation (UIA) COM APIs.
-   **Vision-Optional Interaction**: Unlike many automation tools that rely solely on screenshots and computer vision, Windows-MCP extracts structural UI data (labels, roles, coordinates), allowing it to work with any LLM regardless of its vision capabilities [README.md:52-54]().
-   **High-Performance State Capture**: Provides a `Snapshot` tool for deep structural analysis and a `Screenshot` tool for fast visual context, with typical latencies between 0.2 and 0.9 seconds [README.md:64-66]().
-   **Browser DOM Extraction**: Includes a specialized `use_dom=True` mode for web automation that filters out browser chrome (tabs, address bars) to focus exclusively on web page content [README.md:67-69]().
-   **Lightweight Architecture**: Minimal dependencies and easy setup using the `uv` package manager [README.md:58-59]().

**Sources:** [README.md:24-69](), [src/windows_mcp/__main__.py:72]()

## System Architecture

Windows-MCP follows a four-layered architecture designed to abstract complex Windows COM APIs into simple, high-level tools for AI agents.

### Layered Architecture Diagram

```mermaid
graph TB
    subgraph "Layer 1: MCP Protocol Layer"
        FastMCP["FastMCP Server<br/>src/windows_mcp/__main__.py"]
        Tools["17 MCP Tools<br/>@mcp.tool decorators"]
    end
    
    subgraph "Layer 2: Core Service Layer"
        Desktop["Desktop Service<br/>src/windows_mcp/desktop/service.py"]
        Tree["Tree Service<br/>src/windows_mcp/tree/service.py"]
        WatchDog["WatchDog Service<br/>src/windows_mcp/watchdog/service.py"]
        Analytics["Analytics Service<br/>src/windows_mcp/analytics.py"]
    end
    
    subgraph "Layer 3: UIA Wrapper Layer"
        UIA_Core["uia/core.py<br/>_AutomationClient singleton"]
        UIA_Controls["uia/controls.py<br/>Control class hierarchy"]
        UIA_Patterns["uia/patterns.py<br/>COM Pattern Wrappers"]
        VDM["vdm/core.py<br/>Virtual Desktop Manager"]
    end
    
    subgraph "Layer 4: OS API Layer"
        COM["IUIAutomation COM API<br/>via comtypes"]
        Win32["Win32 APIs<br/>user32.dll, kernel32.dll"]
        Registry["Windows Registry"]
    end
    
    Tools --> Desktop
    Desktop --> Tree
    Desktop --> UIA_Core
    Tree --> UIA_Controls
    WatchDog --> UIA_Core
    UIA_Core --> COM
    UIA_Controls --> COM
    UIA_Patterns --> COM
    VDM --> Registry
```

**Sources:** [src/windows_mcp/__main__.py:48-746](), [src/windows_mcp/desktop/service.py:1-30](), [src/windows_mcp/tree/service.py:1-20](), [src/windows_mcp/uia/core.py:1-50]()

## Tool Categories

The server exposes 17 tools [src/windows_mcp/__main__.py:74-746]() categorized by their function:

| Category | Tools | Purpose |
| :--- | :--- | :--- |
| **State Capture** | `Snapshot`, `Screenshot` | Capture UI trees, window states, and desktop images [src/windows_mcp/__main__.py:179-335](). |
| **Input Simulation** | `Click`, `Type`, `Scroll`, `Move`, `Shortcut` | Simulate mouse and keyboard actions [src/windows_mcp/__main__.py:337-495](). |
| **Batch Ops** | `MultiSelect`, `MultiEdit` | Perform multiple clicks or text entries in one call [src/windows_mcp/__main__.py:497-575](). |
| **App & Process** | `App`, `Process`, `PowerShell` | Launch apps, manage processes, and run shell commands [src/windows_mcp/__main__.py:74-177](). |
| **Utilities** | `Scrape`, `Clipboard`, `Notification`, `Wait`, `Registry`, `FileSystem` | Misc. tasks like web scraping, file IO, and registry edits [src/windows_mcp/__main__.py:577-746](). |

**Sources:** [manifest.json:69-108](), [src/windows_mcp/__main__.py:74-746]()

## Service Lifecycle and Data Flow

The server uses an asynchronous `lifespan` context manager [src/windows_mcp/__main__.py:48-69]() to initialize core services. This ensures that the `WatchDog` monitoring thread is active and the `Desktop` orchestrator is ready before the first tool call.

### Natural Language to Code Entity Mapping: Snapshot Flow

This diagram traces how a natural language request from an AI agent ("Take a snapshot") maps to specific code entities and data structures.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Main as "src/windows_mcp/__main__.py"
    participant Desktop as "src/windows_mcp/desktop/service.py"
    participant Tree as "src/windows_mcp/tree/service.py"
    participant UIA as "src/windows_mcp/uia/core.py"

    Note over Agent, UIA: Natural Language: "Show me what's on my screen"
    Agent->>Main: state_tool(use_vision=True)
    Main->>Desktop: Desktop.get_state()
    Desktop->>Tree: Tree.get_state()
    Tree->>UIA: _AutomationClient.get_root_element()
    UIA-->>Tree: IUIAutomationElement
    Tree-->>Desktop: TreeState (InteractiveNodes)
    Desktop-->>Main: DesktopState (Window objects + Image)
    Main-->>Agent: JSON-formatted state + Screenshot
```

**Sources:** [src/windows_mcp/__main__.py:179-280](), [src/windows_mcp/desktop/service.py:100-150](), [src/windows_mcp/tree/service.py:50-80]()

### Natural Language to Code Entity Mapping: Input Simulation

This diagram shows how a request to "Click the Start button" is resolved through the system's coordinate and label resolution logic.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Main as "src/windows_mcp/__main__.py"
    participant Desktop as "src/windows_mcp/desktop/service.py"
    participant UIA as "src/windows_mcp/uia/core.py"

    Note over Agent, UIA: Natural Language: "Click the 'Start' button"
    Agent->>Main: click_tool(label="Start")
    Main->>Desktop: Desktop.click(label="Start")
    Desktop->>Desktop: _resolve_label_to_coords("Start")
    Desktop->>UIA: _AutomationClient.mouse_click(x, y)
    UIA->>UIA: SendInput (Win32 API)
    UIA-->>Agent: "Clicked at [x, y]"
```

**Sources:** [src/windows_mcp/__main__.py:337-375](), [src/windows_mcp/desktop/service.py:160-190](), [src/windows_mcp/uia/core.py:200-230]()

## Operating Modes

Windows-MCP supports two distinct operation modes determined by environment variables [src/windows_mcp/__main__.py:784-815]():

1.  **Local Mode**: The default mode where the server runs directly on a Windows machine. It communicates via `stdio` [src/windows_mcp/__main__.py:794](), `sse`, or `streamable-http` transports.
2.  **Remote Mode**: Triggered by setting `MODE=remote` [src/windows_mcp/__main__.py:784](). In this mode, the server acts as a proxy for the `windowsmcp.io` platform, requiring an `API_KEY` and `SANDBOX_ID` to control remote Windows instances.

**Sources:** [README.md:320-379](), [src/windows_mcp/__main__.py:783-815]()

## Security and Safety

-   **Anonymized Telemetry**: Basic usage data is collected via PostHog to improve the server. This can be disabled by setting `ANONYMIZED_TELEMETRY=false` [manifest.json:40-46]().
-   **Execution Environment**: It is recommended to run Windows-MCP within a Virtual Machine or Windows Sandbox for high-risk automation tasks [README.md:1100-1120]().
-   **PowerShell Safety**: The `PowerShell` tool provides full system access; users should exercise caution when granting agents access to this tool [manifest.json:75-77]().

**Sources:** [manifest.json:32-46](), [src/windows_mcp/analytics.py:1-20]()

---

