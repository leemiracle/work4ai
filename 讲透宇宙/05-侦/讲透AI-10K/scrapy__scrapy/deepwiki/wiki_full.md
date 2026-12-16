# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [README.rst](README.rst)
- [docs/_static/logo.svg](docs/_static/logo.svg)
- [docs/contributing.rst](docs/contributing.rst)
- [docs/faq.rst](docs/faq.rst)
- [docs/index.rst](docs/index.rst)
- [docs/intro/install.rst](docs/intro/install.rst)
- [docs/topics/_images/scrapy_architecture_02.png](docs/topics/_images/scrapy_architecture_02.png)
- [docs/topics/addons.rst](docs/topics/addons.rst)
- [docs/topics/agents.rst](docs/topics/agents.rst)
- [docs/topics/architecture.rst](docs/topics/architecture.rst)
- [docs/topics/commands.rst](docs/topics/commands.rst)
- [docs/topics/debug.rst](docs/topics/debug.rst)
- [docs/topics/practices.rst](docs/topics/practices.rst)
- [scrapy/__init__.py](scrapy/__init__.py)
- [scrapy/addons.py](scrapy/addons.py)
- [scrapy/core/downloader/handlers/http.py](scrapy/core/downloader/handlers/http.py)
- [tests/test_addons.py](tests/test_addons.py)

</details>



Scrapy is a fast, high-level web crawling and web scraping framework used to crawl websites and extract structured data from their pages [docs/index.rst:7-10](). It provides a complete ecosystem for making HTTP requests, following links, extracting data via selectors, and persisting results through flexible pipelines [docs/topics/architecture.rst:21-71](). Built on the **Twisted** asynchronous networking framework, Scrapy efficiently handles multiple concurrent requests without blocking [docs/topics/architecture.rst:151-156](), [docs/intro/install.rst:47-53]().

**Scope**: This page introduces Scrapy's purpose, core features, and high-level architecture. 
- For detailed component interactions, layers, and the request/response lifecycle, see [Architecture Overview](#1.1).
- For the evolution of the framework from Deferreds to coroutines, deprecations, and async transitions, see [Release History and Async Transition](#1.2).

Sources: [docs/index.rst:7-10](), [docs/topics/architecture.rst:151-156](), [docs/intro/install.rst:47-53]()

## Key Features

Scrapy is designed to handle the complexities of web scraping while allowing developers to focus on data extraction logic.

*   **Asynchronous Processing**: Requests are scheduled and processed concurrently using a non-blocking execution model based on Twisted [docs/topics/architecture.rst:151-156]().
*   **Built-in Selectors**: Native support for extracting data using `XPath` and `CSS` expressions via the `parsel` library [scrapy/__init__.py:12](), [docs/intro/install.rst:49-50]().
*   **Item System**: Support for multiple data container types, including `dict`, `scrapy.Item`, `dataclass`, and `Pydantic` models [scrapy/__init__.py:11]().
*   **Feed Exports**: Exporting scraped data in formats like `JSON`, `CSV`, and `XML` to various storage backends like S3, GCS, or FTP [docs/intro/install.rst:105-132]().
*   **Extensibility**: A robust system of `Middlewares`, `Extensions`, and `Item Pipelines` for customizing request handling and data processing [docs/topics/architecture.rst:111-149]().
*   **Interactive Shell**: Support for IPython, bpython, or ptpython shells for testing selectors and debugging spiders [docs/intro/install.rst:112-125]().

Sources: [docs/topics/architecture.rst:73-165](), [docs/intro/install.rst:47-57](), [scrapy/__init__.py:9-24]()

## System Concepts to Code Entities

The following diagrams bridge natural language system concepts to their respective base classes and subsystem modules within the Scrapy codebase.

Concept to Code Mapping
```mermaid
graph TD
    subgraph Natural_Language_Space
        direction TB
        Spider["Spider"]
        Request["Request"]
        Response["Response"]
        Item["Item"]
        Selector["Selector"]
    end

    subgraph Code_Entity_Space
        direction TB
        S_Class["scrapy.spiders.Spider"]
        R_Class["scrapy.http.Request"]
        Res_Class["scrapy.http.Response"]
        I_Class["scrapy.item.Item"]
        SEL_Class["scrapy.selector.Selector"]
    end

    Spider --> S_Class
    Request --> R_Class
    Response --> Res_Class
    Item --> I_Class
    Selector --> SEL_Class
```
Sources: [scrapy/__init__.py:9-24](), [docs/topics/architecture.rst:103-109]()

Subsystem to Code Mapping
```mermaid
graph TD
    subgraph Natural_Language_Subsystems
        direction TB
        EngSys["Execution Engine"]
        DownSys["Downloader"]
        SchedSys["Scheduler"]
        PipeSys["Item Pipeline"]
    end

    subgraph Code_Entity_Space
        direction TB
        EngClass["scrapy.core.engine.ExecutionEngine"]
        DownClass["scrapy.core.downloader.Downloader"]
        SchedClass["scrapy.core.scheduler.Scheduler"]
        PipeClass["scrapy.pipelines.ItemPipeline"]
    end

    EngSys --> EngClass
    DownSys --> DownClass
    SchedSys --> SchedClass
    PipeSys --> PipeClass
```
Sources: [docs/topics/architecture.rst:76-119]()

## High-Level Architecture

Scrapy's architecture is centered around an execution engine that coordinates data flow between specialized components. Spiders define the start points and parsing logic, while the engine manages the lifecycle of each request. For deep architectural details, see [Architecture Overview](#1.1).

| Component | Role |
| :--- | :--- |
| **Engine** | Coordinates the data flow between all components and triggers events [docs/topics/architecture.rst:78-83](). |
| **Scheduler** | Receives requests from the engine and enqueues them for later feeding [docs/topics/architecture.rst:87-92](). |
| **Downloader** | Responsible for fetching web pages and feeding them to the engine [docs/topics/architecture.rst:96-100](). |
| **Spiders** | Custom classes that parse responses and extract items or new requests [docs/topics/architecture.rst:104-109](). |
| **Item Pipeline** | Responsible for processing (cleansing, validation, persistence) extracted items [docs/topics/architecture.rst:113-119](). |

Sources: [docs/topics/architecture.rst:73-120]()

### Request/Response Lifecycle

The crawl starts with the Engine getting initial Requests from the Spider. These flow through the Scheduler and Downloader before returning as Responses to the Spider's callbacks.

Execution Engine Data Flow
```mermaid
sequenceDiagram
    participant Spider as "scrapy.spiders.Spider"
    participant Engine as "ExecutionEngine"
    participant Scheduler as "Scheduler"
    participant Downloader as "Downloader"
    participant Pipeline as "ItemPipeline"

    Spider->>Engine: "1. Yield initial Requests"
    Engine->>Scheduler: "2. Schedule Requests"
    Scheduler->>Engine: "3. Return next Request"
    Engine->>Downloader: "4. Send Request (via DownloaderMiddlewares)"
    Downloader->>Engine: "5. Return Response (via DownloaderMiddlewares)"
    Engine->>Spider: "6. Send Response (via SpiderMiddlewares)"
    Spider->>Engine: "7. Yield Items and new Requests"
    Engine->>Pipeline: "8. Send Items to Pipelines"
    Engine->>Scheduler: "9. Re-schedule new Requests"
```
Sources: [docs/topics/architecture.rst:21-71]()

## Release History and Asynchronous Evolution

Scrapy has evolved from relying strictly on Twisted `Deferred` chains toward supporting modern Python `async`/`await` coroutine syntax. For details on deprecations, migration paths, and asynchronous transition milestones, see [Release History and Async Transition](#1.2).

Sources: [docs/topics/practices.rst:20-34]()

## Installation and Requirements

Scrapy requires **Python 3.10+** [docs/intro/install.rst:12](). It depends on several core libraries for its functionality:
*   **Twisted**: Asynchronous networking framework [docs/intro/install.rst:52]().
*   **lxml/parsel**: Efficient XML/HTML parsing and data extraction [docs/intro/install.rst:49-50]().
*   **cryptography/pyOpenSSL**: Network-level security and TLS management [docs/intro/install.rst:53]().
*   **w3lib**: Helper for dealing with URLs and encodings [docs/intro/install.rst:51]().

Optional features like S3 support, Google Cloud Storage, or specific shells (IPython/bpython/ptpython) require extra dependencies installed via optional extras [docs/intro/install.rst:97-137]().

Sources: [docs/intro/install.rst:1-141](), [scrapy/__init__.py:28-29]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/_images/scrapy_architecture_02.png](docs/topics/_images/scrapy_architecture_02.png)
- [docs/topics/addons.rst](docs/topics/addons.rst)
- [docs/topics/architecture.rst](docs/topics/architecture.rst)
- [docs/topics/components.rst](docs/topics/components.rst)
- [scrapy/addons.py](scrapy/addons.py)
- [scrapy/core/engine.py](scrapy/core/engine.py)
- [scrapy/core/scraper.py](scrapy/core/scraper.py)
- [scrapy/logformatter.py](scrapy/logformatter.py)
- [tests/test_addons.py](tests/test_addons.py)
- [tests/test_engine.py](tests/test_engine.py)

</details>



## Purpose and Scope

This document provides a detailed technical overview of Scrapy's internal architecture, describing how major components interact to orchestrate web crawling and scraping operations. It covers the core execution flow from spider instantiation through request scheduling, network downloading, response parsing, item extraction, and persistence.

Sources: [docs/topics/architecture.rst:7-10](), [scrapy/core/engine.py:1-6]()

## High-Level Architecture

Scrapy's architecture is organized into distinct layers, each with specific responsibilities. The system follows a pipeline pattern where requests flow through multiple processing stages, and components communicate through well-defined interfaces and asynchronous primitives.

The following diagram bridges natural language architectural concepts to exact codebase entities and modules:

**Scrapy Layered Architecture and Code Entities**

```mermaid
graph TB
    subgraph UILayer["User Interface Layer"]
        CLI["scrapy.cmdline"]
        Shell["scrapy.shell"]
    end
    
    subgraph OrchLayer["Orchestration Layer"]
        CrawlerProcess["scrapy.crawler.CrawlerProcess"]
        Crawler["scrapy.crawler.Crawler"]
        SignalManager["scrapy.signalmanager.SignalManager"]
        Settings["scrapy.settings.Settings"]
    end
    
    subgraph EngineLayer["Core Engine"]
        Engine["scrapy.core.engine.ExecutionEngine"]
        Scheduler["scrapy.core.scheduler.BaseScheduler"]
        Downloader["scrapy.core.downloader.Downloader"]
        Scraper["scrapy.core.scraper.Scraper"]
    end
    
    subgraph SpiderLayer["Spider Layer"]
        Spider["scrapy.spiders.Spider"]
        SpiderMW["scrapy.core.spidermw.SpiderMiddlewareManager"]
    end
    
    subgraph DownloadLayer["Download Layer"]
        DownloaderMW["scrapy.core.downloader.middleware.DownloaderMiddlewareManager"]
        Handlers["scrapy.core.downloader.handlers"]
    end
    
    subgraph StorageLayer["Storage and Export Layer"]
        ItemPipeline["scrapy.pipelines.ItemPipelineManager"]
        FeedExporter["scrapy.extensions.feedexport.FeedExporter"]
    end
    
    CLI --> CrawlerProcess
    CrawlerProcess --> Crawler
    Crawler --> Engine
    Crawler --> SignalManager
    Crawler --> Settings
    
    Engine --> Scheduler
    Engine --> Downloader
    Engine --> Scraper
    Engine --> Spider
    
    Spider <--> SpiderMW
    SpiderMW --> ItemPipeline
    
    Downloader <--> DownloaderMW
    DownloaderMW --> Handlers
    
    ItemPipeline --> FeedExporter
```

Sources: [scrapy/crawler.py:61-91](), [scrapy/core/engine.py:102-153](), [docs/topics/architecture.rst:19-72]()

**Key Components and Their Roles:**

| Component | Class | Primary Responsibility | File Location |
|-----------|-------|------------------------|---------------|
| **Crawler** | `Crawler` | Spider context management, component initialization | [scrapy/crawler.py:61-91]() |
| **ExecutionEngine** | `ExecutionEngine` | Orchestrates request/response flow between components | [scrapy/core/engine.py:102-153]() |
| **Scheduler** | `BaseScheduler` | Request queue management interface | [scrapy/core/scheduler.py:23-23]() |
| **Downloader** | `Downloader` | Connection pooling, concurrency control per domain | [scrapy/core/downloader/__init__.py:83-109]() |
| **Scraper** | `Scraper` | Spider callback execution, item pipeline coordination | [scrapy/core/scraper.py:106-128]() |

Sources: [scrapy/crawler.py:61-91](), [scrapy/core/engine.py:102-153](), [scrapy/core/scheduler.py:23-23](), [scrapy/core/scraper.py:106-128]()

## Crawler Management Layer

### Crawler

The `Crawler` class is the core context object for a single spider execution. It coordinates initialization and lifecycle management:

- Manages settings configuration [scrapy/crawler.py:75]()
- Dispatches events via `SignalManager` [scrapy/crawler.py:80]()
- Coordinates extensions and addons [scrapy/crawler.py:79]()
- Instantiates the `ExecutionEngine` [scrapy/crawler.py:91]()

The `Crawler` initializes core subsystems in a strict dependency sequence: loading addon settings, setting up the stats collector, initializing the log formatter, building the request fingerprinter, and installing the Twisted reactor if requested before freezing settings [scrapy/crawler.py:98-151]().

Sources: [scrapy/crawler.py:61-157]()

### CrawlerRunner and CrawlerProcess

- **CrawlerRunner**: Manages multiple `Crawler` instances without controlling the reactor loop [scrapy/crawler.py:367-479]().
- **CrawlerProcess**: Extends `CrawlerRunner`, adding reactor lifecycle management (`start()`, `stop()`) [scrapy/crawler.py:482-640]().
- **AsyncCrawlerProcess**: Provides asynchronous integration for running Scrapy inside an existing `asyncio` event loop [scrapy/crawler.py:643-688]().

Sources: [scrapy/crawler.py:367-688]()

## Execution Engine

The `ExecutionEngine` is the central orchestrator that coordinates all request and response processing between the scheduler, downloader, scraper, and spider [scrapy/core/engine.py:102-153]().

### Engine Components and Code Mapping

The following diagram details the internal state structure of the execution engine, mapping conceptual execution slots to their concrete code implementation classes (`_Slot`, `CallLaterOnce`, `AsyncioLoopingCall`).

**ExecutionEngine and _Slot Code Mapping**

```mermaid
graph TB
    Engine["scrapy.core.engine.ExecutionEngine"]
    Slot["scrapy.core.engine._Slot"]
    
    Engine -->|"self._slot"| Slot
    Engine -->|"self.downloader"| Downloader["scrapy.core.downloader.Downloader"]
    Engine -->|"self.scraper"| Scraper["scrapy.core.scraper.Scraper"]
    Engine -->|"self.scheduler_cls"| SchedulerCls["scrapy.core.scheduler.BaseScheduler"]
    
    Slot -->|"scheduler"| Scheduler["BaseScheduler instance"]
    Slot -->|"inprogress"| InProgress["set[Request]"]
    Slot -->|"closing"| Closing["Deferred[None]"]
    Slot -->|"nextcall"| NextCall["scrapy.utils.reactor.CallLaterOnce"]
    Slot -->|"heartbeat"| Heartbeat["scrapy.utils.asyncio.AsyncioLoopingCall"]
```

Sources: [scrapy/core/engine.py:65-101](), [scrapy/core/engine.py:102-153]()

**ExecutionEngine Key Methods:**

| Method | Signature | Purpose | Location |
|--------|-----------|---------|----------|
| `start_async()` | `async def start_async()` | Start engine, send `engine_started` signal | [scrapy/core/engine.py:186-208]() |
| `stop_async()` | `async def stop_async()` | Stop engine gracefully, send `engine_stopped` | [scrapy/core/engine.py:210-236]() |
| `open_spider_async()` | `async def open_spider_async()` | Create slot, open scheduler/scraper/stats | [scrapy/core/engine.py:527-555]() |
| `close_spider_async()` | `async def close_spider_async(reason)` | Close slot, downloader, scraper, scheduler | [scrapy/core/engine.py:592-676]() |
| `crawl()` | `def crawl(request)` | Inject request into pipeline via `_schedule_request()` | [scrapy/core/engine.py:430-435]() |
| `needs_backout()` | `def needs_backout()` | Check if engine should pause request processing | [scrapy/core/engine.py:338-351]() |

Sources: [scrapy/core/engine.py:186-236](), [scrapy/core/engine.py:338-351](), [scrapy/core/engine.py:430-435](), [scrapy/core/engine.py:527-555](), [scrapy/core/engine.py:592-676]()

### Request Processing Cycle

The engine continuously processes scheduled requests using asynchronous callbacks managed by `CallLaterOnce` [scrapy/core/engine.py:78-79]().

**Engine Request Loop Sequence**

```mermaid
sequenceDiagram
    participant Engine as ExecutionEngine
    participant Slot as _Slot
    participant Scheduler as BaseScheduler
    participant Downloader
    participant Scraper
    
    Engine->>Slot: nextcall.schedule()
    Note over Slot: CallLaterOnce triggers<br/>_start_scheduled_requests()
    
    Slot->>Engine: _start_scheduled_requests()
    Engine->>Engine: needs_backout()?
    
    alt Backout not needed
        Engine->>Scheduler: next_request()
        Scheduler->>Engine: Request | None
        alt Request available
            Engine->>Slot: add_request(request)
            Engine->>Downloader: _download(request)
            Downloader-->>Engine: Response | Request
            Engine->>Scraper: enqueue_scrape(result, request)
            Scraper-->>Engine: Complete
            Engine->>Slot: remove_request(request)
            Engine->>Slot: nextcall.schedule()
        else No requests
            Engine->>Engine: signals.scheduler_empty
        end
    else Backout needed
        Note over Engine: Pause: downloader or scraper full
    end
```

Sources: [scrapy/core/engine.py:78-79](), [scrapy/core/engine.py:338-351]()

**Backpressure Mechanism:**

Flow control is maintained via `needs_backout()` [scrapy/core/engine.py:338-351]():

```python
def needs_backout(self) -> bool:
    return (
        not self.running
        or not self._slot
        or bool(self._slot.closing)
        or self.downloader.needs_backout()
        or self.scraper.slot.needs_backout()
    )
```

Backout conditions include downloader concurrency limits (`CONCURRENT_REQUESTS`) [scrapy/core/downloader/__init__.py:127-129]() and scraper active response size thresholds (`SCRAPER_SLOT_MAX_ACTIVE_SIZE`) [scrapy/core/scraper.py:102-103]().

Sources: [scrapy/core/engine.py:338-351](), [scrapy/core/downloader/__init__.py:127-129](), [scrapy/core/scraper.py:102-103]()

## Scheduler

The `Scheduler` manages request queues, applying priority ordering, duplicate filtering via `RFPDupeFilter`, and optional disk persistence [scrapy/core/scheduler.py:23-23]().

Sources: [scrapy/core/scheduler.py:23-23](), [scrapy/crawler.py:108-111]()

## Scraper

The `Scraper` component executes spider callbacks against downloaded responses and channels scraped items through the `ItemPipelineManager` [scrapy/core/scraper.py:106-128]().

- Manages per-spider state via its `Slot` object [scrapy/core/scraper.py:62-103]()
- Queues responses and manages active memory consumption [scrapy/core/scraper.py:67-100]()
- Interfaces with spider middleware (`SpiderMiddlewareManager`) and item pipelines (`ItemPipelineManager`) [scrapy/core/scraper.py:109-115]()

Sources: [scrapy/core/scraper.py:62-128]()

## Request/Response Lifecycle

**Request-Response Lifecycle Sequence**

```mermaid
sequenceDiagram
    participant Spider as scrapy.spiders.Spider
    participant Engine as ExecutionEngine
    participant Scheduler as BaseScheduler
    participant Downloader
    participant Scraper as Scraper
    
    Spider->>Engine: yield initial Requests
    Engine->>Scheduler: enqueue_request(request)
    Engine->>Scheduler: next_request()
    Scheduler-->>Engine: Request
    Engine->>Downloader: _download(request)
    Downloader-->>Engine: Response
    Engine->>Scraper: enqueue_scrape(response, request)
    Scraper->>Spider: parse(response)
    Spider-->>Scraper: yield Item / Request
    Scraper->>Engine: Item Pipeline processing
```

Sources: [scrapy/core/engine.py:327-515](), [scrapy/core/scraper.py:444-488](), [docs/topics/architecture.rst:19-72]()

## Asynchronous Infrastructure

Scrapy's concurrency model relies on Twisted's event-driven reactor while offering native `async/await` support for engine, scraper, and pipeline operations.

**Key Concurrency Utilities (`scrapy.utils.defer`)**:

| Function | Purpose | Location |
|----------|---------|----------|
| `deferred_from_coro(coro)` | Convert coroutine to Twisted Deferred | [scrapy/utils/defer.py:39]() |
| `maybe_deferred_to_future(d)` | Convert Twisted Deferred to `asyncio.Future` | [scrapy/utils/defer.py:41]() |
| `ensure_awaitable(x)` | Normalize any sync/async return value | [scrapy/utils/defer.py:40]() |

Sources: [scrapy/utils/defer.py:37-42](), [scrapy/core/engine.py:32-42]()

---

# Page: Release History and Async Transition

# Release History and Async Transition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [SECURITY.md](SECURITY.md)
- [docs/news.rst](docs/news.rst)
- [docs/news/0.x.rst](docs/news/0.x.rst)
- [docs/news/1.x.rst](docs/news/1.x.rst)
- [docs/news/2.x.rst](docs/news/2.x.rst)
- [docs/versioning.rst](docs/versioning.rst)
- [pyproject.toml](pyproject.toml)
- [scrapy/VERSION](scrapy/VERSION)
- [tests/test_crawler_subprocess.py](tests/test_crawler_subprocess.py)
- [tests/test_engine_loop.py](tests/test_engine_loop.py)

</details>



## Purpose and Scope

This page documents Scrapy's release history with emphasis on the framework's transition from Twisted `Deferred`-based APIs to native Python `async`/`await` patterns. It covers major version milestones, deprecations, and the evolution of asynchronous utilities that bridge the Twisted and `asyncio` ecosystems.

Sources: [docs/topics/asyncio.rst:1-15](), [docs/topics/coroutines.rst:1-60]()

## Version Support and Requirements

### Current Version

The current version of Scrapy is **2.19.0** [scrapy/VERSION:1](). This release includes highlights such as the new `RemoteControl` extension, an experimental `aiohttp`-based download handler, SQLite-backed scheduler queues, and enhancements to asyncio integration [docs/news.rst:8-105]().

Sources: [scrapy/VERSION:1](), [docs/news.rst:8-105]()

### Supported Python Versions

Scrapy maintains support for modern Python 3 environments. As of the 2.19.0 series, the framework targets the following versions:

| Python Version | Status | Notes |
|----------------|--------|-------|
| 3.10 - 3.15 | ✅ Supported | Primary target versions including Python 3.10 through 3.15 [pyproject.toml:44-49]() |
| < 3.10 | ❌ Unsupported | Minimum requirement is Python 3.10 [pyproject.toml:59-59]() |

Sources: [pyproject.toml:44-59](), [docs/news.rst:23-24]()

### Core Dependency Evolution

Scrapy integrates tightly with Twisted while expanding its native `asyncio` support. 

**Core Dependencies:**
*   **Twisted**: Pinned to version >= 21.7.0 [pyproject.toml:10-10]().
*   **aiohttp**: Native asyncio HTTP support (>= 3.13.3) [pyproject.toml:11-11]().
*   **charset-normalizer**: Required for encoding detection (>= 3.4.0) [pyproject.toml:12-12]().
*   **lxml**: Required for parsing (>= 4.6.4) [pyproject.toml:18-18]().
*   **itemadapter**: Used for uniform item handling (>= 0.1.0) [pyproject.toml:16-16]().
*   **parsel**: Core selector engine (>= 1.5.0) [pyproject.toml:20-20]().
*   **cryptography**: Minimum version 41.0.5 [pyproject.toml:13-13]().

**Async Execution and Reactor Architecture**

Title: Async Execution and Reactor Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ScrapyEngine["ScrapyEngine"]
    end
    subgraph "CodeEntitySpace"
        TwistedReactor["twisted.internet.reactor"]
        AsyncioSelectorReactor["twisted.internet.asyncioreactor.AsyncioSelectorReactor"]
        AbstractEventLoop["asyncio.AbstractEventLoop"]
    end
    ScrapyEngine --> TwistedReactor
    TwistedReactor --> AsyncioSelectorReactor
    AsyncioSelectorReactor --> AbstractEventLoop
```

Sources: [pyproject.toml:9-35](), [docs/topics/asyncio.rst:24-28]()

## The Async/Await Transition

### Background and Implementation
Scrapy's architecture was originally built on Twisted's `Deferred` abstraction. To align with modern Python, Scrapy introduced native `asyncio` support. New projects have `asyncio` enabled by default via `AsyncioSelectorReactor` [docs/topics/asyncio.rst:7-27]().

Sources: [docs/topics/asyncio.rst:7-27]()

### Configuring the Asyncio Reactor
The `TWISTED_REACTOR` setting controls the underlying engine. The default is `'twisted.internet.asyncioreactor.AsyncioSelectorReactor'` [docs/topics/asyncio.rst:24-27](). If using runner classes manually, the reactor must be installed using `install_reactor` [docs/topics/asyncio.rst:31-38]() before other Twisted imports to avoid conflict errors [docs/topics/asyncio.rst:41-52]().

Sources: [docs/topics/asyncio.rst:24-78]()

### Reactorless Mode (Experimental)
As of version 2.15.0, Scrapy introduced an experimental mode to run without a Twisted reactor by setting `TWISTED_REACTOR_ENABLED = False` [docs/topics/asyncio.rst:147-159](). In this mode, Scrapy uses the asyncio event loop directly. When running without a reactor, the default download handler for http and https becomes `AiohttpDownloadHandler` [docs/news.rst:39-48]().

Sources: [docs/topics/asyncio.rst:147-159](), [docs/news.rst:39-48]()

### Asynchronous Component Support
The following callables support `async def` syntax:
*   `Spider.start` (must be an asynchronous generator) [docs/topics/coroutines.rst:19-22]().
*   `Request` callbacks [docs/topics/coroutines.rst:24-26]().
*   `process_item` in Item Pipelines [docs/topics/coroutines.rst:28-29]().
*   `DownloaderMiddleware` methods (`process_request`, `process_response`, `process_exception`) [docs/topics/coroutines.rst:31-37]().
*   `SpiderMiddleware` methods (`process_spider_output`, `process_start`) [docs/topics/coroutines.rst:39-49]().
*   Signal handlers that support deferreds [docs/topics/coroutines.rst:51-51]().
*   Download handler methods [docs/topics/coroutines.rst:53-55]().

Sources: [docs/topics/coroutines.rst:13-56]()

## Major Version Milestones

### Scrapy 2.19.0 (Current)
*   **RemoteControl Extension**: Added `RemoteControl` extension allowing inspection and control of a running crawl over HTTP [docs/news.rst:13-15]().
*   **aiohttp Download Handler**: Introduced an experimental `aiohttp`-based download handler (`AiohttpDownloadHandler`) which is the default when running without a reactor [docs/news.rst:17-18]().
*   **SQLite Scheduler Queues**: Added SQLite-backed persistent scheduler queues (`PickleFifoSQLiteQueue`, `PickleLifoSQLiteQueue`, `MarshalFifoSQLiteQueue`, `MarshalLifoSQLiteQueue`) [docs/news.rst:98-104]().
*   **Python Support**: Added support for Python 3.15 [docs/news.rst:23-24]().

Sources: [docs/news.rst:8-122]()

## Deprecation and Migration Infrastructure

Scrapy maintains structured deprecation paths for deprecated methods, settings, and classes:
*   **RANDOMIZE_DOWNLOAD_DELAY**: Deprecated in favor of `DOWNLOAD_DELAY_JITTER` and the `jitter` key in `DOWNLOAD_SLOTS` [docs/news.rst:58-66]().
*   **install_root_handler**: Parameter of logging configuration and process classes is deprecated in favor of the `LOG_INSTALL_ROOT_HANDLER` setting [docs/news.rst:68-73]().
*   **RFPDupeFilter**: The `fingerprints` attribute and overriding `request_fingerprint` directly are deprecated; use the `REQUEST_FINGERPRINTER_CLASS` setting instead [docs/news.rst:75-79]().
*   **Contract Hooks**: Overriding `add_pre_hook()` or `add_post_hook()` on `Contract` is deprecated; define `pre_process()` or `post_process()` instead [docs/news.rst:81-84]().

Sources: [docs/news.rst:55-84]()

## Async Integration Data Flow

The transition allows for bridging Twisted `Deferred` objects and `asyncio` coroutines using utility helpers.

**Async Bridge Mapping**

Title: Async Bridge Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TwistedSpace["TwistedDeferredSystem"]
        AsyncioSpace["AsyncioCoroutineSystem"]
    end
    subgraph "CodeEntitySpace"
        DeferredObj["twisted.internet.defer.Deferred"]
        CoroutineFn["async def coroutine"]
        deferred_to_future["scrapy.utils.defer.deferred_to_future"]
        deferred_from_coro["scrapy.utils.defer.deferred_from_coro"]
    end
    TwistedSpace --> DeferredObj
    AsyncioSpace --> CoroutineFn
    DeferredObj --> deferred_to_future --> CoroutineFn
    CoroutineFn --> deferred_from_coro --> DeferredObj
```

**Implementation Details:**
*   **Bridge Utilities**: `deferred_to_future` wraps a `Deferred` into an `asyncio.Future` [docs/topics/asyncio.rst:86-89](). `deferred_from_coro` performs the inverse wrapping [docs/topics/asyncio.rst:106-106]().
*   **Availability Check**: `is_asyncio_available` checks for the active event loop or asyncio reactor configuration [docs/topics/asyncio.rst:139-140]().

Sources: [docs/topics/asyncio.rst:81-140](), [docs/topics/coroutines.rst:124-134]()

## Version Support Policy

Scrapy follows a strict security and versioning policy:
1.  **Security Support**: Only the latest minor version release branch receives security updates [SECURITY.md:5-8]().
2.  **Versioning Scheme**: Follows a major.minor.patch format (`A.B.C`). Versioning is tracked in `scrapy/VERSION` [scrapy/VERSION:1]().
3.  **API Stability**: Single-underscore prefixed methods and attributes are private and unstable [docs/versioning.rst:37-43]().

Sources: [scrapy/VERSION:1](), [SECURITY.md:5-8](), [docs/versioning.rst:37-43]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [README.rst](README.rst)
- [docs/_static/logo.svg](docs/_static/logo.svg)
- [docs/contributing.rst](docs/contributing.rst)
- [docs/faq.rst](docs/faq.rst)
- [docs/intro/install.rst](docs/intro/install.rst)
- [scrapy/__init__.py](scrapy/__init__.py)
- [scrapy/core/downloader/handlers/http.py](scrapy/core/downloader/handlers/http.py)

</details>



This page covers the requirements, installation methods, and initial configuration needed to use Scrapy. For detailed information about dependency version ranges, core libraries, and extras, see [Requirements and Dependencies](#2.1). For guidance on setting up a Scrapy project directory layout and configuration files, see [Project Structure](#2.2).

## Supported Python Versions

Scrapy requires **Python 3.10 or higher** [docs/intro/install.rst:12-13](), [README.rst:35-35](), [pyproject.toml:58-58](). It supports both the **CPython** implementation (default) and the **PyPy** implementation [docs/intro/install.rst:12-13](), [pyproject.toml:49-50](). As of recent versions, Scrapy is tested up to Python 3.15 [pyproject.toml:43-48]().

### Python Runtime and Implementation Support
```mermaid
graph LR
    Interpreter["PythonInterpreter"] --> CPython["CPython310Plus"]
    Interpreter --> PyPy["PyPy3"]
    
    CPython --> Supported["SupportedStatus"]
    PyPy --> Supported
```
Sources: [docs/intro/install.rst:9-13](), [README.rst:34-36](), [pyproject.toml:35-58]()

## Installation Methods

### Installation via pip

The standard way to install Scrapy and its dependencies from PyPI is via `pip` [docs/intro/install.rst:28-31](), [README.rst:42-46]():

```bash
pip install Scrapy
```

**Important**: It is strongly recommended to install Scrapy in a dedicated **virtual environment** (`venv`) to avoid conflicting with system packages [docs/intro/install.rst:33-34](), [docs/intro/install.rst:73-84]().

### Installation via conda

For users of **Anaconda** or **Miniconda**, you can install the package from the `conda-forge` channel, which provides up-to-date packages for Linux, Windows, and macOS [docs/intro/install.rst:20-22](), [README.rst:26-29]():

```bash
conda install -c conda-forge scrapy
```

This method is specifically recommended for **Windows users** as it avoids common compilation issues with binary dependencies [docs/intro/install.rst:153-156]().

### Installation Flow and Package Managers
```mermaid
flowchart TD
    Start["InstallScrapy"]
    HasConda{"UsingConda?"}
    Platform{"PlatformTarget?"}
    
    Start --> HasConda
    HasConda -->|Yes| CondaInstall["CondaInstallCommand"]
    HasConda -->|No| Platform
    
    Platform -->|Windows| WindowsWarning["VisualCppBuildToolsRequired"]
    Platform -->|LinuxMac| PipInstall["PipInstallCommand"]
    WindowsWarning --> PipInstall
    
    CondaInstall --> Done["InstallationComplete"]
    PipInstall --> Done
```
Sources: [docs/intro/install.rst:17-41](), [README.rst:42-48](), [docs/intro/install.rst:153-161]()

## Core Dependencies

Scrapy is an application framework that relies on several key libraries to handle networking, parsing, and security [docs/intro/install.rst:47-54](), [pyproject.toml:9-34](). For complete dependency details, see [Requirements and Dependencies](#2.1).

| Dependency | Purpose | Role in Scrapy |
|------------|---------|----------------|
| `Twisted` | Asynchronous Networking | Underlying engine for handling concurrent requests [docs/intro/install.rst:52-52](), [pyproject.toml:10-10](). |
| `lxml` | XML/HTML Parsing | Efficient underlying parsing engine [docs/intro/install.rst:49-49](), [pyproject.toml:17-17](). |
| `parsel` | Data Extraction | High-level XPath/CSS selector interface built on top of lxml [docs/intro/install.rst:50-50](), [pyproject.toml:19-19](). |
| `w3lib` | Web Helpers | Multi-purpose helper for URLs and page encodings [docs/intro/install.rst:51-51](), [pyproject.toml:26-26](). |
| `cryptography` | Security | Network-level security and SSL/TLS needs [docs/intro/install.rst:53-53](), [pyproject.toml:12-12](). |

### Core Framework Components and Libraries
```mermaid
graph TB
    Spider["scrapy.spiders.Spider"] --> Reactor["twisted.internet.reactor"]
    
    subgraph NetworkingLayer
        Twisted["twisted.internet"]
        PyOpenSSL["OpenSSL.SSL"]
        Cryptography["cryptography.hazmat"]
    end
    
    subgraph ParsingExtraction
        Lxml["lxml.etree"]
        Parsel["parsel.Selector"]
        W3Lib["w3lib.url"]
    end
    
    Spider --> Parsel
    Parsel --> Lxml
    Twisted --> PyOpenSSL
    PyOpenSSL --> Cryptography
```
Sources: [docs/intro/install.rst:47-54](), [docs/faq.rst:38-55](), [pyproject.toml:9-34]()

## Optional Extras

Scrapy provides optional feature sets that can be installed using the `[extra]` syntax [docs/intro/install.rst:97-103](), [pyproject.toml:69-82](). These include:

*   **`httpx`**: Enables `HttpxDownloadHandler` for HTTP/2 and SOCKS proxy support [docs/intro/install.rst:120-121](), [docs/faq.rst:92-93](), [pyproject.toml:72-72]().
*   **`s3`**: Adds support for Amazon S3 storage for feed exports and media pipelines [docs/intro/install.rst:130-134](), [pyproject.toml:77-77]().
*   **`images`**: Installs `Pillow` for the `ImagesPipeline` [docs/intro/install.rst:122-123](), [pyproject.toml:73-73]().
*   **`uvloop`**: Event loop for enhanced performance on non-Windows platforms [docs/intro/install.rst:137-138](), [pyproject.toml:79-81]().
*   **`ipython` / `bpython`**: Enhanced interactive shells [docs/intro/install.rst:112-126](), [pyproject.toml:70-75]().

Sources: [docs/intro/install.rst:105-141](), [pyproject.toml:69-82]()

## Platform-Specific Considerations

### Windows
If using `pip`, you must install **Microsoft Visual C++ Build Tools** with the **C++ build tools** workload and the **Windows SDK** to compile dependencies like `Twisted` and `lxml` [docs/intro/install.rst:163-181]().

### Ubuntu/Linux
To install Scrapy on Ubuntu (14.04 or above), several system-level dependencies are required for building `lxml` and `cryptography` [docs/intro/install.rst:197-200]():
```bash
sudo apt-get install python3 python3-dev python3-pip libxml2-dev libxslt1-dev zlib1g-dev libffi-dev libssl-dev
```

Sources: [docs/intro/install.rst:143-206]()

## Package Structure and Entry Points

The `scrapy` package exports core components at the top level for convenience. These are defined in `scrapy/__init__.py` [scrapy/__init__.py:9-14](). The version is dynamically loaded from the package metadata [scrapy/__init__.py:28-29](). The command-line entry point is mapped to `scrapy.cmdline:execute` [pyproject.toml:83-84]().

### Package Entry Points and Top-Level Exports
```mermaid
graph TB
    Package["scrapy"]
    
    subgraph CodeEntities
        Request["scrapy.http.Request"]
        FormRequest["scrapy.http.FormRequest"]
        Spider["scrapy.spiders.Spider"]
        Item["scrapy.item.Item"]
        Field["scrapy.item.Field"]
        Selector["scrapy.selector.Selector"]
    end
    
    subgraph MetadataAndCLI
        Version["scrapy.VERSION"]
        CLI["scrapy.cmdline:execute"]
    end
    
    Package --> Request
    Package --> FormRequest
    Package --> Spider
    Package --> Item
    Package --> Field
    Package --> Selector
    Package --> Version
    CLI --> Package
```
Sources: [scrapy/__init__.py:9-30](), [pyproject.toml:83-84]()

## Next Steps

1.  **Project Initialization**: Use the `scrapy startproject <name>` command to create the standard directory layout. For details on project structure, templates, and key files, see [Project Structure](#2.2).
2.  **Creating Spiders**: Define classes that subclass `scrapy.Spider` [scrapy/__init__.py:13-13](). 
3.  **Requirements and Dependencies**: For a full list of core and optional libraries, see [Requirements and Dependencies](#2.1).

Sources: [docs/intro/install.rst:47-54](), [scrapy/__init__.py:9-24]()

---

# Page: Requirements and Dependencies

# Requirements and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [README.rst](README.rst)
- [SECURITY.md](SECURITY.md)
- [docs/_static/logo.svg](docs/_static/logo.svg)
- [docs/contributing.rst](docs/contributing.rst)
- [docs/faq.rst](docs/faq.rst)
- [docs/intro/install.rst](docs/intro/install.rst)
- [docs/news.rst](docs/news.rst)
- [pyproject.toml](pyproject.toml)
- [scrapy/VERSION](scrapy/VERSION)
- [scrapy/__init__.py](scrapy/__init__.py)
- [scrapy/core/downloader/handlers/http.py](scrapy/core/downloader/handlers/http.py)
- [scrapy/responsetypes.py](scrapy/responsetypes.py)
- [tests/test_crawler_subprocess.py](tests/test_crawler_subprocess.py)
- [tests/test_dependencies.py](tests/test_dependencies.py)
- [tests/test_engine_loop.py](tests/test_engine_loop.py)
- [tests/test_responsetypes.py](tests/test_responsetypes.py)

</details>



## Purpose and Scope

This page documents the Python version requirements, core dependencies, optional dependencies, and platform-specific considerations for installing and running Scrapy. It details the specific versions required for the framework's operation and the dependencies used to ensure compatibility across different environments.

Sources: [pyproject.toml:5-84](), [docs/news.rst:20-35]()

---

## Python Version Requirements

Scrapy requires **Python 3.10 or higher**. It supports both the CPython implementation (default) and the PyPy implementation (see :ref:`python:implementations`). The project metadata explicitly targets Python versions up to 3.15.

Sources: [pyproject.toml:43-51](), [pyproject.toml:59](), [docs/news.rst:23-25](), [scrapy/VERSION:1]()

### CPython Support

| Python Version | Support Status |
|----------------|----------------|
| 3.10 | ✓ Supported |
| 3.11 | ✓ Supported |
| 3.12 | ✓ Supported |
| 3.13 | ✓ Supported |
| 3.14 | ✓ Supported |
| 3.15 | ✓ Supported |
| < 3.10 | ✗ Not Supported |

Sources: [pyproject.toml:43-49](), [pyproject.toml:59]()

### PyPy Support

PyPy3 is supported for versions compatible with Python 3.10+. The framework selects the appropriate dispatcher based on the Python implementation:

- **CPython**: Requires `PyDispatcher>=2.0.5`. [pyproject.toml:30]()
- **PyPy**: Requires `PyPyDispatcher>=2.1.0`. [pyproject.toml:31]()

Sources: [pyproject.toml:30-31](), [pyproject.toml:50-51]()

---

## Core Dependencies (Required)

The following packages are required for Scrapy to function. These are defined as mandatory dependencies in the project metadata.

### Async Networking Framework

Scrapy is built on the Twisted asynchronous networking engine, alongside `aiohttp` for async HTTP operations. The relationship between Scrapy's entry point and its networking stack is illustrated below:

**Networking Stack Implementation Map**
```mermaid
graph TB
    subgraph "Code_Entity_Space"
        cmd["scrapy.cmdline:execute"]
        reactor["twisted.internet.reactor"]
        handler["scrapy.core.downloader.handlers._aiohttp.AiohttpDownloadHandler"]
        context["scrapy.core.downloader.contextfactory.ScrapyClientContextFactory"]
    end

    subgraph "Natural_Language_Networking"
        Twisted["Twisted >= 21.7.0"]
        Aiohttp["aiohttp >= 3.13.3"]
        Crypto["cryptography >= 41.0.5"]
        PyOpenSSL["pyOpenSSL >= 24.3.0"]
        ServiceIdentity["service_identity >= 24.2.0"]
    end
    
    cmd -->|"Initializes"| reactor
    reactor -.->|"Provided by"| Twisted
    handler -->|"Uses"| Aiohttp
    context -->|"Interfaces with"| PyOpenSSL
    Twisted --> Crypto
    Twisted --> PyOpenSSL
    PyOpenSSL --> ServiceIdentity
```
Sources: [pyproject.toml:10-28](), [docs/news.rst:28-48]()

**Twisted** (`Twisted>=21.7.0`)
- The core engine that provides the event loop (reactor). [pyproject.toml:10]()

**aiohttp** (`aiohttp>=3.13.3`)
- Provides asynchronous HTTP support and powers the default download handler when running without a Twisted reactor. [pyproject.toml:11](), [docs/news.rst:17-19]()

**cryptography** (`cryptography>=41.0.5`) & **pyOpenSSL** (`pyOpenSSL>=24.3.0`)
- These libraries handle TLS/SSL protocols and cryptographic operations. [pyproject.toml:13](), [pyproject.toml:23]()

**service_identity** (`service_identity>=24.2.0`)
- Ensures TLS certificates are valid for the connected host. [pyproject.toml:25]()

Sources: [pyproject.toml:10-28](), [docs/news.rst:17-48]()

### Data Extraction and Parsing

Scrapy uses a layered approach for data extraction, wrapping the `parsel` library which in turn utilizes `lxml` and `cssselect`.

**Data Extraction Logic Flow**
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        sel["scrapy.selector.Selector"]
    end

    subgraph "External_Libraries"
        P["parsel.Selector >= 1.5.0"]
        L["lxml >= 4.6.4"]
        C["cssselect >= 0.9.1"]
    end

    sel -->|"Inherits/Wraps"| P
    P -->|"Uses"| L
    P -->|"Uses"| C
```
Sources: [pyproject.toml:14-28]()

**lxml** (`lxml>=4.6.4`)
- An efficient XML and HTML parser. It is the primary engine behind Scrapy's selectors. [pyproject.toml:18]()

**parsel** (`parsel>=1.5.0`)
- A library for extracting data from XML/HTML using XPath and CSS selectors. Scrapy's `Selector` is built on this. [pyproject.toml:20]()

**w3lib** (`w3lib>=2.1.1`)
- A library of web-related functions, used for URL canonicalization and encoding detection. [pyproject.toml:27]()

Sources: [pyproject.toml:14-28]()

### Core Utilities

- **charset-normalizer** (`charset-normalizer>=3.4.0`): Used for robust character encoding detection. [pyproject.toml:12](), [docs/news.rst:30]()
- **platformdirs** (`platformdirs>=2.0.0`): Determines appropriate platform-specific directories for logs, cache, and settings. [pyproject.toml:21](), [docs/news.rst:32]()
- **itemadapter** (`itemadapter>=0.1.0`): Provides a common interface for different data containers. [pyproject.toml:16]()
- **itemloaders** (`itemloaders>=1.0.1`): Used to populate items with extracted data. [pyproject.toml:17]()
- **queuelib** (`queuelib>=1.6.1`): Implements persistent disk-based and memory-based collections. [pyproject.toml:24]()
- **protego** (`protego>=0.1.15`): A compliant robots.txt parser. [pyproject.toml:22]()
- **zope.interface** (`zope.interface>=5.1.0`): Used for defining component interfaces. [pyproject.toml:28]()
- **defusedxml** (`defusedxml>=0.7.1`): Protection against XML vulnerabilities. [pyproject.toml:15]()
- **tldextract**: Used to separate gTLD/ccTLD from registered domains. [pyproject.toml:26]()

Sources: [pyproject.toml:11-28](), [docs/news.rst:26-34]()

---

## Compression Support

Support for Brotli and Zstandard compression is included in the default `Accept-Encoding` header.

- **brotli** / **brotlicffi** (`>=1.2.0`): Required for decoding Brotli-compressed responses. [pyproject.toml:33-34]()
- **backports.zstd** (`>=1.3.0`): Required for Zstandard support on Python versions earlier than 3.14. [pyproject.toml:32]()

Sources: [pyproject.toml:32-34]()

---

## Optional and Experimental Dependencies

Additional features can be enabled by installing optional packages via extras.

### Color Logging
- **colorlog**: Required for the `color` extra to colorize terminal output by log level. [pyproject.toml:72](), [docs/news.rst:114-117]()

### Httpx Support
Scrapy includes an optional download handler based on `httpx`.
- **httpx**: Required for `scrapy.core.downloader.handlers._httpx.HttpxDownloadHandler`. [pyproject.toml:74]()

### Performance and Concurrency
- **uvloop**: A fast replacement for the asyncio event loop (non-Windows/non-PyPy). [pyproject.toml:81-83]()
- **twisted-http2**: Enables HTTP/2 support in the Twisted-based download handler. [pyproject.toml:80]()

### Media and Cloud Storage
- **images (Pillow)**: Required for the `FilesPipeline` and `ImagesPipeline`. [pyproject.toml:75]()
- **s3 (boto3)**: Required for Amazon S3 storage backends in `FeedExporter`. [pyproject.toml:79]()
- **gcs (google-cloud-storage)**: Required for Google Cloud Storage backends. [pyproject.toml:73]()

### Interactive Shells
- **ipython**: Enhanced interactive shell (version 8.15.0 or higher). [pyproject.toml:76]()
- **bpython**: Alternative interactive shell with auto-completion. [pyproject.toml:71]()
- **ptpython**: Advanced Python REPL. [pyproject.toml:77]()

Sources: [pyproject.toml:70-84](), [docs/news.rst:114-117]()

---

Sources: [pyproject.toml:1-84](), [docs/news.rst:1-125](), [scrapy/VERSION:1]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extras/scrapy_bash_completion](extras/scrapy_bash_completion)
- [scrapy/templates/project/module/items.py.tmpl](scrapy/templates/project/module/items.py.tmpl)
- [scrapy/templates/project/module/middlewares.py.tmpl](scrapy/templates/project/module/middlewares.py.tmpl)
- [scrapy/templates/project/module/pipelines.py.tmpl](scrapy/templates/project/module/pipelines.py.tmpl)
- [scrapy/templates/project/module/settings.py.tmpl](scrapy/templates/project/module/settings.py.tmpl)
- [scrapy/templates/project/scrapy.cfg](scrapy/templates/project/scrapy.cfg)
- [scrapy/utils/conf.py](scrapy/utils/conf.py)
- [scrapy/utils/project.py](scrapy/utils/project.py)
- [tests/test_utils_conf.py](tests/test_utils_conf.py)
- [tests/test_utils_project.py](tests/test_utils_project.py)

</details>



This page explains the directory layout and file organization of a Scrapy project, detailing the roles of core configuration files, project templates, and supporting utility modules that drive environment setup, project discovery, and path management.

## Purpose and Scope

A Scrapy project provides a standardized directory structure containing configuration files, item definitions, middleware implementations, item pipelines, and spider modules. Scrapy relies on utilities in `scrapy/utils/project.py` and `scrapy/utils/conf.py` to identify project boundaries, load configuration hierarchies via `get_project_settings()` [scrapy/utils/project.py:112-141](), and resolve runtime data paths.

Sources: [scrapy/utils/project.py:112-141](), [scrapy/utils/conf.py:73-126]()

## Standard Project Layout

When a project is created using `scrapy startproject`, Scrapy generates a predictable tree layout from built-in project templates.

**Diagram: Project Directory Layout and Code Entities**
```mermaid
graph TB
    ProjectRootDirectory["ProjectRootDirectory"]
    cfg["scrapy.cfg<br/>(scrapy/templates/project/scrapy.cfg)"]
    module["project_name/<br/>(Python Module)"]
    init1["__init__.py"]
    items["items.py<br/>(scrapy/templates/project/module/items.py.tmpl)"]
    middlewares["middlewares.py<br/>(scrapy/templates/project/module/middlewares.py.tmpl)"]
    pipelines["pipelines.py<br/>(scrapy/templates/project/module/pipelines.py.tmpl)"]
    settings["settings.py<br/>(scrapy/templates/project/module/settings.py.tmpl)"]
    spiders["spiders/<br/>(Spider Directory)"]
    init2["__init__.py"]
    
    ProjectRootDirectory --> cfg
    ProjectRootDirectory --> module
    module --> init1
    module --> items
    module --> middlewares
    module --> pipelines
    module --> settings
    module --> spiders
    spiders --> init2
```
Sources: [scrapy/templates/project/scrapy.cfg:1-11](), [scrapy/templates/project/module/settings.py.tmpl:1-87](), [scrapy/templates/project/module/items.py.tmpl:1-13](), [scrapy/templates/project/module/middlewares.py.tmpl:1-100](), [scrapy/templates/project/module/pipelines.py.tmpl:1-13]()

## Project Root and Configuration

### scrapy.cfg and Configuration Loading
The `scrapy.cfg` file resides at the project root directory and defines deployment targets and settings module mappings. 

The configuration loading mechanism is implemented in `scrapy/utils/conf.py`:
*   **`closest_scrapy_cfg()`**: Recursively searches the current directory and its parents for a `scrapy.cfg` file [scrapy/utils/conf.py:73-86]().
*   **`get_config()`**: Reads configuration files from system paths (`/etc/scrapy.cfg`), Windows paths (`c:\scrapy\scrapy.cfg`), XDG configuration directories, user-level locations (`~/.scrapy.cfg`), and project roots using a `ConfigParser` [scrapy/utils/conf.py:106-111]().
*   **`init_env()`**: Initializes the runtime environment by setting the `SCRAPY_SETTINGS_MODULE` environment variable and appending the project directory to `sys.path` [scrapy/utils/conf.py:89-104]().

Sources: [scrapy/utils/conf.py:73-126]()

## Python Module Directory and Key Files

The inner Python package holds the core runtime modules defined by project templates:

### settings.py
Configures global crawling parameters, bot identifiers, middleware stacks, and pipeline execution order [scrapy/templates/project/module/settings.py.tmpl:1-87](). Key attributes include:
*   `BOT_NAME`: [scrapy/templates/project/module/settings.py.tmpl:10]()
*   `SPIDER_MODULES` and `NEWSPIDER_MODULE`: [scrapy/templates/project/module/settings.py.tmpl:12-13]()
*   `ADDONS`: [scrapy/templates/project/module/settings.py.tmpl:15]()
*   `CONCURRENT_REQUESTS_PER_DOMAIN` and `DOWNLOAD_DELAY`: [scrapy/templates/project/module/settings.py.tmpl:26-27]()
*   `ITEM_PIPELINES`: [scrapy/templates/project/module/settings.py.tmpl:61-63]()

### items.py
Defines data structures for scraped items using Python `dataclasses` or other supported adapters [scrapy/templates/project/module/items.py.tmpl:6-13]().

### pipelines.py
Implements item post-processing logic via classes such as `${ProjectName}Pipeline` exposing `process_item()` [scrapy/templates/project/module/pipelines.py.tmpl:11-13]().

### middlewares.py
Defines custom spider and downloader middlewares via `${ProjectName}SpiderMiddleware` and `${ProjectName}DownloaderMiddleware` [scrapy/templates/project/module/middlewares.py.tmpl:12-100](). These classes hook into crawler signals via `from_crawler()` [scrapy/templates/project/module/middlewares.py.tmpl:18-22]().

Sources: [scrapy/templates/project/module/settings.py.tmpl:1-87](), [scrapy/templates/project/module/items.py.tmpl:1-13](), [scrapy/templates/project/module/pipelines.py.tmpl:1-13](), [scrapy/templates/project/module/middlewares.py.tmpl:1-100]()

## Project Component Mapping

The following table associates system architectural concepts with their specific code entities and module locations:

| System Concept | Code Entity / Function | Module / File Path |
| :--- | :--- | :--- |
| **Project Settings Loader** | `get_project_settings()` | `scrapy/utils/project.py:112-141` |
| **Environment Setup** | `init_env()` / `get_config()` | `scrapy/utils/conf.py:89-111` |
| **Project Discovery** | `find_projects()` | `scrapy/utils/project.py:20-60` |
| **Item Definition** | `${ProjectName}Item` | `items.py` [scrapy/templates/project/module/items.py.tmpl:10]() |
| **Spider Middleware** | `${ProjectName}SpiderMiddleware` | `middlewares.py` [scrapy/templates/project/module/middlewares.py.tmpl:12]() |
| **Downloader Middleware**| `${ProjectName}DownloaderMiddleware`| `middlewares.py` [scrapy/templates/project/module/middlewares.py.tmpl:56]() |
| **Item Pipeline** | `${ProjectName}Pipeline` | `pipelines.py` [scrapy/templates/project/module/pipelines.py.tmpl:11]() |

Sources: [scrapy/utils/project.py:20-60](), [scrapy/utils/project.py:112-141](), [scrapy/utils/conf.py:89-111](), [scrapy/templates/project/module/items.py.tmpl:1-13](), [scrapy/templates/project/module/middlewares.py.tmpl:1-100](), [scrapy/templates/project/module/pipelines.py.tmpl:1-13]()

## Component Interaction and Data Flow

**Diagram: Project Code Entity Interaction Space**
```mermaid
graph LR
    CFG["closest_scrapy_cfg<br/>(scrapy/utils/conf.py)"] --> ENV["init_env<br/>(scrapy/utils/conf.py)"]
    ENV --> SET["get_project_settings<br/>(scrapy/utils/project.py)"]
    SET --> ENG["Execution Engine"]
    
    ENG --> DMW["${ProjectName}DownloaderMiddleware<br/>(middlewares.py)"]
    DMW --> SMW["${ProjectName}SpiderMiddleware<br/>(middlewares.py)"]
    SMW --> SP["Spider"]
    SP --> IT["${ProjectName}Item<br/>(items.py)"]
    IT --> PL["${ProjectName}Pipeline<br/>(pipelines.py)"]
```
Sources: [scrapy/utils/conf.py:73-104](), [scrapy/utils/project.py:112-141](), [scrapy/templates/project/module/middlewares.py.tmpl:12-100](), [scrapy/templates/project/module/items.py.tmpl:10](), [scrapy/templates/project/module/pipelines.py.tmpl:11]()

## Internal Data Directory

Scrapy maintains a local data directory (defaulting to `.scrapy/` inside the project root) for storing runtime state such as request caches and queue persistency.

*   **`project_data_dir()`**: Resolves the project data directory relative to `scrapy.cfg`, creating it if absent, or honoring custom definitions under the `datadir` section [scrapy/utils/project.py:77-93]().
*   **`data_path()`**: Resolves paths relative to the project data directory or preserves absolute paths [scrapy/utils/project.py:96-110]().
*   **`find_projects()`**: Recursively discovers Scrapy project root directories across a directory tree while ignoring virtual environments and hidden directories [scrapy/utils/project.py:20-60]().

Sources: [scrapy/utils/project.py:20-110]()

---

# Page: Getting Started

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

# Page: Tutorial

# Tutorial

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



This tutorial guides new users through creating their first Scrapy spider, extracting data from web pages using selectors, following links recursively, and exporting results [docs/intro/tutorial.rst:13-20](). It covers the fundamental workflow of initializing a project structure, implementing spider classes, querying page content, and serializing extracted data.

## Overview

Scrapy is an application framework for crawling websites and extracting structured data [docs/intro/overview.rst:7-9](). The tutorial demonstrates core concepts by building a spider that scrapes quotes from [quotes.toscrape.com](https://quotes.toscrape.com/), a website listing quotes from famous authors [docs/intro/tutorial.rst:10-11](). By completing this tutorial, you will understand how to:

- Initialize a Scrapy project structure using the `scrapy startproject` command [docs/intro/tutorial.rst:54-54]().
- Define spiders by subclassing `scrapy.Spider` [docs/intro/tutorial.rst:99-99]().
- Generate initial requests via the `start()` asynchronous generator method [docs/intro/tutorial.rst:124-128]() or `start_urls` attribute [docs/intro/overview.rst:32-34]().
- Extract data using CSS and XPath selectors [docs/intro/overview.rst:107-109]().
- Follow pagination links to crawl multiple pages recursively [docs/intro/overview.rst:43-45]().
- Export scraped data using Feed Exports [docs/intro/overview.rst:91-95]().

### Tutorial Execution Architecture

```mermaid
graph TB
    Cmd["scrapy crawl quotes"] --> Spider["QuotesSpider"]
    Spider --> Start["QuotesSpider.start()"]
    Start --> Engine["ExecutionEngine"]
    Engine --> Downloader["Downloader"]
    Downloader --> Parse["QuotesSpider.parse()"]
    Parse --> Items["Item Dictionaries"]
    Items --> Exporter["FeedExporter"]
    Parse --> Requests["New Requests"]
    Requests --> Engine
```

Sources: [docs/intro/tutorial.rst:1-128](), [docs/intro/overview.rst:1-95]()

## Creating a New Project

Before writing scraping logic, you must set up a new Scrapy project using the command-line utility [docs/intro/tutorial.rst:51-54](). Running `scrapy startproject tutorial` generates a directory structure containing project configuration and Python modules [docs/intro/tutorial.rst:56-74]().

| File/Directory | Purpose |
|------|---------|
| `scrapy.cfg` | Deploy configuration file [docs/intro/tutorial.rst:59-59]() |
| `tutorial/items.py` | Project items definition file [docs/intro/tutorial.rst:64-64]() |
| `tutorial/middlewares.py` | Project custom downloader and spider middlewares [docs/intro/tutorial.rst:66-66]() |
| `tutorial/pipelines.py` | Project item processing pipelines [docs/intro/tutorial.rst:68-68]() |
| `tutorial/settings.py` | Project configuration settings [docs/intro/tutorial.rst:70-70]() |
| `tutorial/spiders/` | Directory where spider module files are stored [docs/intro/tutorial.rst:72-72]() |

Before executing crawls, open `tutorial/settings.py` and configure the `USER_AGENT` setting to identify your crawler [docs/intro/tutorial.rst:75-78]().

Sources: [docs/intro/tutorial.rst:48-79]()

## Writing Your First Spider

Spiders are Python classes defined by users that Scrapy utilizes to navigate websites and parse downloaded data [docs/intro/tutorial.rst:84-87](). They must subclass `scrapy.Spider` and implement request generation and callback routines [docs/intro/tutorial.rst:85-87]().

```python
class QuotesSpider(scrapy.Spider):
    name = "quotes"

    async def start(self):
        urls = [
            "https://quotes.toscrape.com/page/1/",
            "https://quotes.toscrape.com/page/2/",
        ]
        for url in urls:
            yield scrapy.Request(url=url, callback=self.parse)

    def parse(self, response):
        page = response.url.split("/")[-2]
        filename = f"quotes-{page}.html"
        Path(filename).write_bytes(response.body)
        self.log(f"Saved file {filename}")
```

### Spider Component Bridge

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        SpiderIdentifier["Spider Identifier"]
        AsyncStartGenerator["Async Start Generator"]
        ResponseCallback["Response Callback"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        SpiderName["QuotesSpider.name"]
        SpiderStart["QuotesSpider.start"]
        SpiderParse["QuotesSpider.parse"]
    end
    
    SpiderIdentifier -.-> SpiderName
    AsyncStartGenerator -.-> SpiderStart
    ResponseCallback -.-> SpiderParse
```

Sources: [docs/intro/tutorial.rst:100-116]()

### Spider Attributes and Methods

- **`name`**: Identifies the spider; must be unique within the project [docs/intro/tutorial.rst:120-122]().
- **`start()`**: An asynchronous generator that yields initial `scrapy.Request` instances [docs/intro/tutorial.rst:124-128](). Alternatively, setting the `start_urls` attribute allows the base spider class to automatically generate initial requests [docs/intro/overview.rst:32-34](), [docs/intro/overview.rst:67-70]().
- **`parse()`**: The default callback method invoked for downloaded responses [docs/intro/tutorial.rst:129-132](). It receives an instance of `TextResponse`, extracts structured data dictionaries, and yields subsequent requests [docs/intro/tutorial.rst:133-137]().

Execute the spider from the top-level project directory using `scrapy crawl quotes` [docs/intro/tutorial.rst:141-143]().

Sources: [docs/intro/tutorial.rst:81-167](), [docs/intro/overview.rst:30-73](), [docs/topics/spiders.rst:35-53]()

## Extracting Data with Selectors

Scrapy provides a selector mechanism built on top of the `parsel` library, allowing queries against HTML and XML documents using XPath or CSS expressions [docs/topics/selectors.rst:20-30](). Selectors are wrapped to integrate directly with Scrapy `Response` objects [docs/topics/selectors.rst:29-31]().

### Using Selectors in the Scrapy Shell

The interactive Scrapy shell lets you test data extraction expressions without executing a full crawl run [docs/topics/shell.rst:7-15]():

```bash
scrapy shell "https://quotes.toscrape.com/page/1/"
```

Response objects expose helper methods `.css()` and `.xpath()` for querying content [docs/topics/selectors.rst:61-69]().

### Selector System Bridge

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CSSQuery["CSS Selector Query"]
        XPathQuery["XPath Selector Query"]
        ResultList["Extraction Result List"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        RespCSS["response.css"]
        RespXPath["response.xpath"]
        SelectorList["SelectorList"]
    end
    
    CSSQuery -.-> RespCSS
    XPathQuery -.-> RespXPath
    ResultList -.-> SelectorList
```

Sources: [docs/topics/selectors.rst:61-71]()

### Extraction Methods

- **`.get()`**: Returns a single matching element as a string, or `None` if no match is found [docs/topics/selectors.rst:161-163]().
- **`.getall()`**: Returns a `SelectorList` containing all matched elements as strings [docs/topics/selectors.rst:163-163]().

Sources: [docs/topics/selectors.rst:20-164](), [docs/topics/shell.rst:7-15]()

## Following Links

To crawl recursively across pagination boundaries, spiders extract URL strings from the current page and yield new `Request` objects [docs/intro/overview.rst:43-45]().

```python
def parse(self, response):
    for quote in response.css("div.quote"):
        yield {
            "author": quote.xpath("span/small/text()").get(),
            "text": quote.css("span.text::text").get(),
        }

    next_page = response.css('li.next a::attr("href")').get()
    if next_page is not None:
        yield response.follow(next_page, self.parse)
```

The `response.follow` method resolves relative links automatically against the current response URL [docs/intro/overview.rst:43-45]().

Sources: [docs/intro/overview.rst:27-46](), [docs/intro/tutorial.rst:18-18]()

## Exporting Results and Using Items

Scrapy supports Feed Exports to serialize scraped items into formats like JSON, JSON Lines (JSONL), CSV, and XML via command-line options [docs/intro/overview.rst:50-58](), [docs/intro/overview.rst:116-118]().

```bash
scrapy runspider quotes_spider.py -o quotes.jsonl
```

For structured data containers, Scrapy supports dictionaries, `scrapy.Item` classes, dataclasses, `attr.s` objects, and Pydantic models through the `itemadapter` library [docs/topics/items.rst:21-28](). Item Loaders can be utilized to populate these items incrementally using input and output processors [docs/topics/loaders.rst:10-17](), [docs/topics/loaders.rst:90-128]().

Sources: [docs/intro/overview.rst:48-96](), [docs/topics/items.rst:21-28](), [docs/topics/loaders.rst:10-128]()

---

# Page: Basic Usage Patterns

# Basic Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [docs/topics/agents.rst](docs/topics/agents.rst)
- [docs/topics/commands.rst](docs/topics/commands.rst)
- [docs/topics/debug.rst](docs/topics/debug.rst)
- [docs/topics/developer-tools.rst](docs/topics/developer-tools.rst)
- [docs/topics/dynamic-content.rst](docs/topics/dynamic-content.rst)
- [docs/topics/practices.rst](docs/topics/practices.rst)
- [scrapy/commands/fetch.py](scrapy/commands/fetch.py)
- [scrapy/commands/shell.py](scrapy/commands/shell.py)
- [scrapy/shell.py](scrapy/shell.py)
- [tests/test_command_shell.py](tests/test_command_shell.py)

</details>



This page covers common usage patterns for Scrapy, including running spiders from the command line, performing interactive debugging and data extraction with the Scrapy shell, and executing crawls programmatically from custom Python scripts using `AsyncCrawlerProcess`, `CrawlerProcess`, and runners.

---

## Running Spiders from the Command Line

Scrapy is controlled through the `scrapy` command-line tool. It provides several sub-commands to execute spiders, fetch URLs, and manage projects. The base execution logic for all commands is handled by subclasses of `ScrapyCommand`.

### The crawl Command
The most common way to run a production spider is using the `scrapy crawl` command followed by the spider's registered name. This command must be run from inside a Scrapy project root directory where `scrapy.cfg` is located [docs/topics/commands.rst:67-81]().

```bash
scrapy crawl quotes
```

The `crawl` command initializes the project settings, locates the spider via the spider loader, instantiates a `CrawlerProcess`, and starts the execution engine.

Title: Command Execution and Crawler Process Flow
```mermaid
graph TB
    CLI["CLI: scrapy crawl myspider"]
    CMD_EXEC["scrapy.cmdline.execute()"]
    CrawlCmd["Command.run()<br/>[scrapy/commands/crawl.py:21-34]"]
    CrawlerProcess["CrawlerProcess.crawl()<br/>[scrapy/commands/crawl.py:31]"]
    Start["CrawlerProcess.start()<br/>[scrapy/commands/crawl.py:32]"]
    
    CLI --> CMD_EXEC
    CMD_EXEC --> CrawlCmd
    CrawlCmd --> CrawlerProcess
    CrawlerProcess --> Start
```
Sources: [docs/topics/commands.rst:67-187]()

### The runspider Command
If you want to test or execute a single spider file without creating an entire Scrapy project structure, use `scrapy runspider` [docs/topics/commands.rst:135]().

```bash
scrapy runspider quotes_spider.py -o quotes.jsonl
```
Sources: [docs/topics/commands.rst:135]()

### The fetch Command
The `fetch` command downloads a URL using the Scrapy downloader (`scrapy.commands.fetch.Command`) and prints its content or headers directly to stdout [scrapy/commands/fetch.py:27-65](). It is useful for inspecting how Scrapy encounters a target webpage.

```bash
scrapy fetch --headers https://example.com
```
Sources: [docs/commands/fetch.py:22-68](), [docs/topics/commands.rst:134]()

---

## Interactive Development with Scrapy Shell

The Scrapy shell (`scrapy.shell.Shell`) is an interactive Python console used for testing data extraction code (such as XPath or CSS selectors) and inspecting HTTP responses without running a full spider [scrapy/shell.py:1-5]().

### Launching the Shell
You can invoke the shell via the command-line tool with a target URL or local file [scrapy/commands/shell.py:67-95]().

```bash
scrapy shell 'https://quotes.toscrape.com'
```
Sources: [scrapy/shell.py:1-5](), [scrapy/commands/shell.py:67-95]()

### Shell Architecture and Lifecycle
The shell can run the Twisted reactor in a secondary thread via `Command._start_crawler_thread()` to ensure the interactive console remains responsive while network requests are processed synchronously or asynchronously [scrapy/commands/shell.py:120-128](). The `Shell` class manages environment binding and initialization [scrapy/shell.py:83-116]().

Title: Scrapy Shell Initialization and Reactor Threading
```mermaid
graph TB
    ShellCmd["Command.run()<br/>[scrapy/commands/shell.py:67]"]
    CreateCrawler["_create_crawler()<br/>[scrapy/commands/shell.py:86]"]
    ThreadStart["_start_crawler_thread()<br/>[scrapy/commands/shell.py:120]"]
    ShellInit["Shell.__init__()<br/>[scrapy/shell.py:86]"]
    ShellStart["Shell.start()<br/>[scrapy/shell.py:132]"]
    Populate["Shell.populate_vars()<br/>[scrapy/shell.py:150]"]

    ShellCmd --> CreateCrawler
    CreateCrawler --> ThreadStart
    ThreadStart --> ShellInit
    ShellInit --> ShellStart
    ShellStart --> Populate
```

**Available Pre-bound Objects in the Shell**

| Object | Code Entity | Description |
|--------|-------------|-------------|
| `crawler` | `scrapy.crawler.Crawler` | The active `Crawler` instance [scrapy/shell.py:100]() |
| `spider` | `scrapy.spiders.Spider` | The `Spider` handling the request context [scrapy/shell.py:105]() |
| `request` | `scrapy.http.Request` | The most recent `Request` object [scrapy/shell.py:145]() |
| `response` | `scrapy.http.Response` | The most recent `Response` object [scrapy/shell.py:146]() |
| `settings` | `scrapy.settings.Settings` | The project `Settings` registry [scrapy/shell.py:100]() |

Sources: [scrapy/shell.py:83-173](), [scrapy/commands/shell.py:67-128]()

---

## Running Scrapy from a Script

Instead of invoking spiders via the command-line interface, Scrapy can be embedded directly within custom Python scripts using `AsyncCrawlerProcess`, `CrawlerProcess`, `AsyncCrawlerRunner`, or `CrawlerRunner` [docs/topics/practices.rst:25-33]().

### Crawler Process vs Runner Classes
*   `AsyncCrawlerProcess`: Starts a Twisted reactor or asyncio event loop automatically, configures logging, registers signal handlers, and returns coroutines from async methods [docs/topics/practices.rst:27-31]().
*   `CrawlerProcess`: Similar to `AsyncCrawlerProcess`, but returns `twisted.internet.defer.Deferred` objects instead of coroutines [docs/topics/practices.rst:31-33]().
*   `AsyncCrawlerRunner` / `CrawlerRunner`: Lightweight wrappers designed for running multiple spiders when your application already manages its own Twisted or asyncio event loop [docs/topics/practices.rst:85-101]().

```python
from scrapy.crawler import AsyncCrawlerProcess
from scrapy.utils.project import get_project_settings

process = AsyncCrawlerProcess(get_project_settings())
process.crawl("myspider")
process.start()  # Blocks execution until crawling completes
```

Title: Spider Execution Data Flow
```mermaid
graph LR
    Spider["Spider.start_urls"]
    Req["Request"]
    Resp["Response"]
    Callback["Spider.parse()"]
    Item["Item"]

    Spider --> Req
    Req --> Resp
    Resp --> Callback
    Callback --> Item
    Callback -.-> Req
```
Sources: [docs/topics/practices.rst:14-110]()

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/core/engine.py](scrapy/core/engine.py)
- [scrapy/core/scraper.py](scrapy/core/scraper.py)
- [scrapy/logformatter.py](scrapy/logformatter.py)
- [tests/test_engine.py](tests/test_engine.py)

</details>



The Core Engine is the central orchestration system in Scrapy that manages the entire crawling lifecycle. It coordinates core components—such as `ExecutionEngine`, `Downloader`, `Scraper`, and `BaseScheduler`—to process requests and responses asynchronously [scrapy/core/engine.py:2-6](). The engine handles spider initialization, request scheduling, concurrent downloads, response processing, and graceful shutdown.

This page provides a high-level overview of how these core subsystems interact. For detailed documentation of individual components, see the following child pages:
- [Execution Engine](#4.1) — Explain the `ExecutionEngine`'s role in coordinating requests, responses, and component interactions.
- [Crawler and CrawlerProcess](#4.2) — Document `Crawler`, `CrawlerRunner`, `CrawlerProcess`, and their async variants for managing spider lifecycle.
- [Downloader](#4.3) — Explain the `Downloader` component, slot-based concurrency control, and download delay management.
- [Scraper](#4.4) — Document the `Scraper`'s role in processing responses through spider callbacks and managing item/request output.
- [Scheduler and Request Queue](#4.5) — Explain request scheduling, priority queues, and job persistence with `JOBDIR`.
- [Asynchronous Operations](#4.6) — Detail Twisted reactor integration, `Deferred`/coroutine handling, and async utilities.

Sources: [scrapy/core/engine.py:2-6]()

## Architecture Overview

The core engine implements a layered architecture where the `ExecutionEngine` orchestrates request/response flow via asynchronous methods [scrapy/core/engine.py:185-192](), and specialized components handle downloading, scraping, and scheduling [scrapy/core/engine.py:2-6]().

**Core Engine Component Hierarchy**

```mermaid
graph TB
    subgraph "Orchestration_Layer"
        Engine["ExecutionEngine"]
    end
    
    subgraph "Core_Components"
        Scheduler["BaseScheduler"]
        Downloader["Downloader"]
        Scraper["Scraper"]
        
        Engine -->|"owns"| Scheduler
        Engine -->|"owns"| Downloader
        Engine -->|"owns"| Scraper
    end
    
    subgraph "Processing_Chains"
        DLMiddleware["DownloaderMiddlewareManager"]
        SpiderMiddleware["SpiderMiddlewareManager"]
        ItemPipeline["ItemPipelineManager"]
        
        Downloader --> DLMiddleware
        Scraper --> SpiderMiddleware
        Scraper --> ItemPipeline
    end
    
    subgraph "User_Code"
        Spider["Spider"]
        Scraper --> Spider
    end
```
Sources: [scrapy/core/engine.py:102-151](), [scrapy/core/scraper.py:106-127]()

**Request/Response Data Flow**

```mermaid
graph LR
    Spider["Spider"]
    Engine["ExecutionEngine"]
    Scheduler["BaseScheduler"]
    Downloader["Downloader"]
    Scraper["Scraper"]
    Pipeline["ItemPipelineManager"]
    
    Spider -->|"yield Request"| Engine
    Engine -->|"enqueue_request()"| Scheduler
    Scheduler -->|"next_request()"| Engine
    Engine -->|"downloader.fetch()"| Downloader
    Downloader -->|"Response"| Engine
    Engine -->|"scraper.enqueue_scrape()"| Scraper
    Scraper -->|"callback"| Spider
    Spider -->|"yield Item"| Scraper
    Scraper -->|"itemproc.process_item()"| Pipeline
    Spider -->|"yield Request"| Engine
```
Sources: [scrapy/core/engine.py:101-172](), [scrapy/core/scraper.py:106-182]()

Sources: [scrapy/core/engine.py:101-172](), [scrapy/core/scraper.py:106-182]()

## Component Initialization Sequence

The core engine components are initialized via the `ExecutionEngine` constructor to ensure dependencies and configurations are satisfied [scrapy/core/engine.py:104-155]().

**Engine Component Initialization**

```mermaid
sequenceDiagram
    participant Engine as ExecutionEngine
    participant Downloader as Downloader
    participant Scraper as Scraper
    participant Scheduler as BaseScheduler
    
    Engine->>Engine: load settings and signals
    Engine->>Downloader: Downloader(crawler)
    Engine->>Scraper: Scraper(crawler)
    Engine->>Scheduler: _get_scheduler_class(crawler.settings)
    Engine->>Engine: initialize _Slot
```
Sources: [scrapy/core/engine.py:104-155]()

For detailed mechanics, see [Execution Engine](#4.1) and [Crawler and CrawlerProcess](#4.2).

Sources: [scrapy/core/engine.py:104-155]()

## Request/Response Lifecycle

The core engine processes requests and responses through a multi-stage pipeline coordinated by `ExecutionEngine` [scrapy/core/engine.py:2-6](). Requests flow from spiders into the `BaseScheduler`, out through the `Downloader`, and into the `Scraper` for callback execution and item processing [scrapy/core/engine.py:101-172](), [scrapy/core/scraper.py:106-182]().

### Backpressure and Concurrency Control

The engine implements backpressure mechanisms to prevent memory exhaustion and respect target server limits via `_Slot` and scraper `Slot` instances [scrapy/core/engine.py:65-100](), [scrapy/core/scraper.py:62-104]().

| Component | Condition | Setting / Attribute |
|-----------|-----------|---------------------|
| Downloader | Active requests ≥ limit | `CONCURRENT_REQUESTS` [scrapy/core/engine.py:101-155]() |
| Scraper | Active response size ≥ limit (`needs_backout()`) | `SCRAPER_SLOT_MAX_ACTIVE_SIZE` [scrapy/core/scraper.py:67-104]() |
| Engine | Engine running status | `ExecutionEngine.running` [scrapy/core/engine.py:117]() |

For implementation details, refer to [Execution Engine](#4.1), [Downloader](#4.3), and [Scraper](#4.4).

Sources: [scrapy/core/engine.py:65-117](), [scrapy/core/scraper.py:62-104]()

## Signal-Driven Coordination

The core engine uses Scrapy's signal manager to decouple component interactions and provide extension points [scrapy/core/engine.py:113](). Log messages and formatting during these operations are managed by `LogFormatter` [scrapy/logformatter.py:37-193]().

**Engine and Scraper Lifecycle Actions**

| Action / Event | Handler / Class | Reference |
|----------------|-----------------|-----------|
| Spider Open | `ExecutionEngine`, `Scraper.open_spider_async()` | [scrapy/core/engine.py:185](), [scrapy/core/scraper.py:166]() |
| Spider Close | `ExecutionEngine`, `Scraper.close_spider_async()` | [scrapy/core/engine.py:187](), [scrapy/core/scraper.py:183]() |
| Item Scraped | `LogFormatter.scraped()` | [scrapy/logformatter.py:97-115]() |
| Item Dropped | `LogFormatter.dropped()` | [scrapy/logformatter.py:117-136]() |
| Download Error | `LogFormatter.download_error()` | [scrapy/logformatter.py:173-193]() |

Sources: [scrapy/core/engine.py:185](), [scrapy/core/scraper.py:166](), [scrapy/logformatter.py:37-193]()

### Spider Idle Detection

The engine tracks spider idle state via heartbeat mechanisms in `_Slot` to determine when to close the spider automatically [scrapy/core/engine.py:65-100](). Idle state requires that scraper and downloader queues are empty and active sets are resolved.

For full signal documentation, see [Signal System](#12.2).

Sources: [scrapy/core/engine.py:65-100]()

## Concurrency and Resource Management

The core engine relies on asynchronous programming primitives and memory tracking to sustain high-throughput crawling.

### Memory Management in Scraper

The scraper utilizes an internal `Slot` class [scrapy/core/scraper.py:62-104]() to track active response sizes (`active_size`) against `max_active_size` [scrapy/core/scraper.py:67-72]():

```python
class Slot:
    active_size: int = 0                  # Estimated memory used
    max_active_size: int = 5000000        # Default 5MB
    MIN_RESPONSE_SIZE = 1024              # Minimum size per response
```
Sources: [scrapy/core/scraper.py:62-85]()

### Item Processing Concurrency

Items produced by spider callbacks are passed concurrently to item pipelines via `ItemPipelineManager` inside the `Scraper`, managed by settings such as `CONCURRENT_ITEMS` [scrapy/core/scraper.py:124](). For details on pipeline execution, see [Scraper](#4.4) and [Item Pipelines](#6.3).

Sources: [scrapy/core/scraper.py:106-127]()

## Asynchronous Coordination

Scrapy integrates tightly with Twisted's reactor and Python's `asyncio` loop [scrapy/core/engine.py:10-42](). The execution engine schedules repeating tasks using heartbeat loops (`_Slot.heartbeat`) to check scheduler queues and drive asynchronous iteration [scrapy/core/engine.py:65-100]().

For deeper information on event loops, `Deferred` handling, and coroutine execution, consult [Asynchronous Operations](#4.6).

Sources: [scrapy/core/engine.py:10-100]()

---

# Page: Execution Engine

# Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [docs/news.rst](docs/news.rst)
- [pyproject.toml](pyproject.toml)
- [scrapy/VERSION](scrapy/VERSION)
- [scrapy/core/engine.py](scrapy/core/engine.py)
- [scrapy/core/scraper.py](scrapy/core/scraper.py)
- [scrapy/logformatter.py](scrapy/logformatter.py)
- [tests/test_crawler_subprocess.py](tests/test_crawler_subprocess.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_engine_loop.py](tests/test_engine_loop.py)

</details>



## Purpose and Scope

The **ExecutionEngine** (`ExecutionEngine` in `[scrapy/core/engine.py:103-789]()`) is the central orchestrator of Scrapy's crawling process. It coordinates the interaction between the scheduler (`BaseScheduler` in `[scrapy/core/scheduler.py:23-23]()`), downloader (`Downloader`), scraper (`Scraper` in `[scrapy/core/scraper.py:106-561]`), and spider (`Spider`), managing the flow of requests and responses throughout the system. This page explains its role in coordinating requests, responses, component initialization, engine lifecycle management, slot allocation, request queues, and spider idle handling.

Sources: `[scrapy/core/engine.py:103-790]`, `[scrapy/core/scraper.py:106-561]`, `[scrapy/core/scheduler.py:23-23]()`

## Architecture Overview

The `ExecutionEngine` class (`[scrapy/core/engine.py:103-789]()`) serves as the core control hub. It is instantiated by the `Crawler` (`[scrapy/crawler.py]`) and manages core subsystems along with per-spider runtime state tracked by the `_Slot` class (`[scrapy/core/engine.py:67-101]()`).

### Diagram: Engine Architecture and Subsystem Relationships
```mermaid
graph TB
    subgraph "ExecutionEngine_Code_Space"
        Engine["ExecutionEngine\nscrapy/core/engine.py:103"]
        Slot["_Slot\nscrapy/core/engine.py:67"]
    end
    
    subgraph "Core_Subsystems_Code_Space"
        Scheduler["BaseScheduler\nscrapy/core/scheduler.py:23"]
        Downloader["Downloader\nscrapy/core/downloader/__init__.py:83"]
        Scraper["Scraper\nscrapy/core/scraper.py:106"]
    end
    
    subgraph "External_Components_Code_Space"
        Crawler["Crawler\nscrapy/crawler.py"]
        Spider["Spider\nscrapy/spiders/__init__.py"]
        Signals["SignalManager\nscrapy/signalmanager.py"]
    end
    
    Engine -->|"_slot"| Slot
    Engine -->|"_get_scheduler_class()"| Scheduler
    Engine -->|"downloader_cls(crawler)"| Downloader
    Engine -->|"Scraper(crawler)"| Scraper
    
    Crawler -->|"creates"| Engine
    Crawler -->|"provides"| Spider
    Crawler -->|"provides"| Signals
    
    Slot -->|"scheduler"| Scheduler
    Slot -->|"inprogress"| Engine
    
    Engine -->|"_schedule_request()"| Scheduler
    Engine -->|"_download()"| Downloader
    Engine -->|"scraper.enqueue_scrape()"| Scraper
```
*Sources: `[scrapy/core/engine.py:67-167]()`, `[scrapy/core/scraper.py:106-561]`, `[scrapy/core/scheduler.py:23-23]()`*

Sources: `[scrapy/core/engine.py:67-167]`, `[scrapy/core/scraper.py:106-561]`, `[scrapy/core/scheduler.py:23-23]()`

## Component Initialization

The engine is initialized by the `Crawler` during spider setup. The initialization process creates all necessary subsystems and validates component interfaces.

### Diagram: Initialization Sequence
```mermaid
sequenceDiagram
    participant Crawler as Crawler
    participant Engine as ExecutionEngine
    participant Downloader as Downloader
    participant Scraper as Scraper
    participant Scheduler as BaseScheduler
    
    Crawler->>Engine: "__init__(crawler, spider_closed_callback)"
    Engine->>Engine: "Load DOWNLOADER setting"
    Engine->>Engine: "_get_scheduler_class(crawler.settings)"
    Note over Engine: "Validates scheduler implements<br/>BaseScheduler interface"
    Engine->>Downloader: "downloader_cls(crawler)"
    Engine->>Scraper: "Scraper(crawler)"
    Note over Engine: "State variables initialized"
```
*Sources: `[scrapy/core/engine.py:106-158]()`*

The constructor (`[scrapy/core/engine.py:106-158]()`) performs these steps:
1. Stores references to `Crawler`, `Settings`, `SignalManager`, and `LogFormatter` (`[scrapy/core/engine.py:113-116]()`).
2. Loads and validates the scheduler class from the `SCHEDULER` setting via `_get_scheduler_class()` (`[scrapy/core/engine.py:139-167]()`).
3. Instantiates the `Downloader` using the class from `DOWNLOADER` (`[scrapy/core/engine.py:137-142]()`).
4. Creates the `Scraper` instance (`[scrapy/core/engine.py:154]()`).
5. Initializes runtime flags (`running`, `paused`, `_slot`, etc.) (`[scrapy/core/engine.py:117-124]()`).

Sources: `[scrapy/core/engine.py:106-167]()`

## Engine Lifecycle

The engine lifecycle is managed through asynchronous coroutines like `start_async()` (`[scrapy/core/engine.py:187-211]()`) and `stop_async()` (`[scrapy/core/engine.py:212-238]()`).

### Diagram: Engine State Transitions
```mermaid
stateDiagram-v2
    [*] --> Created: "__init__()"
    Created --> Starting: "start_async()"
    Starting --> Running: "_start_request_processing()"
    Running --> Stopping: "stop_async()"
    Running --> Paused: "pause()"
    Paused --> Running: "unpause()"
    Stopping --> Closed: "close_async()"
    Closed --> [*]
```
*Sources: `[scrapy/core/engine.py:187-238]`, `[scrapy/core/engine.py:298-327]()`*

### Starting the Engine
The `start_async()` method (`[scrapy/core/engine.py:187-211]()`) initiates the crawling process:
1. Validates that the engine is not already starting or running (`[scrapy/core/engine.py:190-202]()`).
2. Records `start_time` (`[scrapy/core/engine.py:193]()`).
3. Sends the `engine_started` signal (`[scrapy/core/engine.py:195]()`).
4. Sets `running` to `True` (`[scrapy/core/engine.py:205]()`).
5. Creates the `_closewait` Deferred (`[scrapy/core/engine.py:206]()`).
6. Schedules `_start_request_processing()` as a background task (`[scrapy/core/engine.py:208-210]()`).
7. Awaits `_closewait` until final engine closure (`[scrapy/core/engine.py:211]()`).

### Stopping the Engine
The `stop_async()` method (`[scrapy/core/engine.py:212-238]()`) gracefully shuts down the engine by setting stop flags, canceling active processing loops, closing the spider, sending `engine_stopped`, and firing the `_closewait` Deferred.

Sources: `[scrapy/core/engine.py:187-238]`, `[scrapy/core/engine.py:298-327]()`

## Slot Management

The `_Slot` class (`[scrapy/core/engine.py:67-101]()`) maintains per-spider runtime state:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `closing` | `Deferred[None] \| None` | Signals that the spider slot is closing (`[scrapy/core/engine.py:74]()`) |
| `inprogress` | `set[Request]` | Set of requests currently being downloaded (`[scrapy/core/engine.py:75]()`) |
| `close_if_idle` | `bool` | Auto-close spider when idle (`[scrapy/core/engine.py:76]()`) |
| `nextcall` | `CallLaterOnce[None]` | Schedules next request processing batch (`[scrapy/core/engine.py:77]()`) |
| `scheduler` | `BaseScheduler` | Request queue instance for this spider (`[scrapy/core/engine.py:78]()`) |
| `heartbeat` | `LoopingCall \| AsyncioLoopingCall` | Periodic processing trigger (`[scrapy/core/engine.py:79-81]()`) |

Sources: `[scrapy/core/engine.py:67-101]()`

## Request and Response Flow

The engine orchestrates requests through scheduling, downloading, and scraping:

### Diagram: Request Flow Execution
```mermaid
flowchart TB
    subgraph "ExecutionEngine_Flow"
        Start["Spider.start() / Parse"] --> Crawl["ExecutionEngine.crawl()"]
        Crawl --> Schedule["ExecutionEngine._schedule_request()"]
        Schedule --> Enqueue["BaseScheduler.enqueue_request()"]
        Enqueue --> NextCall["_Slot.nextcall.schedule()"]
        NextCall --> StartSched["ExecutionEngine._start_scheduled_requests()"]
        StartSched --> CheckBackout{"ExecutionEngine.needs_backout()?"}
        CheckBackout -->|No| GetNext["BaseScheduler.next_request()"]
        GetNext -->|Request| Download["ExecutionEngine._download()"]
        Download --> HandleOutput["ExecutionEngine._handle_downloader_output()"]
        HandleOutput -->|Response/Failure| ScraperEnqueue["Scraper.enqueue_scrape()"]
    end
```
*Sources: `[scrapy/core/engine.py:329-453]()`*

### Request Injection: crawl()
The `crawl()` method (`[scrapy/core/engine.py:432-437]()`) injects a request into the spider-downloader pipeline, invoking `_schedule_request()` (`[scrapy/core/engine.py:439-452]()`) and scheduling the next processing step via `_slot.nextcall.schedule()` (`[scrapy/core/engine.py:452]()`).

### Request Execution: _start_scheduled_requests()
The `_start_scheduled_requests()` method (`[scrapy/core/engine.py:329-338]()`) pulls requests from the scheduler while concurrency capacity permits (verified via `needs_backout()` (`[scrapy/core/engine.py:340-353]()`)) and dispatches them to `_download()` (`[scrapy/core/engine.py:483-517]()`).

Sources: `[scrapy/core/engine.py:329-453]`, `[scrapy/core/scraper.py:106-560]()`

## Download Execution

The `_download()` method (`[scrapy/core/engine.py:483-517]()`) delegates fetching to the `Downloader`, manages active request tracking in `_Slot`, logs crawl statistics via `LogFormatter` (`[scrapy/logformatter.py:37-193]()`), and fires the `response_received` signal. The public `download_async()` method (`[scrapy/core/engine.py:463-481]()`) offers a coroutine interface for on-demand downloading that bypasses scraper and spider middlewares.

Sources: `[scrapy/core/engine.py:463-517]`, `[scrapy/logformatter.py:37-193]()`

## Spider Idle Detection and Closing

The engine monitors activity via `spider_is_idle()` (`[scrapy/core/engine.py:421-430]()`), which checks whether the scraper, downloader, start iterator, and scheduler have any pending work. If idle, `_spider_idle()` (`[scrapy/core/engine.py:559-582]()`) is triggered. 

The `close_spider_async()` method (`[scrapy/core/engine.py:594-679]()`) ensures graceful teardown by closing the slot, downloader, scraper, and scheduler, sending the `spider_closed` signal, and executing the `spider_closed_callback`.

Sources: `[scrapy/core/engine.py:421-430]`, `[scrapy/core/engine.py:559-679]`, `[scrapy/core/scraper.py:191-220]()`

---

# Page: Crawler and CrawlerProcess

# Crawler and CrawlerProcess

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/api.rst](docs/topics/api.rst)
- [docs/topics/logging.rst](docs/topics/logging.rst)
- [scrapy/crawler.py](scrapy/crawler.py)
- [scrapy/utils/log.py](scrapy/utils/log.py)
- [tests/AsyncCrawlerProcess/asyncio_enabled_reactor_same_loop_default.py](tests/AsyncCrawlerProcess/asyncio_enabled_reactor_same_loop_default.py)
- [tests/AsyncCrawlerProcess/dns_resolver_deprecated.py](tests/AsyncCrawlerProcess/dns_resolver_deprecated.py)
- [tests/AsyncCrawlerProcess/reactorless_sleeping.py](tests/AsyncCrawlerProcess/reactorless_sleeping.py)
- [tests/AsyncCrawlerProcess/sleeping.py](tests/AsyncCrawlerProcess/sleeping.py)
- [tests/CrawlerProcess/asyncio_enabled_reactor_different_loop.py](tests/CrawlerProcess/asyncio_enabled_reactor_different_loop.py)
- [tests/CrawlerProcess/asyncio_enabled_reactor_same_loop.py](tests/CrawlerProcess/asyncio_enabled_reactor_same_loop.py)
- [tests/CrawlerProcess/dns_resolver_deprecated.py](tests/CrawlerProcess/dns_resolver_deprecated.py)
- [tests/CrawlerProcess/reactor_default.py](tests/CrawlerProcess/reactor_default.py)
- [tests/CrawlerProcess/reactor_default_twisted_reactor_select.py](tests/CrawlerProcess/reactor_default_twisted_reactor_select.py)
- [tests/CrawlerProcess/reactor_select.py](tests/CrawlerProcess/reactor_select.py)
- [tests/CrawlerProcess/reactor_select_subclass_twisted_reactor_select.py](tests/CrawlerProcess/reactor_select_subclass_twisted_reactor_select.py)
- [tests/CrawlerProcess/reactor_select_twisted_reactor_select.py](tests/CrawlerProcess/reactor_select_twisted_reactor_select.py)
- [tests/CrawlerProcess/sleeping.py](tests/CrawlerProcess/sleeping.py)
- [tests/CrawlerProcess/twisted_reactor_custom_settings_conflict.py](tests/CrawlerProcess/twisted_reactor_custom_settings_conflict.py)
- [tests/test_crawler.py](tests/test_crawler.py)
- [tests/test_utils_log.py](tests/test_utils_log.py)
- [tests/test_zz_resources.py](tests/test_zz_resources.py)

</details>



## Purpose and Scope

This page documents the core classes responsible for managing the spider lifecycle, configuring runtime parameters, and orchestrating the execution of one or more crawlers in Scrapy:
- **`Crawler`**: Manages the lifecycle of a single spider, including settings overrides, component initialization, and the execution engine [scrapy/crawler.py:112-238]().
- **`CrawlerRunner` / `AsyncCrawlerRunner`**: Coordinate multiple `Crawler` instances within an existing event loop or Twisted reactor environment [scrapy/crawler.py:370-628]().
- **`CrawlerProcess` / `AsyncCrawlerProcess`**: Provide process-level control, signal handling, logging configuration, and manage the lifecycle of the Twisted reactor or `asyncio` event loop [scrapy/crawler.py:630-893]().

For the execution engine managed by the crawler, see [Execution Engine](4.1). For spider implementations, see [Spider Development](8).

Sources: [scrapy/crawler.py:112-893]()

## Overview

Scrapy's crawler orchestration architecture is organized around a hierarchy of runner and process classes that encapsulate execution control. At the base is the `Crawler` class, which handles a single spider instance [scrapy/crawler.py:112-159](). Higher-level runners and processes build upon this to manage collections of crawlers concurrently.

### Crawler Class Hierarchy

```mermaid
graph TB
    CRB["CrawlerRunnerBase"]
    CPB["CrawlerProcessBase"]
    
    CR["CrawlerRunner"]
    ACR["AsyncCrawlerRunner"]
    
    CP["CrawlerProcess"]
    ACP["AsyncCrawlerProcess"]
    
    C["Crawler"]
    
    CRB --> CR
    CRB --> ACR
    CPB --> CP
    CPB --> ACP
    CR --> CP
    ACR --> ACP
    CR -. "manages" .-> C
    ACR -. "manages" .-> C
```
*Figure 1: Code entity hierarchy for `CrawlerRunnerBase`, `CrawlerProcessBase`, `CrawlerRunner`, `AsyncCrawlerRunner`, `CrawlerProcess`, `AsyncCrawlerProcess`, and `Crawler`.*

Sources: [scrapy/crawler.py:370-893]()

## Crawler

The `Crawler` class is the central coordinator for an individual spider run [scrapy/crawler.py:112-159](). It binds a `Spider` subclass to a `Settings` instance and initializes core subsystems.

### Late Attributes

`Crawler` uses the `_LateAttribute` descriptor for core runtime attributes (`engine`, `extensions`, `logformatter`, `request_fingerprinter`, and `stats`) [scrapy/crawler.py:73-114](). Accessing these attributes before the crawl starts raises a `RuntimeError` to ensure components are not used prematurely [scrapy/crawler.py:101-106]().

| Attribute | Type | Description |
|-----------|------|-------------|
| `engine` | `ExecutionEngine` | The core execution engine [scrapy/crawler.py:114]() |
| `extensions` | `ExtensionManager` | The loaded extension manager [scrapy/crawler.py:115]() |
| `logformatter` | `LogFormatter` | The logging formatter [scrapy/crawler.py:116-123]() |
| `request_fingerprinter`| `RequestFingerprinterProtocol` | Request fingerprint generator [scrapy/crawler.py:124-126]() |
| `stats` | `StatsCollector` | The statistics collector [scrapy/crawler.py:127]() |

Sources: [scrapy/crawler.py:72-127](), [tests/test_crawler.py:81-101]()

### Initialization and Settings Application

When `Crawler.__init__()` is called, it verifies that `spidercls` is a class (not an instantiated object), copies the settings, and triggers `spidercls.update_settings()` [scrapy/crawler.py:129-143]().

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Crawler as "Crawler.__init__"
    participant Settings as "Settings"
    participant Spider as "Spider"
    
    User->>Crawler: "__init__(spidercls, settings, init_reactor)"
    Note over Crawler: "Verify spidercls is a class"
    Crawler->>Settings: "Settings(settings).copy()"
    Crawler->>Spider: "spidercls.update_settings(self.settings)"
    Note over Crawler: "_update_root_log_handler()"
    Crawler->>Crawler: "Create AddonManager(self)"
    Crawler->>Crawler: "Create SignalManager(self)"
```
*Figure 2: Initialization sequence showing `Crawler.__init__` interacting with `Settings` and `Spider`.*

Sources: [scrapy/crawler.py:128-159]()

The `_apply_settings()` method finalizes the configuration, loads stats classes, log formatters, and sets up reactor bindings if required [scrapy/crawler.py:175-217]().

Sources: [scrapy/crawler.py:175-217](), [tests/test_crawler.py:50-76]()

### Crawl Lifecycle

The `Crawler` exposes both Deferred-based and coroutine-based entry points:
- **`crawl(*args, **kwargs)`**: Instantiates the spider and runs the crawl using Twisted's `inlineCallbacks` [scrapy/crawler.py:219-240]().
- **`crawl_async(*args, **kwargs)`**: Modern `async/await` compatible execution method [scrapy/crawler.py:242-261]().

Instances enforce a single-crawl limitation: attempting to run the same `Crawler` instance multiple times or in parallel raises a `RuntimeError` [tests/test_crawler.py:148-180]().

Sources: [scrapy/crawler.py:219-261](), [tests/test_crawler.py:148-180]()

### Component Access Methods

The `Crawler` provides helper methods for internal components to query runtime instances:

| Method | Returns | Source Attribute / Path |
|--------|---------|-------------------------|
| `get_addon(cls)` | Add-on instance | `self.addons.addons` [scrapy/crawler.py:284-296]() |
| `get_downloader_middleware(cls)` | Middleware instance | `self.engine.downloader.middleware.middlewares` [scrapy/crawler.py:298-315]() |
| `get_extension(cls)` | Extension instance | `self.extensions.middlewares` [scrapy/crawler.py:317-329]() |
| `get_item_pipeline(cls)` | Pipeline instance | `self.engine.scraper.itemproc.middlewares` [scrapy/crawler.py:331-348]() |
| `get_spider_middleware(cls)` | Middleware instance | `self.engine.scraper.spidermw.middlewares` [scrapy/crawler.py:350-369]() |

Sources: [scrapy/crawler.py:284-369]()

## CrawlerRunnerBase and Runners

`CrawlerRunnerBase` provides common utility methods for loading spiders via `get_spider_loader()` and creating `Crawler` instances from settings [scrapy/crawler.py:370-411]().

### CrawlerRunner
`CrawlerRunner` manages multiple crawlers using Twisted `Deferred` objects [scrapy/crawler.py:414-518]().
- `crawl(spidercls, *args, **kwargs)`: Creates a crawler and returns a `Deferred` that fires upon completion [scrapy/crawler.py:447-454]().
- `stop()`: Signals all active crawlers to stop [scrapy/crawler.py:500-505]().
- `join()`: Returns a `DeferredList` tracking all active crawlers [scrapy/crawler.py:507-518]().

### AsyncCrawlerRunner
`AsyncCrawlerRunner` extends runner capabilities with coroutine support, allowing crawlers to be managed natively within `asyncio` loops [scrapy/crawler.py:520-628]().

Sources: [scrapy/crawler.py:370-628]()

## CrawlerProcessBase and Processes

`CrawlerProcessBase` extends runner logic by configuring default logging via `configure_logging()`, installing OS signal handlers (`install_shutdown_handlers`), and managing reactor thread pool configurations [scrapy/crawler.py:630-701]().

### CrawlerProcess
`CrawlerProcess` manages the Twisted reactor lifecycle [scrapy/crawler.py:703-776](). Its `start()` method calls `reactor.run()`, blocking the calling thread until all spiders finish [scrapy/crawler.py:732-771]().

### AsyncCrawlerProcess
`AsyncCrawlerProcess` supports running crawlers either within an installed Twisted reactor or under pure `asyncio` reactorless configurations (`TWISTED_REACTOR_ENABLED = False`) [scrapy/crawler.py:778-893]().

Sources: [scrapy/crawler.py:630-893]()

## Summary of Differences

| Class | Event Loop / Reactor | API Style | Core Integration |
|-------|----------------------|-----------|------------------|
| `CrawlerRunner` | External | `Deferred` | Twisted |
| `AsyncCrawlerRunner` | External | `Awaitable` | asyncio / Twisted |
| `CrawlerProcess` | Managed (`reactor.run()`) | `Deferred` | Twisted |
| `AsyncCrawlerProcess` | Managed (`asyncio` / Reactor) | `Awaitable` | asyncio / Twisted |

Sources: [scrapy/crawler.py:414-893]()

---

# Page: Downloader

# Downloger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/core/downloader/__init__.py](scrapy/core/downloader/__init__.py)
- [scrapy/core/downloader/contextfactory.py](scrapy/core/downloader/contextfactory.py)
- [scrapy/core/downloader/tls.py](scrapy/core/downloader/tls.py)
- [scrapy/http/headers.py](scrapy/http/headers.py)
- [scrapy/resolver.py](scrapy/resolver.py)
- [scrapy/utils/_deps_compat.py](scrapy/utils/_deps_compat.py)
- [scrapy/utils/datatypes.py](scrapy/utils/datatypes.py)
- [scrapy/utils/ssl.py](scrapy/utils/ssl.py)
- [tests/AsyncCrawlerProcess/caching_hostname_resolver.py](tests/AsyncCrawlerProcess/caching_hostname_resolver.py)
- [tests/AsyncCrawlerProcess/caching_hostname_resolver_ipv6.py](tests/AsyncCrawlerProcess/caching_hostname_resolver_ipv6.py)
- [tests/AsyncCrawlerProcess/default_name_resolver.py](tests/AsyncCrawlerProcess/default_name_resolver.py)
- [tests/CrawlerProcess/caching_hostname_resolver.py](tests/CrawlerProcess/caching_hostname_resolver.py)
- [tests/CrawlerProcess/caching_hostname_resolver_ipv6.py](tests/CrawlerProcess/caching_hostname_resolver_ipv6.py)
- [tests/CrawlerProcess/default_name_resolver.py](tests/CrawlerProcess/default_name_resolver.py)
- [tests/mockserver/utils.py](tests/mockserver/utils.py)
- [tests/test_core_downloader.py](tests/test_core_downloader.py)
- [tests/test_downloaderslotssettings.py](tests/test_downloaderslotssettings.py)
- [tests/test_resolver.py](tests/test_resolver.py)
- [tests/test_utils_datatypes.py](tests/test_utils_datatypes.py)

</details>



The Downloader component is responsible for fetching network resources for requests emitted by the `ExecutionEngine`. It manages concurrency limits via download slots, enforces download delays and jitter, handles DNS resolution, and delegates protocol-specific fetching to download handlers.

Sources: [scrapy/core/downloader/__init__.py:47-134]()

---

## Architecture Overview

The Downloader sits between the `ExecutionEngine` and network download handlers, intercepting requests via downloader middlewares, queuing them into domain-specific slots, executing the downloads, and returning responses or errors.

### Title: Downloader Request-Response Data Flow

```mermaid
graph TB
    ExecutionEngine["scrapy.core.engine.ExecutionEngine"]
    Downloader["scrapy.core.downloader.Downloader"]
    DownloaderMiddlewareManager["scrapy.core.downloader.middleware.DownloaderMiddlewareManager"]
    DownloadHandlers["scrapy.core.downloader.handlers.DownloadHandlers"]
    
    ExecutionEngine -->|"fetch(request, spider)"| Downloader
    Downloader -->|"download_async()"| DownloaderMiddlewareManager
    DownloaderMiddlewareManager -->|"_enqueue_request(request)"| Downloader
    Downloader -->|"handlers.download_request_async()"| DownloadHandlers
    
    DownloadHandlers -.->|Response| Downloader
    Downloader -.->|Response| DownloaderMiddlewareManager
    DownloaderMiddlewareManager -.->|Response| Downloader
    Downloader -.->|Response| ExecutionEngine
```

Sources: [scrapy/core/downloader/__init__.py:47-175]()

---

## Core Downloader Class and Slot Management

The `Downloader` class maintains a registry of active `Slot` instances (`slots`), tracking concurrency and queues per download slot (typically mapped by domain or a custom `download_slot` meta key).

### Title: Downloader and Slot Class Entities

```mermaid
classDiagram
    class Downloader {
        +Crawler crawler
        +BaseSettings settings
        +SignalManager signals
        +dict~str,Slot~ slots
        +set~Request~ active
        +DownloadHandlers handlers
        +DownloaderMiddlewareManager middleware
        +fetch(request, spider)
        +needs_backout() bool
        -_get_slot(request) tuple
    }
    
    class Slot {
        +int concurrency
        +float delay
        +float jitter
        +set~Request~ active
        +deque~tuple~ queue
        +set~Request~ transferring
        +float lastseen
        +CallLaterResult latercall
        +free_transfer_slots() int
        +download_delay() float
        +close() None
    }
    
    Downloader --> Slot : "manages"
```

Sources: [scrapy/core/downloader/__init__.py:47-134]()

Each `Slot` instance tracks:
- `concurrency`: Maximum concurrent requests allowed in flight for the slot [scrapy/core/downloader/__init__.py:50]().
- `delay`: Base download delay in seconds [scrapy/core/downloader/__init__.py:51]().
- `jitter`: Random variation magnitude applied to the delay [scrapy/core/downloader/__init__.py:52]().
- `active`: Set of all requests currently assigned to the slot (both queued and transferring) [scrapy/core/downloader/__init__.py:54]().
- `queue`: Deque holding pending request-deferred pairs waiting for an available transfer slot [scrapy/core/downloader/__init__.py:55-57]().
- `transferring`: Set of requests currently being downloaded [scrapy/core/downloader/__init__.py:58]().

Sources: [scrapy/core/downloader/__init__.py:47-134]()

---

## Download Delay and Jitter Management

Download delays prevent overwhelming target servers. Scrapy computes delays dynamically per slot, incorporating base configuration and randomized jitter.

- `_default_jitter(settings)` evaluates `DOWNLOAD_DELAY_JITTER` (or the deprecated `RANDOMIZE_DOWNLOAD_DELAY`) to establish a default jitter magnitude [scrapy/core/downloader/__init__.py:135-160]().
- `Slot.download_delay()` computes the actual delay for a request by applying uniform random variation around `self.delay` using `self.jitter` [scrapy/core/downloader/__init__.py:114-118]().

Sources: [scrapy/core/downloader/__init__.py:114-160]()

---

## DNS Resolution and Caching

The Downloader relies on Twisted's name resolution infrastructure, augmented by Scrapy's DNS caching mechanisms to prevent redundant network lookups.

### Title: DNS Resolver Code Entities

```mermaid
classDiagram
    class ThreadedResolver {
        <<Twisted>>
    }
    
    class CachingThreadedResolver {
        +ReactorBase reactor
        +int timeout
        +install_on_reactor()
        +getHostByName(name, timeout) Deferred
        -_cache_result(result, name)
    }
    
    class CachingHostnameResolver {
        +ReactorBase reactor
        +IHostnameResolver original_resolver
        +install_on_reactor()
        +resolveHostName(...) IHostResolution
    }
    
    ThreadedResolver <|-- CachingThreadedResolver
    CachingThreadedResolver --> dnscache : "uses"
    CachingHostnameResolver --> dnscache : "uses"
```

Sources: [scrapy/resolver.py:30-159]()

- `dnscache`: A global `LocalCache` instance storing resolved IP addresses [scrapy/resolver.py:30]().
- `CachingThreadedResolver`: Extends Twisted's `ThreadedResolver` to support caching and configurable DNS timeouts via `DNS_TIMEOUT` and `DNSCACHE_SIZE` settings [scrapy/resolver.py:33-72]().
- `CachingHostnameResolver`: Implements Twisted's `IHostnameResolver` interface to provide caching for modern asynchronous hostname resolutions [scrapy/resolver.py:114-159]().

Sources: [scrapy/resolver.py:30-159]()

---

## SSL/TLS and Context Factories

The Downloader configures secure HTTPS communication using custom SSL context factories and client options that integrate with Twisted Web's HTTP clients.

- `_ScrapyClientContextFactory`: Inherits from Twisted's `BrowserLikePolicyForHTTPS` to build SSL context options based on settings such as `DOWNLOADER_CLIENT_TLS_CIPHERS`, `DOWNLOAD_TLS_MIN_VERSION`, `DOWNLOAD_TLS_MAX_VERSION`, and `DOWNLOAD_VERIFY_CERTIFICATES` [scrapy/core/downloader/contextfactory.py:44-115]().
- `_ScrapyClientTLSOptions` and `_ScrapyClientTLSOptions26`: Subclass Twisted's client TLS options to catch `CertificateError` and `VerificationError` exceptions during handshake, allowing Scrapy to log warnings for invalid certificates without prematurely terminating connections when verification is disabled or configured in log-only mode [scrapy/core/downloader/tls.py:78-171]().

Sources: [scrapy/core/downloader/contextfactory.py:44-171](), [scrapy/core/downloader/tls.py:78-171]()

---

# Page: Scraper

# Scraper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/core/engine.py](scrapy/core/engine.py)
- [scrapy/core/scraper.py](scrapy/core/scraper.py)
- [scrapy/logformatter.py](scrapy/logformatter.py)
- [scrapy/spidermiddlewares/httperror.py](scrapy/spidermiddlewares/httperror.py)
- [tests/spiders.py](tests/spiders.py)
- [tests/test_closespider.py](tests/test_closespider.py)
- [tests/test_crawl.py](tests/test_crawl.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_spidermiddleware_httperror.py](tests/test_spidermiddleware_httperror.py)

</details>



## Purpose and Scope

The `Scraper` component is responsible for processing responses through spider callbacks and sending extracted items through item pipelines. It acts as the coordinator between the `ExecutionEngine`, `SpiderMiddlewareManager`, and `ItemPipelineManager`, managing the flow of responses into spider callbacks and items into pipelines while enforcing concurrency limits and backpressure.

For information about the overall request-response lifecycle, see [Execution Engine](#4.1). For spider middleware details, see [Spider Middlewares](#9.1). For item pipeline processing, see [Item Pipelines](#6.3).

Sources: [scrapy/core/scraper.py:1-3](), [scrapy/core/engine.py:1-6]()

## Architecture and Positioning

The `Scraper` sits at a critical juncture in Scrapy's architecture, receiving responses from the `ExecutionEngine` and coordinating their processing through spider callbacks and item pipelines.

### Natural Language to Code Entity Mapping: Scraper Context

This diagram bridges high-level scraping concepts to the specific classes and methods implemented in the codebase.

```mermaid
graph TB
    Engine["ExecutionEngine<br/>(scrapy/core/engine.py:101)"]
    Scraper["Scraper<br/>(scrapy/core/scraper.py:106)"]
    Slot["Slot<br/>(scrapy/core/scraper.py:62)"]
    SpiderMW["SpiderMiddlewareManager<br/>(scrapy/core/spidermw.py:48)"]
    ItemProc["ItemPipelineManager<br/>(scrapy/pipelines/__init__.py:31)"]
    Spider["Spider callbacks<br/>(parse/errback)"]
    
    Engine -->|"enqueue_scrape()"| Scraper
    Scraper -->|"manages"| Slot
    Scraper -->|"uses"| SpiderMW
    Scraper -->|"uses"| ItemProc
    
    Scraper -->|"_scrape()"| SpiderMW
    SpiderMW -->|"scrape_response_async()"| Spider
    Spider -->|"yields items/requests"| SpiderMW
    SpiderMW -->|"_process_spider_output()"| Scraper
    
    Scraper -->|"items"| ItemProc
    Scraper -->|"requests"| Engine
```

Sources: [scrapy/core/scraper.py:106-128](), [scrapy/core/engine.py:101-154]()

The `Scraper` class is instantiated by the `ExecutionEngine` during initialization [scrapy/core/engine.py:154]() and manages a single `Slot` instance per spider.

Sources: [scrapy/core/scraper.py:106-128](), [scrapy/core/engine.py:101-154]()

## Core Classes

### Scraper Class

The `Scraper` class is defined at [scrapy/core/scraper.py:106-560]() and manages the following components:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `slot` | `Slot \| None` | Queue and state management for current spider [scrapy/core/scraper.py:108]() |
| `spidermw` | `SpiderMiddlewareManager` | Processes spider input/output [scrapy/core/scraper.py:109]() |
| `itemproc` | `ItemPipelineManager` | Processes extracted items [scrapy/core/scraper.py:115]() |
| `concurrent_items` | `int` | Max concurrent item processing (from `CONCURRENT_ITEMS`) [scrapy/core/scraper.py:124]() |
| `crawler` | `Crawler` | Reference to parent crawler [scrapy/core/scraper.py:125]() |

Sources: [scrapy/core/scraper.py:106-128]()

### Slot Class

The `Slot` class [scrapy/core/scraper.py:62-104]() tracks the scraping state for a single spider:

```mermaid
classDiagram
    class Slot {
        +int max_active_size
        +deque~QueueTuple~ queue
        +set~Request~ active
        +int active_size
        +int itemproc_size
        +Deferred closing
        +add_response_request(result, request) Deferred
        +next_response_request_deferred() QueueTuple
        +finish_response(result, request) void
        +is_idle() bool
        +needs_backout() bool
    }
    
    class QueueTuple {
        <<tuple>>
        Response|Failure result
        Request request
        Deferred deferred
    }
    
    Slot --> QueueTuple
```

Sources: [scrapy/core/scraper.py:62-104]()

The `Slot` enforces backpressure through `active_size` (sum of response body sizes being processed) and `max_active_size` (configurable via `SCRAPER_SLOT_MAX_ACTIVE_SIZE`, default 5 MB). It uses a `MIN_RESPONSE_SIZE` of 1024 bytes for size calculations when body length is small or unavailable [scrapy/core/scraper.py:65]().

Sources: [scrapy/core/scraper.py:62-104](), [scrapy/core/scraper.py:171]()

## Response Processing Flow

The scraper processes responses through a multi-stage asynchronous pipeline:

```mermaid
sequenceDiagram
    participant Engine as ExecutionEngine
    participant Scraper
    participant Slot
    participant SpiderMW as SpiderMiddlewareManager
    participant Spider
    participant ItemProc as ItemPipelineManager
    
    Engine->>Scraper: enqueue_scrape(result, request)
    Scraper->>Slot: add_response_request()
    Slot-->>Scraper: deferred (for backpressure)
    Scraper->>Scraper: _scrape_next()
    
    Scraper->>Slot: next_response_request_deferred()
    Slot-->>Scraper: (result, request, queue_dfd)
    
    Scraper->>Scraper: _scrape(result, request)
    
    alt Response
        Scraper->>SpiderMW: scrape_response_async(call_spider_async, response, request)
        SpiderMW->>SpiderMW: _process_spider_input
        SpiderMW->>Spider: callback(response)
        Spider-->>SpiderMW: yield items/requests
        SpiderMW->>SpiderMW: _process_spider_output
        SpiderMW-->>Scraper: iterable of items/requests
    else Failure
        Scraper->>Spider: errback(failure)
        Spider-->>Scraper: iterable of items/requests
    end
    
    Scraper->>Scraper: handle_spider_output_async()
    
    loop For each item
        Scraper->>ItemProc: process_item_async(item)
        ItemProc-->>Scraper: processed item
    end
    
    loop For each request
        Scraper->>Engine: crawl(request)
    end
    
    Scraper->>Slot: finish_response()
    Scraper-->>Engine: deferred.callback() (release backpressure)
```

Sources: [scrapy/core/scraper.py:234-256](), [scrapy/core/scraper.py:263-303](), [scrapy/core/scraper.py:421-460]()

### enqueue_scrape Method

The `enqueue_scrape()` method [scrapy/core/scraper.py:234-256]() is the entry point for response processing:

1. **Queuing**: Adds `(result, request, deferred)` tuple to `Slot.queue` via `Slot.add_response_request()` [scrapy/core/scraper.py:246]().
2. **Size tracking**: Increments `active_size` by response body size (minimum `MIN_RESPONSE_SIZE` = 1024 bytes) [scrapy/core/scraper.py:81-85]().
3. **Backpressure**: Returns a `Deferred` that fires when processing completes [scrapy/core/scraper.py:79]().
4. **Triggering**: Calls `_scrape_next()` to start/continue processing [scrapy/core/scraper.py:255]().

Sources: [scrapy/core/scraper.py:75-85](), [scrapy/core/scraper.py:234-256]()

### _scrape_next Method

The `_scrape_next()` method [scrapy/core/scraper.py:257-261]() processes queued responses:

- Loops while `Slot.queue` is not empty and not in backout [scrapy/core/scraper.py:258]().
- For each queued item, schedules `_wait_for_processing()` as a coroutine using `_schedule_coro` [scrapy/core/scraper.py:260]().
- Multiple responses may be processed concurrently.

Sources: [scrapy/core/scraper.py:257-261](), [scrapy/utils/defer.py:38]()

### _scrape Method

The `_scrape()` method [scrapy/core/scraper.py:263-303]() handles the core processing logic:

**For Response objects:**
1. Calls `spidermw.scrape_response_async()` which invokes spider middleware chain [scrapy/core/scraper.py:274]().
2. Spider middleware processes input, calls callback, processes output.
3. Passes resulting iterable to `handle_spider_output_async()` [scrapy/core/scraper.py:278]().

**For Failure objects (download errors):**
1. Calls spider's errback directly via `call_spider_async()` [scrapy/core/scraper.py:292]().
2. Logs download error if not `IgnoreRequest` via `logformatter.download_error()` [scrapy/core/scraper.py:295]().
3. Passes resulting iterable to `handle_spider_output_async()` [scrapy/core/scraper.py:299]().

Sources: [scrapy/core/scraper.py:263-303](), [scrapy/core/scraper.py:324-366]()

## Spider Callback Execution

### call_spider_async Method

The `call_spider_async()` method [scrapy/core/scraper.py:324-366]() invokes spider callbacks or errbacks:

**For Response:**
- Determines callback: `response.request.callback` or `spider.parse` [scrapy/core/scraper.py:330-331]().
- Calls callback with `response` and `**request.cb_kwargs` [scrapy/core/scraper.py:341]().
- Warns on generators with return values via `warn_on_generator_with_return_value` [scrapy/core/scraper.py:345]().

**For Failure (errback):**
- Calls `request.errback(failure)` if defined [scrapy/core/scraper.py:354]().
- Otherwise, raises the exception [scrapy/core/scraper.py:356]().
- If errback returns `Failure`, raises it [scrapy/core/scraper.py:361]().

The method wraps the callback/errback result through `iterate_spider_output()` to normalize generators and async generators [scrapy/core/scraper.py:364]().

Sources: [scrapy/core/scraper.py:324-366](), [scrapy/utils/spider.py:45]()

### handle_spider_output_async Method

The `handle_spider_output_async()` method [scrapy/core/scraper.py:421-460]() processes items and requests yielded by callbacks:

```mermaid
flowchart TD
    Start["handle_spider_output_async()"]
    CheckType{"isinstance(result, AsyncIterator)?"}
    WrapAsync["Wrap with aiter_errback()"]
    WrapSync["Wrap with iter_errback()"]
    Parallel["Process in parallel (concurrent_items)"]
    ProcessItem["_process_spidermw_output_async()"]
    CheckOutput{"isinstance(output, Request)?"}
    CrawlReq["ExecutionEngine.crawl()"]
    ItemProc["start_itemproc_async()"]
    End["Done"]
    
    Start --> CheckType
    CheckType -->|Yes| WrapAsync
    CheckType -->|No| WrapSync
    WrapAsync --> Parallel
    WrapSync --> Parallel
    Parallel --> ProcessItem
    ProcessItem --> CheckOutput
    CheckOutput -->|Yes| CrawlReq
    CheckOutput -->|No| ItemProc
    CrawlReq --> End
    ItemProc --> End
```

Sources: [scrapy/core/scraper.py:421-460]()

Key aspects:
- Uses `iter_errback()` or `aiter_errback()` to catch iteration exceptions and call `handle_spider_error()` [scrapy/core/scraper.py:432-437]().
- Processes up to `concurrent_items` items in parallel (setting: `CONCURRENT_ITEMS`) [scrapy/core/scraper.py:446]().
- Uses `_parallel_asyncio` for asyncio-based parallel processing if available [scrapy/core/scraper.py:448]().
- Requests are sent back to `ExecutionEngine.crawl()` [scrapy/core/scraper.py:476]().
- Items go to `start_itemproc_async()` [scrapy/core/scraper.py:478]().

Sources: [scrapy/core/scraper.py:421-460](), [scrapy/core/scraper.py:472-486](), [scrapy/utils/asyncio.py:25]()

## Item Pipeline Processing

### start_itemproc_async Method

The `start_itemproc_async()` method [scrapy/core/scraper.py:502-541]() sends items through the pipeline:

### Item Processing Logic Space

This diagram maps the logical outcome of item processing to the internal signals and loggers used by the Scraper.

```mermaid
flowchart TD
    ItemProc["ItemPipelineManager.process_item_async()"]
    CheckEx{"Exception Type?"}
    Success["Success"]
    Dropped["scrapy.exceptions.DropItem"]
    Error["Other Exception"]
    
    ItemProc --> CheckEx
    CheckEx --> Success
    CheckEx --> Dropped
    CheckEx --> Error
    
    Success -->|"signals.item_scraped"| LogS["logformatter.scraped()"]
    Dropped -->|"signals.item_dropped"| LogD["logformatter.dropped()"]
    Error -->|"signals.item_error"| LogE["logformatter.item_error()"]
    
    LogS --> Final["slot.itemproc_size -= 1"]
    LogD --> Final
    LogE --> Final
```

Sources: [scrapy/core/scraper.py:502-541]()

The method:
1. Increments `slot.itemproc_size` to track concurrent item processing [scrapy/core/scraper.py:506]().
2. Calls `itemproc.process_item_async()` (or `process_item` with `maybe_deferred_to_future`) [scrapy/core/scraper.py:517-521]().
3. Handles three outcomes:
   - **Success**: Logs via `logformatter.scraped()`, sends `item_scraped` signal [scrapy/core/scraper.py:527-534]().
   - **`DropItem` exception**: Logs via `logformatter.dropped()`, sends `item_dropped` signal [scrapy/core/scraper.py:536-541]().
   - **Other exception**: Logs via `logformatter.item_error()`, sends `item_error` signal [scrapy/core/scraper.py:541]().
4. Always decrements `slot.itemproc_size` in a `finally` block [scrapy/core/scraper.py:541]().

Sources: [scrapy/core/scraper.py:502-541](), [scrapy/core/scraper.py:115-116]()

## Error Handling

### handle_spider_error Method

The `handle_spider_error()` method [scrapy/core/scraper.py:367-403]() handles exceptions from spider callbacks:

**For `CloseSpider` exception:**
- Schedules `crawler.engine.close_spider_async()` with the specified reason [scrapy/core/scraper.py:373]().
- Returns without further processing.

**For other exceptions:**
- Logs error via `logformatter.spider_error()` [scrapy/core/scraper.py:387]().
- Sends `spider_error` signal [scrapy/core/scraper.py:397]().
- Increments stats via `crawler.stats.inc_value` [scrapy/core/scraper.py:402]().

Sources: [scrapy/core/scraper.py:367-403]()

## Lifecycle Management

### Opening the Spider

The `open_spider_async()` method [scrapy/core/scraper.py:166-182]() initializes scraping:

1. Creates `Slot` instance with `max_active_size` from `SCRAPER_SLOT_MAX_ACTIVE_SIZE` [scrapy/core/scraper.py:171]().
2. Validates that `crawler.spider` is set [scrapy/core/scraper.py:172]().
3. Calls `itemproc.open_spider_async()` (or `open_spider` with `maybe_deferred_to_future`) [scrapy/core/scraper.py:177-181]().

Sources: [scrapy/core/scraper.py:166-182]()

### Closing the Spider

The `close_spider_async()` method [scrapy/core/scraper.py:183-211]() shuts down scraping:

1. Validates that `slot` is assigned [scrapy/core/scraper.py:196]().
2. Sets `slot.closing = Deferred()` to signal closure in progress [scrapy/core/scraper.py:199]().
3. Calls `_check_if_closing()` which fires the deferred when `slot.is_idle()` [scrapy/core/scraper.py:228-233]().
4. Waits for `slot.closing` to fire (all active processing complete) [scrapy/core/scraper.py:202]().
5. Calls `itemproc.close_spider_async()` (or `close_spider` with `maybe_deferred_to_future`) [scrapy/core/scraper.py:204-210]().

Sources: [scrapy/core/scraper.py:183-211](), [scrapy/core/scraper.py:228-233]()

## Concurrency and Backpressure

The `Scraper` enforces backpressure through the `Slot` class:

### Slot Size Tracking

| Metric | Purpose | Impact |
|--------|---------|---------|
| `active_size` | Sum of body sizes being processed | Triggers `needs_backout()` [scrapy/core/scraper.py:102]() |
| `itemproc_size` | Count of items in pipelines | Informational only [scrapy/core/scraper.py:72]() |
| `active` | Set of requests being processed | Used by `is_idle()` [scrapy/core/scraper.py:99]() |
| `queue` | Pending responses | Used by `is_idle()` [scrapy/core/scraper.py:99]() |

Sources: [scrapy/core/scraper.py:62-104]()

### Backout Conditions

The `needs_backout()` method [scrapy/core/scraper.py:102-103]() returns `True` when:

```python
self.active_size > self.max_active_size
```

When the scraper needs backout:
- `ExecutionEngine.needs_backout()` returns `True` [scrapy/core/engine.py:348]().
- Engine stops scheduling new requests from the scheduler.
- Existing requests continue processing.
- New requests can be scheduled once `active_size` drops.

Sources: [scrapy/core/scraper.py:102-103](), [scrapy/core/engine.py:338-351]()

### Idle Detection

The `is_idle()` method [scrapy/core/scraper.py:99-100]() returns `True` when:

```python
not (self.queue or self.active or self.itemproc_size)
```

This indicates no pending or in-progress scraping work, checked by `ExecutionEngine.spider_is_idle()` [scrapy/core/engine.py:423]().

Sources: [scrapy/core/scraper.py:99-100](), [scrapy/core/engine.py:419-428]()

## Configuration Settings

| Setting | Default | Purpose |
|---------|---------|---------|
| `CONCURRENT_ITEMS` | `100` | Max items processed concurrently through pipelines [scrapy/core/scraper.py:124]() |
| `SCRAPER_SLOT_MAX_ACTIVE_SIZE` | `5000000` (5 MB) | Max total size of responses being processed [scrapy/core/scraper.py:171]() |
| `ITEM_PROCESSOR` | `'scrapy.pipelines.ItemPipelineManager'` | Class for item processing [scrapy/core/scraper.py:112-115]() |

Sources: [scrapy/core/scraper.py:112-124](), [scrapy/core/scraper.py:171]()

## Integration Points

### With ExecutionEngine

- **`enqueue_scrape()`**: Called by engine's `_handle_downloader_output()` for each downloaded response [scrapy/core/engine.py:408]().
- **`open_spider_async()`**: Called during `engine.open_spider_async()` [scrapy/core/engine.py:549]().
- **`close_spider_async()`**: Called during `engine.close_spider_async()` [scrapy/core/engine.py:619]().
- **`slot.needs_backout()`**: Checked by `engine.needs_backout()` to pause scheduling [scrapy/core/engine.py:348]().

Sources: [scrapy/core/engine.py:338-677]()

### With SpiderMiddlewareManager

- **`scrape_response_async()`**: Processes responses through spider middleware chain [scrapy/core/scraper.py:274]().
- **`SpiderMiddlewareManager.from_crawler()`**: Scraper initializes the middleware manager using this factory [scrapy/core/scraper.py:109]().

Sources: [scrapy/core/scraper.py:109-111](), [scrapy/core/scraper.py:274-276](), [scrapy/core/spidermw.py:48-144]()

### With ItemPipelineManager

- **`open_spider_async()`**: Called during scraper initialization [scrapy/core/scraper.py:177]().
- **`close_spider_async()`**: Called during scraper shutdown [scrapy/core/scraper.py:204]().
- **`process_item_async()`**: Called for each extracted item [scrapy/core/scraper.py:517]().

Sources: [scrapy/core/scraper.py:112-116](), [scrapy/core/scraper.py:176-181](), [scrapy/core/scraper.py:204-210](), [scrapy/core/scraper.py:516-521]()

## Async Migration

The `Scraper` class has been migrated from Twisted `Deferred`-based APIs to `async`/`await`:

| Deprecated Method | Replacement | Version |
|-------------------|-------------|---------|
| `open_spider(spider)` | `open_spider_async()` | 2.14 [scrapy/core/scraper.py:156]() |
| `close_spider(spider)` | `close_spider_async()` | 2.14 [scrapy/core/scraper.py:183]() |
| `call_spider(result, request, spider)` | `call_spider_async(result, request)` | 2.13 [scrapy/core/scraper.py:314]() |
| `handle_spider_output(result, request, response, spider)` | `handle_spider_output_async(result, request, response)` | 2.13 [scrapy/core/scraper.py:405]() |
| `start_itemproc(item, response)` | `start_itemproc_async(item, response)` | 2.14 [scrapy/core/scraper.py:487]() |

The deprecated methods now emit `ScrapyDeprecationWarning` and delegate to their `async` equivalents using `deferred_from_coro`.

Sources: [scrapy/core/scraper.py:156-165](), [scrapy/core/scraper.py:183-190](), [scrapy/core/scraper.py:314-323](), [scrapy/core/scraper.py:405-420](), [scrapy/core/scraper.py:487-500]()

---

# Page: Scheduler and Request Queue

# Scheduler and Request Queue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/jobs.rst](docs/topics/jobs.rst)
- [scrapy/core/scheduler.py](scrapy/core/scheduler.py)
- [scrapy/pqueues.py](scrapy/pqueues.py)
- [scrapy/squeues.py](scrapy/squeues.py)
- [scrapy/utils/serialize.py](scrapy/utils/serialize.py)
- [tests/mocks/dummydbm.py](tests/mocks/dummydbm.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_spiderstate.py](tests/test_spiderstate.py)
- [tests/test_squeues.py](tests/test_squeues.py)
- [tests/test_squeues_request.py](tests/test_squeues_request.py)
- [tests/test_stats.py](tests/test_stats.py)
- [tests/test_utils_serialize.py](tests/test_utils_serialize.py)

</details>



## Purpose and Scope

This document covers Scrapy's scheduler component and request queue system, which manages the ordering, priority, and deduplication of requests waiting to be downloaded. The scheduler sits between the engine and the downloader, determining which request should be processed next based on priority, persistence settings, and queue structures.

For information about the `ExecutionEngine` that coordinates the scheduler with other components, see [4.1](). For details on request fingerprinting and deduplication algorithms, see [5.5](). For download slot management and concurrency control in the Downloader, see [4.3]().

Sources: [scrapy/core/scheduler.py:52-126](), [docs/topics/jobs.rst:7-38]()

---

## Overview

The scheduler is responsible for:

- **Queuing requests** received from the engine, originally sourced from spiders or middlewares [scrapy/core/scheduler.py:56-64]().
- **Prioritizing requests** using configurable priority queue implementations (`SCHEDULER_PRIORITY_QUEUE`) that sort requests by `Request.priority` [scrapy/core/scheduler.py:130-132]().
- **Deduplicating requests** using an instance of `DUPEFILTER_CLASS` to avoid re-crawling duplicate URLs [scrapy/core/scheduler.py:148-149]().
- **Persisting state** to disk when `JOBDIR` is configured, enabling pause/resume functionality via disk-based priority queues and seen fingerprints [scrapy/core/scheduler.py:134-138](), [docs/topics/jobs.rst:7-16]().
- **Managing separate queues** for initial start requests (`is_start_request`) versus follow-up requests to ensure specific start-request ordering [scrapy/core/scheduler.py:145-147](), [scrapy/pqueues.py:178-186]().

The default scheduler implementation is `scrapy.core.scheduler.Scheduler` [scrapy/core/scheduler.py:127]().

Sources: [scrapy/core/scheduler.py:52-175](), [scrapy/pqueues.py:54-138]()

---

## Scheduler in the Engine Architecture

The following diagram maps the high-level scheduler components to their corresponding code entities in the codebase, bridging natural language concepts to concrete code entities.

**Diagram: Scheduler Component Mapping**
```mermaid
graph TB
    subgraph "ExecutionEngine_Space"
        Engine["ExecutionEngine"]
        Slot["_Slot"]
    end
    
    subgraph "Scheduler_Logic_Space"
        Scheduler["Scheduler"]
        PQueue["ScrapyPriorityQueue"]
        DupeFilter["BaseDupeFilter"]
    end
    
    subgraph "Storage_Queue_Space"
        MemQ["LifoMemoryQueue"]
        DiskQ["PickleLifoDiskQueue"]
        StartMemQ["FifoMemoryQueue"]
        StartDiskQ["PickleFifoDiskQueue"]
    end
    
    Engine -->|"manages"| Slot
    Slot -->|"owns"| Scheduler
    
    Scheduler -->|"enqueues_to"| PQueue
    Scheduler -->|"filters_via"| DupeFilter
    
    PQueue -->|"wraps"| MemQ
    PQueue -->|"wraps"| DiskQ
    
    Scheduler -.->|"special_handling"| StartMemQ
    Scheduler -.->|"special_handling"| StartDiskQ
```
Sources: [scrapy/core/scheduler.py:127-175](), [scrapy/pqueues.py:54-138](), [scrapy/squeues.py:191-195]()

---

## Request Scheduling Flow

### Enqueueing Requests

The engine calls `enqueue_request` to submit a request to the scheduler [scrapy/core/scheduler.py:101-112](). The scheduler typically delegates the uniqueness check to the configured `BaseDupeFilter` instance [scrapy/core/scheduler.py:109-110]().

**Diagram: Request Enqueue Logic**
```mermaid
sequenceDiagram
    participant Engine as "ExecutionEngine"
    participant Scheduler as "Scheduler"
    participant DF as "BaseDupeFilter"
    participant PQ as "ScrapyPriorityQueue"
    
    Engine->>Scheduler: "enqueue_request(request)"
    Scheduler->>DF: "request_seen(request)"
    
    alt "is duplicate"
        DF-->>Scheduler: "True"
        Scheduler-->>Engine: "False (Request Dropped)"
    else "is new"
        DF-->>Scheduler: "False"
        Scheduler->>PQ: "push(request)"
        PQ->>PQ: "priority(request)"
        Scheduler-->>Engine: "True"
    end
```
Sources: [scrapy/core/scheduler.py:101-112](), [scrapy/pqueues.py:176-190]()

If `enqueue_request` returns `False`, the engine fires a `request_dropped` signal and does not make further attempts to schedule the request [scrapy/core/scheduler.py:106-108](). The default scheduler returns `False` specifically when the request is rejected by the dupefilter [scrapy/core/scheduler.py:109-111]().

Sources: [scrapy/core/scheduler.py:101-112](), [scrapy/pqueues.py:176-190]()

### Retrieving Requests

The engine calls `next_request` to pull the next request ready for download [scrapy/core/scheduler.py:115-125]().

- Returning `None` implies that no request from the scheduler is ready in the current reactor cycle [scrapy/core/scheduler.py:117-121]().
- The engine continues calling `next_request` until `has_pending_requests()` returns `False` [scrapy/core/scheduler.py:121-123]().

Sources: [scrapy/core/scheduler.py:115-125]()

---

## BaseScheduler Interface

The scheduler must satisfy the interface defined by `BaseSchedulerMeta` and implemented via `BaseScheduler` [scrapy/core/scheduler.py:33-125]().

| Method | Description | Implementation Detail |
| :--- | :--- | :--- |
| `from_crawler(crawler)` | Factory method for instantiation | [scrapy/core/scheduler.py:68-73]() |
| `open(spider)` | Initialization on spider start | [scrapy/core/scheduler.py:75-82]() |
| `close(reason)` | Cleanup on spider close | [scrapy/core/scheduler.py:84-91]() |
| `has_pending_requests()` | Check for enqueued requests | [scrapy/core/scheduler.py:93-98]() |
| `enqueue_request(request)` | Process engine-received request | [scrapy/core/scheduler.py:101-112]() |
| `next_request()` | Return next request or `None` | [scrapy/core/scheduler.py:115-125]() |

Sources: [scrapy/core/scheduler.py:33-125]()

---

## Queue Architecture

### Priority Queue System

Requests are stored into priority queues (`SCHEDULER_PRIORITY_QUEUE`) that sort requests by `Request.priority` [scrapy/core/scheduler.py:130-132]().

- **Memory vs Disk**: By default, memory-based priority queues (`SCHEDULER_MEMORY_QUEUE`) are used for all requests [scrapy/core/scheduler.py:134](). When using `JOBDIR`, disk-based priority queues (`SCHEDULER_DISK_QUEUE`) are also created, and only unserializable requests remain in memory [scrapy/core/scheduler.py:134-137](). For a given priority value, requests in memory take precedence over requests on disk [scrapy/core/scheduler.py:137-138]().
- **Internal Queues**: Each priority queue stores requests in separate internal queues (one per priority value) [scrapy/pqueues.py:54-57](). Lower numeric integer values represent higher priorities [scrapy/pqueues.py:72-73]().
- **LIFO vs FIFO**: Default settings use LIFO queues (`PickleLifoDiskQueue` / `LifoMemoryQueue`), leading to Depth-First Search (DFS) crawl order [scrapy/core/scheduler.py:156-164](), [tests/test_scheduler.py:34-35]().

### Start Request Handling

Start requests are handled distinctly to ensure proper initialization ordering [scrapy/core/scheduler.py:145-147]().

- **Ordering**: Start requests are yielded from `Spider.start_requests` and sent in the order they are produced [scrapy/core/scheduler.py:171-172]().
- **Queue Separation**: Start requests are stored in separate internal queues identified by an `s` suffix in their storage key path (e.g., `-1s`) [scrapy/pqueues.py:92-101]().
- **Precedence**: Other follow-up requests take precedence over start requests given the same priority value [scrapy/core/scheduler.py:173-174]().

Sources: [scrapy/core/scheduler.py:127-174](), [scrapy/pqueues.py:54-111]()

---

## Request Deduplication

Deduplication relies on generating a unique fingerprint for each request to avoid redundant processing [docs/topics/jobs.rst:13-15]().

- **Storage**: Fingerprints are tracked by an instance of `DUPEFILTER_CLASS` (typically `RFPDupeFilter`) [scrapy/core/scheduler.py:148-149]().
- **Persistence**: When `JOBDIR` is active, seen fingerprints are persisted on disk in a file named `requests.seen` [docs/topics/jobs.rst:172-173]().
- **Validation**: The scheduler calls the dupefilter during `enqueue_request` to check if a request has already been seen [scrapy/core/scheduler.py:109-110]().

Sources: [scrapy/core/scheduler.py:109-110](), [docs/topics/jobs.rst:13-15](), [docs/topics/jobs.rst:172-173]()

---

## Job Persistence with JOBDIR

The `JOBDIR` setting enables persistence support, allowing crawls to be paused and cleanly resumed [docs/topics/jobs.rst:7-13]().

### Directory Contents

The job directory stores all required state files for a single job run [docs/topics/jobs.rst:27-29]() structured as follows:

| File/Directory | Component | Description |
| :--- | :--- | :--- |
| `requests.queue/` | `Scheduler` | Contains serialized pending request queues and `active.json` [docs/topics/jobs.rst:177-182]() |
| `requests.seen` | `RFPDupeFilter` | Contains persisted request fingerprints [docs/topics/jobs.rst:172-173]() |
| `spider.state` | `SpiderState` extension | Serialized `spider.state` dictionary [docs/topics/jobs.rst:173](), [docs/topics/jobs.rst:194-195]() |

Sources: [docs/topics/jobs.rst:151-193]()

### Serialization

For persistence to work correctly, `Request` objects must be serializable with `pickle`, except for callbacks and errbacks which must be methods of the running `Spider` class [docs/topics/jobs.rst:129-133]().

- **Pickle and Marshal**: Scrapy provides disk queues using `pickle` or `marshal` (e.g., `_PickleFifoSerializationDiskQueue`, `_MarshalFifoSerializationDiskQueue`) [scrapy/squeues.py:149-168]().
- **Request Dictionaries**: `ScrapyRequestQueue` converts `Request` objects to dictionaries using `request.to_dict()` prior to queue insertion [scrapy/squeues.py:74-90]().
- **Non-serializable Objects**: Objects that cannot be pickled (such as local `lambda` functions or `Selector` instances) raise a `ValueError` when pushed to a disk queue [tests/test_squeues.py:71-84](), [docs/topics/jobs.rst:135-136]().

### Spider State Management

The `SpiderState` extension manages the persistence of the `spider.state` dictionary across batches and pause/resume cycles [docs/topics/jobs.rst:77-84]().

- **Lifecycle**: It connects to spider lifecycle signals to load state upon startup and save it upon shutdown using `pickle`.
- **File Location**: State is stored in the `spider.state` file inside the directory specified by `JOBDIR` [docs/topics/jobs.rst:173]().

Sources: [docs/topics/jobs.rst:77-193](), [scrapy/squeues.py:74-111](), [tests/test_squeues.py:63-84]()

---

# Page: Asynchronous Operations

# Asynchronous Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/asyncio.rst](docs/topics/asyncio.rst)
- [docs/topics/coroutines.rst](docs/topics/coroutines.rst)
- [scrapy/utils/asyncgen.py](scrapy/utils/asyncgen.py)
- [scrapy/utils/asyncio.py](scrapy/utils/asyncio.py)
- [scrapy/utils/defer.py](scrapy/utils/defer.py)
- [scrapy/utils/iterators.py](scrapy/utils/iterators.py)
- [scrapy/utils/python.py](scrapy/utils/python.py)
- [scrapy/utils/reactor.py](scrapy/utils/reactor.py)
- [scrapy/utils/reactorless.py](scrapy/utils/reactorless.py)
- [tests/AsyncCrawlerProcess/asyncio_enabled_no_reactor.py](tests/AsyncCrawlerProcess/asyncio_enabled_no_reactor.py)
- [tests/AsyncCrawlerProcess/asyncio_enabled_reactor.py](tests/AsyncCrawlerProcess/asyncio_enabled_reactor.py)
- [tests/CrawlerProcess/asyncio_enabled_no_reactor.py](tests/CrawlerProcess/asyncio_enabled_no_reactor.py)
- [tests/CrawlerProcess/asyncio_enabled_reactor.py](tests/CrawlerProcess/asyncio_enabled_reactor.py)
- [tests/test_utils_asyncgen.py](tests/test_utils_asyncgen.py)
- [tests/test_utils_asyncio.py](tests/test_utils_asyncio.py)
- [tests/test_utils_defer.py](tests/test_utils_defer.py)
- [tests/test_utils_iterators.py](tests/test_utils_iterators.py)
- [tests/test_utils_python.py](tests/test_utils_python.py)
- [tests/test_utils_reactor.py](tests/test_utils_reactor.py)
- [tests/test_utils_reactorless.py](tests/test_utils_reactorless.py)

</details>



## Purpose and Scope

This page details Scrapy's asynchronous execution architecture, covering the integration between Twisted reactors and Python's native `asyncio`, coroutine support across various core components and user-defined hooks, bridge utilities for interoperability between Twisted `Deferred` objects and `asyncio` futures, and specialized asynchronous utility classes.

For the execution engine's role in coordinating component loops, see [scrapy/core/engine.py:1-50]() (or [Execution Engine]()). For process and runner management, see [scrapy/crawler.py:1-50]() (or [Crawler and CrawlerProcess]()).

Sources: [docs/topics/asyncio.rst:7-13](), [scrapy/utils/defer.py:1-30]()

---

## Reactor Architecture and Integration

Scrapy is built on top of [Twisted](https://twistedmatrix.com/), executing I/O operations on an event loop known as a **reactor**. By default, Scrapy configures Twisted's `AsyncioSelectorReactor`, which integrates directly with Python's native `asyncio` event loop [docs/topics/asyncio.rst:24-27]().

When the asyncio reactor is active:
- Twisted `Deferred` callbacks and Python `async def` coroutines run on the same underlying `asyncio` event loop [docs/topics/asyncio.rst:7-10]().
- Standard `asyncio` primitives and third-party libraries (e.g., `asyncio.sleep`, `aiohttp`) can be used directly inside Scrapy coroutines [docs/topics/asyncio.rst:7-10]().

Scrapy also supports running without a Twisted reactor by setting `TWISTED_REACTOR_ENABLED=False`, enabling direct usage of the asyncio event loop [docs/topics/asyncio.rst:159-162]().

Title: "Reactor and Engine Integration"
```mermaid
sequenceDiagram
    participant CP as "CrawlerProcess"
    participant IR as "install_reactor()"
    participant ASR as "AsyncioSelectorReactor"
    participant AEL as "AbstractEventLoop"
    participant EE as "ExecutionEngine"

    CP->>IR: "install_reactor()"
    IR->>ASR: "asyncioreactor.install()"
    ASR->>AEL: "set_asyncio_event_loop()"
    CP->>ASR: "reactor.run()"
    ASR->>EE: "drives asynchronous operations"
    EE->>AEL: "awaits coroutines and futures"
```

Sources: [docs/topics/asyncio.rst:7-27](), [docs/topics/asyncio.rst:159-162](), [scrapy/utils/reactor.py:115-138](), [scrapy/utils/reactor.py:144-174]()

---

## Reactor Settings

Reactor settings dictate how the event loop is initialized and are consumed at startup.

| Setting | Default | Description |
|---|---|---|
| `TWISTED_REACTOR` | `"twisted.internet.asyncioreactor.AsyncioSelectorReactor"` | Import path of the Twisted reactor class [docs/topics/asyncio.rst:24-27]() |
| `ASYNCIO_EVENT_LOOP` | `None` | Import path of an `asyncio.AbstractEventLoop` subclass [scrapy/utils/reactor.py:144-174]() |
| `TWISTED_REACTOR_ENABLED` | `True` | If `False`, uses the asyncio loop directly without a Twisted reactor [docs/topics/asyncio.rst:159-162]() |

When using `AsyncioSelectorReactor` on Windows, Scrapy explicitly configures `asyncio.WindowsSelectorEventLoopPolicy` [scrapy/utils/reactor.py:99-113]().

Sources: [docs/topics/asyncio.rst:24-27](), [docs/topics/asyncio.rst:159-162](), [scrapy/utils/reactor.py:99-113](), [scrapy/utils/reactor.py:144-174]()

---

## Coroutine Support in User Code

Scrapy natively supports `async def` and asynchronous generator syntax (`async def` with `yield`) across multiple architectural touchpoints.

| Extension Point | Component / Interface | Method | Execution Model |
|---|---|---|---|
| Spider Start | `Spider` | `start()` | Asynchronous generator [docs/topics/coroutines.rst:19-22]() |
| Spider Callback | `Spider` | Callback methods | Coroutine function [docs/topics/coroutines.rst:24-26]() |
| Item Pipeline | `ItemPipeline` | `process_item()` | Coroutine function [docs/topics/coroutines.rst:28-30]() |
| Downloader Middleware | `DownloaderMiddleware` | `process_request()`, `process_response()`, `process_exception()` | Coroutine function [docs/topics/coroutines.rst:31-37]() |
| Spider Middleware Output | `SpiderMiddleware` | `process_spider_output()` | Asynchronous generator [docs/topics/coroutines.rst:39-43]() |
| Spider Middleware Start | `SpiderMiddleware` | `process_start()` | Asynchronous generator [docs/topics/coroutines.rst:45-49]() |
| Signal Handlers | `SignalManager` | Connected handlers | Supports `Deferred` or `awaitable` [docs/topics/coroutines.rst:51-51]() |
| Download Handlers | `DownloadHandler` | Handler methods | Coroutine function [docs/topics/coroutines.rst:53-55]() |

Title: "Async Extension Point Map"
```mermaid
flowchart TD
    subgraph Spider["Spider Components"]
        S1["Spider.start()"]
        S2["Spider callbacks"]
    end
    subgraph Pipelines["Pipelines and Middlewares"]
        P1["ItemPipeline.process_item()"]
        DM1["DownloaderMiddleware.process_request()"]
        SM1["SpiderMiddleware.process_spider_output()"]
    end
    subgraph Core["Core Handlers"]
        DH1["DownloadHandler"]
    end
    S1 & S2 & P1 & DM1 & SM1 & DH1 --> EE["ExecutionEngine"]
```

Sources: [docs/topics/coroutines.rst:13-56](), [scrapy/core/spidermw.py:75-180](), [scrapy/core/downloader/middleware.py:73-88]()

---

## Deferred-to-Coroutine and Coroutine-to-Deferred Bridges

To facilitate integration between legacy Twisted-based APIs and modern `asyncio` coroutines, Scrapy provides conversion utilities in `scrapy.utils.defer` [docs/topics/asyncio.rst:83-91]().

### Bridge Functions

- `maybe_deferred_to_future(d)`: Converts a Twisted `Deferred` instance into an `asyncio.Future` [docs/topics/asyncio.rst:83-91]().
- `deferred_to_future(d)`: Specialized conversion assuming the `AsyncioSelectorReactor` is active [docs/topics/asyncio.rst:83-91]().
- `deferred_from_coro(coro)`: Wraps a coroutine into a Twisted `Deferred` [docs/topics/asyncio.rst:103-108]().
- `deferred_f_from_coro_f(f)`: Wraps a coroutine function into a function returning a `Deferred` [docs/topics/asyncio.rst:103-108]().
- `ensure_awaitable(obj)`: Normalizes an arbitrary object (Deferred, coroutine, or future) into an awaitable [docs/topics/asyncio.rst:109-112]().

Title: "Async Bridge Utilities"
```mermaid
flowchart LR
    D["Deferred"] -->|"maybe_deferred_to_future()"| F["Future"]
    C["coroutine"] -->|"deferred_from_coro()"| D2["Deferred"]
    U["MixedObject"] -->|"ensure_awaitable()"| A["Awaitable"]
```

Sources: [docs/topics/asyncio.rst:83-112](), [scrapy/utils/defer.py:1-30]()

---

## Asynchronous Utilities and Helpers

Scrapy includes helper classes and routines for asynchronous iteration, concurrency control, and scheduling tasks across reactor loops.

### Concurrency and Iterables
- `parallel(iterable, count, callable)`: Executes a callable over items in an iterable in parallel using Twisted `Cooperator` [scrapy/utils/defer.py:181-196]().
- `_parallel_asyncio(iterable, count, callable_)`: Internal asyncio-native parallel worker queue implementation [scrapy/utils/asyncio.py:112-148]().
- `_AsyncCooperatorAdapter`: Adapts an async iterator into an iterator compatible with Twisted's `Cooperator` [scrapy/utils/defer.py:198-203]().

### Periodic Execution and Reactor Hooks
- `AsyncioLoopingCall`: An asyncio-based equivalent of Twisted's `LoopingCall` for executing periodic tasks [scrapy/utils/asyncio.py:150-191]().
- `CallLaterOnce`: Schedules a function execution for the next reactor loop cycle, preventing duplicate scheduling [scrapy/utils/reactor.py:51-84]().
- `_process_pending_io()`: Yields execution control to allow the event loop to process active file descriptor readers and writers [scrapy/utils/defer.py:90-99]().
- `is_asyncio_available()`: Detects whether an active asyncio event loop or compatible asyncio reactor is running [scrapy/utils/asyncio.py:48-98]().

Sources: [scrapy/utils/defer.py:90-203](), [scrapy/utils/asyncio.py:48-191](), [scrapy/utils/reactor.py:51-84]()

---

# Page: Request and Response

# Request and Response

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/http/__init__.py](scrapy/http/__init__.py)
- [scrapy/http/request/__init__.py](scrapy/http/request/__init__.py)
- [scrapy/http/request/form.py](scrapy/http/request/form.py)
- [scrapy/http/request/json_request.py](scrapy/http/request/json_request.py)
- [scrapy/http/response/__init__.py](scrapy/http/response/__init__.py)
- [scrapy/http/response/text.py](scrapy/http/response/text.py)
- [tests/test_http_request.py](tests/test_http_request.py)
- [tests/test_http_response.py](tests/test_http_response.py)

</details>



The `Request` and `Response` classes are the core HTTP abstractions in Scrapy. These objects represent HTTP requests to be performed and HTTP responses received, flowing through the entire request-response lifecycle managed by the `ExecutionEngine`. Requests are generated by spiders, processed by middleware, queued by the scheduler, and executed by download handlers. Responses travel the reverse path back to spiders for data extraction.

For information about how requests are fingerprinted and deduplicated, see [Request Fingerprinting and Deduplication](#5.5). For details on download handlers that execute requests, see [Download Handlers](#5.3).

## Request-Response Flow Overview

The following diagram illustrates how `Request` and `Response` objects flow through Scrapy's architecture, bridging the natural language flow to the internal code methods that handle them.

### Diagram: Request and Response Flow Architecture
```mermaid
graph TB
    Spider["Spider<br/>(scrapy.spiders.Spider)"]
    SpiderMW["SpiderMiddleware<br/>process_spider_output()"]
    Engine["ExecutionEngine<br/>_handle_downloader_output()"]
    Scheduler["Scheduler<br/>enqueue_request()"]
    Downloader["Downloader<br/>_download()"]
    DLHandlers["DownloadHandlers<br/>download_request()"]
    DLMW["DownloaderMiddleware<br/>process_request()/process_response()"]
    
    Spider -->|"yield Request"| SpiderMW
    SpiderMW -->|"Request objects"| Engine
    Engine -->|"enqueue_request()"| Scheduler
    Scheduler -->|"next_request()"| Engine
    Engine -->|"download()"| Downloader
    Downloader -->|"process_request()"| DLMW
    DLMW -->|"modified Request"| DLHandlers
    DLHandlers -->|"Response"| DLMW
    DLMW -->|"Response"| Downloader
    Downloader -->|"Response"| Engine
    Engine -->|"Response"| SpiderMW
    SpiderMW -->|"process_spider_input()"| Spider
    Spider -->|"parse(response)"| SpiderMW
```

Sources: [scrapy/http/request/__init__.py:1-43](), [scrapy/http/response/__init__.py:1-35](), [scrapy/http/request/form.py:1-6]()

## Request Class Hierarchy

Scrapy provides several request classes for different use cases, defined primarily in `scrapy.http.request`. The hierarchy below maps the specialized request types to their shared base implementation.

### Diagram: Request Class Hierarchy
```mermaid
classDiagram
    class Request {
        +str _url
        +str method
        +Headers _headers
        +bytes _body
        +dict _meta
        +callback
        +errback
        +int priority
        +bool dont_filter
        +dict _cb_kwargs
        +copy()
        +replace()
    }
    
    class FormRequest {
        +formdata
        +from_response()
    }
    
    class JsonRequest {
        +dict _dumps_kwargs
        +replace()
    }
    
    class XmlRpcRequest {
        +__init__(url, params)
    }
    
    Request <|-- FormRequest
    Request <|-- JsonRequest
    Request <|-- XmlRpcRequest
```

Sources: [scrapy/http/request/__init__.py:85-121](), [scrapy/http/request/form.py:40-102](), [scrapy/http/request/json_request.py:22-32]()

### Request Base Class

The `Request` class is defined in [scrapy/http/request/__init__.py:85-121]() and represents an HTTP request:

| Attribute | Type | Description |
|-----------|------|-------------|
| `url` | `str` | URL of this request [scrapy/http/request/__init__.py:119-119]() |
| `method` | `str` | HTTP method (GET, POST, etc.) [scrapy/http/request/__init__.py:144-144]() |
| `headers` | `Headers` | HTTP headers [scrapy/http/request/__init__.py:209-211]() |
| `body` | `bytes` | Request body as bytes [scrapy/http/request/__init__.py:112-112]() |
| `meta` | `dict` | Metadata for components and spiders [scrapy/http/request/__init__.py:145-145]() |
| `callback` | `Callable` | Function to parse the response [scrapy/http/request/__init__.py:197-197]() |
| `errback` | `Callable` | Function to handle exceptions [scrapy/http/request/__init__.py:206-206]() |
| `priority` | `int` | Priority value for the scheduler [scrapy/http/request/__init__.py:160-160]() |
| `dont_filter` | `bool` | Whether the request should be filtered by the scheduler [scrapy/http/request/__init__.py:213-213]() |
| `cb_kwargs` | `dict` | Keyword arguments for the callback [scrapy/http/request/__init__.py:113-113]() |

Special callbacks like `NO_CALLBACK` can be used to indicate that a request is not intended for spider callbacks [scrapy/http/request/__init__.py:61-82]().

Sources: [scrapy/http/request/__init__.py:85-253](), [tests/test_http_request.py:12-14]()

#### Request URL Handling

The `url` attribute undergoes validation during initialization. URLs are validated and handled via request initialization parameters [scrapy/http/request/__init__.py:146-147]().

Sources: [scrapy/http/request/__init__.py:146-147]()

### FormRequest

The `FormRequest` class ([scrapy/http/request/form.py:40-102]()) simplifies form submission. It defaults to `POST` if `formdata` is provided [scrapy/http/request/form.py:97-98](). The `from_response()` class method extracts form data from a `TextResponse` [scrapy/http/request/form.py:116-151](). Note that `from_response()` is deprecated in favor of the `form2request` library [scrapy/http/request/form.py:129-134]().

For detailed attributes and methods, see [Request Types](#5.1).

Sources: [scrapy/http/request/form.py:40-151](), [scrapy/http/request/form.py:173-184]()

### JsonRequest and XmlRpcRequest

`JsonRequest` handles JSON-encoded requests, setting appropriate headers and serializing JSON payloads [scrapy/http/request/json_request.py:22-51](). `XmlRpcRequest` handles the XML-RPC protocol, defaulting to `POST` and setting `Content-Type: text/xml` [tests/test_http_request.py:16-19](). It uses `xmlrpc.client` to dump parameters into the request body [tests/test_http_request.py:22-26]().

For detailed attributes and methods, see [Request Types](#5.1).

Sources: [scrapy/http/request/json_request.py:22-51](), [tests/test_http_request.py:16-26]()

## Response Class Hierarchy

Response classes provide functionality for handling received data and integrating with selectors for data extraction.

### Diagram: Response Class Hierarchy
```mermaid
classDiagram
    class Response {
        +str url
        +int status
        +Headers headers
        +bytes body
        +Request request
        +list flags
        +copy()
        +replace()
        +urljoin()
    }
    
    class TextResponse {
        +str encoding
        +str text
        +Selector selector
        +xpath()
        +css()
        +jmespath()
        +json()
    }

    class HtmlResponse {
    }

    class XmlResponse {
    }

    Response <|-- TextResponse
    TextResponse <|-- HtmlResponse
    TextResponse <|-- XmlResponse
```

Sources: [scrapy/http/response/__init__.py:35-53](), [scrapy/http/response/text.py:42-52]()

### Response Base Class

The `Response` class ([scrapy/http/response/__init__.py:35-83]()) represents an HTTP response:

| Attribute | Type | Description |
|-----------|------|-------------|
| `url` | `str` | Response URL [scrapy/http/response/__init__.py:117-117]() |
| `status` | `int` | HTTP status code [scrapy/http/response/__init__.py:87-87]() |
| `headers` | `Headers` | HTTP response headers [scrapy/http/response/__init__.py:144-148]() |
| `body` | `bytes` | Raw response body [scrapy/http/response/__init__.py:128-129]() |
| `request` | `Request` | The request that generated this response [scrapy/http/response/__init__.py:90-90]() |
| `flags` | `list` | Response flags [scrapy/http/response/__init__.py:163-167]() |
| `ip_address` | `IPAddress` | Server IP address [scrapy/http/response/__init__.py:93-93]() |

Sources: [scrapy/http/response/__init__.py:35-168](), [tests/test_http_response.py:3-8]()

### TextResponse

The `TextResponse` class ([scrapy/http/response/text.py:42-60]()) adds encoding handling and selector integration.

#### Encoding Detection

`TextResponse` detects encoding through BOM, HTTP headers, or body content declarations [scrapy/http/response/text.py:78-84](). The `encoding` property returns the resolved encoding [scrapy/http/response/text.py:75-76]().

Sources: [scrapy/http/response/text.py:75-145]()

#### Selector Integration

`TextResponse` provides shortcuts for data extraction using `parsel`:
- `xpath(query)`: Executes XPath queries [scrapy/http/response/text.py:175-176]()
- `css(query)`: Executes CSS queries [scrapy/http/response/text.py:177-178]()
- `jmespath(query)`: Executes JMESPath queries [scrapy/http/response/text.py:167-173]()
- `json()`: Deserializes the body as JSON [scrapy/http/response/text.py:86-102]().

For details on response types, encoding detection, and selector integration, see [Response Types](#5.2).

Sources: [scrapy/http/response/text.py:86-178]()

## Request/Response Transformation

Both classes are designed to be replaced rather than modified in-place:
- `Request.replace()`: Returns a new Request with updated attributes [scrapy/http/request/__init__.py:106-108]()
- `Response.replace()`: Returns a new Response with updated attributes [scrapy/http/response/__init__.py:187-195]()

The `follow()` method on `Response` [scrapy/http/response/__init__.py:227-230]() and `TextResponse` [scrapy/http/response/text.py:180-202]() allows creating new requests based on relative URLs or selectors.

Sources: [scrapy/http/response/__init__.py:187-230](), [scrapy/http/response/text.py:180-202]()

## Child Pages
- [Request Types](#5.1) — Cover Request, FormRequest, JsonRequest, XmlRpcRequest, and their attributes and methods.
- [Response Types](#5.2) — Document Response, TextResponse, HtmlResponse, XmlResponse, encoding detection, response type mapping, and selector integration.
- [Download Handlers](#5.3) — Explain the download handler architecture, HTTP11DownloadHandler, HTTP/2, httpx, aiohttp, and protocol-specific handlers (S3, FTP, file, data).
- [SSL/TLS and Proxy Configuration](#5.4) — Document HTTPS handling, proxy support (HTTP/HTTPS proxies, CONNECT tunneling), and TLS context factories.
- [Request Fingerprinting and Deduplication](#5.5) — Explain request fingerprinting, duplicate filtering, and the RFPDupeFilter.
- [Link Extraction and URL Handling](#5.6) — Document LinkExtractor, LxmlLinkExtractor, filtering rules, Link objects, and URL utilities.

---

# Page: Request Types

# Request Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/http/__init__.py](scrapy/http/__init__.py)
- [scrapy/http/request/__init__.py](scrapy/http/request/__init__.py)
- [scrapy/http/request/form.py](scrapy/http/request/form.py)
- [scrapy/http/request/json_request.py](scrapy/http/request/json_request.py)
- [scrapy/http/request/rpc.py](scrapy/http/request/rpc.py)
- [scrapy/http/response/__init__.py](scrapy/http/response/__init__.py)
- [scrapy/http/response/html.py](scrapy/http/response/html.py)
- [scrapy/http/response/text.py](scrapy/http/response/text.py)
- [scrapy/http/response/xml.py](scrapy/http/response/xml.py)
- [tests/test_http_headers.py](tests/test_http_headers.py)
- [tests/test_http_request.py](tests/test_http_request.py)
- [tests/test_http_request_form.py](tests/test_http_request_form.py)
- [tests/test_http_response.py](tests/test_http_response.py)
- [tests/test_http_response_text.py](tests/test_http_response_text.py)
- [tests/test_request_dict.py](tests/test_request_dict.py)
- [tests/test_request_left.py](tests/test_request_left.py)

</details>



This page covers the different request classes available in `scrapy.http` for managing and issuing HTTP requests within spiders and core components. These classes provide specialized functionality for common interaction patterns such as form submissions, JSON APIs, and XML-RPC services.

---

## Core Request Class (`Request`)

The `Request` class is the foundational implementation for all HTTP requests in Scrapy. It represents an outgoing request generated by a `Spider` and processed by the `Downloader` to yield a `Response` [scrapy/http/request/__init__.py:85-88](). It inherits from `object_ref` to track object instances for memory leak debugging [scrapy/http/request/__init__.py:85]().

### Attributes and Initialization

`Request` instances utilize `__slots__` for memory optimization and expose public attributes defined in `Request.attributes` [scrapy/http/request/__init__.py:90-121](). These attributes are leveraged during cloning via `Request.replace()` and serialization helpers [scrapy/http/request/__init__.py:91-108]().

Key parameters accepted by `Request.__init__()`:
* `url`: The destination URL as a `str` [scrapy/http/request/__init__.py:126, 146]().
* `callback`: A `Callable` executed with the response object. Defaults to `None`, which routes the response to the spider's `parse()` method [scrapy/http/request/__init__.py:127, 169-181]().
* `method`: The HTTP verb (e.g., `"GET"`, `"POST"`). Defaults to `"GET"` [scrapy/http/request/__init__.py:128, 144]().
* `headers`: A `Headers` object or mapping of request headers [scrapy/http/request/__init__.py:129, 209-211]().
* `body`: Request payload as `bytes` or `str`. Unicode bodies are encoded using the request's `encoding` [scrapy/http/request/__init__.py:133, 314-319]().
* `cookies`: Dictionary or list of cookie data [scrapy/http/request/__init__.py:134, 53-55]().
* `meta`: Arbitrary dictionary for passing metadata across the request/response lifecycle [scrapy/http/request/__init__.py:135, 145]().
* `encoding`: Text encoding string, defaulting to `"utf-8"` [scrapy/http/request/__init__.py:136, 143]().
* `priority`: Integer value used by the scheduler to prioritize request execution [scrapy/http/request/__init__.py:137, 160]().
* `dont_filter`: Boolean flag indicating whether the duplicate filter should ignore this request [scrapy/http/request/__init__.py:138]().
* `errback`: A `Callable` invoked if an unhandled exception or error occurs during processing [scrapy/http/request/__init__.py:139, 199-206]().
* `flags`: List of string flags associated with the request [scrapy/http/request/__init__.py:98, 140]().
* `cb_kwargs`: Dictionary of keyword arguments injected into the callback function [scrapy/http/request/__init__.py:141, 264]().

### Data Flow: Request and Response Lifecycle

The diagram below bridges the natural language conceptual space of crawling to the concrete code entities handling request execution and callback dispatch.

**Request Lifecycle and Component Interaction**
```mermaid
graph TD
    subgraph SpiderSpace ["scrapy.spiders.Spider"]
        Spider["Spider.parse()"]
        Callback["Request.callback"]
    end

    subgraph EngineSpace ["scrapy.core.engine.ExecutionEngine"]
        Engine["ExecutionEngine"]
        Scheduler["scrapy.core.scheduler.Scheduler"]
        Downloader["scrapy.core.downloader.Downloader"]
    end

    Spider -- "yield Request" --> Engine
    Engine -- "enqueue" --> Scheduler
    Scheduler -- "request" --> Engine
    Engine -- "send" --> Downloader
    Downloader -- "Response" --> Engine
    Engine -- "callback(Response)" --> Callback
```
Sources: [scrapy/http/request/__init__.py:85-88](), [scrapy/http/response/__init__.py:35-38]()

---

## FormRequest (`FormRequest`)

`FormRequest` is a specialized subclass of `Request` designed for submitting HTML forms [scrapy/http/request/form.py:40-44]().

### Functionality and Methods

*   **Automatic Method Selection**: If `formdata` is supplied and no HTTP `method` is explicitly provided, the method is automatically set to `"POST"` [scrapy/http/request/form.py:97-98]().
*   **URL-Encoding**: Data passed via `formdata` is processed through `_urlencode()` using the request's encoding [scrapy/http/request/form.py:102-104, 164-170]().
*   **POST vs GET Handling**:
    *   For `POST` requests, `Content-Type` is set to `application/x-www-form-urlencoded` and the encoded string is assigned to `self.body` [scrapy/http/request/form.py:105-109]().
    *   For `GET` requests, the encoded string is appended as the URL query string [scrapy/http/request/form.py:110-113]().
*   **Deprecation Notice**: `FormRequest.from_response()` is deprecated. Users should utilize the external `form2request` library for automated form parsing and request generation [scrapy/http/request/form.py:116-134]().

Sources: [scrapy/http/request/form.py:40-115](), [scrapy/http/request/form.py:164-170]()

---

## JsonRequest (`JsonRequest`)

`JsonRequest` simplifies interaction with JSON-based web APIs by automating serialization and header configuration [scrapy/http/request/json_request.py:22-26]().

### Key Features

*   **Automatic Headers**: Automatically sets `Content-Type` and `Accept` headers to `application/json` [scrapy/http/request/json_request.py:48-51]().
*   **Data Parameter**: Accepts a `data` parameter, serializes it via `json.dumps()` (using `_dumps()`), assigns the result to `self.body`, and defaults the method to `"POST"` if `body` is not explicitly passed [scrapy/http/request/json_request.py:34-46, 81-83]().
*   **Serialization Control**: Accepts `dumps_kwargs` (defaulting `sort_keys` to `True`) to customize JSON serialization [scrapy/http/request/json_request.py:27-32]().

**JsonRequest Implementation Mapping**
```mermaid
graph LR
    subgraph InputSpace ["Input Data"]
        Data["data=dict"]
        DKwargs["dumps_kwargs=dict"]
    end

    subgraph CodeEntitySpace ["scrapy.http.request.json_request.JsonRequest"]
        Init["JsonRequest.__init__()"]
        Dumps["JsonRequest._dumps()"]
        Headers["JsonRequest.headers"]
    end

    Data --> Init
    DKwargs --> Init
    Init --> Dumps
    Dumps --> Body["Request.body (JSON bytes)"]
    Init --> Headers
```
Sources: [scrapy/http/request/json_request.py:22-51](), [scrapy/http/request/json_request.py:81-83]()

---

## XmlRpcRequest (`XmlRpcRequest`)

`XmlRpcRequest` handles XML-RPC protocol calls [scrapy/http/request/rpc.py:23-25]().

### Characteristics

*   **Method and Content Type**: Enforces a default `POST` method and sets `Content-Type` to `text/xml` [scrapy/http/request/rpc.py:32, 42]().
*   **Filtering**: Sets `dont_filter` to `True` by default, as XML-RPC endpoints frequently receive repeated requests targeting the same URL with differing RPC payloads [scrapy/http/request/rpc.py:34-35]().
*   **XML-RPC Dumps**: Utilizes `xmlrpc.client.dumps()` to format `params` and `methodname` into the request body [scrapy/http/request/rpc.py:27-29]().
*   **Security Integration**: Integrates `defusedxml.xmlrpc` via monkey-patching to safeguard against XML vulnerabilities [scrapy/http/request/rpc.py:13-18]().

Sources: [scrapy/http/request/rpc.py:23-42](), [tests/test_http_request.py:16-29]()

---

## Summary Table of Request Types

| Request Class | Default Method | Default Content-Type | Purpose |
| :--- | :--- | :--- | :--- |
| `Request` | `"GET"` | `None` | Base HTTP request [scrapy/http/request/__init__.py:128]() |
| `FormRequest` | `"POST"` (if `formdata`) | `application/x-www-form-urlencoded` | HTML Form submissions [scrapy/http/request/form.py:97, 107]() |
| `JsonRequest` | `"POST"` (if `data`) | `application/json` | JSON API interactions [scrapy/http/request/json_request.py:45, 48]() |
| `XmlRpcRequest` | `"POST"` | `text/xml` | XML-RPC service calls [scrapy/http/request/rpc.py:32, 42]() |

Sources: [scrapy/http/request/__init__.py:122-140](), [scrapy/http/request/form.py:94-115](), [scrapy/http/request/json_request.py:27-52](), [scrapy/http/request/rpc.py:26-42]()

---

# Page: Response Types

# Response Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/http/__init__.py](scrapy/http/__init__.py)
- [scrapy/http/request/__init__.py](scrapy/http/request/__init__.py)
- [scrapy/http/request/form.py](scrapy/http/request/form.py)
- [scrapy/http/request/json_request.py](scrapy/http/request/json_request.py)
- [scrapy/http/response/__init__.py](scrapy/http/response/__init__.py)
- [scrapy/http/response/text.py](scrapy/http/response/text.py)
- [scrapy/responsetypes.py](scrapy/responsetypes.py)
- [scrapy/selector/unified.py](scrapy/selector/unified.py)
- [scrapy/utils/response.py](scrapy/utils/response.py)
- [tests/test_dependencies.py](tests/test_dependencies.py)
- [tests/test_http_request.py](tests/test_http_request.py)
- [tests/test_http_response.py](tests/test_http_response.py)
- [tests/test_responsetypes.py](tests/test_responsetypes.py)
- [tests/test_selector.py](tests/test_selector.py)
- [tests/test_utils_response.py](tests/test_utils_response.py)

</details>





## Purpose and Scope

This page documents the `Response` class hierarchy in Scrapy (`Response`, `TextResponse`, `HtmlResponse`, `XmlResponse`, and `JsonResponse`), detailing their attributes, constructor parameters, character encoding detection logic, response type mapping via `ResponseTypes`, and integration with `parsel` selectors.

For request generation, see [Request Types](5.1). For download handlers producing these objects, see [Download Handlers](5.3). For extraction usage in spiders, see [Data Extraction with Selectors](8.2).

---

## Class Hierarchy

**Class hierarchy diagram**

```mermaid
classDiagram
    class Response {
        +url: str
        +status: int
        +headers: Headers
        +body: bytes
        +flags: list
        +request: Request
        +certificate
        +ip_address
        +protocol: str
        +meta: dict
        +cb_kwargs: dict
        +copy()
        +replace()
        +urljoin(url)
    }
    class TextResponse {
        +encoding: str
        +text: str
        +selector: Selector
        +json()
        +xpath(query)
        +css(query)
        +jmespath(query)
        +follow(url)
        +urljoin(url)
    }
    class HtmlResponse
    class XmlResponse
    class JsonResponse

    Response <|-- TextResponse
    TextResponse <|-- HtmlResponse
    TextResponse <|-- XmlResponse
    TextResponse <|-- JsonResponse
```

Sources: [scrapy/http/response/__init__.py:35-95](), [scrapy/http/response/text.py:43-53](), [scrapy/responsetypes.py:20-36]()

---

## Response (Base Class)

`Response` is the root class for all response objects, inheriting from `object_ref` to support tracking live instances for memory debugging [scrapy/http/response/__init__.py:35-38](). It stores raw HTTP response payloads and connection metadata but does not perform character set decoding. Invoking text-dependent methods (`.text`, `.css()`, `.xpath()`, or `.jmespath()`) on a base `Response` instance raises exceptions or `AttributeError`.

### Constructor Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `url` | `str` | required | The response target URL [scrapy/http/response/__init__.py:73-73]() |
| `status` | `int` | `200` | HTTP response status code [scrapy/http/response/__init__.py:74-74]() |
| `headers` | `Mapping` / `Iterable` | `None` | HTTP response headers [scrapy/http/response/__init__.py:75-78]() |
| `body` | `bytes` | `b""` | Raw unparsed response bytes [scrapy/http/response/__init__.py:79-79]() |
| `flags` | `list[str]` | `None` | Arbitrary metadata flags [scrapy/http/response/__init__.py:80-80]() |
| `request` | `Request` | `None` | The originating `Request` instance [scrapy/http/response/__init__.py:81-81]() |
| `certificate` | `Any` | `None` | Peer SSL/TLS certificate [scrapy/http/response/__init__.py:82-82]() |
| `ip_address` | `IPv4Address` / `IPv6Address` | `None` | Remote server IP address [scrapy/http/response/__init__.py:83-83]() |
| `protocol` | `str` | `None` | HTTP protocol version string [scrapy/http/response/__init__.py:84-84]() |

### Key Properties and Methods

- `url`, `body`, `status`, `headers`, `flags`: Direct attributes initialized in `__init__` [scrapy/http/response/__init__.py:86-95]().
- `request`: References the initiating `Request` [scrapy/http/response/__init__.py:90-90]().
- `meta` and `cb_kwargs`: Proxied properties returning `self.request.meta` and `self.request.cb_kwargs`; raise `AttributeError` if `request` is `None` [scrapy/http/response/__init__.py:96-114]().
- `copy()` / `replace(**kwargs)`: Returns a new instance via `replace()` [scrapy/http/response/__init__.py:175-195]().
- `to_dict()`: Returns a dictionary representation of the response, excluding `request` and `certificate` [scrapy/http/response/__init__.py:197-214]().
- `response_from_dict()`: A utility function in `scrapy.utils.response` to reconstruct a `Response` object from its dictionary representation [scrapy/utils/response.py:59-80]().
- `open_in_browser()`: A utility function in `scrapy.utils.response` to open the response in a local web browser, adjusting the base tag for external links [scrapy/utils/response.py:93-145]().

Sources: [scrapy/http/response/__init__.py:35-214](), [scrapy/utils/response.py:59-145]()

---

## TextResponse

`TextResponse` extends `Response` to add character encoding detection, automatic unicode text decoding, JSON parsing, and selector creation [scrapy/http/response/text.py:43-53]().

### Encoding Detection Logic

When accessing `.encoding` or `.text`, Scrapy resolves the character set via a priority chain:

1. Explicit constructor argument (`encoding`) [scrapy/http/response/text.py:55-56]().
2. Byte Order Mark (BOM) in the body [scrapy/http/response/text.py:79-85]().
3. `Content-Type` HTTP header charset [scrapy/http/response/text.py:79-85]().
4. Body-declared encoding (e.g., HTML `<meta>` tag or XML declaration) [scrapy/http/response/text.py:79-85]().
5. Inferred encoding via heuristics (trying ASCII, UTF-8, CP1252, or `charset_normalizer`) [scrapy/http/response/text.py:126-151]().

**Encoding resolution priority diagram**

```mermaid
flowchart TD
    A["encoding property"] --> B{"self._encoding set?"}
    B -- "Yes" --> Z["Return explicit encoding"]
    B -- "No" --> C{"BOM present in body?"}
    C -- "Yes" --> Z2["Return BOM encoding"]
    C -- "No" --> D{"Content-Type header charset?"}
    D -- "Yes" --> Z3["Return headers encoding"]
    D -- "No" --> E{"Body-declared charset?"}
    E -- "Yes" --> Z4["Return body-declared encoding"]
    E -- "No" --> F["_body_inferred_encoding()"]
    F --> G["Try ASCII, UTF-8, CP1252"]
    G --> Z5["Return detected encoding"]
```

Sources: [scrapy/http/response/text.py:75-159]()

### Key Methods and Properties

| Property / Method | Description |
|---|---|
| `encoding` | Resolved character set string [scrapy/http/response/text.py:75-78]() |
| `text` | Body decoded to unicode `str` [scrapy/http/response/text.py:105-114]() |
| `json()` | Deserializes JSON response body into Python objects (cached) [scrapy/http/response/text.py:87-103]() |
| `selector` | Lazily initialized `scrapy.selector.Selector` wrapper [scrapy/http/response/text.py:161-168]() |
| `xpath(query)` | Shortcut for `self.selector.xpath(query)` [scrapy/http/response/text.py:176-177]() |
| `css(query)` | Shortcut for `self.selector.css(query)` [scrapy/http/response/text.py:179-180]() |
| `jmespath(query)` | Shortcut for `self.selector.jmespath(query)` [scrapy/http/response/text.py:169-174]() |
| `urljoin(url)` | Joins the response's URL with a relative URL to form an absolute URL [scrapy/http/response/text.py:116-119]() |
| `follow(url, ...)` | Creates a new `Request` object to follow a link, similar to `Request.follow()` [scrapy/http/response/text.py:182-196]() |

Sources: [scrapy/http/response/text.py:75-195]()

---

## HtmlResponse

`HtmlResponse` is a subclass of `TextResponse` specifically for HTML content. It inherits all `TextResponse` functionality and sets the default selector type to `"html"` when used with `scrapy.selector.Selector` [scrapy/selector/unified.py:96-97]().

Sources: [scrapy/http/response/text.py:43-53](), [scrapy/selector/unified.py:96-97]()

---

## XmlResponse

`XmlResponse` is a subclass of `TextResponse` for XML content. It inherits all `TextResponse` functionality and sets the default selector type to `"xml"` when used with `scrapy.selector.Selector` [scrapy/selector/unified.py:93-94]().

Sources: [scrapy/http/response/text.py:43-53](), [scrapy/selector/unified.py:93-94]()

---

## JsonResponse

`JsonResponse` is a subclass of `TextResponse` for JSON content. It inherits all `TextResponse` functionality and sets the default selector type to `"json"` when used with `scrapy.selector.Selector` [scrapy/selector/unified.py:95-95](). It also provides the `json()` method for convenient deserialization of the JSON body [scrapy/http/response/text.py:87-103]().

Sources: [scrapy/http/response/text.py:43-53](), [scrapy/http/response/text.py:87-103](), [scrapy/selector/unified.py:95-95]()

---

## Response Type Mapping (`ResponseTypes`)

Scrapy determines the concrete response class (`HtmlResponse`, `XmlResponse`, `JsonResponse`, `TextResponse`, or base `Response`) based on network headers, filename extensions, or body heuristics using `scrapy.responsetypes.responsetypes` [scrapy/responsetypes.py:20-138]().

The `ResponseTypes` class maintains a mapping of MIME types to `Response` subclasses [scrapy/responsetypes.py:21-36](). It provides methods to guess the appropriate response class:

- `from_mimetype(mimetype)`: Returns the class based on a given MIME type [scrapy/responsetypes.py:46-51]().
- `from_content_type(content_type, content_encoding)`: Extracts MIME type from `Content-Type` header and uses `from_mimetype` [scrapy/responsetypes.py:53-63]().
- `from_content_disposition(content_disposition)`: Extracts filename from `Content-Disposition` header and uses `from_filename` [scrapy/responsetypes.py:65-78]().
- `from_headers(headers)`: Prioritizes `Content-Type`, then `Content-Disposition` headers [scrapy/responsetypes.py:80-90]().
- `from_filename(filename)`: Guesses MIME type from filename extension [scrapy/responsetypes.py:92-97]().
- `from_body(body)`: Inspects the initial bytes of the body for common HTML/XML patterns [scrapy/responsetypes.py:99-116]().
- `from_args(headers, url, filename, body)`: A comprehensive method that tries all available arguments in a specific order to determine the best `Response` class [scrapy/responsetypes.py:118-135]().

**Natural Language Space to Code Entity Space: Response Selection Flow**

```mermaid
flowchart TD
    subgraph "NaturalLanguageAndNetworkSpace"
    HTTP["HTTP Content-Type Header"]
    DISP["Content-Disposition Header"]
    FNAME["URL or Filename"]
    BODY["Raw Response Body Bytes"]
    end

    subgraph "CodeEntitySpace_responsetypes"
    RT["ResponseTypes class in scrapy/responsetypes.py"]
    H_METHOD["from_headers()"]
    M_METHOD["from_mimetype()"]
    B_METHOD["from_body()"]
    F_METHOD["from_filename()"]
    ARGS_METHOD["from_args()"]
    end

    subgraph "CodeEntitySpace_response_classes"
    HTML_CLS["HtmlResponse in scrapy/http/response/text.py"]
    XML_CLS["XmlResponse in scrapy/http/response/text.py"]
    JSON_CLS["JsonResponse in scrapy/http/response/text.py"]
    TXT_CLS["TextResponse in scrapy/http/response/text.py"]
    RESP_CLS["Response in scrapy/http/response/__init__.py"]
    end

    ARGS_METHOD --> H_METHOD
    ARGS_METHOD --> F_METHOD
    ARGS_METHOD --> B_METHOD

    HTTP --> H_METHOD
    DISP --> H_METHOD
    FNAME --> F_METHOD
    BODY --> B_METHOD

    H_METHOD --> M_METHOD
    M_METHOD --> HTML_CLS
    M_METHOD --> XML_CLS
    M_METHOD --> JSON_CLS
    M_METHOD --> TXT_CLS
    B_METHOD --> HTML_CLS
    F_METHOD --> HTML_CLS
    H_METHOD -- "Fallback" --> RESP_CLS
    F_METHOD -- "Fallback" --> RESP_CLS
    B_METHOD -- "Fallback" --> RESP_CLS
    ARGS_METHOD -- "Fallback" --> RESP_CLS
```

Sources: [scrapy/responsetypes.py:20-138]()

---

## Selector Integration

`TextResponse` and its subclasses integrate tightly with `parsel.Selector` via the `.selector` property [scrapy/http/response/text.py:161-168](). When a selector is instantiated over a response, Scrapy automatically infers the correct selector flavor (`"html"`, `"xml"`, `"json"`, or `"text"`) based on the response subclass [scrapy/selector/unified.py:76-111]().

**Natural Language Space to Code Entity Space: Selector Integration Flow**

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
    DOC["Raw Web Document Content"]
    XPATH_QUERY["XPath Expression"]
    CSS_QUERY["CSS Selector Expression"]
    JMESPATH_QUERY["JMESPath Expression"]
    end

    subgraph "CodeEntitySpace_scrapy"
    RESP["TextResponse / HtmlResponse / XmlResponse / JsonResponse"]
    SEL_PROP["TextResponse.selector property"]
    XP_METHOD["TextResponse.xpath()"]
    CSS_METHOD["TextResponse.css()"]
    JMESPATH_METHOD["TextResponse.jmespath()"]
    end

    subgraph "CodeEntitySpace_parsel"
    PARSEL_SEL["parsel.Selector"]
    PARSEL_LIST["parsel.SelectorList"]
    end

    DOC -- "instantiates" --> RESP
    RESP -- "exposes" --> SEL_PROP
    SEL_PROP -- "wraps payload in" --> PARSEL_SEL
    XPATH_QUERY -- "passed to" --> XP_METHOD
    CSS_QUERY -- "passed to" --> CSS_METHOD
    JMESPATH_QUERY -- "passed to" --> JMESPATH_METHOD
    XP_METHOD -- "delegates to" --> PARSEL_SEL
    CSS_METHOD -- "delegates to" --> PARSEL_SEL
    JMESPATH_METHOD -- "delegates to" --> PARSEL_SEL
    PARSEL_SEL -- "returns" --> PARSEL_LIST
```

Sources: [scrapy/http/response/text.py:161-180](), [scrapy/selector/unified.py:32-111]()

---

# Page: Download Handlers

# Download Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conftest.py](conftest.py)
- [docs/topics/download-handlers.rst](docs/topics/download-handlers.rst)
- [scrapy/core/_http2/agent.py](scrapy/core/_http2/agent.py)
- [scrapy/core/_http2/protocol.py](scrapy/core/_http2/protocol.py)
- [scrapy/core/_http2/stream.py](scrapy/core/_http2/stream.py)
- [scrapy/core/downloader/handlers/__init__.py](scrapy/core/downloader/handlers/__init__.py)
- [scrapy/core/downloader/handlers/_aiohttp.py](scrapy/core/downloader/handlers/_aiohttp.py)
- [scrapy/core/downloader/handlers/_base_http.py](scrapy/core/downloader/handlers/_base_http.py)
- [scrapy/core/downloader/handlers/_base_streaming.py](scrapy/core/downloader/handlers/_base_streaming.py)
- [scrapy/core/downloader/handlers/_httpx.py](scrapy/core/downloader/handlers/_httpx.py)
- [scrapy/core/downloader/handlers/datauri.py](scrapy/core/downloader/handlers/datauri.py)
- [scrapy/core/downloader/handlers/file.py](scrapy/core/downloader/handlers/file.py)
- [scrapy/core/downloader/handlers/ftp.py](scrapy/core/downloader/handlers/ftp.py)
- [scrapy/core/downloader/handlers/http11.py](scrapy/core/downloader/handlers/http11.py)
- [scrapy/core/downloader/handlers/http2.py](scrapy/core/downloader/handlers/http2.py)
- [scrapy/core/downloader/handlers/s3.py](scrapy/core/downloader/handlers/s3.py)
- [scrapy/utils/_download_handlers.py](scrapy/utils/_download_handlers.py)
- [tests/test_downloader_handler_httpx.py](tests/test_downloader_handler_httpx.py)
- [tests/test_downloader_handler_twisted_http11.py](tests/test_downloader_handler_twisted_http11.py)
- [tests/test_downloader_handler_twisted_http2.py](tests/test_downloader_handler_twisted_http2.py)
- [tests/test_downloader_handlers.py](tests/test_downloader_handlers.py)
- [tests/test_http2_client_protocol.py](tests/test_http2_client_protocol.py)
- [tests/utils/bases/download_handlers_http.py](tests/utils/bases/download_handlers_http.py)

</details>



## Purpose and Scope
Download handlers are Scrapy components responsible for performing the actual network operations that convert `Request` objects into `Response` objects. Each handler supports one or more URL schemes (http, https, ftp, s3, file, data) and encapsulates the protocol-specific logic for fetching content [docs/topics/download-handlers.rst:7-9]().

This document covers the download handler architecture, HTTP/1.1 (`HTTP11DownloadHandler`), HTTP/2 (`H2DownloadHandler`), `httpx`, `aiohttp`, and protocol-specific handlers (`S3DownloadHandler`, `FTPDownloadHandler`, `FileDownloadHandler`, `DataURIDownloadHandler`).

Sources: [docs/topics/download-handlers.rst:7-9]()

---

## Architecture Overview
The `DownloadHandlers` class acts as a registry and factory for scheme-specific download handlers. When the Downloader needs to fetch a URL, it delegates to the appropriate handler based on the URL scheme [scrapy/core/downloader/handlers/__init__.py:61-62]().

### System Components and Code Entities

| Diagram Title: "Download Handler Architecture Mapping" |
| :--- |
```mermaid
graph TB
    subgraph "Core_Engine"
        Downloader["Downloader<br/>(scrapy/core/downloader/__init__.py)"]
    end
    
    subgraph "Download_Handler_Registry"
        DHRegistry["DownloadHandlers<br/>scrapy/core/downloader/handlers/__init__.py"]
        DHRegistry -->|"_schemes: dict[str, str]"| SchemeMap["Scheme Mapping<br/>http → HTTP11DownloadHandler<br/>s3 → S3DownloadHandler<br/>ftp → FTPDownloadHandler"]
        DHRegistry -->|"_handlers: dict[str, DownloadHandlerProtocol]"| HandlerCache["Handler Instances<br/>(lazy-loaded)"]
    end
    
    subgraph "Handler_Implementations"
        HTTP11["HTTP11DownloadHandler<br/>scrapy/core/downloader/handlers/http11.py"]
        HTTP2["H2DownloadHandler<br/>scrapy/core/downloader/handlers/http2.py"]
        S3["S3DownloadHandler<br/>scrapy/core/downloader/handlers/s3.py"]
        FTP["FTPDownloadHandler<br/>scrapy/core/downloader/handlers/ftp.py"]
        File["FileDownloadHandler<br/>scrapy/core/downloader/handlers/file.py"]
        DataURI["DataURIDownloadHandler<br/>scrapy/core/downloader/handlers/datauri.py"]
        Httpx["HttpxDownloadHandler<br/>scrapy/core/downloader/handlers/_httpx.py"]
        Aiohttp["AiohttpDownloadHandler<br/>scrapy/core/downloader/handlers/_aiohttp.py"]
    end
    
    Downloader -->|"download_request_async(request)"| DHRegistry
    DHRegistry -->|"scheme = urlparse_cached(request).scheme"| SchemeMap
    DHRegistry -->|"_get_handler(scheme)"| HandlerCache
    HandlerCache -->|"_load_handler(scheme)"| HTTP11
    HandlerCache -->|"_load_handler(scheme)"| HTTP2
    HandlerCache -->|"_load_handler(scheme)"| S3
    HandlerCache -->|"_load_handler(scheme)"| FTP
    
    HTTP11 -->|"Response"| DHRegistry
    S3 -->|"Response"| DHRegistry
    FTP -->|"Response"| DHRegistry
    
    DHRegistry -->|"Response"| Downloader
```
Sources: [scrapy/core/downloader/handlers/__init__.py:61-141](), [scrapy/core/downloader/handlers/http11.py:93-112](), [scrapy/core/downloader/handlers/s3.py:20-49](), [scrapy/core/downloader/handlers/ftp.py:81-95](), [tests/test_downloader_handler_httpx.py:66-77]()

### Handler Registration and Discovery
Download handlers are registered via the `DOWNLOAD_HANDLERS` setting and merged with defaults from `DOWNLOAD_HANDLERS_BASE` [docs/topics/download-handlers.rst:14-16](). The `DownloadHandlers` class manages these via:
- `self._schemes`: Stores acceptable schemes and their class paths or callables [scrapy/core/downloader/handlers/__init__.py:65-65]().
- `self._handlers`: Stores instantiated handler objects for active schemes [scrapy/core/downloader/handlers/__init__.py:67-67]().
- `self._notconfigured`: Tracks schemes where the handler failed to load (e.g., due to `NotConfigured` or missing dependencies) [scrapy/core/downloader/handlers/__init__.py:69-69]().

Sources: [scrapy/core/downloader/handlers/__init__.py:61-81](), [docs/topics/download-handlers.rst:14-26]()

---

## Handler Lifecycle

### Initialization and Lazy Loading
The `lazy` class attribute controls when a handler is instantiated [scrapy/core/downloader/handlers/__init__.py:50-52]().
- `lazy = False`: Handler is instantiated during `DownloadHandlers.__init__` if `skip_lazy` logic permits [scrapy/core/downloader/handlers/__init__.py:98-118]().
- `lazy = True`: Handler is instantiated only on the first request for that scheme via `_get_handler` [scrapy/core/downloader/handlers/__init__.py:84-96]().

| Diagram Title: "Handler Loading Sequence" |
| :--- |
```mermaid
sequenceDiagram
    participant Engine
    participant DHRegistry as DownloadHandlers
    participant Handler as HTTP11DownloadHandler
    
    Note over DHRegistry: On DownloadHandlers.__init__
    DHRegistry->>DHRegistry: Load DOWNLOAD_HANDLERS setting
    DHRegistry->>DHRegistry: For each scheme, call _load_handler(skip_lazy=True)
    alt Handler has lazy=False
        DHRegistry->>Handler: build_from_crawler(dhcls, crawler)
        Handler-->>DHRegistry: handler instance
        DHRegistry->>DHRegistry: Store in _handlers[scheme]
    else Handler has lazy=True
        DHRegistry->>DHRegistry: Skip initialization (return None)
    end
    
    Note over Engine: Later, when request arrives
    Engine->>DHRegistry: download_request_async(request)
    DHRegistry->>DHRegistry: scheme = urlparse_cached(request).scheme
    DHRegistry->>DHRegistry: _get_handler(scheme)
    alt Handler already loaded
        DHRegistry-->>Engine: Use cached handler
    else Handler not loaded (lazy)
        DHRegistry->>Handler: build_from_crawler(dhcls, crawler)
        Handler-->>DHRegistry: handler instance
        DHRegistry->>DHRegistry: Store in _handlers[scheme]
    end
    DHRegistry->>Handler: download_request(request)
    Handler-->>DHRegistry: Response
    DHRegistry-->>Engine: Response
```
Sources: [scrapy/core/downloader/handlers/__init__.py:61-141](), [scrapy/core/downloader/handlers/s3.py:21-21](), [tests/test_downloader_handlers.py:62-116]()

### Closure
When the engine stops, `DownloadHandlers` triggers `_close()`, which iterates through all instantiated handlers and awaits their `close()` method [scrapy/core/downloader/handlers/__init__.py:82-82](), [scrapy/core/downloader/handlers/__init__.py:170-189]().

Sources: [scrapy/core/downloader/handlers/__init__.py:82](), [scrapy/core/downloader/handlers/__init__.py:170-189]()

---

## HTTP Download Handlers

### HTTP11DownloadHandler
The default handler for `http` and `https` schemes in standard Twisted environments. It uses Twisted's `Agent` and `HTTPConnectionPool` [scrapy/core/downloader/handlers/http11.py:93-112]().

- **Connection Pooling**: Uses `HTTPConnectionPool` with `persistent=True`. `maxPersistentPerHost` is configured via `CONCURRENT_REQUESTS_PER_DOMAIN` [scrapy/core/downloader/handlers/http11.py:102-106]().
- **Agent**: The `download_request` method utilizes a `_ScrapyAgent` to manage the request [scrapy/core/downloader/handlers/http11.py:122-135]().
- **Close Timeout**: When closing connections, it uses a manual timeout (`_disconnect_timeout`) to prevent hanging on network issues [scrapy/core/downloader/handlers/http11.py:147-168]().

Sources: [scrapy/core/downloader/handlers/http11.py:93-170]()

### H2DownloadHandler
Provides HTTP/2 support using a dedicated connection pool and agent [scrapy/core/downloader/handlers/http2.py:32-45]().

- **Multiplexing**: Unlike HTTP/1.1, it supports multiplexing multiple requests over a single connection via `H2ConnectionPool` [scrapy/core/downloader/handlers/http2.py:43-43]().
- **Reactor Dependency**: Requires the Twisted reactor to be enabled [scrapy/core/downloader/handlers/http2.py:37-38]().
- **Protocol Identification**: Responses returned by this handler have a `protocol` attribute (e.g., `"h2"`) [tests/test_downloader_handler_twisted_http2.py:82-86]().
- **Error Handling**: Specifically handles `DownloadTimeoutError` via a reactor `callLater` during the request lifecycle [scrapy/core/downloader/handlers/http2.py:101-110]().

Sources: [scrapy/core/downloader/handlers/http2.py:32-67](), [tests/test_downloader_handler_twisted_http2.py:82-86]()

### HttpxDownloadHandler
An optional handler based on the `httpx` library, intended for use with `asyncio` [docs/topics/download-handlers.rst:161-166]().

- **AsyncClient**: Uses `httpx.AsyncClient` with custom configuration for SSL and local address binding [tests/test_downloader_handler_httpx.py:94-96]().
- **Proxy Management**: Supports HTTP and SOCKS proxies [docs/topics/download-handlers.rst:164-164]().
- **HTTP/2 Support**: Can support HTTP/2 if `HTTPX_HTTP2_ENABLED` is set to `True` and the `httpx` library has HTTP/2 support [tests/test_downloader_handler_httpx.py:114-121]().
- **Exception Mapping**: Maps `httpx` specific exceptions to standard Scrapy exceptions.

Sources: [docs/topics/download-handlers.rst:161-166](), [tests/test_downloader_handler_httpx.py:94-96](), [tests/test_downloader_handler_httpx.py:114-121]()

### AiohttpDownloadHandler
An asynchronous HTTP/1.1 handler based on `aiohttp` and `asyncio` [docs/topics/download-handlers.rst:143-148]().

- **Requirements**: Requires an asyncio reactor setup.
- **Features**: Supports HTTP/1.1 and standard stdlib `ssl`.

Sources: [docs/topics/download-handlers.rst:143-148]()

---

## Protocol-Specific Handlers

### S3DownloadHandler
Handles `s3://` URLs by translating them into signed HTTP requests [scrapy/core/downloader/handlers/s3.py:20-21]().

- **Signing**: Uses `botocore` to sign requests with AWS credentials [scrapy/core/downloader/handlers/s3.py:28-43]().
- **Delegation**: After preparing the S3-specific URL and headers, it delegates the actual network operation to the configured `https` download handler [scrapy/core/downloader/handlers/s3.py:45-49]().
- **Anonymous Access**: If credentials are not provided, it generates a standard public S3 URL [scrapy/core/downloader/handlers/s3.py:66-67]().

Sources: [scrapy/core/downloader/handlers/s3.py:20-80]()

### FTPDownloadHandler
An asynchronous FTP handler that emulates an HTTP response [scrapy/core/downloader/handlers/ftp.py:1-29]().

- **Data Transfer**: Uses `ReceivedDataProtocol` to collect data into a `BytesIO` buffer or a local file if `ftp_local_filename` is provided [scrapy/core/downloader/handlers/ftp.py:55-77]().
- **Code Mapping**: Maps FTP return codes (like `550`) to HTTP status codes (like `404`) via `CODE_MAPPING` [scrapy/core/downloader/handlers/ftp.py:82-85]().
- **Connection**: Uses Twisted's `ClientCreator` and `FTPClient` [scrapy/core/downloader/handlers/ftp.py:105-110]().

Sources: [scrapy/core/downloader/handlers/ftp.py:1-130]()

### FileDownloadHandler
Handles `file://` URLs by reading from the local filesystem.

- **Implementation**: Utilizes file path resolution and reads content directly into a `Response` object [tests/test_downloader_handlers.py:134-155]().

Sources: [tests/test_downloader_handlers.py:134-155]()

### DataURIDownloadHandler
Handles `data:` URIs (RFC 2397), decoding the embedded content directly into a `Response` object.

Sources: [tests/test_downloader_handlers.py:21-21]()

---

## Implementation Details

### The DownloadHandler Interface
All handlers must conform to the `DownloadHandlerProtocol` [scrapy/core/downloader/handlers/__init__.py:41-59]().

| Diagram Title: "Download Handler Interface Entities" |
| :--- |
```mermaid
classDiagram
    class DownloadHandlerProtocol {
        <<interface>>
        +bool lazy
        +download_request(request) Response
        +close() void
    }
    class HTTP11DownloadHandler {
        +download_request(request)
        +close()
    }
    class S3DownloadHandler {
        +bool lazy = True
        +download_request(request)
    }
    class FTPDownloadHandler {
        +download_request(request)
    }
    class HttpxDownloadHandler {
        +download_request(request)
    }
    DownloadHandlerProtocol <|.. HTTP11DownloadHandler
    DownloadHandlerProtocol <|.. S3DownloadHandler
    DownloadHandlerProtocol <|.. FTPDownloadHandler
    DownloadHandlerProtocol <|.. HttpxDownloadHandler
```
Sources: [scrapy/core/downloader/handlers/__init__.py:41-59](), [scrapy/core/downloader/handlers/http11.py:94-94](), [scrapy/core/downloader/handlers/s3.py:20-21](), [scrapy/core/downloader/handlers/ftp.py:81-82](), [tests/test_downloader_handler_httpx.py:66-77]()

### Error and Exception Handling
Built-in handlers raise Scrapy-specific exceptions to allow generic error handling in middlewares and spiders [docs/topics/download-handlers.rst:98-101]().
- `DownloadTimeoutError`: Raised when a request exceeds the `download_timeout` meta or default [scrapy/core/downloader/handlers/http11.py:45-45](), [scrapy/core/downloader/handlers/http2.py:128-128]().
- `UnsupportedURLSchemeError`: Raised when a scheme is not supported by the specific handler [scrapy/core/downloader/handlers/http2.py:49-51]().
- `ResponseDataLossError`: Raised by the HTTP/1.1 handler when the body is truncated [scrapy/core/downloader/handlers/http11.py:141-145]().

Sources: [scrapy/core/downloader/handlers/http11.py:138-146](), [scrapy/core/downloader/handlers/http2.py:120-128](), [docs/topics/download-handlers.rst:91-116]()

---

# Page: SSL/TLS and Proxy Configuration

# SSL/TLS and Proxy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/security.rst](docs/topics/security.rst)
- [scrapy/core/downloader/__init__.py](scrapy/core/downloader/__init__.py)
- [scrapy/core/downloader/contextfactory.py](scrapy/core/downloader/contextfactory.py)
- [scrapy/core/downloader/tls.py](scrapy/core/downloader/tls.py)
- [scrapy/downloadermiddlewares/httpproxy.py](scrapy/downloadermiddlewares/httpproxy.py)
- [scrapy/downloadermiddlewares/retry.py](scrapy/downloadermiddlewares/retry.py)
- [scrapy/downloadermiddlewares/stats.py](scrapy/downloadermiddlewares/stats.py)
- [scrapy/extensions/remote_control.py](scrapy/extensions/remote_control.py)
- [scrapy/utils/_deps_compat.py](scrapy/utils/_deps_compat.py)
- [scrapy/utils/ssl.py](scrapy/utils/ssl.py)
- [tests/mockserver/utils.py](tests/mockserver/utils.py)
- [tests/test_core_downloader.py](tests/test_core_downloader.py)
- [tests/test_downloadermiddleware_httpproxy.py](tests/test_downloadermiddleware_httpproxy.py)
- [tests/test_downloadermiddleware_retry.py](tests/test_downloadermiddleware_retry.py)
- [tests/test_downloaderslotssettings.py](tests/test_downloaderslotssettings.py)

</details>



This page documents Scrapy's SSL/TLS handling and proxy support for HTTP and HTTPS requests. It covers how Scrapy establishes secure connections, verifies certificates, and routes requests through proxy servers, including HTTP CONNECT tunneling and TLS context management.

## Overview

Scrapy's SSL/TLS and proxy functionality is implemented across downloader handlers and middleware components [scrapy/core/downloader/handlers/http11.py:94-112](), [scrapy/downloadermiddlewares/httpproxy.py:26-106](). The system provides a robust interface for secure communication and intermediate routing:

- **SSL/TLS connections** with configurable context factories for protocol negotiation and certificate verification [scrapy/core/downloader/contextfactory.py:44-171]().
- **HTTP and HTTPS proxies** with automatic protocol detection and tunneling support [scrapy/downloadermiddlewares/httpproxy.py:60-79]().
- **HTTP CONNECT tunneling** for routing HTTPS requests through HTTP proxies via specialized endpoints [scrapy/core/downloader/handlers/http11.py:170-197]().
- **Proxy authentication** via standard `Proxy-Authorization` headers, supporting environment variables and request-level overrides [scrapy/downloadermiddlewares/httpproxy.py:45-106]().
- **Protocol-specific handlers** such as S3, which wrap the HTTPS handler to provide authenticated secure access to cloud storage [scrapy/core/downloader/handlers/s3.py:45-80]().

Sources: [scrapy/core/downloader/handlers/http11.py:94-112](), [scrapy/core/downloader/contextfactory.py:44-171](), [scrapy/core/downloader/tls.py:37-171](), [scrapy/downloadermiddlewares/httpproxy.py:26-106]()

## SSL/TLS Configuration

### Context Factory

Scrapy uses Twisted's SSL context factory system to configure TLS behavior. The context factory is loaded at handler initialization and controls certificate verification, protocol versions, and cipher suites [scrapy/core/downloader/contextfactory.py:63-115]().

Title: TLS Context Factory and Option Resolution
```mermaid
graph TB
    subgraph "Configuration_Space"
        Settings["Settings<br/>DOWNLOADER_CLIENTCONTEXTFACTORY"]
        TLS_Min["DOWNLOAD_TLS_MIN_VERSION"]
        TLS_Max["DOWNLOAD_TLS_MAX_VERSION"]
        Ciphers["DOWNLOADER_CLIENT_TLS_CIPHERS"]
        Verify["DOWNLOAD_VERIFY_CERTIFICATES"]
    end

    subgraph "Code_Entity_Space"
        LoadFunc["_load_context_factory_from_settings()"]
        S_ContextFactory["_ScrapyClientContextFactory"]
        B_ContextFactory["BrowserLikePolicyForHTTPS"]
        TLSOptions["_ScrapyClientTLSOptions"]
        TLSOptions26["_ScrapyClientTLSOptions26"]
    end

    Settings --> LoadFunc
    TLS_Min --> LoadFunc
    TLS_Max --> LoadFunc
    Ciphers --> LoadFunc
    Verify --> LoadFunc
    
    LoadFunc --> S_ContextFactory
    LoadFunc --> B_ContextFactory
    
    S_ContextFactory -- "creatorForNetloc()" --> TLSOptions
    S_ContextFactory -- "creatorForNetloc()" --> TLSOptions26
    B_ContextFactory -- "creatorForNetloc()" --> TLSOptions
```
Sources: [scrapy/core/downloader/contextfactory.py:44-171](), [scrapy/core/downloader/tls.py:78-171]()

The context factory is initialized using settings such as `DOWNLOADER_CLIENT_TLS_CIPHERS`, `DOWNLOAD_TLS_MIN_VERSION`, and `DOWNLOAD_TLS_MAX_VERSION` [scrapy/core/downloader/contextfactory.py:44-61]().

The default implementation, `_ScrapyClientContextFactory`, implements Twisted's `IPolicyForHTTPS` interface [scrapy/core/downloader/contextfactory.py:44-45](). It provides a `creatorForNetloc()` method that returns a `ClientTLSOptions` instance (specifically `_ScrapyClientTLSOptions` or `_ScrapyClientTLSOptions26` depending on the Twisted version), which handles Server Name Indication (SNI) and certificate verification logic [scrapy/core/downloader/contextfactory.py:149-170]().

Scrapy maps protocol strings (e.g., `"TLSv1.2"`) to Twisted `TLSVersion` constants via `_TWISTED_VERSION_MAP` [scrapy/core/downloader/tls.py:70-75]().

Sources: [scrapy/core/downloader/contextfactory.py:44-171](), [scrapy/core/downloader/tls.py:70-75]()

### Certificate Verification and Logging

Scrapy uses specialized TLS options to handle certificate validation. Unlike standard Twisted options, Scrapy's variants catch `VerificationError`, `CertificateError`, and `ValueError` in their verification callbacks, logging warnings instead of immediately closing the connection when certificate verification fails or is disabled [scrapy/core/downloader/tls.py:78-112](), [scrapy/core/downloader/tls.py:120-171]().

- `_ScrapyClientTLSOptions`: Used on Twisted versions older than 26.4.0 [scrapy/core/downloader/tls.py:78-92]().
- `_ScrapyClientTLSOptions26`: Used on Twisted 26.4.0 and newer [scrapy/core/downloader/tls.py:120-134]().

Sources: [scrapy/core/downloader/tls.py:78-171](), [scrapy/utils/_deps_compat.py:1-18]()

## Proxy Configuration

### Middleware and Environment Integration

Proxy support is orchestrated through the downloader middleware stack via `HttpProxyMiddleware` [scrapy/downloadermiddlewares/httpproxy.py:26-106]().

Title: Proxy and Authentication Middleware Flow
```mermaid
graph TD
    Request["scrapy.Request"]
    
    subgraph "Code_Entity_Space"
        HttpProxyMiddleware["HttpProxyMiddleware"]
        GetProxy["_get_proxy()"]
        ParseCreds["_basic_auth_header()"]
        SetProxyMeta["_set_proxy_and_creds()<br/>(request.meta['proxy'])"]
        SetProxyAuth["_set_proxy_and_creds()<br/>(request.headers['Proxy-Authorization'])"]
    end

    Request -- "process_request(request)" --> HttpProxyMiddleware
    HttpProxyMiddleware --> GetProxy
    GetProxy --> ParseCreds
    ParseCreds --> SetProxyMeta
    ParseCreds --> SetProxyAuth
```
Sources: [scrapy/downloadermiddlewares/httpproxy.py:26-106]()

The `HttpProxyMiddleware` inspects `request.meta['proxy']` first [scrapy/downloadermiddlewares/httpproxy.py:64-66](). If absent, it queries environment variables (`http_proxy`, `https_proxy`) using `urllib.request.getproxies()` [scrapy/downloadermiddlewares/httpproxy.py:30-36](). It also respects `no_proxy` rules to bypass proxying for specific hosts [scrapy/downloadermiddlewares/httpproxy.py:70-74]().

Sources: [scrapy/downloadermiddlewares/httpproxy.py:26-106]()

### Agent Selection Logic

The internal `_ScrapyAgent` selects the appropriate Twisted agent based on the request scheme and proxy configuration [scrapy/core/downloader/handlers/http11.py:124-137]().

| Request Scheme | Proxy | Agent Used | Behavior |
|---------------|-------|------------|----------|
| `http://` | None | `Agent` | Direct connection [scrapy/core/downloader/handlers/http11.py:124-128]() |
| `http://` | `http://proxy` | `ScrapyProxyAgent` | HTTP proxy forwarding [scrapy/core/downloader/handlers/http11.py:130-132]() |
| `https://` | None | `Agent` | Direct TLS connection [scrapy/core/downloader/handlers/http11.py:124-128]() |
| `https://` | `http://proxy` | `TunnelingAgent` | CONNECT tunnel, then TLS [scrapy/core/downloader/handlers/http11.py:174-181]() |
| `https://` | `https://proxy` | `TunnelingAgent` | CONNECT tunnel, then TLS [scrapy/core/downloader/handlers/http11.py:174-181]() |

Sources: [scrapy/core/downloader/handlers/http11.py:124-197]()

### HTTP CONNECT Tunneling for HTTPS

When routing HTTPS requests through an HTTP proxy, Scrapy uses HTTP CONNECT tunneling via `TunnelingAgent` and `_TunnelingTCP4ClientEndpoint` [scrapy/core/downloader/handlers/http11.py:170-181]().

The CONNECT request includes the destination host, port, and proxy authentication headers derived from `proxyConf` [scrapy/core/downloader/handlers/http11.py:192-197](). After a successful 200 response from the proxy, the TLS handshake is initiated over the tunneled socket [scrapy/core/downloader/handlers/http11.py:184-188]().

Sources: [scrapy/core/downloader/handlers/http11.py:170-197]()

### Proxy Authentication

Proxy authentication is handled via the `Proxy-Authorization` header:

1. Credentials are parsed from proxy URLs (e.g., `http://user:pass@proxy:8080`) using `_get_proxy()` [scrapy/downloadermiddlewares/httpproxy.py:51-57]().
2. Credentials are base64-encoded via `_basic_auth_header()` [scrapy/downloadermiddlewares/httpproxy.py:45-49]() and added to `request.headers[b'Proxy-Authorization']` by `_set_proxy_and_creds()` [scrapy/downloadermiddlewares/httpproxy.py:95]().
3. For tunneled HTTPS connections, proxy credentials are sent during the `CONNECT` handshake [scrapy/core/downloader/handlers/http11.py:192-197]().

Sources: [scrapy/downloadermiddlewares/httpproxy.py:45-57](), [scrapy/downloadermiddlewares/httpproxy.py:95](), [scrapy/core/downloader/handlers/http11.py:192-197]()

## Implementation Architecture

### Connection Pooling

Scrapy uses Twisted's `HTTPConnectionPool` with `persistent=True` to maintain persistent connections [scrapy/core/downloader/handlers/http11.py:104](). The maximum persistent connections per host (`maxPersistentPerHost`) is managed according to concurrency settings [scrapy/core/downloader/handlers/http11.py:105-107]().

Sources: [scrapy/core/downloader/handlers/http11.py:94-112]()

### IP Address and Certificate Recording

For successful downloads, Scrapy records the remote IP address and server certificate in response metadata [scrapy/core/downloader/handlers/http11.py:85-92]().

| Attribute | Type | Description |
|-----------|------|-------------|
| `ip_address` | `IPv4Address` / `IPv6Address` | The remote IP address serving the request [scrapy/core/downloader/handlers/http11.py:90]() |
| `certificate` | `ssl.Certificate` | The peer TLS certificate (HTTPS only) [scrapy/core/downloader/handlers/http11.py:89]() |

Sources: [scrapy/core/downloader/handlers/http11.py:85-92]()

---

# Page: Request Fingerprinting and Deduplication

# Request Fingerprinting and Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/dupefilters.py](scrapy/dupefilters.py)
- [scrapy/utils/request.py](scrapy/utils/request.py)
- [tests/test_dupefilters.py](tests/test_dupefilters.py)
- [tests/test_utils_request.py](tests/test_utils_request.py)
- [tests/utils/bases/http_request.py](tests/utils/bases/http_request.py)
- [tests/utils/bases/http_response.py](tests/utils/bases/http_response.py)

</details>



## Purpose and Scope

This document describes Scrapy's request fingerprinting and deduplication system, which prevents duplicate requests from being processed during a crawl. Request fingerprinting generates unique identifiers for requests, while deduplication filters out requests that have already been seen.

The system is primarily orchestrated by the `Scheduler` [scrapy/core/scheduler.py:127](), which utilizes a `DUPEFILTER_CLASS` [scrapy/settings/default_settings.py:81]() to manage request state and a `REQUEST_FINGERPRINTER_CLASS` [scrapy/settings/default_settings.py:185]() to compute unique keys for those requests.

Sources: [scrapy/core/scheduler.py:127-149](), [scrapy/dupefilters.py:53-70](), [scrapy/utils/request.py:114-124](), [scrapy/settings/default_settings.py:81](), [scrapy/settings/default_settings.py:185]()

## System Overview

Request fingerprinting and deduplication work together to ensure each unique request is processed only once:

1.  **Request Fingerprinter** generates a short, unique identifier (fingerprint) from a `Request` object [scrapy/utils/request.py:137-138]().
2.  **Duplicate Filter** uses fingerprints to detect and filter duplicate requests [scrapy/dupefilters.py:140-147]().
3.  **Scheduler** invokes the duplicate filter before queueing requests via `enqueue_request` [scrapy/core/scheduler.py:101-112]().

### Data Flow and Code Entities

The following diagram maps the natural language process to specific code entities within the Scrapy framework.

Diagram: Request deduplication flow in Code Entity Space
```mermaid
flowchart LR
    subgraph "Request_Generation"
        Spider["scrapy.spiders.Spider"] --> Request["scrapy.http.Request"]
    end

    subgraph "Deduplication_Logic"
        Scheduler["scrapy.core.scheduler.Scheduler.enqueue_request()"] --> DupeFilter["scrapy.dupefilters.RFPDupeFilter.request_seen()"]
        DupeFilter --> Fingerprinter["scrapy.dupefilters.RFPDupeFilter._fingerprint()"]
        Fingerprinter --> FingerprinterImpl["scrapy.utils.request.RequestFingerprinter.fingerprint()"]
        FingerprinterImpl --> Utils["scrapy.utils.request.fingerprint()"]
        Utils --> Hash["hashlib.sha1().digest()"]
    end
    
    Request --> Scheduler
    Hash --> Decision{"Seen_in_fingerprints_Set?"}
    Decision -->|Yes| Drop["Filtered_(Dropped)"]
    Decision -->|No| Accept["Enqueued"]
    Accept --> Queue["scrapy.squeues.PickleLifoDiskQueue"]
```

Sources: [scrapy/core/scheduler.py:101-112](), [scrapy/dupefilters.py:140-147](), [scrapy/dupefilters.py:149-152](), [scrapy/utils/request.py:39-111]()

## Request Fingerprinting

### What is a Request Fingerprint

A request fingerprint is a hash that uniquely identifies the resource a request points to [scrapy/utils/request.py:48-49](). By default, Scrapy computes an SHA1 hash of the request's method, canonicalized URL, and body [scrapy/utils/request.py:118-128]().

### RequestFingerprinter Class

The `RequestFingerprinter` [scrapy/utils/request.py:118]() is the default implementation of the `RequestFingerprinterProtocol` [scrapy/utils/request.py:114]().

Diagram: Fingerprinting class relationships
```mermaid
classDiagram
    class RequestFingerprinterProtocol {
        <<interface>>
        +fingerprint(request: Request) bytes
    }
    class RequestFingerprinter {
        -self._fingerprint: function
        +from_crawler(crawler: Crawler) Self
        +fingerprint(request: Request) bytes
    }
    class FingerprintUtils {
        <<module: scrapy.utils.request>>
        +fingerprint(request, include_headers, keep_fragments) bytes
    }
    
    RequestFingerprinterProtocol <|.. RequestFingerprinter
    RequestFingerprinter ..> FingerprintUtils : calls
```

The module uses a `WeakKeyDictionary` named `_fingerprint_cache` [scrapy/utils/request.py:34]() to store computed fingerprints, ensuring that `Request` objects can be garbage collected while avoiding redundant hash calculations [scrapy/utils/request.py:34-36]().

Sources: [scrapy/utils/request.py:34-140]()

### fingerprint() Utility Function

The core logic resides in `scrapy.utils.request.fingerprint()` [scrapy/utils/request.py:39](). It performs the following steps:
1.  **Header Processing**: If `include_headers` is provided, headers are lowercased and sorted [scrapy/utils/request.py:77-81]().
2.  **Canonicalization**: The URL is canonicalized using `w3lib.url.canonicalize_url` unless `verbatim_url` is set in request meta [scrapy/utils/request.py:97-100]().
3.  **JSON Serialization**: A dictionary containing `method`, `url`, `body`, and `headers` is dumped to a JSON string with sorted keys [scrapy/utils/request.py:101-107]().
4.  **Hashing**: The JSON string is hashed using `hashlib.sha1()` [scrapy/utils/request.py:108-110]().

Sources: [scrapy/utils/request.py:39-111]()

## Duplicate Request Filtering

### RFPDupeFilter Implementation

The `RFPDupeFilter` (Request Fingerprint Dupe Filter) is the standard filter used by Scrapy [scrapy/dupefilters.py:72](). It maintains a set of fingerprints for requests it has already seen.

| Method | Role |
| :--- | :--- |
| `request_seen(request)` | Computes fingerprint and checks against `self._fingerprints` set [scrapy/dupefilters.py:140-147](). |
| `__init__(path, ...)` | Initializes the `_fingerprints` set and loads existing ones from `requests.seen` if `path` is provided [scrapy/dupefilters.py:93-120](). |
| `close(reason)` | Persists fingerprints to disk if a file is open by closing the file handle [scrapy/dupefilters.py:158-160](). |
| `log(request, spider)` | Logs filtered requests and increments `dupefilter/filtered` stat [scrapy/dupefilters.py:162-176](). |

Sources: [scrapy/dupefilters.py:72-176]()

### Persistence and JOBDIR

When the `JOBDIR` setting is active, `RFPDupeFilter` persists seen requests to a file named `requests.seen` within the job directory [scrapy/dupefilters.py:118](). This file stores each fingerprint as its 2-byte length followed by the fingerprint itself [scrapy/dupefilters.py:88-89](). This allows crawls to be paused and resumed without re-processing the same URLs [scrapy/dupefilters.py:120]().

The `RFPDupeFilter` is initialized via `from_crawler` [scrapy/dupefilters.py:132](), which pulls the `JOBDIR` path using the `_job_dir` utility [scrapy/dupefilters.py:135]().

Sources: [scrapy/dupefilters.py:33-43](), [scrapy/dupefilters.py:67-70](), [scrapy/dupefilters.py:118-120](), [scrapy/dupefilters.py:132-138](), [tests/test_dupefilters.py:140-164](), [scrapy/settings/default_settings.py:138]()

## Serialization and Storage

For persistence to function, fingerprints are stored as bytes.

| Class / Function | Serialization Method | Role in Persistence |
| :--- | :--- | :--- |
| `RFPDupeFilter` | `len(fp).to_bytes(_SIZE_BYTES, "big") + fp` [scrapy/dupefilters.py:146]() | Writes fingerprints to `requests.seen` [scrapy/dupefilters.py:146](). |
| `_read_fingerprints` | Reads 2-byte length, then fingerprint bytes [scrapy/dupefilters.py:33-43]() | Reads fingerprints from `requests.seen` [scrapy/dupefilters.py:120](). |
| `request_from_dict` | Factory function [scrapy/utils/request.py:166]() | Reconstructs `Request` objects from serializable dicts [scrapy/utils/request.py:166-178](). |

Sources: [scrapy/dupefilters.py:33-43](), [scrapy/dupefilters.py:120](), [scrapy/dupefilters.py:146](), [scrapy/utils/request.py:166-179]()

## Integration with Request Types

Different request types contribute to fingerprints based on how they modify the base `Request` object.

### Body-based Fingerprinting
Since `fingerprint()` includes the request body [scrapy/utils/request.py:104](), requests with different bodies (like `POST` requests with different form data or JSON payloads) result in unique fingerprints.

### Canonicalization
The `canonicalize_url` function ensures that URLs with the same parameters in different orders (e.g., `?id=111&cat=222` vs `?cat=222&id=111`) produce the same fingerprint [scrapy/utils/request.py:48-52]().

Sources: [scrapy/utils/request.py:48-52](), [scrapy/utils/request.py:97-110](), [tests/test_utils_request.py:161-166]()

## Configuration Summary

| Component | Class / Implementation | Purpose |
| :--- | :--- | :--- |
| `DUPEFILTER_CLASS` | `scrapy.dupefilters.RFPDupeFilter` [scrapy/settings/default_settings.py:81]() | Class used for duplicate detection. |
| `REQUEST_FINGERPRINTER_CLASS` | `scrapy.utils.request.RequestFingerprinter` [scrapy/settings/default_settings.py:185]() | Class used to generate unique request hashes. |
| `DUPEFILTER_DEBUG` | Boolean check in `from_crawler` [scrapy/dupefilters.py:133]() | If `True`, logs all filtered requests; otherwise logs only the first [scrapy/dupefilters.py:162-176](). |

Sources: [scrapy/dupefilters.py:133](), [scrapy/dupefilters.py:162-176](), [scrapy/utils/request.py:118](), [scrapy/settings/default_settings.py:81](), [scrapy/settings/default_settings.py:82](), [scrapy/settings/default_settings.py:185]()

---

# Page: Link Extraction and URL Handling

# Link Extraction and URL Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/link-extractors.rst](docs/topics/link-extractors.rst)
- [scrapy/link.py](scrapy/link.py)
- [scrapy/linkextractors/__init__.py](scrapy/linkextractors/__init__.py)
- [scrapy/linkextractors/lxmlhtml.py](scrapy/linkextractors/lxmlhtml.py)
- [scrapy/spidermiddlewares/referer.py](scrapy/spidermiddlewares/referer.py)
- [scrapy/utils/url.py](scrapy/utils/url.py)
- [tests/test_downloadermiddleware_stats.py](tests/test_downloadermiddleware_stats.py)
- [tests/test_link.py](tests/test_link.py)
- [tests/test_linkextractors.py](tests/test_linkextractors.py)
- [tests/test_logstats.py](tests/test_logstats.py)
- [tests/test_spidermiddleware_referer.py](tests/test_spidermiddleware_referer.py)
- [tests/test_utils_url.py](tests/test_utils_url.py)

</details>



This page documents Scrapy's mechanisms for extracting links from responses and creating follow-up requests. It covers the `LinkExtractor` system, filtering rules, and internal URL handling utilities.

## Overview

Scrapy provides specialized classes and utilities to handle web links:
1.  **Link Extractors**: Classes like `LxmlLinkExtractor` designed to extract and filter sets of links from responses based on predefined rules [scrapy/linkextractors/lxmlhtml.py:176-215]().
2.  **URL Utilities**: Low-level functions for domain matching, scheme guessing, and URL stripping [scrapy/utils/url.py:1-167]().
3.  **Link Objects**: A container class representing an extracted hyperlink with its associated metadata [scrapy/link.py:9-41]().
4.  **Referrer Policies**: Logic for determining the `Referer` header sent with extracted links [scrapy/spidermiddlewares/referer.py:50-108]().

Sources: [scrapy/linkextractors/lxmlhtml.py:176-215](), [scrapy/utils/url.py:1-167](), [scrapy/link.py:9-41](), [scrapy/spidermiddlewares/referer.py:50-108]()

## Link Extraction Architecture

The link extraction system separates the logic of parsing the DOM from the logic of filtering the resulting URLs. `LxmlParserLinkExtractor` handles the low-level iteration over HTML elements and attribute extraction [scrapy/linkextractors/lxmlhtml.py:72-102](), while `LxmlLinkExtractor` provides the high-level API for filtering and normalization [scrapy/linkextractors/lxmlhtml.py:176-215]().

### Link Extraction Entity Map

Title: "Link Extraction Code Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        Rules["Filtering Rules<br/>(allow, deny, domains)"]
        Extraction["Link Extraction<br/>(tags, attributes)"]
        Output["Extracted Links"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        LLE["LxmlLinkExtractor<br/>scrapy/linkextractors/lxmlhtml.py"]
        LPLE["LxmlParserLinkExtractor<br/>scrapy/linkextractors/lxmlhtml.py"]
        Link["Link Object<br/>scrapy/link.py"]
        MatchFunc["_matches()<br/>scrapy/linkextractors/__init__.py:119-120"]
        ValidURL["_is_valid_url()<br/>scrapy/linkextractors/__init__.py:123-124"]
    end

    Rules --> LLE
    Extraction --> LPLE
    LLE --> LPLE
    LLE --> MatchFunc
    LPLE --> ValidURL
    LPLE --> Link
    Link --> Output
```

Sources: [scrapy/linkextractors/lxmlhtml.py:72-170](), [scrapy/linkextractors/__init__.py:1-133](), [scrapy/link.py:9-27]()

## LxmlLinkExtractor

`LxmlLinkExtractor` is the primary implementation for link extraction. It uses `lxml.html` for robust parsing and provides extensive filtering capabilities. For convenience, it is aliased as `LinkExtractor` in the `scrapy.linkextractors` package [scrapy/linkextractors/__init__.py:128-132]().

### Configuration Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `allow` | Regex | Absolute URLs must match these regexes to be extracted [scrapy/linkextractors/lxmlhtml.py:180](). |
| `deny` | Regex | URLs matching these are excluded; has precedence over `allow` [scrapy/linkextractors/lxmlhtml.py:185](). |
| `allow_domains` | Iterable | Only extract links from these domains [scrapy/linkextractors/lxmlhtml.py:191](). |
| `deny_domains` | Iterable | Ignore links from these domains [scrapy/linkextractors/lxmlhtml.py:194](). |
| `tags` | Iterable | HTML tags to consider (default: `a`, `area`) [scrapy/linkextractors/lxmlhtml.py:208](). |
| `attrs` | Iterable | Attributes to scan (default: `href`) [scrapy/linkextractors/lxmlhtml.py:210](). |
| `unique` | bool | Whether to deduplicate extracted links (default: `True`) [scrapy/linkextractors/lxmlhtml.py:214](). |
| `deny_extensions` | Iterable | Extensions to ignore (defaults to `IGNORED_EXTENSIONS`) [scrapy/linkextractors/lxmlhtml.py:199](). |

Sources: [scrapy/linkextractors/lxmlhtml.py:176-215](), [scrapy/linkextractors/__init__.py:128-132]()

## Link Objects

The `Link` class represents an extracted hyperlink. It is a lightweight container defined using `__slots__` for memory efficiency [scrapy/link.py:29]().

### Attributes
- `url`: The absolute URL string. Must be a `str` object [scrapy/link.py:34-37]().
- `text`: The anchor text extracted from the tag [scrapy/link.py:38]().
- `fragment`: The URL fragment (the part after `#`) [scrapy/link.py:39]().
- `nofollow`: Boolean indicating if `rel="nofollow"` was present on the tag [scrapy/link.py:40]().

Sources: [scrapy/link.py:9-41]()

## URL Handling Utilities

Scrapy provides several internal utilities for URL manipulation in `scrapy.utils.url`.

### Key Functions

- `url_is_from_any_domain(url, domains)`: Returns `True` if the URL's netloc matches or ends with any of the provided domains [scrapy/utils/url.py:23-28]().
- `url_is_from_spider(url, spider)`: Checks if a URL belongs to a spider based on its `name` and `allowed_domains` [scrapy/utils/url.py:49-51]().
- `url_has_any_extension(url, extensions)`: Checks if the URL path ends with specific extensions [scrapy/utils/url.py:54-57]().
- `strip_url(url, ...)`: Strips credentials, default ports, or fragments from a URL string [scrapy/utils/url.py:121-167]().
- `add_http_if_no_scheme(url)`: Defaults to `http://` if no scheme is present [scrapy/utils/url.py:60-68]().
- `guess_scheme(url)`: Guesses between `file://` (for filesystem-like paths) and `http://` [scrapy/utils/url.py:113-118]().

### URL Utility Data Flow

Title: "URL Processing Flow"
```mermaid
graph LR
    subgraph "InputHandling" ["Input Handling"]
        Raw["Raw URL String"]
        Guess["guess_scheme()<br/>scrapy/utils/url.py:113"]
    end

    subgraph "DomainValidation" ["Domain Validation"]
        DomainCheck["url_is_from_any_domain()<br/>scrapy/utils/url.py:23"]
        SpiderCheck["url_is_from_spider()<br/>scrapy/utils/url.py:49"]
    end

    subgraph "Normalization" ["Normalization"]
        Strip["strip_url()<br/>scrapy/utils/url.py:121"]
        ExtCheck["url_has_any_extension()<br/>scrapy/utils/url.py:54"]
    end

    Raw --> Guess
    Guess --> DomainCheck
    DomainCheck --> SpiderCheck
    SpiderCheck --> Strip
    Strip --> ExtCheck
```

Sources: [scrapy/utils/url.py:1-167]()

## Referrer Policies

When links are followed, Scrapy uses `RefererMiddleware` to populate the `Referer` header [scrapy/spidermiddlewares/referer.py:1-4](). This is governed by `ReferrerPolicy` classes that implement W3C standards [scrapy/spidermiddlewares/referer.py:50-108]().

| Policy | Description |
| :--- | :--- |
| `NoReferrerPolicy` | Omit header entirely [scrapy/spidermiddlewares/referer.py:109-123](). |
| `SameOriginPolicy` | Only send referrer for same-origin requests [scrapy/spidermiddlewares/referer.py:147-163](). |
| `OriginPolicy` | Only send the origin (scheme, host, port) [scrapy/spidermiddlewares/referer.py:166-180](). |
| `NoReferrerWhenDowngradePolicy` | Default behavior: omit if downgrading from HTTPS to HTTP [scrapy/spidermiddlewares/referer.py:124-146](). |
| `StrictOriginPolicy` | Sends origin for TLS-protected to trustworthy URLs, or non-TLS to any origin. No referrer for TLS to non-trustworthy URLs [scrapy/spidermiddlewares/referer.py:183-192](). |
| `OriginWhenCrossOriginPolicy` | Sends full URL for same-origin, origin for cross-origin [scrapy/spidermiddlewares/referer.py:204-220](). |
| `StrictOriginWhenCrossOriginPolicy` | Sends full URL for same-origin, origin for cross-origin, but only if TLS-protected to trustworthy URL [scrapy/spidermiddlewares/referer.py:223-242](). |
| `UnsafeUrlPolicy` | Always sends full URL, even for downgrades [scrapy/spidermiddlewares/referer.py:245-258](). |
| `ScrapyDefaultPolicy` | Scrapy's default policy, which is `NoReferrerWhenDowngradePolicy` with additional filtering for local schemes like `s3://` [scrapy/spidermiddlewares/referer.py:261-275](). |

Sources: [scrapy/spidermiddlewares/referer.py:1-275]()

## Ignored Extensions

Scrapy maintains a list of common file extensions that are typically not followed during crawling, such as archives, images, audio, video, and office documents [scrapy/linkextractors/__init__.py:18-116](). These are used by default in `LxmlLinkExtractor` via the `deny_extensions` parameter [scrapy/linkextractors/lxmlhtml.py:216-219]().

Sources: [scrapy/linkextractors/__init__.py:18-116](), [scrapy/linkextractors/lxmlhtml.py:216-219]()

---

# Page: Item Processing

# Item Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/item-pipeline.rst](docs/topics/item-pipeline.rst)
- [docs/topics/signals.rst](docs/topics/signals.rst)
- [scrapy/item.py](scrapy/item.py)
- [scrapy/signals.py](scrapy/signals.py)
- [tests/test_item.py](tests/test_item.py)

</details>



Item processing encompasses the complete lifecycle of structured data extraction in Scrapy, from the moment a spider yields an item through validation, transformation, storage, and export. This page provides an architectural overview of how items flow through the system.

For information about request/response handling, see [Request and Response](#5). For spider development details, see [Spider Development](#8).

## Purpose and Scope

Item processing in Scrapy consists of four main stages:

1.  **Item Definition**: Defining the structure of scraped data using various item types like `scrapy.item.Item` [scrapy/item.py:72-92]().
2.  **Item Loading**: Populating items with extracted data using field processors via `ItemLoader`.
3.  **Item Pipeline Processing**: Validating, transforming, and filtering items through sequential pipeline components [docs/topics/item-pipeline.rst:7-13]().
4.  **Item Export**: Serializing and storing items to various output formats using `FeedExporter`.

This page covers the high-level architecture and data flow. For detailed information about each component, see the sub-pages: [Item Types](#6.1), [Item Loaders](#6.2), [Item Pipelines](#6.3), [Media Pipelines](#6.4), [Feed Exports](#6.5), and [Item Exporters](#6.6).

Sources: [docs/topics/item-pipeline.rst:7-13](), [scrapy/item.py:72-92]()

## System Architecture

The following diagram illustrates the path an item takes from extraction in a Spider to final export, mapping natural language concepts to code entities.

**Item Flow Diagram**
```mermaid
graph TB
    subgraph SpiderLayer ["Spider Layer"]
        Spider["Spider parse() callback"]
        ItemDef["Item Object dict, scrapy.Item, dataclass, etc."]
        ItemLoader["scrapy.loader.ItemLoader (Optional)"]
    end
    
    subgraph ScraperLayer ["Scraper Layer"]
        Scraper["Scraper scrapy.core.scraper.Scraper"]
        ItemProcessor["ItemPipelineManager ITEM_PIPELINES setting"]
    end
    
    subgraph PipelineLayer ["Pipeline Layer"]
        Pipeline1["CustomPipeline1 process_item()"]
        Pipeline2["CustomPipeline2 process_item()"]
        MediaPipeline["MediaPipeline FilesPipeline/ImagesPipeline"]
    end
    
    subgraph ExportLayer ["Export Layer"]
        FeedExporter["FeedExporter scrapy.extensions.feedexport.FeedExporter"]
        Exporter["ItemExporter scrapy.exporters.BaseItemExporter"]
        Storage["FeedStorage scrapy.extensions.feedexport.IFeedStorage"]
    end
    
    Spider -->|yields| ItemDef
    ItemLoader -->|populates| ItemDef
    ItemDef -->|scraped item| Scraper
    Scraper -->|process_item()| ItemProcessor
    ItemProcessor -->|sequential| Pipeline1
    Pipeline1 --> Pipeline2
    Pipeline2 --> MediaPipeline
    MediaPipeline -->|item or DropItem| Scraper
    Scraper -->|item_scraped signal| FeedExporter
    FeedExporter -->|exports using| Exporter
    Exporter -->|writes to| Storage
```

Sources: [docs/topics/item-pipeline.rst:7-13](), [scrapy/signals.py:25]()

## Item Types and Structure

Scrapy supports multiple item types to allow spiders to yield simple Python `dict` objects, `scrapy.Item` instances, or modern structures like `dataclasses`, `attrs`, and `Pydantic` models. The `itemadapter` library provides a unified interface for these different item types.

| Item Type | Description | Implementation |
| :--- | :--- | :--- |
| `dict` | Plain Python dictionary | Native `dict` |
| `scrapy.Item` | Feature-complete item class | `scrapy.item.Item` [scrapy/item.py:72-92]() |
| `dataclass` | Python 3.7+ dataclasses | `dataclasses.dataclass` |
| `attrs` | Third-party attrs library | `attr.s` objects |
| `pydantic` | Pydantic models | `BaseModel` |

The `Field` class is used to define metadata for fields within a `scrapy.Item` [scrapy/item.py:24-26](). `scrapy.Item` uses a metaclass `ItemMeta` to handle these field definitions and maintain field order based on definition order [scrapy/item.py:47-69](), [scrapy/item.py:99-106](). Redefining a field in a subclass keeps the position of its first definition while taking new metadata [tests/test_item.py:151-165]().

For details, see [Item Types](#6.1).

Sources: [scrapy/item.py:24-106](), [tests/test_item.py:10-165]()

## Item Loading Pipeline

`ItemLoader` provides a mechanism to populate items by applying processors to scraped data. It separates extraction logic (using `Selectors`) from data cleaning logic (using `Processors`).

**Item Loading Sequence**
```mermaid
sequenceDiagram
    participant Spider
    participant ItemLoader as "scrapy.loader.ItemLoader"
    participant InProc as "Input Processor"
    participant OutProc as "Output Processor"
    participant Item as "Item Object"
    
    Spider->>ItemLoader: add_xpath('field', '//path')
    ItemLoader->>InProc: process raw value
    InProc-->>ItemLoader: processed value list
    Note over ItemLoader: Values stored internally as lists
    Spider->>ItemLoader: load_item()
    ItemLoader->>OutProc: process value list
    OutProc-->>ItemLoader: final value
    ItemLoader->>Item: populate field
    ItemLoader-->>Spider: populated item
```

Key features include **Input Processors** for cleaning data as it is received and **Output Processors** for finalizing the field data when the item is loaded. Collected data is internally stored as lists to allow multiple values per field.

For details, see [Item Loaders](#6.2).

Sources: [scrapy/item.py:108-121]()

## Item Pipeline Processing

After an item is scraped by a spider, it is sent to the Item Pipeline, which processes it through several components that are executed sequentially [docs/topics/item-pipeline.rst:7-8](). Each pipeline component is a Python class implementing the `process_item(self, item)` method, which must return an item or raise a `DropItem` exception [docs/topics/item-pipeline.rst:29-40](). Pipelines can also implement `open_spider(self)` and `close_spider(self)` for setup and teardown tasks [docs/topics/item-pipeline.rst:46-60](). Typical uses include data cleansing, validation, duplicate checking, and storing items in a database [docs/topics/item-pipeline.rst:15-21]().

For details, see [Item Pipelines](#6.3).

Sources: [docs/topics/item-pipeline.rst:7-60]()

## Media Pipeline Architecture

Media pipelines handle binary content like files and images. They automatically manage the download lifecycle and avoid redundant downloads.

*   **FilesPipeline**: Handles generic file downloads.
*   **ImagesPipeline**: Extends functionality for image-specific features like thumbnail generation and format conversion.

For details, see [Media Pipelines](#6.4).

Sources: [docs/topics/media-pipeline.rst:1-30]()

## Feed Export and Serialization

The `FeedExporter` extension serializes items into various formats and stores them using different backends. Scrapy provides built-in support for common formats and allows for custom exporters.

**Item Exporter Hierarchy**
```mermaid
graph TD
    Base["scrapy.exporters.BaseItemExporter"]
    Json["scrapy.exporters.JsonItemExporter"]
    JsonLines["scrapy.exporters.JsonLinesItemExporter"]
    Csv["scrapy.exporters.CsvItemExporter"]
    Xml["scrapy.exporters.XmlItemExporter"]
    Pickle["scrapy.exporters.PickleItemExporter"]
    Marshal["scrapy.exporters.MarshalItemExporter"]
    Pprint["scrapy.exporters.PprintItemExporter"]
    
    Base --> Json
    Base --> JsonLines
    Base --> Csv
    Base --> Xml
    Base --> Pickle
    Base --> Marshal
    Base --> Pprint
```

| Exporter | Format | Class |
| :--- | :--- | :--- |
| JSON | Multi-item array | `JsonItemExporter` [scrapy/exporters.py:149-186]() |
| JSON Lines | JSON Lines | `JsonLinesItemExporter` [scrapy/exporters.py:136-147]() |
| CSV | Comma Separated Values | `CsvItemExporter` [scrapy/exporters.py:30-36]() |
| XML | XML elements | `XmlItemExporter` [scrapy/exporters.py:30-36]() |
| Pickle | Python pickle format | `PickleItemExporter` [scrapy/exporters.py:30-36]() |
| Marshal | Python marshal format | `MarshalItemExporter` [scrapy/exporters.py:30-36]() |
| Pretty Print | Human-readable representation | `PprintItemExporter` [scrapy/exporters.py:30-36]() |

Item exporters inherit from `BaseItemExporter` [scrapy/exporters.py:42-60]() and implement `export_item(self, item)` [scrapy/exporters.py:61-62](). They can be configured with `fields_to_export`, `encoding`, and `export_empty_fields` [scrapy/exporters.py:53-56](). Field serialization can be customized by declaring a `serializer` in the field metadata or by overriding `serialize_field()` in a custom exporter [docs/topics/exporters.rst:91-138]().

For details, see [Feed Exports](#6.5) and [Item Exporters](#6.6).

Sources: [scrapy/exporters.py:30-186](), [docs/topics/exporters.rst:91-138]()

---

# Page: Item Types

# Item Types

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
- [scrapy/item.py](scrapy/item.py)
- [tests/test_item.py](tests/test_item.py)

</details>



This page documents the supported item types in Scrapy (`dict`, `scrapy.Item`, dataclass, attrs, Pydantic) and how they are unified under the `itemadapter` library [docs/topics/items.rst:21-27](). It covers the internal implementation of `scrapy.item.Item`, `scrapy.item.Field`, and the `scrapy.item.ItemMeta` metaclass [scrapy/item.py:24-70](), as well as how alternative item containers integrate with Scrapy pipelines and exporters [docs/topics/items.rst:13-17]().

---

## Overview and Supported Item Types

In Scrapy, a spider callback yields structured data as *items* [docs/topics/items.rst:10-12](). Scrapy supports multiple item types through the `itemadapter` library [docs/topics/items.rst:21-27](). Any object recognized by `itemadapter` can be passed to item pipelines and exporters [scrapy/item.py:74-79]().

| Type | Package required | Field schema enforced | Field metadata | Type validation |
|---|---|---|---|---|
| `dict` | stdlib | No | No | No |
| `scrapy.Item` subclass | scrapy | Yes | Yes (`Field`) | No |
| `@dataclass` | stdlib | Yes | Via `dataclasses.field` | No (annotations only) |
| `@attr.s` | `attrs` | Yes | Via `attr.ib` | No |
| Pydantic `BaseModel` | `pydantic` | Yes | Via `pydantic.Field` | Yes (runtime) |

Sources: [scrapy/item.py:72-92](), [docs/topics/items.rst:21-27]()

---

## Item Type Architecture and Data Flow

The following diagram bridges the natural language concepts of scraping data to the concrete code entities handling item types and adapter normalization.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        spiderCallbackNL["Spider yields structured data"]
        itemNormalizationNL["Normalize item access"]
    end

    subgraph "CodeEntitySpace"
        spiderCallbackCE["Spider.parse (docs/intro/overview.rst:36-41)"]
        scraperCE["Scraper (scrapy/core/scraper.py)"]
        itemadapterCE["itemadapter.ItemAdapter (external)"]
        
        dictType["dict (docs/topics/items.rst:31-37)"]
        itemType["scrapy.item.Item (scrapy/item.py:72-92)"]
        dataclassType["dataclasses.dataclass (docs/topics/items.rst:79-107)"]
        attrsType["attr.s (docs/topics/items.rst:109-138)"]
        pydanticType["pydantic.BaseModel (docs/topics/items.rst:140-178)"]
    end

    spiderCallbackNL -- "emits" --> spiderCallbackCE
    itemNormalizationNL -- "handled by" --> itemadapterCE

    spiderCallbackCE --> scraperCE
    scraperCE --> itemadapterCE
    itemadapterCE --> dictType
    itemadapterCE --> itemType
    itemadapterCE --> dataclassType
    itemadapterCE --> attrsType
    itemadapterCE --> pydanticType
```

Sources: [scrapy/item.py:72-92](), [docs/topics/items.rst:21-27](), [docs/intro/overview.rst:36-41]()

---

## The `Item` Class and Metaclass Machinery

Defined in [scrapy/item.py:24-155](), `Item` is Scrapy's native item container. It inherits from `MutableMapping[str, Any]` and `object_ref`, using `ItemMeta` as its metaclass [scrapy/item.py:72]().

### Key Classes and Functions

- `Field`: A plain subclass of `dict` used to declare metadata for fields [scrapy/item.py:24-25]().
- `_ordered_field_names(cls)`: Helper function that traverses `__mro__` in reverse order to collect declared `Field` attributes in definition order [scrapy/item.py:28-44]().
- `ItemMeta`: Metaclass that extracts `Field` attributes, populates the `fields` dictionary, and cleans up class attributes [scrapy/item.py:47-70]().
- `Item`: Base container class implementing mapping methods, attribute access restrictions, and memory leak tracking via `object_ref` [scrapy/item.py:72-155]().

**`Item` internal class structure:**

```mermaid
classDiagram
    class MutableMapping {
        <<ABC>>
    }
    class object_ref {
        <<mixin>>
    }
    class ItemMeta {
        <<metaclass>>
        +__new__(mcs, class_name, bases, attrs)
    }
    class Item {
        +dict fields
        -dict _values
        +__init__(*args, **kwargs)
        +__getitem__(key)
        +__setitem__(key, value)
        +__delitem__(key)
        +__getattr__(name)
        +__setattr__(name, value)
        +__len__()
        +__iter__()
        +keys()
        +__repr__()
        +copy()
        +deepcopy()
    }
    class Field {
        <<dict subclass>>
    }

    MutableMapping <|-- Item
    object_ref <|-- Item
    ItemMeta ..> Item : "metaclass"
    Item "1" *-- "n" Field : "stores metadata in fields"
```

Sources: [scrapy/item.py:24-155]()

### Metaclass Initialization Flow

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        itemDefinitionNL["Define Item subclass with Fields"]
        fieldOrderNL["Preserve field definition order"]
    end

    subgraph "CodeEntitySpace"
        itemSubclass["class MyItem(scrapy.Item): ..."]
        itemMetaNew["ItemMeta.__new__ (scrapy/item.py:53-69)"]
        orderedFieldNames["_ordered_field_names(cls) (scrapy/item.py:28-44)"]
        fieldClass["Field (scrapy/item.py:24-25)"]
        itemFieldsAttr["Item.fields attribute (scrapy/item.py:106)"]
    end

    itemDefinitionNL -- "leads to" --> itemSubclass
    itemSubclass -- "invokes" --> itemMetaNew
    itemMetaNew -- "calls" --> orderedFieldNames
    orderedFieldNames -- "identifies" --> fieldClass
    orderedFieldNames -- "populates" --> itemFieldsAttr
    fieldOrderNL -- "ensured by" --> orderedFieldNames
```

Sources: [scrapy/item.py:28-70](), [tests/test_item.py:143-166]()

---

## Alternative Item Types

Scrapy natively integrates with alternative data container specifications through `itemadapter`:

### 1. Dictionaries (`dict`)
Plain Python dictionaries are supported directly without any declaration overhead, though they lack schema validation and field-level metadata [docs/topics/items.rst:31-37]().

### 2. Dataclass Objects (`dataclass`)
Standard library `@dataclass` classes provide typed fields and metadata via `dataclasses.field` [docs/topics/items.rst:79-107](). When used with `ItemLoader`, fields should be defined with default values (e.g., `field(default=None)`) to support incremental population [docs/topics/loaders.rst:93-112]().

### 3. Attrs Objects (`attr.s`)
Classes decorated with `@attr.s` from the `attrs` library are supported [docs/topics/items.rst:109-138](). Metadata can be attached using `attr.ib(metadata={...})` [docs/topics/items.rst:120-123]().

### 4. Pydantic Models (`BaseModel`)
Pydantic models provide runtime type validation and automatic data conversion [docs/topics/items.rst:140-178](). Unlike other item types, Pydantic models validate types at assignment and runtime, raising validation errors for malformed data [docs/topics/items.rst:175-178]().

Sources: [docs/topics/items.rst:31-178](), [docs/topics/loaders.rst:88-112]()

---

## Item Adapter Normalization Flow

When items flow from spiders into the Scraper core and Item Pipelines, `ItemAdapter` wraps the underlying object to provide a unified mapping interface.

```mermaid
flowchart LR
    spider["Spider (docs/intro/tutorial.rst:100-110)"]
    scraper["Scraper (scrapy/core/scraper.py)"]
    adapter["ItemAdapter (external)"]
    pipeline["Item Pipeline (docs/topics/exporters.rst:38-73)"]

    spider -- "yields item" --> scraper
    scraper -- "instantiates" --> adapter
    adapter -- "uniform access methods" --> pipeline
```

Sources: [scrapy/item.py:72-92](), [docs/topics/items.rst:13-17](), [docs/intro/tutorial.rst:100-110](), [docs/topics/exporters.rst:38-73]()

---

# Page: Item Loaders

# Item Loaders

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
- [scrapy/exporters.py](scrapy/exporters.py)
- [scrapy/loader/__init__.py](scrapy/loader/__init__.py)
- [tests/test_exporters.py](tests/test_exporters.py)
- [tests/test_loader.py](tests/test_loader.py)

</details>



`ItemLoader` provides a convenient mechanism for populating scraped :ref:`items <topics-items>` incrementally from selector-based data extraction. Instead of directly assigning extracted values to item fields, loaders collect values through `add_xpath()`, `add_css()`, and `add_value()` methods, process them through input processors, and apply output processors during `load_item()` to produce final field values. [docs/topics/loaders.rst:10-17](), [scrapy/loader/__init__.py:20-25]()

Item loaders separate data extraction (XPath/CSS queries) from data transformation (processors), enabling reuse of cleaning logic across spiders and source formats without becoming a maintenance burden. [docs/topics/loaders.rst:19-21](), [scrapy/loader/__init__.py:20-23]()

---

## Overview

The loader workflow consists of three distinct phases:

1.  **Collection**: Values extracted via `add_xpath()`, `add_css()`, or `add_value()` pass through the field's input processor immediately and accumulate in an internal `_values` dict. [docs/topics/loaders.rst:120-123](), [tests/test_loader.py:157-160]()
2.  **Storage**: Collected data is internally stored as lists, allowing multiple values from different locations to be added to the same field. [docs/topics/loaders.rst:41-42](), [tests/test_loader.py:162-166]()
3.  **Finalization**: `load_item()` passes each field's accumulated list of values through its output processor and assigns the result to the item. [docs/topics/loaders.rst:125-129](), [tests/test_loader.py:64-72]()

Title: "Item Loader Data Flow"
```mermaid
flowchart LR
    SEL["Selector (scrapy.selector.Selector)"] -->|"add_xpath(field, xpath)"| IP["input_processor (MapCompose/Compose)"]
    IP --> BUF["_values[field] (list)"]
    SEL -->|"add_css(field, css)"| IP
    SEL -->|"add_value(field, val)"| IP
    BUF -->|"load_item()"| OP["output_processor (TakeFirst/Join)"]
    OP --> ITEM["item[field] (scrapy.item.Item/dataclass/dict)"]
```

Sources: [docs/topics/loaders.rst:135-142](), [scrapy/loader/__init__.py:20-30](), [tests/test_loader.py:64-72](), [tests/test_loader.py:157-166]()

---

## Class Hierarchy

`scrapy.loader.ItemLoader` extends the base `itemloaders.ItemLoader` library. The Scrapy subclass adds response-aware initialization and Scrapy-specific default classes for items and selectors. [docs/topics/loaders.rst:23-25](), [scrapy/loader/__init__.py:20-25]()

Title: "ItemLoader Class Relationship"
```mermaid
classDiagram
    class itemloaders_ItemLoader {
        +__init__(item, selector, **context)
        +add_xpath(field, xpath, *processors, re)
        +add_css(field, css, *processors, re)
        +add_value(field, value, *processors, re)
        +replace_xpath(field, xpath, *processors, re)
        +replace_css(field, css, *processors, re)
        +replace_value(field, value, *processors, re)
        +get_xpath(field, xpath, *processors, re)
        +get_css(field, css, *processors, re)
        +get_value(field, value, *processors, re)
        +load_item()
        +nested_xpath(xpath)
        +nested_css(css)
        +get_output_value(field_name)
        +get_collected_values(field_name)
        +dict _values
        +dict context
        +Selector selector
    }
    class scrapy_loader_ItemLoader {
        +type default_item_class = Item
        +type default_selector_class = Selector
        +__init__(item, selector, response, parent, **context)
    }
    itemloaders_ItemLoader <|-- scrapy_loader_ItemLoader
```

Scrapy-specific additions to the base loader:

| Feature | Implementation |
| :--- | :--- |
| `response` argument | If provided, `default_selector_class(response)` creates the selector automatically. [scrapy/loader/__init__.py:100-104]() |
| `default_item_class` | Defaults to `scrapy.item.Item` instead of a plain `dict`. [scrapy/loader/__init__.py:89]() |
| `default_selector_class` | Defaults to `scrapy.selector.Selector` for better integration with Response objects. [scrapy/loader/__init__.py:90]() |

Sources: [docs/topics/loaders.rst:58-65](), [scrapy/loader/__init__.py:20-106]()

---

## Initialization

`ItemLoader.__init__()` accepts several parameters to bind the loader to a specific item and data source. [scrapy/loader/__init__.py:92-99]()

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `item` | item object or `None` | Item instance (dict, scrapy.Item, dataclass). If `None`, `default_item_class()` is used. [docs/topics/loaders.rst:30-34](), [scrapy/loader/__init__.py:42-43]() |
| `selector` | `Selector` or `None` | Selector for XPath/CSS queries. Takes precedence over `response`. [scrapy/loader/__init__.py:32-35]() |
| `response` | `Response` or `None` | Response object used to construct the selector if `selector` is `None`. [scrapy/loader/__init__.py:37-40]() |
| `parent` | `ItemLoader` or `None` | Parent loader for nested loaders. [scrapy/loader/__init__.py:97]() |
| `**context` | keyword args | Arbitrary key/value pairs stored in `loader.context` for use in processors. [scrapy/loader/__init__.py:45-46]() |

Initialization logic in code:

```python
# From scrapy/loader/__init__.py:100-106
if selector is None and response is not None:
    try:
        selector = self.default_selector_class(response)
    except AttributeError:
        selector = None
context.update(response=response)
super().__init__(item=item, selector=selector, parent=parent, **context)
```

Sources: [docs/topics/loaders.rst:58-65](), [scrapy/loader/__init__.py:92-106]()

---

## Collection Methods

Collection methods extract values and pass them through input processors before accumulating in the internal `_values` storage. [docs/topics/loaders.rst:120-123](), [tests/test_loader.py:157-160]()

### Add Methods

`add_*` methods append to existing values for a field: [docs/topics/loaders.rst:60-64](), [tests/test_loader.py:100-108]()

| Method | Value Source |
| :--- | :--- |
| `add_xpath(field, xpath)` | Extracts data using the provided XPath expression. [docs/topics/loaders.rst:60-61]() |
| `add_css(field, css)` | Extracts data using the provided CSS selector. [docs/topics/loaders.rst:78-79]() |
| `add_value(field, value)` | Collects a literal value (e.g., "today", `True`). [docs/topics/loaders.rst:80-81]() |

### Replace Methods

`replace_*` methods (e.g., `replace_xpath`) clear the current values in `_values[field_name]` before adding new data, effectively overwriting previous extractions for that field.

### Get Methods

`get_output_value(field_name)` returns the processed value for a field (after output processor) without removing it from the loader's internal state. [tests/test_loader.py:138-146]()

Sources: [docs/topics/loaders.rst:60-81](), [tests/test_loader.py:100-146](), [tests/test_loader.py:157-160]()

---

## Input and Output Processors

Each field in an Item Loader is associated with two processor stages. [docs/topics/loaders.rst:117-129]()

| Processor Type | Invocation | Input | Output | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **Input processor** | Every `add_*()` call | Iterable of extracted values | Processed values (iterable) | Clean, filter, or transform raw extractions. |
| **Output processor** | Once in `load_item()` | List of all accumulated values | Final field value (any type) | Select the first value, join strings, etc. |

Title: "Processor Execution Sequence"
```mermaid
sequenceDiagram
    participant Spider
    participant Loader as "scrapy.loader.ItemLoader"
    participant InputProc as "input_processor"
    participant ValuesDict as "_values dict"
    participant OutputProc as "output_processor"
    participant Item as "scrapy.item.Item"

    Spider->>Loader: add_xpath("name", xpath1)
    Loader->>InputProc: [raw_val1, raw_val2]
    InputProc-->>Loader: [clean1, clean2]
    Loader->>ValuesDict: _values["name"].extend([clean1, clean2])

    Spider->>Loader: add_xpath("name", xpath2)
    Loader->>InputProc: [raw_val3]
    InputProc-->>Loader: [clean3]
    Loader->>ValuesDict: _values["name"].extend([clean3])

    Spider->>Loader: load_item()
    Loader->>ValuesDict: get _values["name"]
    ValuesDict-->>Loader: [clean1, clean2, clean3]
    Loader->>OutputProc: [clean1, clean2, clean3]
    OutputProc-->>Loader: "final_value"
    Loader->>Item: item["name"] = "final_value"
```

### Processor Requirements

Processors must be callables accepting a single positional argument (an iterable). Input processors should return iterables; output processors can return any type (often a single string or number). [docs/topics/loaders.rst:160-165](), [tests/test_loader.py:54-56]()

### Built-in Processors

Commonly used processors available from `itemloaders.processors`: [tests/test_loader.py:8-9]()

| Class | Behavior |
| :--- | :--- |
| `Identity` | Returns the input iterable unchanged. |
| `TakeFirst` | Returns the first non-null/non-empty value from the iterable. |
| `Join` | Joins the elements of the iterable into a single string using a separator. |
| `Compose` | Chains functions sequentially, passing the result of one to the next. |
| `MapCompose` | Applies functions to each element of the iterable individually. |

Sources: [docs/topics/loaders.rst:117-170](), [tests/test_loader.py:8-9](), [tests/test_loader.py:54-56]()

---

## Processor Precedence

The loader resolves processors by checking several locations in a specific order of priority. [docs/topics/loaders.rst:19-21]()

Title: "Processor Resolution Order"
```mermaid
flowchart TD
    START["Resolve processor for field 'name'"] --> L1{"Loader class has<br/>name_in or name_out?"}
    L1 -->|Yes| USE1["Use loader.name_in<br/>or loader.name_out"]
    L1 -->|No| L2{"Field metadata has<br/>input_processor or<br/>output_processor?"}
    L2 -->|Yes| USE2["Use Field metadata<br/>processor"]
    L2 -->|No| L3["Use loader.default_input_processor<br/>or loader.default_output_processor"]
    USE1 --> END["Processor resolved"]
    USE2 --> END
    L3 --> END
```

### Precedence Levels

| Level | Location | Syntax Example |
| :--- | :--- | :--- |
| **1 (Highest)** | Loader class attribute | `name_in = MapCompose(str.strip)` [tests/test_loader.py:54-56]() |
| **2 (Middle)** | Item field metadata | `name = Field(input_processor=...)` [docs/topics/items.rst:214-217]() |
| **3 (Lowest)** | Loader class attribute | `default_input_processor = Identity()` [scrapy/loader/__init__.py:63-71]() |

Sources: [scrapy/loader/__init__.py:63-71](), [tests/test_loader.py:54-56](), [docs/topics/items.rst:214-217]()

---

## Incremental Population and Dataclasses

Item Loaders are designed to populate items incrementally. This can be challenging for `dataclass` items which often require all fields at instantiation. [docs/topics/loaders.rst:90-97]()

To use dataclasses effectively with loaders, define fields with default values or use `default_factory=list` to allow the loader to append values during the collection phase. [docs/topics/loaders.rst:99-113](), [tests/test_loader.py:40-43]()

```python
# From tests/test_loader.py:40-43
@dataclasses.dataclass
class NameDataClass:
    name: list[str] = dataclasses.field(default_factory=list)
```

Sources: [docs/topics/loaders.rst:90-113](), [tests/test_loader.py:40-43](), [tests/test_loader.py:181-182]()

---

## Key Attributes Reference

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `item` | item object | The item instance currently being populated. [scrapy/loader/__init__.py:48-52]() |
| `selector` | `scrapy.Selector` | The selector instance used for extraction. [scrapy/loader/__init__.py:80-87]() |
| `context` | `dict` | Context dictionary shared with processors. [scrapy/loader/__init__.py:54-56]() |
| `default_item_class` | `type` | Class used to create an item if none is provided. [scrapy/loader/__init__.py:58-61]() |
| `default_input_processor` | callable | Default input processor for all fields. [scrapy/loader/__init__.py:63-66]() |
| `default_output_processor` | callable | Default output processor for all fields. [scrapy/loader/__init__.py:68-71]() |
| `default_selector_class` | `type` | Class used to instantiate the selector from a response. [scrapy/loader/__init__.py:73-79]() |

Sources: [scrapy/loader/__init__.py:47-91]()

---

# Page: Item Pipelines

# Item Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/item-pipeline.rst](docs/topics/item-pipeline.rst)
- [docs/topics/signals.rst](docs/topics/signals.rst)
- [scrapy/extension.py](scrapy/extension.py)
- [scrapy/pipelines/__init__.py](scrapy/pipelines/__init__.py)
- [scrapy/signals.py](scrapy/signals.py)
- [tests/test_pipelines.py](tests/test_pipelines.py)
- [tests/test_request_attribute_binding.py](tests/test_request_attribute_binding.py)
- [tests/test_request_cb_kwargs.py](tests/test_request_cb_kwargs.py)
- [tests/test_signals.py](tests/test_signals.py)

</details>



## Purpose and Scope

Item pipelines are components that process scraped items sequentially after they are extracted by spiders. Each pipeline component is a Python class that implements a simple interface to perform actions like cleansing HTML, validating data, checking for duplicates, or persisting items to a database. [docs/topics/item-pipeline.rst:7-13]()

Typical use cases include:
*   **Cleansing HTML data**: Removing tags or normalizing whitespace. [docs/topics/item-pipeline.rst:17-17]()
*   **Validating scraped data**: Ensuring items contain certain fields. [docs/topics/item-pipeline.rst:18-18]()
*   **Duplicate Filtering**: Dropping items that have already been processed. [docs/topics/item-pipeline.rst:19-19]()
*   **Persistence**: Storing the scraped item in a database (e.g., MongoDB) or file. [docs/topics/item-pipeline.rst:20-20](), [docs/topics/item-pipeline.rst:119-125]()

**Sources:** [docs/topics/item-pipeline.rst:7-21]()

## Architecture Overview

The Item Pipeline system is managed by the `ItemPipelineManager`, which coordinates the execution of all configured pipeline components defined in the `ITEM_PIPELINES` setting. [docs/topics/item-pipeline.rst:7-13](), [scrapy/pipelines/__init__.py:48-49]()

### Data Flow to Code Entity Mapping

This diagram bridges the conceptual flow of an item to the specific Scrapy classes and methods responsible for processing it.

```mermaid
graph TB
    Spider["Spider<br/>scrapy.spiders.Spider"]
    Scraper["Scraper<br/>(Core Engine Component)"]
    PipelineManager["ItemPipelineManager<br/>scrapy.pipelines.ItemPipelineManager"]
    
    subgraph "PipelineComponents(ITEM_PIPELINES)"
        P1["PricePipeline<br/>process_item()"]
        P2["JsonWriterPipeline<br/>process_item()"]
        P3["MongoPipeline<br/>process_item()"]
    end
    
    Drop["DropItem<br/>scrapy.exceptions.DropItem"]
    DB[("ExternalDB<br/>e.g. pymongo")]
    
    Spider -->|"yield item"| Scraper
    Scraper -->|"process_item_async()"| PipelineManager
    PipelineManager -->|"Priority 300"| P1
    P1 -->|"Priority 800"| P2
    P2 -->|"Priority 900"| P3
    P3 --> DB
    
    P1 -.->|"raise DropItem"| Drop
    P2 -.->|"raise DropItem"| Drop
```

**Sources:** [docs/topics/item-pipeline.rst:7-13](), [docs/topics/item-pipeline.rst:84-95](), [docs/topics/item-pipeline.rst:144-167](), [scrapy/pipelines/__init__.py:48-80]()

## ItemPipelineManager

The `ItemPipelineManager` handles the sequential execution of pipelines. It inherits from `MiddlewareManager` [scrapy/pipelines/__init__.py:48-48]() and implements the specific logic for processing items through the pipeline chain. [scrapy/pipelines/__init__.py:77-80]()

### Initialization and Loading

Pipelines are loaded using the `ITEM_PIPELINES` setting. The manager uses `build_component_list` to order them by their assigned priority. [scrapy/pipelines/__init__.py:52-55]() The system supports the `from_crawler` class method, allowing components to access Scrapy settings and the engine. [docs/topics/item-pipeline.rst:151-156](), [docs/topics/item-pipeline.rst:207-209]()

```mermaid
graph LR
    Crawler["Crawler<br/>scrapy.crawler.Crawler"]
    Settings["Settings<br/>ITEM_PIPELINES"]
    Manager["ItemPipelineManager<br/>scrapy.pipelines.ItemPipelineManager"]
    
    Crawler -->|"from_crawler()"| Manager
    Manager -->|"get_component_priority_dict_with_base()"| Settings
    Manager -->|"build_component_list()"| Comp["PipelineInstances"]
```

**Sources:** [docs/topics/item-pipeline.rst:151-156](), [scrapy/pipelines/__init__.py:51-55](), [scrapy/middleware.py:88-114]()

### Key Interface Methods

The manager provides a unified interface to process items and manage the spider lifecycle across the pipeline chain.

| Method | Role | Implementation Note |
|--------|------|---------------------|
| `process_item_async(item)` | Sequential processing | Executes the `process_item` chain asynchronously via `_process_chain`. [scrapy/pipelines/__init__.py:77-80]() |
| `open_spider_async()` | Initialization | Parallel execution of `open_spider` across all components using `asyncio.gather` or `DeferredList`. [scrapy/pipelines/__init__.py:146-147](), [scrapy/pipelines/__init__.py:120-135]() |
| `close_spider_async()` | Cleanup | Parallel execution of `close_spider` across all components. [scrapy/pipelines/__init__.py:158-159]() |

**Sources:** [scrapy/pipelines/__init__.py:77-159](), [docs/topics/item-pipeline.rst:29-62]()

## Pipeline Component Interface

A pipeline component is a Python class that must implement `process_item`. It may optionally implement lifecycle hooks and the `from_crawler` factory method. [docs/topics/item-pipeline.rst:26-54]()

### process_item(self, item)
This method is the core of the pipeline. It must either return an item object or raise a `scrapy.exceptions.DropItem` exception. [docs/topics/item-pipeline.rst:29-37]()
*   **Input**: The scraped item. [docs/topics/item-pipeline.rst:33-34]()
*   **Output**: The processed item or a `DropItem` exception. [docs/topics/item-pipeline.rst:37-39]()

### Lifecycle Hooks
*   **open_spider(self)**: Executed when the spider opens. Commonly used to open files or database connections. It may raise `CloseSpider` to abort early. [docs/topics/item-pipeline.rst:46-53](), [scrapy/pipelines/__init__.py:58-60]()
*   **close_spider(self)**: Executed when the spider closes. Used to close files or clean up connections. [docs/topics/item-pipeline.rst:58-60](), [scrapy/pipelines/__init__.py:61-63]()

### Async and Coroutine Support
Pipeline methods can be defined as coroutines using `async def`. [docs/topics/item-pipeline.rst:62-62]() This allows for non-blocking I/O operations, such as making HTTP requests to external services or database drivers that support `asyncio`. [docs/topics/item-pipeline.rst:178-186](), [docs/topics/item-pipeline.rst:210-215]()

For example, a pipeline can use `await self.crawler.engine.download_async(request)` to fetch additional data during item processing. [docs/topics/item-pipeline.rst:210-215]()

**Sources:** [docs/topics/item-pipeline.rst:26-62](), [docs/topics/item-pipeline.rst:178-215](), [scrapy/pipelines/__init__.py:10-20]()

## Configuration and Chaining

### ITEM_PIPELINES Setting
Pipelines are enabled via the `ITEM_PIPELINES` setting. The value represents the order of execution (0-1000); lower values indicate higher priority (executed earlier). [docs/topics/item-pipeline.rst:241-247]()

```python
ITEM_PIPELINES = {
    'myproject.pipelines.PricePipeline': 300,
    'myproject.pipelines.JsonWriterPipeline': 800,
}
```

### Chaining and Dropping
Items flow through the pipeline in priority order. If a component raises `DropItem`, the item is discarded and no further pipeline components will receive it. [docs/topics/item-pipeline.rst:37-39](), [docs/topics/item-pipeline.rst:93-94]()

**Sources:** [docs/topics/item-pipeline.rst:37-39](), [docs/topics/item-pipeline.rst:87-94](), [scrapy/pipelines/__init__.py:77-80]()

## Execution Summary

The following sequence shows how an item yielded by a spider is handled by the pipeline system.

```mermaid
sequenceDiagram
    participant S as Spider
    participant Sc as Scraper
    participant PM as ItemPipelineManager
    participant P1 as Pipeline(Priority 300)
    participant P2 as Pipeline(Priority 800)

    S->>Sc: yield item
    Sc->>PM: process_item_async(item)
    PM->>P1: process_item(item)
    Note over P1: Data Cleansing
    P1-->>PM: return item
    PM->>P2: process_item(item)
    Note over P2: Persistence (DB/File)
    P2-->>PM: return item
    PM-->>Sc: Item Processed
```

**Sources:** [docs/topics/item-pipeline.rst:7-13](), [docs/topics/item-pipeline.rst:29-31](), [docs/topics/item-pipeline.rst:87-92](), [scrapy/pipelines/__init__.py:77-80]()

---

# Page: Media Pipelines

# Media Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/media-pipeline.rst](docs/topics/media-pipeline.rst)
- [scrapy/pipelines/files.py](scrapy/pipelines/files.py)
- [scrapy/pipelines/images.py](scrapy/pipelines/images.py)
- [scrapy/pipelines/media.py](scrapy/pipelines/media.py)
- [scrapy/utils/test.py](scrapy/utils/test.py)
- [tests/test_pipeline_crawl.py](tests/test_pipeline_crawl.py)
- [tests/test_pipeline_files.py](tests/test_pipeline_files.py)
- [tests/test_pipeline_images.py](tests/test_pipeline_images.py)
- [tests/test_pipeline_media.py](tests/test_pipeline_media.py)

</details>



Scrapy provides reusable item pipelines for downloading files attached to a particular item (for example, when you scrape products and also want to download their images locally). These pipelines share a bit of functionality and structure, typically implemented through the `FilesPipeline` or the `ImagesPipeline` [scrapy/pipelines/files.py:2-5]().

---

## Overview

Media pipelines intercept items as they pass through the pipeline stage, extract URLs from a designated field, download those URLs through Scrapy's normal downloader, and write the resulting files to a configured storage backend. Results are written back into a second field on the item before it continues downstream [scrapy/pipelines/media.py:147-167]().

Key behaviors shared by both pipelines:

-   **Deduplication within a crawl**: If two items reference the same URL, it is only downloaded once. Results are managed by request fingerprint in `MediaPipeline.SpiderInfo` [scrapy/pipelines/media.py:80-87]().
-   **Expiry checking**: Before downloading, the pipeline calls `stat_file` on the store. If the file exists and is newer than the expiry threshold, it returns the cached result without re-downloading [scrapy/pipelines/files.py:535-548]().
-   **Reuse of Scrapy's downloader**: Media requests go through the engine's download functionality, so all downloader middlewares (cookies, retries, proxies, etc.) apply [scrapy/pipelines/media.py:207-210]().

**Title: Media Pipeline Class Hierarchy**
```mermaid
classDiagram
    class MediaPipeline {
        <<Abstract>>
        +SpiderInfo
        +open_spider(spider)
        +process_item(item, spider)
        +media_to_download(request, info)
        +get_media_requests(item, info)
        +media_downloaded(response, request, info)
        +media_failed(failure, request, info)
    }
    class FilesPipeline {
        +STORE_SCHEMES
        +EXPIRES
        +FILES_URLS_FIELD
        +FILES_RESULT_FIELD
        +from_crawler(crawler)
        +file_downloaded(response, request, info)
        +file_path(request, response, info)
    }
    class ImagesPipeline {
        +MIN_WIDTH
        +MIN_HEIGHT
        +THUMBS
        +IMAGES_URLS_FIELD
        +IMAGES_RESULT_FIELD
        +get_images(response, request, info)
        +image_downloaded(response, request, info)
        +convert_image(image, size)
        +thumb_path(request, thumb_id)
    }
    MediaPipeline <|-- FilesPipeline
    FilesPipeline <|-- ImagesPipeline
```
Sources: [scrapy/pipelines/media.py:76-78](), [scrapy/pipelines/files.py:411-413](), [scrapy/pipelines/images.py:44-47]()

---

## Request Processing Flow

The pipeline uses an internal queue system to avoid redundant downloads for identical fingerprints. It supports both Twisted `Deferred` and `asyncio` coroutines for asynchronous execution, utilizing `asyncio.gather` when the asyncio reactor is available [scrapy/pipelines/media.py:150-167]().

**Title: Per-item processing flow inside MediaPipeline**
```mermaid
flowchart TD
    A["process_item(item)"] --> B["get_media_requests(item, info)"]
    B --> C{"for each Request"}
    C --> D["_process_request(request, info, item)"]
    D --> E{"fingerprint in\ninfo.downloaded?"}
    E -- yes --> F["return cached result"]
    E -- no --> G{"fingerprint in\ninfo.downloading?"}
    G -- yes --> H["append to info.waiting[fp]\nawait wad Deferred"]
    G -- no --> I["info.downloading.add(fp)"]
    I --> J["media_to_download(request, info)"]
    J --> K{"returns FileInfo?"}
    K -- yes --> L["skip download\nuse returned FileInfo"]
    K -- no --> M["_check_media_to_download()"]
    M --> N["engine.download_async(request)"]
    N --> O["media_downloaded(response, request, info)"]
    O --> P["_cache_result_and_execute_waiters()"]
    L --> P
    P --> Q["item_completed(results, item, info)"]
    Q --> R["return item"]
```
Sources: [scrapy/pipelines/media.py:146-210]()

---

## `MediaPipeline` Base Class

Defined in [scrapy/pipelines/media.py:76-345]().

`MediaPipeline` is an abstract base class. Subclasses must implement several methods to define the media handling logic:

| Method | Signature | Purpose |
|---|---|---|
| `media_to_download` | `(request, info, *, item)` | Called before downloading; return a `FileInfo` dict to skip download, or `None` to proceed [scrapy/pipelines/media.py:203-206]() |
| `get_media_requests` | `(item, info)` | Return a list of `Request` objects to download [scrapy/pipelines/media.py:222-223]() |
| `media_downloaded` | `(response, request, info, *, item)` | Called on successful response; return a `FileInfo` dict [scrapy/pipelines/media.py:225-226]() |
| `media_failed` | `(failure, request, info)` | Called on download failure; handle or raise exception [scrapy/pipelines/media.py:228-229]() |
| `file_path` | `(request, response, info, *, item)` | Return storage path for a media file [scrapy/pipelines/media.py:231-232]() |

### `SpiderInfo`
[scrapy/pipelines/media.py:79-87]() — An inner class holding per-spider state:
- `downloading`: `set[bytes]` of request fingerprints currently in flight [scrapy/pipelines/media.py:82]().
- `downloaded`: `dict[bytes, FileInfo | Failure]` — cache of completed results [scrapy/pipelines/media.py:83]().
- `waiting`: `defaultdict[bytes, list[Deferred[FileInfo]]]` — queues for requests sharing the same fingerprint [scrapy/pipelines/media.py:84-86]().

### `FileInfo` TypedDict
[scrapy/pipelines/media.py:43-48]()
```python
class FileInfo(TypedDict):
    url: str
    path: str
    checksum: str | None
    status: str  # "downloaded" | "uptodate" | "cached"
```

### Key Settings on `MediaPipeline`
| Setting | Default | Description |
|---|---|---|
| `MEDIA_ALLOW_REDIRECTS` | `False` | If `True`, 3xx responses are followed; otherwise the download is treated as a failure [scrapy/pipelines/media.py:110-112]() |

Sources: [scrapy/pipelines/media.py:76-117]()

---

## `FilesPipeline`

Defined in [scrapy/pipelines/files.py:1-782]().

### Activation
Add to `ITEM_PIPELINES` and set `FILES_STORE`:
```python
ITEM_PIPELINES = {"scrapy.pipelines.files.FilesPipeline": 1}
FILES_STORE = "/path/to/storage"
```
`FILES_STORE` is required. If absent or empty, initialization raises `NotConfigured`.

### Item Field Convention
| Item field | Default name | Setting to override |
|---|---|---|
| Input (URLs) | `file_urls` | `FILES_URLS_FIELD` |
| Output (results) | `files` | `FILES_RESULT_FIELD` |

### File Expiry
Before downloading, `FilesPipeline.media_to_download` calls `store.stat_file` and compares the file's `last_modified` timestamp against the configured expiration threshold.

| Setting | Default | Description |
|---|---|---|
| `FILES_EXPIRES` | `90` | Number of days before a file is considered stale and re-downloaded. |

### Default File Naming (`file_path`)
Default implementation:
1. SHA-1 hash of the request URL becomes the filename.
2. Extension is taken from the URL path; if it's not a known MIME type, `mimetypes.guess_type` is used [scrapy/pipelines/files.py:600-601]().
3. Result: `full/<sha1hash><ext>` (e.g., `full/3afec3b4765f8f0a07b78f98c07b83f013567a0a.pdf`).

Sources: [scrapy/pipelines/files.py:1-782]()

---

## `ImagesPipeline`

Defined in [scrapy/pipelines/images.py:1-277]().

`ImagesPipeline` extends `FilesPipeline` with image-specific processing. It requires **Pillow** [scrapy/pipelines/images.py:73-81]().

### Activation
```python
ITEM_PIPELINES = {"scrapy.pipelines.images.ImagesPipeline": 1}
IMAGES_STORE = "/path/to/images"
```

### Additional Features

#### Image Conversion
`convert_image` normalizes all images to JPEG/RGB:
- PNG/WEBP with RGBA mode: composited on a white background then converted to RGB.
- Palette mode (`P`): converted via RGBA to RGB on a white background.
- EXIF orientation is corrected via `ImageOps.exif_transpose` [scrapy/pipelines/images.py:181]() before any processing.

#### Thumbnail Generation
| Setting | Type | Description |
|---|---|---|
| `IMAGES_THUMBS` | `dict[str, tuple[int, int]]` | Maps thumbnail name to `(width, height)` [scrapy/pipelines/images.py:54]() |

Thumbnails are stored at `thumbs/<name>/<sha1>.jpg`. The path is computed by `thumb_path`.

#### Minimum Size Filtering
| Setting | Default | Description |
|---|---|---|
| `IMAGES_MIN_WIDTH` | `0` | Reject images narrower than this (pixels) [scrapy/pipelines/images.py:51]() |
| `IMAGES_MIN_HEIGHT` | `0` | Reject images shorter than this (pixels) [scrapy/pipelines/images.py:52]() |

Rejection raises `ImageException` [scrapy/pipelines/images.py:40-43]().

Sources: [scrapy/pipelines/images.py:1-277]()

---

## Storage Backends

**Title: Storage backend class mapping in FilesPipeline**
```mermaid
flowchart LR
    FP["FilesPipeline\n.STORE_SCHEMES"] --> FS["'' / 'file'\n→ FSFilesStore"]
    FP --> S3["'s3'\n→ S3FilesStore"]
    FP --> GCS["'gs'\n→ GCSFilesStore"]
    FP --> FTP["'ftp'\n→ FTPFilesStore"]
    FS --> FSImpl["scrapy/pipelines/files.py\nFSFilesStore"]
    S3 --> S3Impl["scrapy/pipelines/files.py\nS3FilesStore\n(botocore)"]
    GCS --> GCSImpl["scrapy/pipelines/files.py\nGCSFilesStore\n(google-cloud-storage)"]
    FTP --> FTPImpl["scrapy/pipelines/files.py\nFTPFilesStore\n(ftplib)"]
```
Sources: [scrapy/pipelines/files.py:1-782]()

### `FSFilesStore` (local filesystem)
[scrapy/pipelines/files.py:106-155]()
- Activated by a local path or `file://` URI [scrapy/pipelines/files.py:107-111]().
- `stat_file`: reads `st_mtime` and computes MD5 checksum using `_md5sum` [scrapy/pipelines/files.py:129-141]().
- `persist_file`: writes bytes directly to the absolute filesystem path [scrapy/pipelines/files.py:117-127]().

### `S3FilesStore`
[scrapy/pipelines/files.py:157-271]()
- Activated by `s3://bucket/prefix` URI [scrapy/pipelines/files.py:197-199]().
- Requires `botocore` [scrapy/pipelines/files.py:175-176]().
- Default ACL: `private`; override with `FILES_STORE_S3_ACL` [scrapy/pipelines/files.py:169]().
- `AWS_MAX_POOL_CONNECTIONS` can be configured via settings to control the maximum number of connections in the botocore client pool [scrapy/pipelines/files.py:167]().

### `GCSFilesStore`
[scrapy/pipelines/files.py:273-349]()
- Activated by `gs://bucket/prefix` URI [scrapy/pipelines/files.py:300]().
- Requires `google-cloud-storage` [scrapy/pipelines/files.py:290]().
- `persist_file`: uses `blob.upload_from_string` [scrapy/pipelines/files.py:320]().

### `FTPFilesStore`
[scrapy/pipelines/files.py:351-408]()
- Activated by `ftp://` URI [scrapy/pipelines/files.py:360]().
- `persist_file`: calls `ftp_store_file` in a thread via `run_in_thread` [scrapy/pipelines/files.py:376-377]().

Sources: [scrapy/pipelines/files.py:106-408]()

---

## Per-Pipeline Settings (Subclass Prefixing)

`_key_for_pipe` [scrapy/pipelines/media.py:120-135]() enables per-class overrides. If the pipeline class is `MyPipeline` and a setting `MYPIPELINE_FILES_EXPIRES` exists, it takes precedence over `FILES_EXPIRES` for that class only.

Sources: [scrapy/pipelines/media.py:120-135](), [scrapy/pipelines/files.py:1-782]()

---

## Extending the Pipelines

**Title: Overridable methods and their roles**
```mermaid
flowchart LR
    subgraph "FilesPipeline overridable interface"
        GP["get_media_requests(item, info)\n→ list[Request]"]
        FP["file_path(request, response, info, *, item)\n→ str"]
        FD["file_downloaded(response, request, info, *, item)\n→ checksum: str"]
        IC["item_completed(results, item, info)\n→ item"]
    end
    subgraph "ImagesPipeline adds"
        TP["thumb_path(request, thumb_id, response, info, *, item)\n→ str"]
        GI["get_images(response, request, info, *, item)\n→ Iterable[path, image, buf]"]
        CI["convert_image(image, size, *, response_body)\n→ (image, buf)"]
    end
```
Sources: [scrapy/pipelines/files.py:1-782](), [scrapy/pipelines/images.py:1-277]()

### `item_completed`
Called once all requests for an item have resolved. The `results` argument is a list of `(bool, FileInfo | Failure)` tuples.

### Statistics
`FilesPipeline` increments the following `crawler.stats` counters:

| Stat key | Incremented when |
|---|---|
| `file_count` | Any file processed |
| `file_status_count/downloaded` | File downloaded fresh |
| `file_status_count/uptodate` | File skipped (not expired) |
| `file_status_count/cached` | Result served from pipeline cache |

Sources: [scrapy/pipelines/files.py:1-782]()

---

# Page: Feed Exports

# Feed Exports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/feed-exports.rst](docs/topics/feed-exports.rst)
- [scrapy/extensions/feedexport.py](scrapy/extensions/feedexport.py)
- [scrapy/utils/display.py](scrapy/utils/display.py)
- [scrapy/utils/ftp.py](scrapy/utils/ftp.py)
- [scrapy/utils/ossignal.py](scrapy/utils/ossignal.py)
- [scrapy/utils/template.py](scrapy/utils/template.py)
- [tests/test_feedexport.py](tests/test_feedexport.py)
- [tests/test_feedexport_batch.py](tests/test_feedexport_batch.py)
- [tests/test_feedexport_postprocess.py](tests/test_feedexport_postprocess.py)
- [tests/test_feedexport_storages.py](tests/test_feedexport_storages.py)
- [tests/test_feedexport_uri_params.py](tests/test_feedexport_uri_params.py)
- [tests/test_utils_display.py](tests/test_utils_display.py)
- [tests/test_utils_ossignal.py](tests/test_utils_ossignal.py)
- [tests/test_utils_template.py](tests/test_utils_template.py)
- [tests/utils/cloud.py](tests/utils/cloud.py)

</details>





Feed Exports is a built-in Scrapy extension that automatically exports scraped items to files in various formats (JSON, CSV, XML, etc.) and stores them to different backends (local filesystem, FTP, S3, GCS). This functionality is provided by the `FeedExporter` extension, which is enabled by default.

For information about item exporters themselves (the serialization mechanism), see [Item Exporters](#6.6). For general item processing, see [Item Pipelines](#6.3).

## Purpose and Architecture

The Feed Exports system processes items as they are scraped and writes them to configured output locations. It operates as an extension that connects to Scrapy's signal system to manage the export lifecycle.

### Data Flow Diagram

The following diagram shows how items flow from the Spider through the Engine and into the Feed Export system, mapping code entities to the runtime components.

```mermaid
graph TB
    Spider["Spider"]
    Engine["ExecutionEngine"]
    Scraper["Scraper"]
    FeedExporter["FeedExporter<br/>(scrapy.extensions.feedexport.FeedExporter)"]
    FeedSlot["FeedSlot<br/>(scrapy.extensions.feedexport.FeedSlot)"]
    Exporter["BaseItemExporter<br/>(scrapy.exporters.BaseItemExporter)"]
    Storage["FeedStorageProtocol<br/>(scrapy.extensions.feedexport.FileFeedStorage)"]
    Output["Output File(s)"]
    
    Spider --> Engine
    Engine --> Scraper
    Scraper --> FeedExporter
    FeedExporter --> FeedSlot
    FeedSlot --> Exporter
    FeedSlot --> Storage
    Exporter --> Storage
    Storage --> Output
    
    FeedExporter -.signals.-> SpiderSignals["spider_opened<br/>spider_closed<br/>item_scraped"]
```

**Feed Export Flow**

Sources: [scrapy/extensions/feedexport.py:1-49](), [scrapy/extensions/feedexport.py:383-470]()

The extension creates one or more `FeedSlot` objects based on the `FEEDS` setting, where each slot manages an exporter instance and a storage backend.

## Core Components

### FeedExporter Extension

The `FeedExporter` class is the main component that coordinates the export process. It uses `build_from_crawler` to instantiate exporters and storages based on settings.

```mermaid
graph LR
    FeedExporter["FeedExporter<br/>(scrapy.extensions.feedexport.FeedExporter)"]
    Settings["Settings Object<br/>(scrapy.settings.Settings)"]
    Slots["Dict[URI, FeedSlot]"]
    Signals["SignalManager<br/>(scrapy.signalmanager.SignalManager)"]
    
    FeedExporter --> Settings
    FeedExporter --> Slots
    FeedExporter --> Signals
    
    Settings -.contains.-> FEEDS["FEEDS setting"]
    Settings -.contains.-> EXPORTERS["FEED_EXPORTERS setting"]
    Settings -.contains.-> STORAGES["FEED_STORAGES setting"]
    
    Signals -.connects.-> spider_opened["signals.spider_opened"]
    Signals -.connects.-> spider_closed["signals.spider_closed"]
    Signals -.connects.-> item_scraped["signals.item_scraped"]
```

**FeedExporter Component Relationships**

Sources: [scrapy/extensions/feedexport.py:383-420](), [scrapy/extensions/feedexport.py:440-470]()

Key methods:
- `from_crawler()`: Initializes the extension with settings and signal connections [scrapy/extensions/feedexport.py:404-419]().
- `open_spider()`: Creates `FeedSlot` instances based on `FEEDS` setting [scrapy/extensions/feedexport.py:441-455]().
- `close_spider()`: Closes all feed slots and triggers final storage [scrapy/extensions/feedexport.py:457-470]().
- `item_scraped()`: Routes items to appropriate feed slots after filtering [scrapy/extensions/feedexport.py:421-439]().

### FeedSlot Class

Each `FeedSlot` represents a single feed destination (URI + format combination).

```mermaid
classDiagram
    class FeedSlot {
        +FeedStorageProtocol storage
        +str uri
        +str format
        +bool store_empty
        +int batch_id
        +ItemFilter filter
        +BaseItemExporter exporter
        +IO~bytes~ file
        +start_exporting()
        +finish_exporting()
    }
    
    class FeedStorageProtocol {
        <<interface>>
        +open(spider) IO~bytes~
        +store(file) Deferred
    }
    
    class BaseItemExporter {
        <<abstract>>
        +start_exporting()
        +export_item(item)
        +finish_exporting()
    }
    
    class ItemFilter {
        +tuple item_classes
        +accepts(item) bool
    }
    
    FeedSlot --> FeedStorageProtocol
    FeedSlot --> BaseItemExporter
    FeedSlot --> ItemFilter
```

**FeedSlot Structure**

Sources: [scrapy/extensions/feedexport.py:355-382](), [scrapy/extensions/feedexport.py:118-149](), [scrapy/extensions/feedexport.py:82-116]()

The slot lifecycle:
1. Storage opens a file-like object via `storage.open(spider)` [scrapy/extensions/feedexport.py:372]().
2. Exporter begins with `exporter.start_exporting()` [scrapy/extensions/feedexport.py:373]().
3. Items are exported via `exporter.export_item(item)` [scrapy/extensions/feedexport.py:438]().
4. Exporter finishes with `exporter.finish_exporting()` [scrapy/extensions/feedexport.py:468]().
5. Storage persists the file via `storage.store(file)` [scrapy/extensions/feedexport.py:469]().

## Configuration via FEEDS Setting

The `FEEDS` setting is a dictionary where keys are URIs (output locations) and values are dictionaries of feed options.

### Basic Configuration

```python
FEEDS = {
    'items.json': {
        'format': 'json',
        'encoding': 'utf8',
        'indent': 4,
    },
    's3://mybucket/items.csv': {
        'format': 'csv',
    },
}
```

### Feed Options

| Option | Type | Description |
|--------|------|-------------|
| `format` | str | Export format: `json`, `jsonlines`, `csv`, `xml`, `pickle`, `marshal` [docs/topics/feed-exports.rst:26-94]() |
| `encoding` | str | Output encoding (defaults to `FEED_EXPORT_ENCODING`) [scrapy/utils/conf.py:132]() |
| `fields` | list/dict | Fields to export and their order [docs/topics/feed-exports.rst:67-70]() |
| `indent` | int | Indentation for JSON (defaults to `FEED_EXPORT_INDENT`) [scrapy/utils/conf.py:137-140]() |
| `overwrite` | bool | Whether to overwrite existing files (storage-dependent) [docs/topics/feed-exports.rst:183-188]() |
| `store_empty` | bool | Whether to store empty feeds (defaults to `FEED_STORE_EMPTY`) [scrapy/utils/conf.py:134]() |
| `item_classes` | list | Item classes to export (for filtering) [scrapy/extensions/feedexport.py:97-100]() |
| `item_filter` | class | Custom filter class [scrapy/extensions/feedexport.py:398]() |
| `batch_item_count` | int | Items per batch file (defaults to `FEED_EXPORT_BATCH_ITEM_COUNT`) [scrapy/utils/conf.py:131]() |
| `postprocessing` | list | List of post-processing plugins (e.g., compression) [scrapy/extensions/feedexport.py:374]() |

Sources: [scrapy/extensions/feedexport.py:383-420](), [docs/topics/feed-exports.rst:1-117](), [scrapy/utils/conf.py:127-141]()

## URI Templates and Parameters

Feed URIs support template parameters that are replaced at runtime using the `apply_uri_params` utility [scrapy/extensions/feedexport.py:59-74]().

| Parameter | Replaced With |
|-----------|---------------|
| `%(time)s` | Timestamp when feed is created [docs/topics/feed-exports.rst:126]() |
| `%(name)s` | Spider name [docs/topics/feed-exports.rst:127]() |
| `%(batch_id)s` | Batch ID (for batch exports) [tests/test_feedexport_batch.py:41]() |
| `%(batch_time)s` | Timestamp for the specific batch [tests/test_feedexport_batch.py:41]() |
| Any other `%(attr)s` | Spider attribute with that name [docs/topics/feed-exports.rst:129-131]()

The replacement is handled by the `_get_uri_params` method [scrapy/extensions/feedexport.py:531-557]().

Sources: [scrapy/extensions/feedexport.py:531-557](), [docs/topics/feed-exports.rst:118-145]()

## Storage Backends

```mermaid
graph TB
    IFeedStorage["IFeedStorage Interface"]
    
    FileFeedStorage["FileFeedStorage<br/>(scrapy.extensions.feedexport.FileFeedStorage)"]
    StdoutFeedStorage["StdoutFeedStorage<br/>(scrapy.extensions.feedexport.StdoutFeedStorage)"]
    BlockingFeedStorage["BlockingFeedStorage<br/>(scrapy.extensions.feedexport.BlockingFeedStorage)"]
    
    S3FeedStorage["S3FeedStorage<br/>(scrapy.extensions.feedexport.S3FeedStorage)"]
    GCSFeedStorage["GCSFeedStorage<br/>(scrapy.extensions.feedexport.GCSFeedStorage)"]
    FTPFeedStorage["FTPFeedStorage<br/>(scrapy.extensions.feedexport.FTPFeedStorage)"]
    
    IFeedStorage -.implemented by.-> FileFeedStorage
    IFeedStorage -.implemented by.-> StdoutFeedStorage
    IFeedStorage -.implemented by.-> BlockingFeedStorage
    
    BlockingFeedStorage --> S3FeedStorage
    BlockingFeedStorage --> GCSFeedStorage
    BlockingFeedStorage --> FTPFeedStorage
    
    FileFeedStorage -.scheme.-> file["file://"]
    StdoutFeedStorage -.scheme.-> stdout["stdout:"]
    S3FeedStorage -.scheme.-> s3["s3://"]
    GCSFeedStorage -.scheme.-> gs["gs://"]
    FTPFeedStorage -.scheme.-> ftp["ftp://"]
```

**Storage Backend Hierarchy**

Sources: [scrapy/extensions/feedexport.py:118-353]()

### Storage Interface

All storage backends implement the `IFeedStorage` interface (via `zope.interface`) or follow the `FeedStorageProtocol` [scrapy/extensions/feedexport.py:118-142]().

```python
class IFeedStorage(Interface):
    def __init__(uri, *, feed_options=None): ...
    def open(spider): ...
    def store(file): ...
```

Sources: [scrapy/extensions/feedexport.py:118-134]()

### FileFeedStorage

Stores feeds to the local filesystem.

- **URI schemes**: `file://` or bare paths [docs/topics/feed-exports.rst:159-160]()
- **Class**: `FileFeedStorage` [scrapy/extensions/feedexport.py:186-203]()
- **Supports overwrite**: Yes (via `write_mode`) [scrapy/extensions/feedexport.py:190-192]()

Sources: [scrapy/extensions/feedexport.py:186-192](), [docs/topics/feed-exports.rst:157-170](), [tests/test_feedexport_storages.py:36-99]()

### StdoutFeedStorage

Writes feed to standard output.

- **URI scheme**: `stdout:` [docs/topics/feed-exports.rst:111]()
- **Class**: `StdoutFeedStorage` [scrapy/extensions/feedexport.py:160-183]()

Sources: [scrapy/extensions/feedexport.py:160-183](), [docs/topics/feed-exports.rst:111]()

### S3FeedStorage

Stores feeds to Amazon S3.

- **URI scheme**: `s3://` [docs/topics/feed-exports.rst:199]()
- **Class**: `S3FeedStorage` [scrapy/extensions/feedexport.py:215-287]()
- **Required library**: `botocore` (checked via `is_botocore_available`) [scrapy/utils/boto.py:22]()
- **Blocking**: Yes (uses `run_in_thread` via `BlockingFeedStorage`) [scrapy/extensions/feedexport.py:152-153]()

Sources: [scrapy/extensions/feedexport.py:215-287](), [docs/topics/feed-exports.rst:108-109](), [scrapy/extensions/feedexport.py:152-153]()

### GCSFeedStorage

Stores feeds to Google Cloud Storage.

- **URI scheme**: `gs://` [docs/topics/feed-exports.rst:110]()
- **Class**: `GCSFeedStorage` [scrapy/extensions/feedexport.py:289-335]()
- **Required library**: `google-cloud-storage` [docs/topics/feed-exports.rst:109]()

Sources: [scrapy/extensions/feedexport.py:289-335](), [docs/topics/feed-exports.rst:109-110]()

### FTPFeedStorage

Stores feeds to FTP servers. Supports both `ftp://` and `ftps://` schemes.

- **URI schemes**: `ftp://`, `ftps://` [docs/topics/feed-exports.rst:172-207]()
- **Class**: `FTPFeedStorage` [scrapy/extensions/feedexport.py:337-382]()
- **Implementation**: Uses `ftp_store_file` utility [scrapy/utils/_ftp.py:23-53]() called within `_store_in_thread` [scrapy/extensions/feedexport.py:369-382]().
- **TLS Support**: FTPS verification is handled if the `ftps` scheme is used [scrapy/utils/_ftp.py:41-46]().

Sources: [scrapy/extensions/feedexport.py:337-382](), [docs/topics/feed-exports.rst:171-214](), [scrapy/utils/_ftp.py:23-53](), [tests/test_feedexport_storages.py:108-194]()

### Delayed File Delivery

Storage backends extending `BlockingFeedStorage` use a temporary file pattern:

1. `storage.open()` creates a `NamedTemporaryFile` in `FEED_TEMPDIR` [scrapy/extensions/feedexport.py:145-150]().
2. Exporter writes to temporary file.
3. `storage.store()` uploads temporary file to final destination via `run_in_thread` calling `_store_in_thread` [scrapy/extensions/feedexport.py:152-153]().

Sources: [scrapy/extensions/feedexport.py:144-158]()

## Export Formats

Serialization is handled by `BaseItemExporter` subclasses. Supported formats out of the box include:

- **JSON**: `JsonItemExporter` [docs/topics/feed-exports.rst:44]()
- **JSON Lines**: `JsonLinesItemExporter` [docs/topics/feed-exports.rst:55]()
- **CSV**: `CsvItemExporter` [docs/topics/feed-exports.rst:63]()
- **XML**: `XmlItemExporter` [docs/topics/feed-exports.rst:77]()
- **Pickle**: `PickleItemExporter` [docs/topics/feed-exports.rst:85]()
- **Marshal**: `MarshalItemExporter` [docs/topics/feed-exports.rst:93]()

Sources: [docs/topics/feed-exports.rst:26-95]()

## Item Filtering

### Built-in ItemFilter

The `ItemFilter` class filters items based on their type using the `item_classes` option in the feed configuration. If `item_classes` is provided, only instances of those classes are exported [scrapy/extensions/feedexport.py:114-116]().

Sources: [scrapy/extensions/feedexport.py:83-116]()

## Post-Processing

Feeds can be post-processed (e.g., compressed) using plugins. The `PostProcessingManager` handles the chain of plugins [scrapy/extensions/feedexport.py:29](). Built-in plugins include:
- `GzipPlugin`: Compresses the feed using Gzip [tests/test_feedexport_postprocess.py:107-124]().

Sources: [scrapy/extensions/feedexport.py:29](), [tests/test_feedexport_postprocess.py:97-105]()

## Batch Processing

When `batch_item_count` is set (via `FEED_EXPORT_BATCH_ITEM_COUNT`), items are exported to separate batch files. The `FeedExporter` tracks the item count per slot and triggers a store/re-open cycle when the limit is reached [scrapy/extensions/feedexport.py:432-436]().

```mermaid
graph TB
    item_scraped["item_scraped signal"]
    slot_full{{"itemcount >= batch_item_count?"}}
    finish_slot["finish_exporting()"]
    store_slot["storage.store(file)"]
    new_slot["Create new FeedSlot<br/>increment batch_id"]
    export_item["exporter.export_item(item)"]
    
    item_scraped --> slot_full
    slot_full -->|Yes| finish_slot
    finish_slot --> store_slot
    store_slot --> new_slot
    new_slot --> export_item
    slot_full -->|No| export_item
```

**Batch Export Flow**

Sources: [scrapy/extensions/feedexport.py:421-439](), [scrapy/extensions/feedexport.py:471-530]()

---

# Page: Item Exporters

# Item Exporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/exporters.py](scrapy/exporters.py)
- [scrapy/loader/__init__.py](scrapy/loader/__init__.py)
- [tests/test_exporters.py](tests/test_exporters.py)
- [tests/test_loader.py](tests/test_loader.py)

</details>



Item exporters are the serialization layer used by Scrapy to convert scraped items into various output formats. All built-in exporters reside in `scrapy/exporters.py` [scrapy/exporters.py:1-3]() and typically accept a file-like object (or a `BytesIO` stream) along with configuration options, exposing a standardized lifecycle API [scrapy/exporters.py:30-40]().

> For the higher-level system that orchestrates these exporters based on settings — selecting formats, opening storage backends, and managing file handles — see the Feed Exports page ([6.5]()). For how items are populated before reaching an exporter, see Item Loaders ([6.2]()).

---

## Class Hierarchy

The following diagram maps the relationship between the abstract base class `BaseItemExporter` and concrete implementations within `scrapy/exporters.py`.

**Diagram: Item Exporter Class Hierarchy**

```mermaid
classDiagram
    class "BaseItemExporter" as BaseItemExporter {
        <<abstract>>
        +encoding: str|None
        +fields_to_export: Mapping|Iterable|None
        +export_empty_fields: bool
        +indent: int|None
        +export_item(item)*
        +serialize_field(field, name, value)
        +start_exporting()
        +finish_exporting()
        +get_serialized_fields(item, default_value, include_empty)
        +_configure(options, dont_fail)
    }

    class "JsonLinesItemExporter" as JsonLinesItemExporter {
        +file: BytesIO
        +encoder: JSONEncoder
        +export_item(item)
    }

    class "JsonItemExporter" as JsonItemExporter {
        +file: BytesIO
        +encoder: ScrapyJSONEncoder
        +first_item: bool
        +start_exporting()
        +export_item(item)
        +finish_exporting()
    }

    class "XmlItemExporter" as XmlItemExporter {
        +item_element: str
        +root_element: str
        +xg: XMLGenerator
        +start_exporting()
        +export_item(item)
        +finish_exporting()
    }

    class "CsvItemExporter" as CsvItemExporter {
        +include_headers_line: bool
        +stream: TextIOWrapper
        +csv_writer: csv.writer
        +export_item(item)
    }

    class "PickleItemExporter" as PickleItemExporter {
        +file: BytesIO
        +protocol: int
        +export_item(item)
    }

    class "MarshalItemExporter" as MarshalItemExporter {
        +file: BytesIO
        +export_item(item)
    }

    class "PprintItemExporter" as PprintItemExporter {
        +file: BytesIO
        +export_item(item)
    }

    class "PythonItemExporter" as PythonItemExporter {
        +export_item(item) dict
        +serialize_field(field, name, value)
    }

    BaseItemExporter <|-- JsonLinesItemExporter
    BaseItemExporter <|-- JsonItemExporter
    BaseItemExporter <|-- XmlItemExporter
    BaseItemExporter <|-- CsvItemExporter
    BaseItemExporter <|-- PickleItemExporter
    BaseItemExporter <|-- MarshalItemExporter
    BaseItemExporter <|-- PprintItemExporter
    BaseItemExporter <|-- PythonItemExporter
```

Sources: [scrapy/exporters.py:30-40](), [scrapy/exporters.py:42-135](), [scrapy/exporters.py:136-147](), [scrapy/exporters.py:149-188]()

---

## BaseItemExporter

`BaseItemExporter` [scrapy/exporters.py:42-135]() is the `ABC` (Abstract Base Class) that defines the interface for all exporters. It provides core logic for field selection and metadata-driven serialization.

### Configuration and Options

The `_configure` method [scrapy/exporters.py:47-60]() processes the following standard options:

| Option | Type | Default | Description |
|---|---|---|---|
| `encoding` | `str \| None` | `None` | Output encoding for the serialized data [scrapy/exporters.py:52](). |
| `fields_to_export` | `Mapping \| Iterable \| None` | `None` | Restricts export to specific fields. If a `Mapping` is used, it maps item field names to output names [scrapy/exporters.py:53-55](). |
| `export_empty_fields` | `bool` | `False` | Whether to include fields that are missing or null in the item [scrapy/exporters.py:56](). |
| `indent` | `int \| None` | `None` | Indentation level for pretty-printing in JSON or XML [scrapy/exporters.py:57](). |

Sources: [scrapy/exporters.py:47-60]()

### Lifecycle Management

Exporters follow a strict lifecycle managed by the caller (such as the feed export subsystem or custom pipelines).

**Diagram: Exporter Lifecycle and Data Flow**

```mermaid
sequenceDiagram
    participant FE as "FeedExporter"
    participant EX as "BaseItemExporter"
    participant IO as "BytesIO"

    FE->>EX: "start_exporting()"
    Note over EX: "Write headers, root tags, or markers"
    EX->>IO: "write(b'[') / xg.startDocument()"

    loop "Per Scraped Item"
        FE->>EX: "export_item(item)"
        EX->>EX: "get_serialized_fields(item)"
        Note over EX: "Apply ItemAdapter and field serializers"
        EX->>IO: "write(serialized_data)"
    end

    FE->>EX: "finish_exporting()"
    Note over EX: "Write footers or closing tags"
    EX->>IO: "write(b']') / xg.endDocument()"
```

Sources: [scrapy/exporters.py:71-75](), [scrapy/exporters.py:175-181]()

### Internal Logic: `get_serialized_fields`

This method [scrapy/exporters.py:88-134]() transforms an item (using `ItemAdapter` [scrapy/exporters.py:99]()) into an iterable of `(name, value)` pairs. 

- If `fields_to_export` is a `Mapping`, it performs field renaming by mapping the key to the output field name [scrapy/exporters.py:110-116]().
- It retrieves field metadata via `item.get_field_meta(item_field)` to find custom serializers [scrapy/exporters.py:128-129]().
- It invokes `serialize_field` for every value before it reaches the output buffer [scrapy/exporters.py:129]().

Sources: [scrapy/exporters.py:88-134](), [scrapy/exporters.py:99](), [scrapy/exporters.py:110-116](), [scrapy/exporters.py:128-129]()

### `serialize_field` Implementation

[scrapy/exporters.py:65-69]()

The default implementation checks for a `serializer` key in the field's metadata. This allows defining serialization logic directly in the Item class or dataclass:

```python
# Example of metadata-based serialization
from dataclasses import dataclass, field

@dataclass
class Product:
    name: str
    price: float = field(metadata={"serializer": lambda x: f"$ {x}"})
```

If no serializer is provided, it returns the value unchanged using a lambda identity function [scrapy/exporters.py:68-69]().

Sources: [scrapy/exporters.py:65-69]()

---

## Concrete Exporters

### JsonLinesItemExporter
[scrapy/exporters.py:136-147]()
- Writes items as individual JSON objects, one per line.
- Uses `ScrapyJSONEncoder` for serialization [scrapy/exporters.py:141]().
- Appends `\n` to each encoded item [scrapy/exporters.py:145]().

Sources: [scrapy/exporters.py:136-147](), [scrapy/exporters.py:141](), [scrapy/exporters.py:145]()

### JsonItemExporter
[scrapy/exporters.py:149-188]()
- Exports items as a single JSON array (wrapped in `[]`).
- Manages `first_item` state to ensure correct comma placement between objects [scrapy/exporters.py:168-173]().
- Supports `indent` for pretty-printing, with a specific check for `indent > 0` [scrapy/exporters.py:156-158]().

Sources: [scrapy/exporters.py:149-188](), [scrapy/exporters.py:168-173](), [scrapy/exporters.py:156-158]()

### XmlItemExporter
[scrapy/exporters.py:190-252]()
- Uses `xml.sax.saxutils.XMLGenerator` to build the XML tree.
- Configurable `root_element` (default: `"items"`) and `item_element` (default: `"item"`).
- Handles nested structures by recursively converting and exporting elements.

Sources: [scrapy/exporters.py:190-252]()

### CsvItemExporter
[scrapy/exporters.py:255-307]()
- Exports items in CSV format using the Python `csv` module.
- The `fields_to_export` attribute determines the column order [scrapy/exporters.py:291-294]().
- Automatically handles header generation if `include_headers_line` is set (default: `True`) [scrapy/exporters.py:258]().
- Wraps the binary file in a `TextIOWrapper` to interface with the `csv` module [scrapy/exporters.py:269-272]().

Sources: [scrapy/exporters.py:255-307](), [scrapy/exporters.py:291-294](), [scrapy/exporters.py:258](), [scrapy/exporters.py:269-272]()

### PickleItemExporter
[scrapy/exporters.py:310-333]()
- Serializes items using Python's `pickle` module.
- The `protocol` argument can be used to specify the pickle protocol version [scrapy/exporters.py:314]().
- Each item is pickled and written to the file [scrapy/exporters.py:331]().

Sources: [scrapy/exporters.py:310-333](), [scrapy/exporters.py:314](), [scrapy/exporters.py:331]()

### MarshalItemExporter
[scrapy/exporters.py:336-359]()
- Serializes items using Python's `marshal` module.
- Each item is marshalled and written to the file [scrapy/exporters.py:357]().

Sources: [scrapy/exporters.py:336-359](), [scrapy/exporters.py:357]()

### PprintItemExporter
[scrapy/exporters.py:362-385]()
- Exports items using Python's `pprint` module for human-readable output.
- Each item is pretty-printed and written to the file [scrapy/exporters.py:383]().

Sources: [scrapy/exporters.py:362-385](), [scrapy/exporters.py:383]()

### PythonItemExporter
[scrapy/exporters.py:388-426]()
- Inherits from `BaseItemExporter` and is used to convert Items into plain Python types (dicts/lists).
- Recursively processes nested structures using `ItemAdapter` to ensure all components are primitive types.
- Its `export_item` method returns the converted dictionary instead of writing to a file stream [scrapy/exporters.py:411]().

Sources: [scrapy/exporters.py:388-426](), [scrapy/exporters.py:411]()

---

## Field Serialization and Tests

Field-level serialization is verified in the test suite (`tests/test_exporters.py`), ensuring that metadata-defined serializers take precedence over default behavior.

**Diagram: Serialization Logic Path**

```mermaid
flowchart LR
    Item["Item"] --> Adapter["ItemAdapter"]
    Adapter --> Meta["get_field_meta"]
    Meta -->|"serializer"| Serializer["serialize_field"]
    Serializer --> Output["Output Value"]
```

The test `test_field_custom_serializer` [tests/test_exporters.py:134-143]() demonstrates this by using a `CustomFieldItem` [tests/test_exporters.py:40-42]() where an `age` field is processed by a `custom_serializer` [tests/test_exporters.py:31-32]() during export.

Sources: [scrapy/exporters.py:65-69](), [tests/test_exporters.py:31-42](), [tests/test_exporters.py:134-143]()

---

## Implementation Checklist for Custom Exporters

To create a custom exporter, one should:
1. Inherit from `BaseItemExporter` [scrapy/exporters.py:42]().
2. Implement `export_item(item)` [scrapy/exporters.py:61-63]().
3. Call `self.get_serialized_fields(item)` to respect `fields_to_export` and `export_empty_fields` [scrapy/exporters.py:88-134]().
4. (Optional) Override `start_exporting` and `finish_exporting` for file-level framing (e.g., headers/footers) [scrapy/exporters.py:71-75]().

Sources: [scrapy/exporters.py:42-135]()

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/downloader-middleware.rst](docs/topics/downloader-middleware.rst)
- [docs/topics/extensions.rst](docs/topics/extensions.rst)
- [docs/topics/request-response.rst](docs/topics/request-response.rst)
- [docs/topics/settings.rst](docs/topics/settings.rst)
- [docs/topics/spider-middleware.rst](docs/topics/spider-middleware.rst)
- [docs/topics/spiders.rst](docs/topics/spiders.rst)
- [scrapy/settings/default_settings.py](scrapy/settings/default_settings.py)

</details>



This document explains Scrapy's hierarchical settings system and configuration management. Settings control the behavior of all Scrapy components, from core engine parameters to middleware, pipelines, and spiders themselves [docs/topics/settings.rst:7-12]().

For details on settings precedence, `SCRAPY_SETTINGS_MODULE`, `custom_settings`, `update_settings`, and the Settings API, see [Settings System Overview](#7.1). For an essential settings reference, see [Core Settings Reference](#7.2). For details on priority dictionaries for middlewares, pipelines, and extensions, see [Component Priority Dictionaries](#7.3).

## Settings System Architecture

Scrapy's settings system provides a global namespace of key-value mappings that components use to retrieve configuration values. The system is hierarchical, with six distinct levels of precedence that merge to form the final settings used during a crawl [docs/topics/settings.rst:10-12]().

### Settings Precedence Hierarchy

The following diagram illustrates how settings from different sources merge. Settings with higher numerical priority override those with lower priority [docs/topics/settings.rst:36-44]().

```mermaid
graph TB
    CLI["1. Command-line Settings (Priority 40)<br/>'scrapy crawl -s LOG_LEVEL=INFO'"]
    Spider["2. Spider Settings (Priority 30)<br/>'custom_settings' / 'update_settings()'"]
    Project["3. Project Settings (Priority 20)<br/>'settings.py'"]
    Addon["4. Add-on Settings (Priority 15)<br/>'AddonManager.update_settings()'"]
    Command["5. Command Defaults (Priority 10)<br/>'Command.default_settings'"]
    Global["6. Global Defaults (Priority 0)<br/>'scrapy.settings.default_settings'"]
    
    Final["Final 'Settings' Object<br/>'scrapy.settings.Settings' instance"]
    
    CLI --> Final
    Spider --> Final
    Project --> Final
    Addon --> Final
    Command --> Final
    Global --> Final
    
    style Final stroke-width:4px
```

Sources: [docs/topics/settings.rst:36-44]()

### Settings Loading Flow

The settings system initializes during crawler creation. Settings can be modified in the `from_crawler` or `update_settings` methods before the engine starts [docs/topics/settings.rst:91-106](), [docs/topics/settings.rst:109-129]().

```mermaid
sequenceDiagram
    participant Cmd as "scrapy.commands"
    participant CP as "scrapy.crawler.CrawlerProcess"
    participant C as "scrapy.crawler.Crawler"
    participant S as "scrapy.settings.Settings"
    participant Spider as "scrapy.spiders.Spider"
    
    Cmd->>CP: Initialize with settings
    CP->>S: Create Settings Instance
    Note over S: Load SCRAPY_SETTINGS_MODULE
    Note over S: Merge scrapy.settings.default_settings
    
    CP->>C: create_crawler(spider_cls)
    C->>S: Copy and Populate Settings
    
    C->>Spider: update_settings(settings)
    Note over Spider: Apply Spider.custom_settings<br/>Call Spider.update_settings()
    
    C->>Spider: from_crawler(crawler)
    Note over Spider: Can modify crawler.settings.set()
    
    Note over S: Settings frozen before Engine starts
```

Sources: [docs/topics/settings.rst:76-129](), [scrapy/settings/default_settings.py:1-14]()

## The Settings Class

Scrapy uses the `Settings` class and its parent `BaseSettings` from `scrapy/settings/__init__.py` to manage configuration. These classes provide a dictionary-like interface with additional methods for type conversion and priority management.

### Settings Class Hierarchy

The `BaseSettings` class implements `MutableMapping` and stores `SettingsAttribute` objects which pair values with their respective priority levels.

```mermaid
graph TB
    subgraph "Code Entities"
        BaseSettings["BaseSettings<br/>'scrapy/settings/__init__.py'"]
        Settings["Settings<br/>'scrapy/settings/__init__.py'"]
        Attr["SettingsAttribute<br/>'scrapy/settings/__init__.py'"]
    end
    
    BaseSettings --> Settings
    BaseSettings "1" *-- "many" Attr : "stores in self.attributes"
    
    subgraph "Key Accessor Methods"
        get["get(name, default=None)"]
        getbool["getbool(name, default=False)"]
        getint["getint(name, default=0)"]
        getfloat["getfloat(name, default=0.0)"]
        getlist["getlist(name, default=None)"]
        getdict["getdict(name, default=None)"]
    end
    
    subgraph "Key Mutation Methods"
        set["set(name, value, priority='project')"]
        update["update(values, priority='project')"]
    end
    
    Settings -.-> get
    Settings -.-> getbool
    Settings -.-> set
    Settings -.-> update
```

Sources: [scrapy/settings/__init__.py:54-78](), [scrapy/settings/__init__.py:81-109](), [scrapy/settings/__init__.py:144-200]()

### Accessing Settings

Components can access settings through different mechanisms depending on their context:

*   **In Spiders:** Settings are available via `self.settings` after initialization [docs/topics/spiders.rst:93-98]().
*   **In Components:** Middlewares, Pipelines, and Extensions typically access settings via the `from_crawler` class method [docs/topics/downloader-middleware.rst:70](), [docs/topics/extensions.rst:79-85]().

For deeper details, see [Settings System Overview](#7.1).

Sources: [docs/topics/settings.rst:209-232](), [docs/topics/spiders.rst:93-98]()

## Defining Settings at Different Levels

For comprehensive coverage of setting scopes, precedence levels, and customization hooks, refer to [Settings System Overview](#7.1). For specific default values of built-in settings, see [Core Settings Reference](#7.2).

## Component Priority Dictionaries

Settings like `DOWNLOADER_MIDDLEWARES`, `SPIDER_MIDDLEWARES`, and `ITEM_PIPELINES` use a "priority dictionary" pattern. Keys are component paths (strings or class objects), and values are integer orders [docs/topics/downloader-middleware.rst:16-19](), [docs/topics/settings.rst:185-204]().

```mermaid
graph LR
    subgraph "Dictionary Merging Logic"
        Base["Base Settings Dictionary<br/>(e.g. 'DOWNLOADER_MIDDLEWARES_BASE')"]
        User["User Settings Dictionary<br/>(e.g. 'DOWNLOADER_MIDDLEWARES')"]
    end
    
    Merged["Merged Dictionary<br/>'build_component_list'"]
    Sorted["Sorted Component List<br/>'MiddlewareManager'"]
    
    Base --> Merged
    User --> Merged
    Merged --> Sorted
    
    Note["Assigning 'None' = Disable component"]
    User -.-> Note
```

**Execution Order:**
*   **Request Path:** Components execute in **increasing** order (e.g., 100 before 200) [docs/topics/downloader-middleware.rst:30-36]().
*   **Response Path:** Components execute in **decreasing** order (e.g., 200 before 100) [docs/topics/downloader-middleware.rst:35-36]().

For complete implementation details on component build helpers and priority handling, see [Component Priority Dictionaries](#7.3).

Sources: [docs/topics/downloader-middleware.rst:28-43](), [docs/topics/spider-middleware.rst:29-44](), [docs/topics/extensions.rst:25-38](), [scrapy/settings/default_settings.py:66-67]()

## Special Configuration Considerations

*   **Picklability:** Setting values must be picklable to support serialization, especially when using `JOBDIR` [docs/topics/settings.rst:185](), [docs/topics/request-response.rst:139-144]().
*   **Import Paths:** When a setting references a callable (like a class), Scrapy supports both string import paths and the objects themselves [docs/topics/settings.rst:185-204]().
*   **Default Overrides:** `startproject` generates a `settings.py` that may set different values from the fallback defaults in `scrapy.settings.default_settings` [docs/topics/settings.rst:173-180]().

Sources: [docs/topics/settings.rst:177-206](), [scrapy/settings/default_settings.py:1-14](), [docs/topics/request-response.rst:139-144]()

---

# Page: Settings System Overview

# Settings System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/settings/__init__.py](scrapy/settings/__init__.py)
- [scrapy/utils/conf.py](scrapy/utils/conf.py)
- [scrapy/utils/project.py](scrapy/utils/project.py)
- [tests/test_cmdline/__init__.py](tests/test_cmdline/__init__.py)
- [tests/test_command_version.py](tests/test_command_version.py)
- [tests/test_settings/__init__.py](tests/test_settings/__init__.py)
- [tests/test_utils_conf.py](tests/test_utils_conf.py)
- [tests/test_utils_project.py](tests/test_utils_project.py)

</details>



## Purpose and Scope

This document explains Scrapy's settings system: the `Settings` class, the hierarchical precedence logic, how settings are populated from different sources, and how components access them. This system allows for granular configuration of the engine, spiders, and middlewares. For a reference of available keys, see [Core Settings Reference](7.2).

Sources: [scrapy/settings/__init__.py:33-343](), [scrapy/utils/project.py:112-141]()

## The Settings Class and BaseSettings

Scrapy's configuration is managed through the `Settings` class and its parent `BaseSettings` defined in `[scrapy/settings/__init__.py]()`. This class provides a dictionary-like interface with additional features for managing hierarchical configuration priorities.

Key characteristics:
- **Dict-like access:** Supports `settings['KEY']` or `settings.get('KEY')` [scrapy/settings/__init__.py:111-172]().
- **Priority Tracking:** Every value is stored inside a `SettingsAttribute` object which tracks the numerical priority of that specific entry [scrapy/settings/__init__.py:54-78]().
- **Typed getters:** Includes `getbool()`, `getint()`, `getfloat()`, `getlist()`, and `getdict()` to handle type coercion from environment variables or strings [scrapy/settings/__init__.py:173-255]().
- **Immutability:** Can be locked to prevent mid-crawl configuration changes [scrapy/settings/__init__.py:106]().

Sources: [scrapy/settings/__init__.py:33-343]()

## Settings Precedence Hierarchy

Settings are populated from multiple sources with strict precedence rules. When multiple sources define the same setting, the value from the highest-precedence source wins. The numerical values for these priorities are defined in `SETTINGS_PRIORITIES` [scrapy/settings/__init__.py:33-40]().

### Natural Language to Code Entity Space: Precedence Flow

The following diagram maps the conceptual precedence levels to the specific code entities and priority strings used in the Scrapy implementation.

Title: Settings Precedence Resolution Flow
```mermaid
flowchart TB
    subgraph "High_Precedence"
        CLI["1. Command Line<br/>Priority: 'cmdline' (40)"]
        Spider["2. Spider Settings<br/>Priority: 'spider' (30)"]
    end

    subgraph "Medium_Precedence"
        Project["3. Project Settings<br/>Priority: 'project' (20)"]
        Addon["4. Add-on Settings<br/>Priority: 'addon' (15)"]
    end

    subgraph "Low_Precedence"
        Command["5. Command Default<br/>Priority: 'command' (10)"]
        Global["6. Global Default<br/>Priority: 'default' (0)"]
    end
    
    Final["BaseSettings.attributes<br/>(Resolved via SettingsAttribute.set)"]
    
    CLI -- "set(..., priority='cmdline')" --> Final
    Spider -- "Spider.update_settings()" --> Final
    Project -- "setmodule(SCRAPY_SETTINGS_MODULE)" --> Final
    Addon -- "AddonManager.load_settings()" --> Final
    Command -- "ScrapyCommand.default_settings" --> Final
    Global -- "scrapy.settings.default_settings" --> Final
```
Sources: [scrapy/settings/__init__.py:33-40](), [scrapy/utils/project.py:112-141]()

**Precedence order** (Numerical values from [scrapy/settings/__init__.py:33-40]()):

| Level | Source | Priority String | Numerical Value | Mechanism |
|-------|--------|----------------|-----------------|-----------|
| 1 | Command-line | `cmdline` | 40 | Arguments passed via `-s` in CLI |
| 2 | Spider | `spider` | 30 | `custom_settings` or `update_settings()` |
| 3 | Project | `project` | 20 | `settings.py` module via `SCRAPY_SETTINGS_MODULE` |
| 4 | Add-on | `addon` | 15 | `AddonManager.load_settings()` |
| 5 | Command | `command` | 10 | `ScrapyCommand.default_settings` |
| 6 | Global | `default` | 0 | `scrapy.settings.default_settings` |

Sources: [scrapy/settings/__init__.py:33-42]()

## Populating Settings Levels

### 1. Command-Line Settings
Settings passed via the command line have the highest precedence, overriding any other settings. You can explicitly override settings using the `-s` (or `--set`) command-line option. These are applied with the `cmdline` priority (`40`) [scrapy/settings/__init__.py:39]().

Sources: [scrapy/settings/__init__.py:39](), [tests/test_cmdline/__init__.py:32-34]()

### 2. Spider Settings
Spiders can define their own settings that take precedence over project ones through attributes or class methods like `update_settings()` or `from_crawler()`, utilizing `spider` priority (`30`) [scrapy/settings/__init__.py:38]().

Sources: [scrapy/settings/__init__.py:38]()

### 3. Project Settings
Scrapy projects include a settings module, usually `settings.py`, where project-wide settings are defined. The `SCRAPY_SETTINGS_MODULE` environment variable designates which Python module contains these settings. These are loaded with `project` priority (`20`) [scrapy/settings/__init__.py:37]().

Sources: [scrapy/settings/__init__.py:37](), [scrapy/utils/project.py:ENVVAR](), [scrapy/utils/project.py:112-141]()

### 4. Add-on Settings
Add-ons can modify settings and should do so with `addon` priority (`15`) where possible [scrapy/settings/__init__.py:36]().

Sources: [scrapy/settings/__init__.py:36]()

### 5. Command-specific Default Settings
Each Scrapy command can have its own default settings, which override global default settings. These use the `command` priority (`10`) [scrapy/settings/__init__.py:35]().

Sources: [scrapy/settings/__init__.py:35]()

### 6. Global Default Settings
The `scrapy.settings.default_settings` module defines global default values for many built-in settings. These have the lowest priority (`default`, `0`) [scrapy/settings/__init__.py:34]().

Sources: [scrapy/settings/__init__.py:34]()

## Settings Lifecycle and Data Flow

The `Settings` object undergoes a specific lifecycle from instantiation to freezing within the `Crawler`.

### Natural Language to Code Entity Space: Crawler Initialization

This diagram tracks the `Settings` object as it moves through initialization and spider configuration methods.

Title: Settings Object Lifecycle within Crawler
```mermaid
sequenceDiagram
    participant C as "Crawler (scrapy.crawler.Crawler)"
    participant S as "Settings (scrapy.settings.Settings)"
    participant SP as "Spider (scrapy.Spider)"

    Note over C: "Crawler instantiated"
    C->>S: "Settings(values, priority='project')"
    Note right of S: "Initial project/cmdline settings"
    
    C->>SP: "spidercls.update_settings(S)"
    Note right of SP: "Applies custom_settings (priority 30)"
    
    Note over C: "Crawler.crawl() starts"
    Note over C: "Components initialized via from_crawler"
    
    C->>S: "freeze()"
    Note over S: "Settings.frozen = True"
```
Sources: [scrapy/settings/__init__.py:81-110](), [scrapy/utils/project.py:112-141]()

**Key Lifecycle Phases:**
1. **Instantiation:** `Settings` is initialized with project values or environment overrides via `get_project_settings()` [scrapy/utils/project.py:112-141]().
2. **Spider Merge:** Spider classes apply `custom_settings` or override settings via `update_settings()` with `spider` priority [scrapy/settings/__init__.py:38]().
3. **Freezing:** Settings are frozen to prevent modifications during the crawl execution.

Sources: [scrapy/settings/__init__.py:81-110](), [scrapy/utils/project.py:112-141]()

## Accessing and Updating Settings

### Implementation Detail: Settings Methods

The `BaseSettings` class provides specialized methods to handle different data types and ensure safe retrieval from the underlying `SettingsAttribute` storage [scrapy/settings/__init__.py:54-255]().

| Method | Role | Source |
|--------|--------------|--------|
| `get(name, default)` | Basic retrieval of the highest priority value. | [scrapy/settings/__init__.py:144-171]() |
| `getbool(name, default)` | Returns `True` for `1`, `"1"`, `True`, `"True"`. | [scrapy/settings/__init__.py:173-198]() |
| `getint(name, default)` | Coerces value to `int`. | [scrapy/settings/__init__.py:200-205]() |
| `getlist(name, default)` | Coerces to `list`. If value is string, splits by comma. | [scrapy/settings/__init__.py:215-231]() |
| `getdict(name, default)` | Coerces to `dict`. Supports JSON strings. | [scrapy/settings/__init__.py:233-255]() |
| `set(name, value, priority)` | Stores a value if the new priority >= current. | [scrapy/settings/__init__.py:69-76]() |
| `update(values, priority)` | Merges a mapping or another `BaseSettings` object. | [scrapy/settings/__init__.py:108-110]() |

Sources: [scrapy/settings/__init__.py:54-255]()

## Component Priority Dictionaries

Settings such as `DOWNLOADER_MIDDLEWARES`, `SPIDER_MIDDLEWARES`, and `ITEM_PIPELINES` use a "Component Priority Dictionary" pattern. These are mappings of `{path: priority_integer}`.

- **Merging:** Scrapy merges user-defined dictionaries with base component dictionaries.
- **Sorting:** Components are sorted by priority to determine execution order via `build_component_list()` [scrapy/utils/conf.py:20-63](). Lower numeric orders execute closer to the engine.
- **Disabling:** To disable a built-in component, assign `None` as its value in the project's settings dictionary [scrapy/utils/conf.py:61-62]().

Sources: [scrapy/utils/conf.py:20-63](), [tests/test_utils_conf.py:19-68]()

---

# Page: Core Settings Reference

# Core Settings Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/downloader-middleware.rst](docs/topics/downloader-middleware.rst)
- [docs/topics/extensions.rst](docs/topics/extensions.rst)
- [docs/topics/request-response.rst](docs/topics/request-response.rst)
- [docs/topics/settings.rst](docs/topics/settings.rst)
- [docs/topics/spider-middleware.rst](docs/topics/spider-middleware.rst)
- [docs/topics/spiders.rst](docs/topics/spiders.rst)
- [scrapy/settings/default_settings.py](scrapy/settings/default_settings.py)

</details>





This page provides reference documentation for essential Scrapy settings that control core framework behavior. These settings affect concurrency, download behavior, request/response handling, and basic spider configuration.

For information about the settings system architecture and precedence rules, see [7.1 Settings System Overview](). For settings specific to middlewares, pipelines, and extensions priority dictionaries, see [7.3 Component Priority Dictionaries]().

Sources: [docs/topics/settings.rst:1-18]()

## Concurrency and Performance Settings

These settings control how Scrapy manages concurrent requests and overall crawling performance.

### CONCURRENT_REQUESTS

**Default:** `16`

Maximum number of concurrent (simultaneous) requests performed by the Scrapy downloader across all domains [scrapy/settings/default_settings.py:47](). This is a global limit that constrains the total number of active requests at any given time.

Sources: [scrapy/settings/default_settings.py:47]()

### CONCURRENT_REQUESTS_PER_DOMAIN

**Default:** `8`

Maximum number of concurrent requests performed to any single domain [scrapy/settings/default_settings.py:48](). This limit is per-domain, allowing finer control over how aggressively Scrapy crawls individual sites.

Sources: [scrapy/settings/default_settings.py:48]()

### CONCURRENT_ITEMS

**Default:** `100`

Maximum number of concurrent items to process in parallel in the item pipeline [scrapy/settings/default_settings.py:46]().

Sources: [scrapy/settings/default_settings.py:46]()

### DOWNLOAD_DELAY

**Default:** `0`

Minimum time (in seconds) to wait between consecutive requests to the same domain [scrapy/settings/default_settings.py:70](). Decimal values are supported. Setting this to `0` means no delay.

**Randomization:** When `RANDOMIZE_DOWNLOAD_DELAY` is enabled (default), the actual delay for a request is calculated as a random value between `0.5 * DOWNLOAD_DELAY` and `1.5 * DOWNLOAD_DELAY` [scrapy/settings/default_settings.py:173]().

Sources: [scrapy/settings/default_settings.py:70](), [scrapy/settings/default_settings.py:173]()

Sources: [scrapy/settings/default_settings.py:46-48](), [scrapy/settings/default_settings.py:70](), [scrapy/settings/default_settings.py:173]()

## Download Control Settings

### DOWNLOAD_TIMEOUT

**Default:** `180` (3 minutes)

Amount of time (in seconds) the downloader waits before timing out [scrapy/settings/default_settings.py:77](). This can be overridden per-request by setting the `download_timeout` key in the `Request.meta` dictionary [docs/topics/request-response.rst:148-168]().

Sources: [scrapy/settings/default_settings.py:77](), [docs/topics/request-response.rst:148-168]()

### DOWNLOAD_MAXSIZE

**Default:** `1073741824` (1 GiB)

Maximum response body size (in bytes) allowed [scrapy/settings/default_settings.py:75](). Responses exceeding this limit are aborted to prevent memory exhaustion.

Sources: [scrapy/settings/default_settings.py:75]()

### DOWNLOAD_WARNSIZE

**Default:** `33554432` (32 MiB)

If response size exceeds this value, a warning is logged but the download continues [scrapy/settings/default_settings.py:81]().

Sources: [scrapy/settings/default_settings.py:81]()

### DOWNLOAD_FAIL_ON_DATALOSS

**Default:** `True`

Whether to fail on broken responses where the declared `Content-Length` header doesn't match the actual received content [scrapy/settings/default_settings.py:72]().

Sources: [scrapy/settings/default_settings.py:72]()

Sources: [scrapy/settings/default_settings.py:72](), [scrapy/settings/default_settings.py:75](), [scrapy/settings/default_settings.py:77](), [scrapy/settings/default_settings.py:81](), [docs/topics/request-response.rst:148-168]()

## Request and Response Settings

### USER_AGENT

**Default:** `"scrapybot"`

Default User-Agent header sent with requests [scrapy/settings/default_settings.py:225](). It is typically overridden in the project's `settings.py` or can be disabled by setting the value to `None` in `DOWNLOADER_MIDDLEWARES` for the `UserAgentMiddleware` [docs/topics/downloader-middleware.rst:47-58]().

Sources: [scrapy/settings/default_settings.py:225](), [docs/topics/downloader-middleware.rst:47-58]()

### DEFAULT_REQUEST_HEADERS

**Default:**
```python
{
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en",
}
```
Default headers applied to all HTTP requests [scrapy/settings/default_settings.py:53-54]().

Sources: [scrapy/settings/default_settings.py:53-54]()

### ROBOTSTXT_OBEY

**Default:** `False`

If enabled, Scrapy respects `robots.txt` rules by filtering out disallowed requests [scrapy/settings/default_settings.py:194]().

Sources: [scrapy/settings/default_settings.py:194]()

Sources: [scrapy/settings/default_settings.py:53-54](), [scrapy/settings/default_settings.py:194](), [scrapy/settings/default_settings.py:225](), [docs/topics/downloader-middleware.rst:47-58]()

## Duplicate Filtering and Fingerprinting

### DUPEFILTER_CLASS

**Default:** `'scrapy.dupefilters.RFPDupeFilter'`

Class used to detect and filter duplicate requests [scrapy/settings/default_settings.py:82]().

Sources: [scrapy/settings/default_settings.py:82]()

### REQUEST_FINGERPRINTER_CLASS

**Default:** `'scrapy.utils.request.RequestFingerprinter'`

Class responsible for generating request fingerprints used for duplicate detection and caching [scrapy/settings/default_settings.py:187]().

Sources: [scrapy/settings/default_settings.py:187]()

Sources: [scrapy/settings/default_settings.py:82](), [scrapy/settings/default_settings.py:187]()

## Settings Relationships Diagram

The following diagram associates the natural language concepts of concurrency and delay with their corresponding code entities in `scrapy.settings.default_settings`.

**Diagram: Concurrency and Throttling Settings Map**

```mermaid
graph TB
    subgraph "Concurrency_Control"
        CR["CONCURRENT_REQUESTS Global Limit"]
        CRPD["CONCURRENT_REQUESTS_PER_DOMAIN Domain Limit"]
        DD["DOWNLOAD_DELAY Inter-request wait"]
        RDD["RANDOMIZE_DOWNLOAD_DELAY Jitter toggle"]
        
        CR -->|"constrains"| CRPD
        DD -->|"affects_effective"| CRPD
        RDD -->|"modifies"| DD
    end
    
    subgraph "AutoThrottle_Subsystem"
        ATE["AUTOTHROTTLE_ENABLED Extension toggle"]
        ATS["AUTOTHROTTLE_START_DELAY Initial delay"]
        ATM["AUTOTHROTTLE_MAX_DELAY Upper bound"]
        ATC["AUTOTHROTTLE_TARGET_CONCURRENCY Target parallel load"]
        
        ATE -->|"controls"| ATS
        ATE -->|"controls"| ATM
        ATE -->|"controls"| ATC
        ATE -.->|"dynamically_adjusts"| DD
    end
```

Sources: [scrapy/settings/default_settings.py:47-48](), [scrapy/settings/default_settings.py:70](), [scrapy/settings/default_settings.py:173](), [scrapy/settings/default_settings.py:233-238]()

## Settings Loading and Precedence

Settings are loaded with a strict priority hierarchy. Command-line settings always override spider, project, and global defaults [docs/topics/settings.rst:36-44](). The priority levels are defined in Scrapy settings management components [docs/topics/settings.rst:36-44]().

**Diagram: Precedence Hierarchy**

```mermaid
graph TB
    CLI["1. Command Line (-s) Priority: cmdline"]
    Spider["2. Spider Settings custom_settings Priority: spider"]
    Project["3. Project Settings settings.py Priority: project"]
    Addon["4. Add-on Settings Priority: addon"]
    CmdDef["5. Command Defaults Priority: command"]
    GlobalDef["6. Global Defaults Priority: default"]
    
    Final["Final Configuration Value"]
    
    CLI --> Final
    Spider --> Final
    Project --> Final
    Addon --> Final
    CmdDef --> Final
    GlobalDef --> Final
```

Sources: [docs/topics/settings.rst:36-44](), [docs/topics/settings.rst:77-90]()

## Core Component Integration

This diagram bridges the settings defined in `default_settings.py` to the logical components that consume them in the framework.

**Diagram: Settings Infrastructure Entities**

```mermaid
graph TB
    subgraph "Code_Entities"
        ENG["ExecutionEngine"]
        DL["Downloader"]
        DM["DownloaderMiddlewareManager"]
        DS["default_settings.py"]
    end

    subgraph "Settings_Entities"
        CR["CONCURRENT_REQUESTS"]
        DD["DOWNLOAD_DELAY"]
        DMW["DOWNLOADER_MIDDLEWARES"]
    end

    DS -.->|"provides_defaults"| ENG
    CR -.->|"consumed_by"| ENG
    DD -.->|"consumed_by"| DL
    DMW -.->|"instantiated_by"| DM
```

Sources: [scrapy/settings/default_settings.py:47](), [scrapy/settings/default_settings.py:66-67](), [scrapy/settings/default_settings.py:70]()

## Accessing Settings in Code

Settings are accessed through the `settings` object available in various components. The `BaseSettings` class provides methods to retrieve values with automatic type conversion [docs/topics/settings.rst:7-12]().

**In Spiders:**
Settings are available via `self.settings` after initialization [docs/topics/spiders.rst:93-98](). If settings are needed during `__init__`, the `from_crawler` class method must be overridden to access `crawler.settings` [docs/topics/spiders.rst:123-130]().

**In Components:**
Components typically access settings in the `from_crawler` method. For example, an extension might check `crawler.settings.getbool("MYEXT_ENABLED")` to decide whether to instantiate itself or raise `NotConfigured` [docs/topics/extensions.rst:78-83]().

**Modification:**
Spiders can define their own settings via the `custom_settings` attribute [docs/topics/spiders.rst:74-81]() or by implementing the `update_settings` class method [docs/topics/spiders.rst:146-151](). When using `update_settings`, it is recommended to explicitly set the `"spider"` priority [docs/topics/settings.rst:106]().

Sources: [docs/topics/settings.rst:7-12](), [docs/topics/settings.rst:103-107](), [docs/topics/settings.rst:106](), [docs/topics/settings.rst:123-130](), [docs/topics/settings.rst:219-224](), [docs/topics/extensions.rst:78-83](), [docs/topics/spiders.rst:74-81](), [docs/topics/spiders.rst:93-98](), [docs/topics/spiders.rst:123-130](), [docs/topics/spiders.rst:146-151]()

---

# Page: Component Priority Dictionaries

# Component Priority Dictionaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/components.rst](docs/topics/components.rst)
- [docs/topics/downloader-middleware.rst](docs/topics/downloader-middleware.rst)
- [docs/topics/extensions.rst](docs/topics/extensions.rst)
- [docs/topics/request-response.rst](docs/topics/request-response.rst)
- [docs/topics/settings.rst](docs/topics/settings.rst)
- [docs/topics/spider-middleware.rst](docs/topics/spider-middleware.rst)
- [docs/topics/spiders.rst](docs/topics/spiders.rst)
- [scrapy/middleware.py](scrapy/middleware.py)
- [scrapy/settings/default_settings.py](scrapy/settings/default_settings.py)
- [scrapy/utils/misc.py](scrapy/utils/misc.py)
- [tests/test_middleware.py](tests/test_middleware.py)
- [tests/test_utils_misc/__init__.py](tests/test_utils_misc/__init__.py)

</details>



Component priority dictionaries are a configuration pattern used throughout Scrapy to define ordered collections of pluggable components. This mechanism allows users to customize which components are enabled, their execution order, and whether to disable built-in components. This applies to middlewares, pipelines, extensions, and other pluggable systems.

For information about the settings system hierarchy itself, see [7.1](). For core settings reference, see [7.2]().

---

## Overview and Purpose

Component priority dictionaries enable Scrapy's extensibility by providing a standardized way to:

- Define which components should be loaded [docs/topics/settings.rst:7-12]().
- Control the order in which components are invoked [docs/topics/downloader-middleware.rst:30-32]().
- Disable built-in components without modifying core code [docs/topics/downloader-middleware.rst:44-46]().
- Add custom components alongside built-in ones [docs/topics/downloader-middleware.rst:38-42]().
- Override component priorities on a per-spider basis using `custom_settings` [docs/topics/settings.rst:76-90]() or `update_settings` [docs/topics/settings.rst:102-105]().

The pattern is used by all major pluggable systems in Scrapy, including downloader middlewares, spider middlewares, item pipelines, and extensions [scrapy/settings/default_settings.py:65-202]().

Sources: [docs/topics/settings.rst:7-17](), [scrapy/settings/default_settings.py:65-202](), [docs/topics/downloader-middleware.rst:44-46](), [docs/topics/settings.rst:76-105]()

---

## Dictionary Format

A component priority dictionary is a standard Python `dict` where:

- **Keys** are component identifiers (either class objects or import path strings) [docs/topics/settings.rst:190-196]().
- **Values** are integer priorities or `None` [docs/topics/downloader-middleware.rst:46-47]().

### Valid Key Formats

Components can be specified in two ways. Scrapy resolves string paths into actual Python classes using internal utilities [docs/topics/settings.rst:190-196]().

```python
# As an import path string
ITEM_PIPELINES = {
    "mybot.pipelines.validate.ValidateMyItem": 300,
}

# As a class object
from mybot.pipelines.validate import ValidateMyItem
ITEM_PIPELINES = {
    ValidateMyItem: 300,
}
```
[docs/topics/settings.rst:201-209]()

### Priority Values

| Value Type | Meaning |
|------------|---------|
| `int` | Component is enabled with the specified priority |
| `None` | Component is disabled [docs/topics/downloader-middleware.rst:46-47]() |

Lower priority numbers are processed **before** higher priority numbers for request-like flows (closer to the engine) [docs/topics/downloader-middleware.rst:31-36]().

Sources: [docs/topics/settings.rst:189-211](), [docs/topics/downloader-middleware.rst:44-54]()

---

## Settings Structure and Merging

### Base and User Settings

Component priority dictionaries follow a naming convention where framework defaults are stored in a `_BASE` setting and user overrides are stored in the primary setting name. Scrapy merges these to generate a sorted sequence [docs/topics/downloader-middleware.rst:28-32]().

### Diagram: Component Priority Dictionary Merging Flow

```mermaid
graph TB
    subgraph "Settings Sources"
        Default["scrapy.settings.default_settings"]
        Project["settings.py"]
        Spider["Spider.custom_settings"]
    end

    subgraph "Code Entities"
        SettingsObj["scrapy.settings.Settings"]
        Crawler["scrapy.crawler.Crawler"]
    end

    Default -->|"priority='default'"| SettingsObj
    Project -->|"priority='project'"| SettingsObj
    Spider -->|"priority='spider'"| SettingsObj

    SettingsObj -->|"accessed_by"| Crawler
    Crawler -->|"provides_settings_to"| Manager["MiddlewareManager"]
    
    Manager -->|"calls_utility"| BCL["scrapy.middleware.MiddlewareManager._get_mwlist_from_settings"]
    BCL -->|"returns_merged_list"| Final["Sorted Sequence of Components"]
```
Sources: [docs/topics/settings.rst:36-44](), [docs/topics/downloader-middleware.rst:28-32](), [docs/topics/settings.rst:218-228](), [scrapy/middleware.py:88-114]()

### Common Setting Pairs

| User Setting | Base Setting | Purpose |
|-------------|--------------|---------|
| `DOWNLOADER_MIDDLEWARES` | `DOWNLOADER_MIDDLEWARES_BASE` | Downloader middleware [scrapy/settings/default_settings.py:66-67]() |
| `SPIDER_MIDDLEWARES` | `SPIDER_MIDDLEWARES_BASE` | Spider middleware [scrapy/settings/default_settings.py:207-208]() |
| `ITEM_PIPELINES` | `ITEM_PIPELINES_BASE` | Item pipelines [scrapy/settings/default_settings.py:135-136]() |
| `EXTENSIONS` | `EXTENSIONS_BASE` | Extensions [scrapy/settings/default_settings.py:84-85]() |

Sources: [scrapy/settings/default_settings.py:65-208](), [docs/topics/downloader-middleware.rst:28-32]()

---

## Processing Flow and Helpers

The component loading process involves resolving dictionary keys into classes and instantiating them using the `Crawler`.

### Implementation Logic

Components are typically initialized via a class method `from_crawler` if it exists, allowing them to access the global `settings` and `signals` [docs/topics/extensions.rst:79-97](). This logic is encapsulated in `build_from_crawler` [scrapy/utils/misc.py:174-198]().

### Diagram: Component Loading Pipeline

```mermaid
graph LR
    Dict["Priority Dictionary"] --> Manager["MiddlewareManager"]
    
    subgraph "Code Entity Space"
        BFC["scrapy.utils.misc.build_from_crawler"]
        FC["from_crawler()"]
        Init["__init__()"]
        LO["scrapy.utils.misc.load_object"]
    end
    
    Manager -->|"resolves_path"| LO[scrapy.utils.misc.load_object]
    LO -->|"instantiates_via"| BFC[scrapy.utils.misc.build_from_crawler]
    BFC -->|"checks_for"| FC[from_crawler()]
    FC --> Instance["Component Instance"]
    BFC -->|"fallback_to"| Init[__init__()]
    Init --> Instance
```
Sources: [docs/topics/extensions.rst:79-97](), [scrapy/middleware.py:88-114](), [scrapy/utils/misc.py:174-198]()

---

## Execution Order and Direction

### Priority and Invocation Order

Priority values determine the order of component invocation. Components with lower numbers are considered "closer to the engine", while higher numbers are "closer to the external resource" (like the internet or the spider) [docs/topics/downloader-middleware.rst:31-36]().

### Method-Specific Order Rules

Scrapy components often process data in two directions (e.g., Requests going out and Responses coming in). The `MiddlewareManager` and its subclasses handle the ordering by appending methods to a `deque` [scrapy/middleware.py:53]().

| Component Type | Method | Order | Description |
|---------------|--------|-------|----------------|
| Downloader Middleware | `process_request` | Increasing (100, 200, ...) | Closer to engine $\rightarrow$ Closer to Downloader [docs/topics/downloader-middleware.rst:34-37]() |
| Downloader Middleware | `process_response` | Decreasing (..., 200, 100) | Closer to Downloader $\rightarrow$ Closer to engine [docs/topics/downloader-middleware.rst:34-37]() |
| Spider Middleware | `process_spider_input` | Increasing | Closer to engine $\rightarrow$ Closer to Spider [docs/topics/spider-middleware.rst:34-37]() |
| Spider Middleware | `process_spider_output` | Decreasing | Closer to Spider $\rightarrow$ Closer to engine [docs/topics/spider-middleware.rst:37-39]() |
| Item Pipeline | `process_item` | Increasing | Sequential processing through defined stages |
| Extensions | Loading Order | Increasing | Priorities determine the loading sequence [docs/topics/extensions.rst:31-33]() |

Sources: [docs/topics/downloader-middleware.rst:31-37](), [docs/topics/spider-middleware.rst:30-39](), [docs/topics/extensions.rst:31-39](), [scrapy/middleware.py:53]()

---

## Common Patterns

### Disabling a Built-in Component
To disable a component defined in the `_BASE` settings, set its priority to `None` in your project settings [docs/topics/downloader-middleware.rst:44-47]().

```python
DOWNLOADER_MIDDLEWARES = {
    "scrapy.downloadermiddlewares.useragent.UserAgentMiddleware": None,
}
```
[docs/topics/downloader-middleware.rst:51-54]()

### Adding a Custom Component
Assign it a priority value based on where it should execute relative to built-in components [docs/topics/downloader-middleware.rst:38-42]().

```python
DOWNLOADER_MIDDLEWARES = {
    "myproject.middlewares.CustomDownloaderMiddleware": 543,
}
```
[docs/topics/downloader-middleware.rst:24-26]()

### Per-Spider Settings
Spiders can override these dictionaries using the `custom_settings` attribute [docs/topics/settings.rst:76-90]() or the `update_settings` class method [docs/topics/settings.rst:102-105]().

Sources: [docs/topics/settings.rst:76-105]()

---

## Summary

Component priority dictionaries are Scrapy's primary mechanism for configuring pluggable components:

1.  **Format**: `dict` with component paths/classes as keys, integer priorities or `None` as values [docs/topics/settings.rst:190-209]().
2.  **Merging**: User settings merge with base settings to create a final ordered list. This is handled internally by `MiddlewareManager._get_mwlist_from_settings` [scrapy/middleware.py:88-114]().
3.  **Ordering**: Lower numbers execute first for request/input flows; higher numbers execute first for response/output flows [docs/topics/downloader-middleware.rst:31-36]().
4.  **Disabling**: Set priority to `None` to disable built-in components [docs/topics/downloader-middleware.rst:44-47]().
5.  **Instantiation**: Components are built using `MiddlewareManager.from_crawler`, supporting the `from_crawler` factory pattern for dependency injection [scrapy/middleware.py:88-114]().

Sources: [docs/topics/settings.rst:189-211](), [docs/topics/downloader-middleware.rst:28-36](), [scrapy/middleware.py:88-114]()

---

# Page: Spider Development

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

# Page: Spider Types and Patterns

# Spider Types and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/spiderloader.py](scrapy/spiderloader.py)
- [scrapy/spiders/__init__.py](scrapy/spiders/__init__.py)
- [scrapy/spiders/crawl.py](scrapy/spiders/crawl.py)
- [scrapy/spiders/feed.py](scrapy/spiders/feed.py)
- [scrapy/spiders/sitemap.py](scrapy/spiders/sitemap.py)
- [scrapy/templates/spiders/basic.tmpl](scrapy/templates/spiders/basic.tmpl)
- [scrapy/templates/spiders/crawl.tmpl](scrapy/templates/spiders/crawl.tmpl)
- [scrapy/templates/spiders/csvfeed.tmpl](scrapy/templates/spiders/csvfeed.tmpl)
- [scrapy/templates/spiders/xmlfeed.tmpl](scrapy/templates/spiders/xmlfeed.tmpl)
- [scrapy/utils/curl.py](scrapy/utils/curl.py)
- [scrapy/utils/sitemap.py](scrapy/utils/sitemap.py)
- [scrapy/utils/spider.py](scrapy/utils/spider.py)
- [tests/test_http_request_json.py](tests/test_http_request_json.py)
- [tests/test_spider.py](tests/test_spider.py)
- [tests/test_spider_crawl.py](tests/test_spider_crawl.py)
- [tests/test_spider_sitemap.py](tests/test_spider_sitemap.py)
- [tests/test_spiderloader/__init__.py](tests/test_spiderloader/__init__.py)
- [tests/test_utils_curl.py](tests/test_utils_curl.py)
- [tests/test_utils_misc/test_return_with_argument_inside_generator.py](tests/test_utils_misc/test_return_with_argument_inside_generator.py)
- [tests/test_utils_sitemap.py](tests/test_utils_sitemap.py)
- [tests/test_utils_spider.py](tests/test_utils_spider.py)

</details>



This page documents Scrapy's built-in spider classes, their attributes and methods, and the patterns used to implement common crawling strategies. It covers `Spider`, `CrawlSpider` with `Rule`, `SitemapSpider`, `XMLFeedSpider`, `CSVFeedSpider`, and spider loading via `SpiderLoader`.

---

## Spider Class Hierarchy

All built-in spider types inherit from the base `Spider` class defined in `scrapy/spiders/__init__.py`.

**Spider class hierarchy**

```mermaid
classDiagram
    class object_ref["object_ref\n(scrapy/utils/trackref.py)"]
    class Spider["Spider\n(scrapy/spiders/__init__.py)"] {
        +name: str
        +start_urls: list[str]
        +custom_settings: dict
        +start() AsyncIterator
        +parse(response) Any
        +closed(reason)
        +from_crawler(crawler) Self
        +update_settings(settings)
        +log(message, level)
    }
    class CrawlSpider["CrawlSpider\n(scrapy/spiders/crawl.py)"] {
        +rules: Sequence[Rule]
        +parse_start_url(response) Any
        +parse_with_rules(response, callback, cb_kwargs, follow)
        +process_results(response, results)
        -_requests_to_follow(response)
        -_compile_rules()
        -_follow_links: bool
    }
    class SitemapSpider["SitemapSpider\n(scrapy/spiders/sitemap.py)"] {
        +sitemap_urls: Sequence[str]
        +sitemap_rules: list[tuple]
        +sitemap_follow: list
        +sitemap_alternate_links: bool
        +sitemap_filter(entries) Iterable
    }
    class XMLFeedSpider["XMLFeedSpider\n(scrapy/spiders/feed.py)"] {
        +itertag: str
        +iterator: str
        +namespaces: Sequence[tuple]
        +parse_node(response, selector) Any
        +adapt_response(response) Response
    }
    class CSVFeedSpider["CSVFeedSpider\n(scrapy/spiders/feed.py)"] {
        +delimiter: str
        +quotechar: str
        +headers: Sequence[str]
        +parse_row(response, row) Any
        +adapt_response(response) Response
    }
    object_ref <|-- Spider
    Spider <|-- CrawlSpider
    Spider <|-- SitemapSpider
    Spider <|-- XMLFeedSpider
    Spider <|-- CSVFeedSpider
```

Sources: [scrapy/spiders/__init__.py:33-181](), [scrapy/spiders/crawl.py:106-113](), [scrapy/spiders/sitemap.py:29-35]()

---

## Spider (Base Class)

`Spider` is the foundation for all spiders in Scrapy. It provides the default mechanism for starting a crawl and handling responses.

### Key Attributes

| Attribute | Type | Description |
|---|---|---|
| `name` | `str` | Unique identifier for the spider. Required for instantiation. [scrapy/spiders/__init__.py:41-51]() |
| `start_urls` | `list[str]` | URLs from which `start()` generates initial requests. [scrapy/spiders/__init__.py:45-54]() |
| `custom_settings` | `dict \| None` | Settings overrides applied at "spider" priority. [scrapy/spiders/__init__.py:42, 167-168]() |
| `crawler` | `Crawler` | Bound `Crawler` instance set during initialization. [scrapy/spiders/__init__.py:85]() |
| `settings` | `BaseSettings` | Reference to the crawler's settings. [scrapy/spiders/__init__.py:86]() |
| `logger` | `SpiderLoggerAdapter` | A logger instance named after the spider. [scrapy/spiders/__init__.py:57-62]() |

### Key Methods

**`async def start()`** [scrapy/spiders/__init__.py:89-137]()
An async generator yielding initial `Request` objects. By default, it iterates `start_urls` and yields a `Request` for each with `dont_filter=True` [scrapy/spiders/__init__.py:135-136](). This is the modern asynchronous entry point for initial requests introduced in version 2.13. For backward compatibility, users can still define a synchronous `start_requests()` [scrapy/spiders/__init__.py:124-133]().

**`def parse(response, **kwargs)`** [scrapy/spiders/__init__.py:145-164]()
The default callback for responses. Raises `NotImplementedError` in the base class if not overridden [scrapy/spiders/__init__.py:162-164]().

**`@classmethod from_crawler(cls, crawler, *args, **kwargs)`** [scrapy/spiders/__init__.py:79-82]()
Factory method that creates the spider and sets the `crawler` and `settings` attributes via `_set_crawler` [scrapy/spiders/__init__.py:84-88]().

**`@classmethod update_settings(cls, settings)`** [scrapy/spiders/__init__.py:167-168]()
Modifies settings during spider initialization. It sets `custom_settings` with `priority="spider"`.

**`@staticmethod close(spider, reason)`** [scrapy/spiders/__init__.py:175-179]()
Hook called when the spider closes. It checks for a `closed` method on the spider instance and calls it if it exists.

### Spider Lifecycle and Data Flow

**Spider method invocation sequence**

```mermaid
sequenceDiagram
    participant Crawler["Crawler (scrapy/crawler.py)"]
    participant Spider["Spider (scrapy/spiders/__init__.py)"]
    participant Engine["ExecutionEngine (scrapy/core/engine.py)"]
    participant Scraper["Scraper (scrapy/core/scraper.py)"]

    Crawler->>Spider: "from_crawler(crawler)"
    Spider->>Spider: "_set_crawler(crawler)"
    Crawler->>Engine: "open_spider(spider)"
    Engine->>Spider: "start()"
    Spider-->>Engine: "yield Request(url, dont_filter=True)"
    Engine-->>Scraper: "Response"
    Scraper-->>Spider: "_parse(response)"
    Spider-->>Spider: "parse(response)"
    Spider-->>Scraper: "yield Request(...) or Item"
    Engine->>Spider: "close(spider, reason)"
    Spider-->>Spider: "closed(reason)"
```

Sources: [scrapy/spiders/__init__.py:79-137](), [scrapy/spiders/__init__.py:145-164](), [scrapy/spiders/__init__.py:175-179](), [tests/test_spider.py:22-24]()

---

## CrawlSpider

`CrawlSpider` is the recommended spider for scraping typical websites that require crawling pages [scrapy/spiders/crawl.py:1-6](). It uses a set of `Rule` objects to define its crawling behavior.

### `Rule` Object

`Rule` defines how links are extracted and which callbacks are used [scrapy/spiders/crawl.py:63-96]().

| Parameter | Description |
|---|---|
| `link_extractor` | Extracts links from responses. Defaults to a basic `LinkExtractor` [scrapy/spiders/crawl.py:76](). |
| `callback` | Function or method name to handle the response [scrapy/spiders/crawl.py:77](). |
| `cb_kwargs` | Keyword arguments for the callback [scrapy/spiders/crawl.py:79](). |
| `follow` | Whether to follow links from the current response. Defaults to `True` if no callback is provided [scrapy/spiders/crawl.py:82](). |
| `process_links` | Hook to filter or modify extracted links [scrapy/spiders/crawl.py:80](). |
| `process_request` | Hook to modify the generated `Request` [scrapy/spiders/crawl.py:81-83](). |
| `errback` | Function or method name to handle errors for requests generated by this rule [scrapy/spiders/crawl.py:78](). |
| `name` | An optional name for the rule [scrapy/spiders/crawl.py:84](). |
| `from_rules` | A set of rule names from which this rule can be applied [scrapy/spiders/crawl.py:85-89](). |

### Rule Processing Flow

**CrawlSpider: request generation logic**

```mermaid
flowchart TD
    R["Response received"] --> PW["parse_with_rules(response, callback, cb_kwargs, follow)"]
    PW --> CB["callback(response)"]
    CB --> PR["process_results(response, results)"]
    PR --> ITEMS["yield items/requests"]
    PW --> RTF["_requests_to_follow(response)"]
    RTF --> RULES["for each Rule in _rules"]
    RULES --> LE["rule.link_extractor.extract_links(response)"]
    LE --> PL["rule.process_links(links)"]
    PL --> LINK["for each Link"]
    LINK --> BR["_build_request(rule_index, link)"]
    BR --> REQ["Request(link.url, callback=_callback)"]
    REQ --> PREQ["rule.process_request(request, response)"]
    PREQ --> YIELD["yield Request to Engine"]
```

Sources: [scrapy/spiders/crawl.py:125-187](), [tests/test_spider_crawl.py:31-49]()

---

## SitemapSpider

`SitemapSpider` discovers URLs using sitemaps or `robots.txt` files [scrapy/spiders/sitemap.py:29-35]().

### Key Features

- **`sitemap_urls`**: List of sitemap or robots.txt URLs to start from [scrapy/spiders/sitemap.py:30]().
- **`sitemap_rules`**: A list of tuples `(regex, callback)` to map URLs to processing methods [scrapy/spiders/sitemap.py:31-32]().
- **`sitemap_follow`**: A list of regex patterns to follow specific sitemaps in a sitemap index [scrapy/spiders/sitemap.py:33]().
- **`sitemap_alternate_links`**: If enabled, follows alternate links (e.g., different languages) [scrapy/spiders/sitemap.py:34, 162-169]().
- **`sitemap_filter`**: A method that can be overridden to filter sitemap entries based on attributes like `lastmod` [scrapy/spiders/sitemap.py:63-71]()
- **Compression Support**: Automatically handles Gzip-compressed sitemaps using `gunzip` and `gzip_magic_number` detection [scrapy/spiders/sitemap.py:128-141]().

**SitemapSpider: request dispatch**

```mermaid
flowchart TD
    A["start()"] --> B["Request for each sitemap_url"]
    B --> C["_parse_sitemap(response)"]
    C --> D{"Is robots.txt?"}
    D -- "Yes" --> E["sitemap_urls_from_robots()"]
    E --> C
    D -- "No" --> F["Sitemap(body)"]
    F --> G{"Sitemap index?"}
    G -- "Yes" --> H["_get_urls_from_sitemapindex()"]
    H --> C
    G -- "No" --> I["For each URL entry"]
    I --> J["sitemap_filter(entries)"]
    J --> K["Match sitemap_rules"]
    K --> L["yield Request(loc, callback)"]
```

Sources: [scrapy/spiders/sitemap.py:59-120](), [scrapy/utils/sitemap.py:5-6]()

---

## XML and CSV Feed Spiders

These spiders are optimized for structured data feeds and are defined in `scrapy/spiders/feed.py`.

### XMLFeedSpider
Iterates over XML elements matching an `itertag`.
- **`iterator`**: The iteration strategy. Options include `"iternodes"` (uses `xmliter_lxml`, recommended), `"xml"`, or `"html"`. [scrapy/templates/spiders/xmlfeed.tmpl:8]()
- **`itertag`**: The tag to iterate over, defaults to `"item"`. [scrapy/templates/spiders/xmlfeed.tmpl:9]()
- **`namespaces`**: A list of `(prefix, uri)` tuples for XPath support. [tests/test_spider.py:47-50]()
- **`parse_node`**: The method to override for processing each matching node. It falls back to `parse_item` for backward compatibility. [tests/test_spider.py:52-58](), [tests/test_spider.py:80-96]()

### CSVFeedSpider
Iterates over CSV rows.
- **`delimiter`**: Column separator. [scrapy/templates/spiders/csvfeed.tmpl:8]()
- **`quotechar`**: Character used to quote fields. [scrapy/templates/spiders/csvfeed.tmpl:9]()
- **`headers`**: Column names. If not provided, `csviter` handles detection. [scrapy/templates/spiders/csvfeed.tmpl:10]()
- **`parse_row`**: The method to override for processing each row. [scrapy/templates/spiders/csvfeed.tmpl:13]()

Sources: [scrapy/spiders/feed.py](), [tests/test_spider.py:31-76](), [tests/test_spider.py:164-180]()

---

## Common Patterns

### Spider Discovery and Data Binding
Spiders are initialized with a `name` and optional keyword arguments which are bound to the instance [scrapy/spiders/__init__.py:47-52](). The `SpiderLoader` is responsible for finding and loading spider classes from `SPIDER_MODULES` [scrapy/spiderloader.py:58-62](). It checks for duplicate spider names and can warn or raise errors based on `SPIDER_LOADER_WARN_ONLY` setting [scrapy/spiderloader.py:64-82]().

**Code-to-Entity Mapping: Spider Initialization**

```mermaid
flowchart LR
    subgraph "Code Entities (scrapy/spiders/__init__.py)"
        S_CLASS["Spider Class"]
        S_INIT["__init__(name, **kwargs)"]
        S_FROM["from_crawler(crawler, *args, **kwargs)"]
        S_SET["_set_crawler(crawler)"]
    end
    subgraph "System State"
        S_NAME["self.name"]
        S_DICT["self.__dict__"]
        S_CRAWL["self.crawler"]
        S_SETT["self.settings"]
    end
    S_INIT --> S_NAME
    S_INIT --> S_DICT
    S_FROM --> S_INIT
    S_FROM --> S_SET
    S_SET --> S_CRAWL
    S_SET --> S_SETT
```

Sources: [scrapy/spiders/__init__.py:47-52](), [scrapy/spiderloader.py:58-62](), [scrapy/spiderloader.py:64-82]()

### Feed Parsing Logic
Feed spiders use specialized iterators to process large files efficiently.

**Code-to-Entity Mapping: Feed Iteration**

```mermaid
flowchart TD
    subgraph "Processors (scrapy/spiders/feed.py)"
        XML_P["XMLFeedSpider._parse"]
        CSV_P["CSVFeedSpider._parse"]
        XML_ITER["_iternodes(response)"]
        CSV_ITER["parse_rows(response)"]
    end
    subgraph "Utilities (scrapy/utils/iterators.py)"
        LXML_I["xmliter_lxml"]
        CSV_I["csviter"]
    end
    XML_P --> XML_ITER
    XML_ITER --> LXML_I
    CSV_P --> CSV_ITER
    CSV_ITER --> CSV_I
```

Sources: [scrapy/spiders/feed.py:80-157]()

### Result Processing Chaining
Both `XMLFeedSpider` and `CSVFeedSpider` implement a `process_results` hook. This allows for post-processing items (like adding metadata) before they are yielded to the engine via `iterate_spider_output`. The `iterate_spider_output` utility handles both synchronous and asynchronous generator outputs, including coroutines and `Deferred` objects [scrapy/utils/spider.py:39-47]().

### cURL to Request Conversion
A common pattern for reproducing browser requests is using the `curl_to_request_kwargs` utility, which parses a cURL command string into arguments compatible with `scrapy.Request` [scrapy/utils/curl.py:98-148](). It handles headers, cookies, and POST data [scrapy/utils/curl.py:135-148]().

Sources: [scrapy/spiders/__init__.py:47-52](), [scrapy/spiders/feed.py:37-157](), [scrapy/utils/curl.py:98-148](), [tests/test_utils_curl.py:16-21](), [scrapy/utils/spider.py:39-47]()

---

# Page: Data Extraction with Selectors

# Data Extraction with Selectors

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
- [scrapy/selector/__init__.py](scrapy/selector/__init__.py)
- [scrapy/selector/unified.py](scrapy/selector/unified.py)
- [scrapy/utils/response.py](scrapy/utils/response.py)
- [tests/test_selector.py](tests/test_selector.py)
- [tests/test_utils_response.py](tests/test_utils_response.py)

</details>



## Purpose and Scope

This document explains Scrapy's selector system for extracting data from HTML, XML, and JSON responses. Selectors provide XPath, CSS, and JMESPath query capabilities to parse and extract structured data from web pages within spider callbacks [docs/topics/selectors.rst:20-27]().

Scrapy selectors are built on top of the `parsel` library [docs/topics/selectors.rst:29-31](), providing high-performance data extraction by wrapping the `lxml` library for XML/HTML [docs/topics/selectors.rst:32-35]() and `jmespath` for JSON [tests/test_selector.py:60-61]().

Sources: [docs/topics/selectors.rst:20-35](), [tests/test_selector.py:60-61]()

## Architecture Overview

Scrapy's selector system is a specialized extension of the `parsel` library, designed to integrate seamlessly with Scrapy response objects (`TextResponse`, `HtmlResponse`, `XmlResponse`, `JsonResponse`). It provides automatic type detection and handles encoding based on the response headers [scrapy/selector/unified.py:60-71]().

Title: Selector and Response Interaction in Code Entity Space
```mermaid
graph TD
    subgraph "ScrapyResponseLayer" ["Scrapy Response Layer"]
        TextResponse["TextResponse"]
        HtmlResponse["HtmlResponse"]
        XmlResponse["XmlResponse"]
        JsonResponse["JsonResponse"]
    end
    
    subgraph "ScrapySelectorLayer" ["Scrapy Selector Layer"]
        Selector["Selector"]
        SelectorList["SelectorList"]
    end
    
    subgraph "ParselCoreLibrary" ["Parsel Library Core"]
        ParselSelector["parsel.Selector"]
        ParselSelectorList["parsel.SelectorList"]
    end
    
    HtmlResponse -- "inherits" --> TextResponse
    XmlResponse -- "inherits" --> TextResponse
    JsonResponse -- "inherits" --> TextResponse
    
    Selector -- "inherits" --> ParselSelector
    SelectorList -- "inherits" --> ParselSelectorList
    
    Selector -- "manages" --> SelectorList
    SelectorList -- "contains" --> Selector
    
    TextResponse -- "passed_to" --> Selector
    Selector -- "references" --> TextResponse
```

**Key Implementation Entities**

| Component | File | Description |
|-----------|------|-------------|
| `Selector` | [scrapy/selector/unified.py:32-111]() | Main class for selecting parts of response content. Inherits from `parsel.Selector` and adds Scrapy-specific response handling. |
| `SelectorList` | [scrapy/selector/unified.py:25-30]() | A subclass of `parsel.SelectorList` that tracks object references via `object_ref`. |
| `_response_from_text` | [scrapy/selector/unified.py:20-22]() | Internal helper to wrap raw text in a dummy response for consistent processing. |
| `object_ref` | [scrapy/selector/unified.py:10-10]() | Mixin used by `Selector` and `SelectorList` to track live objects for memory debugging. |

Sources: [scrapy/selector/unified.py:20-111](), [docs/topics/selectors.rst:29-35]()

## Response Integration

Selectors are typically accessed via the `response.selector` attribute, or through the shortcuts `response.xpath()` and `response.css()` [docs/topics/selectors.rst:53-69](). The `Selector` class maintains a reference to the original response in its `response` attribute [scrapy/selector/unified.py:106-106]().

### Type Inference Logic
The `Selector` automatically chooses the best parsing rules based on the input response type or the explicit `type` argument [scrapy/selector/unified.py:91-98]():

* `XmlResponse`: Inferred as `"xml"` [scrapy/selector/unified.py:92-93]().
* `JsonResponse`: Inferred as `"json"` [scrapy/selector/unified.py:94-95]().
* `HtmlResponse` (or `None`): Inferred as `"html"` [scrapy/selector/unified.py:96-97]().
* `TextResponse`: For other response types, `parsel` determines the type from the response body [scrapy/selector/unified.py:57-58]().

If a `type` is explicitly provided during instantiation, the inference is bypassed [scrapy/selector/unified.py:91-91]().

Sources: [scrapy/selector/unified.py:51-111](), [docs/topics/selectors.rst:73-106]()

## Core Selector Classes

### Selector Class
`scrapy.selector.Selector` is the primary interface for querying markup. It uses `__slots__` for memory efficiency and supports tracking references via `object_ref` [scrapy/selector/unified.py:73-74]().

**Constructor Usage**
The constructor accepts either a `response` or `text`, but not both [scrapy/selector/unified.py:84-87]().
```python
from scrapy.selector import Selector
# From response (preferred)
sel = Selector(response=response)
# From text (creates internal dummy response)
sel = Selector(text="<html><body><span>data</span></body></html>")
```

**Implementation details**:
* It automatically extracts the `base_url` from the response via `get_base_url` to handle relative links correctly [scrapy/selector/unified.py:104-104]().
* It initializes the underlying `parsel.Selector` with the response text and type [scrapy/selector/unified.py:111-111]().
* It uses `__slots__` to ensure it is memory efficient, specifically storing the `response` reference [scrapy/selector/unified.py:73-73]().

Sources: [scrapy/selector/unified.py:32-111](), [docs/topics/selectors.rst:83-106]()

### SelectorList Class
`SelectorList` is a collection of `Selector` objects. It is returned by `.xpath()` and `.css()` calls, allowing for nested queries [docs/topics/selectors.rst:173-184](), [scrapy/selector/unified.py:25-30]().

Title: Selector Selection and Extraction Flow
```mermaid
graph TD
    Input["Selector.xpath()_/_Selector.css()"]
    List["SelectorList"]
    
    Input -- "returns" --> List
    List -- ".get()" --> FirstMatch["str_|_None"]
    List -- ".getall()" --> AllMatches["list[str]"]
    
    subgraph "InternalIteration" ["Internal Iteration"]
        List -- "maps" --> Element["Selector"]
        Element -- "extracts" --> Data["TextData"]
    end
```

Sources: [scrapy/selector/unified.py:25-30](), [docs/topics/selectors.rst:151-184]()

## Extraction Techniques

### CSS and XPath
Scrapy supports standard CSS and XPath selection. XPath is particularly powerful as it allows navigating relationships and selecting text or attributes directly [docs/topics/selectors.rst:24-27]().

**Common Methods**:
* `.get()`: Returns the first match as a string, or `None` if no match is found [docs/topics/selectors.rst:158-162]().
* `.getall()`: Returns a list of all matched strings [docs/topics/selectors.rst:163]().
* `.attrib`: Accesses element attributes as a dictionary [docs/topics/selectors.rst:210-216]().

Sources: [docs/topics/selectors.rst:143-216]()

### JMESPath (JSON Extraction)
For responses containing JSON data, Scrapy supports JMESPath queries. This is integrated into the `Selector` class when the type is set to `"json"` [scrapy/selector/unified.py:94-95](). It allows for powerful filtering and projection of JSON structures, and the results can be further queried using XPath or CSS if the JSON contains HTML strings [tests/test_selector.py:135-171]().

Title: Cross-Format Extraction Workflow via Code Entities
```mermaid
graph LR
    JsonResponse["JsonResponse"]
    JMES_Query["jmespath('html_field')"]
    HTML_Fragment["Selector"]
    XPath_Query["xpath('//a/text()')"]
    Result["ExtractedString"]

    JsonResponse --> JMES_Query
    JMES_Query --> HTML_Fragment
    HTML_Fragment --> XPath_Query
    XPath_Query --> Result
```

Sources: [docs/topics/selectors.rst:143-216](), [scrapy/selector/unified.py:51-71](), [tests/test_selector.py:135-171]()

## Item Loaders Integration

Item Loaders provide a mechanism for populating items using selectors. They automate common tasks like joining multiple values and applying input/output processors [docs/topics/loaders.rst:10-25]().

**Usage Pattern**:
1. Instantiate `ItemLoader` with a `response` or `selector` [docs/topics/loaders.rst:59-59]().
2. Use `.add_xpath()` or `.add_css()` to collect data [docs/topics/loaders.rst:60-63]().
3. Call `.load_item()` to process and return the populated item [docs/topics/loaders.rst:65-65]().

Sources: [docs/topics/loaders.rst:10-65]()

## Selector Usage in Spiders and Shell

In a typical Scrapy spider, selectors are used within the `parse` callback to extract data from the `response` object [docs/intro/overview.rst:36-45]().

Title: Extraction Workflow in Spider Callbacks
```mermaid
graph LR
    Response["Response"]
    SelectorShortcut["response.css_/_response.xpath"]
    Item["ScrapedItem"]
    Requests["NewRequests"]

    Response --> SelectorShortcut
    SelectorShortcut -- "extracts" --> Item
    SelectorShortcut -- "finds_links" --> Requests
```

### Interactive Debugging
The Scrapy Shell provides an interactive environment to test selectors against live responses [docs/topics/shell.rst:7-15](). It automatically provides a `response` object and a `selector` shortcut [docs/topics/shell.rst:124-146]().

Sources: [docs/intro/overview.rst:36-45](), [scrapy/selector/unified.py:106-106]()

---

# Page: Advanced Spider Features

# Advanced Spider Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/contracts.rst](docs/topics/contracts.rst)
- [scrapy/commands/check.py](scrapy/commands/check.py)
- [scrapy/contracts/__init__.py](scrapy/contracts/__init__.py)
- [scrapy/contracts/default.py](scrapy/contracts/default.py)
- [scrapy/extension.py](scrapy/extension.py)
- [scrapy/pipelines/__init__.py](scrapy/pipelines/__init__.py)
- [tests/test_command_check.py](tests/test_command_check.py)
- [tests/test_contracts.py](tests/test_contracts.py)
- [tests/test_pipelines.py](tests/test_pipelines.py)
- [tests/test_request_attribute_binding.py](tests/test_request_attribute_binding.py)
- [tests/test_request_cb_kwargs.py](tests/test_request_cb_kwargs.py)
- [tests/test_signals.py](tests/test_signals.py)
- [tests/test_spider_start.py](tests/test_spider_start.py)
- [tests/test_spidermiddleware_process_start.py](tests/test_spidermiddleware_process_start.py)
- [tests/test_spidermiddleware_start.py](tests/test_spidermiddleware_start.py)

</details>



## Purpose and Scope

This page covers advanced spider lifecycle methods (`start()`, `from_crawler`), per-spider configuration (`custom_settings`), and the handling of `Request` metadata including `errbacks`, `cb_kwargs`, and the `meta` dictionary. It also documents the initialization flow through the `Crawler` and specialized spider implementations like `XMLFeedSpider`, `CSVFeedSpider`, and `SitemapSpider`.

For spider types and the base `Spider` class, see [8.1](). For data extraction with selectors, see [8.2]().

---

## Spider Discovery and Loading

Spiders are classes that define how a site (or group of sites) is scraped, including which requests to send and how to parse responses. The spider `name` must be unique as it is used by Scrapy to locate and instantiate the spider [scrapy/spiders/__init__.py:41-51]().

### The `SpiderLoader` Mechanism

The framework maps a `Request` to a specific `Spider` class using utility functions and class methods. A spider class can define `handles_request` to determine if it should process a specific URL [scrapy/spiders/__init__.py:171-172]().

**Diagram: Spider Discovery and Request Routing**

This diagram shows how Scrapy maps a `Request` to a specific `Spider` class using code entities found in the spider base and specialized implementations.

```mermaid
graph TD
    REQ["Request(url)"] --> HR["Spider.handles_request(request)"]
    HR --> UIS["url_is_from_spider(request.url, cls)"]

    subgraph "Request Routing (scrapy.spiders.Spider)"
    end

    CRAWL["Crawler.crawl()"] --> FC["Spider.from_crawler(crawler, *args, **kwargs)"]
    FC --> INIT["Spider.__init__(name, **kwargs)"]
    INIT --> SC["Spider._set_crawler(crawler)"]
    SC --> CONN["crawler.signals.connect(spider.close, signals.spider_closed)"]

    subgraph "Lifecycle Management (scrapy.crawler.Crawler)"
    end
```

Sources: [scrapy/spiders/__init__.py:79-82](), [scrapy/spiders/__init__.py:171-172](), [scrapy/spiders/__init__.py:85-87](), [scrapy/spiders/__init__.py:41-51]()

---

## Per-Spider Settings

Scrapy spiders can override project-level settings at `"spider"` priority [scrapy/spiders/__init__.py:167-168](). This allows individual spiders to have unique concurrency limits, delays, or pipeline configurations.

### `custom_settings` Class Attribute

The `custom_settings` attribute is a dictionary defined on the spider class [scrapy/spiders/__init__.py:42](). During the crawler initialization, `Spider.update_settings(settings)` is called to merge these into the global settings object [scrapy/spiders/__init__.py:167-169](). This allows for dynamic modification based on other settings or spider attributes.

```python
class MySpider(scrapy.Spider):
    name = "myspider"
    custom_settings = {
        "CONCURRENT_REQUESTS": 1,
        "DOWNLOAD_DELAY": 2.0,
        "DOWNLOAD_SLOTS": {
            "example.com": {"concurrency": 1, "delay": 2}
        }
    }
```

Sources: [scrapy/spiders/__init__.py:42](), [scrapy/spiders/__init__.py:167-169]()

---

### Factory Method: `from_crawler`

`from_crawler` is the standard factory method used by Scrapy to create spider instances [scrapy/spiders/__init__.py:79-82](). It receives the `Crawler` instance, which provides access to the engine, settings, and signals.

1.  **Instantiation**: The default implementation acts as a proxy to `__init__`, calling it with provided `args` and `kwargs` [scrapy/spiders/__init__.py:80]().
2.  **Binding**: The `crawler` and `settings` attributes are set in the new instance for later access via `_set_crawler` [scrapy/spiders/__init__.py:84-86]().
3.  **Signals**: Spiders can use this method to connect to signals, such as `spider_closed` [scrapy/spiders/__init__.py:87]().

Sources: [scrapy/spiders/__init__.py:79-87]()

---

## Spider Lifecycle and Request Flow

### The `start()` Method

`start()` is an asynchronous generator that yields the initial `Request` objects or items [scrapy/spiders/__init__.py:89-137](). It replaces the synchronous `start_requests()` method and supports `await` for asynchronous setup operations, such as authentication or dynamic URL generation [tests/test_spider_start.py:97-102](). The default implementation yields requests from `start_urls` with `dont_filter=True` [scrapy/spiders/__init__.py:135-136]().

**Diagram: Spider Initialization and Execution Flow**

This diagram maps the lifecycle from the `Crawler` initialization to the first yielded requests, including signal interactions.

```mermaid
sequenceDiagram
    participant C as "Crawler (scrapy.crawler.Crawler)"
    participant S as "Spider Class (scrapy.Spider)"
    participant I as "Spider Instance"
    participant EE as "ExecutionEngine (scrapy.core.engine)"

    C->>S: "from_crawler(crawler, *args, **kwargs)"
    S->>I: "__init__(name, **kwargs)"
    I->>C: "_set_crawler(crawler)"
    Note over I, C: Connects spider_closed signal
    C->>EE: "open_spider(spider)"
    EE->>I: "start() (AsyncIterator)"
    loop Initial Requests
        I-->>EE: "yield Request(url, dont_filter=True)"
    end
```

Sources: [scrapy/spiders/__init__.py:89-137](), [tests/test_spider_start.py:62-69](), [tests/test_spider_start.py:97-102]()

---

## Request Metadata and Callbacks

### `meta` and `cb_kwargs`

Scrapy manages data flow between requests and callbacks using two primary mechanisms:

1.  **`meta`**: A dictionary used for internal metadata and middleware communication. In `CrawlSpider`, it is used to track the rule index and link text [scrapy/spiders/crawl.py:133-139](). The `@meta` contract allows testing the `meta` attribute of the sample request [scrapy/contracts/default.py:55-69]().
2.  **`cb_kwargs`**: A dictionary of keyword arguments passed directly to the callback function. This allows for cleaner function signatures where the engine automatically maps dictionary keys to function arguments [scrapy/spiders/__init__.py:145-161](). The `@cb_kwargs` contract allows setting these arguments for testing [scrapy/contracts/default.py:36-51]().

Middleware can also modify `cb_kwargs` dynamically. For example, `process_spider_input` or `process_spider_output` can inject values into a request's `cb_kwargs` before it reaches the callback [tests/test_request_cb_kwargs.py:43-56]().

Sources: [scrapy/spiders/crawl.py:133-139](), [scrapy/spiders/__init__.py:145-161](), [tests/test_request_cb_kwargs.py:43-56](), [scrapy/contracts/default.py:36-51](), [scrapy/contracts/default.py:55-69]()

---

### `errback` Usage

An `errback` is a callable triggered when an exception occurs during request processing (e.g., DNS issues, timeouts). In `CrawlSpider`, a specialized `_errback` method handles failures by mapping them back to the rule that generated the request [scrapy/spiders/crawl.py:165-169]().

Rules in `CrawlSpider` allow defining an `errback` as either a callable or a string representing a spider method name [scrapy/spiders/crawl.py:72-76]().

**Diagram: Error Handling Flow with `errback`**

```mermaid
graph TD
    A["Request Sent"] --> B{"Download Error?"};
    B -- Yes --> C["Failure Object Created"];
    C --> D{"Request has errback?"};
    D -- Yes --> E["Call errback(Failure)"];
    D -- No --> F["Log Error and Drop Request"];
    E --> G["Errback Returns Items/Requests"];
    G --> H["Scraper Processes Output"];
    E --> I["Errback Re-raises Exception"];
    I --> F;
```

Sources: [scrapy/spiders/crawl.py:63-76](), [scrapy/spiders/crawl.py:165-169]()

---

## Spider Contracts for Testing Callbacks

Scrapy provides a contract system to test spider callbacks directly from their docstrings. This allows for quick validation of callback behavior without running a full crawl. Contracts are defined using `@` directives within the callback's docstring [docs/topics/contracts.rst:20-31]().

The `scrapy check` command is used to run these contract checks [docs/topics/contracts.rst:55](). It ignores `ITEM_PIPELINES` and `FEEDS` by default to focus on callback output, but these can be re-enabled via command-line options [scrapy/commands/check.py:97-99]().

### Built-in Contracts

Scrapy includes several default contracts [scrapy/contracts/default.py:17-240]():

*   **`@url`**: Specifies the sample URL for the request [scrapy/contracts/default.py:27-33](). This contract is mandatory for a callback to be checked [docs/topics/contracts.rst:23-24]().
*   **`@cb_kwargs`**: Sets the `cb_kwargs` for the sample request [scrapy/contracts/default.py:36-51]().
*   **`@meta`**: Sets the `meta` dictionary for the sample request [scrapy/contracts/default.py:55-69]().
*   **`@method`**: Sets the HTTP method for the sample request [scrapy/contracts/default.py:72-87]().
*   **`@body`**: Sets the request body [scrapy/contracts/default.py:90-105]().
*   **`@header`**: Sets a header for the sample request [scrapy/contracts/default.py:108-125]().
*   **`@cookie`**: Sets a cookie for the sample request [scrapy/contracts/default.py:128-147]().
*   **`@returns`**: Checks the number of items and requests returned by the callback [scrapy/contracts/default.py:150-220]().
*   **`@scrapes`**: Verifies that returned items contain specified fields [scrapy/contracts/default.py:223-240]().

### Custom Contracts

Users can define custom contracts by inheriting from `scrapy.contracts.Contract` [scrapy/contracts/__init__.py:68](). These custom contracts can be loaded via the `SPIDER_CONTRACTS` setting [docs/topics/contracts.rst:89-93]().

A custom contract can override three methods:
*   **`adjust_request_args(self, args)`**: Modifies the arguments used to create the sample `Request` [scrapy/contracts/__init__.py:161-163]().
*   **`pre_process(self, response)`**: Executed before the response is passed to the callback, allowing checks on the received response [docs/topics/contracts.rst:101-104]().
*   **`post_process(self, output)`**: Executed after the callback returns, allowing checks on the callback's output (items/requests) [docs/topics/contracts.rst:106-109]().

To indicate a failure, a contract should raise `scrapy.exceptions.ContractFail` [docs/topics/contracts.rst:112-113]().

**Diagram: Contract Execution Flow**

```mermaid
graph TD
    A["Spider Callback Docstring"] --> B{"Extract Contracts"};
    B --> C["ContractsManager.from_method()"];
    C --> D["Adjust Request Args (Contract.adjust_request_args)"];
    D --> E["Create Sample Request"];
    E --> F["Send Request (via Downloader)"];
    F --> G["Receive Response"];
    G --> H["Pre-process (Contract.pre_process)"];
    H -- Success --> I["Execute Callback"];
    H -- Fail --> J["ContractFail (Test Failure)"];
    I --> K["Collect Callback Output"];
    K --> L["Post-process (Contract.post_process)"];
    L -- Success --> M["Test Success"];
    L -- Fail --> J;
```

Sources: [scrapy/contracts/__init__.py:68](), [scrapy/contracts/__init__.py:161-163](), [scrapy/contracts/default.py:17-240](), [scrapy/commands/check.py:97-99](), [docs/topics/contracts.rst:20-31](), [docs/topics/contracts.rst:55](), [docs/topics/contracts.rst:89-93](), [docs/topics/contracts.rst:101-104](), [docs/topics/contracts.rst:106-109](), [docs/topics/contracts.rst:112-113]()

---

## Feed Spider Specializations

Scrapy provides specialized base classes for handling structured data feeds.

### `XMLFeedSpider`
Designed for XML feeds, it supports multiple iteration strategies via the `iterator` attribute (`iternodes`, `xml`, or `html`). It allows defining namespaces to simplify XPath selection [tests/test_spider.py:33-49]().
*   **`itertag`**: The XML tag to iterate over [tests/test_spider.py:45]().
*   **`namespaces`**: A sequence of `(prefix, uri)` tuples for handling XML namespaces [tests/test_spider.py:46-49]().
*   **`parse_node`**: The method called for each matching node [tests/test_spider.py:51-57]().

### `CSVFeedSpider`
Designed for CSV files, it iterates through rows and calls `parse_row` with a dictionary of field data [tests/test_spider.py:162-177]().
*   **`delimiter`**: Character used to separate fields [tests/test_spider.py:168]().
*   **`quotechar`**: Character used to quote fields [tests/test_spider.py:169]().

### `SitemapSpider`
Specialized for crawling websites using sitemaps. It follows `sitemap_urls` and applies `sitemap_rules` to decide which URLs to crawl and which callbacks to use [scrapy/spiders/sitemap.py:26-32]().
*   **`sitemap_urls`**: A list of URLs pointing to sitemaps or `robots.txt` [scrapy/spiders/sitemap.py:27]().
*   **`sitemap_rules`**: A list of tuples `(regex, callback)` to match URL patterns [scrapy/spiders/sitemap.py:28-30]().
*   **`sitemap_follow`**: Regex patterns to filter which sitemaps to follow [scrapy/spiders/sitemap.py:31]().

Sources: [scrapy/spiders/sitemap.py:26-32]()

---

## Summary Table: Advanced Data Flow Entities

| Entity | Code Entity / Class | Role |
|---|---|---|
| **Sitemap Spider** | `scrapy.spiders.SitemapSpider` | Automatically discovers URLs from `sitemaps` and `robots.txt` [scrapy/spiders/sitemap.py:26]() |
| **XML Feed Spider** | `scrapy.spiders.XMLFeedSpider` | Specialized for parsing XML feeds using `itertag` |
| **CSV Feed Spider** | `scrapy.spiders.CSVFeedSpider` | Specialized for parsing CSV feeds row-by-row |
| **Spider Logger** | `self.logger` | Python logger created with the Spider's `name` [scrapy/spiders/__init__.py:57-62]() |
| **Spider Middleware** | `SpiderMiddlewareManager` | Coordinates the processing of spider input and output |

Sources: [scrapy/spiders/__init__.py:57-62](), [scrapy/spiders/sitemap.py:26-32]()

---

# Page: Middleware System

# Middleware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/core/downloader/middleware.py](scrapy/core/downloader/middleware.py)
- [scrapy/core/spidermw.py](scrapy/core/spidermw.py)
- [tests/test_downloadermiddleware.py](tests/test_downloadermiddleware.py)
- [tests/test_spidermiddleware.py](tests/test_spidermiddleware.py)
- [tests/test_spidermiddleware_output_chain.py](tests/test_spidermiddleware_output_chain.py)

</details>



The middleware system provides extensible hooks into Scrapy's request-response pipeline, allowing custom functionality to intercept, modify, or filter requests and responses. This document covers the high-level architecture of **Downloader Middleware** (which processes requests before download and responses after download) and **Spider Middleware** (which processes responses before spider callbacks and spider outputs).

## Overview

Scrapy's middleware architecture consists of two distinct middleware chains that operate at different points in the request-response lifecycle:

- **Downloader Middleware**: Intercepts requests between the `ExecutionEngine` and `Downloader`, and responses/exceptions traveling back [scrapy/core/downloader/middleware.py:73-88]().
- **Spider Middleware**: Intercepts responses before they reach spider callbacks and processes items/requests generated by spiders [scrapy/core/spidermw.py:75-98]().
- **Item Pipeline**: While similar in structure to middlewares, these specifically process scraped items after they leave the spider [scrapy/pipelines/__init__.py:48-55]().

Both middleware types follow a priority-based chain pattern where components can modify, filter, or short-circuit the processing flow. Scrapy uses a `MiddlewareManager` base class to handle the loading and ordering of these components [scrapy/middleware.py:35-117]().

**Key Components:**
- `DownloaderMiddlewareManager`: Manages the downloader middleware stack by loading classes defined in `DOWNLOADER_MIDDLEWARES` [scrapy/core/downloader/middleware.py:34-41]().
- `SpiderMiddlewareManager`: Manages the spider middleware stack by loading classes defined in `SPIDER_MIDDLEWARES` [scrapy/core/spidermw.py:48-55]().
- `MiddlewareManager`: Base class providing common logic for loading, building via `build_from_crawler`, and sorting middlewares [scrapy/middleware.py:35-117]().

Sources: [scrapy/core/downloader/middleware.py:34-41](), [scrapy/core/spidermw.py:48-55](), [scrapy/middleware.py:35-153]()

## Middleware Architecture

The following diagram shows how both middleware types fit into Scrapy's request-response cycle, bridging the natural language flow to code entities:

### Request-Response Middleware Flow
```mermaid
graph TB
    Engine["ExecutionEngine [scrapy/core/engine.py]"]
    Spider["Spider [scrapy/spiders/__init__.py]"]
    Downloader["Downloader [scrapy/core/downloader/__init__.py]"]
    
    subgraph "Downloader Middleware Chain"
        DMM["DownloaderMiddlewareManager [scrapy/core/downloader/middleware.py]"]
        DM_req["process_request()"]
        DM_resp["process_response()"]
        DM_exc["process_exception()"]
    end
    
    subgraph "Spider Middleware Chain"
        SMM["SpiderMiddlewareManager [scrapy/core/spidermw.py]"]
        SM_in["process_spider_input()"]
        SM_out["_process_spider_output()"]
        SM_exc["_process_spider_exception()"]
        SM_start["process_start()"]
    end
    
    Engine -->|"Request"| DM_req
    DM_req -->|"Request (modified)"| Downloader
    Downloader -->|"Response"| DM_resp
    DM_resp -->|"Response (modified)"| Engine
    Downloader -.->|"Exception"| DM_exc
    DM_exc -.->|"Response or Request"| Engine
    
    Engine -->|"Response"| SM_in
    SM_in -->|"Response"| Spider
    Spider -->|"Items/Requests"| SM_out
    SM_out -->|"Filtered Items/Requests"| Engine
    Spider -.->|"Exception"| SM_exc
    
    SM_start -->|"Process start() output"| Engine
```

Sources: [scrapy/core/downloader/middleware.py:73-88](), [scrapy/core/spidermw.py:75-98](), [scrapy/middleware.py:53-56]()

## Downloader Middleware

Downloader middlewares are low-level hooks into Scrapy’s request/response processing at the HTTP level. They are organized in a list where the order is defined by the `DOWNLOADER_MIDDLEWARES` setting [scrapy/core/downloader/middleware.py:38-41]().

### Hook Methods
Each downloader middleware component can implement:
- `process_request(request, spider)`: Called for each request. Can return `None`, a `Response` (to short-circuit), or a `Request` (to reschedule) [scrapy/core/downloader/middleware.py:101-114]().
- `process_response(request, response, spider)`: Called for each response. Must return a `Response` or a `Request` [scrapy/core/downloader/middleware.py:116-138]().
- `process_exception(request, exception, spider)`: Called when a download handler or `process_request` raises an exception [scrapy/core/downloader/middleware.py:140-156]().

For details on implementing these hooks and managing the request lifecycle, see [Downloader Middlewares](#9.2).

Sources: [scrapy/core/downloader/middleware.py:43-52](), [scrapy/core/downloader/middleware.py:96-156]()

## Spider Middleware

Spider middlewares are hooks into Scrapy’s spider processing mechanism. They process the responses sent to spiders and the requests/items generated from them [scrapy/core/spidermw.py:1-5]().

### Hook Methods
Each spider middleware component can implement:
- `process_spider_input(response, spider)`: Called for each response before it enters the spider [scrapy/core/spidermw.py:75-98]().
- `process_spider_output(response, result, spider)`: Processes the results (items/requests) returned from the spider [scrapy/core/spidermw.py:160-175]().
- `process_spider_exception(response, exception, spider)`: Called when a spider callback or `process_spider_output` raises an exception [scrapy/core/spidermw.py:119-158]().
- `process_start(start_requests, spider)`: Processes the initial requests generated by the spider's start mechanism [scrapy/core/spidermw.py:63-64]().

For details on processing spider inputs and outputs, see [Spider Middlewares](#9.1).

Sources: [scrapy/core/spidermw.py:58-75](), [scrapy/core/spidermw.py:119-175]()

## Built-in Middlewares

Scrapy provides several built-in middlewares enabled by default to handle essential tasks like cookie management, redirection, and retries. These are defined in the `SPIDER_MIDDLEWARES_BASE` and `DOWNLOADER_MIDDLEWARES_BASE` settings.

**Common Built-in Middlewares:**
- `CookiesMiddleware`: Handles HTTP cookies.
- `RedirectMiddleware`: Handles HTTP redirections.
- `RetryMiddleware`: Retries failed requests.
- `HttpCacheMiddleware`: Provides low-level cache for HTTP requests.

For a full reference, see [Built-in Middlewares](#9.3).

Sources: [scrapy/core/downloader/middleware.py:38-41](), [scrapy/core/spidermw.py:53-56]()

## Configuration and Priority System

Middlewares are configured using dictionaries where the key is the class path and the value is the priority (order). The `MiddlewareManager` uses `build_component_list` to resolve these into an ordered execution chain [scrapy/middleware.py:88-114]().

### Priority Logic
The priority number determines the execution order:
- **Increasing order** (Lower numbers first): Used for methods like `process_request` and `process_spider_input`. These are executed starting from the component closer to the engine [scrapy/core/spidermw.py:58-60]().
- **Decreasing order** (Higher numbers first): Used for methods like `process_response` and `process_spider_output`. These are added using `appendleft()` to the method deque to ensure the reverse order (closer to spider/downloader first) is followed [scrapy/core/downloader/middleware.py:47-49](), [scrapy/core/spidermw.py:65-68]().

### Middleware Initialization
```mermaid
graph LR
    subgraph "Settings"
        DMW["DOWNLOADER_MIDDLEWARES"]
        SMW["SPIDER_MIDDLEWARES"]
    end
    
    subgraph "MiddlewareManager [scrapy/middleware.py]"
        Load["_get_mwlist_from_settings() [84]"]
        Build["build_from_crawler() [88]"]
        Init["__init__(*middlewares) [41]"]
    end
    
    DMW --> Load
    SMW --> Load
    Load --> Build
    Build --> Init
    Init -->|"self.methods"| Active["deque[Callable] [53]"]
```

Sources: [scrapy/middleware.py:35-56](), [scrapy/middleware.py:88-114](), [scrapy/core/downloader/middleware.py:37-52](), [scrapy/core/spidermw.py:51-55]()

---

# Page: Spider Middlewares

# Spider Middlewares

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/core/downloader/middleware.py](scrapy/core/downloader/middleware.py)
- [scrapy/core/spidermw.py](scrapy/core/spidermw.py)
- [scrapy/spidermiddlewares/base.py](scrapy/spidermiddlewares/base.py)
- [scrapy/spidermiddlewares/depth.py](scrapy/spidermiddlewares/depth.py)
- [scrapy/spidermiddlewares/httperror.py](scrapy/spidermiddlewares/httperror.py)
- [scrapy/spidermiddlewares/referer.py](scrapy/spidermiddlewares/referer.py)
- [scrapy/spidermiddlewares/urllength.py](scrapy/spidermiddlewares/urllength.py)
- [scrapy/utils/url.py](scrapy/utils/url.py)
- [tests/spiders.py](tests/spiders.py)
- [tests/test_closespider.py](tests/test_closespider.py)
- [tests/test_crawl.py](tests/test_crawl.py)
- [tests/test_downloadermiddleware.py](tests/test_downloadermiddleware.py)
- [tests/test_spidermiddleware.py](tests/test_spidermiddleware.py)
- [tests/test_spidermiddleware_base.py](tests/test_spidermiddleware_base.py)
- [tests/test_spidermiddleware_depth.py](tests/test_spidermiddleware_depth.py)
- [tests/test_spidermiddleware_httperror.py](tests/test_spidermiddleware_httperror.py)
- [tests/test_spidermiddleware_output_chain.py](tests/test_spidermiddleware_output_chain.py)
- [tests/test_spidermiddleware_referer.py](tests/test_spidermiddleware_referer.py)
- [tests/test_spidermiddleware_urllength.py](tests/test_spidermiddleware_urllength.py)
- [tests/test_utils_url.py](tests/test_utils_url.py)

</details>



This page documents Scrapy's spider middleware system: the `SpiderMiddlewareManager`, the `SpiderMiddleware` interface, built-in spider middlewares (`depth`, `urllength`, `httperror`, `referer`, `metacopy`), configuration, and how to write custom ones. For downloader middlewares (which operate between the engine and the downloader), see [9.2 Downloader Middlewares](). For the full list of built-in middlewares of both types, see [9.3 Built-in Middlewares]().

---

## Overview

Spider middlewares sit between the **engine/scraper** and the **spider**. They intercept:

- Responses being delivered *into* the spider for processing [scrapy/core/spidermw.py:75-99]().
- Items and requests yielded *out of* the spider callback [scrapy/core/spidermw.py:160-175]().
- Exceptions raised inside spider callbacks or previous middlewares [scrapy/core/spidermw.py:119-158]().
- The async stream of initial items and requests from `Spider.start()` [scrapy/core/spidermw.py:63-64]().

The spider middleware layer is implemented in `scrapy/core/spidermw.py` [scrapy/core/spidermw.py:1-5]() and managed by `SpiderMiddlewareManager`, which is a specialized `MiddlewareManager` [scrapy/middleware.py:35-36]().

**Data flow diagram: spider middleware pipeline**

```mermaid
sequenceDiagram
    participant "ExecutionEngine" as Engine
    participant "Scraper" as Scraper
    participant "SpiderMiddlewareManager" as SMM
    participant "MW_N (lowest order)" as MW1
    participant "MW_M (highest order)" as MWN
    participant "Spider callback" as Spider

    Engine->>Scraper: "enqueue_scrape(response, request, spider)"
    Scraper->>SMM: "scrape_response_async(call_spider, response, request)"
    SMM->>MW1: "process_spider_input(response)"
    MW1->>MWN: "process_spider_input(response)"
    MWN->>Spider: "callback(response)"
    Spider-->>MWN: "output (items/requests)"
    MWN-->>MW1: "process_spider_output(response, result)"
    MW1-->>SMM: "final output iterable"
    SMM-->>Scraper: "final output iterable"
```

Sources: [scrapy/core/spidermw.py:48-56](), [scrapy/core/spidermw.py:75-99]()

---

## SpiderMiddlewareManager

`SpiderMiddlewareManager` in [scrapy/core/spidermw.py:49-56]() manages the lifecycle and execution of enabled spider middlewares. It is instantiated via `from_crawler` [scrapy/middleware.py:88-114](), which loads middlewares based on the `SPIDER_MIDDLEWARES` setting merged with `SPIDER_MIDDLEWARES_BASE` [scrapy/core/spidermw.py:53-56]().

### Key Methods

| Method | Called by | Purpose |
|--------|-----------|---------|
| `_add_middleware()` | `MiddlewareManager` | Registers specific hooks (`process_spider_input`, `process_start`, etc.) and determines if they require the spider argument [scrapy/core/spidermw.py:58-75](). |
| `_process_spider_input()` | `scrape_response_async` | Chains the response through `process_spider_input` methods in increasing order. Returns the result of `scrape_func` [scrapy/core/spidermw.py:76-99](). |
| `_evaluate_iterable()` | `_process_spider_output` | Iterates over the results from the spider callback or previous middleware. If an exception occurs, it triggers `_process_spider_exception` [scrapy/core/spidermw.py:101-118](). |
| `_process_spider_output()` | `_process_callback_output` | Chains the results through `process_spider_output` methods in decreasing order (using `appendleft`) [scrapy/core/spidermw.py:66-69](). |

Sources: [scrapy/core/spidermw.py:49-175](), [scrapy/middleware.py:35-154]()

### Class Hierarchy

**Spider Middleware Code Entity Mapping**

```mermaid
classDiagram
    class "MiddlewareManager" {
        +from_crawler(crawler)
        +_add_middleware(mw)
        +_process_chain(methodname, obj, ...)
    }
    class "SpiderMiddlewareManager" {
        +component_name: "spider middleware"
        +_get_mwlist_from_settings(settings)
        +scrape_response_async(scrape_func, response, request)
        -_process_spider_input(...)
        -_process_spider_output(...)
        -_process_spider_exception(...)
    }

    MiddlewareManager <|-- SpiderMiddlewareManager
```

Sources: [scrapy/core/spidermw.py:49-56](), [scrapy/middleware.py:35-36]()

---

## Spider Middleware Interface

Each spider middleware is a component class implementing one or more of the following methods.

### `process_start(start)`

```python
async def process_start(self, start: AsyncIterator[Any]) -> AsyncIterator[Any]
```

An **async generator** method wrapping the output of `Spider.start()`. It allows middlewares to modify the initial stream of requests/items. It is added to the `SpiderMiddlewareManager`'s method list in reverse order (highest priority first) using `appendleft` [scrapy/core/spidermw.py:63-65]().

### `process_spider_input(response)`

```python
def process_spider_input(self, response: Response) -> None
```

Called for each response entering the spider. It must return `None` or raise an exception [scrapy/core/spidermw.py:89-94](). If it returns `None`, processing continues. If it raises an exception, the `scrape_func` is called with a `Failure` object [scrapy/core/spidermw.py:97-98]().

### `process_spider_output(response, result)`

```python
async def process_spider_output(self, response: Response, result: AsyncIterator) -> AsyncIterator
```

An **async generator** called with the results (requests/items) returned from the spider. `SpiderMiddlewareManager` wraps results in `MutableAsyncChain` to handle the stream [scrapy/core/spidermw.py:160-175]().

### `process_spider_exception(response, exception)`

```python
def process_spider_exception(self, response: Response, exception: Exception) -> Iterable | None
```

Called when a spider callback or a previous middleware's `process_spider_output` raises an exception [scrapy/core/spidermw.py:119-124]().
- Returning `None` propagates the exception to the next middleware in the chain [scrapy/core/spidermw.py:146-147]().
- Returning an iterable (or async iterator) stops exception handling and hands control to the `process_spider_output` chain [scrapy/core/spidermw.py:140-145]().

Sources: [scrapy/core/spidermw.py:58-75](), [scrapy/core/spidermw.py:76-99](), [scrapy/core/spidermw.py:101-118](), [scrapy/core/spidermw.py:119-158](), [scrapy/core/spidermw.py:160-175]()

---

## Method Call Order

Middleware methods are executed in a specific sequence based on their priority in settings.

1. **Input Phase**: `process_spider_input` is called in **increasing** middleware order (closer to engine first) [scrapy/core/spidermw.py:58-61]().
2. **Output Phase**: `process_spider_output`, `process_spider_exception`, and `process_start` are called in **decreasing** order (closer to spider first) [scrapy/core/spidermw.py:63-75]().

**Middleware Execution Flow**

```mermaid
flowchart LR
    subgraph "process_spider_input (ascending)"
        A["MW order=100"] --> B["MW order=200"] --> C["MW order=300"]
    end
    subgraph "Spider callback"
        C --> D["Spider.parse()"]
    end
    subgraph "process_spider_output (descending)"
        D --> E["MW order=300"] --> F["MW order=200"] --> G["MW order=100"]
    end
    G --> H["Scraper / Pipelines"]
```

Sources: [scrapy/core/spidermw.py:58-75](), [scrapy/core/spidermw.py:76-99](), [scrapy/core/spidermw.py:160-175]()

---

## Async and Coroutine Support

Scrapy supports the `async def` syntax for spider middleware hooks. `SpiderMiddlewareManager` utilizes `MutableAsyncChain` [scrapy/core/spidermw.py:31]() to manage the flow of results, allowing it to recover from exceptions by extending the chain with new iterables [scrapy/core/spidermw.py:114-117](). Integration with Twisted's asynchronous model is managed via `deferred_from_coro` and `maybe_deferred_to_future` [scrapy/core/spidermw.py:26-30]().

Tests in `tests/test_spidermiddleware.py` verify that `scrape_response_async` correctly handles `AsyncIterator` results and `_InvalidOutput` exceptions [tests/test_spidermiddleware.py:47-49](), [tests/test_spidermiddleware.py:62-63](). The system supports mixed sync and async middleware chains, ensuring all outputs are converted to async generators where necessary [scrapy/core/spidermw.py:143-144]().

Sources: [scrapy/core/spidermw.py:26-31](), [scrapy/core/spidermw.py:101-118](), [scrapy/core/spidermw.py:140-145](), [tests/test_spidermiddleware.py:160-179]()

---

## Built-in Spider Middlewares

Scrapy provides several built-in spider middlewares that can be enabled or disabled via settings.

### `DepthMiddleware`

The `DepthMiddleware` [scrapy/spidermiddlewares/depth.py:30-50]() tracks the depth of each request via `request.meta["depth"]`.

- **Input Tracking**: It initializes the depth for a response in `_init_depth` [scrapy/spidermiddlewares/depth.py:100-106](), which is called from `process_spider_output` [scrapy/spidermiddlewares/depth.py:84-86]().
- **Output Processing**: It uses `get_processed_request` to increment the depth for new requests yielded by the spider [scrapy/spidermiddlewares/depth.py:107-133]().
- **Limit Enforcement**: If a request exceeds `DEPTH_LIMIT`, it returns `None` to drop the request [scrapy/spidermiddlewares/depth.py:120-129]().
- **Configuration**: Controlled by `DEPTH_LIMIT`, `DEPTH_STATS_VERBOSE`, and `DEPTH_PRIORITY` settings [scrapy/spidermiddlewares/depth.py:70-73]().

Sources: [scrapy/spidermiddlewares/depth.py:30-133]()

### `HttpErrorMiddleware`

The `HttpErrorMiddleware` [scrapy/spidermiddlewares/httperror.py:9-10]() allows handling HTTP error responses (e.g., 404, 500) by raising an `HttpError` exception.

- **Error Detection**: In `process_spider_input`, if a response's status code is not allowed (based on `HTTPERROR_ALLOWED_CODES`, `handle_httpstatus_list` in request meta, or `handle_httpstatus_all`), it raises an `HttpError` [scrapy/spidermiddlewares/httperror.py:36-40]().
- **Exception Handling**: `process_spider_exception` catches `HttpError` and returns an empty iterable `()` to prevent further processing of the response by the spider callback, effectively dropping the response [scrapy/spidermiddlewares/httperror.py:42-45]().
- **Configuration**: `HTTPERROR_ALLOWED_CODES`, `HTTPERROR_ALLOW_ALL` settings, and `handle_httpstatus_list`/`handle_httpstatus_all` in `Request.meta` [scrapy/spidermiddlewares/httperror.py:24-26]().

Sources: [scrapy/spidermiddlewares/httperror.py:9-10](), [scrapy/spidermiddlewares/httperror.py:36-45](), [scrapy/spidermiddlewares/httperror.py:24-26]()

### `RefererMiddleware`

The `RefererMiddleware` [scrapy/spidermiddlewares/referer.py:1-4]() populates the `Referer` header for new requests based on the response that originated them.

- **Referer Policy**: It implements various referrer policies (e.g., `no-referrer`, `no-referrer-when-downgrade`, `same-origin`, `origin`, `strict-origin`, `origin-when-cross-origin`, `strict-origin-when-cross-origin`, `unsafe-url`, `scrapy-default`) [scrapy/spidermiddlewares/referer.py:39-47]().
- **URL Stripping**: It uses `strip_url` from `scrapy.utils.url` to clean up URLs before setting them as referers, removing credentials, default ports, and fragments [scrapy/spidermiddlewares/referer.py:86-92]().
- **Configuration**: `REFERER_ENABLED`, `REFERRER_POLICY` settings, and `dont_set_referer` in `Request.meta` [scrapy/spidermiddlewares/referer.py:1-4]().

Sources: [scrapy/spidermiddlewares/referer.py:1-47](), [scrapy/spidermiddlewares/referer.py:86-92](), [scrapy/utils/url.py:121-167]()

### `UrlLengthMiddleware`

The `UrlLengthMiddleware` [scrapy/spidermiddlewares/urllength.py:1-4]() filters out requests whose URLs exceed a certain length.

- **Length Check**: In `process_spider_output`, for each request, it checks if `len(request.url)` exceeds `URLLENGTH_LIMIT` [scrapy/spidermiddlewares/urllength.py:27-36]().
- **Configuration**: `URLLENGTH_LIMIT` setting [scrapy/spidermiddlewares/urllength.py:20-21]().

Sources: [scrapy/spidermiddlewares/urllength.py:1-4](), [scrapy/spidermiddlewares/urllength.py:20-21](), [scrapy/spidermiddlewares/urllength.py:27-36]()

### `MetaCopyMiddleware`

The `MetaCopyMiddleware` copies certain keys from the response's `meta` to newly generated requests.

- **Meta Copying**: In `process_spider_output`, it copies designated keys from `response.meta` to newly yielded requests.
- **Configuration**: Controlled by specific settings/meta keys.

Sources: [scrapy/core/spidermw.py:49-56]()

---

## Configuration

Spider middlewares are enabled via the `SPIDER_MIDDLEWARES` setting. The final list is built by merging `SPIDER_MIDDLEWARES` with the defaults in `SPIDER_MIDDLEWARES_BASE` [scrapy/core/spidermw.py:53-56]().

```python
# Example settings.py
SPIDER_MIDDLEWARES = {
    "myproject.middlewares.CustomSpiderMiddleware": 543,
    "scrapy.spidermiddlewares.offsite.OffsiteMiddleware": None, # Disable built-in
}
```

Sources: [scrapy/core/spidermw.py:53-56](), [scrapy/middleware.py:88-114]()

---

# Page: Downloader Middlewares

# Downloader Middlewares

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/downloader-middleware.rst](docs/topics/downloader-middleware.rst)
- [docs/topics/extensions.rst](docs/topics/extensions.rst)
- [docs/topics/request-response.rst](docs/topics/request-response.rst)
- [docs/topics/settings.rst](docs/topics/settings.rst)
- [docs/topics/spider-middleware.rst](docs/topics/spider-middleware.rst)
- [docs/topics/spiders.rst](docs/topics/spiders.rst)
- [scrapy/core/downloader/middleware.py](scrapy/core/downloader/middleware.py)
- [scrapy/core/spidermw.py](scrapy/core/spidermw.py)
- [scrapy/settings/default_settings.py](scrapy/settings/default_settings.py)
- [tests/test_downloadermiddleware.py](tests/test_downloadermiddleware.py)
- [tests/test_spidermiddleware.py](tests/test_spidermiddleware.py)
- [tests/test_spidermiddleware_output_chain.py](tests/test_spidermiddleware_output_chain.py)

</details>



## Purpose and Scope

Downloader middlewares are framework hooks that intercept and process requests before they reach download handlers and responses after they return. It is a light, low-level system for globally altering Scrapy's requests and responses at the HTTP level [docs/topics/downloader-middleware.rst:7-9](). They sit between the `ExecutionEngine` and the `Downloader` component, forming a bidirectional processing chain managed by the `DownloaderMiddlewareManager` [scrapy/core/downloader/middleware.py:34-41]().

Sources: [docs/topics/downloader-middleware.rst:7-10](), [scrapy/core/downloader/middleware.py:34-41]()

## Architecture Overview

The `DownloaderMiddlewareManager` maintains separate method chains. As defined in `_add_middleware` [scrapy/core/downloader/middleware.py:43-52](), the order of execution depends on the middleware priority:
- **Requests**: Processed in increasing order (100, 200, 300...). The first middleware is closer to the engine; the last is closer to the downloader [docs/topics/downloader-middleware.rst:32-37]().
- **Responses**: Processed in decreasing order (300, 200, 100...). The middleware closer to the downloader processes the response first [docs/topics/downloader-middleware.rst:36-37]().
- **Exceptions**: Processed in decreasing order, allowing middlewares closer to the downloader to handle errors first [scrapy/core/downloader/middleware.py:51]().

Title: "Downloader Middleware Request/Response Flow"
```mermaid
graph TB
    subgraph "Core Components"
        Engine["\"ExecutionEngine\""]
        Downloader["\"Downloader\""]
    end

    subgraph "Management Layer"
        MWManager["\"DownloaderMiddlewareManager\""]
    end

    subgraph "Middleware Stack"
        MW1["\"Middleware1\""]
        MW2["\"Middleware2\""]
        MW3["\"Middleware3\""]
    end
    
    Engine -->|"\"download_async()\""| MWManager
    
    subgraph "Request Processing (Ascending Priority)"
        MWManager -->|"\"process_request()\""| MW1
        MW1 -->|"\"process_request()\""| MW2
        MW2 -->|"\"process_request()\""| MW3
    end
    
    MW3 -->|"\"download_func()\""| Downloader
    Downloader -->|"\"Response\""| MW3
    
    subgraph "Response Processing (Descending Priority)"
        MW3 -->|"\"process_response()\""| MW2
        MW2 -->|"\"process_response()\""| MW1
    end
    
    MW1 --> MWManager
    MWManager -->|"\"Response/Request\""| Engine
```

Sources: [scrapy/core/downloader/middleware.py:34-52](), [docs/topics/downloader-middleware.rst:29-37]()

## Configuration and Activation

Middlewares are activated via the `DOWNLOADER_MIDDLEWARES` setting, which is a dict mapping class paths to integer orders [docs/topics/downloader-middleware.rst:17-19]().

| Setting | Purpose | Precedence |
|---------|---------|------------|
| `DOWNLOADER_MIDDLEWARES_BASE` | Built-in middlewares (e.g., `RetryMiddleware`, `CookiesMiddleware`) | Lowest (Fallback) [scrapy/settings/default_settings.py:67]() |
| `DOWNLOADER_MIDDLEWARES` | User-defined project middlewares | Overrides BASE [docs/topics/downloader-middleware.rst:29-31]() |

To disable a built-in middleware, its value must be set to `None` in the project settings [docs/topics/downloader-middleware.rst:47-49]().

Title: "Configuration to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Settings Space"
        S1["\"DOWNLOADER_MIDDLEWARES\""]
        S2["\"DOWNLOADER_MIDDLEWARES_BASE\""]
    end
    
    subgraph "Code Entity Space"
        MWM["\"DownloaderMiddlewareManager\""]
        BCL["\"build_component_list\""]
        MC["\"MiddlewareManager.from_crawler\""]
    end
    
    S1 & S2 --> BCL
    BCL --> MC
    MC --> MWM
```

Sources: [docs/topics/downloader-middleware.rst:17-55](), [scrapy/settings/default_settings.py:66-67](), [scrapy/middleware.py:89-114]()

## Middleware Method Interface

Middlewares can define one or more of the following methods, which may be defined as coroutines (`async def`) [docs/topics/downloader-middleware.rst:72-73]().

### `process_request(request, spider)`
This method is called for each request that passes through the downloader middleware. It can return `None`, a `Response` object, a `Request` object, or raise an `IgnoreRequest` exception.
- **`None`**: Scrapy continues processing the request, passing it to the next middleware's `process_request` method, or to the downloader if it's the last middleware [docs/topics/downloader-middleware.rst:84]().
- **`Response`**: The chain of `process_request` methods is stopped, and the returned `Response` object is passed to the `process_response` chain of middlewares. The downloader will not be called [docs/topics/downloader-middleware.rst:88-91]().
- **`Request`**: The chain of `process_request` methods is stopped, and the returned `Request` object is rescheduled for downloading. The downloader will not be called [docs/topics/downloader-middleware.rst:93-96]().
- **`IgnoreRequest`**: The `process_exception` method of the middlewares is called. If none of them handle the exception, the request's errback is called [docs/topics/downloader-middleware.rst:98-99]().

The `process_request` method is implemented in `DownloaderMiddlewareManager._process_request` [scrapy/core/downloader/middleware.py:101-114](). It iterates through the registered `process_request` methods. If a method returns a `Response` or `Request`, the processing stops and that object is returned. If `None` is returned, the next middleware in the chain is called. If an invalid type is returned, an `_InvalidOutput` exception is raised [scrapy/core/downloader/middleware.py:107-111]().

Sources: [docs/topics/downloader-middleware.rst:75-106](), [scrapy/core/downloader/middleware.py:101-114]()

### `process_response(request, response, spider)`
This method is called for each response that passes through the downloader middleware. It can return a `Response` object, a `Request` object, or raise an `IgnoreRequest` exception.
- **`Response`**: The returned `Response` object is passed to the next `process_response` method in the chain [docs/topics/downloader-middleware.rst:113-115]().
- **`Request`**: The chain of `process_response` methods is stopped, and the returned `Request` object is rescheduled to be downloaded in the future [docs/topics/downloader-middleware.rst:117-119]().
- **`IgnoreRequest`**: The request's `errback` is called. The `process_exception` methods are not called [docs/topics/downloader-middleware.rst:121-123]().

The `process_response` method is implemented in `DownloaderMiddlewareManager._process_response` [scrapy/core/downloader/middleware.py:116-138](). It iterates through the registered `process_response` methods in reverse order. If a method returns a `Request`, the processing stops and that request is returned. If an invalid type is returned, an `_InvalidOutput` exception is raised [scrapy/core/downloader/middleware.py:131-135]().

Sources: [docs/topics/downloader-middleware.rst:107-130](), [scrapy/core/downloader/middleware.py:116-138]()

### `process_exception(request, exception, spider)`
This method is called when the downloader or any `process_request` method raises an exception. It can return `None`, a `Response` object, or a `Request` object.
- **`None`**: Scrapy continues processing this exception, executing any other `process_exception` methods of installed middleware, until no middleware is left and the default exception handling kicks in [docs/topics/downloader-middleware.rst:141-143]().
- **`Response`**: The chain of `process_exception` methods is stopped, and the returned `Response` object is passed to the `process_response` chain [docs/topics/downloader-middleware.rst:145-148]().
- **`Request`**: The chain of `process_exception` methods is stopped, and the returned `Request` object is rescheduled for downloading [docs/topics/downloader-middleware.rst:149-152]().

The `process_exception` method is implemented in `DownloaderMiddlewareManager._process_exception` [scrapy/core/downloader/middleware.py:140-156](). It iterates through the registered `process_exception` methods in reverse order. If a method returns a `Response` or `Request`, the processing stops and that object is returned. If `None` is returned, the next middleware in the chain is called. If an invalid type is returned, an `_InvalidOutput` exception is raised [scrapy/core/downloader/middleware.py:149-153](). If no middleware handles the exception, it is re-raised [scrapy/core/downloader/middleware.py:156]().

Sources: [docs/topics/downloader-middleware.rst:131-156](), [scrapy/core/downloader/middleware.py:140-156]()

## Internal Data Flow and Exceptions

The `download_async` method in `DownloaderMiddlewareManager` coordinates the interaction between the request chain, the downloader handler, and the response/exception chains [scrapy/core/downloader/middleware.py:73-88]().

Title: "Downloader Middleware Internal Async Flow"
```mermaid
sequenceDiagram
    participant M as DownloaderMiddlewareManager
    participant PR as _process_request (Chain)
    participant DL as download_func (Downloader)
    participant PE as _process_exception (Chain)
    participant PS as _process_response (Chain)

    M->>PR: await _process_request(request)
    alt Request Successful
        PR->>DL: await download_func(request)
        DL-->>PR: Response
        PR-->>M: Response
    else Request/Middleware Exception
        PR-->>M: raise Exception
        M->>PE: await _process_exception(ex, request)
        PE-->>M: Response or Request
    end
    M->>PS: await _process_response(result, request)
    PS-->>M: final Response/Request
```

### Decompression Handling
The `HttpCompressionMiddleware` [scrapy/downloadermiddlewares/httpcompression.py:35]() is a core example of `process_response` usage. It checks the `Content-Encoding` header and uses utilities like `gunzip` [scrapy/utils/gz.py:14]() to decode the body. It also enforces `DOWNLOAD_MAXSIZE` to prevent "zip bombs" during decompression [scrapy/downloadermiddlewares/httpcompression.py:92-106](). A common scenario is when a 3xx redirect response has a `Content-Encoding: gzip` header but a non-gzipped body. The `HttpCompressionMiddleware` should not raise an error in this case, as the `RedirectMiddleware` will handle the redirect. However, for a 200 OK response with an invalid gzipped body, it should fail [tests/test_downloadermiddleware.py:85-135]().

### Retry Logic
The `RetryMiddleware` [scrapy/downloadermiddlewares/retry.py:141]() uses `process_response` to check for status codes in `RETRY_HTTP_CODES` [scrapy/downloadermiddlewares/retry.py:168](). If a retry is warranted, it returns a new `Request` with adjusted priority [scrapy/downloadermiddlewares/retry.py:114](), which triggers the rescheduling logic in the manager.

### `cb_kwargs` Modification
Downloader middlewares can modify the `cb_kwargs` dictionary of a `Request` object. This allows middlewares to inject or alter arguments passed to the spider's callback function. For example, `InjectArgumentsDownloaderMiddleware` [tests/test_request_cb_kwargs.py:18-29]() demonstrates how `process_request` and `process_response` can add entries to `request.cb_kwargs`, which are then accessible in the spider's callback [tests/test_request_cb_kwargs.py:144-149]().

Sources: [scrapy/core/downloader/middleware.py:73-88](), [scrapy/downloadermiddlewares/httpcompression.py:85-133](), [scrapy/downloadermiddlewares/retry.py:160-184](), [scrapy/utils/gz.py:14-16](), [tests/test_downloadermiddleware.py:85-135](), [tests/test_request_cb_kwargs.py:144-149]()

---

# Page: Built-in Middlewares

# Built-in Middlewares

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/downloadermiddlewares/cookies.py](scrapy/downloadermiddlewares/cookies.py)
- [scrapy/downloadermiddlewares/defaultheaders.py](scrapy/downloadermiddlewares/defaultheaders.py)
- [scrapy/downloadermiddlewares/downloadtimeout.py](scrapy/downloadermiddlewares/downloadtimeout.py)
- [scrapy/downloadermiddlewares/httpauth.py](scrapy/downloadermiddlewares/httpauth.py)
- [scrapy/downloadermiddlewares/httpcache.py](scrapy/downloadermiddlewares/httpcache.py)
- [scrapy/downloadermiddlewares/httpcompression.py](scrapy/downloadermiddlewares/httpcompression.py)
- [scrapy/downloadermiddlewares/httpproxy.py](scrapy/downloadermiddlewares/httpproxy.py)
- [scrapy/downloadermiddlewares/offsite.py](scrapy/downloadermiddlewares/offsite.py)
- [scrapy/downloadermiddlewares/redirect.py](scrapy/downloadermiddlewares/redirect.py)
- [scrapy/downloadermiddlewares/retry.py](scrapy/downloadermiddlewares/retry.py)
- [scrapy/downloadermiddlewares/robotstxt.py](scrapy/downloadermiddlewares/robotstxt.py)
- [scrapy/downloadermiddlewares/stats.py](scrapy/downloadermiddlewares/stats.py)
- [scrapy/downloadermiddlewares/useragent.py](scrapy/downloadermiddlewares/useragent.py)
- [scrapy/extensions/httpcache.py](scrapy/extensions/httpcache.py)
- [scrapy/http/cookies.py](scrapy/http/cookies.py)
- [scrapy/robotstxt.py](scrapy/robotstxt.py)
- [scrapy/spidermiddlewares/metacopy.py](scrapy/spidermiddlewares/metacopy.py)
- [scrapy/utils/_compression.py](scrapy/utils/_compression.py)
- [scrapy/utils/gz.py](scrapy/utils/gz.py)
- [tests/test_downloadermiddleware_cookies.py](tests/test_downloadermiddleware_cookies.py)
- [tests/test_downloadermiddleware_defaultheaders.py](tests/test_downloadermiddleware_defaultheaders.py)
- [tests/test_downloadermiddleware_downloadtimeout.py](tests/test_downloadermiddleware_downloadtimeout.py)
- [tests/test_downloadermiddleware_httpauth.py](tests/test_downloadermiddleware_httpauth.py)
- [tests/test_downloadermiddleware_httpcache.py](tests/test_downloadermiddleware_httpcache.py)
- [tests/test_downloadermiddleware_httpcompression.py](tests/test_downloadermiddleware_httpcompression.py)
- [tests/test_downloadermiddleware_httpproxy.py](tests/test_downloadermiddleware_httpproxy.py)
- [tests/test_downloadermiddleware_offsite.py](tests/test_downloadermiddleware_offsite.py)
- [tests/test_downloadermiddleware_redirect.py](tests/test_downloadermiddleware_redirect.py)
- [tests/test_downloadermiddleware_redirect_metarefresh.py](tests/test_downloadermiddleware_redirect_metarefresh.py)
- [tests/test_downloadermiddleware_retry.py](tests/test_downloadermiddleware_retry.py)
- [tests/test_downloadermiddleware_robotstxt.py](tests/test_downloadermiddleware_robotstxt.py)
- [tests/test_downloadermiddleware_useragent.py](tests/test_downloadermiddleware_useragent.py)
- [tests/test_engine_download.py](tests/test_engine_download.py)
- [tests/test_http_cookies.py](tests/test_http_cookies.py)
- [tests/test_robotstxt_interface.py](tests/test_robotstxt_interface.py)

</details>





This page provides a technical reference for the middleware components bundled with Scrapy. These middlewares implement essential features such as cookie management, response compression, request retries, and HTTP caching.

For information about the middleware architecture and interfaces, see **Spider Middlewares** [scrapy/downloadermiddlewares/retry.py:1-8]() and **Downloader Middlewares** [scrapy/downloadermiddlewares/retry.py:142-142](). Configuration of these components is managed via priority dictionaries in settings.

## Middleware Execution Flow

Scrapy utilizes two middleware stacks that wrap the core engine's communication with the Downloader and Spiders. The following diagram illustrates the flow of `Request` and `Response` objects through the built-in downloader middleware stack, highlighting the priority-based execution order.

### Downloader Middleware Stack Order
```mermaid
graph TB
    Engine["ExecutionEngine"]
    Spider["Spider"]
    Downloader["Downloader"]
    
    subgraph "Downloader_Middlewares"
        DM1["RobotsTxtMiddleware<br/>scrapy/downloadermiddlewares/robotstxt.py"]
        DM2["HttpAuthMiddleware<br/>scrapy/downloadermiddlewares/httpauth.py"]
        DM3["DownloadTimeoutMiddleware<br/>scrapy/downloadermiddlewares/downloadtimeout.py"]
        DM4["DefaultHeadersMiddleware<br/>scrapy/downloadermiddlewares/defaultheaders.py"]
        DM5["UserAgentMiddleware<br/>scrapy/downloadermiddlewares/useragent.py"]
        DM6["RetryMiddleware<br/>scrapy/downloadermiddlewares/retry.py"]
        DM7["HttpCompressionMiddleware<br/>scrapy/downloadermiddlewares/httpcompression.py"]
        DM8["RedirectMiddleware<br/>scrapy/downloadermiddlewares/redirect.py"]
        DM9["CookiesMiddleware<br/>scrapy/downloadermiddlewares/cookies.py"]
        DM10["HttpProxyMiddleware<br/>scrapy/downloadermiddlewares/httpproxy.py"]
        DM11["DownloaderStats<br/>scrapy/downloadermiddlewares/stats.py"]
        DM12["HttpCacheMiddleware<br/>scrapy/downloadermiddlewares/httpcache.py"]
    end
    
    Spider -->|"yield Request"| Engine
    Engine -->|"process_request"| DM1
    DM1 --> DM2
    DM2 --> DM3
    DM3 --> DM4
    DM4 --> DM5
    DM5 --> DM6
    DM6 --> DM7
    DM7 --> DM8
    DM8 --> DM9
    DM9 --> DM10
    DM10 --> DM11
    DM11 --> DM12
    DM12 --> Downloader
    
    Downloader -->|"process_response"| DM12
    DM12 --> DM11
    DM11 --> DM10
    DM10 --> DM9
    DM9 --> DM8
    DM8 --> DM7
    DM7 --> DM6
    DM6 --> DM5
    DM5 --> DM4
    DM4 --> DM3
    DM3 --> DM2
    DM2 --> DM1
    DM1 --> Engine
```
Sources: [scrapy/downloadermiddlewares/retry.py:145-155](), [scrapy/downloadermiddlewares/redirect.py:38-40]()

---

## Downloader Middlewares

### RobotsTxtMiddleware
**Location**: `scrapy.downloadermiddlewares.robotstxt.RobotsTxtMiddleware` [scrapy/downloadermiddlewares/robotstxt.py:11-11]()

Ensures spiders respect `robots.txt` exclusion rules when `ROBOTSTXT_OBEY` is enabled [tests/test_downloadermiddleware_robotstxt.py:35-35]().

**Core Functionality**:
- **Async Fetching**: Uses `self.crawler.engine.download_async` to fetch `robots.txt` files [tests/test_downloadermiddleware_robotstxt.py:27-27]().
- **Request Filtering**: In `process_request`, it checks if the URL is allowed. If disallowed, it raises `IgnoreRequest` [scrapy/exceptions.py:12-12]().
- **Bypass**: Requests can bypass this check by setting `dont_obey_robotstxt: True` in `request.meta` [tests/test_downloadermiddleware_robotstxt.py:129-130]().
- **Signals**: Emits `signals.robots_parsed` when a robots.txt file is processed [tests/test_downloadermiddleware_robotstxt.py:87-87]().

Sources: [scrapy/downloadermiddlewares/robotstxt.py:11-11](), [scrapy/exceptions.py:12-12](), [scrapy/signals.py:12-12](), [tests/test_downloadermiddleware_robotstxt.py:27-27](), [tests/test_downloadermiddleware_robotstxt.py:35-35](), [tests/test_downloadermiddleware_robotstxt.py:87-87](), [tests/test_downloadermiddleware_robotstxt.py:129-130]()

### HttpAuthMiddleware
**Location**: `scrapy.downloadermiddlewares.httpauth.HttpAuthMiddleware` [scrapy/downloadermiddlewares/httpauth.py:15-15]()

Handles HTTP authentication (Basic and Digest).

**Core Functionality**:
- **Basic Auth**: If `request.meta['http_basic_auth']` is set, it adds the `Authorization` header with Basic authentication credentials [scrapy/downloadermiddlewares/httpauth.py:30-30]().
- **Digest Auth**: If `request.meta['http_digest_auth']` is set, it handles the challenge-response mechanism for Digest authentication [scrapy/downloadermiddlewares/httpauth.py:31-31]().
- **Credentials**: Credentials are provided as a tuple `(username, password)` in the request's meta.

Sources: [scrapy/downloadermiddlewares/httpauth.py:15-15](), [scrapy/downloadermiddlewares/httpauth.py:30-31](), [tests/test_downloadermiddleware_httpauth.py:10-10]()

### DownloadTimeoutMiddleware
**Location**: `scrapy.downloadermiddlewares.downloadtimeout.DownloadTimeoutMiddleware` [scrapy/downloadermiddlewares/downloadtimeout.py:15-15]()

Sets a download timeout for individual requests.

**Core Functionality**:
- **Per-Request Timeout**: Overrides the global `DOWNLOAD_TIMEOUT` setting with `request.meta['download_timeout']` if specified [scrapy/downloadermiddlewares/downloadtimeout.py:20-20]().
- **Default Timeout**: If no specific timeout is set in `request.meta`, it uses the `DOWNLOAD_TIMEOUT` setting [scrapy/downloadermiddlewares/downloadtimeout.py:20-20]().

Sources: [scrapy/downloadermiddlewares/downloadtimeout.py:15-15](), [scrapy/downloadermiddlewares/downloadtimeout.py:20-20](), [tests/test_downloadermiddleware_downloadtimeout.py:10-10]()

### DefaultHeadersMiddleware
**Location**: `scrapy.downloadermiddlewares.defaultheaders.DefaultHeadersMiddleware` [scrapy/downloadermiddlewares/defaultheaders.py:15-15]()

Injects default HTTP headers into requests.

**Core Functionality**:
- **Global Headers**: Adds headers defined in the `DEFAULT_REQUEST_HEADERS` setting to all outgoing requests [scrapy/downloadermiddlewares/defaultheaders.py:20-20]().
- **Override**: Headers explicitly set in a `Request` object will override default headers [scrapy/downloadermiddlewares/defaultheaders.py:20-20]().

Sources: [scrapy/downloadermiddlewares/defaultheaders.py:15-15](), [scrapy/downloadermiddlewares/defaultheaders.py:20-20](), [tests/test_downloadermiddleware_defaultheaders.py:10-10]()

### UserAgentMiddleware
**Location**: `scrapy.downloadermiddlewares.useragent.UserAgentMiddleware` [scrapy/downloadermiddlewares/useragent.py:15-15]()

Sets the `User-Agent` header for requests.

**Core Functionality**:
- **Global User-Agent**: Uses the `USER_AGENT` setting as the default `User-Agent` [scrapy/downloadermiddlewares/useragent.py:20-20]().
- **Per-Request User-Agent**: The `useragent` key in `request.meta` can be used to set a specific `User-Agent` for a request [scrapy/downloadermiddlewares/useragent.py:20-20]().

Sources: [scrapy/downloadermiddlewares/useragent.py:15-15](), [scrapy/downloadermiddlewares/useragent.py:20-20](), [tests/test_downloadermiddleware_useragent.py:10-10]()

### RetryMiddleware
**Location**: `scrapy.downloadermiddlewares.retry.RetryMiddleware` [scrapy/downloadermiddlewares/retry.py:141-141]()

Reschedules requests that failed due to temporary issues like timeouts or specific HTTP error codes.

**Core Logic**:
- **Configuration**: Uses `RETRY_TIMES` for the maximum number of attempts and `RETRY_HTTP_CODES` for trigger statuses [scrapy/downloadermiddlewares/retry.py:147-148]().
- **Exception Handling**: The `process_exception` method catches network-level failures defined in `RETRY_EXCEPTIONS` [scrapy/downloadermiddlewares/retry.py:151-151]().
- **Retry Generation**: Delegated to `get_retry_request`, which increments `retry_times` in `request.meta` and adjusts the request priority [scrapy/downloadermiddlewares/retry.py:98-114]().
- **Stats**: Records retry attempts using keys like `retry/count` and `retry/reason_count/{reason}` [scrapy/downloadermiddlewares/retry.py:121-122]().

Sources: [scrapy/downloadermiddlewares/retry.py:35-192](), [scrapy/downloadermiddlewares/retry.py:141-141](), [scrapy/downloadermiddlewares/retry.py:147-148](), [scrapy/downloadermiddlewares/retry.py:151-151](), [scrapy/downloadermiddlewares/retry.py:98-114](), [scrapy/downloadermiddlewares/retry.py:121-122](), [tests/test_downloadermiddleware_retry.py:25-92]()

### HttpCompressionMiddleware
**Location**: `scrapy.downloadermiddlewares.httpcompression.HttpCompressionMiddleware` [scrapy/downloadermiddlewares/httpcompression.py:35-35]()

Handles compressed HTTP responses (gzip, deflate, brotli, zstd).

**Core Functionality**:
- **Accept-Encoding**: Adds an `Accept-Encoding` header to requests, listing supported compression algorithms (`gzip`, `deflate`, `br`, `zstd`) [scrapy/downloadermiddlewares/httpcompression.py:32-32](), [scrapy/downloadermiddlewares/httpcompression.py:81-81]().
- **Decompression**: In `process_response`, it decompresses the response body based on the `Content-Encoding` header [scrapy/downloadermiddlewares/httpcompression.py:90-96]().
- **Max Size Handling**: Respects `DOWNLOAD_MAXSIZE` and `DOWNLOAD_WARNSIZE` settings during decompression, raising `IgnoreRequest` if `DOWNLOAD_MAXSIZE` is exceeded [scrapy/downloadermiddlewares/httpcompression.py:92-106]().
- **Supported Encodings**: Uses `gunzip` for gzip [scrapy/utils/gz.py:14-16](), `_inflate` for deflate [scrapy/utils/_compression.py:20-20](), `_unbrotli` for brotli [scrapy/utils/_compression.py:21-21](), and `_unzstd` for zstd [scrapy/utils/_compression.py:22-22]().

Sources: [scrapy/downloadermiddlewares/httpcompression.py:32-173](), [scrapy/downloadermiddlewares/httpcompression.py:35-35](), [scrapy/downloadermiddlewares/httpcompression.py:81-81](), [scrapy/downloadermiddlewares/httpcompression.py:90-96](), [scrapy/downloadermiddlewares/httpcompression.py:92-106](), [scrapy/utils/_compression.py:20-22](), [scrapy/utils/gz.py:14-16](), [tests/test_downloadermiddleware_httpcompression.py:135-175]()

### RedirectMiddleware
**Location**: `scrapy.downloadermiddlewares.redirect.RedirectMiddleware` [scrapy/downloadermiddlewares/redirect.py:220-220]()

Manages HTTP 3xx redirection logic, inheriting from `BaseRedirectMiddleware` [scrapy/downloadermiddlewares/redirect.py:30-30]().

**Behavior**:
- **Status Handling**: Handles standard redirects and preserves methods for 307/308 [tests/test_downloadermiddleware_redirect.py:36-59]().
- **Method Conversion**: Converts `POST`, `PUT`, `DELETE` to `GET` for 303 status [tests/test_downloadermiddleware_redirect.py:102-113](). For 301/302, `POST` is converted to `GET` but `PUT`/`DELETE` are preserved [tests/test_downloadermiddleware_redirect.py:60-99]().
- **Security**: Strips `Cookie` and `Authorization` headers if the redirect crosses origins or downgrades from HTTPS to HTTP [scrapy/downloadermiddlewares/redirect.py:162-175]().
- **Referer Handling**: Integrates with `RefererMiddleware` to update the `Referer` header on the new request [scrapy/downloadermiddlewares/redirect.py:49-64]().

Sources: [scrapy/downloadermiddlewares/redirect.py:30-30](), [scrapy/downloadermiddlewares/redirect.py:49-64](), [scrapy/downloadermiddlewares/redirect.py:162-175](), [scrapy/downloadermiddlewares/redirect.py:220-220](), [tests/test_downloadermiddleware_redirect.py:36-59](), [tests/test_downloadermiddleware_redirect.py:60-99](), [tests/test_downloadermiddleware_redirect.py:102-113]()

### MetaRefreshMiddleware
**Location**: `scrapy.downloadermiddlewares.redirect.MetaRefreshMiddleware` [scrapy/downloadermiddlewares/redirect.py:230-230]()

Handles redirects specified in HTML meta refresh tags.

**Core Functionality**:
- **Meta Refresh Detection**: Parses HTML responses for `<meta http-equiv="refresh" ...>` tags to detect redirects [scrapy/downloadermiddlewares/redirect.py:230-230]().
- **Delay**: Respects the delay specified in the meta refresh tag, though Scrapy processes it immediately [scrapy/downloadermiddlewares/redirect.py:230-230]().
- **Redirect Request**: Creates a new `Request` for the target URL, similar to HTTP 3xx redirects [scrapy/downloadermiddlewares/redirect.py:230-230]().

Sources: [scrapy/downloadermiddlewares/redirect.py:230-230](), [tests/test_downloadermiddleware_redirect_metarefresh.py:10-10]()

### CookiesMiddleware
**Location**: `scrapy.downloadermiddlewares.cookies.CookiesMiddleware` [scrapy/downloadermiddlewares/cookies.py:21-21]()

Manages HTTP cookies for spiders, supporting multiple cookie jars.

**Core Functionality**:
- **Jar Management**: Maintains separate cookie jars, allowing for isolated sessions using `request.meta['cookiejar']` [tests/test_downloadermiddleware_cookies.py:83-94]().
- **Debug Logging**: When `COOKIES_DEBUG` is enabled, logs both received and sent cookies [tests/test_downloadermiddleware_cookies.py:115-145]().
- **Format Support**: Handles cookies provided as dicts or lists of dicts via the `cookies` parameter in `Request` [tests/test_downloadermiddleware_cookies.py:48-61]().
- **CookieJar Implementation**: Uses `scrapy.http.cookies.CookieJar` which wraps `http.cookiejar.CookieJar` for cookie storage and retrieval [scrapy/http/cookies.py:27-37]().

Sources: [scrapy/downloadermiddlewares/cookies.py:21-21](), [scrapy/http/cookies.py:27-37](), [tests/test_downloadermiddleware_cookies.py:48-61](), [tests/test_downloadermiddleware_cookies.py:83-94](), [tests/test_downloadermiddleware_cookies.py:115-145]()

### HttpProxyMiddleware
**Location**: `scrapy.downloadermiddlewares.httpproxy.HttpProxyMiddleware` [scrapy/downloadermiddlewares/httpproxy.py:15-15]()

Enables HTTP proxy support for requests.

**Core Functionality**:
- **Proxy Configuration**: Uses `request.meta['proxy']` to specify a proxy for a request [scrapy/downloadermiddlewares/httpproxy.py:20-20]().
- **Proxy Authentication**: Supports Basic and Digest authentication for proxies via `request.meta['proxy_auth']` [scrapy/downloadermiddlewares/httpproxy.py:20-20]().

Sources: [scrapy/downloadermiddlewares/httpproxy.py:15-15](), [scrapy/downloadermiddlewares/httpproxy.py:20-20](), [tests/test_downloadermiddleware_httpproxy.py:10-10]()

### OffsiteMiddleware
**Location**: `scrapy.downloadermiddlewares.offsite.OffsiteMiddleware` [scrapy/downloadermiddlewares/offsite.py:15-15]()

Filters out requests for URLs that are not within the spider's allowed domains.

**Core Functionality**:
- **Allowed Domains**: Uses the `allowed_domains` attribute of the spider to determine if a request is "offsite" [scrapy/downloadermiddlewares/offsite.py:20-20]().
- **Filtering**: Raises `IgnoreRequest` for offsite requests [scrapy/downloadermiddlewares/offsite.py:20-20]().

Sources: [scrapy/downloadermiddlewares/offsite.py:15-15](), [scrapy/downloadermiddlewares/offsite.py:20-20](), [tests/test_downloadermiddleware_offsite.py:10-10]()

### DownloaderStats
**Location**: `scrapy.downloadermiddlewares.stats.DownloaderStats` [scrapy/downloadermiddlewares/stats.py:15-15]()

Collects statistics about downloaded requests and responses.

**Core Functionality**:
- **Request Stats**: Increments `downloader/request_count`, `downloader/request_method_count/<method>`, and `downloader/request_bytes` [scrapy/downloadermiddlewares/stats.py:20-20]().
- **Response Stats**: Increments `downloader/response_count`, `downloader/response_status_count/<status>`, and `downloader/response_bytes` [scrapy/downloadermiddlewares/stats.py:20-20]().

Sources: [scrapy/downloadermiddlewares/stats.py:15-15](), [scrapy/downloadermiddlewares/stats.py:20-20](), [tests/test_engine_download.py:10-10]()

### HttpCacheMiddleware
**Location**: `scrapy.downloadermiddlewares.httpcache.HttpCacheMiddleware` [scrapy/downloadermiddlewares/httpcache.py:15-15]()

Provides a pluggable caching mechanism for requests and responses.

**Architecture**:
- **Storage Backends**: Pluggable storage determined by `HTTPCACHE_STORAGE` [tests/test_downloadermiddleware_httpcache.py:65-65]().
- **Policy Engine**: Determines cacheability. Policies include `DummyPolicy` [scrapy/extensions/httpcache.py:35-35]() and `RFC2616Policy` [scrapy/extensions/httpcache.py:59-59]().
- **RFC2616 Compliance**: `RFC2616Policy` obeys `Cache-Control` directives like `no-store`, `max-age`, and `max-stale` [scrapy/extensions/httpcache.py:87-158]().

Sources: [scrapy/downloadermiddlewares/httpcache.py:15-15](), [scrapy/extensions/httpcache.py:35-35](), [scrapy/extensions/httpcache.py:59-59](), [scrapy/extensions/httpcache.py:87-158](), [tests/test_downloadermiddleware_httpcache.py:60-123](), [tests/test_downloadermiddleware_httpcache.py:65-65]()

---

## Entity Mapping: Code to Logic

The following diagrams map high-level middleware concepts directly to code entities and functions within the codebase.

### Middleware Class-to-File Association
```mermaid
graph TD
    RetryMW["RetryMiddleware<br/>scrapy/downloadermiddlewares/retry.py"] --> GetRetryReq["get_retry_request()<br/>scrapy/downloadermiddlewares/retry.py"]
    HttpCompressionMW["HttpCompressionMiddleware<br/>scrapy/downloadermiddlewares/httpcompression.py"] --> Gunzip["gunzip()<br/>scrapy/utils/_compression.py"]
    CookiesMW["CookiesMiddleware<br/>scrapy/downloadermiddlewares/cookies.py"] --> CookieJar["CookieJar<br/>scrapy/http/cookies.py"]
    HttpCacheMW["HttpCacheMiddleware<br/>scrapy/downloadermiddlewares/httpcache.py"] --> Policy["RFC2616Policy<br/>scrapy/extensions/httpcache.py"]
    RedirectMW["RedirectMiddleware<br/>scrapy/downloadermiddlewares/redirect.py"] --> BaseRedirect["BaseRedirectMiddleware<br/>scrapy/downloadermiddlewares/redirect.py"]
```
Sources: [scrapy/downloadermiddlewares/retry.py:35-141](), [scrapy/downloadermiddlewares/httpcompression.py:35](), [scrapy/http/cookies.py:27](), [scrapy/extensions/httpcache.py:59](), [scrapy/downloadermiddlewares/redirect.py:30](), [scrapy/utils/_compression.py:17-17]()

### Method-Level Code Mapping
```mermaid
graph LR
    subgraph "Middleware Methods"
        PR["process_request()"]
        PRES["process_response()"]
        PEX["process_exception()"]
    end

    subgraph "Code Entities"
        RC["RetryMiddleware.process_response<br/>scrapy/downloadermiddlewares/retry.py"]
        CC["CookiesMiddleware.process_request<br/>scrapy/downloadermiddlewares/cookies.py"]
        HC["HttpCompressionMiddleware.process_response<br/>scrapy/downloadermiddlewares/httpcompression.py"]
    end

    PR --> CC
    PRES --> HC
    PRES --> RC
```
Sources: [scrapy/downloadermiddlewares/retry.py:160](), [scrapy/downloadermiddlewares/cookies.py:84](), [scrapy/downloadermiddlewares/httpcompression.py:85]()

---

## Utility Functions Reference

Built-in middlewares utilize several shared utilities for common tasks:

| Function | Location | Purpose |
|---|---|---|
| `get_retry_request` | `scrapy/downloadermiddlewares/retry.py` [scrapy/downloadermiddlewares/retry.py:35-35]() | Logic for creating a retry `Request` with incremented counters and adjusted priority. |
| `gunzip` | `scrapy/utils/_compression.py` [scrapy/utils/_compression.py:17-17]() | Decompresses gzip-encoded data, resilient to CRC errors. |
| `_inflate` | `scrapy/utils/_compression.py` [scrapy/utils/_compression.py:20-20]() | Decompresses deflate-encoded data [scrapy/utils/_compression.py:20-20](). |
| `_unbrotli` | `scrapy/utils/_compression.py` [scrapy/utils/_compression.py:21-21]() | Decompresses brotli-encoded data [scrapy/utils/_compression.py:21-21](). |
| `_unzstd` | `scrapy/utils/_compression.py` [scrapy/utils/_compression.py:22-22]() | Decompresses zstd-encoded data [scrapy/utils/_compression.py:22-22](). |

Sources: [scrapy/downloadermiddlewares/retry.py:35-139](), [scrapy/utils/_compression.py:17-17](), [scrapy/utils/_compression.py:20-22]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/cmdline.py](scrapy/cmdline.py)
- [scrapy/commands/__init__.py](scrapy/commands/__init__.py)
- [scrapy/commands/crawl.py](scrapy/commands/crawl.py)
- [scrapy/commands/genspider.py](scrapy/commands/genspider.py)
- [scrapy/commands/list.py](scrapy/commands/list.py)
- [scrapy/commands/runspider.py](scrapy/commands/runspider.py)
- [scrapy/commands/settings.py](scrapy/commands/settings.py)
- [scrapy/commands/startproject.py](scrapy/commands/startproject.py)
- [tests/test_commands.py](tests/test_commands.py)

</details>





## Purpose and Scope

This page provides a high-level overview of Scrapy's command-line interface (CLI), which serves as the primary entry point for managing projects, executing spiders, debugging, and interacting with the Scrapy framework [scrapy/cmdline.py:169-216](). 

As a parent page, this document outlines the core command structure, dispatch mechanism [scrapy/cmdline.py:169-216](), and tooling. Detailed documentation for specific subcommands, the interactive debugging shell, and project generation features is delegated to the child pages:
- For comprehensive subcommand documentation, see [Command Reference](#10.1).
- For interactive debugging and selector testing, see [Scrapy Shell](#10.2).
- For project structure generation and templates, see [Project Generation](#10.3).

Sources: [scrapy/cmdline.py:169-216]()

---

## Command Dispatch and Architecture

The `scrapy` command-line tool is driven by the `execute` function in [scrapy/cmdline.py:169-216](), which initializes settings, detects project context via `inside_project()` [scrapy/cmdline.py:183-184](), discovers available commands [scrapy/cmdline.py:76-84](), and delegates execution to `ScrapyCommand` subclasses [scrapy/commands/__init__.py:46-178](). Global options like logging level, settings overrides (`-s`), and profiling are parsed uniformly across commands [scrapy/commands/__init__.py:103-140]().

**Diagram: CLI Dispatch Architecture**
```mermaid
flowchart TD
    A["User Input: scrapy <command> [args]"] --> B["execute() [scrapy/cmdline.py:169-216]()"]
    B --> C["get_project_settings() [scrapy/cmdline.py:174-174]()"]
    C --> D["_get_commands_dict() [scrapy/cmdline.py:76-84]()"]
    D --> E["ScrapyArgumentParser [scrapy/cmdline.py:28-37]()"]
    E --> F{"cmd.requires_crawler_process [scrapy/commands/__init__.py:50-50]()"}
    F -- "Yes" --> G["CrawlerProcess / AsyncCrawlerProcess [scrapy/cmdline.py:206-213]()"]
    F -- "No" --> H["Direct Execution"]
    G --> I["cmd.run(args, opts) [scrapy/commands/__init__.py:177-178]()"]
    H --> I
```

Sources: [scrapy/cmdline.py:28-84](), [scrapy/cmdline.py:169-216](), [scrapy/commands/__init__.py:46-178](), [scrapy/commands/__init__.py:103-140]()

---

## 10.1. Command Reference

Scrapy provides a rich set of built-in commands for crawling, running single scripts, fetching URLs, generating spiders, inspecting settings, and managing project lifecycles. Commands are divided into project-independent utilities (such as `version` and `genspider` [scrapy/commands/genspider.py:46-171]()) and project-only commands (such as `crawl` [scrapy/commands/crawl.py:12-28]() and `list` [scrapy/commands/list.py:12-23]()).

For complete usage documentation, argument flags, and syntax details for commands including `crawl`, `runspider`, `fetch`, `genspider`, `startproject`, `list`, `settings`, `version`, `bench`, `parse`, `check`, and `edit`, see [Command Reference](#10.1).

Sources: [scrapy/commands/genspider.py:46-171](), [scrapy/commands/list.py:12-23](), [scrapy/commands/crawl.py:12-28]()

---

## 10.2. Scrapy Shell

The Scrapy shell is an interactive Python console designed for testing extraction rules, debugging selectors, and inspecting HTTP responses without running a full spider. It integrates with engines and downloader handlers to fetch pages on the fly and provides helpers like `inspect_response()` for live debugging inside spider callbacks.

For details on interactive debugging, console backends (IPython, BPython, standard Python), and selector evaluation, see [Scrapy Shell](#10.2).

Sources: [scrapy/cmdline.py:1-242]()

---

## 10.3. Project Generation

Scrapy facilitates rapid project setup using the `startproject` [scrapy/commands/startproject.py:35-141]() and `genspider` [scrapy/commands/genspider.py:46-171]() commands. These utilities copy directory structures, render configuration templates (`scrapy.cfg`, `settings.py`, `items.py`) [scrapy/commands/startproject.py:19-25](), and generate spider classes from pre-defined templates [scrapy/commands/genspider.py:53-54](). Shell completion helpers are also available in `extras/` to improve CLI ergonomics.

For details on project directory layouts, template rendering, and custom spider generation templates, see [Project Generation](#10.3).

Sources: [scrapy/commands/genspider.py:46-171](), [scrapy/commands/startproject.py:19-141]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [docs/topics/agents.rst](docs/topics/agents.rst)
- [docs/topics/commands.rst](docs/topics/commands.rst)
- [docs/topics/debug.rst](docs/topics/debug.rst)
- [docs/topics/practices.rst](docs/topics/practices.rst)
- [scrapy/cmdline.py](scrapy/cmdline.py)
- [scrapy/commands/__init__.py](scrapy/commands/__init__.py)
- [scrapy/commands/bench.py](scrapy/commands/bench.py)
- [scrapy/commands/crawl.py](scrapy/commands/crawl.py)
- [scrapy/commands/edit.py](scrapy/commands/edit.py)
- [scrapy/commands/genspider.py](scrapy/commands/genspider.py)
- [scrapy/commands/list.py](scrapy/commands/list.py)
- [scrapy/commands/parse.py](scrapy/commands/parse.py)
- [scrapy/commands/runspider.py](scrapy/commands/runspider.py)
- [scrapy/commands/settings.py](scrapy/commands/settings.py)
- [scrapy/commands/startproject.py](scrapy/commands/startproject.py)
- [scrapy/commands/version.py](scrapy/commands/version.py)
- [scrapy/extensions/spiderstate.py](scrapy/extensions/spiderstate.py)
- [scrapy/utils/benchserver.py](scrapy/utils/benchserver.py)
- [scrapy/utils/decorators.py](scrapy/utils/decorators.py)
- [scrapy/utils/job.py](scrapy/utils/job.py)
- [scrapy/utils/versions.py](scrapy/utils/versions.py)
- [tests/CrawlerRunner/change_reactor.py](tests/CrawlerRunner/change_reactor.py)
- [tests/CrawlerRunner/ip_address.py](tests/CrawlerRunner/ip_address.py)
- [tests/test_command_crawl.py](tests/test_command_crawl.py)
- [tests/test_command_fetch.py](tests/test_command_fetch.py)
- [tests/test_command_genspider.py](tests/test_command_genspider.py)
- [tests/test_command_parse.py](tests/test_command_parse.py)
- [tests/test_command_runspider.py](tests/test_command_runspider.py)
- [tests/test_commands.py](tests/test_commands.py)
- [tests/test_utils_decorators.py](tests/test_utils_decorators.py)
- [tests/utils/cmdline.py](tests/utils/cmdline.py)

</details>





This document provides a technical reference for Scrapy's command-line interface (CLI) and its subcommands. It covers the command architecture, execution lifecycle, global options, configuration management via command-line arguments, and detailed specifications for each built-in command (`crawl`, `runspider`, `fetch`, `genspider`, `startproject`, `list`, `settings`, `version`, `bench`, `parse`, `check`, `edit`, and `cmdline` dispatch).

## Command System Architecture

Scrapy's command system is built on an abstract base class hierarchy that provides uniform option parsing, logging setup, and reactor management across all commands. Commands are discovered and dispatched via `scrapy.cmdline.execute` [scrapy/cmdline.py:169-215]().

### Command Base Classes

The following diagram maps the abstract base classes in `scrapy.commands` to concrete command implementations, bridging the logical command concepts to their respective code entities.

Title: Scrapy Command Class Hierarchy
```mermaid
classDiagram
    class ScrapyCommand {
        <<abstract>>
        +bool requires_project
        +bool requires_crawler_process
        +dict default_settings
        +int exitcode
        +Settings settings
        +CrawlerProcessBase crawler_process
        +syntax() str
        +short_desc() str
        +long_desc() str
        +add_options(parser)
        +process_options(args, opts)
        +run(args, opts)*
    }
    
    class BaseRunSpiderCommand {
        +add_options(parser)
        +process_options(args, opts)
    }
    
    class CrawlCommand["scrapy.commands.crawl.Command"] {
        +requires_project = True
        +run(args, opts)
    }
    
    class RunSpiderCommand["scrapy.commands.runspider.Command"] {
        +default_settings = SPIDER_LOADER_CLASS
        +run(args, opts)
    }
    
    class StartProjectCommand["scrapy.commands.startproject.Command"] {
        +requires_crawler_process = False
        +run(args, opts)
    }
    
    class GenSpiderCommand["scrapy.commands.genspider.Command"] {
        +requires_crawler_process = False
        +run(args, opts)
    }
    
    ScrapyCommand <|-- BaseRunSpiderCommand
    BaseRunSpiderCommand <|-- CrawlCommand
    BaseRunSpiderCommand <|-- RunSpiderCommand
    ScrapyCommand <|-- StartProjectCommand
    ScrapyCommand <|-- GenSpiderCommand
```

Sources: `[scrapy/commands/__init__.py:46-185]`, `[scrapy/commands/crawl.py:12-34]`, `[scrapy/commands/runspider.py:32-67]`, `[scrapy/commands/startproject.py:35-141]`, `[scrapy/commands/genspider.py:46-91]`

### Command Lifecycle and Execution Flow

When the `scrapy` executable is invoked, the `execute()` function parses command-line arguments, loads project settings, discovers available commands, and initializes the appropriate command instance.

Title: Scrapy Command Execution Flow
```mermaid
sequenceDiagram
    participant CLI as "Command Line (sys.argv)"
    participant CmdLine as "scrapy.cmdline.execute"
    participant Cmd as "ScrapyCommand Instance"
    participant CP as "AsyncCrawlerProcess / CrawlerProcess"
    
    CLI->>CmdLine: "execute(argv, settings)"
    CmdLine->>CmdLine: "get_project_settings()"
    CmdLine->>CmdLine: "_get_commands_dict(settings, inproject)"
    CmdLine->>CmdLine: "_pop_command_name(argv)"
    CmdLine->>Cmd: "instantiate Command subclass"
    CmdLine->>Cmd: "cmd.settings = settings"
    
    alt "requires_crawler_process is True"
        CmdLine->>CP: "instantiate based on TWISTED_REACTOR"
        CmdLine->>Cmd: "cmd.crawler_process = CP"
    end
    
    CmdLine->>Cmd: "add_options(parser)"
    CmdLine->>Cmd: "process_options(args, opts)"
    
    Note over Cmd: "Settings merged from:<br/>-s options<br/>--logfile, --loglevel, etc."
    
    CmdLine->>Cmd: "run(args, opts)"
    
    alt "Command runs spiders"
        Cmd->>CP: "crawl(spider, **kwargs)"
        Cmd->>CP: "start()"
    end
    
    Cmd-->>CmdLine: "exitcode"
    CmdLine-->>CLI: "sys.exit(cmd.exitcode)"
```

Sources: `[scrapy/cmdline.py:169-215]`, `[scrapy/commands/__init__.py:46-180]`

---

## Global Options and Setting Overrides

Every command inherits a standard set of global options defined in `ScrapyCommand.add_options()` [scrapy/commands/__init__.py:103-140]():

| Option | Type / Format | Description |
|--------|---------------|-------------|
| `-s NAME=VALUE`, `--set NAME=VALUE` | Setting Override | Set or override individual settings. Assigned with `priority="cmdline"` [scrapy/commands/__init__.py:145](). |
| `--logfile FILE` | File Path | Write logs to `FILE` instead of stderr. Automatically sets `LOG_ENABLED=True` [scrapy/commands/__init__.py:151-153](). |
| `-L LEVEL`, `--loglevel LEVEL` | Log Level | Set logging verbosity (e.g., `DEBUG`, `INFO`, `ERROR`) [scrapy/commands/__init__.py:111-116](). |
| `--nolog` | Flag | Disables logging entirely (`LOG_ENABLED=False`) [scrapy/commands/__init__.py:118-119](). |
| `--profile FILE` | File Path | Write Python `cProfile` statistics to `FILE`. |
| `--pidfile FILE` | File Path | Write the operating system process ID (`PID`) to `FILE` [scrapy/commands/__init__.py:127](). |
| `--pdb` | Flag | Enable post-mortem debugging on unhandled exceptions via `pdb` or `ipdb` (if installed) [scrapy/commands/__init__.py:136-139](). |

### Setting Override Implementation
Command-line setting overrides are parsed using `arglist_to_dict` and applied to the global `Settings` object with a high priority (`cmdline`) to ensure they override both project and default configurations [scrapy/commands/__init__.py:145](), [scrapy/utils/conf.py:66-70]().

Sources: `[scrapy/commands/__init__.py:94-175]`, `[scrapy/utils/conf.py:66-70]`

---

## Command Reference

### crawl
* **Requirement:** Project-specific (`requires_project = True`) [scrapy/commands/crawl.py:13]()
* **Syntax:** `[options] <spider>` [scrapy/commands/crawl.py:16]()
* **Purpose:** Runs a named spider defined within the current Scrapy project [scrapy/commands/crawl.py:19]().
* **Implementation:** Extracts the spider name from `args`, creates a crawler instance via `self._create_crawler(spname)`, schedules it on `self.crawler_process`, and starts the reactor loop [scrapy/commands/crawl.py:28]().

Sources: `[scrapy/commands/crawl.py:12-34]`

### runspider
* **Requirement:** None (standalone file) [scrapy/commands/runspider.py:32-41]()
* **Syntax:** `[options] <spider_file>` [scrapy/commands/runspider.py:38]()
* **Purpose:** Executes a spider defined in a standalone Python source file without requiring a Scrapy project [scrapy/commands/runspider.py:41]().
* **Implementation:** Dynamically imports the module by adding its directory to `sys.path`, discovers spider classes using `iter_spider_classes()`, and overrides `SPIDER_LOADER_CLASS` with `DummySpiderLoader` [scrapy/commands/runspider.py:19-59]().

Sources: `[scrapy/commands/runspider.py:32-67]`

### fetch
* **Purpose:** Fetches a URL using the Scrapy downloader and outputs the response content to standard output.
* **Implementation:** Uses the core downloading apparatus, respecting project configurations (such as user-agent and download handlers). When executed interactively within the Scrapy shell, `fetch(url)` follows redirects by default unless `redirect=False` is supplied [tests/test_command_shell.py:87-103]().

Sources: `[tests/test_command_shell.py:87-103]`

### genspider
* **Requirement:** None (`requires_crawler_process = False`) [scrapy/commands/genspider.py:46-47]()
* **Syntax:** `[options] <name> <domain>` [scrapy/commands/genspider.py:51]()
* **Purpose:** Generates a new spider module from pre-defined templates [scrapy/commands/genspider.py:54]().
* **Implementation:** Sanitizes the spider name via `sanitize_module_name()` [scrapy/commands/genspider.py:22-30](), extracts the domain for `allowed_domains` [scrapy/commands/genspider.py:33-35](), loads template files from the templates directory, and renders variables (`project_name`, `classname`, `domain`) using `render_templatefile()` [scrapy/commands/genspider.py:125-164](). Supports listing templates (`--list`), dumping templates (`--dump`), and opening the created file in an editor (`--edit`) [scrapy/commands/genspider.py:58-91, 122-123]().

Sources: `[scrapy/commands/genspider.py:46-171]`

### startproject
* **Requirement:** None (`requires_crawler_process = False`) [scrapy/commands/startproject.py:35-36]()
* **Syntax:** `<project_name> [project_dir]` [scrapy/commands/startproject.py:40]()
* **Purpose:** Initializes a new Scrapy project directory structure [scrapy/commands/startproject.py:43]().
* **Implementation:** Validates the project name against Python module naming rules [scrapy/commands/startproject.py:45-59](), copies the template tree via `_copytree()` [scrapy/commands/startproject.py:61-91](), and renders configuration files (`scrapy.cfg`, `settings.py`, `items.py`, `pipelines.py`, `middlewares.py`) using `string.Template` and `render_templatefile()` [scrapy/commands/startproject.py:111-123]().

Sources: `[scrapy/commands/startproject.py:35-141]`

### parse
* **Requirement:** Project-specific (`requires_project = True`) [scrapy/commands/parse.py:39]()
* **Syntax:** `[options] <url>` [scrapy/commands/parse.py:49]()
* **Purpose:** Fetches a URL and parses its response using the appropriate spider callback, displaying extracted items and requests for debugging [scrapy/commands/parse.py:52]().
* **Implementation:** Inherits from `BaseRunSpiderCommand` [scrapy/commands/parse.py:38](). Supports depth configuration (`--depth`), custom callbacks (`--callback`), JSON meta injection (`--meta`, `--cbkwargs`), and pipeline execution (`--pipelines`) [scrapy/commands/parse.py:56-114](). Handles async generators and coroutine callbacks via `iterate_spider_output()` [scrapy/commands/parse.py:146-156]().

Sources: `[scrapy/commands/parse.py:38-200]`

### list, settings, version, bench, edit, check, cmdline dispatch
| Command | Project Required | Description |
|---------|------------------|-------------|
| `list` | Yes | Lists all available spiders in the project using the active `SpiderLoader`. |
| `settings` | No | Retrieves configuration values from the settings system (supports `--get`, `--getbool`, `--getint`) [tests/test_commands.py:192-200](). |
| `version` | No | Prints Scrapy version, Python version, Twisted version, and platform information [scrapy/cmdline.py:101](). |
| `bench` | No | Runs a local benchmark server crawl to measure engine performance. |
| `edit` | Yes | Opens a spider file in the text editor specified by the `EDITOR` environment variable [scrapy/cmdline.py:175-181](). |
| `check` | Yes | Runs spider contracts to verify callback behavior against sample responses [tests/test_command_parse.py:214-225](). |

Sources: `[scrapy/cmdline.py:101-181]`, `[tests/test_commands.py:192-200]`, `[tests/test_command_parse.py:214-225]`

---

## Reactor Selection Logic

Scrapy's command dispatch logic inspects settings like `TWISTED_REACTOR` and `TWISTED_REACTOR_ENABLED` to determine whether to instantiate a synchronous `CrawlerProcess` or an asynchronous `AsyncCrawlerProcess`.

Title: CrawlerProcess Selection Logic
```mermaid
flowchart TD
    Start["execute() called"]
    CheckReactor["TWISTED_REACTOR configured?"]
    CheckAsyncio{"Path equals<br/>_asyncio_reactor_path?"}
    CheckEnabled{"TWISTED_REACTOR_ENABLED<br/>is True?"}
    
    Start --> CheckReactor
    CheckReactor --> CheckAsyncio
    CheckAsyncio -->|Yes| CheckForce{"FORCE_CRAWLER_PROCESS<br/>is False?"}
    CheckAsyncio -->|No| CheckEnabled
    
    CheckForce -->|Yes| Async["AsyncCrawlerProcess"]
    CheckForce -->|No| Sync["CrawlerProcess"]
    
    CheckEnabled -->|True| Sync
    CheckEnabled -->|False| Async
    
    Async --> Assign["cmd.crawler_process = Instance"]
    Sync --> Assign
```

Sources: `[scrapy/cmdline.py:206-213]`, `[scrapy/utils/reactor.py:18-18]`

---

## BaseRunSpiderCommand Shared Features

`BaseRunSpiderCommand` serves as the common base for commands that execute spiders (`crawl`, `runspider`, `parse`) [scrapy/commands/__init__.py:182-185](). It supplies:
* **Spider Arguments (`-a`)**: Parses key-value pairs (`NAME=VALUE`) passed via the command line into the `spargs` dictionary used during spider initialization [scrapy/commands/__init__.py:189-196]().
* **Feed Exports (`-o`, `-O`)**: Configures data output destinations and formats via `feed_process_params_from_cli()`, mapping CLI arguments to the `FEEDS` setting dictionary [scrapy/commands/__init__.py:197-203](), [scrapy/utils/conf.py:148-185]().

Sources: `[scrapy/commands/__init__.py:182-207]`, `[scrapy/utils/conf.py:148-185]`

---

# Page: Scrapy Shell

# Scrapy Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/stats.rst](docs/topics/stats.rst)
- [scrapy/commands/fetch.py](scrapy/commands/fetch.py)
- [scrapy/commands/shell.py](scrapy/commands/shell.py)
- [scrapy/extensions/telnet.py](scrapy/extensions/telnet.py)
- [scrapy/shell.py](scrapy/shell.py)
- [scrapy/statscollectors.py](scrapy/statscollectors.py)
- [scrapy/utils/console.py](scrapy/utils/console.py)
- [tests/test_command_shell.py](tests/test_command_shell.py)
- [tests/test_extension_telnet.py](tests/test_extension_telnet.py)

</details>



## Purpose and Scope

This page documents the Scrapy interactive shell: its architecture, implementation details, data flow between threads, and the `inspect_response` mechanism.

The Scrapy shell is an interactive Python console used for testing and debugging scraping code without running a full spider. It is primarily utilized for validating XPath or CSS expressions against live or local responses [scrapy/shell.py:1-5]().

---

## Overview

The Scrapy shell pre-populates a local namespace with Scrapy objects such as a `Crawler`, `Response`, `Request`, and `Settings`. It can be launched via the CLI or triggered during a crawl using `inspect_response()` [scrapy/shell.py:211-217]().

### Component Roles

| File | Entity | Role |
|---|---|---|
| `scrapy/shell.py` | `Shell` | Core class managing session state, variable population, and reactor bridging [scrapy/shell.py:83-117](). |
| `scrapy/commands/shell.py` | `Command` | CLI implementation that initializes the `CrawlerProcess`, starts the engine thread, and instantiates `Shell` [scrapy/commands/shell.py:26-95](). |
| `scrapy/utils._shell.py` | `start_python_console` | Utility used by `Shell` to detect and launch the preferred interactive backend (IPython, bpython, or standard Python) [scrapy/shell.py:171-173](). |

**Sources:** [scrapy/shell.py:83-117](), [scrapy/commands/shell.py:26-95](), [scrapy/shell.py:171-173]()

---

## Architecture and Data Flow

The Scrapy shell can operate in two modes depending on whether the Twisted reactor is running in a background thread or the current thread [scrapy/shell.py:40-54]().

1.  **In-Thread Mode (`fetch` available)**: Launched via `scrapy shell`. The reactor runs in a secondary thread, allowing the main thread (console) to perform synchronous-looking `fetch()` calls [scrapy/shell.py:47-54]().
2.  **Reactor Thread Mode (`fetch` unavailable)**: Triggered via `inspect_response()`. The shell runs in the same thread as the reactor, preventing blocking calls like `fetch()` to avoid deadlocks [scrapy/shell.py:50-54]().

### Natural Language to Code Entity Space: Startup Flow

The following diagram maps the logical startup steps to specific code entities and method calls within `scrapy/commands/shell.py` and `scrapy/shell.py`.

```mermaid
sequenceDiagram
    participant User as "User (CLI)"
    participant Cmd as "scrapy.commands.shell.Command"
    participant CP as "scrapy.crawler.AsyncCrawlerProcess"
    participant Crawler as "scrapy.crawler.Crawler"
    participant Engine as "scrapy.core.engine.ExecutionEngine"
    participant Shell as "scrapy.shell.Shell"
    participant Console as "scrapy.utils._shell"

    User->>Cmd: "run(args, opts)"
    Cmd->>CP: "_create_crawler(spidercls)"
    Cmd->>Crawler: "_apply_settings()"

    alt If TWISTED_REACTOR_ENABLED=True
        Cmd->>Cmd: "_init_with_reactor(crawler)"
        Cmd->>Crawler: "_create_engine()"
        Cmd->>Cmd: "_start_crawler_thread()"
        Note right of Cmd: Starts CP.start() in a new thread
    else If TWISTED_REACTOR_ENABLED=False
        Cmd->>Cmd: "_init_without_reactor(crawler)"
        Cmd->>Cmd: "_start_crawler_thread()"
        Note right of Cmd: Starts CP.start() in a new thread
        Cmd->>CP: "_reactorless_loop"
        Cmd->>asyncio: "run_coroutine_threadsafe(_init_engine(), loop)"
        Note over Cmd, Engine: _init_engine() creates engine
    end

    Cmd->>Shell: "__init__(crawler, update_vars, code, loop)"
    Cmd->>Shell: "start(url=url, redirect=not opts.no_redirect)"

    alt If URL provided
        Shell->>Shell: "fetch(url, spider, redirect)"
        Note right of Shell: Uses threads.blockingCallFromThread or asyncio.run_coroutine_threadsafe
    end

    Shell->>Shell: "populate_vars()"
    Shell->>Console: "start_python_console(self.vars)"
```

**Sources:** [scrapy/commands/shell.py:67-128](), [scrapy/shell.py:83-117](), [scrapy/shell.py:132-173]()

---

## The `Shell` Implementation

The `Shell` class acts as the interface between the user's input and the `ExecutionEngine`.

### Class Definition and State
[scrapy/shell.py:83-117]()

- **`relevant_classes`**: A tuple defining which object types are considered "relevant" for help display (`Crawler`, `Spider`, `Request`, `Response`, `Settings`) [scrapy/shell.py:84]().
- **`fetch_available`**: A property returning `self._inthread`. If `True`, it indicates the shell is running in a separate thread from the reactor, enabling the `fetch` shortcut [scrapy/shell.py:127-130]().
- **Asyncio Integration**: If `TWISTED_REACTOR_ENABLED` is `False`, the shell requires a reference to the crawler's event loop to handle engine initialization and fetches [scrapy/shell.py:95-98]().

### Variable Population
[scrapy/shell.py:187-209]()

The `populate_vars` method injects objects into the `self.vars` dictionary, which becomes the global namespace of the interactive session:

| Variable | Code Entity / Source |
|---|---|
| `scrapy` | The `scrapy` module [scrapy/shell.py:193]() |
| `crawler` | `self.crawler` (active `Crawler` instance) [scrapy/shell.py:194]() |
| `item` | `self.item_class()` (default item defined in settings) [scrapy/shell.py:195]() |
| `settings` | `self.crawler.settings` [scrapy/shell.py:196]() |
| `spider` | The `Spider` instance associated with the request [scrapy/shell.py:197]() |
| `request` | The current `Request` object [scrapy/shell.py:198]() |
| `response` | The current `Response` object [scrapy/shell.py:199]() |
| `view` | `scrapy.utils.response.open_in_browser` [scrapy/shell.py:202]() |
| `fetch` | `self.fetch` (only if `self.fetch_available` is True) [scrapy/shell.py:200-201](), [scrapy/shell.py:203-204]()

### The `fetch` Mechanism
[scrapy/shell.py:219-250]()

`fetch` allows the user to download new content mid-session. It wraps the asynchronous `_schedule` call in `twisted.internet.threads.blockingCallFromThread` (when using Twisted) to wait for the response [scrapy/shell.py:247-250](). When `TWISTED_REACTOR_ENABLED` is `False`, it uses `asyncio.run_coroutine_threadsafe` to schedule the request in the event loop thread and wait for its completion [scrapy/shell.py:247-250]().

- **Redirect Control**: If `redirect=True`, it configures `handle_httpstatus_list` to exclude 3xx codes via `SequenceExclude(range(300, 400))` [scrapy/commands/fetch.py:78-81](). If `False`, it sets `handle_httpstatus_all=True` to return the 3xx response directly [scrapy/commands/fetch.py:82-83]().
- **Request Scheduling**: The shell schedules requests via `self.crawler.engine.download(request)` [scrapy/shell.py:236](). It uses a `Deferred` (via `_request_deferred`) or an `asyncio.Future` to capture the result of the download [scrapy/shell.py:237](), [scrapy/shell.py:250]().

**Sources:** [scrapy/shell.py:83-117](), [scrapy/shell.py:127-130](), [scrapy/shell.py:187-209](), [scrapy/shell.py:219-250](), [scrapy/commands/fetch.py:78-83]()

---

## Integration with CLI

The `shell` command (`scrapy/commands/shell.py`) prepares the environment for the `Shell` class.

### Code Entity Space: Command Configuration

The diagram below shows how the `Command` class in `scrapy/commands/shell.py` orchestrates the setup.

```mermaid
classDiagram
    class Command {
        +default_settings dict
        +run(args, opts)
        -_init_with_reactor(crawler)
        -_init_without_reactor(crawler)
        -_start_crawler_thread()
        -_get_reactorless_loop()
    }
    class Shell {
        +crawler Crawler
        +vars dict
        +fetch(url)
        +populate_vars()
    }
    class DefaultSpider {
        <<entity>>
    }
    Command --> Shell : "Instantiates with crawler"
    Command --> DefaultSpider : "Uses if no spider found"
    
    note for Command "Sets DUPEFILTER_CLASS to BaseDupeFilter\nto allow repeated fetches of same URL"
```

**Sources:** [scrapy/commands/shell.py:28-32]()

### Execution Logic
[scrapy/commands/shell.py:67-128]()

1. **Spider Resolution**: It attempts to find a spider for the given URL using `spidercls_for_request` [scrapy/commands/shell.py:79-82]().
2. **Engine Initialization**:
    - **With Reactor**: It creates the engine in the main thread [scrapy/commands/shell.py:99]().
    - **Without Reactor**: It initializes the engine in the event loop thread using `asyncio.run_coroutine_threadsafe` [scrapy/commands/shell.py:103-118]().
3. **Threading**: The `_start_crawler_thread` method launches `self.crawler_process.start` in a `Thread` with `install_signal_handlers=False` to prevent the reactor from hijacking `SIGINT` (Ctrl+C) [scrapy/commands/shell.py:127-128]().

**Sources:** [scrapy/commands/shell.py:67-128]()

---

## Intermediate Inspection: `inspect_response`

`inspect_response` is a convenience function that allows dropping into a shell from a running spider [scrapy/shell.py:211-217]().

### Implementation
[scrapy/shell.py:211-217]()

```python
def inspect_response(response: Response, spider: Spider) -> None:
    """Open a shell to inspect the given response"""
    from scrapy.shell import Shell
    shell = Shell(spider.crawler)
    shell.start(response=response, spider=spider)
```

### Threading Constraints
When using `inspect_response`, the shell runs on the **same thread** as the Twisted reactor (the Scrapy engine thread) or the asyncio event loop. Consequently:
- `self._inthread` will be `False` [scrapy/shell.py:107-114]().
- The `fetch` function is **not** available in the shell namespace because calling it would block the thread that the reactor/event loop needs to process the fetch, resulting in a deadlock [scrapy/shell.py:200-201]().

**Sources:** [scrapy/shell.py:107-114](), [scrapy/shell.py:200-201](), [scrapy/shell.py:211-217]()

---

## Configuration and Backend Selection

The shell's interactive backend is determined during the `Shell.start()` call [scrapy/shell.py:165-176]().

### Selection Logic
1. **Environment**: Checks `SCRAPY_PYTHON_SHELL` via `os.environ.get` [scrapy/shell.py:163]().
2. **Config File**: Detects interactive shell setting in `scrapy.cfg` under `[settings] shell = ...` [scrapy/shell.py:166-168](). This uses `get_config()` to read configuration from various locations [scrapy/utils.conf:29]().
3. **Defaults**: Falls back to the order defined in `DEFAULT_PYTHON_SHELLS` (typically IPython -> bpython -> python) [scrapy/shell.py:170](). The `start_python_console` utility is used to find the first available shell [scrapy/shell.py:171-173]().

### Internal Settings Overrides
The shell command forces specific settings to ensure interactivity [scrapy/commands/shell.py:28-32]():
- `DUPEFILTER_CLASS`: `scrapy.dupefilters.BaseDupeFilter` (allows re-fetching URLs) [scrapy/commands/shell.py:29]().
- `LOGSTATS_INTERVAL`: `0` (disables periodic stat logging to keep the console clean) [scrapy/commands/shell.py:30-31]().
- `TELNETCONSOLE_ENABLED`: `False` (disables the Telnet console to avoid conflicts or unnecessary resource usage) [scrapy/commands/shell.py:31]().
- `REMOTE_CONTROL_ENABLED`: `False` (disables remote control) [scrapy/commands/shell.py:32]().

**Sources:** [scrapy/shell.py:163-173](), [scrapy/commands/shell.py:28-32](), [scrapy/utils.conf:29]()

---

# Page: Project Generation

# Project Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extras/scrapy_bash_completion](extras/scrapy_bash_completion)
- [extras/scrapy_zsh_completion](extras/scrapy_zsh_completion)
- [scrapy/templates/project/module/items.py.tmpl](scrapy/templates/project/module/items.py.tmpl)
- [scrapy/templates/project/module/middlewares.py.tmpl](scrapy/templates/project/module/middlewares.py.tmpl)
- [scrapy/templates/project/module/pipelines.py.tmpl](scrapy/templates/project/module/pipelines.py.tmpl)
- [scrapy/templates/project/module/settings.py.tmpl](scrapy/templates/project/module/settings.py.tmpl)
- [scrapy/templates/project/scrapy.cfg](scrapy/templates/project/scrapy.cfg)
- [scrapy/templates/spiders/basic.tmpl](scrapy/templates/spiders/basic.tmpl)
- [scrapy/templates/spiders/crawl.tmpl](scrapy/templates/spiders/crawl.tmpl)
- [scrapy/templates/spiders/csvfeed.tmpl](scrapy/templates/spiders/csvfeed.tmpl)
- [scrapy/templates/spiders/xmlfeed.tmpl](scrapy/templates/spiders/xmlfeed.tmpl)
- [scrapy/utils/display.py](scrapy/utils/display.py)
- [scrapy/utils/ftp.py](scrapy/utils/ftp.py)
- [scrapy/utils/ossignal.py](scrapy/utils/ossignal.py)
- [scrapy/utils/template.py](scrapy/utils/template.py)
- [tests/test_utils_display.py](tests/test_utils_display.py)
- [tests/test_utils_ossignal.py](tests/test_utils_ossignal.py)
- [tests/test_utils_template.py](tests/test_utils_template.py)

</details>



## Purpose and Scope

This document covers Scrapy's project scaffolding system, which provides automated creation of project structures and spider files through the `startproject` and `genspider` commands. It details the implementation of these commands, the template system they utilize, and how they interact with the file system and project settings.

## Overview

Scrapy provides two primary commands for code generation. These commands leverage the `ScrapyCommand` base class [scrapy/commands/__init__.py:29-32]() but are unique in that they do not require a running `CrawlerProcess` to perform their primary tasks.

| Command | Purpose | Requires Project | `requires_crawler_process` |
|---------|---------|-----------------|----------------------------|
| `startproject` | Creates a new Scrapy project with directory structure and configuration files | No [scrapy/commands/startproject.py:36-36]() | `False` [scrapy/commands/startproject.py:36-36]() |
| `genspider` | Generates a new spider file from a template within a project | Yes (or standalone mode) [scrapy/commands/genspider.py:47-47]() | `False` [scrapy/commands/genspider.py:47-47]() |

Both commands use a template-based approach with variable substitution to generate customized code files via `render_templatefile` [scrapy/utils/template.py:19-20]().

Sources: [scrapy/commands/startproject.py:35-37](), [scrapy/commands/genspider.py:46-48](), [scrapy/cmdline.py:206-214](), [scrapy/utils/template.py:19-20]()

## Command: startproject

The `startproject` command creates a complete Scrapy project structure with configuration files and a Python package structure.

### Syntax

```bash
scrapy startproject <project_name> [project_dir]
```

- `project_name`: Name of the project (must be a valid Python identifier).
- `project_dir`: Optional directory path (defaults to current directory with project name).

Sources: [scrapy/commands/startproject.py:39-40](), [scrapy/commands/startproject.py:92-99]()

### Project Structure

The command creates the following directory structure by copying from the `templates/project` directory:

```
project_name/
├── scrapy.cfg                 # Deploy configuration [scrapy/templates/project/scrapy.cfg:1-11]()
└── project_name/              # Python package (renamed from 'module') [scrapy/commands/startproject.py:110-110]()
    ├── __init__.py
    ├── items.py               # Item definitions (rendered) [scrapy/templates/project/module/items.py.tmpl:1-13]()
    ├── middlewares.py         # Middleware definitions (rendered) [scrapy/templates/project/module/middlewares.py.tmpl:1-100]()
    ├── pipelines.py           # Pipeline definitions (rendered) [scrapy/templates/project/module/pipelines.py.tmpl:1-13]()
    ├── settings.py            # Project settings (rendered) [scrapy/templates/project/module/settings.py.tmpl:1-87]()
    └── spiders/               # Spider directory
        └── __init__.py
```

Sources: [scrapy/commands/startproject.py:19-25](), [scrapy/commands/startproject.py:110-110](), [scrapy/templates/project/scrapy.cfg:1-11](), [scrapy/templates/project/module/items.py.tmpl:1-13](), [scrapy/templates/project/module/middlewares.py.tmpl:1-100](), [scrapy/templates/project/module/pipelines.py.tmpl:1-13](), [scrapy/templates/project/module/settings.py.tmpl:1-87]()

### Implementation Flow

```mermaid
graph TD
    Start["Command.run()"] --> Validate["_is_valid_name()<br/>Check project_name"]
    Validate --> CheckExists["Check if scrapy.cfg<br/>exists in project_dir"]
    CheckExists --> Copy["_copytree()<br/>Copy templates/project"]
    Copy --> Rename["move('module', project_name)"]
    Rename --> Render["render_templatefile()<br/>for TEMPLATES_TO_RENDER"]
    Render --> Output["Print success message"]
    
    Validate -->|Invalid| Error1["exitcode = 1<br/>Return"]
    CheckExists -->|Exists| Error2["exitcode = 1<br/>Print Error"]
```

**Diagram: startproject Command Flow**

Sources: [scrapy/commands/startproject.py:92-131]()

### Template Rendering

The command renders specific files with variable substitution using `render_templatefile` [scrapy/utils/template.py:19-20]():

```python
TEMPLATES_TO_RENDER: tuple[tuple[str, ...], ...] = (
    ("scrapy.cfg",),
    ("${project_name}", "settings.py.tmpl"),
    ("${project_name}", "items.py.tmpl"),
    ("${project_name}", "pipelines.py.tmpl"),
    ("${project_name}", "middlewares.py.tmpl"),
)
```

Variables available during rendering:
- `project_name`: The project name provided by the user [scrapy/commands/startproject.py:121-121]().
- `ProjectName`: CamelCase version of the project name generated via `string_camelcase` [scrapy/commands/startproject.py:122-122]().

Sources: [scrapy/commands/startproject.py:19-25](), [scrapy/commands/startproject.py:111-123](), [scrapy/utils/template.py:19-20]()

### Name Validation

Project names must satisfy requirements checked in `_is_valid_name`:

1. **Regex Match**: Must match `^[_a-zA-Z]\w*$` (starts with a letter/underscore, followed by word characters) [scrapy/commands/startproject.py:50-50]().
2. **Module Conflict**: Uses `importlib.util.find_spec` to ensure the name doesn't conflict with an existing Python module [scrapy/commands/startproject.py:46-48]().

Sources: [scrapy/commands/startproject.py:45-59]()

## Command: genspider

The `genspider` command generates spider files from templates. It can be run inside a project or as a standalone command.

### Syntax

```bash
scrapy genspider [options] <name> <domain>
```

Key options:
- `-l, --list`: List available templates in the template directory [scrapy/commands/genspider.py:60-64]().
- `-t, --template`: Specify template (default: `basic`) [scrapy/commands/genspider.py:81-85]().
- `-d, --dump`: Output template contents to stdout [scrapy/commands/genspider.py:73-78]().
- `--force`: Overwrite existing spider file [scrapy/commands/genspider.py:87-91]().

Sources: [scrapy/commands/genspider.py:56-92]()

### Spider Generation Workflow

```mermaid
graph TD
    Start["Command.run()"] --> CheckFlags{"Flags?"}
    CheckFlags -->|"--list"| List["_list_templates()"]
    CheckFlags -->|"--dump"| Dump["_find_template() + read_text()"]
    CheckFlags -->|Normal| Sanitize["sanitize_module_name(name)<br/>verify_url_scheme(url)"]
    Sanitize --> CheckBot["Check BOT_NAME != module"]
    CheckBot --> CheckExists["_spider_exists(name)"]
    CheckExists -->|Force or New| FindTmpl["_find_template(opts.template)"]
    FindTmpl --> Gen["_genspider()"]
    Gen --> Render["shutil.copyfile()<br/>render_templatefile()"]
```

**Diagram: genspider Command Flow**

Sources: [scrapy/commands/genspider.py:93-124]()

### URL and Module Processing

The command performs several sanitization steps:
- **`verify_url_scheme`**: Inserts `https://` if no scheme is found in the provided domain/URL [scrapy/commands/genspider.py:38-43]().
- **`extract_domain`**: Uses `urllib.parse.urlparse` to extract the `netloc` [scrapy/commands/genspider.py:33-35]().
- **`sanitize_module_name`**: Replaces dashes and dots with underscores and ensures it starts with a letter [scrapy/commands/genspider.py:22-30]().

Sources: [scrapy/commands/genspider.py:22-43](), [scrapy/commands/genspider.py:107-109]()

### Spider Templates

Templates are stored as `.tmpl` files (e.g., `basic.tmpl` [scrapy/templates/spiders/basic.tmpl:1-10](), `crawl.tmpl` [scrapy/templates/spiders/crawl.tmpl:1-18](), `csvfeed.tmpl` [scrapy/templates/spiders/csvfeed.tmpl:1-20](), `xmlfeed.tmpl` [scrapy/templates/spiders/xmlfeed.tmpl:1-16]()). When generating, Scrapy populates a dictionary of variables via `_generate_template_variables`:

| Variable | Value Source |
|----------|--------------|
| `project_name` | `self.settings.get("BOT_NAME")` [scrapy/commands/genspider.py:135-135]() |
| `ProjectName` | `string_camelcase(BOT_NAME)` [scrapy/commands/genspider.py:136-136]() |
| `module` | Sanitized spider name [scrapy/commands/genspider.py:137-137]() |
| `name` | Original spider name [scrapy/commands/genspider.py:138-138]() |
| `url` | Provided URL/domain [scrapy/commands/genspider.py:139-139]() |
| `domain` | Extracted domain from URL [scrapy/commands/genspider.py:140-140]() |
| `classname` | CamelCase `module` + "Spider" [scrapy/commands/genspider.py:141-141]() |

Sources: [scrapy/commands/genspider.py:125-142](), [scrapy/templates/spiders/basic.tmpl:1-10](), [scrapy/templates/spiders/crawl.tmpl:1-18](), [scrapy/templates/spiders/csvfeed.tmpl:1-20](), [scrapy/templates/spiders/xmlfeed.tmpl:1-16]()

## Template System Architecture

The generation system relies on a central template directory and utility functions for rendering.

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageConcepts" ["Natural Language Concepts"]
        T1["Project Template"]
        T2["Spider Template"]
        V1["Variable Substitution"]
    end

    subgraph "CodeEntities" ["Code Entities"]
        C1["scrapy/templates/project/"]
        C2["scrapy/templates/spiders/"]
        C3["scrapy.utils.template.render_templatefile"]
        C4["Command.templates_dir"]
    end

    T1 --> C1
    T2 --> C2
    V1 --> C3
    C4 --> C1
    C4 --> C2
```

**Diagram: Template System Mapping**

### Template Location Resolution

The `templates_dir` property determines where Scrapy looks for files. It defaults to the `scrapy` installation path but can be overridden by the `TEMPLATES_DIR` setting [scrapy/commands/startproject.py:133-141]().

```python
# In startproject.py
@property
def templates_dir(self) -> str:
    assert self.settings is not None
    return str(
        Path(
            self.settings["TEMPLATES_DIR"] or Path(scrapy.__path__[0], "templates"),
            "project",
        )
    )
```

Sources: [scrapy/commands/startproject.py:133-141](), [scrapy/commands/genspider.py:173-181]()

## File Operations and Permissions

Project generation requires careful handling of file system permissions to ensure generated projects are usable.

### Custom Copy Implementation

`startproject` implements a custom `_copytree` method [scrapy/commands/startproject.py:61-89]() instead of using `shutil.copytree` to avoid directory creation conflicts and to manage permissions. It uses `ignore_patterns` to skip version control and cache files (`*.pyc`, `__pycache__`, `.svn`) [scrapy/commands/startproject.py:27-27]().

Sources: [scrapy/commands/startproject.py:27-27](), [scrapy/commands/startproject.py:61-91]()

### Permission Management

The utility `_make_writable` is used to ensure that copied files have the `S_IWUSR` (Owner Write) permission enabled, regardless of the template's original permissions [scrapy/commands/startproject.py:30-32]().

```python
def _make_writable(path: Path) -> None:
    current_permissions = path.stat().st_mode
    path.chmod(current_permissions | OWNER_WRITE_PERMISSION)
```

Sources: [scrapy/commands/startproject.py:8-8](), [scrapy/commands/startproject.py:30-32]()

## Integration with Settings

Generated projects come with a default `settings.py` rendered from `scrapy/templates/project/module/settings.py.tmpl`.

Key settings initialized during generation:
- **`BOT_NAME`**: Set to the project name [scrapy/templates/project/module/settings.py.tmpl:10-10]().
- **`SPIDER_MODULES`**: Points to `[project_name].spiders` [scrapy/templates/project/module/settings.py.tmpl:12-12]().
- **`NEWSPIDER_MODULE`**: Points to `[project_name].spiders` (used by `genspider` to know where to save new files) [scrapy/templates/project/module/settings.py.tmpl:13-13]().
- **`ROBOTSTXT_OBEY`**: Defaulted to `True` [scrapy/templates/project/module/settings.py.tmpl:22-22]().

Sources: [scrapy/templates/project/module/settings.py.tmpl:10-22](), [scrapy/commands/genspider.py:155-162]()

## Shell Completion Helpers

Scrapy provides shell completion scripts to enhance the command-line experience for `bash` and `zsh` users. These scripts are located in the `extras/` directory.

### Bash Completion

The `scrapy_bash_completion` script [extras/scrapy_bash_completion:1-20]() provides basic completion for Scrapy commands and spider names within a project.

```bash
# bash completion for the Scrapy command-line tool

_scrapy_completion() {
    local cmd cur commands spiders
    cmd=${COMP_WORDS[1]}
    cur=${COMP_WORDS[2]}
    case "$cmd" in
        crawl|edit|check)
            spiders=$(scrapy list 2>/dev/null) || spiders=""
            COMPREPLY=(${COMPREPLY[@]:-} $(compgen -W "$spiders" -- "$cur"))
        ;;
        *)
            if [ $COMP_CWORD -eq 1 ]; then
                commands="check crawl edit fetch genspider list parse runspider settings shell startproject version view"
                COMPREPLY=(${COMPREPLY[@]:-} $(compgen -W "$commands" -- "$cmd"))
            fi
        ;;
    esac
}
complete -F _scrapy_completion -o default scrapy
```

This script dynamically lists available spiders for commands like `crawl`, `edit`, and `check` by executing `scrapy list` [extras/scrapy_bash_completion:9-9](). For other commands, it provides a static list of available Scrapy commands [extras/scrapy_bash_completion:14-14]().

Sources: [extras/scrapy_bash_completion:1-20]()

### Zsh Completion

Scrapy also maintains Zsh completion utilities, providing context-sensitive autocompletions for global arguments, command options, and dynamic spider names. The `_scrapy()` function [extras/scrapy_zsh_completion:2-138]() is the main entry point, dispatching to `_scrapy_cmds()` [extras/scrapy_zsh_completion:140-164]() for command suggestions and `_scrapy_glb_opts()` [extras/scrapy_zsh_completion:166-180]() for global options. Specific command options are handled within the `case $words[1]` block [extras/scrapy_zsh_completion:16-134]().

```mermaid
graph TD
    A[Zsh Completion Script] --> B{Command Context}
    B -->|genspider| C1[Suggests --list, --template, --dump, --force]
    B -->|fetch| C2[Suggests --headers, --no-redirect, --spider]
    B -->|startproject| C3[Suggests project name and directory]
    B -->|crawl, edit, check| C4[Dynamically lists spiders via _scrapy_spiders]
    B -->|All Commands| C5[Suggests global options: --help, --logfile, --loglevel, --set]
    C4 --> D[scrapy list command]
```

**Diagram: Zsh Completion Logic**

Sources: [extras/scrapy_zsh_completion:2-138](), [extras/scrapy_zsh_completion:16-134](), [extras/scrapy_zsh_completion:140-164](), [extras/scrapy_zsh_completion:166-180]()

## Testing Project Generation

The codebase includes integration tests in `tests/test_commands.py` that simulate CLI calls to verify the integrity of the generation process.

These tests ensure that:
1. `startproject` creates the expected file structure via `TestProjectBase` [tests/test_utils_template.py:11-28]().
2. The CLI correctly parses options like `-s` for settings and `-a` for spider arguments.
3. Help formatters correctly render command usage and options.

Sources: [tests/test_utils_template.py:11-28]()

---

# Page: Extensions

# Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/middleware.py](scrapy/middleware.py)
- [scrapy/utils/misc.py](scrapy/utils/misc.py)
- [tests/test_middleware.py](tests/test_middleware.py)
- [tests/test_utils_misc/__init__.py](tests/test_utils_misc/__init__.py)

</details>



Scrapy’s extension system provides a mechanism for adding custom, high-level functionality to the framework [docs/topics/extensions.rst:7-13](). Unlike Downloader Middlewares or Item Pipelines, which have well-defined roles within the request-response cycle or item processing pipeline, **extensions** act as wildcard components [docs/topics/extensions.rst:10-13](). They typically hook into Scrapy's lifecycle signals to perform tasks such as resource monitoring, statistics collection, state management, or custom console servers.

- For details on `ExtensionManager`, the `from_crawler` pattern, signal binding, and extension lifecycles, see [Extension System](#11.1).
- For a comprehensive reference of built-in extensions (including `CoreStats`, `LogStats`, `SpiderState`, `MemoryUsage`, `AutoThrottle`, `CloseSpider`, and debug tools), see [Built-in Extensions](#11.2).

---

## Extension System Overview

Extensions are loaded at startup by the `Crawler` through the `ExtensionManager` [docs/topics/extensions.rst:15-19](), [scrapy/extension.py:18-25](). Each enabled extension is instantiated once per spider run, receiving a reference to the `Crawler` object [docs/topics/extensions.rst:18-19]().

**Key Concepts:**
- **Activation**: Enabled via the `EXTENSIONS` setting, which is a dictionary mapping extension import paths to numeric priorities [docs/topics/extensions.rst:21-29](), [scrapy/settings/default_settings.py:84-86]().
- **Base Defaults**: Scrapy provides a set of core extensions defined in `EXTENSIONS_BASE`, which are merged with project-level settings [docs/topics/extensions.rst:31-37](), [scrapy/settings/default_settings.py:85-86]().
- **Conditional Initialization**: Extensions can inspect settings inside their `from_crawler` constructor and raise `scrapy.exceptions.NotConfigured` to be disabled gracefully [docs/topics/extensions.rst:78-83](). The `from_crawler` method is a common pattern for components that need access to the `Crawler` instance for initialization [scrapy/utils/misc.py:148-198]().

Sources: [docs/topics/extensions.rst:7-37](), [scrapy/extension.py:18-25](), [scrapy/settings/default_settings.py:84-86](), [scrapy/utils/misc.py:148-198]()

---

## Extension Architecture

The following diagram illustrates how the `Crawler` orchestrates the `ExtensionManager` to load settings, instantiate extensions, and connect them to the `SignalManager`.

**Diagram: Extension system architecture and code entities**

```mermaid
graph TB
    subgraph "Crawler_Core"
        Crawler["Crawler"]
        ExtMgr["ExtensionManager<br/>scrapy.extension.ExtensionManager"]
        SignalMgr["SignalManager"]
    end
    
    subgraph "Configuration_Entities"
        Settings["Settings"]
        ExtBase["EXTENSIONS_BASE<br/>scrapy/settings/default_settings.py"]
        ExtUser["EXTENSIONS<br/>project/settings.py"]
    end
    
    subgraph "Extension_Registry"
        LogStats["LogStats<br/>scrapy.extensions.logstats.LogStats"]
        CoreStats["CoreStats<br/>scrapy.extensions.corestats.CoreStats"]
        MemUsage["MemoryUsage<br/>scrapy.extensions.memusage.MemoryUsage"]
        SpiderState["SpiderState<br/>scrapy.extensions.spiderstate.SpiderState"]
        Telnet["TelnetConsole<br/>scrapy.extensions.telnet.TelnetConsole"]
    end
    
    Crawler --> Settings
    Crawler --> ExtMgr
    Crawler --> SignalMgr
    
    ExtMgr -- "reads" --> Settings
    Settings --> ExtBase
    Settings --> ExtUser
    
    ExtMgr -- "instantiates via build_from_crawler()" --> LogStats
    ExtMgr -- "instantiates via build_from_crawler()" --> CoreStats
    ExtMgr -- "instantiates via build_from_crawler()" --> MemUsage
    ExtMgr -- "instantiates via build_from_crawler()" --> SpiderState
    ExtMgr -- "instantiates via build_from_crawler()" --> Telnet
    
    LogStats -- "connects to" --> SignalMgr
    CoreStats -- "connects to" --> SignalMgr
    MemUsage -- "connects to" --> SignalMgr
    SpiderState -- "connects to" --> SignalMgr
    Telnet -- "connects to" --> SignalMgr
```

Sources: [docs/topics/extensions.rst:15-37](), [scrapy/extension.py:18-25](), [scrapy/settings/default_settings.py:84-86](), [scrapy/utils/misc.py:148-198]()

---

## Extension Lifecycle and Signal Hooks

Extensions do not intercept request or item flows directly; instead, they observe engine events by connecting to signals via the `Crawler`'s `SignalManager` [docs/topics/extensions.rst:44-47]().

**Diagram: Extension initialization sequence**

```mermaid
sequenceDiagram
    participant C as Crawler
    participant M as ExtensionManager
    participant E as Extension Class
    participant S as SignalManager
    
    C->>M: load extensions
    M->>E: from_crawler(crawler)
    Note over E: Check configuration & raise NotConfigured if needed [docs/topics/extensions.rst:79-83]()
    E->>S: connect(ext.spider_opened, signal=signals.spider_opened) [docs/topics/extensions.rst:92]()
    E->>S: connect(ext.spider_closed, signal=signals.spider_closed) [docs/topics/extensions.rst:93]()
    E->>S: connect(ext.item_scraped, signal=signals.item_scraped) [docs/topics/extensions.rst:94]()
    E-->>M: return instance (ext) [docs/topics/extensions.rst:97]()
    M-->>C: extensions initialized
```

### Common Lifecycle Interactions
- **Spider Opening**: Triggered by `signals.spider_opened`, allowing extensions to initialize tracking state or logs [docs/topics/extensions.rst:92](), [docs/topics/extensions.rst:99-101]().
- **Item Scraped**: Triggered by `signals.item_scraped`, enabling progress counters or batch monitoring [docs/topics/extensions.rst:94](), [docs/topics/extensions.rst:105-108]().
- **Spider Closing**: Triggered by `signals.spider_closed`, used for resource teardown, persisting state, or emitting summary logs [docs/topics/extensions.rst:93](), [docs/topics/extensions.rst:102-104]().

For detailed documentation on building custom extensions and reference guides for built-in classes, see [Extension System](#11.1) and [Built-in Extensions](#11.2).

Sources: [docs/topics/extensions.rst:78-110]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/extension.py](scrapy/extension.py)
- [scrapy/interfaces.py](scrapy/interfaces.py)
- [scrapy/middleware.py](scrapy/middleware.py)
- [scrapy/pipelines/__init__.py](scrapy/pipelines/__init__.py)
- [scrapy/utils/misc.py](scrapy/utils/misc.py)
- [tests/test_middleware.py](tests/test_middleware.py)
- [tests/test_pipelines.py](tests/test_pipelines.py)
- [tests/test_request_attribute_binding.py](tests/test_request_attribute_binding.py)
- [tests/test_request_cb_kwargs.py](tests/test_request_cb_kwargs.py)
- [tests/test_signals.py](tests/test_signals.py)
- [tests/test_utils_misc/__init__.py](tests/test_utils_misc/__init__.py)

</details>





## Purpose and Scope

The extension system in Scrapy provides a mechanism for adding custom functionality that does not fit the specific roles of other component types like spiders, middlewares, or pipelines. Extensions serve as "wildcard" components that hook into various parts of the crawling lifecycle primarily through the signal system. They are managed by the `ExtensionManager` (`scrapy.extension.ExtensionManager` [scrapy/extension.py:18-25]()) and are initialized during the crawler setup phase.

The system is designed to be plug-and-play, allowing developers to enable or disable features via settings without modifying the core engine or spider logic.

Sources: [scrapy/extension.py:1-25](), [scrapy/middleware.py:35-115]()

---

## Architecture Overview

The extension system bridges high-level architectural concepts with concrete Python classes. The `Crawler` orchestrates the setup, creating an instance of `ExtensionManager` which queries the `Settings` object and instantiates registered extension classes. These extensions bind to events emitted by the `SignalManager`.

### Extension System Component Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    CrawlerConcept["Crawler Instance"]
    ExtensionManagerConcept["Extension Manager"]
    SignalManagerConcept["Signal Bus"]
    SettingsConcept["Configuration Settings"]
    end

    subgraph "CodeEntitySpace"
    Crawler["scrapy.crawler.Crawler"]
    ExtMgr["scrapy.extension.ExtensionManager"]
    SignalMgr["scrapy.signalmanager.SignalManager"]
    Settings["scrapy.settings.Settings"]
    ExtClass["Extension Classes"]
    end

    CrawlerConcept --- Crawler
    ExtensionManagerConcept --- ExtMgr
    SignalManagerConcept --- SignalMgr
    SettingsConcept --- Settings

    Crawler -->|"creates"| ExtMgr
    Crawler -->|"creates"| SignalMgr
    Settings -->|"configures"| ExtMgr
    ExtMgr -->|"loads_and_instantiates"| ExtClass
    ExtClass -.->|"connects_to"| SignalMgr
```
Sources: [scrapy/extension.py:18-25](), [scrapy/middleware.py:88-115]()

---

## Extension Manager

The `ExtensionManager` is responsible for loading and managing extension components. It inherits from `MiddlewareManager` (`scrapy.middleware.MiddlewareManager` [scrapy/middleware.py:35]()) and implements specific logic to process the `EXTENSIONS` setting.

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| Manager Class | `scrapy.extension.ExtensionManager` | Manages enabled extensions by subclassing `MiddlewareManager` [scrapy/extension.py:18](). |
| Settings Key | `EXTENSIONS` | Setting used to define enabled extensions and their execution priorities [scrapy/extension.py:24](). |
| Component Loader | `scrapy.utils.misc.build_from_crawler` | Instantiates extensions, prioritizing the `from_crawler` method [scrapy/utils/misc.py:189](). |

The manager is initialized during the `Crawler` setup by retrieving component lists through `_get_mwlist_from_settings`:

```python
class ExtensionManager(MiddlewareManager):
    component_name = "extension"

    @classmethod
    def _get_mwlist_from_settings(cls, settings: Settings) -> list[Any]:
        return build_component_list(
            settings.get_component_priority_dict_with_base("EXTENSIONS")
        )
```
Sources: [scrapy/extension.py:18-25](), [scrapy/middleware.py:88-115]()

---

## Extension Component Interface and Signal Connections

Extensions are Python classes that implement initialization hooks and connect to Scrapy's signal infrastructure.

| Method / Attribute | Code Entity | Purpose |
|-------------------|-------------|---------|
| Initialization | `from_crawler(cls, crawler)` | Standard class method receiving the `Crawler` instance for accessing settings and signals [scrapy/utils/misc.py:148-151](). |
| Signal Binding | `crawler.signals.connect(receiver, signal)` | Binds extension instance methods to engine lifecycle events [scrapy/signals.py:1-10](). |
| Conditional Loading | `scrapy.exceptions.NotConfigured` | Exception raised during `__init__` or `from_crawler` to gracefully disable the extension [scrapy/exceptions.py:10](). |

Sources: [scrapy/middleware.py:88-115](), [scrapy/exceptions.py:10](), [scrapy/utils/misc.py:148-151]()

---

## Extension Lifecycle and Signal Flow

Extensions participate in the crawl lifecycle by listening to signals dispatched by the `SignalManager`. 

### Extension Lifecycle and Signal Flow Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    InitState["Crawler Initialization"]
    LoadState["Extension Loading"]
    RuntimeState["Crawl Execution"]
    end

    subgraph "CodeEntitySpace"
    CrawlerCreate["scrapy.crawler.Crawler.__init__"]
    ExtMgrFromCrawler["scrapy.extension.ExtensionManager.from_crawler"]
    SignalConnect["scrapy.signalmanager.SignalManager.connect"]
    EngineStart["scrapy.core.engine.ExecutionEngine.start"]
    end

    InitState --- CrawlerCreate
    LoadState --- ExtMgrFromCrawler
    RuntimeState --- EngineStart

    CrawlerCreate -->|"invokes"| ExtMgrCreate["scrapy.extension.ExtensionManager"]
    ExtMgrCreate -->|"calls_from_crawler"| ExtMgrFromCrawler
    ExtMgrFromCrawler -->|"registers_handlers"| SignalConnect
    SignalConnect -->|"listens_to_signals"| EngineStart
```
Sources: [scrapy/extension.py:18-25](), [scrapy/middleware.py:88-115]()

---

## Extension vs. Other Components

Extensions differ from middlewares and pipelines because they do not operate inline on requests, responses, or items.

| Component Type | Base Class / Manager | Processing Model |
|----------------|----------------------|------------------|
| **Extension** | `scrapy.extension.ExtensionManager` [scrapy/extension.py:18]() | Event-driven via `SignalManager`. |
| **Item Pipeline** | `scrapy.pipelines.ItemPipelineManager` [scrapy/pipelines/__init__.py:48]() | Sequential item transformation (`process_item_async` [scrapy/pipelines/__init__.py:78]()) [scrapy/pipelines/__init__.py:40](). |
| **Spider Middleware** | `scrapy.middleware.MiddlewareManager` [scrapy/middleware.py:35]() | Input/output interception for spider callbacks. |
| **Downloader Middleware** | `scrapy.middleware.MiddlewareManager` [scrapy/middleware.py:35]() | Request/response interception before/after downloading. |

Sources: [scrapy/extension.py:18-25](), [scrapy/pipelines/__init__.py:31-48](), [scrapy/middleware.py:35](), [scrapy/pipelines/__init__.py:78]()

---

# Page: Built-in Extensions

# Built-in Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/autothrottle.rst](docs/topics/autothrottle.rst)
- [docs/topics/leaks.rst](docs/topics/leaks.rst)
- [docs/topics/optimize.rst](docs/topics/optimize.rst)
- [docs/topics/security.rst](docs/topics/security.rst)
- [docs/topics/telnetconsole.rst](docs/topics/telnetconsole.rst)
- [scrapy/extensions/closespider.py](scrapy/extensions/closespider.py)
- [scrapy/extensions/corestats.py](scrapy/extensions/corestats.py)
- [scrapy/extensions/debug.py](scrapy/extensions/debug.py)
- [scrapy/extensions/logstats.py](scrapy/extensions/logstats.py)
- [scrapy/extensions/memdebug.py](scrapy/extensions/memdebug.py)
- [scrapy/extensions/memusage.py](scrapy/extensions/memusage.py)
- [scrapy/extensions/periodic_log.py](scrapy/extensions/periodic_log.py)
- [scrapy/extensions/remote_control.py](scrapy/extensions/remote_control.py)
- [scrapy/extensions/statsmailer.py](scrapy/extensions/statsmailer.py)
- [scrapy/extensions/throttle.py](scrapy/extensions/throttle.py)
- [scrapy/mail.py](scrapy/mail.py)
- [scrapy/utils/engine.py](scrapy/utils/engine.py)
- [tests/CrawlerProcess/twisted_reactor_custom_settings.py](tests/CrawlerProcess/twisted_reactor_custom_settings.py)
- [tests/CrawlerProcess/twisted_reactor_custom_settings_same.py](tests/CrawlerProcess/twisted_reactor_custom_settings_same.py)
- [tests/test_extension_memusage.py](tests/test_extension_memusage.py)
- [tests/test_extension_periodic_log.py](tests/test_extension_periodic_log.py)
- [tests/test_extension_statsmailer.py](tests/test_extension_statsmailer.py)
- [tests/test_extension_throttle.py](tests/test_extension_throttle.py)
- [tests/test_logformatter.py](tests/test_logformatter.py)
- [tests/test_mail.py](tests/test_mail.py)
- [tests/test_pqueues.py](tests/test_pqueues.py)
- [tests/test_scheduler_base.py](tests/test_scheduler_base.py)
- [tests/utils/__init__.py](tests/utils/__init__.py)

</details>





## Purpose and Scope

This page documents the built-in extensions that ship with Scrapy. Extensions are pluggable components that provide functionality not specific to other component types like middlewares or pipelines. They connect to the Scrapy signal system to perform tasks at various points in the crawling lifecycle, such as monitoring memory, logging periodic stats, or closing spiders based on specific conditions. [scrapy/extensions/closespider.py:1-5](), [scrapy/extensions/memusage.py:1-5]()

For information about the extension system architecture and writing custom extensions, see the Extension System documentation.

---

## Extension Loading and Configuration

### Extension Priority System

Extensions are configured through settings that merge into a final priority dictionary. The `ExtensionManager` loads these components based on their integer priority values. Built-in extensions are typically defined in `EXTENSIONS_BASE`.

Title: Extension Loading and Code Entity Association
```mermaid
graph TB
    subgraph "Extension Loading Process"
        EXTS_BASE["EXTENSIONS_BASE<br/>(Internal Defaults)"]
        EXTS_USER["EXTENSIONS<br/>(settings.py)"]
        MERGE["Settings Merge"]
        PRIORITY["Priority-Based Loading"]
        INSTANCES["Extension Instances"]
        
        EXTS_BASE --> MERGE
        EXTS_USER --> MERGE
        MERGE --> PRIORITY
        PRIORITY --> INSTANCES
    end
    
    subgraph "Built-in Extensions (Code Entities)"
        CS["CoreStats<br/>scrapy.extensions.corestats.CoreStats"]
        MU["MemoryUsage<br/>scrapy.extensions.memusage.MemoryUsage"]
        CSP["CloseSpider<br/>scrapy.extensions.closespider.CloseSpider"]
        LS["LogStats<br/>scrapy.extensions.logstats.LogStats"]
        PL["PeriodicLog<br/>scrapy.extensions.periodic_log.PeriodicLog"]
        AT["AutoThrottle<br/>scrapy.extensions.throttle.AutoThrottle"]
        TC["TelnetConsole<br/>scrapy.extensions.telnet.TelnetConsole"]
        SS["SpiderState<br/>scrapy.extensions.spiderstate.SpiderState"]
    end
    
    INSTANCES -.-> CS
    INSTANCES -.-> MU
    INSTANCES -.-> CSP
    INSTANCES -.-> LS
    INSTANCES -.-> PL
    INSTANCES -.-> AT
    INSTANCES -.-> TC
    INSTANCES -.-> SS
```
Sources: [scrapy/extensions/memusage.py:37-69](), [scrapy/extensions/closespider.py:37-81](), [scrapy/extensions/throttle.py:22-40]()

### Built-in Extensions Catalog

| Extension | Class Path | Default State | Primary Purpose |
|-----------|------------|---------------|-----------------|
| `CoreStats` | `scrapy.extensions.corestats.CoreStats` | Enabled | Core statistics collection (start/finish time, etc.) |
| `MemoryUsage` | `scrapy.extensions.memusage.MemoryUsage` | Enabled (Unix) | Monitors memory and shuts down if limits exceeded |
| `CloseSpider` | `scrapy.extensions.closespider.CloseSpider` | Enabled | Closes spider based on item/page/error counts |
| `LogStats` | `scrapy.extensions.logstats.LogStats` | Enabled | Periodic logging of crawl/scrape rates |
| `PeriodicLog` | `scrapy.extensions.periodic_log.PeriodicLog` | Disabled | Advanced periodic logging of stats/deltas in JSON |
| `TelnetConsole`| `scrapy.extensions.telnet.TelnetConsole` | Enabled | Provides interactive console into the running process |
| `AutoThrottle` | `scrapy.extensions.throttle.AutoThrottle` | Disabled | Adaptive download delay adjustment |
| `SpiderState` | `scrapy.extensions.spiderstate.SpiderState` | Enabled | Persists spider state between runs via `JOBDIR` |
| `StatsMailer` | `scrapy.extensions.statsmailer.StatsMailer` | Disabled | (Deprecated) Emails stats on spider close |

Sources: [scrapy/extensions/memusage.py:37-45](), [scrapy/extensions/closespider.py:58-59](), [scrapy/extensions/statsmailer.py:26-31](), [scrapy/extensions/periodic_log.py:80-121]()

---

## Core Statistical Extensions

### CoreStats Extension
The `CoreStats` extension enables core statistics collection through the Scrapy stats collector. It records fundamental crawl metrics such as `start_time`, `finish_time`, `item_scraped_count`, `response_received_count`, and the `finish_reason`. [tests/test_stats.py:32-60]()

Sources: [tests/test_stats.py:32-60]()

### LogStats Extension
The `LogStats` class logs basic scraping stats (Requests per Minute, Items per Minute) periodically using `create_looping_call`.

**Configuration:**
- `LOGSTATS_INTERVAL`: Interval in seconds between log entries (default `60.0`). [scrapy/extensions/periodic_log.py:81-83]()

Sources: [scrapy/extensions/periodic_log.py:81-83]()

### PeriodicLog Extension
`PeriodicLog` (`scrapy.extensions.periodic_log.PeriodicLog`) provides more granular periodic logging compared to `LogStats`. It can log both the current state of stats and the "delta" (change) since the last log entry. [scrapy/extensions/periodic_log.py:29-40]()

**Key Features:**
- `PERIODIC_LOG_STATS`: If enabled, logs current stats values. [scrapy/extensions/periodic_log.py:164-170]()
- `PERIODIC_LOG_DELTA`: If enabled, logs the difference in numeric stats since the last interval. [scrapy/extensions/periodic_log.py:141-150]()
- Supports inclusion/exclusion filters via `include` and `exclude` keys in the settings dictionaries. [scrapy/extensions/periodic_log.py:172-183]()

Sources: [scrapy/extensions/periodic_log.py:29-187](), [tests/test_extension_periodic_log.py:104-170]()

---

## Spider Management Extensions

### CloseSpider Extension
`CloseSpider` (`scrapy.extensions.closespider.CloseSpider`) forces spiders to close when specific thresholds are reached. It monitors signals and calls `crawler.engine.close_spider_async`. [scrapy/extensions/closespider.py:147-148]()

**Closing Conditions (Settings):**
- `CLOSESPIDER_TIMEOUT`: Seconds after spider opened. [scrapy/extensions/closespider.py:48]()
- `CLOSESPIDER_ITEMCOUNT`: Total items scraped. [scrapy/extensions/closespider.py:49]()
- `CLOSESPIDER_PAGECOUNT`: Total responses received. [scrapy/extensions/closespider.py:50]()
- `CLOSESPIDER_ERRORCOUNT`: Total spider errors. [scrapy/extensions/closespider.py:51]()
- `CLOSESPIDER_TIMEOUT_NO_ITEM`: Closes if no items produced within X seconds. [scrapy/extensions/closespider.py:52]()

Sources: [scrapy/extensions/closespider.py:37-148]()

### SpiderState Extension
The `SpiderState` extension facilitates persisting the `spider.state` dictionary between job runs. It is active when the `JOBDIR` setting is configured. [scrapy/extensions/spiderstate.py:1-35]()

Sources: [scrapy/extensions/spiderstate.py:1-35]()

---

## Performance and Monitoring Extensions

### AutoThrottle Extension
`AutoThrottle` (`scrapy.extensions.throttle.AutoThrottle`) dynamically adjusts the `delay` of download slots based on response latency. It uses the `download_latency` key from `request.meta`. [scrapy/extensions/throttle.py:61-71](), [docs/topics/autothrottle.rst:75-78]()

**Algorithm Logic:**
1. Spiders start with `AUTOTHROTTLE_START_DELAY` (default `5.0`). [docs/topics/autothrottle.rst:59-60](), [docs/topics/autothrottle.rst:145]()
2. Calculates `target_delay = latency / N` where `N` is `AUTOTHROTTLE_TARGET_CONCURRENCY` (default `1.0`). [scrapy/extensions/throttle.py:108](), [docs/topics/autothrottle.rst:162]()
3. Sets `new_delay` as the average of previous download delay and target download delay: `(slot.delay + target_delay) / 2.0`. [scrapy/extensions/throttle.py:111]()
4. Respects `DOWNLOAD_DELAY` as a minimum and `AUTOTHROTTLE_MAX_DELAY` as a maximum. [scrapy/extensions/throttle.py:118](), [docs/topics/autothrottle.rst:67-68]()
5. Prevents delay decreases for non-200 responses to avoid aggressive crawling on error pages. [scrapy/extensions/throttle.py:124-125]()
6. Supports `meta["autothrottle_dont_adjust_delay"]` to ignore specific requests. [scrapy/extensions/throttle.py:69-71](), [docs/topics/autothrottle.rst:98-103]()

Sources: [scrapy/extensions/throttle.py:21-127](), [docs/topics/autothrottle.rst:54-162](), [tests/test_extension_throttle.py:180-209]()

### MemoryUsage Extension
Monitors process memory via the Unix `resource` module inside `scrapy.extensions.memusage.MemoryUsage`. It uses `create_looping_call` (or `AsyncioLoopingCall` for asyncio) to check usage at intervals. [scrapy/extensions/memusage.py:41-45](), [scrapy/extensions/memusage.py:82-95]()

Title: MemoryUsage Data Flow and Lifecycle
```mermaid
graph TD
    subgraph "MemoryUsage Monitoring Loop"
        START["MemoryUsage.engine_started"]
        UP["MemoryUsage.update"]
        CHK_L["MemoryUsage._check_limit"]
        CHK_W["MemoryUsage._check_warning"]
        GET_V["MemoryUsage.get_virtual_size"]
        RUSAGE["resource.getrusage"]
        SIGNAL["signals.memusage_warning_reached"]
        CLOSE["ExecutionEngine.close_spider_async"]
        
        START --> UP
        START --> CHK_L
        START --> CHK_W
        UP --> GET_V
        CHK_L --> GET_V
        CHK_W --> GET_V
        GET_V --> RUSAGE
        CHK_W -->|Exceeds Warning| SIGNAL
        CHK_L -->|Exceeds Limit| CLOSE
    end
```
Sources: [scrapy/extensions/memusage.py:37-154](), [scrapy/utils/asyncio.py:10-20]()

---

## Utility and Console Extensions

### Telnet Console
The `TelnetConsole` extension (`scrapy.extensions.telnet.TelnetConsole`) provides a Twisted-based telnet server to inspect and control a running Scrapy process. It listens on a port range defined by `TELNETCONSOLE_PORT`. [docs/topics/telnetconsole.rst:39-41](), [scrapy/extensions/telnet.py:65-81]()

**Default Variables Available:**
- `crawler`: The `Crawler` instance. [docs/topics/telnetconsole.rst:81]()
- `engine`: `Crawler.engine` attribute. [docs/topics/telnetconsole.rst:82]()
- `spider`: The active spider. [docs/topics/telnetconsole.rst:83]()
- `stats`: The `StatsCollector`. [docs/topics/telnetconsole.rst:85]()
- `est`: Prints a report of the engine status via `print_engine_status`. [docs/topics/telnetconsole.rst:86]()
- `p`: Shortcut to `pprint.pprint`. [docs/topics/telnetconsole.rst:88]()
- `prefs`: For memory debugging. [docs/topics/telnetconsole.rst:87]()

Sources: [docs/topics/telnetconsole.rst:39-120](), [scrapy/utils/engine.py:42-49](), [scrapy/extensions/telnet.py:65-148]()

### StatsMailer Extension (Deprecated)
`StatsMailer` (`scrapy.extensions.statsmailer.StatsMailer`) sends an email when a spider finishes scraping. It is deprecated and will be removed in a future release. [scrapy/extensions/statsmailer.py:26-31]()

**Key Functionality:**
- `spider_closed()`: Composes a summary of global and spider-specific stats and sends it via `MailSender`. [scrapy/extensions/statsmailer.py:50-56]()
- The `MailSender` class (`scrapy.mail.MailSender`) handles the actual email sending, supporting SMTP authentication, TLS/SSL, and attachments. [scrapy/mail.py:63-84](), [scrapy/mail.py:99-165]()

Sources: [scrapy/extensions/statsmailer.py:34-56](), [scrapy/mail.py:1-209](), [tests/test_mail.py:16-164]()

---

## Extension Signal Integration

Extensions connect to core signals to perform their logic:

| Signal | Extensions Using It | Purpose |
|--------|---------------------|---------|
| `spider_opened` | `CloseSpider`, `PeriodicLog`, `AutoThrottle` | Initialize timers or set initial state. [scrapy/extensions/closespider.py:68](), [scrapy/extensions/periodic_log.py:119](), [scrapy/extensions/throttle.py:36]() |
| `spider_closed` | `CloseSpider`, `PeriodicLog`, `StatsMailer` | Cancel pending timeout tasks or perform final logging. [scrapy/extensions/closespider.py:81](), [scrapy/extensions/periodic_log.py:120](), [scrapy/extensions/statsmailer.py:47]() |
| `item_scraped` | `CloseSpider` | Increment item counters for threshold checks. [scrapy/extensions/closespider.py:69-70]() |
| `response_received` | `CloseSpider` | Increment page counters. [scrapy/extensions/closespider.py:65-66]() |
| `response_downloaded` | `AutoThrottle` | Trigger delay adjustments based on latency. [scrapy/extensions/throttle.py:38-39]() |
| `engine_started` | `MemoryUsage`, `TelnetConsole` | Start monitoring loops or open listening ports. [scrapy/extensions/memusage.py:68](), [scrapy/extensions/telnet.py:67]() |
| `engine_stopped` | `MemoryUsage`, `TelnetConsole` | Stop monitoring tasks or close ports. [scrapy/extensions/memusage.py:69](), [scrapy/extensions/telnet.py:68]() |

Sources: [scrapy/extensions/closespider.py:63-81](), [scrapy/extensions/memusage.py:68-69](), [scrapy/extensions/telnet.py:66-68](), [scrapy/extensions/throttle.py:36-39](), [scrapy/extensions/periodic_log.py:119-120]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/_images/scrapy_architecture_02.png](docs/topics/_images/scrapy_architecture_02.png)
- [docs/topics/addons.rst](docs/topics/addons.rst)
- [docs/topics/architecture.rst](docs/topics/architecture.rst)
- [scrapy/addons.py](scrapy/addons.py)
- [tests/test_addons.py](tests/test_addons.py)

</details>



This page covers advanced Scrapy usage patterns, internal orchestration, and specialized mechanisms for monitoring and control. It serves as a high-level entry point for understanding how Scrapy handles complex execution environments and pluggable architectures.

For detailed treatment of individual subsystems, see the following child pages:

- [Concurrency and Performance](#12.1) — Explain concurrent request limits, AutoThrottle, connection pooling, download slots, and performance tuning.
- [Signal System](#12.2) — Document `SignalManager`, available signals, signal handlers, and `send_catch_log`.
- [Addon System](#12.3) — Explain the `AddonManager` and addon architecture for pluggable components.
- [Logging and Stats](#12.4) — Document logging configuration, `StatsCollector`, `LogFormatter`, memory leak debugging with `trackref`, and stats collection.
- [Utility Modules](#12.5) — Reference for utility modules: `scrapy.utils.python`, `iterators`, `defer`, `request`, `signal`, `url`, `misc`, `datatypes`, `curl`, `deprecate`, `display`, `boto`.

---

## Concurrency and Performance

Scrapy provides several mechanisms to control the concurrency and optimize the performance of your crawls. These include settings for concurrent requests, the AutoThrottle extension, and download slots.

### Concurrent Requests
The `CONCURRENT_REQUESTS` setting [scrapy/settings/default_settings.py:47]() defines the maximum number of concurrent requests that Scrapy will perform. Further control can be achieved with `CONCURRENT_REQUESTS_PER_DOMAIN` [scrapy/settings/default_settings.py:48]() and `CONCURRENT_REQUESTS_PER_IP`.

### AutoThrottle
The `AutoThrottle` extension [scrapy/settings/default_settings.py:233-237]() dynamically adjusts the download delay based on the load of the Scrapy server and the website being crawled. This helps to avoid overwhelming websites and improves crawl efficiency. Key settings include `AUTOTHROTTLE_ENABLED`, `AUTOTHROTTLE_START_DELAY`, `AUTOTHROTTLE_MAX_DELAY`, and `AUTOTHROTTLE_TARGET_CONCURRENCY`.

### Download Slots
Scrapy uses download slots to manage concurrency per domain or IP. Each slot tracks the number of active requests and the download delay for its associated target.

For details, see [Concurrency and Performance](#12.1).

Sources: [scrapy/settings/default_settings.py:47-48](), [scrapy/settings/default_settings.py:233-237]()

---

## Signal System

Scrapy's signal system allows components to communicate with each other through a publish-subscribe pattern. This enables a loosely coupled architecture where components can react to events without direct dependencies.

### SignalManager
The `SignalManager` [scrapy/signalmanager.py:1]() is responsible for connecting and emitting signals. It provides methods to connect handlers to specific signals and to send signals, optionally catching and logging exceptions raised by handlers.

### Available Signals
Scrapy defines a variety of built-in signals for events such as spider opened/closed, item scraped/dropped, request scheduled/downloaded, and more.

**Diagram: Signal Dispatch and Code Entities**

```mermaid
graph TD
    Engine["ExecutionEngine"] -->|emits| SM["SignalManager"]
    SM -->|dispatches| SH["SignalHandler"]
    SM -->|uses| SCL["send_catch_log"]

    style Engine fill:#fff,stroke:#333,stroke-width:2px
    style SM fill:#fff,stroke:#333,stroke-width:2px
    style SH fill:#fff,stroke:#333,stroke-width:2px
    style SCL fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [scrapy/signalmanager.py:1]()

For details, see [Signal System](#12.2).

---

## Addon System

The `AddonManager` [scrapy/addons.py:18]() facilitates a plug-and-play experience for managing middlewares, extensions, and pipelines [docs/topics/addons.rst:7-11](). Addons are a high-level way to bundle multiple Scrapy components or configuration changes.

### Addon Architecture
Addons are loaded at startup and can modify settings. They should do this with `"addon"` priority where possible [docs/topics/addons.rst:62-63](). The `ADDONS` setting [docs/topics/addons.rst:18-20]() is a dictionary where keys are addon class paths and values are their order. The `AddonManager.load_settings` method [scrapy/addons.py:25-55]() iterates through the `ADDONS` setting, loads each addon, and calls its `update_settings` method [scrapy/addons.py:39-40](). Addons can also implement `update_pre_crawler_settings` [scrapy/addons.py:58-72]() to modify settings before the `Crawler` instance is created. If an addon's `update_settings` method raises `NotConfigured` [scrapy/addons.py:42](), the addon will be skipped [docs/topics/addons.rst:78-80]().

**Diagram: Addon Settings Priority and Code Entities**

```mermaid
graph TD
    Cmd["Command-line settings"] --> Spider["Spider settings"]
    Spider --> Proj["Project settings (Settings)"]
    Proj --> Addon["Add-on settings (AddonManager.load_settings)"]
    Addon --> Def["Global default settings"]

    style Cmd fill:#fff,stroke:#333,stroke-width:2px
    style Spider fill:#fff,stroke:#333,stroke-width:2px
    style Proj fill:#fff,stroke:#333,stroke-width:2px
    style Addon fill:#fff,stroke:#333,stroke-width:2px
    style Def fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [docs/topics/addons.rst:7-11](), [docs/topics/addons.rst:18-20](), [docs/topics/addons.rst:62-63](), [docs/topics/addons.rst:78-80](), [scrapy/addons.py:18](), [scrapy/addons.py:25-55](), [scrapy/addons.py:39-40](), [scrapy/addons.py:42](), [scrapy/addons.py:58-72]()

For details, see [Addon System](#12.3).

---

## Logging and Stats

Scrapy provides a robust logging and statistics collection framework.

### Logging Configuration
Logging is highly configurable through settings like `LOG_LEVEL`, `LOG_FILE`, `LOG_FORMAT`, and `LOG_DATEFORMAT` [scrapy/settings/default_settings.py:141-146](). The `LOG_FORMATTER` setting allows for custom log formatting [scrapy/settings/default_settings.py:148](). Scrapy also provides a `LogFormatter` class for structured logging [scrapy/settings/default_settings.py:148]().

### StatsCollector
The `StatsCollector` (configured via `STATS_CLASS` [scrapy/settings/default_settings.py:213]()) provides an API for incrementing and setting values during a crawl. It collects various metrics such as `item_scraped_count`, `response_received_count`, and `elapsed_time_seconds` [docs/topics/extensions.rst:140-142]().

### Memory Leak Debugging
Memory leaks can be debugged using the `trackref` module and memory debugging extensions enabled via `MEMDEBUG_ENABLED` [scrapy/settings/default_settings.py:160]() to help identify uncollected objects and live references [docs/topics/extensions.rst:187-194]().

For details, see [Logging and Stats](#12.4).

Sources: [scrapy/settings/default_settings.py:141-148](), [scrapy/settings/default_settings.py:160](), [scrapy/settings/default_settings.py:213](), [docs/topics/extensions.rst:140-142](), [docs/topics/extensions.rst:187-194]()

---

## Utility Modules

Scrapy includes a variety of internal utility modules to handle common Python tasks, deferred execution, and signal management. These modules are located under `scrapy.utils`.

### Key Utility Modules
- **`scrapy.utils.python`**: Contains general Python utilities.
- **`scrapy.utils.iterators`**: Provides tools for working with iterators.
- **`scrapy.utils.defer`**: Offers helpers for Twisted's `Deferred` objects, including bridging to `asyncio` futures.
- **`scrapy.utils.request`**: Utilities for `Request` objects, such as fingerprinting.
- **`scrapy.utils.signal`**: Contains the `SignalManager` and related signal handling logic.
- **`scrapy.utils.url`**: Functions for URL manipulation and parsing.
- **`scrapy.utils.misc`**: A collection of miscellaneous helper functions.
- **`scrapy.utils.datatypes`**: Custom data structures used within Scrapy.
- **`scrapy.utils.curl`**: Tools for converting Scrapy requests to cURL commands.
- **`scrapy.utils.deprecate`**: Utilities for managing deprecations.
- **`scrapy.utils.display`**: Functions for displaying information.
- **`scrapy.utils.boto`**: Utilities for AWS S3 integration.

For details, see [Utility Modules](#12.5).

Sources: [docs/topics/downloader-middleware.rst:68-70](), [docs/topics/spider-middleware.rst:67-72]()

---

# Page: Concurrency and Performance

# Concurrency and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/autothrottle.rst](docs/topics/autothrottle.rst)
- [docs/topics/benchmarking.rst](docs/topics/benchmarking.rst)
- [extras/qps-bench-server.py](extras/qps-bench-server.py)
- [extras/qpsclient.py](extras/qpsclient.py)
- [scrapy/core/downloader/__init__.py](scrapy/core/downloader/__init__.py)
- [scrapy/core/downloader/contextfactory.py](scrapy/core/downloader/contextfactory.py)
- [scrapy/core/downloader/tls.py](scrapy/core/downloader/tls.py)
- [scrapy/extensions/throttle.py](scrapy/extensions/throttle.py)
- [scrapy/utils/_deps_compat.py](scrapy/utils/_deps_compat.py)
- [scrapy/utils/ssl.py](scrapy/utils/ssl.py)
- [tests/benchmarks/__init__.py](tests/benchmarks/__init__.py)
- [tests/benchmarks/conftest.py](tests/benchmarks/conftest.py)
- [tests/benchmarks/test_crawl.py](tests/benchmarks/test_crawl.py)
- [tests/mockserver/utils.py](tests/mockserver/utils.py)
- [tests/sample_data/books/book.html](tests/sample_data/books/book.html)
- [tests/sample_data/books/listing.html](tests/sample_data/books/listing.html)
- [tests/test_core_downloader.py](tests/test_core_downloader.py)
- [tests/test_downloaderslotssettings.py](tests/test_downloaderslotssettings.py)
- [tests/test_extension_throttle.py](tests/test_extension_throttle.py)

</details>



This page documents Scrapy's concurrency control and performance optimization systems. It covers the slot-based architecture, asynchronous execution flow, backpressure mechanisms, and configuration settings for tuning crawler performance, including the AutoThrottle extension.

Scrapy's performance model relies on non-blocking I/O and a multi-tiered concurrency control system managed by the `ExecutionEngine`.

---

## Architecture Overview

Scrapy implements a tiered concurrency control system with distinct slot mechanisms at each level to manage requests, downloads, and item processing.

### Concurrency Control Layers

Title: Concurrency Control Layers and Code Entities
```mermaid
graph TB
    subgraph "Execution Engine (Global)"
        Engine["ExecutionEngine"]
        GlobalLimit["CONCURRENT_REQUESTS<br/>Total active requests"]
    end
    
    subgraph "Downloader (Network Level)"
        Downloader["Downloader [scrapy/core/downloader/__init__.py]"]
        DomainSlots["Downloader.slots<br/>dict[str, Slot]"]
        DSlot1["Slot [scrapy/core/downloader/__init__.py]<br/>concurrency=8<br/>delay=0.5s"]
    end
    
    subgraph "Scraper (Processing Level)"
        Scraper["Scraper [scrapy/core/scraper.py]"]
        ScraperSlot["Slot [scrapy/core/scraper.py]<br/>max_active_size=5MB<br/>CONCURRENT_ITEMS"]
    end
    
    Engine --> Downloader
    Engine --> Scraper
    Downloader --> DomainSlots
    DomainSlots --> DSlot1
    Scraper --> ScraperSlot
    
    GlobalLimit -.limits.-> Downloader
```

| Level | Component | Purpose | Key Attribute/Setting |
|-------|-----------|---------|---------------|
| **Global** | `Downloader` | Total concurrent requests across all domains | `CONCURRENT_REQUESTS` |
| **Network** | `Downloader.Slot` | Domain or IP-specific limits and delays | `CONCURRENT_REQUESTS_PER_DOMAIN` |
| **Processing** | `Scraper.Slot` | Memory usage and item pipeline concurrency | `CONCURRENT_ITEMS`, `SCRAPER_SLOT_MAX_ACTIVE_SIZE` |

Sources: [scrapy/core/downloader/__init__.py:47-51](), [docs/topics/autothrottle.rst:129-175]()

---

## Download Slot System

The `Downloader` uses `Slot` objects to isolate concurrency control. Every request is assigned a slot key (usually the hostname) and mapped to a specific `Slot` instance [scrapy/core/downloader/__init__.py:47-51]().

### Slot Identification and Creation

The `_get_slot` method determines how requests are grouped into slots. If `CONCURRENT_REQUESTS_PER_IP` is set, Scrapy uses the IP address from the DNS cache as the key. Users can also manually override the slot by setting `download_slot` in the request `meta`.

```python
def _get_slot(self, request: Request, spider: Spider | None = None) -> tuple[str, Slot]:
    key = self.get_slot_key(request)
    if key not in self.slots:
        slot_settings = self.per_slot_settings.get(key, {})
        conc = slot_settings.get("concurrency", self.ip_concurrency or self.domain_concurrency)
        delay = slot_settings.get("delay", self._delay)
        jitter = _slot_jitter(slot_settings, self._jitter)
        new_slot = Slot(conc, delay, jitter)
        self.slots[key] = new_slot
        self._start_slot_gc()
    return key, self.slots[key]
```

Sources: [scrapy/core/downloader/__init__.py:47-51]()

### Download Delay and Randomization

The `Slot` class calculates the appropriate delay before a request can be dispatched [scrapy/core/downloader/__init__.py:115-119]().

Title: Downloader Request Dispatch Logic
```mermaid
sequenceDiagram
    participant Slot as "Downloader.Slot [scrapy/core/downloader/__init__.py]"
    participant D as "Downloader._process_queue() [scrapy/core/downloader/__init__.py]"
    participant Delay as "download_delay() [scrapy/core/downloader/__init__.py]"
    
    D->>Delay: Calculate Jittered Delay
    alt Penalty > 0
        Delay->>D: Schedule _latercall (call_later)
    else Ready
        D->>Slot: transferring.add(request)
        Slot->>Slot: update lastseen = monotonic()
    end
```

**Delay Calculation Logic:**
- **Fixed Delay:** Uses the `delay` attribute of the `Slot` [scrapy/core/downloader/__init__.py:116-116]().
- **Jitter:** If `jitter` is configured (either globally via `DOWNLOAD_DELAY_JITTER` or per slot), the delay is randomized. A `jitter` value of 0.5 means the delay will be between 0.5x and 1.5x of the base delay [scrapy/core/downloader/__init__.py:117-119](). The `_default_jitter` function determines the global jitter value, considering `DOWNLOAD_DELAY_JITTER` and the deprecated `RANDOMIZE_DOWNLOAD_DELAY` setting [scrapy/core/downloader/__init__.py:135-159](). For per-slot settings, `_slot_jitter` is used [scrapy/core/downloader/__init__.py:162-172]().
- **Per-Slot Settings:** Custom delays and concurrency can be defined per slot using the `DOWNLOAD_SLOTS` dictionary setting [tests/test_downloaderslotssettings.py:22-29]().

Sources: [scrapy/core/downloader/__init__.py:47-51](), [scrapy/core/downloader/__init__.py:115-119](), [scrapy/core/downloader/__init__.py:135-159](), [scrapy/core/downloader/__init__.py:162-172](), [tests/test_downloaderslotssettings.py:22-29]()

---

## AutoThrottle Extension

The `AutoThrottle` extension dynamically adjusts the `delay` of each `Slot` based on the server's response latency [docs/topics/autothrottle.rst:29-31](), [scrapy/extensions/throttle.py:21-40]().

### Algorithm and Rules
The extension aims to maintain a target concurrency defined by `AUTOTHROTTLE_TARGET_CONCURRENCY` [docs/topics/autothrottle.rst:158-160](), [scrapy/extensions/throttle.py:28-30]().

1. **Initial Delay:** Spiders always start with a download delay of `AUTOTHROTTLE_START_DELAY` [docs/topics/autothrottle.rst:60-61](), [scrapy/extensions/throttle.py:56-59]().
2. **Target Calculation:** When a response is received, the target download delay is calculated as `latency / N`, where `latency` is the response latency and `N` is `AUTOTHROTTLE_TARGET_CONCURRENCY` [docs/topics/autothrottle.rst:61-63](), [scrapy/extensions/throttle.py:108-108]().
3. **Smoothing:** The download delay for subsequent requests is set to the average of the previous download delay and the target download delay [docs/topics/autothrottle.rst:64-65](), [scrapy/extensions/throttle.py:111-111]().
4. **Error Handling:** Latencies of non-200 responses are not allowed to decrease the delay; they are only considered if they would increase it [docs/topics/autothrottle.rst:66-66](), [scrapy/extensions/throttle.py:120-125]().
5. **Boundaries:** The download delay cannot become less than `DOWNLOAD_DELAY` or greater than `AUTOTHROTTLE_MAX_DELAY` [docs/topics/autothrottle.rst:67-69](), [scrapy/extensions/throttle.py:118-118]().

Requests can be exempted from adjustment by setting `meta["autothrottle_dont_adjust_delay"] = True` in the request metadata [docs/topics/autothrottle.rst:98-107](), [scrapy/extensions/throttle.py:69-69]().

Sources: [docs/topics/autothrottle.rst:19-74](), [docs/topics/autothrottle.rst:98-107](), [scrapy/extensions/throttle.py:21-127]()

---

## Engine Coordination and Backpressure

The `ExecutionEngine` coordinates the flow of requests. Components signal saturation via `needs_backout()` to prevent overwhelming the network or processing layers.

### Downloader Backpressure Logic
The `Downloader` signals it is full when the number of active requests reaches `CONCURRENT_REQUESTS`.

### Scraper Backpressure Logic
The `Scraper.Slot` signals backout if the `active_size` (memory footprint of responses currently being processed) exceeds `max_active_size` (default 5MB).

Title: Saturation and Backpressure Monitoring
```mermaid
graph TD
    subgraph "Downloader Saturation [scrapy/core/downloader/__init__.py]"
        DSat["needs_backout()"] --> DCheck{"len(active) >= total_concurrency?"}
    end
    
    subgraph "Scraper Saturation [scrapy/core/scraper.py]"
        SSat["needs_backout()"] --> SCheck{"active_size > max_active_size?"}
    end
    
    DCheck -->|Yes| EnginePause["ExecutionEngine pauses request injection"]
    SCheck -->|Yes| EnginePause
```

Sources: [scrapy/core/downloader/__init__.py]()

---

## Performance Tuning Settings

### Concurrency Settings Reference

| Setting | Default | Component | Description |
|---------|---------|-----------|-------------|
| `CONCURRENT_REQUESTS` | 16 | `Downloader` | Max active requests globally across all domains. |
| `CONCURRENT_REQUESTS_PER_DOMAIN` | 8 | `Downloader` | Max active requests for a single domain. |
| `CONCURRENT_REQUESTS_PER_IP` | 0 | `Downloader` | If non-zero, limits are applied per IP instead of per domain. |
| `DOWNLOAD_DELAY` | 0 | `Downloader` | Base delay between requests to the same slot. |
| `DOWNLOAD_DELAY_JITTER` | 0.5 | `Downloader` | Magnitude of random variation for download delay [scrapy/core/downloader/__init__.py:149](). |
| `CONCURRENT_ITEMS` | 100 | `Scraper` | Max items processed in parallel per spider. |
| `SCRAPER_SLOT_MAX_ACTIVE_SIZE` | 5,000,000 | `Scraper` | Memory threshold for scraper backpressure. |

Sources: [scrapy/core/downloader/__init__.py:149]()

---

## Resource Cleanup: Slot GC

To prevent memory leaks when crawling many domains, the `Downloader` implements a garbage collection loop for inactive slots. Slots that have been idle for more than `_SLOT_GC_INTERVAL` (60 seconds) are removed. The loop is initialized via `_start_slot_gc` when the first slot is created.

Sources: [scrapy/core/downloader/__init__.py]()

---

## Benchmarking

Scrapy includes a simple benchmarking suite to assess performance on your hardware. This suite spawns a local HTTP server and crawls it at maximum speed using a basic spider that follows links.

To run the benchmark, use the command:
```bash
scrapy bench
```

The output provides statistics on pages crawled per minute, request/response counts, and other performance metrics. This helps establish a baseline for Scrapy's performance in your environment.

For more complex benchmarking scenarios, consider using the external `scrapy-bench` tool.

Sources: [docs/topics/benchmarking.rst:6-13](), [docs/topics/benchmarking.rst:77-82]()

---

# Page: Signal System

# Signal System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/item-pipeline.rst](docs/topics/item-pipeline.rst)
- [docs/topics/signals.rst](docs/topics/signals.rst)
- [scrapy/signalmanager.py](scrapy/signalmanager.py)
- [scrapy/signals.py](scrapy/signals.py)
- [scrapy/utils/signal.py](scrapy/utils/signal.py)
- [tests/test_utils_signal.py](tests/test_utils_signal.py)

</details>



## Purpose and Scope

The Signal System provides an event notification mechanism that allows different components of Scrapy to communicate without tight coupling. Components can emit signals when specific events occur (e.g., spider opened, response received) and other components can connect handlers to react to those events. This system is fundamental to Scrapy's extensibility, enabling extensions, middlewares, and user code to hook into the crawling lifecycle [docs/topics/signals.rst:7-10]().

Sources: [docs/topics/signals.rst:7-10]()

## Core Components

### SignalManager

The `SignalManager` class is the central coordinator for the signal system [scrapy/signalmanager.py:14-16](). Each `Crawler` instance has its own `SignalManager` accessible via `crawler.signals` [docs/topics/signals.rst:35-39](). It wraps the underlying `pydispatch` library to provide Scrapy-specific logging and asynchronous support [scrapy/signalmanager.py:14-16]().

**Key methods:**

| Method | Purpose |
|--------|---------|
| `connect(receiver, signal, **kwargs)` | Connect a handler function to a signal [scrapy/signalmanager.py:18-31](). |
| `disconnect(receiver, signal, **kwargs)` | Disconnect a handler from a signal [scrapy/signalmanager.py:35-42](). |
| `send_catch_log(signal, **kwargs)` | Emit a signal synchronously, catching and logging exceptions [scrapy/signalmanager.py:44-52](). |
| `send_catch_log_async(signal, **kwargs)` | Emit a signal asynchronously, supporting coroutines and Deferreds [scrapy/signalmanager.py:75-92](). |
| `disconnect_all(signal, **kwargs)` | Disconnect all receivers from a specific signal [scrapy/signalmanager.py:94-102](). |
| `wait_for(signal)` | Await the next occurrence of a signal [scrapy/signalmanager.py:104-116](). |

Sources: [scrapy/signalmanager.py:14-116](), [docs/topics/signals.rst:35-39](), [scrapy/utils/signal.py:36-75]()

### Signal Definitions

Signals are defined as unique objects in the `scrapy.signals` module. They serve as identifiers that components use to emit and connect to specific events [scrapy/signals.py:1-29]().

Sources: [scrapy/signals.py:1-29](), [docs/topics/signals.rst:103-106]()

## Built-in Signals Reference

Scrapy provides a comprehensive set of built-in signals organized by lifecycle stage:

### Engine Lifecycle Signals

| Signal | When Emitted | Parameters |
|--------|--------------|------------|
| `engine_started` | Sent when the Scrapy engine has started crawling [docs/topics/signals.rst:123-131](). | None |
| `engine_stopped` | Sent when the Scrapy engine is stopped (for example, when a crawling process has finished) [docs/topics/signals.rst:137-146](). | None |

Sources: [scrapy/signals.py:8-9](), [docs/topics/signals.rst:120-146]()

### Spider Lifecycle Signals

| Signal | When Emitted | Parameters |
|--------|--------------|------------|
| `spider_opened` | Sent when a spider has been opened for crawling [docs/topics/signals.rst:228-232](). | `spider` |
| `spider_idle` | Sent when a spider becomes idle [docs/topics/signals.rst:258-262](). | `spider` |
| `spider_closed` | Sent when a spider has been closed [docs/topics/signals.rst:242-246](). | `spider`, `reason` |
| `spider_error` | Sent when a spider callback raises an error [docs/topics/signals.rst:274-278](). | `failure`, `response`, `spider` |

Sources: [scrapy/signals.py:11-14](), [docs/topics/signals.rst:228-285]()

### Request Processing Signals

| Signal | When Emitted | Parameters |
|--------|--------------|------------|
| `request_scheduled` | Sent when a `Request` is scheduled by the scheduler [docs/topics/signals.rst:291-295](). | `request`, `spider` |
| `request_dropped` | Sent when a `Request` is dropped by the scheduler [docs/topics/signals.rst:306-310](). | `request`, `spider` |
| `request_reached_downloader` | Sent when a `Request` reaches the Downloader [docs/topics/signals.rst:323-327](). | `request`, `spider` |
| `request_left_downloader` | Sent when a `Request` leaves the Downloader [docs/topics/signals.rst:338-342](). | `request`, `spider` |
| `scheduler_empty` | Sent whenever the engine asks for a pending request from the :ref:`scheduler <topics-scheduler>` (i.e. calls its :meth:`~scrapy.core.scheduler.BaseScheduler.next_request` method) and the scheduler returns None [docs/topics/signals.rst:148-158](). | None |

Sources: [scrapy/signals.py:10-19](), [docs/topics/signals.rst:148-170](), [docs/topics/signals.rst:291-347]()

### Response Processing Signals

| Signal | When Emitted | Parameters |
|--------|--------------|------------|
| `response_received` | Sent when the engine receives a `Response` from the Downloader [docs/topics/signals.rst:353-357](). | `response`, `request`, `spider` |
| `response_downloaded` | Sent when a `Response` has been downloaded by the Downloader [docs/topics/signals.rst:370-374](). | `response`, `request`, `spider` |
| `headers_received` | Sent when the HTTP headers of a response are received [docs/topics/signals.rst:386-390](). | `headers`, `body_length`, `request`, `spider` |
| `bytes_received` | Sent when bytes are received for a response body [docs/topics/signals.rst:406-410](). | `data`, `request`, `spider` |

Sources: [scrapy/signals.py:20-23](), [docs/topics/signals.rst:353-418]()

### Item Processing Signals

| Signal | When Emitted | Parameters |
|--------|--------------|------------|
| `item_scraped` | Sent when an item has been scraped, after it has passed all the :ref:`topics-item-pipeline` stages (without being dropped) [docs/topics/signals.rst:184-192](). | `item`, `response`, `spider` |
| `item_dropped` | Sent when an item has been dropped by an Item Pipeline [docs/topics/signals.rst:205-213](). | `item`, `response`, `spider`, `exception` |
| `item_error` | Sent when an error occurs during item processing in the Item Pipeline [docs/topics/signals.rst:231-235](). | `item`, `response`, `spider`, `failure` |

Sources: [scrapy/signals.py:25-27](), [docs/topics/signals.rst:173-239]()

## Signal Flow During Crawl Lifecycle

The following diagram maps high-level crawl events to the specific code entities that emit signals using the `SignalManager`.

### Sequence Diagram: Signal Dispatch Flow
```mermaid
sequenceDiagram
    participant Extension["Extension/Handler"]
    participant SignalManager["SignalManager (scrapy/signalmanager.py)"]
    participant Engine["ExecutionEngine (scrapy/core/engine.py)"]
    participant Downloader["Downloader (scrapy/core/downloader/__init__.py)"]
    participant Scraper["Scraper (scrapy/core/scraper.py)"]

    Note over Engine: "Crawler starts"
    Engine->>SignalManager: "send_catch_log_async(signals.engine_started)"
    SignalManager-->>Extension: "trigger handler"

    Engine->>SignalManager: "send_catch_log_async(signals.spider_opened)"
    SignalManager-->>Extension: "trigger handler"

    Note over Engine: "Processing Requests"
    Engine->>SignalManager: "send_catch_log(signals.request_scheduled)"
    SignalManager-->>Extension: "trigger handler"

    Downloader->>SignalManager: "send_catch_log(signals.request_reached_downloader)"
    SignalManager-->>Extension: "trigger handler"

    Downloader->>SignalManager: "send_catch_log(signals.response_downloaded)"
    SignalManager-->>Extension: "trigger handler"

    Engine->>SignalManager: "send_catch_log(signals.response_received)"
    SignalManager-->>Extension: "trigger handler"

    Note over Scraper: "Processing Items"
    Scraper->>SignalManager: "send_catch_log_async(signals.item_scraped)"
    SignalManager-->>Extension: "trigger handler"

    Note over Engine: "Finishing Crawl"
    Engine->>SignalManager: "send_catch_log(signals.spider_idle)"
    SignalManager-->>Extension: "trigger handler"

    Engine->>SignalManager: "send_catch_log_async(signals.spider_closed)"
    SignalManager-->>Extension: "trigger handler"

    Engine->>SignalManager: "send_catch_log_async(signals.engine_stopped)"
    SignalManager-->>Extension: "trigger handler"
```

Sources: [scrapy/signalmanager.py:44-92](), [scrapy/utils/signal.py:36-211]()

## Connecting to Signals

### Basic Connection Pattern

Signal handlers are typically connected in the `from_crawler()` class method of extensions or spiders [docs/topics/signals.rst:35-39]().

```python
from scrapy import signals
from scrapy import Spider


class DmozSpider(Spider):
    name = "dmoz"
    allowed_domains = ["dmoz.org"]
    start_urls = [
        "http://www.dmoz.org/Computers/Programming/Languages/Python/Books/",
        "http://www.dmoz.org/Computers/Programming/Languages/Python/Resources/",
    ]

    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        spider = super().from_crawler(crawler, *args, **kwargs)
        # Connecting the spider_closed signal to a handler
        crawler.signals.connect(spider.spider_closed, signal=signals.spider_closed)
        return spider

    def spider_closed(self, spider):
        self.logger.info("Spider closed: %s", spider.name)

    def parse(self, response):
        pass
```

Sources: [docs/topics/signals.rst:23-46](), [scrapy/signalmanager.py:18-31]()

### Handler Signature Requirements

Signal handlers do not need to accept all parameters provided by the signal; the dispatching mechanism only delivers arguments the handler explicitly receives [docs/topics/signals.rst:12-14](). Scrapy supports asynchronous signal handlers by waiting for returned `Deferred` or `awaitable` objects [docs/topics/signals.rst:61-66]().

```python
import json

import scrapy
import treq


class SignalSpider(scrapy.Spider):
    name = "signals"
    start_urls = ["https://quotes.toscrape.com/page/1/"]

    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        spider = super().from_crawler(crawler, *args, **kwargs)
        crawler.signals.connect(spider.item_scraped, signal=signals.item_scraped)
        return spider

    async def item_scraped(self, item):
        # Send the scraped item to the server
        response = await treq.post(
            "http://example.com/post",
            json.dumps(item).encode("ascii"),
            headers={b"Content-Type": [b"application/json"]},
        )

        return response

    def parse(self, response):
        for quote in response.css("div.quote"):
            yield {
                "text": quote.css("span.text::text").get(),
                "author": quote.css("small.author::text").get(),
                "tags": quote.css("div.tags a.tag::text").getall(),
            }
```

Sources: [docs/topics/signals.rst:12-14](), [docs/topics/signals.rst:61-66](), [docs/topics/signals.rst:70-105](), [scrapy/utils/signal.py:186-197]()

## Emitting Signals

### Synchronous Emission

Components emit signals synchronously using `send_catch_log()`. This method catches exceptions raised by handlers and logs them, returning a list of `(receiver, result)` tuples [scrapy/utils/signal.py:36-49](). If a handler returns a `Deferred` during a synchronous call, an error is logged [scrapy/utils/signal.py:56-61]().

Sources: [scrapy/signalmanager.py:44-52](), [scrapy/utils/signal.py:36-75]()

### Asynchronous Emission

For async contexts, components use `send_catch_log_async()`. It handles both Twisted `Deferred` (via `_send_catch_log_deferred`) and native `asyncio` loops [scrapy/utils/signal.py:139-153](). The deprecated `send_catch_log_deferred()` function is also available for backward compatibility [scrapy/signalmanager.py:54-73]().

Sources: [scrapy/signalmanager.py:54-73](), [scrapy/signalmanager.py:75-92](), [scrapy/utils/signal.py:139-211]()

## Signal System Architecture

The following diagram bridges the abstract signal system concept to the specific Scrapy code modules and entities.

### Architecture Graph: Signal System Mapping
```mermaid
graph TB
    subgraph "SignalSources [scrapy/core/]"
        Engine["ExecutionEngine (engine.py)"]
        Downloader["Downloader (downloader/__init__.py)"]
        Scraper["Scraper (scraper.py)"]
    end

    subgraph "ManagementLayer"
        SM["SignalManager (scrapy/signalmanager.py)"]
        SU["SignalUtils (scrapy/utils/signal.py)"]
        SD["SignalsDefinitions (scrapy/signals.py)"]
    end

    subgraph "SignalReceivers"
        Ext["Extensions (scrapy/extensions/)"]
        SpiderMW["SpiderMiddlewareManager (scrapy/core/spidermw.py)"]
        Spider["Spiders (User defined)"]
    end

    Engine -- "calls SM.send_catch_log_async" --> SM
    Downloader -- "calls SM.send_catch_log" --> SM
    Scraper -- "calls SM.send_catch_log_async" --> SM
    
    SM -- "uses" --> SU
    SD -. "imported by" .-> Engine
    SD -. "imported by" .-> Downloader
    SD -. "imported by" .-> Scraper

    SU -- "triggers via robustApply" --> Ext
    SU -- "triggers via robustApply" --> SpiderMW
    SU -- "triggers via robustApply" --> Spider

    Ext -- "connects to" --> SM
    SpiderMW -- "connects to" --> SM
    Spider -- "connects to" --> SM
```

Sources: [scrapy/signalmanager.py:14-17](), [scrapy/utils/signal.py:12-33](), [scrapy/signals.py:1-29]()

## Special Signal Behaviors

### Control Flow via Exceptions

Handlers can influence Scrapy's behavior by raising specific exceptions:

- **spider_idle**: Raising `DontCloseSpider` prevents the engine from closing the spider [docs/topics/signals.rst:258-272](), [scrapy/exceptions.py:53-56]().
- **bytes_received / headers_received**: Raising `StopDownload` halts the download of the response body [scrapy/utils/signal.py:47](), [scrapy/exceptions.py:81-110]().
- **item_pipeline**: Raising `DropItem` stops an item from proceeding through the pipeline [docs/topics/item-pipeline.rst:37-39](), [scrapy/exceptions.py:143-150]().
- **request_scheduled**: Raising `IgnoreRequest` drops a request before it reaches the scheduler [scrapy/exceptions.py:40-50]().

Sources: [scrapy/utils/signal.py:23-24](), [docs/topics/item-pipeline.rst:29-39](), [scrapy/exceptions.py:1-181]()

### Exception Handling and Logging

The `send_catch_log` functions use `robustApply` to safely invoke handlers [scrapy/utils/signal.py:53-55](). In the async implementation, `_send_catch_log_asyncio` logs errors and returns the exception object as the result in the `(receiver, result)` tuple [scrapy/utils/signal.py:199-207](). Synchronous handlers that return `Deferred` objects when called via `send_catch_log` will trigger an error log entry as they cannot be awaited in that context [scrapy/utils/signal.py:56-61]().

Sources: [scrapy/utils/signal.py:51-73](), [scrapy/utils/signal.py:104-112](), [scrapy/utils/signal.py:164-211]()

---

# Page: Addon System

# Addon System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/_images/scrapy_architecture_02.png](docs/topics/_images/scrapy_architecture_02.png)
- [docs/topics/addons.rst](docs/topics/addons.rst)
- [docs/topics/architecture.rst](docs/topics/architecture.rst)
- [scrapy/addons.py](scrapy/addons.py)
- [tests/test_addons.py](tests/test_addons.py)

</details>



Scrapy's add-on system is a framework designed to unify the management and configuration of pluggable components like middlewares, extensions, and pipelines [docs/topics/addons.rst:7-12](). It provides a "plug-and-play" experience by allowing third-party packages to configure Scrapy settings automatically during the crawler initialization process [docs/topics/addons.rst:7-12]().

## Addons vs. Extensions

While both systems extend Scrapy, they operate at different stages of the lifecycle [docs/topics/addons.rst:39-61](), [docs/topics/addons.rst:165-168]():

| Aspect | Addons | Extensions |
|---|---|---|
| **Primary Purpose** | Modify settings and dependencies before the crawl starts [docs/topics/addons.rst:42-51](). | Add runtime behavior by connecting to signals [docs/topics/addons.rst:7-12](). |
| **Lifecycle Phase** | Before `settings.freeze()` [scrapy/addons.py:25-56](). | After `settings.freeze()`. |
| **Key Interface** | `update_settings(settings)` or `update_pre_crawler_settings(cls, settings)` [docs/topics/addons.rst:42-61](). | `from_crawler(crawler)` + Signals [docs/topics/addons.rst:165-168](). |
| **Configuration** | `ADDONS` setting [docs/topics/addons.rst:17-21](). | `EXTENSIONS` setting. |

Addons are primarily used to automate the registration of other components (like adding a middleware to `DOWNLOADER_MIDDLEWARES`) so the user doesn't have to manually edit their `settings.py` [docs/topics/addons.rst:39-51]().

Sources: [docs/topics/addons.rst:7-12](), [docs/topics/addons.rst:17-21](), [docs/topics/addons.rst:39-61](), [docs/topics/addons.rst:165-168](), [scrapy/addons.py:25-56]()

## Addon Lifecycle and Data Flow

The `AddonManager` [scrapy/addons.py:18-72]() coordinates two distinct phases of configuration: the **Pre-crawler phase** (for global settings) and the **Per-crawler phase** (for crawler-specific settings).

### System Component Interaction

Title: Addon Execution Sequence
```mermaid
sequenceDiagram
    participant User as "User"
    participant CrawlerRunner as "scrapy.crawler.CrawlerRunner"
    participant AddonManager_Class as "scrapy.addons.AddonManager (Class)"
    participant Crawler_Instance as "scrapy.crawler.Crawler (Instance)"
    participant AddonManager_Inst as "AddonManager (Instance)"
    participant CustomAddon as "CustomAddonClass"

    Note over User,CustomAddon: "Phase 1: Pre-Crawler (Global Settings)"
    User->>CrawlerRunner: "instantiate CrawlerRunner(settings)"
    CrawlerRunner->>AddonManager_Class: "load_pre_crawler_settings(settings)"
    AddonManager_Class->>CustomAddon: "update_pre_crawler_settings(cls, settings)"
    
    Note over User,CustomAddon: "Phase 2: Crawler Initialization"
    User->>CrawlerRunner: "crawl(spidercls)"
    CrawlerRunner->>Crawler_Instance: "__init__(spidercls, settings)"
    Crawler_Instance->>AddonManager_Inst: "__init__(self)"
    
    Note over User,CustomAddon: "Phase 3: Setting Application"
    Crawler_Instance->>Crawler_Instance: "_apply_settings()"
    Crawler_Instance->>AddonManager_Inst: "load_settings(self.settings)"
    AddonManager_Inst->>CustomAddon: "update_settings(self, settings)"
    Note right of CustomAddon: "Addon calls settings.set(..., priority='addon')"
    Crawler_Instance->>Crawler_Instance: "settings.freeze()"
```
Sources: [scrapy/addons.py:18-72](), [docs/topics/addons.rst:36-61](), [scrapy/addons.py:35-41](), [scrapy/addons.py:58-72](), [scrapy/crawler.py:134-135](), [scrapy/crawler.py:154-158]()

## Implementation Details

### The `AddonManager` Class
The `AddonManager` acts as the registry and executor for addons. It is instantiated within the `Crawler` and maintains a list of active addon instances [scrapy/addons.py:21-23]().

*   **`load_pre_crawler_settings(settings)`**: A class method used to update settings that are required before a `Crawler` object exists (e.g., `SPIDER_MODULES`) [scrapy/addons.py:57-64](). It iterates through the `ADDONS` setting using `build_component_list` [scrapy/addons.py:69]() and calls the `update_pre_crawler_settings` class method on addons if they define it [scrapy/addons.py:58-72]().
*   **`load_settings(settings)`**: An instance method called during crawler setup [scrapy/crawler.py:158](). It iterates through the `ADDONS` dictionary using `build_component_list` [scrapy/addons.py:35](), instantiates the addon objects using `build_from_crawler` [scrapy/addons.py:38](), and executes their `update_settings` method if present [scrapy/addons.py:39-40](). If an addon raises `NotConfigured`, it is caught, logged as a warning, and skipped [scrapy/addons.py:42-48]().

### The `ADDONS` Setting
Addons are configured via a priority dictionary where the key is the class or import path and the value is the execution order [docs/topics/addons.rst:17-21]().

The `ADDONS` setting supports both string paths and class objects [docs/topics/addons.rst:28-33](). The priority values in the dictionary determine the order in which addons are loaded and executed [scrapy/addons.py:35](), [tests/test_addons.py:105-120](). In the Scrapy settings hierarchy, the `addon` priority is defined as 15, sitting between `command` (10) and `project` (20) [scrapy/settings.py:158]().

Sources: [scrapy/addons.py:18-72](), [scrapy/addons.py:35-48](), [scrapy/addons.py:57-72](), [docs/topics/addons.rst:17-33](), [tests/test_addons.py:105-120](), [scrapy/crawler.py:158](), [scrapy/settings.py:158]()

## Writing an Addon

A Scrapy addon is a class that implements one or both of the following methods [docs/topics/addons.rst:39-61]():

1.  **`update_settings(self, settings)`**: Used to modify the `Settings` object [docs/topics/addons.rst:42-51](). It is recommended to use the `"addon"` priority so that project-level settings can still override them [docs/topics/addons.rst:62-70]().
2.  **`update_pre_crawler_settings(cls, settings)`**: A class method for early configuration before the crawler is instantiated [docs/topics/addons.rst:53-61]().

If an addon raises `NotConfigured`, it is skipped and a warning is logged by the `AddonManager` [scrapy/addons.py:42-48](), [docs/topics/addons.rst:78-81]().

Sources: [docs/topics/addons.rst:39-81](), [docs/topics/addons.rst:125-132](), [scrapy/addons.py:42-48](), [tests/test_addons.py:62-89]()

## Runtime Access and Fallbacks

### Code Entity Mapping: Component Structure

Title: Addon Management Architecture
```mermaid
classDiagram
    class Crawler {
        +addons: AddonManager
        -_apply_settings()
    }
    class AddonManager {
        +crawler: Crawler
        +addons: list~Any~
        +load_settings(settings: Settings)
        +load_pre_crawler_settings(settings: BaseSettings)
    }
    class ConcreteAddon {
        +update_settings(settings)
        +update_pre_crawler_settings(settings)
    }

    Crawler "1" *-- "1" AddonManager : "instantiates in __init__"
    AddonManager "1" o-- "*" ConcreteAddon : "stores instances in self.addons"
    AddonManager ..> ConcreteAddon : "calls update_settings()"
```
Sources: [scrapy/addons.py:18-23](), [scrapy/addons.py:25-72](), [scrapy/crawler.py:134-135]()

### Fallback Components
Addons often use a fallback pattern where they wrap existing components [docs/topics/addons.rst:85-112](). For example, a custom download handler might read the existing `DOWNLOAD_HANDLERS` setting, save the original handler class into a fallback setting (e.g., `MY_FALLBACK_HANDLER`), and then replace the main setting with itself [docs/topics/addons.rst:85-112]().

This ensures that multiple addons can chain their functionality together without losing the default Scrapy behavior [docs/topics/addons.rst:108-111]().

Sources: [docs/topics/addons.rst:85-112](), [docs/topics/addons.rst:171-193](), [scrapy/addons.py:18-23](), [tests/test_addons.py:167-196](), [scrapy/crawler.py:134-135]()

---

# Page: Logging and Stats

# Logging and Stats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/api.rst](docs/topics/api.rst)
- [docs/topics/logging.rst](docs/topics/logging.rst)
- [docs/topics/stats.rst](docs/topics/stats.rst)
- [scrapy/core/engine.py](scrapy/core/engine.py)
- [scrapy/core/scraper.py](scrapy/core/scraper.py)
- [scrapy/crawler.py](scrapy/crawler.py)
- [scrapy/extensions/telnet.py](scrapy/extensions/telnet.py)
- [scrapy/logformatter.py](scrapy/logformatter.py)
- [scrapy/statscollectors.py](scrapy/statscollectors.py)
- [scrapy/utils/console.py](scrapy/utils/console.py)
- [scrapy/utils/log.py](scrapy/utils/log.py)
- [scrapy/utils/trackref.py](scrapy/utils/trackref.py)
- [tests/test_crawler.py](tests/test_crawler.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_extension_telnet.py](tests/test_extension_telnet.py)
- [tests/test_utils_log.py](tests/test_utils_log.py)
- [tests/test_utils_trackref.py](tests/test_utils_trackref.py)
- [tests/test_zz_resources.py](tests/test_zz_resources.py)

</details>



This page documents Scrapy's logging configuration, `StatsCollector`, `LogFormatter`, memory leak debugging with `trackref`, and statistics collection mechanisms.

---

## Overview

Scrapy provides two primary observability subsystems:
1. **Logging System**: Routes messages from components, spiders, and extensions through Python's standard `logging` module, integrating Twisted's logging observer via `scrapy.utils.log.configure_logging()` [docs/topics/logging.rst:7-14]().
2. **Stats System**: Collects quantitative metrics (counters, max/min values) via the `StatsCollector` interface [scrapy/statscollectors.py:24-25]().

Sources: [docs/topics/logging.rst:7-14](), [scrapy/statscollectors.py:24-25]()

---

## Logging System Architecture

Scrapy bridges Python's standard logging infrastructure with Twisted's logging system and applies configuration defaults derived from settings.

### Component Mapping and Data Flow

Title: Logging System Component Mapping
```mermaid
graph TB
    subgraph "Configuration Layer"
        Settings["scrapy.settings.Settings"]
        configure_logging["scrapy.utils.log.configure_logging()"]
        install_handler["scrapy.utils.log.install_scrapy_root_handler()"]
    end
    
    subgraph "Python Logging Infrastructure"
        RootLogger["logging.root"]
        ScrapyHandler["_scrapy_root_handler<br/>(FileHandler/StreamHandler)"]
    end
    
    subgraph "Scrapy Components"
        SpiderLogger["scrapy.Spider.logger<br/>(logging.Logger)"]
    end
    
    subgraph "Interceptors"
        TopLevelFormatter["scrapy.utils.log.TopLevelFormatter<br/>(logging.Filter)"]
        PythonLoggingObserver["twisted.python.log.PythonLoggingObserver"]
    end
    
    subgraph "Output Sinks"
        LogFile["LOG_FILE"]
        Console["StreamHandler (stderr)"]
    end
    
    Settings -->|"params"| configure_logging
    configure_logging -->|"calls"| install_handler
    install_handler -->|"creates"| ScrapyHandler
    ScrapyHandler -->|"attached_to"| RootLogger
    PythonLoggingObserver -->|"redirects_Twisted_to"| RootLogger
    SpiderLogger -->|"propagates_to"| RootLogger
    TopLevelFormatter -->|"applied_to"| ScrapyHandler
    ScrapyHandler -->|"writes_to"| LogFile
    ScrapyHandler -->|"writes_to"| Console
```

**Implementation Details**:
*   **Initialization**: `configure_logging()` sets up warning capture, starts `twisted.python.log.PythonLoggingObserver`, applies `DEFAULT_LOGGING` config, and conditionally redirects `sys.stdout` via `StreamLogger` [scrapy/utils/log.py:98-153]().
*   **Root Handler**: `install_scrapy_root_handler()` configures the root logger handler (`logging.FileHandler` or `logging.StreamHandler`) based on settings such as `LOG_FILE`, `LOG_ENABLED`, and `LOG_ENCODING` [scrapy/utils/log.py:157-164](), [scrapy/utils/log.py:201-213]().
*   **Logger Filtering**: `TopLevelFormatter` filters log records to shorten Scrapy component logger names to `scrapy` [scrapy/utils/log.py:47-66]().

Sources: [scrapy/utils/log.py:47-66](), [scrapy/utils/log.py:98-153](), [scrapy/utils/log.py:157-164](), [scrapy/utils/log.py:201-213]()

---

## Log Formatter

The `LogFormatter` class defines log levels and message formats for common crawl actions. It is instantiated by the `Crawler` and made available via `crawler.logformatter` [scrapy/crawler.py:187]().

| Event | Default Log Level | Implementation Reference |
| :--- | :--- | :--- |
| Page Crawled | `DEBUG` | [scrapy/logformatter.py:77-95]() |
| Item Scraped | `DEBUG` | [scrapy/logformatter.py:97-115]() |
| Item Dropped | `WARNING` | [scrapy/logformatter.py:117-136]() |
| Item Error | `ERROR` | [scrapy/logformatter.py:138-154]() |
| Spider Error | `ERROR` | [scrapy/logformatter.py:156-171]() |
| Download Error | `ERROR` | [scrapy/logformatter.py:173-193]() |

Users can customize log formatting and severity by subclassing `LogFormatter` and overriding its methods. The custom formatter can be specified using the `LOG_FORMATTER` setting [scrapy/crawler.py:186]().

Sources: [scrapy/logformatter.py:37-193](), [scrapy/crawler.py:186-187]()

---

## Stats Collection System

Scrapy collects metrics through pluggable `StatsCollector` implementations managed by the `Crawler` object [scrapy/statscollectors.py:24-25](). The `Crawler` instantiates the `StatsCollector` based on the `STATS_CLASS` setting and makes it available via `crawler.stats` [scrapy/crawler.py:184]().

### Stats Architecture

Title: Stats Collection Architecture
```mermaid
graph LR
    subgraph "Producers"
        Spider["scrapy.Spider"]
        Engine["scrapy.core.engine.ExecutionEngine"]
        Scraper["scrapy.core.scraper.Scraper"]
        DownloaderMiddleware["scrapy.downloadermiddlewares.stats.DownloaderStats"]
        SpiderMiddleware["scrapy.spidermiddlewares.depth.DepthMiddleware"]
    end

    subgraph "Collector"
        StatsCollector["scrapy.statscollectors.StatsCollector"]
        MemoryStats["MemoryStatsCollector"]
        StatsDict["_stats: dict"]
    end

    subgraph "Output"
        Dump["logger.info('Dumping Scrapy stats')"]
        SpiderStats["spider_stats: dict"]
    end

    Spider -->|"inc_value()"| StatsCollector
    Engine -->|"set_value()"| StatsCollector
    Scraper -->|"inc_value()"| StatsCollector
    DownloaderMiddleware -->|"inc_value()"| StatsCollector
    SpiderMiddleware -->|"inc_value()"| StatsCollector
    StatsCollector -->|"stores_in"| StatsDict
    MemoryStats -->|"persists_to"| SpiderStats
    StatsCollector -->|"close_spider()"| Dump
```

### StatsCollector Interface

The `StatsCollector` API provides methods for metric manipulation:
*   `inc_value(key, count=1, start=0, spider=None)`: Increments a numeric stat counter [scrapy/statscollectors.py:77-84]().
*   `set_value(key, value, spider=None)`: Sets a stat key to a specific value [scrapy/statscollectors.py:69-71]().
*   `max_value(key, value, spider=None)`: Sets a stat only if greater than the current value [scrapy/statscollectors.py:85-88]().
*   `min_value(key, value, spider=None)`: Sets a stat only if lower than the current value [scrapy/statscollectors.py:90-93]().
*   `get_value(key, default=None, spider=None)`: Retrieves a specific stat value [scrapy/statscollectors.py:59-63]().
*   `get_stats(spider=None)`: Returns all stats as a dictionary [scrapy/statscollectors.py:65-67]().

### Available Collectors
1.  `MemoryStatsCollector`: The default collector. Retains stats of the last run in memory (`spider_stats`) [scrapy/statscollectors.py:120-140]().
2.  `DummyStatsCollector`: A high-performance no-op collector used to disable stats collection [scrapy/statscollectors.py:142-170]().

Sources: [scrapy/statscollectors.py:24-170](), [scrapy/crawler.py:184]()

---

## Memory Leak Debugging with `trackref`

Scrapy provides `scrapy.utils.trackref` to monitor live object references for classes inheriting from `object_ref` [scrapy/utils/trackref.py:35-36](). This utility is particularly useful for debugging memory leaks in long-running crawls. The Telnet Console extension uses `print_live_refs` to provide a snapshot of tracked objects [scrapy/extensions/telnet.py:143]().

### Object Reference Tracking Lifecycle

Title: Trackref Object Lifecycle
```mermaid
graph TD
    Start["Class inherits from object_ref"] --> Create["Instance is instantiated"]
    Create --> Register["object_ref.__new__ registers weakref in live_refs"]
    Register --> Active["Object remains active in memory"]
    Active --> GC["Garbage collection / scope exit"]
    GC --> Deregister["Weak reference automatically cleared from live_refs"]
```

### Trackref Functions and Utilities
*   `object_ref`: Base class that records weak references and instantiation timestamps into `live_refs` upon creation [scrapy/utils/trackref.py:35-48]().
*   `format_live_refs(ignore=NoneType)`: Generates a tabular summary of live tracked objects, counts, and oldest instance ages [scrapy/utils/trackref.py:52-63]().
*   `print_live_refs(*a, **kw)`: Prints the live reference report to `sys.stdout` [scrapy/utils/trackref.py:66-74](). This function is exposed in the Telnet Console as `prefs` [scrapy/extensions/telnet.py:143]().
*   `get_oldest(class_name)`: Returns the oldest live instance for a given class name [scrapy/utils/trackref.py:76-85]().
*   `iter_all(class_name)`: Yields an iterator over all live instances of a given class name [scrapy/utils/trackref.py:88-95]().

Sources: [scrapy/utils/trackref.py:35-95](), [tests/test_utils_trackref.py:72-120](), [scrapy/extensions/telnet.py:143]()

---

# Page: Utility Modules

# Utility Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/exceptions.rst](docs/topics/exceptions.rst)
- [scrapy/exceptions.py](scrapy/exceptions.py)
- [scrapy/http/headers.py](scrapy/http/headers.py)
- [scrapy/resolver.py](scrapy/resolver.py)
- [scrapy/utils/asyncgen.py](scrapy/utils/asyncgen.py)
- [scrapy/utils/boto.py](scrapy/utils/boto.py)
- [scrapy/utils/curl.py](scrapy/utils/curl.py)
- [scrapy/utils/datatypes.py](scrapy/utils/datatypes.py)
- [scrapy/utils/display.py](scrapy/utils/display.py)
- [scrapy/utils/ftp.py](scrapy/utils/ftp.py)
- [scrapy/utils/iterators.py](scrapy/utils/iterators.py)
- [scrapy/utils/ossignal.py](scrapy/utils/ossignal.py)
- [scrapy/utils/python.py](scrapy/utils/python.py)
- [scrapy/utils/sitemap.py](scrapy/utils/sitemap.py)
- [scrapy/utils/template.py](scrapy/utils/template.py)
- [tests/test_http_request_json.py](tests/test_http_request_json.py)
- [tests/test_resolver.py](tests/test_resolver.py)
- [tests/test_spider_crawl.py](tests/test_spider_crawl.py)
- [tests/test_spider_sitemap.py](tests/test_spider_sitemap.py)
- [tests/test_utils_asyncgen.py](tests/test_utils_asyncgen.py)
- [tests/test_utils_curl.py](tests/test_utils_curl.py)
- [tests/test_utils_datatypes.py](tests/test_utils_datatypes.py)
- [tests/test_utils_display.py](tests/test_utils_display.py)
- [tests/test_utils_iterators.py](tests/test_utils_iterators.py)
- [tests/test_utils_misc/test_return_with_argument_inside_generator.py](tests/test_utils_misc/test_return_with_argument_inside_generator.py)
- [tests/test_utils_ossignal.py](tests/test_utils_ossignal.py)
- [tests/test_utils_python.py](tests/test_utils_python.py)
- [tests/test_utils_sitemap.py](tests/test_utils_sitemap.py)
- [tests/test_utils_template.py](tests/test_utils_template.py)

</details>



This page documents Scrapy's internal utility modules: `scrapy.utils.python`, `scrapy.utils.misc`, `scrapy.utils.defer`, `scrapy.utils.url`, `scrapy.utils.request`, `scrapy.utils.response`, `scrapy.utils.reactor`, and `scrapy.utils.iterators`. These modules provide reusable low-level helpers consumed throughout the Scrapy codebase. They do not implement crawl logic on their own but provide the necessary plumbing for data manipulation, component loading, and URL handling.

---

## Module Overview

The utility modules are organized by the type of data or operation they handle. Most modules depend on `scrapy.utils.python` for basic type checking and string conversion.

**Module dependency map:**

Title: Scrapy Utility Module Dependency Graph
```mermaid
graph TD
    "asyncgen[scrapy/utils/asyncgen.py]"
    "python[scrapy/utils/python.py]"
    "misc[scrapy/utils/misc.py]"
    "defer[scrapy/utils/defer.py]"
    "url[scrapy/utils/url.py]"
    "request[scrapy/utils/request.py]"
    "datatypes[scrapy/utils/datatypes.py]"
    "deprecate[scrapy/utils/deprecate.py]"
    "display[scrapy/utils/display.py]"
    "curl[scrapy/utils/curl.py]"
    "boto[scrapy/utils/boto.py]"
    "iterators[scrapy/utils/iterators.py]"
    "sitemap[scrapy/utils/sitemap.py]"

    "python" --> "asyncgen"
    "defer" --> "python"
    "url" --> "python"
    "request" --> "python"
    "request" --> "misc"
    "datatypes" --> "python"
    "deprecate" --> "python"
    "display" --> "python"
    "curl" --> "python"
    "boto" --> "python"
    "iterators" --> "python"
    "iterators" --> "datatypes"
    "sitemap" --> "python"
    "sitemap" --> "iterators"
```

Sources: [scrapy/utils/python.py:1-20](), [scrapy/utils/misc.py:1-21](), [scrapy/utils/datatypes.py:1-10](), [scrapy/utils/deprecate.py:1-12](), [scrapy/utils/request.py:1-21](), [scrapy/utils/iterators.py:1-15]()

---

## `scrapy.utils.python`

`scrapy/utils/python.py` contains general-purpose Python helpers, string/bytes conversion, and function inspection tools.

### String and Bytes Conversion

Scrapy provides robust conversion utilities to handle encoding/decoding consistently across the framework.

| Function | Signature | Description |
|---|---|---|
| `to_unicode` | `(text, encoding=None, errors='strict') -> str` | Decodes `bytes` to `str`; returns `str` unchanged. Defaults to UTF-8. [scrapy/utils/python.py:72-85]() |
| `to_bytes` | `(text, encoding=None, errors='strict') -> bytes` | Encodes `str` to `bytes`; returns `bytes` unchanged. Defaults to UTF-8. [scrapy/utils/python.py:88-101]() |

Both functions raise a `TypeError` if the input is not a string or bytes object [scrapy/utils/python.py:79-82](), [scrapy/utils/python.py:95-98]().

### Type Inspection Utilities

These helpers are used for duck-typing and function signature analysis during component initialization.

| Function | Description |
|---|---|
| `is_listlike(x)` | Returns `True` if `x` is iterable but not a string or bytes. [scrapy/utils/python.py:35-56]() |
| `binary_is_text(data)` | Returns `True` if the given `bytes` object does not contain unprintable control characters. [scrapy/utils/python.py:169-180]() |
| `get_func_args_dict(func, stripself=False)` | Return the argument dict of a callable object. Annotations are not evaluated, so on Python 3.14 and later the `annotation` attribute of the returned parameters may be a `ForwardRef` instead of the resolved type. [scrapy/utils/python.py:198-213]() |

### Memoization and Caching

Scrapy provides specialized data structures and decorators for caching:

*   **`memoizemethod_noargs`**: A decorator to cache the result of a method (without arguments) using a weak reference to its object [scrapy/utils/python.py:152-166]().
*   **`LocalWeakReferencedCache`**: A `weakref.WeakKeyDictionary` implementation that uses `LocalCache` as its underlying data structure, making it ordered and capable of being size-limited. Useful for memoization, while avoiding keeping received arguments in memory only because of the cached references [scrapy/utils/datatypes.py:102-128]().

Sources: [scrapy/utils/python.py:35-166](), [scrapy/utils/python.py:169-213](), [scrapy/utils/datatypes.py:102-128]()

---

## `scrapy.utils.misc`

This module contains helpers for dynamic object loading, module walking, and environment management.

### Object Loading and Construction

`load_object(path)` is the primary mechanism Scrapy uses to load classes (like Spiders or Middlewares) from settings strings. It resolves dotted import paths to actual Python objects [scrapy/utils/misc.py:57-89]().

`build_from_crawler(objcls, crawler, *args, **kwargs)` implements the standard Scrapy instantiation pattern: it checks if a class has a `from_crawler` method and uses it; otherwise, it falls back to the standard constructor [scrapy/utils/misc.py:174-197]().

### Iterables and Environment

| Function | Description |
|---|---|
| `arg_to_iter(arg)` | Converts `None`, single values, or iterables into a single iterable. Returns `[arg]` if `arg` is a `dict` or `Item`. [scrapy/utils/misc.py:44-54]() |
| `walk_modules_iter(path)` | Recursively imports submodules from a module path and yields them. [scrapy/utils/misc.py:97-121]() |
| `set_environ(**kwargs)` | Context manager to temporarily set environment variables and restore them afterwards. [scrapy/utils/misc.py:200-216]() |

Sources: [scrapy/utils/misc.py:57-121](), [scrapy/utils/misc.py:174-216]()

---

## `scrapy.utils.datatypes`

This module provides data types used by Scrapy which are not included in the Python Standard Library.

### `CaseInsensitiveDict`

A dictionary-like structure that accepts strings or bytes as keys and allows case-insensitive lookups [scrapy/utils/datatypes.py:25-30](). It inherits from `collections.UserDict` and overrides key methods like `__getitem__`, `__setitem__`, `__delitem__`, and `__contains__` to normalize keys to lowercase for internal storage and lookup [scrapy/utils/datatypes.py:34-55]().

### `LocalCache`

An `OrderedDict` with a finite number of keys. Older items expire first. This is useful for implementing caches where the least recently used items are discarded when the cache limit is reached [scrapy/utils/datatypes.py:83-100]().

### `LocalWeakReferencedCache`

A `weakref.WeakKeyDictionary` implementation that uses `LocalCache` as its underlying data structure. This makes it ordered and capable of being size-limited. It's particularly useful for memoization, as it avoids keeping received arguments in memory solely due to cached references [scrapy/utils/datatypes.py:102-128]().

### `SequenceExclude`

An object designed to test if an item is *not* within some sequence. It implements the `__contains__` method to return the inverse of the standard `in` operator [scrapy/utils/datatypes.py:131-137]().

Sources: [scrapy/utils/datatypes.py:25-137]()

---

## `scrapy.utils.deprecate`

This module provides helpers for managing deprecation warnings within Scrapy.

### `attribute(obj, oldattr, newattr, version)`

Issues a `ScrapyDeprecationWarning` when an old attribute is accessed, suggesting the use of a new attribute. The warning message includes the class name, old attribute, new attribute, and the Scrapy version when the old attribute will be removed [scrapy/utils/deprecate.py:16-23]().

### `create_deprecated_class(name, new_class, ...)`

Returns a "deprecated" class that causes its subclasses to issue a warning. It also warns when the deprecated class is instantiated directly. This utility is designed to facilitate renaming base classes in a library while maintaining backward compatibility and providing clear migration paths. It ensures that `issubclass()` and `isinstance()` checks still work correctly for subclasses of the new class [scrapy/utils/deprecate.py:26-138]().

### `update_classpath(path)`

Updates a deprecated import path string with its new location based on predefined `DEPRECATION_RULES`. If a match is found, it issues a `ScrapyDeprecationWarning` and returns the new path; otherwise, it returns the original path [scrapy/utils/deprecate.py:158-169]().

### `method_is_overridden(subclass, base_class, method_name)`

Returns `True` if a method named `method_name` of a `base_class` is overridden in a `subclass` [scrapy/utils/deprecate.py:172-181]().

Sources: [scrapy/utils/deprecate.py:16-181]()

---

## `scrapy.utils.url`

Extends standard library URL functions for common scraping tasks like domain filtering.

| Function | Description |
|---|---|
| `url_is_from_any_domain(url, domains)` | Returns `True` if the URL's host matches any in the provided list or is a subdomain of one. [scrapy/utils/url.py:23-28]() |
| `url_is_from_spider(url, spider)` | Checks if a URL belongs to the spider's `name` or its `allowed_domains`. [scrapy/utils/url.py:49-51]() |
| `guess_scheme(url)` | Detects if a string is a filesystem path (prepends `file://`) or a standard URL (prepends `http://`). [scrapy/utils/url.py:113-118]() |
| `strip_url(url, ...)` | Removes credentials, fragments, or default ports from a URL string. [scrapy/utils/url.py:121-167]() |

Title: URL Utility Logic Mapping
```mermaid
graph TD
    "domain[Domain Validation]"
    "spider[Spider Domain Scope]"
    "cleanup[URL Normalization]"

    "domain" --> "is_domain[scrapy.utils.url.url_is_from_any_domain]"
    "spider" --> "is_spider[scrapy.utils.url.url_is_from_spider]"
    "cleanup" --> "strip[scrapy.utils.url.strip_url]"
```

Sources: [scrapy/utils/url.py:23-51](), [scrapy/utils/url.py:113-167]()

---

## `scrapy.utils.request`

Provides utilities for identifying and representing Scrapy requests.

### Request Fingerprinting
Scrapy uses fingerprints to uniquely identify the resource a request points to, which is essential for deduplication.

*   **`fingerprint(request, ...)`**: Generates a SHA1 hash based on the request method, canonical URL, and body. It ignores headers and fragments by default unless specified [scrapy/utils/request.py:39-111]().
*   **`RequestFingerprinter`**: The default class used by the crawler to generate these hashes, implementing the `RequestFingerprinterProtocol` [scrapy/utils/request.py:118-140]().

### Representation and Serialization
*   **`request_httprepr(request)`**: Returns a raw HTTP representation of the request as bytes, useful for debugging [scrapy/utils/request.py:141-155]().
*   **`request_from_dict(d, spider=None)`**: Reconstructs a `Request` object from a dictionary, optionally resolving callbacks against a spider instance [scrapy/utils/request.py:166-178]().

Title: Request Entity Logic Mapping
```mermaid
graph TD
    "dedupe[Request Deduplication]"
    "serialization[Request Serialization]"
    "debug[HTTP Representation]"

    "dedupe" --> "finger[scrapy.utils.request.fingerprint]"
    "serialization" --> "from_dict[scrapy.utils.request.request_from_dict]"
    "debug" --> "httprepr[scrapy.utils.request.request_httprepr]"
```

Sources: [scrapy/utils/request.py:39-178]()

---

## `scrapy.utils.iterators`

Provides efficient iterators for parsing large XML and CSV feeds, typically used in `XMLFeedSpider` and `CSVFeedSpider`.

| Function | Description |
|---|---|
| `xmliter_lxml(obj, nodename, ...)` | Uses `lxml.etree.iterparse` to iterate over XML nodes matching `nodename`. Memory efficient as it clears nodes after processing. [scrapy/utils/iterators.py:21-61]() |
| `csviter(obj, ...)` | Returns an iterator of dictionaries from a CSV source. [scrapy/utils/iterators.py:98-155]() |

Sources: [scrapy/utils/iterators.py:21-155]()

---

## `scrapy.utils.response`

Provides helpers for extracting metadata from `scrapy.http.Response` objects.

| Function | Description |
|---|---|
| `get_base_url(response)` | Returns the base URL of a response by parsing HTML `<base>` tags, cached via `WeakKeyDictionary`. [scrapy/utils/response.py:29-36]() |
| `get_meta_refresh(response)` | Parses `http-equiv="refresh"` parameters for redirects. [scrapy/utils/response.py:44-54]() |
| `response_status_message(status)` | Returns a string combining the status code and its descriptive message (e.g., "200 OK"). [scrapy/utils/response.py:57-61]() |
| `open_in_browser(response)` | Saves the response to a temporary file and opens it in the local system's default web browser, injecting a `<base>` tag for assets. [scrapy/utils/response.py:67-119]() |

Sources: [scrapy/utils/response.py:29-119]()

---

## `scrapy.utils.test`

Utilities for configuring test environments and mock crawlers.

| Function | Description |
|---|---|
| `get_crawler(spidercls=None, settings_dict=None)` | Returns an unconfigured `Crawler` object. It automatically applies reactor-specific settings to avoid conflicts during testing [scrapy/utils/test.py:60-85]() |
| `get_reactor_settings()` | Detects the currently installed Twisted reactor and returns compatible settings [scrapy/utils/test.py:34-57]() |
| `get_testenv()` | Returns an environment dictionary that ensures the local Scrapy installation is in the `PYTHONPATH` [scrapy/utils/test.py:94-101]() |

Sources: [scrapy/utils/test.py:34-101]()

---

## `scrapy.utils.curl`

This module provides functionality to convert cURL commands into Scrapy `Request` kwargs and vice-versa. This is useful for debugging and replicating requests.

### `curl_to_request_kwargs(curl_command, ignore_unknown_options=True)`

Converts a cURL command string into a dictionary of arguments suitable for creating a Scrapy `Request` object.

**Parameters:**
*   `curl_command`: A string containing the cURL command.
*   `ignore_unknown_options`: If `True`, unknown cURL options will issue a warning; otherwise, they will raise a `ValueError`.

The function parses the cURL command using an internal `CurlParser` [scrapy/utils/curl.py:40](), extracting the URL, method, headers, cookies, and request body. It handles common cURL options like `-H` (headers), `-X` (method), `-b` (cookies), `-d` or `--data` (request body), and `-u` (authentication). It also automatically prepends `http://` to the URL if the scheme is missing [scrapy/utils/curl.py:120-124]().

**Example:**
```python
from scrapy.utils.curl import curl_to_request_kwargs

curl_command = """curl 'http://example.com/search' -X POST \\
  -H 'Content-Type: application/json' \\
  -H 'User-Agent: Scrapy/2.x' \\
  --data-raw '{"query": "Scrapy"}' \\
  --cookie 'sessionid=12345'"""

request_kwargs = curl_to_request_kwargs(curl_command)
print(request_kwargs)
# Expected output:
# {
#   'method': 'POST',
#   'url': 'http://example.com/search',
#   'headers': [('Content-Type', 'application/json'), ('User-Agent', 'Scrapy/2.x')],
#   'cookies': {'sessionid': '12345'},
#   'body': '{"query": "Scrapy"}'
# }
```

Sources: [scrapy/utils/curl.py:40-143]()

---

## `scrapy.utils.display`

This module provides utilities for displaying information, primarily for debugging and logging purposes.

### `nocolor(text)`

A simple function that returns the input `text` unchanged. It is used as a placeholder when color output is disabled, ensuring that functions designed to apply color codes still work without error [scrapy/utils/display.py:10-11]().

### `color_text(text, color)`

Applies ANSI escape codes to the input `text` to display it in a specified color in a terminal. This function is typically used for enhancing log readability.

**Parameters:**
*   `text`: The string to colorize.
*   `color`: A string representing the color (e.g., "red", "green", "yellow", "blue", "magenta", "cyan", "white").

**Example:**
```python
from scrapy.utils.display import color_text

print(color_text("This is red text", "red"))
print(color_text("This is green text", "green"))
```

Sources: [scrapy/utils/display.py:10-11]()

---

## `scrapy.utils.boto`

This module provides utilities for interacting with Amazon S3 using the `boto` library (or `boto3` if `boto` is not available). It is primarily used by the `S3FilesStore` and `S3ImagesStore` for storing downloaded files and images in S3 buckets.

### `is_botocore_available()`

Checks if the `botocore` library is available in the current environment. `botocore` is a dependency of `boto3` and is essential for S3 interactions [scrapy/utils/boto.py:10-13]().

### `is_boto3_available()`

Checks if the `boto3` library is available. `boto3` is the recommended AWS SDK for Python [scrapy/utils/boto.py:16-19]().

### `is_boto_available()`

Checks if the older `boto` library is available. This function is included for backward compatibility [scrapy/utils/boto.py:22]().

### `get_boto_connection(settings, aws_access_key_id, aws_secret_access_key, ...)`

Returns a `boto` S3 connection object. It attempts to use `boto3` first, falling back to `boto` if `boto3` is not available. It configures the connection using AWS credentials and region settings.

**Parameters:**
*   `settings`: Scrapy settings object, used to retrieve AWS configuration.
*   `aws_access_key_id`: AWS access key ID.
*   `aws_secret_access_key`: AWS secret access key.
*   `endpoint_url`: Optional custom S3 endpoint URL.
*   `region_name`: Optional AWS region name.
*   `use_ssl`: Whether to use SSL for the connection.
*   `verify`: Whether to verify SSL certificates.

This function is crucial for establishing a connection to S3 for file storage operations within Scrapy.

Sources: [scrapy/utils/boto.py:10-22]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/_ext/scrapydocs.py](docs/_ext/scrapydocs.py)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.in](docs/requirements.in)
- [docs/requirements.txt](docs/requirements.txt)
- [tox.ini](tox.ini)

</details>



This page is the entry point for Scrapy's development workflow — covering the test infrastructure, contribution process, code quality tooling, and deprecation policies that apply to the Scrapy framework itself. This is distinct from documentation about _using_ Scrapy's test utilities in your own spiders or projects.

Detailed coverage of each area is split across three sub-pages:

- **Testing Infrastructure** — Explains tox environments, pytest configuration, test matrices, CI/CD workflows, mockserver, mypy type-checking tests (`tests_typing/`), and reactor-specific test suites. For details, see [Testing Infrastructure](#13.1).
- **Contributing to Scrapy** — Documents contribution guidelines, code style, pre-commit hooks, pull request process, and Scrapy Enhancement Proposals (SEPs) in the `sep/` directory. For details, see [Contributing to Scrapy](#13.2).
- **Deprecation and Migration Guide** — Reference for deprecated features, migration paths from Deferreds to coroutines, and breaking changes. For details, see [Deprecation and Migration Guide](#13.3).

---

## Repository Layout for Development

The repository has several top-level directories and files relevant to development and testing:

| Path | Role |
|---|---|
| `tox.ini` | All test environment definitions and dependency sets [tox.ini:1-234]() |
| `pyproject.toml` | Build system requirements and tool configurations (referenced in test commands) [tox.ini:67-67]() |
| `tests/` | Full framework test suite including spiders and mock servers [tox.ini:67-67]() |
| `tests_typing/` | Mypy type-checking specific tests using `pytest-mypy-testing` [tox.ini:101-109]() |
| `docs/` | Sphinx documentation source and configuration [docs/conf.py:1-188]() |
| `scrapy/` | Library source code, also tested via `--doctest-modules` [tox.ini:67-67]() |
| `.pre-commit-config.yaml` | Configuration for automated linting and formatting hooks [.pre-commit-config.yaml:1-37]() |

Sources: [tox.ini:1-234](), [.pre-commit-config.yaml:1-37](), [docs/conf.py:1-188]()

---

## Toolchain Overview

The development workflow depends on a suite of automated tools coordinated primarily through `tox`.

**Development Toolchain Integration**

```mermaid
flowchart TD
    dev["Developer Workstation"]
    tox["tox\n(Environment Manager)"]
    pytest["pytest\n(Test Runner)"]
    mypy["mypy\n(Type Checker)"]
    pylint["pylint\n(Static Analysis)"]
    sphinx["sphinx-build\n(Docs Builder)"]
    twine["twine\n(Package Check)"]
    precommit["pre-commit\n(Linting Hooks)"]
    ruff["ruff-check/format\n(Fast Linter/Formatter)"]

    dev --> tox
    tox --> precommit
    tox --> pytest
    tox --> mypy
    tox --> pylint
    tox --> sphinx
    tox --> twine
    precommit --> ruff
```

Sources: [tox.ini:6-135](), [.pre-commit-config.yaml:7-37]()

---

## Tox Environments

The `tox.ini` defines a comprehensive set of named environments. The default `envlist` used for local development includes quality checks, typing, documentation, and various test matrices [tox.ini:10-34]().

### Core Test Environments

| Environment | Python | Purpose |
|---|---|---|
| `py{310-315}` | 3.10-3.15 | Full test suite with coverage and doctests [tox.ini:26-67]() |
| `min` | 3.10 | Tests against minimum supported dependency versions [tox.ini:136-167]() |
| `extra-deps` | system | Tests with optional deps (Pillow, boto3, httpx2, etc.) [tox.ini:177-191]() |
| `default-reactor` | system | Forces Twisted's default reactor [tox.ini:28-28]() |
| `no-reactor` | system | Tests without Twisted reactor [tox.ini:29-30]() |
| `pypy3` | PyPy 3 | CPython-independent test run [tox.ini:32-33]() |

Sources: [tox.ini:26-234]()

### Static Analysis and Typing

| Environment | Tool | Targets |
|---|---|---|
| `pre-commit` | `pre-commit` | Runs all hooks including `ruff` and `blacken-docs` [tox.ini:110-116]() |
| `pylint` | `pylint==4.0.6` | `conftest.py`, `docs`, `extras`, `scrapy`, `tests` [tox.ini:117-126]() |
| `mypy` | `mypy==2.1.0` | `scrapy` and `tests` directories [tox.ini:69-100]() |
| `mypy-tests` | `pytest-mypy-testing` | `tests_typing` directory [tox.ini:101-109]() |

Sources: [tox.ini:69-126](), [.pre-commit-config.yaml:8-37]()

---

## CI/CD Infrastructure

Scrapy uses GitHub Actions to ensure cross-platform compatibility across Ubuntu, macOS, and Windows. Automated checks are triggered on push to `master` and pull requests.

**CI Workflow to Code Mapping**

```mermaid
flowchart LR
    subgraph GitHub_Actions ["GitHub Actions Workflows"]
        ubuntu[".github/workflows/tests-ubuntu.yml"]
        windows[".github/workflows/tests-windows.yml"]
        macos[".github/workflows/tests-macos.yml"]
        checks[".github/workflows/checks.yml"]
    end

    subgraph Tox_Envs ["Tox Environments (tox.ini)"]
        py_env["[testenv]"]
        min_env["[testenv:min]"]
        mypy_env["[testenv:mypy]"]
        pylint_env["[testenv:pylint]"]
        docs_env["[testenv:docs]"]
    end

    ubuntu --> py_env
    ubuntu --> min_env
    windows --> py_env
    macos --> py_env
    checks --> mypy_env
    checks --> pylint_env
    checks --> docs_env
```

Sources: [tox.ini:10-34]()

---

## Test Dependencies and Matrix

### Base Requirements
The `[test-requirements]` block defines the requirements for testing the core framework, including `pytest >= 8.4.1`, `coverage >= 7.10.6`, and `pytest-twisted >= 1.14.3` [tox.ini:37-56]().

### Optional Dependency Matrix
Optional features are tested in the `extra-deps` environment:
- **Media:** `Pillow` for Images [tox.ini:181-181]()
- **Storage:** `boto3` (S3) and `google-cloud-storage` (GCS) [tox.ini:183-185]()
- **Network:** `Twisted[http2]` and `httpx2[http2,socks]` [tox.ini:182-186]()
- **Parsing:** `robotexclusionrulesparser` [tox.ini:189-189]()

Sources: [tox.ini:177-213](), [docs/requirements.txt:1-202]()

---

## Testing and Documentation Utilities

The test suite and documentation build provide several specialized utilities:

- **S3 Testing:** Configured via environment variables like `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` passed into the test environment [tox.ini:61-63]().
- **Type Checking:** Specialized tests for static typing are located in `tests_typing/` using `pytest-mypy-testing` [tox.ini:101-109]() and `mypy` [tox.ini:69-100]().
- **Documentation Requirements:** The documentation build environment uses a detailed set of dependencies including `sphinx`, `sphinx-rtd-theme`, and `sphinx-scrapy` [docs/requirements.txt:130-163]().
- **Custom Sphinx Roles:** Scrapy uses custom roles in `docs/_ext/scrapydocs.py` such as `source_role` to link to GitHub source code and `commit_role` for git hashes [docs/_ext/scrapydocs.py:132-154]().

Sources: [tox.ini:37-109](), [docs/requirements.txt:1-202](), [docs/_ext/scrapydocs.py:132-154]()

---

## Quick Reference: Common Tox Commands

| Task | Command |
|---|---|
| Run all default environments | `tox` |
| Run only the test suite (Python 3.14) | `tox -e py314` |
| Run with minimum deps | `tox -e min` |
| Type check | `tox -e mypy` |
| Lint | `tox -e pylint` |
| Format / pre-commit | `tox -e pre-commit` |
| Build HTML docs | `tox -e docs` |
| Check distribution package | `tox -e twinecheck` |

Sources: [tox.ini:1-34](), [tox.ini:127-135]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [.github/workflows/tests-vcs-deps.yml](.github/workflows/tests-vcs-deps.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [conftest.py](conftest.py)
- [docs/_ext/scrapydocs.py](docs/_ext/scrapydocs.py)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.in](docs/requirements.in)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/topics/download-handlers.rst](docs/topics/download-handlers.rst)
- [scrapy/core/downloader/handlers/_aiohttp.py](scrapy/core/downloader/handlers/_aiohttp.py)
- [scrapy/core/downloader/handlers/_base_http.py](scrapy/core/downloader/handlers/_base_http.py)
- [scrapy/core/downloader/handlers/_base_streaming.py](scrapy/core/downloader/handlers/_base_streaming.py)
- [scrapy/core/downloader/handlers/_httpx.py](scrapy/core/downloader/handlers/_httpx.py)
- [scrapy/utils/_download_handlers.py](scrapy/utils/_download_handlers.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/ignores.txt](tests/ignores.txt)
- [tests/mockserver/dns.py](tests/mockserver/dns.py)
- [tests/mockserver/http.py](tests/mockserver/http.py)
- [tests/mockserver/http_base.py](tests/mockserver/http_base.py)
- [tests/mockserver/http_resources.py](tests/mockserver/http_resources.py)
- [tests/mockserver/simple_https.py](tests/mockserver/simple_https.py)
- [tests/test_downloader_handler_httpx.py](tests/test_downloader_handler_httpx.py)
- [tox.ini](tox.ini)

</details>



This page documents Scrapy's test suite organization, the `tox` environment matrix, pytest configuration, CI/CD pipeline layout, and the testing utilities used to verify framework behavior. It covers how to run tests as a contributor or maintainer.

---

## Overview

Scrapy's tests are managed by **tox** and executed by **pytest**. Tests live in the `tests/` directory and follow the naming convention `test_<module_path>.py`. Doctest-based tests are also collected from the `scrapy/` source tree itself via pytest's `--doctest-modules` flag [[tox.ini:68-68]]().

The test suite is automatically run on Linux, macOS, and Windows against multiple Python versions and dependency sets by GitHub Actions [[.github/workflows/tests-ubuntu.yml:1-114]]().

---

## Test Dependencies

Core test dependencies are declared in `tox.ini` under the `[test-requirements]` section:

[[tox.ini:37-52]]()

| Package | Purpose |
|---|---|
| `pytest` | Core test runner (≥ 8.4.1) [[tox.ini:57-57]]() |
| `pytest-twisted` | Twisted-aware pytest plugin (≥ 1.14.3) [[tox.ini:52-52]]() |
| `pytest-cov` | Coverage integration (≥ 7.0.0) [[tox.ini:47-47]]() |
| `pytest-xdist` | Parallel test execution [[tox.ini:50-50]]() |
| `coverage` | Coverage collection (≥ 7.10.6) [[tox.ini:40-40]]() |
| `pexpect` | Used for testing subprocess interactions [[tox.ini:42-42]]() |
| `pyftpdlib` | Embedded FTP server for FTP handler tests [[tox.ini:44-44]]() |
| `sybil` | Doctest extraction from documentation (≥ 1.3.0) [[tox.ini:51-51]]() |
| `httpx2` | Used for testing `HttpxDownloadHandler` [[tox.ini:84-84]]() |

Sources: [[tox.ini:37-52]](), [[tox.ini:57-57]](), [[tox.ini:84-84]]()

---

## Tox Environments

The environment list is declared in `tox.ini`. The default `tox` invocation includes `pre-commit`, `pylint`, `mypy`, and version-specific `py` environments [[tox.ini:6-34]](). Scrapy uses `tox-uv` for faster environment provisioning [[tox.ini:9-9]]().

**Diagram: tox environment hierarchy**

```mermaid
graph TD
    A["tox"]
    A --> B["pre-commit"]
    A --> C["pylint"]
    A --> D["mypy"]
    A --> E["py{310,311,312,313,314,315}"]

    E --> F["min"]
    E --> G["extra-deps"]
    E --> H["pypy3"]
    E --> I["default-reactor"]
    E --> J["no-reactor"]

    F --> F1["min-extra-deps"]
    F --> F2["min-default-reactor"]
    F --> F3["min-no-reactor"]
    F --> F4["min-botocore"]
    F --> F5["min-pypy3"]

    G --> G1["no-reactor-extra-deps"]
    G --> G2["botocore"]
    G --> G3["pypy3-extra-deps"]

    D --> D1["mypy-tests"]
    A --> TC["twinecheck"]
    A --> DC["docs"]
    A --> DCT["docs-tests"]
    A --> DCL["docs-links"]
    A --> DCC["docs-coverage"]
    A --> V["vcs-deps"]
    A --> BENCH["benchmark"]
```
Sources: [[tox.ini:6-34]]()

### Core Test Environments

| Environment | Description |
|---|---|
| `py{310...315}` | Main test suite for specific Python versions [[tox.ini:26-26]](). |
| `min` | Tests with minimum supported dependency versions (e.g., Twisted 21.7.0, lxml 4.6.4) [[tox.ini:137-168]](). |
| `extra-deps` | Includes optional deps: `Pillow`, `boto3`, `httpx2`, `uvloop`, `google-cloud-storage` [[tox.ini:178-191]](). |
| `pypy3` | Runs on PyPy 3 with specific dependency pins for compatibility [[tox.ini:32-33]](). |
| `no-reactor` | Runs tests without a Twisted reactor initialized [[tox.ini:29-30]](). |
| `default-reactor` | Explicitly tests with the default Twisted reactor [[tox.ini:28-28]](). |
| `vcs-deps` | Tests against development branches of dependencies like Twisted, Pillow, uvloop, and aiohttp [[tox.ini:214-234]](). |
| `benchmark` | Environment for running performance benchmarks [[tox.ini:34-34]](). |

Sources: [[tox.ini:26-34]](), [[tox.ini:137-168]](), [[tox.ini:178-191]](), [[tox.ini:214-234]]()

### Static Analysis and Typing

| Environment | Tool | Configuration |
|---|---|---|
| `pylint` | `pylint==4.0.6` | Runs on `conftest.py`, `docs`, `extras`, `scrapy`, `tests` using Python 3.14 [[tox.ini:118-127]](). |
| `mypy` | `mypy==2.1.0` | Type checks `scrapy` and `tests` using Python 3.10 [[tox.ini:70-100]](). |
| `mypy-tests` | `pytest-mypy-testing` | Executes type-assertion tests in `tests_typing/` using Python 3.10 [[tox.ini:102-109]](). |
| `pre-commit` | `pre-commit` | Runs pre-commit hooks on all files, including `ruff-check`, `ruff-format`, `blacken-docs`, `end-of-file-fixer`, `trailing-whitespace`, `sphinx-lint`, `sphinx-scrapy`, and `zizmor` [[tox.ini:111-116]](), [[.pre-commit-config.yaml:1-38]](). |
| `twinecheck` | `twine==7.0.0` | Builds a source distribution and checks it with `twine` [[tox.ini:128-135]](). |

Sources: [[tox.ini:70-127]](), [[tox.ini:111-116]](), [[tox.ini:128-135]](), [[.pre-commit-config.yaml:1-38]]()

---

## CI/CD Pipeline

Scrapy utilizes GitHub Actions for cross-platform validation. The workflows are split by OS and check type, utilizing `uv` for dependency management [[.github/workflows/tests-ubuntu.yml:125-131]]().

**Diagram: CI Workflow to Code Mapping**

```mermaid
graph LR
    subgraph "GitHub_Actions_Workflows"
        UB[".github/workflows/tests-ubuntu.yml"]
        WIN[".github/workflows/tests-windows.yml"]
        MAC[".github/workflows/tests-macos.yml"]
        CHK[".github/workflows/checks.yml"]
        VCS[".github/workflows/tests-vcs-deps.yml"]
        PUB[".github/workflows/publish.yml"]
        CODE[".github/workflows/codspeed.yml"]
    end

    subgraph "Code_Entities_Tox_Envs"
        PY["toxenv_py"]
        MIN["toxenv_min"]
        MYP["toxenv_mypy"]
        DOC["toxenv_docs"]
        PLT["toxenv_pylint"]
        VCS_DEPS["toxenv_vcs-deps"]
        PRE_COMMIT["toxenv_pre-commit"]
        TWINECHECK["toxenv_twinecheck"]
        BENCHMARK["toxenv_benchmark"]
    end

    UB -- "matrix" --> PY
    UB -- "matrix" --> MIN
    UB -- "matrix" --> PLT
    WIN -- "matrix" --> PY
    WIN -- "matrix" --> MIN
    MAC -- "matrix" --> PY
    MAC -- "matrix" --> MIN
    CHK -- "job" --> MYP
    CHK -- "job" --> DOC
    CHK -- "job" --> PRE_COMMIT
    CHK -- "job" --> TWINECHECK
    VCS -- "job" --> VCS_DEPS
    CODE -- "job" --> BENCHMARK
    PUB -- "job" --> TWINECHECK
```
Sources: [[.github/workflows/tests-ubuntu.yml:31-95]](), [[.github/workflows/checks.yml:30-49]](), [[.github/workflows/tests-windows.yml:31-65]](), [[.github/workflows/tests-macos.yml:31-50]](), [[.github/workflows/tests-vcs-deps.yml:1-40]](), [[.github/workflows/publish.yml:1-40]](), [[.github/workflows/codspeed.yml:1-40]]()

---

## Mock Server and Infrastructure Utilities

For integration testing, Scrapy uses local server implementations to verify network behavior.

### Mock Server Components
Integration tests rely on specialized servers located in `tests/mockserver/`:
- **HTTP/HTTPS**: `tests/mockserver/http.py` and `tests/mockserver/simple_https.py`. The `MockServer` class in `tests/mockserver/http.py` provides a flexible HTTP server for testing various request/response scenarios [[tests/mockserver/http.py:15-16]]().
- **DNS**: `tests/mockserver/dns.py`.
- **Resources**: `tests/mockserver/http_resources.py` defines standard endpoints for testing various HTTP methods and status codes [[tests/mockserver/http_resources.py:1-20]]().
- **MitmProxy**: The `MitmProxy` class in `tests/mockserver/mitm_proxy.py` allows testing Scrapy's proxy capabilities by intercepting and modifying HTTP traffic. It is started as a subprocess and its URL is exposed to tests [[tests/mockserver/mitm_proxy.py:1-20]](). The `conftest.py` fixture `proxy_server` manages the lifecycle of these proxy instances [[conftest.py:100-115]]().

**Diagram: Integration Test Component Interaction**

```mermaid
sequenceDiagram
    participant T as "pytest_suite"
    participant C as "scrapy_core_downloader_Downloader"
    participant M as "mitmproxy_tool"
    participant S as "tests_mockserver_http_MockServer"

    T->>M: "uv_tool_install_mitmproxy"
    T->>S: "MockServer_start()"
    T->>C: "download(Request(mock_url))"
    Note over C,M: Uses mitmproxy via MITMDUMP env
    C->>M: "Forwarded_Request"
    M->>S: "HTTP_GET"
    S-->>M: "HTTP_200_OK"
    M-->>C: "Response"
    T->>S: "stop()"
```
Sources: [[.github/workflows/tests-ubuntu.yml:132-143]](), [[tox.ini:61-61]](), [[tests/mockserver/http.py:1-20]](), [[tests/mockserver/http_resources.py:1-20]](), [[tests/mockserver/mitm_proxy.py:1-20]](), [[conftest.py:100-115]]()

---

## Pytest Configuration and Reactor-Specific Suites

The `conftest.py` file contains global pytest configurations and fixtures.

### Reactor Selection
Scrapy supports different Twisted reactors and can also run without a reactor for certain operations. The `--reactor` command-line option for pytest allows specifying the reactor to use for tests: `asyncio`, `default`, or `none` [[conftest.py:62-70]]().
- `pytest_addoption`: Registers the `--reactor` option [[conftest.py:62-70]]().
- `pytest_configure`: Installs the appropriate reactor or a reactor import hook based on the chosen option [[conftest.py:123-131]](). For `asyncio` and `none` reactors, it sets the asyncio event loop policy [[conftest.py:124-128]](). If `--reactor none` is selected, `install_reactor_import_hook()` is called to prevent accidental reactor imports [[conftest.py:129-130]]().

### Test Collection and Ordering
`conftest.py` also manages test collection and ordering:
- `collect_ignore`: Specifies files and directories to ignore during test collection, including `docs/_ext`, `tests/AsyncCrawlerProcess`, and `tests/benchmarks` if `pytest_codspeed` is not installed [[conftest.py:26-60]](). It also dynamically ignores HTTP/2 and httpx-related files if their dependencies are not met [[conftest.py:47-57]]().
- `_interleave_evenly`: This function reorders tests to distribute "subprocess-heavy" tests (e.g., command-line tests) evenly across the test run, preventing pytest-xdist from clustering them and improving parallelization efficiency [[conftest.py:162-178]]().

### Fixtures
- `fast_engine_heartbeat`: A fixture that shortens the `ExecutionEngine._SLOT_HEARTBEAT_INTERVAL` to 0.1 seconds, speeding up tests that involve the engine waiting for work [[conftest.py:73-81]]().
- `mockserver`: Provides an instance of `tests.mockserver.http.MockServer` for HTTP/HTTPS testing [[conftest.py:85-88]]().
- `_mitm_proxies` and `proxy_server`: Fixtures for managing `MitmProxy` instances, allowing tests to run with different proxy types (e.g., HTTP, SOCKS5) [[conftest.py:91-115]]().

Sources: [[conftest.py:26-70]](), [[conftest.py:73-81]](), [[conftest.py:85-88]](), [[conftest.py:91-115]](), [[conftest.py:123-131]](), [[conftest.py:162-178]]()

---

## Type-Checking Tests

In addition to standard `mypy` static analysis on the codebase, Scrapy includes a specific suite for testing type hints themselves using `pytest-mypy-testing==0.2.0` [[tox.ini:107-107]]().

These tests are located in `tests_typing/` (e.g., `tests_typing/test_http_response.mypy-testing` and `tests_typing/test_http_request.mypy-testing`) and verify that Scrapy's types are correctly inferred by the type checker. The `mypy-tests` tox environment executes these tests specifically using `pytest tests_typing` [[tox.ini:102-109]]().

Sources: [[tox.ini:102-109]](), [[.github/workflows/checks.yml:37-39]]()

---

## Documentation Testing

Scrapy tests its documentation to ensure examples remain functional. This is handled through multiple tox environments:
- `docs`: Builds the documentation using Sphinx [[tox.ini:16]]().
- `docs-tests`: Runs tests against documentation code snippets [[tox.ini:17]]().
- `docs-links`: Verifies that external links in the documentation are valid [[tox.ini:18]]().
- `docs-coverage`: Checks documentation coverage of the API via `sphinx.ext.coverage` [[tox.ini:19]]() [[docs/conf.py:33-33]]().

Documentation requirements are managed via `docs/requirements.in` and compiled into `docs/requirements.txt` [[docs/requirements.in:1-10]]() [[docs/requirements.txt:1-200]]().

Sources: [[tox.ini:16-19]](), [[.github/workflows/checks.yml:41-46]](), [[docs/conf.py:28-36]]()

---

# Page: Contributing to Scrapy

# Contributing to Scrapy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [AUTHORS](AUTHORS)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.rst](README.rst)
- [docs/Makefile](docs/Makefile)
- [docs/_ext/scrapyfixautodoc.py](docs/_ext/scrapyfixautodoc.py)
- [docs/_static/logo.svg](docs/_static/logo.svg)
- [docs/_tests/quotes.html](docs/_tests/quotes.html)
- [docs/_tests/quotes1.html](docs/_tests/quotes1.html)
- [docs/conftest.py](docs/conftest.py)
- [docs/contributing.rst](docs/contributing.rst)
- [docs/faq.rst](docs/faq.rst)
- [docs/intro/install.rst](docs/intro/install.rst)
- [scrapy/__init__.py](scrapy/__init__.py)
- [scrapy/core/downloader/handlers/http.py](scrapy/core/downloader/handlers/http.py)
- [sep/sep-001.rst](sep/sep-001.rst)
- [sep/sep-002.rst](sep/sep-002.rst)
- [sep/sep-003.rst](sep/sep-003.rst)
- [sep/sep-004.rst](sep/sep-004.rst)
- [sep/sep-014.rst](sep/sep-014.rst)
- [sep/sep-016.rst](sep/sep-016.rst)
- [sep/sep-018.rst](sep/sep-018.rst)
- [sep/sep-019.rst](sep/sep-019.rst)
- [sep/sep-020.rst](sep/sep-020.rst)

</details>



This page documents the processes, tools, and infrastructure for contributing code, documentation, and bug reports to the Scrapy project. It covers contribution guidelines, development workflows, code quality tools, testing requirements, and the Scrapy Enhancement Proposals (SEPs) that drive architectural evolution.

## Contribution Overview

Contributing to Scrapy follows a standard GitHub workflow with additional quality checks enforced through pre-commit hooks and specialized test environments. All contributions must pass automated checks before merging. The project utilizes `tox` extensively to manage virtual environments for testing, linting, type checking, and documentation building [tox.ini:1-34]().

### Reporting Bugs and Finding Work
Well-written bug reports are essential for project maintenance. Before reporting, contributors should search open issues and provide a **Minimal, Complete, and Verifiable example** to help developers reproduce the issue. Include environment details, specifically using the output of `scrapy version -v` [docs/contributing.rst:64-79](). Security issues must be reported privately to `scrapy-security@googlegroups.com` rather than via the public tracker [docs/contributing.rst:41-44]().

New contributors can find tasks tagged as **good first issue** or **help wanted** on the GitHub issue tracker [docs/contributing.rst:90-96]().

### Development Setup
Scrapy development requires a modern Python environment (Python 3.10+) [docs/intro/install.rst:12](). Key dependencies include `lxml`, `parsel`, `w3lib`, `twisted`, `cryptography`, and `pyOpenSSL` [docs/intro/install.rst:49-54](). It is recommended to develop within a virtual environment to avoid conflicts with system packages [docs/intro/install.rst:72-74](). Documentation is built using Sphinx with the `sphinx_rtd_theme` [docs/conf.py:65-66]().

Sources: [docs/conf.py:1-172](), [tox.ini:1-35](), [docs/intro/install.rst:1-197](), [docs/contributing.rst:1-160]()

## Code Style and Pre-commit Hooks

The project enforces code style and quality through `pre-commit` hooks. These hooks ensure that every commit meets the project's formatting standards before it is pushed to the repository.

### Automated Checks
Scrapy utilizes several tools to automate code formatting and linting as defined in the pre-commit configuration [.pre-commit-config.yaml:7-37]():
- **Ruff**: Handles both linting (`ruff-check`) and formatting (`ruff-format`) with auto-fix enabled [.pre-commit-config.yaml:11-13]().
- **Blacken-docs**: Formats Python code snippets within documentation files [.pre-commit-config.yaml:14-17]().
- **Pre-commit-hooks**: Includes `end-of-file-fixer` and `trailing-whitespace` [.pre-commit-config.yaml:20-24]().
- **Sphinx-lint**: Specifically checks for syntax errors in reStructuredText (`.rst`) documentation files [.pre-commit-config.yaml:25-28]().
- **Zizmor**: Audits GitHub Actions workflows for security issues [.pre-commit-config.yaml:33-37]().

### Documentation Standards
Documentation is maintained in the `docs/` directory, and the `docs/conf.py` file configures the build process, including `intersphinx` mapping for external libraries like `twisted`, `parsel`, and `attrs` [docs/conf.py:159-176](). Custom roles like `:source:`, `:commit:`, and `:rev:` are used to link directly to GitHub entities [docs/_ext/scrapydocs.py:157-159]().

Sources: [.pre-commit-config.yaml:1-37](), [docs/conf.py:1-174](), [docs/_ext/scrapyfixautodoc.py:1-21]()

## Testing Infrastructure

Scrapy uses `pytest` as its primary testing framework [tox.ini:46](). Contributors are expected to write tests for real scenarios with minimum mocking [docs/contributing.rst:147-151]().

### Test Organization and Tox Environments
Scrapy uses a comprehensive `tox` matrix to ensure compatibility across Python versions and dependency configurations [tox.ini:10-34]():
- **Static Analysis**: Enforced via `tox -e pylint` (using Python 3.14) and `tox -e mypy` [tox.ini:70-126]().
- **Type Checking Tests**: Static type-checking tests are located in `tests_typing/` and run via `tox -e mypy-tests` [tox.ini:102-109]().
- **Minimal Dependency Tests**: The `min` environment tests Scrapy against the lowest supported versions of its dependencies, such as `Twisted==21.7.0` and `lxml==4.6.4` [tox.ini:137-167]().
- **Reactor Testing**: The suite covers various Twisted reactors and protocol-specific environments like `botocore` for S3 testing [tox.ini:24-31]().

### Integration with Twisted
Because Scrapy relies on Twisted, tests often use `pytest-twisted` [tox.ini:52](). The test runner configuration includes specific options for coverage, durations, and doctest modules [tox.ini:68]().

Sources: [tox.ini:1-242](), [docs/intro/install.rst:1-197]()

## Scrapy Enhancement Proposals (SEPs)

Major architectural changes are documented via SEPs in the `sep/` directory. These proposals define the rationale and implementation strategy for significant shifts in the framework.

### SEP to Code Entity Mapping

| SEP | Title | Key Code Entity Impacted |
| :--- | :--- | :--- |
| **SEP-019** | Per-spider settings | `Spider.custom_settings` [sep/sep-019.rst:22-29]() |
| **SEP-018** | Spider Middleware v2 | `process_response`, `process_request`, `process_item` [sep/sep-018.rst:33-65]() |
| **SEP-014** | CrawlSpider v2 | `Rule`, `BaseMatcher`, `RequestExtractor` [sep/sep-014.rst:31-87]() |
| **SEP-020** | Bulk Item Loader | `BulkItemLoader`, `parse_dl` [sep/sep-020.rst:84-130]() |

### Architectural Shifts: Settings and Priorities
SEP-019 introduced a major refactor of how settings are populated. It split the settings logic into two distinct phases to prevent misconceptions about modifying settings after they are populated [sep/sep-019.rst:55-63]():
1. **SettingsLoader**: Used during startup to register settings with specific priorities via `set(name, value, priority)` [sep/sep-019.rst:80-101]().
2. **SettingsReader**: A read-only, "frozen" version used by core components [sep/sep-019.rst:106-121]().

**Settings Priorities defined in SEP-019:**
- **0**: global defaults (in `scrapy.settings.default_settings`) [sep/sep-019.rst:128]().
- **10**: per-command defaults (e.g., `KEEP_ALIVE=True` in shell) [sep/sep-019.rst:129]().
- **20**: project settings (in `settings.py`) [sep/sep-019.rst:130]().
- **30**: per-spider settings (returned by `Spider.custom_settings`) [sep/sep-019.rst:131]().
- **40**: command line arguments [sep/sep-019.rst:132]().

### Proposal to Entity Diagram

Title: SEP to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Per-Spider_Settings_Proposal"["SEP-019: Per-spider settings"]
        "Middleware_Refactor_Proposal"["SEP-018: Spider Middleware v2"]
        "CrawlSpider_v2_Proposal"["SEP-014: CrawlSpider v2"]
        "Bulk_Loader_Proposal"["SEP-020: Bulk Item Loader"]
    end

    subgraph "Code_Entity_Space"
        SettingsLoader["SettingsLoader"]
        SettingsReader["SettingsReader"]
        CustomSettings["Spider.custom_settings"]
        SpiderMiddlewareProcessResponse["SpiderMiddleware.process_response"]
        SpiderMiddlewareProcessRequest["SpiderMiddleware.process_request"]
        SpiderMiddlewareProcessItem["SpiderMiddleware.process_item"]
        RuleEntity["Rule"]
        MatcherEntity["BaseMatcher"]
        RequestExtractor["RequestExtractor"]
        BulkLoader["BulkItemLoader"]
    end

    "Per-Spider_Settings_Proposal" --> SettingsLoader
    "Per-Spider_Settings_Proposal" --> SettingsReader
    "Per-Spider_Settings_Proposal" --> CustomSettings
    "Middleware_Refactor_Proposal" --> SpiderMiddlewareProcessResponse
    "Middleware_Refactor_Proposal" --> SpiderMiddlewareProcessRequest
    "Middleware_Refactor_Proposal" --> SpiderMiddlewareProcessItem
    "CrawlSpider_v2_Proposal" --> RuleEntity
    "CrawlSpider_v2_Proposal" --> MatcherEntity
    "CrawlSpider_v2_Proposal" --> RequestExtractor
    "Bulk_Loader_Proposal" --> BulkLoader
```
Sources: [sep/sep-019.rst:1-155](), [sep/sep-018.rst:1-175](), [sep/sep-014.rst:1-242](), [sep/sep-020.rst:1-130]()

## Pull Request Process

When submitting a Pull Request (PR), contributors must adhere to the standard project guidelines.

### CI/CD Workflow Summary

Title: Automated Quality Assurance Flow
```mermaid
graph LR
    subgraph "Tox_Automation_Suite"
        PreCommit["tox -e pre-commit"]
        PytestEnv["tox -e py312"]
        MypyEnv["tox -e mypy"]
        PylintEnv["tox -e pylint"]
        DocsEnv["tox -e docs"]
        DocsLinksEnv["tox -e docs-links"]
    end

    subgraph "Quality_Gates"
        RuffFormat["ruff-format"]
        RuffCheck["ruff-check"]
        MypyTool["mypy scrapy tests"]
        PytestTool["pytest scrapy tests"]
        DocBuild["sphinx-build"]
        DocLint["sphinx-lint"]
        DocLinkCheck["sphinx-build -b linkcheck"]
    end

    PreCommit --> RuffFormat
    PreCommit --> RuffCheck
    MypyEnv --> MypyTool
    PytestEnv --> PytestTool
    DocsEnv --> DocBuild
    PreCommit --> DocLint
    DocsLinksEnv --> DocLinkCheck
```
The documentation build pipeline is managed by Sphinx and configured in `docs/conf.py` [docs/conf.py:1-188](). The `tox.ini` file defines specific environments for building and checking documentation:
- `docs`: Builds the HTML documentation [tox.ini:16]().
- `docs-tests`: Runs tests specific to the documentation [tox.ini:17]().
- `docs-links`: Checks for broken external links within the documentation [tox.ini:18]().
- `docs-coverage`: Reports on documentation coverage [tox.ini:19]().

The `docs/Makefile` provides common commands for building documentation, such as `make html` or `make linkcheck` [docs/Makefile:1-20]().

Sources: [tox.ini:6-34](), [docs/conf.py:1-188](), [.pre-commit-config.yaml:7-37](), [docs/Makefile:1-20]()

---

# Page: Deprecation and Migration Guide

# Deprecation and Migration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/asyncio.rst](docs/topics/asyncio.rst)
- [docs/topics/coroutines.rst](docs/topics/coroutines.rst)
- [docs/versioning.rst](docs/versioning.rst)
- [scrapy/utils/asyncio.py](scrapy/utils/asyncio.py)
- [scrapy/utils/defer.py](scrapy/utils/defer.py)
- [scrapy/utils/deprecate.py](scrapy/utils/deprecate.py)
- [scrapy/utils/reactor.py](scrapy/utils/reactor.py)
- [tests/test_utils_asyncio.py](tests/test_utils_asyncio.py)
- [tests/test_utils_defer.py](tests/test_utils_defer.py)
- [tests/test_utils_deprecate.py](tests/test_utils_deprecate.py)

</details>



This page documents deprecated APIs in Scrapy, their modern replacements, and strategies for migrating code between versions. The primary migration theme in recent Scrapy versions is the transition from Twisted's `Deferred`-based async model to Python's native `async/await` coroutines, as well as the removal of legacy interfaces and synchronous patterns.

---

## Purpose and Scope

This guide covers:  
- **Deprecated APIs**: Methods, classes, and patterns that are discouraged but still functional.  
- **Removed APIs**: Features that have been fully removed in specific versions.  
- **Async Migration**: Transitioning from `Deferred`-based to coroutine-based APIs.  
- **Breaking Changes**: Backward-incompatible changes by version, including reactor management and security defaults.

---

## The Asyncio and Reactor-less Evolution

Scrapy is undergoing a multi-version transition to modernize its asynchronous core. This includes moving from Twisted `Deferreds` to `asyncio` coroutines and providing support for the latest Python versions.

### Timeline of Major Async Changes

```mermaid
graph LR
    subgraph "Scrapy_2.13.0"
        SpiderStart["Spider.start<br/>method_introduced"]
    end
    
    subgraph "Scrapy_2.15.0"
        ReactorLess["Experimental<br/>Reactor-less_support<br/>TWISTED_REACTOR_ENABLED=False"]
    end
    
    subgraph "Scrapy_2.18.0"
        HttpxHandler["HttpxDownloadHandler<br/>uses_httpx2"]
        TwistedHTTP2["Twisted_HTTP/2_handler<br/>no_longer_experimental"]
        Compression["Brotli/Zstd_always_available"]
    end
```

**Sources**: [docs/news.rst:6-16]()

### Modern Requirements (Scrapy 2.18.0)

The framework has updated its environment support and core dependencies:  
- **Python Support**: Official support for Python 3.10 through 3.15 [pyproject.toml:43-48]().  
- **Compression**: `brotli` and `zstd` support are now required. Brotli and Zstandard-compressed responses are always decoded, and their support is advertised in the `Accept-Encoding` header [docs/news.rst:32-38]().  
- **Asyncio Reactor**: New projects generated with `startproject` have the asyncio reactor configured by default using `twisted.internet.asyncioreactor.AsyncioSelectorReactor`.  
- **Reactor-less Mode**: Experimental support allows running Scrapy without a Twisted reactor by setting `TWISTED_REACTOR_ENABLED = False`. In this mode, `AiohttpDownloadHandler` is the default HTTP download handler [docs/news.rst:39-48]().  

**Sources**: [pyproject.toml:43-48](), [docs/news.rst:32-48]()

---

## Deprecated APIs and Breaking Changes

### Scrapy 2.19.0 Breaking Changes Summary

| Deprecated/Changed Aspect                 | Description and Impact                                      |
|------------------------------------------|-------------------------------------------------------------|
| `Crawler` attributes (`stats`, `engine`, `extensions`) | Now raise `RuntimeError` if accessed before crawl begins. Code checking `if crawler.stats:` before crawl must be updated [docs/news.rst:86-92]() |
| `zope.interface` usage in core components | Removed from classes like `SpiderLoader`, `FeedStorage`; no longer validates interfaces, reducing runtime dependencies [docs/news.rst:66-83]() |
| `ScrapyJSONEncoder`                      | Now serializes `datetime` as ISO 8601; removed `DATE_FORMAT` and `TIME_FORMAT` constants [docs/news.rst:109-118]() |
| `MEMDEBUG_NOTIFY` setting                | Removed; reading it returns `None` instead of empty list [docs/news.rst:130-132]() |
| Item exporter field order                | Exports fields in declaration order (matching item class) instead of population order [docs/news.rst:101-107]() |
| `scrapy.utils.trackref.live_refs`        | Changed to `WeakKeyDictionary`; KeyError raised if no tracked instances [docs/news.rst:122-128]() |
| `scrapy.utils.log.logformatter_adapter()` | Changed argument processing; messages without `args` or placeholders log literal text; `args` tuple is expanded [docs/news.rst:135-146]() |
| `FEEDS` setting keys and `FEED_URI` values | `pathlib.Path` objects are used directly for paths to avoid URI conversion issues [docs/news.rst:148-154]() |
| `scrapy.Selector` and `TextResponse.selector` | No longer forces `html` selector; `JsonResponse` uses `json` selector type and `parsel` determines selector type for others [docs/news.rst:156-161]() |

**Sources**: [docs/news.rst:66-161]()

### Runtime Interface Changes

Scrapy has dropped runtime use of `zope.interface` interface markers in several places. For example:  
- `SpiderLoader` and dummy loader classes no longer declare `ISpiderLoader` [docs/news.rst:66-74]().  
- `FeedStorage` classes no longer declare `IFeedStorage` [docs/news.rst:75-80]().  
- `H2DownloadHandler` no longer checks for `IPolicyForHTTPS` [docs/news.rst:81-83]().

This simplifies dependencies and improves compatibility.

**Sources**: [docs/news.rst:66-83]()

---

## Migration Path: From Deferreds to Coroutines

Scrapy supports native `async def` coroutines in many APIs, moving away from Twisted's `Deferred` objects. Migration improves readability and integration with asyncio ecosystems.

### Async Coroutine Support in Scrapy

The following callables can now be defined as coroutines (`async def`) and use `await`, `async for`, etc.:  
- `Spider.start` (must be an asynchronous generator) [docs/topics/coroutines.rst:19-22]().  
- Request callbacks [docs/topics/coroutines.rst:24-26]().  
- Item pipelines' `process_item` [docs/topics/coroutines.rst:28-29]().  
- Downloader middleware `process_request`, `process_response`, `process_exception` [docs/topics/coroutines.rst:31-37]().  
- Spider middleware `process_spider_output` and `process_start` [docs/topics/coroutines.rst:39-48]().  
- Download handlers' custom methods [docs/topics/coroutines.rst:53-56]().

### Example: Migrating an Item Pipeline

Legacy `Deferred` style calls use complex callback chains:  

```python
class DbPipeline:
    def _update_item(self, data, item):
        adapter = ItemAdapter(item)
        adapter["field"] = data
        return item

    def process_item(self, item):
        adapter = ItemAdapter(item)
        dfd = db.get_some_data(adapter["id"])
        dfd.addCallback(self._update_item, item)
        return dfd
```

Modern coroutine style is simpler and more readable:

```python
class DbPipeline:
    async def process_item(self, item):
        adapter = ItemAdapter(item)
        adapter["field"] = await db.get_some_data(adapter["id"])
        return item
```

```mermaid
graph TD
    subgraph Legacy_Deferred_Pipeline
        A["process_item(item)"] --> B["db.get_some_data(id)"]
        B --> C["Deferred Object"]
        C --> D["addCallback(_update_item, item)"]
    end

    subgraph Modern_Coroutine_Pipeline
        E["async process_item(item)"] --> F["await db.get_some_data(id)"]
        F --> G["update item directly"]
    end
```

**Sources**: [docs/topics/coroutines.rst:148-173]()

### Utility Functions for Migration

The `scrapy.utils.defer` module provides helpful wrappers for interoperation:  

| Function                          | Description                                |
|----------------------------------|--------------------------------------------|
| `deferred_to_future(dfd)`         | Converts a `Deferred` to an `asyncio.Future` for awaiting. [scrapy/utils/defer.py:309-319]() |
| `maybe_deferred_to_future(dfd)`   | Safer conversion supporting multiple reactors. [scrapy/utils/defer.py:322-332]() |
| `deferred_from_coro(coro)`        | Wraps a coroutine in a `Deferred`. [scrapy/utils/defer.py:335-347]() |
| `deferred_f_from_coro_f(coro_func)` | Converts a coroutine function to Deferred-returning function. [scrapy/utils/defer.py:350-362]() |
| `ensure_awaitable(obj)`            | Ensures the object can be `await`-ed. [scrapy/utils/defer.py:365-379]() |

This allows codebases to gradually adopt the coroutine syntax even when using legacy Deferred APIs internally.

**Sources**: [docs/topics/coroutines.rst:86-111](), [scrapy/utils/defer.py:309-379]()

### Deprecated `scrapy.utils.defer` Functions

Several functions in `scrapy.utils.defer` that introduced artificial delays or mimicked `maybeDeferred` behavior are now deprecated. Users should directly use `twisted.internet.defer` functions and explicitly manage delays if needed.

```mermaid
graph TD
    subgraph Deprecated_Functions
        DF1["defer_fail()"] --> DF1_WARN["ScrapyDeprecationWarning: use twisted.internet.defer.fail()"]
        DF2["defer_succeed()"] --> DF2_WARN["ScrapyDeprecationWarning: use twisted.internet.defer.succeed()"]
        DF3["defer_result()"] --> DF3_WARN["ScrapyDeprecationWarning: use twisted.internet.defer.succeed()/fail()"]
        DF4["mustbe_deferred()"] --> DF4_WARN["ScrapyDeprecationWarning: use twisted.internet.defer.maybeDeferred()"]
    end
    DF1_WARN --> DF1_REPLACE["twisted.internet.defer.fail()"]
    DF2_WARN --> DF2_REPLACE["twisted.internet.defer.succeed()"]
    DF3_WARN --> DF3_REPLACE["twisted.internet.defer.succeed()/fail()"]
    DF4_WARN --> DF4_REPLACE["twisted.internet.defer.maybeDeferred()"]
```

- `defer_fail(_failure)`: Deprecated. Use `twisted.internet.defer.fail()` directly. [scrapy/utils/defer.py:48-66]()
- `defer_succeed(result)`: Deprecated. Use `twisted.internet.defer.succeed()` directly. [scrapy/utils/defer.py:69-87]()
- `defer_result(result)`: Deprecated. Use `twisted.internet.defer.succeed()` or `twisted.internet.defer.fail()` directly. [scrapy/utils/defer.py:125-144]()
- `mustbe_deferred(f, *args, **kw)`: Deprecated. Use `twisted.internet.defer.maybeDeferred()` directly. [scrapy/utils/defer.py:160-179]()

These functions were designed to delay callback/errback execution to the next reactor loop, but this behavior can now be achieved with explicit `reactor.callLater` or `sleep` if necessary.

**Sources**: [scrapy/utils/defer.py:48-179](), [tests/test_utils_defer.py:38-76]()

---

## Versioning Policy

Scrapy follows a semantic versioning scheme with three numbers: *A.B.C*:

- **A (Major Version)**: Rarely changes, reserved for very large changes or rewrites.  
- **B (Release Number)**: Introduces new features and possibly backward-incompatible changes (minimized).  
- **C (Bugfix Release Number)**: For bug fixes only.

All releases from 1.0 onward are considered production-ready. Development releases use suffixes like `dev`.

### API Stability

- Methods/functions starting with single underscore `_` are private/internal and may change without notice.  
- Stable APIs retain backward compatibility as much as possible, but new features may be added.

### Deprecation Policy

- Deprecated features remain supported for at least 1 year (multiple releases).  
- Explicit removal is announced in release notes.  
- Warnings help developers migrate before breakage occurs.

**Sources**: [docs/versioning.rst:10-65](), [scrapy/VERSION:1-1]()

---

## Implementation Details: Deprecation Helpers

Scrapy uses internal utilities in `scrapy.utils.deprecate` to manage deprecation warnings and replacement workflows.

### Deprecated Class Wrapper Flow

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant D as "DeprecatedClass (create_deprecated_class)"
    participant W as "warnings.warn"
    participant N as "NewClass"

    U->>D: Instantiate or subclass deprecated class
    activate D
    D->>W: Emit ScrapyDeprecationWarning
    D->>N: Forward call/instance creation
    deactivate D
    N-->>U: Return instance or subclass
```

This mechanism allows:  
- Warning on instantiating deprecated classes.  
- Warning on subclassing deprecated classes once (optional multiple warnings).  
- Maintaining `isinstance` and `issubclass` compatibility with the new class.

### Key Functions in `scrapy.utils.deprecate`

- `create_deprecated_class(name, new_class, ...)` [scrapy/utils/deprecate.py:26-138](): Returns a class wrapper that issues deprecation warnings on use. Internally uses a metaclass to hook into subclassing checks and instantiation.  
- `attribute(obj, oldattr, newattr, version)` [scrapy/utils/deprecate.py:16-23](): Issues a warning when accessing a deprecated attribute.  
- `update_classpath(path)` [scrapy/utils/deprecate.py:158-169](): Updates deprecated string paths to new import paths with a warning, useful for settings entries like `ITEM_PIPELINES`.  
- `method_is_overridden(subclass, base_class, method_name)` [scrapy/utils/deprecate.py:172-175](): Checks if a method in a subclass overrides a base class method (used during migration or deprecation checks).

**Sources**: [scrapy/utils/deprecate.py:16-175](), [tests/test_utils_deprecate.py:26-199]()

---

## Summary of Key File References

| Category              | Key Implementation Files and Lines                   |
|-----------------------|------------------------------------------------------|
| Deprecation Utilities | `scrapy/utils/deprecate.py` [1-175]()                |
| Release Notes         | `docs/news.rst` [1-161]()                             |
| Versioning Policy     | `docs/versioning.rst` [1-65]()                        |
| Current Version       | `scrapy/VERSION` [1-1]()                              |
| Project Dependencies  | `pyproject.toml` [1-35]()                             |
| Asyncio Integration   | `docs/topics/asyncio.rst` [1-187]()                   |
| Coroutine Support     | `docs/topics/coroutines.rst` [1-196]()                |
| Security Policy       | `SECURITY.md` [1-13]()                                |

---

# End of Deprecation and Migration Guide

---

# Page: Glossary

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