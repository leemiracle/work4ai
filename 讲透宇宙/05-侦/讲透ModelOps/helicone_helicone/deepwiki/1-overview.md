<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 1 Overview · fetched 2026-11-28 -->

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

