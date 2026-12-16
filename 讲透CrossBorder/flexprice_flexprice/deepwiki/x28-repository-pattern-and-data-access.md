<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Repository Pattern and Data Access · fetched 2026-11-17 -->

# Repository Pattern and Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/dto/subscription_line_item.go](internal/api/dto/subscription_line_item.go)
- [internal/api/dto/subscription_line_item_test.go](internal/api/dto/subscription_line_item_test.go)
- [internal/clickhouse/clickhouse.go](internal/clickhouse/clickhouse.go)
- [internal/domain/entitlement/repository.go](internal/domain/entitlement/repository.go)
- [internal/domain/feature/repository.go](internal/domain/feature/repository.go)
- [internal/domain/subscription/line_item.go](internal/domain/subscription/line_item.go)
- [internal/domain/subscription/line_item_repository.go](internal/domain/subscription/line_item_repository.go)
- [internal/domain/subscription/repository.go](internal/domain/subscription/repository.go)
- [internal/dsl/dsl.go](internal/dsl/dsl.go)
- [internal/ee/service/customer_test.go](internal/ee/service/customer_test.go)
- [internal/ee/service/subscription_plan_swap_test.go](internal/ee/service/subscription_plan_swap_test.go)
- [internal/postgres/client.go](internal/postgres/client.go)
- [internal/postgres/locks.go](internal/postgres/locks.go)
- [internal/repository/ent/customer.go](internal/repository/ent/customer.go)
- [internal/repository/ent/entitlement.go](internal/repository/ent/entitlement.go)
- [internal/repository/ent/feature.go](internal/repository/ent/feature.go)
- [internal/repository/ent/meter.go](internal/repository/ent/meter.go)
- [internal/repository/ent/plan.go](internal/repository/ent/plan.go)
- [internal/repository/ent/secret.go](internal/repository/ent/secret.go)
- [internal/repository/ent/subscription.go](internal/repository/ent/subscription.go)
- [internal/repository/ent/subscription_line_item.go](internal/repository/ent/subscription_line_item.go)
- [internal/testutil/inmemory_customer_store.go](internal/testutil/inmemory_customer_store.go)
- [internal/testutil/inmemory_entitlement_store.go](internal/testutil/inmemory_entitlement_store.go)
- [internal/testutil/inmemory_feature_store.go](internal/testutil/inmemory_feature_store.go)
- [internal/testutil/inmemory_subscription_line_item_store.go](internal/testutil/inmemory_subscription_line_item_store.go)
- [internal/testutil/inmemory_subscription_store.go](internal/testutil/inmemory_subscription_store.go)
- [internal/testutil/mock_postgres_client.go](internal/testutil/mock_postgres_client.go)
- [internal/types/commitment.go](internal/types/commitment.go)
- [internal/types/commitment_test.go](internal/types/commitment_test.go)
- [internal/types/customer.go](internal/types/customer.go)
- [internal/types/customer_test.go](internal/types/customer_test.go)
- [internal/types/feature.go](internal/types/feature.go)
- [internal/types/search_filter.go](internal/types/search_filter.go)
- [internal/types/subscription_line_item_filter.go](internal/types/subscription_line_item_filter.go)

</details>



This document describes the repository pattern implementation and data access layer in FlexPrice. It covers how the codebase separates data access logic from business logic, manages database transactions and advisory locks via `postgres.IClient` [internal/postgres/client.go:20-57](), implements query options for filtering/pagination, and provides observability through automated tracing spans.

---

## Architecture Overview

FlexPrice implements the repository pattern with a dual-database architecture: Ent ORM for transactional data in PostgreSQL and native ClickHouse clients for analytical data. This separation provides:

1.  **Domain-Driven Interfaces**: Repository interfaces are defined in `internal/domain/*` packages (e.g., `customer.Repository` [internal/domain/customer/repository.go](), `feature.Repository` [internal/domain/feature/repository.go](), `subscription.Repository` [internal/domain/subscription/repository.go]()) to ensure the domain layer remains independent of infrastructure concerns.
2.  **Dual Repository Types**:
    *   **Ent repositories** in `internal/repository/ent/` for transactional operations (e.g., `customerRepository` [internal/repository/ent/customer.go:22-36](), `featureRepository` [internal/repository/ent/feature.go:19-25](), `planRepository` [internal/repository/ent/plan.go:19-24](), `subscriptionRepository` [internal/repository/ent/subscription.go:26-40](), `subscriptionLineItemRepository` [internal/repository/ent/subscription_line_item.go:23-35](), `entitlementRepository` [internal/repository/ent/entitlement.go:24-40](), `meterRepository` [internal/repository/ent/meter.go:23-37]()).
    *   **ClickHouse repositories** for analytical queries like events and feature usage [internal/clickhouse/clickhouse.go:14-17]().
3.  **Service-Repository Separation**: Services orchestrate business logic using repository interfaces, injected via Fx [internal/postgres/client.go:68-76]().
4.  **Transaction Coordination**: ACID transactions are managed via `postgres.Client.WithTx`, ensuring consistency across complex mutations.
5.  **Caching Layer**: Multi-level caching (L1 In-Memory, L2 Redis) for frequently-accessed entities [internal/repository/ent/customer.go:26](); [internal/repository/ent/feature.go:23-24](); [internal/repository/ent/subscription.go:38]().

### Repository and Storage Mapping

Title: "Repository and Storage Mapping"
```mermaid
graph TB
    subgraph "Domain Layer"
        CustomerRepo["customer.Repository"]
        FeatureRepo["feature.Repository"]
        SubscriptionRepo["subscription.Repository"]
        SubscriptionLineItemRepo["subscription.LineItemRepository"]
        EntitlementRepo["entitlement.Repository"]
        MeterRepo["meter.Repository"]
    end
    
    subgraph "Infrastructure Layer - Ent Repositories"
        CustomerRepoImpl["customerRepository [internal/repository/ent/customer.go]"]
        FeatureRepoImpl["featureRepository [internal/repository/ent/feature.go]"]
        SubscriptionRepoImpl["subscriptionRepository [internal/repository/ent/subscription.go]"]
        SubscriptionLineItemRepoImpl["subscriptionLineItemRepository [internal/repository/ent/subscription_line_item.go]"]
        EntitlementRepoImpl["entitlementRepository [internal/repository/ent/entitlement.go]"]
        MeterRepoImpl["meterRepository [internal/repository/ent/meter.go]"]
    end
    
    subgraph "Database Client Abstractions"
        PostgresClient["postgres.IClient [internal/postgres/client.go]"]
        ClickHouseStore["clickhouse.ClickHouseStore [internal/clickhouse/clickhouse.go]"]
    end
    
    subgraph "Storage Backends"
        PostgresDB[(PostgreSQL)]
        ClickHouseDB[(ClickHouse)]
        RedisCache[(Redis Cache)]
        InMemoryCache[(In-Memory Cache)]
    end
    
    CustomerRepo -.implements.-> CustomerRepoImpl
    FeatureRepo -.implements.-> FeatureRepoImpl
    SubscriptionRepo -.implements.-> SubscriptionRepoImpl
    SubscriptionLineItemRepo -.implements.-> SubscriptionLineItemRepoImpl
    EntitlementRepo -.implements.-> EntitlementRepoImpl
    MeterRepo -.implements.-> MeterRepoImpl
    
    CustomerRepoImpl --> PostgresClient
    FeatureRepoImpl --> PostgresClient
    SubscriptionRepoImpl --> PostgresClient
    SubscriptionLineItemRepoImpl --> PostgresClient
    EntitlementRepoImpl --> PostgresClient
    MeterRepoImpl --> PostgresClient
    
    CustomerRepoImpl --> RedisCache
    FeatureRepoImpl --> RedisCache
    FeatureRepoImpl --> InMemoryCache
    SubscriptionRepoImpl --> RedisCache
    EntitlementRepoImpl --> RedisCache
    EntitlementRepoImpl --> InMemoryCache
    MeterRepoImpl --> InMemoryCache
```

**Sources:**
* [internal/repository/ent/customer.go:22-36]()
* [internal/repository/ent/feature.go:19-35]()
* [internal/repository/ent/plan.go:19-24]()
* [internal/repository/ent/subscription.go:26-40]()
* [internal/repository/ent/subscription_line_item.go:23-35]()
* [internal/repository/ent/entitlement.go:24-40]()
* [internal/repository/ent/meter.go:23-37]()
* [internal/postgres/client.go:20-76]()
* [internal/clickhouse/clickhouse.go:14-30]()

---

## Repository Implementation Details

Each repository implementation wraps `postgres.IClient` and optional caching components.

### Repository Class Structure and Dependencies

Title: "Repository Class Structure"
```mermaid
classDiagram
    class IClient {
        <<interface>>
        +WithTx(ctx, fn) error
        +TxFromContext(ctx) *ent.Tx
        +Writer(ctx) *ent.Client
        +Reader(ctx) *ent.Client
        +LockWithWait(ctx, req) error
    }

    class customerRepository {
        -client postgres.IClient
        -log logger.Logger
        -queryOpts CustomerQueryOptions
        -redisCache cache.RedisCache
        +Create(ctx, c) error
        +Get(ctx, id) Customer
        +List(ctx, filter) Customer[]
    }

    class featureRepository {
        -client postgres.IClient
        -log logger.Logger
        -queryOpts FeatureQueryOptions
        -cache cache.InMemoryCache
        -redisCache cache.RedisCache
        +Create(ctx, f) error
        +Get(ctx, id) Feature
        +List(ctx, filter) Feature[]
    }

    class subscriptionRepository {
        -client postgres.IClient
        -logger logger.Logger
        -queryOpts SubscriptionQueryOptions
        -redisCache cache.RedisCache
        +Create(ctx, sub) error
        +Get(ctx, id) Subscription
        +GetForUpdate(ctx, id) Subscription
        +List(ctx, filter) Subscription[]
    }

    class subscriptionLineItemRepository {
        -client postgres.IClient
        -log logger.Logger
        -queryOpts SubscriptionLineItemQueryOptions
        +Create(ctx, item) error
        +Get(ctx, id) SubscriptionLineItem
        +List(ctx, filter) SubscriptionLineItem[]
    }

    class entitlementRepository {
        -client postgres.IClient
        -log logger.Logger
        -queryOpts EntitlementQueryOptions
        -cache cache.InMemoryCache
        -redisCache cache.RedisCache
        +Create(ctx, e) Entitlement
        +Get(ctx, id) Entitlement
        +List(ctx, filter) Entitlement[]
    }

    class meterRepository {
        -client postgres.IClient
        -logger logger.Logger
        -queryOpts MeterQueryOptions
        -cache cache.InMemoryCache
        +CreateMeter(ctx, m) error
        +GetMeter(ctx, id) Meter
        +List(ctx, filter) Meter[]
        +GetMatchingMetersByEventName(ctx, eventName) Meter[]
    }

    customerRepository --> IClient : uses
    featureRepository --> IClient : uses
    subscriptionRepository --> IClient : uses
    subscriptionLineItemRepository --> IClient : uses
    entitlementRepository --> IClient : uses
    meterRepository --> IClient : uses
```

**Key Design Principles:**
1.  **Read/Write Routing**: `postgres.IClient` provides `Reader(ctx)` and `Writer(ctx)` methods to route queries to appropriate database instances [internal/postgres/client.go:21-48]().
2.  **Context Propagation**: Methods accept `context.Context` for tracing, transaction propagation, and multi-tenant scoping [internal/repository/ent/customer.go:38](); [internal/repository/ent/feature.go:37](); [internal/repository/ent/subscription.go:42](); [internal/repository/ent/subscription_line_item.go:54](); [internal/repository/ent/entitlement.go:50](); [internal/repository/ent/meter.go:39]().
3.  **Environment Isolation**: Repositories automatically populate environment IDs using `types.GetEnvironmentID(ctx)` if not explicitly provided [internal/repository/ent/customer.go:55-57](); [internal/repository/ent/feature.go:55-58](); [internal/repository/ent/subscription.go:54-56](); [internal/repository/ent/subscription_line_item.go:74-76](); [internal/repository/ent/entitlement.go:63-65](); [internal/repository/ent/meter.go:52-54]().

**Sources:**
* [internal/postgres/client.go:20-57]()
* [internal/repository/ent/customer.go:22-57]()
* [internal/repository/ent/feature.go:19-58]()
* [internal/repository/ent/subscription.go:26-56]()
* [internal/repository/ent/subscription_line_item.go:23-76]()
* [internal/repository/ent/entitlement.go:24-65]()
* [internal/repository/ent/meter.go:23-54]()

---

## Query Options System (Filtering, Pagination, Sorting, DSL)

FlexPrice standardizes filtering and query construction across repositories via dedicated filter types (e.g., `types.CustomerFilter` [internal/types/customer.go:11-22](), `types.FeatureFilter` [internal/types/feature.go:55-69](), `types.SubscriptionFilter` [internal/types/subscription_line_item_filter.go:11-22](), `types.EntitlementFilter` [internal/domain/entitlement/repository.go](), `types.MeterFilter` [internal/domain/meter/repository.go]()).

1.  **Base Filters**: Tenant and environment identifiers are automatically injected into the base query predicates.
2.  **Pagination and Sorting**: `QueryFilter` encapsulates `limit`, `offset`, `sort`, and `order` parameters [internal/types/search_filter.go:141-168]().
3.  **Complex Filtering**: `FilterCondition` objects allow dynamic filtering operators (`eq`, `contains`, `gt`, `lt`, `in`, `before`, `after`) across entity properties [internal/types/search_filter.go:29-54]() and validate inputs against data types [internal/types/search_filter.go:63-129]().
4.  **Entity-Specific Query Options**: `applyEntityQueryOptions` maps higher-level filter structs into Ent predicate functions specific to each domain [internal/repository/ent/customer.go:223](); [internal/repository/ent/feature.go:183](); [internal/repository/ent/subscription.go:299](); [internal/repository/ent/subscription_line_item.go:300](); [internal/repository/ent/entitlement.go:193](); [internal/repository/ent/meter.go:205]().

**Sources:**
* [internal/types/customer.go:11-64]()
* [internal/types/feature.go:55-125]()
* [internal/types/search_filter.go:29-168]()
* [internal/types/subscription_line_item_filter.go:11-22]()
* [internal/repository/ent/customer.go:222-224]()
* [internal/repository/ent/feature.go:183-190]()
* [internal/repository/ent/subscription.go:299]()
* [internal/repository/ent/subscription_line_item.go:300]()
* [internal/repository/ent/entitlement.go:193]()
* [internal/repository/ent/meter.go:205]()

---

## Transaction Management via WithTx and Advisory Locks

Transactions and concurrency control are handled uniformly through `postgres.IClient` [internal/postgres/client.go:20-57]().

1.  **Transaction Execution**: `WithTx` wraps functions in an ACID transaction block, binding the transactional client to the context so downstream repository writes use the active transaction [internal/postgres/client.go:23]().
2.  **Advisory Locks**: `LockWithWait` acquires a transactional advisory lock (typically keyed by entity ID) with a default timeout, preventing race conditions during concurrent updates like wallet adjustments or subscription changes [internal/postgres/client.go:50-53](). For example, `subscriptionRepository.GetForUpdate` explicitly uses a `FOR UPDATE` clause to row-lock a subscription [internal/repository/ent/subscription.go:168-169]().

**Sources:**
* [internal/postgres/client.go:20-57]()
* [internal/repository/ent/subscription.go:168-169]()
* [internal/postgres/locks.go]()

---

## Observability Spans

All repository operations are instrumented with OpenTelemetry tracing spans to monitor database performance and diagnose errors.

1.  **Span Creation**: `StartRepositorySpan` initiates a tracing span tagged with domain context and identifiers [internal/repository/ent/customer.go:48-51](); [internal/repository/ent/feature.go:48-52](); [internal/repository/ent/subscription.go:46-50](); [internal/repository/ent/subscription_line_item.go:59-63](); [internal/repository/ent/entitlement.go:54-60](); [internal/repository/ent/meter.go:45-48]().
2.  **Error and Success Tracking**: `SetSpanError` records failures [internal/repository/ent/customer.go:84]() while `SetSpanSuccess` marks successful completions [internal/repository/ent/customer.go:112]().

**Sources:**
* [internal/repository/ent/customer.go:47-52, 84, 112]()
* [internal/repository/ent/feature.go:47-53, 97, 112]()
* [internal/repository/ent/subscription.go:46-50, 105, 111]()
* [internal/repository/ent/subscription_line_item.go:59-63, 131, 151]()
* [internal/repository/ent/entitlement.go:54-60, 100, 121]()
* [internal/repository/ent/meter.go:45-48, 73, 84]()

---

## Test Infrastructure and In-Memory Stores

For rapid unit testing, FlexPrice provides in-memory repository implementations that replicate database semantics without external dependencies.

*   **InMemoryCustomerStore**: Implements `customer.Repository` using generic map stores combined with custom filtering and deep-copy utilities (`copyCustomer`) [internal/testutil/inmemory_customer_store.go:13-66]().
*   **InMemorySubscriptionStore**: Implements `subscription.Repository` and manages associated `SubscriptionLineItem` and `SubscriptionPause` entities in memory [internal/testutil/inmemory_subscription_store.go:14-29](). It includes `GetForUpdate` which, in the in-memory context, behaves like a regular `Get` as there are no actual row locks [internal/testutil/inmemory_subscription_store.go:217-218]().
*   **InMemorySubscriptionLineItemStore**: Implements `subscription.LineItemRepository` for managing subscription line items in memory [internal/testutil/inmemory_subscription_line_item_store.go]().
*   **InMemoryEntitlementStore**: Implements `entitlement.Repository` for in-memory entitlement management [internal/testutil/inmemory_entitlement_store.go]().
*   **InMemoryFeatureStore**: Implements `feature.Repository` for in-memory feature management [internal/testutil/inmemory_feature_store.go]().
*   **Filtering and Sorting Logic**: In-memory stores evaluate filter criteria such as metadata matching, email case-insensitivity, and time ranges to mirror SQL query behavior [internal/testutil/inmemory_customer_store.go:133-213](); [internal/testutil/inmemory_subscription_store.go:33-130]().

**Sources:**
* [internal/testutil/inmemory_customer_store.go:13-213]()
* [internal/testutil/inmemory_subscription_store.go:14-218]()
* [internal/testutil/inmemory_subscription_line_item_store.go]()
* [internal/testutil/inmemory_entitlement_store.go]()
* [internal/testutil/inmemory_feature_store.go]()

---

