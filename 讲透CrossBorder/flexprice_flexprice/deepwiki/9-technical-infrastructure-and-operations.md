<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · page 9 Technical Infrastructure and Operations · fetched 2026-11-17 -->

# Technical Infrastructure and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/custom/go/.gitkeep](api/custom/go/.gitkeep)
- [api/custom/go/async.go](api/custom/go/async.go)
- [api/custom/go/examples/.env.sample](api/custom/go/examples/.env.sample)
- [api/custom/go/examples/.gitignore](api/custom/go/examples/.gitignore)
- [api/custom/go/examples/go.mod](api/custom/go/examples/go.mod)
- [api/custom/go/examples/main.go](api/custom/go/examples/main.go)
- [api/custom/go/helpers.go](api/custom/go/helpers.go)
- [api/go/async.go](api/go/async.go)
- [ent/client.go](ent/client.go)
- [ent/ent.go](ent/ent.go)
- [ent/hook/hook.go](ent/hook/hook.go)
- [ent/migrate/schema.go](ent/migrate/schema.go)
- [ent/mutation.go](ent/mutation.go)
- [ent/predicate/predicate.go](ent/predicate/predicate.go)
- [ent/price.go](ent/price.go)
- [ent/price/price.go](ent/price/price.go)
- [ent/price/where.go](ent/price/where.go)
- [ent/price_create.go](ent/price_create.go)
- [ent/price_query.go](ent/price_query.go)
- [ent/price_update.go](ent/price_update.go)
- [ent/priceunit_query.go](ent/priceunit_query.go)
- [ent/runtime.go](ent/runtime.go)
- [ent/schema/price.go](ent/schema/price.go)
- [ent/tx.go](ent/tx.go)
- [internal/ee/e2eprobe/event_deck.go](internal/ee/e2eprobe/event_deck.go)
- [internal/ee/service/raw_events_reprocessing.go](internal/ee/service/raw_events_reprocessing.go)
- [internal/repository/factory.go](internal/repository/factory.go)
- [internal/types/uuid.go](internal/types/uuid.go)
- [scripts/internal/clickhouse.go](scripts/internal/clickhouse.go)
- [scripts/internal/seed_events.go](scripts/internal/seed_events.go)
- [scripts/internal/setup_dummy_billing_customer.go](scripts/internal/setup_dummy_billing_customer.go)

</details>



## Purpose and Scope

This document provides a technical overview of FlexPrice's foundational infrastructure, including application bootstrap, database design, caching, testing, multi-database persistence, and operational tooling. It explains how the system initializes via dependency injection, enforces multi-tenancy and persistence across PostgreSQL, ClickHouse, Redis, and DynamoDB, and maintains operational observability.

For detailed technical specifications, refer to the following child pages:
- [Application Bootstrap and Dependency Injection](#9.1) — Detail Fx-based application initialization, provider registration order, repository/service factories, the dependency graph, and the startServer lifecycle hook.
- [Database Schema and Ent ORM](#9.2) — Explain Ent framework usage, schema definitions, code generation, hooks/runtime, and BaseMixin/EnvironmentMixin patterns for multi-tenancy.
- [Caching Strategy and Implementation](#9.3) — Explain Redis cache usage, in-memory cache, cache key generation with tenant/environment prefixes, read-through/write-through patterns, invalidation, and TTL management.
- [Deployment Modes and Scaling](#9.4) — Detail the four deployment modes, Docker images, Helm chart in internal/ee/infrastructure/helm, KEDA autoscaling, CI/CD GitHub Actions workflows, and operational best practices.
- [Testing Patterns and Test Infrastructure](#9.5) — Explain testing approaches using inmemory stores, test fixtures and base service suites, the integration-testing-suite, E2EProbe synthetic monitoring, and security scan workflows.
- [Polyglot Persistence and Database Strategy](#9.6) — Document the multi-database architecture using PostgreSQL, ClickHouse, Redis, DynamoDB, and object storage, including storage resolver and configuration.
- [Observability, Logging, and Monitoring](#9.7) — Explain logging infrastructure, OTel tracing and metrics, error capture, distributed tracing spans, Pyroscope profiling, and operational metrics.
- [Operational Scripts and Data Management](#9.8) — Document the scripts/ directory tooling for tenant onboarding, event reprocessing/replay, plan assignment, feature/pricing import, data migration, and partition optimization.

---

## 9.1 Application Bootstrap and Dependency Injection

FlexPrice leverages [Uber Fx](https://uber-go.github.io/fx/) for modular dependency injection and lifecycle management. The application boots by evaluating validated configuration parameters, establishing secure connections to persistence stores, registering domain repositories, and mounting HTTP and event consumer handlers.

```mermaid
graph TB
    subgraph "Bootstrap & Config"
        CFG["config.NewValidatedConfig"] --> LOG["logger.NewLogger"]
    end
    
    subgraph "Infrastructure Clients"
        LOG --> PG["postgres.NewEntClients"]
        PG --> CH["clickhouse.NewClickHouseStore"]
        CH --> RD["cache.NewRedisCache"]
    end
    
    subgraph "Routing & Server"
        RD --> RT["api.NewRouter"]
    end
```
Sources: [cmd/server/main.go:77-196](), [internal/api/router.go:79-90]()

For details, see [Application Bootstrap and Dependency Injection](#9.1).

---

## 9.2 Database Schema and Ent ORM

The persistence layer relies on the [Ent](https://entgo.io/) ORM for PostgreSQL to enforce strict type safety and schema-as-code management. Multi-tenancy and environment-level data partitioning are built directly into the base schema traits through mixin patterns. The `ent/schema` directory defines the database schemas, which are then used by the Ent ORM to generate client code, mutations, and runtime logic [ent/schema/price.go:1-30](), [ent/mutation.go:1-169](), [ent/runtime.go:1-127]().

### Schema Migrations and Versioning
Schema definitions are translated into database migrations using versioned migration files in the `ent/migrate` directory. Automated hash checking and migration runners ensure synchronized schema deployments across environments [ent/migrate/schema.go:1-119](), [cmd/server/main.go:109-112]().

### Repository Pattern and Data Access
Repositories abstract raw database operations and expose clean domain interfaces. The repository factory wires database clients, transaction managers, and telemetry spans to standardize data access across entities [internal/repository/factory.go:1-196](). For example, `NewPriceRepository` and `NewSubscriptionRepository` are created using `RepositoryParams` which include the `EntClient` [internal/repository/factory.go:106-124]().

```mermaid
graph LR
    subgraph "Data Access Layer"
        RF["repository.NewPriceRepository"]
        RS["repository.NewSubscriptionRepository"]
    end
    
    subgraph "ORM & Client"
        RF --> EC["postgres.IClient"]
        RS --> EC
    end
```
Sources: [ent/schema/price.go:1-30](), [internal/repository/factory.go:71-124]()

For details, see [Database Schema and Ent ORM](#9.2).

---

## 9.3 Caching Strategy and Implementation

To minimize database load for high-frequency operations, FlexPrice uses a hybrid caching strategy supporting both local in-memory stores and distributed Redis caching [cmd/server/main.go:103-106](). Cache keys incorporate tenant and environment prefixes to prevent cross-tenant data leaks, while TTL management and read-through/write-through patterns ensure consistency.

Sources: [cmd/server/main.go:103-106](), [internal/config/config.go:111-124]()

For details, see [Caching Strategy and Implementation](#9.3).

---

## 9.4 Deployment Modes and Scaling

FlexPrice supports multiple execution modes—such as API servers, Kafka event consumers, Temporal background workers, and local monolithic modes—governed by deployment configurations [internal/config/config.go:25-75](). Scaling is achieved horizontally via containerized workloads deployed through infrastructure helm charts and KEDA autoscaling specifications.

Sources: [internal/config/config.go:25-75](), [internal/config/config.yaml:1-3]()

For details, see [Deployment Modes and Scaling](#9.4).

---

## 9.5 Testing Patterns and Test Infrastructure

Testing infrastructure comprises unit tests with in-memory stores, base service test suites, integration test suites, and synthetic monitoring via `E2EProbe`. Automated pipelines execute style checks (`loglint`), code linting, and security vulnerability scans.

Sources: [Makefile:178-191](), [cmd/server/main.go:40-41]()

For details, see [Testing Patterns and Test Infrastructure](#9.5).

---

## 9.6 Polyglot Persistence and Database Strategy

FlexPrice adopts a polyglot persistence architecture, routing workloads to specialized databases based on data access patterns and performance requirements: PostgreSQL for relational metadata, ClickHouse for high-throughput usage events, Redis for caching and locks, DynamoDB for secondary event storage, and object storage (S3/GCS) for exports and PDFs [cmd/server/main.go:107-123]().

```mermaid
graph TB
    subgraph "Application Services"
        SVC["internal/repository"]
    end
    
    subgraph "Polyglot Persistence Space"
        SVC --> PG["postgres.IClient"]
        SVC --> CH["clickhouse.ClickHouseStore"]
        SVC --> RD["cache.RedisCache"]
        SVC --> DY["dynamodb.NewClient"]
    end
```
Sources: [cmd/server/main.go:107-123](), [internal/repository/factory.go:71-115]()

For details, see [Polyglot Persistence and Database Strategy](#9.6).

---

## 9.7 Observability, Logging, and Monitoring

Observability is implemented through OpenTelemetry tracing, Prometheus metrics, structured zap logging, and Pyroscope continuous profiling [cmd/server/main.go:89-102](). HTTP requests and background workflows propagate tracing context through middleware layers to capture exceptions and span metrics [internal/api/router.go:100-121]().

Sources: [cmd/server/main.go:89-102](), [internal/api/router.go:100-121]()

For details, see [Observability, Logging, and Monitoring](#9.7).

---

## 9.8 Operational Scripts and Data Management

The `scripts/` directory contains maintenance utilities for tenant onboarding, event reprocessing and replay, plan assignments, feature/pricing imports, data migrations, and ClickHouse partition optimizations. Examples include `setup_dummy_billing_customer.go` for setting up test data and `seed_events.go` for event seeding [scripts/internal/setup_dummy_billing_customer.go](), [scripts/internal/seed_events.go]().

Sources: [Makefile:113-116](), [scripts/internal/setup_dummy_billing_customer.go](), [scripts/internal/seed_events.go]()

For details, see [Operational Scripts and Data Management](#9.8).

---

