<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/guides/avoid_blocking.mdx](docs/guides/avoid_blocking.mdx)
- [docs/guides/code_examples/avoid_blocking/playwright_with_cloakbrowser.py](docs/guides/code_examples/avoid_blocking/playwright_with_cloakbrowser.py)
- [docs/introduction/01_setting_up.mdx](docs/introduction/01_setting_up.mdx)
- [docs/introduction/03_adding_more_urls.mdx](docs/introduction/03_adding_more_urls.mdx)
- [docs/introduction/08_refactoring.mdx](docs/introduction/08_refactoring.mdx)
- [docs/introduction/09_running_in_cloud.mdx](docs/introduction/09_running_in_cloud.mdx)
- [pyproject.toml](pyproject.toml)
- [src/crawlee/__init__.py](src/crawlee/__init__.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [uv.lock](uv.lock)

</details>



This document provides a high-level introduction to the Crawlee Python framework, covering its purpose, core architecture, and major system components. As a parent page, it introduces core concepts and links out to detailed child pages for specific sub-topics.

## Purpose and Scope

Crawlee is a web scraping and browser automation library designed to help developers build reliable, production-grade web scrapers in Python [README.md:9-26](). It provides end-to-end functionality for crawling websites, extracting data, and storing results, while handling technical complexities such as HTTP communication, browser automation, request queueing, error handling, and resource management.

For deeper technical details, refer to the child pages:
- For installation, package extras, and quick-start guides, see [Getting Started](#1.1).
- For package layout, public exports, and lazy-loading mechanisms, see [Package Structure and Public API](#1.2).
- For release history, versioning policies, and migration guides, see [Upgrading and Versioning](#1.3).

Sources: [README.md:1-26](), [pyproject.toml:1-13]()

## What is Crawlee?

Crawlee is a production-ready framework that abstracts away common web scraping challenges [README.md:26-28](). At its core, the framework provides:

- **Unified crawling interface**: Consistent APIs across HTTP-based and browser-based crawlers.
- **Automatic parallelization**: Dynamic concurrency management via `AutoscaledPool` based on real-time system resource monitoring.
- **Built-in resilience**: Automatic retries, session rotation, proxy management, and error tracking.
- **Persistent storage**: Queue-based URL management and multiple storage backends (FileSystem, SQL, Redis, Memory).
- **Type safety**: Complete type hint coverage for improved developer experience and static analysis [pyproject.toml:14-26]().

The framework targets Python 3.10 through 3.15 and leverages modern `asyncio` patterns throughout [pyproject.toml:13-24]().

Sources: [README.md:26-29](), [pyproject.toml:13-50](), [src/crawlee/__init__.py:1-21]()

## System Architecture

The following diagram illustrates how major components and subsystems within Crawlee interact:

```mermaid
graph TB
    subgraph "UserSpace"
        CLI["_cli.py"]
        UserCode["main.py"]
    end
    
    subgraph "CrawlerLayer"
        BasicCrawler["BasicCrawler<br/>_basic_crawler.py"]
        BeautifulSoup["BeautifulSoupCrawler<br/>_beautifulsoup_crawler.py"]
        Playwright["PlaywrightCrawler<br/>_playwright_crawler.py"]
        Adaptive["AdaptivePlaywrightCrawler<br/>_adaptive_playwright_crawler.py"]
    end
    
    subgraph "RequestManagement"
        Request["Request<br/>_request.py"]
        RequestQueue["RequestQueue<br/>_request_queue.py"]
    end
    
    subgraph "Engines"
        HttpClient["HttpClient<br/>_base.py"]
        BrowserPool["BrowserPool<br/>_browser_pool.py"]
    end
    
    subgraph "StorageLayer"
        Dataset["Dataset<br/>_dataset.py"]
        KeyValueStore["KeyValueStore<br/>_key_value_store.py"]
        StorageClient["StorageClient<br/>_storage_client.py"]
    end
    
    subgraph "CoreServices"
        ServiceLocator["service_locator<br/>_service_locator.py"]
        Configuration["Configuration<br/>_configuration.py"]
        AutoscaledPool["AutoscaledPool<br/>_autoscaled_pool.py"]
    end
    
    CLI --> UserCode
    UserCode --> BeautifulSoup
    UserCode --> Playwright
    UserCode --> Adaptive
    
    BeautifulSoup --> BasicCrawler
    Playwright --> BasicCrawler
    Adaptive --> Playwright
    
    BasicCrawler --> Request
    BasicCrawler --> RequestQueue
    BasicCrawler --> AutoscaledPool
    
    BeautifulSoup --> HttpClient
    Playwright --> BrowserPool
    
    BasicCrawler --> Dataset
    BasicCrawler --> KeyValueStore
    
    Dataset --> StorageClient
    KeyValueStore --> StorageClient
    RequestQueue --> StorageClient
    
    ServiceLocator --> Configuration
    ServiceLocator --> StorageClient
    BasicCrawler --> ServiceLocator
```

Sources: [src/crawlee/__init__.py:1-21](), [pyproject.toml:136-138]()

## Architecture Layers

Crawlee is organized into modular architectural layers separating concerns from user interfaces down to core storage and autoscaling backends:

```mermaid
graph TB
    subgraph "LayerInterface"
        UserScript["User Crawler Script"]
        CrawleeCLI["crawlee CLI<br/>src/crawlee/_cli.py"]
    end
    
    subgraph "LayerCrawlers"
        BasicCrawler["BasicCrawler<br/>src/crawlee/crawlers/_basic_crawler.py"]
        BeautifulSoupCrawler["BeautifulSoupCrawler<br/>src/crawlee/crawlers/_beautifulsoup_crawler.py"]
        PlaywrightCrawler["PlaywrightCrawler<br/>src/crawlee/crawlers/_playwright_crawler.py"]
        AdaptivePlaywrightCrawler["AdaptivePlaywrightCrawler<br/>src/crawlee/crawlers/_adaptive_playwright_crawler.py"]
    end
    
    subgraph "LayerRequest"
        Request["Request<br/>src/crawlee/_request.py"]
        Router["Router<br/>src/crawlee/routers/_router.py"]
        SessionPool["SessionPool<br/>src/crawlee/sessions/_session_pool.py"]
    end
    
    subgraph "LayerEngines"
        ImpitHttpClient["ImpitHttpClient<br/>src/crawlee/http_clients/_impit_http_client.py"]
        BrowserPool["BrowserPool<br/>src/crawlee/browsers/_browser_pool.py"]
    end
    
    subgraph "LayerStorage"
        RequestQueue["RequestQueue<br/>src/crawlee/storages/_request_queue.py"]
        Dataset["Dataset<br/>src/crawlee/storages/_dataset.py"]
        KeyValueStore["KeyValueStore<br/>src/crawlee/storages/_key_value_store.py"]
        StorageClient["StorageClient<br/>src/crawlee/storages/_storage_client.py"]
    end
    
    subgraph "LayerAutoscaling"
        AutoscaledPool["AutoscaledPool<br/>src/crawlee/_autoscaling/_autoscaled_pool.py"]
        SystemStatus["SystemStatus<br/>src/crawlee/_autoscaling/_system_status.py"]
    end
    
    subgraph "LayerCore"
        ServiceLocator["service_locator<br/>src/crawlee/_service_locator.py"]
        Configuration["Configuration<br/>src/crawlee/_configuration.py"]
    end
    
    UserScript --> BasicCrawler
    UserScript --> BeautifulSoupCrawler
    UserScript --> PlaywrightCrawler
    UserScript --> AdaptivePlaywrightCrawler
    CrawleeCLI -.-> UserScript
    
    BeautifulSoupCrawler --> BasicCrawler
    PlaywrightCrawler --> BasicCrawler
    AdaptivePlaywrightCrawler --> PlaywrightCrawler
    
    BasicCrawler --> Request
    BasicCrawler --> Router
    BasicCrawler --> SessionPool
    
    BeautifulSoupCrawler --> ImpitHttpClient
    PlaywrightCrawler --> BrowserPool
    
    BasicCrawler --> RequestQueue
    BasicCrawler --> Dataset
    BasicCrawler --> KeyValueStore
    
    RequestQueue --> StorageClient
    Dataset --> StorageClient
    KeyValueStore --> StorageClient
    
    BasicCrawler --> AutoscaledPool
    AutoscaledPool --> SystemStatus
    
    BasicCrawler --> ServiceLocator
    ServiceLocator --> Configuration
    ServiceLocator --> StorageClient
```

Sources: [src/crawlee/crawlers/](), [src/crawlee/storages/](), [src/crawlee/_autoscaling/](), [src/crawlee/_service_locator.py]()

## Child Pages

For detailed documentation, guides, and package information, please proceed to the child pages:

- **[Getting Started](#1.1)** — Covers installation instructions, optional dependency extras (`[all]`, `[playwright]`, `[beautifulsoup]`, etc.), quick-start scripts, and project initialization using the `crawlee` CLI [README.md:34-80](), [docs/introduction/01_setting_up.mdx]().
- **[Package Structure and Public API](#1.2)** — Details the layout of `src/crawlee`, module exports in `__init__.py` files, optional dependency groupings in `pyproject.toml`, and the lazy-import mechanism [src/crawlee/__init__.py:1-21](), [pyproject.toml:37-101]().
- **[Upgrading and Versioning](#1.3)** — Outlines release versioning (targeting v1.x stability), changelog practices, breaking changes, and migration notes for users coming from earlier versions or alternative libraries like Scrapy [CHANGELOG.md:1-25](), [pyproject.toml:5-10]().

Sources: [README.md:34-80](), [pyproject.toml:5-101](), [src/crawlee/__init__.py:1-21](), [CHANGELOG.md:1-25]()

---

