# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPER_README.md](DEVELOPER_README.md)
- [README.md](README.md)
- [bifrost/app/blog/blogs/sam-2/metadata.json](bifrost/app/blog/blogs/sam-2/metadata.json)
- [bifrost/app/blog/blogs/sam-2/src.mdx](bifrost/app/blog/blogs/sam-2/src.mdx)
- [bifrost/app/blog/blogs/self-hosting-journey/src.mdx](bifrost/app/blog/blogs/self-hosting-journey/src.mdx)
- [bifrost/app/blog/blogs/self-hosting-launch/metadata.json](bifrost/app/blog/blogs/self-hosting-launch/metadata.json)
- [bifrost/app/blog/blogs/self-hosting-launch/src.mdx](bifrost/app/blog/blogs/self-hosting-launch/src.mdx)
- [bifrost/public/static/blog/sam-2-cover.webp](bifrost/public/static/blog/sam-2-cover.webp)
- [bifrost/public/static/blog/sam-vs-sam-2.webp](bifrost/public/static/blog/sam-vs-sam-2.webp)
- [bifrost/public/static/blog/self-hosting-launch/self-hosting.webp](bifrost/public/static/blog/self-hosting-launch/self-hosting.webp)
- [bifrost/public/static/blog/self-hosting-launch/thumbanail.webp](bifrost/public/static/blog/self-hosting-launch/thumbanail.webp)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/helicone-compose.sh](docker/helicone-compose.sh)
- [docs/getting-started/self-host/cloud.mdx](docs/getting-started/self-host/cloud.mdx)
- [docs/getting-started/self-host/docker.mdx](docs/getting-started/self-host/docker.mdx)
- [docs/getting-started/self-host/kubernetes.mdx](docs/getting-started/self-host/kubernetes.mdx)
- [web/components/shared/loadingAnimation.tsx](web/components/shared/loadingAnimation.tsx)
- [web/package.json](web/package.json)
- [web/pages/_app.tsx](web/pages/_app.tsx)
- [web/public/assets/chatGPT.png](web/public/assets/chatGPT.png)
- [worker/.eslintrc.json](worker/.eslintrc.json)
- [worker/.gitignore](worker/.gitignore)
- [worker/package-lock.json](worker/package-lock.json)
- [worker/package.json](worker/package.json)

</details>



Helicone is an open-source LLM observability platform that provides comprehensive monitoring, analytics, and management capabilities for Large Language Model applications. This platform enables developers to track, analyze, and optimize their LLM usage across multiple providers including OpenAI, Anthropic, Gemini, and others through a transparent proxy architecture.

The system consists of three primary tiers: a Cloudflare Worker-based proxy for request interception, a Node.js backend service for data processing, and a Next.js web application for user interaction. Helicone supports both cloud deployment through Helicone's managed service and self-hosting via Docker Compose or Kubernetes.

For information about specific system components, see [System Components](#2.1). For deployment options, see [Self-Hosting & Deployment](#13). For the marketing website, see [Marketing Site](#15).

## System Architecture

Helicone follows a distributed architecture designed to minimize latency impact on LLM requests while providing comprehensive observability capabilities.

```mermaid
graph TB
    subgraph "Frontend Layer"
        Web["Web Application<br/>(Next.js)"]
        Bifrost["Bifrost Marketing Site<br/>(Next.js)"]
    end
    
    subgraph "Proxy/Gateway Layer"
        Worker["helicone-worker<br/>(Cloudflare Worker)"]
        Gateway["TSOA API Gateway<br/>(Express Routes)"]
    end
    
    subgraph "Backend Services"
        Jawn["jawn<br/>(Express.js + TSOA)"]
        Cost["@helicone-package/cost<br/>(Cost Calculation)"]
    end
    
    subgraph "Data Storage"
        PG[("PostgreSQL<br/>(Application Data)")]
        CH[("ClickHouse<br/>(Analytics Data)")]
        S3[("S3/MinIO<br/>(Request Bodies)")]
        KV[("Cloudflare KV<br/>(Cache)")]
    end
    
    subgraph "External Services"
        LLM["LLM Providers<br/>(OpenAI, Anthropic, etc.)"]
        Queue["Kafka/SQS<br/>(Message Queue)"]
    end
    
    Web --> Gateway
    Web --> Jawn
    Worker --> LLM
    Worker --> Jawn
    Worker --> KV
    Gateway --> Jawn
    Jawn --> PG
    Jawn --> CH
    Jawn --> S3
    Jawn --> Queue
    Cost --> Jawn
```

**Helicone System Architecture**

The architecture separates concerns into distinct layers: the Worker handles LLM request proxying with minimal latency, Jawn processes and stores observability data, and the Web application provides user interfaces for analytics and management.

Sources: [README.md:119-127](), [docker/docker-compose.yml:109-389](), [web/package.json:1-170](), [worker/package.json:1-58]()

## Request Flow and Data Processing

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Worker as "helicone-worker"
    participant LLM as "LLM Provider"
    participant Jawn as "jawn"
    participant Storage as "Data Storage"
    participant Web as "Web Dashboard"
    
    App->>Worker: "LLM Request + Helicone-Auth Header"
    Worker->>Worker: "Apply Rate Limits & Caching"
    Worker->>LLM: "Forward Request"
    LLM->>Worker: "LLM Response"
    Worker->>App: "Return Response"
    
    par Async Logging
        Worker->>Jawn: "Log Request/Response Data"
        Jawn->>Storage: "Store in PostgreSQL + ClickHouse + S3"
    end
    
    Web->>Jawn: "Query Request Data via TSOA API"
    Jawn->>Storage: "Retrieve Analytics Data"
    Storage->>Jawn: "Return Aggregated Data"
    Jawn->>Web: "Dashboard Analytics"
```

**Request Processing Flow**

The system maintains low latency by asynchronously logging request data while immediately returning LLM responses to users. The Worker acts as a transparent proxy, while Jawn handles data persistence and API serving.

Sources: [README.md:45-75](), [worker/package.json:40-57](), [docker/docker-compose.yml:258-310]()

## Core Components

### Worker Proxy Service

The `helicone-worker` is a Cloudflare Worker that intercepts LLM API requests and provides observability without affecting response latency.

| Component | Technology | Purpose |
|-----------|------------|---------|
| `worker/src` | TypeScript + Cloudflare Workers | Request proxying and logging |
| `@helicone/prompts` | NPM Package | Prompt management integration |
| `@upstash/kafka` | Kafka Client | Async message queuing |
| `@clickhouse/client-web` | ClickHouse Client | Direct analytics logging |

The Worker supports multiple LLM providers through configurable proxy endpoints and handles caching, rate limiting, and request authentication.

Sources: [worker/package.json:40-57](), [docker/docker-compose.yml:258-363]()

### Jawn Backend Service

The `jawn` service is an Express.js application using TSOA for type-safe API generation that handles data processing and serves the web application.

```mermaid
graph TD
    subgraph "jawn Service"
        TSOA["TSOA Generated Routes<br/>(Type-safe APIs)"]
        LogManager["LogManager<br/>(Request Processing)"]
        ScoreManager["ScoreManager<br/>(Scoring System)"]
        SessionManager["SessionManager<br/>(Session Tracking)"]
    end
    
    subgraph "Data Persistence"
        PG[("postgres<br/>(valhalla/jawn)")]
        CH[("clickhouse<br/>(Analytics)")]
        S3[("minio<br/>(request-response-storage)")]
    end
    
    TSOA --> LogManager
    TSOA --> ScoreManager
    TSOA --> SessionManager
    LogManager --> PG
    LogManager --> CH
    LogManager --> S3
    ScoreManager --> PG
    SessionManager --> CH
```

**Jawn Service Architecture**

The service uses a handler chain pattern for processing different types of data with specialized managers for logs, scores, and sessions.

Sources: [docker/docker-compose.yml:109-144](), [valhalla/dockerfile](), [README.md:123]()

### Web Frontend

The web application is built with Next.js and provides the user interface for LLM observability and management.

| Technology | Purpose |
|------------|---------|
| Next.js 14 | React framework with SSR |
| `@tanstack/react-query` | Data fetching and caching |
| `@tremor/react` | Analytics dashboard components |
| `@radix-ui/*` | Accessible UI primitives |
| `@clickhouse/client` | Direct ClickHouse queries |

The application connects to both the `jawn` service for API calls and directly to ClickHouse for real-time analytics queries.

Sources: [web/package.json:22-131](), [web/pages/_app.tsx:1-149]()

## Data Storage Strategy

Helicone uses a multi-database approach optimized for different data access patterns:

```mermaid
graph LR
    subgraph "Storage Systems"
        PG[("PostgreSQL<br/>helicone_test<br/>port 5432")]
        CH[("ClickHouse<br/>Analytics DB<br/>port 8123")]
        S3[("MinIO/S3<br/>request-response-storage<br/>port 9000")]
        KV[("Cloudflare KV<br/>Worker Cache")]
    end
    
    subgraph "Data Types"
        Metadata["User Data<br/>API Keys<br/>Organizations"]
        Analytics["Request Metrics<br/>Cost Data<br/>Performance Stats"]
        Bodies["Request Bodies<br/>Response Bodies<br/>Large Payloads"]
        Cache["Rate Limits<br/>Session Data<br/>Temporary Storage"]
    end
    
    Metadata --> PG
    Analytics --> CH
    Bodies --> S3
    Cache --> KV
```

**Data Storage Architecture**

Each storage system is optimized for its specific use case: PostgreSQL for transactional data, ClickHouse for fast analytics queries, S3 for large object storage, and KV for low-latency caching.

Sources: [docker/docker-compose.yml:8-77](), [docker/docker-compose.yml:135-144]()

## Deployment Options

### Self-Hosting with Docker Compose

Helicone provides a simplified Docker Compose setup that reduced the original 12-container architecture to 4 essential services:

```bash
# Clone and start services
git clone https://github.com/Helicone/helicone.git
cd helicone/docker
./helicone-compose.sh helicone up
```

The `helicone-compose.sh` script supports multiple deployment profiles including `infra` (infrastructure only), `helicone` (full stack), `dev` (development mode), and `workers` (proxy services).

Sources: [docker/helicone-compose.sh:1-138](), [docs/getting-started/self-host/docker.mdx:8-26](), [DEVELOPER_README.md:1-29]()

### Cloud Deployment

For production workloads, Helicone supports Kubernetes deployment via Helm charts and can integrate with cloud-managed databases and storage services.

Sources: [docs/getting-started/self-host/kubernetes.mdx:1-208](), [docs/getting-started/self-host/cloud.mdx:1-117]()

## Key Features

- **Request Observability**: Complete logging of LLM requests and responses with minimal latency impact
- **Multi-Provider Support**: Integration with OpenAI, Anthropic, Gemini, and other LLM providers
- **Real-Time Analytics**: ClickHouse-powered dashboards for cost tracking and performance monitoring  
- **Session Management**: Conversation and trace tracking for multi-turn interactions
- **Prompt Management**: Versioning and experimentation capabilities for prompt optimization
- **Gateway Features**: Caching, rate limiting, and security controls for LLM access
- **Self-Hosting**: Complete deployment flexibility with Docker and Kubernetes support

The platform is designed to provide comprehensive LLM observability while maintaining the performance characteristics required for production AI applications.

Sources: [README.md:31-42](), [README.md:128-175](), [bifrost/app/blog/blogs/self-hosting-launch/src.mdx:45-127]()

---

# Page: Architecture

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

# Page: System Components

# System Components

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



This document provides a comprehensive overview of Helicone's core system components and their responsibilities within the observability platform architecture. It covers the three primary services (Worker, Jawn, Web) and their supporting infrastructure components including storage systems, data processing pipelines, and inter-service communication patterns.

For information about data flow and storage architecture, see [Data Flow & Storage](#2.2). For API design patterns and endpoint structure, see [API Design](#2.3).

## Core Service Architecture

Helicone operates as a distributed system with three primary services that work together to provide LLM observability:

```mermaid
graph TB
    subgraph "Worker Service"
        W["worker/src/index.ts<br/>Cloudflare Worker"]
        WR["buildRouter()<br/>Router Factory"]
        WP["ProxyForwarder<br/>Request Processing"]
    end
    
    subgraph "Jawn Service" 
        J["valhalla/jawn/src/index.ts<br/>Express.js Server"]
        JR["RegisterRoutes<br/>TSOA APIs"]
        LM["LogManager<br/>Processing Pipeline"]
    end
    
    subgraph "Web Service"
        WEB["web/pages<br/>Next.js App"]
        DASH["DashboardPage<br/>Analytics UI"]
        API["useGetRequests<br/>Data Hooks"]
    end
    
    W --> WR
    WR --> WP
    J --> JR  
    J --> LM
    WEB --> DASH
    DASH --> API
    
    WP -->|"Async Logging"| LM
    API -->|"Data Queries"| JR
```

**Worker Service Components**

The Worker service acts as an intelligent proxy intercepting LLM requests. The main entry point `worker/src/index.ts` determines the worker type based on URL patterns and routes requests accordingly.

Sources: [worker/src/index.ts:127-413](), [worker/src/routers/routerFactory.ts](), [worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts:36-41]()

**Jawn Service Components**

The Jawn service provides the backend API and data processing capabilities. It uses Express.js with TSOA-generated routes and implements a sophisticated logging pipeline using the handler chain pattern.

Sources: [valhalla/jawn/src/index.ts:59-298](), [valhalla/jawn/src/managers/LogManager.ts:35-50](), [valhalla/jawn/src/tsoa-build/public/routes.ts]()

**Web Service Components**

The Web service provides the user interface through a Next.js application. It includes dashboard analytics, request management, and organizational features.

Sources: [web/components/templates/dashboard/dashboardPage.tsx:64-71](), [web/services/hooks/requests.tsx:55-94]()

## Worker Type Classification System

The Worker service supports multiple deployment patterns through a dynamic worker type classification system:

```mermaid
graph TD
    REQ["Incoming Request"] --> PARSE["modifyEnvBasedOnPath()"]
    PARSE --> CHECK{"Host Pattern Analysis"}
    
    CHECK -->|"oai.*.helicone.ai"| OAI["OPENAI_PROXY"]
    CHECK -->|"anthropic.*.helicone.ai"| ANT["ANTHROPIC_PROXY"] 
    CHECK -->|"gateway.*.helicone.ai"| GW["GATEWAY_API"]
    CHECK -->|"api.*.helicone.ai"| API["HELICONE_API"]
    CHECK -->|"generate.*.helicone.ai"| GEN["GENERATE_API"]
    CHECK -->|"*.gateway.*"| CG["CUSTOMER_GATEWAY"]
    
    OAI --> ROUTER["buildRouter()"]
    ANT --> ROUTER
    GW --> ROUTER
    API --> ROUTER
    GEN --> ROUTER
    CG --> ROUTER
    
    ROUTER --> HANDLER["Route Handler"]
```

**Worker Type Determination Logic**

The system dynamically determines worker functionality based on subdomain patterns. This allows a single codebase to serve multiple provider proxies and API endpoints.

Sources: [worker/src/index.ts:127-413](), [worker/src/routers/routerFactory.ts]()

## Storage System Architecture

Helicone uses a multi-database strategy optimized for different data access patterns:

| Storage System | Data Type | Use Case | Key Classes |
|---|---|---|---|
| PostgreSQL | Transactional | User accounts, organizations, configurations | `DBWrapper`, `LogStore` |
| ClickHouse | Analytics | Request metrics, time-series data | `ClickhouseClientWrapper`, `VersionedRequestStore` |
| S3/MinIO | Blob Storage | Large request/response bodies | `S3Client`, `RequestResponseManager` |
| Cloudflare KV | Cache | Rate limiting, response caching | `KVRateLimiterClient`, `CacheSettings` |

**Database Connection Management**

```mermaid
graph LR
    subgraph "PostgreSQL"
        PG["HELICONE_DB<br/>pgp connection"]
        STORE["LogStore<br/>Batch Inserts"]
    end
    
    subgraph "ClickHouse"
        CH["clickhouseDb<br/>Analytics Client"]
        VRS["VersionedRequestStore<br/>Time Series"]
    end
    
    subgraph "S3 Storage"
        S3["S3Client<br/>Object Storage"]
        RRM["RequestResponseManager<br/>Body Storage"]
    end
    
    subgraph "KV Cache"
        KV["CACHE_KV<br/>Cloudflare KV"]
        RL["RATE_LIMIT_KV<br/>Rate Limiting"]
    end
    
    PG --> STORE
    CH --> VRS
    S3 --> RRM
    KV --> RL
```

Sources: [valhalla/jawn/src/lib/shared/db/pgpClient.ts](), [valhalla/jawn/src/lib/db/ClickhouseWrapper.ts:10-19](), [valhalla/jawn/src/lib/shared/db/s3Client.ts](), [worker/src/lib/clients/KVRateLimiterClient.ts]()

## Data Processing Pipeline

The Jawn service implements a sophisticated handler chain pattern for processing log entries:

```mermaid
graph TD
    INPUT["KafkaMessageContents"] --> AUTH["AuthenticationHandler"]
    AUTH --> RATE["RateLimitHandler"]
    RATE --> S3R["S3ReaderHandler"]
    S3R --> REQ["RequestBodyHandler"]
    REQ --> RESP["ResponseBodyHandler"]
    RESP --> PROMPT["PromptHandler"]
    PROMPT --> EVAL["OnlineEvalHandler"]
    EVAL --> LOG["LoggingHandler"]
    LOG --> POST["PostHogHandler"]
    POST --> LYT["LytixHandler"]
    LYT --> WH["WebhookHandler"]
    WH --> SEG["SegmentLogHandler"]
    SEG --> STRIPE["StripeLogHandler"]
    
    LOG --> BATCH["BatchPayload<br/>Aggregation"]
    BATCH --> PG_INSERT["PostgreSQL Insert"]
    BATCH --> CH_INSERT["ClickHouse Insert"]
    BATCH --> S3_UPLOAD["S3 Upload"]
```

**Handler Chain Implementation**

Each handler in the chain processes specific aspects of the log entry and can pass the context to the next handler. The `LoggingHandler` aggregates all processed data into a `BatchPayload` for efficient database operations.

Sources: [valhalla/jawn/src/managers/LogManager.ts:79-91](), [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:89-175](), [valhalla/jawn/src/lib/handlers/AbstractLogHandler.ts]()

## Request Lifecycle Components

The complete request lifecycle involves multiple components working together:

```mermaid
sequenceDiagram
    participant Client
    participant Worker as "Worker Proxy"
    participant Provider as "LLM Provider"
    participant Queue as "Kafka/SQS"
    participant Jawn as "Jawn Backend"
    participant Storage as "Storage Systems"
    
    Client->>Worker: "LLM Request"
    Worker->>Worker: "Rate Limit Check"
    Worker->>Worker: "Cache Check"
    Worker->>Provider: "Forward Request"
    Provider->>Worker: "LLM Response"
    Worker->>Client: "Return Response"
    
    par Async Processing
        Worker->>Queue: "Log Message"
        Queue->>Jawn: "Process Log"
        Jawn->>Storage: "Store Data"
    end
```

**Key Request Processing Classes**

- `DBLoggable` - Represents a request that can be logged to the database
- `HeliconeProxyRequest` - Encapsulates proxy request metadata
- `RequestWrapper` - Handles request parsing and authentication
- `ResponseBuilder` - Constructs standardized responses

Sources: [worker/src/lib/dbLogger/DBLoggable.ts:225-238](), [worker/src/lib/models/HeliconeProxyRequest.ts](), [worker/src/lib/RequestWrapper.ts](), [worker/src/lib/ResponseBuilder.ts]()

## Message Queue Integration

Helicone supports multiple message queue providers for async processing:

```mermaid
graph TB
    subgraph "Producer Layer"
        HP["HeliconeProducer<br/>Abstract Producer"]
        KP["KafkaProducerImpl"]
        SP["SQSProducerImpl"]
    end
    
    subgraph "Queue Systems"
        KAFKA["Kafka<br/>Primary Queue"]
        SQS["AWS SQS<br/>Secondary Queue"]
    end
    
    subgraph "Consumer Layer"
        KC["Kafka Consumers"]
        SC["SQS Consumers"]
        LM["LogManager<br/>Processing"]
    end
    
    HP --> KP
    HP --> SP
    KP --> KAFKA
    SP --> SQS
    KAFKA --> KC
    SQS --> SC
    KC --> LM
    SC --> LM
```

**Queue Configuration**

The system supports dual-queue configurations for reliability, with Kafka as the primary queue and SQS as backup. Consumer counts are configurable per environment.

Sources: [valhalla/jawn/src/lib/clients/producers/HeliconeProducer.ts](), [valhalla/jawn/src/workers/consumerInterface.ts](), [valhalla/jawn/src/lib/clients/kafkaConsumers/constant.ts:11-14]()

## Authentication and Authorization

Authentication flows through multiple layers with different auth mechanisms:

```mermaid
graph TD
    subgraph "Auth Sources"
        API_KEY["API Key Headers"]
        PROXY_KEY["Proxy Key Headers"]
        JWT["JWT Tokens"]
    end
    
    subgraph "Auth Processing"
        AH["AuthenticationHandler"]
        DBW["DBWrapper.getAuthParams()"]
        AUTH_CLIENT["HeliconeAuthClient"]
    end
    
    subgraph "Auth Context"
        AP["AuthParams"]
        ORG["Organization Context"]
        PERMS["Access Permissions"]
    end
    
    API_KEY --> AH
    PROXY_KEY --> AH
    JWT --> AH
    AH --> DBW
    DBW --> AUTH_CLIENT
    AUTH_CLIENT --> AP
    AP --> ORG
    AP --> PERMS
```

**Authentication Flow**

The `AuthenticationHandler` processes various authentication methods and produces `AuthParams` containing organization context and permissions that flow through the entire request pipeline.

Sources: [valhalla/jawn/src/lib/handlers/AuthenticationHandler.ts](), [worker/src/lib/db/DBWrapper.ts](), [valhalla/jawn/src/packages/common/auth/types.ts]()

## Environment and Configuration

The system supports multi-environment deployments with region-specific configurations:

| Environment Variable | Purpose | Components |
|---|---|---|
| `WORKER_TYPE` | Determines proxy behavior | Worker routing logic |
| `CLICKHOUSE_HOST` | Analytics database | ClickHouse connections |
| `SUPABASE_URL` | Primary database | PostgreSQL connections |
| `S3_ENDPOINT` | Object storage | Request body storage |
| `KAFKA_ENABLED` | Queue processing | Message producers/consumers |

**Regional Configuration**

The system supports EU and US regions with separate database instances and compliance configurations.

Sources: [worker/src/index.ts:19-104](), [worker/wrangler.toml:25-137](), [valhalla/jawn/src/lib/env.ts]()

---

# Page: Data Flow & Storage

# Data Flow & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [supabase/migrations/20230422181609_properties-rewrite.sql](supabase/migrations/20230422181609_properties-rewrite.sql)
- [valhalla/jawn/package.json](valhalla/jawn/package.json)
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
- [valhalla/jawn/src/lib/stores/request/request.ts](valhalla/jawn/src/lib/stores/request/request.ts)
- [valhalla/jawn/src/managers/LogManager.ts](valhalla/jawn/src/managers/LogManager.ts)
- [valhalla/jawn/src/managers/customTraceManager.ts](valhalla/jawn/src/managers/customTraceManager.ts)
- [valhalla/jawn/src/managers/request/RequestManager.ts](valhalla/jawn/src/managers/request/RequestManager.ts)
- [valhalla/jawn/src/managers/score/ScoreManager.ts](valhalla/jawn/src/managers/score/ScoreManager.ts)
- [valhalla/jawn/src/managers/stripe/StripeManager.ts](valhalla/jawn/src/managers/stripe/StripeManager.ts)
- [valhalla/jawn/src/managers/traceManager.ts](valhalla/jawn/src/managers/traceManager.ts)
- [valhalla/jawn/yarn.lock](valhalla/jawn/yarn.lock)
- [web/lib/api/properties/properties.ts](web/lib/api/properties/properties.ts)
- [web/lib/api/properties/propertyParams.ts](web/lib/api/properties/propertyParams.ts)
- [web/lib/api/request/request.ts](web/lib/api/request/request.ts)
- [web/pages/api/properties/[property]/params.ts](web/pages/api/properties/[property]/params.ts)
- [web/services/lib/propertyParams.ts](web/services/lib/propertyParams.ts)

</details>



This document explains how data flows through the Helicone system and how different types of data are stored across multiple storage systems. It covers the journey from request interception in the Worker proxy to final storage in PostgreSQL, ClickHouse, and S3, including the asynchronous processing pipeline and handler chain architecture.

For information about the individual system components that participate in this data flow, see [System Components](#2.1). For details about the API design that exposes this stored data, see [API Design](#2.3).

## Data Flow Architecture

Helicone implements a sophisticated multi-stage data flow that separates request proxying from data processing to ensure minimal latency impact on LLM requests.

```mermaid
graph TD
    subgraph "Request Interception"
        Worker["Worker Proxy<br/>(Cloudflare Worker)"]
        LLM["LLM Provider<br/>(OpenAI, Anthropic, etc.)"]
    end
    
    subgraph "Message Queue Layer"
        Kafka["Kafka/SQS<br/>request-response-logs-prod"]
        ScoresQueue["Kafka/SQS<br/>helicone-scores-prod"]
        DLQ["Dead Letter Queue<br/>logs-prod-dlq"]
    end
    
    subgraph "Processing Pipeline"
        Consumer["startConsumers()<br/>startSQSConsumers()"]
        LogManager["LogManager<br/>processLogEntries()"]
        HandlerChain["Handler Chain<br/>AuthenticationHandler -> ... -> LoggingHandler"]
    end
    
    subgraph "Storage Systems"
        PG[(PostgreSQL<br/>request, response, organization)]
        CH[(ClickHouse<br/>request_response_rmt, cache_metrics)]
        S3[(S3/MinIO<br/>Request/Response Bodies)]
    end
    
    Worker --> LLM
    Worker --> Kafka
    Consumer --> Kafka
    Consumer --> LogManager
    LogManager --> HandlerChain
    HandlerChain --> PG
    HandlerChain --> CH
    HandlerChain --> S3
    
    Kafka -.-> DLQ
    ScoresQueue --> Consumer
```

**Data Flow Stages:**

1. **Request Interception**: Worker proxy captures requests/responses
2. **Async Queuing**: Messages sent to Kafka/SQS topics
3. **Consumer Processing**: `LogManager` processes batches via handler chain
4. **Multi-Storage**: Data distributed across PostgreSQL, ClickHouse, and S3

Sources: [valhalla/jawn/src/index.ts:113-132](), [valhalla/jawn/src/managers/LogManager.ts:47-172]()

## Handler Chain Processing

The `LogManager.processLogEntries()` method orchestrates data processing through a chain of specialized handlers, each responsible for different aspects of data transformation and storage.

```mermaid
graph LR
    subgraph "Handler Chain Execution"
        Auth["AuthenticationHandler<br/>validateAuth()"]
        RateLimit["RateLimitHandler<br/>checkLimits()"]
        S3Reader["S3ReaderHandler<br/>fetchBodies()"]
        RequestBody["RequestBodyHandler<br/>processRequest()"]
        ResponseBody["ResponseBodyHandler<br/>processResponse()"]
        Prompt["PromptHandler<br/>extractPrompts()"]
        OnlineEval["OnlineEvalHandler<br/>runEvaluations()"]
        Logging["LoggingHandler<br/>mapAndStore()"]
        PostHog["PostHogHandler<br/>trackEvents()"]
        Webhook["WebhookHandler<br/>triggerWebhooks()"]
    end
    
    Auth --> RateLimit
    RateLimit --> S3Reader
    S3Reader --> RequestBody
    RequestBody --> ResponseBody
    ResponseBody --> Prompt
    Prompt --> OnlineEval
    OnlineEval --> Logging
    Logging --> PostHog
    PostHog --> Webhook
    
    subgraph "Parallel Results Processing"
        LogResults["loggingHandler.handleResults()"]
        RateLimitResults["rateLimitHandler.handleResults()"]
        StripeResults["stripeLogHandler.handleResults()"]
    end
    
    Logging -.-> LogResults
    RateLimit -.-> RateLimitResults
    Webhook -.-> StripeResults
```

**Handler Chain Pattern:**
- Each handler processes `HandlerContext` and calls `super.handle(context)`
- Critical handlers store data in `BatchPayload` for batch processing
- `handleResults()` methods execute storage operations after all processing

Sources: [valhalla/jawn/src/managers/LogManager.ts:79-91](), [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:89-175]()

## Storage Layer Mapping

Helicone uses a multi-database strategy where different types of data are optimized for their specific use cases across three primary storage systems.

```mermaid
graph TB
    subgraph "Data Types & Storage Mapping"
        subgraph "Transactional Data → PostgreSQL"
            PGTables["request<br/>response<br/>organization<br/>prompt_v2<br/>score_attribute<br/>asset"]
        end
        
        subgraph "Analytics Data → ClickHouse"
            CHTables["request_response_rmt<br/>cache_metrics<br/>properties_v3<br/>property_with_response_v1"]
        end
        
        subgraph "Large Payloads → S3"
            S3Objects["Request/Response Bodies<br/>Asset Images<br/>getRequestResponseKey()"]
        end
    end
    
    subgraph "Storage Operations"
        LogStore["LogStore<br/>insertLogBatch()"]
        VersionedStore["VersionedRequestStore<br/>insertRequestResponseVersioned()"]
        S3Client["S3Client<br/>store(), uploadToS3()"]
    end
    
    LogStore --> PGTables
    VersionedStore --> CHTables
    S3Client --> S3Objects
    
    subgraph "Batch Processing"
        BatchPayload["BatchPayload<br/>requests[], responses[]<br/>requestResponseVersionedCH[]<br/>s3Records[]"]
    end
    
    BatchPayload --> LogStore
    BatchPayload --> VersionedStore  
    BatchPayload --> S3Client
```

**Storage Strategy:**
- **PostgreSQL**: ACID transactions, relationships, user data, configurations
- **ClickHouse**: Time-series analytics, fast aggregations, columnar storage
- **S3**: Large binary data, cost-effective storage, signed URL access

Sources: [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:35-51](), [valhalla/jawn/src/lib/stores/LogStore.ts:82-184](), [valhalla/jawn/src/lib/stores/request/VersionedRequestStore.ts:22-50]()

## Request Lifecycle Data Flow

This diagram shows the complete journey of a single request from initial interception through final storage, highlighting the key data transformations and storage decisions.

```mermaid
sequenceDiagram
    participant Worker as Worker Proxy
    participant Queue as Kafka/SQS
    participant LogManager as LogManager
    participant LoggingHandler as LoggingHandler
    participant LogStore as LogStore
    participant VersionedStore as VersionedRequestStore
    participant S3Client as S3Client
    participant PG as PostgreSQL
    participant CH as ClickHouse
    participant S3 as S3 Storage

    Worker->>Queue: KafkaMessageContents
    Note over Worker,Queue: { log: { request, response }, authorization, heliconeMeta }
    
    Queue->>LogManager: Batch Messages
    LogManager->>LoggingHandler: HandlerContext
    
    LoggingHandler->>LoggingHandler: mapRequest()
    LoggingHandler->>LoggingHandler: mapResponse()  
    LoggingHandler->>LoggingHandler: mapS3Records()
    LoggingHandler->>LoggingHandler: mapRequestResponseVersionedCH()
    
    Note over LoggingHandler: Build BatchPayload with mapped data
    
    par PostgreSQL Storage
        LoggingHandler->>LogStore: insertLogBatch(BatchPayload)
        LogStore->>PG: INSERT requests, responses, assets
    and ClickHouse Storage  
        LoggingHandler->>VersionedStore: insertRequestResponseVersioned()
        VersionedStore->>CH: INSERT request_response_rmt
    and S3 Storage
        LoggingHandler->>S3Client: uploadToS3()
        S3Client->>S3: Store request/response bodies
    end
    
    Note over PG,S3: Data now accessible via API endpoints
```

**Key Data Transformations:**
- `mapRequest()` → PostgreSQL `request` table structure
- `mapResponse()` → PostgreSQL `response` table structure  
- `mapRequestResponseVersionedCH()` → ClickHouse `request_response_rmt` structure
- `mapS3Records()` → S3 storage with `getRequestResponseKey()`

Sources: [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:187-212](), [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:689-719](), [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:466-542]()

## Storage Implementation Details

### PostgreSQL Schema and Operations

The `LogStore` class handles all PostgreSQL operations using batch inserts with conflict resolution for high-throughput scenarios.

**Core Tables:**
- `request`: Request metadata, properties, user associations
- `response`: Response data, tokens, timing, model information  
- `organization`: Customer data, billing, feature flags
- `prompt_v2` & `prompts_versions`: Prompt management with versioning
- `score_attribute` & `score_value`: Custom scoring and evaluation data

**Batch Insert Strategy:**
```typescript
// Example from LogStore.insertLogBatch()
const insertRequest = pgp.helpers.insert(filteredRequests, requestColumns) + onConflictRequest;
const insertResponse = pgp.helpers.insert(filteredResponses, responseColumns) + onConflictResponse;
```

Sources: [valhalla/jawn/src/lib/stores/LogStore.ts:17-77](), [valhalla/jawn/src/lib/stores/LogStore.ts:94-115]()

### ClickHouse Analytics Storage

The `VersionedRequestStore` manages ClickHouse operations for high-performance analytics queries on request/response data.

**Primary Tables:**
- `request_response_rmt`: Main analytics table with request/response metrics
- `cache_metrics`: Cache hit statistics and savings calculations
- `properties_v3`: Request properties for filtering and analysis

**Async Insert Configuration:**
```typescript
clickhouse_settings: {
  async_insert: 1,
  wait_end_of_query: 1,
}
```

Sources: [valhalla/jawn/src/lib/db/ClickhouseWrapper.ts:34-37](), [valhalla/jawn/src/lib/stores/request/VersionedRequestStore.ts:22-35]()

### S3 Large Payload Storage

The `S3Client` handles storage of request/response bodies and asset files with intelligent size-based routing.

**Storage Decision Logic:**
- Bodies larger than `MAX_TOTAL_BODY_SIZE` (3MB) → S3 storage
- Smaller bodies → Inline in database
- Assets (images, files) → Always S3 with signed URL access

**Key Methods:**
- `getRequestResponseKey()`: Generates S3 keys for request/response pairs
- `uploadBase64ToS3()`: Handles base64 image uploads
- `getRequestResponseBodySignedUrl()`: Provides secure access URLs

Sources: [valhalla/jawn/src/lib/handlers/LoggingHandler.ts:214-258](), [web/lib/api/request/request.ts:16](), [valhalla/jawn/src/lib/stores/request/request.ts:299-366]()

## Data Retrieval and API Access

The stored data is accessed through various API endpoints that intelligently route queries to the appropriate storage system based on the request type and data requirements.

**Query Routing Strategy:**
- Metadata queries → PostgreSQL via `getRequests()`
- Analytics queries → ClickHouse via `getRequestsClickhouse()`  
- Large payloads → S3 via signed URLs from `mapLLMCalls()`

**Performance Optimizations:**
- KV caching for frequently accessed data
- ClickHouse `FINAL` modifier for consistent reads
- S3 signed URLs for secure large payload access

Sources: [web/lib/api/request/request.ts:62-136](), [valhalla/jawn/src/lib/stores/request/request.ts:223-296](), [valhalla/jawn/src/managers/request/RequestManager.ts:75-117]()

---

# Page: API Design

# API Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bifrost/lib/clients/jawnTypes/private.ts](bifrost/lib/clients/jawnTypes/private.ts)
- [bifrost/lib/clients/jawnTypes/public.ts](bifrost/lib/clients/jawnTypes/public.ts)
- [docs/swagger.json](docs/swagger.json)
- [valhalla/jawn/src/controllers/public/experimentV2Controller.ts](valhalla/jawn/src/controllers/public/experimentV2Controller.ts)
- [valhalla/jawn/src/controllers/public/requestController.ts](valhalla/jawn/src/controllers/public/requestController.ts)
- [valhalla/jawn/src/controllers/public/sessionController.ts](valhalla/jawn/src/controllers/public/sessionController.ts)
- [valhalla/jawn/src/managers/SessionManager.ts](valhalla/jawn/src/managers/SessionManager.ts)
- [valhalla/jawn/src/tsoa-build/private/routes.ts](valhalla/jawn/src/tsoa-build/private/routes.ts)
- [valhalla/jawn/src/tsoa-build/private/swagger.json](valhalla/jawn/src/tsoa-build/private/swagger.json)
- [valhalla/jawn/src/tsoa-build/public/routes.ts](valhalla/jawn/src/tsoa-build/public/routes.ts)
- [valhalla/jawn/src/tsoa-build/public/swagger.json](valhalla/jawn/src/tsoa-build/public/swagger.json)
- [web/lib/clients/jawnTypes/private.ts](web/lib/clients/jawnTypes/private.ts)
- [web/lib/clients/jawnTypes/public.ts](web/lib/clients/jawnTypes/public.ts)

</details>



This document explains Helicone's TSOA-based API architecture, covering the type-safe route generation, controller patterns, and endpoint organization. The API is automatically generated from TypeScript controllers using TSOA decorators, ensuring type safety between the backend and frontend.

For information about data flow and storage patterns, see [Data Flow & Storage](#2.2). For details about authentication implementation, see [Authentication & Organizations](#5.2).

## TSOA Architecture Overview

Helicone uses TSOA (TypeScript OpenAPI) to automatically generate type-safe API routes, OpenAPI specifications, and TypeScript client types from decorated controller classes. This ensures consistency between the backend implementation and frontend consumption.

```mermaid
graph TD
    Controllers["TypeScript Controllers"] --> TSOA["TSOA Generator"]
    TSOA --> PublicRoutes["valhalla/jawn/src/tsoa-build/public/routes.ts"]
    TSOA --> PrivateRoutes["valhalla/jawn/src/tsoa-build/private/routes.ts"]
    TSOA --> PublicSwagger["docs/swagger.json"]
    TSOA --> PrivateSwagger["valhalla/jawn/src/tsoa-build/private/swagger.json"]
    TSOA --> PublicTypes["web/lib/clients/jawnTypes/public.ts"]
    TSOA --> PrivateTypes["web/lib/clients/jawnTypes/private.ts"]
    
    Controllers --> RequestController["RequestController"]
    Controllers --> SessionController["SessionController"]
    Controllers --> ExperimentV2Controller["ExperimentV2Controller"]
    Controllers --> EvaluatorController["EvaluatorController"]
    Controllers --> PromptController["PromptController"]
```

**TSOA Generation Flow**

The TSOA build process transforms decorated TypeScript controllers into multiple output artifacts, ensuring type safety across the entire stack.

Sources: [valhalla/jawn/src/tsoa-build/public/routes.ts:1-10](), [web/lib/clients/jawnTypes/public.ts:1-10](), [docs/swagger.json:1-10]()

## Public vs Private API Separation

The API is separated into two distinct domains with different access patterns and security requirements:

| API Type | Purpose | Authentication | Base Path |
|----------|---------|----------------|-----------|
| Public API | External integrations, SDKs, webhooks | API Key | `/v1/` |
| Private API | Internal web dashboard, admin functions | Session-based | `/v1/` |

```mermaid
graph LR
    subgraph "Public API"
        PublicEndpoints["Public Endpoints"]
        PublicAuth["@Security('api_key')"]
        PublicControllers["Public Controllers"]
    end
    
    subgraph "Private API"
        PrivateEndpoints["Private Endpoints"]
        PrivateAuth["Session Authentication"]
        PrivateControllers["Private Controllers"]
    end
    
    SDK["Client SDKs"] --> PublicEndpoints
    WebDashboard["Web Dashboard"] --> PrivateEndpoints
    Webhooks["External Webhooks"] --> PublicEndpoints
    AdminPanel["Admin Panel"] --> PrivateEndpoints
```

**API Domain Separation**

Each API domain serves distinct use cases with appropriate security models and access patterns.

Sources: [valhalla/jawn/src/tsoa-build/public/routes.ts:60-65](), [valhalla/jawn/src/tsoa-build/private/routes.ts:48-53]()

## Controller Pattern and Structure

Controllers follow a consistent pattern using TSOA decorators for routing, validation, and documentation:

```mermaid
classDiagram
    class BaseController {
        +setStatus(code: number)
        +authParams: AuthParams
    }
    
    class RequestController {
        +@Route("v1/request")
        +@Tags("Request") 
        +@Security("api_key")
        +getRequestCount(RequestQueryParams)
        +getRequests(RequestQueryParams)
        +getRequestById(requestId: string)
        +feedbackRequest(requestId: string, rating: boolean)
    }
    
    class SessionController {
        +@Route("v1/session")
        +@Tags("Session")
        +@Security("api_key")
        +getSessions(SessionQueryParams)
        +getMetrics(SessionMetricsQueryParams)
        +updateSessionFeedback(sessionId: string, rating: boolean)
    }
    
    BaseController <|-- RequestController
    BaseController <|-- SessionController
```

**Controller Class Structure**

All controllers inherit common functionality and use consistent TSOA decorators for route definition and security.

### Key Controller Decorators

| Decorator | Purpose | Example |
|-----------|---------|---------|
| `@Route()` | Base path for controller | `@Route("v1/request")` |
| `@Tags()` | OpenAPI grouping | `@Tags("Request")` |
| `@Security()` | Authentication requirement | `@Security("api_key")` |
| `@Post()`, `@Get()` | HTTP method and path | `@Post("query")` |
| `@Body()`, `@Path()`, `@Query()` | Parameter binding | `@Body() requestBody: RequestQueryParams` |

Sources: [valhalla/jawn/src/controllers/public/requestController.ts:67-70](), [valhalla/jawn/src/controllers/public/sessionController.ts:67-70]()

## Type Safety and Result Pattern

The API uses a consistent `Result<T, E>` pattern for error handling and type safety:

```typescript
export type Result<T, E> = 
  | { data: T; error: null }
  | { data: null; error: E }
```

### Request/Response Patterns

All API endpoints follow consistent patterns for parameter validation and response formatting:

```mermaid
sequenceDiagram
    participant Client
    participant Controller
    participant Manager
    participant Database
    
    Client->>Controller: HTTP Request with typed params
    Controller->>Controller: TSOA validates parameters
    Controller->>Manager: Call business logic method
    Manager->>Database: Execute query
    Database->>Manager: Return raw data
    Manager->>Controller: Return Result<T, string>
    Controller->>Controller: Set HTTP status based on result
    Controller->>Client: Return typed Result<T, string>
```

**Request Processing Flow**

TSOA handles parameter validation automatically, while controllers delegate to manager classes for business logic.

Sources: [valhalla/jawn/src/controllers/public/requestController.ts:72-84](), [valhalla/jawn/src/packages/common/result.ts]()

## API Endpoint Organization

The API is organized by domain functionality with consistent naming patterns:

### Public API Endpoints

| Domain | Controller | Key Endpoints | Purpose |
|--------|------------|---------------|---------|
| Requests | `RequestController` | `/v1/request/query`, `/v1/request/{id}` | LLM request management |
| Sessions | `SessionController` | `/v1/session/query`, `/v1/session/metrics/query` | Session tracking |
| Experiments | `ExperimentV2Controller` | `/v2/experiment`, `/v2/experiment/{id}` | A/B testing |
| Prompts | `PromptController` | `/v1/prompt/query`, `/v1/prompt/create` | Prompt management |
| Evaluators | `EvaluatorController` | `/v1/evaluator`, `/v1/evaluator/{id}` | Model evaluation |

```mermaid
graph TB
    subgraph "Core Data Endpoints"
        RequestQuery["/v1/request/query<br/>@Post RequestQueryParams"]
        RequestById["/v1/request/{requestId}<br/>@Get requestId: string"]
        SessionQuery["/v1/session/query<br/>@Post SessionQueryParams"]
    end
    
    subgraph "Management Endpoints"
        PromptCreate["/v1/prompt/create<br/>@Post CreatePromptParams"]
        ExperimentCreate["/v2/experiment/new<br/>@Post CreateExperimentParams"]
        EvaluatorCreate["/v1/evaluator<br/>@Post CreateEvaluatorParams"]
    end
    
    subgraph "Analytics Endpoints"
        SessionMetrics["/v1/session/metrics/query<br/>@Post SessionMetricsQueryParams"]
        UserMetrics["/v1/user/metrics/query<br/>@Post UserMetricsQueryParams"]
    end
```

**Public API Endpoint Structure**

Endpoints are grouped by functionality with consistent parameter patterns and HTTP methods.

Sources: [web/lib/clients/jawnTypes/public.ts:11-527](), [valhalla/jawn/src/controllers/public/requestController.ts:67](), [valhalla/jawn/src/controllers/public/sessionController.ts:67]()

## Authentication and Security

The API implements multiple authentication strategies based on endpoint access requirements:

### Security Decorators

```typescript
@Security("api_key")  // For public API endpoints
// No decorator for private endpoints (session-based)
```

### Authentication Flow

```mermaid
graph TD
    Request["Incoming Request"] --> AuthCheck{"Authentication Required?"}
    AuthCheck -->|Yes| ApiKeyAuth["@Security('api_key')"]
    AuthCheck -->|No| PublicEndpoint["Public Endpoint"]
    
    ApiKeyAuth --> ValidateKey["expressAuthentication()"]
    ValidateKey --> Success["AuthParams extracted"]
    ValidateKey --> Failure["401 Unauthorized"]
    
    Success --> Controller["Controller Method"]
    PublicEndpoint --> Controller
```

**Authentication Decision Flow**

TSOA automatically enforces authentication based on controller decorators and security definitions.

Sources: [valhalla/jawn/src/tsoa-build/public/routes.ts:60-65](), [valhalla/jawn/src/authentication.ts]()

## Generated Type Definitions

TSOA automatically generates comprehensive TypeScript definitions for all API interactions:

### Auto-Generated Files

| File | Purpose | Content |
|------|---------|---------|
| `web/lib/clients/jawnTypes/public.ts` | Frontend types for public API | Paths, operations, components |
| `web/lib/clients/jawnTypes/private.ts` | Frontend types for private API | Admin and dashboard types |
| `docs/swagger.json` | OpenAPI 3.0 specification | Complete API documentation |
| `valhalla/jawn/src/tsoa-build/public/routes.ts` | Express route handlers | Type-safe routing logic |

### Type Safety Benefits

- **Compile-time validation** of request/response types
- **Auto-completion** in IDEs for API parameters
- **Breaking change detection** when API contracts change
- **Consistent error handling** through Result types

Sources: [web/lib/clients/jawnTypes/public.ts:1-8](), [valhalla/jawn/src/tsoa-build/public/routes.ts:1-6](), [docs/swagger.json:1-10]()

---

# Page: Worker Proxy Service

# Worker Proxy Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helicone-cron/src/db/database.types.ts](helicone-cron/src/db/database.types.ts)
- [supabase/migrations/20240228041146_experiments.sql](supabase/migrations/20240228041146_experiments.sql)
- [supabase/migrations/20240412000037_legacy-prompt-removal.sql](supabase/migrations/20240412000037_legacy-prompt-removal.sql)
- [supabase/migrations/20240412000067_prompts-experiments.sql](supabase/migrations/20240412000067_prompts-experiments.sql)
- [tests/python_integration_tests.py](tests/python_integration_tests.py)
- [valhalla/jawn/src/controllers/private/logController.ts](valhalla/jawn/src/controllers/private/logController.ts)
- [valhalla/jawn/src/lib/db/database.types.ts](valhalla/jawn/src/lib/db/database.types.ts)
- [valhalla/jawn/src/lib/handlers/HandlerContext.ts](valhalla/jawn/src/lib/handlers/HandlerContext.ts)
- [worker/src/index.ts](worker/src/index.ts)
- [worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts](worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts)
- [worker/src/lib/HeliconeProxyRequest/ProxyRequestHandler.ts](worker/src/lib/HeliconeProxyRequest/ProxyRequestHandler.ts)
- [worker/src/lib/RequestWrapper.ts](worker/src/lib/RequestWrapper.ts)
- [worker/src/lib/ResponseBuilder.ts](worker/src/lib/ResponseBuilder.ts)
- [worker/src/lib/clients/PosthogClient.ts](worker/src/lib/clients/PosthogClient.ts)
- [worker/src/lib/clients/S3Client.ts](worker/src/lib/clients/S3Client.ts)
- [worker/src/lib/db/RequestResponseStore.ts](worker/src/lib/db/RequestResponseStore.ts)
- [worker/src/lib/dbLogger/DBLoggable.ts](worker/src/lib/dbLogger/DBLoggable.ts)
- [worker/src/lib/managers/AsyncLogManager.ts](worker/src/lib/managers/AsyncLogManager.ts)
- [worker/src/lib/managers/RequestResponseManager.ts](worker/src/lib/managers/RequestResponseManager.ts)
- [worker/src/lib/models/HeliconeHeaders.ts](worker/src/lib/models/HeliconeHeaders.ts)
- [worker/src/lib/models/HeliconeProxyRequest.ts](worker/src/lib/models/HeliconeProxyRequest.ts)
- [worker/src/lib/util/ReadableInterceptor.ts](worker/src/lib/util/ReadableInterceptor.ts)
- [worker/src/lib/util/cache/cacheFunctions.ts](worker/src/lib/util/cache/cacheFunctions.ts)
- [worker/src/lib/util/cache/cacheSettings.ts](worker/src/lib/util/cache/cacheSettings.ts)
- [worker/src/lib/util/constants.ts](worker/src/lib/util/constants.ts)
- [worker/src/lib/util/helpers.ts](worker/src/lib/util/helpers.ts)
- [worker/supabase/database.types.ts](worker/supabase/database.types.ts)
- [worker/wrangler.toml](worker/wrangler.toml)

</details>



The Worker Proxy Service is a Cloudflare Worker that acts as an intelligent proxy layer intercepting LLM requests from client applications. It provides transparent request/response logging, caching, rate limiting, and security features while forwarding requests to various LLM providers. The service is the primary entry point for all LLM traffic in the Helicone system.

For information about the backend data processing and storage, see [Jawn Backend Service](#4). For details about the web dashboard that displays the collected data, see [Web Frontend](#5).

## Architecture Overview

The Worker Proxy Service follows a modular architecture with clear separation between request processing, feature application, and provider communication.

**Core Architecture**

```mermaid
graph TD
    CF["Cloudflare Worker Entry Point<br/>worker/src/index.ts"]
    Router["Router System<br/>buildRouter()"]
    RequestWrapper["RequestWrapper<br/>lib/RequestWrapper.ts"]
    ProxyForwarder["ProxyForwarder<br/>lib/HeliconeProxyRequest/ProxyForwarder.ts"]
    
    subgraph "Request Processing"
        HeliconeHeaders["HeliconeHeaders<br/>lib/models/HeliconeHeaders.ts"]
        ProxyRequestMapper["HeliconeProxyRequestMapper<br/>lib/models/HeliconeProxyRequest.ts"]
        ProxyRequestHandler["ProxyRequestHandler<br/>lib/HeliconeProxyRequest/ProxyRequestHandler.ts"]
    end
    
    subgraph "Core Features"
        Cache["Cache Functions<br/>lib/util/cache/cacheFunctions.ts"]
        RateLimit["Rate Limiting<br/>lib/clients/KVRateLimiterClient.ts"]
        Security["Security Checks<br/>lib/clients/PromptSecurityClient.ts"]
    end
    
    subgraph "Logging & Storage"
        DBLoggable["DBLoggable<br/>lib/dbLogger/DBLoggable.ts"]
        Producer["HeliconeProducer<br/>lib/clients/producers/HeliconeProducer.ts"]
        S3Client["S3Client<br/>lib/clients/S3Client.ts"]
    end
    
    subgraph "External Services"
        LLMProviders["LLM Providers<br/>OpenAI, Anthropic, etc."]
        KafkaQueue["Kafka/SQS Queues"]
        CloudflareKV["Cloudflare KV<br/>CACHE_KV, RATE_LIMIT_KV"]
    end
    
    CF --> Router
    Router --> RequestWrapper
    RequestWrapper --> ProxyForwarder
    ProxyForwarder --> HeliconeHeaders
    ProxyForwarder --> ProxyRequestMapper
    ProxyRequestMapper --> ProxyRequestHandler
    
    ProxyForwarder --> Cache
    ProxyForwarder --> RateLimit
    ProxyForwarder --> Security
    
    ProxyRequestHandler --> LLMProviders
    ProxyForwarder --> DBLoggable
    DBLoggable --> Producer
    DBLoggable --> S3Client
    
    Cache --> CloudflareKV
    RateLimit --> CloudflareKV
    Producer --> KafkaQueue
```

Sources: [worker/src/index.ts:415-444](), [worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts:36-41](), [worker/src/lib/RequestWrapper.ts:43-133](), [worker/src/lib/models/HeliconeHeaders.ts:82-192]()

## Worker Types and Routing

The worker supports multiple deployment configurations through the `WORKER_TYPE` environment variable, each handling different LLM providers and use cases.

**Worker Type Routing System**

```mermaid
graph TD
    Entry["fetch() Handler<br/>index.ts:416"]
    ModifyEnv["modifyEnvBasedOnPath()<br/>index.ts:127-413"]
    BuildRouter["buildRouter()<br/>routers/routerFactory.ts"]
    
    subgraph "Worker Types"
        OpenAI["OPENAI_PROXY<br/>oai.helicone.ai"]
        Anthropic["ANTHROPIC_PROXY<br/>anthropic.helicone.ai"] 
        Gateway["GATEWAY_API<br/>gateway.helicone.ai"]
        CustomerGateway["CUSTOMER_GATEWAY<br/>custom domains"]
        HeliconeAPI["HELICONE_API<br/>api.helicone.ai"]
        GenerateAPI["GENERATE_API<br/>generate.helicone.ai"]
        VapiProxy["VAPI_PROXY<br/>VAPI integration"]
    end
    
    subgraph "Provider Gateways"
        Together["together.helicone.ai<br/>→ api.together.xyz"]
        OpenRouter["openrouter.helicone.ai<br/>→ openrouter.ai"]
        Groq["groq.helicone.ai<br/>→ api.groq.com"]
        Bedrock["bedrock.helicone.ai<br/>→ AWS Bedrock"]
        Deepinfra["deepinfra.helicone.ai<br/>→ api.deepinfra.com"]
    end
    
    Entry --> ModifyEnv
    ModifyEnv --> BuildRouter
    BuildRouter --> OpenAI
    BuildRouter --> Anthropic
    BuildRouter --> Gateway
    BuildRouter --> CustomerGateway
    BuildRouter --> HeliconeAPI
    BuildRouter --> GenerateAPI
    BuildRouter --> VapiProxy
    
    Gateway --> Together
    Gateway --> OpenRouter
    Gateway --> Groq
    Gateway --> Bedrock
    Gateway --> Deepinfra
```

Sources: [worker/src/index.ts:126-413](), [worker/wrangler.toml:47-108]()

## Request Processing Pipeline

The worker processes each request through a standardized pipeline that applies logging, security, caching, and rate limiting features before forwarding to providers.

**Request Flow Pipeline**

```mermaid
sequenceDiagram
    participant Client
    participant Worker as "Cloudflare Worker"
    participant RequestWrapper as "RequestWrapper"
    participant ProxyForwarder as "ProxyForwarder"
    participant Cache as "getCachedResponse()"
    participant Security as "checkPromptSecurity()"
    participant RateLimit as "checkRateLimit()"
    participant Provider as "LLM Provider"
    participant Logger as "DBLoggable.log()"
    
    Client->>Worker: HTTP Request
    Worker->>RequestWrapper: RequestWrapper.create()
    RequestWrapper->>RequestWrapper: modifyEnvBasedOnPath()
    RequestWrapper->>ProxyForwarder: proxyForwarder()
    
    ProxyForwarder->>Cache: Check cache if enabled
    alt Cache Hit
        Cache-->>ProxyForwarder: Return cached response
        ProxyForwarder->>Logger: Log cache hit
        ProxyForwarder-->>Client: Return cached response
    else Cache Miss
        ProxyForwarder->>Security: checkPromptSecurity() if enabled
        alt Threat Detected
            Security-->>ProxyForwarder: Block request
            ProxyForwarder-->>Client: 400 Threat Detected
        else Safe Request
            ProxyForwarder->>RateLimit: checkRateLimit() if configured
            alt Rate Limited
                RateLimit-->>ProxyForwarder: Rate limit exceeded
                ProxyForwarder-->>Client: 429 Rate Limited
            else Within Limits
                ProxyForwarder->>Provider: Forward request
                Provider-->>ProxyForwarder: Provider response
                ProxyForwarder->>Cache: saveToCache() if enabled
                ProxyForwarder->>Logger: Log request/response
                ProxyForwarder-->>Client: Return response
            end
        end
    end
```

Sources: [worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts:36-436](), [worker/src/lib/RequestWrapper.ts:185-197](), [worker/src/lib/util/cache/cacheFunctions.ts:116-184]()

## Core Features

### Response Caching

The worker implements intelligent response caching using Cloudflare KV storage with bucket-based distribution and configurable TTL.

| Feature | Implementation | Configuration Headers |
|---------|---------------|----------------------|
| Cache Key Generation | `kvKeyFromRequest()` with request hash | `Helicone-Cache-Enabled` |
| Bucket Distribution | Multiple cache entries per request | `Helicone-Cache-Bucket-Max-Size` |
| TTL Control | Configurable expiration | `Helicone-Cache-Control` |
| Cache Seeding | Deterministic cache keys | `Helicone-Cache-Seed` |

**Cache Implementation Classes:**
- `getCachedResponse()` - Cache retrieval logic
- `saveToCache()` - Cache storage with backoff retry
- `kvKeyFromRequest()` - Deterministic key generation

Sources: [worker/src/lib/util/cache/cacheFunctions.ts:18-115](), [worker/src/lib/util/cache/cacheSettings.ts]()

### Rate Limiting

Rate limiting uses Cloudflare KV and Durable Objects for distributed counter management with multiple quota types.

| Quota Type | Implementation | Storage |
|------------|---------------|---------|
| Request Count | `checkRateLimit()` | `RATE_LIMIT_KV` |
| Token Usage | Cost-based limiting | `InMemoryRateLimiter` DO |
| Time Windows | Sliding/fixed windows | KV with TTL |
| User-specific | Per-user quotas | Property-based keys |

**Rate Limit Classes:**
- `InMemoryRateLimiter` - Durable Object for counters
- `checkRateLimit()` - Quota verification
- `updateRateLimitCounter()` - Counter updates
- `RateLimitManager` - Policy management

Sources: [worker/src/lib/clients/KVRateLimiterClient.ts](), [worker/wrangler.toml:11-13]()

### Request Logging

All requests are logged asynchronously through a multi-stage pipeline supporting both real-time and batch processing.

**Logging Architecture:**

```mermaid
graph LR
    DBLoggable["DBLoggable<br/>lib/dbLogger/DBLoggable.ts"]
    Producer["HeliconeProducer<br/>lib/clients/producers/HeliconeProducer.ts"]
    S3["S3Client<br/>lib/clients/S3Client.ts"]
    
    subgraph "Message Queues"
        Kafka["Kafka<br/>UPSTASH_KAFKA_URL"]
        SQS["AWS SQS<br/>REQUEST_LOGS_QUEUE_URL"]
    end
    
    subgraph "Storage"
        S3Storage["S3/MinIO<br/>Request/Response Bodies"]
        ClickHouse["ClickHouse<br/>Analytics Data"]
        PostgreSQL["PostgreSQL<br/>Metadata"]
    end
    
    DBLoggable --> Producer
    DBLoggable --> S3
    Producer --> Kafka
    Producer --> SQS
    S3 --> S3Storage
    
    Producer -.-> ClickHouse
    Producer -.-> PostgreSQL
```

**Logging Data Flow:**
1. `DBLoggable.log()` - Initiates logging process
2. `HeliconeProducer.sendMessage()` - Queues message for processing
3. `RequestResponseManager.storeRequestResponseRaw()` - Stores raw bodies in S3
4. Asynchronous processing by [Jawn Backend Service](#4)

Sources: [worker/src/lib/dbLogger/DBLoggable.ts:522-603](), [worker/src/lib/clients/producers/HeliconeProducer.ts](), [worker/src/lib/managers/RequestResponseManager.ts:23-47]()

## Environment Configuration

The worker supports multi-region deployment with environment-specific configuration through the `Env` interface.

**Core Environment Variables:**

| Category | Variables | Purpose |
|----------|-----------|---------|
| Database | `SUPABASE_URL`, `CLICKHOUSE_HOST` | Data storage connections |
| Queue | `UPSTASH_KAFKA_URL`, `REQUEST_LOGS_QUEUE_URL` | Message queue configuration |
| Storage | `S3_ENDPOINT`, `S3_BUCKET_NAME` | Request/response body storage |
| KV | `CACHE_KV`, `RATE_LIMIT_KV`, `SECURE_CACHE` | Cloudflare KV namespaces |
| Security | `PROMPTARMOR_API_KEY`, `RESEND_API_KEY` | External service integrations |

**Multi-Region Support:**

The worker automatically switches configuration based on request region using the `isEU()` method and `EU_*` prefixed environment variables.

```mermaid
graph TD
    Request["Incoming Request"]
    EUCheck["RequestWrapper.isEU()<br/>Check host/auth token"]
    
    subgraph "US Configuration"
        USSupabase["SUPABASE_URL"]
        USClickhouse["CLICKHOUSE_HOST"] 
        USKafka["UPSTASH_KAFKA_URL"]
        USS3["S3_BUCKET_NAME"]
    end
    
    subgraph "EU Configuration"  
        EUSupabase["EU_SUPABASE_URL"]
        EUClickhouse["EU_CLICKHOUSE_HOST"]
        EUKafka["EU_UPSTASH_KAFKA_URL"] 
        EUS3["EU_S3_BUCKET_NAME"]
    end
    
    Request --> EUCheck
    EUCheck -->|"EU request"| EUSupabase
    EUCheck -->|"EU request"| EUClickhouse
    EUCheck -->|"EU request"| EUKafka
    EUCheck -->|"EU request"| EUS3
    
    EUCheck -->|"US request"| USSupabase
    EUCheck -->|"US request"| USClickhouse
    EUCheck -->|"US request"| USKafka
    EUCheck -->|"US request"| USS3
```

Sources: [worker/src/index.ts:19-105](), [worker/src/lib/RequestWrapper.ts:268-274](), [worker/src/index.ts:134-153]()

## Deployment and Scaling

### Worker Configuration

The worker is deployed using Wrangler with environment-specific bindings for KV namespaces, Durable Objects, and scheduled triggers.

**Wrangler Configuration:**
- **Durable Objects**: `InMemoryRateLimiter` for distributed rate limiting
- **KV Namespaces**: Separate namespaces for cache, rate limits, and secure storage
- **Cron Triggers**: Scheduled tasks for alerts and reports
- **Custom Domains**: Provider-specific subdomains with SSL termination

**Scheduled Functions:**

| Cron Schedule | Function | Purpose |
|---------------|----------|---------|
| `* * * * *` | `AlertManager.checkAlerts()` | Real-time alert monitoring |
| `0 * * * *` | Loop user updates | User data synchronization |
| `0 10 * * mon` | `ReportManager.sendReports()` | Weekly report generation |

Sources: [worker/wrangler.toml:1-220](), [worker/src/index.ts:451-544]()

### Provider Integration

The worker supports multiple LLM providers through a unified gateway interface with provider-specific URL mapping and authentication handling.

**Supported Providers:**
- **OpenAI**: Direct proxy with streaming support
- **Anthropic**: Native API integration
- **AWS Bedrock**: SigV4 authentication with region routing
- **Groq, Together, OpenRouter**: Gateway proxy with URL rewriting
- **Custom Providers**: Customer-specific gateway configurations

Each provider integration handles authentication, request transformation, and response processing while maintaining consistent logging and feature application across all providers.

Sources: [worker/src/index.ts:159-396](), [worker/src/lib/RequestWrapper.ts:345-436](), [worker/src/lib/models/HeliconeProxyRequest.ts:61-68]()

---

# Page: Jawn Backend Service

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

# Page: Web Frontend

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/components/shared/authHeader.tsx](web/components/shared/authHeader.tsx)
- [web/components/shared/themed/themedDropdown.tsx](web/components/shared/themed/themedDropdown.tsx)
- [web/components/shared/themed/themedNumberDropdown.tsx](web/components/shared/themed/themedNumberDropdown.tsx)
- [web/components/shared/themed/themedTextDropDown.tsx](web/components/shared/themed/themedTextDropDown.tsx)
- [web/components/templates/dashboard/dashboardPage.tsx](web/components/templates/dashboard/dashboardPage.tsx)
- [web/components/templates/dashboard/saveFilterButton.tsx](web/components/templates/dashboard/saveFilterButton.tsx)
- [web/components/templates/dashboard/useDashboardPage.tsx](web/components/templates/dashboard/useDashboardPage.tsx)
- [web/components/templates/users/usersPage.tsx](web/components/templates/users/usersPage.tsx)
- [web/lib/hashClient.ts](web/lib/hashClient.ts)
- [web/pages/_document.tsx](web/pages/_document.tsx)
- [web/pages/dashboard.tsx](web/pages/dashboard.tsx)
- [web/pages/index.tsx](web/pages/index.tsx)
- [web/pages/requests.tsx](web/pages/requests.tsx)
- [web/public/sitemap-0.xml](web/public/sitemap-0.xml)
- [web/services/hooks/organization_layout.ts](web/services/hooks/organization_layout.ts)
- [web/services/hooks/requests.tsx](web/services/hooks/requests.tsx)

</details>



The Web Frontend is a Next.js application that provides the primary user interface for the Helicone observability platform. It serves as the main dashboard and management console where users can view LLM request analytics, manage organizations, configure settings, and interact with various observability features.

This document covers the client-side web application architecture, core pages, data management patterns, and UI component system. For backend API integration details, see [Jawn Backend Service](#4). For authentication and user management specifics, see [Authentication & Organizations](#5.2).

## Architecture Overview

The Web Frontend follows a typical Next.js application structure with server-side rendering, API routes, and a component-based architecture. It communicates with the Jawn backend service and integrates with the authentication system.

**Frontend Architecture**
```mermaid
graph TB
    subgraph "Next.js Application"
        Pages["`**Pages**
        /pages/dashboard.tsx
        /pages/requests.tsx
        /pages/index.tsx`"]
        
        Templates["`**Templates**
        dashboardPage.tsx
        RequestsPage.tsx
        usersPage.tsx`"]
        
        Components["`**Shared Components**
        authHeader.tsx
        themedDropdown.tsx
        themedTable.tsx`"]
        
        Hooks["`**Service Hooks**
        requests.tsx
        dashboard hooks
        organization_layout.ts`"]
    end
    
    subgraph "Data Layer"
        JawnClient["`**Jawn Client**
        getJawnClient()
        $JAWN_API`"]
        
        ReactQuery["`**React Query**
        useQuery()
        caching layer`"]
        
        FilterStore["`**Filter Store**
        useFilterStore()
        filterContext`"]
    end
    
    subgraph "External Services"
        JawnAPI["`**Jawn Backend**
        /v1/request/*
        /v1/organization/*`"]
        
        AuthService["`**Authentication**
        user sessions
        org context`"]
    end
    
    Pages --> Templates
    Templates --> Components
    Templates --> Hooks
    Hooks --> JawnClient
    Hooks --> ReactQuery
    Components --> FilterStore
    
    JawnClient --> JawnAPI
    Hooks --> AuthService
```

Sources: [web/pages/dashboard.tsx:1-34](), [web/components/templates/dashboard/dashboardPage.tsx:1-814](), [web/services/hooks/requests.tsx:1-390](), [web/services/hooks/organization_layout.ts:1-54]()

## Core Pages and Components

The frontend is organized around several key pages that correspond to major features of the platform. Each page follows a consistent pattern of using templates, hooks for data management, and shared components.

**Page Component Hierarchy**
```mermaid
graph TB
    subgraph "Page Routes"
        IndexPage["`**index.tsx**
        Home → signin redirect`"]
        
        DashboardPage["`**dashboard.tsx**
        Dashboard wrapper`"]
        
        RequestsPage["`**requests.tsx**
        Requests listing`"]
        
        UsersPage["`**users.tsx**
        User metrics`"]
    end
    
    subgraph "Template Components"
        DashboardTemplate["`**dashboardPage.tsx**
        useDashboardPage()
        MetricsPanel
        ResponsiveGridLayout`"]
        
        RequestsTemplate["`**RequestsPage.tsx**
        useGetRequestsWithBodies()
        ThemedTable`"]
        
        UsersTemplate["`**usersPage.tsx**
        useUsers()
        UserMetrics`"]
    end
    
    subgraph "Shared Components"
        AuthLayout["`**AuthLayout**
        navigation
        organization context`"]
        
        AuthHeader["`**authHeader.tsx**
        breadcrumbs
        actions`"]
        
        ThemedComponents["`**Themed UI**
        themedDropdown.tsx
        themedTable.tsx
        themedModal.tsx`"]
    end
    
    DashboardPage --> DashboardTemplate
    RequestsPage --> RequestsTemplate
    UsersPage --> UsersTemplate
    
    DashboardTemplate --> AuthLayout
    RequestsTemplate --> AuthLayout
    UsersTemplate --> AuthLayout
    
    DashboardTemplate --> AuthHeader
    RequestsTemplate --> AuthHeader
    UsersTemplate --> AuthHeader
    
    DashboardTemplate --> ThemedComponents
    RequestsTemplate --> ThemedComponents
    UsersTemplate --> ThemedComponents
```

### Dashboard Page

The dashboard serves as the primary analytics interface, displaying metrics, charts, and key performance indicators for LLM requests. It uses a responsive grid layout with multiple panels showing different aspects of the data.

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `DashboardPage` | Main dashboard container | Grid layout, time filtering, live updates |
| `useDashboardPage` | Data management hook | Metrics aggregation, over-time data |
| `MetricsPanel` | Individual metric display | Cost, requests, tokens, latency |
| `ResponsiveGridLayout` | Layout system | Drag-and-drop, responsive breakpoints |

The dashboard implements a sophisticated data fetching pattern using multiple hooks for different metric types:

```typescript
const { metrics, overTimeData, isAnyLoading, refetch } = useDashboardPage({
  timeFilter,
  timeZoneDifference,
  dbIncrement,
  isLive,
});
```

Sources: [web/components/templates/dashboard/dashboardPage.tsx:64-814](), [web/components/templates/dashboard/useDashboardPage.tsx:1-268](), [web/pages/dashboard.tsx:1-34]()

### Requests Page

The requests page provides a detailed view of individual LLM requests with advanced filtering, sorting, and pagination capabilities. It displays request/response bodies, metadata, and allows for detailed analysis.

Sources: [web/pages/requests.tsx:1-112](), [web/services/hooks/requests.tsx:1-390]()

### Users Page

The users page shows user metrics and analytics, with support for free tier limitations and upgrade prompts. It uses a tabbed interface to separate user listings from detailed metrics.

Sources: [web/components/templates/users/usersPage.tsx:1-311]()

## Data Management and Hooks

The frontend uses a comprehensive data management system built on React Query for caching and state management, with custom hooks that encapsulate business logic and API calls.

**Data Flow Architecture**
```mermaid
graph TB
    subgraph "React Components"
        DashboardComp["`**DashboardPage**
        user interactions
        time filters`"]
        
        RequestsComp["`**RequestsPage**
        pagination
        filtering`"]
    end
    
    subgraph "Custom Hooks Layer"
        UseDashboard["`**useDashboardPage**
        useBackendMetricCall()
        metrics aggregation`"]
        
        UseRequests["`**useGetRequestsWithBodies**
        useQuery()
        request processing`"]
        
        UseOrganization["`**useOrganizationLayout**
        organization data
        filter management`"]
    end
    
    subgraph "Data Processing"
        RequestCache["`**requestBodyCache**
        Map<string, RequestBodyContent>
        size limit: 10,000`"]
        
        FilterStore["`**useFilterStore**
        filter state
        toFilterNode()`"]
        
        ReactQueryCache["`**React Query Cache**
        automatic caching
        refetch strategies`"]
    end
    
    subgraph "API Layer"
        JawnAPI["`**$JAWN_API**
        POST /v1/request/query-clickhouse
        GET /v1/request/{requestId}`"]
        
        MetricsAPI["`**Metrics Endpoints**
        /api/metrics/costOverTime
        /api/metrics/requestOverTime`"]
    end
    
    DashboardComp --> UseDashboard
    RequestsComp --> UseRequests
    
    UseDashboard --> ReactQueryCache
    UseRequests --> RequestCache
    UseRequests --> ReactQueryCache
    
    UseDashboard --> MetricsAPI
    UseRequests --> JawnAPI
    UseOrganization --> JawnAPI
    
    FilterStore --> UseDashboard
    FilterStore --> UseRequests
```

### Request Body Caching

The application implements sophisticated request body caching to optimize performance when fetching large request/response payloads:

```typescript
const requestBodyCache = new Map<string, RequestBodyContent>();

// Cache with size limit protection
requestBodyCache.set(request.request_id, content);
if (requestBodyCache.size > 10_000) {
  requestBodyCache.clear();
}
```

This caching system is used in [web/services/hooks/requests.tsx:53-186]() to avoid redundant fetches of signed URLs containing request bodies.

### Hook Patterns

The application follows consistent patterns for data management hooks:

1. **Backend Metric Calls**: Use `useBackendMetricCall` for time-series data
2. **Query Hooks**: Use React Query's `useQuery` for standard API calls  
3. **Filter Integration**: Hooks accept filter parameters and integrate with the filter store
4. **Live Updates**: Support for real-time data updates with configurable intervals

Sources: [web/services/hooks/requests.tsx:1-390](), [web/components/templates/dashboard/useDashboardPage.tsx:65-268](), [web/services/hooks/organization_layout.ts:1-54]()

## Authentication & Navigation

The frontend implements a comprehensive authentication and navigation system centered around organization context and user permissions.

**Authentication Flow**
```mermaid
graph TB
    subgraph "Route Protection"
        IndexRoute["`**index.tsx**
        getServerSideProps
        redirect to /signin`"]
        
        AuthLayout["`**AuthLayout**
        user context
        organization context`"]
        
        ProtectedPages["`**Protected Pages**
        dashboard.tsx
        requests.tsx
        users.tsx`"]
    end
    
    subgraph "Context Providers"
        OrgContext["`**useOrg()**
        currentOrg
        organization switching`"]
        
        UserSession["`**User Session**
        HeliconeUser
        authentication state`"]
        
        FilterContext["`**useFilterStore()**
        global filter state
        filter persistence`"]
    end
    
    subgraph "Navigation Components"
        AuthHeader["`**AuthHeader**
        breadcrumbs
        page actions`"]
        
        Sidebar["`**Navigation**
        organization selector
        feature access`"]
        
        UpgradeModal["`**UpgradeProModal**
        tier limitations
        upgrade prompts`"]
    end
    
    IndexRoute --> AuthLayout
    AuthLayout --> ProtectedPages
    
    AuthLayout --> OrgContext
    AuthLayout --> UserSession
    
    ProtectedPages --> AuthHeader
    ProtectedPages --> FilterContext
    
    AuthHeader --> Sidebar
    OrgContext --> UpgradeModal
```

### Organization Context

The application heavily relies on organization context for data scoping and permissions:

```typescript
const orgContext = useOrg();
const jawn = getJawnClient(orgContext?.currentOrg?.id);
```

This pattern ensures all API calls are scoped to the current organization and handles organization switching seamlessly.

### Route Protection

Pages implement server-side props to handle authentication redirects:

```typescript
export const getServerSideProps = async (context: GetServerSidePropsContext) => {
  return {
    redirect: {
      destination: "/signin",
      permanent: false,
    },
  };
};
```

Sources: [web/pages/index.tsx:22-31](), [web/components/shared/authHeader.tsx:1-61]()

## UI Component System

The frontend implements a comprehensive themed component system that provides consistent styling and behavior across the application.

### Themed Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `ThemedDropdown` | Select inputs | Categories, search, custom options |
| `ThemedTextDropDown` | Text input with suggestions | Smart/raw modes, async search |
| `ThemedNumberDropdown` | Numeric value selection | Predefined options, custom input |
| `ThemedTable` | Data tables | Sorting, filtering, pagination |
| `ThemedModal` | Modal dialogs | Consistent styling, accessibility |

### Component Patterns

The themed components follow consistent patterns:

1. **Dual Mode Support**: Many components support both "smart" (dropdown) and "raw" (input) modes
2. **Async Integration**: Components support async data fetching and search
3. **Accessibility**: Full keyboard navigation and screen reader support
4. **Dark Mode**: Comprehensive dark mode support throughout

### Advanced Dropdown Features

The dropdown components implement sophisticated features like category filtering:

```typescript
const filteredOptions = Array.from(new Set([...parentOptions, query]))
  .filter(Boolean)
  .sort()
  .filter((option) => option.toLowerCase().includes(query.toLowerCase()));
```

This pattern is used across multiple dropdown components to provide flexible, searchable interfaces.

Sources: [web/components/shared/themed/themedDropdown.tsx:1-226](), [web/components/shared/themed/themedTextDropDown.tsx:1-115](), [web/components/shared/themed/themedNumberDropdown.tsx:1-101]()

The Web Frontend serves as the primary interface for the Helicone platform, providing comprehensive observability and management capabilities through a well-structured Next.js application with sophisticated data management, authentication, and UI component systems.

---

# Page: Dashboard & Analytics

# Dashboard & Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [supabase/migrations/20230422181609_properties-rewrite.sql](supabase/migrations/20230422181609_properties-rewrite.sql)
- [valhalla/jawn/src/lib/stores/request/request.ts](valhalla/jawn/src/lib/stores/request/request.ts)
- [valhalla/jawn/src/managers/request/RequestManager.ts](valhalla/jawn/src/managers/request/RequestManager.ts)
- [web/components/shared/authHeader.tsx](web/components/shared/authHeader.tsx)
- [web/components/shared/themed/themedDropdown.tsx](web/components/shared/themed/themedDropdown.tsx)
- [web/components/shared/themed/themedNumberDropdown.tsx](web/components/shared/themed/themedNumberDropdown.tsx)
- [web/components/shared/themed/themedTextDropDown.tsx](web/components/shared/themed/themedTextDropDown.tsx)
- [web/components/templates/dashboard/dashboardPage.tsx](web/components/templates/dashboard/dashboardPage.tsx)
- [web/components/templates/dashboard/saveFilterButton.tsx](web/components/templates/dashboard/saveFilterButton.tsx)
- [web/components/templates/dashboard/useDashboardPage.tsx](web/components/templates/dashboard/useDashboardPage.tsx)
- [web/components/templates/users/usersPage.tsx](web/components/templates/users/usersPage.tsx)
- [web/lib/api/properties/properties.ts](web/lib/api/properties/properties.ts)
- [web/lib/api/properties/propertyParams.ts](web/lib/api/properties/propertyParams.ts)
- [web/lib/api/request/request.ts](web/lib/api/request/request.ts)
- [web/pages/_document.tsx](web/pages/_document.tsx)
- [web/pages/api/properties/[property]/params.ts](web/pages/api/properties/[property]/params.ts)
- [web/pages/requests.tsx](web/pages/requests.tsx)
- [web/public/sitemap-0.xml](web/public/sitemap-0.xml)
- [web/services/hooks/organization_layout.ts](web/services/hooks/organization_layout.ts)
- [web/services/hooks/requests.tsx](web/services/hooks/requests.tsx)
- [web/services/lib/propertyParams.ts](web/services/lib/propertyParams.ts)

</details>



This document covers Helicone's main dashboard interface and analytics system, which provides comprehensive observability and metrics visualization for LLM requests and usage patterns. The dashboard aggregates data from multiple storage systems to present real-time and historical analytics through a configurable panel-based interface.

For information about the underlying request data storage and retrieval, see [Request Observability](#6). For session tracking and conversation analysis, see [Sessions & Tracing](#7).

## Purpose and Scope

The Dashboard & Analytics system encompasses:
- Main dashboard interface with customizable metric panels
- Real-time and historical data visualization
- Advanced filtering and querying capabilities  
- Cost, latency, token usage, and error analytics
- Geographic distribution and threat monitoring
- Live data refresh and caching mechanisms

## Dashboard Architecture Overview

The dashboard follows a layered architecture with React components, data hooks, and backend services working together to provide comprehensive analytics.

```mermaid
graph TB
    subgraph "Frontend Layer"
        DP["DashboardPage"]
        UDP["useDashboardPage"]
        MP["MetricsPanel"]
        FC["FilterComponents"]
    end
    
    subgraph "Data Layer"  
        BM["BackendMetricsCall"]
        REQ["useGetRequests"]
        MOD["useModels"]
    end
    
    subgraph "Backend Services"
        RM["RequestManager"]
        RS["RequestStore"]
        API["Metrics APIs"]
    end
    
    subgraph "Storage"
        PG["PostgreSQL"]
        CH["ClickHouse"] 
        S3["S3"]
    end
    
    DP --> UDP
    DP --> MP
    DP --> FC
    UDP --> BM 
    UDP --> REQ
    UDP --> MOD
    BM --> API
    REQ --> RM
    API --> RS
    RM --> PG
    RS --> CH
    RS --> S3
```

**Dashboard Component Flow**
The dashboard uses a grid-based layout system with responsive panels that fetch data through specialized hooks and display metrics through reusable components.

Sources: [web/components/templates/dashboard/dashboardPage.tsx:1-814](), [web/components/templates/dashboard/useDashboardPage.tsx:1-268]()

## Core Components

### DashboardPage Component

The `DashboardPage` component serves as the main container orchestrating the entire dashboard interface.

```mermaid
graph TD
    DP["DashboardPage"] --> TF["TimeFilter"]
    DP --> GL["ResponsiveGridLayout"]
    DP --> AH["AuthHeader"]
    GL --> MP1["MetricsPanel[]"]
    GL --> SC["StyledAreaChart"]
    GL --> CP["CountryPanel"]
    GL --> SP["ScoresPanel"]
    GL --> QG["QuantilesGraph"]
    TF --> UDP["useDashboardPage"]
    UDP --> BM["BackendMetricsCall"]
    UDP --> OM["overTimeData"]
    UDP --> M["metrics"]
```

**Key Responsibilities:**
- Grid layout management with `ResponsiveGridLayout`
- Time filter handling and URL parameter synchronization
- Mock data display for onboarding users
- Real-time data refresh coordination
- Panel configuration and responsive breakpoints

Sources: [web/components/templates/dashboard/dashboardPage.tsx:52-814](), [web/components/templates/dashboard/gridLayouts.ts]()

### useDashboardPage Hook

The `useDashboardPage` hook centralizes all dashboard data fetching logic using the backend metrics system.

| Data Category | Endpoints | Purpose |
|---------------|-----------|---------|
| `overTimeData` | `/api/metrics/*OverTime` | Time-series data for charts |
| `metrics` | `/api/metrics/total*`, `/api/metrics/average*` | Aggregate metrics |
| `models` | `useModels` hook | Top model usage statistics |

```mermaid
graph LR
    UDP["useDashboardPage"] --> OM["overTimeData"]
    UDP --> M["metrics"] 
    UDP --> MOD["models"]
    OM --> TOK["promptTokensOverTime"]
    OM --> ERR["errors"]
    OM --> REQ["requests"]
    OM --> CST["costs"]
    OM --> LAT["latency"]
    OM --> USR["users"]
    OM --> TTF["timeToFirstToken"]
    OM --> THR["threats"]
    M --> TC["totalCost"]
    M --> TR["totalRequests"]
    M --> AL["averageLatency"]
    M --> ATR["averageTokensPerRequest"]
    M --> AU["activeUsers"]
    M --> ATF["averageTimeToFirstToken"]
    M --> TT["totalThreats"]
```

**Backend Integration Pattern:**
Each metric uses `useBackendMetricCall` with standardized parameters including `timeFilter`, `userFilters`, `dbIncrement`, and `timeZoneDifference`.

Sources: [web/components/templates/dashboard/useDashboardPage.tsx:65-267](), [web/services/hooks/useBackendFunction.ts]()

## Data Flow Architecture

The dashboard implements a sophisticated data flow from multiple storage systems through the backend to the frontend components.

```mermaid
sequenceDiagram
    participant DP as "DashboardPage"
    participant UDP as "useDashboardPage"  
    participant BM as "BackendMetricsCall"
    participant API as "Metrics API"
    participant CH as "ClickHouse"
    participant PG as "PostgreSQL"
    participant S3 as "S3"
    
    DP->>UDP: "Initialize with timeFilter"
    UDP->>BM: "Fetch metrics with params"
    BM->>API: "POST /api/metrics/*"
    
    par Analytics Data
        API->>CH: "Query time-series data"
        CH-->>API: "Return aggregated metrics"
    and Request Data  
        API->>PG: "Query metadata"
        PG-->>API: "Return request details"
    and Large Payloads
        API->>S3: "Fetch request bodies"
        S3-->>API: "Return signed URLs"
    end
    
    API-->>BM: "Return processed data"
    BM-->>UDP: "Cache and transform"
    UDP-->>DP: "Provide reactive data"
    DP->>DP: "Render panels"
```

**Caching Strategy:**
The system implements multiple caching layers including React Query caching, KV cache for individual requests, and request body caching with size limits.

Sources: [web/services/hooks/useBackendFunction.tsx](), [valhalla/jawn/src/managers/request/RequestManager.ts:53-80](), [web/services/hooks/requests.tsx:53-94]()

## Analytics Panels System

The dashboard uses a responsive grid system with specialized panels for different metric categories.

### Panel Configuration

```mermaid
graph TD
    GL["ResponsiveGridLayout"] --> BP["Breakpoints"]
    GL --> GC["GridCols"]
    GL --> IL["INITIAL_LAYOUT"]
    GL --> SL["SMALL_LAYOUT"]
    
    BP --> LG["lg: 1200px"]
    BP --> MD["md: 996px"] 
    BP --> SM["sm: 600px"]
    BP --> XS["xs: 360px"]
    
    GC --> L12["lg: 12 cols"]
    GC --> M12["md: 12 cols"]
    GC --> S12["sm: 12 cols"]
    GC --> X4["xs: 4 cols"]
```

**Panel Types:**

| Panel Type | Component | Data Source | Visualization |
|------------|-----------|-------------|---------------|
| Metrics | `MetricsPanel` | `metricsData` | Key performance indicators |
| Requests | `AreaChart` | `flattenedOverTime` | Success/error over time |
| Errors | `BarList` | `accumulatedStatusCounts` | Error distribution |
| Models | `BarList` | `models.data` | Top model usage |
| Costs | `BarChart` | `overTimeData.costs` | Cost over time |
| Latency | `AreaChart` | `overTimeData.latency` | Response time trends |
| Geographic | `CountryPanel` | Custom API | Geographic distribution |
| Scores | `ScoresPanel` | Scoring system | Quality metrics |

Sources: [web/components/templates/dashboard/dashboardPage.tsx:154-778](), [web/components/templates/dashboard/gridLayouts.ts]()

### Real-time Updates

The dashboard supports live data refresh through the `isLive` toggle mechanism.

```mermaid
stateDiagram-v2
    [*] --> Static
    Static --> Live: "Toggle isLive=true"
    Live --> Static: "Toggle isLive=false"
    
    state Live {
        [*] --> FetchData
        FetchData --> WaitInterval: "Data received"
        WaitInterval --> FetchData: "1-2 second interval"
    }
    
    state Static {
        [*] --> CachedData
        CachedData --> ManualRefresh: "User clicks refresh"
        ManualRefresh --> CachedData: "Data updated"
    }
```

**Live Mode Implementation:**
- Automatic refresh intervals (1-2 seconds) for all metrics
- Synchronized updates across all panels
- Loading state management with `isAnyLoading` aggregation
- Demo tier users automatically get live mode enabled

Sources: [web/components/templates/dashboard/dashboardPage.tsx:123-129](), [web/components/templates/dashboard/useDashboardPage.tsx:118-120]()

## Filtering and Querying System

The dashboard integrates with Helicone's advanced filtering system to enable sophisticated data analysis.

### Filter Integration Architecture

```mermaid
graph TB
    FS["FilterStore"] --> FN["toFilterNode"]
    FN --> UDP["useDashboardPage"]
    UDP --> BM["BackendMetricsCall"]
    BM --> API["Metrics APIs"]
    API --> CH_F["buildFilterWithAuthClickHouse"]
    CH_F --> CH_Q["ClickHouse Queries"]
    
    TH["ThemedTableHeader"] --> TF["TimeFilter"]
    TF --> UDP
    
    SP["SearchParams"] --> CF["CustomFilters"]
    CF --> FS
```

**Filter Processing Flow:**
1. User interactions update `FilterStore` state
2. `toFilterNode` converts UI filters to query filters  
3. Backend APIs apply authorization and build ClickHouse queries
4. Results are filtered and aggregated before returning to UI

### Time Filtering

The dashboard provides comprehensive time filtering capabilities:

```mermaid
graph LR
    TF["TimeFilter"] --> PT["Predefined"]
    TF --> CT["Custom"]
    
    PT --> M1["1 minute"]
    PT --> H1["1 hour"] 
    PT --> H24["24 hours"]
    PT --> D7["7 days"]
    PT --> D30["30 days"]
    
    CT --> CS["Custom Start"]
    CT --> CE["Custom End"]
    CT --> URL["URL Serialization"]
```

**Time Filter Implementation:**
- URL parameter synchronization with `t` query parameter
- Custom date range support with `custom_start_end` format
- Automatic time increment calculation for appropriate granularity
- Timezone offset handling for accurate local time display

Sources: [web/components/templates/dashboard/dashboardPage.tsx:75-107](), [web/lib/timeCalculations/constants.ts]()

## Request Data Management

The dashboard integrates deeply with the request management system to provide detailed observability data.

### Request Data Flow

```mermaid
graph TB
    REQ_API["Request APIs"] --> RM["RequestManager"]
    RM --> CH_Q["ClickHouse Queries"]
    RM --> PG_Q["PostgreSQL Queries"] 
    RM --> S3_C["S3 Client"]
    
    CH_Q --> RRR["request_response_rmt"]
    PG_Q --> R_T["request table"]
    PG_Q --> RES_T["response table"]
    S3_C --> SU["Signed URLs"]
    
    RM --> RC["Request Caching"]
    RC --> KV["KV Cache"]
    RC --> RBC["RequestBodyCache"]
```

**Data Storage Strategy:**
- **ClickHouse**: Analytics data, aggregations, time-series queries
- **PostgreSQL**: Transactional data, relationships, metadata  
- **S3**: Large request/response bodies with signed URL access
- **Caching**: Multi-layer caching for performance optimization

### Request Body Handling

The system implements sophisticated request body management for large payloads:

```mermaid
graph LR
    RB["Request Body"] --> SC["Size Check"]
    SC --> L["< 1MB"]
    SC --> XL["> 1MB"]
    
    L --> PG_S["PostgreSQL Storage"]
    XL --> S3_S["S3 Storage"]  
    S3_S --> SU["Signed URLs"]
    SU --> FC["Frontend Cache"]
    FC --> RBC["RequestBodyCache"]
```

**Cache Management:**
- `RequestBodyCache` with 10,000 item limit
- Automatic cache clearing when size limits exceeded
- Asset URL caching for image and file attachments
- KV cache for individual request metadata (24 hour TTL)

Sources: [web/services/hooks/requests.tsx:125-186](), [valhalla/jawn/src/managers/request/RequestManager.ts:73-81](), [valhalla/jawn/src/lib/stores/request/request.ts:299-367]()

## Backend Service Integration

The dashboard relies on multiple backend services coordinated through the Jawn service layer.

### Service Architecture

```mermaid
graph TB
    subgraph "Jawn Services"
        RM["RequestManager"]
        SM["ScoreManager"] 
        MM["MetricsManager"]
    end
    
    subgraph "Data Stores"
        VRS["VersionedRequestStore"]
        SS["ScoreStore"]
        MS["MetricsStore"]
    end
    
    subgraph "External Services"
        S3C["S3Client"]
        KVC["KVCache"]
    end
    
    RM --> VRS
    RM --> S3C
    RM --> KVC
    SM --> SS
    MM --> MS
    
    VRS --> PG["PostgreSQL"]
    SS --> PG
    MS --> CH["ClickHouse"]
```

**Service Responsibilities:**
- `RequestManager`: Request CRUD operations, filtering, asset management
- `ScoreManager`: Quality metrics and feedback scoring  
- `MetricsManager`: Aggregation queries and analytics calculations
- Shared caching and storage client management

### API Endpoint Structure

The dashboard consumes a standardized set of metrics endpoints:

| Endpoint Pattern | Purpose | Return Type |
|------------------|---------|-------------|
| `/api/metrics/total*` | Aggregate totals | `Result<number, string>` |
| `/api/metrics/average*` | Average calculations | `Result<number, string>` |  
| `/api/metrics/*OverTime` | Time-series data | `Result<T[], string>` |
| `/api/metrics/active*` | Current active metrics | `Result<number, string>` |

**Authentication and Authorization:**
All metrics endpoints integrate with the organization-based authentication system, automatically filtering data based on user permissions and organization membership.

Sources: [valhalla/jawn/src/managers/request/RequestManager.ts:55-563](), [web/services/hooks/useBackendFunction.tsx](), [web/pages/api/metrics/]()

---

# Page: Authentication & Organizations

# Authentication & Organizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/components/layout/ChangelogModal.tsx](web/components/layout/ChangelogModal.tsx)
- [web/components/layout/SidebarHelpDropdown.tsx](web/components/layout/SidebarHelpDropdown.tsx)
- [web/components/layout/auth/DesktopSidebar.tsx](web/components/layout/auth/DesktopSidebar.tsx)
- [web/components/layout/auth/MainContent.tsx](web/components/layout/auth/MainContent.tsx)
- [web/components/layout/auth/NavItem.tsx](web/components/layout/auth/NavItem.tsx)
- [web/components/layout/auth/Sidebar.tsx](web/components/layout/auth/Sidebar.tsx)
- [web/components/layout/auth/authLayout.tsx](web/components/layout/auth/authLayout.tsx)
- [web/components/layout/orgDropdown.tsx](web/components/layout/orgDropdown.tsx)
- [web/components/layout/orgMoreDropdown.tsx](web/components/layout/orgMoreDropdown.tsx)
- [web/components/shared/Header.tsx](web/components/shared/Header.tsx)
- [web/components/shared/LivePill.tsx](web/components/shared/LivePill.tsx)
- [web/components/shared/upgradeProModal.tsx](web/components/shared/upgradeProModal.tsx)
- [web/components/templates/requests/components/chatComponent/jsonView.tsx](web/components/templates/requests/components/chatComponent/jsonView.tsx)
- [web/components/templates/requests/components/chatComponent/single/JsonRenderer.tsx](web/components/templates/requests/components/chatComponent/single/JsonRenderer.tsx)
- [web/lib/api/handlerWrappers.ts](web/lib/api/handlerWrappers.ts)
- [web/lib/supabaseServer.ts](web/lib/supabaseServer.ts)
- [web/lib/wrappers/supabase.ts](web/lib/wrappers/supabase.ts)
- [web/pages/api/request/ch/count.ts](web/pages/api/request/ch/count.ts)
- [web/services/hooks/admin.tsx](web/services/hooks/admin.tsx)
- [web/services/hooks/organizations.tsx](web/services/hooks/organizations.tsx)

</details>



This document covers the authentication system and organization management features in Helicone's web frontend. It explains how users authenticate, how organizations are structured and managed, and how the UI components coordinate to provide organization switching and user management capabilities.

For information about the broader system architecture, see [Architecture](#2). For details about the web frontend structure, see [Web Frontend](#5).

## Authentication System

Helicone uses a dual authentication approach combining Supabase for user authentication and a custom `HeliconeAuthClient` for organization-aware operations. The system supports both client-side and server-side authentication patterns.

### Authentication Architecture

```mermaid
graph TB
    subgraph "Client-Side Auth"
        AuthClientFactory["useHeliconeAuthClient()"]
        HeliconeAuthClient["HeliconeAuthClient"]
        UserData["HeliconeUser"]
    end
    
    subgraph "Server-Side Auth"
        SupabaseServerWrapper["SupabaseServerWrapper"]
        HandlerWrappers["withAuth() / withAuthSSR()"]
        getUserAndOrg["getUserAndOrg()"]
    end
    
    subgraph "Authentication Providers"
        Supabase["Supabase Auth"]
        Cookies["Browser Cookies"]
    end
    
    subgraph "Organization Context"
        OrgContext["useOrgsContextManager()"]
        OrgCookie["ORG_ID_COOKIE_KEY"]
        CurrentOrg["currentOrg"]
    end
    
    AuthClientFactory --> HeliconeAuthClient
    HeliconeAuthClient --> UserData
    HeliconeAuthClient --> Supabase
    
    HandlerWrappers --> SupabaseServerWrapper
    SupabaseServerWrapper --> getUserAndOrg
    getUserAndOrg --> Supabase
    getUserAndOrg --> Cookies
    
    OrgContext --> OrgCookie
    OrgContext --> CurrentOrg
    OrgCookie --> Cookies
    
    AuthClientFactory -.-> OrgContext
```

The authentication system operates through several key components:

- `useHeliconeAuthClient()` provides client-side authentication state
- `SupabaseServerWrapper` handles server-side authentication and organization access validation
- `withAuth()` and `withAuthSSR()` provide authentication middleware for API routes and SSR pages
- Organization context is maintained through cookies and React context

**Sources:** [web/lib/api/handlerWrappers.ts:84-131](), [web/lib/wrappers/supabase.ts:21-133](), [web/services/hooks/organizations.tsx:235-321]()

### Authentication Flow

The authentication flow follows this pattern:

1. **Client Authentication**: `useHeliconeAuthClient()` retrieves user authentication state
2. **Organization Resolution**: Current organization is resolved from cookies via `ORG_ID_COOKIE_KEY`
3. **Authorization Check**: Server validates user access to the requested organization
4. **Context Setup**: Organization context is established for the session

**Sources:** [web/components/layout/auth/authLayout.tsx:29-44](), [web/services/hooks/organizations.tsx:289-305]()

## Organization Management System

Organizations in Helicone support multiple types and hierarchical relationships. The system handles owned organizations, member organizations, customer organizations, and reseller relationships.

### Organization Structure

```mermaid
graph TB
    subgraph "Organization Types"
        MainOrg["Main Organization"]
        DemoOrg["Demo Organization"]
        CustomerOrg["Customer Organization"]
        ResellerOrg["Reseller Organization"]
    end
    
    subgraph "Organization Hooks"
        useGetOrgs["useGetOrgs()"]
        useGetOrg["useGetOrg(orgId)"]
        useGetOrgMembers["useGetOrgMembers(orgId)"]
        useGetOrgOwner["useGetOrgOwner(orgId)"]
        useUpdateOrgMutation["useUpdateOrgMutation()"]
    end
    
    subgraph "Organization Context"
        useOrgsContextManager["useOrgsContextManager()"]
        OrgContextValue["OrgContextValue"]
        setCurrentOrg["setCurrentOrg(orgId)"]
        currentOrg["currentOrg"]
        allOrgs["allOrgs"]
    end
    
    subgraph "API Integration"
        JAWN_API["$JAWN_API"]
        OrgEndpoints["/v1/organization endpoints"]
    end
    
    useGetOrgs --> OrgEndpoints
    useGetOrg --> OrgEndpoints
    useGetOrgMembers --> OrgEndpoints
    useGetOrgOwner --> OrgEndpoints
    useUpdateOrgMutation --> OrgEndpoints
    
    OrgEndpoints --> JAWN_API
    
    useOrgsContextManager --> useGetOrgs
    useOrgsContextManager --> OrgContextValue
    OrgContextValue --> setCurrentOrg
    OrgContextValue --> currentOrg
    OrgContextValue --> allOrgs
    
    setCurrentOrg --> setOrgCookie["setOrgCookie()"]
```

The organization system supports:

- **Owned Organizations**: Organizations where the user is the owner
- **Member Organizations**: Organizations where the user is a member
- **Customer Organizations**: Organizations managed by resellers
- **Demo Organizations**: Temporary organizations for trials

**Sources:** [web/services/hooks/organizations.tsx:18-127](), [web/components/layout/orgDropdown.tsx:47-65]()

### Organization Context Management

The organization context is managed through `useOrgsContextManager()` which provides:

- `currentOrg`: Currently selected organization
- `allOrgs`: All organizations accessible to the user
- `setCurrentOrg()`: Function to switch organizations
- `refetchOrgs()`: Function to refresh organization list
- `isResellerOfCurrentCustomerOrg`: Boolean indicating reseller relationship

**Sources:** [web/services/hooks/organizations.tsx:235-321](), [web/components/layout/org/organizationContext.tsx]()

## User Interface Components

The authentication and organization features are exposed through several UI components that handle user interactions and organization switching.

### Organization Dropdown System

```mermaid
graph TB
    subgraph "Organization UI Components"
        OrgDropdown["OrgDropdown"]
        OrgMoreDropdown["OrgMoreDropdown"]
        CreateOrgForm["CreateOrgForm"]
        AddMemberModal["AddMemberModal"]
    end
    
    subgraph "Sidebar Integration"
        DesktopSidebar["DesktopSidebar"]
        NavItem["NavItem"]
        SidebarHelpDropdown["SidebarHelpDropdown"]
    end
    
    subgraph "Authentication Layout"
        AuthLayout["AuthLayout"]
        MainContent["MainContent"]
        DemoModal["DemoModal"]
    end
    
    subgraph "Organization Data"
        ORGANIZATION_ICONS["ORGANIZATION_ICONS"]
        ORGANIZATION_COLORS["ORGANIZATION_COLORS"]
        TierDisplayInfo["getTierDisplayInfo()"]
    end
    
    OrgDropdown --> OrgMoreDropdown
    OrgDropdown --> CreateOrgForm
    OrgDropdown --> AddMemberModal
    
    DesktopSidebar --> OrgDropdown
    DesktopSidebar --> NavItem
    DesktopSidebar --> SidebarHelpDropdown
    
    AuthLayout --> DesktopSidebar
    AuthLayout --> MainContent
    AuthLayout --> DemoModal
    
    OrgDropdown --> ORGANIZATION_ICONS
    OrgDropdown --> ORGANIZATION_COLORS
    OrgDropdown --> TierDisplayInfo
```

Key UI components include:

- **OrgDropdown**: Main organization selection dropdown in the sidebar
- **OrgMoreDropdown**: Extended dropdown for organization switching with categorized lists
- **DesktopSidebar**: Contains organization context and navigation
- **AuthLayout**: Top-level layout wrapper that enforces authentication

**Sources:** [web/components/layout/orgDropdown.tsx:36-230](), [web/components/layout/orgMoreDropdown.tsx:28-237](), [web/components/layout/auth/DesktopSidebar.tsx:37-401]()

### Sidebar Integration

The sidebar integrates organization context with navigation:

- Organization dropdown at the top with current org icon and name
- Reseller portal access when applicable
- Demo organization special handling with "Ready to integrate" button
- Tier-based feature access (Pro upgrade prompts for free tier)

**Sources:** [web/components/layout/auth/DesktopSidebar.tsx:232-340](), [web/components/layout/auth/Sidebar.tsx:29-171]()

## Permission System

The system implements role-based permissions with organization-level access control.

### Permission Model

```mermaid
graph TB
    subgraph "Role Types"
        Owner["owner"]
        Member["member"]
        Admin["admin"]
    end
    
    subgraph "Permission System"
        hasPermission["hasPermission(role, permission)"]
        withAuth["withAuth(handler, permissions[])"]
        Permission["Permission enum"]
    end
    
    subgraph "Organization Access"
        getUserAndOrg["getUserAndOrg()"]
        OrgAccessCheck["orgAccessCheck SQL query"]
        MembershipCheck["organization_member table"]
    end
    
    subgraph "API Protection"
        HandlerWrapperOptions["HandlerWrapperOptions"]
        UserData["userData: { userId, orgId, role }"]
    end
    
    Owner --> hasPermission
    Member --> hasPermission
    Admin --> hasPermission
    
    hasPermission --> withAuth
    Permission --> withAuth
    
    withAuth --> HandlerWrapperOptions
    HandlerWrapperOptions --> UserData
    
    getUserAndOrg --> OrgAccessCheck
    OrgAccessCheck --> MembershipCheck
    getUserAndOrg --> UserData
```

The permission system validates:

- **Organization Access**: Users must be owners or members of organizations they access
- **Role-based Permissions**: Different roles have different capabilities
- **API Route Protection**: `withAuth()` middleware enforces permissions on API endpoints
- **Reseller Relationships**: Special handling for reseller-customer organization relationships

**Sources:** [web/lib/api/handlerWrappers.ts:104-114](), [web/lib/wrappers/supabase.ts:58-131](), [web/services/lib/user.ts]()

### Organization Access Validation

Server-side organization access is validated through:

1. **Cookie Validation**: `ORG_ID_COOKIE_KEY` provides the requested organization ID
2. **Database Query**: SQL query validates user access to organization
3. **Role Resolution**: Determines user role (owner/member) within the organization
4. **Reseller Handling**: Special logic for reseller-customer relationships

**Sources:** [web/lib/wrappers/supabase.ts:58-85](), [web/lib/constants.ts]()

## Organization Context Flow

The organization context flows through the application following this pattern:

### Context Initialization and Updates

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant OrgContext as "useOrgsContextManager"
    participant Cookie as "ORG_ID_COOKIE_KEY"
    participant API as "$JAWN_API"
    participant PostHog as "PostHog Analytics"
    
    User->>OrgContext: "Load Application"
    OrgContext->>API: "GET /v1/organization"
    API-->>OrgContext: "organizations[]"
    OrgContext->>Cookie: "Read org cookie"
    Cookie-->>OrgContext: "orgId or undefined"
    OrgContext->>OrgContext: "Select current org"
    OrgContext->>PostHog: "identifyUserOrg()"
    OrgContext-->>User: "Organization context ready"
    
    User->>OrgContext: "Switch organization"
    OrgContext->>Cookie: "setOrgCookie(newOrgId)"
    OrgContext->>API: "Refetch with new context"
    OrgContext->>PostHog: "Update analytics context"
    OrgContext-->>User: "Context updated"
```

The context management includes:

- **Initial Load**: Organizations are fetched and current org resolved from cookie
- **Context Switching**: `setCurrentOrg()` updates cookie and triggers refetch
- **Analytics Integration**: PostHog tracking is updated with organization context
- **Demo Handling**: Special setup for demo organizations

**Sources:** [web/services/hooks/organizations.tsx:289-321](), [web/services/hooks/organizations.tsx:129-169](), [web/services/hooks/organizations.tsx:231-233]()

### Organization State Persistence

Organization selection is persisted through:

- **Browser Cookies**: `ORG_ID_COOKIE_KEY` stores the selected organization ID
- **Cookie Management**: `setOrgCookie()` function manages cookie lifecycle (30-day expiration)
- **Server Validation**: Server-side code validates organization access on each request
- **Context Recovery**: Application recovers organization context on page load

**Sources:** [web/services/hooks/organizations.tsx:231-233](), [web/lib/constants.ts](), [web/lib/wrappers/supabase.ts:36-38]()

---

# Page: Navigation & Layout

# Navigation & Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/components/layout/ChangelogModal.tsx](web/components/layout/ChangelogModal.tsx)
- [web/components/layout/SidebarHelpDropdown.tsx](web/components/layout/SidebarHelpDropdown.tsx)
- [web/components/layout/auth/DesktopSidebar.tsx](web/components/layout/auth/DesktopSidebar.tsx)
- [web/components/layout/auth/MainContent.tsx](web/components/layout/auth/MainContent.tsx)
- [web/components/layout/auth/NavItem.tsx](web/components/layout/auth/NavItem.tsx)
- [web/components/layout/auth/Sidebar.tsx](web/components/layout/auth/Sidebar.tsx)
- [web/components/layout/auth/authLayout.tsx](web/components/layout/auth/authLayout.tsx)
- [web/components/layout/orgDropdown.tsx](web/components/layout/orgDropdown.tsx)
- [web/components/layout/orgMoreDropdown.tsx](web/components/layout/orgMoreDropdown.tsx)
- [web/components/shared/Header.tsx](web/components/shared/Header.tsx)
- [web/components/shared/LivePill.tsx](web/components/shared/LivePill.tsx)
- [web/components/shared/upgradeProModal.tsx](web/components/shared/upgradeProModal.tsx)
- [web/components/templates/requests/components/chatComponent/jsonView.tsx](web/components/templates/requests/components/chatComponent/jsonView.tsx)
- [web/components/templates/requests/components/chatComponent/single/JsonRenderer.tsx](web/components/templates/requests/components/chatComponent/single/JsonRenderer.tsx)
- [web/lib/api/handlerWrappers.ts](web/lib/api/handlerWrappers.ts)
- [web/lib/supabaseServer.ts](web/lib/supabaseServer.ts)
- [web/lib/wrappers/supabase.ts](web/lib/wrappers/supabase.ts)
- [web/pages/api/request/ch/count.ts](web/pages/api/request/ch/count.ts)
- [web/services/hooks/admin.tsx](web/services/hooks/admin.tsx)
- [web/services/hooks/organizations.tsx](web/services/hooks/organizations.tsx)

</details>



This document covers the navigation system and layout structure of the Helicone web frontend, including the sidebar navigation, organization management, and responsive layout components. This focuses on the structural UI components that provide navigation and layout functionality.

For information about authentication and user session management, see [Authentication & Organizations](#5.2). For details about the dashboard content and analytics interfaces, see [Dashboard & Analytics](#5.1).

## Navigation Architecture

The Helicone web application uses a hierarchical sidebar navigation system with collapsible sections and organization-aware routing. The navigation is implemented through a component hierarchy that separates concerns between layout, navigation logic, and individual navigation items.

```mermaid
graph TB
    AuthLayout["AuthLayout"]
    Sidebar["Sidebar"]
    DesktopSidebar["DesktopSidebar"]
    NavItem["NavItem"]
    OrgDropdown["OrgDropdown"]
    MainContent["MainContent"]
    
    AuthLayout --> Sidebar
    AuthLayout --> MainContent
    Sidebar --> DesktopSidebar
    DesktopSidebar --> NavItem
    DesktopSidebar --> OrgDropdown
    
    subgraph "Navigation Data"
        NAVIGATION["NAVIGATION[]"]
        NavigationItem["NavigationItem"]
        SubItems["subItems[]"]
    end
    
    Sidebar --> NAVIGATION
    NAVIGATION --> NavigationItem
    NavigationItem --> SubItems
    NavItem --> NavigationItem
```

The navigation system is defined in `Sidebar.tsx` where the `NAVIGATION` array contains the complete navigation structure with nested sub-items for hierarchical organization.

**Sources:** [web/components/layout/auth/Sidebar.tsx:33-161](), [web/components/layout/auth/authLayout.tsx:22-144]()

## Sidebar System

### Navigation Structure

The sidebar navigation is organized into four main sections with expandable sub-items:

| Section | Sub-Items | Purpose |
|---------|-----------|---------|
| Dashboard | - | Main overview and metrics |
| Requests | - | Request logs and details |
| Segments | Sessions, Properties, Users | Data segmentation features |
| Improve | Prompts, Experiments, Evaluators, Datasets, Playground | AI improvement tools |
| Developer | Cache, Rate Limits, Alerts, Webhooks | Developer utilities |

```mermaid
graph LR
    subgraph "Sidebar Components"
        Sidebar["`**Sidebar**
        Navigation Definition`"]
        DesktopSidebar["`**DesktopSidebar**
        Rendering Logic`"]
        NavItem["`**NavItem**
        Individual Items`"]
    end
    
    subgraph "Navigation Data Flow"
        NAVIGATION_ITEMS["`**NAVIGATION_ITEMS**
        Computed Navigation`"]
        expandedItems["`**expandedItems**
        LocalStorage State`"]
        isCollapsed["`**isCollapsed**
        Collapse State`"]
    end
    
    subgraph "User Interactions"
        toggleExpand["`**toggleExpand**
        Expand/Collapse`"]
        handleCollapseToggle["`**handleCollapseToggle**
        Sidebar Toggle`"]
    end
    
    Sidebar --> DesktopSidebar
    DesktopSidebar --> NavItem
    NAVIGATION_ITEMS --> NavItem
    expandedItems --> NAVIGATION_ITEMS
    isCollapsed --> NAVIGATION_ITEMS
    toggleExpand --> expandedItems
    handleCollapseToggle --> isCollapsed
```

The `DesktopSidebar` component manages the rendering logic and state for the sidebar, including collapse behavior and responsive design.

**Sources:** [web/components/layout/auth/Sidebar.tsx:33-161](), [web/components/layout/auth/DesktopSidebar.tsx:68-93]()

### Sidebar State Management

The sidebar maintains several pieces of state that persist across user sessions:

- **Collapse State**: Stored in localStorage as `isSideBarCollapsed` [web/components/layout/auth/DesktopSidebar.tsx:45-48]()
- **Expanded Items**: Tracked in localStorage as `expandedItems` with default expansion for Developer, Segments, and Improve sections [web/components/layout/auth/DesktopSidebar.tsx:50-53]()
- **CSS Variable**: Updates `--sidebar-width` CSS custom property for layout calculations [web/components/layout/auth/DesktopSidebar.tsx:133-136]()

### Keyboard Shortcuts

The sidebar supports keyboard shortcuts for enhanced user experience:
- **Cmd/Ctrl + B**: Toggle sidebar collapse (disabled for demo tier)
- **Cmd/Ctrl + Shift + L**: Toggle dark/light theme

**Sources:** [web/components/layout/auth/DesktopSidebar.tsx:118-130]()

## Organization Management

### Organization Context System

The organization management system provides context-aware navigation and supports multiple organization types including regular organizations, reseller portals, and customer organizations.

```mermaid
graph TB
    subgraph "Organization Hooks"
        useOrgsContextManager["`**useOrgsContextManager**
        Organization State`"]
        useGetOrgs["`**useGetOrgs**
        Fetch Organizations`"]
        orgCookie["`**ORG_ID_COOKIE_KEY**
        Persistence`"]
    end
    
    subgraph "Organization Types"
        ownedOrgs["`**ownedOrgs**
        User Owned`"]
        memberOrgs["`**memberOrgs**
        User Member`"]
        customerOrgs["`**customerOrgs**
        Reseller Customers`"]
    end
    
    subgraph "Organization Dropdown"
        OrgDropdown["`**OrgDropdown**
        Main Dropdown`"]
        OrgMoreDropdown["`**OrgMoreDropdown**
        Extended Options`"]
        CreateOrgForm["`**CreateOrgForm**
        Organization Creation`"]
    end
    
    useOrgsContextManager --> ownedOrgs
    useOrgsContextManager --> memberOrgs
    useOrgsContextManager --> customerOrgs
    useGetOrgs --> useOrgsContextManager
    orgCookie --> useOrgsContextManager
    
    OrgDropdown --> OrgMoreDropdown
    OrgDropdown --> CreateOrgForm
    ownedOrgs --> OrgDropdown
    memberOrgs --> OrgDropdown
    customerOrgs --> OrgDropdown
```

**Sources:** [web/services/hooks/organizations.tsx:235-321](), [web/components/layout/orgDropdown.tsx:47-65]()

### Organization Dropdown Features

The organization dropdown provides comprehensive organization management:

- **Organization Switching**: Seamless switching between owned, member, and customer organizations
- **Visual Icons**: Custom icons and colors for organization identification [web/components/layout/orgDropdown.tsx:67-81]()
- **Tier-based Features**: Different features available based on organization tier (free, pro, enterprise, demo)
- **Reseller Support**: Special UI for reseller portals and customer organization management

**Sources:** [web/components/layout/orgDropdown.tsx:36-230](), [web/components/layout/orgMoreDropdown.tsx:28-237]()

## Layout Structure

### Main Layout Components

The layout system uses a flexible two-column design that adapts to different screen sizes and sidebar states:

```mermaid
graph TB
    subgraph "AuthLayout Structure"
        MetaData["`**MetaData**
        Page Metadata`"]
        DemoModal["`**DemoModal**
        Demo Organization`"]
        Row["`**Row**
        Flex Container`"]
        SidebarContainer["`**Sidebar Container**
        Navigation Area`"]
        MainContentContainer["`**Main Content Container**
        Content Area`"]
    end
    
    subgraph "Main Content"
        MainContent["`**MainContent**
        Content Wrapper`"]
        BannerSystem["`**Banner System**
        Alert Banners`"]
        ContentArea["`**Content Area**
        Page Content`"]
    end
    
    subgraph "Responsive Behavior"
        DesktopLayout["`**Desktop Layout**
        Side-by-side`"]
        MobileLayout["`**Mobile Layout**
        Overlay Sidebar`"]
    end
    
    Row --> SidebarContainer
    Row --> MainContentContainer
    SidebarContainer --> Sidebar
    MainContentContainer --> MainContent
    MainContent --> BannerSystem
    MainContent --> ContentArea
    
    DesktopLayout --> Row
    MobileLayout --> Row
```

**Sources:** [web/components/layout/auth/authLayout.tsx:97-144](), [web/components/layout/auth/MainContent.tsx:20-66]()

### Banner System

The layout includes a dynamic banner system for displaying alerts and notifications:

- **Alert Banners**: Admin-configured banners from the API [web/components/layout/auth/authLayout.tsx:51-55]()
- **Demo Banner**: Special banner for demo organizations encouraging integration [web/components/layout/auth/authLayout.tsx:70-91]()
- **Banner Interactions**: Clickable banners with custom actions [web/components/layout/auth/MainContent.tsx:24-55]()

**Sources:** [web/components/layout/auth/authLayout.tsx:58-91](), [web/components/layout/auth/MainContent.tsx:10-18]()

## Mobile Responsiveness

### Mobile Navigation

The sidebar implements comprehensive mobile support with overlay behavior and touch-friendly interactions:

- **Hamburger Menu**: Mobile-specific toggle button [web/components/layout/auth/DesktopSidebar.tsx:182-195]()
- **Overlay Mode**: Full-screen overlay for mobile sidebar [web/components/layout/auth/DesktopSidebar.tsx:198-206]()
- **Responsive Breakpoints**: Tailwind CSS classes for responsive behavior [web/components/layout/auth/DesktopSidebar.tsx:224-228]()

### Mobile-Specific State Management

The mobile navigation includes state management that differs from desktop behavior:

```mermaid
stateDiagram-v2
    [*] --> DesktopCollapsed: Desktop
    [*] --> MobileHidden: Mobile
    
    DesktopCollapsed --> DesktopExpanded: Toggle Button
    DesktopExpanded --> DesktopCollapsed: Toggle Button
    
    MobileHidden --> MobileVisible: Hamburger Menu
    MobileVisible --> MobileHidden: Overlay Click
    MobileVisible --> MobileHidden: Navigation Click
    
    state DesktopCollapsed {
        [*] --> IconsOnly: Tooltips Shown
    }
    
    state DesktopExpanded {
        [*] --> FullNavigation: All Text Visible
    }
    
    state MobileVisible {
        [*] --> OverlayMode: Full Screen Overlay
    }
```

**Sources:** [web/components/layout/auth/DesktopSidebar.tsx:150-159](), [web/components/layout/auth/DesktopSidebar.tsx:299-302]()

## Help and Support Integration

The navigation includes integrated help and support features through the `SidebarHelpDropdown` component:

- **Documentation Links**: Direct links to external documentation
- **Discord Integration**: Community support access
- **Changelog Display**: Recent updates and new features [web/components/layout/SidebarHelpDropdown.tsx:122-159]()
- **Intercom Integration**: Live chat support with user context [web/components/layout/SidebarHelpDropdown.tsx:47-62]()

The help dropdown also manages changelog state to show notifications for new features and updates.

**Sources:** [web/components/layout/SidebarHelpDropdown.tsx:28-198](), [web/components/layout/ChangelogModal.tsx:9-48]()

---

# Page: Request Observability

# Request Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [supabase/migrations/20230422181609_properties-rewrite.sql](supabase/migrations/20230422181609_properties-rewrite.sql)
- [supabase/migrations/20231011172312_rosetta_init.sql](supabase/migrations/20231011172312_rosetta_init.sql)
- [valhalla/jawn/src/lib/stores/request/request.ts](valhalla/jawn/src/lib/stores/request/request.ts)
- [valhalla/jawn/src/managers/request/RequestManager.ts](valhalla/jawn/src/managers/request/RequestManager.ts)
- [web/components/shared/getPagination.tsx](web/components/shared/getPagination.tsx)
- [web/components/shared/themed/table/requestRow.tsx](web/components/shared/themed/table/requestRow.tsx)
- [web/components/shared/themed/table/requestRowView.tsx](web/components/shared/themed/table/requestRowView.tsx)
- [web/components/shared/themed/themedDrawer.tsx](web/components/shared/themed/themedDrawer.tsx)
- [web/components/shared/themed/themedModal.tsx](web/components/shared/themed/themedModal.tsx)
- [web/lib/api/properties/properties.ts](web/lib/api/properties/properties.ts)
- [web/lib/api/properties/propertyParams.ts](web/lib/api/properties/propertyParams.ts)
- [web/lib/api/request/request.ts](web/lib/api/request/request.ts)
- [web/lib/helpers/typeEnforcers.ts](web/lib/helpers/typeEnforcers.ts)
- [web/pages/api/properties/[property]/params.ts](web/pages/api/properties/[property]/params.ts)
- [web/services/lib/propertyParams.ts](web/services/lib/propertyParams.ts)
- [web/services/lib/requests.ts](web/services/lib/requests.ts)

</details>



This document covers Helicone's request observability system, which captures, stores, and provides visibility into LLM API requests and responses. The system tracks all interactions flowing through the Helicone proxy, storing comprehensive metadata and enabling detailed analysis through filtering, search, and visualization capabilities.

For information about session tracking and conversation flows, see [Sessions & Tracing](#7). For prompt management and experimentation features, see [Prompts & Experiments](#8).

## Purpose and Scope

Request observability forms the core of Helicone's value proposition by providing complete visibility into LLM API interactions. The system captures every request that flows through the Worker proxy, processes and stores the data across multiple storage systems, and makes it available for analysis through web interfaces and APIs.

## Data Model and Core Interface

The `HeliconeRequest` interface serves as the central data model for request observability, containing comprehensive metadata about each LLM interaction.

```mermaid
graph TB
    subgraph "HeliconeRequest Interface"
        RequestCore["request_id<br/>request_created_at<br/>request_body<br/>request_path<br/>request_user_id"]
        ResponseCore["response_id<br/>response_created_at<br/>response_body<br/>response_status<br/>response_model"]
        TokenMetrics["total_tokens<br/>prompt_tokens<br/>completion_tokens<br/>prompt_cache_read_tokens<br/>prompt_cache_write_tokens"]
        Metadata["provider<br/>model<br/>delay_ms<br/>time_to_first_token<br/>country_code"]
        Extensions["properties<br/>scores<br/>feedback_rating<br/>asset_ids<br/>signed_body_url"]
    end
    
    RequestCore --> ResponseCore
    ResponseCore --> TokenMetrics
    TokenMetrics --> Metadata  
    Metadata --> Extensions
```

**HeliconeRequest Data Model**

Sources: [web/lib/api/request/request.ts:18-60](), [valhalla/jawn/src/lib/stores/request/request.ts:1-30]()

## Request Lifecycle and Data Flow

The request observability system captures data at multiple points in the request lifecycle, from initial proxy interception through storage and retrieval.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Worker as "Cloudflare Worker"
    participant LLM as "LLM Provider"
    participant Jawn as "Jawn Backend"
    participant Storage as "Multi-Database Storage"
    participant Web as "Web Dashboard"
    
    Client->>Worker: "LLM API Request"
    Worker->>Worker: "Extract request metadata"
    Worker->>LLM: "Forward to provider"
    LLM->>Worker: "LLM Response"
    Worker->>Client: "Return response"
    
    par Async Logging Pipeline
        Worker->>Jawn: "Log request/response data"
        Jawn->>Storage: "Store in PostgreSQL/ClickHouse/S3"
        Note over Storage: "request table<br/>response table<br/>properties table<br/>request_response_rmt"
    end
    
    Web->>Jawn: "Query requests via RequestManager"
    Jawn->>Storage: "getRequests(orgId, filter, offset, limit)"
    Storage->>Jawn: "HeliconeRequest[]"
    Jawn->>Web: "Processed request data"
```

**Request Data Flow Architecture**

Sources: [valhalla/jawn/src/managers/request/RequestManager.ts:55-71](), [web/lib/api/request/request.ts:62-137]()

## Multi-Database Storage Strategy

Helicone employs a sophisticated storage strategy using different databases optimized for specific use cases and query patterns.

| Storage System | Purpose | Data Types | Key Tables/Collections |
|----------------|---------|------------|----------------------|
| **PostgreSQL** | Transactional data, metadata | Request/response metadata, user data, properties | `request`, `response`, `properties`, `feedback` |
| **ClickHouse** | Analytics, aggregations | Time-series data, metrics | `request_response_rmt` |
| **S3/MinIO** | Large payloads | Request/response bodies, assets | Organized by `orgId/requestId` |
| **KV Cache** | Performance optimization | Cached request data | TTL-based caching |

```mermaid
graph TB
    subgraph "Storage Architecture"
        PG[(PostgreSQL<br/>request, response<br/>properties, feedback)]
        CH[(ClickHouse<br/>request_response_rmt)]
        S3[(S3/MinIO<br/>Request/Response Bodies)]
        KV[(KV Cache<br/>Cached Results)]
    end
    
    subgraph "Data Access Layer"
        RequestManager["RequestManager<br/>.getRequests()<br/>.getRequestById()"]
        WebAPI["Web API<br/>getRequests()<br/>getRequestCount()"]
        JawnStore["Jawn Store<br/>getRequestsClickhouse()<br/>mapLLMCalls()"]
    end
    
    RequestManager --> PG
    RequestManager --> CH
    RequestManager --> S3
    RequestManager --> KV
    
    WebAPI --> PG
    JawnStore --> CH
    JawnStore --> S3
```

**Storage System Architecture**

Sources: [valhalla/jawn/src/lib/stores/request/request.ts:138-149](), [valhalla/jawn/src/managers/request/RequestManager.ts:64-70]()

## Request Retrieval and API Layer

The system provides multiple API endpoints and methods for retrieving request data, with different optimizations for PostgreSQL and ClickHouse backends.

### Core Retrieval Functions

The `RequestManager` class serves as the primary interface for request operations:

```mermaid
graph TD
    subgraph "RequestManager Methods"
        GetById["getRequestById(requestId)<br/>→ HeliconeRequest"]
        GetRequests["getRequestsPostgres(params)<br/>getRequestsClickhouse(params)<br/>→ HeliconeRequest[]"]
        AddProperty["addPropertyToRequest(requestId, key, value)<br/>→ Result<null, string>"]
        AddFeedback["feedbackRequest(requestId, rating)<br/>→ Result<null, string>"]
        GetAsset["getRequestAssetById(requestId, assetId)<br/>→ HeliconeRequestAsset"]
    end
    
    subgraph "Query Parameters"
        FilterNode["FilterNode<br/>Complex filtering"]
        Pagination["offset, limit<br/>Pagination"]
        Sorting["SortLeafRequest<br/>created_at: desc/asc"]
        Flags["isScored, isCached<br/>isPartOfExperiment"]
    end
    
    GetRequests --> FilterNode
    GetRequests --> Pagination
    GetRequests --> Sorting
    GetRequests --> Flags
```

**RequestManager API Architecture**

### Database Query Implementation

The system implements dual query paths for optimal performance:

- **PostgreSQL Path**: Used for detailed queries with complex joins
- **ClickHouse Path**: Optimized for analytics and large-scale aggregations

Sources: [valhalla/jawn/src/managers/request/RequestManager.ts:380-435](), [valhalla/jawn/src/managers/request/RequestManager.ts:464-530]()

## Request Visualization Components

The web interface provides rich visualization capabilities for exploring request data through specialized React components.

```mermaid
graph TB
    subgraph "Request UI Components"
        RequestRowView["RequestRowView<br/>Container with selection logic"]
        RequestRow["RequestRow<br/>Individual request display"]
        ThemedDrawer["ThemedDrawer<br/>Detailed request view"]
        RenderMappedRequest["RenderMappedRequest<br/>Full request/response rendering"]
    end
    
    subgraph "Request Data Flow"
        MappedLLMRequest["MappedLLMRequest[]<br/>Processed request data"]
        SelectedRequest["selectedRow: MappedLLMRequest<br/>Currently selected request"]
        RequestDetails["Request/Response Bodies<br/>Metadata, Properties, Scores"]
    end
    
    RequestRowView --> RequestRow
    RequestRowView --> MappedLLMRequest
    RequestRow --> SelectedRequest
    ThemedDrawer --> RenderMappedRequest
    RenderMappedRequest --> RequestDetails
```

**Request UI Component Architecture**

### Key UI Features

The `RequestRow` component displays essential request information:
- Timestamp and status badge
- Model and performance metrics (latency, cost)
- Expandable details showing user, tokens, and custom properties

Sources: [web/components/shared/themed/table/requestRow.tsx:21-125](), [web/components/shared/themed/table/requestRowView.tsx:13-49]()

## Properties and Custom Metadata

The properties system enables users to attach custom metadata to requests for enhanced filtering and analysis.

### Property Data Model

```mermaid
graph LR
    subgraph "Properties System"
        PropertiesTable["properties table<br/>id, request_id<br/>key, value"]
        PropertiesV3["properties_v3<br/>ClickHouse materialized view"]
        RequestProperties["request.properties<br/>JSONB field"]
    end
    
    subgraph "Property Operations"
        AddProperty["addRequestProperty()<br/>REST API endpoint"]
        GetProperties["getProperties()<br/>List available keys"]
        GetPropertyParams["getPropertyParams()<br/>Search property values"]
        PropertyFiltering["FilterNode integration<br/>Property-based queries"]
    end
    
    PropertiesTable --> PropertiesV3
    RequestProperties --> PropertyFiltering
    AddProperty --> PropertiesTable
    GetProperties --> PropertiesV3
    GetPropertyParams --> PropertiesV3
```

**Properties System Architecture**

### Property API Endpoints

The system provides REST endpoints for property management:
- `PUT /v1/request/{requestId}/property` - Add custom property
- `GET /api/properties` - List available property keys  
- `GET /api/properties/{property}/params` - Search property values

Sources: [web/services/lib/requests.ts:21-41](), [web/lib/api/properties/properties.ts:9-26](), [web/lib/api/properties/propertyParams.ts:39-68]()

## Scoring and Feedback System

Request observability includes comprehensive scoring capabilities for evaluating LLM interactions and gathering user feedback.

### Scoring Architecture

The scoring system integrates with the `ScoreManager` to handle various types of evaluation metrics:

```mermaid
graph TD
    subgraph "Scoring Components"
        ScoreManager["ScoreManager<br/>addBatchScores()"]
        ScoreValue["score_value table<br/>request_id, score_attribute<br/>int_value, valueType"]
        ScoreAttribute["score_attribute table<br/>score_key, value_type"]
        HeliconeScoresMessage["HeliconeScoresMessage<br/>Score batch format"]
    end
    
    subgraph "Score Types"
        FeedbackScore["helicone-score-feedback<br/>Boolean rating (1/0)"]
        CustomScore["Custom score keys<br/>Numeric/boolean values"]
        ScoreAggregation["Score aggregation<br/>JSONB object in queries"]
    end
    
    ScoreManager --> ScoreValue
    ScoreValue --> ScoreAttribute
    HeliconeScoresMessage --> ScoreManager
    FeedbackScore --> CustomScore
    CustomScore --> ScoreAggregation
```

**Request Scoring System**

### Feedback Integration

The `feedbackRequest` method provides a simplified interface for binary feedback:
- Converts boolean feedback to numeric scores (1 for positive, 0 for negative)
- Stores as "helicone-score-feedback" attribute
- Integrates with filtering system for scored/unscored request queries

Sources: [valhalla/jawn/src/managers/request/RequestManager.ts:264-288](), [web/services/lib/requests.ts:3-19](), [web/services/lib/requests.ts:43-64]()

## Large Request Body Handling

For requests created after March 30, 2024, the system stores large request/response bodies in S3 and provides signed URLs for secure access.

### S3 Integration Architecture

```mermaid
graph TB
    subgraph "S3 Body Storage"
        S3Client["S3Client<br/>getRequestResponseBodySignedUrl()<br/>getRequestResponseImageSignedUrl()"]
        S3Bucket["S3 Bucket<br/>Organized by orgId/requestId"]
        SignedUrls["signed_body_url<br/>Temporary access URLs"]
    end
    
    subgraph "Request Processing"
        MapLLMCalls["mapLLMCalls()<br/>Post-processing function"]
        BodySizeCheck["MAX_TOTAL_BODY_SIZE<br/>3MB limit for web<br/>1MB limit for backend"]
        PlaceholderMessage["helicone_message<br/>Body size exceeded placeholder"]
    end
    
    MapLLMCalls --> S3Client
    S3Client --> S3Bucket
    S3Bucket --> SignedUrls
    BodySizeCheck --> PlaceholderMessage
```

**S3 Body Storage Architecture**

The system handles body size limits differently across environments:
- Web API: 3MB limit [web/lib/api/request/request.ts:16]()
- Backend API: 1MB limit [valhalla/jawn/src/lib/stores/request/request.ts:20]()

Sources: [valhalla/jawn/src/lib/stores/request/request.ts:299-367](), [valhalla/jawn/src/managers/request/RequestManager.ts:84-108]()

---

# Page: Sessions & Tracing

# Sessions & Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/components/templates/sessions/SessionMetrics.tsx](web/components/templates/sessions/SessionMetrics.tsx)
- [web/components/templates/sessions/sessionId/SessionContent.tsx](web/components/templates/sessions/sessionId/SessionContent.tsx)
- [web/components/templates/sessions/sessionsPage.tsx](web/components/templates/sessions/sessionsPage.tsx)
- [web/filterAST/FilterASTEditor.tsx](web/filterAST/FilterASTEditor.tsx)
- [web/filterAST/components/FilterConditionNode.tsx](web/filterAST/components/FilterConditionNode.tsx)
- [web/filterAST/components/FilterGroupNode.tsx](web/filterAST/components/FilterGroupNode.tsx)
- [web/filterAST/context/useContextHelpers.ts](web/filterAST/context/useContextHelpers.ts)
- [web/filterAST/filterAst.ts](web/filterAST/filterAst.ts)
- [web/filterAST/filterUIDefinitions/useFilterUIDefinitions.ts](web/filterAST/filterUIDefinitions/useFilterUIDefinitions.ts)
- [web/filterAST/toFilterNodeUserView.ts](web/filterAST/toFilterNodeUserView.ts)
- [web/pages/cache.tsx](web/pages/cache.tsx)
- [web/pages/datasets/[id]/index.tsx](web/pages/datasets/[id]/index.tsx)
- [web/pages/datasets/index.tsx](web/pages/datasets/index.tsx)
- [web/pages/properties/[key]/index.tsx](web/pages/properties/[key]/index.tsx)
- [web/pages/rate-limit.tsx](web/pages/rate-limit.tsx)
- [web/pages/sessions.tsx](web/pages/sessions.tsx)
- [web/pages/sessions/[name]/[session_id].tsx](web/pages/sessions/[name]/[session_id].tsx)
- [web/pages/settings/api-keys.tsx](web/pages/settings/api-keys.tsx)
- [web/pages/slack/redirect.tsx](web/pages/slack/redirect.tsx)
- [web/services/hooks/sessions.tsx](web/services/hooks/sessions.tsx)

</details>



This document covers Helicone's session management and request tracing system, which enables tracking and analyzing related LLM requests as cohesive conversation flows or application sessions. Sessions provide observability into multi-turn conversations, agent workflows, and any sequence of related API calls.

For general request observability features, see [Request Observability](#6).

## Session Concepts

Sessions in Helicone group related requests together using two primary identifiers:

- **Session ID**: A unique identifier for a specific session instance
- **Session Name**: A human-readable name for categorizing similar sessions

Each session contains multiple traces (individual requests) and maintains aggregated metrics across all contained requests.

### Session Data Model

```mermaid
erDiagram
    Session {
        string session_id
        string session_name
        datetime start_time_unix_timestamp_ms
        datetime end_time_unix_timestamp_ms
        float session_cost_usd
        int total_requests
        int prompt_tokens
        int completion_tokens
        float avg_latency
    }
    
    Trace {
        string request_id
        datetime start_unix_timestamp_ms
        datetime end_unix_timestamp_ms
        json request
        json response
        json heliconeMetadata
    }
    
    Session ||--o{ Trace : contains
```

Sessions are constructed from individual requests that share the same `Helicone-Session-Id` and optionally `Helicone-Session-Name` headers.

Sources: [web/components/templates/sessions/sessionId/SessionContent.tsx:102-171](), [web/components/templates/sessions/sessionsPage.tsx:67-81]()

## Session Management Architecture

The session system follows a three-tier architecture for data retrieval, processing, and presentation:

```mermaid
graph TB
    subgraph "Frontend Components"
        SessionsPage["SessionsPage"]
        SessionContent["SessionContent"] 
        TreeView["TreeView"]
        SessionMetrics["SessionMetrics"]
    end
    
    subgraph "Data Layer"
        useSessions["useSessions hook"]
        useSessionNames["useSessionNames hook"] 
        useSessionMetrics["useSessionMetrics hook"]
        useGetRequests["useGetRequests hook"]
    end
    
    subgraph "Backend APIs"
        SessionQuery["/v1/session/query"]
        SessionNameQuery["/v1/session/name/query"]
        SessionMetricsQuery["/v1/session/metrics/query"]
        RequestQuery["Request APIs"]
    end
    
    SessionsPage --> useSessions
    SessionsPage --> useSessionNames
    SessionContent --> useGetRequests
    SessionMetrics --> useSessionMetrics
    
    useSessions --> SessionQuery
    useSessionNames --> SessionNameQuery
    useSessionMetrics --> SessionMetricsQuery
    useGetRequests --> RequestQuery
```

Sources: [web/components/templates/sessions/sessionsPage.tsx:138-142](), [web/services/hooks/sessions.tsx:9-75](), [web/components/templates/sessions/SessionMetrics.tsx:97-102]()

## Session Page Components

### Sessions List View

The main sessions interface is implemented in `SessionsPage` component, providing:

- **Session filtering**: By name, time range, and custom filters
- **Tabbed interface**: Sessions table view and metrics view  
- **Bulk operations**: Multi-select and export functionality
- **Aggregated statistics**: Cost, latency, and usage metrics

Key data flow:

```mermaid
sequenceDiagram
    participant User
    participant SessionsPage
    participant useSessions
    participant JawnAPI
    
    User->>SessionsPage: "Set filters (time, name, search)"
    SessionsPage->>useSessions: "Query with filters"
    useSessions->>JawnAPI: "POST /v1/session/query"
    JawnAPI-->>useSessions: "Session metadata array"
    useSessions-->>SessionsPage: "Sessions with aggregated stats"
    SessionsPage->>User: "Render sessions table"
```

Sources: [web/components/templates/sessions/sessionsPage.tsx:96-276](), [web/services/hooks/sessions.tsx:29-55]()

### Individual Session View

The `SessionContent` component handles detailed session visualization:

- **Session navigation**: Breadcrumb navigation with session selection
- **Tree visualization**: Hierarchical view of session traces
- **Request details**: Individual request inspection
- **Export functionality**: Raw data export for analysis

```mermaid
graph LR
    subgraph "SessionContent"
        Header["FoldedHeader"]
        TreeView["TreeView"]
        Footer["TableFooter"]
    end
    
    subgraph "Data Processing"
        RawRequests["Raw Requests"]
        ProcessedRequests["Processed Requests"]
        SessionObject["Session Object"]
    end
    
    RawRequests --> ProcessedRequests
    ProcessedRequests --> SessionObject
    SessionObject --> TreeView
    
    Header --> |"Navigation"| TreeView
    TreeView --> Footer
```

The session processing pipeline handles special cases like realtime requests:

Sources: [web/components/templates/sessions/sessionId/SessionContent.tsx:50-289](), [web/pages/sessions/[name]/[session_id].tsx:124-138]()

## Tracing and Request Relationships

### Session Construction

Sessions are built from individual requests using the `sessionFromHeliconeRequests` helper:

```mermaid
flowchart TD
    Requests["Individual Requests"] --> Filter["Filter by Session ID/Name"]
    Filter --> Sort["Sort by Timestamp"]
    Sort --> Group["Group into Traces"]
    Group --> Aggregate["Calculate Session Metrics"]
    Aggregate --> Session["Complete Session Object"]
    
    Session --> |"Contains"| Traces["Array of Traces"]
    Traces --> |"Each trace has"| RequestData["Request/Response Data"]
    Traces --> |"Each trace has"| Timestamps["Start/End Timestamps"]
    Traces --> |"Each trace has"| Metadata["Helicone Metadata"]
```

Sources: [web/pages/sessions/[name]/[session_id].tsx:138](), [web/lib/sessions/sessionsFromHeliconeTequests.ts]()

### Realtime Session Handling

The system includes special processing for realtime/streaming requests:

- **Detection**: `isRealtimeRequest` identifies streaming requests
- **Conversion**: `convertRealtimeRequestToSteps` breaks streams into discrete steps
- **Visualization**: Special indicators for reconstructed realtime data

Sources: [web/pages/sessions/[name]/[session_id].tsx:124-136](), [web/components/templates/sessions/sessionId/SessionContent.tsx:174-177]()

## Session Metrics and Analytics

### Metrics Components 

The `SessionMetrics` component provides statistical analysis of session data:

```mermaid
graph TB
    subgraph "Metric Types"
        RequestCount["Request Count Distribution"]
        CostDist["Cost Distribution"] 
        DurationDist["Duration Distribution"]
    end
    
    subgraph "Configuration"
        Percentile["Percentile Selection (p50-p99.9)"]
        Interquartile["Interquartile Range Toggle"]
    end
    
    subgraph "Visualization"
        BarCharts["Tremor BarChart Components"]
        GridLayout["Responsive Grid Layout"]
    end
    
    Percentile --> RequestCount
    Percentile --> CostDist
    Percentile --> DurationDist
    Interquartile --> RequestCount
    Interquartile --> CostDist
    Interquartile --> DurationDist
    
    RequestCount --> BarCharts
    CostDist --> BarCharts
    DurationDist --> BarCharts
    BarCharts --> GridLayout
```

### Metrics Data Pipeline

Session metrics are computed server-side and retrieved via dedicated endpoints:

Sources: [web/components/templates/sessions/SessionMetrics.tsx:88-252](), [web/services/hooks/sessions.tsx:132-195]()

## Session Filtering and Search

Sessions integrate with Helicone's advanced filtering system:

### Filter Integration

```mermaid
graph LR
    subgraph "Filter Components"
        FilterASTButton["FilterASTButton"]
        FilterStore["useFilterAST store"]
    end
    
    subgraph "Session Queries"
        SessionQuery["useSessions hook"]
        NameQuery["useSessionNames hook"]
    end
    
    subgraph "Backend Processing"
        FilterNode["toFilterNode conversion"]
        DatabaseQuery["Database Query with Filters"]
    end
    
    FilterASTButton --> FilterStore
    FilterStore --> SessionQuery
    FilterStore --> NameQuery
    SessionQuery --> FilterNode
    NameQuery --> FilterNode
    FilterNode --> DatabaseQuery
```

### Search Capabilities

- **Session Name Search**: Autocomplete with debounced search
- **Session ID Search**: Direct session ID filtering  
- **Advanced Filters**: Property, score, and metadata filtering
- **Time Range Filtering**: Custom date range selection

Sources: [web/components/templates/sessions/sessionsPage.tsx:109-142](), [web/services/hooks/sessions.tsx:77-130]()

## Session Navigation and URLs

### URL Structure

Session pages follow a hierarchical URL pattern:

```
/sessions                           # Sessions list
/sessions?name={session_name}       # Filtered by session name  
/sessions/{session_name}/{session_id}  # Individual session view
```

### Navigation Components

The system provides breadcrumb navigation with dynamic session selection:

```mermaid
graph LR
    Sessions["/sessions"] --> SessionName["/sessions/{name}"]
    SessionName --> SessionId["/sessions/{name}/{id}"]
    
    SessionId --> |"Select Different ID"| SessionDropdown["Session ID Selector"]
    SessionDropdown --> |"Navigate"| SessionId
```

Sources: [web/components/templates/sessions/sessionId/SessionContent.tsx:188-226](), [web/pages/sessions/[name]/[session_id].tsx:162-183]()

## Session Data Hooks

### Core Hooks

The session system provides several React hooks for data management:

| Hook | Purpose | Returns |
|------|---------|---------|
| `useSessions` | Fetch session list with filters | `{sessions, isLoading, hasSessions}` |
| `useSessionNames` | Get available session names | `{sessions, totalCount, isLoading}` |
| `useSessionMetrics` | Statistical session analysis | `{metrics, isLoading}` |

### Hook Parameters

```typescript
// useSessions parameters
{
  timeFilter: TimeFilter,
  sessionIdSearch: string,
  selectedName?: string
}

// useSessionMetrics parameters  
{
  sessionNameSearch: string,
  pSize: "p50" | "p75" | "p95" | "p99" | "p99.9",
  useInterquartile: boolean,
  timeFilter: TimeFilter
}
```

Sources: [web/services/hooks/sessions.tsx:9-216]()

---

# Page: Prompts & Experiments

# Prompts & Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bifrost/app/blog/blogs/best-langsmith-alternatives/src.mdx](bifrost/app/blog/blogs/best-langsmith-alternatives/src.mdx)
- [bifrost/app/blog/blogs/open-source-monitoring-for-openai/src.mdx](bifrost/app/blog/blogs/open-source-monitoring-for-openai/src.mdx)
- [bifrost/app/components/templates/pricing/RequestLogTableV2.tsx](bifrost/app/components/templates/pricing/RequestLogTableV2.tsx)
- [bifrost/components/templates/pricing/featureTable.tsx](bifrost/components/templates/pricing/featureTable.tsx)
- [examples/qawolf/examples.ts](examples/qawolf/examples.ts)
- [web/components/shared/ProBlockerComponents/ProFeatureDialog.tsx](web/components/shared/ProBlockerComponents/ProFeatureDialog.tsx)
- [web/components/shared/ProBlockerComponents/ProFeatureWrapper.tsx](web/components/shared/ProBlockerComponents/ProFeatureWrapper.tsx)
- [web/components/shared/helicone/FeatureUpgradeCard.tsx](web/components/shared/helicone/FeatureUpgradeCard.tsx)
- [web/components/templates/datasets/datasetsPage.tsx](web/components/templates/datasets/datasetsPage.tsx)
- [web/components/templates/organization/plan/MigrateGrowthToPro.tsx](web/components/templates/organization/plan/MigrateGrowthToPro.tsx)
- [web/components/templates/organization/plan/freeBillingPage.tsx](web/components/templates/organization/plan/freeBillingPage.tsx)
- [web/components/templates/organization/plan/proBillingPage.tsx](web/components/templates/organization/plan/proBillingPage.tsx)
- [web/components/templates/pricing/contactCTA.tsx](web/components/templates/pricing/contactCTA.tsx)
- [web/components/templates/pricing/featureTable.tsx](web/components/templates/pricing/featureTable.tsx)
- [web/components/templates/pricing/pricingCompare.tsx](web/components/templates/pricing/pricingCompare.tsx)
- [web/components/templates/pricing/upgradeToProCTA.tsx](web/components/templates/pricing/upgradeToProCTA.tsx)
- [web/components/templates/prompts/experiments/table/experimentsPage.tsx](web/components/templates/prompts/experiments/table/experimentsPage.tsx)
- [web/components/templates/prompts/id/promptChatRow.tsx](web/components/templates/prompts/id/promptChatRow.tsx)
- [web/components/templates/prompts/id/promptPlayground.tsx](web/components/templates/prompts/id/promptPlayground.tsx)
- [web/components/templates/prompts/promptsPage.tsx](web/components/templates/prompts/promptsPage.tsx)
- [web/components/templates/requests/UnauthorizedView.tsx](web/components/templates/requests/UnauthorizedView.tsx)

</details>



This document covers Helicone's prompt management and experimentation system, which enables users to create, version, test, and compare LLM prompts and their outputs. The system supports both UI-based prompt creation and code-based imports, along with A/B testing capabilities through experiments.

For information about the testing playground interface, see [Testing Playground](#9). For dataset management used in experiments, see [Sessions & Tracing](#7).

## Overview

The Prompts & Experiments system consists of two main components:

- **Prompts**: Template management for LLM requests with variable substitution and versioning
- **Experiments**: A/B testing framework for comparing different prompts, models, and parameters

## Prompt Management Architecture

```mermaid
graph TB
    UI["PromptsPage"] --> CreatePrompt["useCreatePrompt hook"]
    UI --> PromptList["usePrompts hook"]
    
    CreatePrompt --> JawnAPI["Jawn Backend API"]
    PromptList --> JawnAPI
    
    JawnAPI --> PostgresPrompts[("PostgreSQL - Prompts Table")]
    JawnAPI --> PromptVersions[("PostgreSQL - Prompt Versions")]
    
    PromptPlayground["PromptPlayground"] --> MessageRenderer["MessageRendererComponent"]
    PromptPlayground --> ModelSelect["MODEL_LIST selection"]
    
    MessageRenderer --> PromptChatRow["PromptChatRow[]"]
    PromptChatRow --> VariableExtraction["Variable Extraction"]
    
    CodeImport["hpf template strings"] --> PromptHeaders["Helicone-Prompt-Id header"]
    PromptHeaders --> WorkerProxy["Worker Proxy"]
    WorkerProxy --> JawnAPI
    
    FreeTier["FreeTierLimitWrapper"] --> ProUpgrade["Pro Feature Blocking"]
```

**Sources:** [web/components/templates/prompts/promptsPage.tsx:1-361](), [web/components/templates/prompts/id/promptPlayground.tsx:1-344](), [web/components/templates/prompts/id/promptChatRow.tsx:1-766]()

## Core Prompt Data Model

```mermaid
erDiagram
    PROMPTS {
        string id PK
        string user_defined_id
        int major_version
        timestamp created_at
        json metadata
        string organization_id
    }
    
    PROMPT_VERSIONS {
        string id PK
        string prompt_id FK
        json template
        string model
        int version_number
        timestamp created_at
    }
    
    REQUESTS {
        string id PK
        string prompt_id FK
        json request_body
        json response_body
        timestamp created_at
    }
    
    EXPERIMENTS {
        string id PK
        string name
        string original_prompt_version FK
        timestamp created_at
        json metadata
    }
    
    PROMPTS ||--o{ PROMPT_VERSIONS : "has versions"
    PROMPTS ||--o{ REQUESTS : "generates"
    PROMPT_VERSIONS ||--o{ EXPERIMENTS : "used in"
```

**Sources:** [web/components/templates/prompts/promptsPage.tsx:245-273](), [web/components/templates/prompts/experiments/table/experimentsPage.tsx:228-275]()

## Prompt Creation and Editing

### UI-Based Prompt Creation

The system supports creating prompts directly through the web interface:

```mermaid
sequenceDiagram
    participant User
    participant PromptsPage
    participant CreatePrompt
    participant PromptPlayground
    participant JawnAPI
    
    User->>PromptsPage: Click "New Prompt"
    PromptsPage->>CreatePrompt: handleCreatePrompt()
    CreatePrompt->>JawnAPI: POST /v1/prompts
    Note over CreatePrompt: Creates base template with gpt-4o-mini
    JawnAPI-->>CreatePrompt: Returns prompt.id
    CreatePrompt->>PromptPlayground: Navigate to /prompts/{id}
    
    User->>PromptPlayground: Edit messages
    PromptPlayground->>MessageRenderer: Update prompt content
    MessageRenderer->>VariableExtraction: Extract {{variables}}
    VariableExtraction-->>MessageRenderer: Convert to helicone-prompt-input tags
    
    User->>PromptPlayground: Save changes
    PromptPlayground->>JawnAPI: PUT /v1/prompts/{id}
```

**Sources:** [web/components/templates/prompts/promptsPage.tsx:58-87](), [web/components/templates/prompts/id/promptPlayground.tsx:48-341]()

### Code-Based Prompt Import

Prompts can be imported from application code using the `hpf` template function:

```mermaid
graph LR
    AppCode["Application Code"] --> HPF["hpf template string"]
    HPF --> Variables["${{variable}} syntax"]
    Variables --> HeliconeHeader["Helicone-Prompt-Id header"]
    
    HeliconeHeader --> Worker["Worker Proxy"]
    Worker --> RequestCapture["Request Capture"]
    RequestCapture --> PromptRegistry["Prompt Registry"]
    
    PromptRegistry --> UIDisplay["UI Prompt Display"]
    UIDisplay --> ReadOnly["View-only in UI"]
```

The import syntax shown in the UI:
```typescript
import { hpf } from "@helicone/prompts";

const chatCompletion = await openai.chat.completions.create({
  messages: [{
    role: "user",
    content: hpf`Write a story about ${{ scene }}`,
  }],
  model: "gpt-4o-mini",
}, {
  headers: {
    "Helicone-Prompt-Id": "prompt_story",
  },
});
```

**Sources:** [web/components/templates/prompts/promptsPage.tsx:136-167]()

## Variable System

### Variable Extraction and Substitution

```mermaid
graph TB
    UserInput["User types: {{username}} said hello"] --> RegexMatch["Regex: /\{\{([^}]+)\}\}/g"]
    RegexMatch --> VariableList["variables: ['username']"]
    
    VariableList --> HeliconeTag["<helicone-prompt-input key='username' />"]
    HeliconeTag --> StoredPrompt["Stored Prompt Template"]
    
    RuntimeInput["Runtime Input: {username: 'John'}"] --> Substitution["replaceTemplateVariables()"]
    StoredPrompt --> Substitution
    Substitution --> FinalPrompt["Final: John said hello"]
    
    FinalPrompt --> LLMRequest["LLM API Request"]
```

The variable extraction logic handles both formats:
- `{{variable_name}}` - Double braces for UI
- `<helicone-prompt-input key="variable_name" />` - XML tags for storage

**Sources:** [web/components/templates/prompts/id/promptChatRow.tsx:476-516](), [web/components/templates/prompts/id/promptPlayground.tsx:60-110]()

## Prompt Playground Interface

### Message Management

```mermaid
graph TB
    PromptPlayground --> MessageList["currentChat: PromptMessage[]"]
    MessageList --> MessageRenderer["MessageRendererComponent"]
    
    MessageRenderer --> ChatRows["PromptChatRow components"]
    ChatRows --> RoleSelector["RoleButton (system/user/assistant)"]
    ChatRows --> ContentEditor["MarkdownEditor"]
    ChatRows --> FileUpload["AddFileButton (images)"]
    
    ContentEditor --> VariableDetection["extractVariables()"]
    VariableDetection --> VariableTags["Variable badge display"]
    
    PlaygroundActions["Playground Actions"] --> AddMessage["Add Message button"]
    PlaygroundActions --> ModelSelection["MODEL_LIST dropdown"]
    PlaygroundActions --> SavePrompt["Save prompt button"]
```

### Model Selection and Testing

The playground supports multiple LLM providers through the `MODEL_LIST` configuration:

```mermaid
graph LR
    ModelSelect["Model Selection"] --> OpenAI["OpenAI models"]
    ModelSelect --> Anthropic["Anthropic models"] 
    ModelSelect --> Others["Other providers"]
    
    SelectedModel["Selected Model"] --> PromptObject["PromptObject creation"]
    PromptObject --> APICall["Test API call"]
    APICall --> ResponseDisplay["Response rendering"]
```

**Sources:** [web/components/templates/prompts/id/promptPlayground.tsx:134-341](), [web/components/templates/prompts/id/promptChatRow.tsx:223-766]()

## Experiments System

### Experiment Creation Workflow

```mermaid
sequenceDiagram
    participant User
    participant ExperimentsPage
    participant StartFromPromptDialog
    participant JawnAPI
    participant ExperimentView
    
    User->>ExperimentsPage: Click "Start new experiment"
    ExperimentsPage->>ExperimentsPage: Show dropdown menu
    
    alt Start from scratch
        User->>ExperimentsPage: Select "Start from scratch"
        ExperimentsPage->>JawnAPI: POST /v2/experiment/create/empty
        JawnAPI-->>ExperimentsPage: Return experimentId
        ExperimentsPage->>ExperimentView: Navigate to /experiments/{id}
    else Start from prompt
        User->>ExperimentsPage: Select "Start from prompt"
        ExperimentsPage->>StartFromPromptDialog: Open dialog
        User->>StartFromPromptDialog: Select prompt
        StartFromPromptDialog->>JawnAPI: POST /v2/experiment/create/from-prompt
        JawnAPI-->>StartFromPromptDialog: Return experimentId
        StartFromPromptDialog->>ExperimentView: Navigate to /experiments/{id}
    end
```

### Experiment Data Management

```mermaid
graph TB
    ExperimentsPage --> ExperimentHooks["useExperimentTables hook"]
    ExperimentHooks --> JawnAPI["Jawn API"]
    
    JawnAPI --> ExperimentsList["experiments array"]
    ExperimentsList --> TableDisplay["ThemedTable display"]
    
    TableDisplay --> ExperimentRow["Individual experiment rows"]
    ExperimentRow --> ExperimentName["name field"]
    ExperimentRow --> CreatedAt["created_at timestamp"]
    ExperimentRow --> DeleteAction["Delete button"]
    
    DeleteAction --> DeleteMutation["deleteExperiment.mutateAsync()"]
    DeleteMutation --> ConfirmDialog["Delete confirmation dialog"]
```

**Sources:** [web/components/templates/prompts/experiments/table/experimentsPage.tsx:39-281]()

## Free Tier Integration

### Feature Limiting

```mermaid
graph TB
    FeatureAccess["Feature Access Check"] --> FreeTierLimit["useFeatureLimit('prompts')"]
    FreeTierLimit --> PromptCount["Current prompt count"]
    
    PromptCount --> CanCreate{"canCreate?"}
    CanCreate -->|true| EnableFeatures["Enable creation buttons"]
    CanCreate -->|false| ShowBanner["FreeTierLimitBanner"]
    
    ShowBanner --> UpgradePrompt["Upgrade to Pro messaging"]
    UpgradePrompt --> ProDialog["UpgradeProDialog"]
    
    EnableFeatures --> WrapperCheck["FreeTierLimitWrapper"]
    WrapperCheck --> ButtonStates["Button enabled/disabled states"]
```

The system enforces limits on:
- Number of prompts (free tier limit)
- Number of experiments (free tier limit)
- Advanced features requiring Pro subscription

**Sources:** [web/components/templates/prompts/promptsPage.tsx:52-178](), [web/components/templates/prompts/experiments/table/experimentsPage.tsx:53-192]()

## Integration with LLM Gateway

### Request Flow with Prompts

```mermaid
sequenceDiagram
    participant App["User Application"]
    participant Worker["Worker Proxy"]
    participant Jawn["Jawn Backend"]
    participant PromptDB["Prompt Database"]
    participant LLM["LLM Provider"]
    
    App->>Worker: Request with Helicone-Prompt-Id
    Worker->>Jawn: Log prompt usage
    Jawn->>PromptDB: Record prompt execution
    
    Worker->>LLM: Forward request to provider
    LLM-->>Worker: Return response
    Worker-->>App: Return response
    
    Worker->>Jawn: Log complete request/response
    Jawn->>PromptDB: Update prompt metrics
```

### Prompt Metadata Storage

Prompts store metadata indicating their creation source:
- `metadata.createdFromUi: true` - Created in UI (editable)
- `metadata.createdFromUi: false/undefined` - Created from code (read-only)

This determines the permission level shown in the UI with appropriate badges and editing capabilities.

**Sources:** [web/components/templates/prompts/promptsPage.tsx:284-320]()

## API Integration Points

### Key Hooks and Services

- `usePrompts()` - Fetches prompt list
- `useCreatePrompt()` - Creates new prompts  
- `useExperimentTables()` - Manages experiment data
- `useFeatureLimit()` - Enforces tier limits

### Backend Endpoints

- `POST /v1/prompts` - Create prompt
- `GET /v1/prompts` - List prompts
- `PUT /v1/prompts/{id}` - Update prompt
- `POST /v2/experiment/create/empty` - Create blank experiment
- `POST /v2/experiment/create/from-prompt` - Create experiment from prompt

**Sources:** [web/services/hooks/prompts/prompts.ts](), [web/components/templates/prompts/experiments/table/experimentsPage.tsx:76-84]()

---

# Page: Testing Playground

# Testing Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/components/templates/playground/chatPlayground.tsx](web/components/templates/playground/chatPlayground.tsx)
- [web/components/templates/playground/chatRow.tsx](web/components/templates/playground/chatRow.tsx)
- [web/components/templates/playground/functionButton.tsx](web/components/templates/playground/functionButton.tsx)
- [web/components/templates/playground/playgroundPage.tsx](web/components/templates/playground/playgroundPage.tsx)
- [web/components/templates/playground/resizeTextArea.tsx](web/components/templates/playground/resizeTextArea.tsx)
- [web/pages/api/anthropic/chat/index.ts](web/pages/api/anthropic/chat/index.ts)
- [web/pages/api/open_ai/chat/index.ts](web/pages/api/open_ai/chat/index.ts)
- [web/pages/playground.tsx](web/pages/playground.tsx)
- [web/services/hooks/playground.tsx](web/services/hooks/playground.tsx)
- [web/services/lib/providers/anthropic.ts](web/services/lib/providers/anthropic.ts)
- [web/services/lib/providers/openAI.ts](web/services/lib/providers/openAI.ts)

</details>



The Testing Playground is an interactive interface for testing and experimenting with LLM prompts across multiple models and providers. It allows users to replay existing requests, modify prompts, compare responses across models, and experiment with various parameters like temperature and max tokens.

For information about prompt management and versioning, see [Prompts & Experiments](#8). For broader request observability features, see [Request Observability](#6).

## Architecture Overview

The playground system consists of a React-based frontend interface that communicates with multiple LLM providers through dedicated API endpoints. The architecture supports both request replay from existing data and new prompt experimentation.

```mermaid
graph TB
    subgraph "Frontend Components"
        PlaygroundPage["PlaygroundPage"]
        ChatPlayground["ChatPlayground"]
        ChatRow["ChatRow"]
        FunctionButton["FunctionButton"]
    end
    
    subgraph "Hooks & Services"
        usePlaygroundPage["usePlaygroundPage"]
        fetchOpenAI["fetchOpenAI"]
        fetchAnthropic["fetchAnthropic"]
    end
    
    subgraph "API Endpoints"
        OpenAIAPI["/api/open_ai/chat"]
        AnthropicAPI["/api/anthropic/chat"]
    end
    
    subgraph "LLM Providers"
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
    end
    
    PlaygroundPage --> usePlaygroundPage
    PlaygroundPage --> ChatPlayground
    ChatPlayground --> ChatRow
    ChatPlayground --> fetchOpenAI
    ChatPlayground --> fetchAnthropic
    ChatRow --> FunctionButton
    
    fetchOpenAI --> OpenAIAPI
    fetchAnthropic --> AnthropicAPI
    
    OpenAIAPI --> OpenAI
    AnthropicAPI --> Anthropic
```

Sources: [web/components/templates/playground/playgroundPage.tsx:1-656](), [web/components/templates/playground/chatPlayground.tsx:1-651](), [web/services/hooks/playground.tsx:1-150]()

## User Interface Components

The playground interface is organized into a main content area with a chat interface and a configuration sidebar. The system supports both request replay and new prompt creation workflows.

```mermaid
graph TB
    subgraph "PlaygroundPage Layout"
        AuthHeader["AuthHeader with RequestID Input"]
        MainContent["Main Content Area"]
        ConfigSidebar["Configuration Sidebar"]
    end
    
    subgraph "Main Content"
        ChatInterface["ChatPlayground Interface"]
        LoadingState["Loading State"]
        NoDataState["No Data State"]
        NonChatState["Non-Chat Request State"]
    end
    
    subgraph "Configuration Panel"
        ModelSelect["MultiSelect Models"]
        TemperatureSlider["Temperature Control"]
        MaxTokensSlider["Max Tokens Control"]
        ToolsSection["Tools Configuration"]
        APIKeyInput["Provider API Key Input"]
    end
    
    subgraph "Chat Interface Components"
        ChatRows["ChatRow Components"]
        AddMessageBtn["Add Message Button"]
        PreviewBtn["Preview Payload Button"]
        ResetBtn["Reset Button"]
        SubmitBtn["Submit Button"]
    end
    
    PlaygroundPage --> AuthHeader
    PlaygroundPage --> MainContent
    PlaygroundPage --> ConfigSidebar
    
    MainContent --> ChatInterface
    MainContent --> LoadingState
    MainContent --> NoDataState
    MainContent --> NonChatState
    
    ConfigSidebar --> ModelSelect
    ConfigSidebar --> TemperatureSlider
    ConfigSidebar --> MaxTokensSlider
    ConfigSidebar --> ToolsSection
    ConfigSidebar --> APIKeyInput
    
    ChatInterface --> ChatRows
    ChatInterface --> AddMessageBtn
    ChatInterface --> PreviewBtn
    ChatInterface --> ResetBtn
    ChatInterface --> SubmitBtn
```

Sources: [web/components/templates/playground/playgroundPage.tsx:180-555](), [web/components/templates/playground/chatPlayground.tsx:506-647]()

## Request Flow and Data Processing

The playground processes requests through multiple stages: request loading, model configuration, prompt execution, and response handling. It supports both single and multi-model execution with latency tracking.

```mermaid
sequenceDiagram
    participant User as "User"
    participant PlaygroundPage as "PlaygroundPage"
    participant usePlaygroundPage as "usePlaygroundPage Hook"
    participant ChatPlayground as "ChatPlayground"
    participant Provider as "LLM Provider APIs"
    
    User->>PlaygroundPage: "Enter Request ID"
    PlaygroundPage->>usePlaygroundPage: "debouncedRequestId"
    usePlaygroundPage->>usePlaygroundPage: "getChat(requests)"
    usePlaygroundPage-->>PlaygroundPage: "{chat, isChat, tools, data}"
    
    User->>ChatPlayground: "Configure Models & Submit"
    ChatPlayground->>ChatPlayground: "handleSubmit(history)"
    
    loop "For Each Selected Model"
        ChatPlayground->>Provider: "API Request with Messages"
        Provider-->>ChatPlayground: "Response + Latency"
    end
    
    ChatPlayground->>ChatPlayground: "Update Chat with Responses"
    ChatPlayground-->>User: "Display Multi-Model Results"
```

Sources: [web/services/hooks/playground.tsx:103-149](), [web/components/templates/playground/chatPlayground.tsx:105-240]()

## Model Configuration and Selection

The playground supports multiple LLM providers and models, including fine-tuned models when API keys are provided. Model selection is handled through a multi-select interface with provider-specific configurations.

### Supported Providers and Models

| Provider | Configuration | Special Handling |
|----------|--------------|------------------|
| OpenAI | Temperature, Max Tokens, Tools | O1/O3 models exclude temperature/max_tokens |
| Anthropic | Temperature, Max Tokens | System messages converted to system parameter |
| Fine-tuned | User API Key Required | Fetched via `useFineTuneModels` hook |

The `playgroundModels` array from the cost package provides the base model list, which is extended with fine-tuned models when API keys are provided.

Sources: [web/components/templates/playground/playgroundPage.tsx:66-76](), [web/components/templates/playground/playgroundPage.tsx:625-655]()

## Chat Interface and Message Management

The chat interface handles complex message structures including text, images, and tool calls. Each message can be edited, minimized, copied, or deleted through the `ChatRow` component.

### Message Types and Content Handling

The system supports multiple content types within messages:

- **Text Content**: Plain string content with markdown rendering
- **Image Content**: File uploads or URL references with preview
- **Tool Calls**: Function call results with JSON formatting
- **Mixed Content**: Arrays combining text and images

```mermaid
graph TB
    subgraph "ChatRow Component States"
        ViewMode["View Mode"]
        EditMode["Edit Mode with MarkdownEditor"]
        MinimizedMode["Minimized Mode (100 chars)"]
    end
    
    subgraph "Content Type Handling"
        TextContent["Text Content"]
        ImageContent["Image Content"]
        ToolCalls["Tool Calls"]
        MixedContent["Mixed Content Array"]
    end
    
    subgraph "Message Actions"
        RoleButton["RoleButton (system/user/assistant)"]
        EditBtn["Edit Toggle"]
        MinimizeBtn["Minimize Toggle"]
        CopyBtn["Copy to Clipboard"]
        DeleteBtn["Delete Message"]
    end
    
    ChatRow --> ViewMode
    ChatRow --> EditMode
    ChatRow --> MinimizedMode
    
    ChatRow --> TextContent
    ChatRow --> ImageContent
    ChatRow --> ToolCalls
    ChatRow --> MixedContent
    
    ChatRow --> RoleButton
    ChatRow --> EditBtn
    ChatRow --> MinimizeBtn
    ChatRow --> CopyBtn
    ChatRow --> DeleteBtn
```

Sources: [web/components/templates/playground/chatRow.tsx:191-537](), [web/components/templates/playground/chatRow.tsx:288-416]()

## Tools and Function Calling

The playground supports OpenAI function calling through a tools configuration interface. Users can add, edit, and delete function definitions through the `FunctionButton` component.

### Function Tool Management

Tools are managed as `ChatCompletionTool[]` objects with the following capabilities:

- **Add Default Tool**: Inserts a weather function template
- **Edit Function**: JSON editor with validation via `MarkdownEditor`
- **Delete Function**: Removes tool from current tools array
- **Validation**: Ensures valid JSON before saving

The default tool template demonstrates the expected structure:

```typescript
{
  type: "function",
  function: {
    name: "get_current_weather",
    description: "Get the current weather in a given location",
    parameters: {
      type: "object",
      properties: {
        location: { type: "string", description: "The city and state, e.g. San Francisco, CA" },
        unit: { type: "string", enum: ["celsius", "fahrenheit"] }
      },
      required: ["location"]
    }
  }
}
```

Sources: [web/components/templates/playground/playgroundPage.tsx:457-525](), [web/components/templates/playground/functionButton.tsx:1-88]()

## Provider Integration and API Endpoints

The playground integrates with multiple LLM providers through dedicated API endpoints that handle authentication, request formatting, and response processing.

### OpenAI Integration

The OpenAI integration supports both standard and fine-tuned models through the `/api/open_ai/chat` endpoint:

**Request Processing:**
- Authentication via `getSSRHeliconeAuthClient`
- API key resolution (user-provided → admin → environment)
- Special handling for O1/O3 models (no temperature/max_tokens)
- Request routing through Helicone proxy

**Headers Configuration:**
```typescript
defaultHeaders: {
  "OpenAI-Organization": "",
  "Helicone-Property-Tag": "experiment",
  "Helicone-Auth": `Bearer ${process.env.TEST_HELICONE_API_KEY}`,
  "user": user.data.id,
  "Helicone-Property-RequestId": requestId,
}
```

### Anthropic Integration

The Anthropic integration handles system message conversion and message filtering through `/api/anthropic/chat`:

**Message Processing:**
- System messages extracted and passed as `system` parameter
- Message array filtered to remove system role messages
- Temperature and max_tokens always included (no special model handling)

Sources: [web/pages/api/open_ai/chat/index.ts:1-86](), [web/pages/api/anthropic/chat/index.ts:1-103](), [web/services/lib/providers/openAI.ts:1-45](), [web/services/lib/providers/anthropic.ts:1-31]()

## Access Control and Feature Gating

The playground is restricted to paid tier users and includes demo account protection. Access control is enforced at multiple levels:

### Tier-Based Access

```typescript
const hasAccess = useMemo(() => {
  return org?.currentOrg?.tier != "free";
}, [org?.currentOrg?.tier]);
```

When access is denied, users see a `FeatureUpgradeCard` with playground preview and upgrade prompts.

### API Endpoint Protection

Both OpenAI and Anthropic endpoints include:
- User authentication via `getSSRHeliconeAuthClient`
- Demo email blocking (`DEMO_EMAIL` constant)
- Unauthorized request rejection with 401 status

Sources: [web/components/templates/playground/playgroundPage.tsx:90-93](), [web/components/templates/playground/playgroundPage.tsx:180-193](), [web/pages/api/open_ai/chat/index.ts:17-26](), [web/pages/api/anthropic/chat/index.ts:58-65]()

---

# Page: Cost Management

# Cost Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bifrost/packages/cost/providers/mappings.ts](bifrost/packages/cost/providers/mappings.ts)
- [bifrost/packages/cost/providers/openai/index.ts](bifrost/packages/cost/providers/openai/index.ts)
- [packages/__tests__/cost/ensureOnlyOne.test.ts](packages/__tests__/cost/ensureOnlyOne.test.ts)
- [packages/cost/providers/mappings.ts](packages/cost/providers/mappings.ts)
- [packages/cost/providers/openai/index.ts](packages/cost/providers/openai/index.ts)
- [packages/cost/providers/openrouter/index.ts](packages/cost/providers/openrouter/index.ts)
- [web/packages/common/auth/server/HeliconeAuthClient.ts](web/packages/common/auth/server/HeliconeAuthClient.ts)
- [web/packages/cost/providers/mappings.ts](web/packages/cost/providers/mappings.ts)
- [web/packages/cost/providers/mistral/index.ts](web/packages/cost/providers/mistral/index.ts)
- [web/packages/cost/providers/openai/index.ts](web/packages/cost/providers/openai/index.ts)
- [worker/src/packages/cost/providers/mappings.ts](worker/src/packages/cost/providers/mappings.ts)
- [worker/src/packages/cost/providers/mistral/index.ts](worker/src/packages/cost/providers/mistral/index.ts)
- [worker/src/packages/cost/providers/openai/index.ts](worker/src/packages/cost/providers/openai/index.ts)
- [worker/src/routers/gatewayRouter.ts](worker/src/routers/gatewayRouter.ts)

</details>



This document covers Helicone's cost management system, which tracks and calculates LLM usage costs across multiple providers. The system automatically detects providers based on request URLs, applies model-specific pricing, and calculates costs based on token usage for observability and billing purposes.

For information about general request observability features, see [Request Observability](#6). For billing integration and subscription management, see [Authentication & Organizations](#5.2).

## Architecture Overview

The cost management system operates across three main components: provider detection in the Worker proxy, cost calculation engines, and pricing data management. The system supports over 20 different LLM providers with model-specific pricing.

```mermaid
graph TB
    subgraph "Worker Proxy Layer"
        GatewayRouter["gatewayRouter.ts"]
        ProviderDetection["getProviderFromTargetUrl()"]
        RequestInterception["Request Interception"]
    end
    
    subgraph "Cost Calculation Engine"
        MappingsWeb["web/.../mappings.ts"]
        MappingsWorker["worker/.../mappings.ts"]
        MappingsPackages["packages/.../mappings.ts"]
        ClickhousePriceCalc["clickhousePriceCalc()"]
    end
    
    subgraph "Provider-Specific Pricing"
        OpenAIProvider["openAIProvider"]
        AnthropicProvider["anthropicProvider"]
        GoogleProvider["googleProvider"]
        OtherProviders["20+ Other Providers"]
    end
    
    subgraph "Data Storage"
        PostgreSQL[("PostgreSQL<br/>Metadata")]
        ClickHouse[("ClickHouse<br/>Analytics")]
        TokenUsage["Token Usage Data"]
    end
    
    RequestInterception --> ProviderDetection
    ProviderDetection --> GatewayRouter
    GatewayRouter --> MappingsWorker
    
    MappingsWeb --> ClickhousePriceCalc
    MappingsWorker --> OpenAIProvider
    MappingsWeb --> AnthropicProvider
    MappingsPackages --> GoogleProvider
    
    ClickhousePriceCalc --> ClickHouse
    TokenUsage --> ClickHouse
    TokenUsage --> PostgreSQL
```

**Provider Detection and Cost Calculation Flow**

Sources: [worker/src/routers/gatewayRouter.ts:79-166](), [worker/src/packages/cost/providers/mappings.ts:107-251](), [web/packages/cost/providers/mappings.ts:107-251]()

## Provider Detection System

The system uses URL pattern matching to automatically detect LLM providers from request URLs. Each provider is defined with a regex pattern and associated cost data.

```mermaid
graph LR
    subgraph "URL Patterns"
        OpenAIPattern["openAiPattern<br/>/^https:\/\/api\.openai\.com/"]
        AnthropicPattern["anthropicPattern<br/>/^https:\/\/api\.anthropic\.com/"]
        AzurePattern["azurePattern<br/>Azure OpenAI endpoints"]
        GooglePattern["googleapis<br/>Google AI endpoints"]
    end
    
    subgraph "Provider Detection"
        GetProvider["getProviderFromTargetUrl()"]
        ProvidersArray["providers[]"]
        PatternTest["pattern.test()"]
    end
    
    subgraph "Provider Objects"
        OpenAIObj["OPENAI Provider"]
        AnthropicObj["ANTHROPIC Provider"]
        AzureObj["AZURE Provider"]
        GoogleObj["GOOGLE Provider"]
    end
    
    OpenAIPattern --> GetProvider
    AnthropicPattern --> GetProvider
    AzurePattern --> GetProvider
    GooglePattern --> GetProvider
    
    GetProvider --> ProvidersArray
    ProvidersArray --> PatternTest
    PatternTest --> OpenAIObj
    PatternTest --> AnthropicObj
    PatternTest --> AzureObj
    PatternTest --> GoogleObj
```

**Provider URL Pattern Matching System**

The `providers` array in `mappings.ts` contains provider definitions with regex patterns for URL matching:

| Provider | Pattern Example | Cost Data |
|----------|----------------|-----------|
| `OPENAI` | `^https://api\.openai\.com` | Full model pricing |
| `ANTHROPIC` | `^https://api\.anthropic\.com` | Claude model costs |
| `AZURE` | Azure OpenAI domains | Inherits OpenAI pricing |
| `GOOGLE` | `googleapis\.com` | Gemini model pricing |

Sources: [worker/src/routers/gatewayRouter.ts:152-166](), [worker/src/packages/cost/providers/mappings.ts:27-70](), [worker/src/packages/cost/providers/mappings.ts:107-251]()

## Cost Calculation Framework

The cost calculation system processes token usage data using provider-specific pricing models. Costs are calculated based on prompt tokens, completion tokens, and specialized token types like audio and cache tokens.

```mermaid
graph TB
    subgraph "Token Types"
        PromptTokens["prompt_token"]
        CompletionTokens["completion_token"]
        AudioTokens["prompt_audio_token<br/>completion_audio_token"]
        CacheTokens["prompt_cache_read_token<br/>prompt_cache_write_tokens"]
    end
    
    subgraph "Model Cost Structure"
        ModelRow["ModelRow"]
        ModelOperator["model.operator<br/>(equals/includes)"]
        ModelValue["model.value<br/>(model name)"]
        CostObject["cost: { ... }"]
    end
    
    subgraph "Cost Calculation"
        ClickhouseCalc["clickhousePriceCalc()"]
        CaseStatements["CASE WHEN statements"]
        TokenMultiplication["token_count * price_per_token"]
        SumAggregation["SUM() aggregation"]
    end
    
    PromptTokens --> CostObject
    CompletionTokens --> CostObject
    AudioTokens --> CostObject
    CacheTokens --> CostObject
    
    ModelOperator --> ModelRow
    ModelValue --> ModelRow
    CostObject --> ModelRow
    
    ModelRow --> ClickhouseCalc
    ClickhouseCalc --> CaseStatements
    CaseStatements --> TokenMultiplication
    TokenMultiplication --> SumAggregation
```

**Cost Calculation Engine Architecture**

The `ModelRow` interface defines pricing for each model with different token types:

```typescript
// Example from OpenAI provider
{
  model: {
    operator: "equals",
    value: "gpt-4o",
  },
  cost: {
    prompt_token: 0.000005,
    completion_token: 0.000015,
  },
  showInPlayground: true,
}
```

Sources: [web/packages/cost/providers/openai/index.ts:8-695](), [worker/src/packages/cost/providers/openai/index.ts:8-695](), [packages/__tests__/cost/ensureOnlyOne.test.ts:30-33]()

## Provider-Specific Implementation

Each provider implements its own cost structure through dedicated provider files. The system supports fine-grained pricing for different model variants and token types.

### OpenAI Provider Implementation

```mermaid
graph TB
    subgraph "OpenAI Models"
        GPT4["gpt-4<br/>$0.03/1k prompt<br/>$0.06/1k completion"]
        GPT4O["gpt-4o<br/>$0.005/1k prompt<br/>$0.015/1k completion"]
        GPT4OMini["gpt-4o-mini<br/>$0.00015/1k prompt<br/>$0.0006/1k completion"]
        O1Models["o1-preview, o1-mini<br/>Higher reasoning costs"]
    end
    
    subgraph "Special Features"
        VisionModels["Vision Models<br/>gpt-4-vision-preview"]
        EmbeddingModels["Embedding Models<br/>text-embedding-ada-002"]
        RealtimeModels["Realtime Models<br/>Audio token pricing"]
        CacheTokens["Cache Token Support<br/>prompt_cache_read_token"]
    end
    
    subgraph "Model Details"
        ModelDetailsMap["ModelDetailsMap"]
        SearchTerms["searchTerms[]"]
        Benchmarks["benchmarks{}"]
        Capabilities["capabilities[]"]
    end
    
    GPT4 --> ModelDetailsMap
    GPT4O --> ModelDetailsMap
    VisionModels --> ModelDetailsMap
    RealtimeModels --> CacheTokens
    
    ModelDetailsMap --> SearchTerms
    ModelDetailsMap --> Benchmarks
    ModelDetailsMap --> Capabilities
```

**OpenAI Provider Cost and Model Structure**

The OpenAI provider includes detailed model information beyond just pricing:

- **Model Variants**: Different pricing for base models, fine-tuned versions, and dated releases
- **Token Types**: Support for audio tokens in realtime models and cache tokens for optimization
- **Model Details**: Comprehensive metadata including benchmarks, capabilities, and recommendations

Sources: [web/packages/cost/providers/openai/index.ts:8-1195](), [worker/src/packages/cost/providers/openai/index.ts:8-1195]()

### Multi-Provider Support

```mermaid
graph LR
    subgraph "Provider Integrations"
        OpenAI["openAIProvider<br/>50+ models"]
        Anthropic["anthropicProvider<br/>Claude variants"]
        Google["googleProvider<br/>Gemini models"]
        Azure["azureCosts<br/>+ OpenAI costs"]
    end
    
    subgraph "Specialized Providers"
        Mistral["mistralCosts<br/>Mistral models"]
        Groq["groqCosts<br/>Fast inference"]
        Together["togetherAICosts<br/>Open source models"]
        AWS["awsBedrockCosts<br/>Bedrock models"]
    end
    
    subgraph "Aggregation"
        AllCosts["allCosts = providers.flatMap()"]
        PlaygroundModels["playgroundModels<br/>showInPlayground filter"]
        ModelNames["modelNames array"]
    end
    
    OpenAI --> AllCosts
    Anthropic --> AllCosts
    Google --> AllCosts
    Azure --> AllCosts
    Mistral --> AllCosts
    Groq --> AllCosts
    Together --> AllCosts
    AWS --> AllCosts
    
    AllCosts --> PlaygroundModels
    AllCosts --> ModelNames
```

**Multi-Provider Cost Integration**

The system aggregates costs from all providers into unified data structures:

- `allCosts`: Combined array of all provider cost definitions
- `playgroundModels`: Models available in the testing playground
- `modelNames`: Complete list of supported model names for validation

Sources: [web/packages/cost/providers/mappings.ts:277-288](), [worker/src/packages/cost/providers/mappings.ts:277-288]()

## ClickHouse Cost Calculation

The system generates complex SQL queries for ClickHouse to calculate costs efficiently at query time rather than storing pre-calculated values.

```mermaid
graph TB
    subgraph "Query Generation"
        ClickhousePriceCalc["clickhousePriceCalc(table)"]
        TableParam["table parameter<br/>(request_response_log)"]
        ProviderCases["Provider CASE statements"]
    end
    
    subgraph "Cost Calculation Logic"
        ProviderSwitch["WHEN provider = 'OPENAI'"]
        ModelSwitch["WHEN model ILIKE 'gpt-4'"]
        TokenMath["price * prompt_tokens + price * completion_tokens"]
        SumAggregation["SUM() wrapper"]
    end
    
    subgraph "Performance Considerations"
        QuerySize["Query size < 220KiB limit"]
        MaxQuerySize["ClickHouse max_query_size"]
        OptimizationStrategies["Materialized columns<br/>Pre-calculated costs<br/>Aggregation-first approach"]
    end
    
    ClickhousePriceCalc --> TableParam
    TableParam --> ProviderCases
    ProviderCases --> ProviderSwitch
    ProviderSwitch --> ModelSwitch
    ModelSwitch --> TokenMath
    TokenMath --> SumAggregation
    
    SumAggregation --> QuerySize
    QuerySize --> MaxQuerySize
    MaxQuerySize --> OptimizationStrategies
```

**ClickHouse Query Generation and Performance**

The cost calculation generates massive CASE statements for each provider and model combination. The test suite ensures queries stay under ClickHouse's 256 KiB limit.

Example structure:
```sql
CASE
  WHEN (provider = 'OPENAI') THEN (
    CASE
      WHEN (model ILIKE 'gpt-4o') THEN 5000 * prompt_tokens + 15000 * completion_tokens
      WHEN (model ILIKE 'gpt-4') THEN 30000 * prompt_tokens + 60000 * completion_tokens
      ...
    END
  )
  WHEN (provider = 'ANTHROPIC') THEN (...)
END
```

Sources: [packages/__tests__/cost/ensureOnlyOne.test.ts:17-33](), [packages/cost/index.ts:3]()

## Gateway Integration

The cost management system integrates with the gateway router to track provider usage and apply cost calculations to proxied requests.

```mermaid
graph TB
    subgraph "Request Flow"
        IncomingRequest["Incoming LLM Request"]
        TargetURL["Helicone-Target-Url header"]
        ProviderDetection["getProvider()"]
        RateLimiting["rateLimitUnapprovedDomains()"]
    end
    
    subgraph "Provider Resolution"
        URLValidation["validateURL()"]
        DomainApproval["isApprovedDomain()"]
        PatternMatching["providers.find(pattern.test)"]
        ProviderResult["Provider object with costs"]
    end
    
    subgraph "Cost Context"
        ProxyForwarder["proxyForwarder()"]
        RequestLogging["Request/Response logging"]
        TokenExtraction["Extract token counts"]
        CostCalculation["Apply provider costs"]
    end
    
    IncomingRequest --> TargetURL
    TargetURL --> ProviderDetection
    ProviderDetection --> URLValidation
    URLValidation --> DomainApproval
    DomainApproval --> PatternMatching
    PatternMatching --> ProviderResult
    
    ProviderResult --> RateLimiting
    RateLimiting --> ProxyForwarder
    ProxyForwarder --> RequestLogging
    RequestLogging --> TokenExtraction
    TokenExtraction --> CostCalculation
```

**Gateway Router Cost Integration**

The `gatewayRouter` identifies providers and passes cost context through the proxy forwarding pipeline:

1. **URL Analysis**: Extract target URL from headers or fallback configuration
2. **Provider Matching**: Use regex patterns to identify LLM provider
3. **Rate Limiting**: Apply limits for unapproved domains (10K requests/day)
4. **Cost Context**: Pass provider information for downstream cost calculation

Sources: [worker/src/routers/gatewayRouter.ts:79-194](), [worker/src/routers/gatewayRouter.ts:22-24](), [worker/src/routers/gatewayRouter.ts:239-280]()

## Model Playground Integration

The cost system provides model availability data for the testing playground, filtering models based on the `showInPlayground` flag.

```mermaid
graph LR
    subgraph "Model Filtering"
        AllProviders["providers[]"]
        CostFilter["costs?.filter(showInPlayground)"]
        ModelExtraction["map(cost.model.value)"]
        PlaygroundModels["playgroundModels[]"]
    end
    
    subgraph "Playground Data"
        ModelName["model.name"]
        ProviderName["model.provider"]
        ModelCount["417 playground models"]
    end
    
    subgraph "Provider Distribution"
        OpenAIModels["50+ OpenAI models"]
        AnthropicModels["7 Claude variants"]
        AzureModels["Azure + OpenAI models"]
        OtherProviders["20+ other providers"]
    end
    
    AllProviders --> CostFilter
    CostFilter --> ModelExtraction
    ModelExtraction --> PlaygroundModels
    
    PlaygroundModels --> ModelName
    PlaygroundModels --> ProviderName
    PlaygroundModels --> ModelCount
    
    ModelCount --> OpenAIModels
    ModelCount --> AnthropicModels
    ModelCount --> AzureModels
    ModelCount --> OtherProviders
```

**Playground Model Availability System**

The playground uses filtered model data to present available models for testing:

- **Filtering Logic**: Only models with `showInPlayground: true` are available
- **Provider Context**: Each model includes its provider for proper routing
- **Cost Awareness**: Users can see relative costs when selecting models

Sources: [web/packages/cost/providers/mappings.ts:253-270](), [packages/__tests__/cost/ensureOnlyOne.test.ts:35-420]()

---

# Page: User Onboarding

# User Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/components/templates/welcome/diffHighlight.tsx](web/components/templates/welcome/diffHighlight.tsx)
- [web/components/templates/welcome/steps/codeIntegration.tsx](web/components/templates/welcome/steps/codeIntegration.tsx)
- [web/components/templates/welcome/steps/features.tsx](web/components/templates/welcome/steps/features.tsx)
- [web/components/templates/welcome/steps/generateAPIKey.tsx](web/components/templates/welcome/steps/generateAPIKey.tsx)
- [web/components/templates/welcome/steps/getStarted.tsx](web/components/templates/welcome/steps/getStarted.tsx)
- [web/components/templates/welcome/steps/integrations.tsx](web/components/templates/welcome/steps/integrations.tsx)
- [web/components/templates/welcome/steps/providerIntegrations.tsx/anthropicSnippets.tsx](web/components/templates/welcome/steps/providerIntegrations.tsx/anthropicSnippets.tsx)
- [web/components/templates/welcome/steps/providerIntegrations.tsx/azureSnippets.tsx](web/components/templates/welcome/steps/providerIntegrations.tsx/azureSnippets.tsx)
- [web/components/templates/welcome/steps/providerIntegrations.tsx/openAISnippets.tsx](web/components/templates/welcome/steps/providerIntegrations.tsx/openAISnippets.tsx)
- [web/components/templates/welcome/steps/stepList.tsx](web/components/templates/welcome/steps/stepList.tsx)
- [web/components/templates/welcome/steps/userSettings.tsx](web/components/templates/welcome/steps/userSettings.tsx)
- [web/pages/onboarding/integrate/proxy/index.tsx](web/pages/onboarding/integrate/proxy/index.tsx)
- [web/pages/welcome.tsx](web/pages/welcome.tsx)
- [web/public/assets/welcome/dark.png](web/public/assets/welcome/dark.png)
- [web/public/assets/welcome/light.png](web/public/assets/welcome/light.png)
- [web/public/static/logo-clear.png](web/public/static/logo-clear.png)

</details>



This document describes the new user onboarding flow in Helicone, which guides users through setting up their first integration and exploring key features. The onboarding system helps users get started with LLM observability by walking them through API key generation, integration setup, and feature discovery.

For information about authentication and organization management, see [Authentication & Organizations](#5.2). For gateway integration details beyond the onboarding flow, see [Gateway Integration](#12).

## Overview

The user onboarding system is implemented as a multi-step wizard that guides new users through:

1. Organization creation and setup
2. Integration method selection and API key generation
3. Code integration with their LLM providers
4. Feature exploration and tooling overview

The onboarding flow is accessible via the `/welcome` and `/onboarding` routes and provides interactive code examples with syntax highlighting for multiple providers and programming languages.

## Onboarding Flow Architecture

```mermaid
graph TD
    Welcome["/welcome"] --> Redirect["Router redirect"]
    Redirect --> OnboardingPage["/onboarding"]
    
    OnboardingPage --> StepList["StepList component"]
    StepList --> Step1["Create Organization"]
    StepList --> Step2["Integrate with Helicone"]
    StepList --> Step3["Send First Event"]
    StepList --> Step4["Explore Features"]
    
    Step2 --> GenerateAPIKey["GenerateAPIKey component"]
    GenerateAPIKey --> IntegrationMethod{"Integration Method"}
    
    IntegrationMethod --> ProxyMethod["Proxy Integration"]
    IntegrationMethod --> AsyncMethod["Async Integration"]
    
    ProxyMethod --> ProviderSelection["Provider Selection"]
    ProviderSelection --> OpenAISnippets["OpenAI Integration"]
    ProviderSelection --> AzureSnippets["Azure Integration"] 
    ProviderSelection --> AnthropicSnippets["Anthropic Integration"]
    
    Step4 --> Features["Features component"]
    Features --> CustomProperties["Custom Properties"]
    Features --> PromptTemplating["Prompt Templating"]
    Features --> Caching["Response Caching"]
```

Sources: [web/pages/welcome.tsx:14-16](), [web/components/templates/welcome/steps/stepList.tsx:10-51](), [web/components/templates/welcome/steps/generateAPIKey.tsx:44-49]()

## Step Components

The onboarding flow consists of several step components that handle different phases of user setup:

### Step Navigation System

```mermaid
graph LR
    StepList["StepList component"] --> StepState["currentStep state"]
    StepState --> Step1["Step 1: Organization"]
    StepState --> Step2["Step 2: Integration"]
    StepState --> Step3["Step 3: First Event"]
    StepState --> Step4["Step 4: Features"]
    
    Step1 --> SetStep["setStep(2)"]
    Step2 --> SetStep
    Step3 --> SetStep
    Step4 --> Dashboard["Navigate to Dashboard"]
```

Sources: [web/components/templates/welcome/steps/stepList.tsx:3-8](), [web/components/templates/welcome/steps/stepList.tsx:134-142]()

### API Key Generation Component

The `GenerateAPIKey` component handles both the generation of Helicone API keys and the display of integration code examples:

```mermaid
graph TD
    GenerateAPIKey["GenerateAPIKey component"] --> UseEffect["useEffect hook"]
    UseEffect --> GenerateAPIKeyHelper["generateAPIKeyHelper"]
    GenerateAPIKeyHelper --> APIKeyState["apiKey state"]
    
    GenerateAPIKey --> IntegrationMethod{"selectedIntegrationMethod"}
    IntegrationMethod --> ProxyFlow["proxy flow"]
    IntegrationMethod --> AsyncFlow["async flow"]
    
    ProxyFlow --> ProviderSelection["Provider Selection UI"]
    ProviderSelection --> OpenAISnippets["OpenAISnippets component"]
    ProviderSelection --> AzureSnippets["AzureSnippets component"]
    ProviderSelection --> AnthropicSnippets["AnthropicSnippets component"]
    
    AsyncFlow --> AsyncCodeSamples["ASYNC_CODE_CONVERTS"]
    AsyncCodeSamples --> NodeJS["Node.js samples"]
    AsyncCodeSamples --> Python["Python samples"]
    
    APIKeyState --> DiffHighlight["DiffHighlight component"]
```

Sources: [web/components/templates/welcome/steps/generateAPIKey.tsx:71-100](), [web/components/templates/welcome/steps/generateAPIKey.tsx:17-42](), [web/components/templates/welcome/steps/generateAPIKey.tsx:105-194]()

## Integration Methods

### Proxy Integration

The proxy integration method changes the base URL of LLM provider SDKs to route through Helicone's gateway:

| Provider | Base URL | Headers Required |
|----------|----------|------------------|
| OpenAI | `https://oai.helicone.ai/v1` | `Helicone-Auth: Bearer {apiKey}` |
| Azure | `https://oai.helicone.ai/openai/deployments/{deployment}` | `Helicone-Auth`, `Helicone-OpenAI-Api-Base` |
| Anthropic | `https://anthropic.helicone.ai` | `Helicone-Auth: Bearer {apiKey}` |

Sources: [web/pages/onboarding/integrate/proxy/index.tsx:8-110](), [web/components/templates/welcome/steps/providerIntegrations.tsx/openAISnippets.tsx:21-29]()

### Async Integration

The async integration uses the `HeliconeAsyncLogger` to capture requests without modifying existing code:

```typescript
// Node.js example from codebase
const logger = new HeliconeAsyncLogger({
  apiKey: "Bearer {key}",
  providers: { openAI: OpenAI, anthropic: Anthropic }
});
logger.init();
```

Sources: [web/components/templates/welcome/steps/generateAPIKey.tsx:18-29](), [web/components/templates/welcome/steps/generateAPIKey.tsx:30-41]()

## Code Highlighting System

The onboarding flow uses a sophisticated code highlighting system to display integration examples:

```mermaid
graph TD
    DiffHighlight["DiffHighlight component"] --> PrismReactRenderer["prism-react-renderer"]
    DiffHighlight --> LangMappings["LANG_MAPPINGS"]
    DiffHighlight --> NewLines["newLines prop"]
    DiffHighlight --> OldLines["oldLines prop"]
    
    LangMappings --> TypeScript["typescript"]
    LangMappings --> Python["python"]
    LangMappings --> Bash["bash/curl"]
    
    NewLines --> GreenHighlight["Green background"]
    OldLines --> RedHighlight["Red background"]
    
    DiffHighlight --> ClipboardButton["Copy to clipboard"]
    ClipboardButton --> NotificationSystem["useNotification"]
```

Sources: [web/components/templates/welcome/diffHighlight.tsx:9-19](), [web/components/templates/welcome/diffHighlight.tsx:33-113]()

## Provider Integration Components

Each provider has a dedicated component that generates code snippets for multiple programming languages:

### OpenAI Integration Component

```mermaid
graph TD
    OpenAISnippets["OpenAISnippets component"] --> CodeConverts["CODE_CONVERTS object"]
    CodeConverts --> TypeScriptCode["TypeScript snippet"]
    CodeConverts --> PythonCode["Python snippet"]
    CodeConverts --> CurlCode["cURL snippet"]
    
    OpenAISnippets --> DiffLines["DIFF_LINES mapping"]
    DiffLines --> HighlightLines["Line highlighting config"]
    
    OpenAISnippets --> LanguageButtons["Language selection buttons"]
    LanguageButtons --> SetLang["setLang state"]
    SetLang --> DiffHighlight["DiffHighlight rendering"]
```

Sources: [web/components/templates/welcome/steps/providerIntegrations.tsx/openAISnippets.tsx:8-40](), [web/components/templates/welcome/steps/providerIntegrations.tsx/openAISnippets.tsx:105-115]()

## Features Exploration

The final onboarding step introduces users to key Helicone features through interactive tabs:

```mermaid
graph TD
    Features["Features component"] --> TabsComponent["Tabs UI component"]
    TabsComponent --> CustomProperties["Custom Properties tab"]
    TabsComponent --> PromptTemplating["Prompt Templating tab"]
    TabsComponent --> CachingTab["Caching tab"]
    
    CustomProperties --> PropertiesCode["Helicone-Property headers"]
    PromptTemplating --> HPFFunction["hpf template function"]
    CachingTab --> CacheHeader["Helicone-Cache-Enabled header"]
    
    Features --> ExternalLinks["Documentation links"]
    ExternalLinks --> DocsLink["docs.helicone.ai"]
    ExternalLinks --> CommunityLink["helicone.ai/community"]
```

Sources: [web/components/templates/welcome/steps/features.tsx:32-56](), [web/components/templates/welcome/steps/features.tsx:57-149]()

## Navigation and State Management

The onboarding flow maintains state through props and manages navigation between steps:

```mermaid
graph TD
    OnboardingState["Onboarding State"] --> CurrentStep["currentStep"]
    OnboardingState --> APIKey["apiKey"]
    OnboardingState --> IntegrationMethod["selectedIntegrationMethod"]
    
    Navigation["Navigation Methods"] --> PreviousStep["previousStep()"]
    Navigation --> NextStep["nextStep()"]
    Navigation --> SetCurrentStep["setCurrentStep()"]
    
    StepButtons["Step Navigation"] --> BackButton["Back button"]
    StepButtons --> NextButton["Next button"]
    StepButtons --> DashboardButton["Go to dashboard"]
    
    BackButton --> PreviousStep
    NextButton --> NextStep
    DashboardButton --> ExitOnboarding["Exit to main app"]
```

Sources: [web/components/templates/welcome/steps/features.tsx:6-10](), [web/components/templates/welcome/steps/features.tsx:161-173](), [web/components/templates/welcome/steps/stepList.tsx:3-8]()

## File Organization

The onboarding system is organized into several key directories and components:

- **Main Pages**: [web/pages/welcome.tsx](), [web/pages/onboarding/integrate/proxy/index.tsx]()
- **Step Components**: [web/components/templates/welcome/steps/]()
- **Provider Integrations**: [web/components/templates/welcome/steps/providerIntegrations.tsx/]()
- **Utilities**: [web/components/templates/welcome/diffHighlight.tsx](), [web/utils/generateAPIKeyHelper.ts]()

The onboarding flow leverages the broader Helicone architecture including the organization context, notification system, and authentication framework to provide a seamless user experience.

Sources: [web/components/templates/welcome/steps/generateAPIKey.tsx:2-15](), [web/components/templates/welcome/steps/features.tsx:1-4]()

---

# Page: Gateway Integration

# Gateway Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started/integration-method/gateway.mdx](docs/getting-started/integration-method/gateway.mdx)
- [docs/integrations/azure/curl.mdx](docs/integrations/azure/curl.mdx)
- [docs/integrations/azure/javascript.mdx](docs/integrations/azure/javascript.mdx)
- [docs/integrations/azure/langchain.mdx](docs/integrations/azure/langchain.mdx)
- [docs/integrations/azure/python.mdx](docs/integrations/azure/python.mdx)
- [docs/integrations/openai/curl.mdx](docs/integrations/openai/curl.mdx)
- [docs/integrations/openai/javascript.mdx](docs/integrations/openai/javascript.mdx)
- [docs/integrations/openai/langchain.mdx](docs/integrations/openai/langchain.mdx)
- [docs/integrations/openai/llamaindex.mdx](docs/integrations/openai/llamaindex.mdx)
- [docs/integrations/openai/python.mdx](docs/integrations/openai/python.mdx)
- [docs/snippets/strings.mdx](docs/snippets/strings.mdx)

</details>



The Gateway Integration provides a unified method for routing requests to any LLM provider through Helicone's observability platform. This integration method allows applications to send requests to multiple providers through a single endpoint while maintaining full access to Helicone's monitoring, caching, rate limiting, and analytics features.

For information about alternative integration methods, see [Worker Proxy Service](#3) for direct proxy integration and [Custom Integration](/getting-started/integration-method/custom) for manual logging approaches.

## Gateway Architecture Overview

The Gateway Integration operates as a transparent proxy layer that intercepts LLM requests, applies Helicone features, and forwards them to the target provider. The system uses special HTTP headers to determine routing destinations and apply configurations.

**Gateway Request Flow**

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Gateway as "gateway.helicone.ai"
    participant Worker as "Cloudflare Worker"
    participant Provider as "LLM Provider API"
    participant Jawn as "Jawn Backend"
    
    Client->>Gateway: "POST /v1/chat/completions"
    note over Client,Gateway: "Headers: Helicone-Auth, Helicone-Target-Url"
    Gateway->>Worker: "Route to Worker Proxy"
    Worker->>Worker: "Apply rate limits, caching"
    Worker->>Provider: "Forward to target provider"
    Provider->>Worker: "Return LLM response"
    Worker->>Client: "Return response to client"
    
    par "Async Logging"
        Worker->>Jawn: "Log request/response data"
        Jawn->>Jawn: "Process and store metrics"
    end
```

Sources: [docs/getting-started/integration-method/gateway.mdx:1-376]()

## Request Routing Mechanism

The Gateway uses HTTP headers to determine where to route requests. The primary mechanism involves replacing the original provider's base URL with `gateway.helicone.ai` and specifying the target through headers.

**Header-Based Routing Configuration**

| Header | Purpose | Example Value |
|--------|---------|---------------|
| `Helicone-Auth` | Authentication | `Bearer <api-key>` |
| `Helicone-Target-Url` | Target provider URL | `https://api.openai.com` |
| `Helicone-Target-Provider` | Provider identifier | `OpenAI` |
| `Helicone-Model-Override` | Model name override | `gpt-4` |

**URL Path Transformation Examples**

The Gateway transforms provider-specific URLs to use the unified endpoint:

- `api.openai.com/v1/chat/completions` → `gateway.helicone.ai/v1/chat/completions`
- `api.anthropic.com/v1/messages` → `gateway.helicone.ai/v1/messages`  
- `api.groq.com/openai/v1/chat/completions` → `gateway.helicone.ai/openai/v1/chat/completions`

Sources: [docs/getting-started/integration-method/gateway.mdx:12-25]()

## SDK Configuration Patterns

Different SDKs require specific configuration approaches to work with the Gateway Integration. The following patterns demonstrate how to configure popular LLM SDKs.

**Gateway Integration Components**

```mermaid
graph TB
    subgraph "Client SDKs"
        OpenAI["OpenAI SDK<br/>base_url modification"]
        LangChain["LangChain<br/>baseURL override"]
        LlamaIndex["LlamaIndex<br/>Settings.llm config"]
        Curl["cURL<br/>direct HTTP calls"]
    end
    
    subgraph "Gateway Layer"
        GatewayEndpoint["gateway.helicone.ai"]
        HeaderProcessor["Header Processor<br/>Helicone-Target-Url<br/>Helicone-Auth"]
    end
    
    subgraph "Provider Routing"
        OpenAIProvider["api.openai.com"]
        AnthropicProvider["api.anthropic.com"]
        GroqProvider["api.groq.com"]
        CustomProvider["Custom Provider<br/>unapproved domains"]
    end
    
    OpenAI --> GatewayEndpoint
    LangChain --> GatewayEndpoint
    LlamaIndex --> GatewayEndpoint
    Curl --> GatewayEndpoint
    
    GatewayEndpoint --> HeaderProcessor
    HeaderProcessor --> OpenAIProvider
    HeaderProcessor --> AnthropicProvider
    HeaderProcessor --> GroqProvider
    HeaderProcessor --> CustomProvider
```

**OpenAI SDK Configuration**

For OpenAI v4+ SDK, the configuration modifies the `baseURL` and adds authentication headers:

```javascript
const openai = new OpenAI({
  baseURL: "https://gateway.helicone.ai",
  defaultHeaders: {
    "Helicone-Auth": `Bearer ${process.env.HELICONE_API_KEY}`,
    "Helicone-Target-Url": "https://api.openai.com",
  },
});
```

**LangChain Configuration**

LangChain integration follows similar patterns with framework-specific initialization:

```python
from langchain_openai import OpenAI

llm = OpenAI(
  base_url="https://gateway.helicone.ai/v1",
  default_headers={
    "Helicone-Auth": f"Bearer {os.getenv('HELICONE_API_KEY')}",
    "Helicone-Target-Url": "https://api.openai.com"
  }
)
```

Sources: [docs/getting-started/integration-method/gateway.mdx:29-199](), [docs/integrations/openai/javascript.mdx:37-46](), [docs/integrations/openai/langchain.mdx:27-54]()

## Provider Domain Management

The Gateway supports both approved and unapproved domains with different feature sets and rate limits. Approved domains receive full feature support including cost tracking and dedicated subdomains.

**Approved Provider Domains**

```mermaid
graph TB
    subgraph "Tier 1 Providers"
        OpenAI["OpenAI<br/>api.openai.com<br/>Dedicated: oai.helicone.ai"]
        Anthropic["Anthropic<br/>api.anthropic.com<br/>Dedicated: anthropic.helicone.ai"]
        Azure["Azure OpenAI<br/>*.openai.azure.com<br/>Full cost support"]
    end
    
    subgraph "Tier 2 Providers"
        TogetherAI["Together-AI<br/>api.together.xyz<br/>together.helicone.ai"]
        Groq["Groq<br/>api.groq.com<br/>groq.helicone.ai"]
        Fireworks["Fireworks<br/>api.fireworks.ai<br/>fireworks.helicone.ai"]
    end
    
    subgraph "Limited Providers"
        Unapproved["Unapproved Domains<br/>10,000 req/day<br/>1 req/second limit"]
        Bedrock["AWS Bedrock<br/>No cost support<br/>bedrock.helicone.ai"]
    end
    
    subgraph "Gateway Features"
        CostTracking["Cost Tracking"]
        RateLimit["Rate Limiting"]
        Caching["Response Caching"] 
        Analytics["Request Analytics"]
    end
    
    OpenAI --> CostTracking
    Anthropic --> CostTracking
    Azure --> CostTracking
    TogetherAI --> RateLimit
    Groq --> Caching
    Unapproved --> Analytics
```

**Provider Support Matrix**

The Gateway maintains an approved domains list with varying levels of support:

| Provider Category | Rate Limits | Cost Support | Dedicated Domain |
|------------------|-------------|--------------|------------------|
| Tier 1 (OpenAI, Anthropic) | No limits | ✅ Full | ✅ Available |
| Tier 2 (Together, Groq) | Standard | ✅ Full | ✅ Available |
| Azure/Google | Standard | ✅ Full | ❌ N/A |
| Unapproved | 10k/day, 1/sec | ❌ None | ❌ N/A |

**Domain Approval Process**

For unapproved domains, users must contact engineering@helicone.ai with domain verification:

```bash
# DNS verification requirement for personal deployments
TXT record: hconeai-verification=true
```

Sources: [docs/getting-started/integration-method/gateway.mdx:313-376]()

## Request Processing Pipeline

The Gateway processes requests through multiple stages including authentication, routing, feature application, and logging. The system uses automated model mapping for unsupported models.

**Gateway Processing Flow**

```mermaid
flowchart TD
    Request["Incoming Request<br/>gateway.helicone.ai"] --> Auth["Authentication Check<br/>Helicone-Auth header"]
    Auth --> Target["Target Resolution<br/>Helicone-Target-Url"]
    Target --> Features["Feature Application<br/>Rate Limits, Caching"]
    Features --> Forward["Forward to Provider<br/>Original request format"]
    Forward --> Response["Provider Response"]
    Response --> Log["Async Logging<br/>Request/Response data"]
    Log --> Return["Return to Client"]
    
    Target --> Mapper["Model Mapper<br/>Unsupported models"]
    Mapper --> AutoMap["Automated Mapping<br/>24hr job cycle"]
    AutoMap --> Features
    
    Auth -->|"Invalid"| Error["Return 401 Error"]
    Target -->|"Unapproved"| RateCheck["Rate Limit Check<br/>10k/day, 1/sec"]
    RateCheck -->|"Exceeded"| Error429["Return 429 Error"]
    RateCheck -->|"OK"| Features
```

**Model Mapping System**

The Gateway includes an automated model mapping system for unsupported models:

1. **Automatic Detection**: Unknown models trigger automated schema detection
2. **Mapping Job**: Runs every 24 hours to process pending mappings  
3. **Schema Intelligence**: Determines appropriate provider schema automatically
4. **Expedited Processing**: Available through engineering contact

The system displays "Model is pending mapping" during the initial mapping period while requests continue to be processed and logged.

Sources: [docs/getting-started/integration-method/gateway.mdx:354-365]()

## Advanced Configuration Features

The Gateway supports advanced configuration options for complex deployment scenarios including Azure OpenAI, Vertex AI, and multi-provider setups.

**Azure OpenAI Integration**

Azure OpenAI requires specific configuration for deployment names and API versions:

```javascript
const client = new OpenAI({
  baseURL: "https://gateway.helicone.ai/openai/deployments/[DEPLOYMENT_NAME]",
  defaultHeaders: {
    "Helicone-Auth": `Bearer ${process.env.HELICONE_API_KEY}`,
    "Helicone-OpenAI-API-Base": "https://[DOMAIN].openai.azure.com/",
    "api-key": process.env.AZURE_OPENAI_API_KEY
  },
  defaultQuery: {
    "api-version": "[API_VERSION]"
  },
});
```

**Vertex AI Configuration**

Google Vertex AI integration requires specialized endpoint configuration:

```javascript
const vertex_ai = new VertexAI({
  project: project,
  location: location,
  apiEndpoint: "gateway.helicone.ai",
});

const customHeaders = new Headers({
  "Helicone-Auth": `Bearer ${process.env.HELICONE_API_KEY}`,
  "Helicone-Target-URL": "https://[LOCATION]-aiplatform.googleapis.com",
});
```

**Integration Testing**

Gateway integration can be tested using cURL commands that demonstrate the header-based routing:

```bash
curl --request POST \
  --url https://gateway.helicone.ai/v1/chat/completions \
  --header 'Helicone-Auth: Bearer [HELICONE_KEY]' \
  --header 'Helicone-Target-Url: https://api.openai.com' \
  --header 'Content-Type: application/json' \
  --data '{"model": "gpt-3.5-turbo", "messages": [{"role": "user", "content": "test"}]}'
```

Sources: [docs/getting-started/integration-method/gateway.mdx:66-120](), [docs/integrations/azure/javascript.mdx:31-44](), [docs/getting-started/integration-method/gateway.mdx:179-198]()

---

# Page: Self-Hosting & Deployment

# Self-Hosting & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPER_README.md](DEVELOPER_README.md)
- [README.md](README.md)
- [bifrost/app/blog/blogs/sam-2/metadata.json](bifrost/app/blog/blogs/sam-2/metadata.json)
- [bifrost/app/blog/blogs/sam-2/src.mdx](bifrost/app/blog/blogs/sam-2/src.mdx)
- [bifrost/app/blog/blogs/self-hosting-journey/src.mdx](bifrost/app/blog/blogs/self-hosting-journey/src.mdx)
- [bifrost/app/blog/blogs/self-hosting-launch/metadata.json](bifrost/app/blog/blogs/self-hosting-launch/metadata.json)
- [bifrost/app/blog/blogs/self-hosting-launch/src.mdx](bifrost/app/blog/blogs/self-hosting-launch/src.mdx)
- [bifrost/public/static/blog/sam-2-cover.webp](bifrost/public/static/blog/sam-2-cover.webp)
- [bifrost/public/static/blog/sam-vs-sam-2.webp](bifrost/public/static/blog/sam-vs-sam-2.webp)
- [bifrost/public/static/blog/self-hosting-launch/self-hosting.webp](bifrost/public/static/blog/self-hosting-launch/self-hosting.webp)
- [bifrost/public/static/blog/self-hosting-launch/thumbanail.webp](bifrost/public/static/blog/self-hosting-launch/thumbanail.webp)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/helicone-compose.sh](docker/helicone-compose.sh)
- [docs/getting-started/self-host/cloud.mdx](docs/getting-started/self-host/cloud.mdx)
- [docs/getting-started/self-host/docker.mdx](docs/getting-started/self-host/docker.mdx)
- [docs/getting-started/self-host/kubernetes.mdx](docs/getting-started/self-host/kubernetes.mdx)

</details>



This document covers the deployment and self-hosting options for Helicone, including Docker Compose setup, Kubernetes deployment, and cloud infrastructure configuration. It provides technical guidance for running Helicone within your own infrastructure while maintaining all core observability features.

For information about integrating applications with Helicone services, see [Gateway Integration](#12). For development and testing workflows, see [Development & Testing](#14).

## Deployment Options Overview

Helicone supports multiple deployment strategies depending on your infrastructure requirements and scale:

- **Docker Compose**: Simplified single-node deployment for development and small-scale production
- **Kubernetes**: Enterprise-scale deployment with Helm charts for horizontal scaling
- **Cloud**: Single-node cloud deployment on AWS, GCP, or other providers

## Docker Compose Deployment

### Quick Start

The simplest way to deploy Helicone is using the provided Docker Compose configuration:

```bash
git clone https://github.com/Helicone/helicone.git
cd helicone/docker
cp .env.example .env
./helicone-compose.sh helicone up
```

This launches the complete Helicone stack at `localhost:3000` with all core services.

Sources: [README.md:88-107](), [docker/helicone-compose.sh:1-138]()

### Service Architecture

```mermaid
graph TB
    subgraph "Infrastructure Services"
        db["db<br/>(PostgreSQL)"]
        clickhouse["clickhouse<br/>(ClickHouse)"]
        minio["minio<br/>(MinIO S3)"]
        mailhog["mailhog<br/>(SMTP)"]
        migrations["migrations<br/>(Flyway + CH)"]
    end
    
    subgraph "Core Services"
        jawn["jawn<br/>(Express API)"]
        web["web<br/>(Next.js)"]
    end
    
    subgraph "Worker Services"
        worker_openai["worker-openai-proxy<br/>(Port 8787)"]
        worker_api["worker-helicone-api<br/>(Port 8788)"]
        worker_gateway["worker-gateway-api<br/>(Port 8789)"]
        worker_anthropic["worker-anthropic-proxy<br/>(Port 8790)"]
        worker_generate["worker-generate-api<br/>(Port 8791)"]
    end
    
    web --> jawn
    jawn --> db
    jawn --> clickhouse
    jawn --> minio
    workers --> jawn
    migrations --> db
    migrations --> clickhouse
```

The Docker Compose configuration defines services using profiles to control which components are deployed:

- **Default profile**: Infrastructure services only (`db`, `clickhouse`, `minio`, `mailhog`, `migrations`)
- **include-helicone**: Adds core services (`jawn`, `web`)
- **dev**: Development versions with hot reload (`jawn-dev`, `web-dev`)
- **workers**: Worker proxy services
- **kafka**: Message queue infrastructure (`zookeeper`, `kafka`)

Sources: [docker/docker-compose.yml:1-439]()

### Profile Management

The `helicone-compose.sh` script simplifies profile management:

```bash
# Infrastructure only
./helicone-compose.sh infra up

# Full Helicone stack
./helicone-compose.sh helicone up

# Development mode with hot reload
./helicone-compose.sh dev up

# All services including workers
./helicone-compose.sh all up
```

Sources: [docker/helicone-compose.sh:49-76]()

### Core Service Configuration

#### Jawn Service
The `jawn` service runs the Express.js backend API on port 8585:

```mermaid
graph LR
    jawn_container["jawn<br/>(helicone-jawn)"] --> jawn_port["8585"]
    jawn_container --> db_conn["postgres://db:5432"]
    jawn_container --> ch_conn["http://clickhouse:8123"]
    jawn_container --> s3_conn["http://minio:9000"]
```

Key environment variables:
- `PORT`: 8585
- `SUPABASE_DATABASE_URL`: PostgreSQL connection
- `CLICKHOUSE_CREDS`: ClickHouse configuration JSON
- `S3_ENDPOINT`: MinIO endpoint for object storage

Sources: [docker/docker-compose.yml:109-144]()

#### Web Service
The `web` service runs the Next.js frontend on port 3000:

Environment configuration includes:
- `NEXT_PUBLIC_HELICONE_JAWN_SERVICE`: Backend API URL
- `NEXT_PUBLIC_BETTER_AUTH`: Authentication mode
- `DATABASE_URL`: Direct PostgreSQL access
- `CLICKHOUSE_HOST`: ClickHouse connection

Sources: [docker/docker-compose.yml:145-175]()

### Development Mode

Development mode provides hot reload capabilities:

```bash
./helicone-compose.sh dev up
```

This runs:
- `jawn-dev`: Express server with `yarn dev` and volume mounting
- `web-dev`: Next.js with `yarn dev:local -p 3000` and volume mounting

Development containers mount source directories for real-time code changes:
- `/app/valhalla` and `/app/shared` for `jawn-dev`
- `/app/web` for `web-dev`

Sources: [docker/docker-compose.yml:180-253](), [DEVELOPER_README.md:1-29]()

### Database Migrations

The `migrations` service handles database schema setup:

```mermaid
graph TB
    migrations["migrations"] --> postgres_mig["Flyway PostgreSQL<br/>Migration"]
    migrations --> clickhouse_mig["ClickHouse<br/>Migration"]
    
    postgres_mig --> flyway_url["jdbc:postgresql://db:5432/helicone_test"]
    clickhouse_mig --> ch_endpoint["http://clickhouse:8123"]
```

Migration volumes:
- `/app/supabase`: PostgreSQL migration files
- `/app/clickhouse`: ClickHouse migration files

Sources: [docker/docker-compose.yml:85-104]()

## Worker Services

Worker services handle LLM proxy functionality and are deployed with the `workers` profile:

### Worker Types

```mermaid
graph TB
    subgraph "Proxy Workers"
        openai["worker-openai-proxy<br/>Port 8787<br/>WORKER_TYPE=OPENAI_PROXY"]
        anthropic["worker-anthropic-proxy<br/>Port 8790<br/>WORKER_TYPE=ANTHROPIC_PROXY"]
        gateway["worker-gateway-api<br/>Port 8789<br/>WORKER_TYPE=GATEWAY_API"]
    end
    
    subgraph "API Workers"
        helicone_api["worker-helicone-api<br/>Port 8788<br/>WORKER_TYPE=HELICONE_API"]
        generate_api["worker-generate-api<br/>Port 8791<br/>WORKER_TYPE=GENERATE_API"]
    end
    
    subgraph "Backend Services"
        jawn_backend["jawn:8585"]
        clickhouse_db["clickhouse:8123"]
        minio_storage["minio:9000"]
    end
    
    openai --> jawn_backend
    anthropic --> jawn_backend
    gateway --> jawn_backend
    helicone_api --> jawn_backend
    generate_api --> jawn_backend
    
    openai --> clickhouse_db
    openai --> minio_storage
```

Each worker service shares common configuration:
- `CLICKHOUSE_HOST`: http://clickhouse:8123
- `VALHALLA_URL`: http://jawn:8585
- `S3_ENDPOINT`: http://minio:9000
- `S3_ACCESS_KEY` and `S3_SECRET_KEY`: MinIO credentials

Sources: [docker/docker-compose.yml:258-389]()

## Production Deployment

### Cloud Infrastructure

For single-node cloud deployment, recommended specifications:
- **CPU**: 8 vCPUs
- **Memory**: 32 GB RAM  
- **Storage**: 250 GB disk space
- **Instance types**: AWS m5.2xlarge or equivalent

Sources: [docs/getting-started/self-host/cloud.mdx:10-19]()

### Environment Configuration

Production deployments require proper environment configuration in `.env`:

```bash
cp .env.example .env
# Edit .env with production values
```

Key production settings:
- `VERCEL_ENV`: production
- `BETTER_AUTH_SECRET`: Secure random key
- `JAWN_PORT`: External port mapping
- `JAWN_PUBLIC_URL`: Public URL for web service communication

Sources: [docker/docker-compose.yml:141-173]()

### SSL and Load Balancing

Production deployments should include:
1. Load balancer configuration for HTTPS termination
2. Custom domain setup
3. SMTP server configuration for email notifications
4. Persistent volume configuration for data storage

Sources: [docs/getting-started/self-host/cloud.mdx:95-111]()

## Kubernetes Deployment

### Helm Chart Structure

Helicone provides Helm charts for Kubernetes deployment with multiple components:

```mermaid
graph TB
    subgraph "Helm Charts"
        core["helicone-core<br/>(web, jawn, worker)"]
        infra["helicone-infrastructure<br/>(PostgreSQL, Redis, ClickHouse)"]
        monitoring["helicone-monitoring<br/>(Grafana, Prometheus)"]
        argocd["helicone-argocd<br/>(GitOps)"]
    end
    
    subgraph "Infrastructure"
        postgres["PostgreSQL"]
        clickhouse_k8s["ClickHouse"]
        redis["Redis"]
        s3["S3/MinIO"]
    end
    
    core --> infra
    infra --> postgres
    infra --> clickhouse_k8s
    infra --> redis
    monitoring --> core
    argocd --> core
```

### Deployment Commands

Using Helm Compose (recommended):
```bash
helm compose up
```

Manual installation:
```bash
# Install dependencies
helm dependency build

# Install charts
helm upgrade --install helicone-core ./helicone-core -f values.yaml
helm upgrade --install helicone-infrastructure ./helicone-infrastructure -f values.yaml
helm upgrade --install helicone-monitoring ./helicone-monitoring -f values.yaml
helm upgrade --install helicone-argocd ./helicone-argocd -f values.yaml
```

Sources: [docs/getting-started/self-host/kubernetes.mdx:34-85]()

### Configuration Management

Kubernetes deployment uses:
- `values.example.yaml`: Configuration template
- `secrets.example.yaml`: Secret template
- `helm-compose.yaml`: Multi-chart orchestration

For Aurora database integration:
```bash
cd terraform/aurora
terraform init
terraform validate
terraform apply
```

After Aurora setup, disable PostgreSQL in Helm values to use the managed database.

Sources: [docs/getting-started/self-host/kubernetes.mdx:178-208]()

## Message Queue Infrastructure

### Kafka Setup

Optional Kafka infrastructure for high-throughput deployments:

```mermaid
graph TB
    subgraph "Kafka Infrastructure"
        zookeeper["zookeeper<br/>Port 2181"]
        kafka["kafka<br/>Ports 9092, 29092"]
    end
    
    subgraph "Kafka Configuration"
        internal["INTERNAL://kafka:19092"]
        external["EXTERNAL://127.0.0.1:9092"]
        docker_net["DOCKER://host.docker.internal:29092"]
    end
    
    kafka --> zookeeper
    kafka --> internal
    kafka --> external
    kafka --> docker_net
```

Deploy with:
```bash
./helicone-compose.sh kafka up
```

Kafka configuration includes:
- Replication factor: 1 (single broker)
- Transaction state log replication: 1
- JMX monitoring on port 9999

Sources: [docker/docker-compose.yml:394-431]()

## Configuration Reference

### Required Environment Variables

| Variable | Service | Purpose |
|----------|---------|---------|
| `SUPABASE_DATABASE_URL` | jawn | PostgreSQL connection |
| `CLICKHOUSE_CREDS` | jawn | ClickHouse configuration JSON |
| `S3_ENDPOINT` | jawn, workers | Object storage endpoint |
| `BETTER_AUTH_SECRET` | jawn, web | Authentication secret |
| `NEXT_PUBLIC_HELICONE_JAWN_SERVICE` | web | Backend API URL |

### Storage Configuration

#### PostgreSQL
- Database: `helicone_test`
- User: `postgres`
- Password: `testpassword`
- Port: 54388 (external), 5432 (internal)

#### ClickHouse
- HTTP Port: 18123 (external), 8123 (internal)
- Native Port: 19000 (external), 9000 (internal)
- User: `default`

#### MinIO
- API Port: 9000
- Console Port: 9001
- Credentials: `minioadmin/minioadmin`
- Bucket: `request-response-storage`

Sources: [docker/docker-compose.yml:8-77]()

## Troubleshooting

### Health Checks

All services include health check configurations:
- PostgreSQL: `pg_isready -U postgres`
- ClickHouse: `wget --spider http://localhost:8123/ping`
- MinIO: `curl -f http://localhost:9000/minio/health/live`

### Service Dependencies

Services start in dependency order:
1. Infrastructure services (db, clickhouse, minio)
2. Migrations
3. Core services (jawn, web)
4. Worker services

### Log Access

View service logs:
```bash
./helicone-compose.sh helicone logs [service-name]
```

### Port Conflicts

Default ports used:
- 3000: Web frontend
- 8585: Jawn API
- 54388: PostgreSQL
- 18123: ClickHouse HTTP
- 9000: MinIO API
- 8787-8791: Worker services

Sources: [docker/helicone-compose.sh:42-44]()

---

# Page: Development & Testing

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/python_integration_tests.py](tests/python_integration_tests.py)
- [web/components/shared/loadingAnimation.tsx](web/components/shared/loadingAnimation.tsx)
- [web/package.json](web/package.json)
- [web/pages/_app.tsx](web/pages/_app.tsx)
- [web/public/assets/chatGPT.png](web/public/assets/chatGPT.png)
- [worker/.eslintrc.json](worker/.eslintrc.json)
- [worker/.gitignore](worker/.gitignore)
- [worker/package-lock.json](worker/package-lock.json)
- [worker/package.json](worker/package.json)
- [worker/src/lib/HeliconeProxyRequest/ProxyRequestHandler.ts](worker/src/lib/HeliconeProxyRequest/ProxyRequestHandler.ts)
- [worker/src/lib/RequestWrapper.ts](worker/src/lib/RequestWrapper.ts)
- [worker/src/lib/ResponseBuilder.ts](worker/src/lib/ResponseBuilder.ts)
- [worker/src/lib/util/ReadableInterceptor.ts](worker/src/lib/util/ReadableInterceptor.ts)
- [worker/src/lib/util/cache/cacheSettings.ts](worker/src/lib/util/cache/cacheSettings.ts)

</details>



This document covers the development environment setup, testing strategies, build processes, and quality assurance workflows for the Helicone codebase. It provides guidance for developers working on the Worker proxy, Jawn backend, and Web frontend components.

For deployment and self-hosting instructions, see [Self-Hosting & Deployment](#13). For system architecture details, see [Architecture](#2).

## Development Environment Architecture

The Helicone development environment consists of three main services with distinct tooling and testing approaches.

```mermaid
graph TB
    subgraph "Development Environment"
        WebDev["Web Frontend<br/>Next.js Development"]
        WorkerDev["Worker Development<br/>Cloudflare Workers"]
        JawnDev["Jawn Backend<br/>Express.js"]
    end
    
    subgraph "Testing Infrastructure"
        IntegrationTests["Integration Tests<br/>Python test suite"]
        WorkerTests["Worker Unit Tests<br/>Jest + TypeScript"]
        WebTests["Web Tests<br/>Jest + React Testing"]
    end
    
    subgraph "Build Tools"
        NextBuild["next build"]
        WranglerBuild["wrangler publish"]
        TSCompile["tsc compilation"]
    end
    
    subgraph "Quality Tools"
        ESLint["ESLint<br/>Code Quality"]
        Prettier["Prettier<br/>Code Formatting"]
        TypeScript["TypeScript<br/>Type Safety"]
    end
    
    WebDev --> WebTests
    WorkerDev --> WorkerTests
    WebDev --> NextBuild
    WorkerDev --> WranglerBuild
    JawnDev --> TSCompile
    
    WebDev --> ESLint
    WorkerDev --> ESLint
    WebDev --> TypeScript
    WorkerDev --> TypeScript
    
    IntegrationTests --> WebDev
    IntegrationTests --> WorkerDev
    IntegrationTests --> JawnDev
```

**Sources:** [web/package.json:1-170](), [worker/package.json:1-58](), [tests/python_integration_tests.py:1-636]()

## Development Scripts and Commands

### Web Frontend Development

The Web frontend uses Next.js with multiple development environments and build configurations.

| Command | Purpose | Environment |
|---------|---------|-------------|
| `dev:local` | Local development without Vercel env | Port 3000 |
| `dev` | Development with Vercel environment | Port 3000 |
| `dev:preview` | Preview environment development | Port 3001 |
| `build` | Production build | Static export |
| `test` | Run Jest test suite | Testing |

**Sources:** [web/package.json:8-21]()

### Worker Development

The Worker uses Cloudflare's Wrangler CLI for development and deployment.

| Command | Purpose | Environment |
|---------|---------|-------------|
| `start` | Local development server | `wrangler dev` |
| `deploy` | Deploy to Cloudflare | `wrangler publish` |
| `lint` | TypeScript and ESLint checks | Development |
| `test` | Jest unit tests | Testing |

**Sources:** [worker/package.json:33-38]()

## Testing Strategy

### Integration Testing Framework

Helicone uses a comprehensive Python-based integration testing suite that validates end-to-end functionality across all services.

```mermaid
graph TD
    TestSuite["Python Integration Tests<br/>tests/python_integration_tests.py"]
    
    subgraph "Test Categories"
        Gateway["Gateway API Tests<br/>test_gateway_api"]
        Proxy["Proxy Tests<br/>test_openai_proxy"]
        Security["Security Tests<br/>test_prompt_threat"]
        Vision["Vision Tests<br/>test_gpt_vision_request"]
        Streaming["Streaming Tests<br/>test_openai_proxy_stream"]
    end
    
    subgraph "Test Infrastructure"
        PostgreSQL["PostgreSQL Database<br/>localhost:54322"]
        MinIO["MinIO Storage<br/>localhost:9000"]
        Worker["Worker Proxy<br/>HELICONE_PROXY_URL"]
        Gateway_Svc["Gateway Service<br/>HELICONE_GATEWAY_URL"]
    end
    
    TestSuite --> Gateway
    TestSuite --> Proxy
    TestSuite --> Security
    TestSuite --> Vision
    TestSuite --> Streaming
    
    Gateway --> Gateway_Svc
    Proxy --> Worker
    Security --> Worker
    Vision --> Worker
    Streaming --> Worker
    
    Gateway --> PostgreSQL
    Proxy --> PostgreSQL
    Security --> PostgreSQL
    Vision --> MinIO
    Streaming --> MinIO
```

**Sources:** [tests/python_integration_tests.py:105-148](), [tests/python_integration_tests.py:150-189](), [tests/python_integration_tests.py:347-450]()

### Test Data Flow

Integration tests validate the complete request lifecycle from proxy interception to data storage.

```mermaid
sequenceDiagram
    participant Test as "Integration Test"
    participant Worker as "Worker Proxy"
    participant Provider as "LLM Provider"
    participant DB as "PostgreSQL"
    participant Storage as "MinIO Storage"
    
    Test->>Worker: Send test request with headers
    Note over Test: Helicone-Request-Id: uuid
    Worker->>Provider: Forward request
    Provider->>Worker: Return response
    Worker->>Test: Return response
    Worker->>DB: Log request metadata
    Worker->>Storage: Store request/response bodies
    
    Test->>DB: Query request by ID
    Test->>Storage: Fetch request/response bodies
    Test->>Test: Assert data integrity
```

**Sources:** [tests/python_integration_tests.py:36-56](), [tests/python_integration_tests.py:177-188]()

### Unit Testing Infrastructure

#### Worker Unit Tests

The Worker service uses Jest with TypeScript for unit testing, focusing on request processing and response building.

**Key Test Areas:**
- `RequestWrapper` functionality for request preprocessing
- `ResponseBuilder` for HTTP response construction
- `ProxyRequestHandler` for request routing and error handling

**Sources:** [worker/src/lib/RequestWrapper.ts:1-730](), [worker/src/lib/ResponseBuilder.ts:1-76](), [worker/src/lib/HeliconeProxyRequest/ProxyRequestHandler.ts:1-256]()

#### Web Frontend Tests

The Web frontend uses Jest with React Testing Library for component and integration testing.

**Test Configuration:**
- Test runner: Jest (`"test": "jest"`)
- Component testing for shared utilities like `LoadingAnimation`
- Provider testing for context components in `_app.tsx`

**Sources:** [web/package.json:20](), [web/components/shared/loadingAnimation.tsx:1-47](), [web/pages/_app.tsx:1-150]()

## Code Quality and Linting

### ESLint Configuration

The Worker service uses a comprehensive ESLint setup with TypeScript and Prettier integration.

```json
{
  "extends": [
    "eslint:recommended",
    "@typescript-eslint/recommended", 
    "prettier"
  ],
  "plugins": ["prettier"],
  "rules": {
    "@typescript-eslint/no-unused-vars": ["warn", { "argsIgnorePattern": "^_" }],
    "prettier/prettier": ["error", { "printWidth": 80 }]
  }
}
```

**Sources:** [worker/.eslintrc.json:1-27]()

### Development Dependencies

#### Worker Dependencies
- **Testing:** `jest`, `@types/jest`, `ts-jest` for unit testing
- **Linting:** `eslint`, `@typescript-eslint/eslint-plugin`, `prettier`
- **Development:** `wrangler`, `typescript`, `dotenv`

#### Web Dependencies  
- **Build Tools:** `@next/bundle-analyzer`, `cross-env`
- **Testing:** `jest` (configured but not extensively used)
- **Code Quality:** `eslint-config-next`, `prettier`

**Sources:** [worker/package.json:7-31](), [web/package.json:133-169]()

## Build and Deployment Process

### Development Build Flow

```mermaid
graph LR
    subgraph "Source Code"
        TS["TypeScript Files"]
        React["React Components"]
        Config["Configuration Files"]
    end
    
    subgraph "Build Process"
        TSC["TypeScript Compilation"]
        NextBuild["Next.js Build"]
        WranglerBuild["Wrangler Build"]
    end
    
    subgraph "Quality Checks"
        Lint["ESLint Validation"]
        Type["Type Checking"]
        Format["Prettier Formatting"]
    end
    
    subgraph "Output"
        WebDist["Web Distribution"]
        WorkerBundle["Worker Bundle"]
        Assets["Static Assets"]
    end
    
    TS --> TSC
    React --> NextBuild
    Config --> WranglerBuild
    
    TSC --> Lint
    NextBuild --> Type
    WranglerBuild --> Format
    
    Lint --> WebDist
    Type --> WorkerBundle
    Format --> Assets
```

**Sources:** [web/package.json:13-19](), [worker/package.json:34-37]()

### Environment Management

#### Web Environment Configuration
- **Local Development:** `dev:local` bypasses Vercel environment
- **Vercel Integration:** `dev` pulls environment from Vercel
- **Preview Environment:** `dev:preview` uses preview-specific configuration

#### Worker Environment Configuration
- **Local Development:** Uses `.dev.vars` for local environment variables
- **Production Deployment:** Uses Wrangler secrets management
- **Environment Isolation:** Separate configurations for development and production

**Sources:** [web/package.json:9-12](), [worker/.gitignore:175]()

## Development Workflows

### Request Processing Development

The core request processing workflow involves several key components that developers frequently modify:

```mermaid
graph TD
    Request["Incoming Request"]
    RequestWrapper["RequestWrapper.create()"]
    ProxyHandler["ProxyRequestHandler.handleProxyRequest()"]
    ResponseBuilder["ResponseBuilder.build()"]
    
    subgraph "Request Processing Components"
        AuthValidation["Authentication Validation<br/>RequestWrapper.auth()"]
        HeaderProcessing["Header Processing<br/>HeliconeHeaders"]
        BodyProcessing["Body Processing<br/>RequestWrapper.getText()"]
    end
    
    subgraph "Response Building"
        StatusCheck["Status Validation<br/>ResponseBuilder.build()"]
        HeaderInjection["Header Injection<br/>setHeader()"]
        RateLimit["Rate Limit Headers<br/>addRateLimitHeaders()"]
    end
    
    Request --> RequestWrapper
    RequestWrapper --> AuthValidation
    RequestWrapper --> HeaderProcessing
    RequestWrapper --> BodyProcessing
    
    AuthValidation --> ProxyHandler
    HeaderProcessing --> ProxyHandler
    BodyProcessing --> ProxyHandler
    
    ProxyHandler --> ResponseBuilder
    ResponseBuilder --> StatusCheck
    ResponseBuilder --> HeaderInjection
    ResponseBuilder --> RateLimit
```

**Sources:** [worker/src/lib/RequestWrapper.ts:185-197](), [worker/src/lib/HeliconeProxyRequest/ProxyRequestHandler.ts:102-212](), [worker/src/lib/ResponseBuilder.ts:41-62]()

### Testing Development Workflow

Developers working on new features should follow this testing workflow:

1. **Write Unit Tests:** Create Jest tests for individual components
2. **Integration Test Updates:** Modify Python integration tests for end-to-end validation  
3. **Manual Testing:** Use local development environment for manual verification
4. **CI Validation:** Ensure all automated tests pass before deployment

**Key Testing Functions:**
- `test_gateway_api()` - Tests gateway functionality
- `test_openai_proxy()` - Tests proxy request handling
- `test_prompt_threat()` - Tests security features
- `fetch_from_db()` - Database validation helper
- `fetch_from_minio()` - Storage validation helper

**Sources:** [tests/python_integration_tests.py:105-148](), [tests/python_integration_tests.py:67-86](), [tests/python_integration_tests.py:36-56]()

---

# Page: Marketing Site

# Marketing Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bifrost/.gitignore](bifrost/.gitignore)
- [bifrost/app/blog/[file-path]/page.tsx](bifrost/app/blog/[file-path]/page.tsx)
- [bifrost/app/blog/blogs/crewai-vs-autogen/metadata.json](bifrost/app/blog/blogs/crewai-vs-autogen/metadata.json)
- [bifrost/app/blog/blogs/crewai-vs-autogen/src.mdx](bifrost/app/blog/blogs/crewai-vs-autogen/src.mdx)
- [bifrost/app/blog/page.tsx](bifrost/app/blog/page.tsx)
- [bifrost/app/globals.css](bifrost/app/globals.css)
- [bifrost/app/layout.tsx](bifrost/app/layout.tsx)
- [bifrost/app/page.tsx](bifrost/app/page.tsx)
- [bifrost/app/rss/changelog.xml/route.ts](bifrost/app/rss/changelog.xml/route.ts)
- [bifrost/components/home/CTA.tsx](bifrost/components/home/CTA.tsx)
- [bifrost/components/home/FAQ.tsx](bifrost/components/home/FAQ.tsx)
- [bifrost/components/home/Hero.tsx](bifrost/components/home/Hero.tsx)
- [bifrost/components/home/LogoBox.tsx](bifrost/components/home/LogoBox.tsx)
- [bifrost/components/home/Prototype.tsx](bifrost/components/home/Prototype.tsx)
- [bifrost/components/home/Quote.tsx](bifrost/components/home/Quote.tsx)
- [bifrost/components/home/Quote3.tsx](bifrost/components/home/Quote3.tsx)
- [bifrost/components/layout/navbar.tsx](bifrost/components/layout/navbar.tsx)
- [bifrost/components/templates/blog/getMetaData.ts](bifrost/components/templates/blog/getMetaData.ts)
- [bifrost/components/ui/badge.tsx](bifrost/components/ui/badge.tsx)
- [bifrost/components/ui/navigation-menu.tsx](bifrost/components/ui/navigation-menu.tsx)
- [bifrost/components/ui/separator.tsx](bifrost/components/ui/separator.tsx)
- [bifrost/next.config.mjs](bifrost/next.config.mjs)
- [bifrost/package.json](bifrost/package.json)
- [bifrost/public/icon.ico](bifrost/public/icon.ico)
- [bifrost/public/sitemap-0.xml](bifrost/public/sitemap-0.xml)
- [bifrost/public/static/blog/crewai-vs-autogen.webp](bifrost/public/static/blog/crewai-vs-autogen.webp)
- [bifrost/public/static/home/mobile/dashboard_with_sidebar.webp](bifrost/public/static/home/mobile/dashboard_with_sidebar.webp)

</details>



The Marketing Site is the public-facing website for Helicone, built as a Next.js application codenamed "Bifrost". It serves as the primary entry point for prospective users, providing product information, documentation links, pricing details, and a comprehensive blog system. The site focuses on user acquisition and education about Helicone's LLM observability platform.

For information about the main application dashboard and user interface, see [Web Frontend](#5). For details about API documentation and integration guides, see [Gateway Integration](#12).

## Architecture Overview

The marketing site is a static-first Next.js application with server-side rendering capabilities for SEO optimization. It uses a component-based architecture with dynamic content loading and MDX-based blog management.

### Site Structure Diagram

```mermaid
graph TB
    subgraph "bifrost/"
        Layout["app/layout.tsx<br/>Root Layout"]
        Homepage["app/page.tsx<br/>Homepage"]
        BlogIndex["app/blog/page.tsx<br/>Blog Index"]
        BlogPost["app/blog/[file-path]/page.tsx<br/>Individual Posts"]
        
        subgraph "components/"
            Navbar["layout/navbar.tsx<br/>Navigation"]
            HomeComponents["home/*<br/>Hero, CTA, FAQ, etc."]
            BlogComponents["blog/*<br/>Blog UI Components"]
        end
        
        subgraph "Static Content"
            BlogContent["app/blog/blogs/*/src.mdx<br/>Blog Post Content"]
            Metadata["app/blog/blogs/*/metadata.json<br/>Post Metadata"]
            Assets["public/static/*<br/>Images & Assets"]
        end
    end
    
    Layout --> Homepage
    Layout --> BlogIndex
    Layout --> BlogPost
    Layout --> Navbar
    Homepage --> HomeComponents
    BlogIndex --> BlogComponents
    BlogPost --> BlogContent
    BlogPost --> Metadata
```

Sources: [bifrost/app/layout.tsx:1-116](), [bifrost/app/page.tsx:1-107](), [bifrost/app/blog/page.tsx:1-894](), [bifrost/app/blog/[file-path]/page.tsx:1-204]()

### Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Framework | Next.js 14.2.25 | Static site generation with SSR |
| Styling | Tailwind CSS | Utility-first CSS framework |
| Content | MDX | Markdown with React components |
| UI Components | Radix UI + shadcn/ui | Accessible component library |
| Icons | Lucide React | Icon system |
| Analytics | Vercel Analytics + PostHog | User tracking and insights |

Sources: [bifrost/package.json:1-82](), [bifrost/next.config.mjs:1-128]()

## Core Components

### Navigation System

The `navbar.tsx` component provides the primary navigation structure with responsive design and feature-rich dropdown menus.

```mermaid
graph LR
    Navbar["NavBar Component"]
    
    subgraph "Desktop Navigation"
        DesktopNav["NavigationMenu"]
        DocsLink["Docs Link"]
        PricingLink["Pricing Link"]
        ResourcesDropdown["Resources Dropdown"]
        ToolsDropdown["Tools Dropdown"]
        CareersLink["Careers Link"]
    end
    
    subgraph "Mobile Navigation"
        MobileNav["MobileNav"]
        MobileHeader["MobileHeader"]
        MobileMenu["Mobile Menu"]
    end
    
    subgraph "Resource Links"
        CustomerStories["Customer Stories"]
        Changelog["Changelog"]
        BlogLink["Blog"]
    end
    
    subgraph "Tool Links"
        OpenStats["Open Stats"]
        ModelComparison["Model Comparison"]
        ProviderStatus["Provider Status"]
        CostCalculator["LLM Cost Calculator"]
    end
    
    Navbar --> DesktopNav
    Navbar --> MobileNav
    ResourcesDropdown --> CustomerStories
    ResourcesDropdown --> Changelog
    ResourcesDropdown --> BlogLink
    ToolsDropdown --> OpenStats
    ToolsDropdown --> ModelComparison
    ToolsDropdown --> ProviderStatus
    ToolsDropdown --> CostCalculator
```

Sources: [bifrost/components/layout/navbar.tsx:1-564]()

### Homepage Components

The homepage is composed of multiple lazy-loaded sections for optimal performance:

| Component | File | Purpose |
|-----------|------|---------|
| `Hero` | `components/home/Hero.tsx` | Main value proposition and CTA |
| `Prototype` | `components/home/Prototype.tsx` | Interactive dashboard preview |
| `Companies` | Dynamic import | Customer logos |
| `Quote` | `components/home/Quote.tsx` | Customer testimonials |
| `BigDashboard` | Dynamic import | Product demonstration |
| `FAQ` | `components/home/FAQ.tsx` | Common questions |
| `CTA` | `components/home/CTA.tsx` | Final conversion section |

Sources: [bifrost/app/page.tsx:31-107](), [bifrost/components/home/Hero.tsx:1-116](), [bifrost/components/home/Prototype.tsx:1-306]()

## Blog System

### Content Management Architecture

The blog system uses a hybrid approach combining static MDX files with JSON metadata for flexible content management.

```mermaid
graph TB
    subgraph "Blog Content Structure"
        BlogPage["blog/page.tsx<br/>Blog Index"]
        BlogPost["blog/[file-path]/page.tsx<br/>Post Renderer"]
        
        subgraph "Content Storage"
            BlogFolder["blogs/{post-name}/"]
            SrcMDX["src.mdx<br/>Post Content"]
            MetadataJSON["metadata.json<br/>Post Metadata"]
        end
        
        subgraph "Content Processing"
            GetMetadata["getMetaData.ts<br/>Metadata Parser"]
            MDXRenderer["mdxRenderer<br/>Content Renderer"]
            BlogFilter["BlogFilter<br/>Category Filtering"]
        end
        
        subgraph "Blog Types"
            DynamicEntry["Dynamic Entries<br/>From File System"]
            ManualEntry["Manual Entries<br/>External Links"]
        end
    end
    
    BlogPage --> GetMetadata
    BlogPage --> BlogFilter
    BlogPost --> GetMetadata
    BlogPost --> MDXRenderer
    GetMetadata --> BlogFolder
    BlogFolder --> SrcMDX
    BlogFolder --> MetadataJSON
    BlogPage --> DynamicEntry
    BlogPage --> ManualEntry
```

Sources: [bifrost/app/blog/page.tsx:221-796](), [bifrost/app/blog/[file-path]/page.tsx:1-204](), [bifrost/components/templates/blog/getMetaData.ts:1-57]()

### Blog Metadata Schema

Each blog post includes structured metadata for categorization and display:

```typescript
interface BlogStructureMetaData {
  title: string;
  description: string;
  images?: string;
  time?: string;
  date?: string;
  author?: string;
  authors?: string[];
  badge?: string;
}
```

Example metadata from a blog post:

Sources: [bifrost/components/templates/blog/getMetaData.ts:4-16](), [bifrost/app/blog/blogs/crewai-vs-autogen/metadata.json:1-11]()

### Content Rendering Pipeline

The blog system processes content through multiple stages:

1. **Metadata Loading**: `getMetadata()` function loads JSON metadata
2. **MDX Compilation**: Content is processed with remark/rehype plugins
3. **Component Rendering**: Custom components are embedded in posts
4. **SEO Optimization**: Dynamic metadata generation for search engines

| Processing Stage | Technology | Configuration |
|------------------|------------|---------------|
| Markdown Parsing | remark-gfm | GitHub Flavored Markdown |
| Table of Contents | remark-toc | Automated heading extraction |
| Syntax Highlighting | rehype-highlight | Code block styling |
| Link Processing | rehype-autolink-headings | Automatic anchor links |

Sources: [bifrost/next.config.mjs:116-126](), [bifrost/app/blog/[file-path]/page.tsx:36-47]()

## Static Asset Management

### Image Optimization

The site uses Next.js Image component with optimized loading strategies:

- **Priority Loading**: Hero images and above-the-fold content
- **Lazy Loading**: Below-the-fold images with intersection observer
- **Responsive Images**: Multiple breakpoint support
- **Format Optimization**: WebP with fallbacks

### Content Delivery

| Asset Type | Location | Optimization |
|------------|----------|-------------|
| Blog Images | `/static/blog/` | WebP format, responsive sizes |
| Home Assets | `/static/home/` | Preloaded critical images |
| Icons | `/static/` | SVG format for scalability |
| Logos | `/static/` | Multiple sizes, WebP format |

Sources: [bifrost/app/layout.tsx:63-76](), [bifrost/components/home/Prototype.tsx:55-64]()

## SEO and Performance

### Metadata Configuration

The site implements comprehensive SEO through Next.js metadata API:

```typescript
export const metadata: Metadata = {
  title: "Helicone / LLM-Observability for Developers",
  description: "The open-source platform for logging, monitoring, and debugging.",
  openGraph: {
    type: "website",
    siteName: "Helicone.ai",
    url: "https://www.helicone.ai",
    // ... additional metadata
  }
}
```

### Performance Optimizations

- **Component Code Splitting**: Dynamic imports for non-critical components
- **Image Preloading**: Critical path images preloaded in document head
- **Bundle Optimization**: SWC minification and package optimization
- **Lazy Loading**: Intersection observer-based component loading

Sources: [bifrost/app/layout.tsx:18-38](), [bifrost/app/page.tsx:9-29](), [bifrost/next.config.mjs:108-113]()

## RSS and Content Syndication

The site provides RSS feeds for content syndication:

### RSS Feed Generation

```mermaid
graph LR
    RSSRoute["rss/changelog.xml/route.ts"]
    ChangelogFolder["changelog/changes/"]
    MDXContent["MDX Source Files"]
    Metadata["Metadata JSON"]
    RSSFeed["Generated RSS XML"]
    
    RSSRoute --> ChangelogFolder
    ChangelogFolder --> MDXContent
    ChangelogFolder --> Metadata
    RSSRoute --> RSSFeed
```

The RSS system processes changelog entries and blog posts into standardized XML feeds with proper content encoding and metadata.

Sources: [bifrost/app/rss/changelog.xml/route.ts:1-103]()

## Development and Deployment

### Build Configuration

The Next.js configuration supports:

- **MDX Processing**: Integrated MDX compilation with plugins
- **Image Domains**: Whitelisted external image sources
- **Redirects**: Legacy URL redirections for SEO preservation
- **Headers**: CORS configuration for RSS feeds

### Content Management Workflow

1. **Content Creation**: Authors create MDX files with accompanying metadata
2. **Local Development**: Hot reloading with `next dev -p 3002`
3. **Build Process**: Static generation with `next build`
4. **Sitemap Generation**: Automated sitemap creation via `next-sitemap`

Sources: [bifrost/next.config.mjs:1-128](), [bifrost/package.json:5-11](), [bifrost/public/sitemap-0.xml:1-50]()