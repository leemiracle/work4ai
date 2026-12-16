# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SELF_HOST.md](SELF_HOST.md)
- [apps/api/src/__tests__/snips/v2/agent-effort.test.ts](apps/api/src/__tests__/snips/v2/agent-effort.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts](apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-status.test.ts](apps/api/src/controllers/v2/__tests__/agent-status.test.ts)
- [apps/api/src/controllers/v2/agent-cancel.ts](apps/api/src/controllers/v2/agent-cancel.ts)
- [apps/api/src/controllers/v2/agent-status.ts](apps/api/src/controllers/v2/agent-status.ts)
- [apps/api/src/lib/extract-v3-status.ts](apps/api/src/lib/extract-v3-status.ts)
- [apps/python-sdk/tests/test_agent_partial_types.py](apps/python-sdk/tests/test_agent_partial_types.py)
- [docker-compose.yaml](docker-compose.yaml)

</details>



This guide helps you get Firecrawl running and make your first API requests. It covers both cloud-hosted and self-hosted deployment options, SDK setup, and basic configuration.

For detailed information about specific deployment methods, see:
- Docker deployment and service configuration: [Docker Deployment](#2.1)
- SDK installation and usage patterns: [Client SDK Setup](#2.2)
- Complete environment variable reference: [Environment Configuration](#2.3)

---

## Choosing Your Deployment Path

Firecrawl can be accessed through the hosted cloud API or deployed on your own infrastructure. The choice depends on your security requirements, scale, and control needs.

```mermaid
graph TD
    Start[""Start Here""]
    Start --> Question1{""Need data within controlled environment?""}
    
    Question1 -->|Yes| Question2{""Have Docker and infrastructure resources?""}
    Question1 -->|No| CloudAPI[""Use Cloud API api.firecrawl.dev""]
    
    Question2 -->|Yes| SelfHost[""Self-Host with docker-compose.yaml""]
    Question2 -->|No| CloudAPI
    
    CloudAPI --> SignUp[""1. Sign up at firecrawl.dev""]
    SignUp --> GetKey[""2. Get API key from dashboard""]
    GetKey --> ChooseSDK[""3. Choose SDK or use direct API""]
    
    SelfHost --> SetupDocker[""1. Install Docker and dependencies""]
    SetupDocker --> ConfigEnv[""2. Configure .env file""]
    ConfigEnv --> RunCompose[""3. Run docker compose up""]
    RunCompose --> TestLocal[""4. Test at localhost:3002 via harness.js""]
    
    ChooseSDK --> Ready[""Ready to use""]
    TestLocal --> Ready
```

Sources: [SELF_HOST.md:10-19](), [CONTRIBUTING.md:5-14]()

---

## Deployment Options Comparison

| Feature | Cloud API | Self-Hosted |
|---------|-----------|-------------|
| **Setup Time** | < 5 minutes | 15-30 minutes |
| **Maintenance** | Managed by Firecrawl | Self-managed |
| **Fire Engine Access** | ✅ Full access | ❌ Not available by default |
| **Authentication** | API keys required | Optional (`USE_DB_AUTHENTICATION=false`) |
| **Scaling** | Automatic | Manual configuration |
| **Media Parsing** | PDF, DOCX, etc. | Included in stack |
| **Data Residency** | Firecrawl infrastructure | Your infrastructure |
| **Best For** | Most use cases | High security / custom infra |

Sources: [SELF_HOST.md:20-38](), [README.md:52-61]()

---

## Quick Start: Cloud API

The fastest way to start using Firecrawl is through the cloud API at `api.firecrawl.dev`.

### Step 1: Get Your API Key

1. Sign up at [firecrawl.dev](https://firecrawl.dev) [README.md:88-88]()
2. Navigate to your dashboard
3. Copy your API key (format: `fc-` prefix)

### Step 2: Make Your First Request

Test the API with a simple curl command:

```bash
curl -X POST 'https://api.firecrawl.dev/v2/scrape' \
-H 'Authorization: Bearer fc-YOUR_API_KEY' \
-H 'Content-Type: application/json' \
-d '{
  "url": "firecrawl.dev"
}'
```

Sources: [README.md:173-179]()

---

## Quick Start: Self-Hosted Deployment

For self-hosted deployment, Firecrawl uses Docker Compose to orchestrate multiple services.

### Architecture Overview

```mermaid
graph LR
    subgraph DockerCompose[""docker-compose.yaml Services""]
        API[""api (harness.js)<br/>PORT:3002""]
        Redis[""redis (Cache/Queue)<br/>PORT:6379""]
        RabbitMQ[""rabbitmq (NuQ Backend)<br/>PORT:5672""]
        Playwright[""playwright-service<br/>PORT:3000""]
        Postgres[""nuq-postgres<br/>PORT:5432""]
        FDB[""foundationdb<br/>PORT:4500""]
    end
    
    API -->|"REDIS_URL"| Redis
    API -->|"NUQ_RABBITMQ_URL"| RabbitMQ
    API -->|"PLAYWRIGHT_MICROSERVICE_URL"| Playwright
    API -->|"POSTGRES_HOST"| Postgres
    API -.->|"NUQ_BACKEND=fdb"| FDB
    
    User[""User Requests""] -->|"localhost:3002"| API
```

Sources: [docker-compose.yaml:62-212](), [SELF_HOST.md:43-47]()

### Step 1: Install Prerequisites

Required dependencies:
- Docker (with Docker Compose)
- 8GB+ available RAM recommended for the full stack [docker-compose.yaml:122-123]()
- 4+ CPU cores recommended [docker-compose.yaml:121-121]()

### Step 2: Configure Environment

Create a `.env` file in the root directory. You can use the template provided in `apps/api/.env.example`.

```bash
# Minimum required configuration
PORT=3002
HOST=0.0.0.0
USE_DB_AUTHENTICATION=false
REDIS_URL=redis://redis:6379
PLAYWRIGHT_MICROSERVICE_URL=http://playwright-service:3000/scrape
```

Sources: [apps/api/.env.example:1-10](), [docker-compose.yaml:24-33]()

### Step 3: Start Services

Build and launch all services:

```bash
docker compose build
docker compose up
```

The API server runs via `node dist/src/harness.js --start-docker` [docker-compose.yaml:118-118](). The API will be accessible at `http://localhost:3002`.

Sources: [SELF_HOST.md:3-9](), [docker-compose.yaml:96-124]()

---

## Client SDKs Overview

Firecrawl provides official SDKs for JavaScript/TypeScript, Python, and Rust, among others. Both SDKs support the latest v2 functionality.

### Available SDKs

| SDK | Package | Key Class |
|-----|---------|-----------|
| **JavaScript** | `firecrawl` | `Firecrawl` |
| **Python** | `firecrawl-py` | `Firecrawl` |
| **Rust** | `firecrawl` | `Client` |

Sources: [README.md:1-227]()

### SDK Architecture

```mermaid
graph TB
    subgraph JSSDK[""JavaScript SDK""]
        JSClient[""class Firecrawl""]
        JSWatcher[""Watcher WebSockets""]
        JSClient --> JSWatcher
    end
    
    subgraph PythonSDK[""Python SDK""]
        PyClient[""class Firecrawl Sync""]
        PyAsync[""Async Methods""]
        PyClient --> PyAsync
    end

    subgraph RustSDK[""Rust SDK""]
        RustClient[""struct Client""]
        RustClient --> Scrape[""scrape_url""]
    end
```

Sources: [README.md:1-227]()

### Installation Commands

**JavaScript/TypeScript:**
```bash
npm install firecrawl
```

**Python:**
```bash
pip install firecrawl-py
```

**Rust:**
```toml
firecrawl = "2.5.0"
```

Sources: [README.md:1-227]()

---

## Making Your First Request

### Using JavaScript SDK

```javascript
import { Firecrawl } from 'firecrawl';

const app = new Firecrawl({ apiKey: 'fc-YOUR_API_KEY' });

// Scrape a single URL
const scrapeResponse = await app.scrape('https://firecrawl.dev', {
  formats: ['markdown', 'html'],
});
```

Sources: [README.md:105-113]()

### Using Python SDK

```python
from firecrawl import Firecrawl

firecrawl = Firecrawl(api_key="fc-YOUR_API_KEY")

# Scrape a website
data = firecrawl.scrape('https://firecrawl.dev', formats=['markdown', 'html'])
```

Sources: [README.md:95-100]()

---

## Configuration Overview

Firecrawl's behavior is controlled through environment variables defined in the API and services.

### Essential Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `PORT` | API server port | `3002` |
| `REDIS_URL` | Redis connection string | `redis://redis:6379` |
| `PLAYWRIGHT_MICROSERVICE_URL` | Playwright service endpoint | `http://playwright-service:3000/scrape` |
| `USE_DB_AUTHENTICATION` | Toggle database authentication | `false` (Compose default) |

Sources: [docker-compose.yaml:24-33](), [apps/api/.env.example:1-10]()

### Performance Tuning

| Variable | Purpose | Impact |
|----------|---------|--------|
| `NUM_WORKERS_PER_QUEUE` | Parallel job processing | Controls CPU/Memory load |
| `CRAWL_CONCURRENT_REQUESTS` | Simultaneous page scrapes | Increases crawl throughput |
| `BROWSER_POOL_SIZE` | Playwright browser instances | Parallel browser operations |

Sources: [docker-compose.yaml:34-37]()

---

## Next Steps

1. **Deploy to production**: For details, see [Docker Deployment](#2.1) for service architecture and Kubernetes options.
2. **Configure Advanced Features**: For details, see [Environment Configuration](#2.3) for LLM (OpenAI/Ollama) and Proxy settings.
3. **Explore SDKs**: For details, see [Client SDK Setup](#2.2) for detailed usage of the Watcher and Async patterns.

Sources: [SELF_HOST.md:52-68](), [CONTRIBUTING.md:5-14]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/eval_run.py](.github/scripts/eval_run.py)
- [.github/scripts/resolve_api_image_version.py](.github/scripts/resolve_api_image_version.py)
- [.github/workflows/deploy-image-staging.yml](.github/workflows/deploy-image-staging.yml)
- [.github/workflows/deploy-image.yml](.github/workflows/deploy-image.yml)
- [.github/workflows/deploy-nuq-postgres.yml](.github/workflows/deploy-nuq-postgres.yml)
- [.github/workflows/deploy-playwright.yml](.github/workflows/deploy-playwright.yml)
- [.github/workflows/deploy-redis.yml](.github/workflows/deploy-redis.yml)
- [.github/workflows/eval-prod.yml](.github/workflows/eval-prod.yml)
- [.github/workflows/ghcr-clean.yml](.github/workflows/ghcr-clean.yml)
- [.github/workflows/publish-js-sdk.yml](.github/workflows/publish-js-sdk.yml)
- [.github/workflows/publish-python-sdk.yml](.github/workflows/publish-python-sdk.yml)
- [.github/workflows/test-js-sdk.yml](.github/workflows/test-js-sdk.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SELF_HOST.md](SELF_HOST.md)
- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/src/__tests__/snips/mocks/map-redirect.json](apps/api/src/__tests__/snips/mocks/map-redirect.json)
- [apps/api/src/__tests__/snips/v2/agent-effort.test.ts](apps/api/src/__tests__/snips/v2/agent-effort.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts](apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-status.test.ts](apps/api/src/controllers/v2/__tests__/agent-status.test.ts)
- [apps/api/src/controllers/v2/agent-cancel.ts](apps/api/src/controllers/v2/agent-cancel.ts)
- [apps/api/src/controllers/v2/agent-status.ts](apps/api/src/controllers/v2/agent-status.ts)
- [apps/api/src/lib/extract-v3-status.ts](apps/api/src/lib/extract-v3-status.ts)
- [apps/python-sdk/tests/test_agent_partial_types.py](apps/python-sdk/tests/test_agent_partial_types.py)
- [docker-compose.yaml](docker-compose.yaml)
- [examples/kubernetes/cluster-install/README.md](examples/kubernetes/cluster-install/README.md)
- [examples/kubernetes/cluster-install/api.yaml](examples/kubernetes/cluster-install/api.yaml)
- [examples/kubernetes/cluster-install/configmap.yaml](examples/kubernetes/cluster-install/configmap.yaml)
- [examples/kubernetes/cluster-install/nuq-postgres.yaml](examples/kubernetes/cluster-install/nuq-postgres.yaml)
- [examples/kubernetes/cluster-install/nuq-worker.yaml](examples/kubernetes/cluster-install/nuq-worker.yaml)
- [examples/kubernetes/cluster-install/playwright-service.yaml](examples/kubernetes/cluster-install/playwright-service.yaml)
- [examples/kubernetes/cluster-install/redis.yaml](examples/kubernetes/cluster-install/redis.yaml)
- [examples/kubernetes/cluster-install/secret.yaml](examples/kubernetes/cluster-install/secret.yaml)
- [examples/kubernetes/cluster-install/worker.yaml](examples/kubernetes/cluster-install/worker.yaml)

</details>



This document covers the Docker-based deployment architecture for Firecrawl, including service definitions, configuration management, resource allocation, and deployment procedures. For development setup without Docker, see [CONTRIBUTING.md:16-27](). For production Kubernetes deployment, see the Kubernetes examples in [examples/kubernetes/cluster-install/README.md:1-40]().

## Service Architecture Overview

Firecrawl uses Docker Compose to orchestrate a multi-container architecture. The deployment configuration in [docker-compose.yaml:1-210]() defines a `backend` network where all services communicate internally using container hostnames.

### Code-to-Entity Mapping

The following diagram maps the high-level system components to their respective code entities and configuration parameters.

```mermaid
graph TB
    subgraph "External Access"
        Client["Client Requests"]
        BullBoard["Bull Queue Admin<br/>/admin/BULL_AUTH_KEY/queues"]
    end
    
    subgraph "Docker Network: backend"
        API["api container<br/>node dist/src/harness.js --start-docker"]
        Playwright["playwright-service<br/>apps/playwright-service-ts"]
        Redis["redis container<br/>redis:alpine"]
        RabbitMQ["rabbitmq container<br/>3-management"]
        Postgres["nuq-postgres<br/>apps/nuq-postgres"]
        FDB["foundationdb (Experimental)<br/>7.3.63"]
    end
    
    Client -->|":3002"| API
    BullBoard --> API
    
    API -->|"PLAYWRIGHT_MICROSERVICE_URL"| Playwright
    API -->|"REDIS_URL"| Redis
    API -->|"NUQ_RABBITMQ_URL"| RabbitMQ
    API -->|"POSTGRES_HOST"| Postgres
    API -.->|"NUQ_BACKEND=fdb"| FDB
```

**Sources:** [docker-compose.yaml:1-210](), [apps/api/Dockerfile:106]()

## Service Definitions

### api Service
The `api` service is the central orchestrator. It uses a multi-stage build defined in [apps/api/Dockerfile:1-106]() that includes:
- **Go Shared Library:** Builds `libhtml-to-markdown.so` for high-performance HTML processing [apps/api/Dockerfile:10-18]().
- **FoundationDB Clients:** Installs `libfdb_c` and `fdbcli` for experimental FDB queue support [apps/api/Dockerfile:32-37](), [apps/api/Dockerfile:83-88]().
- **Harness Entrypoint:** Runs `node dist/src/harness.js --start-docker` which boots the Express server and manages background worker processes [apps/api/Dockerfile:106]().

**Sources:** [apps/api/Dockerfile:1-106](), [docker-compose.yaml:96-129]()

### playwright-service
This service provides browser automation. It is configured with resource limits to handle the high memory demands of headless browsers.
- **MAX_CONCURRENT_PAGES:** Tied to `CRAWL_CONCURRENT_REQUESTS` (default 10) to prevent OOM errors [docker-compose.yaml:76]().
- **tmpfs:** Uses a 1GB memory-backed filesystem at `/tmp/.cache` to speed up browser profile operations and reduce disk I/O [docker-compose.yaml:93-94]().

**Sources:** [docker-compose.yaml:63-95]()

### Storage Layer
1. **Redis:** Acts as the hot-tier for BullMQ job management and rate limiting [docker-compose.yaml:130-146]().
2. **RabbitMQ:** Required for the NUQ (New Universal Queue) system used by workers [docker-compose.yaml:147-164]().
3. **nuq-postgres:** Custom build of PostgreSQL that initializes the schema required for the NUQ system [docker-compose.yaml:165-192]().
4. **FoundationDB (Experimental):** An alternative backend for NUQ that can be enabled by setting `NUQ_BACKEND=fdb` [docker-compose.yaml:58-60](), [docker-compose.yaml:193-210]().

**Sources:** [docker-compose.yaml:130-210]()

## Configuration Management

### Core Environment Variables

Configuration is driven by environment variables defined in the `x-common-env` block of the Compose file.

| Variable | Default | Purpose |
|----------|---------|---------|
| `PORT` | 3002 | Public API port [docker-compose.yaml:101]() |
| `NUM_WORKERS_PER_QUEUE` | 8 | Parallel job processing capacity [docker-compose.yaml:34]() |
| `CRAWL_CONCURRENT_REQUESTS`| 10 | Max concurrent pages per crawl [docker-compose.yaml:35]() |
| `BROWSER_POOL_SIZE` | 5 | Size of Playwright browser pool [docker-compose.yaml:37]() |
| `NUQ_BACKEND` | `postgres` | Queue engine selection (postgres/fdb) [docker-compose.yaml:59]() |

**Sources:** [docker-compose.yaml:24-61]()

### AI and Search Integrations
Firecrawl supports multiple AI providers for extraction and search, configured via specific keys.

```mermaid
graph LR
    subgraph "AI Providers"
        OpenAI["OpenAI<br/>OPENAI_API_KEY"]
        Ollama["Ollama<br/>OLLAMA_BASE_URL"]
    end
    
    subgraph "Search Providers"
        SearXNG["SearXNG<br/>SEARXNG_ENDPOINT"]
    end
    
    API_Code["docker-compose.yaml<br/>x-common-env"]
    
    OpenAI & Ollama --> API_Code
    SearXNG --> API_Code
```

**Sources:** [docker-compose.yaml:38-57]()

## Resource Allocation

Resource limits are explicitly defined in the Compose file to ensure stability.

| Service | CPU Limit | Memory Limit | Swap Limit |
|---------|-----------|--------------|------------|
| `api` | 4.0 | 8G | 8G [docker-compose.yaml:126-128]() |
| `playwright-service` | 2.0 | 4G | 4G [docker-compose.yaml:84-86]() |

**Sources:** [docker-compose.yaml:83-86](), [docker-compose.yaml:124-128]()

## Deployment Process

### 1. Environment Setup
Create a `.env` file in the root directory based on the configuration options. Note that the root `.env` only overrides variables explicitly referenced in `docker-compose.yaml` [SELF_HOST.md:40-41]().

### 2. Build and Launch
Build the custom images and start the stack:
```bash
docker compose build
docker compose up -d
```
The API is published to the host by default on port `3002` [SELF_HOST.md:45-47]().

### 3. Verification
Verify the installation by checking service health. The RabbitMQ service includes a healthcheck that the API service depends on [docker-compose.yaml:112-113]().
```bash
# Check if RabbitMQ is healthy
docker compose ps rabbitmq
```

**Sources:** [docker-compose.yaml:147-164](), [SELF_HOST.md:43-51]()

## Security and Persistence

- **Database Exposure:** PostgreSQL, Redis, and RabbitMQ ports are private by default and should remain so unless explicitly secured [SELF_HOST.md:63-64]().
- **Authentication:** The default API is unauthenticated [SELF_HOST.md:55-56](). Setting `USE_DB_AUTHENTICATION=true` requires a functional database configuration [docker-compose.yaml:33](), [SELF_HOST.md:25-28]().
- **Persistence:** The root `docker-compose.yaml` defines no persistent volumes for PostgreSQL, Redis, or RabbitMQ by default. Data will not survive container replacement unless volumes are added [SELF_HOST.md:57-59]().

**Sources:** [SELF_HOST.md:52-66]()

---

# Page: Client SDK Setup

# Client SDK Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/js-sdk/example.js](apps/js-sdk/example.js)
- [apps/js-sdk/example.ts](apps/js-sdk/example.ts)
- [apps/js-sdk/firecrawl/README.md](apps/js-sdk/firecrawl/README.md)
- [apps/js-sdk/firecrawl/package.json](apps/js-sdk/firecrawl/package.json)
- [apps/js-sdk/firecrawl/src/v2/client.ts](apps/js-sdk/firecrawl/src/v2/client.ts)
- [apps/js-sdk/firecrawl/src/v2/types.ts](apps/js-sdk/firecrawl/src/v2/types.ts)
- [apps/js-sdk/package.json](apps/js-sdk/package.json)
- [apps/js-sdk/pnpm-lock.yaml](apps/js-sdk/pnpm-lock.yaml)
- [apps/js-sdk/pnpm-workspace.yaml](apps/js-sdk/pnpm-workspace.yaml)
- [apps/python-sdk/README.md](apps/python-sdk/README.md)
- [apps/python-sdk/example.py](apps/python-sdk/example.py)
- [apps/python-sdk/firecrawl/__init__.py](apps/python-sdk/firecrawl/__init__.py)
- [apps/python-sdk/firecrawl/client.py](apps/python-sdk/firecrawl/client.py)
- [apps/python-sdk/firecrawl/types.py](apps/python-sdk/firecrawl/types.py)
- [apps/python-sdk/firecrawl/v2/client.py](apps/python-sdk/firecrawl/v2/client.py)
- [apps/python-sdk/firecrawl/v2/client_async.py](apps/python-sdk/firecrawl/v2/client_async.py)
- [apps/python-sdk/firecrawl/v2/types.py](apps/python-sdk/firecrawl/v2/types.py)
- [apps/python-sdk/pyproject.toml](apps/python-sdk/pyproject.toml)
- [apps/python-sdk/requirements.txt](apps/python-sdk/requirements.txt)
- [apps/python-sdk/setup.py](apps/python-sdk/setup.py)

</details>



This page provides quick start instructions for installing and configuring Firecrawl's official client SDKs. It covers package installation, credential configuration, and basic client initialization for JavaScript/TypeScript and Python environments.

For comprehensive SDK usage patterns, API method documentation, and advanced features, see [Client SDKs]().

---

## Available SDKs

Firecrawl provides official client implementations across multiple ecosystems, abstracting away versioning complexities with v2 as the default:

| SDK | Package Name | Language | Min Version | Repository Path |
|-----|--------------|----------|-------------|-----------------|
| JavaScript/TypeScript | `@mendable/firecrawl-js` | TypeScript | Node.js ≥22.0.0 | `apps/js-sdk/firecrawl/` |
| Python | `firecrawl-py` | Python | Python ≥3.8 | `apps/python-sdk/` |
| CLI | `firecrawl-cli` | Node.js | N/A | (separate repository) |

All SDKs communicate with the API server via HTTP/HTTPS, supporting v1 and v2 API contracts.

Sources: [apps/js-sdk/firecrawl/package.json:2-74](), [apps/python-sdk/firecrawl/__init__.py:21-44]()

---

## JavaScript/TypeScript SDK Setup

### Installation

Install via your preferred package manager:

```bash
npm install @mendable/firecrawl-js
# or
yarn add @mendable/firecrawl-js
# or
pnpm add @mendable/firecrawl-js
```

The package is published as an ES module with CommonJS compatibility via `apps/js-sdk/firecrawl/package.json` exports:

```json
"exports": {
  ".": {
    "import": "./dist/index.js",
    "default": "./dist/index.cjs"
  }
}
```

Sources: [apps/js-sdk/firecrawl/package.json:7-14]()

### Basic Configuration

The SDK exports a unified `Firecrawl` client in `apps/js-sdk/firecrawl/src/index.ts` that extends `FirecrawlClient` defined in `apps/js-sdk/firecrawl/src/v2/client.ts`:

```typescript
import Firecrawl from '@mendable/firecrawl-js';

const app = new Firecrawl({
  apiKey: 'fc-your-api-key-here',
  apiUrl: 'https://api.firecrawl.dev'
});

// Execute v2 scrape
const doc = await app.scrape('https://example.com', { formats: ['markdown'] });

// Access legacy v1 client via lazy-loaded property
const v1Result = await app.v1.scrapeUrl('https://example.com');
```

The `FirecrawlClientOptions` interface configures transport behavior:

| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `apiKey` | `string` | No | `process.env.FIRECRAWL_API_KEY` | API authentication key |
| `apiUrl` | `string` | No | `https://api.firecrawl.dev` | Base URL for API server |
| `timeoutMs` | `number` | No | None | Per-request timeout |
| `maxRetries` | `number` | No | 3 | Max retries for transient failures |
| `backoffFactor` | `number` | No | 0.5 | Exponential backoff factor |

Sources: [apps/js-sdk/firecrawl/src/v2/client.ts:122-133](), [apps/js-sdk/firecrawl/src/index.ts:1-61]()

### SDK Architecture (Code Entity Space)

```mermaid
graph TD
    Entry["apps/js-sdk/firecrawl/src/index.ts"] --> FirecrawlClass["class Firecrawl"]
    FirecrawlClass --> V2Client["class FirecrawlClient<br/>apps/js-sdk/firecrawl/src/v2/client.ts"]
    FirecrawlClass -.-> V1Client["class FirecrawlAppV1<br/>lazy-loaded v1"]
    
    subgraph "Transport & Validation"
        V2Client --> HttpClient["class HttpClient<br/>apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts"]
        HttpClient --> Axios["axios"]
        V2Client --> Zod["zod schema validation"]
    end
```
Sources: [apps/js-sdk/firecrawl/src/index.ts:1-61](), [apps/js-sdk/firecrawl/src/v2/client.ts:142-172]()

---

## Python SDK Setup

### Installation

Install via pip:

```bash
pip install firecrawl-py
```

Sources: [apps/python-sdk/README.md:9-11]()

### Basic Configuration

The Python SDK provides synchronous and asynchronous clients exported in `apps/python-sdk/firecrawl/__init__.py`:

```python
from firecrawl import Firecrawl, AsyncFirecrawl
import os

# Synchronous v2 client
app = Firecrawl(
    api_key=os.getenv('FIRECRAWL_API_KEY'),
    api_url=os.getenv('FIRECRAWL_API_URL', 'https://api.firecrawl.dev')
)

doc = app.scrape('https://example.com', formats=['markdown'])
print(doc.markdown)

# Asynchronous v2 client
import asyncio
async_app = AsyncFirecrawl(api_key='fc-your-key')

async def scrape_async():
    return await async_app.scrape('https://example.com')

result = asyncio.run(scrape_async())
```

Sources: [apps/python-sdk/firecrawl/__init__.py:9-11](), [apps/python-sdk/example.py:14-31]()

### Client Class Hierarchy (Code Entity Space)

```mermaid
graph TD
    Init["apps/python-sdk/firecrawl/__init__.py"] --> SyncClient["class Firecrawl<br/>apps/python-sdk/firecrawl/client.py"]
    Init --> AsyncClient["class AsyncFirecrawl<br/>apps/python-sdk/firecrawl/client_async.py"]
    
    SyncClient --> HttpClient["class HttpClient<br/>apps/python-sdk/firecrawl/v2/utils/http_client.py"]
    AsyncClient --> AsyncHttpClient["class AsyncHttpClient<br/>apps/python-sdk/firecrawl/v2/utils/http_client_async.py"]
    
    SyncClient --> Watcher["class Watcher<br/>apps/python-sdk/firecrawl/v2/watcher.py"]
    AsyncClient --> AsyncWatcher["class AsyncWatcher<br/>apps/python-sdk/firecrawl/v2/watcher_async.py"]
```
Sources: [apps/python-sdk/firecrawl/__init__.py:9-11](), [apps/python-sdk/firecrawl/client.py:106-161](), [apps/python-sdk/firecrawl/client_async.py:100-134]()

### Logging Configuration

Logging is controlled by `FIRECRAWL_LOGGING_LEVEL`:

```bash
export FIRECRAWL_LOGGING_LEVEL=DEBUG
```

The `setup_logging()` function in `apps/python-sdk/firecrawl/__init__.py` attaches a console handler or a `NullHandler`.

Sources: [apps/python-sdk/firecrawl/__init__.py:50-96]()

---

## Environment Variables and Loading

SDKs automatically inspect process environment variables if parameters are omitted:

| Variable | Purpose | Default | Used By |
|----------|---------|---------|---------|
| `FIRECRAWL_API_KEY` | API authentication key | None | All SDKs |
| `FIRECRAWL_API_URL` | API base URL | `https://api.firecrawl.dev` | All SDKs |
| `FIRECRAWL_LOGGING_LEVEL` | Log verbosity | None | Python SDK |

### Initialization Sequence

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant SDK as "FirecrawlClient"
    participant Env as "Environment Variables"
    
    User->>SDK: new FirecrawlClient(options)
    SDK->>Env: read FIRECRAWL_API_KEY
    SDK->>Env: read FIRECRAWL_API_URL
    alt options.apiKey provided
        SDK->>SDK: assign options.apiKey
    else
        SDK->>Env: fallback to process.env
    end
    SDK-->>User: client instance ready
```
Sources: [apps/js-sdk/firecrawl/src/v2/client.ts:154-172](), [apps/python-sdk/firecrawl/client.py:138-153]()

---

## Dependency Overview

### JavaScript/TypeScript Dependencies
- `axios`: HTTP request transport [apps/js-sdk/firecrawl/package.json:29]()
- `zod`: Runtime schema validation [apps/js-sdk/firecrawl/package.json:32]()
- `zod-to-json-schema`: Conversion for LLM extraction payloads [apps/js-sdk/firecrawl/package.json:33]()
- `typescript-event-target`: Event handling for watchers [apps/js-sdk/firecrawl/package.json:31]()

Sources: [apps/js-sdk/firecrawl/package.json:28-34]()

### Python Dependencies
- `requests`: Synchronous HTTP client [apps/python-sdk/setup.py:30]()
- `aiohttp`: Asynchronous HTTP client [apps/python-sdk/setup.py:37]()
- `websockets`: WebSocket streaming for jobs [apps/python-sdk/setup.py:33]()
- `pydantic`: Model validation and serialization [apps/python-sdk/setup.py:36]()

Sources: [apps/python-sdk/setup.py:29-38]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-server.yml](.github/workflows/test-server.yml)
- [apps/api/.env.example](apps/api/.env.example)
- [apps/api/src/__tests__/snips/v2/agent-hints.test.ts](apps/api/src/__tests__/snips/v2/agent-hints.test.ts)
- [apps/api/src/config.ts](apps/api/src/config.ts)
- [apps/api/src/lib/__tests__/rollout.test.ts](apps/api/src/lib/__tests__/rollout.test.ts)
- [apps/api/src/lib/agent-hint-rules.test.ts](apps/api/src/lib/agent-hint-rules.test.ts)
- [apps/api/src/lib/agent-hint-signals.test.ts](apps/api/src/lib/agent-hint-signals.test.ts)
- [apps/api/src/lib/agent-hint-signals.ts](apps/api/src/lib/agent-hint-signals.ts)
- [apps/api/src/lib/agent-hints-provider.test.ts](apps/api/src/lib/agent-hints-provider.test.ts)
- [apps/api/src/lib/rollout.ts](apps/api/src/lib/rollout.ts)
- [apps/api/src/lib/serp-url.test.ts](apps/api/src/lib/serp-url.test.ts)
- [apps/api/src/lib/serp-url.ts](apps/api/src/lib/serp-url.ts)
- [apps/api/src/middlewares/__tests__/agent-hints.test.ts](apps/api/src/middlewares/__tests__/agent-hints.test.ts)
- [apps/api/src/middlewares/agent-hints.ts](apps/api/src/middlewares/agent-hints.ts)
- [apps/api/src/services/autumn/__tests__/autumn.service.test.ts](apps/api/src/services/autumn/__tests__/autumn.service.test.ts)
- [apps/api/src/services/autumn/__tests__/firebill.test.ts](apps/api/src/services/autumn/__tests__/firebill.test.ts)
- [apps/api/src/services/autumn/autumn.service.ts](apps/api/src/services/autumn/autumn.service.ts)
- [apps/api/src/services/autumn/firebill.ts](apps/api/src/services/autumn/firebill.ts)
- [apps/api/src/services/autumn/metrics.ts](apps/api/src/services/autumn/metrics.ts)
- [apps/api/src/services/autumn/types.ts](apps/api/src/services/autumn/types.ts)
- [apps/api/src/services/monitoring/runner.reservation.test.ts](apps/api/src/services/monitoring/runner.reservation.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v2/agent-hints.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v2/agent-hints.test.ts)

</details>



This document provides a complete reference for environment variables, feature flags, and configuration options within the Firecrawl codebase (`apps/api/src/config.ts`). It details how the system is parameterized across local, Docker, and Kubernetes deployments, and how external service integrations, billing layers, keyless tiers, and agent hints are configured.

---

## Configuration Architecture

Firecrawl employs a centralized configuration pattern backed by strict Zod schema validation [apps/api/src/config.ts:1-167](). Raw environment variables are parsed, preprocessed (handling empty strings, delimited lists, and booleans), and exposed as a typed `config` object.

### Configuration Data Flow

```mermaid
graph TD
    subgraph "Natural Language / Environment Space"
        DotEnv[".env and .env.example"]
        SysEnv["System Environment Variables"]
        DockerComp["docker-compose.yaml environment definitions"]
    end

    subgraph "Code Entity Space: Configuration Loading"
        ConfigTS["apps/api/src/config.ts"]
        ZodSchema["configSchema (Zod Object)"]
        Codecs["delimitedList / emptyStringAsUndefined"]
    end

    subgraph "System Consumption Space"
        AuthMW["authMiddleware (shared.ts)"]
        ScrapeURL["scrapeURL Orchestrator"]
        AutumnSvc["AutumnService (autumn.service.ts)"]
        AgentHints["agentHintsMiddleware (agent-hints.ts)"]
    end

    DotEnv --> ConfigTS
    SysEnv --> ConfigTS
    DockerComp --> ConfigTS
    ConfigTS --> ZodSchema
    ZodSchema --> Codecs
    Codecs --> ConfigTS
    ConfigTS -- "export const config" --> AuthMW
    ConfigTS -- "export const config" --> ScrapeURL
    ConfigTS -- "export const config" --> AutumnSvc
    ConfigTS -- "export const config" --> AgentHints
```
**Sources:** [apps/api/src/config.ts:1-71](), [apps/api/src/middlewares/agent-hints.ts:1-87]()

---

## Core Application Settings

These variables control application server binding, logging, internal service discovery, and production mode flags.

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST` | `localhost` | Bind address for the Express server [apps/api/src/config.ts:74](). |
| `PORT` | `3002` | Port for the main API server [apps/api/src/config.ts:75](). |
| `ENV` | `undefined` | Environment name descriptor (e.g. `local`, `test`, `production`) [apps/api/src/config.ts:73](). |
| `IS_PRODUCTION` | `undefined` | Boolean flag (`stringbool`) enabling production-specific optimizations [apps/api/src/config.ts:76](). |
| `IS_KUBERNETES` | `undefined` | Boolean flag indicating execution inside a Kubernetes cluster [apps/api/src/config.ts:77](). |
| `LOGGING_LEVEL` | `undefined` | Verbosity level (`NONE`, `ERROR`, `WARN`, `INFO`, `DEBUG`, `TRACE`) [apps/api/src/config.ts:81](), [apps/api/.env.example:145-154](). |
| `FIRECRAWL_APP_HOST` | `firecrawl-app-service` | Internal service host reference [apps/api/src/config.ts:78](). |
| `FIRECRAWL_APP_PORT` | `3002` | Internal service port reference [apps/api/src/config.ts:79](). |
| `FIRECRAWL_APP_SCHEME` | `http` | Protocol scheme for internal service calls [apps/api/src/config.ts:80](). |
| `EXPRESS_TRUST_PROXY` | `undefined` | Numeric setting for Express `trust proxy` configuration [apps/api/src/config.ts:120](). |

**Sources:** [apps/api/src/config.ts:71-121](), [apps/api/.env.example:1-4](), [apps/api/.env.example:145-154]()

---

## Keyless Tier & Rate Limiting Configuration

Firecrawl supports unauthenticated (keyless) tiers with daily quotas, protected by IP verification and threat protection layers.

| Variable | Default | Description |
|----------|---------|-------------|
| `KEYLESS_CREDITS_PER_DAY` | `undefined` | Non-negative integer capping keyless credits per IP/day [apps/api/src/config.ts:124](). |
| `KEYLESS_REQUESTS_PER_DAY` | `undefined` | Non-negative integer capping keyless requests per IP/day [apps/api/src/config.ts:125](). |
| `KEYLESS_PROXY_SECRET` | `undefined` | Shared secret allowing trusted proxies (e.g., MCP server) to forward real client IPs via `x-firecrawl-keyless-ip` [apps/api/src/config.ts:126-129](). |
| `KEYLESS_CONVERSION_HMAC_SECRET` | `undefined` | Dedicated HMAC key (min 32 chars) for anonymizing quota-exhaustion events [apps/api/src/config.ts:133](). |
| `KEYLESS_SIGNUP_LINK_KEYS` | `undefined` | Comma-separated base64 16-byte AES keys for keyless signup tokens (`firecrawl.dev/k/<token>`) [apps/api/src/config.ts:139-149](). |
| `SPUR_API_KEY` | `undefined` | Spur Context API token for checking client IPs against VPN/proxy/TOR infrastructure [apps/api/src/config.ts:155-157](). |
| `GOOGLE_WEB_RISK_API_KEY` | `undefined` | API key for Google Web Risk enterprise domain risk blocking [apps/api/src/config.ts:163](). |

**Sources:** [apps/api/src/config.ts:122-167]()

---

## Billing and Credit Management (Autumn & Firebill)

Firecrawl uses **Autumn** (`AutumnService`) for credit tracking and plan enforcement, alongside the **firebill** subsystem for high-throughput partner billing routing [apps/api/src/services/autumn/autumn.service.ts:122]().

### Billing Routing Architecture

```mermaid
graph LR
    subgraph "Natural Language / Request Space"
        ApiReq["API Request (/v2/scrape, /v2/search)"]
    end

    subgraph "Code Entity Space: Autumn & Firebill"
        AuthMiddleware["authMiddleware (shared.ts)"]
        AutumnSvc["AutumnService (autumn.service.ts)"]
        FeatureId["featureIdForBillingEndpoint()"]
        FirebillRoute["shouldRouteToFirebill()"]
        FirebillTrack["firebillTrack() / firebillLock()"]
    end

    ApiReq --> AuthMiddleware
    AuthMiddleware --> AutumnSvc
    AutumnSvc --> FeatureId
    AutumnSvc --> FirebillRoute
    FirebillRoute -- "Allowlisted / Rolled out" --> FirebillTrack
```
**Sources:** [apps/api/src/services/autumn/autumn.service.ts:64-66](), [apps/api/src/services/autumn/firebill.ts:1-15](), [apps/api/src/services/autumn/__tests__/firebill.test.ts:79-116]()

### Billing Configuration Variables

| Variable | Description |
|----------|-------------|
| `AUTUMN_SECRET_KEY` | Secret API key for authenticating with the Autumn billing service. |
| `CREDITS_FEATURE_ID` | Feature identifier for general scraping credits (`CREDITS`) [apps/api/src/services/autumn/autumn.service.ts:38](). |
| `SEARCH_CREDITS_FEATURE_ID` | Feature identifier for search-specific credits (`SEARCH_CREDITS`) [apps/api/src/services/autumn/autumn.service.ts:39](). |
| `FIREBILL_URL` | Base URL for the firebill billing proxy service [apps/api/src/services/autumn/__tests__/firebill.test.ts:19](). |
| `FIREBILL_SECRET` | Shared authentication secret for firebill [apps/api/src/services/autumn/__tests__/firebill.test.ts:20](). |
| `FIREBILL_ROLLOUT_PERCENT` | Percentage rollout for routing organization billing through firebill [apps/api/src/services/autumn/__tests__/firebill.test.ts:22](). |

**Sources:** [apps/api/src/services/autumn/autumn.service.ts:37-41](), [apps/api/src/services/autumn/firebill.ts:1-24](), [apps/api/src/services/autumn/__tests__/firebill.test.ts:17-25]()

---

## AI Provider & Agent Configuration

AI-driven features, extraction, and agent hints middleware are parameterized via dedicated environment variables and routing layers.

### AI & Agent Hints Routing Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        PromptReq["LLM Extraction / Agent Request"]
        AgentReq["POST /v2/scrape with X-Firecrawl-Agent-Hints"]
    end

    subgraph "Code Entity Space: AI and Hints"
        GetModel["getModel() (generic-ai.ts)"]
        AgentMW["agentHintsMiddleware (agent-hints.ts)"]
        ProviderMW["agentHintsProviderMiddleware (agent-hints.ts)"]
        GetHints["getProviderHints() (agent-hints-provider.ts)"]
    end

    subgraph "Environment Variables"
        OAI["OPENAI_API_KEY / OPENAI_BASE_URL"]
        Llama["LLAMAPARSE_API_KEY"]
        AgentProv["AGENT_HINTS_PROVIDER_URL / SECRET"]
    end

    PromptReq --> GetModel
    OAI --> GetModel
    Llama --> GetModel
    AgentReq --> AgentMW
    AgentMW --> ProviderMW
    ProviderMW --> GetHints
    AgentProv --> GetHints
```
**Sources:** [apps/api/src/config.ts:89-117](), [apps/api/src/middlewares/agent-hints.ts:62-123]()

### AI and Agent Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | `undefined` | API key for OpenAI and compatible LLM providers [apps/api/.env.example:72]() |
| `OPENAI_BASE_URL` | `undefined` | Custom endpoint for OpenAI-compatible LLM inference |
| `LLAMAPARSE_API_KEY` | `undefined` | Key for LlamaParse advanced PDF extraction service [apps/api/.env.example:86]() |
| `AGENT_HINTS_PROVIDER_URL` | `undefined` | External provider URL for auxiliary agent hints; inert when unset [apps/api/src/config.ts:94-100]() |
| `AGENT_HINTS_PROVIDER_SECRET` | `undefined` | Secret key for authenticating with the external agent hints provider [apps/api/src/config.ts:102]() |
| `AGENT_HINTS_PROVIDER_TIMEOUT_MS` | `50` | Timeout in milliseconds for agent hints provider requests [apps/api/src/config.ts:108-112]() |

**Sources:** [apps/api/src/config.ts:85-117](), [apps/api/.env.example:71-86](), [apps/api/src/middlewares/agent-hints.ts:1-123]()

---

## Scrape, Crawl, and Search Tuning

Concurrency limits, browser pool sizes, and search integration endpoints are controlled by the following options:

| Variable | Default | Description |
|----------|---------|-------------|
| `NUM_WORKERS_PER_QUEUE` | `8` | Number of worker processes spawned per queue [apps/api/.env.example:41]() |
| `CRAWL_CONCURRENT_REQUESTS` | `10` | Maximum parallel page requests per crawl job [apps/api/.env.example:44]() |
| `MAX_CONCURRENT_JOBS` | `5` | Maximum number of simultaneous crawl jobs [apps/api/.env.example:48]() |
| `BROWSER_POOL_SIZE` | `5` | Size of the Playwright browser instance pool [apps/api/.env.example:52]() |
| `PLAYWRIGHT_MICROSERVICE_URL` | `http://playwright-service:3000/scrape` | Endpoint URL for the Playwright worker service [apps/api/.env.example:9]() |
| `SEARCHAPI_API_KEY` | `undefined` | API key for SearchApi.com integration [apps/api/.env.example:34]() |
| `SEARCHAPI_ENGINE` | `undefined` | Default search engine for SearchApi (`google`, `bing`, etc.) [apps/api/.env.example:35]() |
| `SEARXNG_ENDPOINT` | `undefined` | Endpoint URL for a self-hosted SearXNG search instance [.github/workflows/test-server.yml:55]() |
| `BLOCK_MEDIA` | `undefined` | Blocks media and image requests during scraping to conserve proxy bandwidth [apps/api/.env.example:129]() |

**Sources:** [.github/workflows/test-server.yml:47-64](), [apps/api/.env.example:1-161]()

---

# Page: System Architecture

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

# Page: Service Components

# Service Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SELF_HOST.md](SELF_HOST.md)
- [apps/api/src/__tests__/snips/v2/agent-effort.test.ts](apps/api/src/__tests__/snips/v2/agent-effort.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts](apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-status.test.ts](apps/api/src/controllers/v2/__tests__/agent-status.test.ts)
- [apps/api/src/controllers/v2/agent-cancel.ts](apps/api/src/controllers/v2/agent-cancel.ts)
- [apps/api/src/controllers/v2/agent-status.ts](apps/api/src/controllers/v2/agent-status.ts)
- [apps/api/src/lib/extract-v3-status.ts](apps/api/src/lib/extract-v3-status.ts)
- [apps/api/src/lib/html-to-markdown-client.ts](apps/api/src/lib/html-to-markdown-client.ts)
- [apps/api/src/scraper/scrapeURL/engines/fetch/index.ts](apps/api/src/scraper/scrapeURL/engines/fetch/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/playwright/index.ts](apps/api/src/scraper/scrapeURL/engines/playwright/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.proxy.test.ts](apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.proxy.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts](apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts)
- [apps/api/src/scraper/scrapeURL/lib/fetch.ts](apps/api/src/scraper/scrapeURL/lib/fetch.ts)
- [apps/go-html-to-md-service/handler.go](apps/go-html-to-md-service/handler.go)
- [apps/go-html-to-md-service/handler_test.go](apps/go-html-to-md-service/handler_test.go)
- [apps/go-html-to-md-service/main.go](apps/go-html-to-md-service/main.go)
- [apps/playwright-service-ts/Dockerfile](apps/playwright-service-ts/Dockerfile)
- [apps/playwright-service-ts/README.md](apps/playwright-service-ts/README.md)
- [apps/playwright-service-ts/api.ts](apps/playwright-service-ts/api.ts)
- [apps/playwright-service-ts/helpers/get_error.ts](apps/playwright-service-ts/helpers/get_error.ts)
- [apps/playwright-service-ts/package.json](apps/playwright-service-ts/package.json)
- [apps/playwright-service-ts/pnpm-lock.yaml](apps/playwright-service-ts/pnpm-lock.yaml)
- [apps/playwright-service-ts/pnpm-workspace.yaml](apps/playwright-service-ts/pnpm-workspace.yaml)
- [apps/playwright-service-ts/tsconfig.json](apps/playwright-service-ts/tsconfig.json)
- [apps/python-sdk/tests/test_agent_partial_types.py](apps/python-sdk/tests/test_agent_partial_types.py)
- [apps/test-site/public/client-redirect.html](apps/test-site/public/client-redirect.html)
- [docker-compose.yaml](docker-compose.yaml)

</details>



This page documents the individual services that comprise the Firecrawl distributed system. Each service has specific responsibilities, ranging from handling incoming HTTP requests and WebSocket connections to processing background queues, managing browser automation instances, and persisting job state across relational and caching layers.

## Service Architecture Overview

Firecrawl is structured as a distributed microservice architecture where core components communicate over Redis, PostgreSQL (`nuq-postgres`), and RabbitMQ [`docker-compose.yaml:24-61`](). The API server (`apps/api`) acts as the entry point, while dedicated worker processes handle asynchronous tasks such as web crawling, LLM-based extraction, deep research, and URL monitoring.

### Diagram: System-Wide Service Topology to Code Entities

```mermaid
graph TB
    subgraph "API & Gateway Layer"
        API["API Server<br/>(apps/api/src/index.ts)"]
    end
    
    subgraph "Background Workers"
        QueueWorker["queue-worker<br/>(apps/api/src/services/queue-worker.ts)"]
        ScrapeWorker["nuq-worker<br/>(apps/api/src/workers/nuq.ts)"]
        ExtractWorker["extract-worker<br/>(apps/api/src/workers/extract.ts)"]
        IndexWorker["index-worker<br/>(apps/api/src/workers/index.ts)"]
    end
    
    subgraph "Browser Microservice"
        PlaywrightService["playwright-service<br/>(apps/playwright-service-ts/api.ts)"]
    end
    
    subgraph "Persistence & Broker Layer"
        Redis["Redis<br/>(redis:alpine)"]
        Postgres["PostgreSQL<br/>(apps/nuq-postgres)"]
        RabbitMQ["RabbitMQ<br/>(rabbitmq:3-management)"]
    end
    
    API -->|"BullMQ & Cache"| Redis
    API -->|"Relational Data"| Postgres
    API -->|"NuQ Broker"| RabbitMQ
    API -->|"HTTP /scrape"| PlaywrightService
    
    QueueWorker --> Redis
    QueueWorker --> Postgres
    
    ScrapeWorker --> Redis
    ScrapeWorker --> Postgres
    ScrapeWorker --> RabbitMQ
    ScrapeWorker --> PlaywrightService
    
    ExtractWorker --> Redis
    ExtractWorker --> Postgres
    
    IndexWorker --> Redis
    IndexWorker --> Postgres
```

**Sources:** `[docker-compose.yaml:62-210]()`, `[apps/api/package.json:20-41]()`, `[apps/playwright-service-ts/api.ts:1-115]()`

---

## API Server

The API server is the primary control plane for Firecrawl. Built as an Express application, it orchestrates client requests across API versions (`v0`, `v1`, `v2`), enforces authentication, computes rate limits, and enqueues jobs into BullMQ and the NuQ queue system [`docker-compose.yaml:96-128`]().

### Service Configuration & Initialization

- **Host & Port**: Configured via environment variables `HOST` (`0.0.0.0`) and `PORT` / `INTERNAL_PORT` (default `3002`) `[docker-compose.yaml:100-101]()`.
- **Harness Startup**: Launched via `node dist/src/harness.js --start-docker` in self-hosted and local environments `[docker-compose.yaml:123]()`.
- **Dependencies**: Depends on `redis`, `playwright-service`, `rabbitmq`, and optionally `nuq-postgres` (`nuq-postgres` is required unless `NUQ_BACKEND=fdb` is active) `[docker-compose.yaml:107-118]()`.

**Sources:** `[docker-compose.yaml:96-128]()`, `[SELF_HOST.md:43-48]()`

---

## Worker Services

Firecrawl separates job execution into distinct background workers to isolate workloads and prevent resource starvation. Each worker consumes from specific Redis or RabbitMQ queues defined in package scripts.

### Worker Process Mapping

| Worker Process | Associated Script Command | Primary Operational Responsibility |
|----------------|---------------------------|-------------------------------------|
| `queue-worker` | `worker:production` `[apps/api/package.json:25]()` | Executes Deep Research and LLM text generation workflows. |
| `nuq-worker` | `nuq-worker:production` `[apps/api/package.json:27]()` | Consumes from the NuQ `scrapeQueue` for parallel crawling and scraping. |
| `nuq-fdb-worker` | `nuq-fdb-worker:production` `[apps/api/package.json:29]()` | FoundationDB-backed scraping operations when `NUQ_BACKEND=fdb` `[docker-compose.yaml:58-60]()`. |
| `extract-worker` | `extract-worker:production` `[apps/api/package.json:37]()` | Handles asynchronous LLM-powered structured extraction tasks. |
| `index-worker` | `index-worker:production` `[apps/api/package.json:39]()` | Manages billing synchronization, precrawl job budgeting, and periodic syncing. |
| `zdr-worker` | `zdr-worker:production` `[apps/api/package.json:41]()` | Executes URL change monitoring, content diffing, and judgment logic. |

**Sources:** `[apps/api/package.json:24-41]()`, `[docker-compose.yaml:58-60]()`

---

## Playwright Service

The `playwright-service` runs as an isolated TypeScript Express application (`apps/playwright-service-ts/api.ts`) providing headless browser automation to the API server and scrape workers `[apps/playwright-service-ts/api.ts:1-20]()`.

### Implementation Details & Concurrency Control

- **Browser Initialization**: Launches a persistent Chromium instance via `chromium.launch` with security flags `--no-sandbox`, `--disable-setuid-sandbox`, and `--disable-dev-shm-usage` `[apps/playwright-service-ts/api.ts:189-202]`.
- **Concurrency Limiting**: Uses a custom `Semaphore` implementation initialized with `MAX_CONCURRENT_PAGES` (defaulting to `10`) to queue and throttle simultaneous page evaluations `[apps/playwright-service-ts/api.ts:122-160]`.
- **SSRF Prevention**: Validates incoming and redirect URLs via `assertSafeTargetUrl` and `isInternalHost` to block private/internal IP ranges unless `ALLOW_LOCAL_WEBHOOKS=true` `[apps/playwright-service-ts/api.ts:47-86]`.
- **Proxy-Chain Integration**: Spins up an internal proxy via `startSSRFProxy` using the `proxy-chain` library to inspect and secure target requests before hitting upstream proxies `[apps/playwright-service-ts/api.ts:99-115]()`.
- **Content Filtering**: Automatically aborts requests matching ad-serving domains (`AD_SERVING_DOMAINS`) and blocks heavy media assets when `BLOCK_MEDIA=true` `[apps/playwright-service-ts/api.ts:24-36, 162-237]()`.

### Diagram: Playwright Execution Flow to Code Entities

```mermaid
sequenceDiagram
    participant Worker as "scrape-worker"
    participant API as "playwright-service (apps/playwright-service-ts/api.ts)"
    participant Sem as "Semaphore"
    participant Browser as "Chromium (chromium.launch)"

    Worker->>API: POST /scrape {url, wait_after_load, timeout}
    API->>Sem: acquire()
    Sem-->>API: permit granted
    API->>Browser: browser.newContext(contextOptions)
    API->>Browser: page.goto(url)
    Browser-->>API: resolved DOM / content
    API->>Sem: release()
    API-->>Worker: {content, pageStatusCode, contentType}
```

**Sources:** `[apps/playwright-service-ts/api.ts:1-238]()`, `[apps/playwright-service-ts/package.json:1-33]()`

---

## Scraping Engines and Secure Networking

The scraping subsystem (`apps/api/src/scraper/scrapeURL`) supports multiple execution engines, including `fetch`, `playwright`, and `fire-engine`. Network requests enforce rigorous security guardrails.

### Secure Fetch and Undici Dispatchers

- **Robust Fetch**: Implemented in `apps/api/src/scraper/scrapeURL/lib/fetch.ts` (`robustFetch`), handling retries, abort signals, and JSON validation schemas `[apps/api/src/scraper/scrapeURL/lib/fetch.ts:45-64]()`.
- **Private IP Rejection**: `apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts` defines `rejectPrivateIPLiteralTargets`, an Undici composer interceptor that blocks private IP literals and `localhost` targets across redirects unless `ALLOW_LOCAL_WEBHOOKS=true` `[apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts:28-66]()`.
- **Socket Inspection**: `attachSecurityCheck` binds to socket connection events to immediately destroy sockets resolving to private IP ranges at the TCP level `[apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts:94-110]()`.

**Sources:** `[apps/api/src/scraper/scrapeURL/lib/fetch.ts:1-64]()`, `[apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts:1-145]()`

---

## Data Layer Services

Firecrawl relies on a multi-tier persistence and messaging topology:

1. **Redis (`redis:alpine`)**: Handles BullMQ job states, rate-limiting counters, and ephemeral caching (`REDIS_URL`) `[docker-compose.yaml:25, 130-146]()`.
2. **PostgreSQL (`nuq-postgres`)**: Acts as the primary relational store for the NuQ crawl and job queue system, running health checks via `pg_isready` `[docker-compose.yaml:165-192]()`.
3. **RabbitMQ (`rabbitmq:3-management`)**: Serves as the message broker for the NuQ queue system (`NUQ_RABBITMQ_URL`), verified via `rabbitmq-diagnostics` health checks `[docker-compose.yaml:104, 147-164]()`.
4. **FoundationDB**: Optional distributed key-value store (`foundationdb:7.3.63`) utilized as an experimental high-concurrency queue backend when `NUQ_BACKEND=fdb` `[docker-compose.yaml:58-60, 196-210]()`.

**Sources:** `[docker-compose.yaml:24-61, 130-210]()`, `[SELF_HOST.md:43-59]()`

---

# Page: Queue and Worker System

# Queue and Worker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/nuq-fdb/router.test.ts](apps/api/src/__tests__/nuq-fdb/router.test.ts)
- [apps/api/src/__tests__/snips/v2/crawl.test.ts](apps/api/src/__tests__/snips/v2/crawl.test.ts)
- [apps/api/src/controllers/v0/crawl-status.ts](apps/api/src/controllers/v0/crawl-status.ts)
- [apps/api/src/controllers/v1/concurrency-check.ts](apps/api/src/controllers/v1/concurrency-check.ts)
- [apps/api/src/controllers/v1/crawl-status-ws.ts](apps/api/src/controllers/v1/crawl-status-ws.ts)
- [apps/api/src/controllers/v1/crawl-status.ts](apps/api/src/controllers/v1/crawl-status.ts)
- [apps/api/src/controllers/v1/queue-status.ts](apps/api/src/controllers/v1/queue-status.ts)
- [apps/api/src/controllers/v2/concurrency-check.ts](apps/api/src/controllers/v2/concurrency-check.ts)
- [apps/api/src/controllers/v2/crawl-status.ts](apps/api/src/controllers/v2/crawl-status.ts)
- [apps/api/src/controllers/v2/queue-status.ts](apps/api/src/controllers/v2/queue-status.ts)
- [apps/api/src/harness.ts](apps/api/src/harness.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/lib/__tests__/job-priority.test.ts](apps/api/src/lib/__tests__/job-priority.test.ts)
- [apps/api/src/lib/concurrency-limit.ts](apps/api/src/lib/concurrency-limit.ts)
- [apps/api/src/lib/concurrency-redis.ts](apps/api/src/lib/concurrency-redis.ts)
- [apps/api/src/lib/job-metrics.ts](apps/api/src/lib/job-metrics.ts)
- [apps/api/src/lib/job-priority.ts](apps/api/src/lib/job-priority.ts)
- [apps/api/src/services/extract-worker.ts](apps/api/src/services/extract-worker.ts)
- [apps/api/src/services/queue-jobs.ts](apps/api/src/services/queue-jobs.ts)
- [apps/api/src/services/queue-service.ts](apps/api/src/services/queue-service.ts)
- [apps/api/src/services/queue-worker.ts](apps/api/src/services/queue-worker.ts)
- [apps/api/src/services/worker/crawl-logic.test.ts](apps/api/src/services/worker/crawl-logic.test.ts)
- [apps/api/src/services/worker/crawl-logic.ts](apps/api/src/services/worker/crawl-logic.ts)
- [apps/api/src/services/worker/nuq-prefetch-worker.ts](apps/api/src/services/worker/nuq-prefetch-worker.ts)
- [apps/api/src/services/worker/nuq-router.ts](apps/api/src/services/worker/nuq-router.ts)
- [apps/api/src/services/worker/nuq-worker.ts](apps/api/src/services/worker/nuq-worker.ts)
- [apps/api/src/services/worker/nuq.ts](apps/api/src/services/worker/nuq.ts)
- [apps/nuq-postgres/nuq.sql](apps/nuq-postgres/nuq.sql)

</details>



## Purpose and Scope

This document details Firecrawl's distributed queue and worker architecture, which manages asynchronous execution across specialized background worker processes. The system utilizes a dual-queue strategy: **BullMQ** (Redis-backed) for complex, multi-step workflows like Deep Research and LLM text generation, and **NuQ** (Novel Queue, backed by PostgreSQL and RabbitMQ) for high-throughput, concurrent web scraping tasks.

For related subsystems, see [3.4 Rate Limiting and Concurrency Control]() and [3.5 Billing and Credit Management]().

---

## Architecture Overview

The queue infrastructure separates high-throughput web scraping from analytical and AI workflows using dedicated backing stores and worker daemons.

### Diagram: Queue Routing and Submission Architecture
```mermaid
graph TB
    subgraph "API Layer"
        API["API Controller"]
        JobRoute["queue-jobs.ts<br/>_addScrapeJobToBullMQ"]
    end
    
    subgraph "Backend Router"
        Resolver["nuq-router.ts<br/>resolveJobBackend"]
        FDB["FDB Engine<br/>fdbEnqueueScrapeJobs"]
        PG["PostgreSQL Backend<br/>_addScrapeJobToBullMQPg"]
    end
    
    subgraph "Queue Storage"
        BullMQ["queue-service.ts<br/>BullMQ Queues (Redis)"]
        NuQPG[("nuq-postgres/nuq.sql<br/>nuq.queue_scrape")]
    end
    
    API --> JobRoute
    JobRoute --> Resolver
    Resolver -->|"fdb"| FDB
    Resolver -->|"postgres"| PG
    PG --> NuQPG
    API --> BullMQ
```
**Sources:** [apps/api/src/services/queue-jobs.ts:154-224](), [apps/api/src/services/queue-service.ts:1-110]()

| Component | Code Entity / File | Responsibility |
|-----------|--------------------|----------------|
| BullMQ Manager | `apps/api/src/services/queue-service.ts` | Initializes Redis connections and BullMQ queues |
| Job Router | `apps/api/src/services/queue-jobs.ts` | Handles job routing, concurrency queuing, and fallback |
| NuQ Core | `apps/api/src/services/worker/nuq.ts` | Implements PostgreSQL/RabbitMQ queue operations |
| Database Schema | `apps/nuq-postgres/nuq.sql` | Defines `nuq.queue_scrape` and backlog tables |

---

## BullMQ Queues

BullMQ is used for stateful, low-to-moderate throughput workloads that require reliable retries and job metadata persistence.

### Queue Definitions and Initialization

Redis connections are managed via `getRedisConnection()` in `apps/api/src/services/queue-service.ts`, configuring `maxRetriesPerRequest: null` to comply with BullMQ requirements.

| Queue Variable | Queue Name Key | Purpose | Retention Policy |
|----------------|----------------|---------|------------------|
| `deepResearchQueue` | `{deepResearchQueue}` | Multi-step web research operations | Completed: 25h, Failed: 25h [apps/api/src/services/queue-service.ts:58-76]() |
| `generateLlmsTxtQueue` | `{generateLlmsTxtQueue}` | LLMs.txt site documentation generation | Completed: 25h, Failed: 25h [apps/api/src/services/queue-service.ts:41-56]() |
| `billingQueue` | `{billingQueue}` | Team credit ledger updates | Completed: 1m, Failed: 1h [apps/api/src/services/queue-service.ts:78-93]() |
| `precrawlQueue` | `{precrawlQueue}` | Pre-indexing and crawl preparation | Completed: 24h, Failed: 24h [apps/api/src/services/queue-service.ts:95-109]() |

The Bull Board administrative dashboard is mounted in `apps/api/src/index.ts` using `ExpressAdapter` and `BullMQAdapter` [apps/api/src/index.ts:45-50]() at `/admin/${config.BULL_AUTH_KEY}/queues` [apps/api/src/index.ts:115-121]().

**Sources:** [apps/api/src/services/queue-service.ts:1-110](), [apps/api/src/index.ts:45-121]()

---

## NuQ Custom Queue System

NuQ is optimized for high-volume execution of single-URL and crawl-split scrape jobs. It isolates workload execution from the main API process.

### Diagram: NuQ Worker and Prefetch Topology
```mermaid
graph TB
    subgraph "Database Tier"
        QScrape[("nuq.queue_scrape")]
        QBacklog[("nuq.queue_scrape_backlog")]
    end
    
    subgraph "Prefetch and Routing"
        Prefetch["nuq-prefetch-worker.ts"]
        RMQ["RabbitMQ Exchange/Queue"]
    end
    
    subgraph "Execution Tier"
        Worker["nuq-worker.ts"]
        GroupClean["crawlGroup / finishCrawlSuper"]
    end
    
    QScrape --> Prefetch
    Prefetch --> RMQ
    RMQ --> Worker
    Worker --> GroupClean
    QBacklog -->|"Reconciliation"| QScrape
```
**Sources:** [apps/nuq-postgres/nuq.sql:48-113](), [apps/api/src/services/queue-worker.ts:188-198]()

### Database Schema and Optimization

The schema defined in `apps/nuq-postgres/nuq.sql` relies on specialized partial indexes to maintain performance under millions of rows:

- `nuq.queue_scrape`: Stores active, queued, completed, and failed job states [apps/nuq-postgres/nuq.sql:48-64]().
- `nuq.queue_scrape_backlog`: Holds concurrency-throttled jobs temporarily [apps/nuq-postgres/nuq.sql:103-113]().
- `nuq_queue_scrape_queued_optimal_2_idx`: Optimized partial index for fetching queued jobs by priority and creation date [apps/nuq-postgres/nuq.sql:73]().

**Sources:** [apps/nuq-postgres/nuq.sql:34-127]()

---

## Worker Processes and Job Lifecycles

### queue-worker (`queue-worker.ts`)

The `queue-worker.ts` process consumes jobs from the BullMQ queues and handles long-running operations.

- **Deep Research Processing**: `processDeepResearchJobInternal` manages execution of `performDeepResearch()`, continuously extending job locks via `job.extendLock()` to prevent lock expiration [apps/api/src/services/queue-worker.ts:50-118]().
- **LLM Generation Processing**: `processGenerateLlmsTxtJobInternal` invokes `performGenerateLlmsTxt()` and updates state via `updateGeneratedLlmsTxt()` [apps/api/src/services/queue-worker.ts:120-186]().

**Sources:** [apps/api/src/services/queue-worker.ts:1-229]()

### Concurrency Limits and Backlogs

When teams reach their concurrency caps, jobs are pushed to the concurrency queue rather than failing immediately.

- `_addScrapeJobToConcurrencyQueue`: Enqueues throttled scrape jobs with backlogged timeout constraints [apps/api/src/services/queue-jobs.ts:66-100]().
- `pushConcurrencyLimitedJob`: Records the backlogged job in Redis under `concurrency-limit-queue:{team_id}` with a Time-To-Live (TTL) [apps/api/src/lib/concurrency-limit.ts:108-116]().
- `getNextConcurrentJob`: Retrieves the next eligible job once an active slot frees up [apps/api/src/lib/concurrency-limit.ts:224-229]().

**Sources:** [apps/api/src/services/queue-jobs.ts:66-100](), [apps/api/src/lib/concurrency-limit.ts:108-229]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/auth-retry-after.routes.test.ts](apps/api/src/__tests__/routes/auth-retry-after.routes.test.ts)
- [apps/api/src/__tests__/routes/check-credits-middleware.test.ts](apps/api/src/__tests__/routes/check-credits-middleware.test.ts)
- [apps/api/src/__tests__/snips/v2/auth-denied.test.ts](apps/api/src/__tests__/snips/v2/auth-denied.test.ts)
- [apps/api/src/__tests__/snips/v2/keyless.test.ts](apps/api/src/__tests__/snips/v2/keyless.test.ts)
- [apps/api/src/__tests__/snips/v2/research.test.ts](apps/api/src/__tests__/snips/v2/research.test.ts)
- [apps/api/src/controllers/__tests__/auth.test.ts](apps/api/src/controllers/__tests__/auth.test.ts)
- [apps/api/src/controllers/auth.ts](apps/api/src/controllers/auth.ts)
- [apps/api/src/controllers/v2/__tests__/research-timeouts.test.ts](apps/api/src/controllers/v2/__tests__/research-timeouts.test.ts)
- [apps/api/src/controllers/v2/research-proxy.ts](apps/api/src/controllers/v2/research-proxy.ts)
- [apps/api/src/lib/__tests__/keyless-usage-log.test.ts](apps/api/src/lib/__tests__/keyless-usage-log.test.ts)
- [apps/api/src/lib/__tests__/spur.test.ts](apps/api/src/lib/__tests__/spur.test.ts)
- [apps/api/src/lib/auth-denied-log.ts](apps/api/src/lib/auth-denied-log.ts)
- [apps/api/src/lib/keyless-metrics.ts](apps/api/src/lib/keyless-metrics.ts)
- [apps/api/src/lib/keyless.conversion.test.ts](apps/api/src/lib/keyless.conversion.test.ts)
- [apps/api/src/lib/keyless.signup-prompt.test.ts](apps/api/src/lib/keyless.signup-prompt.test.ts)
- [apps/api/src/lib/keyless.ts](apps/api/src/lib/keyless.ts)
- [apps/api/src/lib/research-upstream.test.ts](apps/api/src/lib/research-upstream.test.ts)
- [apps/api/src/lib/research-upstream.ts](apps/api/src/lib/research-upstream.ts)
- [apps/api/src/lib/spur.ts](apps/api/src/lib/spur.ts)
- [apps/api/src/routes/shared.ts](apps/api/src/routes/shared.ts)
- [apps/api/src/routes/v1.ts](apps/api/src/routes/v1.ts)
- [apps/api/src/routes/v2.ts](apps/api/src/routes/v2.ts)
- [apps/api/src/services/billing/credit_billing.ts](apps/api/src/services/billing/credit_billing.ts)
- [apps/api/src/services/rate-limiter.ts](apps/api/src/services/rate-limiter.ts)
- [apps/api/src/services/spur-redis.ts](apps/api/src/services/spur-redis.ts)
- [apps/api/src/types.ts](apps/api/src/types.ts)

</details>



This page details the authentication flow, API key formats, AuthCreditUsageChunk (ACUC) structure, keyless free tier, rate limiting, and permission system in Firecrawl.

## Overview

The authentication and authorization system in Firecrawl validates inbound requests across the REST API, manages team identities, enforces credit balances and rate limits via **Autumn**, and handles specialized access modes such as OAuth tokens, preview tokens, and keyless free-tier usage [apps/api/src/controllers/auth.ts:1-53](), [apps/api/src/routes/shared.ts:36-160]().

Sources: [apps/api/src/controllers/auth.ts:1-53](), [apps/api/src/routes/shared.ts:36-160]()

## Authentication Flow

Requests to protected v1 and v2 routes pass through `authMiddleware`, which invokes `authenticateUser` to resolve credentials, evaluate team status, and attach the authorization context (`req.auth` and `req.acuc`) [apps/api/src/routes/shared.ts:10](), [apps/api/src/types.ts:168-189]().

Title: Firecrawl Authentication and Authorization Sequence
```mermaid
sequenceDiagram
    participant Client
    participant Express["Express Router<br/>(v1Router / v2Router)"]
    participant AuthMid["authMiddleware<br/>(apps/api/src/routes/shared.ts)"]
    participant AuthCtrl["authenticateUser<br/>(apps/api/src/controllers/auth.ts)"]
    participant GetACUC["getACUC<br/>(apps/api/src/controllers/auth.ts)"]
    participant Cache["Redis Cache<br/>(acuc_{purpose}_{key}_{mode})"]
    participant DB["Postgres RPC<br/>(auth_credit_usage_chunk)"]
    participant Autumn["Autumn Service<br/>(apps/api/src/services/autumn/autumn.service.ts)"]

    Client->>Express: "Authorization: Bearer fc-xyz..."
    Express->>AuthMid: "Execute authMiddleware"
    AuthMid->>AuthCtrl: "authenticateUser(req, mode)"
    
    AuthCtrl->>GetACUC: "getACUC(api_key, mode)"
    GetACUC->>Cache: "GET acuc_general_fc-xyz_scrape"
    
    alt Cache Miss
        GetACUC->>DB: "authCreditUsageChunk(db, key)"
        DB-->>GetACUC: "AuthCreditUsageChunkRow[]"
        GetACUC->>Cache: "SETEX (600s TTL)"
    end
    
    GetACUC-->>AuthCtrl: "AuthCreditUsageChunk"
    
    AuthCtrl->>Autumn: "checkCredits(team_id, value)"
    Autumn-->>AuthCtrl: "{ allowed: true/false, remaining: N }"
    
    alt Credit OK
        AuthCtrl-->>AuthMid: "AuthResponse (Success)"
        AuthMid-->>Express: "Next()"
    else Insufficient Credits
        AuthCtrl-->>Client: "HTTP 402 Payment Required"
    end
```

Sources: [apps/api/src/controllers/auth.ts:1-209](), [apps/api/src/routes/shared.ts:36-160](), [apps/api/src/services/autumn/autumn.service.ts:1-50]()

## API Key Formats and Token Resolution

Firecrawl normalizes and authenticates several credential types:
- **Standard API Keys**: Prefixed with `fc-` followed by a unique identifier or UUID [apps/api/src/controllers/auth.ts:102-105]().
- **OAuth Tokens**: Prefixed with `fco_`. These are resolved to the underlying API key via the `resolveOAuthToken` introspection service, caching results in Redis up to 5 minutes [apps/api/src/controllers/auth.ts:177-197]().
- **MCP Delegated Credentials**: Prefixed with `fcmcp_` and verified via `verifyMcpDelegatedCredential` using HMAC signatures [apps/api/src/controllers/auth.ts:48-48]().
- **Preview Tokens**: Mapped to a mock ACUC for playground or unauthenticated preview environments [apps/api/src/controllers/auth.ts:147-159]().

Sources: [apps/api/src/controllers/auth.ts:48-48](), [apps/api/src/controllers/auth.ts:102-105](), [apps/api/src/controllers/auth.ts:147-197]()

## Keyless Free Tier

For selected endpoints (e.g., `/scrape`, `/search`), Firecrawl provides a keyless tier for official SDKs, CLI, and MCP servers without an explicit API key [apps/api/src/lib/keyless.ts:23-28]().

- **Eligibility**: Gated per-IP using IPv4 addresses (`isKeylessIpEligible`) and filtered against suspicious reputation via Spur (`isKeylessIpSuspicious`) [apps/api/src/controllers/auth.ts:27-27](), [apps/api/src/lib/keyless.ts:137-139]().
- **Quotas**: Enforced via daily request counts (`keyless_requests:*`) and daily credit limits (`keyless_credits:*`) stored in Redis [apps/api/src/lib/keyless.ts:141-152]().
- **Team Simulation**: Keyless requests execute under a synthetic team ID prefix `preview_keyless_<ip>`, mapping to a deterministic UUID via `keylessTeamUuid` [apps/api/src/lib/keyless.ts:97-125]().

Sources: [apps/api/src/controllers/auth.ts:27-27](), [apps/api/src/lib/keyless.ts:23-152]()

## AuthCreditUsageChunk (ACUC) Structure and Caching

The `AuthCreditUsageChunk` (ACUC) structure carries tenant metadata, permissions, limits, and feature flags [apps/api/src/controllers/auth.ts:35-41]().

Title: ACUC Code Entity Mapping
```mermaid
classDiagram
    class AuthCreditUsageChunk {
        +string team_id
        +number api_key_id
        +string org_id
        +TeamFlags flags
        +boolean is_banned
        +boolean is_extract
        +AgentSponsor _agentSponsor
    }
    class TeamFlags {
        +boolean bypassCreditChecks
        +string scrapeZDR
        +string searchZDR
        +boolean ipWhitelist
    }
    AuthCreditUsageChunk *-- TeamFlags
```

- **Caching**: ACUC chunks are cached in Redis under `acuc_${credentialPurpose}_${api_key}_${mode}` with a 600-second TTL, protected against concurrent stampedes using Redlock (`redlock.using`) [apps/api/src/controllers/auth.ts:56-145]().
- **Fail-Open Policy**: If Autumn is unreachable when resolving team limits (`readTeamLimits`), the system falls back to `FAIL_OPEN_LIMITS` (concurrency limit 200, rate limit multiplier 2500) with a shortened 60-second TTL [apps/api/src/controllers/auth.ts:59-83]().

Sources: [apps/api/src/controllers/auth.ts:35-145](), [apps/api/src/types.ts:8-8]()

## Permission System and Restrictions

Before granting access, the middleware layers enforce granular security constraints:
- **IP Restrictions**: `checkIpRestriction` validates inbound client IPs against team allowlists [apps/api/src/controllers/auth.ts:29-29]().
- **Key-Endpoint Restrictions**: `checkKeyEndpointRestriction` ensures API keys are authorized for specific paths [apps/api/src/controllers/auth.ts:30-30]().
- **Agent Sponsorship**: AI-agent provisioned keys check sponsor status (`getAgentSponsorStatus`). Unverified agent keys enforce a strict 50-credit limit and force index-only operation [apps/api/src/routes/shared.ts:65-124]().

Sources: [apps/api/src/controllers/auth.ts:29-30](), [apps/api/src/routes/shared.ts:65-124]()

## Rate Limiting and Credit Checks

Rate limits are enforced per minute via `rate-limiter-flexible` and Redis [apps/api/src/services/rate-limiter.ts:1-17]().

| Mode | Base Limit (RPM) | Scalable |
| :--- | :--- | :--- |
| `scrape` | 10 | Yes (Multiplier) |
| `crawl` | 2 | Yes (Multiplier) |
| `search` | 10 | Yes (Multiplier) |
| `extract` | 2 | Yes (Multiplier) |
| `crawlStatus` | 500 | Yes (Multiplier) |

- **Autumn Rate Limit Multipliers**: Authenticated teams calculate effective limits via `getAutumnRateLimiter(mode, multiplier, flags)`, scaling base rates by the team's Autumn plan multiplier [apps/api/src/services/rate-limiter.ts:112-132]().
- **Credit Validation**: `checkCreditsMiddleware` queries `autumnService.checkCredits` to ensure balance availability before job submission, clamping job limits downwards if remaining credits are insufficient [apps/api/src/routes/shared.ts:46-168](), [apps/api/src/__tests__/routes/check-credits-middleware.test.ts:102-192]().

Sources: [apps/api/src/services/rate-limiter.ts:1-132](), [apps/api/src/routes/shared.ts:46-168](), [apps/api/src/__tests__/routes/check-credits-middleware.test.ts:102-192]()

---

# Page: Rate Limiting and Concurrency Control

# Rate Limiting and Concurrency Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/nuq-fdb/router.test.ts](apps/api/src/__tests__/nuq-fdb/router.test.ts)
- [apps/api/src/__tests__/routes/check-credits-middleware.test.ts](apps/api/src/__tests__/routes/check-credits-middleware.test.ts)
- [apps/api/src/__tests__/snips/v2/auth-denied.test.ts](apps/api/src/__tests__/snips/v2/auth-denied.test.ts)
- [apps/api/src/controllers/auth.ts](apps/api/src/controllers/auth.ts)
- [apps/api/src/controllers/v1/concurrency-check.ts](apps/api/src/controllers/v1/concurrency-check.ts)
- [apps/api/src/controllers/v1/queue-status.ts](apps/api/src/controllers/v1/queue-status.ts)
- [apps/api/src/controllers/v2/concurrency-check.ts](apps/api/src/controllers/v2/concurrency-check.ts)
- [apps/api/src/controllers/v2/queue-status.ts](apps/api/src/controllers/v2/queue-status.ts)
- [apps/api/src/lib/__tests__/job-priority.test.ts](apps/api/src/lib/__tests__/job-priority.test.ts)
- [apps/api/src/lib/auth-denied-log.ts](apps/api/src/lib/auth-denied-log.ts)
- [apps/api/src/lib/concurrency-redis.ts](apps/api/src/lib/concurrency-redis.ts)
- [apps/api/src/lib/job-priority.ts](apps/api/src/lib/job-priority.ts)
- [apps/api/src/routes/shared.ts](apps/api/src/routes/shared.ts)
- [apps/api/src/routes/v1.ts](apps/api/src/routes/v1.ts)
- [apps/api/src/routes/v2.ts](apps/api/src/routes/v2.ts)
- [apps/api/src/services/billing/credit_billing.ts](apps/api/src/services/billing/credit_billing.ts)
- [apps/api/src/services/rate-limiter.ts](apps/api/src/services/rate-limiter.ts)
- [apps/api/src/services/worker/nuq-router.ts](apps/api/src/services/worker/nuq-router.ts)
- [apps/api/src/types.ts](apps/api/src/types.ts)

</details>



This document explains Firecrawl's rate limiting modes, team-level concurrency limits, and job priority calculation algorithms. These subsystems prevent resource exhaustion across distributed workers and ensure fair usage quotas across customer tiers.

For billing and credit-based limits, see [3.5 Billing and Credit Management](). For authentication and token verification details, see [3.3 Authentication and Authorization]().

---

## Overview

Firecrawl employs two primary mechanisms to protect cluster resources and guarantee service levels:
1. **Rate Limiting**: Enforces request-frequency thresholds (requests per minute) mapped to individual endpoints via `RateLimiterMode` and backed by Redis [apps/api/src/services/rate-limiter.ts:1-132]().
2. **Concurrency Control**: Restricts the number of simultaneous active operations (such as active scrapes or browser sessions) a team can execute, using Redis sorted sets and priority-based queue evaluation [apps/api/src/lib/job-priority.ts:1-76]().

---

## Rate Limiting Architecture

### Rate Limiter Modes and Base Limits

The system defines discrete operational modes via the `RateLimiterMode` enum [apps/api/src/types.ts:143-166](). Each mode maps to a base per-minute rate limit in `BASE_RATE_LIMITS` or a fallback entry in `fallbackRateLimits` [apps/api/src/services/rate-limiter.ts:21-70](). 

Authenticated teams fetch dynamic limits via `getAutumnRateLimiter`, which scales the base rate by the team's Autumn subscription multiplier (`base × multiplier`) [apps/api/src/services/rate-limiter.ts:112-132]().

```mermaid
graph TB
    subgraph "RateLimiterModes [apps/api/src/types.ts]"
        ModeCrawl["RateLimiterMode.Crawl"]
        ModeScrape["RateLimiterMode.Scrape"]
        ModeSearch["RateLimiterMode.Search"]
        ModeMap["RateLimiterMode.Map"]
        ModeExtract["RateLimiterMode.Extract"]
    end

    subgraph "Rate Limiter Service [apps/api/src/services/rate-limiter.ts]"
        BaseLimits["BASE_RATE_LIMITS"]
        Fallbacks["fallbackRateLimits"]
        Builder["getAutumnRateLimiter()"]
    end

    subgraph "Storage Layer"
        RedisClient["redisRateLimitClient"]
    end

    ModeCrawl --> BaseLimits
    ModeScrape --> BaseLimits
    ModeSearch --> BaseLimits
    BaseLimits --> Builder
    Fallbacks --> Builder
    Builder --> RedisClient
```

**Sources:** [apps/api/src/types.ts:143-166](), [apps/api/src/services/rate-limiter.ts:21-132]()

### Rate Limiter Implementation

Rate limiting uses the `rate-limiter-flexible` library coupled with a dedicated Redis connection pool (`redisRateLimitClient`) [apps/api/src/services/rate-limiter.ts:1-17]().

* **Fallback Limits**: Unauthenticated preview tokens or misconfigured plans fall back to static limits defined in `fallbackRateLimits` (e.g., `scrape: 100`, `crawl: 15`) [apps/api/src/services/rate-limiter.ts:21-45]().
* **Overrides**: Organization-level flags can provide custom rate limit overrides bypassing both base scales and Autumn multipliers [apps/api/src/services/rate-limiter.ts:91-120]().

**Sources:** [apps/api/src/services/rate-limiter.ts:1-132]()

---

## Team-Level Concurrency and Job Priority

### Concurrency Tracking and Queue Status

Concurrency limits govern how many jobs can be processed simultaneously for a given team. The `queueStatusController` inspects active and queued workloads across Redis and FoundationDB (`nuq-router`) to expose real-time concurrency metrics [apps/api/src/controllers/v2/queue-status.ts:30-87]().

```mermaid
graph TD
    subgraph "Queue Status Controller [apps/api/src/controllers/v2/queue-status.ts]"
        Clean["cleanOldConcurrencyLimitEntries()"]
        GetActive["getConcurrencyLimitActiveJobsCount()"]
        GetWaiting["getConcurrencyQueueJobsCount()"]
        CheckFDB["isFdbTeam() / nuqFdbHealthCheck()"]
    end

    subgraph "Response Generation"
        CalcJobs["jobsInQueue = active + waiting"]
        MaxLimit["maxConcurrency = req.acuc.concurrency_limit"]
    end

    Clean --> GetActive
    GetActive --> GetWaiting
    GetWaiting --> CheckFDB
    CheckFDB --> CalcJobs
    CalcJobs --> MaxLimit
```

**Sources:** [apps/api/src/controllers/v2/queue-status.ts:30-87](), [apps/api/src/services/worker/nuq-router.ts:89-104]()

### Job Priority Calculation

When teams exceed their active capacity, incoming jobs are ordered using `getJobPriority` [apps/api/src/lib/job-priority.ts:34-76](). Priority is dynamically evaluated based on the team's current queue length and their subscription plan tier.

The plan tier is inferred from the team's Autumn rate-limit multiplier using `inferPlanPriorityFromMultiplier` [apps/api/src/services/rate-limiter.ts:177-186]().

```mermaid
graph TD
    Start["getJobPriority() [apps/api/src/lib/job-priority.ts]"] --> CheckSet["redisEvictConnection.scard(setKey)"]
    CheckSet --> ResolveMult["getACUCTeam() -> rate_limit_multiplier"]
    ResolveMult --> InferPlan["inferPlanPriorityFromMultiplier() [apps/api/src/services/rate-limiter.ts]"]
    InferPlan --> TierLookup["PLAN_PRIORITY_TIERS (bucketLimit, planModifier)"]
    TierLookup --> Evaluate{"setLength <= bucketLimit?"}
    Evaluate -->|Yes| ReturnBase["Return basePriority (10)"]
    Evaluate -->|No| Calculate["Math.ceil(basePriority + (setLength - bucketLimit) * planModifier)"]
```

**Sources:** [apps/api/src/lib/job-priority.ts:34-76](), [apps/api/src/services/rate-limiter.ts:143-186]()

---

Plans dictate strict limits through predefined tier structures (`PLAN_PRIORITY_TIERS`):
* **Free**: Min Multiplier `1`, Bucket Limit `25`, Plan Modifier `0.5` [apps/api/src/services/rate-limiter.ts:159]()
* **Hobby**: Min Multiplier `10`, Bucket Limit `100`, Plan Modifier `0.3` [apps/api/src/services/rate-limiter.ts:160-165]()
* **Standard**: Min Multiplier `50`, Bucket Limit `200`, Plan Modifier `0.2` [apps/api/src/services/rate-limiter.ts:166]()
* **Growth**: Min Multiplier `500`, Bucket Limit `400`, Plan Modifier `0.1` [apps/api/src/services/rate-limiter.ts:167]()
* **Scale**: Min Multiplier `1000`, Bucket Limit `400`, Plan Modifier `0.1` [apps/api/src/services/rate-limiter.ts:168]()
* **Enterprise**: Min Multiplier `2500`, Bucket Limit `1000`, Plan Modifier `0.05` [apps/api/src/services/rate-limiter.ts:169]()

**Sources:** [apps/api/src/services/rate-limiter.ts:143-186]()

---

## Route-Level Enforcement

API routes enforce limits through explicit Express middleware before executing controller handlers. For instance, in v1 routes (`[apps/api/src/routes/v1.ts:50-93]()`), requests pass through:
1. `authMiddleware`: Resolves token/API key, validates rate limits via `RateLimiterMode`, and attaches the `AuthCreditUsageChunk` (ACUC).
2. `checkCreditsMiddleware`: Verifies credit availability via Autumn, adjusting limits or rejecting with `402 Payment Required` if quotas or per-key limits are exhausted [apps/api/src/routes/shared.ts:46-172]().

**Sources:** [apps/api/src/routes/v1.ts:50-93](), [apps/api/src/routes/shared.ts:46-172]()

---

# Page: Billing and Credit Management

# Billing and Credit Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [apps/api/src/__tests__/snips/v1/billing.test.ts](apps/api/src/__tests__/snips/v1/billing.test.ts)
- [apps/api/src/__tests__/snips/v2/batch-scrape-exchange.test.ts](apps/api/src/__tests__/snips/v2/batch-scrape-exchange.test.ts)
- [apps/api/src/__tests__/snips/v2/billing.test.ts](apps/api/src/__tests__/snips/v2/billing.test.ts)
- [apps/api/src/__tests__/snips/v2/exchange-routing.test.ts](apps/api/src/__tests__/snips/v2/exchange-routing.test.ts)
- [apps/api/src/__tests__/snips/v2/lib.ts](apps/api/src/__tests__/snips/v2/lib.ts)
- [apps/api/src/config.ts](apps/api/src/config.ts)
- [apps/api/src/controllers/v0/admin/autumn-health.ts](apps/api/src/controllers/v0/admin/autumn-health.ts)
- [apps/api/src/controllers/v1/credit-usage-historical.ts](apps/api/src/controllers/v1/credit-usage-historical.ts)
- [apps/api/src/controllers/v1/credit-usage.ts](apps/api/src/controllers/v1/credit-usage.ts)
- [apps/api/src/controllers/v1/token-usage-historical.ts](apps/api/src/controllers/v1/token-usage-historical.ts)
- [apps/api/src/controllers/v1/token-usage.ts](apps/api/src/controllers/v1/token-usage.ts)
- [apps/api/src/controllers/v2/credit-usage-historical.ts](apps/api/src/controllers/v2/credit-usage-historical.ts)
- [apps/api/src/controllers/v2/credit-usage.ts](apps/api/src/controllers/v2/credit-usage.ts)
- [apps/api/src/controllers/v2/token-usage-historical.ts](apps/api/src/controllers/v2/token-usage-historical.ts)
- [apps/api/src/controllers/v2/token-usage.ts](apps/api/src/controllers/v2/token-usage.ts)
- [apps/api/src/lib/__tests__/rollout.test.ts](apps/api/src/lib/__tests__/rollout.test.ts)
- [apps/api/src/lib/exchange-request.ts](apps/api/src/lib/exchange-request.ts)
- [apps/api/src/lib/exchange.test.ts](apps/api/src/lib/exchange.test.ts)
- [apps/api/src/lib/exchange.ts](apps/api/src/lib/exchange.ts)
- [apps/api/src/lib/rollout.ts](apps/api/src/lib/rollout.ts)
- [apps/api/src/lib/scrape-billing.test.ts](apps/api/src/lib/scrape-billing.test.ts)
- [apps/api/src/lib/scrape-billing.ts](apps/api/src/lib/scrape-billing.ts)
- [apps/api/src/lib/scrape-interact/langsmith.test.ts](apps/api/src/lib/scrape-interact/langsmith.test.ts)
- [apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts](apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/exchange.ts](apps/api/src/scraper/scrapeURL/engines/exchange.ts)
- [apps/api/src/services/autumn/__tests__/autumn.service.test.ts](apps/api/src/services/autumn/__tests__/autumn.service.test.ts)
- [apps/api/src/services/autumn/__tests__/firebill.test.ts](apps/api/src/services/autumn/__tests__/firebill.test.ts)
- [apps/api/src/services/autumn/__tests__/usage.test.ts](apps/api/src/services/autumn/__tests__/usage.test.ts)
- [apps/api/src/services/autumn/autumn.service.ts](apps/api/src/services/autumn/autumn.service.ts)
- [apps/api/src/services/autumn/firebill.ts](apps/api/src/services/autumn/firebill.ts)
- [apps/api/src/services/autumn/metrics.ts](apps/api/src/services/autumn/metrics.ts)
- [apps/api/src/services/autumn/types.ts](apps/api/src/services/autumn/types.ts)
- [apps/api/src/services/autumn/usage.ts](apps/api/src/services/autumn/usage.ts)
- [apps/api/src/services/billing/__tests__/batch_billing.test.ts](apps/api/src/services/billing/__tests__/batch_billing.test.ts)
- [apps/api/src/services/billing/__tests__/credit_billing.test.ts](apps/api/src/services/billing/__tests__/credit_billing.test.ts)
- [apps/api/src/services/billing/batch_billing.ts](apps/api/src/services/billing/batch_billing.ts)
- [apps/api/src/services/monitoring/runner.reservation.test.ts](apps/api/src/services/monitoring/runner.reservation.test.ts)
- [apps/api/vitest.config.ts](apps/api/vitest.config.ts)

</details>



This page documents Firecrawl's billing, credit tracking, request-scoped reservation, batch persistence, and third-party integration infrastructure (Autumn and Firebill). It covers how credit costs are calculated per scrape/crawl operation, how request-level quotas are verified, how operations are queued in Redis, and how final ledger updates are committed via PostgreSQL RPCs.

---

## Credit System Overview

Firecrawl implements a dual-phase billing architecture to balance low-latency API response times with durable financial tracking:

1.  **Request-Scoped Tracking & Verification**: Synchronous checks are performed against the `AutumnService` (and optionally routed through `firebill`) to enforce credit limits and reservations before execution [apps/api/src/services/autumn/autumn.service.ts:122-192](), [apps/api/src/services/autumn/firebill.ts:20-24]().
2.  **Asynchronous Batch Persistence**: Individual credit operations are queued in a Redis list and processed periodically in batches by `processBillingBatch` to commit charges to PostgreSQL via database RPCs [apps/api/src/services/billing/batch_billing.ts:80-138]().

**Core Component Map:**

| Component | Role / Purpose | File Location |
| :--- | :--- | :--- |
| `AutumnService` | Wraps Autumn API for customer provisioning, balance checks, and credit tracking | [apps/api/src/services/autumn/autumn.service.ts:122-192]() |
| `firebill` | Gateway routing layer for partner-provisioned accounts and robust hold/track flows | [apps/api/src/services/autumn/firebill.ts:14-24]() |
| `calculateCreditsToBeBilled` | Computes dynamic credit costs including format surcharges, lockdown, and threat scans | [apps/api/src/lib/scrape-billing.ts:90-154]() |
| `processBillingBatch` | Background task that pulls from the Redis `billing_batch` queue and flushes to PostgreSQL | [apps/api/src/services/billing/batch_billing.ts:80-138]() |

Sources: [apps/api/src/services/autumn/autumn.service.ts:122-192](), [apps/api/src/services/autumn/firebill.ts:14-24](), [apps/api/src/lib/scrape-billing.ts:90-154](), [apps/api/src/services/billing/batch_billing.ts:80-138]()

---

## Dynamic Credit Calculation (`calculateCreditsToBeBilled`)

Credit consumption for scrapes and extractions is dynamically calculated based on the request options, transformers used, engine overhead, and security scans.

### Calculation Rules and Surcharges
*   **Base Cost**: Standard successful scrapes cost `1` credit (or the cost dictated by an Exchange provider) [apps/api/src/lib/scrape-billing.ts:158-162]().
*   **Lockdown**: Adds `+4` credits when `options.lockdown` is enabled [apps/api/src/lib/scrape-billing.ts:164-166]().
*   **JSON & Query Formats**: Formats such as `json`, `query`, or `changeTracking` add a surcharge (e.g., `+4` or `+5` credits) [apps/api/src/lib/scrape-billing.ts:168-175]().
*   **X/Twitter Scrapes**: Posts processed via the `x-twitter` postprocessor incur a fixed cost of `30` credits [apps/api/src/lib/scrape-billing.test.ts:69-92]().
*   **Threat Protection Scans**: Google Web Risk or threat inspection decisions bill `+2` credits per unique scanned canonical URL when the provider is consulted [apps/api/src/lib/scrape-billing.ts:25-63]().
*   **Failures**: Failed scrapes generally consume `0` credits, with exceptions such as `FIRE-1` agent model usage costs or security guard interventions (e.g., prompt injection detection billing `5` credits) [apps/api/src/lib/scrape-billing.ts:125-154]().

```mermaid
graph TB
    subgraph "Calculation_Engine [apps/api/src/lib/scrape-billing.ts]"
        Start["calculateCreditsToBeBilled()"]
        CheckSuccess{"Is Document Null?"}
        BaseCost["Base Cost / Exchange Credits"]
        Surcharges["Add Surcharges: lockdown (+4), json (+4), x-twitter (+29), threat scans (+2)"]
        FailCost["Calculate Failure/Guard Costs"]
    end

    Start --> CheckSuccess
    CheckSuccess -- "Yes" --> FailCost
    CheckSuccess -- "No" --> BaseCost
    BaseCost --> Surcharges
```

Sources: [apps/api/src/lib/scrape-billing.ts:35-176](), [apps/api/src/lib/scrape-billing.test.ts:1-92]()

---

## Autumn Integration and Firebill Routing

Firecrawl utilizes the Autumn platform for customer subscriptions and balance tracking, complemented by `firebill` for robust gateway routing.

### AutumnService and Feature ID Mapping
`AutumnService` manages customer/entity binding using in-memory bounded caches (`BoundedMap` and `BoundedSet` with FIFO eviction to cap memory usage) [apps/api/src/services/autumn/autumn.service.ts:88-132](). 

Endpoints map to specific Autumn feature identifiers via `featureIdForBillingEndpoint()` [apps/api/src/services/autumn/autumn.service.ts:64-66]():
*   **Search Operations**: Bill against `SEARCH_CREDITS_FEATURE_ID` (`SEARCH_CREDITS`) [apps/api/src/services/autumn/autumn.service.ts:39-65]().
*   **Standard Scrapes, Crawls, Maps, Extractions**: Bill against `CREDITS_FEATURE_ID` (`CREDITS`) [apps/api/src/services/autumn/autumn.service.ts:38-65]().

### Firebill Routing Layer
Partner-provisioned accounts logged in `partner_provisioned_accounts` are dynamically routed through `firebill` functions (`firebillLock`, `firebillTrack`, `firebillCheck`, `firebillFinalize`) [apps/api/src/services/autumn/autumn.service.ts:10-16](), [apps/api/src/services/autumn/autumn.service.ts:157-174](). This handles broker distribution and tolerance for upstream billing broker timeouts (`FIREBILL_TIMEOUT_MS = 5000`) [apps/api/src/services/autumn/firebill.ts:40-42]().

```mermaid
graph TB
    subgraph "Autumn_System [apps/api/src/services/autumn/autumn.service.ts]"
        AutumnService["AutumnService"]
        FeatureMap["featureIdForBillingEndpoint()"]
        GatewayCheck["isGatewayProvisioned()"]
    end

    subgraph "Firebill_Router [apps/api/src/services/autumn/firebill.ts]"
        FirebillLock["firebillLock()"]
        FirebillTrack["firebillTrack()"]
    end

    AutumnService --> GatewayCheck
    GatewayCheck -- "Partner Account" --> FirebillLock
    GatewayCheck -- "Standard Account" --> FeatureMap
    FirebillLock --> FirebillTrack
```

Sources: [apps/api/src/services/autumn/autumn.service.ts:37-66](), [apps/api/src/services/autumn/autumn.service.ts:122-192](), [apps/api/src/services/autumn/firebill.ts:14-55]()

---

## Batch Billing and Persistence Queue

To prevent synchronous database locking during heavy scraping traffic, individual credit consumption records are pushed to a Redis queue and flushed in batches.

### The Batch Processing Lifecycle
1.  **Queueing**: When a request completes, a `BillingOperation` object containing team ID, org ID, credit cost, and metadata is pushed to the Redis list `billing_batch` [apps/api/src/services/billing/batch_billing.ts:80-108]().
2.  **Lock Acquisition**: Background workers attempt to acquire `billing_batch_lock` in Redis using `SET NX PX` with a 30-second timeout (`LOCK_TIMEOUT = 30000`) [apps/api/src/services/billing/batch_billing.ts:122-131]().
3.  **Batch Retrieval & Grouping**: Up to 5,000 operations (`BATCH_SIZE = 5000`) are popped and grouped by team ID, API key ID, and extraction status [apps/api/src/services/billing/batch_billing.ts:83-119]().
4.  **Database Commit**: Grouped credits are committed to PostgreSQL via the `billTeam7` RPC [apps/api/src/services/billing/batch_billing.ts:3]().
5.  **Refund Handling**: If the database commit fails for operations that tracked credits inline in Autumn, `autumnService.refundCredits` is invoked to reimburse the customer [apps/api/src/services/billing/batch_billing.ts:148-191]().
6.  **Exchange Outcome Confirmation**: Associated Exchange ledger events are confirmed concurrently via `reportExchangeBilling` [apps/api/src/services/billing/batch_billing.ts:50-78]().

```mermaid
graph LR
    subgraph "Redis_Store [apps/api/src/services/billing/batch_billing.ts]"
        RedisList["Redis List: billing_batch"]
        RedisLock["Lock: billing_batch_lock"]
    end

    subgraph "Worker_Process [processBillingBatch]"
        AcquireLock["acquireLock()"]
        PopOps["Batch Pop (5000 ops)"]
        GroupOps["Group by Team / API Key"]
        RpcCall["PostgreSQL RPC: bill_team_7()"]
        Refund["autumnService.refundCredits() on failure"]
    end

    RedisList --> PopOps
    RedisLock --> AcquireLock
    AcquireLock --> PopOps
    PopOps --> GroupOps
    GroupOps --> RpcCall
    RpcCall -- "Error" --> Refund
```

Sources: [apps/api/src/services/billing/batch_billing.ts:25-195](), [apps/api/src/db/rpc.ts:78-89]()

---

## Notifications

The notification subsystem delivers alerts regarding billing, quotas, and account status via email and webhook channels [apps/api/src/services/notification/email_notification.ts:1-74]().

**Supported Billing Notification Events:**
*   `RATE_LIMIT_REACHED`: Dispatched when a team exceeds configured API rate limits [apps/api/src/services/notification/email_notification.ts:25-28]().
*   `CONCURRENCY_LIMIT_REACHED`: Triggered when concurrent jobs are throttled by plan constraints [apps/api/src/services/notification/email_notification.ts:47-56]().
*   `AUTO_RECHARGE_SUCCESS` / `AUTO_RECHARGE_FAILED`: Alerts reporting the outcome of automated balance recharges [apps/api/src/services/notification/email_notification.ts:29-42]().

Sources: [apps/api/src/services/notification/email_notification.ts:24-74](), [apps/api/src/services/notification/notification_string.ts:1-19]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/openapi.json](apps/api/openapi.json)
- [apps/api/src/controllers/v1/extract.ts](apps/api/src/controllers/v1/extract.ts)
- [apps/api/src/controllers/v1/map.ts](apps/api/src/controllers/v1/map.ts)
- [apps/api/src/controllers/v1/types.ts](apps/api/src/controllers/v1/types.ts)
- [apps/api/src/controllers/v2/agent.ts](apps/api/src/controllers/v2/agent.ts)
- [apps/api/src/controllers/v2/extract.ts](apps/api/src/controllers/v2/extract.ts)
- [apps/api/src/controllers/v2/map.ts](apps/api/src/controllers/v2/map.ts)
- [apps/api/src/controllers/v2/types.ts](apps/api/src/controllers/v2/types.ts)
- [apps/api/src/lib/request-credits-store.test.ts](apps/api/src/lib/request-credits-store.test.ts)
- [apps/api/src/lib/request-credits-store.ts](apps/api/src/lib/request-credits-store.ts)
- [apps/api/v1-openapi.json](apps/api/v1-openapi.json)
- [apps/js-sdk/firecrawl/src/index.ts](apps/js-sdk/firecrawl/src/index.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/agent.ts](apps/js-sdk/firecrawl/src/v2/methods/agent.ts)
- [apps/python-sdk/firecrawl/v2/methods/agent.py](apps/python-sdk/firecrawl/v2/methods/agent.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/agent.py](apps/python-sdk/firecrawl/v2/methods/aio/agent.py)

</details>



This document provides a comprehensive reference for the Firecrawl API, covering all available endpoints, request/response formats, data schemas, and versioning strategy. For detailed implementation of specific features, see the child pages for [API Versioning Strategy](#4.1), [Scrape Endpoints](#4.2), [Crawl Endpoints](#4.3), [Map Endpoints](#4.4), [Extract and Agent Endpoints](#4.5), [Search Endpoints](#4.6), [Browser Session Endpoints](#4.7), [Request and Response Schemas](#4.8), and [Job Status and Monitoring](#4.9).

---

## API Versioning Strategy

Firecrawl maintains multiple API versions (`v0`, `v1`, `v2`) with distinct capabilities and backward compatibility guarantees. All versions are served from the Express server routing layer.

### Version Comparison

| Feature | v0 | v1 | v2 |
|---------|-----|-----|-----|
| **Status** | Feature-frozen | Feature-frozen | Active development |
| **Formats** | String-based | String-based | Object-based with options |
| **Endpoints** | scrape, crawl, search | scrape, crawl, search, map, extract | scrape, crawl, search, map, extract, agent, batch_scrape, browser, research |
| **Actions** | Not supported | Supported | Enhanced support |
| **WebSocket** | No | Yes (`/v1/crawl/:id/ws`) | Yes (`/v2/crawl/:id/ws`) |
| **Schema Validation** | Basic | Enhanced | Strict with `strictWithMessage` (`apps/api/src/controllers/v2/types.ts:95-107` |

For details, see [API Versioning Strategy](#4.1).

### API Version Routing

```mermaid
graph TB
    Client["HTTP Client"]
    Express["Express Server<br/>apps/api/src/index.ts"]
    AuthMW["authMiddleware<br/>apps/api/src/controllers/auth.ts"]
    
    V1Router["v1Router<br/>apps/api/src/routes/v1.ts"]
    V2Router["v2Router<br/>apps/api/src/routes/v2.ts"]
    
    V1Scrape["scrapeController<br/>apps/api/src/controllers/v1/scrape.ts"]
    V1Map["mapController<br/>apps/api/src/controllers/v1/map.ts"]
    V2Agent["agentController<br/>apps/api/src/controllers/v2/agent.ts"]
    V2Extract["extractController<br/>apps/api/src/controllers/v2/extract.ts"]
    
    Client --> Express
    Express --> AuthMW
    AuthMW --> V1Router
    AuthMW --> V2Router
    
    V1Router --> V1Scrape
    V1Router --> V1Map
    V2Router --> V2Agent
    V2Router --> V2Extract
```

Sources: [apps/api/src/routes/v1.ts:50-93](), [apps/api/src/routes/v2.ts:180-200](), [apps/api/src/controllers/v2/agent.ts:26-29]()

---

## Common Request Patterns

All API requests follow common authentication, validation, and threat protection patterns enforced by middleware and controller logic.

### Authentication and Credit Flow

The system uses an **Auth Credit Usage Chunk (ACUC)** to track user permissions and limits in real-time. The `authMiddleware` utilizes `getACUC` to retrieve team data and rate limiters.

```mermaid
sequenceDiagram
    participant Client
    participant authMiddleware as authMiddleware<br/>apps/api/src/routes/shared.ts
    participant getACUC as getACUC<br/>apps/api/src/controllers/auth.ts
    participant Redis as Redis Cache
    participant DB as DB Read Replica
    
    Client->>authMiddleware: Request with Bearer Token
    authMiddleware->>getACUC: getACUC(api_key, mode)
    getACUC->>Redis: getValue(cacheKeyACUC)
    
    alt Cache Hit
        Redis-->>getACUC: JSON.parse(cachedACUC)
    else Cache Miss
        getACUC->>DB: authCreditUsageChunk(db, api_key)
        DB-->>getACUC: AuthCreditUsageChunkRow[]
        getACUC->>Redis: setValue(cacheKeyACUC, ..., 600)
    end
    
    getACUC-->>authMiddleware: AuthCreditUsageChunk
    authMiddleware->>authMiddleware: getAutumnRateLimiter(mode, multiplier)
    
    alt Valid Auth & Credits
        authMiddleware-->>Client: Proceed to Controller
    else Invalid / No Credits
        authMiddleware-->>Client: 401 Unauthorized / 402 Payment Required
    end
```

Sources: [apps/api/src/controllers/auth.ts:132-183](), [apps/api/src/services/rate-limiter.ts:81-95](), [apps/api/src/routes/shared.ts:1-50]()

### Schema Validation with Zod

All request bodies are validated using Zod schemas. The v2 API uses `strictWithMessage` to ensure no unrecognized keys are passed (`[apps/api/src/controllers/v2/types.ts:95-107]()`), providing explicit error messages during body parsing.

Sources: [apps/api/src/controllers/v2/types.ts:86-107]()

---

## URL Validation

All endpoints that accept URLs use consistent validation logic with protocol enforcement, reachability checks, and blocklist filtering.

### URL Schema Definition

The `URL` schema in v2 (`[apps/api/src/controllers/v2/types.ts:43-92]()`) and `url` schema in v1 (`[apps/api/src/controllers/v1/types.ts:48-97]()`) enforce:
- HTTP/HTTPS protocol (automatically prepending `http://` if missing).
- Valid top-level domain or local IP address if permitted.
- Structure validation via `checkUrl`.

Sources: [apps/api/src/controllers/v2/types.ts:43-92](), [apps/api/src/controllers/v1/types.ts:48-97]()

---

## Format System

The format system differs between v1 and v2. v1 uses string formats, whereas v2 uses robust object structures for granular control over extraction, screenshots, and metadata.

For details, see [Request and Response Schemas](#4.8).

Sources: [apps/api/src/controllers/v2/types.ts:403-425]()

---

## Endpoint Groups

### Scrape Endpoints
Synchronous and asynchronous endpoints for single-page data extraction. Handled by `scrapeController` across v1 and v2, supporting actions, multi-format responses, and proxy settings.
For details, see [Scrape Endpoints](#4.2).

Sources: [apps/api/openapi.json:19-115]()

### Crawl Endpoints
Asynchronous endpoints for multi-page discovery or bulk scraping via `/crawl` and `/batch/scrape`. Uses job queues and status monitoring.
For details, see [Crawl Endpoints](#4.3).

Sources: [apps/api/openapi.json:116-192]()

### Map Endpoints
Discovers URLs from a website using sitemaps, search index queries, and link filtering via `mapController` (`[apps/api/src/controllers/v2/map.ts:32-35]()`).
For details, see [Map Endpoints](#4.4).

Sources: [apps/api/src/controllers/v1/map.ts:90-134](), [apps/api/src/controllers/v2/map.ts:32-35]()

### Extract and Agent Endpoints
LLM-powered endpoints for structured data extraction and autonomous execution. Handled by `extractController` (`[apps/api/src/controllers/v2/extract.ts:35-38]()`) and `agentController` (`[apps/api/src/controllers/v2/agent.ts:26-29]()`), supporting JSON schemas, prompts, thread tracking, and execution modes.
For details, see [Extract and Agent Endpoints](#4.5).

Sources: [apps/api/src/controllers/v1/extract.ts:111-114](), [apps/api/src/controllers/v2/extract.ts:35-38](), [apps/api/src/controllers/v2/agent.ts:26-29]()

### Search Endpoints
Integrates web search with Firecrawl's scraping engine. v2 search supports developer categories through `research-proxy`.
For details, see [Search Endpoints](#4.6).

Sources: [apps/api/src/controllers/v2/research-proxy.ts:97-113]()

### Browser Session Endpoints
Remote browser management allowing for direct CDP access, script execution, and interactive sessions.
For details, see [Browser Session Endpoints](#4.7).

Sources: [apps/api/src/routes/v2.ts:58-63]()

---

## Job Status and Monitoring

Asynchronous operations return a `jobId`. Status is monitored via polling endpoints, Webhooks, or WebSockets (`crawlStatusWSController`).

For details, see [Job Status and Monitoring](#4.9).

Sources: [apps/api/src/routes/v1.ts:109-113](), [apps/api/src/services/webhook/schema.ts]()

---

## Summary

The Firecrawl API provides a unified interface for web data acquisition, combining reliable scraping engines with advanced LLM agents and mapping services across versioned namespaces.

Sources: [apps/api/src/types.ts:144-164]()

---

# Page: API Versioning Strategy

# API Versioning Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/check-credits-middleware.test.ts](apps/api/src/__tests__/routes/check-credits-middleware.test.ts)
- [apps/api/src/__tests__/routes/deprecations-existing-routes.routes.test.ts](apps/api/src/__tests__/routes/deprecations-existing-routes.routes.test.ts)
- [apps/api/src/__tests__/routes/research-github-deprecation.routes.test.ts](apps/api/src/__tests__/routes/research-github-deprecation.routes.test.ts)
- [apps/api/src/__tests__/routes/research-keyless.routes.test.ts](apps/api/src/__tests__/routes/research-keyless.routes.test.ts)
- [apps/api/src/__tests__/routes/search-research-category-notice.routes.test.ts](apps/api/src/__tests__/routes/search-research-category-notice.routes.test.ts)
- [apps/api/src/__tests__/snips/v1/deprecation.test.ts](apps/api/src/__tests__/snips/v1/deprecation.test.ts)
- [apps/api/src/__tests__/snips/v2/auth-denied.test.ts](apps/api/src/__tests__/snips/v2/auth-denied.test.ts)
- [apps/api/src/__tests__/snips/v2/gov.test.ts](apps/api/src/__tests__/snips/v2/gov.test.ts)
- [apps/api/src/controllers/auth.ts](apps/api/src/controllers/auth.ts)
- [apps/api/src/controllers/v2/__tests__/gov-search.test.ts](apps/api/src/controllers/v2/__tests__/gov-search.test.ts)
- [apps/api/src/lib/auth-denied-log.ts](apps/api/src/lib/auth-denied-log.ts)
- [apps/api/src/lib/deprecations.ts](apps/api/src/lib/deprecations.ts)
- [apps/api/src/lib/research-keyless.ts](apps/api/src/lib/research-keyless.ts)
- [apps/api/src/routes/shared.ts](apps/api/src/routes/shared.ts)
- [apps/api/src/routes/v0.ts](apps/api/src/routes/v0.ts)
- [apps/api/src/routes/v1.ts](apps/api/src/routes/v1.ts)
- [apps/api/src/routes/v2.ts](apps/api/src/routes/v2.ts)
- [apps/api/src/services/billing/credit_billing.ts](apps/api/src/services/billing/credit_billing.ts)
- [apps/api/src/services/rate-limiter.ts](apps/api/src/services/rate-limiter.ts)
- [apps/api/src/types.ts](apps/api/src/types.ts)

</details>



This page documents Firecrawl's API versioning approach, detailing the structural differences and migration paths between the legacy `v0`, stable `v1`, and modern `v2` APIs. It explains how requests across different versions are normalized into unified internal schemas, how deprecations are managed via HTTP headers, and how backward compatibility is preserved.

---

## Version Overview

Firecrawl maintains three concurrent API versions with distinct stability guarantees, feature support, and request routing mechanisms:

| Version | Status | Purpose | Zero Data Retention | Endpoint Prefix | Router File |
|---------|--------|---------|---------------------|-----------------|-------------|
| **v0** | Legacy (Deprecated) | Backward compatibility only | ❌ Not supported | `/v0/*` | `[apps/api/src/routes/v0.ts:1-43]()` |
| **v1** | Stable | Production use, synchronous scraping | ✅ Supported | `/v1/*` | `[apps/api/src/routes/v1.ts:44-221]()` |
| **v2** | Modern | Latest features, enterprise capabilities | ✅ Full support | `/v2/*` | `[apps/api/src/routes/v2.ts:125-184]()` |

Usage of the legacy `v0` API is tracked via Redis sets (`teams_using_v0`, `teams_using_v0:{team_id}`) to monitor migration progress.

**Sources:** `[apps/api/src/routes/v0.ts:1-43]()`, `[apps/api/src/routes/v1.ts:44-221]()`, `[apps/api/src/routes/v2.ts:125-184]()`, `[apps/api/src/controllers/v0/scrape.ts:189-224]()`

---

## API Version Architecture

### Request Flow and Version Normalization

The following diagram maps high-level API versions to their respective Express routers, controller files, and normalization functions before hitting the core scraping engine.

```mermaid
graph TB
    subgraph "Client Request"
        Client["Client Request"]
    end

    subgraph "Router Layer (Code Entity Space)"
        V0Router["v0Router<br/>(apps/api/src/routes/v0.ts)"]
        V1Router["v1Router<br/>(apps/api/src/routes/v1.ts)"]
        V2Router["v2Router<br/>(apps/api/src/routes/v2.ts)"]
    end

    subgraph "Controller & Transformation Layer"
        V0Controller["scrapeController<br/>(apps/api/src/controllers/v0/scrape.ts)"]
        V1Controller["scrapeController<br/>(apps/api/src/controllers/v1/scrape.ts)"]
        V2Controller["scrapeController<br/>(apps/api/src/controllers/v2/scrape.ts)"]
        
        V0Transform["fromV0Combo()<br/>(apps/api/src/controllers/v2/types.ts)"]
        V1Transform["fromV1ScrapeOptions()<br/>(apps/api/src/controllers/v2/types.ts)"]
        V2Schema["Zod Scrape Schema<br/>(apps/api/src/controllers/v2/types.ts)"]
    end

    subgraph "Core Scraping Engine"
        UnifiedEngine["scrapeURL Orchestrator<br/>(src/scraper/scrapeURL/index.ts)"]
    end

    Client --> V0Router
    Client --> V1Router
    Client --> V2Router

    V0Router -->|"/v0/scrape"| V0Controller
    V1Router -->|"/v1/scrape"| V1Controller
    V2Router -->|"/v2/scrape"| V2Controller

    V0Controller --> V0Transform
    V1Controller --> V1Transform
    V2Controller --> V2Schema

    V0Transform --> UnifiedEngine
    V1Transform --> UnifiedEngine
    V2Schema --> UnifiedEngine
```

**Sources:** `[apps/api/src/routes/v0.ts:1-44]`, `[apps/api/src/routes/v1.ts:44-221]`, `[apps/api/src/routes/v2.ts:125-184]`, `[apps/api/src/controllers/v2/types.ts:1150-1350]()`

---

## Schema Evolution

### v0 Schema (Legacy)
The `v0` API uses decoupled option objects for different concerns, such as `pageOptions` and `extractorOptions`. It relies on boolean flags like `fetchPageContent` and `includeExtract` rather than structured format arrays `[apps/api/src/controllers/v0/scrape.ts:225-248]()`.

### v1 Schema (Current Stable)
The `v1` API introduces a unified options structure with format strings [apps/api/src/controllers/v1/types.ts:418-681]() (`formats: ["markdown", "html", ...]`). It separates `extract` and `jsonOptions` into distinct fields while keeping backward compatibility [apps/api/src/controllers/v1/types.ts:195-230]().

### v2 Schema (Modern)
The `v2` API uses format objects with embedded options [apps/api/src/controllers/v2/types.ts:339-534](), allowing per-format configurations (e.g., screenshot quality, PDF parsers). It employs strict validation via Zod (`strictWithMessage()`) to surface unrecognized payload keys during migration [apps/api/src/controllers/v2/types.ts:88-100]().

---

## Format System Comparison

### Format Transformation Architecture

The diagram below maps how external string-based or legacy format configurations map to internal object structures via Zod preprocessing.

```mermaid
graph LR
    subgraph "v1 Format Space"
        V1Formats["formats: string[]<br/>(apps/api/src/controllers/v1/types.ts)"]
        V1Extract["extract: object"]
    end

    subgraph "v2 Transformation Space"
        ZodPreprocess["z.preprocess()<br/>(apps/api/src/controllers/v2/types.ts)"]
        V2Formats["formats: FormatObject[]<br/>(apps/api/src/controllers/v2/types.ts)"]
    end

    subgraph "Execution Space"
        InternalOptions["InternalOptions<br/>(apps/api/src/types.ts)"]
    end

    V1Formats --> ZodPreprocess
    V1Extract --> ZodPreprocess
    ZodPreprocess --> V2Formats
    V2Formats --> InternalOptions
```

**Sources:** `[apps/api/src/controllers/v1/types.ts:418-681]()`, `[apps/api/src/controllers/v2/types.ts:506-534]()`, `[apps/api/src/types.ts:1-67]()`

---

## Transformation Pipeline

### v0 to v2 Transformation
The `fromV0Combo()` utility converts legacy v0 payloads into unified v2 options (`[apps/api/src/controllers/v2/types.ts:1200-1350]()`):
- `pageOptions.includeHtml` maps to `formats: ["html"]`.
- `extractorOptions.mode === "llm-extraction"` maps to `formats: ["json"]` with `extract.schema`.

### v1 to v2 Transformation
The `fromV1ScrapeOptions()` function converts v1 parameters to v2 equivalents (`[apps/api/src/controllers/v2/types.ts:1150-1200]()`). 
- Preserves v1 semantics using the `v1OriginalFormat` field in `InternalOptions` (`[apps/api/src/scraper/scrapeURL/transformers/index.ts:377-418]()`), ensuring correct response mapping even if processed as `json` internally.

**Sources:** `[apps/api/src/controllers/v2/types.ts:1150-1350]()`, `[apps/api/src/types.ts:40-67]()`

---

## Execution Model Differences

- **v0 API**: Always queues jobs asynchronously via BullMQ using `addScrapeJob()` and waits for completion via `waitForJob()` (`[apps/api/src/controllers/v0/scrape.ts:86-175]()`).
- **v1 & v2 APIs**: Support synchronous in-process execution via `processJobInternal()` (`[apps/api/src/controllers/v1/scrape.ts:114-179]()`, `[apps/api/src/controllers/v2/scrape.ts:30-150]()`), bypassing the queue for standard scrape requests while utilizing team concurrency semaphores.

**Sources:** `[apps/api/src/controllers/v0/scrape.ts:86-175]()`, `[apps/api/src/controllers/v1/scrape.ts:114-179]()`

---

## Zero Data Retention (ZDR) Support

ZDR enforcement is handled across all versions via `getScrapeZDR(flags)` (`[apps/api/src/lib/zdr-helpers.ts]()`):
- **v0**: Rejects requests with 400 if ZDR is mandatory (`[apps/api/src/controllers/v0/scrape.ts:189-194]()`).
- **v1**: Supported via request body flag `zeroDataRetention` or enforced team flags (`[apps/api/src/controllers/v1/scrape.ts:48-49]()`).
- **v2**: Full native support, including anonymous search capabilities (`enterprise: ["anon"]`) (`[apps/api/src/controllers/v2/scrape.ts:87-107]()`).

**Sources:** `[apps/api/src/controllers/v0/scrape.ts:189-194]()`, `[apps/api/src/controllers/v1/scrape.ts:48-49]()`, `[apps/api/src/controllers/v2/scrape.ts:87-107]()`

---

## Deprecation Management

Firecrawl uses `deprecationMiddleware` (`[apps/api/src/lib/deprecations.ts:76-109]()`) to inject deprecation headers into responses for legacy endpoints:

- `Deprecation: true` (`[apps/api/src/lib/deprecations.ts:80]()`)
- `Sunset: <date>` (`[apps/api/src/lib/deprecations.ts:82]()`)
- `Link: <url>; rel="successor-version"` (`[apps/api/src/lib/deprecations.ts:91]()`)
- `Warning: 299 - <message>` (`[apps/api/src/lib/deprecations.ts:94]()`)

### Current Deprecations
- `/v0/*` endpoints -> `/v2/*` endpoints (`[apps/api/src/lib/deprecations.ts:45-66]()`)
- `/v1/extract` -> `/v2/scrape` with `json` format (`[apps/api/src/lib/deprecations.ts:11-15]()`)
- `/v1/deep-research` -> `/v2/search` (`[apps/api/src/lib/deprecations.ts:31-34]()`)

**Sources:** `[apps/api/src/lib/deprecations.ts:1-110]()`, `[apps/api/src/routes/v1.ts:150-195]()`, `[apps/api/src/__tests__/snips/v1/deprecation.test.ts:1-93]()`

---

# Page: Scrape Endpoints

# Scrape Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/requests.http](apps/api/requests.http)
- [apps/api/src/controllers/v0/scrape.ts](apps/api/src/controllers/v0/scrape.ts)
- [apps/api/src/controllers/v0/search.ts](apps/api/src/controllers/v0/search.ts)
- [apps/api/src/controllers/v1/crawl-errors.ts](apps/api/src/controllers/v1/crawl-errors.ts)
- [apps/api/src/controllers/v1/scrape.ts](apps/api/src/controllers/v1/scrape.ts)
- [apps/api/src/controllers/v1/search.ts](apps/api/src/controllers/v1/search.ts)
- [apps/api/src/controllers/v2/parse.ts](apps/api/src/controllers/v2/parse.ts)
- [apps/api/src/controllers/v2/scrape.ts](apps/api/src/controllers/v2/scrape.ts)
- [apps/api/src/controllers/v2/search.ts](apps/api/src/controllers/v2/search.ts)
- [apps/api/src/lib/extract/document-scraper.ts](apps/api/src/lib/extract/document-scraper.ts)
- [apps/api/src/lib/extract/fire-0/document-scraper-f0.ts](apps/api/src/lib/extract/fire-0/document-scraper-f0.ts)

</details>



The scrape endpoints provide single-page web scraping functionality across three API versions (`v0`, `v1`, `v2`). These endpoints accept a URL and options, then return extracted content in various formats including markdown, HTML, screenshots, and LLM-extracted structured data.

**Scope**: This page covers the `/scrape` endpoints and their request/response schemas. For multi-page crawling, see [Crawl Endpoints](#4.3). For URL discovery without scraping, see [Map Endpoints](#4.4). For batch scraping operations, see [Crawl Endpoints](#4.3) (`batch/scrape`). For LLM extraction workflows, see [Extract and Agent Endpoints](#4.5).

---

## Endpoint Versions and Routes

The scrape functionality is exposed through three API versions with different behaviors and routing implementations:

| Version | Route | Execution Mode | Schema Location |
|---------|-------|----------------|-----------------|
| `v0` | `POST /v0/scrape` | Asynchronous (queue-based) | `apps/api/src/controllers/v0/scrape.ts` [apps/api/src/controllers/v0/scrape.ts:1-355]() |
| `v1` | `POST /v1/scrape` | Synchronous (in-request via semaphore) | `apps/api/src/controllers/v1/scrape.ts` [apps/api/src/controllers/v1/scrape.ts:1-545]() |
| `v2` | `POST /v2/scrape` | Synchronous (in-request via semaphore) | `apps/api/src/controllers/v2/scrape.ts` [apps/api/src/controllers/v2/scrape.ts:1-806]() |

**Key Differences**:
- **`v0`**: Legacy API using `pageOptions`/`extractorOptions`, queues jobs into `scrapeQueue` and waits for completion with a timeout. It does not support Zero Data Retention (ZDR) [apps/api/src/controllers/v0/scrape.ts:203-218]().
- **`v1`**: Stable API using the `formats` array, executing synchronously using team concurrency semaphores [apps/api/src/controllers/v1/scrape.ts:55-80]().
- **`v2`**: Modern API with enhanced format objects, OpenTelemetry instrumentation (`withSpan`), and advanced features like `parsers`, `minAge`, and Alexandria third-party data options [apps/api/src/controllers/v2/scrape.ts:59-77]().

Sources: [apps/api/src/controllers/v0/scrape.ts:1-355](), [apps/api/src/controllers/v1/scrape.ts:1-545](), [apps/api/src/controllers/v2/scrape.ts:1-806]()

---

## Request Flow Architecture

```mermaid
graph TB
    Client["Client Request<br/>(SDK/HTTP)"] --> Auth["Authentication Middleware<br/>authenticateUser()"]
    Auth --> RateLimit["Rate Limiter<br/>RateLimiterMode.Scrape"]
    RateLimit --> Parse["Schema Validation<br/>scrapeRequestSchema.parse()"]
    Parse --> Perms["Permission & Safe Mode Check<br/>resolveSafeMode() & checkPermissions()"]
    
    Perms --> LogRequest["logRequest()<br/>Background Logging"]
    
    LogRequest --> ModeChoice{"API Version?"}
    
    subgraph "v1/v2 Synchronous Execution"
        ModeChoice -->|"v1 / v2"| Semaphore["Team Concurrency Semaphore<br/>teamConcurrencySemaphore.withSemaphore()"]
        Semaphore --> ProcessJob["processJobInternal()<br/>Direct scraping engine execution"]
    end
    
    subgraph "v0 Asynchronous Execution"
        ModeChoice -->|"v0"| AddJob["addScrapeJob()<br/>Queue to NuQ / BullMQ"]
        AddJob --> WaitJob["waitForJob()<br/>Poll for completion"]
        WaitJob --> RemoveJob["scrapeQueue.removeJob()"]
    end
    
    ProcessJob --> Response["HTTP Response<br/>ScrapeResponse"]
    RemoveJob --> Response
```

**Diagram: Scrape Request Processing Flow**

The `v1` and `v2` controllers use `teamConcurrencySemaphore.withSemaphore()` to enforce team-level concurrency limits, executing scrapes synchronously via `processJobInternal` within the HTTP request lifecycle [apps/api/src/controllers/v1/scrape.ts:29-30](), [apps/api/src/controllers/v2/scrape.ts:34-36](). The `v0` controller adds jobs to the queue via `addScrapeJob()` and waits for completion using `waitForJob()` [apps/api/src/controllers/v0/scrape.ts:105-132]().

Sources: [apps/api/src/controllers/v1/scrape.ts:29-30](), [apps/api/src/controllers/v2/scrape.ts:34-36](), [apps/api/src/controllers/v0/scrape.ts:105-132](), [apps/api/src/services/worker/team-semaphore.ts:1-29]()

---

## Request Schemas & Validation

Requests undergo rigorous validation using Zod schemas. 

```mermaid
graph LR
    subgraph "Request Validation Pipeline"
        Body["Raw HTTP Body"] --> SchemaParse["scrapeRequestSchema.parse()"]
        SchemaParse --> SafeMode["resolveSafeMode()"]
        SafeMode --> Threat["resolveThreatProtection()"]
        Threat --> Permissions["checkPermissions()"]
        Permissions --> KeyRestricting["checkKeyFormatRestriction()"]
    end
```

**Diagram: Request Validation Pipeline**

### Core Request Fields (`v1` / `v2`)
- `url`: Target URL to scrape (automatically normalized to include protocols if missing) [apps/api/src/controllers/v1/scrape.ts:94](), [apps/api/src/controllers/v2/scrape.ts:97]().
- `formats`: Array of requested output formats (e.g., `markdown`, `html`, `rawHtml`, `screenshot`, `links`, `json`) [apps/api/src/controllers/v1/types.ts:41-90]().
- `actions`: Browser automation steps (`click`, `wait`, `screenshot`, `scroll`, `executeJavascript`) [apps/api/requests.http:23-32]().
- `timeout`: Maximum execution time in milliseconds [apps/api/src/controllers/v1/scrape.ts:190]().
- `zeroDataRetention`: Boolean flag forcing zero telemetry/storage retention [apps/api/src/controllers/v1/scrape.ts:63-66]().

Sources: [apps/api/src/controllers/v1/scrape.ts:94](), [apps/api/src/controllers/v2/scrape.ts:97](), [apps/api/src/controllers/v1/types.ts:41-90](), [apps/api/requests.http:23-32]()

---

## Response Formats and Data Structures

Both `v1` and `v2` endpoints return a `ScrapeResponse` wrapper containing success status, metadata, and the extracted `Document` structure.

```typescript
export interface ScrapeResponse {
  success: boolean;
  data: Document;
  error?: string;
  code?: string;
}
```

The `Document` object typically contains:
- `markdown`: Cleaned markdown output.
- `html`: Processed HTML content.
- `rawHtml`: Unprocessed DOM HTML.
- `screenshot`: Base64 encoded screenshot string (if requested).
- `metadata`: Page metadata including HTTP status codes, title, description, language, and credit usage.

Sources: [apps/api/src/controllers/v1/types.ts:1-40](), [apps/api/src/controllers/v2/types.ts:1-60]()

---

## Error Handling & Transportable Errors

Scrape failures produce standardized `TransportableError` codes which are mapped to appropriate HTTP status codes:

| HTTP Status | Error Code | Source / Meaning |
|-------------|------------|------------------|
| `403` | `FORBIDDEN` / `SAFE_MODE_BLOCKED` | Blocked URL via blocklist or Safe Mode violation [apps/api/src/controllers/v2/scrape.ts:111-132]() |
| `403` | `THREAT_PROTECTION_BLOCKED` | Domain matched active threat protection policy [apps/api/src/controllers/v1/scrape.ts:110-122]() |
| `408` | `TIMEOUT` | Scrape operation exceeded the configured timeout threshold [apps/api/src/controllers/v0/scrape.ts:134-139]() |
| `429` | `TOO_MANY_REQUESTS` | Rate limit or keyless credit exhaustion [apps/api/src/controllers/v1/scrape.ts:45-49]() |

Sources: [apps/api/src/controllers/v1/scrape.ts:110-122](), [apps/api/src/controllers/v2/scrape.ts:111-132](), [apps/api/src/controllers/v0/scrape.ts:134-139]()

---
Sources: [apps/api/src/controllers/v1/scrape.ts:1-545](), [apps/api/src/controllers/v2/scrape.ts:1-806](), [apps/api/src/controllers/v0/scrape.ts:1-355](), [apps/api/src/controllers/v1/types.ts:1-90](), [apps/api/src/controllers/v2/types.ts:1-100]()

---

# Page: Crawl Endpoints

# Crawl Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/crawl.test.ts](apps/api/src/__tests__/snips/v2/crawl.test.ts)
- [apps/api/src/controllers/v0/crawl-status.ts](apps/api/src/controllers/v0/crawl-status.ts)
- [apps/api/src/controllers/v0/crawl.ts](apps/api/src/controllers/v0/crawl.ts)
- [apps/api/src/controllers/v1/batch-scrape.ts](apps/api/src/controllers/v1/batch-scrape.ts)
- [apps/api/src/controllers/v1/crawl-status-ws.ts](apps/api/src/controllers/v1/crawl-status-ws.ts)
- [apps/api/src/controllers/v1/crawl-status.ts](apps/api/src/controllers/v1/crawl-status.ts)
- [apps/api/src/controllers/v1/crawl.ts](apps/api/src/controllers/v1/crawl.ts)
- [apps/api/src/controllers/v2/batch-scrape.ts](apps/api/src/controllers/v2/batch-scrape.ts)
- [apps/api/src/controllers/v2/crawl-status.ts](apps/api/src/controllers/v2/crawl-status.ts)
- [apps/api/src/controllers/v2/crawl.ts](apps/api/src/controllers/v2/crawl.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/lib/concurrency-limit.ts](apps/api/src/lib/concurrency-limit.ts)
- [apps/api/src/lib/crawl-redis.ts](apps/api/src/lib/crawl-redis.ts)
- [apps/api/src/scraper/WebScraper/crawler.ts](apps/api/src/scraper/WebScraper/crawler.ts)
- [apps/api/src/scraper/WebScraper/sitemap.ts](apps/api/src/scraper/WebScraper/sitemap.ts)
- [apps/api/src/services/queue-jobs.ts](apps/api/src/services/queue-jobs.ts)
- [apps/api/src/services/queue-service.ts](apps/api/src/services/queue-service.ts)
- [apps/api/src/services/queue-worker.ts](apps/api/src/services/queue-worker.ts)
- [apps/api/src/services/worker/crawl-logic.test.ts](apps/api/src/services/worker/crawl-logic.test.ts)
- [apps/api/src/services/worker/crawl-logic.ts](apps/api/src/services/worker/crawl-logic.ts)
- [apps/api/src/services/worker/scrape-worker.ts](apps/api/src/services/worker/scrape-worker.ts)

</details>



## Purpose and Scope

This page documents the technical implementation, request handling, data flow, state management, and status monitoring for the `/crawl` and `/batch/scrape` API endpoints. It covers request validation via `crawlRequestSchema` and `batchScrapeRequestSchema`, job kickoff workflows through `crawlController` [apps/api/src/controllers/v1/crawl.ts:43]() and `batchScrapeController` [apps/api/src/controllers/v2/batch-scrape.ts:64](), Redis-based crawl state persistence (`StoredCrawl`), concurrency controls, and status polling mechanisms (`crawlStatusController`) [apps/api/src/controllers/v1/crawl-status.ts:148]().

Sources: [apps/api/src/controllers/v1/crawl.ts:43-107](), [apps/api/src/controllers/v2/batch-scrape.ts:64-110](), [apps/api/src/controllers/v1/crawl-status.ts:148-169](), [apps/api/src/lib/crawl-redis.ts:18-43]()

## Endpoint Architecture and Controller Mapping

Firecrawl exposes multi-page crawling and batch scraping through distinct API controllers across versions v0, v1, and v2. The system translates high-level client intent into discrete queue jobs and Redis-backed state records.

```mermaid
graph TD
    Client["Client Request"] -->|POST /v1/crawl or /v2/crawl| crawlController["crawlController"]
    Client -->|POST /v1/batch/scrape or /v2/batch/scrape| batchScrapeController["batchScrapeController"]
    
    crawlController -->|Validates & Checks Permissions| crawlRequestSchema["crawlRequestSchema"]
    batchScrapeController -->|Validates URLs| batchScrapeRequestSchema["batchScrapeRequestSchema"]
    
    crawlController -->|Saves Metadata| saveCrawl["saveCrawl"]
    batchScrapeController -->|Saves Metadata| saveCrawl
    
    saveCrawl --> Redis["Redis StoredCrawl State"]
    
    crawlController -->|Enqueues Kickoff| _addScrapeJobToBullMQ["_addScrapeJobToBullMQ"]
    batchScrapeController -->|Enqueues Batch Jobs| addScrapeJobs["addScrapeJobs"]
    
    _addScrapeJobToBullMQ --> NuQ["scrapeQueue / NuQ"]
    addScrapeJobs --> NuQ
```

Sources: [apps/api/src/controllers/v1/crawl.ts:43-200](), [apps/api/src/controllers/v2/batch-scrape.ts:64-150](), [apps/api/src/lib/crawl-redis.ts:45-79](), [apps/api/src/services/queue-jobs.ts:154-187]()

## Request Validation, Security, and Permissions

When a crawl or batch scrape request arrives, it passes through security checks before any tasks are enqueued:
1. **Safe Mode Enforcement:** `resolveSafeMode` inspects account flags and request headers to enforce isolation or lockdown constraints [apps/api/src/controllers/v1/crawl.ts:51-62](), [apps/api/src/controllers/v2/batch-scrape.ts:77-84]().
2. **Zero Data Retention (ZDR):** Computed via `getScrapeZDR` or forced by plan flags and lockdown states [apps/api/src/controllers/v1/crawl.ts:65-68](), [apps/api/src/controllers/v2/batch-scrape.ts:125-130]().
3. **Threat Protection:** `resolveThreatProtection` and `checkUrl` validate seed URLs against blocklists and threat intelligence feeds [apps/api/src/controllers/v1/crawl.ts:70-76](), [apps/api/src/controllers/v1/crawl.ts:110-114](). Seed rejections trigger immediate billing of scan credits via `billTeam` [apps/api/src/controllers/v1/crawl.ts:119-134]().
4. **Permissions Check:** `checkPermissions` evaluates team limits, format restrictions, and requested crawler options [apps/api/src/controllers/v1/crawl.ts:88-100](), [apps/api/src/controllers/v2/batch-scrape.ts:100-103]().
5. **Key Format Restrictions:** `checkKeyFormatRestriction` ensures the API key has privileges for requested actions and output formats [apps/api/src/controllers/v1/crawl.ts:158-169](), [apps/api/src/controllers/v2/batch-scrape.ts:112-123]().

Sources: [apps/api/src/controllers/v1/crawl.ts:47-169](), [apps/api/src/controllers/v2/batch-scrape.ts:68-123]()

## Job Submission and Kickoff Flow

Once validated, `crawlController` initializes crawl state in Redis and dispatches a kickoff job to the queue system.

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant CC as "crawlController"
    participant CR as "saveCrawl"
    participant QJ as "_addScrapeJobToBullMQ"
    participant W as "scrape-worker"
    
    Client->>CC: POST /v1/crawl
    CC->>CR: saveCrawl(id, StoredCrawl)
    CC->>CR: markCrawlActive(id)
    CC->>QJ: _addScrapeJobToBullMQ({mode: "kickoff", ...})
    QJ-->>CC: Job enqueued
    CC-->>Client: 200 OK {success: true, id, url}
    
    Note over W: Worker processes kickoff
    W->>W: Parse sitemaps / discovery
    W->>QJ: addScrapeJobs(discoveredUrls)
```

The crawl kickoff is handled by background worker routines (`scrape-worker.ts`), which utilize `WebCrawler` [apps/api/src/scraper/WebScraper/crawler.ts:62]() and `getLinksFromSitemap` [apps/api/src/scraper/WebScraper/sitemap.ts:24]() to discover URLs and populate the job queue.

Sources: [apps/api/src/controllers/v1/crawl.ts:171-250](), [apps/api/src/lib/crawl-redis.ts:45-79](), [apps/api/src/services/queue-jobs.ts:154-187](), [apps/api/src/services/worker/scrape-worker.ts:14-31]()

## Crawl State Management (`StoredCrawl`)

Crawl metadata, progress tracking, and configuration are stored in Redis using the `StoredCrawl` data structure defined in `crawl-redis.ts`:

```typescript
export type StoredCrawl = {
  originUrl?: string;
  crawlerOptions: any;
  scrapeOptions: Omit<ScrapeOptions, "timeout">;
  internalOptions: InternalOptions;
  team_id: string;
  robots?: string;
  cancelled?: boolean;
  createdAt: number;
  maxConcurrency?: number;
  zeroDataRetention?: boolean;
  queueBackend?: "pg" | "fdb";
  v1?: boolean;
  webhook?: WebhookConfig;
  requestId?: string;
  origin?: string;
};
```

Key state management helper functions include:
- `saveCrawl`: Persists the crawl object to Redis with a 24-hour expiration TTL [apps/api/src/lib/crawl-redis.ts:45-70]().
- `getCrawl`: Retrieves and renews the TTL for an active crawl record [apps/api/src/lib/crawl-redis.ts:131-155]().
- `addCrawlJob`: Associates job identifiers with a crawl group in Redis sets [apps/api/src/lib/crawl-redis.ts:166-193]().
- `recordRobotsBlocked` and `recordThreatBlocked`: Track non-fatal URL exclusions and deduplicate scan billing per crawl [apps/api/src/lib/crawl-redis.ts:81-125]().

Sources: [apps/api/src/lib/crawl-redis.ts:18-125](), [apps/api/src/lib/crawl-redis.ts:131-193]()

## Concurrency Control and Rate Limiting

To prevent resource exhaustion across large crawls, the system enforces per-team and per-crawl concurrency limits:
- `_addScrapeJobToBullMQPg` registers active jobs against concurrency tracking structures in Redis [apps/api/src/services/queue-jobs.ts:189-224]().
- `pushCrawlConcurrencyLimitActiveJob` tracks active executions scoped specifically to a crawl identifier [apps/api/src/lib/concurrency-limit.ts:196-207]().
- `getNextConcurrentJob` pulls queued items respecting team concurrency limits and backlogs [apps/api/src/lib/concurrency-limit.ts:224-229]().

Sources: [apps/api/src/services/queue-jobs.ts:189-224](), [apps/api/src/lib/concurrency-limit.ts:196-229]()

## Status Polling, Monitoring, and Cancellation

Clients poll crawl execution progress via the `crawlStatusController` endpoint [apps/api/src/controllers/v1/crawl-status.ts:148]().

```mermaid
graph TD
    PollingClient["Client GET /v1/crawl/:id"] --> crawlStatusController["crawlStatusController"]
    
    crawlStatusController -->|Retrieves Group Status| crawlGroup["crawlGroup.getGroup"]
    crawlStatusController -->|Retrieves Stored Meta| getCrawl["getCrawl"]
    crawlStatusController -->|Fetches Numeric Metrics| getGroupNumericStats["scrapeQueue.getGroupNumericStats"]
    crawlStatusController -->|Reads Billed Credits| readRequestCredits["readRequestCredits"]
    
    crawlStatusController -->|Assembles & Returns JSON| Response["CrawlStatusResponse"]
```

The status controller queries `crawlGroup` status, retrieves numeric statistics from the NuQ queue (`getGroupNumericStats`), inspects Bigtable or analytics storage for billed credits (`readRequestCredits`), and checks for kickoff errors (`getCrawlError`) [apps/api/src/controllers/v1/crawl-status.ts:160-196](). Cancellations are marked via `crawl-redis.ts` flags (`cancelled: true`), which workers inspect before executing further child jobs [apps/api/src/lib/crawl-redis.ts:25]().

Sources: [apps/api/src/controllers/v1/crawl-status.ts:148-225](), [apps/api/src/lib/crawl-redis.ts:25]()

---

# Page: Map Endpoints

# Map Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/.husky/pre-commit](apps/api/.husky/pre-commit)
- [apps/api/native/src/crawler.rs](apps/api/native/src/crawler.rs)
- [apps/api/src/__tests__/snips/mocks/map-sitemap-all-urls.json](apps/api/src/__tests__/snips/mocks/map-sitemap-all-urls.json)
- [apps/api/src/__tests__/snips/mocks/map-sitemap-deeply-nested-only.json](apps/api/src/__tests__/snips/mocks/map-sitemap-deeply-nested-only.json)
- [apps/api/src/__tests__/snips/mocks/map-sitemap-deeply-nested.json](apps/api/src/__tests__/snips/mocks/map-sitemap-deeply-nested.json)
- [apps/api/src/__tests__/snips/v1/map.test.ts](apps/api/src/__tests__/snips/v1/map.test.ts)
- [apps/api/src/__tests__/snips/v2/map.test.ts](apps/api/src/__tests__/snips/v2/map.test.ts)
- [apps/api/src/controllers/v1/extract.ts](apps/api/src/controllers/v1/extract.ts)
- [apps/api/src/controllers/v1/map.ts](apps/api/src/controllers/v1/map.ts)
- [apps/api/src/controllers/v1/types.ts](apps/api/src/controllers/v1/types.ts)
- [apps/api/src/controllers/v2/__tests__/crawl-prompt-zdr.test.ts](apps/api/src/controllers/v2/__tests__/crawl-prompt-zdr.test.ts)
- [apps/api/src/controllers/v2/agent.ts](apps/api/src/controllers/v2/agent.ts)
- [apps/api/src/controllers/v2/crawl-params-preview.ts](apps/api/src/controllers/v2/crawl-params-preview.ts)
- [apps/api/src/controllers/v2/extract.ts](apps/api/src/controllers/v2/extract.ts)
- [apps/api/src/controllers/v2/map.ts](apps/api/src/controllers/v2/map.ts)
- [apps/api/src/controllers/v2/types.ts](apps/api/src/controllers/v2/types.ts)
- [apps/api/src/lib/__tests__/url-utils.test.ts](apps/api/src/lib/__tests__/url-utils.test.ts)
- [apps/api/src/lib/map-utils.ts](apps/api/src/lib/map-utils.ts)
- [apps/api/src/lib/otel-tracer.ts](apps/api/src/lib/otel-tracer.ts)
- [apps/api/src/lib/request-credits-store.test.ts](apps/api/src/lib/request-credits-store.test.ts)
- [apps/api/src/lib/request-credits-store.ts](apps/api/src/lib/request-credits-store.ts)
- [apps/api/src/lib/url-utils.ts](apps/api/src/lib/url-utils.ts)
- [apps/js-sdk/firecrawl/src/index.ts](apps/js-sdk/firecrawl/src/index.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/agent.ts](apps/js-sdk/firecrawl/src/v2/methods/agent.ts)
- [apps/python-sdk/firecrawl/v2/methods/agent.py](apps/python-sdk/firecrawl/v2/methods/agent.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/agent.py](apps/python-sdk/firecrawl/v2/methods/aio/agent.py)

</details>



## Purpose and Scope
The `/map` endpoints are designed for high-performance URL discovery, sitemap parsing, and link filtering across target websites without executing full page scrapers or heavy DOM extraction. They power site structure analysis, crawl planning, and natural language parameter generation. 

**Sources**: [apps/api/src/controllers/v2/map.ts:32-35](), [apps/api/src/lib/map-utils.ts:83-122]()

---

## API Versions

### v1 Map Endpoint
`POST /v1/map`
Maintains backward compatibility by returning a flat array of URL strings alongside request metadata.
**Response Format**: [apps/api/src/controllers/v1/types.ts:1148-1154]()

### v2 Map Endpoint
`POST /v2/map`
Returns structured `MapDocument` objects containing the discovered URL along with optional metadata like page titles and descriptions.
**Response Format**: [apps/api/src/controllers/v2/types.ts:1013-1024]()

**Sources**: [apps/api/src/controllers/v1/map.ts:12-55](), [apps/api/src/controllers/v2/map.ts:32-207]()

---

## Request Schema and Validation

Requests are validated using Zod schemas (`mapRequestSchema`) defined in the controllers. Common parameters include:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | `string` | **required** | Target root URL to map [apps/api/src/controllers/v2/types.ts:36-85]() |
| `search` | `string` | `undefined` | Optional search query to filter and rank discovered URLs via cosine similarity [apps/api/src/lib/map-utils.ts:316-321]() |
| `limit` | `number` | `5000` | Maximum number of URLs to return [apps/api/src/controllers/v1/types.ts:942-961]() |
| `includeSubdomains` | `boolean` | `true` | Whether to include subdomains in discovery results [apps/api/src/lib/map-utils.ts:86]() |
| `sitemap` | `string` | `"include"` | Sitemap handling strategy (`"skip"`, `"include"`, `"only"`) [apps/api/src/controllers/v2/types.ts:960-981]() |
| `useIndex` | `boolean` | `true` | Query the Supabase index cache for previously discovered URLs [apps/api/src/lib/map-utils.ts:94]() |
| `ignoreCache` | `boolean` | `false` | Skip Redis cache retrieval for search/Fire Engine outputs [apps/api/src/lib/map-utils.ts:95]() |

**Sources**: [apps/api/src/controllers/v2/types.ts:960-1013](), [apps/api/src/lib/map-utils.ts:83-122]()

---

## URL Discovery Flow

The following diagram illustrates how incoming requests pass through `mapController`, hit specialized resolvers (`resolveViaAvgrab`), or fall back to the multi-strategy `getMapResults` orchestrator.

Title: "Map Request Execution and Discovery Flow"
```mermaid
flowchart TB
    Req["POST /v2/map"] --> Parse["mapRequestSchema.parse()"]
    Parse --> CheckSafe{"resolveSafeMode()"}
    CheckSafe --> Avgrab{"resolveViaAvgrab()"}
    
    Avgrab -->|Match found| AvSvc["Avgrab Service"]
    AvSvc --> BillAv["billTeam()"]
    BillAv --> RespAv["Return MapResponse"]
    
    Avgrab -->|No match| Orchestrator["getMapResults()"]
    
    Orchestrator --> Index["queryIndex()<br/>Supabase Index Cache"]
    Orchestrator --> Search["fireEngineMap()<br/>Search Discovery"]
    Orchestrator --> Sitemap["crawler.tryGetSitemap()<br/>Sitemap XML Parser"]
    
    Index --> Merge["dedupeMapDocumentArray()"]
    Search --> Merge
    Sitemap --> Merge
    
    Merge --> Rank{"search query present?"}
    Rank -->|Yes| Cosine["performCosineSimilarityV2()"]
    Rank -->|No| Filter["Path & Domain Validation"]
    Cosine --> Filter
    
    Filter --> Bill["billTeam()"]
    Bill --> Log["logMap() & logRequest()"]
    Log --> Resp["Return MapResponse"]
```

**Sources**: [apps/api/src/controllers/v2/map.ts:32-207](), [apps/api/src/lib/map-utils.ts:83-250]()

---

## Discovery Methods

1. **Specialized Resolvers (`resolveViaAvgrab`)**: Bypasses standard site crawling for recognized pattern URLs (e.g., social media profile trees) [apps/api/src/controllers/v2/map.ts:132-187]().
2. **Index Cache Query (`queryIndex`)**: Queries domain splits against internal storage via `queryIndexAtDomainSplitLevelWithMeta` and `queryIndexAtSplitLevelWithMeta` [apps/api/src/lib/map-utils.ts:54-81]().
3. **Sitemap Parsing**: Instantiates a crawler via `crawlToCrawler` to inspect `robots.txt` and parse XML sitemaps [apps/api/src/lib/map-utils.ts:166-191]().
4. **Search-Based Discovery (`fireEngineMap`)**: Executes targeted search queries (`site:url`) with results cached in Redis via `redisEvictConnection` [apps/api/src/lib/map-utils.ts:227-235]().

**Sources**: [apps/api/src/controllers/v2/map.ts:132-187](), [apps/api/src/lib/map-utils.ts:54-235]()

---

## Ranking, Filtering, and Deduplication

Discovered documents undergo rigorous normalization and deduplication through distinct utility modules.

Title: "Code Entity Space for Ranking and Filtering"
```mermaid
classDiagram
    class mapController {
        +mapController(req, res)
    }
    class getMapResults {
        +getMapResults(options) MapResult
    }
    class dedupeMapDocumentArray {
        +dedupeMapDocumentArray(documents) MapDocument[]
    }
    class performCosineSimilarityV2 {
        +performCosineSimilarityV2(docs, query) MapDocument[]
    }
    class validateUrl {
        +checkAndUpdateURLForMap(url)
        +isSameDomain(url, resolved)
        +isSameSubdomain(url, base)
    }

    mapController --> getMapResults : invokes
    getMapResults --> dedupeMapDocumentArray : cleans duplicates
    getMapResults --> performCosineSimilarityV2 : ranks by search
    getMapResults --> validateUrl : enforces scope
```

**Sources**: [apps/api/src/controllers/v2/map.ts:32-207](), [apps/api/src/lib/map-utils.ts:38-81](), [apps/api/src/lib/map-cosine.ts:1-10](), [apps/api/src/lib/validateUrl.ts:12-19]()

---

## Natural Language Parameter Preview

The `crawlParamsPreviewController` uses map capabilities to inspect website structures (`buildPromptWithWebsiteStructure`) and feed discovered links into an LLM via `generateCrawlerOptionsFromPrompt` [apps/api/src/controllers/v2/crawl-params-preview.ts:47-135]().

**Sources**: [apps/api/src/controllers/v2/crawl-params-preview.ts:47-135]()

---

## Billing, Safety, and Logging

- **Billing**: Successful requests trigger `billTeam` with credit metering [apps/api/src/controllers/v2/map.ts:140-153]().
- **Safe Mode & ZDR**: Zero Data Retention (`zeroDataRetention`) and Safe Mode lockdown rules enforce cache-only index lookups without outbound web requests [apps/api/src/controllers/v2/map.ts:36-77]().
- **Audit Logging**: Jobs are recorded via `logMap` and `logRequest` [apps/api/src/controllers/v2/map.ts:116-127](), [apps/api/src/controllers/v2/map.ts:159-180]().

**Sources**: [apps/api/src/controllers/v2/map.ts:36-180]()

---

# Page: Extract and Agent Endpoints

# Extract and Agent Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SELF_HOST.md](SELF_HOST.md)
- [apps/api/src/__tests__/nuq-postgres.test.ts](apps/api/src/__tests__/nuq-postgres.test.ts)
- [apps/api/src/__tests__/snips/v2/agent-effort.test.ts](apps/api/src/__tests__/snips/v2/agent-effort.test.ts)
- [apps/api/src/__tests__/snips/v2/agent-thread.test.ts](apps/api/src/__tests__/snips/v2/agent-thread.test.ts)
- [apps/api/src/controllers/v1/__tests__/activity.test.ts](apps/api/src/controllers/v1/__tests__/activity.test.ts)
- [apps/api/src/controllers/v1/activity.ts](apps/api/src/controllers/v1/activity.ts)
- [apps/api/src/controllers/v1/extract-status.ts](apps/api/src/controllers/v1/extract-status.ts)
- [apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts](apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-list.test.ts](apps/api/src/controllers/v2/__tests__/agent-list.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-status.test.ts](apps/api/src/controllers/v2/__tests__/agent-status.test.ts)
- [apps/api/src/controllers/v2/agent-cancel.ts](apps/api/src/controllers/v2/agent-cancel.ts)
- [apps/api/src/controllers/v2/agent-list.ts](apps/api/src/controllers/v2/agent-list.ts)
- [apps/api/src/controllers/v2/agent-status.ts](apps/api/src/controllers/v2/agent-status.ts)
- [apps/api/src/controllers/v2/agent-thread.ts](apps/api/src/controllers/v2/agent-thread.ts)
- [apps/api/src/controllers/v2/extract-status.ts](apps/api/src/controllers/v2/extract-status.ts)
- [apps/api/src/controllers/v2/feedback/feedback-store.ts](apps/api/src/controllers/v2/feedback/feedback-store.ts)
- [apps/api/src/controllers/v2/scrape-alexandria.test.ts](apps/api/src/controllers/v2/scrape-alexandria.test.ts)
- [apps/api/src/lib/bigtable-row-key.ts](apps/api/src/lib/bigtable-row-key.ts)
- [apps/api/src/lib/change-tracking-store.ts](apps/api/src/lib/change-tracking-store.ts)
- [apps/api/src/lib/extract-v3-status.ts](apps/api/src/lib/extract-v3-status.ts)
- [apps/api/src/lib/extract/extract-redis.ts](apps/api/src/lib/extract/extract-redis.ts)
- [apps/api/src/lib/operational-job-access.test.ts](apps/api/src/lib/operational-job-access.test.ts)
- [apps/api/src/lib/operational-job-access.ts](apps/api/src/lib/operational-job-access.ts)
- [apps/api/src/lib/request-credits-analytics.test.ts](apps/api/src/lib/request-credits-analytics.test.ts)
- [apps/api/src/lib/request-credits-analytics.ts](apps/api/src/lib/request-credits-analytics.ts)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v2/agent-effort-trace.unit.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v2/agent-effort-trace.unit.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v2/agent-thread.unit.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v2/agent-thread.unit.test.ts)
- [apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_agent_thread.py](apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_agent_thread.py)
- [apps/python-sdk/tests/test_agent_partial_types.py](apps/python-sdk/tests/test_agent_partial_types.py)
- [docker-compose.yaml](docker-compose.yaml)

</details>



This document details the implementation, request routing, data flows, and persistence layers for Firecrawl's LLM-powered `/extract` and `/agent` endpoints. These endpoints enable structured data extraction using JSON schemas and prompt instructions, as well as autonomous multi-step research and agent workflows (including agent listing, thread management, status tracking, and cancellation).

---

## 1. Overview and Endpoint Matrix

Firecrawl exposes two primary high-level intelligence endpoints, alongside operational sub-endpoints for managing asynchronous execution, job access verification, and thread/agent histories.

| Endpoint | Method | Purpose | Code Entity / Controller |
|----------|--------|---------|--------------------------|
| `/v1/extract` | `POST` | Structured data extraction from specific URLs or auto-discovered web sources | `apps/api/src/controllers/v1/extract.ts` |
| `/v1/extract/:jobId` | `GET` | Polling/retrieving asynchronous extract job status and results | `apps/api/src/controllers/v1/extract-status.ts` |
| `/v2/agent` | `POST` | Autonomous research and agentic data gathering | `apps/api/src/controllers/v2/agent.ts` |
| `/v2/agent/:jobId/status` | `GET` | Polling agent job execution status, partial schemas, and stop reasons | `apps/api/src/controllers/v2/agent-status.ts` |
| `/v2/agent/:jobId/cancel` | `POST` | Cancels an ongoing autonomous agent run | `apps/api/src/controllers/v2/agent-cancel.ts` |
| `/v2/agent/list` | `GET` | Paginated listing of recent agent sessions for a team via ClickHouse | `apps/api/src/controllers/v2/agent-list.ts` |

Sources: [apps/api/src/controllers/v1/extract-status.ts:32-129](), [apps/api/src/controllers/v2/agent-status.ts:59-123](), [apps/api/src/controllers/v2/agent-list.ts:64-195]()

---

## 2. Extract Endpoint Architecture & Request Flow

The `/extract` endpoint accepts a target set of URLs, an optional user prompt, system instructions, and a target JSON schema. If no URLs are provided, the system falls back to automated search query generation.

### Extract Request Flow Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        Client["Client API Request<br/>(Prompt + Schema)"]
        UserPrompt["User Prompt & Extract Intent"]
    end

    subgraph "Code Entity Space"
        ExtractCtrl["v1/extract.ts<br/>extractController"]
        SchemaNorm["v1/types.ts<br/>normalizeExtractSchema"]
        RedisStore["extract-redis.ts<br/>saveExtract / saveExtractResult"]
        AsyncWorker["extract-worker<br/>processExtractJob"]
        BigtableJob["Bigtable Job Access Store<br/>readApiJobAccess"]
        StatusCtrl["v1/extract-status.ts<br/>extractStatusController"]
        GCSStore["gcs-jobs.ts<br/>getJobFromGCS"]
    end

    Client -->|POST /v1/extract| ExtractCtrl
    UserPrompt --> ExtractCtrl
    ExtractCtrl --> SchemaNorm
    SchemaNorm --> RedisStore
    RedisStore --> AsyncWorker
    AsyncWorker -->|Job Completion| GCSStore
    Client -->|GET /v1/extract/:jobId| StatusCtrl
    StatusCtrl --> BigtableJob
    StatusCtrl --> GCSStore
```

Sources: [apps/api/src/controllers/v1/extract-status.ts:16-30](), [apps/api/src/lib/extract/extract-redis.ts:51-74](), [apps/api/src/lib/operational-job-access.ts:50-54]()

---

## 3. Schema Normalization and Validation

LLM-driven structured extraction relies on rigid JSON schemas. Firecrawl normalizes input schemas to ensure strict compliance with upstream model providers (such as OpenAI and compatible routers).

### Key Normalization Steps
- **Object Properties**: If an object schema defines `type: "object"` alongside `properties`, any extraneous `additionalProperties` key is cleaned up to prevent validation rejection [apps/api/src/controllers/v1/types.ts:113-119]().
- **Required Fields**: Filters `required` arrays to prune references to fields not explicitly declared in `properties` [apps/api/src/controllers/v1/types.ts:121-142]().
- **Recursive Definitions**: Preserves `$ref` and `$defs` structures for nested and recursive data extraction schemas [apps/api/src/controllers/v2/types.ts:121-149]().
- **Schema-less Protection**: Rejects unsupported "schema-less dictionary" definitions where `type: "object"` is specified without `properties` but with `additionalProperties: true` [apps/api/src/controllers/v1/types.ts:188-190]().

Sources: [apps/api/src/controllers/v1/types.ts:97-190](), [apps/api/src/controllers/v2/types.ts:102-196]()

---

## 4. Agent Endpoints (`/v2/agent`, Status, List, Cancel, Thread)

The `/v2/agent` suite orchestrates autonomous research, multi-turn conversational threads (`threadId`, `threadTurn`), status polling, and cancellation.

### Agent Status Controller (`agentStatusController`)

The `agentStatusController` function (`[apps/api/src/controllers/v2/agent-status.ts:59-123]()`) handles verification of job ownership via Bigtable job access lookups (`[apps/api/src/controllers/v2/agent-status.ts:63-74]()`) and queries the underlying Extract V3 agent status service (`[apps/api/src/lib/extract-v3-status.ts:1]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentClient["SDK / Client Poll Loop"]
        AgentPrompt["Autonomous Agent Goal / Prompt"]
    end

    subgraph "Code Entity Space"
        StatusRoute["agent-status.ts<br/>agentStatusController"]
        JobAccess["operational-job-access.ts<br/>getAgentJobAccess"]
        V3Status["extract-v3-status.ts<br/>getExtractV3AgentStatus"]
        PythonFix["agent-status.ts<br/>isIncompatiblePythonSdkOrigin"]
    end

    AgentClient -->|GET /v2/agent/:jobId/status| StatusRoute
    AgentPrompt --> StatusRoute
    StatusRoute --> JobAccess
    StatusRoute --> V3Status
    V3Status --> PythonFix
    PythonFix -->|Compatible Model Response| AgentClient
```

#### Python SDK Compatibility Layer
Older Python SDK versions (`< 4.37.1`) utilize strict Pydantic literals for models (`Literal["spark-1-pro", "spark-1-mini"]`) and crash with a `ValidationError` when encountering newer model identifiers like `"spark-2"`. The backend inspects the client origin string and gracefully falls back to reporting `"spark-1-pro"` for legacy client versions [apps/api/src/controllers/v2/agent-status.ts:25-43]().

Sources: [apps/api/src/controllers/v2/agent-status.ts:25-123](), [apps/api/src/lib/operational-job-access.ts:56-60]()

### Agent List Controller (`agentListController`)

The agent list endpoint provides a paginated history of recent agent executions for a specific team, querying ClickHouse for request metadata and agent session settings [apps/api/src/controllers/v2/agent-list.ts:64-195]().

- **Cursor Pagination**: Uses keyset pagination ordered by `(created_at DESC, id DESC)` with millisecond precision (`DateTime64(3)`) to prevent skipping records created within the same millisecond [apps/api/src/controllers/v2/agent-list.ts:152-160]().
- **Option Parsing**: Safely parses JSON-serialized options columns retrieved from ClickHouse rows via `parseAgentOptions` [apps/api/src/controllers/v2/agent-list.ts:25-35]().

Sources: [apps/api/src/controllers/v2/agent-list.ts:64-195]()

---

## 5. Job Status, Access Control, and Persistence

Both extract and agent endpoints enforce team isolation and security using cryptographically secure job identifiers (UUIDv7) and Bigtable-backed access control rows [apps/api/src/lib/operational-job-access.ts:24-42]().

### Job State and Expiry Resolution

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCheck["User Fetching Job Result"]
    end

    subgraph "Code Entity Space"
        ExtractStatus["extract-status.ts<br/>extractStatusController"]
        AccessCheck["operational-job-access.ts<br/>getExtractJobAccess"]
        RedisLookup["extract-redis.ts<br/>getExtract / getExtractResult"]
        GCSLookup["gcs-jobs.ts<br/>getJobFromGCS"]
        StateStore["job-state-store.ts<br/>readExtractJobState"]
    end

    UserCheck -->|GET /v1/extract/:jobId| ExtractStatus
    ExtractStatus --> AccessCheck
    AccessCheck --> RedisLookup
    RedisLookup -->|Miss| StateStore
    StateStore -->|Terminal Data| GCSLookup
```

- **Multi-Tier Result Retrieval**: Results are fetched first from Google Cloud Storage (`GCS_BUCKET_NAME`) if configured [apps/api/src/controllers/v1/extract-status.ts:18-23](), falling back to Redis result storage (`getExtractResult`) [apps/api/src/controllers/v1/extract-status.ts:25-28]() or Bigtable terminal state records [apps/api/src/controllers/v1/extract-status.ts:71-89]().
- **TTL Management**: Active extract jobs maintain a Redis TTL (reduced to 6 hours for operational efficiency) [apps/api/src/lib/extract/extract-redis.ts:46-47](), while terminal results persist for 24 hours [apps/api/src/lib/extract/extract-redis.ts:148]().

Sources: [apps/api/src/controllers/v1/extract-status.ts:16-129](), [apps/api/src/lib/extract/extract-redis.ts:46-74](), [apps/api/src/lib/operational-job-access.ts:24-60]()

---

## 6. Usage, Billing, and Zero Data Retention Constraints

- **Credit Billing**: Extract and agent tasks track token consumption and bill credit costs back to the team via unified billing stores [apps/api/src/controllers/v1/extract-status.ts:87](). Threat scanning operations bill an additional baseline fee per unique URL analyzed [apps/api/src/controllers/v2/agent.ts:73-98]().
- **Zero Data Retention (ZDR)**: If a team has forced Zero Data Retention enabled, LLM extraction and agent workflows are strictly prohibited because external LLM provider calls require temporary payload processing that violates ZDR compliance policies.

Sources: [apps/api/src/controllers/v1/extract-status.ts:87](), [apps/api/src/lib/extract/extract-redis.ts:43]()

---

# Page: Search Endpoints

# Search Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/lib/search-query-builder.test.ts](apps/api/src/__tests__/lib/search-query-builder.test.ts)
- [apps/api/src/__tests__/snips/v1/lib.ts](apps/api/src/__tests__/snips/v1/lib.ts)
- [apps/api/src/__tests__/snips/v1/search.test.ts](apps/api/src/__tests__/snips/v1/search.test.ts)
- [apps/api/src/__tests__/snips/v2/key-restriction.test.ts](apps/api/src/__tests__/snips/v2/key-restriction.test.ts)
- [apps/api/src/__tests__/snips/v2/search-feedback.test.ts](apps/api/src/__tests__/snips/v2/search-feedback.test.ts)
- [apps/api/src/__tests__/snips/v2/search.test.ts](apps/api/src/__tests__/snips/v2/search.test.ts)
- [apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts](apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts)
- [apps/api/src/controllers/v2/search-schema.test.ts](apps/api/src/controllers/v2/search-schema.test.ts)
- [apps/api/src/lib/key-restriction.test.ts](apps/api/src/lib/key-restriction.test.ts)
- [apps/api/src/lib/key-restriction.ts](apps/api/src/lib/key-restriction.ts)
- [apps/api/src/lib/request-origin.ts](apps/api/src/lib/request-origin.ts)
- [apps/api/src/lib/search-query-builder.ts](apps/api/src/lib/search-query-builder.ts)
- [apps/api/src/search/alexandria.test.ts](apps/api/src/search/alexandria.test.ts)
- [apps/api/src/search/alexandria.ts](apps/api/src/search/alexandria.ts)
- [apps/api/src/search/developer.test.ts](apps/api/src/search/developer.test.ts)
- [apps/api/src/search/developer.ts](apps/api/src/search/developer.ts)
- [apps/api/src/search/searxng.ts](apps/api/src/search/searxng.ts)
- [apps/api/src/search/v2/searxng.ts](apps/api/src/search/v2/searxng.ts)
- [apps/api/src/services/alexandria/contracts.test.ts](apps/api/src/services/alexandria/contracts.test.ts)
- [apps/api/src/services/alexandria/contracts.ts](apps/api/src/services/alexandria/contracts.ts)

</details>



## Purpose and Scope

This document details the architecture, request handling, category routing (including `developer` and `gov` categories), search options, and result scraping for Firecrawl's search endpoints. Search endpoints integrate with multiple upstream backends and providers (such as SearXNG, DuckDuckGo, and Fire Engine) to retrieve query results, apply threat protection, optionally execute code/research upstream proxies, and feed results through the standard scraping and highlighting pipelines.

Sources: [apps/api/src/controllers/v1/search.ts:1-78](), [apps/api/src/controllers/v2/search.ts:1-50](), [apps/api/src/search/developer.ts:1-10]()

---

## API Versions and Endpoints

Search capabilities are exposed across multiple API versions, supporting flat arrays, structured multi-source responses, and specialized category queries:

| Endpoint | API Version | Response Format | Key Features |
|----------|-------------|-----------------|--------------|
| `POST /v0/search` | v0 | Flat array | Legacy support, basic search options [apps/api/src/controllers/v0/search.ts:182-250]() |
| `POST /v1/search` | v1 | Flat array | Optional scraping, `includeDomains`, `excludeDomains` [apps/api/src/controllers/v1/search.ts:96-150]() |
| `POST /v2/search` | v2 | Structured (`web`, `news`, `images`, `developer`) | Categories, agent task context (`objective`, `clientModel`), feedback tracking [apps/api/src/controllers/v2/search.ts:45-100]() |

Sources: [apps/api/src/controllers/v0/search.ts:182-250](), [apps/api/src/controllers/v1/search.ts:96-150](), [apps/api/src/controllers/v2/search.ts:45-100]()

---

## Search Categories and Query Building

Query parsing and category expansion are handled by `buildSearchQuery` and specialized category dispatchers. Categories allow users to target specific corpuses (such as `github`, `research`, `pdf`, `developer`, and `gov`).

### Query Building Logic (`buildSearchQuery`)
The `buildSearchQuery` function [apps/api/src/lib/search-query-builder.ts:57-130]() constructs the final search query string by appending domain filters and site restrictions:
- **String and Object Categories**: Evaluates `category` inputs [apps/api/src/lib/search-query-builder.ts:67-100](). For example, `github` appends `site:github.com`, while `research` applies a set of academic domain operators (`arxiv.org`, `scholar.google.com`, etc.) [apps/api/src/lib/search-query-builder.ts:24-39]().
- **Domain Filtering**: Appends `includeDomains` and `excludeDomains` operators directly to ensure strict domain containment [apps/api/src/lib/search-query-builder.ts:113-124]().

### Developer Category (`searchDeveloperCategory`)
When requests specify the `developer` category (or aliases like `repo`, `code`, `docs`, `developer_index`) [apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts:189-208](), routing delegates to `searchDeveloperCategory` [apps/api/src/search/developer.ts:12-62]() rather than standard web scrapers:
- **Upstream Integration**: Queries the `/v2/code/search` research proxy endpoint via `fetchResearchUpstream` [apps/api/src/search/developer.ts:17-23]().
- **Normalization**: Maps code passages into the standard `WebSearchResult` shape, using passage text as the description while keeping upstream internal payloads isolated [apps/api/src/search/developer.ts:36-57]().
- **Ledger Logging**: Developer and code searches record an entry in the `code_searches` table via `logResearchEndpoint` [apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts:173-187]().

Sources: [apps/api/src/lib/search-query-builder.ts:57-180](), [apps/api/src/search/developer.ts:1-62](), [apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts:136-208]()

---

## Search Execution Flow

The system delegates query execution to `executeSearch`, which coordinates search providers, threat evaluation, domain mapping, and optional result scraping.

Diagram: Search Execution Data Flow
```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Route as "searchController"
    participant Exec as "executeSearch"
    participant QBuilder as "buildSearchQuery"
    participant DevCat as "searchDeveloperCategory"
    participant Provider as "searxng_search"
    participant Threat as "checkUrlsAgainstThreatPolicy"
    
    Client->>Route: POST /v2/search {query, categories, scrapeOptions}
    Route->>Exec: executeSearch(options, context)
    
    alt Wants Developer Category
        Exec->>DevCat: searchDeveloperCategory(options, logger)
        DevCat-->>Exec: Array<WebSearchResult>
    else Standard Search
        Exec->>QBuilder: buildSearchQuery(query, categories, domainOptions)
        QBuilder-->>Exec: QueryBuilderResult
        Exec->>Provider: searxng_search(query, searchOptions)
        Provider-->>Exec: Array<SearchResult>
    end
    
    Exec->>Threat: checkUrlsAgainstThreatPolicy(urls, policy)
    Threat-->>Exec: Filtered URL list
    
    alt scrapeOptions provided
        Exec->>Scraper: scrapeSearchResults(validItems, scrapeOptions)
        Scraper-->>Exec: Scraped Documents with Cost Tracking
    end
    
    Exec-->>Route: SearchExecuteResult
    Route-->>Client: 200 OK (web/news/images + creditsUsed)
```
Sources: [apps/api/src/controllers/v2/search.ts:223-280](), [apps/api/src/search/execute.ts:77-182](), [apps/api/src/search/developer.ts:12-62](), [apps/api/src/lib/search-query-builder.ts:57-130]()

---

## Search Highlights and Feedback Loop

### Indexed Search Highlights
To improve snippet quality without incurring full scrape costs, `runIndexedSearchHighlights` queries the Firecrawl index cache [apps/api/src/search/highlights.ts:68-120](). It hashes target URLs, retrieves recently indexed 2xx content from PostgreSQL/Redis storage layers, and extracts salient context matching the search terms.

### Search Feedback and Credit Refunds
Users can submit feedback on search executions via search feedback endpoints (recording ratings like `good`, `partial`, or `bad`, along with valuable sources and missing content) [apps/api/src/__tests__/snips/v2/search-feedback.test.ts:73-98]().
- **Idempotency**: Submissions are tracked in `search_feedback` tables, ensuring duplicate feedback for the same `searchId` returns an existing status and prevents double-refunds [apps/api/src/__tests__/snips/v2/search-feedback.test.ts:114-152]().
- **Refund Automation**: First-time positive or detailed feedback triggers credit adjustments via Autumn integration [apps/api/src/__tests__/snips/v2/search-feedback.test.ts:40-112]().

Sources: [apps/api/src/search/highlights.ts:68-120](), [apps/api/src/__tests__/snips/v2/search-feedback.test.ts:38-195]()

---

## Zero Data Retention (ZDR) and Billing

Search executions comply with enterprise ZDR and credit management rules:
- **Credit Projection**: `projectSearchTotalCredits` estimates total credit expenditure prior to execution, taking into account optional result scraping and threat checks [apps/api/src/controllers/v2/search.ts:197-212]().
- **Keyless Reserves**: Unauthenticated or keyless requests reserve credits via `reserveKeylessCredits`, returning structured 429 errors (`keyless limit reached`) when exhausted [apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts:137-158]().
- **ZDR Enforcement**: When ZDR flags are active, logs and tracking identifiers are scrubbed or routed securely to prevent persistence of sensitive search queries.

Sources: [apps/api/src/controllers/v2/search.ts:54-170](), [apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts:136-187]()

---

# Page: Browser Session Endpoints

# Browser Session Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/requests/v2/browser.requests.http](apps/api/requests/v2/browser.requests.http)
- [apps/api/src/__tests__/snips/v2/browser-profiles.test.ts](apps/api/src/__tests__/snips/v2/browser-profiles.test.ts)
- [apps/api/src/__tests__/snips/v2/browser-replay.test.ts](apps/api/src/__tests__/snips/v2/browser-replay.test.ts)
- [apps/api/src/controllers/v2/browser.ts](apps/api/src/controllers/v2/browser.ts)
- [apps/api/src/controllers/v2/scrape-browser.ts](apps/api/src/controllers/v2/scrape-browser.ts)
- [apps/api/src/db/schema/public.ts](apps/api/src/db/schema/public.ts)
- [apps/api/src/lib/browser-profiles.test.ts](apps/api/src/lib/browser-profiles.test.ts)
- [apps/api/src/lib/browser-profiles.ts](apps/api/src/lib/browser-profiles.ts)
- [apps/api/src/lib/browser-sessions.ts](apps/api/src/lib/browser-sessions.ts)

</details>



## Purpose and Scope

This document describes the Browser Session API endpoints (v2) that provide remote browser automation capabilities via Chrome DevTools Protocol (CDP). Browser sessions allow users to execute code (Python, Node.js, Bash) in a managed browser environment, access live view streams, and automate web interactions programmatically.

For detailed information about the underlying Browser Service integration and session management infrastructure, see [Browser Session System](#10). For code execution implementation details across different language runtimes, see [Code Execution Modes](#10.2).

---

## System Overview

The Browser Session endpoints expose a managed browser automation service where each session represents a remote browser instance accessible via CDP WebSocket URLs. Sessions are created on-demand, execute user code in isolated environments, and are automatically destroyed based on TTL (time-to-live) policies or manual deletion.

**Diagram: Browser Session Components and Code Entities**

```mermaid
graph TB
    Client["Client"]
    
    subgraph "Firecrawl API (v2)"
        CreateCtrl["browserCreateController<br/>apps/api/src/controllers/v2/browser.ts"]
        ExecCtrl["browserExecuteController<br/>apps/api/src/controllers/v2/browser.ts"]
        InteractCtrl["scrapeInteractController<br/>apps/api/src/controllers/v2/scrape-browser.ts"]
        
        BrowserLib["browser-sessions.ts<br/>apps/api/src/lib/browser-sessions.ts"]
        DB[("PostgreSQL<br/>schema.browser_sessions")]
    end
    
    subgraph "Hangar Service"
        HangarAPI["Hangar / Browser Service"]
        HangarInstance["Browser Instance"]
    end
    
    Client -->|"POST /v2/browser"| CreateCtrl
    Client -->|"POST /v2/browser/:id/execute"| ExecCtrl
    Client -->|"POST /v2/scrape/:jobId/interact"| InteractCtrl
    
    CreateCtrl --> BrowserLib
    ExecCtrl --> BrowserLib
    InteractCtrl --> BrowserLib
    
    BrowserLib --> DB
    
    CreateCtrl -->|"executeHangarBrowser / createBrowserSession"| HangarAPI
    ExecCtrl -->|"executeHangarBrowser"| HangarAPI
    InteractCtrl -->|"executeHangarBrowser"| HangarAPI
    
    HangarAPI --> HangarInstance
```

**Sources:** [apps/api/src/controllers/v2/browser.ts:1-211](), [apps/api/src/controllers/v2/scrape-browser.ts:1-124](), [apps/api/src/lib/browser-sessions.ts:1-198]()

---

## Endpoint Reference

### POST /v2/browser - Create Browser Session

Creates a new remote browser session with configurable TTL, activity timeout, and optional browser profile persistence.

**Request Schema (`browserCreateRequestSchema`):**

```typescript
export const browserCreateRequestSchema = z.object({
  ttl: z.number().int().min(30).max(3600).default(600),
  activityTtl: z.number().int().min(10).max(3600).default(300),
  streamWebView: z.boolean().default(true),
  recordSession: z.boolean().default(false),
  zeroDataRetention: z.boolean().optional(),
  integration: integrationSchema.optional().transform(value => value || null),
  blockAds: z.boolean().default(true),
  profile: z
    .object({
      name: browserProfileNameSchema,
      saveChanges: z.boolean().default(true),
    })
    .optional(),
  location: z
    .strictObject({
      country: z.string().refine(...).transform(...),
    })
    .optional(),
  __agentInterop: z
    .object({
      auth: z.string(),
      requestId: z.string().uuid(),
      shouldBill: z.boolean(),
    })
    .optional(),
});
```

[apps/api/src/controllers/v2/browser.ts:41-73]()

**Key Implementation Details:**
- Safe mode validation checks `getSafeMode(req.acuc?.flags)` to reject browser operations if restricted [apps/api/src/controllers/v2/browser.ts:120-124]().
- Keyless free tier exhaustion handling intercepts `BrowserSessionError` with status `429` and `KEYLESS_FREE_TIER_LIMIT_MESSAGE` to provide a signup URL [apps/api/src/controllers/v2/browser.ts:93-106]().

**Sources:** [apps/api/src/controllers/v2/browser.ts:41-150]()

---

### POST /v2/scrape/:jobId/interact - Scrape Interaction

Enables interaction with an existing scrape job by either creating a new browser session that replays scrape actions or executing prompts/code against an active scrape session.

**Request Schema (`browserExecuteRequestSchema`):**

```typescript
const browserExecuteRequestSchema = z
  .object({
    code: z.string().min(1).refine(value => Buffer.byteLength(value, "utf8") <= 100_000, "Code must not exceed 100,000 UTF-8 bytes.").optional(),
    prompt: z.string().min(1).max(10_000).optional(),
    language: z.enum(["python", "node", "bash"]).default("node"),
    timeout: z.number().min(1).max(300).default(30),
    origin: z.string().optional(),
    integration: integrationSchema.optional().transform(val => val || null),
    existingSessionId: z.string().optional(),
    zeroDataRetention: z.boolean().optional(),
    url: z.url().optional(),
  })
  .refine(data => data.code || data.prompt, {
    message: "Either 'code' or 'prompt' must be provided.",
  });
```

[apps/api/src/controllers/v2/scrape-browser.ts:61-83]()

**Key Logic:**
- Validates database authentication configuration and scrape job access via `getScrapeJobAccess` and `readScrapeJobState` [apps/api/src/controllers/v2/scrape-browser.ts:173-198]().
- Supports execution via `executePromptViaBrowserAgent` or code execution via `executeCodeViaBrowserSession` [apps/api/src/controllers/v2/scrape-browser.ts:32-36]().

**Sources:** [apps/api/src/controllers/v2/scrape-browser.ts:61-210]()

---

### POST /v2/browser/:sessionId/execute - Execute Code

Executes code within an active browser session.

**Request Schema (`browserExecuteRequestSchema`):**

```typescript
const browserExecuteRequestSchema = z.object({
  code: z
    .string()
    .min(1)
    .refine(
      value => Buffer.byteLength(value, "utf8") <= 100_000,
      "Code must not exceed 100,000 UTF-8 bytes.",
    ),
  language: z.enum(["python", "node", "bash"]).default("node"),
  timeout: z.number().int().min(1).max(300).default(30),
  origin: z.string().optional(),
});
```

[apps/api/src/controllers/v2/browser.ts:75-86]()

**Controller Implementation (`browserExecuteController`):**
- Validates session existence and status (`destroyed` sessions return status `410`) [apps/api/src/controllers/v2/browser.ts:182-185]().
- Executes code via `executeHangarBrowser` and logs session activity using `enqueueBrowserSessionActivity` [apps/api/src/controllers/v2/browser.ts:190-199]().

**Sources:** [apps/api/src/controllers/v2/browser.ts:170-211]()

---

### Database Schema for Browser Sessions

Browser sessions and activities are tracked in PostgreSQL via Drizzle schema definitions.

**Table: `browser_sessions`**
- `id`: `uuid` (Primary Key)
- `zero_data_retention`: `boolean`
- `team_id`: `text`
- `browser_id`: `text` (Hangar browser id)
- `cdp_url`, `cdp_path`, `cdp_interactive_path`: `text`
- `status`: `text` (`active`, `destroyed`, `error`)
- `ttl_total`, `ttl_without_activity`: `integer`
- `credits_used`: `integer`
- `profile_name`: `text`

**Table: `browser_session_activities`**
- `id`: `bigint`
- `team_id`, `session_id`: `text`
- `language`: `text`
- `timeout`, `exit_code`: `integer`
- `killed`: `boolean`

**Sources:** [apps/api/src/db/schema/public.ts:102-140]()

---

## SDK Integration and HTTP Requests

Browser session endpoints can be invoked directly using HTTP or via client SDKs as defined in request catalogs.

**HTTP Request Example (`browser.requests.http`):**
```http
POST {{baseUrl}}/v2/browser HTTP/1.1
Authorization: Bearer {{$dotenv TEST_API_KEY}}
content-type: application/json

{
  "ttl": 600,
  "activityTtl": 120,
  "streamWebView": false
}
```
[apps/api/requests/v2/browser.requests.http:12-21]()

**Sources:** [apps/api/requests/v2/browser.requests.http:1-114]()

---

# Page: Request and Response Schemas

# Request and Response Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v1/types-validation.test.ts](apps/api/src/__tests__/snips/v1/types-validation.test.ts)
- [apps/api/src/__tests__/snips/v2/types-validation.test.ts](apps/api/src/__tests__/snips/v2/types-validation.test.ts)
- [apps/api/src/controllers/v1/extract.ts](apps/api/src/controllers/v1/extract.ts)
- [apps/api/src/controllers/v1/map.ts](apps/api/src/controllers/v1/map.ts)
- [apps/api/src/controllers/v1/types.ts](apps/api/src/controllers/v1/types.ts)
- [apps/api/src/controllers/v2/agent.ts](apps/api/src/controllers/v2/agent.ts)
- [apps/api/src/controllers/v2/extract.ts](apps/api/src/controllers/v2/extract.ts)
- [apps/api/src/controllers/v2/map.ts](apps/api/src/controllers/v2/map.ts)
- [apps/api/src/controllers/v2/types.ts](apps/api/src/controllers/v2/types.ts)
- [apps/api/src/lib/crawl-regex.ts](apps/api/src/lib/crawl-regex.ts)
- [apps/api/src/lib/openai-strict-schema.test.ts](apps/api/src/lib/openai-strict-schema.test.ts)
- [apps/api/src/lib/openai-strict-schema.ts](apps/api/src/lib/openai-strict-schema.ts)
- [apps/api/src/lib/request-credits-store.test.ts](apps/api/src/lib/request-credits-store.test.ts)
- [apps/api/src/lib/request-credits-store.ts](apps/api/src/lib/request-credits-store.ts)
- [apps/api/src/lib/robots-txt.ts](apps/api/src/lib/robots-txt.ts)
- [apps/api/src/scraper/crawler/sitemap.ts](apps/api/src/scraper/crawler/sitemap.ts)
- [apps/js-sdk/firecrawl/src/index.ts](apps/js-sdk/firecrawl/src/index.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/agent.ts](apps/js-sdk/firecrawl/src/v2/methods/agent.ts)
- [apps/python-sdk/firecrawl/v2/methods/agent.py](apps/python-sdk/firecrawl/v2/methods/agent.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/agent.py](apps/python-sdk/firecrawl/v2/methods/aio/agent.py)

</details>



This page documents the core data types, schemas, and validation logic used throughout the Firecrawl API. These schemas define the structure of requests, responses, and configuration options for all API endpoints.

Firecrawl uses [Zod](https://github.com/colinhacks/zod) for runtime schema validation and type inference. The type system is organized into major API versions (v0, v1, and v2) with distinct schemas and validation rules. Primary schema definitions are in [apps/api/src/controllers/v1/types.ts]() and [apps/api/src/controllers/v2/types.ts]().

## Overview

Key characteristics of the schema system:
- **Runtime validation**: All incoming requests are validated against Zod schemas before processing, such as in `extractController` [apps/api/src/controllers/v1/extract.ts:111-118]() and [apps/api/src/controllers/v2/extract.ts:35-41]().
- **Type safety**: TypeScript types are automatically inferred from Zod schemas using `z.infer<>`.
- **Schema normalization**: OpenAI-compatible JSON schemas undergo normalization via `normalizeSchemaForOpenAI` to handle strict LLM requirements [apps/api/src/controllers/v2/types.ts:109-196]().
- **Strict validation**: v2 uses strict validation wrappers to catch unrecognized keys and provide helpful error messages [apps/api/src/controllers/v2/types.ts:95-107]().
- **Preprocessing**: URLs, formats, and other fields undergo preprocessing (e.g., protocol normalization via `.overwrite()`) before validation [apps/api/src/controllers/v2/types.ts:43-68]().

Sources: [apps/api/src/controllers/v1/types.ts:48-97](), [apps/api/src/controllers/v2/types.ts:43-107](), [apps/api/src/controllers/v1/extract.ts:111-118]()

## Core Document Type

The `Document` type represents the output of any scraping operation. It contains the extracted content in multiple formats along with metadata about the scrape.

### Document Structure

```typescript
Document = {
  // Content formats
  markdown?: string;
  html?: string;
  rawHtml?: string;
  links?: string[];
  images?: string[];
  screenshot?: string;
  json?: any;     // Structured extraction result
  summary?: string;
  branding?: BrandingProfile;
  
  // Metadata
  metadata: {
    title?: string;
    description?: string;
    language?: string;
    url?: string;
    sourceURL?: string;
    statusCode: number;
    error?: string;
  };
}
```

Sources: [apps/api/src/controllers/v2/types.ts:1-100]()

## Format System

Formats define what content types to extract from a page.

### v1 Format Strings
In v1, formats are simple strings defined in the `Format` type: `markdown`, `html`, `rawHtml`, `links`, `screenshot`, `screenshot@fullPage`, `extract`, `json`, `summary`, `changeTracking`, `branding`, `product`, `menu` [apps/api/src/controllers/v1/types.ts:32-46]().

### v2 Format Objects
v2 introduces format objects which allow per-format configuration and preprocessing.

Sources: [apps/api/src/controllers/v1/types.ts:32-46](), [apps/api/src/controllers/v2/types.ts:1-100]()

## Request and Response Schemas

### Scrape Endpoint

**Request Schema (v2)**:
Validated via `scrapeRequestSchema` [apps/api/src/__tests__/snips/v2/types-validation.test.ts:10-10](), supporting `url`, `formats`, `onlyMainContent`, `timeout`, `waitFor`, `actions`, and `location`.

Sources: [apps/api/src/__tests__/snips/v2/types-validation.test.ts:10-18]()

### Extract Endpoint

The Extract endpoint performs LLM-based structured data extraction.

**Validation Logic**:
- Validated via `extractRequestSchema` [apps/api/src/__tests__/snips/v2/types-validation.test.ts:13-13]().
- Handled in controllers such as `extractController` [apps/api/src/controllers/v1/extract.ts:111-118]() and [apps/api/src/controllers/v2/extract.ts:35-41]().
- JSON Schema is normalized for OpenAI compatibility via `normalizeSchemaForOpenAI` [apps/api/src/controllers/v2/types.ts:109-196]().

Sources: [apps/api/src/controllers/v1/extract.ts:111-118](), [apps/api/src/controllers/v2/extract.ts:35-41](), [apps/api/src/controllers/v2/types.ts:109-196]()

### Map Endpoint

Map discovery requests are parsed via `mapRequestSchema` [apps/api/src/controllers/v2/types.ts:3-3]() and processed in `mapController` [apps/api/src/controllers/v2/map.ts:32-35]() and `getMapResults` [apps/api/src/controllers/v1/map.ts:90-134]().

Diagram: Natural Language Space to Code Entity Space Bridge for Map Discovery
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_REQ["User Map Request"] --> NL_EXEC["URL Discovery & Sitemap Parsing"]
        NL_EXEC --> NL_RES["Discovered Links Array"]
    end

    subgraph "CodeEntitySpace"
        CE_REQ["mapRequestSchema in apps/api/src/controllers/v2/types.ts"] --> CE_CTRL["mapController in apps/api/src/controllers/v2/map.ts"]
        CE_CTRL --> CE_UTIL["getMapResults in apps/api/src/controllers/v1/map.ts"]
        CE_UTIL --> CE_ENGINE["fireEngineMap in apps/api/src/search/fireEngine.ts"]
    end

    NL_REQ -.-> CE_REQ
    NL_EXEC -.-> CE_CTRL
    NL_EXEC -.-> CE_UTIL
    NL_RES -.-> CE_ENGINE
```
Sources: [apps/api/src/controllers/v2/types.ts:3-3](), [apps/api/src/controllers/v2/map.ts:32-35](), [apps/api/src/controllers/v1/map.ts:90-134]()

### Agent Endpoint

The Agent endpoint handles autonomous agent execution runs. Requests are validated using `agentRequestSchema` [apps/api/src/controllers/v2/types.ts:8-8]() inside `agentController` [apps/api/src/controllers/v2/agent.ts:26-29](). Payload preparation for client SDKs is handled by `prepareAgentPayload` [apps/js-sdk/firecrawl/src/v2/methods/agent.ts:7-24]().

Diagram: Natural Language Space to Code Entity Space Bridge for Agent System
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AG_NL_REQ["Start Autonomous Agent Run"] --> AG_NL_STATUS["Poll Agent Status & Threads"]
        AG_NL_STATUS --> AG_NL_RES["Agent Snapshot & Trace Result"]
    end

    subgraph "CodeEntitySpace"
        AG_CE_REQ["agentRequestSchema in apps/api/src/controllers/v2/types.ts"] --> AG_CE_CTRL["agentController in apps/api/src/controllers/v2/agent.ts"]
        AG_CE_CTRL --> AG_CE_PREP["prepareAgentPayload in apps/js-sdk/firecrawl/src/v2/methods/agent.ts"]
        AG_CE_PREP --> AG_CE_STATUS["getAgentStatus in apps/js-sdk/firecrawl/src/v2/methods/agent.ts"]
    end

    AG_NL_REQ -.-> AG_CE_REQ
    AG_NL_REQ -.-> AG_CE_CTRL
    AG_NL_STATUS -.-> AG_CE_PREP
    AG_NL_STATUS -.-> AG_CE_STATUS
```
Sources: [apps/api/src/controllers/v2/types.ts:8-8](), [apps/api/src/controllers/v2/agent.ts:26-29](), [apps/js-sdk/firecrawl/src/v2/methods/agent.ts:7-24]()

## JSON Schema Normalization

OpenAI has strict requirements for JSON schemas used in structured extraction. Firecrawl normalizes schemas to ensure compatibility.

**Normalization Rules**:
1. **Remove `additionalProperties`**: Deleted if `properties` is present [apps/api/src/controllers/v2/types.ts:158-164]().
2. **Filter `required`**: Ensures required fields actually exist in `properties` [apps/api/src/controllers/v2/types.ts:166-187]().
3. **Handle `$ref`**: Preserves recursive references for OpenAI compatibility [apps/api/src/controllers/v2/types.ts:128-130]().
4. **Validation**: Rejects object types with no properties but `additionalProperties: true` [apps/api/src/controllers/v1/types.ts:175-182]().

Sources: [apps/api/src/controllers/v2/types.ts:109-196](), [apps/api/src/controllers/v1/types.ts:104-193]()

---

# Page: Job Status and Monitoring

# Job Status and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/crawl.test.ts](apps/api/src/__tests__/snips/v2/crawl.test.ts)
- [apps/api/src/controllers/v0/crawl-status.ts](apps/api/src/controllers/v0/crawl-status.ts)
- [apps/api/src/controllers/v1/crawl-status-ws.ts](apps/api/src/controllers/v1/crawl-status-ws.ts)
- [apps/api/src/controllers/v1/crawl-status.ts](apps/api/src/controllers/v1/crawl-status.ts)
- [apps/api/src/controllers/v1/scrape-status.ts](apps/api/src/controllers/v1/scrape-status.ts)
- [apps/api/src/controllers/v2/crawl-status.ts](apps/api/src/controllers/v2/crawl-status.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/lib/concurrency-limit.ts](apps/api/src/lib/concurrency-limit.ts)
- [apps/api/src/scraper/scrapeURL/transformers/diff.ts](apps/api/src/scraper/scrapeURL/transformers/diff.ts)
- [apps/api/src/services/queue-jobs.ts](apps/api/src/services/queue-jobs.ts)
- [apps/api/src/services/queue-service.ts](apps/api/src/services/queue-service.ts)
- [apps/api/src/services/queue-worker.ts](apps/api/src/services/queue-worker.ts)
- [apps/api/src/services/worker/crawl-logic.test.ts](apps/api/src/services/worker/crawl-logic.test.ts)
- [apps/api/src/services/worker/crawl-logic.ts](apps/api/src/services/worker/crawl-logic.ts)

</details>



This page documents the implementation and architecture of job status tracking, WebSocket streaming, error handling, and job lifecycle states in Firecrawl. It covers REST status endpoints across API versions, real-time updates via WebSockets, multi-tier status storage (Redis, PostgreSQL, GCS), and job expiry/cleanup mechanics.

For information about creating jobs, see [API Reference](#4). For details on queue and worker systems that execute these jobs, see [Queue and Worker System](#3.2).

---

## Job Lifecycle States

Jobs in Firecrawl progress through a series of states from creation to completion. The state model depends on whether the job is synchronous or asynchronous:

### State Definitions

| State | Description | Applies To |
|-------|-------------|------------|
| `active` | Job is currently being processed by a worker | All async jobs |
| `queued` | Job is waiting to be picked up by a worker | All async jobs |
| `backlogged` | Job is in the concurrency limit queue, waiting for capacity | All async jobs |
| `completed` | Job finished successfully | All jobs |
| `failed` | Job encountered an error and stopped | All jobs |
| `cancelled` | Job was cancelled by user or system | All jobs |
| `scraping` | Crawl is in progress (combines active + queued) | Crawls only |

**State Transition Diagram**

```mermaid
stateDiagram-v2
    [*] --> backlogged: "Job created with concurrency limit reached"
    [*] --> queued: "Job created with capacity available"
    backlogged --> queued: "Concurrency slot freed"
    queued --> active: "Worker picks up job"
    active --> completed: "Success"
    active --> failed: "Error"
    queued --> cancelled: "User cancels"
    active --> cancelled: "User cancels"
    backlogged --> cancelled: "User cancels"
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
```

**Sources:** [apps/api/src/services/worker/nuq.ts:24-27](), [apps/api/src/controllers/v1/crawl-status.ts:212-234](), [apps/api/src/services/queue-jobs.ts:82-98]()

---

## Status Retrieval Methods

Firecrawl provides multiple mechanisms for retrieving job status: REST endpoints for polling across v0, v1, and v2 APIs, and WebSocket connections for real-time streaming updates.

### REST Status Endpoints

**Endpoint Structure by API Version**

| Version | Endpoint Pattern | Job Types |
|---------|------------------|-----------|
| v0 | `GET /v0/crawl/:jobId` | Crawl |
| v1 | `GET /v1/crawl/:jobId` | Crawl / Batch scrape |
| v1 | `GET /v1/scrape/:jobId` | Single Scrape |
| v1 | `GET /v1/extract/:jobId` | Extract |
| v2 | `GET /v2/crawl/:jobId` | Crawl / Batch scrape |
| v2 | `GET /v2/extract/:jobId` | Extract / Agent |

**Query Parameters**

```
?skip=<number>     # Offset for pagination (default: 0)
?limit=<number>    # Max results per page (default: 10)
```

**Response Schema (v1/v2 Crawl)**

```typescript
{
  success: boolean,
  status: "scraping" | "completed" | "cancelled" | "failed",
  completed: number,      // Count of completed jobs
  total: number,          // Total job count
  creditsUsed: number,    // Credits billed
  expiresAt: string,      // ISO 8601 expiry time
  data: Document[],       // Array of scraped documents
  next?: string           // URL for next page of results
}
```

**Sources:** [apps/api/src/controllers/v1/crawl-status.ts:167-178](), [apps/api/src/controllers/v2/crawl-status.ts:179-198](), [apps/api/src/controllers/v1/extract-status.ts:29-125](), [apps/api/src/controllers/v0/crawl-status.ts:151]()

### WebSocket Status Streaming

WebSocket connections provide real-time updates as jobs progress, eliminating the need for polling loops in clients.

**Connection Endpoint (v1 only)**

```
WS /v1/crawl/:jobId/stream
```

**Message Types Flow**

```mermaid
graph LR
    Connect["Client Connects"] --> Catchup["type: catchup<br/>(full status)"]
    Catchup --> Doc1["type: document<br/>(new result)"]
    Doc1 --> Doc2["type: document<br/>(new result)"]
    Doc2 --> DocN["type: document<br/>(new result)"]
    DocN --> Done["type: done<br/>(job complete)"]
    
    Connect --> Error["type: error<br/>(auth/permission error)"]
```

**Connection Lifecycle & Implementation**
The WebSocket implementation in `crawlStatusWS` (`[apps/api/src/controllers/v1/crawl-status-ws.ts:60-167]()`) establishes a polling loop that periodically inspects `scrapeQueue` via `getJobsWithStatuses` for newly completed or failed jobs, streaming them immediately to the client as `document` messages. High-level status aggregates are verified using `getCrawlJobs` and team concurrency limit state (`[apps/api/src/controllers/v1/crawl-status-ws.ts:76-111]`).

**Sources:** [apps/api/src/controllers/v1/crawl-status-ws.ts:60-167](), [apps/api/src/controllers/v1/crawl-status-ws.ts:89-93]()

---

## Status Tracking Architecture

Job status is coordinated across multiple backends (Redis, PostgreSQL, and Google Cloud Storage) to decouple hot execution state from long-term persistence.

**Multi-Tier Status Storage**

```mermaid
graph TB
    subgraph "Job Status Query"
        StatusAPI["crawlStatusController<br/>(apps/api/src/controllers/v1/crawl-status.ts)"]
    end
    
    subgraph "Storage Tiers"
        NuQ["NuQ Queue / Redis<br/>scrapeQueue / crawlGroup"]
        GCS["GCS Bucket<br/>getJobFromGCS"]
        Postgres["PostgreSQL / Drizzle<br/>scrapes table"]
    end
    
    subgraph "Status Resolution Functions"
        Group["crawlGroup.getGroup(jobId)"]
        Stats["scrapeQueue.getGroupNumericStats(jobId)"]
        Jobs["getJobs(ids)"]
        Credits["readRequestCredits(jobId)"]
    end
    
    StatusAPI --> Group
    StatusAPI --> Stats
    StatusAPI --> Jobs
    StatusAPI --> Credits
    
    Group --> NuQ
    Stats --> NuQ
    Jobs --> NuQ
    Jobs --> GCS
    Jobs --> Postgres
    Credits --> Postgres
```

**Sources:** [apps/api/src/controllers/v1/crawl-status.ts:179-201](), [apps/api/src/controllers/v2/crawl-status.ts:200-222](), [apps/api/src/lib/gcs-jobs.ts:20-25]()

### PseudoJob Type

Status endpoints unify data from diverse sources into a standard `PseudoJob` type structure:

```typescript
export type PseudoJob<T> = {
  id: string;
  status: NuQJobStatus;
  returnvalue: T | null;
  timestamp: number;
  data: {
    scrapeOptions: any;
    teamId?: string;
  };
  failedReason?: string;
};
```

**PseudoJob Resolution Logic**
The `getJob` function (`[apps/api/src/controllers/v1/crawl-status.ts:45-91]()`) queries active job queues and fallback storage tiers concurrently:
1. `scrapeQueue.getJob(id)`: Fetches active or recently completed job states from Redis/NuQ.
2. `readScrapeJobState(id)`: Reads persisted scrape status from Bigtable/state storage.
3. `getJobFromGCS(id)`: Retrieves large payload results from Google Cloud Storage if configured.

**Sources:** [apps/api/src/controllers/v1/crawl-status.ts:45-91](), [apps/api/src/controllers/v2/crawl-status.ts:48-100]()

---

## Result Retrieval, Diffing, and Storage

### Data Retention and Zero Data Retention (ZDR)
Firecrawl supports Zero Data Retention (`zeroDataRetention`). When enabled for a team, individual result blobs are not persisted in long-term storage past job finalization. In the legacy `v0` API, ZDR is unsupported and requests fail with a `400` status code (`[apps/api/src/controllers/v0/crawl-status.ts:112-117]()`).

### Change Tracking and Diffing
URL change detection is powered by the `deriveDiff` transformer (`[apps/api/src/scraper/scrapeURL/transformers/diff.ts:73-207]()`), which queries previous job artifacts via `changeTrackingGetLastScrape` and `getJobFromGCS` to generate `git-diff` textual representations or structured JSON comparisons.

### Extract Job Status
Extract jobs track execution phases (`MAP`, `SCRAPE`, `EXTRACT`) through specialized Redis storage keys and maintain TTLs up to 24 hours (`[apps/api/src/lib/extract/extract-redis.ts:5-14]()`).

**Sources:** [apps/api/src/controllers/v0/crawl-status.ts:112-117](), [apps/api/src/scraper/scrapeURL/transformers/diff.ts:73-207](), [apps/api/src/lib/extract/extract-redis.ts:5-14]()

---

## Job Expiry and Cleanup

Completed jobs and associated queue entries expire according to configured retention windows:
- **BullMQ Default TTL:** Completed and failed jobs are retained for ~25 hours (`90000` seconds) (`[apps/api/src/services/queue-service.ts:45-50]()`).
- **Extract Metadata:** Stored in Redis with a 6-hour TTL (`[apps/api/src/lib/extract/extract-redis.ts:47]()`).
- **Billing Queue:** Completed items expire after 1 minute; failed items after 1 hour (`[apps/api/src/services/queue-service.ts:83-88]()`).

**Sources:** [apps/api/src/services/queue-service.ts:45-90](), [apps/api/src/lib/extract/extract-redis.ts:47]()

---

## Error Handling and Status Codes

Status APIs return standard HTTP status codes mapped to operational states:

| Code | Condition |
|------|-----------|
| `200` | Job found; status/data returned successfully. |
| `400` | Invalid Job ID format or ZDR policy violation. |
| `403` | Unauthorized access attempt to another team's job. |
| `404` | Job not found in Redis, GCS, or PostgreSQL. |
| `429` | Queue capacity limit exceeded during job ingestion. |

**Failed Kickoff Management**
If a crawl encounters an unrecoverable failure during initialization (such as queue exhaustion), `getCrawlError` captures the reason (`[apps/api/src/controllers/v1/crawl-status.ts:195-224]()`). If 0 jobs are present and an initialization error exists, the overarching status resolves to `failed`.

**Sources:** [apps/api/src/controllers/v1/crawl-status.ts:195-224](), [apps/api/src/controllers/v2/crawl-status.ts:219-227]()

---

## Code Entity Mapping

The diagram below connects natural language concepts to their concrete code implementations:

```mermaid
graph TD
    subgraph "Natural Language Space"
        CrawlStatus["Check Crawl Progress"]
        ScrapeResult["Retrieve Scraped Payload"]
        JobError["Identify Failure Reason"]
        ExtractStep["Track Extraction Status"]
    end

    subgraph "Code Entity Space"
        CS_Controller["crawlStatusController<br/>(apps/api/src/controllers/v1/crawl-status.ts)"]
        ES_Controller["extractStatusController<br/>(apps/api/src/controllers/v1/extract-status.ts)"]
        G_Job["getJob / getJobs<br/>(apps/api/src/controllers/v1/crawl-status.ts)"]
        REDIS_C["getCrawl / getCrawlError<br/>(apps/api/src/lib/crawl-redis.ts)"]
        REDIS_E["getExtract / getExtractResult<br/>(apps/api/src/lib/extract/extract-redis.ts)"]
        NUQ_R["scrapeQueue / crawlGroup<br/>(apps/api/src/services/worker/nuq-router.ts)"]
        GCS_J["getJobFromGCS<br/>(apps/api/src/lib/gcs-jobs.ts)"]
    end

    CrawlStatus --> CS_Controller
    CS_Controller --> REDIS_C
    CS_Controller --> NUQ_R
    
    ScrapeResult --> G_Job
    G_Job --> GCS_J
    G_Job --> NUQ_R
    
    JobError --> G_Job
    G_Job --> REDIS_C

    ExtractStep --> ES_Controller
    ES_Controller --> REDIS_E
```

**Sources:** [apps/api/src/controllers/v1/crawl-status.ts:1-165](), [apps/api/src/lib/crawl-redis.ts:8-17](), [apps/api/src/services/worker/nuq-router.ts:27-32](), [apps/api/src/lib/extract/extract-redis.ts:5-14]()

---

# Page: Client SDKs

# Client SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/js-sdk/firecrawl/README.md](apps/js-sdk/firecrawl/README.md)
- [apps/js-sdk/firecrawl/package.json](apps/js-sdk/firecrawl/package.json)
- [apps/js-sdk/firecrawl/src/v2/client.ts](apps/js-sdk/firecrawl/src/v2/client.ts)
- [apps/js-sdk/firecrawl/src/v2/types.ts](apps/js-sdk/firecrawl/src/v2/types.ts)
- [apps/python-sdk/README.md](apps/python-sdk/README.md)
- [apps/python-sdk/firecrawl/__init__.py](apps/python-sdk/firecrawl/__init__.py)
- [apps/python-sdk/firecrawl/client.py](apps/python-sdk/firecrawl/client.py)
- [apps/python-sdk/firecrawl/types.py](apps/python-sdk/firecrawl/types.py)
- [apps/python-sdk/firecrawl/v2/client.py](apps/python-sdk/firecrawl/v2/client.py)
- [apps/python-sdk/firecrawl/v2/client_async.py](apps/python-sdk/firecrawl/v2/client_async.py)
- [apps/python-sdk/firecrawl/v2/types.py](apps/python-sdk/firecrawl/v2/types.py)

</details>



This document provides a high-level overview of Firecrawl's official client SDKs, their architectural roles in wrapping the REST API, version support strategies, and shared interaction patterns. 

For comprehensive implementation details, advanced usage, and language-specific architecture, refer to the child pages:
- [JavaScript/TypeScript SDK](#5.1)
- [Python SDK](#5.2)
- [SDK Common Patterns](#5.3)
- [Additional Language SDKs](#5.4)

Sources:
- [apps/js-sdk/firecrawl/package.json:1-35]()
- [apps/python-sdk/firecrawl/__init__.py:1-45]()

---

## Overview

Firecrawl provides official SDKs for JavaScript/TypeScript (`@mendable/firecrawl-js`) [apps/js-sdk/firecrawl/package.json:2-3]() and Python (`firecrawl-py`) [apps/python-sdk/README.md:1-11](), alongside a CLI and various community-supported libraries. These SDKs abstract HTTP transport, authentication, payload serialization, and job polling into idiomatic programming interfaces.

| SDK | Package Name | Primary Module / Class | Source Citation |
|---|---|---|---|
| JavaScript/TypeScript | `@mendable/firecrawl-js` | `Firecrawl` / `FirecrawlClient` | [apps/js-sdk/firecrawl/package.json:2-3]() |
| Python | `firecrawl-py` | `Firecrawl` / `AsyncFirecrawlClient` | [apps/python-sdk/firecrawl/__init__.py:9-11]() |

Sources:
- [apps/js-sdk/firecrawl/package.json:2-3]()
- [apps/python-sdk/firecrawl/__init__.py:9-11]()

---

## SDK Architecture & System Boundaries

The SDKs serve as the client-side bridge between user applications and the Firecrawl API gateway. They manage request signing, retry logic, and structured data validation.

```mermaid
graph TB
    subgraph "Natural Language Space: Client Layer"
    UserApp["User Application"]
    end

    subgraph "Code Entity Space: JS SDK"
    JSClient["FirecrawlClient<br/>apps/js-sdk/firecrawl/src/v2/client.ts"]
    JSHttp["HttpClient<br/>apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts"]
    end

    subgraph "Code Entity Space: Python SDK"
    PyClient["FirecrawlClient<br/>apps/python-sdk/firecrawl/v2/client.py"]
    PyAsyncClient["AsyncFirecrawlClient<br/>apps/python-sdk/firecrawl/v2/client_async.py"]
    PyHttp["HttpClient<br/>apps/python-sdk/firecrawl/v2/utils/http_client.py"]
    end

    subgraph "Natural Language Space: API Gateway"
    APIGateway["API Gateway<br/>/v2/scrape, /v2/crawl"]
    end

    UserApp --> JSClient
    UserApp --> PyClient
    UserApp --> PyAsyncClient
    
    JSClient --> JSHttp
    PyClient --> PyHttp
    PyAsyncClient --> PyHttp
    
    JSHttp --> APIGateway
    PyHttp --> APIGateway
```
*Figure 1: Client SDK Architecture bridging user applications to the API gateway.*

Sources:
- [apps/js-sdk/firecrawl/src/v2/client.ts:142-172]()
- [apps/python-sdk/firecrawl/v2/client.py:106-161]()
- [apps/python-sdk/firecrawl/v2/client_async.py:100-134]()

---

## JavaScript/TypeScript SDK

The JavaScript SDK is packaged as `@mendable/firecrawl-js` and targets Node.js environments (>=22.0.0) [apps/js-sdk/firecrawl/package.json:2-74](). It provides type safety using `zod` schemas and exposes both a modern v2 client interface and a v1 compatibility layer [apps/js-sdk/firecrawl/package.json:28-34]().

For detailed coverage of the JS SDK architecture, client methods, the `Watcher` class, and build setup, see [JavaScript/TypeScript SDK](#5.1).

Sources:
- [apps/js-sdk/firecrawl/package.json:2-74]()

---

## Python SDK

The Python SDK (`firecrawl-py`) supports both synchronous workflows via `Firecrawl` [apps/python-sdk/firecrawl/__init__.py:9]() and asynchronous workflows via `AsyncFirecrawlClient` [apps/python-sdk/firecrawl/v2/client_async.py:100](). It utilizes `pydantic` for request option validation and document metadata parsing [apps/python-sdk/firecrawl/v2/types.py:16-23]().

For detailed class definitions, method modules, asyncio patterns, and file parsing workflows, see [Python SDK](#5.2).

Sources:
- [apps/python-sdk/firecrawl/__init__.py:9-11]()
- [apps/python-sdk/firecrawl/v2/types.py:16-23]()
- [apps/python-sdk/firecrawl/v2/client_async.py:100-134]()

---

## SDK Common Patterns

Both official SDKs share consistent idioms for interacting with long-running jobs, error handling, and payload configurations.

```mermaid
graph TB
    subgraph "Natural Language Space: Interaction Pattern"
    StartOp["Initialize Operation<br/>scrape() / start_crawl()"]
    PollLoop["Job Polling / Watcher<br/>crawl() waiter"]
    ErrorHandling["Exception Handling<br/>FirecrawlError / Timeout"]
    end

    subgraph "Code Entity Space: Implementation"
    MethodScrape["scrape() / crawl()<br/>apps/python-sdk/firecrawl/v2/client.py"]
    AsyncWatcher["AsyncWatcher<br/>apps/python-sdk/firecrawl/v2/watcher_async.py"]
    ErrorHandlerModule["error_handler.py<br/>apps/python-sdk/firecrawl/v2/utils/error_handler.py"]
    end

    StartOp --> MethodScrape
    PollLoop --> AsyncWatcher
    ErrorHandling --> ErrorHandlerModule
```
*Figure 2: Common SDK execution and error handling flow mapping.*

For details on job polling, retry logic, error classification, and format selections, see [SDK Common Patterns](#5.3).

Sources:
- [apps/python-sdk/firecrawl/v2/client.py:106-195]()
- [apps/python-sdk/firecrawl/__init__.py:22-35]()

---

## Additional Language SDKs

Beyond JavaScript and Python, Firecrawl supports or interacts with various community and secondary language integrations across the ecosystem.

For details on Rust, Go, Ruby, Java, PHP, Elixir, and .NET client integrations and usage patterns, see [Additional Language SDKs](#5.4).

Sources:
- [apps/js-sdk/firecrawl/package.json:1-35]()
- [apps/python-sdk/README.md:1-20]()

---

# Page: JavaScript/TypeScript SDK

# JavaScript/TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/js-sdk/firecrawl/README.md](apps/js-sdk/firecrawl/README.md)
- [apps/js-sdk/firecrawl/package.json](apps/js-sdk/firecrawl/package.json)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v2/crawl-cancel-abort.unit.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v2/crawl-cancel-abort.unit.test.ts)
- [apps/js-sdk/firecrawl/src/types/node-undici.d.ts](apps/js-sdk/firecrawl/src/types/node-undici.d.ts)
- [apps/js-sdk/firecrawl/src/v2/client.ts](apps/js-sdk/firecrawl/src/v2/client.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/batch.ts](apps/js-sdk/firecrawl/src/v2/methods/batch.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/crawl.ts](apps/js-sdk/firecrawl/src/v2/methods/crawl.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/map.ts](apps/js-sdk/firecrawl/src/v2/methods/map.ts)
- [apps/js-sdk/firecrawl/src/v2/types.ts](apps/js-sdk/firecrawl/src/v2/types.ts)
- [apps/js-sdk/firecrawl/src/v2/watcher.ts](apps/js-sdk/firecrawl/src/v2/watcher.ts)
- [apps/js-sdk/firecrawl/tsconfig.json](apps/js-sdk/firecrawl/tsconfig.json)
- [apps/js-sdk/firecrawl/tsup.config.ts](apps/js-sdk/firecrawl/tsup.config.ts)
- [apps/python-sdk/README.md](apps/python-sdk/README.md)
- [apps/python-sdk/firecrawl/__init__.py](apps/python-sdk/firecrawl/__init__.py)
- [apps/python-sdk/firecrawl/client.py](apps/python-sdk/firecrawl/client.py)
- [apps/python-sdk/firecrawl/types.py](apps/python-sdk/firecrawl/types.py)
- [apps/python-sdk/firecrawl/v2/client.py](apps/python-sdk/firecrawl/v2/client.py)
- [apps/python-sdk/firecrawl/v2/client_async.py](apps/python-sdk/firecrawl/v2/client_async.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/map.py](apps/python-sdk/firecrawl/v2/methods/aio/map.py)
- [apps/python-sdk/firecrawl/v2/methods/map.py](apps/python-sdk/firecrawl/v2/methods/map.py)
- [apps/python-sdk/firecrawl/v2/types.py](apps/python-sdk/firecrawl/v2/types.py)

</details>



The JavaScript/TypeScript SDK (`@mendable/firecrawl-js`) provides a typed client library for interacting with the Firecrawl API, supporting web scraping, crawling, web search, extraction, and browser session automation. It requires Node.js >= 22.0.0 and exports both ESM and CommonJS bundles [apps/js-sdk/firecrawl/package.json:1-75]().

## Package Structure and Build Setup

The SDK build system uses `tsup` [apps/js-sdk/firecrawl/package.json:16-16]() configured to target modern Node environments.

- **Entrypoints**: Exports are defined in `package.json`, directing imports to `dist/index.js` (ESM) and `dist/index.cjs` (CommonJS) [apps/js-sdk/firecrawl/package.json:7-13]().
- **Dependencies**: Relies on `axios` for HTTP transport, `zod` for runtime schema validation, `zod-to-json-schema` for transforming Zod schemas into JSON Schema for LLM extraction payloads, and `typescript-event-target` for the event-driven `Watcher` class [apps/js-sdk/firecrawl/package.json:28-34]().
- **Node Engine**: Strictly requires `node >= 22.0.0` [apps/js-sdk/firecrawl/package.json:72-74]().

Sources: [apps/js-sdk/firecrawl/package.json:1-75]()

## Client Architecture and Firecrawl Client

The SDK centers on a unified `Firecrawl` client class that inherits v2 endpoints via `FirecrawlClient` and lazily exposes the v1 legacy compatibility layer.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserApp["User Application"] --> UnifiedClient["Firecrawl Class"]
    end

    subgraph "Code Entity Space"
        UnifiedClient --> V2Client["FirecrawlClient (apps/js-sdk/firecrawl/src/v2/client.ts)"]
        V2Client --> HttpClient["HttpClient (apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts)"]
        V2Client --> ScrapeMethod["scrape() (apps/js-sdk/firecrawl/src/v2/methods/scrape.ts)"]
        V2Client --> CrawlMethod["startCrawl() (apps/js-sdk/firecrawl/src/v2/methods/crawl.ts)"]
        V2Client --> WatcherClass["Watcher (apps/js-sdk/firecrawl/src/v2/watcher.ts)"]
    end

    style UserApp fill:#ffffff,stroke:#333,stroke-width:2px
    style UnifiedClient fill:#ffffff,stroke:#333,stroke-width:2px
    style V2Client fill:#ffffff,stroke:#333,stroke-width:2px
    style HttpClient fill:#ffffff,stroke:#333,stroke-width:2px
    style ScrapeMethod fill:#ffffff,stroke:#333,stroke-width:2px
    style CrawlMethod fill:#ffffff,stroke:#333,stroke-width:2px
    style WatcherClass fill:#ffffff,stroke:#333,stroke-width:2px
```
**Diagram: SDK Architecture Mapping**

- **`FirecrawlClient`**: Implements typed method wrappers for v2 routes including `scrape()`, `crawl()`, `map()`, and `batchScrape()` [apps/js-sdk/firecrawl/src/v2/client.ts:142-207]().
- **`HttpClient`**: Manages Axios instances, injecting authorization headers (when an API key is present) and automatically appending SDK origin attribution to requests [apps/js-sdk/firecrawl/src/v2/client.ts:154-171]().

Sources: [apps/js-sdk/firecrawl/src/v2/client.ts:121-207]()

## v1 Compatibility Layer

The SDK maintains backward compatibility with the v1 API via the `FirecrawlAppV1` class (aliased or exposed under `.v1` on the main client).

- **Legacy Scrape/Crawl**: Exposes methods like `scrapeUrl`, `crawlUrl`, `batchScrapeUrls`, and `mapUrl` conforming to the legacy v1 payload and response schemas.
- **Schema Adaptation**: Utilizes internal helpers to convert v1 options and schemas into compatible representations before hitting the network layer.

Sources: [apps/js-sdk/firecrawl/src/v1/index.ts:1-270]()

## Watcher Class

The `Watcher` class handles real-time job monitoring for asynchronous operations like crawls and batch scrapes, combining WebSocket connections with HTTP polling fallback.

```mermaid
graph TD
    Start["Watcher.start()"] --> CheckWS{"WebSocket Available?"}
    CheckWS -- "Yes" --> ConnectWS["Connect via WebSocket"]
    CheckWS -- "No" --> RunPoll["pollLoop() via HttpClient"]
    
    ConnectWS --> ListenEvents["Attach Message Handlers"]
    ListenEvents --> MsgType{"Event Type"}
    
    MsgType -- "document" --> EmitDoc["emit('document', doc)"]
    MsgType -- "catchup" --> ProcessCatchup["emitDocuments() & Snapshot"]
    MsgType -- "done" --> EmitDone["emit('done', results)"]
    MsgType -- "error" --> FallbackPoll["Fallback to pollLoop()"]
    
    RunPoll --> FetchStatus["getCrawlStatus() / getBatchScrapeStatus()"]
    FetchStatus --> TerminalCheck{"Job Finished?"}
    TerminalCheck -- "No" --> WaitInterval["Wait pollInterval"] --> RunPoll
    TerminalCheck -- "Yes" --> EmitDone

    style Start fill:#ffffff,stroke:#333,stroke-width:2px
    style CheckWS fill:#ffffff,stroke:#333,stroke-width:2px
    style ConnectWS fill:#ffffff,stroke:#333,stroke-width:2px
    style RunPoll fill:#ffffff,stroke:#333,stroke-width:2px
    style ListenEvents fill:#ffffff,stroke:#333,stroke-width:2px
    style MsgType fill:#ffffff,stroke:#333,stroke-width:2px
    style EmitDoc fill:#ffffff,stroke:#333,stroke-width:2px
    style ProcessCatchup fill:#ffffff,stroke:#333,stroke-width:2px
    style EmitDone fill:#ffffff,stroke:#333,stroke-width:2px
    style FallbackPoll fill:#ffffff,stroke:#333,stroke-width:2px
    style FetchStatus fill:#ffffff,stroke:#333,stroke-width:2px
    style TerminalCheck fill:#ffffff,stroke:#333,stroke-width:2px
    style WaitInterval fill:#ffffff,stroke:#333,stroke-width:2px
```
Query: **Watcher Implementation Flow**

- **WebSocket Fallback**: Automatically falls back to HTTP polling via `getCrawlStatus` [apps/js-sdk/firecrawl/src/v2/methods/crawl.ts:65-108]() if WebSocket connection fails or is unsupported.
- **Deduplication**: Tracks emitted document keys to avoid duplicate event dispatches.

Sources: [apps/js-sdk/firecrawl/src/v2/methods/crawl.ts:65-108](), [apps/js-sdk/firecrawl/src/v2/watcher.ts:1-220]()

## Type Definitions and Validation

The SDK relies on Zod definitions to validate input parameters and infer TypeScript return types.

- **`ScrapeOptions`**: Strongly types formats (`markdown`, `html`, `json`, `screenshot`, etc.), actions, proxies, and parsers [apps/js-sdk/firecrawl/src/v2/types.ts:254-277]().
- **`Document`**: Defines the standardized output schema containing markdown, HTML, metadata, and strongly-typed `json` extractions inferred from user-supplied Zod schemas.

Sources: [apps/js-sdk/firecrawl/src/v2/types.ts:1-300]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/js-sdk/firecrawl/src/__tests__/unit/v2/search-developer.unit.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v2/search-developer.unit.test.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/search.ts](apps/js-sdk/firecrawl/src/v2/methods/search.ts)
- [apps/python-sdk/firecrawl/__tests__/e2e/v2/test_crawl.py](apps/python-sdk/firecrawl/__tests__/e2e/v2/test_crawl.py)
- [apps/python-sdk/firecrawl/__tests__/unit/v2/methods/aio/test_aio_search_request_preparation.py](apps/python-sdk/firecrawl/__tests__/unit/v2/methods/aio/test_aio_search_request_preparation.py)
- [apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_parse_request_preparation.py](apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_parse_request_preparation.py)
- [apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_scrape_errors.py](apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_scrape_errors.py)
- [apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_search_request_preparation.py](apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_search_request_preparation.py)
- [apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_search_response.py](apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_search_response.py)
- [apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_search_validation.py](apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_search_validation.py)
- [apps/python-sdk/firecrawl/__tests__/unit/v2/utils/test_validation.py](apps/python-sdk/firecrawl/__tests__/unit/v2/utils/test_validation.py)
- [apps/python-sdk/firecrawl/v2/__init__.py](apps/python-sdk/firecrawl/v2/__init__.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/batch.py](apps/python-sdk/firecrawl/v2/methods/aio/batch.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/crawl.py](apps/python-sdk/firecrawl/v2/methods/aio/crawl.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/monitor.py](apps/python-sdk/firecrawl/v2/methods/aio/monitor.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/scrape.py](apps/python-sdk/firecrawl/v2/methods/aio/scrape.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/search.py](apps/python-sdk/firecrawl/v2/methods/aio/search.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/usage.py](apps/python-sdk/firecrawl/v2/methods/aio/usage.py)
- [apps/python-sdk/firecrawl/v2/methods/batch.py](apps/python-sdk/firecrawl/v2/methods/batch.py)
- [apps/python-sdk/firecrawl/v2/methods/crawl.py](apps/python-sdk/firecrawl/v2/methods/crawl.py)
- [apps/python-sdk/firecrawl/v2/methods/monitor.py](apps/python-sdk/firecrawl/v2/methods/monitor.py)
- [apps/python-sdk/firecrawl/v2/methods/scrape.py](apps/python-sdk/firecrawl/v2/methods/scrape.py)
- [apps/python-sdk/firecrawl/v2/methods/search.py](apps/python-sdk/firecrawl/v2/methods/search.py)
- [apps/python-sdk/firecrawl/v2/methods/usage.py](apps/python-sdk/firecrawl/v2/methods/usage.py)
- [apps/python-sdk/firecrawl/v2/utils/error_handler.py](apps/python-sdk/firecrawl/v2/utils/error_handler.py)
- [apps/python-sdk/firecrawl/v2/utils/validation.py](apps/python-sdk/firecrawl/v2/utils/validation.py)

</details>



The Python SDK provides both synchronous and asynchronous client libraries for interacting with the Firecrawl API. It supports all API operations including scraping, crawling, batch operations, search, map, usage checks, and LLM-powered extraction. The SDK includes v2 clients by default and maintains v1 compatibility through dedicated classes.

For JavaScript/TypeScript SDK documentation, see [JavaScript/TypeScript SDK](). For general SDK patterns shared across all languages, see [SDK Common Patterns]().

**Sources:** [apps/python-sdk/firecrawl/__init__.py:1-89](), [apps/python-sdk/firecrawl/v2/client.py:86-137]()

---

## Package Structure

The Python SDK is organized into distinct modules for v2 and v1 API versions. The top-level `firecrawl` package exports unified clients that proxy to version-specific implementations.

### Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph TopLevel["Top-Level Exports"]
        Init["apps/python-sdk/firecrawl/__init__.py"]
    end
    
    subgraph V2Clients["V2 Clients (Modern)"]
        Firecrawl["Firecrawl"]
        AsyncFirecrawl["AsyncFirecrawl"]
        FirecrawlApp["FirecrawlApp"]
        AsyncFirecrawlApp["AsyncFirecrawlApp"]
        Watcher["Watcher"]
        AsyncWatcher["AsyncWatcher"]
    end
    
    subgraph V1Layer["V1 Compatibility Layer"]
        V1FirecrawlApp["V1FirecrawlApp"]
        AsyncV1FirecrawlApp["AsyncV1FirecrawlApp"]
    end
    
    subgraph SupportingModules["Supporting Logic"]
        ClientModule["apps/python-sdk/firecrawl/v2/client.py"]
        CrawlModule["apps/python-sdk/firecrawl/v2/methods/crawl.py"]
        SearchModule["apps/python-sdk/firecrawl/v2/methods/search.py"]
        BatchModule["apps/python-sdk/firecrawl/v2/methods/batch.py"]
        UsageModule["apps/python-sdk/firecrawl/v2/methods/usage.py"]
    end
    
    Init --> Firecrawl
    Init --> AsyncFirecrawl
    Init --> FirecrawlApp
    Init --> AsyncFirecrawlApp
    Init --> Watcher
    Init --> AsyncWatcher
    Init --> V1FirecrawlApp
    Init --> AsyncV1FirecrawlApp
    
    Firecrawl -.-> ClientModule
    AsyncFirecrawl -.-> ClientModule
    CrawlModule -.-> Firecrawl
    SearchModule -.-> Firecrawl
    BatchModule -.-> Firecrawl
    UsageModule -.-> Firecrawl
```

**Sources:** [apps/python-sdk/firecrawl/__init__.py:9-19](), [apps/python-sdk/firecrawl/client.py:33-114](), [apps/python-sdk/firecrawl/v2/client.py:86-137]()

---

## Client Classes

The SDK exports multiple client classes to support different use cases. The modern v2 implementation uses `Pydantic` for strict type validation of requests and responses.

### Primary V2 Clients

| Class | Definition | Purpose |
|-------|------------|---------|
| `Firecrawl` | [apps/python-sdk/firecrawl/client.py:31-118]() | Default synchronous client with v2 methods |
| `AsyncFirecrawl` | [apps/python-sdk/firecrawl/v2/client_async.py:70-205]() | Default asynchronous client using `aiohttp` and `httpx` |
| `FirecrawlApp` | [apps/python-sdk/firecrawl/__init__.py:9-9]() | Alias to `Firecrawl` |
| `AsyncFirecrawlApp` | [apps/python-sdk/firecrawl/__init__.py:9-9]() | Alias to `AsyncFirecrawl` |

### Supporting Entities

| Class | Definition | Purpose |
|-------|------------|---------|
| `Watcher` | [apps/python-sdk/firecrawl/v2/watcher.py:1-20]() | Sync job status polling and terminal state detection |
| `AsyncWatcher` | [apps/python-sdk/firecrawl/v2/watcher_async.py:1-20]() | Async job status polling using `asyncio` |
| `HttpClient` | [apps/python-sdk/firecrawl/v2/utils/http_client.py:1-20]() | Internal wrapper for `requests` with retry logic |
| `AsyncHttpClient` | [apps/python-sdk/firecrawl/v2/utils/http_client_async.py:1-20]() | Internal wrapper for `aiohttp` async HTTP transport |

**Sources:** [apps/python-sdk/firecrawl/__init__.py:76-89](), [apps/python-sdk/firecrawl/v2/client.py:86-137](), [apps/python-sdk/firecrawl/v2/client_async.py:75-101]()

---

## Client Initialization and Configuration

The client constructor handles API key resolution and configures the underlying HTTP transport with retry and timeout settings.

```mermaid
graph LR
    subgraph InitLogic["Initialization Logic"]
        Constructor["FirecrawlClient.__init__"]
        APIKey["FIRECRAWL_API_KEY env / param"]
        APIURL["api_url default api.firecrawl.dev"]
    end
    
    subgraph TransportLayers["Transport Layers"]
        SyncHTTP["HttpClient"]
        AsyncHTTP["AsyncHttpClient"]
        Auth["Authorization Bearer Token"]
    end
    
    subgraph Validation["Validation"]
        PydanticDep["pydantic BaseModel"]
    end
    
    Constructor --> APIKey
    Constructor --> APIURL
    APIKey --> Auth
    APIURL --> Auth
    Auth --> SyncHTTP
    Auth --> AsyncHTTP
    SyncHTTP --> PydanticDep
    AsyncHTTP --> PydanticDep
```

**Sources:** [apps/python-sdk/firecrawl/v2/client.py:97-137](), [apps/python-sdk/firecrawl/v2/client_async.py:75-101](), [apps/python-sdk/firecrawl/v2/types.py:58-65]()

---

## Core Operations and Method Modules

### Scrape Operation
The `scrape()` method retrieves a single page and converts it into structured formats. It relies on option validation and preparation functions.

```python
from firecrawl import Firecrawl

app = Firecrawl(api_key="fc-...")
doc = app.scrape(
    url="https://example.com",
    options={"formats": ["markdown", "html"], "only_main_content": True}
)
```
**Implementation:** [apps/python-sdk/firecrawl/v2/methods/scrape.py:51-95]() and `_prepare_scrape_request` [apps/python-sdk/firecrawl/v2/methods/scrape.py:24-47]().

### Crawl Operation
The `start_crawl()` and `get_crawl_status()` methods handle multi-page site crawls, supporting request validation and automatic pagination [apps/python-sdk/firecrawl/v2/methods/crawl.py:19-112](), [apps/python-sdk/firecrawl/v2/methods/crawl.py:148-189](). Async crawl counterparts are located in [apps/python-sdk/firecrawl/v2/methods/aio/crawl.py:96-174]().

### Batch Scrape Operation
Batch scraping enables processing multiple URLs concurrently through `/v2/batch/scrape`.
**Implementation:** [apps/python-sdk/firecrawl/v2/methods/batch.py:46-104]() (`start_batch_scrape`) and [apps/python-sdk/firecrawl/v2/methods/batch.py:106-156]() (`get_batch_scrape_status`). Async versions reside in [apps/python-sdk/firecrawl/v2/methods/aio/batch.py:62-117]().

### Search Operation
The `search()` method executes queries across web, news, images, and tools sources, returning a normalized `SearchData` object [apps/python-sdk/firecrawl/v2/methods/search.py:13-48](), [apps/python-sdk/firecrawl/v2/methods/aio/search.py:19-55]().

### Usage and Concurrency Checks
Team metrics such as credit usage, token usage, and queue status are retrieved via dedicated endpoints.
**Implementation:** [apps/python-sdk/firecrawl/v2/methods/usage.py:5-84]().

**Sources:** [apps/python-sdk/firecrawl/v2/methods/scrape.py:24-95](), [apps/python-sdk/firecrawl/v2/methods/crawl.py:19-189](), [apps/python-sdk/firecrawl/v2/methods/batch.py:46-156](), [apps/python-sdk/firecrawl/v2/methods/search.py:13-48](), [apps/python-sdk/firecrawl/v2/methods/usage.py:5-84]()

---

## Data Flow: Request and Response

The SDK uses `Pydantic` models to ensure type safety between the Python runtime and the Firecrawl API.

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant Client as "FirecrawlClient"
    participant HTTP as "HttpClient"
    participant API as "Firecrawl API"
    participant Types as "Pydantic Models"
    
    App->>Client: .scrape(url, options)
    Client->>Types: validate_scrape_options()
    Types-->>Client: Validated ScrapeOptions
    Client->>HTTP: POST /v2/scrape
    HTTP->>API: HTTP JSON Payload
    API-->>HTTP: JSON Response
    HTTP-->>Client: Raw Dictionary
    Client->>Types: Document(**normalize_document_input)
    Types-->>Client: Validated Document Object
    Client-->>App: Document
```

**Sources:** [apps/python-sdk/firecrawl/v2/client.py:139-167](), [apps/python-sdk/firecrawl/v2/types.py:58-65](), [apps/python-sdk/firecrawl/v2/methods/scrape.py:51-95]()

---

## Logging Configuration

The SDK provides a built-in logger `firecrawl` that can be configured via environment variables.

- **Variable**: `FIRECRAWL_LOGGING_LEVEL`
- **Supported Levels**: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`
- **Default**: `NullHandler` (silent) unless the environment variable is set.

**Implementation:**
The `setup_logging()` function in [apps/python-sdk/firecrawl/__init__.py:48-73]() configures a `StreamHandler` with a standard format.

**Sources:** [apps/python-sdk/firecrawl/__init__.py:23-74]()

---

## Async Patterns with Asyncio

The `AsyncFirecrawl` client utilizes `httpx` or `aiohttp` for non-blocking I/O. It mirrors the synchronous API but requires `await` for all network calls.

```python
import asyncio
from firecrawl import AsyncFirecrawl

async def main():
    async with AsyncFirecrawl(api_key="fc-...") as app:
        urls = ["https://a.com", "https://b.com"]
        tasks = [app.scrape(url) for url in urls]
        results = await asyncio.gather(*tasks)
        
        crawl_job = await app.start_crawl("https://example.com")
        print(f"Job ID: {crawl_job.id}")

asyncio.run(main())
```

**Implementation Details:**
- **Async Scrape**: [apps/python-sdk/firecrawl/v2/methods/aio/scrape.py:38-64]()
- **Async Crawl**: [apps/python-sdk/firecrawl/v2/methods/aio/crawl.py:96-118]()
- **Async Batch**: [apps/python-sdk/firecrawl/v2/methods/aio/batch.py:62-70]()
- **Async Search**: [apps/python-sdk/firecrawl/v2/methods/aio/search.py:19-55]()

**Sources:** [apps/python-sdk/firecrawl/v2/client_async.py:70-101](), [apps/python-sdk/firecrawl/v2/methods/aio/crawl.py:96-174](), [apps/python-sdk/firecrawl/v2/methods/aio/scrape.py:38-64]()

---

## Metadata and Type Definitions

The SDK uses robust Pydantic models to handle options, documents, search responses, and usage reporting.

| Model | File | Description |
|-------|------|-------------|
| `Document` | [apps/python-sdk/firecrawl/v2/types.py:545-570]() | Main scrape result containing markdown, html, and json. |
| `ScrapeOptions` | [apps/python-sdk/firecrawl/v2/types.py:465-515]() | Configuration for a scrape request (formats, actions, headers). |
| `CrawlJob` | [apps/python-sdk/firecrawl/v2/types.py:825-845]() | Status and results for a crawl operation. |
| `SearchData` | [apps/python-sdk/firecrawl/v2/types.py:750-780]() | Grouped search results (web, news, images, tools). |

**Sources:** [apps/python-sdk/firecrawl/v2/types.py:465-570](), [apps/python-sdk/firecrawl/v2/types.py:750-845]()

---

# Page: SDK Common Patterns

# SDK Common Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/batch.test.ts](apps/js-sdk/firecrawl/src/__tests__/e2e/v2/batch.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/crawl.test.ts](apps/js-sdk/firecrawl/src/__tests__/e2e/v2/crawl.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/extract.test.ts](apps/js-sdk/firecrawl/src/__tests__/e2e/v2/extract.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/map.test.ts](apps/js-sdk/firecrawl/src/__tests__/e2e/v2/map.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/scrape.test.ts](apps/js-sdk/firecrawl/src/__tests__/e2e/v2/scrape.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/search.test.ts](apps/js-sdk/firecrawl/src/__tests__/e2e/v2/search.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/usage.test.ts](apps/js-sdk/firecrawl/src/__tests__/e2e/v2/usage.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/utils/rateLimit.ts](apps/js-sdk/firecrawl/src/__tests__/e2e/v2/utils/rateLimit.ts)
- [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/watcher.test.ts](apps/js-sdk/firecrawl/src/__tests__/e2e/v2/watcher.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v1/batch-scrape-poll.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v1/batch-scrape-poll.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v1/next-url-pinning.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v1/next-url-pinning.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v1/optional-params.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v1/optional-params.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v2/e2eRateLimitRetry.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v2/e2eRateLimitRetry.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v2/next-url-pinning.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v2/next-url-pinning.test.ts)
- [apps/js-sdk/firecrawl/src/utils/apiOrigin.ts](apps/js-sdk/firecrawl/src/utils/apiOrigin.ts)
- [apps/js-sdk/firecrawl/src/v1/index.ts](apps/js-sdk/firecrawl/src/v1/index.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/scrape.ts](apps/js-sdk/firecrawl/src/v2/methods/scrape.ts)
- [apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts](apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts)
- [apps/python-sdk/firecrawl/__tests__/unit/test_v1_batch_scrape_polling.py](apps/python-sdk/firecrawl/__tests__/unit/test_v1_batch_scrape_polling.py)
- [apps/python-sdk/firecrawl/v1/client.py](apps/python-sdk/firecrawl/v1/client.py)
- [apps/python-sdk/firecrawl/v2/utils/http_client.py](apps/python-sdk/firecrawl/v2/utils/http_client.py)
- [apps/python-sdk/firecrawl/v2/utils/http_client_async.py](apps/python-sdk/firecrawl/v2/utils/http_client_async.py)

</details>



This document explains common patterns and practices shared across the JavaScript/TypeScript and Python SDKs. These patterns include job polling, HTTP clients, error handling, format selection, response structure access, and asynchronous execution strategies.

For SDK-specific implementation details, see [JavaScript/TypeScript SDK](#5.1) or [Python SDK](#5.2). For API endpoint details that the SDKs interact with, see [API Reference](#4).

## Scope and Purpose

Both official SDKs (JavaScript/TypeScript and Python) implement consistent patterns for:
- Waiting for asynchronous jobs to complete (crawl, batch scrape, extract)
- Handling errors and implementing retry logic
- Selecting output formats (markdown, HTML, screenshot, JSON, etc.)
- Accessing response data and metadata
- Authenticating with API keys
- Monitoring job progress in real-time

These patterns abstract the underlying HTTP API interactions documented in [API Reference](#4) and provide idiomatic interfaces for each language.

Sources: [apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts:21-44](), [apps/python-sdk/firecrawl/v2/utils/http_client.py:13-28]()

---

## Client Initialization and Authentication

### Basic Configuration

Both SDKs require an API key and optionally accept a custom API URL for self-hosted deployments. The v2 clients are the default entry point.

**JavaScript/TypeScript:**
```typescript
import Firecrawl from '@mendable/firecrawl-js';

const app = new Firecrawl({
  apiKey: 'fc-YOUR_API_KEY',
  apiUrl: 'https://api.firecrawl.dev', // optional
  timeoutMs: 30000,                    // optional per-request timeout
  maxRetries: 3                        // optional automatic retries
});
```

**Python:**
```python
from firecrawl import Firecrawl

app = Firecrawl(
    api_key='fc-YOUR_API_KEY',
    api_url='https://api.firecrawl.dev', # optional
    timeout=30.0,                        # optional request timeout
    max_retries=3                        # optional retries
)
```

The SDKs automatically read `FIRECRAWL_API_KEY` and `FIRECRAWL_API_URL` from the environment if not provided explicitly. If no API key is provided, the client omits the `Authorization` header to allow keyless free-tier access in the cloud.

Sources: [apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts:36-41](), [apps/python-sdk/firecrawl/v2/utils/http_client.py:51-53]()

### Code Entity Bridge: Client Setup

This diagram bridges natural language configuration parameters to internal classes like `HttpClient` in both the JavaScript and Python SDKs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        API_KEY[""API Key (FIRECRAWL_API_KEY)""]
        API_URL[""API Base URL (FIRECRAWL_API_URL)""]
        RETRIES[""Max Retries & Timeout Settings""]
    end

    subgraph "Code Entity Space (JS/TS)"
        FC_JS[""Firecrawl (apps/js-sdk/firecrawl/src/v2/index.ts)""]
        HTTP_JS[""HttpClient (apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts)""]
        
        FC_JS -->|instantiates| HTTP_JS
    end

    subgraph "Code Entity Space (Python)"
        FC_PY[""Firecrawl (apps/python-sdk/firecrawl/v2/client.py)""]
        HTTP_PY[""HttpClient (apps/python-sdk/firecrawl/v2/utils/http_client.py)""]
        
        FC_PY -->|instantiates| HTTP_PY
    end

    API_KEY --> FC_JS
    API_KEY --> FC_PY
    API_URL --> FC_JS
    API_URL --> FC_PY
    RETRIES --> HTTP_JS
    RETRIES --> HTTP_PY
```

Sources: [apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts:28-45](), [apps/python-sdk/firecrawl/v2/utils/http_client.py:16-33]()

---

## Job Lifecycle Patterns

### Synchronous vs Asynchronous Execution

Operations in Firecrawl can execute in two modes:

| Operation | Mode | Returns |
|-----------|------|---------|
| `scrape()` | Synchronous | Document immediately |
| `crawl()` | Asynchronous (Polling) | Job results after completion |
| `batchScrape()` | Asynchronous (Polling) | Job results after completion |
| `search()` | Synchronous | Search results immediately |

The SDKs provide convenience methods (e.g., `crawl()`, `batchScrape()`) that wrap the `start` and `waitForCompletion` cycle into a single call.

Sources: [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/crawl.test.ts:43-54](), [apps/js-sdk/firecrawl/src/__tests__/unit/v1/batch-scrape-poll.test.ts:46-58]()

### Job Polling and Retries

The polling functions implement a loop checking status endpoints. They handle transient HTTP errors (such as `502 Bad Gateway`) via exponential backoff before failing or continuing.

```mermaid
sequenceDiagram
    participant SDK as "SDK Client"
    participant API as "API /v2/crawl"
    participant Status as "API /v2/crawl/:id"
    
    SDK->>API: "POST /v2/crawl {url, options}"
    API->>SDK: "{id: 'job-123', success: true}"
    
    loop "Polling Loop (while status not in terminal)"
        SDK->>SDK: "sleep(pollInterval)"
        SDK->>Status: "GET /v2/crawl/job-123"
        Status->>SDK: "{status: 'scraping', completed: 5, total: 10}"
    end
    
    SDK->>Status: "GET /v2/crawl/job-123"
    Status->>SDK: "{status: 'completed', data: [...]}"
    SDK->>SDK: "Return result to user"
```

Sources: [apps/js-sdk/firecrawl/src/__tests__/unit/v1/batch-scrape-poll.test.ts:20-30](), [apps/python-sdk/firecrawl/v1/client.py:15-25]()

---

## Format Selection and Validation

### Format Options

The SDKs validate formats before sending requests. For example, `json` format requires a `prompt` or `schema`. The JS SDK automatically converts Zod schemas to JSON Schema using `zodSchemaToJsonSchema`.

| Format | Type | Requirements |
|--------|------|--------------|
| `markdown` | string | None |
| `html` | string | None |
| `json` | object | `prompt` or `schema` |
| `screenshot` | object | `quality` (non-negative) |
| `highlights` | object | `query` (non-empty) |

Sources: [apps/js-sdk/firecrawl/src/v1/index.ts:2-3](), [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/scrape.test.ts:36-75]()

---

## Search and Result Transformation

### Search Data Normalization

The `search` method returns results grouped by source (`web`, `news`, `images`). If a search result contains scraping data (e.g., `markdown`, `html`), the SDK transforms it into a full `Document` object.

**Python Result Handling:**
The Python SDK uses helper utilities to detect if a result item should be instantiated as a `Document` or a specific search result type like `SearchResultWeb`.

Sources: [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/search.test.ts:32-45](), [apps/python-sdk/firecrawl/v1/client.py:106-121]()

### Code Entity Bridge: Search Data Models

This diagram bridges search concept objects to concrete code classes and structures used in the response payloads.

```mermaid
classDiagram
    class SearchData {
        +web: List~SearchResultWeb~
        +news: List~SearchResultNews~
        +images: List~SearchResultImages~
    }
    class SearchResultWeb {
        +url: string
        +title: string
        +description: string
    }
    class Document {
        +url: string
        +markdown: string
        +metadata: dict
    }
    SearchData "1" --> "*" SearchResultWeb
    SearchData "1" --> "*" Document : if scraped
```

Sources: [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/search.test.ts:5-6](), [apps/python-sdk/firecrawl/v1/client.py:106-121]()

---

## Error Handling and Retry Logic

### HTTP Retry Strategy

The `HttpClient` in both SDKs implements exponential backoff for specific errors, notably `502 Bad Gateway`.

- **Max Retries**: Defaults to `3`.
- **Backoff Factor**: Defaults to `0.5s`.
- **Sleep Calculation**: `backoffFactor * (2 ** attempt)`.

Sources: [apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts:105-118](), [apps/python-sdk/firecrawl/v2/utils/http_client.py:95-107]()

### Validation Patterns

SDKs perform client-side validation to fail fast on invalid inputs:
- Empty queries in `search()` [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/scrape.test.ts:158-162]()
- Negative timeouts or limits [apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts:36-36]()
- Network request exceptions [apps/python-sdk/firecrawl/v2/utils/http_client.py:102-105]()

Sources: [apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts:36-36](), [apps/python-sdk/firecrawl/v2/utils/http_client.py:102-105]()

---

## Pagination Patterns

For long-running jobs like crawls or batch scrapes, the SDKs implement automatic pagination. If a response contains a `next` URL, the SDK recursively fetches all pages to return a single aggregated result while pinning requests to the trusted API origin.

Sources: [apps/js-sdk/firecrawl/src/__tests__/unit/v1/batch-scrape-poll.test.ts:46-58](), [apps/js-sdk/firecrawl/src/__tests__/unit/v1/next-url-pinning.test.ts:54-62]()

---

# Page: Additional Language SDKs

# Additional Language SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-elixir-sdk.yml](.github/workflows/publish-elixir-sdk.yml)
- [.github/workflows/publish-go-sdk.yml](.github/workflows/publish-go-sdk.yml)
- [.github/workflows/test-go-sdk.yml](.github/workflows/test-go-sdk.yml)
- [apps/api/src/__tests__/snips/v2/browser-location.test.ts](apps/api/src/__tests__/snips/v2/browser-location.test.ts)
- [apps/api/src/utils/integration.ts](apps/api/src/utils/integration.ts)
- [apps/dot-net-sdk/Firecrawl/Firecrawl.csproj](apps/dot-net-sdk/Firecrawl/Firecrawl.csproj)
- [apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs](apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs)
- [apps/elixir-sdk/README.md](apps/elixir-sdk/README.md)
- [apps/elixir-sdk/generate.exs](apps/elixir-sdk/generate.exs)
- [apps/elixir-sdk/lib/firecrawl.ex](apps/elixir-sdk/lib/firecrawl.ex)
- [apps/elixir-sdk/lib/firecrawl/error.ex](apps/elixir-sdk/lib/firecrawl/error.ex)
- [apps/elixir-sdk/lib/firecrawl/parse_format.ex](apps/elixir-sdk/lib/firecrawl/parse_format.ex)
- [apps/elixir-sdk/mix.exs](apps/elixir-sdk/mix.exs)
- [apps/elixir-sdk/openapi.json](apps/elixir-sdk/openapi.json)
- [apps/elixir-sdk/test/firecrawl_test.exs](apps/elixir-sdk/test/firecrawl_test.exs)
- [apps/elixir-sdk/test/generator_test.exs](apps/elixir-sdk/test/generator_test.exs)
- [apps/go-sdk/README.md](apps/go-sdk/README.md)
- [apps/go-sdk/agent_test.go](apps/go-sdk/agent_test.go)
- [apps/go-sdk/browser_test.go](apps/go-sdk/browser_test.go)
- [apps/go-sdk/firecrawl.go](apps/go-sdk/firecrawl.go)
- [apps/go-sdk/firecrawl_error.go](apps/go-sdk/firecrawl_error.go)
- [apps/go-sdk/go.mod](apps/go-sdk/go.mod)
- [apps/go-sdk/go.sum](apps/go-sdk/go.sum)
- [apps/go-sdk/http_client.go](apps/go-sdk/http_client.go)
- [apps/go-sdk/models.go](apps/go-sdk/models.go)
- [apps/go-sdk/option/option.go](apps/go-sdk/option/option.go)
- [apps/go-sdk/options.go](apps/go-sdk/options.go)
- [apps/go-sdk/pagination_origin_test.go](apps/go-sdk/pagination_origin_test.go)
- [apps/go-sdk/version.go](apps/go-sdk/version.go)
- [apps/java-sdk/build.gradle.kts](apps/java-sdk/build.gradle.kts)
- [apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java](apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java)
- [apps/php-sdk/CHANGELOG.md](apps/php-sdk/CHANGELOG.md)
- [apps/php-sdk/README.md](apps/php-sdk/README.md)
- [apps/php-sdk/phpunit.xml.dist](apps/php-sdk/phpunit.xml.dist)
- [apps/php-sdk/src/Client/FirecrawlClient.php](apps/php-sdk/src/Client/FirecrawlClient.php)
- [apps/php-sdk/src/Laravel/Tools/FirecrawlCrawl.php](apps/php-sdk/src/Laravel/Tools/FirecrawlCrawl.php)
- [apps/php-sdk/src/Laravel/Tools/FirecrawlMap.php](apps/php-sdk/src/Laravel/Tools/FirecrawlMap.php)
- [apps/php-sdk/src/Laravel/Tools/FirecrawlScrape.php](apps/php-sdk/src/Laravel/Tools/FirecrawlScrape.php)
- [apps/php-sdk/src/Laravel/Tools/FirecrawlSearch.php](apps/php-sdk/src/Laravel/Tools/FirecrawlSearch.php)
- [apps/php-sdk/src/Laravel/Tools/FirecrawlTool.php](apps/php-sdk/src/Laravel/Tools/FirecrawlTool.php)
- [apps/php-sdk/src/Laravel/Tools/FirecrawlTools.php](apps/php-sdk/src/Laravel/Tools/FirecrawlTools.php)
- [apps/php-sdk/src/Version.php](apps/php-sdk/src/Version.php)
- [apps/php-sdk/tests/Pest.php](apps/php-sdk/tests/Pest.php)
- [apps/php-sdk/tests/Unit/LaravelTools/FirecrawlCrawlTest.php](apps/php-sdk/tests/Unit/LaravelTools/FirecrawlCrawlTest.php)
- [apps/php-sdk/tests/Unit/LaravelTools/FirecrawlMapTest.php](apps/php-sdk/tests/Unit/LaravelTools/FirecrawlMapTest.php)
- [apps/php-sdk/tests/Unit/LaravelTools/FirecrawlScrapeTest.php](apps/php-sdk/tests/Unit/LaravelTools/FirecrawlScrapeTest.php)
- [apps/php-sdk/tests/Unit/LaravelTools/FirecrawlSearchTest.php](apps/php-sdk/tests/Unit/LaravelTools/FirecrawlSearchTest.php)
- [apps/php-sdk/tests/Unit/LaravelTools/FirecrawlToolsTest.php](apps/php-sdk/tests/Unit/LaravelTools/FirecrawlToolsTest.php)
- [apps/ruby-sdk/README.md](apps/ruby-sdk/README.md)
- [apps/ruby-sdk/lib/firecrawl.rb](apps/ruby-sdk/lib/firecrawl.rb)
- [apps/ruby-sdk/lib/firecrawl/client.rb](apps/ruby-sdk/lib/firecrawl/client.rb)
- [apps/ruby-sdk/lib/firecrawl/models/agent_exchange_options.rb](apps/ruby-sdk/lib/firecrawl/models/agent_exchange_options.rb)
- [apps/ruby-sdk/lib/firecrawl/models/agent_exchange_summary.rb](apps/ruby-sdk/lib/firecrawl/models/agent_exchange_summary.rb)
- [apps/ruby-sdk/lib/firecrawl/models/agent_options.rb](apps/ruby-sdk/lib/firecrawl/models/agent_options.rb)
- [apps/ruby-sdk/lib/firecrawl/models/agent_pending_approval.rb](apps/ruby-sdk/lib/firecrawl/models/agent_pending_approval.rb)
- [apps/ruby-sdk/lib/firecrawl/models/agent_response.rb](apps/ruby-sdk/lib/firecrawl/models/agent_response.rb)
- [apps/ruby-sdk/lib/firecrawl/models/agent_status_response.rb](apps/ruby-sdk/lib/firecrawl/models/agent_status_response.rb)
- [apps/ruby-sdk/lib/firecrawl/models/scrape_options.rb](apps/ruby-sdk/lib/firecrawl/models/scrape_options.rb)
- [apps/ruby-sdk/lib/firecrawl/version.rb](apps/ruby-sdk/lib/firecrawl/version.rb)
- [apps/ruby-sdk/test/firecrawl/client_test.rb](apps/ruby-sdk/test/firecrawl/client_test.rb)
- [apps/rust-sdk/CHANGELOG.md](apps/rust-sdk/CHANGELOG.md)
- [apps/rust-sdk/Cargo.lock](apps/rust-sdk/Cargo.lock)
- [apps/rust-sdk/Cargo.toml](apps/rust-sdk/Cargo.toml)
- [apps/rust-sdk/README.md](apps/rust-sdk/README.md)
- [apps/rust-sdk/src/agent.rs](apps/rust-sdk/src/agent.rs)
- [apps/rust-sdk/src/parse.rs](apps/rust-sdk/src/parse.rs)
- [apps/rust-sdk/src/types.rs](apps/rust-sdk/src/types.rs)
- [apps/rust-sdk/tests/v2_e2e.rs](apps/rust-sdk/tests/v2_e2e.rs)

</details>



This page documents the auxiliary language SDKs provided for the Firecrawl v2 API. While the JavaScript and Python SDKs are the primary drivers, Firecrawl maintains robust support for Rust, Go, Ruby, Java, PHP, Elixir, and .NET to ensure seamless integration across diverse technology stacks.

## SDK Overview

All additional SDKs target the **Firecrawl v2 API** and generally follow a pattern of providing a central `Client` class or struct that manages authentication, base URLs, and request execution.

| Language | Package Manager | Key Dependency | Primary Client Class |
| :--- | :--- | :--- | :--- |
| **Rust** | Cargo | `reqwest` [apps/rust-sdk/Cargo.toml:17-23]() | `firecrawl::Client` |
| **Go** | Go Modules | `net/http` | `firecrawl.Client` |
| **Java** | Gradle/Maven | `okhttp3` [apps/java-sdk/build.gradle.kts:18-20]() | `com.firecrawl.client.FirecrawlClient` [apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:37-47]() |
| **Elixir** | Mix | `Req` [apps/elixir-sdk/mix.exs:31-33]() | `Firecrawl` [apps/elixir-sdk/lib/firecrawl.ex:5-40]() |
| **Ruby** | RubyGems | `faraday` | `Firecrawl::Client` |
| **PHP** | Composer | `guzzlehttp` | `Firecrawl\Client\FirecrawlClient` [apps/php-sdk/src/Client/FirecrawlClient.php:42-56]() |
| **.NET** | NuGet | `HttpClient` | `Firecrawl.FirecrawlClient` |

Sources: `[apps/rust-sdk/Cargo.toml:17-23]()`, `[apps/java-sdk/build.gradle.kts:18-20]()`, `[apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:37-47]()`, `[apps/elixir-sdk/mix.exs:31-33]`, `[apps/elixir-sdk/lib/firecrawl.ex:5-40]()`, `[apps/php-sdk/src/Client/FirecrawlClient.php:42-56]()`.

---

## Rust SDK

The Rust SDK provides a type-safe, asynchronous interface built on `tokio` and `reqwest` [apps/rust-sdk/Cargo.toml:17-23](). It features extensive use of `serde` for robust serialization of complex scraping and crawling options.

### Implementation Details
The core logic resides in `apps/rust-sdk/src/lib.rs`, which exports modules for specific API segments like scrape, crawl, and agent.

### Usage Pattern
```rust
use firecrawl::{Client, ScrapeOptions, Format};

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let client = Client::new("your-api-key")?;
    let options = ScrapeOptions {
        formats: Some(vec![Format::Markdown]),
        ..Default::default()
    };
    let doc = client.scrape("https://example.com", options).await?;
    Ok(())
}
```

Sources: `[apps/rust-sdk/Cargo.toml:17-23]()`, `[apps/rust-sdk/src/lib.rs:1-45]()`.

---

## Go SDK

The Go SDK targets Go 1.23+ and provides a clean, idiomatic interface using functional options for client configuration.

### Configuration and Initialization
The client is initialized via `firecrawl.NewClient()`, which reads `FIRECRAWL_API_KEY` from the environment by default. It uses functional options to allow overrides for timeouts, retries, and custom HTTP clients.

Sources: `[apps/go-sdk/version.go:1-12]()`.

---

## PHP SDK & Laravel Integration

The PHP SDK provides a modern interface (PHP 8.1+) with native support for Laravel via a service provider and facade [apps/php-sdk/CHANGELOG.md:121-122]().

### FirecrawlClient
The `FirecrawlClient` is the primary interface, supporting synchronous `scrape` calls and asynchronous crawl or batch scrape workflows [apps/php-sdk/src/Client/FirecrawlClient.php:42-56](). It uses Guzzle for HTTP transport and includes built-in retry logic with exponential backoff [apps/php-sdk/src/Client/FirecrawlClient.php:45-47]().

### Laravel AI Tool Integration
The SDK includes specific tool classes for the `laravel/ai` ecosystem, such as `FirecrawlScrape`, `FirecrawlSearch`, `FirecrawlMap`, and `FirecrawlCrawl` [apps/php-sdk/CHANGELOG.md:79-82]().

Sources: `[apps/php-sdk/src/Client/FirecrawlClient.php:42-56]()`, `[apps/php-sdk/CHANGELOG.md:79-122]()`.

---

## Elixir SDK

The Elixir SDK is an auto-generated client based on the Firecrawl v2 OpenAPI spec [apps/elixir-sdk/lib/firecrawl.ex:5-10](). It leverages the `Req` library for HTTP requests and `NimbleOptions` for schema validation [apps/elixir-sdk/mix.exs:31-34]().

### Architecture
The SDK provides both safe functions (returning `{:ok, res} | {:error, err}`) and bang variants (e.g., `get_parse_formats!`) that raise on failure [apps/elixir-sdk/lib/firecrawl.ex:42](), `[apps/elixir-sdk/lib/firecrawl.ex:185-191]()`.

Sources: `[apps/elixir-sdk/lib/firecrawl.ex:5-42]`, `[apps/elixir-sdk/lib/firecrawl.ex:185-191]`, `[apps/elixir-sdk/mix.exs:31-34]()`.

---

## Java SDK

The Java SDK is built using Java 11 and utilizes `OkHttp` for networking and `Jackson` for JSON processing [apps/java-sdk/build.gradle.kts:9-22]().

### Key Classes
- `FirecrawlClient`: The main entry point for API interactions, supporting builder configuration and environment variable fallbacks [apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:37-75]().

Sources: `[apps/java-sdk/build.gradle.kts:9-22]()`, `[apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:37-75]()`.

---

## SDK System Mapping (Natural Language to Code Entities)

This diagram bridges Natural Language concepts to specific Code Entities used across the SDKs.

Title: SDK Entity Mapping
```mermaid
erDiagram
    "Natural_Language_Space" ||--o{ "Code_Entity_Space" : implements
    
    subgraph "Natural_Language_Space"
        Scrape["Scrape a URL"]
        Crawl["Crawl a Site"]
        Map["Discover Links"]
        Agent["AI Agent Task"]
    end

    subgraph "Code_Entity_Space"
        Rust_Client["firecrawl::Client"]
        Go_Client["firecrawl.Client"]
        PHP_Client["FirecrawlClient"]
        Java_Client["com.firecrawl.client.FirecrawlClient"]
        
        Rust_Scrape["Client::scrape()"]
        Go_Scrape["Client.Scrape()"]
        PHP_Scrape["FirecrawlClient->scrape()"]
        Java_Scrape["FirecrawlClient.scrape()"]
    end

    Scrape ||--o{ Rust_Scrape : "Rust"
    Scrape ||--o{ Go_Scrape : "Go"
    Scrape ||--o{ PHP_Scrape : "PHP"
    Scrape ||--o{ Java_Scrape : "Java"
    
    Rust_Client ||--o{ Rust_Scrape : "Contains"
    PHP_Client ||--o{ PHP_Scrape : "Contains"
    Java_Client ||--o{ Java_Scrape : "Contains"
```
Sources: `[apps/rust-sdk/src/lib.rs:1-45]()`, `[apps/php-sdk/src/Client/FirecrawlClient.php:111-122]()`, `[apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:87-118]()`.

---

## SDK Request Lifecycle Mapping

This second mapping diagram associates high-level API operations with the concrete HTTP client request steps and execution methods.

Title: SDK Request Lifecycle Mapping
```mermaid
erDiagram
    "API_Operation" ||--o{ "SDK_Transport" : executes
    
    subgraph "API_Operation"
        ScrapeOp["POST /v2/scrape"]
        CrawlOp["POST /v2/crawl"]
        ParseOp["POST /v2/parse"]
    end

    subgraph "SDK_Transport"
        ReqRust["reqwest::Client"]
        ReqGo["net/http Client"]
        ReqPHP["GuzzleHttp Client"]
        ReqJava["OkHttpClient"]
        ReqElixir["Req.new()"]
    end

    ScrapeOp ||--o{ ReqRust : "Rust"
    ScrapeOp ||--o{ ReqGo : "Go"
    ScrapeOp ||--o{ ReqPHP : "PHP"
    ScrapeOp ||--o{ ReqJava : "Java"
    ScrapeOp ||--o{ ReqElixir : "Elixir"
```
Sources: `[apps/rust-sdk/Cargo.toml:17-23]()`, `[apps/php-sdk/src/Client/FirecrawlClient.php:40-94]()`, `[apps/java-sdk/build.gradle.kts:18-20]()`, `[apps/elixir-sdk/lib/firecrawl.ex:76-82]()`.

---

## Shared Patterns: Job Polling

Most SDKs implement an auto-polling pattern for Crawl and Batch Scrape jobs, abstracting status checks until completion.

Title: SDK Polling Logic Flow
```mermaid
sequenceDiagram
    participant User as "UserCode"
    participant SDK as "SDKClient"
    participant API as "FirecrawlAPI"

    User->>SDK: Start Crawl (url, options)
    SDK->>API: POST /v2/crawl
    API-->>SDK: 200 OK {id: "job_123"}
    
    loop Until JobStatus == 'completed'
        SDK->>SDK: Wait (poll_interval)
        SDK->>API: GET /v2/crawl/job_123
        API-->>SDK: 200 OK {status: "scraping", completed: 5}
    end

    API-->>SDK: 200 OK {status: "completed", data: [...]}
    SDK-->>User: Return CrawlJob Object
```

Sources: `[apps/rust-sdk/Cargo.toml:17-23]()`, `[apps/php-sdk/src/Client/FirecrawlClient.php:42-56]()`, `[apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:37-47]()`.

---

# Page: Web Scraping Engine

# Web Scraping Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/lib/error-serde.ts](apps/api/src/lib/error-serde.ts)
- [apps/api/src/lib/error.ts](apps/api/src/lib/error.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts)
- [apps/api/src/scraper/scrapeURL/engines/index.ts](apps/api/src/scraper/scrapeURL/engines/index.ts)
- [apps/api/src/scraper/scrapeURL/error.ts](apps/api/src/scraper/scrapeURL/error.ts)
- [apps/api/src/scraper/scrapeURL/index.ts](apps/api/src/scraper/scrapeURL/index.ts)

</details>



The Web Scraping Engine is the core system responsible for fetching and extracting content from URLs. It orchestrates multiple scraping strategies (engines) with automatic fallback, handles various content types (HTML, PDF, documents), and applies transformations to produce structured data. The engine implements retry logic, feature flag adjustments, and timeout management to maximize scraping success rates across diverse websites.

For details on multi-page crawling and URL discovery, see [Web Crawler System](#7). For LLM-based extraction workflows, see [LLM and AI Integration](#8).

---

## Architecture Overview

The scraping engine follows a pipeline architecture where a URL flows through engine selection, execution with fallback, and transformation stages. The `scrapeURL` function in `apps/api/src/scraper/scrapeURL/index.ts` serves as the orchestrator, coordinating between multiple specialized engines.

### Scraping Pipeline Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        runWebScraper["runWebScraper<br/>(apps/api/src/scraper/WebScraper/runWebScraper.ts)"]
        startWebScraperPipeline["startWebScraperPipeline<br/>(apps/api/src/scraper/WebScraper/runWebScraper.ts)"]
    end
    
    subgraph "Orchestration Layer"
        scrapeURL["scrapeURL<br/>(apps/api/src/scraper/scrapeURL/index.ts)"]
        buildMetaObject["buildMetaObject<br/>(apps/api/src/scraper/scrapeURL/index.ts)"]
        scrapeURLLoop["scrapeURLLoop<br/>(apps/api/src/scraper/scrapeURL/index.ts)"]
    end
    
    subgraph "Engine Selection"
        buildFallbackList["buildFallbackList<br/>(apps/api/src/scraper/scrapeURL/engines/index.ts)"]
        engineHandlers["engineHandlers<br/>(apps/api/src/scraper/scrapeURL/engines/index.ts)"]
    end
    
    subgraph "Post-Processing"
        executeTransformers["executeTransformers<br/>(apps/api/src/scraper/scrapeURL/transformers/index.ts)"]
    end
    
    subgraph "Output"
        EngineScrapeResult["EngineScrapeResult<br/>(apps/api/src/scraper/scrapeURL/engines/index.ts)"]
        Document["Document<br/>(apps/api/src/controllers/v2/types.ts)"]
    end
    
    runWebScraper --> startWebScraperPipeline
    startWebScraperPipeline --> scrapeURL
    scrapeURL --> buildMetaObject
    buildMetaObject --> scrapeURLLoop
    scrapeURLLoop --> buildFallbackList
    buildFallbackList --> engineHandlers
    engineHandlers --> EngineScrapeResult
    EngineScrapeResult --> executeTransformers
    executeTransformers --> Document
```

Sources: [apps/api/src/scraper/scrapeURL/index.ts:1-123](), [apps/api/src/scraper/scrapeURL/engines/index.ts:1-197]()

---

## Subsystems and Child Pages

### 6.1 scrapeURL Orchestrator
The orchestrator manages the lifecycle of a single URL scrape request, initializing the `Meta` object [apps/api/src/scraper/scrapeURL/index.ts:164-207](), selecting appropriate engines, managing timeouts via `AbortManager` [apps/api/src/scraper/scrapeURL/lib/abortManager.ts](), and executing the retry waterfall loop.

For details, see [scrapeURL Orchestrator](#6.1).

Sources: [apps/api/src/scraper/scrapeURL/index.ts:1-123]()

---

### 6.2 Scraping Engines
Firecrawl supports a diverse suite of scraping engines tailored to different targets and protocols, including Fire Engine (CDP and TLS Client), Playwright, raw HTTP fetch, index queries, PDF/document processors, image OCR, X/Twitter APIs, and Exchange routers [apps/api/src/scraper/scrapeURL/engines/index.ts:53-70]().

For details, see [Scraping Engines](#6.2).

Sources: [apps/api/src/scraper/scrapeURL/engines/index.ts:53-70]()

---

### 6.3 Fire Engine Integration
Fire Engine is the primary high-performance scraping infrastructure, supporting Chrome CDP for JavaScript-heavy rendering and TLS-client modes for fast anti-bot resistant extraction [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:1-196](). It handles asynchronous job submission, polling via `fireEngineCheckStatus` [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:149-156](), and cleanup via `fireEngineDelete` [apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts:7-30]().

For details, see [Fire Engine Integration](#6.3).

Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:1-196](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:149-156](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts:7-30]()

---

### 6.4 Transformer Pipeline
Once raw content is retrieved by an engine, the transformer stack executes a series of normalization steps including HTML cleanup [apps/api/src/scraper/scrapeURL/lib/removeUnwantedElements.ts](), markdown conversion [apps/api/src/lib/html-to-markdown.ts](), metadata/link extraction, LLM-based structured data extraction [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts](), and branding analysis.

For details, see [Transformer Pipeline](#6.4).

Sources: [apps/api/src/scraper/scrapeURL/index.ts:66-67]()

---

### 6.5 PDF and Document Processing
Specialized processors handle binary documents and PDFs. This includes Rust-native PDF parsing, asynchronous Fire-PDF submit/poll/cache workflows [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/async.ts](), OCR gating [apps/api/src/lib/image-ocr-gate.ts](), and Office document converters.

For details, see [PDF and Document Processing](#6.5).

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts]()

---

### 6.6 Error Handling and Feature Flags
Scraping failures are managed through structured error classes inheriting from `TransportableError` [apps/api/src/lib/error.ts:63-87]() and `scrapeURL` specific errors [apps/api/src/scraper/scrapeURL/error.ts:1-185](). The engine uses `ScrapeRetryTracker` and feature flag manipulation (`AddFeatureError`, `RemoveFeatureError`) to dynamically adjust capabilities during retries.

For details, see [Error Handling and Feature Flags](#6.6).

Sources: [apps/api/src/scraper/scrapeURL/error.ts:1-185](), [apps/api/src/lib/error.ts:63-87]()

---

# Page: scrapeURL Orchestrator

# scrapeURL Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/lib/error-serde.ts](apps/api/src/lib/error-serde.ts)
- [apps/api/src/lib/error.ts](apps/api/src/lib/error.ts)
- [apps/api/src/lib/logger.ts](apps/api/src/lib/logger.ts)
- [apps/api/src/lib/withAuth.ts](apps/api/src/lib/withAuth.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts)
- [apps/api/src/scraper/scrapeURL/engines/index.ts](apps/api/src/scraper/scrapeURL/engines/index.ts)
- [apps/api/src/scraper/scrapeURL/error.ts](apps/api/src/scraper/scrapeURL/error.ts)
- [apps/api/src/scraper/scrapeURL/index.ts](apps/api/src/scraper/scrapeURL/index.ts)
- [apps/api/src/scraper/scrapeURL/scrapeURL.test.ts](apps/api/src/scraper/scrapeURL/scrapeURL.test.ts)

</details>



The `scrapeURL()` function at [apps/api/src/scraper/scrapeURL/index.ts:1-207]() is the central orchestrator for all single-URL scraping operations in Firecrawl. It coordinates engine selection, fallback handling, retry logic, and error recovery to reliably extract content from web pages.

**Core Responsibilities:**

| Responsibility | Implementation |
|----------------|----------------|
| Context Management | Builds immutable `Meta` object via `buildMetaObject()` |
| Feature Detection | Derives `FeatureFlag` set from options and URL via `buildFeatureFlags()` |
| Engine Selection | Calls `buildFallbackList()` to rank engines by capability |
| Waterfall Execution | Runs `scrapeURLLoop()` to race multiple engines |
| Retry Coordination | Catches `AddFeatureError`/`RemoveFeatureError` and adjusts flags |
| Result Processing | Executes transformer pipeline via `executeTransformers()` |

**High-Level Flow:**

Title: scrapeURL High-Level Flow
```mermaid
graph TB
    Entry["scrapeURL(id, url, options,<br/>internalOptions, costTracking)"] --> BuildMeta["buildMetaObject()<br/>returns Meta"]
    
    BuildMeta --> CheckRobots{"teamFlags.checkRobotsOnScrape?"}
    CheckRobots -->|Yes| FetchRobots["fetchRobotsTxt()<br/>isUrlAllowedByRobots()"]
    CheckRobots -->|No| InitRetry
    FetchRobots -->|Blocked| ReturnDenial["return { success: false,<br/>error: CrawlDenialError }"]
    FetchRobots -->|Allowed| InitRetry
    
    InitRetry["Initialize ScrapeRetryTracker"] --> RetryLoop{"Retry loop"}
    
    RetryLoop --> CallLoop["result = scrapeURLLoop(meta)"]
    CallLoop --> Success["return { success: true,<br/>document, unsupportedFeatures }"]
    
    CallLoop -->|AddFeatureError| AddFlags["meta.featureFlags.add(flags)<br/>meta.pdfPrefetch = prefetch<br/>retryTracker.record()"]
    AddFlags --> RetryLoop
    
    CallLoop -->|RemoveFeatureError| RemFlags["meta.featureFlags.delete(flags)<br/>retryTracker.record()"]
    RemFlags --> RetryLoop
    
    CallLoop -->|PDFAntibotError| CheckPrefetch{"meta.pdfPrefetch<br/>!== undefined?"}
    CheckPrefetch -->|Yes| Fail["throw error"]
    CheckPrefetch -->|No| RemPDF["meta.featureFlags.delete('pdf')<br/>retryTracker.record()"]
    RemPDF --> RetryLoop
    
    CallLoop -->|Other Error| Fail
```

**Sources:** [apps/api/src/scraper/scrapeURL/index.ts:1-207](), [apps/api/src/scraper/scrapeURL/engines/index.ts:1-1127]()

---

## Meta Object Construction

The `Meta` object defined at [apps/api/src/scraper/scrapeURL/index.ts:164-207]() carries all scrape context through the pipeline. It is built during the initialization phase of a scrape request.

**Type Definition:**

```typescript
export type Meta = {
  id: string;
  url: string;
  rewrittenUrl?: string;
  options: ScrapeOptions & { skipTlsVerification: boolean };
  internalOptions: InternalOptions;
  logger: Logger;
  abort: AbortManager;
  featureFlags: Set<FeatureFlag>;
  mock: MockState | null;
  exchangeProviderId?: string;
  imageOcrGate: ImageOcrGate;
  pdfPrefetch?: {
    filePath: string;
    url?: string;
    status: number;
    proxyUsed: "basic" | "stealth";
    contentType?: string;
    gcsReference?: {
      uri: string;
      sha256?: string;
      sizeBytes?: number;
      generation?: string;
    };
  } | null;
};
```

**Key Construction Details:**

- **skipTlsVerification default:** Set based on user configuration or fallback rules [apps/api/src/scraper/scrapeURL/index.ts:168]().
- **Abort hierarchy:** Creates `AbortManager` with optional timeout handling [apps/api/src/scraper/scrapeURL/index.ts:171]().
- **Mock support:** Loads mock data for testing when `useMock` option provided [apps/api/src/scraper/scrapeURL/index.ts:173]().

**Sources:** [apps/api/src/scraper/scrapeURL/index.ts:132-207]()

---

## Engine Catalog

Firecrawl supports multiple scraping engines, each optimized for different scenarios. Engines are defined in [apps/api/src/scraper/scrapeURL/engines/index.ts:53-69]().

| Engine | Purpose |
|--------|---------|
| `exchange` | High-performance enterprise proxy engine |
| `index` | Cache-first engine; checks index database for pre-scraped content |
| `index;documents` | Cache engine variant for PDF/document files |
| `fire-engine;chrome-cdp` | Chrome DevTools Protocol engine via Fire Engine service |
| `fire-engine(retry);chrome-cdp` | Retry variant of chrome-cdp with different settings |
| `fire-engine;chrome-cdp;stealth` | CDP engine with stealth proxy mode |
| `fire-engine;tlsclient` | TLS client for fast, lightweight scraping |
| `playwright` | Local Playwright fallback |
| `fetch` | Simple HTTP fetch for static content |
| `pdf` | Specialty engine for PDF processing |
| `document` | Specialty engine for DOCX, XLSX, ODT, RTF files |
| `image` | Engine for image OCR processing |
| `wikipedia` | Dedicated Wikipedia Enterprise API integration |
| `x-twitter` | Dedicated X/Twitter scraping engine |

**Sources:** [apps/api/src/scraper/scrapeURL/engines/index.ts:53-105]()

---

## Feature Flags System

The feature flag system translates user scrape options into standardized engine requirements.

### Feature Flag Types

The following feature flags are defined in [apps/api/src/scraper/scrapeURL/engines/index.ts:107-125]():
`actions, waitFor, screenshot, screenshot@fullScreen, pdf, document, image, audio, video, atsv, location, mobile, skipTlsVerification, useFastMode, stealthProxy, branding, disableAdblock`.

| Feature Flag | Priority | Description |
|--------------|----------|-------------|
| `pdf`, `document`, `image`, `audio`, `video` | 100 | Specialty file types or media extraction |
| `atsv`, `useFastMode` | 90 | Anti-bot solver or lightweight mode |
| `actions`, `stealthProxy`, `branding` | 20 | Browser interactions or stealth requirements |
| `screenshot`, `location`, `mobile`, `skipTlsVerification` | 10 | Browser features or geolocation |
| `waitFor` | 1 | Page settlement wait |

**Sources:** [apps/api/src/scraper/scrapeURL/engines/index.ts:107-151]()

---

## Engine Selection via buildFallbackList()

The fallback engine chain is dynamically compiled based on the active `FeatureFlag` set and engine availability checks (e.g., `useFireEngine`, `usePlaywright`, `useIndex`). 

### Selection Algorithm

Title: Engine Fallback Construction
```mermaid
graph TB
    Start["Request Incoming"] --> CheckForced{"InternalOptions.forceEngine?"}
    CheckForced -->|Yes| ForceSpecific["Use forced engine handler"]
    CheckForced -->|No| GatherEnabled["Filter engines by config and FeatureFlags"]
    GatherEnabled --> ScoreAndSort["Sort by capability score and fallback sequence"]
    ScoreAndSort --> ReturnList["Return Engine[] fallback chain"]
```

**Sources:** [apps/api/src/scraper/scrapeURL/engines/index.ts:83-105]()

---

## Waterfall Execution and Retry Logic

The orchestrator manages retries via `ScrapeRetryTracker` [apps/api/src/scraper/scrapeURL/retryTracker.ts]() and handles structural error signals such as `AddFeatureError`, `RemoveFeatureError`, and `PDFAntibotError`.

### Error Recovery Mechanism

Title: Retry and Feature Adjustment Loop
```mermaid
graph TB
    Execute["Execute Scrape Engine"] --> CatchError{Error Thrown?}
    CatchError -->|AddFeatureError| AddFlag["Add required feature flag<br/>Record attempt in retryTracker"]
    AddFlag --> Execute
    CatchError -->|PDFAntibotError| DropPdf["Remove 'pdf' flag<br/>Retry without specialty engine"]
    DropPdf --> Execute
    CatchError -->|EngineUnsuccessful| NextEngine["Move to next engine in fallback list"]
    NextEngine --> Execute
```

**Sources:** [apps/api/src/scraper/scrapeURL/error.ts:64-94](), [apps/api/src/scraper/scrapeURL/retryTracker.ts]()

---

## Fire Engine Integration

Fire Engine is the primary browser-based engine. It follows a poll-based architecture for long-running jobs using `performFireEngineScrape` and `fireEngineCheckStatus`.

Title: Fire Engine Scrape Workflow
```mermaid
graph LR
    subgraph Firecrawl_API
        FE_PERF["performFireEngineScrape"]
        FE_CHECK["fireEngineCheckStatus"]
    end
    subgraph Fire_Engine_Service
        FE_SCRAPE["/scrape"]
        FE_STATUS["/scrape/:jobId"]
    end
    
    FE_PERF -->|POST| FE_SCRAPE
    FE_SCRAPE -->|jobId| FE_PERF
    FE_PERF -->|Loop: GET| FE_STATUS
    FE_STATUS -->|Completed| FE_PERF
```

**Polling Loop & Error Handling:**
The `performFireEngineScrape` function at [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-193]() polls for job completion, handling `StillProcessingError` and various `EngineError` types. If a job fails with a `retryWithStealth` signal, it escalates to stealth proxies [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:193-210]().

**Sources:** [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-193](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:149-239]()

---

# Page: Scraping Engines

# Scraping Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/cost-tracking-helpers.ts](apps/api/src/__tests__/snips/cost-tracking-helpers.ts)
- [apps/api/src/__tests__/snips/job-log.ts](apps/api/src/__tests__/snips/job-log.ts)
- [apps/api/src/__tests__/snips/v2/developer.test.ts](apps/api/src/__tests__/snips/v2/developer.test.ts)
- [apps/api/src/__tests__/snips/v2/endpoint-feedback.test.ts](apps/api/src/__tests__/snips/v2/endpoint-feedback.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-image-ocr.test.ts](apps/api/src/__tests__/snips/v2/scrape-image-ocr.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-lockdown.test.ts](apps/api/src/__tests__/snips/v2/scrape-lockdown.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-mislabeled-files.test.ts](apps/api/src/__tests__/snips/v2/scrape-mislabeled-files.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-x-twitter.test.ts](apps/api/src/__tests__/snips/v2/scrape-x-twitter.test.ts)
- [apps/api/src/controllers/v2/__tests__/research-proxy-zdr.test.ts](apps/api/src/controllers/v2/__tests__/research-proxy-zdr.test.ts)
- [apps/api/src/controllers/v2/parse-upload.ts](apps/api/src/controllers/v2/parse-upload.ts)
- [apps/api/src/lib/ai-usage-telemetry.test.ts](apps/api/src/lib/ai-usage-telemetry.test.ts)
- [apps/api/src/lib/ai-usage-telemetry.ts](apps/api/src/lib/ai-usage-telemetry.ts)
- [apps/api/src/lib/generic-ai.ts](apps/api/src/lib/generic-ai.ts)
- [apps/api/src/lib/image-ocr-gate.test.ts](apps/api/src/lib/image-ocr-gate.test.ts)
- [apps/api/src/lib/image-ocr-gate.ts](apps/api/src/lib/image-ocr-gate.ts)
- [apps/api/src/lib/xai-x-search.test.ts](apps/api/src/lib/xai-x-search.test.ts)
- [apps/api/src/lib/xai-x-search.ts](apps/api/src/lib/xai-x-search.ts)
- [apps/api/src/scraper/scrapeURL/engines/fetch/index.ts](apps/api/src/scraper/scrapeURL/engines/fetch/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/image/index.ts](apps/api/src/scraper/scrapeURL/engines/image/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/playwright/index.ts](apps/api/src/scraper/scrapeURL/engines/playwright/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.proxy.test.ts](apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.proxy.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts](apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts)
- [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts](apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts)
- [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.test.ts](apps/api/src/scraper/scrapeURL/engines/x-twitter/index.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts](apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/x-twitter/url.ts](apps/api/src/scraper/scrapeURL/engines/x-twitter/url.ts)
- [apps/api/src/scraper/scrapeURL/lib/fetch.ts](apps/api/src/scraper/scrapeURL/lib/fetch.ts)
- [apps/playwright-service-ts/Dockerfile](apps/playwright-service-ts/Dockerfile)
- [apps/playwright-service-ts/README.md](apps/playwright-service-ts/README.md)
- [apps/playwright-service-ts/api.ts](apps/playwright-service-ts/api.ts)
- [apps/playwright-service-ts/helpers/get_error.ts](apps/playwright-service-ts/helpers/get_error.ts)
- [apps/playwright-service-ts/package.json](apps/playwright-service-ts/package.json)
- [apps/playwright-service-ts/pnpm-lock.yaml](apps/playwright-service-ts/pnpm-lock.yaml)
- [apps/playwright-service-ts/pnpm-workspace.yaml](apps/playwright-service-ts/pnpm-workspace.yaml)
- [apps/playwright-service-ts/tsconfig.json](apps/playwright-service-ts/tsconfig.json)
- [apps/test-site/public/client-redirect.html](apps/test-site/public/client-redirect.html)

</details>



## Purpose and Scope

Scraping engines are the backend implementations that fetch and extract content from URLs across Firecrawl. Each engine provides unique performance characteristics, anti-bot mechanisms, parser integrations, and protocol supports. The scraping orchestrator evaluates requested options and target URLs to select and fallback between these engines.

This page provides full technical documentation for each scraping engine type (`fire-engine`, `playwright`, `fetch`, `index`, `pdf`, `document`, `image`, `x-twitter`, and exchange-routed integrations), their code entities, safety validations, and capabilities. For orchestrator fallback chains, see [scrapeURL Orchestrator](#6.1); for content transformation pipelines, see [Transformer Pipeline](#6.4).

**Sources:** [apps/api/src/scraper/scrapeURL/engines/index.ts:1-223]()

---

## Engine Architecture and Code Entity Mapping

To bridge natural language descriptions of engine subsystems to the underlying codebase, the following diagram maps architectural concepts directly to their defining file paths, exported functions, and handlers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Orchestrator["Scrape Orchestrator"]
        FireEngineSys["Fire Engine Service"]
        PlaywrightSys["Playwright Microservice"]
        FetchSys["Undici HTTP Fetcher"]
        SpecialtySys["Specialty File & OCR Handlers"]
        XTwitterSys["xAI Grok Social Engine"]
    end

    subgraph "CodeEntitySpace"
        OrchCode["scrapeURL() in apps/api/src/scraper/scrapeURL/index.ts"]
        FECode["scrapeURLWithFireEngineChromeCDP() / scrapeURLWithFireEngineTLSClient()"]
        PWCode["scrapeURLWithPlaywright() in apps/api/src/scraper/scrapeURL/engines/playwright/index.ts"]
        FetchCode["scrapeURLWithFetch() in apps/api/src/scraper/scrapeURL/engines/fetch/index.ts"]
        SafeFetchCode["getSecureDispatcher() & rejectPrivateIPLiteralTargets() in apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts"]
        SpecialtyCode["specialtyScrapeCheck() & feResToFilePrefetch() in apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts"]
        XTwitterCode["scrapeURLWithXTwitter() in apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts"]
    end

    Orchestrator --> OrchCode
    FireEngineSys --> FECode
    PlaywrightSys --> PWCode
    FetchSys --> FetchCode
    FetchSys --> SafeFetchCode
    SpecialtySys --> SpecialtyCode
    XTwitterSys --> XTwitterCode
```

**Sources:** [apps/api/src/scraper/scrapeURL/engines/playwright/index.ts:1-67](), [apps/api/src/scraper/scrapeURL/engines/fetch/index.ts:1-233](), [apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts:1-145](), [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts:1-194](), [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:1-252]()

---

## Engine Types and Availability Matrix

Firecrawl supports diverse scraping engines enabled dynamically via environment variables and capability requirements:

| Engine Type | Identifier | Enabled Condition | Primary Implementation File |
|------------|------------|-------------------|-----------------------------|
| **X (Twitter)** | `x-twitter` | `XAI_API_KEY` configured | `apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts` [apps/api/src/scraper/scrapeURL/engines/index.ts:71-73]() |
| **Wikipedia** | `wikipedia` | `WIKIPEDIA_ENTERPRISE_USERNAME` set | `apps/api/src/scraper/scrapeURL/engines/index.ts:66-70]() |
| **Index (Cache)** | `index` | `useIndex` option enabled | `apps/api/src/scraper/scrapeURL/engines/index.ts:78]() |
| **Index Documents** | `index;documents` | `useIndex` option enabled | `apps/api/src/scraper/scrapeURL/engines/index.ts:78]() |
| **Fire Engine (CDP)** | `fire-engine;chrome-cdp` | `FIRE_ENGINE_BETA_URL` configured | `apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts` [apps/api/src/scraper/scrapeURL/engines/index.ts:81]() |
| **Fire Engine (Stealth)**| `fire-engine;chrome-cdp;stealth` | `FIRE_ENGINE_BETA_URL` configured | `apps/api/src/scraper/scrapeURL/engines/index.ts:82]() |
| **Fire Engine (TLS)** | `fire-engine;tlsclient` | `FIRE_ENGINE_BETA_URL` configured | `apps/api/src/scraper/scrapeURL/engines/index.ts:85]() |
| **Playwright** | `playwright` | `PLAYWRIGHT_MICROSERVICE_URL` set | `apps/api/src/scraper/scrapeURL/engines/playwright/index.ts:1-68` [apps/api/src/scraper/scrapeURL/engines/index.ts:89]() |
| **Fetch** | `fetch` | Always available | `apps/api/src/scraper/scrapeURL/engines/fetch/index.ts:1-234` [apps/api/src/scraper/scrapeURL/engines/index.ts:90]() |
| **PDF** | `pdf` | Always available | `apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts` [apps/api/src/scraper/scrapeURL/engines/index.ts:91]() |
| **Document** | `document` | Always available | `apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts` [apps/api/src/scraper/scrapeURL/engines/index.ts:92]() |

**Sources:** [apps/api/src/scraper/scrapeURL/engines/index.ts:60-93]()

---

## Detailed Engine Subsystems

### 1. Fire Engine Integration
Fire Engine is an external high-performance service providing advanced browser automation via Chrome CDP (`fire-engine;chrome-cdp`) and high-speed TLS fingerprint impersonation (`fire-engine;tlsclient`). 

- **Execution Flow**: Requests are submitted via HTTP POST to Fire Engine. If asynchronous processing is reported (`processing: true` with a `jobId`), the scraper polls `fireEngineCheckStatus` at 500ms intervals [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:87-192]().
- **Large Payloads & GCS**: When payloads exceed inline limits, Fire Engine uploads bytes to Google Cloud Storage and returns a GCS reference. The engine downloads or server-side copies files via `downloadFireEngineGcsFile` [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts:47-63]().

### 2. Playwright Engine
The Playwright engine delegates browser tasks to `apps/playwright-service-ts`, a dedicated Express/Playwright microservice [apps/playwright-service-ts/api.ts:1-20]:
- **Concurrency Control**: Enforces `MAX_CONCURRENT_PAGES` using an internal `Semaphore` implementation [apps/playwright-service-ts/api.ts:26-29,122-160]().
- **SSRF Guardrails**: Validates target URLs via `assertSafeTargetUrl` and `isInternalHost` to block private/internal IP ranges and local loopbacks, unless `ALLOW_LOCAL_WEBHOOKS` is explicitly enabled [apps/playwright-service-ts/api.ts:47-86]().
- **Proxy Tunneling**: Utilizes `proxy-chain` (`startSSRFProxy`) to route requests securely through upstream proxies [apps/playwright-service-ts/api.ts:99-115]().

```mermaid
graph TD
    subgraph "PlaywrightServiceExecution"
        APIEntry["express.post('/') in apps/playwright-service-ts/api.ts"]
        AcquireSemaphore["pageSemaphore.acquire()"]
        CheckUrl["assertSafeTargetUrl()"]
        ProxyServer["proxy-chain Server"]
        BrowserLaunch["chromium.launchContext()"]
    end

    APIEntry --> AcquireSemaphore
    AcquireSemaphore --> CheckUrl
    CheckUrl --> ProxyServer
    ProxyServer --> BrowserLaunch
```

**Sources:** [apps/playwright-service-ts/api.ts:1-265](), [apps/api/src/scraper/scrapeURL/engines/playwright/index.ts:1-67]()

### 3. Fetch Engine
The fetch engine (`scrapeURLWithFetch`) executes raw HTTP requests using `undici` [apps/api/src/scraper/scrapeURL/engines/fetch/index.ts:86-229]:
- **Security Dispatcher**: Uses `getSecureDispatcher` configured with `rejectPrivateIPLiteralTargets` and `proxy-chain` interceptors to prevent SSRF and secure TLS verification [apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts:28-137]().
- **Robustness**: Relies on `robustFetch` for automated retries with cool-downs and Zod validation schemas [apps/api/src/scraper/scrapeURL/lib/fetch.ts:45-64]().
- **Charset Detection**: Inspects HTTP headers and HTML `<meta charset="...">` tags to decode buffer payloads reliably via `decodeHtmlBuffer` [apps/api/src/scraper/scrapeURL/engines/fetch/index.ts:13-84]().

**Sources:** [apps/api/src/scraper/scrapeURL/engines/fetch/index.ts:1-233](), [apps/api/src/scraper/scrapeURL/lib/fetch.ts:1-125](), [apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts:1-145]()

### 4. Index Engine
The index engine retrieves recently scraped content and cached results directly from the storage layer when `useIndex` is active, bypassing live network fetches and optimizing latency for repeated or precrawled URLs [apps/api/src/scraper/scrapeURL/engines/index.ts:78]().

### 5. PDF, Document, and Image Engines
Specialized parser engines process binary downloads captured during browser handoffs:
- **Magic Byte Sniffing**: `matchHandoffSignature` inspects leading buffer bytes (`%PDF-`, ZIP/OOXML `PK\x03\x04`, OLE2/CFB headers) to correctly classify mislabeled downloads (e.g., files served as `application/octet-stream`) [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts:138-190]().
- **Image OCR Handoff**: `sniffImageHandoff` sniffs raster image base64 payloads to verify supported MIME types before passing them to OCR pipelines under the `IMAGE_OCR_ENABLED` flag [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts:124-135](), [apps/api/src/__tests__/snips/v2/scrape-image-ocr.test.ts:28-34]().

**Sources:** [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts:1-393](), [apps/api/src/__tests__/snips/v2/scrape-image-ocr.test.ts:1-45]()

### 6. X (Twitter) Engine
The `x-twitter` engine (`scrapeURLWithXTwitter`) handles Twitter/X post and profile extraction using the xAI Grok SDK (`grok-4-1-fast-non-reasoning`) combined with live xSearch capabilities [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:1-252]:
- **URL Parsing**: Validates and parses URLs via `parseXTwitterUrl` to distinguish user profile targets from individual posts/threads [apps/api/src/scraper/scrapeURL/engines/x-twitter/url.ts]() [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:240-244]().
- **Cost Tracking**: Computes token usage alongside per-item xSearch fees using `recordGrokCost` and `xSearchCost` [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:39-70]().

**Sources:** [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:1-252]()

### 7. Exchange Routing & External Tools
Exchange routing allows Firecrawl to route requests dynamically to specialized third-party data sources, developer search indices (such as `/v2/search/developer` backed by research proxies) [apps/api/src/__tests__/snips/v2/developer.test.ts:6-15](), and marketplace retrieval tools while preserving unified credit billing, Zero Data Retention (ZDR) redaction, and telemetry.

**Sources:** [apps/api/src/__tests__/snips/v2/developer.test.ts:1-190]()

---

# Page: Fire Engine Integration

# Fire Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/lib/error-serde.ts](apps/api/src/lib/error-serde.ts)
- [apps/api/src/lib/error.ts](apps/api/src/lib/error.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts)
- [apps/api/src/scraper/scrapeURL/engines/index.ts](apps/api/src/scraper/scrapeURL/engines/index.ts)
- [apps/api/src/scraper/scrapeURL/error.ts](apps/api/src/scraper/scrapeURL/error.ts)
- [apps/api/src/scraper/scrapeURL/index.ts](apps/api/src/scraper/scrapeURL/index.ts)

</details>



## Purpose and Scope

This page documents the technical integration between Firecrawl's scraping engine and **Fire Engine**, an external browser automation service responsible for handling JavaScript-heavy websites, anti-bot protection mechanisms, and complex multi-step browser interactions. Fire Engine exposes multiple specialized engines—primarily Chrome CDP and TLS Client—optimized for distinct performance, stealth, and feature-support profiles.

---

## Fire Engine Service Overview

Fire Engine operates as a dedicated microservice outside the main API process, maintaining its own browser execution pool, proxy management, and job lifecycle queues. 

Key architectural characteristics include:
- **Asynchronous Job Model**: Scrapes are submitted to Fire Engine via HTTP POST and tracked through an asynchronous polling mechanism (`fireEngineCheckStatus()`) [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-151]().
- **Dual Engine Routing**: Supports both `chrome-cdp` for full browser interaction and `tlsclient` for rapid TLS fingerprint emulation [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:89-108]().
- **GCS Result Offloading**: Large payloads or documents (such as large PDFs) are offloaded to Google Cloud Storage (GCS) and referenced via `docUrl` [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:166-173]().

The service base URLs are controlled via environment settings (`FIRE_ENGINE_BETA_URL` and `FIRE_ENGINE_STAGING_URL`) [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:212-215]().

### System Architecture and Code Entities

The diagram below maps system components to their concrete implementation classes and modules.

```mermaid
graph TB
    subgraph "API Space"
        ScrapeURL["scrapeURL() apps/api/src/scraper/scrapeURL/index.ts"]
        Fallback["buildFallbackList() apps/api/src/scraper/scrapeURL/engines/index.ts"]
    end

    subgraph "Engine Layer"
        CDPHandler["scrapeURLWithFireEngineChromeCDP() apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts"]
        TLSHandler["scrapeURLWithFireEngineTLSClient() apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts"]
        Perform["performFireEngineScrape() apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts"]
    end

    subgraph "Integration Layer"
        ScrapeReq["fireEngineScrape() apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts"]
        CheckStat["fireEngineCheckStatus() apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts"]
        DelJob["fireEngineDelete() apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts"]
        GCS["getDocFromGCS() apps/api/src/lib/gcs-jobs.ts"]
    end

    subgraph "External Service"
        FE["Fire Engine Service"]
    end

    ScrapeURL --> Fallback
    Fallback --> CDPHandler
    Fallback --> TLSHandler
    CDPHandler --> Perform
    TLSHandler --> Perform
    Perform --> ScrapeReq
    Perform --> CheckStat
    Perform --> DelJob
    ScrapeReq --> FE
    CheckStat --> FE
    CheckStat --> GCS
    DelJob --> FE
```
Sources: [apps/api/src/scraper/scrapeURL/index.ts:1-28](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:1-85](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:212-225](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:149-174]()

---

## Engine Types and Feature Support

Fire Engine registers several engine identifiers depending on proxy options and retry state [apps/api/src/scraper/scrapeURL/engines/index.ts:53-70](). 

| Engine Identifier | Target Protocol / Mode | Key Capabilities |
|-------------------|------------------------|------------------|
| `fire-engine;chrome-cdp` | Chrome DevTools Protocol | Actions, JavaScript execution, screenshots, mobile emulation, location overrides |
| `fire-engine;chrome-cdp;stealth` | CDP + Stealth Proxy | Enhanced evasive proxy routing and fingerprint randomization |
| `fire-engine;tlsclient` | TLS Fingerprint Client | High-throughput raw HTTP/HTML retrieval with custom TLS handshakes |

Sources: [apps/api/src/scraper/scrapeURL/engines/index.ts:53-70](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:89-108]()

---

## Chrome CDP Engine

The `chrome-cdp` engine is instantiated when requests require full DOM rendering, visual snapshots, or programmatic browser interactions (`InternalAction[]`) [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:89-102](). 

Key configuration properties accepted by the request schema include:
- `skipTlsVerification`: Disables strict SSL certificate validation [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:91]()
- `pdfMaxSize`: Team-scoped size ceiling for large-PDF GCS handoffs [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:92-94]()
- `actions`: Array of interactive operations (clicks, key presses, scrolling) [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:95]()
- `profile`: Persistent browser profile ownership configuration [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:101]()

Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:89-102]()

---

## TLS Client Engine

The `tlsclient` engine bypasses browser rendering overhead for targets that only require transport-layer fingerprint compliance [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:104-108]().

Supported parameters include:
- `atsv`: Anti-bot solver flag for legacy v0 requests [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:106]()
- `disableJsDom`: Disables DOM emulation parsing during tls-client execution [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:107]()

Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:104-108]()

---

## Request Lifecycle and Polling Mechanism

The core execution wrapper `performFireEngineScrape()` manages job submission, iterative polling with error bounds, clean deletion on failure, and GCS object retrieval [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-193]().

```mermaid
sequenceDiagram
    participant API as performFireEngineScrape()
    participant FE as Fire Engine API
    participant GCS as getDocFromGCS()

    API->>FE: fireEngineScrape() POST /scrape
    FE-->>API: { processing: true, jobId: "uuid" }

    loop Polling Loop (Max 3 error limits)
        API->>FE: fireEngineCheckStatus() GET /scrape/{jobId}
        alt Still Processing
            FE-->>API: StillProcessingError
            Note over API,FE: Backoff and retry
        else Completed
            FE-->>API: Success Response (inline content or docUrl)
        end
    end

    alt docUrl Present
        API->>GCS: getDocFromGCS(docId)
        GCS-->>API: Content Bytes
    end

    API->>FE: fireEngineDelete() DELETE /scrape/{jobId}
```
Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-193](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:149-174](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts:7-30]()

### Content Retrieval from GCS
When Fire Engine completes a scrape job containing a `docUrl` property instead of direct inline `content`, `fireEngineCheckStatus()` automatically fetches the document payload out-of-band via `getDocFromGCS()` using the object identifier [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:166-173]().

Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:166-173]()

---

## Error Handling and Transportable Errors

Errors returned by Fire Engine checks or HTTP requests are caught and mapped into specific domain error classes and `TransportableError` codes [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:175-284](), [apps/api/src/lib/error-serde.ts:54-114]().

| Fire Engine Condition | Thrown Error Class | Transportable Error Code |
|-----------------------|-------------------|--------------------------|
| Chrome SSL / Certificate Failure | `SSLError` | `SCRAPE_SSL_ERROR` |
| DNS Resolution Failure | `DNSResolutionError` | `SCRAPE_DNS_RESOLUTION_ERROR` |
| Proxy Pool Exhaustion | `ProxySelectionError` | `SCRAPE_PROXY_SELECTION_ERROR` |
| Unsupported Binary File | `UnsupportedFileError` | `SCRAPE_UNSUPPORTED_FILE_ERROR` |
| Site Protection Trigger | `SiteRestrictionError` | `SCRAPE_SITE_RESTRICTION_BLOCKED` |

Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:175-284](), [apps/api/src/lib/error-serde.ts:54-114]()

---

# Page: Transformer Pipeline

# Transformer Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-go-html-to-md-service.yml](.github/workflows/test-go-html-to-md-service.yml)
- [apps/api/native/src/engpicker.rs](apps/api/native/src/engpicker.rs)
- [apps/api/native/src/html.rs](apps/api/native/src/html.rs)
- [apps/api/native/src/logging.rs](apps/api/native/src/logging.rs)
- [apps/api/sharedLibs/go-html-to-md/go.mod](apps/api/sharedLibs/go-html-to-md/go.mod)
- [apps/api/sharedLibs/go-html-to-md/go.sum](apps/api/sharedLibs/go-html-to-md/go.sum)
- [apps/api/sharedLibs/go-html-to-md/html-to-markdown.go](apps/api/sharedLibs/go-html-to-md/html-to-markdown.go)
- [apps/api/src/__tests__/lib/branding/branding-script-buttons.test.ts](apps/api/src/__tests__/lib/branding/branding-script-buttons.test.ts)
- [apps/api/src/__tests__/lib/branding/llm-cost-tracking.test.ts](apps/api/src/__tests__/lib/branding/llm-cost-tracking.test.ts)
- [apps/api/src/__tests__/lib/branding/llm-failure-fallback.test.ts](apps/api/src/__tests__/lib/branding/llm-failure-fallback.test.ts)
- [apps/api/src/__tests__/lib/branding/llm-schema-shaped-answer.test.ts](apps/api/src/__tests__/lib/branding/llm-schema-shaped-answer.test.ts)
- [apps/api/src/__tests__/lib/branding/llm-telemetry.test.ts](apps/api/src/__tests__/lib/branding/llm-telemetry.test.ts)
- [apps/api/src/__tests__/lib/branding/processor-text-color.test.ts](apps/api/src/__tests__/lib/branding/processor-text-color.test.ts)
- [apps/api/src/__tests__/snips/metadata-concat.test.ts](apps/api/src/__tests__/snips/metadata-concat.test.ts)
- [apps/api/src/__tests__/snips/v1/scrape.test.ts](apps/api/src/__tests__/snips/v1/scrape.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-branding.test.ts](apps/api/src/__tests__/snips/v2/scrape-branding.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-query.test.ts](apps/api/src/__tests__/snips/v2/scrape-query.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape.test.ts](apps/api/src/__tests__/snips/v2/scrape.test.ts)
- [apps/api/src/controllers/v0/crawl-cancel.ts](apps/api/src/controllers/v0/crawl-cancel.ts)
- [apps/api/src/controllers/v0/keyAuth.ts](apps/api/src/controllers/v0/keyAuth.ts)
- [apps/api/src/controllers/v1/crawl-cancel.ts](apps/api/src/controllers/v1/crawl-cancel.ts)
- [apps/api/src/controllers/v2/crawl-cancel.ts](apps/api/src/controllers/v2/crawl-cancel.ts)
- [apps/api/src/lib/__tests__/html-to-markdown.test.ts](apps/api/src/lib/__tests__/html-to-markdown.test.ts)
- [apps/api/src/lib/__tests__/html-transformer.test.ts](apps/api/src/lib/__tests__/html-transformer.test.ts)
- [apps/api/src/lib/branding/llm.ts](apps/api/src/lib/branding/llm.ts)
- [apps/api/src/lib/branding/logo-selector.ts](apps/api/src/lib/branding/logo-selector.ts)
- [apps/api/src/lib/branding/merge.ts](apps/api/src/lib/branding/merge.ts)
- [apps/api/src/lib/branding/processor.ts](apps/api/src/lib/branding/processor.ts)
- [apps/api/src/lib/branding/prompt.ts](apps/api/src/lib/branding/prompt.ts)
- [apps/api/src/lib/branding/schema.ts](apps/api/src/lib/branding/schema.ts)
- [apps/api/src/lib/branding/transformer.ts](apps/api/src/lib/branding/transformer.ts)
- [apps/api/src/lib/branding/types.ts](apps/api/src/lib/branding/types.ts)
- [apps/api/src/lib/extract/usage/model-prices.ts](apps/api/src/lib/extract/usage/model-prices.ts)
- [apps/api/src/lib/html-to-markdown.ts](apps/api/src/lib/html-to-markdown.ts)
- [apps/api/src/scraper/scrapeURL/__tests__/shouldCheckRobots.test.ts](apps/api/src/scraper/scrapeURL/__tests__/shouldCheckRobots.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/branding-script/buttons.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/branding-script/buttons.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/branding-script/constants.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/branding-script/constants.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/branding-script/elements.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/branding-script/elements.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/branding-script/helpers.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/branding-script/helpers.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/brandingScript.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/brandingScript.ts)
- [apps/api/src/scraper/scrapeURL/lib/__tests__/extractLinks.test.ts](apps/api/src/scraper/scrapeURL/lib/__tests__/extractLinks.test.ts)
- [apps/api/src/scraper/scrapeURL/lib/extractLinks.ts](apps/api/src/scraper/scrapeURL/lib/extractLinks.ts)
- [apps/api/src/scraper/scrapeURL/lib/extractMetadata.ts](apps/api/src/scraper/scrapeURL/lib/extractMetadata.ts)
- [apps/api/src/scraper/scrapeURL/lib/extractSmartScrape.test.ts](apps/api/src/scraper/scrapeURL/lib/extractSmartScrape.test.ts)
- [apps/api/src/scraper/scrapeURL/lib/extractSmartScrape.ts](apps/api/src/scraper/scrapeURL/lib/extractSmartScrape.ts)
- [apps/api/src/scraper/scrapeURL/lib/promptInjectionGuard.test.ts](apps/api/src/scraper/scrapeURL/lib/promptInjectionGuard.test.ts)
- [apps/api/src/scraper/scrapeURL/lib/promptInjectionGuard.ts](apps/api/src/scraper/scrapeURL/lib/promptInjectionGuard.ts)
- [apps/api/src/scraper/scrapeURL/lib/removeUnwantedElements.ts](apps/api/src/scraper/scrapeURL/lib/removeUnwantedElements.ts)
- [apps/api/src/scraper/scrapeURL/lib/smartScrape.ts](apps/api/src/scraper/scrapeURL/lib/smartScrape.ts)
- [apps/api/src/scraper/scrapeURL/postprocessors/__tests__/youtube.test.ts](apps/api/src/scraper/scrapeURL/postprocessors/__tests__/youtube.test.ts)
- [apps/api/src/scraper/scrapeURL/postprocessors/youtube.ts](apps/api/src/scraper/scrapeURL/postprocessors/youtube.ts)
- [apps/api/src/scraper/scrapeURL/shouldCheckRobots.ts](apps/api/src/scraper/scrapeURL/shouldCheckRobots.ts)
- [apps/api/src/scraper/scrapeURL/transformers/__tests__/audio.test.ts](apps/api/src/scraper/scrapeURL/transformers/__tests__/audio.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/__tests__/sendToSearchIndex.test.ts](apps/api/src/scraper/scrapeURL/transformers/__tests__/sendToSearchIndex.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/__tests__/video.test.ts](apps/api/src/scraper/scrapeURL/transformers/__tests__/video.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/agent.ts](apps/api/src/scraper/scrapeURL/transformers/agent.ts)
- [apps/api/src/scraper/scrapeURL/transformers/audio.ts](apps/api/src/scraper/scrapeURL/transformers/audio.ts)
- [apps/api/src/scraper/scrapeURL/transformers/calculateCost.test.ts](apps/api/src/scraper/scrapeURL/transformers/calculateCost.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/index.ts](apps/api/src/scraper/scrapeURL/transformers/index.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts)
- [apps/api/src/scraper/scrapeURL/transformers/query.test.ts](apps/api/src/scraper/scrapeURL/transformers/query.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/query.ts](apps/api/src/scraper/scrapeURL/transformers/query.ts)
- [apps/api/src/scraper/scrapeURL/transformers/video.ts](apps/api/src/scraper/scrapeURL/transformers/video.ts)
- [apps/api/src/types/branding.ts](apps/api/src/types/branding.ts)
- [apps/go-html-to-md-service/Dockerfile](apps/go-html-to-md-service/Dockerfile)
- [apps/go-html-to-md-service/converter.go](apps/go-html-to-md-service/converter.go)
- [apps/go-html-to-md-service/go.mod](apps/go-html-to-md-service/go.mod)
- [apps/go-html-to-md-service/go.sum](apps/go-html-to-md-service/go.sum)

</details>



The Transformer Pipeline is a sequential execution engine that processes raw HTML and metadata scraped by engines into structured formats (Markdown, JSON extracts, Links, etc.). It executes a series of specialized transformers that enhance, enrich, and filter the document based on the requested `formats` in the API request.

## Pipeline Architecture

### Transformer Execution Flow

The pipeline is orchestrated by the transformer flow in [apps/api/src/scraper/scrapeURL/transformers/index.ts:35-38](). It follows a strict sequential order to ensure data dependencies (e.g., Markdown requires cleaned HTML) are satisfied.

```mermaid
graph TB
    EngineResult["EngineScrapeResult<br/>(from scraping engine)"]
    Document["Document Object"]
    
    subgraph "Core Derivations"
        T1["deriveMetadataFromRawHTML"]
        T2["deriveHTMLFromRawHTML"]
        T3["deriveMarkdownFromHTML"]
        T4["extractLinks"]
        T5["extractImages"]
    end
    
    subgraph "Format-Specific Transformers"
        T6["performLLMExtract<br/>(json format)"]
        T7["performDeterministicJson<br/>(v1/v2 extraction)"]
        T8["performSummary<br/>(summary format)"]
        T9["performRedactPII<br/>(PII Redaction)"]
        T10["brandingTransformer<br/>(branding format)"]
        T11["fetchAudio / fetchVideo<br/>(Media extraction)"]
    end
    
    subgraph "Post-Processing & Persistence"
        T12["removeBase64Images"]
        T13["deriveDiff<br/>(changeTracking)"]
        T14["sendDocumentToIndex<br/>(Caching)"]
    end
    
    FinalDoc["Final Document Response"]
    
    EngineResult --> Document
    Document --> T1
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
    T5 --> T6
    T6 --> T7
    T7 --> T8
    T8 --> T9
    T9 --> T10
    T10 --> T11
    T11 --> T12
    T12 --> T13
    T13 --> T14
    T14 --> FinalDoc
```

Sources: [apps/api/src/scraper/scrapeURL/transformers/index.ts:35-38]()

## Core Transformers

### Metadata and HTML Processing

1. **`deriveMetadataFromRawHTML`**: Uses `extractMetadata` to pull OpenGraph, Twitter, and standard meta tags from the `rawHtml`. It populates `document.metadata` [apps/api/src/scraper/scrapeURL/transformers/index.ts:40-55]().
2. **`deriveHTMLFromRawHTML`**: Cleans the HTML using `htmlTransform`. This step applies `includeTags`, `excludeTags`, and `onlyMainContent` filters [apps/api/src/scraper/scrapeURL/transformers/index.ts:57-76]().
3. **`deriveMarkdownFromHTML`**: Converts cleaned HTML to Markdown using `parseMarkdown` [apps/api/src/lib/html-to-markdown.ts:52-59]() or Go/Rust native bindings. It includes a fallback mechanism: if `onlyMainContent` results in empty markdown, it retries with full content extraction [apps/api/src/scraper/scrapeURL/transformers/index.ts:168-194]().

Sources: [apps/api/src/scraper/scrapeURL/transformers/index.ts:40-76](), [apps/api/src/scraper/scrapeURL/transformers/index.ts:168-194](), [apps/api/src/lib/html-to-markdown.ts:52-59]()

### LLM Extraction (JSON Format)

The `performLLMExtract` transformer uses Large Language Models to map page content to a user-provided JSON schema.

* **Smart Model Selection**: The system automatically detects recursive schemas (containing `$ref` or `$defs`) and upgrades the model to `gpt-4.1` for better reasoning, otherwise defaulting to `gpt-4o-mini` [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:36-72]().
* **Token Management**: Content is pre-trimmed using `trimToTokenLimit` to fit within model context windows. It uses a character-based pre-trim to avoid blocking the event loop with large strings [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:207-221]().
* **Schema Normalization**: Schemas are processed via `normalizeSchema` to ensure compatibility with provider-specific constraints, such as setting `additionalProperties: false` for object types [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:112-160]().

Sources: [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:36-72](), [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:112-160](), [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:207-221]()

## Specialized Transformers

### PII Redaction

The `performRedactPII` transformer identifies and masks Sensitive Personal Information (PII) within the extracted Markdown [apps/api/src/scraper/scrapeURL/transformers/index.ts:25]() when `meta.options.redactPII` is enabled.

Sources: [apps/api/src/scraper/scrapeURL/transformers/index.ts:25](), [apps/api/src/scraper/scrapeURL/transformers/index.ts:118]()

### Branding Extraction

The `brandingTransformer` processes brand assets captured during the scrape [apps/api/src/lib/branding/transformer.ts:29-33](). It utilizes `processRawBranding` to extract logos, colors, fonts, and icons from page elements [apps/api/src/lib/branding/transformer.ts:34]().

* **Heuristic Selection**: Initially selects logos using `selectLogoWithConfidence` based on brand names and image attributes [apps/api/src/lib/branding/transformer.ts:71-73]().
* **LLM Enhancement**: Uses `enhanceBrandingWithLLM` to refine button classifications and logo selections, toggling between `gpt-4o` and `gpt-4o-mini` based on visual asset complexity [apps/api/src/lib/branding/llm.ts:106-148]().

Sources: [apps/api/src/lib/branding/transformer.ts:29-73](), [apps/api/src/lib/branding/llm.ts:106-148]()

### Audio and Video Extraction

* **Audio**: The `fetchAudio` transformer downloads and handles audio content streams [apps/api/src/scraper/scrapeURL/transformers/audio.ts:21]().
* **Video**: The `fetchVideo` transformer handles video content and associated platform links [apps/api/src/scraper/scrapeURL/transformers/video.ts:24]().

Sources: [apps/api/src/scraper/scrapeURL/transformers/audio.ts:21](), [apps/api/src/scraper/scrapeURL/transformers/video.ts:24]()

## Smart Scrape & Agentic Extraction

When the `extract` or `agent` endpoints are used, the pipeline integrates with the `smartScrape` system to perform interactive, multi-step browser extractions.

```mermaid
graph TB
    Request["Extraction Request"]
    LLM["LLM Reasoner"]
    
    subgraph "Code Entity: extractData"
        Wrap["prepareSmartScrapeSchema"]
        Call["smartScrape"]
        Process["Process Result"]
    end
    
    subgraph "External Service: Smart Scrape"
        Action["Browser Interactions<br/>(Click, Scroll, Wait)"]
        Extract["Dynamic Content Extraction"]
    end
    
    Request --> LLM
    LLM --> Wrap
    Wrap --> Call
    Call --> Action
    Action --> Extract
    Extract --> Process
```

**Implementation Details:**
* **Schema Wrapping**: The user's schema is wrapped via `prepareSmartScrapeSchema` to include control attributes such as `shouldUseSmartscrape` and `smartscrape_reasoning` [apps/api/src/scraper/scrapeURL/lib/extractSmartScrape.ts:101-131]().
* **Interactions**: If the LLM determines data is missing, it triggers a `smartScrape` execution call to the internal API service to perform corrective browser actions [apps/api/src/scraper/scrapeURL/lib/smartScrape.ts:52-111]().

Sources: [apps/api/src/scraper/scrapeURL/lib/extractSmartScrape.ts:101-131](), [apps/api/src/scraper/scrapeURL/lib/smartScrape.ts:52-111]()

## Persistence and Caching

### Indexing Service
The `sendDocumentToIndex` transformer persists the final document to the Index Service to enable fast retrieval and caching on repeated requests [apps/api/src/scraper/scrapeURL/transformers/index.ts:28]() [apps/api/src/scraper/scrapeURL/engines/index/index.ts]() .

### Change Tracking (Diff)
The `deriveDiff` transformer compares the current Markdown against a previously indexed version to calculate content deltas (`changeTracking`) [apps/api/src/scraper/scrapeURL/transformers/index.ts:20]().

Sources: [apps/api/src/scraper/scrapeURL/transformers/index.ts:20](), [apps/api/src/scraper/scrapeURL/transformers/index.ts:28]()

---

# Page: PDF and Document Processing

# PDF and Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/native/Cargo.toml](apps/api/native/Cargo.toml)
- [apps/api/native/src/document.rs](apps/api/native/src/document.rs)
- [apps/api/native/src/lib.rs](apps/api/native/src/lib.rs)
- [apps/api/native/src/pdf.rs](apps/api/native/src/pdf.rs)
- [apps/api/src/__tests__/snips/v2/document-converter.test.ts](apps/api/src/__tests__/snips/v2/document-converter.test.ts)
- [apps/api/src/__tests__/snips/v2/parse.test.ts](apps/api/src/__tests__/snips/v2/parse.test.ts)
- [apps/api/src/__tests__/snips/v2/parsers-fire-pdf-async.test.ts](apps/api/src/__tests__/snips/v2/parsers-fire-pdf-async.test.ts)
- [apps/api/src/lib/__tests__/timeoutProcessing.test.ts](apps/api/src/lib/__tests__/timeoutProcessing.test.ts)
- [apps/api/src/lib/engpicker.ts](apps/api/src/lib/engpicker.ts)
- [apps/api/src/lib/gcs-pdf-cache.ts](apps/api/src/lib/gcs-pdf-cache.ts)
- [apps/api/src/lib/native-logging.ts](apps/api/src/lib/native-logging.ts)
- [apps/api/src/routes/exchange-blocklist.ts](apps/api/src/routes/exchange-blocklist.ts)
- [apps/api/src/scraper/scrapeURL/engines/document/index.ts](apps/api/src/scraper/scrapeURL/engines/document/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDF.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDF.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFAsync.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFAsync.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFAsyncDeadline.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFAsyncDeadline.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFAsyncRouting.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFAsyncRouting.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFCache.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFCache.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFEarlyPoll.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFEarlyPoll.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/indexPageMarkdown.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/indexPageMarkdown.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/nativeBinding.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/nativeBinding.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/async.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/async.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/by-reference-flow.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/by-reference-flow.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/cache-service.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/cache-service.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/cache.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/cache.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/early-poll.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/early-poll.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/lookup.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/lookup.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/metrics.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/metrics.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/poll.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/poll.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/refresh-budget.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/refresh-budget.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/request-metadata.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/request-metadata.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/result.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/result.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/routing.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/routing.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/schema.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/schema.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/submit.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/submit.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/utils.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/utils.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/firePDF.ts](apps/api/src/scraper/scrapeURL/engines/pdf/firePDF.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts](apps/api/src/scraper/scrapeURL/engines/pdf/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/utils/downloadFile.ts](apps/api/src/scraper/scrapeURL/engines/utils/downloadFile.ts)

</details>



## Purpose and Scope

This document details Firecrawl's PDF and document processing pipeline, which handles the extraction of text, metadata, and layout elements from unstructured document formats (PDFs, DOCX, etc.) and converts them into structured markdown and HTML. The system employs a multi-tiered fallback architecture: native Rust processing (`processPdf`) for fast text extraction, Fire-PDF (synchronous and asynchronous job submission) and RunPod MinerU for OCR on complex or scanned documents, and document converters (`convertDocumentToMarkdown`) for office formats. 

For high-level routing context, see [scrapeURL Orchestrator](6.1) and [Scraping Engines](6.2).

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts:113-166](), [apps/api/src/scraper/scrapeURL/engines/document/index.ts:23-50]()

---

## PDF Detection and Routing

### URL-Based Detection and Feature Flags

The scraping orchestrator examines URL paths and content types to inject feature flags. When a `.pdf` extension or explicit flag is identified, the engine selects `scrapePDF`. 

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts:124-140]()

### Proxy Failure Safeguards

Direct downloads in file engines are guarded against proxy tunneling failures. If undici proxy tunneling fails with a non-200 CONNECT response, `fetchPdfFileGuardingProxyFailure` maps the error into a `PDFFetchProxyError` (or `DocumentFetchProxyError` for documents), letting the retry loop fall back to browser-based fetch paths.

Sources: [apps/api/src/scraper/scrapeURL/engines/utils/downloadFile.ts:76-101](), [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts:88-111]()

---

## PDF Processing Pipeline and Modes

The PDF engine supports multiple modes configured through parser options: `fast`, `auto`, and `ocr`.

```mermaid
graph TD
    Start["scrapePDF(meta)"] --> CheckMode{"options.parsers mode"}
    CheckMode -->|fast| RustOnly["processPdf() (Rust Native)"]
    CheckMode -->|auto| RustTry["processPdf() (Rust Native)"]
    CheckMode -->|ocr| OCRPath["Fire-PDF / RunPod OCR"]
    
    RustTry --> RustEval{"Eligible?"}
    RustEval -->|Yes| ReturnMarkdown["Return Native Markdown"]
    RustEval -->|No| OCRPath
    
    OCRPath --> AsyncOrSync{"Large / Async?"}
    AsyncOrSync -->|Yes| FirePdfAsync["scrapePDFWithFirePDFAsync()"]
    AsyncOrSync -->|No| FirePdfSync["scrapePDFWithFirePDF()"]

    subgraph "Code Entities"
        RustOnly --> ProcessPdf["@mendable/firecrawl-rs::processPdf"]
        FirePdfAsync --> SubmitJob["submitJob() in fire-pdf/async.ts"]
        FirePdfSync --> RobustFetch["robustFetch() in firePDF.ts"]
    end
```

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts:113-148](), [apps/api/src/controllers/v2/types.ts:20-33]()

---

## Rust Native Processing (`firecrawl_rs`)

The native Rust module (`firecrawl_rs`) relies on libraries like `pdf-inspector`, `anydoc`, and `lol_html` to inspect and convert documents efficiently without heavy Node.js memory overhead.

### Eligibility Criteria
The Rust extractor evaluates whether a PDF is suitable for direct text extraction:
- `pdfType` must be `"TextBased"`.
- Confidence score must be $\ge 0.95$.
- Layout must not be complex (e.g., multi-column tables).
- Markdown length must be non-empty.

Sources: [apps/api/native/Cargo.toml:11-36](), [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts:70-79]()

---

## Fire-PDF Asynchronous Pipeline

For large documents or long-running OCR tasks, Firecrawl utilizes Fire-PDF's asynchronous submit/poll/cache framework.

```mermaid
sequenceDiagram
    participant Worker as "scrapePDFWithFirePDFAsync()"
    participant Cache as "getPdfResultFromCache()"
    participant FirePDF as "Fire-PDF /jobs API"
    
    Worker->>Cache: "Try getPdfResultFromCache()"
    alt Cache Hit
        Cache-->>Worker: "Return CachedPdfResult"
    else Cache Miss
        Worker->>FirePDF: "POST /jobs (submitJob)"
        FirePDF-->>Worker: "202 Accepted (scrape_id)"
        loop Polling Until Terminal
            Worker->>FirePDF: "GET /jobs/:scrape_id (poll)"
            FirePDF-->>Worker: "Status: running / done"
        end
        Worker->>FirePDF: "GET /jobs/:scrape_id/result"
        FirePDF-->>Worker: "Return Markdown & Sidecars"
        Worker->>Cache: "savePdfResultToCache()"
    end
```

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/async.ts:43-125](), [apps/api/src/lib/gcs-pdf-cache.ts:62-118]()

---

## Document Converter Pipeline

Non-PDF document formats (such as DOCX, XLSX, PPTX) are handled by the document scraping engine. The engine retrieves the binary buffer and invokes Rust-based bindings for parsing.

```mermaid
graph LR
    DocStart["scrapeDocument(meta)"] --> PrefetchCheck{"documentPrefetch?"}
    PrefetchCheck -->|Yes| ReadBuffer["readFile(tempFilePath)"]
    PrefetchCheck -->|No| FetchBuffer["fetchFileToBuffer()"]
    
    ReadBuffer --> Convert["convertDocumentToMarkdown()"]
    FetchBuffer --> Convert
    
    subgraph "Native Rust Space"
        Convert --> RsDoc["firecrawl_rs::convertDocumentToMarkdown"]
    end
    
    RsDoc --> SafeHTML["safeMarkdownToHtml()"]
    SafeHTML --> FinalResult["EngineScrapeResult"]
```

Sources: [apps/api/src/scraper/scrapeURL/engines/document/index.ts:23-134]()

---

## Caching Strategy and GCS Integration

PDF and document outputs are cached in Google Cloud Storage (GCS) using SHA-256 hashes of the file contents or precomputed keys (`raw-<sha256>`).

| Cache Provider | GCS Prefix | Description |
|---|---|---|
| `runpod` | `pdf-cache-v2/` | Legacy RunPod MinerU results. |
| `firepdf` | `pdf-cache-firepdf/` | Fire-PDF conversion output (`.json`). |

Sources: [apps/api/src/lib/gcs-pdf-cache.ts:32-36](), [apps/api/src/lib/gcs-pdf-cache.ts:62-88]()

---

## Error Handling

The pipeline maps errors to descriptive classes handled by the retry orchestrator:
- `PDFAntibotError`: Triggered when retrieved bytes fail PDF magic-byte checks.
- `PDFOCRRequiredError`: Raised when scanning a document in `fast` mode where OCR is disabled.
- `FirePdfAsyncFailure`: Raised when an asynchronous Fire-PDF job fails, expires, or hits deadlines.
- `UnsupportedFileError`: Raised when files exceed configured maximum byte limits.

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts:11-19](), [apps/api/src/lib/gcs-pdf-cache.ts:147-161]()

---

# Page: Error Handling and Feature Flags

# Error Handling and Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/lib/error-serde.ts](apps/api/src/lib/error-serde.ts)
- [apps/api/src/lib/error.ts](apps/api/src/lib/error.ts)
- [apps/api/src/lib/validateUrl.test.ts](apps/api/src/lib/validateUrl.test.ts)
- [apps/api/src/lib/validateUrl.ts](apps/api/src/lib/validateUrl.ts)
- [apps/api/src/scraper/WebScraper/utils/blocklist.test.ts](apps/api/src/scraper/WebScraper/utils/blocklist.test.ts)
- [apps/api/src/scraper/WebScraper/utils/blocklist.ts](apps/api/src/scraper/WebScraper/utils/blocklist.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts)
- [apps/api/src/scraper/scrapeURL/engines/index.ts](apps/api/src/scraper/scrapeURL/engines/index.ts)
- [apps/api/src/scraper/scrapeURL/error.ts](apps/api/src/scraper/scrapeURL/error.ts)
- [apps/api/src/scraper/scrapeURL/index.ts](apps/api/src/scraper/scrapeURL/index.ts)
- [apps/api/src/search/v2/ddgsearch.ts](apps/api/src/search/v2/ddgsearch.ts)

</details>



This document describes the error handling architecture, URL validation, domain blocklists, and the feature flag system used throughout Firecrawl's scraping pipeline. The system provides structured, user-friendly error messages with automatic retry logic, strict URL sanitization, and enterprise security policies, while feature flags enable dynamic engine selection and capability negotiation.

For information about the scraping engines themselves and their capabilities, see [apps/api/src/scraper/scrapeURL/engines/index.ts:53-69](). For details on the retry tracker implementation, see [apps/api/src/scraper/scrapeURL/retryTracker.ts]().

---

## Overview

Firecrawl's scraping system implements a robust validation and error management strategy featuring:
- **Strict URL Validation & Normalization** (`apps/api/src/lib/validateUrl.ts`) to ensure uniform target formatting and redirect tracking [apps/api/src/lib/validateUrl.ts:22-38]() [apps/api/src/lib/validateUrl.ts:196-227]().
- **Dynamic Blocklist Enforcement** (`apps/api/src/scraper/WebScraper/utils/blocklist.ts`) supporting global and organization-scoped rules with batched hit logging [apps/api/src/scraper/WebScraper/utils/blocklist.ts:144-200]() [apps/api/src/scraper/WebScraper/utils/blocklist.ts:38-46]().
- **Hierarchical TransportableError Classes** allowing cross-process error propagation via serialization (`apps/api/src/lib/error-serde.ts`) [apps/api/src/lib/error-serde.ts:116-129]().
- **Feature Flag Negotiation** that allows the scraper to dynamically add or adjust capabilities during failures [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:193-210]().

---

## URL Validation and Pre-Scrape Verification

Before any request hits a scraping engine, target URLs undergo strict preprocessing via functions defined in `apps/api/src/lib/validateUrl.ts`. 

### Key Functions and Data Flow

```mermaid
graph TD
    Input["Raw URL String"] --> CheckProto["protocolIncluded() apps/api/src/lib/validateUrl.ts:4"]
    CheckProto -->|No| Prepend["Prepend http:// apps/api/src/lib/validateUrl.ts:24"]
    CheckProto -->|Yes| Parse["checkAndUpdateURL() apps/api/src/lib/validateUrl.ts:22"]
    Prepend --> Parse
    Parse --> ValidateProtocol{"Protocol HTTP/HTTPS?"}
    ValidateProtocol -->|No| ThrowErr["Throw 'Invalid URL'"]
    ValidateProtocol -->|Yes| CheckMap["checkAndUpdateURLForMap() apps/api/src/lib/validateUrl.ts:132"]
    CheckMap --> Resolve["resolveRedirects() apps/api/src/lib/validateUrl.ts:196"]
```

**Sources:** [apps/api/src/lib/validateUrl.ts:4-38](), [apps/api/src/lib/validateUrl.ts:132-162](), [apps/api/src/lib/validateUrl.ts:196-227]()

---

## Blocklist and Threat Protection Architecture

The blocklist system prevents scraping restricted, malicious, or unauthorized domains. It loads both global and organization-specific blocklists into memory during `initializeBlocklist()` and logs violations asynchronously via `flushHits()` [apps/api/src/scraper/WebScraper/utils/blocklist.ts:38-46]() [apps/api/src/scraper/WebScraper/utils/blocklist.ts:144-200]().

### Blocklist Evaluation Flow

```mermaid
graph TD
    Start["isUrlBlocked(url, context) apps/api/src/scraper/WebScraper/utils/blocklist.ts"] --> InitCheck["initializeBlocklist() apps/api/src/scraper/WebScraper/utils/blocklist.ts:144"]
    InitCheck --> LookupOrg{"Org-scoped blob exists?"}
    LookupOrg -->|Yes| ScanOrg["findBlockedMatch() apps/api/src/scraper/WebScraper/utils/blocklist.ts:202"]
    LookupOrg -->|No| ScanGlobal["Scan global blocklist blobs"]
    ScanOrg --> MatchFound{"Matches blocklist or regex?"}
    ScanGlobal --> MatchFound
    MatchFound -->|Yes| CheckExempt["allowedKeywordMatches() apps/api/src/scraper/WebScraper/utils/blocklist.ts:82"]
    CheckExempt -->|Allowed| Pass["Allow URL"]
    CheckExempt -->|Blocked| RecordHit["recordHit() apps/api/src/scraper/WebScraper/utils/blocklist.ts:57"]
    RecordHit --> Buffer["Push to hitBuffer apps/api/src/scraper/WebScraper/utils/blocklist.ts:35"]
    Buffer --> Flush["flushHits() via batch/timer apps/api/src/scraper/WebScraper/utils/blocklist.ts:38"]
```

**Sources:** [apps/api/src/scraper/WebScraper/utils/blocklist.ts:38-80](), [apps/api/src/scraper/WebScraper/utils/blocklist.ts:144-230]()

---

## Error Type Hierarchy

### Core Error Classes

```mermaid
graph TD
    Error["Error (JS Base)"]
    TransportableError["TransportableError apps/api/src/lib/error.ts:63<br/>code: ErrorCodes<br/>serialize()<br/>deserialize()"]
    EngineError["EngineError apps/api/src/scraper/scrapeURL/error.ts:6<br/>Internal engine failures"]
    
    Error --> TransportableError
    Error --> EngineError
    Error --> InternalErrors["Internal Control Flow Errors<br/>AddFeatureError<br/>RemoveFeatureError"]
    
    TransportableError --> UserFacing["User-Facing Errors"]
    TransportableError --> SystemErrors["System Errors"]
    
    UserFacing --> SSLError["SSLError apps/api/src/scraper/scrapeURL/error.ts:96<br/>skipTlsVerification: boolean"]
    UserFacing --> SiteError["SiteError apps/api/src/scraper/scrapeURL/error.ts:152<br/>errorCode: string"]
    UserFacing --> ActionError["ActionError"]
    UserFacing --> UnsupportedFileError["UnsupportedFileError"]
    
    SystemErrors --> NoEnginesLeftError["NoEnginesLeftError apps/api/src/scraper/scrapeURL/error.ts:34<br/>fallbackList: Engine[]"]
    SystemErrors --> DNSResolutionError["DNSResolutionError"]
    SystemErrors --> ProxySelectionError["ProxySelectionError"]
```

**Sources:** [apps/api/src/scraper/scrapeURL/error.ts:6-152](), [apps/api/src/lib/error.ts:63-87]()

### Error Categories

| Error Type | Purpose | Retryable | Serializable |
|------------|---------|-----------|--------------|
| `EngineError` | Internal engine failures (non-specific) [apps/api/src/scraper/scrapeURL/error.ts:6-10]() | No (triggers next engine) | No |
| `AddFeatureError` | Requests additional feature flags [apps/api/src/scraper/scrapeURL/error.ts:64-82]() | Yes (with feature addition) | No |
| `RemoveFeatureError` | Indicates incorrect feature flags [apps/api/src/scraper/scrapeURL/error.ts:84-94]() | Yes (with feature removal) | No |
| `SSLError` | SSL/TLS certificate errors [apps/api/src/scraper/scrapeURL/error.ts:96-122]() | No (terminal unless `skipTlsVerification` added) | Yes |
| `SiteError` | Browser-reported site errors (ERR_*) [apps/api/src/scraper/scrapeURL/error.ts:152-176]() | No (terminal) | Yes |
| `NoEnginesLeftError` | All engines exhausted [apps/api/src/scraper/scrapeURL/error.ts:34-62]() | No (terminal) | Yes |

---

## TransportableError System

### Design Principles and Serialization Flow

The `TransportableError` class enables errors to be serialized, sent across process boundaries (e.g., from worker to API server via Redis), and deserialized with full fidelity [apps/api/src/lib/error.ts:63-87]().

```mermaid
sequenceDiagram
    participant Worker as "Scrape Worker apps/api/src/scraper/scrapeURL/index.ts"
    participant Redis as "BullMQ (Redis)"
    participant API as "API Server apps/api/src/lib/error-serde.ts"
    
    Worker->>Worker: Error thrown during scrape
    Worker->>API: serializeTransportableError() apps/api/src/lib/error-serde.ts:116
    Worker->>Redis: Store "CODE|{json}"
    
    API->>Redis: Poll job result
    API->>API: deserializeTransportableError() apps/api/src/lib/error-serde.ts:120
    API->>API: Reconstruct class instance using errorMap
```

**Error String Format:**
`"SCRAPE_SSL_ERROR|{\"cause\":null,\"stack\":\"...\",\"message\":\"...\"}"` [apps/api/src/lib/error-serde.ts:116-118]()

**Sources:** [apps/api/src/lib/error-serde.ts:116-129](), [apps/api/src/lib/error.ts:63-87]()

---

## Feature Flags Architecture

### Feature Flag Types and Priority

Feature flags represent capabilities required for a scrape. They influence which engines are eligible and trigger dynamic adjustments during retry logic [apps/api/src/scraper/scrapeURL/engines/index.ts:107-151]().

**Defined Flags:**
`actions`, `waitFor`, `screenshot`, `screenshot@fullScreen`, `pdf`, `document`, `image`, `audio`, `video`, `atsv`, `location`, `mobile`, `skipTlsVerification`, `useFastMode`, `stealthProxy`, `branding`, `disableAdblock` [apps/api/src/scraper/scrapeURL/engines/index.ts:107-125]().

| Flag | Priority | Rationale |
|------|----------|-----------|
| `pdf` / `document` | 100 | Requires specialized engine [apps/api/src/scraper/scrapeURL/engines/index.ts:138-142]() |
| `atsv` / `useFastMode` | 90 | Fundamental engine selection (TLSClient vs CDP) [apps/api/src/scraper/scrapeURL/engines/index.ts:143-144]() |
| `actions` / `stealthProxy` | 20 | Requires advanced infrastructure [apps/api/src/scraper/scrapeURL/engines/index.ts:134-148]() |
| `screenshot` / `location` | 10 | Common capabilities [apps/api/src/scraper/scrapeURL/engines/index.ts:135-146]() |

**Sources:** [apps/api/src/scraper/scrapeURL/engines/index.ts:107-151]()

---

## Dynamic Feature Flag Adjustment

### The Feature Flag Negotiation Loop

Fire Engine can signal that a scrape should be retried with different settings via the `retryWithStealth` property in the response [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:193-210]().

```typescript
// apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts
if (
  failedParse.data.retryWithStealth &&
  meta.options.proxy === "auto" &&
  !meta.featureFlags.has("stealthProxy")
) {
  logger.info("Scrape job signaled retryWithStealth. Adding stealthProxy flag.");
  throw new AddFeatureError(["stealthProxy"]);
}
```

When `AddFeatureError` is caught in the main scrape loop, the `meta.featureFlags` set is updated, and the fallback engine list is re-evaluated to select appropriate engines supporting `stealthProxy` for the next attempt.

**Sources:** [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:193-210]()

---

## Fire Engine Polling and Error Handling

When using `fire-engine`, the system performs an initial POST to `/scrape` and then polls `/scrape/:jobId` if the result is not immediate [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:105-151]().

### Status Check Flow

```mermaid
graph TD
    Start["performFireEngineScrape apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70"]
    Poll["fireEngineCheckStatus apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:149"]
    
    Start --> Poll
    Poll --> Success["Success (completed state)"]
    Poll --> StillProc["StillProcessingError apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:143"]
    Poll --> Fail["failedSchema (failed state)"]
    
    StillProc --> Wait["Wait 500ms"] --> Poll
    
    Fail --> SiteErr["SiteError apps/api/src/scraper/scrapeURL/error.ts:152"]
    Fail --> SSLErr["SSLError apps/api/src/scraper/scrapeURL/error.ts:96"]
    Fail --> ProxyErr["ProxySelectionError"]
    Fail --> DNS["DNSResolutionError"]
```

**Sources:** [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:105-190](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:143-260]()

---

# Page: Web Crawler System

# Web Crawler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v0/crawl.ts](apps/api/src/controllers/v0/crawl.ts)
- [apps/api/src/controllers/v1/batch-scrape.ts](apps/api/src/controllers/v1/batch-scrape.ts)
- [apps/api/src/controllers/v1/crawl.ts](apps/api/src/controllers/v1/crawl.ts)
- [apps/api/src/controllers/v2/batch-scrape.ts](apps/api/src/controllers/v2/batch-scrape.ts)
- [apps/api/src/controllers/v2/crawl.ts](apps/api/src/controllers/v2/crawl.ts)
- [apps/api/src/lib/crawl-redis.ts](apps/api/src/lib/crawl-redis.ts)
- [apps/api/src/scraper/WebScraper/crawler.ts](apps/api/src/scraper/WebScraper/crawler.ts)
- [apps/api/src/scraper/WebScraper/sitemap.ts](apps/api/src/scraper/WebScraper/sitemap.ts)
- [apps/api/src/services/worker/scrape-worker.ts](apps/api/src/services/worker/scrape-worker.ts)

</details>



## Purpose and Scope

The Web Crawler System implements multi-page website traversal, discovering and scraping URLs across an entire domain or subdomain. This differs from single-page scraping (covered in [Web Scraping Engine](#6)) by recursively following links and managing distributed crawl state across multiple worker processes.

A crawl begins with an origin URL and expands through sitemap parsing [apps/api/src/scraper/WebScraper/sitemap.ts:24-47](), HTML link extraction [apps/api/src/scraper/WebScraper/crawler.ts:10-10](), index queries [apps/api/src/scraper/WebScraper/sitemap.ts:20-20](), and recursive discovery up to configurable depth limits [apps/api/src/scraper/WebScraper/crawler.ts:103-103](). 

For API endpoint documentation of crawl operations, see [Crawl Endpoints](#4.3). For job queue architecture, see [Queue and Worker System](#3.2).

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:10-10](), [apps/api/src/scraper/WebScraper/sitemap.ts:20-47](), [apps/api/src/lib/crawl-redis.ts:12-34]()

## Crawl Lifecycle Overview

A crawl progresses through four distinct phases, coordinated by the `scrape-worker` process and tracked in Redis:

### Phase Diagram: Crawl Job Flow
```mermaid
graph TB
    subgraph "Phase 1: Kickoff"
        Start["POST /v1/crawl<br/>crawlController"] --> SaveConfig["saveCrawl()<br/>apps/api/src/lib/crawl-redis.ts:45-79"]
        SaveConfig --> QueueKickoff["_addScrapeJobToBullMQ()<br/>apps/api/src/services/worker/scrape-worker.ts:46-49"]
    end
    
    subgraph "Phase 2: URL Discovery"
        QueueKickoff --> ProcessKickoff["scrape-worker.ts"]
        ProcessKickoff --> LockOrigin["lockURL()<br/>apps/api/src/lib/crawl-redis.ts:25-25"]
        ProcessKickoff --> ParseSitemaps["getLinksFromSitemap()<br/>apps/api/src/scraper/WebScraper/sitemap.ts:24-47"]
    end

    subgraph "Phase 3: Scraping"
        ParseSitemaps --> FilterSitemap["filterLinks()<br/>apps/api/src/scraper/WebScraper/crawler.ts:18-18"]
        FilterSitemap --> LockURLs["lockURLsIndividually()<br/>apps/api/src/lib/crawl-redis.ts:26-26"]
        LockURLs --> QueueScrapes["addScrapeJobs()<br/>apps/api/src/services/worker/scrape-worker.ts:47-47"]
        QueueScrapes --> ProcessScrape["startWebScraperPipeline()<br/>apps/api/src/services/worker/scrape-worker.ts:62-62"]
    end

    subgraph "Phase 4: Finalization"
        ProcessScrape --> MarkDone["addCrawlJobDone()<br/>apps/api/src/lib/crawl-redis.ts:17-17"]
    end
```

**Phase 1 - Kickoff**: The API stores crawl configuration in Redis as a `StoredCrawl` object with a 24-hour TTL [apps/api/src/lib/crawl-redis.ts:54-75]() and queues a kickoff job via `_addScrapeJobToBullMQ` [apps/api/src/services/worker/scrape-worker.ts:45-48]().

**Phase 2 - URL Discovery**: The kickoff job fetches `robots.txt`, discovers sitemaps via `getLinksFromSitemap()` [apps/api/src/scraper/WebScraper/sitemap.ts:24-47](), and queries the index cache. URLs pass through link validation filters.

**Phase 3 - Scraping**: Workers execute scrape jobs via `startWebScraperPipeline()` [apps/api/src/services/worker/scrape-worker.ts:62-62](). Each successful scrape extracts links using `extractLinks` [apps/api/src/scraper/WebScraper/crawler.ts:10-10](), which recursively enter the filtering and queueing pipeline.

**Phase 4 - Finalization**: As jobs complete, workers call `addCrawlJobDone()` [apps/api/src/lib/crawl-redis.ts:17-17](). When the total jobs set equals the done set, the system triggers finalization and webhooks.

Sources: [apps/api/src/lib/crawl-redis.ts:45-79](), [apps/api/src/services/worker/scrape-worker.ts:45-62](), [apps/api/src/scraper/WebScraper/sitemap.ts:24-47]()

## WebCrawler Class Architecture

The `WebCrawler` class encapsulates crawl configuration and provides methods for link filtering and HTML parsing [apps/api/src/scraper/WebScraper/crawler.ts:62-146](). 

### WebCrawler Component Association
```mermaid
graph LR
    subgraph "WebCrawler Class"
        Config["WebCrawler<br/>apps/api/src/scraper/WebScraper/crawler.ts:62-146"]
        CoreMethods["Core Methods<br/>filterLinks()<br/>apps/api/src/scraper/WebScraper/crawler.ts:18-18"]
    end
    
    CrawlRedis["crawl-redis.ts<br/>crawlToCrawler()<br/>apps/api/src/lib/crawl-redis.ts:18-18"] --> Config
    ScrapeWorker["scrape-worker.ts<br/>billScrapeJob()<br/>apps/api/src/services/worker/scrape-worker.ts:147-186"] --> Config
    
    CoreMethods --> RustFilter["@mendable/firecrawl-rs<br/>filterLinks()"]
```

The constructor initializes filtering rules, path restrictions, and robots.txt settings [apps/api/src/scraper/WebScraper/crawler.ts:94-146](). It is reconstructed from Redis state via `crawlToCrawler()` when jobs are processed [apps/api/src/lib/crawl-redis.ts:18-18]().

For details, see [WebCrawler Class](#7.1).

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:62-146](), [apps/api/src/lib/crawl-redis.ts:18-18]()

## URL Discovery Mechanisms

URL discovery is driven by multiple concurrent strategies including sitemap parsing, HTML link extraction, and index queries. The `getLinksFromSitemap` function handles XML, gzipped sitemaps, and sitemap indices [apps/api/src/scraper/WebScraper/sitemap.ts:24-47](). Gzipped sitemaps are decompressed using `gunzipAsync` [apps/api/src/scraper/WebScraper/sitemap.ts:63-70](), while normal sitemaps are fetched using `scrapeURL` [apps/api/src/scraper/WebScraper/sitemap.ts:102-129]().

After a page is scraped, `extractLinks` extracts new URLs [apps/api/src/scraper/WebScraper/crawler.ts:10-10](). Link extraction from Markdown is also supported via `extractLinksFromMarkdown` [apps/api/src/scraper/WebScraper/crawler.ts:26-28]().

For details, see [URL Discovery](#7.2).

Sources: [apps/api/src/scraper/WebScraper/sitemap.ts:24-129](), [apps/api/src/scraper/WebScraper/crawler.ts:10-28]()

## Link Filtering and Validation

All discovered URLs pass through filtering rules defined in the Rust core (`filterLinks` and `filterUrl`) [apps/api/src/scraper/WebScraper/crawler.ts:18-18](). The system uses `DenialReason` enums to classify why URLs were skipped, covering depth limits, exclude/include patterns, `robots.txt` disallow rules, file types, and external links [apps/api/src/scraper/WebScraper/crawler.ts:40-52]().

For details, see [Link Filtering and Validation](#7.3).

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:18-52]()

## Crawl State Management

Crawl state and bookkeeping data are stored in Redis using the `StoredCrawl` type [apps/api/src/lib/crawl-redis.ts:18-43](). Redis manages job tracking sets, URL locking via `lockURLsIndividually()` to prevent duplicate scrapes [apps/api/src/lib/crawl-redis.ts:26-26](), threat protection records via `recordThreatBlocked()` [apps/api/src/lib/crawl-redis.ts:112-125](), and completion detection.

For details, see [Crawl State Management](#7.4).

Sources: [apps/api/src/lib/crawl-redis.ts:18-43](), [apps/api/src/lib/crawl-redis.ts:26-26](), [apps/api/src/lib/crawl-redis.ts:112-125]()

---

# Page: WebCrawler Class

# WebCrawler Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v0/crawl.ts](apps/api/src/controllers/v0/crawl.ts)
- [apps/api/src/controllers/v1/batch-scrape.ts](apps/api/src/controllers/v1/batch-scrape.ts)
- [apps/api/src/controllers/v1/crawl.ts](apps/api/src/controllers/v1/crawl.ts)
- [apps/api/src/controllers/v2/batch-scrape.ts](apps/api/src/controllers/v2/batch-scrape.ts)
- [apps/api/src/controllers/v2/crawl.ts](apps/api/src/controllers/v2/crawl.ts)
- [apps/api/src/lib/crawl-redis.ts](apps/api/src/lib/crawl-redis.ts)
- [apps/api/src/scraper/WebScraper/crawler.ts](apps/api/src/scraper/WebScraper/crawler.ts)
- [apps/api/src/scraper/WebScraper/sitemap.ts](apps/api/src/scraper/WebScraper/sitemap.ts)
- [apps/api/src/services/worker/scrape-worker.ts](apps/api/src/services/worker/scrape-worker.ts)

</details>



## Purpose and Scope

The `WebCrawler` class [apps/api/src/scraper/WebScraper/crawler.ts:62]() serves as the core orchestrator for multi-page discovery and URL management within Firecrawl. It handles link extraction, URL normalization, sitemap parsing, and the enforcement of complex filtering rules (such as path depth, include/exclude regular expressions, `robots.txt` compliance, and domain boundaries). It bridges the scraping engine and the distributed crawl state management system (`crawl-redis.ts`) to manage visited states and URL locks.

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:62-146]()

---

## Initialization and Configuration

The `WebCrawler` constructor accepts a configuration object that establishes the boundaries and operational flags for a crawl job.

### Key Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `jobId` | `string` | Unique identifier for the crawl job [apps/api/src/scraper/WebScraper/crawler.ts:63]() |
| `initialUrl` | `string` | The seed URL where the crawl starts [apps/api/src/scraper/WebScraper/crawler.ts:64]() |
| `baseUrl` | `string` | Origin base URL derived from `initialUrl` [apps/api/src/scraper/WebScraper/crawler.ts:65]() |
| `includes` / `excludes` | `string[]` | Regular expression pattern lists for path filtering [apps/api/src/scraper/WebScraper/crawler.ts:66-67]() |
| `maxCrawledLinks` / `limit` | `number` | Upper bounds on total crawled URLs [apps/api/src/scraper/WebScraper/crawler.ts:68-72]() |
| `maxCrawledDepth` | `number` | Maximum path segment depth allowed (default: 10) [apps/api/src/scraper/WebScraper/crawler.ts:69]() |
| `allowBackwardCrawling` | `boolean` | Allows crawling paths outside the initial URL hierarchy [apps/api/src/scraper/WebScraper/crawler.ts:78]() |
| `ignoreRobotsTxt` | `boolean` | Bypasses `robots.txt` enforcement when true [apps/api/src/scraper/WebScraper/crawler.ts:81]() |
| `zeroDataRetention` | `boolean` | Enables ZDR mode for privacy and immediate state shedding [apps/api/src/scraper/WebScraper/crawler.ts:87]() |

```mermaid
graph TD
    API["crawlController (v1/v2)"] -->|"Instantiates"| Worker["scrape-worker.ts"]
    Worker -->|"Invokes constructor"| WC["WebCrawler Class (crawler.ts)"]
    WC -->|"Reads options"| Config["Config Properties"]
    
    subgraph Code Entity Space
    WC
    Worker
    API
    end
```
**Figure: Initialization Flow to WebCrawler**

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:62-146](), [apps/api/src/services/worker/scrape-worker.ts:18]()

---

## URL Discovery and Sitemap Parsing

URL discovery occurs via HTML link extraction from scraped pages and proactive sitemap parsing. Sitemaps are processed recursively via `getLinksFromSitemap` [apps/api/src/scraper/WebScraper/sitemap.ts:24](), which relies on the Rust-based sitemap processor (`@mendable/firecrawl-rs`) with fallback parsing.

### Sitemap Processing Logic

```mermaid
graph TD
    Start["getLinksFromSitemap"] --> CheckHit["sitemapsHit.has(sitemapUrl)?"]
    CheckHit -- "Yes" --> ReturnZero["Return 0"]
    CheckHit -- "No" --> GzipCheck{"Is .gz extension?"}
    
    GzipCheck -- "Yes" --> Decompress["fetchFileToBuffer & gunzipAsync"]
    GzipCheck -- "No" --> Scrape["scrapeURL (rawHtml)"]
    
    Decompress --> Parse["processSitemap (Rust)"]
    Scrape --> Parse
    
    Parse --> Branch{"Sitemap Type?"}
    Branch -- "Index" --> Recurse["Recursive getLinksFromSitemap"]
    Branch -- "URL Set" --> Callback["urlsHandler callback"]
    
    subgraph Code Entity Space
    Start
    Decompress
    Scrape
    Parse
    end
```
**Figure: getLinksFromSitemap Execution Flow**

Sitemap fetching enforces a maximum limit (`SITEMAP_LIMIT = 25`) to prevent loops or resource exhaustion [apps/api/src/scraper/WebScraper/crawler.ts:30](), [apps/api/src/scraper/WebScraper/sitemap.ts:48-50]().

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:30](), [apps/api/src/scraper/WebScraper/sitemap.ts:24-69]()

---

## Link Filtering and Validation

The crawler evaluates discovered links through validation rules represented by the `DenialReason` enum [apps/api/src/scraper/WebScraper/crawler.ts:41-53]().

### Denial Reasons

| Denial Reason | Trigger Condition |
|---------------|-------------------|
| `DEPTH_LIMIT` | Path depth exceeds `maxCrawledDepth` [apps/api/src/scraper/WebScraper/crawler.ts:42]() |
| `EXCLUDE_PATTERN` | Path matches regex in `excludes` [apps/api/src/scraper/WebScraper/crawler.ts:43]() |
| `INCLUDE_PATTERN` | Path fails to match any regex in `includes` [apps/api/src/scraper/WebScraper/crawler.ts:44]() |
| `ROBOTS_TXT` | Blocked by target site `robots.txt` [apps/api/src/scraper/WebScraper/crawler.ts:45]() |
| `FILE_TYPE` | Matches non-document extensions (`.png`, `.pdf`, etc.) [apps/api/src/scraper/WebScraper/crawler.ts:46]() |
| `BACKWARD_CRAWLING` | Outside initial path hierarchy when backward crawl is disabled [apps/api/src/scraper/WebScraper/crawler.ts:48]() |
| `EXTERNAL_LINK` | Points to a different domain and external links are disabled [apps/api/src/scraper/WebScraper/crawler.ts:50]() |

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:41-53]()

---

## Core Methods and State Management

The `WebCrawler` integrates with Redis-backed state modules (`crawl-redis.ts`) to lock URLs, record blocked items, and persist crawl jobs.

```mermaid
sequenceDiagram
    participant Worker as scrape-worker.ts
    participant Crawler as WebCrawler
    participant Redis as crawl-redis.ts
    
    Worker->>Crawler: filterLinks() / discover
    Crawler->>Redis: lockURL() / lockURLsIndividually()
    Redis-->>Crawler: Lock Acquired / Denied
    Worker->>Redis: saveCrawl() / recordThreatBlocked()
    Note over Worker,Redis: Persists transient crawl state for 24h
```
**Figure: State Coordination via Crawl Redis**

### Key Redis Operations
- `saveCrawl`: Persists stored crawl payloads and team mappings into Redis with a 24-hour TTL [apps/api/src/lib/crawl-redis.ts:45-79]().
- `recordThreatBlocked`: Records URLs blocked by threat protection policies using `HSETNX` to deduplicate billing and tracking per crawl [apps/api/src/lib/crawl-redis.ts:112-125]().

Sources: [apps/api/src/lib/crawl-redis.ts:45-125](), [apps/api/src/services/worker/scrape-worker.ts:14-31]()

---

# Page: URL Discovery

# URL Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/.husky/pre-commit](apps/api/.husky/pre-commit)
- [apps/api/native/src/crawler.rs](apps/api/native/src/crawler.rs)
- [apps/api/src/__tests__/snips/mocks/map-sitemap-all-urls.json](apps/api/src/__tests__/snips/mocks/map-sitemap-all-urls.json)
- [apps/api/src/__tests__/snips/mocks/map-sitemap-deeply-nested-only.json](apps/api/src/__tests__/snips/mocks/map-sitemap-deeply-nested-only.json)
- [apps/api/src/__tests__/snips/mocks/map-sitemap-deeply-nested.json](apps/api/src/__tests__/snips/mocks/map-sitemap-deeply-nested.json)
- [apps/api/src/__tests__/snips/v1/map.test.ts](apps/api/src/__tests__/snips/v1/map.test.ts)
- [apps/api/src/__tests__/snips/v1/types-validation.test.ts](apps/api/src/__tests__/snips/v1/types-validation.test.ts)
- [apps/api/src/__tests__/snips/v2/map.test.ts](apps/api/src/__tests__/snips/v2/map.test.ts)
- [apps/api/src/__tests__/snips/v2/types-validation.test.ts](apps/api/src/__tests__/snips/v2/types-validation.test.ts)
- [apps/api/src/controllers/v2/__tests__/crawl-prompt-zdr.test.ts](apps/api/src/controllers/v2/__tests__/crawl-prompt-zdr.test.ts)
- [apps/api/src/controllers/v2/crawl-params-preview.ts](apps/api/src/controllers/v2/crawl-params-preview.ts)
- [apps/api/src/lib/__tests__/url-utils.test.ts](apps/api/src/lib/__tests__/url-utils.test.ts)
- [apps/api/src/lib/crawl-regex.ts](apps/api/src/lib/crawl-regex.ts)
- [apps/api/src/lib/map-utils.ts](apps/api/src/lib/map-utils.ts)
- [apps/api/src/lib/openai-strict-schema.test.ts](apps/api/src/lib/openai-strict-schema.test.ts)
- [apps/api/src/lib/openai-strict-schema.ts](apps/api/src/lib/openai-strict-schema.ts)
- [apps/api/src/lib/otel-tracer.ts](apps/api/src/lib/otel-tracer.ts)
- [apps/api/src/lib/robots-txt.ts](apps/api/src/lib/robots-txt.ts)
- [apps/api/src/lib/url-utils.ts](apps/api/src/lib/url-utils.ts)
- [apps/api/src/scraper/crawler/sitemap.ts](apps/api/src/scraper/crawler/sitemap.ts)

</details>



URL Discovery is the process by which Firecrawl identifies new pages to crawl during multi-page crawl and map operations. This system implements multiple discovery mechanisms working concurrently: XML sitemaps, robots.txt directives, HTML link extraction, and index cache queries. For details on how discovered links are filtered and validated, see [Link Filtering and Validation](7.3). For information on state tracking and deduplication, see [Crawl State Management](7.4).

Sources: [apps/api/src/lib/map-utils.ts:83-192](), [apps/api/src/scraper/crawler/sitemap.ts:114-171]()

## Overview

URL discovery operates across four primary sources that feed URLs into the crawling and mapping pipelines:

1. **Sitemap Discovery** - Parsing XML and gzipped sitemaps (`.gz`) via `scrapeSitemap()` and Rust-based XML processors [apps/api/src/scraper/crawler/sitemap.ts:35-171]().
2. **robots.txt Integration** - Fetching and parsing exclusion rules and sitemap directives via `fetchRobotsTxt()` and `isUrlAllowedByRobots()` [apps/api/src/lib/robots-txt.ts:18-179]().
3. **HTML/Markdown Link Extraction** - Parsing structural links using Rust bindings (`FilterLinksCall`, `FilterUrlCall`) in `crawler.rs` [apps/api/native/src/crawler.rs:24-67]().
4. **Index Cache Queries** - Querying pre-indexed domain splits through `queryIndex()` in map and discovery workflows [apps/api/src/lib/map-utils.ts:54-81]().

Sources: [apps/api/src/lib/map-utils.ts:54-192](), [apps/api/src/lib/robots-txt.ts:18-179](), [apps/api/src/scraper/crawler/sitemap.ts:35-171](), [apps/api/native/src/crawler.rs:24-67]()

## Discovery Architecture

The following diagram illustrates the relationship between discovery sources, core functions, and Rust native bindings.

### System Entity Mapping

```mermaid
graph TD
    MapUtils["getMapResults()<br/>map-utils.ts:83"]
    
    subgraph "Discovery Modules"
        ScrapeSitemap["scrapeSitemap()<br/>sitemap.ts:114"]
        GetRobotsTxt["fetchRobotsTxt()<br/>robots-txt.ts:18"]
        CheckRobots["isUrlAllowedByRobots()<br/>robots-txt.ts:137"]
        QueryIndex["queryIndex()<br/>map-utils.ts:54"]
    end
    
    subgraph "Rust Native Layer"
        ProcessSitemap["processSitemap()<br/>@mendable/firecrawl-rs"]
        FilterLinks["FilterLinksCall<br/>crawler.rs:24"]
        FilterUrl["FilterUrlCall<br/>crawler.rs:57"]
    end
    
    subgraph "Data Sources"
        SitemapXML["Sitemap XML / GZ<br/>(Remote URL)"]
        RobotsTxtFile["robots.txt<br/>(Remote URL)"]
        IndexService["Index Service<br/>(PostgreSQL)"]
    end
    
    MapUtils --> ScrapeSitemap
    MapUtils --> GetRobotsTxt
    MapUtils --> QueryIndex
    
    ScrapeSitemap --> ProcessSitemap
    ProcessSitemap --> SitemapXML
    
    GetRobotsTxt --> RobotsTxtFile
    CheckRobots --> RobotsTxtFile
    
    QueryIndex --> IndexService
    
    MapUtils --> FilterLinks
    FilterLinks --> FilterUrl
```

Sources: [apps/api/src/lib/map-utils.ts:54-192](), [apps/api/src/lib/robots-txt.ts:18-179](), [apps/api/src/scraper/crawler/sitemap.ts:114-171](), [apps/api/native/src/crawler.rs:24-67]()

## Sitemap Discovery

### Sitemap Processing Pipeline

Firecrawl processes XML sitemaps through `scrapeSitemap()`, which checks whether the target URL ends with `.gz`. If compressed, `_getSitemapXMLGZ()` fetches the file into a buffer and decompresses it using `gunzipAsync()` [apps/api/src/scraper/crawler/sitemap.ts:35-41](). Otherwise, `getSitemapXML()` retrieves the raw XML using `scrapeURL()` with fallback engine chains [apps/api/src/scraper/crawler/sitemap.ts:43-112]().

### Discovery Logic Flow

```mermaid
graph LR
    Start["scrapeSitemap()"]
    
    subgraph "FetchPhase"
        IsGz["Is .gz?"]
        Buffer["_getSitemapXMLGZ()<br/>sitemap.ts:35"]
        Http["getSitemapXML()<br/>sitemap.ts:43"]
    end
    
    subgraph "ParsingPhase"
        RsProc["processSitemap()<br/>@mendable/firecrawl-rs"]
    end
    
    subgraph "Instructions"
        Recurse["action: recurse"]
        Process["action: process"]
    end
    
    Start --> IsGz
    IsGz -->|Yes| Buffer --> RsProc
    IsGz -->|No| Http --> RsProc
    
    RsProc --> Recurse
    RsProc --> Process
```

Sources: [apps/api/src/scraper/crawler/sitemap.ts:35-171]()

### Sitemap Instructions

The Rust native binding `processSitemap()` parses the XML structure and returns a `SitemapProcessingResult` containing an array of `SitemapInstruction` items [apps/api/native/src/crawler.rs:110-121]():
- **`recurse`**: Encountered when parsing a sitemap index (`<sitemapindex>`), yielding nested sitemap URLs for recursive fetching [apps/api/src/scraper/crawler/sitemap.ts:157-160]().
- **`process`**: Encountered when parsing a URL set (`<urlset>`), yielding target content URLs for extraction [apps/api/src/scraper/crawler/sitemap.ts:160-162]().

Sources: [apps/api/src/scraper/crawler/sitemap.ts:157-164](), [apps/api/native/src/crawler.rs:110-121]()

## robots.txt Integration

### Fetching and Parsing

The `fetchRobotsTxt()` function constructs the `/robots.txt` endpoint for a given target URL and executes a scrape request using `scrapeURL()` with a raw HTML format and a 1-day max age cache policy (`ROBOTS_MAX_AGE`) [apps/api/src/lib/robots-txt.ts:18-92]().

```typescript
export async function fetchRobotsTxt(
  {
    url,
    zeroDataRetention,
    location,
    headers,
    skipCache,
  }: { ... },
  scrapeId: string,
  logger: Logger,
  abort?: AbortSignal,
): Promise<{ content: string; url: string }>
```

Sources: [apps/api/src/lib/robots-txt.ts:18-35]()

### Rule Validation

`createRobotsChecker()` initializes a `robots-parser` instance [apps/api/src/lib/robots-txt.ts:123-135](). The helper `isUrlAllowedByRobots()` evaluates candidate URLs against user agents (defaulting to `["FireCrawlAgent", "FirecrawlAgent"]`), ensuring that trailing slashes are correctly verified against block rules [apps/api/src/lib/robots-txt.ts:137-179]().

Sources: [apps/api/src/lib/robots-txt.ts:123-179]()

## HTML Link Extraction and Filtering

### Rust-Based Link Filtering

Link filtering logic is implemented in Rust (`apps/api/native/src/crawler.rs`) and exposed via NAPI bindings. The `FilterLinksCall` struct defines inputs such as depth, regex inclusion/exclusion rules, robots configuration, and subdomain allowances [apps/api/native/src/crawler.rs:24-39]().

```rust
#[derive(Deserialize)]
#[napi(object)]
pub struct FilterLinksCall {
  pub links: Vec<String>,
  pub limit: Option<i64>,
  pub max_depth: u32,
  pub base_url: String,
  pub initial_url: String,
  pub regex_on_full_url: bool,
  pub excludes: Vec<String>,
  pub includes: Vec<String>,
  pub allow_backward_crawling: bool,
  pub ignore_robots_txt: bool,
  pub robots_txt: String,
  pub robots_user_agent: Option<String>,
  pub allow_external_content_links: bool,
  pub allow_subdomains: bool,
}
```

Sources: [apps/api/native/src/crawler.rs:24-39]()

### Single URL Validation

Individual href evaluations use `FilterUrlCall` and return a `FilterUrlResult` indicating whether the URL is allowed and providing a `denial_reason` if rejected [apps/api/native/src/crawler.rs:57-75](). Denial codes include `DEPTH_LIMIT`, `EXCLUDE_PATTERN`, `INCLUDE_PATTERN`, `ROBOTS_TXT`, and `EXTERNAL_LINK`.

Sources: [apps/api/native/src/crawler.rs:57-75]()

## Index Cache Queries

When performing discovery via the map service (`getMapResults`), Firecrawl can query pre-indexed content using `queryIndex()` [apps/api/src/lib/map-utils.ts:54-81](). 

```typescript
async function queryIndex(
  url: string,
  limit: number,
  useIndex: boolean,
  includeSubdomains: boolean,
): Promise<MapDocument[]>
```

If `useIndex` is enabled, the system generates domain splits via `generateURLSplits()` and queries the index service at domain or split levels (`queryIndexAtDomainSplitLevelWithMeta` and `queryIndexAtSplitLevelWithMeta`), deduplicating results before returning [apps/api/src/lib/map-utils.ts:54-81]().

Sources: [apps/api/src/lib/map-utils.ts:54-81]()

---

# Page: Link Filtering and Validation

# Link Filtering and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/crawl-robots.test.ts](apps/api/src/__tests__/snips/v2/crawl-robots.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-robots.test.ts](apps/api/src/__tests__/snips/v2/scrape-robots.test.ts)
- [apps/api/src/controllers/v0/crawl.ts](apps/api/src/controllers/v0/crawl.ts)
- [apps/api/src/controllers/v1/batch-scrape.ts](apps/api/src/controllers/v1/batch-scrape.ts)
- [apps/api/src/controllers/v1/crawl.ts](apps/api/src/controllers/v1/crawl.ts)
- [apps/api/src/controllers/v2/__tests__/crawl-status-next.test.ts](apps/api/src/controllers/v2/__tests__/crawl-status-next.test.ts)
- [apps/api/src/controllers/v2/batch-scrape.ts](apps/api/src/controllers/v2/batch-scrape.ts)
- [apps/api/src/controllers/v2/crawl.ts](apps/api/src/controllers/v2/crawl.ts)
- [apps/api/src/lib/crawl-redis.ts](apps/api/src/lib/crawl-redis.ts)
- [apps/api/src/scraper/WebScraper/__tests__/robots-denial.test.ts](apps/api/src/scraper/WebScraper/__tests__/robots-denial.test.ts)
- [apps/api/src/scraper/WebScraper/crawler.ts](apps/api/src/scraper/WebScraper/crawler.ts)
- [apps/api/src/scraper/WebScraper/sitemap.ts](apps/api/src/scraper/WebScraper/sitemap.ts)
- [apps/api/src/services/worker/scrape-worker.ts](apps/api/src/services/worker/scrape-worker.ts)

</details>



This document details the link filtering and validation subsystem used during web crawling to determine which URLs are permitted for crawling and which are systematically skipped. Link filtering applies sequential validation rules to ensure crawls stay within configured scope boundaries, honor `robots.txt` directives, filter out non-web resources, and comply with enterprise blocklists and threat protection policies.

For URL discovery via sitemaps and HTML extraction, see [URL Discovery](#7.2). For state tracking, deduplication, and Redis queues, see [Crawl State Management](#7.4).

## Overview of the Filtering Pipeline

The filtering pipeline processes candidate URLs through a series of deterministic evaluation stages before queuing jobs for execution. The architecture includes a Rust-native filtering path via `@mendable/firecrawl-rs` with a TypeScript fallback.

### Filtering Data Flow

The following diagram maps the logical data flow from URL extraction to filtering decisions and job enqueuing, referencing core code entities and functions:

Title: Link Filtering Data Flow and Code Entities
```mermaid
flowchart TD
    Input["DiscoveredCandidateUrls<br/>(from sitemap, HTML, index)"]
    Limit["DiscoveryDepthCheck<br/>(maxDiscoveryDepth)"]
    RustFilter["filterLinks()<br/>@mendable/firecrawl-rs"]
    JSFallback["JavaScriptFallback<br/>WebCrawler.filterLinks()"]
    ThreatCheck["checkUrlsAgainstThreatPolicy()<br/>apps/api/src/lib/threat-protection"]
    
    Input --> Limit
    Limit -->|"depth < maxDiscoveryDepth"| RustFilter
    Limit -->|"depth >= maxDiscoveryDepth"| Rejected["All URLs Rejected<br/>DenialReason.DEPTH_LIMIT"]
    
    RustFilter -->|"Success"| ThreatCheck
    RustFilter -->|"Error"| JSFallback
    JSFallback --> ThreatCheck
    
    ThreatCheck -->|"Allowed"| Output["AllowedUrlsArray<br/>+ DenialReasons Map"]
    ThreatCheck -->|"Blocked"| RecordThreat["recordThreatBlocked()<br/>apps/api/src/lib/crawl-redis.ts"]
    
    Output --> Lock["lockURL()<br/>Redis Deduplication"]
    Output --> Queue["QueueJobs<br/>BullMQ scrapeQueue / NuQ"]
```
Sources: [apps/api/src/scraper/WebScraper/crawler.ts:344-443](), [apps/api/src/services/worker/scrape-worker.ts:33-96](), [apps/api/src/lib/crawl-redis.ts:93-106]()

The `WebCrawler` class [apps/api/src/scraper/WebScraper/crawler.ts:62-138]() administers candidate vetting through its `filterLinks` and `filterUrl` helper functions [apps/api/src/scraper/WebScraper/crawler.ts:18-18]().

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:18-18](), [apps/api/src/scraper/WebScraper/crawler.ts:62-138]()

## Filtering Rules and Criteria

### Rule Evaluation Order

When evaluating a URL, the validation pipeline executes checks in a strict sequence. Each failure registers a specific `DenialReason` enum value [apps/api/src/scraper/WebScraper/crawler.ts:41-53]().

Title: URL Validation Pipeline and Denial Reasons
```mermaid
flowchart TD
    URL["CandidateURLInput"]
    
    URL --> DiscoveryDepth["DiscoveryDepthCheck"]
    DiscoveryDepth -->|"Exceeded"| DR1["DenialReason.DEPTH_LIMIT"]
    DiscoveryDepth -->|"Within Limit"| Protocol["ProtocolValidation"]
    
    Protocol -->|"Non-web Protocol"| DR2["DenialReason.NON_WEB_PROTOCOL"]
    Protocol -->|"HTTP/HTTPS"| Depth["getURLDepth()"]
    
    Depth -->|"depth > maxCrawledDepth"| DR3["DenialReason.DEPTH_LIMIT"]
    Depth -->|"Within Limit"| Exclude["ExcludePatternRegex"]
    
    Exclude -->|"Matches Excludes"| DR4["DenialReason.EXCLUDE_PATTERN"]
    Exclude -->|"No Match"| Include["IncludePatternRegex"]
    
    Include -->|"includePaths set & No Match"| DR5["DenialReason.INCLUDE_PATTERN"]
    Include -->|"Match or Unrestricted"| Backward["BackwardCrawlingCheck"]
    
    Backward -->|"Outside initial path & !allowBackwardCrawling"| DR6["DenialReason.BACKWARD_CRAWLING"]
    Backward -->|"Within Path"| Robots["WebCrawler.isRobotsAllowed()"]
    
    Robots -->|"Disallowed & !ignoreRobotsTxt"| DR7["DenialReason.ROBOTS_TXT"]
    Robots -->|"Allowed"| FileType["WebCrawler.isFile()"]
    
    FileType -->|"Non-document Extension"| DR8["DenialReason.FILE_TYPE"]
    FileType -->|"Document"| External["ExternalLinkCheck"]
    
    External -->|"Different Domain & !allowExternalContentLinks"| DR9["DenialReason.EXTERNAL_LINK"]
    External -->|"Same Domain"| Section["SectionAnchorCheck"]
    
    Section -->|"Has #anchor"| DR10["DenialReason.SECTION_LINK"]
    Section -->|"No Anchor"| Allowed["URLSuccessfullyAllowed"]
    
    DR1 --> Denied["URLRejected"]
    DR2 --> Denied
    DR3 --> Denied
    DR4 --> Denied
    DR5 --> Denied
    DR6 --> Denied
    DR7 --> Denied
    DR8 --> Denied
    DR9 --> Denied
    DR10 --> Denied
```
Sources: [apps/api/src/scraper/WebScraper/crawler.ts:41-53](), [apps/api/src/scraper/WebScraper/crawler.ts:277-443]()

### Denial Reasons Reference

Every rejected URL is associated with a descriptive denial string defined in the `DenialReason` enumeration:

| Enum Key | Description & Trigger Condition |
|----------|---------------------------------|
| `DEPTH_LIMIT` | Exceeds `maxCrawledDepth` or path segments limit [apps/api/src/scraper/WebScraper/crawler.ts:42-42](). |
| `EXCLUDE_PATTERN` | Matches regular expression patterns specified in `excludePaths` [apps/api/src/scraper/WebScraper/crawler.ts:43-43](). |
| `INCLUDE_PATTERN` | Fails to match any pattern in `includePaths` when specified [apps/api/src/scraper/WebScraper/crawler.ts:44-44](). |
| `ROBOTS_TXT` | Blocked by target domain's `robots.txt` rules and `ignoreRobotsTxt` is false [apps/api/src/scraper/WebScraper/crawler.ts:45-45](). |
| `FILE_TYPE` | Points to a skipped binary/static asset extension [apps/api/src/scraper/WebScraper/crawler.ts:46-46](). |
| `URL_PARSE_ERROR` | Malformed or unsupported URL syntax [apps/api/src/scraper/WebScraper/crawler.ts:47-47](). |
| `BACKWARD_CRAWLING` | Lies outside the seed URL path hierarchy while `allowBackwardCrawling` is false [apps/api/src/scraper/WebScraper/crawler.ts:48-48](). |
| `SOCIAL_MEDIA` | Target is an email link or social platform endpoint [apps/api/src/scraper/WebScraper/crawler.ts:49-49](). |
| `EXTERNAL_LINK` | Resolves to an external domain while `allowExternalLinks` is false [apps/api/src/scraper/WebScraper/crawler.ts:50-50](). |
| `SECTION_LINK` | Contains an anchor fragment (`#`) pointing to a page section [apps/api/src/scraper/WebScraper/crawler.ts:51-51](). |
| `NON_WEB_PROTOCOL` | Uses non-HTTP/HTTPS protocols like `ftp:`, `tel:`, or `mailto:` [apps/api/src/scraper/WebScraper/crawler.ts:52-52](). |

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:41-53]()

## Discovery Depth and Path Depth

### Discovery Depth
Discovery depth limits candidate expansion across recursive link hops. 
- `maxDiscoveryDepth`: Maximum hop count from the seed URL. Managed on `WebCrawler` properties [apps/api/src/scraper/WebScraper/crawler.ts:85-86]().

### Path Depth
Path depth evaluates segment count using `getURLDepth` [apps/api/src/scraper/WebScraper/utils/maxDepthUtils.ts:1-10](). URLs surpassing `maxCrawledDepth` are denied with `DenialReason.DEPTH_LIMIT`.

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:310-322](), [apps/api/src/scraper/WebScraper/utils/maxDepthUtils.ts:1-10]()

## Include and Exclude Patterns

Regex patterns can be tested against the path segment or the full URL depending on configuration flags:

- `excludes`: Array of regex strings; matching URLs are rejected [apps/api/src/scraper/WebScraper/crawler.ts:67-67]().
- `includes`: Array of regex strings; if populated, only matching URLs pass [apps/api/src/scraper/WebScraper/crawler.ts:66-66]().
- `regexOnFullURL`: When `true`, patterns inspect the entire URL string instead of the relative pathname [apps/api/src/scraper/WebScraper/crawler.ts:82-82]().

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:66-82](), [apps/api/src/scraper/WebScraper/crawler.ts:324-360]()

## robots.txt Compliance

The crawler evaluates site rules using `robots-parser` wrapped via `isUrlAllowedByRobots` [apps/api/src/lib/robots-txt.ts:14-15](). 

- **Robots Recording**: Blocked URLs are tracked using `recordRobotsBlocked` in Redis to provide summary warnings in crawl metadata [apps/api/src/lib/crawl-redis.ts:81-93]() and tested in unit suites [apps/api/src/__tests__/snips/v2/crawl-robots.test.ts:30-86]().
- **Ignore Flag**: Setting `ignoreRobotsTxt: true` bypasses parser evaluations entirely [apps/api/src/scraper/WebScraper/__tests__/robots-denial.test.ts:39-48]().

Sources: [apps/api/src/lib/robots-txt.ts:12-15](), [apps/api/src/lib/crawl-redis.ts:81-93](), [apps/api/src/__tests__/snips/v2/crawl-robots.test.ts:30-86]()

## Threat Protection and Enterprise Filtering

Enterprise deployments enforce threat classification prior to crawling candidate URLs.

- **Threat Modes**: Configured via `ThreatProtectionMode` (`off`, `normal`, `zscaler`) [apps/api/src/lib/threat-protection/types.ts:4-41]().
- **Policy Checking**: `checkUrl` evaluates rules against local blocklists, synced categories, and Google Web Risk or Zscaler providers [apps/api/src/lib/threat-protection/request.ts:32-34]().
- **Threat Deduplication**: Blocked discoveries are registered via `recordThreatBlocked` to bill scan fees exactly once per canonical URL per crawl [apps/api/src/lib/crawl-redis.ts:112-125]().

Sources: [apps/api/src/lib/threat-protection/types.ts:4-41](), [apps/api/src/lib/threat-protection/request.ts:32-34](), [apps/api/src/lib/crawl-redis.ts:112-125]()

## Implementation Details

### File Type Filtering
The crawler checks asset extensions against static lists to avoid downloading non-document content:
- **Images**: `.png`, `.jpg`, `.jpeg`, `.gif`, `.svg`, `.webp`, `.ico`
- **Media**: `.mp4`, `.mp3`, `.wav`, `.avi`, `.flv`
- **Styles/Scripts**: `.css`, `.js`, `.woff`, `.woff2`, `.ttf`
- **Archives**: `.zip`, `.exe`, `.dmg`, `.gz`

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:749-790]()

### Blocklist Service
Global site blocklisting is managed by `isUrlBlocked`, querying restriction configurations and persistence tables (`schema.blocklist`) before task admission [apps/api/src/scraper/WebScraper/utils/blocklist.ts:66-67]().

Sources: [apps/api/src/scraper/WebScraper/utils/blocklist.ts:32-77]()

### Billing Integration
Threat protection scans bill credit costs (e.g., +2 credits per unique canonical URL scanned) through `calculateThreatScanCredits` regardless of whether the URL is subsequently allowed or denied [apps/api/src/lib/scrape-billing.ts:72-73]().

Sources: [apps/api/src/lib/scrape-billing.ts:71-73](), [apps/api/src/services/worker/scrape-worker.ts:147-186]()

## Configuration Reference

### WebCrawler Initialization Options
The `WebCrawler` constructor accepts these filtering parameters:

```typescript
constructor({
  jobId,
  initialUrl,
  baseUrl,
  includes,
  excludes,
  maxCrawledLinks,
  limit,
  maxCrawledDepth,
  allowBackwardCrawling,
  allowExternalContentLinks,
  allowSubdomains,
  ignoreRobotsTxt,
  regexOnFullURL,
  maxDiscoveryDepth,
  currentDiscoveryDepth,
  zeroDataRetention,
  location,
  headers,
  robotsUserAgent,
  lockdown,
})
```
Sources: [apps/api/src/scraper/WebScraper/crawler.ts:94-138]()

---

# Page: Crawl State Management

# Crawl State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/crawl.test.ts](apps/api/src/__tests__/snips/v2/crawl.test.ts)
- [apps/api/src/controllers/v0/crawl-status.ts](apps/api/src/controllers/v0/crawl-status.ts)
- [apps/api/src/controllers/v0/crawl.ts](apps/api/src/controllers/v0/crawl.ts)
- [apps/api/src/controllers/v1/batch-scrape.ts](apps/api/src/controllers/v1/batch-scrape.ts)
- [apps/api/src/controllers/v1/crawl-status-ws.ts](apps/api/src/controllers/v1/crawl-status-ws.ts)
- [apps/api/src/controllers/v1/crawl-status.ts](apps/api/src/controllers/v1/crawl-status.ts)
- [apps/api/src/controllers/v1/crawl.ts](apps/api/src/controllers/v1/crawl.ts)
- [apps/api/src/controllers/v2/batch-scrape.ts](apps/api/src/controllers/v2/batch-scrape.ts)
- [apps/api/src/controllers/v2/crawl-status.ts](apps/api/src/controllers/v2/crawl-status.ts)
- [apps/api/src/controllers/v2/crawl.ts](apps/api/src/controllers/v2/crawl.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/lib/concurrency-limit.ts](apps/api/src/lib/concurrency-limit.ts)
- [apps/api/src/lib/crawl-redis.ts](apps/api/src/lib/crawl-redis.ts)
- [apps/api/src/scraper/WebScraper/crawler.ts](apps/api/src/scraper/WebScraper/crawler.ts)
- [apps/api/src/scraper/WebScraper/sitemap.ts](apps/api/src/scraper/WebScraper/sitemap.ts)
- [apps/api/src/services/queue-jobs.ts](apps/api/src/services/queue-jobs.ts)
- [apps/api/src/services/queue-service.ts](apps/api/src/services/queue-service.ts)
- [apps/api/src/services/queue-worker.ts](apps/api/src/services/queue-worker.ts)
- [apps/api/src/services/worker/crawl-logic.test.ts](apps/api/src/services/worker/crawl-logic.test.ts)
- [apps/api/src/services/worker/crawl-logic.ts](apps/api/src/services/worker/crawl-logic.ts)
- [apps/api/src/services/worker/scrape-worker.ts](apps/api/src/services/worker/scrape-worker.ts)

</details>



This document covers Redis-based crawl state tracking in Firecrawl. The system uses Redis as an ephemeral state store with 24-hour TTLs for crawl coordination, URL deduplication, and job completion tracking. For persistent metadata storage, see page 11.1 [apps/api/src/lib/crawl-redis.ts:1-79]().

## Overview

Firecrawl's crawl state management system coordinates distributed scrape workers processing multi-page crawls. The system maintains state in Redis using key-value pairs, sets, and sorted sets with automatic expiration. Crawl state management serves four primary functions:

1. **Crawl Configuration Storage** - Persisting `StoredCrawl` objects containing crawler options, scrape options, and team metadata [apps/api/src/lib/crawl-redis.ts:18-43]().
2. **Job Tracking** - Maintaining sets of job IDs for tracking crawl progress and determining completion [apps/api/src/lib/crawl-redis.ts:186-192]().
3. **URL Deduplication** - Preventing duplicate scrapes through visited and unique URL sets [apps/api/src/lib/crawl-redis.ts:405-467]().
4. **Completion Detection** - Determining when all discovered URLs and kickoff tasks have finished [apps/api/src/lib/crawl-redis.ts:229-252]().

All Redis keys related to crawls use a 24-hour TTL, matching the maximum crawl duration enforced by the system [apps/api/src/lib/crawl-redis.ts:68-75]().

Sources: [apps/api/src/lib/crawl-redis.ts:1-79](), [apps/api/src/scraper/WebScraper/crawler.ts:62-116]()

---

## StoredCrawl State Objects and Lifecycle

The `StoredCrawl` interface defines the core state object for each crawl, stored as JSON at `crawl:{id}` in Redis [apps/api/src/lib/crawl-redis.ts:18-43]():

```typescript
export type StoredCrawl = {
  originUrl?: string;
  crawlerOptions: any;
  scrapeOptions: Omit<ScrapeOptions, "timeout">;
  internalOptions: InternalOptions;
  team_id: string;
  robots?: string;
  cancelled?: boolean;
  createdAt: number;
  maxConcurrency?: number;
  zeroDataRetention?: boolean;
  queueBackend?: "pg" | "fdb";
  v1?: boolean;
  webhook?: WebhookConfig;
  requestId?: string;
  origin?: string;
};
```

Diagram: StoredCrawl State Lifecycle
```mermaid
stateDiagram-v2
    [*] --> Created: "saveCrawl()"
    Created --> Active: "markCrawlActive()"
    Active --> Active: "getCrawl() (refresh TTL)"
    Active --> Cancelled: "sc.cancelled = true"
    Active --> Finished: "finishCrawl()"
    Cancelled --> Finished: "finishCrawl()"
    Finished --> [*]
    
    note right of Created
        Key: "crawl:id"
        TTL: 24 hours
        Added to: "crawls_by_team_id:team_id"
    end note
    
    note right of Active
        Added to: "active_crawls" set
        "getCrawl()" resets TTL to 24h
        Workers consume for scraping
    end note
    
    note right of Finished
        Removed from: "active_crawls"
        Removed from: "crawls_by_team_id:team_id"
        Deleted: "crawl:id:visited"
        Deleted: "crawl:id:visited_unique"
    end
```

### Core State Functions

The `apps/api/src/lib/crawl-redis.ts` module provides core state management helpers:

| Function | Purpose | Redis Operations | Used By |
|----------|---------|------------------|---------|
| `saveCrawl(id, crawl)` | Persist StoredCrawl | SET `crawl:{id}` with 24hr TTL<br/>SADD `crawls_by_team_id:{team_id}` | `crawlController` [apps/api/src/lib/crawl-redis.ts:45-78]() |
| `getCrawl(id)` | Retrieve StoredCrawl | GET `crawl:{id}`<br/>EXPIRE `crawl:{id}` 24hr (refresh) | Scrape workers [apps/api/src/lib/crawl-redis.ts:131-156]() |
| `markCrawlActive(id)` | Mark crawl started | SADD `active_crawls` {id} | `crawlController` [apps/api/src/lib/crawl-redis.ts:127-129]() |
| `recordRobotsBlocked(crawlId, urls)` | Track blocked URL | SADD `crawl:{id}:robots_blocked` | `scrape-worker.ts` [apps/api/src/lib/crawl-redis.ts:81-93]() |
| `recordThreatBlocked(crawlId, url, decision)` | Dedup & track threat blocks | HSETNX `crawl:{id}:threat_blocked` | `scrape-worker.ts` [apps/api/src/lib/crawl-redis.ts:112-125]() |

Sources: [apps/api/src/lib/crawl-redis.ts:45-156](), [apps/api/src/lib/crawl-redis.ts:253-290]()

---

## Redis Key Patterns

Diagram: Crawl State Key Architecture
```mermaid
graph TB
    subgraph Metadata["Crawl Metadata [crawl-redis.ts]"]
        CrawlID["crawl:{id} (JSON StoredCrawl)"]
        CrawlFinish["crawl:{id}:finish (string flag)"]
        KickoffFinish["crawl:{id}:kickoff:finish (string flag)"]
    end
    
    subgraph JobTracking["Job Tracking [crawl-redis.ts]"]
        Jobs["crawl:{id}:jobs (set of job_ids)"]
        JobsQualified["crawl:{id}:jobs_qualified (set of job_ids)"]
        JobsDone["crawl:{id}:jobs_done (set of job_ids)"]
        JobsOrdered["crawl:{id}:jobs_donez_ordered (zset: score=timestamp)"]
    end
    
    subgraph URLDedup["URL Deduplication [crawl-redis.ts]"]
        Visited["crawl:{id}:visited (set of URL permutations)"]
        VisitedUnique["crawl:{id}:visited_unique (set of original URLs)"]
        RobotsBlocked["crawl:{id}:robots_blocked (set of blocked URLs)"]
        ThreatBlocked["crawl:{id}:threat_blocked (hash of blocked URLs)"]
    end
    
    subgraph GlobalSets["Global Sets"]
        ActiveCrawls["active_crawls (set of crawl_ids)"]
        TeamCrawls["crawls_by_team_id:{team_id} (set of crawl_ids)"]
    end
```

### Key Usage Patterns

| Key Pattern | Type | Purpose | Populated By | Consumed By |
|-------------|------|---------|--------------|-------------|
| `crawl:{id}` | String | StoredCrawl state | `saveCrawl()` [apps/api/src/lib/crawl-redis.ts:45]() | `getCrawl()` [apps/api/src/lib/crawl-redis.ts:131]() |
| `crawl:{id}:jobs` | Set | All job IDs | `addCrawlJob()` [apps/api/src/lib/crawl-redis.ts:166]() | Crawl status controllers |
| `crawl:{id}:jobs_done` | Set | Completed job IDs | `addCrawlJobDone()` [apps/api/src/lib/crawl-redis.ts:195]() | Completion checks |
| `crawl:{id}:jobs_donez_ordered` | ZSet | Completed jobs by time | `addCrawlJobDone()` [apps/api/src/lib/crawl-redis.ts:195]() | Paginated status |
| `crawl:{id}:visited` | Set | URL permutations | `lockURL()` [apps/api/src/lib/crawl-redis.ts:405]() | Dedup verification |
| `crawl:{id}:threat_blocked` | Hash | Threat scan dedup | `recordThreatBlocked()` [apps/api/src/lib/crawl-redis.ts:112]() | Billing calculation |

Sources: [apps/api/src/lib/crawl-redis.ts:45-290]()

---

## Job Tracking and Completion Detection

Crawl state tracks jobs through multiple Redis sets to enable progress monitoring and completion detection.

### Job Tracking Functions

- `addCrawlJob(id, job_id)`: Uses pipeline to execute `SADD crawl:{id}:jobs` and `SADD crawl:{id}:jobs_qualified`, setting 24h expiration [apps/api/src/lib/crawl-redis.ts:166-193]().
- `addCrawlJobDone(id, job_id, success)`: Records job completion in `crawl:{id}:jobs_done` and `crawl:{id}:jobs_donez_ordered` using completion timestamps as scores [apps/api/src/lib/crawl-redis.ts:195-227]().

### Crawl Completion Detection

Completion detection relies on evaluating whether all dispatched tasks are finished and kickoff routines are complete [apps/api/src/lib/crawl-redis.ts:229-252](). Kickoff completion is flagged via `crawl:{id}:kickoff:finish` [apps/api/src/lib/crawl-redis.ts:253-260]().

Sources: [apps/api/src/lib/crawl-redis.ts:166-260]()

---

## URL Deduplication, Locking, and Threat Protection

The deduplication subsystem prevents duplicate processing across URL normalizations and variants.

Diagram: Crawl Initialization & URL Locking Flow
```mermaid
sequenceDiagram
    participant Controller as "crawlController"
    participant Redis as "crawl-redis.ts"
    participant Worker as "scrape-worker.ts"
    
    Controller->>Controller: "Generate crawl_id (uuidv7)"
    Controller->>Redis: "saveCrawl(id, sc)"
    Controller->>Redis: "markCrawlActive(id)"
    Controller->>Redis: "addCrawlJob(id, kickoff_job_id)"
    Worker->>Redis: "lockURL(id, url)"
    Worker->>Redis: "addCrawlJobDone(id, job_id, true)"
```

### URL Locking Implementation
`lockURL()` normalizes incoming URLs, generates permutations (protocol variants, trailing slashes, www subdomains), and attempts an atomic `SADD` against `crawl:{id}:visited`. If the return value is `1`, the URL is successfully locked for processing; if `0`, it is recognized as a duplicate.

### Threat Protection Deduplication
`recordThreatBlocked(crawlId, url, decision)` uses `HSETNX` on `crawl:{id}:threat_blocked` to guarantee that repeated encounters with blocked malicious or restricted links within a single crawl bill scan fees exactly once [apps/api/src/lib/crawl-redis.ts:112-125]().

Sources: [apps/api/src/lib/crawl-redis.ts:80-125](), [apps/api/src/lib/crawl-redis.ts:405-467]()

---

# Page: LLM and AI Integration

# LLM and AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/cost-tracking-helpers.ts](apps/api/src/__tests__/snips/cost-tracking-helpers.ts)
- [apps/api/src/__tests__/snips/job-log.ts](apps/api/src/__tests__/snips/job-log.ts)
- [apps/api/src/__tests__/snips/v2/developer.test.ts](apps/api/src/__tests__/snips/v2/developer.test.ts)
- [apps/api/src/__tests__/snips/v2/endpoint-feedback.test.ts](apps/api/src/__tests__/snips/v2/endpoint-feedback.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-lockdown.test.ts](apps/api/src/__tests__/snips/v2/scrape-lockdown.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-x-twitter.test.ts](apps/api/src/__tests__/snips/v2/scrape-x-twitter.test.ts)
- [apps/api/src/controllers/v2/__tests__/research-proxy-zdr.test.ts](apps/api/src/controllers/v2/__tests__/research-proxy-zdr.test.ts)
- [apps/api/src/lib/ai-usage-telemetry.test.ts](apps/api/src/lib/ai-usage-telemetry.test.ts)
- [apps/api/src/lib/ai-usage-telemetry.ts](apps/api/src/lib/ai-usage-telemetry.ts)
- [apps/api/src/lib/generic-ai.ts](apps/api/src/lib/generic-ai.ts)
- [apps/api/src/lib/xai-x-search.test.ts](apps/api/src/lib/xai-x-search.test.ts)
- [apps/api/src/lib/xai-x-search.ts](apps/api/src/lib/xai-x-search.ts)
- [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.test.ts](apps/api/src/scraper/scrapeURL/engines/x-twitter/index.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts](apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/x-twitter/url.ts](apps/api/src/scraper/scrapeURL/engines/x-twitter/url.ts)

</details>



This document covers Firecrawl's integration of Large Language Models (LLMs) for structured data extraction, autonomous research, and intelligent content processing. The system uses a unified AI SDK to route requests across multiple providers (OpenAI, Anthropic, Google, xAI, etc.) and employs sophisticated schema processing, telemetry wrapping, and specialized tool execution workflows.

## Overview

Firecrawl integrates LLMs throughout the data scraping and analysis pipelines:

- **AI Provider Router**: A unified interface for multi-provider model selection and cost telemetry [apps/api/src/lib/generic-ai.ts:57-73]().
- **Extract Service**: An advanced workflow for structured data extraction from web content [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:1-66]().
- **Agent System**: Autonomous capabilities and search enhancements using specialized model configurations.
- **Deep Research and LLMs.txt Generation**: Automated research services and documentation generation [apps/api/src/__tests__/snips/v2/developer.test.ts:19-43]().

## AI Provider Integration and Model Routing

The `getModel` function inside `apps/api/src/lib/generic-ai.ts` acts as the central router for instantiating language models across supported providers like OpenAI, Anthropic, Google, and Ollama [apps/api/src/lib/generic-ai.ts:13-55](). It handles model overrides and applies usage telemetry wrappers.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt[""User Prompt & Schema""]
        ModelConfig[""Model Override Configuration""]
    end

    subgraph "Code Entity Space"
        GetModel[""getModel(name, provider, options)<br/>(generic-ai.ts:57)""]
        Telemetry[""withUsageTelemetry(model)<br/>(ai-usage-telemetry.ts:74)""]
        ProviderMap[""providerList[provider]<br/>(generic-ai.ts:25)""]
    end

    UserPrompt --> GetModel
    ModelConfig --> GetModel
    GetModel --> Telemetry
    Telemetry --> ProviderMap
```
**Sources**: [apps/api/src/lib/generic-ai.ts:13-73](), [apps/api/src/lib/ai-usage-telemetry.ts:74-76]()

### Usage Telemetry Middleware

To capture token metrics—such as cached input tokens, reasoning tokens, and tool usage—Firecrawl wraps language model instances with `withUsageTelemetry` [apps/api/src/lib/ai-usage-telemetry.ts:74-76](). This middleware intercepts execution spans (`ai.generateText.doGenerate` / `ai.generateObject.doGenerate`) and injects detailed OpenTelemetry attributes [apps/api/src/lib/ai-usage-telemetry.ts:17-46]().

**Sources**: [apps/api/src/lib/ai-usage-telemetry.ts:1-76]()

## Specialized Engines and Tool Execution

Certain extraction targets—such as X/Twitter URLs—require specialized engine handlers that interface directly with provider toolsets (e.g., xAI's `xSearch`) [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:1-70]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        TargetUrl[""X/Twitter URL or Profile Handle""]
        ExtractedPost[""Parsed Post & Profile Attributes""]
    end

    subgraph "Code Entity Space"
        ParseUrl[""parseXTwitterUrl(url)<br/>(url.ts:35)""]
        ScrapeEngine[""scrapeURLWithXTwitter(meta)<br/>(index.ts:240)""]
        RecordCost[""recordGrokCost(meta, method, result)<br/>(index.ts:39)""]
        ParseUsage[""xSearchUsageFromResponseBody(body)<br/>(xai-x-search.ts:27)""]
    end

    TargetUrl --> ParseUrl
    ParseUrl --> ScrapeEngine
    ScrapeEngine --> RecordCost
    RecordCost --> ParseUsage
    ParseUsage --> ExtractedPost
```
**Sources**: [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:39-70](), [apps/api/src/scraper/scrapeURL/engines/x-twitter/url.ts:35-122](), [apps/api/src/lib/xai-x-search.ts:27-48]()

## Child Pages

For more in-depth technical details on specific AI subsystems, refer to the following child pages:

- **[AI Provider Router](#8.1)**: Details on the unified SDK, supported models, provider-specific configurations, and usage telemetry.
- **[Extract Service](#8.2)**: Deep dive into the extraction endpoint workflow, prompt building, schema normalization, and document scraping.
- **[Agent System](#8.3)**: Documentation on the agent endpoint, spark models, effort levels, agent hints middleware, and status/cancel actions.
- **[Deep Research and LLMs.txt Generation](#8.4)**: Explanation of the deep research service, research manager, research proxy, keyless research, and llms.txt generation.

---

# Page: AI Provider Router

# AI Provider Router

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/lib/branding/llm-cost-tracking.test.ts](apps/api/src/__tests__/lib/branding/llm-cost-tracking.test.ts)
- [apps/api/src/__tests__/lib/branding/llm-failure-fallback.test.ts](apps/api/src/__tests__/lib/branding/llm-failure-fallback.test.ts)
- [apps/api/src/__tests__/snips/cost-tracking-helpers.ts](apps/api/src/__tests__/snips/cost-tracking-helpers.ts)
- [apps/api/src/__tests__/snips/job-log.ts](apps/api/src/__tests__/snips/job-log.ts)
- [apps/api/src/__tests__/snips/v2/developer.test.ts](apps/api/src/__tests__/snips/v2/developer.test.ts)
- [apps/api/src/__tests__/snips/v2/endpoint-feedback.test.ts](apps/api/src/__tests__/snips/v2/endpoint-feedback.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-lockdown.test.ts](apps/api/src/__tests__/snips/v2/scrape-lockdown.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-query.test.ts](apps/api/src/__tests__/snips/v2/scrape-query.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-x-twitter.test.ts](apps/api/src/__tests__/snips/v2/scrape-x-twitter.test.ts)
- [apps/api/src/controllers/v0/crawl-cancel.ts](apps/api/src/controllers/v0/crawl-cancel.ts)
- [apps/api/src/controllers/v0/keyAuth.ts](apps/api/src/controllers/v0/keyAuth.ts)
- [apps/api/src/controllers/v1/crawl-cancel.ts](apps/api/src/controllers/v1/crawl-cancel.ts)
- [apps/api/src/controllers/v2/__tests__/research-proxy-zdr.test.ts](apps/api/src/controllers/v2/__tests__/research-proxy-zdr.test.ts)
- [apps/api/src/controllers/v2/crawl-cancel.ts](apps/api/src/controllers/v2/crawl-cancel.ts)
- [apps/api/src/lib/ai-usage-telemetry.test.ts](apps/api/src/lib/ai-usage-telemetry.test.ts)
- [apps/api/src/lib/ai-usage-telemetry.ts](apps/api/src/lib/ai-usage-telemetry.ts)
- [apps/api/src/lib/extract/usage/model-prices.ts](apps/api/src/lib/extract/usage/model-prices.ts)
- [apps/api/src/lib/generic-ai.ts](apps/api/src/lib/generic-ai.ts)
- [apps/api/src/lib/xai-x-search.test.ts](apps/api/src/lib/xai-x-search.test.ts)
- [apps/api/src/lib/xai-x-search.ts](apps/api/src/lib/xai-x-search.ts)
- [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.test.ts](apps/api/src/scraper/scrapeURL/engines/x-twitter/index.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts](apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/x-twitter/url.ts](apps/api/src/scraper/scrapeURL/engines/x-twitter/url.ts)
- [apps/api/src/scraper/scrapeURL/transformers/calculateCost.test.ts](apps/api/src/scraper/scrapeURL/transformers/calculateCost.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/query.test.ts](apps/api/src/scraper/scrapeURL/transformers/query.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/query.ts](apps/api/src/scraper/scrapeURL/transformers/query.ts)

</details>



## Purpose and Scope

The AI Provider Router is a unified technical interface for interacting with multiple Large Language Model (LLM) and embedding providers within the Firecrawl ecosystem. It abstracts provider-specific SDK implementations behind a consistent API, enabling dynamic model selection, fallback logic, telemetry instrumentation, and configuration via environment variables.

The router is primarily defined in `apps/api/src/lib/generic-ai.ts` and leverages the Vercel AI SDK (`ai`) to provide a standardized interface for text generation, structured extraction, and embeddings across diverse backends including OpenAI, Anthropic, Google (including Vertex AI), Groq, OpenRouter, Fireworks, DeepInfra, Ollama, and xAI.

Sources: [apps/api/src/lib/generic-ai.ts:1-76](), [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:1-4]()

---

## Architecture and Unified SDK Pattern

The AI Provider Router acts as a central hub, mapping internal model requests to specific provider adapters. It wraps model instances with usage telemetry middleware (`withUsageTelemetry`) before returning them to callers.

**System Entity Mapping**

```mermaid
graph TB
    subgraph "Internal Consumers (Code Entities)"
        LLMExtract["performLLMExtract<br/>(llmExtract.ts)"]
        QueryTransformer["performDirectQuoteQuery<br/>(query.ts)"]
        XTwitterEngine["scrapeURLWithXTwitter<br/>(x-twitter/index.ts)"]
    end
    
    subgraph "AI Provider Router (apps/api/src/lib/generic-ai.ts)"
        RouterFunc["getModel()"]
        EmbeddingFunc["getEmbeddingModel()"]
        Telemetry["withUsageTelemetry()"]
        ProviderMap["providerList Map"]
    end
    
    subgraph "Provider Adapters (SDKs)"
        OpenAI["@ai-sdk/openai"]
        Anthropic["@ai-sdk/anthropic"]
        Google["@ai-sdk/google"]
        Vertex["@ai-sdk/google-vertex"]
        Groq["@ai-sdk/groq"]
        OpenRouter["@openrouter/ai-sdk-provider"]
        Fireworks["@ai-sdk/fireworks"]
        DeepInfra["@ai-sdk/deepinfra"]
        Ollama["ollama-ai-provider-v2"]
        XAI["@ai-sdk/xai"]
    end
    
    LLMExtract -- "calls" --> RouterFunc
    QueryTransformer -- "calls" --> RouterFunc
    XTwitterEngine -- "uses" --> XAI
    
    RouterFunc --> Telemetry
    Telemetry --> ProviderMap
    EmbeddingFunc --> ProviderMap
    
    ProviderMap --> OpenAI
    ProviderMap --> Anthropic
    ProviderMap --> Google
    ProviderMap --> Vertex
    ProviderMap --> Groq
    ProviderMap --> OpenRouter
    ProviderMap --> Fireworks
    ProviderMap --> DeepInfra
    ProviderMap --> Ollama
```

Sources: [apps/api/src/lib/generic-ai.ts:1-76](), [apps/api/src/scraper/scrapeURL/transformers/query.ts:1-10](), [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:1-10]()

---

## Supported Providers

The router supports multiple providers through specialized SDK adapters initialized with environment variables:

| Provider | SDK Implementation | Configuration Variable(s) |
| :--- | :--- | :--- |
| **OpenAI** | `createOpenAI` | `OPENAI_API_KEY`, `OPENAI_BASE_URL` [apps/api/src/lib/generic-ai.ts:26-29]() |
| **Ollama** | `createOllama` | `OLLAMA_BASE_URL` [apps/api/src/lib/generic-ai.ts:30-32]() |
| **Anthropic** | `anthropic` | `ANTHROPIC_API_KEY` [apps/api/src/lib/generic-ai.ts:33-33]() |
| **Groq** | `groq` | `GROQ_API_KEY` [apps/api/src/lib/generic-ai.ts:34-34]() |
| **Google** | `google` | `GOOGLE_GENERATIVE_AI_API_KEY` [apps/api/src/lib/generic-ai.ts:35-35]() |
| **OpenRouter** | `createOpenRouter` | `OPENROUTER_API_KEY` [apps/api/src/lib/generic-ai.ts:36-38]() |
| **Fireworks** | `fireworks` | `FIREWORKS_API_KEY` [apps/api/src/lib/generic-ai.ts:39-39]() |
| **DeepInfra** | `deepinfra` | `DEEPINFRA_API_KEY` [apps/api/src/lib/generic-ai.ts:40-40]() |
| **Vertex AI** | `createVertex` | `VERTEX_CREDENTIALS` [apps/api/src/lib/generic-ai.ts:41-54]() |
| **xAI** | `createXai` | `XAI_API_KEY` [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:1]() |

Sources: [apps/api/src/lib/generic-ai.ts:1-55](), [apps/api/src/lib/ai-usage-telemetry.test.ts:1-12]()

---

## Model Selection and Routing Logic

### Core Functions

The routing logic is encapsulated in two main exported functions defined in `apps/api/src/lib/generic-ai.ts`:

1. **`getModel(name, provider, options)`**:
   - Determines the default provider (`ollama` if `OLLAMA_BASE_URL` is set, otherwise `openai`) [apps/api/src/lib/generic-ai.ts:23-23]().
   - Resolves model overrides via `config.MODEL_NAME`, unless `options.ignoreModelOverride` is true [apps/api/src/lib/generic-ai.ts:65-67]().
   - Applies special handling for `o3-mini` models on OpenAI by forcing the `.chat()` method instead of the Responses API [apps/api/src/lib/generic-ai.ts:68-71]().
   - Wraps the returned model in `withUsageTelemetry` [apps/api/src/lib/generic-ai.ts:70-72]().

2. **`getEmbeddingModel(name, provider)`**:
   - Retrieves the embedding model using `config.MODEL_EMBEDDING_NAME` if specified, falling back to the requested `name` [apps/api/src/lib/generic-ai.ts:75-82]().

Sources: [apps/api/src/lib/generic-ai.ts:57-82]()

---

## Usage Telemetry and OpenTelemetry Integration

The `withUsageTelemetry` wrapper records granular execution metrics and token usage spans via OpenTelemetry [apps/api/src/lib/ai-usage-telemetry.ts]().

**Telemetry Data Flow**

```mermaid
sequenceDiagram
    participant Caller as Caller / Engine
    participant Model as AI Model Instance
    participant Wrapper as withUsageTelemetry()
    participant OTEL as OpenTelemetry Exporter

    Caller->>Wrapper: generateText / generateObject / streamText
    Wrapper->>Model: Execute generation request
    Model-->>Wrapper: Response with content, usage, and raw body
    Wrapper->>OTEL: Record span attributes (ai.usage.*, promptTokens, cachedInputTokens, reasoningTokens)
    Wrapper-->>Caller: Generation result
```

- **Cached Tokens & Reasoning**: Captures provider-specific response bodies (such as OpenAI Responses API details and xAI X Search tool metrics) to record cached input tokens and reasoning tokens [apps/api/src/lib/ai-usage-telemetry.test.ts:51-114]().
- **Attribute Recording**: Populates OpenTelemetry spans with standardized attributes like `ai.usage.promptTokens`, `ai.usage.completionTokens`, `ai.usage.cachedInputTokens`, and `ai.usage.reasoningTokens` [apps/api/src/lib/ai-usage-telemetry.test.ts:208-217]().

Sources: [apps/api/src/lib/generic-ai.ts:11](), [apps/api/src/lib/ai-usage-telemetry.test.ts:1-219]()

---

## Model Pricing and Cost Management

The system maintains a comprehensive model pricing dictionary and token cost calculator to track resource consumption and enforce budgets [apps/api/src/lib/extract/usage/model-prices.ts]().

- **Pricing Table (`modelPrices`)**: Stores token rates, max tokens, and feature support flags (such as prompt caching, response schemas, and function calling) for models like `gpt-4o`, `gpt-4o-mini`, `o1-mini`, and custom fine-tunes [apps/api/src/lib/extract/usage/model-prices.ts:5-117]().
- **Cost Calculation (`calculateCost`)**: Computes monetary cost based on input/output token counts, handling special tiered pricing structures (e.g., `gemini-2.5-pro` input token tiers) and issuing warnings for unknown models [apps/api/src/scraper/scrapeURL/transformers/calculateCost.test.ts:1-65]().
- **Tool Fees**: Incorporates server-side tool execution fees on top of token costs, such as xAI's per-item X Search fees tracked in the X/Twitter scraping engine [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:37-70]().

Sources: [apps/api/src/lib/extract/usage/model-prices.ts:1-117](), [apps/api/src/scraper/scrapeURL/transformers/calculateCost.test.ts:1-65](), [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:37-70]()

---

# Page: Extract Service

# Extract Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/e2e_extract/index.test.ts](apps/api/src/__tests__/e2e_extract/index.test.ts)
- [apps/api/src/controllers/v1/extract-status.ts](apps/api/src/controllers/v1/extract-status.ts)
- [apps/api/src/controllers/v2/extract-status.ts](apps/api/src/controllers/v2/extract-status.ts)
- [apps/api/src/controllers/v2/feedback/feedback-store.ts](apps/api/src/controllers/v2/feedback/feedback-store.ts)
- [apps/api/src/lib/bigtable-row-key.ts](apps/api/src/lib/bigtable-row-key.ts)
- [apps/api/src/lib/change-tracking-store.ts](apps/api/src/lib/change-tracking-store.ts)
- [apps/api/src/lib/extract/build-prompts.ts](apps/api/src/lib/extract/build-prompts.ts)
- [apps/api/src/lib/extract/config.ts](apps/api/src/lib/extract/config.ts)
- [apps/api/src/lib/extract/extract-redis.ts](apps/api/src/lib/extract/extract-redis.ts)
- [apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.test.ts](apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.test.ts)
- [apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.ts](apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.ts)
- [apps/api/src/lib/extract/fire-0/llmExtract-f0.test.ts](apps/api/src/lib/extract/fire-0/llmExtract-f0.test.ts)
- [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts](apps/api/src/lib/extract/fire-0/llmExtract-f0.ts)
- [apps/api/src/lib/extract/fire-0/url-processor-f0.ts](apps/api/src/lib/extract/fire-0/url-processor-f0.ts)
- [apps/api/src/lib/operational-job-access.test.ts](apps/api/src/lib/operational-job-access.test.ts)
- [apps/api/src/lib/operational-job-access.ts](apps/api/src/lib/operational-job-access.ts)
- [apps/api/src/lib/request-credits-analytics.test.ts](apps/api/src/lib/request-credits-analytics.test.ts)
- [apps/api/src/lib/request-credits-analytics.ts](apps/api/src/lib/request-credits-analytics.ts)

</details>



The Extract Service is an LLM-powered structured data extraction system that scrapes web pages and extracts data conforming to a user-provided JSON schema. It accepts one or more URLs, optionally discovers additional URLs through web search or sitemaps, scrapes their content, and uses an AI model to extract structured information matching the specified schema.

For general scraping without LLM extraction, see [Scrape Endpoints](#4.2). For web search functionality, see [Search Endpoints](#4.6). For multi-page crawling, see [Crawl Endpoints](#4.3).

---

## Architecture Overview

The Extract Service operates as an asynchronous job processing system with request validation, queuing, document scraping, and LLM-based extraction. It manages operational job access via Bigtable and falls back to Redis or Google Cloud Storage (GCS) for terminal job results.

### Title: Extract Service Architecture and Data Flow
```mermaid
graph TB
    subgraph "API Layer"
        ExtractStatusV1["extractStatusController<br/>(apps/api/src/controllers/v1/extract-status.ts)"]
        ExtractStatusV2["extractStatusController<br/>(apps/api/src/controllers/v2/extract-status.ts)"]
        OperationalAccess["getExtractJobAccess<br/>(apps/api/src/lib/operational-job-access.ts)"]
    end
    
    subgraph "Storage and State Layer"
        RedisExtract["getExtract / saveExtract<br/>(apps/api/src/lib/extract/extract-redis.ts)"]
        GCSJobs["getJobFromGCS<br/>(apps/api/src/lib/gcs-jobs.ts)"]
        ChangeTracking["changeTrackingGetLastScrape<br/>(apps/api/src/lib/change-tracking-store.ts)"]
    end
    
    subgraph "Extraction Pipeline (Fire-0)"
        LLMExtractF0["generateCompletions_F0<br/>(apps/api/src/lib/extract/fire-0/llmExtract-f0.ts)"]
        TokenTrim["trimToTokenLimit_F0<br/>(apps/api/src/lib/extract/fire-0/llmExtract-f0.ts)"]
        PromptBuilder["buildRefrasedPrompt<br/>(apps/api/src/lib/extract/build-prompts.ts)"]
        SchemaAnalyzer["analyzeSchemaAndPrompt_F0<br/>(apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.ts)"]
    end

    ExtractStatusV1 --> OperationalAccess
    ExtractStatusV2 --> OperationalAccess
    ExtractStatusV1 --> RedisExtract
    ExtractStatusV2 --> RedisExtract
    ExtractStatusV1 --> GCSJobs
    ExtractStatusV2 --> GCSJobs
    LLMExtractF0 --> TokenTrim
    SchemaAnalyzer --> PromptBuilder
```
Sources: 
- [apps/api/src/controllers/v1/extract-status.ts:32-129]()
- [apps/api/src/controllers/v2/extract-status.ts:33-138]()
- [apps/api/src/lib/extract/extract-redis.ts:51-166]()
- [apps/api/src/lib/operational-job-access.ts:24-66]()
- [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:44-174]()
- [apps/api/src/lib/extract/build-prompts.ts:1-64]()

---

## Request Flow and Schema Normalization

Extract status checks and result retrieval use multi-tier lookups to verify permissions and fetch output data.

### Job Access and Status Retrieval Flow
The status controllers (`extractStatusController`) validate team ownership using Bigtable operational records before consulting execution state.

### Title: Extract Status Resolution Flow
```mermaid
graph TB
    subgraph "Incoming Request"
        Req["extractStatusController<br/>(apps/api/src/controllers/v1/extract-status.ts)"]
    end

    subgraph "Authorization & Access"
        DBAuth{"config.USE_DB_AUTHENTICATION"}
        CheckAccess["getExtractJobAccess<br/>(apps/api/src/lib/operational-job-access.ts)"]
    end

    subgraph "Result Resolution"
        GetRedis["getExtract<br/>(apps/api/src/lib/extract/extract-redis.ts)"]
        CheckGCS{"config.GCS_BUCKET_NAME"}
        FetchGCS["getJobFromGCS<br/>(apps/api/src/lib/gcs-jobs.ts)"]
        FetchRedisResult["getExtractResult<br/>(apps/api/src/lib/extract/extract-redis.ts)"]
    end

    Req --> DBAuth
    DBAuth -- "true" --> CheckAccess
    DBAuth -- "false" --> GetRedis
    CheckAccess --> GetRedis
    GetRedis --> CheckGCS
    CheckGCS -- "configured" --> FetchGCS
    CheckGCS -- "not configured" --> FetchRedisResult
```
Sources:
- [apps/api/src/controllers/v1/extract-status.ts:32-129]()
- [apps/api/src/controllers/v2/extract-status.ts:33-138]()
- [apps/api/src/lib/operational-job-access.ts:24-60]()
- [apps/api/src/lib/extract/extract-redis.ts:51-166]()

---

## Prompt Building and Schema Analysis

The extract subsystem uses helper functions in `build-prompts.ts` to construct LLM prompts for search query rephrasing, pre-reranking, and multi-entity classification.

### Key Prompt Generators
- `buildRefrasedPrompt`: Converts a natural language prompt and target URL into a concise search query containing core keywords [apps/api/src/lib/extract/build-prompts.ts:1-16]().
- `buildPreRerankPrompt`: Combines schema properties and user prompts into a sentence used by LLMs to evaluate link relevance [apps/api/src/lib/extract/build-prompts.ts:18-31]().
- `buildAnalyzeSchemaPrompt`: Classifies extraction requests into **Single-Answer** or **Multi-Entity** patterns based on answer cardinality and page distribution [apps/api/src/lib/extract/build-prompts.ts:34-55]().

Sources:
- [apps/api/src/lib/extract/build-prompts.ts:1-64]()

---

## Deterministic JSON Extraction & Fire-0 Legacy Extraction

The legacy `performExtraction_F0` and associated modules (`llmExtract-f0.ts`) handle token trimming, schema normalization, and LLM completion generation.

### Schema Normalization
The `normalizeSchema` function ensures JSON schemas conform to strict object constraints by:
1. Recursively normalizing nested `$defs`, `anyOf`, `oneOf`, and `allOf` entries [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:44-70]().
2. Enforcing `additionalProperties: false` and ensuring all object properties are declared in `required` when `type: "object"` [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:72-83]().

### Token Trimming (`trimToTokenLimit_F0`)
To prevent event loop blocking on large inputs, `trimToTokenLimit_F0` implements a multi-stage clipping mechanism:
- **Character Bounding**: Slices inputs exceeding `maxTokens * MAX_CHARS_PER_TOKEN` (where `MAX_CHARS_PER_TOKEN = 5`) before encoding [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:107-118]().
- **Tiktoken Encoding**: Encodes the candidate string using `@dqbd/tiktoken` and truncates token arrays exceeding budget limits [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:120-156]().

Sources:
- [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:35-174]()
- [apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.ts:14-93]()

---

## Operational Access and Change Tracking

Extract and scraping workflows leverage Bigtable-backed tables for job authorization and change tracking.

### Change Tracking Store
The change tracking store (`change-tracking-store.ts`) logs latest scrape job IDs per team, URL, and tag using Bigtable row keys structured as `team_id || sha256(url) || sha256(tag)` [apps/api/src/lib/change-tracking-store.ts:48-60](). On a Bigtable cache miss, it falls back to Postgres via `diffGetLastScrape` [apps/api/src/lib/change-tracking-store.ts:153-158]().

Sources:
- [apps/api/src/lib/change-tracking-store.ts:1-165]()
- [apps/api/src/lib/operational-job-access.ts:1-66]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-server.yml](.github/workflows/test-server.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SELF_HOST.md](SELF_HOST.md)
- [apps/api/.env.example](apps/api/.env.example)
- [apps/api/src/__tests__/nuq-postgres.test.ts](apps/api/src/__tests__/nuq-postgres.test.ts)
- [apps/api/src/__tests__/snips/v2/agent-effort.test.ts](apps/api/src/__tests__/snips/v2/agent-effort.test.ts)
- [apps/api/src/__tests__/snips/v2/agent-hints.test.ts](apps/api/src/__tests__/snips/v2/agent-hints.test.ts)
- [apps/api/src/__tests__/snips/v2/agent-thread.test.ts](apps/api/src/__tests__/snips/v2/agent-thread.test.ts)
- [apps/api/src/controllers/v1/__tests__/activity.test.ts](apps/api/src/controllers/v1/__tests__/activity.test.ts)
- [apps/api/src/controllers/v1/activity.ts](apps/api/src/controllers/v1/activity.ts)
- [apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts](apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-list.test.ts](apps/api/src/controllers/v2/__tests__/agent-list.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-status.test.ts](apps/api/src/controllers/v2/__tests__/agent-status.test.ts)
- [apps/api/src/controllers/v2/agent-cancel.ts](apps/api/src/controllers/v2/agent-cancel.ts)
- [apps/api/src/controllers/v2/agent-list.ts](apps/api/src/controllers/v2/agent-list.ts)
- [apps/api/src/controllers/v2/agent-status.ts](apps/api/src/controllers/v2/agent-status.ts)
- [apps/api/src/controllers/v2/agent-thread.ts](apps/api/src/controllers/v2/agent-thread.ts)
- [apps/api/src/controllers/v2/scrape-alexandria.test.ts](apps/api/src/controllers/v2/scrape-alexandria.test.ts)
- [apps/api/src/lib/agent-hint-rules.test.ts](apps/api/src/lib/agent-hint-rules.test.ts)
- [apps/api/src/lib/agent-hint-signals.test.ts](apps/api/src/lib/agent-hint-signals.test.ts)
- [apps/api/src/lib/agent-hint-signals.ts](apps/api/src/lib/agent-hint-signals.ts)
- [apps/api/src/lib/agent-hints-provider.test.ts](apps/api/src/lib/agent-hints-provider.test.ts)
- [apps/api/src/lib/extract-v3-status.ts](apps/api/src/lib/extract-v3-status.ts)
- [apps/api/src/lib/serp-url.test.ts](apps/api/src/lib/serp-url.test.ts)
- [apps/api/src/lib/serp-url.ts](apps/api/src/lib/serp-url.ts)
- [apps/api/src/middlewares/__tests__/agent-hints.test.ts](apps/api/src/middlewares/__tests__/agent-hints.test.ts)
- [apps/api/src/middlewares/agent-hints.ts](apps/api/src/middlewares/agent-hints.ts)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v2/agent-effort-trace.unit.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v2/agent-effort-trace.unit.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v2/agent-hints.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v2/agent-hints.test.ts)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v2/agent-thread.unit.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v2/agent-thread.unit.test.ts)
- [apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_agent_thread.py](apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_agent_thread.py)
- [apps/python-sdk/tests/test_agent_partial_types.py](apps/python-sdk/tests/test_agent_partial_types.py)
- [docker-compose.yaml](docker-compose.yaml)

</details>



## Purpose and Scope

The Agent System in Firecrawl provides autonomous research, intelligent data extraction, and multi-step web navigation capabilities. It leverages Large Language Models (LLMs) to make decisions about searching, clicking, and extracting data based on natural language prompts through an asynchronous job interface.

The system is comprised of several core subsystems:
1.  **Agent Endpoint & Interleaved Thinking** (`/v2/agent`): Initiates autonomous execution loops where models interleave reasoning, search, and scraping steps.
2.  **Spark Models and Effort Levels**: Specialized model variants (`spark-1-pro`, `spark-1-mini`, `spark-2`) and configurable reasoning effort levels.
3.  **Agent Status, List, and Cancel Controllers**: Management APIs for monitoring progress, pagination via ClickHouse, and job termination.
4.  **Agent Hints Middleware**: Express middleware that evaluates response contexts and provides contextual suggestions (`agent_hints`) for client agents.
5.  **Deep Research & LLMs.txt**: Internal iterative research pipelines and document structure generation.

---

## Agent Endpoint & Interleaved Thinking

The `/v2/agent` endpoint serves as the entry point for autonomous research tasks. It coordinates request validation, threat checks, credit consumption, and dispatches the task to the external agent service (`EXTRACT_V3_BETA_URL`).

### Request Handling Flow
The `agentController` processes incoming payloads, validating schemas via `agentRequestSchema` before interacting with the interop layer.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["agentController(req, res)"] --> B["agentRequestSchema.parse(req.body)"]
        B --> C["checkUrlsAgainstThreatPolicy()"]
        C --> D["agentConsumeFreeRequestIfLeft()"]
        D --> E["fetch(EXTRACT_V3_BETA_URL + '/internal/extracts')"]
    end
    subgraph "Natural Language Space"
        NL1["User Agent Request"] --> A
        NL2["Validate Threat Policy"] --> C
        NL3["Dispatch to Agent Worker"] --> E
    end
```
Sources: [apps/api/src/controllers/v2/agent.ts:23-203]()

### Interleaved Thinking Mechanism
During execution, the agent engine alternates between thought generation, tool invocation (such as searching or scraping), and state evaluation. This interleaved thinking process allows the agent to dynamically adapt its navigation strategy based on intermediate page content or errors.

Sources: [apps/api/src/controllers/v2/agent.ts:160-184]()

---

## Spark Models and Effort Levels

Firecrawl uses specialized model presets referred to as "Spark models" to optimize task routing and execution cost.

### Supported Spark Models
-   `spark-1-pro`: Optimized for complex reasoning, multi-step tasks, and high-accuracy extraction.
-   `spark-1-mini`: A faster, cost-effective preset for lightweight research tasks.
-   `spark-2`: Advanced reasoning engine supporting configurable execution effort.

### SDK Compatibility and Effort Normalization
Older SDK clients (such as python-sdk versions prior to `4.37.1`) validate model literals using Pydantic and do not recognize newer model identifiers like `spark-2`. The `agentStatusController` inspects the client origin and automatically normalizes model identifiers for incompatible legacy clients to prevent validation crashes.

```mermaid
graph TD
    subgraph "Code Entity Space"
        S1["agentStatusController()"] --> S2["getAgentJobAccess()"]
        S2 --> S3["getExtractV3AgentStatus()"]
        S3 --> S4["isIncompatiblePythonSdkOrigin(access.clientOrigin)"]
        S4 -- "Yes" --> S5["Normalize Model to spark-1-pro"]
        S4 -- "No" --> S6["Retain True Model (spark-2)"]
    end
    subgraph "Natural Language Space"
        NL1["Check Job Status"] --> S1
        NL2["Detect Legacy Python SDK"] --> S4
        NL3["Prevent Client Deserialization Crash"] --> S5
    end
```
Sources: [apps/api/src/controllers/v2/agent-status.ts:25-95](), [apps/api/src/controllers/v2/agent-status.ts:59-123]()

---

## Agent Status, List, and Cancel Controllers

Job tracking and lifecycle management are handled through dedicated v2 controllers.

### Status and Metadata Retrieval
`agentStatusController` validates operational job access via `getAgentJobAccess` and fetches current run states from `getExtractV3AgentStatus`. Terminal failures expose partial results, schema validity, and stop reasons, while active runs keep intermediate checkpoints internal.

Sources: [apps/api/src/controllers/v2/agent-status.ts:10-123]()

### Listing and Pagination
`agentListController` retrieves recent agent sessions for a team using ClickHouse queries with keyset pagination (`created_at`, `id`), parsing JSON options safely and handling thread turn counters.

Sources: [apps/api/src/controllers/v2/agent-list.ts:25-176]()

---

## Agent Hints Middleware

The agent system includes response transformation middleware designed to inject helpful metadata and next-step recommendations into HTTP responses when requested.

### Middleware Architecture
-   `agentHintsProviderMiddleware`: Initializes asynchronous hint lookups using `getProviderHints` after authentication resolution [apps/api/src/middlewares/agent-hints.ts:93-123]().
-   `agentHintsMiddleware`: Intercepts `res.json()` on business endpoints, evaluating hint rules (`evaluateAgentHintRules`) against computed signals (`computeAgentHintSignals`) if the `X-Firecrawl-Agent-Hints` header is set to `true` [apps/api/src/middlewares/agent-hints.ts:19-87]().

```mermaid
graph TD
    subgraph "apps/api/src/middlewares/agent-hints.ts"
        Req["HTTP POST Request"] --> Check["agentHintsRequested()"]
        Check -- "true" --> Provider["agentHintsProviderMiddleware()"]
        Provider --> Handler["Route Handler Execution"]
        Handler --> Intercept["res.json() Interceptor"]
        Intercept --> Eval["evaluateAgentHintRules()"]
        Eval --> Merge["mergeAgentHints()"]
        Merge --> Resp["Append agent_hints to Payload"]
    end
```
Sources: [apps/api/src/middlewares/agent-hints.ts:19-123]()

---

## Deep Research and LLMs.txt Integration

### Deep Research Service
The deep research subsystem (`performDeepResearch`) coordinates iterative multi-depth exploration. It delegates query generation and analysis to `ResearchLLMService` and tracks progress using `ResearchStateManager` backed by Redis.

Sources: [apps/api/src/lib/deep-research/deep-research-service.ts:25-164](), [apps/api/src/lib/deep-research/research-manager.ts:24-149]()

### LLMs.txt Generation Workflow
`performGenerateLlmsTxt()` automates website documentation summarization by mapping domains, batching document scraping, generating completions via LLMs, and caching results.

Sources: [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:65-156]()

---

## Data Flow and Persistence

The Agent System utilizes a multi-tier storage model:
-   **Redis**: Stores real-time research states, findings, locks, and activity logs via `ResearchStateManager`.
-   **ClickHouse**: Records audit logs, request telemetry, and agent session history for listing and analytics.
-   **Supabase / PostgreSQL**: Manages operational team metadata, billing records, and cached documentation payloads.

Sources: [apps/api/src/lib/deep-research/deep-research-redis.ts:6-25](), [apps/api/src/controllers/v2/agent-list.ts:161-176]()

---

# Page: Deep Research and LLMs.txt Generation

# Deep Research and LLMs.txt Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/deep-research/unit/deep-research-redis.test.ts](apps/api/src/__tests__/deep-research/unit/deep-research-redis.test.ts)
- [apps/api/src/__tests__/routes/auth-retry-after.routes.test.ts](apps/api/src/__tests__/routes/auth-retry-after.routes.test.ts)
- [apps/api/src/__tests__/snips/v2/keyless.test.ts](apps/api/src/__tests__/snips/v2/keyless.test.ts)
- [apps/api/src/__tests__/snips/v2/research.test.ts](apps/api/src/__tests__/snips/v2/research.test.ts)
- [apps/api/src/controllers/__tests__/auth.test.ts](apps/api/src/controllers/__tests__/auth.test.ts)
- [apps/api/src/controllers/v1/deep-research-status.ts](apps/api/src/controllers/v1/deep-research-status.ts)
- [apps/api/src/controllers/v1/deep-research.ts](apps/api/src/controllers/v1/deep-research.ts)
- [apps/api/src/controllers/v1/generate-llmstxt.ts](apps/api/src/controllers/v1/generate-llmstxt.ts)
- [apps/api/src/controllers/v2/__tests__/research-timeouts.test.ts](apps/api/src/controllers/v2/__tests__/research-timeouts.test.ts)
- [apps/api/src/controllers/v2/research-proxy.ts](apps/api/src/controllers/v2/research-proxy.ts)
- [apps/api/src/lib/__tests__/keyless-usage-log.test.ts](apps/api/src/lib/__tests__/keyless-usage-log.test.ts)
- [apps/api/src/lib/__tests__/spur.test.ts](apps/api/src/lib/__tests__/spur.test.ts)
- [apps/api/src/lib/deep-research/deep-research-redis.ts](apps/api/src/lib/deep-research/deep-research-redis.ts)
- [apps/api/src/lib/deep-research/deep-research-service.ts](apps/api/src/lib/deep-research/deep-research-service.ts)
- [apps/api/src/lib/deep-research/research-manager.ts](apps/api/src/lib/deep-research/research-manager.ts)
- [apps/api/src/lib/extract/fire-0/extraction-service-f0.ts](apps/api/src/lib/extract/fire-0/extraction-service-f0.ts)
- [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts](apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts)
- [apps/api/src/lib/keyless-metrics.ts](apps/api/src/lib/keyless-metrics.ts)
- [apps/api/src/lib/keyless.conversion.test.ts](apps/api/src/lib/keyless.conversion.test.ts)
- [apps/api/src/lib/keyless.signup-prompt.test.ts](apps/api/src/lib/keyless.signup-prompt.test.ts)
- [apps/api/src/lib/keyless.ts](apps/api/src/lib/keyless.ts)
- [apps/api/src/lib/research-upstream.test.ts](apps/api/src/lib/research-upstream.test.ts)
- [apps/api/src/lib/research-upstream.ts](apps/api/src/lib/research-upstream.ts)
- [apps/api/src/lib/spur.ts](apps/api/src/lib/spur.ts)
- [apps/api/src/services/extract-queue.ts](apps/api/src/services/extract-queue.ts)
- [apps/api/src/services/spur-redis.ts](apps/api/src/services/spur-redis.ts)

</details>



This document details the architecture and implementation of Firecrawl's deep research service, research manager, research proxy, keyless research tier, and automated `llms.txt` generation pipelines.

---

## 1. Overview and Architecture

The AI and research subsystem handles complex multi-step web exploration, academic/developer search proxies, unauthenticated keyless rate limiting, and structured markdown documentation generation (`llms.txt`). 

| Subsystem | Primary Purpose | Key Files |
|-----------|-----------------|-----------|
| **Deep Research Service** | Multi-depth autonomous web research and synthesis | [apps/api/src/lib/deep-research/deep-research-service.ts:28-465]() |
| **Research Manager** | State tracking, query generation, and LLM orchestration | [apps/api/src/lib/deep-research/research-manager.ts:24-364]() |
| **Research Proxy** | Proxying developer, government, and paper searches with credit calculation | [apps/api/src/controllers/v2/research-proxy.ts:1-629]() |
| **Keyless Research & Abuse** | IP-based request and credit tracking with Spur integration | [apps/api/src/lib/keyless.ts:1-625](), [apps/api/src/lib/spur.ts:1-277]() |
| **LLMs.txt Generation** | Automated site mapping, scraping, and description generation | [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:68-322]() |

**Sources:** [apps/api/src/lib/deep-research/deep-research-service.ts:28-465](), [apps/api/src/lib/deep-research/research-manager.ts:24-364](), [apps/api/src/controllers/v2/research-proxy.ts:1-629](), [apps/api/src/lib/keyless.ts:1-625](), [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:68-322]()

---

## 2. Deep Research Service and Research Manager

### Deep Research Controller and Lifecycle

Deep research requests are initiated via the v1 endpoint controller, which validates request parameters, performs zero-data retention (ZDR) checks, records job requests, and pushes tasks into the BullMQ deep research queue [apps/api/src/controllers/v1/deep-research.ts:84-144]().

```mermaid
graph TD
    Client["API Client"] -->|POST /v1/deep-research| Controller["deepResearchController"]
    Controller --> Validate["deepResearchRequestSchema.parse"]
    Validate --> ZDRCheck["getScrapeZDR Check"]
    ZDRCheck --> LogReq["logRequest"]
    LogReq --> SaveRedis["saveDeepResearch"]
    SaveRedis --> Queue["getDeepResearchQueue().add"]
    Queue --> Worker["Queue Worker / performDeepResearch"]
```

**Sources:** [apps/api/src/controllers/v1/deep-research.ts:84-144](), [apps/api/src/lib/deep-research/deep-research-service.ts:28-465]()

### Execution Flow and State Management

The core execution happens inside `performDeepResearch`, which coordinates the `ResearchStateManager` and `ResearchLLMService` [apps/api/src/lib/deep-research/deep-research-service.ts:28-50](). 

1. **Depth and Time Limits**: Iterates up to `maxDepth` while tracking elapsed time against `timeLimit` [apps/api/src/lib/deep-research/deep-research-service.ts:54-79]().
2. **Query Generation**: Generates targeted search queries via `ResearchLLMService.generateSearchQueries` based on current findings [apps/api/src/lib/deep-research/research-manager.ts:154-216]().
3. **Parallel Scrapes**: Executes parallel searches and document scrapes via `searchAndScrapeSearchResult` [apps/api/src/lib/deep-research/deep-research-service.ts:134-164]().
4. **Findings & Summaries**: Tracks seen URLs, records findings, and updates state in Redis [apps/api/src/lib/deep-research/research-manager.ts:24-149]().

**Sources:** [apps/api/src/lib/deep-research/deep-research-service.ts:28-208](), [apps/api/src/lib/deep-research/research-manager.ts:24-216]()

---

## 3. Research Proxy and Upstream Routing

The research proxy controller (`apps/api/src/controllers/v2/research-proxy.ts`) exposes specialized search services (developer search, government search, academic papers, and GitHub repositories) [apps/api/src/controllers/v2/research-proxy.ts:62-149]().

- **Validation Zod Schemas**: Uses strict Zod schemas like `developerSearchSchema`, `govSearchSchema`, and `searchPapersSchema` to sanitize query parameters [apps/api/src/controllers/v2/research-proxy.ts:62-149]().
- **Legacy Aliases**: Implements `addLegacySnakeCaseAliases` to ensure backward compatibility for camelCase/snakeCase response properties [apps/api/src/controllers/v2/research-proxy.ts:182-222]().
- **Credit Computation**: Computes credit costs via `creditsFor` based on result counts, index types, and zero data retention rules [apps/api/src/controllers/v2/research-proxy.ts:229-238]().

**Sources:** [apps/api/src/controllers/v2/research-proxy.ts:62-238]()

---

## 4. Keyless Research and Abuse Prevention

Firecrawl supports unauthenticated keyless usage across allowlisted endpoints (including scrape, search, and parse) [apps/api/src/lib/keyless.ts:23-28]().

### Keyless Quota Enforcement

- **Dual Limits**: Gated per IP per day by both a request count (`KEYLESS_REQUESTS_PER_DAY`) and a credit budget (`KEYLESS_CREDITS_PER_DAY`) [apps/api/src/lib/keyless.ts:23-32]().
- **IPv4 Normalization**: Dual-stack IPv4-mapped IPv6 addresses (`::ffff:1.2.3.4`) are normalized via `normalizeKeylessIpv4` to prevent identity splitting [apps/api/src/lib/keyless.ts:68-78]().
- **Spur Integration**: When `SPUR_API_KEY` is configured, client IPs are checked against the Spur Context API to block anonymizing infrastructure (VPNs, TOR tunnels, residential proxies) [apps/api/src/lib/spur.ts:1-89]().

```mermaid
graph TD
    Req["Incoming Request"] --> Normalize["normalizeKeylessIpv4"]
    Normalize --> Eligible{"isKeylessIpEligible?"}
    Eligible -->|No| Reject401["Return 401 Unauthorized"]
    Eligible -->|Yes| SpurCheck["isKeylessIpSuspicious"]
    SpurCheck -->|Suspicious| Reject403["Return 403 Suspicious IP"]
    SpurCheck -->|Clean| Consume["consumeKeylessRequest"]
    Consume -->|Quota Exceeded| Reject429["Return 429 Rate Limit Exceeded"]
    Consume -->|Allowed| Proceed["Proceed to Controller"]
```

**Sources:** [apps/api/src/lib/keyless.ts:23-139](), [apps/api/src/lib/spur.ts:1-100]()

---

## 5. LLMs.txt Generation Service

The automated `llms.txt` generation pipeline generates standardized `llms.txt` and `llms-full.txt` files for any target URL [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:68-162]().

### Generation Workflow

1. **Cache Inspection**: Checks Supabase / Redis cache for existing generations, respecting org-scoped blocklists (`hasOrgScopedBlocklist`) [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:94-106]().
2. **URL Mapping**: Discovers site URLs via `getMapResults` up to `effectiveMaxUrls` [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:142-151]().
3. **Batch Scraping & LLM Description**: Scrapes documents in batches of 10 (`scrapeDocument`) and generates concise page descriptions using `generateCompletions` with `descriptionSchema` [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:163-202]().
4. **Formatting & Caching**: Assembles markdown output, strips page separators for full text, and persists results [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:36-66]().

```mermaid
graph TD
    Start["generateLLMsTextController"] --> Job["Queue Job"]
    Job --> Service["performGenerateLlmsTxt"]
    Service --> Cache{"Cache Enabled & Safe?"}
    Cache -->|Hit| ReturnCache["Return Cached llms.txt"]
    Cache -->|Miss| MapUrls["getMapResults"]
    MapUrls --> BatchLoop["Process Batches (10 URLs)"]
    BatchLoop --> Scrape["scrapeDocument"]
    Scrape --> LLMDesc["generateCompletions (gpt-4o-mini)"]
    LLMDesc --> Assemble["Assemble llms.txt & llms-full.txt"]
    Assemble --> SaveCache["Save to Cache & Redis"]
    SaveCache --> Complete["Return Generated Text"]
```

**Sources:** [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:68-202](), [apps/api/src/controllers/v1/generate-llmstxt.ts:28-85]()

---

## 6. Natural Language to Code Entity Mapping

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Deep Research Execution** | `performDeepResearch` | [apps/api/src/lib/deep-research/deep-research-service.ts:28]() |
| **Research State Management** | `ResearchStateManager` | [apps/api/src/lib/deep-research/research-manager.ts:24]() |
| **Research LLM Queries** | `ResearchLLMService` | [apps/api/src/lib/deep-research/research-manager.ts:151]() |
| **Research Proxy Routes** | `research-proxy.ts` | [apps/api/src/controllers/v2/research-proxy.ts:1]() |
| **Keyless Consumption** | `consumeKeylessRequest` | [apps/api/src/lib/keyless.ts:146]() |
| **Spur Threat Lookup** | `isKeylessIpSuspicious` | [apps/api/src/lib/spur.ts:82]() |
| **LLMs.txt Generation** | `performGenerateLlmsTxt` | [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:68]() |

**Sources:** [apps/api/src/lib/deep-research/deep-research-service.ts:28](), [apps/api/src/lib/deep-research/research-manager.ts:24,151](), [apps/api/src/controllers/v2/research-proxy.ts:1](), [apps/api/src/lib/keyless.ts:146](), [apps/api/src/lib/spur.ts:82](), [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:68]()

---

# Page: Search and Map Services

# Search and Map Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/lib/branding/jev-shadow.test.ts](apps/api/src/__tests__/lib/branding/jev-shadow.test.ts)
- [apps/api/src/__tests__/lib/branding/jev.test.ts](apps/api/src/__tests__/lib/branding/jev.test.ts)
- [apps/api/src/lib/agent-hint-rules.ts](apps/api/src/lib/agent-hint-rules.ts)
- [apps/api/src/lib/agent-hints-provider.ts](apps/api/src/lib/agent-hints-provider.ts)
- [apps/api/src/lib/branding/jev-shadow.ts](apps/api/src/lib/branding/jev-shadow.ts)
- [apps/api/src/lib/branding/jev.ts](apps/api/src/lib/branding/jev.ts)
- [apps/api/src/search/execute.test.ts](apps/api/src/search/execute.test.ts)
- [apps/api/src/search/execute.ts](apps/api/src/search/execute.ts)
- [apps/api/src/search/safe-search.test.ts](apps/api/src/search/safe-search.test.ts)
- [apps/api/src/search/safe-search.ts](apps/api/src/search/safe-search.ts)

</details>



This page provides an architectural overview of Firecrawl's web search integration, URL mapping functionality, and tool/data exchange subsystems. These services allow clients to execute web queries, discover structured URLs across target domains, and interact with external tool marketplaces or data-source routing layers. 

For deep technical specifications, refer to the designated child pages:
- [Search Service](#9.1) — Detailed documentation on search providers, safe search filtering, ranking, highlights, and optional result scraping.
- [Map Service](#9.2) — Deep dive into URL discovery methods, sitemap parsing, filtering, and deduplication logic.
- [Alexandria and Exchange](#9.3) — Documentation on the Alexandria tool marketplace and the Exchange data-source routing and billing system.

---

## Search Service Architecture

The search subsystem processes incoming queries through a multi-stage execution pipeline managed by `executeSearch` [apps/api/src/search/execute.ts:86-90](). It coordinates provider selection across Fire Engine, SearXNG, DuckDuckGo, and Alexandria tools [apps/api/src/search/execute.ts:108-115](), handles category-specific searches (such as developer or government indices) [apps/api/src/search/execute.ts:127-137](), applies threat protection policies [apps/api/src/search/execute.ts:167-201](), and optionally filters adult content using Jev-powered safe search [apps/api/src/search/safe-search.ts:46-51]().

```mermaid
graph TB
    ClientReq["Client Search Request"] --> ExecSearch["executeSearch() in apps/api/src/search/execute.ts"]
    
    subgraph "Provider Routing"
        ExecSearch --> CheckAlexandria["isAlexandriaSource()"]
        ExecSearch --> QueryBuilder["buildSearchQuery() in apps/api/src/lib/search-query-builder.ts"]
        ExecSearch --> IndexCategory["searchDeveloperCategory() / searchGovCategory()"]
        ExecSearch --> WebSERP["search() in apps/api/src/search/v2/index.ts"]
    end

    subgraph "Security and Filtering"
        WebSERP --> ThreatCheck["checkUrlsAgainstThreatPolicy()"]
        ThreatCheck --> SafeSearch["removeExplicitResults() in apps/api/src/search/safe-search.ts"]
    end

    SafeSearch --> FinalResponse["SearchExecuteResult"]
```

For details on search providers, ranking algorithms, and result scraping options, see [Search Service](#9.1).

Sources: [apps/api/src/search/execute.ts:86-201](), [apps/api/src/search/safe-search.ts:46-170]()

---

## Map Service Architecture

The Map service discovers URLs on websites by combining sitemap resolution, search engine results, and queries against the internal index cache [apps/api/src/controllers/v1/map.ts](). Discovered URLs pass through validation utilities to ensure domain and subdomain adherence, followed by deduplication and cosine similarity ranking against user queries.

```mermaid
graph TB
    MapEndpoint["Map Endpoint Handler apps/api/src/controllers/v1/map.ts"] --> Discover["URL Discovery Strategies"]
    
    subgraph "Discovery & Indexing"
        Discover --> Sitemap["tryGetSitemap()"]
        Discover --> FireEngineMap["fireEngineMap()"]
        Discover --> IndexQuery["queryIndexAtSplitLevel()"]
    end

    subgraph "Validation and Ranking"
        Sitemap --> Dedupe["removeDuplicateUrls() in apps/api/src/lib/validateUrl.ts"]
        FireEngineMap --> Dedupe
        IndexQuery --> Dedupe
        Dedupe --> Ranker["performCosineSimilarity() / ranker.ts"]
    end

    Ranker --> MappedUrls["Filtered & Ranked URL List"]
```

For details on sitemap parsing, link filtering rules, and deduplication mechanics, see [Map Service](#9.2).

Sources: [apps/api/src/controllers/v1/map.ts:1-300](), [apps/api/src/lib/validateUrl.ts:1-194]()

---

## Alexandria and Exchange Subsystems

Firecrawl extends traditional search and mapping by integrating dynamic tool marketplaces and data-source routing. The Alexandria subsystem provides a tool retrieval and access marketplace where agents and search requests can discover specialized tools [apps/api/src/search/alexandria.ts](). Concurrently, the Exchange subsystem handles data-source routing, policy enforcement, and credit tracking for external integrations.

For details on tool retrieval terms, marketplace feedback, and data-source billing, see [Alexandria and Exchange](#9.3).

Sources: [apps/api/src/search/alexandria.ts:1-50]()

---

# Page: Search Service

# Search Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/lib/branding/jev-shadow.test.ts](apps/api/src/__tests__/lib/branding/jev-shadow.test.ts)
- [apps/api/src/__tests__/lib/branding/jev.test.ts](apps/api/src/__tests__/lib/branding/jev.test.ts)
- [apps/api/src/__tests__/lib/search-query-builder.test.ts](apps/api/src/__tests__/lib/search-query-builder.test.ts)
- [apps/api/src/__tests__/snips/v2/key-restriction.test.ts](apps/api/src/__tests__/snips/v2/key-restriction.test.ts)
- [apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts](apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts)
- [apps/api/src/lib/agent-hint-rules.ts](apps/api/src/lib/agent-hint-rules.ts)
- [apps/api/src/lib/agent-hints-provider.ts](apps/api/src/lib/agent-hints-provider.ts)
- [apps/api/src/lib/branding/jev-shadow.ts](apps/api/src/lib/branding/jev-shadow.ts)
- [apps/api/src/lib/branding/jev.ts](apps/api/src/lib/branding/jev.ts)
- [apps/api/src/lib/highlight-spans.test.ts](apps/api/src/lib/highlight-spans.test.ts)
- [apps/api/src/lib/highlight-spans.ts](apps/api/src/lib/highlight-spans.ts)
- [apps/api/src/lib/key-restriction.test.ts](apps/api/src/lib/key-restriction.test.ts)
- [apps/api/src/lib/key-restriction.ts](apps/api/src/lib/key-restriction.ts)
- [apps/api/src/lib/ranker.test.ts](apps/api/src/lib/ranker.test.ts)
- [apps/api/src/lib/ranker.ts](apps/api/src/lib/ranker.ts)
- [apps/api/src/lib/request-origin.ts](apps/api/src/lib/request-origin.ts)
- [apps/api/src/lib/retry-utils.ts](apps/api/src/lib/retry-utils.ts)
- [apps/api/src/lib/search-query-builder.ts](apps/api/src/lib/search-query-builder.ts)
- [apps/api/src/search/developer.test.ts](apps/api/src/search/developer.test.ts)
- [apps/api/src/search/developer.ts](apps/api/src/search/developer.ts)
- [apps/api/src/search/execute.test.ts](apps/api/src/search/execute.test.ts)
- [apps/api/src/search/execute.ts](apps/api/src/search/execute.ts)
- [apps/api/src/search/fireEngine.ts](apps/api/src/search/fireEngine.ts)
- [apps/api/src/search/highlight-model.test.ts](apps/api/src/search/highlight-model.test.ts)
- [apps/api/src/search/highlight-model.ts](apps/api/src/search/highlight-model.ts)
- [apps/api/src/search/highlights.test.ts](apps/api/src/search/highlights.test.ts)
- [apps/api/src/search/highlights.ts](apps/api/src/search/highlights.ts)
- [apps/api/src/search/index.ts](apps/api/src/search/index.ts)
- [apps/api/src/search/safe-search.test.ts](apps/api/src/search/safe-search.test.ts)
- [apps/api/src/search/safe-search.ts](apps/api/src/search/safe-search.ts)
- [apps/api/src/search/v2/fireEngine-v2.ts](apps/api/src/search/v2/fireEngine-v2.ts)
- [apps/api/src/search/v2/index.ts](apps/api/src/search/v2/index.ts)

</details>



The Search Service is responsible for executing web searches across multiple providers, processing results, handling safe search and threat protection, generating query highlights, and optionally scraping the content of returned URLs. It serves as the core infrastructure for Firecrawl's search endpoints (`/search` and v2 equivalents), delivering structured data from search engines like Google (via Fire Engine), SearXNG, DuckDuckGo, and specialized domain indices (such as Developer and Gov categories).

## Search Execution Flow

The entry point and orchestrator for search execution is `executeSearch` [apps/api/src/search/execute.ts:86-90](). It coordinates query construction, provider selection, security policies (threat protection), result limit buffering, indexed highlights, and optional content scraping.

### Data Flow Diagram: Search Request Lifecycle

This diagram bridges natural language inputs to code entities during a search request lifecycle.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Search Query"]
    end

    subgraph "Code Entity Space"
        API["Search Controller"] --> EX_SEARCH["executeSearch (apps/api/src/search/execute.ts)"]
        EX_SEARCH --> SQB["buildSearchQuery (apps/api/src/lib/search-query-builder)"]
        EX_SEARCH --> DEV_CAT["searchDeveloperCategory (apps/api/src/search/developer.ts)"]
        
        SQB --> SEARCH_V2["search (apps/api/src/search/v2/index.ts)"]
        
        SEARCH_V2 --> FE_V2["fire_engine_search_v2 (apps/api/src/search/v2/fireEngine-v2.ts)"]
        SEARCH_V2 --> SX_SEARCH["searxng_search (apps/api/src/search/v2/searxng.ts)"]
        SEARCH_V2 --> DDG_SEARCH["ddgSearch (apps/api/src/search/v2/ddgsearch.ts)"]

        FE_V2 -- "HTTP Request" --> FIRE_ENGINE["Fire Engine Beta Service"]
        
        EX_SEARCH --> THREAT["checkUrlsAgainstThreatPolicy (apps/api/src/lib/threat-protection/request)"]
        THREAT --> HIGHLIGHTS["runIndexedSearchHighlights (apps/api/src/search/highlights.ts)"]
        
        HIGHLIGHTS --> SHOULD_SCRAPE{{"shouldScrape?"}}
        
        SHOULD_SCRAPE -- "Yes" --> SCRAPE_RES["scrapeSearchResults (apps/api/src/search/scrape.ts)"]
        SCRAPE_RES --> MERGE["mergeScrapedContent (apps/api/src/search/scrape.ts)"]
        MERGE --> FINAL_RES["Final Response"]
        
        SHOULD_SCRAPE -- "No" --> FINAL_RES
    end
```
**Sources:** [apps/api/src/search/execute.ts:86-182](), [apps/api/src/search/v2/index.ts:8-66](), [apps/api/src/search/v2/fireEngine-v2.ts:36-88](), [apps/api/src/search/highlights.ts:199-216]()

---

## Search Providers and Tiered Fallback

Firecrawl implements a hierarchical provider fallback system configured through environment variables. The system attempts to query the most advanced provider available before falling back to simpler open-source or public alternatives.

| Provider | Configuration Key | Function / Module | Description |
| :--- | :--- | :--- | :--- |
| **Fire Engine** | `FIRE_ENGINE_BETA_URL` | `fire_engine_search_v2` [apps/api/src/search/v2/fireEngine-v2.ts:36-88]() | High-performance enterprise search engine supporting structured types (`web`, `news`, `images`). |
| **SearXNG** | `SEARXNG_ENDPOINT` | `searxng_search` [apps/api/src/search/v2/searxng.ts]() | Privacy-respecting metasearch aggregator. |
| **Developer Category** | `RESEARCH_PROXY_URL` | `searchDeveloperCategory` [apps/api/src/search/developer.ts:12-62]() | Specialized index for code repositories, READMEs, and technical documentation. |
| **Gov Category** | `RESEARCH_PROXY_URL` | `searchGovCategory` [apps/api/src/search/gov.ts]() | Specialized index for government records and policy data. |
| **DuckDuckGo** | None (Default) | `ddgSearch` [apps/api/src/search/v2/ddgsearch.ts]() | Fallback web scraper/search provider when primary APIs are unconfigured or fail. |

### Fire Engine V2 Integration
The `fire_engine_search_v2` function constructs a JSON payload containing query parameters, enterprise flags, domains, and search result types, communicating directly with `${config.FIRE_ENGINE_BETA_URL}/v2/search` [apps/api/src/search/v2/fireEngine-v2.ts:62-79](). It utilizes `executeWithRetry` to handle transient network partitions or gateway rate limits [apps/api/src/search/v2/fireEngine-v2.ts:81-85]().

### Developer and Gov Categories
When categories such as `developer` or `gov` are requested, the service bypasses the general web SERP and queries specialized upstream endpoints using `searchDeveloperCategory` [apps/api/src/search/developer.ts:12-62](). Results are mapped to standard `WebSearchResult` structures [apps/api/src/search/developer.ts:40-57]() and logged via the research ledger [apps/api/controllers/v2/__tests__/search-developer-ledger.test.ts:173-187]().

**Sources:** [apps/api/src/search/v2/index.ts:8-101](), [apps/api/src/search/v2/fireEngine-v2.ts:36-88](), [apps/api/src/search/developer.ts:12-62]()

---

## Safe Search and Threat Protection

Security policies and safe search filters are enforced immediately after provider responses are retrieved and prior to result slicing or content scraping.

1. **Threat Protection Filtering:** URLs across web, news, and image results are evaluated against the team's `ThreatProtectionPolicy` using `checkUrlsAgainstThreatPolicy` [apps/api/src/search/execute.ts:167-181](). Blocked domains or malicious payloads are pruned entirely [apps/api/src/search/execute.ts:188-200]().
2. **Safe Search Flag:** The `safe` option (boolean) is passed to search engines (`fire_engine_search_v2` [apps/api/src/search/v2/fireEngine-v2.ts:72](), `searxng_search`) to filter explicit content.

**Sources:** [apps/api/src/search/execute.ts:166-201](), [apps/api/src/search/v2/fireEngine-v2.ts:72]()

---

## Search Highlights

Firecrawl supports query-relevant search highlights to replace or enhance raw provider snippets with summarized markdown extracted directly from indexed web pages.

### Indexed Highlights Pipeline
Managed via `runIndexedSearchHighlights` [apps/api/src/search/highlights.ts:199-208](), the process follows these steps:
1. **Environment Validation:** Checks if index DB, GCS index bucket, and highlight model service URL are present via `highlightsEnvReady` [apps/api/src/search/highlights.ts:26-30]().
2. **Cache Lookup:** Resolves target URLs to recent successful index objects (within 30 days) via `indexGetRecent5` [apps/api/src/search/highlights.ts:57-101]().
3. **Batch Generation:** Submits lightweight index references and the search query to the Stage 1 model service endpoint `/batch_highlight_indexed` via `generateHighlightsIndexedBatch` [apps/api/src/search/highlight-model.ts:42-66]().
4. **Application:** Replaces standard descriptions/snippets with high-relevance highlights when operating in `apply` mode [apps/api/src/search/highlights.ts:183-186]().

**Sources:** [apps/api/src/search/highlights.ts:1-223](), [apps/api/src/search/highlight-model.ts:1-110]()

---

## Optional Scraping and Result Merging

When search options include `scrapeOptions`, Firecrawl executes an integrated scrape over the resulting URLs.

- **Item Selection:** `getItemsToScrape` determines which search results require scraping based on user limits and configuration.
- **Scrape Execution:** `scrapeSearchResults` executes the scraper pipeline against the target URLs [apps/api/src/search/execute.ts:12-15]().
- **Content Merging:** `mergeScrapedContent` injects scraped markdown, metadata, and extracted data back into the final search response [apps/api/src/search/execute.ts:14]().
- **Credit Computation:** Total billing is calculated as the sum of search queries, threat protection scan fees, and scrape credit consumption [apps/api/src/search/execute.ts:15]().

**Sources:** [apps/api/src/search/execute.ts:11-16]()

---

## Code Entity Architecture

This diagram maps system concepts and execution structures to TypeScript classes and functions in the codebase.

```mermaid
classDiagram
    class SearchOptions {
        +string query
        +number limit
        +string tbs
        +string lang
        +string country
        +boolean safe
        +Array sources
        +ScrapeOptions scrapeOptions
    }

    class SearchContext {
        +string teamId
        +string requestId
        +TeamFlags flags
        +boolean zeroDataRetention
        +ThreatProtectionPolicy threatProtectionPolicy
    }

    class SearchExecuteResult {
        +SearchV2Response response
        +number totalResultsCount
        +number searchCredits
        +number scrapeCredits
        +number totalCredits
    }

    class WebSearchResult {
        +string url
        +string title
        +string description
        +string category
        +number position
    }

    SearchOptions --* executeSearch : "passes options"
    SearchContext --* executeSearch : "passes context"
    executeSearch ..> SearchExecuteResult : "resolves"
    SearchExecuteResult "1" *-- "1" SearchV2Response : contains
    SearchV2Response "1" *-- "many" WebSearchResult : web/news/images
```
**Sources:** [apps/api/src/search/execute.ts:33-84](), [apps/api/src/lib/entities.ts]()

---

# Page: Map Service

# Map Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/.husky/pre-commit](apps/api/.husky/pre-commit)
- [apps/api/native/src/crawler.rs](apps/api/native/src/crawler.rs)
- [apps/api/src/__tests__/snips/mocks/map-sitemap-all-urls.json](apps/api/src/__tests__/snips/mocks/map-sitemap-all-urls.json)
- [apps/api/src/__tests__/snips/mocks/map-sitemap-deeply-nested-only.json](apps/api/src/__tests__/snips/mocks/map-sitemap-deeply-nested-only.json)
- [apps/api/src/__tests__/snips/mocks/map-sitemap-deeply-nested.json](apps/api/src/__tests__/snips/mocks/map-sitemap-deeply-nested.json)
- [apps/api/src/__tests__/snips/v1/map.test.ts](apps/api/src/__tests__/snips/v1/map.test.ts)
- [apps/api/src/__tests__/snips/v2/map.test.ts](apps/api/src/__tests__/snips/v2/map.test.ts)
- [apps/api/src/controllers/v2/__tests__/crawl-prompt-zdr.test.ts](apps/api/src/controllers/v2/__tests__/crawl-prompt-zdr.test.ts)
- [apps/api/src/controllers/v2/crawl-params-preview.ts](apps/api/src/controllers/v2/crawl-params-preview.ts)
- [apps/api/src/lib/__tests__/url-utils.test.ts](apps/api/src/lib/__tests__/url-utils.test.ts)
- [apps/api/src/lib/map-utils.ts](apps/api/src/lib/map-utils.ts)
- [apps/api/src/lib/otel-tracer.ts](apps/api/src/lib/otel-tracer.ts)
- [apps/api/src/lib/url-utils.ts](apps/api/src/lib/url-utils.ts)

</details>



## Purpose and Scope

The Map Service provides URL discovery functionality for websites. Given a target URL, it returns a list of discovered URLs on the same domain using multiple discovery strategies. This service is used to quickly map out a website's structure without performing full scrapes.

For multi-page crawling that scrapes content from discovered URLs, see [7. Web Crawler System](). For single URL scraping, see [4.2. Scrape Endpoints]().

**Sources:** [apps/api/src/controllers/v1/map.ts:83-125](), [apps/api/src/lib/map-utils.ts:82-119]()

## Architecture Overview

The Map Service combines multiple complementary URL discovery strategies to build a comprehensive list of URLs for a target domain:

```mermaid
graph TB
    Client["API Client"]
    MapCtrl["mapController<br/>(apps/api/src/controllers/v2/map.ts)"]
    GetMapResults["getMapResults<br/>(apps/api/src/lib/map-utils.ts)"]
    
    subgraph "Discovery Strategies"
        IndexQuery["queryIndex<br/>(apps/api/src/lib/map-utils.ts)"]
        FireEngine["fireEngineMap<br/>(apps/api/src/search/fireEngine.ts)"]
        Sitemap["WebCrawler.tryGetSitemap<br/>(apps/api/src/scraper/WebScraper/index.ts)"]
    end
    
    subgraph "Processing Pipeline"
        UrlResolution["resolveRedirects<br/>(apps/api/src/lib/validateUrl.ts)"]
        RobotsTxt["WebCrawler.getRobotsTxt<br/>(apps/api/src/scraper/WebScraper/index.ts)"]
        Filter["URL Filtering<br/>isSameDomain, isSameSubdomain"]
        Dedupe["dedupeMapDocumentArray<br/>(apps/api/src/lib/map-utils.ts)"]
        CosineSim["performCosineSimilarityV2<br/>(apps/api/src/lib/map-cosine.ts)"]
    end
    
    subgraph "Storage Systems"
        Redis[("Redis<br/>fireEngineMap:* cache")]
        IndexDB[("Index Service<br/>queryIndexAtSplitLevelWithMeta")]
    end
    
    Client -->|POST /map| MapCtrl
    MapCtrl --> GetMapResults
    
    GetMapResults --> UrlResolution
    UrlResolution --> RobotsTxt
    RobotsTxt --> IndexQuery
    RobotsTxt --> FireEngine
    RobotsTxt --> Sitemap
    
    IndexQuery --> IndexDB
    FireEngine --> Redis
    
    IndexQuery --> Filter
    FireEngine --> Filter
    Sitemap --> Filter
    
    Filter --> Dedupe
    Dedupe --> CosineSim
    CosineSim -->|MapResult| GetMapResults
    GetMapResults -->|MapResponse| MapCtrl
    MapCtrl -->|200 OK| Client
```

**Diagram: Map Service Request Flow**

The service parallelizes index queries, search engine lookups, and sitemap parsing. Safe Mode lockdown and Zero Data Retention (ZDR) flags are resolved early in `getMapResults` to control whether live searches or index-only fallbacks are executed [apps/api/src/lib/map-utils.ts:128-147]().

**Sources:** [apps/api/src/lib/map-utils.ts:82-361](), [apps/api/src/controllers/v2/map.ts:94-140]()

## URL Discovery Strategies

### Index Cache Strategy

The index cache strategy queries the indexing service for previously scraped URLs matching the target domain or URL prefix:

```mermaid
graph LR
    QueryIndex["queryIndex<br/>(apps/api/src/lib/map-utils.ts)"]
    GenSplits["generateURLSplits<br/>(apps/api/src/services/index.ts)"]
    DomainQuery["queryIndexAtDomainSplitLevelWithMeta<br/>(apps/api/src/services/index.ts)"]
    SplitQuery["queryIndexAtSplitLevelWithMeta<br/>(apps/api/src/services/index.ts)"]
    IndexDB[("Index Service")]
    
    QueryIndex --> GenSplits
    GenSplits --> DomainQuery
    GenSplits --> SplitQuery
    
    DomainQuery --> IndexDB
    SplitQuery --> IndexDB
    
    IndexDB -->|MapDocument[]| QueryIndex
```

**Diagram: Index Cache Query Flow**

When `includeSubdomains=true`, the service performs both domain-level and split-level queries in parallel using `queryIndexAtDomainSplitLevelWithMeta` and `queryIndexAtSplitLevelWithMeta` [apps/api/src/lib/map-utils.ts:69-76](). Under Safe Mode lockdown, `getMapResults` relies exclusively on this index cache strategy, avoiding outbound live network operations [apps/api/src/lib/map-utils.ts:128-133]().

**Sources:** [apps/api/src/lib/map-utils.ts:53-80](), [apps/api/src/controllers/v1/map.ts:55-86]()

### Fire Engine Search Strategy

Fire Engine search uses a search engine API to discover URLs through web search queries. Results are limited by `maxFireEngineResults` (default `MAX_FIRE_ENGINE_RESULTS` = 100 in v2) [apps/api/src/lib/map-utils.ts:28-29]().

| Parameter | Query Format |
|-----------|--------------|
| `search` + `allowExternalLinks` | `"${search} ${urlWithoutWww}"` [apps/api/src/lib/map-utils.ts:210-211]() |
| `search` only | `"${search} site:${urlWithoutWww}"` [apps/api/src/lib/map-utils.ts:212-213]() |
| no search | `"site:${url}"` [apps/api/src/lib/map-utils.ts:214-214]() |

Results are cached in Redis using `redisEvictConnection` with keys formatted as `fireEngineMap:${mapUrl}` [apps/api/src/lib/map-utils.ts:221-224]().

**Sources:** [apps/api/src/lib/map-utils.ts:196-254](), [apps/api/src/controllers/v1/map.ts:185-232]()

### Sitemap Strategy

The sitemap strategy fetches and parses `sitemap.xml` files using the `WebCrawler` class. Controlled by the `sitemap` parameter (`"skip"`, `"include"`, or `"only"`), it extracts all nested entries, filters out invalid URLs via `checkAndUpdateURLForMap`, and respects configured limits [apps/api/src/lib/map-utils.ts:175-206]().

**Sources:** [apps/api/src/lib/map-utils.ts:163-194](), [apps/api/src/controllers/v1/map.ts:157-183]()

## Request Processing Pipeline

### URL Resolution and Redirect Handling

Before discovery begins, the Map Service resolves redirects using `resolveRedirects` unless running under Safe Mode lockdown [apps/api/src/lib/map-utils.ts:128-133](). If the resolved URL is on a different domain, the hostname is updated to ensure discovery occurs on the correct target [apps/api/src/lib/map-utils.ts:135-141]().

**Sources:** [apps/api/src/lib/map-utils.ts:122-142]()

### Result Aggregation and Deduplication

Results from all strategies are combined and deduplicated. The `dedupeMapDocumentArray` function processes an array of `MapDocument` objects, maintaining a unique map keyed by URL where an item with a defined `title` takes precedence over an untitled entry [apps/api/src/lib/map-utils.ts:38-52]().

**Sources:** [apps/api/src/lib/map-utils.ts:37-52]()

### Filtering and Validation

Discovered URLs are normalized and validated:
1. **Normalization**: URLs are trimmed and fragments handled via `checkAndUpdateURLForMap` [apps/api/src/lib/map-utils.ts:195-205]().
2. **Domain/Subdomain**: URLs must match the target domain. Subdomains are verified against configuration parameters.
3. **Path Filtering**: If `filterByPath` is enabled, URLs must conform to expected path criteria.

**Sources:** [apps/api/src/lib/map-utils.ts:195-206]()

### Cosine Similarity Ranking

When a `search` parameter is provided alongside discovered text documents, results are ranked using `performCosineSimilarityV2` [apps/api/src/lib/map-cosine.ts](). This computes similarity vectors between the search query and the discovered content.

**Sources:** [apps/api/src/lib/map-utils.ts:25-25](), [apps/api/src/lib/map-cosine.ts:1-24]()

## Data Structures

### MapRequest Schema (v2)

| Field | Type | Description |
|-------|------|-------------|
| `url` | string | Target URL for mapping [apps/api/src/controllers/v2/types.ts:36-85]() |
| `search` | string? | Optional search term for ranking and filtering |
| `limit` | number | Max results limit |
| `sitemap` | enum | Sitemap strategy (`"skip"`, `"include"`, `"only"`) |
| `includeSubdomains` | boolean | Whether to include subdomains |
| `timeout` | number? | Request timeout in milliseconds |

**Sources:** [apps/api/src/controllers/v2/types.ts:36-85](), [apps/api/src/controllers/v2/map.ts:44-44]()

### MapResponse Structure (v2)

```typescript
{
  success: true;
  id: string; // Job ID
  links: MapDocument[];
  warning?: string; // Included if results <= 1 and URL is not a base domain
}
```

**Sources:** [apps/api/src/controllers/v2/map.ts:27-140]()

## Integration with Prompt-Based Crawling

The Map Service is utilized by `crawlParamsPreviewController` to gather website structure context for natural language crawl configuration.

1. **Website Structure Discovery**: `buildPromptWithWebsiteStructure` invokes `getMapResults` with a capped limit to inspect site architecture [apps/api/src/controllers/v2/crawl-params-preview.ts:82-96]().
2. **LLM Generation**: Discovered URLs are injected into the prompt context for `generateCrawlerOptionsFromPrompt` to synthesize crawler parameters [apps/api/src/controllers/v2/crawl-params-preview.ts:98-106]().

**Sources:** [apps/api/src/controllers/v2/crawl-params-preview.ts:1-136]()

---

# Page: Alexandria and Exchange

# Alexandria and Exchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts](apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts)
- [apps/api/src/__tests__/snips/v2/alexandria-feedback.test.ts](apps/api/src/__tests__/snips/v2/alexandria-feedback.test.ts)
- [apps/api/src/__tests__/snips/v2/batch-scrape-exchange.test.ts](apps/api/src/__tests__/snips/v2/batch-scrape-exchange.test.ts)
- [apps/api/src/__tests__/snips/v2/exchange-routing.test.ts](apps/api/src/__tests__/snips/v2/exchange-routing.test.ts)
- [apps/api/src/controllers/v2/feedback/alexandria-schema.ts](apps/api/src/controllers/v2/feedback/alexandria-schema.ts)
- [apps/api/src/controllers/v2/feedback/alexandria.integration.test.ts](apps/api/src/controllers/v2/feedback/alexandria.integration.test.ts)
- [apps/api/src/controllers/v2/feedback/alexandria.test.ts](apps/api/src/controllers/v2/feedback/alexandria.test.ts)
- [apps/api/src/controllers/v2/feedback/alexandria.ts](apps/api/src/controllers/v2/feedback/alexandria.ts)
- [apps/api/src/controllers/v2/feedback/controller.ts](apps/api/src/controllers/v2/feedback/controller.ts)
- [apps/api/src/controllers/v2/feedback/feedback-window.test.ts](apps/api/src/controllers/v2/feedback/feedback-window.test.ts)
- [apps/api/src/controllers/v2/scrape-alexandria.ts](apps/api/src/controllers/v2/scrape-alexandria.ts)
- [apps/api/src/lib/alexandria-activity.test.ts](apps/api/src/lib/alexandria-activity.test.ts)
- [apps/api/src/lib/alexandria-activity.ts](apps/api/src/lib/alexandria-activity.ts)
- [apps/api/src/lib/exchange-request.ts](apps/api/src/lib/exchange-request.ts)
- [apps/api/src/lib/exchange.test.ts](apps/api/src/lib/exchange.test.ts)
- [apps/api/src/lib/exchange.ts](apps/api/src/lib/exchange.ts)
- [apps/api/src/lib/scrape-billing.test.ts](apps/api/src/lib/scrape-billing.test.ts)
- [apps/api/src/lib/scrape-billing.ts](apps/api/src/lib/scrape-billing.ts)
- [apps/api/src/routes/exchange.ts](apps/api/src/routes/exchange.ts)
- [apps/api/src/scraper/scrapeURL/engines/exchange.ts](apps/api/src/scraper/scrapeURL/engines/exchange.ts)
- [apps/api/src/services/alexandria/README.md](apps/api/src/services/alexandria/README.md)
- [apps/api/src/services/alexandria/access.test.ts](apps/api/src/services/alexandria/access.test.ts)
- [apps/api/src/services/alexandria/access.ts](apps/api/src/services/alexandria/access.ts)
- [apps/api/src/services/alexandria/client.ts](apps/api/src/services/alexandria/client.ts)
- [apps/api/src/services/alexandria/retrieve.test.ts](apps/api/src/services/alexandria/retrieve.test.ts)
- [apps/api/src/services/alexandria/retrieve.ts](apps/api/src/services/alexandria/retrieve.ts)
- [apps/api/src/services/alexandria/terms.test.ts](apps/api/src/services/alexandria/terms.test.ts)
- [apps/api/src/services/alexandria/terms.ts](apps/api/src/services/alexandria/terms.ts)
- [apps/api/src/services/rate-limiter.test.ts](apps/api/src/services/rate-limiter.test.ts)

</details>



This wiki page documents the architecture, implementation, and data flows of the **Alexandria** tool marketplace (covering retrieval, access control, provider terms, and feedback loops) and the **Exchange** data-source routing and billing system within the Firecrawl codebase. Alexandria serves as an extensible provider marketplace for specialized web capabilities and tools, while Exchange handles intelligent domain-to-provider routing, dynamic credit pricing, and usage synchronization.

Sources: `apps/api/src/routes/exchange.ts:1-207]`, `apps/api/src/lib/exchange.ts:1-100]`, `apps/api/src/services/alexandria/retrieve.ts:1-93]()`

---

## 1. Alexandria Tool Marketplace and Retrieval Pipeline

The Alexandria tool marketplace enables execution of specialized provider capabilities and third-party tools through unified REST endpoints [apps/api/src/controllers/v2/scrape-alexandria.ts:48-66](). The API entry point is managed by `providerScrapeController`, which parses incoming requests against `providerScrapeSchema`, verifies agent interop signatures or team authentication status, and delegates execution to the retrieval engine [apps/api/src/controllers/v2/scrape-alexandria.ts:48-139]().

### Request Orchestration and Idempotency
Provider calls are coordinated by `retrieveProviders` [apps/api/src/services/alexandria/retrieve.ts:79-93](). To prevent double execution and handle network partitions safely, `retrieveProviders` implements an atomic Redis-backed locking mechanism with a deterministic hashing fingerprint:

1. **Request ID Validation**: Ensures `x-request-id` matches `REQUEST_ID_PATTERN` (`/^[A-Za-z0-9._:-]{1,128}$/`) [apps/api/src/services/alexandria/retrieve.ts:23-105]().
2. **Payload Canonicalization**: Computes a SHA-256 fingerprint of the request payload to prevent payload substitution attacks under a reused request ID [apps/api/src/services/alexandria/retrieve.ts:47-60]() [apps/api/src/services/alexandria/retrieve.test.ts:143-153]().
3. **Execution Locking**: Claims a Redis key (`alexandria:retrieve:<hash>`) with an `NX` condition, retaining execution states (`executing` or `done`) for a 7-day retention window (`RETENTION_SECONDS`) [apps/api/src/services/alexandria/retrieve.ts:31-40](), [apps/api/src/services/alexandria/retrieve.ts:158-185]().
4. **Credit Reservation & Settlement**: Interfaces with the Autumn billing service to lock credits prior to calling upstream providers, finalizing or refunding based on the actual execution outcome [apps/api/src/services/alexandria/retrieve.test.ts:91-141]().

```mermaid
title "Alexandria Retrieval and Execution Data Flow"
graph TD
    A["providerScrapeController"] -->|"Invokes"| B["retrieveProviders"]
    B -->|"Validates payload & fingerprint"| C["canonical / hash"]
    C -->|"Claims atomic Redis lock"| D["redisRateLimitClient"]
    D -->|"Acquires quote"| E["autumnService.lockCredits"]
    E -->|"Sends upstream request"| F["exchangeRequest"]
    F -->|"Settles actual cost"| G["autumnService.finalizeCreditsLock"]
    G -->|"Persists audit logs"| H["logProviderScrape"]
```

Sources: `apps/api/src/controllers/v2/scrape-alexandria.ts:48-139]`, `apps/api/src/services/alexandria/retrieve.ts:79-195]`, `apps/api/src/services/alexandria/retrieve.test.ts:91-141]()`

---

## 2. Exchange Data-Source Routing and Billing System

The Exchange system intercepts standard scrape operations, mapping specific target domains and path prefixes to specialized upstream data providers [apps/api/src/lib/exchange.ts:63-71](). 

### Catalog Discovery and Provider Normalization
Exchange periodically fetches provider catalogs from the upstream exchange service via `fetchExchangeProviders()` [apps/api/src/lib/exchange.ts:179-204](). The catalog payload is validated against `exchangeProvidersSchema`, ensuring credit costs are non-negative integers and domain rules are well-formed [apps/api/src/lib/exchange.ts:95-132](). 

Each registered provider defines `urlRoutes` specifying matching host sets and path prefixes:
* Hosts are normalized via `normalizeHost()` (lowercased, trimmed, trailing dots removed) [apps/api/src/lib/exchange.ts:142-144]().
* Path prefixes are normalized via `normalizePathPrefix()` to guarantee leading slashes [apps/api/src/lib/exchange.ts:146-153]().

### Billing Integration
When an Exchange data source fulfills a request, `calculateCreditsToBeBilled()` assesses the base credit cost reported by the provider (`getExchangeSuccessCredits`), stacking any additional format surcharges (such as JSON extraction, lockdown, or PII redaction) on top [apps/api/src/lib/scrape-billing.ts:156-176]().

```mermaid
title "Exchange Routing and Scrape Billing Pipeline"
graph TD
    A["RouteInput (url, flags)"] -->|"Queries cached catalog"| B["getExchangeProviders"]
    B -->|"Matches domains & pathPrefixes"| C["DocumentProvider (Exchange)"]
    C -->|"Executes provider fetch"| D["document (metadata)"]
    D -->|"Calculates total bill"| E["calculateCreditsToBeBilled"]
    E -->|"Applies provider cost"| F["getExchangeSuccessCredits"]
    E -->|"Applies format surcharges"| G["hasFormatOfType (json, lockdown)"]
    F --> H["Final Credit Deduction"]
    G --> H
```

Sources: `apps/api/src/lib/exchange.ts:63-233]`, `apps/api/src/lib/scrape-billing.ts:156-176]()`

---

## 3. Proxy Routing and Rate-Limiting Modes

The Express router in `apps/api/src/routes/exchange.ts` provides discovery endpoints, skill resolution, and upstream request proxying [apps/api/src/routes/exchange.ts:161-207]().

### Proxy Dispatcher and Timeouts
The `exchangeProxy` higher-order function configures customized `undici.Agent` dispatchers with distinct timeouts tailored to specific downstream operations [apps/api/src/routes/exchange.ts:28-34], [apps/api/src/routes/exchange.ts:45-55]():
* **Discovery Calls**: `DISCOVER_TIMEOUT_MS` (10,000 ms) [apps/api/src/routes/exchange.ts:17]().
* **Retrieval Operations**: `RETRIEVE_TIMEOUT_MS` (50,000 ms) [apps/api/src/routes/exchange.ts:18]().
* **Ingestion Tasks**: `INGEST_TIMEOUT_MS` (50,000 ms) [apps/api/src/routes/exchange.ts:23]().

Requests are protected by `authMiddleware` enforcing specific `RateLimiterMode` configurations (e.g., `RateLimiterMode.ExchangeDiscover` or `RateLimiterMode.Labs`) and checking team authorization flags such as `acuc.flags.exchangeRetrieve` [apps/api/src/routes/exchange.ts:69-75], [apps/api/src/routes/exchange.ts:166-177]().

Sources: `apps/api/src/routes/exchange.ts:1-128]`, `apps/api/src/routes/exchange.ts:161-207]()`

---

## 4. Feedback, Window Validation, and Refund Mechanisms

Clients can submit session feedback for Alexandria tools and searches via the `/v2/feedback` endpoint [apps/api/src/controllers/v2/feedback/alexandria.ts:23-26](). 

### Feedback Validation and Window Checks
1. **Database Authentication Check**: Rejects feedback with status `503` if database authentication is disabled (`config.USE_DB_AUTHENTICATION`) [apps/api/src/controllers/v2/feedback/alexandria.ts:27-33]().
2. **Zero Data Retention (ZDR) Bypass**: If ZDR flags are forced on the team, feedback is acknowledged with zero refunds without persisting identifiable audit logs [apps/api/src/controllers/v2/feedback/alexandria.ts:50-68]().
3. **Activity Window Enforcement**: `hasRecentAlexandriaActivity(teamId)` verifies whether the team executed an Alexandria tool or discovery call within the allowed window (`ALEXANDRIA_FEEDBACK_WINDOW_SEC`), returning a `409 FEEDBACK_WINDOW_EXPIRED` error if expired [apps/api/src/controllers/v2/feedback/alexandria.ts:70-86]().

### Transactional Persistence and Refunds
Valid feedback submissions open a PostgreSQL transaction (`db.transaction`) inserting records into `alexandria_feedback`, `alexandria_feedback_providers`, and `alexandria_feedback_capabilities` tables [apps/api/src/controllers/v2/feedback/alexandria.ts:110-135](). Following successful persistence, `refundAlexandriaFeedback` calculates and issues credit refunds up to the daily cap [apps/api/src/controllers/v2/feedback/alexandria.ts:151-161]().

Sources: `apps/api/src/controllers/v2/feedback/alexandria.ts:1-163]()`

---

# Page: Browser Session System

# Browser Session System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/requests/v2/browser.requests.http](apps/api/requests/v2/browser.requests.http)
- [apps/api/src/__tests__/snips/v2/browser-profiles.test.ts](apps/api/src/__tests__/snips/v2/browser-profiles.test.ts)
- [apps/api/src/__tests__/snips/v2/browser-replay.test.ts](apps/api/src/__tests__/snips/v2/browser-replay.test.ts)
- [apps/api/src/controllers/v2/browser.ts](apps/api/src/controllers/v2/browser.ts)
- [apps/api/src/controllers/v2/scrape-browser.ts](apps/api/src/controllers/v2/scrape-browser.ts)
- [apps/api/src/db/schema/public.ts](apps/api/src/db/schema/public.ts)
- [apps/api/src/lib/browser-profiles.test.ts](apps/api/src/lib/browser-profiles.test.ts)
- [apps/api/src/lib/browser-profiles.ts](apps/api/src/lib/browser-profiles.ts)
- [apps/api/src/lib/browser-sessions.ts](apps/api/src/lib/browser-sessions.ts)

</details>



The Browser Session System provides remote browser instances controlled via API, enabling code execution in isolated browser environments with support for Node.js/Playwright, Python, and Bash execution modes [apps/api/src/controllers/v2/browser.ts:41-86](). It is designed for AI agents and developers requiring programmatic browser access, persistent profiles, live view streaming, and comprehensive session management [apps/api/src/controllers/v2/browser.ts:41-73]().

For related web scraping features, see [Web Scraping Engine](#6). For AI-powered extraction, see [Extract and Agent Endpoints](#4.5).

---

## System Architecture

The Browser Session System acts as an intermediary between client applications and an external Browser Service (via Hangar). The Firecrawl API controller handles request validation, session tracking in PostgreSQL (`browser_sessions`), activity logging, and credit settlement [apps/api/src/controllers/v2/browser.ts:41-211](), [apps/api/src/lib/browser-sessions.ts:12-33]().

### Component Architecture Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        Client["API Client / SDK"]
        API["Browser API Controller"]
        Service["External Hangar Browser Service"]
        DB["PostgreSQL Database"]
    end

    subgraph "Code Entity Space"
        ClientReq["POST /v2/browser<br/>POST /v2/browser/:id/execute"]
        Controller["browserCreateController()<br/>browserExecuteController()<br/>apps/api/src/controllers/v2/browser.ts"]
        Hangar["executeHangarBrowser()<br/>createBrowserSession()<br/>apps/api/src/lib/hangar.ts"]
        Schema["browser_sessions<br/>browser_session_activities<br/>apps/api/src/db/schema/public.ts"]
    end

    Client --> ClientReq
    API --> Controller
    Service --> Hangar
    DB --> Schema

    ClientReq --> Controller
    Controller --> Hangar
    Controller --> Schema

    style Client fill:#none
    style API fill:#none
    style Service fill:#none
    style DB fill:#none
    style ClientReq fill:#none
    style Controller fill:#none
    style Hangar fill:#none
    style Schema fill:#none
```

**Sources**: [apps/api/src/controllers/v2/browser.ts:41-211](), [apps/api/src/lib/browser-sessions.ts:12-33](), [apps/api/src/db/schema/public.ts:102-140]()

---

## Session Lifecycle

Remote sessions follow a governed lifecycle spanning creation, activity-based TTL tracking, billing, and ultimate destruction [apps/api/src/controllers/v2/browser.ts:41-73](), [apps/api/src/lib/browser-sessions.ts:35-126](). Sessions support parameters like `ttl`, `activityTtl`, zero-data retention (`zeroDataRetention`), and persistent profiles (`profile`) [apps/api/src/controllers/v2/browser.ts:41-54]().

For detailed documentation on session creation, TTL management, activity tracking, billing, and destruction, see [Session Lifecycle](#10.1).

### Lifecycle and State Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        Creation["Session Creation"]
        Activity["Active Execution"]
        Destruction["Session Destruction"]
    end

    subgraph "Code Entity Space"
        CreateFn["createBrowserSession()<br/>apps/api/src/lib/browser-lifecycle.ts"]
        UpdateFn["updateBrowserSessionActivity()<br/>apps/api/src/lib/browser-sessions.ts"]
        StopFn["stopBrowserSession()<br/>settleBrowserSessionOnce()<br/>apps/api/src/lib/browser-sessions.ts"]
    end

    Creation --> CreateFn
    Activity --> UpdateFn
    Destruction --> StopFn

    style Creation fill:#none
    style Activity fill:#none
    style Destruction fill:#none
    style CreateFn fill:#none
    style UpdateFn fill:#none
    style StopFn fill:#none
```

**Sources**: [apps/api/src/controllers/v2/browser.ts:136-140](), [apps/api/src/controllers/v2/browser.ts:189](), [apps/api/src/lib/browser-sessions.ts:71-107]()

---

## Code Execution Modes

The system supports executing arbitrary snippets against active browser instances across multiple programming runtimes (`node`, `python`, `bash`) with configurable timeouts [apps/api/src/controllers/v2/browser.ts:75-86](). It also supports scraping interaction flows via `/v2/scrape/:jobId/interact` which integrates browser agents and replay scripts [apps/api/src/controllers/v2/scrape-browser.ts:61-123]().

For detailed explanations of Node.js/Playwright, Python, and Bash execution modes with complete examples, see [Code Execution Modes](#10.2).

**Sources**: [apps/api/src/controllers/v2/browser.ts:75-86](), [apps/api/src/controllers/v2/scrape-browser.ts:61-123]()

---

## Browser Service Integration

Firecrawl integrates with external browser infrastructure to manage headless instances, CDP WebSocket streams, live view paths, persistent profile storage, and webhook notifications [apps/api/src/controllers/v2/browser.ts:115-211](), [apps/api/src/lib/browser-sessions.ts:12-33](). Concurrency locks and profile name validations ensure safe multi-tenant access [apps/api/src/lib/browser-profiles.ts:4-14]().

For full details on the external Browser Service API, authentication headers, webhooks, profile locking, and scrape-browser interop, see [Browser Service Integration](#10.3).

**Sources**: [apps/api/src/controllers/v2/browser.ts:115-211](), [apps/api/src/lib/browser-profiles.ts:4-14](), [apps/api/src/lib/browser-sessions.ts:12-33]()

---

# Page: Session Lifecycle

# Session Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/requests/v2/browser.requests.http](apps/api/requests/v2/browser.requests.http)
- [apps/api/src/__tests__/snips/v2/browser-profiles.test.ts](apps/api/src/__tests__/snips/v2/browser-profiles.test.ts)
- [apps/api/src/__tests__/snips/v2/browser-replay.test.ts](apps/api/src/__tests__/snips/v2/browser-replay.test.ts)
- [apps/api/src/controllers/v2/__tests__/browser-billing.test.ts](apps/api/src/controllers/v2/__tests__/browser-billing.test.ts)
- [apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts](apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts)
- [apps/api/src/controllers/v2/browser.ts](apps/api/src/controllers/v2/browser.ts)
- [apps/api/src/controllers/v2/scrape-browser.ts](apps/api/src/controllers/v2/scrape-browser.ts)
- [apps/api/src/db/schema/public.ts](apps/api/src/db/schema/public.ts)
- [apps/api/src/lib/browser-billing.ts](apps/api/src/lib/browser-billing.ts)
- [apps/api/src/lib/browser-lifecycle.ts](apps/api/src/lib/browser-lifecycle.ts)
- [apps/api/src/lib/browser-options.test.ts](apps/api/src/lib/browser-options.test.ts)
- [apps/api/src/lib/browser-options.ts](apps/api/src/lib/browser-options.ts)
- [apps/api/src/lib/browser-profiles.test.ts](apps/api/src/lib/browser-profiles.test.ts)
- [apps/api/src/lib/browser-profiles.ts](apps/api/src/lib/browser-profiles.ts)
- [apps/api/src/lib/browser-sessions.ts](apps/api/src/lib/browser-sessions.ts)
- [apps/api/src/lib/hangar.ts](apps/api/src/lib/hangar.ts)
- [apps/api/src/lib/job-state-store.ts](apps/api/src/lib/job-state-store.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/browser.ts](apps/js-sdk/firecrawl/src/v2/methods/browser.ts)
- [apps/python-sdk/firecrawl/v2/methods/aio/browser.py](apps/python-sdk/firecrawl/v2/methods/aio/browser.py)
- [apps/python-sdk/firecrawl/v2/methods/browser.py](apps/python-sdk/firecrawl/v2/methods/browser.py)

</details>



This document describes the complete lifecycle of remote browser sessions in Firecrawl, spanning session creation, time-to-live (TTL) management, activity tracking, zero-data-retention (ZDR) validation, credit billing, and final destruction. Browser sessions power interactive web manipulation, scrape-linked interactions, and code execution environments.

For details on running code within these sessions, see [Code Execution Modes](#10.2). For integration details with external containerized workers, see [Browser Service Integration](#10.3).

---

## 1. Overview and Session States

Browser sessions are tracked persistently in the PostgreSQL database using the `browser_sessions` table schema defined in `apps/api/src/db/schema/public.ts` [apps/api/src/db/schema/public.ts:117-140](). A session progresses through a defined state machine managed by lifecycle functions in `apps/api/src/lib/browser-lifecycle.ts` and `apps/api/src/lib/browser-sessions.ts`.

| State | Description | Terminal |
|-------|-------------|----------|
| `active` | Session is provisioned, running on Hangar, and accepting execution or CDP requests. | No |
| `destroyed` | Session has been terminated, resource slots released, and final credit billing completed. | Yes |
| `error` | Session creation or initialization encountered an unrecoverable failure. | Yes |

### State Transition Diagram (Code Entity Bridge)

```mermaid
stateDiagram-v2
    [*] --> active: "browserCreateController"
    active --> active: "browserExecuteController"
    active --> destroyed: "browserDeleteController"
    active --> destroyed: "settleBrowserSession"
    destroyed --> [*]

    note right of active
        - Stored in schema.browser_sessions
        - Tracked via "updateBrowserSessionActivity"
        - Slot reserved via "reserveExternalSlot"
    end note

    note right of destroyed
        - Billed via "settleBrowserSessionOnce"
        - Closed via "completeBrowserSessionSettlement"
        - Profile saved via "upsertBrowserProfile"
    end note
```

**Sources:** [apps/api/src/controllers/v2/browser.ts:115-150](), [apps/api/src/controllers/v2/browser.ts:170-211](), [apps/api/src/lib/browser-sessions.ts:71-126](), [apps/api/src/db/schema/public.ts:117-140]()

---

## 2. Session Creation and Validation Flow

When a client invokes `POST /v2/browser`, the `browserCreateController` processes request validation via `browserCreateRequestSchema` before delegating to `createBrowserSession` [apps/api/src/controllers/v2/browser.ts:41-73](), [apps/api/src/lib/browser-lifecycle.ts:119-144]().

### Creation Sequence (Code Entity Bridge)

```mermaid
sequenceDiagram
    participant Client
    participant API as "browserCreateController"
    participant Autumn as "autumnService"
    participant Router as "reserveExternalSlot"
    participant Hangar as "createHangarBrowser"
    participant DB as "insertBrowserSession"

    Client->>API: POST /v2/browser (ttl, activityTtl, profile)
    API->>API: getBrowserZDR(req) & validation
    API->>Autumn: checkCredits({teamId, value})
    Autumn-->>API: credit validation result
    API->>Router: reserveExternalSlot(teamId, id, ttl)
    Router-->>API: slot acquired
    API->>Hangar: createHangarBrowser(options)
    Hangar-->>API: HangarBrowser instance (browser_id, cdp_url)
    API->>DB: insertBrowserSession(sessionRow)
    DB-->>API: persisted row
    API-->>Client: 200 OK {success, id, cdpUrl, liveViewUrl}
```

**Sources:** [apps/api/src/controllers/v2/browser.ts:115-150](), [apps/api/src/lib/browser-lifecycle.ts:119-213](), [apps/api/src/lib/browser-sessions.ts:128-137]()

### Key Validation & Configuration Parameters
- **`ttl`**: Total session time-to-live in seconds (constrained between 30 and 3600 seconds, default 600) [apps/api/src/controllers/v2/browser.ts:42]()
- **`activityTtl`**: Inactivity timeout in seconds (constrained between 10 and 3600 seconds, default 300) [apps/api/src/controllers/v2/browser.ts:43]()
- **`profile`**: Optional persistent browser profile config, validated via `browserProfileNameSchema` (1-128 UTF-8 bytes) [apps/api/src/lib/browser-profiles.ts:4-10]()
- **`zeroDataRetention`**: Enforces strict ephemeral execution when active; incompatible with session recordings or persistent profiles [apps/api/src/lib/browser-lifecycle.ts:133-140]()

**Sources:** [apps/api/src/controllers/v2/browser.ts:41-73](), [apps/api/src/lib/browser-profiles.ts:4-10](), [apps/api/src/lib/browser-lifecycle.ts:133-140]()

---

## 3. Activity Tracking and Execution

Active sessions receive code execution payloads via `POST /v2/browser/:sessionId/execute`, handled by `browserExecuteController` [apps/api/src/controllers/v2/browser.ts:170-211](). 

### Activity Updating
1. The session is resolved and checked for ownership and expiration via `resolveBrowserSession` [apps/api/src/controllers/v2/browser.ts:152-168]().
2. Every execute operation triggers `updateBrowserSessionActivity(session.id)` asynchronously to push back inactivity timeouts [apps/api/src/controllers/v2/browser.ts:189]().
3. Code execution is forwarded to the backend browser worker through `executeHangarBrowser(session.browser_id, body)` [apps/api/src/controllers/v2/browser.ts:190]().
4. Telemetry and activity events are queued via `enqueueBrowserSessionActivity` [apps/api/src/controllers/v2/browser.ts:191-199]().

**Sources:** [apps/api/src/controllers/v2/browser.ts:152-211](), [apps/api/src/lib/browser-sessions.ts:139-148]()

---

## 4. Billing, Settlement, and Destruction

When a session expires, is explicitly deleted via `DELETE /v2/browser/:sessionId`, or is cleaned up via webhook notification, the settlement subsystem ensures exact-once billing and resource release.

### Settlement Mechanism
- **`settleBrowserSessionOnce`**: Acquires a row lock using PostgreSQL `FOR UPDATE` clauses (`withLockedBrowserSession`) to compute and commit `credits_used` atomically [apps/api/src/lib/browser-sessions.ts:71-107]().
- **`completeBrowserSessionSettlement`**: Transitions the session row state to `destroyed` and populates `deleted_at` only after successful credit deduction and slot release [apps/api/src/lib/browser-sessions.ts:110-126]().

**Sources:** [apps/api/src/lib/browser-sessions.ts:71-126](), [apps/api/src/lib/browser-lifecycle.ts:19-24]()

---

## 5. Scrape-Linked Sessions

Sessions can also be instantiated during scrape jobs via `/v2/scrape/:jobId/interact` endpoints managed by `scrapeInteractController` [apps/api/src/controllers/v2/scrape-browser.ts:110-141](). 

These sessions inspect stored scrape context (`readScrapeJobState`) or NUQ job queues (`scrapeQueue`) to replay prior actions and attach a browser session context directly to a scraping run [apps/api/src/controllers/v2/scrape-browser.ts:182-189]().

**Sources:** [apps/api/src/controllers/v2/scrape-browser.ts:110-190](), [apps/api/src/lib/browser-sessions.ts:150-162]()

---

# Page: Code Execution Modes

# Code Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/requests/v2/browser.requests.http](apps/api/requests/v2/browser.requests.http)
- [apps/api/src/__tests__/snips/v2/browser-profiles.test.ts](apps/api/src/__tests__/snips/v2/browser-profiles.test.ts)
- [apps/api/src/__tests__/snips/v2/browser-replay.test.ts](apps/api/src/__tests__/snips/v2/browser-replay.test.ts)
- [apps/api/src/controllers/v2/browser.ts](apps/api/src/controllers/v2/browser.ts)
- [apps/api/src/controllers/v2/scrape-browser.ts](apps/api/src/controllers/v2/scrape-browser.ts)
- [apps/api/src/db/schema/public.ts](apps/api/src/db/schema/public.ts)
- [apps/api/src/lib/browser-profiles.test.ts](apps/api/src/lib/browser-profiles.test.ts)
- [apps/api/src/lib/browser-profiles.ts](apps/api/src/lib/browser-profiles.ts)
- [apps/api/src/lib/browser-sessions.ts](apps/api/src/lib/browser-sessions.ts)

</details>



## Purpose and Scope

This document details the code execution modes supported by Firecrawl's Browser Session System: Node.js/Playwright, Python, and Bash. It covers request validation schemas, language-specific execution runtimes, asynchronous activity telemetry, zero data retention (ZDR) handling, and backend integration with the Hangar browser fleet. For information regarding browser session creation, TTL management, and lifecycle cleanup, see [Session Lifecycle](#10.1). For details on the external Browser Service API, authentication, and interop patterns, see [Browser Service Integration](#10.3).

Sources: [apps/api/src/controllers/v2/browser.ts:1-215](), [apps/api/src/controllers/v2/scrape-browser.ts:61-110]()

---

## Execution Request Schema and Validation

Code execution requests are submitted to the `/v2/browser/:sessionId/execute` endpoint or via interactive scrape contexts (`/v2/scrape/:jobId/interact`). Incoming payloads are validated against the `browserExecuteRequestSchema` using Zod [apps/api/src/controllers/v2/browser.ts:75-86](), [apps/api/src/controllers/v2/scrape-browser.ts:61-83]().

| Field | Type | Required | Default | Constraints | Description |
|-------|------|----------|---------|-------------|-------------|
| `code` | string | Yes* | - | 1–100,000 UTF-8 bytes | Source code to execute in the active browser session |
| `prompt` | string | Yes* | - | 1–10,000 chars | Natural language prompt for browser agent (interact endpoint only) |
| `language` | enum | No | `"node"` | `"python"`, `"node"`, `"bash"` | Target execution environment / language runtime |
| `timeout` | number | No | 30 | 1–300 seconds | Maximum execution wall-clock time |
| `origin` | string | No | - | - | Optional client origin identifier for tracing |
| `zeroDataRetention` | boolean | No | - | boolean | Explicit ZDR flag override for individual execution calls |

*\*In `scrapeInteractController`, either `code` or `prompt` must be provided [apps/api/src/controllers/v2/scrape-browser.ts:81-83]().*

Sources: [apps/api/src/controllers/v2/browser.ts:75-86](), [apps/api/src/controllers/v2/scrape-browser.ts:61-83]()

---

## Execution Architecture: Natural Language Space to Code Entity Space

To bridge high-level execution concepts with concrete codebase implementations, the following diagram maps conceptual execution layers directly to their corresponding TypeScript modules, Zod validation schemas, database tables, and external Hangar remote procedure calls.

### Diagram 1: Code Execution Request and Routing Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["ClientExecutionRequest"]
        PromptEval["InteractivePromptParsing"]
    end

    subgraph "Code Entity Space: API Controllers"
        ExecSchema["browserExecuteRequestSchema<br/>(apps/api/src/controllers/v2/browser.ts)"]
        ExecCtrl["browserExecuteController<br/>(apps/api/src/controllers/v2/browser.ts)"]
        InteractCtrl["scrapeInteractController<br/>(apps/api/src/controllers/v2/scrape-browser.ts)"]
    end

    subgraph "Code Entity Space: Session & State"
        ResolveSession["resolveBrowserSession<br/>(apps/api/src/controllers/v2/browser.ts)"]
        DBStore["schema.browser_sessions<br/>(apps/api/src/db/schema/public.ts)"]
        ZDRTracer["withZeroDataRetention<br/>(apps/api/src/lib/otel-tracer.ts)"]
    end

    subgraph "External Code Entity Space"
        HangarExec["executeHangarBrowser<br/>(lib/hangar.ts)"]
    end

    UserReq --> ExecSchema
    PromptEval --> InteractCtrl
    ExecSchema --> ExecCtrl
    ExecCtrl --> ResolveSession
    InteractCtrl --> ResolveSession
    ResolveSession --> DBStore
    ExecCtrl --> ZDRTracer
    ZDRTracer --> HangarExec
```

Sources: [apps/api/src/controllers/v2/browser.ts:75-211](), [apps/api/src/controllers/v2/scrape-browser.ts:61-132](), [apps/api/src/db/schema/public.ts:117-140]()

---

## Language Modes and Examples

The `language` field specifies which interpreter or runtime executes the provided payload within the browser container environment [apps/api/src/controllers/v2/browser.ts:83]().

### 1. Node.js Mode (`language: "node"`)
Executes asynchronous JavaScript or TypeScript against a pre-initialized Playwright `page` instance. The final expression value is captured and returned in the response `result` property, while console streams are aggregated into `stdout`.

```javascript
// Example POST /v2/browser/{sessionId}/execute payload
{
  "code": "await page.goto('https://example.com');\nconst title = await page.title();\nconsole.log(title);",
  "language": "node",
  "timeout": 30
}
```

### 2. Python Mode (`language: "python"`)
Executes Python scripts leveraging the asynchronous Playwright Python API. Standard output from `print()` statements is returned in `stdout`.

```python
# Example POST /v2/browser/{sessionId}/execute payload
{
  "code": "await page.goto(\"https://example.com\")\nprint(await page.title())",
  "language": "python",
  "timeout": 30
}
```

### 3. Bash Mode (`language: "bash"`)
Executes shell commands or CLI tooling inside the browser sandbox environment. This mode is utilized by autonomous browser agents to run shell operations or CLI commands.

```json
{
  "code": "agent-browser snapshot",
  "language": "bash",
  "timeout": 15
}
```

Sources: [apps/api/src/controllers/v2/browser.ts:75-86](), [apps/api/requests/v2/browser.requests.http:41-82]()

---

## Execution Data Flow and Activity Tracking

When execution completes, telemetry and session activity records are committed asynchronously via BullMQ and persisted to PostgreSQL.

### Diagram 2: Execution Activity Logging and Persistence

```mermaid
graph TB
    subgraph "Code Execution Pipeline"
        ExecInvoke["browserExecuteController<br/>(apps/api/src/controllers/v2/browser.ts)"]
        HangarCall["executeHangarBrowser<br/>(lib/hangar.ts)"]
        ActivityUpdate["updateBrowserSessionActivity<br/>(lib/browser-sessions.ts)"]
    end

    subgraph "Queue & Database Entity Space"
        EnqueueActivity["enqueueBrowserSessionActivity<br/>(lib/browser-session-activity.ts)"]
        ActivityTable["schema.browser_session_activities<br/>(apps/api/src/db/schema/public.ts)"]
        SessionTable["schema.browser_sessions<br/>(apps/api/src/db/schema/public.ts)"]
    end

    ExecInvoke --> HangarCall
    HangarCall --> ActivityUpdate
    ActivityUpdate --> SessionTable
    ExecInvoke --> EnqueueActivity
    EnqueueActivity --> ActivityTable
```

Sources: [apps/api/src/controllers/v2/browser.ts:170-211](), [apps/api/src/lib/browser-sessions.ts:1-354](), [apps/api/src/db/schema/public.ts:102-140]()

---

## Security, Validation, and Error Handling

Code execution requests undergo strict security checks before hitting the remote execution fleet:

1. **Safe Mode Enforcement**: If system safe mode flags are active (`getSafeMode(req.acuc?.flags)`), execution and browser creation are immediately rejected with status `403` and `SAFE_MODE_BROWSER_UNSUPPORTED_MESSAGE` [apps/api/src/controllers/v2/browser.ts:120-124](), [apps/api/src/controllers/v2/browser.ts:175-179]().
2. **Session Ownership & Status**: The API resolves the session via `resolveBrowserSession()`, verifying that the requesting team matches the session's `team_id` and that the session status is not `"destroyed"` (which returns `410 Gone`) [apps/api/src/controllers/v2/browser.ts:152-185]().
3. **Payload Limitations**: Code strings exceeding `100,000` UTF-8 bytes are rejected by Zod validation [apps/api/src/controllers/v2/browser.ts:75-82]().
4. **Zero Data Retention (ZDR)**: Executions wrapped in `withZeroDataRetention()` inherit strict telemetry omission policies to protect sensitive payloads [apps/api/src/controllers/v2/browser.ts:187-207]().
5. **Structured Error Translation**: Low-level `BrowserSessionError` and `HangarError` exceptions are caught by `browserError()`, translating rate limit responses (including keyless signup prompts) and execution failures into standardized JSON error envelopes [apps/api/src/controllers/v2/browser.ts:88-113]().

Sources: [apps/api/src/controllers/v2/browser.ts:75-211](), [apps/api/src/lib/safe-mode.ts:1-10]()

---

# Page: Browser Service Integration

# Browser Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/requests/v2/browser.requests.http](apps/api/requests/v2/browser.requests.http)
- [apps/api/src/__tests__/snips/v2/browser-profiles.test.ts](apps/api/src/__tests__/snips/v2/browser-profiles.test.ts)
- [apps/api/src/__tests__/snips/v2/browser-replay.test.ts](apps/api/src/__tests__/snips/v2/browser-replay.test.ts)
- [apps/api/src/controllers/v2/__tests__/browser-billing.test.ts](apps/api/src/controllers/v2/__tests__/browser-billing.test.ts)
- [apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts](apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts)
- [apps/api/src/controllers/v2/browser.ts](apps/api/src/controllers/v2/browser.ts)
- [apps/api/src/controllers/v2/scrape-browser.ts](apps/api/src/controllers/v2/scrape-browser.ts)
- [apps/api/src/db/schema/public.ts](apps/api/src/db/schema/public.ts)
- [apps/api/src/lib/browser-billing.ts](apps/api/src/lib/browser-billing.ts)
- [apps/api/src/lib/browser-lifecycle.ts](apps/api/src/lib/browser-lifecycle.ts)
- [apps/api/src/lib/browser-options.test.ts](apps/api/src/lib/browser-options.test.ts)
- [apps/api/src/lib/browser-options.ts](apps/api/src/lib/browser-options.ts)
- [apps/api/src/lib/browser-profiles.test.ts](apps/api/src/lib/browser-profiles.test.ts)
- [apps/api/src/lib/browser-profiles.ts](apps/api/src/lib/browser-profiles.ts)
- [apps/api/src/lib/browser-sessions.ts](apps/api/src/lib/browser-sessions.ts)
- [apps/api/src/lib/hangar.ts](apps/api/src/lib/hangar.ts)
- [apps/api/src/lib/job-state-store.ts](apps/api/src/lib/job-state-store.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/browser.ts](apps/js-sdk/firecrawl/src/v2/methods/browser.ts)
- [apps/python-sdk/firecrawl/v2/methods/aio/browser.py](apps/python-sdk/firecrawl/v2/methods/aio/browser.py)
- [apps/python-sdk/firecrawl/v2/methods/browser.py](apps/python-sdk/firecrawl/v2/methods/browser.py)

</details>



## Purpose and Scope

This document details the integration between Firecrawl's API server and external/internal Browser Services (such as Hangar). It covers the external Browser Service API endpoints (`/v2/browser`), authentication requirements, webhooks, profile locking mechanisms, Zero Data Retention (ZDR) handling, and interoperability between scraping jobs and remote browser sessions (`/v2/scrape/:jobId/interact`).

For session lifetime and TTL management, see [Session Lifecycle](#10.1). For code execution language runners, see [Code Execution Modes](#10.2).

---

## Architecture Overview & System Components

Firecrawl's API server orchestrates remote browser execution by validating incoming requests, verifying user tier credits, enforcing concurrency limits via NuQ / external slots, and dispatching operations to Hangar/browser execution workers.

### System Architecture: Natural Language Space to Code Entity Space

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ClientReq["CreateBrowserSessionRequest"]
        InteractReq["ScrapeInteractRequest"]
        WebhookReq["BrowserDestroyedWebhook"]
    end

    subgraph "CodeEntitySpace"
        BrowserCreateCtrl["apps/api/src/controllers/v2/browser.ts:115<br/>browserCreateController"]
        BrowserExecCtrl["apps/api/src/controllers/v2/browser.ts:170<br/>browserExecuteController"]
        ScrapeInteractCtrl["apps/api/src/controllers/v2/scrape-browser.ts:110<br/>scrapeInteractController"]
        Lifecycle["apps/api/src/lib/browser-lifecycle.ts:119<br/>createBrowserSession"]
        SessionStore["apps/api/src/lib/browser-sessions.ts:12<br/>BrowserSessionRow / browser_sessions"]
        HangarDriver["apps/api/src/lib/hangar.ts<br/>executeHangarBrowser / createHangarBrowser"]
    end

    ClientReq --> BrowserCreateCtrl
    BrowserCreateCtrl --> Lifecycle
    Lifecycle --> HangarDriver
    Lifecycle --> SessionStore

    InteractReq --> ScrapeInteractCtrl
    ScrapeInteractCtrl --> BrowserExecCtrl
    BrowserExecCtrl --> HangarDriver
    BrowserExecCtrl --> SessionStore

    WebhookReq --> SessionStore
```

**Sources:** [apps/api/src/controllers/v2/browser.ts:115-150](), [apps/api/src/controllers/v2/browser.ts:170-211](), [apps/api/src/controllers/v2/scrape-browser.ts:110-132](), [apps/api/src/lib/browser-lifecycle.ts:119-144](), [apps/api/src/lib/browser-sessions.ts:12-33]()

---

## Browser Session API Endpoints

The browser session lifecycle is exposed through v2 controllers supporting creation, code execution, listing, and deletion.

### Request Validation & Schemas

The `browserCreateRequestSchema` defines validation rules for session creation parameters [apps/api/src/controllers/v2/browser.ts:41-73]():

| Field | Type | Validation / Constraints | Default |
|-------|------|--------------------------|---------|
| `ttl` | Integer | Min 30, Max 3600 seconds | `600` |
| `activityTtl` | Integer | Min 10, Max 3600 seconds | `300` |
| `streamWebView` | Boolean | — | `true` |
| `recordSession` | Boolean | — | `false` |
| `zeroDataRetention` | Boolean | Optional | `undefined` |
| `blockAds` | Boolean | — | `true` |
| `profile` | Object | `name`: validated by `browserProfileNameSchema` (1-128 bytes); `saveChanges`: boolean | `undefined` |
| `location` | Object | Valid ISO 3166-1 alpha-2 country code | `undefined` |
| `__agentInterop` | Object | Internal agent interop auth and request tracking | `undefined` |

Code execution is governed by `browserExecuteRequestSchema` [apps/api/src/controllers/v2/browser.ts:75-86]() (and the scrape interaction counterpart in [apps/api/src/controllers/v2/scrape-browser.ts:61-83]()):
- `code`: UTF-8 string up to 100,000 bytes.
- `language`: Enum of `"python"`, `"node"`, or `"bash"`.
- `timeout`: Integer between 1 and 300 seconds (default `30`).

**Sources:** [apps/api/src/controllers/v2/browser.ts:41-86](), [apps/api/src/controllers/v2/scrape-browser.ts:61-83](), [apps/api/src/lib/browser-profiles.ts:4-10]()

---

## Profile Locking and Persistence

Browser sessions support persistent profiles to maintain cookies, local storage, and user states across multiple sessions.

### Profile Isolation and Validation
Profile names are validated against `browserProfileNameSchema` [apps/api/src/lib/browser-profiles.ts:4-10]() to ensure they do not exceed 128 UTF-8 bytes. Deleted profile keys are isolated per team using `browserProfileDeletedKey` [apps/api/src/lib/browser-profiles.ts:12-14]():

```typescript
export function browserProfileDeletedKey(teamId: string, name: string): string {
  return `browser-profile-deleted:${JSON.stringify([teamId, name])}`;
}
```

When a profile is requested with `saveChanges: true`, the underlying browser runner (Hangar) ensures exclusive access. If another concurrent session locks the profile for writing, a `409 Conflict` error is returned. Furthermore, profiles and session recordings are strictly prohibited when Zero Data Retention (`zeroDataRetention`) is enabled [apps/api/src/lib/browser-lifecycle.ts:135-140]().

**Sources:** [apps/api/src/lib/browser-profiles.ts:1-14](), [apps/api/src/lib/browser-lifecycle.ts:135-140]()

---

## Scrape-Browser Interop (`/v2/scrape/:jobId/interact`)

The scraping subsystem integrates directly with browser sessions via `scrapeInteractController` [apps/api/src/controllers/v2/scrape-browser.ts:110-132](). This allows users to take a completed scrape job (`jobId`), reconstruct its execution context, and interactively execute code or LLM prompts against the loaded page.

### Scrape Interaction Data Flow

```mermaid
sequenceDiagram
    participant User
    participant API as "scrapeInteractController"
    participant DB as "db / NuQ Queue"
    participant Hangar as "executeHangarBrowser"
    
    User->>API: POST /v2/scrape/:jobId/interact {code, prompt}
    API->>DB: readScrapeJobState(jobId) / getScrapeJobAccess
    API->>DB: getBrowserSessionFromScrape(jobId)
    alt Session exists and active
        API->>Hangar: Reuse existing session browser_id
    else No active session
        API->>DB: createBrowserSession (inheriting scrape ZDR)
    end
    API->>Hangar: executeHangarBrowser(browserId, body)
    Hangar-->>API: BrowserExecutionResult {exitCode, stdout, stderr, killed}
    API->>DB: enqueueBrowserSessionActivity(...)
    API-->>User: JSON Execution Output / CDP URLs
```

**Sources:** [apps/api/src/controllers/v2/scrape-browser.ts:110-210](), [apps/api/src/lib/browser-sessions.ts:150-162]()

---

## SDK Integration

Official client SDKs provide native wrappers for browser creation, code execution, session listing, and termination.

### JavaScript / TypeScript SDK

The JS SDK client methods are implemented in `apps/js-sdk/firecrawl/src/v2/methods/browser.ts`:
- `browser(http, args)`: Posts to `/v2/browser` with optional `ttl`, `activityTtl`, `streamWebView`, `blockAds`, `profile`, and `location` [apps/js-sdk/firecrawl/src/v2/methods/browser.ts:13-50]().
- `browserExecute(http, sessionId, args)`: Posts code execution payloads to `/v2/browser/${sessionId}/execute` [apps/js-sdk/firecrawl/src/v2/methods/browser.ts:52-80]().
- `deleteBrowser(http, sessionId)`: Sends `DELETE /v2/browser/${sessionId}` [apps/js-sdk/firecrawl/src/v2/methods/browser.ts:82-97]().
- `listBrowsers(http, args)`: Queries `/v2/browser` with optional status filters [apps/js-sdk/firecrawl/src/v2/methods/browser.ts:99-117]().

**Sources:** [apps/js-sdk/firecrawl/src/v2/methods/browser.ts:1-117]()

### Python SDK (Sync and Async)

The Python SDK exposes identical capabilities in sync (`apps/python-sdk/firecrawl/v2/methods/browser.py`) and async (`apps/python-sdk/firecrawl/v2/methods/aio/browser.py`) modules:
- `browser(...)`: Returns `BrowserCreateResponse` containing session id, `cdp_url`, `live_view_url`, and `interactive_live_view_url` [apps/python-sdk/firecrawl/v2/methods/browser.py:55-102]().
- `browser_execute(...)`: Executes Python, Node, or Bash code snippets within the remote browser session [apps/python-sdk/firecrawl/v2/methods/browser.py:112-143]().

**Sources:** [apps/python-sdk/firecrawl/v2/methods/browser.py:55-196](), [apps/python-sdk/firecrawl/v2/methods/aio/browser.py:54-188]()

---

# Page: Data Storage and Indexing

# Data Storage and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/index-cache.test.ts](apps/api/src/__tests__/snips/index-cache.test.ts)
- [apps/api/src/lib/gcs-jobs.ts](apps/api/src/lib/gcs-jobs.ts)
- [apps/api/src/lib/redis-pipeline.ts](apps/api/src/lib/redis-pipeline.ts)
- [apps/api/src/scraper/scrapeURL/engines/index/index.ts](apps/api/src/scraper/scrapeURL/engines/index/index.ts)
- [apps/api/src/services/index-cache.ts](apps/api/src/services/index-cache.ts)
- [apps/api/src/services/index.ts](apps/api/src/services/index.ts)
- [apps/api/src/services/indexing/index-worker.ts](apps/api/src/services/indexing/index-worker.ts)

</details>



## Purpose and Scope

This page documents how Firecrawl stores, indexes, and retrieves data across multiple storage tiers. The system uses a polyglot persistence strategy where each storage layer is optimized for specific data characteristics: speed, durability, queryability, or size.

Key topics covered:
- **Multi-tier storage architecture** - How Redis, PostgreSQL, and GCS complement each other.
- **Content indexing system** - URL normalization, hashing, and retrieval optimization.
- **Job logging infrastructure** - Persistent audit trails with retry logic and zero data retention (ZDR) mode.
- **Precrawl system** - Proactive domain indexing based on access patterns.

For detailed coverage of specific subsystems:
- [Storage Architecture](#11.1) — Document multi-tier storage (Redis, PostgreSQL, Supabase, GCS) and when each is used
- [Index Service](#11.2) — Explain content indexing pipeline, URL normalization, hashing, domain splits, and cache retrieval
- [Job Logging](#11.3) — Document logging infrastructure, robustInsert retry logic, ZDR mode, and GCS persistence
- [Precrawl System](#11.4) — Explain domain priority calculation, budget allocation, and proactive indexing strategy

---

## Storage Architecture Overview

Firecrawl uses a polyglot persistence architecture where multiple storage tiers work together to optimize for different access patterns.

### Multi-Tier Storage Architecture

```mermaid
graph TB
    subgraph Tier1["Tier 1: Redis - Hot State"]
        Redis1["redisEvictConnection"]
        Redis2["indexCacheRedis"]
        Redis3["getRedisConnection()"]
    end
    
    subgraph Tier2["Tier 2: PostgreSQL - Transactional Data"]
        DB["db (Main Database)"]
        DBIndex["dbIndex (Index Database)"]
    end
    
    subgraph Tier3["Tier 3: GCS - Blob Storage"]
        GCS1["GCS_BUCKET_NAME"]
        GCS2["GCS_INDEX_BUCKET_NAME"]
        GCS3["GCS_MEDIA_BUCKET_NAME"]
    end
    
    subgraph Tier4["Tier 4: Job Management"]
        NuQ["NuQ Workers"]
        BullMQ["BullMQ (Billing/Index)"]
    end
    
    API["API Request"] --> Tier1
    API --> Tier2
    
    Tier1 --> Workers["Workers"]
    Tier4 --> Workers
    
    Workers --> Tier2
    Workers --> Tier3
    
    Tier2 -.->|"Cache metadata"| Tier3
```
**Sources:** [apps/api/src/services/redis.ts:17-23](), [apps/api/src/services/indexing/index-worker.ts:8-13](), [apps/api/src/db/connection.ts:1-10](), [apps/api/src/services/index-cache.ts:29-37]()

### Storage Selection Criteria

| Tier | System | Primary Use Cases | Key Characteristics |
|------|--------|-------------------|---------------------|
| **1** | Redis | Crawl state, URL locks, rate limits, index cache (`indexCacheRedis`) | Sub-millisecond access, atomic operations, TTL support, LRU eviction |
| **2** | PostgreSQL | User data, job logs, billing records, URL index (`dbIndex`) | ACID transactions, complex queries via Drizzle ORM |
| **3** | GCS | HTML documents, screenshots, job results | Unlimited scale, blob storage, signed URLs |
| **4** | BullMQ | Internal background tasks (billing, indexing) | Reliable task execution with retry logic |

**Sources:** [apps/api/src/services/logging/log_job.ts:41-58](), [apps/api/src/lib/gcs-jobs.ts:17-29](), [apps/api/src/services/indexing/index-worker.ts:59-136](), [apps/api/src/services/index-cache.ts:29-37]()

---

## Content Indexing System

The indexing system provides intelligent caching of scraped content to reduce redundant work. It consists of URL normalization, metadata storage in the index database, and document storage in GCS.

### Index Pipeline Overview

```mermaid
graph TB
    Scrape["scrapeURL()"] --> Success{"Success?"}
    
    Success -->|"Yes"| Check{"Should cache?"}
    
    Check -->|"Yes"| Transform["sendDocumentToIndex()"]
    
    Transform --> IndexID["Generate indexId<br/>crypto.randomUUID()"]
    
    IndexID --> Parallel["Parallel operations"]
    
    Parallel --> GCS["saveIndexToGCS()<br/>Save HTML + metadata"]
    
    Parallel --> Queue["addIndexInsertJob()<br/>Queue metadata insert"]
    
    Queue --> Worker["index-worker<br/>processIndexInsertJobs()"]
    
    Worker --> DBIndex["dbIndex.execute()<br/>INSERT INTO index"]
```
**Sources:** [apps/api/src/scraper/scrapeURL/engines/index/index.ts:45-168](), [apps/api/src/services/index.ts:116-168]()

### URL Normalization and Hashing

The index uses deterministic normalization in `normalizeURLForIndex` [apps/api/src/services/index.ts:176-214]() to maximize cache hits. This includes forcing HTTPS, removing `www.`, stripping fragments (unless SPA-style), and removing trailing slashes.

URLs are then processed into:
1. **URL Hash**: SHA-256 of the normalized URL [apps/api/src/services/index.ts:216-218]().
2. **URL Splits**: Path prefix variants for hierarchical lookups [apps/api/src/services/index.ts:220-225]().
3. **Domain Splits**: Domain hierarchy hashes for domain-level operations [apps/api/src/scraper/scrapeURL/engines/index/index.ts:107-108]().

**Sources:** [apps/api/src/services/index.ts:176-214](), [apps/api/src/scraper/scrapeURL/engines/index/index.ts:97-108]()

---

## Job Logging Infrastructure

All API operations are logged to PostgreSQL for audit trails and billing. The system uses a `robustInsert` function [apps/api/src/services/logging/log_job.ts:60-159]() with retry logic for critical data.

### Logging Architecture

```mermaid
graph TB
    Worker["Worker Job"] --> Log["logRequest() / logScrape()"]
    
    Log --> Sanitize["sanitizeString()<br/>Remove null bytes"]
    
    Sanitize --> Robust["robustInsert()"]
    
    Robust --> Retry{"force retry?"}
    
    Retry -->|"Yes"| Attempt["Retry up to 10 times<br/>75ms backoff"]
    Retry -->|"No"| Single["Single attempt"]
    
    Attempt --> DB["db.insert(table)"]
    
    Log --> GCS["saveScrapeToGCS()<br/>Blob storage"]
```
**Sources:** [apps/api/src/services/logging/log_job.ts:60-159](), [apps/api/src/lib/gcs-jobs.ts:193-227]()

### Zero Data Retention (ZDR) Mode

When ZDR is enabled, sensitive data is redacted. The `logRequest` function replaces the `target_hint` with a redacted string [apps/api/src/services/logging/log_job.ts:217-219](). Metadata for ZDR requests is also skipped during PostHog surface tracking [apps/api/src/services/logging/log_job.ts:203-212]().

**Sources:** [apps/api/src/services/logging/log_job.ts:203-219]()

---

## Precrawl System

The precrawl system proactively indexes high-value domains. The `processPrecrawlJob` [apps/api/src/services/indexing/index-worker.ts:139-366]() in the index worker calculates domain priorities and allocates a crawl budget.

### Priority and Budgeting
1. **Domain Selection**: Domains are queried via `queryDomainsForPrecrawl` [apps/api/src/services/indexing/index-worker.ts:189-194]().
2. **Budget Allocation**: A total budget (e.g., 25,000 pages) is distributed among domains based on their priority score [apps/api/src/services/indexing/index-worker.ts:228-250]().
3. **Execution**: For each domain, the worker fetches top URLs via `queryTopUrlsForDomain` and submits crawl jobs to the queue [apps/api/src/services/indexing/index-worker.ts:283-345]().

**Sources:** [apps/api/src/services/indexing/index-worker.ts:139-366]()

---

## GCS Blob Storage

Google Cloud Storage (GCS) serves as the primary storage for large objects.

### Document Storage Functions

| Function | Purpose | Retention |
|----------|---------|-----------|
| `saveScrapeToGCS` | Stores scraped document content [apps/api/src/lib/gcs-jobs.ts:193-227]() | Persistent (unless ZDR) |
| `saveIndexToGCS` | Stores HTML and metadata for the index [apps/api/src/services/index.ts:116-168]() | Long-term cache |

**Signed URLs**: GCS URLs for media (like screenshots) are time-limited. The `getIndexFromGCS` function [apps/api/src/services/index.ts:34-114]() includes logic to re-sign expired screenshot URLs [apps/api/src/services/index.ts:56-87]().

**Sources:** [apps/api/src/lib/gcs-jobs.ts:193-227](), [apps/api/src/services/index.ts:34-168]()

---

# Page: Storage Architecture

# Storage Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v1/zdr.test.ts](apps/api/src/__tests__/snips/v1/zdr.test.ts)
- [apps/api/src/__tests__/snips/v2/zdr.test.ts](apps/api/src/__tests__/snips/v2/zdr.test.ts)
- [apps/api/src/__tests__/snips/zdr-helpers.ts](apps/api/src/__tests__/snips/zdr-helpers.ts)
- [apps/api/src/controllers/v0/admin/metrics.ts](apps/api/src/controllers/v0/admin/metrics.ts)
- [apps/api/src/db/connection.test.ts](apps/api/src/db/connection.test.ts)
- [apps/api/src/db/connection.ts](apps/api/src/db/connection.ts)
- [apps/api/src/db/pool-profiles.ts](apps/api/src/db/pool-profiles.ts)
- [apps/api/src/db/rpc.ts](apps/api/src/db/rpc.ts)
- [apps/api/src/lib/admin-integration-integrations-proxy.ts](apps/api/src/lib/admin-integration-integrations-proxy.ts)
- [apps/api/src/lib/zdr-queue.test.ts](apps/api/src/lib/zdr-queue.test.ts)
- [apps/api/src/lib/zdr-queue.ts](apps/api/src/lib/zdr-queue.ts)
- [apps/api/src/lib/zdrcleaner.test.ts](apps/api/src/lib/zdrcleaner.test.ts)
- [apps/api/src/lib/zdrcleaner.ts](apps/api/src/lib/zdrcleaner.ts)
- [apps/api/src/routes/admin.ts](apps/api/src/routes/admin.ts)
- [apps/api/src/services/zdr-worker.ts](apps/api/src/services/zdr-worker.ts)

</details>



This page documents Firecrawl's multi-tier storage architecture, covering when each storage backend (Redis, PostgreSQL via Drizzle schema, Supabase RPC functions, Google Cloud Storage, and ClickHouse) is utilized, connection pool sizing and profiles, and the Zero Data Retention (ZDR) cleanup pipeline.

---

## 1. Overview & Polyglot Persistence Strategy

Firecrawl employs a polyglot persistence strategy with multiple storage layers, each optimized for specific read/write patterns, durability guarantees, and throughput limits.

| Storage System | Primary Use Cases | Data Characteristics | Code / Module Reference |
|----------------|-------------------|---------------------|--------------------------|
| **Redis** | Ephemeral queues, distributed state tracking, concurrency semaphores, index caching | Ephemeral, high-throughput, volatile | `apps/api/src/services/queue-service.ts` |
| **PostgreSQL (Main/Replica)** | Relational entities, team configs, API keys, transactional logging via Drizzle | Transactional, persistent, ACID-compliant | `apps/api/src/db/connection.ts` |
| **Supabase (RPC & Index)** | Complex database RPC functions, search index splits, domain priority querying | Optimized SQL functions, relational index tables | `apps/api/src/db/rpc.ts` |
| **Google Cloud Storage (GCS)** | Scrape result blobs, screenshots, PDF exports, large document payloads | Large object storage, long-term persistence | `apps/api/src/lib/gcs-jobs.ts` |
| **ClickHouse** | Analytics event streams, `request_children` relation mapping for ZDR auditing | Columnar, high-throughput analytical data | `apps/api/src/lib/zdrcleaner.ts` |

### System-to-Code Architecture Mapping

The following diagram bridges natural language storage abstractions to their exact code entity locations within the codebase.

```mermaid
graph TB
    subgraph "Natural Language Storage Layer"
        RedisCache["Redis Ephemeral & Caching Layer"]
        PgPool["PostgreSQL Drizzle Connection Pools"]
        SupabaseRPC["Supabase SQL RPC Functions"]
        GCSBlob["Google Cloud Storage Blobs"]
        ZDRCleaner["ZDR Cleaner & ClickHouse Reader"]
    end

    subgraph "Code Entity Space"
        RedisConn["getRedisConnection()<br/>apps/api/src/services/queue-service.ts"]
        MakeDb["makeDb() & resolveDbPoolOptions()<br/>apps/api/src/db/connection.ts"]
        RpcModule["authCreditUsageChunk() & billTeam7()<br/>apps/api/src/db/rpc.ts"]
        GcsModule["removeJobFromGCS() & getJobFromGCS()<br/>apps/api/src/lib/gcs-jobs.ts"]
        ZdrModule["cleanZdrRequest() & getRequestBlobIds()<br/>apps/api/src/lib/zdrcleaner.ts"]
    end

    RedisCache --> RedisConn
    PgPool --> MakeDb
    SupabaseRPC --> RpcModule
    GCSBlob --> GcsModule
    ZDRCleaner --> ZdrModule
```

Sources: `[apps/api/src/services/queue-service.ts]`, `[apps/api/src/db/connection.ts:21-109]`, `[apps/api/src/db/rpc.ts:31-89]`, `[apps/api/src/lib/gcs-jobs.ts]`, `[apps/api/src/lib/zdrcleaner.ts:37-89]`

---

## 2. PostgreSQL Connection Pools & Profiles

Database interactions with PostgreSQL are managed through dedicated connection pools initialized via `node-postgres` and wrapped with Drizzle ORM (`[apps/api/src/db/connection.ts:1-109]()`). To prevent connection storms and pgBouncer client exhaustion (`max_client_conn`), Firecrawl utilizes configurable pool profiles (`[apps/api/src/db/pool-profiles.ts:23-77]()`).

### Pool Profiles and Sizing Presets

The `resolveDbPoolOptions` function configures pool parameters based on the deployment profile (`DB_POOL_PROFILE`):

- **`api` Profile**: Designed for high-throughput API pods. Keeps fully warm pools (`min: 20`, `max: 20`) to prevent cold-start latency spikes during traffic bursts (`[apps/api/src/db/pool-profiles.ts:56-60]()`).
- **`worker` Profile**: Designed for horizontally scaled worker pods. Uses smaller pools (`min: 1`, `max: 2`) to ensure fleet-wide connection counts stay within database limits (`[apps/api/src/db/pool-profiles.ts:65-69]()`).
- **`utility` Profile**: For scheduled background tasks and indexers (`min: 1`, `max: 4`) (`[apps/api/src/db/pool-profiles.ts:72-76]()`).

```mermaid
graph TD
    subgraph "Pool Configuration Space"
        ConfigEnv["config.DB_POOL_PROFILE<br/>apps/api/src/config.ts"] --> ResolveOpts["resolveDbPoolOptions()<br/>apps/api/src/db/pool-profiles.ts"]
        ResolveOpts --> MakeDb["makeDb()<br/>apps/api/src/db/connection.ts"]
        MakeDb --> MainPool["mainDb (Primary Pool)<br/>apps/api/src/db/connection.ts:163-165"]
        MakeDb --> ReplicaPool["replicaDb (Read Replica)<br/>apps/api/src/db/connection.ts:168-179"]
        MakeDb --> IndexPool["indexDb (Index Search Pool)<br/>apps/api/src/db/connection.ts:185-185"]
    end

    subgraph "Warm-up and Metrics"
        MainPool --> WarmLoop["keepPoolWarm()<br/>apps/api/src/db/pool-profiles.ts:159-203"]
        MainPool --> Metrics["getDbPoolMetrics()<br/>apps/api/src/db/connection.ts:112-159"]
    end
```

Sources: `[apps/api/src/db/connection.ts:21-185]`, `[apps/api/src/db/pool-profiles.ts:23-129]`, `[apps/api/src/db/pool-profiles.ts:159-203]`

---

## 3. Supabase RPC Functions and Schema Access

Complex database operations, credit deduction, authorization chunk retrieval, and deep crawl lookups are executed via Supabase/PostgreSQL RPC (Remote Procedure Call) wrappers located in `[apps/api/src/db/rpc.ts:1-212]()`.

### Key Database RPC Functions

- **`authCreditUsageChunk`**: Invokes `auth_chunk_2` to fetch authentication chunks and credit allocations for API keys (`[apps/api/src/db/rpc.ts:31-48]()`).
- **`billTeam7`**: Executes billing transactions against `bill_team_7`, decrementing team credits for standard scrapes and extract operations (`[apps/api/src/db/rpc.ts:78-89]()`).
- **`monitoringClaimDueMonitors`**: Claims due URL monitoring tasks using `monitoring_claim_due_monitors` with worker lease mechanics (`[apps/api/src/db/rpc.ts:102-111]()`).
- **`queryIndexAtSplitLevel`**: Queries the dedicated index database (`dbIndex`) at specific URL hash split levels (`[apps/api/src/db/rpc.ts:126-135]()`).

```mermaid
sequenceDiagram
    participant API as API Controller / Service
    participant RPC as apps/api/src/db/rpc.ts
    participant DB as PostgreSQL / Supabase Database

    API->>RPC: authCreditUsageChunk(database, input_key)
    RPC->>DB: execute(sql`select * from auth_chunk_2(...)`)
    DB-->>RPC: Raw SQL Rows (with bigint ids)
    RPC->>RPC: Coerce bigint to number via toNum()
    RPC-->>API: AuthCreditUsageChunkRow[]

    API->>RPC: billTeam7({team_id, credits, is_extract})
    RPC->>DB: execute(sql`select * from bill_team_7(...)`)
    DB-->>RPC: Billing Result Row
    RPC-->>API: { api_key: string }[]
```

Sources: `[apps/api/src/db/rpc.ts:31-89]`, `[apps/api/src/db/connection.ts:185-185]`

---

## 4. Google Cloud Storage & Zero Data Retention (ZDR) Cleanup

Google Cloud Storage stores large result payloads. When teams or requests specify Zero Data Retention (`zeroDataRetention: true` or team-level enforcement), result blobs are immediately purged or cleaned up via the ZDR worker pipeline (`[apps/api/src/lib/zdrcleaner.ts:8-89]()`).

### ZDR Cleanup Architecture

The ZDR cleanup workflow relies on ClickHouse analytics tables (`request_children`) to map request IDs to their generated GCS blob identifiers.

```mermaid
graph TB
    subgraph "ZDR Pipeline Components"
        ZdrWorker["zdr-worker.ts<br/>apps/api/src/services/zdr-worker.ts"] --> ConsumeQueue["consumeZdrCleanupJobs()<br/>apps/api/src/lib/zdr-queue.ts"]
        ConsumeQueue --> CleanReq["cleanZdrRequest(requestId)<br/>apps/api/src/lib/zdrcleaner.ts:65-89"]
        CleanReq --> ClickHouseRead["getRequestBlobIds(requestId)<br/>apps/api/src/lib/zdrcleaner.ts:37-63"]
        ClickHouseRead --> CHQuery["SELECT DISTINCT id FROM request_children<br/>WHERE request_id = {requestId}"]
        CHQuery --> RemoveBlobs["removeBlobs(blobIds)<br/>apps/api/src/lib/zdrcleaner.ts:14-26"]
        RemoveBlobs --> GcsDelete["removeJobFromGCS(blobId)<br/>apps/api/src/lib/gcs-jobs.ts"]
    end
```

Sources: `[apps/api/src/lib/zdrcleaner.ts:8-89]`, `[apps/api/src/services/zdr-worker.ts:1-33]`, `[apps/api/src/__tests__/snips/v2/zdr.test.ts:22-56]`

---

# Page: Index Service

# Index Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/index-cache.test.ts](apps/api/src/__tests__/snips/index-cache.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-viewport.test.ts](apps/api/src/__tests__/snips/v2/scrape-viewport.test.ts)
- [apps/api/src/controllers/v2/f-search.ts](apps/api/src/controllers/v2/f-search.ts)
- [apps/api/src/lib/gcs-jobs.ts](apps/api/src/lib/gcs-jobs.ts)
- [apps/api/src/lib/redis-pipeline.ts](apps/api/src/lib/redis-pipeline.ts)
- [apps/api/src/lib/search-index-client.ts](apps/api/src/lib/search-index-client.ts)
- [apps/api/src/scraper/scrapeURL/engines/index/index.ts](apps/api/src/scraper/scrapeURL/engines/index/index.ts)
- [apps/api/src/scraper/scrapeURL/transformers/sendToSearchIndex.ts](apps/api/src/scraper/scrapeURL/transformers/sendToSearchIndex.ts)
- [apps/api/src/services/index-cache.ts](apps/api/src/services/index-cache.ts)
- [apps/api/src/services/index.ts](apps/api/src/services/index.ts)
- [apps/api/src/services/indexing/index-worker.ts](apps/api/src/services/indexing/index-worker.ts)

</details>



The Index Service provides a distributed caching layer for scraped web content, enabling fast retrieval of previously scraped pages without re-executing browser automation. This system stores content in a two-tier architecture (PostgreSQL metadata + Google Cloud Storage documents) and implements intelligent cache invalidation based on per-domain freshness metrics and a high-performance Redis/Dragonfly caching layer.

---

## Overview

The index service operates as the first engine in the scraping waterfall, attempting to serve cached content before triggering browser automation. When content is successfully retrieved from cache, it bypasses all downstream engines, saving execution time and computational resources.

**Key Components:**
- **URL normalization:** Converts URLs to canonical form for consistent cache keys [apps/api/src/services/index.ts:175-210]().
- **Hash-based indexing:** Uses SHA-256 hashes as database keys [apps/api/src/scraper/scrapeURL/engines/index/index.ts:103]().
- **Hierarchical splits:** Creates URL and domain hierarchies for efficient querying [apps/api/src/scraper/scrapeURL/engines/index/index.ts:105-113]().
- **Index Cache (Dragonfly):** An LRU cache in front of the index database to reduce PostgreSQL load [apps/api/src/services/index-cache.ts:12-17]().
- **Search Index Integration:** Optionally forwards documents to a dedicated search service for full-text indexing [apps/api/src/scraper/scrapeURL/transformers/sendToSearchIndex.ts:90-174]().

**Sources:** [apps/api/src/services/index.ts:1-211](), [apps/api/src/scraper/scrapeURL/engines/index/index.ts:1-100]()

---

## URL Normalization and Hashing

### Normalization Rules

The `normalizeURLForIndex` function applies a canonical transformation to URLs before storing or querying to ensure that minor variations (like `http` vs `https`) don't result in cache misses.

| Rule | Transformation |
|------|----------------|
| Protocol | Always forced to `https` [apps/api/src/services/index.ts:186](). |
| Port removal | Remove default ports `80` and `443` [apps/api/src/services/index.ts:188-190](). |
| WWW stripping | Remove `www.` prefix [apps/api/src/services/index.ts:192-194](). |
| Index files | Remove common suffixes like `/index.html`, `/index.php`, etc. [apps/api/src/services/index.ts:196-206](). |
| Trailing slash | Always removed [apps/api/src/services/index.ts:208-210](). |
| Hash fragments | Removed unless they appear to be client-side routes (`#/` or `#!/`) [apps/api/src/services/index.ts:178-184](). |

**Sources:** [apps/api/src/services/index.ts:175-211]()

### Hash Generation

URLs are hashed using SHA-256 to create fixed-length database keys. The hash is returned as a `Buffer` for efficient storage in PostgreSQL `bytea` columns [apps/api/src/scraper/scrapeURL/engines/index/index.ts:103]().

---

## URL and Domain Splits

To support hierarchical discovery and filtering (e.g., in the Map service), the system generates "splits" for both URLs and domains.

### URL Splits
Generates a list of parent paths. For `https://example.com/a/b/c`, it produces:
1. `https://example.com`
2. `https://example.com/a`
3. `https://example.com/a/b`
4. `https://example.com/a/b/c`

**Sources:** [apps/api/src/scraper/scrapeURL/engines/index/index.ts:105-106]()

### Domain Splits
Generates a list of domain levels using the public suffix rules to respect organizational domains. For `sub.docs.example.co.uk`, it produces structured domain splits via `generateDomainSplits` [apps/api/src/scraper/scrapeURL/engines/index/index.ts:112-113]().

**Sources:** [apps/api/src/scraper/scrapeURL/engines/index/index.ts:111-114]()

---

## Index Storage Architecture

The system uses a two-tier storage model: PostgreSQL for metadata and Google Cloud Storage (GCS) for raw content.

### System Data Flow
Title: "IndexStorageDataFlow"
```mermaid
graph TB
    Scraper["scrapeURL Orchestrator"]
    SendToIndex["sendDocumentToIndex()"]
    
    subgraph "StorageTier1Metadata"
        DBIndex[("PostgreSQL Index DB")]
        IndexCache["Dragonfly Redis Cache"]
        Worker["Index Worker apps/api/src/services/indexing/index-worker.ts"]
    end
    
    subgraph "StorageTier2Content"
        GCS[("GCS Index Bucket")]
    end
    
    Scraper --> SendToIndex
    SendToIndex -- "addIndexInsertJob()" --> Worker
    Worker -- "processIndexInsertJobs()" --> DBIndex
    SendToIndex -- "saveIndexToGCS()" --> GCS
    DBIndex -.-> IndexCache
```

### Metadata (PostgreSQL)
The database stores URL hashes, domain splits, and scrape configuration (e.g., `is_mobile`, `block_ads`). The `addIndexInsertJob` function queues these records for batch insertion [apps/api/src/scraper/scrapeURL/engines/index/index.ts:172-208]().

### Content (GCS)
Full document content (HTML, status codes, screenshot URLs) is stored in GCS at `{indexId}.json` [apps/api/src/services/index.ts:145](). If a screenshot URL is expired, the service automatically re-signs it using `getGcsScreenshotUrlResignReason` during retrieval [apps/api/src/services/index.ts:56-87]().

**Sources:** [apps/api/src/services/index.ts:34-167](), [apps/api/src/scraper/scrapeURL/engines/index/index.ts:49-144](), [apps/api/src/services/index-screenshot-url.ts]()

---

## Index Caching Layer (Dragonfly)

To avoid hitting PostgreSQL for every cache check, Firecrawl uses a Dragonfly (Redis-compatible) instance as an LRU cache [apps/api/src/services/index-cache.ts:11-16]().

### Variant Keys
Cache keys are derived from the URL hash and the specific scrape options used (mobile mode, ad blocking, stealth, location) via `deriveIndexVariantKey`. This ensures that a request for a mobile-view page doesn't return a cached desktop-view page [apps/api/src/services/index-cache.ts:79-102]().

### Negative Caching
Confirmed database misses can be cached as "negative" entries via `setCachedNegative` to prevent repeated DB lookups for non-existent URLs [apps/api/src/services/index-cache.ts:48-52]().

**Sources:** [apps/api/src/services/index-cache.ts:11-102](), [apps/api/src/__tests__/snips/index-cache.test.ts:38-90]()

---

## Index Worker and Batch Processing

The `index-worker.ts` handles background tasks related to the index, including billing, pre-crawling, and batch processing of index insertions [apps/api/src/services/indexing/index-worker.ts:1-47]().

### Worker Job Distribution
Title: "IndexWorkerInternalDispatch"
```mermaid
graph TD
    Queue["BullMQ index-worker queue"]
    Worker["index-worker.ts processBillingJobInternal & processPrecrawlJob"]
    
    subgraph "JobProcessors"
        Billing["processBillingJobInternal()"]
        Precrawl["processPrecrawlJob()"]
        OMCE["processOMCEJobs()"]
        Insert["processIndexInsertJobs()"]
        Webhook["processWebhookInsertJobs()"]
    end
    
    Queue --> Worker
    Worker --> Billing
    Worker --> Precrawl
    Worker --> OMCE
    Worker --> Insert
    Worker --> Webhook
```

### Pre-crawl System
The worker periodically queries the database for high-priority domains via `queryDomainsForPrecrawl` and triggers new crawl jobs to keep the index fresh [apps/api/src/services/indexing/index-worker.ts:20-25]().

### OMCE (Optimal Max-age Calculation Engine)
The worker processes OMCE jobs via `processOMCEJobs` to update domain signatures and calculate optimal freshness windows for different sites [apps/api/src/services/indexing/index-worker.ts:21-24]().

**Sources:** [apps/api/src/services/indexing/index-worker.ts:1-47](), [apps/api/src/services/index.ts:5-13]()

---

## Search Index Integration

If enabled via `ENABLE_SEARCH_INDEX`, the system forwards scraped documents to a standalone search service through `sendDocumentToSearchIndex` [apps/api/src/scraper/scrapeURL/transformers/sendToSearchIndex.ts:90-105]().

### Sampling and Filtering
To manage load, the system uses `SEARCH_INDEX_SAMPLE_RATE` to index only a percentage of documents [apps/api/src/scraper/scrapeURL/transformers/sendToSearchIndex.ts:71-85](). It also filters out:
- Documents with status codes outside 200-299 [apps/api/src/scraper/scrapeURL/transformers/sendToSearchIndex.ts:40-43]().
- Content with less than 200 characters of markdown [apps/api/src/scraper/scrapeURL/transformers/sendToSearchIndex.ts:46-49]().
- Pages scraped with `Authorization` or `Cookie` headers to avoid indexing private data [apps/api/src/scraper/scrapeURL/transformers/sendToSearchIndex.ts:51-57]().

**Sources:** [apps/api/src/scraper/scrapeURL/transformers/sendToSearchIndex.ts:21-174](), [apps/api/src/lib/search-index-client.ts:18-31]()

---

## Implementation Details

### Key Functions
- `sendDocumentToIndex`: Main orchestrator for saving content to GCS and metadata to the insert queue [apps/api/src/scraper/scrapeURL/engines/index/index.ts:49-93]().
- `deriveIndexVariantKey`: Generates a unique cache key based on URL and scrape parameters [apps/api/src/services/index-cache.ts:79-102]().
- `filterIndexEntries`: Client-side filtering of cached entries to match age and capability requirements [apps/api/src/services/index-cache.ts:109-143]().
- `getIndexFromGCS`: Retrieves and potentially re-signs documents from storage [apps/api/src/services/index.ts:34-114]().

### Database Integration
The service relies on several PostgreSQL RPCs and schema interactions:
- `queryMaxAge`: Determines how old a cached entry can be for a specific domain [apps/api/src/services/index.ts:16]().
- `indexGetRecent5`: Hot path for URL->id lookups [apps/api/src/services/index.ts:16]().
- `processIndexInsertJobs`: Worker-side batch insertion of new index entries [apps/api/src/services/indexing/index-worker.ts:21]().

**Sources:** [apps/api/src/services/index-cache.ts:59-143](), [apps/api/src/services/index.ts:5-13]()

---

# Page: Job Logging

# Job Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/lib/logger.ts](apps/api/src/lib/logger.ts)
- [apps/api/src/lib/pubsub-log-metrics.ts](apps/api/src/lib/pubsub-log-metrics.ts)
- [apps/api/src/lib/withAuth.ts](apps/api/src/lib/withAuth.ts)
- [apps/api/src/scraper/scrapeURL/scrapeURL.test.ts](apps/api/src/scraper/scrapeURL/scrapeURL.test.ts)
- [apps/api/src/services/logging/log_job.test.ts](apps/api/src/services/logging/log_job.test.ts)
- [apps/api/src/services/logging/log_job.ts](apps/api/src/services/logging/log_job.ts)
- [apps/api/src/services/logging/sanitize.test.ts](apps/api/src/services/logging/sanitize.test.ts)
- [apps/api/src/services/logging/sanitize.ts](apps/api/src/services/logging/sanitize.ts)

</details>



## Purpose and Scope

This document describes how job execution data, metadata, and results are logged, sanitized, and persisted across the Firecrawl system. It covers the logging infrastructure (`apps/api/src/services/logging/log_job.ts` [apps/api/src/services/logging/log_job.ts:1-192]()), data sanitization for PostgreSQL and ClickHouse/ClickPipes compatibility (`apps/api/src/services/logging/sanitize.ts` [apps/api/src/services/logging/sanitize.ts:1-63]()), Google Cloud Storage (GCS) result persistence (`apps/api/src/lib/gcs-jobs.ts`), and Zero Data Retention (ZDR) privacy guarantees (`apps/api/src/lib/logger.ts` [apps/api/src/lib/logger.ts:28-37]()).

Sources: [apps/api/src/services/logging/log_job.ts:1-192](), [apps/api/src/services/logging/sanitize.ts:1-63](), [apps/api/src/lib/logger.ts:28-37]()

## Logging Infrastructure & Pub/Sub Architecture

Job execution logs are handed to the logging module, which manages asynchronous publication to Google Cloud Pub/Sub topics mapped per table, backed by retry policies and metrics (`apps/api/src/lib/pubsub-log-metrics.ts` [apps/api/src/lib/pubsub-log-metrics.ts:1-21]()).

**Diagram: Job Logging and Pub/Sub Pipeline**
```mermaid
graph TB
    subgraph "Execution Layer"
        Worker["runWebScraper.ts<br/>runWebScraper()"]
        Controller["API Controllers<br/>v2 endpoints"]
    end

    subgraph "Logging Service - log_job.ts"
        LogJob["logRequest / logScrape / logSearch"]
        GetPubSub["getPubSubClient()<br/>:165-182"]
        GetTopic["getTopic()<br/>:186-192"]
    end

    subgraph "Google Cloud Pub/Sub Client"
        PublishOpts["PUBSUB_PUBLISH_OPTIONS<br/>:135-149<br/>gaxOpts retry settings"]
        TopicPub["topic.publishMessage()"]
    end

    subgraph "Metrics & Storage"
        Metrics["pubsubLogPublishTotal<br/>pubsub-log-metrics.ts:13-22"]
        ClickHouse["ClickHouse / ClickPipes<br/>Deduplication on row id"]
    end

    Worker --> LogJob
    Controller --> LogJob
    LogJob --> GetPubSub
    GetPubSub --> GetTopic
    GetTopic --> PublishOpts
    PublishOpts --> TopicPub
    TopicPub --> Metrics
    TopicPub --> ClickHouse
```
Sources: [apps/api/src/services/logging/log_job.ts:135-192](), [apps/api/src/lib/pubsub-log-metrics.ts:1-21]()

The publication retry policy (`PUBSUB_PUBLISH_OPTIONS`) uses `google-gax` retry backoff settings configured with an initial delay of 250ms, multiplier of 2, max retry delay of 5,000ms, and total timeout of 30,000ms [apps/api/src/services/logging/log_job.ts:135-149]().

Sources: [apps/api/src/services/logging/log_job.ts:135-149]()

## Input Sanitization

Log rows and text fields undergo deep sanitization before leaving the logging boundary (`apps/api/src/services/logging/sanitize.ts` [apps/api/src/services/logging/sanitize.ts:1-63]()). This ensures compatibility across disparate datastores:
- **PostgreSQL**: Rejects null bytes (`\u0000`) anywhere in `text` or `jsonb` fields with error `22P05` [apps/api/src/services/logging/sanitize.ts:1-8]().
- **ClickPipes / ClickHouse**: Parses JSON strictly and rejects unpaired UTF-16 surrogates (e.g., `\udc81`) [apps/api/src/services/logging/sanitize.ts:9-12]().

**Diagram: Sanitization Flow**
```mermaid
graph LR
    Input["Raw Log Data / Text"] --> PreCheck["NEEDS_SANITIZING regex<br/>/[\uD800-\uDFFF]|\x00/"]
    PreCheck -->|Clean| Pass["Return Original Reference"]
    PreCheck -->|Unsafe| Match["UNSAFE_TEXT regex matching"]
    Match --> NullCheck{"Is NUL byte?"}
    NullCheck -->|Yes| Drop["Drop NUL byte<br/>(replaced with '')"]
    NullCheck -->|No| SurrogateCheck{"Well-formed pair?"}
    SurrogateCheck -->|Yes| Keep["Keep Surrogate Pair"]
    SurrogateCheck -->|No| Replace["Replace lone surrogate<br/>with U+FFFD"]
```
Sources: [apps/api/src/services/logging/sanitize.ts:19-33]()

The `sanitizeLogData` function recursively traverses plain objects, arrays, and keys while preserving special types like `Date` and `Buffer` by reference [apps/api/src/services/logging/sanitize.ts:35-63]().

Sources: [apps/api/src/services/logging/sanitize.ts:35-63]()

## Zero Data Retention (ZDR) Mode

When Zero Data Retention is active, log emission and persistence are filtered to prevent sensitive user data from being written to persistent storage or external analytics.

**Diagram: Zero Data Retention Enforcement**
```mermaid
graph TB
    subgraph "Logger Configuration - logger.ts"
        Winston["winston.createLogger()"]
        ZDRFilter["zeroDataRetentionFilter<br/>logger.ts:29-37"]
    end

    subgraph "Job Logging Checks - log_job.ts"
        LogFunc["logSearch / logScrape"]
        ZDRFlag["zeroDataRetention: boolean"]
    end

    subgraph "Action"
        DropLog["Drop message / Skip DB insert / Skip PostHog"]
        PersistMetadata["Retain metadata only<br/>(team_id, credits_cost, time_taken)"]
    end

    LogFunc --> ZDRFlag
    ZDRFlag -->|true| DropLog
    Winston --> ZDRFilter
    ZDRFilter -->|info.metadata.zeroDataRetention === true| DropLog
    ZDRFilter -->|false| PersistMetadata
```
Sources: [apps/api/src/lib/logger.ts:28-37](), [apps/api/src/services/logging/log_job.ts:191-255]()

Sources: [apps/api/src/lib/logger.ts:28-37](), [apps/api/src/services/logging/log_job.ts:191-255]()

## GCS Persistence

Large payloads such as scrape documents, search results, and extracted data are offloaded to Google Cloud Storage (GCS) using `gcs-jobs.ts` functions (`saveScrapeToGCS`, `saveExtractToGCS`, `saveSearchToGCS`, etc.) [apps/api/src/services/logging/log_job.ts:9-15](). These uploads implement resilience strategies with backoff settings tailored to handle rate limits and transient connection failures.

Sources: [apps/api/src/services/logging/log_job.ts:9-15]()

---

# Page: Precrawl System

# Precrawl System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/index-cache.test.ts](apps/api/src/__tests__/snips/index-cache.test.ts)
- [apps/api/src/lib/gcs-jobs.ts](apps/api/src/lib/gcs-jobs.ts)
- [apps/api/src/lib/redis-pipeline.ts](apps/api/src/lib/redis-pipeline.ts)
- [apps/api/src/lib/tracking.test.ts](apps/api/src/lib/tracking.test.ts)
- [apps/api/src/lib/tracking.ts](apps/api/src/lib/tracking.ts)
- [apps/api/src/scraper/scrapeURL/engines/index/index.ts](apps/api/src/scraper/scrapeURL/engines/index/index.ts)
- [apps/api/src/services/index-cache.ts](apps/api/src/services/index-cache.ts)
- [apps/api/src/services/index.ts](apps/api/src/services/index.ts)
- [apps/api/src/services/indexing/index-worker.ts](apps/api/src/services/indexing/index-worker.ts)
- [apps/api/src/services/monitoring/interest.test.ts](apps/api/src/services/monitoring/interest.test.ts)
- [apps/api/src/services/monitoring/interest.ts](apps/api/src/services/monitoring/interest.ts)
- [apps/api/src/services/monitoring/search/dedupe.ts](apps/api/src/services/monitoring/search/dedupe.ts)

</details>



## Purpose and Scope

The Precrawl System is a proactive indexing mechanism that automatically identifies and crawls high-traffic domains to populate the index cache before users request them. This preemptive strategy reduces latency for subsequent user requests by ensuring frequently accessed content is already available in the index. This document details the domain priority calculation, budget allocation algorithms, and the lifecycle of a precrawl job within the worker system.

Sources: [apps/api/src/services/indexing/index-worker.ts:1-24]()

## Overview

The precrawl system runs as a periodic background job within the `index-worker`. It analyzes domain access patterns from the index database and proactively initiates crawls for popular URLs.

**Precrawl Execution Flow:**

```mermaid
flowchart TD
    PrecrawlQueue["getPrecrawlQueue()"]
    Trigger["Periodic Trigger"]
    Worker["index-worker<br/>processPrecrawlJob"]
    QueryDomains["queryDomainsForPrecrawl()<br/>RPC: query_domain_priority"]
    CalcBudget["Calculate Total Budget<br/>Based on domain count"]
    QueryURLs["Query Top URLs per Domain<br/>RPC: query_top_urls_for_domain"]
    AllocateBudget["Allocate Budget<br/>Priority-weighted distribution"]
    SubmitCrawls["Submit Crawl Jobs<br/>_addScrapeJobToBullMQ"]
    LogRequest["logRequest()<br/>kind: crawl, origin: precrawl"]
    
    Trigger --> PrecrawlQueue
    PrecrawlQueue --> Worker
    Worker --> QueryDomains
    QueryDomains --> CalcBudget
    CalcBudget --> QueryURLs
    QueryURLs --> AllocateBudget
    AllocateBudget --> LogRequest
    LogRequest --> SubmitCrawls
```

Sources: [apps/api/src/services/indexing/index-worker.ts:6-11](), [apps/api/src/services/indexing/index-worker.ts:140-146](), [apps/api/src/services/indexing/index-worker.ts:38-40]()

## Domain Priority Calculation

The system identifies target domains by querying the index database for domains with high activity and priority scores. Selection is governed by minimum thresholds to ensure only high-value domains are processed.

### Selection Criteria

The `queryDomainsForPrecrawl` function retrieves candidate domains based on access thresholds [apps/api/src/services/indexing/index-worker.ts:20-24]().

| Parameter | Code Variable | Default Value |
|-----------|---------------|---------------|
| Minimum Event Count | `MIN_DOMAIN_EVENTS` | 1000 |
| Minimum Priority Score | `MIN_DOMAIN_PRIORITY` | 4.0 |
| Max Domains per Job | `MAX_PRE_CRAWL_DOMAINS` | 500 |

After retrieval, the raw priority score is dampened using a square root function: `priority = Math.sqrt(d.priority)` [apps/api/src/services/indexing/index-worker.ts:1-184]().

Sources: [apps/api/src/services/indexing/index-worker.ts:20-24](), [apps/api/src/services/indexing/index-worker.ts:142-166]()

## Budget Allocation Strategy

The system calculates a total page budget for the entire precrawl job and then distributes it across selected domains.

### Total Budget Calculation
The total budget is capped at `MAX_PRE_CRAWL_BUDGET = 25000` maximum number of pages to precrawl [apps/api/src/services/indexing/index-worker.ts:142-161](). The allocation scales with the number of domains.

### Per-Domain Allocation
Each domain receives a portion of the total budget proportional to its normalized priority. The number of specific URLs to fetch per domain is scaled between `MIN_URLS_PER_DOMAIN` (10) and `MAX_URLS_PER_DOMAIN` (50) based on the domain's relative priority [apps/api/src/services/indexing/index-worker.ts:167-172]().

Sources: [apps/api/src/services/indexing/index-worker.ts:142-172]()

## URL Discovery and Processing

### Batch URL Retrieval
URLs are retrieved in parallel batches of size `DOMAIN_URL_BATCH_SIZE = 25` [apps/api/src/services/indexing/index-worker.ts:167-168](). The system uses `queryTopUrlsForDomain` which targets a recent event window [apps/api/src/services/indexing/index-worker.ts:25-26]().

### URL Bucketing
For each domain, the system:
1.  **Ensures Root:** Always includes the root URL (`https://<domain>/`) [apps/api/src/services/indexing/index-worker.ts:1-184]().
2.  **Filters Sitemaps:** Excludes URLs ending in `/sitemap.xml` as they are handled by the crawler itself [apps/api/src/services/indexing/index-worker.ts:1-184]().
3.  **Distributes Events:** Calculates budgets proportionally to event counts [apps/api/src/services/indexing/index-worker.ts:1-184]().

Sources: [apps/api/src/services/indexing/index-worker.ts:25-26](), [apps/api/src/services/indexing/index-worker.ts:167-172]()

## Crawl Job Submission

Once targets are identified, the system submits crawl jobs to BullMQ. These jobs are specially configured to ensure they populate the cache correctly.

### Job Configuration
The precrawl job uses specific `scrapeOptions` and `internalOptions`:

| Option | Value | Purpose |
|--------|-------|---------|
| `formats` | `["rawHtml"]` | Minimal data for indexing [apps/api/src/services/indexing/index-worker.ts:1-184]() |
| `maxAge` | `0` | Force a fresh scrape [apps/api/src/services/indexing/index-worker.ts:1-184]() |
| `storeInCache` | `true` | Ensure result is saved to index [apps/api/src/services/indexing/index-worker.ts:1-184]() |
| `isPreCrawl` | `true` | Tag for internal analytics [apps/api/src/services/indexing/index-worker.ts:1-184]() |

### Data Flow to Code Entities

```mermaid
sequenceDiagram
    participant PJ as processPrecrawlJob
    participant LR as logRequest
    participant SC as saveCrawl
    participant BQ as _addScrapeJobToBullMQ
    
    PJ->>LR: logRequest(kind: "crawl", origin: "precrawl")
    PJ->>SC: saveCrawl(crawlData)
    PJ->>BQ: _addScrapeJobToBullMQ(kickoffJob)
```

Sources: [apps/api/src/services/indexing/index-worker.ts:38-43](), [apps/api/src/services/indexing/index-worker.ts:142-184]()

## Index Integration

### Write Path
When a precrawl job completes, the `sendDocumentToIndex` function processes the result. Because `meta.internalOptions` marks precrawl activities, the index entry is handled appropriately when `addIndexInsertJob` is called [apps/api/src/scraper/scrapeURL/engines/index/index.ts:12-15]().

### Cache Retrieval
The index engine retrieves these documents for standard user requests, verifying cache hits originating from proactive crawls [apps/api/src/scraper/scrapeURL/engines/index/index.ts:102-138]().

Sources: [apps/api/src/scraper/scrapeURL/engines/index/index.ts:12-15](), [apps/api/src/scraper/scrapeURL/engines/index/index.ts:102-138]()

## Worker Implementation details

The `processPrecrawlJob` is part of `index-worker.ts` and relies on the `PRECRAWL_TEAM_ID` configuration parameter [apps/api/src/services/indexing/index-worker.ts:142-174]().

**Worker Process Association:**

```mermaid
graph TB
    subgraph "index-worker.ts"
        Worker["Worker('precrawl', processPrecrawlJob)"]
        BatchBilling["Worker('billing', processBillingJobInternal)"]
        IndexLoop["Interval: processIndexInsertJobs"]
        OMCELoop["Interval: processOMCEJobs"]
    end

    PrecrawlQueue[("BullMQ: precrawl")]
    DB[(PostgreSQL Index DB)]

    PrecrawlQueue --> Worker
    Worker --> DB
```

Sources: [apps/api/src/services/indexing/index-worker.ts:6-11](), [apps/api/src/services/indexing/index-worker.ts:142-174]()

## Monitoring and Observability

The precrawl system uses OpenTelemetry spans to track performance and success rates.

*   **Span Name:** `precrawl.job` [apps/api/src/services/indexing/index-worker.ts:176-184]().
*   **Attributes:** Includes configuration constants (`precrawl.config.budget`), domain counts, and target metrics [apps/api/src/services/indexing/index-worker.ts:176-184]().
*   **Logging:** Detailed logs for batch URL retrieval and crawl job submission are emitted via the `precrawl-worker` logger child [apps/api/src/services/indexing/index-worker.ts:142-147]().

Sources: [apps/api/src/services/indexing/index-worker.ts:142-147](), [apps/api/src/services/indexing/index-worker.ts:176-184]()

---

# Page: Worker Processes

# Worker Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/audit-ci.jsonc](apps/api/audit-ci.jsonc)
- [apps/api/package.json](apps/api/package.json)
- [apps/api/pnpm-lock.yaml](apps/api/pnpm-lock.yaml)
- [apps/api/pnpm-workspace.yaml](apps/api/pnpm-workspace.yaml)
- [apps/js-sdk/firecrawl/audit-ci.jsonc](apps/js-sdk/firecrawl/audit-ci.jsonc)
- [apps/js-sdk/firecrawl/pnpm-lock.yaml](apps/js-sdk/firecrawl/pnpm-lock.yaml)
- [apps/js-sdk/firecrawl/pnpm-workspace.yaml](apps/js-sdk/firecrawl/pnpm-workspace.yaml)
- [apps/test-site/audit-ci.jsonc](apps/test-site/audit-ci.jsonc)
- [apps/test-site/package.json](apps/test-site/package.json)
- [apps/test-site/pnpm-lock.yaml](apps/test-site/pnpm-lock.yaml)
- [apps/test-site/pnpm-workspace.yaml](apps/test-site/pnpm-workspace.yaml)

</details>



This page provides a high-level overview of the background worker services in Firecrawl. These processes handle asynchronous job execution, long-running tasks, and maintenance operations to ensure the API remains responsive and the system scales efficiently.

For detailed technical breakdowns of individual workers, refer to the child pages:
- [Queue Worker](#12.1)
- [Scrape Worker and NuQ](#12.2)
- [Index Worker](#12.3)
- [Extract Worker](#12.4)
- [URL Monitoring Worker](#12.5)

---

## Distributed Worker Architecture

Firecrawl uses a distributed worker model where specialized services consume jobs from various Redis-backed queues or the PostgreSQL-based NuQ system. These workers are responsible for the heavy lifting of the platform, including web scraping, multi-step research, LLM-based data extraction, and billing aggregation.

Diagram: "Distributed Worker Architecture"
```mermaid
graph TB
    subgraph "API Layer"
        API["apps/api/src/index.ts"]
    end

    subgraph "Queues"
        SQ["Scrape Queue apps/api/src/services/worker/nuq.ts"]
        EQ["Extract Queue apps/api/src/services/extract-worker.ts"]
        DRQ["Deep Research Queue apps/api/src/services/queue-worker.ts"]
        BQ["Billing Queue apps/api/src/services/indexing/index-worker.ts"]
        MQ["Monitoring Queue apps/api/src/services/zdr-worker.ts"]
    end

    subgraph "Worker Processes"
        SW["Scrape Worker apps/api/src/services/worker/nuq-worker.ts"]
        EW["Extract Worker apps/api/src/services/extract-worker.ts"]
        QW["Queue Worker apps/api/src/services/queue-worker.ts"]
        IW["Index Worker apps/api/src/services/indexing/index-worker.ts"]
    end

    API --> SQ
    API --> EQ
    API --> DRQ
    API --> MQ

    SW --- SQ
    EW --- EQ
    QW --- DRQ
    IW --- BQ
```
Sources: [apps/api/package.json:23-40](), [apps/api/src/services/worker/nuq.ts:94-116]()

---

## Worker Types and Responsibilities

The system is partitioned into several worker types to allow for independent scaling and failure isolation. Each worker is defined as a separate entry point in the `package.json` scripts.

### 1. Queue Worker
The Queue Worker handles complex, multi-step asynchronous jobs that require significant time and LLM interaction, such as Deep Research loops and `llms.txt` file generation. It is launched via `worker:production` [apps/api/package.json:24]().

For details, see [Queue Worker](#12.1).

### 2. Scrape Worker and NuQ
The Scrape Worker is the primary engine for processing individual URL scrapes and large-scale crawls. It uses the **NuQ (Not Using Queues)** system, a specialized PostgreSQL-based queue for high-throughput job management. It includes specialized sub-workers such as `nuq-prefetch-worker` and `nuq-reconciler-worker` [apps/api/package.json:29-32]().

For details, see [Scrape Worker and NuQ](#12.2).

### 3. Index Worker
The Index Worker handles background maintenance and administrative tasks that keep the system running smoothly, including credit usage aggregation, precrawling high-priority domains, and periodic synchronization. It is launched via `index-worker:production` [apps/api/package.json:37-38]().

For details, see [Index Worker](#12.3).

### 4. Extract Worker
The Extract Worker specializes in LLM-powered data extraction. It transforms raw web content into structured JSON according to user-provided schemas. It is launched via `extract-worker:production` [apps/api/package.json:35-36]().

For details, see [Extract Worker](#12.4).

### 5. URL Monitoring Worker
The URL Monitoring Worker manages scheduled tasks for users tracking changes on specific web pages. It handles scheduling, runner execution, diff computation, judgment checks, and notification delivery.

For details, see [URL Monitoring Worker](#12.5).

---

## System Coordination and Development Harness

All workers share a common infrastructure for resource management and observability, often managed during local development via the `harness.ts` utility.

Diagram: "Worker Coordination via Harness"
```mermaid
graph LR
    subgraph "Orchestration"
        Harness["apps/api/src/harness.ts"]
        Config["apps/api/src/config.ts"]
    end

    Harness -->|"Spawns"| NuQ["apps/api/src/services/worker/nuq-worker.ts"]
    Harness -->|"Spawns"| Extract["apps/api/src/services/extract-worker.ts"]
    Harness -->|"Spawns"| Main["apps/api/src/services/queue-worker.ts"]
    
    Config -->|"Provides Ports & Env"| Harness
```
Sources: [apps/api/src/harness.ts:43-64](), [apps/api/src/harness.ts:114-121]()

---

**Next Steps:**
* To understand how deep research jobs are processed, see [Queue Worker](#12.1).
* For details on the high-performance scraping system, see [Scrape Worker and NuQ](#12.2).
* To learn about background billing and indexing logic, see [Index Worker](#12.3).
* For data extraction workflows, see [Extract Worker](#12.4).
* For change monitoring systems, see [URL Monitoring Worker](#12.5).

---

# Page: Queue Worker

# Queue Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/deep-research/unit/deep-research-redis.test.ts](apps/api/src/__tests__/deep-research/unit/deep-research-redis.test.ts)
- [apps/api/src/__tests__/snips/v2/crawl.test.ts](apps/api/src/__tests__/snips/v2/crawl.test.ts)
- [apps/api/src/controllers/v0/crawl-status.ts](apps/api/src/controllers/v0/crawl-status.ts)
- [apps/api/src/controllers/v1/crawl-status-ws.ts](apps/api/src/controllers/v1/crawl-status-ws.ts)
- [apps/api/src/controllers/v1/crawl-status.ts](apps/api/src/controllers/v1/crawl-status.ts)
- [apps/api/src/controllers/v1/deep-research-status.ts](apps/api/src/controllers/v1/deep-research-status.ts)
- [apps/api/src/controllers/v1/deep-research.ts](apps/api/src/controllers/v1/deep-research.ts)
- [apps/api/src/controllers/v1/generate-llmstxt.ts](apps/api/src/controllers/v1/generate-llmstxt.ts)
- [apps/api/src/controllers/v2/crawl-status.ts](apps/api/src/controllers/v2/crawl-status.ts)
- [apps/api/src/index.ts](apps/api/src/index.ts)
- [apps/api/src/lib/concurrency-limit.ts](apps/api/src/lib/concurrency-limit.ts)
- [apps/api/src/lib/deep-research/deep-research-redis.ts](apps/api/src/lib/deep-research/deep-research-redis.ts)
- [apps/api/src/lib/deep-research/deep-research-service.ts](apps/api/src/lib/deep-research/deep-research-service.ts)
- [apps/api/src/lib/deep-research/research-manager.ts](apps/api/src/lib/deep-research/research-manager.ts)
- [apps/api/src/lib/extract/fire-0/extraction-service-f0.ts](apps/api/src/lib/extract/fire-0/extraction-service-f0.ts)
- [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts](apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts)
- [apps/api/src/services/extract-queue.ts](apps/api/src/services/extract-queue.ts)
- [apps/api/src/services/queue-jobs.ts](apps/api/src/services/queue-jobs.ts)
- [apps/api/src/services/queue-service.ts](apps/api/src/services/queue-service.ts)
- [apps/api/src/services/queue-worker.ts](apps/api/src/services/queue-worker.ts)
- [apps/api/src/services/worker/crawl-logic.test.ts](apps/api/src/services/worker/crawl-logic.test.ts)
- [apps/api/src/services/worker/crawl-logic.ts](apps/api/src/services/worker/crawl-logic.ts)

</details>



The queue-worker service processes long-running asynchronous jobs that are not handled by the scrape-worker. It runs specialized worker loops that consume jobs from BullMQ queues for Deep Research analysis, LLMs.txt generation, and crawl finalization, as well as a monitoring scheduler for periodic URL checks.

For general scraping, crawling, and kickoff job processing, see [Scrape Worker and NuQ](#12.2). For LLM-based data extraction jobs, see [Extract Worker](#12.4). For billing and indexing jobs, see [Index Worker](#12.3).

## Service Overview

The queue-worker is a standalone Node.js service that runs independently from the API server. It consumes jobs from multiple specialized queues and processes them with resource monitoring and graceful shutdown capabilities.

**Service Entry Point**: `apps/api/src/services/queue-worker.ts` [apps/api/src/services/queue-worker.ts:1-35]()

Title: Queue Worker Process Architecture
```mermaid
graph TB
    subgraph "Queue Worker Process apps/api/src/services/queue-worker.ts"
        Entry["Service Entry Point main"]
        Init["initializeBlocklist + initializeEngineForcing"]
        Monitor["systemMonitor CPU/RAM checks"]
        Liveness["Express Server liveness endpoint"]
    end
    
    subgraph "Worker Loops"
        DRLoop["workerFun deepResearchQueue"]
        GenLoop["workerFun generateLlmsTxtQueue"]
        FinishLoop["crawlFinishWorker crawlFinishedQueue"]
        MonitorSched["Monitor Scheduler enqueueDueMonitorChecks"]
    end
    
    subgraph "External Systems"
        DRQ["{deepResearchQueue}"]
        GenQ["{generateLlmsTxtQueue}"]
        FinQ["crawlFinishedQueue NuQ"]
        Redis["Redis Connection getRedisConnection"]
    end
    
    Entry --> Init
    Init --> Monitor
    Init --> Liveness
    Init --> DRLoop
    Init --> GenLoop
    Init --> FinishLoop
    Init --> MonitorSched
    
    DRLoop --> DRQ
    GenLoop --> GenQ
    FinishLoop --> FinQ
    MonitorSched --> Redis
```

Sources: [apps/api/src/services/queue-worker.ts:1-35](), [apps/api/src/services/queue-service.ts:17-32]()

## Worker Loop Architecture

The queue-worker implements a pull-based job processing model with system resource awareness. Unlike traditional BullMQ workers that use automatic job polling, this service explicitly fetches jobs only when system resources are available.

### Main Worker Function

The `workerFun` function implements the core job processing loop for BullMQ queues [apps/api/src/services/queue-worker.ts:50-118]():

Title: workerFun Job Processing Sequence
```mermaid
sequenceDiagram
    participant Loop as workerFun apps/api/src/services/queue-worker.ts
    participant Monitor as systemMonitor apps/api/src/services/system-monitor.ts
    participant Worker as BullMQ Worker
    participant Processor as Job Processor processDeepResearchJobInternal

    loop While not shutting down
        Loop->>Monitor: acceptConnection()
        alt Resources unavailable
            Monitor-->>Loop: false
            Note over Loop: Sleep CANT_ACCEPT_CONNECTION_INTERVAL
        else Resources available
            Monitor-->>Loop: true
            Loop->>Worker: getNextJob(token)
            alt Job available
                Worker-->>Loop: job
                Loop->>Processor: processJobInternal(token, job)
                Note over Loop: Track in runningJobs Set
            else No job
                Worker-->>Loop: null
                Note over Loop: Sleep CONNECTION_MONITOR_INTERVAL
            end
        end
    end
```

Sources: [apps/api/src/services/queue-worker.ts:40-48](), [apps/api/src/services/queue-worker.ts:50-118]()

Key loop parameters:
- `jobLockExtendInterval`: Configured via `config.JOB_LOCK_EXTEND_INTERVAL` [apps/api/src/services/queue-worker.ts:40]()
- `jobLockExtensionTime`: Configured via `config.JOB_LOCK_EXTENSION_TIME` [apps/api/src/services/queue-worker.ts:41]()
- `cantAcceptConnectionInterval`: Configured via `config.CANT_ACCEPT_CONNECTION_INTERVAL` [apps/api/src/services/queue-worker.ts:43]()
- `connectionMonitorInterval`: Configured via `config.CONNECTION_MONITOR_INTERVAL` [apps/api/src/services/queue-worker.ts:44]()

### System Resource Monitoring

Before accepting each job, the worker checks system resources via `systemMonitor` [apps/api/src/services/queue-worker.ts:11](). If resources are constrained (high CPU or RAM), the worker enters a backoff state.

### Job Lock Management

Each job is acquired with a unique token used for lock operations. The worker extends the lock periodically via `job.extendLock(token, jobLockExtensionTime)` to prevent the job from being marked as stalled [apps/api/src/services/queue-worker.ts:64-65]().

Lock extension logic:
- **Deep Research**: [apps/api/src/services/queue-worker.ts:62-65]()
- **LLMs.txt**: [apps/api/src/services/queue-worker.ts:132-135]()

Sources: [apps/api/src/services/queue-worker.ts:40-65](), [apps/api/src/services/queue-worker.ts:132-135]()

## Deep Research Job Processing

Deep Research jobs perform autonomous web research by iteratively searching the web, scraping relevant pages, and synthesizing information using the `performDeepResearch` service [apps/api/src/services/queue-worker.ts:15]()].

| Entity | Role |
|--------|------|
| `processDeepResearchJobInternal` | Main entry point for the job in the worker [apps/api/src/services/queue-worker.ts:50-53]() |
| `performDeepResearch` | Service function that executes the research logic [apps/api/src/services/queue-worker.ts:15]() |
| `updateDeepResearch` | Function to update research status in Redis [apps/api/src/services/queue-worker.ts:14]() |

**Processing Flow**:
1. **Extend Lock**: Starts a `setInterval` to call `job.extendLock` periodically [apps/api/src/services/queue-worker.ts:62-65]().
2. **Execute**: Calls `performDeepResearch` with parameters like `query`, `maxDepth`, and `timeLimit` [apps/api/src/services/queue-worker.ts:72-85]().
3. **Completion**: If successful, calls `job.moveToCompleted` [apps/api/src/services/queue-worker.ts:88]().
4. **Failure Handling**: Catches errors, moves the job to failed state via `job.moveToFailed`, and updates Redis status to `failed` [apps/api/src/services/queue-worker.ts:100-114]().

Sources: [apps/api/src/services/queue-worker.ts:50-118](), [apps/api/src/lib/deep-research/deep-research-service.ts:28-210]()

## Generate LLMs.txt Job Processing

LLMs.txt generation jobs create structured documentation from websites in a format optimized for LLM consumption.

| Entity | Role |
|--------|------|
| `processGenerateLlmsTxtJobInternal` | Worker entry point for LLMs.txt jobs [apps/api/src/services/queue-worker.ts:120-123]() |
| `performGenerateLlmsTxt` | Core logic for generating the documentation [apps/api/src/services/queue-worker.ts:16]() |
| `updateGeneratedLlmsTxt` | Updates the status and generated text in Redis [apps/api/src/services/queue-worker.ts:17]() |

**Processing Flow**:
1. **Execute Service**: Calls `performGenerateLlmsTxt` with job data [apps/api/src/services/queue-worker.ts:138-147]().
2. **Handle Success**: Updates Redis with `generatedText` and `fullText` before completing the job [apps/api/src/services/queue-worker.ts:151-155]().
3. **Handle Failure**: Updates Redis with error message and moves job to failed state [apps/api/src/services/queue-worker.ts:158-166]().

Sources: [apps/api/src/services/queue-worker.ts:120-186]()

## Crawl Finish Job Processing

The crawl finish worker handles finalization of completed crawl jobs. Unlike BullMQ-based workers, this uses the NuQ system for reliable task processing.

Title: Crawl Finalization Flow
```mermaid
graph LR
    subgraph "crawlFinishWorker Loop apps/api/src/services/queue-worker.ts"
        Fetch["crawlFinishedQueue.getJob"]
        Process["processFinishCrawlJobInternal"]
        Finish["finishCrawlSuper apps/api/src/services/worker/crawl-logic.ts"]
    end
    
    subgraph "Logic apps/api/src/lib/crawl-redis.ts"
        GetCrawl["getCrawl"]
    end
    
    Fetch --> Process
    Process --> GetCrawl
    GetCrawl --> Finish
```

**Processing Flow**:
1. **NuQ Fetch**: Retrieves job from `crawlFinishedQueue` [apps/api/src/services/queue-worker.ts:188-189]().
2. **State Retrieval**: Uses `getCrawl` to fetch crawl state from Redis [apps/api/src/services/queue-worker.ts:24-24]().
3. **Finalization**: Calls `finishCrawlSuper` which handles webhooks, billing finalization, and final cleanup [apps/api/src/services/worker/crawl-logic.ts:23-23]().

Sources: [apps/api/src/services/queue-worker.ts:22-24](), [apps/api/src/services/queue-worker.ts:188-198]()

## Monitoring Services

The queue-worker also hosts the scheduler and runner for URL monitoring (scheduled scrapes).

- **Scheduler**: Runs `enqueueDueMonitorChecks` to find monitors that need execution [apps/api/src/services/queue-worker.ts:29-29]().
- **Runner**: Executes `processMonitorCheckJob` and `reconcileRunningMonitorChecks` to process monitoring checks [apps/api/src/services/queue-worker.ts:26-28]().
- **Queue Consumers**: Consumes monitor check jobs via `consumeMonitorCheckJobs` and `consumeMonitorSearchCheckJobs` [apps/api/src/services/queue-worker.ts:31-33]().

Sources: [apps/api/src/services/queue-worker.ts:26-34]()

## Liveness and Health Checks

The service exposes an HTTP endpoint for liveness checks and relies on internal monitoring routines (`systemMonitor`) to verify subsystem connectivity and resource health.

Sources: [apps/api/src/services/queue-worker.ts:11-11]()

## Graceful Shutdown

The service handles termination signals to ensure running jobs complete before the process exits, utilizing job tracking sets (`runningJobs`) and trace/logging cleanup routines (`shutdownTracing`, `shutdownPubSubLogging`).

Sources: [apps/api/src/services/queue-worker.ts:3-3](), [apps/api/src/services/queue-worker.ts:34-34](), [apps/api/src/services/queue-worker.ts:47-47]()

---

# Page: Scrape Worker and NuQ

# Scrape Worker and NuQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v0/crawl.ts](apps/api/src/controllers/v0/crawl.ts)
- [apps/api/src/controllers/v1/batch-scrape.ts](apps/api/src/controllers/v1/batch-scrape.ts)
- [apps/api/src/controllers/v1/crawl.ts](apps/api/src/controllers/v1/crawl.ts)
- [apps/api/src/controllers/v2/batch-scrape.ts](apps/api/src/controllers/v2/batch-scrape.ts)
- [apps/api/src/controllers/v2/crawl.ts](apps/api/src/controllers/v2/crawl.ts)
- [apps/api/src/harness.ts](apps/api/src/harness.ts)
- [apps/api/src/lib/crawl-redis.ts](apps/api/src/lib/crawl-redis.ts)
- [apps/api/src/lib/job-metrics.ts](apps/api/src/lib/job-metrics.ts)
- [apps/api/src/lib/node-runtime-metrics.test.ts](apps/api/src/lib/node-runtime-metrics.test.ts)
- [apps/api/src/lib/node-runtime-metrics.ts](apps/api/src/lib/node-runtime-metrics.ts)
- [apps/api/src/scraper/WebScraper/crawler.ts](apps/api/src/scraper/WebScraper/crawler.ts)
- [apps/api/src/scraper/WebScraper/sitemap.ts](apps/api/src/scraper/WebScraper/sitemap.ts)
- [apps/api/src/services/extract-worker.ts](apps/api/src/services/extract-worker.ts)
- [apps/api/src/services/worker/nuq-prefetch-worker.ts](apps/api/src/services/worker/nuq-prefetch-worker.ts)
- [apps/api/src/services/worker/nuq-reconciler-worker.ts](apps/api/src/services/worker/nuq-reconciler-worker.ts)
- [apps/api/src/services/worker/nuq-worker-runner.ts](apps/api/src/services/worker/nuq-worker-runner.ts)
- [apps/api/src/services/worker/nuq-worker.ts](apps/api/src/services/worker/nuq-worker.ts)
- [apps/api/src/services/worker/nuq.ts](apps/api/src/services/worker/nuq.ts)
- [apps/api/src/services/worker/scrape-worker.ts](apps/api/src/services/worker/scrape-worker.ts)
- [apps/nuq-postgres/nuq.sql](apps/nuq-postgres/nuq.sql)

</details>



## Purpose and Scope

The scrape worker (implemented via the NuQ system) is a high-performance background worker service responsible for executing web scraping, crawling, and kickoff jobs. It serves as the primary execution engine for Firecrawl's scraping requests, moving jobs from a queued state to completion by orchestrating the scraping pipeline and crawler logic.

This document details the scrape worker's implementation using the NuQ (Nu Queue) system, which provides a robust queuing architecture designed for high concurrency, transactional job processing, priority-based scheduling, and team-level concurrency management.

Sources: [apps/api/src/services/worker/nuq.ts:94-101](), [apps/api/src/services/worker/scrape-worker.ts:147-186]()

## Architecture and NuQ System

The scrape worker utilizes the `NuQ` class, a custom queue implementation that supports transactional job processing, priority-based scheduling, and team-level concurrency management [apps/api/src/services/worker/nuq.ts:94-101]().

### System Overview

```mermaid
graph TB
    subgraph "JobEntry"
        API["crawlController()"]
        QJ["queue-jobs.ts"]
    end

    subgraph "NuQBackend"
        PG["nuq.queue_scrape<br/>(nuq-postgres/nuq.sql)"]
        RMQ["RabbitMQ<br/>(nuq.ts)"]
    end

    subgraph "WorkerProcess"
        SW["scrape-worker.ts<br/>(processJob)"]
        Runner["nuq-worker-runner.ts"]
        WorkerMain["nuq-worker.ts"]
    end

    subgraph "ExecutionPipeline"
        Pipeline["runWebScraper.ts"]
        Crawler["WebCrawler.ts"]
        Billing["billScrapeJob()"]
    end

    API --> QJ
    QJ --> PG
    PG --> SW
    
    WorkerMain --> Runner
    Runner --> SW
    SW --> Pipeline
    SW --> Crawler
    SW --> Billing

    style PG fill:none
    style SW fill:none
```
**Sources**: [apps/api/src/controllers/v1/crawl.ts:43-170](), [apps/api/src/services/worker/nuq.ts:94-101](), [apps/api/src/services/worker/scrape-worker.ts:147-186](), [apps/nuq-postgres/nuq.sql:48-64]()

### NuQ Backend Implementation

The system is designed to be backend-agnostic, primarily using PostgreSQL for persistence and RabbitMQ for real-time job status notifications [apps/api/src/services/worker/nuq.ts:126-151]().

*   **PostgreSQL Backend**: Jobs are stored in the `nuq.queue_scrape` table. The system uses advanced PostgreSQL features like `FOR UPDATE SKIP LOCKED` for atomic job fetching and `pg_cron` for automated cleanup [apps/nuq-postgres/nuq.sql:48-64](), [apps/nuq-postgres/nuq.sql:124-126]().
*   **RabbitMQ Listener**: Used as a listener channel to provide real-time updates for "listenable" jobs, allowing the API to respond immediately upon job completion without constant polling [apps/api/src/services/worker/nuq.ts:126-151]().

Sources: [apps/api/src/services/worker/nuq.ts:126-151](), [apps/nuq-postgres/nuq.sql:48-64](), [apps/nuq-postgres/nuq.sql:124-126]()

## Job Processing Pipeline

The scrape worker processes jobs by calling internal handlers that act as the main orchestrator for different scrape modes (`single_urls`, `kickoff`, `sitemap`).

### Processing Logic Flow

```mermaid
sequenceDiagram
    participant Worker as scrape-worker.ts
    participant Redis as crawl-redis.ts
    participant Pipeline as runWebScraper.ts
    participant Billing as billScrapeJob
    participant Webhook as WebhookService

    Worker->>Redis: getCrawl(crawl_id)
    
    alt mode === "single_urls"
        Worker->>Pipeline: startWebScraperPipeline()
    else mode === "kickoff"
        Worker->>Worker: processKickoffJob()
    else mode === "sitemap"
        Worker->>Worker: processSitemapJob()
    end

    Worker->>Billing: billScrapeJob()
    Note over Billing: Calculates credits & bills team

    Worker->>Webhook: createWebhookSender()
    Worker->>Worker: logScrape()
```
**Sources**: [apps/api/src/lib/crawl-redis.ts:131-156](), [apps/api/src/services/worker/scrape-worker.ts:147-186]()

### Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `billScrapeJob` | [apps/api/src/services/worker/scrape-worker.ts:147]() | Resolves billing metadata, calculates credits, and bills the team. |
| `getCrawl` | [apps/api/src/lib/crawl-redis.ts:131]() | Retrieves stored crawl parameters from Redis for distributed jobs. |
| `getLinksFromSitemap` | [apps/api/src/scraper/WebScraper/sitemap.ts:24]() | Fetches and parses sitemaps to extract target URLs during crawls. |

Sources: [apps/api/src/lib/crawl-redis.ts:131-156](), [apps/api/src/scraper/WebScraper/sitemap.ts:24-47](), [apps/api/src/services/worker/scrape-worker.ts:147-186]()

## Prefetch, Router, and Reconciler Workers

NuQ employs specialized background helper worker processes to manage queue throughput, routing, and state consistency across large-scale crawls.

*   **Router (`nuq-router.ts`)**: Decides the target queue backend (`pg` or `fdb`) and groups crawl batches (`crawlGroup`, `resolveNewGroupBackend`) [apps/api/src/controllers/v1/crawl.ts:28-30]().
*   **Prefetch Worker (`nuq-prefetch-worker.ts`)**: Batches and warms up job queues to ensure workers never starve, interacting directly with optimized PostgreSQL partial indexes [apps/nuq-postgres/nuq.sql:72-74]().
*   **Reconciler Worker (`nuq-reconciler-worker.ts`)**: Cleans up stalled locks, handles timed-out backlogged items, and finalizes inconsistent crawl states.

Sources: [apps/api/src/controllers/v1/crawl.ts:28-30](), [apps/nuq-postgres/nuq.sql:72-74]()

## Crawl and Sitemap Logic

For crawl jobs, the worker interacts with `WebCrawler` and Redis to manage state and discover new URLs [apps/api/src/scraper/WebScraper/crawler.ts:62](), [apps/api/src/lib/crawl-redis.ts:45-79]().

*   **URL Discovery**: The worker uses `getLinksFromSitemap` to extract URLs from sitemap XML files, supporting standard and gzipped formats [apps/api/src/scraper/WebScraper/sitemap.ts:24-62]().
*   **Threat Protection**: During discovery, URLs are checked against threat policies. Blocked URLs are recorded in Redis via `recordThreatBlocked` [apps/api/src/lib/crawl-redis.ts:112-125]().
*   **State Management**: Redis tracks visited URLs and job completion status to ensure crawl integrity and prevent infinite loops [apps/api/src/lib/crawl-redis.ts:185-193]().

Sources: [apps/api/src/lib/crawl-redis.ts:45-125](), [apps/api/src/scraper/WebScraper/crawler.ts:62-146](), [apps/api/src/scraper/WebScraper/sitemap.ts:24-62]()

## Billing and Credit Management

The scrape worker is responsible for calculating and applying charges for every scraping operation via `billScrapeJob` [apps/api/src/services/worker/scrape-worker.ts:147]().

*   **Credit Calculation**: Costs are evaluated based on selected formats, required render engines, and metadata extraction overheads [apps/api/src/services/worker/scrape-worker.ts:175-186]().
*   **Keyless Tier**: Charges daily credit budgets against client IPs when requests are unauthenticated [apps/api/src/services/worker/scrape-worker.ts:190-192]().
*   **Autumn Integration**: The worker reports usage metrics to the billing layer through the autumn service bindings [apps/api/src/services/worker/scrape-worker.ts:41-43]().

Sources: [apps/api/src/services/worker/scrape-worker.ts:41-43](), [apps/api/src/services/worker/scrape-worker.ts:147-198]()

## Database Schema (NuQ)

The PostgreSQL backend for NuQ uses a dedicated schema `nuq` with optimized indexes for job fetching [apps/nuq-postgres/nuq.sql:34-75]().

| Table | Purpose |
| :--- | :--- |
| `nuq.queue_scrape` | Main job table storing job data, status, and metadata [apps/nuq-postgres/nuq.sql:48-64] |
| `nuq.queue_scrape_backlog` | Secondary table for jobs that are currently concurrency-limited [apps/nuq-postgres/nuq.sql:103-113] |

### Optimization Strategies
*   **Autovacuum Tuning**: The `nuq.queue_scrape` table utilizes aggressive autovacuum scale factors (`scale_factor = 0.01`) to handle high insertion and deletion churn [apps/nuq-postgres/nuq.sql:66-70]().
*   **Partial Indexes**: Indexes are filtered by `status = 'queued'` to guarantee that worker prefetch queries execute efficiently even as the dataset scales [apps/nuq-postgres/nuq.sql:72-74]().

Sources: [apps/nuq-postgres/nuq.sql:34-113]()

## Development and Testing

The `harness.ts` utility spins up multiple scrape worker instances locally, along with their dependencies (NuQ Postgres, RabbitMQ) [apps/api/src/harness.ts:43-64]().

*   **NuQ Workers**: Spawns a configurable number of worker loops (`NUQ_WORKER_COUNT`) across designated sequential ports [apps/api/src/harness.ts:117-121]().
*   **Process Supervision**: Manages child processes cleanly using `ChildProcess` maps and signal handlers (`restartSignal`) [apps/api/src/harness.ts:8-12]().

Sources: [apps/api/src/harness.ts:8-64](), [apps/api/src/harness.ts:117-121]()

---

# Page: Index Worker

# Index Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/index-cache.test.ts](apps/api/src/__tests__/snips/index-cache.test.ts)
- [apps/api/src/lib/gcs-jobs.ts](apps/api/src/lib/gcs-jobs.ts)
- [apps/api/src/lib/redis-pipeline.ts](apps/api/src/lib/redis-pipeline.ts)
- [apps/api/src/scraper/scrapeURL/engines/index/index.ts](apps/api/src/scraper/scrapeURL/engines/index/index.ts)
- [apps/api/src/services/index-cache.ts](apps/api/src/services/index-cache.ts)
- [apps/api/src/services/index.ts](apps/api/src/services/index.ts)
- [apps/api/src/services/indexing/index-worker.ts](apps/api/src/services/indexing/index-worker.ts)

</details>



The Index Worker is a background worker process responsible for managing system maintenance tasks, including billing operations, precrawl orchestration, and periodic synchronization of cached content and database records [apps/api/src/services/indexing/index-worker.ts:1-58](). It operates via a hybrid execution model combining BullMQ queue consumers and interval-based batch processing loops.

## Overview and Purpose

The index worker acts as a bridge between high-throughput scraping pipelines and persistent storage layers (PostgreSQL and Google Cloud Storage). Its primary responsibilities include:
1. **Billing Operations**: Processing team credit deductions and executing batch billing aggregation [apps/api/src/services/indexing/index-worker.ts:59-136]().
2. **Precrawl Orchestration**: Analyzing domain access patterns via database RPC functions to proactively populate the URL index cache [apps/api/src/services/indexing/index-worker.ts:139-568]().
3. **Periodic Data Synchronization**: Running interval-based background loops to flush batched index insertions, webhook events, and browser session activities [apps/api/src/services/indexing/index-worker.ts:723-770]().

Sources: [apps/api/src/services/indexing/index-worker.ts:1-58]()

## Architecture and Execution Loop

The index worker runs continuously as a standalone Node.js process [apps/api/src/services/indexing/index-worker.ts:1-18](). It initializes BullMQ workers for dedicated queues (`billing`, `precrawl`) and executes concurrent interval-based polling for auxiliary tasks.

```mermaid
graph TB
    subgraph "Execution Entry [index-worker.ts]"
        Entry["index-worker.ts<br/>Main Module"]
        Monitor["systemMonitor<br/>Resource Checks"]
    end
    
    subgraph "BullMQ Queue Consumers"
        BillingQueue["getBillingQueue()<br/>Queue"] --> BillingWorker["processBillingJobInternal()<br/>Job Processor"]
        PrecrawlQueue["getPrecrawlQueue()<br/>Queue"] --> PrecrawlWorker["processPrecrawlJob()<br/>Job Processor"]
    end
    
    subgraph "Interval Batch Processors"
        IndexTimer["setInterval 3000ms"] --> IndexProc["processIndexInsertJobs()<br/>Index Queue"]
        WebhookTimer["setInterval 15000ms"] --> WebhookProc["processWebhookInsertJobs()<br/>Webhook Queue"]
        OMCETimer["setInterval 5000ms"] --> OMCEProc["processOMCEJobs()<br/>OMCE Queue"]
        BrowserTimer["setInterval 10000ms"] --> BrowserProc["processBrowserSessionActivityJobs()"]
    end
    
    subgraph "Storage and State"
        Redis[("getRedisConnection()<br/>Redis / Dragonfly")]
        Supabase[("dbIndex / PostgreSQL<br/>Supabase RPC")]
        GCS[("saveIndexToGCS()<br/>Storage Bucket")]
    end
    
    Entry --> Monitor
    Entry --> BillingQueue
    Entry --> PrecrawlQueue
    BillingWorker --> Redis
    PrecrawlWorker --> Supabase
    IndexProc --> Supabase
    IndexProc --> GCS
```

Sources: [apps/api/src/services/indexing/index-worker.ts:1-58](), [apps/api/src/services/indexing/index-worker.ts:723-770]()

## Billing Worker Implementation

The billing subsystem processes credit deduction operations. It handles two distinct job types via `processBillingJobInternal` [apps/api/src/services/indexing/index-worker.ts:60-139]():

- **`process-batch`**: Triggers batch processing of all accumulated billing operations by invoking `processBillingBatch()` [apps/api/src/services/indexing/index-worker.ts:79-82]().
- **`bill_team`**: Extracts team credit usage, metadata, and exchange event IDs, then queues the operation using `queueBillingOperation()` for batched persistence [apps/api/src/services/indexing/index-worker.ts:83-124]().

To prevent long-running batch operations from timing out, the worker continuously extends job locks using `job.extendLock()` at configured intervals [apps/api/src/services/indexing/index-worker.ts:71-74]().

Sources: [apps/api/src/services/indexing/index-worker.ts:59-139]()

## Precrawl System

The precrawl system proactively identifies high-value domains and scrapes their top URLs to warm the search and index caches [apps/api/src/services/indexing/index-worker.ts:139-184]().

```mermaid
graph LR
    subgraph "Precrawl Pipeline [index-worker.ts]"
        Job["processPrecrawlJob()"]
        Domains["queryDomainsForPrecrawl()"]
        Urls["queryTopUrlsForDomain()"]
        Submit["_addScrapeJobToBullMQ()"]
    end

    subgraph "Database RPC [db/rpc.ts]"
        RPC1["query_domain_priority"]
        RPC2["query_top_urls_for_domain"]
    end

    Job --> Domains
    Domains --> RPC1
    RPC1 --> Urls
    Urls --> RPC2
    RPC2 --> Submit
    Submit -->|"BullMQ Job"| ScrapeQueue["Scrape Worker Queue"]
```

### Precrawl Workflow Details
1. **Domain Querying**: The worker queries domains using `queryDomainsForPrecrawl()`, filtering for priority scores above `4.0` and minimum event thresholds [apps/api/src/services/indexing/index-worker.ts:161-164]().
2. **URL Retrieval**: For each selected domain, `queryTopUrlsForDomain()` retrieves top candidate URLs [apps/api/src/services/indexing/index-worker.ts:25-26]().
3. **Scrape Dispatch**: Jobs are dispatched via `_addScrapeJobToBullMQ()` with pre-crawl flags enabled [apps/api/src/services/indexing/index-worker.ts:38]() to populate GCS storage and the PostgreSQL index table [apps/api/src/services/index.ts:116-167]().

Sources: [apps/api/src/services/indexing/index-worker.ts:139-184](), [apps/api/src/services/index.ts:116-167]()

## Periodic Synchronization and Caching

The worker executes regular polling loops to manage state synchronization across persistence layers:

- **Index Insertion Queue**: Processed every `3000ms` via `processIndexInsertJobs()` to commit indexed document metadata to Supabase [apps/api/src/services/indexing/index-worker.ts:21-24]().
- **Webhook Inserts**: Processed via `processWebhookInsertJobs()` [apps/api/src/services/indexing/index-worker.ts:29]().
- **OMCE Jobs**: Deduplicates domain metadata updates via `processOMCEJobs()` [apps/api/src/services/indexing/index-worker.ts:22-23]().
- **Browser Session Activity**: Reconciles active sessions via `reconcileBrowserSessions()` and `processBrowserSessionActivityJobs()` [apps/api/src/services/indexing/index-worker.ts:30-31]().

### Index Caching Layer
When documents are processed by `sendDocumentToIndex()`, cache validation keys are derived using `deriveIndexVariantKey()` [apps/api/src/scraper/scrapeURL/engines/index/index.ts:49-106]() based on URL hashes, device types, ad-blocking settings, and location parameters [apps/api/src/services/index-cache.ts:79-102](). Entries are filtered via `filterIndexEntries()` to match requested age windows and capabilities [apps/api/src/services/index-cache.ts:109-143]().

Sources: [apps/api/src/services/indexing/index-worker.ts:21-31](), [apps/api/src/scraper/scrapeURL/engines/index/index.ts:49-106](), [apps/api/src/services/index-cache.ts:79-143]()

## Monitoring, Tracing, and Configuration

### Observability
Execution spans are tracked using OpenTelemetry instrumentation:
- `precrawl.job`: Traces precrawl execution runs, tracking configuration budgets and target domain metrics [apps/api/src/services/indexing/index-worker.ts:176-184]().
- `firecrawl-index-save-to-gcs`: Records storage latency and retry counts when persisting index records to Google Cloud Storage [apps/api/src/services/index.ts:130-138]().

### Configuration Reference
The worker's operational parameters are governed by environment variables:

| Variable | Purpose | Code Reference |
| :--- | :--- | :--- |
| `WORKER_LOCK_DURATION` | BullMQ job lock acquisition duration | [apps/api/src/services/indexing/index-worker.ts:48]() |
| `PRECRAWL_TEAM_ID` | Default team identifier for precrawl job allocation | [apps/api/src/services/indexing/index-worker.ts:173]() |
| `INDEX_CACHE_REDIS_URL` | Connection string for the Dragonfly index cache instance | [apps/api/src/services/index-cache.ts:29]() |
| `GCS_INDEX_BUCKET_NAME` | Google Cloud Storage bucket for full-text index payloads | [apps/api/src/services/index.ts:46]() |

Sources: [apps/api/src/services/indexing/index-worker.ts:48-52](), [apps/api/src/services/index-cache.ts:29-37](), [apps/api/src/services/index.ts:46-52]()

---

# Page: Extract Worker

# Extract Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/harness.ts](apps/api/src/harness.ts)
- [apps/api/src/lib/extract/build-prompts.ts](apps/api/src/lib/extract/build-prompts.ts)
- [apps/api/src/lib/extract/config.ts](apps/api/src/lib/extract/config.ts)
- [apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.test.ts](apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.test.ts)
- [apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.ts](apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.ts)
- [apps/api/src/lib/extract/fire-0/llmExtract-f0.test.ts](apps/api/src/lib/extract/fire-0/llmExtract-f0.test.ts)
- [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts](apps/api/src/lib/extract/fire-0/llmExtract-f0.ts)
- [apps/api/src/lib/extract/fire-0/url-processor-f0.ts](apps/api/src/lib/extract/fire-0/url-processor-f0.ts)
- [apps/api/src/lib/job-metrics.ts](apps/api/src/lib/job-metrics.ts)
- [apps/api/src/services/extract-worker.ts](apps/api/src/services/extract-worker.ts)
- [apps/api/src/services/worker/nuq-prefetch-worker.ts](apps/api/src/services/worker/nuq-prefetch-worker.ts)
- [apps/api/src/services/worker/nuq-worker.ts](apps/api/src/services/worker/nuq-worker.ts)
- [apps/api/src/services/worker/nuq.ts](apps/api/src/services/worker/nuq.ts)
- [apps/nuq-postgres/nuq.sql](apps/nuq-postgres/nuq.sql)

</details>



## Purpose and Scope

The `extract-worker` is a specialized background process responsible for executing LLM-powered data extraction jobs. It processes requests that require transforming unstructured web content into structured JSON data according to user-defined schemas. Unlike standard scrape workers, the Extract Worker orchestrates a multi-step pipeline involving URL discovery via mapping services, content scraping, prompt rephrasing, and recursive LLM completions.

Sources: [apps/api/src/services/extract-worker.ts:27-126](), [apps/api/src/lib/extract/fire-0/extraction-service-f0.ts:1-50]()

---

## Architecture and Data Flow

The Extract Worker operates as a consumer in a distributed queue system, utilizing RabbitMQ for job delivery and Redis for state tracking and result persistence.

### High-Level Job Lifecycle
1. **Job Acquisition**: The worker consumes `ExtractJobData` from the RabbitMQ extraction queue [apps/api/src/services/extract-worker.ts:16-20]().
2. **Extraction Execution**: It triggers `performExtraction_F0` to process the payload against target URLs [apps/api/src/services/extract-worker.ts:57-62]().
3. **State Management**: Progress and final results are updated in Redis via `updateExtract` [apps/api/src/services/extract-worker.ts:65-71]().
4. **Result Delivery**: Upon completion or failure, webhooks are dispatched using `createWebhookSender` [apps/api/src/services/extract-worker.ts:39-44](), [apps/api/src/services/extract-worker.ts:73-78]().

### System Component Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Input["User_Extraction_Request"]
        LLM["LLM_Processing_And_Schema_Logic"]
        Queueing["Job_Queueing"]
        WorkerProc["Background_Worker_Execution"]
    end

    subgraph "Code_Entity_Space"
        Worker["apps/api/src/services/extract-worker.ts"]
        F0Service["apps/api/src/lib/extract/fire-0/extraction-service-f0.ts"]
        LLMEx["apps/api/src/lib/extract/fire-0/llmExtract-f0.ts"]
        ExQueue["apps/api/src/services/extract-queue.ts"]
    end

    Input --> Worker
    Worker --> ExQueue
    ExQueue --> F0Service
    F0Service --> LLMEx
    LLMEx --> LLM
    WorkerProc --> Worker
```
Sources: [apps/api/src/services/extract-worker.ts:27-126](), [apps/api/src/services/extract-queue.ts:16-20](), [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:1-25]()

---

## Extraction Pipeline & Prompt Building

The core logic handles schema normalization, token budgeting, and query optimization before interacting with language models.

### Schema Analysis and Normalization
Schemas are normalized using `normalizeSchema` to ensure strict typing and compatibility with structured output generators [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:44-92](). Additionally, `analyzeSchemaAndPrompt_F0` classifies queries into single-answer or multi-entity workflows [apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.ts:14-25]().

### Prompt Optimization
Prompt utilities in `build-prompts.ts` generate rephrased search queries (`buildRefrasedPrompt`) and pre-rerank context (`buildPreRerankPrompt`) to help the engine pinpoint relevant URLs [apps/api/src/lib/extract/build-prompts.ts:1-31]().

```mermaid
graph LR
    subgraph "Code_Pipeline"
        Prompt["buildRefrasedPrompt"] --> LLMGen["generateBasicCompletion_F0"]
        LLMGen --> MapResults["processUrl_F0"]
        MapResults --> TokenTrim["trimToTokenLimit_F0"]
    end
```
Sources: [apps/api/src/lib/extract/build-prompts.ts:1-31](), [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:107-174](), [apps/api/src/lib/extract/fire-0/url-processor-f0.ts:101-113]()

### Token Management & Trimming
To prevent event loop blocking when processing large inputs, `trimToTokenLimit_F0` enforces character-level pre-trimming (`MAX_CHARS_PER_TOKEN`) before running tokenization through `tiktoken` [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:105-174]().

Sources: [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:105-174]()

---

## Queue Management and Harness Integration

The extract worker relies on queue consumers and local harness orchestration.

### Queue Operations
- `processExtractJob`: Main message handler, wrapping execution in job duration timers and webhook notifications [apps/api/src/services/extract-worker.ts:27-126]().
- `processDLQJob`: Handles poisoned or crashed jobs from the Dead Letter Queue, updating extract records to failed status and logging telemetry [apps/api/src/services/extract-worker.ts:128-175]().

### Local Harness
In development environments managed by `harness.ts`, the `extractWorker` process is spawned alongside API and core scraper workers [apps/api/src/harness.ts:49-51]().

Sources: [apps/api/src/services/extract-worker.ts:27-175](), [apps/api/src/harness.ts:49-51]()

---

## Error Handling, Resilience, and Monitoring

The service exposes health and metrics interfaces via Express and integrates with OpenTelemetry tracing and Prometheus monitoring.

### Health and Metrics Endpoints
- `/health` and `/liveness`: Return `200 OK` for container orchestrators [apps/api/src/services/extract-worker.ts:181-186]().
- `/metrics`: Exposes Prometheus metrics via `register.metrics()` [apps/api/src/services/extract-worker.ts:187-189]().
- Job durations are tracked via the `jobDurationSeconds` histogram metric with `type: "extract"` [apps/api/src/lib/job-metrics.ts:3-8]().

### Graceful Shutdown
Upon receiving `SIGINT` or `SIGTERM`, the worker calls `shutdownExtractQueue`, `shutdownPubSubLogging`, and `shutdownTracing` before exiting [apps/api/src/services/extract-worker.ts:206-225]().

Sources: [apps/api/src/services/extract-worker.ts:181-225](), [apps/api/src/lib/job-metrics.ts:3-8]()

---

# Page: URL Monitoring Worker

# URL Monitoring Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/monitor.test.ts](apps/api/src/__tests__/snips/v2/monitor.test.ts)
- [apps/api/src/controllers/v2/monitor.ts](apps/api/src/controllers/v2/monitor.ts)
- [apps/api/src/lib/change-tracking-diff.ts](apps/api/src/lib/change-tracking-diff.ts)
- [apps/api/src/lib/gcs-monitoring.ts](apps/api/src/lib/gcs-monitoring.ts)
- [apps/api/src/scraper/scrapeURL/transformers/generateCompletions.test.ts](apps/api/src/scraper/scrapeURL/transformers/generateCompletions.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts)
- [apps/api/src/services/monitoring/diff-orchestrator.ts](apps/api/src/services/monitoring/diff-orchestrator.ts)
- [apps/api/src/services/monitoring/diff.test.ts](apps/api/src/services/monitoring/diff.test.ts)
- [apps/api/src/services/monitoring/diff.ts](apps/api/src/services/monitoring/diff.ts)
- [apps/api/src/services/monitoring/jitter.ts](apps/api/src/services/monitoring/jitter.ts)
- [apps/api/src/services/monitoring/judgeChange.telemetry.test.ts](apps/api/src/services/monitoring/judgeChange.telemetry.test.ts)
- [apps/api/src/services/monitoring/judgeChange.test.ts](apps/api/src/services/monitoring/judgeChange.test.ts)
- [apps/api/src/services/monitoring/judgeChange.ts](apps/api/src/services/monitoring/judgeChange.ts)
- [apps/api/src/services/monitoring/meaningful-monitoring.test.ts](apps/api/src/services/monitoring/meaningful-monitoring.test.ts)
- [apps/api/src/services/monitoring/page-events.ts](apps/api/src/services/monitoring/page-events.ts)
- [apps/api/src/services/monitoring/queue.test.ts](apps/api/src/services/monitoring/queue.test.ts)
- [apps/api/src/services/monitoring/queue.ts](apps/api/src/services/monitoring/queue.ts)
- [apps/api/src/services/monitoring/results.ts](apps/api/src/services/monitoring/results.ts)
- [apps/api/src/services/monitoring/runner.finalization.test.ts](apps/api/src/services/monitoring/runner.finalization.test.ts)
- [apps/api/src/services/monitoring/runner.progress.test.ts](apps/api/src/services/monitoring/runner.progress.test.ts)
- [apps/api/src/services/monitoring/runner.test.ts](apps/api/src/services/monitoring/runner.test.ts)
- [apps/api/src/services/monitoring/runner.ts](apps/api/src/services/monitoring/runner.ts)
- [apps/api/src/services/monitoring/scheduler.test.ts](apps/api/src/services/monitoring/scheduler.test.ts)
- [apps/api/src/services/monitoring/scheduler.ts](apps/api/src/services/monitoring/scheduler.ts)
- [apps/api/src/services/monitoring/search/billing.ts](apps/api/src/services/monitoring/search/billing.ts)
- [apps/api/src/services/monitoring/search/cost.test.ts](apps/api/src/services/monitoring/search/cost.test.ts)
- [apps/api/src/services/monitoring/search/cost.ts](apps/api/src/services/monitoring/search/cost.ts)
- [apps/api/src/services/monitoring/search/judge.test.ts](apps/api/src/services/monitoring/search/judge.test.ts)
- [apps/api/src/services/monitoring/search/judge.ts](apps/api/src/services/monitoring/search/judge.ts)
- [apps/api/src/services/monitoring/search/persist.test.ts](apps/api/src/services/monitoring/search/persist.test.ts)
- [apps/api/src/services/monitoring/search/persist.ts](apps/api/src/services/monitoring/search/persist.ts)
- [apps/api/src/services/monitoring/search/run-defenses.test.ts](apps/api/src/services/monitoring/search/run-defenses.test.ts)
- [apps/api/src/services/monitoring/search/run.test.ts](apps/api/src/services/monitoring/search/run.test.ts)
- [apps/api/src/services/monitoring/search/run.ts](apps/api/src/services/monitoring/search/run.ts)
- [apps/api/src/services/monitoring/search/tuning.ts](apps/api/src/services/monitoring/search/tuning.ts)
- [apps/api/src/services/monitoring/stale.ts](apps/api/src/services/monitoring/stale.ts)
- [apps/api/src/services/monitoring/store.finalization.test.ts](apps/api/src/services/monitoring/store.finalization.test.ts)
- [apps/api/src/services/monitoring/store.reservation.test.ts](apps/api/src/services/monitoring/store.reservation.test.ts)
- [apps/api/src/services/monitoring/store.test.ts](apps/api/src/services/monitoring/store.test.ts)
- [apps/api/src/services/monitoring/store.ts](apps/api/src/services/monitoring/store.ts)
- [apps/api/src/services/monitoring/types.ts](apps/api/src/services/monitoring/types.ts)
- [apps/api/src/services/notification/monitoring_email.ts](apps/api/src/services/notification/monitoring_email.ts)
- [apps/api/src/services/webhook/delivery.ts](apps/api/src/services/webhook/delivery.ts)
- [apps/api/src/services/webhook/index.ts](apps/api/src/services/webhook/index.ts)
- [apps/api/src/services/webhook/types.ts](apps/api/src/services/webhook/types.ts)

</details>



The URL Monitoring Worker is a specialized background task executor responsible for running scheduled monitoring checks. It manages the complete lifecycle of a "Monitor Check"—triggering target scrapes, crawls, or searches, comparing results against historical snapshots (`monitor_pages`) via diff computation, leveraging LLMs (`judgeChange.ts`) to judge whether changes are semantically meaningful based on user goals, and delivering payload events through webhooks, Slack, or email `[apps/api/src/services/monitoring/runner.ts:32-57]()`, `[apps/api/src/services/monitoring/results.ts:147-202]()`.

---

## System Overview

The monitoring execution loop operates as a distributed state machine traversing scheduling, execution, diff analysis, judgment, and reporting phases. It integrates with `scrape-worker` for web data retrieval while maintaining isolated database records in PostgreSQL via Drizzle `[apps/db/schema.ts]()` and ephemeral state tracking in Redis `[apps/api/src/services/monitoring/runner.ts:65-66]()`.

### Monitoring Lifecycle Data Flow

The following diagram maps high-level monitoring concepts to the underlying code entities responsible for processing checks.

**Diagram: Monitoring Lifecycle Data Flow and Code Entities**

```mermaid
graph TD
    subgraph "Scheduling_And_Triggering"
        RPC["monitoringClaimDueMonitors"] --> Sched["scheduler.ts:enqueueDueMonitorChecks"]
        Sched --> Queue["queue.ts:addMonitorCheckJob"]
    end

    subgraph "Execution_Phase"
        Queue --> Consumer["queue.ts:consumeChannel"]
        Consumer --> Runner["runner.ts:processMonitorCheck"]
        Runner --> ScrapeWorker["scrape-worker.ts:processJobInternal"]
        Runner --> SearchRunner["search/run.ts:runSearchTarget"]
    end

    subgraph "Analysis_And_Reporting"
        ScrapeWorker --> Recorder["results.ts:persistMonitorCheckError"]
        Recorder --> DiffOrch["diff-orchestrator.ts:computeAndPersistPageDiff"]
        DiffOrch --> Judge["judgeChange.ts:judgeChange"]
        SearchRunner --> SearchJudge["search/judge.ts:buildJudgePrompt"]
        
        Runner --> Webhook["webhook/index.ts:createWebhookSender"]
        Runner --> Email["notification/monitoring_email.ts:sendMonitoringEmailSummary"]
    end

    subgraph "Persistent_Storage"
        DB[("PostgreSQL")]
        GCS[("GCS")]
        Redis[("Redis")]
    end

    Runner -- "updates status" --> DB
    Recorder -- "upsertMonitorPage" --> DB
    DiffOrch -- "saveMonitorDiffArtifact" --> GCS
```
Sources: `[apps/api/src/services/monitoring/scheduler.ts:45-57]()`, `[apps/api/src/services/monitoring/runner.ts:32-57]()`, `[apps/api/src/services/monitoring/results.ts:77-123]()`

---

## Core Components

### Monitoring Runner (`runner.ts`)
The runner manages individual monitor check execution flows (`processMonitorCheck`):
*   **Target Resolution**: Transforms monitor targets into execution descriptors via `createMonitorTargetRun` `[apps/api/src/services/monitoring/runner.ts:147-168]()`.
*   **Search Handling**: Processes search-based monitoring targets inline using `runSearchTarget` `[apps/api/src/services/monitoring/runner.ts:74-74]()`.
*   **Scrape Dispatch**: Enqueues scrape tasks via `addScrapeJob` or `NuQ` routing logic `[apps/api/src/services/monitoring/runner.ts:7-12](), [apps/api/src/services/monitoring/runner.ts:25-25]()`.

### Search Monitoring Engine (`search/run.ts`)
A dedicated search execution pipeline evaluating SERPs:
*   **Deduplication**: Filters duplicate SERP candidates using `canonicalizeUrl` and `stableSerpFingerprint` `[apps/api/src/services/monitoring/search/run.ts:31-36]()`.
*   **Deep Mode Scraping**: Evaluates search matches against a user-defined prompt and goal utilizing `runSearchTarget` `[apps/api/src/services/monitoring/search/run.ts:74-74]()`.
*   **Concurrency Bounding**: Restricts inline fan-out with `mapWithConcurrency` `[apps/api/src/services/monitoring/search/run.ts:81-95]`.

### Result Recorder (`results.ts`)
Intercepts finished scrape jobs carrying `monitoring` metadata:
*   **Page Upserts**: Persists current scan state to `monitor_pages` via `upsertMonitorPage` `[apps/api/src/services/monitoring/results.ts:14-14]()`.
*   **Idempotency Claims**: Prevents duplicate webhook dispatches on job redeliveries utilizing `claimMonitorPageWebhook` backed by Redis `[apps/api/src/services/monitoring/results.ts:44-63]()`.

Sources: `[apps/api/src/services/monitoring/runner.ts:147-168](), [apps/api/src/services/monitoring/search/run.ts:31-95](), [apps/api/src/services/monitoring/results.ts:44-63]()`

---

## Change Judgment and AI Integration

The monitoring worker employs LLMs (`gemini-3.5-flash`) to analyze markdown diffs or structural JSON diffs against the user's specific `goal` `[apps/api/src/services/monitoring/judgeChange.ts:81-127]()`.

| Component / Function | Role / Schema | Code Reference |
| :--- | :--- | :--- |
| `judgeChange` | Evaluates page diffs for semantic relevance and returns a `JudgmentResult` | `[apps/api/src/services/monitoring/judgeChange.ts:72-77]()` |
| `buildJudgePrompt` | Constructs system and user prompts for search result evaluation | `[apps/api/src/services/monitoring/search/judge.ts:7-12]()` |
| `SearchVerdict` | Schema defining `relevant`, `alertAction`, `concept`, and `rationale` | `[apps/api/src/services/monitoring/search/run.ts:11-12]()` |
| `MeaningfulChangeEvent` | Structured array schema tracking `added`, `removed`, or `changed` entities | `[apps/api/src/services/monitoring/judgeChange.ts:65-70]()` |

Sources: `[apps/api/src/services/monitoring/judgeChange.ts:65-87](), [apps/api/src/services/monitoring/search/judge.ts:7-12]()`

---

## Credit Estimation and Billing Store

Monitoring costs are estimated prior to execution and reconciled against actual page metrics via the store layer.

| Billing Operation | Calculation Basis | Code Reference |
| :--- | :--- | :--- |
| `estimateMonitorCreditsPerRun` | Estimates base scrape, PDF pages, change tracking, and AI allowances | `[apps/api/src/services/monitoring/store.ts:202-217]()` |
| `calculateMonitorCheckActualCredits` | Computes final credits consumed based on recorded page runs | `[apps/api/src/services/monitoring/store.ts:40-41]()` |
| `hashMonitorUrl` | Generates a SHA-256 binary hash for URL lookups in `monitor_pages` | `[apps/api/src/services/monitoring/store.ts:46-48]()` |
| `bulkUpsertMonitorPages` | Batches persistence of check page states and diff artifacts | `[apps/api/src/services/monitoring/store.ts:39-40]()` |

Sources: `[apps/api/src/services/monitoring/store.ts:39-48](), [apps/api/src/services/monitoring/store.ts:202-217]()`

---

## Webhook Delivery and Notification Schema

The worker delivers notifications for individual pages and completed check summaries. The data structures map directly to webhook dispatch handlers.

### Webhook Schema Entity Mapping

**Diagram: Webhook Data Structures and Code Entities**

```mermaid
classDiagram
    class MonitorPagePayload {
        +boolean success
        +MonitorPageEntry[] data
        +string error
    }
    class MonitorPageEntry {
        +string monitorId
        +string checkId
        +string url
        +string status
        +boolean isMeaningful
        +PageJudgment judgment
        +object diff
    }
    class PageJudgment {
        +boolean meaningful
        +string confidence
        +string reason
        +MeaningfulChange[] meaningfulChanges
    }
    class MeaningfulChange {
        +string type
        +string before
        +string after
        +string reason
    }

    MonitorPagePayload --> MonitorPageEntry
    MonitorPageEntry --> PageJudgment
    PageJudgment --> MeaningfulChange
```
Sources: `[apps/api/src/services/monitoring/results.ts:147-199](), [apps/api/src/services/monitoring/judgeChange.ts:65-77]()`

---

## Stale Job Management

To prevent resource starvation from hanging tasks, the system implements a staleness detection and recovery mechanism `[apps/api/src/services/monitoring/stale.ts:54]()`.
*   **Stale Timeout Calculation**: `isMonitorCheckStale` evaluates whether a check has exceeded its threshold (1 hour for standard monitors, 10 minutes for search-only monitors) `[apps/api/src/services/monitoring/stale.ts:54]()`.
*   **Reaper Actions**: Stale checks are transitioned to a `failed` terminal status via `updateMonitorCheckIfStatus` and active locks are released `[apps/api/src/services/monitoring/scheduler.ts:182-210]()`.

Sources: `[apps/api/src/services/monitoring/stale.ts:54](), [apps/api/src/services/monitoring/scheduler.ts:182-210]()`

---

# Page: Development and Operations

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/audit-ci.jsonc](apps/api/audit-ci.jsonc)
- [apps/api/package.json](apps/api/package.json)
- [apps/api/pnpm-lock.yaml](apps/api/pnpm-lock.yaml)
- [apps/api/pnpm-workspace.yaml](apps/api/pnpm-workspace.yaml)
- [apps/js-sdk/firecrawl/audit-ci.jsonc](apps/js-sdk/firecrawl/audit-ci.jsonc)
- [apps/js-sdk/firecrawl/pnpm-lock.yaml](apps/js-sdk/firecrawl/pnpm-lock.yaml)
- [apps/js-sdk/firecrawl/pnpm-workspace.yaml](apps/js-sdk/firecrawl/pnpm-workspace.yaml)
- [apps/test-site/audit-ci.jsonc](apps/test-site/audit-ci.jsonc)
- [apps/test-site/package.json](apps/test-site/package.json)
- [apps/test-site/pnpm-lock.yaml](apps/test-site/pnpm-lock.yaml)
- [apps/test-site/pnpm-workspace.yaml](apps/test-site/pnpm-workspace.yaml)

</details>



This page provides a high-level guide for developers contributing to the Firecrawl codebase and operators managing self-hosted deployments. It covers the core development workflow, technology stack, testing infrastructure, CI/CD pipelines, observability systems, and integration options.

For step-by-step configuration and detailed subsystem guides, refer to the child pages:
- [Local Development Setup](#13.1)
- [Technology Stack](#13.2)
- [Testing](#13.3)
- [CI/CD Pipelines](#13.4)
- [Monitoring and Observability](#13.5)
- [Webhooks, Notifications, and Integrations](#13.6)
- [Examples, Skills, and CLI](#13.7)

---

## Local Development Setup

Local development revolves around Node.js [apps/api/package.json:7-11]() and `harness.ts` [apps/api/package.json:8](), which orchestrates the Express API server and background services alongside Docker Compose dependencies (Redis, PostgreSQL, Playwright microservice).

For a complete walkthrough of environment variables, database connections, and the harness runner, see [Local Development Setup](#13.1).

```mermaid
graph TB
    subgraph "Local Development Space"
        Harness["apps/api/src/harness.ts"]
        ApiServer["apps/api/src/index.ts"]
        Workers["Queue & Extraction Workers"]
    end

    subgraph "External Dependencies"
        Redis["Redis (Queue/Cache)"]
        Postgres["PostgreSQL / NuQ"]
        Playwright["Playwright Service"]
    end

    Harness -->|"Spawns"| ApiServer
    Harness -->|"Spawns"| Workers
    ApiServer -->|"REDIS_URL"| Redis
    ApiServer -->|"NUQ_DATABASE_URL"| Postgres
    ApiServer -->|"PLAYWRIGHT_MICROSERVICE_URL"| Playwright
```

Sources: [apps/api/package.json:7-11](), [apps/api/package.json:23-38]()

---

## Technology Stack

Firecrawl is built with a high-throughput TypeScript backend powered by Express 5.2.1 [apps/api/package.json:116](), BullMQ for distributed queueing [apps/api/package.json:106](), and native Rust bindings (`@mendable/firecrawl-rs`) for performance-critical text and rendering pipelines [apps/api/package.json:89]().

For a full breakdown of runtime versions, frameworks, and native dependencies, see [Technology Stack](#13.2).

```mermaid
graph LR
    subgraph "Natural Language Space"
        CoreRuntime["Core Runtime"]
        TaskQueue["Task Queue"]
        NativeEngine["Native Bindings"]
    end

    subgraph "Code Entity Space"
        Node["Node.js 22"]
        BullMQ["bullmq 5.56.7"]
        RustPkg["@mendable/firecrawl-rs"]
    end

    CoreRuntime --- Node
    TaskQueue --- BullMQ
    NativeEngine --- RustPkg
```

Sources: [apps/api/package.json:89,106](), [apps/api/Dockerfile:2]()

---

## Testing

Testing is organized into unit, integration, and end-to-end suites using **Vitest** [apps/api/package.json:71](). Specialized npm scripts handle isolated testing scopes such as local unauthenticated routes and versioned snippet testing (`test:snips`) [apps/api/package.json:17-21]().

For detailed test runner commands, helper utilities, and load testing instructions, see [Testing](#13.3).

Sources: [apps/api/package.json:17-21]()

---

## CI/CD Pipelines

Automated GitHub Actions workflows oversee dependency auditing [apps/api/audit-ci.jsonc:1-5](), test execution across various database and browser engines, container image publishing, and official SDK releases.

For comprehensive documentation on build pipelines and deployment workflows, see [CI/CD Pipelines](#13.4).

Sources: [apps/api/audit-ci.jsonc:1-5]()

---

## Monitoring and Observability

The platform incorporates error reporting, telemetry, and metrics export to maintain system health under high loads. Sentry handles error tracking, `prom-client` exports Prometheus metrics, and structured logs are managed via Winston [apps/api/package.json:137,152]().

For information on spans, custom metrics, and Zero-Downtime-Reindexing (ZDR) filtering, see [Monitoring and Observability](#13.5).

```mermaid
graph TD
    subgraph "Observability Subsystem"
        Sentry["Sentry Error Tracking"]
        Prometheus["prom-client Metrics"]
        Winston["winston Logging"]
    end

    subgraph "Code Entity Space"
        SentryNode["@sentry/node"]
        PromClient["prom-client"]
        WinstonLogger["winston"]
    end

    Sentry --> SentryNode
    Prometheus --> PromClient
    Winston --> WinstonLogger
```

Sources: [apps/api/package.json:137,152]()

---

## Webhooks, Notifications, and Integrations

Event-driven notifications support HMAC-authenticated webhooks, real-time WebSocket updates via `express-ws` [apps/api/package.json:117](), email delivery through Resend [apps/api/package.json:140](), and billing lifecycle updates via Autumn [apps/api/package.json:103]().

For webhook configuration specifics and SIEM logging integrations, see [Webhooks, Notifications, and Integrations](#13.6).

Sources: [apps/api/package.json:103,117,140]()

---

## Examples, Skills, and CLI

The repository includes a suite of usage examples, Kubernetes/Helm deployment templates, agent skill packs (`skills/`), and the `firecrawl-cli` tool.

For a comprehensive index of reference templates and workflow examples, see [Examples, Skills, and CLI](#13.7).

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SELF_HOST.md](SELF_HOST.md)
- [apps/api/src/__tests__/snips/v2/agent-effort.test.ts](apps/api/src/__tests__/snips/v2/agent-effort.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts](apps/api/src/controllers/v2/__tests__/agent-cancel.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-status.test.ts](apps/api/src/controllers/v2/__tests__/agent-status.test.ts)
- [apps/api/src/controllers/v2/agent-cancel.ts](apps/api/src/controllers/v2/agent-cancel.ts)
- [apps/api/src/controllers/v2/agent-status.ts](apps/api/src/controllers/v2/agent-status.ts)
- [apps/api/src/harness.ts](apps/api/src/harness.ts)
- [apps/api/src/lib/extract-v3-status.ts](apps/api/src/lib/extract-v3-status.ts)
- [apps/api/src/lib/job-metrics.ts](apps/api/src/lib/job-metrics.ts)
- [apps/api/src/services/extract-worker.ts](apps/api/src/services/extract-worker.ts)
- [apps/api/src/services/worker/nuq-prefetch-worker.ts](apps/api/src/services/worker/nuq-prefetch-worker.ts)
- [apps/api/src/services/worker/nuq-worker.ts](apps/api/src/services/worker/nuq-worker.ts)
- [apps/api/src/services/worker/nuq.ts](apps/api/src/services/worker/nuq.ts)
- [apps/nuq-postgres/nuq.sql](apps/nuq-postgres/nuq.sql)
- [apps/python-sdk/tests/test_agent_partial_types.py](apps/python-sdk/tests/test_agent_partial_types.py)
- [docker-compose.yaml](docker-compose.yaml)

</details>



This page provides a comprehensive guide for setting up a local Firecrawl development environment. It details containerized deployment using Docker Compose, native execution, the internal process orchestrator harness (`apps/api/src/harness.ts`), validation via tests or client scripts, and contributing guidelines.

---

## Prerequisites

Before starting local development, ensure your environment meets the dependency requirements:

| Dependency | Required Version / Tool | Purpose in Codebase |
|------------|-------------------------|---------------------|
| **Docker & Docker Compose** | Latest | Containerized execution of backing services and the API harness [docker-compose.yaml:1-216]() |
| **Node.js** | v22+ | Runtime for API, workers, and TypeScript compilation |
| **pnpm** | v11.4.0 | Monorepo package manager [`CONTRIBUTING.md:18-18`]() |
| **Rust** | Stable | Native bindings for HTML-to-markdown conversion [`apps/api/src/harness.ts:6-6`]() |
| **Redis / Valkey** | v7+ | Rate-limiting, BullMQ queuing, and state caching [`docker-compose.yaml:130-136`]() |
| **PostgreSQL** | v15+ (with `pg_crypto`, `pg_cron`) | Storage for NuQ job queue (`apps/nuq-postgres`) [`apps/nuq-postgres/nuq.sql:1-3`]() |

Sources: `[CONTRIBUTING.md:16-18]()`, `[apps/api/src/harness.ts:6-6]`, `[docker-compose.yaml:130-136]`, `[apps/nuq-postgres/nuq.sql:1-3]`

---

## Docker Compose Setup (Recommended)

Docker Compose (`docker-compose.yaml`) orchestrates the local stack, linking the API server, Playwright browser microservice, Redis cache, RabbitMQ broker, and Nuq PostgreSQL storage.

### Architecture Overview

```mermaid
graph TB
    subgraph "HostMachine"
        Port3002["localhost:3002<br/>(PORT)"]
        Port5432["localhost:5432<br/>(POSTGRES_PORT)"]
    end
    
    subgraph "DockerNetworkBackend"
        API["api<br/>(apps/api / harness.ts)<br/>Port: 3002"]
        Playwright["playwright-service<br/>(apps/playwright-service-ts)<br/>Port: 3000"]
        Redis["redis<br/>(redis:alpine)<br/>Port: 6379"]
        RabbitMQ["rabbitmq<br/>(rabbitmq:3-management)<br/>Port: 5672"]
        Postgres["nuq-postgres<br/>(apps/nuq-postgres)<br/>Port: 5432"]
        FDB["foundationdb<br/>(foundationdb:7.3.63)<br/>Experimental"]
        
        API -->|"PLAYWRIGHT_MICROSERVICE_URL"| Playwright
        API -->|"REDIS_URL"| Redis
        API -->|"NUQ_RABBITMQ_URL"| RabbitMQ
        API -->|"POSTGRES_HOST"| Postgres
        API -.->|"NUQ_BACKEND=fdb"| FDB
    end
    
    Port3002 -.->|"Maps to"| API
    Port5432 -.->|"Optional access"| Postgres
```

Sources: `[docker-compose.yaml:1-216]`, `[apps/api/src/harness.ts:1-1252]`

### Core Services Configuration

The root configuration defines several containerized components:

| Service Name | Build Context / Image | Role & Responsibilities | Resource Limits |
|--------------|-----------------------|-------------------------|-----------------|
| `api` | `apps/api` | Main API server, HTTP routing, and harness runner (`node dist/src/harness.js --start-docker`) | 4 CPU, 8GB RAM `[docker-compose.yaml:96-128]()` |
| `playwright-service` | `apps/playwright-service-ts` | Headless browser automation microservice via CDP | 2 CPU, 4GB RAM `[docker-compose.yaml:63-95]()` |
| `redis` | `redis:alpine` | Cache, session store, and BullMQ backing store | - `[docker-compose.yaml:130-146]()` |
| `rabbitmq` | `rabbitmq:3-management` | Message broker for asynchronous worker queues | - `[docker-compose.yaml:147-164]()` |
| `nuq-postgres` | `apps/nuq-postgres` | PostgreSQL instance initialized with `nuq.sql` schema and `pg_cron` | - `[docker-compose.yaml:165-192]`, `[apps/nuq-postgres/nuq.sql:1-34]` |
| `foundationdb` | `foundationdb:7.3.63` | Alternative experimental key-value queue backend (`NUQ_BACKEND=fdb`) | - `[docker-compose.yaml:193-210]()` |

Sources: `[docker-compose.yaml:62-210]`, `[apps/nuq-postgres/nuq.sql:1-34]`

---

## The Harness Test Runner (`harness.ts`)

In development, the API container executes `node dist/src/harness.js --start-docker` (`[docker-compose.yaml:123]()`). The harness (`apps/api/src/harness.ts`) acts as a local process supervisor that spawns, monitors, and terminates background worker subprocesses alongside the main API server.

### Process Management & Spawning Flow

```mermaid
graph TD
    Harness["harness.ts<br/>(Orchestrator)"] -->|"spawn"| API["index.ts<br/>(API Server)"]
    Harness -->|"spawn"| NuqWorker["nuq-worker.ts<br/>(Scrape Queue Worker)"]
    Harness -->|"spawn"| Prefetch["nuq-prefetch-worker.ts"]
    Harness -->|"spawn"| Reconciler["nuq-reconciler-worker.ts"]
    Harness -->|"spawn"| ExtractWorker["extract-worker.ts"]
    Harness -->|"spawn"| IndexWorker["index-worker.ts"]
    
    API -->|"Enqueues Jobs"| Redis["Redis / BullMQ"]
    NuqWorker -->|"Polls Queue"| Postgres["nuq-postgres"]
    ExtractWorker -->|"Consumes"| RabbitMQ["RabbitMQ"]
```

Sources: `[apps/api/src/harness.ts:43-64]`, `[CONTRIBUTING.md:39-53]`

### Running Tests via Harness

To run test suites with properly initialized dependencies, contributors use the harness script from `apps/api`:

```bash
# Run snippet integration tests
pnpm harness pnpm test:snips

# Run a specific Vitest file under harness supervision
pnpm harness pnpm exec vitest run path/to/test.ts
```

Sources: `[CONTRIBUTING.md:41-51]()`

---

## Native Setup (Alternative)

For developers modifying product code without full containerization:

1. **Install Dependencies:**
   Navigate to the monorepo root or `apps/api` and install packages via pnpm:
   ```bash
   pnpm install
   ```
   Sources: `[CONTRIBUTING.md:23-24]()`

2. **Start Backing Services:**
   Ensure local instances of Redis, PostgreSQL (with NuQ schema), and RabbitMQ are running and reachable via environment variables defined in `apps/api/.env`.

3. **Launch the API & Workers:**
   From `apps/api`:
   ```bash
   pnpm start
   ```
   This compiles TypeScript sources and starts the harness orchestrator.

Sources: `[CONTRIBUTING.md:20-28]`, `[SELF_HOST.md:14-18]`

---

## Environment Configuration

Create a local `.env` file at the project root or within `apps/api/` based on deployment requirements.

```bash
# Core Networking
PORT=3002
INTERNAL_PORT=3002
HOST=0.0.0.0
ENV=local

# Authentication & Security
USE_DB_AUTHENTICATION=false

# Backing Services
REDIS_URL=redis://redis:6379
POSTGRES_HOST=nuq-postgres
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=postgres
NUQ_RABBITMQ_URL=amqp://rabbitmq:5672

# Concurrency & Scaling
NUM_WORKERS_PER_QUEUE=8
CRAWL_CONCURRENT_REQUESTS=10
MAX_CONCURRENT_JOBS=5
BROWSER_POOL_SIZE=5
```

Sources: `[docker-compose.yaml:24-61]`, `[SELF_HOST.md:20-42]`

---

## Validation via Example Scripts

Validate your running local instance using client SDK examples:

### JavaScript/TypeScript SDK Example
```typescript
import { Firecrawl } from 'firecrawl';

const app = new Firecrawl({
  apiKey: 'local-test',
  apiUrl: 'http://localhost:3002'
});

const result = await app.scrape('https://docs.firecrawl.dev', { formats: ['markdown'] });
```
Sources: `[README.md:105-112]()`

### Python SDK Example
```python
from firecrawl import Firecrawl

app = Firecrawl(api_key="local-test", api_url="http://localhost:3002")
result = app.scrape("https://docs.firecrawl.dev", formats=["markdown"])
```
Sources: `[README.md:95-100]()`

---

## Contributing Guidelines

When contributing code changes to Firecrawl:
1. **Choose the Right Workflow:** Use the API harness and `apps/api/.env` for feature development; use root Docker Compose configuration for pure self-hosting evaluations.
2. **Make Focused Changes:** Keep pull requests scoped to a single feature or bug fix. Reproduce issues with a test case before editing source files.
3. **Verify Coverage:** Run snippet or unit tests via the harness (`pnpm harness pnpm test:snips`) before opening a pull request.
4. **Avoid Secrets:** Never commit raw API keys, production `.env` files, or local database dumps.

Sources: `[CONTRIBUTING.md:5-72]`, `[SELF_HOST.md:1-19]`

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/audit-ci.jsonc](apps/api/audit-ci.jsonc)
- [apps/api/native/Cargo.toml](apps/api/native/Cargo.toml)
- [apps/api/native/src/document.rs](apps/api/native/src/document.rs)
- [apps/api/native/src/lib.rs](apps/api/native/src/lib.rs)
- [apps/api/native/src/pdf.rs](apps/api/native/src/pdf.rs)
- [apps/api/package.json](apps/api/package.json)
- [apps/api/pnpm-lock.yaml](apps/api/pnpm-lock.yaml)
- [apps/api/pnpm-workspace.yaml](apps/api/pnpm-workspace.yaml)
- [apps/api/src/__tests__/snips/v1/webhook.test.ts](apps/api/src/__tests__/snips/v1/webhook.test.ts)
- [apps/api/src/__tests__/snips/v2/document-converter.test.ts](apps/api/src/__tests__/snips/v2/document-converter.test.ts)
- [apps/api/src/__tests__/snips/v2/parse.test.ts](apps/api/src/__tests__/snips/v2/parse.test.ts)
- [apps/api/src/__tests__/snips/v2/webhook.test.ts](apps/api/src/__tests__/snips/v2/webhook.test.ts)
- [apps/api/src/lib/engpicker.ts](apps/api/src/lib/engpicker.ts)
- [apps/api/src/lib/native-logging.ts](apps/api/src/lib/native-logging.ts)
- [apps/api/src/routes/exchange-blocklist.ts](apps/api/src/routes/exchange-blocklist.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/nativeBinding.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/nativeBinding.test.ts)
- [apps/api/tsconfig.json](apps/api/tsconfig.json)
- [apps/js-sdk/firecrawl/audit-ci.jsonc](apps/js-sdk/firecrawl/audit-ci.jsonc)
- [apps/js-sdk/firecrawl/pnpm-lock.yaml](apps/js-sdk/firecrawl/pnpm-lock.yaml)
- [apps/js-sdk/firecrawl/pnpm-workspace.yaml](apps/js-sdk/firecrawl/pnpm-workspace.yaml)
- [apps/test-site/audit-ci.jsonc](apps/test-site/audit-ci.jsonc)
- [apps/test-site/package.json](apps/test-site/package.json)
- [apps/test-site/pnpm-lock.yaml](apps/test-site/pnpm-lock.yaml)
- [apps/test-site/pnpm-workspace.yaml](apps/test-site/pnpm-workspace.yaml)

</details>



This document provides a comprehensive reference of core technologies, dependencies, frameworks, and libraries used throughout the Firecrawl codebase. It covers runtime requirements, major package versions, and the purpose of each technology category.

---

## Core Runtime Requirements

Firecrawl is built on **Node.js** with **TypeScript** as the primary programming language, utilizing a multi-language architecture for specialized tasks (Rust native modules via `@mendable/firecrawl-rs` for high-performance scraping and document processing logic).

| Component | Version Requirement | Notes |
|-----------|-------------------|-------|
| Node.js | `^22.19.1` | Target runtime environment [apps/api/package.json:59]() |
| TypeScript | `npm:@typescript/typescript6@6.0.2` / `typescript-7` | Primary language and compiler [apps/api/package.json:148-149]() |
| Rust | `Edition 2021` | Native performance modules via `@mendable/firecrawl-rs` [apps/api/native/Cargo.toml:4-5]() |
| Package Manager | `pnpm` | Workspace and dependency management [apps/api/pnpm-workspace.yaml:1]() |

The codebase uses **ES Modules** with TypeScript compilation. Development uses `tsx` for execution and `tsc-watch` for hot reloading, while production builds use the TypeScript compiler (`tsc`) directly [apps/api/package.json:7-15]().

Sources: [apps/api/package.json:59](), [apps/api/package.json:7-15](), [apps/api/package.json:148-149](), [apps/api/native/Cargo.toml:4-5](), [apps/api/pnpm-workspace.yaml:1]()

---

## Web Framework and API Layer

```mermaid
graph TB
    subgraph "API Server [apps/api/src/index.ts]"
        Express["express:5.2.1"]
        ExpressWS["express-ws:5.0.2"]
        BodyParser["body-parser:1.20.6"]
        CORS["cors:2.8.5"]
        ResponseTime["response-time:2.3.4"]
    end
    
    Express --> ExpressWS
    Express --> BodyParser
    Express --> CORS
    Express --> ResponseTime
    
    Zod["zod:4.1.12"]
    Autumn["autumn-js:1.2.55"]
    BullBoard["@bull-board/express:6.21.3"]
    
    Express --> Zod
    Express --> Autumn
    Express --> BullBoard
```

### Primary Framework

- **Express** (`5.2.1`): Core HTTP server framework handling all API routes [apps/api/package.json:116]().
- **express-ws** (`^5.0.2`): WebSocket endpoint support for real-time job status updates [apps/api/package.json:117]().
- **body-parser** (`^1.20.6`): Request body parsing middleware [apps/api/package.json:105]().

### Request Validation

- **Zod** (`4.1.12`): Runtime type validation and schema definition for all API endpoints [apps/api/package.json:155]().
- **ajv** (`^8.18.0`): JSON Schema validator used for extraction schemas and format validation [apps/api/package.json:99]().

### Middleware & Utilities

- **autumn-js** (`1.2.55`): Integration for billing and credit management [apps/api/package.json:103]().
- **@bull-board/express** (`^6.21.3`): Web UI for BullMQ queue monitoring and management [apps/api/package.json:83]().

Sources: [apps/api/package.json:83](), [apps/api/package.json:99](), [apps/api/package.json:103](), [apps/api/package.json:105](), [apps/api/package.json:116](), [apps/api/package.json:117](), [apps/api/package.json:155]()

---

## Queue and Job Processing

```mermaid
graph LR
    subgraph "Storage Layer"
        IORedis["ioredis:5.6.1"]
        FDB["foundationdb:2.0.1"]
    end

    BullMQ["bullmq:5.56.7"]
    Redlock["redlock:5.0.0-beta.2"]
    
    BullMQ --> IORedis
    
    subgraph "Workers [apps/api/package.json]"
        QW["queue-worker.js"]
        NW["nuq-worker.js"]
        EW["extract-worker.js"]
        IW["index-worker.js"]
        ZW["zdr-worker.js"]
    end
    
    BullMQ --> QW
    BullMQ --> NW
    BullMQ --> EW
    BullMQ --> IW
    BullMQ --> ZW
```

### Queue Management

- **BullMQ** (`^5.56.7`): Redis-backed job queue system used for distributed task processing [apps/api/package.json:106]().
- **ioredis** (`^5.6.1`): High-performance Redis client for state and queue management [apps/api/package.json:122]().

### Concurrency and State

- **redlock** (`5.0.0-beta.2`): Distributed locking for cache writes and resource synchronization [apps/api/package.json:139]().
- **async-mutex** (`^0.5.0`): In-process mutex for local concurrency limits [apps/api/package.json:102]().
- **rate-limiter-flexible** (`2.4.2`): Redis-backed rate limiting for API endpoint protection [apps/api/package.json:138]().
- **foundationdb** (`^2.0.1`): Key-value store used by workers for high-throughput job tracking [apps/api/package.json:118]().

Sources: [apps/api/package.json:23-40](), [apps/api/package.json:102](), [apps/api/package.json:106](), [apps/api/package.json:118](), [apps/api/package.json:122](), [apps/api/package.json:138](), [apps/api/package.json:139]()

---

## AI and LLM Integration

Firecrawl leverages the Vercel AI SDK to provide a unified interface for data extraction and autonomous research.

| Provider | Package | Version |
|----------|---------|---------|
| Unified SDK | `ai` | `6.0.86` [apps/api/package.json:98]() |
| OpenAI | `@ai-sdk/openai` | `3.0.124` [apps/api/package.json:80]() |
| Anthropic | `@ai-sdk/anthropic` | `^3.0.84` [apps/api/package.json:74]() |
| Google | `@ai-sdk/google` | `^3.0.29` [apps/api/package.json:77]() |
| Groq | `@ai-sdk/groq` | `^3.0.41` [apps/api/package.json:79]() |
| X.ai | `@ai-sdk/xai` | `^3.0.83` [apps/api/package.json:81]() |

**Supporting AI Libraries:**
- **@dqbd/tiktoken** (`^1.0.22`): Token counting for context window management [apps/api/package.json:85]().
- **jsonrepair** (`^3.14.0`): Cleaning and repairing malformed JSON strings from LLM outputs [apps/api/package.json:126]().
- **langsmith** (`^0.6.0`): LLM observability and tracing [apps/api/package.json:128]().

Sources: [apps/api/package.json:74-81](), [apps/api/package.json:85](), [apps/api/package.json:98](), [apps/api/package.json:126](), [apps/api/package.json:128]()

---

## Web Scraping and Content Processing

```mermaid
graph TB
    subgraph "Native Rust Pipeline [apps/api/native/Cargo.toml]"
        RustLib["firecrawl_rs<br/>(Cdylib Bindings)"]
        PdfInspector["pdf-inspector:1.21.0"]
        Kuchikiki["kuchikiki:0.8.2"]
        LolHtml["lol_html:2.6.0"]
    end
    
    subgraph "Parsing Engines"
        Cheerio["cheerio:1.0.0-rc.12"]
        JSDOM["jsdom:29.1.1"]
        PdfParse["pdf-parse:1.1.1"]
        Robots["robots-parser:3.0.1"]
    end
    
    Cheerio --> RustLib
    JSDOM --> RustLib
    PdfParse --> PdfInspector
```

### Native Rust Bindings (`@mendable/firecrawl-rs`)

- **kuchikiki** (`0.8.2`): HTML/XML parsing and DOM tree manipulation in Rust [apps/api/native/Cargo.toml:14]().
- **lol_html** (`2.6.0`): Fast streaming HTML rewriting and element extraction [apps/api/native/Cargo.toml:15]().
- **pdf-inspector** (`1.21.0`): PDF structure analysis and metadata inspection [apps/api/native/Cargo.toml:16]().
- **napi** (`3.0.0`): Rust N-API bindings connecting native functions to Node.js via `koffi` [apps/api/native/Cargo.toml:17]().

### Parsing and DOM

- **cheerio** (`^1.0.0-rc.12`): Lightweight HTML parsing and manipulation [apps/api/package.json:108]().
- **jsdom** (`^29.1.1`): Full DOM simulation for complex page interactions [apps/api/package.json:125]().
- **pdf-parse** (`^1.1.1`): Text extraction from PDF documents [apps/api/package.json:134]().
- **robots-parser** (`^3.0.1`): Compliance checking against `robots.txt` rules [apps/api/package.json:142]().

Sources: [apps/api/native/Cargo.toml:14-17](), [apps/api/package.json:108](), [apps/api/package.json:125](), [apps/api/package.json:134](), [apps/api/package.json:142]()

---

## Data Storage and Networking

### Databases & Persistence
- **PostgreSQL (`pg` ^8.16.3)**: Primary relational storage for user data and configurations [apps/api/package.json:135]().
- **Drizzle ORM (`drizzle-orm` 1.0.0-rc.3)**: Type-safe database client and query builder [apps/api/package.json:113]().
- **Google Cloud Storage (`@google-cloud/storage` ^7.21.0)**: Object storage for large scraping results and logs [apps/api/package.json:88]().
- **ClickHouse (`@clickhouse/client` ^1.8.1)**: Columnar database for high-volume analytics and logging [apps/api/package.json:84]().

### Networking
- **undici** (`7.30.0`): High-performance HTTP/1.1 and HTTP/2 client for Node.js [apps/api/package.json:150]().
- **axios** (`^1.20.0`): Promise-based HTTP client for external service integrations [apps/api/package.json:104]().
- **tough-cookie** (`^4.1.4`): RFC 6265 cookie management for session persistence during scraping [apps/api/package.json:146]().

Sources: [apps/api/package.json:84](), [apps/api/package.json:88](), [apps/api/package.json:104](), [apps/api/package.json:113](), [apps/api/package.json:135](), [apps/api/package.json:146](), [apps/api/package.json:150]()

---

## Development and Operations

### Monitoring & Observability
- **OpenTelemetry (`@opentelemetry/api` ^1.9.1)**: Distributed tracing and telemetry collection [apps/api/package.json:91]().
- **Prometheus (`prom-client` ^15.1.3)**: Custom metrics collection for performance monitoring [apps/api/package.json:137]().
- **Winston (`winston` ^3.14.2)**: Structured logging framework [apps/api/package.json:152]().

### Testing Infrastructure
- **Vitest (`vitest` ^4.1.11)**: Modern unit and integration test runner [apps/api/package.json:71]().
- **Supertest (`supertest` ^6.0.2)**: Integration testing for Express routes [apps/api/package.json:62]().

### Build & Tooling
- **esbuild** (`^0.28.1`): Extremely fast JavaScript bundler and minifier [apps/api/package.json:114]().
- **tsx** (`^4.20.3`): TypeScript execution engine for local development [apps/api/package.json:69]().
- **knip** (`^6.40.0`): Tool for finding unused files, dependencies, and exports [apps/api/package.json:65]().

Sources: [apps/api/package.json:62](), [apps/api/package.json:65](), [apps/api/package.json:69](), [apps/api/package.json:71](), [apps/api/package.json:91](), [apps/api/package.json:114](), [apps/api/package.json:137](), [apps/api/package.json:152]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/e2e_full_withAuth/index.test.ts](apps/api/src/__tests__/e2e_full_withAuth/index.test.ts)
- [apps/api/src/__tests__/e2e_map/v2_map.test.ts](apps/api/src/__tests__/e2e_map/v2_map.test.ts)
- [apps/api/src/__tests__/e2e_noAuth/index.test.ts](apps/api/src/__tests__/e2e_noAuth/index.test.ts)
- [apps/api/src/__tests__/e2e_v1_withAuth/index.test.ts](apps/api/src/__tests__/e2e_v1_withAuth/index.test.ts)
- [apps/api/src/__tests__/e2e_v1_withAuth_all_params/index.test.ts](apps/api/src/__tests__/e2e_v1_withAuth_all_params/index.test.ts)
- [apps/api/src/__tests__/e2e_withAuth/index.test.ts](apps/api/src/__tests__/e2e_withAuth/index.test.ts)
- [apps/api/src/__tests__/snips/lib.ts](apps/api/src/__tests__/snips/lib.ts)
- [apps/api/src/__tests__/snips/v1/billing.test.ts](apps/api/src/__tests__/snips/v1/billing.test.ts)
- [apps/api/src/__tests__/snips/v1/crawl.test.ts](apps/api/src/__tests__/snips/v1/crawl.test.ts)
- [apps/api/src/__tests__/snips/v2/billing.test.ts](apps/api/src/__tests__/snips/v2/billing.test.ts)
- [apps/api/src/__tests__/snips/v2/lib.ts](apps/api/src/__tests__/snips/v2/lib.ts)
- [apps/api/src/controllers/v0/admin/autumn-health.ts](apps/api/src/controllers/v0/admin/autumn-health.ts)
- [apps/api/src/controllers/v0/admin/check-fire-engine.ts](apps/api/src/controllers/v0/admin/check-fire-engine.ts)
- [apps/api/src/controllers/v1/credit-usage-historical.ts](apps/api/src/controllers/v1/credit-usage-historical.ts)
- [apps/api/src/controllers/v1/credit-usage.ts](apps/api/src/controllers/v1/credit-usage.ts)
- [apps/api/src/controllers/v1/token-usage-historical.ts](apps/api/src/controllers/v1/token-usage-historical.ts)
- [apps/api/src/controllers/v1/token-usage.ts](apps/api/src/controllers/v1/token-usage.ts)
- [apps/api/src/controllers/v2/credit-usage-historical.ts](apps/api/src/controllers/v2/credit-usage-historical.ts)
- [apps/api/src/controllers/v2/credit-usage.ts](apps/api/src/controllers/v2/credit-usage.ts)
- [apps/api/src/controllers/v2/token-usage-historical.ts](apps/api/src/controllers/v2/token-usage-historical.ts)
- [apps/api/src/controllers/v2/token-usage.ts](apps/api/src/controllers/v2/token-usage.ts)
- [apps/api/src/lib/entities.ts](apps/api/src/lib/entities.ts)
- [apps/api/src/lib/format-utils.ts](apps/api/src/lib/format-utils.ts)
- [apps/api/src/main/runWebScraper.ts](apps/api/src/main/runWebScraper.ts)
- [apps/api/src/services/autumn/__tests__/usage.test.ts](apps/api/src/services/autumn/__tests__/usage.test.ts)
- [apps/api/src/services/autumn/usage.ts](apps/api/src/services/autumn/usage.ts)

</details>



This page documents the testing infrastructure for the Firecrawl API server, including test suites (Vitest/Jest, snips e2e, unit tests, load testing), test infrastructure helpers, and continuous integration workflows.

## Overview

The Firecrawl codebase employs a multi-layered testing strategy consisting of:

- **Unit and Integration Tests**: Vitest- and Jest-based tests for individual components, database helpers, and API logic [apps/api/src/services/autumn/__tests__/usage.test.ts:1-83]().
- **End-to-End (E2E) Tests**: Full API workflow tests with and without authentication (`e2e_withAuth`, `e2e_noAuth`, `e2e_full_withAuth`), targeting local or test server instances [apps/api/src/__tests__/e2e_withAuth/index.test.ts:1-21](), [apps/api/src/__tests__/e2e_noAuth/index.test.ts:1-35]().
- **Snips Tests**: Integration tests validating documentation code examples and billing workflows [apps/api/src/__tests__/snips/v2/billing.test.ts:1-21]().
- **Load Tests**: Performance and stress testing using Artillery configurations.
- **Harness Runner**: A system for running tests across various infrastructure configurations (NuQ, database backends, etc.).

Sources: [apps/api/src/services/autumn/__tests__/usage.test.ts:1-83](), [apps/api/src/__tests__/e2e_withAuth/index.test.ts:1-21](), [apps/api/src/__tests__/e2e_noAuth/index.test.ts:1-35](), [apps/api/src/__tests__/snips/v2/billing.test.ts:1-21]()

---

## Test Frameworks and Dependencies

### Test Runners and Configuration
The project uses both **Vitest** (for newer services such as Autumn usage tests) and **Jest** (configured with TypeScript via `ts-jest` for API e2e suites). 

**Core Testing Dependencies:**
- `vitest` / `jest`: Test runners and assertion libraries.
- `supertest`: HTTP assertion library used for E2E tests [apps/api/src/__tests__/e2e_withAuth/index.test.ts:1]().
- `ts-jest`: TypeScript preprocessor for Jest.

Sources: [apps/api/src/services/autumn/__tests__/usage.test.ts:1-5](), [apps/api/src/__tests__/e2e_withAuth/index.test.ts:1-3]()

---

## Test Infrastructure and Harness Runner

Firecrawl uses a matrix-based testing approach in CI to ensure compatibility across different engines, database backends, and AI providers.

### Natural Language to Code Entity Mapping: CI Pipeline
This diagram bridges conceptual CI steps and harness configuration to the exact code entities and files executed during test runs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Setup["Setup Environment"]
        BuildNative["Build Native Modules"]
        RunTests["Execute Test Suites"]
    end

    subgraph "Code Entity Space"
        PnpmFetch["pnpm fetch"]
        NapiBuild["pnpm install (native/)"]
        JestRun["pnpm run test:prod"]
        VitestRun["pnpm vitest run"]
        UsageTest["apps/api/src/services/autumn/__tests__/usage.test.ts"]
        E2ETest["apps/api/src/__tests__/e2e_withAuth/index.test.ts"]
    end

    Setup --> PnpmFetch
    BuildNative --> NapiBuild
    RunTests --> JestRun
    RunTests --> VitestRun
    VitestRun --> UsageTest
    JestRun --> E2ETest

    style PnpmFetch stroke-dasharray: 5 5
    style UsageTest stroke-dasharray: 5 5
```
Sources: [.github/workflows/test-server.yml:1-154](), [apps/api/Dockerfile:106](), [apps/api/src/services/autumn/__tests__/usage.test.ts:1-10](), [apps/api/src/__tests__/e2e_withAuth/index.test.ts:1-20]()

---

## End-to-End (E2E) Testing Patterns

E2E tests use `supertest` to make HTTP requests against `TEST_URL` (defaulting to `http://127.0.0.1:3002`) [apps/api/src/__tests__/e2e_withAuth/index.test.ts:1-7]().

### Authentication Testing
Tests verify that routes are correctly protected when `config.USE_DB_AUTHENTICATION` is enabled or disabled [apps/api/src/__tests__/e2e_withAuth/index.test.ts:7-13](), [apps/api/src/__tests__/e2e_noAuth/index.test.ts:10-35]().

| Test Case | Method/Path | Expected | Source |
|-----------|-------------|----------|--------|
| No Auth Header | `POST /v0/scrape` | 401 | [apps/api/src/__tests__/e2e_withAuth/index.test.ts:24-27]() |
| Invalid API Key | `POST /v0/scrape` | 401 | [apps/api/src/__tests__/e2e_withAuth/index.test.ts:29-39]() |
| Valid API Key | `POST /v0/scrape` | 200 | [apps/api/src/__tests__/e2e_withAuth/index.test.ts:41-80]() |
| No-Auth Config Mode | `POST /v0/scrape` | 200 (No 401) | [apps/api/src/__tests__/e2e_noAuth/index.test.ts:45-49]() |

### API Version Coverage
- **v0**: Tests basic scraping, PDF support, and legacy crawl behaviors [apps/api/src/__tests__/e2e_withAuth/index.test.ts:23-131]().
- **v1**: Tests updated schemas, including `formats` (markdown, html) and structured metadata like `citation_author` for research papers [apps/api/src/__tests__/e2e_v1_withAuth/index.test.ts:34-176]().
- **v2**: Tests advanced mapping, extraction, and monitoring features via `apps/api/src/__tests__/snips/v2/lib.ts` [apps/api/src/__tests__/snips/v2/lib.ts:1-48]().

Sources: [apps/api/src/__tests__/e2e_withAuth/index.test.ts:1-160](), [apps/api/src/__tests__/e2e_v1_withAuth/index.test.ts:34-176](), [apps/api/src/__tests__/snips/v2/lib.ts:1-48](), [apps/api/src/__tests__/e2e_noAuth/index.test.ts:10-49]()

---

## Unit Testing and Code Snippets (Snips)

### Unit Tests (e.g., Autumn Billing & Usage)
Unit tests validate internal service modules with mocked dependencies. For instance, `apps/api/src/services/autumn/__tests__/usage.test.ts` exercises `getTeamBalance()`, `getTeamHistoricalUsage()`, and `getTeamHistoricalUsageByApiKey()` under various edge cases (such as Epoch millisecond conversions and subscription status filtering) [apps/api/src/services/autumn/__tests__/usage.test.ts:63-116]().

### Snips and `idmux` Dynamic Identities
The "snips" suite validates documentation examples and credit billing logic. It uses an `idmux` service helper to dynamically provision test API keys and team IDs with specific credit allocations [apps/api/src/__tests__/snips/lib.ts:95-140](), [apps/api/src/__tests__/snips/v2/billing.test.ts:21-30]().

### Natural Language to Code Entity Mapping: Test Execution & Billing Suite
This diagram associates natural language test actions with the concrete test files and functions responsible for execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        BillVerify["Verify Credit Billing Logic"]
        UsageTestRun["Test Usage & Balances"]
        E2EAuthTest["Test Request Authorization"]
    end

    subgraph "Code Entity Space"
        BillingTestFile["apps/api/src/__tests__/snips/v2/billing.test.ts"]
        UsageTestFile["apps/api/src/services/autumn/__tests__/usage.test.ts"]
        AuthTestFile["apps/api/src/__tests__/e2e_withAuth/index.test.ts"]
        GetTeamBalance["getTeamBalance()"]
        IdmuxFn["idmux()"]
    end

    BillVerify --> BillingTestFile
    BillingTestFile --> IdmuxFn
    UsageTestRun --> UsageTestFile
    UsageTestFile --> GetTeamBalance
    E2EAuthTest --> AuthTestFile

    style BillingTestFile stroke-dasharray: 5 5
    style UsageTestFile stroke-dasharray: 5 5
```
Sources: [apps/api/src/services/autumn/__tests__/usage.test.ts:63-120](), [apps/api/src/__tests__/snips/v2/billing.test.ts:21-40](), [apps/api/src/__tests__/snips/lib.ts:95-140](), [apps/api/src/__tests__/e2e_withAuth/index.test.ts:1-27]()

---

## Specialized Test Suites

### PDF Processing
Tests verify that the scraping engine correctly handles PDF files with and without explicit `.pdf` extensions [apps/api/src/__tests__/e2e_withAuth/index.test.ts:110-154](), checking extracted content against known reference strings [apps/api/src/__tests__/e2e_withAuth/index.test.ts:124-126]().

### Unsupported Sites
The system maintains lists of unsupported domains (e.g., social media platforms). Tests ensure requests to these sites return a `403` status with `UNSUPPORTED_SITE_MESSAGE` [apps/api/src/__tests__/e2e_v1_withAuth/index.test.ts:43-56]().

Sources: [apps/api/src/__tests__/e2e_withAuth/index.test.ts:110-154](), [apps/api/src/__tests__/e2e_v1_withAuth/index.test.ts:43-56]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/archive/publish-rust-sdk.yml](.github/archive/publish-rust-sdk.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/audit-ci-vuln-scan.mjs](.github/scripts/audit-ci-vuln-scan.mjs)
- [.github/scripts/audit-ci-vuln-scan.test.mjs](.github/scripts/audit-ci-vuln-scan.test.mjs)
- [.github/scripts/check_version_has_incremented.py](.github/scripts/check_version_has_incremented.py)
- [.github/scripts/eval_run.py](.github/scripts/eval_run.py)
- [.github/scripts/requirements.txt](.github/scripts/requirements.txt)
- [.github/scripts/resolve_api_image_version.py](.github/scripts/resolve_api_image_version.py)
- [.github/workflows/deploy-go-service.yaml](.github/workflows/deploy-go-service.yaml)
- [.github/workflows/deploy-image-staging.yml](.github/workflows/deploy-image-staging.yml)
- [.github/workflows/deploy-image.yml](.github/workflows/deploy-image.yml)
- [.github/workflows/deploy-nuq-postgres.yml](.github/workflows/deploy-nuq-postgres.yml)
- [.github/workflows/deploy-playwright.yml](.github/workflows/deploy-playwright.yml)
- [.github/workflows/deploy-redis.yml](.github/workflows/deploy-redis.yml)
- [.github/workflows/eval-prod.yml](.github/workflows/eval-prod.yml)
- [.github/workflows/ghcr-clean.yml](.github/workflows/ghcr-clean.yml)
- [.github/workflows/npm-audit-claude-remediation.yml](.github/workflows/npm-audit-claude-remediation.yml)
- [.github/workflows/npm-audit.yml](.github/workflows/npm-audit.yml)
- [.github/workflows/publish-js-sdk.yml](.github/workflows/publish-js-sdk.yml)
- [.github/workflows/publish-php-sdk.yml](.github/workflows/publish-php-sdk.yml)
- [.github/workflows/publish-python-sdk.yml](.github/workflows/publish-python-sdk.yml)
- [.github/workflows/test-ci-scripts.yml](.github/workflows/test-ci-scripts.yml)
- [.github/workflows/test-js-sdk.yml](.github/workflows/test-js-sdk.yml)
- [.github/workflows/test-php-sdk.yml](.github/workflows/test-php-sdk.yml)
- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/src/__tests__/snips/mocks/map-redirect.json](apps/api/src/__tests__/snips/mocks/map-redirect.json)
- [apps/php-sdk/.gitignore](apps/php-sdk/.gitignore)
- [apps/php-sdk/composer.json](apps/php-sdk/composer.json)
- [apps/php-sdk/phpstan.neon.dist](apps/php-sdk/phpstan.neon.dist)
- [apps/php-sdk/src/Client/FirecrawlHttpClient.php](apps/php-sdk/src/Client/FirecrawlHttpClient.php)
- [apps/php-sdk/src/Models/BrowserListResponse.php](apps/php-sdk/src/Models/BrowserListResponse.php)
- [apps/php-sdk/src/Models/SearchData.php](apps/php-sdk/src/Models/SearchData.php)
- [apps/test-suite/data/crawl.json](apps/test-suite/data/crawl.json)
- [apps/test-suite/data/scrape.json](apps/test-suite/data/scrape.json)

</details>



## Purpose and Scope

This document details the Continuous Integration and Continuous Deployment (CI/CD) pipelines utilized across the Firecrawl repository. Firecrawl relies on GitHub Actions workflows stored in `.github/workflows/` and automation scripts in `.github/scripts/` to automate multi-architecture Docker image compilation (`apps/api/Dockerfile`), container deployments to the GitHub Container Registry (GHCR), cross-language SDK version validation and publishing (JavaScript, Python, PHP), comprehensive security dependency audits (`npm-audit.yml`), and automated AI-driven vulnerability remediation (`npm-audit-claude-remediation.yml`).

---

## 1. Docker Image Build and Deployment Architecture

The API and service containers are compiled and published using dedicated GitHub Actions workflows. The primary production pipeline (`deploy-image.yml`) triggers on pushes to `main` affecting `apps/api/**`, whereas staging images are deployed via manual workflow dispatches (`deploy-image-staging.yml`).

### Container Build Pipeline (`apps/api/Dockerfile`)
The API Dockerfile uses a multi-stage build pattern (`base`, `go-build`, `build`, `runtime`) to optimize image size, compile native Rust modules, and build Go shared libraries [apps/api/Dockerfile:1-106]():
1. **`go-build`**: Compiles `sharedLibs/go-html-to-md/html-to-markdown.go` into a C-shared library (`libhtml-to-markdown.so`) using Go 1.26 [apps/api/Dockerfile:11-17]().
2. **`base`**: Initializes Node.js 22-slim with `pnpm` version `11.4.0` via corepack [apps/api/Dockerfile:2-8]().
3. **`build`**: Installs system utilities, Apple FoundationDB client libraries (`foundationdb-clients_7.3.63`) for transactional layer support, Rustup/Cargo toolchains, and runs `pnpm install --frozen-lockfile` with mount caching for cargo registry, pnpm store, and native targets [apps/api/Dockerfile:22-58](). It compiles TypeScript sources into `dist/` and writes the build SHA to `BUILD_SHA` [apps/api/Dockerfile:63-67]().
4. **`runtime`**: Strips development dependencies (`pnpm prune --prod --ignore-scripts`), copies compiled artifacts, runtime assets, FoundationDB clients, and exposes port `8080` with entrypoint `node dist/src/harness.js --start-docker` [apps/api/Dockerfile:70-106]().

### Workflow Execution Flow (`deploy-image.yml`)
The workflow operates in three sequential jobs: `version`, `build`, and `publish` [.github/workflows/deploy-image.yml:30-194]():
* **`version`**: Executes `.github/scripts/resolve_api_image_version.py` to evaluate git tags, bump versions based on inputs (`patch` or `minor`), and output semantic version variables [.github/workflows/deploy-image.yml:31-63]().
* **`build`**: Matrixes across `linux/amd64` and `linux/arm64` architectures using Blacksmith runners (`blacksmith-4vcpu-ubuntu-2404` and `blacksmith-4vcpu-ubuntu-2404-arm`). It utilizes `useblacksmith/build-push-action` to build and push platform-specific images with registry caching (`buildcache-<platform>`) [.github/workflows/deploy-image.yml:64-105](). Post-push verification steps pull the image and validate `FIRECRAWL_BUILD_SHA` and artifact integrity [.github/workflows/deploy-image.yml:106-126]().
* **`publish`**: Creates immutable git tags if absent, and uses `docker buildx imagetools create` to generate and push multi-architecture manifests linking `linux/amd64` and `linux/arm64` under tags such as `:latest`, `:version`, and `:production` [.github/workflows/deploy-image.yml:127-194]().

```mermaid
title "API Image Build and Release Architecture"
graph TD
    A["Push to main branch (apps/api/**)"] --> B["[github/workflows/deploy-image.yml] job:version"]
    B --> C["[resolve_api_image_version.py]"]
    C --> D["[github/workflows/deploy-image.yml] job:build"]
    D --> E["[apps/api/Dockerfile] multi-stage build"]
    E --> F["go-build: libhtml-to-markdown.so"]
    E --> G["build: Rust native & pnpm install"]
    E --> H["runtime: Node.js harness"]
    H --> I["Push Platform Images (GHCR)"]
    I --> J["[github/workflows/deploy-image.yml] job:publish"]
    J --> K["docker buildx imagetools create (Multi-Arch Manifest)"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/deploy-image.yml:1-194](), [apps/api/Dockerfile:1-106](), [.github/scripts/resolve_api_image_version.py:1-40]()

---

## 2. SDK Publication Pipelines

Firecrawl maintains official SDKs for multiple languages. Each language has dedicated workflows that verify whether local package versions exceed published registry versions before executing builds and publishing.

### JavaScript SDK Publishing (`publish-js-sdk.yml`)
* **Triggers**: Pushes to `main` modifying `apps/js-sdk/firecrawl/package.json` [/.github/workflows/publish-js-sdk.yml:1-10]().
* **Steps**: Installs pnpm 10, sets up Node.js 24, builds the package, and publishes multiple scoped and unscoped variants (`@mendable/firecrawl-js`, `@mendable/firecrawl`, and `firecrawl`) to the npm registry [/.github/workflows/publish-js-sdk.yml:19-44]().

### Python SDK Publishing (`publish-python-sdk.yml`)
* **Triggers**: Pushes to `main` under `apps/python-sdk/**` [/.github/workflows/publish-python-sdk.yml:1-9]().
* **Version Check**: Invokes `.github/scripts/check_version_has_incremented.py python ./apps/python-sdk/firecrawl firecrawl-py` to check PyPI vs local version strings [/.github/workflows/publish-python-sdk.yml:32-37]().
* **Publishing**: If `VERSION_INCREMENTED == 'true'`, builds distributions using Python's `build` module and uploads via `twine` for both `firecrawl-py` and `firecrawl` packages [/.github/workflows/publish-python-sdk.yml:38-50]().

### PHP SDK Publishing (`publish-php-sdk.yml`)
* **Triggers**: Workflow dispatch or pushes to `main` affecting `apps/php-sdk/**` [/.github/workflows/publish-php-sdk.yml:1-11]().
* **Version Gate**: Evaluates `apps/php-sdk/src/Version.php` via `check_version_has_incremented.py` [/.github/workflows/publish-php-sdk.yml:30-35]().
* **Subtree Split**: Uses `git subtree split` to isolate `apps/php-sdk` into a dedicated repository branch (`php-sdk-split`), force pushes to `firecrawl/firecrawl-php.git`, tags the release matching `SDK_VERSION`, and notifies Packagist via REST API [/.github/workflows/publish-php-sdk.yml:53-93]().

Sources: [.github/workflows/publish-js-sdk.yml:1-44](), [.github/workflows/publish-python-sdk.yml:1-51](), [.github/workflows/publish-php-sdk.yml:1-93](), [.github/scripts/check_version_has_incremented.py:1-45]()

---

## 3. Dependency Auditing and AI Remediation

Security posture is maintained through scheduled and pull-request-driven audit workflows that scan workspace dependencies and invoke automated code-action remediations if vulnerabilities surface.

### NPM Package Auditing (`npm-audit.yml`)
* **Triggers**: Pull requests, daily cron schedule (`0 17 * * *`), or manual dispatch [.github/workflows/npm-audit.yml:1-10]().
* **Execution**: Runs `pnpm dlx audit-ci@^7` across multiple sub-directories (`apps/api`, `apps/playwright-service-ts`, `apps/js-sdk`, `apps/js-sdk/firecrawl`, and `apps/test-site`) using their respective `audit-ci.jsonc` configuration files [.github/workflows/npm-audit.yml:28-62]().
* **Reporting**: Aggregates exit codes and extracts vulnerable advisory summaries in job summaries [.github/workflows/npm-audit.yml:63-101]().

### Claude Code Remediation Workflow (`npm-audit-claude-remediation.yml`)
When `npm-audit.yml` fails on the default branch or via manual trigger, `npm-audit-claude-remediation.yml` automatically invokes an AI remediation pipeline [.github/workflows/npm-audit-claude-remediation.yml:1-25]():
1. **Scanning**: Executes `.github/scripts/audit-ci-vuln-scan.mjs` on the default branch to identify uncovered audit vulnerabilities and generate a structured prompt [.github/workflows/npm-audit-claude-remediation.yml:45-51]().
2. **Remediation Action**: If uncovered vulnerabilities exist, runs `anthropics/claude-code-action` (`@v1`) with allowed tools (pnpm, npm, git, gh) to patch dependencies and update lockfiles [.github/workflows/npm-audit-claude-remediation.yml:57-69]().
3. **PR Enforcement**: Automatically discovers the pull request created by Claude, attaches the `audit-ci-remediation` label, updates PR bodies with vulnerability tracking markers, requests reviews from designated maintainers (`abimaelmartell`, `mogery`), and posts notifications to Slack via webhook [.github/workflows/npm-audit-claude-remediation.yml:70-154]().

```mermaid
title "Dependency Audit and AI Remediation Pipeline"
graph TD
    A["Scheduled Cron / PR / Workflow Dispatch"] --> B["[github/workflows/npm-audit.yml]"]
    B --> C["audit-ci executed across workspaces (apps/api, apps/js-sdk, etc.)"]
    C -->|Failure on Default Branch| D["[github/workflows/npm-audit-claude-remediation.yml]"]
    D --> E["[audit-ci-vuln-scan.mjs] scans uncovered vulnerabilities"]
    E --> F["[anthropics/claude-code-action] generates patch PR"]
    F --> G["gh pr edit (Add audit-ci-remediation label & reviewers)"]
    G --> H["Slack Webhook Notification"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/npm-audit.yml:1-101](), [.github/workflows/npm-audit-claude-remediation.yml:1-154](), [.github/scripts/audit-ci-vuln-scan.mjs:1-50]()

---

# Page: Monitoring and Observability

# Monitoring and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v0/admin/metrics.ts](apps/api/src/controllers/v0/admin/metrics.ts)
- [apps/api/src/controllers/v2/keyless-eligibility.ts](apps/api/src/controllers/v2/keyless-eligibility.ts)
- [apps/api/src/db/connection.test.ts](apps/api/src/db/connection.test.ts)
- [apps/api/src/db/connection.ts](apps/api/src/db/connection.ts)
- [apps/api/src/db/pool-profiles.ts](apps/api/src/db/pool-profiles.ts)
- [apps/api/src/lib/__tests__/keyless-prompt-analytics.test.ts](apps/api/src/lib/__tests__/keyless-prompt-analytics.test.ts)
- [apps/api/src/lib/admin-integration-integrations-proxy.ts](apps/api/src/lib/admin-integration-integrations-proxy.ts)
- [apps/api/src/lib/keyless-prompt-analytics.ts](apps/api/src/lib/keyless-prompt-analytics.ts)
- [apps/api/src/routes/admin.ts](apps/api/src/routes/admin.ts)
- [apps/api/src/scraper/WebScraper/utils/ENGINE_FORCING.md](apps/api/src/scraper/WebScraper/utils/ENGINE_FORCING.md)
- [apps/api/src/services/ab-test-comparison.ts](apps/api/src/services/ab-test-comparison.ts)
- [apps/api/src/services/ab-test.ts](apps/api/src/services/ab-test.ts)
- [apps/api/src/services/posthog-capture.test.ts](apps/api/src/services/posthog-capture.test.ts)
- [apps/api/src/services/posthog-capture.ts](apps/api/src/services/posthog-capture.ts)
- [apps/api/src/services/posthog.ts](apps/api/src/services/posthog.ts)
- [apps/api/src/services/webhook/config.ts](apps/api/src/services/webhook/config.ts)

</details>



This page documents the monitoring, observability, metrics collection, analytics, and A/B testing infrastructure in Firecrawl. It covers Prometheus metrics endpoints, database pool monitoring, Sentry error tracking with Zero Data Retention (ZDR) filtering, PostHog product telemetry, and staging A/B testing pipelines.

## Admin and Prometheus Metrics

Firecrawl exposes operational and resource metrics via authenticated admin endpoints protected by `config.BULL_AUTH_KEY` [apps/api/src/routes/admin.ts:31-79](). Metrics are exported in Prometheus text format.

### Metrics Controllers and Data Sources
The primary metrics controller (`metricsController`) aggregates queue sizes, concurrency limits, local NUQ metrics, concurrency semaphores, and database pool gauges [apps/api/src/controllers/v0/admin/metrics.ts:9-48]().

- **`metricsController`**: GET `/admin/:authKey/metrics` [apps/api/src/routes/admin.ts:60](). Computes total job counts across Redis concurrency limit queues (`concurrency-limit-queues`), gathers team counts, and appends NUQ and database pool stats [apps/api/src/controllers/v0/admin/metrics.ts:9-48]().
- **`nuqMetricsController`**: GET `/admin/:authKey/nuq-metrics` [apps/api/src/routes/admin.ts:62](). Retrieves metrics directly from `scrapeQueue` [apps/api/src/controllers/v0/admin/metrics.ts:50-52]().
- **`nuqFdbMetricsController`**: GET `/admin/:authKey/nuq-fdb-metrics` [apps/api/src/routes/admin.ts:64](). Retrieves FoundationDB-backed NUQ metrics via `nuqFdbGetMetrics` [apps/api/src/controllers/v0/admin/metrics.ts:54-56]().

### Database Pool Metrics
The database connection manager tracks pool health across all configured database instances (`main`, `replica`, `index`) [apps/api/src/db/connection.ts:15-185](). The `getDbPoolMetrics()` function generates Prometheus gauges for waiting, idle, total, max, and min connections per application name [apps/api/src/db/connection.ts:112-159](). Pool sizing and warm-up routines are managed by `resolveDbPoolOptions` and `keepPoolWarm` [apps/api/src/db/pool-profiles.ts:105-185]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        API["API Server Process"]
        DBPools["Database Connection Pools"]
        MetricsRoute["Admin Metrics Endpoint"]
    end

    subgraph "Code Entity Space"
        AdminRouter["adminRouter<br/>apps/api/src/routes/admin.ts"]
        MetricsCtrl["metricsController<br/>apps/api/src/controllers/v0/admin/metrics.ts"]
        DbMetrics["getDbPoolMetrics<br/>apps/api/src/db/connection.ts"]
        Semaphore["teamConcurrencySemaphore.getMetrics<br/>apps/api/src/services/worker/team-semaphore.ts"]
    end

    API --> AdminRouter
    AdminRouter -- "GET /admin/:key/metrics" --> MetricsCtrl
    MetricsCtrl --> DbMetrics
    MetricsCtrl --> Semaphore
    DBPools --> DbMetrics
```
Sources: [apps/api/src/routes/admin.ts:31-79](), [apps/api/src/controllers/v0/admin/metrics.ts:9-48](), [apps/api/src/db/connection.ts:112-159](), [apps/api/src/db/pool-profiles.ts:105-185]()

---

## Error Tracking and ZDR Filtering

Firecrawl integrates Sentry for centralized exception tracking, applying strict privacy controls and operational noise suppression.

### Zero Data Retention (ZDR) Filtering
When requests carry `zeroDataRetention` flags or scopes, exceptions are intercepted and suppressed to prevent sensitive payload contents from reaching Sentry.
- **`captureExceptionWithZdrCheck`**: Checks ZDR status before dispatching errors to Sentry [apps/api/src/services/sentry.ts:172-192]().
- **`applyZdrScope`**: Enforces ZDR tags on active Sentry transaction scopes [apps/api/src/services/sentry.ts:194-202]().

### Exception Filtering
Operational errors and Transportable Errors are ignored to reduce Sentry alert fatigue:
- Scrape and map timeouts (`SCRAPE_TIMEOUT`, `MAP_TIMEOUT`) [apps/api/src/services/sentry.ts:44-45]()
- ZDR violations (`SCRAPE_ZDR_VIOLATION_ERROR`) [apps/api/src/services/sentry.ts:35]()
- Rate limits and queue full errors (`QueueFullError`) [apps/api/src/services/sentry.ts:85-87]()
- Explicit job cancellations (`JobCancelledError`) [apps/api/src/services/sentry.ts:98-100]()
- DNS and SSL failures (`SCRAPE_DNS_RESOLUTION_ERROR`, `SCRAPE_SSL_ERROR`) [apps/api/src/services/sentry.ts:31-33]()

Sources: [apps/api/src/services/sentry.ts:29-202]()

---

## Product Analytics and Telemetry with PostHog

Firecrawl tracks usage milestones and feature surfaces using PostHog [apps/api/src/services/posthog.ts:108-162]().

### Surface Tracking
The `trackFirstSurfaceUse` function emits an `api_surface_first_used` telemetry event the first time a team makes a request from a specific surface (`playground`, `sdk`, `mcp`, `cli`, `api`, `monitor`) [apps/api/src/services/posthog.ts:108-162]().
- **`originToSurface`**: Maps `origin` and `integration` request headers to normalized surfaces [apps/api/src/services/posthog.ts:30-43]().
- **Deduplication**: Utilizes Redis `redisEvictConnection.set(key, "1", "NX")` to ensure the event fires at most once per team and surface combination [apps/api/src/services/posthog.ts:127-130]().

### Keyless Prompt Analytics
The `trackKeylessPromptShown` function records keyless prompt interactions and eligibility states via `keylessPromptDedupeKey` and `capturePostHog` [apps/api/src/lib/keyless-prompt-analytics.ts:27-79]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        ClientRequest["Incoming Client Request"]
        AnalyticsEngine["PostHog Telemetry Pipeline"]
    end

    subgraph "Code Entity Space"
        SurfaceConv["originToSurface<br/>apps/api/src/services/posthog.ts"]
        FirstUse["trackFirstSurfaceUse<br/>apps/api/src/services/posthog.ts"]
        KeylessPrompt["trackKeylessPromptShown<br/>apps/api/src/lib/keyless-prompt-analytics.ts"]
        RedisNX["redisEvictConnection.set<br/>apps/api/src/services/posthog.ts"]
    end

    ClientRequest --> SurfaceConv
    SurfaceConv --> FirstUse
    FirstUse --> RedisNX
    RedisNX -- "NX OK" --> AnalyticsEngine
    ClientRequest --> KeylessPrompt
    KeylessPrompt --> AnalyticsEngine
```
Sources: [apps/api/src/services/posthog.ts:30-162](), [apps/api/src/lib/keyless-prompt-analytics.ts:27-79]()

---

## A/B Testing and Verification Pipelines

To safely test engine upgrades and infrastructure changes, Firecrawl includes built-in A/B testing and staging mirror capabilities.

### Scrape Job A/B Testing
- **`abTestJob`**: Samples single-URL scrape requests based on `SCRAPEURL_AB_RATE`, forwarding a mirrored request payload to `SCRAPEURL_AB_HOST` [apps/api/src/services/ab-test.ts:13-73](). Excludes zero data retention requests and agent tasks [apps/api/src/services/ab-test.ts:21-28]().
- **`abTestFireEngine`**: Evaluates Fire Engine requests against `FIRE_ENGINE_AB_URL` using either a `split` mode or a `mirror` mode promise [apps/api/src/services/ab-test.ts:80-192]().
- **`scheduleABComparison`**: Compares production and staging markdown outputs via `calculateSimilarity` (using a 5% variance threshold) and logs discrepancies [apps/api/src/services/ab-test-comparison.ts:18-97]().

Sources: [apps/api/src/services/ab-test.ts:13-192](), [apps/api/src/services/ab-test-comparison.ts:18-97]()

---

## Distributed Tracing and System Monitoring

Distributed tracing uses OpenTelemetry via the Sentry SDK, while real-time resource tracking is handled by the `SystemMonitor` class [apps/api/src/services/system-monitor.ts:14-217]().

### System Resource Monitoring
- **Kubernetes Cgroups**: Reads `/sys/fs/cgroup/cpu.stat` and `/sys/fs/cgroup/memory.current` to calculate resource pressure and CPU utilization percentages [apps/api/src/services/system-monitor.ts:50-53]().
- **Load Shedding**: The `acceptConnection` method evaluates CPU and memory thresholds against `MAX_CPU` and `MAX_RAM` limits to reject excess work when saturated [apps/api/src/services/system-monitor.ts:212-217]().

Sources: [apps/api/src/services/system-monitor.ts:14-217]()

---

# Page: Webhooks, Notifications, and Integrations

# Webhooks, Notifications, and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/knip.config.ts](apps/api/knip.config.ts)
- [apps/api/src/controllers/v2/slack.ts](apps/api/src/controllers/v2/slack.ts)
- [apps/api/src/lib/scrape-interact/browser-agent.ts](apps/api/src/lib/scrape-interact/browser-agent.ts)
- [apps/api/src/lib/scrape-interact/langsmith.ts](apps/api/src/lib/scrape-interact/langsmith.ts)
- [apps/api/src/scraper/scrapeURL/transformers/generateCompletions.test.ts](apps/api/src/scraper/scrapeURL/transformers/generateCompletions.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts)
- [apps/api/src/services/integrations/slack/client.ts](apps/api/src/services/integrations/slack/client.ts)
- [apps/api/src/services/integrations/slack/commands.ts](apps/api/src/services/integrations/slack/commands.ts)
- [apps/api/src/services/integrations/slack/crypto.ts](apps/api/src/services/integrations/slack/crypto.ts)
- [apps/api/src/services/integrations/slack/messages.ts](apps/api/src/services/integrations/slack/messages.ts)
- [apps/api/src/services/integrations/slack/oauth.ts](apps/api/src/services/integrations/slack/oauth.ts)
- [apps/api/src/services/integrations/slack/redirect.ts](apps/api/src/services/integrations/slack/redirect.ts)
- [apps/api/src/services/integrations/slack/types.ts](apps/api/src/services/integrations/slack/types.ts)
- [apps/api/src/services/monitoring/diff-orchestrator.ts](apps/api/src/services/monitoring/diff-orchestrator.ts)
- [apps/api/src/services/monitoring/judgeChange.telemetry.test.ts](apps/api/src/services/monitoring/judgeChange.telemetry.test.ts)
- [apps/api/src/services/monitoring/judgeChange.test.ts](apps/api/src/services/monitoring/judgeChange.test.ts)
- [apps/api/src/services/monitoring/judgeChange.ts](apps/api/src/services/monitoring/judgeChange.ts)
- [apps/api/src/services/monitoring/meaningful-monitoring.test.ts](apps/api/src/services/monitoring/meaningful-monitoring.test.ts)
- [apps/api/src/services/monitoring/page-events.ts](apps/api/src/services/monitoring/page-events.ts)
- [apps/api/src/services/monitoring/results.ts](apps/api/src/services/monitoring/results.ts)
- [apps/api/src/services/monitoring/search/tuning.ts](apps/api/src/services/monitoring/search/tuning.ts)
- [apps/api/src/services/notification/email_notification.ts](apps/api/src/services/notification/email_notification.ts)
- [apps/api/src/services/notification/monitoring_email.ts](apps/api/src/services/notification/monitoring_email.ts)
- [apps/api/src/services/notification/notification_string.ts](apps/api/src/services/notification/notification_string.ts)
- [apps/api/src/services/webhook/delivery.ts](apps/api/src/services/webhook/delivery.ts)
- [apps/api/src/services/webhook/index.ts](apps/api/src/services/webhook/index.ts)
- [apps/api/src/services/webhook/types.ts](apps/api/src/services/webhook/types.ts)

</details>



This document describes the notification, webhook, and integration systems in Firecrawl. The system supports asynchronous job callbacks (`crawl`, `batch_scrape`, `extract`), AI-driven monitoring alerts with LLM change judgment, workspace-level Slack integration for operational controls, Resend-backed email notifications, and webhook delivery logging for auditability and SIEM integration.

---

## 1. Webhook Delivery Architecture

Firecrawl provides a robust webhook delivery pipeline that handles event filtering, payload serialization, optional RabbitMQ queuing (`webhookQueue`), and direct HTTP dispatching via secure `undici` fetch calls [apps/api/src/services/webhook/delivery.ts:71-157]().

### Webhook Delivery Data Flow

```mermaid
sequenceDiagram
    participant Worker as "Job Worker"
    participant Sender as "WebhookSender (delivery.ts)"
    participant Queue as "webhookQueue (RabbitMQ)"
    participant Fetch as "undici.fetch (Secure Dispatcher)"
    participant Target as "User Webhook Endpoint"

    Worker->>Sender: "send(event, data)"
    Sender->>Sender: "shouldSendEvent(event)"
    
    alt usesWebhookQueue (RabbitMQ enabled)
        Sender->>Queue: "publish(queueMessage)"
        Queue-->>Sender: "Queued"
    else Direct Delivery
        Sender->>Sender: "createHmac('sha256', secret)"
        Sender->>Fetch: "POST payload with X-Firecrawl-Signature"
        Fetch->>Target: "HTTP POST Request"
        Target-->>Fetch: "200 OK / Response"
        Fetch-->>Sender: "Response"
        Sender->>Sender: "logWebhook(success)"
    end
```

**Diagram: Webhook delivery logic bridging service components to `WebhookSender` and `webhookQueue` code entities.**

Sources: [apps/api/src/services/webhook/delivery.ts:71-104](), [apps/api/src/services/webhook/delivery.ts:118-157]()

### Core Webhook Classes and Types

| Component | Code Entity & Location | Purpose |
|-----------|------------------------|---------|
| `WebhookSender` | `[apps/api/src/services/webhook/delivery.ts:49-69]()` | Class responsible for event filtering, HMAC signing, and dispatching. |
| `WebhookEvent` | `[apps/api/src/services/webhook/types.ts:6-18]()` | Enum defining supported event types (`crawl.started`, `extract.completed`, `monitor.page`, etc.). |
| `WebhookQueueMessage` | `[apps/api/src/services/webhook/types.ts:36-54]()` | Type definition for queued webhook payloads transmitted via RabbitMQ. |
| `getSecureDispatcherNoCookies` | `[apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts:89-94]()` | Secure `undici` dispatcher that prevents private IP access and strips cookies. |

Sources: [apps/api/src/services/webhook/delivery.ts:49-238](), [apps/api/src/services/webhook/types.ts:6-54]()

---

## 2. Security and Authentication

### HMAC Signature Generation
When a webhook secret is configured for a team or integration, Firecrawl computes an HMAC-SHA256 signature of the serialized JSON payload and includes it in the request headers [apps/api/src/services/webhook/delivery.ts:165-169]().

```typescript
if (this.secret) {
  const hmac = createHmac("sha256", this.secret);
  hmac.update(payloadString);
  headers["X-Firecrawl-Signature"] = `sha256=${hmac.digest("hex")}`;
}
```
Sources: [apps/api/src/services/webhook/delivery.ts:165-169]()

### SSRF Protection
To prevent Server-Side Request Forgery (SSRF), outgoing webhook URLs are checked against private IP ranges using `isIPPrivate`. If a target resolves to a private IP address, delivery is aborted unless `ALLOW_LOCAL_WEBHOOKS` is explicitly set to `true` [apps/api/src/services/webhook/delivery.ts:122-128]().

Sources: [apps/api/src/services/webhook/delivery.ts:122-128]()

---

## 3. AI-Driven Monitoring and Judgment

Firecrawl Monitoring executes scheduled checks on URLs, computes diffs, and utilizes Large Language Models (Gemini via `@ai-sdk/google`) to evaluate whether webpage changes are semantically meaningful to the user's goal [apps/api/src/services/monitoring/judgeChange.ts:1-127](), [apps/api/src/services/monitoring/diff-orchestrator.ts:61-72]().

### Monitoring & Judgment Pipeline

```mermaid
graph TD
    subgraph CodeSpace["Code Entity Space"]
        Orch["computeAndPersistPageDiff<br/>(diff-orchestrator.ts)"]
        Judge["judgeChange<br/>(judgeChange.ts)"]
        Results["sendMonitorPageWebhook<br/>(results.ts)"]
    end

    subgraph DataSpace["Data & Execution Flow"]
        Doc["Current Scrape Doc & Previous Snapshot"] --> Orch
        Orch -->|JSON or Markdown Diff| Judge
        Judge -->|JudgmentResult (meaningful, confidence)| Results
        Results -->|WebhookEvent.MONITOR_PAGE| WebhookSender["WebhookSender.send()"]
    end
```

**Diagram: Code entity mapping for monitoring diff orchestration, AI judgment, and webhook dispatch.**

Sources: [apps/api/src/services/monitoring/diff-orchestrator.ts:61-72](), [apps/api/src/services/monitoring/judgeChange.ts:79-94](), [apps/api/src/services/monitoring/results.ts:147-212]()

### AI Judgment Logic
The `judgeChange` function passes page diffs along with a user-defined `goal` and `extractionPrompt` to an LLM instance (`gemini-3.5-flash`), instructing it to filter out mechanical noise (timestamps, counter ticks, ads) and return a strict JSON response adhering to `JudgmentResult` [apps/api/src/services/monitoring/judgeChange.ts:12-77]().

### Webhook Idempotency for Monitors
To prevent duplicate webhook broadcasts during background worker redeliveries, `claimMonitorPageWebhook` uses Redis keys with a 7-day TTL (`MONITOR_PAGE_WEBHOOK_CLAIM_TTL_SECONDS`) to guarantee that a specific `checkId` and target URL trigger exactly one success and/or error notification [apps/api/src/services/monitoring/results.ts:19-72]().

Sources: [apps/api/src/services/monitoring/judgeChange.ts:12-127](), [apps/api/src/services/monitoring/results.ts:19-72]()

---

## 4. Slack Integration and Slash Commands

Firecrawl integrates with Slack workspaces to enable team collaboration, monitor management, and real-time operational status checks.

### Slack Command Routing
Slash commands received from Slack are routed through command handlers. For instance, `/firecrawl` requests are processed by `handleFirecrawlCommand` [apps/api/src/services/integrations/slack/commands.ts:177-198](), while monitor-specific operations (`/monitor watch`, `/monitor list`, `/monitor run`) are handled in the monitoring command set [apps/api/src/services/integrations/slack/commands.ts:146-161]().

Sources: [apps/api/src/services/integrations/slack/commands.ts:146-198]()

---

## 5. Email Notifications and Preferences

Email notifications are dispatched via Resend (`Resend` client initialized with `config.RESEND_API_KEY`) [apps/api/src/services/notification/email_notification.ts:102]() for account and system events such as rate limits (`NotificationType.RATE_LIMIT_REACHED`) and auto-recharges (`NotificationType.AUTO_RECHARGE_SUCCESS`) [apps/api/src/services/notification/email_notification.ts:24-42]().

### Preference Checks
Before sending an email, `sendEmailNotification` queries `schema.users` and `schema.notification_preferences` to respect user unsubscribe flags (`unsubscribed_all`) and granular notification categories [apps/api/src/services/notification/email_notification.ts:105-145]().

Sources: [apps/api/src/services/notification/email_notification.ts:77-145]()

---

## 6. SIEM and Audit Logging

Every webhook dispatch attempt is logged to the database via `logWebhook` for auditability and integration with SIEM platforms [apps/api/src/services/webhook/delivery.ts:194-228]().

- **Logged Fields**: Records success status, team ID, job ID (`crawlId`), scrape ID, target URL, event type, HTTP status code, and error messages [apps/api/src/services/webhook/delivery.ts:194-228]().
- **Error Capture**: Transport or HTTP errors are caught and recorded to provide immediate visibility into endpoint failures [apps/api/src/services/webhook/delivery.ts:204-228]().

Sources: [apps/api/src/services/webhook/delivery.ts:194-228]()

---

# Page: Examples, Skills, and CLI

# Examples, Skills, and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/js-sdk/example.js](apps/js-sdk/example.js)
- [apps/js-sdk/example.ts](apps/js-sdk/example.ts)
- [apps/js-sdk/package.json](apps/js-sdk/package.json)
- [apps/js-sdk/pnpm-lock.yaml](apps/js-sdk/pnpm-lock.yaml)
- [apps/js-sdk/pnpm-workspace.yaml](apps/js-sdk/pnpm-workspace.yaml)
- [apps/python-sdk/example.py](apps/python-sdk/example.py)
- [apps/python-sdk/pyproject.toml](apps/python-sdk/pyproject.toml)
- [apps/python-sdk/requirements.txt](apps/python-sdk/requirements.txt)
- [apps/python-sdk/setup.py](apps/python-sdk/setup.py)
- [examples/gemini-2.5-web-extractor/README.md](examples/gemini-2.5-web-extractor/README.md)
- [examples/gemini-2.5-web-extractor/requirements.txt](examples/gemini-2.5-web-extractor/requirements.txt)
- [examples/gpt-4.1-company-researcher/README.md](examples/gpt-4.1-company-researcher/README.md)
- [examples/gpt-4.1-company-researcher/requirements.txt](examples/gpt-4.1-company-researcher/requirements.txt)
- [examples/kubernetes/cluster-install/README.md](examples/kubernetes/cluster-install/README.md)
- [examples/kubernetes/cluster-install/api.yaml](examples/kubernetes/cluster-install/api.yaml)
- [examples/kubernetes/cluster-install/configmap.yaml](examples/kubernetes/cluster-install/configmap.yaml)
- [examples/kubernetes/cluster-install/nuq-postgres.yaml](examples/kubernetes/cluster-install/nuq-postgres.yaml)
- [examples/kubernetes/cluster-install/nuq-worker.yaml](examples/kubernetes/cluster-install/nuq-worker.yaml)
- [examples/kubernetes/cluster-install/playwright-service.yaml](examples/kubernetes/cluster-install/playwright-service.yaml)
- [examples/kubernetes/cluster-install/redis.yaml](examples/kubernetes/cluster-install/redis.yaml)
- [examples/kubernetes/cluster-install/secret.yaml](examples/kubernetes/cluster-install/secret.yaml)
- [examples/kubernetes/cluster-install/worker.yaml](examples/kubernetes/cluster-install/worker.yaml)
- [examples/scrape_and_analyze_airbnb_data_e2b/package-lock.json](examples/scrape_and_analyze_airbnb_data_e2b/package-lock.json)
- [examples/scrape_and_analyze_airbnb_data_e2b/package.json](examples/scrape_and_analyze_airbnb_data_e2b/package.json)
- [examples/scrape_and_analyze_airbnb_data_e2b/scraping.ts](examples/scrape_and_analyze_airbnb_data_e2b/scraping.ts)

</details>



This page provides a technical overview of the implementation patterns, SDK examples, Kubernetes cluster installations, and workflow references found in the Firecrawl repository. It serves as a bridge between the core scraping engine and real-world integration patterns for LLM-based agents, CLI tools, and automated workflows.

## SDK Usage Patterns

Firecrawl provides SDKs across multiple languages to interact with the v2 API. The examples demonstrate common patterns such as synchronous scraping, asynchronous crawling with status polling, and real-time document streaming via WebSockets.

### 1. Python SDK Patterns
The Python SDK (`firecrawl-py`) supports both high-level convenience methods and fine-grained control over job lifecycles.

**Synchronous Scrape & Batch Scrape:**
[apps/python-sdk/example.py:24-43](), [apps/python-sdk/setup.py:20-38]()

**Asynchronous Crawl with Polling:**
[apps/python-sdk/example.py:35-36]()

### 2. Node.js / TypeScript SDK Patterns
The JS SDK provides a client interface to handle real-time updates for long-running crawl or batch jobs.

**Basic Scrape & Crawl:**
[apps/js-sdk/example.js:10-27]()

**Structured Extraction with Zod:**
[apps/js-sdk/example.ts:84-94]()

### Comparison of SDK Capabilities

| Feature | Python | Node.js |
| :--- | :--- | :--- |
| **v2 API Support** | Yes | Yes |
| **Auto-Pagination** | Yes | Yes |
| **WebSockets/Watcher** | Yes | Yes |
| **Deterministic Extract** | Yes | Yes |

Sources: [apps/python-sdk/example.py:1-54](), [apps/js-sdk/example.ts:1-112](), [apps/js-sdk/example.js:1-110]()

---

## Data Flow: Natural Language to Code Entity Space

The following diagrams illustrate how high-level user requests (Natural Language Space) map to specific code entities and data structures within the Firecrawl ecosystem.

### Diagram 1: Scraping and Interaction Flow
This diagram shows the transition from a user intent (e.g., "Scrape docs with markdown") to the internal execution in the worker and browser context.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Scrape documentation and return markdown'"]
    end

    subgraph "Code Entity Space (SDK & API)"
        SDK_Interact["firecrawl.scrape()"]
        ScrapeRequest["POST /v2/scrape"]
    end

    subgraph "Execution Space (Workers & Browser)"
        Worker["queue-worker.ts"]
        PlaywrightService["playwright-service-config"]
        CDP["ChromeDevToolsProtocol"]
    end

    UserIntent --> SDK_Interact
    SDK_Interact -->|Calls| ScrapeRequest
    ScrapeRequest --> Worker
    Worker --> PlaywrightService
    PlaywrightService -->|Executes| CDP
```
Sources: [apps/python-sdk/example.py:25-26](), [apps/js-sdk/example.ts:12-13](), [examples/kubernetes/cluster-install/worker.yaml:22-23](), [examples/kubernetes/cluster-install/playwright-service.yaml:1-7]():cite[examples/kubernetes/cluster-install/playwright-service.yaml:1-7]

### Diagram 2: Structured Extraction Pipeline
This diagram maps the requirement for structured data to the schema validation and LLM processing entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Goal["'Extract structured data from website'"]
    end

    subgraph "Code Entity Space"
        ZodSchema["z.object({...})"]
        ExtractOptions["ExtractOptions"]
        API_Extract["/v2/extract"]
    end

    subgraph "Engine Space"
        LLM_Router["AI Provider Router"]
        SchemaNorm["Schema Normalization"]
        StructuredOutput["Deterministic JSON"]
    end

    Goal --> ZodSchema
    ZodSchema --> ExtractOptions
    ExtractOptions --> API_Extract
    API_Extract --> LLM_Router
    LLM_Router --> SchemaNorm
    SchemaNorm --> StructuredOutput
```
Sources: [apps/js-sdk/example.js:82-92](), [apps/python-sdk/example.py:39-43]()

---

## Deployment Use Cases

Firecrawl supports multiple deployment strategies depending on scale and infrastructure requirements, including Kubernetes cluster manifests.

### 1. Kubernetes Manifests (`examples/kubernetes/cluster-install/`)
Firecrawl provides a complete set of raw Kubernetes manifests for evaluation and direct inspection of cluster resources [examples/kubernetes/cluster-install/README.md:1-13]().

- **ConfigMap & Secrets**: Managed via `configmap.yaml` and `secret.yaml` [examples/kubernetes/cluster-install/README.md:18-20]().
- **Playwright Microservice**: Deployed via `playwright-service.yaml` running non-root with security hardening [examples/kubernetes/cluster-install/playwright-service.yaml:25-30]().
- **Queue Workers**: Handled via `worker.yaml` executing `dist/src/services/queue-worker.js` with memory constraints and liveness probes [examples/kubernetes/cluster-install/worker.yaml:22-44]().

**Deployment Verification Command:**
```bash
kubectl port-forward svc/api 3002:3002 -n firecrawl
curl --fail --silent --show-error http://localhost:3002/v0/health/readiness
```
[examples/kubernetes/cluster-install/README.md:75-83]()

Sources: [examples/kubernetes/cluster-install/README.md:1-132](), [examples/kubernetes/cluster-install/playwright-service.yaml:1-65](), [examples/kubernetes/cluster-install/worker.yaml:1-49]()

---

## Advanced Integration Examples

### E2B Code Interpreter and AI Integrations
Firecrawl includes advanced templates in the `examples/` directory combining scraping engines with sandbox environments and LLM frameworks.

- **Airbnb Data Analysis (`examples/scrape_and_analyze_airbnb_data_e2b`)**: Integrates `firecrawl` with `@e2b/code-interpreter` and `@anthropic-ai/sdk` to scrape listings and execute Python analysis scripts inside secure containers [examples/scrape_and_analyze_airbnb_data_e2b/package-lock.json:11-17]().

Sources: [examples/scrape_and_analyze_airbnb_data_e2b/package-lock.json:1-60]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/check-credits-middleware.test.ts](apps/api/src/__tests__/routes/check-credits-middleware.test.ts)
- [apps/api/src/__tests__/snips/v2/auth-denied.test.ts](apps/api/src/__tests__/snips/v2/auth-denied.test.ts)
- [apps/api/src/controllers/auth.ts](apps/api/src/controllers/auth.ts)
- [apps/api/src/controllers/v1/extract.ts](apps/api/src/controllers/v1/extract.ts)
- [apps/api/src/controllers/v1/map.ts](apps/api/src/controllers/v1/map.ts)
- [apps/api/src/controllers/v1/types.ts](apps/api/src/controllers/v1/types.ts)
- [apps/api/src/controllers/v2/agent.ts](apps/api/src/controllers/v2/agent.ts)
- [apps/api/src/controllers/v2/extract.ts](apps/api/src/controllers/v2/extract.ts)
- [apps/api/src/controllers/v2/map.ts](apps/api/src/controllers/v2/map.ts)
- [apps/api/src/controllers/v2/types.ts](apps/api/src/controllers/v2/types.ts)
- [apps/api/src/lib/auth-denied-log.ts](apps/api/src/lib/auth-denied-log.ts)
- [apps/api/src/lib/error-serde.ts](apps/api/src/lib/error-serde.ts)
- [apps/api/src/lib/error.ts](apps/api/src/lib/error.ts)
- [apps/api/src/lib/request-credits-store.test.ts](apps/api/src/lib/request-credits-store.test.ts)
- [apps/api/src/lib/request-credits-store.ts](apps/api/src/lib/request-credits-store.ts)
- [apps/api/src/routes/shared.ts](apps/api/src/routes/shared.ts)
- [apps/api/src/routes/v1.ts](apps/api/src/routes/v1.ts)
- [apps/api/src/routes/v2.ts](apps/api/src/routes/v2.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts)
- [apps/api/src/scraper/scrapeURL/engines/index.ts](apps/api/src/scraper/scrapeURL/engines/index.ts)
- [apps/api/src/scraper/scrapeURL/error.ts](apps/api/src/scraper/scrapeURL/error.ts)
- [apps/api/src/scraper/scrapeURL/index.ts](apps/api/src/scraper/scrapeURL/index.ts)
- [apps/api/src/services/billing/credit_billing.ts](apps/api/src/services/billing/credit_billing.ts)
- [apps/api/src/services/rate-limiter.ts](apps/api/src/services/rate-limiter.ts)
- [apps/api/src/types.ts](apps/api/src/types.ts)
- [apps/js-sdk/firecrawl/src/index.ts](apps/js-sdk/firecrawl/src/index.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/agent.ts](apps/js-sdk/firecrawl/src/v2/methods/agent.ts)
- [apps/python-sdk/firecrawl/v2/methods/agent.py](apps/python-sdk/firecrawl/v2/methods/agent.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/agent.py](apps/python-sdk/firecrawl/v2/methods/aio/agent.py)

</details>



This page provides full technical definitions for codebase-specific terminology, architectural concepts, abbreviations, and domain concepts used throughout the Firecrawl system, along with precise code pointers and architectural diagrams.

## Core Concepts & Terms

### ACUC (Auth Credit Usage Chunk)
The `AuthCreditUsageChunk` is a central data structure used for authorization, rate limiting, and credit management [apps/api/src/controllers/auth.ts:150-170](). It represents a "snapshot" of a team's plan, remaining credits, and specific rate limits for various operations (scrape, crawl, map, etc.).

*   **Implementation**: Defined as a Zod schema or TypeScript type in [apps/api/src/controllers/v1/types.ts:29-29]() and [apps/api/src/controllers/v2/types.ts:17-19]().
*   **Caching**: ACUCs are cached in Redis via `setCachedACUC` using a redlock pattern to avoid hitting the primary database on every request [apps/api/src/controllers/auth.ts:107-145](). The cache key follows the pattern `acuc_{credentialPurpose}_{api_key}_{type}` [apps/api/src/controllers/auth.ts:117-117]().
*   **Data Flow**: Fetched via `getACUC` [apps/api/src/controllers/auth.ts:199-209]() and attached to the Express request object as `req.acuc`.

### NuQ (Next-generation Universal Queue)
NuQ is the custom distributed queue system used by Firecrawl to manage scraping and crawling jobs. It supports multiple backends, primarily PostgreSQL (via `nuq-postgres`) and FoundationDB (FDB).

*   **Backends**: The system routes jobs to different backends via backend resolver functions.
*   **Job Types**: Jobs are processed by specialized workers such as `ScrapeWorker` and queue workers [apps/api/src/types.ts:33-38]().

### Scrape URL Orchestrator
The `scrapeURL` function (`apps/api/src/scraper/scrapeURL/index.ts`) is the primary entry point for processing a single URL. It handles engine selection, feature flag evaluation, and fallback logic.

*   **Meta Object**: A `Meta` object is constructed for every scrape, containing the scrape ID, options, logger, and an `AbortManager` [apps/api/src/scraper/scrapeURL/index.ts:164-183]().
*   **Engine Selection**: It uses `buildFallbackList` to determine which engines (e.g., Fire Engine, Playwright, Fetch) are capable of handling the request based on required features [apps/api/src/scraper/scrapeURL/index.ts:21-28]().

### Fire Engine
Fire Engine is Firecrawl's proprietary high-performance scraping engine. It is treated as a remote service that the API interacts with via HTTP and CDP polling [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-150]().

*   **Workflow**: The API sends a request to Fire Engine, receives a job ID, and polls for status updates using `fireEngineCheckStatus` [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:1-20]() wrapped in a retry-polling loop.

### ZDR (Zero Data Retention)
A privacy feature that ensures no sensitive data is persisted in logs or temporary storage during a scrape or crawl, enforced by `getScrapeZDR` and team flags [apps/api/src/controllers/v1/map.ts:147-147]().

Sources: [apps/api/src/controllers/auth.ts:107-170](), [apps/api/src/scraper/scrapeURL/index.ts:21-183](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-150]()

---

## Code Entity Mapping

### Natural Language to Code Entity Space
The following diagram maps high-level system concepts to their specific implementations in the codebase.

**System Concept Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Request"]
        B["Credit Check"]
        C["Job Queueing"]
        D["Web Scraping"]
    end

    subgraph "CodeEntitySpace"
        A --> v1Router["v1Router (apps/api/src/routes/v1.ts)"]
        v1Router --> v1Scrape["v1ScrapeController (apps/api/src/routes/v1.ts)"]
        
        B --> billTeam["billTeam (apps/api/src/services/billing/credit_billing.ts)"]
        billTeam --> ACUC["AuthCreditUsageChunk (apps/api/src/controllers/v1/types.ts)"]
        
        C --> nuq["NuQ Job (apps/api/src/types.ts)"]
        nuq --> scrapeQueue["ScrapeJobData (apps/api/src/types.ts)"]
        
        D --> scrapeURL["scrapeURL (apps/api/src/scraper/scrapeURL/index.ts)"]
        scrapeURL --> FireEngine["performFireEngineScrape (apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts)"]
    end
```
Sources: [apps/api/src/routes/v1.ts:50-57](), [apps/api/src/services/billing/credit_billing.ts:18-25](), [apps/api/src/types.ts:33-38](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-82]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **ACUC** | Auth Credit Usage Chunk | Object containing team permissions and limits. | [apps/api/src/controllers/auth.ts:150-170]() |
| **NuQ** | Next-gen Universal Queue | The internal job queueing system. | [apps/api/src/types.ts:33-38]() |
| **CDP** | Chrome DevTools Protocol | Protocol used for remote browser control in Fire Engine. | [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-104]() |
| **SIEM** | Security Information and Event Management | Logging system for security audits (e.g., Azure Sentinel). | [apps/api/src/controllers/v1/types.ts:29-29]() |
| **ZDR** | Zero Data Retention | Privacy mode skipping GCS persistence and DB logging. | [apps/api/src/controllers/v1/map.ts:147-147]() |

Sources: [apps/api/src/controllers/auth.ts:150-170](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-104](), [apps/api/src/controllers/v1/types.ts:29-29](), [apps/api/src/controllers/v1/map.ts:147-147]()

---

## Scraping Engine States

Firecrawl uses a fallback "Waterfall" approach to scraping. If one engine fails with a non-fatal retryable signal, the orchestrator proceeds to the next engine.

**Engine Fallback Flow**
```mermaid
graph TD
    subgraph "scrapeURL_Logic"
        Start["Start Scrape"] --> BuildFallback["buildFallbackList (apps/api/src/scraper/scrapeURL/engines/index.ts)"]
        BuildFallback --> TryEngine["scrapeURLWithEngine (apps/api/src/scraper/scrapeURL/engines/index.ts)"]
        
        TryEngine -- "Success" --> Finish["Return Document"]
        TryEngine -- "WaterfallNextEngineSignal" --> NextEngine["Try Next Engine in List"]
        NextEngine --> TryEngine
        
        TryEngine -- "Fatal Error" --> Fail["Throw EngineError (apps/api/src/scraper/scrapeURL/error.ts)"]
    end
```
Sources: [apps/api/src/scraper/scrapeURL/index.ts:21-28](), [apps/api/src/scraper/scrapeURL/error.ts:36-58]()

---

## Data Definitions

### StoredCrawl
The `StoredCrawl` type represents the state of a crawl operation persisted in Redis or memory. It tracks configuration, origin URL, progress, and team association [apps/api/src/controllers/v1/map.ts:149-164]().

### Feature Flags
Firecrawl uses feature flags (`FeatureFlag`) to determine which engine supports specific request attributes (e.g., screenshot, actions, PDF, mobile) [apps/api/src/scraper/scrapeURL/index.ts:172-172]().

### Rate Limiter Modes
Different endpoints use specific `RateLimiterMode` enum values to apply Autumn-based rate limits and concurrency controls [apps/api/src/services/rate-limiter.ts:21-45]().

Sources: [apps/api/src/controllers/v1/map.ts:149-164](), [apps/api/src/scraper/scrapeURL/index.ts:172-172](), [apps/api/src/services/rate-limiter.ts:21-45]()