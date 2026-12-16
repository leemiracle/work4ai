<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 8 Approval and Safety Systems · fetched 2026-11-19 -->

# Approval and Safety Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/soul/approval.py](src/kimi_cli/soul/approval.py)

</details>



The approval and safety systems gate potentially dangerous tool operations by requiring user consent before execution. It implements a blocking request-response protocol where tools call `Approval.request()` [src/kimi_cli/soul/approval.py:200-205]() and suspend execution until the user approves, rejects, or configures auto-approval for the action type.

This page provides a high-level overview of the approval architecture. As a parent page, it introduces the core concepts and links to detailed child pages for specific subsystems:
- [Approval System](#8.1) — Request queuing, UI panels, display blocks, and session approvals.
- [YOLO and AFK Modes](#8.2) — Automatic approval configuration and non-interactive execution.
- [Plan Mode](#8.3) — Read-only tool restriction and structured planning workflows.

For related topics, see [Tool Architecture and Execution](#6.1) and [KimiSoul and Agent Execution Loop](#3.2).

---

## Overview

The approval system provides a safety layer between tool execution requests and their actual execution. When a tool needs to perform a potentially dangerous operation (writing files, executing shell commands, etc.), it requests approval through the `Approval` class, which interacts with an `ApprovalRuntime` to queue the request and block the tool until the user responds.

**Core Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `Approval` | [src/kimi_cli/soul/approval.py:130-140]() | High-level interface for tools to request permission. |
| `ApprovalState` | [src/kimi_cli/soul/approval.py:104-128]() | Shared state for YOLO mode, AFK mode, and session-wide auto-approvals. |
| `ApprovalResult` | [src/kimi_cli/soul/approval.py:70-77]() | Wraps the user's decision and any provided feedback. |
| `ApprovalRuntime` | [src/kimi_cli/approval_runtime/runtime.py:48-54]() | Manages the low-level async queue and response futures. |
| `ApprovalRequest` | [src/kimi_cli/wire/types.py:59-64]() | Wire protocol message definition for approval requests. |

**Bypass and Restriction Mechanisms:**

- **YOLO mode**: Bypasses permission approvals while the user is still at the terminal [src/kimi_cli/soul/approval.py:180-183](). Status is tracked independently of AFK mode.
- **AFK mode**: Indicates "away-from-keyboard" execution. Approvals are handled automatically when either the explicit `yolo` flag or `afk` (persisted or runtime) is set [src/kimi_cli/soul/approval.py:172-178]().
- **Session auto-approval**: Actions added to `ApprovalState.auto_approve_actions` are automatically granted for the remainder of the session [src/kimi_cli/soul/approval.py:110-122]().
- **Plan Mode**: A specialized state that restricts the agent to read-only tools and requires a formal plan submission.

Sources: [src/kimi_cli/soul/approval.py:70-203](), [src/kimi_cli/approval_runtime/runtime.py:48-54](), [src/kimi_cli/wire/types.py:59-64]()

---

## System Architecture

Diagram: End-to-end approval system architecture mapping tool requests to UI resolution.
```mermaid
graph TB
    subgraph ToolSpace["Tool Execution Context soul/toolset.py"]
        Tool["Tool Implementation"]
        GetCall["get_current_tool_call_or_none"]
    end
    
    subgraph ApprovalCore["Approval System soul/approval.py"]
        ApprovalInst["Approval Class"]
        State["ApprovalState yolo: bool afk: bool auto_approve_actions: set"]
    end

    subgraph RuntimeSpace["Approval Runtime approval_runtime/runtime.py"]
        Runtime["ApprovalRuntime"]
        Waiters["_waiters: dict Future"]
    end
    
    subgraph WireBridge["Wire Protocol wire/types.py"]
        WireReq["ApprovalRequest Message"]
        WireResp["ApprovalResponse Message"]
    end
    
    subgraph UI["User Interface ui/shell/visualize.py"]
        Visualize["visualize"]
        Delegate["ApprovalPromptDelegate"]
        UserIn["User Input Approve/Reject"]
    end

    Tool -->|"request(action, desc)"| ApprovalInst
    GetCall -.->|"provides tool_call_id"| ApprovalInst
    ApprovalInst --> State
    ApprovalInst -->|"create_request()"| Runtime
    
    Runtime -->|"_publish_wire_request()"| WireReq
    WireReq --> Visualize
    Visualize --> Delegate
    Delegate --> UserIn
    UserIn -->|"resolve()"| WireResp
    WireResp -->|"set_result()"| Waiters
    Waiters -.->|"unblocks wait_for_response()"| ApprovalInst
    ApprovalInst -->|"returns ApprovalResult"| Tool
```

This diagram illustrates the flow of an approval request from a tool implementation, through the core `Approval` logic, managed by the `ApprovalRuntime`, across the Wire protocol to the UI, and back to unblock tool execution via `asyncio.Future` resolution.

Sources: [src/kimi_cli/soul/approval.py:200-244](), [src/kimi_cli/approval_runtime/runtime.py:86-128](), [src/kimi_cli/wire/types.py:59-64]()

---

## Core Sub-topics and Child Pages

### 8.1 Approval System

The `Approval` class [src/kimi_cli/soul/approval.py:130-140]() manages the lifecycle of requests using `ApprovalState` [src/kimi_cli/soul/approval.py:104-128]() and `ApprovalRuntime`. When a tool calls `Approval.request()`, the system checks whether YOLO or AFK modes are enabled, or if the action has already been approved for the session. If not, it creates a pending approval request, publishes it over the wire protocol, and awaits user input.

For full implementation details, request queues, UI panels, display blocks, and session persistence, see [Approval System](#8.1).

Sources: [src/kimi_cli/soul/approval.py:104-140](), [src/kimi_cli/approval_runtime/runtime.py:48-128]()

### 8.2 YOLO and AFK Modes

YOLO mode and AFK (Away From Keyboard) mode provide mechanisms to bypass interactive prompts when automated execution or unattended background runs are desired [src/kimi_cli/soul/approval.py:172-198](). While YOLO explicitly disables prompts for interactive sessions, AFK mode handles tool approvals automatically and manages questions when no user is present at the terminal.

For detailed documentation on command usage (`/yolo`, `/afk`), auto-approval behaviors, and safe usage practices, see [YOLO and AFK Modes](#8.2).

Sources: [src/kimi_cli/soul/approval.py:152-198]()

### 8.3 Plan Mode

Plan Mode enforces a rigorous architectural workflow by restricting the agent to read-only tools and requiring structured planning before any system modifications occur. Users can toggle Plan Mode manually via slash commands or keyboard shortcuts, and exiting the mode requires explicit approval.

For a complete breakdown of the Plan Mode workflow, tool restrictions, plan file management, and exit verification, see [Plan Mode](#8.3).

Sources: [src/kimi_cli/soul/approval.py:130-203]()

---

## UI and Interactive Questions

The shell UI handles `ApprovalRequest` messages by rendering interactive panels. Background subagents can also request approvals, which the shell UI queues and presents to the user [src/kimi_cli/approval_runtime/runtime.py:171-183]().

Diagram: Mapping the Approval system to UI components.
```mermaid
graph LR
    subgraph Code["Code Entity Space"]
        ARecord["ApprovalRequestRecord approval_runtime/models.py"]
        ARuntime["ApprovalRuntime approval_runtime/runtime.py"]
        Shell["Shell Class ui/shell/__init__.py"]
    end

    subgraph User["User Space"]
        UI["Shell UI Render"]
        Choice["User Selection Approve/Reject/Session"]
    end

    ARuntime -->|"create_request()"| ARecord
    ARecord -->|"handled by"| Shell
    Shell -->|"_handle_root_hub_message()"| UI
    UI --> Choice
    Choice -->|"resolve()"| ARuntime
```

The `ApprovalRuntime` maintains a dictionary of `_waiters` [src/kimi_cli/approval_runtime/runtime.py:51-51]() that are resolved when the UI sends an `ApprovalResponse` back through the system. If an approval is cancelled (e.g., due to a timeout or session end), the runtime raises an `ApprovalCancelledError` [src/kimi_cli/approval_runtime/runtime.py:26-27](). In IDE integrations like ACP, abandoned approval streams are automatically closed if a prompt task is cancelled [tests/acp/test_session_notifications.py:85-152]().

Sources: [src/kimi_cli/approval_runtime/runtime.py:48-183](), [src/kimi_cli/wire/types.py:59-64](), [tests/acp/test_session_notifications.py:85-152]()

---

