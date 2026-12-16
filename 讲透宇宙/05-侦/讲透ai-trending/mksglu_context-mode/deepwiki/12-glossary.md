<!-- source: DeepWiki mcp.deepwiki.com · repo mksglu/context-mode · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.gitignore](.gitignore)
- [.openclaw-plugin/openclaw.plugin.json](.openclaw-plugin/openclaw.plugin.json)
- [.openclaw-plugin/package.json](.openclaw-plugin/package.json)
- [.pi/extensions/context-mode/package.json](.pi/extensions/context-mode/package.json)
- [README.md](README.md)
- [cli.bundle.mjs](cli.bundle.mjs)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/adr/0004-stats-strict-compression-formula.md](docs/adr/0004-stats-strict-compression-formula.md)
- [docs/platform-support.md](docs/platform-support.md)
- [hooks/security.bundle.mjs](hooks/security.bundle.mjs)
- [hooks/session-db.bundle.mjs](hooks/session-db.bundle.mjs)
- [hooks/session-extract.bundle.mjs](hooks/session-extract.bundle.mjs)
- [hooks/session-snapshot.bundle.mjs](hooks/session-snapshot.bundle.mjs)
- [openclaw.plugin.json](openclaw.plugin.json)
- [package.json](package.json)
- [server.bundle.mjs](server.bundle.mjs)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [src/db-base.ts](src/db-base.ts)
- [src/executor.ts](src/executor.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/search/unified.ts](src/search/unified.ts)
- [src/session/analytics.ts](src/session/analytics.ts)
- [src/session/event-emit.ts](src/session/event-emit.ts)
- [src/session/extract.ts](src/session/extract.ts)
- [src/session/model-prices.json](src/session/model-prices.json)
- [src/session/pricing.ts](src/session/pricing.ts)
- [src/store.ts](src/store.ts)
- [src/types.ts](src/types.ts)
- [stats.json](stats.json)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [tests/analytics/format-report.test.ts](tests/analytics/format-report.test.ts)
- [tests/core/executor.test.ts](tests/core/executor.test.ts)
- [tests/core/search.test.ts](tests/core/search.test.ts)
- [tests/executor.test.ts](tests/executor.test.ts)
- [tests/hook-runtime-resolution.test.ts](tests/hook-runtime-resolution.test.ts)
- [tests/hooks/codex-goal-compact.test.ts](tests/hooks/codex-goal-compact.test.ts)
- [tests/runtime.test.ts](tests/runtime.test.ts)
- [tests/session/detect-locale-esm.test.ts](tests/session/detect-locale-esm.test.ts)
- [tests/session/event-emit.test.ts](tests/session/event-emit.test.ts)
- [tests/session/extract-agent-usage.test.ts](tests/session/extract-agent-usage.test.ts)
- [tests/session/extract-multilang.test.ts](tests/session/extract-multilang.test.ts)
- [tests/session/pricing.test.ts](tests/session/pricing.test.ts)
- [tests/session/real-bytes-stats.test.ts](tests/session/real-bytes-stats.test.ts)
- [tests/session/session-goal.test.ts](tests/session/session-goal.test.ts)
- [tests/store.test.ts](tests/store.test.ts)
- [tests/util/db-base-platform-gate.test.ts](tests/util/db-base-platform-gate.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used throughout the `context-mode` project. It serves as a technical reference for onboarding engineers to understand the internal language and architectural components of the system.

## Core Architectural Terms

### Context Window Protection
The primary objective of the system: preventing the LLM's context window from being saturated by raw tool outputs. Instead of returning large data structures (like 50KB of JSON or a full directory listing) directly to the LLM, the system executes the logic in a sandbox and returns only the summarized result or a pointer to the indexed content.
- **Implementation**: Managed via tools like `ctx_execute`, `ctx_execute_file`, and `ctx_batch_execute`.
- **Code Pointer**: [package.json:5-5](), [.openclaw-plugin/openclaw.plugin.json:12-26]()

### Hook Lifecycle
A series of execution points where `context-mode` intercepts platform behavior to manage state and security.
1.  **SessionStart**: Initializes the session and injects routing rules.
2.  **PreToolUse**: Evaluates security policies and redirects generic tool calls to `context-mode` tools.
3.  **PostToolUse**: Captures events (file edits, command outputs) for the SessionDB.
4.  **PreCompact**: Triggered before the platform truncates history; builds a "Resume Snapshot" to maintain continuity.
- **Implementation**: Managed by the `hook` command which routes to platform-specific scripts.
- **Code Pointer**: [cli.bundle.mjs:1-5](), [src/session/extract.ts:72-81]()

### Resume Snapshot
A compact XML-formatted summary generated during the `PreCompact` hook. It contains prioritized "Context Entities" (P1-P4) that allow the LLM to recover its state after the platform clears its short-term memory.
- **Implementation**: Built by `hooks/session-snapshot.bundle.mjs`.
- **Code Pointer**: [package.json:85-85]()

---

## Code Entity Mapping

The following diagrams bridge the gap between high-level concepts and specific code entities.

### Diagram: Request Flow and Code Entities
This diagram shows how a tool request flows through the system's core modules and bundles.

```mermaid
graph TD
    subgraph "Platform_Interface"
        A["LLM_Tool_Call"]
    end

    subgraph "Hook_System"
        B["session-extract.bundle.mjs"]
        C["security.bundle.mjs"]
    end

    subgraph "Server_Logic"
        D["server.bundle.mjs"]
        E["executor.ts (Polyglot)"]
        F["store.ts (FTS5)"]
        G["session-db.bundle.mjs"]
    end

    A --> C
    C --> D
    D --> E
    D --> F
    E --> B
    B --> G
```
**Sources:** [package.json:85-85](), [src/session/extract.ts:1-6](), [cli.bundle.mjs:1-10]()

### Diagram: Storage and Search Architecture
This diagram maps the "Knowledge Base" and "Session History" concepts to specific SQLite implementations.

```mermaid
graph LR
    subgraph "Storage_Engines"
        DB1[("SessionDB (better-sqlite3)")]
        DB2[("ContentStore (FTS5 + BM25)")]
    end

    subgraph "Logic_Implementation"
        H1["src/session/db.ts"]
        H2["src/store.ts"]
        S1["src/search/unified.ts"]
    end

    H1 --- DB1
    H2 --- DB2
    S1 --> H2
    
    subgraph "Search_Interface"
        Search["ctx_search"] --> S1
    end
```
**Sources:** [package.json:107-107](), [src/session/extract.ts:15-62](), [src/search/unified.ts:1-10]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BM25** | Best Matching 25; the ranking algorithm used by SQLite FTS5 for search relevance. | [package.json:21-22]() |
| **FTS5** | Full-Text Search version 5; the SQLite extension used for the knowledge base. | [package.json:5-5]() |
| **MCP** | Model Context Protocol; the standard for communication between LLMs and tools. | [package.json:106-106]() |
| **P1-P4** | Priority tiers for session events. P1 (Critical: rules, files, tasks) to P5 (Low). | [src/session/extract.ts:24-25]() |
| **Polyglot** | Refers to the execution engine supporting 12 languages (JS, TS, Python, Go, Rust, PHP, etc.). | [cli.bundle.mjs:154-170]() |
| **Routing Block** | Instructions injected to ensure the LLM uses `ctx_*` tools instead of raw shell commands. | [README.md:51-51]() |
| **Bytes Avoided** | Metrics tracking how much data was kept out of the context window. | [src/session/extract.ts:32-32]() |
| **Bytes Retrieved** | Metrics tracking the cost the model paid to access kept-out content. | [src/session/extract.ts:41-41]() |

---

## System Components

### Polyglot Executor
The engine responsible for running code in a temporary, sandboxed environment. It handles runtime detection (e.g., finding `bun`, `node`, or `python3`) and script execution across Windows and Unix.
- **Key Functions**: `detectRuntimes`, `resolveHookRuntime`, `resolveJavascriptRuntime`.
- **Sources**: [cli.bundle.mjs:154-170](), [cli.bundle.mjs:189-200]()

### ContentStore (FTS5)
Manages the search-optimized knowledge base. It handles chunking and indexing of content from files or URLs. It utilizes `better-sqlite3` for persistence.
- **Key Functionality**: Search fallback (Porter, Trigram, Fuzzy) and RRF fusion.
- **Sources**: [package.json:107-107](), [src/search/unified.ts:1-10]()

### SessionDB / Event Extractor
A system that captures 13 categories of events (e.g., `file_read`, `git`, `task`, `intent`) from tool calls. It calculates costs based on model-specific pricing and tracks "Bytes Avoided" to prove context savings.
- **Key Class/Interface**: `SessionEvent`, `extractFileAndRule`.
- **Sources**: [src/session/extract.ts:15-62](), [src/session/extract.ts:176-180]()

### Platform Adapters
The architecture that allows `context-mode` to support 17+ platforms. It abstracts differences in how hooks are registered and how tools are invoked (JSON stdin/stdout vs. TS Plugin).
- **Key Files**: `src/adapters/` directory, `package.json` entry points.
- **Sources**: [package.json:51-57](), [.openclaw-plugin/openclaw.plugin.json:1-10]()