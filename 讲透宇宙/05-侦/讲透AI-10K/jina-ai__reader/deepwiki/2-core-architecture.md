<!-- source: DeepWiki mcp.deepwiki.com · repo jina-ai/reader · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/async-context.ts](src/services/async-context.ts)
- [src/services/registry.ts](src/services/registry.ts)
- [src/services/threaded.ts](src/services/threaded.ts)
- [src/stand-alone/crawl.ts](src/stand-alone/crawl.ts)
- [src/stand-alone/search.ts](src/stand-alone/search.ts)
- [src/stand-alone/serp.ts](src/stand-alone/serp.ts)

</details>



The Jina Reader codebase is built on a layered, service-oriented architecture designed for high-concurrency web crawling and search processing. It utilizes a Dependency Injection (DI) pattern to manage the lifecycle of various subsystems, from browser automation to LLM-based content extraction.

The system is primarily composed of three stand-alone server entrypoints that share a common core of services. These services are orchestrated via a registry system that handles request routing, serialization, and worker thread management.

### System Overview Diagram

This diagram illustrates how the entrypoint servers relate to the core orchestration layer and the underlying worker infrastructure.

**System Component Mapping**
```mermaid
graph TD
    subgraph "Entrypoint Layer (Koa Servers)"
        C["CrawlStandAloneServer (crawl.ts)"]
        S["SearchStandAloneServer (search.ts)"]
        SE["SERPStandAloneServer (serp.ts)"]
    end

    subgraph "Orchestration Layer (RPCRegistry)"
        R["RPCRegistry (registry.ts)"]
        ALC["AsyncLocalContext (async-context.ts)"]
        BE["ReaderEnvelope (registry.ts)"]
    end

    subgraph "Execution Layer"
        CH["CrawlerHost (api/crawler.ts)"]
        SH["SearcherHost (api/searcher.ts)"]
        SRH["SerpHost (api/serp.ts)"]
    end

    subgraph "Infrastructure"
        TSR["ThreadedServiceRegistry (threaded.ts)"]
        W["Worker Threads"]
        PT["PseudoTransfer (pseudo-transfer.ts)"]
    end

    C --> R
    S --> R
    SE --> R
    R --> ALC
    R --> BE
    
    R -- "Routes to" --> CH
    R -- "Routes to" --> SH
    R -- "Routes to" --> SRH
    
    CH & SH & SRH --> TSR
    TSR --> W
    TSR --> PT
```
**Sources:** [src/stand-alone/crawl.ts:24-38](), [src/stand-alone/search.ts:24-38](), [src/stand-alone/serp.ts:24-38](), [src/services/registry.ts:69-110](), [src/services/threaded.ts:17-30]().

---

## Stand-Alone Server Entrypoints

The application provides three distinct entrypoints, each optimized for a specific role. These are built using `KoaServer` from the `civkit` framework and support HTTP/2 (`h2c`) for efficient streaming [src/stand-alone/crawl.ts:4-50]().

*   **Crawl Server (`crawl.ts`)**: The primary engine for `r.jina.ai`. It instantiates `CrawlerHost` to handle URL-to-Markdown conversion [src/stand-alone/crawl.ts:7-38]().
*   **Search Server (`search.ts`)**: The engine for `s.jina.ai`. It uses `SearcherHost` to orchestrate web searches and subsequent page crawling [src/stand-alone/search.ts:7-38]().
*   **SERP Server (`serp.ts`)**: A specialized server for Search Engine Results Page (SERP) scraping, using `SerpHost` [src/stand-alone/serp.ts:20-33]().

Each server performs an asset walk on initialization to serve static files from the `public` directory [src/stand-alone/crawl.ts:57-66](). They also implement an `httpAlternativeServer` to listen on an alternative port (standard HTTP/1.1) alongside the HTTP/2 server [src/stand-alone/crawl.ts:68-86]().

For details, see [Stand-Alone Server Entrypoints](#2.1).

---

## Dependency Injection and Service Lifecycle

The codebase extensively uses `tsyringe` for dependency injection and `civkit`'s `AsyncService` for managing asynchronous initialization.

*   **Registry**: The `RPCRegistry` class manages the registration of RPC methods and provides the `makeShimController` to bridge Koa requests to service methods [src/services/registry.ts:69-110](). It uses a custom `ReaderEnvelope` to wrap responses based on the request's `Accept` header (JSON, Markdown, or Event-Stream) [src/services/registry.ts:18-66]().
*   **Context Management**: `AsyncLocalContext` tracks per-request state (like `traceId`) across asynchronous calls using `AsyncResource` to ensure trace continuity in HTTP/2 multiplexed environments [src/stand-alone/crawl.ts:123-139]().
*   **Threading**: `ThreadedServiceRegistry` manages a pool of worker threads, automatically scaling based on CPU cores and hyper-threading detection [src/services/threaded.ts:32-41](). It uses `PseudoTransfer` for cross-thread object serialization [src/services/threaded.ts:9-26]().
*   **Graceful Shutdown**: The `@Finalizer()` decorator is used to ensure services like HTTP servers and worker threads stand down cleanly by closing idle connections and stopping listeners [src/stand-alone/crawl.ts:141-158](), [src/services/threaded.ts:71-80]().

For details, see [Dependency Injection and Service Lifecycle](#2.2).

---

## Request Lifecycle

When a request hits one of the stand-alone servers, it follows a structured path through the architecture:

**Code Entity Request Flow**
```mermaid
sequenceDiagram
    participant K as KoaServer (crawl.ts/search.ts)
    participant M as AsyncHookMiddleware
    participant R as RPCRegistry
    participant E as ReaderEnvelope
    participant H as Host (CrawlerHost/SearcherHost)

    K->>M: HTTP Request
    activate M
    M->>M: setup AsyncLocalContext (traceId, googleTraceId)
    M->>R: next()
    deactivate M
    activate R
    R->>R: makeShimController()
    R->>H: Invoke RPC Method (e.g., CrawlerHost.crawl)
    activate H
    H-->>R: Return Result/Stream
    deactivate H
    R->>E: wrapOutput() / wrapError()
    activate E
    E-->>R: Formatted Output (JSON/Markdown/SSE)
    deactivate E
    R-->>K: Enveloped Response
    deactivate R
```
**Sources:** [src/stand-alone/crawl.ts:126-139](), [src/services/registry.ts:19-67](), [src/services/registry.ts:102-104](), [src/stand-alone/crawl.ts:120-120]().

---

## Data Models and Storage Layer

The system maintains a persistence layer for caching crawled content, tracking errors, and managing domain-specific configurations. The architecture is designed to support various storage backends through a unified interface.

*   **Caching**: The system caches results to improve performance and reduce costs, particularly for SERP results and crawled page content. 
*   **Models**: Key entities include `DomainBlockade` (for rate limiting/blocking), `ImgAlt` (for cached VLM-generated image descriptions), and `Crawled` (for page snapshots).
*   **Health Monitoring**: The `BlackHoleDetector` monitors network health and request success rates, integrated directly into the `RPCRegistry` lifecycle [src/services/registry.ts:98-105]().

For details, see [Data Models and Storage Layer](#2.3).

---

