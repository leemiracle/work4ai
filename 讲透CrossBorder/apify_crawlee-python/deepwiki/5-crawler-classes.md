<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 5 Crawler Classes · fetched 2026-11-17 -->

# Crawler Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/_types.py](src/crawlee/_types.py)
- [src/crawlee/browsers/__init__.py](src/crawlee/browsers/__init__.py)
- [src/crawlee/crawlers/__init__.py](src/crawlee/crawlers/__init__.py)
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py](src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py)
- [src/crawlee/crawlers/_adaptive_playwright/__init__.py](src/crawlee/crawlers/_adaptive_playwright/__init__.py)
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py](src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py)
- [src/crawlee/crawlers/_basic/_basic_crawler.py](src/crawlee/crawlers/_basic/_basic_crawler.py)
- [src/crawlee/crawlers/_beautifulsoup/__init__.py](src/crawlee/crawlers/_beautifulsoup/__init__.py)
- [src/crawlee/crawlers/_parsel/__init__.py](src/crawlee/crawlers/_parsel/__init__.py)
- [src/crawlee/crawlers/_playwright/__init__.py](src/crawlee/crawlers/_playwright/__init__.py)
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py](src/crawlee/crawlers/_playwright/_playwright_crawler.py)
- [src/crawlee/crawlers/_pydantic_ai/__init__.py](src/crawlee/crawlers/_pydantic_ai/__init__.py)
- [src/crawlee/crawlers/_stagehand/__init__.py](src/crawlee/crawlers/_stagehand/__init__.py)
- [src/crawlee/http_clients/__init__.py](src/crawlee/http_clients/__init__.py)
- [src/crawlee/storage_clients/__init__.py](src/crawlee/storage_clients/__init__.py)
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py](tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py)
- [tests/unit/crawlers/_basic/test_basic_crawler.py](tests/unit/crawlers/_basic/test_basic_crawler.py)
- [tests/unit/crawlers/_http/test_http_crawler.py](tests/unit/crawlers/_http/test_http_crawler.py)
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py](tests/unit/crawlers/_playwright/test_playwright_crawler.py)

</details>



This page provides a high-level overview of the crawler class hierarchy in Crawlee, explaining the different crawler types available and guidance on when to use each one. Crawlers serve as the primary control interface for executing scraping tasks and browser automation workflows. Each crawler type builds on the foundational request lifecycle while optimizing for specific target environments—ranging from raw HTTP requests to dynamic browser automation and adaptive rendering detection.

For in-depth technical documentation, error handling, lifecycle pipelines, and advanced configurations, refer to the respective child pages:
- For foundational crawler mechanics, see [BasicCrawler](#5.1)
- For static content and parser integrations, see [HTTP-Based Crawlers](#5.2)
- For browser automation features, see [PlaywrightCrawler](#5.3)
- For dynamic rendering optimization, see [AdaptivePlaywrightCrawler](#5.4)
- For extensions and specialized extractors, see [Specialized Crawlers and Extensions](#5.5)

## Crawler Class Hierarchy

Crawlee implements a hierarchical crawler architecture where specialized extractors and protocol-specific engines inherit core features from the foundational `BasicCrawler` class.

Title: "Crawler Class Hierarchy"
```mermaid
graph TB
    BasicCrawler["BasicCrawler<br/>[src/crawlee/crawlers/_basic/_basic_crawler.py:64-1898]()<br/>━━━━━━━━━━━━<br/>Request lifecycle & retries<br/>Session management<br/>Statistics & AutoscaledPool"]
    
    AbstractHttpCrawler["AbstractHttpCrawler<br/>[src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:51-356]()<br/>━━━━━━━━━━━━<br/>HTTP client integration<br/>Response parsing abstraction"]
    
    HttpCrawler["HttpCrawler<br/>[src/crawlee/crawlers/_http/](href)<br/>Raw HTTP responses"]
    
    BeautifulSoupCrawler["BeautifulSoupCrawler<br/>[src/crawlee/crawlers/_beautifulsoup/](href)<br/>BeautifulSoup parser"]
    
    ParselCrawler["ParselCrawler<br/>[src/crawlee/crawlers/_parsel/](href)<br/>Parsel parser"]
    
    PlaywrightCrawler["PlaywrightCrawler<br/>[src/crawlee/crawlers/_playwright/_playwright_crawler.py:65-651]()<br/>━━━━━━━━━━━━<br/>BrowserPool integration<br/>Page navigation & hooks"]
    
    AdaptivePlaywrightCrawler["AdaptivePlaywrightCrawler<br/>[src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:83-514]()<br/>━━━━━━━━━━━━<br/>Dynamic HTTP/Browser switching<br/>RenderingTypePredictor"]

    BasicCrawler --> AbstractHttpCrawler
    BasicCrawler --> PlaywrightCrawler
    AbstractHttpCrawler --> HttpCrawler
    AbstractHttpCrawler --> BeautifulSoupCrawler
    AbstractHttpCrawler --> ParselCrawler
    PlaywrightCrawler --> AdaptivePlaywrightCrawler
```

Sources: [src/crawlee/crawlers/_basic/_basic_crawler.py:64-1898](), [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:51-356](), [src/crawlee/crawlers/_playwright/_playwright_crawler.py:65-651](), [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:83-514]()

## 5.1 BasicCrawler

The `BasicCrawler` class [src/crawlee/crawlers/_basic/_basic_crawler.py:64]() serves as the cornerstone of the Crawlee framework. It manages the core execution loop, integrating concurrency control via `AutoscaledPool`, request scheduling through request managers, session rotation, retry logic, error handling, and statistics tracking. All other specialized crawlers inherit these fundamental capabilities.

For detailed documentation regarding its lifecycle, error handling, retry logic, context pipeline architecture, and configuration options, see [BasicCrawler](#5.1).

Sources: [src/crawlee/crawlers/_basic/_basic_crawler.py:64-1898]()

## 5.2 HTTP-Based Crawlers

HTTP-based crawlers extend `AbstractHttpCrawler` [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:51]() to deliver high-performance scraping without browser overhead. Concrete implementations include `HttpCrawler`, `BeautifulSoupCrawler`, `ParselCrawler`, and `FileDownloadCrawler`. These classes utilize pluggable HTTP clients [src/crawlee/http_clients/__init__.py:5-25]() and integrated parsers to handle static content retrieval and link extraction efficiently.

For detailed coverage of static content crawling, parser integrations, and file download mechanisms, see [HTTP-Based Crawlers](#5.2).

Sources: [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:51-356](), [src/crawlee/http_clients/__init__.py:5-25]()

## 5.3 PlaywrightCrawler

`PlaywrightCrawler` [src/crawlee/crawlers/_playwright/_playwright_crawler.py:65]() integrates the Playwright browser automation library with Crawlee's core infrastructure. It utilizes `BrowserPool` to manage browser instances, pages, and navigation lifecycles while incorporating advanced features such as request interception, pre-navigation hooks, incognito isolation, and browser fingerprinting.

For comprehensive details on browser types, navigation options, cookie management, and pre-navigation hooks, see [PlaywrightCrawler](#5.3).

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:65-651](), [src/crawlee/browsers/__init__.py:11-39]()

## 5.4 AdaptivePlaywrightCrawler

`AdaptivePlaywrightCrawler` [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:83]() bridges static HTTP fetching and full browser automation. It employs a `RenderingTypePredictor` to dynamically evaluate target URLs and determine whether a page can be processed via lightweight HTTP requests or if it requires client-side JavaScript execution via Playwright.

For details regarding dynamic rendering detection, prediction models, and mode-switching mechanics, see [AdaptivePlaywrightCrawler](#5.4).

Sources: [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:83-514]()

## 5.5 Specialized Crawlers and Extensions

Beyond the standard hierarchy, Crawlee offers specialized extensions such as `StagehandCrawler` and `PydanticAiCrawler` integration layers for AI-driven extraction and advanced browser workflows. These classes extend crawler capabilities to support complex extraction schemas and custom pipeline stages.

For guidance on specialized extractors, LLM-driven tools, and implementing custom crawlers, see [Specialized Crawlers and Extensions](#5.5).

Sources: [src/crawlee/crawlers/__init__.py:63-107]()

---

