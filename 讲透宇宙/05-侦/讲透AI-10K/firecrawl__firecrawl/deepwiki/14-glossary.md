<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 14 Glossary · fetched 2026-11-19 -->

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