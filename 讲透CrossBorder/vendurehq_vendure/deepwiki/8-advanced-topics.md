<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · page 8 Advanced Topics · fetched 2026-11-17 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/core/e2e/entity-serialization.e2e-spec.ts](packages/core/e2e/entity-serialization.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/job.resolver.ts](packages/core/src/api/resolvers/admin/job.resolver.ts)
- [packages/core/src/api/schema/admin-api/job.api.graphql](packages/core/src/api/schema/admin-api/job.api.graphql)
- [packages/core/src/config/job-queue/job-queue-strategy.ts](packages/core/src/config/job-queue/job-queue-strategy.ts)
- [packages/core/src/job-queue/in-memory-job-queue-strategy.spec.ts](packages/core/src/job-queue/in-memory-job-queue-strategy.spec.ts)
- [packages/core/src/job-queue/in-memory-job-queue-strategy.ts](packages/core/src/job-queue/in-memory-job-queue-strategy.ts)
- [packages/core/src/job-queue/job-buffer/testing-job-buffer-storage-strategy.ts](packages/core/src/job-queue/job-buffer/testing-job-buffer-storage-strategy.ts)
- [packages/core/src/job-queue/job-queue.service.spec.ts](packages/core/src/job-queue/job-queue.service.spec.ts)
- [packages/core/src/job-queue/job-queue.service.ts](packages/core/src/job-queue/job-queue.service.ts)
- [packages/core/src/job-queue/job-queue.ts](packages/core/src/job-queue/job-queue.ts)
- [packages/core/src/job-queue/job.spec.ts](packages/core/src/job-queue/job.spec.ts)
- [packages/core/src/job-queue/job.ts](packages/core/src/job-queue/job.ts)
- [packages/core/src/job-queue/polling-job-queue-strategy.ts](packages/core/src/job-queue/polling-job-queue-strategy.ts)
- [packages/core/src/job-queue/testing-job-queue-strategy.ts](packages/core/src/job-queue/testing-job-queue-strategy.ts)
- [packages/core/src/job-queue/types.ts](packages/core/src/job-queue/types.ts)
- [packages/core/src/plugin/default-job-queue-plugin/default-job-queue-plugin.ts](packages/core/src/plugin/default-job-queue-plugin/default-job-queue-plugin.ts)
- [packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts](packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts)
- [packages/core/src/plugin/index.ts](packages/core/src/plugin/index.ts)
- [packages/dev-server/test-plugins/job-queue-test/job-queue-test-plugin.ts](packages/dev-server/test-plugins/job-queue-test/job-queue-test-plugin.ts)

</details>



This document covers advanced features and architectural patterns in Vendure that enable scalability, performance optimization, and extensibility. These topics include caching mechanisms, background job processing, multi-channel operations, performance tuning, and event-driven architecture.

For basic configuration concepts, see [Configuration System](#2.1). For plugin development patterns, see [Plugin System](#5).

---

## 8.1 Caching Strategy

Vendure implements a flexible caching system through the `CacheStrategy` interface, which provides tag-based invalidation and supports multiple backend implementations.

### Cache Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        Services["Core Services<br/>(OrderService, ProductService)"]
        CacheService["CacheService"]
    end
    
    subgraph "Cache Strategy Layer"
        CacheStrategy["CacheStrategy Interface"]
        InMemoryCache["InMemoryCacheStrategy"]
        RedisCache["RedisCacheStrategy<br/>(Plugin)"]
        SQLCache["SQLCacheStrategy<br/>(Plugin)"]
    end
    
    subgraph "Storage Backends"
        Memory["In-Memory Map"]
        Redis["Redis Server"]
        Database["SQL Database"]
    end
    
    subgraph "Session Cache"
        SessionStrategy["SessionCacheStrategy"]
        DefaultSessionCache["DefaultSessionCacheStrategy"]
    end
    
    Services --> CacheService
    CacheService --> CacheStrategy
    CacheStrategy --> InMemoryCache
    CacheStrategy --> RedisCache
    CacheStrategy --> SQLCache
    
    InMemoryCache --> Memory
    RedisCache --> Redis
    SQLCache --> Database
    
    Services --> SessionStrategy
    SessionStrategy --> DefaultSessionCache
    DefaultSessionCache --> CacheStrategy
```

Sources: [packages/core/src/config/vendure-config.ts:62](), [packages/core/src/config/default-config.ts:247-249]()

### Cache Configuration

The cache strategy is configured in `VendureConfig.systemOptions`. The `InMemoryCacheStrategy` maintains an LRU (Least Recently Used) cache. For production deployments with multiple server instances, a distributed cache like Redis should be used via a plugin.

Sources: [packages/core/src/config/default-config.ts:247-249](), [packages/core/src/config/vendure-config.ts:1000-1013]()

### Tag-Based Cache Invalidation

Vendure's cache system supports tag-based invalidation, allowing precise cache clearing when entities change. When an entity is modified, related cache entries with matching tags are automatically cleared, ensuring data consistency across the application.

Sources: [packages/core/src/config/vendure-config.ts:1000-1013]()

### Session Caching

Sessions are cached separately using `SessionCacheStrategy`, which defaults to using the main `CacheStrategy`. The `sessionCacheTTL` determines how long session data remains cached before being refreshed from the database.

Sources: [packages/core/src/config/vendure-config.ts:415-430](), [packages/core/src/config/default-config.ts:97-108]()

### Cache Strategy Lifecycle

Cache strategies implement the `InjectableStrategy` interface, allowing initialization and cleanup. The `init()` method receives an `Injector` instance, enabling strategies to access other services during initialization.

Sources: [packages/core/src/common/types/injectable-strategy.ts:1-33]()

For details, see [Caching Strategy](#8.1).

---

## 8.2 Job Queue System

The job queue system handles background processing, scheduled tasks, and asynchronous operations. It supports multiple backend implementations and provides buffering mechanisms for high-throughput scenarios.

### Job Queue Architecture

```mermaid
graph TB
    subgraph "Job_Creation"
        Services["Services<br/>(OrderService, CollectionService)"]
        JobQueueService["JobQueueService"]
    end
    
    subgraph "Queue_Strategy_Layer"
        JobQueueStrategy["JobQueueStrategy Interface"]
        InMemoryQueue["InMemoryJobQueueStrategy"]
        SqlQueue["SqlJobQueueStrategy"]
        BullMQQueue["BullMQJobQueueStrategy"]
    end
    
    subgraph "Job_Processing"
        Worker["Worker Process<br/>bootstrapWorker()"]
        JobRunner["Job Runner"]
    end
    
    subgraph "Job_Buffering"
        BufferService["JobBufferService"]
        SqlBuffer["SqlJobBufferStorageStrategy"]
    end
    
    Services --> JobQueueService
    JobQueueService --> JobQueueStrategy
    JobQueueStrategy --> InMemoryQueue
    JobQueueStrategy --> SqlQueue
    JobQueueStrategy --> BullMQQueue
    
    JobQueueService --> BufferService
    BufferService --> SqlBuffer
    
    JobQueueStrategy --> Worker
    Worker --> JobRunner
```

Sources: [packages/core/src/job-queue/job-queue.service.ts:51-215](), [packages/core/src/config/vendure-config.ts:880-902]()

### Core Components

| Class/Interface | Role | Location |
|---|---|---|
| `JobQueueService` | Main entry point for creating and managing queues | [packages/core/src/job-queue/job-queue.service.ts:51-215]() |
| `JobQueue` | Represents a specific named queue for processing jobs | [packages/core/src/job-queue/job-queue.ts:22-110]() |
| `Job` | Entity representing a single unit of background work | [packages/core/src/job-queue/job.ts:37-227]() |
| `JobQueueStrategy` | Interface for queue backends (SQL, Redis, etc.) | [packages/core/src/config/job-queue/job-queue-strategy.ts:1-48]() |
| `SqlJobQueueStrategy` | Default strategy using the main SQL database | [packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts:22-156]() |

### Job States

Jobs move through a lifecycle defined by the `JobState` enum:
* `PENDING`: Created but not yet picked up by a worker.
* `RUNNING`: Currently being processed.
* `COMPLETED`: Successfully finished.
* `RETRYING`: Failed but scheduled for another attempt based on `backoffStrategy`.
* `FAILED`: Exceeded retry limit or encountered a terminal error.
* `CANCELLED`: Manually stopped via API.

Sources: [packages/core/src/api/schema/admin-api/job.api.graphql:27-34](), [packages/core/src/job-queue/job.ts:154-190]()

### Job Buffering

The `JobBufferService` allows collecting jobs (e.g., search index updates) and flushing them in batches. This is managed via `JobBuffer` instances and stored using a `JobBufferStorageStrategy`.

Sources: [packages/core/src/job-queue/job-queue.service.ts:117-170](), [packages/core/src/plugin/default-job-queue-plugin/sql-job-buffer-storage-strategy.ts:1-20]()

For details, see [Job Queue System](#8.2).

---

## 8.3 Multi-Channel Architecture

Vendure's multi-channel system enables a single application instance to serve multiple storefronts, marketplaces, or sales channels with channel-specific data and configurations.

### Channel Data Model

Channels are used to isolate data. Entities like `Product`, `ProductVariant`, and `Collection` are assigned to channels. `ProductVariantPrice` and `StockLevel` are specifically channel-aware, allowing different prices and inventory counts per channel.

Sources: [packages/core/src/config/vendure-config.ts:177-179](), [packages/core/src/config/vendure-config.ts:730-738]()

### Channel Identification

Channels are identified by a token passed in the request header or query parameter (defaulting to `vendure-token`). The `RequestContext` carries this `channelId` through the service layer.

Sources: [packages/core/src/config/default-config.ts:73-95]()

For details, see [Multi-Channel Architecture](#8.3).

---

## 8.4 Performance Optimization

Performance in Vendure is achieved through efficient database usage, background processing, and strategic caching.

### Optimization Strategies

* **Database Indexing**: Core entities use optimized indexes for common lookups.
* **List Query Limits**: `apiOptions` enforce limits like `shopListQueryLimit` and `adminListQueryLimit` to prevent resource exhaustion.
* **Asynchronous Operations**: Heavy tasks like collection filter updates are offloaded to the Job Queue.
* **Entity Caching**: Frequently accessed settings like Channels and Zones are cached via `entityOptions` TTLs.

Sources: [packages/core/src/config/vendure-config.ts:145-154](), [packages/core/src/config/vendure-config.ts:798-807]()

For details, see [Performance Optimization](#8.4).

---

## 8.5 Event System

The `EventBus` is a central hub for publishing and subscribing to domain events within the application.

### Event Propagation

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Action["Something happens in the system"]
    end
    
    subgraph "Code_Entity_Space"
        Service["OrderService"]
        Event["OrderStateTransitionEvent"]
        Bus["EventBus"]
        Plugin["EmailPlugin"]
    end
    
    Action -- "triggers" --> Service
    Service -- "publishes" --> Event
    Event -- "via" --> Bus
    Bus -- "notifies" --> Plugin
```

Sources: [packages/core/src/config/config.module.ts:15-37]()

### Domain Events

Events are TypeScript classes representing specific occurrences, such as:
* `OrderStateTransitionEvent`: Published when an order changes status.
* `ProductEvent`: Published when a product is created or updated.
* `AccountRegistrationEvent`: Published when a new user registers.

Plugins use the `EventBus.ofType()` method to filter and react to specific event types.

Sources: [packages/core/src/plugin/default-job-queue-plugin/default-job-queue-plugin.ts:146-150]() (Example of task scheduling via events/scheduler)

For details, see [Event System](#8.5).

---

