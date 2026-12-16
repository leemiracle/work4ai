<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 7 Web Crawler System · fetched 2026-11-13 -->

# Web Crawler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/controllers/v0/crawl.ts](apps/api/src/controllers/v0/crawl.ts)
- [apps/api/src/controllers/v1/batch-scrape.ts](apps/api/src/controllers/v1/batch-scrape.ts)
- [apps/api/src/controllers/v1/crawl.ts](apps/api/src/controllers/v1/crawl.ts)
- [apps/api/src/controllers/v2/batch-scrape.ts](apps/api/src/controllers/v2/batch-scrape.ts)
- [apps/api/src/controllers/v2/crawl.ts](apps/api/src/controllers/v2/crawl.ts)
- [apps/api/src/lib/crawl-redis.ts](apps/api/src/lib/crawl-redis.ts)
- [apps/api/src/scraper/WebScraper/crawler.ts](apps/api/src/scraper/WebScraper/crawler.ts)
- [apps/api/src/scraper/WebScraper/sitemap.ts](apps/api/src/scraper/WebScraper/sitemap.ts)
- [apps/api/src/services/worker/scrape-worker.ts](apps/api/src/services/worker/scrape-worker.ts)

</details>



## Purpose and Scope

The Web Crawler System implements multi-page website traversal, discovering and scraping URLs across an entire domain or subdomain. This differs from single-page scraping (covered in [Web Scraping Engine](#6)) by recursively following links and managing distributed crawl state across multiple worker processes.

A crawl begins with an origin URL and expands through sitemap parsing [apps/api/src/scraper/WebScraper/sitemap.ts:24-47](), HTML link extraction [apps/api/src/scraper/WebScraper/crawler.ts:10-10](), index queries [apps/api/src/scraper/WebScraper/sitemap.ts:20-20](), and recursive discovery up to configurable depth limits [apps/api/src/scraper/WebScraper/crawler.ts:103-103](). 

For API endpoint documentation of crawl operations, see [Crawl Endpoints](#4.3). For job queue architecture, see [Queue and Worker System](#3.2).

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:10-10](), [apps/api/src/scraper/WebScraper/sitemap.ts:20-47](), [apps/api/src/lib/crawl-redis.ts:12-34]()

## Crawl Lifecycle Overview

A crawl progresses through four distinct phases, coordinated by the `scrape-worker` process and tracked in Redis:

### Phase Diagram: Crawl Job Flow
```mermaid
graph TB
    subgraph "Phase 1: Kickoff"
        Start["POST /v1/crawl<br/>crawlController"] --> SaveConfig["saveCrawl()<br/>apps/api/src/lib/crawl-redis.ts:45-79"]
        SaveConfig --> QueueKickoff["_addScrapeJobToBullMQ()<br/>apps/api/src/services/worker/scrape-worker.ts:46-49"]
    end
    
    subgraph "Phase 2: URL Discovery"
        QueueKickoff --> ProcessKickoff["scrape-worker.ts"]
        ProcessKickoff --> LockOrigin["lockURL()<br/>apps/api/src/lib/crawl-redis.ts:25-25"]
        ProcessKickoff --> ParseSitemaps["getLinksFromSitemap()<br/>apps/api/src/scraper/WebScraper/sitemap.ts:24-47"]
    end

    subgraph "Phase 3: Scraping"
        ParseSitemaps --> FilterSitemap["filterLinks()<br/>apps/api/src/scraper/WebScraper/crawler.ts:18-18"]
        FilterSitemap --> LockURLs["lockURLsIndividually()<br/>apps/api/src/lib/crawl-redis.ts:26-26"]
        LockURLs --> QueueScrapes["addScrapeJobs()<br/>apps/api/src/services/worker/scrape-worker.ts:47-47"]
        QueueScrapes --> ProcessScrape["startWebScraperPipeline()<br/>apps/api/src/services/worker/scrape-worker.ts:62-62"]
    end

    subgraph "Phase 4: Finalization"
        ProcessScrape --> MarkDone["addCrawlJobDone()<br/>apps/api/src/lib/crawl-redis.ts:17-17"]
    end
```

**Phase 1 - Kickoff**: The API stores crawl configuration in Redis as a `StoredCrawl` object with a 24-hour TTL [apps/api/src/lib/crawl-redis.ts:54-75]() and queues a kickoff job via `_addScrapeJobToBullMQ` [apps/api/src/services/worker/scrape-worker.ts:45-48]().

**Phase 2 - URL Discovery**: The kickoff job fetches `robots.txt`, discovers sitemaps via `getLinksFromSitemap()` [apps/api/src/scraper/WebScraper/sitemap.ts:24-47](), and queries the index cache. URLs pass through link validation filters.

**Phase 3 - Scraping**: Workers execute scrape jobs via `startWebScraperPipeline()` [apps/api/src/services/worker/scrape-worker.ts:62-62](). Each successful scrape extracts links using `extractLinks` [apps/api/src/scraper/WebScraper/crawler.ts:10-10](), which recursively enter the filtering and queueing pipeline.

**Phase 4 - Finalization**: As jobs complete, workers call `addCrawlJobDone()` [apps/api/src/lib/crawl-redis.ts:17-17](). When the total jobs set equals the done set, the system triggers finalization and webhooks.

Sources: [apps/api/src/lib/crawl-redis.ts:45-79](), [apps/api/src/services/worker/scrape-worker.ts:45-62](), [apps/api/src/scraper/WebScraper/sitemap.ts:24-47]()

## WebCrawler Class Architecture

The `WebCrawler` class encapsulates crawl configuration and provides methods for link filtering and HTML parsing [apps/api/src/scraper/WebScraper/crawler.ts:62-146](). 

### WebCrawler Component Association
```mermaid
graph LR
    subgraph "WebCrawler Class"
        Config["WebCrawler<br/>apps/api/src/scraper/WebScraper/crawler.ts:62-146"]
        CoreMethods["Core Methods<br/>filterLinks()<br/>apps/api/src/scraper/WebScraper/crawler.ts:18-18"]
    end
    
    CrawlRedis["crawl-redis.ts<br/>crawlToCrawler()<br/>apps/api/src/lib/crawl-redis.ts:18-18"] --> Config
    ScrapeWorker["scrape-worker.ts<br/>billScrapeJob()<br/>apps/api/src/services/worker/scrape-worker.ts:147-186"] --> Config
    
    CoreMethods --> RustFilter["@mendable/firecrawl-rs<br/>filterLinks()"]
```

The constructor initializes filtering rules, path restrictions, and robots.txt settings [apps/api/src/scraper/WebScraper/crawler.ts:94-146](). It is reconstructed from Redis state via `crawlToCrawler()` when jobs are processed [apps/api/src/lib/crawl-redis.ts:18-18]().

For details, see [WebCrawler Class](#7.1).

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:62-146](), [apps/api/src/lib/crawl-redis.ts:18-18]()

## URL Discovery Mechanisms

URL discovery is driven by multiple concurrent strategies including sitemap parsing, HTML link extraction, and index queries. The `getLinksFromSitemap` function handles XML, gzipped sitemaps, and sitemap indices [apps/api/src/scraper/WebScraper/sitemap.ts:24-47](). Gzipped sitemaps are decompressed using `gunzipAsync` [apps/api/src/scraper/WebScraper/sitemap.ts:63-70](), while normal sitemaps are fetched using `scrapeURL` [apps/api/src/scraper/WebScraper/sitemap.ts:102-129]().

After a page is scraped, `extractLinks` extracts new URLs [apps/api/src/scraper/WebScraper/crawler.ts:10-10](). Link extraction from Markdown is also supported via `extractLinksFromMarkdown` [apps/api/src/scraper/WebScraper/crawler.ts:26-28]().

For details, see [URL Discovery](#7.2).

Sources: [apps/api/src/scraper/WebScraper/sitemap.ts:24-129](), [apps/api/src/scraper/WebScraper/crawler.ts:10-28]()

## Link Filtering and Validation

All discovered URLs pass through filtering rules defined in the Rust core (`filterLinks` and `filterUrl`) [apps/api/src/scraper/WebScraper/crawler.ts:18-18](). The system uses `DenialReason` enums to classify why URLs were skipped, covering depth limits, exclude/include patterns, `robots.txt` disallow rules, file types, and external links [apps/api/src/scraper/WebScraper/crawler.ts:40-52]().

For details, see [Link Filtering and Validation](#7.3).

Sources: [apps/api/src/scraper/WebScraper/crawler.ts:18-52]()

## Crawl State Management

Crawl state and bookkeeping data are stored in Redis using the `StoredCrawl` type [apps/api/src/lib/crawl-redis.ts:18-43](). Redis manages job tracking sets, URL locking via `lockURLsIndividually()` to prevent duplicate scrapes [apps/api/src/lib/crawl-redis.ts:26-26](), threat protection records via `recordThreatBlocked()` [apps/api/src/lib/crawl-redis.ts:112-125](), and completion detection.

For details, see [Crawl State Management](#7.4).

Sources: [apps/api/src/lib/crawl-redis.ts:18-43](), [apps/api/src/lib/crawl-redis.ts:26-26](), [apps/api/src/lib/crawl-redis.ts:112-125]()

---

