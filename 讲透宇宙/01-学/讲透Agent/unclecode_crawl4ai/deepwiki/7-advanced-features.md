<!-- source: DeepWiki mcp.deepwiki.com · repo unclecode/crawl4ai · page 7 Advanced Features · fetched 2026-11-13 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/antibot_detector.py](crawl4ai/antibot_detector.py)
- [crawl4ai/deep_crawling/__init__.py](crawl4ai/deep_crawling/__init__.py)
- [crawl4ai/deep_crawling/bff_strategy.py](crawl4ai/deep_crawling/bff_strategy.py)
- [crawl4ai/deep_crawling/bfs_strategy.py](crawl4ai/deep_crawling/bfs_strategy.py)
- [crawl4ai/deep_crawling/crazy.py](crawl4ai/deep_crawling/crazy.py)
- [crawl4ai/deep_crawling/dfs_strategy.py](crawl4ai/deep_crawling/dfs_strategy.py)
- [crawl4ai/deep_crawling/filters.py](crawl4ai/deep_crawling/filters.py)
- [crawl4ai/deep_crawling/scorers.py](crawl4ai/deep_crawling/scorers.py)
- [docs/examples/dfs_crawl_demo.py](docs/examples/dfs_crawl_demo.py)
- [docs/md_v2/advanced/anti-bot-and-fallback.md](docs/md_v2/advanced/anti-bot-and-fallback.md)
- [docs/md_v2/advanced/proxy-security.md](docs/md_v2/advanced/proxy-security.md)
- [docs/md_v2/advanced/undetected-browser.md](docs/md_v2/advanced/undetected-browser.md)
- [tests/deep_crawling/__init__.py](tests/deep_crawling/__init__.py)
- [tests/deep_crawling/test_deep_crawl_cancellation.py](tests/deep_crawling/test_deep_crawl_cancellation.py)
- [tests/deep_crawling/test_deep_crawl_resume.py](tests/deep_crawling/test_deep_crawl_resume.py)
- [tests/deep_crawling/test_deep_crawl_resume_integration.py](tests/deep_crawling/test_deep_crawl_resume_integration.py)
- [tests/docker/test_filter_deep_crawl.py](tests/docker/test_filter_deep_crawl.py)
- [tests/general/test_bff_scoring.py](tests/general/test_bff_scoring.py)
- [tests/proxy/test_antibot_detector.py](tests/proxy/test_antibot_detector.py)
- [tests/test_cloud_bugs_batch.py](tests/test_cloud_bugs_batch.py)

</details>



This page provides a high-level overview of Crawl4AI's advanced crawling capabilities, including deep traversal, adaptive learning, dynamic content handling, and the extensible hooks system. These features enable the crawler to move beyond simple page fetching into complex, multi-stage information gathering.

## Architecture Overview

Advanced features in Crawl4AI are implemented through a modular architecture of strategies, filters, and configuration objects. This design allows features like deep crawling or proxy rotation to be composed and swapped without modifying the core `AsyncWebCrawler` logic.

### Core Components and Their Interactions

The following diagram illustrates how advanced features interface with the core crawler.

**Crawl4AI Advanced Feature Map**
```mermaid
graph TB
    subgraph "EntryPoints"
        AWC["AsyncWebCrawler<br/>[crawl4ai/async_webcrawler.py]"]
        ArunMany["arun_many()<br/>Multi-URL Entry"]
    end
    
    subgraph "AdvancedTraversalLayer"
        DeepCrawl["DeepCrawlStrategy<br/>[crawl4ai/deep_crawling/base_strategy.py]"]
        BFS["BFSDeepCrawlStrategy<br/>[crawl4ai/deep_crawling/bfs_strategy.py]"]
        DFS["DFSDeepCrawlStrategy<br/>[crawl4ai/deep_crawling/dfs_strategy.py]"]
        BFF["BestFirstCrawlingStrategy<br/>[crawl4ai/deep_crawling/bff_strategy.py]"]
        
        Adaptive["AdaptiveCrawler<br/>[crawl4ai/adaptive_crawler.py]"]
    end
    
    subgraph "FilteringScoring"
        FilterChain["FilterChain<br/>[crawl4ai/deep_crawling/filters.py]"]
        URLScorer["URLScorer<br/>[crawl4ai/deep_crawling/scorers.py]"]
        Detector["AntibotDetector<br/>[crawl4ai/antibot_detector.py]"]
    end
    
    subgraph "ConfigurationSecurity"
        RunConfig["CrawlerRunConfig<br/>[crawl4ai/models.py]"]
        ProxyConfig["ProxyConfig<br/>[crawl4ai/models.py]"]
        Hooks["Hook System<br/>[crawl4ai/async_crawler_strategy.py]"]
    end
    
    AWC --> ArunMany
    ArunMany --> RunConfig
    RunConfig --> DeepCrawl
    RunConfig --> ProxyConfig
    
    DeepCrawl --> BFS
    DeepCrawl --> DFS
    DeepCrawl --> BFF
    
    DeepCrawl --> FilterChain
    DeepCrawl --> URLScorer
    
    AWC --> Detector
    AWC --> Hooks
```
Sources: [crawl4ai/async_webcrawler.py:1-100](), [crawl4ai/deep_crawling/__init__.py:1-47](), [crawl4ai/deep_crawling/bfs_strategy.py:16-39](), [crawl4ai/deep_crawling/bff_strategy.py:22-50]()

## Deep Crawling

Deep crawling allows Crawl4AI to discover and follow links automatically based on specific traversal strategies. Unlike standard crawling, which requires a list of URLs, deep crawling starts from a seed URL and explores the site graph.

*   **Strategies**: Supports Breadth-First (`BFSDeepCrawlStrategy`), Depth-First (`DFSDeepCrawlStrategy`), and Priority-based (`BestFirstCrawlingStrategy`) [crawl4ai/deep_crawling/__init__.py:2-5]().
*   **State Management**: Includes support for `resume_state` to recover from crashes and `on_state_change` callbacks for progress tracking [crawl4ai/deep_crawling/bfs_strategy.py:34-38](), [crawl4ai/deep_crawling/bff_strategy.py:45-47]().
*   **Limits**: Traversal is controlled via `max_depth` and `max_pages` to prevent infinite loops [crawl4ai/deep_crawling/bfs_strategy.py:40-45]().

For details, see [Deep Crawling](#7.1).

## Link Analysis and Filtering

To ensure deep crawling stays relevant, Crawl4AI employs an optimized filtering and scoring pipeline.

*   **FilterChain**: A composite of multiple `URLFilter` objects (e.g., `URLPatternFilter`, `DomainFilter`) that determines if a discovered link should be queued [crawl4ai/deep_crawling/filters.py:69-75]().
*   **URL Scoring**: The `URLScorer` assigns weights to links based on keywords, path depth, or content relevance [crawl4ai/deep_crawling/scorers.py:1-50]().
*   **Performance**: Filters are optimized using `__slots__` and concurrent application via `asyncio.gather` [crawl4ai/deep_crawling/filters.py:43-116]().

For details, see [Link Analysis and Filtering](#7.2).

## Anti-Bot Detection and Fallback

Crawl4AI includes a sophisticated heuristics engine to detect when a crawl has been blocked by anti-bot systems like Cloudflare, Akamai, or PerimeterX.

*   **Heuristics**: Uses tiered detection including structural markers (Tier 1), content patterns on short pages (Tier 2), and structural integrity checks (Tier 3) [crawl4ai/antibot_detector.py:22-111]().
*   **Data Detection**: Specifically handles browser-rendered JSON/XML to avoid false positives on API-like responses [crawl4ai/antibot_detector.py:121-135]().
*   **Escalation**: When a block is detected, the system can escalate through a list of proxies or trigger a `fallback_fetch_function` [docs/md_v2/advanced/anti-bot-and-fallback.md:28-42]().

For details, see [Proxy and Security](#7.6).

## Virtual Scroll and Dynamic Content

Crawl4AI handles modern web applications that use infinite scroll or lazy loading through `VirtualScrollConfig`.

*   **Detection**: Identifies if content is appended or replaced during scrolling.
*   **Wait Conditions**: Configurable delays and selector-based wait conditions ensure content is fully rendered before capture.

For details, see [Virtual Scroll and Dynamic Content](#7.3).

## Hooks System

The hook system allows developers to inject custom logic at specific points in the crawling lifecycle, such as after a browser is created or before a page is navigated.

**Crawler Lifecycle and Hook Points**
```mermaid
sequenceDiagram
    participant User as User Code
    participant Strategy as AsyncPlaywrightCrawlerStrategy
    participant Page as Browser Page
    
    User->>Strategy: set_hook("on_browser_created", ...)
    Strategy->>Strategy: execute_hook("on_browser_created")
    Strategy->>Page: New Page Context
    Strategy->>Strategy: execute_hook("on_page_context_created")
    Strategy->>Page: goto(url)
    Strategy->>Strategy: execute_hook("before_goto")
    Page-->>Strategy: Response
    Strategy->>Strategy: execute_hook("after_goto")
    Strategy->>Strategy: execute_hook("before_retrieve_html")
    Strategy->>User: CrawlResult
```
Sources: [crawl4ai/async_crawler_strategy.py:161-186](), [crawl4ai/async_crawler_strategy.py:554-700]()

For details, see [Hooks System](#7.5).

## Proxy and Security

Security features protect the crawler's identity and manage network access.

*   **Proxy Management**: Supports `ProxyConfig` for authenticated proxies and `ProxyRotationStrategy` for cycling through multiple IPs [docs/md_v2/advanced/proxy-security.md:5-116]().
*   **SSL Analysis**: Can perform per-request SSL certificate analysis to inspect subject, issuer, and validity [docs/md_v2/advanced/proxy-security.md:170-208]().
*   **Stealth Mode**: Includes anti-detection headers and browser fingerprinting protection.

For details, see [Proxy and Security](#7.6).

## URL Seeding and Domain Mapping

Crawl4AI provides tools for large-scale discovery before the high-resource browser phase.

*   **AsyncUrlSeeder**: Discovers URLs from external sources like sitemaps or the Common Crawl index.
*   **DomainMapper**: Performs comprehensive domain reconnaissance including subdomains across multiple sources.

For details, see [URL Seeding and Domain Mapping](#7.4).

## C4A-Script: Web Automation DSL

Crawl4AI introduces a domain-specific language for visual web automation. This allows for complex multi-step interactions, form filling, and data extraction using a human-readable syntax or a Blockly-based editor.

For details, see [C4A-Script: Web Automation DSL](#7.8).

## Network and Console Capture

For debugging and deep analysis, Crawl4AI can capture low-level browser events.

*   **Network Capture**: Logs all network requests and responses made by the page [docs/md_v2/advanced/proxy-security.md:185-208]().
*   **Console Capture**: Captures browser console logs (warnings, errors, info) for analysis of client-side failures.

For details, see [Network and Console Capture](#7.9).

---

