<!-- source: DeepWiki mcp.deepwiki.com · repo scrapy/scrapy · page 3 Getting Started · fetched 2026-11-17 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/intro/overview.rst](docs/intro/overview.rst)
- [docs/intro/tutorial.rst](docs/intro/tutorial.rst)
- [docs/topics/exporters.rst](docs/topics/exporters.rst)
- [docs/topics/items.rst](docs/topics/items.rst)
- [docs/topics/loaders.rst](docs/topics/loaders.rst)
- [docs/topics/selectors.rst](docs/topics/selectors.rst)
- [docs/topics/shell.rst](docs/topics/shell.rst)

</details>



This section provides a high-level introduction to Scrapy for new users, covering fundamental concepts, project layout, and the basic crawling workflow. As a parent page, it summarizes core ideas and links to detailed child pages: see the [Tutorial](#3.1) for a step-by-step walkthrough of building a first spider, and [Basic Usage Patterns](#3.2) for common patterns like script execution and item processing [docs/intro/tutorial.rst:13-20](), [docs/topics/shell.rst:7-15]().

## Purpose and Scope

This guide introduces:
- What Scrapy is and its high-level architecture [docs/intro/overview.rst:7-13]()
- Project creation and directory layout [docs/intro/tutorial.rst:51-74]()
- Defining a basic spider class [docs/intro/tutorial.rst:99-115]()
- Interactive debugging with the shell [docs/topics/shell.rst:7-18]()

For installation requirements, see [Installation and Setup](#2). For detailed component documentation, see the relevant core sections.

Sources: [docs/intro/tutorial.rst:13-20](), [docs/intro/overview.rst:7-13](), [docs/intro/tutorial.rst:99-115](), [docs/topics/shell.rst:7-18]()

## What is Scrapy?

Scrapy is an application framework designed for crawling websites and extracting structured data [docs/intro/overview.rst:7-9](). It handles requests and responses asynchronously, allowing high-performance concurrent crawling while providing fine-grained control over politeness via settings like download delays and concurrency limits [docs/intro/overview.rst:75-89]().

### Crawling and Request-Response Lifecycle

Diagram: Crawling Lifecycle Architecture
```mermaid
flowchart TD
    User[""User_runs_scrapy_crawl""] --> Engine[""ExecutionEngine""]
    Engine --> SpiderStart[""QuotesSpider.start""]
    SpiderStart --> YieldReq[""scrapy.Request""]
    YieldReq --> Scheduler[""Scheduler""]
    Scheduler --> Downloader[""Downloader""]
    Downloader --> Response[""scrapy.http.TextResponse""]
    Response --> Callback[""QuotesSpider.parse""]
    Callback --> YieldData[""Yield_items_or_requests""]
```

Sources: [docs/intro/tutorial.rst:102-115](), [docs/intro/overview.rst:61-89]()

## Creating Projects and Spiders

Scrapy projects are initialized via the command line, generating a standardized directory structure containing configuration, items, middlewares, pipelines, settings, and spiders [docs/intro/tutorial.rst:51-74](). Spiders are Python classes subclassing `scrapy.Spider` that define initial requests via `start()` or `start_urls` and parse callbacks to handle responses [docs/intro/tutorial.rst:84-115]().

Sources: [docs/intro/tutorial.rst:51-74](), [docs/intro/tutorial.rst:84-115]()

## Interactive Debugging and Shell Usage

Scrapy provides an interactive shell for testing and debugging extraction expressions or running general Python code without executing the full spider [docs/topics/shell.rst:7-15](). The shell populates convenient objects like `response`, `request`, `spider`, and `settings` for immediate inspection [docs/topics/shell.rst:121-146]().

Sources: [docs/topics/shell.rst:7-15](), [docs/topics/shell.rst:121-146]()

## Mapping Concepts to Code

Diagram: Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        S[""QuotesSpider""]
        Req[""scrapy.Request""]
        Res[""scrapy.http.TextResponse""]
        CrawlerObj[""scrapy.crawler.Crawler""]
        SettingsObj[""scrapy.settings.Settings""]
    end

    subgraph "Natural Language Space"
        Crawl[""Crawling_Logic""]
        Fetch[""Network_Request""]
        Data[""Web_Content""]
        Management[""Crawler_Encapsulation""]
        Configuration[""Project_Settings""]
    end

    S -- "implements" --> Crawl
    Req -- "represents" --> Fetch
    Res -- "holds" --> Data
    CrawlerObj -- "manages" --> Management
    SettingsObj -- "configures" --> Configuration

    S --> Req
    Req --> Res
    Res --> S
    CrawlerObj --> S
    S --> SettingsObj
```

Sources: [docs/intro/tutorial.rst:99-115](), [docs/topics/shell.rst:121-146]()

## Next Steps and Child Pages

For detailed guides, proceed to the child pages:
- **[Tutorial](#3.1)**: Walk through creating your first project, writing spiders, following links, and exporting data [docs/intro/tutorial.rst:13-20]().
- **[Basic Usage Patterns](#3.2)**: Explore running spiders from scripts, leveraging the interactive shell for debugging, and handling items [docs/topics/shell.rst:7-15]().

Sources: [docs/intro/tutorial.rst:13-20](), [docs/topics/shell.rst:7-15]()

---

