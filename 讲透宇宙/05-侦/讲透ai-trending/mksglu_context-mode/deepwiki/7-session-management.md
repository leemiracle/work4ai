<!-- source: DeepWiki mcp.deepwiki.com · repo mksglu/context-mode · page 7 Session Management · fetched 2026-11-19 -->

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.bundle.mjs](cli.bundle.mjs)
- [hooks/security.bundle.mjs](hooks/security.bundle.mjs)
- [hooks/session-db.bundle.mjs](hooks/session-db.bundle.mjs)
- [hooks/session-extract.bundle.mjs](hooks/session-extract.bundle.mjs)
- [hooks/session-snapshot.bundle.mjs](hooks/session-snapshot.bundle.mjs)
- [hooks/stop.mjs](hooks/stop.mjs)
- [server.bundle.mjs](server.bundle.mjs)
- [src/session/db.ts](src/session/db.ts)
- [tests/hooks/codex-goal-compact.test.ts](tests/hooks/codex-goal-compact.test.ts)
- [tests/session/extract-transcript-usage-since.test.ts](tests/session/extract-transcript-usage-since.test.ts)
- [tests/session/session-db.test.ts](tests/session/session-db.test.ts)
- [tests/session/session-goal.test.ts](tests/session/session-goal.test.ts)
- [tests/worktree-suffix.test.ts](tests/worktree-suffix.test.ts)

</details>



Session Management enables session continuity across context window compactions by capturing structured events from tool calls and user messages, storing them in persistent SQLite, and reconstructing session state through priority-tiered snapshots and FTS5-indexed directives. This system ensures that when an AI agent's context window fills and messages are compacted, critical information survives: active files, pending tasks, project rules, errors, and decisions.

For information about the hook system that triggers session events, see [Hook System](#5). For details on event extraction patterns and categories, see [PostToolUse Hook and Event Extraction](#5.3).

---

## Dual-Database Architecture

Session Management uses two separate SQLite databases with different lifecycles and purposes. This architecture separates long-term project memory from high-performance ephemeral search.

### System Diagram: Database Interaction

```mermaid
graph TB
    subgraph "Persistent Storage: SessionDB"
        SESSIONDB["SessionDB class<br/>[src/session/db.ts]"]
        EVENTS["session_events table<br/>13 categories<br/>Priority 1-4"]
        RESUME["session_resume table<br/>XML snapshots ≤2KB"]
    end
    
    subgraph "Ephemeral Storage: ContentStore"
        CONTENTSTORE["ContentStore class<br/>[src/store.ts]"]
        CHUNKS["chunks table<br/>FTS5 Porter/Trigram"]
    end
    
    subgraph "Event Lifecycle"
        POST["PostToolUse Hook<br/>[hooks/posttooluse.mjs]"]
        EXTRACT["extractEvents()<br/>[hooks/session-extract.bundle.mjs]"]
        START["SessionStart Hook<br/>[hooks/sessionstart.mjs]"]
        DIRECTIVE["buildSessionDirective()<br/>[hooks/session-directive.mjs]"]
    end
    
    POST --> EXTRACT
    EXTRACT -->|"insertEvent"| EVENTS
    EVENTS -->|"buildResumeSnapshot"| RESUME
    
    EVENTS -->|"writeSessionEventsFile"| MD["session-events.md"]
    MD -->|"auto-index"| CHUNKS
    
    START --> DIRECTIVE
    DIRECTIVE -->|"Injects Summary"| AGENT["AI Agent Context"]
```
**Sources:** [src/session/db.ts:2-7](), [hooks/session-db.bundle.mjs:1-100](), [hooks/stop.mjs:26-43]()

### SessionDB (Persistent Storage)
`SessionDB` is the durable store for session events. It persists across process restarts and maintains the full history for session recovery. For implementation details, see [SessionDB (Persistent Storage)](#7.1).

*   **Schema:** Manages `session_events`, `session_meta`, and `session_resume` tables [hooks/session-db.bundle.mjs:1-5]().
*   **Storage:** Defaults to `~/.claude/context-mode/sessions/` but can be overridden via `CONTEXT_MODE_DIR` [src/session/db.ts:28-30]().
*   **Worktree Support:** Uses a case-insensitive canonical hash of the project directory and `git worktree` detection to ensure session continuity across different terminal environments or case-folding filesystems [tests/worktree-suffix.test.ts:8-60]().
*   **Concurrency:** Implements `SQLITE_BUSY` retry handling for multi-process environments [hooks/session-db.bundle.mjs:1-5]().

### ContentStore (Ephemeral Storage)
`ContentStore` provides the FTS5 search engine for session events. It is ephemeral—created on process start and deleted on exit.

*   **Auto-Indexing:** The `SessionStart` hook writes a `session-events.md` file which is automatically indexed into FTS5 on the first tool call.
*   **Search Strategy:** Uses a 3-layer fallback (Porter → Trigram → Fuzzy) to ensure relevant events are found even with typos.

---

## Event System

The Event System extracts structured data from tool calls and user messages, categorizing them into 13 predefined types and assigning priority levels (P1-P4). For details, see [Event System](#7.2).

### Event Extraction and Priority
Events are extracted in the `PostToolUse` and `Stop` hooks using the logic defined in `hooks/session-extract.bundle.mjs`.

| Priority | Category | Data Examples | Budget Allocation |
| :--- | :--- | :--- | :--- |
| **P1** | `goal`, `file`, `task`, `rule` | Session objectives, File paths, pending tasks, CLAUDE.md content | High |
| **P2** | `cwd`, `error`, `git`, `decision` | Working directory, tool errors, git branch, user preferences | Medium |
| **P3-P4** | `mcp`, `subagent`, `intent`, `skill` | MCP tool calls, agent status, intent mode, skill invocations | Low |

**Sources:** [hooks/session-snapshot.bundle.mjs:20-25](), [tests/session/session-goal.test.ts:54-57](), [hooks/stop.mjs:38-43]()

---

## Resume Snapshots

Resume snapshots are XML documents (≤2KB) that capture the most important session state for injection into the agent's context after a compaction event. For details, see [Resume Snapshots](#7.3).

*   **Algorithm:** `buildResumeSnapshot()` renders sections (files, tasks, rules, etc.) and trims them based on priority tiers to fit the token budget [hooks/session-snapshot.bundle.mjs:20-32]().
*   **State Reconstruction:** The `task_state` section reconstructs the pending task list by matching `TaskCreate` and `TaskUpdate` events and filtering out completed items [hooks/session-snapshot.bundle.mjs:11-13]().
*   **Goal Persistence:** The latest `/goal` directive is surfaced verbatim in a `<session_goal>` section, placed first so the resuming LLM reads it immediately [tests/session/session-goal.test.ts:91-108]().

**Sources:** [hooks/session-snapshot.bundle.mjs:1-32](), [tests/session/session-goal.test.ts:91-116]()

---

## Session Directive and FTS5 Integration

The Session Directive is a markdown summary providing the agent with actionable state and instructions to use `ctx_search`. For details, see [Session Directive and FTS5 Integration](#7.4).

### Search-Driven Continuity
Instead of loading thousands of event tokens into the context window, the system indexes the full event history into an FTS5 virtual table.

```mermaid
graph LR
    subgraph "Natural Language Space"
        QUERY["'What did I do with server.ts?'"]
    end

    subgraph "Code Entity Space"
        SEARCH["ctx_search(source: 'session-events')<br/>[src/store.ts]"]
        FTS["FTS5 Virtual Table<br/>[hooks/session-db.bundle.mjs]"]
        RESULT["Markdown Chunks<br/>[hooks/session-snapshot.bundle.mjs]"]
    end

    QUERY --> SEARCH
    SEARCH --> FTS
    FTS --> RESULT
    RESULT -->|"Ranked by BM25"| QUERY
```

**Sources:** [hooks/session-snapshot.bundle.mjs:1-6](), [hooks/session-db.bundle.mjs:1-10]()

---

## Analytics and Savings Tracking

Session Management also tracks the efficiency of the context protection system by recording bytes avoided through tool redirection.

*   **Bytes Accounting:** `insertEvent` persists `bytes_avoided` and `bytes_returned` when supplied by redirection hooks [tests/session/session-db.test.ts:58-75]().
*   **Efficiency Summary:** `getEventBytesSummary` aggregates these values per session to calculate total context savings [tests/session/session-db.test.ts:90-121]().
*   **Usage Cursor:** The `Stop` hook uses a `usage_cursor` (UUID-based high-water mark) to extract new token usage from the transcript without double-counting previous turns [hooks/stop.mjs:61-71](), [tests/session/extract-transcript-usage-since.test.ts:1-12]().

**Sources:** [tests/session/session-db.test.ts:58-129](), [hooks/stop.mjs:45-75](), [tests/session/extract-transcript-usage-since.test.ts:33-92]()

---

