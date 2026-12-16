<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 4 MCP Tools Reference · fetched 2026-11-16 -->

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manifest.json](manifest.json)
- [src/windows_mcp/tools/__init__.py](src/windows_mcp/tools/__init__.py)

</details>



This document provides comprehensive reference documentation for all MCP tools implemented in Windows-MCP. Each tool is exposed through the FastMCP server and enables AI agents to interact with the Windows operating system through specific automation capabilities.

For information about the overall system architecture and how these tools integrate with the MCP server, see [System Architecture](#3). For details about the underlying Desktop and Tree services that power these tools, see [Core Services](#5).

## Tool Categories and Overview

The Windows-MCP system implements a wide range of specialized tools registered via the `register_all` function [src/windows_mcp/tools/__init__.py:32-41](). Each tool provides specific Windows automation capabilities, ranging from high-level application management to low-level input simulation.

### Tool Organization

Tools are organized into logical modules to maintain a clean separation of concerns:

| Category | Tools | Purpose |
|----------|-------|---------|
| **Context** | `Snapshot`, `Screenshot`, `Scrape` | Capture desktop state, UI trees, and web content. |
| **Input** | `Click`, `Type`, `Scroll`, `Move`, `Shortcut` | Simulate user interactions via mouse and keyboard. |
| **Batch** | `MultiSelect`, `MultiEdit` | Perform multiple operations in a single LLM round-trip. |
| **System** | `App`, `Process`, `PowerShell`, `Shell` | Manage applications, processes, and execute commands. |
| **Utility** | `Clipboard`, `Notification`, `Wait`, `Registry`, `FileSystem` | Miscellaneous OS utilities and file management. |

### Tool Architecture Diagram

```mermaid
graph TB
    subgraph "MCP Server Layer"
        mcp["mcp: FastMCP<br/>src/windows_mcp/server/core.py"]
    end
    
    subgraph "Context Tools"
        Snapshot["Snapshot<br/>src/windows_mcp/tools/snapshot.py"]
        Screenshot["Screenshot<br/>src/windows_mcp/tools/snapshot.py"]
        Scrape["Scrape<br/>src/windows_mcp/tools/scrape.py"]
    end
    
    subgraph "Input & Batch Tools"
        Input["Click, Type, Scroll, Move, Shortcut<br/>src/windows_mcp/tools/input.py"]
        Multi["MultiSelect, MultiEdit<br/>src/windows_mcp/tools/multi.py"]
    end
    
    subgraph "System & Utility Tools"
        App["App<br/>src/windows_mcp/tools/app.py"]
        Shell["PowerShell, Shell<br/>src/windows_mcp/tools/shell.py"]
        FS["FileSystem<br/>src/windows_mcp/tools/filesystem.py"]
        Other["Process, Registry, Clipboard, Notification<br/>..."]
    end
    
    mcp --> Snapshot
    mcp --> Screenshot
    mcp --> Scrape
    mcp --> Input
    mcp --> Multi
    mcp --> App
    mcp --> Shell
    mcp --> FS
    mcp --> Other
```

Sources: [src/windows_mcp/tools/__init__.py:17-29](), [manifest.json:69-108]()

## Tool Dependencies and Data Flow

Most tools delegate their logic to the `Desktop` service, which acts as the central orchestrator for Windows interactions. Tools are registered with lazy-resolved accessors for the `Desktop` and `Analytics` services [src/windows_mcp/tools/__init__.py:32-40]().

### Tool-to-Service Mapping Diagram

```mermaid
graph TB
    subgraph "Tool Layer"
        T_Snapshot["snapshot.register()"]
        T_Input["input.register()"]
        T_App["app.register()"]
        T_FS["filesystem.register()"]
    end
    
    subgraph "Service Layer"
        DesktopSvc["Desktop Service<br/>src/windows_mcp/services/desktop.py"]
        TreeSvc["Tree Service<br/>src/windows_mcp/services/tree.py"]
        WatchDog["WatchDog Service<br/>src/windows_mcp/services/watchdog.py"]
    end
    
    subgraph "Windows API Layer"
        UIA["UI Automation<br/>src/windows_mcp/uia/core.py"]
        Win32["Win32 APIs / PyAutoGUI"]
    end
    
    T_Snapshot --> DesktopSvc
    T_Input --> DesktopSvc
    T_App --> DesktopSvc
    T_FS --> DesktopSvc
    
    DesktopSvc --> TreeSvc
    DesktopSvc --> WatchDog
    TreeSvc --> UIA
    DesktopSvc --> Win32
```

Sources: [src/windows_mcp/tools/__init__.py:32-41](), [manifest.json:19-38]()

## Detailed Tool Categories

### Context and Vision
These tools allow the LLM to "see" the current state of the Windows desktop.
*   **Screenshot**: A fast path for visual context, capturing the screen and cursor without the overhead of UI tree extraction [manifest.json:83-85]().
*   **Snapshot**: The structural path, capturing the full UI element tree, interactive element IDs, and optional DOM data for browsers [manifest.json:87-89]().
*   **Scrape**: Extracts text content from web pages using either HTTP requests or the active browser's DOM [manifest.json:108]().

For details, see [Snapshot Tool](#4.1).

### Input Simulation
These tools simulate human interaction with the OS.
*   **Click/Move**: Support coordinate-based or label-based (ID-based) interaction. `Move` also supports drag-and-drop [manifest.json:91-93, 103-105]().
*   **Type**: Allows text entry with options to clear fields or press Enter [manifest.json:95-97]().
*   **Scroll**: Supports vertical and horizontal scrolling at specific locations or the current cursor [manifest.json:99-101]().
*   **Shortcut**: Executes complex key combinations like `ctrl+alt+delete` [manifest.json:107]().

For details, see [Input Simulation Tools](#4.2).

### Multi-Operation Tools
Designed to reduce latency and LLM round-trips by batching actions.
*   **MultiSelect**: Allows clicking multiple elements (e.g., checkboxes) in one call.
*   **MultiEdit**: Allows filling out multiple form fields (e.g., a registration form) in one call.

For details, see [Multi-Operation Tools](#4.3).

### Application and System Control
Tools for managing the lifecycle of software and system processes.
*   **App**: Handles launching applications, resizing windows, and switching focus [manifest.json:71-73]().
*   **Process**: Lists running processes or terminates them by PID/name.
*   **PowerShell/Shell**: Provides a gateway for executing system-level scripts and commands [manifest.json:75-77]().

For details, see [Application and Process Tools](#4.4).

### Utility and Filesystem
Essential tools for environmental interaction and file management.
*   **FileSystem**: Comprehensive file operations including read, write, move, delete, and search [manifest.json:79-81]().
*   **Clipboard**: Get or set the system clipboard content.
*   **Registry**: Read or modify Windows Registry keys.
*   **Notification**: Send system toasts to the user.

For details, see [Utility Tools](#4.5).

Sources: [manifest.json:69-108](), [src/windows_mcp/tools/__init__.py:17-29]()

---

