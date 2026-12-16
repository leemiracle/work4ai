<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 12 Worker Processes · fetched 2026-11-13 -->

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

