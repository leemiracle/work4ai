<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 3 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/package.json](apps/api/package.json)
- [apps/api/pnpm-lock.yaml](apps/api/pnpm-lock.yaml)
- [apps/api/src/controllers/exchange-credit-grant.test.ts](apps/api/src/controllers/exchange-credit-grant.test.ts)
- [apps/api/src/controllers/exchange-credit-grant.ts](apps/api/src/controllers/exchange-credit-grant.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/routes/exchange-internal.ts](apps/api/src/routes/exchange-internal.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of the distributed architecture, service boundaries, and data flow across Firecrawl. The platform is designed for high-throughput web scraping, crawling, and AI-powered extraction, utilizing an asynchronous job queue model, multi-tier storage, and granular concurrency control.

As a parent page, this section summarizes the core structural subsystems. For detailed information, refer to the child pages:
- **Service Components**: Documenting individual services (`api`, `queue-worker`, `playwright-service`, Redis, PostgreSQL, RabbitMQ) and their roles. For details, see [Service Components](#3.1).
- **Queue and Worker System**: Explaining BullMQ, NuQ, job lifecycles, and concurrency management. For details, see [Queue and Worker System](#3.2).
- **Authentication and Authorization**: Detailing authentication flows, API key formats, ACUC structures, and permission systems. For details, see [Authentication and Authorization](#3.3).
- **Rate Limiting and Concurrency Control**: Explaining rate limiting modes, team concurrency limits, and priority calculations. For details, see [Rate Limiting and Concurrency Control](#3.4).
- **Billing and Credit Management**: Documenting credit tracking, billing job queues, batch billing, request credit store, Firebill transport, and Autumn integration. For details, see [Billing and Credit Management](#3.5).
- **Keyless Free Tier**: Documenting the unauthenticated keyless tier: per-IP limits, Redis credit reservation, signup prompts and link tokens, and keyless research. For details, see [Keyless Free Tier](#3.6).

---

## High-Level System Overview

Firecrawl employs a distributed microservices architecture where client requests hit an Express-based API gateway defined in `apps/api/src/index.ts`. This gateway validates and dispatches work either synchronously or via background queues (BullMQ and NuQ) to specialized worker processes.

### System Component Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        SDK_JS["@mendable/firecrawl-js"]
        SDK_PY["firecrawl-py"]
        CLI["firecrawl-cli"]
        HTTP["Direct HTTP"]
    end
    
    subgraph "API Gateway [apps/api/src/index.ts]"
        Express["Express App"]
        v0Router["v0Router"]
        v1Router["v1Router"]
        v2Router["v2Router"]
        ExchangeInternalRouter["exchangeInternalRouter"]
        AdminRouter["adminRouter"]
    end
    
    subgraph "Queue & Broker Layer"
        BullMQ["BullMQ Queues<br/>getDeepResearchQueue()<br/>getBillingQueue()"]
        NuQ["NuQ Engine<br/>scrapeQueue"]
        RabbitMQ["RabbitMQ Broker<br/>NUQ_RABBITMQ_URL"]
    end
    
    subgraph "Worker Processes"
        QueueWorker["queue-worker.ts<br/>processDeepResearchJobInternal"]
        NuQWorker["nuq-worker.ts<br/>processJob"]
        ExtractWorker["extract-worker.ts<br/>addExtractJob"]
    end
    
    subgraph "Storage Layer"
        Redis["Redis<br/>getRedisConnection()"]
        Postgres["PostgreSQL<br/>nuq-postgres"]
        GCS["Google Cloud Storage<br/>getJobFromGCS()"]
    end
    
    SDK_JS --> Express
    SDK_PY --> Express
    CLI --> Express
    HTTP --> Express
    
    Express --> v0Router
    Express --> v1Router
    Express --> v2Router
    Express --> ExchangeInternalRouter
    Express --> AdminRouter
    
    v1Router --> BullMQ
    v2Router --> NuQ
    ExchangeInternalRouter --> AutumnService["autumnService<br/>exchangeCreditGrantController"]
    
    BullMQ --> QueueWorker
    NuQ --> NuQWorker
    NuQ --> RabbitMQ
    NuQ --> Postgres
    
    QueueWorker --> Redis
    NuQWorker --> Redis
    NuQWorker --> GCS
    
    Express --> Redis
```

**Sources**: [apps/api/src/index.ts:1-161](), [apps/api/src/services/queue-service.ts:1-27](), [apps/api/src/controllers/exchange-credit-grant.ts:44-140]()

---

## Service Boundaries and Deployment

The core services are orchestrated via Docker Compose (`docker-compose.yaml`), separating concerns between API routing, browser rendering, queueing, and persistence. 

- **API Service (`api`)**: Handles HTTP endpoints, request validation, authentication, and job dispatching. Defined in `docker-compose.yaml` [docker-compose.yaml:96-129]() and initialized in `apps/api/src/index.ts` [apps/api/src/index.ts:75-161]().
- **Playwright Microservice (`playwright-service`)**: Manages isolated browser instances for rendering JavaScript-heavy web pages. Configured via `PLAYWRIGHT_MICROSERVICE_URL` [docker-compose.yaml:27,63-95]().
- **Queue and Message Brokers**: Redis serves as the backing store for BullMQ and concurrency sets, while RabbitMQ and PostgreSQL power the NuQ scraping queues and internal state tracking.

For details on each container and deployment manifests, see [Service Components](#3.1).

**Sources**: [docker-compose.yaml:1-210](), [apps/api/src/index.ts:75-161](), [apps/api/src/services/queue-service.ts:1-27]()

---

## Job Request and Queue Routing Flow

When users submit scraping, crawling, or deep research tasks, requests pass through validation checks and rate limiters before being routed to either BullMQ or NuQ.

### Queue Routing Architecture

```mermaid
graph TD
    ClientReq["Client API Request<br/>/v1 or /v2 routes"] --> RouterMatch{Route Type?}
    
    RouterMatch -->|Deep Research / LLMsTxt| BullMQRoute["_addScrapeJobToBullMQ()<br/>apps/api/src/services/queue-jobs.ts"]
    RouterMatch -->|Single Scrape / Crawl| NuQRoute["_addScrapeJobToConcurrencyQueue()<br/>apps/api/src/services/queue-jobs.ts"]
    
    BullMQRoute --> BullMQQueue["BullMQ Queues<br/>getDeepResearchQueue()"]
    NuQRoute --> ConcurrencyCheck{"Team Concurrency<br/>Limit Exceeded?"}
    
    ConcurrencyCheck -->|Yes| BacklogQueue["pushConcurrencyLimitedJob()<br/>apps/api/src/lib/concurrency-limit.ts"]
    ConcurrencyCheck -->|No| ScrapeQueueDirect["scrapeQueue.addJob()<br/>apps/api/src/services/worker/nuq.ts"]
    
    BullMQQueue --> QueueWorkerProc["queue-worker.ts<br/>processDeepResearchJobInternal"]
    ScrapeQueueDirect --> NuQWorkerProc["nuq-worker.ts<br/>processJob"]
```

**Sources**: [apps/api/src/services/queue-jobs.ts:66-100](), [apps/api/src/services/queue-jobs.ts:154-187](), [apps/api/src/services/queue-worker.ts:50-86]()

For comprehensive details on BullMQ, NuQ, worker lifecycle states, and concurrency management, see [Queue and Worker System](#3.2).

---

## Authentication, Authorization, and Rate Limiting

Firecrawl implements robust authentication checks ranging from enterprise API keys to unauthenticated keyless tiers. Requests are validated via organization and team membership identifiers (ACUC structures), mapped against team-level permissions, and protected by multi-tier rate limiters.

- For details on the authentication flow, API key formats, and permission structures, see [Authentication and Authorization](#3.3).
- For details on limiting modes, concurrency thresholds, and priority calculations, see [Rate Limiting and Concurrency Control](#3.4).
- For details on unauthenticated usage and IP-based reservation, see [Keyless Free Tier](#3.6).

**Sources**: [apps/api/src/controllers/exchange-credit-grant.ts:30-61]()

---

## Billing and Credit Management

Credit tracking and consumption are managed via integrated microservices and billing workers. Firecrawl supports batch billing, request credit stores, Firebill transports, and Autumn integration (handled via `autumnService` in `apps/api/src/controllers/exchange-credit-grant.ts`). 

- For details on tracking, billing queues, and Autumn integration, see [Billing and Credit Management](#3.5).

**Sources**: [apps/api/src/controllers/exchange-credit-grant.ts:122-139]()

---

## Data Storage Strategy

Firecrawl utilizes a multi-tier storage model tailored to data lifecycle and access patterns:

1. **Hot Tier (Redis)**: Manages real-time rate limiting, active concurrency tracking sets (`apps/api/src/lib/concurrency-limit.ts`), and BullMQ job states [apps/api/src/lib/concurrency-limit.ts:41-61]().
2. **Warm Tier (PostgreSQL / Supabase)**: Stores structured job records, team accounts, authentication data, and NuQ queue state tables.
3. **Cold Tier (Google Cloud Storage)**: Persists heavy raw scrape outputs, bulk document results, and binary assets when storage bucket options are enabled.

For details on multi-tier storage architecture, data retention (ZDR), and job logging, see [Billing and Credit Management](#3.5) and [Service Components](#3.1).

**Sources**: [apps/api/src/lib/concurrency-limit.ts:41-61]()

---

