<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 2 Architecture · fetched 2026-11-28 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helicone-cron/src/db/database.types.ts](helicone-cron/src/db/database.types.ts)
- [supabase/migrations/20240228041146_experiments.sql](supabase/migrations/20240228041146_experiments.sql)
- [supabase/migrations/20240412000037_legacy-prompt-removal.sql](supabase/migrations/20240412000037_legacy-prompt-removal.sql)
- [supabase/migrations/20240412000067_prompts-experiments.sql](supabase/migrations/20240412000067_prompts-experiments.sql)
- [valhalla/jawn/package.json](valhalla/jawn/package.json)
- [valhalla/jawn/src/controllers/private/logController.ts](valhalla/jawn/src/controllers/private/logController.ts)
- [valhalla/jawn/src/controllers/public/stripeController.ts](valhalla/jawn/src/controllers/public/stripeController.ts)
- [valhalla/jawn/src/index.ts](valhalla/jawn/src/index.ts)
- [valhalla/jawn/src/lib/clients/HeliconeQueueProducer.ts](valhalla/jawn/src/lib/clients/HeliconeQueueProducer.ts)
- [valhalla/jawn/src/lib/db/ClickhouseWrapper.ts](valhalla/jawn/src/lib/db/ClickhouseWrapper.ts)
- [valhalla/jawn/src/lib/db/database.types.ts](valhalla/jawn/src/lib/db/database.types.ts)
- [valhalla/jawn/src/lib/handlers/HandlerContext.ts](valhalla/jawn/src/lib/handlers/HandlerContext.ts)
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
- [valhalla/jawn/src/managers/customTraceManager.ts](valhalla/jawn/src/managers/customTraceManager.ts)
- [valhalla/jawn/src/managers/score/ScoreManager.ts](valhalla/jawn/src/managers/score/ScoreManager.ts)
- [valhalla/jawn/src/managers/stripe/StripeManager.ts](valhalla/jawn/src/managers/stripe/StripeManager.ts)
- [valhalla/jawn/src/managers/traceManager.ts](valhalla/jawn/src/managers/traceManager.ts)
- [valhalla/jawn/yarn.lock](valhalla/jawn/yarn.lock)
- [web/components/shared/authHeader.tsx](web/components/shared/authHeader.tsx)
- [web/components/shared/themed/themedDropdown.tsx](web/components/shared/themed/themedDropdown.tsx)
- [web/components/shared/themed/themedNumberDropdown.tsx](web/components/shared/themed/themedNumberDropdown.tsx)
- [web/components/shared/themed/themedTextDropDown.tsx](web/components/shared/themed/themedTextDropDown.tsx)
- [web/components/templates/dashboard/dashboardPage.tsx](web/components/templates/dashboard/dashboardPage.tsx)
- [web/components/templates/dashboard/saveFilterButton.tsx](web/components/templates/dashboard/saveFilterButton.tsx)
- [web/components/templates/dashboard/useDashboardPage.tsx](web/components/templates/dashboard/useDashboardPage.tsx)
- [web/components/templates/users/usersPage.tsx](web/components/templates/users/usersPage.tsx)
- [web/pages/_document.tsx](web/pages/_document.tsx)
- [web/pages/requests.tsx](web/pages/requests.tsx)
- [web/public/sitemap-0.xml](web/public/sitemap-0.xml)
- [web/services/hooks/organization_layout.ts](web/services/hooks/organization_layout.ts)
- [web/services/hooks/requests.tsx](web/services/hooks/requests.tsx)
- [worker/src/index.ts](worker/src/index.ts)
- [worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts](worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts)
- [worker/src/lib/clients/PosthogClient.ts](worker/src/lib/clients/PosthogClient.ts)
- [worker/src/lib/clients/S3Client.ts](worker/src/lib/clients/S3Client.ts)
- [worker/src/lib/db/RequestResponseStore.ts](worker/src/lib/db/RequestResponseStore.ts)
- [worker/src/lib/dbLogger/DBLoggable.ts](worker/src/lib/dbLogger/DBLoggable.ts)
- [worker/src/lib/managers/AsyncLogManager.ts](worker/src/lib/managers/AsyncLogManager.ts)
- [worker/src/lib/managers/RequestResponseManager.ts](worker/src/lib/managers/RequestResponseManager.ts)
- [worker/src/lib/models/HeliconeHeaders.ts](worker/src/lib/models/HeliconeHeaders.ts)
- [worker/src/lib/models/HeliconeProxyRequest.ts](worker/src/lib/models/HeliconeProxyRequest.ts)
- [worker/src/lib/util/cache/cacheFunctions.ts](worker/src/lib/util/cache/cacheFunctions.ts)
- [worker/src/lib/util/constants.ts](worker/src/lib/util/constants.ts)
- [worker/src/lib/util/helpers.ts](worker/src/lib/util/helpers.ts)
- [worker/supabase/database.types.ts](worker/supabase/database.types.ts)
- [worker/wrangler.toml](worker/wrangler.toml)

</details>



This document explains the overall system architecture of Helicone, an open-source LLM observability platform. It covers the three-tier design, component interactions, data flow patterns, and storage strategy. For specific implementation details of individual services, see [System Components](#2.1). For API design patterns, see [API Design](#2.3).

## System Overview

Helicone follows a three-tier architecture designed to provide transparent LLM request proxying with comprehensive observability features. The system intercepts LLM API calls, logs request/response data, and provides analytics through a web dashboard.

### Core Architecture

```mermaid
graph TB
    subgraph "Proxy Layer"
        Worker["Worker Proxy<br/>@cloudflare/workers<br/>worker/src/index.ts"]
        WorkerRoutes["buildRouter()<br/>worker/src/routers/routerFactory.ts"]
    end
    
    subgraph "Backend Layer"
        Jawn["Jawn API Server<br/>Express.js<br/>valhalla/jawn/src/index.ts"]
        LogManager["LogManager<br/>valhalla/jawn/src/managers/LogManager.ts"]
        HandlerChain["Handler Chain<br/>AuthenticationHandler → LoggingHandler"]
    end
    
    subgraph "Frontend Layer"
        Web["Web Dashboard<br/>Next.js<br/>web/components/templates/dashboard"]
        TSOA["TSOA Routes<br/>registerPublicTSOARoutes()"]
    end
    
    subgraph "Storage Layer"
        PG[("PostgreSQL<br/>Transactional Data")]
        CH[("ClickHouse<br/>Analytics Data")]
        S3[("S3/MinIO<br/>Request Bodies")]
        KV[("Cloudflare KV<br/>Cache & Rate Limits")]
    end
    
    subgraph "Message Queue"
        Kafka[("Kafka/SQS<br/>request-response-logs-prod")]
    end
    
    Worker --> Jawn
    Worker --> KV
    WorkerRoutes --> Worker
    
    Jawn --> LogManager
    LogManager --> HandlerChain
    HandlerChain --> PG
    HandlerChain --> CH
    HandlerChain --> S3
    
    Web --> TSOA
    TSOA --> Jawn
    
    Worker --> Kafka
    Kafka --> LogManager
```

**Sources:** [worker/src/index.ts:415-443](), [valhalla/jawn/src/index.ts:215-217](), [valhalla/jawn/src/managers/LogManager.ts:35-91]()

### Request Processing Flow

The system processes LLM requests through a sophisticated pipeline that ensures minimal latency impact while capturing comprehensive observability data.

```mermaid
sequenceDiagram
    participant User as "LLM Application"
    participant Worker as "Worker Proxy<br/>ProxyForwarder"
    participant Provider as "LLM Provider<br/>(OpenAI, Anthropic, etc)"
    participant Producer as "HeliconeProducer<br/>Kafka/SQS"
    participant LogManager as "LogManager<br/>processLogEntries()"
    participant Handlers as "Handler Chain<br/>AuthenticationHandler → LoggingHandler"
    participant Storage as "Storage Layer<br/>PG + CH + S3"
    
    User->>Worker: "LLM API Request"
    Worker->>Worker: "modifyEnvBasedOnPath()<br/>Rate Limiting & Caching"
    Worker->>Provider: "Forward Request"
    Provider->>Worker: "LLM Response"
    Worker->>User: "Return Response"
    
    par Async Logging Pipeline
        Worker->>Producer: "sendMessage()<br/>KafkaMessageContents"
        Producer->>LogManager: "Consume from Topic"
        LogManager->>Handlers: "processLogEntries()"
        Handlers->>Storage: "BatchPayload"
    end
```

**Sources:** [worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts:36-41](), [valhalla/jawn/src/managers/LogManager.ts:47-94](), [worker/src/index.ts:126-153]()

## Component Responsibilities

### Worker Proxy Service

The Worker service handles real-time request processing with minimal latency overhead.

| Component | Responsibility | Key Files |
|-----------|---------------|-----------|
| `ProxyForwarder` | Request routing and response handling | [worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts]() |
| `DBLoggable` | Request/response data preparation | [worker/src/lib/dbLogger/DBLoggable.ts:225-238]() |
| `HeliconeProducer` | Message queue publishing | [worker/src/lib/clients/producers/HeliconeProducer.ts]() |
| `CacheSettings` | Response caching logic | [worker/src/lib/util/cache/cacheSettings.ts]() |

### Jawn Backend Service

The Jawn service processes logged data through a handler chain pattern for extensibility and separation of concerns.

```mermaid
graph LR
    LogManager["LogManager.processLogEntries()"]
    Auth["AuthenticationHandler"]
    RateLimit["RateLimitHandler"] 
    S3Reader["S3ReaderHandler"]
    RequestBody["RequestBodyHandler"]
    ResponseBody["ResponseBodyHandler"]
    Prompt["PromptHandler"]
    OnlineEval["OnlineEvalHandler"]
    Logging["LoggingHandler"]
    PostHog["PostHogHandler"]
    Webhook["WebhookHandler"]
    
    LogManager --> Auth
    Auth --> RateLimit
    RateLimit --> S3Reader
    S3Reader --> RequestBody
    RequestBody --> ResponseBody
    ResponseBody --> Prompt
    Prompt --> OnlineEval
    OnlineEval --> Logging
    Logging --> PostHog
    PostHog --> Webhook
```

**Sources:** [valhalla/jawn/src/managers/LogManager.ts:79-91](), [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:59-87]()

### Web Frontend Service

The Web service provides the user interface for observability and management features.

| Component | Responsibility | Key Files |
|-----------|---------------|-----------|
| `DashboardPage` | Main analytics interface | [web/components/templates/dashboard/dashboardPage.tsx:64-795]() |
| `RequestsPage` | Request log viewing | [web/components/templates/requests/RequestsPage.tsx]() |
| `TSOA Routes` | Type-safe API routing | [valhalla/jawn/src/index.ts:192-193]() |
| `useGetRequestsWithBodies` | Request data fetching | [web/services/hooks/requests.tsx:96-209]() |

## Data Storage Strategy

Helicone implements a multi-database strategy optimized for different data access patterns and performance requirements.

### Storage Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        Worker["Worker Proxy"]
        Jawn["Jawn Backend"]
    end
    
    subgraph "Processing Layer"
        LoggingHandler["LoggingHandler<br/>BatchPayload"]
        S3Client["S3Client<br/>uploadToS3()"]
        ClickhouseWrapper["ClickhouseClientWrapper<br/>insertRequestResponseVersioned()"]
    end
    
    subgraph "Storage Systems"
        PG[("PostgreSQL<br/>• Organizations<br/>• Users<br/>• API Keys<br/>• Prompts")]
        CH[("ClickHouse<br/>• Request/Response Logs<br/>• Analytics Data<br/>• Scores & Metrics")]
        S3[("S3/MinIO<br/>• Request Bodies<br/>• Response Bodies<br/>• Asset Storage")]
        KV[("Cloudflare KV<br/>• Cache Data<br/>• Rate Limit Counters<br/>• Session Storage")]
    end
    
    Worker --> LoggingHandler
    Jawn --> LoggingHandler
    
    LoggingHandler --> S3Client
    LoggingHandler --> ClickhouseWrapper
    LoggingHandler --> PG
    
    S3Client --> S3
    ClickhouseWrapper --> CH
    LoggingHandler --> KV
```

**Sources:** [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:214-258](), [valhalla/jawn/src/lib/stores/request/VersionedRequestStore.ts:1-49](), [valhalla/jawn/src/lib/db/ClickhouseWrapper.ts:10-44]()

### Database Specialization

| Database | Data Types | Access Patterns | Key Operations |
|----------|------------|----------------|----------------|
| **PostgreSQL** | Organizations, users, API keys, prompts | OLTP, strong consistency | `insertLogBatch()` in `LogStore` |
| **ClickHouse** | Request logs, analytics, scores | OLAP, time-series queries | `insertRequestResponseVersioned()` |
| **S3/MinIO** | Request/response bodies, assets | Blob storage, archival | `storeRequestResponseRaw()` |
| **Cloudflare KV** | Cache, rate limits, sessions | Fast K-V access | `getCachedResponse()`, `checkRateLimit()` |

**Sources:** [valhalla/jawn/src/lib/stores/LogStore.ts:82-184](), [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:349-377](), [worker/src/lib/util/cache/cacheFunctions.ts]()

## Message Processing Pipeline

The system uses asynchronous message processing to decouple request proxying from data logging, ensuring minimal impact on request latency.

### Kafka Integration

```mermaid
graph TB
    subgraph "Message Production"
        Worker["Worker Proxy"]
        Producer["HeliconeProducer<br/>sendMessage()"]
        Topic["request-response-logs-prod"]
    end
    
    subgraph "Message Consumption"
        Consumer["Kafka Consumer<br/>startConsumers()"]
        LogManager["LogManager<br/>processLogEntries()"]
        DLQ["Dead Letter Queue<br/>request-response-logs-prod-dlq"]
    end
    
    subgraph "Handler Pipeline"
        Auth["AuthenticationHandler"]
        Logging["LoggingHandler<br/>handleResults()"]
        Storage["Storage Operations<br/>PG + CH + S3"]
    end
    
    Worker --> Producer
    Producer --> Topic
    Topic --> Consumer
    Consumer --> LogManager
    LogManager --> Auth
    Auth --> Logging
    Logging --> Storage
    
    LogManager --> DLQ
```

**Sources:** [valhalla/jawn/src/index.ts:116-132](), [valhalla/jawn/src/managers/LogManager.ts:128-157](), [worker/src/lib/dbLogger/DBLoggable.ts:666-740]()

### Message Format

The `KafkaMessageContents` structure contains all necessary data for processing requests:

```typescript
// From HandlerContext.ts
interface KafkaMessageContents {
  authorization: string;
  heliconeMeta: HeliconeMetaData;
  log: {
    request: {
      id: string;
      userId: string;
      promptId: string;
      properties: Record<string, string>;
      // ... additional fields
    };
    response: {
      id: string;
      status: number;
      delayMs: number;
      // ... additional fields
    };
  };
}
```

**Sources:** [valhalla/jawn/src/lib/handlers/HandlerContext.ts:68-150](), [worker/src/lib/dbLogger/DBLoggable.ts:666-735]()

## Environment Configuration

The system supports multiple deployment configurations through environment-based routing and service discovery.

### Multi-Region Support

The Worker proxy automatically routes requests based on subdomain patterns and regional configurations:

```typescript
// From worker/src/index.ts:126-153
async function modifyEnvBasedOnPath(env: Env, request: RequestWrapper): Promise<Env> {
  if (request.isEU()) {
    env = {
      ...env,
      CLICKHOUSE_HOST: env.EU_CLICKHOUSE_HOST,
      SUPABASE_URL: env.EU_SUPABASE_URL,
      // ... additional EU-specific configuration
    };
  }
  // Provider-specific routing logic
}
```

**Sources:** [worker/src/index.ts:126-153](), [worker/wrangler.toml:46-108]()

The architecture enables Helicone to scale horizontally while maintaining data consistency and providing comprehensive observability for LLM applications across multiple providers and regions.

---

