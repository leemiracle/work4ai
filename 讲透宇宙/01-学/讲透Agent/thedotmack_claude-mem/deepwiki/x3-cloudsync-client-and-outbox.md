<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page CloudSync Client and Outbox · fetched 2026-11-13 -->

# CloudSync Client and Outbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/cloud-sync.mdx](docs/public/cloud-sync.mdx)
- [scripts/check-spawn-env-discipline.cjs](scripts/check-spawn-env-discipline.cjs)
- [src/services/sync/CloudSync.ts](src/services/sync/CloudSync.ts)
- [src/services/sync/SyncApply.ts](src/services/sync/SyncApply.ts)
- [src/services/sync/SyncClient.ts](src/services/sync/SyncClient.ts)
- [src/services/worker/model-aliases.ts](src/services/worker/model-aliases.ts)
- [tests/worker/model-aliases.test.ts](tests/worker/model-aliases.test.ts)
- [tests/worker/openai-compatible-summary-tier.test.ts](tests/worker/openai-compatible-summary-tier.test.ts)
- [tests/worker/sync/cloud-sync.test.ts](tests/worker/sync/cloud-sync.test.ts)
- [tests/worker/sync/mutation-sites.test.ts](tests/worker/sync/mutation-sites.test.ts)
- [tests/worker/sync/sync-apply.test.ts](tests/worker/sync/sync-apply.test.ts)
- [tests/worker/sync/sync-client-ws.test.ts](tests/worker/sync/sync-client-ws.test.ts)
- [tests/worker/sync/sync-client.test.ts](tests/worker/sync/sync-client.test.ts)
- [workers/sync-hub/package.json](workers/sync-hub/package.json)
- [workers/sync-hub/src/do/SyncHub.ts](workers/sync-hub/src/do/SyncHub.ts)
- [workers/sync-hub/test/ws.test.ts](workers/sync-hub/test/ws.test.ts)

</details>



This page details the client-side implementation of the `claude-mem` cloud synchronization feature. It covers the `CloudSync` and `SyncClient` services, the outbox mechanism for local changes, the `sync_rev` revision model, WebSocket transport for real-time updates, the `SyncApply` merge logic for incoming changes, and the `CloudSyncRoutes` for configuration. The primary goal of this system is to provide robust, multi-device synchronization of memory data with strong consistency guarantees, even in the face of network failures or offline periods.

## CloudSync Service and Outbox

The `CloudSync` service [src/services/sync/CloudSync.ts:1-167]() is responsible for pushing local changes to the remote sync hub. It operates on a "database as the queue" principle, where every memory row in the local SQLite database that needs to be synced carries a `synced_at` column. A `NULL` value in `synced_at` indicates that the row has not yet been logged by the hub.

Local writes trigger a `notify()` call [src/services/sync/CloudSync.ts:3](), which is debounced to coalesce bursts of writes into a single `flush()` operation. The `flush()` method drains unsynced rows (`WHERE synced_at IS NULL AND origin_device_id IS NULL`) in batches. These batches are then POSTed to the per-user sync hub. Upon successful acknowledgment from the hub, the `synced_at` column of the corresponding rows is updated. This mechanism handles live synchronization, offline catch-up, and retries.

Mutation operations, such as custom title changes, prompt-to-session repairs, and project remaps, are also handled by the `CloudSync` service. These mutations are stored in the `sync_outbox` table [src/services/sync/CloudSync.ts:10-11]() and are drained ahead of newly materialized row snapshots to ensure correct ordering (e.g., a title change for a session is processed before the session's observations).

The wire contract for communication with the sync hub involves POSTing to `{hubUrl}/v1/sync/ops` with `protocol_version 2` and `body`/`operation_sha256` wrappers [src/services/sync/CloudSync.ts:16-19](). The `body` contains canonical JSON, ensuring stable content IDs, payload hashes, and entity revisions. The hub appends these operations durably and returns a 200 status only when its authoritative projection checkpoint covers the commit.

Stamping of rows occurs only when the `CURRENT sync_rev` matches the acknowledged revision [src/services/sync/CloudSync.ts:24-27](). If a row's `sync_rev` is bumped while a POST is in flight, the row remains unsynced and is re-pushed with the corrected higher revision. Acknowledged mutation operations are deleted from the `sync_outbox` table.

Requests are batched to stay within size limits (e.g., at most 256,000 UTF-8 bytes per canonical body, and requests packed below 4,000,000 bytes / 500 operations) [src/services/sync/CloudSync.ts:34-36](). Invalid queued rows are moved to a dead-letter queue to prevent wedging the system.

### CloudSync Configuration

The `CloudSync` service is configured via several environment variables or settings, which can be found in the `SettingsDefaultsManager` [src/services/sync/CloudSync.ts:49](). These settings control aspects like the sync token, user ID, hub URL, device ID, device name, batch size, and request timeout.

| Key | Default | Meaning |
|---|---|---|
| `CLAUDE_MEM_CLOUD_SYNC_TOKEN` | `''` | Your cmem.ai sync token. Sent as `Authorization: Bearer`. |
| `CLAUDE_MEM_CLOUD_SYNC_USER_ID` | `''` | Your cmem.ai user ID. All your devices share it. |
| `CLAUDE_MEM_CLOUD_SYNC_HUB_URL` | `''` | Sync hub base URL. Empty means sync is off. |
| `CLAUDE_MEM_CLOUD_SYNC_WS` | `'true'` | Advisory WebSocket speed layer. `'false'` means HTTP polling only. |
| `CLAUDE_MEM_CLOUD_SYNC_DEVICE_ID` | `''` | Stable identity of this machine. Minted and persisted on first start. |
| `CLAUDE_MEM_CLOUD_SYNC_DEVICE_NAME` | machine hostname | Human-readable label for this device. |
| `CLAUDE_MEM_CLOUD_SYNC_CONTENT_BATCH_SIZE` | `'40'` | Operations per content flush page. Max 500. |
| `CLAUDE_MEM_CLOUD_SYNC_REQUEST_TIMEOUT_MS` | `'90000'` | Content-push `AbortSignal` timeout. |

Sources:
- [src/services/sync/CloudSync.ts:1-167]()
- [docs/public/cloud-sync.mdx:43-64]()
- [docs/public/cloud-sync.mdx:117-128]()

## SyncClient and WebSocket Transport

The `SyncClient` [src/services/sync/SyncClient.ts:1-146]() handles the pull loop of the two-lane synchronization. It polls the sync hub for changes and applies them to the local database. The `SyncClient` never directly writes the cursor; `SyncApply` is the sole owner of the `sync_state`.

The pull cadence varies based on activity:
- **Active session:** Every 30 seconds while a session is active.
- **Idle:** Every 5 minutes when idle.
- **Suspended:** Entirely suspended after 1 hour of no activity.

A push response from `CloudSync` can piggyback the `head_seq` [src/services/sync/SyncClient.ts:20-21](), triggering an immediate pull if `head_seq` is greater than the local cursor, effectively providing a "free poll" for active devices.

### Advisory WebSocket (Speed Layer)

An optional WebSocket connection to `{hub}/v1/sync/ws` provides a "speed layer" for real-time updates [src/services/sync/SyncClient.ts:23-39](). This WebSocket is strictly advisory; no durable data travels over it. If a `{type:'op'}` frame arrives with operations contiguous to the local cursor, they are fed to `SyncApply.applyOps`. Any anomaly (gap, parse error, etc.) closes the socket and triggers an HTTP `pullOnce()` for self-healing. `{type:'advance'}` frames also trigger `pullOnce()`.

Keepalives are handled via `ws.ping()` every ~40 seconds. Reconnections use a full-jitter backoff strategy. While the WebSocket is connected, the active poll tier stretches to the idle tier, as the socket provides the fast path. A disconnect restores the normal polling cadence.

### Kill-Switch Poll Mode

The sync hub can instruct clients to fall back to polling mode by including an `X-Sync-Mode: poll` header in HTTP responses [src/services/sync/SyncClient.ts:41-46](). When this header is detected, the `SyncClient` closes its WebSocket, suppresses reconnects, and continues polling via HTTP. This ensures that synchronization continues, albeit at a slower pace, without data loss. The client automatically resumes WebSocket usage when the header is no longer present in subsequent responses.

### Failure Handling

The `SyncClient` is designed to be resilient. Failures are swallowed and logged, never blocking writes or crashing the worker [src/services/sync/SyncClient.ts:52-54](). Failures trigger an exponential backoff strategy (30 seconds doubling to 10 minutes). Repeated failures of the same page are logged distinctly for visibility. There is no long-polling; every request is a short GET with an `AbortSignal` timeout.

Sources:
- [src/services/sync/SyncClient.ts:1-146]()
- [docs/public/cloud-sync.mdx:66-98]()

## SyncApply Merge Logic and `sync_rev` Revision Model

The `SyncApply` service [src/services/sync/SyncApply.ts:1-118]() is responsible for applying incoming operations from the sync hub to the local SQLite database. It ensures crash-safe, exactly-once application of changes by performing all updates within a single transaction, including advancing the pull cursor. This design allows for idempotent application, meaning re-applying a prefix of the log will always converge to the same state.

### Echo Guard

A crucial aspect of `SyncApply` is the echo guard [src/services/sync/SyncApply.ts:10-13](). Every row written by `SyncApply` is immediately stamped with `synced_at = now`. This prevents the `CloudSync` push drain from re-selecting and re-pushing remote rows that have already been applied locally. Additionally, operations whose `origin_device` matches the local device's ID are skipped entirely, preventing self-echoing of pushes.

### Device Identity

`SyncApply` relies on the `deviceId` resolved by `CloudSync.resolveDeviceId` [src/services/sync/SyncApply.ts:15-19](). It never resolves device identity on its own, ensuring a single, consistent source of truth for origin attribution.

### Body Field Mapping

The `SyncApply` service expects incoming operation bodies to adhere to a strict canonical format [src/services/sync/SyncApply.ts:23-69](). Field names in the operation body correspond directly to local column names in the SQLite database. JSON-string columns remain JSON strings, without re-parsing.

- **`observation` kind:** Includes fields like `memory_session_id`, `project`, `text`, `type`, `title`, `narrative`, `facts`, `concepts`, `files_read`, `prompt_number`, `created_at`, etc.
- **`summary` kind:** Includes `memory_session_id`, `project`, `request`, `investigated`, `learned`, `completed`, `next_steps`, `files_read`, `created_at`, etc.
- **`prompt` kind:** Includes `content_session_id`, `prompt_number`, `prompt_text`, `created_at`, `memory_session_id`, `project`, `platform_source`. Note that `session_db_id` is a device-local row ID and is never transmitted.
- **`mutation` kind:** These operations have a specific structure based on their `op` type:
    - `set_title`: Targets a session by `content_session_id` and `platform_source`, setting its `custom_title`.
    - `set_prompt_session`: Repairs a prompt by linking it to a `memory_session_id`.
    - `remap_project`: Updates `project` or `merged_into_project` fields for a set of rows based on a `where` clause.

### `sync_rev` Revision Semantics

The `sync_rev` field plays a critical role in conflict resolution and ensuring eventual consistency.

- **Row operations:** Applied only if `op.rev` is greater than the local row's `sync_rev` [src/services/sync/SyncApply.ts:71-74](). If `op.rev` is equal, the operation is skipped to avoid redundant writes and FTS trigger churn.
- **Mutation operations:** Applied if `op.rev` is greater than or equal to the target row's `sync_rev` [src/services/sync/SyncApply.ts:75-77](). Stale mutations are silently skipped. Matched rows have their `sync_rev` updated to `op.rev`.
- **`set_title` convergence (title parking):** `set_title` operations always emit `rev = 1` [src/services/sync/SyncApply.ts:103](). `SyncApply` does not consult `rev` for `set_title`. Instead, titles converge based on hub-log order and a "parking" mechanism [src/services/sync/SyncApply.ts:104-118](). If a `set_title` operation arrives before the target session exists locally, the title is "parked" in `sync_state` and claimed when the session is eventually created or associated. Claims are NULL-guarded, meaning they only fill an unset `custom_title`.

### `sync_rev` Minting Rules (Emitter Side)

The `CloudSync` service (emitter) adheres to specific rules for minting `sync_rev` values:

- **Mutation `origin_id`:** A unique UUID is minted once per mutation operation when it's enqueued and reused on every retry of that push [src/services/sync/SyncApply.ts:85-89]().
- **`set_prompt_session`:** The target `user_prompts` row's `sync_rev` is incremented by 1, and this post-bump `sync_rev` is emitted [src/services/sync/SyncApply.ts:90-93]().
- **`remap_project`:** The `sync_rev` is calculated as `1 + COALESCE(MAX(sync_rev))` over the matched rows on the emitting device. This value is then stamped on the matched rows and emitted [src/services/sync/SyncApply.ts:94-101]().

Sources:
- [src/services/sync/SyncApply.ts:1-118]()
- [tests/worker/sync/sync-apply.test.ts:1-193]()
- [tests/worker/sync/mutation-sites.test.ts:1-154]()

## CloudSyncRoutes

The `CloudSyncRoutes` are not explicitly defined as a separate file or class in the provided content, but rather represent the HTTP API endpoints exposed by the `claude-mem` worker service that interact with the `CloudSync` and `SyncClient` components.

The primary endpoint for pushing data to the sync hub is `POST {hubUrl}/v1/sync/ops` [src/services/sync/CloudSync.ts:16](). This endpoint receives batches of canonical operations from the `CloudSync` service.

For pulling data, the `SyncClient` polls `GET {hubUrl}/v1/sync/changes` [src/services/sync/SyncClient.ts:2](). This endpoint accepts parameters like `since` (the last sequence number received) and `limit` for pagination.

The advisory WebSocket connects to `{hub}/v1/sync/ws` [src/services/sync/SyncClient.ts:24]().

These routes are handled by the remote `workers/sync-hub` Cloudflare Worker, which is a Durable Object.

### CloudSync System Diagram

```mermaid
graph TD
    subgraph Local Worker Service
        A[Local SQLite Database] -- "synced_at IS NULL" --> B(CloudSync Service)
        B -- "Debounced notify()" --> C(CloudSync.flush())
        C -- "Batched POST /v1/sync/ops" --> D(Sync Hub Cloudflare Worker)
        D -- "200 OK (acked ops, head_seq)" --> C
        C -- "Update synced_at, DELETE from sync_outbox" --> A
        D -- "X-Sync-Mode: poll header" --> E(SyncClient Service)
        E -- "GET /v1/sync/changes (with cursor)" --> D
        D -- "Changes (ops, new head_seq, epoch)" --> E
        E -- "Apply ops in transaction" --> F(SyncApply Service)
        F -- "Update local rows, advance cursor" --> A
        E -- "Advisory WebSocket /v1/sync/ws" --> D
        D -- "Real-time op frames" --> E
        F -- "Echo Guard: skip own device ops" --> A
    end

    subgraph Sync Hub Cloudflare Worker
        D -- "Durable Append to Ordered Log" --> G[Hub Log (Durable Object)]
        G -- "Projection to Pro" --> H[Pro Platform]
    end

    subgraph Local Worker Service (Mutation Sites)
        I[createSDKSession] -- "set_title mutation" --> J(sync_outbox table)
        K[requeuePromptSync] -- "set_prompt_session mutation" --> J
        L[WorktreeAdoption] -- "remap_project mutation" --> J
        M[ProcessManager] -- "remap_project mutation" --> J
        J -- "Drained by CloudSync.flush()" --> C
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#fcf,stroke:#333,stroke-width:2px
    style H fill:#fcf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: CloudSync Client and Outbox Data Flow**

Sources:
- [src/services/sync/CloudSync.ts:16]()
- [src/services/sync/SyncClient.ts:2]()
- [src/services/sync/SyncClient.ts:24]()
- [workers/sync-hub/package.json:1-26]()

### Code Entity to System Name Mapping

```mermaid
graph TD
    subgraph System Names
        A["CloudSync Client"]
        B["Outbox (sync_outbox table)"]
        C["Sync Hub (Cloudflare Worker)"]
        D["SyncClient (Pull Loop)"]
        E["SyncApply (Merge Logic)"]
        F["Local SQLite Database"]
        G["WebSocket Transport"]
        H["sync_rev Revision Model"]
        I["CloudSyncRoutes (API Endpoints)"]
    end

    subgraph Code Entities
        J["src/services/sync/CloudSync.ts"]
        K["src/services/sync/SyncClient.ts"]
        L["src/services/sync/SyncApply.ts"]
        M["src/services/sqlite/SessionStore.ts"]
        N["src/services/sync/CanonicalContent.ts"]
        O["workers/sync-hub/src/do/SyncHub.ts"]
        P["tests/worker/sync/cloud-sync.test.ts"]
        Q["tests/worker/sync/sync-client.test.ts"]
        R["tests/worker/sync/sync-apply.test.ts"]
        S["tests/worker/sync/mutation-sites.test.ts"]
        T["CLAUDE_MEM_CLOUD_SYNC_HUB_URL"]
        U["POST /v1/sync/ops"]
        V["GET /v1/sync/changes"]
        W["/v1/sync/ws"]
    end

    J --> A
    J --> B
    K --> D
    L --> E
    M --> F
    N --> H
    O --> C
    P --> A
    Q --> D
    R --> E
    S --> B
    T --> I
    U --> I
    V --> I
    W --> I
    A -- "Pushes to" --> C
    D -- "Pulls from" --> C
    E -- "Applies to" --> F
    A -- "Uses" --> H
    E -- "Uses" --> H
    D -- "Uses" --> G
    C -- "Provides" --> G
```
**Diagram: CloudSync Code Entity to System Name Mapping**

Sources:
- [src/services/sync/CloudSync.ts]()
- [src/services/sync/SyncClient.ts]()
- [src/services/sync/SyncApply.ts]()
- [src/services/sqlite/SessionStore.ts]()
- [src/services/sync/CanonicalContent.ts]()
- [workers/sync-hub/src/do/SyncHub.ts]()
- [tests/worker/sync/cloud-sync.test.ts]()
- [tests/worker/sync/sync-client.test.ts]()
- [tests/worker/sync/sync-apply.test.ts]()
- [tests/worker/sync/mutation-sites.test.ts]()
- [docs/public/cloud-sync.mdx:117-128]()

---

