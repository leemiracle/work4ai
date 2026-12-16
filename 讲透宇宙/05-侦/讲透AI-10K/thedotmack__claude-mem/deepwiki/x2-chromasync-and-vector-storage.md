<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page ChromaSync and Vector Storage · fetched 2026-11-19 -->

# ChromaSync and Vector Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/sync/ChromaMcpManager.ts](src/services/sync/ChromaMcpManager.ts)
- [src/services/sync/ChromaSync.ts](src/services/sync/ChromaSync.ts)
- [src/services/sync/ChromaSyncState.ts](src/services/sync/ChromaSyncState.ts)
- [src/services/worker/dependency-preflight.ts](src/services/worker/dependency-preflight.ts)
- [src/shared/dependency-health.ts](src/shared/dependency-health.ts)
- [tests/infrastructure/worker-json-status.test.ts](tests/infrastructure/worker-json-status.test.ts)
- [tests/services/infrastructure/worktree-adoption-chroma.test.ts](tests/services/infrastructure/worktree-adoption-chroma.test.ts)
- [tests/services/sync/chroma-mcp-manager-path.test.ts](tests/services/sync/chroma-mcp-manager-path.test.ts)
- [tests/services/sync/chroma-mcp-manager-singleton.test.ts](tests/services/sync/chroma-mcp-manager-singleton.test.ts)
- [tests/services/sync/chroma-mcp-manager-ssl.test.ts](tests/services/sync/chroma-mcp-manager-ssl.test.ts)
- [tests/services/sync/chroma-merged-project-typed-lookup.test.ts](tests/services/sync/chroma-merged-project-typed-lookup.test.ts)
- [tests/services/sync/chroma-sync-state-atomic.test.ts](tests/services/sync/chroma-sync-state-atomic.test.ts)
- [tests/services/sync/chroma-sync-watermarks.test.ts](tests/services/sync/chroma-sync-watermarks.test.ts)
- [tests/worker/claude-setup-gate.test.ts](tests/worker/claude-setup-gate.test.ts)
- [tests/worker/dependency-preflight.test.ts](tests/worker/dependency-preflight.test.ts)

</details>



This document describes the vector database integration layer that enables semantic search capabilities in `claude-mem`. ChromaSync synchronizes observations, summaries, and user prompts from SQLite into ChromaDB for vector-based retrieval.

For structured filtering and SQL-based search, see [3.4.3 SessionSearch and Filtering](). For the overall dual-database architecture pattern, see [3.4 Database Layer]().

---

## Purpose and Architecture

ChromaSync provides semantic search by maintaining vector embeddings of all stored observations, summaries, and prompts. It operates as a synchronization layer between SQLite (source of truth) and ChromaDB (vector index), delegating embedding generation and storage to the `chroma-mcp` subprocess via the Model Context Protocol (MCP).

**Key characteristics:**
- **Fail-fast design**: If Chroma is unavailable, sync operations fail gracefully after logging [src/services/sync/ChromaSync.ts:241-255]().
- **SQLite-first**: All data persists in SQLite; Chroma is a rebuildable cache [src/services/sync/ChromaSync.ts:5-11]().
- **Granular document model**: Each semantic field (narrative, facts, etc.) becomes a separate vector document [src/services/sync/ChromaSync.ts:138-202]().
- **Lazy backfilling**: Missing documents are synced at worker startup or via state watermarks [src/services/sync/ChromaSync.ts:546-560]().
- **Process Isolation**: The `chroma-mcp` subprocess is managed with strict environment sanitization and process group tracking to prevent orphans [src/services/sync/ChromaMcpManager.ts:127-134]().

Sources: [src/services/sync/ChromaSync.ts:1-105](), [src/services/sync/ChromaMcpManager.ts:19-51]()

---

## Component Architecture

### System Integration Diagram
This diagram bridges the Natural Language search intent to the specific code entities managing the vector flow.

```mermaid
graph TB
    subgraph "WorkerService[port 37777]"
        SessionStore["SessionStore<br/>(src/services/sqlite/SessionStore.ts)"]
        ChromaSync["ChromaSync<br/>(src/services/sync/ChromaSync.ts)"]
        ChromaSyncState["ChromaSyncState<br/>(src/services/sync/ChromaSyncState.ts)"]
    end
    
    subgraph "MCPInfrastructure"
        ChromaMcpManager["ChromaMcpManager<br/>(src/services/sync/ChromaMcpManager.ts)"]
        StdioTransport["StdioClientTransport<br/>(@modelcontextprotocol/sdk)"]
    end
    
    subgraph "ExternalProcess(uvx)"
        ChromaMcp["chroma-mcp subprocess<br/>(Python/ChromaDB)"]
    end
    
    subgraph "StorageLayer"
        SQLite[("SQLite DB<br/>(claude-mem.db)")]
        ChromaDB[("ChromaDB Vector Store<br/>(~/.claude-mem/chroma)")]
    end
    
    SessionStore -->|"storeObservation()"| SQLite
    SessionStore -.->|"async sync"| ChromaSync
    
    ChromaSync -->|"callTool()"| ChromaMcpManager
    ChromaSync -->|"update watermarks"| ChromaSyncState
    
    ChromaMcpManager -->|"stdio (cwd: homedir)"| StdioTransport
    StdioTransport -->|"spawn"| ChromaMcp
    ChromaMcp -->|"persist"| ChromaDB
```

**ChromaSync**: Formats SQLite rows into vector documents and coordinates sync operations [src/services/sync/ChromaSync.ts:93-105]().

**ChromaMcpManager**: Singleton managing a persistent MCP connection to the `chroma-mcp` subprocess via `uvx` [src/services/sync/ChromaMcpManager.ts:120-121]().

**chroma-mcp**: Python-based MCP server that handles embedding generation and ChromaDB interaction. It is pinned to version `0.2.6` [src/services/sync/ChromaMcpManager.ts:45-45]() with specific dependency overrides for `onnxruntime>=1.20` and `protobuf<7` compatibility to handle Python 3.13 and IR version mismatches [src/services/sync/ChromaMcpManager.ts:47-65]().

Sources: [src/services/sync/ChromaSync.ts:1-105](), [src/services/sync/ChromaMcpManager.ts:1-139]()

---

## Document Structure and Granularity

ChromaSync splits each observation or summary into multiple vector documents. This granular approach enables precise semantic matching on individual facts or narrative segments.

### Observation Mapping
Each `StoredObservation` [src/services/sync/ChromaSync.ts:47-69]() is decomposed into documents by `formatObservationDocs()` [src/services/sync/ChromaSync.ts:190-202]().

| Field | Document ID Pattern | Metadata `field_type` |
|-------|---------------------|----------------------|
| Narrative | `obs_{id}_narrative` | `narrative` |
| Text | `obs_{id}_text` | `text` |
| Facts (JSON array) | `obs_{id}_fact_{index}` | `fact` |

**Metadata fields included:** `sqlite_id`, `doc_type`, `memory_session_id`, `project`, `created_at_epoch`, `type`, and `title` [src/services/sync/ChromaSync.ts:150-162]().

### Summary Mapping
Each `StoredSummary` [src/services/sync/ChromaSync.ts:71-85]() is decomposed by `formatSummaryDocs()` [src/services/sync/ChromaSync.ts:204-266]().

Fields such as `request`, `investigated`, `learned`, `completed`, `next_steps`, and `notes` are each turned into separate documents if they contain content [src/services/sync/ChromaSync.ts:217-263]().

Sources: [src/services/sync/ChromaSync.ts:138-266]()

---

## Synchronization Flow

### Inline Sync (Real-time)
When an observation is stored, it triggers an asynchronous sync to Chroma.

1. **SQLite Write**: Data is committed to the local database.
2. **Sync Trigger**: `ChromaSync.syncObservation()` is called [src/services/sync/ChromaSync.ts:356]().
3. **Formatting**: Row is split into granular documents [src/services/sync/ChromaSync.ts:138]().
4. **MCP Call**: `ChromaMcpManager` sends `chroma_upsert` (via `callTool`) to the subprocess [src/services/sync/ChromaSync.ts:386-391]().

### Backfill and Reconciliation
The system handles bulk synchronization to ensure consistency across restarts.

1. **Backfill Process**: `ensureBackfilled()` [src/services/sync/ChromaSync.ts:546]() scans SQLite for records newer than the stored watermarks.
2. **Watermark Check**: The system determines the last synced record ID using `ChromaSyncState` and queries SQLite for newer IDs [src/services/sync/ChromaSync.ts:557-561]().
3. **Batching**: Documents are added in batches of 100 (`BATCH_SIZE`) to maximize throughput while respecting MCP limits [src/services/sync/ChromaSync.ts:135]().
4. **Pending IDs**: If a live write fails, the ID is marked as pending in `ChromaSyncState` [src/services/sync/ChromaSyncState.ts:147-163]() to ensure it's picked up by a later backfill and not orphaned [tests/services/sync/chroma-sync-watermarks.test.ts:162-193]().

Sources: [src/services/sync/ChromaSync.ts:546-600](), [src/services/sync/ChromaSyncState.ts:1-10](), [src/services/sync/ChromaSyncState.ts:147-163](), [tests/services/sync/chroma-sync-watermarks.test.ts:162-193]()

---

## ChromaMcpManager Lifecycle and Process Supervision

`ChromaMcpManager` manages the lifecycle of the `chroma-mcp` subprocess using the system's `Supervisor` for coordination [src/services/sync/ChromaMcpManager.ts:16-16]().

### Connection and Cleanup
- **Singleton Invariant**: Before spawning a new subprocess, `disposeCurrentSubprocess()` is called to kill any existing tree [src/services/sync/ChromaMcpManager.ts:134-134]().
- **Windows Compatibility**: On Windows, the subprocess is spawned by invoking `uvx.exe` directly (never via `cmd.exe`) to prevent shell mangling of dependency versions like `protobuf<7` [src/services/sync/ChromaMcpManager.ts:141-146]().
- **Backoff**: If a connection fails, a 10-second backoff (`RECONNECT_BACKOFF_MS`) prevents rapid retry loops [src/services/sync/ChromaMcpManager.ts:35]().
- **CWD Isolation**: The subprocess is spawned with `cwd: os.homedir()` to prevent Python package managers from picking up local project configuration files [src/services/sync/ChromaMcpManager.ts:157-157]().
- **PATH Management**: `ChromaMcpManager` explicitly manages the `PATH` environment variable for the `uvx` subprocess, ensuring that `uvx` can be found and that Homebrew paths (`/opt/homebrew/bin`, `/usr/local/bin`) are prepended on macOS if they exist and are not already in the `PATH` [tests/services/sync/chroma-mcp-manager-path.test.ts:103-117](). This also includes setting `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8` to force UTF-8 stdio for JSON-RPC communication [tests/services/sync/chroma-mcp-manager-path.test.ts:154-158]().

### Process Registry Integration
This diagram shows how the Chroma process is tracked alongside other system processes.

```mermaid
graph TD
    subgraph "SupervisorSystem"
        ProcessRegistry["ProcessRegistry<br/>(src/supervisor/process-registry.ts)"]
        ManagedProcess["ManagedProcessRecord<br/>{id: 'chroma-mcp', type: 'chroma'}"]
    end

    subgraph "Manager"
        ChromaMcpManager["ChromaMcpManager<br/>(src/services/sync/ChromaMcpManager.ts)"]
    end

    subgraph "SubprocessTree"
        UVX["uvx (PID A)"]
        Python["python (PID B)"]
        ChromaSrv["chroma-mcp (PID C)"]
    end

    ChromaMcpManager -->|"registerManagedProcess()"| ProcessRegistry
    ProcessRegistry -->|"track"| ManagedProcess
    ChromaMcpManager -->|"spawn"| UVX
    UVX --> Python
    Python --> ChromaSrv
```

Sources: [src/services/sync/ChromaMcpManager.ts:120-180](), [tests/services/sync/chroma-mcp-manager-path.test.ts:103-117](), [tests/services/sync/chroma-mcp-manager-path.test.ts:154-158]()

---

## Configuration and Implementation Details

ChromaSync utilizes `uvx` to manage the Python runtime and dependencies for ChromaDB without requiring a pre-installed Python environment on the host [src/services/sync/ChromaMcpManager.ts:146-158]().

**Key Timeouts:**
- `MCP_CONNECTION_TIMEOUT_MS`: 30 seconds for the initial handshake [src/services/sync/ChromaMcpManager.ts:25]().
- `RECONNECT_BACKOFF_MS`: 10 seconds between failed attempts [src/services/sync/ChromaMcpManager.ts:35]().

**Platform Handling:**
The system uses `getPlatformTimeout` from `ProcessManager.ts` to scale wait times on Windows systems where process spawning and file I/O are typically slower. The `CLAUDE_MEM_CHROMA_SSL` setting controls whether the `--ssl` flag is passed to `chroma-mcp` when running in remote mode, defaulting to `false` if not set [tests/services/sync/chroma-mcp-manager-ssl.test.ts:157-167](). In local mode, the `--ssl` flag is omitted entirely [tests/services/sync/chroma-mcp-manager-ssl.test.ts:169-182]().

Sources: [src/services/sync/ChromaMcpManager.ts:19-51](), [tests/services/sync/chroma-mcp-manager-ssl.test.ts:157-182]()

---

