<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 3 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SELF_HOST.md](SELF_HOST.md)
- [apps/api/src/__tests__/snips/v2/agent-effort.test.ts](apps/api/src/__tests__/snips/v2/agent-effort.test.ts)
- [apps/api/src/__tests__/snips/v2/crawl.test.ts](apps/api/src/__tests__/snips/v2/crawl.test.ts)
- [apps/api/src/controllers/v0/crawl-status.ts](apps/api/src/controllers/v0/crawl-status.ts)
- [apps/api/src/controllers/v1/crawl-status-ws.ts](apps/api/src/controllers/v1/crawl-status-ws.ts)
- [apps/api/src/controllers/v1/crawl-status.ts](apps/api/src/controllers/v1/crawl-status.ts)
- [apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts](apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-status.test.ts](apps/api/src/controllers/v2/__tests__/agent-status.test.ts)
- [apps/api/src/controllers/v2/agent-cancel.ts](apps/api/src/controllers/v2/agent-cancel.ts)
- [apps/api/src/controllers/v2/agent-status.ts](apps/api/src/controllers/v2/agent-status.ts)
- [apps/api/src/controllers/v2/crawl-status.ts](apps/api/src/controllers/v2/crawl-status.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/lib/concurrency-limit.ts](apps/api/src/lib/concurrency-limit.ts)
- [apps/api/src/lib/extract-v3-status.ts](apps/api/src/lib/extract-v3-status.ts)
- [apps/api/src/services/queue-jobs.ts](apps/api/src/services/queue-jobs.ts)
- [apps/api/src/services/queue-service.ts](apps/api/src/services/queue-service.ts)
- [apps/api/src/services/queue-worker.ts](apps/api/src/services/queue-worker.ts)
- [apps/api/src/services/worker/crawl-logic.test.ts](apps/api/src/services/worker/crawl-logic.test.ts)
- [apps/api/src/services/worker/crawl-logic.ts](apps/api/src/services/worker/crawl-logic.ts)
- [apps/python-sdk/tests/test_agent_partial_types.py](apps/python-sdk/tests/test_agent_partial_types.py)
- [docker-compose.yaml](docker-compose.yaml)

</details>



## Purpose and Scope

This document provides a high-level overview of the distributed architecture, service boundaries, and data flow across Firecrawl. The platform is designed for high-throughput web scraping, crawling, and AI-powered extraction, utilizing an asynchronous job queue model, multi-tier storage, and granular concurrency control.

As a parent page, this section summarizes the core structural subsystems. For detailed information, refer to the child pages:
- **Service Components**: Documenting individual services (`api`, `queue-worker`, `playwright-service`, Redis, PostgreSQL, RabbitMQ) and their roles. For details, see [Service Components](#3.1).
- **Queue and Worker System**: Explaining BullMQ, NuQ, job lifecycles, and concurrency management. For details, see [Queue and Worker System](#3.2).
- **Authentication and Authorization**: Detailing authentication flows, API key formats, ACUC structures, and permission systems. For details, see [Authentication and Authorization](#3.3).
- **Rate Limiting and Concurrency Control**: Explaining rate limiting modes, team concurrency limits, and priority calculations. For details, see [Rate Limiting and Concurrency Control](#3.4).
- **Billing and Credit Management**: Documenting credit tracking, billing job queues, and Autumn integration. For details, see [Billing and Credit Management](#3.5).

---

## High-Level System Overview

Firecrawl employs a distributed microservices architecture where client requests hit an Express-based API gateway (`apps/api/src/index.ts`), which validates and dispatches work either synchronously or via background queues (BullMQ and NuQ) to specialized worker processes.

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
        Express["Express App<br/>Port 3002"]
        v0Router["v0Router"]
        v1Router["v1Router"]
        v2Router["v2Router"]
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
    Express --> AdminRouter
    
    v1Router --> BullMQ
    v2Router --> NuQ
    
    BullMQ --> QueueWorker
    NuQ --> NuQWorker
    NuQ --> RabbitMQ
    NuQ --> Postgres
    
    QueueWorker --> Redis
    NuQWorker --> Redis
    NuQWorker --> GCS
    
    Express --> Redis
```

**Sources**: [apps/api/src/index.ts:1-140](), [apps/api/src/services/queue-service.ts:1-27](), [apps/api/src/services/queue-worker.ts:1-85]()

---

## Service Boundaries and Deployment

The core services are orchestrated via Docker Compose (`docker-compose.yaml`), separating concerns between API routing, browser rendering, queueing, and persistence. 

- **API Service (`api`)**: Handles HTTP endpoints, request validation, authentication, and job dispatching. Defined in `docker-compose.yaml` [docker-compose.yaml:96-129]() and initialized in `apps/api/src/index.ts` [apps/api/src/index.ts:144-198]().
- **Playwright Microservice (`playwright-service`)**: Manages isolated browser instances for rendering JavaScript-heavy web pages. Configured via `PLAYWRIGHT_MICROSERVICE_URL` [docker-compose.yaml:27,63-95]().
- **Queue and Message Brokers**: Redis serves as the backing store for BullMQ (`apps/api/src/services/queue-service.ts`) [apps/api/src/services/queue-service.ts:1-27](), while RabbitMQ and PostgreSQL (`nuq-postgres`) power the NuQ scraping queue (`docker-compose.yaml`) [docker-compose.yaml:147-192]().

For details on each container and deployment manifests, see [Service Components](#3.1).

**Sources**: [docker-compose.yaml:1-210](), [apps/api/src/index.ts:144-198](), [apps/api/src/services/queue-service.ts:1-27]()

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

## Data Storage Strategy

Firecrawl utilizes a multi-tier storage model tailored to data lifecycle and access patterns:

1. **Hot Tier (Redis)**: Manages real-time rate limiting, active concurrency tracking sets (`apps/api/src/lib/concurrency-limit.ts`), and BullMQ job states [apps/api/src/lib/concurrency-limit.ts:41-61]().
2. **Warm Tier (PostgreSQL / Supabase)**: Stores structured job records, team accounts, authentication data, and NuQ queue state tables [apps/api/src/controllers/v1/crawl-status.ts:45-66]().
3. **Cold Tier (Google Cloud Storage)**: Persists heavy raw scrape outputs, bulk document results, and binary assets when `GCS_BUCKET_NAME` is enabled (`apps/api/src/controllers/v1/crawl-status.ts`) [apps/api/src/controllers/v1/crawl-status.ts:57]().

For details on multi-tier storage architecture, data retention (ZDR), and job logging, see [Billing and Credit Management](#3.5).

**Sources**: [apps/api/src/lib/concurrency-limit.ts:41-61](), [apps/api/src/controllers/v1/crawl-status.ts:45-91]()

---

