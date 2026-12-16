<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 8 Device Sync (E2EE) · fetched 2026-11-12 -->

# Device Sync (E2EE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/sync/app_sync_model.rs](crates/core/src/sync/app_sync_model.rs)
- [crates/device-sync/src/engine/mod.rs](crates/device-sync/src/engine/mod.rs)
- [crates/device-sync/src/types.rs](crates/device-sync/src/types.rs)
- [crates/storage-sqlite/src/spending/mod.rs](crates/storage-sqlite/src/spending/mod.rs)
- [crates/storage-sqlite/src/sync/app_sync/adapters/mod.rs](crates/storage-sqlite/src/sync/app_sync/adapters/mod.rs)
- [crates/storage-sqlite/src/sync/app_sync/outbox_models.rs](crates/storage-sqlite/src/sync/app_sync/outbox_models.rs)
- [crates/storage-sqlite/src/sync/app_sync/repository.rs](crates/storage-sqlite/src/sync/app_sync/repository.rs)
- [crates/storage-sqlite/src/sync/mod.rs](crates/storage-sqlite/src/sync/mod.rs)

</details>



Wealthfolio provides an end-to-end encrypted (E2EE) synchronization system that allows users to keep their portfolio data consistent across multiple devices (Desktop, Mobile, and Web) without exposing sensitive financial data to the server. The system uses a local-first architecture where the server acts as a blind relay for encrypted payloads.

### System Architecture Overview

The synchronization architecture is split between a background engine that orchestrates network cycles and a storage layer that manages the local "outbox" and "inbox" (replay) logic.

Title: Sync System Components
```mermaid
graph TD
    subgraph "Local Device"
        A["UI / Domain Services"] -- "Mutations" --> B["SQLite DB"]
        B -- "Triggers" --> C["Sync Outbox"]
        D["Sync Engine (Rust)"] -- "Polls" --> C
        D -- "Replay" --> B
        E["Credential Store"] -- "Root Key" --> D
    end
    
    subgraph "Cloud / Self-Hosted Server"
        F["Axum Sync API"] -- "Encrypted Envelopes" --> G["Event Store (Postgres/SQLite)"]
    end

    D <--> F
    
    style G fill:none
```
Sources: [crates/device-sync/src/engine/mod.rs:1-40](), [crates/storage-sqlite/src/sync/app_sync/repository.rs:1-30]()

### Key Concepts

| Concept | Description | Code Entity |
|:---|:---|:---|
| **Sync Entity** | A domain model that participates in synchronization. | `SyncEntity` [crates/core/src/sync/app_sync_model.rs:78-118]() |
| **Outbox** | A local table tracking pending changes to be pushed to the server. | `sync_outbox` [crates/storage-sqlite/src/schema.rs:24-24]() |
| **LWW** | Last-Write-Wins conflict resolution based on client timestamps. | `should_apply_lww` [crates/core/src/sync/app_sync_model.rs:229-235]() |
| **Root Key** | The master E2EE key, never sent to the server. | `SyncIdentity` [crates/device-sync/src/engine/ports.rs:16-16]() |
| **Sync Cursor** | A sequence number tracking the last pulled event from the server. | `SyncEngineStatus` [crates/core/src/sync/app_sync_model.rs:173-182]() |

---

### Sync Engine & Conflict Resolution
The **Sync Engine** is a background worker that orchestrates the `run_sync_cycle`. It handles the transition of events from the local `sync_outbox` to the remote server and replays remote events into the local database. 

Conflict resolution is handled via **Last-Write-Wins (LWW)** metadata stored in the `sync_entity_metadata` table. When a remote event is pulled, the engine compares the remote `client_timestamp` and `event_id` against local metadata to determine if the change should be applied.

For details, see [Sync Engine & Conflict Resolution](#8.1).

Title: Sync Cycle Data Flow
```mermaid
sequenceDiagram
    participant DB as "AppSyncRepository"
    participant SE as "SyncEngine"
    participant API as "Cloud API"

    SE->>DB: "get_pending_outbox_events()"
    DB-->>SE: "Vec<SyncOutboxEvent>"
    SE->>API: "push_events(EncryptedEnvelopes)"
    API-->>SE: "Success"
    SE->>DB: "mark_outbox_sent(event_ids)"
    
    SE->>API: "pull_events(cursor)"
    API-->>SE: "Vec<RemoteEvent>"
    SE->>DB: "apply_remote_events(ReplayStore)"
```
Sources: [crates/device-sync/src/engine/mod.rs:160-182](), [crates/storage-sqlite/src/sync/app_sync/repository.rs:154-172]()

---

### Device Pairing & Key Management
Because the system is end-to-end encrypted, a new device cannot simply log in with a password to access data. It must undergo a **Pairing Ceremony**. 

The first device "Bootstraps" the system by generating a **Root Key**. Subsequent devices enter a "Pairing" mode where they must be approved by an existing "Trusted" device. This process involves:
1. **Device Registration**: Identifying the physical device via a unique nonce.
2. **Key Exchange**: Securely transferring the Root Key from an Issuer to a Claimer.
3. **SAS Verification**: (Short Authentication String) Optional manual verification of numeric codes to prevent MITM attacks.

For details, see [Device Pairing & Key Management](#8.2).

Sources: [crates/device-sync/src/types.rs:130-150](), [crates/device-sync/src/engine/runtime.rs:19-22]()

---

### Synchronized Entities
Not all data in Wealthfolio is synced. Market data (quotes) is generally fetched per-device, while user-authored data (activities, accounts, portfolios) is synchronized. The system defines a canonical list of `APP_SYNC_TABLES` that participate in the E2EE flow.

| Entity Type | Sync Logic |
|:---|:---|
| **Core Portfolio** | Accounts, Activities, Portfolios, Assets. |
| **Spending** | Categories, Budget Groups, Categorization Rules. |
| **AI Assistant** | Threads, Messages, and Tags. |
| **Settings** | Contribution limits and specific app settings. |

Sources: [crates/core/src/sync/app_sync_model.rs:7-73](), [crates/storage-sqlite/src/sync/app_sync/outbox_models.rs:1-30]()

---

