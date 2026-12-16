<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 6 Web Scraping Engine · fetched 2026-11-13 -->

# Web Scraping Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/lib/error-serde.ts](apps/api/src/lib/error-serde.ts)
- [apps/api/src/lib/error.ts](apps/api/src/lib/error.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts)
- [apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts](apps/api/src/scraper/scrapeURL/engines/fire-engine/scrape.ts)
- [apps/api/src/scraper/scrapeURL/engines/index.ts](apps/api/src/scraper/scrapeURL/engines/index.ts)
- [apps/api/src/scraper/scrapeURL/error.ts](apps/api/src/scraper/scrapeURL/error.ts)
- [apps/api/src/scraper/scrapeURL/index.ts](apps/api/src/scraper/scrapeURL/index.ts)

</details>



The Web Scraping Engine is the core system responsible for fetching and extracting content from URLs. It orchestrates multiple scraping strategies (engines) with automatic fallback, handles various content types (HTML, PDF, documents), and applies transformations to produce structured data. The engine implements retry logic, feature flag adjustments, and timeout management to maximize scraping success rates across diverse websites.

For details on multi-page crawling and URL discovery, see [Web Crawler System](#7). For LLM-based extraction workflows, see [LLM and AI Integration](#8).

---

## Architecture Overview

The scraping engine follows a pipeline architecture where a URL flows through engine selection, execution with fallback, and transformation stages. The `scrapeURL` function in `apps/api/src/scraper/scrapeURL/index.ts` serves as the orchestrator, coordinating between multiple specialized engines.

### Scraping Pipeline Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        runWebScraper["runWebScraper<br/>(apps/api/src/scraper/WebScraper/runWebScraper.ts)"]
        startWebScraperPipeline["startWebScraperPipeline<br/>(apps/api/src/scraper/WebScraper/runWebScraper.ts)"]
    end
    
    subgraph "Orchestration Layer"
        scrapeURL["scrapeURL<br/>(apps/api/src/scraper/scrapeURL/index.ts)"]
        buildMetaObject["buildMetaObject<br/>(apps/api/src/scraper/scrapeURL/index.ts)"]
        scrapeURLLoop["scrapeURLLoop<br/>(apps/api/src/scraper/scrapeURL/index.ts)"]
    end
    
    subgraph "Engine Selection"
        buildFallbackList["buildFallbackList<br/>(apps/api/src/scraper/scrapeURL/engines/index.ts)"]
        engineHandlers["engineHandlers<br/>(apps/api/src/scraper/scrapeURL/engines/index.ts)"]
    end
    
    subgraph "Post-Processing"
        executeTransformers["executeTransformers<br/>(apps/api/src/scraper/scrapeURL/transformers/index.ts)"]
    end
    
    subgraph "Output"
        EngineScrapeResult["EngineScrapeResult<br/>(apps/api/src/scraper/scrapeURL/engines/index.ts)"]
        Document["Document<br/>(apps/api/src/controllers/v2/types.ts)"]
    end
    
    runWebScraper --> startWebScraperPipeline
    startWebScraperPipeline --> scrapeURL
    scrapeURL --> buildMetaObject
    buildMetaObject --> scrapeURLLoop
    scrapeURLLoop --> buildFallbackList
    buildFallbackList --> engineHandlers
    engineHandlers --> EngineScrapeResult
    EngineScrapeResult --> executeTransformers
    executeTransformers --> Document
```

Sources: [apps/api/src/scraper/scrapeURL/index.ts:1-123](), [apps/api/src/scraper/scrapeURL/engines/index.ts:1-197]()

---

## Subsystems and Child Pages

### 6.1 scrapeURL Orchestrator
The orchestrator manages the lifecycle of a single URL scrape request, initializing the `Meta` object [apps/api/src/scraper/scrapeURL/index.ts:164-207](), selecting appropriate engines, managing timeouts via `AbortManager` [apps/api/src/scraper/scrapeURL/lib/abortManager.ts](), and executing the retry waterfall loop.

For details, see [scrapeURL Orchestrator](#6.1).

Sources: [apps/api/src/scraper/scrapeURL/index.ts:1-123]()

---

### 6.2 Scraping Engines
Firecrawl supports a diverse suite of scraping engines tailored to different targets and protocols, including Fire Engine (CDP and TLS Client), Playwright, raw HTTP fetch, index queries, PDF/document processors, image OCR, X/Twitter APIs, and Exchange routers [apps/api/src/scraper/scrapeURL/engines/index.ts:53-70]().

For details, see [Scraping Engines](#6.2).

Sources: [apps/api/src/scraper/scrapeURL/engines/index.ts:53-70]()

---

### 6.3 Fire Engine Integration
Fire Engine is the primary high-performance scraping infrastructure, supporting Chrome CDP for JavaScript-heavy rendering and TLS-client modes for fast anti-bot resistant extraction [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:1-196](). It handles asynchronous job submission, polling via `fireEngineCheckStatus` [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:149-156](), and cleanup via `fireEngineDelete` [apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts:7-30]().

For details, see [Fire Engine Integration](#6.3).

Sources: [apps/api/src/scraper/scrapeURL/engines/fire-engine/index.ts:1-196](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/checkStatus.ts:149-156](), [apps/api/src/scraper/scrapeURL/engines/fire-engine/delete.ts:7-30]()

---

### 6.4 Transformer Pipeline
Once raw content is retrieved by an engine, the transformer stack executes a series of normalization steps including HTML cleanup [apps/api/src/scraper/scrapeURL/lib/removeUnwantedElements.ts](), markdown conversion [apps/api/src/lib/html-to-markdown.ts](), metadata/link extraction, LLM-based structured data extraction [apps/api/src/scraper/scrapeURL/transformers/llmExtract.ts](), and branding analysis.

For details, see [Transformer Pipeline](#6.4).

Sources: [apps/api/src/scraper/scrapeURL/index.ts:66-67]()

---

### 6.5 PDF and Document Processing
Specialized processors handle binary documents and PDFs. This includes Rust-native PDF parsing, asynchronous Fire-PDF submit/poll/cache workflows [apps/api/src/scraper/scrapeURL/engines/pdf/fire-pdf/async.ts](), OCR gating [apps/api/src/lib/image-ocr-gate.ts](), and Office document converters.

For details, see [PDF and Document Processing](#6.5).

Sources: [apps/api/src/scraper/scrapeURL/engines/pdf/index.ts]()

---

### 6.6 Error Handling and Feature Flags
Scraping failures are managed through structured error classes inheriting from `TransportableError` [apps/api/src/lib/error.ts:63-87]() and `scrapeURL` specific errors [apps/api/src/scraper/scrapeURL/error.ts:1-185](). The engine uses `ScrapeRetryTracker` and feature flag manipulation (`AddFeatureError`, `RemoveFeatureError`) to dynamically adjust capabilities during retries.

For details, see [Error Handling and Feature Flags](#6.6).

Sources: [apps/api/src/scraper/scrapeURL/error.ts:1-185](), [apps/api/src/lib/error.ts:63-87]()

---

