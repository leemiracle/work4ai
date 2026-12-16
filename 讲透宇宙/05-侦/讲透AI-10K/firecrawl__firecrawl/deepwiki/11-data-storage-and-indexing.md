<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 11 Data Storage and Indexing · fetched 2026-11-19 -->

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

