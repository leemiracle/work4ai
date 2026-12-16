<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · page 1 FlexPrice Overview · fetched 2026-11-17 -->

# FlexPrice Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [cmd/server/main.go](cmd/server/main.go)
- [docs/swagger/docs.go](docs/swagger/docs.go)
- [docs/swagger/swagger-3-0.json](docs/swagger/swagger-3-0.json)
- [docs/swagger/swagger.json](docs/swagger/swagger.json)
- [docs/swagger/swagger.yaml](docs/swagger/swagger.yaml)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/api/router.go](internal/api/router.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/config.yaml](internal/config/config.yaml)
- [internal/logger/logger.go](internal/logger/logger.go)
- [internal/rest/middleware/logging.go](internal/rest/middleware/logging.go)
- [internal/rest/middleware/tracing.go](internal/rest/middleware/tracing.go)
- [internal/tracing/tracing.go](internal/tracing/tracing.go)
- [internal/tracing/tracing_test.go](internal/tracing/tracing_test.go)

</details>



FlexPrice is a subscription billing and usage-based pricing platform designed for SaaS and AI-native products [cmd/server/main.go:57-59](). The platform manages the complete lifecycle of monetization: customers, plans, subscriptions, invoices, payments, usage metering, wallets, and entitlements [cmd/server/main.go:57-59](). It supports flat-fee, per-unit, tiered, and package pricing models, commitment-based billing with overages, multi-currency support, and integrates with major payment gateways like Stripe, Razorpay, Moyasar, Nomod, and Paddle [internal/api/router.go:44-56]().

This page serves as a high-level parent overview of FlexPrice's architecture, core components, and deployment model. For granular technical specifications, refer to the child pages:
- **System Architecture and Design Principles**: See [System Architecture and Design Principles](#1.1) for details on the layered architecture, separation of concerns, `Fx` dependency injection, and polyglot persistence.
- **Getting Started and Configuration**: See [Getting Started and Configuration](#1.2) for setup guides, `config.yaml` structure, environment variables, local Docker development, and deployment requirements.

Sources: [cmd/server/main.go:57-59](), [internal/api/router.go:44-56]()

## Layered Architecture

FlexPrice implements a strict three-layer architecture pattern separating HTTP handling, business logic, and data access [AGENTS.md:17-26](). Dependencies across components are wired via Uber `Fx` [cmd/server/main.go:76-80]().

Title: Three-Layer Architecture with Component Breakdown
```mermaid
graph TB
    subgraph "API Layer [Gin]"
        Router["api.NewRouter()<br/>internal/api/router.go"]
        Handlers["Handlers struct<br/>v1.EventsHandler<br/>v1.SubscriptionHandler<br/>internal/api/router.go"]
        Middleware["middleware.RequestIDMiddleware<br/>middleware.AuthenticateMiddleware<br/>middleware.EnvAccessMiddleware"]
    end
    
    subgraph "Service Layer [Business Logic]"
        ServiceRegistry["fx.Provide(New...Service)<br/>cmd/server/main.go"]
        SubService["service.SubscriptionService"]
        BillService["service.BillingService"]
        TemporalSvc["temporalservice.TemporalService"]
    end
    
    subgraph "Repository Layer [Data Access]"
        SubRepo["repository.NewSubscriptionRepository()"]
        InvRepo["repository.NewInvoiceRepository()"]
        EventRepo["repository.NewEventRepository()"]
        MeterUsageRepo["repository.NewMeterUsageRepository()"]
    end
    
    subgraph "Data Layer [Persistence]"
        EntClient["postgres.NewEntClients()<br/>PostgreSQL (Ent ORM)"]
        ClickHouseStore["clickhouse.NewClickHouseStore()"]
        CacheService["cache.NewRedisCache()"]
    end
    
    Router --> Handlers
    Handlers --> Middleware
    Middleware --> ServiceRegistry
    ServiceRegistry --> SubService
    ServiceRegistry --> BillService
    
    SubService --> SubRepo
    BillService --> SubRepo
    SubService --> EventRepo
    SubService --> MeterUsageRepo
    
    SubRepo --> EntClient
    InvRepo --> EntClient
    EventRepo --> ClickHouseStore
    MeterUsageRepo --> ClickHouseStore
```

**Layer Responsibilities:**
- **API Layer**: HTTP request handling via Gin router, authentication and authorization middleware, request validation using struct tags, and DTO marshalling [internal/api/router.go:92-120](), [internal/api/router.go:140-169]().
- **Service Layer**: Business logic orchestration, transactional boundaries, and workflow triggers via Temporal [cmd/server/main.go:30-35]().
- **Repository Layer**: Data access abstraction using the Repository pattern over Ent (Postgres) and ClickHouse [cmd/server/main.go:140-196]().
- **Data Layer**: Physical persistence stores including PostgreSQL for relational data, ClickHouse for analytical usage events, Redis for caching, and S3 for binary objects [cmd/server/main.go:97-123]().

For deep technical details on layering, boundaries, and dependency injection, see [System Architecture and Design Principles](#1.1).

Sources: [internal/api/router.go:19-75](), [cmd/server/main.go:81-202](), [AGENTS.md:17-26]()

## Application Bootstrap and Deployment Modes

The application initializes through `Fx` provider registration in `cmd/server/main.go`, building the dependency graph sequentially from configuration to entry points [cmd/server/main.go:76-80]().

Title: Fx Dependency Graph and Initialization Order
```mermaid
graph TB
    Main["main()<br/>cmd/server/main.go"]
    
    subgraph "Phase 1: Configuration"
        Config["config.NewValidatedConfig()"]
        Logger["logger.NewLogger()"]
        Validator["validator.NewValidator()"]
    end
    
    subgraph "Phase 2: Infrastructure"
        Security["security.NewEncryptionService()"]
        PGClient["postgres.NewEntClients()"]
        CHStore["clickhouse.NewClickHouseStore()"]
    end
    
    subgraph "Phase 3: Messaging"
        KafkaProducer["kafka.NewProducer()"]
        KafkaConsumer["kafka.NewConsumer()"]
        PubSubRouter["pubsubRouter.NewRouter()"]
    end
    
    subgraph "Phase 4: Domain"
        Repos["repository.New*Repository()"]
        Services["service.New*Service()"]
    end
    
    subgraph "Phase 5: Entry Points"
        TemporalWorker["worker.NewWorker()"]
        Router["api.NewRouter()"]
    end
    
    Main --> Config
    Main --> PGClient
    Main --> Repos
    Main --> Services
    Main --> Router
```

**Deployment Modes:**
The application execution mode is controlled via the `FLEXPRICE_DEPLOYMENT_MODE` environment variable [AGENTS.md:96-102]():

| Mode | Description | Code Entrypoint / Configuration |
|------|-------------|---------------------------------|
| `api` | API server serving HTTP endpoints | `FLEXPRICE_DEPLOYMENT_MODE=api` [Makefile:124]() |
| `consumer` | Kafka consumer daemon and pub/sub routing | `FLEXPRICE_DEPLOYMENT_MODE=consumer` [Makefile:130]() |
| `local` | All-in-one monolith (API + Consumer + Worker) | `FLEXPRICE_DEPLOYMENT_MODE=local` [Makefile:136]() |
| `temporal_worker` | Dedicated Temporal workflow and activity worker | `FLEXPRICE_DEPLOYMENT_MODE=temporal_worker` [AGENTS.md:101]() |

For setup instructions, local development with Docker Compose, and environment variables, see [Getting Started and Configuration](#1.2).

Sources: [cmd/server/main.go:76-203](), [Makefile:121-137](), [AGENTS.md:96-102]()

## Technology Stack and Infrastructure

FlexPrice uses a polyglot persistence strategy to isolate transactional records from high-throughput event logs.

Title: Infrastructure and Code Entity Mapping
```mermaid
graph LR
    subgraph "Code Components"
        Ingest["v1.EventsHandler.IngestEvent"]
        WalletCreate["v1.WalletHandler.CreateWallet"]
        PDF["pdf.NewGenerator"]
        AI["v1.AIPricingHandler"]
    end

    subgraph "Infrastructure Entities"
        KAFKA["Kafka Topic: 'events'<br/>kafka.NewProducer"]
        CH["ClickHouse Store<br/>clickhouse.NewClickHouseStore"]
        PG["PostgreSQL DB<br/>postgres.NewClient"]
        S3_STORE["S3 Bucket<br/>s3.NewService"]
        GEMINI["Google Gemini API<br/>config.GeminiConfig"]
    end

    Ingest --> KAFKA
    KAFKA --> CH
    WalletCreate --> PG
    PDF --> S3_STORE
    AI --> GEMINI
```

**Core Infrastructure Components:**
- **PostgreSQL**: Transactional storage for subscriptions, invoices, and customers managed through Ent ORM [cmd/server/main.go:110-111]().
- **ClickHouse**: High-throughput storage for usage events and meter analytics queries [cmd/server/main.go:114]().
- **Kafka**: Event streaming backbone for ingestion pipelines and asynchronous task distribution [cmd/server/main.go:124-128]().
- **Temporal**: Workflow engine responsible for billing schedules, proration calculations, and invoice retries [cmd/server/main.go:31-36]().
- **Redis**: Distributed caching and locking primitives (`cache.NewRedisCache`, `cache.NewRedisLocker`) [cmd/server/main.go:104-105]().
- **S3 / Object Storage**: Storage for generated PDF invoices and bulk data exports [cmd/server/main.go:29]().

For architectural details on multi-database integration, see [System Architecture and Design Principles](#1.1).

Sources: [cmd/server/main.go:29-128]()

## Multi-Tenancy and Environment Isolation

Tenant separation is enforced across every persistence layer. Every entity carries a composite key comprising `tenant_id` and `environment_id` [AGENTS.md:35-38]().

- **Authentication & Authorization**: Handled via `AuthenticateMiddleware` and `EnvAccessMiddleware` checking bearer tokens, API keys, or portal sessions [internal/api/router.go:84]().
- **Query Isolation**: Repositories enforce tenant-level filtering on all database interactions to prevent cross-tenant data leakage [AGENTS.md:36-38]().
- **Observability**: Request tracing and metrics propagation are tied to tenant context through OpenTelemetry integration [internal/api/router.go:107-112]().

Sources: [internal/api/router.go:84](), [AGENTS.md:35-38]()

## Event-Driven Architecture

Asynchronous workflows and meter events flow through Kafka pub/sub channels.

- **Ingestion**: Raw telemetry is ingested via REST endpoints (`v1.EventsHandler`) and published to Kafka topics [cmd/server/main.go:20](), [cmd/server/main.go:124]().
- **Routing**: The `pubsubRouter.NewRouter` directs messages to specific consumers with retry policies and poison queue fallbacks [cmd/server/main.go:196]().
- **Topics**: Standard messaging channels include `events`, `events_lazy`, `events_bulk`, and `system_events` [internal/config/config.yaml:78-101]().

Sources: [cmd/server/main.go:20](), [cmd/server/main.go:124-196](), [internal/config/config.yaml:78-101]()

---

