<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · extra page Sharded Session Cache · fetched 2026-11-19 -->

# Sharded Session Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cache-refresh-lock.ts](src/cache-refresh-lock.ts)
- [src/doctor.ts](src/doctor.ts)
- [src/main.ts](src/main.ts)
- [src/parser.ts](src/parser.ts)
- [src/providers/dsh.ts](src/providers/dsh.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/session-cache.ts](src/session-cache.ts)
- [src/types.ts](src/types.ts)
- [tests/cache-refresh-lock-process.test.ts](tests/cache-refresh-lock-process.test.ts)
- [tests/cache-refresh-lock.test.ts](tests/cache-refresh-lock.test.ts)
- [tests/cli-durable-totals.test.ts](tests/cli-durable-totals.test.ts)
- [tests/dashboard-process-exit.test.ts](tests/dashboard-process-exit.test.ts)
- [tests/doctor.test.ts](tests/doctor.test.ts)
- [tests/fixtures/cache-refresh-worker.ts](tests/fixtures/cache-refresh-worker.ts)
- [tests/fixtures/dsh/bash-tool-turn.jsonl](tests/fixtures/dsh/bash-tool-turn.jsonl)
- [tests/parser-cache-refresh-timeout.test.ts](tests/parser-cache-refresh-timeout.test.ts)
- [tests/parser-hydration-lock.test.ts](tests/parser-hydration-lock.test.ts)
- [tests/provider-env-declarations.test.ts](tests/provider-env-declarations.test.ts)
- [tests/providers/dsh.test.ts](tests/providers/dsh.test.ts)
- [tests/session-cache-shards.test.ts](tests/session-cache-shards.test.ts)
- [tests/session-cache.test.ts](tests/session-cache.test.ts)
- [tests/single-pass-parse.test.ts](tests/single-pass-parse.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope
The Sharded Session Cache is CodeBurn's local persistence subsystem responsible for storing parsed transcripts, token usage statistics, tool sequences, and turn categorizations across all provider plugins. By partitioning records by provider and UTC month into dedicated shard files managed via an `envelope.json` manifest [tests/session-cache-shards.test.ts:111-117](), the cache avoids monolithic JSON overhead, enables incremental updates, and guarantees fast cold-start hydration for large local session stores.

---

## 1. Sharded Storage Layout and Versioning

The session cache directory is version-suffixed (e.g., `.codeburn/session-cache.v9`) to prevent schema violations across upgrades [tests/session-cache.test.ts:29-30](). Instead of writing a single large `session-cache.json` file, the cache uses a sharded layout consisting of:
- An `envelope.json` file indexing providers, environment fingerprints, and UTC month boundaries for each shard [tests/session-cache-shards.test.ts:115-116]().
- Provider-month shard files (named following the pattern `<provider>.<YYYY-MM>.<hash>.json`) containing the actual `CachedFile` records [tests/session-cache-shards.test.ts:176-178]().

```mermaid
graph TD
  subgraph "Disk Storage"
    A["envelope.json"] --> B["claub.2026-05.hash.json"]
    A --> C["codex.2026-05.hash.json"]
  end
  subgraph "Runtime Code Entities"
  D["loadCache()"] --> E["src/session-cache.ts"]
  E --> F["Reconcile / Parse Workers"]
  end
  A -.-> D
  B -.-> D
  C -.-> D
```
*Sources: [tests/session-cache-shards.test.ts:111-118](), [src/session-cache.ts:1-160]()*

---

## 2. Core Data Structures

The cache structure centers around `SessionCache`, which indexes providers and their respective file fingerprints [src/session-cache.ts:96-160]():

- **`FileFingerprint`**: Tracks filesystem attributes to determine if a transcript source file has changed since the last parse [src/session-cache.ts:96-101]():
  ```ts
  export type FileFingerprint = {
    dev: number
    ino: number
    mtimeMs: number
    sizeBytes: number
  }
  ```
- **`CachedFile`**: Houses metadata, MCP inventory, failed-parse markers (`failed?: boolean`), and an array of `CachedTurn` instances [src/session-cache.ts:103-150]().
- **`CachedTurn` and `CachedCall`**: Store flattened conversational turns, tool usage, cost metrics, and model speeds [src/session-cache.ts:12-94]().

```mermaid
graph TD
  SC["SessionCache"] --> P["ProviderSection"]
  P --> CF["CachedFile"]
  CF --> FP["FileFingerprint"]
  CF --> CT["CachedTurn"]
  CT --> CC["CachedCall"]
```
*Sources: [src/session-cache.ts:12-160]*

---

## 3. File Reconciliation (`reconcileFile`)

When session discovery runs, `reconcileFile` evaluates whether an existing cache entry matches the current disk state [src/parser.ts:38](), [tests/session-cache.test.ts:22](). 

- **Fingerprint Verification**: It compares current filesystem stats against the stored `FileFingerprint`. If `dev`, `ino`, `mtimeMs`, and `sizeBytes` match, the cached records are reused without re-reading the raw JSONL/SQLite file.
- **Negative-Result Caching**: If a file threw an error during parsing, a `failed: true` flag is persisted in the `CachedFile` object [src/session-cache.ts:122-124](). This prevents CodeBurn from repeatedly re-parsing and throwing on corrupt transcripts until their fingerprint changes [tests/session-cache.test.ts:122-141]().
- **Orphan Eviction**: Sources no longer returned by provider discovery are cleaned up or retained depending on whether the provider flags sources as durable [src/providers/types.ts:15-24]().

Sources: [src/session-cache.ts:122-150](), [tests/session-cache.test.ts:122-141]()

---

## 4. Atomic Writes and Cache-Refresh Locking (`cache-refresh-lock.ts`)

To prevent race conditions between concurrent CLI executions, background daemons, or GUI desktop wrappers (Electron/Tauri), session cache updates are protected by an exclusive advisory lock mechanism implemented in `src/cache-refresh-lock.ts` [src/cache-refresh-lock.ts:1-52]().

```mermaid
graph TD
  A["acquireCacheRefreshLock()"] --> B{{"File open with 'wx' flag"}}
  B -- "Created" --> C["Hold Lock & Return Handle"]
  B -- "Exists" --> D["Inspect PID & Stale Age"]
  D -- "Holder Dead / Stale" --> E["Take Over / Rewrite Lock"]
  D -- "Holder Alive" --> F["Poll / Wait Budget Exceeded"]
  F --> G["Outcome: timed-out"]
  C --> H["saveCache()"]
  H --> I["Atomic Rename Shards"]
  I --> J["Release Lock"]
```
*Sources: [src/cache-refresh-lock.ts:1-167](), [src/session-cache.ts:1-40]()*

- **Exclusive Creation**: The lock acquisition uses `open(path, 'wx', 0o600)` to ensure atomic creation of `session-refresh.lock` [src/cache-refresh-lock.ts:150-155]().
- **Dead-Holder Guard**: If an existing lock record is detected, `pidLooksAlive()` checks if the owning process ID is still active [src/cache-refresh-lock.ts:70-74](). If the process has crashed or terminated, locks older than `staleMs` (default 90 seconds) are reclaimed [src/cache-refresh-lock.ts:10-15]().
- **Signal Cleanup**: Process termination signals (`SIGINT`, `SIGTERM`) automatically invoke `releaseOwnedRefreshLocksForExit()` to guarantee no lock files leak on disk [src/cache-refresh-lock.ts:76-114]().

Sources: [src/cache-refresh-lock.ts:1-167](), [src/session-cache.ts:1-40]()

---

## 5. Cold-Start Hydration

When CodeBurn initializes with an empty or expired cache, it enters a cold-start hydration phase [src/parser.ts:28]():
1. **Discovery**: Provider plugins locate all raw session logs across standard launcher homes [src/providers/index.ts:10-123]().
2. **Worker Pool Distribution**: Files are batched into parse workers (`ParseWorkerPool`) to parse JSONL streams and SQLite stores concurrently [src/parser.ts:43]().
3. **Shard Partitioning**: Parsed calls are sorted into UTC month buckets using `cacheBucketMonth` [tests/session-cache-shards.test.ts:15-15]().
4. **Envelope Persistence**: `saveCache()` writes out the individual month shards and atomically updates `envelope.json`, leaving warm paths fully hydrated for subsequent queries.

Sources: [src/parser.ts:28-43](), [tests/session-cache-shards.test.ts:15-148]()

---

