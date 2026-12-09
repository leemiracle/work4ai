<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 4 Jawn Backend Service · fetched 2026-11-28 -->

# Jawn Backend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bifrost/lib/clients/jawnTypes/private.ts](bifrost/lib/clients/jawnTypes/private.ts)
- [bifrost/lib/clients/jawnTypes/public.ts](bifrost/lib/clients/jawnTypes/public.ts)
- [docs/swagger.json](docs/swagger.json)
- [valhalla/jawn/package.json](valhalla/jawn/package.json)
- [valhalla/jawn/src/controllers/public/experimentV2Controller.ts](valhalla/jawn/src/controllers/public/experimentV2Controller.ts)
- [valhalla/jawn/src/controllers/public/requestController.ts](valhalla/jawn/src/controllers/public/requestController.ts)
- [valhalla/jawn/src/controllers/public/sessionController.ts](valhalla/jawn/src/controllers/public/sessionController.ts)
- [valhalla/jawn/src/controllers/public/stripeController.ts](valhalla/jawn/src/controllers/public/stripeController.ts)
- [valhalla/jawn/src/index.ts](valhalla/jawn/src/index.ts)
- [valhalla/jawn/src/lib/clients/HeliconeQueueProducer.ts](valhalla/jawn/src/lib/clients/HeliconeQueueProducer.ts)
- [valhalla/jawn/src/lib/db/ClickhouseWrapper.ts](valhalla/jawn/src/lib/db/ClickhouseWrapper.ts)
- [valhalla/jawn/src/lib/handlers/LoggingHandler.ts](valhalla/jawn/src/lib/handlers/LoggingHandler.ts)
- [valhalla/jawn/src/lib/handlers/StripeLogHandler.ts](valhalla/jawn/src/lib/handlers/StripeLogHandler.ts)
- [valhalla/jawn/src/lib/producers/types.ts](valhalla/jawn/src/lib/producers/types.ts)
- [valhalla/jawn/src/lib/proxy/DBLoggable.ts](valhalla/jawn/src/lib/proxy/DBLoggable.ts)
- [valhalla/jawn/src/lib/proxy/ProxyForwarder.ts](valhalla/jawn/src/lib/proxy/ProxyForwarder.ts)
- [valhalla/jawn/src/lib/proxy/WebSocketProxyForwarder.ts](valhalla/jawn/src/lib/proxy/WebSocketProxyForwarder.ts)
- [valhalla/jawn/src/lib/stores/LogStore.ts](valhalla/jawn/src/lib/stores/LogStore.ts)
- [valhalla/jawn/src/lib/stores/ScoreStore.ts](valhalla/jawn/src/lib/stores/ScoreStore.ts)
- [valhalla/jawn/src/lib/stores/request/VersionedRequestStore.ts](valhalla/jawn/src/lib/stores/request/VersionedRequestStore.ts)
- [valhalla/jawn/src/managers/LogManager.ts](valhalla/jawn/src/managers/LogManager.ts)
- [valhalla/jawn/src/managers/SessionManager.ts](valhalla/jawn/src/managers/SessionManager.ts)
- [valhalla/jawn/src/managers/customTraceManager.ts](valhalla/jawn/src/managers/customTraceManager.ts)
- [valhalla/jawn/src/managers/score/ScoreManager.ts](valhalla/jawn/src/managers/score/ScoreManager.ts)
- [valhalla/jawn/src/managers/stripe/StripeManager.ts](valhalla/jawn/src/managers/stripe/StripeManager.ts)
- [valhalla/jawn/src/managers/traceManager.ts](valhalla/jawn/src/managers/traceManager.ts)
- [valhalla/jawn/src/tsoa-build/private/routes.ts](valhalla/jawn/src/tsoa-build/private/routes.ts)
- [valhalla/jawn/src/tsoa-build/private/swagger.json](valhalla/jawn/src/tsoa-build/private/swagger.json)
- [valhalla/jawn/src/tsoa-build/public/routes.ts](valhalla/jawn/src/tsoa-build/public/routes.ts)
- [valhalla/jawn/src/tsoa-build/public/swagger.json](valhalla/jawn/src/tsoa-build/public/swagger.json)
- [valhalla/jawn/yarn.lock](valhalla/jawn/yarn.lock)
- [web/lib/clients/jawnTypes/private.ts](web/lib/clients/jawnTypes/private.ts)
- [web/lib/clients/jawnTypes/public.ts](web/lib/clients/jawnTypes/public.ts)

</details>



The Jawn Backend Service is the core Express.js API server that handles data processing, business logic, and storage operations for the Helicone platform. It serves as the central hub for LLM request logging, analytics processing, user management, and integration with external services. This document covers the service architecture, core components, data processing pipeline, and key management systems.

For information about the Worker Proxy Service that intercepts LLM requests, see [Worker Proxy Service](#3). For details about the Web Frontend that consumes Jawn's APIs, see [Web Frontend](#5).

## Service Architecture

The Jawn service is built as a multi-layered Express.js application with TSOA-generated API routes, handler-based data processing, and multi-database storage architecture.

```mermaid
graph TB
    subgraph "Express Application"
        MainServer[index.ts<br/>Express Server]
        PublicRoutes[tsoa-build/public/routes.ts<br/>Public API Routes]
        PrivateRoutes[tsoa-build/private/routes.ts<br/>Private API Routes]
        AuthMiddleware[middleware/auth<br/>Authentication]
        RateLimit[middleware/ratelimitter<br/>Rate Limiting]
    end
    
    subgraph "Core Managers"
        LogManager[managers/LogManager.ts<br/>Log Processing Orchestrator]
        ScoreManager[managers/score/ScoreManager.ts<br/>Scoring System]
        SessionManager[managers/SessionManager.ts<br/>Session Management]
        StripeManager[managers/stripe/StripeManager.ts<br/>Billing Integration]
    end
    
    subgraph "Handler Pipeline"
        AuthHandler[handlers/AuthenticationHandler<br/>Request Authentication]
        LoggingHandler[handlers/LoggingHandler.ts<br/>Data Processing Core]
        WebhookHandler[handlers/WebhookHandler<br/>Webhook Dispatch]
        OnlineEvalHandler[handlers/OnlineEvalHandler<br/>Real-time Evaluation]
    end
    
    subgraph "Storage Layer"
        LogStore[stores/LogStore.ts<br/>PostgreSQL Operations]
        ScoreStore[stores/ScoreStore.ts<br/>Score Management]
        RequestStore[stores/request/VersionedRequestStore.ts<br/>ClickHouse Operations]
        S3Client[shared/db/s3Client<br/>S3 Operations]
    end
    
    MainServer --> PublicRoutes
    MainServer --> PrivateRoutes
    MainServer --> AuthMiddleware
    MainServer --> RateLimit
    
    PublicRoutes --> LogManager
    PrivateRoutes --> LogManager
    LogManager --> LoggingHandler
    LoggingHandler --> LogStore
    LoggingHandler --> RequestStore
    LoggingHandler --> S3Client
    
    ScoreManager --> ScoreStore
    SessionManager --> RequestStore
    StripeManager --> LogStore
```

**Sources:** [valhalla/jawn/src/index.ts:1-287](), [valhalla/jawn/src/tsoa-build/public/routes.ts:1-100](), [valhalla/jawn/src/tsoa-build/private/routes.ts:1-100](), [valhalla/jawn/src/managers/LogManager.ts:1-50]()

## Core Service Components

The Jawn service consists of several key architectural components that handle different aspects of the system.

### Express Server Setup

The main server configuration handles CORS, body parsing, middleware setup, and both HTTP and WebSocket connections.

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Main Server | `index.ts` | Express server initialization and configuration |
| CORS Configuration | `index.ts:33-91` | Cross-origin request handling for multiple environments |
| Body Parsing | `index.ts:96-111` | JSON, URL-encoded, and raw body parsing with 50MB limits |
| WebSocket Handler | `index.ts:220-266` | WebSocket upgrade handling for real-time features |

### TSOA-Generated API Layer

The service uses TSOA to automatically generate type-safe API routes and OpenAPI documentation.

```mermaid
graph LR
    subgraph "API Generation"
        Controllers[controllers/<br/>TypeScript Controllers]
        TSOABuild[tsoa-build/<br/>Generated Routes]
        SwaggerDocs[swagger.json<br/>OpenAPI Spec]
    end
    
    subgraph "Public API"
        PublicControllers[controllers/public/<br/>requestController.ts<br/>sessionController.ts<br/>stripeController.ts]
        PublicRoutes[tsoa-build/public/routes.ts<br/>Auto-generated Routes]
        PublicSwagger[tsoa-build/public/swagger.json]
    end
    
    subgraph "Private API"
        PrivateControllers[controllers/private/<br/>organizationController.ts<br/>rateLimitController.ts<br/>adminController.ts]
        PrivateRoutes[tsoa-build/private/routes.ts<br/>Auto-generated Routes]
        PrivateSwagger[tsoa-build/private/swagger.json]
    end
    
    Controllers --> TSOABuild
    TSOABuild --> SwaggerDocs
    PublicControllers --> PublicRoutes
    PrivateControllers --> PrivateRoutes
    PublicRoutes --> PublicSwagger
    PrivateRoutes --> PrivateSwagger
```

**Sources:** [valhalla/jawn/src/tsoa-build/public/routes.ts:1-100](), [valhalla/jawn/src/tsoa-build/private/routes.ts:1-100](), [valhalla/jawn/src/controllers/public/requestController.ts:1-50]()

## Data Processing Pipeline

The core data processing pipeline is orchestrated by the `LogManager` and executed through a chain of specialized handlers.

### LogManager Orchestration

The `LogManager` serves as the central orchestrator for processing incoming log messages from various sources.

```mermaid
graph TD
    subgraph "Message Sources"
        KafkaMessages[Kafka Messages<br/>KafkaMessageContents]
        DirectLogs[Direct Log Calls<br/>API Requests]
        BatchMessages[Batch Processing<br/>Multiple Messages]
    end
    
    subgraph "LogManager Processing"
        ProcessEntry[LogManager.processLogEntry<br/>Single Message Processing]
        ProcessEntries[LogManager.processLogEntries<br/>Batch Processing]
        HandlerChain[Handler Chain Execution]
        ResultHandling[Result Aggregation]
    end
    
    subgraph "Handler Chain"
        S3Reader[S3ReaderHandler<br/>Fetch Request Bodies]
        RequestBody[RequestBodyHandler<br/>Parse Request Data]
        ResponseBody[ResponseBodyHandler<br/>Parse Response Data]
        Authentication[AuthenticationHandler<br/>Validate Auth]
        Logging[LoggingHandler<br/>Core Data Processing]
        Webhooks[WebhookHandler<br/>Trigger Webhooks]
        OnlineEval[OnlineEvalHandler<br/>Real-time Evaluation]
    end
    
    KafkaMessages --> ProcessEntry
    DirectLogs --> ProcessEntry
    BatchMessages --> ProcessEntries
    
    ProcessEntry --> HandlerChain
    ProcessEntries --> HandlerChain
    
    HandlerChain --> S3Reader
    S3Reader --> RequestBody
    RequestBody --> ResponseBody
    ResponseBody --> Authentication
    Authentication --> Logging
    Logging --> Webhooks
    Webhooks --> OnlineEval
    
    OnlineEval --> ResultHandling
```

**Sources:** [valhalla/jawn/src/managers/LogManager.ts:35-80](), [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:59-87]()

### LoggingHandler Data Processing

The `LoggingHandler` is the core component responsible for mapping, sanitizing, and batching data for storage across multiple systems.

| Processing Stage | Function | Purpose |
|------------------|----------|---------|
| Request Mapping | `mapRequest()` | Maps raw request data to PostgreSQL schema |
| Response Mapping | `mapResponse()` | Maps response data including tokens and costs |
| Asset Mapping | `mapAssets()` | Processes file attachments and metadata |
| S3 Record Mapping | `mapS3Records()` | Prepares large payloads for S3 storage |
| ClickHouse Mapping | `mapRequestResponseVersionedCH()` | Maps data for analytics database |
| Data Sanitization | `sanitizeJsonEscapeSequences()` | Cleans data for safe storage |

**Sources:** [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:89-175](), [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:250-400]()

## Multi-Database Storage Architecture

Jawn implements a sophisticated multi-database strategy to optimize for different data access patterns and performance requirements.

```mermaid
graph TB
    subgraph "Storage Systems"
        PostgreSQL[(PostgreSQL<br/>HELICONE_DB<br/>Transactional Data)]
        ClickHouse[(ClickHouse<br/>clickhouseDb<br/>Analytics Data)]
        S3[(S3/MinIO<br/>s3Client<br/>Large Payloads)]
        Redis[(Redis<br/>KVCache<br/>Caching Layer)]
    end
    
    subgraph "Storage Managers"
        LogStore[LogStore.ts<br/>PostgreSQL Operations]
        RequestStore[VersionedRequestStore.ts<br/>ClickHouse Operations]
        S3Client[S3Client<br/>Object Storage]
        KVCache[KVCache<br/>Redis Operations]
    end
    
    subgraph "Data Types"
        Requests[Request Metadata<br/>User Data<br/>Organizations]
        Analytics[Request/Response Analytics<br/>Metrics<br/>Time Series Data]
        LargePayloads[Request Bodies<br/>Response Bodies<br/>Assets]
        Cache[Session Data<br/>Rate Limits<br/>Temporary Data]
    end
    
    LogStore --> PostgreSQL
    RequestStore --> ClickHouse
    S3Client --> S3
    KVCache --> Redis
    
    Requests --> PostgreSQL
    Analytics --> ClickHouse
    LargePayloads --> S3
    Cache --> Redis
```

**Sources:** [valhalla/jawn/src/lib/stores/LogStore.ts:79-150](), [valhalla/jawn/src/lib/stores/request/VersionedRequestStore.ts:1-50](), [valhalla/jawn/src/lib/shared/db/s3Client:1-50]()

### BatchPayload Structure

The `LoggingHandler` processes data into a structured `BatchPayload` that coordinates writes across all storage systems.

```mermaid
graph LR
    subgraph "BatchPayload Components"
        Requests[requests<br/>Database Request Insert]
        Responses[responses<br/>Database Response Insert]
        Assets[assets<br/>Database Asset Insert]
        Prompts[prompts<br/>PromptRecord Array]
        S3Records[s3Records<br/>S3Record Array]
        ClickHouse[requestResponseVersionedCH<br/>RequestResponseRMT Array]
        CacheMetrics[cacheMetricCH<br/>CacheMetricSMT Array]
        Scores[scores<br/>Score Data]
        Experiments[experimentCellValues<br/>Experiment Data]
    end
    
    subgraph "Storage Destinations"
        PostgreSQLDest[(PostgreSQL)]
        ClickHouseDest[(ClickHouse)]
        S3Dest[(S3)]
    end
    
    Requests --> PostgreSQLDest
    Responses --> PostgreSQLDest
    Assets --> PostgreSQLDest
    Prompts --> PostgreSQLDest
    
    ClickHouse --> ClickHouseDest
    CacheMetrics --> ClickHouseDest
    
    S3Records --> S3Dest
```

**Sources:** [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:35-51](), [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:74-86]()

## Message Processing System

Jawn supports both Kafka and SQS for asynchronous message processing, with configurable worker counts for different queue types.

### Queue Configuration

| Queue Type | Environment Variable | Purpose |
|------------|---------------------|---------|
| Normal Queue | `NORMAL_WORKER_COUNT` | Standard log processing |
| DLQ Queue | `DLQ_WORKER_COUNT` | Failed message retry |
| Scores Queue | `SCORES_WORKER_COUNT` | Score processing |
| Scores DLQ | `SCORES_WORKER_COUNT` | Score processing failures |

```mermaid
graph TD
    subgraph "Message Producers"
        WorkerProxy[Worker Proxy<br/>LLM Request Logs]
        APIEndpoints[API Endpoints<br/>Direct Submissions]
        Webhooks[External Webhooks<br/>Third-party Data]
    end
    
    subgraph "Queue Systems"
        Kafka[Kafka Queues<br/>Primary Message Bus]
        SQS[SQS Queues<br/>AWS Fallback]
    end
    
    subgraph "Consumer Workers"
        NormalWorkers[Normal Workers<br/>NORMAL_WORKER_COUNT]
        DLQWorkers[DLQ Workers<br/>DLQ_WORKER_COUNT]
        ScoreWorkers[Score Workers<br/>SCORES_WORKER_COUNT]
    end
    
    subgraph "Processing"
        LogManager[LogManager<br/>Message Processing]
        ScoreManager[ScoreManager<br/>Score Processing]
    end
    
    WorkerProxy --> Kafka
    APIEndpoints --> Kafka
    Webhooks --> Kafka
    
    Kafka --> SQS
    
    SQS --> NormalWorkers
    SQS --> DLQWorkers
    SQS --> ScoreWorkers
    
    NormalWorkers --> LogManager
    DLQWorkers --> LogManager
    ScoreWorkers --> ScoreManager
```

**Sources:** [valhalla/jawn/src/index.ts:113-132](), [valhalla/jawn/src/lib/clients/kafkaConsumers/constant.ts:1-20](), [valhalla/jawn/src/managers/LogManager.ts:35-80]()

## Key Management Systems

### Score Management

The `ScoreManager` handles real-time and batch scoring operations for LLM requests and responses.

| Component | File | Purpose |
|-----------|------|---------|
| ScoreManager | `managers/score/ScoreManager.ts` | Orchestrates scoring operations |
| ScoreStore | `stores/ScoreStore.ts` | Database operations for scores |
| Score Types | Score, BatchScores interfaces | Type definitions for scoring |

### Session Management  

The `SessionManager` provides analytics and metrics for conversation sessions and user interactions.

| Method | Purpose |
|--------|---------|
| `getSessionsTable()` | Retrieves paginated session data |
| `getSessionNames()` | Lists available session names |
| `getSessionMetrics()` | Calculates session-level metrics |
| `updateSessionTag()` | Updates session metadata |

**Sources:** [valhalla/jawn/src/managers/SessionManager.ts:1-50](), [valhalla/jawn/src/managers/score/ScoreManager.ts:1-50](), [valhalla/jawn/src/lib/stores/ScoreStore.ts:32-50]()

### Stripe Integration

The `StripeManager` handles subscription management, billing, and usage tracking integration with Stripe.

```mermaid
graph LR
    subgraph "Stripe Operations"
        SubscriptionMgmt[Subscription Management<br/>UpgradeToPro<br/>UpgradeToTeamBundle]
        BillingOps[Billing Operations<br/>ManageSubscription<br/>CancelSubscription]
        UsageTracking[Usage Tracking<br/>GetFreeUsage<br/>GetCostForPrompts]
        Webhooks[Stripe Webhooks<br/>HandleStripeWebhook]
    end
    
    subgraph "Data Sources"
        ClickHouseUsage[ClickHouse<br/>Usage Analytics]
        PostgreSQLOrgs[PostgreSQL<br/>Organization Data]
        StripeAPI[Stripe API<br/>External Service]
    end
    
    SubscriptionMgmt --> StripeAPI
    BillingOps --> StripeAPI
    UsageTracking --> ClickHouseUsage
    UsageTracking --> PostgreSQLOrgs
    Webhooks --> PostgreSQLOrgs
```

**Sources:** [valhalla/jawn/src/managers/stripe/StripeManager.ts:1-100](), [valhalla/jawn/src/controllers/public/stripeController.ts:1-50]()

## Authentication and Security

The service implements multiple authentication mechanisms and security layers.

### Authentication Flow

| Middleware | File | Purpose |
|------------|------|---------|
| `authMiddleware` | `middleware/auth` | Primary authentication validation |
| `rateLimiter` | `middleware/ratelimitter` | Request rate limiting |
| `expressAuthentication` | `authentication.ts` | TSOA security integration |

### Rate Limiting

The rate limiting system provides configurable request throttling with Redis-backed storage.

```mermaid
graph TD
    subgraph "Rate Limiting"
        Middleware[Rate Limit Middleware<br/>IS_RATE_LIMIT_ENABLED]
        RedisStore[Redis Store<br/>rate-limit-redis]
        Configuration[Rate Limit Config<br/>Rules & Quotas]
    end
    
    subgraph "Request Flow"
        IncomingRequest[Incoming API Request]
        AuthCheck[Authentication Check]
        RateCheck[Rate Limit Check]
        RouteHandler[TSOA Route Handler]
    end
    
    IncomingRequest --> AuthCheck
    AuthCheck --> RateCheck
    RateCheck --> Middleware
    Middleware --> RedisStore
    RedisStore --> Configuration
    RateCheck --> RouteHandler
```

**Sources:** [valhalla/jawn/src/middleware/auth:1-50](), [valhalla/jawn/src/middleware/ratelimitter:1-50](), [valhalla/jawn/src/index.ts:177-182]()

---

