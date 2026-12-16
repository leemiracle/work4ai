<!-- source: DeepWiki mcp.deepwiki.com · repo zilliztech/claude-context · extra page Snapshot Management · fetched 2026-11-19 -->

# Snapshot Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp/scripts/path-resolution-e2e.mjs](packages/mcp/scripts/path-resolution-e2e.mjs)
- [packages/mcp/scripts/sync-lock-e2e.mjs](packages/mcp/scripts/sync-lock-e2e.mjs)
- [packages/mcp/src/config.ts](packages/mcp/src/config.ts)
- [packages/mcp/src/embedding.ts](packages/mcp/src/embedding.ts)
- [packages/mcp/src/handlers.ts](packages/mcp/src/handlers.ts)
- [packages/mcp/src/snapshot.ts](packages/mcp/src/snapshot.ts)
- [packages/mcp/src/sync.ts](packages/mcp/src/sync.ts)
- [packages/mcp/src/utils.ts](packages/mcp/src/utils.ts)

</details>



## Purpose and Scope

The Snapshot Management system provides local state persistence for the MCP server, tracking which codebases are indexed, currently indexing, or have failed indexing attempts. It uses a JSON file stored at `~/.context/mcp-codebase-snapshot.json` to maintain state across MCP server restarts and synchronize with cloud vector database collections.

This page covers the snapshot file formats, the `SnapshotManager` class, state transitions, cloud synchronization logic, and request-level option persistence. It also details the recovery mechanisms for legacy or corrupted state.

**Sources:** [packages/mcp/src/snapshot.ts:23-26](), [packages/mcp/src/config.ts:28-78]()

## Snapshot File Formats

### Format Evolution: V1 to V2

The snapshot system supports two formats with automatic migration from V1 to V2 on load. V2 introduces `CodebaseInfo` objects that store granular metadata including request-level configuration options like custom splitters and ignore patterns.

**V1 Format (Legacy)**

```mermaid
graph TB
    subgraph "V1 [CodebaseSnapshotV1 Structure]"
        V1Root["CodebaseSnapshotV1"]
        V1Indexed["indexedCodebases: string[]"]
        V1Indexing["indexingCodebases: string[] | Record<string, number>"]
        V1Updated["lastUpdated: string"]
        
        V1Root --> V1Indexed
        V1Root --> V1Indexing
        V1Root --> V1Updated
    end
    
    subgraph "V1Example [Example V1 Snapshot]"
        V1JSON["{
  'indexedCodebases': [
    '/home/dev/project-a'
  ],
  'indexingCodebases': {
    '/home/dev/project-c': 45
  },
  'lastUpdated': '2024-01-15T10:30:00Z'
}"]
    end
    
    V1Root -.->|"Example"| V1JSON
```

**Sources:** [packages/mcp/src/config.ts:28-32](), [packages/mcp/src/snapshot.ts:38-93]()

**V2 Format (Current)**

```mermaid
graph TB
    subgraph "V2 [CodebaseSnapshotV2 Structure]"
        V2Root["CodebaseSnapshotV2"]
        V2Format["formatVersion: 'v2'"]
        V2Codebases["codebases: Record<string, CodebaseInfo>"]
        V2Updated["lastUpdated: string"]
        
        V2Root --> V2Format
        V2Root --> V2Codebases
        V2Root --> V2Updated
        
        V2Codebases --> InfoTypes["CodebaseInfo Union Type"]
        
        InfoTypes --> Indexed["CodebaseInfoIndexed<br/>━━━━━━━━<br/>status: 'indexed'<br/>indexedFiles: number<br/>totalChunks: number<br/>requestSplitter?: 'ast' | 'langchain'<br/>lastUpdated: string"]
        
        InfoTypes --> Indexing["CodebaseInfoIndexing<br/>━━━━━━━━<br/>status: 'indexing'<br/>indexingPercentage: number<br/>requestIgnorePatterns?: string[]<br/>lastUpdated: string"]
        
        InfoTypes --> Failed["CodebaseInfoIndexFailed<br/>━━━━━━━━<br/>status: 'indexfailed'<br/>errorMessage: string<br/>lastAttemptedPercentage?: number<br/>lastUpdated: string"]
    end
```

**Sources:** [packages/mcp/src/config.ts:34-78](), [packages/mcp/src/snapshot.ts:98-144]()

## Codebase State Machine

### State Definitions

The snapshot system tracks codebases in three distinct states defined in `packages/mcp/src/config.ts`. State transitions preserve `CodebaseIndexOptions` (splitter type, custom extensions, and ignore patterns) to ensure consistency during retries or re-indexing.

```mermaid
stateDiagram-v2
    [*] --> not_found: Codebase not in snapshot
    not_found --> indexing: setCodebaseIndexing()
    indexing --> indexed: setCodebaseIndexed()
    indexing --> indexfailed: setCodebaseIndexFailed()
    indexed --> indexing: setCodebaseIndexing()<br/>(force reindex)
    indexfailed --> indexing: setCodebaseIndexing()<br/>(retry)
    indexed --> [*]: removeCodebaseCompletely()
    
    indexing: status: 'indexing'<br/>indexingPercentage: number<br/>requestSplitter: string
    indexed: status: 'indexed'<br/>indexedFiles: number<br/>totalChunks: number
    indexfailed: status: 'indexfailed'<br/>errorMessage: string<br/>lastAttemptedPercentage: number
```

**Sources:** [packages/mcp/src/snapshot.ts:339-404](), [packages/mcp/src/config.ts:50-72]()

## SnapshotManager Class Architecture

### Class Overview

The `SnapshotManager` class in `packages/mcp/src/snapshot.ts` acts as the central orchestrator for state persistence. It manages an internal `codebaseInfoMap` and handles atomic file operations.

```mermaid
graph TB
    subgraph "SnapshotManager [SnapshotManager Class]"
        Constructor["constructor()<br/>━━━━━━━━<br/>Path: ~/.context/mcp-codebase-snapshot.json"]
        
        StateTracking["Internal State<br/>━━━━━━━━<br/>indexedCodebases: string[]<br/>indexingCodebases: Map<string, number><br/>codebaseInfoMap: Map<string, CodebaseInfo>"]
        
        LoadSave["Load/Save Operations<br/>━━━━━━━━<br/>loadCodebaseSnapshot()<br/>saveCodebaseSnapshot()"]
        
        StateOps["State Management<br/>━━━━━━━━<br/>setCodebaseIndexing()<br/>setCodebaseIndexed()<br/>setCodebaseIndexFailed()"]
        
        Locking["Concurrency Control<br/>━━━━━━━━<br/>acquireLock()<br/>releaseLock()<br/>mergeExternalEntry()"]
    end
    
    Constructor --> StateTracking
    StateTracking --> LoadSave
    StateTracking --> StateOps
    LoadSave --> Locking
```

**Sources:** [packages/mcp/src/snapshot.ts:15-26](), [packages/mcp/src/snapshot.ts:339-588]()

## File Loading and Validation

### Loading Process

When the MCP server starts, it initializes the `SnapshotManager` which loads existing state from disk.

```mermaid
sequenceDiagram
    participant MCP as "ContextMcpServer"
    participant SM as "SnapshotManager"
    participant FS as "File System"
    
    MCP->>SM: loadCodebaseSnapshot()
    SM->>FS: Check if snapshot file exists
    
    alt File Exists
        FS-->>SM: JSON data
        SM->>SM: Parse JSON
        
        alt V2 Format
            SM->>SM: loadV2Format()
            Note over SM: Reset 'indexing' to 'indexfailed'<br/>(interrupted by restart)
        else V1 Format
            SM->>SM: loadV1Format()
            Note over SM: Convert string[] to CodebaseInfoIndexed
        end
        
        SM->>SM: saveCodebaseSnapshot()
        Note over SM: Persist migrated V2 format
    end
```

**Sources:** [packages/mcp/src/snapshot.ts:447-474](), [packages/mcp/src/snapshot.ts:122-131]()

### Stale State Detection
During initialization, the `ToolHandlers` class executes `validateLegacyZeroEntries()` to clean up suspicious or orphaned state. This prevents "infinite reindex loops" caused by 0/0 entries.

1.  **Identify Suspicious Entries**: Finds codebases with `status: 'indexed'` but `indexedFiles: 0` and `totalChunks: 0` [packages/mcp/src/handlers.ts:76-80]().
2.  **Verify Collection**: Checks if a corresponding collection exists in the `VectorDatabase` [packages/mcp/src/handlers.ts:91-92]().
3.  **Heal or Remove**:
    *   If the collection exists with data, it rewrites the snapshot with the real row count [packages/mcp/src/handlers.ts:118-128]().
    *   If the collection is missing or empty, it removes the entry entirely [packages/mcp/src/handlers.ts:102-133]().

**Sources:** [packages/mcp/src/handlers.ts:71-140]()

## Cloud Synchronization and Locking

### Global Sync Lock
The `SyncManager` implements a global file-based locking mechanism to prevent multiple MCP processes from re-indexing the same codebase simultaneously.

| Property | Value | Source |
|----------|-------|--------|
| Lock Path | `~/.context/mcp-sync.lock` | [packages/mcp/src/sync.ts:72-74]() |
| Default Stale Timeout | 10 Minutes | [packages/mcp/src/sync.ts:12]() |
| Owner Tracking | `owner.json` (pid, token, acquiredAt) | [packages/mcp/src/sync.ts:99-103]() |

The system detects stale locks by checking the modification time (`mtimeMs`) of the lock directory. If it exceeds `CLAUDE_CONTEXT_SYNC_LOCK_STALE_MS`, the lock is reclaimed [packages/mcp/src/sync.ts:115-129]().

### Synchronization Logic
The `SyncManager` iterates through all codebases marked as `indexed` in the snapshot and calls `context.reindexByChange()`.

```mermaid
graph TB
    subgraph "SyncProcess [SyncManager.handleSyncIndex]"
        Lock["acquireGlobalSyncLock()"]
        GetIndexed["snapshotManager.getIndexedCodebases()"]
        Loop["For each codebase"]
        GetInfo["snapshotManager.getCodebaseInfo(path)"]
        Reindex["context.reindexByChange(path, options)"]
        
        Lock --> GetIndexed
        GetIndexed --> Loop
        Loop --> GetInfo
        GetInfo --> Reindex
    end
```

**Sources:** [packages/mcp/src/sync.ts:159-185](), [packages/mcp/src/sync.ts:163]()

## Concurrency and Read-Merge Strategy

To handle concurrent modifications to the snapshot file, the `saveCodebaseSnapshot` operation merges memory state with external disk state before writing.

1.  **Acquire Lock**: Uses directory-based locking (`mkdirSync`) with retries [packages/mcp/src/snapshot.ts:476-503]().
2.  **Read External**: Loads the current file from disk to capture changes made by other processes [packages/mcp/src/snapshot.ts:505-513]().
3.  **Merge**: Calls `mergeExternalEntry()` to resolve differences. It prioritizes the `recentlyRemoved` set to ensure deletions are respected even if another process added the entry back [packages/mcp/src/snapshot.ts:540-588]().
4.  **Write & Release**: Writes the merged V2 JSON and removes the lock directory [packages/mcp/src/snapshot.ts:520-538]().

**Sources:** [packages/mcp/src/snapshot.ts:476-588]()

## Integration with Tool Handlers

The `ToolHandlers` updates the `SnapshotManager` at significant milestones during the indexing lifecycle.

| Event | Snapshot Action | Source |
|-------|-----------------|--------|
| Index Start | `setCodebaseIndexing(path, 0, options)` | [packages/mcp/src/snapshot.ts:339-354]() |
| Progress Update | `setCodebaseIndexing(path, progress)` | [packages/mcp/src/snapshot.ts:339-354]() |
| Completion | `setCodebaseIndexed(path, result)` | [packages/mcp/src/snapshot.ts:356-382]() |
| Failure | `setCodebaseIndexFailed(path, error, progress)` | [packages/mcp/src/snapshot.ts:384-404]() |

**Sources:** [packages/mcp/src/snapshot.ts:339-404]()

---

