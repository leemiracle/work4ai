<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 4 API Reference · fetched 2026-11-17 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/__tests__/snips/v2/search.test.ts](apps/api/src/__tests__/snips/v2/search.test.ts)
- [apps/api/src/controllers/v2/search.ts](apps/api/src/controllers/v2/search.ts)
- [apps/api/src/lib/generate-llmstxt/generate-llmstxt-supabase.ts](apps/api/src/lib/generate-llmstxt/generate-llmstxt-supabase.ts)
- [apps/api/src/lib/key-restriction.ts](apps/api/src/lib/key-restriction.ts)
- [apps/api/src/routes/v1.ts](apps/api/src/routes/v1.ts)
- [apps/api/src/routes/v2.ts](apps/api/src/routes/v2.ts)
- [apps/api/src/services/billing/types.ts](apps/api/src/services/billing/types.ts)

</details>



This document provides a comprehensive high-level reference for the Firecrawl API, covering all available endpoint categories, request and response formats, versioning strategies, and monitoring workflows across versions `v0`, `v1`, and `v2`. As a parent page, this guide outlines the overarching architecture and links to detailed child pages for each subsystem.

---

## 4.1 API Versioning Strategy

Firecrawl maintains multiple API versions (`v0`, `v1`, `v2`) to balance feature evolution with backward compatibility. The Express routing layer manages request dispatch, authentication, and deprecations across versions [apps/api/src/routes/v1.ts:44-59](), [apps/api/src/routes/v2.ts:134-138](). 

Version comparison highlights shifting formats and capabilities:
- **v0**: Feature-frozen legacy endpoints utilizing basic string formats.
- **v1**: Feature-frozen version supporting standard scrape, crawl, search, map, and extract endpoints with WebSocket monitoring [apps/api/src/routes/v1.ts:50-182]().
- **v2**: Active development version introducing advanced object-based formats, strict Zod schema validation (`strictWithMessage`), agent execution, browser session control, and research proxies [apps/api/src/routes/v2.ts:9-128]().

```mermaid
graph TB
    sub-title ["API Version Routing Architecture"]
    Client["Client Request"] --> ExpressApp["Express Server<br/>apps/api/src/index.ts"]
    ExpressApp --> AuthMW["authMiddleware<br/>apps/api/src/routes/shared.ts"]
    AuthMW --> V1Route["v1Router<br/>apps/api/src/routes/v1.ts"]
    AuthMW --> V2Route["v2Router<br/>apps/api/src/routes/v2.ts"]
    V1Route --> V1Scrape["scrapeController<br/>apps/api/src/controllers/v1/scrape.ts"]
    V2Route --> V2Search["searchController<br/>apps/api/src/controllers/v2/search.ts"]
    V2Route --> V2Agent["agentController<br/>apps/api/src/controllers/v2/agent.ts"]
```
Sources: [apps/api/src/routes/v1.ts:44-59](), [apps/api/src/routes/v2.ts:134-138](), [apps/api/src/controllers/v2/search.ts:84-114]()

For details, see [API Versioning Strategy](#4.1).

---

## 4.2 Scrape Endpoints

The `/scrape` endpoints handle synchronous and asynchronous single-page data extraction across all API versions [apps/api/src/routes/v1.ts:50-59](). Requests undergo blocklist screening, credit checks, and country restrictions before reaching the core controller [apps/api/src/routes/v1.ts:50-59]().

For details, see [Scrape Endpoints](#4.2).

Sources: [apps/api/src/routes/v1.ts:50-59]()

---

## 4.3 Crawl Endpoints

Asynchronous crawling and bulk data harvesting are exposed through `/crawl` and `/batch/scrape` endpoints [apps/api/src/routes/v1.ts:61-83](). These endpoints leverage job queues, concurrency limits, and idempotency middlewares to manage large-scale scraping operations.

For details, see [Crawl Endpoints](#4.3).

Sources: [apps/api/src/routes/v1.ts:61-83]()

---

## 4.4 Map Endpoints

The `/map` endpoints discover and filter URLs from target websites using sitemaps, index queries, and link filtering logic [apps/api/src/routes/v1.ts:95-103](), [apps/api/src/controllers/v2/map.ts:32-35](). 

For details, see [Map Endpoints](#4.4).

Sources: [apps/api/src/routes/v1.ts:95-103](), [apps/api/src/controllers/v2/map.ts:32-35]()

---

## 4.5 Extract and Agent Endpoints

LLM-powered extraction and autonomous agent workflows are exposed via `/extract` and `/agent` endpoints [apps/api/src/routes/v1.ts:167-175](), [apps/api/src/routes/v2.ts:42-43](). These routes process structured JSON schemas, prompts, and thread identifiers to perform complex reasoning and data synthesis.

For details, see [Extract and Agent Endpoints](#4.5).

Sources: [apps/api/src/routes/v1.ts:167-175](), [apps/api/src/routes/v2.ts:42-43]()

---

## 4.6 Search Endpoints

Web search integration is provided via `/search` endpoints, which support specialized categories such as developer and government sources alongside optional downstream scraping [apps/api/src/routes/v1.ts:85-93](), [apps/api/src/controllers/v2/search.ts:84-114]().

```mermaid
sequenceDiagram
    participant Client
    participant SearchRoute as searchController<br/>apps/api/src/controllers/v2/search.ts
    participant OTel as withSpan<br/>apps/api/src/lib/otel-tracer.ts
    participant Engine as executeSearch<br/>apps/search/execute.ts
    
    Client->>SearchRoute: POST /v2/search
    SearchRoute->>OTel: withSpan("api.search.request", ...)
    OTel->>Engine: executeSearch(req.body)
    Engine-->>SearchRoute: SearchResponse results
    SearchRoute-->>Client: JSON response
```
Sources: [apps/api/src/controllers/v2/search.ts:84-114](), [apps/api/src/search/execute.ts:29-29]()

For details, see [Search Endpoints](#4.6).

Sources: [apps/api/src/routes/v1.ts:85-93](), [apps/api/src/controllers/v2/search.ts:84-114]()

---

## 4.7 Browser Session Endpoints

Browser session routes under `/v2/browser` allow clients to manage remote browser sessions, execute scripts, and retrieve CDP endpoints for interactive debugging [apps/api/src/routes/v2.ts:73-82]().

For details, see [Browser Session Endpoints](#4.7).

Sources: [apps/api/src/routes/v2.ts:73-82]()

---

## 4.8 Request and Response Schemas

All incoming payloads and outgoing structures are strictly governed by Zod type definitions. v2 routes employ strict schema validation (`strictWithMessage`) to reject unauthorized properties and ensure robust data contracts [apps/api/src/controllers/v2/types.ts:86-107]().

For details, see [Request and Response Schemas](#4.8).

Sources: [apps/api/src/controllers/v2/types.ts:86-107]()

---

## 4.9 Job Status and Monitoring

Asynchronous operations return unique `jobId` tokens. Clients can monitor job progression via polling endpoints, WebSocket streams (`crawlStatusWSController`), or registered webhooks [apps/api/src/routes/v1.ts:120-135](), [apps/api/src/routes/v1.ts:165]().

For details, see [Job Status and Monitoring](#4.9).

Sources: [apps/api/src/routes/v1.ts:120-135](), [apps/api/src/routes/v1.ts:165]()

---

