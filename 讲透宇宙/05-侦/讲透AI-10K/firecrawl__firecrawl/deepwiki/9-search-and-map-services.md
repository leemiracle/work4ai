<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 9 Search and Map Services · fetched 2026-11-19 -->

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

