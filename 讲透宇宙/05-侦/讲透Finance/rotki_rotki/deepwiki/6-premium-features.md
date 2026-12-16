<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · page 6 Premium Features · fetched 2026-11-12 -->

# Premium Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/app/src/modules/statistics/api/use-statistics-api.spec.ts](frontend/app/src/modules/statistics/api/use-statistics-api.spec.ts)
- [frontend/common/src/balances/index.ts](frontend/common/src/balances/index.ts)
- [frontend/common/src/premium/index.ts](frontend/common/src/premium/index.ts)
- [frontend/common/src/settings/graphs.ts](frontend/common/src/settings/graphs.ts)
- [frontend/common/src/statistics/index.ts](frontend/common/src/statistics/index.ts)
- [rotkehlchen/args.py](rotkehlchen/args.py)
- [rotkehlchen/data_handler.py](rotkehlchen/data_handler.py)
- [rotkehlchen/fval.py](rotkehlchen/fval.py)
- [rotkehlchen/logging.py](rotkehlchen/logging.py)
- [rotkehlchen/premium/premium.py](rotkehlchen/premium/premium.py)
- [rotkehlchen/premium/sync.py](rotkehlchen/premium/sync.py)
- [rotkehlchen/server.py](rotkehlchen/server.py)
- [rotkehlchen/tests/api/test_premium.py](rotkehlchen/tests/api/test_premium.py)
- [rotkehlchen/tests/api/test_users.py](rotkehlchen/tests/api/test_users.py)
- [rotkehlchen/tests/integration/test_premium.py](rotkehlchen/tests/integration/test_premium.py)
- [rotkehlchen/tests/unit/test_deserialization.py](rotkehlchen/tests/unit/test_deserialization.py)
- [rotkehlchen/tests/unit/test_fval.py](rotkehlchen/tests/unit/test_fval.py)
- [rotkehlchen/tests/utils/args.py](rotkehlchen/tests/utils/args.py)
- [rotkehlchen/tests/utils/premium.py](rotkehlchen/tests/utils/premium.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Rotki's premium subscription features. These premium capabilities enable encrypted cross-device data synchronization, advanced feature access, device management, and increased operational limits. This page introduces the main concepts and components. For detailed technical implementation of premium authentication, encrypted database sync, and device management, refer to the child page [Premium Sync and Device Management](#6.1).

---

## Premium Subscription System

### Credentials and Authentication

Rotki's premium system requires API credentials comprised of an API key (plain string) and a base64-encoded API secret. These credentials are encapsulated by the `PremiumCredentials` class defined in [`rotkehlchen/premium/premium.py:259-289`](). The key and secret enable the client to authenticate with the Rotki premium server hosted at rotki.com using HMAC-SHA512 signatures.

The `Premium` class ([`rotkehlchen/premium/premium.py:321-619`]()) orchestrates all premium-server interactions, including device authentication and metadata queries. Communication with the server uses signed requests where every payload is signed with the HMAC key derived from the secret.

```mermaid
graph TB
    ApiKey["API Key<br/>(plain string)"]
    ApiSecret["API Secret<br/>(base64 encoded)"]
    PremiumCredentials["PremiumCredentials<br/>rotkehlchen/premium/premium.py:259"]
    Premium["Premium<br/>rotkehlchen/premium/premium.py:321"]
    RotkiServer["Rotki Premium Server<br/>rotki.com/api"]

    ApiKey --> PremiumCredentials
    ApiSecret --> PremiumCredentials
    PremiumCredentials --> Premium
    Premium -->|"HMAC-SHA512 signed requests"| RotkiServer
    RotkiServer -->|"authenticate_device()"| Premium
    RotkiServer -->|"query_last_data_metadata()"| Premium

    style PremiumCredentials fill:#f1f1f1,stroke:#333,stroke-width:1px
    style Premium fill:#f9f9f9,stroke:#333,stroke-width:1px
```

### Subscription Status

The subscription state is tracked using the `SubscriptionStatus` enum ([`rotkehlchen/premium/premium.py:253-256`]()) with three main states:

- **UNKNOWN**: Initial or unknown subscription status.
- **ACTIVE**: Verified active premium subscription.
- **INACTIVE**: Expired or invalid subscription.

Rotki's `TaskManager` periodically validates and updates this status every 3600 seconds ([`rotkehlchen/tasks/manager.py:464-540`]()).

```mermaid
graph LR
    UNKNOWN["UNKNOWN"]
    ACTIVE["ACTIVE"]
    INACTIVE["INACTIVE"]
    CHECK["TaskManager._maybe_check_premium_status()"]

    UNKNOWN -->|successful verification| ACTIVE
    UNKNOWN -->|failed verification| INACTIVE
    ACTIVE -->|authentication error| INACTIVE
    ACTIVE -->|permission error| INACTIVE
    INACTIVE -->|successful recheck| ACTIVE
    CHECK --> UNKNOWN
```

---

## User Limits and Capabilities

### User Limits

Premium subscriptions increase operational limits to accommodate higher user activity. The `UserLimits` TypedDict ([`rotkehlchen/premium/premium.py:68-86`]()) defines parameters such as:

- `limit_of_devices` — Maximum registered devices per account.
- `pnl_events_limit` — Max profit/loss events processed.
- `history_events_limit` — Max history events stored.
- `max_backup_size_mb` — Max database backup size in MB.
- `reports_lookup_limit` — Max report generation lookups.
- `eth_staked_limit` — Maximum ETH staked (validator balance).

```mermaid
graph TB
    Limits["UserLimits TypedDict"]

    Devices["limit_of_devices"]
    PnL["pnl_events_limit"]
    History["history_events_limit"]
    BackupSize["max_backup_size_mb"]
    Reports["reports_lookup_limit"]
    StakedETH["eth_staked_limit"]

    Limits --> Devices
    Limits --> PnL
    Limits --> History
    Limits --> BackupSize
    Limits --> Reports
    Limits --> StakedETH
```

The `UserLimitType` enum maps each limit to free-tier default values ([`rotkehlchen/premium/premium.py:130-151`]()):

| Limit Type           | Free Tier Value | Description                      |
|----------------------|-----------------|---------------------------------|
| HISTORY_EVENTS       | 500             | Number of history events         |
| PNL_EVENTS           | 250             | Profit/Loss events limit         |
| PNL_REPORTS_LOOKUP   | 20              | Report lookup limit              |
| ETH_STAKED           | 0               | ETH staking not available on free tier |

### Capability Flags

Premium tiers enable capability flags controlling advanced features, such as:

- `eth_staking_view` — Ethereum staking dashboard access.
- `graphs_view` — Advanced portfolio analytics and charts.
- `event_analysis_view` — Event analysis and pattern detection.
- Other capabilities: `asset_movement_matching`, `gnosispay`, `monerium`, `mcp`.

```mermaid
graph TB
    Caps["Premium Capabilities"]
    EthStaking["eth_staking_view"]
    Graphs["graphs_view"]
    EventAnalysis["event_analysis_view"]
    AssetMovement["asset_movement_matching"]

    Caps --> EthStaking
    Caps --> Graphs
    Caps --> EventAnalysis
    Caps --> AssetMovement
```

---

## Premium Services Architecture

### Component Integration

Rotki coordinates premium features through multiple components interacting with each other and external services.

```mermaid
graph TB
    subgraph Core
        Rk[Rotkehlchen<br/>Main Instance]
        DH[DataHandler<br/>data_handler.py]
        DB[DBHandler<br/>User Database]
    end

    subgraph Premium
        Pr["Premium<br/>premium/premium.py:321"]
        PSM["PremiumSyncManager<br/>premium/sync.py:49"]
        PC["PremiumCredentials<br/>Stored in DB"]
    end

    subgraph Tasks
        TM["TaskManager<br/>tasks/manager.py:117"]
        CheckStatus["_maybe_check_premium_status()"]
        UploadDB["_maybe_schedule_db_upload()"]
    end

    subgraph External
        Server["Rotki Premium Server<br/>rotki.com"]
    end

    Rk --> Pr
    Rk --> PSM
    Rk --> TM

    PSM --> Pr
    PSM --> DH
    DH --> DB

    TM --> CheckStatus
    TM --> UploadDB
    CheckStatus --> Pr
    UploadDB --> PSM

    Pr --> Server
    PSM --> Server

    DB -.-> PC
    PC -.-> Pr
```

- `Premium` ([`rotkehlchen/premium/premium.py:321-845`]()) handles authentication, device management, and remote API calls.
- `PremiumSyncManager` ([`rotkehlchen/premium/sync.py:49-436`]()) oversees synchronization, database encryption/decryption, migrations, and sync decisions.
- `TaskManager` ([`rotkehlchen/tasks/manager.py:117-1447`]()) schedules periodic premium status checks and automatic database uploads.

### Initialization Flow

On user login, Rotki attempts to activate premium by verifying stored credentials, authenticating the device, and optionally syncing remote data.

```mermaid
sequenceDiagram
    participant User
    participant Rotkehlchen
    participant PSM as PremiumSyncManager
    participant Premium
    participant DB as DBHandler
    participant Server as Rotki Server

    User->>Rotkehlchen: unlock(username, password)
    Rotkehlchen->>DB: get_rotkehlchen_premium()

    alt Premium credentials exist
        DB-->>Rotkehlchen: PremiumCredentials
        Rotkehlchen->>PSM: try_premium_at_start()
        PSM->>Premium: premium_create_and_verify()
        Premium->>Server: authenticate_device()

        alt Device registered
            Server-->>Premium: 200 OK
        else Device not registered
            Server-->>Premium: 404 NOT_FOUND
            Premium->>Server: register device (PUT /devices)
            Server-->>Premium: 201 CREATED
        end

        Premium-->>PSM: Premium instance
        PSM->>Premium: query_last_data_metadata()
        Premium->>Server: GET /last_data_metadata
        Server-->>Premium: RemoteMetadata

        PSM->>PSM: _can_sync_data_from_server()
        alt Remote newer and syncing enabled
            PSM->>Premium: pull_data()
            Premium->>Server: GET /backup (encrypted DB)
            Server-->>Premium: Encrypted DB response
            PSM->>PSM: decompress_and_decrypt_db()
            PSM->>DB: replace local database file
        end

        PSM-->>Rotkehlchen: return Premium instance
    else No premium credentials found
        DB-->>Rotkehlchen: None
        Rotkehlchen->>User: continue without premium
    end
```

---

## Database Synchronization

Premium users can synchronize their encrypted database across registered devices. Synchronization includes compressing, encrypting, uploading, and decrypting/downloading database backups.

### Synchronization Architecture

```mermaid
graph TB
    subgraph Local
        UserDB["User Database<br/>SQLCipher encrypted"]
        PSM["PremiumSyncManager"]
        CompressEncrypt["compress_and_encrypt_db()<br/>zlib + AES encryption"]
    end

    subgraph Sync Logic
        CheckSync["check_if_should_sync()"]
        CanSync["_can_sync_data_from_server()"]
        Metadata["RemoteMetadata<br/>(upload_ts, last_modify_ts, hash, size)"]
    end

    subgraph Remote
        Server["Rotki Premium Server"]
        Backup["Encrypted Backup<br/>chunked upload max 10MB"]
    end

    UserDB --> CompressEncrypt
    CompressEncrypt --> PSM

    PSM --> CheckSync
    CheckSync --> CanSync
    CanSync --> Metadata
    Metadata --> Server

    PSM --> Server
    Server --> Backup

    Server --> PSM
    PSM --> UserDB
```

### Upload Process

The upload logic chunks database backups into 10MB pieces (`UPLOAD_CHUNK_SIZE`) and uploads sequentially with tracking:

- Export DB unencrypted to temp file
- Compress with zlib, encrypt with AES derived key
- Calculate SHA256 of encrypted data
- Compare hash to remote to avoid redundant uploads
- Upload chunks with headers specifying byte range (`Content-Range`)
- Track upload progress using WebSocket messages

### Sync Decision Logic

The sync manager assesses whether to pull remote data with these conditions ([`rotkehlchen/premium/sync.py:74-114`]()):

| Condition                          | Outcome                   |
|----------------------------------|---------------------------|
| New account                      | Always allow sync         |
| Premium syncing disabled          | No sync                   |
| Local DB last_write_ts >= remote | No sync                   |
| Remote DB last_modify_ts > local  | Ask user for approval     |

---

## Device Management

Premium accounts can register multiple devices. Device registration and management enforce limits while allowing legitimate multi-device usage.

### Device Registration Flow

```mermaid
graph TB
    Start["authenticate_device() called"]
    GetID["extended_get_machine_id()"]
    Check["POST /devices/check"]

    DeviceExists{"Device registered?"}
    LimitExceeded{"Device limit exceeded?"}
    IsContainer["Running in Docker/Kubernetes?"]
    CanUpgrade["Can auto-update device?"]

    Register["PUT /devices (register new device)"]
    DeleteOld["DELETE /devices (remove old device)"]
    Success["Device authenticated"]
    Error["Raise PremiumPermissionError"]

    Start --> GetID --> Check --> DeviceExists
    DeviceExists -->|200 OK| Success
    DeviceExists -->|404 NOT_FOUND| Register
    Register --> LimitExceeded
    LimitExceeded -->|201 CREATED| Success
    LimitExceeded -->|422 UNPROCESSABLE| IsContainer
    IsContainer -->|Yes| CanUpgrade
    IsContainer -->|No| Error
    CanUpgrade -->|Yes| DeleteOld
    CanUpgrade -->|No| Error
    DeleteOld --> Register
```

### Device Identification

Device IDs are obtained by the `extended_get_machine_id()` function ([`rotkehlchen/premium/premium.py:206-224`]()) which:

- Attempts to fetch the machine ID using `machineid.hashed_id(username)`
- For Docker or Kubernetes containers, falls back to container ID or pod name
- Returns an HMAC-SHA256 hash of the username and the fallback ID

This ensures unique and consistent device identifiers.

### Docker/Kubernetes Automatic Device Upgrade

To prevent device limit exhaustion in container environments where device instances are ephemeral, Rotki implements automatic removal and re-registration of devices on version upgrades via `_maybe_register_docker_device()` ([`rotkehlchen/premium/premium.py:434-488`]()).

- Caches device ID and app version in the database (`DOCKER_DEVICE_INFO`).
- On startup, compares stored version to current app version.
- If the version is newer, deletes old device registration and registers the current container as a new device.

### Device Management Operations

| Operation           | Method                      | REST Endpoint           | Notes                               |
|---------------------|-----------------------------|------------------------|-----------------------------------|
| Check device        | `authenticate_device()`      | POST `/devices/check`   | Done on startup                   |
| Register device     | `_register_new_device()`     | PUT `/devices`          | Auto-generate device_name         |
| Delete device       | `delete_device()`            | DELETE `/devices`       | Cannot delete current device       |
| Edit device name    | `edit_device()`              | PATCH `/devices`        | Only updates device_name           |
| List devices        | `get_remote_devices_information()` | GET `/devices`  | Lists all registered devices       |

---

## Premium Status Validation

Periodic premium status validation is conducted by the `TaskManager` to maintain subscription state and respond to credential changes or network issues.

### Status Check Workflow

```mermaid
graph TB
    TaskScheduler["TaskManager schedule loop"]
    MaybeCheck["_maybe_check_premium_status() every 3600s"]
    LastCheck["last_premium_status_check timestamp"]
    CheckInterval{Time since last check > 3600s?}
    GetCreds["db.get_rotkehlchen_premium()"]
    HasCreds{"Premium credentials exist?"}
    Verify["premium_create_and_verify()"]
    Success["Premium active, keep status"]
    NetworkErr["RemoteError (network)"]
    AuthErr["PremiumAuthenticationError (expired)"]
    PermErr["PremiumPermissionError (device limit)"]
    RetryCount["Increment retry count (max 3)"]
    MaxRetries{"Retry count < 3?"}
    Deactivate["deactivate_premium() and send WS notify"]

    TaskScheduler --> MaybeCheck
    MaybeCheck --> CheckInterval
    CheckInterval -->|No| TaskScheduler
    CheckInterval -->|Yes| GetCreds
    GetCreds --> HasCreds
    HasCreds -->|No| TaskScheduler
    HasCreds -->|Yes| Verify
    Verify --> Success
    Verify --> NetworkErr
    Verify --> AuthErr
    Verify --> PermErr
    Success --> TaskScheduler
    NetworkErr --> MaxRetries
    MaxRetries -->|Yes| RetryCount
    MaxRetries -->|No| Deactivate
    RetryCount --> TaskScheduler
    AuthErr --> Deactivate
    PermErr --> Deactivate
    Deactivate --> TaskScheduler
```

- Transient network failures allow up to 3 retry attempts before deactivation.
- Authentication or permission errors cause immediate deactivation.

WebSocket messages (`WSMessageType.PREMIUM_STATUS_UPDATE`) notify frontend clients about premium status changes with details about expiration or permissions.

---

## Integration Points Summary

### Database Schema Integration

Premium data is stored and managed across these areas in the user's SQLCipher database:

| Location              | Description                                      |
|-----------------------|------------------------------------------------|
| `settings` table      | Flags: `premium_should_sync`, `ask_user_upon_size_discrepancy` |
| `users` table         | Encrypted `premium_api_key` and `premium_api_secret`             |
| `key_value_cache`     | `LAST_DATA_UPLOAD_TS` timestamp of last upload, `DOCKER_DEVICE_INFO` cache |

### REST API Endpoints for Premium

| Endpoint                      | Method  | Purpose                      |
|-------------------------------|---------|------------------------------|
| `/api/1/premium`              | PUT     | Set premium credentials       |
| `/api/1/premium`              | DELETE  | Remove premium credentials    |
| `/api/1/premium/sync`         | PUT     | Upload or download DB backup  |
| `/api/1/premium/devices`      | GET     | List registered devices       |
| `/api/1/premium/devices`      | DELETE  | Delete a registered device    |
| `/api/1/premium/devices`      | PATCH   | Edit device name              |
| `/api/1/premium/capabilities` | GET     | Retrieve subscriber capabilities |

### Task Manager Hooks

Premium tasks are integrated into the `TaskManager`'s scheduler to automate status checking and database uploads:

```python
# In TaskManager.potential_tasks list
self._maybe_check_premium_status,      # runs every 3600 seconds
# Conditionally added:
self._maybe_schedule_db_upload          # triggered if premium_sync_manager active
```

---

## References and Sources

- Premium authentication and API interaction: [`rotkehlchen/premium/premium.py:253-845`]()
- Database sync orchestration: [`rotkehlchen/premium/sync.py:49-436`]()
- TaskManager premium tasks: [`rotkehlchen/tasks/manager.py:117-1447`]()
- User limits and capability flags: [`rotkehlchen/premium/premium.py:68-122`]()
- Device identification and Docker auto-upgrade: [`rotkehlchen/premium/premium.py:206-488`]()
- API integration points: [`rotkehlchen/api/rest.py`](), [`rotkehlchen/db/dbhandler.py`](), [`rotkehlchen/db/cache.py`]()

---

For full technical implementation details, please review the child page:

- [Premium Sync and Device Management](#6.1) — Premium authentication workflows, device registration, encrypted database synchronization protocols, and automatic version upgrade logic.

---

