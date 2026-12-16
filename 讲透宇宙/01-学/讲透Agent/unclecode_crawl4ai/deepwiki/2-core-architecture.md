<!-- source: DeepWiki mcp.deepwiki.com · repo unclecode/crawl4ai · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/chunking_strategy.py](crawl4ai/chunking_strategy.py)
- [crawl4ai/config.py](crawl4ai/config.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/extraction_strategy.py](crawl4ai/extraction_strategy.py)
- [crawl4ai/model_loader.py](crawl4ai/model_loader.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [crawl4ai/utils.py](crawl4ai/utils.py)
- [docs/examples/quickstart.py](docs/examples/quickstart.py)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)

</details>



This document provides a comprehensive overview of Crawl4AI's architecture, explaining how the major components interact to enable flexible, scalable web crawling. It covers the orchestration layer, browser management, content processing pipeline, configuration system, and data flow patterns.

For details on specific components:
- AsyncWebCrawler orchestrator: see [AsyncWebCrawler](#2.1)
- Crawler execution strategies: see [Crawler Strategy and Execution](#2.2)
- Configuration objects: see [Configuration System](#2.3)
- Data models and result structures: see [Data Models and Results](#2.4)
- Caching implementation: see [Caching and Database System](#2.5)

---

## System Overview

Crawl4AI follows a layered architecture with clear separation of concerns. At its core, the system provides three deployment modes (Python SDK, CLI, Docker API) that all converge on the same underlying components.

### Component Relationship Map

This diagram maps high-level system concepts to their concrete implementations in the codebase, bridging the "Natural Language Space" to the "Code Entity Space".

```mermaid
graph TB
    subgraph "Entry Points"
        SDK["crawl4ai.async_webcrawler.AsyncWebCrawler"]
        CLI["crawl4ai.cli:crwl"]
        Docker["crawl4ai.docker:FastAPI"]
    end
    
    subgraph "Orchestration: async_webcrawler.py"
        AWC["AsyncWebCrawler"]
        AWCInit["__init__"]
        AWCStart["start"]
        AWCRun["arun"]
        AWCRunMany["arun_many"]
        AWCClose["close"]
    end
    
    subgraph "Strategy: async_crawler_strategy.py"
        ACS["AsyncCrawlerStrategy"]
        APCS["AsyncPlaywrightCrawlerStrategy"]
        APCSCrawl["crawl"]
        APCSHooks["execute_hook"]
    end
    
    subgraph "Browser: browser_manager.py"
        BM["BrowserManager"]
        MB["ManagedBrowser"]
        BMStart["start"]
        BMClose["close"]
    end
    
    subgraph "Processing Pipeline"
        LXMLS["LXMLWebScrapingStrategy"]
        LXMLScrap["scrap"]
        DMG["DefaultMarkdownGenerator"]
        DMGGen["agenerate_markdown"]
        ES["ExtractionStrategy"]
    end
    
    subgraph "Data: async_database.py"
        ADM["AsyncDatabaseManager"]
        ADMInit["initialize"]
        ADMCache["acache_url"]
        ADMGet["aget_cached_url"]
        SQLite["crawl4ai.db"]
    end
    
    subgraph "Config: async_configs.py"
        BC["BrowserConfig"]
        CRC["CrawlerRunConfig"]
        LC["LLMConfig"]
    end
    
    SDK --> AWC
    AWC --> AWCInit
    AWC --> AWCStart
    AWC --> AWCRun
    AWC --> AWCRunMany
    AWC --> AWCClose
    
    AWCRun --> APCSCrawl
    AWCRunMany --> APCSCrawl
    
    APCS --> APCSCrawl
    APCS --> APCSHooks
    APCSCrawl --> BM
    
    BM --> BMStart
    BM --> BMClose
    BM --> MB
    
    APCSCrawl --> LXMLScrap
    LXMLScrap --> DMGGen
    
    AWC --> ADM
    ADM --> ADMInit
    ADM --> ADMCache
    ADM --> ADMGet
    
    BC --> BM
    CRC --> AWC
```

**Sources:** [crawl4ai/async_webcrawler.py:58-174](), [crawl4ai/async_crawler_strategy.py:46-118](), [crawl4ai/async_configs.py:354-680](), [crawl4ai/content_scraping_strategy.py:101-135](), [crawl4ai/browser_manager.py:44-173]()

---

## Core Components

### AsyncWebCrawler - Main Orchestrator

**Class:** `crawl4ai.async_webcrawler.AsyncWebCrawler`  
**Location:** [crawl4ai/async_webcrawler.py:58-111]()

The `AsyncWebCrawler` class is the main entry point for all crawling operations, implementing both context manager and explicit lifecycle patterns.

#### Class Structure and Key Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `__init__` | `(crawler_strategy, config, base_directory, thread_safe, logger, **kwargs)` | Initialize crawler with optional config objects [crawl4ai/async_webcrawler.py:115-154]() |
| `start` | `async def start() -> AsyncWebCrawler` | Initialize browser strategy and set ready flag [crawl4ai/async_webcrawler.py:176-186]() |
| `close` | `async def close()` | Clean up browser resources [crawl4ai/async_webcrawler.py:188-195]() |
| `arun` | `async def arun(url, config, **kwargs)` | Crawl single URL (decorated with deep crawling) [crawl4ai/async_webcrawler.py:170-171]() |
| `arun_many` | `async def arun_many(urls, config, **kwargs)` | Run the crawler for multiple sources using a dispatcher [crawl4ai/async_webcrawler.py:95]() |

#### Lifecycle Management

The class implements the async context manager protocol:

```python
# Pattern 1: Context manager (recommended)
async with AsyncWebCrawler() as crawler:
    result = await crawler.arun(url="https://example.com")

# Pattern 2: Explicit lifecycle
crawler = AsyncWebCrawler()
await crawler.start()
result = await crawler.arun(url="https://example.com")
await crawler.close()
```

**Sources:** [crawl4ai/async_webcrawler.py:58-111](), [crawl4ai/async_webcrawler.py:176-195]()

---

### Crawler Strategy Layer

**Abstract Base:** `AsyncCrawlerStrategy` [crawl4ai/async_crawler_strategy.py:36-44]()  
**Implementation:** `AsyncPlaywrightCrawlerStrategy` [crawl4ai/async_crawler_strategy.py:46-73]()

The strategy pattern decouples browser automation from orchestration. `AsyncPlaywrightCrawlerStrategy` uses `BrowserManager` to handle browser-specific tasks and lifecycle management [crawl4ai/async_crawler_strategy.py:114-118]().

#### Hook System

Hooks allow custom code injection at various points [crawl4ai/async_crawler_strategy.py:101-111]():

| Hook Type | Invocation Point |
|-----------|-----------------|
| `on_browser_created` | Called when a new browser instance is created [crawl4ai/async_crawler_strategy.py:132-136]() |
| `on_page_context_created` | Called when a new page context is created |
| `before_goto` | Called before a goto operation |
| `after_goto` | Called after a goto operation |
| `before_return_html` | Called before returning HTML content |

**Hook registration:** [crawl4ai/async_crawler_strategy.py:164-185]()

**Sources:** [crawl4ai/async_crawler_strategy.py:36-118](), [crawl4ai/async_crawler_strategy.py:164-185]()

---

### Configuration System

Crawl4AI uses specialized configuration classes defined in `crawl4ai/async_configs.py`.

#### Configuration Class Hierarchy

```mermaid
graph TB
    subgraph "Browser: BrowserConfig"
        BC["BrowserConfig"]
        BCProps["browser_type<br/>headless<br/>proxy_config<br/>user_agent"]
    end
    
    subgraph "Run: CrawlerRunConfig"
        CRC["CrawlerRunConfig"]
        CRCProps["cache_mode<br/>js_code<br/>css_selector<br/>extraction_strategy"]
    end
    
    subgraph "LLM: LLMConfig"
        LC["LLMConfig"]
        LCProps["provider<br/>api_token<br/>temperature"]
    end
    
    BC --> BCProps
    CRC --> CRCProps
    LC --> LCProps
```

**Validation:** The system uses a `Provenance` enum to distinguish between `TRUSTED` (SDK) and `UNTRUSTED` (Docker API) inputs, enforcing strict type allowlists for the latter [crawl4ai/async_configs.py:166-186]().

**Sources:** [crawl4ai/async_configs.py:125-156](), [crawl4ai/async_configs.py:166-186]()

---

### Data Models and Results

The `CrawlResult` class encapsulates all output from a crawl operation [crawl4ai/models.py:130-162]().

**Key Fields:**
- `html`, `cleaned_html`: Content variants [crawl4ai/models.py:131-135]()
- `markdown`: A property returning `StringCompatibleMarkdown` for backward compatibility [crawl4ai/models.py:189-199]()
- `media`, `links`: Extracted structured elements [crawl4ai/models.py:136-137]()
- `metadata`: Page metadata and HTTP headers [crawl4ai/models.py:145-148]()
- `screenshot`, `pdf`: Binary artifacts [crawl4ai/models.py:140-141]()

**Sources:** [crawl4ai/models.py:130-162](), [crawl4ai/models.py:189-199]()

---

### Cache and Database System

**Class:** `AsyncDatabaseManager` (aliased as `async_db_manager`) [crawl4ai/async_webcrawler.py:21]()  
**Storage:** SQLite for metadata + Filesystem for HTML cache.

#### Database Architecture

```mermaid
graph TB
    ADM["crawl4ai.async_database.async_db_manager"]
    Pool["Connection Pool<br/>asyncio.Lock"]
    SQLite["crawl4ai.db"]
    FSCache["Filesystem<br/>~/.crawl4ai/cache/"]
    
    ADM --> Pool
    Pool --> SQLite
    ADM --> FSCache
```

**Cache Validation:** The `CacheValidator` uses `head_fingerprint` to determine if cached content is still valid without re-downloading the entire page [crawl4ai/async_webcrawler.py:52-54]().

**Sources:** [crawl4ai/async_webcrawler.py:21-54](), [crawl4ai/async_webcrawler.py:160-162]()

---

## Request Flow Architecture

### Single URL Crawl Flow

```mermaid
sequenceDiagram
    participant User
    participant AWC as "AsyncWebCrawler"
    participant Strategy as "AsyncPlaywrightCrawlerStrategy"
    participant Scrap as "LXMLWebScrapingStrategy"
    
    User->>AWC: arun(url, config)
    AWC->>Strategy: crawl(url, config)
    Strategy-->>AWC: AsyncCrawlResponse
    AWC->>Scrap: scrap(url, html)
    Scrap-->>AWC: ScrapingResult
    AWC-->>User: CrawlResult
```

**Sources:** [crawl4ai/async_webcrawler.py:170-171](), [crawl4ai/async_crawler_strategy.py:42-44](), [crawl4ai/content_scraping_strategy.py:122-133]()

---

## Content Processing Pipeline

The pipeline transforms raw HTML into structured content through several stages.

1.  **Scraping:** `LXMLWebScrapingStrategy` extracts media items (images, videos, audios), links, and metadata using fast LXML parsing [crawl4ai/content_scraping_strategy.py:101-133]().
2.  **Markdown:** `DefaultMarkdownGenerator` converts the cleaned HTML into various markdown formats (raw, fit, citations) [crawl4ai/markdown_generation_strategy.py:24]().
3.  **Extraction:** Optional `ExtractionStrategy` (LLM, CSS, XPath, or Cosine similarity) extracts structured data from the processed text [crawl4ai/extraction_strategy.py:86-133]().

**Sources:** [crawl4ai/content_scraping_strategy.py:101-185](), [crawl4ai/extraction_strategy.py:86-133]()

---

## Key Architectural Patterns

### 1. Strategy Pattern
Pluggable behaviors for crawling, scraping, chunking, and extraction.
- `AsyncCrawlerStrategy` [crawl4ai/async_crawler_strategy.py:36]()
- `ExtractionStrategy` [crawl4ai/extraction_strategy.py:86]()
- `ContentScrapingStrategy` [crawl4ai/content_scraping_strategy.py:91]()

### 2. Adapter Pattern
Decouples browser implementation details from the strategy.
- `BrowserAdapter` (PlaywrightAdapter, UndetectedAdapter) [crawl4ai/async_crawler_strategy.py:25]()

### 3. Decorator Pattern
`DeepCrawlDecorator` dynamically extends `arun()` with traversal and link-following capabilities.
- `DeepCrawlDecorator` [crawl4ai/async_webcrawler.py:170-171]()

**Sources:** [crawl4ai/async_crawler_strategy.py:36](), [crawl4ai/extraction_strategy.py:86](), [crawl4ai/content_scraping_strategy.py:91](), [crawl4ai/async_webcrawler.py:170-171]()

---

