<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 14 Glossary · fetched 2026-11-13 -->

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