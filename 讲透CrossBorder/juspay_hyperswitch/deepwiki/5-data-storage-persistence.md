<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · page 5 Data Storage & Persistence · fetched 2026-11-17 -->

# Data Storage & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/diesel_models/src/kv.rs](crates/diesel_models/src/kv.rs)
- [crates/diesel_models/src/lib.rs](crates/diesel_models/src/lib.rs)
- [crates/diesel_models/src/query.rs](crates/diesel_models/src/query.rs)
- [crates/router/src/db.rs](crates/router/src/db.rs)
- [crates/router/src/types/storage.rs](crates/router/src/types/storage.rs)
- [crates/storage_impl/src/lib.rs](crates/storage_impl/src/lib.rs)
- [crates/storage_impl/src/mock_db.rs](crates/storage_impl/src/mock_db.rs)
- [crates/storage_impl/src/redis/kv_store.rs](crates/storage_impl/src/redis/kv_store.rs)

</details>



## Purpose and Scope

This document provides a high-level overview of the data storage and persistence architecture in HyperSwitch, covering the primary abstractions, technologies, and integration strategies used to store, cache, and stream data. The persistence layer distinguishes between transactional data storage, caching, event streaming, and key management, facilitating scalability and security for payment processing workflows.

The persistence design supports multiple storage schemes, including standard relational persistence via PostgreSQL and an optimized Key-Value (KV) usage pattern with Redis caching and asynchronous draining to the database. The architecture also integrates event streaming for analytics via Kafka, and encryption of sensitive data using merchant-scoped keys.

Detailed technical explanations and code references for each aspect of storage can be found in the linked child pages.

---

## Storage Interface Architecture

HyperSwitch implements a comprehensive trait-based storage abstraction to encapsulate the persistence behaviors. This approach allows swapping and composing various storage backend implementations while decoupling client logic from backend choice or testing concerns.

### Key Traits and Implementations

- `StorageInterface` defines a broad set of traits for all domain entities within a merchant-scoped context (e.g., Payment Intents, Attempts, Refunds, Customers). [crates/router/src/db.rs:101-175]()
- `GlobalStorageInterface` provides system-wide data access such as Users and Roles. [crates/router/src/db.rs:177-193]()
- Concrete implementations include:
  - `Store` — the primary PostgreSQL-backed implementation. [crates/storage_impl/src/database/store.rs:1-10]()
  - `RouterStore` — a layered router on top of the database and cache layers. [crates/storage_impl/src/lib.rs:71-80]()
  - `KafkaStore` — a decorator that wraps a `StorageInterface` to publish events to Kafka for analytics. [crates/router/src/db.rs:77-77]()
  - `MockDb` — an in-memory mock implementation for testing. [crates/storage_impl/src/mock_db.rs:30-78]()

#### Diagram: Storage Interface and Backend Mapping

```mermaid
graph TB
    subgraph "Storage Interface Traits [crates/router/src/db.rs]"
        SI["StorageInterface"]
        GSI["GlobalStorageInterface"]
    end
    
    subgraph "Implementation Layer"
        ST["Store (PostgreSQL)"]
        MS["MockDb (In-memory)"]
        RS["RouterStore (DB+Redis)"]
        KS["KafkaStore (Decorator)"]
    end
    
    subgraph "Backend Technologies"
        PG[("PostgreSQL (diesel_models)")]
        RD[("Redis (redis_interface)")]
        KFK[("Kafka/Analytics")]
    end
    
    SI -.->|implemented by| ST
    GSI -.->|implemented by| ST
    
    ST -->|uses| RS
    RS -->|uses| PG
    RS -->|uses| RD
    
    KS -->|decorates| SI
    
    MS -.->|implements| SI
    
    KS --> KFK
```

The `StorageInterface` includes numerous domain-specific traits such as `address::AddressInterface`, `api_keys::ApiKeyInterface`, `customers::CustomerInterface`, `payment_attempt::PaymentAttemptInterface`, `payment_intent::PaymentIntentInterface`, `refund::RefundInterface`, and many more [crates/router/src/db.rs:105-161](), exposing a unified API for storage operations within a merchant's context. The `GlobalStorageInterface` covers system-level data including user and role management.

`RouterStore` is an abstraction combining both PostgreSQL (via Diesel ORM) and Redis caching beneath it, enriching the persistence with cache capabilities. [crates/storage_impl/src/lib.rs:71-80]()

`KafkaStore` functions as a decorator on top of a `StorageInterface` to handle event publication for analytics purposes. [crates/router/src/db.rs:77-77]()

For a full trait hierarchy and details, see [Storage Interface Architecture](#5.1).

Sources: [crates/router/src/db.rs:93-175](), [crates/storage_impl/src/lib.rs:67-80](), [crates/storage_impl/src/mock_db.rs:27-140]()

---

## Database Layer (PostgreSQL)

The PostgreSQL database, accessed through Diesel ORM, is the primary storage backend for HyperSwitch's transactional data.

### Diesel ORM and Querying

- Database schemas and domain models are declared in the `diesel_models` crate, which provides Diesel-compatible Rust structs and schema definitions. [crates/diesel_models/src/lib.rs:1-70]()
- Queries are built with Diesel's type-safe DSL. The system uses modules segmented by domain entity for queries and updates, for example, `diesel_models::query::address` or `diesel_models::query::payment_intent`. [crates/diesel_models/src/query.rs:1-56]()
- Connection management is wrapped in `DatabaseConnectionWithContext`, pairing pooled Diesel connections with request IDs and event emitters to allow tracing and observability. [crates/diesel_models/src/lib.rs:100-133]()
- Diesel query objects can be serialized into `SerializableQuery` structures capturing SQL text and bound parameters. This enables transparent query replay and integration with KV draining. [crates/diesel_models/src/kv.rs:30-176]()

### Schema Migration

- HyperSwitch supports dual migration tracks for legacy and newer schema layouts to facilitate smooth upgrades.
- Migrations are organized under `migrations/`, `v2_compatible_migrations/`, and `v2_migrations/` folders with continuous integration checks to ensure consistency.

For comprehensive coverage on querying, schema, and migrations, see [Database Layer (PostgreSQL)](#5.2).

Sources: [crates/diesel_models/src/lib.rs:1-133](), [crates/diesel_models/src/query.rs:1-56](), [crates/diesel_models/src/kv.rs:20-176]()

---

## Caching Strategy (Redis)

Redis is employed as a high-performance caching and key-value store to accelerate common data access patterns.

### RedisStore and KVRouterStore

- The `RedisStore` provides raw connection pooling and Redis command wrappers. [crates/storage_impl/src/redis/mod.rs:1-10]()
- `RouterStore` combines PostgreSQL and Redis layers, coordinating cache coherence and database transactions. [crates/storage_impl/src/lib.rs:71-80]()
- `KVRouterStore` augments `RouterStore` with specialized logic for the key-value storage scheme, including data partitioning by sharded keys and TTL management. [crates/storage_impl/src/kv_router_store.rs:1-10]()
- The KV scheme shards keys by `PartitionKey` variants, such as `PartitionKey::MerchantIdPaymentId` or `PartitionKey::MerchantIdCustomerId`, distributing storage and improving concurrency. [crates/storage_impl/src/redis/kv_store.rs:24-60]()
- Supported Redis operations are enumerated in `KvOperation` (e.g., `Hset`, `Get`, `SetNx`) to abstract Redis commands. [crates/storage_impl/src/redis/kv_store.rs:128-135]()
- Writes into Redis are asynchronously drained by a streaming system that converts cached changes into serialized Diesel queries for persistence in PostgreSQL.
- This hybrid approach optimizes performance for high-volume payment operations while ensuring data durability.

#### Diagram: KV Storage Scheme and Interaction

```mermaid
graph TD
    RedisStore["RedisStore (redis_interface)"]
    KVRouterStore["KVRouterStore (storage_impl)"]
    RouterStore["RouterStore (DB+Redis)"]
    DrainerStream["Drainer Stream (Event Stream)"]
    PgStore["PostgreSQL Store (diesel_models)"]
    
    KVRouterStore -->|wraps| RouterStore
    RouterStore --> RedisStore
    RouterStore --> PgStore
    KVRouterStore -->|writes events to| DrainerStream
    DrainerStream --> PgStore
```

This design facilitates the most performant path for typical access with Redis, while providing eventual consistency via background persistence to PostgreSQL.

For details on Redis caching, invalidation, and the KV storage scheme, see [Caching Strategy (Redis)](#5.3).

Sources: [crates/storage_impl/src/redis/kv_store.rs:13-135](), [crates/storage_impl/src/kv_router_store.rs:40-217](), [crates/storage_impl/src/lib.rs:67-80](), [crates/diesel_models/src/kv.rs:30-176]()

---

## Event System & Kafka Integration

HyperSwitch integrates Kafka for event streaming, analytics, and asynchronous processing of storage operations.

### KafkaStore Decorator Pattern

- The `KafkaStore` wraps a `StorageInterface` implementation and intercepts storage actions to publish corresponding events to Kafka topics. [crates/router/src/db.rs:77-77]()
- This enables real-time streaming of changes for analytics pipelines and event-driven microservices.
- Events are also persisted through the `EventInterface` for additional processing or audit requirements. [crates/router/src/db.rs:115-115]()

Such a decorator pattern cleanly separates event publishing concerns from domain storage logic.

For more information, see [Event System & Kafka Integration](#5.4).

Sources: [crates/router/src/db.rs:75-75]()

---

## Encryption & Key Management

Data protection is ensured via field-level encryption integrated with the storage layer.

### MerchantKeyStore and KeyManagerState

- `MerchantKeyStore` manages keys scoped at the merchant level, used to encrypt/decrypt sensitive fields transparently. [crates/router/src/db.rs:31-31]()
- Storage implementations can hold and update a `KeyManagerState` instance containing cryptographic context, including request-scoped metadata. [crates/storage_impl/src/lib.rs:79-79](), [crates/storage_impl/src/lib.rs:104-114]()
- Encryption keys secure sensitive fields such as card data or tokens before persistence, balancing security and data usability.

This scheme facilitates centralized and consistent key management integrated into all persistence operations.

For detailed coverage, see [Encryption & Key Management](#5.5).

Sources: [crates/router/src/db.rs:31-175](), [crates/storage_impl/src/mock_db.rs:72-78]()

---

## Testing with MockDb

For development and automated testing, HyperSwitch offers `MockDb` — a complete in-memory storage implementation.

### Features of MockDb

- Implements the full `StorageInterface` trait set, emulating persistent data collections with thread-safe vectors. [crates/storage_impl/src/mock_db.rs:30-78]()
- Covers entities like `payment_intents`, `payment_attempts`, `customers`, `refunds`, and many others. [crates/storage_impl/src/mock_db.rs:35-39]()
- Includes an instance of `RedisStore` without event emitters for internal caching simulation. [crates/storage_impl/src/mock_db.rs:102-106]()
- Used in unit and integration tests to avoid dependencies on external services.

#### Diagram: MockDb In-Memory Persistence

```mermaid
graph LR
    subgraph "MockDb In-Memory Collections"
        MI["payment_intents: Arc<Mutex<Vec<PaymentIntent>>>"]
        MA["payment_attempts: Arc<Mutex<Vec<PaymentAttempt>>>"]
        MC["customers: Arc<Mutex<Vec<store::Customer>>>"]
        MR["refunds: Arc<Mutex<Vec<store::Refund>>>"]
    end
    
    MS["MockDb Struct"] --> MI
    MS --> MA
    MS --> MC
    MS --> MR
```

This mock store ensures test isolation and faster feedback loops.

Sources: [crates/storage_impl/src/mock_db.rs:27-140]()

---

## Sub-Pages for Detailed Coverage

- [Storage Interface Architecture](#5.1) — Storage trait hierarchy, DieselStore/KafkaStore, and scheme selection.
- [Database Layer (PostgreSQL)](#5.2) — Diesel ORM usage, schema, migrations, query patterns.
- [Caching Strategy (Redis)](#5.3) — Redis caching, pub/sub invalidation, and KV storage.
- [Event System & Kafka Integration](#5.4) — KafkaStore pattern, event publishing, analytics streaming.
- [Encryption & Key Management](#5.5) — Field encryption, MerchantKeyStore, KeyManager integration.

---

This page offers an architectural overview of the persistence layer and its integration points within HyperSwitch. For in-depth technical details and usage scenarios, consult the linked child pages.

# End of Section 5

---

