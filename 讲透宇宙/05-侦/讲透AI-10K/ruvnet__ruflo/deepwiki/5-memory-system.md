<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 5 Memory System · fetched 2026-11-19 -->

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [v3/@claude-flow/memory/docs/migration-3.0.0-alpha.18.md](v3/@claude-flow/memory/docs/migration-3.0.0-alpha.18.md)
- [v3/@claude-flow/memory/src/database-provider.test.ts](v3/@claude-flow/memory/src/database-provider.test.ts)
- [v3/@claude-flow/memory/src/database-provider.ts](v3/@claude-flow/memory/src/database-provider.ts)
- [v3/@claude-flow/memory/src/hnsw-persistence.test.ts](v3/@claude-flow/memory/src/hnsw-persistence.test.ts)
- [v3/@claude-flow/memory/src/index.test.ts](v3/@claude-flow/memory/src/index.test.ts)
- [v3/@claude-flow/memory/src/index.ts](v3/@claude-flow/memory/src/index.ts)
- [v3/@claude-flow/memory/src/rvf-backend.test.ts](v3/@claude-flow/memory/src/rvf-backend.test.ts)
- [v3/@claude-flow/memory/src/rvf-backend.ts](v3/@claude-flow/memory/src/rvf-backend.ts)
- [v3/@claude-flow/neural/examples/sona-usage.ts](v3/@claude-flow/neural/examples/sona-usage.ts)

</details>



The Memory System provides persistent storage, semantic search, and pattern learning capabilities across Ruflo's agent infrastructure. It implements a multi-tier backend resolution strategy featuring **HNSW (Hierarchical Navigable Small World)** indexing for 150x-12,500x faster search [v3/@claude-flow/memory/src/agentdb-adapter.ts:88-96](), multi-provider embeddings for semantic operations, and context persistence for infinite conversation handling [v3/@claude-flow/memory/src/index.ts:1-43]().

For agent-specific memory scopes and coordination, see [Agent System](#6). For embedding generation and similarity computation, see [Embeddings and Performance](#10). For the learning pipeline, see [Hooks and Intelligence](#7).

## Architecture Overview

The memory system uses a graceful degradation strategy across multiple backend tiers, automatically selecting the best available option at runtime based on the environment and available dependencies [v3/@claude-flow/memory/src/database-provider.ts:153-203]().

### Multi-Tier Backend Resolution

Title: "Memory Initialization and Tier Resolution Architecture"
```mermaid
graph TB
    MemoryInit["MemoryService.initialize()"] --> Tier1Check{"RvfBackend.isAvailable()"}
    Tier1Check -->|Yes| RuVector["RvfBackend<br/>[v3/@claude-flow/memory/src/rvf-backend.ts]"]
    Tier1Check -->|No| Tier2Check{"AgentDBBackend.isAvailable()"}
    Tier2Check -->|Yes| AgentDB["AgentDBBackend<br/>[v3/@claude-flow/memory/src/agentdb-backend.ts]"]
    Tier2Check -->|No| Tier3Check{"SQLiteBackend.isAvailable()"}
    Tier3Check -->|Yes| SQLite["SQLiteBackend<br/>[v3/@claude-flow/memory/src/sqlite-backend.ts]"]
    Tier3Check -->|No| JSON["SqlJsBackend<br/>[v3/@claude-flow/memory/src/sqljs-backend.ts]"]
    
    RuVector --> Operations["IMemoryBackend Methods<br/>[store/get/search/update]"]
    AgentDB --> Operations
    SQLite --> Operations
    JSON --> Operations
```
Sources: [v3/@claude-flow/memory/src/agentdb-backend.ts:202-205](), [v3/@claude-flow/memory/src/sqlite-backend.ts:216-218](), [v3/@claude-flow/memory/src/rvf-backend.ts:181-192](), [v3/@claude-flow/memory/src/database-provider.ts:153-203]()

**Backend Selection Logic**

| Tier | Backend | Use Case | Performance | Code Entity |
|------|---------|----------|-------------|----------------|
| 1 | RuVector | Production, TB-scale | 12,500x speedup | `RvfBackend` [v3/@claude-flow/memory/src/rvf-backend.ts:1-15]() |
| 2 | AgentDB | HNSW Vector Search | 150x-12,500x faster | `AgentDBBackend` [v3/@claude-flow/memory/src/agentdb-backend.ts:202-205]() |
| 3 | SQLite | Structured Queries | ACID Compliance | `SQLiteBackend` [v3/@claude-flow/memory/src/sqlite-backend.ts:216-218]() |
| 4 | Fallback | Windows/Universal | WASM Fallback | `SqlJsBackend` [v3/@claude-flow/memory/src/sqljs-backend.ts:218-220]() |

For comprehensive documentation on the 4-tier backend resolution, database providers, WAL-sidecar guards, and RVF clone-data files, see [Memory Backends](#5.1).

Sources: [v3/@claude-flow/memory/src/agentdb-backend.ts:202-205](), [v3/@claude-flow/memory/src/sqlite-backend.ts:216-218](), [v3/@claude-flow/memory/src/rvf-backend.ts:1-15](), [v3/@claude-flow/memory/src/sqljs-backend.ts:218-220]()

## Storage Layer

Ruflo utilizes a `HybridBackend` that combines `SQLiteBackend` for structured, exact-match queries and `AgentDBBackend` for high-performance vector similarity search [v3/@claude-flow/memory/src/hybrid-backend.ts:220-226](). This implementation adheres to **ADR-009** [v3/@claude-flow/memory/docs/migration-3.0.0-alpha.18.md:104-106]().

### Hybrid Data Strategy and Code Entity Mapping

Title: "Hybrid Backend Routing and Dual-Write Pipeline"
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        HybridBackend["HybridBackend<br/>[v3/@claude-flow/memory/src/hybrid-backend.ts]"]
        SQLiteBackend["SQLiteBackend<br/>[v3/@claude-flow/memory/src/sqlite-backend.ts]"]
        AgentDBBackend["AgentDBBackend<br/>[v3/@claude-flow/memory/src/agentdb-backend.ts]"]
    end

    Input["MemoryEntryInput"] --> DualWrite{"HybridBackend.dualWrite"}
    DualWrite -->|Yes| SQLiteBackend
    DualWrite -->|Yes| AgentDBBackend

    Query["HybridQuery"] --> Router["HybridBackend.queryHybrid()"]
    Router -->|Exact/Key| SQLiteBackend
    Router -->|Semantic| AgentDBBackend
    Router -->|Hybrid| Both["Merge via RRF & MMR"]
```
Sources: [v3/@claude-flow/memory/src/hybrid-backend.ts:220-226](), [v3/@claude-flow/memory/src/sqlite-backend.ts:216-218](), [v3/@claude-flow/memory/src/agentdb-backend.ts:202-205]()

For detailed documentation on context persistence, PreCompact archiving, SessionStart restoration, and Context Autopilot, see [Context Persistence](#5.2).

Sources: [v3/@claude-flow/memory/src/hybrid-backend.ts:220-226](), [v3/@claude-flow/memory/src/index.ts:1-43]()

## AgentDB v3 Controllers

AgentDB v3 introduces a modular suite of controllers managed via the `ControllerRegistry` [v3/@claude-flow/memory/src/index.ts:169-180](). These controllers govern specialized memory features, including hierarchical structures, consolidation, semantic routing, graph neural network operations, and mutation guards.

For complete documentation on the AgentDB controllers (`HierarchicalMemory`, `MemoryConsolidation`, `SemanticRouter`, `GNNService`, `RVFOptimizer`, `MutationGuard`, `AttestationLog`, `GuardedVectorBackend`) and the controller registry / auto-memory bridge, see [AgentDB v3 Controllers](#5.3).

Sources: [v3/@claude-flow/memory/src/index.ts:169-180]()

## Memory Operations

Memory operations can be invoked via CLI commands or MCP tools [v3/@claude-flow/memory/src/index.ts:1-43](). The system supports storing, retrieving, hybrid searching (BM25 + vector), and management with provenance tracking and MemPoison gating [v3/@claude-flow/memory/src/agentdb-retrieval-guard.ts:130]().

For practical guides on using memory commands and MCP tools for storing, searching, and managing memory entries with provenance, see [Memory Operations](#5.4).

Sources: [v3/@claude-flow/memory/src/index.ts:1-43](), [v3/@claude-flow/memory/src/agentdb-retrieval-guard.ts:130]()

---

**Related Documentation**:
- [Memory Backends](#5.1) — Detailed 4-tier resolution and backend capabilities.
- [Context Persistence](#5.2) — Infinite context system and ADR-051 implementation.
- [AgentDB v3 Controllers](#5.3) — Documentation for the AgentDB specialized controllers.
- [Memory Operations](#5.4) — Comprehensive guide to memory CLI commands and MCP tools.

---

