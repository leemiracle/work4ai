<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 5 Spider Framework · fetched 2026-11-19 -->

# Spider Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spiders/architecture.md](docs/spiders/architecture.md)
- [docs/spiders/getting-started.md](docs/spiders/getting-started.md)
- [docs/spiders/proxy-blocking.md](docs/spiders/proxy-blocking.md)
- [scrapling/spiders/cache.py](scrapling/spiders/cache.py)
- [scrapling/spiders/checkpoint.py](scrapling/spiders/checkpoint.py)
- [scrapling/spiders/engine.py](scrapling/spiders/engine.py)
- [scrapling/spiders/result.py](scrapling/spiders/result.py)
- [scrapling/spiders/spider.py](scrapling/spiders/spider.py)
- [scrapling/spiders/throttle.py](scrapling/spiders/throttle.py)
- [tests/spiders/test_cache.py](tests/spiders/test_cache.py)
- [tests/spiders/test_cache_concurrent_writes.py](tests/spiders/test_cache_concurrent_writes.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



## Purpose and Scope

The Spider Framework provides a Scrapy-inspired async crawling system for building concurrent, multi-page web scrapers. It orchestrates the entire crawl lifecycle: scheduling requests, managing sessions, handling responses, processing extracted data, and persisting crawl state. The framework integrates Scrapling's fetcher subsystem ([Fetchers Overview](#2.3)) and parser subsystem ([HTML Parsing and Selectors](#2.2)) into a unified crawling API with built-in scheduling, concurrency control, and checkpointing [docs/spiders/architecture.md:8-10]().

This page provides a high-level overview of the spider framework's architecture and core concepts. For implementation details:
- Getting started, basic usage, and exports: see [Getting Started with Spiders](#5.1)
- Request creation, fingerprinting, and scheduler queueing: see [Requests and Responses in Spiders](#5.2)
- Session configuration, proxy rotation, and blocked-request handling: see [Spider Sessions and Proxy Management](#5.3)
- Concurrency control, pause/resume, and lifecycle hooks: see [Advanced Spider Features](#5.4)
- Specialized spiders and link extractors: see [Spider Templates and Link Extraction](#5.5)
- Using Scrapling inside Scrapy projects: see [Scrapy Integration](#5.6)
- AutoThrottle, robots.txt compliance, and caching: see [Politeness: AutoThrottle, robots.txt, and Caching](#5.7)

Sources: [docs/spiders/architecture.md:8-14]()

## Core Architecture

The spider framework consists of several interconnected components managed by the `CrawlerEngine` class defined in `scrapling/spiders/engine.py` [scrapling/spiders/engine.py:29-30]().

Title: Spider Framework Component Architecture
```mermaid
graph TB
    subgraph "User Definition"
        SpiderClass["SpiderClass<br/>scrapling.spiders.spider.Spider"]
        Config["Configuration<br/>name start_urls concurrent_requests allowed_domains download_delay"]
        ParseMethod["parseMethod<br/>AsyncGenerator"]
        ConfigureMethod["configureSessions<br/>Optional"]
    end
    
    subgraph "Execution Engine"
        CrawlerEngine["CrawlerEngine<br/>scrapling.spiders.engine.CrawlerEngine"]
        Scheduler["Scheduler<br/>scrapling.spiders.scheduler.Scheduler"]
        RequestQueue["PriorityQueue<br/>anyio.create_memory_object_stream"]
        SeenSet["SeenSet<br/>set_bytes"]
        Limiters["CapacityLimiter<br/>GlobalAndPerDomain"]
    end
    
    subgraph "Session Layer"
        SessionManager["SessionManager<br/>scrapling.spiders.session.SessionManager"]
        FetcherSessions["FetcherBrowserSessions<br/>StaticDynamicStealthy"]
    end
    
    subgraph "Request Processing"
        RequestObj["RequestObject<br/>scrapling.spiders.request.Request"]
        Fingerprinting["Fingerprint<br/>SHA1"]
        RobotsTxt["RobotsTxtManager<br/>scrapling.spiders.robotstxt.RobotsTxtManager"]
    end
    
    subgraph "Output & Persistence"
        ItemList["ItemList<br/>scrapling.spiders.result.ItemList"]
        CrawlStats["CrawlStats<br/>scrapling.spiders.result.CrawlStats"]
        Checkpoint["CheckpointManager<br/>scrapling.spiders.checkpoint.CheckpointManager"]
        Cache["ResponseCacheManager<br/>scrapling.spiders.cache.ResponseCacheManager"]
    end
    
    SpiderClass --> CrawlerEngine
    CrawlerEngine --> Scheduler
    CrawlerEngine --> SessionManager
    CrawlerEngine --> Checkpoint
    
    Scheduler --> RequestQueue
    Scheduler --> SeenSet
    
    CrawlerEngine --> RobotsTxt
    CrawlerEngine --> Limiters
    
    RequestObj --> Fingerprinting
    Fingerprinting --> SeenSet
    
    SessionManager --> FetcherSessions
    FetcherSessions --> ItemList
    FetcherSessions --> CrawlStats
    
    CrawlerEngine --> Cache
```
Sources: [scrapling/spiders/engine.py:32-95](), [scrapling/spiders/spider.py:65-153](), [docs/spiders/architecture.md:12-27]()

The framework operates across three core layers:
1. **User Definition Layer**: The `Spider` class containing configuration attributes and the `parse()` generator [scrapling/spiders/spider.py:65-71]().
2. **Execution Engine**: `CrawlerEngine` orchestrates the crawl loop, enforcing concurrency limits, domain rate limiting, and delays [scrapling/spiders/engine.py:29-30]().
3. **Session & I/O Layer**: `SessionManager` routes requests to the correct fetcher based on the request's `sid` attribute [scrapling/spiders/engine.py:151-153]().

Sources: [scrapling/spiders/engine.py:29-95](), [scrapling/spiders/spider.py:65-153]()

## The Spider Class

A spider is an abstract base class (`Spider`) that defines crawling behavior [scrapling/spiders/spider.py:65-69](). Every concrete spider must define a `name` and an asynchronous `parse()` generator method [scrapling/spiders/spider.py:71, 172-175]().

| Attribute | Default | Description |
|-----------|---------|-------------|
| `name` | `None` | Unique identifier for the spider [scrapling/spiders/spider.py:71]() |
| `start_urls` | `[]` | Initial URLs to start crawling from [scrapling/spiders/spider.py:72]() |
| `concurrent_requests` | `4` | Global concurrency limit [scrapling/spiders/spider.py:83]() |
| `download_delay` | `0.0` | Seconds to wait between requests [scrapling/spiders/spider.py:85]() |
| `robots_txt_obey` | `False` | Whether to respect robots.txt rules [scrapling/spiders/spider.py:76]() |

For details on creating spiders, configuration properties, and item exports, see [Getting Started with Spiders](#5.1).

Sources: [scrapling/spiders/spider.py:65-104](), [docs/spiders/getting-started.md:20-44]()

## Request Processing Pipeline

Title: Code Entity Flow: Request to Response
```mermaid
sequenceDiagram
    participant S as "Spider<br/>scrapling.spiders.spider.Spider"
    participant E as "CrawlerEngine<br/>scrapling.spiders.engine.CrawlerEngine"
    participant SCH as "Scheduler<br/>scrapling.spiders.scheduler.Scheduler"
    participant SM as "SessionManager<br/>scrapling.spiders.session.SessionManager"
    participant SES as "Session<br/>FetcherBrowser"

    S->>E: startRequests yields Request
    E->>SCH: enqueue Request [scrapling/spiders/engine.py:162]()
    SCH->>SCH: Fingerprinting and deduplicate
    E->>SCH: dequeue
    E->>E: rateLimiter check [scrapling/spiders/engine.py:138]()
    E->>SM: fetch Request [scrapling/spiders/engine.py:52]()
    SM->>SES: execute fetch based on Request.sid
    SES-->>E: return Response
    E->>S: parse Response callback [scrapling/spiders/engine.py:158]()
    S-->>E: yield New Request or Item dict
```
Sources: [scrapling/spiders/engine.py:154-180](), [docs/spiders/architecture.md:12-27]()

### Fingerprinting and Deduplication
Each `Request` is fingerprinted for deduplication based on its URL, method, body, and session ID [scrapling/spiders/engine.py:145-153](). The `Scheduler` filters duplicate requests automatically [scrapling/spiders/engine.py:41-45]().

### Priority Queue and Domain Filtering
Requests are maintained in a priority queue within the `Scheduler` [scrapling/spiders/engine.py:41-45](). Additionally, domain restrictions via `allowed_domains` ensure offsite requests are intercepted and counted [scrapling/spiders/engine.py:96-105, 161-166]().

For details on request creation, `response.follow()`, metadata, and queueing, see [Requests and Responses in Spiders](#5.2).

Sources: [scrapling/spiders/engine.py:41-105](), [scrapling/spiders/engine.py:155-166]()

## Session Management in Spiders

The `SessionManager` coordinates multiple named session instances [scrapling/spiders/session.py:5](). Spiders configure their sessions by overriding `configure_sessions()` [scrapling/spiders/spider.py:146]().

- **Routing**: Requests are routed to specific fetcher sessions using the `sid` attribute [scrapling/spiders/engine.py:151-153]().
- **Types**: Mix static HTTP sessions and browser-based stealthy sessions within the same crawl [docs/spiders/architecture.md:62-67]().

For detailed session configuration, proxy rotation via `ProxyRotator`, and blocked-request retry policies, see [Spider Sessions and Proxy Management](#5.3).

Sources: [scrapling/spiders/spider.py:143-153](), [scrapling/spiders/engine.py:151-153](), [docs/spiders/architecture.md:58-67]()

## Execution Modes

The framework provides two primary ways to execute a crawl:

### Batch Mode: `start()`
Runs the entire crawl to completion and returns a `CrawlResult` containing collected items and execution statistics [scrapling/spiders/spider.py:228-256]().

### Streaming Mode: `stream()`
An `AsyncGenerator` that yields items in real-time as they are scraped [scrapling/spiders/spider.py:258-289](). 

For advanced features such as concurrency tuning, streaming mode details, and checkpointing, see [Advanced Spider Features](#5.4).

Sources: [scrapling/spiders/spider.py:228-289](), [docs/spiders/architecture.md:52]()

## Results and Statistics

### CrawlResult and ItemList
The `CrawlResult` object encapsulates crawl outputs, holding an `ItemList` of scraped dictionaries [scrapling/spiders/result.py:37-38](). `ItemList` provides built-in methods to export data to JSON, JSON Lines, CSV, and XML formats [scrapling/spiders/result.py:40-118]().

### CrawlStats
The `CrawlStats` dataclass tracks operational metrics including request counts, failed requests, blocked requests, transferred bytes, elapsed time, and log level counts [scrapling/spiders/result.py:122-148]().

Sources: [scrapling/spiders/result.py:37-184]()

## Checkpoint System (Pause & Resume)

Spiders support atomic checkpointing via `CheckpointManager` to allow pausing and resuming crawls [scrapling/spiders/engine.py:89-90]().
- **Activation**: Enabled by passing a `crawldir` path to the spider constructor [scrapling/spiders/spider.py:106-111]().
- **Persistence**: Periodically saves pending requests and seen URL fingerprints to disk [scrapling/spiders/engine.py:88-93]().
- **Graceful Shutdown**: Intercepts `SIGINT` (Ctrl+C) to save a final checkpoint before exiting [scrapling/spiders/spider.py:1-2, docs/spiders/architecture.md:26]().

For details on checkpoint recovery and advanced execution features, see [Advanced Spider Features](#5.4).

Sources: [scrapling/spiders/engine.py:88-93](), [scrapling/spiders/checkpoint.py:23-81](), [docs/spiders/architecture.md:68-71]()

## Lifecycle Hooks and Specialized Spiders

Spiders provide several lifecycle hooks (`on_start`, `on_close`, `on_error`, `on_scraped_item`) for custom setup, error handling, and item filtering [scrapling/spiders/spider.py:178-226](). 

Additionally, the framework supports specialized spider classes (such as `CrawlSpider`, `SitemapSpider`, `ShopifySpider`, and `SiteToMarkdownSpider`), Scrapy integration decorators, and politeness features like AutoThrottle and robots.txt parsing [docs/spiders/architecture.md:8-10](). For details, see:
- [Advanced Spider Features](#5.4)
- [Spider Templates and Link Extraction](#5.5)
- [Scrapy Integration](#5.6)
- [Politeness: AutoThrottle, robots.txt, and Caching](#5.7)

Sources: [scrapling/spiders/spider.py:178-226](), [docs/spiders/architecture.md:8-14]()

---

