<!-- source: DeepWiki mcp.deepwiki.com · repo scrapy/scrapy · page 1 Overview · fetched 2026-11-17 -->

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

