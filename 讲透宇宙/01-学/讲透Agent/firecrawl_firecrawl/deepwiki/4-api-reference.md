<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 4 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/openapi.json](apps/api/openapi.json)
- [apps/api/src/controllers/v1/extract.ts](apps/api/src/controllers/v1/extract.ts)
- [apps/api/src/controllers/v1/map.ts](apps/api/src/controllers/v1/map.ts)
- [apps/api/src/controllers/v1/types.ts](apps/api/src/controllers/v1/types.ts)
- [apps/api/src/controllers/v2/agent.ts](apps/api/src/controllers/v2/agent.ts)
- [apps/api/src/controllers/v2/extract.ts](apps/api/src/controllers/v2/extract.ts)
- [apps/api/src/controllers/v2/map.ts](apps/api/src/controllers/v2/map.ts)
- [apps/api/src/controllers/v2/types.ts](apps/api/src/controllers/v2/types.ts)
- [apps/api/src/lib/request-credits-store.test.ts](apps/api/src/lib/request-credits-store.test.ts)
- [apps/api/src/lib/request-credits-store.ts](apps/api/src/lib/request-credits-store.ts)
- [apps/api/v1-openapi.json](apps/api/v1-openapi.json)
- [apps/js-sdk/firecrawl/src/index.ts](apps/js-sdk/firecrawl/src/index.ts)
- [apps/js-sdk/firecrawl/src/v2/methods/agent.ts](apps/js-sdk/firecrawl/src/v2/methods/agent.ts)
- [apps/python-sdk/firecrawl/v2/methods/agent.py](apps/python-sdk/firecrawl/v2/methods/agent.py)
- [apps/python-sdk/firecrawl/v2/methods/aio/agent.py](apps/python-sdk/firecrawl/v2/methods/aio/agent.py)

</details>



This document provides a comprehensive reference for the Firecrawl API, covering all available endpoints, request/response formats, data schemas, and versioning strategy. For detailed implementation of specific features, see the child pages for [API Versioning Strategy](#4.1), [Scrape Endpoints](#4.2), [Crawl Endpoints](#4.3), [Map Endpoints](#4.4), [Extract and Agent Endpoints](#4.5), [Search Endpoints](#4.6), [Browser Session Endpoints](#4.7), [Request and Response Schemas](#4.8), and [Job Status and Monitoring](#4.9).

---

## API Versioning Strategy

Firecrawl maintains multiple API versions (`v0`, `v1`, `v2`) with distinct capabilities and backward compatibility guarantees. All versions are served from the Express server routing layer.

### Version Comparison

| Feature | v0 | v1 | v2 |
|---------|-----|-----|-----|
| **Status** | Feature-frozen | Feature-frozen | Active development |
| **Formats** | String-based | String-based | Object-based with options |
| **Endpoints** | scrape, crawl, search | scrape, crawl, search, map, extract | scrape, crawl, search, map, extract, agent, batch_scrape, browser, research |
| **Actions** | Not supported | Supported | Enhanced support |
| **WebSocket** | No | Yes (`/v1/crawl/:id/ws`) | Yes (`/v2/crawl/:id/ws`) |
| **Schema Validation** | Basic | Enhanced | Strict with `strictWithMessage` (`apps/api/src/controllers/v2/types.ts:95-107` |

For details, see [API Versioning Strategy](#4.1).

### API Version Routing

```mermaid
graph TB
    Client["HTTP Client"]
    Express["Express Server<br/>apps/api/src/index.ts"]
    AuthMW["authMiddleware<br/>apps/api/src/controllers/auth.ts"]
    
    V1Router["v1Router<br/>apps/api/src/routes/v1.ts"]
    V2Router["v2Router<br/>apps/api/src/routes/v2.ts"]
    
    V1Scrape["scrapeController<br/>apps/api/src/controllers/v1/scrape.ts"]
    V1Map["mapController<br/>apps/api/src/controllers/v1/map.ts"]
    V2Agent["agentController<br/>apps/api/src/controllers/v2/agent.ts"]
    V2Extract["extractController<br/>apps/api/src/controllers/v2/extract.ts"]
    
    Client --> Express
    Express --> AuthMW
    AuthMW --> V1Router
    AuthMW --> V2Router
    
    V1Router --> V1Scrape
    V1Router --> V1Map
    V2Router --> V2Agent
    V2Router --> V2Extract
```

Sources: [apps/api/src/routes/v1.ts:50-93](), [apps/api/src/routes/v2.ts:180-200](), [apps/api/src/controllers/v2/agent.ts:26-29]()

---

## Common Request Patterns

All API requests follow common authentication, validation, and threat protection patterns enforced by middleware and controller logic.

### Authentication and Credit Flow

The system uses an **Auth Credit Usage Chunk (ACUC)** to track user permissions and limits in real-time. The `authMiddleware` utilizes `getACUC` to retrieve team data and rate limiters.

```mermaid
sequenceDiagram
    participant Client
    participant authMiddleware as authMiddleware<br/>apps/api/src/routes/shared.ts
    participant getACUC as getACUC<br/>apps/api/src/controllers/auth.ts
    participant Redis as Redis Cache
    participant DB as DB Read Replica
    
    Client->>authMiddleware: Request with Bearer Token
    authMiddleware->>getACUC: getACUC(api_key, mode)
    getACUC->>Redis: getValue(cacheKeyACUC)
    
    alt Cache Hit
        Redis-->>getACUC: JSON.parse(cachedACUC)
    else Cache Miss
        getACUC->>DB: authCreditUsageChunk(db, api_key)
        DB-->>getACUC: AuthCreditUsageChunkRow[]
        getACUC->>Redis: setValue(cacheKeyACUC, ..., 600)
    end
    
    getACUC-->>authMiddleware: AuthCreditUsageChunk
    authMiddleware->>authMiddleware: getAutumnRateLimiter(mode, multiplier)
    
    alt Valid Auth & Credits
        authMiddleware-->>Client: Proceed to Controller
    else Invalid / No Credits
        authMiddleware-->>Client: 401 Unauthorized / 402 Payment Required
    end
```

Sources: [apps/api/src/controllers/auth.ts:132-183](), [apps/api/src/services/rate-limiter.ts:81-95](), [apps/api/src/routes/shared.ts:1-50]()

### Schema Validation with Zod

All request bodies are validated using Zod schemas. The v2 API uses `strictWithMessage` to ensure no unrecognized keys are passed (`[apps/api/src/controllers/v2/types.ts:95-107]()`), providing explicit error messages during body parsing.

Sources: [apps/api/src/controllers/v2/types.ts:86-107]()

---

## URL Validation

All endpoints that accept URLs use consistent validation logic with protocol enforcement, reachability checks, and blocklist filtering.

### URL Schema Definition

The `URL` schema in v2 (`[apps/api/src/controllers/v2/types.ts:43-92]()`) and `url` schema in v1 (`[apps/api/src/controllers/v1/types.ts:48-97]()`) enforce:
- HTTP/HTTPS protocol (automatically prepending `http://` if missing).
- Valid top-level domain or local IP address if permitted.
- Structure validation via `checkUrl`.

Sources: [apps/api/src/controllers/v2/types.ts:43-92](), [apps/api/src/controllers/v1/types.ts:48-97]()

---

## Format System

The format system differs between v1 and v2. v1 uses string formats, whereas v2 uses robust object structures for granular control over extraction, screenshots, and metadata.

For details, see [Request and Response Schemas](#4.8).

Sources: [apps/api/src/controllers/v2/types.ts:403-425]()

---

## Endpoint Groups

### Scrape Endpoints
Synchronous and asynchronous endpoints for single-page data extraction. Handled by `scrapeController` across v1 and v2, supporting actions, multi-format responses, and proxy settings.
For details, see [Scrape Endpoints](#4.2).

Sources: [apps/api/openapi.json:19-115]()

### Crawl Endpoints
Asynchronous endpoints for multi-page discovery or bulk scraping via `/crawl` and `/batch/scrape`. Uses job queues and status monitoring.
For details, see [Crawl Endpoints](#4.3).

Sources: [apps/api/openapi.json:116-192]()

### Map Endpoints
Discovers URLs from a website using sitemaps, search index queries, and link filtering via `mapController` (`[apps/api/src/controllers/v2/map.ts:32-35]()`).
For details, see [Map Endpoints](#4.4).

Sources: [apps/api/src/controllers/v1/map.ts:90-134](), [apps/api/src/controllers/v2/map.ts:32-35]()

### Extract and Agent Endpoints
LLM-powered endpoints for structured data extraction and autonomous execution. Handled by `extractController` (`[apps/api/src/controllers/v2/extract.ts:35-38]()`) and `agentController` (`[apps/api/src/controllers/v2/agent.ts:26-29]()`), supporting JSON schemas, prompts, thread tracking, and execution modes.
For details, see [Extract and Agent Endpoints](#4.5).

Sources: [apps/api/src/controllers/v1/extract.ts:111-114](), [apps/api/src/controllers/v2/extract.ts:35-38](), [apps/api/src/controllers/v2/agent.ts:26-29]()

### Search Endpoints
Integrates web search with Firecrawl's scraping engine. v2 search supports developer categories through `research-proxy`.
For details, see [Search Endpoints](#4.6).

Sources: [apps/api/src/controllers/v2/research-proxy.ts:97-113]()

### Browser Session Endpoints
Remote browser management allowing for direct CDP access, script execution, and interactive sessions.
For details, see [Browser Session Endpoints](#4.7).

Sources: [apps/api/src/routes/v2.ts:58-63]()

---

## Job Status and Monitoring

Asynchronous operations return a `jobId`. Status is monitored via polling endpoints, Webhooks, or WebSockets (`crawlStatusWSController`).

For details, see [Job Status and Monitoring](#4.9).

Sources: [apps/api/src/routes/v1.ts:109-113](), [apps/api/src/services/webhook/schema.ts]()

---

## Summary

The Firecrawl API provides a unified interface for web data acquisition, combining reliable scraping engines with advanced LLM agents and mapping services across versioned namespaces.

Sources: [apps/api/src/types.ts:144-164]()

---

