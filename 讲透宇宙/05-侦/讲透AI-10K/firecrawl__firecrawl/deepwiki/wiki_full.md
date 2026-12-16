# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/api/.env.example](apps/api/.env.example)
- [apps/api/.gitignore](apps/api/.gitignore)
- [apps/api/knip.config.ts](apps/api/knip.config.ts)
- [apps/api/src/lib/__tests__/vercel-marketplace-config.test.ts](apps/api/src/lib/__tests__/vercel-marketplace-config.test.ts)
- [docker-compose.yaml](docker-compose.yaml)
- [examples/kubernetes/cluster-install/secret.yaml](examples/kubernetes/cluster-install/secret.yaml)
- [examples/kubernetes/firecrawl-helm/templates/secret.yaml](examples/kubernetes/firecrawl-helm/templates/secret.yaml)
- [examples/kubernetes/firecrawl-helm/values.yaml](examples/kubernetes/firecrawl-helm/values.yaml)

</details>



This guide covers initial setup, cloud versus self-hosted deployment paths, SDK selection, and core configuration options for Firecrawl. 

Firecrawl can be accessed via the hosted cloud service or deployed independently using containerized infrastructure. For detailed implementation guides, see the child pages:
- For Docker Compose architectures, Kubernetes manifests, and Helm charts, see [Docker Deployment](#2.1).
- For quick-start guides and installation instructions for JavaScript, Python, and CLI clients, see [Client SDK Setup](#2.2).
- For a complete reference of environment variables, feature flags, and configuration tuning, see [Environment Configuration](#2.3).

---

## Deployment Options & Architecture

Users can choose between the managed cloud API (`api.firecrawl.dev`) or a self-hosted deployment defined in `docker-compose.yaml`. The self-hosted stack orchestrates the API harness, caching, queue workers, and browser automation services.

```mermaid
graph TD
    subgraph DeploymentChoice[""Deployment Options Space""]
        Cloud[""Cloud API (api.firecrawl.dev)""]
        Self[""Self-Hosted (docker-compose.yaml)""]
    end

    subgraph ServiceEntities[""Code Entity Space""]
        Harness[""apps/api/src/harness.js""]
        Env[""apps/api/.env.example""]
        Compose[""docker-compose.yaml""]
        Playwright[""apps/playwright-service-ts""]
    end

    Self --> Compose
    Compose --> Harness
    Compose --> Env
    Compose --> Playwright
```

Sources: [docker-compose.yaml:1-211](), [apps/api/.env.example:1-154]()

---

## Choosing Your Setup Path

| Feature | Cloud API | Self-Hosted Deployment |
|---------|-----------|------------------------|
| **Setup Effort** | Instant (< 5 minutes) | Moderate (15–30 minutes) |
| **Authentication** | API keys (`fc-` prefix) | Optional via `USE_DB_AUTHENTICATION` |
| **Scaling** | Automatic managed scaling | Manual via `NUM_WORKERS_PER_QUEUE` |
| **Infrastructure** | Firecrawl Managed | User-managed Docker / K8s |

For complete self-hosted orchestration parameters, see [Docker Deployment](#2.1).

Sources: [docker-compose.yaml:24-60](), [apps/api/.env.example:11-16]()

---

## Client SDK Overview

Firecrawl provides official client libraries to interact with the API endpoints across multiple programming languages. These SDKs handle request formatting, authentication headers, error retries, and job status polling.

```mermaid
graph LR
    subgraph SDKClients[""Client SDK Space""]
        JS[""JavaScript SDK (apps/js-sdk)""]
        Py[""Python SDK (apps/python-sdk)""]
        CLI[""CLI Client""]
    end

    subgraph CoreAPI[""API Endpoint Space""]
        V2API[""/v2/scrape & /v2/crawl""]
    end

    JS --> V2API
    Py --> V2API
    CLI --> V2API
```

Sources: [apps/api/.env.example:1-10](), [docker-compose.yaml:95-128]()

For detailed installation steps, initialization patterns, and async usage examples, see [Client SDK Setup](#2.2).

---

Drawer configuration and runtime parameters are managed through environment variables. Adjusting limits such as `CRAWL_CONCURRENT_REQUESTS` and `BROWSER_POOL_SIZE` directly impacts system throughput and resource utilization.

For a comprehensive reference of all available environment variables, feature flags, and tuning parameters, see [Environment Configuration](#2.3).

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/src/controllers/health.ts](apps/api/src/controllers/health.ts)
- [apps/api/src/routes/v0.ts](apps/api/src/routes/v0.ts)
- [apps/playwright-service-ts/Dockerfile](apps/playwright-service-ts/Dockerfile)
- [docker-compose.yaml](docker-compose.yaml)
- [examples/kubernetes/cluster-install/README.md](examples/kubernetes/cluster-install/README.md)
- [examples/kubernetes/cluster-install/api.yaml](examples/kubernetes/cluster-install/api.yaml)
- [examples/kubernetes/firecrawl-helm/README.md](examples/kubernetes/firecrawl-helm/README.md)
- [examples/kubernetes/firecrawl-helm/templates/configmap.yaml](examples/kubernetes/firecrawl-helm/templates/configmap.yaml)
- [examples/kubernetes/firecrawl-helm/templates/deployment.yaml](examples/kubernetes/firecrawl-helm/templates/deployment.yaml)

</details>



This document covers the containerized deployment architecture for Firecrawl, including Docker Compose service definitions, container build processes, configuration management, resource allocation, and production-ready Kubernetes manifests and Helm chart configurations. For non-Docker local development setup, see [examples/kubernetes/cluster-install/README.md:1-40]().

## Service Architecture Overview

Firecrawl utilizes Docker Compose to orchestrate its multi-container topology. The deployment architecture is defined in [docker-compose.yaml:1-210]() and relies on an internal `backend` Docker network where services communicate via container hostnames.

### Code-to-Entity Mapping

The following diagram maps high-level deployment components and container boundaries to their underlying code entities, entrypoints, and configuration parameters.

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
        FDB["foundationdb<br/>7.3.63"]
    end
    
    Client -->|":3002"| API
    BullBoard --> API
    
    API -->|"PLAYWRIGHT_MICROSERVICE_URL"| Playwright
    API -->|"REDIS_URL"| Redis
    API -->|"NUQ_RABBITMQ_URL"| RabbitMQ
    API -->|"POSTGRES_HOST"| Postgres
    API -.->|"NUQ_BACKEND=fdb"| FDB
```

Sources: [docker-compose.yaml:1-210](), [apps/api/Dockerfile:106]()

## Service Definitions

### api Service
The `api` service acts as the central orchestration node. It is built using a multi-stage Docker build defined in [apps/api/Dockerfile:1-106]() which compiles the TypeScript codebase, builds the Go HTML-to-Markdown shared library [apps/api/Dockerfile:10-18](), downloads FoundationDB client binaries [apps/api/Dockerfile:32-37](), and executes `node dist/src/harness.js --start-docker` as its container entrypoint [apps/api/Dockerfile:106]().

Sources: [apps/api/Dockerfile:1-106](), [docker-compose.yaml:95-128]()

### playwright-service
This microservice handles headless browser execution via Playwright. It restricts privileges (`security_opt`), drops capabilities (`cap_drop`), and mounts an isolated `tmpfs` volume at `/tmp/.cache` to optimize memory-backed profile operations [docker-compose.yaml:63-94]().

Sources: [apps/playwright-service-ts/Dockerfile:1-32](), [docker-compose.yaml:63-95]()

### Storage and Queue Layer
1. **Redis (`redis`):** Provides the hot-tier datastore for BullMQ queues and rate-limiting [docker-compose.yaml:129-145]().
2. **RabbitMQ (`rabbitmq`):** Powers message broker infrastructure for the NUQ (New Universal Queue) subsystem [docker-compose.yaml:146-163]().
3. **nuq-postgres (`nuq-postgres`):** Custom PostgreSQL database container initializing the relational schema required by NUQ [docker-compose.yaml:164-191]().
4. **FoundationDB (`foundationdb`):** An experimental distributed queue backend activated by setting `NUQ_BACKEND=fdb` [docker-compose.yaml:58-60](), [docker-compose.yaml:192-210]().

Sources: [docker-compose.yaml:129-210]()

## Configuration Management

### Core Environment Variables

Configuration is managed globally via environment variables anchored in the `x-common-env` block of [docker-compose.yaml:24-60]():

| Variable | Default | Purpose |
|----------|---------|---------|
| `PORT` | 3002 | Internal API service port [docker-compose.yaml:100]() |
| `NUM_WORKERS_PER_QUEUE` | 8 | Parallel worker thread pool size [docker-compose.yaml:34]() |
| `CRAWL_CONCURRENT_REQUESTS`| 10 | Maximum concurrent pages per crawl operation [docker-compose.yaml:35]() |
| `BROWSER_POOL_SIZE` | 5 | Size of the active Playwright browser pool [docker-compose.yaml:37]() |
| `NUQ_BACKEND` | `postgres` | Queue backend selection (`postgres` or `fdb`) [docker-compose.yaml:58]() |

Sources: [docker-compose.yaml:24-61]()

### AI and Search Integrations
```mermaid
graph LR
    subgraph "AI Providers"
        OpenAI["OpenAI<br/>OPENAI_API_KEY"]
        Ollama["Ollama<br/>OLLAMA_BASE_URL"]
    end
    
    subgraph "Search Providers"
        SearXNG["SearXNG<br/>SEARXNG_ENDPOINT"]
    end
    
    API_Env["docker-compose.yaml<br/>x-common-env"]
    
    OpenAI & Ollama --> API_Env
    SearXNG --> API_Env
```

Sources: [docker-compose.yaml:38-57]()

## Resource Allocation

Resource ceilings are explicitly configured in the Compose file to enforce predictable memory usage under heavy crawling loads:

| Service | CPU Limit | Memory Limit | Swap Limit |
|---------|-----------|--------------|------------|
| `api` | 4.0 | 8G | 8G [docker-compose.yaml:125-127]() |
| `playwright-service` | 2.0 | 4G | 4G [docker-compose.yaml:83-85]() |

Sources: [docker-compose.yaml:83-86](), [docker-compose.yaml:124-128]()

## Kubernetes and Helm Deployment

For production orchestrations, Firecrawl provides both raw Kubernetes manifests (`examples/kubernetes/cluster-install/`) and a fully-configurable Helm chart (`examples/kubernetes/firecrawl-helm/`).

### Kubernetes Manifests & Deployments
The Kubernetes API deployment utilizes health probes mapped to `livenessController` and `readinessController` handlers defined in `apps/api/src/controllers/health.ts` [apps/api/src/controllers/health.ts:1-11]() and exposed via router routes [apps/api/src/routes/v0.ts:41-42]():

```yaml
livenessProbe:
  httpGet:
    path: /health/liveness
    port: 3002
  initialDelaySeconds: 30
  periodSeconds: 30
readinessProbe:
  httpGet:
    path: /health/readiness
    port: 3002
  initialDelaySeconds: 30
  periodSeconds: 30
```

Sources: [examples/kubernetes/cluster-install/api.yaml:1-72](), [apps/api/src/controllers/health.ts:1-11](), [apps/api/src/routes/v0.ts:41-42]()

### Helm Chart Configuration
The Helm chart dynamically generates ConfigMaps and Deployments via templates such as `examples/kubernetes/firecrawl-helm/templates/configmap.yaml` [examples/kubernetes/firecrawl-helm/templates/configmap.yaml:1-50]() and `examples/kubernetes/firecrawl-helm/templates/deployment.yaml` [examples/kubernetes/firecrawl-helm/templates/deployment.yaml:1-63](), supporting modular activation of background workers (`extractWorker`, `nuqPrefetchWorker`, `cclogWorker`) and external service endpoints.

Sources: [examples/kubernetes/firecrawl-helm/README.md:1-179](), [examples/kubernetes/firecrawl-helm/templates/configmap.yaml:1-50](), [examples/kubernetes/firecrawl-helm/templates/deployment.yaml:1-63]()

## Deployment Process and Verification

### 1. Launching via Docker Compose
Build custom images and spin up the stack in detached mode:
```bash
docker compose build
docker compose up -d
```
The API is exposed on port `3002` [docker-compose.yaml:118-119]().

### 2. Health Verification
Verify that dependent services like RabbitMQ pass their internal diagnostics healthcheck [docker-compose.yaml:151-156]() and that the API readiness probe returns successfully:
```bash
curl --fail --silent --show-error http://localhost:3002/health/readiness
```

Sources: [docker-compose.yaml:146-164](), [apps/api/src/controllers/health.ts:8-11]()

---

# Page: Client SDK Setup

# Client SDK Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/js-sdk/firecrawl/README.md](apps/js-sdk/firecrawl/README.md)
- [apps/js-sdk/firecrawl/package.json](apps/js-sdk/firecrawl/package.json)
- [apps/js-sdk/firecrawl/src/v2/types.ts](apps/js-sdk/firecrawl/src/v2/types.ts)
- [apps/python-sdk/README.md](apps/python-sdk/README.md)
- [apps/python-sdk/firecrawl/__init__.py](apps/python-sdk/firecrawl/__init__.py)
- [apps/python-sdk/firecrawl/client.py](apps/python-sdk/firecrawl/client.py)
- [apps/python-sdk/firecrawl/v2/client.py](apps/python-sdk/firecrawl/v2/client.py)
- [apps/python-sdk/firecrawl/v2/client_async.py](apps/python-sdk/firecrawl/v2/client_async.py)
- [apps/python-sdk/firecrawl/v2/types.py](apps/python-sdk/firecrawl/v2/types.py)

</details>



This page provides quick start instructions for installing and configuring Firecrawl's official client SDKs. It covers package installation, credential configuration, and basic client initialization for JavaScript/TypeScript and Python environments.

For comprehensive SDK usage patterns, API method documentation, and advanced features, see [Client SDKs]().

---

## Available SDKs

Firecrawl provides official client implementations across multiple ecosystems, abstracting away versioning complexities with v2 as the default:

| SDK | Package Name | Language | Min Version | Repository Path |
|-----|--------------|----------|-------------|-----------------|
| JavaScript/TypeScript | `@mendable/firecrawl-js` | TypeScript | Node.js ≥18.0.0 | `apps/js-sdk/firecrawl/` |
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

The SDK exports a unified `Firecrawl` client that instantiates the underlying logic defined in `apps/js-sdk/firecrawl/src/v2/types.ts`:

```typescript
import { Firecrawl } from '@mendable/firecrawl-js';

const app = new Firecrawl({
  apiKey: 'fc-your-api-key-here',
  apiUrl: 'https://api.firecrawl.dev'
});

// Execute v2 scrape
const doc = await app.scrape('https://example.com', { formats: ['markdown'] });
```

Sources: [apps/js-sdk/firecrawl/src/v2/types.ts:254-277]()

### SDK Architecture (Code Entity Space)

```mermaid
graph TD
    Entry["apps/js-sdk/firecrawl/package.json"] --> FirecrawlClass["class Firecrawl"]
    FirecrawlClass --> V2Client["class FirecrawlClient<br/>apps/js-sdk/firecrawl/src/v2/types.ts"]
    
    subgraph "Transport and Validation"
        V2Client --> HttpClient["HttpClient"]
        HttpClient --> Axios["axios"]
        V2Client --> Zod["zod schema validation"]
    end
```
Sources: [apps/js-sdk/firecrawl/package.json:28-34](), [apps/js-sdk/firecrawl/src/v2/types.ts:254-277]()

---

## Python SDK Setup

### Installation

Install via pip:

```bash
pip install firecrawl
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

Sources: [apps/python-sdk/firecrawl/__init__.py:9-11](), [apps/python-sdk/firecrawl/v2/client.py:124-172]()

### Client Class Hierarchy (Code Entity Space)

```mermaid
graph TD
    Init["apps/python-sdk/firecrawl/__init__.py"] --> SyncClient["class FirecrawlClient<br/>apps/python-sdk/firecrawl/v2/client.py"]
    Init --> AsyncClient["class AsyncFirecrawlClient<br/>apps/python-sdk/firecrawl/v2/client_async.py"]
    
    SyncClient --> HttpClientPy["class HttpClient<br/>apps/python-sdk/firecrawl/v2/utils/http_client.py"]
    AsyncClient --> AsyncHttpClientPy["class AsyncHttpClient<br/>apps/python-sdk/firecrawl/v2/utils/http_client_async.py"]
    
    SyncClient --> Watcher["class Watcher<br/>apps/python-sdk/firecrawl/v2/watcher.py"]
    AsyncClient --> AsyncWatcher["class AsyncWatcher<br/>apps/python-sdk/firecrawl/v2/watcher_async.py"]
```
Sources: [apps/python-sdk/firecrawl/__init__.py:9-14](), [apps/python-sdk/firecrawl/v2/client.py:113-172](), [apps/python-sdk/firecrawl/v2/client_async.py:107-135]()

### Logging Configuration

Logging is controlled by `FIRECRAWL_LOGGING_LEVEL`:

```bash
export FIRECRAWL_LOGGING_LEVEL=DEBUG
```

The `setup_logging()` function in `apps/python-sdk/firecrawl/__init__.py` attaches a console handler or a `NullHandler`.

Sources: [apps/python-sdk/firecrawl/__init__.py:79-105]()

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
    
    User->>SDK: "new FirecrawlClient(options)"
    SDK->>Env: "read FIRECRAWL_API_KEY"
    SDK->>Env: "read FIRECRAWL_API_URL"
    alt options.apiKey provided
        SDK->>SDK: "assign options.apiKey"
    else
        SDK->>Env: "fallback to process.env"
    end
    SDK-->>User: "client instance ready"
```
Sources: [apps/python-sdk/firecrawl/v2/client.py:124-150]()

---

## Dependency Overview

### JavaScript/TypeScript Dependencies
- `axios`: HTTP request transport [apps/js-sdk/firecrawl/package.json:29]()
- `zod`: Runtime schema validation [apps/js-sdk/firecrawl/package.json:31]()
- `zod-to-json-schema`: Conversion for LLM extraction payloads [apps/js-sdk/firecrawl/package.json:32]()

Sources: [apps/js-sdk/firecrawl/package.json:28-34]()

### Python Dependencies
- `pydantic`: Model validation and serialization [apps/python-sdk/v2/types.py:16-24]()

Sources: [apps/python-sdk/v2/types.py:16-24]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/api/.env.example](apps/api/.env.example)
- [apps/api/.gitignore](apps/api/.gitignore)
- [apps/api/knip.config.ts](apps/api/knip.config.ts)
- [apps/api/src/config.ts](apps/api/src/config.ts)
- [apps/api/src/lib/__tests__/vercel-marketplace-config.test.ts](apps/api/src/lib/__tests__/vercel-marketplace-config.test.ts)
- [apps/api/src/lib/anthropic-federation.ts](apps/api/src/lib/anthropic-federation.ts)
- [apps/api/src/lib/generic-ai.ts](apps/api/src/lib/generic-ai.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts)
- [apps/api/src/search/tool-intent.ts](apps/api/src/search/tool-intent.ts)
- [examples/kubernetes/cluster-install/secret.yaml](examples/kubernetes/cluster-install/secret.yaml)
- [examples/kubernetes/firecrawl-helm/templates/secret.yaml](examples/kubernetes/firecrawl-helm/templates/secret.yaml)
- [examples/kubernetes/firecrawl-helm/values.yaml](examples/kubernetes/firecrawl-helm/values.yaml)

</details>



This document provides a complete reference for environment variables, feature flags, and configuration options within the Firecrawl codebase (`apps/api/src/config.ts`). It details how the system is parameterized across local, Docker, and Kubernetes deployments, and how external service integrations, billing layers, keyless tiers, and AI providers are configured.

---

## Configuration Architecture

Firecrawl employs a centralized configuration pattern backed by strict Zod schema validation [apps/api/src/config.ts:2-108](). Raw environment variables are parsed, preprocessed using custom codecs (such as `delimitedList`, `emptyStringAsUndefined`, `emptyStringAsDefault`, and `blankStringAsUnset`), and exposed as a typed `config` object [apps/api/src/config.ts:6-42]().

### Configuration Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        DotEnv["".env and .env.example""]
        SysEnv["System Environment Variables"]
        DockerComp["docker-compose.yaml environment definitions"]
    end

    subgraph "Code Entity Space"
        ConfigTS["apps/api/src/config.ts"]
        ZodSchema["configSchema (Zod Object)"]
        Codecs["delimitedList / emptyStringAsUndefined"]
    end

    subgraph "System Consumption Space"
        AuthMW["authMiddleware (shared.ts)"]
        ScrapeURL["scrapeURL Orchestrator"]
        AutumnSvc["AutumnService (autumn.service.ts)"]
        GetModel["getModel() (generic-ai.ts)"]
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
    ConfigTS -- "export const config" --> GetModel
```

**Sources:** [apps/api/src/config.ts:1-71](), [apps/api/src/lib/generic-ai.ts:1-29]()

---

## Core Application Settings

These variables control application server binding, logging, internal service discovery, and production mode flags.

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST` | `localhost` | Bind address for the Express server [apps/api/src/config.ts:111](). |
| `PORT` | `3002` | Port for the main API server [apps/api/src/config.ts:112](). |
| `ENV` | `undefined` | Environment name descriptor (e.g. `local`, `test`, `production`) [apps/api/src/config.ts:110](). |
| `IS_PRODUCTION` | `undefined` | Boolean flag (`stringbool`) enabling production-specific optimizations [apps/api/src/config.ts:113](). |
| `IS_KUBERNETES` | `undefined` | Boolean flag indicating execution inside a Kubernetes cluster [apps/api/src/config.ts:114](). |
| `LOGGING_LEVEL` | `undefined` | Verbosity level (`NONE`, `ERROR`, `WARN`, `INFO`, `DEBUG`, `TRACE`) [apps/api/src/config.ts:118](), [apps/api/.env.example:148-154](). |
| `FIRECRAWL_APP_HOST` | `firecrawl-app-service` | Internal service host reference [apps/api/src/config.ts:115](). |
| `FIRECRAWL_APP_PORT` | `3002` | Internal service port reference [apps/api/src/config.ts:116](). |
| `FIRECRAWL_APP_SCHEME` | `http` | Protocol scheme for internal service calls [apps/api/src/config.ts:117](). |
| `EXPRESS_TRUST_PROXY` | `undefined` | Numeric setting for Express `trust proxy` configuration [apps/api/src/config.ts:150](). |

**Sources:** [apps/api/src/config.ts:108-151](), [apps/api/.env.example:1-4](), [apps/api/.env.example:148-154]()

---

## Keyless Tier & Rate Limiting Configuration

Firecrawl supports unauthenticated (keyless) tiers with daily quotas, protected by IP verification and threat protection layers.

| Variable | Default | Description |
|----------|---------|-------------|
| `KEYLESS_CREDITS_PER_DAY` | `undefined` | Non-negative integer capping keyless credits per IP/day [apps/api/src/config.ts:154](). |
| `KEYLESS_REQUESTS_PER_DAY` | `undefined` | Non-negative integer capping keyless requests per IP/day [apps/api/src/config.ts:155](). |
| `KEYLESS_PROXY_SECRET` | `undefined` | Shared secret allowing trusted proxies (e.g., MCP server) to forward real client IPs via `x-firecrawl-keyless-ip` [apps/api/src/config.ts:156-159](). |
| `KEYLESS_CONVERSION_HMAC_SECRET` | `undefined` | Dedicated HMAC key (min 32 chars) for anonymizing quota-exhaustion events [apps/api/src/config.ts:163](). |
| `KEYLESS_SIGNUP_LINK_KEYS` | `undefined` | Comma-separated base64 16-byte AES keys for keyless signup tokens (`firecrawl.dev/k/<token>`) [apps/api/src/config.ts:169-179](). |

**Sources:** [apps/api/src/config.ts:152-179]()

---

## Billing and Credit Management (Autumn & Firebill)

Firecrawl uses **Autumn** (`AutumnService`) for credit tracking and plan enforcement, alongside the **firebill** subsystem for high-throughput partner billing routing.

### Billing Routing Architecture

```mermaid
graph LR
    subgraph "Natural Language Space"
        ApiReq[""API Request (/v2/scrape, /v2/search)""]
    end

    subgraph "Code Entity Space"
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

**Sources:** [apps/api/src/services/autumn/autumn.service.ts:37-66]()

### Billing Configuration Variables

| Variable | Description |
|----------|-------------|
| `AUTUMN_SECRET_KEY` | Secret API key for authenticating with the Autumn billing service. |
| `CREDITS_FEATURE_ID` | Feature identifier for general scraping credits (`CREDITS`) [apps/api/src/services/autumn/autumn.service.ts:38](). |
| `SEARCH_CREDITS_FEATURE_ID` | Feature identifier for search-specific credits (`SEARCH_CREDITS`) [apps/api/src/services/autumn/autumn.service.ts:39](). |
| `FIREBILL_URL` | Base URL for the firebill billing proxy service. |
| `FIREBILL_SECRET` | Shared authentication secret for firebill. |
| `FIREBILL_ROLLOUT_PERCENT` | Percentage rollout for routing organization billing through firebill. |

**Sources:** [apps/api/src/services/autumn/autumn.service.ts:37-41]()

---

## AI Provider & Agent Configuration

AI-driven features, extraction, and agent hints middleware are parameterized via dedicated environment variables and routing layers (`apps/api/src/lib/generic-ai.ts`, `apps/api/src/lib/anthropic-federation.ts`).

### AI Provider Routing Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        PromptReq[""LLM Extraction / Agent Request""]
        TeamReq[""Team with US-Only Restriction""]
    end

    subgraph "Code Entity Space"
        GetModel["getModel() (generic-ai.ts)"]
        CreateFed["createFederatedAnthropic() (anthropic-federation.ts)"]
        UsOpenAI["usOpenAI / usVertex"]
        ProviderList["providerList[provider]"]
    end

    subgraph "Environment Variables"
        OAI["OPENAI_API_KEY / OPENAI_BASE_URL"]
        AntFed["ANTHROPIC_FEDERATION_RULE_ID / ANTHROPIC_ORGANIZATION_ID"]
        UsOAI["OPENAI_US_API_KEY"]
    end

    PromptReq --> GetModel
    TeamReq --> GetModel
    OAI --> ProviderList
    AntFed --> CreateFed
    CreateFed --> ProviderList
    UsOAI --> UsOpenAI
    GetModel --> ProviderList
    GetModel --> UsOpenAI
```

**Sources:** [apps/api/src/lib/generic-ai.ts:1-170](), [apps/api/src/lib/anthropic-federation.ts:1-55]()

### AI and Agent Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | `undefined` | API key for OpenAI and compatible LLM providers [apps/api/.env.example:73]() |
| `OPENAI_BASE_URL` | `undefined` | Custom endpoint for OpenAI-compatible LLM inference [apps/api/src/lib/generic-ai.ts:54]() |
| `ANTHROPIC_API_KEY` | `undefined` | API key for direct Anthropic Claude integration [apps/api/src/search/tool-intent.ts:31-35]() |
| `ANTHROPIC_FEDERATION_RULE_ID` | `undefined` | Workload identity federation rule ID for Anthropic [apps/api/src/lib/anthropic-federation.ts:33-49]() |
| `ANTHROPIC_ORGANIZATION_ID` | `undefined` | Organization ID for Anthropic OIDC federation [apps/api/src/lib/anthropic-federation.ts:33-49]() |
| `OPENAI_US_API_KEY` | `undefined` | Dedicated US-region endpoint API key for OpenAI [apps/api/src/lib/generic-ai.ts:80-85]() |
| `TYPESAFE_API_KEY` | `undefined` | TypeSafe API key for search filtering and branding decisions [apps/api/.env.example:75]() |

**Sources:** [apps/api/src/lib/generic-ai.ts:1-170](), [apps/api/src/lib/anthropic-federation.ts:1-55](), [apps/api/.env.example:71-78]()

---

## Kubernetes and Helm Configuration

For deployments utilizing Kubernetes and Helm charts (`examples/kubernetes/firecrawl-helm/values.yaml`), environment parameters and resource allocations are structured across services such as `api`, `worker`, `extractWorker`, and `nuqWorker`.

| Helm Config Key | Default / Example | Description |
|-----------------|-------------------|-------------|
| `api.replicaCount` | `1` | Replica count for the main API deployment [examples/kubernetes/firecrawl-helm/values.yaml:7]() |
| `worker.replicaCount` | `1` | Replica count for general background workers [examples/kubernetes/firecrawl-helm/values.yaml:17]() |
| `extractWorker.replicaCount` | `1` | Replica count for LLM extraction worker processes [examples/kubernetes/firecrawl-helm/values.yaml:29]() |
| `nuqWorker.replicaCount` | `5` | Replica count for NuQ queue worker processes [examples/kubernetes/firecrawl-helm/values.yaml:40]() |
| `config.NUM_WORKERS_PER_QUEUE` | `8` | Parallel job concurrency per queue [examples/kubernetes/firecrawl-helm/values.yaml:140]() |
| `config.USE_DB_AUTHENTICATION` | `false` | Toggles Supabase/Postgres database authentication [examples/kubernetes/firecrawl-helm/values.yaml:149]() |

**Sources:** [examples/kubernetes/firecrawl-helm/values.yaml:1-194]()

---

# Page: System Architecture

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

# Page: Service Components

# Service Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/package.json](apps/api/package.json)
- [apps/api/pnpm-lock.yaml](apps/api/pnpm-lock.yaml)
- [apps/playwright-service-ts/package.json](apps/playwright-service-ts/package.json)
- [apps/playwright-service-ts/pnpm-lock.yaml](apps/playwright-service-ts/pnpm-lock.yaml)
- [apps/playwright-service-ts/pnpm-workspace.yaml](apps/playwright-service-ts/pnpm-workspace.yaml)

</details>



This page documents the individual services that comprise the Firecrawl distributed system. Each service has specific responsibilities, ranging from handling incoming HTTP requests and WebSocket connections to processing background queues, managing browser automation instances, and persisting job state across relational, caching, and message-broker layers.

## Service Architecture Overview

Firecrawl is structured as a distributed microservice architecture where core components communicate over Redis, PostgreSQL (`nuq-postgres`), and RabbitMQ `[docker-compose.yaml:24-61]`. The API server (`apps/api`) acts as the entry point, while dedicated worker processes handle asynchronous tasks such as web crawling, LLM-based extraction, deep research, and URL monitoring.

### Diagram: System-Wide Service Topology to Code Entities

```mermaid
graph TB
    subgraph "API & Gateway Layer"
        API["API Server<br/>(apps/api/src/index.ts)"]
    end
    
    subgraph "Background Workers"
        QueueWorker["queue-worker<br/>(apps/api/src/services/queue-worker.ts)"]
        ScrapeWorker["nuq-worker<br/>(apps/api/src/services/worker/nuq-worker.ts)"]
        ExtractWorker["extract-worker<br/>(apps/api/src/services/extract-worker.ts)"]
        IndexWorker["index-worker<br/>(apps/api/src/services/indexing/index-worker.ts)"]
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

The API server is the primary control plane for Firecrawl. Built as an Express application, it orchestrates client requests across API versions (`v0`, `v1`, `v2`), enforces authentication, computes rate limits, and enqueues jobs into BullMQ and the NuQ queue system `[docker-compose.yaml:96-128]`.

### Service Configuration & Initialization

- **Host & Port**: Configured via environment variables `HOST` (`0.0.0.0`) and `PORT` / `INTERNAL_PORT` (default `3002`) `[docker-compose.yaml:100-101]()`.
- **Harness Startup**: Launched via `node dist/src/harness.js --start-docker` in self-hosted and local environments `[docker-compose.yaml:123]()`.
- **Dependencies**: Depends on `redis`, `playwright-service`, `rabbitmq`, and optionally `nuq-postgres` (`nuq-postgres` is required unless `NUQ_BACKEND=fdb` is active) `[docker-compose.yaml:107-118]()`.

**Sources:** `[docker-compose.yaml:96-128]()`, `[apps/api/package.json:7-11]()`

---

## Worker Services

Firecrawl separates job execution into distinct background workers to isolate workloads and prevent resource starvation. Each worker consumes from specific Redis, PostgreSQL, or RabbitMQ queues defined in package scripts `[apps/api/package.json:22-39]`.

### Worker Process Mapping

| Worker Process | Associated Script Command | Primary Operational Responsibility |
|----------------|---------------------------|-------------------------------------|
| `queue-worker` | `worker:production` `[apps/api/package.json:23]()` | Executes Deep Research and LLM text generation workflows. |
| `nuq-worker` | `nuq-worker:production` `[apps/api/package.json:25]()` | Consumes from the NuQ `scrapeQueue` for parallel crawling and scraping. |
| `nuq-fdb-worker` | `nuq-fdb-worker:production` `[apps/api/package.json:27]()` | FoundationDB-backed scraping operations when `NUQ_BACKEND=fdb` `[docker-compose.yaml:58-60]()`. |
| `nuq-prefetch-worker` | `nuq-prefetch-worker:production` `[apps/api/package.json:29]()` | Prefetches and prepares URLs for queued extraction operations. |
| `nuq-reconciler-worker` | `nuq-reconciler-worker:production` `[apps/api/package.json:31]()` | Reconciles crawl state discrepancies across distributed worker nodes. |
| `cclog-worker` | `cclog-worker:production` `[apps/api/package.json:33]()` | Manages centralized job logging, Pub/Sub publishing, and persistence. |
| `extract-worker` | `extract-worker:production` `[apps/api/package.json:35]()` | Handles asynchronous LLM-powered structured extraction tasks. |
| `index-worker` | `index-worker:production` `[apps/api/package.json:37]()` | Manages billing synchronization, precrawl job budgeting, and periodic syncing. |
| `zdr-worker` | `zdr-worker:production` `[apps/api/package.json:39]()` | Executes URL change monitoring, content diffing, and judgment logic. |

**Sources:** `[apps/api/package.json:22-39]()`, `[docker-compose.yaml:58-60]()`

---

## Playwright Service

The `playwright-service` runs as an isolated TypeScript Express application (`apps/playwright-service-ts/api.ts`) providing headless browser automation to the API server and scrape workers `[apps/playwright-service-ts/package.json:1-34]`.

### Implementation Details & Concurrency Control

- **Browser Initialization**: Launches a persistent Chromium instance via `chromium.launch` with security flags `--no-sandbox`, `--disable-setuid-sandbox`, and `--disable-dev-shm-usage` `[apps/playwright-service-ts/package.json:22]()`.
- **Concurrency Limiting**: Uses a custom semaphore implementation initialized with `MAX_CONCURRENT_PAGES` to queue and throttle simultaneous page evaluations.
- **SSRF Prevention**: Validates incoming and redirect URLs via helper utilities to block private/internal IP ranges unless `ALLOW_LOCAL_WEBHOOKS=true`.
- **Proxy-Chain Integration**: Spins up an internal proxy via `proxy-chain` to inspect and secure target requests before hitting upstream proxies `[apps/playwright-service-ts/package.json:23]()`.
- **Content Filtering**: Automatically aborts requests matching ad-serving domains and blocks heavy media assets when configured `[apps/playwright-service-ts/package.json:24]()`.

### Diagram: Playwright Execution Flow to Code Entities

```mermaid
sequenceDiagram
    participant Worker as "nuq-worker"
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

**Sources:** `[apps/playwright-service-ts/package.json:1-34]()`, `[apps/api/package.json:24-31]()`

---

## Scraping Engines and Secure Networking

The scraping subsystem (`apps/api/src/scraper/scrapeURL`) supports multiple execution engines, including `fetch`, `playwright`, and `fire-engine`. Network requests enforce rigorous security guardrails.

### Secure Fetch and Undici Dispatchers

- **Robust Fetch**: Implemented with retry logic, abort signals, and JSON validation schemas.
- **Private IP Rejection**: Composed via Undici dispatchers to block private IP literals and `localhost` targets across redirects unless `ALLOW_LOCAL_WEBHOOKS=true`.
- **Socket Inspection**: Binds to socket connection events to immediately destroy sockets resolving to private IP ranges at the TCP level.

**Sources:** `[apps/api/package.json:152]()`

---

## Data Layer Services

Firecrawl relies on a multi-tier persistence and messaging topology:

1. **Redis (`redis:alpine`)**: Handles BullMQ job states, rate-limiting counters, and ephemeral caching (`REDIS_URL`) `[apps/api/package.json:123]()`.
2. **PostgreSQL (`nuq-postgres`)**: Acts as the primary relational store for the NuQ crawl and job queue system, utilizing Drizzle ORM `[apps/api/package.json:114, 138]()`.
3. **RabbitMQ (`rabbitmq:3-management`)**: Serves as the message broker for the NuQ queue system (`NUQ_RABBITMQ_URL`) `[apps/api/package.json:101]()`.
4. **FoundationDB**: Optional distributed key-value store (`foundationdb:7.3.63`) utilized as an experimental high-concurrency queue backend when `NUQ_BACKEND=fdb` `[apps/api/package.json:119]()`.

**Sources:** `[apps/api/package.json:101, 114, 119, 123, 138]()`, `[docker-compose.yaml:24-61]()`

---

# Page: Queue and Worker System

# Queue and Worker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/services/queue-service.ts](apps/api/src/services/queue-service.ts)
- [apps/api/src/services/worker/scrape-worker.ts](apps/api/src/services/worker/scrape-worker.ts)

</details>



## Purpose and Scope

This document details Firecrawl's distributed queue and worker architecture, which manages asynchronous execution across specialized background worker processes. The system utilizes a dual-queue strategy: **BullMQ** (Redis-backed) for complex, multi-step workflows like Deep Research, LLM text generation, billing retry management, and pre-crawl operations; and **NuQ** (Novel Queue, backed by PostgreSQL and RabbitMQ) for high-throughput, concurrent web scraping tasks.

For related subsystems, see [3.4 Rate Limiting and Concurrency Control]() and [3.5 Billing and Credit Management]().

---

## Architecture Overview

The queue infrastructure separates high-throughput web scraping from analytical and AI workflows using dedicated backing stores and worker daemons. Redis connections are standardized via `getRedisConnection()` with `maxRetriesPerRequest: null` to support BullMQ protocols [apps/api/src/services/queue-service.ts:17-27]().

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

Redis connections are managed via `getRedisConnection()` in `apps/api/src/services/queue-service.ts`, configuring `maxRetriesPerRequest: null` [apps/api/src/services/queue-service.ts:17-27]().

| Queue Variable | Queue Name Key | Purpose | Retention Policy |
|----------------|----------------|---------|------------------|
| `deepResearchQueue` | `{deepResearchQueue}` | Multi-step web research operations | Completed: 25h, Failed: 25h [apps/api/src/services/queue-service.ts:64-82]() |
| `generateLlmsTxtQueue` | `{generateLlmsTxtQueue}` | LLMs.txt site documentation generation | Completed: 25h, Failed: 25h [apps/api/src/services/queue-service.ts:47-62]() |
| `billingQueue` | `{billingQueue}` | Team credit ledger updates | Completed: 1m, Failed: 1h [apps/api/src/services/queue-service.ts:84-99]() |
| `precrawlQueue` | `{precrawlQueue}` | Pre-indexing and crawl preparation | Completed: 24h, Failed: 24h [apps/api/src/services/queue-service.ts:123-138]() |
| `firebillTrackRetryQueue` | `{firebillTrackRetryQueue}` | Unconfirmed billing usage retry events | Completed: 1h, Failed: 7 days [apps/api/src/services/queue-service.ts:101-121]() |

The Bull Board administrative dashboard is mounted in `apps/api/src/index.ts` using `ExpressAdapter` and `BullMQAdapter` [apps/api/src/index.ts:45-50]() at `/admin/${config.BULL_AUTH_KEY}/queues` [apps/api/src/index.ts:115-121]().

**Sources:** [apps/api/src/services/queue-service.ts:1-138](), [apps/api/src/index.ts:45-121]()

---

## NuQ Custom Queue System

NuQ is optimized for high-volume execution of single-URL and crawl-split scrape jobs via `scrape-worker.ts`. It isolates workload execution from the main API process and interfaces with PostgreSQL and RabbitMQ.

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
        Worker["scrape-worker.ts"]
        GroupClean["billScrapeJob / finishCrawlSuper"]
    end
    
    QScrape --> Prefetch
    Prefetch --> RMQ
    RMQ --> Worker
    Worker --> GroupClean
    QBacklog -->|"Reconciliation"| QScrape
```
**Sources:** [apps/nuq-postgres/nuq.sql:48-113](), [apps/api/src/services/worker/scrape-worker.ts:146-190]()

### Database Schema and Optimization

The schema defined in `apps/nuq-postgres/nuq.sql` relies on specialized partial indexes to maintain performance under millions of rows:

- `nuq.queue_scrape`: Stores active, queued, completed, and failed job states [apps/nuq-postgres/nuq.sql:48-64]().
- `nuq.queue_scrape_backlog`: Holds concurrency-throttled jobs temporarily [apps/nuq-postgres/nuq.sql:103-113]().
- `nuq_queue_scrape_queued_optimal_2_idx`: Optimized partial index for fetching queued jobs by priority and creation date [apps/nuq-postgres/nuq.sql:73]().

**Sources:** [apps/nuq-postgres/nuq.sql:34-127]()

---

## Worker Processes and Job Lifecycles

### queue-worker (`queue-worker.ts`)

The `queue-worker.ts` process consumes jobs from the BullMQ queues and handles long-running operations:
- **Deep Research Processing**: Manages execution of deep research tasks, continuously extending job locks to prevent expiration.
- **LLM Generation Processing**: Invokes generation pipelines and updates state records accordingly.

**Sources:** [apps/api/src/services/queue-worker.ts:1-229]()

### Scrape Worker (`scrape-worker.ts`)

The `scrape-worker.ts` process consumes jobs (`NuQJob<any>`) to execute scraping operations, handle billing resolution via `billScrapeJob()`, evaluate threat policies, and track credit consumption [apps/api/src/services/worker/scrape-worker.ts:146-199](). It integrates OpenTelemetry tracing (`withSpan`, `withTraceContextAsync`) and handles terminal state barriers (`SCRAPE_STATE_BARRIER_MS`) [apps/api/src/services/worker/scrape-worker.ts:99-125]().

**Sources:** [apps/api/src/services/worker/scrape-worker.ts:1-199]()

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

- [apps/api/src/__tests__/routes/deprecations-existing-routes.routes.test.ts](apps/api/src/__tests__/routes/deprecations-existing-routes.routes.test.ts)
- [apps/api/src/__tests__/routes/deprecations-sunset.routes.test.ts](apps/api/src/__tests__/routes/deprecations-sunset.routes.test.ts)
- [apps/api/src/__tests__/routes/v1-deprecations.routes.test.ts](apps/api/src/__tests__/routes/v1-deprecations.routes.test.ts)
- [apps/api/src/__tests__/snips/v1/deep-research.test.ts](apps/api/src/__tests__/snips/v1/deep-research.test.ts)
- [apps/api/src/__tests__/snips/v1/deprecation.test.ts](apps/api/src/__tests__/snips/v1/deprecation.test.ts)
- [apps/api/src/controllers/auth.ts](apps/api/src/controllers/auth.ts)
- [apps/api/src/controllers/v0/crawl.ts](apps/api/src/controllers/v0/crawl.ts)
- [apps/api/src/controllers/v0/scrape.ts](apps/api/src/controllers/v0/scrape.ts)
- [apps/api/src/controllers/v0/search.ts](apps/api/src/controllers/v0/search.ts)
- [apps/api/src/controllers/v1/extract.ts](apps/api/src/controllers/v1/extract.ts)
- [apps/api/src/controllers/v1/search.ts](apps/api/src/controllers/v1/search.ts)
- [apps/api/src/controllers/v2/extract.ts](apps/api/src/controllers/v2/extract.ts)
- [apps/api/src/lib/deprecations.ts](apps/api/src/lib/deprecations.ts)
- [apps/api/src/lib/permissions.ts](apps/api/src/lib/permissions.ts)

</details>



This page details the authentication flow, API key formats, AuthCreditUsageChunk (ACUC) structure, keyless free tier, rate limiting, and permission system in Firecrawl.

## Overview and High-Level Architecture

The authentication and authorization system in Firecrawl validates inbound requests across the REST API, manages team identities, enforces credit balances and rate limits via **Autumn**, and handles specialized access modes such as OAuth tokens, preview tokens, and keyless free-tier usage [apps/api/src/controllers/auth.ts:1-53](), [apps/api/src/routes/shared.ts:36-160]().

Title: "AuthSystemNaturalToCodeMapping"
```mermaid
graph TD
    Client[""ClientInboundRequest""] --> Express[""ExpressRouter<br/>(v1Router / v2Router)""]
    Express --> AuthMid[""authMiddleware<br/>(apps/api/src/routes/shared.ts)""]
    AuthMid --> AuthCtrl[""authenticateUser<br/>(apps/api/src/controllers/auth.ts)""]
    AuthCtrl --> GetACUC[""getACUC<br/>(apps/api/src/controllers/auth.ts)""]
    GetACUC --> Autumn[""AutumnService<br/>(apps/api/src/services/autumn/autumn.service.ts)""]
    AuthCtrl --> Permissions[""checkPermissions<br/>(apps/api/src/lib/permissions.ts)""]
```

Sources: [apps/api/src/controllers/auth.ts:1-53](), [apps/api/src/routes/shared.ts:36-160]()

## Authentication Flow

Requests to protected v1 and v2 routes pass through `authMiddleware`, which invokes `authenticateUser` to resolve credentials, evaluate team status, and attach the authorization context (`req.auth` and `req.acuc`) [apps/api/src/routes/shared.ts:10](), [apps/api/src/types.ts:168-172]().

Title: "FirecrawlAuthenticationAndAuthorizationSequence"
```mermaid
sequenceDiagram
    participant Client
    participant Express[""ExpressRouter<br/>(v1Router / v2Router)""]
    participant AuthMid[""authMiddleware<br/>(apps/api/src/routes/shared.ts)""]
    participant AuthCtrl[""authenticateUser<br/>(apps/api/src/controllers/auth.ts)""]
    participant GetACUC[""getACUC<br/>(apps/api/src/controllers/auth.ts)""]
    participant Cache[""RedisCache<br/>(acuc_purpose_key_mode)""]
    participant DB[""PostgresRPC<br/>(auth_credit_usage_chunk)""]
    participant Autumn[""AutumnService<br/>(apps/api/src/services/autumn/autumn.service.ts)""]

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
- **MCP Delegated Credentials**: Prefixed with `fcmcp_` and verified via `verifyMcpDelegatedCredential` using HMAC signatures [apps/api/src/controllers/auth.ts:48-58]().
- **Preview Tokens**: Mapped to a mock ACUC for playground or unauthenticated preview environments [apps/api/src/controllers/auth.ts:166-189]().

Sources: [apps/api/src/controllers/auth.ts:48-58](), [apps/api/src/controllers/auth.ts:102-105](), [apps/api/src/controllers/auth.ts:166-197]()

## AuthCreditUsageChunk (ACUC) Structure and Caching

The `AuthCreditUsageChunk` (ACUC) structure carries tenant metadata, permissions, limits, and feature flags [apps/api/src/controllers/auth.ts:35-51]().

Title: "ACUCCodeEntityMapping"
```mermaid
classDiagram
    class AuthCreditUsageChunk {
        +string team_id
        +number api_key_id
        +string org_id
        +TeamFlags flags
        +boolean is_banned
        +boolean is_extract
    }
    class TeamFlags {
        +boolean bypassCreditChecks
        +string scrapeZDR
        +string searchZDR
        +boolean ipWhitelist
    }
    AuthCreditUsageChunk *-- TeamFlags
```

- **Caching**: ACUC chunks are cached in Redis under `acuc_${credentialPurpose}_${api_key}_${is_extract ? "extract" : "scrape"}` with a 600-second TTL, protected against concurrent stampedes using Redlock (`redlock.using`) [apps/api/src/controllers/auth.ts:75-164]().
- **Fail-Open Policy**: If Autumn is unreachable when resolving team limits (`readTeamLimits`), the system falls back to `FAIL_OPEN_LIMITS` (concurrency limit 200, rate limit multiplier 2500) with a shortened 60-second TTL [apps/api/src/controllers/auth.ts:76-102]().

Sources: [apps/api/src/controllers/auth.ts:35-164](), [apps/api/src/types.ts:1-172]()

## Keyless Free Tier

For selected endpoints (e.g., `/scrape`, `/search`), Firecrawl provides a keyless tier for official SDKs, CLI, and MCP servers without an explicit API key [apps/api/src/lib/keyless.ts:23-28]().

- **Eligibility**: Gated per-IP using IPv4 addresses (`isKeylessIpEligible`) and filtered against suspicious reputation via Spur (`isKeylessIpSuspicious`) [apps/api/src/controllers/auth.ts:19-35]().
- **Quotas**: Enforced via daily request counts (`keyless_requests:*`) and daily credit limits (`keyless_credits:*`) stored in Redis [apps/api/src/lib/keyless.ts:1-50]().
- **Team Simulation**: Keyless requests execute under a synthetic team ID prefix `preview_keyless_<ip>`, mapping to a deterministic UUID via `keylessTeamId` [apps/api/src/controllers/auth.ts:19-29]().

Sources: [apps/api/src/controllers/auth.ts:19-35](), [apps/api/src/lib/keyless.ts:1-100]()

## Permission System and Restrictions

Before granting access, the middleware layers and helper utilities enforce granular security constraints:
- **IP Restrictions**: `checkIpRestriction` validates inbound client IPs against team allowlists [apps/api/src/controllers/auth.ts:35-35]().
- **Key-Endpoint Restrictions**: `checkKeyEndpointRestriction` ensures API keys are authorized for specific paths [apps/api/src/controllers/auth.ts:36-36]().
- **Static IP Egress Entitlements**: `ipWhitelistRefusal` verifies whether `us-whitelist` is enabled for static IP configurations [apps/api/src/lib/permissions.ts:59-70]().
- **Granular Permissions**: `checkPermissions` verifies Zero Data Retention (`zeroDataRetention`), `ignoreRobotsTxt`, `robotsUserAgent`, and threat protection options against team feature flags [apps/api/src/lib/permissions.ts:72-192]().

Sources: [apps/api/src/controllers/auth.ts:35-36](), [apps/api/src/lib/permissions.ts:59-192]()

## Rate Limiting and Credit Checks

Rate limits are enforced per minute via `rate-limiter-flexible` and Redis [apps/api/src/services/rate-limiter.ts:1-30]().

| Mode | Base Limit (RPM) | Scalable |
| :--- | :--- | :--- |
| `scrape` | 10 | Yes (Multiplier) |
| `crawl` | 2 | Yes (Multiplier) |
| `search` | 10 | Yes (Multiplier) |
| `extract` | 2 | Yes (Multiplier) |
| `crawlStatus` | 500 | Yes (Multiplier) |

- **Autumn Rate Limit Multipliers**: Authenticated teams calculate effective limits via `getAutumnRateLimiter(mode, multiplier, flags)`, scaling base rates by the team's Autumn plan multiplier [apps/api/src/services/rate-limiter.ts:1-50]().
- **Credit Validation**: `checkCreditsMiddleware` queries `autumnService.checkCredits` to ensure balance availability before job submission, clamping job limits downwards if remaining credits are insufficient [apps/api/src/routes/shared.ts:36-160]().

Sources: [apps/api/src/services/rate-limiter.ts:1-50](), [apps/api/src/routes/shared.ts:36-160]()

---

# Page: Rate Limiting and Concurrency Control

# Rate Limiting and Concurrency Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/fresh-feed.routes.test.ts](apps/api/src/__tests__/routes/fresh-feed.routes.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-paywall.test.ts](apps/api/src/__tests__/snips/v2/scrape-paywall.test.ts)
- [apps/api/src/controllers/v1/scrape.ts](apps/api/src/controllers/v1/scrape.ts)
- [apps/api/src/controllers/v1/types.ts](apps/api/src/controllers/v1/types.ts)
- [apps/api/src/controllers/v2/scrape.ts](apps/api/src/controllers/v2/scrape.ts)
- [apps/api/src/controllers/v2/types.ts](apps/api/src/controllers/v2/types.ts)
- [apps/api/src/lib/__tests__/fresh-feed-config.test.ts](apps/api/src/lib/__tests__/fresh-feed-config.test.ts)
- [apps/api/src/lib/permissions.test.ts](apps/api/src/lib/permissions.test.ts)
- [apps/api/src/lib/safe-mode.test.ts](apps/api/src/lib/safe-mode.test.ts)
- [apps/api/src/lib/safe-mode.ts](apps/api/src/lib/safe-mode.ts)
- [apps/api/src/main/runWebScraper.ts](apps/api/src/main/runWebScraper.ts)
- [apps/api/src/routes/fresh-feed.ts](apps/api/src/routes/fresh-feed.ts)
- [apps/api/src/services/logging/log_job.ts](apps/api/src/services/logging/log_job.ts)
- [apps/api/src/services/rate-limiter.ts](apps/api/src/services/rate-limiter.ts)

</details>



This document explains Firecrawl's rate limiting modes, team-level concurrency limits, and job priority calculation algorithms. These subsystems prevent resource exhaustion across distributed workers and ensure fair usage quotas across customer tiers.

For billing and credit-based limits, see [3.5 Billing and Credit Management](). For authentication and token verification details, see [3.3 Authentication and Authorization]().

---

## Overview

Firecrawl employs two primary mechanisms to protect cluster resources and guarantee service levels:
1. **Rate Limiting**: Enforces request-frequency thresholds (requests per minute) mapped to individual endpoints via `RateLimiterMode` and backed by Redis [apps/api/src/services/rate-limiter.ts:1-132]().
2. **Concurrency Control**: Restricts the number of simultaneous active operations (such as active scrapes or browser sessions) a team can execute, using Redis sorted sets and priority-based queue evaluation [apps/api/src/lib/job-priority.ts:1-76]().

Sources: [apps/api/src/services/rate-limiter.ts:1-132](), [apps/api/src/lib/job-priority.ts:1-76]()

---

## Rate Limiting Architecture

### Rate Limiter Modes and Base Limits

The system defines discrete operational modes via the `RateLimiterMode` enum [apps/api/src/types.ts:143-166](). Each mode maps to a base per-minute rate limit in `BASE_RATE_LIMITS` or a fallback entry in `fallbackRateLimits` [apps/api/src/services/rate-limiter.ts:21-70](). 

Authenticated teams fetch dynamic limits via `getAutumnRateLimiter`, which scales the base rate by the team's Autumn subscription multiplier (`base × multiplier`) [apps/api/src/services/rate-limiter.ts:112-132]().

Diagram: Rate Limiter Resolution Flow
```mermaid
graph TB
    subgraph "RateLimiterModes"
        ModeCrawl["RateLimiterMode.Crawl"]
        ModeScrape["RateLimiterMode.Scrape"]
        ModeSearch["RateLimiterMode.Search"]
        ModeMap["RateLimiterMode.Map"]
        ModeExtract["RateLimiterMode.Extract"]
    end

    subgraph "RateLimiterService"
        BaseLimits["BASE_RATE_LIMITS"]
        Fallbacks["fallbackRateLimits"]
        Builder["getAutumnRateLimiter()"]
    end

    subgraph "StorageLayer"
        RedisClient["redisRateLimitClient"]
    end

    ModeCrawl --> BaseLimits
    ModeScrape --> BaseLimits
    ModeSearch --> BaseLimits
    BaseLimits --> Builder
    Fallbacks --> Builder
    Builder --> RedisClient
```
Sources: [apps/api/src/types.ts:143-166](), [apps/api/src/services/rate-limiter.ts:21-132]()

### Rate Limiter Implementation

Rate limiting uses the `rate-limiter-flexible` library coupled with a dedicated Redis connection pool (`redisRateLimitClient`) [apps/api/src/services/rate-limiter.ts:1-17]().

* **Fallback Limits**: Unauthenticated preview tokens or misconfigured plans fall back to static limits defined in `fallbackRateLimits` (e.g., `scrape: 100`, `crawl: 15`) [apps/api/src/services/rate-limiter.ts:21-45]().
* **Overrides**: Organization-level flags can provide custom rate limit overrides bypassing both base scales and Autumn multipliers [apps/api/src/services/rate-limiter.ts:91-120]().

Sources: [apps/api/src/services/rate-limiter.ts:1-132]()

---

## Team-Level Concurrency and Job Priority

### Concurrency Tracking and Queue Status

Concurrency limits govern how many jobs can be processed simultaneously for a given team. The `queueStatusController` inspects active and queued workloads across Redis and FoundationDB (`nuq-router`) to expose real-time concurrency metrics [apps/api/src/controllers/v2/queue-status.ts:30-87]().

Diagram: Concurrency and Queue Status Flow
```mermaid
graph TD
    subgraph "QueueStatusController"
        Clean["cleanOldConcurrencyLimitEntries()"]
        GetActive["getConcurrencyLimitActiveJobsCount()"]
        GetWaiting["getConcurrencyQueueJobsCount()"]
        CheckFDB["isFdbTeam() / nuqFdbHealthCheck()"]
    end

    subgraph "ResponseGeneration"
        CalcJobs["jobsInQueue = active + waiting"]
        MaxLimit["maxConcurrency = req.acuc.concurrency_limit"]
    end

    Clean --> GetActive
    GetActive --> GetWaiting
    GetWaiting --> CheckFDB
    CheckFDB --> CalcJobs
    CalcJobs --> MaxLimit
```
Sources: [apps/api/src/controllers/v2/queue-status.ts:30-87](), [apps/api/src/services/worker/nuq-router.ts:89-104]()

### Job Priority Calculation

When teams exceed their active capacity, incoming jobs are ordered using `getJobPriority` [apps/api/src/lib/job-priority.ts:34-76](). Priority is dynamically evaluated based on the team's current queue length and their subscription plan tier.

The plan tier is inferred from the team's Autumn rate-limit multiplier using `inferPlanPriorityFromMultiplier` [apps/api/src/services/rate-limiter.ts:177-186]().

Diagram: Job Priority Evaluation Flow
```mermaid
graph TD
    Start["getJobPriority()"] --> CheckSet["redisEvictConnection.scard(setKey)"]
    CheckSet --> ResolveMult["getACUCTeam() -> rate_limit_multiplier"]
    ResolveMult --> InferPlan["inferPlanPriorityFromMultiplier()"]
    InferPlan --> TierLookup["PLAN_PRIORITY_TIERS (bucketLimit, planModifier)"]
    TierLookup --> Evaluate{"setLength <= bucketLimit?"}
    Evaluate -->|Yes| ReturnBase["Return basePriority (10)"]
    Evaluate -->|No| Calculate["Math.ceil(basePriority + (setLength - bucketLimit) * planModifier)"]
```
Sources: [apps/api/src/lib/job-priority.ts:34-76](), [apps/api/src/services/rate-limiter.ts:143-186]()

Plans dictate strict limits through predefined tier structures (`PLAN_PRIORITY_TIERS`):
* **Free**: Min Multiplier `1`, Bucket Limit `25`, Plan Modifier `0.5` [apps/api/src/services/rate-limiter.ts:159]()
* **Hobby**: Min Multiplier `10`, Bucket Limit `100`, Plan Modifier `0.3` [apps/api/src/services/rate-limiter.ts:160-165]()
* **Standard**: Min Multiplier `50`, Bucket Limit `200`, Plan Modifier `0.2` [apps/api/src/services/rate-limiter.ts:166]()
* **Growth**: Min Multiplier `500`, Bucket Limit `400`, Plan Modifier `0.1` [apps/api/src/services/rate-limiter.ts:167]()
* **Scale**: Min Multiplier `1000`, Bucket Limit `400`, Plan Modifier `0.1` [apps/api/src/services/rate-limiter.ts:168]()
* **Enterprise**: Min Multiplier `2500`, Bucket Limit `1000`, Plan Modifier `0.05` [apps/api/src/services/rate-limiter.ts:169]()

Sources: [apps/api/src/services/rate-limiter.ts:143-186]()

---

## Route-Level Enforcement

API routes enforce limits through explicit Express middleware before executing controller handlers. For instance, in v1 routes (`[apps/api/src/routes/v1.ts:50-93]()`), requests pass through:
1. `authMiddleware`: Resolves token/API key, validates rate limits via `RateLimiterMode`, and attaches the `AuthCreditUsageChunk` (ACUC).
2. `checkCreditsMiddleware`: Verifies credit availability via Autumn, adjusting limits or rejecting with `402 Payment Required` if quotas or per-key limits are exhausted [apps/api/src/routes/shared.ts:46-172]().

Sources: [apps/api/src/routes/v1.ts:50-93](), [apps/api/src/routes/shared.ts:46-172]()

---

# Page: Billing and Credit Management

# Billing and Credit Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-server.yml](.github/workflows/test-server.yml)
- [apps/api/src/__tests__/snips/lib.ts](apps/api/src/__tests__/snips/lib.ts)
- [apps/api/src/__tests__/snips/v2/exchange-routing.test.ts](apps/api/src/__tests__/snips/v2/exchange-routing.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-x-twitter.test.ts](apps/api/src/__tests__/snips/v2/scrape-x-twitter.test.ts)
- [apps/api/src/db/rpc.ts](apps/api/src/db/rpc.ts)
- [apps/api/src/lib/scrape-billing.test.ts](apps/api/src/lib/scrape-billing.test.ts)
- [apps/api/src/lib/scrape-billing.ts](apps/api/src/lib/scrape-billing.ts)
- [apps/api/src/lib/x-twitter-url.ts](apps/api/src/lib/x-twitter-url.ts)
- [apps/api/src/services/alexandria/access.ts](apps/api/src/services/alexandria/access.ts)
- [apps/api/src/services/autumn/__tests__/autumn.service.test.ts](apps/api/src/services/autumn/__tests__/autumn.service.test.ts)
- [apps/api/src/services/autumn/__tests__/firebill.transport.test.ts](apps/api/src/services/autumn/__tests__/firebill.transport.test.ts)
- [apps/api/src/services/autumn/__tests__/mcp-credits.test.ts](apps/api/src/services/autumn/__tests__/mcp-credits.test.ts)
- [apps/api/src/services/autumn/autumn.service.ts](apps/api/src/services/autumn/autumn.service.ts)
- [apps/api/src/services/autumn/firebill.ts](apps/api/src/services/autumn/firebill.ts)
- [apps/api/src/services/autumn/types.ts](apps/api/src/services/autumn/types.ts)
- [apps/api/src/services/billing/__tests__/batch_billing.test.ts](apps/api/src/services/billing/__tests__/batch_billing.test.ts)
- [apps/api/src/services/billing/__tests__/credit_billing.test.ts](apps/api/src/services/billing/__tests__/credit_billing.test.ts)
- [apps/api/src/services/billing/batch_billing.ts](apps/api/src/services/billing/batch_billing.ts)

</details>



## Purpose and Scope

This page documents Firecrawl's billing and credit management infrastructure. It covers credit tracking, dynamic cost calculation, request-scoped reservation via Autumn and Firebill, asynchronous batch billing queues, and third-party data exchange integrations.

---

## 1. Credit System Overview

Firecrawl implements a dual-phase billing architecture to balance low-latency API response times with durable financial ledger tracking:

1. **Request-Scoped Tracking & Verification**: Synchronous checks are performed against `AutumnService` (and optionally routed through `firebill`) to enforce credit limits and execute reservations before task execution [apps/api/src/services/autumn/autumn.service.ts:139-192](), [apps/api/src/services/autumn/firebill.ts:25-34]().
2. **Asynchronous Batch Persistence**: Individual credit operations are queued in a Redis list and processed periodically in batches by `processBillingBatch` to commit charges to PostgreSQL via database RPCs [apps/api/src/services/billing/batch_billing.ts:78-136]().

### Core Component Map

| Component | Role / Purpose | File Location |
| :--- | :--- | :--- |
| `AutumnService` | Wraps Autumn API for customer provisioning, balance checks, and credit tracking | [apps/api/src/services/autumn/autumn.service.ts:139-192]() |
| `firebill` | Gateway routing layer for partner-provisioned accounts and robust hold/track flows | [apps/api/src/services/autumn/firebill.ts:24-68]() |
| `calculateCreditsToBeBilled` | Computes dynamic credit costs including format surcharges, lockdown, and threat scans | [apps/api/src/lib/scrape-billing.ts:89-153]() |
| `processBillingBatch` | Background worker that pulls from the Redis `billing_batch` queue and flushes to PostgreSQL | [apps/api/src/services/billing/batch_billing.ts:78-136]() |

Sources: [apps/api/src/services/autumn/autumn.service.ts:139-192](), [apps/api/src/services/autumn/firebill.ts:24-68](), [apps/api/src/lib/scrape-billing.ts:89-153](), [apps/api/src/services/billing/batch_billing.ts:78-136]()

---

## 2. Dynamic Credit Calculation (`calculateCreditsToBeBilled`)

Credit consumption for scrapes and extractions is dynamically calculated based on request options, transformers, engine overhead, and security scans.

### Calculation Rules and Surcharges
* **Base Cost**: Standard successful scrapes cost `1` credit (or the cost dictated by an Exchange provider) [apps/api/src/lib/scrape-billing.ts:157-162]().
* **Lockdown**: Adds `+4` credits when `options.lockdown` is enabled [apps/api/src/lib/scrape-billing.ts:163-166]().
* **JSON & Query Formats**: Formats such as `json`, `query`, or `changeTracking` add a surcharge (e.g., `+4` credits) [apps/api/src/lib/scrape-billing.ts:167-175]().
* **Threat Protection Scans**: Google Web Risk or threat inspection decisions bill `+2` credits per unique scanned canonical URL when the provider is consulted [apps/api/src/lib/scrape-billing.ts:42-62]().
* **Failures**: Failed scrapes generally consume `0` credits, with exceptions such as `FIRE-1` agent model usage costs or security guard interventions (e.g., prompt injection detection billing `5` credits) [apps/api/src/lib/scrape-billing.ts:124-153]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Start["CalculateCreditCost"]
    end

    subgraph "CodeEntitySpace"
        Calculate["calculateCreditsToBeBilled()"]
        CheckNull["DocumentNullCheck"]
        Base["getExchangeSuccessCredits()"]
        Surcharge["formatSurchargeAndLockdown()"]
        Threat["calculateThreatScanCredits()"]
    end

    Start --> Calculate
    Calculate --> CheckNull
    CheckNull -- "No" --> Base
    Base --> Surcharge
    Surcharge --> Threat
    CheckNull -- "Yes" --> Threat

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: [apps/api/src/lib/scrape-billing.ts:42-176](), [apps/api/src/lib/scrape-billing.test.ts:1-92]()

---

## 3. Autumn Integration and Entity Resolution (`AutumnService`)

`AutumnService` manages customer and entity bindings using in-memory bounded caches (`BoundedMap` and `BoundedSet` with FIFO eviction to cap memory usage) [apps/api/src/services/autumn/autumn.service.ts:106-133]().

### Feature ID Mapping
Endpoints map to specific Autumn feature identifiers via `featureIdForBillingEndpoint()` [apps/api/src/services/autumn/autumn.service.ts:80-82]():
* **Search Operations**: Bill against `SEARCH_CREDITS_FEATURE_ID` (`SEARCH_CREDITS`) [apps/api/src/services/autumn/autumn.service.ts:23-45]().
* **Standard Scrapes, Crawls, Maps, Extractions**: Bill against `CREDITS_FEATURE_ID` (`CREDITS`) [apps/api/src/services/autumn/autumn.service.ts:22-45]().
* **Hosted MCP Calls**: Spend against `MCP_CREDITS_FEATURE_ID` at the customer level rather than team level [apps/api/src/services/autumn/autumn.service.ts:29-45]().

Sources: [apps/api/src/services/autumn/autumn.service.ts:22-133](), [apps/api/src/services/autumn/__tests__/mcp-credits.test.ts:84-102]()

---

## 4. Firebill Transport and Gateway Routing (`firebill.ts`)

Partner-provisioned accounts logged in `partner_provisioned_accounts` are dynamically routed through `firebill` functions (`firebillLock`, `firebillTrack`, `firebillCheck`, `firebillFinalize`) [apps/api/src/services/autumn/autumn.service.ts:165-188](). 

### Connection Management and Retries
* **Dispatcher**: Uses a shared `undici` `Agent` with `keepAliveTimeout` set to `60_000` ms and a connection connect timeout of `1_000` ms [apps/api/src/services/autumn/firebill.ts:65-68]().
* **Diagnostics**: `firebillTransport()` tracks event loop utilization and connection duration via `AsyncLocalStorage` to differentiate slow networks from blocked event loops [apps/api/src/services/autumn/firebill.ts:71-120]().
* **Durable Retry Queue**: Unanswered requests are handed off to a BullMQ retry queue (`FIREBILL_DURABLE_RETRY_ATTEMPTS = 8`) with exponential backoff [apps/api/src/services/autumn/firebill.ts:129-138]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Route["GatewayPartnerRouting"]
    end

    subgraph "CodeEntitySpace"
        GatewayCheck["AutumnService.isGatewayProvisioned()"]
        Transport["firebillTransport()"]
        Dispatcher["undici.Agent"]
        RetryQueue["getFirebillTrackRetryQueue()"]
    end

    Route --> GatewayCheck
    GatewayCheck -- "Partner Account" --> Transport
    Transport --> Dispatcher
    Dispatcher -- "Failure / Timeout" --> RetryQueue

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: [apps/api/src/services/autumn/firebill.ts:24-138](), [apps/api/src/services/autumn/__tests__/firebill.transport.test.ts:84-133]()

---

## 5. Batch Billing and Redis Persistence (`batch_billing.ts`)

To prevent synchronous database locking during heavy scraping traffic, individual credit consumption records are pushed to a Redis queue and flushed in batches.

### The Batch Processing Lifecycle
1. **Queueing**: When a request completes, a `BillingOperation` object containing team ID, org ID, credit cost, and metadata is pushed to the Redis list `billing_batch` [apps/api/src/services/billing/batch_billing.ts:80-106]().
2. **Lock Acquisition**: Background workers attempt to acquire `billing_batch_lock` in Redis using `SET NX PX` with a 30-second timeout (`LOCK_TIMEOUT = 30000`) [apps/api/src/services/billing/batch_billing.ts:120-129]().
3. **Batch Retrieval & Grouping**: Up to 5,000 operations (`BATCH_SIZE = 5000`) are popped and grouped by team ID, API key ID, and extraction status [apps/api/src/services/billing/batch_billing.ts:79-117]().
4. **Refund Handling**: If finalization throws for operations that tracked credits inline in Autumn, `refundRequestTrackedCredits` reimburses the customer [apps/api/src/services/billing/batch_billing.ts:145-195]().
5. **Exchange Outcome Confirmation**: Associated Exchange ledger events are confirmed concurrently via `reportExchangeBilling` using a concurrency pool limiter (`EXCHANGE_CONFIRM_CONCURRENCY = 16`) [apps/api/src/services/billing/batch_billing.ts:20-76]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        BatchProc["AsyncBatchBilling"]
    end

    subgraph "CodeEntitySpace"
        RedisQueue["Redis billing_batch"]
        AcquireLock["acquireLock()"]
        ProcessBatch["processBillingBatch()"]
        Refund["refundRequestTrackedCredits()"]
        ConfirmExchange["confirmExchangeOutcomes()"]
    end

    BatchProc --> RedisQueue
    RedisQueue --> AcquireLock
    AcquireLock --> ProcessBatch
    ProcessBatch -- "Finalization Error" --> Refund
    ProcessBatch --> ConfirmExchange

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: [apps/api/src/services/billing/batch_billing.ts:20-195](), [apps/api/src/services/billing/__tests__/batch_billing.test.ts:146-231]()

---

## 6. Notifications and Alerts

The notification subsystem delivers alerts regarding billing, quotas, and account status via email and webhook channels [apps/api/src/services/notification/email_notification.ts:24-74]().

**Supported Billing Notification Events:**
* `RATE_LIMIT_REACHED`: Dispatched when a team exceeds configured API rate limits [apps/api/src/services/notification/email_notification.ts:25-28]().
* `CONCURRENCY_LIMIT_REACHED`: Triggered when concurrent jobs are throttled by plan constraints [apps/api/src/services/notification/email_notification.ts:47-56]().
* `AUTO_RECHARGE_SUCCESS` / `AUTO_RECHARGE_FAILED`: Alerts reporting the outcome of automated balance recharges [apps/api/src/services/notification/email_notification.ts:29-42]().

Sources: [apps/api/src/services/notification/email_notification.ts:24-74]()

---

# Page: Keyless Free Tier

# Keyless Free Tier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/research-keyless.routes.test.ts](apps/api/src/__tests__/routes/research-keyless.routes.test.ts)
- [apps/api/src/__tests__/routes/research-paper-id.routes.test.ts](apps/api/src/__tests__/routes/research-paper-id.routes.test.ts)
- [apps/api/src/__tests__/routes/research-proteins.routes.test.ts](apps/api/src/__tests__/routes/research-proteins.routes.test.ts)
- [apps/api/src/__tests__/snips/v2/keyless.test.ts](apps/api/src/__tests__/snips/v2/keyless.test.ts)
- [apps/api/src/__tests__/snips/v2/research.test.ts](apps/api/src/__tests__/snips/v2/research.test.ts)
- [apps/api/src/controllers/v2/__tests__/research-timeouts.test.ts](apps/api/src/controllers/v2/__tests__/research-timeouts.test.ts)
- [apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts](apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts)
- [apps/api/src/controllers/v2/research-proxy.ts](apps/api/src/controllers/v2/research-proxy.ts)
- [apps/api/src/controllers/v2/scrape-alexandria.test.ts](apps/api/src/controllers/v2/scrape-alexandria.test.ts)
- [apps/api/src/controllers/v2/scrape-alexandria.ts](apps/api/src/controllers/v2/scrape-alexandria.ts)
- [apps/api/src/lib/keyless.signup-prompt.test.ts](apps/api/src/lib/keyless.signup-prompt.test.ts)
- [apps/api/src/lib/keyless.ts](apps/api/src/lib/keyless.ts)
- [apps/api/src/lib/research-keyless.ts](apps/api/src/lib/research-keyless.ts)
- [apps/api/src/services/alexandria/contracts.ts](apps/api/src/services/alexandria/contracts.ts)

</details>



## Purpose and Scope
This document covers the technical implementation of Firecrawl's unauthenticated keyless tier. The keyless tier allows users to invoke supported endpoints (such as `/v2/scrape`, `/v2/parse`, and research search routes) directly from official SDKs, the CLI, and MCP servers without providing an explicit API key [apps/api/src/lib/keyless.ts:27-33](). Access is governed by per-IP rate limiting, Redis-backed credit reservations, dynamic signup token generation, and feature-flagged research restrictions [apps/api/src/lib/keyless.ts:27-36](), [apps/api/src/lib/research-keyless.ts:19-25]().

---

## 1. Core Architecture and Configuration
The keyless tier is disabled by default and becomes active only when both daily request and credit environment variables are explicitly defined [apps/api/src/lib/keyless.ts:34-36](). 

- **Configuration Variables**: Controlled via `KEYLESS_REQUESTS_PER_DAY` and `KEYLESS_CREDITS_PER_DAY` [apps/api/src/lib/keyless.ts:35-36]().
- **Activation Check**: The helper `isKeylessConfigured()` evaluates whether both parameters are numeric types [apps/api/src/lib/keyless.ts:57-62]().
- **Team ID Representation**: Keyless requests are assigned a synthetic team ID prefixed with `preview_keyless_` followed by the normalized client IP [apps/api/src/lib/keyless.ts:128-138]().

Title: Keyless Configuration and Entrypoint Routing
```mermaid
graph TD
    IncomingRequest["RequestWithoutAPIKey(req: Request)"] --> AuthMiddleware["authMiddleware(RateLimiterMode)"]
    AuthMiddleware --> CheckConfig["isKeylessConfigured()"]
    CheckConfig -->|False| Unauthorized["Return 401 Unauthorized"]
    CheckConfig -->|True| CheckEligible["isKeylessIpEligible(ip)"]
    CheckEligible -->|False| Unauthorized
    CheckEligible -->|True| AssignTeam["Assign preview_keyless_ TeamId"]
    AssignTeam --> QuotaCheck["consumeKeylessQuota(teamId)"]
```
Sources: [apps/api/src/lib/keyless.ts:27-62](), [apps/api/src/lib/keyless.ts:128-159]()

---

## 2. Per-IP Limits and Redis Quota Management
Quota tracking relies on Redis rate-limiting clients [apps/api/src/lib/keyless.ts:11]() to enforce dual limits (request volume and credit consumption) per calendar day per client IP [apps/api/src/lib/keyless.ts:27-33]().

- **IP Normalization**: `normalizeKeylessIpv4(ip)` strips IPv4-mapped IPv6 prefixes (`::ffff:`) to ensure dual-stack connections map to a single quota bucket [apps/api/src/lib/keyless.ts:98-108]().
- **Eligibility**: `isKeylessIpEligible(ip)` rejects IPv6 addresses and malformed inputs to prevent quota bypass via large address blocks [apps/api/src/lib/keyless.ts:157-159]().
- **Redis Keys**: Metrics are stored under `keyless_requests:${ip}` and `keyless_credits:${ip}` with a 24-window TTL [apps/api/src/lib/keyless.ts:161-162]().
- **World ID Integration**: Verified human users presenting a World ID subject hash receive a dedicated identity bucket via `keylessWorldIdIdentity()` with a 20% multiplier on request and credit limits [apps/api/src/lib/keyless.ts:66-90]().

Sources: [apps/api/src/lib/keyless.ts:11](), [apps/api/src/lib/keyless.ts:66-162]()

---

## 3. Signup Prompts and Link Tokens
When a client exhausts its daily keyless quota or attempts an unauthenticated operation on a restricted endpoint, the API responds with a structured rate-limit refusal containing a dynamic signup URL [apps/api/src/lib/keyless.ts:43-48]().

- **Signup Links**: Generated dynamically via `keylessSignupLink` or `keylessSignupUrlForIp`, encoding the client IP, client surface (`api`, `mcp`, `cli`), and refusal reason into an encrypted token pointing to `firecrawl.dev/k/<token>` [apps/api/src/lib/keyless.ts:38-48](), [apps/api/src/lib/keyless.signup-prompt.test.ts:90-120]().
- **Analytics Tracking**: `trackKeylessPromptShown` records telemetry metrics whenever a limit prompt is rendered [apps/api/src/lib/keyless.ts:25](), [apps/api/src/lib/keyless.signup-prompt.test.ts:117-120]().
- **Limit Body Generation**: `keylessLimitBody` constructs the final 429 JSON response payload containing error messaging, UTM tracking, and tokenized URLs [apps/api/src/lib/keyless.signup-prompt.test.ts:97-120]().

Title: Keyless Refusal and Signup Token Pipeline
```mermaid
graph TD
    QuotaExceeded["QuotaExhaustedOrUnsupportedEndpoint"] --> BuildPrompt["keylessLimitBody(teamId, route, req)"]
    BuildPrompt --> ResolveSurface["keylessSignupSurface(req)"]
    ResolveSurface --> EncryptToken["decryptKeylessSignupToken / Tokenizer"]
    EncryptToken --> TrackAnalytics["trackKeylessPromptShown(fields)"]
    TrackAnalytics --> ReturnResponse["Return 429 JSON with signup_url"]
```
Sources: [apps/api/src/lib/keyless.ts:38-48](), [apps/api/src/lib/keyless.signup-prompt.test.ts:90-186]()

---

## 4. Keyless Research and Specialized Endpoints
Research endpoints mounted under `/v2/search/research` implement fine-grained keyless gating through auxiliary helper modules [apps/api/src/lib/research-keyless.ts:1-25]().

- **Operation Parsing**: `researchKeylessOperation(req)` inspects URL path segments to classify incoming requests into specific operations: `search`, `inspect`, `read`, or `similar` [apps/api/src/lib/research-keyless.ts:4-17]().
- **Feature Flag Control**: `isResearchKeylessDisabled(req)` checks the `RESEARCH_KEYLESS_DISABLED` environment configuration to determine if a given research operation is permitted without authentication [apps/api/src/lib/research-keyless.ts:19-25]().
- **Daily Budget Reservation**: Validated research queries reserve capacity against the Research Index daily limit via `reserveIndexCalls` before forwarding requests upstream [apps/api/src/controllers/v2/research-proxy.ts:54-61](), [apps/api/src/__tests__/routes/research-proteins.routes.test.ts:96-101]().

Title: Research Keyless Routing and Operation Gates
```mermaid
graph TD
    ResearchReq["GET /v2/search/research/papers/*"] --> AuthCheck["authMiddleware(RateLimiterMode.Research)"]
    AuthCheck --> ParseOp["researchKeylessOperation(req)"]
    ParseOp --> CheckDisabled["isResearchKeylessDisabled(req)"]
    CheckDisabled -->|True| RefuseKeyless["Return 401/403 API Key Required"]
    CheckDisabled -->|False| ReserveIndex["reserveIndexCalls('research', teamId, 1, 1)"]
    ReserveIndex --> UpstreamFetch["fetchResearchUpstream(...)"]
```
Sources: [apps/api/src/lib/research-keyless.ts:1-25](), [apps/api/src/controllers/v2/research-proxy.ts:54-61](), [apps/api/src/__tests__/routes/research-proteins.routes.test.ts:96-101]()

---

## 5. Provider Tools and Alexandria Restrictions
Advanced provider capabilities (such as Alexandria tool execution) enforce strict credential requirements [apps/api/src/controllers/v2/scrape-alexandria.ts:136-141]().

- **Preview Check**: When `req.auth.team_id` starts with `preview_keyless_`, provider scrape controllers immediately intercept the call [apps/api/src/controllers/v2/scrape-alexandria.ts:136-141]().
- **Discovery Header**: `applyAgentAuthDiscoveryHeader(res)` attaches `WWW-Authenticate` resource metadata headers [apps/api/src/controllers/v2/scrape-alexandria.ts:8](), [apps/api/src/controllers/v2/scrape-alexandria.ts:137](), [apps/api/src/__tests__/scrape-alexandria.test.ts:122-124]().
- **Refusal Payload**: `keylessProviderToolsBody` is returned with status code 403, requiring an authenticated API key for tool execution [apps/api/src/controllers/v2/scrape-alexandria.ts:138-140](), [apps/api/src/__tests__/scrape-alexandria.test.ts:101-126]().

Sources: [apps/api/src/controllers/v2/scrape-alexandria.ts:8](), [apps/api/src/controllers/v2/scrape-alexandria.ts:136-141](), [apps/api/src/__tests__/scrape-alexandria.test.ts:101-126]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/search.test.ts](apps/api/src/__tests__/snips/v2/search.test.ts)
- [apps/api/src/controllers/v2/search.ts](apps/api/src/controllers/v2/search.ts)
- [apps/api/src/lib/generate-llmstxt/generate-llmstxt-supabase.ts](apps/api/src/lib/generate-llmstxt/generate-llmstxt-supabase.ts)
- [apps/api/src/lib/key-restriction.ts](apps/api/src/lib/key-restriction.ts)
- [apps/api/src/routes/v1.ts](apps/api/src/routes/v1.ts)
- [apps/api/src/routes/v2.ts](apps/api/src/routes/v2.ts)
- [apps/api/src/services/billing/types.ts](apps/api/src/services/billing/types.ts)

</details>



This document provides a comprehensive high-level reference for the Firecrawl API, covering all available endpoint categories, request and response formats, versioning strategies, and monitoring workflows across versions `v0`, `v1`, and `v2`. As a parent page, this guide outlines the overarching architecture and links to detailed child pages for each subsystem.

---

## 4.1 API Versioning Strategy

Firecrawl maintains multiple API versions (`v0`, `v1`, `v2`) to balance feature evolution with backward compatibility. The Express routing layer manages request dispatch, authentication, and deprecations across versions [apps/api/src/routes/v1.ts:44-59](), [apps/api/src/routes/v2.ts:134-138](). 

Version comparison highlights shifting formats and capabilities:
- **v0**: Feature-frozen legacy endpoints utilizing basic string formats.
- **v1**: Feature-frozen version supporting standard scrape, crawl, search, map, and extract endpoints with WebSocket monitoring [apps/api/src/routes/v1.ts:50-182]().
- **v2**: Active development version introducing advanced object-based formats, strict Zod schema validation (`strictWithMessage`), agent execution, browser session control, and research proxies [apps/api/src/routes/v2.ts:9-128]().

```mermaid
graph TB
    sub-title ["API Version Routing Architecture"]
    Client["Client Request"] --> ExpressApp["Express Server<br/>apps/api/src/index.ts"]
    ExpressApp --> AuthMW["authMiddleware<br/>apps/api/src/routes/shared.ts"]
    AuthMW --> V1Route["v1Router<br/>apps/api/src/routes/v1.ts"]
    AuthMW --> V2Route["v2Router<br/>apps/api/src/routes/v2.ts"]
    V1Route --> V1Scrape["scrapeController<br/>apps/api/src/controllers/v1/scrape.ts"]
    V2Route --> V2Search["searchController<br/>apps/api/src/controllers/v2/search.ts"]
    V2Route --> V2Agent["agentController<br/>apps/api/src/controllers/v2/agent.ts"]
```
Sources: [apps/api/src/routes/v1.ts:44-59](), [apps/api/src/routes/v2.ts:134-138](), [apps/api/src/controllers/v2/search.ts:84-114]()

For details, see [API Versioning Strategy](#4.1).

---

## 4.2 Scrape Endpoints

The `/scrape` endpoints handle synchronous and asynchronous single-page data extraction across all API versions [apps/api/src/routes/v1.ts:50-59](). Requests undergo blocklist screening, credit checks, and country restrictions before reaching the core controller [apps/api/src/routes/v1.ts:50-59]().

For details, see [Scrape Endpoints](#4.2).

Sources: [apps/api/src/routes/v1.ts:50-59]()

---

## 4.3 Crawl Endpoints

Asynchronous crawling and bulk data harvesting are exposed through `/crawl` and `/batch/scrape` endpoints [apps/api/src/routes/v1.ts:61-83](). These endpoints leverage job queues, concurrency limits, and idempotency middlewares to manage large-scale scraping operations.

For details, see [Crawl Endpoints](#4.3).

Sources: [apps/api/src/routes/v1.ts:61-83]()

---

## 4.4 Map Endpoints

The `/map` endpoints discover and filter URLs from target websites using sitemaps, index queries, and link filtering logic [apps/api/src/routes/v1.ts:95-103](), [apps/api/src/controllers/v2/map.ts:32-35](). 

For details, see [Map Endpoints](#4.4).

Sources: [apps/api/src/routes/v1.ts:95-103](), [apps/api/src/controllers/v2/map.ts:32-35]()

---

## 4.5 Extract and Agent Endpoints

LLM-powered extraction and autonomous agent workflows are exposed via `/extract` and `/agent` endpoints [apps/api/src/routes/v1.ts:167-175](), [apps/api/src/routes/v2.ts:42-43](). These routes process structured JSON schemas, prompts, and thread identifiers to perform complex reasoning and data synthesis.

For details, see [Extract and Agent Endpoints](#4.5).

Sources: [apps/api/src/routes/v1.ts:167-175](), [apps/api/src/routes/v2.ts:42-43]()

---

## 4.6 Search Endpoints

Web search integration is provided via `/search` endpoints, which support specialized categories such as developer and government sources alongside optional downstream scraping [apps/api/src/routes/v1.ts:85-93](), [apps/api/src/controllers/v2/search.ts:84-114]().

```mermaid
sequenceDiagram
    participant Client
    participant SearchRoute as searchController<br/>apps/api/src/controllers/v2/search.ts
    participant OTel as withSpan<br/>apps/api/src/lib/otel-tracer.ts
    participant Engine as executeSearch<br/>apps/search/execute.ts
    
    Client->>SearchRoute: POST /v2/search
    SearchRoute->>OTel: withSpan("api.search.request", ...)
    OTel->>Engine: executeSearch(req.body)
    Engine-->>SearchRoute: SearchResponse results
    SearchRoute-->>Client: JSON response
```
Sources: [apps/api/src/controllers/v2/search.ts:84-114](), [apps/api/src/search/execute.ts:29-29]()

For details, see [Search Endpoints](#4.6).

Sources: [apps/api/src/routes/v1.ts:85-93](), [apps/api/src/controllers/v2/search.ts:84-114]()

---

## 4.7 Browser Session Endpoints

Browser session routes under `/v2/browser` allow clients to manage remote browser sessions, execute scripts, and retrieve CDP endpoints for interactive debugging [apps/api/src/routes/v2.ts:73-82]().

For details, see [Browser Session Endpoints](#4.7).

Sources: [apps/api/src/routes/v2.ts:73-82]()

---

## 4.8 Request and Response Schemas

All incoming payloads and outgoing structures are strictly governed by Zod type definitions. v2 routes employ strict schema validation (`strictWithMessage`) to reject unauthorized properties and ensure robust data contracts [apps/api/src/controllers/v2/types.ts:86-107]().

For details, see [Request and Response Schemas](#4.8).

Sources: [apps/api/src/controllers/v2/types.ts:86-107]()

---

## 4.9 Job Status and Monitoring

Asynchronous operations return unique `jobId` tokens. Clients can monitor job progression via polling endpoints, WebSocket streams (`crawlStatusWSController`), or registered webhooks [apps/api/src/routes/v1.ts:120-135](), [apps/api/src/routes/v1.ts:165]().

For details, see [Job Status and Monitoring](#4.9).

Sources: [apps/api/src/routes/v1.ts:120-135](), [apps/api/src/routes/v1.ts:165]()

---

# Page: API Versioning Strategy

# API Versioning Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/deprecations-existing-routes.routes.test.ts](apps/api/src/__tests__/routes/deprecations-existing-routes.routes.test.ts)
- [apps/api/src/__tests__/routes/deprecations-sunset.routes.test.ts](apps/api/src/__tests__/routes/deprecations-sunset.routes.test.ts)
- [apps/api/src/__tests__/routes/v1-deprecations.routes.test.ts](apps/api/src/__tests__/routes/v1-deprecations.routes.test.ts)
- [apps/api/src/__tests__/snips/v1/deep-research.test.ts](apps/api/src/__tests__/snips/v1/deep-research.test.ts)
- [apps/api/src/__tests__/snips/v1/deprecation.test.ts](apps/api/src/__tests__/snips/v1/deprecation.test.ts)
- [apps/api/src/controllers/auth.ts](apps/api/src/controllers/auth.ts)
- [apps/api/src/lib/deprecations.ts](apps/api/src/lib/deprecations.ts)
- [apps/api/src/lib/generate-llmstxt/generate-llmstxt-supabase.ts](apps/api/src/lib/generate-llmstxt/generate-llmstxt-supabase.ts)
- [apps/api/src/lib/key-restriction.ts](apps/api/src/lib/key-restriction.ts)
- [apps/api/src/routes/v1.ts](apps/api/src/routes/v1.ts)
- [apps/api/src/services/billing/types.ts](apps/api/src/services/billing/types.ts)

</details>



This page documents Firecrawl's API versioning approach, detailing the structural differences and migration paths between the legacy `v0`, stable `v1`, and modern `v2` APIs. It explains how requests across different versions are normalized into unified internal schemas, how deprecations and HTTP sunset headers are managed, how team-level deprecation extensions are enforced, and how backward compatibility is preserved.

---

## Version Overview

Firecrawl maintains concurrent API versions with distinct stability guarantees, feature support, and request routing mechanisms:

| Version | Status | Purpose | Zero Data Retention | Endpoint Prefix | Router File |
|---------|--------|---------|---------------------|-----------------|-------------|
| **v0** | Legacy (Deprecated) | Backward compatibility only | ❌ Not supported | `/v0/*` | `[apps/api/src/routes/v0.ts:1-42]()` |
| **v1** | Stable (Deprecated) | Legacy production use, synchronous scraping | ✅ Supported | `/v1/*` | `[apps/api/src/routes/v1.ts:44-221]()` |
| **v2** | Modern | Latest features, enterprise capabilities | ✅ Full support | `/v2/*` | `[apps/api/src/routes/v2.ts:125-184]()` |

Usage of legacy APIs is monitored via metrics and headers to track migration progress to `v2`.

Sources: `[apps/api/src/routes/v0.ts:1-42]()`, `[apps/api/src/routes/v1.ts:44-221]()`, `[apps/api/src/routes/v2.ts:125-184]()`

---

## API Version Architecture

### Request Flow and Version Normalization

The following diagram maps high-level API versions to their respective Express routers, controller files, and normalization functions before hitting the core scraping engine.

```mermaid
graph TB
    subgraph "Client_Request"
        Client["Client Request"]
    end

    subgraph "Router_Layer"
        V0Router["v0Router<br/>(apps/api/src/routes/v0.ts)"]
        V1Router["v1Router<br/>(apps/api/src/routes/v1.ts)"]
        V2Router["v2Router<br/>(apps/api/src/routes/v2.ts)"]
    end

    subgraph "Controller_Layer"
        V0Controller["scrapeController<br/>(apps/api/src/controllers/v0/scrape.ts)"]
        V1Controller["scrapeController<br/>(apps/api/src/controllers/v1/scrape.ts)"]
        V2Controller["scrapeController<br/>(apps/api/src/controllers/v2/scrape.ts)"]
        
        V0Transform["fromV0Combo()<br/>(apps/api/src/controllers/v2/types.ts)"]
        V1Transform["fromV1ScrapeOptions()<br/>(apps/api/src/controllers/v2/types.ts)"]
        V2Schema["Zod Scrape Schema<br/>(apps/api/src/controllers/v2/types.ts)"]
    end

    subgraph "Core_Engine"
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

Sources: `[apps/api/src/routes/v0.ts:1-42]()`, `[apps/api/src/routes/v1.ts:44-221]()`, `[apps/api/src/routes/v2.ts:125-184]()`, `[apps/api/src/controllers/v2/types.ts:1150-1350]()`

---

## Schema Evolution and Format System

### v0 Schema (Legacy)
The `v0` API uses decoupled option objects for different concerns, such as `pageOptions` and `extractorOptions`. It relies on legacy boolean flags rather than structured format arrays.

### v1 Schema (Legacy Stable)
The `v1` API introduces a unified options structure with format strings (`formats: ["markdown", "html", ...]`). It separates `extract` and `jsonOptions` into distinct fields while preserving backward compatibility.

### v2 Schema (Modern)
The `v2` API uses format objects with embedded options, allowing per-format configurations (e.g., screenshot quality, PDF parsers). It employs strict validation via Zod (`strictWithMessage()`) to surface unrecognized payload keys during migration.

Sources: `[apps/api/src/controllers/v1/types.ts:418-681]()`, `[apps/api/src/controllers/v2/types.ts:339-534]()`

---

## Transformation Pipeline

### v0 and v1 to v2 Transformation
- **v0 to v2**: Handled via `fromV0Combo()`, mapping legacy structures like `pageOptions.includeHtml` to `formats: ["html"]` and extractor settings to `formats: ["json"]` (`[apps/api/src/controllers/v2/types.ts:1200-1350]()`).
- **v1 to v2**: Handled via `fromV1ScrapeOptions()`, preserving v1 semantics through internal mapper wrappers (`[apps/api/src/controllers/v2/types.ts:1150-1200]()`).

Sources: `[apps/api/src/controllers/v2/types.ts:1150-1350]()`, `[apps/api/src/types.ts:40-67]()`

---

## Deprecation Management, Sunsets, and Backward Compatibility

Firecrawl enforces a strict deprecation and sunset lifecycle using `deprecationMiddleware` defined in `[apps/api/src/lib/deprecations.ts:1-167]()`. Legacy and deprecated endpoints emit standard RFC-compliant HTTP headers and migrate callers smoothly to successor routes.

### Deprecation Headers and Signals
When a request is sent to a deprecated endpoint (e.g., `/v1/scrape`, `/v1/extract`, or `/v0/*`), the middleware injects:
- `Deprecation`: RFC 8594 / RFC 9745 timestamp indicator (e.g., `@1793923200`) (`[apps/api/src/lib/deprecations.ts:28-34]()`).
- `Sunset`: RFC 8594 IMF-fixdate indicating when the endpoint will be fully removed (e.g., `Thu, 10 Dec 2026 15:00:00 GMT`) (`[apps/api/src/lib/deprecations.ts:32]()`).
- `Link`: Relation headers providing documentation guides (`rel="deprecation"`) and successor endpoints (`rel="successor-version"`) (`[apps/api/src/__tests__/snips/v1/deprecation.test.ts:68-70]()`).
- `Warning`: Code `299` warning string explaining the deprecation status (`[apps/api/src/__tests__/snips/v1/deprecation.test.ts:58-60]()`).

### Sunset Enforcement and 410 Responses
Once the sunset instant has passed, `deprecationMiddleware` stops serving the route and immediately answers with an HTTP `410 Gone` status code, returning an `ENDPOINT_REMOVED` error object alongside the successor path and documentation URL (`[apps/api/src/__tests__/snips/v1/deprecation.test.ts:34-43]()`, `[apps/api/src/__tests__/routes/deprecations-sunset.routes.test.ts:162-175]()`).

```mermaid
graph TB
    subgraph "Incoming_Request"
        Req["Incoming API Request"]
    end

    subgraph "Middleware_Layer"
        DepMiddleware["deprecationMiddleware()<br/>(apps/api/src/lib/deprecations.ts)"]
        SunsetCheck{"Has Sunset Passed?"}
        ExtensionCheck{"Team Has Sunset Extension?"}
    end

    subgraph "Response_Action"
        ServeEndpoint["Serve Route with Deprecation Headers<br/>(Deprecation, Sunset, Link, Warning)"]
        Return410["Return HTTP 410 (ENDPOINT_REMOVED)<br/>(apps/api/src/__tests__/snips/v1/deprecation.test.ts)"]
    end

    Req --> DepMiddleware
    DepMiddleware --> SunsetCheck
    SunsetCheck -->|No| ServeEndpoint
    SunsetCheck -->|Yes| ExtensionCheck
    ExtensionCheck -->|Yes| ServeEndpoint
    ExtensionCheck -->|No| Return410
```

Sources: `[apps/api/src/lib/deprecations.ts:1-167]()`, `[apps/api/src/__tests__/snips/v1/deprecation.test.ts:27-43]()`, `[apps/api/src/__tests__/routes/deprecations-sunset.routes.test.ts:150-175]()`

### Team-Level Sunset Extensions
Enterprise and specific partner teams can be granted temporary extensions past a global sunset date via `deprecationExtensions` flags stored on the team profile (`[apps/api/src/lib/deprecations.ts:13-14]`). The helper function `hasSunsetExtension()` validates whether a team's active flags permit continued access to a given surface past the sunset date (`[apps/api/src/__tests__/routes/deprecations-sunset.routes.test.ts:75-120]()`).

Sources: `[apps/api/src/lib/deprecations.ts:1-167]()`, `[apps/api/src/__tests__/routes/deprecations-sunset.routes.test.ts:75-120]()`

---

# Page: Scrape Endpoints

# Scrape Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/scrape-paywall.test.ts](apps/api/src/__tests__/snips/v2/scrape-paywall.test.ts)
- [apps/api/src/controllers/v0/crawl.ts](apps/api/src/controllers/v0/crawl.ts)
- [apps/api/src/controllers/v0/scrape.ts](apps/api/src/controllers/v0/scrape.ts)
- [apps/api/src/controllers/v0/search.ts](apps/api/src/controllers/v0/search.ts)
- [apps/api/src/controllers/v1/extract.ts](apps/api/src/controllers/v1/extract.ts)
- [apps/api/src/controllers/v1/scrape.ts](apps/api/src/controllers/v1/scrape.ts)
- [apps/api/src/controllers/v1/search.ts](apps/api/src/controllers/v1/search.ts)
- [apps/api/src/controllers/v1/types.ts](apps/api/src/controllers/v1/types.ts)
- [apps/api/src/controllers/v2/extract.ts](apps/api/src/controllers/v2/extract.ts)
- [apps/api/src/controllers/v2/scrape.ts](apps/api/src/controllers/v2/scrape.ts)
- [apps/api/src/controllers/v2/types.ts](apps/api/src/controllers/v2/types.ts)
- [apps/api/src/lib/permissions.test.ts](apps/api/src/lib/permissions.test.ts)
- [apps/api/src/lib/permissions.ts](apps/api/src/lib/permissions.ts)
- [apps/api/src/lib/safe-mode.test.ts](apps/api/src/lib/safe-mode.test.ts)
- [apps/api/src/lib/safe-mode.ts](apps/api/src/lib/safe-mode.ts)
- [apps/api/src/main/runWebScraper.ts](apps/api/src/main/runWebScraper.ts)

</details>



The scrape endpoints provide single-page web scraping functionality across three API versions (`v0`, `v1`, `v2`). These endpoints accept a URL and options, then return extracted content in various formats including markdown, HTML, screenshots, and LLM-extracted structured data.

**Scope**: This page covers the `/scrape` endpoints and their request/response schemas. For multi-page crawling, see [Crawl Endpoints](#4.3). For URL discovery without scraping, see [Map Endpoints](#4.4). For batch scraping operations, see [Crawl Endpoints](#4.3) (`batch/scrape`). For LLM extraction workflows, see [Extract and Agent Endpoints](#4.5).

---

## Endpoint Versions and Routes

The scrape functionality is exposed through three API versions with different behaviors and routing implementations:

| Version | Route | Execution Mode | Schema Location |
|---------|-------|----------------|-----------------|
| `v0` | `POST /v0/scrape` | Asynchronous (queue-based) | `apps/api/src/controllers/v0/scrape.ts` [apps/api/src/controllers/v0/scrape.ts:1-250]() |
| `v1` | `POST /v1/scrape` | Synchronous (in-request via semaphore) | `apps/api/src/controllers/v1/scrape.ts` [apps/api/src/controllers/v1/scrape.ts:56-81]() |
| `v2` | `POST /v2/scrape` | Synchronous (in-request via semaphore) | `apps/api/src/controllers/v2/scrape.ts` [apps/api/src/controllers/v2/scrape.ts:61-77]() |

**Key Differences**:
- **`v0`**: Legacy API using `pageOptions`/`extractorOptions`, queues jobs into `scrapeQueue` and waits for completion with a timeout. It does not support Zero Data Retention (ZDR) or Safe Mode [apps/api/src/controllers/v0/crawl.ts:65-82]().
- **`v1`**: Stable API using the `formats` array, executing synchronously using team concurrency semaphores via `scrapeController` [apps/api/src/controllers/v1/scrape.ts:56-81]().
- **`v2`**: Modern API with enhanced format objects, OpenTelemetry instrumentation (`withSpan`), and advanced features like `parsers`, `minAge`, threat protection, and Alexandria third-party data options [apps/api/src/controllers/v2/scrape.ts:61-77]().

Sources: [apps/api/src/controllers/v0/crawl.ts:65-82](), [apps/api/src/controllers/v1/scrape.ts:56-81](), [apps/api/src/controllers/v2/scrape.ts:61-77]()

---

## Request Flow Architecture & Code Entity Mapping

This diagram bridges natural language concepts to exact codebase entities, showing how the HTTP request progresses through validation, security policies, and execution engines.

Title: Scrape Pipeline Code Entity Mapping

```mermaid
graph TB
    Client["Client Request"] --> AuthMiddleware["authenticateUser()<br/>apps/api/src/controllers/auth.ts"]
    AuthMiddleware --> ScrapeRouteV2["scrapeController()<br/>apps/api/src/controllers/v2/scrape.ts"]
    
    subgraph "Validation & Security Layer"
        ScrapeRouteV2 --> Validate["scrapeRequestSchema.parse()<br/>apps/api/src/controllers/v2/types.ts"]
        Validate --> SafeModeCheck["resolveSafeMode()<br/>apps/api/src/lib/safe-mode.ts"]
        SafeModeCheck --> ThreatProt["resolveThreatProtection()<br/>apps/api/src/lib/threat-protection/request.ts"]
        ThreatProt --> Perms["checkPermissions()<br/>apps/api/src/lib/permissions.ts"]
    end

    Perms --> Concurrency["teamConcurrencySemaphore<br/>apps/api/src/services/worker/team-semaphore.ts"]
    Concurrency --> WorkerPipeline["processJobInternal()<br/>apps/api/src/services/worker/scrape-worker.ts"]
    WorkerPipeline --> ScrapeOrchestrator["runWebScraper()<br/>apps/api/src/main/runWebScraper.ts"]
    ScrapeOrchestrator --> Engine["scrapeURL()<br/>apps/api/src/scraper/scrapeURL/index.ts"]

    Engine --> Response["HTTP Response<br/>ScrapeResponse"]
```

Sources: [apps/api/src/controllers/v2/scrape.ts:61-175](), [apps/api/src/controllers/v2/types.ts:44-93](), [apps/api/src/lib/safe-mode.ts:172-198](), [apps/api/src/lib/permissions.ts:72-141](), [apps/api/src/main/runWebScraper.ts:47-57]()

---

## Request Schemas & Validation Pipeline

Requests undergo rigorous validation using Zod schemas and security policy checks.

Title: Scrape Request Validation Pipeline

```mermaid
graph LR
    subgraph "Validation Pipeline"
        RawBody["Raw HTTP Body"] --> Parse["scrapeRequestSchema<br/>apps/api/src/controllers/v2/types.ts"]
        Parse --> SafeMode["resolveSafeMode()<br/>apps/api/src/lib/safe-mode.ts"]
        SafeMode --> Threat["resolveThreatProtection()<br/>apps/api/src/lib/threat-protection/request.ts"]
        Threat --> Perms["checkPermissions()<br/>apps/api/src/lib/permissions.ts"]
        Perms --> KeyRestrict["checkKeyFormatRestriction()<br/>apps/api/src/lib/key-restriction.ts"]
    end
```

### Core Request Fields (`v1` / `v2`)
- `url`: Target URL to scrape. Automatically normalized via custom Zod `.overwrite()` logic to ensure protocols are present [apps/api/src/controllers/v2/types.ts:44-69]().
- `formats`: Array of requested output formats (e.g., `markdown`, `html`, `rawHtml`, `screenshot`, `links`, `json`) [apps/api/src/controllers/v1/types.ts:33-47]().
- `actions`: Browser automation steps (`click`, `wait`, `screenshot`, `scroll`, `executeJavascript`) [apps/api/src/lib/safe-mode.ts:35-35]().
- `timeout`: Maximum execution time in milliseconds [apps/api/src/controllers/v1/scrape.ts:191]().
- `zeroDataRetention`: Boolean flag forcing zero telemetry/storage retention [apps/api/src/controllers/v2/scrape.ts:71-75]().
- `safeMode`: Optional flag or settings to enforce strict enterprise security isolation [apps/api/src/lib/safe-mode.ts:172-182]().

Sources: [apps/api/src/controllers/v2/types.ts:44-93](), [apps/api/src/controllers/v1/types.ts:33-47](), [apps/api/src/lib/safe-mode.ts:35-182](), [apps/api/src/controllers/v1/scrape.ts:191]()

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

The `Document` object returned in the response contains:
- `markdown`: Cleaned markdown output.
- `html`: Processed HTML content.
- `rawHtml`: Unprocessed DOM HTML.
- `screenshot`: Base64 encoded screenshot string (if requested).
- `metadata`: Page metadata including HTTP status codes, title, description, language, and credit usage [apps/api/src/controllers/v2/types.ts:18-21]().

Sources: [apps/api/src/controllers/v2/types.ts:1-22](), [apps/api/src/controllers/v1/types.ts:12-18]()

---

## Error Handling & Transportable Errors

Scrape failures produce standardized `TransportableError` codes or specific domain errors like `PaywalledContentError` which are mapped to appropriate HTTP status codes:

| HTTP Status | Error Code | Source / Meaning |
|-------------|------------|------------------|
| `403` | `SAFE_MODE_BLOCKED` | Blocked URL via blocklist or Safe Mode restriction violation [apps/api/src/controllers/v2/scrape.ts:111-135]() |
| `403` | `THREAT_PROTECTION_BLOCKED` | Domain matched active threat protection policy [apps/api/src/controllers/v2/scrape.ts:145-164]() |
| `400` | `PAYWALLED_CONTENT` | Target page is paywalled and `respectPaywalls` is enforced [apps/api/src/__tests__/snips/v2/scrape-paywall.test.ts:60-67]() |
| `429` | `TOO_MANY_REQUESTS` | Rate limit or keyless credit exhaustion [apps/api/src/controllers/v1/scrape.ts:45-50]() |

Sources: [apps/api/src/controllers/v2/scrape.ts:111-164](), [apps/api/src/__tests__/snips/v2/scrape-paywall.test.ts:60-67](), [apps/api/src/controllers/v1/scrape.ts:45-50]()

---

# Page: Crawl Endpoints

# Crawl Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v1/batch-scrape.ts](apps/api/src/controllers/v1/batch-scrape.ts)
- [apps/api/src/controllers/v2/__tests__/crawl-errors.test.ts](apps/api/src/controllers/v2/__tests__/crawl-errors.test.ts)
- [apps/api/src/controllers/v2/batch-scrape.ts](apps/api/src/controllers/v2/batch-scrape.ts)
- [apps/api/src/lib/error-serde.test.ts](apps/api/src/lib/error-serde.test.ts)

</details>



## Purpose and Scope

This page documents the technical implementation, request handling, data flow, state management, and status monitoring for the `/crawl` and `/batch/scrape` API endpoints across versions v1 and v2. It covers request validation via `crawlRequestSchema` and `batchScrapeRequestSchema` [apps/api/src/controllers/v2/batch-scrape.ts:6-8](), job kickoff workflows through `crawlController` [apps/api/src/controllers/v1/crawl.ts:43]() and `batchScrapeController` [apps/api/src/controllers/v2/batch-scrape.ts:64](), Redis-based crawl state persistence (`StoredCrawl`), concurrency controls, error serialization mechanisms (`serializeTransportableError` and `deserializeTransportableError`) [apps/api/src/lib/error-serde.test.ts:3-11](), and status polling mechanisms (`crawlStatusController`) [apps/api/src/controllers/v1/crawl-status.ts:148]().

Sources: [apps/api/src/controllers/v1/crawl.ts:43-107](), [apps/api/src/controllers/v2/batch-scrape.ts:64-110](), [apps/api/src/controllers/v1/crawl-status.ts:148-169](), [apps/api/src/lib/crawl-redis.ts:18-43](), [apps/api/src/lib/error-serde.test.ts:3-11]()

## Endpoint Architecture and Controller Mapping

Firecrawl exposes multi-page crawling and batch scraping through distinct API controllers across versions v0, v1, and v2. The system translates high-level client intent into discrete queue jobs and Redis-backed state records.

```mermaid
graph TD
    Client["ClientRequest"] -->|POST/v1/crawl| crawlController["crawlController"]
    Client -->|POST/v2/batch/scrape| batchScrapeController["batchScrapeController"]
    
    crawlController -->|ValidatesAndChecksPermissions| crawlRequestSchema["crawlRequestSchema"]
    batchScrapeController -->|ValidatesURLs| batchScrapeRequestSchema["batchScrapeRequestSchema"]
    
    crawlController -->|SavesMetadata| saveCrawl["saveCrawl"]
    batchScrapeController -->|SavesMetadata| saveCrawl
    
    saveCrawl --> Redis["RedisStoredCrawlState"]
    
    crawlController -->|EnqueuesKickoff| _addScrapeJobToBullMQ["_addScrapeJobToBullMQ"]
    batchScrapeController -->|EnqueuesBatchJobs| addScrapeJobs["addScrapeJobs"]
    
    _addScrapeJobToBullMQ --> NuQ["scrapeQueue / NuQ"]
    addScrapeJobs --> NuQ
```

Sources: [apps/api/src/controllers/v1/crawl.ts:43-200](), [apps/api/src/controllers/v2/batch-scrape.ts:64-150](), [apps/api/src/lib/crawl-redis.ts:45-79](), [apps/api/src/services/queue-jobs.ts:154-187]()

## Request Validation, Security, and Permissions

When a crawl or batch scrape request arrives, it passes through security checks before any tasks are enqueued:
1. **Safe Mode Enforcement:** `resolveSafeMode` inspects account flags and request headers to enforce isolation or lockdown constraints [apps/api/src/controllers/v1/crawl.ts:51-62](), [apps/api/src/controllers/v2/batch-scrape.ts:77-84]().
2. **Zero Data Retention (ZDR):** Computed via `getScrapeZDR` or forced by plan flags and lockdown states [apps/api/src/controllers/v1/crawl.ts:65-68](), [apps/api/src/controllers/v2/batch-scrape.ts:125-130]().
3. **Threat Protection:** `resolveThreatProtection` and `checkUrl` validate seed URLs against blocklists and threat intelligence feeds [apps/api/src/controllers/v1/crawl.ts:70-76](), [apps/api/src/controllers/v1/crawl.ts:110-114](). Seed rejections trigger immediate billing of scan credits via `billTeam` [apps/api/src/controllers/v1/crawl.ts:119-134](), [apps/api/src/controllers/v2/batch-scrape.ts:50-50]().
4. **Permissions Check:** `checkPermissions` evaluates team limits, format restrictions, and requested crawler options [apps/api/src/controllers/v1/crawl.ts:88-100](), [apps/api/src/controllers/v2/batch-scrape.ts:100-103]().
5. **Key Format Restrictions:** `checkKeyFormatRestriction` ensures the API key has privileges for requested actions and output formats [apps/api/src/controllers/v1/crawl.ts:158-169](), [apps/api/src/controllers/v2/batch-scrape.ts:112-123]().

Sources: [apps/api/src/controllers/v1/crawl.ts:47-169](), [apps/api/src/controllers/v2/batch-scrape.ts:68-123]()

## Job Submission and Kickoff Flow

Once validated, `crawlController` initializes crawl state in Redis and dispatches a kickoff job to the queue system.

```mermaid
sequenceDiagram
    participant Client as "APIClient"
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
    
    crawlStatusController -->|RetrievesGroupStatus| crawlGroup["crawlGroup.getGroup"]
    crawlStatusController -->|RetrievesStoredMeta| getCrawl["getCrawl"]
    crawlStatusController -->|FetchesNumericMetrics| getGroupNumericStats["scrapeQueue.getGroupNumericStats"]
    crawlStatusController -->|ReadsBilledCredits| readRequestCredits["readRequestCredits"]
    
    crawlStatusController -->|AssemblesAndReturnsJSON| Response["CrawlStatusResponse"]
```

The status controller queries `crawlGroup` status, retrieves numeric statistics from the NuQ queue (`getGroupNumericStats`), inspects Bigtable or analytics storage for billed credits (`readRequestCredits`), and checks for kickoff errors (`getCrawlError`) [apps/api/src/controllers/v1/crawl-status.ts:160-196](). Cancellations are marked via `crawl-redis.ts` flags (`cancelled: true`), which workers inspect before executing further child jobs [apps/api/src/lib/crawl-redis.ts:25](). Additionally, crawl errors are systematically serialized/deserialized via `serializeTransportableError` and `deserializeTransportableError` to transmit failure codes (e.g., `SCRAPE_SITE_ERROR`, `CRAWL_DENIAL`) across workers and API controllers [apps/api/src/lib/error-serde.test.ts:3-11](), [apps/api/src/controllers/v2/__tests__/crawl-errors.test.ts:22-44]().

Sources: [apps/api/src/controllers/v1/crawl-status.ts:148-225](), [apps/api/src/lib/crawl-redis.ts:25](), [apps/api/src/lib/error-serde.test.ts:3-11](), [apps/api/src/controllers/v2/__tests__/crawl-errors.test.ts:22-44]()

---

# Page: Map Endpoints

# Map Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v1/batch-scrape.test.ts](apps/api/src/__tests__/snips/v1/batch-scrape.test.ts)
- [apps/api/src/__tests__/snips/v1/concurrency.test.ts](apps/api/src/__tests__/snips/v1/concurrency.test.ts)
- [apps/api/src/__tests__/snips/v1/crawl.test.ts](apps/api/src/__tests__/snips/v1/crawl.test.ts)
- [apps/api/src/__tests__/snips/v1/json-extract-format.test.ts](apps/api/src/__tests__/snips/v1/json-extract-format.test.ts)
- [apps/api/src/__tests__/snips/v1/json-extract-prompt-injection.test.ts](apps/api/src/__tests__/snips/v1/json-extract-prompt-injection.test.ts)
- [apps/api/src/__tests__/snips/v1/map.test.ts](apps/api/src/__tests__/snips/v1/map.test.ts)
- [apps/api/src/__tests__/snips/v1/menu.test.ts](apps/api/src/__tests__/snips/v1/menu.test.ts)
- [apps/api/src/__tests__/snips/v1/product.test.ts](apps/api/src/__tests__/snips/v1/product.test.ts)
- [apps/api/src/controllers/v2/map.ts](apps/api/src/controllers/v2/map.ts)
- [apps/api/src/lib/gcs-jobs.test.ts](apps/api/src/lib/gcs-jobs.test.ts)
- [apps/api/src/lib/gcs-jobs.ts](apps/api/src/lib/gcs-jobs.ts)
- [apps/api/src/lib/zdr-queue.test.ts](apps/api/src/lib/zdr-queue.test.ts)
- [apps/api/src/lib/zdr-queue.ts](apps/api/src/lib/zdr-queue.ts)
- [apps/api/src/lib/zdrcleaner.test.ts](apps/api/src/lib/zdrcleaner.test.ts)
- [apps/api/src/lib/zdrcleaner.ts](apps/api/src/lib/zdrcleaner.ts)
- [apps/api/src/services/logging/log_job.test.ts](apps/api/src/services/logging/log_job.test.ts)
- [apps/api/src/services/zdr-worker.ts](apps/api/src/services/zdr-worker.ts)

</details>



## Purpose and Scope
The `/map` endpoints provide high-performance URL discovery, sitemap parsing, and link filtering across target web properties without executing full-page DOM scrapers or heavy extraction pipelines. They power site structure analysis, crawl planning, and natural language parameter generation.

Sources: [apps/api/src/controllers/v2/map.ts:32-35](), [apps/api/src/lib/map-utils.ts:83-122]()

---

## API Versions

### v1 Map Endpoint
`POST /v1/map`
Maintains backward compatibility by returning a flat array of discovered URL strings alongside request metadata.

Sources: [apps/api/src/controllers/v1/map.ts:12-55]()

### v2 Map Endpoint
`POST /v2/map`
Returns structured `MapDocument` objects containing discovered URLs and optional metadata such as page titles and descriptions.

Sources: [apps/api/src/controllers/v2/map.ts:32-207]()

---

## Request Schema and Validation

Incoming requests are validated via Zod schemas (`mapRequestSchema`) defined within controllers. Common parameters include:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | `string` | **required** | Target root URL to map [apps/api/src/controllers/v2/types.ts:36-85]() |
| `search` | `string` | `undefined` | Optional search query to filter and rank discovered URLs via cosine similarity [apps/api/src/lib/map-utils.ts:316-321]() |
| `limit` | `number` | `5000` | Maximum number of URLs to return [apps/api/src/controllers/v1/types.ts:942-961]() |
| `includeSubdomains` | `boolean` | `true` | Whether to include subdomains in discovery results [apps/api/src/lib/map-utils.ts:86]() |
| `sitemap` | `string` | `"include"` | Sitemap handling strategy (`"skip"`, `"include"`, `"only"`) [apps/api/src/controllers/v2/types.ts:960-981]() |
| `useIndex` | `boolean` | `true` | Query the Supabase index cache for previously discovered URLs [apps/api/src/lib/map-utils.ts:94]() |
| `ignoreCache` | `boolean` | `false` | Skip Redis cache retrieval for search/Fire Engine outputs [apps/api/src/lib/map-utils.ts:95]() |

Sources: [apps/api/src/controllers/v2/types.ts:960-1013](), [apps/api/src/lib/map-utils.ts:83-122]()

---

## URL Discovery Flow

The following diagram bridges the high-level request lifecycle (Natural Language Space / API Request) to concrete code entities responsible for URL resolution and routing.

Title: "Map Request Execution and Discovery Flow"
```mermaid
flowchart TB
    Req["POST /v2/map"] --> Parse["mapRequestSchema.parse()"]
    Parse --> CheckSafe["resolveSafeMode()"]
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

Sources: [apps/api/src/controllers/v2/map.ts:32-207](), [apps/api/src/lib/map-utils.ts:83-250]()

---

## Discovery Methods

1. **Specialized Resolvers (`resolveViaAvgrab`)**: Bypasses standard site crawling for recognized pattern URLs (e.g., social media profile trees) [apps/api/src/controllers/v2/map.ts:132-187]().
2. **Index Cache Query (`queryIndex`)**: Queries domain splits against internal storage via `queryIndexAtDomainSplitLevelWithMeta` and `queryIndexAtSplitLevelWithMeta` [apps/api/src/lib/map-utils.ts:54-81]().
3. **Sitemap Parsing**: Instantiates a crawler via `crawlToCrawler` to inspect `robots.txt` and parse XML sitemaps [apps/api/src/lib/map-utils.ts:166-191]().
4. **Search-Based Discovery (`fireEngineMap`)**: Executes targeted search queries (`site:url`) with results cached in Redis [apps/api/src/lib/map-utils.ts:227-235]().

Sources: [apps/api/src/controllers/v2/map.ts:132-187](), [apps/api/src/lib/map-utils.ts:54-235]()

---

## Ranking, Filtering, and Deduplication

Discovered documents undergo rigorous normalization, similarity ranking, and deduplication through distinct utility modules, mapping input options to structured output arrays.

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

Sources: [apps/api/src/controllers/v2/map.ts:32-207](), [apps/api/src/lib/map-utils.ts:38-81](), [apps/api/src/lib/map-cosine.ts:1-10](), [apps/api/src/lib/validateUrl.ts:12-19]()

---

## Natural Language Parameter Preview

The `crawlParamsPreviewController` uses map capabilities to inspect website structures (`buildPromptWithWebsiteStructure`) and feed discovered links into an LLM via `generateCrawlerOptionsFromPrompt` [apps/api/src/controllers/v2/crawl-params-preview.ts:47-135]().

Sources: [apps/api/src/controllers/v2/crawl-params-preview.ts:47-135]()

---

## Billing, Safety, and Logging

- **Billing**: Successful requests trigger `billTeam` with credit metering [apps/api/src/controllers/v2/map.ts:140-153]().
- **Safe Mode & ZDR**: Zero Data Retention (`zeroDataRetention`) and Safe Mode lockdown rules enforce cache-only index lookups without outbound web requests [apps/api/src/controllers/v2/map.ts:36-77]().
- **Audit Logging**: Jobs are recorded via `logMap` and `logRequest` [apps/api/src/controllers/v2/map.ts:116-127](), [apps/api/src/controllers/v2/map.ts:159-180]().

Sources: [apps/api/src/controllers/v2/map.ts:36-180]()

---

# Page: Extract and Agent Endpoints

# Extract and Agent Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v0/crawl.ts](apps/api/src/controllers/v0/crawl.ts)
- [apps/api/src/controllers/v0/scrape.ts](apps/api/src/controllers/v0/scrape.ts)
- [apps/api/src/controllers/v0/search.ts](apps/api/src/controllers/v0/search.ts)
- [apps/api/src/controllers/v1/extract.ts](apps/api/src/controllers/v1/extract.ts)
- [apps/api/src/controllers/v1/search.ts](apps/api/src/controllers/v1/search.ts)
- [apps/api/src/controllers/v2/__tests__/agent-status.test.ts](apps/api/src/controllers/v2/__tests__/agent-status.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-zdr-passthrough.test.ts](apps/api/src/controllers/v2/__tests__/agent-zdr-passthrough.test.ts)
- [apps/api/src/controllers/v2/__tests__/extract-status-agent.test.ts](apps/api/src/controllers/v2/__tests__/extract-status-agent.test.ts)
- [apps/api/src/controllers/v2/agent-status.ts](apps/api/src/controllers/v2/agent-status.ts)
- [apps/api/src/controllers/v2/extract-status.ts](apps/api/src/controllers/v2/extract-status.ts)
- [apps/api/src/controllers/v2/extract.ts](apps/api/src/controllers/v2/extract.ts)
- [apps/api/src/lib/extract-v3-status.ts](apps/api/src/lib/extract-v3-status.ts)
- [apps/api/src/lib/operational-job-access.test.ts](apps/api/src/lib/operational-job-access.test.ts)
- [apps/api/src/lib/operational-job-access.ts](apps/api/src/lib/operational-job-access.ts)
- [apps/api/src/lib/permissions.ts](apps/api/src/lib/permissions.ts)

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

Sources: [apps/api/src/controllers/v1/extract-status.ts:37-129](), [apps/api/src/controllers/v2/agent-status.ts:78-166]()

---

## 2. Extract Endpoint Architecture & Request Flow

The `/extract` endpoint accepts a target set of URLs, an optional user prompt, system instructions, and a target JSON schema. If no URLs are provided, the system falls back to automated search query generation.

### Extract Request Flow Diagram

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Client["Client API Request<br/>(Prompt + Schema)"]
        UserPrompt["User Prompt & Extract Intent"]
    end

    subgraph "CodeEntitySpace"
        ExtractCtrl["apps/api/src/controllers/v1/extract.ts<br/>extractController"]
        SchemaNorm["apps/api/src/controllers/v1/types.ts<br/>normalizeExtractSchema"]
        RedisStore["apps/api/src/lib/extract/extract-redis.ts<br/>saveExtract / saveExtractResult"]
        AsyncWorker["extract-worker<br/>processExtractJob"]
        BigtableJob["apps/api/src/lib/job-access-store.ts<br/>readApiJobAccess"]
        StatusCtrl["apps/api/src/controllers/v2/extract-status.ts<br/>extractStatusController"]
        GCSStore["apps/api/src/lib/gcs-jobs.ts<br/>getJobFromGCS"]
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

Sources: [apps/api/src/controllers/v1/extract.ts:116-190](), [apps/api/src/controllers/v2/extract-status.ts:37-90](), [apps/api/src/lib/extract/extract-redis.ts:51-74]()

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

The `agentStatusController` function handles verification of job ownership via Bigtable operational job access lookups (`[apps/api/src/lib/operational-job-access.ts:61-66]()`) and queries the underlying Extract V3 agent status service (`[apps/api/src/lib/extract-v3-status.ts:87-209]()`). It implements robust upstream timeout handling, retries for transient HTTP errors (`502`, `503`, `504`), and maps zero-data-retention expirations to HTTP 410 responses (`[apps/api/src/lib/extract-v3-status.ts:178-192](), [apps/api/src/controllers/v2/agent-status.ts:112-118]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AgentClient["SDK / Client Poll Loop"]
        AgentPrompt["Autonomous Agent Goal / Prompt"]
    end

    subgraph "CodeEntitySpace"
        StatusRoute["apps/api/src/controllers/v2/agent-status.ts<br/>agentStatusController"]
        JobAccess["apps/api/src/lib/operational-job-access.ts<br/>getAgentJobAccess"]
        V3Status["apps/api/src/lib/extract-v3-status.ts<br/>getExtractV3AgentStatus"]
        PythonFix["apps/api/src/controllers/v2/agent-status.ts<br/>isIncompatiblePythonSdkOrigin"]
    end

    AgentClient -->|GET /v2/agent/:jobId/status| StatusRoute
    AgentPrompt --> StatusRoute
    StatusRoute --> JobAccess
    StatusRoute --> V3Status
    V3Status --> PythonFix
    PythonFix -->|Compatible Model Response| AgentClient
```

Sources: [apps/api/src/controllers/v2/agent-status.ts:78-166](), [apps/api/src/lib/extract-v3-status.ts:87-209](), [apps/api/src/lib/operational-job-access.ts:61-66]()

#### Python SDK Compatibility Layer
Older Python SDK versions (`< 4.37.1`) utilize strict Pydantic literals for models (`Literal["spark-1-pro", "spark-1-mini"]`) and crash with a `ValidationError` when encountering newer model identifiers like `"spark-2"`. The backend inspects the client origin string (`PYTHON_SDK_ORIGIN`) and gracefully falls back to reporting `"spark-1-pro"` for legacy client versions (`PYTHON_SDK_SPARK_2_FIX`) [apps/api/src/controllers/v2/agent-status.ts:30-48]().

Sources: [apps/api/src/controllers/v2/agent-status.ts:30-48]()

### Agent List Controller (`agentListController`)

The agent list endpoint provides a paginated history of recent agent executions for a specific team, querying ClickHouse for request metadata and agent session settings [apps/api/src/controllers/v2/agent-list.ts:64-195]().

- **Cursor Pagination**: Uses keyset pagination ordered by `(created_at DESC, id DESC)` with millisecond precision (`DateTime64(3)`) to prevent skipping records created within the same millisecond [apps/api/src/controllers/v2/agent-list.ts:152-160]().
- **Option Parsing**: Safely parses JSON-serialized options columns retrieved from ClickHouse rows via `parseAgentOptions` [apps/api/src/controllers/v2/agent-list.ts:25-35]().

Sources: [apps/api/src/controllers/v2/agent-list.ts:25-195]()

---

## 5. Job Status, Access Control, and Persistence

Both extract and agent endpoints enforce team isolation and security using cryptographically secure job identifiers (UUIDv7) and Bigtable-backed access control rows [apps/api/src/lib/operational-job-access.ts:25-47]().

### Job State and Expiry Resolution

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserCheck["User Fetching Job Result"]
    end

    subgraph "CodeEntitySpace"
        ExtractStatus["apps/api/src/controllers/v2/extract-status.ts<br/>extractStatusController"]
        AccessCheck["apps/api/src/lib/operational-job-access.ts<br/>getExtractJobAccess"]
        RedisLookup["apps/api/src/lib/extract/extract-redis.ts<br/>getExtract / getExtractResult"]
        GCSLookup["apps/api/src/lib/gcs-jobs.ts<br/>getJobFromGCS"]
        StateStore["apps/api/src/lib/job-state-store.ts<br/>readExtractJobState"]
    end

    UserCheck -->|GET /v1/extract/:jobId| ExtractStatus
    ExtractStatus --> AccessCheck
    AccessCheck --> RedisLookup
    RedisLookup -->|Miss| StateStore
    StateStore -->|Terminal Data| GCSLookup
```

- **Multi-Tier Result Retrieval**: Results are fetched first from Google Cloud Storage (`GCS_BUCKET_NAME`) if configured [apps/api/src/controllers/v2/extract-status.ts:21-28](), falling back to Redis result storage (`getExtractResult`) [apps/api/src/controllers/v2/extract-status.ts:30-33]() or Bigtable terminal state records [apps/api/src/controllers/v2/extract-status.ts:100-115]().
- **TTL Management**: Active extract jobs maintain operational TTL states, while terminal results persist according to configured expiration rules [apps/api/src/controllers/v2/extract-status.ts:110-112]().

Sources: [apps/api/src/controllers/v2/extract-status.ts:21-164](), [apps/api/src/lib/operational-job-access.ts:25-66]()

---

## 6. Usage, Billing, and Zero Data Retention Constraints

- **Credit Billing**: Extract and agent tasks track token consumption and bill credit costs back to the team via unified billing mechanisms (`[apps/api/src/controllers/v2/extract-status.ts:160-162]()`).
- **Zero Data Retention (ZDR)**: If a team has forced Zero Data Retention enabled (`getScrapeZDR === "forced"`), extract endpoints reject the request [apps/api/src/controllers/v1/extract.ts:124-130](), because external LLM provider calls require temporary payload processing that violates strict ZDR compliance policies.

Sources: [apps/api/src/controllers/v1/extract.ts:124-130](), [apps/api/src/controllers/v2/extract-status.ts:160-162]()

---

# Page: Search Endpoints

# Search Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/gov.test.ts](apps/api/src/__tests__/snips/v2/gov.test.ts)
- [apps/api/src/__tests__/snips/v2/search.test.ts](apps/api/src/__tests__/snips/v2/search.test.ts)
- [apps/api/src/controllers/v2/__tests__/gov-search.test.ts](apps/api/src/controllers/v2/__tests__/gov-search.test.ts)
- [apps/api/src/controllers/v2/search.ts](apps/api/src/controllers/v2/search.ts)
- [apps/api/src/lib/research-upstream.ts](apps/api/src/lib/research-upstream.ts)
- [apps/api/src/routes/v2.ts](apps/api/src/routes/v2.ts)
- [apps/api/src/search/gov.test.ts](apps/api/src/search/gov.test.ts)
- [apps/api/src/search/gov.ts](apps/api/src/search/gov.ts)
- [apps/api/src/search/operators.ts](apps/api/src/search/operators.ts)

</details>



## Purpose and Scope

This document details the architecture, request handling, category routing (including `developer`, `gov`, and web categories), query operators, search options, and result scraping for Firecrawl's search endpoints. Search endpoints integrate with multiple upstream backends and providers (such as SearXNG, DuckDuckGo, and Fire Engine) to retrieve query results, apply threat protection, optionally execute code/research upstream proxies, and feed results through the standard scraping and highlighting pipelines.

Sources: [apps/api/src/controllers/v1/search.ts:1-78](), [apps/api/src/controllers/v2/search.ts:1-50](), [apps/api/src/search/developer.ts:1-10](), [apps/api/src/search/gov.ts:1-35]()

---

## API Versions and Endpoints

Search capabilities are exposed across multiple API versions, supporting flat arrays, structured multi-source responses, and specialized category queries:

| Endpoint | API Version | Response Format | Key Features |
|----------|-------------|-----------------|--------------|
| `POST /v0/search` | v0 | Flat array | Legacy support, basic search options [apps/api/src/controllers/v0/search.ts:182-250]() |
| `POST /v1/search` | v1 | Flat array | Optional scraping, `includeDomains`, `excludeDomains` [apps/api/src/controllers/v1/search.ts:96-150]() |
| `POST /v2/search` | v2 | Structured (`web`, `news`, `images`, `developer`, `gov`) | Categories, agent task context (`objective`, `clientModel`), feedback tracking [apps/api/src/controllers/v2/search.ts:45-100]() |

Sources: [apps/api/src/controllers/v0/search.ts:182-250](), [apps/api/src/controllers/v1/search.ts:96-150](), [apps/api/src/controllers/v2/search.ts:45-100]()

---

## Search Categories, Query Building, and Operators

Query parsing, category expansion, and query operator planning are handled by specialized helper modules.

### Query Building Logic (`buildSearchQuery`)
The `buildSearchQuery` function [apps/api/src/lib/search-query-builder.ts:57-130]() constructs the final search query string by appending domain filters and site restrictions:
- **String and Object Categories**: Evaluates `category` inputs [apps/api/src/lib/search-query-builder.ts:67-100](). For example, `research` applies academic domain operators (`arxiv.org`, `scholar.google.com`, etc.) [apps/api/src/lib/search-query-builder.ts:24-39](). Note that the legacy `github` category has been deprecated and removed; users seeking GitHub issues or pull requests must use the `developer` category or specify `includeDomains: ["github.com"]` [apps/api/src/controllers/v2/search.ts:81-171]().
- **Domain Filtering**: Appends `includeDomains` and `excludeDomains` operators directly to ensure strict domain containment [apps/api/src/lib/search-query-builder.ts:113-124]().

### Query Operators (`parseQueryOperators` and `planOperatorQuery`)
Search queries support syntax tokens such as `site:`, `inurl:`, and `intitle:`. Because search providers handle combinations of `site:` with `inurl:` or `intitle:` inconsistently, `planOperatorQuery` parses these tokens via `parseQueryOperators` and normalizes the query structure [apps/api/src/search/operators.ts:70-126]():
- **Operator Extraction**: Identifies site restrictions, URL path fragments, and title keywords [apps/api/src/search/operators.ts:70-93]().
- **Relaxed Planning**: Rewrites complex queries into clean provider-side queries accompanied by post-processing filters enforced via `matchesQueryOperators` [apps/api/src/search/operators.ts:100-189]().

### Developer Category (`searchDeveloperCategory`)
When requests specify the `developer` category [apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts:189-208](), routing delegates to `searchDeveloperCategory` [apps/api/src/search/developer.ts:12-62]():
- **Upstream Integration**: Queries the `/v2/code/search` research proxy endpoint via `fetchResearchUpstream` [apps/api/src/search/developer.ts:17-23]().
- **Normalization**: Maps code passages into the standard `WebSearchResult` shape [apps/api/src/search/developer.ts:36-57]().
- **Ledger Logging**: Records entries in the `code_searches` table via `logResearchEndpoint` [apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts:173-187]().

Sources: [apps/api/src/lib/search-query-builder.ts:57-174](), [apps/api/src/search/developer.ts:1-62](), [apps/api/src/search/operators.ts:1-189](), [apps/api/src/controllers/v2/search.ts:81-171]()

---

## Government Index Search and Routing (`searchGovIfRouted` and `searchGovCategory`)

Government-related searches are managed by `searchGovCategory` and the automatic routing mechanism `searchGovIfRouted` [apps/api/src/search/gov.ts:67-197]():
- **Upstream Communication**: Dispatches requests to the search platform via `fetchGovUpstream` [apps/api/src/lib/research-upstream.ts:118-145]() passing team identifiers, zero-data-retention headers, and US-only processing flags [apps/api/src/search/gov.ts:81-90]().
- **Automatic Routing**: `searchGovIfRouted` evaluates queries against the search platform's classification service. If classified as government (`GOVERNMENT`), the engine routes execution to the specialized government index with built-in circuit breaking and fallback protection [apps/api/src/search/gov.ts:134-197]().

Sources: [apps/api/src/search/gov.ts:67-197](), [apps/api/src/lib/research-upstream.ts:118-145](), [apps/api/src/search/gov.test.ts:43-143]()

---

## Search Execution Flow

The system delegates query execution to `executeSearch`, which coordinates search providers, threat evaluation, domain mapping, and optional result scraping.

Diagram: Search Execution and Category Routing Architecture (Natural Language Space to Code Entity Space)
```mermaid
sequenceDiagram
    participant Client as "Client"
    participant searchController as "searchController"
    participant executeSearch as "executeSearch"
    participant searchGovIfRouted as "searchGovIfRouted"
    participant fetchGovUpstream as "fetchGovUpstream"
    participant searchDeveloperCategory as "searchDeveloperCategory"
    participant searxng_search as "searxng_search"
    participant checkUrlsAgainstThreatPolicy as "checkUrlsAgainstThreatPolicy"

    Client->>searchController: "POST /v2/search"
    searchController->>executeSearch: "executeSearch(options, context)"

    alt Wants Gov Category / Routed Gov
        executeSearch->>searchGovIfRouted: "searchGovIfRouted(options, searchId, logger)"
        searchGovIfRouted->>fetchGovUpstream: "fetchGovUpstream(...)"
        fetchGovUpstream-->>searchGovIfRouted: "Upstream Government Response"
    else Wants Developer Category
        executeSearch->>searchDeveloperCategory: "searchDeveloperCategory(options, logger)"
        searchDeveloperCategory-->>executeSearch: "Array<WebSearchResult>"
    else Standard Web Search
        executeSearch->>searxng_search: "searxng_search(query, searchOptions)"
        searxng_search-->>executeSearch: "Array<SearchResult>"
    end

    executeSearch->>checkUrlsAgainstThreatPolicy: "checkUrlsAgainstThreatPolicy(urls, policy)"
    checkUrlsAgainstThreatPolicy-->>executeSearch: "Filtered URL List"

    executeSearch-->>searchController: "SearchExecuteResult"
    searchController-->>Client: "200 OK (Structured Results)"
```
Sources: [apps/api/src/controllers/v2/search.ts:84-114](), [apps/api/src/search/execute.ts:77-182](), [apps/api/src/search/gov.ts:67-197](), [apps/api/src/lib/research-upstream.ts:118-145]()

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
- **Credit Projection**: `projectSearchTotalCredits` estimates total credit expenditure prior to execution, taking into account optional result scraping and threat checks [apps/api/src/controllers/v2/search.ts:39-40]().
- **Keyless Reserves**: Unauthenticated or keyless requests reserve credits via `reserveKeylessCredits`, returning structured 429 errors when exhausted [apps/api/src/controllers/v2/search.ts:17-18]().
- **ZDR Enforcement**: When ZDR flags are active (`getSearchForcedKind`, `getSearchZDR`), logs and tracking identifiers are scrubbed or routed securely to prevent persistence of sensitive search queries [apps/api/src/controllers/v2/search.ts:31-100]().

Sources: [apps/api/src/controllers/v2/search.ts:1-114](), [apps/api/src/controllers/v2/__tests__/gov-search.test.ts:147-162]()

---

# Page: Browser Session Endpoints

# Browser Session Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/bash.test.ts](apps/api/src/__tests__/snips/v2/bash.test.ts)
- [apps/api/src/controllers/v2/__tests__/bash.test.ts](apps/api/src/controllers/v2/__tests__/bash.test.ts)
- [apps/api/src/controllers/v2/__tests__/browser-mcp-credits.test.ts](apps/api/src/controllers/v2/__tests__/browser-mcp-credits.test.ts)
- [apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts](apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts)
- [apps/api/src/controllers/v2/bash.ts](apps/api/src/controllers/v2/bash.ts)
- [apps/api/src/controllers/v2/browser.ts](apps/api/src/controllers/v2/browser.ts)
- [apps/api/src/controllers/v2/scrape-browser.ts](apps/api/src/controllers/v2/scrape-browser.ts)
- [apps/api/src/lib/browser-billing.ts](apps/api/src/lib/browser-billing.ts)
- [apps/api/src/lib/browser-lifecycle.ts](apps/api/src/lib/browser-lifecycle.ts)
- [apps/api/src/lib/hosted-bash/docs.test.ts](apps/api/src/lib/hosted-bash/docs.test.ts)
- [apps/api/src/lib/hosted-bash/docs.ts](apps/api/src/lib/hosted-bash/docs.ts)
- [apps/api/src/lib/hosted-bash/firecrawl-command.ts](apps/api/src/lib/hosted-bash/firecrawl-command.ts)
- [apps/api/src/lib/hosted-bash/limits.ts](apps/api/src/lib/hosted-bash/limits.ts)
- [apps/api/src/routes/shared.ts](apps/api/src/routes/shared.ts)
- [apps/api/src/services/autumn/hosted-mcp-gate.ts](apps/api/src/services/autumn/hosted-mcp-gate.ts)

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
  location: countryLocationSchema.optional(),
  __agentInterop: z
    .object({
      auth: z.string(),
      requestId: z.string().uuid(),
      shouldBill: z.boolean(),
      hostedMcp: z.boolean().optional(),
    })
    .optional(),
});
```

[apps/api/src/controllers/v2/browser.ts:41-64]()

**Key Implementation Details:**
- Safe mode validation checks `getSafeMode(req.acuc?.flags)` to reject browser operations if restricted [apps/api/src/controllers/v2/browser.ts:121-125]().
- Keyless free tier exhaustion handling intercepts `BrowserSessionError` with status `429` and `KEYLESS_FREE_TIER_LIMIT_MESSAGE` to provide a signup URL [apps/api/src/controllers/v2/browser.ts:85-97]().

**Sources:** [apps/api/src/controllers/v2/browser.ts:41-151]()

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
    url: z.string().optional(),
  })
  .refine(data => data.code || data.prompt, {
    message: "Either 'code' or 'prompt' must be provided.",
  });
```

[apps/api/src/controllers/v2/scrape-browser.ts:1-124]()

**Key Logic:**
- Validates database authentication configuration and scrape job access via `getScrapeJobAccess` and `readScrapeJobState`.
- Supports execution via `executePromptViaBrowserAgent` or code execution via `executeCodeViaBrowserSession`.

**Sources:** [apps/api/src/controllers/v2/scrape-browser.ts:1-124]()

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

[apps/api/src/controllers/v2/browser.ts:66-77]()

**Controller Implementation (`browserExecuteController`):**
- Validates session existence and status (`destroyed` sessions return status `410`) [apps/api/src/controllers/v2/browser.ts:183-186]().
- Executes code via `executeHangarBrowser` and logs session activity using `enqueueBrowserSessionActivity` [apps/api/src/controllers/v2/browser.ts:191-200]().

**Sources:** [apps/api/src/controllers/v2/browser.ts:171-212]()

---

## Database Schema for Browser Sessions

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

**Sources:** [apps/api/requests/v2/browser.requests.http:1-114]()

---

# Page: Request and Response Schemas

# Request and Response Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/scrape-paywall.test.ts](apps/api/src/__tests__/snips/v2/scrape-paywall.test.ts)
- [apps/api/src/controllers/v1/scrape.ts](apps/api/src/controllers/v1/scrape.ts)
- [apps/api/src/controllers/v1/types.ts](apps/api/src/controllers/v1/types.ts)
- [apps/api/src/controllers/v2/scrape.ts](apps/api/src/controllers/v2/scrape.ts)
- [apps/api/src/controllers/v2/types.ts](apps/api/src/controllers/v2/types.ts)
- [apps/api/src/lib/permissions.test.ts](apps/api/src/lib/permissions.test.ts)
- [apps/api/src/lib/safe-mode.test.ts](apps/api/src/lib/safe-mode.test.ts)
- [apps/api/src/lib/safe-mode.ts](apps/api/src/lib/safe-mode.ts)
- [apps/api/src/main/runWebScraper.ts](apps/api/src/main/runWebScraper.ts)
- [apps/api/src/types.ts](apps/api/src/types.ts)

</details>



This page documents the core data types, schemas, and validation logic used throughout the Firecrawl API. These schemas define the structure of requests, responses, and configuration options for all API endpoints.

Firecrawl uses [Zod](https://github.com/colinhacks/zod) for runtime schema validation and type inference. The type system is organized into major API versions (v0, v1, and v2) with distinct schemas and validation rules. Primary schema definitions are in `apps/api/src/controllers/v1/types.ts` [apps/api/src/controllers/v1/types.ts:1-203]() and `apps/api/src/controllers/v2/types.ts` [apps/api/src/controllers/v2/types.ts:1-186]().

## Overview

Key characteristics of the schema system:
- **Runtime validation**: All incoming requests are validated against Zod schemas before processing, such as in `extractController` [apps/api/src/controllers/v1/extract.ts:111-118]() and `apps/api/src/controllers/v2/extract.ts:35-41` [apps/api/src/controllers/v2/types.ts:6-6]().
- **Type safety**: TypeScript types are automatically inferred from Zod schemas using `z.infer<>`.
- **Schema normalization**: OpenAI-compatible JSON schemas undergo normalization via `normalizeSchemaForOpenAI` to handle strict LLM requirements [apps/api/src/controllers/v2/types.ts:109-196]().
- **Strict validation**: v2 uses strict validation wrappers to catch unrecognized keys and provide helpful error messages [apps/api/src/controllers/v2/types.ts:95-107]().
- **Preprocessing**: URLs, formats, and other fields undergo preprocessing (e.g., protocol normalization via `.overwrite()`) before validation [apps/api/src/controllers/v2/types.ts:43-68]().

Sources: [apps/api/src/controllers/v1/types.ts:1-203](), [apps/api/src/controllers/v2/types.ts:43-107]()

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
In v1, formats are simple strings defined in the `Format` type: `markdown`, `html`, `rawHtml`, `links`, `screenshot`, `screenshot@fullPage`, `extract`, `json`, `summary`, `changeTracking`, `branding`, `product`, `menu` [apps/api/src/controllers/v1/types.ts:33-47]().

### v2 Format Objects
v2 introduces format objects which allow per-format configuration and preprocessing.

Sources: [apps/api/src/controllers/v1/types.ts:33-47](), [apps/api/src/controllers/v2/types.ts:1-100]()

## Request and Response Schemas

### Scrape Endpoint

**Request Schema (v2)**:
Validated via `scrapeRequestSchema` [apps/api/src/controllers/v2/types.ts:12-14](), supporting `url`, `formats`, `onlyMainContent`, `timeout`, `waitFor`, `actions`, and `location`.

Sources: [apps/api/src/controllers/v2/types.ts:12-14]()

### Extract Endpoint

The Extract endpoint performs LLM-based structured data extraction.

**Validation Logic**:
- Validated via extract request schemas defined in controllers [apps/api/src/controllers/v1/types.ts:1-203]() and [apps/api/src/controllers/v2/types.ts:1-186]().
- Handled in controllers such as `extractController` [apps/api/src/controllers/v1/extract.ts:111-118]() and `apps/api/src/controllers/v2/extract.ts` [apps/api/src/controllers/v2/types.ts:6-6]().
- JSON Schema is normalized for OpenAI compatibility via `normalizeSchemaForOpenAI` [apps/api/src/controllers/v2/types.ts:109-196]().

Sources: [apps/api/src/controllers/v1/types.ts:1-203](), [apps/api/src/controllers/v2/types.ts:109-196]()

### Map Endpoint

Map discovery requests are parsed via map request schemas [apps/api/src/controllers/v2/types.ts:6-6]() and processed in map controllers [apps/api/src/controllers/v2/scrape.ts:2-2]().

Diagram: Natural Language Space to Code Entity Space Bridge for Map Discovery
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_REQ["User Map Request"] --> NL_EXEC["URL Discovery & Sitemap Parsing"]
        NL_EXEC --> NL_RES["Discovered Links Array"]
    end

    subgraph "CodeEntitySpace"
        CE_REQ["scrapeRequestSchema in apps/api/src/controllers/v2/types.ts"] --> CE_CTRL["scrapeController in apps/api/src/controllers/v2/scrape.ts"]
        CE_CTRL --> CE_UTIL["providerScrapeController in apps/api/src/controllers/v2/scrape.ts"]
        CE_UTIL --> CE_ENGINE["discoverTools in apps/api/src/controllers/v2/scrape.ts"]
    end

    NL_REQ -.-> CE_REQ
    NL_EXEC -.-> CE_CTRL
    NL_EXEC -.-> CE_UTIL
    NL_RES -.-> CE_ENGINE
```
Sources: [apps/api/src/controllers/v2/types.ts:6-6](), [apps/api/src/controllers/v2/scrape.ts:2-62]()

### Agent Endpoint

The Agent endpoint handles autonomous agent execution runs. Requests are validated using agent request definitions in `apps/api/src/controllers/v2/types.ts` [apps/api/src/controllers/v2/types.ts:1-6]() inside controllers [apps/api/src/controllers/v2/scrape.ts:61-64](). Payload preparation for client SDKs is handled by shared transport mechanisms.

Diagram: Natural Language Space to Code Entity Space Bridge for Agent System
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AG_NL_REQ["Start Autonomous Agent Run"] --> AG_NL_STATUS["Poll Agent Status & Threads"]
        AG_NL_STATUS --> AG_NL_RES["Agent Snapshot & Trace Result"]
    end

    subgraph "CodeEntitySpace"
        AG_CE_REQ["scrapeRequestSchema in apps/api/src/controllers/v2/types.ts"] --> AG_CE_CTRL["scrapeController in apps/api/src/controllers/v2/scrape.ts"]
        AG_CE_CTRL --> AG_CE_PREP["withSpan in apps/api/src/controllers/v2/scrape.ts"]
        AG_CE_PREP --> AG_CE_STATUS["processJobInternal in apps/api/src/controllers/v2/scrape.ts"]
    end

    AG_NL_REQ -.-> AG_CE_REQ
    AG_NL_REQ -.-> AG_CE_CTRL
    AG_NL_STATUS -.-> AG_CE_PREP
    AG_NL_STATUS -.-> AG_CE_STATUS
```
Sources: [apps/api/src/controllers/v2/types.ts:1-6](), [apps/api/src/controllers/v2/scrape.ts:35-64]()

## JSON Schema Normalization

OpenAI has strict requirements for JSON schemas used in structured extraction. Firecrawl normalizes schemas to ensure compatibility.

**Normalization Rules**:
1. **Remove `additionalProperties`**: Deleted if `properties` is present [apps/api/src/controllers/v2/types.ts:159-165]().
2. **Filter `required`**: Ensures required fields actually exist in `properties` [apps/api/src/controllers/v2/types.ts:167-187]().
3. **Handle `$ref`**: Preserves recursive references for OpenAI compatibility [apps/api/src/controllers/v2/types.ts:128-131]().
4. **Validation**: Rejects object types with no properties but `additionalProperties: true` [apps/api/src/controllers/v1/types.ts:175-182]().

Sources: [apps/api/src/controllers/v2/types.ts:109-196](), [apps/api/src/controllers/v1/types.ts:105-194]()

---

# Page: Job Status and Monitoring

# Job Status and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v2/__tests__/agent-status.test.ts](apps/api/src/controllers/v2/__tests__/agent-status.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-zdr-passthrough.test.ts](apps/api/src/controllers/v2/__tests__/agent-zdr-passthrough.test.ts)
- [apps/api/src/controllers/v2/__tests__/crawl-errors.test.ts](apps/api/src/controllers/v2/__tests__/crawl-errors.test.ts)
- [apps/api/src/controllers/v2/__tests__/extract-status-agent.test.ts](apps/api/src/controllers/v2/__tests__/extract-status-agent.test.ts)
- [apps/api/src/controllers/v2/agent-status.ts](apps/api/src/controllers/v2/agent-status.ts)
- [apps/api/src/controllers/v2/extract-status.ts](apps/api/src/controllers/v2/extract-status.ts)
- [apps/api/src/lib/error-serde.test.ts](apps/api/src/lib/error-serde.test.ts)
- [apps/api/src/lib/extract-v3-status.ts](apps/api/src/lib/extract-v3-status.ts)
- [apps/api/src/lib/operational-job-access.test.ts](apps/api/src/lib/operational-job-access.test.ts)
- [apps/api/src/lib/operational-job-access.ts](apps/api/src/lib/operational-job-access.ts)

</details>



This page documents the implementation and architecture of job status tracking, WebSocket streaming, error handling, and job lifecycle states in Firecrawl. It covers REST status endpoints across API versions, operational job access validation, real-time updates via WebSockets, multi-tier status storage (Redis, PostgreSQL, Bigtable, GCS), and job expiry/cleanup mechanics.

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

Sources: [apps/api/src/services/worker/nuq.ts:24-27](), [apps/api/src/controllers/v1/crawl-status.ts:212-234](), [apps/api/src/services/queue-jobs.ts:82-98]()

---

## Status Retrieval Methods

Firecrawl provides multiple mechanisms for retrieving job status: REST endpoints for polling across v0, v1, and v2 APIs, operational job access verification [apps/api/src/lib/operational-job-access.ts:25-72](), and WebSocket connections for real-time streaming updates.

### REST Status Endpoints and Operational Access

**Endpoint Structure by API Version**

| Version | Endpoint Pattern | Job Types |
|---------|------------------|-----------|
| v0 | `GET /v0/crawl/:jobId` | Crawl |
| v1 | `GET /v1/crawl/:jobId` | Crawl / Batch scrape |
| v1 | `GET /v1/scrape/:jobId` | Single Scrape |
| v1 | `GET /v1/extract/:jobId` | Extract |
| v2 | `GET /v2/crawl/:jobId` | Crawl / Batch scrape |
| v2 | `GET /v2/extract/:jobId` | Extract / Agent (`[apps/api/src/controllers/v2/extract-status.ts:37-164]()`) |
| v2 | `GET /v2/agent/:jobId` | Agent Status (`[apps/api/src/controllers/v2/agent-status.ts:78-166]()`) |

Operational job access verification relies on UUIDv7 validation and Bigtable lookups via `resolveOperationalJobAccess` [apps/api/src/lib/operational-job-access.ts:25-47](), ensuring that queries verify team ownership and handle zero data retention (ZDR) expirations [apps/api/src/lib/agent-job-expiry.ts]().

Sources: [apps/api/src/lib/operational-job-access.ts:25-72](), [apps/api/src/controllers/v2/extract-status.ts:37-164](), [apps/api/src/controllers/v2/agent-status.ts:78-166]()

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

Sources: [apps/api/src/controllers/v1/crawl-status-ws.ts:60-167]()

---

## Status Tracking Architecture

Job status is coordinated across multiple backends (Redis, PostgreSQL, Bigtable, and Google Cloud Storage) to decouple hot execution state from long-term persistence.

**Multi-Tier Status Storage**

```mermaid
graph TB
    subgraph "Job Status Query"
        StatusAPI["extractStatusController<br/>(apps/api/src/controllers/v2/extract-status.ts)"]
    end
    
    subgraph "Storage Tiers"
        Redis["Redis / NuQ<br/>getExtract / getExtractResult"]
        GCS["GCS Bucket<br/>getJobFromGCS"]
        Bigtable["Bigtable Job Access Store<br/>readApiJobAccess"]
    end
    
    StatusAPI --> Redis
    StatusAPI --> GCS
    StatusAPI --> Bigtable
```

Sources: [apps/api/src/controllers/v2/extract-status.ts:21-35](), [apps/api/src/lib/operational-job-access.ts:25-47]()

---

## Error Handling and Transportable Errors

Worker errors are transported back to the API using custom serialization logic implemented via `serializeTransportableError` and `deserializeTransportableError` [apps/api/src/lib/error-serde.test.ts:1-153](). This enables structural error reconstruction (e.g., `CrawlDenialError`, `ScrapeJobTimeoutError`) across build boundaries.

**Error Serialization Format**
```
CODE|{"message":"...","stack":"...","detail":{...}}
```

Crawl error controllers collect failed worker reasons and parse them into structured JSON arrays for clients [apps/api/src/controllers/v2/__tests__/crawl-errors.test.ts:31-143]().

Sources: [apps/api/src/lib/error-serde.test.ts:1-153](), [apps/api/src/controllers/v2/__tests__/crawl-errors.test.ts:31-143]()

---

## Code Entity Mapping

The diagram below connects natural language concepts to their concrete code implementations:

```mermaid
graph TD
    subgraph "Natural Language Space"
        CheckAgent["Check Agent Status"]
        CheckExtract["Check Extract Status"]
        ValidateAccess["Verify Job Ownership"]
        SerializeError["Serialize Worker Error"]
    end

    subgraph "Code Entity Space"
        AgentController["agentStatusController<br/>(apps/api/src/controllers/v2/agent-status.ts)"]
        ExtractController["extractStatusController<br/>(apps/api/src/controllers/v2/extract-status.ts)"]
        JobAccess["resolveOperationalJobAccess<br/>(apps/api/src/lib/operational-job-access.ts)"]
        ErrorSerde["serializeTransportableError<br/>(apps/api/src/lib/error-serde.ts)"]
    end

    CheckAgent --> AgentController
    CheckExtract --> ExtractController
    ValidateAccess --> JobAccess
    SerializeError --> ErrorSerde
```

Sources: [apps/api/src/controllers/v2/agent-status.ts:78-166](), [apps/api/src/controllers/v2/extract-status.ts:37-164](), [apps/api/src/lib/operational-job-access.ts:25-47](), [apps/api/src/lib/error-serde.test.ts:1-153]()

---

# Page: Client SDKs

# Client SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/js-sdk/firecrawl/package.json](apps/js-sdk/firecrawl/package.json)
- [apps/js-sdk/firecrawl/src/v2/types.ts](apps/js-sdk/firecrawl/src/v2/types.ts)
- [apps/python-sdk/firecrawl/__init__.py](apps/python-sdk/firecrawl/__init__.py)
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

Firecrawl provides official SDKs for JavaScript/TypeScript (`@mendable/firecrawl-js`) [apps/js-sdk/firecrawl/package.json:2-3]() and Python (`firecrawl-py`) [apps/python-sdk/firecrawl/__init__.py:9-11](), alongside a CLI and various community-supported libraries. These SDKs abstract HTTP transport, authentication, payload serialization, and job polling into idiomatic programming interfaces.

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
    UserApp["UserApplication"]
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
    APIGateway["APIGateway<br/>/v2/scrape, /v2/crawl"]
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
- [apps/python-sdk/firecrawl/v2/client.py:106-161]()
- [apps/python-sdk/firecrawl/v2/client_async.py:100-134]()

---

## JavaScript/TypeScript SDK

The JavaScript SDK is packaged as `@mendable/firecrawl-js` and targets Node.js environments [apps/js-sdk/firecrawl/package.json:2-74](). It provides type safety using `zod` schemas and exposes both a modern v2 client interface and a v1 compatibility layer [apps/js-sdk/firecrawl/package.json:28-34]().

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
    StartOp["InitializeOperation<br/>scrape() / start_crawl()"]
    PollLoop["JobPolling / Watcher<br/>crawl() waiter"]
    ErrorHandling["ExceptionHandling<br/>FirecrawlError / Timeout"]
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
- [apps/python-sdk/firecrawl/__init__.py:1-20]()

---

# Page: JavaScript/TypeScript SDK

# JavaScript/TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/js-sdk/firecrawl/pnpm-lock.yaml](apps/js-sdk/firecrawl/pnpm-lock.yaml)
- [apps/js-sdk/firecrawl/src/__tests__/unit/v2/alexandria-feedback.unit.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v2/alexandria-feedback.unit.test.ts)
- [apps/js-sdk/firecrawl/src/index.ts](apps/js-sdk/firecrawl/src/index.ts)
- [apps/js-sdk/firecrawl/src/v1/index.ts](apps/js-sdk/firecrawl/src/v1/index.ts)
- [apps/js-sdk/firecrawl/src/v1/typed-event-target.ts](apps/js-sdk/firecrawl/src/v1/typed-event-target.ts)
- [apps/js-sdk/firecrawl/src/v2/client.ts](apps/js-sdk/firecrawl/src/v2/client.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/feedback.ts](apps/js-sdk/firecrawl/src/v2/methods/feedback.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/tools.ts](apps/js-sdk/firecrawl/src/v2/methods/tools.ts)
- [apps/js-sdk/firecrawl/src/v2/utils/feedbackTokens.ts](apps/js-sdk/firecrawl/src/v2/utils/feedbackTokens.ts)
- [apps/js-sdk/firecrawl/tsup.config.ts](apps/js-sdk/firecrawl/tsup.config.ts)

</details>



The JavaScript/TypeScript SDK provides a typed client library for interacting with the Firecrawl API, supporting web scraping, crawling, web search, extraction, browser session automation, and tool execution. It targets Node.js environments and exports both ESM and CommonJS bundles [apps/js-sdk/firecrawl/tsup.config.ts:1-16]().

## Package Structure and Build Setup

The SDK build system uses `tsup` configured to target modern Node environments [apps/js-sdk/firecrawl/tsup.config.ts:1-16]().

- **Entrypoints**: The unified entrypoint exposes the v2 client by default, while retaining feature-frozen v1 compatibility and helper utilities [apps/js-sdk/firecrawl/src/index.ts:1-20]().
- **Build Configuration**: Configured via `tsup.config.ts` to output both CommonJS (`cjs`) and ESM (`esm`) formats with declaration maps (`dts: true`) targeting `node22` [apps/js-sdk/firecrawl/tsup.config.ts:1-16]().
- **Dependencies**: Relies on `axios` for HTTP transport, `zod` for runtime schema validation, and typed event targets for job streaming [apps/js-sdk/firecrawl/pnpm-lock.yaml:20-35]().

Sources: [apps/js-sdk/firecrawl/tsup.config.ts:1-16](), [apps/js-sdk/firecrawl/src/index.ts:1-20]()

## Client Architecture and Firecrawl Client

The SDK centers on a unified `Firecrawl` client class that inherits v2 endpoints via `FirecrawlClient` and lazily exposes the v1 legacy compatibility layer [apps/js-sdk/firecrawl/src/index.ts:28-51]().

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserApp["User Application"] --> UnifiedClient["Firecrawl Class (apps/js-sdk/firecrawl/src/index.ts)"]
    end

    subgraph "Code_Entity_Space"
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

- **`FirecrawlClient`**: Implements typed method wrappers for v2 routes including `scrape()`, `crawl()`, `map()`, `batchScrape()`, and Alexandria tools [apps/js-sdk/firecrawl/src/v2/client.ts:157-201](), [apps/js-sdk/firecrawl/src/v2/methods/tools.ts:71-124]().
- **`HttpClient`**: Manages Axios instances, injecting authorization headers and appending SDK origin attribution to requests [apps/js-sdk/firecrawl/src/v2/client.ts:181-188]().

Sources: [apps/js-sdk/firecrawl/src/v2/client.ts:157-201](), [apps/js-sdk/firecrawl/src/index.ts:28-51]()

## v1 Compatibility Layer

The SDK maintains backward compatibility with the v1 API via the `FirecrawlAppV1` class exposed under the `.v1` property on the unified client [apps/js-sdk/firecrawl/src/index.ts:46-51]().

- **Legacy Operations**: Exposes methods conforming to legacy v1 payload and response schemas for older integrations.
- **Lazy Initialization**: Instantiates the v1 client on first access to avoid overhead when using pure v2 methods [apps/js-sdk/firecrawl/src/index.ts:46-51]().

Sources: [apps/js-sdk/firecrawl/src/index.ts:28-51](), [apps/js-sdk/firecrawl/src/v1/index.ts:1-20]()

## Watcher Class and Async Monitoring

The `Watcher` class handles real-time job monitoring for asynchronous operations like crawls and batch scrapes, combining WebSocket connections with HTTP polling fallback.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AsyncMonitor["Monitor Async Crawl Job"] --> WatcherStart["Watcher.start()"]
    end

    subgraph "Code_Entity_Space"
        WatcherStart --> CheckWS{"WebSocket Available?"}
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
    end

    style AsyncMonitor fill:#ffffff,stroke:#333,stroke-width:2px
    style WatcherStart fill:#ffffff,stroke:#333,stroke-width:2px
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
**Diagram: Watcher Implementation Flow**

- **WebSocket & Polling**: Automatically falls back to HTTP polling if WebSocket connectivity fails or is unsupported [apps/js-sdk/firecrawl/src/v2/watcher.ts:1-220]().
- **Event Emission**: Emits typed events such as `document`, `progress`, `error`, and `done` during job execution.

Sources: [apps/js-sdk/firecrawl/src/v2/watcher.ts:1-220](), [apps/js-sdk/firecrawl/src/v2/client.ts:111-115]()

## Tool Execution and Feedback Utilities

The SDK includes specialized support for Alexandria tools and feedback submission, allowing session ratings and token collection [apps/js-sdk/firecrawl/src/v2/methods/tools.ts:126-148](), [apps/js-sdk/firecrawl/src/v2/utils/feedbackTokens.ts:7-19]().

- **`findTools` & `scrapeAlexandria`**: Discovers and executes external tools via Alexandria providers [apps/js-sdk/firecrawl/src/v2/methods/tools.ts:71-148]().
- **`collectFeedbackTokens`**: Gathers and deduplicates feedback tokens from Alexandria call results, retaining the most recent entries [apps/js-sdk/firecrawl/src/v2/utils/feedbackTokens.ts:7-19]().
- **Feedback Methods**: Submits ratings and error reports via `alexandriaFeedback` and `feedback` [apps/js-sdk/firecrawl/src/v2/methods/feedback.ts:21-130]().

Sources: [apps/js-sdk/firecrawl/src/v2/methods/tools.ts:71-148](), [apps/js-sdk/firecrawl/src/v2/utils/feedbackTokens.ts:7-19](), [apps/js-sdk/firecrawl/src/v2/methods/feedback.ts:21-130]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/js-sdk/firecrawl/README.md](apps/js-sdk/firecrawl/README.md)
- [apps/python-sdk/README.md](apps/python-sdk/README.md)
- [apps/python-sdk/firecrawl/client.py](apps/python-sdk/firecrawl/client.py)
- [apps/python-sdk/firecrawl/v2/__init__.py](apps/python-sdk/firecrawl/v2/__init__.py)
- [apps/python-sdk/firecrawl/v2/methods/research.py](apps/python-sdk/firecrawl/v2/methods/research.py)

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

- [apps/js-sdk/firecrawl/src/__tests__/unit/v2/gov.test.ts](apps/js-sdk/firecrawl/src/__tests__/unit/v2/gov.test.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/gov.ts](apps/js-sdk/firecrawl/src/v2/methods/gov.ts)
- [apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_gov_search.py](apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_gov_search.py)
- [apps/python-sdk/firecrawl/types.py](apps/python-sdk/firecrawl/types.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/gov.py](apps/python-sdk/firecrawl/v2/methods/aio/gov.py)
- [apps/python-sdk/firecrawl/v2/methods/feedback.py](apps/python-sdk/firecrawl/v2/methods/feedback.py)
- [apps/python-sdk/firecrawl/v2/methods/gov.py](apps/python-sdk/firecrawl/v2/methods/gov.py)

</details>



This document explains common patterns and practices shared across the JavaScript/TypeScript and Python SDKs. These patterns include job polling, HTTP clients, error handling, format selection, feedback token collection, specialized method wrappers (such as Government Index search), and retry logic.

For SDK-specific implementation details, see [JavaScript/TypeScript SDK](#5.1) or [Python SDK](#5.2). For API endpoint details that the SDKs interact with, see [API Reference](#4).

## Scope and Purpose

Both official SDKs implement consistent design patterns for:
- Initializing secure HTTP client configurations and request timeouts
- Waiting for asynchronous jobs to complete (crawl, batch scrape, extract)
- Handling errors, normalising transport failures, and implementing retry logic
- Selecting output formats (markdown, HTML, screenshot, JSON, etc.) and enforcing client-side validations
- Collecting and managing feedback tokens for session ratings (e.g. Alexandria integrations)
- Executing specialized queries like government index lookups (`govSearch`)

Sources: [apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts:21-44](), [apps/python-sdk/firecrawl/v2/utils/http_client.py:13-28]()

---

## Client Initialization and Authentication

### Basic Configuration

Both SDKs require an API key and optionally accept a custom API URL for self-hosted deployments. The v2 clients serve as the default entry point.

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

The SDKs automatically read `FIRECRAWL_API_KEY` and `FIRECRAWL_API_URL` from the environment if not provided explicitly. If no API key is provided, the client omits the `Authorization` header to allow keyless free-tier access.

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

Operations in Firecrawl execute in two modes:

| Operation | Mode | Returns |
|-----------|------|---------|
| `scrape()` | Synchronous | Document immediately |
| `crawl()` | Asynchronous (Polling) | Job results after completion |
| `batchScrape()` | Asynchronous (Polling) | Job results after completion |
| `search()` | Synchronous | Search results immediately |

The SDKs provide convenience methods (e.g., `crawl()`, `batchScrape()`) that wrap the initialization and `waitForCompletion` cycle into a single call.

Sources: [apps/js-sdk/firecrawl/src/__tests__/e2e/v2/crawl.test.ts:43-54](), [apps/js-sdk/firecrawl/src/__tests__/unit/v1/batch-scrape-poll.test.ts:46-58]()

### Job Polling and Retries

The polling functions implement a loop checking status endpoints, handling transient HTTP errors (such as `502 Bad Gateway`) via exponential backoff before failing or continuing.

Diagram: Job Polling Execution Flow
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

## Format Selection and Client-side Validation

### Format Options

The SDKs validate formats before sending requests. For example, `json` format requires a `prompt` or `schema`. The JS SDK automatically converts Zod schemas to JSON Schema using `zodSchemaToJsonSchema`.

Furthermore, methods perform strict validation upfront. For instance, `govSearch` verifies that query strings are non-empty before initiating any network request, throwing a descriptive error immediately [apps/js-sdk/firecrawl/src/v2/methods/gov.ts:16-16](), [apps/python-sdk/firecrawl/v2/methods/gov.py:25-26]().

Sources: [apps/js-sdk/firecrawl/src/v2/methods/gov.ts:16-16](), [apps/python-sdk/firecrawl/v2/methods/gov.py:25-26](), [apps/python-sdk/firecrawl/__tests__/unit/v2/methods/test_gov_search.py:97-104]()

---

## Feedback Tokens and Specialized Methods

### Feedback Token Management

For Alexandria and feedback submission features, the Python SDK provides utility modules like `apps/python-sdk/firecrawl/v2/methods/feedback.py` to extract and manage feedback tokens. The helper `collect_feedback_tokens` parses iteration results, removes duplicates, and restricts tokens to the newest 20 entries (`MAX_FEEDBACK_TOKENS = 20`) [apps/python-sdk/firecrawl/v2/methods/feedback.py:10-29]().

### Code Entity Bridge: Feedback & Gov Search Flow

This diagram connects domain operations (such as session feedback collection and government index searches) to their respective code modules and execution functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        FEEDBACK_INPUT[""Alexandria Session Results & Tokens""]
        GOV_QUERY[""Government Index Query & Jurisdiction Filters""]
    end

    subgraph "Code Entity Space (Python SDK)"
        COLLECT_TOKENS[""collect_feedback_tokens (apps/python-sdk/firecrawl/v2/methods/feedback.py)""]
        FB_REQ[""alexandria_feedback (apps/python-sdk/firecrawl/v2/methods/feedback.py)""]
        GOV_PY[""gov_search (apps/python-sdk/firecrawl/v2/methods/gov.py)""]
    end

    subgraph "Code Entity Space (JS SDK)"
        GOV_JS[""govSearch (apps/js-sdk/firecrawl/src/v2/methods/gov.ts)""]
    end

    FEEDBACK_INPUT --> COLLECT_TOKENS
    COLLECT_TOKENS --> FB_REQ
    GOV_QUERY --> GOV_PY
    GOV_QUERY --> GOV_JS
```

Sources: [apps/python-sdk/firecrawl/v2/methods/feedback.py:13-29](), [apps/python-sdk/firecrawl/v2/methods/gov.py:12-23](), [apps/js-sdk/firecrawl/src/v2/methods/gov.ts:11-15]()

---

## Error Handling and Retry Logic

### HTTP Retry Strategy

The `HttpClient` in both SDKs implements exponential backoff for specific transport errors, notably `502 Bad Gateway`.

- **Max Retries**: Defaults to `3`.
- **Backoff Factor**: Defaults to `0.5s`.
- **Sleep Calculation**: `backoffFactor * (2 ** attempt)`.

Errors returned with unsuccessful status codes or failing payload flags (e.g., `success: false`) are normalized through functions like `normalizeAxiosError` and `throwForBadResponse` in TypeScript [apps/js-sdk/firecrawl/src/v2/methods/gov.ts:34-43](), and `handle_response_error` in Python [apps/python-sdk/firecrawl/v2/methods/gov.py:39-43]().

Sources: [apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts:105-118](), [apps/python-sdk/firecrawl/v2/utils/http_client.py:95-107](), [apps/js-sdk/firecrawl/src/v2/methods/gov.ts:34-43]()

---

## Pagination and Result Aggregation

For long-running jobs like crawls or batch scrapes, the SDKs implement automatic pagination. If a response contains a `next` URL, the SDK recursively fetches all pages to return a single aggregated result while pinning requests to the trusted API origin.

Sources: [apps/js-sdk/firecrawl/src/__tests__/unit/v1/batch-scrape-poll.test.ts:46-58](), [apps/js-sdk/firecrawl/src/__tests__/unit/v1/next-url-pinning.test.ts:54-62]()

---

# Page: Additional Language SDKs

# Additional Language SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dot-net-sdk/Firecrawl.Tests/ProteinLookupTests.cs](apps/dot-net-sdk/Firecrawl.Tests/ProteinLookupTests.cs)
- [apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs](apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs)
- [apps/dot-net-sdk/Firecrawl/Models/ResearchModels.cs](apps/dot-net-sdk/Firecrawl/Models/ResearchModels.cs)
- [apps/elixir-sdk/generate.exs](apps/elixir-sdk/generate.exs)
- [apps/elixir-sdk/lib/firecrawl.ex](apps/elixir-sdk/lib/firecrawl.ex)
- [apps/go-sdk/firecrawl.go](apps/go-sdk/firecrawl.go)
- [apps/go-sdk/models.go](apps/go-sdk/models.go)
- [apps/go-sdk/protein_lookup_test.go](apps/go-sdk/protein_lookup_test.go)
- [apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java](apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java)
- [apps/java-sdk/src/main/java/com/firecrawl/models/ResearchModels.java](apps/java-sdk/src/main/java/com/firecrawl/models/ResearchModels.java)
- [apps/java-sdk/src/test/java/com/firecrawl/ProteinLookupMockTest.java](apps/java-sdk/src/test/java/com/firecrawl/ProteinLookupMockTest.java)
- [apps/php-sdk/src/Client/FirecrawlClient.php](apps/php-sdk/src/Client/FirecrawlClient.php)
- [apps/ruby-sdk/lib/firecrawl/client.rb](apps/ruby-sdk/lib/firecrawl/client.rb)
- [apps/rust-sdk/Cargo.lock](apps/rust-sdk/Cargo.lock)
- [examples/scrape_and_analyze_airbnb_data_e2b/package-lock.json](examples/scrape_and_analyze_airbnb_data_e2b/package-lock.json)

</details>



This page documents the auxiliary language SDKs provided for the Firecrawl v2 API. While the JavaScript and Python SDKs are the primary drivers, Firecrawl maintains robust support for Rust, Go, Ruby, Java, PHP, Elixir, and .NET to ensure seamless integration across diverse technology stacks.

## SDK Overview

All additional SDKs target the **Firecrawl v2 API** and generally follow a pattern of providing a central `Client` class or struct that manages authentication, base URLs, and request execution.

| Language | Package Manager | Key Dependency | Primary Client Class |
| :--- | :--- | :--- | :--- |
| **Rust** | Cargo | `reqwest` [apps/rust-sdk/Cargo.lock:1-12]() | `firecrawl::Client` |
| **Go** | Go Modules | `net/http` [apps/go-sdk/firecrawl.go:15-26]() | `firecrawl.Client` [apps/go-sdk/firecrawl.go:34-36]() |
| **Java** | Gradle/Maven | `okhttp3` [apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:8-14]() | `com.firecrawl.client.FirecrawlClient` [apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:37-47]() |
| **Elixir** | Mix | `Req` [apps/elixir-sdk/generate.exs:84-92]() | `Firecrawl` [apps/elixir-sdk/lib/firecrawl.ex:5-40]() |
| **Ruby** | RubyGems | `faraday` | `Firecrawl::Client` |
| **PHP** | Composer | `guzzlehttp` | `Firecrawl\Client\FirecrawlClient` [apps/php-sdk/src/Client/FirecrawlClient.php:42-56]() |
| **.NET** | NuGet | `HttpClient` [apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs:25-36]() | `Firecrawl.FirecrawlClient` [apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs:25-36]() |

Sources: `[apps/rust-sdk/Cargo.lock:1-12]()`, `[apps/go-sdk/firecrawl.go:15-36]()`, `[apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:8-47]()`, `[apps/elixir-sdk/generate.exs:84-92]()`, `[apps/elixir-sdk/lib/firecrawl.ex:5-40]()`, `[apps/php-sdk/src/Client/FirecrawlClient.php:42-56]()`, `[apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs:25-36]()`.

---

## Rust SDK

The Rust SDK provides a type-safe, asynchronous interface built on `tokio` and `reqwest`. It features extensive use of `serde` for robust serialization of complex scraping and crawling options.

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

Sources: `[apps/rust-sdk/Cargo.lock:1-12]()`.

---

## Go SDK

The Go SDK targets Go 1.23+ and provides a clean, idiomatic interface using functional options for client configuration.

### Configuration and Initialization
The client is initialized via `firecrawl.NewClient()`, which reads `FIRECRAWL_API_KEY` from the environment by default [apps/go-sdk/firecrawl.go:46-59](). It uses functional options to allow overrides for timeouts, retries, and custom HTTP clients [apps/go-sdk/firecrawl.go:46-79]().

```go
client, err := firecrawl.NewClient(
    option.WithAPIKey("fc-your-api-key"),
)
```

Sources: `[apps/go-sdk/firecrawl.go:15-79]()`.

---

## PHP SDK & Laravel Integration

The PHP SDK provides a modern interface (PHP 8.1+) with native support for Laravel via a service provider and facade.

### FirecrawlClient
The `FirecrawlClient` is the primary interface, supporting synchronous `scrape` calls and asynchronous crawl or batch scrape workflows [apps/php-sdk/src/Client/FirecrawlClient.php:42-56](). It uses Guzzle for HTTP transport and includes built-in retry logic with exponential backoff [apps/php-sdk/src/Client/FirecrawlClient.php:45-47]().

### Laravel AI Tool Integration
The SDK includes specific tool classes for the `laravel/ai` ecosystem, such as `FirecrawlScrape`, `FirecrawlSearch`, `FirecrawlMap`, and `FirecrawlCrawl`.

Sources: `[apps/php-sdk/src/Client/FirecrawlClient.php:42-56]()`.

---

## Elixir SDK

The Elixir SDK is an auto-generated client based on the Firecrawl v2 OpenAPI spec `[apps/elixir-sdk/lib/firecrawl.ex:5-10]()`. It leverages the `Req` library for HTTP requests and `NimbleOptions` for schema validation [apps/elixir-sdk/generate.exs:84-92]().

### Architecture
The SDK provides both safe functions (returning `{:ok, res} | {:error, err}`) and bang variants (e.g., `get_parse_formats!`) that raise on failure [apps/elixir-sdk/lib/firecrawl.ex:42](), `[apps/elixir-sdk/lib/firecrawl.ex:185-191]()`.

Sources: `[apps/elixir-sdk/generate.exs:84-92]()`, `[apps/elixir-sdk/lib/firecrawl.ex:5-42]`, `[apps/elixir-sdk/lib/firecrawl.ex:185-191]()`.

---

## Java SDK

The Java SDK is built using Java 11 and utilizes `OkHttp` for networking and `Jackson` for JSON processing [apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:8-14]().

### Key Classes
- `FirecrawlClient`: The main entry point for API interactions, supporting builder configuration and environment variable fallbacks [apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:37-75]().

Sources: `[apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:8-75]()`.

---

## .NET SDK

The .NET SDK provides a native async/await client (`FirecrawlClient`) supporting v2 scrape, crawl, interactive browser sessions (`InteractAsync`), and specialized research capabilities like protein lookups (`LookupProteinAsync`).

### Key Interfaces
- `FirecrawlClient`: Configurable via API key, custom base URL, and `HttpClient` injection [apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs:47-65]().
- `ScrapeAsync`: Executes single-URL extractions returning a `Document` model [apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs:74-92]().
- `InteractAsync`: Runs code or prompts inside a scrape-bound browser session [apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs:103-136]().

Sources: `[apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs:25-136]()`, `[apps/dot-net-sdk/Firecrawl/Models/ResearchModels.cs:99-110]()`.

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
        DotNet_Client["Firecrawl.FirecrawlClient"]
        
        Rust_Scrape["Client::scrape()"]
        Go_Scrape["Client.Scrape()"]
        PHP_Scrape["FirecrawlClient->scrape()"]
        Java_Scrape["FirecrawlClient.scrape()"]
        DotNet_Scrape["FirecrawlClient.ScrapeAsync()"]
    end

    Scrape ||--o{ Rust_Scrape : "Rust"
    Scrape ||--o{ Go_Scrape : "Go"
    Scrape ||--o{ PHP_Scrape : "PHP"
    Scrape ||--o{ Java_Scrape : "Java"
    Scrape ||--o{ DotNet_Scrape : "DotNet"
    
    Rust_Client ||--o{ Rust_Scrape : "Contains"
    PHP_Client ||--o{ PHP_Scrape : "Contains"
    Java_Client ||--o{ Java_Scrape : "Contains"
    DotNet_Client ||--o{ DotNet_Scrape : "Contains"
```
Sources: `[apps/rust-sdk/Cargo.lock:1-12]()`, `[apps/php-sdk/src/Client/FirecrawlClient.php:111-122]()`, `[apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:87-118]()`, `[apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs:74-92]()`.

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
        ReqDotNet["FirecrawlHttpClient"]
    end

    ScrapeOp ||--o{ ReqRust : "Rust"
    ScrapeOp ||--o{ ReqGo : "Go"
    ScrapeOp ||--o{ ReqPHP : "PHP"
    ScrapeOp ||--o{ ReqJava : "Java"
    ScrapeOp ||--o{ ReqElixir : "Elixir"
    ScrapeOp ||--o{ ReqDotNet : "DotNet"
```
Sources: `[apps/rust-sdk/Cargo.lock:1-12]()`, `[apps/php-sdk/src/Client/FirecrawlClient.php:40-94]()`, `[apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:8-14]()`, `[apps/elixir-sdk/lib/firecrawl.ex:76-82]()`, `[apps/dot-net-sdk/Firecrawl/FirecrawlClient.cs:36-65]`.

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

Sources: `[apps/rust-sdk/Cargo.lock:1-12]()`, `[apps/php-sdk/src/Client/FirecrawlClient.php:42-56]()`, `[apps/java-sdk/src/main/java/com/firecrawl/client/FirecrawlClient.java:37-47]()`.

---

# Page: Web Scraping Engine

# Web Scraping Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/lib/error-serde.ts](apps/api/src/lib/error-serde.ts)
- [apps/api/src/lib/error.ts](apps/api/src/lib/error.ts)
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
Scraping failures are managed through structured error classes inheriting from `TransportableError` [apps/api/src/lib/error.ts:78-102]() and `scrapeURL` specific errors [apps/api/src/scraper/scrapeURL/error.ts:1-185](). The engine uses `ScrapeRetryTracker` and feature flag manipulation (`AddFeatureError`, `RemoveFeatureError`) to dynamically adjust capabilities during retries.

For details, see [Error Handling and Feature Flags](#6.6).

Sources: [apps/api/src/scraper/scrapeURL/error.ts:1-185](), [apps/api/src/lib/error.ts:78-102]()

---

# Page: scrapeURL Orchestrator

# scrapeURL Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/scrape-paywall.test.ts](apps/api/src/__tests__/snips/v2/scrape-paywall.test.ts)
- [apps/api/src/controllers/v1/scrape.ts](apps/api/src/controllers/v1/scrape.ts)
- [apps/api/src/controllers/v1/types.ts](apps/api/src/controllers/v1/types.ts)
- [apps/api/src/controllers/v2/scrape.ts](apps/api/src/controllers/v2/scrape.ts)
- [apps/api/src/controllers/v2/types.ts](apps/api/src/controllers/v2/types.ts)
- [apps/api/src/lib/error-serde.ts](apps/api/src/lib/error-serde.ts)
- [apps/api/src/lib/error.ts](apps/api/src/lib/error.ts)
- [apps/api/src/lib/permissions.test.ts](apps/api/src/lib/permissions.test.ts)
- [apps/api/src/lib/safe-mode.test.ts](apps/api/src/lib/safe-mode.test.ts)
- [apps/api/src/lib/safe-mode.ts](apps/api/src/lib/safe-mode.ts)
- [apps/api/src/main/runWebScraper.ts](apps/api/src/main/runWebScraper.ts)
- [apps/api/src/scraper/scrapeURL/error.ts](apps/api/src/scraper/scrapeURL/error.ts)
- [apps/api/src/scraper/scrapeURL/index.ts](apps/api/src/scraper/scrapeURL/index.ts)

</details>



The `scrapeURL` function located at `[apps/api/src/scraper/scrapeURL/index.ts:1-207]()` serves as the central orchestration engine for single-URL scraping operations across Firecrawl. It manages execution contexts (`Meta`), dynamic engine resolution, feature flag adaptations, waterfall execution loops, and robust error recovery mechanisms. It is invoked directly by background workers via `runWebScraper` at `[apps/api/src/main/runWebScraper.ts:47-175]()`.

---

## Core Orchestration and Data Flow

The scraping process bridges high-level job execution with low-level engine calls. When a scraping job is picked up by the worker tier, `startWebScraperPipeline` [apps/api/src/main/runWebScraper.ts:10-45]() initializes tracking parameters and delegates execution to `runWebScraper` [apps/api/src/main/runWebScraper.ts:47-175](), which handles retry attempts for crawls and invokes `scrapeURL` [apps/api/src/scraper/scrapeURL/index.ts:1-207]().

```mermaid
graph TB
    subgraph "Worker Layer"
        A["startWebScraperPipeline()"] --> B["runWebScraper()"]
    end
    subgraph "Orchestration Layer"
        B --> C["scrapeURL()"]
        C --> D["buildMetaObject()"]
        C --> E["buildFallbackList()"]
    end
    subgraph "Execution Layer"
        C --> F["scrapeURLLoop()"]
        F --> G["scrapeURLWithEngine()"]
        G --> H["executeTransformers()"]
    end
```
*Sources: [apps/api/src/main/runWebScraper.ts:10-175](), [apps/api/src/scraper/scrapeURL/index.ts:1-207]()*

---

## The Meta Object Context

The execution context of a scrape is encapsulated in the `Meta` object defined at `[apps/api/src/scraper/scrapeURL/index.ts:174-207]()`. It maintains immutable request settings, active feature flags, abort controllers, logger instances, and prefetch buffers.

### Meta Type Definition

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

*Sources: [apps/api/src/scraper/scrapeURL/index.ts:174-207]()*

---

## Engine Selection and Fallback Chain

Engines are evaluated and ordered using `buildFallbackList()` from `[apps/api/src/scraper/scrapeURL/engines/index.ts:21-28]()`. The orchestrator determines the initial engine and establishes a cascading fallback sequence depending on requested formats, target protocols, and team entitlements.

| Engine Category | Identifier | Purpose & Role |
|-----------------|------------|----------------|
| Exchange | `exchange` | Enterprise third-party data routing and billing integration [apps/api/src/scraper/scrapeURL/index.ts:118-120]() |
| Index | `index` | Cache-first retrieval engine querying the index service [apps/api/src/scraper/scrapeURL/index.ts:79-80]() |
| Fire Engine | `fire-engine;chrome-cdp` | Primary browser-based engine via Chrome DevTools Protocol |
| Playwright | `playwright` | Local browser fallback engine |
| Fetch | `fetch` | Lightweight HTTP client for static content |
| Specialized | `pdf`, `document`, `image` | Dedicated parsing and OCR engines |

*Sources: [apps/api/src/scraper/scrapeURL/index.ts:20-28](), [apps/api/src/controllers/v2/types.ts:1-30]()*

---

## Feature Flags and Dynamic Adjustment

Feature flags determine which engines and pipeline transformations are enabled. During execution, engines can raise structural errors that prompt the orchestrator to dynamically add or remove feature flags mid-flight.

### Feature Flag Management

- **Discovery:** Handled via `AddFeatureError` [apps/api/src/scraper/scrapeURL/error.ts:76-94]() and `RemoveFeatureError` [apps/api/src/scraper/scrapeURL/error.ts:96-106]() when capabilities are found or rejected.
- **Propagation:** Modifies `meta.featureFlags` in place before re-invoking the retry tracker loop [apps/api/src/scraper/scrapeURL/index.ts:68]().

*Sources: [apps/api/src/scraper/scrapeURL/error.ts:76-106](), [apps/api/src/scraper/scrapeURL/index.ts:68-73]()*

---

## Retry Logic and Error Recovery

The orchestrator integrates with `ScrapeRetryTracker` [apps/api/src/scraper/scrapeURL/retryTracker.ts]() to coordinate multi-attempt failures and exceptions such as `NoEnginesLeftError` [apps/api/src/scraper/scrapeURL/error.ts:46-74](), `SSLError` [apps/api/src/scraper/scrapeURL/error.ts:108-140](), and `SiteError` [apps/api/src/scraper/scrapeURL/error.ts:170-175]().

```mermaid
graph TB
    subgraph "Execution Loop"
        I["scrapeURLLoop()"] --> J{Error Thrown?}
    end
    subgraph "Error Handling Space"
        J -->|AddFeatureError| K["meta.featureFlags.add()"]
        J -->|RemoveFeatureError| L["meta.featureFlags.delete()"]
        J -->|PDFAntibotError| M["Remove 'pdf' flag"]
        J -->|NoEnginesLeftError| N["NoEnginesLeftError"]
    end
    subgraph "Tracking Space"
        K --> O["ScrapeRetryTracker.record()"]
        L --> O
        M --> O
        O --> I
    end
```
*Sources: [apps/api/src/scraper/scrapeURL/index.ts:1-207](), [apps/api/src/scraper/scrapeURL/error.ts:46-140](), [apps/api/src/scraper/scrapeURL/retryTracker.ts]()*

Serialized error transmission across worker boundaries is managed through `serializeTransportableError` and `deserializeTransportableError` in `[apps/api/src/lib/error-serde.ts:132-171]()`, mapping `ErrorCodes` to their corresponding runtime error classes.

*Sources: [apps/api/src/lib/error-serde.ts:132-171](), [apps/api/src/lib/error.ts:78-102]()*

---

# Page: Scraping Engines

# Scraping Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/stealth-routing-fire-engine.test.ts](apps/api/src/__tests__/snips/v2/stealth-routing-fire-engine.test.ts)
- [apps/api/src/__tests__/snips/v2/stealth-routing.test.ts](apps/api/src/__tests__/snips/v2/stealth-routing.test.ts)
- [apps/api/src/controllers/v2/parse.ts](apps/api/src/controllers/v2/parse.ts)
- [apps/api/src/lib/reserved-capacity.ts](apps/api/src/lib/reserved-capacity.ts)
- [apps/api/src/scraper/scrapeURL/engines/index.ts](apps/api/src/scraper/scrapeURL/engines/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/index/index.ts](apps/api/src/scraper/scrapeURL/engines/index/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFBackgroundRefresh.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFBackgroundRefresh.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/truncatedHandoff.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/truncatedHandoff.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/truncatedHandoff.ts](apps/api/src/scraper/scrapeURL/engines/pdf/truncatedHandoff.ts)
- [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.test.ts](apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts](apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts)
- [apps/api/src/services/index.ts](apps/api/src/services/index.ts)
- [apps/api/src/services/indexing/index-worker.ts](apps/api/src/services/indexing/index-worker.ts)

</details>



## Purpose and Scope

Scraping engines are the backend execution modules responsible for fetching content, managing anti-bot protocols, and executing format-specific transformations across Firecrawl. The orchestrator (`scrapeURL`) evaluates request options, feature flags, and target URLs to select and fall back between these engines.

This page provides full technical documentation for each engine type (`exchange`, `fire-engine`, `playwright`, `fetch`, `index`, `pdf`, `document`, `image`, `x-twitter`, and exchange-routed integrations), detailing their capabilities, code entities, data flows, and safety guardrails.

**Sources:** [apps/api/src/scraper/scrapeURL/engines/index.ts:1-211]()

---

## Engine Architecture and Code Entity Mapping

The following diagram maps high-level scraping engine concepts to their concrete code entities and defining file paths.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Orchestrator["Scrape Orchestrator"]
        FireEngineSys["Fire Engine Service"]
        PlaywrightSys["Playwright Microservice"]
        FetchSys["Undici HTTP Fetcher"]
        SpecialtySys["Binary and Specialty Handlers"]
        IndexSys["Index & Cache Engine"]
    end

    subgraph "CodeEntitySpace"
        OrchCode["scrapeURL() in apps/api/src/scraper/scrapeURL/index.ts"]
        FECode["scrapeURLWithFireEngineChromeCDP() / scrapeURLWithFireEngineTLSClient()"]
        PWCode["scrapeURLWithPlaywright() in apps/api/src/scraper/scrapeURL/engines/playwright/index.ts"]
        FetchCode["scrapeURLWithFetch() in apps/api/src/scraper/scrapeURL/engines/fetch/index.ts"]
        SpecialtyCode["specialtyScrapeCheck() & feResToFilePrefetch() in apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts"]
        IndexCode["sendDocumentToIndex() in apps/api/src/scraper/scrapeURL/engines/index/index.ts"]
    end

    Orchestrator --> OrchCode
    FireEngineSys --> FECode
    PlaywrightSys --> PWCode
    FetchSys --> FetchCode
    SpecialtySys --> SpecialtyCode
    IndexSys --> IndexCode
```

**Sources:** [apps/api/src/scraper/scrapeURL/engines/index.ts:1-211](), [apps/api/src/scraper/scrapeURL/engines/index/index.ts:56-100](), [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts:17-81]()

---

## Engine Types and Availability Matrix

Firecrawl defines a strict union type of engines (`Engine`) that are conditionally initialized based on environment variables and service configuration [apps/api/src/scraper/scrapeURL/engines/index.ts:52-99]():

| Engine Identifier | Enabled Condition | Primary Implementation / Handler | Capabilities & Protocol Support |
|---|---|---|---|
| `exchange` | Always available / gated by request access | `scrapeURLWithExchange` [apps/api/src/scraper/scrapeURL/engines/index.ts:10,196]() | Third-party ledger data routing and exchange metadata. |
| `fire-engine;chrome-cdp` | `FIRE_ENGINE_BETA_URL` configured | `scrapeURLWithFireEngineChromeCDP` [apps/api/src/scraper/scrapeURL/engines/index.ts:6-9,199]() | Full Chrome CDP browser automation, JavaScript execution, actions. |
| `fire-engine;chrome-cdp;stealth` | `FIRE_ENGINE_BETA_URL` configured | `scrapeURLWithFireEngineChromeCDP` [apps/api/src/scraper/scrapeURL/engines/index.ts:84]() | CDP automation routed through stealth proxies with anti-bot bypass. |
| `fire-engine;tlsclient` | `FIRE_ENGINE_BETA_URL` configured | `scrapeURLWithFireEngineTLSClient` [apps/api/src/scraper/scrapeURL/engines/index.ts:8-9,203]() | High-speed TLS fingerprint impersonation without full browser overhead. |
| `playwright` | `PLAYWRIGHT_MICROSERVICE_URL` set | `scrapeURLWithPlaywright` [apps/api/src/scraper/scrapeURL/engines/index.ts:15-17,205]() | Remote Playwright microservice delegation with concurrency control. |
| `fetch` | Always available | `scrapeURLWithFetch` [apps/api/src/scraper/scrapeURL/engines/index.ts:13,206]() | Lightweight HTTP requests via `undici` with secure dispatcher checks. |
| `pdf` | Always available | `scrapePDF` [apps/api/src/scraper/scrapeURL/engines/index.ts:11,207]() | PDF extraction, metadata parsing, truncated handoff recovery. |
| `document` | Always available | `scrapeDocument` [apps/api/src/scraper/scrapeURL/engines/index.ts:4,208]() | Office document parsing (DOCX, XLSX, PPTX, OLE files). |
| `image` | `config.FIRE_PDF_BASE_URL` set | `scrapeImage` [apps/api/src/scraper/scrapeURL/engines/index.ts:12,209]() | Raster image OCR processing via FirePDF. |
| `index` / `index;documents` | `useIndex` enabled | `scrapeURLWithIndex` [apps/api/src/scraper/scrapeURL/engines/index.ts:18,197-198]() | Cached document retrieval from GCS and database index lookup. |
| `wikipedia` | `WIKIPEDIA_ENTERPRISE_USERNAME` set | `scrapeURLWithWikipedia` [apps/api/src/scraper/scrapeURL/engines/index.ts:20-23,210]() | Direct Wikipedia Enterprise API integration. |

**Sources:** [apps/api/src/scraper/scrapeURL/engines/index.ts:52-111]()

---

## Detailed Engine Subsystems

### 1. Fire Engine Integration
Fire Engine handles complex web applications requiring high-fidelity browser automation or anti-bot fingerprint evasion.
- **Execution & Polling**: Submits scrape payloads via HTTP POST. If responses return `processing: true` with a `jobId`, the runner polls status endpoints at fixed intervals [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:87-192]().
- **Large-File Handoffs**: When captured binaries exceed inline transmission thresholds, Fire Engine uploads bytes to Google Cloud Storage (`GCS`) and returns a signed URI and SHA-256 hash. The scraper materializes local copies via `downloadFireEngineGcsFile` [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts:47-68]().

**Sources:** [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:1-200](), [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts:47-68]()

### 2. Playwright Engine
The Playwright engine delegates browser operations to an external microservice (`apps/playwright-service-ts`) [apps/api/src/scraper/scrapeURL/engines/playwright/index.ts:1-67]().
- **Concurrency & SSRF Guards**: Enforces strict page concurrency limits using internal semaphores and validates target URLs against private/internal IP literals before launch [apps/playwright-service-ts/api.ts:26-86]().
- **Proxy Tunneling**: Integrates with `proxy-chain` to tunnel requests through designated proxy pools securely [apps/playwright-service-ts/api.ts:99-115]().

**Sources:** [apps/api/src/scraper/scrapeURL/engines/playwright/index.ts:1-67](), [apps/playwright-service-ts/api.ts:1-160]()

### 3. Fetch Engine
The fetch engine (`scrapeURLWithFetch`) provides lightweight, non-browser HTTP scraping [apps/api/src/scraper/scrapeURL/engines/fetch/index.ts:1-233]().
- **Secure Dispatcher**: Utilizes `undici` configured with `getSecureDispatcher` to reject private IP literal targets and prevent SSRF attacks [apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts:28-137]().
- **Charset Normalization**: Inspects response headers and HTML meta tags to decode buffer payloads across various encodings [apps/api/src/scraper/scrapeURL/engines/fetch/index.ts:13-84]().

**Sources:** [apps/api/src/scraper/scrapeURL/engines/fetch/index.ts:1-233](), [apps/api/src/scraper/scrapeURL/engines/utils/safeFetch.ts:1-145]()

### 4. Index and Index Documents Engines
The index engines (`index`, `index;documents`) query cached scrape artifacts directly from Google Cloud Storage and PostgreSQL tables, bypassing live network calls for previously indexed URLs [apps/api/src/scraper/scrapeURL/engines/index/index.ts:56-100]().
- **Caching Criteria**: `sendDocumentToIndex` evaluates whether a scrape result is eligible for caching, verifying that Zero Data Retention (`ZDR`) is disabled, no custom request context or actions were used, and the document is not a truncated PDF [apps/api/src/scraper/scrapeURL/engines/index/index.ts:72-97]().

**Sources:** [apps/api/src/scraper/scrapeURL/engines/index/index.ts:56-150](), [apps/api/src/services/index.ts:33-97]()

### 5. PDF, Document, and Image Engines
Specialty engines process binary file downloads captured during browser execution:
- **Magic Byte Sniffing**: `matchHandoffSignature` inspects leading buffer bytes (`%PDF-`, ZIP/OOXML `PK\x03\x04`, OLE2/CFB headers) to correctly classify files mislabeled by remote web servers (e.g., serving a `.docx` file as `image/png` or `application/octet-stream`) [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts:138-190]().
- **Truncated PDF Recovery**: `completeTruncatedHandoff` detects whether a downloaded PDF file ends abruptly before its `%%EOF` marker, triggering a controlled direct re-download when permitted by network policies and rollout percentages [apps/api/src/scraper/scrapeURL/engines/pdf/truncatedHandoff.ts:35-188]().

```mermaid
graph TD
    subgraph "SpecialtyDataFlow"
        BrowserHandoff["Browser File Handoff"]
        SniffBytes["matchHandoffSignature() in specialtyHandler.ts"]
        CheckKind{{"File Signature Type"}}
        PDFHandler["pdf Engine / completeTruncatedHandoff()"]
        DocHandler["document Engine (OOXML / OLE)"]
        ImageHandler["image Engine / OCR Gate"]
    end

    BrowserHandoff --> SniffBytes
    SniffBytes --> CheckKind
    CheckKind -- "%PDF-" --> PDFHandler
    CheckKind -- "PK\x03\x04 or OLE2" --> DocHandler
    CheckKind -- "Raster Image" --> ImageHandler
```

**Sources:** [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts:1-192](), [apps/api/src/scraper/scrapeURL/engines/pdf/truncatedHandoff.ts:35-188]()

### 6. X (Twitter) Engine & Exchange Integrations
- **X (Twitter)**: The `x-twitter` engine processes Twitter profiles and posts via the xAI Grok SDK combined with xSearch data retrieval [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:1-252]().
- **Exchange Routing**: The `exchange` engine routes requests dynamically to third-party data providers while preserving credit billing, ZDR restrictions, and access audit ledgers [apps/api/src/scraper/scrapeURL/engines/index.ts:46-50]().

**Sources:** [apps/api/src/scraper/scrapeURL/engines/x-twitter/index.ts:1-252](), [apps/api/src/scraper/scrapeURL/engines/index.ts:46-50]()

---

# Page: Fire Engine Integration

# Fire Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/scraper/scrapeURL/engines/fire-engine/__tests__/siteProtection.test.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/__tests__/siteProtection.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.test.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts)

</details>



## Purpose and Scope

This page documents the technical integration between Firecrawl's scraping engine and **Fire Engine**, an external browser automation service responsible for handling JavaScript-heavy websites, anti-bot protection mechanisms, and complex multi-step browser interactions. Fire Engine exposes specialized engines—primarily Chrome CDP and TLS Client—optimized for distinct performance, stealth, and feature-support profiles.

Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:1-131](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-116]()

---

## Fire Engine Architecture & Request Flow

Fire Engine operates as a dedicated microservice outside the main API process, maintaining its own browser execution pool, proxy management, and job lifecycle queues. Scrapes are submitted via HTTP POST and tracked through an asynchronous polling mechanism managed by `performFireEngineScrape()` [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:73-193]().

### System Architecture and Code Entities

The diagram below maps system components to their concrete implementation classes and modules, bridging natural language concepts to code symbols.

```mermaid
graph TB
    subgraph "API Space"
        ScrapeURL["scrapeURL() apps/api/src/scraper/scrapeURL/index.ts"]
        Fallback["buildFallbackList() apps/api/src/scraper/scrapeURL/engines/index.ts"]
    end

    subgraph "Engine Layer"
        Perform["performFireEngineScrape() apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts"]
        ABTest["abTestFireEngine() apps/services/ab-test.ts"]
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
    Fallback --> Perform
    Perform --> ABTest
    Perform --> ScrapeReq
    Perform --> CheckStat
    Perform --> DelJob
    ScrapeReq --> FE
    CheckStat --> FE
    CheckStat --> GCS
    DelJob --> FE
```
Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-193](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:1-131](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:151-175]()

---

## Engine Types and Parameter Configurations

Fire Engine supports distinct execution modes defined in request schemas [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:111-131]():

| Engine Identifier | Target Protocol / Mode | Key Parameters |
|-------------------|------------------------|----------------|
| `chrome-cdp` | Chrome DevTools Protocol | `skipTlsVerification`, `pdfMaxSize`, `actions`, `blockMedia`, `forceNonRender`, `mobile`, `disableSmartWaitCache`, `profile` [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:111-124]() |
| `tlsclient` | TLS Fingerprint Client | `skipTlsVerification`, `atsv`, `disableJsDom` [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:126-131]() |

Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:111-131]()

---

## Safe Mode and US-Only Routing

Firecrawl supports behavior overrides via Safe Mode profiles (`safeModeParams()`) and US-only routing restrictions (`requestOverrides()`) [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:77-109]() [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.test.ts:1-89]().

- **Safe Mode Overrides**: Maps resolved security options (`disableSiteHandling`, `exposeWebdriver`, `useHeadlessUserAgent`, `disablePlatformSelection`, `disableCountrySelection`, `disableAutomaticReferrer`) directly into `behaviorOverrides` [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:77-91]().
- **US-Only Routing**: For teams flagged as US-only (`isUsOnly()`), geolocation is pinned to country `"us"` and `disableCountrySelection` is forced to `true` [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:97-109]().

Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts:77-109](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.test.ts:1-89]()

---

## Request Lifecycle and Polling Mechanism

The core execution wrapper `performFireEngineScrape()` handles job submission, iterative polling via `fireEngineCheckStatus()`, error limit bounds (max 3 errors), automatic cleanup via `fireEngineDelete()`, and out-of-band GCS document retrieval [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:73-193](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:151-175]().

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
Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:73-193](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:151-175]()

---

## Site Protection and Error Handling

When Fire Engine encounters blocking mechanisms or transport failures, `fireEngineCheckStatus()` analyzes the failure response and translates it into typed domain errors [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:194-250](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/__tests__/siteProtection.test.ts:40-149]().

| Failure Condition | Evaluated Check / Logic | Thrown Error Class |
|-------------------|-------------------------|--------------------|
| Site Protection (Safe Mode disabled) | `failureReason === "site_protection"` with `disableSiteHandling` | `SiteRestrictionError` [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:197-201]() |
| Non-Retryable Site Block | `isNoRetrySiteBlock()` | `SiteBlockNoRetryError` [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:202-210]() |
| Stealth Retry Signal | `retryWithStealth` and proxy auto configuration | `AddFeatureError(["stealthProxy"])` [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:211-221]() |
| Chrome SSL Error | `Chrome error: ERR_SSL_...` | `SSLError` [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:223-233]() |
| Chrome Site Error | Other `Chrome error:` strings | `SiteError` [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:223-236]() |

Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:194-250](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/__tests__/siteProtection.test.ts:40-149]()

---

# Page: Transformer Pipeline

# Transformer Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-api-core.yml](.github/workflows/test-api-core.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/api/native/src/html.rs](apps/api/native/src/html.rs)
- [apps/api/src/config.ts](apps/api/src/config.ts)
- [apps/api/src/lib/anthropic-federation.ts](apps/api/src/lib/anthropic-federation.ts)
- [apps/api/src/lib/crawl-redis.test.ts](apps/api/src/lib/crawl-redis.test.ts)
- [apps/api/src/lib/deterministicJson/config.ts](apps/api/src/lib/deterministicJson/config.ts)
- [apps/api/src/lib/deterministicJson/extract.ts](apps/api/src/lib/deterministicJson/extract.ts)
- [apps/api/src/lib/generic-ai.ts](apps/api/src/lib/generic-ai.ts)
- [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts](apps/api/src/scraper/WebScraper/__tests__/utils.test.ts)
- [apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts](apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts)
- [apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts](apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/deterministicJson.ts](apps/api/src/scraper/scrapeURL/transformers/deterministicJson.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts)
- [apps/api/src/search/tool-intent.ts](apps/api/src/search/tool-intent.ts)
- [apps/api/vitest.core.config.ts](apps/api/vitest.core.config.ts)
- [apps/api/vitest.core.setup.ts](apps/api/vitest.core.setup.ts)

</details>



The Transformer Pipeline is a sequential execution engine that processes raw HTML and metadata scraped by engines into structured formats (Markdown, JSON extracts, Links, etc.). It executes a series of specialized transformers that enhance, enrich, and filter the document based on the requested `formats` in the API request.

## Pipeline Architecture and Execution Order

The pipeline is orchestrated by the transformer flow in `apps/api/src/scraper/scrapeURL/transformers/index.ts`. It follows a strict sequential order to ensure data dependencies (e.g., Markdown requires cleaned HTML) are satisfied.

```mermaid
graph TB
    EngineResult["EngineScrapeResult"] --> Document["Document Object"]
    Document --> T1["deriveMetadataFromRawHTML"]
    T1 --> T2["deriveHTMLFromRawHTML"]
    T2 --> T3["deriveMarkdownFromHTML"]
    T3 --> T4["extractLinks"]
    T4 --> T5["extractImages"]
    T5 --> T6["performLLMExtract"]
    T6 --> T7["performDeterministicJson"]
    T7 --> T8["performSummary"]
    T8 --> T9["performRedactPII"]
    T9 --> T10["brandingTransformer"]
    T10 --> T11["fetchAudio / fetchVideo"]
    T11 --> T12["removeBase64Images"]
    T12 --> T13["deriveDiff"]
    T13 --> T14["sendDocumentToIndex"]
    T14 --> FinalDoc["Final Document Response"]
```
Sources: [apps/api/src/scraper/scrapeURL/transformers/index.ts:35-38]()

## HTML Cleanup and Metadata/Link Extraction

The pipeline leverages native Rust bindings via NAPI (`apps/api/native/src/html.rs`) for high-performance DOM parsing, metadata collection, and link extraction before passing the content to downstream transformers.

```mermaid
graph TB
    RawHTML["Raw HTML String"] --> Parse["kuchikiki parse_html"]
    Parse --> Dom["NodeRef DOM Tree"]
    Dom --> Meta["extract_metadata_from_document"]
    Dom --> Links["extract_links_from_document"]
    Dom --> Base["base_href_of_document"]
    Meta --> MetaMap["HashMap<String, Value>"]
    Links --> LinkVec["Vec<String> (Hrefs)"]
```
Sources: [apps/api/native/src/html.rs:5-114](), [apps/api/native/src/html.rs:154-221]()

1. **`deriveMetadataFromRawHTML`**: Uses `extractMetadata` to pull OpenGraph, Twitter, and standard meta tags from the `rawHtml`, populating `document.metadata` [apps/api/src/scraper/scrapeURL/transformers/index.ts:40-55]().
2. **`deriveHTMLFromRawHTML`**: Cleans the HTML using `htmlTransform`, applying `includeTags`, `excludeTags`, and `onlyMainContent` filters [apps/api/src/scraper/scrapeURL/transformers/index.ts:57-76]().
3. **Link Extraction**: Parses anchor elements to retrieve normalized target links [apps/api/native/src/html.rs:69-93]().

Sources: [apps/api/src/scraper/scrapeURL/transformers/index.ts:40-76](), [apps/api/native/src/html.rs:69-93]()

## HTML-to-Markdown Conversion

The `deriveMarkdownFromHTML` transformer converts cleaned HTML into Markdown. Depending on build configuration, it uses either Go-based or Rust-based native shared libraries for speed and fidelity.

* **Markdown Parser Integration**: Converts node trees via `parseMarkdown` [apps/api/src/lib/html-to-markdown.ts:52-59]().
* **Fallback Strategy**: If `onlyMainContent` extraction results in empty or severely truncated markdown, the pipeline automatically retries with full document content extraction [apps/api/src/scraper/scrapeURL/transformers/index.ts:168-194]().

Sources: [apps/api/src/scraper/scrapeURL/transformers/index.ts:168-194](), [apps/api/src/lib/html-to-markdown.ts:52-59]()

## LLM Extraction and Deterministic JSON

When JSON extraction formats are requested, the pipeline executes LLM-powered extraction transformers.

* **Smart Model Selection**: Automatically detects recursive schemas (containing `$ref` or `$defs`) and upgrades the model to handle complex reasoning structures, otherwise defaulting to efficient models [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:36-72]().
* **Token Management**: Pre-trims content using `trimToTokenLimit` to fit within model context windows without blocking the event loop [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:207-221]().
* **Schema Normalization**: Processes schemas via `normalizeSchema` to enforce provider compatibility, such as setting `additionalProperties: false` on objects [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:112-160]().
* **Deterministic JSON**: Ensures structural consistency across extractions via deterministic post-processing [apps/api/src/scraper/scrapeURL/transformers/deterministicJson.ts]().

Sources: [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:36-72](), [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:112-160](), [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:207-221](), [apps/api/src/scraper/scrapeURL/transformers/deterministicJson.ts]()

## Specialized Transformers and Branding

### PII Redaction
The `performRedactPII` transformer identifies and masks Sensitive Personal Information (PII) within extracted Markdown [apps/api/src/scraper/scrapeURL/transformers/index.ts:25]() when `meta.options.redactPII` is enabled.

### Branding Extraction
The `brandingTransformer` processes brand assets captured during the scrape [apps/api/src/lib/branding/transformer.ts:29-33](). It uses `processRawBranding` to extract logos, colors, fonts, and icons [apps/api/src/lib/branding/transformer.ts:34]().
* **Heuristic Selection**: Selects logos using `selectLogoWithConfidence` based on brand names and image attributes [apps/api/src/lib/branding/transformer.ts:71-73]().
* **LLM Enhancement**: Refines button classifications and logo selections using `enhanceBrandingWithLLM` [apps/api/src/lib/branding/llm.ts:106-148]().

Sources: [apps/api/src/scraper/scrapeURL/transformers/index.ts:25](), [apps/api/src/lib/branding/transformer.ts:29-73](), [apps/api/src/lib/branding/llm.ts:106-148]()

## Persistence, Caching, and Change Tracking

### Indexing Service
The `sendDocumentToIndex` transformer persists final documents to the Index Service to enable fast retrieval and caching on repeated requests [apps/api/src/scraper/scrapeURL/transformers/index.ts:28]().

### Change Tracking (Diff)
The `deriveDiff` transformer compares current Markdown against previously indexed versions to calculate content deltas (`changeTracking`) [apps/api/src/scraper/scrapeURL/transformers/index.ts:20]().

Sources: [apps/api/src/scraper/scrapeURL/transformers/index.ts:20](), [apps/api/src/scraper/scrapeURL/transformers/index.ts:28]()

---

# Page: PDF and Document Processing

# PDF and Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-local.yml](.github/workflows/publish-local.yml)
- [.github/workflows/test-local.yml](.github/workflows/test-local.yml)
- [apps/api/native/src/document.rs](apps/api/native/src/document.rs)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFRetry.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFRetry.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/truncatedHandoff.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/truncatedHandoff.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/retry.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/retry.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/submit.ts](apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/submit.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts](apps/api/src/scraper/scrapeURL/engines/pdf/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/truncatedHandoff.ts](apps/api/src/scraper/scrapeURL/engines/pdf/truncatedHandoff.ts)
- [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.test.ts](apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.test.ts)
- [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts](apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts)
- [apps/local/.gitignore](apps/local/.gitignore)
- [apps/local/Cargo.lock](apps/local/Cargo.lock)
- [apps/local/Cargo.toml](apps/local/Cargo.toml)
- [apps/local/build.rs](apps/local/build.rs)
- [apps/local/rustfmt.toml](apps/local/rustfmt.toml)
- [apps/local/scripts/vendor-native.sh](apps/local/scripts/vendor-native.sh)

</details>



## Purpose and Scope

This document details Firecrawl's PDF and document processing pipeline, which handles the extraction of text, metadata, and layout elements from unstructured document formats (PDFs, DOCX, etc.) and converts them into structured markdown and HTML. The system employs a multi-tiered fallback architecture: native Rust processing (`processPdf`) for fast text extraction, Fire-PDF (synchronous and asynchronous job submission with robust retry and truncated handoff recovery) for OCR on complex or scanned documents, and document converters (`convertDocumentToMarkdown`) for office formats.

For high-level routing context, see [scrapeURL Orchestrator](6.1) and [Scraping Engines](6.2).

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts:121-166](), [apps/api/native/src/document.rs:53-66]()

---

## PDF Detection and Routing

### URL-Based Detection, Feature Flags, and Specialty Sniffing

The scraping orchestrator examines URL paths and content types to inject feature flags. When a `.pdf` extension or explicit flag is identified, the engine selects `scrapePDF`. Furthermore, specialty file signature sniffing (`matchHandoffSignature`) examines magic bytes to detect mislabeled documents (e.g., PDFs served as `image/jp2` or `application/octet-stream`) and handles them via `specialtyScrapeCheck`.

```mermaid
graph TD
    Start[""Specialty Handoff Check""] --> ReadBytes[""sniffImageHandoff() / matchHandoffSignature()""]
    ReadBytes --> Match{"Signature Matches?"}
    Match -->|"%PDF-"| PdfEngine[""Route to scrapePDF()""]
    Match -->|"PK\x03\x04 (ZIP/OOXML)"| DocEngine[""Route to document engine""]
    Match -->|"OLE2/CFB (.doc/.xls)"| DocEngine
    Match -->|None| Unsupported[""UnsupportedFileError""]

    subgraph "Code Entities"
        ReadBytes --> SpecialtyFn[""specialtyScrapeCheck() in specialtyHandler.ts""]
        Match --> SigFn[""matchHandoffSignature() in specialtyHandler.ts""]
    end
```

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts:121-148](), [apps/api/src/scraper/scrapeURL/engines/utils/specialtyHandler.ts:147-192]()

### Proxy Failure Safeguards

Direct downloads in file engines are guarded against proxy tunneling failures. If undici proxy tunneling fails with a non-200 CONNECT response, `fetchPdfFileGuardingProxyFailure` maps the error into a `PDFFetchProxyError`, letting the retry loop fall back to browser-based fetch paths.

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts:88-119]()

---

## PDF Processing Pipeline and Modes

The PDF engine supports multiple modes configured through parser options: `fast`, `auto`, and `ocr`.

```mermaid
graph TD
    Start[""scrapePDF(meta)""] --> CheckMode{"options.parsers mode"}
    CheckMode -->|fast| RustOnly[""processPdf() (Rust Native)""]
    CheckMode -->|auto| RustTry[""processPdf() (Rust Native)""]
    CheckMode -->|ocr| OCRPath[""Fire-PDF / RunPod OCR""]
    
    RustTry --> RustEval{"Eligible via getIneligibleReason()?"}
    RustEval -->|Yes| ReturnMarkdown[""Return Native Markdown""]
    RustEval -->|No| OCRPath
    
    OCRPath --> AsyncOrSync{"Large / Async?"}
    AsyncOrSync -->|Yes| FirePdfAsync[""scrapePDFWithFirePDFAsync()""]
    AsyncOrSync -->|No| FirePdfSync[""scrapePDFWithFirePDF()""]

    subgraph "Code Entities"
        RustOnly --> ProcessPdf[""@mendable/firecrawl-rs::processPdf""]
        FirePdfAsync --> SubmitJob[""submitJob() in fire-pdf/submit.ts""]
        FirePdfSync --> RobustFetch[""scrapePDFWithFirePDF() in firePDF.ts""]
    end
```

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts:77-175](), [apps/api/src/controllers/v2/types.ts:20-34]()

---

## Rust Native Processing (`firecrawl_rs`)

The native Rust module (`firecrawl_rs`) relies on underlying libraries to inspect and convert documents efficiently without heavy Node.js memory overhead.

### Eligibility Criteria
The Rust extractor evaluates whether a PDF is suitable for direct text extraction via `getIneligibleReason()`:
- `pdfType` must be `"TextBased"`.
- Confidence score must be $\ge 0.95$.
- Layout must not be complex (e.g., multi-column tables).
- Markdown length must be non-empty.

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts:77-87]()

---

## Fire-PDF Asynchronous Pipeline, Submit, and Retry

For large documents or long-running OCR tasks, Firecrawl utilizes Fire-PDF's asynchronous submit/poll/cache framework.

```mermaid
sequenceDiagram
    participant Worker as "scrapePDFWithFirePDFAsync()"
    participant Submit as "submitJob()"
    participant FirePDF as "Fire-PDF /jobs API"
    
    Worker->>Submit: "POST /jobs (input payload, options, deadline_at)"
    Submit-->>Worker: "202 Accepted (lane, retryAfterMs)"
    loop Polling Until Terminal
        Worker->>FirePDF: "GET /jobs/:scrape_id (poll status)"
        FirePDF-->>Worker: "Status: running / done / failed"
    end
    Worker->>FirePDF: "GET /jobs/:scrape_id/result"
    FirePDF-->>Worker: "Return Markdown & Sidecars"
```

### Transient Failures and Retry Strategy
Failures during Fire-PDF execution (such as `503`, `502`, `429`, or infrastructure job error classes like `all_pages_failed` or `ocr_unavailable`) are classified via `isTransientFirePdfFailure`. If remaining scrape time is greater than `FIRE_PDF_RETRY_MIN_REMAINING_MS` (15,000ms), `shouldRetryFirePdf` triggers a retry attempt.

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/submit.ts:120-188](), [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/retry.ts:34-68]()

---

## Truncated Handoff Handling

Browser captures or streaming downloads can occasionally deliver only a prefix of a PDF if connections close prematurely. The truncated handoff subsystem detects and recovers from this automatically.

- `declaredContentLength`: Parses unencoded `Content-Length` headers case-insensitively.
- `isTruncatedPdf`: Inspects the tail of the downloaded file for the `%%EOF` marker within the last `EOF_SEARCH_BYTES` (4096 bytes).
- `startsWithSameBytes`: Verifies that a re-downloaded candidate file matches the original handoff's head (64 KB) and tail (4 KB) byte-for-byte to prevent swapping files or content variants.
- `completeTruncatedHandoff`: Orchestrates a single-attempt re-download for scrapes meeting rollout percentages (`PDF_TRUNCATED_REFETCH_PERCENT`).

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/truncatedHandoff.ts:20-189]()

---

## Document Converter Pipeline

Non-PDF document formats (such as DOCX, XLSX, PPTX, ODT) are handled by the document scraping engine. The engine retrieves the binary buffer and invokes native Rust bindings (`convertDocumentToMarkdown`) via Tokio blocking thread pools.

```mermaid
graph LR
    DocStart[""scrapeDocument(meta)""] --> PrefetchCheck{"documentPrefetch?"}
    PrefetchCheck -->|Yes| ReadBuffer[""readFile(tempFilePath)""]
    PrefetchCheck -->|No| FetchBuffer[""fetchFileToBuffer()""]
    
    ReadBuffer --> Convert[""convertDocumentToMarkdown()""]
    FetchBuffer --> Convert
    
    subgraph "Native Rust Space"
        Convert --> RsDoc[""firecrawl_rs::convert_document_to_markdown""]
    end
    
    RsDoc --> SafeHTML[""safeMarkdownToHtml()""]
    SafeHTML --> FinalResult[""EngineScrapeResult""]
```

Sources: [apps/api/native/src/document.rs:53-66]()

---

## Error Handling

The pipeline maps errors to descriptive classes handled by the retry orchestrator:
- `PDFAntibotError`: Triggered when retrieved bytes fail PDF magic-byte checks.
- `PDFFetchProxyError`: Triggered when proxy tunneling fails during direct PDF fetches.
- `FirePdfAsyncFailure`: Raised when an asynchronous Fire-PDF job fails, expires, or hits deadlines.
- `UnsupportedFileError`: Raised when files exceed configured maximum byte limits or fail signature validations.

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts:11-21](), [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/utils.ts:1-15]()

---

# Page: Error Handling and Feature Flags

# Error Handling and Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/lib/error-serde.ts](apps/api/src/lib/error-serde.ts)
- [apps/api/src/lib/error.ts](apps/api/src/lib/error.ts)
- [apps/api/src/scraper/WebScraper/utils/blocklist.ts](apps/api/src/scraper/WebScraper/utils/blocklist.ts)
- [apps/api/src/scraper/scrapeURL/error.ts](apps/api/src/scraper/scrapeURL/error.ts)
- [apps/api/src/scraper/scrapeURL/index.ts](apps/api/src/scraper/scrapeURL/index.ts)
- [apps/api/src/scraper/scrapeURL/lib/accessibleForFree.ts](apps/api/src/scraper/scrapeURL/lib/accessibleForFree.ts)

</details>



## Purpose and Scope
This document describes the error handling architecture, URL validation, domain blocklists, paywall / `accessibleForFree` detection (`apps/api/src/scraper/scrapeURL/lib/accessibleForFree.ts`), and the feature flag system used throughout Firecrawl's scraping pipeline. The system provides structured, user-friendly error messages with automatic retry logic, strict URL sanitization, and enterprise security policies, while feature flags enable dynamic engine selection and capability negotiation.

Sources: [apps/api/src/scraper/scrapeURL/lib/accessibleForFree.ts:32-47](), [apps/api/src/lib/error.ts:78-102]()

---

## URL Validation and Pre-Scrape Verification
Before any request hits a scraping engine, target URLs undergo strict preprocessing via validation utilities defined in `apps/api/src/lib/validateUrl.ts`.

### Key Functions and Data Flow

```mermaid
graph TD
    Input["Raw URL String"] --> CheckProto["protocolIncluded() apps/api/src/lib/validateUrl.ts"]
    CheckProto -->|No| Prepend["Prepend http:// apps/api/src/lib/validateUrl.ts"]
    CheckProto -->|Yes| Parse["checkAndUpdateURL() apps/api/src/lib/validateUrl.ts"]
    Prepend --> Parse
    Parse --> ValidateProtocol{"Protocol HTTP/HTTPS?"}
    ValidateProtocol -->|No| ThrowErr["Throw Invalid URL"]
    ValidateProtocol -->|Yes| CheckMap["checkAndUpdateURLForMap() apps/api/src/lib/validateUrl.ts"]
    CheckMap --> Resolve["resolveRedirects() apps/api/src/lib/validateUrl.ts"]
```

Sources: [apps/api/src/lib/validateUrl.ts:4-38](), [apps/api/src/lib/validateUrl.ts:132-162](), [apps/api/src/lib/validateUrl.ts:196-227]()

---

## Blocklist and Threat Protection Architecture
The blocklist system (`apps/api/src/scraper/WebScraper/utils/blocklist.ts`) prevents scraping restricted, malicious, or unauthorized domains. It loads both global and organization-specific blocklists into memory during `initializeBlocklist()` and buffers violation hits to write them asynchronously via `flushHits()` [apps/api/src/scraper/WebScraper/utils/blocklist.ts:37-71]() [apps/api/src/scraper/WebScraper/utils/blocklist.ts:168-210]().

### Blocklist Evaluation Flow (Code Entity Space)

```mermaid
graph TD
    Start["isUrlBlocked(url, context) apps/api/src/scraper/WebScraper/utils/blocklist.ts"] --> InitCheck["initializeBlocklist() apps/api/src/scraper/WebScraper/utils/blocklist.ts"]
    InitCheck --> LookupOrg{"Org-scoped blob exists?"}
    LookupOrg -->|Yes| ScanOrg["findBlockedMatch() apps/api/src/scraper/WebScraper/utils/blocklist.ts"]
    LookupOrg -->|No| ScanGlobal["Scan global blocklist blobs"]
    ScanOrg --> MatchFound{"Matches blocklist or regex?"}
    ScanGlobal --> MatchFound
    MatchFound -->|Yes| CheckExempt["allowedKeywordMatches() apps/api/src/scraper/WebScraper/utils/blocklist.ts"]
    CheckExempt -->|Allowed| Pass["Allow URL"]
    CheckExempt -->|Blocked| RecordHit["recordHit() apps/api/src/scraper/WebScraper/utils/blocklist.ts"]
    RecordHit --> Buffer["Push to hitBuffer apps/api/src/scraper/WebScraper/utils/blocklist.ts"]
    Buffer --> Flush["flushHits() via batch/timer apps/api/src/scraper/WebScraper/utils/blocklist.ts"]
```

Sources: [apps/api/src/scraper/WebScraper/utils/blocklist.ts:37-104](), [apps/api/src/scraper/WebScraper/utils/blocklist.ts:168-215]()

---

## Paywall and `accessibleForFree` Detection
Firecrawl inspects structured metadata to detect paywalled content. Using `isPaywalledByJsonLd()` in `apps/api/src/scraper/scrapeURL/lib/accessibleForFree.ts`, the scraper parses `application/ld+json` blocks in the target HTML to verify whether `isAccessibleForFree` is explicitly declared as `false` [apps/api/src/scraper/scrapeURL/lib/accessibleForFree.ts:32-47]().

Sources: [apps/api/src/scraper/scrapeURL/lib/accessibleForFree.ts:32-47]()

---

## Error Type Hierarchy and TransportableErrors

### Core Error Classes and Serialization

Errors thrown in worker threads can be serialized and transported across process boundaries (e.g., via Redis/BullMQ) using `serializeTransportableError` and `deserializeTransportableError` in `apps/api/src/lib/error-serde.ts` [apps/api/src/lib/error-serde.ts:132-171]().

```mermaid
graph TD
    Error["Error (JS Base)"]
    TransportableError["TransportableError apps/api/src/lib/error.ts<br/>code: ErrorCodes<br/>serialize()<br/>deserialize()"]
    EngineError["EngineError apps/api/src/scraper/scrapeURL/error.ts<br/>Internal engine failures"]
    
    Error --> TransportableError
    Error --> EngineError
    Error --> InternalErrors["Internal Control Flow Errors<br/>AddFeatureError<br/>RemoveFeatureError"]
    
    TransportableError --> UserFacing["User-Facing Errors"]
    TransportableError --> SystemErrors["System Errors"]
    
    UserFacing --> SSLError["SSLError apps/api/src/scraper/scrapeURL/error.ts<br/>skipTlsVerification: boolean"]
    UserFacing --> SiteError["SiteError apps/api/src/scraper/scrapeURL/error.ts<br/>errorCode: string"]
    UserFacing --> ActionError["ActionError"]
    UserFacing --> UnsupportedFileError["UnsupportedFileError"]
    UserFacing --> PaywalledContentError["PaywalledContentError"]
    
    SystemErrors --> NoEnginesLeftError["NoEnginesLeftError apps/api/src/scraper/scrapeURL/error.ts<br/>fallbackList: Engine[]"]
    SystemErrors --> DNSResolutionError["DNSResolutionError"]
    SystemErrors --> ProxySelectionError["ProxySelectionError"]
```

Sources: [apps/api/src/lib/error.ts:78-102](), [apps/api/src/scraper/scrapeURL/error.ts:6-175](), [apps/api/src/lib/error-serde.ts:132-171]()

### TransportableError Serialization Sequence (Code Entity Space)

```mermaid
sequenceDiagram
    participant Worker as "Scrape Worker apps/api/src/scraper/scrapeURL/index.ts"
    participant Redis as "BullMQ (Redis)"
    participant API as "API Server apps/api/src/lib/error-serde.ts"
    
    Worker->>Worker: Error thrown during scrape
    Worker->>API: serializeTransportableError(error) apps/api/src/lib/error-serde.ts
    Worker->>Redis: Store "CODE|{json}" payload
    
    API->>Redis: Poll job result data
    API->>API: deserializeTransportableError(data) apps/api/src/lib/error-serde.ts
    API->>API: Reconstruct class instance via errorMap lookup apps/api/src/lib/error-serde.ts
```

Sources: [apps/api/src/lib/error-serde.ts:56-171]()

### Error Categories Table

| Error Type | Purpose | Retryable | Serializable |
|------------|---------|-----------|--------------|
| `EngineError` | Internal engine failures (non-specific) [apps/api/src/scraper/scrapeURL/error.ts:6-10]() | No (triggers next engine) | No |
| `AddFeatureError` | Requests additional feature flags [apps/api/src/scraper/scrapeURL/error.ts:76-94]() | Yes (with feature addition) | No |
| `RemoveFeatureError` | Indicates incorrect feature flags [apps/api/src/scraper/scrapeURL/error.ts:96-106]() | Yes (with feature removal) | No |
| `SSLError` | SSL/TLS certificate errors [apps/api/src/scraper/scrapeURL/error.ts:108-122]() | No (terminal unless `skipTlsVerification` added) | Yes |
| `SiteError` | Browser-reported site errors (ERR_*) [apps/api/src/scraper/scrapeURL/error.ts:170-176]() | No (terminal) | Yes |
| `NoEnginesLeftError` | All engines exhausted [apps/api/src/scraper/scrapeURL/error.ts:46-74]() | No (terminal) | Yes |

Sources: [apps/api/src/scraper/scrapeURL/error.ts:6-176]()

---

## Dynamic Feature Flag Adjustment
Feature flags govern engine selection and processing capabilities. When a scrape encounters restrictions or engine requirements (such as `stealthProxy`), engines or check functions may throw an `AddFeatureError` [apps/api/src/scraper/scrapeURL/error.ts:76-94]() or signal adjustments during status checks. The orchestration loop catches these exceptions, updates the active feature flags set in `meta.featureFlags`, and re-evaluates the fallback engine chain.

Sources: [apps/api/src/scraper/scrapeURL/error.ts:76-94](), [apps/api/src/scraper/scrapeURL/index.ts:29-67]()

---

# Page: Web Crawler System

# Web Crawler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-api-core.yml](.github/workflows/test-api-core.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/api/native/src/html.rs](apps/api/native/src/html.rs)
- [apps/api/src/lib/crawl-redis.test.ts](apps/api/src/lib/crawl-redis.test.ts)
- [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts](apps/api/src/scraper/WebScraper/__tests__/utils.test.ts)
- [apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts](apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts)
- [apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts](apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts)
- [apps/api/vitest.core.config.ts](apps/api/vitest.core.config.ts)
- [apps/api/vitest.core.setup.ts](apps/api/vitest.core.setup.ts)

</details>



## Purpose and Scope

The Web Crawler System implements multi-page website traversal, discovering and scraping URLs across an entire domain or subdomain. This differs from single-page scraping (covered in [Web Scraping Engine](#6)) by recursively following links and managing distributed crawl state across multiple worker processes.

A crawl begins with an origin URL and expands through sitemap parsing, HTML link extraction [apps/api/native/src/html.rs:68-93](), index queries, and recursive discovery up to configurable depth limits. URL permutations and deduplication are tested in `apps/api/src/lib/crawl-redis.test.ts:1-83` [apps/api/src/lib/crawl-redis.test.ts:1-83]().

For API endpoint documentation of crawl operations, see [Crawl Endpoints](#4.3). For job queue architecture, see [Queue and Worker System](#3.2).

Sources: [apps/api/native/src/html.rs:68-93](), [apps/api/src/lib/crawl-redis.test.ts:1-83]()

## Crawl Lifecycle Overview

A crawl progresses through four distinct phases, coordinated by worker processes and tracked in Redis:

### Phase Diagram: Crawl Job Flow
```mermaid
graph TB
    subgraph "Phase 1: Kickoff"
        Start["POST /v1/crawl<br/>crawlController"] --> SaveConfig["saveCrawl()<br/>crawl-redis.ts"]
        SaveConfig --> QueueKickoff["_addScrapeJobToBullMQ()<br/>scrape-worker.ts"]
    end
    
    subgraph "Phase 2: URL Discovery"
        QueueKickoff --> ProcessKickoff["scrape-worker.ts"]
        ProcessKickoff --> LockOrigin["lockURL()<br/>crawl-redis.ts"]
        ProcessKickoff --> ParseSitemaps["getLinksFromSitemap()<br/>sitemap.ts"]
    end

    subgraph "Phase 3: Scraping"
        ParseSitemaps --> FilterSitemap["filterLinks()<br/>WebCrawler"]
        FilterSitemap --> LockURLs["lockURLsIndividually()<br/>crawl-redis.ts"]
        LockURLs --> QueueScrapes["addScrapeJobs()<br/>scrape-worker.ts"]
        QueueScrapes --> ProcessScrape["startWebScraperPipeline()<br/>scrape-worker.ts"]
    end

    subgraph "Phase 4: Finalization"
        ProcessScrape --> MarkDone["addCrawlJobDone()<br/>crawl-redis.ts"]
    end
```

**Phase 1 - Kickoff**: The API stores crawl configuration in Redis as a `StoredCrawl` object with a 24-hour TTL and queues a kickoff job via BullMQ.

**Phase 2 - URL Discovery**: The kickoff job fetches `robots.txt`, discovers sitemaps, and queries the index cache. URLs pass through link validation filters.

**Phase 3 - Scraping**: Workers execute scrape jobs via the scraping pipeline. Each successful scrape extracts links using `extract_links` [apps/api/native/src/html.rs:96-114](), which recursively enter the filtering and queueing pipeline.

**Phase 4 - Finalization**: As jobs complete, workers update crawl progress sets in Redis. When all tasks finish, the system triggers finalization and webhooks.

Sources: [apps/api/native/src/html.rs:96-114](), [apps/api/src/lib/crawl-redis.test.ts:1-83]()

## WebCrawler Class Architecture

The `WebCrawler` class encapsulates crawl configuration and provides methods for link filtering, URL validation, and anchor handling [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:1-58](). 

### WebCrawler Component Association
```mermaid
graph LR
    subgraph "WebCrawler Class Space"
        Config["WebCrawler<br/>crawler.ts"]
        CoreMethods["Core Methods<br/>filterURL()<br/>apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:16-23"]
    end
    
    CrawlRedis["crawl-redis.ts<br/>crawlToCrawler()"] --> Config
    ScrapeWorker["scrape-worker.ts<br/>billScrapeJob()"] --> Config
    
    CoreMethods --> RustFilter["@mendable/firecrawl-rs<br/>filterLinks()"]
```

The constructor initializes filtering rules, path restrictions, and robots.txt settings. It is reconstructed from Redis state via `crawlToCrawler()` when jobs are processed.

For details, see [WebCrawler Class](#7.1).

Sources: [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:1-58]()

## URL Discovery Mechanisms

URL discovery is driven by multiple concurrent strategies including sitemap parsing, HTML link extraction, and index queries. The `extract_links` implementation in Rust extracts anchor `href` attributes efficiently from parsed documents [apps/api/native/src/html.rs:68-93](). URL permutations such as trailing slashes, www/non-www variants, and default index documents are generated and tested in `apps/api/src/lib/crawl-redis.test.ts:1-83` [apps/api/src/lib/crawl-redis.test.ts:1-83]().

For details, see [URL Discovery](#7.2).

Sources: [apps/api/native/src/html.rs:68-93](), [apps/api/src/lib/crawl-redis.test.ts:1-83]()

## Link Filtering and Validation

All discovered URLs pass through filtering rules and validation checks. For instance, section links (fragment hashes like `#section`) are evaluated to determine whether they represent page anchors or single-page application routes, as tested in `apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:25-57` [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:25-57](). The system classifies skipped URLs using denial reasons covering depth limits, exclude/include patterns, `robots.txt` disallow rules, and file types.

For details, see [Link Filtering and Validation](#7.3).

Sources: [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:25-57]()

## Crawl State Management

Crawl state and bookkeeping data are stored in Redis using structured objects and sets. Redis manages job tracking sets, URL locking via `lockURLsIndividually()` to prevent duplicate scrapes, and completion detection. URL permutation generation ensures robust deduplication across different protocol and subdomain variations [apps/api/src/lib/crawl-redis.test.ts:1-83]().

For details, see [Crawl State Management](#7.4).

Sources: [apps/api/src/lib/crawl-redis.test.ts:1-83]()

---

# Page: WebCrawler Class

# WebCrawler Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-api-core.yml](.github/workflows/test-api-core.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/api/native/src/html.rs](apps/api/native/src/html.rs)
- [apps/api/src/lib/crawl-redis.test.ts](apps/api/src/lib/crawl-redis.test.ts)
- [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts](apps/api/src/scraper/WebScraper/__tests__/utils.test.ts)
- [apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts](apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts)
- [apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts](apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts)
- [apps/api/vitest.core.config.ts](apps/api/vitest.core.config.ts)
- [apps/api/vitest.core.setup.ts](apps/api/vitest.core.setup.ts)

</details>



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
    API["crawlController"] -->|"Instantiates"| Worker["scrape-worker.ts"]
    Worker -->|"Invokes constructor"| WC["WebCrawler"]
    WC -->|"Reads options"| Config["crawlerConfig"]
    
    subgraph Code Entity Space
    WC["WebCrawler"]
    Worker["scrape-worker.ts"]
    API["crawlController"]
    end
```
**Figure: Initialization Flow to WebCrawler**

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:62-146](), [apps/api/src/services/worker/scrape-worker.ts:18]()

---

## URL Discovery and Sitemap Parsing

URL discovery occurs via HTML link extraction from scraped pages and proactive sitemap parsing. Sitemaps are processed recursively via `getLinksFromSitemap` [apps/api/src/scraper/WebScraper/sitemap.ts:24](), which relies on the Rust-based sitemap processor (`@mendable/firecrawl-rs`) with fallback parsing. HTML link extraction is also handled via low-level native bindings in `apps/api/native/src/html.rs:68` (`extract_links_from_document`).

### Sitemap Processing Logic

```mermaid
graph TD
    Start["getLinksFromSitemap"] --> CheckHit["sitemapsHit.has"]
    CheckHit -- "Yes" --> ReturnZero["ReturnZero"]
    CheckHit -- "No" --> GzipCheck{"IsGzExtension"}
    
    GzipCheck -- "Yes" --> Decompress["fetchFileToBuffer"]
    GzipCheck -- "No" --> Scrape["scrapeURL"]
    
    Decompress --> Parse["processSitemap"]
    Scrape --> Parse
    
    Parse --> Branch{"SitemapType"}
    Branch -- "Index" --> Recurse["RecursiveGetLinksFromSitemap"]
    Branch -- "URL Set" --> Callback["urlsHandler"]
    
    subgraph Code Entity Space
    Start["getLinksFromSitemap"]
    Decompress["fetchFileToBuffer"]
    Scrape["scrapeURL"]
    Parse["processSitemap"]
    end
```
**Figure: getLinksFromSitemap Execution Flow**

Sitemap fetching enforces a maximum limit (`SITEMAP_LIMIT = 25`) to prevent loops or resource exhaustion [apps/api/src/scraper/WebScraper/crawler.ts:30](), [apps/api/src/scraper/WebScraper/sitemap.ts:48-50]().

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:30](), [apps/api/src/scraper/WebScraper/sitemap.ts:24-69](), [apps/api/native/src/html.rs:68-93]()

---

## Link Filtering and Validation

The crawler evaluates discovered links through validation rules represented by the `DenialReason` enum [apps/api/src/scraper/WebScraper/crawler.ts:41-53](), implemented within core methods like `filterURL` [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:17]() and `filterLinks`.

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

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:41-53](), [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:17-23]()

---

## Core Methods and State Management

The `WebCrawler` integrates with Redis-backed state modules (`crawl-redis.ts`) to lock URLs, record blocked items, and persist crawl jobs. URL permutations are dynamically generated and verified via utility functions such as `generateURLPermutations` [apps/api/src/lib/crawl-redis.test.ts:1]().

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

Sources: [apps/api/src/lib/crawl-redis.ts:45-125](), [apps/api/src/lib/crawl-redis.test.ts:1-83](), [apps/api/src/services/worker/scrape-worker.ts:14-31]()

---

# Page: URL Discovery

# URL Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v2/parse.ts](apps/api/src/controllers/v2/parse.ts)
- [apps/api/src/lib/reserved-capacity.ts](apps/api/src/lib/reserved-capacity.ts)
- [apps/api/src/scraper/scrapeURL/engines/index/index.ts](apps/api/src/scraper/scrapeURL/engines/index/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFBackgroundRefresh.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFBackgroundRefresh.test.ts)
- [apps/api/src/services/index.ts](apps/api/src/services/index.ts)
- [apps/api/src/services/indexing/index-worker.ts](apps/api/src/services/indexing/index-worker.ts)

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

- [.github/workflows/test-api-core.yml](.github/workflows/test-api-core.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/api/native/src/html.rs](apps/api/native/src/html.rs)
- [apps/api/src/lib/crawl-redis.test.ts](apps/api/src/lib/crawl-redis.test.ts)
- [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts](apps/api/src/scraper/WebScraper/__tests__/utils.test.ts)
- [apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts](apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts)
- [apps/api/src/scraper/WebScraper/utils/blocklist.ts](apps/api/src/scraper/WebScraper/utils/blocklist.ts)
- [apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts](apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts)
- [apps/api/vitest.core.config.ts](apps/api/vitest.core.config.ts)
- [apps/api/vitest.core.setup.ts](apps/api/vitest.core.setup.ts)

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
    DiscoveredCandidateUrls["DiscoveredCandidateUrls<br/>(from sitemap, HTML, index)"]
    DiscoveryDepthCheck["DiscoveryDepthCheck<br/>(maxDiscoveryDepth)"]
    RustFilter["filterLinks()<br/>@mendable/firecrawl-rs"]
    JSFallback["JavaScriptFallback<br/>WebCrawler.filterLinks()"]
    ThreatCheck["checkUrlsAgainstThreatPolicy()<br/>apps/api/src/lib/threat-protection"]
    Rejected["All URLs Rejected<br/>DenialReason.DEPTH_LIMIT"]
    Output["AllowedUrlsArray<br/>+ DenialReasons Map"]
    RecordThreat["recordThreatBlocked()<br/>apps/api/src/lib/crawl-redis.ts"]
    Lock["lockURL()<br/>Redis Deduplication"]
    Queue["QueueJobs<br/>BullMQ scrapeQueue / NuQ"]
    
    DiscoveredCandidateUrls --> DiscoveryDepthCheck
    DiscoveryDepthCheck -->|"depth < maxDiscoveryDepth"| RustFilter
    DiscoveryDepthCheck -->|"depth >= maxDiscoveryDepth"| Rejected
    
    RustFilter -->|"Success"| ThreatCheck
    RustFilter -->|"Error"| JSFallback
    JSFallback --> ThreatCheck
    
    ThreatCheck -->|"Allowed"| Output
    ThreatCheck -->|"Blocked"| RecordThreat
    
    Output --> Lock
    Output --> Queue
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
    CandidateURLInput["CandidateURLInput"]
    DiscoveryDepthCheck["DiscoveryDepthCheck"]
    Protocol["ProtocolValidation"]
    Depth["getURLDepth()"]
    Exclude["ExcludePatternRegex"]
    Include["IncludePatternRegex"]
    Backward["BackwardCrawlingCheck"]
    Robots["WebCrawler.isRobotsAllowed()"]
    FileType["WebCrawler.isFile()"]
    External["ExternalLinkCheck"]
    Section["SectionAnchorCheck"]
    Allowed["URLSuccessfullyAllowed"]
    Denied["URLRejected"]
    
    DR1["DenialReason.DEPTH_LIMIT"]
    DR2["DenialReason.NON_WEB_PROTOCOL"]
    DR3["DenialReason.DEPTH_LIMIT"]
    DR4["DenialReason.EXCLUDE_PATTERN"]
    DR5["DenialReason.INCLUDE_PATTERN"]
    DR6["DenialReason.BACKWARD_CRAWLING"]
    DR7["DenialReason.ROBOTS_TXT"]
    DR8["DenialReason.FILE_TYPE"]
    DR9["DenialReason.EXTERNAL_LINK"]
    DR10["DenialReason.SECTION_LINK"]

    CandidateURLInput --> DiscoveryDepthCheck
    DiscoveryDepthCheck -->|"Exceeded"| DR1
    DiscoveryDepthCheck -->|"Within Limit"| Protocol
    
    Protocol -->|"Non-web Protocol"| DR2
    Protocol -->|"HTTP/HTTPS"| Depth
    
    Depth -->|"depth > maxCrawledDepth"| DR3
    Depth -->|"Within Limit"| Exclude
    
    Exclude -->|"Matches Excludes"| DR4
    Exclude -->|"No Match"| Include
    
    Include -->|"includePaths set & No Match"| DR5
    Include -->|"Match or Unrestricted"| Backward
    
    Backward -->|"Outside initial path & !allowBackwardCrawling"| DR6
    Backward -->|"Within Path"| Robots
    
    Robots -->|"Disallowed & !ignoreRobotsTxt"| DR7
    Robots -->|"Allowed"| FileType
    
    FileType -->|"Non-document Extension"| DR8
    FileType -->|"Document"| External
    
    External -->|"Different Domain & !allowExternalContentLinks"| DR9
    External -->|"Same Domain"| Section
    
    Section -->|"Has #anchor"| DR10
    Section -->|"No Anchor"| Allowed
    
    DR1 --> Denied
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

- [.github/workflows/test-api-core.yml](.github/workflows/test-api-core.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/api/native/src/html.rs](apps/api/native/src/html.rs)
- [apps/api/src/controllers/v2/__tests__/crawl-errors.test.ts](apps/api/src/controllers/v2/__tests__/crawl-errors.test.ts)
- [apps/api/src/lib/crawl-redis.test.ts](apps/api/src/lib/crawl-redis.test.ts)
- [apps/api/src/lib/error-serde.test.ts](apps/api/src/lib/error-serde.test.ts)
- [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts](apps/api/src/scraper/WebScraper/__tests__/utils.test.ts)
- [apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts](apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts)
- [apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts](apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts)
- [apps/api/vitest.core.config.ts](apps/api/vitest.core.config.ts)
- [apps/api/vitest.core.setup.ts](apps/api/vitest.core.setup.ts)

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

Diagram: StoredCrawl State Lifecycle (Code Entity Space)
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
Sources: [apps/api/src/lib/crawl-redis.ts:18-78](), [apps/api/src/lib/crawl-redis.ts:127-156]()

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
Sources: [apps/api/src/lib/crawl-redis.ts:45-290]()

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

Diagram: Crawl Initialization & URL Locking Flow (Code Entity Space)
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
Sources: [apps/api/src/lib/crawl-redis.ts:45-193](), [apps/api/src/lib/crawl-redis.ts:405-467]()

### URL Locking Implementation
`lockURL()` normalizes incoming URLs, generates permutations via `generateURLPermutations()` (protocol variants, trailing slashes, www subdomains) [apps/api/src/lib/crawl-redis.test.ts:1-83](), and attempts an atomic `SADD` against `crawl:{id}:visited` [apps/api/src/lib/crawl-redis.ts:405-467](). If the return value is `1`, the URL is successfully locked for processing; if `0`, it is recognized as a duplicate.

### Threat Protection Deduplication
`recordThreatBlocked(crawlId, url, decision)` uses `HSETNX` on `crawl:{id}:threat_blocked` to guarantee that repeated encounters with blocked malicious or restricted links within a single crawl bill scan fees exactly once [apps/api/src/lib/crawl-redis.ts:112-125]().

Sources: [apps/api/src/lib/crawl-redis.ts:80-125](), [apps/api/src/lib/crawl-redis.ts:405-467](), [apps/api/src/lib/crawl-redis.test.ts:1-83]()

---

# Page: LLM and AI Integration

# LLM and AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/config.ts](apps/api/src/config.ts)
- [apps/api/src/lib/anthropic-federation.ts](apps/api/src/lib/anthropic-federation.ts)
- [apps/api/src/lib/generic-ai.ts](apps/api/src/lib/generic-ai.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts)
- [apps/api/src/search/tool-intent.ts](apps/api/src/search/tool-intent.ts)

</details>



This document covers Firecrawl's integration of Large Language Models (LLMs) for structured data extraction, autonomous research, and intelligent content processing. The system uses a unified AI SDK to route requests across multiple providers and employs sophisticated schema processing, telemetry wrapping, and specialized tool execution workflows.

## Overview

Firecrawl integrates LLMs throughout the data scraping and analysis pipelines:

- **AI Provider Router**: A unified interface for multi-provider model selection and cost telemetry [apps/api/src/lib/generic-ai.ts:51-75]().
- **Extract Service**: An advanced workflow for structured data extraction from web content [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:1-75]().
- **Agent System**: Autonomous capabilities and search enhancements using specialized model configurations.
- **Deep Research and LLMs.txt Generation**: Automated research services and documentation generation [apps/api/src/search/tool-intent.ts:31-45]().

For details on each sub-topic, see the child pages:
- [AI Provider Router](#8.1)
- [Extract Service](#8.2)
- [Agent System](#8.3)
- [Deep Research and LLMs.txt Generation](#8.4)

Sources: [apps/api/src/lib/generic-ai.ts:51-75](), [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:1-75](), [apps/api/src/search/tool-intent.ts:31-45]()

## AI Provider Integration and Model Routing

The `getModel` function inside `apps/api/src/lib/generic-ai.ts` acts as the central router for instantiating language models across supported providers like OpenAI, Anthropic, Google, and Ollama [apps/api/src/lib/generic-ai.ts:18-75](). It handles model overrides, US-only regional restrictions, and applies usage telemetry wrappers [apps/api/src/lib/generic-ai.ts:152-170]().

Title: "AI Model Routing Workflow"
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt[""User Prompt & Schema""]
        ModelConfig[""Model Override Configuration""]
    end

    subgraph "Code Entity Space"
        GetModel[""getModel(name, provider, options)<br/>(generic-ai.ts:152)""]
        GetUsOnlyModel[""getUsOnlyModel(modelName, provider, feature)<br/>(generic-ai.ts:132)""]
        ProviderMap[""providerList[provider]<br/>(generic-ai.ts:51)""]
    end

    UserPrompt --> GetModel
    ModelConfig --> GetModel
    GetModel --> GetUsOnlyModel
    GetModel --> ProviderMap
```
Sources: [apps/api/src/lib/generic-ai.ts:18-75](), [apps/api/src/lib/generic-ai.ts:132-170]()

### Usage Telemetry and Schema Processing

To capture token metrics—such as cached input tokens, reasoning tokens, and tool usage—Firecrawl wraps language model instances with telemetry decorators [apps/api/src/lib/generic-ai.ts:161-170](). Furthermore, schemas processed via `normalizeSchema` ensure compatibility with strict provider requirements by enforcing object structures and properties [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:115-163]().

Sources: [apps/api/src/lib/generic-ai.ts:152-170](), [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:115-163]()

## Tool Intent and Intelligent Search Routing

Firecrawl employs specialized AI classification for tool intent inference, translating natural language search queries into catalog-style descriptions and domain filters [apps/api/src/search/tool-intent.ts:22-36](). The `parseSearchQuery` function splits query operators while `toolIntent` evaluations determine whether specialized structured tools are necessary [apps/api/src/search/tool-intent.ts:104-133]().

Title: "Search Tool Intent Inference"
```mermaid
graph TB
    subgraph "Natural Language Space"
        SearchQuery[""Raw Search Query String""]
        ToolIntentResult[""ToolIntent Object (toolQueries, domains, needsTools)""]
    end

    subgraph "Code Entity Space"
        ParseSearchQuery[""parseSearchQuery(query)<br/>(tool-intent.ts:104)""]
        ModelsConfigured[""modelsConfigured()<br/>(tool-intent.ts:31)""]
        IntentSchema[""intentSchema<br/>(tool-intent.ts:135)""]
    end

    SearchQuery --> ParseSearchQuery
    ParseSearchQuery --> ModelsConfigured
    ModelsConfigured --> IntentSchema
    IntentSchema --> ToolIntentResult
```
Sources: [apps/api/src/search/tool-intent.ts:22-45](), [apps/api/src/search/tool-intent.ts:104-151]()

Sources: [apps/api/src/search/tool-intent.ts:22-151]()

## Child Pages

For more in-depth technical details on specific AI subsystems, refer to the following child pages:

- **[AI Provider Router](#8.1)**: Details on the unified SDK, supported models, provider-specific configurations, usage telemetry, and model selection.
- **[Extract Service](#8.2)**: Deep dive into the extraction endpoint workflow, prompt building, schema normalization, document scraping, and legacy extraction.
- **[Agent System](#8.3)**: Documentation on the agent endpoint, spark models, effort levels, agent hints middleware, status/cancel actions, and interleaved thinking.
- **[Deep Research and LLMs.txt Generation](#8.4)**: Explanation of the deep research service, research manager, research proxy, keyless research, labs routes, and llms.txt generation.

Sources: [apps/api/src/lib/generic-ai.ts:1-170]()

---

# Page: AI Provider Router

# AI Provider Router

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/lib/branding/llm-telemetry.test.ts](apps/api/src/__tests__/lib/branding/llm-telemetry.test.ts)
- [apps/api/src/config.ts](apps/api/src/config.ts)
- [apps/api/src/controllers/v2/__tests__/crawl-prompt-zdr.test.ts](apps/api/src/controllers/v2/__tests__/crawl-prompt-zdr.test.ts)
- [apps/api/src/lib/ai-telemetry.ts](apps/api/src/lib/ai-telemetry.ts)
- [apps/api/src/lib/ai-usage-telemetry.test.ts](apps/api/src/lib/ai-usage-telemetry.test.ts)
- [apps/api/src/lib/ai-usage-telemetry.ts](apps/api/src/lib/ai-usage-telemetry.ts)
- [apps/api/src/lib/anthropic-federation.ts](apps/api/src/lib/anthropic-federation.ts)
- [apps/api/src/lib/branding/llm.ts](apps/api/src/lib/branding/llm.ts)
- [apps/api/src/lib/deterministicJson/llm/client.ts](apps/api/src/lib/deterministicJson/llm/client.ts)
- [apps/api/src/lib/engpicker.ts](apps/api/src/lib/engpicker.ts)
- [apps/api/src/lib/generic-ai.ts](apps/api/src/lib/generic-ai.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts)
- [apps/api/src/search/tool-intent.ts](apps/api/src/search/tool-intent.ts)

</details>



## Purpose and Scope

The AI Provider Router serves as the unified technical interface for interacting with multiple Large Language Model (LLM) and embedding providers across the Firecrawl ecosystem. It abstracts provider-specific SDK implementations behind a consistent API (`getModel`), enabling dynamic model selection, US-only geo-routing, Anthropic workload identity federation, schema-based model routing, token limiting/trimming, fallback logic, and telemetry instrumentation.

The router is primarily implemented in `apps/api/src/lib/generic-ai.ts` and relies on the Vercel AI SDK (`ai`) to standardize text generation, structured extraction, and inference tasks across providers including OpenAI, Anthropic, Google Vertex AI, Groq, OpenRouter, Fireworks, DeepInfra, and Ollama.

Sources: [apps/api/src/lib/generic-ai.ts:1-75](), [apps/api/src/lib/anthropic-federation.ts:28-36]()

---

## Architecture and Unified SDK Pattern

The AI Provider Router acts as a central hub, mapping internal model requests to specific provider adapters. It wraps model instances with usage telemetry middleware (`withUsageTelemetry`) before returning them to callers. For teams configured with strict US-only processing (`isUsOnly`), requests are routed through dedicated US regional endpoints.

**System Entity Mapping: Natural Language to Code Entities**

```mermaid
graph TB
    subgraph "Internal Consumers [Code Entity Space]"
        LLMExtract["performLLMExtract<br/>(llmExtract.ts)"]
        ToolIntent["queryInferenceEnabled / tool-intent<br/>(tool-intent.ts)"]
        BrandingLLM["enhanceBrandingWithLLM<br/>(llm.ts)"]
    end
    
    subgraph "AI Provider Router [apps/api/src/lib/generic-ai.ts]"
        RouterFunc["getModel(name, provider, options)"]
        UsOnlyCheck["isUsOnly(teamFlags)"]
        Telemetry["withUsageTelemetry()"]
        ProviderMap["providerList Map"]
    end
    
    subgraph "Provider Adapters & Federation [SDK Space]"
        OpenAI["@ai-sdk/openai"]
        FederatedAnthropic["createFederatedAnthropic<br/>(anthropic-federation.ts)"]
        Vertex["@ai-sdk/google-vertex"]
        Groq["@ai-sdk/groq"]
        OpenRouter["@openrouter/ai-sdk-provider"]
        Ollama["ollama-ai-provider-v2"]
    end
    
    LLMExtract -- "calls" --> RouterFunc
    ToolIntent -- "calls" --> RouterFunc
    BrandingLLM -- "calls" --> RouterFunc
    
    RouterFunc --> UsOnlyCheck
    UsOnlyCheck --> Telemetry
    RouterFunc --> Telemetry
    Telemetry --> ProviderMap
    
    ProviderMap --> OpenAI
    ProviderMap --> FederatedAnthropic
    ProviderMap --> Vertex
    ProviderMap --> Groq
    ProviderMap --> OpenRouter
    ProviderMap --> Ollama
```

Sources: [apps/api/src/lib/generic-ai.ts:1-170](), [apps/api/src/lib/anthropic-federation.ts:33-55](), [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:21-22]()

---

## Supported Providers and Anthropic Federation

The router supports multiple providers initialized via environment variables. When an explicit Anthropic API key is absent, the router checks for workload identity federation configuration (`ANTHROPIC_FEDERATION_RULE_ID` and `ANTHROPIC_ORGANIZATION_ID`) to securely authenticate via Google Cloud OIDC tokens.

| Provider | SDK Implementation | Configuration Variable(s) |
| :--- | :--- | :--- |
| **OpenAI** | `createOpenAI` | `OPENAI_API_KEY`, `OPENAI_BASE_URL` [apps/api/src/lib/generic-ai.ts:52-55]() |
| **Ollama** | `createOllama` | `OLLAMA_BASE_URL` [apps/api/src/lib/generic-ai.ts:56-58]() |
| **Anthropic** | `anthropic` / `createFederatedAnthropic` | `ANTHROPIC_API_KEY`, or `ANTHROPIC_FEDERATION_RULE_ID`, `ANTHROPIC_ORGANIZATION_ID`, `ANTHROPIC_SERVICE_ACCOUNT_ID` [apps/api/src/lib/generic-ai.ts:41-49]() |
| **Groq** | `groq` | `GROQ_API_KEY` [apps/api/src/lib/generic-ai.ts:60-60]() |
| **Google** | `google` | `GOOGLE_GENERATIVE_AI_API_KEY` [apps/api/src/lib/generic-ai.ts:61-61]() |
| **OpenRouter** | `createOpenRouter` | `OPENROUTER_API_KEY` [apps/api/src/lib/generic-ai.ts:62-64]() |
| **Fireworks** | `fireworks` | `FIREWORKS_API_KEY` [apps/api/src/lib/generic-ai.ts:65-65]() |
| **DeepInfra** | `deepinfra` | `DEEPINFRA_API_KEY` [apps/api/src/lib/generic-ai.ts:66-66]() |
| **Vertex AI** | `createVertex` | `VERTEX_CREDENTIALS` or `VERTEX_USE_ADC` [apps/api/src/lib/generic-ai.ts:30-38, 67-74]() |

### Anthropic Workload Identity Federation Flow

When using `createFederatedAnthropic`, the system retrieves a Google service account identity token from the GKE metadata server and exchanges it for short-lived Anthropic access tokens via `@anthropic-ai/sdk/lib/credentials/oidc-federation` and `TokenCache`.

```mermaid
sequenceDiagram
    participant App as Firecrawl Pod (GKE)
    participant Metadata as GKE Metadata Server
    participant Cache as TokenCache
    participant AnthropicAPI as Anthropic OIDC Federation

    App->>Metadata: Request Google identity token (audience: https://api.anthropic.com)
    Metadata-->>App: Return Google ID token with email claim
    App->>Cache: getToken()
    Cache->>AnthropicAPI: Exchange Google ID token for Anthropic access token
    AnthropicAPI-->>Cache: Return short-lived access token
    Cache-->>App: Provide cached token for AI SDK requests (with anthropic-beta: oauth-2025-04-20)
```

Sources: [apps/api/src/lib/generic-ai.ts:41-49](), [apps/api/src/lib/anthropic-federation.ts:10-55]()

---

## US-Only Inference Routing

For teams subject to US-only data residency requirements (`teamFlags` containing US-only restriction), `getModel()` intercepts requests and enforces regional isolation:

- **OpenAI**: Routes through `usOpenAI` client (`https://us.api.openai.com/v1`) using `OPENAI_US_API_KEY`.
- **Anthropic**: Applies middleware `usInferenceGeo` setting `inferenceGeo: "us"` in provider options.
- **Vertex AI**: Routes through `usVertex` endpoint (`aiplatform.us.rep.googleapis.com`) restricted to approved US models (`gemini-3.5-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`).
- If an incompatible model or provider is requested under US-only constraints, `UsOnlyUnavailableError` is thrown.

Sources: [apps/api/src/lib/generic-ai.ts:80-150]()

---

## Model Selection, Schema-based Routing, and Token Limiting

The router and extraction pipelines employ automated model selection and safety checks:

1. **`getModel(name, provider, options)`**:
   - Determines the default provider (`ollama` if `OLLAMA_BASE_URL` is set, otherwise `openai`).
   - Resolves model overrides via `config.MODEL_NAME`, unless `options.ignoreModelOverride` is true.
   - Forces `.chat(modelName)` for OpenAI `o3-mini` models to avoid empty responses on the Responses API.
   - Applies `withUsageTelemetry`.

2. **Schema-Based Model Selection (`selectModelForSchema`)**:
   - In data extraction workflows (`llmExtract.ts`), recursive JSON schemas (containing `$refs` or `$defs`) automatically trigger powerful models like `gpt-4.1`, while flat schemas default to `gpt-4o-mini`.

3. **Token Limiting and Truncation Protection (`trimToTokenLimit`)**:
   - Uses `@dqbd/tiktoken` to bound input text against model context windows while guarding against event loop blockage on multi-megabyte payloads via pre-character limiting (`MAX_CHARS_PER_TOKEN = 5`).
   - Detects incomplete JSON outputs (`isTruncatedJson`) when responses hit token output limits.

Sources: [apps/api/src/lib/generic-ai.ts:152-170](), [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts:38-75, 172-222]()

---

## Usage Telemetry and OpenTelemetry Integration

The `aiTelemetry` utility registers OpenTelemetry tracing on AI SDK calls when enabled, capturing granular token metrics and custom metadata spans without global polluting.

**Telemetry Execution Flow**

```mermaid
sequenceDiagram
    participant Caller as Caller / Transformer
    participant AIClient as AI SDK generateText / generateObject
    participant Telemetry as aiTelemetry() / LegacyOpenTelemetry
    participant OTEL as OpenTelemetry Tracer

    Caller->>AIClient: Invoke call with telemetry options (isEnabled, metadata)
    AIClient->>Telemetry: Initialize span via callTracer
    Telemetry->>OTEL: Start span with attributes (ai.telemetry.metadata.*)
    AIClient-->>Telemetry: Completion response with usage (inputTokens, outputTokens)
    Telemetry->>OTEL: Record usage attributes (withLegacyUsageNames: promptTokens, completionTokens)
    Telemetry-->>Caller: Return result
```

- **Metadata Stamping**: Automatically injects team IDs, feature tags (e.g., `feature: "branding"` or `feature: "extract"`), and scrape IDs into OpenTelemetry span attributes (`ai.telemetry.metadata.*`).
- **Zero Data Retention (ZDR)**: Automatically disables telemetry collection (`isEnabled: false`) when zero data retention is active for the team or request.

Sources: [apps/api/src/lib/ai-telemetry.ts:1-77](), [apps/api/src/__tests__/lib/branding/llm-telemetry.test.ts:46-87]()

---

## Model Pricing and Cost Management

The platform maintains model pricing dictionaries and calculators to track inference expenditure across modules (extraction, branding, deterministic JSON generation, tool intent):

- **Pricing Table (`modelPrices`)**: Maps model identifiers to input/output cost per token, maximum input/output tokens, and capability flags.
- **Cost Tracking (`CostTracking`)**: Accumulates costs per call and attaches metadata regarding module and role (e.g., `module: "deterministic-json", role: "codegen"`).

Sources: [apps/api/src/lib/extract/usage/model-prices.ts:1-117](), [apps/api/src/lib/deterministicJson/llm/client.ts:19-46]()

---

# Page: Extract Service

# Extract Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v0/crawl.ts](apps/api/src/controllers/v0/crawl.ts)
- [apps/api/src/controllers/v0/scrape.ts](apps/api/src/controllers/v0/scrape.ts)
- [apps/api/src/controllers/v0/search.ts](apps/api/src/controllers/v0/search.ts)
- [apps/api/src/controllers/v1/extract.ts](apps/api/src/controllers/v1/extract.ts)
- [apps/api/src/controllers/v1/search.ts](apps/api/src/controllers/v1/search.ts)
- [apps/api/src/controllers/v2/extract.ts](apps/api/src/controllers/v2/extract.ts)
- [apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.test.ts](apps/api/src/lib/extract/fire-0/completions/analyzeSchemaAndPrompt-f0.test.ts)
- [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts](apps/api/src/lib/extract/fire-0/llmExtract-f0.ts)
- [apps/api/src/lib/permissions.ts](apps/api/src/lib/permissions.ts)

</details>



The Extract Service is an LLM-powered structured data extraction system that scrapes web pages and extracts data conforming to a user-provided JSON schema. It accepts one or more URLs, optionally discovers additional URLs through web search or sitemaps, scrapes their content, and uses an AI model to extract structured information matching the specified schema.

For general scraping without LLM extraction, see [Scrape Endpoints](#4.2). For web search functionality, see [Search Endpoints](#4.6). For multi-page crawling, see [Crawl Endpoints](#4.3).

---

## Architecture Overview

The Extract Service operates as an asynchronous job processing system with request validation, queuing, document scraping, and LLM-based extraction. It manages operational job access via Bigtable and falls back to Redis or Google Cloud Storage (GCS) for terminal job results.

### Title: Extract Service Architecture and Data Flow
```mermaid
graph TB
    subgraph "API_Layer"
        ExtractStatusV1["extractStatusController<br/>(apps/api/src/controllers/v1/extract-status.ts)"]
        ExtractStatusV2["extractStatusController<br/>(apps/api/src/controllers/v2/extract-status.ts)"]
        OperationalAccess["getExtractJobAccess<br/>(apps/api/src/lib/operational-job-access.ts)"]
        ExtractControllerV1["extractController<br/>(apps/api/src/controllers/v1/extract.ts)"]
        ExtractControllerV2["extractController<br/>(apps/api/src/controllers/v2/extract.ts)"]
    end
    
    subgraph "Storage_and_State_Layer"
        RedisExtract["getExtract / saveExtract<br/>(apps/api/src/lib/extract/extract-redis.ts)"]
        GCSJobs["getJobFromGCS<br/>(apps/api/src/lib/gcs-jobs.ts)"]
        ChangeTracking["changeTrackingGetLastScrape<br/>(apps/api/src/lib/change-tracking-store.ts)"]
    end
    
    subgraph "Extraction_Pipeline_Fire_0"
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
    ExtractControllerV1 --> LLMExtractF0
    ExtractControllerV2 --> LLMExtractF0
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
- [apps/api/src/controllers/v1/extract.ts:41-118]()
- [apps/api/src/controllers/v2/extract.ts:38-75]()

---

## Request Flow and Schema Normalization

Extract status checks and result retrieval use multi-tier lookups to verify permissions and fetch output data. Requests pass through validation checks including Zero Data Retention (ZDR) configuration `[apps/api/src/controllers/v1/extract.ts:124-130]`, IP whitelist verification `[apps/api/src/lib/permissions.ts:59-70]`, and threat protection policy evaluation `[apps/api/src/controllers/v1/extract.ts:195-200]`.

### Title: Extract Status Resolution Flow
```mermaid
graph TB
    subgraph "Incoming_Request"
        Req["extractStatusController<br/>(apps/api/src/controllers/v1/extract-status.ts)"]
    end

    subgraph "Authorization_and_Access"
        DBAuth{"config.USE_DB_AUTHENTICATION"}
        CheckAccess["getExtractJobAccess<br/>(apps/api/src/lib/operational-job-access.ts)"]
    end

    subgraph "Result_Resolution"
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
- [apps/api/src/controllers/v1/extract.ts:124-200]()
- [apps/api/src/lib/permissions.ts:59-70]()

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
1. Recursively normalizing nested `$defs`, `anyOf`, `oneOf`, and `allOf` entries [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:46-73]().
2. Enforcing `additionalProperties: false` and ensuring all object properties are declared in `required` when `type: "object"` [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:74-85]().

### Token Trimming (`trimToTokenLimit_F0`)
To prevent event loop blocking on large inputs, `trimToTokenLimit_F0` implements a multi-stage clipping mechanism:
- **Character Bounding**: Slices inputs exceeding `maxTokens * MAX_CHARS_PER_TOKEN` (where `MAX_CHARS_PER_TOKEN = 5`) before encoding [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:109-119]().
- **Tiktoken Encoding**: Encodes the candidate string using `@dqbd/tiktoken` and truncates token arrays exceeding budget limits [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:121-158]().

Sources:
- [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:35-176]()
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

- [apps/api/src/controllers/v2/__tests__/agent-status.test.ts](apps/api/src/controllers/v2/__tests__/agent-status.test.ts)
- [apps/api/src/controllers/v2/__tests__/agent-zdr-passthrough.test.ts](apps/api/src/controllers/v2/__tests__/agent-zdr-passthrough.test.ts)
- [apps/api/src/controllers/v2/__tests__/extract-status-agent.test.ts](apps/api/src/controllers/v2/__tests__/extract-status-agent.test.ts)
- [apps/api/src/controllers/v2/agent-status.ts](apps/api/src/controllers/v2/agent-status.ts)
- [apps/api/src/controllers/v2/extract-status.ts](apps/api/src/controllers/v2/extract-status.ts)
- [apps/api/src/lib/extract-v3-status.ts](apps/api/src/lib/extract-v3-status.ts)
- [apps/api/src/lib/mcp-action-log-config.ts](apps/api/src/lib/mcp-action-log-config.ts)
- [apps/api/src/lib/operational-job-access.test.ts](apps/api/src/lib/operational-job-access.test.ts)
- [apps/api/src/lib/operational-job-access.ts](apps/api/src/lib/operational-job-access.ts)
- [apps/api/src/lib/scrape-interact/browser-agent.ts](apps/api/src/lib/scrape-interact/browser-agent.ts)
- [apps/api/src/scraper/scrapeURL/transformers/query.ts](apps/api/src/scraper/scrapeURL/transformers/query.ts)
- [apps/api/src/services/agent-sponsor.ts](apps/api/src/services/agent-sponsor.ts)
- [apps/api/src/services/monitoring/search/tuning.ts](apps/api/src/services/monitoring/search/tuning.ts)

</details>



## Purpose and Scope

The Agent System in Firecrawl provides autonomous research, intelligent data extraction, and multi-step web navigation capabilities. It leverages Large Language Models (LLMs) to make decisions about searching, clicking, and extracting data based on natural language prompts through an asynchronous job interface.

The system is comprised of several core subsystems:
1.  **Agent Endpoint & Interop** (`/v2/agent`): Initiates autonomous execution loops where models interleave reasoning, search, and scraping steps, communicating via interop secrets (`AGENT_INTEROP_SECRET`) [apps/api/src/lib/extract-v3-status.ts:101-107]().
2.  **Spark Models and Effort Levels**: Specialized model variants (`spark-1-pro`, `spark-1-mini`, `spark-2`) [apps/api/src/lib/extract-v3-status.ts:15](), configurable reasoning effort levels [apps/api/src/lib/extract-v3-status.ts:16](), and client compatibility normalization [apps/api/src/controllers/v2/agent-status.ts:33-48]().
3.  **Agent Status, Cancellation, and ZDR**: Management APIs for monitoring progress, Bigtable operational job access validation [apps/api/src/lib/operational-job-access.ts:61-66](), and Zero Data Retention expiration handling [apps/api/src/controllers/v2/agent-status.ts:111-118]().
4.  **Agent Hints Middleware**: Express middleware that evaluates response contexts and provides contextual suggestions (`agent_hints`) for client agents [apps/api/src/middlewares/agent-hints.ts:19-87]().
5.  **Deep Research & LLMs.txt**: Internal iterative research pipelines and document structure generation.

---

## Agent Endpoint & Interleaved Thinking

The `/v2/agent` endpoint serves as the entry point for autonomous research tasks. It coordinates request validation, threat checks, credit consumption, and dispatches the task to the external agent service (`EXTRACT_V3_BETA_URL`) [apps/api/src/lib/extract-v3-status.ts:90-96]() using `AGENT_INTEROP_SECRET` for bearer authentication [apps/api/src/lib/extract-v3-status.ts:103-105]().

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
        NL3["Dispatch to Agent Worker with AGENT_INTEROP_SECRET"] --> E
    end
```
Sources: [apps/api/src/controllers/v2/agent.ts:23-203](), [apps/api/src/lib/extract-v3-status.ts:101-107]()

### Interleaved Thinking Mechanism
During execution, the agent engine alternates between thought generation, tool invocation (such as searching or scraping), and state evaluation. This interleaved thinking process allows the agent to dynamically adapt its navigation strategy based on intermediate page content or errors.

Sources: [apps/api/src/controllers/v2/agent.ts:160-184]()

---

## Spark Models, Effort Levels, and SDK Interop

Firecrawl uses specialized model presets referred to as "Spark models" to optimize task routing and execution cost.

### Supported Spark Models
-   `spark-1-pro`: Optimized for complex reasoning, multi-step tasks, and high-accuracy extraction [apps/api/src/controllers/v2/agent-status.ts:120]().
-   `spark-1-mini`: A faster, cost-effective preset for lightweight research tasks [apps/api/src/controllers/v2/__tests__/agent-status.test.ts:88]().
-   `spark-2`: Advanced reasoning engine supporting configurable execution effort [apps/api/src/controllers/v2/__tests__/agent-status.test.ts:133-143]().

### SDK Compatibility and Effort Normalization
Older Python SDK clients (such as versions prior to `4.37.1`) validate model literals using Pydantic and do not recognize newer model identifiers like `spark-2`. The `agentStatusController` inspects the client origin using `isIncompatiblePythonSdkOrigin` and automatically normalizes model identifiers to `spark-1-pro` for incompatible legacy clients to prevent deserialization crashes [apps/api/src/controllers/v2/agent-status.ts:33-48](), [apps/api/src/controllers/v2/agent-status.ts:131-137]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        S1["agentStatusController(req, res)"] --> S2["getAgentJobAccess(jobId, teamId)"]
        S2 --> S3["getExtractV3AgentStatus(jobId)"]
        S3 --> S4["isIncompatiblePythonSdkOrigin(access.clientOrigin)"]
        S4 -- "Yes" --> S5["Normalize Model to spark-1-pro"]
        S4 -- "No" --> S6["Retain True Model spark-2"]
    end
    subgraph "Natural Language Space"
        NL1["Check Job Status"] --> S1
        NL2["Detect Legacy Python SDK"] --> S4
        NL3["Prevent Client Deserialization Crash"] --> S5
    end
```
Sources: [apps/api/src/controllers/v2/agent-status.ts:33-48](), [apps/api/src/controllers/v2/agent-status.ts:78-137]()

---

## Status, Cancellation, and Zero Data Retention

Job tracking, operational validation, and lifecycle states are managed securely across services.

### Status and Metadata Retrieval
`agentStatusController` validates operational job access via `getAgentJobAccess` and queries upstream agent states through `getExtractV3AgentStatus` [apps/api/src/controllers/v2/agent-status.ts:78-109](). Upstream failures are managed with retry logic for 502/503/504 responses and mapped to standardized retryable headers [apps/api/src/lib/extract-v3-status.ts:46-60](), [apps/api/src/lib/extract-v3-status.ts:193-202]().

### Zero Data Retention (ZDR) Enforcement
When a run operates under zero data retention policies and its retention period elapses, upstream services return a `410` status with code `zdr_expired` [apps/api/src/lib/extract-v3-status.ts:178-191](). The API layer captures this via `ExtractV3AgentStatusError` and responds with HTTP `410` and `zdr_expired` [apps/api/src/controllers/v2/agent-status.ts:112-118]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        CS["extractStatusController() / agentStatusController()"] --> GE["getExtractV3AgentStatus()"]
        GE --> UP["Fetch EXTRACT_V3_BETA_URL"]
        UP -- "410 zdr_expired" --> EX["Throw ExtractV3AgentStatusError(410, zdr_expired)"]
        EX --> API["Return HTTP 410 to Client"]
    end
    subgraph "Natural Language Space"
        NL1["Poll Job Status"] --> CS
        NL2["Detect Expired ZDR Data"] --> EX
        NL3["Purge & Return 410 Gone"] --> API
    end
```
Sources: [apps/api/src/controllers/v2/agent-status.ts:112-118](), [apps/api/src/lib/extract-v3-status.ts:178-191]()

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
-   **Bigtable**: Maintains operational job access records (`readApiJobAccess`) required to authorize status lookups and track TTL bounds [apps/api/src/lib/operational-job-access.ts:25-47]().

Sources: [apps/api/src/lib/deep-research/deep-research-redis.ts:6-25](), [apps/api/src/controllers/v2/agent-list.ts:161-176](), [apps/api/src/lib/operational-job-access.ts:25-47]()

---

# Page: Deep Research and LLMs.txt Generation

# Deep Research and LLMs.txt Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/labs.routes.test.ts](apps/api/src/__tests__/routes/labs.routes.test.ts)
- [apps/api/src/__tests__/routes/research-keyless.routes.test.ts](apps/api/src/__tests__/routes/research-keyless.routes.test.ts)
- [apps/api/src/__tests__/routes/research-paper-id.routes.test.ts](apps/api/src/__tests__/routes/research-paper-id.routes.test.ts)
- [apps/api/src/__tests__/routes/research-proteins.routes.test.ts](apps/api/src/__tests__/routes/research-proteins.routes.test.ts)
- [apps/api/src/__tests__/snips/v2/gov.test.ts](apps/api/src/__tests__/snips/v2/gov.test.ts)
- [apps/api/src/__tests__/snips/v2/research.test.ts](apps/api/src/__tests__/snips/v2/research.test.ts)
- [apps/api/src/controllers/v2/__tests__/gov-search.test.ts](apps/api/src/controllers/v2/__tests__/gov-search.test.ts)
- [apps/api/src/controllers/v2/__tests__/research-proxy-us-only.test.ts](apps/api/src/controllers/v2/__tests__/research-proxy-us-only.test.ts)
- [apps/api/src/controllers/v2/__tests__/research-timeouts.test.ts](apps/api/src/controllers/v2/__tests__/research-timeouts.test.ts)
- [apps/api/src/controllers/v2/research-proxy.ts](apps/api/src/controllers/v2/research-proxy.ts)
- [apps/api/src/lib/research-keyless.ts](apps/api/src/lib/research-keyless.ts)
- [apps/api/src/lib/research-upstream.ts](apps/api/src/lib/research-upstream.ts)
- [apps/api/src/routes/labs.ts](apps/api/src/routes/labs.ts)
- [apps/api/src/search/gov.test.ts](apps/api/src/search/gov.test.ts)
- [apps/api/src/search/gov.ts](apps/api/src/search/gov.ts)
- [apps/api/src/search/operators.ts](apps/api/src/search/operators.ts)

</details>



This wiki page documents Firecrawl's deep research service, research manager, research proxy, keyless research validation, labs routes proxy, and automated `llms.txt` generation pipelines.

---

## 1. Deep Research Service and Research Manager

Deep research requests are initiated via the v1 endpoint controller, which validates request parameters, performs zero-data retention (ZDR) checks, records job requests, and pushes tasks into the BullMQ deep research queue [apps/api/src/controllers/v1/deep-research.ts:84-144]().

Title: Deep Research Controller Flow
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
Sources: [apps/api/src/controllers/v1/deep-research.ts:84-144](), [apps/api/src/lib/deep-research/deep-research-service.ts:28-464]()

The core execution happens inside `performDeepResearch`, which coordinates the `ResearchStateManager` and `ResearchLLMService` [apps/api/src/lib/deep-research/deep-research-service.ts:28-50](). 

1. **Depth and Time Limits**: Iterates up to `maxDepth` while tracking elapsed time against `timeLimit` [apps/api/src/lib/deep-research/deep-research-service.ts:54-79]().
2. **Query Generation**: Generates targeted search queries via `ResearchLLMService.generateSearchQueries` based on current findings [apps/api/src/lib/deep-research/research-manager.ts:154-216]().
3. **Parallel Scrapes**: Executes parallel searches and document scrapes via `searchAndScrapeSearchResult` [apps/api/src/lib/deep-research/deep-research-service.ts:134-164]().
4. **Findings & Summaries**: Tracks seen URLs, records findings, and updates state in Redis [apps/api/src/lib/deep-research/research-manager.ts:24-149]().

Sources: [apps/api/src/lib/deep-research/deep-research-service.ts:28-208](), [apps/api/src/lib/deep-research/research-manager.ts:24-216]()

---

## 2. Research Proxy and Upstream Routing

The research proxy controller (`apps/api/src/controllers/v2/research-proxy.ts`) exposes specialized search services (developer search, government search, academic papers, and protein lookups) [apps/api/src/controllers/v2/research-proxy.ts:1-230](), [apps/api/src/lib/research-upstream.ts:30-160]().

- **Validation Zod Schemas**: Uses strict Zod schemas like `developerSearchSchema`, `govSearchSchema`, `searchPapersSchema`, and `proteinLookupSchema` to sanitize query parameters [apps/api/src/controllers/v2/research-proxy.ts:87-230]().
- **Upstream Communication**: Relays requests to upstream search infrastructure via `fetchResearchUpstream`, `fetchGovUpstream`, and `fetchWebSearchUpstream` using `undici` agent dispatchers with strict timeouts [apps/api/src/lib/research-upstream.ts:1-160]().
- **US-Only Processing**: Validates US-only enforcement flags (`isUsOnly`) and handles upstream refusals via `usOnlyUpstreamRefusalError` [apps/api/src/controllers/v2/research-proxy.ts:9-12](), [apps/api/src/lib/research-upstream.ts:51-83]().

Sources: [apps/api/src/controllers/v2/research-proxy.ts:1-230](), [apps/api/src/lib/research-upstream.ts:1-160]()

---

## 3. Keyless Research and Abuse Prevention

Firecrawl supports unauthenticated keyless usage across allowlisted endpoints, governed by per-operation flags and daily rate limits [apps/api/src/lib/research-keyless.ts:1-25](), [apps/api/src/lib/keyless.ts:1-625]().

- **Operation Parsing**: `researchKeylessOperation` classifies request paths into `search`, `inspect`, `read`, or `similar` operations [apps/api/src/lib/research-keyless.ts:4-17]().
- **Disabling Operations**: `isResearchKeylessDisabled` checks `config.RESEARCH_KEYLESS_DISABLED` to determine if keyless access is permitted for specific research routes [apps/api/src/lib/research-keyless.ts:19-25]().

Title: Keyless Research Operation Gate
```mermaid
graph TD
    Req["Incoming Request /v2/search/research/*"] --> Parse["researchKeylessOperation"]
    Parse --> CheckDisabled["isResearchKeylessDisabled"]
    CheckDisabled -->|Disabled| Refusal401["Return 401 API Key Required"]
    CheckDisabled -->|Allowed| RateLimit["Charge Keyless Credits & IP Limit"]
    RateLimit -->|Exceeded| Refusal429["Return 429 Rate Limit Exceeded"]
    RateLimit -->|Pass| Proxy["Execute Upstream Research Proxy"]
```
Sources: [apps/api/src/lib/research-keyless.ts:1-25](), [apps/api/src/__tests__/routes/research-keyless.routes.test.ts:1-118]()

---

## 4. Labs Routes Proxy

The labs router (`apps/api/src/routes/labs.ts`) proxies hosted vector index searches, provider packs, and configurations to the Labs Search service [apps/api/src/routes/labs.ts:1-238]().

- **Authentication & Flags**: Requires `RateLimiterMode.Labs` and validates `authedReq.acuc?.flags?.labsSearch` [apps/api/src/routes/labs.ts:95-97]().
- **US-Only Enforcement**: Blocks labs search requests for teams restricted to US-only processing (`isUsOnly`) [apps/api/src/routes/labs.ts:99-107]().
- **Forwarding Header Injection**: Injects `x-labs-search-secret`, `x-labs-search-team-id`, and caller API keys into upstream undici requests [apps/api/src/routes/labs.ts:49-71]().

Sources: [apps/api/src/routes/labs.ts:1-238](), [apps/api/src/__tests__/routes/labs.routes.test.ts:1-159]()

---

## 5. LLMs.txt Generation Service

The automated `llms.txt` generation pipeline generates standardized `llms.txt` and `llms-full.txt` files for any target URL [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:68-162]().

### Generation Workflow

1. **Cache Inspection**: Checks Supabase / Redis cache for existing generations, respecting org-scoped blocklists (`hasOrgScopedBlocklist`) [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:94-106]().
2. **URL Mapping**: Discovers site URLs via `getMapResults` up to `effectiveMaxUrls` [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:142-151]().
3. **Batch Scraping & LLM Description**: Scrapes documents in batches of 10 (`scrapeDocument`) and generates concise page descriptions using `generateCompletions` with `descriptionSchema` [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:163-202]().
4. **Formatting & Caching**: Assembles markdown output, strips page separators for full text, and persists results [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:36-66]().

Title: LLMs.txt Generation Pipeline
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
Sources: [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:68-202](), [apps/api/src/controllers/v1/generate-llmstxt.ts:28-85]()

---

## 6. Natural Language to Code Entity Mapping

Title: Natural Language to Code Entity Space Bridge
```mermaid
graph LR
    NL1["Deep Research Execution"] --> CE1["performDeepResearch<br/>apps/api/src/lib/deep-research/deep-research-service.ts"]
    NL2["Research State Management"] --> CE2["ResearchStateManager<br/>apps/api/src/lib/deep-research/research-manager.ts"]
    NL3["Research Proxy Routes"] --> CE3["createResearchRouter<br/>apps/api/src/controllers/v2/research-proxy.ts"]
    NL4["Keyless Operation Check"] --> CE4["isResearchKeylessDisabled<br/>apps/api/src/lib/research-keyless.ts"]
    NL5["Labs Search Proxy"] --> CE5["labsRouter<br/>apps/api/src/routes/labs.ts"]
    NL6["LLMs.txt Generation"] --> CE6["performGenerateLlmsTxt<br/>apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts"]
```
Sources: [apps/api/src/lib/deep-research/deep-research-service.ts:28](), [apps/api/src/lib/deep-research/research-manager.ts:24](), [apps/api/src/controllers/v2/research-proxy.ts:1](), [apps/api/src/lib/research-keyless.ts:19](), [apps/api/src/routes/labs.ts:146](), [apps/api/src/lib/generate-llmstxt/generate-llmstxt-service.ts:68]()

---

# Page: Search and Map Services

# Search and Map Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/exchange-zero-data-retention.routes.test.ts](apps/api/src/__tests__/routes/exchange-zero-data-retention.routes.test.ts)
- [apps/api/src/search/alexandria.test.ts](apps/api/src/search/alexandria.test.ts)
- [apps/api/src/search/alexandria.ts](apps/api/src/search/alexandria.ts)
- [apps/api/src/search/execute.test.ts](apps/api/src/search/execute.test.ts)
- [apps/api/src/search/execute.ts](apps/api/src/search/execute.ts)
- [apps/api/src/search/skill-cards.test.ts](apps/api/src/search/skill-cards.test.ts)
- [apps/api/src/search/skill-cards.ts](apps/api/src/search/skill-cards.ts)

</details>



This page provides a high-level architectural overview of Firecrawl's web search integration, URL mapping functionality, and tool/data exchange subsystems. These services allow clients to execute web queries, discover structured URLs across target domains, and interact with external tool marketplaces or data-source routing layers. 

For deep technical specifications, refer to the designated child pages:
- [Search Service](#9.1) — Detailed documentation on search providers, safe search filtering, ranking, tool intent inference, skill cards, government/operators, and optional result scraping.
- [Map Service](#9.2) — Deep dive into URL discovery methods (index queries, sitemaps, search results), filtering, and deduplication logic.
- [Alexandria and Exchange](#9.3) — Documentation on the Alexandria tool marketplace (retrieval, access, terms, feedback) and the Exchange data-source routing and billing system.

---

## Search Service Architecture

The search subsystem processes incoming queries through a multi-stage execution pipeline managed by `executeSearch` [apps/api/src/search/execute.ts:191-218](). It coordinates provider selection, dispatches tool and skill discovery via `discoverTools` [apps/api/src/search/alexandria.ts:76-96]() and `discoverSkills` [apps/api/src/search/skill-cards.ts:65-75](), handles category-specific searches, applies threat protection policies, and removes explicit adult content using `removeExplicitResults` [apps/api/src/search/execute.ts:48]().

Title: Search Execution Pipeline
```mermaid
graph TB
    ClientReq["Client Search Request"] --> ExecSearch["executeSearch() in apps/api/src/search/execute.ts"]
    
    subgraph "Catalogue and Tool Discovery"
        ExecSearch --> DiscTools["discoverTools() in apps/api/src/search/alexandria.ts"]
        ExecSearch --> DiscSkills["discoverSkills() in apps/api/src/search/skill-cards.ts"]
    end

    subgraph "Provider Routing and Safety"
        ExecSearch --> WebSERP["search() in apps/api/src/search/v2/index.ts"]
        WebSERP --> ThreatCheck["checkUrlsAgainstThreatPolicy()"]
        ThreatCheck --> SafeSearch["removeExplicitResults() in apps/api/src/search/safe-search.ts"]
    end

    SafeSearch --> FinalResponse["SearchExecuteResult"]
```

Sources: [apps/api/src/search/execute.ts:191-218](), [apps/api/src/search/alexandria.ts:76-96](), [apps/api/src/search/skill-cards.ts:65-75]()

For details on search providers, ranking algorithms, and result scraping options, see [Search Service](#9.1).

---

## Map Service Architecture

The Map service discovers URLs on websites by combining sitemap resolution, search engine results, and queries against the internal index cache. Discovered URLs pass through validation utilities to ensure domain and subdomain adherence, followed by deduplication and ranking against user queries.

Title: Map Discovery and Validation Flow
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
        Dedupe --> Ranker["performCosineSimilarity()"]
    end

    Ranker --> MappedUrls["Filtered & Ranked URL List"]
```

Sources: [apps/api/src/controllers/v1/map.ts:1-100](), [apps/api/src/lib/validateUrl.ts:1-100]()

For details on sitemap parsing, link filtering rules, and deduplication mechanics, see [Map Service](#9.2).

---

## Alexandria and Exchange Subsystems

Firecrawl extends traditional search and mapping by integrating dynamic tool marketplaces and data-source routing. The Alexandria subsystem provides a tool retrieval and access marketplace where agents and search requests can discover specialized tools [apps/api/src/search/alexandria.ts:76-157](). Concurrently, the Exchange subsystem handles data-source routing, policy enforcement (such as zero data retention headers like `x-exchange-zero-data-retention`), and credit tracking for external integrations [apps/api/src/__tests__/routes/exchange-zero-data-retention.routes.test.ts:150-167]().

Sources: [apps/api/src/search/alexandria.ts:76-157](), [apps/api/src/__tests__/routes/exchange-zero-data-retention.routes.test.ts:150-167]()

For details on tool retrieval terms, marketplace feedback, and data-source billing, see [Alexandria and Exchange](#9.3).

---

# Page: Search Service

# Search Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/exchange-zero-data-retention.routes.test.ts](apps/api/src/__tests__/routes/exchange-zero-data-retention.routes.test.ts)
- [apps/api/src/__tests__/snips/v2/gov.test.ts](apps/api/src/__tests__/snips/v2/gov.test.ts)
- [apps/api/src/controllers/v2/__tests__/gov-search.test.ts](apps/api/src/controllers/v2/__tests__/gov-search.test.ts)
- [apps/api/src/lib/research-upstream.ts](apps/api/src/lib/research-upstream.ts)
- [apps/api/src/search/alexandria.test.ts](apps/api/src/search/alexandria.test.ts)
- [apps/api/src/search/alexandria.ts](apps/api/src/search/alexandria.ts)
- [apps/api/src/search/execute.test.ts](apps/api/src/search/execute.test.ts)
- [apps/api/src/search/execute.ts](apps/api/src/search/execute.ts)
- [apps/api/src/search/gov.test.ts](apps/api/src/search/gov.test.ts)
- [apps/api/src/search/gov.ts](apps/api/src/search/gov.ts)
- [apps/api/src/search/operators.ts](apps/api/src/search/operators.ts)
- [apps/api/src/search/skill-cards.test.ts](apps/api/src/search/skill-cards.test.ts)
- [apps/api/src/search/skill-cards.ts](apps/api/src/search/skill-cards.ts)
- [apps/api/src/search/tool-intent.test.ts](apps/api/src/search/tool-intent.test.ts)

</details>



The Search Service is responsible for executing web searches across multiple providers, processing results, handling safe search and threat protection, generating query highlights, tool intent inference, skill cards, government and operators routing, and optionally scraping the content of returned URLs. It serves as the core infrastructure for Firecrawl's search endpoints (`/search` and v2 equivalents), delivering structured data from search engines like Google (via Fire Engine), SearXNG, DuckDuckGo, and specialized domain indices (such as Developer, Gov categories, Alexandria tools, and skill cards).

## Search Execution Flow

The entry point and orchestrator for search execution is `executeSearch` [apps/api/src/search/execute.ts:191-195](). It coordinates query construction, provider selection, security policies (threat protection), result limit buffering, indexed highlights, tool discovery via Alexandria, skill cards, and optional content scraping.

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
        EX_SEARCH --> ALEX["discoverTools (apps/api/src/search/alexandria.ts)"]
        EX_SEARCH --> SKILLS["discoverSkills (apps/api/src/search/skill-cards.ts)"]
        
        SQB --> SEARCH_V2["search (apps/api/src/search/v2/index.ts)"]
        
        SEARCH_V2 --> FE_V2["fire_engine_search_v2 (apps/api/src/search/v2/fireEngine-v2.ts)"]
        SEARCH_V2 --> SX_SEARCH["searxng_search (apps/api/src/search/v2/searxng.ts)"]
        SEARCH_V2 --> DDG_SEARCH["ddgSearch (apps/api/src/search/v2/ddgsearch.ts)"]

        FE_V2 -- "HTTP Request" --> FIRE_ENGINE["Fire Engine Beta Service"]
        ALEX -- "Exchange Request" --> EXCHANGE["Exchange Service /v1/retrieve"]
        SKILLS -- "Exchange Request" --> SKILL_EXCHANGE["Exchange Service /v1/discover/skill-cards"]
        
        EX_SEARCH --> THREAT["checkUrlsAgainstThreatPolicy (apps/api/src/lib/threat-protection/request)"]
        THREAT --> HIGHLIGHTS["runIndexedSearchHighlights (apps/api/src/search/highlights.ts)"]
        
        HIGHLIGHTS --> SHOULD_SCRAPE{{"shouldScrape?"}}
        
        SHOULD_SCRAPE -- "Yes" --> SCRAPE_RES["scrapeSearchResults (apps/api/src/search/scrape.ts)"]
        SCRAPE_RES --> MERGE["mergeScrapedContent (apps/api/src/search/scrape.ts)"]
        MERGE --> FINAL_RES["Final Response"]
        
        SHOULD_SCRAPE -- "No" --> FINAL_RES
    end
```
**Sources:** [apps/api/src/search/execute.ts:80-218](), [apps/api/src/search/alexandria.ts:76-135](), [apps/api/src/search/skill-cards.ts:65-94](), [apps/api/src/search/highlights.ts:199-216]()

---

## Search Providers and Tiered Fallback

Firecrawl implements a hierarchical provider fallback system configured through environment variables. The system attempts to query the most advanced provider available before falling back to simpler open-source or public alternatives.

| Provider | Configuration Key | Function / Module | Description |
| :--- | :--- | :--- | :--- |
| **Fire Engine** | `FIRE_ENGINE_BETA_URL` | `fire_engine_search_v2` [apps/api/src/search/v2/fireEngine-v2.ts]() | High-performance enterprise search engine supporting structured types (`web`, `news`, `images`). |
| **SearXNG** | `SEARXNG_ENDPOINT` | `searxng_search` [apps/api/src/search/v2/searxng.ts]() | Privacy-respecting metasearch aggregator. |
| **Developer Category** | `RESEARCH_PROXY_URL` | `searchDeveloperCategory` [apps/api/src/search/developer.ts]() | Specialized index for code repositories, READMEs, and technical documentation. |
| **Gov Category** | `RESEARCH_PROXY_URL` | `searchGovCategory` [apps/api/src/search/gov.ts]() | Specialized index for government records and policy data. |
| **Alexandria Tools** | `FIRE_EXCHANGE_URL` | `discoverTools` [apps/api/src/search/alexandria.ts:76-135]() | Catalogue discovery for structured tools and MCP connectors via Exchange. |
| **Skill Cards** | `FIRE_EXCHANGE_URL` | `discoverSkills` [apps/api/src/search/skill-cards.ts:65-127]() | Discovery of short skill cards matching search intent. |
| **DuckDuckGo** | None (Default) | `ddgSearch` [apps/api/src/search/v2/ddgsearch.ts]() | Fallback web scraper/search provider when primary APIs are unconfigured or fail. |

### Fire Engine V2 Integration
The `fire_engine_search_v2` function constructs a JSON payload containing query parameters, enterprise flags, domains, and search result types, communicating directly with `${config.FIRE_ENGINE_BETA_URL}/v2/search`. It utilizes retry strategies to handle transient network partitions or gateway rate limits.

### Developer and Gov Categories
When categories such as `developer` or `gov` are requested, the service bypasses the general web SERP and queries specialized upstream endpoints using `searchDeveloperCategory` [apps/api/src/search/execute.ts:41]() or `searchGovCategory` [apps/api/src/search/execute.ts:44-47](). Government searches can also be dynamically routed via `searchGovIfRouted` [apps/api/src/search/gov.ts:134-197]() when `GOV_ROUTING_ENABLED` is active [apps/api/src/search/gov.ts:139](). Results are mapped to standard `WebSearchResult` structures and logged via the research ledger.

**Sources:** [apps/api/src/search/execute.ts:41-47](), [apps/api/src/search/alexandria.ts:76-135](), [apps/api/src/search/gov.ts:67-197]()

---

## Safe Search and Threat Protection

Security policies and safe search filters are enforced immediately after provider responses are retrieved and prior to result slicing or content scraping.

1. **Threat Protection Filtering:** URLs across web, news, and image results are evaluated against the team's `ThreatProtectionPolicy` using `checkUrlsAgainstThreatPolicy` [apps/api/src/search/execute.ts:63](). Blocked domains or malicious payloads are pruned entirely.
2. **Safe Search Filtering:** Explicit content is removed using `removeExplicitResults` [apps/api/src/search/safe-search.ts](), respecting safe-search flags and whether safe mode was bypassed at the controller level (`context.safeModeBypassed`) [apps/api/src/search/execute.ts:114]().

**Sources:** [apps/api/src/search/execute.ts:48-64](), [apps/api/src/search/execute.ts:114]()

---

## Tool Intent Inference and Skill Cards

Firecrawl integrates advanced tool discovery and skill card extraction via the Alexandria and Exchange subsystems, allowing AI agents and search queries to discover executable tools and specialized capabilities.

### Tool Discovery (`discoverTools`)
Managed via `discoverTools` [apps/api/src/search/alexandria.ts:76-135](), tool discovery queries the Exchange service (`/v1/retrieve`) for capabilities matching the search query, URLs, or inferred intents [apps/api/src/search/alexandria.ts:113](). It supports compact, summary, and full detail tiers (`toolDetail`) [apps/api/src/search/alexandria.ts:79](), handles US-only provider restrictions (`usOnlyExcluded`) [apps/api/src/search/alexandria.ts:18](), and enforces zero data retention headers when requested by the team configuration [apps/api/src/search/alexandria.ts:121]().

### Tool Intent Inference (`inferToolIntent`)
When `inferToolQuery` or `autoTools` are enabled, `inferToolIntent` [apps/api/src/search/execute.ts:16-18]() evaluates the user query, generating rewritten tool queries and domain restrictions to supplement raw-query tool matching. Discovered tools are ordered via Reciprocal Rank Fusion (`fuseRankings`) [apps/api/src/search/execute.ts:173-189]() and filtered against fit thresholds (`FUSED_FIT_THRESHOLD`) [apps/api/src/search/execute.ts:15]().

### Skill Cards (`discoverSkills`)
Managed via `discoverSkills` [apps/api/src/search/skill-cards.ts:65-127](), skill card discovery queries `/v1/discover/skill-cards` [apps/api/src/search/skill-cards.ts:87]() with a strict timeout (`SKILLS_DISCOVERY_TIMEOUT_MS = 3000`) [apps/api/src/search/skill-cards.ts:9]() to ensure slow catalogue lookups never block the main search pipeline. It parses official and provider skill cards, discarding malformed items while keeping valid results operational [apps/api/src/search/skill-cards.ts:111-122]().

**Sources:** [apps/api/src/search/alexandria.ts:76-157](), [apps/api/src/search/skill-cards.ts:1-127](), [apps/api/src/search/execute.ts:140-189]()

---

## Query Operators and Ranking

Firecrawl supports advanced search operators and syntax planning via `operators.ts` [apps/api/src/search/operators.ts]().
- **Operator Matching:** `matchesQueryOperators` and `usesSearchSyntax` detect structured query syntax (such as `site:`, `filetype:`, and logical operators) [apps/api/src/search/execute.ts:50-54]().
- **Query Planning:** `planOperatorQuery` restructures search queries to optimize retrieval against underlying provider constraints.
- **Ranking:** Tool and search results are ranked using combining algorithms, such as Reciprocal Rank Fusion (RRF) with constant $K=60$ [apps/api/src/search/execute.ts:167](), blending semantic similarity with exact domain matches.

**Sources:** [apps/api/src/search/execute.ts:50-54](), [apps/api/src/search/execute.ts:167-189]()

---

## Search Highlights

Firecrawl supports query-relevant search highlights to replace or enhance raw provider snippets with summarized markdown extracted directly from indexed web pages.

### Indexed Highlights Pipeline
Managed via `runIndexedSearchHighlights` [apps/api/src/search/highlights.ts:199-208](), the process follows these steps:
1. **Environment Validation:** Checks if index DB, GCS index bucket, and highlight model service URL are present via `highlightsEnvReady` [apps/api/src/search/highlights.ts:26-30]().
2. **Cache Lookup:** Resolves target URLs to recent successful index objects via index lookup helpers.
3. **Batch Generation:** Submits lightweight index references and the search query to the Stage 1 model service endpoint.
4. **Application:** Replaces standard descriptions/snippets with high-relevance highlights when operating in `apply` mode.

**Sources:** [apps/api/src/search/highlights.ts:1-223]()

---

## Optional Scraping and Result Merging

When search options include `scrapeOptions`, Firecrawl executes an integrated scrape over the resulting URLs.

- **Item Selection:** `getItemsToScrape` determines which search results require scraping based on user limits and configuration [apps/api/src/search/execute.ts:36]().
- **Scrape Execution:** `scrapeSearchResults` executes the scraper pipeline against the target URLs [apps/api/src/search/execute.ts:37]().
- **Content Merging:** `mergeScrapedContent` injects scraped markdown, metadata, and extracted data back into the final search response [apps/api/src/search/execute.ts:38]().
- **Credit Computation:** Total billing is calculated as the sum of search queries, threat protection scan fees, and scrape credit consumption [apps/api/src/search/execute.ts:39]().

**Sources:** [apps/api/src/search/execute.ts:35-40]()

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
        +CategoryOption[] categories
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
        +boolean shouldScrape
    }

    class WebSearchResult {
        +string url
        +string title
        +string description
        +string category
        +number position
    }

    class ToolDiscovery {
        +DiscoveredTool[] items
        +string warning
        +number usOnlyExcluded
        +boolean unavailable
    }

    class SkillDiscovery {
        +SkillCard[] skills
        +boolean succeeded
    }

    SearchOptions --* executeSearch : "passes options"
    SearchContext --* executeSearch : "passes context"
    executeSearch ..> SearchExecuteResult : "resolves"
    executeSearch ..> ToolDiscovery : "discovers tools via alexandria"
    executeSearch ..> SkillDiscovery : "discovers skills via exchange"
    SearchExecuteResult "1" *-- "1" SearchV2Response : contains
    SearchV2Response "1" *-- "many" WebSearchResult : web/news/images
```
**Sources:** [apps/api/src/search/execute.ts:70-138](), [apps/api/src/search/alexandria.ts:14-23](), [apps/api/src/search/skill-cards.ts:36-40]()

---

# Page: Map Service

# Map Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v2/map.ts](apps/api/src/controllers/v2/map.ts)
- [apps/api/src/controllers/v2/parse.ts](apps/api/src/controllers/v2/parse.ts)
- [apps/api/src/lib/gcs-jobs.test.ts](apps/api/src/lib/gcs-jobs.test.ts)
- [apps/api/src/lib/gcs-jobs.ts](apps/api/src/lib/gcs-jobs.ts)
- [apps/api/src/lib/reserved-capacity.ts](apps/api/src/lib/reserved-capacity.ts)
- [apps/api/src/lib/zdr-queue.test.ts](apps/api/src/lib/zdr-queue.test.ts)
- [apps/api/src/lib/zdr-queue.ts](apps/api/src/lib/zdr-queue.ts)
- [apps/api/src/lib/zdrcleaner.test.ts](apps/api/src/lib/zdrcleaner.test.ts)
- [apps/api/src/lib/zdrcleaner.ts](apps/api/src/lib/zdrcleaner.ts)
- [apps/api/src/scraper/scrapeURL/engines/index/index.ts](apps/api/src/scraper/scrapeURL/engines/index/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFBackgroundRefresh.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFBackgroundRefresh.test.ts)
- [apps/api/src/services/index.ts](apps/api/src/services/index.ts)
- [apps/api/src/services/indexing/index-worker.ts](apps/api/src/services/indexing/index-worker.ts)
- [apps/api/src/services/logging/log_job.test.ts](apps/api/src/services/logging/log_job.test.ts)
- [apps/api/src/services/zdr-worker.ts](apps/api/src/services/zdr-worker.ts)

</details>



## Purpose and Scope

The Map Service provides URL discovery functionality for websites. Given a target URL, it returns a list of discovered URLs on the same domain using multiple discovery strategies. This service is used to quickly map out a website's structure without performing full scrapes.

For multi-page crawling that scrapes content from discovered URLs, see [7. Web Crawler System](). For single URL scraping, see [4.2. Scrape Endpoints]().

**Sources:** [apps/api/src/controllers/v2/map.ts:32-205](), [apps/api/src/lib/map-utils.ts:82-119]()

## Architecture Overview

The Map Service combines multiple complementary URL discovery strategies to build a comprehensive list of URLs for a target domain, orchestrated via `mapController` and `getMapResults`.

Title: Map Service Request and Discovery Flow
```mermaid
graph TB
    Client["API Client"]
    MapCtrl["mapController<br/>(apps/api/src/controllers/v2/map.ts)"]
    GetMapResults["getMapResults<br/>(apps/api/src/lib/map-utils.ts)"]
    Avgrab["resolveViaAvgrab<br/>(apps/api/src/lib/avgrab-resolve.ts)"]
    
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
    MapCtrl -->|Early Return| Avgrab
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

**Sources:** [apps/api/src/controllers/v2/map.ts:32-205](), [apps/api/src/lib/map-utils.ts:82-361]()

## URL Discovery Strategies

### Index Cache Strategy

The index cache strategy queries the indexing service for previously scraped URLs matching the target domain or URL prefix using `queryIndexAtDomainSplitLevelWithMeta` and `queryIndexAtSplitLevelWithMeta` [apps/api/src/services/index.ts:1-12]().

Title: Index Cache Query Flow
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

**Sources:** [apps/api/src/lib/map-utils.ts:53-80](), [apps/api/src/services/index.ts:1-12]()

### Fire Engine Search Strategy

Fire Engine search uses a search engine API to discover URLs through web search queries. Results are limited by `maxFireEngineResults` (default `MAX_FIRE_ENGINE_RESULTS` = 100 in v2) [apps/api/src/lib/map-utils.ts:28-29]().

| Parameter | Query Format |
|-----------|--------------|
| `search` + `allowExternalLinks` | `"${search} ${urlWithoutWww}"` [apps/api/src/lib/map-utils.ts:210-211]() |
| `search` only | `"${search} site:${urlWithoutWww}"` [apps/api/src/lib/map-utils.ts:212-213]() |
| no search | `"site:${url}"` [apps/api/src/lib/map-utils.ts:214-214]() |

Results are cached in Redis using `redisEvictConnection` with keys formatted as `fireEngineMap:${mapUrl}` [apps/api/src/lib/map-utils.ts:221-224]().

**Sources:** [apps/api/src/lib/map-utils.ts:196-254](), [apps/api/src/controllers/v2/map.ts:32-205]()

### Sitemap Strategy

The sitemap strategy fetches and parses `sitemap.xml` files using the `WebCrawler` class. Controlled by the `sitemap` parameter (`"skip"`, `"include"`, or `"only"`), it extracts all nested entries, filters out invalid URLs via `checkAndUpdateURLForMap`, and respects configured limits [apps/api/src/lib/map-utils.ts:175-206]().

**Sources:** [apps/api/src/lib/map-utils.ts:163-194](), [apps/api/src/controllers/v2/map.ts:32-205]()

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

When a `search` parameter is provided alongside discovered text documents, results are ranked using `performCosineSimilarityV2` [apps/api/src/lib/map-cosine.ts:1-24](). This computes similarity vectors between the search query and the discovered content.

**Sources:** [apps/api/src/lib/map-utils.ts:25-25](), [apps/api/src/lib/map-cosine.ts:1-24]()

## Data Structures & Controller Workflow

The `mapController` handles incoming map requests, validates organization safe mode status, enforces threat protection policies via `resolveThreatProtection`, validates permissions, and bills the team via `billTeam` [apps/api/src/controllers/v2/map.ts:32-158]().

### MapRequest Schema (v2)

| Field | Type | Description |
|-------|------|-------------|
| `url` | string | Target URL for mapping [apps/api/src/controllers/v2/types.ts:36-85]() |
| `search` | string? | Optional search term for ranking and filtering |
| `limit` | number | Max results limit |
| `sitemap` | enum | Sitemap strategy (`"skip"`, `"include"`, `"only"`) |
| `includeSubdomains` | boolean | Whether to include subdomains |
| `timeout` | number? | Request timeout in milliseconds |

**Sources:** [apps/api/src/controllers/v2/types.ts:36-85](), [apps/api/src/controllers/v2/map.ts:32-54]()

### MapResponse Structure (v2)

```typescript
{
  success: true;
  id: string; // Job ID
  links: MapDocument[];
  warning?: string; // Included if results <= 1 and URL is not a base domain
}
```

**Sources:** [apps/api/src/controllers/v2/map.ts:183-188]()

---

# Page: Alexandria and Exchange

# Alexandria and Exchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/exchange-alexandria-verified.routes.test.ts](apps/api/src/__tests__/routes/exchange-alexandria-verified.routes.test.ts)
- [apps/api/src/__tests__/routes/exchange-proof.routes.test.ts](apps/api/src/__tests__/routes/exchange-proof.routes.test.ts)
- [apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts](apps/api/src/controllers/v2/__tests__/search-developer-ledger.test.ts)
- [apps/api/src/controllers/v2/feedback/alexandria-schema.ts](apps/api/src/controllers/v2/feedback/alexandria-schema.ts)
- [apps/api/src/controllers/v2/feedback/alexandria.integration.test.ts](apps/api/src/controllers/v2/feedback/alexandria.integration.test.ts)
- [apps/api/src/controllers/v2/feedback/alexandria.test.ts](apps/api/src/controllers/v2/feedback/alexandria.test.ts)
- [apps/api/src/controllers/v2/feedback/alexandria.ts](apps/api/src/controllers/v2/feedback/alexandria.ts)
- [apps/api/src/controllers/v2/feedback/feedback-window.test.ts](apps/api/src/controllers/v2/feedback/feedback-window.test.ts)
- [apps/api/src/controllers/v2/scrape-alexandria.test.ts](apps/api/src/controllers/v2/scrape-alexandria.test.ts)
- [apps/api/src/controllers/v2/scrape-alexandria.ts](apps/api/src/controllers/v2/scrape-alexandria.ts)
- [apps/api/src/db/schema/public.ts](apps/api/src/db/schema/public.ts)
- [apps/api/src/lib/alexandria-activity.test.ts](apps/api/src/lib/alexandria-activity.test.ts)
- [apps/api/src/lib/alexandria-activity.ts](apps/api/src/lib/alexandria-activity.ts)
- [apps/api/src/lib/alexandria-feedback-token.test.ts](apps/api/src/lib/alexandria-feedback-token.test.ts)
- [apps/api/src/lib/alexandria-feedback-token.ts](apps/api/src/lib/alexandria-feedback-token.ts)
- [apps/api/src/lib/alexandria-verified.test.ts](apps/api/src/lib/alexandria-verified.test.ts)
- [apps/api/src/lib/alexandria-verified.ts](apps/api/src/lib/alexandria-verified.ts)
- [apps/api/src/lib/exchange.test.ts](apps/api/src/lib/exchange.test.ts)
- [apps/api/src/lib/exchange.ts](apps/api/src/lib/exchange.ts)
- [apps/api/src/lib/keyless.signup-prompt.test.ts](apps/api/src/lib/keyless.signup-prompt.test.ts)
- [apps/api/src/lib/keyless.ts](apps/api/src/lib/keyless.ts)
- [apps/api/src/routes/exchange.ts](apps/api/src/routes/exchange.ts)
- [apps/api/src/services/alexandria/access.ts](apps/api/src/services/alexandria/access.ts)
- [apps/api/src/services/alexandria/client.test.ts](apps/api/src/services/alexandria/client.test.ts)
- [apps/api/src/services/alexandria/client.ts](apps/api/src/services/alexandria/client.ts)
- [apps/api/src/services/alexandria/contracts.ts](apps/api/src/services/alexandria/contracts.ts)
- [apps/api/src/services/alexandria/retrieve.test.ts](apps/api/src/services/alexandria/retrieve.test.ts)
- [apps/api/src/services/alexandria/retrieve.ts](apps/api/src/services/alexandria/retrieve.ts)
- [apps/api/src/services/autumn/__tests__/autumn.service.test.ts](apps/api/src/services/autumn/__tests__/autumn.service.test.ts)
- [apps/api/src/services/autumn/__tests__/mcp-credits.test.ts](apps/api/src/services/autumn/__tests__/mcp-credits.test.ts)
- [apps/api/src/services/autumn/autumn.service.ts](apps/api/src/services/autumn/autumn.service.ts)
- [apps/api/src/services/autumn/types.ts](apps/api/src/services/autumn/types.ts)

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
4. **Credit Reservation & Settlement**: Interfaces with the Autumn billing service to lock credits prior to calling upstream providers via `exchangeRequest`, finalizing or refunding based on the actual execution outcome [apps/api/src/services/alexandria/retrieve.test.ts:91-141]().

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
When an Exchange data source fulfills a request, `calculateCreditsToBeBilled()` assesses the base credit cost reported by the provider (`getExchangeSuccessCredits`), stacking any additional format surcharges (such as JSON extraction, lockdown, or PII redaction) on top [apps/api/src/lib/scrape-billing.ts:156-176](). Furthermore, `AutumnService` routes hosted MCP calls through dedicated feature IDs (`MCP_CREDITS_FEATURE_ID`) at the customer level [apps/api/src/services/autumn/autumn.service.ts:22-45]().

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

Sources: `apps/api/src/lib/exchange.ts:63-233]`, `apps/api/src/lib/scrape-billing.ts:156-176]`, `apps/api/src/services/autumn/autumn.service.ts:22-45]()`

---

## 3. Proxy Routing and Rate-Limiting Modes

The Express router in `apps/api/src/routes/exchange.ts` provides discovery endpoints, skill resolution, and upstream request proxying [apps/api/src/routes/exchange.ts:161-207]().

### Proxy Dispatcher and Timeouts
The `exchangeProxy` higher-order function configures customized `undici.Agent` dispatchers with distinct timeouts tailored to specific downstream operations [apps/api/src/routes/exchange.ts:28-34], [apps/api/src/routes/exchange.ts:45-55]():
* **Discovery Calls**: `DISCOVER_TIMEOUT_MS` (10,000 ms) [apps/api/src/routes/exchange.ts:47]().
* **Retrieval Operations**: `RETRIEVE_TIMEOUT_MS` (50,000 ms) [apps/api/src/routes/exchange.ts:48]().
* **Ingestion Tasks**: `INGEST_TIMEOUT_MS` (50,000 ms) [apps/api/src/routes/exchange.ts:53]().

Requests are protected by `authMiddleware` enforcing specific `RateLimiterMode` configurations (e.g., `RateLimiterMode.ExchangeDiscover` or `RateLimiterMode.Labs`) and checking team authorization flags such as `acuc.flags.exchangeRetrieve` [apps/api/src/routes/exchange.ts:32-35], [apps/api/src/routes/exchange.ts:182-203]().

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

- [apps/api/src/controllers/v2/__tests__/browser-mcp-credits.test.ts](apps/api/src/controllers/v2/__tests__/browser-mcp-credits.test.ts)
- [apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts](apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts)
- [apps/api/src/controllers/v2/browser.ts](apps/api/src/controllers/v2/browser.ts)
- [apps/api/src/controllers/v2/scrape-browser.ts](apps/api/src/controllers/v2/scrape-browser.ts)
- [apps/api/src/lib/browser-billing.ts](apps/api/src/lib/browser-billing.ts)
- [apps/api/src/lib/browser-lifecycle.ts](apps/api/src/lib/browser-lifecycle.ts)
- [apps/api/src/routes/shared.ts](apps/api/src/routes/shared.ts)
- [apps/api/src/services/autumn/hosted-mcp-gate.ts](apps/api/src/services/autumn/hosted-mcp-gate.ts)

</details>



The Browser Session System provides remote browser instances controlled via API, enabling code execution in isolated browser environments with support for Node.js/Playwright, Python, and Bash execution modes [apps/api/src/controllers/v2/browser.ts:41-86](). It is designed for AI agents and developers requiring programmatic browser access, persistent profiles, live view streaming, and comprehensive session management [apps/api/src/controllers/v2/browser.ts:41-73]().

For related web scraping features, see [Web Scraping Engine](#6). For AI-powered extraction, see [Extract and Agent Endpoints](#4.5).

Sources: [apps/api/src/controllers/v2/browser.ts:41-86]()

---

## System Architecture

The Browser Session System acts as an intermediary between client applications and an external Browser Service (via Hangar). The Firecrawl API controller handles request validation, session tracking in PostgreSQL (`browser_sessions`), activity logging, and credit settlement [apps/api/src/controllers/v2/browser.ts:41-211](), [apps/api/src/lib/browser-sessions.ts:12-33]().

### Component Architecture Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Client["API Client / SDK"]
        API["Browser API Controller"]
        Service["External Hangar Browser Service"]
        DB["PostgreSQL Database"]
    end

    subgraph "CodeEntitySpace"
        ClientReq["POST /v2/browser"]
        Controller["browserCreateController()"]
        Hangar["executeHangarBrowser()"]
        Schema["browser_sessions"]
    end

    Client --> ClientReq
    API --> Controller
    Service --> Hangar
    DB --> Schema

    ClientReq --> Controller
    Controller --> Hangar
    Controller --> Schema
```

Sources: [apps/api/src/controllers/v2/browser.ts:41-211](), [apps/api/src/lib/browser-sessions.ts:12-33]()

---

## Session Lifecycle

Remote sessions follow a governed lifecycle spanning creation, activity-based TTL tracking, billing, and ultimate destruction [apps/api/src/controllers/v2/browser.ts:41-73](), [apps/api/src/lib/browser-sessions.ts:35-126](). Sessions support parameters like `ttl`, `activityTtl`, zero-data retention (`zeroDataRetention`), and persistent profiles (`profile`) [apps/api/src/controllers/v2/browser.ts:41-54]().

For detailed documentation on session creation, TTL management, activity tracking, billing, and destruction, see [Session Lifecycle](#10.1).

### Lifecycle and State Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Creation["Session Creation"]
        Activity["Active Execution"]
        Destruction["Session Destruction"]
    end

    subgraph "CodeEntitySpace"
        CreateFn["createBrowserSession()"]
        UpdateFn["updateBrowserSessionActivity()"]
        StopFn["stopBrowserSession()"]
    end

    Creation --> CreateFn
    Activity --> UpdateFn
    Destruction --> StopFn
```

Sources: [apps/api/src/controllers/v2/browser.ts:136-140](), [apps/api/src/lib/browser-sessions.ts:71-107]()

---

## Code Execution Modes

The system supports executing arbitrary snippets against active browser instances across multiple programming runtimes (`node`, `python`, `bash`) with configurable timeouts [apps/api/src/controllers/v2/browser.ts:75-86](). It also supports scraping interaction flows via `/v2/scrape/:jobId/interact` which integrates browser agents and replay scripts [apps/api/src/controllers/v2/scrape-browser.ts:61-123]().

For detailed explanations of Node.js/Playwright, Python, and Bash execution modes with complete examples, see [Code Execution Modes](#10.2).

Sources: [apps/api/src/controllers/v2/browser.ts:75-86](), [apps/api/src/controllers/v2/scrape-browser.ts:61-123]()

---

## Browser Service Integration

Firecrawl integrates with external browser infrastructure to manage headless instances, CDP WebSocket streams, live view paths, persistent profile storage, and webhook notifications [apps/api/src/controllers/v2/browser.ts:115-211](), [apps/api/src/lib/browser-sessions.ts:12-33](). Concurrency locks and profile name validations ensure safe multi-tenant access [apps/api/src/lib/browser-profiles.ts:4-14]().

For full details on the external Browser Service API, authentication headers, webhooks, profile locking, and scrape-browser interop, see [Browser Service Integration](#10.3).

Sources: [apps/api/src/controllers/v2/browser.ts:115-211](), [apps/api/src/lib/browser-sessions.ts:12-33]()

---

# Page: Session Lifecycle

# Session Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v2/__tests__/browser-mcp-credits.test.ts](apps/api/src/controllers/v2/__tests__/browser-mcp-credits.test.ts)
- [apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts](apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts)
- [apps/api/src/controllers/v2/browser.ts](apps/api/src/controllers/v2/browser.ts)
- [apps/api/src/controllers/v2/scrape-browser.ts](apps/api/src/controllers/v2/scrape-browser.ts)
- [apps/api/src/lib/browser-billing.ts](apps/api/src/lib/browser-billing.ts)
- [apps/api/src/lib/browser-lifecycle.ts](apps/api/src/lib/browser-lifecycle.ts)
- [apps/api/src/routes/shared.ts](apps/api/src/routes/shared.ts)
- [apps/api/src/services/autumn/hosted-mcp-gate.ts](apps/api/src/services/autumn/hosted-mcp-gate.ts)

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

Sources: [apps/api/src/controllers/v2/browser.ts:115-211](), [apps/api/src/lib/browser-sessions.ts:71-148](), [apps/api/src/db/schema/public.ts:117-140]()

---

## 2. Session Creation and Validation Flow

When a client invokes `POST /v2/browser`, the `browserCreateController` processes request validation via `browserCreateRequestSchema` before delegating to `createBrowserSession` [apps/api/src/controllers/v2/browser.ts:41-151](), [apps/api/src/lib/browser-lifecycle.ts:188-207]().

### Creation Sequence (Code Entity Bridge)

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "browserCreateController"
    participant Autumn as "autumnService"
    participant Router as "reserveExternalSlot"
    participant Hangar as "createHangarBrowser"
    participant DB as "insertBrowserSession"

    Client->>API: "POST /v2/browser (ttl, activityTtl, profile)"
    API->>API: "getBrowserZDR(req) & validation"
    API->>Autumn: "checkCredits({teamId, value})"
    Autumn-->>API: "credit validation result"
    API->>Router: "reserveExternalSlot(teamId, id, ttl)"
    Router-->>API: "slot acquired"
    API->>Hangar: "createHangarBrowser(options)"
    Hangar-->>API: "HangarBrowser instance (browser_id, cdp_url)"
    API->>DB: "insertBrowserSession(sessionRow)"
    DB-->>API: "persisted row"
    API-->>Client: "200 OK {success, id, cdpUrl, liveViewUrl}"
```

Sources: [apps/api/src/controllers/v2/browser.ts:116-150](), [apps/api/src/lib/browser-lifecycle.ts:188-207](), [apps/api/src/lib/browser-sessions.ts:58-82]()

### Key Validation & Configuration Parameters
- **`ttl`**: Total session time-to-live in seconds (constrained between 30 and 3600 seconds, default 600) [apps/api/src/controllers/v2/browser.ts:42]()
- **`activityTtl`**: Inactivity timeout in seconds (constrained between 10 and 3600 seconds, default 300) [apps/api/src/controllers/v2/browser.ts:43]()
- **`profile`**: Optional persistent browser profile config, validated via `browserProfileNameSchema` (1-128 UTF-8 bytes) [apps/api/src/lib/browser-profiles.ts:4-10]()
- **`zeroDataRetention`**: Enforces strict ephemeral execution when active; incompatible with session recordings or persistent profiles [apps/api/src/lib/browser-lifecycle.ts:135-164]()

Sources: [apps/api/src/controllers/v2/browser.ts:41-64](), [apps/api/src/lib/browser-lifecycle.ts:135-164]()

---

## 3. Activity Tracking and Execution

Active sessions receive code execution payloads via `POST /v2/browser/:sessionId/execute`, handled by `browserExecuteController` [apps/api/src/controllers/v2/browser.ts:171-212](). 

### Activity Updating
1. The session is resolved and checked for ownership and expiration via `resolveBrowserSession` [apps/api/src/controllers/v2/browser.ts:153-169]().
2. Every execute operation triggers `updateBrowserSessionActivity(session.id)` asynchronously to push back inactivity timeouts [apps/api/src/controllers/v2/browser.ts:190]().
3. Code execution is forwarded to the backend browser worker through `executeHangarBrowser(session.browser_id, body)` [apps/api/src/controllers/v2/browser.ts:191]().
4. Telemetry and activity events are queued via `enqueueBrowserSessionActivity` [apps/api/src/controllers/v2/browser.ts:192-200]().

Sources: [apps/api/src/controllers/v2/browser.ts:153-212](), [apps/api/src/lib/browser-sessions.ts:20-21]()

---

## 4. Billing, Settlement, and Destruction

When a session expires, is explicitly deleted via `DELETE /v2/browser/:sessionId`, or is cleaned up via webhook notification, the settlement subsystem ensures exact-once billing and resource release.

### Settlement Mechanism
- **`settleBrowserSessionOnce`**: Acquires a row lock using PostgreSQL `FOR UPDATE` clauses (`withLockedBrowserSession`) to compute and commit `credits_used` atomically [apps/api/src/lib/browser-sessions.ts:10-35]().
- **`completeBrowserSessionSettlement`**: Transitions the session row state to `destroyed` and populates `deleted_at` only after successful credit deduction and slot release [apps/api/src/lib/browser-sessions.ts:59-60]().
- **`calculateBrowserSessionCredits`**: Computes required credits based on duration and hourly usage rates (`BROWSER_CREDITS_PER_HOUR`, `INTERACT_CREDITS_PER_HOUR`, and ZDR surcharges) [apps/api/src/lib/browser-billing.ts:1-24]().

Sources: [apps/api/src/lib/browser-sessions.ts:10-82](), [apps/api/src/lib/browser-lifecycle.ts:28-48](), [apps/api/src/lib/browser-billing.ts:1-24]()

---

## 5. Scrape-Linked Sessions

Sessions can also be instantiated during scrape jobs via `/v2/scrape/:jobId/interact` endpoints managed by `scrapeInteractController` [apps/api/src/controllers/v2/scrape-browser.ts:113-141](). 

These sessions inspect stored scrape context (`readScrapeJobState`) or NUQ job queues (`scrapeQueue`) to replay prior actions and attach a browser session context directly to a scraping run [apps/api/src/controllers/v2/scrape-browser.ts:185-201]().

Sources: [apps/api/src/controllers/v2/scrape-browser.ts:113-208](), [apps/api/src/lib/browser-sessions.ts:6-8]()

---

# Page: Code Execution Modes

# Code Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/bash.test.ts](apps/api/src/__tests__/snips/v2/bash.test.ts)
- [apps/api/src/controllers/v2/__tests__/bash.test.ts](apps/api/src/controllers/v2/__tests__/bash.test.ts)
- [apps/api/src/controllers/v2/bash.ts](apps/api/src/controllers/v2/bash.ts)
- [apps/api/src/lib/hosted-bash/docs.test.ts](apps/api/src/lib/hosted-bash/docs.test.ts)
- [apps/api/src/lib/hosted-bash/docs.ts](apps/api/src/lib/hosted-bash/docs.ts)
- [apps/api/src/lib/hosted-bash/firecrawl-command.ts](apps/api/src/lib/hosted-bash/firecrawl-command.ts)
- [apps/api/src/lib/hosted-bash/limits.ts](apps/api/src/lib/hosted-bash/limits.ts)
- [apps/api/src/lib/hosted-bash/shell-worker.ts](apps/api/src/lib/hosted-bash/shell-worker.ts)
- [apps/api/src/lib/hosted-bash/shell.ts](apps/api/src/lib/hosted-bash/shell.ts)

</details>



## Purpose and Scope

This document details the code execution modes supported across Firecrawl: the hosted Bash execution mode (`/v2/bash`) powered by `just-bash` and isolated worker processes [apps/api/src/controllers/v2/bash.ts:30-87](), [apps/api/src/lib/hosted-bash/shell.ts:41-45]() and browser-based remote execution modes (Node.js/Playwright, Python, and Bash) via browser session endpoints (`/v2/browser/:sessionId/execute`). It covers process isolation, resource limits, documentation mounts, CLI subcommands translation, and security enforcement.

Sources: [apps/api/src/controllers/v2/bash.ts:30-87](), [apps/api/src/lib/hosted-bash/shell.ts:41-45]()

---

## Hosted Bash Execution Mode (`/v2/bash`)

The hosted Bash execution mode provides a stateless virtual shell accessible over HTTP where agents or developers can send single shell commands and receive execution output [apps/api/src/controllers/v2/bash.ts:54-87](). It exposes a subset of text manipulation tools, a built-in `firecrawl` CLI subset for search and scrape, and live documentation mounted directly into the container filesystem at `/docs` [apps/api/src/lib/hosted-bash/shell-worker.ts:40-93](), [apps/api/src/lib/hosted-bash/docs.ts:98-108]().

### Process Isolation and Execution Architecture

To prevent runaway loops, memory exhaustion, or security escapes from affecting the main API process, each shell command is executed inside an isolated forked Node.js child process (`shell-worker.ts`) using the `just-bash` engine [apps/api/src/lib/hosted-bash/shell.ts:41-45](), [apps/api/src/lib/hosted-bash/shell-worker.ts:1-172]().

1. **Invocation**: The controller receives the command via query parameters, JSON payload, or raw form body (`curl --data-binary`) [apps/api/src/controllers/v2/bash.ts:125-151]() and passes it to `runShell()` [apps/api/src/lib/hosted-bash/shell.ts:41-45]().
2. **Concurrency Cap**: Up to `4` concurrent shells are permitted per server instance (`MAX_SHELLS`), returning a `ShellBusyError` (handled by rate limits or queueing) if saturated [apps/api/src/lib/hosted-bash/shell.ts:17](), [apps/api/src/lib/hosted-bash/shell.ts:46]().
3. **Sandbox Forking**: A child process is forked with fixed V8 old-space heap boundaries (`--max-old-space-size=192`) and a resident set memory (RSS) watchdog polling `/proc/[pid]/status` every 50ms to catch raw allocations exceeding memory limits (`MAX_RSS_KB`) [apps/api/src/lib/hosted-bash/shell.ts:17-129]().
4. **Execution Limits**: The `just-bash` environment enforces strict execution bounds, including maximum filesystem bytes (32 MiB), input/output sizes, string lengths, and execution time limits [apps/api/src/lib/hosted-bash/shell-worker.ts:154-171]().

Sources: [apps/api/src/lib/hosted-bash/shell.ts:1-155](), [apps/api/src/lib/hosted-bash/shell-worker.ts:1-188]()

### Diagram 1: Hosted Bash Execution and Process Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPost["HTTP POST /v2/bash"]
        CmdInput["ShellCommandString"]
    end

    subgraph "Code Entity Space: API Controller"
        BashCtrl["registerHostedBashRoute<br/>(apps/api/src/controllers/v2/bash.ts)"]
        ReadCmd["readCommand<br/>(apps/api/src/controllers/v2/bash.ts)"]
    end

    subgraph "Code Entity Space: Sandbox Execution"
        RunShell["runShell<br/>(apps/api/src/lib/hosted-bash/shell.ts)"]
        ForkWorker["fork(shell-worker.ts)<br/>(apps/api/src/lib/hosted-bash/shell.ts)"]
        JustBashEngine["Bash Engine<br/>(just-bash)"]
    end

    subgraph "External Code Entity Space"
        RSSWatch["RSS Watcher & Heap Guard<br/>(apps/api/src/lib/hosted-bash/shell.ts)"]
    end

    UserPost --> BashCtrl
    BashCtrl --> ReadCmd
    ReadCmd --> RunShell
    RunShell --> ForkWorker
    ForkWorker --> JustBashEngine
    RSSWatch --> ForkWorker
```

Sources: [apps/api/src/controllers/v2/bash.ts:30-151](), [apps/api/src/lib/hosted-bash/shell.ts:41-155](), [apps/api/src/lib/hosted-bash/shell-worker.ts:154-172]()

---

## Documentation Mount and CLI Integration

The hosted shell automatically mounts the live Firecrawl documentation and a subset of CLI tools so that agents can inspect documentation and execute scraping or searching workflows without prior client installation [apps/api/src/controllers/v2/bash.ts:54-59]().

### Documentation Fetching and Caching (`docs.ts`)

- **Index Walking**: `docsFiles()` walks `https://docs.firecrawl.dev/llms.txt` and its English sub-indexes (`/_llms/en/`) to compile every Markdown documentation page path [apps/api/src/lib/hosted-bash/docs.ts:4-71]().
- **Caching & TTL**: Documentation text responses are cached in-memory for 1 hour (`TTL_MS`). If the documentation site is unreachable, the server falls back to serving the last known valid page list [apps/api/src/lib/hosted-bash/docs.ts:11-96]().
- **Lazy File Reading**: Files are mounted virtually under `/docs`. When a shell command reads a file (e.g., `cat /docs/llms.txt`), an IPC message is sent to the parent API process to fetch and supply the content on demand [apps/api/src/lib/hosted-bash/docs.ts:98-108](), [apps/api/src/lib/hosted-bash/shell-worker.ts:115-148]().

### Firecrawl CLI Command Subset (`firecrawl-command.ts`)

The `firecrawl` custom command built into the shell intercepts invocations of `firecrawl search` and `firecrawl scrape` and proxies them directly into the API's REST endpoints (`/v2/search` and `/v2/scrape`) using `FirecrawlClient` [apps/api/src/lib/hosted-bash/firecrawl-command.ts:54-107]() while preserving the caller's IP, authorization headers, and rate limits [apps/api/src/controllers/v2/__tests__/bash.test.ts:150-184]().

### Diagram 2: Hosted Bash Documentation and CLI Pipeline

```mermaid
graph TB
    subgraph "Natural Language Space"
        CatDocs["cat /docs/llms.txt"]
        CliCall["firecrawl search 'stripe pricing'"]
    end

    subgraph "Code Entity Space: Virtual File & CLI Engine"
        DocsFiles["docsFiles<br/>(apps/api/src/lib/hosted-bash/docs.ts)"]
        FirecrawlCmd["firecrawlCommand<br/>(apps/api/src/lib/hosted-bash/firecrawl-command.ts)"]
        ClientProxy["FireClient.post<br/>(apps/api/src/lib/hosted-bash/firecrawl-command.ts)"]
    end

    subgraph "Code Entity Space: API Endpoints"
        SearchRoute["POST /v2/search"]
        ScrapeRoute["POST /v2/scrape"]
    end

    CatDocs --> DocsFiles
    DocsFiles --> DocsOrigin["https://docs.firecrawl.dev/llms.txt"]
    CliCall --> FirecrawlCmd
    FirecrawlCmd --> ClientProxy
    ClientProxy --> SearchRoute
    ClientProxy --> ScrapeRoute
```

Sources: [apps/api/src/lib/hosted-bash/docs.ts:1-108](), [apps/api/src/lib/hosted-bash/firecrawl-command.ts:54-107]()

---

## Hosted Bash Limits and Rate Limiting

Hosted bash execution enforces strict boundaries to ensure system stability and fair usage:

| Resource / Metric | Limit | Enforcement Mechanism |
|-------|-------|-----------------------|
| **Execution Timeout** | 30 seconds (`TIMEOUT_MS`) | `setTimeout` in `runShell` & `maxExecutionTimeMs` in `just-bash` [apps/api/src/lib/hosted-bash/limits.ts:1](), [apps/api/src/lib/hosted-bash/shell.ts:50](), [apps/api/src/lib/hosted-bash/shell-worker.ts:164]() |
| **Command Output** | 256,000 bytes (`MAX_OUTPUT_BYTES`) | Truncation of stdout/stderr streams per stream [apps/api/src/lib/hosted-bash/limits.ts:2](), [apps/api/src/lib/hosted-bash/shell-worker.ts:106-111]() |
| **Firecrawl Calls** | 25 calls per command (`MAX_FIRECRAWL_CALLS`) | Counter check in `FirecrawlClient.post()` [apps/api/src/lib/hosted-bash/limits.ts:3](), [apps/api/src/lib/hosted-bash/firecrawl-command.ts:67-71]() |
| **Command Byte Size** | 64 KiB (`MAX_COMMAND_BYTES`) | Request payload validation in `bash.ts` [apps/api/src/controllers/v2/bash.ts:33]() |
| **Command Rate Limit** | 60 commands per minute per IP (`COMMANDS_PER_MINUTE`) | `RateLimiterRedis` / `RateLimiterMemory` in `createRateLimit()` [apps/api/src/controllers/v2/bash.ts:34](), [apps/api/src/controllers/v2/bash.ts:94-122]() |

Sources: [apps/api/src/lib/hosted-bash/limits.ts:1-3](), [apps/api/src/controllers/v2/bash.ts:33-122](), [apps/api/src/lib/hosted-bash/firecrawl-command.ts:67-71]()

---

## Browser-Based Execution Modes (`/v2/browser`)

For browser session execution (`/v2/browser/:sessionId/execute`), Firecrawl supports three language runtimes executed within remote browser containers (Hangar fleet):

### 1. Node.js Mode (`language: "node"`)
Executes asynchronous JavaScript or TypeScript against a pre-initialized Playwright `page` instance. The final expression value is captured and returned in the response `result` property.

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
Executes shell commands inside the remote browser container sandbox environment, utilized by browser agents for CLI interactions.

```json
{
  "code": "agent-browser snapshot",
  "language": "bash",
  "timeout": 15
}
```

Sources: [apps/api/src/controllers/v2/browser.ts:75-86](), [apps/api/requests/v2/browser.requests.http:41-82]()

---

# Page: Browser Service Integration

# Browser Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v2/__tests__/browser-mcp-credits.test.ts](apps/api/src/controllers/v2/__tests__/browser-mcp-credits.test.ts)
- [apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts](apps/api/src/controllers/v2/__tests__/scrape-browser.test.ts)
- [apps/api/src/controllers/v2/browser.ts](apps/api/src/controllers/v2/browser.ts)
- [apps/api/src/controllers/v2/scrape-browser.ts](apps/api/src/controllers/v2/scrape-browser.ts)
- [apps/api/src/lib/browser-billing.ts](apps/api/src/lib/browser-billing.ts)
- [apps/api/src/lib/browser-lifecycle.ts](apps/api/src/lib/browser-lifecycle.ts)
- [apps/api/src/routes/shared.ts](apps/api/src/routes/shared.ts)
- [apps/api/src/services/autumn/hosted-mcp-gate.ts](apps/api/src/services/autumn/hosted-mcp-gate.ts)
- [apps/playwright-service-ts/package.json](apps/playwright-service-ts/package.json)
- [apps/playwright-service-ts/pnpm-lock.yaml](apps/playwright-service-ts/pnpm-lock.yaml)
- [apps/playwright-service-ts/pnpm-workspace.yaml](apps/playwright-service-ts/pnpm-workspace.yaml)

</details>



## Purpose and Scope

This document details the integration between Firecrawl's API server and external/internal Browser Services, including the Express and Playwright microservice (`apps/playwright-service-ts`) [apps/playwright-service-ts/package.json:1-34](). It covers the external Browser Service API endpoints (`/v2/browser`), authentication requirements, hosted MCP credit gates (`checkHostedMcpCredits`) [apps/api/src/lib/browser-lifecycle.ts:86-132](), webhooks, profile locking mechanisms, Zero Data Retention (ZDR) handling (`getBrowserZDR`) [apps/api/src/lib/browser-lifecycle.ts:135-165](), and interoperability between scraping jobs and remote browser sessions (`/v2/scrape/:jobId/interact`).

For session lifetime and TTL management, see [Session Lifecycle](#10.1). For code execution language runners, see [Code Execution Modes](#10.2).

---

## Architecture Overview & System Components

Firecrawl's API server orchestrates remote browser execution by validating incoming requests, verifying user tier credits (including Autumn and hosted MCP checks) [apps/api/src/lib/browser-lifecycle.ts:86-132](), enforcing concurrency limits, and dispatching operations to Hangar or the TypeScript Playwright microservice (`apps/playwright-service-ts`) [apps/playwright-service-ts/package.json:1-34]().

### System Architecture: Natural Language Space to Code Entity Space

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ClientReq["CreateBrowserSessionRequest"]
        InteractReq["ScrapeInteractRequest"]
        WebhookReq["BrowserDestroyedWebhook"]
    end

    subgraph "CodeEntitySpace"
        BrowserCreateCtrl["apps/api/src/controllers/v2/browser.ts:116<br/>browserCreateController"]
        BrowserExecCtrl["apps/api/src/controllers/v2/browser.ts:171<br/>browserExecuteController"]
        ScrapeInteractCtrl["apps/api/src/controllers/v2/scrape-browser.ts:113<br/>scrapeInteractController"]
        Lifecycle["apps/api/src/lib/browser-lifecycle.ts:188<br/>createBrowserSession"]
        CreditReserve["apps/api/src/lib/browser-lifecycle.ts:86<br/>reserveBrowserCredits"]
        SessionStore["apps/api/src/lib/browser-sessions.ts:1<br/>browser_sessions table"]
        HangarDriver["apps/api/src/lib/hangar.ts<br/>executeHangarBrowser / createHangarBrowser"]
        PlaywrightService["apps/playwright-service-ts/package.json<br/>playwright-scraper-api Express app"]
    end

    ClientReq --> BrowserCreateCtrl
    BrowserCreateCtrl --> CreditReserve
    BrowserCreateCtrl --> Lifecycle
    Lifecycle --> HangarDriver
    Lifecycle --> SessionStore

    InteractReq --> ScrapeInteractCtrl
    ScrapeInteractCtrl --> BrowserExecCtrl
    BrowserExecCtrl --> HangarDriver
    BrowserExecCtrl --> SessionStore

    WebhookReq --> SessionStore
    HangarDriver -.-> PlaywrightService
```

**Sources:** [apps/api/src/controllers/v2/browser.ts:116-151](), [apps/api/src/controllers/v2/browser.ts:171-212](), [apps/api/src/controllers/v2/scrape-browser.ts:113-135](), [apps/api/src/lib/browser-lifecycle.ts:86-207](), [apps/playwright-service-ts/package.json:1-34]()

---

## Browser Session API Endpoints

The browser session lifecycle is exposed through v2 controllers supporting creation, code execution, listing, and deletion.

### Request Validation & Schemas

The `browserCreateRequestSchema` defines validation rules for session creation parameters [apps/api/src/controllers/v2/browser.ts:41-64]():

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

Code execution is governed by `browserExecuteRequestSchema` [apps/api/src/controllers/v2/browser.ts:66-77]() (and the scrape interaction counterpart in [apps/api/src/controllers/v2/scrape-browser.ts:63-85]()):
- `code`: UTF-8 string up to 100,000 bytes.
- `language`: Enum of `"python"`, `"node"`, or `"bash"`.
- `timeout`: Integer between 1 and 300 seconds (default `30`).

**Sources:** [apps/api/src/controllers/v2/browser.ts:41-77](), [apps/api/src/controllers/v2/scrape-browser.ts:63-85](), [apps/api/src/lib/browser-profiles.ts:4-10]()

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

When a profile is requested with `saveChanges: true`, the underlying browser runner ensures exclusive access. If another concurrent session locks the profile for writing, a conflict error is returned. Furthermore, profiles and session recordings are strictly prohibited when Zero Data Retention (`zeroDataRetention`) is enabled [apps/api/src/lib/browser-lifecycle.ts:135-165]().

**Sources:** [apps/api/src/lib/browser-profiles.ts:1-14](), [apps/api/src/lib/browser-lifecycle.ts:135-165]()

---

## Scrape-Browser Interop (`/v2/scrape/:jobId/interact`)

The scraping subsystem integrates directly with browser sessions via `scrapeInteractController` [apps/api/src/controllers/v2/scrape-browser.ts:113-135](). This allows users to take a completed scrape job (`jobId`), reconstruct its execution context, and interactively execute code or LLM prompts against the loaded page.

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

**Sources:** [apps/api/src/controllers/v2/scrape-browser.ts:113-208](), [apps/api/src/lib/browser-sessions.ts:1-33]()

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

- [apps/api/src/db/pool-profiles.test.ts](apps/api/src/db/pool-profiles.test.ts)
- [apps/api/src/db/pool-profiles.ts](apps/api/src/db/pool-profiles.ts)

</details>



## Purpose and Scope

This page documents how Firecrawl stores, indexes, and retrieves data across multiple storage tiers. The system uses a polyglot persistence strategy where each storage layer is optimized for specific data characteristics: speed, durability, queryability, or size.

Key topics covered:
- **Multi-tier storage architecture** - How Redis, PostgreSQL (including configurable pool profiles), and GCS complement each other [apps/api/src/db/pool-profiles.ts:1-21]().
- **Content indexing system** - URL normalization, hashing, and retrieval optimization.
- **Job logging infrastructure** - Persistent audit trails with retry logic and zero data retention (ZDR) mode.
- **Precrawl system** - Proactive domain indexing based on access patterns.

For detailed coverage of specific subsystems:
- [Storage Architecture](#11.1) — Document multi-tier storage (Redis, PostgreSQL/Drizzle schema, pool profiles, Supabase RPC, GCS) and when each is used, including ZDR cleanup
- [Index Service](#11.2) — Explain content indexing pipeline, URL normalization, hashing, domain splits, index cache retrieval, and search index publishing
- [Job Logging](#11.3) — Document logging infrastructure, Pub/Sub publishing, robustInsert retry logic, sanitization, ZDR mode, and GCS persistence
- [Precrawl System](#11.4) — Explain domain priority calculation, budget allocation, reserved capacity, and proactive indexing strategy

Sources: [apps/api/src/db/pool-profiles.ts:1-21]()

---

## Storage Architecture Overview

Firecrawl uses a polyglot persistence architecture where multiple storage tiers work together to optimize for different access patterns. PostgreSQL connection pools are managed through explicit profiles (`api`, `worker`, `utility`) via `resolveDbPoolOptions` to prevent login storms and manage client budgets [apps/api/src/db/pool-profiles.ts:23-77]().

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
        PoolProfiles["resolveDbPoolOptions()"]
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
**Sources:** [apps/api/src/services/redis.ts:17-23](), [apps/api/src/services/indexing/index-worker.ts:8-13](), [apps/api/src/db/connection.ts:1-10](), [apps/api/src/services/index-cache.ts:29-37](), [apps/api/src/db/pool-profiles.ts:23-77]()

### Storage Selection Criteria

| Tier | System | Primary Use Cases | Key Characteristics |
|------|--------|-------------------|---------------------|
| **1** | Redis | Crawl state, URL locks, rate limits, index cache (`indexCacheRedis`) | Sub-millisecond access, atomic operations, TTL support, LRU eviction |
| **2** | PostgreSQL | User data, job logs, billing records, URL index (`dbIndex`), pool sizing presets | ACID transactions, complex queries via Drizzle ORM |
| **3** | GCS | HTML documents, screenshots, job results | Unlimited scale, blob storage, signed URLs |
| **4** | BullMQ | Internal background tasks (billing, indexing) | Reliable task execution with retry logic |

For further details on schema design, connection pooling profiles, Supabase RPC integration, and GCS cleanup, see [Storage Architecture](#11.1).

**Sources:** [apps/api/src/services/logging/log_job.ts:41-58](), [apps/api/src/lib/gcs-jobs.ts:17-29](), [apps/api/src/services/indexing/index-worker.ts:59-136](), [apps/api/src/services/index-cache.ts:29-37](), [apps/api/src/db/pool-profiles.ts:23-77]()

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

For details on URL normalization, hashing, domain splits, index cache retrieval, and search index publishing, see [Index Service](#11.2).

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

When ZDR is enabled, sensitive data is redacted. The `logRequest` function replaces the `target_hint` with a redacted string [apps/api/src/services/logging/log_job.ts:217-219](). For complete details on Pub/Sub publishing, sanitization rules, and GCS persistence, see [Job Logging](#11.3).

**Sources:** [apps/api/src/services/logging/log_job.ts:203-219]()

---

## Precrawl System

The precrawl system proactively indexes high-value domains. The `processPrecrawlJob` [apps/api/src/services/indexing/index-worker.ts:139-366]() in the index worker calculates domain priorities and allocates a crawl budget.

### Priority and Budgeting
1. **Domain Selection**: Domains are queried via `queryDomainsForPrecrawl` [apps/api/src/services/indexing/index-worker.ts:189-194]().
2. **Budget Allocation**: A total budget is distributed among domains based on their priority score [apps/api/src/services/indexing/index-worker.ts:228-250]().
3. **Execution**: For each domain, the worker fetches top URLs via `queryTopUrlsForDomain` and submits crawl jobs to the queue [apps/api/src/services/indexing/index-worker.ts:283-345]().

For deeper information on domain priority calculation, budget allocation, and reserved capacity strategies, see [Precrawl System](#11.4).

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

For comprehensive multi-tier persistence details, refer back to [Storage Architecture](#11.1).

**Sources:** [apps/api/src/lib/gcs-jobs.ts:193-227](), [apps/api/src/services/index.ts:34-168]()

---

# Page: Storage Architecture

# Storage Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v2/map.ts](apps/api/src/controllers/v2/map.ts)
- [apps/api/src/db/pool-profiles.test.ts](apps/api/src/db/pool-profiles.test.ts)
- [apps/api/src/db/pool-profiles.ts](apps/api/src/db/pool-profiles.ts)
- [apps/api/src/db/rpc.ts](apps/api/src/db/rpc.ts)
- [apps/api/src/lib/gcs-jobs.test.ts](apps/api/src/lib/gcs-jobs.test.ts)
- [apps/api/src/lib/gcs-jobs.ts](apps/api/src/lib/gcs-jobs.ts)
- [apps/api/src/lib/zdr-queue.test.ts](apps/api/src/lib/zdr-queue.test.ts)
- [apps/api/src/lib/zdr-queue.ts](apps/api/src/lib/zdr-queue.ts)
- [apps/api/src/lib/zdrcleaner.test.ts](apps/api/src/lib/zdrcleaner.test.ts)
- [apps/api/src/lib/zdrcleaner.ts](apps/api/src/lib/zdrcleaner.ts)
- [apps/api/src/services/billing/__tests__/batch_billing.test.ts](apps/api/src/services/billing/__tests__/batch_billing.test.ts)
- [apps/api/src/services/billing/__tests__/credit_billing.test.ts](apps/api/src/services/billing/__tests__/credit_billing.test.ts)
- [apps/api/src/services/billing/batch_billing.ts](apps/api/src/services/billing/batch_billing.ts)
- [apps/api/src/services/logging/log_job.test.ts](apps/api/src/services/logging/log_job.test.ts)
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
        MakeDb["resolveDbPoolOptions()<br/>apps/api/src/db/pool-profiles.ts"]
        RpcModule["authCreditUsageChunk()<br/>apps/api/src/db/rpc.ts"]
        GcsModule["saveJobToGCS() & removeJobFromGCS()<br/>apps/api/src/lib/gcs-jobs.ts"]
        ZdrModule["cleanZdrRequest() & getRequestBlobIds()<br/>apps/api/src/lib/zdrcleaner.ts"]
    end

    RedisCache --> RedisConn
    PgPool --> MakeDb
    SupabaseRPC --> RpcModule
    GCSBlob --> GcsModule
    ZDRCleaner --> ZdrModule
```

Sources: `[apps/api/src/services/queue-service.ts]`, `[apps/api/src/db/pool-profiles.ts:23-140]`, `[apps/api/src/db/rpc.ts:31-89]`, `[apps/api/src/lib/gcs-jobs.ts:71-120]`, `[apps/api/src/lib/zdrcleaner.ts:55-81]`

---

## 2. PostgreSQL Connection Pools & Profiles

Database interactions with PostgreSQL are managed through dedicated connection pools initialized via `node-postgres` and wrapped with Drizzle ORM. To prevent connection storms and pgBouncer client exhaustion (`max_client_conn`), Firecrawl utilizes configurable pool profiles (`[apps/api/src/db/pool-profiles.ts:23-77]()`).

### Pool Profiles and Sizing Presets

The `resolveDbPoolOptions` function configures pool parameters based on the deployment profile (`DB_POOL_PROFILE`):

- **`api` Profile**: Designed for high-throughput API pods. Keeps fully warm pools (`min: 20`, `max: 20`) to prevent cold-start latency spikes during traffic bursts (`[apps/api/src/db/pool-profiles.ts:56-60]()`).
- **`worker` Profile**: Designed for horizontally scaled worker pods. Uses smaller pools (`min: 1`, `max: 2`) to ensure fleet-wide connection counts stay within database limits (`[apps/api/src/db/pool-profiles.ts:65-69]()`).
- **`utility` Profile**: For scheduled background tasks and indexers (`min: 1`, `max: 4`) (`[apps/api/src/db/pool-profiles.ts:72-76]()`).

```mermaid
graph TD
    subgraph "Pool Configuration Space"
        ConfigEnv["DB_POOL_PROFILE<br/>apps/api/src/db/pool-profiles.ts"] --> ResolveOpts["resolveDbPoolOptions()<br/>apps/api/src/db/pool-profiles.ts:115-140"]
        ResolveOpts --> MakeDb["makeDb()<br/>apps/api/src/db/connection.ts"]
        MakeDb --> MainPool["mainDb (Primary Pool)<br/>apps/api/src/db/connection.ts"]
        MakeDb --> ReplicaPool["replicaDb (Read Replica)<br/>apps/api/src/db/connection.ts"]
        MakeDb --> IndexPool["indexDb (Index Search Pool)<br/>apps/api/src/db/connection.ts"]
    end

    subgraph "Warm-up Loop"
        MainPool --> WarmLoop["keepPoolWarm()<br/>apps/api/src/db/pool-profiles.ts:170-203"]
    end
```

Sources: `[apps/api/src/db/pool-profiles.ts:23-140]`, `[apps/api/src/db/pool-profiles.ts:170-203]`, `[apps/api/src/db/connection.ts:1-185]`

---

## 3. Supabase RPC Functions and Schema Access

Complex database operations, credit deduction, authorization chunk retrieval, and deep crawl lookups are executed via Supabase/PostgreSQL RPC (Remote Procedure Call) wrappers located in `[apps/api/src/db/rpc.ts:1-212]()`.

### Key Database RPC Functions

- **`authCreditUsageChunk`**: Invokes `auth_chunk_2` to fetch authentication chunks and credit allocations for API keys (`[apps/api/src/db/rpc.ts:31-48]()`).
- **`agentConsumeFreeRequestIfLeft`**: Consumes free request counts for agents via `agent_consume_free_request_if_left` (`[apps/api/src/db/rpc.ts:60-67]()`).
- **`monitoringClaimDueMonitors`**: Claims due URL monitoring tasks using `monitoring_claim_due_monitors` with worker lease mechanics (`[apps/api/src/db/rpc.ts:80-89]()`).
- **`queryIndexAtSplitLevel`**: Queries the dedicated index database (`dbIndex`) at specific URL hash split levels (`[apps/api/src/db/rpc.ts:104-113]()`).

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

    API->>RPC: monitoringClaimDueMonitors({workerId, limit, leaseSeconds})
    RPC->>DB: execute(sql`select * from monitoring_claim_due_monitors(...)`)
    DB-->>RPC: Monitoring Task Rows
    RPC-->>API: T[]
```

Sources: `[apps/api/src/db/rpc.ts:31-89]`, `[apps/api/src/db/rpc.ts:104-113]`

---

## 4. Google Cloud Storage & Zero Data Retention (ZDR) Cleanup

Google Cloud Storage stores large result payloads (`[apps/api/src/lib/gcs-jobs.ts:71-120]()`). When teams or requests specify Zero Data Retention (`zeroDataRetention: true`), result blobs are scheduled for deletion and subsequently purged via the ZDR cleanup worker pipeline (`[apps/api/src/lib/zdrcleaner.ts:83-115]()`).

### ZDR Cleanup Architecture

The ZDR cleanup workflow relies on RabbitMQ queues (`[apps/api/src/lib/zdr-queue.ts:11-16]()`) and ClickHouse analytics tables (`request_children`) to map request IDs to their generated GCS blob identifiers (`[apps/api/src/lib/zdrcleaner.ts:55-81]()`).

```mermaid
graph TB
    subgraph "ZDR Pipeline Components"
        ZdrWorker["zdr-worker.ts<br/>apps/api/src/services/zdr-worker.ts"] --> ConsumeQueue["consumeZdrCleanupJobs()<br/>apps/api/src/lib/zdr-queue.ts"]
        ConsumeQueue --> CleanReq["cleanZdrRequest(requestId)<br/>apps/api/src/lib/zdrcleaner.ts:83-107"]
        CleanReq --> ClickHouseRead["getRequestBlobIds(requestId)<br/>apps/api/src/lib/zdrcleaner.ts:55-81"]
        ClickHouseRead --> CHQuery["SELECT DISTINCT id FROM request_children<br/>WHERE request_id = {requestId}"]
        CHQuery --> RemoveBlobs["removeBlobs(blobIds)<br/>apps/api/src/lib/zdrcleaner.ts:19-44"]
        RemoveBlobs --> GcsDelete["removeJobFromGCS(blobId)<br/>apps/api/src/lib/gcs-jobs.ts"]
    end
```

Sources: `[apps/api/src/lib/zdrcleaner.ts:19-115]`, `[apps/api/src/lib/zdr-queue.ts:11-100]`, `[apps/api/src/lib/gcs-jobs.ts:71-120]`

---

# Page: Index Service

# Index Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v2/parse.ts](apps/api/src/controllers/v2/parse.ts)
- [apps/api/src/lib/reserved-capacity.ts](apps/api/src/lib/reserved-capacity.ts)
- [apps/api/src/scraper/scrapeURL/engines/index/index.ts](apps/api/src/scraper/scrapeURL/engines/index/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFBackgroundRefresh.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFBackgroundRefresh.test.ts)
- [apps/api/src/services/index.ts](apps/api/src/services/index.ts)
- [apps/api/src/services/indexing/index-worker.ts](apps/api/src/services/indexing/index-worker.ts)

</details>



The Index Service provides a distributed caching layer for scraped web content, enabling fast retrieval of previously scraped pages without re-executing browser automation. This system stores content in a two-tier architecture (PostgreSQL metadata + Google Cloud Storage documents) and implements intelligent cache invalidation based on per-domain freshness metrics and a high-performance Redis/Dragonfly caching layer.

---

## Overview

The index service operates as the first engine in the scraping waterfall, attempting to serve cached content before triggering browser automation. When content is successfully retrieved from cache, it bypasses all downstream engines, saving execution time and computational resources.

**Key Components:**
- **URL normalization:** Converts URLs to canonical form for consistent cache keys [apps/api/src/services/index.ts:175-210]().
- **Hash-based indexing:** Uses SHA-256 hashes as database keys [apps/api/src/scraper/scrapeURL/engines/index/index.ts:109-110]().
- **Hierarchical splits:** Creates URL and domain hierarchies for efficient querying [apps/api/src/scraper/scrapeURL/engines/index/index.ts:112-120]().
- **Index Cache (Dragonfly):** An LRU cache in front of the index database to reduce PostgreSQL load [apps/api/src/services/index-cache.ts:1-30]().
- **Search Index Integration:** Optionally forwards documents to a dedicated search service for full-text indexing [apps/api/src/services/indexing/index-worker.ts:22-24]().

Sources: [apps/api/src/services/index.ts:1-211](), [apps/api/src/scraper/scrapeURL/engines/index/index.ts:1-100]()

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

Sources: [apps/api/src/services/index.ts:175-211]()

### Hash Generation

URLs are hashed using SHA-256 to create fixed-length database keys. The normalized URL and its hierarchical splits are mapped to cryptographic hashes for efficient storage and querying in PostgreSQL index tables [apps/api/src/scraper/scrapeURL/engines/index/index.ts:109-121]().

Sources: [apps/api/src/scraper/scrapeURL/engines/index/index.ts:109-121](), [apps/api/src/services/index.ts:175-213]()

---

## URL and Domain Splits

To support hierarchical discovery and filtering (e.g., in the Map service), the system generates "splits" for both URLs and domains.

### URL Splits
Generates a list of parent paths via `generateURLSplits`. For `https://example.com/a/b/c`, it produces:
1. `https://example.com`
2. `https://example.com/a`
3. `https://example.com/a/b`
4. `https://example.com/a/b/c`

Sources: [apps/api/src/scraper/scrapeURL/engines/index/index.ts:112-113]()

### Domain Splits
Generates a list of domain levels using public suffix rules to respect organizational boundaries via `generateDomainSplits` [apps/api/src/scraper/scrapeURL/engines/index/index.ts:119-120]().

Sources: [apps/api/src/scraper/scrapeURL/engines/index/index.ts:119-120]()

---

## Index Storage Architecture

The system uses a two-tier storage model: PostgreSQL for metadata and Google Cloud Storage (GCS) for raw content.

### System Data Flow

Title: "IndexStorageDataFlow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Scraper["scrapeURL Orchestrator"]
        SendToIndex["sendDocumentToIndex()"]
    end
    
    subgraph "CodeEntitySpace"
        DBIndex[("dbIndex (PostgreSQL)")]
        IndexCache["useIndexCache / Dragonfly"]
        Worker["addIndexInsertJob()"]
        GCS[("storage / GCS Index Bucket")]
    end
    
    Scraper --> SendToIndex
    SendToIndex -- "addIndexInsertJob()" --> Worker
    Worker -- "processIndexInsertJobs()" --> DBIndex
    SendToIndex -- "saveIndexToGCS()" --> GCS
    DBIndex -.-> IndexCache
```

Sources: [apps/api/src/scraper/scrapeURL/engines/index/index.ts:56-188](), [apps/api/src/services/index.ts:33-167]()

### Metadata (PostgreSQL)
The database stores URL hashes, domain splits, and scrape configuration metadata. The `addIndexInsertJob` function queues these records for batch insertion [apps/api/src/scraper/scrapeURL/engines/index/index.ts:183-188]().

### Content (GCS)
Full document content (HTML, status codes, screenshot URLs) is stored in GCS at `{indexId}.json` via `saveIndexToGCS` [apps/api/src/services/index.ts:115-146](). If a screenshot URL is expired, the service automatically re-signs it using `getGcsScreenshotUrlResignReason` during `getIndexFromGCS` retrieval [apps/api/src/services/index.ts:56-87]().

Sources: [apps/api/src/services/index.ts:34-167](), [apps/api/src/scraper/scrapeURL/engines/index/index.ts:49-144]()

---

## Index Caching Layer (Dragonfly)

To avoid hitting PostgreSQL for every cache check, Firecrawl uses a Dragonfly (Redis-compatible) instance as an LRU cache [apps/api/src/services/index-cache.ts:1-30]().

### Variant Keys
Cache keys are derived from the URL hash and specific scrape options (mobile mode, ad blocking, stealth, location) via `deriveIndexVariantKey`. This ensures options mismatch does not serve invalid cached views [apps/api/src/services/index-cache.ts:18-30]().

### Negative Caching
Confirmed database misses can be cached as "negative" entries via `setCachedNegative` to prevent repeated DB lookups for non-existent URLs [apps/api/src/services/index-cache.ts:22-28]().

Sources: [apps/api/src/services/index-cache.ts:1-30](), [apps/api/src/scraper/scrapeURL/engines/index/index.ts:15-30]()

---

## Index Worker and Batch Processing

The `index-worker.ts` handles background tasks related to the index, including billing, pre-crawling, and batch processing of index insertions [apps/api/src/services/indexing/index-worker.ts:1-47]().

### Worker Job Distribution

Title: "IndexWorkerInternalDispatch"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Queue["BullMQ Index Queue"]
    end
    
    subgraph "CodeEntitySpace"
        Worker["index-worker.ts"]
        Billing["processBillingJobInternal()"]
        Precrawl["processPrecrawlJob()"]
        Insert["processIndexInsertJobs()"]
        Webhook["processWebhookInsertJobs()"]
    end
    
    Queue --> Worker
    Worker --> Billing
    Worker --> Precrawl
    Worker --> Insert
    Worker --> Webhook
```

Sources: [apps/api/src/services/indexing/index-worker.ts:1-47]()

### Pre-crawl System
The worker periodically queries the database for high-priority domains via `queryDomainsForPrecrawl` and triggers new crawl jobs to keep the index fresh [apps/api/src/services/indexing/index-worker.ts:20-25]().

Sources: [apps/api/src/services/indexing/index-worker.ts:1-47](), [apps/api/src/services/index.ts:5-13]()

---

## Search Index Integration

If enabled, the system forwards scraped documents to a standalone search service client (`getSearchIndexClient`) for full-text and search index publishing [apps/api/src/services/indexing/index-worker.ts:22-24]().

### Filtering and Publishing
Documents are vetted before publishing to the search index, filtering out non-200 responses, insufficient content lengths, or sensitive payloads (such as authenticated requests containing authorization or cookie headers).

Sources: [apps/api/src/services/indexing/index-worker.ts:22-25](), [apps/api/src/scraper/scrapeURL/engines/index/index.ts:1-100]()

---

## Implementation Details

### Key Functions
- `sendDocumentToIndex`: Main orchestrator for saving content to GCS and metadata to the insert queue [apps/api/src/scraper/scrapeURL/engines/index/index.ts:56-100]().
- `deriveIndexVariantKey`: Generates a unique cache key based on URL and scrape parameters [apps/api/src/services/index-cache.ts:18-30]().
- `filterIndexEntries`: Client-side filtering of cached entries to match age and capability requirements [apps/api/src/services/index-cache.ts:19-21]().
- `getIndexFromGCS`: Retrieves and re-signs documents from storage [apps/api/src/services/index.ts:33-113]().

### Database Integration
The service relies on several PostgreSQL RPCs and schema interactions:
- `queryMaxAge`: Determines how old a cached entry can be for a specific domain [apps/api/src/services/index.ts:15]().
- `indexGetRecent5`: Hot path for URL-to-ID lookups [apps/api/src/services/index.ts:15]().
- `processIndexInsertJobs`: Worker-side batch insertion of new index entries [apps/api/src/services/index.ts:5-12]().

Sources: [apps/api/src/services/index-cache.ts:1-30](), [apps/api/src/services/index.ts:1-211](), [apps/api/src/scraper/scrapeURL/engines/index/index.ts:1-189]()

---

# Page: Job Logging

# Job Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/fresh-feed.routes.test.ts](apps/api/src/__tests__/routes/fresh-feed.routes.test.ts)
- [apps/api/src/controllers/v2/map.ts](apps/api/src/controllers/v2/map.ts)
- [apps/api/src/lib/__tests__/fresh-feed-config.test.ts](apps/api/src/lib/__tests__/fresh-feed-config.test.ts)
- [apps/api/src/lib/gcs-jobs.test.ts](apps/api/src/lib/gcs-jobs.test.ts)
- [apps/api/src/lib/gcs-jobs.ts](apps/api/src/lib/gcs-jobs.ts)
- [apps/api/src/lib/zdr-queue.test.ts](apps/api/src/lib/zdr-queue.test.ts)
- [apps/api/src/lib/zdr-queue.ts](apps/api/src/lib/zdr-queue.ts)
- [apps/api/src/lib/zdrcleaner.test.ts](apps/api/src/lib/zdrcleaner.test.ts)
- [apps/api/src/lib/zdrcleaner.ts](apps/api/src/lib/zdrcleaner.ts)
- [apps/api/src/routes/fresh-feed.ts](apps/api/src/routes/fresh-feed.ts)
- [apps/api/src/services/logging/log_job.test.ts](apps/api/src/services/logging/log_job.test.ts)
- [apps/api/src/services/logging/log_job.ts](apps/api/src/services/logging/log_job.ts)
- [apps/api/src/services/rate-limiter.ts](apps/api/src/services/rate-limiter.ts)
- [apps/api/src/services/zdr-worker.ts](apps/api/src/services/zdr-worker.ts)

</details>



## Purpose and Scope

This document describes how job execution data, metadata, and results are logged, sanitized, and persisted across the Firecrawl system. It covers the logging infrastructure in `apps/api/src/services/logging/log_job.ts` [apps/api/src/services/logging/log_job.ts:1-192](), Pub/Sub publishing with retry policies, input sanitization in `apps/api/src/services/logging/sanitize.ts` [apps/api/src/services/logging/sanitize.ts:1-63](), Google Cloud Storage (GCS) result persistence in `apps/api/src/lib/gcs-jobs.ts` [apps/api/src/lib/gcs-jobs.ts:1-201](), and Zero Data Retention (ZDR) mode alongside automated asynchronous cleanup via `apps/api/src/lib/zdrcleaner.ts` [apps/api/src/lib/zdrcleaner.ts:1-115]() and `apps/api/src/lib/zdr-queue.ts` [apps/api/src/lib/zdr-queue.ts:1-100]().

Sources: [apps/api/src/services/logging/log_job.ts:1-192](), [apps/api/src/lib/gcs-jobs.ts:1-201](), [apps/api/src/lib/zdrcleaner.ts:1-115](), [apps/api/src/lib/zdr-queue.ts:1-100]()

## Logging Infrastructure & Pub/Sub Architecture

Job execution logs are handed to functions like `logRequest`, `logScrape`, `logSearch`, and `logExtract` in `apps/api/src/services/logging/log_job.ts` [apps/api/src/services/logging/log_job.ts:1-192](), which manages asynchronous publication to Google Cloud Pub/Sub topics mapped per table, backed by retry policies and metrics via `pubsubLogPublishTotal` [apps/api/src/services/logging/log_job.ts:28-29]().

**Diagram: Job Logging and Pub/Sub Pipeline**
```mermaid
graph TB
    subgraph "Execution Layer"
        Worker["runWebScraper.ts<br/>runWebScraper()"]
        Controller["API Controllers<br/>v2 endpoints"]
    end

    subgraph "Logging Service - log_job.ts"
        LogJob["logRequest / logScrape / logSearch"]
        GetPubSub["getPubSubClient()<br/>:171-192"]
        GetTopic["getTopic()<br/>:194-205"]
    end

    subgraph "Google Cloud Pub/Sub Client"
        PublishOpts["PUBSUB_PUBLISH_OPTIONS<br/>:141-155<br/>gaxOpts retry settings"]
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
Sources: [apps/api/src/services/logging/log_job.ts:141-205](), [apps/api/src/lib/pubsub-log-metrics.ts:1-21]()

The publication retry policy (`PUBSUB_PUBLISH_OPTIONS`) uses `google-gax` retry backoff settings configured with an initial delay of 250ms, multiplier of 2, max retry delay of 5,000ms, initial RPC timeout of 10,000ms, and total timeout of 30,000ms [apps/api/src/services/logging/log_job.ts:141-155]().

Sources: [apps/api/src/services/logging/log_job.ts:141-155]()

## Input Sanitization & Redaction

Log rows and text fields undergo deep sanitization and redaction before leaving the logging boundary (`apps/api/src/services/logging/sanitize.ts` [apps/api/src/services/logging/sanitize.ts:1-63]() and `apps/api/src/services/logging/redact.ts` [apps/api/src/services/logging/redact.ts:1-50]()). This ensures compatibility across disparate datastores:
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
Sources: [apps/api/src/services/logging/sanitize.ts:1-63]()

The `sanitizeLogData` function recursively traverses plain objects, arrays, and keys while preserving special types like `Date` and `Buffer` by reference [apps/api/src/services/logging/sanitize.ts:1-63]().

Sources: [apps/api/src/services/logging/sanitize.ts:1-63]()

## Zero Data Retention (ZDR) Mode and Cleanup

When Zero Data Retention is active, log emission and persistence are filtered to prevent sensitive user data from being written to persistent storage or external analytics. Furthermore, GCS result blobs and database records are scheduled for automated deletion.

**Diagram: Zero Data Retention Enforcement and Cleanup**
```mermaid
graph TB
    subgraph "Code Entity Space - ZDR Pipeline"
        LogJob["log_job.ts<br/>logSearch / logScrape"]
        GCSJobs["gcs-jobs.ts<br/>saveJobToGCS()"]
        ZDRQueue["zdr-queue.ts<br/>enqueueZdrCleanupJob()"]
        ZDRCleaner["zdrcleaner.ts<br/>cleanZdrRequest() / cleanZdrJob()"]
    end

    subgraph "Datastore / Storage"
        RabbitMQ["RabbitMQ Delay Queue<br/>zdr.cleanup.delayed.24h"]
        ClickHouse["ClickHouse<br/>request_children"]
        GCS["Google Cloud Storage<br/>Remove Blob"]
    end

    LogJob -->|ZeroDataRetention=true| GCSJobs
    GCSJobs -->|Enqueue 24h delay| ZDRQueue
    ZDRQueue --> RabbitMQ
    RabbitMQ -->|After 24h| ZDRCleaner
    ZDRCleaner --> ClickHouse
    ZDRCleaner --> GCS
```
Sources: [apps/api/src/services/logging/log_job.ts:1-192](), [apps/api/src/lib/gcs-jobs.ts:71-120](), [apps/api/src/lib/zdr-queue.ts:11-35](), [apps/api/src/lib/zdrcleaner.ts:55-115]()

When a ZDR job or request is saved to GCS via `saveJobToGCS` in `apps/api/src/lib/gcs-jobs.ts` [apps/api/src/lib/gcs-jobs.ts:71-120](), an asynchronous cleanup task is immediately enqueued into RabbitMQ (`zdr-queue.ts`) with a 24-hour TTL (`zdr.cleanup.delayed.24h`) [apps/api/src/lib/zdr-queue.ts:11-87](). After 24 hours, `zdrcleaner.ts` queries the `request_children` table in ClickHouse to gather all associated blob IDs (`getRequestBlobIds`) and concurrently deletes them from GCS (`removeBlobs`) [apps/api/src/lib/zdrcleaner.ts:19-81]() to guarantee data privacy compliance.

Sources: [apps/api/src/lib/gcs-jobs.ts:71-120](), [apps/api/src/lib/zdr-queue.ts:11-87](), [apps/api/src/lib/zdrcleaner.ts:19-81]()

## GCS Persistence

Large payloads such as scrape documents, search results, and extracted data are offloaded to Google Cloud Storage (GCS) using helper functions in `apps/api/src/lib/gcs-jobs.ts` (`saveScrapeToGCS`, `saveExtractToGCS`, `saveSearchToGCS`, `saveMapToGCS`, etc.) [apps/api/src/lib/gcs-jobs.ts:203-250](). These uploads implement resilience strategies with explicit backoff settings (`BACKOFF_PARAMS`, `BACKOFF_SLOWDOWN_PARAMS`) to handle rate limits and transient connection failures, alongside uniform filename partitioning using SHA-256 hashing for UUIDv7 identifiers (`idToFilename`) [apps/api/src/lib/gcs-jobs.ts:53-70]().

Sources: [apps/api/src/lib/gcs-jobs.ts:32-70](), [apps/api/src/lib/gcs-jobs.ts:203-250]()

---

# Page: Precrawl System

# Precrawl System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v2/parse.ts](apps/api/src/controllers/v2/parse.ts)
- [apps/api/src/lib/reserved-capacity.ts](apps/api/src/lib/reserved-capacity.ts)
- [apps/api/src/scraper/scrapeURL/engines/index/index.ts](apps/api/src/scraper/scrapeURL/engines/index/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFBackgroundRefresh.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFBackgroundRefresh.test.ts)
- [apps/api/src/services/index.ts](apps/api/src/services/index.ts)
- [apps/api/src/services/indexing/index-worker.ts](apps/api/src/services/indexing/index-worker.ts)

</details>



## Purpose and Scope

The Precrawl System is a proactive indexing mechanism that automatically identifies and crawls high-traffic domains to populate the index cache before users request them. This preemptive strategy reduces latency for subsequent user requests by ensuring frequently accessed content is already available in the index. This document details the domain priority calculation, budget allocation algorithms, and the lifecycle of a precrawl job within the worker system.

Sources: [apps/api/src/services/indexing/index-worker.ts:1-24]()

## Overview

The precrawl system runs as a periodic background job within the `index-worker`. It analyzes domain access patterns from the index database and proactively initiates crawls for popular URLs.

**Precrawl Execution Flow:**

```mermaid
flowchart TD
    PrecrawlQueue[""getPrecrawlQueue()""]
    Trigger[""Periodic Trigger""]
    Worker[""index-worker<br/>processPrecrawlJob""]
    QueryDomains[""queryDomainsForPrecrawl()<br/>RPC: query_domain_priority""]
    CalcBudget[""Calculate Total Budget<br/>Based on domain count""]
    QueryURLs[""Query Top URLs per Domain<br/>RPC: query_top_urls_for_domain""]
    AllocateBudget[""Allocate Budget<br/>Priority-weighted distribution""]
    SubmitCrawls[""Submit Crawl Jobs<br/>_addScrapeJobToBullMQ""]
    LogRequest[""logRequest()<br/>kind: crawl, origin: precrawl""]
    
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
    participant PJ as ""processPrecrawlJob""
    participant LR as ""logRequest""
    participant SC as ""saveCrawl""
    participant BQ as ""_addScrapeJobToBullMQ""
    
    PJ->>LR: ""logRequest(kind: crawl, origin: precrawl)""
    PJ->>SC: ""saveCrawl(crawlData)""
    PJ->>BQ: ""_addScrapeJobToBullMQ(kickoffJob)""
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
        Worker[""Worker(precrawl, processPrecrawlJob)""]
        BatchBilling[""Worker(billing, processBillingJobInternal)""]
        IndexLoop[""Interval: processIndexInsertJobs""]
        OMCELoop[""Interval: processOMCEJobs""]
    end

    PrecrawlQueue[("bullmq: precrawl")]
    DB[(postgresql: index db)]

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

- [apps/api/package.json](apps/api/package.json)
- [apps/api/pnpm-lock.yaml](apps/api/pnpm-lock.yaml)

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

    subgraph "Queues & Entrypoints"
        QW["QueueWorker apps/api/package.json:23"]
        SW["NuqWorker apps/api/package.json:25"]
        EW["ExtractWorker apps/api/package.json:35"]
        IW["IndexWorker apps/api/package.json:37"]
        ZW["ZdrWorker apps/api/package.json:39"]
    end

    API --> QW
    API --> SW
    API --> EW
    API --> IW
    API --> ZW
```
Sources: [apps/api/package.json:22-39]()

---

## Worker Types and Responsibilities

The system is partitioned into several worker types to allow for independent scaling and failure isolation. Each worker is defined as a separate entry point in the `package.json` scripts [apps/api/package.json:22-39]().

### 1. Queue Worker
The Queue Worker handles complex, multi-step asynchronous jobs that require significant time and LLM interaction, such as Deep Research loops and `llms.txt` file generation. It is managed via the `worker:production` script [apps/api/package.json:23]().

For details, see [Queue Worker](#12.1).

### 2. Scrape Worker and NuQ
The Scrape Worker is the primary engine for processing individual URL scrapes and large-scale crawls. It uses the **NuQ (Not Using Queues)** system, a specialized queue architecture backed by PostgreSQL and FoundationDB, along with dedicated prefetch and reconciler workers [apps/api/package.json:24-31]().

For details, see [Scrape Worker and NuQ](#12.2).

### 3. Index Worker
The Index Worker handles background maintenance and administrative tasks that keep the system running smoothly, including credit usage aggregation, precrawling high-priority domains, and periodic synchronization. It is launched via the `index-worker:production` script [apps/api/package.json:37]().

For details, see [Index Worker](#12.3).

### 4. Extract Worker
The Extract Worker specializes in LLM-powered data extraction. It transforms raw web content into structured JSON according to user-provided schemas. It is invoked via the `extract-worker:production` script [apps/api/package.json:35]().

For details, see [Extract Worker](#12.4).

### 5. URL Monitoring Worker
The URL Monitoring Worker manages scheduled tasks for users tracking changes on specific web pages. It handles scheduling, runner execution, diff computation, judgment checks, and notification delivery.

For details, see [URL Monitoring Worker](#12.5).

---

## System Coordination and Execution

All workers share a common infrastructure for resource management and observability, running either as dedicated container deployments or locally via script orchestration defined in `package.json` [apps/api/package.json:22-40]().

Diagram: "Worker Script Execution Hierarchy"
```mermaid
graph LR
    subgraph "Process Scripts"
        Pkg["apps/api/package.json"]
        Queue["worker:production apps/api/package.json:23"]
        Nuq["nuq-worker:production apps/api/package.json:25"]
        Extract["extract-worker:production apps/api/package.json:35"]
        Index["index-worker:production apps/api/package.json:37"]
    end

    Pkg --> Queue
    Pkg --> Nuq
    Pkg --> Extract
    Pkg --> Index
```
Sources: [apps/api/package.json:22-40]()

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

- [apps/api/src/services/queue-service.ts](apps/api/src/services/queue-service.ts)

</details>



## Overview and Scope

The queue service (`apps/api/src/services/queue-service.ts`) manages BullMQ queue definitions, Redis connections, and job addition wrappers for background workflows including Deep Research analysis, LLMs.txt generation, team billing, precrawling, and Firebill usage tracking retries [apps/api/src/services/queue-service.ts:1-138]().

Sources: [apps/api/src/services/queue-service.ts:1-138]()

## Queue Service Architecture

The service establishes a shared Redis connection using `ioredis` and exposes factory functions to instantiate and configure BullMQ queues with specific default job options [apps/api/src/services/queue-service.ts:17-138]().

Title: Queue Service Architecture and Redis Binding
```mermaid
graph TB
    subgraph "QueueServiceModule [apps/api/src/services/queue-service.ts]"
        RedisConn["getRedisConnection apps/api/src/services/queue-service.ts:17-27"]
        DRQueue["getDeepResearchQueue apps/api/src/services/queue-service.ts:64-82"]
        GenQueue["getGenerateLlmsTxtQueue apps/api/src/services/queue-service.ts:47-62"]
        BillQueue["getBillingQueue apps/api/src/services/queue-service.ts:84-99"]
        PrecrawlQueue["getPrecrawlQueue apps/api/src/services/queue-service.ts:123-138"]
        RetryQueue["getFirebillTrackRetryQueue apps/api/src/services/queue-service.ts:101-121"]
        ExtractAdd["addExtractJobToQueue apps/api/src/services/queue-service.ts:40-45"]
    end

    subgraph "RedisSubsystem"
        RedisClient["IORedisInstance apps/api/src/services/queue-service.ts:19-25"]
    end

    RedisConn --> RedisClient
    DRQueue --> RedisClient
    GenQueue --> RedisClient
    BillQueue --> RedisClient
    PrecrawlQueue --> RedisClient
    RetryQueue --> RedisClient
```

Sources: [apps/api/src/services/queue-service.ts:17-138]()

## Redis Connection Management

The `getRedisConnection` function creates a singleton `IORedis` connection using `config.REDIS_URL` configured with `maxRetriesPerRequest: null` [apps/api/src/services/queue-service.ts:17-27](). It attaches event listeners to log connection lifecycle events such as `connect`, `reconnecting`, and `error` [apps/api/src/services/queue-service.ts:22-24]().

Sources: [apps/api/src/services/queue-service.ts:17-27]()

## Queue Definitions and Configuration

Each queue is lazily instantiated with predefined names and job retention parameters [apps/api/src/services/queue-service.ts:29-138]().

| Queue Function | Queue Name Constant | Job Data Type | Retention Settings | Source Reference |
|---|---|---|---|---|
| `getDeepResearchQueue` | `"{deepResearchQueue}"` | `DeepResearchServiceOptions` | Complete: 25h, Fail: 25h | `[apps/api/src/services/queue-service.ts:30](), [apps/api/src/services/queue-service.ts:64-82]()` |
| `getGenerateLlmsTxtQueue` | `"{generateLlmsTxtQueue}"` | `any` | Complete: 25h, Fail: 25h | `[apps/api/src/services/queue-service.ts:29](), [apps/api/src/services/queue-service.ts:47-62]()` |
| `getBillingQueue` | `"{billingQueue}"` | `BillTeamJobData` | Complete: 1m, Fail: 1h | `[apps/api/src/services/queue-service.ts:31](), [apps/api/src/services/queue-service.ts:84-99]()` |
| `getFirebillTrackRetryQueue` | `"{firebillTrackRetryQueue}"` | `FirebillTrackRetryJobData` | Complete: 1h, Fail: 7 days | `[apps/api/src/services/queue-service.ts:33](), [apps/api/src/services/queue-service.ts:101-121]()` |
| `getPrecrawlQueue` | `"{precrawlQueue}"` | `any` | Complete: 24h, Fail: 24h | `[apps/api/src/services/queue-service.ts:32](), [apps/api/src/services/queue-service.ts:123-138]()` |

Title: Queue Routing and Job Lifecycle
```mermaid
graph LR
    subgraph "QueueRouting [apps/api/src/services/queue-service.ts]"
        DR["getDeepResearchQueue apps/api/src/services/queue-service.ts:64"]
        Gen["getGenerateLlmsTxtQueue apps/api/src/services/queue-service.ts:47"]
        Bill["getBillingQueue apps/api/src/services/queue-service.ts:84"]
        Retry["getFirebillTrackRetryQueue apps/api/src/services/queue-service.ts:101"]
        Pre["getPrecrawlQueue apps/api/src/services/queue-service.ts:123"]
    end

    subgraph "JobRetentionPolicies"
        DRRet["Retention25Hours"]
        BillRet["Retention1MinuteOr1Hour"]
        RetryRet["Retention7DaysFail"]
    end

    DR --> DRRet
    Gen --> DRRet
    Bill --> BillRet
    Retry --> RetryRet
    Pre --> DRRet
```

Sources: [apps/api/src/services/queue-service.ts:29-138]()

## Helper Functions

- `addExtractJobToQueue`: Acts as a bridge function forwarding extraction job requests to the dedicated extraction queue via `addExtractJob` [apps/api/src/services/queue-service.ts:40-45]().
- `FirebillTrackRetryJobData`: Represents unconfirmed usage events sent to Firebill with an accompanying `idempotencyKey` [apps/api/src/services/queue-service.ts:35-38]().

Sources: [apps/api/src/services/queue-service.ts:35-45]()

---

# Page: Scrape Worker and NuQ

# Scrape Worker and NuQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/package.json](apps/api/package.json)
- [apps/api/pnpm-lock.yaml](apps/api/pnpm-lock.yaml)
- [apps/api/src/services/worker/scrape-worker.ts](apps/api/src/services/worker/scrape-worker.ts)

</details>



## Purpose and Scope

The scrape worker (implemented via the NuQ system) is a high-performance background worker service responsible for executing web scraping, crawling, and kickoff jobs. It serves as the primary execution engine for Firecrawl's scraping requests, moving jobs from a queued state to completion by orchestrating the scraping pipeline and crawler logic.

This document details the scrape worker's implementation using the NuQ (Nu Queue) system, which provides a robust queuing architecture designed for high concurrency, transactional job processing, priority-based scheduling, and team-level concurrency management.

Sources: [apps/api/src/services/worker/scrape-worker.ts:147-186](), [apps/api/package.json:24-31]()

## Architecture and NuQ System

The scrape worker utilizes the NuQ queue system, which supports transactional job processing, priority-based scheduling, and team-level concurrency management across multiple backing stores like PostgreSQL and FoundationDB [apps/api/package.json:24-27]().

### System Overview

```mermaid
graph TB
    subgraph "JobEntry"
        API["crawlController"]
        QJ["queue-jobs.ts"]
    end

    subgraph "NuQBackend"
        PG["queue_scrape<br/>(nuq-postgres/nuq.sql)"]
        RMQ["RabbitMQ<br/>(nuq.ts)"]
    end

    subgraph "WorkerProcess"
        SW["scrape-worker.ts<br/>(processJob)"]
        Runner["nuq-worker-runner.ts"]
        WorkerMain["nuq-worker.ts"]
    end

    subgraph "ExecutionPipeline"
        Pipeline["runWebScraper.ts"]
        Crawler["WebCrawler"]
        Billing["billScrapeJob"]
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
**Sources**: [apps/api/src/services/worker/scrape-worker.ts:147-186](), [apps/api/package.json:24-27]()

### NuQ Backend Implementation

The system is designed to be backend-agnostic, supporting PostgreSQL and FoundationDB for persistence, alongside RabbitMQ or pub/sub channels for real-time job status notifications [apps/api/package.json:24-27]().

*   **PostgreSQL Backend**: Jobs are stored in dedicated queues with advanced features like `FOR UPDATE SKIP LOCKED` for atomic job fetching [apps/api/src/services/worker/scrape-worker.ts:147-186]().
*   **FoundationDB Backend**: Alternative high-throughput key-value backend (`nuq-fdb-worker.ts`) used for extreme scale operations [apps/api/package.json:26-27]().

Sources: [apps/api/package.json:24-27](), [apps/api/src/services/worker/scrape-worker.ts:147-186]()

## Job Processing Pipeline

The scrape worker processes jobs by calling internal handlers that act as the main orchestrator for different scrape modes (`single_urls`, `kickoff`, `sitemap`) [apps/api/src/services/worker/scrape-worker.ts:90-96]().

### Processing Logic Flow

```mermaid
sequenceDiagram
    participant Worker as scrape-worker.ts
    participant Pipeline as runWebScraper.ts
    participant Billing as billScrapeJob
    participant Webhook as WebhookService

    Worker->>Pipeline: startWebScraperPipeline()
    
    alt mode === "single_urls"
        Pipeline-->>Worker: Document / Scrape Results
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
**Sources**: [apps/api/src/services/worker/scrape-worker.ts:61-116](), [apps/api/src/services/worker/scrape-worker.ts:146-190]()

### Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `billScrapeJob` | [apps/api/src/services/worker/scrape-worker.ts:146]() | Resolves billing metadata, calculates credits, and bills the team. |
| `startWebScraperPipeline` | [apps/api/src/services/worker/scrape-worker.ts:61]() | Executes the main web scraper engine workflow. |
| `chargeKeylessCredits` | [apps/api/src/services/worker/scrape-worker.ts:63]() | Charges daily credit budgets for unauthenticated requests. |

Sources: [apps/api/src/services/worker/scrape-worker.ts:61-64](), [apps/api/src/services/worker/scrape-worker.ts:146-190]()

## Prefetch, Router, and Reconciler Workers

NuQ employs specialized background helper worker processes to manage queue throughput, routing, and state consistency across large-scale crawls.

*   **Router (`nuq-router.ts`)**: Decides the target queue backend and routes crawl batches.
*   **Prefetch Worker (`nuq-prefetch-worker.ts`)**: Batches and warms up job queues to ensure workers never starve [apps/api/package.json:28-29]().
*   **Reconciler Worker (`nuq-reconciler-worker.ts`)**: Cleans up stalled locks, handles timed-out backlogged items, and finalizes inconsistent crawl states [apps/api/package.json:30-31]().

Sources: [apps/api/package.json:28-31]()

## Crawl and Sitemap Logic

For crawl jobs, the worker interacts with `WebCrawler` and Redis to manage state and discover new URLs [apps/api/src/services/worker/scrape-worker.ts:68-97]().

*   **URL Discovery**: The worker uses `scrapeSitemap` to extract URLs from sitemap XML files [apps/api/src/services/worker/scrape-worker.ts:97]() and `generateURLPermutations` for variant handling [apps/api/src/services/worker/scrape-worker.ts:23]()
*   **Threat Protection**: During discovery, URLs are checked against threat policies via `checkUrlsAgainstThreatPolicy` [apps/api/src/services/worker/scrape-worker.ts:32](). Blocked URLs are recorded via `recordThreatBlocked` [apps/api/src/services/worker/scrape-worker.ts:21]().

Sources: [apps/api/src/services/worker/scrape-worker.ts:21-33](), [apps/api/src/services/worker/scrape-worker.ts:68-97]()

## Billing and Credit Management

The scrape worker is responsible for calculating and applying charges for every scraping operation via `billScrapeJob` [apps/api/src/services/worker/scrape-worker.ts:146]().

*   **Credit Calculation**: Costs are evaluated based on selected formats, required render engines, and metadata extraction overheads [apps/api/src/services/worker/scrape-worker.ts:170-190]().
*   **Keyless Tier**: Charges daily credit budgets against client IPs when requests are unauthenticated [apps/api/src/services/worker/scrape-worker.ts:193-196]().
*   **Autumn Integration**: The worker reports usage metrics to the billing layer through `autumnService` bindings [apps/api/src/services/worker/scrape-worker.ts:41-43]().

Sources: [apps/api/src/services/worker/scrape-worker.ts:41-43](), [apps/api/src/services/worker/scrape-worker.ts:146-198]()

## Database Schema and Queue Storage

The PostgreSQL and FoundationDB backends for NuQ use optimized schema indices for high-frequency job fetching and locking [apps/api/package.json:24-27]().

### Optimization Strategies
*   **Atomic Fetching**: Leverages row-level locking patterns (`FOR UPDATE SKIP LOCKED`) to distribute load across concurrent worker processes safely.
*   **Partial Indexes**: Uses status-filtered indexes to guarantee that worker prefetch queries execute efficiently even as dataset volumes scale.

Sources: [apps/api/package.json:24-27]()

## Development and Testing

The API package defines dedicated runner scripts for each worker type to spin them up individually or via local orchestration [apps/api/package.json:24-31]().

*   **NuQ Workers**: Spawns worker loops via `nuq-worker`, `nuq-fdb-worker`, `nuq-prefetch-worker`, and `nuq-reconciler-worker` [apps/api/src/services/worker/scrape-worker.ts:129-133]().
*   **Socket Agent Management**: Installs `cacheableLookup` for optimized DNS resolution across global HTTP/HTTPS agents [apps/api/src/services/worker/scrape-worker.ts:130-131]().

Sources: [apps/api/package.json:24-31](), [apps/api/src/services/worker/scrape-worker.ts:129-133]()

---

# Page: Index Worker

# Index Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v2/parse.ts](apps/api/src/controllers/v2/parse.ts)
- [apps/api/src/lib/reserved-capacity.ts](apps/api/src/lib/reserved-capacity.ts)
- [apps/api/src/scraper/scrapeURL/engines/index/index.ts](apps/api/src/scraper/scrapeURL/engines/index/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFBackgroundRefresh.test.ts](apps/api/src/scraper/scrapeURL/engines/pdf/__tests__/firePDFBackgroundRefresh.test.ts)
- [apps/api/src/services/index.ts](apps/api/src/services/index.ts)
- [apps/api/src/services/indexing/index-worker.ts](apps/api/src/services/indexing/index-worker.ts)

</details>



The Index Worker is a background worker process responsible for managing system maintenance tasks, including billing operations, precrawl orchestration, and periodic synchronization of cached content and database records [apps/api/src/services/indexing/index-worker.ts:1-58](). It operates via a hybrid execution model combining BullMQ queue consumers and interval-based batch processing loops.

## Overview and Purpose

The index worker acts as a bridge between high-throughput scraping pipelines and persistent storage layers (PostgreSQL and Google Cloud Storage). Its primary responsibilities include:
1. **Billing Operations**: Processing team credit deductions and executing batch billing aggregation [apps/api/src/services/indexing/index-worker.ts:56-135]().
2. **Precrawl Orchestration**: Analyzing domain access patterns via database RPC functions to proactively populate the URL index cache [apps/api/src/services/indexing/index-worker.ts:138-181]().
3. **Periodic Data Synchronization**: Running interval-based background loops to flush batched index insertions, webhook events, and browser session activities [apps/api/src/services/indexing/index-worker.ts:1-58]().

Sources: [apps/api/src/services/indexing/index-worker.ts:1-58]()

## Architecture and Execution Loop

The index worker runs continuously as a standalone Node.js process [apps/api/src/services/indexing/index-worker.ts:1-18](). It initializes BullMQ workers for dedicated queues (`billing`, `precrawl`) and executes concurrent interval-based polling for auxiliary tasks.

Diagram: Index Worker Component Architecture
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

Sources: [apps/api/src/services/indexing/index-worker.ts:1-58]()

## Billing Worker Implementation

The billing subsystem processes credit deduction operations. It handles two distinct job types via `processBillingJobInternal` [apps/api/src/services/indexing/index-worker.ts:56-135]():

- **`process-batch`**: Triggers batch processing of all accumulated billing operations by invoking `processBillingBatch()` [apps/api/src/services/indexing/index-worker.ts:75-78]().
- **`bill_team`**: Extracts team credit usage, metadata, and exchange event IDs, then queues the operation using `queueBillingOperation()` for batched persistence [apps/api/src/services/indexing/index-worker.ts:79-120]().

To prevent long-running batch operations from timing out, the worker continuously extends job locks using `job.extendLock()` at configured intervals [apps/api/src/services/indexing/index-worker.ts:67-70]().

Sources: [apps/api/src/services/indexing/index-worker.ts:56-135]()

## Precrawl System

The precrawl system proactively identifies high-value domains and scrapes their top URLs to warm the search and index caches [apps/api/src/services/indexing/index-worker.ts:138-181]().

Diagram: Precrawl Pipeline Code Flow
```mermaid
graph LR
    subgraph "Precrawl Pipeline [index-worker.ts]"
        Job["processPrecrawlJob()"]
        Domains["queryDomainsForPrecrawl()"]
        Urls["queryTopUrlsForDomain()"]
        Submit["_addScrapeJobToBullMQ()"]
    end

    subgraph "Database RPC [db/rpc.ts]"
        RPC1["queryDomainPriority"]
        RPC2["queryTopUrlsForDomain"]
    end

    Job --> Domains
    Domains --> RPC1
    RPC1 --> Urls
    Urls --> RPC2
    RPC2 --> Submit
    Submit -->|"BullMQ Job"| ScrapeQueue["Scrape Worker Queue"]
```

### Precrawl Workflow Details
1. **Domain Querying**: The worker queries domains using `queryDomainsForPrecrawl()`, filtering for priority scores and event thresholds [apps/api/src/services/indexing/index-worker.ts:20-20]().
2. **URL Retrieval**: For each selected domain, `queryTopUrlsForDomain()` retrieves top candidate URLs [apps/api/src/services/indexing/index-worker.ts:21-21]().
3. **Scrape Dispatch**: Jobs are dispatched via `_addScrapeJobToBullMQ()` with pre-crawl flags enabled [apps/api/src/services/indexing/index-worker.ts:34-34]() to populate GCS storage and the PostgreSQL index table [apps/api/src/services/index.ts:115-167]().

Sources: [apps/api/src/services/indexing/index-worker.ts:1-181](), [apps/api/src/services/index.ts:115-167]()

## Periodic Synchronization and Caching

The worker executes regular polling loops to manage state synchronization across persistence layers:

- **Index Insertion Queue**: Processed regularly via `processIndexInsertJobs()` to commit indexed document metadata to Supabase [apps/api/src/services/indexing/index-worker.ts:20-20]().
- **Webhook Inserts**: Processed via `processWebhookInsertJobs()` [apps/api/src/services/indexing/index-worker.ts:25-25]().
- **Browser Session Activity**: Reconciles active sessions via `reconcileBrowserSessions()` and `processBrowserSessionActivityJobs()` [apps/api/src/services/indexing/index-worker.ts:26-27]().

### Index Caching Layer
When documents are processed by `sendDocumentToIndex()`, cache validation keys are derived using cache utilities [apps/api/src/scraper/scrapeURL/engines/index/index.ts:56-100]() based on URL hashes, device types, and parameters [apps/api/src/scraper/scrapeURL/engines/index/index.ts:102-149](). Entries are stored in Google Cloud Storage via `saveIndexToGCS()` [apps/api/src/services/index.ts:115-167]() and inserted via `addIndexInsertJob()` [apps/api/src/scraper/scrapeURL/engines/index/index.ts:183-189]().

Sources: [apps/api/src/services/indexing/index-worker.ts:1-43](), [apps/api/src/scraper/scrapeURL/engines/index/index.ts:56-189](), [apps/api/src/services/index.ts:115-167]()

## Monitoring, Tracing, and Configuration

### Observability
Execution spans are tracked using OpenTelemetry instrumentation:
- `precrawl.job`: Traces precrawl execution runs, tracking configuration budgets and target domain metrics [apps/api/src/services/indexing/index-worker.ts:172-181]().
- `firecrawl-index-save-to-gcs`: Records storage latency and retry counts when persisting index records to Google Cloud Storage [apps/api/src/services/index.ts:130-137]().

### Configuration Reference
The worker's operational parameters are governed by environment variables:

| Variable | Purpose | Code Reference |
| :--- | :--- | :--- |
| `WORKER_LOCK_DURATION` | BullMQ job lock acquisition duration | [apps/api/src/services/indexing/index-worker.ts:44-44]() |
| `PRECRAWL_TEAM_ID` | Default team identifier for precrawl job allocation | [apps/api/src/services/indexing/index-worker.ts:169-169]() |
| `GCS_INDEX_BUCKET_NAME` | Google Cloud Storage bucket for full-text index payloads | [apps/api/src/services/index.ts:45-45]() |

Sources: [apps/api/src/services/indexing/index-worker.ts:44-48](), [apps/api/src/services/index.ts:45-52]()

---

# Page: Extract Worker

# Extract Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/package.json](apps/api/package.json)
- [apps/api/pnpm-lock.yaml](apps/api/pnpm-lock.yaml)
- [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts](apps/api/src/lib/extract/fire-0/llmExtract-f0.ts)

</details>



## Purpose and Scope

The `extract-worker` is a specialized background process responsible for executing LLM-powered data extraction jobs. It processes requests that require transforming unstructured web content into structured JSON data according to user-defined schemas. Unlike standard scrape workers, the Extract Worker orchestrates a multi-step pipeline involving URL discovery via mapping services, content scraping, prompt rephrasing, and recursive LLM completions.

Sources: [apps/api/src/services/extract-worker.ts:27-126](), [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:1-207]()

---

## Architecture and Data Flow

The Extract Worker operates as a consumer in a distributed queue system, utilizing RabbitMQ for job delivery and Redis for state tracking and result persistence.

### High-Level Job Lifecycle
1. **Job Acquisition**: The worker consumes `ExtractJobData` from the RabbitMQ extraction queue [apps/api/src/services/extract-worker.ts:16-20]().
2. **Extraction Execution**: It triggers extraction processing workflows to process payloads against target URLs [apps/api/src/services/extract-worker.ts:57-62]().
3. **State Management**: Progress and final results are updated in Redis via state management hooks [apps/api/src/services/extract-worker.ts:65-71]().
4. **Result Delivery**: Upon completion or failure, webhooks are dispatched using webhook senders [apps/api/src/services/extract-worker.ts:39-44](), [apps/api/src/services/extract-worker.ts:73-78]().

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
        F0Service["apps/api/src/lib/extract/fire-0/llmExtract-f0.ts"]
        LLMEx["apps/api/src/lib/extract/fire-0/llmExtract-f0.ts"]
    end

    Input --> Worker
    Worker --> F0Service
    F0Service --> LLMEx
    LLMEx --> LLM
    WorkerProc --> Worker
```
Sources: [apps/api/src/services/extract-worker.ts:27-126](), [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:1-207]()

---

## Extraction Pipeline & Prompt Building

The core logic handles schema normalization, token budgeting, and query optimization before interacting with language models.

### Schema Analysis and Normalization
Schemas are normalized using `normalizeSchema` to ensure strict typing and compatibility with structured output generators [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:46-94]().

### Token Management & Trimming
To prevent event loop blocking when processing large inputs, `trimToTokenLimit_F0` enforces character-level pre-trimming (`MAX_CHARS_PER_TOKEN`) before running tokenization through `tiktoken` [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:109-176]().

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        PromptInput["Unbounded_Extraction_Input"]
        TokenOptimization["Token_Budgeting_And_Trimming"]
    end

    subgraph "Code_Entity_Space"
        TrimFunc["trimToTokenLimit_F0"]
        Encoder["encoding_for_model"]
    end

    PromptInput --> TrimFunc
    TrimFunc --> Encoder
    Encoder --> TokenOptimization
```
Sources: [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:46-94](), [apps/api/src/lib/extract/fire-0/llmExtract-f0.ts:109-176]()

---

## Queue Management and Harness Integration

The extract worker relies on queue consumers and local harness orchestration.

### Queue Operations
- Main message handler wraps execution in job duration timers and webhook notifications [apps/api/src/services/extract-worker.ts:27-126]().
- Dead letter queue handlers manage poisoned or crashed jobs from the extraction queue [apps/api/src/services/extract-worker.ts:128-175]().

### Local Harness
In development environments managed by package scripts, the `extract-worker` process is spawned via `tsc-watch` using `apps/api/package.json` [apps/api/package.json:34-35]().

Sources: [apps/api/package.json:34-35](), [apps/api/src/services/extract-worker.ts:27-175]()

---

## Error Handling, Resilience, and Monitoring

The service exposes health and metrics interfaces via Express and integrates with OpenTelemetry tracing and Prometheus monitoring.

### Health and Metrics Endpoints
- `/health` and `/liveness`: Return container orchestrator status responses [apps/api/src/services/extract-worker.ts:181-186]().
- `/metrics`: Exposes Prometheus metrics via the metrics registry [apps/api/src/services/extract-worker.ts:187-189]().

### Graceful Shutdown
Upon receiving `SIGINT` or `SIGTERM`, the worker invokes queue shutdown hooks and telemetry flush mechanisms before exiting [apps/api/src/services/extract-worker.ts:206-225]().

Sources: [apps/api/src/services/extract-worker.ts:181-225]()

---

# Page: URL Monitoring Worker

# URL Monitoring Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts](apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts)
- [apps/api/src/__tests__/snips/v2/lib.ts](apps/api/src/__tests__/snips/v2/lib.ts)
- [apps/api/src/__tests__/snips/v2/monitor.test.ts](apps/api/src/__tests__/snips/v2/monitor.test.ts)
- [apps/api/src/__tests__/snips/v2/zdr.test.ts](apps/api/src/__tests__/snips/v2/zdr.test.ts)
- [apps/api/src/controllers/v2/monitor.ts](apps/api/src/controllers/v2/monitor.ts)
- [apps/api/src/services/integrations/slack/commands.ts](apps/api/src/services/integrations/slack/commands.ts)
- [apps/api/src/services/integrations/slack/messages.ts](apps/api/src/services/integrations/slack/messages.ts)
- [apps/api/src/services/integrations/slack/slack.test.ts](apps/api/src/services/integrations/slack/slack.test.ts)
- [apps/api/src/services/monitoring/judgeChange.telemetry.test.ts](apps/api/src/services/monitoring/judgeChange.telemetry.test.ts)
- [apps/api/src/services/monitoring/judgeChange.ts](apps/api/src/services/monitoring/judgeChange.ts)
- [apps/api/src/services/monitoring/scheduler.test.ts](apps/api/src/services/monitoring/scheduler.test.ts)
- [apps/api/src/services/monitoring/scheduler.ts](apps/api/src/services/monitoring/scheduler.ts)
- [apps/api/src/services/monitoring/store.ts](apps/api/src/services/monitoring/store.ts)
- [apps/api/src/services/monitoring/types.ts](apps/api/src/services/monitoring/types.ts)
- [apps/api/src/services/notification/monitoring_alert_pages.ts](apps/api/src/services/notification/monitoring_alert_pages.ts)
- [apps/api/src/services/notification/monitoring_email.test.ts](apps/api/src/services/notification/monitoring_email.test.ts)
- [apps/api/src/services/notification/monitoring_email.ts](apps/api/src/services/notification/monitoring_email.ts)
- [apps/api/src/services/notification/monitoring_slack.test.ts](apps/api/src/services/notification/monitoring_slack.test.ts)
- [apps/api/src/services/notification/monitoring_slack.ts](apps/api/src/services/notification/monitoring_slack.ts)

</details>



The URL Monitoring Worker is a specialized background task executor responsible for running scheduled monitoring checks. It manages the complete lifecycle of a "Monitor Check"—triggering target scrapes, crawls, or searches, comparing results against historical snapshots (`monitor_pages`) via diff computation, leveraging LLMs (`judgeChange.ts`) to judge whether changes are semantically meaningful based on user goals, and delivering payload events through webhooks, Slack, or email `[apps/api/src/services/monitoring/runner.ts:32-57](), [apps/api/src/services/notification/monitoring_email.ts:29-103]()`.

---

## System Overview

The monitoring execution loop operates as a distributed state machine traversing scheduling, execution, diff analysis, judgment, and reporting phases. It integrates with target runners and workers while maintaining isolated database records in PostgreSQL via Drizzle `[apps/db/schema.ts]()` and ephemeral state tracking in Redis `[apps/api/src/services/monitoring/runner.ts:65-66]()`.

### Monitoring Lifecycle Data Flow

The following diagram maps high-level monitoring concepts to the underlying code entities responsible for processing checks.

**Diagram: Monitoring Lifecycle Data Flow and Code Entities**

```mermaid
graph TD
    subgraph SchedulingAndTriggering
        RPC["claimDueMonitors"] --> Sched["scheduler.ts:enqueueDueMonitorChecks"]
        Sched --> Queue["queue.ts:addMonitorCheckJob"]
    end

    subgraph ExecutionPhase
        Queue --> Consumer["queue.ts:consumeChannel"]
        Consumer --> Runner["runner.ts:processMonitorCheck"]
        Runner --> ScrapeWorker["scrape-worker.ts:processJobInternal"]
        Runner --> SearchRunner["search/run.ts:runSearchTarget"]
    end

    subgraph AnalysisAndReporting
        ScrapeWorker --> Recorder["results.ts:persistMonitorCheckError"]
        Recorder --> DiffOrch["diff-orchestrator.ts:computeAndPersistPageDiff"]
        DiffOrch --> Judge["judgeChange.ts:judgeChange"]
        SearchRunner --> SearchJudge["search/judge.ts:buildJudgePrompt"]
        
        Runner --> Webhook["webhook/index.ts:createWebhookSender"]
        Runner --> Email["monitoring_email.ts:sendMonitoringEmailSummary"]
        Runner --> Slack["monitoring_slack.ts:sendSlackNotification"]
    end

    subgraph PersistentStorage
        DB[(PostgreSQL)]
        GCS[(GCS)]
        Redis[(Redis)]
    end

    Runner -- "updates status" --> DB
    Recorder -- "upsertMonitorPage" --> DB
    DiffOrch -- "saveMonitorDiffArtifact" --> GCS
```
Sources: `[apps/api/src/services/monitoring/scheduler.ts:45-79](), [apps/api/src/services/monitoring/runner.ts:32-57](), [apps/api/src/services/monitoring/results.ts:77-123]()`

---

## Core Components and Scheduler

### Scheduler and Queue Management (`scheduler.ts`)
The scheduler evaluates and enqueues due monitoring checks using distributed locking and lease mechanisms:
*   **Due Claiming**: `claimDueMonitors` atomically claims monitors whose `next_run_at` timestamp has passed, assigning a worker ID and lease duration `[apps/api/src/services/monitoring/scheduler.ts:75-79]()`.
*   **Overlap Protection**: If a monitor's `current_check_id` is still active, the scheduler handles overlapping checks by evaluating staleness or skipping execution with `skipped_overlap` status `[apps/api/src/services/monitoring/scheduler.ts:88-143]()`.
*   **Zero Data Retention Enforcement**: Monitors cannot run for teams that enforce Zero Data Retention (ZDR). `monitorRefusedForZdr` checks team flags, pausing the monitor and setting an error if violated `[apps/api/src/services/monitoring/scheduler.ts:40-49](), [apps/api/src/services/monitoring/scheduler.ts:98-127]()`.

### Target Validation and Schema (`types.ts`)
Monitors support multiple target types configured via `createMonitorBaseSchema`:
*   **Scrape Targets**: Direct URLs with custom `scrapeOptions` `[apps/api/src/services/monitoring/types.ts:20-25]()`.
*   **Crawl Targets**: Root URLs with `crawlOptions` and recursive discovery rules `[apps/api/src/services/monitoring/types.ts:27-37]()`.
*   **Search Targets**: Query strings, search windows (`5m` to `7d`), and domain include/exclude filters `[apps/api/src/services/monitoring/types.ts:53-91]()`.

Sources: `[apps/api/src/services/monitoring/scheduler.ts:40-143](), [apps/api/src/services/monitoring/types.ts:20-91]()`

---

## Change Judgment and AI Integration (`judgeChange.ts`)

The monitoring worker employs LLMs (`gemini-3.5-flash`) to analyze markdown or structural JSON diffs against the user's specific `goal` `[apps/api/src/services/monitoring/judgeChange.ts:15-66](), [apps/api/src/services/monitoring/judgeChange.ts:131]()`.

### Judgment Structure and Decision Rules

The `judgeChange` function enforces strict JSON return structures without prose or code fences, evaluating whether changes matter to the user's explicit goal while ignoring common noise (timestamps, view counters, session IDs, formatting quirks) `[apps/api/src/services/monitoring/judgeChange.ts:17-49]()`.

| Component / Function | Role / Schema | Code Reference |
| :--- | :--- | :--- |
| `judgeChange` | Evaluates page diffs for semantic relevance and returns a `JudgmentResult` | `[apps/api/src/services/monitoring/judgeChange.ts:75-121]()` |
| `buildJudgePrompt` | Constructs system and user prompts for search result evaluation | `[apps/api/src/services/monitoring/search/judge.ts:7-12]()` |
| `MeaningfulChangeEvent` | Structured array schema tracking `added`, `removed`, or `changed` entities with verbatim before/after excerpts | `[apps/api/src/services/monitoring/judgeChange.ts:68-73]()` |

### OpenTelemetry Telemetry Integration
LLM evaluation calls are instrumented via OpenTelemetry and the AI SDK. Spans capture function identifiers (`monitor/judgeChange`), job metadata (`teamId`, `monitorId`, `jobId`), token usage breakdowns, and Vertex billing labels while respecting zero-data retention settings `[apps/api/src/services/monitoring/judgeChange.telemetry.test.ts:153-215]()`.

Sources: `[apps/api/src/services/monitoring/judgeChange.ts:15-80](), [apps/api/src/services/monitoring/judgeChange.telemetry.test.ts:153-215]()`

---

## Notification Delivery

The monitoring system dispatches alerts via webhooks, Slack, and email based on monitor configuration.

### Email Notification Pipeline (`monitoring_email.ts`)
*   **Template Rendering**: Generates HTML summaries using `buildHtml`, rendering diff blocks with line limits (`DIFF_MAX_LINES_PER_PAGE`) and character truncations `[apps/api/src/services/notification/monitoring_email.ts:47-78]()`.
*   **Recipient Verification**: Manages recipient subscription rows (`email_recipients`), confirmation tokens (`buildRecipientConfirmationUrl`), and unsubscribe actions (`buildRecipientUnsubscribeUrl`) routed through Firecrawl web flows to prevent passive scanner consumption `[apps/api/src/services/notification/monitoring_email.ts:161-177]()`.

### Slack and Webhook Integration
*   **Slack Commands**: The Slack integration supports slash commands (`/monitor watch`, `list`, `get`, `checks`, `run`, `pause`, `resume`) to manage monitors directly from channels `[apps/api/src/services/integrations/slack/commands.ts:160-175]()`.
*   **Webhook Logs**: Webhook deliveries record payload outcomes, status codes, and error traces, which are overlaid onto API response serializations via `overlayWebhookLog` `[apps/api/src/services/controllers/v2/monitor.ts:127-157]()`.

Sources: `[apps/api/src/services/notification/monitoring_email.ts:47-177](), [apps/api/src/services/integrations/slack/commands.ts:160-175](), [apps/api/src/controllers/v2/monitor.ts:127-157]()`

---

## Credit Estimation and Stale Management

### Credit Calculations and Store Operations
Monitoring costs are estimated prior to execution and reconciled against actual page metrics via store methods:
*   `estimateMonitorCreditsPerRun` estimates base scrape usage, PDF extractions, change tracking overhead, and AI judge allowances `[apps/api/src/services/monitoring/store.ts:202-217]()`.
*   `calculateMonitorCheckActualCredits` computes final billed credits from recorded page runs `[apps/api/src/services/monitoring/store.ts:40-41]()`.
*   `hashMonitorUrl` generates SHA-256 binary hashes for rapid URL lookups inside `monitor_pages` `[apps/api/src/services/monitoring/store.ts:46-48]()`.

### Stale Job Management (`stale.ts`, `scheduler.ts`)
To prevent resource starvation from hanging tasks, the system implements staleness detection:
*   `isMonitorCheckStale` evaluates whether a check has exceeded running thresholds (1 hour for standard checks, 10 minutes for search-only checks) `[apps/api/src/services/monitoring/stale.ts:54]()`.
*   Stale checks are transitioned to terminal failed states, releasing active execution locks `[apps/api/src/services/monitoring/scheduler.ts:182-210]()`.

Sources: `[apps/api/src/services/monitoring/store.ts:39-48](), [apps/api/src/services/monitoring/store.ts:202-217](), [apps/api/src/services/monitoring/stale.ts:54]()`

---

# Page: Development and Operations

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-api-core.yml](.github/workflows/test-api-core.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/api/native/src/html.rs](apps/api/native/src/html.rs)
- [apps/api/src/lib/crawl-redis.test.ts](apps/api/src/lib/crawl-redis.test.ts)
- [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts](apps/api/src/scraper/WebScraper/__tests__/utils.test.ts)
- [apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts](apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts)
- [apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts](apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts)
- [apps/api/vitest.core.config.ts](apps/api/vitest.core.config.ts)
- [apps/api/vitest.core.setup.ts](apps/api/vitest.core.setup.ts)

</details>



This page provides a high-level guide for developers contributing to the Firecrawl codebase and operators managing self-hosted deployments. It covers the core development workflow, technology stack, testing infrastructure, CI/CD pipelines, observability systems, and integration options.

For step-by-step configuration and detailed subsystem guides, refer to the child pages:
- [Local Development Setup](#13.1) — Step-by-step guide for setting up local development with Docker Compose, the harness runner, test-site, and contributing guidelines
- [Technology Stack](#13.2) — Document core dependencies, frameworks, Rust native bindings, the apps/local Rust CLI, Go services, and version requirements
- [Testing](#13.3) — Explain test suites (Vitest/Jest, snips e2e, unit tests, route tests, load testing) and test infrastructure helpers
- [CI/CD Pipelines](#13.4) — Document GitHub Actions workflows for building images, deploying services, publishing SDKs, dependency auditing, and version checks
- [Monitoring and Observability](#13.5) — Document Sentry, OpenTelemetry spans, Prometheus/admin metrics, AI usage telemetry, PostHog analytics, and ZDR filtering
- [Webhooks, Notifications, and Integrations](#13.6) — Explain webhook configuration, HMAC auth, email notifications, Slack integration, World ID, and SIEM logging to Azure Sentinel
- [Examples, Skills, and CLI](#13.7) — Overview of the examples/ directory, Kubernetes/Helm examples, firecrawl-cli, skills/ agent skill packs, and workflow references

---

## Local Development Setup

Local development relies on Node.js and the test harness runner to orchestrate the Express API server, background services, and local dependencies like Redis, PostgreSQL, and RabbitMQ [CONTRIBUTING.md:16-28](). Developers can use `pnpm start` within `apps/api` or leverage the harness for test suites [CONTRIBUTING.md:20-28,39-54]().

For a complete walkthrough of environment variables, database connections, and contributing workflows, see [Local Development Setup](#13.1).

Diagram: Local Development Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        Harness["API Harness Runner"]
        ApiServer["API Server"]
        Workers["Background Workers"]
    end

    subgraph "Code Entity Space"
        HarnessScript["apps/api/src/harness.ts"]
        IndexServer["apps/api/src/index.ts"]
        DockerCompose["Docker Compose Dependencies"]
    end

    Harness -->|"Spawns"| HarnessScript
    HarnessScript -->|"Manages"| IndexServer
    HarnessScript -->|"Starts"| DockerCompose
```

Sources: [CONTRIBUTING.md:16-54]()

---

## Technology Stack

Firecrawl is built with a high-throughput TypeScript backend powered by Express, BullMQ for distributed queueing, and native Rust bindings (`@mendable/firecrawl-rs` and native napi modules) for performance-critical text rendering and parsing pipelines [apps/api/native/src/html.rs:54-66]() [.github/workflows/test-api-core.yml:46-60]().

For a full breakdown of runtime versions, frameworks, and native dependencies, see [Technology Stack](#13.2).

Diagram: Technology Stack Integration
```mermaid
graph LR
    subgraph "Natural Language Space"
        CoreRuntime["Core Runtime"]
        TaskQueue["Task Queue"]
        NativeEngine["Native Rust Bindings"]
    end

    subgraph "Code Entity Space"
        Node["Node.js 22"]
        BullMQ["BullMQ Queue"]
        RustPkg["apps/api/native/src/html.rs"]
    end

    CoreRuntime --- Node
    TaskQueue --- BullMQ
    NativeEngine --- RustPkg
```

Sources: [apps/api/native/src/html.rs:54-66](), [.github/workflows/test-api-core.yml:33-60]()

---

## Testing

Testing is organized into core unit tests, integration suites, and end-to-end snippets using **Vitest** configuration files like `vitest.core.config.ts` [apps/api/vitest.core.config.ts:1-156](). Specialized npm scripts handle isolated test suites and harness-managed integration runs [CONTRIBUTING.md:39-64]().

For detailed test runner commands, helper utilities, and load testing instructions, see [Testing](#13.3).

Diagram: Testing Infrastructure
```mermaid
graph TD
    subgraph "Natural Language Space"
        CoreSuite["Core Unit Tests"]
        VitestConfig["Vitest Configuration"]
    end

    subgraph "Code Entity Space"
        TestCore["apps/api/vitest.core.config.ts"]
        TestSetup["apps/api/vitest.core.setup.ts"]
        Workflow[".github/workflows/test-api-core.yml"]
    end

    CoreSuite --> TestCore
    VitestConfig --> TestSetup
    CoreSuite --> Workflow
```

Sources: [apps/api/vitest.core.config.ts:1-156](), [apps/api/vitest.core.setup.ts:1-15](), [.github/workflows/test-api-core.yml:1-99]()

---

## CI/CD Pipelines

Automated GitHub Actions workflows oversee continuous integration, such as running core unit tests [.github/workflows/test-api-core.yml:1-99](), dependency auditing, container image publishing, and SDK releases.

For comprehensive documentation on build pipelines and deployment workflows, see [CI/CD Pipelines](#13.4).

Sources: [.github/workflows/test-api-core.yml:1-99]()

---

## Monitoring and Observability

The platform incorporates error reporting, telemetry, and metrics export to maintain system health under high loads. Sentry handles error tracking, Prometheus exports operational metrics, and Winston manages structured logging.

For information on spans, custom metrics, and Zero-Downtime-Reindexing (ZDR) filtering, see [Monitoring and Observability](#13.5).

Sources: [CONTRIBUTING.md:67-78]()

---

## Webhooks, Notifications, and Integrations

Event-driven notifications support HMAC-authenticated webhooks, real-time WebSocket updates, email delivery, and billing lifecycle integrations.

For webhook configuration specifics and SIEM logging integrations, see [Webhooks, Notifications, and Integrations](#13.6).

Sources: [CONTRIBUTING.md:70-78]()

---

## Examples, Skills, and CLI

The repository includes a suite of usage examples, Kubernetes/Helm deployment templates, agent skill packs (`skills/`), and CLI utilities to assist operators and developers.

For a comprehensive index of reference templates and workflow examples, see [Examples, Skills, and CLI](#13.7).

Sources: [CONTRIBUTING.md:1-12]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-api-core.yml](.github/workflows/test-api-core.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/api/native/src/html.rs](apps/api/native/src/html.rs)
- [apps/api/pnpm-workspace.yaml](apps/api/pnpm-workspace.yaml)
- [apps/api/src/lib/crawl-redis.test.ts](apps/api/src/lib/crawl-redis.test.ts)
- [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts](apps/api/src/scraper/WebScraper/__tests__/utils.test.ts)
- [apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts](apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts)
- [apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts](apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts)
- [apps/api/vitest.core.config.ts](apps/api/vitest.core.config.ts)
- [apps/api/vitest.core.setup.ts](apps/api/vitest.core.setup.ts)
- [apps/test-site/package.json](apps/test-site/package.json)
- [apps/test-site/pnpm-lock.yaml](apps/test-site/pnpm-lock.yaml)
- [apps/test-site/pnpm-workspace.yaml](apps/test-site/pnpm-workspace.yaml)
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

- [.github/workflows/publish-local.yml](.github/workflows/publish-local.yml)
- [.github/workflows/test-local.yml](.github/workflows/test-local.yml)
- [apps/api/native/src/document.rs](apps/api/native/src/document.rs)
- [apps/api/package.json](apps/api/package.json)
- [apps/api/pnpm-lock.yaml](apps/api/pnpm-lock.yaml)
- [apps/local/.gitignore](apps/local/.gitignore)
- [apps/local/Cargo.lock](apps/local/Cargo.lock)
- [apps/local/Cargo.toml](apps/local/Cargo.toml)
- [apps/local/README.md](apps/local/README.md)
- [apps/local/build.rs](apps/local/build.rs)
- [apps/local/rustfmt.toml](apps/local/rustfmt.toml)
- [apps/local/scripts/vendor-native.sh](apps/local/scripts/vendor-native.sh)
- [apps/local/src/browser.rs](apps/local/src/browser.rs)
- [apps/local/src/cloud.rs](apps/local/src/cloud.rs)
- [apps/local/src/main.rs](apps/local/src/main.rs)
- [apps/local/src/scrape.rs](apps/local/src/scrape.rs)
- [apps/local/src/serve.rs](apps/local/src/serve.rs)

</details>



## Purpose and Scope

This wiki page documents the core dependencies, frameworks, Rust native bindings, the `apps/local` Rust CLI, Go services, and exact version requirements across the Firecrawl repository. It serves as a technical reference for architectural components, backend services, scraping engines, and native integration layers.

---

## Core Runtime Requirements

Firecrawl utilizes a multi-language architecture combining Node.js/TypeScript for high-level orchestration, API routing, and AI workflows, with Rust for high-performance scraping, native DOM manipulation, document conversion, and the standalone `apps/local` CLI.

| Component | Version Requirement | Notes |
|-----------|-------------------|-------|
| Node.js | `^22.19.1` | Primary runtime environment for the API and background workers [apps/api/package.json:57]() |
| TypeScript | `npm:@typescript/typescript6@6.0.2` / `typescript-7` | Language compiler and type checker [apps/api/package.json:150-151]() |
| Rust (API Native & CLI) | `Edition 2021` (`1.75+`) | Native N-API modules (`@mendable/firecrawl-rs`) and standalone `firecrawl-local` binary [apps/local/Cargo.toml:4]() |
| Package Manager | `pnpm` (Workspace) | Monorepo package management [apps/api/pnpm-lock.yaml:6]() |

Sources: [apps/api/package.json:57](), [apps/api/package.json:150-151](), [apps/local/Cargo.toml:4](), [apps/api/pnpm-lock.yaml:6]()

---

## Web Frameworks and API Layer

The core API service (`apps/api`) is built on **Express 5** with WebSocket support. For local execution and standalone CLI use, Firecrawl includes a native Rust HTTP server using **Axum**.

```mermaid
graph TB
    subgraph "Code Entity Space - API Routers"
        Express["express:5.2.1"]
        ExpressWS["express-ws:5.0.2"]
        AxumServer["axum:0.8 (apps/local/src/serve.rs)"]
        GateMiddleware["gate(State<AppState>, Request, Next)"]
        ZodValidator["zod:4.6.7 (Runtime Validation)"]
    end
    
    Express --> ExpressWS
    AxumServer --> GateMiddleware
    GateMiddleware --> ZodValidator
```

### Primary Framework Components
- **Express** (`5.2.1`): Core HTTP routing engine for the primary cloud backend [apps/api/package.json:117]().
- **express-ws** (`^5.0.2`): WebSocket integration for real-time job monitoring and event streaming [apps/api/package.json:118]().
- **Axum** (`0.8`): High-performance asynchronous HTTP server framework powering `firecrawl-local serve` in `apps/local/src/serve.rs` [apps/local/Cargo.toml:49](), [apps/local/src/serve.rs:18-26]().
- **Zod** (`4.6.7`): Strict runtime type validation and schema definitions [apps/api/package.json:157]().

Sources: [apps/api/package.json:117-118](), [apps/api/package.json:157](), [apps/local/Cargo.toml:49](), [apps/local/src/serve.rs:18-26]()

---

## Queue and Worker System

Background task processing, batch scraping, and crawl orchestration rely on distributed queues and concurrent workers.

```mermaid
graph LR
    subgraph "Queue Infrastructure"
        BullMQ["bullmq:5.56.7"]
        IORedis["ioredis:5.6.1"]
        FoundationDB["foundationdb:2.0.1"]
    end
    
    subgraph "Worker Processes [apps/api/package.json]"
        QueueWorker["queue-worker.js"]
        NuqWorker["nuq-worker.js"]
        ExtractWorker["extract-worker.js"]
        IndexWorker["index-worker.js"]
        ZdrWorker["zdr-worker.js"]
    end
    
    BullMQ --> IORedis
    FoundationDB --> NuqWorker
    BullMQ --> QueueWorker
    BullMQ --> ExtractWorker
    BullMQ --> IndexWorker
    BullMQ --> ZdrWorker
```

- **BullMQ** (`^5.56.7`): Redis-backed distributed job queue [apps/api/package.json:106]().
- **ioredis** (`^5.6.1`): Redis client for state synchronization and queue storage [apps/api/package.json:123]().
- **FoundationDB** (`^2.0.1`): High-throughput key-value store utilized by NuQ workers (`nuq-fdb-worker.js`) [apps/api/package.json:26](), [apps/api/package.json:119]().
- **Workers**: Managed via `tsc-watch` and entrypoints such as `queue-worker.js`, `nuq-worker.js`, `extract-worker.js`, `index-worker.js`, and `zdr-worker.js` [apps/api/package.json:22-39]().

Sources: [apps/api/package.json:22-39](), [apps/api/package.json:106](), [apps/api/package.json:119](), [apps/api/package.json:123]()

---

## AI and LLM Integration

Firecrawl integrates with multiple AI providers using the Vercel AI SDK to power data extraction, structural parsing, and deep research agents.

| Integration | Package | Version |
|---|---|---|
| Unified AI SDK | `ai` | `7.0.173` [apps/api/package.json:98]() |
| Anthropic | `@ai-sdk/anthropic` | `^4.0.105` [apps/api/package.json:72]() |
| OpenAI | `@ai-sdk/openai` | `4.0.118` [apps/api/package.json:78]() |
| Google Vertex / GenAI | `@ai-sdk/google` | `^4.0.121` [apps/api/package.json:75]() |
| Tokenization | `@dqbd/tiktoken` | `^1.0.22` [apps/api/package.json:85]() |
| JSON Repair | `jsonrepair` | `^3.14.0` [apps/api/package.json:128]() |

Sources: [apps/api/package.json:72](), [apps/api/package.json:75](), [apps/api/package.json:78](), [apps/api/package.json:85](), [apps/api/package.json:98](), [apps/api/package.json:128]()

---

## Web Scraping Engine and Rust Native Bindings

Content extraction, document conversion, and HTML sanitization leverage high-performance Rust native libraries compiled either as N-API modules (`@mendable/firecrawl-rs`) or embedded within the `apps/local` standalone CLI.

```mermaid
graph TB
    subgraph "Code Entity Space - Native Processing Pipeline"
        DocumentModule["convert_document_to_markdown<br/>(apps/api/native/src/document.rs)"]
        AnyDoc["anydoc:0.2.2"]
        Roxmltree["roxmltree:0.20.0"]
        LolHtml["lol_html:2.6.0"]
        Kuchikiki["kuchikiki:0.8.2"]
        Chromiumoxide["chromiumoxide:0.9<br/>(apps/local/src/browser.rs)"]
    end
    
    DocumentModule --> AnyDoc
    AnyDoc --> Roxmltree
    LolHtml --> Kuchikiki
    Chromiumoxide --> NetWatch["NetWatch (CDP Event Listener)"]
```

### Key Rust Libraries & Modules
- **`anydoc`** (`0.2.2`): Document format detection and conversion (DOCX, ODT, PDF, EPUB) implemented in `apps/api/native/src/document.rs` [apps/local/Cargo.toml:58](), [apps/api/native/src/document.rs:53-66]().
- **`lol_html`** (`2.6.0`) & **`kuchikiki`** (`0.8.2`): Fast streaming DOM rewrite and tree manipulation [apps/local/Cargo.toml:35-36]().
- **`chromiumoxide`** (`0.9`): Headless Chrome DevTools Protocol (CDP) client managing browser sessions and network interception (`NetWatch`) in `apps/local/src/browser.rs` [apps/local/Cargo.toml:56](), [apps/local/src/browser.rs:98-107]().
- **`mimalloc`** (`0.1.52`): Global allocator configured for high-throughput DOM parsing performance in `apps/local/src/main.rs` [apps/local/src/main.rs:19-20](), [apps/local/Cargo.toml:63]().

Sources: [apps/local/Cargo.toml:35-36](), [apps/local/Cargo.toml:56](), [apps/local/Cargo.toml:58](), [apps/local/Cargo.toml:63](), [apps/api/native/src/document.rs:53-66](), [apps/local/src/main.rs:19-20](), [apps/local/src/browser.rs:98-107]()

---

## Data Storage, Indexing, and Networking

- **PostgreSQL & Drizzle ORM**: Relational persistence managed via `pg` (`^8.16.3`) and `drizzle-orm` (`1.0.0-rc.3`) [apps/api/package.json:114](), [apps/api/package.json:138]().
- **Object Storage**: `@google-cloud/storage` (`^7.21.0`) for raw payloads and snapshots [apps/api/package.json:88]().
- **HTTP Client**: `undici` (`7.30.1`) providing high-performance HTTP/1.1 and HTTP/2 transport [apps/api/package.json:152]().
- **Billing & Cloud Transport**: `autumn-js` (`1.2.55`) for customer subscription and credit management [apps/api/package.json:103]().

Sources: [apps/api/package.json:88](), [apps/api/package.json:103](), [apps/api/package.json:114](), [apps/api/package.json:138](), [apps/api/package.json:152]()

---

## Development, CI/CD, and Testing Operations

- **Test Framework**: `vitest` (`^4.1.12`) for unit and integration testing [apps/api/package.json:69]().
- **Bundler**: `esbuild` (`^0.28.1`) for rapid code bundling [apps/api/package.json:115]().
- **CI Workflows**: GitHub Actions workflows (`publish-local.yml`, `test-local.yml`) automate crate packaging, vendoring of native files (`apps/local/scripts/vendor-native.sh`), and `cargo test` execution [.__github/workflows/publish-local.yml:1-10](), [.__github/workflows/test-local.yml:1-15]().

Sources: [apps/api/package.json:69](), [apps/api/package.json:115](), [.__github/workflows/publish-local.yml:1-10](), [.__github/workflows/test-local.yml:1-15]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts](apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts)
- [apps/api/src/__tests__/snips/v1/batch-scrape.test.ts](apps/api/src/__tests__/snips/v1/batch-scrape.test.ts)
- [apps/api/src/__tests__/snips/v1/billing.test.ts](apps/api/src/__tests__/snips/v1/billing.test.ts)
- [apps/api/src/__tests__/snips/v1/concurrency.test.ts](apps/api/src/__tests__/snips/v1/concurrency.test.ts)
- [apps/api/src/__tests__/snips/v1/crawl.test.ts](apps/api/src/__tests__/snips/v1/crawl.test.ts)
- [apps/api/src/__tests__/snips/v1/extract.test.ts](apps/api/src/__tests__/snips/v1/extract.test.ts)
- [apps/api/src/__tests__/snips/v1/json-extract-format.test.ts](apps/api/src/__tests__/snips/v1/json-extract-format.test.ts)
- [apps/api/src/__tests__/snips/v1/json-extract-prompt-injection.test.ts](apps/api/src/__tests__/snips/v1/json-extract-prompt-injection.test.ts)
- [apps/api/src/__tests__/snips/v1/lib.ts](apps/api/src/__tests__/snips/v1/lib.ts)
- [apps/api/src/__tests__/snips/v1/map.test.ts](apps/api/src/__tests__/snips/v1/map.test.ts)
- [apps/api/src/__tests__/snips/v1/menu.test.ts](apps/api/src/__tests__/snips/v1/menu.test.ts)
- [apps/api/src/__tests__/snips/v1/product.test.ts](apps/api/src/__tests__/snips/v1/product.test.ts)
- [apps/api/src/__tests__/snips/v1/scrape.test.ts](apps/api/src/__tests__/snips/v1/scrape.test.ts)
- [apps/api/src/__tests__/snips/v2/lib.ts](apps/api/src/__tests__/snips/v2/lib.ts)
- [apps/api/src/__tests__/snips/v2/monitor.test.ts](apps/api/src/__tests__/snips/v2/monitor.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape.test.ts](apps/api/src/__tests__/snips/v2/scrape.test.ts)
- [apps/api/src/__tests__/snips/v2/threat-protection-enforcement.test.ts](apps/api/src/__tests__/snips/v2/threat-protection-enforcement.test.ts)
- [apps/api/src/__tests__/snips/v2/us-only.test.ts](apps/api/src/__tests__/snips/v2/us-only.test.ts)
- [apps/api/src/__tests__/snips/v2/zdr.test.ts](apps/api/src/__tests__/snips/v2/zdr.test.ts)
- [apps/api/src/controllers/v2/monitor.ts](apps/api/src/controllers/v2/monitor.ts)
- [apps/api/src/services/integrations/slack/commands.ts](apps/api/src/services/integrations/slack/commands.ts)
- [apps/api/src/services/monitoring/scheduler.test.ts](apps/api/src/services/monitoring/scheduler.test.ts)
- [apps/api/src/services/monitoring/scheduler.ts](apps/api/src/services/monitoring/scheduler.ts)

</details>



This page documents the testing infrastructure for the Firecrawl API server, including test suites (Vitest/Jest, snips e2e, unit tests, route tests, load testing), test infrastructure helpers, and continuous integration workflows.

## Overview

The Firecrawl codebase employs a multi-layered testing strategy consisting of:

- **Unit and Integration Tests**: Vitest- and Jest-based tests for individual components, database helpers, and API logic [apps/api/src/services/autumn/__tests__/usage.test.ts:1-83](), [apps/api/src/services/monitoring/scheduler.test.ts:93-128]().
- **Route Tests**: Express and `supertest`-based tests isolating specific router groups with mocked upstream I/O [apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts:1-40]().
- **End-to-End (E2E) Tests**: Full API workflow tests with and without authentication [apps/api/src/__tests__/e2e_withAuth/index.test.ts:1-21](), [apps/api/src/__tests__/e2e_noAuth/index.test.ts:1-35]().
- **Snips Tests**: Integration tests validating documentation code examples, billing workflows, monitors, and zero-data retention (`ZDR`) enforcement [apps/api/src/__tests__/snips/v1/billing.test.ts:1-21](), [apps/api/src/__tests__/snips/v2/monitor.test.ts:35-89](), [apps/api/src/__tests__/snips/v2/zdr.test.ts:34-68]().
- **Load Tests**: Performance and stress testing using Artillery configurations.

Sources: [apps/api/src/services/autumn/__tests__/usage.test.ts:1-83](), [apps/api/src/services/monitoring/scheduler.test.ts:93-128](), [apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts:1-40](), [apps/api/src/__tests__/snips/v1/billing.test.ts:1-21](), [apps/api/src/__tests__/snips/v2/monitor.test.ts:35-89](), [apps/api/src/__tests__/snips/v2/zdr.test.ts:34-68]()

---

## Test Frameworks and Configuration

### Test Runners and Configuration
The project uses **Vitest** for modern service unit tests and route tests [apps/api/src/services/autumn/__tests__/usage.test.ts:1-5](), [apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts:4-40](), and **Jest** (configured with `ts-jest`) for API e2e suites.

**Core Testing Dependencies:**
- `vitest` / `jest`: Test runners and assertion libraries.
- `supertest`: HTTP assertion library used for E2E and route tests [apps/api/src/__tests__/e2e_withAuth/index.test.ts:1](), [apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts:2]().
- `ts-jest`: TypeScript preprocessor for Jest.

Sources: [apps/api/src/services/autumn/__tests__/usage.test.ts:1-5](), [apps/api/src/__tests__/e2e_withAuth/index.test.ts:1-3](), [apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts:1-40]()

---

## Test Infrastructure and Harness Runner

Firecrawl uses a matrix-based testing approach in CI to ensure compatibility across different engines, database backends, and AI providers. Test suites rely heavily on dynamic helper utilities located in `apps/api/src/__tests__/snips/lib.ts` and version-specific `lib.ts` files [apps/api/src/__tests__/snips/v1/lib.ts:1-54](), [apps/api/src/__tests__/snips/v2/lib.ts:45-51]().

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
        ExchangeRouteTest["apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts"]
        SchedulerTest["apps/api/src/services/monitoring/scheduler.test.ts"]
    end

    Setup --> PnpmFetch
    BuildNative --> NapiBuild
    RunTests --> JestRun
    RunTests --> VitestRun
    VitestRun --> UsageTest
    VitestRun --> ExchangeRouteTest
    VitestRun --> SchedulerTest
    JestRun --> E2ETest["apps/api/src/__tests__/e2e_withAuth/index.test.ts"]

    style PnpmFetch stroke-dasharray: 5 5
    style UsageTest stroke-dasharray: 5 5
    style ExchangeRouteTest stroke-dasharray: 5 5
    style SchedulerTest stroke-dasharray: 5 5
```
Sources: [.github/workflows/test-server.yml:1-154](), [apps/api/Dockerfile:106](), [apps/api/src/services/autumn/__tests__/usage.test.ts:1-10](), [apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts:1-40](), [apps/api/src/services/monitoring/scheduler.test.ts:1-55]()

---

## Snips E2E and Integration Test Suites

The "snips" test suites (`v1` and `v2`) validate API documentation code examples, multi-page crawling, batch scraping, and credit consumption [apps/api/src/__tests__/snips/v1/lib.ts:1-54](), [apps/api/src/__tests__/snips/v2/lib.ts:45-51](), [apps/api/src/__tests__/snips/v1/billing.test.ts:25-85]().

### Dynamic Identities (`idmux`)
To prevent test interference and accurately track consumption, tests use the `idmux` helper to provision isolated test API keys and team IDs with custom credit allocations and feature flags [apps/api/src/__tests__/snips/v1/scrape.test.ts:36-42](), [apps/api/src/__tests__/snips/v2/monitor.test.ts:27-33]().

```typescript
identity = await idmux({
  name: "scrape",
  concurrency: 100,
  credits: 1000000,
});
```
*Cited from `apps/api/src/__tests__/snips/v1/scrape.test.ts:36-42`*

### Natural Language to Code Entity Mapping: Snips and Billing Architecture
This diagram associates natural language test actions with the concrete test files and functions responsible for execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        VerifyBilling["Verify Credit Billing Logic"]
        TestMonitoring["Validate Monitor Lifecycle"]
        TestZDR["Enforce Zero Data Retention"]
    end

    subgraph "Code Entity Space"
        BillingTestFile["apps/api/src/__tests__/snips/v1/billing.test.ts"]
        MonitorTestFile["apps/api/src/__tests__/snips/v2/monitor.test.ts"]
        ZdrTestFile["apps/api/src/__tests__/snips/v2/zdr.test.ts"]
        IdmuxFn["idmux()"]
        ScrapeFn["scrape()"]
        CrawlFn["crawl()"]
        MonitorCreateRaw["monitorCreateRaw()"]
    end

    VerifyBilling --> BillingTestFile
    BillingTestFile --> IdmuxFn
    BillingTestFile --> ScrapeFn
    BillingTestFile --> CrawlFn
    TestMonitoring --> MonitorTestFile
    MonitorTestFile --> MonitorCreateRaw
    TestZDR --> ZdrTestFile
    ZdrTestFile --> ScrapeFn

    style BillingTestFile stroke-dasharray: 5 5
    style MonitorTestFile stroke-dasharray: 5 5
    style ZdrTestFile stroke-dasharray: 5 5
```
Sources: [apps/api/src/__tests__/snips/v1/billing.test.ts:25-208](), [apps/api/src/__tests__/snips/v2/monitor.test.ts:35-130](), [apps/api/src/__tests__/snips/v2/zdr.test.ts:34-154](), [apps/api/src/__tests__/snips/lib.ts:95-140]()

---

## Route Tests and Unit Tests

Route tests (such as `exchange-agent-managed-key.routes.test.ts`) isolate Express routers using `vi.mock` for database connections, Redis services, and RPC modules [apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts:4-77]().

```typescript
vi.mock("../../db/connection", () => ({ db: {}, dbRr: {}, dbIndex: {} }));
vi.mock("../../services/redis", () => ({
  getValue: vi.fn().mockResolvedValue(null),
  setValue: vi.fn(),
  deleteKey: vi.fn(),
}));
```
*Cited from `apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts:16-26`*

Unit tests for backend subsystems like `scheduler.test.ts` validate internal policy checkers such as `monitorRefusedForZdr()` against various `TeamFlags` configurations [apps/api/src/services/monitoring/scheduler.test.ts:93-128]().

Sources: [apps/api/src/__tests__/routes/exchange-agent-managed-key.routes.test.ts:1-82](), [apps/api/src/services/monitoring/scheduler.test.ts:1-128]()

---

## Specialized Test Suites

### Zero Data Retention (ZDR) Enforcement
ZDR tests (`apps/api/src/__tests__/snips/v2/zdr.test.ts`) verify that team-scoped and request-scoped ZDR configurations correctly purge GCS artifacts, prevent error text logging of sensitive hostnames, and clean up scrape, crawl, and batch scrape records [apps/api/src/__tests__/snips/v2/zdr.test.ts:34-202]().

### Sunset and Deprecation Tests
Tests ensure that deprecated endpoints (such as `/v1/extract` after its sunset date) correctly return `410 Gone` responses with `ENDPOINT_REMOVED` error codes and appropriate `sunset` headers [apps/api/src/__tests__/snips/v1/extract.test.ts:99-117]().

Sources: [apps/api/src/__tests__/snips/v2/zdr.test.ts:34-230](), [apps/api/src/__tests__/snips/v1/extract.test.ts:99-117]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/test-server.yml](.github/workflows/test-server.yml)
- [apps/api/src/services/autumn/__tests__/firebill.transport.test.ts](apps/api/src/services/autumn/__tests__/firebill.transport.test.ts)
- [apps/api/src/services/autumn/firebill.ts](apps/api/src/services/autumn/firebill.ts)

</details>



## Purpose and Scope

This document details the Continuous Integration and Continuous Deployment (CI/CD) pipelines utilized across the Firecrawl repository. Firecrawl relies on GitHub Actions workflows stored in `.github/workflows/` and automation scripts in `.github/scripts/` to automate multi-architecture Docker image compilation (`apps/api/Dockerfile`, `apps/playwright-service-ts/Dockerfile`), comprehensive server test suites with matrix configurations, container deployments to the GitHub Container Registry (GHCR), cross-language SDK version validation and publishing (JavaScript, Python, PHP), security dependency audits (`npm-audit.yml`), and automated AI-driven vulnerability remediation (`npm-audit-claude-remediation.yml`).

---

## 1. Docker Image Build and Deployment Architecture

The API and service containers are compiled and published using dedicated GitHub Actions workflows. The container build pipeline (`.github/workflows/docker-build.yml`) validates pull requests and branch changes for core container contexts [.github/workflows/docker-build.yml:1-74]().

### Container Build Pipeline and Matrix Strategy
The build workflow operates via a matrix configuration across multiple images (`api` and `playwright-service-ts`) and target platforms (`linux/amd64` and `linux/arm64`) [.github/workflows/docker-build.yml:37-57]():
* **Runners**: Utilizes specialized Blacksmith runners (`blacksmith-4vcpu-ubuntu-2404` for AMD64 and `blacksmith-4vcpu-ubuntu-2404-arm` for ARM64) [.github/workflows/docker-build.yml:45-51]().
* **Docker Builder Setup**: Integrates `useblacksmith/setup-docker-builder` and `useblacksmith/build-push-action` to handle cross-platform compilation [.github/workflows/docker-build.yml:62-67]().
* **Registry Caching**: Employs cache-from targets referencing registry caches such as `ghcr.io/firecrawl/firecrawl:buildcache-<platform>` to accelerate incremental builds [.github/workflows/docker-build.yml:54-57,74-74]().

```mermaid
title "Docker Image Build Architecture"
graph TD
    A["Pull Request / Push [.github/workflows/docker-build.yml]" ] --> B["Matrix Job: build"]
    B --> C["useblacksmith/setup-docker-builder"]
    C --> D["useblacksmith/build-push-action"]
    D --> E["API ContainerContext: ./apps/api"]
    D --> F["Playwright Service Context: ./apps/playwright-service-ts"]
    E --> G["GHCR Registry Cache: ghcr.io/firecrawl/firecrawl:buildcache"]
    F --> G

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/docker-build.yml:1-74]()

---

## 2. Server Test Suite and Integration Workflows

Comprehensive backend testing is orchestrated via `.github/workflows/test-server.yml`, executing on pull requests to `main` [.github/workflows/test-server.yml:1-168]().

### Test Matrix and Service Dependencies
The test suite runs with a concurrency group configuration (`cancel-in-progress: true`) and a detailed matrix strategy [.github/workflows/test-server.yml:8-36]():
* **Matrix Parameters**: Tests combinations of `engine` (`playwright`, `fetch`), `proxy` (`proxy`, `no-proxy`), `search` (`searxng`), `ai` (`openai`), and `nuq` (`postgres`, `fdb`) [.github/workflows/test-server.yml:15-30]().
* **Services**: Automatically spins up containerized service dependencies including `redis` (`redis:latest`) and `rabbitmq` (`rabbitmq:latest`) [.github/workflows/test-server.yml:38-46]().
* **FoundationDB Client**: Installs Apple FoundationDB client libraries (`foundationdb-clients_7.3.63`) when exercising the `fdb` backend path [.github/workflows/test-server.yml:82-87]().

### Caching and Native Module Compilation
To optimize execution speed, the workflow implements fine-grained caching for native modules and shared libraries [.github/workflows/test-server.yml:105-167]():
* **Native Rust NAPI Cache**: Restores and caches compiled Node-API native artifacts under `apps/api/native/*.node` based on hashes of `Cargo.toml`, `Cargo.lock`, and source files [.github/workflows/test-server.yml:105-130]().
* **Go HTML-to-Markdown Library**: Verifies `go.sum` synchronization for `apps/api/sharedLibs/go-html-to-md` and `apps/go-html-to-md-service`, compiling `libhtml-to-markdown.so` using Go 1.26 with shared caching [.github/workflows/test-server.yml:131-167]().

```mermaid
title "Server Test Suite Workflow Execution"
graph TD
    A["Pull Request Event [.github/workflows/test-server.yml]"] --> B["Matrix Strategy Engine/Proxy/Search/AI/NUQ"]
    B --> C["Setup Services: Redis & RabbitMQ"]
    C --> D["Install FoundationDB Client if FDB NuQ"]
    D --> E["action/setup-node & pnpm fetch"]
    E --> F["Restore/Build Native Lib: apps/api/native/*.node"]
    E --> G["Verify go.sum & Build Go Shared Lib: libhtml-to-markdown.so"]
    F --> H["Execute Self-Hosted Test Harness"]
    G --> H

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/test-server.yml:1-168]()

---

## 3. SDK Publication Pipelines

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

## 4. Dependency Auditing and AI Remediation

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

- [apps/api/src/__tests__/lib/branding/llm-telemetry.test.ts](apps/api/src/__tests__/lib/branding/llm-telemetry.test.ts)
- [apps/api/src/__tests__/routes/fresh-feed.routes.test.ts](apps/api/src/__tests__/routes/fresh-feed.routes.test.ts)
- [apps/api/src/controllers/v2/__tests__/crawl-prompt-zdr.test.ts](apps/api/src/controllers/v2/__tests__/crawl-prompt-zdr.test.ts)
- [apps/api/src/lib/__tests__/fresh-feed-config.test.ts](apps/api/src/lib/__tests__/fresh-feed-config.test.ts)
- [apps/api/src/lib/ai-telemetry.ts](apps/api/src/lib/ai-telemetry.ts)
- [apps/api/src/lib/ai-usage-telemetry.test.ts](apps/api/src/lib/ai-usage-telemetry.test.ts)
- [apps/api/src/lib/ai-usage-telemetry.ts](apps/api/src/lib/ai-usage-telemetry.ts)
- [apps/api/src/lib/branding/llm.ts](apps/api/src/lib/branding/llm.ts)
- [apps/api/src/lib/deterministicJson/llm/client.ts](apps/api/src/lib/deterministicJson/llm/client.ts)
- [apps/api/src/lib/engpicker.ts](apps/api/src/lib/engpicker.ts)
- [apps/api/src/routes/fresh-feed.ts](apps/api/src/routes/fresh-feed.ts)
- [apps/api/src/services/logging/log_job.ts](apps/api/src/services/logging/log_job.ts)
- [apps/api/src/services/rate-limiter.ts](apps/api/src/services/rate-limiter.ts)

</details>



This page documents the monitoring, observability, metrics collection, analytics, error tracking, and distributed tracing infrastructure in Firecrawl. It covers Prometheus and admin metrics endpoints, OpenTelemetry distributed tracing spans, AI usage and prompt telemetry, Sentry error tracking with Zero Data Retention (ZDR) filtering, PostHog product telemetry, and system resource monitoring.

---

## Admin and Prometheus Metrics

Firecrawl exposes operational and resource metrics via authenticated admin endpoints protected by `config.BULL_AUTH_KEY` [apps/api/src/routes/admin.ts:31-79](). Metrics are exported in Prometheus text format.

### Metrics Controllers and Data Sources
The primary metrics controller (`metricsController`) aggregates queue sizes, concurrency limits, local NUQ metrics, concurrency semaphores, and database pool gauges [apps/api/src/controllers/v0/admin/metrics.ts:9-48](). Additionally, HTTP request durations are tracked via `httpRequestDurationSeconds` [apps/api/src/lib/http-metrics.ts]() across various routes like the fresh feed proxy [apps/api/src/routes/fresh-feed.ts:142-144]().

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
        HttpDuration["httpRequestDurationSeconds<br/>apps/api/src/lib/http-metrics.ts"]
    end

    API --> AdminRouter
    AdminRouter -- "GET /admin/:key/metrics" --> MetricsCtrl
    MetricsCtrl --> DbMetrics
    MetricsCtrl --> HttpDuration
    DBPools --> DbMetrics
```
Sources: [apps/api/src/routes/admin.ts:31-79](), [apps/api/src/controllers/v0/admin/metrics.ts:9-48](), [apps/api/src/db/connection.ts:112-159](), [apps/api/src/db/pool-profiles.ts:105-185](), [apps/api/src/routes/fresh-feed.ts:142-144]()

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

## Distributed Tracing and OpenTelemetry Spans

Distributed tracing is implemented using OpenTelemetry (`@opentelemetry/api` and `@opentelemetry/sdk-trace-node`) integrated alongside Sentry. Spans track asynchronous job execution, database transactions, and AI model interactions.

### AI Telemetry Integration
AI operations utilizing the Vercel AI SDK emit structured telemetry spans via custom tracer wrappers (`aiTelemetry`) [apps/api/src/lib/ai-telemetry.ts:66-77]().
- **`aiTelemetry`**: Configures a `LegacyOpenTelemetry` integration with a custom `callTracer` that injects metadata attributes (`ai.telemetry.metadata.<key>`) into spans [apps/api/src/lib/ai-telemetry.ts:34-77]().
- **`withLegacyUsageNames`**: Normalizes attribute keys, mapping AI SDK token totals (`ai.usage.inputTokens` / `outputTokens`) to legacy names (`ai.usage.promptTokens` / `completionTokens`) so that spans from before and after SDK upgrades remain queryable uniformly [apps/api/src/lib/ai-telemetry.ts:22-32]().
- **ZDR Enforcement in AI Spans**: When Zero Data Retention is active, AI telemetry is explicitly disabled (`isEnabled: false`) or prompt logging is suppressed, as verified in crawl prompt ZDR and branding LLM telemetry suites [apps/api/src/controllers/v2/__tests__/crawl-prompt-zdr.test.ts:189-223](), [apps/api/src/__tests__/lib/branding/llm-telemetry.test.ts:57-87]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        AIRequest["AI Generation Call"]
        TracerSystem["OpenTelemetry Tracer"]
    end

    subgraph "Code Entity Space"
        AiTelemetry["aiTelemetry<br/>apps/api/src/lib/ai-telemetry.ts"]
        CallTracer["callTracer<br/>apps/api/src/lib/ai-telemetry.ts"]
        UsageNames["withLegacyUsageNames<br/>apps/api/src/lib/ai-telemetry.ts"]
        LogSpan["withLogSpan<br/>apps/api/src/services/logging/log_job.ts"]
    end

    AIRequest --> AiTelemetry
    AiTelemetry --> CallTracer
    CallTracer --> UsageNames
    AIRequest --> LogSpan
```
Sources: [apps/api/src/lib/ai-telemetry.ts:1-77](), [apps/api/src/services/logging/log_job.ts:39-77](), [apps/api/src/controllers/v2/__tests__/crawl-prompt-zdr.test.ts:189-223]()

---

## Product Analytics and Telemetry with PostHog

Firecrawl tracks usage milestones and feature surfaces using PostHog [apps/api/src/services/posthog.ts:108-162]().

### Surface Tracking
The `trackFirstSurfaceUse` function emits an `api_surface_first_used` telemetry event the first time a team makes a request from a specific surface (`playground`, `sdk`, `mcp`, `cli`, `api`, `monitor`) [apps/api/src/services/posthog.ts:108-162]().
- **`originToSurface`**: Maps `origin` and `integration` request headers to normalized surfaces [apps/api/src/services/posthog.ts:30-43]().
- **Deduplication**: Utilizes Redis `redisEvictConnection.set(key, "1", "NX")` to ensure the event fires at most once per team and surface combination [apps/api/src/services/posthog.ts:127-130]().

### Keyless Prompt Analytics
The `trackKeylessPromptShown` function records keyless prompt interactions and eligibility states via `keylessPromptDedupeKey` and `capturePostHog` [apps/api/src/lib/keyless-prompt-analytics.ts:27-79]().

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

## System Resource Monitoring

Resource usage and load management are handled by system-level inspectors and connection monitoring layers.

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

- [apps/api/src/lib/__tests__/world-id.test.ts](apps/api/src/lib/__tests__/world-id.test.ts)
- [apps/api/src/lib/world-id.ts](apps/api/src/lib/world-id.ts)
- [apps/api/src/services/integrations/slack/messages.ts](apps/api/src/services/integrations/slack/messages.ts)
- [apps/api/src/services/integrations/slack/slack.test.ts](apps/api/src/services/integrations/slack/slack.test.ts)
- [apps/api/src/services/monitoring/types.ts](apps/api/src/services/monitoring/types.ts)
- [apps/api/src/services/notification/email_notification.ts](apps/api/src/services/notification/email_notification.ts)
- [apps/api/src/services/notification/monitoring_alert_pages.ts](apps/api/src/services/notification/monitoring_alert_pages.ts)
- [apps/api/src/services/notification/monitoring_email.test.ts](apps/api/src/services/notification/monitoring_email.test.ts)
- [apps/api/src/services/notification/monitoring_email.ts](apps/api/src/services/notification/monitoring_email.ts)
- [apps/api/src/services/notification/monitoring_slack.test.ts](apps/api/src/services/notification/monitoring_slack.test.ts)
- [apps/api/src/services/notification/monitoring_slack.ts](apps/api/src/services/notification/monitoring_slack.ts)

</details>



This document describes the notification, webhook, and integration systems in Firecrawl. The system supports asynchronous job callbacks (`crawl`, `batch_scrape`, `extract`), AI-driven monitoring alerts with LLM change judgment, workspace-level Slack integration for operational controls, Resend-backed email notifications, World ID verified-human credentials, and webhook delivery logging for auditability and SIEM integration.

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
The `judgeChange` function passes page diffs along with a user-defined `goal` and `extractionPrompt` to an LLM instance, instructing it to filter out mechanical noise (timestamps, counter ticks, ads) and return a strict JSON response adhering to `JudgmentResult` [apps/api/src/services/monitoring/judgeChange.ts:12-77]().

### Webhook Idempotency for Monitors
To prevent duplicate webhook broadcasts during background worker redeliveries, `claimMonitorPageWebhook` uses Redis keys with a 7-day TTL (`MONITOR_PAGE_WEBHOOK_CLAIM_TTL_SECONDS`) to guarantee that a specific `checkId` and target URL trigger exactly one success and/or error notification [apps/api/src/services/monitoring/results.ts:19-72]().

Sources: [apps/api/src/services/monitoring/judgeChange.ts:12-127](), [apps/api/src/services/monitoring/results.ts:19-72]()

---

## 4. Slack Integration and Notifications

Firecrawl integrates with Slack workspaces to enable team collaboration, monitor management, and real-time operational status checks.

- **Workspace Management**: Connected via OAuth, storing encrypted bot tokens (`encryptSlackToken` / `decryptSlackToken`) in `slack_installations` [apps/api/src/services/integrations/slack/crypto.ts:1-52](), [apps/api/src/services/integrations/slack/store.ts:1-50]().
- **Channel Alerts**: `sendMonitoringSlackSummary` formats monitor summaries into rich Block Kit messages using `buildMonitorAlertMessage`, filtering noise using `humanFacingAlertPages` and `shouldSuppressForNoise` [apps/api/src/services/notification/monitoring_slack.ts:38-182](), [apps/api/src/services/integrations/slack/messages.ts:62-194]().
- **Slash Commands**: Incoming slash commands are validated against `SLACK_SIGNING_SECRET` using constant-time signature verification (`verifySlackSignature`) [apps/api/src/services/integrations/slack/signature.ts:1-41]().

Sources: [apps/api/src/services/notification/monitoring_slack.ts:38-182](), [apps/api/src/services/integrations/slack/messages.ts:62-194]()

---

## 5. Email Notifications and Preferences

Email notifications are dispatched via Resend (`Resend` client initialized with `config.RESEND_API_KEY`) [apps/api/src/services/notification/email_notification.ts:80]() for account and system events such as rate limits (`NotificationType.RATE_LIMIT_REACHED`) and auto-recharges (`NotificationType.AUTO_RECHARGE_SUCCESS`) [apps/api/src/services/notification/email_notification.ts:24-42]().

### Preference Checks
Before sending an email, `sendEmailNotification` queries `schema.users` and `schema.notification_preferences` to respect user unsubscribe flags (`unsubscribed_all`) and granular notification categories [apps/api/src/services/notification/email_notification.ts:100-138]().

Sources: [apps/api/src/services/notification/email_notification.ts:75-141]()

---

## 6. World ID Authentication & Verified-Human Credentials

Firecrawl supports World ID integration to manage verified-human unauthenticated rate limits or research tiers without requiring long-lived refresh tokens. 

### World ID Device Flow & Credentials
- **Device Flow & Sealing**: The API executes the OIDC device flow on the caller's behalf, keeping the client secret and device code server-side [apps/api/src/lib/world-id.ts:15-18](). Device codes are safely encrypted into opaque handles using `sealDeviceCode` and `openDeviceHandle` [apps/api/src/lib/world-id.ts:161-193]().
- **Credential Minting (`fcwid_`)**: Upon successful OIDC verification, `mintWorldIdCredential` generates a signed credential token carrying a keyed hash of the World ID subject (`worldIdSubjectHash`) [apps/api/src/lib/world-id.ts:62-100]().
- **Credential Verification**: Keyless requests transmit this credential via the `x-firecrawl-world-id` header. `verifyWorldIdCredential` validates the HMAC signature, expiration bounds, and checks against allowed or denied subjects lists [apps/api/src/lib/world-id.ts:106-156]().

Sources: [apps/api/src/lib/world-id.ts:1-195]()

---

## 7. SIEM and Audit Logging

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

- [README.md](README.md)
- [apps/api/src/controllers/health.ts](apps/api/src/controllers/health.ts)
- [apps/api/src/routes/v0.ts](apps/api/src/routes/v0.ts)
- [apps/rust-sdk/Cargo.lock](apps/rust-sdk/Cargo.lock)
- [examples/kubernetes/cluster-install/README.md](examples/kubernetes/cluster-install/README.md)
- [examples/kubernetes/cluster-install/api.yaml](examples/kubernetes/cluster-install/api.yaml)
- [examples/kubernetes/firecrawl-helm/README.md](examples/kubernetes/firecrawl-helm/README.md)
- [examples/kubernetes/firecrawl-helm/templates/deployment.yaml](examples/kubernetes/firecrawl-helm/templates/deployment.yaml)
- [examples/scrape_and_analyze_airbnb_data_e2b/package-lock.json](examples/scrape_and_analyze_airbnb_data_e2b/package-lock.json)

</details>



This page provides a technical overview of the implementation patterns, SDK examples, Kubernetes cluster installations, Helm charts, and agent workflows found in the Firecrawl repository. It serves as a bridge between the core scraping engine, command-line tooling, and real-world integration patterns for LLM-based agents and automated cloud deployments.

---

## 1. SDK and CLI Usage Patterns

Firecrawl provides official SDKs across multiple languages (Python, JavaScript/TypeScript) as well as a command-line interface (`firecrawl-cli`) to interact with v1 and v2 API endpoints. 

### CLI Integration
The CLI allows operators and developers to perform searches, scrapes, and structured extraction directly from a terminal.
- **Search Command Execution**: [README.md:128-131]()
- **Scrape Command Execution**: [README.md:186-188]()

### SDK Synchronous and Asynchronous Patterns
- **Python SDK**: Supports synchronous scraping/batch operations and asynchronous crawling with status polling [apps/python-sdk/example.py:24-43](), [apps/python-sdk/setup.py:20-38]().
- **Node.js SDK**: Provides client interfaces for handling real-time WebSocket updates and schema-driven extraction via Zod [apps/js-sdk/example.js:10-27](), [apps/js-sdk/example.ts:84-94]().

| Feature | Python SDK | Node.js SDK | Firecrawl CLI |
| :--- | :--- | :--- | :--- |
| **v2 API Support** | Yes | Yes | Yes |
| **Auto-Pagination** | Yes | Yes | No (Direct CLI output) |
| **WebSockets/Watcher** | Yes | Yes | No |
| **Deterministic Extract** | Yes | Yes | Yes |

Sources: [README.md:128-131](), [README.md:186-188](), [apps/python-sdk/example.py:24-43](), [apps/js-sdk/example.ts:84-94]()

---

## 2. Kubernetes and Helm Deployment Examples

The repository maintains deployment assets under `examples/kubernetes/`, split between raw cluster manifests and values-driven Helm charts.

### Raw Kubernetes Manifests (`examples/kubernetes/cluster-install/`)
Designed for direct inspection and control over individual Kubernetes resources:
- **Environment and Secrets**: Managed via `configmap.yaml` and `secret.yaml` [examples/kubernetes/cluster-install/README.md:18-20]().
- **API Deployment**: Configured in `api.yaml`, defining resource requests/limits, command arguments (`node --max-old-space-size=6144 dist/src/index.js`), and health check probes [examples/kubernetes/cluster-install/api.yaml:22-60]().
- **Health Controllers**: Backed by Express handlers `livenessController` and `readinessController` [apps/api/src/controllers/health.ts:3-11]().

### Helm Chart (`examples/kubernetes/firecrawl-helm/`)
Provides a repeatable, values-driven upgrade workflow deploying the API, workers, Playwright services, Redis, NuQ PostgreSQL, and RabbitMQ [examples/kubernetes/firecrawl-helm/README.md:1-3]().
- **Deployment Template**: Parameterizes container arguments, replica counts, and pod security contexts [examples/kubernetes/firecrawl-helm/templates/deployment.yaml:8-32]().

```bash
# Render production overlay using Helm
HELM_NO_PLUGINS=1 helm template firecrawl . -f values.yaml -f overlays/prod/values.yaml -n firecrawl
```
[examples/kubernetes/firecrawl-helm/README.md:41-45]()

Sources: [examples/kubernetes/cluster-install/README.md:1-132](), [examples/kubernetes/cluster-install/api.yaml:1-72](), [apps/api/src/controllers/health.ts:3-11](), [examples/kubernetes/firecrawl-helm/README.md:1-58](), [examples/kubernetes/firecrawl-helm/templates/deployment.yaml:1-63]()

---

## 3. Advanced Examples and Skill Packs

The `examples/` directory houses specialized integrations combining web scraping with downstream AI frameworks and sandboxed code execution environments.

### E2B Code Interpreter Integration (`examples/scrape_and_analyze_airbnb_data_e2b/`)
- Integrates the `firecrawl` client with `@e2b/code-interpreter` and `@anthropic-ai/sdk` to scrape web data and execute analytical Python scripts within isolated containers [examples/scrape_and_analyze_airbnb_data_e2b/package-lock.json:11-17]().

Sources: [examples/scrape_and_analyze_airbnb_data_e2b/package-lock.json:1-60]()

---

## 4. Data Flow & Architecture Diagrams

### Diagram 1: CLI and SDK Execution Flow
This diagram maps high-level user commands and SDK calls (Natural Language Space) to the internal routing and execution pipeline (Code Entity Space).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd[""firecrawl scrape https://firecrawl.dev""]
    end

    subgraph "Code Entity Space"
        CLI_Entry["firecrawl-cli"]
        API_Route["v0Router /v0/scrape"]
        ScrapeCtrl["scrapeController"]
    end

    subgraph "Execution Space"
        HealthCheck["livenessController / readinessController"]
        WorkerService["queue-worker.ts"]
    end

    UserCmd --> CLI_Entry
    CLI_Entry -->|HTTP Request| API_Route
    API_Route --> ScrapeCtrl
    ScrapeCtrl --> WorkerService
    API_Route -->|Probes| HealthCheck
```
Sources: [README.md:186-188](), [apps/api/src/routes/v0.ts:13-17](), [apps/api/src/controllers/health.ts:3-11]()

### Diagram 2: Kubernetes Deployment Topology
This diagram associates operator deployment configurations with container runtimes and Kubernetes service definitions.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ClusterDeploy[""Deploy Firecrawl via Helm/Manifests""]
    end

    subgraph "Code Entity Space"
        HelmDeploy["templates/deployment.yaml"]
        ApiYaml["api.yaml Deployment"]
        HealthRoute["health.ts livenessController"]
    end

    subgraph "Kubernetes Infrastructure"
        K8sAPI["Pod API Container"]
        K8sProbe["HTTP livenessProbe / readinessProbe"]
        K8sService["Service port 3002"]
    end

    ClusterDeploy --> HelmDeploy
    HelmDeploy --> ApiYaml
    ApiYaml --> K8sAPI
    K8sAPI --> K8sProbe
    K8sProbe --> HealthRoute
    K8sAPI --> K8sService
```
Sources: [examples/kubernetes/firecrawl-helm/templates/deployment.yaml:1-30](), [examples/kubernetes/cluster-install/api.yaml:20-61](), [apps/api/src/controllers/health.ts:3-11]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/routes/exchange-alexandria-verified.routes.test.ts](apps/api/src/__tests__/routes/exchange-alexandria-verified.routes.test.ts)
- [apps/api/src/__tests__/routes/exchange-proof.routes.test.ts](apps/api/src/__tests__/routes/exchange-proof.routes.test.ts)
- [apps/api/src/__tests__/snips/v2/scrape-paywall.test.ts](apps/api/src/__tests__/snips/v2/scrape-paywall.test.ts)
- [apps/api/src/config.ts](apps/api/src/config.ts)
- [apps/api/src/controllers/v1/scrape.ts](apps/api/src/controllers/v1/scrape.ts)
- [apps/api/src/controllers/v1/types.ts](apps/api/src/controllers/v1/types.ts)
- [apps/api/src/controllers/v2/scrape.ts](apps/api/src/controllers/v2/scrape.ts)
- [apps/api/src/controllers/v2/types.ts](apps/api/src/controllers/v2/types.ts)
- [apps/api/src/lib/alexandria-verified.test.ts](apps/api/src/lib/alexandria-verified.test.ts)
- [apps/api/src/lib/alexandria-verified.ts](apps/api/src/lib/alexandria-verified.ts)
- [apps/api/src/lib/anthropic-federation.ts](apps/api/src/lib/anthropic-federation.ts)
- [apps/api/src/lib/generic-ai.ts](apps/api/src/lib/generic-ai.ts)
- [apps/api/src/lib/permissions.test.ts](apps/api/src/lib/permissions.test.ts)
- [apps/api/src/lib/safe-mode.test.ts](apps/api/src/lib/safe-mode.test.ts)
- [apps/api/src/lib/safe-mode.ts](apps/api/src/lib/safe-mode.ts)
- [apps/api/src/main/runWebScraper.ts](apps/api/src/main/runWebScraper.ts)
- [apps/api/src/routes/exchange.ts](apps/api/src/routes/exchange.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.test.ts)
- [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts](apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts)
- [apps/api/src/search/tool-intent.ts](apps/api/src/search/tool-intent.ts)
- [apps/api/src/services/alexandria/client.test.ts](apps/api/src/services/alexandria/client.test.ts)
- [apps/api/src/services/alexandria/client.ts](apps/api/src/services/alexandria/client.ts)
- [apps/api/src/services/alexandria/retrieve.test.ts](apps/api/src/services/alexandria/retrieve.test.ts)
- [apps/api/src/services/alexandria/retrieve.ts](apps/api/src/services/alexandria/retrieve.ts)

</details>



This page provides full technical definitions for codebase-specific terminology, architectural concepts, abbreviations, and domain concepts used throughout the Firecrawl system, along with precise code pointers and architectural diagrams.

## Purpose and Scope
The scope of this glossary covers all core subsystems, services, data structures, and operational jargon found within the Firecrawl codebase (`https://github.com/firecrawl/firecrawl`). It serves as a definitive reference for developers and operators navigating the API server, worker processes, browser engines, and external federation layers.

Sources: [apps/api/src/config.ts:1-10]()

---

## Core Concepts & Terms

### ACUC (Auth Credit Usage Chunk)
The `AuthCreditUsageChunk` is a central data structure used for authorization, rate limiting, and credit management [apps/api/src/controllers/auth.ts:150-170](). It represents a "snapshot" of a team's plan, remaining credits, and specific rate limits for various operations (scrape, crawl, map, etc.).

*   **Implementation**: Defined as a TypeScript type or Zod schema in [apps/api/src/controllers/v1/types.ts:29-29]() and [apps/api/src/controllers/v2/types.ts:17-19]().
*   **Caching**: ACUCs are cached in Redis via `setCachedACUC` using a redlock pattern to avoid hitting the primary database on every request [apps/api/src/controllers/auth.ts:107-145](). The cache key follows the pattern `acuc_{credentialPurpose}_{api_key}_{type}` [apps/api/src/controllers/auth.ts:117-117]().
*   **Data Flow**: Fetched via `getACUC` [apps/api/src/controllers/auth.ts:199-209]() and attached to the Express request object as `req.acuc`.

Sources: [apps/api/src/controllers/auth.ts:107-209]()

### NuQ (Next-generation Universal Queue)
NuQ is the custom distributed queue system used by Firecrawl to manage scraping and crawling jobs across multiple backends, primarily PostgreSQL and FoundationDB.

*   **Implementation**: Jobs are represented as `NuQJob` instances and processed through workers like `scrape-worker` [apps/api/src/controllers/v2/scrape.ts:22-22]().
*   **Backends**: Routes jobs to backend-specific runners with prefetch, router, and reconciler loops.

Sources: [apps/api/src/controllers/v2/scrape.ts:22-36]()

### Fire Engine
Fire Engine is Firecrawl's proprietary high-performance scraping engine. It is treated as a remote service that the API interacts with via HTTP and CDP (Chrome DevTools Protocol) polling [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-150]().

*   **Workflow**: The API sends a request to Fire Engine, receives a job ID, and polls for status updates wrapped in a retry-polling loop.

Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-150]()

### Alexandria
Alexandria is the tool marketplace and provider retrieval subsystem within Firecrawl. It handles secure routing, catalog discovery, terms acceptance, and result authorization for external data providers and domain-specific indexes (such as the Government and Research indexes).

*   **Implementation**: Managed via `retrieveProviders` [apps/api/src/services/alexandria/retrieve.ts:125-152]() and `exchangeRequest` [apps/api/src/services/alexandria/client.ts:22-51]().

Sources: [apps/api/src/services/alexandria/retrieve.ts:125-152](), [apps/api/src/services/alexandria/client.ts:22-51]()

### Exchange
Exchange is the upstream proxy and billing orchestration gateway that communicates with external data providers and tool publishers. It forwards team context, billing constraints, zero data retention requirements, and secure credentials [apps/api/src/routes/exchange.ts:182-203]().

Sources: [apps/api/src/routes/exchange.ts:182-203]()

### Autumn
Autumn is Firecrawl's metering, credit locking, and rate-limiting service integration. It manages feature IDs (`featureIdForBillingEndpoint`), credit holds (`lockCredits`), final settlement (`finalizeCreditsLock`), and refunds [apps/api/src/services/alexandria/retrieve.ts:14-17]().

Sources: [apps/api/src/services/alexandria/retrieve.ts:14-17]()

### Keyless Tier
The unauthenticated free tier that permits scraping, searching, and tool interactions without an explicit API key, enforcing per-IP daily quotas, Redis credit reservations, and signup link tokens [apps/api/src/config.ts:152-163]().

Sources: [apps/api/src/config.ts:152-163](), [apps/api/src/controllers/v2/scrape.ts:45-50]()

### Safe Mode
A security evaluation layer that runs prior to scrape execution to enforce domain controls, blocklists, threat protection policies, and restricted site overrides [apps/api/src/controllers/v2/scrape.ts:119-124]().

Sources: [apps/api/src/controllers/v2/scrape.ts:119-124]()

### ZDR (Zero Data Retention)
A privacy feature that ensures no sensitive data is persisted in logs or temporary storage during a scrape, map, or crawl operation, enforced by `getScrapeZDR` and team flags [apps/api/src/controllers/v2/scrape.ts:71-75](), [apps/api/src/routes/exchange.ts:39-45]().

Sources: [apps/api/src/controllers/v2/scrape.ts:71-75](), [apps/api/src/routes/exchange.ts:39-45]()

---

## Code Entity Mapping

### Natural Language to Code Entity Space (Core Execution)
The following diagram associates high-level execution concepts with their precise code paths and function definitions.

**System Concept Mapping - Core Engine**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Request"]
        B["Credit Check and Auth"]
        C["Queue Management"]
        D["Web Scraping Execution"]
    end

    subgraph "CodeEntitySpace"
        A --> v2Router["scrapeController (apps/api/src/controllers/v2/scrape.ts)"]
        v2Router --> safeMode["resolveSafeMode (apps/api/src/lib/safe-mode.ts)"]
        
        B --> acucFetch["getACUC (apps/api/src/controllers/auth.ts)"]
        acucFetch --> ACUCStruct["AuthCreditUsageChunk (apps/api/src/controllers/v2/types.ts)"]
        
        C --> nuqJob["NuQJob (apps/api/src/services/worker/nuq.ts)"]
        nuqJob --> scrapeWorker["processJobInternal (apps/api/src/services/worker/scrape-worker.ts)"]
        
        D --> scrapeURL["scrapeURL (apps/api/src/scraper/scrapeURL/index.ts)"]
        scrapeURL --> FireEngine["performFireEngineScrape (apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts)"]
    end
```
Sources: [apps/api/src/controllers/v2/scrape.ts:61-124](), [apps/api/src/controllers/auth.ts:150-209](), [apps/api/src/services/worker/nuq.ts:1-20](), [apps/api/src/scraper/scrapeURL/index.ts:1-30]()

### Natural Language to Code Entity Space (Alexandria & Exchange)
This diagram maps external marketplace and provider routing concepts to their corresponding modules.

**System Concept Mapping - Alexandria & Exchange**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Provider Scrape Request"]
        B["Tool Intent Inference"]
        C["Upstream Exchange Proxy"]
        D["Credit Locking and Billing"]
    end

    subgraph "CodeEntitySpace"
        A --> providerScrape["providerScrapeController (apps/api/src/controllers/v2/scrape-alexandria.ts)"]
        providerScrape --> retrieveProviders["retrieveProviders (apps/api/src/services/alexandria/retrieve.ts)"]
        
        B --> parseQuery["parseSearchQuery (apps/api/src/search/tool-intent.ts)"]
        
        C --> exchangeProxy["exchangeProxy (apps/api/src/routes/exchange.ts)"]
        exchangeProxy --> exchangeReq["exchangeRequest (apps/api/src/services/alexandria/client.ts)"]
        
        D --> autumnLock["autumnService.lockCredits (apps/api/src/services/autumn/autumn.service.ts)"]
        autumnLock --> billingQueue["getBillingQueue (apps/api/src/services/queue-service.ts)"]
    end
```
Sources: [apps/api/src/controllers/v2/scrape.ts:65-66](), [apps/api/src/services/alexandria/retrieve.ts:125-152](), [apps/api/src/search/tool-intent.ts:104-133](), [apps/api/src/routes/exchange.ts:182-195](), [apps/api/src/services/alexandria/client.ts:22-51]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **ACUC** | Auth Credit Usage Chunk | Object containing team permissions and rate limits. | [apps/api/src/controllers/auth.ts:150-170]() |
| **NuQ** | Next-gen Universal Queue | Distributed queue system for scraping jobs. | [apps/api/src/controllers/v2/scrape.ts:22-22]() |
| **CDP** | Chrome DevTools Protocol | Protocol used for remote browser control in Fire Engine. | [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:70-104]() |
| **SIEM** | Security Information and Event Management | Logging system for security audits (e.g., Azure Sentinel). | [apps/api/src/controllers/v2/types.ts:41-41]() |
| **ZDR** | Zero Data Retention | Privacy mode skipping GCS persistence and DB logging. | [apps/api/src/controllers/v2/scrape.ts:71-75]() |
| **MCP** | Model Context Protocol | Protocol for hosted AI model tools and connectors. | [apps/api/src/services/alexandria/retrieve.ts:137-138]() |

Sources: [apps/api/src/controllers/auth.ts:150-170](), [apps/api/src/controllers/v2/scrape.ts:22-75](), [apps/api/src/controllers/v2/types.ts:41-41](), [apps/api/src/services/alexandria/retrieve.ts:137-138]()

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