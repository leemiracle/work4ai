<!-- source: DeepWiki mcp.deepwiki.com · repo heroiclabs/nakama · page 6 Storage and Data · fetched 2026-11-12 -->

# Storage and Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/api_group.go
- server/console_group.go
- server/core_group.go
- server/core_leaderboard.go
- server/core_multi.go
- server/core_storage.go
- server/core_storage_test.go
- server/core_tournament.go
- server/core_wallet.go
- server/leaderboard_cache.go
- server/leaderboard_rank_cache_test.go

</details>



This document provides a technical overview of Nakama's storage and data management systems. Nakama implements several specialized storage mechanisms for different types of game data, all built on a unified data persistence layer. For details on specific subsystems, see [Storage System](#6.1), [Leaderboards](#6.2), [Tournaments](#6.3), and [In-App Purchases](#6.4).

## Storage and Data System Architecture

Nakama's storage and data architecture is centered on a flexible key-value storage model, with additional systems for virtual economies, leaderboards, and tournaments. All systems persist data to a relational database (PostgreSQL or CockroachDB).

**Diagram: Storage and Data System Architecture**

```mermaid
flowchart TD
    subgraph "ClientLayer"
        GameClients["Game Clients"]
        ConsoleUI["Console UI"]
    end

    subgraph "APIGatewayLayer"
        REST["REST API"]
        gRPC["gRPC API"]
        WebSocket["WebSocket API"]
    end

    subgraph "CoreServerLayer"
        ApiServer["ApiServer"]
        Runtime["Runtime (Lua/JS/Go)"]
    end

    subgraph "BusinessLogicLayer"
        StorageSystem["core_storage.go:Storage*"]
        WalletSystem["core_wallet.go:Wallet*"]
        LeaderboardSystem["core_leaderboard.go:Leaderboard*"]
        TournamentSystem["core_tournament.go:Tournament*"]
    end

    subgraph "InfrastructureLayer"
        DB["PostgreSQL/CockroachDB"]
        StorageIndex["StorageIndex"]
        LeaderboardCache["leaderboard_cache.go:LeaderboardCache"]
    end

    GameClients --> REST
    GameClients --> gRPC
    GameClients --> WebSocket
    ConsoleUI --> ApiServer

    REST --> ApiServer
    gRPC --> ApiServer
    WebSocket --> ApiServer

    ApiServer --> Runtime
    Runtime --> StorageSystem
    Runtime --> WalletSystem
    Runtime --> LeaderboardSystem
    Runtime --> TournamentSystem

    StorageSystem --> DB
    WalletSystem --> DB
    LeaderboardSystem --> DB
    TournamentSystem --> DB

    StorageSystem --> StorageIndex
    LeaderboardSystem --> LeaderboardCache
```

Sources: [server/core_storage.go:1-15]() [server/core_wallet.go:1-15]() [server/core_leaderboard.go:1-15]() [server/core_tournament.go:1-15]()

## Core Storage System

The core storage system in Nakama is implemented as a schema-less key-value store, with each object uniquely identified by a tuple of collection, key, and user ID. The system is designed for flexibility and fine-grained access control.

**Diagram: Storage System Code Entities**

```mermaid
classDiagram
    class "api.StorageObject" {
        +string Collection
        +string Key
        +string UserId
        +string Value
        +string Version
        +int32 PermissionRead
        +int32 PermissionWrite
        +timestamp CreateTime
        +timestamp UpdateTime
    }

    class "core_storage.go:StorageOpWrite" {
        +string OwnerID
        +api.WriteStorageObject Object
        +permissionRead()
        +permissionWrite()
        +expectedVersion()
    }

    class "core_storage.go:StorageOpDelete" {
        +string OwnerID
        +api.DeleteStorageObjectId ObjectID
    }

    class "core_storage.go:StorageReadObjects"
    class "core_storage.go:StorageWriteObjects"
    class "core_storage.go:StorageDeleteObjects"
    class "core_storage.go:StorageListObjects"

    "core_storage.go:StorageReadObjects" --> "api.StorageObject"
    "core_storage.go:StorageWriteObjects" --> "api.StorageObject"
    "core_storage.go:StorageDeleteObjects" --> "api.StorageObject"
    "core_storage.go:StorageListObjects" --> "api.StorageObject"
```

Sources: [server/core_storage.go:50-121]()

### Storage Object Structure

Each storage object in Nakama is defined by the following fields:

| Field            | Description                                                        |
|------------------|--------------------------------------------------------------------|
| Collection       | Logical grouping of objects (similar to a table name)              |
| Key              | Unique key within the collection and user scope                    |
| UserId           | Owner of the object (UUID)                                         |
| Value            | JSON-encoded data payload                                          |
| Version          | MD5 hash of the value, used for optimistic concurrency control     |
| PermissionRead   | Read access: 0 (none), 1 (owner only), 2 (public)                  |
| PermissionWrite  | Write access: 0 (none), 1 (owner only)                             |
| CreateTime       | Timestamp of object creation                                       |
| UpdateTime       | Timestamp of last update                                           |

This structure enables flexible, per-object access control and supports optimistic concurrency via MD5 hashing [server/core_storage.go:75-78]().

Sources: [server/core_storage.go:195-206]()

### Permissions Model

Nakama's storage system enforces access control at the object level using integer permission fields.

- `PermissionRead`: 0 = no access, 1 = owner only, 2 = public [server/core_storage.go:163-165]()
- `PermissionWrite`: 0 = no access, 1 = owner only [server/core_storage.go:67-72]()

Sources: [server/core_storage.go:59-72]()

### Storage Operations

The storage system exposes four primary operations:

| Operation   | Function Name                  | Description                                                                 |
|-------------|-------------------------------|-----------------------------------------------------------------------------|
| Read        | `StorageReadObjects`          | Retrieve objects by collection, key, and user ID.                           |
| Write       | `StorageWriteObjects`         | Create or update objects with version checks [server/core_storage.go:75-78]().|
| Delete      | `StorageDeleteObjects`        | Remove objects, enforcing write permissions.                                |
| List        | `StorageListObjects`          | Enumerate objects with pagination and permission filtering [server/core_storage.go:122-175]().|

For details, see [Storage System](#6.1).

## Wallet System

Nakama provides a wallet system for managing in-game virtual currencies. Each user has a wallet stored as a JSON object, and all changes are tracked in a wallet ledger for auditability.

**Diagram: Wallet System Code Entities**

```mermaid
classDiagram
    class "core_wallet.go:walletUpdate" {
        +uuid.UUID UserID
        +map[string]int64 Changeset
        +string Metadata
    }
    class "core_wallet.go:walletLedger" {
        +string ID
        +string UserID
        +map[string]int64 Changeset
        +map[string]interface{} Metadata
        +int64 CreateTime
        +int64 UpdateTime
    }
    class "core_wallet.go:UpdateWallets"
    class "core_wallet.go:updateWallets"

    "core_wallet.go:UpdateWallets" --> "core_wallet.go:updateWallets"
    "core_wallet.go:updateWallets" --> "core_wallet.go:walletUpdate"
    "core_wallet.go:updateWallets" --> "core_wallet.go:walletLedger"
```

Sources: [server/core_wallet.go:45-84]()

### Wallet Operations

The wallet system supports atomic updates that prevent negative balances.

- **UpdateWallets**: Wraps the update logic in a transaction [server/core_wallet.go:93-109]().
- **updateWallets**: Decodes the current JSON wallet from the `users` table, applies the `Changeset`, and encodes it back [server/core_wallet.go:133-211]().

Sources: [server/core_wallet.go:86-112]()

## Leaderboards and Tournaments

Nakama provides high-performance competitive features through leaderboards and tournaments.

- **Leaderboards**: Support various operators like `BEST`, `SET`, `INCREMENT`, and `DECREMENT` [server/core_leaderboard.go:61-67](). They use a `LeaderboardCache` for fast retrieval and a `LeaderboardRankCache` for ranking [server/leaderboard_cache.go:154-166]().
- **Tournaments**: Built on top of leaderboards, adding duration, reset schedules (cron), and join requirements [server/core_tournament.go:46-60]().

For details, see [Leaderboards](#6.2) and [Tournaments](#6.3).

## Atomic Multi-Operation Support

Nakama supports atomic multi-operation transactions via the `MultiUpdate` function. This allows combining account updates, storage writes/deletes, and wallet updates into a single transaction [server/core_multi.go:36-65]().

Sources: [server/core_multi.go:27-78]()

## In-App Purchases (IAP)

Nakama includes a system for validating receipts from various providers (Apple, Google, Facebook, Steam). This ensures that game progression or virtual currency awards are only granted after successful payment verification.

For details, see [In-App Purchases](#6.4).

## Summary

Nakama's storage systems provide a flexible foundation for game data management:

1. **Core Storage**: Schema-less object storage with granular access control.
2. **Wallet System**: Transactional storage for in-game economies.
3. **Leaderboards/Tournaments**: Specialized competitive data structures with in-memory caching.
4. **Atomic Operations**: Support for complex multi-system updates via `MultiUpdate`.

For more detailed information, refer to the specialized documents:

- [Storage System](#6.1)
- [Leaderboards](#6.2)
- [Tournaments](#6.3)
- [In-App Purchases](#6.4)

---

