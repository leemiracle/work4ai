<!-- source: DeepWiki mcp.deepwiki.com · repo zilliztech/claude-context · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/core/jest.config.cjs](packages/core/jest.config.cjs)
- [packages/core/src/context.ignore-patterns.test.ts](packages/core/src/context.ignore-patterns.test.ts)
- [packages/core/src/context.ts](packages/core/src/context.ts)
- [packages/core/src/sync/merkle.ts](packages/core/src/sync/merkle.ts)
- [packages/core/src/sync/synchronizer.ts](packages/core/src/sync/synchronizer.ts)
- [packages/core/src/vectordb/milvus-restful-vectordb.ts](packages/core/src/vectordb/milvus-restful-vectordb.ts)
- [packages/core/src/vectordb/milvus-vectordb.ts](packages/core/src/vectordb/milvus-vectordb.ts)
- [packages/core/src/vectordb/types.ts](packages/core/src/vectordb/types.ts)
- [packages/mcp/CONTRIBUTING.md](packages/mcp/CONTRIBUTING.md)
- [packages/mcp/README.md](packages/mcp/README.md)
- [packages/mcp/scripts/path-resolution-e2e.mjs](packages/mcp/scripts/path-resolution-e2e.mjs)
- [packages/mcp/src/handlers.ts](packages/mcp/src/handlers.ts)
- [packages/mcp/src/snapshot.ts](packages/mcp/src/snapshot.ts)

</details>



This glossary defines technical terms, jargon, and abbreviations specific to the **Claude Context** codebase. It is designed to help onboarding engineers navigate the relationships between high-level concepts and their implementations in the code.

## Core Concepts

### Semantic Search
A search technique that finds relevant code based on meaning rather than keyword matching. It uses vector embeddings to represent code snippets in a high-dimensional space.
*   **Implementation**: Orchestrated by the `Context` class which combines an `Embedding` provider and a `VectorDatabase` [packages/core/src/context.ts:126-140]().
*   **Data Flow**: AI Assistant calls `search_code` -> `Context.search()` -> `Embedding.embed()` -> `VectorDatabase.search()`.
*   **Code Pointers**:
    *   [packages/core/src/context.ts:102-111]() (ContextConfig definition)
    *   [packages/core/src/vectordb/milvus-vectordb.ts:23-23]() (Milvus implementation of search)

### Hybrid Search
A search strategy that combines dense vector search (semantic) with sparse vector search (keyword/BM25-like) to improve retrieval accuracy.
*   **Implementation**: Utilizes `createHybridCollection` and `hybridSearch` methods within the `VectorDatabase` interface [packages/core/src/vectordb/types.ts:64-111]().
*   **Code Pointers**:
    *   [packages/core/src/vectordb/types.ts:21-26]() (HybridSearchRequest definition)
    *   [packages/core/src/vectordb/milvus-vectordb.ts:1-1]() (Imports `FunctionType` for sparse vector generation)

### Code Chunking
The process of breaking down large source files into smaller, semantically meaningful pieces (chunks) for indexing.
*   **Implementation**: Handled by the `Splitter` interface, primarily the `AstCodeSplitter` which uses Tree-sitter for syntax-aware splitting [packages/core/src/context.ts:139-139]().
*   **Code Pointers**:
    *   [packages/core/src/context.ts:127-140]() (Default initialization of `AstCodeSplitter` with 2500 chunk size and 300 overlap)
    *   [packages/core/src/splitter/index.ts:1-5]() (Splitter interface and CodeChunk definition)

### Merkle Tree (Merkle DAG)
A data structure used for efficient change detection in the codebase. It allows the system to identify which files have changed without re-scanning every byte of the codebase on every pass.
*   **Implementation**: The `MerkleDAG` class handles node creation and comparison between different states of the file system [packages/core/src/sync/merkle.ts:11-18]().
*   **Code Pointers**:
    *   [packages/core/src/sync/synchronizer.ts:7-22]() (Integration of `MerkleDAG` in `FileSynchronizer`)
    *   [packages/core/src/sync/merkle.ts:81-89]() (Comparison logic for added/removed nodes)

---

## Technical Terms

### MCP (Model Context Protocol)
A protocol that allows AI assistants (like Claude) to connect to external tools and data sources.
*   **Implementation**: The `@zilliz/claude-context-mcp` package implements an MCP server using `stdio` transport [packages/mcp/CONTRIBUTING.md:51-57]().
*   **Code Pointers**:
    *   [packages/mcp/README.md:4-4]() (Overview of MCP integration)
    *   [packages/mcp/CONTRIBUTING.md:60-75]() (Definition of MCP tools: `index_codebase`, `search_code`, `clear_index`)

### Snapshot
A persistent state management system for tracking indexed codebases, including their status (indexed/indexing/failed) and file counts.
*   **Implementation**: Managed by the `SnapshotManager` which persists state to `~/.context/mcp-codebase-snapshot.json` [packages/mcp/src/snapshot.ts:15-26](). It supports V1 and V2 formats for backward compatibility [packages/mcp/src/snapshot.ts:31-98]().
*   **Code Pointers**:
    *   [packages/mcp/src/snapshot.ts:106-137]() (V2 format processing and interrupted indexing recovery)
    *   [packages/mcp/src/handlers.ts:71-135]() (`validateLegacyZeroEntries` logic for snapshot healing)

### Embedding Provider
An external service or local model used to convert text into numerical vectors.
*   **Implementation**: Abstracted by the `Embedding` base class. Supported providers include OpenAI, VoyageAI, Gemini, and Ollama [packages/mcp/README.md:31-39]().
*   **Code Pointers**:
    *   [packages/core/src/context.ts:128-132]() (Default OpenAI provider initialization)
    *   [packages/mcp/README.md:123-153]() (Ollama local embedding configuration)

### File Synchronization
The process that monitors the local file system and updates the vector database incrementally using Merkle trees.
*   **Implementation**: Handled by the `FileSynchronizer` which calculates file hashes and maintains the Merkle DAG [packages/core/src/sync/synchronizer.ts:7-22]().
*   **Code Pointers**:
    *   [packages/core/src/sync/synchronizer.ts:44-102]() (Recursive file hash generation with exclusion logic)
    *   [packages/core/src/context.ts:124-124]() (Context maintains a map of synchronizers per codebase)

---

## Code-to-Natural-Language Mapping

### Indexing Pipeline Diagram
The following diagram bridges the natural language concept of "Indexing a codebase" to the specific classes and functions in the code.

**Title: Indexing Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests Indexing"]
        B["Scan Filesystem"]
        C["Check for Changes"]
        D["Chunk Code"]
        E["Store Vectors"]
    end

    subgraph "Code Entity Space"
        A --> F["Context.indexCodebase()"]
        F --> G["FileSynchronizer.generateFileHashes()"]
        G --> H["MerkleDAG.compare()"]
        H --> I["AstCodeSplitter.split()"]
        I --> J["MilvusVectorDatabase.insert()"]
    end

    F -- "Uses" --> K["FileSynchronizer.getSnapshotPath()"]
    J -- "Wait for Index" --> L["MilvusVectorDatabase.waitForIndexReady()"]
    F -- "Tracks Progress" --> M["SnapshotManager.setCodebaseIndexing()"]
```
**Sources**: [packages/core/src/context.ts:113-125](), [packages/core/src/sync/synchronizer.ts:44-102](), [packages/core/src/vectordb/milvus-vectordb.ts:111-126](), [packages/mcp/src/snapshot.ts:146-160]()

### Search Execution Diagram
This diagram maps the "Search" command from an AI Assistant to the internal logic of the system.

**Title: Search Execution Logic**
```mermaid
graph LR
    subgraph "AI Assistant (Claude)"
        M["search_code tool call"]
    end

    subgraph "MCP Server Layer"
        M --> N["ToolHandlers.search_code()"]
    end

    subgraph "Core Engine"
        N --> O["Context.search()"]
        O --> P["OpenAIEmbedding.embed()"]
        P --> Q["MilvusVectorDatabase.ensureLoaded()"]
        Q --> R["MilvusVectorDatabase.search()"]
    end

    R -- "Result" --> S["VectorSearchResult"]
    S -- "Format" --> M
```
**Sources**: [packages/core/src/context.ts:113-125](), [packages/core/src/vectordb/milvus-vectordb.ts:84-90](), [packages/core/src/vectordb/types.ts:103-103](), [packages/mcp/src/handlers.ts:10-29]()

---

## Abbreviations Reference

| Abbreviation | Full Term | Context / Code Pointer |
| :--- | :--- | :--- |
| **VDB** | Vector Database | Refers to the `VectorDatabase` interface in [packages/core/src/vectordb/types.ts:49-49]() |
| **DAG** | Directed Acyclic Graph | Used in the `MerkleDAG` implementation for change tracking [packages/core/src/sync/merkle.ts:11-11]() |
| **gRPC** | Google Remote Procedure Call | Protocol used by `MilvusClient` in the standard implementation [packages/core/src/vectordb/milvus-vectordb.ts:43-50]() |
| **REST** | REpresentational State Transfer | HTTP-based implementation for restricted environments like VS Code [packages/core/src/vectordb/milvus-restful-vectordb.ts:60-60]() |
| **AST** | Abstract Syntax Tree | Used by `AstCodeSplitter` for syntax-aware code parsing [packages/core/src/context.ts:139-139]() |
| **MCP** | Model Context Protocol | The communication standard used by the server in [packages/mcp/README.md:4-4]() |
| **RRF** | Reciprocal Rank Fusion | A reranking strategy used in hybrid search [packages/core/src/vectordb/types.ts:35-35]() |

---
**Sources**:
*   `packages/core/src/context.ts` [102-111, 126-140, 113-125]()
*   `packages/core/src/vectordb/milvus-vectordb.ts` [23-23, 43-50, 84-90, 111-126]()
*   `packages/core/src/vectordb/milvus-restful-vectordb.ts` [60-60]()
*   `packages/core/src/vectordb/types.ts` [21-26, 35-35, 49-49, 64-111, 154-154]()
*   `packages/core/src/sync/synchronizer.ts` [7-32, 44-102]()
*   `packages/core/src/sync/merkle.ts` [11-18, 67-89]()
*   `packages/mcp/README.md` [4-4, 31-39, 123-153]()
*   `packages/mcp/CONTRIBUTING.md` [51-57, 60-75]()
*   `packages/mcp/src/snapshot.ts` [15-33, 98-144, 146-160]()
*   `packages/mcp/src/handlers.ts` [10-29, 71-135]()