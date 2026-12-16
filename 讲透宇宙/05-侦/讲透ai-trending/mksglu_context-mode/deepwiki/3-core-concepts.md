<!-- source: DeepWiki mcp.deepwiki.com · repo mksglu/context-mode · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [web/context-saving.html](web/context-saving.html)
- [web/index.html](web/index.html)
- [web/insight.html](web/insight.html)
- [web/og/context-saving-og.html](web/og/context-saving-og.html)
- [web/og/master-og.html](web/og/master-og.html)
- [web/og/oss-og.html](web/og/oss-og.html)

</details>



This page explains the three foundational mechanisms that enable context-mode to achieve 94-99% context savings while maintaining session continuity across compactions:

1.  **Context Window Protection** — Sandboxed execution and intent-driven filtering that keeps raw data out of context.
2.  **Session Continuity** — Event capture and resume snapshots that survive context window resets.
3.  **Knowledge Base (FTS5)** — Ephemeral search index with multi-layer fallback and smart snippet extraction.

For detailed implementation of each mechanism, see:
*   Tool-level execution details: [MCP Tools](#4)
*   Hook lifecycle and session management: [Hook System](#5), [Session Management](#7)
*   Platform-specific differences: [Platform Adapters](#6)

## The Three-Pillar Architecture

The system operates through three coordinated layers that transform how data flows through the context window:

**System Architecture Overview**
```mermaid
graph TB
    subgraph "Input Layer"
        USER["User Prompt"]
        TOOL_CALL["Tool Call<br/>(Bash, Read, WebFetch)"]
    end
    
    subgraph "Pillar 1: Context Window Protection"
        PRETOOL["PreToolUse Hook<br/>routing & security"]
        EXECUTOR["PolyglotExecutor<br/>sandboxed execution"]
        FILTER["intentSearch()<br/>INTENT_SEARCH_THRESHOLD"]
        SANDBOX_OUT["stdout only<br/>(raw data stays in subprocess)"]
    end
    
    subgraph "Pillar 2: Knowledge Base"
        STORE["ContentStore<br/>(ephemeral FTS5)"]
        INDEX["index()<br/>chunk markdown"]
        SEARCH["searchWithFallback()<br/>Porter → Trigram → Fuzzy"]
        SNIPPET["extractSnippet()<br/>positionsFromHighlight()"]
    end
    
    subgraph "Pillar 3: Session Continuity"
        POSTTOOL["PostToolUse Hook<br/>extractEvents()"]
        SESSIONDB["SessionDB<br/>(persistent SQLite)"]
        PRECOMPACT["PreCompact Hook<br/>buildResumeSnapshot()"]
        SESSIONSTART["SessionStart Hook<br/>buildSessionDirective()"]
    end
    
    subgraph "Output Layer"
        CONTEXT["Context Window<br/>(5.4 KB vs 315 KB raw)"]
        RESUME["Resume Snapshot<br/>(≤2 KB XML)"]
    end
    
    USER --> TOOL_CALL
    TOOL_CALL --> PRETOOL
    PRETOOL -->|"redirect to ctx_execute"| EXECUTOR
    EXECUTOR --> SANDBOX_OUT
    SANDBOX_OUT -->|">5KB + intent"| FILTER
    FILTER --> INDEX
    INDEX --> STORE
    FILTER -->|"return snippets"| CONTEXT
    
    SEARCH --> STORE
    SEARCH --> SNIPPET
    SNIPPET --> CONTEXT
    
    TOOL_CALL --> POSTTOOL
    POSTTOOL -->|"13 event categories"| SESSIONDB
    PRECOMPACT --> SESSIONDB
    PRECOMPACT -->|"budget ≤2KB"| RESUME
    SESSIONSTART --> SESSIONDB
    SESSIONSTART -->|"~275 tokens"| CONTEXT
```

**Key Interactions:**

| Flow | Entry Point | Processing | Result |
| :--- | :--- | :--- | :--- |
| **Execute large command** | `ctx_execute` → `PolyglotExecutor.execute()` | Subprocess captures stdout, intent filter indexes if >5KB | 56 KB → 299 B |
| **Search indexed content** | `ctx_search` → `ContentStore.searchWithFallback()` | 8-attempt fallback (Porter/Trigram/Fuzzy) | On-demand retrieval |
| **Tool call tracking** | PostToolUse → `extractEvents()` | 13 categories, priority P1-P4 | Persistent in SessionDB |
| **Context compaction** | PreCompact → `buildResumeSnapshot()` | Priority-tiered budget trimming | ≤2 KB XML snapshot |

**Sources:** [README.md:36-52](), [src/server.ts:92-104](), [src/executor.ts:13-50](), [src/store.ts:15-30](), [src/session/db.ts:45-47]()

---

## Context Window Protection

Context window protection operates through three coordinated mechanisms: **sandboxed execution** keeps raw data in subprocesses, **intent-driven filtering** auto-indexes large outputs, and **tool redirection** blocks data-heavy native tools.

### Sandboxed Execution Model

The `PolyglotExecutor` class [src/executor.ts:13]() spawns isolated subprocesses for code execution. Only stdout enters context — raw data (API responses, log files, snapshots) never leaves the subprocess:

**Execution Sandbox Boundary**
```mermaid
graph LR
    subgraph "MCP Server Process"
        CTX_EXECUTE["ctx_execute tool<br/>language + code"]
        EXECUTOR["PolyglotExecutor"]
        TMPDIR["tmpdir()<br/>write script"]
    end
    
    subgraph "Subprocess Boundary"
        RUNTIME["Runtime Process<br/>(node, python, go, etc.)"]
        SCRIPT["temp script file"]
        STDOUT["stdout buffer"]
        STDERR["stderr buffer"]
    end
    
    subgraph "Context Window"
        TRUNCATE["smartTruncate()<br/>100KB cap"]
        INTENT_FILTER["intentSearch()<br/>if >5KB + intent"]
        CONTEXT_OUT["Tool result<br/>(299 B - 62 KB)"]
    end
    
    CTX_EXECUTE --> EXECUTOR
    EXECUTOR --> TMPDIR
    TMPDIR --> SCRIPT
    SCRIPT --> RUNTIME
    RUNTIME --> STDOUT
    RUNTIME --> STDERR
    STDOUT --> TRUNCATE
    TRUNCATE -->|"check threshold"| INTENT_FILTER
    INTENT_FILTER -->|"index + snippet"| CONTEXT_OUT
    TRUNCATE -->|"passthrough if small"| CONTEXT_OUT
```

**Network Tracking:** JavaScript/TypeScript execution uses instrumented wrappers that intercept network I/O and report bytes consumed via `__CM_NET__` markers. This metric appears in `ctx_stats` as `bytesSandboxed` — data that never entered the context window.

**Sources:** [src/executor.ts:13-100](), [src/server.ts:13-14](), [src/session/event-emit.ts:52-53]()

### Intent-Driven Filtering

When `ctx_execute` or `ctx_execute_file` output exceeds `INTENT_SEARCH_THRESHOLD` (5,000 bytes) and an `intent` parameter is provided, the system switches from passthrough mode to indexed retrieval. This logic is handled in the server's tool handlers by calling `intentSearch()`.

| Threshold | Intent Provided | Behavior | Example |
| :--- | :--- | :--- | :--- |
| <5 KB | Any | Return full stdout | `git log --oneline -10` → 847 B |
| >5 KB | No | Truncate at 100 KB | `npm test` → 100 KB (truncated) |
| >5 KB | Yes | Index + search + snippet | `gh issue list` → 1.1 KB (5 matches) |

**Sources:** [README.md:40-42](), [src/server.ts:15-16](), [src/truncate.ts:32-32]()

### Tool Redirection via PreToolUse Hook

The PreToolUse hook intercepts dangerous tool calls before execution and redirects them to sandboxed alternatives. It evaluates calls against deny patterns and security policies [src/security.ts:18-23](). Platforms like Codex CLI use a specific `matcher` pattern [configs/codex/hooks.json:5]() to trigger these interceptions.

| Native Tool | Redirected To | Reason |
| :--- | :--- | :--- |
| `Bash("curl ...")` | `ctx_execute(shell, "curl...")` | API data stays in sandbox |
| `WebFetch(url)` | `ctx_fetch_and_index(url)` | HTML converted to markdown, indexed |
| `Read(large_file)` | `ctx_execute_file(path, intent)` | File content never enters context |
| `Task(...)` | Inject `ROUTING_BLOCK` | Teach subagent to use `ctx_batch_execute` |

**Sources:** [README.md:62-63](), [src/security.ts:18-23](), [configs/codex/hooks.json:3-10](), [src/adapters/codex/hooks.ts:60-60]()

---

## Session Continuity

Session continuity ensures that when the context window compacts, the model retains full working state — active files, pending tasks, unresolved errors, and user decisions.

### Event Lifecycle: Capture → Persist → Snapshot → Restore

**Session Event Flow**
```mermaid
sequenceDiagram
    participant Model as "AI Model"
    participant PostTool as "PostToolUse Hook"
    participant ExtractEvents as "extractEvents()"
    participant SessionDB as "SessionDB"
    participant PreCompact as "PreCompact Hook"
    participant BuildSnapshot as "buildResumeSnapshot()"
    participant SessionStart as "SessionStart Hook"
    participant BuildDirective as "buildSessionDirective()"
    
    Note over Model,SessionDB: Normal Execution (Loop)
    Model->>PostTool: Tool result
    PostTool->>ExtractEvents: Parse tool name + args + result
    ExtractEvents->>ExtractEvents: Classify into 13 categories
    ExtractEvents->>SessionDB: INSERT event (real-time)
    
    Note over Model,BuildDirective: Context Window Full
    Model->>PreCompact: Before compaction
    PreCompact->>SessionDB: SELECT * FROM events
    PreCompact->>BuildSnapshot: events → priority tiers (P1-P4)
    BuildSnapshot->>BuildSnapshot: Budget trim (≤2KB)
    BuildSnapshot->>SessionDB: INSERT INTO session_resume
    BuildSnapshot->>Model: XML snapshot (≤2KB)
    
    Note over Model,BuildDirective: Session Resume
    Model->>SessionStart: New session or --continue
    SessionStart->>SessionDB: SELECT resume FROM session_resume
    SessionStart->>BuildDirective: events → markdown guide
    BuildDirective->>Model: Session directive (~275 tokens)
```

**Event Categories and Priorities:**
The system tracks 13 categories of events.
*   **P1 (Critical):** Files, Tasks, Rules, User Prompts.
*   **P2 (High):** Decisions, Git, Errors, Environment.
*   **P3 (Normal):** MCP Tools, Subagents, Skills.
*   **P4 (Low):** Intent, Large Data.

**Sources:** [src/session/db.ts:45-47](), [src/adapters/codex/hooks.ts:30-37](), [configs/codex/hooks.json:11-45]()

---

## Knowledge Base (FTS5)

The `ContentStore` class [src/store.ts:15]() implements a dual-tokenizer FTS5 search system with progressive fallback and smart snippet extraction.

### Dual-Tokenizer Architecture

Content is indexed into two parallel FTS5 virtual tables:
1.  **Porter Tokenizer:** Stemming-based (e.g., "running" matches "run").
2.  **Trigram Tokenizer:** Substring-based (e.g., "useEff" matches "useEffect").

**FTS5 Search Pipeline**
```mermaid
graph TB
    subgraph "Input"
        CONTENT["Content<br/>(markdown, JSON, plain text)"]
    end
    
    subgraph "FTS5 Indexing"
        PORTER["chunks table<br/>tokenize='porter unicode61'"]
        TRIGRAM["chunks_trigram table<br/>tokenize='trigram'"]
        VOCAB["vocabulary table<br/>fuzzy correction"]
    end
    
    subgraph "Search Layer"
        L1["Layer 1: Porter (Stemming)"]
        L2["Layer 2: Trigram (Substring)"]
        L3["Layer 3: Fuzzy (Levenshtein)"]
    end
    
    CONTENT --> PORTER
    CONTENT --> TRIGRAM
    PORTER --> L1
    TRIGRAM --> L2
    L1 -->|"no results"| L2
    L2 -->|"no results"| L3
    L3 -->|"corrected query"| L1
```

**Sources:** [src/store.ts:15-16](), [src/server.ts:15-16](), [src/server.ts:55-55]()

### Search and Retrieval
The `ContentStore` provides `searchWithFallback()` which tries multiple layers:
*   **Porter AND/OR:** Exact or stemmed matches.
*   **Trigram AND/OR:** Typo-tolerant or partial matches.
*   **Fuzzy:** Uses Levenshtein distance to correct queries against the indexed vocabulary.

Snippets are extracted using FTS5 highlight markers to ensure the model sees the most relevant context window around the match.

**Sources:** [src/store.ts:15-16](), [src/server.ts:55-55](), [src/server.ts:227-324]()

---

