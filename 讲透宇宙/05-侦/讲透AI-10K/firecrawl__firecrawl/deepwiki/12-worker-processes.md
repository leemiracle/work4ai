<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 12 Worker Processes · fetched 2026-11-19 -->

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

