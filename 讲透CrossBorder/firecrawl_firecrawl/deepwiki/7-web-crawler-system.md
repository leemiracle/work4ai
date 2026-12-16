<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 7 Web Crawler System · fetched 2026-11-17 -->

# Web Crawler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-api-core.yml](.github/workflows/test-api-core.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/api/native/src/html.rs](apps/api/native/src/html.rs)
- [apps/api/src/lib/crawl-redis.test.ts](apps/api/src/lib/crawl-redis.test.ts)
- [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts](apps/api/src/scraper/WebScraper/__tests__/utils.test.ts)
- [apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts](apps/api/src/scraper/WebScraper/utils/__tests__/engine-forcing.test.ts)
- [apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts](apps/api/src/scraper/scrapeURL/lib/__tests__/rewriteUrl.test.ts)
- [apps/api/vitest.core.config.ts](apps/api/vitest.core.config.ts)
- [apps/api/vitest.core.setup.ts](apps/api/vitest.core.setup.ts)

</details>



## Purpose and Scope

The Web Crawler System implements multi-page website traversal, discovering and scraping URLs across an entire domain or subdomain. This differs from single-page scraping (covered in [Web Scraping Engine](#6)) by recursively following links and managing distributed crawl state across multiple worker processes.

A crawl begins with an origin URL and expands through sitemap parsing, HTML link extraction [apps/api/native/src/html.rs:68-93](), index queries, and recursive discovery up to configurable depth limits. URL permutations and deduplication are tested in `apps/api/src/lib/crawl-redis.test.ts:1-83` [apps/api/src/lib/crawl-redis.test.ts:1-83]().

For API endpoint documentation of crawl operations, see [Crawl Endpoints](#4.3). For job queue architecture, see [Queue and Worker System](#3.2).

Sources: [apps/api/native/src/html.rs:68-93](), [apps/api/src/lib/crawl-redis.test.ts:1-83]()

## Crawl Lifecycle Overview

A crawl progresses through four distinct phases, coordinated by worker processes and tracked in Redis:

### Phase Diagram: Crawl Job Flow
```mermaid
graph TB
    subgraph "Phase 1: Kickoff"
        Start["POST /v1/crawl<br/>crawlController"] --> SaveConfig["saveCrawl()<br/>crawl-redis.ts"]
        SaveConfig --> QueueKickoff["_addScrapeJobToBullMQ()<br/>scrape-worker.ts"]
    end
    
    subgraph "Phase 2: URL Discovery"
        QueueKickoff --> ProcessKickoff["scrape-worker.ts"]
        ProcessKickoff --> LockOrigin["lockURL()<br/>crawl-redis.ts"]
        ProcessKickoff --> ParseSitemaps["getLinksFromSitemap()<br/>sitemap.ts"]
    end

    subgraph "Phase 3: Scraping"
        ParseSitemaps --> FilterSitemap["filterLinks()<br/>WebCrawler"]
        FilterSitemap --> LockURLs["lockURLsIndividually()<br/>crawl-redis.ts"]
        LockURLs --> QueueScrapes["addScrapeJobs()<br/>scrape-worker.ts"]
        QueueScrapes --> ProcessScrape["startWebScraperPipeline()<br/>scrape-worker.ts"]
    end

    subgraph "Phase 4: Finalization"
        ProcessScrape --> MarkDone["addCrawlJobDone()<br/>crawl-redis.ts"]
    end
```

**Phase 1 - Kickoff**: The API stores crawl configuration in Redis as a `StoredCrawl` object with a 24-hour TTL and queues a kickoff job via BullMQ.

**Phase 2 - URL Discovery**: The kickoff job fetches `robots.txt`, discovers sitemaps, and queries the index cache. URLs pass through link validation filters.

**Phase 3 - Scraping**: Workers execute scrape jobs via the scraping pipeline. Each successful scrape extracts links using `extract_links` [apps/api/native/src/html.rs:96-114](), which recursively enter the filtering and queueing pipeline.

**Phase 4 - Finalization**: As jobs complete, workers update crawl progress sets in Redis. When all tasks finish, the system triggers finalization and webhooks.

Sources: [apps/api/native/src/html.rs:96-114](), [apps/api/src/lib/crawl-redis.test.ts:1-83]()

## WebCrawler Class Architecture

The `WebCrawler` class encapsulates crawl configuration and provides methods for link filtering, URL validation, and anchor handling [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:1-58](). 

### WebCrawler Component Association
```mermaid
graph LR
    subgraph "WebCrawler Class Space"
        Config["WebCrawler<br/>crawler.ts"]
        CoreMethods["Core Methods<br/>filterURL()<br/>apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:16-23"]
    end
    
    CrawlRedis["crawl-redis.ts<br/>crawlToCrawler()"] --> Config
    ScrapeWorker["scrape-worker.ts<br/>billScrapeJob()"] --> Config
    
    CoreMethods --> RustFilter["@mendable/firecrawl-rs<br/>filterLinks()"]
```

The constructor initializes filtering rules, path restrictions, and robots.txt settings. It is reconstructed from Redis state via `crawlToCrawler()` when jobs are processed.

For details, see [WebCrawler Class](#7.1).

Sources: [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:1-58]()

## URL Discovery Mechanisms

URL discovery is driven by multiple concurrent strategies including sitemap parsing, HTML link extraction, and index queries. The `extract_links` implementation in Rust extracts anchor `href` attributes efficiently from parsed documents [apps/api/native/src/html.rs:68-93](). URL permutations such as trailing slashes, www/non-www variants, and default index documents are generated and tested in `apps/api/src/lib/crawl-redis.test.ts:1-83` [apps/api/src/lib/crawl-redis.test.ts:1-83]().

For details, see [URL Discovery](#7.2).

Sources: [apps/api/native/src/html.rs:68-93](), [apps/api/src/lib/crawl-redis.test.ts:1-83]()

## Link Filtering and Validation

All discovered URLs pass through filtering rules and validation checks. For instance, section links (fragment hashes like `#section`) are evaluated to determine whether they represent page anchors or single-page application routes, as tested in `apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:25-57` [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:25-57](). The system classifies skipped URLs using denial reasons covering depth limits, exclude/include patterns, `robots.txt` disallow rules, and file types.

For details, see [Link Filtering and Validation](#7.3).

Sources: [apps/api/src/scraper/WebScraper/__tests__/utils.test.ts:25-57]()

## Crawl State Management

Crawl state and bookkeeping data are stored in Redis using structured objects and sets. Redis manages job tracking sets, URL locking via `lockURLsIndividually()` to prevent duplicate scrapes, and completion detection. URL permutation generation ensures robust deduplication across different protocol and subdomain variations [apps/api/src/lib/crawl-redis.test.ts:1-83]().

For details, see [Crawl State Management](#7.4).

Sources: [apps/api/src/lib/crawl-redis.test.ts:1-83]()

---

