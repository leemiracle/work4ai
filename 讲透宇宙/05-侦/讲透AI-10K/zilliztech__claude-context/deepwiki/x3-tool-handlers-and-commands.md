<!-- source: DeepWiki mcp.deepwiki.com · repo zilliztech/claude-context · extra page Tool Handlers and Commands · fetched 2026-11-19 -->

# Tool Handlers and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp/scripts/path-resolution-e2e.mjs](packages/mcp/scripts/path-resolution-e2e.mjs)
- [packages/mcp/src/handlers.get-indexing-status.test.ts](packages/mcp/src/handlers.get-indexing-status.test.ts)
- [packages/mcp/src/handlers.ts](packages/mcp/src/handlers.ts)
- [packages/mcp/src/snapshot.request-options.test.ts](packages/mcp/src/snapshot.request-options.test.ts)
- [packages/mcp/src/snapshot.ts](packages/mcp/src/snapshot.ts)
- [packages/mcp/src/splitter.ts](packages/mcp/src/splitter.ts)

</details>



This document provides detailed technical documentation of the four MCP tools exposed by the Claude Context MCP server and their implementation in the `ToolHandlers` class. These tools enable AI assistants to index codebases, search code semantically, manage indexes, and monitor indexing progress.

For information about the broader MCP server architecture and initialization, see [MCP Server](). For snapshot state management details, see [Snapshot Management]().

---

## Overview

The `ToolHandlers` class [packages/mcp/src/handlers.ts:10-800]() implements the business logic for all four MCP tools. It orchestrates interactions between the `Context` class from the core library, the `SnapshotManager` for state persistence, and cloud vector database collections.

**Core Responsibilities:**
- Execute tool commands received from MCP clients via stdio transport [packages/mcp/src/index.ts:121-174]().
- Validate user inputs such as absolute paths and parameter types [packages/mcp/src/handlers.ts:198-218]().
- Coordinate background indexing operations to avoid blocking the MCP protocol [packages/mcp/src/handlers.ts:370-458]().
- Manage the lifecycle of background tasks, including cancellation and cleanup via `indexingTasks` [packages/mcp/src/handlers.ts:22]().
- Synchronize local snapshot state with cloud collections [packages/mcp/src/handlers.ts:31-174]().
- Heal legacy snapshot entries (e.g., 0/0 file counts) by querying real database row counts [packages/mcp/src/handlers.ts:63-140]().
- Format search results for AI assistant consumption with metadata and code snippets [packages/mcp/src/handlers.ts:589-610]().

**Class Structure:**

```typescript
export class ToolHandlers {
    private context: Context;
    private snapshotManager: SnapshotManager;
    private indexingStats: { indexedFiles: number; totalChunks: number } | null = null;
    private currentWorkspace: string;
    /**
     * Tracks active background indexing tasks per absolute codebase path
     */
    private indexingTasks: Map<string, { controller: AbortController; promise: Promise<void> }> = new Map();

    constructor(context: Context, snapshotManager: SnapshotManager) {
        this.context = context;
        this.snapshotManager = snapshotManager;
        this.currentWorkspace = process.cwd();
    }
}
```

Sources: [packages/mcp/src/handlers.ts:10-29]()

---

## Architecture

The following diagram illustrates how the `ToolHandlers` class bridges the "Natural Language Space" (MCP Tool calls) to the "Code Entity Space" (internal classes and methods).

```mermaid
graph TB
    subgraph "Natural Language Space (MCP Protocol)"
        Client["AI Assistant<br/>(Claude Code, Cursor, etc.)"]
        ToolCall["CallToolRequestSchema"]
    end
    
    subgraph "Code Entity Space (Implementation)"
        subgraph "ToolHandlers Class"
            IndexTool["handleIndexCodebase()<br/>[handlers.ts:176]"]
            SearchTool["handleSearchCode()<br/>[handlers.ts:460]"]
            ClearTool["handleClearIndex()<br/>[handlers.ts:638]"]
            StatusTool["handleGetIndexingStatus()<br/>[handlers.ts:718]"]
            LegacyHeal["validateLegacyZeroEntries()<br/>[handlers.ts:63]"]
        end
        
        subgraph "Orchestration & State"
            Context["Context Class<br/>@zilliz/claude-context-core"]
            SnapshotMgr["SnapshotManager Class<br/>[snapshot.ts:15]"]
        end
        
        subgraph "External Systems"
            Milvus["MilvusVectorDatabase<br/>(Vector Storage)"]
            Disk["mcp-codebase-snapshot.json<br/>(Local State)"]
        end
    end
    
    Client --> ToolCall
    ToolCall -->|"index_codebase"| IndexTool
    ToolCall -->|"search_code"| SearchTool
    ToolCall -->|"clear_index"| ClearTool
    ToolCall -->|"get_indexing_status"| StatusTool
    
    IndexTool --> Context
    SearchTool --> Context
    ClearTool --> Context
    LegacyHeal --> Milvus
    
    IndexTool --> SnapshotMgr
    StatusTool --> SnapshotMgr
    LegacyHeal --> SnapshotMgr
    
    Context --> Milvus
    SnapshotMgr --> Disk
```

**Diagram: Tool Handlers Architecture and Dependencies**

Sources: [packages/mcp/src/handlers.ts:10-800](), [packages/mcp/src/index.ts:121-174](), [packages/mcp/src/snapshot.ts:15-26]()

---

## Tool Handler Methods

### 1. index_codebase Tool

**Purpose:** Index a codebase directory for hybrid search (BM25 + dense vector embeddings).

**Method:** `handleIndexCodebase(args)` [packages/mcp/src/handlers.ts:176-368]()

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `path` | string | Yes | - | Absolute path to codebase directory |
| `force` | boolean | No | `false` | Force re-indexing even if already indexed |
| `splitter` | string | No | `"ast"` | Code splitter type: `"ast"` or `"langchain"` [packages/mcp/src/splitter.ts:13-20]() |
| `customExtensions` | string[] | No | `[]` | Additional file extensions beyond defaults |
| `ignorePatterns` | string[] | No | `[]` | Additional ignore patterns |

Sources: [packages/mcp/src/index.ts:125-163](), [packages/mcp/src/handlers.ts:177-181](), [packages/mcp/src/splitter.ts:13-20]()

**Workflow Diagram:**

```mermaid
flowchart TD
    Start["handleIndexCodebase() called"] --> SyncCloud["syncIndexedCodebasesFromCloud()<br/>[handlers.ts:31]"]
    
    SyncCloud --> ResolvePath["ensureAbsolutePath()<br/>[utils.ts:16]"]
    ResolvePath --> ValidatePath["fs.existsSync() & stat.isDirectory()"]
    
    ValidatePath --> CheckIndexing["SnapshotManager.getIndexingCodebases()"]
    CheckIndexing -->|"Is Indexing"| CheckForce1{"force == true?"}
    CheckForce1 -->|"No"| ReturnError1["Error: Already indexing"]
    
    CheckIndexing -->|"Not Indexing"| CheckIndexed["SnapshotManager.getIndexedCodebases()"]
    CheckIndexed -->|"Is Indexed"| CheckForce2{"force == true?"}
    CheckForce2 -->|"No"| ReturnError2["Error: Already indexed"]
    
    CheckForce2 -->|"Yes"| ClearIndex["handleClearIndex()<br/>[handlers.ts:638]"]
    ClearIndex --> LimitCheck["Context.checkCollectionLimit()"]
    
    LimitCheck -->|"Limit Reached"| ReturnLimitError["Return COLLECTION_LIMIT_MESSAGE"]
    LimitCheck -->|"Success"| SetIndexing["SnapshotManager.setCodebaseIndexing()"]
    
    SetIndexing --> StartBg["startBackgroundIndexing()<br/>[handlers.ts:370]"]
    StartBg --> ReturnSuccess["Return: 'Started background indexing...'"]
```

**Diagram: index_codebase Workflow**

Sources: [packages/mcp/src/handlers.ts:176-368]()

---

### 2. search_code Tool

**Purpose:** Search indexed codebase using natural language queries with hybrid search (BM25 + dense vector similarity).

**Method:** `handleSearchCode(args)` [packages/mcp/src/handlers.ts:460-636]()

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `path` | string | Yes | - | Absolute path to indexed codebase directory |
| `query` | string | Yes | - | Natural language search query |
| `limit` | number | No | `10` | Maximum number of results to return (max: 50) |
| `extensionFilter` | string[] | No | `[]` | Filter results by file extensions |

Sources: [packages/mcp/src/index.ts:166-196](), [packages/mcp/src/handlers.ts:461]()

**Key Implementation Details:**

1. **Path Resolution** [packages/mcp/src/handlers.ts:474-477](): Uses `snapshotManager.findIndexedCodebasePath` to resolve the closest indexed parent directory if the provided path is a subdirectory.
2. **Snapshot Recovery** [packages/mcp/src/handlers.ts:502-507](): If the local snapshot shows a codebase is not indexed but the vector database contains the corresponding collection, the handler automatically updates the snapshot to reflect the indexed state.
3. **Filter Expression** [packages/mcp/src/handlers.ts:536-550](): Validates `extensionFilter` and constructs a Milvus-compatible filter expression (e.g., `fileExtension in [".ts", ".js"]`).
4. **Semantic Search Execution** [packages/mcp/src/handlers.ts:553-559](): Calls `context.semanticSearch` with a default similarity threshold of `0.3`.
5. **Result Formatting** [packages/mcp/src/handlers.ts:589-610](): Formats results as Markdown-style code blocks including file paths, line ranges, and language identifiers.

Sources: [packages/mcp/src/handlers.ts:460-636](), [packages/mcp/scripts/path-resolution-e2e.mjs:34-35]()

---

### 3. clear_index Tool

**Purpose:** Clear the search index for a specific codebase, removing data from both the snapshot and vector database. This tool specifically cancels any active background indexing tasks to prevent "zombie" writes to a dropped collection [packages/mcp/src/handlers.ts:16-22]().

**Method:** `handleClearIndex(args)` [packages/mcp/src/handlers.ts:638-716]()

**Workflow:**
1. **Validation**: Checks if any codebases are tracked [packages/mcp/src/handlers.ts:641-647]().
2. **Task Cancellation**: Checks `this.indexingTasks` for an active `AbortController` for the path. If found, it calls `controller.abort()` and awaits the task promise [packages/mcp/src/handlers.ts:671-683]().
3. **Cloud Deletion**: Calls `context.clearIndex(path)` to drop the Milvus collection [packages/mcp/src/handlers.ts:695]().
4. **Local Cleanup**: Calls `snapshotManager.removeCodebaseCompletely(path)` to purge all local references [packages/mcp/src/handlers.ts:697]().
5. **Persistence**: Saves the updated snapshot to disk [packages/mcp/src/handlers.ts:700]().

Sources: [packages/mcp/src/handlers.ts:16-22, 638-716]()

---

### 4. get_indexing_status Tool

**Purpose:** Get the current indexing status of a codebase, including progress percentage or completion statistics. It triggers a cloud state sync before reading the local snapshot [packages/mcp/src/handlers.get-indexing-status.test.ts:39-66]().

**Method:** `handleGetIndexingStatus(args)` [packages/mcp/src/handlers.ts:718-800]()

**Status Responses:**
- **Indexing**: Returns current percentage progress [packages/mcp/src/handlers.ts:743-753]().
- **Indexed**: Returns total files, total chunks, and whether the index hit the system limit [packages/mcp/src/handlers.ts:755-769]().
- **Failed**: Returns the error message and the progress percentage at the time of failure [packages/mcp/src/handlers.ts:771-786]().

Sources: [packages/mcp/src/handlers.ts:718-800](), [packages/mcp/src/handlers.get-indexing-status.test.ts:39-66]()

---

## Supporting Methods

### Legacy Entry Validation
To prevent "poisoning" the client with 0/0 file counts (which triggers infinite re-indexing loops), the `validateLegacyZeroEntries` method runs on startup [packages/mcp/src/handlers.ts:63-140]().

1. **Detection**: Scans for snapshot entries marked as `indexed` but with 0 files and 0 chunks [packages/mcp/src/handlers.ts:76-80]().
2. **Verification**: Probes the vector database using `vdb.hasCollection` [packages/mcp/src/handlers.ts:92]().
3. **Healing**: If the collection exists, it queries `vdb.getCollectionRowCount` and updates the snapshot with real numbers [packages/mcp/src/handlers.ts:111-127]().
4. **Pruning**: If the collection is missing or truly empty, it removes the phantom snapshot entry [packages/mcp/src/handlers.ts:102, 133]().

Sources: [packages/mcp/src/handlers.ts:63-140]()

### Background Indexing Lifecycle
**Method:** `startBackgroundIndexing()` [packages/mcp/src/handlers.ts:370-458]() handles the asynchronous indexing process using an `AbortController` to allow for clean cancellation [packages/mcp/src/handlers.ts:371](). It preserves request-level options (splitter, custom extensions) across state transitions (e.g., from indexing to indexed or failed) [packages/mcp/src/snapshot.request-options.test.ts:35-76]().

```mermaid
sequenceDiagram
    participant TH as ToolHandlers
    participant C as Context
    participant SM as SnapshotManager
    participant VDB as MilvusVectorDatabase

    TH->>C: getPreparedCollection(path)
    C->>VDB: Create Collection if missing
    TH->>C: indexCodebase(path, progressCallback, signal)
    loop Every 2 seconds
        C->>TH: progressCallback(percentage)
        TH->>SM: setCodebaseIndexing(path, percentage)
        TH->>SM: saveCodebaseSnapshot()
    end
    C-->>TH: Indexing Complete (Stats)
    TH->>SM: setCodebaseIndexed(path, stats)
    TH->>SM: saveCodebaseSnapshot()
    TH->>TH: indexingTasks.delete(path)
```

**Diagram: Background Indexing Sequence**

Sources: [packages/mcp/src/handlers.ts:370-458](), [packages/mcp/src/snapshot.request-options.test.ts:35-76]()

---

## Error Handling

### Console Redirection
To prevent `console.log` from corrupting the MCP JSON-RPC stream on `stdout`, the server redirects all standard output to `stderr` immediately upon startup [packages/mcp/src/index.ts:3-16]().

### Exception Safety
All tool handlers wrap their core logic in `try...catch` blocks to return a structured MCP error response instead of allowing the process to terminate [packages/mcp/src/handlers.ts:355-367, 612-635]().

### Collection Limits
The system checks if the vector database has reached its collection limit before starting a new index [packages/mcp/src/handlers.ts:277-292](). If the limit is reached, it returns a specific `COLLECTION_LIMIT_MESSAGE` to the user [packages/mcp/src/handlers.ts:288]().

Sources: [packages/mcp/src/index.ts:3-16](), [packages/mcp/src/handlers.ts:277-292, 355-367]()

---

