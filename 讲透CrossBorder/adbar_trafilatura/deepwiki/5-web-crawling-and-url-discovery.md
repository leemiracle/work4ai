<!-- source: DeepWiki mcp.deepwiki.com · repo adbar/trafilatura · page 5 Web Crawling and URL Discovery · fetched 2026-11-17 -->

# Web Crawling and URL Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/feeds_tests.py](tests/feeds_tests.py)
- [tests/sitemaps_tests.py](tests/sitemaps_tests.py)
- [tests/spider_tests.py](tests/spider_tests.py)
- [trafilatura/feeds.py](trafilatura/feeds.py)
- [trafilatura/sitemaps.py](trafilatura/sitemaps.py)
- [trafilatura/spider.py](trafilatura/spider.py)

</details>



## Overview

This page documents trafilatura’s web crawling and URL discovery capabilities, which enable efficient and scalable collection of web content for downstream text extraction. Trafilatura features multiple complementary strategies for discovering and gathering URLs: sitemap parsing, feed analysis, and focused crawling. Each method targets different common web mechanisms for disseminating URLs and can be combined to build comprehensive and targeted document corpora.

These techniques are foundational for large-scale or targeted corpus construction and content harvesting workflows, connecting seamlessly with the core extraction engine described in [Core Extraction System](#2).

Sources: [trafilatura/sitemaps.py:165-246](), [trafilatura/feeds.py:190-220](), [trafilatura/spider.py:40-100](), [trafilatura/cli_utils.py:289-351]()

---

## URL Discovery Architecture

Trafilatura’s URL discovery system is modularized into three primary mechanisms of URL acquisition, all orchestrated via a URL management component and integrated within polite web crawling constraints:

```mermaid
flowchart TD
    UserInput["User Input / CLI"] --> Discovery["URL Discovery Strategies"]
    
    subgraph Discovery["URL Discovery Strategies"]
        Sitemap["Sitemap Processing\n(`sitemaps.py`)"]
        Feed["Feed Processing\n(`feeds.py`)"]
        Crawler["Focused Crawler\n(`spider.py`)"]
    end
    
    Discovery --> URLStore["URL Store\n(`courlan.UrlStore`)"]
    URLStore --> Downloader["Download System\n(`downloads.py`)"]
    Downloader --> Extraction["Content Extraction\n(`core.py`)"]
    
    subgraph Politeness
        Robots["robots.txt Parser"]
        CrawlDelay["Crawl Delay"]
    end
    
    Sitemap --> Robots
    Crawler --> Robots
    CrawlDelay --> URLStore
```

- **Sitemap Processing** scans for XML sitemaps and sitemap indexes as recommended by websites.
- **Feed Processing** retrieves URLs from RSS, Atom, or JSON feeds that sites expose.
- **Focused Crawling** traverses site links, prioritizing navigation pages and respecting polite web crawl practices.

At the heart is the URL Store, which manages URL queues, domain grouping, and duplicate elimination.

Sources: [trafilatura/cli_utils.py:289-351](), [trafilatura/sitemaps.py:165-246](), [trafilatura/feeds.py:190-220](), [trafilatura/spider.py:40-100]()

---

## URL Discovery Methods

### Sitemap Processing

Sitemaps provide structured lists of URLs representing entire or partial site content. Trafilatura’s sitemap processor can discover, fetch, and parse sitemaps and sitemap indexes to extract URLs efficiently.

The primary entry point is the `sitemap_search()` function, which orchestrates discovery and iterative extraction:

```mermaid
flowchart TD
    Start["sitemap_search(url)"] --> Validate["Validate URL & Domain"]
    Validate --> LiveCheck["Check if Site is Live"]
    LiveCheck --> RobotsSitemaps["Discover sitemaps from robots.txt"]
    RobotsSitemaps --> InitQueue["Initialize Sitemap Queue"]
    
    subgraph SitemapLoop["Process Sitemap URLs Loop"]
        InitQueue --> FetchSitemap["Fetch Sitemap Content"]
        FetchSitemap --> ValidSitemap{"Is Content a Valid Sitemap?"}
        ValidSitemap -- Yes --> ExtractLinks["Extract URLs & Sub-Sitemaps"]
        ValidSitemap -- No --> SkipSitemap["Skip Invalid Sitemap"]
        ExtractLinks --> UpdateQueue["Add New Sitemaps to Queue"]
        UpdateQueue --> SitemapLoop
    end
    
    SitemapLoop --> FilterResults["Filter URLs (language, domain)"]
    FilterResults --> Return["Return Discovered URLs"]
```

The `SitemapObject` class encapsulates individual sitemap fetching and link processing, supporting:

- XML and gzipped XML sitemap formats
- Sitemap indexes referencing other sitemaps
- Language filtering via hreflang attributes for multilingual sites
- Plain-text lists of URLs as fallback

Sources: [trafilatura/sitemaps.py:49-177](), [trafilatura/sitemaps.py:165-246]()

### Feed Processing

RSS, Atom, and JSON feeds provide frequently updated lists of new or recent content URLs. Trafilatura identifies and extracts URLs from these feed formats via `find_feed_urls()` and related functions.

Feed discovery flow is as follows:

```mermaid
flowchart TD
    Start["find_feed_urls(url)"] --> Validate["Validate & Fetch URL"]
    Validate --> CheckFeed["Is Content a Feed?"]
    CheckFeed -- Yes --> ParseFeed["Parse Atom/RSS/JSON Feed"]
    CheckFeed -- No --> DiscoverFeedInHTML["Search for Feed URLs in HTML"]
    
    DiscoverFeedInHTML --> FoundFeeds{"Found Feed Links?"}
    FoundFeeds -- Yes --> FetchFeeds["Fetch & Process Feeds"]
    FoundFeeds -- No --> TryGNews["Try Google News Feed (Optional)"]
    
    ParseFeed --> Filter["Filter and Clean Extracted URLs"]
    FetchFeeds --> Filter
    TryGNews --> Filter
    
    Filter --> Return["Return Feed URLs"]
```

Key capabilities:

- Supports multiple feed types with thorough type and structure checks
- Extracts URLs from `<link rel="alternate" />` tags or direct feed URLs
- Cleans and normalizes URLs using courlan utilities
- Filters by language and domain similarity to target scope
- Optionally probes Google News RSS feeds for more discovery

Sources: [trafilatura/feeds.py:168-212](), [trafilatura/feeds.py:89-166]()

### Focused Crawling

Focused crawling explores site structure starting from a homepage or seed URL, selectively following internal links deemed likely to lead to relevant content. The crawler prioritizes navigation pages (e.g., archive/tag pages) to accelerate discovery breadth.

The `focused_crawler()` function implements this controlled crawling strategy:

```mermaid
flowchart TD
    Start["focused_crawler(homepage)"] --> Init["Initialize Crawl State (`CrawlParameters`)"]
    Init --> RobotsParsing["Fetch & Parse robots.txt"]
    RobotsParsing --> VisitStart["Visit Seed URL"]
    
    subgraph CrawlLoop["Main Focused Crawl Loop"]
        VisitStart --> GetNextURL["Get Next URL from Queue"]
        GetNextURL --> FetchURL["Download URL Content"]
        FetchURL --> ProcessResponse["Extract & Filter Links"]
        ProcessResponse --> PriorityQueue["Prioritize Navigation Links"]
        PriorityQueue --> ContinueCrawl{"Has Crawl Limit Been Reached?"}
        ContinueCrawl -- Yes --> GetNextURL
        ContinueCrawl -- No --> EndCrawl["Stop Crawl & Return URLs"]
    end
```

Additional features include:

- Respect for `robots.txt` rules for access politeness
- Detection and handling of meta-refresh redirects to avoid crawl traps
- Optional HTML subtree pruning via XPath for targeted link extraction
- Control over maximum URLs seen and known for crawl limits
- Language filtering on extracted page content

Sources: [trafilatura/spider.py:42-86](), [trafilatura/spider.py:125-170](), [trafilatura/spider.py:187-243]()

---

## URL Management and Processing

### URL Store and Domain-Based Queuing

Trafilatura leverages the `UrlStore` class from the courlan library to manage URL queues efficiently:

```mermaid
classDiagram
    class UrlStore {
        +urldict: Dict[str,DomainCollection]
        +add_urls(urls: List[str])
        +get_download_urls(max_time:float): List[str]
        +find_known_urls(domain: str): List[str]
        +find_unvisited_urls(domain: str): List[str]
        +get_url(domain: str): str
    }
```

- URLs are grouped and stored by domain for politeness management.
- Duplicate URLs across different discovery methods are consolidated.
- Separate retrieval of visited and unvisited URLs supports crawl state tracking.
- Domain-aware batching facilitates crawl delay enforcement.

Sources: [trafilatura/downloads.py:370-402](), [trafilatura/spider.py:35-38]()

### Download Management and Politeness

The download subsystem, described in `downloads.py`, schedules HTTP requests with features including:

- Concurrent downloading using thread pools for speed
- Support for gzip, Brotli, and zstd compression
- Redirect and SSL handling
- User-agent rotation and cookie management
- Respect for per-domain crawl delays and maximum request rates

Politeness mechanisms include:

- Parsing and adherence to `robots.txt` rules fetched via `get_rules()`
- Delayed request scheduling per domain
- Limited maximum redirects and maximum file sizes
- Filtering out URLs disallowed by `robots.txt` or identified as non-crawlable

Sources: [trafilatura/spider.py:164-170](), [trafilatura/downloads.py:420-440](), [trafilatura/spider.py:87-90]()

---

## Command-Line Interface

The CLI exposes URL discovery functionality through various options corresponding to distinct discovery modes:

| Command Option | Description                               | Associated Functionality                  |
| -------------- | --------------------------------------- | ----------------------------------------|
| `--sitemap URL`| Discover and process URLs via sitemaps  | `sitemap_search()` in `sitemaps.py`     |
| `--feed URL`   | Discover URLs from feed sources          | `find_feed_urls()` in `feeds.py`         |
| `--crawl URL`  | Perform focused crawling                  | `focused_crawler()` in `spider.py`       |
| `--explore URL`| Combine sitemap and crawl discovery      | `cli_discovery()` combining strategies   |
| `--probe URL`  | Test URL for extractable content         | Lightweight probe without download        |
| `--list`       | List discovered URLs without processing  | Output URLs only                          |
| `--archived`   | Fallback to Internet Archive snapshots   | Integration in download pipeline          |

Example commands:

```shell
trafilatura --sitemap https://example.org --list
trafilatura --feed https://blog.example.org/feed --output-dir corpus/
trafilatura --crawl https://example.org --xml --output-dir corpus/
```

Sources: [trafilatura/cli.py:69-86](), [trafilatura/cli_utils.py:289-351]()

---

## URL Processing Pipeline (High-Level)

The full URL processing pipeline integrates discovery, filtering, downloading, and extraction stages:

```mermaid
flowchart TD
    InputURLs["Input URLs / Sources"] --> DiscoveryModule["URL Discovery Methods\n(sitemap/feed/crawl)"]
    DiscoveryModule --> UrlStore["UrlStore\n(URL Management & Deduplication)"]
    
    UrlStore --> DownloadQueue["Download Queue\n(Polite, Concurrent)"]
    DownloadQueue --> FetchBatch["Download Batch URLs"]
    FetchBatch --> ContentExtraction["Content Extraction\n(main engine)"]
    ContentExtraction --> OutputResults["Write Outputs / Logs"]
    
    subgraph Filters["URL Filtering"]
        BlacklistFilter["Blacklist Filter"]
        PatternFilter["URL Pattern Filter"]
        LanguageFilter["Language Filter"]
    end
    
    DiscoveryModule --> BlacklistFilter --> PatternFilter --> LanguageFilter --> UrlStore
```

This pipeline ensures that URLs discovered by various methods undergo comprehensive filtering before efficient and polite download scheduling, leading to extraction.

Sources: [trafilatura/cli_utils.py:434-463]()

---

## Configuration and Extension

### Key Configuration Parameters

| Parameter        | Description                                       | Default                    |
|------------------|-------------------------------------------------|----------------------------|
| `SLEEP_TIME`     | Seconds to wait between requests to the same domain | 5.0                      |
| `DOWNLOAD_TIMEOUT`| HTTP request timeout in seconds                   | 30                        |
| `MAX_REDIRECTS`  | Maximum HTTP redirects followed per URL          | 5                         |
| `MAX_FILE_SIZE`  | Maximum download size in bytes                     | 20MB                      |
| `MAX_SITEMAPS_SEEN`| Max number of sitemaps to process                 | 100                       |
| `MAX_LINKS`      | Max number of links extracted from a sitemap/feed | 1000                      |
| `USER_AGENTS`    | List of user-agent strings for rotation           | Defined in settings        |
| `COOKIE`         | Cookie header for HTTP requests                    | None                      |

These parameters influence crawl speed, resource usage, and politeness and can be overridden via user config files.

Sources: [trafilatura/settings.py:42-47](), [trafilatura/downloads.py:140-160]()

### Extension Points

Trafilatura provides flexible extension options for crawling and discovery:

- Custom URL filtering via the `--url-filter` CLI option
- Blacklist integration with `-b/--blacklist` files or patterns
- HTML subtree pruning before link extraction using the `prune_xpath` parameter in crawling
- Language targeting with `--target-language` filters to focus on relevant content
- User-agent customization and cookie management configurable in the settings

Sources: [trafilatura/cli.py:80-90](), [trafilatura/spider.py:250-260]()

---

## Performance Considerations

- **Concurrency:** Multi-threaded downloading maximizes network utilization and reduces crawl time.
- **Memory Management:** Chunked processing and domain partitioning keep memory use manageable.
- **Deduplication:** URLs are deduplicated early to avoid redundant fetches.
- **Incremental Crawling:** The `UrlStore` supports tracking crawl progress for resumable operations.
- **Output Organization:** Results can be segmented into batches and folders for large-scale processing.

Careful balance between speed and politeness is maintained through rate limiting, delays, and adherence to robots.txt.

Sources: [trafilatura/cli_utils.py:418-487](), [trafilatura/downloads.py:420-440]()

---

This page provides a high-level overview of URL discovery in trafilatura. For more detailed exploration, see the specialized child pages:

- [Sitemap and Feed Processing](#5.1) — Detailed explanation of sitemap and feed handling.
- [Focused Crawling](#5.2) — In-depth documentation of the focused crawler implementation.

---

# References

- Sitemap and Feed Processing: [trafilatura/sitemaps.py:40-246](), [trafilatura/feeds.py:80-220]()
- Focused Crawling: [trafilatura/spider.py:40-128](), [trafilatura/spider.py:180-300]()
- CLI and Utilities: [trafilatura/cli_utils.py:260-400](), [trafilatura/cli.py:60-100]()

---

