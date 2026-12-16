<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/architecture_overview.mdx](docs/guides/architecture_overview.mdx)
- [docs/guides/code_examples/http_clients/parsel_httpx_example.py](docs/guides/code_examples/http_clients/parsel_httpx_example.py)
- [docs/guides/code_examples/http_headers/set_headers.py](docs/guides/code_examples/http_headers/set_headers.py)
- [docs/guides/http_clients.mdx](docs/guides/http_clients.mdx)
- [docs/guides/http_headers.mdx](docs/guides/http_headers.mdx)
- [src/crawlee/_types.py](src/crawlee/_types.py)
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py](src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py)
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py](src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py)
- [src/crawlee/crawlers/_basic/_basic_crawler.py](src/crawlee/crawlers/_basic/_basic_crawler.py)
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py](src/crawlee/crawlers/_playwright/_playwright_crawler.py)
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py](tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py)
- [tests/unit/crawlers/_basic/test_basic_crawler.py](tests/unit/crawlers/_basic/test_basic_crawler.py)
- [tests/unit/crawlers/_http/test_http_crawler.py](tests/unit/crawlers/_http/test_http_crawler.py)
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py](tests/unit/crawlers/_playwright/test_playwright_crawler.py)

</details>



## Purpose and Scope

This page explains how Crawlee Python's major components fit together and interact. The framework is organized into several interconnected subsystems:

- **Crawling Framework**: `BasicCrawler` [src/crawlee/crawlers/_basic/_basic_crawler.py:65]() and its HTTP/browser-based subclasses that orchestrate the request processing lifecycle
- **Storage System**: Persistent storage for requests, data, and key-value pairs with pluggable backend implementations
- **Request Management**: Queue/list systems for managing URLs to crawl
- **Autoscaling System**: Dynamic concurrency adjustment based on system resource monitoring
- **Session & Proxy Management**: Session pooling and proxy rotation for managing crawler identity
- **Configuration & Services**: Global configuration and service locator pattern for dependency injection

This page focuses on the high-level architecture and core patterns. For detailed information, see the respective child pages:
- Configuration and Service Locator → [Configuration and Service Locator](#2.1)
- Request Routing and Handlers → [Request Routing and Handlers](#2.2)
- Statistics, Logging and Observability → [Statistics, Logging and Observability](#2.3)
- Utilities and Helpers → [Utilities and Helpers](#2.4)

## Overall System Architecture

Crawlee Python is organized into layered subsystems that work together to provide a complete web crawling framework:

**System Component Overview**

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["crawlee CLI<br/>Project scaffolding"]
        UserCode["User Request Handlers<br/>@crawler.router.default_handler"]
    end
    
    subgraph "Core Crawling Framework"
        BasicCrawler["BasicCrawler<br/>━━━━━━━━━━━━<br/>Request lifecycle<br/>Error handling<br/>Statistics<br/>Router"]
        HttpCrawlers["HTTP Crawlers<br/>━━━━━━━━━━━━<br/>BeautifulSoupCrawler<br/>ParselCrawler<br/>HttpCrawler"]
        PlaywrightCrawler["PlaywrightCrawler<br/>━━━━━━━━━━━━<br/>Browser automation<br/>JavaScript execution"]
        AdaptiveCrawler["AdaptivePlaywrightCrawler<br/>━━━━━━━━━━━━<br/>HTTP/Browser switching"]
    end
    
    subgraph "Request Management"
        RequestQueue["RequestQueue<br/>Persistent queue"]
        RequestList["RequestList<br/>In-memory list"]
        RequestObj["Request<br/>━━━━━━━━━━━━<br/>url, method, headers<br/>user_data, state"]
        RobotsTxt["RobotsTxtFile<br/>robots.txt compliance"]
    end
    
    subgraph "HTTP & Browser Layer"
        HttpClient["HttpClient<br/>━━━━━━━━━━━━<br/>ImpitHttpClient<br/>HttpxHttpClient<br/>CurlImpersonateHttpClient"]
        BrowserPool["BrowserPool<br/>━━━━━━━━━━━━<br/>Playwright instance mgmt<br/>Page limits"]
        Fingerprint["FingerprintGenerator<br/>Header generation"]
    end
    
    subgraph "Storage System"
        StorageClient["StorageClient<br/>Abstract interface"]
        Dataset["Dataset<br/>Tabular data"]
        KVStore["KeyValueStore<br/>Key-value pairs"]
        Backends["Storage Backends<br/>━━━━━━━━━━━━<br/>FileSystem<br/>Memory<br/>SQL<br/>Redis"]
    end
    
    subgraph "Autoscaling & Monitoring"
        AutoscaledPool["AutoscaledPool<br/>━━━━━━━━━━━━<br/>Dynamic concurrency<br/>Task orchestration"]
        SystemStatus["SystemStatus<br/>Resource monitoring"]
        Snapshotter["Snapshotter<br/>CPU/Memory/EventLoop"]
        EventManager["EventManager<br/>Event pub/sub"]
    end
    
    subgraph "Session & Proxy"
        SessionPool["SessionPool<br/>Session rotation"]
        ProxyConfig["ProxyConfiguration<br/>Proxy rotation"]
    end
    
    subgraph "Configuration"
        ServiceLocator["service_locator<br/>Global registry"]
        Configuration["Configuration<br/>Environment vars"]
    end
    
    CLI --> UserCode
    UserCode --> BasicCrawler
    
    BasicCrawler --> HttpCrawlers
    BasicCrawler --> PlaywrightCrawler
    PlaywrightCrawler --> AdaptiveCrawler
    
    BasicCrawler --> RequestQueue
    BasicCrawler --> RequestList
    BasicCrawler --> RequestObj
    BasicCrawler --> RobotsTxt
    
    HttpCrawlers --> HttpClient
    PlaywrightCrawler --> BrowserPool
    PlaywrightCrawler --> Fingerprint
    AdaptiveCrawler --> HttpClient
    AdaptiveCrawler --> BrowserPool
    
    RequestQueue --> StorageClient
    Dataset --> StorageClient
    KVStore --> StorageClient
    StorageClient --> Backends
    
    BasicCrawler --> AutoscaledPool
    AutoscaledPool --> SystemStatus
    SystemStatus --> Snapshotter
    BasicCrawler --> EventManager
    
    BasicCrawler --> SessionPool
    BasicCrawler --> ProxyConfig
    
    BasicCrawler --> ServiceLocator
    ServiceLocator --> Configuration
    ServiceLocator --> StorageClient
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:247-270]()
- [src/crawlee/_service_locator.py:14-126]()

## Core Architectural Patterns

Crawlee Python is built on several key architectural patterns:

| Pattern | Purpose | Key Classes | Subsystem |
|---------|---------|-------------|-----------|
| **Service Locator** | Global registry for shared services | `ServiceLocator`, `service_locator` [src/crawlee/_service_locator.py:14-126]() | Configuration & Services |
| **ContextPipeline** | Composable request processing stages | `ContextPipeline`, context types [src/crawlee/crawlers/_basic/_context_pipeline.py]() | Crawling Framework |
| **Async Context Managers** | Resource lifecycle management | `AsyncExitStack`, storage classes | All subsystems |
| **Event-Driven** | Decoupled component communication | `EventManager`, `Event` enum [src/crawlee/events/_types.py]() | Event System |
| **Storage Abstraction** | Pluggable storage backends | `StorageClient`, implementations [src/crawlee/storage_clients/_base/_storage_client.py]() | Storage System |
| **Router Pattern** | Label-based request routing | `Router`, decorators [src/crawlee/router.py]() | Request Management |
| **Autoscaling** | Dynamic concurrency adjustment | `AutoscaledPool`, `SystemStatus` [src/crawlee/_autoscaling/_autoscaled_pool.py]() | Autoscaling & Monitoring |

These patterns work together to enable modularity, testability, extensibility, resource safety via async context managers, and component decoupling.

**Sources:**
- [src/crawlee/_service_locator.py:14-126]()
- [src/crawlee/crawlers/_basic/_context_pipeline.py]()
- [src/crawlee/events/_local_event_manager.py]()
- [src/crawlee/storage_clients/_base/_storage_client.py]()
- [src/crawlee/router.py]()
- [src/crawlee/_autoscaling/_autoscaled_pool.py]()

## Configuration and Service Locator

For detailed documentation on the configuration system, dependency injection, global vs crawler-specific settings, and storage client registration, see [Configuration and Service Locator](#2.1).

**Sources:**
- [src/crawlee/_service_locator.py:14-126]()
- [src/crawlee/configuration.py]()

## Request Routing and Handlers

For detailed documentation on the `Router` system, label-based routing, default handlers, error handlers, failed request handlers, and the `RequestHandlerRunResult` pattern, see [Request Routing and Handlers](#2.2).

**Sources:**
- [src/crawlee/router.py]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:65]()

## Statistics, Logging and Observability

For detailed documentation on the `Statistics` collector, error tracker, error snapshotter, logging configuration, and OpenTelemetry instrumentation of crawlers, see [Statistics, Logging and Observability](#2.3).

**Sources:**
- [src/crawlee/statistics/_statistics.py]()
- [src/crawlee/_log_config.py]()

## Utilities and Helpers

For detailed documentation on the `src/crawlee/_utils` toolbox including URL and public-suffix handling, `robots.txt` parsing [src/crawlee/_utils/robots.py](), HTML-to-text, file/byte-size helpers, recurring tasks [src/crawlee/_utils/recurring_task.py](), recoverable state, and wait helpers [src/crawlee/_utils/wait.py](), see [Utilities and Helpers](#2.4).

**Sources:**
- [src/crawlee/_utils/robots.py]()
- [src/crawlee/_utils/recurring_task.py]()
- [src/crawlee/_utils/wait.py]()

---

