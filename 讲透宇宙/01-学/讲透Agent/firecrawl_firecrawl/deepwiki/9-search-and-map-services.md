<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 9 Search and Map Services · fetched 2026-11-13 -->

# Search and Map Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/lib/branding/jev-shadow.test.ts](apps/api/src/__tests__/lib/branding/jev-shadow.test.ts)
- [apps/api/src/__tests__/lib/branding/jev.test.ts](apps/api/src/__tests__/lib/branding/jev.test.ts)
- [apps/api/src/lib/agent-hint-rules.ts](apps/api/src/lib/agent-hint-rules.ts)
- [apps/api/src/lib/agent-hints-provider.ts](apps/api/src/lib/agent-hints-provider.ts)
- [apps/api/src/lib/branding/jev-shadow.ts](apps/api/src/lib/branding/jev-shadow.ts)
- [apps/api/src/lib/branding/jev.ts](apps/api/src/lib/branding/jev.ts)
- [apps/api/src/search/execute.test.ts](apps/api/src/search/execute.test.ts)
- [apps/api/src/search/execute.ts](apps/api/src/search/execute.ts)
- [apps/api/src/search/safe-search.test.ts](apps/api/src/search/safe-search.test.ts)
- [apps/api/src/search/safe-search.ts](apps/api/src/search/safe-search.ts)

</details>



This page provides an architectural overview of Firecrawl's web search integration, URL mapping functionality, and tool/data exchange subsystems. These services allow clients to execute web queries, discover structured URLs across target domains, and interact with external tool marketplaces or data-source routing layers. 

For deep technical specifications, refer to the designated child pages:
- [Search Service](#9.1) — Detailed documentation on search providers, safe search filtering, ranking, highlights, and optional result scraping.
- [Map Service](#9.2) — Deep dive into URL discovery methods, sitemap parsing, filtering, and deduplication logic.
- [Alexandria and Exchange](#9.3) — Documentation on the Alexandria tool marketplace and the Exchange data-source routing and billing system.

---

## Search Service Architecture

The search subsystem processes incoming queries through a multi-stage execution pipeline managed by `executeSearch` [apps/api/src/search/execute.ts:86-90](). It coordinates provider selection across Fire Engine, SearXNG, DuckDuckGo, and Alexandria tools [apps/api/src/search/execute.ts:108-115](), handles category-specific searches (such as developer or government indices) [apps/api/src/search/execute.ts:127-137](), applies threat protection policies [apps/api/src/search/execute.ts:167-201](), and optionally filters adult content using Jev-powered safe search [apps/api/src/search/safe-search.ts:46-51]().

```mermaid
graph TB
    ClientReq["Client Search Request"] --> ExecSearch["executeSearch() in apps/api/src/search/execute.ts"]
    
    subgraph "Provider Routing"
        ExecSearch --> CheckAlexandria["isAlexandriaSource()"]
        ExecSearch --> QueryBuilder["buildSearchQuery() in apps/api/src/lib/search-query-builder.ts"]
        ExecSearch --> IndexCategory["searchDeveloperCategory() / searchGovCategory()"]
        ExecSearch --> WebSERP["search() in apps/api/src/search/v2/index.ts"]
    end

    subgraph "Security and Filtering"
        WebSERP --> ThreatCheck["checkUrlsAgainstThreatPolicy()"]
        ThreatCheck --> SafeSearch["removeExplicitResults() in apps/api/src/search/safe-search.ts"]
    end

    SafeSearch --> FinalResponse["SearchExecuteResult"]
```

For details on search providers, ranking algorithms, and result scraping options, see [Search Service](#9.1).

Sources: [apps/api/src/search/execute.ts:86-201](), [apps/api/src/search/safe-search.ts:46-170]()

---

## Map Service Architecture

The Map service discovers URLs on websites by combining sitemap resolution, search engine results, and queries against the internal index cache [apps/api/src/controllers/v1/map.ts](). Discovered URLs pass through validation utilities to ensure domain and subdomain adherence, followed by deduplication and cosine similarity ranking against user queries.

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
        Dedupe --> Ranker["performCosineSimilarity() / ranker.ts"]
    end

    Ranker --> MappedUrls["Filtered & Ranked URL List"]
```

For details on sitemap parsing, link filtering rules, and deduplication mechanics, see [Map Service](#9.2).

Sources: [apps/api/src/controllers/v1/map.ts:1-300](), [apps/api/src/lib/validateUrl.ts:1-194]()

---

## Alexandria and Exchange Subsystems

Firecrawl extends traditional search and mapping by integrating dynamic tool marketplaces and data-source routing. The Alexandria subsystem provides a tool retrieval and access marketplace where agents and search requests can discover specialized tools [apps/api/src/search/alexandria.ts](). Concurrently, the Exchange subsystem handles data-source routing, policy enforcement, and credit tracking for external integrations.

For details on tool retrieval terms, marketplace feedback, and data-source billing, see [Alexandria and Exchange](#9.3).

Sources: [apps/api/src/search/alexandria.ts:1-50]()

---

