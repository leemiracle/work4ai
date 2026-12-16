<!-- source: DeepWiki mcp.deepwiki.com · repo scrapy/scrapy · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/api.rst](docs/topics/api.rst)
- [docs/topics/downloader-middleware.rst](docs/topics/downloader-middleware.rst)
- [docs/topics/exceptions.rst](docs/topics/exceptions.rst)
- [docs/topics/extensions.rst](docs/topics/extensions.rst)
- [docs/topics/logging.rst](docs/topics/logging.rst)
- [docs/topics/request-response.rst](docs/topics/request-response.rst)
- [docs/topics/settings.rst](docs/topics/settings.rst)
- [docs/topics/spider-middleware.rst](docs/topics/spider-middleware.rst)
- [docs/topics/spiders.rst](docs/topics/spiders.rst)
- [scrapy/core/engine.py](scrapy/core/engine.py)
- [scrapy/core/scraper.py](scrapy/core/scraper.py)
- [scrapy/crawler.py](scrapy/crawler.py)
- [scrapy/exceptions.py](scrapy/exceptions.py)
- [scrapy/logformatter.py](scrapy/logformatter.py)
- [scrapy/settings/default_settings.py](scrapy/settings/default_settings.py)
- [scrapy/utils/log.py](scrapy/utils/log.py)
- [tests/test_crawler.py](tests/test_crawler.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_utils_log.py](tests/test_utils_log.py)
- [tests/test_zz_resources.py](tests/test_zz_resources.py)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the Scrapy framework. It serves as a technical reference for onboarding engineers to map natural language concepts to specific code entities and understand the internal data flow.

## Core System Components

### Crawler
The `Crawler` is the main object that encapsulates a single spider's execution environment. It holds the spider instance, its specific `Settings`, the `ExecutionEngine`, the `SignalManager`, and the `AddonManager`. It is responsible for the lifecycle of a single crawl operation and manages the transition between settings population and engine initialization.
*   **Implementation:** `scrapy.crawler.Crawler` [scrapy/crawler.py:112-159]()
*   **Key Method:** `crawl_async()` which initializes the engine and starts the spider [docs/topics/api.rst:111]()

### Execution Engine
The `ExecutionEngine` coordinates the flow of data between the `Scheduler`, `Downloader`, and `Spider`. It manages "slots" for active spiders and uses heartbeats to drive the request/response processing cycle.
*   **Implementation:** `scrapy.core.engine.ExecutionEngine` [scrapy/core/engine.py:101-154]()
*   **Role:** Acts as the central hub, receiving requests from the spider and scheduling them, then fetching responses from the downloader and sending them back to the spider callbacks [scrapy/core/engine.py:1-6]().

### Scraper
The `Scraper` is a subsystem of the engine responsible for processing responses once they are downloaded. It handles passing responses through the `SpiderMiddlewareManager` to the spider's callbacks and then processing the resulting items through the `ItemPipelineManager`.
*   **Implementation:** `scrapy.core.scraper.Scraper` [scrapy/core/scraper.py:106-128]()
*   **Slot Management:** Uses `scrapy.core.scraper.Slot` to track active requests and response sizes for backpressure control [scrapy/core/scraper.py:62-104]().

Sources: [scrapy/crawler.py:112-159](), [scrapy/core/engine.py:1-154](), [scrapy/core/scraper.py:62-128](), [docs/topics/api.rst:111]()

## Concurrency and Lifecycle

### Slot
A `Slot` is an internal state container used by the `ExecutionEngine` and `Scraper` to manage the concurrency of a specific spider.
*   **Engine Slot:** Tracks in-progress requests, the scheduler instance, and the heartbeat timer. It is defined as `scrapy.core.engine._Slot` [scrapy/core/engine.py:65-100]().
*   **Scraper Slot:** Tracks the memory footprint of active responses using `active_size` to determine if the engine should pause downloading (see **Backout**). It is defined as `scrapy.core.scraper.Slot` [scrapy/core/scraper.py:62-73]().

### Backout
"Backout" refers to the backpressure mechanism where the `Scraper` signals the `ExecutionEngine` to stop fetching new requests from the scheduler because the current processing queue is too full or consuming too much memory.
*   **Logic:** Triggered when `Slot.needs_backout()` returns true, which occurs when `active_size` exceeds `max_active_size` (derived from `SCRAPER_SLOT_MAX_ACTIVE_SIZE`) [scrapy/core/scraper.py:102-103]().

### Heartbeat
The heartbeat is a looping call mechanism in the `ExecutionEngine` that periodically triggers the `nextcall` to process the next request/response in the queue.
*   **Implementation:** Managed via `AsyncioLoopingCall` or `LoopingCall` within the engine's `_Slot` [scrapy/core/engine.py:77-79]().
*   **Interval:** Defined by `_SLOT_HEARTBEAT_INTERVAL` (default 5.0s) [scrapy/core/engine.py:103]().

Sources: [scrapy/core/engine.py:65-103](), [scrapy/core/scraper.py:62-103]()

## Networking and Twisted Integration

### Reactor
The Twisted `reactor` is the core event loop that handles all I/O and scheduled events. Scrapy supports multiple reactor implementations, including the default Twisted reactor and the `AsyncioSelectorReactor`.
*   **Verification:** The `Crawler` ensures the correct reactor is installed based on the `TWISTED_REACTOR` setting [scrapy/crawler.py:34-42]().

### Deferred
A `Deferred` is a Twisted object representing a result that has not yet arrived. It is the foundation of Scrapy's asynchronous architecture. Scrapy increasingly uses `asyncio` futures and coroutines, often wrapping them in Deferreds for backward compatibility.
*   **Utilities:** `deferred_from_coro` converts a coroutine to a Twisted Deferred [scrapy/utils/defer.py:30]()

### ScrapyAgent
An internal class used by the `HTTP11DownloadHandler` to manage HTTP connections. It wraps the Twisted `Agent` and provides Scrapy-specific features like request body production and response downloading.
*   **Implementation:** `scrapy.core.downloader.handlers.http11._ScrapyAgent` [scrapy/core/downloader/handlers/http11.py:326]()

### TunnelingTCP4ClientEndpoint
A custom Twisted endpoint used for establishing HTTPS connections through an HTTP CONNECT proxy.
*   **Implementation:** `scrapy.core.downloader.handlers.http11._TunnelingTCP4ClientEndpoint` [scrapy/core/downloader/handlers/http11.py:174-198]()

Sources: [scrapy/crawler.py:34-42](), [scrapy/core/downloader/handlers/http11.py:174-326](), [scrapy/utils/defer.py:30]()

## Item and Feed Export Terms

### ItemAdapter
A wrapper that provides a common interface for interacting with different types of item objects (dicts, Scrapy Items, dataclasses, pydantic models).
*   **Usage:** Used to handle data extraction and field validation regardless of the underlying item type [docs/news.rst:24]().

### FeedSlot
A container used by the `FeedExporter` to manage the state of a specific export feed, including its storage backend, exporter, and filter.
*   **Implementation:** `scrapy.extensions.feedexport.FeedSlot` [scrapy/extensions/feedexport.py:463-474]()
*   **Instrumentation:** The `InstrumentedFeedSlot` in tests tracks `start_exporting` and `finish_exporting` calls [tests/test_feedexport.py:100-112]().

### IFeedStorage
The legacy Zope interface defining the methods required for a storage backend (S3, FTP, Local FS) to be used with Feed Exports. Note that runtime interface checks for this were removed in Scrapy 2.18.0.
*   **Methods:** `open(spider)` and `store(file)` [scrapy/extensions/feedexport.py:119-127]().
*   **Modern Equivalent:** `FeedStorageProtocol` [scrapy/extensions/feedexport.py:129-142]().

### MediaPipeline
A specialized pipeline for downloading files and images associated with items. It handles request scheduling and file persistence.
*   **Implementation:** `scrapy.pipelines.media.MediaPipeline` [docs/topics/media-pipeline.rst:1]().

### SpiderInfo
A container used within `MediaPipeline` to hold spider-specific metadata for file/image storage operations.
*   **Implementation:** `scrapy.pipelines.media.MediaPipeline.SpiderInfo` [docs/topics/media-pipeline.rst:1]().

Sources: [scrapy/extensions/feedexport.py:119-474](), [docs/news.rst:24](), [docs/topics/media-pipeline.rst:1](), [tests/test_feedexport.py:100-112]()

## Internal Utilities and Jargon

### Fingerprint
A unique identifier for a `Request` used to determine if the request has already been processed. It is generated based on the URL, method, and body.
*   **Component:** `request_fingerprinter` [scrapy/crawler.py:123-126]().

### RFPDupeFilter
The default duplicate filter implementation that uses request fingerprints to avoid crawling the same URL multiple times.
*   **Context:** Referenced in scheduler logic for filtering incoming requests [scrapy/core/scheduler.py:14]().

### JOBDIR
A setting/directory used for persisting the crawl state (the request queue and dupefilter) to disk, allowing a crawl to be paused and resumed.
*   **Context:** Used by the `Scheduler` to initialize persistent queues [scrapy/core/scheduler.py:134]().
*   **Extension:** The `SpiderState` extension uses `JOBDIR` to save and load spider state [docs/topics/extensions.rst:191-201]().

### SEP
Stands for **Scrapy Enhancement Proposal**. These are documents describing major changes or new features for the framework.

### AddonManager
A component that manages Scrapy "Addons," which are packages of settings, middlewares, and extensions that can be easily plugged into a project.
*   **Implementation:** `scrapy.addons.AddonManager` [scrapy/crawler.py:16]()
*   **Initialization:** Loaded during `Crawler` setup [scrapy/crawler.py:145]().
*   **Settings:** Addons can modify settings with `"addon"` priority [docs/topics/settings.rst:148-152]().

### SignalManager
Handles the internal signal dispatching system, allowing components to communicate asynchronously.
*   **Implementation:** `scrapy.signalmanager.SignalManager` [scrapy/crawler.py:21]()
*   **Initialization:** Loaded during `Crawler` setup [scrapy/crawler.py:146]().

### DownloaderAwarePriorityQueue
A priority queue used by the scheduler that can adjust request prioritization based on downloader feedback or slot availability.
*   **Implementation:** `scrapy.pqueues.DownloaderAwarePriorityQueue` [scrapy/pqueues.py:18]()

Sources: [scrapy/crawler.py:16-146](), [scrapy/core/scheduler.py:14-134](), [scrapy/pqueues.py:18](), [docs/topics/extensions.rst:191-201](), [docs/topics/settings.rst:148-152]()

## Logging Infrastructure

### LogCounterHandler
A logging handler that counts the number of log messages at each level (INFO, WARNING, ERROR). These counts are typically exported to the Scrapy stats.
*   **Implementation:** `scrapy.utils.log.LogCounterHandler` [scrapy/utils/log.py:126]().

### TopLevelFormatter
A formatter used to filter or modify log messages before they reach the handlers, ensuring Scrapy's internal logs are formatted correctly.
*   **Implementation:** `scrapy.utils.log.TopLevelFormatter` [scrapy/utils/log.py:173]().

Sources: [scrapy/utils/log.py:126-173]()

## System Entity Mapping

### Component Interaction Diagram
This diagram shows how natural language concepts map to specific classes and how data flows between them.

Title: Engine Data Flow and Code Entities
```mermaid
graph TD
    subgraph "Execution_Space"
        ENGINE["ExecutionEngine (scrapy.core.engine.ExecutionEngine)"]
        SLOT["_Slot (scrapy.core.engine._Slot)"]
        SCRAPER["Scraper (scrapy.core.scraper.Scraper)"]
    end

    subgraph "Data_Storage_Management"
        SCHED["BaseScheduler (scrapy.core.scheduler.BaseScheduler)"]
        QUEUE["DownloaderAwarePriorityQueue (scrapy.pqueues.DownloaderAwarePriorityQueue)"]
        STATS["StatsCollector (scrapy.statscollectors.StatsCollector)"]
    end

    subgraph "Network_Space"
        DL["Downloader (scrapy.core.downloader.Downloader)"]
        AGENT["_ScrapyAgent (scrapy.core.downloader.handlers.http11._ScrapyAgent)"]
    end

    ENGINE -->|heartbeat| SLOT
    ENGINE -->|next_request| SCHED
    SCHED -->|pop| QUEUE
    ENGINE -->|fetch| DL
    DL -->|request| AGENT
    AGENT -->|response| ENGINE
    ENGINE -->|scrape| SCRAPER
    SCRAPER -->|process_item| STATS
```
Sources: [scrapy/core/engine.py:101-154](), [scrapy/core/scraper.py:106-128](), [scrapy/core/downloader/handlers/http11.py:326](), [scrapy/crawler.py:127]()

### Feed Export Component Mapping
This diagram bridges the concept of "Exporting Data" to the internal storage and serialization classes.

Title: Feed Export Architecture
```mermaid
graph LR
    subgraph "User_Space"
        ITEM["Scraped Item"]
    end

    subgraph "Feed_Export_System"
        EXPORTER_EXT["FeedExporter (scrapy.extensions.feedexport.FeedExporter)"]
        F_SLOT["FeedSlot (scrapy.extensions.feedexport.FeedSlot)"]
        STORAGE_IFACE["FeedStorageProtocol (scrapy.extensions.feedexport.FeedStorageProtocol)"]
    end

    subgraph "Implementations"
        S3_STORE["S3FeedStorage (scrapy.extensions.feedexport.S3FeedStorage)"]
        FILE_STORE["FileFeedStorage (scrapy.extensions.feedexport.FileFeedStorage)"]
        JSON_EXP["JsonItemExporter (scrapy.exporters.JsonItemExporter)"]
    end

    ITEM --> EXPORTER_EXT
    EXPORTER_EXT --> F_SLOT
    F_SLOT --> JSON_EXP
    F_SLOT --> STORAGE_IFACE
    STORAGE_IFACE -.-> S3_STORE
    STORAGE_IFACE -.-> FILE_STORE
```
Sources: [scrapy/extensions/feedexport.py:129-142](), [scrapy/extensions/feedexport.py:186-205](), [scrapy/extensions/feedexport.py:463-474]()

## Table of Domain Abbreviations

| Abbreviation | Full Term | Context | Code Pointer |
| :--- | :--- | :--- | :--- |
| **MW** | Middleware | Request/Response hooks | `SpiderMiddlewareManager` [scrapy/core/scraper.py:109]() |
| **RF** | Request Fingerprint | Request deduplication | `request_fingerprinter` [scrapy/crawler.py:123]() |
| **DH** | Download Handler | Protocol implementation | `DOWNLOAD_HANDLERS` [scrapy/settings/default_settings.py:73]() |
| **SP** | Spider | User scraping logic | `scrapy.Spider` [scrapy/crawler.py:15]()

Sources: [scrapy/crawler.py:15-123](), [scrapy/core/engine.py:101-154](), [scrapy/core/scraper.py:106-128](), [scrapy/extensions/feedexport.py:129-142](), [scrapy/settings/default_settings.py:73]()