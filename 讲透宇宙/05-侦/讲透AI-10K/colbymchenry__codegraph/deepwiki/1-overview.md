<!-- source: DeepWiki mcp.deepwiki.com · repo colbymchenry/codegraph · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/corpus.json](.claude/skills/agent-eval/corpus.json)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [__tests__/name-matcher-memo-clears.test.ts](__tests__/name-matcher-memo-clears.test.ts)
- [__tests__/sync-memo-lifetime.test.ts](__tests__/sync-memo-lifetime.test.ts)
- [__tests__/sync-module-config-change.test.ts](__tests__/sync-module-config-change.test.ts)
- [__tests__/worker-teardown.test.ts](__tests__/worker-teardown.test.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/bin/codegraph.ts](src/bin/codegraph.ts)
- [src/db/queries.ts](src/db/queries.ts)
- [src/engine.ts](src/engine.ts)
- [src/extraction/grammars.ts](src/extraction/grammars.ts)
- [src/extraction/index.ts](src/extraction/index.ts)
- [src/extraction/languages/index.ts](src/extraction/languages/index.ts)
- [src/index.ts](src/index.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/resolution/frameworks/angular-router.ts](src/resolution/frameworks/angular-router.ts)
- [src/resolution/frameworks/cargo-workspace.ts](src/resolution/frameworks/cargo-workspace.ts)
- [src/resolution/frameworks/expo-modules.ts](src/resolution/frameworks/expo-modules.ts)
- [src/resolution/frameworks/rust.ts](src/resolution/frameworks/rust.ts)
- [src/types.ts](src/types.ts)

</details>



CodeGraph is a local-first code intelligence system designed to build a semantic knowledge graph from source code to accelerate AI-assisted development [README.md:3-4](). By pre-indexing code structure, relationships, and semantics into a local SQLite database, CodeGraph enables AI coding assistants (such as Claude Code, Cursor, and GitHub Copilot) to query the graph directly instead of repeatedly scanning files with raw file-system tool loops [README.md:9-12]().

Sources: [README.md:3-12](), [AGENTS.md:7-10]()

---

## Purpose and Key Benefits

When AI agents explore a codebase without structural support, they typically launch iterative file-scanning loops that consume significant context window tokens and require numerous tool invocations. CodeGraph shifts this paradigm by maintaining a persistent, real-time code property graph.

**Key Benefits:**
*   **Token Efficiency:** Achieves **30% fewer tokens** consumed per task by retrieving surgical context (exact method declarations, call sites, and type hierarchies) rather than dumping full source files [README.md:11-12]().
*   **Fewer Tool Calls:** Reduces tool invocation overhead by **25%** through single-query graph traversal of callers, callees, and impact paths [README.md:11-12]().
*   **Cross-File Precision:** Resolves complex dependencies—including polymorphic method dispatches, framework-specific routing, and import re-exports—via multi-stage reference resolution [src/extraction/tree-sitter.ts:34-45](), [src/index.ts:40-50]().
*   **100% Local-First:** Operates entirely offline within the project's `.codegraph/` directory with zero external API calls or data exfiltration [README.md:11-12](), [README.md:116-117]().
*   **Smart Deduping:** The exploration engine automatically deduplicates code spans already served earlier in the conversation session [src/mcp/tools.ts:90-98]().

Sources: [README.md:3-12](), [src/index.ts:40-50](), [src/extraction/tree-sitter.ts:34-45](), [src/mcp/tools.ts:90-98]()

---

## High-Level Repository Map

The CodeGraph repository is organized into distinct modular packages and directories, mapped below with links to their corresponding functional subsystems:

| Directory / Subsystem | Description & Key Components |
|-----------------------|------------------------------|
| `src/` | Main TypeScript engine, CLI command router (`src/bin/codegraph.ts`), Model Context Protocol (MCP) server (`src/mcp/tools.ts`), extraction orchestrator (`src/extraction/index.ts`), reference resolution engine (`src/resolution/`), and database query builder (`src/db/queries.ts`) [src/bin/codegraph.ts:1-30](), [src/db/queries.ts:1-25](), [src/extraction/index.ts:1-25](). |
| `codegraph-kernel/` | High-performance native Rust extraction kernel used for fast parsing and AST symbol emission [README.md:14-16](), [package.json:29-36](). |
| `ui/` | Svelte-based frontend application for the local browser graph viewer (`ui/src/`) [package.json:19-20](). |
| `site/` | Astro and Starlight documentation site source files and configuration collections. |
| `telemetry-*` / `src/telemetry/` | First-party opt-out telemetry collector, Cloudflare Worker ingest endpoints, and analytics reporting dashboard [src/bin/codegraph.ts:65-70](). |
| `assets/` | Logo assets, language icons, and visual UI fixtures [README.md:13-16](). |

Sources: [README.md:13-16](), [package.json:19-41](), [src/bin/codegraph.ts:1-30](), [src/db/queries.ts:1-25]()

---

## System Architecture and Data Flow

CodeGraph executes a deterministic multi-stage processing pipeline that converts raw source files into an interconnected network of `Node` and `Edge` database records [src/types.ts:130-228](). 

### Diagram: System Component Architecture
```mermaid
graph TB
    subgraph "InterfaceLayer"
        CLI["src/bin/codegraph.ts"]
        MCP["src/mcp/tools.ts"]
    end

    subgraph "CoreOrchestration"
        Engine["src/index.ts"]
        ExtractCoord["src/extraction/index.ts"]
    end

    subgraph "ParsingEngines"
        RustKernel["codegraph-kernel"]
        TSParser["src/extraction/tree-sitter.ts"]
    end

    subgraph "PersistenceLayer"
        QueryBuilder["src/db/queries.ts"]
        SQLite[".codegraph/codegraph.db"]
    end

    CLI --> Engine
    MCP --> Engine
    Engine --> ExtractCoord
    ExtractCoord --> RustKernel
    ExtractCoord --> TSParser
    ExtractCoord --> QueryBuilder
    QueryBuilder --> SQLite
```
Sources: [src/bin/codegraph.ts:1-30](), [src/index.ts:1-105](), [src/extraction/index.ts:1-25](), [src/db/queries.ts:1-25]()

### Pipeline Execution Phases
1. **Scanning & Parsing:** `scanDirectory` in `src/extraction/index.ts` walks the file tree respecting `.gitignore` rules, feeding source buffers into `extractFromSource` using either the native Rust kernel or `web-tree-sitter` Wasm parsers [src/extraction/index.ts:13-25](), [src/extraction/tree-sitter.ts:40-45]().
2. **Extraction & Storage:** Extracted symbols become `Node` entities (such as classes, functions, variables, and files) connected by `Edge` entities (such as `contains`, `calls`, `extends`) persisted via `StoreWriter` [src/types.ts:130-228](), [src/extraction/index.ts:24-25]().
3. **Reference Resolution:** `ReferenceResolver` resolves `UnresolvedReference` entries against stored symbol tables using name matchers, import mappings, and framework-specific resolver plugins [src/index.ts:40-50]().
4. **Querying & Traversal:** The MCP server or CLI queries SQLite via `QueryBuilder` using full-text search (FTS5) and graph traversal algorithms to provide surgical context to agents [src/db/queries.ts:1-50](), [src/mcp/tools.ts:1-50]().

Sources: [src/extraction/index.ts:1-50](), [src/resolution/index.ts:1-50](), [src/db/queries.ts:1-50](), [src/mcp/tools.ts:1-50]()

---

## Bridging Natural Language to Code Entities

The following diagrams bridge the gap between user natural language intent and the underlying system components and code entities.

### Diagram: Semantic Query Translation Flow
```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        NL["User prompt: 'Where is fetchApi called and what does it impact?'"]
        Agent["AI Assistant (Claude Code)"]
    end

    subgraph "MCPToolDispatch"
        ToolExplore["codegraph_explore"]
        ToolCallers["codegraph_callers"]
        ToolImpact["codegraph_impact"]
    end

    subgraph "CodeEntitySpace"
        NodeTable["nodes table"]
        EdgeTable["edges table"]
        QueryEngine["QueryBuilder<br/>src/db/queries.ts"]
    end

    NL --> Agent
    Agent --> ToolExplore
    Agent --> ToolCallers
    Agent --> ToolImpact
    ToolExplore --> QueryEngine
    ToolCallers --> QueryEngine
    ToolImpact --> QueryEngine
    QueryEngine --> NodeTable
    QueryEngine --> EdgeTable
    EdgeTable --> Agent
```
Sources: [src/mcp/tools.ts:1-100](), [src/db/queries.ts:1-100]()

### Diagram: Concrete Symbol Resolution and Traversal
```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        Prompt["'Find callers of fetchApi'"]
    end

    subgraph "EngineAndResolutionSpace"
        Match["matchMethodCall()<br/>src/resolution/name-matcher.ts"]
        ImportRes["resolveViaImport()<br/>src/resolution/import-resolver.ts"]
    end

    subgraph "CodeEntitySpace"
        UnresolvedRef["UnresolvedReference<br/>referenceName: 'fetchApi'"]
        ResolvedRef["ResolvedRef<br/>targetNodeId: 'node_abc123'"]
        CallEdge["Edge<br/>kind: 'calls', source: 'fn_main', target: 'node_abc123'"]
    end

    Prompt --> UnresolvedRef
    UnresolvedRef --> Match
    Match --> ImportRes
    ImportRes --> ResolvedRef
    ResolvedRef --> CallEdge
```
Sources: [src/index.ts:40-60](), [src/db/queries.ts:1-100]()

---

