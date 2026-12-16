<!-- source: DeepWiki mcp.deepwiki.com · repo unclecode/crawl4ai · page 14 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/__version__.py](crawl4ai/__version__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_logger.py](crawl4ai/async_logger.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/chunking_strategy.py](crawl4ai/chunking_strategy.py)
- [crawl4ai/cli.py](crawl4ai/cli.py)
- [crawl4ai/config.py](crawl4ai/config.py)
- [crawl4ai/content_filter_strategy.py](crawl4ai/content_filter_strategy.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/deep_crawling/__init__.py](crawl4ai/deep_crawling/__init__.py)
- [crawl4ai/deep_crawling/bff_strategy.py](crawl4ai/deep_crawling/bff_strategy.py)
- [crawl4ai/deep_crawling/bfs_strategy.py](crawl4ai/deep_crawling/bfs_strategy.py)
- [crawl4ai/deep_crawling/crazy.py](crawl4ai/deep_crawling/crazy.py)
- [crawl4ai/deep_crawling/dfs_strategy.py](crawl4ai/deep_crawling/dfs_strategy.py)
- [crawl4ai/deep_crawling/filters.py](crawl4ai/deep_crawling/filters.py)
- [crawl4ai/deep_crawling/scorers.py](crawl4ai/deep_crawling/scorers.py)
- [crawl4ai/extraction_strategy.py](crawl4ai/extraction_strategy.py)
- [crawl4ai/model_loader.py](crawl4ai/model_loader.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [crawl4ai/utils.py](crawl4ai/utils.py)
- [deploy/docker/api.py](deploy/docker/api.py)
- [deploy/docker/auth.py](deploy/docker/auth.py)
- [deploy/docker/config.yml](deploy/docker/config.yml)
- [deploy/docker/job.py](deploy/docker/job.py)
- [deploy/docker/schemas.py](deploy/docker/schemas.py)
- [deploy/docker/server.py](deploy/docker/server.py)
- [deploy/docker/tests/test_security_2026_04_b2.py](deploy/docker/tests/test_security_2026_04_b2.py)
- [deploy/docker/utils.py](deploy/docker/utils.py)
- [deploy/docker/webhook.py](deploy/docker/webhook.py)
- [docs/examples/dfs_crawl_demo.py](docs/examples/dfs_crawl_demo.py)
- [docs/examples/llm_markdown_generator.py](docs/examples/llm_markdown_generator.py)
- [docs/examples/quickstart.py](docs/examples/quickstart.py)
- [docs/md_v2/core/fit-markdown.md](docs/md_v2/core/fit-markdown.md)
- [docs/md_v2/core/markdown-generation.md](docs/md_v2/core/markdown-generation.md)
- [docs/md_v2/core/simple-crawling.md](docs/md_v2/core/simple-crawling.md)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)
- [tests/deep_crawling/__init__.py](tests/deep_crawling/__init__.py)
- [tests/deep_crawling/test_deep_crawl_cancellation.py](tests/deep_crawling/test_deep_crawl_cancellation.py)
- [tests/deep_crawling/test_deep_crawl_resume.py](tests/deep_crawling/test_deep_crawl_resume.py)
- [tests/deep_crawling/test_deep_crawl_resume_integration.py](tests/deep_crawling/test_deep_crawl_resume_integration.py)
- [tests/docker/test_filter_deep_crawl.py](tests/docker/test_filter_deep_crawl.py)
- [tests/general/test_bff_scoring.py](tests/general/test_bff_scoring.py)
- [tests/test_async_logger_stderr.py](tests/test_async_logger_stderr.py)
- [tests/test_issue_1213_bm25_dedup.py](tests/test_issue_1213_bm25_dedup.py)
- [tests/test_issue_1370_1818_1762_1509.py](tests/test_issue_1370_1818_1762_1509.py)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used within the Crawl4AI framework. It serves as a reference for onboarding engineers to understand the underlying architecture and terminology.

## Core Concepts

### AsyncWebCrawler
The primary entry point for the Crawl4AI library. It manages the lifecycle of the crawling process, including browser initialization, content fetching, and processing. It supports both a context manager pattern and explicit start/stop methods [crawl4ai/async_webcrawler.py:58-111](). It includes a `DeepCrawlDecorator` to handle recursive crawling logic [crawl4ai/async_webcrawler.py:169-171]() and integrates with `AsyncUrlSeeder` and `DomainMapper` for discovery [crawl4ai/async_webcrawler.py:173-174]().

### Crawler Strategy
An abstraction layer that defines how a page is actually crawled. The default implementation is `AsyncPlaywrightCrawlerStrategy`, which uses Playwright to interact with web pages [crawl4ai/async_crawler_strategy.py:46-73](). It manages hooks, browser managers, and adapters [crawl4ai/async_crawler_strategy.py:91-118]().

### Browser Configuration (`BrowserConfig`)
A container for settings related to the browser instance itself, such as `headless` mode, `browser_type` (chromium, firefox, webkit), and proxy settings [crawl4ai/async_configs.py:40-114](). It supports class-level defaults via the `_with_defaults` decorator [crawl4ai/async_configs.py:40-51](). In Docker environments, it is often subject to untrusted input clamping [crawl4ai/async_configs.py:187-192]().

### Run Configuration (`CrawlerRunConfig`)
A container for settings that govern a specific crawl execution, including `cache_mode`, extraction strategies, and markdown generation options [crawl4ai/async_configs.py:125-156]().

## System Architecture Mapping

The following diagram bridges the gap between high-level natural language concepts and the specific code entities that implement them.

### Diagram: Concept to Code Mapping
"This diagram maps domain concepts to their respective implementation classes in the Crawl4AI codebase."

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Crawler Engine"]
        B["Browser Settings"]
        C["Execution Settings"]
        D["Content Scraper"]
        E["Data Extractor"]
        F["Deep Crawl Logic"]
        G["Docker API Server"]
    end

    subgraph "Code Entity Space"
        A1["AsyncWebCrawler"]
        B1["BrowserConfig"]
        C1["CrawlerRunConfig"]
        D1["LXMLWebScrapingStrategy"]
        E1["ExtractionStrategy"]
        F1["DeepCrawlDecorator"]
        G1["FastAPI in server.py"]
    end

    A -- "Implemented by" --> A1
    B -- "Defined in" --> B1
    C -- "Defined in" --> C1
    D -- "Logic in" --> D1
    E -- "Base class" --> E1
    F -- "Decorates arun in" --> F1
    G -- "Entry point" --> G1

    A1 --> B1
    A1 --> C1
    A1 --> D1
    A1 --> F1
    G1 --> A1
```
Sources: [crawl4ai/async_webcrawler.py:58-111](), [crawl4ai/async_webcrawler.py:169-171](), [crawl4ai/async_configs.py:40-156](), [crawl4ai/content_scraping_strategy.py:101-110](), [crawl4ai/extraction_strategy.py:86-89](), [deploy/docker/server.py:1-7]()

## Technical Terms & Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CDP** | Chrome DevTools Protocol. Used by `ManagedBrowser` to communicate with the browser process [crawl4ai/browser_manager.py:44-67](). | `crawl4ai/browser_manager.py` |
| **CacheMode** | An Enum defining how the crawler interacts with the database (e.g., `BYPASS`, `ALWAYS`, `REFRESH`) [crawl4ai/async_configs.py:29-29](). | `crawl4ai/async_configs.py` |
| **Dispatcher** | A component responsible for managing the execution of multiple crawl tasks, handling concurrency and rate limiting [crawl4ai/async_webcrawler.py:40-41](). | `crawl4ai/async_dispatcher.py` |
| **Hook** | A callback mechanism allowing users to inject custom logic at various stages of the crawl lifecycle [crawl4ai/async_crawler_strategy.py:101-111](). | `crawl4ai/async_crawler_strategy.py` |
| **Markdown Generator** | A strategy for converting cleaned HTML into LLM-friendly Markdown format [crawl4ai/async_configs.py:24-24](). | `crawl4ai/markdown_generation_strategy.py` |
| **Stealth Mode** | A set of browser configurations designed to evade bot detection systems [crawl4ai/browser_manager.py:95-100](). | `crawl4ai/browser_manager.py` |
| **Browser Adapter** | An interface that abstracts different browser drivers. `PlaywrightAdapter` is the default [crawl4ai/async_crawler_strategy.py:25-25](). | `crawl4ai/browser_adapter.py` |
| **Provenance** | Enum used to track if a config was created in-process (`TRUSTED`) or via network request (`UNTRUSTED`) [crawl4ai/async_configs.py:166-174](). | `crawl4ai/async_configs.py` |

Sources: [crawl4ai/browser_manager.py:44-100](), [crawl4ai/async_webcrawler.py:40-41](), [crawl4ai/async_crawler_strategy.py:101-111](), [crawl4ai/async_configs.py:24-174]()

## Data Flow and Extraction Pipeline

The extraction pipeline transforms raw web data into structured information. This process involves several strategies that can be chained or selected based on the configuration.

### Diagram: Data Extraction Pipeline
"The flow of data from a URL request to a structured CrawlResult, highlighting key code components."

```mermaid
sequenceDiagram
    participant U as User
    participant C as "AsyncWebCrawler"
    participant S as "AsyncPlaywrightCrawlerStrategy"
    participant SC as "LXMLWebScrapingStrategy"
    participant EX as "ExtractionStrategy"

    U->>C: arun(url, config)
    C->>S: crawl(url)
    S->>S: "Playwright Page Navigation"
    S-->>C: "AsyncCrawlResponse"
    C->>SC: scrap(html)
    SC-->>C: "ScrapingResult (Cleaned HTML, Media, Links)"
    C->>EX: extract(url, html)
    EX-->>C: "Extracted Data (JSON/List)"
    C-->>U: "CrawlResult"
```
Sources: [crawl4ai/async_webcrawler.py:93-110](), [crawl4ai/async_crawler_strategy.py:43-43](), [crawl4ai/content_scraping_strategy.py:122-133](), [crawl4ai/extraction_strategy.py:106-114]()

## Specialized Strategies

### Extraction Strategies
*   **LLMExtractionStrategy**: Uses Large Language Models to extract structured data based on a provided schema or instruction [crawl4ai/extraction_strategy.py:21-21]().
*   **JsonCssExtractionStrategy**: Uses CSS selectors to map HTML elements to a JSON structure [crawl4ai/async_configs.py:131-131]().
*   **CosineStrategy**: Employs semantic similarity and clustering to identify and extract relevant content blocks [crawl4ai/extraction_strategy.py:172-192]().

### Chunking Strategies
Used to break down long text into manageable pieces for LLM processing.
*   **RegexChunking**: Splits text based on regular expression patterns [crawl4ai/async_configs.py:22-22]().
*   **IdentityChunking**: Returns the input text as a single chunk [crawl4ai/async_webcrawler.py:23-23]().
*   **chunk_documents**: A utility function for efficient token-limited chunking with overlap [crawl4ai/utils.py:76-161]().

Sources: [crawl4ai/extraction_strategy.py:21-192](), [crawl4ai/async_configs.py:22-131](), [crawl4ai/async_webcrawler.py:23-23](), [crawl4ai/utils.py:76-161]()

## Deployment and Infrastructure

*   **Managed Browser**: A browser process started and monitored by Crawl4AI, often used for CDP connections [crawl4ai/browser_manager.py:44-48]().
*   **Memory Adaptive Dispatcher**: A dispatcher that monitors system memory and adjusts the concurrency of crawl jobs [crawl4ai/async_webcrawler.py:41-41]().
*   **AsyncDatabaseManager**: Manages the local SQLite database for caching crawl results and metadata [crawl4ai/async_webcrawler.py:21-21]().
*   **Capped Arun**: In Docker deployments, `AsyncWebCrawler.arun` is decorated with a global semaphore to enforce a hard cap on concurrent pages [deploy/docker/server.py:153-156]().

Sources: [crawl4ai/browser_manager.py:44-48](), [crawl4ai/async_webcrawler.py:21-41](), [deploy/docker/server.py:153-156]()