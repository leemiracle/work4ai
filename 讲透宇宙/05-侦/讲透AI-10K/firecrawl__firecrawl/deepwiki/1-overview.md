<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/controllers/exchange-credit-grant.test.ts](apps/api/src/controllers/exchange-credit-grant.test.ts)
- [apps/api/src/controllers/exchange-credit-grant.ts](apps/api/src/controllers/exchange-credit-grant.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/routes/exchange-internal.ts](apps/api/src/routes/exchange-internal.ts)

</details>



Firecrawl is a web scraping and data extraction platform designed to convert websites into LLM-ready structured data, acting as the context API for AI agents [README.md:40-42](). The platform provides a RESTful API, official client SDKs, and a distributed worker architecture to handle high-throughput scraping, crawling, searching, and AI-powered data extraction at scale [README.md:40-42]().

This document provides a technical overview of the Firecrawl system architecture, its core components, services, data flow, and technology stack.

Sources: [README.md:40-42]()

## System Purpose and Capabilities

Firecrawl addresses the complexities of web data extraction for AI workloads—such as handling rotating proxies, JavaScript rendering blocks, rate limiting, and cleaning HTML into Markdown or structured JSON [README.md:52-61]().

| Capability | Endpoint / Method | Description |
|------------|----------|-------------|
| **Single Page Scraping** | `/v2/scrape` | Convert any URL to markdown, HTML, screenshots, or structured JSON [README.md:67-74]() |
| **Multi-Page Crawling** | `/v2/crawl` | Recursively scrape entire websites with intelligent link filtering [README.md:75-83]() |
| **URL Discovery** | `/v2/map` | Discover all URLs on a website via sitemaps, index queries, or search [README.md:75-83]() |
| **Web Search** | `/v2/search` | Search the web and scrape results in a single API call [README.md:67-74]() |
| **AI Extraction** | `/v2/extract` | LLM-powered structured data extraction with schema validation |
| **Autonomous Agent** | `/v2/agent` | Autonomous research agent that navigates and extracts data [README.md:75-83]() |
| **Remote Browser** | `/v2/browser` | Remote browser sessions with CDP access and code execution |
| **Batch Operations** | `/v2/batch/scrape` | Asynchronous bulk scraping of multiple URLs [README.md:75-83]() |

Sources: [README.md:67-83]()

## High-Level Architecture

```mermaid
graph TB
    subgraph "Client_Interfaces"
        SDK_JS["FirecrawlJS<br/>apps/js-sdk"]
        SDK_PY["FirecrawlPy<br/>apps/python-sdk"]
    end
    
    subgraph "API_Server_apps_api"
        Express["ExpressServer<br/>apps/api/src/index.ts"]
        ExchangeInternal["exchangeInternalRouter<br/>apps/api/src/routes/exchange-internal.ts"]
        CreditGrant["exchangeCreditGrantController<br/>apps/api/src/controllers/exchange-credit-grant.ts"]
    end
    
    subgraph "Job_Queue_Layer"
        BullMQ["BullBoardQueues<br/>apps/api/src/index.ts"]
        LlmsTxtQueue["getGenerateLlmsTxtQueue()"]
        DeepResearchQueue["getDeepResearchQueue()"]
        BillingQueue["getBillingQueue()"]
    end
    
    subgraph "Data_Layer"
        Redis["RedisClient<br/>ioredis"]
        Postgres["PostgreSQLDatabase<br/>nuq-postgres"]
        RabbitMQ["RabbitMQBroker<br/>rabbitmq:3-management"]
    end
    
    SDK_JS --> Express
    SDK_PY --> Express
    
    Express --> ExchangeInternal
    ExchangeInternal --> CreditGrant
    
    Express --> BullMQ
    BullMQ --> LlmsTxtQueue
    BullMQ --> DeepResearchQueue
    BullMQ --> BillingQueue
    
    BullMQ --> Redis
    CreditGrant --> Postgres
    Express --> RabbitMQ
```

**Architecture Diagram: Core System Components and Data Flow**

The architecture follows a client-server-worker pattern where:
1. **Client layer** provides SDKs (JavaScript, Python) for developers to interface with the API [README.md:95-112]().
2. **API server** initialized via `apps/api/src/index.ts` sets up Express with WebSocket support, CORS, rate limiting, and routers (`v0Router`, `v1Router`, `v2Router`, `exchangeInternalRouter`) [apps/api/src/index.ts:26-36]().
3. **Job queue layer** uses BullMQ adapters configured in `apps/api/src/index.ts` to manage asynchronous jobs such as LLM text generation (`getGenerateLlmsTxtQueue()`), deep research (`getDeepResearchQueue()`), and billing (`getBillingQueue()`) [apps/api/src/index.ts:8-13,113-121]().
4. **Internal Microservice Routes** such as `exchangeInternalRouter` handle credit grants and synchronization across workers via `exchangeCreditGrantController` [apps/api/src/routes/exchange-internal.ts:13-19](), [apps/api/src/controllers/exchange-credit-grant.ts:44-140]().

Sources: [apps/api/src/index.ts:1-201](), [apps/api/src/routes/exchange-internal.ts:1-24](), [apps/api/src/controllers/exchange-credit-grant.ts:1-140]()

## Technology Stack

### Backend and Runtime

| Component | Technology | File Reference |
|-----------|-----------|----------|
| **API Server** | Express | [apps/api/src/index.ts:4]() |
| **Runtime** | Node.js 22+ | [apps/api/src/index.ts:17]() |
| **Language** | TypeScript | [apps/api/src/index.ts:1]() |
| **HTTP Routing** | Express WS & Router | [apps/api/src/index.ts:27-36]() |

### Queue and Workers

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Job Queue** | BullMQ | Distributed background job processing [apps/api/src/index.ts:113-121]() |
| **Queue Dashboard** | Bull Board | Administrative queue inspection UI [apps/api/src/index.ts:54-56]() |
| **Relational Database** | PostgreSQL | Transactional data storage and team lookups [apps/api/src/controllers/exchange-credit-grant.ts:34]() |
| **Broker** | RabbitMQ | SIEM audit log delivery and asynchronous event distribution [apps/api/src/index.ts:119-120]() |

Sources: [apps/api/src/index.ts:1-201](), [apps/api/src/controllers/exchange-credit-grant.ts:30-36]()

## Core Request Flow: Credit Grant & Scrape Operation

```mermaid
sequenceDiagram
    participant C as "ClientSDK<br/>Firecrawl"
    participant API as "ExpressServer<br/>apps/api/src/index.ts"
    participant Auth as "AuthMiddleware<br/>getACUCTeam"
    participant Billing as "AutumnService<br/>refundCredits"
    
    C->>API: POST /exchange-internal/credit-grants
    API->>Auth: getACUCTeam(teamId)
    Auth-->>API: Org & Team Entity
    API->>Billing: refundCredits(teamId, orgId, value)
    Billing-->>API: Confirmation (Boolean)
    API-->>C: 200 OK / Credit Granted
```

**Request Flow Diagram: Internal Credit Grant Operation**

1. **API Ingestion**: The Express server receives internal requests via `exchangeInternalRouter` mounted in `apps/api/src/index.ts` [apps/api/src/index.ts:159](), [apps/api/src/routes/exchange-internal.ts:16-19]().
2. **Secret Validation**: `exchangeCreditGrantController` validates incoming payloads using `timingSafeSecretEqual` against `EXCHANGE_INTERNAL_SECRET` [apps/api/src/controllers/exchange-credit-grant.ts:54-61]().
3. **Organization Resolution**: Team records are queried via `getACUCTeam` to map team IDs to organization scopes [apps/api/src/controllers/exchange-credit-grant.ts:101]().
4. **Billing Update**: Credits are adjusted via `autumnService.refundCredits` with generated idempotency keys [apps/api/src/controllers/exchange-credit-grant.ts:122-131]().

Sources: [apps/api/src/index.ts:159](), [apps/api/src/routes/exchange-internal.ts:13-19](), [apps/api/src/controllers/exchange-credit-grant.ts:44-140]()

## Client SDKs and Integration

Firecrawl provides official client SDKs (JavaScript/TypeScript and Python) alongside direct HTTP REST APIs and a CLI tool [README.md:95-131]().

- **JavaScript/TypeScript SDK**: Provides the `Firecrawl` client class for modern Node.js and browser environments [README.md:109-115]().
- **Python SDK**: Synchronous and asynchronous client methods supporting Pydantic data schemas [README.md:97-103]().
- **CLI**: Direct command-line execution for scraping and searching URLs (`firecrawl search`, `firecrawl scrape`) [README.md:128-131]().

Sources: [README.md:95-131]()

## Deployment and Operations

Firecrawl is containerized and designed for deployment via Docker Compose or Kubernetes manifests. 

- **Process Supervision**: The API server manages multi-CPU scaling based on available cores (`os.cpus().length`) and runs core monitoring metrics (`startNodeRuntimeMetrics`) [apps/api/src/index.ts:16,58]() .
- **Admin & Monitoring**: Bull Board dashboards are conditionally mounted under secure paths using `BULL_AUTH_KEY` [apps/api/src/index.ts:128-137](), with internal fallback servers running on isolated ports (`ADMIN_INTERNAL_HOST`) [apps/api/src/index.ts:166-192]().

Sources: [apps/api/src/index.ts:16-192]()

---

