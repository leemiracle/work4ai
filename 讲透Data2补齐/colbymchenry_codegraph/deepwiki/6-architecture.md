<!-- source: DeepWiki mcp.deepwiki.com · repo colbymchenry/codegraph · page 6 Architecture · fetched 2026-11-22 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/corpus.json](.claude/skills/agent-eval/corpus.json)
- [README.md](README.md)
- [__tests__/daemon-client-liveness.test.ts](__tests__/daemon-client-liveness.test.ts)
- [__tests__/mcp-daemon.test.ts](__tests__/mcp-daemon.test.ts)
- [__tests__/mcp-index-version-warning.test.ts](__tests__/mcp-index-version-warning.test.ts)
- [__tests__/mcp-initialize.test.ts](__tests__/mcp-initialize.test.ts)
- [__tests__/mcp-tool-call-arguments.test.ts](__tests__/mcp-tool-call-arguments.test.ts)
- [__tests__/proxy-liveness-watchdog.test.ts](__tests__/proxy-liveness-watchdog.test.ts)
- [__tests__/proxy-shutdown.test.ts](__tests__/proxy-shutdown.test.ts)
- [src/bin/codegraph.ts](src/bin/codegraph.ts)
- [src/db/queries.ts](src/db/queries.ts)
- [src/extraction/grammars.ts](src/extraction/grammars.ts)
- [src/extraction/index.ts](src/extraction/index.ts)
- [src/extraction/languages/index.ts](src/extraction/languages/index.ts)
- [src/index.ts](src/index.ts)
- [src/mcp/daemon.ts](src/mcp/daemon.ts)
- [src/mcp/engine.ts](src/mcp/engine.ts)
- [src/mcp/index-version-warning.ts](src/mcp/index-version-warning.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/mcp/proxy.ts](src/mcp/proxy.ts)
- [src/mcp/session.ts](src/mcp/session.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/types.ts](src/types.ts)

</details>



This document provides a technical high-level overview of CodeGraph's internal architecture and implementation. It introduces the major subsystems, core data flow patterns, and architectural splits that enable fast, local-first code intelligence for AI assistants.

For detailed technical dives into each major subsystem, refer to the respective child pages:
- [System Architecture Overview](#6.1) — High-level architecture: major subsystems, data flow, CLI/MCP/library interfaces, daemon mode, proxy/engine/session split, worker pools, locking, and how components interact
- [Extraction Pipeline](#6.2) — Detailed explanation of code extraction: file scanning, Tree-sitter parsing, AST visiting, node/edge creation, worker threads, generated-file detection, extraction versioning, and language-specific extractors (including SFC/template extractors)
- [Reference Resolution System](#6.3) — Explain cross-file reference resolution: unresolved references, import resolution, name matching, type/receiver inference, language-specific scoping (Dart, Go, Swift, C++, VB.NET), and confidence scoring
  - [Framework Resolvers](#6.3.1) — Document the framework resolver plugin system and built-in framework resolvers
  - [Dispatch and Callback Synthesizers](#6.3.2) — Explain heuristic edge synthesis for dynamic dispatch and event emitters
- [Storage Layer](#6.4) — Document SQLite schema, QueryBuilder, migrations, caching, prepared statements, WAL mode/valve, store workers, and database optimization
- [Query and Traversal System](#6.5) — Explain graph query capabilities: search (FTS5, identifier segments, pattern matching), traversal algorithms, call graphs, impact analysis, dead code, branch guards, and ranking
- [Native Rust Kernel](#6.6) — Document the native Rust extraction kernel: architecture, supported languages, ABI/buffer wire contract, parity validation harnesses, performance characteristics, and the defer/fallback mechanism to WASM

---

## System Overview

CodeGraph is structured as a layered pipeline that transforms source files into a semantic knowledge graph. The system is designed to be local-first, performing all parsing and indexing on the user's machine without external network dependencies. It utilizes `node:sqlite` for its storage backend, ensuring a zero-native-build footprint by leveraging the SQLite engine bundled with Node.js [src/index.ts:33-36]().

### Core Architecture Diagram

This diagram bridges natural language system roles to the specific codebase entities (`src/bin/codegraph.ts`, `CodeGraph`, `ExtractionOrchestrator`, `ReferenceResolver`, `QueryBuilder`) that implement them.

```mermaid
graph TB
    subgraph "PublicInterface"
        CLI["src/bin/codegraph.ts"]
        MCPServer["src/mcp/index.ts"]
        LibraryAPI["src/index.ts"]
    end
    
    subgraph "MCPDaemonArchitecture"
        Proxy["src/mcp/proxy.ts"]
        Daemon["src/mcp/daemon.ts"]
        MCPEngine["src/mcp/engine.ts"]
        MCPSession["src/mcp/session.ts"]
    end
    
    subgraph "ExtractionLayer"
        ExtractionOrchestrator["src/extraction/index.ts"]
        ParseWorker["src/extraction/parse-pool.ts"]
        RustKernel["src/extraction/kernel.ts"]
    end
    
    subgraph "ResolutionLayer"
        ReferenceResolver["src/resolution/index.ts"]
    end
    
    subgraph "StorageLayer"
        SQLite[("codegraph.db")]
        QueryBuilder["src/db/queries.ts"]
    end
    
    CLI --> LibraryAPI
    MCPServer --> Proxy
    Proxy --> Daemon
    Daemon --> MCPEngine
    MCPEngine --> MCPSession
    MCPSession --> LibraryAPI
    
    LibraryAPI --> ExtractionOrchestrator
    LibraryAPI --> ReferenceResolver
    
    ExtractionOrchestrator --> ParseWorker
    ExtractionOrchestrator --> RustKernel
    
    ExtractionOrchestrator --> QueryBuilder
    ReferenceResolver --> QueryBuilder
    QueryBuilder --> SQLite
```

**Sources:** [src/index.ts:33-64](), [src/mcp/index.ts:37-53](), [src/extraction/index.ts:21-28]()

---

## Data Model

CodeGraph represents codebases as a directed property graph with core entities defined in `src/types.ts`.

### Core Data Entities

| Entity | Description | Code Pointer |
|------|-----------|-------------|
| **Node** | Represents code symbols like functions, classes, or routes. Includes metadata like `signature`, `docstring`, and `qualifiedName`. | `Node` [src/types.ts:140-209]() |
| **Edge** | Represents relationships like `calls`, `references`, or `implements`. Includes `provenance` (tree-sitter, scip, or heuristic). | `Edge` [src/types.ts:214-235]() |
| **File** | Metadata about tracked files, including `contentHash` for incremental sync and `nodeCount`. | `FileRecord` [src/types.ts:240-261]() |
| **Unresolved** | A reference (e.g., an import or callback) that hasn't been linked to a target node yet. | `UnresolvedReference` [src/types.ts:1-27]() |

### Node and Edge Kinds

CodeGraph supports 40+ programming languages and dialects. The extraction process identifies specific symbol types and their relationships via well-defined union types.

- **Node Kinds**: Includes structural elements like `class`, `function`, `method`, `struct`, `interface`, and specialized constructs like `route` [src/types.ts:22-48]().
- **Edge Kinds**: Relationships ranging from ownership (`contains`) to behavior (`calls`, `instantiates`, `navigates`) and type hierarchy (`extends`, `implements`) [src/types.ts:64-78]().

**Sources:** [src/types.ts:22-261](), [src/db/queries.ts:30-47]()

---

## Subsystem Interactions

### Indexing and Resolution Data Flow

The indexing process is deterministic and derived from AST analysis via Tree-sitter WASM grammars or the native Rust kernel [src/extraction/index.ts:21-27]().

```mermaid
sequenceDiagram
    participant App as "CodeGraph.indexAll()"
    participant EO as "ExtractionOrchestrator"
    participant PW as "ParseWorkerPool"
    participant RK as "materializeKernelResult()"
    participant RR as "ReferenceResolver"
    participant DB as "QueryBuilder"
    
    App->>EO: indexAll()
    loop For each file
        alt Native Kernel Supported
            EO->>RK: materializeKernelResult()
        else WASM Fallback
            EO->>PW: parse file
        end
        EO->>DB: insertNode() & insertUnresolved()
    end
    App->>RR: resolveAll()
    RR->>DB: getUnresolvedReferences()
    loop For each Unresolved
        RR->>RR: Match via ImportResolver/Frameworks
        RR->>DB: insertEdge()
    end
```

**Sources:** [src/extraction/index.ts:21-39](), [src/db/queries.ts:1-30]()

---

## Core Subsystems Overview

### System Architecture Overview
The system architecture coordinates multiple interfaces (CLI, MCP daemon/proxy mode, and programmatic library API) alongside worker pools and file watchers. For high-level details, concurrency control, and daemon lifecycles, see [System Architecture Overview](#6.1).

### Extraction Pipeline
Handles source code scanning, Tree-sitter parsing, and AST visiting. It employs worker threads to parallelize extraction and detects generated files to optimize indexing. For details, see [Extraction Pipeline](#6.2).

### Reference Resolution System
Performs cross-file reference resolution, import matching, type inference, and scoped name resolution across various languages. It also supports framework resolvers and dynamic dispatch synthesizers. For details, see [Reference Resolution System](#6.3).

### Storage Layer
Manages the SQLite database schema, prepared statements, `QueryBuilder`, database migrations, caching, and WAL mode valve configurations. For details, see [Storage Layer](#6.4).

### Query and Traversal System
Powers full-text search (FTS5), identifier segment tokenization, graph traversal algorithms, call graphs, impact analysis, and ranking mechanisms. For details, see [Query and Traversal System](#6.5).

### Native Rust Kernel
Provides high-performance native extraction for supported languages, defining an ABI buffer wire contract with parity validation and a seamless fallback mechanism to WASM. For details, see [Native Rust Kernel](#6.6).

**Sources:** [src/index.ts:33-55](), [src/extraction/index.ts:21-39](), [src/db/queries.ts:1-30]()

---

