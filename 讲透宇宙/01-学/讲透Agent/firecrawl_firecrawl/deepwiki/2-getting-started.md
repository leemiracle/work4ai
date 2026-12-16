<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 2 Getting Started · fetched 2026-11-13 -->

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

