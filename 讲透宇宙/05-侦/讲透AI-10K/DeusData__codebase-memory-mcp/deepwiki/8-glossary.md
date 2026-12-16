<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/llms.txt](docs/llms.txt)
- [docs/robots.txt](docs/robots.txt)
- [docs/sitemap.xml](docs/sitemap.xml)
- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [internal/cbm/result_spill.c](internal/cbm/result_spill.c)
- [internal/cbm/result_spill.h](internal/cbm/result_spill.h)
- [pkg/npm/README.md](pkg/npm/README.md)
- [src/cli/activation_transaction.c](src/cli/activation_transaction.c)
- [src/cli/activation_transaction.h](src/cli/activation_transaction.h)
- [src/daemon/ipc.c](src/daemon/ipc.c)
- [src/daemon/ipc.h](src/daemon/ipc.h)
- [src/daemon/ipc_internal.h](src/daemon/ipc_internal.h)
- [src/foundation/arena.c](src/foundation/arena.c)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/foundation/diagnostics.c](src/foundation/diagnostics.c)
- [src/foundation/mem.c](src/foundation/mem.c)
- [src/foundation/mem.h](src/foundation/mem.h)
- [src/foundation/platform.c](src/foundation/platform.c)
- [src/foundation/platform.h](src/foundation/platform.h)
- [src/foundation/private_file_lock.c](src/foundation/private_file_lock.c)
- [src/foundation/system_info.c](src/foundation/system_info.c)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/pipeline/pass_calls.c](src/pipeline/pass_calls.c)
- [src/pipeline/pass_definitions.c](src/pipeline/pass_definitions.c)
- [src/pipeline/pass_parallel.c](src/pipeline/pass_parallel.c)
- [src/pipeline/pipeline.c](src/pipeline/pipeline.c)
- [src/pipeline/pipeline.h](src/pipeline/pipeline.h)
- [src/pipeline/pipeline_incremental.c](src/pipeline/pipeline_incremental.c)
- [src/pipeline/pipeline_internal.h](src/pipeline/pipeline_internal.h)
- [src/pipeline/registry.c](src/pipeline/registry.c)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [tests/test_activation_diagnostic_contract.sh](tests/test_activation_diagnostic_contract.sh)
- [tests/test_activation_transaction.c](tests/test_activation_transaction.c)
- [tests/test_daemon_ipc.c](tests/test_daemon_ipc.c)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_mem.c](tests/test_mem.c)
- [tests/test_pipeline.c](tests/test_pipeline.c)
- [tests/test_registry.c](tests/test_registry.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)

</details>



This page provides detailed technical definitions of codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the **codebase-memory-mcp** project. It serves as an exhaustive technical reference mapping abstract architectural concepts to specific implementation details, data structures, and code entities.

---

## MCP (Model Context Protocol)
* **Definition:** An open standard protocol for connecting AI coding agents to data sources and execution environments. This codebase implements a native C MCP server exposing 17 specialized code graph tools over stdio.
* **Implementation:** The core JSON-RPC 2.0 message loop resides in `[src/mcp/mcp.c:1-192]()`, utilizing `yyjson` for high-performance parsing and serialization.
* **Key Functions:** `cbm_jsonrpc_parse` and response formatting helpers [src/mcp/mcp.c:154-199]().

Sources: `[src/mcp/mcp.c:1-192]()`

## QN (Qualified Name)
* **Definition:** A unique, hierarchical dot-separated string identifier for any code entity (Project, Module, Class, Function, Method, Field, Route). It follows structured naming conventions (e.g., `project.module.entity`).
* **Role:** Serves as the primary primary key and lookup index across the SQLite graph store and type resolution registries.
* **Implementation:** Stored in `cbm_node_t` [[src/store/store.h:37-47]()] and queried via statement slots such as `stmt_find_node_by_qn` [[src/store/store.c:122-122]()].

Sources: `[src/store/store.h:37-47]()`, `[src/store/store.c:122-122]()`

## gbuf (GraphBuffer)
* **Definition:** An in-memory, thread-local graph collection buffer (`cbm_gbuf_t`) used during the parallel indexing pipeline to accumulate nodes and edges prior to transaction commit.
* **Implementation:** Managed across parallel extraction passes to eliminate lock contention, supporting deferred merge and memory-budgeted deduplication [[src/pipeline/pass_parallel.c:4-12]()].

Sources: `[src/pipeline/pass_parallel.c:4-12]()`

## CBMTypeRegistry (registry)
* **Definition:** A symbol resolution table collecting all definitions (classes, structs, functions, methods, variables) discovered during early indexing passes.
* **Role:** Powers the Hybrid LSP type inference engine, allowing cross-file resolution of symbol references, imports, and call targets without requiring a running language server daemon [[src/pipeline/pipeline.c:158-162]()].

Sources: `[src/pipeline/pipeline.c:158-162]()`

## FTS5
* **Definition:** An SQLite full-text search virtual table module (`nodes_fts`) optimized for tokenized text matching.
* **Role:** Powers fast keyword searches over code identifiers, symbol names, and documentation snippets.
* **Implementation:** Initialized in the graph store schema script within `[src/store/store.c:1-212]()`.

Sources: `[src/store/store.c:1-212]()`

## BFS (Breadth-First Search)
* **Definition:** The foundational graph traversal algorithm used for impact analysis, call-chain tracing (`trace_call_path`), and dependency path discovery.
* **Implementation:** Implemented with safety limits (`MCP_DEFAULT_BFS_DEPTH`, `MCP_BFS_LIMIT`, and hard ceilings `MCP_BFS_LIMIT_MAX`) to prevent context-bomb execution freezes [[src/mcp/mcp.c:26-29]()].

Sources: `[src/mcp/mcp.c:26-29]()`

## ADR (Architectural Decision Record)
* **Definition:** Structured documentation tracking key architectural decisions in a repository.
* **Usage:** Managed via the `manage_adr` tool, enabling AI agents to read, create, and list ADR markdown files inside the project's `.codebase-memory/adr/` directory structure under standard permission settings (`ADR_DIR_PERMS` 0755) [[src/mcp/mcp.c:113-127]()].

Sources: `[src/mcp/mcp.c:113-127]()`

## WAL (Write-Ahead Logging)
* **Definition:** An SQLite journaling mode enabled on all project databases.
* **Role:** Permits simultaneous non-blocking concurrent readers (e.g., the MCP query server and 3D UI) while a single background daemon writer commits incremental index updates [[src/store/store.c:1-7]()].

Sources: `[src/store/store.c:1-7]()`

## Version Cohort & Activation Guard
* **Definition:** Mechanisms ensuring safe binary updates and atomic process handoffs. 
* **Role:** The **Version Cohort** groups compatible server/daemon binaries, while the **Activation Guard** manages transactional file replacement and lease acquisitions to prevent stale runtime conflicts during auto-updates [[src/cli/activation_transaction.c:1-50]()].

Sources: `[src/cli/activation_transaction.c:1-50]()`

## Quiescence & Mutation Lease
* **Definition:** Synchronization guarantees used by the coordination daemon. 
* **Role:** **Quiescence** verifies that background workers and file watchers have settled into an idle state before executing maintenance tasks or shutting down, whereas a **Mutation Lease** uses exclusive file locking to serialize database writes across processes [[src/daemon/ipc.c:1-35]()].

Sources: `[src/daemon/ipc.c:1-35]()`

## Cross-Repo Intelligence & infrascan
* **Definition:** Advanced intelligence subsystems that establish links across separate git repositories and parse non-code configurations.
* **Implementation:** `pass_cross_repo.h` builds `CROSS_*` edges between dependent projects, while `pass_infrascan` analyzes Dockerfiles, Kubernetes manifests, and Terraform files to generate `Resource` and `Module` infrastructure nodes [[src/mcp/mcp.c:60-61]()].

Sources: `[src/mcp/mcp.c:60-61]()`

## Soak Testing
* **Definition:** Long-running stress test pipelines that execute continuous full-index and query loops against massive repositories (such as the Linux kernel or LLVM) to catch memory leaks, slab allocator fragmentation, or thread race conditions.
* **Implementation:** Orchestrated via CI workflows and helper scripts [[scripts/smoke-test.sh:75-94]()].

Sources: `[scripts/smoke-test.sh:75-94]()`

## Structural Boosting & Fan-In / Fan-Out
* **Definition:** Graph metrics and ranking heuristics.
* **Role:** **Fan-In** (inbound edge count) and **Fan-Out** (outbound edge count) measure node connectivity via `cbm_store_node_degree` [[src/store/store.h:108-110]()]. **Structural Boosting** applies these connectivity metrics and AST profiles to promote critical architectural hubs in search results.

Sources: `[src/store/store.h:108-110]()`

## MinHash & AST Structural Profile
* **Definition:** Semantic similarity extraction primitives.
* **Role:** **MinHash** generates locality-sensitive hash signatures for code blocks to detect similarity despite refactoring, while the **AST Structural Profile** extracts skeleton shape profiles (e.g., nested control flow trees) to populate semantic relationship graphs [[internal/cbm/extract_defs.c:141-171]()].

Sources: `[internal/cbm/extract_defs.c:141-171]()`

## cbmignore & pkgmap
* **Definition:** Configuration and mapping filters.
* **Role:** `cbmignore` processes exclusion globs during the file discovery phase to prune irrelevant directories [[src/discover/discover.h:1-20]()], while `pkgmap` maps package descriptors to physical directory paths to assist import resolution.

Sources: `[src/discover/discover.h:1-20]()`

## Hybrid LSP & CBMResolvedCall
* **Definition:** Tree-sitter extension layers providing static type inference without an external Language Server.
* **Implementation:** `CBMTypeRegistry` and per-language LSP modules (`py_lsp.c`, `ts_lsp.c`, etc.) resolve call references into `CBMResolvedCall` structures, which feed definition-to-call edge mapping during pipeline pass 3 and 4 [[src/pipeline/pass_parallel.c:1-12]()].

Sources: `[src/pipeline/pass_parallel.c:1-12]()`

## hook-augment
* **Definition:** A CLI utility command designed to non-destructively inject MCP server invocation arguments and instructions into local AI coding assistant configuration files (e.g., Claude Code, Cursor, VS Code) [[src/mcp/mcp.c:51-53]()].

Sources: `[src/mcp/mcp.c:51-53]()`

## Result Spill & Charged Memory
* **Definition:** Memory back-pressure and overflow management mechanisms.
* **Role:** When indexing passes exceed configured RSS thresholds (`cbm_mem_init`), **Result Spill** offloads intermediate extraction caches from RAM to compressed temporary disk spill files, ensuring memory stays within strict operating budgets (`PP_RETAIN_TOTAL_HARD_MAX_BYTES`) [[src/pipeline/pass_parallel.c:69-73]()].

Sources: `[src/pipeline/pass_parallel.c:69-73]()`

## nomic-embed-code
* **Definition:** The lightweight code embedding model used to generate semantic vector descriptors for nodes, enabling vector similarity searches via `search_graph` with `semantic_query`.

Sources: `[src/mcp/mcp.c:1-60]()`

## SEMANTICALLY_RELATED & SIMILAR_TO
* **Definition:** Specialized semantic edge classifications in the knowledge graph.
* **Role:** `SIMILAR_TO` edges connect code blocks sharing high MinHash text overlap, whereas `SEMANTICALLY_RELATED` edges link functions exhibiting matching AST structural profiles.

Sources: `[src/pipeline/pass_parallel.c:98-100]()`

## MCPB Bundle, Scan Object, & Shard
* **Definition:** Distribution and partitioning structures.
* **Role:** An **MCPB bundle** packages pre-compiled assets and manifests for distribution; a **scan object** represents an isolated unit of file inspection during discovery; a **shard** represents partitioned index workloads for parallel multi-core execution.

Sources: `[src/pipeline/pipeline.c:1-30]()`

---

## Conceptual Bridges

### Bridge: Natural Language Space to Code Entity Space

This diagram links natural language queries issued by AI assistants to the exact C structures and storage handlers within the server implementation.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User: 'Find references to Serve'"]
    end

    subgraph "MCP_Interface_Layer"
        B["cbm_mcp_server_t (src/mcp/mcp.c)"]
        C["cbm_jsonrpc_parse (src/mcp/mcp.c)"]
    end

    subgraph "Code_Entity_Space"
        D["cbm_store_t (src/store/store.c)"]
        E["Qualified Name (QN)"]
        F["cbm_node_t (src/store/store.h)"]
        G["cbm_edge_t (CALLS)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```
Sources: `[src/mcp/mcp.c:1-192]`, `[src/store/store.c:114-154]`, `[src/store/store.h:37-68]`

### Bridge: Indexing Pipeline Data Flow

This diagram traces raw source files from disk storage through AST parsing, graph buffering, and SQLite WAL persistence.

```mermaid
graph LR
    subgraph "Source_Space"
        H["Source Files (Disk)"]
    end

    subgraph "Pipeline_Extraction"
        I["cbm_discover (src/discover/discover.h)"]
        J["cbm_extract_file (internal/cbm/cbm.h)"]
        K["cbm_gbuf_t (src/pipeline/pass_parallel.c)"]
    end

    subgraph "Storage_Space"
        L["cbm_store_t (src/store/store.c)"]
        M["SQLite WAL DB (nodes_fts)"]
    end

    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```
Sources: `[src/pipeline/pass_parallel.c:4-12]`, `[src/store/store.c:1-7]`, `[src/store/store.h:37-47]`

---

## Additional Terminology Table

| Term | Implementation Pointer | Purpose |
| :--- | :--- | :--- |
| `pass_envscan` | `[src/mcp/mcp.c:51]()` | Discovers service endpoints and environment variable references. |
| `pass_compile_commands` | `[src/mcp/mcp.c:51]()` | Parses `compile_commands.json` for C/C++ type resolution. |
| `cbm_mem_resolve_budget` | `[src/foundation/mem.c:1-50]()` | Computes dynamic RSS memory thresholds based on system RAM. |
| `yyjson` | `[src/mcp/mcp.c:104]()` | High-speed JSON parser underlying all MCP server payloads. |
| `tree-sitter` | `[internal/cbm/extract_defs.c:11]()` | Multi-language AST parsing library embedded in the binary. |
| `cbm_pipeline_lock` | `[src/pipeline/pipeline.c:169-174]()` | Spinlock protecting database stores from concurrent pipeline runs. |

Sources: `[src/mcp/mcp.c:51-104]`, `[src/foundation/mem.c:1-50]`, `[src/pipeline/pipeline.c:169-174]`