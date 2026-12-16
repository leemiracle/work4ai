<!-- source: DeepWiki mcp.deepwiki.com · repo mksglu/context-mode · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.openclaw-plugin/openclaw.plugin.json](.openclaw-plugin/openclaw.plugin.json)
- [.openclaw-plugin/package.json](.openclaw-plugin/package.json)
- [.pi/extensions/context-mode/package.json](.pi/extensions/context-mode/package.json)
- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [openclaw.plugin.json](openclaw.plugin.json)
- [package.json](package.json)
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



**Purpose**: This page introduces context-mode as an MCP (Model Context Protocol) plugin that achieves 94-99% context window savings through three architectural pillars: sandboxed code execution, FTS5-based knowledge management, and session continuity. It provides a high-level map of the system architecture and explains how components work together across 17 supported AI platforms. [package.json:5](), [README.md:40-43]()

**Scope**: This page covers the conceptual architecture and system-wide design decisions. For installation instructions, see **Getting Started**. For detailed explanations of individual subsystems, see **Core Concepts**, **MCP Tools**, **Hook System**, and **Platform Adapters**.

---

## The Context Window Problem

AI coding assistants face a dual challenge:

1. **Context Flooding**: Every tool call dumps raw data into the conversation context. A Playwright snapshot consumes 56 KB, GitHub issues consume 59 KB, and access logs consume 45 KB. After 30 minutes of work, 40% of the context window is filled with tool output rather than actual code and conversation. [README.md:32-35]()

2. **State Loss on Compaction**: When the context window fills, the agent compacts the conversation by dropping older messages. This process erases working memory—which files were being edited, what tasks are in progress, what errors were resolved, and what the user last requested. [README.md:32-35]()

Context-mode addresses both problems: it keeps raw data out of the context window through sandboxed execution and intent-driven filtering, and preserves session state through event capture and priority-tiered snapshots. [README.md:36-43]()

**Sources**: [README.md:32-43](), [package.json:5]()

---

## What is Context-Mode

Context-mode is an MCP server implemented in TypeScript that provides specialized tools for AI coding assistants. It runs as a subprocess alongside the AI platform (Claude Code, Gemini CLI, VS Code Copilot, Cursor, OpenCode, etc.) and exposes tools through the Model Context Protocol standard. [package.json:2-5](), [docs/platform-support.md:35-37]()

The system operates through three mechanisms:

| Mechanism | Implementation | Context Savings |
|-----------|---------------|-----------------|
| **Sandboxed Execution** | `PolyglotExecutor` spawns isolated subprocesses for 12 languages. Only result enters context. | 56 KB → 299 B (99%) |
| **Knowledge Base** | `ContentStore` indexes content into SQLite FTS5 with BM25 ranking. | 60 KB → 40 B (99%) |
| **Session Continuity** | `SessionDB` captures events in persistent storage. Snapshots restore state. | Prevents 100% state loss |

**Sources**: [package.json:2-5](), [README.md:40-43](), [docs/platform-support.md:7-13]()

---

## System Architecture Overview

```mermaid
graph TB
    subgraph "AI Platform Layer (17+ Adapters)"
        CLAUDE["Claude Code"]
        GEMINI["Gemini CLI"]
        CURSOR["Cursor"]
        OPENCODE["OpenCode"]
        OTHERS["13+ Other Platforms"]
    end
    
    subgraph "MCP Server [src/server.ts]"
        SERVER["McpServer<br/>Tools registered via SDK"]
        TOOLS["Tool Handlers<br/>ctx_execute<br/>ctx_index<br/>ctx_search<br/>ctx_batch_execute"]
    end
    
    subgraph "Hook Lifecycle [hooks/]"
        PRETOOL["PreToolUse Hook<br/>Routing Enforcement"]
        POSTTOOL["PostToolUse Hook<br/>Event Extraction"]
        PRECOMPACT["PreCompact Hook<br/>Snapshot Building"]
        SESSIONSTART["SessionStart Hook<br/>Directive Injection"]
    end
    
    subgraph "Core Execution [src/]"
        EXECUTOR["PolyglotExecutor<br/>12 language runtimes"]
        SECURITY["Security Logic<br/>Deny-only Firewall"]
    end
    
    subgraph "Storage Layer [src/]"
        STORE["ContentStore<br/>FTS5 Knowledge Base"]
        SESSION["SessionDB<br/>Persistent SQLite events"]
    end
    
    subgraph "Platform Abstraction [src/adapters/]"
        DETECT["detectPlatform()<br/>ENV & CWD detection"]
        ADAPTERS["HookAdapter implementations<br/>BaseAdapter<br/>ClaudeCodeAdapter"]
    end
    
    CLAUDE & GEMINI & CURSOR & OTHERS --> PRETOOL
    
    PRETOOL --> TOOLS
    TOOLS --> EXECUTOR
    TOOLS --> STORE
    
    EXECUTOR --> SECURITY
    
    TOOLS --> POSTTOOL
    POSTTOOL --> SESSION
    
    PRECOMPACT --> SESSION
    SESSIONSTART --> SESSION
    
    SERVER --> DETECT
    DETECT --> ADAPTERS
```

**Diagram: System Architecture and Data Flow**

The MCP server ([package.json:65]()) registers tools and communicates via stdio. The hook lifecycle intercepts tool calls to enforce routing and capture events. Core execution happens in the polyglot executor with security checks from the security bundle ([package.json:85]()). Storage is split between the ephemeral knowledge base and the persistent `SessionDB` for continuity ([package.json:85]()).

**Sources**: [package.json:85](), [docs/platform-support.md:7-15](), [README.md:40-43]()

---

## Three Core Pillars

### 1. Sandboxed Execution (Think in Code)

The system encourages the "Think in Code" paradigm: instead of reading 50 files to count functions, the agent writes a script that performs the analysis and logs only the result. [README.md:42-43](). The execution engine supports 12 languages including JavaScript, Python, Rust, and Go. [package.json:5]().

```mermaid
graph LR
    TOOL["ctx_execute"]
    EXEC["PolyglotExecutor.execute()"]
    RUNTIME["Runtime Detection<br/>(Bun/Node/Python/etc)"]
    PROC["Sandboxed Child Process"]
    TRUNC["Smart Truncation<br/>Byte instrumentation"]
    
    TOOL --> EXEC
    EXEC --> RUNTIME
    RUNTIME --> PROC
    PROC --> TRUNC
    TRUNC -->|"stdout"| CONTEXT["Agent Context"]
```

**Diagram: Execution Pipeline**

**Sources**: [README.md:42-49](), [package.json:5](), [docs/platform-support.md:38-46]()

---

### 2. Knowledge Base (FTS5)

SQLite FTS5 (Full-Text Search 5) provides fast text search with BM25 ranking. The system uses a multi-layer search fallback including Porter stemming, Trigram substrings, and Fuzzy matching with RRF fusion. [package.json:21-22](), [README.md:41]().

```mermaid
graph TB
    INPUT["Content Input<br/>(Markdown/JSON/Text)"]
    CHUNK["Chunking Strategy<br/>(Intent-driven)"]
    FTS5["SQLite FTS5 Store"]
    QUERY["ctx_search"]
    RANK["BM25 + RRF Ranking"]
    
    INPUT --> CHUNK
    CHUNK --> FTS5
    QUERY --> FTS5
    FTS5 --> RANK
```

**Diagram: Knowledge Base Architecture**

**Sources**: [package.json:21-22](), [README.md:41]()

---

### 3. Session Continuity

Session continuity enables agents to survive context window compaction. Every file edit, git operation, and task is tracked in SQLite. When the conversation compacts, a ~2KB XML resume snapshot is built from the `SessionDB` to restore the agent's state. [README.md:41]().

```mermaid
sequenceDiagram
    participant Agent
    participant Hooks as "Hook Dispatcher"
    participant SessionDB as "SessionDB (SQLite)"
    
    Agent->>Hooks: "Tool Call (ctx_execute)"
    Hooks->>SessionDB: "Capture Event (Priority P1-P4)"
    Note over Agent: Context Compaction Triggered
    Hooks->>SessionDB: "Build Snapshot (2KB XML)"
    Hooks->>Agent: "Inject Resume Directive"
```

**Diagram: Session Continuity Lifecycle**

**Sources**: [README.md:41](), [docs/platform-support.md:38-41](), [package.json:85]()

---

## Platform Integration

Context-mode supports 17+ client platforms across three hook paradigms. [docs/platform-support.md:7-13]().

| Paradigm | Platforms | Implementation |
|----------|-----------|----------------|
| **JSON stdin/stdout** | Claude Code, Gemini CLI, Cursor, etc. | Intercepts stdio streams |
| **TS Plugin** | OpenCode, KiloCode, OpenClaw | In-process TypeScript plugin |
| **MCP-only** | Zed, Pi, OMP | Standard MCP tools only |

**Sources**: [docs/platform-support.md:7-13](), [package.json:30-49]()

---

## Tool Summary

Context-mode provides a suite of MCP tools designed to protect the context window:

| Tool Name | Purpose |
|-----------|---------|
| `ctx_batch_execute` | Primary tool: replaces multiple execute/search calls with one round trip |
| `ctx_execute` | Sandboxed code execution in 12 languages |
| `ctx_execute_file` | Process files without loading content into context |
| `ctx_index` | Chunk and index content into the FTS5 knowledge base |
| `ctx_search` | 3-layer search (Porter, Trigram, Fuzzy) with BM25 ranking |
| `ctx_fetch_and_index` | Fetch URLs with HTML-to-Markdown conversion and auto-indexing |
| `ctx_stats` | Report context savings and byte accounting |
| `ctx_doctor` | Diagnostic tool for runtimes, hooks, and FTS5 |
| `ctx_upgrade` | In-place upgrade for the global plugin and hooks |

**Sources**: [package.json:5](), [docs/platform-support.md:50](), [.openclaw-plugin/openclaw.plugin.json:13-25]()

---

## Next Steps

For installation instructions specific to your platform, see **Getting Started**.

To understand the core architectural pillars in depth, see:
- **Core Concepts** - The philosophy behind context protection.
- **Hook System** - How the lifecycle events coordinate state.
- **Platform Adapters** - How the system abstracts 17+ different AI clients.

---

