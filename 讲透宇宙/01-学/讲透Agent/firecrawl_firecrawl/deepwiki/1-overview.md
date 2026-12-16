<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SELF_HOST.md](SELF_HOST.md)
- [apps/api/audit-ci.jsonc](apps/api/audit-ci.jsonc)
- [apps/api/package.json](apps/api/package.json)
- [apps/api/pnpm-lock.yaml](apps/api/pnpm-lock.yaml)
- [apps/api/pnpm-workspace.yaml](apps/api/pnpm-workspace.yaml)
- [apps/api/src/__tests__/snips/v2/agent-effort.test.ts](apps/api/src/__tests__/snips/v2/agent-effort.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts](apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-status.test.ts](apps/api/src/controllers/v2/__tests__/agent-status.test.ts)
- [apps/api/src/controllers/v2/agent-cancel.ts](apps/api/src/controllers/v2/agent-cancel.ts)
- [apps/api/src/controllers/v2/agent-status.ts](apps/api/src/controllers/v2/agent-status.ts)
- [apps/api/src/lib/extract-v3-status.ts](apps/api/src/lib/extract-v3-status.ts)
- [apps/js-sdk/firecrawl/audit-ci.jsonc](apps/js-sdk/firecrawl/audit-ci.jsonc)
- [apps/js-sdk/firecrawl/pnpm-lock.yaml](apps/js-sdk/firecrawl/pnpm-lock.yaml)
- [apps/js-sdk/firecrawl/pnpm-workspace.yaml](apps/js-sdk/firecrawl/pnpm-workspace.yaml)
- [apps/python-sdk/tests/test_agent_partial_types.py](apps/python-sdk/tests/test_agent_partial_types.py)
- [apps/test-site/audit-ci.jsonc](apps/test-site/audit-ci.jsonc)
- [apps/test-site/package.json](apps/test-site/package.json)
- [apps/test-site/pnpm-lock.yaml](apps/test-site/pnpm-lock.yaml)
- [apps/test-site/pnpm-workspace.yaml](apps/test-site/pnpm-workspace.yaml)
- [docker-compose.yaml](docker-compose.yaml)

</details>



Firecrawl is a web scraping and data extraction platform designed to convert websites into LLM-ready structured data. The system provides a RESTful API, client SDKs, and a distributed worker architecture to handle scraping, crawling, searching, and AI-powered data extraction at scale [README.md:40-42]().

This document provides a high-level overview of the Firecrawl system architecture, its core components, and how they interact.

Sources: [README.md:40-42]()

## System Purpose and Capabilities

Firecrawl solves the problem of extracting clean, structured web data for AI applications by providing:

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

The system is built to be self-hosted or used as a cloud service, with extensive configuration options for proxies, authentication, rate limiting, and content processing [SELF_HOST.md:43-51]().

Sources: [README.md:67-83](), [SELF_HOST.md:43-51]()

## High-Level Architecture

```mermaid
graph TB
    subgraph "Client_Interfaces"
        SDK_JS["FirecrawlJS<br/>apps/js-sdk/firecrawl/src/index.ts"]
        SDK_PY["FirecrawlPy<br/>apps/python-sdk/firecrawl/client.py"]
    end
    
    subgraph "API_Server_apps_api"
        Express["ExpressServer<br/>src/index.ts"]
        Harness["HarnessRunner<br/>src/harness.ts"]
    end
    
    subgraph "Job_Queue_Layer"
        BullMQ["BullMQ<br/>apps/api/package.json"]
        ScrapeQueue["scrapeQueue"]
        ExtractQueue["extractQueue"]
        IndexQueue["index-worker.js"]
    end
    
    subgraph "Worker_Processes"
        ScrapeWorker["nuqWorker<br/>src/services/worker/nuq-worker.js"]
        ExtractWorker["extractWorker<br/>src/services/extract-worker.js"]
        IndexWorker["indexWorker<br/>src/services/indexing/index-worker.js"]
    end
    
    subgraph "Core_Services"
        ScrapeURL["scrapeURL<br/>src/scraper/scrapeURL/index.ts"]
        WebCrawler["WebCrawler<br/>src/scraper/WebScraper/index.ts"]
        AI["AISDKRouter<br/>src/lib/LLM-extraction"]
    end
    
    subgraph "Data_Layer"
        Redis["Redis<br/>redis:alpine"]
        Postgres["Postgres<br/>nuq-postgres"]
        RabbitMQ["RabbitMQ<br/>rabbitmq:3-management"]
    end
    
    SDK_JS --> Express
    SDK_PY --> Express
    
    Express --> Harness
    Express --> BullMQ
    
    BullMQ --> ScrapeQueue
    BullMQ --> ExtractQueue
    BullMQ --> IndexQueue
    
    ScrapeQueue --> ScrapeWorker
    ExtractQueue --> ExtractWorker
    IndexQueue --> IndexWorker
    
    ScrapeWorker --> ScrapeURL
    ScrapeWorker --> WebCrawler
    ExtractWorker --> AI
    
    BullMQ --> Redis
    ScrapeWorker --> Postgres
    Express --> RabbitMQ
```

**Architecture Diagram: Core System Components and Data Flow**

The architecture follows a client-server-worker pattern where:
1. **Client layer** provides SDKs (JavaScript, Python) for developers to interface with the API [README.md:95-112]().
2. **API server** (Express) handles HTTP requests, initialization via `src/harness.ts`, and job dispatching [apps/api/package.json:7-11]().
3. **Job queue** (BullMQ and RabbitMQ) distributes work to specialized background workers [apps/api/package.json:23-40,101-106]().
4. **Worker processes** execute scraping, extraction, and indexing tasks asynchronously [apps/api/package.json:23-40]().
5. **Data layer** provides persistence (`nuq-postgres`) and caching (`redis`) [docker-compose.yaml:25-31,134-150]().

Sources: [apps/api/package.json:7-40](), [docker-compose.yaml:25-150](), [README.md:95-112]()

## Technology Stack

### Backend and Runtime

| Component | Technology | File Reference |
|-----------|-----------|----------|
| **API Server** | Express 5.2.1 | [apps/api/package.json:116]() |
| **Runtime** | Node.js 22+ | [apps/api/package.json:59]() |
| **Language** | TypeScript | [apps/api/package.json:148]() |
| **Process Manager** | tsc-watch | [apps/api/package.json:9]() |

### Queue and Workers

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Job Queue** | BullMQ 5.56.7 | Distributed job processing [apps/api/package.json:106]() |
| **Queue Backend** | ioredis 5.6.1 | Redis client [apps/api/package.json:122]() |
| **Worker Orchestration** | NuQ System | Specialized worker for high-throughput scraping [apps/api/package.json:25-32]() |
| **Database** | PostgreSQL / pg 8.16.3 | Relational storage [apps/api/package.json:135]() |
| **Experimental Queue** | FoundationDB 2.0.1 | Alternative queue backend [apps/api/package.json:118]() |

### AI and LLM Integration

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **AI SDK** | Vercel AI SDK 6.0.86 | Unified LLM interface [apps/api/package.json:98]() |
| **Schema Validation** | Zod 4.1.12 | Type-safe data validation [apps/api/package.json:155]() |
| **Providers** | Anthropic, OpenAI, Google, Groq, etc. | Supported LLM providers [apps/api/package.json:74-81]() |

Sources: [apps/api/package.json:59-155]()

## Core Request Flow: Scrape Operation

```mermaid
sequenceDiagram
    participant C as "ClientSDK<br/>Firecrawl"
    participant API as "ExpressServer<br/>src/index.ts"
    participant Scraper as "scrapeURL<br/>src/scraper/scrapeURL"
    
    C->>API: POST /v2/scrape<br/>{url, formats}
    API->>Scraper: scrapeURL(url, options)
    Scraper-->>API: Processed Document
    API-->>C: 200 OK + Document
```

**Request Flow Diagram: Scrape Operation**

1. **API Routing**: The Express server receives the request at the scrape endpoint [apps/api/package.json:10-11]().
2. **Orchestration**: `scrapeURL` manages content retrieval and transformer execution [apps/api/package.json:16]().
3. **Response**: The structured `Document` containing the requested formats is returned to the client [README.md:147-199]().

Sources: [apps/api/package.json:7-16](), [README.md:147-199]()

## Client SDKs

Firecrawl provides official SDKs for major languages to simplify integration.

### JavaScript/TypeScript SDK
The SDK package provides a unified `Firecrawl` class with watcher and compatibility layers [apps/js-sdk/firecrawl/pnpm-lock.yaml:25-27]().
- **Dependencies**: `axios`, `zod`, `zod-to-json-schema` [apps/js-sdk/firecrawl/pnpm-lock.yaml:21-36]()

### Python SDK
The `firecrawl-py` package supports synchronous and asynchronous operations with Pydantic validation [README.md:94-100]().

Sources: [apps/js-sdk/firecrawl/pnpm-lock.yaml:21-36](), [README.md:94-100]()

## Deployment and Operations

Firecrawl is designed for flexible deployment using Docker Compose, Kubernetes, and local development harness runners [SELF_HOST.md:10-18]().

### Worker Services
The system splits background tasks into multiple worker processes to ensure scalability [apps/api/package.json:23-40]():
- **nuq-worker**: Primary worker for scraping and crawling tasks [apps/api/package.json:25-26]().
- **extract-worker**: Specialized for LLM-based data extraction [apps/api/package.json:35-36]().
- **index-worker**: Handles content indexing and synchronization [apps/api/package.json:37-38]().

### Local Development and Self-Hosting
- **Docker Compose**: Orchestrates API, Playwright service, Redis, RabbitMQ, and PostgreSQL [docker-compose.yaml:62-210]().
- **Development Harness**: Launched via `pnpm start` in `apps/api` to manage local processes and containers [CONTRIBUTING.md:16-28]().

Sources: [apps/api/package.json:23-40](), [docker-compose.yaml:62-210](), [CONTRIBUTING.md:16-28]()

---

