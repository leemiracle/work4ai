<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 9 Data Access Layer · fetched 2026-11-13 -->

# Data Access Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/repo/controller.go](app/api/controller/repo/controller.go)
- [app/api/controller/repo/wire.go](app/api/controller/repo/wire.go)
- [app/api/controller/reposettings/controller.go](app/api/controller/reposettings/controller.go)
- [app/api/controller/reposettings/general_find_space.go](app/api/controller/reposettings/general_find_space.go)
- [app/api/controller/reposettings/general_update_space.go](app/api/controller/reposettings/general_update_space.go)
- [app/api/controller/reposettings/wire.go](app/api/controller/reposettings/wire.go)
- [app/api/controller/space/controller.go](app/api/controller/space/controller.go)
- [app/api/controller/space/wire.go](app/api/controller/space/wire.go)
- [app/api/handler/reposettings/general_find_space.go](app/api/handler/reposettings/general_find_space.go)
- [app/api/handler/reposettings/general_update_space.go](app/api/handler/reposettings/general_update_space.go)
- [app/router/api.go](app/router/api.go)
- [app/services/importer/wire.go](app/services/importer/wire.go)
- [app/services/settings/general_space.go](app/services/settings/general_space.go)
- [app/services/settings/general_space_test.go](app/services/settings/general_space_test.go)
- [app/services/settings/service.go](app/services/settings/service.go)
- [app/services/settings/service_space.go](app/services/settings/service_space.go)
- [app/services/settings/settings.go](app/services/settings/settings.go)
- [app/services/settings/wire.go](app/services/settings/wire.go)
- [app/services/wire.go](app/services/wire.go)
- [app/store/database.go](app/store/database.go)
- [app/store/database/settings.go](app/store/database/settings.go)
- [app/store/database/wire.go](app/store/database/wire.go)
- [audit/audit.go](audit/audit.go)
- [audit/objects.go](audit/objects.go)
- [cli/operations/server/config.go](cli/operations/server/config.go)
- [cmd/gitness/wire.go](cmd/gitness/wire.go)
- [cmd/gitness/wire_gen.go](cmd/gitness/wire_gen.go)
- [registry/app/api/controller/pkg/generic/controller.go](registry/app/api/controller/pkg/generic/controller.go)
- [registry/app/api/controller/pkg/generic/wire.go](registry/app/api/controller/pkg/generic/wire.go)
- [registry/app/pkg/audit/artifact.go](registry/app/pkg/audit/artifact.go)
- [store/database/config.go](store/database/config.go)
- [store/database/pool/pool.go](store/database/pool/pool.go)
- [types/config.go](types/config.go)

</details>



## Purpose and Scope

The Data Access Layer in Gitness provides a clean abstraction over database operations through the Repository pattern. It defines store interfaces for all major entities (repositories, spaces, pull requests, pipelines, etc.) and their implementations, along with a multi-layered caching system for performance optimization. This document covers the store interface definitions, database implementations, transaction management, and caching strategies.

For details, see [Store Interfaces and Implementations](#9.1), [Caching and Reference Resolution](#9.2), and [Audit Logging and Settings](#9.3).

---

## Store Interface Pattern and Repository Pattern

Gitness uses the Repository pattern to separate data access logic from business logic. All data access is performed through store interfaces defined in `app/store/database.go`, which are then implemented by concrete database implementations using `sqlx` and `squirrel` for query building.

### Core Architecture

```mermaid
graph TB
    subgraph "Business Layer"
        Controllers["Controllers<br/>(repo.Controller, space.Controller)"]
        Services["Services<br/>(pullreq.Service, gitspace.Service)"]
    end
    
    subgraph "Data Access Layer"
        StoreInterfaces["Store Interfaces<br/>app/store/database.go"]
        
        subgraph "Store Implementations"
            DatabaseStores["Database Stores<br/>app/store/database/*"]
            CacheStores["Cache Stores<br/>app/store/cache/*"]
        end
        
        Transactor["dbtx.Transactor<br/>Transaction Management"]
    end
    
    subgraph "Infrastructure"
        DB["sqlx.DB<br/>(PostgreSQL/SQLite)"]
        Redis["Redis UniversalClient<br/>(Optional Caching)"]
    end
    
    Controllers --> StoreInterfaces
    Services --> StoreInterfaces
    Controllers --> Transactor
    Services --> Transactor
    
    StoreInterfaces --> DatabaseStores
    StoreInterfaces --> CacheStores
    
    DatabaseStores --> DB
    CacheStores --> Redis
    Transactor --> DB
```

**Sources:** [app/store/database.go:28-28](), [app/api/controller/repo/controller.go:89-102](), [app/api/controller/space/controller.go:85-94]()

---

## Core Store Interfaces

The system defines store interfaces for all major entities. Each interface follows a consistent pattern with CRUD operations and query methods.

### Primary Store Entities and Types

| Entity Type | Store Interface | Definition | Implementation Provider |
| :--- | :--- | :--- | :--- |
| `Principal` | `PrincipalStore` | [app/store/database.go:30-140]() | [app/store/database/wire.go:126-128]() |
| `Repository` | `RepoStore` | [app/store/database.go:203-248]() | [app/store/database/wire.go:174-181]() |
| `Space` | `SpaceStore` | [app/store/database.go:175-201]() | [app/store/database/wire.go:165-171]() |
| `PullReq` | `PullReqStore` | [app/store/database.go:346-402]() | [app/store/database/wire.go:255-255]() |
| `GitspaceConfig` | `GitspaceConfigStore` | [app/store/database.go:618-644]() | [app/store/database/wire.go:236-243]() |

For details on implementations, see [Store Interfaces and Implementations](#9.1).

---

## Transaction Management and Migrations

The system uses a `Transactor` interface for managing database transactions across store operations. Controllers use the `dbtx` package to ensure atomicity. The database is initialized and migrated automatically on startup using the `ProvideDatabase` function.

### Database Initialization Flow

```mermaid
graph LR
    Wire["Wire Provider<br/>cmd/gitness/wire_gen.go"]
    ProvideDB["ProvideDatabase<br/>app/store/database/wire.go"]
    Connect["ConnectAndMigrate<br/>store/database/config.go"]
    Migrator["migrator (migrate.Migrate)<br/>app/store/database/wire.go"]
    
    Wire --> ProvideDB
    ProvideDB --> Connect
    Connect --> Migrator
```

**Sources:** [app/store/database/wire.go:105-123](), [app/store/database/wire.go:98-102](), [cmd/gitness/wire_gen.go:129-129]()

### Optimistic Locking Pattern

Many stores implement optimistic locking to prevent lost updates. This is handled at the controller level when updating entities that may have concurrent modifications, such as repositories or pull requests.

```go
// Example reference to Transactor usage in Repo Controller
type Controller struct {
    tx dbtx.Transactor
    repoStore store.RepoStore
    // ...
}
```

**Sources:** [app/api/controller/repo/controller.go:86-89](), [app/api/controller/space/controller.go:80-81]()

---

## Caching Architecture

The system implements a multi-layered caching architecture using both in-memory and Redis backends. The `refcache` package provides high-level "finders" that abstract the complexity of looking up entities by various references (IDs vs. Paths).

### Cache Flow and Entity Resolution

```mermaid
graph TB
    subgraph "API Layer"
        Request["HTTP Request<br/>repo_ref: 'space1/repo1'"]
    end
    
    subgraph "RefCache Layer"
        RepoFinder["RepoFinder.FindByRef()<br/>app/services/refcache/repo_finder.go"]
        SpacePathCache["SpacePathCache.Get()<br/>app/store/cache/space_path.go"]
    end
    
    subgraph "Cache Implementation"
        Redis["Redis[K, V]<br/>cache/redis_cache.go"]
        RepoIDCache["RepoIDCache<br/>ID -> RepositoryCore"]
    end
    
    subgraph "Database Layer"
        RepoStore["RepoStore.Find()<br/>app/store/database/repo.go"]
    end
    
    Request --> RepoFinder
    RepoFinder --> SpacePathCache
    RepoFinder --> RepoIDCache
    RepoIDCache --> Redis
    Redis -- "Miss" --> RepoStore
```

**Sources:** [app/api/controller/repo/controller.go:105-106](), [types/config.go:113-120](), [app/store/database/wire.go:166-170]()

### Key Caching Components

*   **`SpacePathCache`**: Essential for resolving hierarchical paths in a flat database structure. [app/store/database/wire.go:157-162]()
*   **`PrincipalInfoCache`**: Used to quickly fetch user details for display (e.g., in PR activity). [app/store/database/wire.go:138-142]()
*   **`LastCommitCache`**: Specialized cache for Git operations, configurable via `GITNESS_GIT_LAST_COMMIT_CACHE_MODE`. [types/config.go:113-120]()

For details, see [Caching and Reference Resolution](#9.2).

---

## Audit Logging and Settings

Gitness includes an audit subsystem for tracking resource changes and a hierarchical settings system for space and repository configuration.

*   **Audit Service**: Logs actions like `ActionCreated`, `ActionUpdated`, and `ActionDeleted` for resources like `ResourceTypeRepository` and `ResourceTypePullRequest`. [audit/audit.go:57-93]()
*   **Settings Store**: Manages per-resource configuration, provided via `ProvideSettingsStore`. [app/store/database/wire.go:68-68]()

For details, see [Audit Logging and Settings](#9.3).

---

## Child Pages

*   **[Store Interfaces and Implementations](#9.1)**: Detailed look at `RepoStore`, `SpaceStore`, and the database schema mapping. Covers `dbtx` and the migration system.
*   **[Caching and Reference Resolution](#9.2)**: Deep dive into `RepoFinder`, `SpaceFinder`, and the Redis/In-memory cache provider implementations.
*   **[Audit Logging and Settings](#9.3)**: Documentation for the `audit.Service` and the hierarchical settings system for repositories and spaces.

**Sources:** [app/store/database.go:15-26](), [app/store/database/wire.go:31-96](), [audit/audit.go:160-171]()

---

