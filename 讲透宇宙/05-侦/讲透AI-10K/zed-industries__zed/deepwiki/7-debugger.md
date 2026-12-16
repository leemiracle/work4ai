<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · page 7 Debugger · fetched 2026-11-19 -->

# Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dap/src/debugger_settings.rs](crates/dap/src/debugger_settings.rs)
- [crates/debugger_ui/src/debugger_panel.rs](crates/debugger_ui/src/debugger_panel.rs)
- [crates/debugger_ui/src/session/running/breakpoint_list.rs](crates/debugger_ui/src/session/running/breakpoint_list.rs)
- [crates/debugger_ui/src/session/running/loaded_source_list.rs](crates/debugger_ui/src/session/running/loaded_source_list.rs)
- [crates/debugger_ui/src/session/running/memory_view.rs](crates/debugger_ui/src/session/running/memory_view.rs)
- [crates/debugger_ui/src/session/running/module_list.rs](crates/debugger_ui/src/session/running/module_list.rs)
- [crates/debugger_ui/src/session/running/stack_frame_list.rs](crates/debugger_ui/src/session/running/stack_frame_list.rs)
- [crates/debugger_ui/src/session/running/variable_list.rs](crates/debugger_ui/src/session/running/variable_list.rs)
- [crates/debugger_ui/src/tests.rs](crates/debugger_ui/src/tests.rs)
- [crates/debugger_ui/src/tests/debugger_panel.rs](crates/debugger_ui/src/tests/debugger_panel.rs)
- [crates/debugger_ui/src/tests/hover_values.rs](crates/debugger_ui/src/tests/hover_values.rs)
- [crates/debugger_ui/src/tests/stack_frame_list.rs](crates/debugger_ui/src/tests/stack_frame_list.rs)
- [crates/debugger_ui/src/tests/variable_list.rs](crates/debugger_ui/src/tests/variable_list.rs)
- [crates/editor/src/debugger_hover.rs](crates/editor/src/debugger_hover.rs)
- [crates/project/src/debugger/dap_store.rs](crates/project/src/debugger/dap_store.rs)
- [crates/project/src/debugger/session.rs](crates/project/src/debugger/session.rs)
- [docs/src/debugger.md](docs/src/debugger.md)

</details>



## Purpose and Scope

This document provides a high-level overview of Zed's debugging system and its integration with the Debug Adapter Protocol (DAP). The debugger facilitates interactive program execution, including breakpoint management, thread and stack navigation, variable inspection, and memory analysis.

For detailed technical information, see these child pages:
- [Debug Panel and Sessions](#7.1) — Covers the UI panel `DebugPanel`, debug session lifecycle with `DebugSession` and `RunningState`, debug console, stack frames, variable inspection, memory view, and session hierarchies.
- [DAP Communication and Adapters](#7.2) — Explains the DAP client architecture, message and event flows, the `DapStore` entity, adapter implementations, code locators, and debug logging.
- [Breakpoint Management](#7.3) — Details the `BreakpointStore`, breakpoint state management per session, breakpoint list UI, and breakpoint persistence.

---

## Architecture Overview

Zed's debugger is structured into three conceptual layers:

```mermaid
graph TB
    subgraph "UI Layer (debugger_ui)"
        DebugPanel["DebugPanel"]
        DebugSession["DebugSession"]
        RunningState["RunningState"]
        DebugPanel -->|"manages"| DebugSession
        DebugSession -->|"contains"| RunningState
    end

    subgraph "Project Layer (project::debugger)"
        DapStore["DapStore"]
        Session["Session"]
        BreakpointStore["BreakpointStore"]
        DapStore -->|"creates & tracks"| Session
        Session -->|"synchronizes"| BreakpointStore
    end

    subgraph "Protocol Layer"
        DebugAdapterClient["DebugAdapterClient"]
        ExternalAdapter["External Debug Adapter (e.g. node, python)"]
        Session -->|"communicates via"| DebugAdapterClient
        DebugAdapterClient -->|"stdio/TCP"| ExternalAdapter
    end

    RunningState -->|"displays state from"| Session
```

- **UI Layer:** The `DebugPanel` provides the main user interface docked inside the workspace and manages the active debug sessions (`DebugSession`). Each debug session maintains a `RunningState` which reflects live state such as threads, stack frames, variables, and console output [crates/debugger_ui/src/debugger_panel.rs:61-76]().
- **Project Layer:** The `DapStore` manages the lifecycle of `Session` entities within the project, coordinating communication and breakpoint synchronization with `BreakpointStore` support [crates/project/src/debugger/dap_store.rs:94-102](), [crates/project/src/debugger/session.rs:154-173]().
- **Protocol Layer:** `Session` entities communicate over the Debug Adapter Protocol via `DebugAdapterClient` abstractions, which handle message transport over stdio or TCP connections to external debug adapters [crates/project/src/debugger/session.rs:163-172]().

Sources:
- [crates/debugger_ui/src/debugger_panel.rs:61-76]()
- [crates/project/src/debugger/dap_store.rs:94-102]()
- [crates/project/src/debugger/session.rs:154-173]()

---

## Debug Panel and Sessions

The `DebugPanel` is the primary UI component users interact with during debugging. It tracks one or more `DebugSession` entities representing live debug sessions, including child sessions for scenarios like multi-process debugging. The panel orchestrates the display of key debugger views:

- **RunningState:** Represents the live state of the session, including thread lists, stack frames, variables, and memory views.
- **Stack Frames:** The call stack for the active thread is presented so users can navigate program flow. The `StackFrameList` [crates/debugger_ui/src/session/running/stack_frame_list.rs:67-79]() component manages the display and filtering of stack frames.
- **Variable Inspection:** Variables and watches are displayed hierarchically with support for expansion and editing. The `VariableList` [crates/debugger_ui/src/session/running/variable_list.rs:190-205]() component handles this.
- **Console Output:** Displays debugger output and enables evaluation commands.
- **Memory View:** Allows viewing and editing the target's memory. The `MemoryView` [crates/debugger_ui/src/session/running/memory_view.rs]() component provides this functionality.

Sessions progress through well-defined states (`Booting`, `Running`, terminated) and respond to synchronization events like thread stops, stepping, and breakpoint hits. The panel also manages UI focus, context menus, and breakpoint interaction.

For definitive details on the debug panel design, session management, and sub-views, see the child page [Debug Panel and Sessions](#7.1).

Sources:
- [crates/debugger_ui/src/debugger_panel.rs:61-76]()
- [crates/project/src/debugger/session.rs:154-160]()
- [crates/debugger_ui/src/session/running/stack_frame_list.rs:67-79]()
- [crates/debugger_ui/src/session/running/variable_list.rs:190-205]()
- [crates/debugger_ui/src/session/running/memory_view.rs]()

---

## DAP Communication and Adapters

Zed leverages the Debug Adapter Protocol (DAP) to communicate with language/runtime-specific debug adapters.

- The `DapStore` entity at the project level manages multiple debugging sessions and adapters. It initializes adapter locators responsible for finding and launching debug adapters for given languages and projects [crates/project/src/debugger/dap_store.rs:119-127]().
- Each `Session` creates and owns a `DebugAdapterClient` which performs asynchronous message passing over stdio pipes or TCP sockets to external adapter processes [crates/project/src/debugger/session.rs:163-172]().
- Requests, events, and responses are marshaled asynchronously and integrated with internal session state, including threads, stack frames, breakpoints, and variables.
- Adapter binaries and launch configurations are located dynamically via registered locators for Rust (cargo), Go, Node.js, Python, and others [crates/project/src/debugger/dap_store.rs:119-127]().
- Debugger settings, such as `stepping_granularity`, `save_breakpoints`, and `log_dap_communications`, are configured via `DebuggerSettings` [crates/dap/src/debugger_settings.rs:5-42]().

For comprehensive technical coverage on protocol flows, adapter implementations, request/event dispatch, and adapter configuration, see the child page [DAP Communication and Adapters](#7.2).

Sources:
- [crates/project/src/debugger/dap_store.rs:119-127]()
- [crates/project/src/debugger/session.rs:163-172]()
- [crates/dap/src/debugger_settings.rs:5-42]()

---

## Breakpoint Management

Breakpoints are a crucial aspect of the debugging experience. Zed implements centralized breakpoint coordination via `BreakpointStore` entities.

- `BreakpointStore` tracks various breakpoint types: source line breakpoints, exception breakpoints (filters), and data breakpoints (memory and variable watches) [crates/project/src/debugger/breakpoint_store.rs]().
- Breakpoints maintain per-session state reflecting enabled/disabled status, conditions, hit counts, and log messages.
- UI integration includes breakpoint lists allowing navigation, editing, enabling/disabling, and context menus. The `BreakpointList` [crates/debugger_ui/src/session/running/breakpoint_list.rs:44-58]() component manages this UI.
- Breakpoint states are persisted with adapter-specific options, preserving user configurations across sessions [crates/project/src/debugger/dap_store.rs:113-116]().

For detailed breakpoint lifecycle, UI synchronization, and persistence behavior, see the child page [Breakpoint Management](#7.3).

Sources:
- [crates/project/src/debugger/breakpoint_store.rs]()
- [crates/project/src/debugger/dap_store.rs:113-116]()
- [crates/debugger_ui/src/session/running/breakpoint_list.rs:44-58]()

---

## Bridging Natural Language Concepts to Code Entities

This diagram relates the major debugger system names from user perspective to their main corresponding code entities and files:

```mermaid
graph LR
    NL_DebugPanel["Debug Panel (UI)"] -->|manages| Code_DebugPanel["DebugPanel (debugger_ui/src/debugger_panel.rs)"]
    NL_DebugSession["Debug Session"] -->|represents| Code_DebugSession["DebugSession (debugger_ui/src/session.rs)"]
    NL_RunningState["Running State"] -->|holds| Code_RunningState["RunningState (debugger_ui/src/session/running.rs)"]
    NL_StackFrames["Call Stack Frames"] -->|rendered by| Code_StackFrameList["StackFrameList (debugger_ui/src/session/running/stack_frame_list.rs)"]
    NL_Variables["Variables View"] -->|renders| Code_VariableList["VariableList (debugger_ui/src/session/running/variable_list.rs)"]
    NL_MemoryView["Memory View"] -->|renders| Code_MemoryView["MemoryView (debugger_ui/src/session/running/memory_view.rs)"]

    NL_DapStore["DAP Store (Project Layer)"] -->|manages| Code_DapStore["DapStore (project/src/debugger/dap_store.rs)"]
    NL_Session["Session (DAP Session)"] -->|manages| Code_Session["Session (project/src/debugger/session.rs)"]
    Code_Session -->|controls comms| Code_DebugAdapterClient["DebugAdapterClient (project/src/debugger/session.rs)"]

    NL_BreakpointStore["Breakpoint Store"] -->|manages breakpoints| Code_BreakpointStore["BreakpointStore (project/src/debugger/breakpoint_store.rs)"]
    NL_BreakpointList["Breakpoint List (UI)"] -->|renders| Code_BreakpointListUI["BreakpointList (debugger_ui/src/session/running/breakpoint_list.rs)"]

    NL_DebugPanel -.-> NL_DapStore
    NL_DebugPanel -.-> NL_BreakpointStore
    NL_DebugSession -.-> NL_Session
    NL_Session -->|syncs| NL_BreakpointStore
```

Sources:
- [crates/debugger_ui/src/debugger_panel.rs:61-76]()
- [crates/project/src/debugger/dap_store.rs:94-102]()
- [crates/project/src/debugger/session.rs:154-173]()
- [crates/debugger_ui/src/session/running/stack_frame_list.rs:67-79]()
- [crates/debugger_ui/src/session/running/variable_list.rs:190-205]()
- [crates/debugger_ui/src/session/running/memory_view.rs]()
- [crates/debugger_ui/src/session/running/breakpoint_list.rs:44-58]()

---

## How the Major Components Relate

```mermaid
flowchart TD
    DebugPanel["DebugPanel\n(debugger_ui)"]
    DebugSession["DebugSession\n(debugger_ui)"]
    RunningState["RunningState\n(debugger_ui)"]
    StackFrameList["StackFrameList\n(debugger_ui)"]
    VariableList["VariableList\n(debugger_ui)"]
    MemoryView["MemoryView\n(debugger_ui)"]
    BreakpointListUI["BreakpointList\n(debugger_ui)"]

    DapStore["DapStore\n(project)"]
    Session["Session\n(project)"]
    BreakpointStore["BreakpointStore\n(project)"]
    DebugAdapterClient["DebugAdapterClient\n(project)"]
    ExternalAdapter["External Debug Adapter\n(e.g. node, python)"]

    DebugPanel --> DebugSession
    DebugSession --> RunningState
    RunningState --> StackFrameList
    RunningState --> VariableList
    RunningState --> MemoryView
    DebugPanel --> BreakpointListUI

    DapStore --> Session
    Session --> BreakpointStore
    Session --> DebugAdapterClient
    DebugAdapterClient --> ExternalAdapter

    RunningState --> Session
    BreakpointListUI --> BreakpointStore
    DebugPanel -.-> DapStore
    DebugPanel -.-> BreakpointStore
```

- The `DebugPanel` manages UI state and receptors for user input, forwarding commands to relevant session entities.
- The `DebugSession` is a localized representation of a session in the UI layer, reflecting data from the project-layer `Session` entity.
- `RunningState` holds live runtime state such as which thread is active, current stack frames, variables, and console output. It contains `StackFrameList`, `VariableList`, and `MemoryView` for displaying specific debug information.
- The `DapStore` centrally manages all debug `Session`s, including adapter launches and shutdowns.
- `Session` handles the DAP client communication behind the scenes via `DebugAdapterClient`, transmitting requests and receiving events.
- `BreakpointStore` synchronizes breakpoint data with debug sessions and the editor buffers. The `BreakpointList` UI component interacts with this store.

Sources:
- [crates/debugger_ui/src/debugger_panel.rs:61-76]()
- [crates/project/src/debugger/dap_store.rs:94-102]()
- [crates/project/src/debugger/session.rs:154-173]()
- [crates/debugger_ui/src/session/running/stack_frame_list.rs:67-79]()
- [crates/debugger_ui/src/session/running/variable_list.rs:190-205]()
- [crates/debugger_ui/src/session/running/memory_view.rs]()
- [crates/debugger_ui/src/session/running/breakpoint_list.rs:44-58]()

---

## Summary

The Zed debugger integrates tightly into the workspace with a dedicated panel UI managing multiple debug sessions. Project-layer abstractions maintain robust communication with language-specific debug adapters via the Debug Adapter Protocol. Breakpoints are managed consistently across editor buffers, sessions, and persisted configurations. This layered architecture balances UI responsiveness, protocol interoperability, and breakpoint control.

For full technical details, exploration of debug panel internals, DAP protocol management, and breakpoint handling, please consult the child pages:
- [Debug Panel and Sessions](#7.1)
- [DAP Communication and Adapters](#7.2)
- [Breakpoint Management](#7.3)

Sources:
- [crates/debugger_ui/src/debugger_panel.rs:61-76]()
- [crates/project/src/debugger/session.rs:154-173]()
- [crates/project/src/debugger/dap_store.rs:94-127]()
- [crates/debugger_ui/src/session/running/stack_frame_list.rs:1-205]()
- [crates/debugger_ui/src/session/running/variable_list.rs:1-220]()
- [crates/debugger_ui/src/session/running/breakpoint_list.rs:1-195]()

---

