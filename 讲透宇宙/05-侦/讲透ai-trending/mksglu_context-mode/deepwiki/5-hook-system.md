<!-- source: DeepWiki mcp.deepwiki.com · repo mksglu/context-mode · page 5 Hook System · fetched 2026-11-19 -->

# Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.bundle.mjs](cli.bundle.mjs)
- [hooks/kiro/posttooluse.mjs](hooks/kiro/posttooluse.mjs)
- [hooks/posttooluse.mjs](hooks/posttooluse.mjs)
- [hooks/precompact.mjs](hooks/precompact.mjs)
- [hooks/pretooluse.mjs](hooks/pretooluse.mjs)
- [hooks/security.bundle.mjs](hooks/security.bundle.mjs)
- [hooks/session-db.bundle.mjs](hooks/session-db.bundle.mjs)
- [hooks/session-extract.bundle.mjs](hooks/session-extract.bundle.mjs)
- [hooks/session-snapshot.bundle.mjs](hooks/session-snapshot.bundle.mjs)
- [hooks/sessionstart.mjs](hooks/sessionstart.mjs)
- [hooks/userpromptsubmit.mjs](hooks/userpromptsubmit.mjs)
- [server.bundle.mjs](server.bundle.mjs)
- [tests/hooks/codex-goal-compact.test.ts](tests/hooks/codex-goal-compact.test.ts)
- [tests/session/session-goal.test.ts](tests/session/session-goal.test.ts)

</details>



## Purpose and Scope

The hook system is the execution engine that enables context-mode's two core capabilities: **context window protection** (through tool routing and security enforcement) and **session continuity** (through event capture and state restoration). This page documents the 4-hook lifecycle, hook execution model, platform-specific implementations, and the communication protocol between hooks and AI platforms.

For details on event extraction logic and priority assignment, see [PostToolUse Hook and Event Extraction](#5.3). For snapshot building algorithms, see [PreCompact Hook and Snapshot Building](#5.4). For session database schema and event storage, see [Session Management](#7).

---

## Hook Architecture Overview

Context-mode implements a **4-phase lifecycle** where each hook fires at a specific point in the conversation flow. Hooks are standalone JavaScript files that receive JSON on stdin and output JSON on stdout, enabling cross-platform compatibility without requiring platform-specific APIs.

### Hook Execution Model

```mermaid
graph TB
    Platform["AI Platform<br/>(Claude Code, Gemini CLI, etc)"]
    PreHook["pretooluse.mjs<br/>JSON stdin → JSON stdout"]
    Server["MCP Server<br/>ctx_execute, ctx_search, etc"]
    PostHook["posttooluse.mjs<br/>JSON stdin → JSON stdout"]
    SessionDB["SessionDB<br/>hooks/session-db.bundle.mjs"]
    CompactHook["precompact.mjs<br/>JSON stdin → JSON stdout"]
    StartHook["sessionstart.mjs<br/>JSON stdin → JSON stdout"]
    
    Platform -->|"1. Before tool call"| PreHook
    PreHook -->|"Allow/Deny/Redirect"| Platform
    Platform -->|"2. Execute tool"| Server
    Server -->|"3. Tool result"| Platform
    Platform -->|"4. After tool call"| PostHook
    PostHook -->|"Write events"| SessionDB
    
    Platform -->|"5. Context window full"| CompactHook
    CompactHook -->|"Read events"| SessionDB
    CompactHook -->|"Snapshot XML"| Platform
    
    Platform -->|"6. Session start/resume"| StartHook
    StartHook -->|"Read events/snapshot"| SessionDB
    StartHook -->|"Session directive"| Platform
```

**Sources:** [hooks/session-helpers.mjs:1-19](), [hooks/session-db.bundle.mjs:1-5](), [hooks/routing-block.mjs:1-13]()

### The Four Hooks

| Hook | Fires | Input | Output | Primary Role |
|------|-------|-------|--------|--------------|
| **PreToolUse** | Before every tool call | `tool_name`, `tool_input` | `permissionDecision`, `updatedInput`, or `additionalContext` | Routing, security enforcement |
| **PostToolUse** | After every tool call | Tool result, elapsed time | None (writes to SessionDB) | Event extraction, real-time capture |
| **PreCompact** | Before context compaction | Session metadata | XML snapshot (≤2KB) | Build resume snapshot from events |
| **SessionStart** | Session start or resume | `source` (startup/compact/resume/clear) | `additionalContext` with routing block + session knowledge | Restore state, inject directives |

**Sources:** [hooks/core/routing.mjs:1-11](), [hooks/session-extract.bundle.mjs:1-5](), [hooks/session-snapshot.bundle.mjs:19-31](), [hooks/pretooluse.mjs:3-19](), [hooks/posttooluse.mjs:3-11]()

---

## Hook Lifecycle Sequence

The following diagram shows the complete lifecycle from session initialization through compaction and resume, with detailed data flow between hooks and storage layers.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Pre as "PreToolUse Hook"
    participant Server as "MCP Server"
    participant Post as "PostToolUse Hook"
    participant DB as "SessionDB<br/>(SQLite)"
    participant Compact as "PreCompact Hook"
    participant Start as "SessionStart Hook"
    
    Note over Start,DB: Phase 1: Session Initialization
    Start->>DB: "getSessionEvents(sessionId)"
    DB-->>Start: "Event array"
    Start->>Start: "buildSessionDirective()"
    Start->>Agent: "ROUTING_BLOCK + session knowledge"
    
    Note over Agent,Post: Phase 2: Tool Execution Loop
    loop Every Tool Call
        Agent->>Pre: "tool_name, tool_input"
        Pre->>Pre: "routePreToolUse()"
        alt Security Deny
            Pre->>Agent: "action: deny"
        else Redirect/Modify
            Pre->>Agent: "action: modify"
        else Context Nudge
            Pre->>Agent: "action: context"
        end
        
        Agent->>Server: "Execute tool"
        Server->>Agent: "Tool output"
        
        Agent->>Post: "Tool result"
        Post->>Post: "extractEvents()"
        Post->>DB: "INSERT INTO session_events"
    end
    
    Note over Agent,Start: Phase 3: Context Compaction
    Agent->>Compact: "Context window full"
    Compact->>DB: "getSessionEvents(sessionId)"
    Compact->>Compact: "buildResumeSnapshot()"
    Compact->>Agent: "XML snapshot"
    
    Note over Agent,Start: Phase 4: Session Resume
    Agent->>Start: "source: compact or resume"
    Start->>DB: "getResume(sessionId)"
    Start->>Agent: "ROUTING_BLOCK + directive"
```

**Sources:** [hooks/core/routing.mjs:1-11](), [hooks/session-snapshot.bundle.mjs:19-31](), [hooks/session-extract.bundle.mjs:1-5](), [hooks/sessionstart.mjs:61-100](), [hooks/precompact.mjs:45-55]()

---

## PreToolUse Hook

The PreToolUse hook implements pure routing logic and security enforcement. It uses a guidance throttle to ensure advisories are shown at most once per session or on a periodic cadence. It also includes a self-healing mechanism to ensure plugin directory integrity and path normalization in `settings.json` [hooks/pretooluse.mjs:45-100]().

### Three-Stage Enforcement Pipeline

```mermaid
graph TB
    Input["Tool Call<br/>tool_name + tool_input"]
    
    subgraph Stage1["Stage 1: Security Policy"]
        Deny["routePreToolUse() -> action: deny"]
    end
    
    subgraph Stage2["Stage 2: Tool Routing"]
        Route["routePreToolUse() -> action: modify"]
        Curl["curl/wget -> Redirect to echo"]
        Inline["Inline fetch() -> Redirect to echo"]
    end
    
    subgraph Stage3["Stage 3: Guidance Nudges"]
        Nudge["guidanceOnce() / guidancePeriodic()"]
        Read["READ_GUIDANCE"]
        Grep["GREP_GUIDANCE"]
        Bash["BASH_GUIDANCE"]
        Ext["EXTERNAL_MCP_GUIDANCE"]
    end
    
    Input --> Deny
    Deny --> Route
    Route --> Nudge
```

**Sources:** [hooks/core/routing.mjs:1-11](), [hooks/core/routing.mjs:129-162](), [hooks/routing-block.mjs:77-91]()

### Guidance and Throttling
The system uses a hybrid approach for guidance throttling:
- **In-memory Set**: For same-process execution (e.g., OpenCode, Vitest) [hooks/core/routing.mjs:50]().
- **File-based Markers**: Uses `O_EXCL` for cross-process atomicity (e.g., Claude Code, Gemini) [hooks/core/routing.mjs:98-103]().
- **Periodic Nudges**: Fires every $N$ calls (default 10) to keep guidance fresh in long sessions [hooks/core/routing.mjs:63-76]().

**Sources:** [hooks/core/routing.mjs:35-67](), [hooks/core/routing.mjs:129-162]()

---

## PostToolUse Hook

PostToolUse captures session events from tool calls and stores them in the per-project `SessionDB`. It is designed for high-performance execution (<20ms) [hooks/posttooluse.mjs:3-9]().

### Extraction Logic
- **Real-time Event Capture**: Extracts events into 13 categories using `extractEvents` [hooks/posttooluse.mjs:51-58]().
- **Byte Accounting**: Reads redirection markers to emit `redirect` events for context savings [hooks/posttooluse.mjs:94-144]().
- **Latency Tracking**: Monitors tool performance and logs slow calls (>5000ms) [hooks/posttooluse.mjs:147-179]().

**Sources:** [hooks/posttooluse.mjs:31-179](), [hooks/session-extract.bundle.mjs:5-42]()

---

## PreCompact Hook

PreCompact triggers when the platform is about to compact the conversation. It builds a priority-sorted resume snapshot in a <2KB XML format [hooks/precompact.mjs:3-9]().

### Snapshot Generation
The snapshot includes:
- **Prioritization**: Organizes events into categories like `file`, `task`, `rule`, and `error` [hooks/session-snapshot.bundle.mjs:20-25]().
- **Recent Messages**: Captures the last 3 user prompts to maintain conversational context [hooks/session-snapshot.bundle.mjs:18-19]().
- **State Summaries**: Renders `<files>`, `<errors>`, `<decisions>`, and `<task_state>` [hooks/session-snapshot.bundle.mjs:1-18]().

**Sources:** [hooks/precompact.mjs:45-87](), [hooks/session-snapshot.bundle.mjs:1-31]()

---

## SessionStart Hook

SessionStart provides the agent with XML-structured "Rules of Engagement" and injects session knowledge at the beginning of each session or after compaction [hooks/sessionstart.mjs:3-15]().

### Session Continuity
- **Lifecycle Emission**: Emits `session_start` canonical events to anchor per-session aggregates [hooks/sessionstart.mjs:55-60]().
- **Self-Healing**: Heals Claude Code shell snapshots to ensure the correct `PATH` is used after upgrades [hooks/sessionstart.mjs:114-130]().
- **Knowledge Injection**: Builds the session directive to restore the agent's memory of prior work [hooks/sessionstart.mjs:39-41]().

**Sources:** [hooks/sessionstart.mjs:24-164](), [hooks/routing-block.mjs:16-75]()

---

## Platform Adapters

Adapters provide platform-specific configuration for the hook system, detecting the environment via environment variables or file markers [hooks/security.bundle.mjs:1-50]().

| Platform | Config Dir | Project Dir Env | Session ID Env |
|----------|------------|-----------------|----------------|
| **Claude Code** | `.claude` | `CLAUDE_PROJECT_DIR` | `CLAUDE_SESSION_ID` |
| **Gemini CLI** | `.gemini` | `GEMINI_PROJECT_DIR` | `N/A` |
| **VS Code** | `.vscode` | `VSCODE_CWD` | `N/A` |
| **Cursor** | `.cursor` | `CURSOR_CWD` | `CURSOR_SESSION_ID` |

**Sources:** [hooks/session-helpers.mjs:130-160](), [hooks/session-helpers.mjs:192-201](), [hooks/security.bundle.mjs:1-50]()

---

