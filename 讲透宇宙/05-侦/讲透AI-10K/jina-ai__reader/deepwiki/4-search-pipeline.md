<!-- source: DeepWiki mcp.deepwiki.com · repo jina-ai/reader · page 4 Search Pipeline · fetched 2026-11-19 -->

# Search Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/searcher.ts](src/api/searcher.ts)
- [src/api/serp.ts](src/api/serp.ts)
- [src/services/serp/google.ts](src/services/serp/google.ts)

</details>



The Search Pipeline is responsible for transforming natural language queries into structured, enriched search results. It orchestrates the flow from query parsing and Search Engine Results Page (SERP) retrieval to deep content extraction via the crawling subsystem. This pipeline powers the `s.jina.ai` service.

The process begins at the `SearcherHost`, which manages a "search race" between different retrieval strategies, followed by a content enrichment phase where top search results are crawled in parallel to provide LLM-friendly markdown content instead of just snippets.

### High-Level Architecture

The search subsystem is built on a tiered architecture that separates query orchestration, provider abstraction, and raw scraping logic.

```mermaid
graph TD
    subgraph "SearcherHost_Orchestrator [src/api/searcher.ts]"
        A["SearcherHost.search()"] --> B["SearcherHost.cachedSearch()"]
        A --> C["SearcherHost.readerLocalSearch()"]
        B -.-> D["Search Race"]
        C -.-> D
    end

    subgraph "SerpHost_Abstraction [src/api/serp.ts]"
        D --> E["SerpHost.search()"]
        E --> F["Provider Selection"]
        F --> G["SerperSearchService / GoogleSERP / BingSERP"]
    end

    subgraph "Content_Enrichment [src/api/crawler.ts]"
        D --> H["CrawlerHost.crawl()"]
        H --> I["Markdown Output"]
    end

    Sources: [src/api/searcher.ts:106-180](), [src/api/serp.ts:118-186]()
```

### SearcherHost Orchestrator
The `SearcherHost` is the primary entry point for search requests [src/api/searcher.ts:50-50](). It handles complex query logic, including the coordination of multiple search providers and the subsequent crawling of discovered URLs.

Key responsibilities include:
*   **Query Dispatching**: Parsing incoming queries and applying explicit operators (like `site:`, `filetype:`, `intitle:`) via `GoogleSearchExplicitOperatorsDto` [src/api/searcher.ts:111-111](), [src/api/searcher.ts:173-174]().
*   **The Search Race**: Concurrently invoking `cachedSearch` (fetching from SERP providers) and `readerLocalSearch` (searching the internal index) using utilities like `raceAsyncGenerators` to ensure the fastest response [src/api/searcher.ts:23-23](), [src/api/searcher.ts:192-205]().
*   **Content Enrichment**: Using `CrawlerHost` to fetch and format the full content of the top results into Markdown [src/api/searcher.ts:12-12](), [src/api/searcher.ts:65-65]().
*   **Result Reorganization**: Filtering and qualifying results based on the `targetResultCount` (defaulting to 6) [src/api/searcher.ts:59-59]().

For details, see [SearcherHost Orchestrator](#4.1).

### SERP Provider Abstraction (SerpHost)
The `SerpHost` acts as a unified interface for various search engines [src/api/serp.ts:44-44](). It abstracts the differences between providers like Google and Bing, and handles low-level search concerns.

*   **Provider Selection**: Logic to choose between browser-based scraping (e.g., `GoogleSERP`, `BingSERP`) and API-based services (like `SerperGoogleSearchService` or `SerperBingSearchService`) [src/api/serp.ts:81-86]().
*   **Fallback Mechanism**: If a primary search fails or returns no results, the system can relax query terms or switch providers, especially for RTL languages [src/api/serp.ts:189-200]().
*   **Caching Tiers**: Implements a multi-stage cache (Valid vs. Stale) using `cacheValidMs` (1 hour) and `cacheRetentionMs` (7 days) to reduce latency and costs [src/api/serp.ts:47-49]().
*   **Localization**: Supports `gl` (country) and `hl` (language) parameters, validated against `WORLD_COUNTRIES` and `WORLD_LANGUAGES` [src/api/serp.ts:131-132](), [src/api/serp.ts:16-16]().

For details, see [SERP Provider Abstraction (SerpHost)](#4.2).

### SERP Scrapers and Serper Integration
The bottom layer of the pipeline consists of specific implementations for fetching search results. These range from direct API integrations to complex browser automation.

| Component | Description |
| :--- | :--- |
| `SerperGoogleSearchService` | Specific Serper.dev integration for Google results [src/services/serp/serper.ts:22-22](). |
| `SerperBingSearchService` | Specific Serper.dev integration for Bing results [src/services/serp/serper.ts:22-22](). |
| `BingSERP` | Browser-based scraper for Bing [src/api/serp.ts:24-24](). |
| `GoogleSERP` | Direct scraper for Google search results using a `contextPool` and GSA user agents [src/services/serp/google.ts:33-107](). |
| `CommonGoogleSERP` | Shared logic for standard Google result parsing [src/api/serp.ts:23-23](). |

For details, see [SERP Scrapers and Serper Integration](#4.3).

### Data Flow and Code Entities

The following diagram maps the conceptual search flow to the specific classes and methods that handle the data.

```mermaid
sequenceDiagram
    participant User
    participant SH as "SearcherHost [src/api/searcher.ts]"
    participant SPH as "SerpHost [src/api/serp.ts]"
    participant CH as "CrawlerHost [src/api/crawler.ts]"
    participant SL as "StorageLayer [src/db/noop-storage.ts]"

    User->>SH: search(q, crawlerOptions)
    SH->>SL: rateLimit(ctx, rpcReflect, auth)
    SH->>SPH: cachedSearch(variant, params)
    SPH->>SPH: providerSelection()
    SPH-->>SH: SERPResult[]
    loop For each Top Result
        SH->>CH: crawl(url, crawlOpts)
        CH-->>SH: PageSnapshot
    end
    SH->>SH: snapshotFormatter.format()
    SH-->>User: Markdown / JSON Results
```
Sources: [src/api/searcher.ts:49-76](), [src/api/serp.ts:44-90](), [src/api/searcher.ts:151-165]()

---

