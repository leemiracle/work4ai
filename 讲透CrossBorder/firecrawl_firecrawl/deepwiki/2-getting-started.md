<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 2 Getting Started · fetched 2026-11-17 -->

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

