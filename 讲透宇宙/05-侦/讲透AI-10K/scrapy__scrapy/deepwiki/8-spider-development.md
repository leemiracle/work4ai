<!-- source: DeepWiki mcp.deepwiki.com · repo scrapy/scrapy · page 8 Spider Development · fetched 2026-11-19 -->

# Spider Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/spiders/__init__.py](scrapy/spiders/__init__.py)
- [scrapy/spiders/crawl.py](scrapy/spiders/crawl.py)
- [scrapy/spiders/feed.py](scrapy/spiders/feed.py)
- [scrapy/spiders/sitemap.py](scrapy/spiders/sitemap.py)
- [tests/test_spider.py](tests/test_spider.py)
- [tests/test_utils_spider.py](tests/test_utils_spider.py)

</details>





Spiders are classes that define how to crawl websites and extract structured data. A spider specifies initial requests, how to follow links, and how to parse downloaded pages to extract items. This page serves as a high-level guide to the Scrapy spider system, covering spider lifecycle, attributes, and core architecture.

**Related Child Pages**:
- [Spider Types and Patterns](#8.1) — Document `Spider`, `CrawlSpider`, `Rule` objects, `XMLFeedSpider`, `CSVFeedSpider`, `SitemapSpider`, and spider loading.
- [Data Extraction with Selectors](#8.2) — Explain CSS/XPath/JMESPath selectors, `SelectorList` methods, and extraction techniques.
- [Advanced Spider Features](#8.3) — Cover `spider.start()`, `from_crawler`, errbacks, `cb_kwargs`, `meta` dictionary usage, and spider contracts for testing callbacks.

---

## Spider Role in Scrapy Architecture

Spiders define crawling behavior and data extraction logic. The `Crawler` creates spider instances via `Spider.from_crawler()` at [scrapy/spiders/__init__.py:79-82]() and the `ExecutionEngine` calls spider methods to generate requests and process responses.

Title: Spider Request and Response Flow
```mermaid
graph TB
    subgraph "Code Entity Space"
        Spider_instance["Spider"]
        ExecutionEngine["ExecutionEngine"]
        Scheduler["Scheduler"]
        Downloader["Downloader"]
        Scraper["Scraper"]
        SpiderMiddlewareManager["SpiderMiddlewareManager"]
        ItemPipelineManager["ItemPipelineManager"]
    end

    Spider_instance -->|"start() yields Request"| ExecutionEngine
    ExecutionEngine -->|"enqueue"| Scheduler
    Scheduler -->|"next_request"| ExecutionEngine
    ExecutionEngine -->|"download"| Downloader
    Downloader -->|"Response"| ExecutionEngine
    ExecutionEngine -->|"scrape"| Scraper
    Scraper -->|"process_spider_input"| SpiderMiddlewareManager
    SpiderMiddlewareManager -->|"call"| Spider_instance
    Spider_instance -->|"callback yields"| SpiderMiddlewareManager
    SpiderMiddlewareManager -->|"process_spider_output"| Scraper
    Scraper -->|"Request"| ExecutionEngine
    Scraper -->|"Item"| ItemPipelineManager
```

**Sources**: [scrapy/spiders/__init__.py:79-82]()

---

## Spider Class Hierarchy

All spiders inherit from `scrapy.spiders.Spider` defined at [scrapy/spiders/__init__.py:33-166](). Scrapy provides specialized spider types for common crawling patterns. For detailed documentation on specific spider classes, feed parsers, sitemaps, and spider loading, see [Spider Types and Patterns](#8.1).

| Class | Module | Purpose | Child Page Link |
|-------|--------|---------|-----------------|
| `Spider` | `scrapy.spiders` | Base class - generic crawling | [Spider Types and Patterns](#8.1) |
| `CrawlSpider` | `scrapy.spiders.crawl` | Rule-based link following | [Spider Types and Patterns](#8.1) |
| `XMLFeedSpider` | `scrapy.spiders.feed` | Parse XML feeds by node | [Spider Types and Patterns](#8.1) |
| `CSVFeedSpider` | `scrapy.spiders.feed` | Parse CSV feeds by row | [Spider Types and Patterns](#8.1) |
| `SitemapSpider` | `scrapy.spiders.sitemap` | Crawl from sitemap.xml | [Spider Types and Patterns](#8.1) |

**Sources**: [scrapy/spiders/__init__.py:186-197](), [scrapy/spiders/crawl.py:106-110](), [scrapy/spiders/sitemap.py:29-35]()

---

## Essential Spider Attributes and Lifecycle

Every spider must define attributes like `name` and `start_urls` [scrapy/spiders/__init__.py:41-45](). The lifecycle spans instantiation via `from_crawler`, execution of `start()`, and cleanup via `close()` [scrapy/spiders/__init__.py:79-179]().

Title: Spider Attributes and Lifecycle Mapping
```mermaid
graph LR
    subgraph "Attributes"
        name["name: str"]
        start_urls["start_urls: list[str]"]
        custom_settings["custom_settings: dict"]
    end

    subgraph "Lifecycle Methods"
        from_crawler["from_crawler()"]
        init["__init__()"]
        start["start()"]
        parse["parse()"]
        close["close()"]
    end

    Spider_Class["Spider"] --> name
    Spider_Class --> start_urls
    Spider_Class --> custom_settings
    Spider_Class --> from_crawler
    from_crawler --> init
    init --> start
    start --> parse
    parse --> close
```

**Sources**: [scrapy/spiders/__init__.py:33-179]()

---

## Data Extraction Overview

Spiders extract data from `Response` objects using CSS, XPath, or JMESPath selectors. For detailed guidance on `Selector`, `SelectorList`, and advanced extraction techniques, see [Data Extraction with Selectors](#8.2).

**Sources**: [scrapy/spiders/feed.py:56-68]()

---

## Advanced Spider Features

Advanced spider behaviors include asynchronous `start()` generation, `cb_kwargs`, request `meta` handling, error callbacks (`errbacks`), and spider contracts for testing callbacks. For comprehensive coverage of these features, see [Advanced Spider Features](#8.3).

**Sources**: [scrapy/spiders/__init__.py:89-136](), [scrapy/spiders/crawl.py:134-139]()

---

