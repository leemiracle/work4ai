# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/guides/avoid_blocking.mdx](docs/guides/avoid_blocking.mdx)
- [docs/guides/code_examples/avoid_blocking/playwright_with_cloakbrowser.py](docs/guides/code_examples/avoid_blocking/playwright_with_cloakbrowser.py)
- [docs/introduction/01_setting_up.mdx](docs/introduction/01_setting_up.mdx)
- [docs/introduction/03_adding_more_urls.mdx](docs/introduction/03_adding_more_urls.mdx)
- [docs/introduction/08_refactoring.mdx](docs/introduction/08_refactoring.mdx)
- [docs/introduction/09_running_in_cloud.mdx](docs/introduction/09_running_in_cloud.mdx)
- [pyproject.toml](pyproject.toml)
- [src/crawlee/__init__.py](src/crawlee/__init__.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [uv.lock](uv.lock)

</details>



This document provides a high-level introduction to the Crawlee Python framework, covering its purpose, core architecture, and major system components. As a parent page, it introduces core concepts and links out to detailed child pages for specific sub-topics.

## Purpose and Scope

Crawlee is a web scraping and browser automation library designed to help developers build reliable, production-grade web scrapers in Python [README.md:9-26](). It provides end-to-end functionality for crawling websites, extracting data, and storing results, while handling technical complexities such as HTTP communication, browser automation, request queueing, error handling, and resource management.

For deeper technical details, refer to the child pages:
- For installation, package extras, and quick-start guides, see [Getting Started](#1.1).
- For package layout, public exports, and lazy-loading mechanisms, see [Package Structure and Public API](#1.2).
- For release history, versioning policies, and migration guides, see [Upgrading and Versioning](#1.3).

Sources: [README.md:1-26](), [pyproject.toml:1-13]()

## What is Crawlee?

Crawlee is a production-ready framework that abstracts away common web scraping challenges [README.md:26-28](). At its core, the framework provides:

- **Unified crawling interface**: Consistent APIs across HTTP-based and browser-based crawlers.
- **Automatic parallelization**: Dynamic concurrency management via `AutoscaledPool` based on real-time system resource monitoring.
- **Built-in resilience**: Automatic retries, session rotation, proxy management, and error tracking.
- **Persistent storage**: Queue-based URL management and multiple storage backends (FileSystem, SQL, Redis, Memory).
- **Type safety**: Complete type hint coverage for improved developer experience and static analysis [pyproject.toml:14-26]().

The framework targets Python 3.10 through 3.15 and leverages modern `asyncio` patterns throughout [pyproject.toml:13-24]().

Sources: [README.md:26-29](), [pyproject.toml:13-50](), [src/crawlee/__init__.py:1-21]()

## System Architecture

The following diagram illustrates how major components and subsystems within Crawlee interact:

```mermaid
graph TB
    subgraph "UserSpace"
        CLI["_cli.py"]
        UserCode["main.py"]
    end
    
    subgraph "CrawlerLayer"
        BasicCrawler["BasicCrawler<br/>_basic_crawler.py"]
        BeautifulSoup["BeautifulSoupCrawler<br/>_beautifulsoup_crawler.py"]
        Playwright["PlaywrightCrawler<br/>_playwright_crawler.py"]
        Adaptive["AdaptivePlaywrightCrawler<br/>_adaptive_playwright_crawler.py"]
    end
    
    subgraph "RequestManagement"
        Request["Request<br/>_request.py"]
        RequestQueue["RequestQueue<br/>_request_queue.py"]
    end
    
    subgraph "Engines"
        HttpClient["HttpClient<br/>_base.py"]
        BrowserPool["BrowserPool<br/>_browser_pool.py"]
    end
    
    subgraph "StorageLayer"
        Dataset["Dataset<br/>_dataset.py"]
        KeyValueStore["KeyValueStore<br/>_key_value_store.py"]
        StorageClient["StorageClient<br/>_storage_client.py"]
    end
    
    subgraph "CoreServices"
        ServiceLocator["service_locator<br/>_service_locator.py"]
        Configuration["Configuration<br/>_configuration.py"]
        AutoscaledPool["AutoscaledPool<br/>_autoscaled_pool.py"]
    end
    
    CLI --> UserCode
    UserCode --> BeautifulSoup
    UserCode --> Playwright
    UserCode --> Adaptive
    
    BeautifulSoup --> BasicCrawler
    Playwright --> BasicCrawler
    Adaptive --> Playwright
    
    BasicCrawler --> Request
    BasicCrawler --> RequestQueue
    BasicCrawler --> AutoscaledPool
    
    BeautifulSoup --> HttpClient
    Playwright --> BrowserPool
    
    BasicCrawler --> Dataset
    BasicCrawler --> KeyValueStore
    
    Dataset --> StorageClient
    KeyValueStore --> StorageClient
    RequestQueue --> StorageClient
    
    ServiceLocator --> Configuration
    ServiceLocator --> StorageClient
    BasicCrawler --> ServiceLocator
```

Sources: [src/crawlee/__init__.py:1-21](), [pyproject.toml:136-138]()

## Architecture Layers

Crawlee is organized into modular architectural layers separating concerns from user interfaces down to core storage and autoscaling backends:

```mermaid
graph TB
    subgraph "LayerInterface"
        UserScript["User Crawler Script"]
        CrawleeCLI["crawlee CLI<br/>src/crawlee/_cli.py"]
    end
    
    subgraph "LayerCrawlers"
        BasicCrawler["BasicCrawler<br/>src/crawlee/crawlers/_basic_crawler.py"]
        BeautifulSoupCrawler["BeautifulSoupCrawler<br/>src/crawlee/crawlers/_beautifulsoup_crawler.py"]
        PlaywrightCrawler["PlaywrightCrawler<br/>src/crawlee/crawlers/_playwright_crawler.py"]
        AdaptivePlaywrightCrawler["AdaptivePlaywrightCrawler<br/>src/crawlee/crawlers/_adaptive_playwright_crawler.py"]
    end
    
    subgraph "LayerRequest"
        Request["Request<br/>src/crawlee/_request.py"]
        Router["Router<br/>src/crawlee/routers/_router.py"]
        SessionPool["SessionPool<br/>src/crawlee/sessions/_session_pool.py"]
    end
    
    subgraph "LayerEngines"
        ImpitHttpClient["ImpitHttpClient<br/>src/crawlee/http_clients/_impit_http_client.py"]
        BrowserPool["BrowserPool<br/>src/crawlee/browsers/_browser_pool.py"]
    end
    
    subgraph "LayerStorage"
        RequestQueue["RequestQueue<br/>src/crawlee/storages/_request_queue.py"]
        Dataset["Dataset<br/>src/crawlee/storages/_dataset.py"]
        KeyValueStore["KeyValueStore<br/>src/crawlee/storages/_key_value_store.py"]
        StorageClient["StorageClient<br/>src/crawlee/storages/_storage_client.py"]
    end
    
    subgraph "LayerAutoscaling"
        AutoscaledPool["AutoscaledPool<br/>src/crawlee/_autoscaling/_autoscaled_pool.py"]
        SystemStatus["SystemStatus<br/>src/crawlee/_autoscaling/_system_status.py"]
    end
    
    subgraph "LayerCore"
        ServiceLocator["service_locator<br/>src/crawlee/_service_locator.py"]
        Configuration["Configuration<br/>src/crawlee/_configuration.py"]
    end
    
    UserScript --> BasicCrawler
    UserScript --> BeautifulSoupCrawler
    UserScript --> PlaywrightCrawler
    UserScript --> AdaptivePlaywrightCrawler
    CrawleeCLI -.-> UserScript
    
    BeautifulSoupCrawler --> BasicCrawler
    PlaywrightCrawler --> BasicCrawler
    AdaptivePlaywrightCrawler --> PlaywrightCrawler
    
    BasicCrawler --> Request
    BasicCrawler --> Router
    BasicCrawler --> SessionPool
    
    BeautifulSoupCrawler --> ImpitHttpClient
    PlaywrightCrawler --> BrowserPool
    
    BasicCrawler --> RequestQueue
    BasicCrawler --> Dataset
    BasicCrawler --> KeyValueStore
    
    RequestQueue --> StorageClient
    Dataset --> StorageClient
    KeyValueStore --> StorageClient
    
    BasicCrawler --> AutoscaledPool
    AutoscaledPool --> SystemStatus
    
    BasicCrawler --> ServiceLocator
    ServiceLocator --> Configuration
    ServiceLocator --> StorageClient
```

Sources: [src/crawlee/crawlers/](), [src/crawlee/storages/](), [src/crawlee/_autoscaling/](), [src/crawlee/_service_locator.py]()

## Child Pages

For detailed documentation, guides, and package information, please proceed to the child pages:

- **[Getting Started](#1.1)** — Covers installation instructions, optional dependency extras (`[all]`, `[playwright]`, `[beautifulsoup]`, etc.), quick-start scripts, and project initialization using the `crawlee` CLI [README.md:34-80](), [docs/introduction/01_setting_up.mdx]().
- **[Package Structure and Public API](#1.2)** — Details the layout of `src/crawlee`, module exports in `__init__.py` files, optional dependency groupings in `pyproject.toml`, and the lazy-import mechanism [src/crawlee/__init__.py:1-21](), [pyproject.toml:37-101]().
- **[Upgrading and Versioning](#1.3)** — Outlines release versioning (targeting v1.x stability), changelog practices, breaking changes, and migration notes for users coming from earlier versions or alternative libraries like Scrapy [CHANGELOG.md:1-25](), [pyproject.toml:5-10]().

Sources: [README.md:34-80](), [pyproject.toml:5-101](), [src/crawlee/__init__.py:1-21](), [CHANGELOG.md:1-25]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/deployment/google_cloud_run.mdx](docs/deployment/google_cloud_run.mdx)
- [docs/examples/add_data_to_dataset.mdx](docs/examples/add_data_to_dataset.mdx)
- [docs/guides/avoid_blocking.mdx](docs/guides/avoid_blocking.mdx)
- [docs/guides/code_examples/avoid_blocking/playwright_with_cloakbrowser.py](docs/guides/code_examples/avoid_blocking/playwright_with_cloakbrowser.py)
- [docs/introduction/01_setting_up.mdx](docs/introduction/01_setting_up.mdx)
- [docs/introduction/02_first_crawler.mdx](docs/introduction/02_first_crawler.mdx)
- [docs/introduction/03_adding_more_urls.mdx](docs/introduction/03_adding_more_urls.mdx)
- [docs/introduction/08_refactoring.mdx](docs/introduction/08_refactoring.mdx)
- [docs/introduction/09_running_in_cloud.mdx](docs/introduction/09_running_in_cloud.mdx)
- [pyproject.toml](pyproject.toml)
- [src/crawlee/__init__.py](src/crawlee/__init__.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [uv.lock](uv.lock)
- [website/versioned_docs/version-0.6/deployment/google_cloud_run.mdx](website/versioned_docs/version-0.6/deployment/google_cloud_run.mdx)
- [website/versioned_docs/version-0.6/examples/add_data_to_dataset.mdx](website/versioned_docs/version-0.6/examples/add_data_to_dataset.mdx)
- [website/versioned_docs/version-0.6/introduction/01_setting_up.mdx](website/versioned_docs/version-0.6/introduction/01_setting_up.mdx)

</details>



## Purpose and Scope
This document serves as the primary technical entry point for new users of the `crawlee-python` framework. It covers system requirements, installation methods, optional package extras, project bootstrapping via the `crawlee` CLI, core abstractions (`Request`, `RequestQueue`, crawlers, and context pipelines), runnable quick-start examples, and cloud deployment paths.

Sources: `README.md:26-31`, `docs/introduction/01_setting_up.mdx:11-15`

---

## 1. Installation and Package Extras
`crawlee` requires Python 3.10 or higher. The core package provides foundational crawling primitives, while specialized clients, parsers, and storage backends are packaged as optional extras to minimize runtime footprint.

### Core Dependencies and Extras
The core package depends on foundational libraries such as `async-timeout`, `cachetools`, `impit`, `proclimits`, `pydantic`, and `yarl`. Optional extras defined in project configuration enable specific features:

* `beautifulsoup`: Installs `beautifulsoup4` and `html5lib` for static HTML parsing.
* `parsel`: Installs `parsel` for XPath and CSS selector extraction.
* `playwright`: Installs `playwright` along with fingerprinting libraries (`apify_fingerprint_datapoints`, `browserforge`) for headless browser automation.
* `curl-impersonate`: Installs `curl-cffi` for TLS fingerprint impersonation.
* `cli`: Installs `cookiecutter`, `inquirer`, `rich`, and `typer` for project scaffolding.
* `all`: Installs all optional crawler, storage, telemetry, and CLI extras.

### Installation Commands
```sh
# Basic installation of core package
python -m pip install crawlee

# Full installation including all optional extras
python -m pip install 'crawlee[all]'

# Install specific extras
python -m pip install 'crawlee[beautifulsoup,playwright]'
```

After installing the `playwright` extra, browser binaries must be downloaded locally:
```sh
playwright install
```

Verify installation success by querying the package version exported in `src/crawlee/__init__.py`:
```sh
python -c 'import crawlee; print(crawlee.__version__)'
```

Sources: `pyproject.toml:13-50`, `pyproject.toml:52-101`, `README.md:34-56`, `docs/introduction/01_setting_up.mdx:13-93`

---

## 2. Project Bootstrap via Crawlee CLI
The `crawlee` package registers a console script entrypoint pointing to `crawlee._cli:cli`. Developers can bootstrap new projects interactively using `uvx` or direct CLI execution.

```sh
# Bootstrap a new project using uvx and the cli extra
uvx 'crawlee[cli]' create my-crawler

# Or using an existing local installation
crawlee create my_crawler
```

The CLI prompts the user for template options (crawler type, HTTP client, package manager) and generates a self-contained project structure with a pre-configured virtual environment, `src/main.py`, and routing logic.

Sources: `pyproject.toml:103-104`, `README.md:60-80`, `docs/introduction/01_setting_up.mdx:102-131`

---

## 3. Core Architecture and Abstractions
Understanding Crawlee requires mapping conceptual crawling goals to concrete Python classes and execution flows.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Where to go?"] --> B["Request Queue"]
    C["What to do?"] --> D["Request Handler"]
    E["Extract Data"] --> F["Dataset Storage"]
    end

    subgraph "Code Entity Space"
    B --> RQ["RequestQueue"]
    RQ --> REQ["Request"]
    D --> CTX["BasicCrawlingContext / BeautifulSoupCrawlingContext"]
    CTX --> CB["BeautifulSoupCrawler.router.default_handler"]
    CB --> PUSH["context.push_data()"]
    CB --> ENQ["context.enqueue_links()"]
    PUSH --> DS["Dataset"]
    end

    style RQ fill:none,stroke:#000,stroke-width:2px
    style REQ fill:none,stroke:#000,stroke-width:2px
    style CTX fill:none,stroke:#000,stroke-width:2px
    style CB fill:none,stroke:#000,stroke-width:2px
    style PUSH fill:none,stroke:#000,stroke-width:2px
    style ENQ fill:none,stroke:#000,stroke-width:2px
    style DS fill:none,stroke:#000,stroke-width:2px
```
Sources: `docs/introduction/02_first_crawler.mdx:15-38`, `docs/introduction/03_adding_more_urls.mdx:23-34`, `src/crawlee/__init__.py:3-5`

---

## 4. Quick-Start Examples
The following reference implementation demonstrates a complete `BeautifulSoupCrawler` lifecycle, handling URL fetching, soup parsing, data persistence, and recursive link enqueuing.

```python
import asyncio

from crawlee.crawlers import BeautifulSoupCrawler, BeautifulSoupCrawlingContext


async def main() -> None:
    crawler = BeautifulSoupCrawler(
        # Limit the crawl to max requests for safety during testing
        max_requests_per_crawl=10,
    )

    # Define the default request handler invoked for every Request
    @crawler.router.default_handler
    async def request_handler(context: BeautifulSoupCrawlingContext) -> None:
        context.log.info(f'Processing {context.request.url} ...')

        # Extract structured data from the parsed DOM
        data = {
            'url': context.request.url,
            'title': context.soup.title.string if context.soup.title else None,
        }

        # Push dictionary records to the default Dataset
        await context.push_data(data)

        # Recursively discover and enqueue same-domain links
        await context.enqueue_links()

    # Execute the crawler with seed URLs
    await crawler.run(['https://crawlee.dev'])


if __name__ == '__main__':
    asyncio.run(main())
```

### Execution Flow Pipeline
```mermaid
graph TD
    Start["crawler.run(['https://crawlee.dev'])"] --> AddReq["RequestQueue.add_request()"]
    AddReq --> Fetch["HttpClient fetches URL"]
    Fetch --> Parse["Parses HTML (BeautifulSoup / Parsel)"]
    Parse --> Invoke["Invoke request_handler(context)"]
    Invoke --> Push["context.push_data(data)"]
    Invoke --> Enqueue["context.enqueue_links()"]
    Enqueue --> Deduplicate["RequestQueue deduplicates via unique_key"]
    Deduplicate --> AddReq
```
Sources: `README.md:86-125`, `docs/introduction/02_first_crawler.mdx:39-85`, `docs/introduction/03_adding_more_urls.mdx:23-92`

---

## 5. Cloud Deployment and Apify Integration
Crawlee is designed to run locally or scale horizontally in serverless cloud environments. When deploying to the Apify platform, storages are wired automatically to cloud-backed equivalents using the `apify` SDK.

To enable cloud synchronization, wrap the main execution block in the `Actor` asynchronous context manager:

```python
import asyncio
from apify import Actor
from crawlee.crawlers import BeautifulSoupCrawler, BeautifulSoupCrawlingContext


async def main() -> None:
    async with Actor():
        crawler = BeautifulSoupCrawler(max_requests_per_crawl=10)

        @crawler.router.default_handler
        async def request_handler(context: BeautifulSoupCrawlingContext) -> None:
            await context.push_data({'url': context.request.url})

        await crawler.run(['https://crawlee.dev'])


if __name__ == '__main__':
    asyncio.run(main())
```

The `Actor` context manager inspects environment variables (such as `APIFY_IS_AT_HOME`) to transparently switch storage backends from local memory/file-system storage to the Apify Platform API, while maintaining identical local execution semantics.

Sources: `docs/introduction/09_running_in_cloud.mdx:25-66`

---

# Page: Package Structure and Public API

# Package Structure and Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/guides/code_examples/running_in_web_server/crawler.py](docs/guides/code_examples/running_in_web_server/crawler.py)
- [pyproject.toml](pyproject.toml)
- [src/crawlee/__init__.py](src/crawlee/__init__.py)
- [src/crawlee/_utils/time.py](src/crawlee/_utils/time.py)
- [src/crawlee/_utils/try_import.py](src/crawlee/_utils/try_import.py)
- [src/crawlee/browsers/__init__.py](src/crawlee/browsers/__init__.py)
- [src/crawlee/browsers/_browser_controller.py](src/crawlee/browsers/_browser_controller.py)
- [src/crawlee/crawlers/__init__.py](src/crawlee/crawlers/__init__.py)
- [src/crawlee/crawlers/_adaptive_playwright/__init__.py](src/crawlee/crawlers/_adaptive_playwright/__init__.py)
- [src/crawlee/crawlers/_beautifulsoup/__init__.py](src/crawlee/crawlers/_beautifulsoup/__init__.py)
- [src/crawlee/crawlers/_parsel/__init__.py](src/crawlee/crawlers/_parsel/__init__.py)
- [src/crawlee/crawlers/_playwright/__init__.py](src/crawlee/crawlers/_playwright/__init__.py)
- [src/crawlee/crawlers/_pydantic_ai/__init__.py](src/crawlee/crawlers/_pydantic_ai/__init__.py)
- [src/crawlee/crawlers/_pydantic_ai/_direct_extractor.py](src/crawlee/crawlers/_pydantic_ai/_direct_extractor.py)
- [src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py](src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py)
- [src/crawlee/crawlers/_stagehand/__init__.py](src/crawlee/crawlers/_stagehand/__init__.py)
- [src/crawlee/http_clients/__init__.py](src/crawlee/http_clients/__init__.py)
- [src/crawlee/storage_clients/__init__.py](src/crawlee/storage_clients/__init__.py)
- [src/crawlee/storage_clients/_redis/_client_mixin.py](src/crawlee/storage_clients/_redis/_client_mixin.py)
- [tests/unit/_utils/test_try_import.py](tests/unit/_utils/test_try_import.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides a technical mapping of the `src/crawlee` package layout, its public export structures across package `__init__` modules, the optional dependency extras defined in `pyproject.toml`, and the lazy-import mechanism powered by `try_import` and `ImportWrapper`. Understanding this structure is essential for navigating the codebase, managing optional dependencies, and inspecting public API boundaries.

Sources: [src/crawlee/__init__.py:1-21](), [pyproject.toml:52-101]()

---

## Package Layout and Module Organization

The `crawlee` Python package is structured into core components, storage clients, browser management utilities, HTTP clients, and specialized crawlers. The directory tree under `src/crawlee` organizes these concerns into distinct submodules and packages.

```mermaid
graph TD
    Root[""src/crawlee""] --> Init[""__init__.py""]
    Root --> Crawlers[""crawlers/""]
    Root --> Browsers[""browsers/""]
    Root --> HttpClients[""http_clients/""]
    Root --> StorageClients[""storage_clients/""]
    Root --> Utils[""__utils__/""]
    
    Crawlers --> CrawlersInit[""__init__.py""]
    Crawlers --> BasicCrawler[""_basic.py""]
    Crawlers --> PlaywrightCrawler[""_playwright.py""]
    
    Browsers --> BrowsersInit[""__init__.py""]
    Browsers --> BrowserPool[""_browser_pool.py""]
    
    HttpClients --> HttpClientsInit[""__init__.py""]
    HttpClients --> ImpitClient[""_impit.py""]
    
    Utils --> TryImport[""try_import.py""]
```

The core package initialization in `src/crawlee/__init__.py` exposes top-level utility classes and primitives such as `Request`, `RequestOptions`, `RequestState`, `ConcurrencySettings`, and `service_locator` [src/crawlee/__init__.py:3-20]().

Sources: [src/crawlee/__init__.py:1-21](), [src/crawlee/crawlers/__init__.py:1-10](), [src/crawlee/browsers/__init__.py:1-6]()

---

## Optional Dependency Extras

Crawlee manages heavy or specialized third-party dependencies (such as Playwright, SQLAlchemy, Redis, and OpenTelemetry) using optional dependency extras declared in `pyproject.toml`. These extras allow users to install only the components required for their scraping pipelines.

| Extra Name | Target Submodule / Feature | Key Dependencies |
| :--- | :--- | :--- |
| `playwright` | `crawlee.browsers`, `crawlee.crawlers` | `playwright`, `apify_fingerprint_datapoints`, `browserforge` [pyproject.toml:73-73]() |
| `beautifulsoup` | `crawlee.crawlers` | `beautifulsoup4`, `html5lib` [pyproject.toml:63-63]() |
| `parsel` | `crawlee.crawlers` | `parsel` [pyproject.toml:72-72]() |
| `adaptive-crawler` | `crawlee.crawlers._adaptive_playwright` | `playwright`, `rapidfuzz`, `scikit-learn`, `browserforge` [pyproject.toml:54-61]() |
| `stagehand` | `crawlee.crawlers._stagehand` | `stagehand`, `playwright`, `browserforge` [pyproject.toml:86-91]() |
| `pydantic-ai` | `crawlee.crawlers._pydantic_ai` | `pydantic-ai-slim`, `parsel`, `lxml` [pyproject.toml:62-62]() |
| `curl-impersonate` | `crawlee.http_clients` | `curl-cffi` [pyproject.toml:70-70]() |
| `httpx` | `crawlee.http_clients` | `httpx`, `browserforge` [pyproject.toml:71-71]() |
| `sql_sqlite` / `sql_postgres` / `sql_mysql` | Storage Backends | `sqlalchemy`, `aiosqlite` / `asyncpg` / `aiomysql` [pyproject.toml:82-100]() |
| `redis` | Storage Backends | `redis[hiredis]` [pyproject.toml:101-101]() |
| `otel` | Observability | `opentelemetry-api`, `opentelemetry-sdk` [pyproject.toml:74-81]() |
| `cli` | CLI and Templates | `typer`, `rich`, `cookiecutter`, `inquirer` [pyproject.toml:64-69]() |

Sources: [pyproject.toml:52-101]()

---

## The `try_import` Lazy-Import Mechanism

To prevent `ImportError` or `ModuleNotFoundError` when optional dependencies (like Playwright or SQLAlchemy) are omitted, Crawlee implements a runtime lazy-import wrapper mechanism in `src/crawlee/_utils/try_import.py`. 

### Implementation Details

1. **`try_import` Context Manager**: Wraps import statements inside a `try...except ImportError` block [src/crawlee/_utils/try_import.py:15-38](). If a `ModuleNotFoundError` occurs and an `extra_name` is provided, it intercepts the exception, formats an install hint message (e.g., `Install the optional 'playwright' extra to use it: pip install 'crawlee[playwright]'`), and binds `FailedImport` placeholder objects to the requested symbol names in `sys.modules[module_name]` [src/crawlee/_utils/try_import.py:39-44]().
2. **`install_import_hook` and `ImportWrapper`**: Replaces the module's `__class__` with `ImportWrapper` (a subclass of `ModuleType`) [src/crawlee/_utils/try_import.py:55-58](). When client code attempts to access an attribute that resolved to a `FailedImport`, `ImportWrapper.__getattribute__` intercepts the access and raises a descriptive `ImportError` containing the installation instructions [src/crawlee/_utils/try_import.py:68-77]().

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Mod as "Module (__init__.py)"
    participant Hook as "ImportWrapper"
    participant TryImp as "try_import"

    User->>Mod: "from crawlee.crawlers import PlaywrightCrawler"
    Note over Mod,TryImp: "If 'playwright' package is missing"
    TryImp->>Mod: "Catch ModuleNotFoundError"
    Mod->>TryImp: "Assign FailedImport('... pip install crawlee[playwright]') to sys.modules"
    User->>Hook: "Access PlaywrightCrawler attribute"
    Hook->>Hook: "__getattribute__ detects FailedImport"
    Hook-->>User: "Raise ImportError with install instructions"
```

Sources: [src/crawlee/_utils/try_import.py:1-77](), [src/crawlee/crawlers/__init__.py:1-38]()

---

# Page: Upgrading and Versioning

# Upgrading and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/code_examples/scrapy_migration/crawlee_quotes.py](docs/guides/code_examples/scrapy_migration/crawlee_quotes.py)
- [docs/guides/code_examples/scrapy_migration/scrapy_concurrency.py](docs/guides/code_examples/scrapy_migration/scrapy_concurrency.py)
- [docs/guides/code_examples/scrapy_migration/scrapy_export.py](docs/guides/code_examples/scrapy_migration/scrapy_export.py)
- [docs/guides/code_examples/scrapy_migration/scrapy_proxy.py](docs/guides/code_examples/scrapy_migration/scrapy_proxy.py)
- [docs/guides/code_examples/scrapy_migration/scrapy_throttling.py](docs/guides/code_examples/scrapy_migration/scrapy_throttling.py)
- [docs/guides/code_examples/session_management/multi_sessions_http.py](docs/guides/code_examples/session_management/multi_sessions_http.py)
- [docs/guides/code_examples/storage_clients/registering_storage_clients_example.py](docs/guides/code_examples/storage_clients/registering_storage_clients_example.py)
- [docs/upgrading/upgrading_to_v0x.md](docs/upgrading/upgrading_to_v0x.md)
- [docs/upgrading/upgrading_to_v1.md](docs/upgrading/upgrading_to_v1.md)
- [src/crawlee/_log_config.py](src/crawlee/_log_config.py)
- [src/crawlee/events/__init__.py](src/crawlee/events/__init__.py)
- [src/crawlee/request_loaders/_request_list.py](src/crawlee/request_loaders/_request_list.py)
- [src/crawlee/storage_clients/_base/_request_queue_client.py](src/crawlee/storage_clients/_base/_request_queue_client.py)
- [src/crawlee/storage_clients/_file_system/_request_queue_client.py](src/crawlee/storage_clients/_file_system/_request_queue_client.py)
- [src/crawlee/storage_clients/_memory/_request_queue_client.py](src/crawlee/storage_clients/_memory/_request_queue_client.py)
- [src/crawlee/storage_clients/models.py](src/crawlee/storage_clients/models.py)
- [tests/unit/request_loaders/test_request_list.py](tests/unit/request_loaders/test_request_list.py)
- [tests/unit/storage_clients/_memory/test_memory_dataset_client.py](tests/unit/storage_clients/_memory/test_memory_dataset_client.py)
- [tests/unit/storage_clients/_memory/test_memory_rq_client.py](tests/unit/storage_clients/_memory/test_memory_rq_client.py)
- [tests/unit/storages/test_request_manager_tandem.py](tests/unit/storages/test_request_manager_tandem.py)

</details>



## Purpose and Scope
This page documents release versioning policies, breaking changes, and comprehensive migration paths across major versions of Crawlee for Python. It details the transition from v0.x iterations to v1.0, highlighting key modifications in storage clients, default HTTP clients, naming conventions, and provides guidance for developers migrating existing architectures (such as Scrapy projects) into Crawlee.

Sources:
- `docs/upgrading/upgrading_to_v1.md` [docs/upgrading/upgrading_to_v1.md:1-183]()
- `docs/upgrading/upgrading_to_v0x.md` [docs/upgrading/upgrading_to_v0x.md:1-174]()

---

## Release Versioning Policy
Crawlee for Python adheres to Semantic Versioning (SemVer) principles (`MAJOR.MINOR.PATCH`):
- **MAJOR version** (`v1.0.0`) introduces incompatible API changes, architectural rewrites, or removal of deprecated interfaces.
- **MINOR version** (`v0.6.0`, `v0.5.0`) introduces new features, functional enhancements, and backward-compatible deprecations.
- **PATCH version** (`v1.0.1`) provides bug fixes, security patches, and performance refinements without altering public signatures.

Sources:
- `docs/upgrading/upgrading_to_v1.md` [docs/upgrading/upgrading_to_v1.md:1-10]()

---

## Upgrading to v1.0

Version 1.0 introduces breaking changes focused on consistency, simplification of storage clients, and performance updates.

### 1. Terminology: Playwright vs. Fingerprinting Contexts
The term "browser" is now split into two distinct definitions:
- **Playwright Context**: Refers to browser binaries managed by Playwright (`chromium`, `firefox`, `webkit`, `edge`).
- **Fingerprinting Context**: Refers to profiles supported by fingerprint generators (`chrome`, `firefox`, `safari`, `edge`).

```python
from crawlee.fingerprint_suite import HeaderGeneratorOptions

# v1.0 Usage
HeaderGeneratorOptions(browsers=['chrome', 'safari'])
```

### 2. Default HTTP Client (`ImpitHttpClient`)
Crawlee v1.0 replaces `HttpxHttpClient` with `ImpitHttpClient` (backed by the `impit` library) as the default network transport layer. To retain `HttpxHttpClient`, install optional dependencies and pass the client explicitly:
```bash
pip install 'crawlee[httpx]'
```
```python
from crawlee.crawlers import HttpCrawler
from crawlee.http_clients import HttpxHttpClient

client = HttpxHttpClient()
crawler = HttpCrawler(http_client=client)
```

### 3. Storage API Streamlining
Storage classes (`Dataset`, `KeyValueStore`, and `RequestQueue`) have been updated:
- **Constructors**: `from_storage_object` has been removed; use `.open(name=..., id=...)` [docs/upgrading/upgrading_to_v1.md:73-89]().
- **Metadata Inspection**: `get_info` and `.storage_object` have been replaced by `get_metadata()` [docs/upgrading/upgrading_to_v1.md:74-90]().
- **New Operations**: `purge()` clears content while retaining metadata [docs/upgrading/upgrading_to_v1.md:68-83](). `Dataset.export_to()` replaces `write_to_json` and `write_to_csv` [docs/upgrading/upgrading_to_v1.md:76]().

### 4. Storage Client Architectural Split
`MemoryStorageClient` no longer handles file system persistence internally. Persistence is now explicitly delegated:
- `MemoryStorageClient`: In-memory storage only [docs/upgrading/upgrading_to_v1.md:124]().
- `FileSystemStorageClient`: On-disk persistence with memory caching [docs/upgrading/upgrading_to_v1.md:125]().

```mermaid
graph TD
    subgraph "StorageClient Architecture"
        SC[StorageClient] --> MSC[MemoryStorageClient]
        SC --> FSC[FileSystemStorageClient]
        MSC --> |"InMemory only"| MemStore[InMemory DataStructures]
        FSC --> |"Disk + Cache"| FileStore[File System Path]
    end
```
Sources:
- `docs/upgrading/upgrading_to_v1.md` [docs/upgrading/upgrading_to_v1.md:1-183]()
- `src/crawlee/storage_clients/models.py` [src/crawlee/storage_clients/models.py:20-79]()

---

## Upgrading across v0.x Releases

### Upgrading to v0.6
- **`HttpCrawlerOptions` Removal**: Consolidated into `BasicCrawlerOptions`. Unique options like `additional_http_error_status_codes` moved directly to `BasicCrawlerOptions` [docs/upgrading/upgrading_to_v0x.md:12-14]().
- **Session Cookies**: `Session.cookies` now uses `SessionCookies` and `CookieJar` for multi-domain support [docs/upgrading/upgrading_to_v0x.md:21-24]().
- **Playwright Persistent Contexts**: `PlaywrightCrawler` and `PlaywrightBrowserPlugin` use persistent browser contexts by default, accepting a `user_data_dir` parameter [docs/upgrading/upgrading_to_v0x.md:25-29]().
- **Drop Hungarian Notation**: Abstract classes dropped the `Base` prefix (`BaseStorageClient` -> `StorageClient`, `BaseBrowserController` -> `BrowserController`) [docs/upgrading/upgrading_to_v0x.md:38-44]().

### Upgrading to v0.5
- **Sub-package Consolidation**: Crawlers (`AbstractHttpCrawler`, `BasicCrawler`, `PlaywrightCrawler`, etc.) moved to `crawlee.crawlers` [docs/upgrading/upgrading_to_v0x.md:54-58](). Storage clients moved to `crawlee.storage_clients` [docs/upgrading/upgrading_to_v0x.md:66-70]().
- **Request Managers**: `RequestProvider` interface renamed to `RequestLoader` / `RequestManager`. `RequestList` implements `RequestLoader` and integrates via `RequestManagerTandem` [docs/upgrading/upgrading_to_v0x.md:110-117]().

Sources:
- `docs/upgrading/upgrading_to_v0x.md` [docs/upgrading/upgrading_to_v0x.md:1-174]()

---

## Migrating from Scrapy to Crawlee

Developers migrating from Scrapy can map concepts directly to Crawlee primitives:

| Scrapy Concept | Crawlee Equivalent | Implementation Details |
| :--- | :--- | :--- |
| `Spider` | Router & Handlers | `Router.default_handler` or `@router.handler('label')` |
| `Request` / `Response` | `Request` & `CrawlingContext` | `Request.from_url(url)` passed to `RequestQueue` or `RequestList` |
| `Item Pipeline` | `Dataset` & Custom async functions | `await Dataset.push_data({...})` |
| `DOWNLOADER_MIDDLEWARES` | `HttpClient`, `SessionPool`, `ProxyConfiguration` | Custom `HttpClient` implementations, `SessionPool` rotation [src/crawlee/request_loaders/_request_list.py:32-53]() |
| `AUTOTHROTTLE_ENABLED` | `AutoscaledPool` & Throttling | Dynamic concurrency tuning based on system load metrics |

```mermaid
graph TD
    subgraph "Scrapy to Crawlee Mapping"
        ScrapySpider[Scrapy Spider] --> CrawleeRouter[Router System]
        ScrapyPipeline[Scrapy Item Pipeline] --> CrawleeDataset[Dataset]
        ScrapyScheduler[Scrapy Scheduler] --> CrawleeQueue[RequestQueue / RequestList]
        ScrapyDownloader[Scrapy Downloader / Middlewares] --> CrawleeClient[HttpClient / SessionPool / ProxyConfiguration]
    end
```

Sources:
- `src/crawlee/request_loaders/_request_list.py` [src/crawlee/request_loaders/_request_list.py:32-80]()
- `tests/unit/request_loaders/test_request_list.py` [tests/unit/request_loaders/test_request_list.py:7-172]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/architecture_overview.mdx](docs/guides/architecture_overview.mdx)
- [docs/guides/code_examples/http_clients/parsel_httpx_example.py](docs/guides/code_examples/http_clients/parsel_httpx_example.py)
- [docs/guides/code_examples/http_headers/set_headers.py](docs/guides/code_examples/http_headers/set_headers.py)
- [docs/guides/http_clients.mdx](docs/guides/http_clients.mdx)
- [docs/guides/http_headers.mdx](docs/guides/http_headers.mdx)
- [src/crawlee/_types.py](src/crawlee/_types.py)
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py](src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py)
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py](src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py)
- [src/crawlee/crawlers/_basic/_basic_crawler.py](src/crawlee/crawlers/_basic/_basic_crawler.py)
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py](src/crawlee/crawlers/_playwright/_playwright_crawler.py)
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py](tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py)
- [tests/unit/crawlers/_basic/test_basic_crawler.py](tests/unit/crawlers/_basic/test_basic_crawler.py)
- [tests/unit/crawlers/_http/test_http_crawler.py](tests/unit/crawlers/_http/test_http_crawler.py)
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py](tests/unit/crawlers/_playwright/test_playwright_crawler.py)

</details>



## Purpose and Scope

This page explains how Crawlee Python's major components fit together and interact. The framework is organized into several interconnected subsystems:

- **Crawling Framework**: `BasicCrawler` [src/crawlee/crawlers/_basic/_basic_crawler.py:65]() and its HTTP/browser-based subclasses that orchestrate the request processing lifecycle
- **Storage System**: Persistent storage for requests, data, and key-value pairs with pluggable backend implementations
- **Request Management**: Queue/list systems for managing URLs to crawl
- **Autoscaling System**: Dynamic concurrency adjustment based on system resource monitoring
- **Session & Proxy Management**: Session pooling and proxy rotation for managing crawler identity
- **Configuration & Services**: Global configuration and service locator pattern for dependency injection

This page focuses on the high-level architecture and core patterns. For detailed information, see the respective child pages:
- Configuration and Service Locator → [Configuration and Service Locator](#2.1)
- Request Routing and Handlers → [Request Routing and Handlers](#2.2)
- Statistics, Logging and Observability → [Statistics, Logging and Observability](#2.3)
- Utilities and Helpers → [Utilities and Helpers](#2.4)

## Overall System Architecture

Crawlee Python is organized into layered subsystems that work together to provide a complete web crawling framework:

**System Component Overview**

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["crawlee CLI<br/>Project scaffolding"]
        UserCode["User Request Handlers<br/>@crawler.router.default_handler"]
    end
    
    subgraph "Core Crawling Framework"
        BasicCrawler["BasicCrawler<br/>━━━━━━━━━━━━<br/>Request lifecycle<br/>Error handling<br/>Statistics<br/>Router"]
        HttpCrawlers["HTTP Crawlers<br/>━━━━━━━━━━━━<br/>BeautifulSoupCrawler<br/>ParselCrawler<br/>HttpCrawler"]
        PlaywrightCrawler["PlaywrightCrawler<br/>━━━━━━━━━━━━<br/>Browser automation<br/>JavaScript execution"]
        AdaptiveCrawler["AdaptivePlaywrightCrawler<br/>━━━━━━━━━━━━<br/>HTTP/Browser switching"]
    end
    
    subgraph "Request Management"
        RequestQueue["RequestQueue<br/>Persistent queue"]
        RequestList["RequestList<br/>In-memory list"]
        RequestObj["Request<br/>━━━━━━━━━━━━<br/>url, method, headers<br/>user_data, state"]
        RobotsTxt["RobotsTxtFile<br/>robots.txt compliance"]
    end
    
    subgraph "HTTP & Browser Layer"
        HttpClient["HttpClient<br/>━━━━━━━━━━━━<br/>ImpitHttpClient<br/>HttpxHttpClient<br/>CurlImpersonateHttpClient"]
        BrowserPool["BrowserPool<br/>━━━━━━━━━━━━<br/>Playwright instance mgmt<br/>Page limits"]
        Fingerprint["FingerprintGenerator<br/>Header generation"]
    end
    
    subgraph "Storage System"
        StorageClient["StorageClient<br/>Abstract interface"]
        Dataset["Dataset<br/>Tabular data"]
        KVStore["KeyValueStore<br/>Key-value pairs"]
        Backends["Storage Backends<br/>━━━━━━━━━━━━<br/>FileSystem<br/>Memory<br/>SQL<br/>Redis"]
    end
    
    subgraph "Autoscaling & Monitoring"
        AutoscaledPool["AutoscaledPool<br/>━━━━━━━━━━━━<br/>Dynamic concurrency<br/>Task orchestration"]
        SystemStatus["SystemStatus<br/>Resource monitoring"]
        Snapshotter["Snapshotter<br/>CPU/Memory/EventLoop"]
        EventManager["EventManager<br/>Event pub/sub"]
    end
    
    subgraph "Session & Proxy"
        SessionPool["SessionPool<br/>Session rotation"]
        ProxyConfig["ProxyConfiguration<br/>Proxy rotation"]
    end
    
    subgraph "Configuration"
        ServiceLocator["service_locator<br/>Global registry"]
        Configuration["Configuration<br/>Environment vars"]
    end
    
    CLI --> UserCode
    UserCode --> BasicCrawler
    
    BasicCrawler --> HttpCrawlers
    BasicCrawler --> PlaywrightCrawler
    PlaywrightCrawler --> AdaptiveCrawler
    
    BasicCrawler --> RequestQueue
    BasicCrawler --> RequestList
    BasicCrawler --> RequestObj
    BasicCrawler --> RobotsTxt
    
    HttpCrawlers --> HttpClient
    PlaywrightCrawler --> BrowserPool
    PlaywrightCrawler --> Fingerprint
    AdaptiveCrawler --> HttpClient
    AdaptiveCrawler --> BrowserPool
    
    RequestQueue --> StorageClient
    Dataset --> StorageClient
    KVStore --> StorageClient
    StorageClient --> Backends
    
    BasicCrawler --> AutoscaledPool
    AutoscaledPool --> SystemStatus
    SystemStatus --> Snapshotter
    BasicCrawler --> EventManager
    
    BasicCrawler --> SessionPool
    BasicCrawler --> ProxyConfig
    
    BasicCrawler --> ServiceLocator
    ServiceLocator --> Configuration
    ServiceLocator --> StorageClient
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:247-270]()
- [src/crawlee/_service_locator.py:14-126]()

## Core Architectural Patterns

Crawlee Python is built on several key architectural patterns:

| Pattern | Purpose | Key Classes | Subsystem |
|---------|---------|-------------|-----------|
| **Service Locator** | Global registry for shared services | `ServiceLocator`, `service_locator` [src/crawlee/_service_locator.py:14-126]() | Configuration & Services |
| **ContextPipeline** | Composable request processing stages | `ContextPipeline`, context types [src/crawlee/crawlers/_basic/_context_pipeline.py]() | Crawling Framework |
| **Async Context Managers** | Resource lifecycle management | `AsyncExitStack`, storage classes | All subsystems |
| **Event-Driven** | Decoupled component communication | `EventManager`, `Event` enum [src/crawlee/events/_types.py]() | Event System |
| **Storage Abstraction** | Pluggable storage backends | `StorageClient`, implementations [src/crawlee/storage_clients/_base/_storage_client.py]() | Storage System |
| **Router Pattern** | Label-based request routing | `Router`, decorators [src/crawlee/router.py]() | Request Management |
| **Autoscaling** | Dynamic concurrency adjustment | `AutoscaledPool`, `SystemStatus` [src/crawlee/_autoscaling/_autoscaled_pool.py]() | Autoscaling & Monitoring |

These patterns work together to enable modularity, testability, extensibility, resource safety via async context managers, and component decoupling.

**Sources:**
- [src/crawlee/_service_locator.py:14-126]()
- [src/crawlee/crawlers/_basic/_context_pipeline.py]()
- [src/crawlee/events/_local_event_manager.py]()
- [src/crawlee/storage_clients/_base/_storage_client.py]()
- [src/crawlee/router.py]()
- [src/crawlee/_autoscaling/_autoscaled_pool.py]()

## Configuration and Service Locator

For detailed documentation on the configuration system, dependency injection, global vs crawler-specific settings, and storage client registration, see [Configuration and Service Locator](#2.1).

**Sources:**
- [src/crawlee/_service_locator.py:14-126]()
- [src/crawlee/configuration.py]()

## Request Routing and Handlers

For detailed documentation on the `Router` system, label-based routing, default handlers, error handlers, failed request handlers, and the `RequestHandlerRunResult` pattern, see [Request Routing and Handlers](#2.2).

**Sources:**
- [src/crawlee/router.py]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:65]()

## Statistics, Logging and Observability

For detailed documentation on the `Statistics` collector, error tracker, error snapshotter, logging configuration, and OpenTelemetry instrumentation of crawlers, see [Statistics, Logging and Observability](#2.3).

**Sources:**
- [src/crawlee/statistics/_statistics.py]()
- [src/crawlee/_log_config.py]()

## Utilities and Helpers

For detailed documentation on the `src/crawlee/_utils` toolbox including URL and public-suffix handling, `robots.txt` parsing [src/crawlee/_utils/robots.py](), HTML-to-text, file/byte-size helpers, recurring tasks [src/crawlee/_utils/recurring_task.py](), recoverable state, and wait helpers [src/crawlee/_utils/wait.py](), see [Utilities and Helpers](#2.4).

**Sources:**
- [src/crawlee/_utils/robots.py]()
- [src/crawlee/_utils/recurring_task.py]()
- [src/crawlee/_utils/wait.py]()

---

# Page: Configuration and Service Locator

# Configuration and Service Locator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/_autoscaling/_types.py](src/crawlee/_autoscaling/_types.py)
- [src/crawlee/_autoscaling/snapshotter.py](src/crawlee/_autoscaling/snapshotter.py)
- [src/crawlee/_service_locator.py](src/crawlee/_service_locator.py)
- [src/crawlee/configuration.py](src/crawlee/configuration.py)
- [src/crawlee/request_loaders/_request_loader.py](src/crawlee/request_loaders/_request_loader.py)
- [tests/unit/_autoscaling/test_snapshotter.py](tests/unit/_autoscaling/test_snapshotter.py)
- [tests/unit/_autoscaling/test_system_status.py](tests/unit/_autoscaling/test_system_status.py)
- [tests/unit/test_configuration.py](tests/unit/test_configuration.py)
- [tests/unit/test_service_locator.py](tests/unit/test_service_locator.py)

</details>



## Purpose and Scope

This document describes the `Configuration` class and the service locator pattern in Crawlee Python. The `Configuration` class provides a centralized location for all framework settings, while the service locator (`ServiceLocator`) manages global instances of key framework components. Together, they enable dependency injection and global state management throughout Crawlee.

For information about specific storage implementations, see [Storage System](#4). For details on autoscaling configuration parameters, see [System Monitoring](#7.2).

---

## Configuration Class

The `Configuration` class (`src/crawlee/configuration.py:20-235`) is a Pydantic `BaseSettings` that stores all configurable parameters for the Crawlee framework. It provides default values for all settings and supports configuration via environment variables prefixed with `CRAWLEE_`.

```python
from crawlee.configuration import Configuration

# Use default configuration
config = Configuration()

# Override specific settings
config = Configuration(
    memory_mbytes=4096,
    max_used_cpu_ratio=0.8,
)

# Environment variables work automatically
# CRAWLEE_MEMORY_MBYTES=4096 python my_crawler.py
```

### Configuration Parameters

The configuration parameters are organized into several functional categories:

| Category | Parameters | Purpose |
|----------|-----------|---------|
| **System Resources** | `memory_mbytes`, `available_memory_ratio`, `max_used_cpu_ratio`, `max_used_memory_ratio`, `max_event_loop_delay`, `max_client_errors` | Control autoscaling and resource monitoring thresholds |
| **Storage** | `purge_on_start` | Configure storage behavior on startup (`src/crawlee/configuration.py:79-88`) |
| **Browser** | `default_browser_path`, `disable_browser_sandbox` | Control browser execution for Playwright-based crawlers (`src/crawlee/configuration.py:38-65`) |
| **Events** | `persist_state_interval`, `system_info_interval` | Control event emission timing (`src/crawlee/configuration.py:90-113`) |
| **Operations** | `internal_timeout`, `log_level` | General operational settings (`src/crawlee/configuration.py:35-77`) |

**Configuration Architecture**

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>(CRAWLEE_* prefix)"]
        CodeConfig["Code Instantiation<br/>Configuration(...)"]
        Defaults["Default Values<br/>(in class definition)"]
    end
    
    subgraph "Configuration Class"
        PydanticSettings["BaseSettings<br/>(Pydantic)"]
        
        subgraph "Parameter Categories"
            SystemRes["System Resources<br/>memory_mbytes<br/>max_used_cpu_ratio<br/>available_memory_ratio"]
            Storage["Storage<br/>purge_on_start"]
            Browser["Browser<br/>default_browser_path<br/>disable_browser_sandbox"]
            Events["Events<br/>persist_state_interval<br/>system_info_interval"]
        end
    end
    
    subgraph "Consumers"
        Snapshotter["Snapshotter<br/>from_config()"]
        StorageClients["Storage Clients<br/>configuration parameter"]
        EventManager["EventManager<br/>interval settings"]
        Crawlers["Crawlers<br/>browser settings"]
    end
    
    EnvVars --> PydanticSettings
    CodeConfig --> PydanticSettings
    Defaults --> PydanticSettings
    
    PydanticSettings --> SystemRes
    PydanticSettings --> Storage
    PydanticSettings --> Browser
    PydanticSettings --> Events
    
    SystemRes --> Snapshotter
    Storage --> StorageClients
    Events --> EventManager
    Browser --> Crawlers
```

Sources: [src/crawlee/configuration.py:20-234](), [src/crawlee/_autoscaling/snapshotter.py:116-142]()

### Environment Variable Support

All configuration parameters can be set via environment variables. The naming convention is:
- Use `CRAWLEE_` prefix
- Convert parameter name to uppercase
- Use underscores for word separation

For example:
- `memory_mbytes` → `CRAWLEE_MEMORY_MBYTES`
- `max_used_cpu_ratio` → `CRAWLEE_MAX_USED_CPU_RATIO`

Some parameters also support legacy `APIFY_` or `ACTOR_` prefixed variables for backward compatibility (`src/crawlee/configuration.py:40-46`, `src/crawlee/configuration.py:167-174`).

The `AliasChoices` validation is used for parameters supporting multiple environment variable names (`src/crawlee/configuration.py:40-46`, `src/crawlee/configuration.py:167-174`).

Sources: [src/crawlee/configuration.py:20-234]()

---

## Service Locator Pattern

The `ServiceLocator` class (`src/crawlee/_service_locator.py:20-132`) provides a global registry for framework components, implementing a dependency injection pattern that allows components to access shared instances without explicit passing through constructors. This is exposed via the `service_locator` singleton object (`src/crawlee/_service_locator.py:135`).

**Service Locator Architecture**

```mermaid
graph TB
    subgraph "Service Locator (Global Singleton)"
        ServiceLocator["ServiceLocator<br/>service_locator"]
        
        subgraph "Registered Services"
            Config["Configuration<br/>get_configuration()<br/>set_configuration()"]
            StorageClient["StorageClient<br/>get_storage_client()<br/>set_storage_client()"]
            EventManager["EventManager<br/>get_event_manager()<br/>set_event_manager()"]
            StorageInstanceMgr["StorageInstanceManager<br/>storage_instance_manager"]
        end
    end
    
    subgraph "Service Consumers"
        Crawlers["Crawlers<br/>BasicCrawler<br/>HttpCrawler<br/>PlaywrightCrawler"]
        Storages["Storages<br/>Dataset<br/>RequestQueue<br/>KeyValueStore"]
        Autoscaling["Autoscaling<br/>Snapshotter<br/>SystemStatus<br/>AutoscaledPool"]
        StorageClients["Storage Clients<br/>MemoryStorageClient<br/>FileSystemStorageClient"]
    end
    
    ServiceLocator --> Config
    ServiceLocator --> StorageClient
    ServiceLocator --> EventManager
    ServiceLocator --> StorageInstanceMgr
    
    Crawlers --> ServiceLocator
    Storages --> ServiceLocator
    Autoscaling --> ServiceLocator
    StorageClients --> ServiceLocator
```

Sources: [src/crawlee/_service_locator.py:20-135](), [src/crawlee/_autoscaling/snapshotter.py:122]()

### Registered Services

The service locator manages the following services:

| Service | Access Method | Registration Method | Description |
|---------|--------------|-------------------|-------------|
| **Configuration** | `get_configuration()` (`src/crawlee/_service_locator.py:38`) | `set_configuration(configuration)` (`src/crawlee/_service_locator.py:46`) | Global configuration settings |
| **Storage Client** | `get_storage_client()` (`src/crawlee/_service_locator.py:93`) | `set_storage_client(storage_client)` (`src/crawlee/_service_locator.py:106`) | Storage backend implementation |
| **Event Manager** | `get_event_manager()` (`src/crawlee/_service_locator.py:63`) | `set_event_manager(event_manager)` (`src/crawlee/_service_locator.py:76`) | Event system for crawler lifecycle |
| **Storage Instance Manager** | `storage_instance_manager` property (`src/crawlee/_service_locator.py:123`) | Auto-initialized (`src/crawlee/_service_locator.py:126`) | Manages storage instance caching |

Usage example:

```python
from crawlee import service_locator
from crawlee.storage_clients import MemoryStorageClient

# Access global configuration
config = service_locator.get_configuration()

# Register a storage client globally
storage_client = MemoryStorageClient()
service_locator.set_storage_client(storage_client)

# Access the registered storage client
client = service_locator.get_storage_client()
```

Sources: [src/crawlee/_service_locator.py:20-135]()

---

## Configuration Access Patterns

Components can access configuration in several ways, following a precedence hierarchy from most specific to most general.

**Configuration Access Hierarchy**

```mermaid
graph TB
    subgraph "Configuration Sources (Highest to Lowest Precedence)"
        ExplicitParam["1. Explicit Parameter<br/>storage_client=client<br/>configuration=config"]
        ServiceLocator["2. Service Locator<br/>service_locator.get_configuration()<br/>service_locator.get_storage_client()"]
    end
    
    subgraph "Usage Patterns"
        CrawlerInit["Crawler.__init__()<br/>BasicCrawler<br/>HttpCrawler<br/>PlaywrightCrawler"]
        ComponentInit["Component.from_config()<br/>Snapshotter.from_config()"]
    end
    
    ExplicitParam --> CrawlerInit
    ServiceLocator --> CrawlerInit
    
    ServiceLocator --> ComponentInit
    
    CrawlerInit -.fallback.-> ServiceLocator
```

Sources: [src/crawlee/_autoscaling/snapshotter.py:122]()

### Pattern 1: Explicit Parameters

Components accept `configuration` and `storage_client` parameters for maximum control, allowing users to override global settings per runner or component.

### Pattern 2: Service Locator Fallback

When explicit parameters are not provided, components fall back to the service locator via methods like `service_locator.get_configuration()` (`src/crawlee/_service_locator.py:38`) and `service_locator.get_storage_client()` (`src/crawlee/_service_locator.py:93`).

### Pattern 3: Component Initialization

Components like `Snapshotter` use a `from_config()` class method that accepts an optional configuration or pulls from the service locator if omitted (`src/crawlee/_autoscaling/snapshotter.py:116-122`).

Sources: [src/crawlee/_service_locator.py:38-105](), [src/crawlee/_autoscaling/snapshotter.py:116-122]()

---

## Storage Client Registration

Storage clients can be registered globally via `service_locator.set_storage_client()` (`src/crawlee/_service_locator.py:106`), passed explicitly to crawlers, or instantiated locally for specific data handlers. If a conflict occurs (i.e., overwriting an already fetched service), a `ServiceConflictError` is raised (`src/crawlee/_service_locator.py:119`).

Sources: [src/crawlee/_service_locator.py:93-122](), [src/crawlee/errors.py:7]()

---

## Testing Considerations

In tests, the service locator and storage instance manager are commonly reset or configured fresh using fixtures to ensure test isolation and prevent cache pollution between test cases, as seen in `tests/unit/test_service_locator.py` and `tests/unit/_autoscaling/test_snapshotter.py`.

Sources: [tests/unit/test_service_locator.py:1-97](), [tests/unit/_autoscaling/test_snapshotter.py:59-64]()

---

# Page: Request Routing and Handlers

# Request Routing and Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/code_examples/error_handling/change_handle_error_status.py](docs/guides/code_examples/error_handling/change_handle_error_status.py)
- [docs/guides/code_examples/error_handling/disable_retry.py](docs/guides/code_examples/error_handling/disable_retry.py)
- [docs/guides/code_examples/error_handling/handle_proxy_error.py](docs/guides/code_examples/error_handling/handle_proxy_error.py)
- [docs/guides/code_examples/request_router/router_middleware.py](docs/guides/code_examples/request_router/router_middleware.py)
- [docs/guides/error_handling.mdx](docs/guides/error_handling.mdx)
- [docs/guides/request_router.mdx](docs/guides/request_router.mdx)
- [src/crawlee/router.py](src/crawlee/router.py)
- [tests/unit/test_router.py](tests/unit/test_router.py)

</details>



## Purpose and Scope

This document describes the request routing system and handler functions in Crawlee, which form the core interface between the crawler framework and user-defined crawling logic. It covers:

- The `Router` system for label-based request routing and middleware execution [src/crawlee/router.py:20-127]()
- Request handler functions and their signatures [src/crawlee/router.py:16]()
- Error handling hooks (`error_handler`, `failed_request_handler`) [src/crawlee/crawlers/_basic/_basic_crawler.py:655-673]()
- Pre-navigation hooks for setup before page loads [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:128-141]()
- The `RequestHandlerRunResult` pattern for managing context helper calls [src/crawlee/_types.py:261-339]()

For information about the broader request lifecycle and state management, see [Request Data Model and Lifecycle](#3.1). For details on specific crawler implementations, see [Crawler Classes](#5).

---

## Router System

The `Router` is responsible for dispatching incoming requests to appropriate handler functions based on the request's `label` field. Each crawler instance has a `router` property that can be configured with multiple handlers.

### Router Architecture

Diagram: Router Request Dispatch Flow
```mermaid
graph TB
    Request["Request<br/>label: str | None<br/>user_data: dict"]
    Router["Router&lt;TCrawlingContext&gt;<br/>src/crawlee/router.py"]
    DefaultHandler["default_handler()<br/>Callable"]
    LabeledHandler1["handler('detail')<br/>Callable"]
    LabeledHandler2["handler('listing')<br/>Callable"]
    Middleware["use()<br/>Middleware Chain"]
    
    Request -->|"fetch from queue"| Router
    Router -->|"execute middlewares"| Middleware
    Middleware -->|"label = None or unmatched"| DefaultHandler
    Middleware -->|"label = 'detail'"| LabeledHandler1
    Middleware -->|"label = 'listing'"| LabeledHandler2
    
    DefaultHandler --> Execute["Execute Handler<br/>with CrawlingContext"]
    LabeledHandler1 --> Execute
    LabeledHandler2 --> Execute
```
Sources: [src/crawlee/router.py:20-127](), [src/crawlee/crawlers/_basic/_basic_crawler.py:516-528]()

### Handler Registration

Handlers can be registered using decorators provided by the `Router` class (`src/crawlee/router.py:20`):

**1. Passing a Router instance to the crawler constructor:**

```python
from crawlee.router import Router

router = Router[PlaywrightCrawlingContext]()

@router.default_handler
async def default_handler(context: PlaywrightCrawlingContext) -> None:
    # Handle request
    pass

crawler = PlaywrightCrawler(request_handler=router)
```

**2. Using the crawler's router property:**

```python
crawler = PlaywrightCrawler()

@crawler.router.default_handler
async def default_handler(context: PlaywrightCrawlingContext) -> None:
    # Handle request
    pass

@crawler.router.handler('detail')
async def detail_handler(context: PlaywrightCrawlingContext) -> None:
    # Handle detail page
    pass
```

Sources: [src/crawlee/router.py:68-97](), [src/crawlee/crawlers/_basic/_basic_crawler.py:406-411]()

### Label-Based Routing

Requests are routed to handlers based on their `label` field. When adding requests, you can specify a label:

```python
await context.add_requests([
    Request.from_url('https://example.com/detail', label='detail'),
    Request.from_url('https://example.com/listing', label='listing'),
])
```

The router (`src/crawlee/router.py:107-128`) will:
1. Execute any registered middleware functions sequentially [src/crawlee/router.py:109-110]()
2. Check if a handler exists for the request's label [src/crawlee/router.py:113-121]()
3. If found, execute that handler [src/crawlee/router.py:124]()
4. If not found (or label is `None`), execute the `default_handler` [src/crawlee/router.py:113-119]()
5. If no `default_handler` exists and no matching label is found, raise a `RuntimeError` [src/crawlee/router.py:114-117]()

Sources: [src/crawlee/router.py:107-127](), [tests/unit/test_router.py:30-93]()

### Middleware Support

Middlewares are functions registered via `router.use()` (`src/crawlee/router.py:99-105`) that execute before any handler or default handler on every request. If a middleware raises an exception, the execution chain is interrupted [src/crawlee/router.py:109-110]().

Sources: [src/crawlee/router.py:99-105](), [tests/unit/test_router.py:121-207]()

---

## Request Handler Functions

Request handlers are the primary user-defined functions that process each crawled page. They receive a context object containing the request, response, and helper methods.

### Handler Signature and Context Types

Diagram: Crawling Context Hierarchy in Code Space
```mermaid
graph LR
    BasicCrawler["BasicCrawler<br/>src/crawlee/crawlers/_basic/_basic_crawler.py"] -->|"provides"| BasicCrawlingContext
    HttpCrawler["HttpCrawler<br/>ParselCrawler"] -->|"provides"| ParsedHttpCrawlingContext
    PlaywrightCrawler["PlaywrightCrawler"] -->|"provides"| PlaywrightCrawlingContext
    AdaptiveCrawler["AdaptivePlaywrightCrawler"] -->|"provides"| AdaptivePlaywrightCrawlingContext
    
    BasicCrawlingContext["BasicCrawlingContext<br/>src/crawlee/_types.py"]
    ParsedHttpCrawlingContext["ParsedHttpCrawlingContext<br/>src/crawlee/_types.py"]
    PlaywrightCrawlingContext["PlaywrightCrawlingContext<br/>src/crawlee/_types.py"]
    AdaptivePlaywrightCrawlingContext["AdaptivePlaywrightCrawlingContext<br/>src/crawlee/_types.py"]
    
    BasicCrawlingContext -.->|"extends"| ParsedHttpCrawlingContext
    BasicCrawlingContext -.->|"extends"| PlaywrightCrawlingContext
    BasicCrawlingContext -.->|"extends"| AdaptivePlaywrightCrawlingContext
```
Sources: [src/crawlee/_types.py:515-629](), [src/crawlee/crawlers/_basic/_basic_crawler.py:224-226]()

### Handler Function Signature

All handlers must be asynchronous functions matching the `RequestHandler` type alias:

```python
RequestHandler = Callable[[TCrawlingContext], Awaitable[None]]
```

The context provides:
- **Request data**: `context.request` (URL, headers, user_data, etc.)
- **Session info**: `context.session` (cookies, proxy info)
- **Logging**: `context.log` (logger instance)
- **Storage helpers**: `context.push_data()`, `context.get_key_value_store()`
- **Request queueing**: `context.add_requests()`, `context.enqueue_links()`
- **HTTP client**: `context.send_request()` (for making additional HTTP requests)

Sources: [src/crawlee/router.py:16](), [tests/unit/crawlers/_basic/test_basic_crawler.py:55-56]()

### Handler Execution Flow

Diagram: Request Handler Execution Lifecycle
```mermaid
sequenceDiagram
    participant AP as AutoscaledPool
    participant BC as BasicCrawler
    participant CP as ContextPipeline
    participant Router as Router
    participant Handler as RequestHandler
    participant RHR as RequestHandlerRunResult
    
    AP->>BC: Run task for request
    BC->>CP: Process through pipeline
    CP->>CP: open_page / make_http_request
    CP->>CP: navigate / parse_response
    CP-->>BC: Yield CrawlingContext
    BC->>RHR: Create RequestHandlerRunResult
    BC->>Router: Invoke Router.__call__(context)
    Router->>Handler: Execute user-defined handler
    Handler->>Handler: Process page / Extract data
    Handler->>RHR: Track push_data() / add_requests()
    Handler-->>Router: Return None
    Router-->>BC: Complete
    BC->>BC: Commit tracked changes to storage
    BC-->>AP: Task complete
```
Sources: [src/crawlee/crawlers/_basic/_basic_crawler.py:1062-1165](), [src/crawlee/_types.py:261-339]()

---

## Error Handling Hooks

Crawlee provides two levels of error handling: `error_handler` (called before retries) and `failed_request_handler` (called after all retries are exhausted).

### Error Handler

The error handler (`error_handler`) is called immediately after a request handler throws an exception, but before the request is retried. It receives both the crawling context and the exception.

**Registration:**

```python
@crawler.error_handler
async def handle_error(
    context: BasicCrawlingContext,
    error: Exception
) -> Request | None:
    context.log.warning(f'Error processing {context.request.url}: {error}')
    return context.request
```

**When it's called:**
- After any exception in the request handler
- Before the request is retried (up to `max_request_retries` times)

Sources: [src/crawlee/crawlers/_basic/_basic_crawler.py:655-663](), [tests/unit/crawlers/_basic/test_basic_crawler.py:199-231]()

### Failed Request Handler

The failed request handler (`failed_request_handler`) is called when a request has exhausted all retry attempts and is about to be marked as failed.

**Registration:**

```python
@crawler.failed_request_handler
async def handle_failure(
    context: BasicCrawlingContext,
    error: Exception
) -> None:
    context.log.error(f'Request failed after all retries: {context.request.url}')
```

**When it's called:**
- After `max_request_retries` attempts have been exhausted
- Only once per request, right before marking it as failed

Sources: [src/crawlee/crawlers/_basic/_basic_crawler.py:665-673](), [tests/unit/crawlers/_basic/test_basic_crawler.py:269-287]()

### Error Handler Context Isolation

Both error handlers receive a modified context where storage helpers write directly to underlying storage backends (rather than through `RequestHandlerRunResult`), ensuring that fallback data and recovery requests are persisted immediately.

Sources: [src/crawlee/crawlers/_basic/_basic_crawler.py:546-562](), [tests/unit/crawlers/_basic/test_basic_crawler.py:289-327]()

### Error Handling Flow

Diagram: Error Handling and Retry Pipeline
```mermaid
graph TB
    Start["Request Handler<br/>Execution"]
    Success["Handler<br/>Completes"]
    Error["Exception<br/>Thrown"]
    
    ErrorHandler["error_handler<br/>Called"]
    CheckRetries{"Retries<br/>Remaining?"}
    Retry["Mark for Retry<br/>Increment retry_count"]
    
    FailedHandler["failed_request_handler<br/>Called"]
    MarkFailed["Mark Request<br/>as Failed"]
    
    CommitSuccess["Commit Storage<br/>Operations"]
    
    Start --> Success
    Start --> Error
    Success --> CommitSuccess
    
    Error --> ErrorHandler
    ErrorHandler --> CheckRetries
    
    CheckRetries -->|"Yes"| Retry
    CheckRetries -->|"No"| FailedHandler
    
    Retry --> Start
    FailedHandler --> MarkFailed
```
Sources: [src/crawlee/crawlers/_basic/_basic_crawler.py:1062-1165](), [tests/unit/crawlers/_basic/test_basic_crawler.py:253-267]()

---

## Pre-Navigation Hooks

Pre-navigation hooks execute before each request is processed and before navigation takes place (either opening a browser page or sending an HTTP request).

### Registration and Usage

```python
@crawler.pre_navigation_hook
async def setup_page(context: PlaywrightPreNavCrawlingContext) -> None:
    await context.page.route('**/*.{png,jpg}', lambda route: route.abort())
```

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:202](), [src/crawlee/crawlers/_playwright/_playwright_crawler.py:495-503]()

---

## Skipped Request Callbacks

Skipped request callbacks (`on_skipped_request`) are invoked when a request is skipped during processing (for example, when disallowed by `robots.txt`).

```python
@crawler.on_skipped_request
async def handle_skipped(url: str, reason: SkippedReason) -> None:
    crawler.log.info(f'Skipped {url} due to: {reason}')
```

Sources: [src/crawlee/crawlers/_basic/_basic_crawler.py:675-681](), [src/crawlee/_types.py:47]()

---

## RequestHandlerRunResult Pattern

The `RequestHandlerRunResult` class (`src/crawlee/_types.py:261-339`) tracks all storage operations (`push_data`, `add_requests`, key-value store modifications) performed during a request handler's execution. This ensures atomic commits: changes are only persisted if the handler completes without raising an exception.

### Purpose and Design

Diagram: RequestHandlerRunResult Isolation Architecture
```mermaid
graph TB
    subgraph "Handler Execution"
        HandlerStart["Request Handler<br/>Starts"]
        TrackedOps["RequestHandlerRunResult<br/>src/crawlee/_types.py"]
        
        PushData["context.push_data()"]
        AddReqs["context.add_requests()"]
        KVSGet["context.get_key_value_store()"]
        
        HandlerStart --> TrackedOps
        PushData --> TrackedOps
        AddReqs --> TrackedOps
        KVSGet --> TrackedOps
    end
    
    subgraph "Commit Phase"
        Success{"Handler<br/>Success?"}
        CommitData["Commit push_data<br/>to Dataset"]
        CommitReqs["Commit add_requests<br/>to RequestQueue"]
        CommitKVS["Commit KVS changes<br/>to KeyValueStore"]
        
        Success -->|"Yes"| CommitData
        CommitData --> CommitReqs
        CommitReqs --> CommitKVS
        
        Success -->|"No"| Discard["Discard All<br/>Tracked Operations"]
    end
    
    TrackedOps --> Success
```
Sources: [src/crawlee/_types.py:261-339](), [src/crawlee/crawlers/_basic/_basic_crawler.py:1121-1165]()

### Implementation Details

Diagram: RequestHandlerRunResult Classes and BasicCrawler Integration
```mermaid
classDiagram
    class RequestHandlerRunResult {
        +request: Request
        +add_requests_calls: list
        +push_data_calls: list
        +key_value_store_changes: dict
        +add_requests(requests, **kwargs)
        +push_data(data, **kwargs)
        +get_key_value_store(**kwargs)
        +apply_request_changes(target)
    }
    
    class KeyValueStoreChangeRecords {
        +updates: dict
        +_actual_key_value_store: KeyValueStore
        +set_value(key, value, content_type)
        +get_value(key, default_value)
    }
    
    class BasicCrawler {
        -_context_result_map: WeakKeyDictionary
        -_run_request_handler()
        -_commit_result_operations()
    }
    
    RequestHandlerRunResult --> KeyValueStoreChangeRecords : tracks
    BasicCrawler --> RequestHandlerRunResult : creates & manages
```
Sources: [src/crawlee/_types.py:232-259](), [src/crawlee/_types.py:261-339](), [src/crawlee/crawlers/_basic/_basic_crawler.py:421-424]()

---

## Handler Registration Patterns

### Pattern 1: Single Default Handler
```python
crawler = PlaywrightCrawler()

@crawler.router.default_handler
async def handle_all(context: PlaywrightCrawlingContext) -> None:
    await context.push_data({'url': context.request.url})
```
Sources: [tests/unit/crawlers/_basic/test_basic_crawler.py:89-99]()

### Pattern 2: Label-Based Routing
```python
router = Router[PlaywrightCrawlingContext]()

@router.handler('listing')
async def handle_listing(context: PlaywrightCrawlingContext) -> None:
    await context.enqueue_links(selector='a.product-link', label='detail')

@router.handler('detail')
async def handle_detail(context: PlaywrightCrawlingContext) -> None:
    await context.push_data({'url': context.request.url})
```
Sources: [src/crawlee/router.py:81-97](), [tests/unit/crawlers/_basic/test_basic_crawler.py:876-899]()

---

## Summary

| Component | Class / Function | Purpose |
|-----------|------------------|---------|
| `Router` | `crawlee.router.Router` | Dispatch requests based on labels [src/crawlee/router.py:20]() |
| `request_handler` | `RequestHandler` | Process crawled request data [src/crawlee/router.py:16]() |
| `error_handler` | `crawler.error_handler` | Handle errors before retry [src/crawlee/crawlers/_basic/_basic_crawler.py:655]() |
| `failed_request_handler` | `crawler.failed_request_handler` | Handle permanent failures [src/crawlee/crawlers/_basic/_basic_crawler.py:665]() |
| `RequestHandlerRunResult` | `crawlee._types.RequestHandlerRunResult` | Track and commit storage operations [src/crawlee/_types.py:261]() |

Sources: [src/crawlee/router.py:20-127](), [src/crawlee/_types.py:261-339](), [src/crawlee/crawlers/_basic/_basic_crawler.py:655-673]()

---

# Page: Statistics, Logging and Observability

# Statistics, Logging and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment/apify_platform.mdx](docs/deployment/apify_platform.mdx)
- [docs/examples/playwright_crawler_with_fingerprint_generator.mdx](docs/examples/playwright_crawler_with_fingerprint_generator.mdx)
- [docs/guides/trace_and_monitor_crawlers.mdx](docs/guides/trace_and_monitor_crawlers.mdx)
- [docs/quick-start/index.mdx](docs/quick-start/index.mdx)
- [src/crawlee/crawlers/_basic/_logging_utils.py](src/crawlee/crawlers/_basic/_logging_utils.py)
- [src/crawlee/otel/crawler_instrumentor.py](src/crawlee/otel/crawler_instrumentor.py)
- [src/crawlee/sessions/_models.py](src/crawlee/sessions/_models.py)
- [src/crawlee/sessions/_session_pool.py](src/crawlee/sessions/_session_pool.py)
- [src/crawlee/statistics/_error_snapshotter.py](src/crawlee/statistics/_error_snapshotter.py)
- [src/crawlee/statistics/_error_tracker.py](src/crawlee/statistics/_error_tracker.py)
- [src/crawlee/statistics/_models.py](src/crawlee/statistics/_models.py)
- [src/crawlee/statistics/_statistics.py](src/crawlee/statistics/_statistics.py)
- [tests/unit/_statistics/test_error_tracker.py](tests/unit/_statistics/test_error_tracker.py)
- [tests/unit/sessions/test_session_pool.py](tests/unit/sessions/test_session_pool.py)

</details>



This section documents the subsystem responsible for runtime telemetry, error grouping and persistence, logging utilities, exception summarization, and OpenTelemetry instrumentation in Crawlee Python. This architecture enables monitoring crawler performance, debugging runtime failures across migrations or restarts, and exporting distributed traces.

---

## 1. Statistics Collector and State Management

The statistics subsystem records runtime metrics such as request durations, retries, successes, and failures, enabling performance evaluation and persistence across crawler aborts and restarts.

### Key Components

* **`RequestProcessingRecord`**: Located in `src/crawlee/statistics/_statistics.py`, this class tracks individual request processing iterations, timing durations using `time.perf_counter_ns()`, and retry counts [src/crawlee/statistics/_statistics.py:31-61]().
* **`Statistics`**: The central manager defined in `src/crawlee/statistics/_statistics.py`. It integrates an `ErrorTracker`, maintains ongoing request processing records, and wraps state mutations in a `RecoverableState` instance that synchronizes state with a `KeyValueStore` [src/crawlee/statistics/_statistics.py:64-116]().
* **`StatisticsState`**: A Pydantic model (`src/crawlee/statistics/_models.py`) defining the serializable state schema, including counters (`requests_finished`, `requests_failed`, `requests_retries`), timings, retry histograms, and error aggregations [src/crawlee/statistics/_models.py:58-156]().
* **`FinalStatistics`**: A frozen dataclass (`src/crawlee/statistics/_models.py`) used to output summary statistics either as a string, dictionary, or formatted ASCII table via `to_table()` [src/crawlee/statistics/_models.py:20-55]().

```mermaid
title "Statistics Data Flow and State Persistence"
graph TD
    A["Request Execution"] -->|Starts run| B["RequestProcessingRecord"]
    B -->|Finishes run| C["Statistics"]
    C -->|Updates state| D["StatisticsState"]
    D -->|Persists state via RecoverableState| E["KeyValueStore"]
    C -->|Tracks errors| F["ErrorTracker"]
    F -->|Triggers snapshot| G["ErrorSnapshotter"]
    G -->|Saves artifacts| E
```
Sources: [src/crawlee/statistics/_statistics.py:31-116](), [src/crawlee/statistics/_models.py:20-156]()

---

## 2. Error Tracking and Error Snapshotting

Crawlee groups similar runtime exceptions and can automatically capture error artifacts (HTML snapshots and JPEG screenshots) when handler failures occur.

### `ErrorTracker`
Defined in `src/crawlee/statistics/_error_tracker.py`, `ErrorTracker` aggregates exceptions by matching their class name, source file, line number, and error message similarity [src/crawlee/statistics/_error_tracker.py:23-43](). It uses wildcard matching for similar error strings and exposes methods like `get_most_common_errors()` [src/crawlee/statistics/_error_tracker.py:144-154]() and properties such as `unique_error_count` [src/crawlee/statistics/_error_tracker.py:127-133]() and `total` [src/crawlee/statistics/_error_tracker.py:136-142]().

### `ErrorSnapshotter`
Defined in `src/crawlee/statistics/_error_snapshotter.py`, `ErrorSnapshotter` captures browser or page state upon the first occurrence of an exception [src/crawlee/statistics/_error_snapshotter.py:15-31](). Because standard request handlers commit storage modifications only upon successful completion, `ErrorSnapshotter` writes directly to a designated `KeyValueStore` [src/crawlee/statistics/_error_snapshotter.py:32-47](). It generates sanitized filenames using SHA-1 hashes of the exception's file/line location and truncated error messages [src/crawlee/statistics/_error_snapshotter.py:61-77]().

```mermaid
title "Error Tracking and Snapshot Pipeline"
graph TD
    H["Exception Raised"] -->|Calls add| I["ErrorTracker"]
    I -->|Exact or similarity match| J["ErrorFilenameGroups"]
    I -->|First occurrence & context provided| K["ErrorSnapshotter"]
    K -->|Retrieves snapshot| L["BasicCrawlingContext.get_snapshot"]
    L -->|Saves HTML & JPEG| M["KeyValueStore"]
```
Sources: [src/crawlee/statistics/_error_tracker.py:23-95](), [src/crawlee/statistics/_error_snapshotter.py:15-60]()

---

## 3. Logging Architecture and Exception Summarization

Logging configuration in Crawlee relies on Python's standard `logging` module, enhanced by specialized traceback filtering and exception unwrapping utilities found in `src/crawlee/crawlers/_basic/_logging_utils.py`.

### Exception Unwrapping and Summarization
* **`_get_only_innermost_exception`**: Inspects `__cause__` and `__context__` chains to traverse to the root cause of an exception, handling special cases like `UserHandlerTimeoutError` [src/crawlee/crawlers/_basic/_logging_utils.py:8-25]().
* **`get_one_line_error_summary_if_possible`**: Strips PEP 657 traceback highlighting and extracts concise one-line error summaries for logs and statistics tables [src/crawlee/crawlers/_basic/_logging_utils.py:42-87]().

```mermaid
title "Exception Summarization and Logging Pipeline"
graph TD
    N["Exception Object"] -->|Unwraps cause/context| O["_get_only_innermost_exception"]
    O -->|Formats traceback| P["_get_traceback_parts_for_innermost_exception"]
    P -->|Strips PEP 657 markup| Q["_strip_pep657_highlighting"]
    Q -->|Produces summary| R["get_one_line_error_summary_if_possible"]
```
Sources: [src/crawlee/crawlers/_basic/_logging_utils.py:8-87]()

---

## 4. OpenTelemetry Instrumentation

Crawlee provides native OpenTelemetry integration via the `CrawlerInstrumentor` class (`src/crawlee/otel/crawler_instrumentor.py`), enabling distributed tracing of crawler tasks, context pipelines, middleware execution, and custom classes [src/crawlee/otel/crawler_instrumentor.py:25-38]().

### `CrawlerInstrumentor`
The instrumentor subclasses `BaseInstrumentor` from `opentelemetry.instrumentation.instrumentor` [src/crawlee/otel/crawler_instrumentor.py:6-25](). When initialized with `request_handling_instrumentation=True`, it automatically wraps:
* **`_Middleware.action` and `_Middleware.cleanup`** [src/crawlee/otel/crawler_instrumentor.py:112-113]()
* **`ContextPipeline.__call__`** (creating request handler spans) [src/crawlee/otel/crawler_instrumentor.py:114]()
* **`BasicCrawler._BasicCrawler__run_task_function`** [src/crawlee/otel/crawler_instrumentor.py:115]()
* **`BasicCrawler._commit_request_handler_result`** [src/crawlee/otel/crawler_instrumentor.py:116]()

Users can also pass an explicit list of `instrument_classes` to auto-instrument all public methods and coroutines [src/crawlee/otel/crawler_instrumentor.py:28-35]().

```mermaid
title "OpenTelemetry Instrumentation Span Hierarchy"
graph TD
    S["CrawlerInstrumentor"] -->|Wraps task runner| T["BasicCrawler._BasicCrawler__run_task_function"]
    T -->|Traces pipeline| U["ContextPipeline.__call__"]
    U -->|Traces request handler| V["request_handler Span"]
    U -->|Traces middleware| W["_Middleware.action"]
    T -->|Traces result commit| X["BasicCrawler._commit_request_handler_result"]
```
Sources: [src/crawlee/otel/crawler_instrumentor.py:25-118]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update_public_suffix_list.yaml](.github/workflows/update_public_suffix_list.yaml)
- [docs/examples/code_examples/export_entire_dataset_to_file_csv.py](docs/examples/code_examples/export_entire_dataset_to_file_csv.py)
- [docs/examples/code_examples/export_entire_dataset_to_file_json.py](docs/examples/code_examples/export_entire_dataset_to_file_json.py)
- [docs/examples/code_examples/respect_robots_on_skipped_request.py](docs/examples/code_examples/respect_robots_on_skipped_request.py)
- [docs/examples/code_examples/respect_robots_txt_file.py](docs/examples/code_examples/respect_robots_txt_file.py)
- [docs/examples/export_entire_dataset_to_file.mdx](docs/examples/export_entire_dataset_to_file.mdx)
- [docs/examples/respect_robots_txt_file.mdx](docs/examples/respect_robots_txt_file.mdx)
- [scripts/update_public_suffix_list.py](scripts/update_public_suffix_list.py)
- [src/crawlee/_utils/byte_size.py](src/crawlee/_utils/byte_size.py)
- [src/crawlee/_utils/file.py](src/crawlee/_utils/file.py)
- [src/crawlee/_utils/html_to_text.py](src/crawlee/_utils/html_to_text.py)
- [src/crawlee/_utils/public_suffix.py](src/crawlee/_utils/public_suffix.py)
- [src/crawlee/_utils/resources/public_suffix_list.dat](src/crawlee/_utils/resources/public_suffix_list.dat)
- [src/crawlee/_utils/robots.py](src/crawlee/_utils/robots.py)
- [src/crawlee/_utils/urls.py](src/crawlee/_utils/urls.py)
- [src/crawlee/_utils/wait.py](src/crawlee/_utils/wait.py)
- [src/crawlee/crawlers/_beautifulsoup/_utils.py](src/crawlee/crawlers/_beautifulsoup/_utils.py)
- [tests/unit/_utils/test_file.py](tests/unit/_utils/test_file.py)
- [tests/unit/_utils/test_html_to_text.py](tests/unit/_utils/test_html_to_text.py)
- [tests/unit/_utils/test_public_suffix.py](tests/unit/_utils/test_public_suffix.py)
- [tests/unit/_utils/test_robots.py](tests/unit/_utils/test_robots.py)
- [tests/unit/_utils/test_urls.py](tests/unit/_utils/test_urls.py)
- [typos.toml](typos.toml)

</details>



This page documents the internal toolbox provided by `src/crawlee/_utils`, which houses foundational helper modules used across Crawlee Python. These utilities cover URL parsing and absolute conversion, public suffix list resolution, `robots.txt` parsing and compliance, atomic file operations, byte-size data modeling, and auxiliary helper operations.

---

## 1. URL Handling and Enqueue Strategies

The URL utility module provides primitives for validating, normalizing, converting, and filtering URLs based on specific crawling strategies (`all`, `same-hostname`, `same-domain`, `same-origin`).

### Key Functions and Data Flow
- `is_url_absolute(url: str) -> bool`: Validates if a URL contains both a scheme and a raw authority using `yarl.URL` [src/crawlee/_utils/urls.py:29-34]().
- `convert_to_absolute_url(base_url: str, relative_url: str) -> str`: Resolves a relative link against a base URL [src/crawlee/_utils/urls.py:37-40]().
- `filter_url(*, target: str | URL, strategy: EnqueueStrategy, origin: str | URL) -> tuple[bool, str | None]`: Combines scheme validation (`http`/`https`) with strategy compliance checks [src/crawlee/_utils/urls.py:72-102]().
- `_matches_enqueue_strategy(...)`: Evaluates whether a target URL matches the origin under constraints like `same-hostname`, `same-domain`, or `same-origin` [src/crawlee/_utils/urls.py:110-141]().

```mermaid
title "URL Filtering and Enqueue Strategy Evaluation Flow"
graph TD
    A["filter_url(target, strategy, origin)"] --> B["_to_url(target)"]
    B --> C{"_is_supported_url_scheme(target_url)"}
    C -- "No (e.g. ftp, mailto)" --> D["Return (False, UNSUPPORTED_SCHEME_MESSAGE)"]
    C -- "Yes (http/https)" --> E{"_matches_enqueue_strategy(strategy, ...)"}
    E -->|'all'| F["Return (True, None)"]
    E -->|'same-hostname'| G{"target_url.host == origin_url.host"}
    E -->|'same-domain'| H["_get_registrable_domain(host)"]
    E -->|'same-origin'| I{"Host, Port, Scheme Match?"}
    G -->|Yes| F
    G -->|No| J["Return (False, reason)"]
    H -->|Match| F
    H -->|Mismatch| J
    I -->|Yes| F
    I -->|No| J

    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
Sources: [src/crawlee/_utils/urls.py:72-141]()

---

## 2. Public Suffix Management

To support robust `same-domain` filtering across multi-label top-level domains (e.g., `.co.uk`), Crawlee embeds and dynamically updates the Public Suffix List (ICANN section).

### Architecture and Lookup
- `PublicSuffixList`: Manages rule compilation from a bundled snapshot (`src/crawlee/_utils/resources/public_suffix_list.dat`) or via online updates [src/crawlee/_utils/public_suffix.py:39-44]().
- `get_registrable_domain(host: str) -> str | None`: Parses domain labels from right to left, checking exception rules, wildcard rules, and standard ICANN suffixes [src/crawlee/_utils/public_suffix.py:46-62]().
- `public_suffix_list`: A process-wide singleton instance initialized for cross-module domain lookups [src/crawlee/_utils/public_suffix.py:111-112]().

```mermaid
title "Public Suffix List Resolution Pipeline"
graph TD
    A["PublicSuffixList.get_registrable_domain(host)"] --> B{"_is_ip_address(host)"}
    B -- "Yes" --> C["Return None"]
    B -- "No" --> D["Split host into labels"]
    D --> E["Iterate labels from right to left"]
    E --> F{"Suffix in _rules.exceptions?"}
    F -- "Yes" --> G["Return matching suffix"]
    F -- "No" --> H{"Suffix in suffixes or wildcards?"}
    H -- "Yes" --> I["Return registrable domain"]
    H -- "No" --> J["Fallback to default 2-label rule"]

    style A fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
Sources: [src/crawlee/_utils/public_suffix.py:39-62]()

---

## 3. Robots.txt Compliance

Crawlee integrates strict robots.txt parsing using the `Protego` library, adhering to RFC 9309 specifications.

### `RobotsTxtFile` Class
- **Loading & Discovery**:
  - `RobotsTxtFile.find(url, http_client, proxy_info)`: Resolves `/robots.txt` relative to an origin URL [src/crawlee/_utils/robots.py:79-88]().
  - `RobotsTxtFile.load(url, http_client, proxy_info)`: Fetches content via `HttpClient` [src/crawlee/_utils/robots.py:49-76]().
    - *Client Error (4xx)*: Treats target as unrestricted (`Allow: /`) [src/crawlee/_utils/robots.py:61-63]().
    - *Server Error (5xx)*: Treats target as completely disallowed (`Disallow: /`) [src/crawlee/_utils/robots.py:64-66]().
- **Directives & Inspection**:
  - `is_allowed(url, user_agent)`: Checks user-agent permissions [src/crawlee/_utils/robots.py:90-101]().
  - `get_sitemaps(enqueue_strategy)`: Extracts and filters sitemap URLs based on strategy rules [src/crawlee/_utils/robots.py:102-120]().

```mermaid
title "Robots.txt Fetching and Error Handling Pipeline"
graph TD
    A["Robots.txt Request"] --> B["HttpClient.send_request()"]
    B --> C{"Response Status Code"}
    C -->|2xx Success| D["Read body and parse with Protego"]
    C -->|4xx Client Error| E["Fallback: User-agent: *\nAllow: /"]
    C -->|5xx Server Error| F["Fallback: User-agent: *\nDisallow: /"]
    C -->|Exception / Timeout| G["Log warning & default to Allow: /"]

    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```
Sources: [src/crawlee/_utils/robots.py:49-76]()

---

## 4. File Operations and Atomic Writes

The file utility module guarantees safe persistence across platforms and handles serialization and data export formatting.

### Core Utilities
- `atomic_write(path: Path, data: str | bytes, *, retry_count: int = 0)`:
  - On Unix platforms, writes data to a temporary file via `tempfile.mkstemp` in the target directory and executes an atomic replacement via `Path.replace()` [src/crawlee/_utils/file.py:39-64]().
  - On Windows platforms (`win32`), writes directly with retry decorators to mitigate OS-level file locking permissions issues [src/crawlee/_utils/file.py:23-36, 154-186]().
- `validate_subdirectory(base_dir: Path, subdirectory: str) -> Path`: Prevents path traversal vulnerabilities by enforcing that the resolved path is a direct child of `base_dir` [src/crawlee/_utils/file.py:66-96]().
- `export_csv_to_stream` & `export_json_to_stream`: Streams datasets asynchronously into CSV/JSON writers [src/crawlee/_utils/file.py:188-200]().

Sources: [src/crawlee/_utils/file.py:23-96, 154-200]()

---

## 5. Byte Size Management

The `ByteSize` dataclass offers strong typing, arithmetic operations, and readable string conversions for memory thresholds and transfer sizes.

### Methods and Operations
- **Validation & Factories**: `ByteSize.validate()`, `ByteSize.from_kb()`, `ByteSize.from_mb()`, `ByteSize.from_gb()`, `ByteSize.from_tb()` [src/crawlee/_utils/byte_size.py:23-46]().
- **Conversions**: `.to_kb()`, `.to_mb()`, `.to_gb()`, `.to_tb()` [src/crawlee/_utils/byte_size.py:48-58]().
- **Operators**: Supports addition, subtraction (with negative value guards), multiplication, division, and comparison operators [src/crawlee/_utils/byte_size.py:71-128]().

Sources: [src/crawlee/_utils/byte_size.py:12-128]()

---

## 6. HTML-to-Text Conversion and Supplementary Helpers

Crawlee provides unified HTML-to-text parsers across parsers (`BeautifulSoup` and `Parsel`) to strip structural tags, clean inline whitespace, normalize newlines, and skip ignored elements like `<script>`, `<style>`, and `<svg>` [tests/unit/_utils/test_html_to_text.py:39-185](). Other internal helper modules include asynchronous wait handlers and periodic task controllers.

Sources: [tests/unit/_utils/test_html_to_text.py:39-185]()

---

# Page: Request System

# Request System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/code_examples/request_throttling/throttling_example.py](docs/guides/code_examples/request_throttling/throttling_example.py)
- [src/crawlee/_request.py](src/crawlee/_request.py)
- [src/crawlee/_utils/log.py](src/crawlee/_utils/log.py)
- [src/crawlee/_utils/requests.py](src/crawlee/_utils/requests.py)
- [src/crawlee/request_loaders/__init__.py](src/crawlee/request_loaders/__init__.py)
- [src/crawlee/request_loaders/_request_manager.py](src/crawlee/request_loaders/_request_manager.py)
- [src/crawlee/request_loaders/_request_manager_tandem.py](src/crawlee/request_loaders/_request_manager_tandem.py)
- [tests/unit/_utils/test_requests.py](tests/unit/_utils/test_requests.py)

</details>



The Request System is the core subsystem responsible for managing web requests, URL normalization, deduplication, queuing, HTTP communication, session pooling, and proxy rotation across Crawlee. It coordinates how requests are created, stored, fetched, processed, and retried throughout the crawling lifecycle.

For detailed information, refer to the child pages covering specific aspects of the request system:
- **Request Data Model and Lifecycle**: Detailed documentation of the `Request` object, fields (`unique_key`, `user_data`, `CrawleeRequestData`), state transitions, and lifecycle through the crawling pipeline. For details, see [Request Data Model and Lifecycle](#3.1).
- **HTTP Clients**: Documenting the `HttpClient` interface and its concrete implementations (`ImpitHttpClient`, `HttpxHttpClient`, `CurlImpersonateHttpClient`), configuration, and integration. For details, see [HTTP Clients](#3.2).
- **Session and Proxy Management**: Explaining session pooling, cookie management, proxy rotation, session error tracking, and the `SessionPool` and `ProxyConfiguration` components. For details, see [Session and Proxy Management](#3.3).
- **Request Loaders and Throttling**: Documenting `RequestLoader` and `RequestManager` abstractions, `RequestList`, `SitemapRequestLoader`, `RequestManagerTandem`, and `ThrottlingRequestManager`. For details, see [Request Loaders and Throttling](#3.4).

---

## 1. Request Data Model and Lifecycle Overview

The foundational data structure in Crawlee is the `Request` model (`src/crawlee/_request.py`), which encapsulates target URLs, HTTP methods, headers, payloads, unique deduplication keys, and metadata. Requests undergo strict state transitions tracked by the `RequestState` enumeration (`src/crawlee/_request.py:21-32`), moving from `UNPROCESSED` through pre-navigation (`BEFORE_NAV`), navigation (`AFTER_NAV`), user handling (`REQUEST_HANDLER`), and finally to completion (`DONE`) or error recovery (`ERROR`/`ERROR_HANDLER`).

URL normalization and deduplication are handled centrally using utility functions (`src/crawlee/_utils/requests.py:16-111`) that sanitize URLs, strip tracking parameters, sort query strings, and compute unique keys.

```mermaid
graph TD
    subgraph "Request Lifecycle Flow"
        Unprocessed["RequestState.UNPROCESSED"] --> BeforeNav["RequestState.BEFORE_NAV"]
        BeforeNav --> AfterNav["RequestState.AFTER_NAV"]
        AfterNav --> Handler["RequestState.REQUEST_HANDLER"]
        Handler -->|Success| Done["RequestState.DONE"]
        Handler -->|Error & Retries| ErrorHandler["RequestState.ERROR_HANDLER"]
        ErrorHandler -->|Reclaim| Unprocessed
        Handler -->|Exhausted Retries| Error["RequestState.ERROR"]
    end
```
*Diagram: High-level request lifecycle states.*

Sources: [src/crawlee/_request.py:21-32](), [src/crawlee/_utils/requests.py:16-111]()

---

## 2. HTTP Clients Integration

Crawlee decouples request execution from crawling logic via the `HttpClient` interface. Concrete implementations support diverse HTTP backends such as `HttpxHttpClient`, `ImpitHttpClient`, and `CurlImpersonateHttpClient`, enabling flexible request dispatching, custom header injection, timeout handling, and proxy binding.

For details, see [HTTP Clients](#3.2).

Sources: [src/crawlee/_request.py:143-165]()

---

## 3. Session and Proxy Management

To prevent blocking and rate-limiting during large-scale crawls, Crawlee integrates robust session pooling and proxy rotation. The `SessionPool` manages persistent sessions, cookies, and session error tracking (such as HTTP 403/429 status codes or anti-scraping triggers), while `ProxyConfiguration` handles multi-tier proxy rotation and authentication.

For details, see [Session and Proxy Management](#3.3).

Sources: [src/crawlee/_request.py:34-63]()

---

## 4. Request Loaders, Queues, and Throttling

Request management is abstracted through the `RequestLoader` and `RequestManager` hierarchy (`src/crawlee/request_loaders/_request_manager.py`). This allows crawlers to pull requests from persistent storage like `RequestQueue`, read static lists via `RequestList`, parse sitemaps with `SitemapRequestLoader`, or combine sources using `RequestManagerTandem` (`src/crawlee/request_loaders/_request_manager_tandem.py`). Additionally, `ThrottlingRequestManager` provides domain-specific rate limiting and request throttling (`docs/guides/code_examples/request_throttling/throttling_example.py`).

For details, see [Request Loaders and Throttling](#3.4).

Sources: [src/crawlee/request_loaders/_request_manager.py:1-81](), [src/crawlee/request_loaders/_request_manager_tandem.py:24-111](), [docs/guides/code_examples/request_throttling/throttling_example.py:1-42]()

---

# Page: Request Data Model and Lifecycle

# Request Data Model and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/_request.py](src/crawlee/_request.py)
- [src/crawlee/_utils/requests.py](src/crawlee/_utils/requests.py)
- [tests/unit/_utils/test_requests.py](tests/unit/_utils/test_requests.py)

</details>



## Purpose and Scope

This document details the request management data model and lifecycle in the Crawlee Python framework (`src/crawlee/_request.py` and `src/crawlee/_utils/requests.py`). It covers the structure of the `Request` class, its nested configurations (`CrawleeRequestData` and `UserData`), URL normalization and unique key computation (`normalize_url`, `compute_unique_key`), state transitions via `RequestState`, deduplication mechanics, and how requests flow through the crawling pipeline.

For information on storage operations, see [Storage Abstractions](#4.1). For crawler execution flows, see [BasicCrawler](#5.1).

---

## The Request Object Model

The core data structures governing requests are defined in `src/crawlee/_request.py`. The primary class is `Request`, which represents a single web request in the framework.

### `Request` Class Structure

`Request` encapsulates essential information required for executing web requests, including headers, payload, state, and retry configurations.

| Field | Type | Description |
|-------|------|-------------|
| `unique_key` | `str` | Unique key identifying the request for deduplication (`src/crawlee/_request.py:171`) |
| `url` | `str` | Target URL to crawl (`src/crawlee/_request.py:179`) |
| `method` | `HttpMethod` | HTTP method (default: `'GET'`) (`src/crawlee/_request.py:192`) |
| `headers` | `HttpHeaders \| None` | HTTP headers (`src/crawlee/_request.py:196`) |
| `payload` | `HttpPayload \| None` | Request body data (`src/crawlee/_request.py:202`) |
| `user_data` | `UserData` | Custom data dictionary persisted across retries (`src/crawlee/_request.py:206`) |
| `retry_count` | `int` | Number of times the request has been retried (`src/crawlee/_request.py:227`) |
| `no_retry` | `bool` | If `True`, prevents automatic retries (`src/crawlee/_request.py:233`) |
| `loaded_url` | `str \| None` | Final URL after redirects (`src/crawlee/_request.py:214`) |
| `handled_at` | `datetime \| None` | Timestamp when request was successfully processed (`src/crawlee/_request.py:221`) |

Sources: [src/crawlee/_request.py:145-238]()

### Request Creation via `Request.from_url`

The recommended constructor for creating requests is `Request.from_url`, which automatically normalizes URLs and generates unique keys.

```python
from crawlee import Request

request = Request.from_url(
    'https://crawlee.dev',
    label='detail',
    user_data={'category': 'docs'}
)
```

Sources: [src/crawlee/_request.py:240-319]()

### User Data and Crawlee Configuration

The `user_data` field is represented by the `UserData` model (`src/crawlee/_request.py:65`), which supports arbitrary JSON-serializable keys alongside two special attributes:
1. `label`: Used for request routing (`src/crawlee/_request.py:78`).
2. `crawlee_data` (aliased as `__crawlee`): An instance of `CrawleeRequestData` (`src/crawlee/_request.py:34`) holding execution metadata:
   - `max_retries`: Overrides global retry limits (`src/crawlee/_request.py:37`)
   - `enqueue_strategy`: Strategy used for enqueuing (`src/crawlee/_request.py:41`)
   - `state`: Current lifecycle state (`RequestState`) (`src/crawlee/_request.py:44`)
   - `session_rotation_count`: Number of finished session rotations (`src/crawlee/_request.py:47`)
   - `skip_navigation`: Flag to skip HTTP requests (`src/crawlee/_request.py:50`)
   - `last_proxy_tier`: Last proxy tier used (`src/crawlee/_request.py:52`)
   - `forefront`: Enqueue at the front of the queue (`src/crawlee/_request.py:55`)
   - `crawl_depth`: Depth in crawl tree (`src/crawlee/_request.py:58`)
   - `session_id`: Bound session ID (`src/crawlee/_request.py:61`)

Sources: [src/crawlee/_request.py:34-115]()

---

## URL Normalization and Unique Key Generation

Deduplication relies heavily on URL normalization and unique key calculations implemented in `src/crawlee/_utils/requests.py`.

### URL Normalization

The `normalize_url` function standardizes URLs by stripping whitespaces, lowercasing the scheme and netloc, removing `utm_` tracking parameters, sorting remaining query parameters alphabetically, and optionally retaining fragments.

```mermaid
graph TD
    Start["Raw URL input to normalize_url()"] --> Strip["Strip whitespace"]
    Strip --> Lower["Lowercase scheme and netloc"]
    Lower --> RemoveUTM["Filter out utm_* query parameters"]
    RemoveUTM --> Sort["Sort remaining query parameters alphabetically"]
    Sort --> FragCheck{"keep_url_fragment is True?"}
    FragCheck -->|Yes| KeepFrag["Retain URL fragment"]
    FragCheck -->|No| StripFrag["Remove URL fragment"]
    KeepFrag --> Output["Return normalized URL string"]
    StripFrag --> Output
```
*Figure 1: URL normalization data flow connecting `normalize_url` in `src/crawlee/_utils/requests.py`.*

Sources: [src/crawlee/_utils/requests.py:16-48]()

### Unique Key Computation

The `compute_unique_key` function generates a deduplication key. By default, it returns the normalized URL. When `use_extended_unique_key=True`, it constructs an extended key combining the HTTP method, hashed whitelisted headers (`accept`, `accept-language`, `authorization`, `content-type`), payload hash, optional session ID, and normalized URL.

```mermaid
graph TD
    Call["compute_unique_key()"] --> ExtCheck{"use_extended_unique_key == True?"}
    ExtCheck -->|No| BasicKey["Return normalized URL"]
    ExtCheck -->|Yes| HashPayload["Compute _get_payload_hash()"]
    HashPayload --> HashHeaders["Compute _get_headers_hash()"]
    HashHeaders --> FormatString["Format METHOD|headers_hash|payload_hash|session_id|normalized_url"]
    FormatString --> ExtKey["Return extended unique key"]
```
*Figure 2: Unique key computation flow via `compute_unique_key` in `src/crawlee/_utils/requests.py`.*

Sources: [src/crawlee/_utils/requests.py:50-128]()

---

## Request State Transitions

Request progress through the crawling pipeline is tracked via the `RequestState` integer enumeration (`src/crawlee/_request.py:21`).

### State Enum Definitions

```python
class RequestState(IntEnum):
    UNPROCESSED = 0
    BEFORE_NAV = 1
    AFTER_NAV = 2
    REQUEST_HANDLER = 3
    DONE = 4
    ERROR_HANDLER = 5
    ERROR = 6
    SKIPPED = 7
```

Sources: [src/crawlee/_request.py:21-32]()

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> UNPROCESSED: Request created / added
    UNPROCESSED --> SKIPPED: Blocked by robots.txt
    UNPROCESSED --> BEFORE_NAV: Fetched by crawler
    BEFORE_NAV --> AFTER_NAV: Pre-navigation hooks complete
    AFTER_NAV --> REQUEST_HANDLER: Navigation successful
    AFTER_NAV --> ERROR_HANDLER: Navigation error
    REQUEST_HANDLER --> DONE: Handler completes successfully
    REQUEST_HANDLER --> ERROR_HANDLER: Handler raises exception
    ERROR_HANDLER --> UNPROCESSED: Retries remaining (reclaim_request)
    ERROR_HANDLER --> ERROR: Max retries exceeded
    DONE --> [*]
    ERROR --> [*]
    SKIPPED --> [*]
```
*Figure 3: Request lifecycle state transitions mapping to `RequestState` in `src/crawlee/_request.py`.*

Sources: [src/crawlee/_request.py:21-32](), [src/crawlee/_request.py:354-370]()

---

## Deduplication and RequestQueue Integration

The `RequestQueue` storage component uses `unique_key` to manage deduplication.

### Queue Deduplication Workflow

When a request is added via `add_request()`, the queue verifies whether its `unique_key` already exists. If present and handled, or present and pending, it avoids duplicate insertions unless `always_enqueue=True` is set (which appends a random cryptographic suffix).

Sources: [src/crawlee/_request.py:282-302](), [tests/unit/storages/test_request_queue.py:124-175]()

Sources:
- `src/crawlee/_request.py`
- `src/crawlee/_utils/requests.py`
- `tests/unit/_utils/test_requests.py`

---

# Page: HTTP Clients

# HTTP Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/architecture_overview.mdx](docs/guides/architecture_overview.mdx)
- [docs/guides/code_examples/http_clients/parsel_httpx_example.py](docs/guides/code_examples/http_clients/parsel_httpx_example.py)
- [docs/guides/code_examples/http_headers/set_headers.py](docs/guides/code_examples/http_headers/set_headers.py)
- [docs/guides/http_clients.mdx](docs/guides/http_clients.mdx)
- [docs/guides/http_headers.mdx](docs/guides/http_headers.mdx)
- [src/crawlee/crawlers/_playwright/_playwright_http_client.py](src/crawlee/crawlers/_playwright/_playwright_http_client.py)
- [src/crawlee/http_clients/_base.py](src/crawlee/http_clients/_base.py)
- [src/crawlee/http_clients/_curl_impersonate.py](src/crawlee/http_clients/_curl_impersonate.py)
- [src/crawlee/http_clients/_httpx.py](src/crawlee/http_clients/_httpx.py)
- [src/crawlee/http_clients/_impit.py](src/crawlee/http_clients/_impit.py)
- [tests/unit/crawlers/_playwright/test_playwright_http_client.py](tests/unit/crawlers/_playwright/test_playwright_http_client.py)
- [tests/unit/http_clients/test_curl_impersonate.py](tests/unit/http_clients/test_curl_impersonate.py)
- [tests/unit/http_clients/test_http_clients.py](tests/unit/http_clients/test_http_clients.py)
- [tests/unit/http_clients/test_httpx.py](tests/unit/http_clients/test_httpx.py)
- [tests/unit/http_clients/test_impit.py](tests/unit/http_clients/test_impit.py)

</details>



HTTP clients are responsible for executing HTTP requests in Crawlee's HTTP-based crawlers (subclasses of `AbstractHttpCrawler`). They provide a unified abstraction for making HTTP requests with support for sessions, proxies, cookies, and error handling. Crawlee offers multiple HTTP client implementations based on different underlying libraries to suit various use cases.

For browser-based crawling using Playwright, see [PlaywrightCrawler](#5.3). For session and proxy management that works with HTTP clients, see [Session and Proxy Management](#3.3).

Sources: [src/crawlee/http_clients/_base.py:75-126](), [docs/guides/http_clients.mdx:16-18]()

---

## Architecture Overview

The HTTP client system is built around an abstract interface (`HttpClient`) that defines the contract for all HTTP client implementations. This allows crawlers to work with any HTTP client implementation interchangeably.

### HTTP Client Class Hierarchy

```mermaid
classDiagram
    class HttpClient {
        <<abstract>>
        +crawl(request, session, proxy_info, statistics, timeout) HttpCrawlingResult
        +send_request(url, method, headers, payload, session, proxy_info, timeout) HttpResponse
        +stream(url, method, headers, payload, session, proxy_info, timeout) AsyncContextManager
        +cleanup() None
        -_persist_cookies_per_session: bool
        -_active: bool
    }
    
    class HttpResponse {
        <<protocol>>
        +http_version: str
        +status_code: int
        +headers: HttpHeaders
        +read() bytes
        +read_stream() AsyncIterator
    }
    
    class HttpCrawlingResult {
        +http_response: HttpResponse
    }
    
    class ImpitHttpClient {
        +crawl()
        +send_request()
        +stream()
        +cleanup()
        -_client_by_proxy_url: dict
    }
    
    class HttpxHttpClient {
        +crawl()
        +send_request()
        +stream()
        +cleanup()
        -_client_by_proxy_url: dict
        -_transport: _HttpxTransport
        -_header_generator: HeaderGenerator
    }
    
    class CurlImpersonateHttpClient {
        +crawl()
        +send_request()
        +stream()
        +cleanup()
        -_client_by_proxy_url: dict
    }
    
    HttpClient <|-- ImpitHttpClient
    HttpClient <|-- HttpxHttpClient
    HttpClient <|-- CurlImpersonateHttpClient
    HttpClient ..> HttpResponse : uses
    HttpClient ..> HttpCrawlingResult : returns
    HttpCrawlingResult *-- HttpResponse
```

Sources: [src/crawlee/http_clients/_base.py:23-225](), [src/crawlee/http_clients/_httpx.py:111-168](), [src/crawlee/http_clients/_curl_impersonate.py:128-164](), [src/crawlee/http_clients/_impit.py:111-164]()

---

### Base Components

#### HttpClient Abstract Class

The `HttpClient` abstract base class (`[src/crawlee/http_clients/_base.py:75-196]()`) defines three core abstract methods that all implementations must provide:

| Method | Purpose | Returns |
|--------|---------|---------|
| `crawl()` | Execute a `Request` object during crawler operation | `HttpCrawlingResult` |
| `send_request()` | Make an arbitrary HTTP request (used by context helpers) | `HttpResponse` |
| `stream()` | Stream large responses without loading into memory | Async context manager yielding `HttpResponse` |

All HTTP clients also implement the async context manager protocol (`__aenter__`/`__aexit__`) for proper resource management and a `cleanup()` method for releasing connection pools and sessions (`[src/crawlee/http_clients/_base.py:193-196]()`).

Sources: [src/crawlee/http_clients/_base.py:75-196]()

#### HttpResponse Protocol

The `HttpResponse` protocol (`[src/crawlee/http_clients/_base.py:23-59]()`) defines the interface that all response objects must implement:

- `http_version`: String representation of HTTP version (e.g., `"HTTP/1.1"`, `"HTTP/2"`)
- `status_code`: Integer HTTP status code
- `headers`: `HttpHeaders` object containing response headers
- `read()`: Async method to read the entire response body into memory
- `read_stream()`: Async iterator to read response body chunks sequentially

Sources: [src/crawlee/http_clients/_base.py:23-59]()

#### HttpCrawlingResult

A frozen dataclass (`[src/crawlee/http_clients/_base.py:61-72]()`) containing the `HttpResponse` from a crawl operation. This is the primary return value from `HttpClient.crawl()` and is used to construct crawler-specific contexts (such as `BeautifulSoupCrawlingContext` or `ParselCrawlingContext`).

Sources: [src/crawlee/http_clients/_base.py:61-72]()

---

## HTTP Client Implementations

Crawlee provides three HTTP client implementations, each backed by a different underlying HTTP library:

| Implementation | Library | Default | Key Features | Optional Dependency |
|----------------|---------|---------|--------------|---------------------|
| `ImpitHttpClient` | `impit` | ✓ | Fast, lightweight, modern HTTP/2 support | No (core dependency) |
| `HttpxHttpClient` | `httpx2` | ✗ | Full-featured, HTTP/2, extensible, `HeaderGenerator` integration | Yes (`httpx` extra) |
| `CurlImpersonateHttpClient` | `curl-cffi` | ✗ | Browser impersonation, TLS fingerprinting | Yes (`curl-impersonate` extra) |

Sources: [src/crawlee/http_clients/_impit.py:111-164](), [src/crawlee/http_clients/_httpx.py:111-168](), [src/crawlee/http_clients/_curl_impersonate.py:128-164]()

---

### ImpitHttpClient (Default)

The `ImpitHttpClient` (`[src/crawlee/http_clients/_impit.py:111-164]()`) is the default HTTP client in Crawlee. It uses the `impit` library, providing a lightweight HTTP/2 client with built-in redirection handling, proxy support, and automated error mapping.

**Characteristics:**
- Default choice for HTTP-based crawlers (`HttpCrawler`, `ParselCrawler`, `BeautifulSoupCrawler`)
- Fast, asynchronous execution with support for HTTP/3 (`http3=True`) and custom browser profiles (`browser='firefox'`)
- Automatic redirect following and translation according to the WHATWG Fetch specification (`[src/crawlee/http_clients/_impit.py:66-77]()`)

Sources: [src/crawlee/http_clients/_impit.py:111-164]()

---

### HttpxHttpClient

The `HttpxHttpClient` (`[src/crawlee/http_clients/_httpx.py:111-168]`) uses the `httpx2` library, offering extensive configuration options, custom transport layers, and header generation.

**Key Features:**

- **Header Generation**: Integrates with `HeaderGenerator` (`[src/crawlee/http_clients/_httpx.py:130-139]()`) to generate realistic browser-like headers, avoiding common bot detection heuristics.
- **Custom Transport Layer**: Uses `_HttpxTransport` (`[src/crawlee/http_clients/_httpx.py:71-108]()`) to manage session cookies across request hops while sharing connection pools.
- **Connection Pooling**: Maintains a cache of `httpx2.AsyncClient` instances keyed by proxy URL (`_client_by_proxy_url`).

Sources: [src/crawlee/http_clients/_httpx.py:71-168]()

---

### CurlImpersonateHttpClient

The `CurlImpersonateHttpClient` (`[src/crawlee/http_clients/_curl_impersonate.py:128-164]()`) uses the `curl-cffi` library to provide native TLS fingerprinting and browser impersonation (e.g., impersonating Chrome).

**Key Features:**

- **Browser Impersonation**: Bypasses advanced anti-bot protections by mimicking browser TLS handshakes and headers (`[src/crawlee/http_clients/_curl_impersonate.py:152-164]()`).
- **Custom Session Handling**: Implements `_AsyncSession` with `_EmptyCookies` (`[src/crawlee/http_clients/_curl_impersonate.py:49-70]()`) to delegate cookie management entirely to Crawlee's `Session` layer.

Sources: [src/crawlee/http_clients/_curl_impersonate.py:49-164]()

---

## Request Flow and Integration

### HTTP Client Request Flow in Crawler Context

```mermaid
sequenceDiagram
    participant Crawler as AbstractHttpCrawler
    participant Client as HttpClient
    participant Proxy as ProxyConfiguration
    participant Session as Session
    participant Stats as Statistics
    
    Note over Crawler: "Process Request from Queue"
    
    Crawler->>Proxy: "get_new_proxy_info()"
    Proxy-->>Crawler: "ProxyInfo"
    
    Crawler->>Session: "Get/Create Session"
    Session-->>Crawler: "Session object"
    
    Crawler->>Client: "crawl(request, session, proxy_info, statistics, timeout)"
    
    Note over Client: "Select/Create client for proxy"
    
    Client->>Client: "_get_client(proxy_url)"
    
    Note over Client: "Build HTTP request with headers"
    
    Client->>Client: "Add cookies from session"
    
    Client->>Client: "Execute HTTP request"
    
    alt Proxy Error
        Client-->>Crawler: "Raise ProxyError"
        Crawler->>Proxy: "Mark proxy as bad"
    else Timeout
        Client-->>Crawler: "Raise asyncio.TimeoutError"
    else Success
        Client->>Session: "Store response cookies"
        Client->>Stats: "register_status_code()"
        Client-->>Crawler: "HttpCrawlingResult"
    end
    
    Note over Crawler: "Create crawling context"
    Note over Crawler: "Execute user request handler"
```

Sources: [src/crawlee/http_clients/_base.py:100-125](), [src/crawlee/http_clients/_httpx.py:143-181](), [src/crawlee/http_clients/_curl_impersonate.py:168-186]()

---

## Common Features Across Implementations

### Session and Cookie Management

All HTTP client implementations support cookie persistence through Crawlee's `Session` objects (`[src/crawlee/http_clients/_base.py:79-89]()`). When `persist_cookies_per_session=True`, response cookies are automatically extracted and stored in the active `Session` object, ensuring isolated cookie jars per session across requests.

Sources: [src/crawlee/http_clients/_base.py:79-89](), [src/crawlee/http_clients/_httpx.py:71-108](), [src/crawlee/http_clients/_curl_impersonate.py:49-70]()

### Proxy Support and Error Detection

Implementations maintain separate client instances per proxy URL to ensure proper connection pooling and isolation. Proxy-related errors are caught across all client implementations and translated into Crawlee's standard `ProxyError` exception (`[src/crawlee/http_clients/_httpx.py:278-318]`, `[src/crawlee/http_clients/_curl_impersonate.py:270-292]`, `[src/crawlee/http_clients/_impit.py:185-190]()`).

Sources: [src/crawlee/http_clients/_httpx.py:278-318](), [src/crawlee/http_clients/_curl_impersonate.py:270-292](), [src/crawlee/http_clients/_impit.py:185-190]()

### Streaming Support

Clients provide the `stream()` method as an asynchronous context manager (`[src/crawlee/http_clients/_base.py:160-190]()`) allowing chunked processing of large payloads via `HttpResponse.read_stream()`.

Sources: [src/crawlee/http_clients/_base.py:160-190]()

---

## Configuration and Usage

### Basic Usage Example

```python
from crawlee.crawlers import HttpCrawler
from crawlee.http_clients import HttpxHttpClient

http_client = HttpxHttpClient(
    persist_cookies_per_session=True,
    http1=True,
    http2=True,
)

crawler = HttpCrawler(
    http_client=http_client,
)
```

Sources: [docs/guides/http_clients.mdx:118]()

---

## Resource Management

HTTP clients manage underlying connections and event loops via asynchronous context manager protocols and explicit `cleanup()` methods (`[src/crawlee/http_clients/_base.py:193-196]()`). Calling `cleanup()` closes all cached proxy client sessions and releases transport resources.

Sources: [src/crawlee/http_clients/_base.py:193-196](), [src/crawlee/http_clients/_httpx.py:349-356](), [src/crawlee/http_clients/_curl_impersonate.py:318-322]()

---

# Page: Session and Proxy Management

# Session and Proxy Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/code_examples/cookie_management/initial_cookies.py](docs/guides/code_examples/cookie_management/initial_cookies.py)
- [docs/guides/code_examples/cookie_management/persist_cookies.py](docs/guides/code_examples/cookie_management/persist_cookies.py)
- [docs/guides/code_examples/cookie_management/playwright_cookies.py](docs/guides/code_examples/cookie_management/playwright_cookies.py)
- [docs/guides/code_examples/cookie_management/read_write_cookies.py](docs/guides/code_examples/cookie_management/read_write_cookies.py)
- [docs/guides/code_examples/cookie_management/retry_pinned_session.py](docs/guides/code_examples/cookie_management/retry_pinned_session.py)
- [docs/guides/code_examples/cookie_management/retry_restore_cookies.py](docs/guides/code_examples/cookie_management/retry_restore_cookies.py)
- [docs/guides/code_examples/cookie_management/retry_single_session.py](docs/guides/code_examples/cookie_management/retry_single_session.py)
- [docs/guides/cookie_management.mdx](docs/guides/cookie_management.mdx)
- [docs/guides/session_management.mdx](docs/guides/session_management.mdx)
- [src/crawlee/_utils/recoverable_state.py](src/crawlee/_utils/recoverable_state.py)
- [src/crawlee/proxy_configuration.py](src/crawlee/proxy_configuration.py)
- [src/crawlee/sessions/__init__.py](src/crawlee/sessions/__init__.py)
- [src/crawlee/sessions/_cookies.py](src/crawlee/sessions/_cookies.py)
- [src/crawlee/sessions/_session.py](src/crawlee/sessions/_session.py)
- [src/crawlee/statistics/__init__.py](src/crawlee/statistics/__init__.py)
- [src/crawlee/storage_clients/_redis/_dataset_client.py](src/crawlee/storage_clients/_redis/_dataset_client.py)
- [src/crawlee/storage_clients/_redis/_request_queue_client.py](src/crawlee/storage_clients/_redis/_request_queue_client.py)
- [tests/unit/_utils/test_timedelta_ms.py](tests/unit/_utils/test_timedelta_ms.py)
- [tests/unit/proxy_configuration/test_new_proxy_info.py](tests/unit/proxy_configuration/test_new_proxy_info.py)
- [tests/unit/proxy_configuration/test_tiers.py](tests/unit/proxy_configuration/test_tiers.py)
- [tests/unit/sessions/test_cookies.py](tests/unit/sessions/test_cookies.py)
- [tests/unit/sessions/test_models.py](tests/unit/sessions/test_models.py)
- [tests/unit/sessions/test_session.py](tests/unit/sessions/test_session.py)
- [tests/unit/storage_clients/_redis/test_redis_dataset_client.py](tests/unit/storage_clients/_redis/test_redis_dataset_client.py)
- [tests/unit/storage_clients/_redis/test_redis_rq_client.py](tests/unit/storage_clients/_redis/test_redis_rq_client.py)
- [tests/unit/storages/conftest.py](tests/unit/storages/conftest.py)

</details>



This document explains the session pooling, cookie management, proxy rotation, session error tracking, and the `SessionPool` and `ProxyConfiguration` components in the Crawlee Python framework. These subsystems cooperate to maintain stateful crawling sessions across HTTP and browser-based clients while avoiding IP blocking and rate limiting.

## Session Management

The session management subsystem centers around `SessionPool`, individual `Session` instances, and `SessionCookies` for handling persistent state, cookies, error tracking, and usage limits across scraping targets.

### SessionPool and Session Lifecycle

`SessionPool` manages a collection of `Session` instances. Each `Session` encapsulates cookies, custom user data, error scores, and usage counters.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        SP["SessionPool"]
        S["Session"]
        SC["SessionCookies"]
        CJ["CookieJar"]
    end
    
    SP -->|"_create_session()"| S
    S -->|"contains"| SC
    SC -->|"wraps"| CJ
```
Sources: [src/crawlee/sessions/_session.py:24-83]()

A session becomes unusable when any of the following conditions are met:
1. `error_score >= max_error_score` (default threshold is `3.0`, incremented via `mark_bad()` [tests/unit/sessions/test_session.py:60-64](), decremented via `mark_good()`).
2. `usage_count >= max_usage_count` (default is `50`).
3. `is_expired` is `True` (based on `max_age`, default `50` minutes).
4. Explicitly retired via `retire()`.

Sources: [src/crawlee/sessions/_session.py:147-165](), [tests/unit/sessions/test_session.py:83-90]()

### Cookie Management and Serialization

The `SessionCookies` class abstracts cookie storage, supporting bidirectional conversion between Python's standard `http.cookiejar.CookieJar` and browser-compatible formats (such as Playwright cookie structures).

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        SC["SessionCookies"]
        CJ["http.cookiejar.CookieJar"]
        CP["CookieParam"]
        PCP["PlaywrightCookieParam"]
    end
    
    SC -->|"jar"| CJ
    SC -->|"_convert_cookie_to_dict()"| CP
    SC -->|"_to_playwright()"| PCP
```
Sources: [src/crawlee/sessions/_cookies.py:73-187]()

`SessionCookies` supports setting cookies with modern attributes (`SameSite`, `Secure`, `HttpOnly`, `Domain`, `Path`, `Expires`) and parsing raw `Set-Cookie` response headers via `extract_cookies_from_headers()`.

Sources: [src/crawlee/sessions/_cookies.py:102-173](), [tests/unit/sessions/test_cookies.py:151-172]()

---

## Proxy Management

The proxy management subsystem allows routing requests through proxy servers using `ProxyConfiguration` and generating connection parameters via `ProxyInfo`.

### ProxyConfiguration and Rotation Strategies

`ProxyConfiguration` initializes with exactly one of three routing strategies: `proxy_urls` (round-robin rotation), `tiered_proxy_urls` (fallback tiers where retries escalate the tier), or a custom `new_url_function` callable.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        PC["ProxyConfiguration"]
        PI["ProxyInfo"]
        PTT["_ProxyTierTracker"]
    end
    
    PC -->|"_pick_url()"| PTT
    PC -->|"new_proxy_info()"| PI
```
Sources: [src/crawlee/proxy_configuration.py:56-157]()

### ProxyInfo and Port Inference

When `new_proxy_info()` is invoked, it evaluates the session ID and request retry state to yield a `ProxyInfo` dataclass instance containing the resolved URL, scheme, hostname, port, username, and password. Ports are automatically inferred from the URL scheme (`80` for `http`, `443` for `https`) if omitted.

```python
# Example proxy configuration usage
config = ProxyConfiguration(proxy_urls=['http://proxy.com:1111'])
proxy_info = await config.new_proxy_info(session_id='session_1', request=None, proxy_tier=None)
```

Sources: [src/crawlee/proxy_configuration.py:24-54](), [src/crawlee/proxy_configuration.py:114-157](), [tests/unit/proxy_configuration/test_new_proxy_info.py:159-178]()

---

## Session Error Tracking and Proxy Rotation

Crawlee tracks errors at both the session and proxy levels to handle blocked requests, rate limits, and network failures.

### Error Escalation Flow

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        HC["HttpClient"]
        PE["ProxyError"]
        SE["SessionError"]
        S["Session.mark_bad()"]
    end
    
    HC -->|"detects blocked/proxy error"| PE
    PE -->|"inherits from"| SE
    SE -->|"triggers rotation"| S
```
Sources: [src/crawlee/sessions/_session.py:60-64](), [src/crawlee/errors.py:33-53]()

When an HTTP client encounters a network or status-code block matching rotation patterns, it raises `ProxyError` or `SessionError`. The crawling loop catches this, marks the current session bad, rotates to a fresh session or proxy tier, and retries the request up to configured rotation limits.

Sources: [src/crawlee/sessions/_session.py:60-64](), [src/crawlee/proxy_configuration.py:36-68]()

---

# Page: Request Loaders and Throttling

# Request Loaders and Throttling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/code_examples/playwright_crawler_adaptive/handler.py](docs/guides/code_examples/playwright_crawler_adaptive/handler.py)
- [docs/guides/code_examples/request_loaders/rl_basic_example.py](docs/guides/code_examples/request_loaders/rl_basic_example.py)
- [docs/guides/code_examples/request_loaders/rl_tandem_example.py](docs/guides/code_examples/request_loaders/rl_tandem_example.py)
- [docs/guides/code_examples/request_loaders/rl_tandem_example_explicit.py](docs/guides/code_examples/request_loaders/rl_tandem_example_explicit.py)
- [docs/guides/code_examples/request_loaders/sitemap_tandem_example.py](docs/guides/code_examples/request_loaders/sitemap_tandem_example.py)
- [docs/guides/code_examples/request_loaders/sitemap_tandem_example_explicit.py](docs/guides/code_examples/request_loaders/sitemap_tandem_example_explicit.py)
- [docs/guides/code_examples/request_throttling/throttling_example.py](docs/guides/code_examples/request_throttling/throttling_example.py)
- [docs/guides/request_throttling.mdx](docs/guides/request_throttling.mdx)
- [docs/guides/service_locator.mdx](docs/guides/service_locator.mdx)
- [src/crawlee/_utils/http.py](src/crawlee/_utils/http.py)
- [src/crawlee/_utils/log.py](src/crawlee/_utils/log.py)
- [src/crawlee/_utils/sitemap.py](src/crawlee/_utils/sitemap.py)
- [src/crawlee/_utils/web.py](src/crawlee/_utils/web.py)
- [src/crawlee/errors.py](src/crawlee/errors.py)
- [src/crawlee/request_loaders/__init__.py](src/crawlee/request_loaders/__init__.py)
- [src/crawlee/request_loaders/_request_manager.py](src/crawlee/request_loaders/_request_manager.py)
- [src/crawlee/request_loaders/_request_manager_tandem.py](src/crawlee/request_loaders/_request_manager_tandem.py)
- [src/crawlee/request_loaders/_sitemap_request_loader.py](src/crawlee/request_loaders/_sitemap_request_loader.py)
- [src/crawlee/request_loaders/_throttling_request_manager.py](src/crawlee/request_loaders/_throttling_request_manager.py)
- [tests/unit/_utils/test_sitemap.py](tests/unit/_utils/test_sitemap.py)
- [tests/unit/request_loaders/test_sitemap_request_loader.py](tests/unit/request_loaders/test_sitemap_request_loader.py)
- [tests/unit/test_throttling_request_manager.py](tests/unit/test_throttling_request_manager.py)
- [tests/unit/utils.py](tests/unit/utils.py)

</details>



This document covers the request loading and management subsystem of Crawlee Python, focusing on the `RequestLoader` and `RequestManager` base abstractions, concrete loaders like `SitemapRequestLoader`, the `RequestManagerTandem` pattern for combining static and dynamic queues, and domain-level rate limiting via `ThrottlingRequestManager`.

---

## 1. RequestLoader and RequestManager Abstractions

Crawlee decouples the source of requests from the execution logic of crawlers using two primary abstract base classes: `RequestLoader` and `RequestManager`.

*   **`RequestLoader`**: A read-only abstraction responsible for yielding requests to the crawler. It tracks total counts, handled counts, and whether the loading source is finished or empty.
*   **`RequestManager`**: Extends `RequestLoader` by adding write capabilities—specifically `add_request`, `add_requests`, `reclaim_request`, `drop`, and `purge` [src/crawlee/request_loaders/_request_manager.py:18-81](). This is typically backed by persistent storage such as a `RequestQueue`.

```mermaid
graph TD
    subcode["Code Entity Space"]
    RL["RequestLoader"] -->|Extends| RM["RequestManager"]
    RM -->|Implemented by| RQ["RequestQueue"]
    RL -->|Implemented by| SRL["SitemapRequestLoader"]
    RMT["RequestManagerTandem"] -->|Wraps| RL
    RMT -->|Wraps| RM
    TRM["ThrottlingRequestManager"] -->|Wraps| RM

    classDef default fill:none,stroke:#000,stroke-width:2px;
```

*Sources: [src/crawlee/request_loaders/_request_manager.py:18-81](), [src/crawlee/request_loaders/_request_manager_tandem.py:24-111](), [src/crawlee/request_loaders/_throttling_request_manager.py:47-133]()*, [src/crawlee/request_loaders/_sitemap_request_loader.py:103-141]().

---

## 2. SitemapRequestLoader and Parsing Subsystem

The `SitemapRequestLoader` reads and parses URLs directly from XML or plain text sitemaps conforming to the sitemap protocol [src/crawlee/request_loaders/_sitemap_request_loader.py:105-117](). It fetches sitemaps in the background and populates an internal queue, allowing crawlers to start processing before all sitemaps are fully parsed.

### State Management and Parsing Architecture

State persistence and background tracking are managed via `SitemapRequestLoaderState`, which tracks `url_queue`, `in_progress`, `pending_sitemap_urls`, and processing depth [src/crawlee/request_loaders/_sitemap_request_loader.py:43-102]().

XML parsing is performed using an event-driven SAX handler (`_XMLSaxSitemapHandler`) that streams elements (`urlset`, `sitemapindex`, `loc`, `lastmod`, `changefreq`, `priority`) without loading entire multi-megabyte XML files into memory [src/crawlee/_utils/sitemap.py:115-170]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    SURL["SitemapSource"] -->|Parsed by| PS["parse_sitemap"]
    PS -->|XML Stream| SAX["_XMLSaxSitemapHandler"]
    PS -->|Plain Text| TXT["_TxtSitemapParser"]
    SAX -->|Emits Items| SRL["SitemapRequestLoader"]
    SRL -->|Persists State via| SRS["SitemapRequestLoaderState"]
    SRL -->|Enqueues to| UQ["url_queue"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```

*Sources: [src/crawlee/request_loaders/_sitemap_request_loader.py:43-141](), [src/crawlee/_utils/sitemap.py:115-199]()*.

---

## 3. RequestManagerTandem

`RequestManagerTandem` combines a read-only `RequestLoader` (such as `SitemapRequestLoader` or `RequestList`) with a read-write `RequestManager` (such as `RequestQueue`) [src/crawlee/request_loaders/_request_manager_tandem.py:24-33](). 

### Data Flow and Migration

When `fetch_next_request()` is invoked, the tandem loader pulls items from the underlying read-only loader, instantly registers them into the read-write manager with `forefront=True`, marks them handled in the loader, and subsequently fetches them from the manager [src/crawlee/request_loaders/_request_manager_tandem.py:76-99](). This allows newly discovered static URLs to be crawled alongside dynamically enqueued crawler links while maintaining unified queue state.

```mermaid
graph TD
    subcode["Code Entity Space"]
    RMT["RequestManagerTandem"] -->|Fetches from| ROL["_read_only_loader"]
    ROL -->|Yields Request| RMT
    RMT -->|Adds to Front| RWM["_read_write_manager"]
    RMT -->|Marks Handled| ROL
    RMT -->|Fetches Next| RWM

    classDef default fill:none,stroke:#000,stroke-width:2px;
```

*Sources: [src/crawlee/request_loaders/_request_manager_tandem.py:24-111]()*.

---

## 4. ThrottlingRequestManager and Domain Throttling

`ThrottlingRequestManager` wraps another request manager and enforces per-domain rate limits (triggered by HTTP 429 responses or `robots.txt` crawl-delay directives) [src/crawlee/request_loaders/_throttling_request_manager.py:47-63]().

### Throttling Mechanics and Data Flow

1. **Insertion Routing**: When `add_request()` is called, requests targeting explicitly configured domains are routed directly into dedicated per-domain sub-managers [docs/guides/request_throttling.mdx:35](). All other requests fall through to the `inner` manager [src/crawlee/request_loaders/_throttling_request_manager.py:104-105]().
2. **Exponential Backoff**: Upon receiving an HTTP 429 response, backoff timers are armed per domain, doubling from `base_delay` up to `max_delay` [docs/guides/request_throttling.mdx:37](). `Retry-After` headers take precedence when present [docs/guides/request_throttling.mdx:37]().
3. **Fair Scheduling**: `fetch_next_request()` selects from sub-managers whose cooldown periods have expired, prioritizing domains waiting the longest while releasing worker slots when all domains are rate-limited [docs/guides/request_throttling.mdx:41-43]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    TRM["ThrottlingRequestManager"] -->|Domain Matches Config?| Check{Is Listed Domain?}
    Check -->|Yes| SubMgr["_sub_managers[domain]"]
    Check -->|No| Inner["_inner (RequestQueue)"]
    SubMgr -->|Cooldown Active?| Cooldown{Throttled?}
    Cooldown -->|Yes| Skip["Skip / Release Slot"]
    Cooldown -->|No| Fetch["fetch_next_request()"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```

### Persistent Rate Limiting

If a domain continuously rate-limits requests past `max_domain_stall` (default: 15 minutes), the crawler stops waiting and raises `PersistentRateLimitError` once all other work is complete [docs/guides/request_throttling.mdx:49]().

```python
from crawlee.crawlers import BasicCrawler
from crawlee.request_loaders import ThrottlingRequestManager
from crawlee.storages import RequestQueue

queue = await RequestQueue.open()
throttler = ThrottlingRequestManager(
    inner=queue,
    domains=['api.example.com', 'slow-site.org'],
    request_manager_opener=RequestQueue.open,
)
crawler = BasicCrawler(request_manager=throttler)
```

*Sources: [src/crawlee/request_loaders/_throttling_request_manager.py:47-133](), [src/crawlee/errors.py:124-140](), [docs/guides/request_throttling.mdx:12-78]()*.

---

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/code_examples/storages/opening.py](docs/guides/code_examples/storages/opening.py)
- [docs/guides/request_loaders.mdx](docs/guides/request_loaders.mdx)
- [docs/guides/storages.mdx](docs/guides/storages.mdx)
- [src/crawlee/storages/_dataset.py](src/crawlee/storages/_dataset.py)
- [src/crawlee/storages/_key_value_store.py](src/crawlee/storages/_key_value_store.py)
- [src/crawlee/storages/_request_queue.py](src/crawlee/storages/_request_queue.py)
- [src/crawlee/storages/_storage_instance_manager.py](src/crawlee/storages/_storage_instance_manager.py)
- [tests/unit/storage_clients/_memory/test_memory_kvs_client.py](tests/unit/storage_clients/_memory/test_memory_kvs_client.py)
- [tests/unit/storages/test_dataset.py](tests/unit/storages/test_dataset.py)
- [tests/unit/storages/test_key_value_store.py](tests/unit/storages/test_key_value_store.py)
- [tests/unit/storages/test_request_queue.py](tests/unit/storages/test_request_queue.py)
- [tests/unit/storages/test_storage_instance_manager.py](tests/unit/storages/test_storage_instance_manager.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Crawlee's storage architecture, explaining how data persistence, request management, structured results, and key-value artifacts are organized and managed across different storage types and backend implementations. 

For detailed documentation on the high-level storage APIs (`RequestQueue`, `Dataset`, `KeyValueStore`) and the `StorageInstanceManager`, see [Storage Abstractions](#4.1). For details on backend storage implementations (`SqlStorageClient`, `RedisStorageClient`, `FileSystemStorageClient`, `MemoryStorageClient`), named vs. unnamed storage scoping, and `purge_on_start` behavior, see [Storage Clients and Backends](#4.2).

---

## Storage Architecture Overview

The storage system bridges high-level user-facing data operations with underlying persistence layers through a three-tier architecture: high-level storage classes, the `StorageInstanceManager` caching layer, and the pluggable `StorageClient` abstraction.

Title: Storage System Architecture Overview
```mermaid
graph TB
    subgraph "High-Level Storage APIs"
        RQ["RequestQueue<br/>src/crawlee/storages/_request_queue.py"]
        DS["Dataset<br/>src/crawlee/storages/_dataset.py"]
        KVS["KeyValueStore<br/>src/crawlee/storages/_key_value_store.py"]
    end
    
    subgraph "Storage Instance Management"
        SIM["StorageInstanceManager<br/>src/crawlee/storages/_storage_instance_manager.py"]
        Cache["Storage Instance Cache"]
    end
    
    subgraph "Storage Client Abstraction"
        RQClient["RequestQueueClient<br/>src/crawlee/storage_clients/_base.py"]
        DSClient["DatasetClient<br/>src/crawlee/storage_clients/_base.py"]
        KVSClient["KeyValueStoreClient<br/>src/crawlee/storage_clients/_base.py"]
    end
    
    subgraph "Backend Implementations"
        MemorySC["MemoryStorageClient<br/>src/crawlee/storage_clients/_memory/"]
        FSSC["FileSystemStorageClient<br/>src/crawlee/storage_clients/_file_system/"]
        SqlSC["SqlStorageClient<br/>src/crawlee/storage_clients/_sql/"]
        RedisSC["RedisStorageClient<br/>src/crawlee/storage_clients/_redis/"]
    end
    
    RQ --> SIM
    DS --> SIM
    KVS --> SIM
    
    SIM --> Cache
    SIM --> RQClient
    SIM --> DSClient
    SIM --> KVSClient
    
    RQClient --> MemorySC
    DSClient --> FSSC
    KVSClient --> SqlSC
    RQClient --> RedisSC
```

Sources:
- [src/crawlee/storages/_request_queue.py:34-73]()
- [src/crawlee/storages/_dataset.py:33-67]()
- [src/crawlee/storages/_key_value_store.py:40-68]()
- [src/crawlee/storages/_storage_instance_manager.py:69-74]()

---

## Three Storage Types

Crawlee provides three specialized storage primitives, each targeting a distinct data handling workflow:

| Storage Type | Primary Role | Data Paradigm | Immutability / Mutability |
|-------------|--------------|---------------|--------------------------|
| **RequestQueue** | Managing and deduplicating URLs | Queue of `Request` objects | Stateful queue (pending, in-progress, handled) |
| **Dataset** | Storing tabular or structured results | Sequence of JSON-serializable records | Append-only immutable records |
| **KeyValueStore** | Storing arbitrary artifacts and state | Key-value dictionary with MIME types | Read, write, delete arbitrary keys |

For comprehensive method signatures, code examples, and usage patterns for each storage type, see [Storage Abstractions](#4.1).

Sources:
- [src/crawlee/storages/_request_queue.py:34-73]()
- [src/crawlee/storages/_dataset.py:33-67]()
- [src/crawlee/storages/_key_value_store.py:40-68]()

---

## Storage Clients and Backends

The `StorageClient` interface defines how storage clients create backend-specific clients for request queues, datasets, and key-value stores. Crawlee supports multiple out-of-the-box backend implementations ranging from ephemeral in-memory stores to robust SQL databases and distributed Redis clusters.

For detailed breakdowns of individual backend clients—including SQLAlchemy models, Redis key schemas, file-system disk layouts, and caching mechanisms—see [Storage Clients and Backends](#4.2), which includes:
- [SQL Storage Client](#4.2.1)
- [Redis Storage Client](#4.2.2)
- [File System and Memory Clients](#4.2.3)

Sources:
- [src/crawlee/storage_clients/_base.py:1-50]()
- [tests/unit/storages/test_storage_instance_manager.py:27-50]()

---

## Storage Instance Management and Caching

The `StorageInstanceManager` coordinates opening and caching of storage instances across the framework. When `open()` is invoked on any storage class (`RequestQueue`, `Dataset`, or `KeyValueStore`), the manager verifies whether an instance matching the requested storage type, identifier (`id`, `name`, or `alias`), and configuration cache key already exists in memory.

Title: Storage Instance Opening Flow
```mermaid
sequenceDiagram
    participant User
    participant Storage as "RequestQueue<br/>Dataset<br/>KeyValueStore"
    participant SIM as "StorageInstanceManager"
    participant Cache as "Instance Cache"
    participant Client as "StorageClient"
    
    User->>Storage: open(name='my-queue')
    Storage->>SIM: open_storage_instance()
    SIM->>Cache: Check cache
    
    alt Instance exists in cache
        Cache-->>SIM: Return cached instance
        SIM-->>Storage: Return instance
    else Instance not in cache
        SIM->>Client: create_rq_client()
        Client-->>SIM: Return client
        SIM->>Storage: Create new instance
        SIM->>Cache: Store in cache
        SIM-->>Storage: Return new instance
    end
    
    Storage-->>User: Return instance
```

Sources:
- [src/crawlee/storages/_storage_instance_manager.py:69-132]()
- [tests/unit/storages/test_storage_instance_manager.py:35-41]()

---

## Named vs. Unnamed Storage and Lifecycle

Storage instances can be scoped globally or per-run:
- **Named Storages**: Identified by a persistent `name` (e.g., `name='my-queue'`), persisting across crawler runs and useful for sharing data between executions.
- **Unnamed Storages**: Identified by an `alias` or default scope (`name=None`), which are temporary and scoped to a single run. By default, these are purged on crawler startup (`purge_on_start`).

For complete details on scoping, isolation, and purge behaviors, see [Storage Clients and Backends](#4.2).

Sources:
- [src/crawlee/storages/_storage_instance_manager.py:112-141]()
- [docs/guides/storages.mdx:78-91]()

---

# Page: Storage Abstractions

# Storage Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/code_examples/export_entire_dataset_to_file_csv.py](docs/examples/code_examples/export_entire_dataset_to_file_csv.py)
- [docs/examples/code_examples/export_entire_dataset_to_file_json.py](docs/examples/code_examples/export_entire_dataset_to_file_json.py)
- [docs/examples/export_entire_dataset_to_file.mdx](docs/examples/export_entire_dataset_to_file.mdx)
- [docs/guides/code_examples/storages/opening.py](docs/guides/code_examples/storages/opening.py)
- [docs/guides/request_loaders.mdx](docs/guides/request_loaders.mdx)
- [docs/guides/storages.mdx](docs/guides/storages.mdx)
- [src/crawlee/_utils/file.py](src/crawlee/_utils/file.py)
- [src/crawlee/storages/_dataset.py](src/crawlee/storages/_dataset.py)
- [src/crawlee/storages/_key_value_store.py](src/crawlee/storages/_key_value_store.py)
- [src/crawlee/storages/_request_queue.py](src/crawlee/storages/_request_queue.py)
- [src/crawlee/storages/_storage_instance_manager.py](src/crawlee/storages/_storage_instance_manager.py)
- [tests/unit/_utils/test_file.py](tests/unit/_utils/test_file.py)
- [tests/unit/storage_clients/_memory/test_memory_kvs_client.py](tests/unit/storage_clients/_memory/test_memory_kvs_client.py)
- [tests/unit/storages/test_dataset.py](tests/unit/storages/test_dataset.py)
- [tests/unit/storages/test_key_value_store.py](tests/unit/storages/test_key_value_store.py)
- [tests/unit/storages/test_request_queue.py](tests/unit/storages/test_request_queue.py)
- [tests/unit/storages/test_storage_instance_manager.py](tests/unit/storages/test_storage_instance_manager.py)

</details>



## Purpose and Scope

This page documents Crawlee's three high-level storage abstractions: `RequestQueue`, `Dataset`, and `KeyValueStore`. These classes provide domain-specific APIs for managing crawl data while abstracting away the underlying storage implementation. For information about storage client implementations (memory, file system, SQL, Redis), see [Storage Clients and Backends](#4.2).

All three storage types share common patterns for opening, identifying, and managing storage instances through the `StorageInstanceManager`. The manager handles caching, naming, and lifecycle operations consistently across all storage types.

**Sources:** [src/crawlee/storages/_request_queue.py:1-396](), [src/crawlee/storages/_dataset.py:1-386](), [src/crawlee/storages/_key_value_store.py:1-373]()

---

## Storage Types Overview

Crawlee provides three specialized storage abstractions, each designed for a specific data management pattern:

| Storage Type | Purpose | Data Model | Common Use Cases |
|--------------|---------|------------|------------------|
| `RequestQueue` | Manages HTTP requests to be crawled | Queue with state tracking (pending/handled) | URL frontier management, deduplication, request prioritization |
| `Dataset` | Stores structured tabular data | Append-only collection | Scraped results, product listings, search results |
| `KeyValueStore` | Stores arbitrary key-value pairs | Key-value dictionary | Input parameters, HTML snapshots, binary files, crawler state |

All three storage types implement the `Storage` base class and follow a consistent interface pattern for lifecycle operations.

**Sources:** [src/crawlee/storages/_request_queue.py:32-73](), [src/crawlee/storages/_dataset.py:32-67](), [src/crawlee/storages/_key_value_store.py:39-68]()

---

## Opening and Identifying Storages

### Storage Identifiers

Each storage instance can be opened using one of three mutually exclusive identifier types:

```python
# By ID (unique identifier assigned by storage backend)
storage = await RequestQueue.open(id='abc123')

# By name (persistent, global scope across runs)
storage = await RequestQueue.open(name='my-queue')

# By alias (unnamed, run scope only)
storage = await RequestQueue.open(alias='temp-queue')

# Default (equivalent to alias='__default__')
storage = await RequestQueue.open()
```

The `open()` method validates that only one identifier type is specified. Providing multiple identifiers raises a `ValueError`:

```
Only one of "id", "name", "alias" can be specified, but following arguments were specified: "id", "name".
```

**Sources:** [tests/unit/storages/test_request_queue.py:75-89](), [src/crawlee/storages/_storage_instance_manager.py:83-119]()

### Named vs Unnamed Storages

```mermaid
graph TB
    subgraph "Named Storage (Persistent)"
        Named["name='my-queue'<br/>━━━━━━━━<br/>• Has name property<br/>• Persists across runs<br/>• NOT purged on purge_on_start<br/>• Global scope"]
    end
    
    subgraph "Unnamed Storage (Transient)"
        Alias["alias='temp-queue'<br/>━━━━━━━━<br/>• name=None<br/>• Run-specific<br/>• Purged on purge_on_start<br/>• Local scope"]
        
        Default["Default (no params)<br/>━━━━━━━━<br/>• Equivalent to alias='__default__'<br/>• name=None<br/>• Purged on purge_on_start"]
    end
    
    Named -.-> Alias
    Default -.-> Alias
```

**Named storages** have a `name` property and persist across crawler runs. They are intended for long-lived data and are not purged when `purge_on_start=True`.

**Unnamed storages** have `name=None` and are created via the `alias` parameter or by calling `open()` with no parameters. They are run-specific and are purged on startup when `purge_on_start=True`.

The distinction is enforced to prevent conflicts: attempting to create a named storage when an alias with the same name exists (or vice versa) raises a `ValueError`.

**Sources:** [src/crawlee/storages/_storage_instance_manager.py:112-167](), [tests/unit/storages/test_storage_instance_manager.py:52-58]()

### Caching and Instance Management

**Storage Instance Manager Caching**

```mermaid
graph TB
    User["User Code"] --> Open["StorageInstanceManager.open_storage_instance()"]
    
    Open --> CheckCache["Check cache"]
    
    CheckCache -->|Cache hit| ReturnCached["Return cached instance"]
    CheckCache -->|Cache miss| CreateClient["Create storage client"]
    
    CreateClient --> GetMetadata["Get metadata from client"]
    GetMetadata --> CreateInstance["Create storage instance"]
    CreateInstance --> CacheInstance["Cache by ID + name/alias"]
    CacheInstance --> ReturnNew["Return new instance"]
    
    subgraph "Cache Structure"
        ByID["by_id[StorageType][id][cache_key]"]
        ByName["by_name[StorageType][name][cache_key]"]
        ByAlias["by_alias[StorageType][alias][cache_key]"]
    end
    
    CacheInstance -.-> ByID
    CacheInstance -.-> ByName
    CacheInstance -.-> ByAlias
```

The `StorageInstanceManager` implements a caching system to ensure that multiple `open()` calls with the same parameters return the same instance. Caching is keyed by:

1. **Storage type** (`RequestQueue`, `Dataset`, `KeyValueStore`)
2. **Storage identifier** (`id`, `name`, or `alias`)
3. **Storage client cache key** (backend-specific, e.g., file system path)

This ensures that `await RequestQueue.open(name='my-queue')` always returns the same instance within a single crawler run, preventing data inconsistencies.

**Sources:** [src/crawlee/storages/_storage_instance_manager.py:21-64](), [src/crawlee/storages/_storage_instance_manager.py:83-168](), [tests/unit/storages/test_request_queue.py:56-73]()

---

## RequestQueue

### Purpose

`RequestQueue` manages the URL frontier for web crawling. It tracks request state (pending vs handled), prevents duplicate crawling through URL normalization and unique key generation, and supports both breadth-first (default) and depth-first (via `forefront=True`) crawling strategies.

### Core Operations

| Method | Purpose | Returns |
|--------|---------|---------|
| `add_request()` | Add single request to queue | `ProcessedRequest` (with `was_already_present` flag) |
| `add_requests()` | Add batch of requests (with background processing) | None |
| `fetch_next_request()` | Retrieve next pending request | `Request \| None` |
| `mark_request_as_handled()` | Mark successful processing | `ProcessedRequest \| None` |
| `reclaim_request()` | Return failed request to queue | `ProcessedRequest \| None` |
| `is_empty()` | Check if queue has pending requests | `bool` |
| `is_finished()` | Check if queue is empty AND no background tasks | `bool` |

**Sources:** [src/crawlee/storages/_request_queue.py:33-396]()

### Request Lifecycle in Queue

```mermaid
stateDiagram-v2
    [*] --> Pending: "add_request()"
    Pending --> InProgress: "fetch_next_request()"
    InProgress --> Handled: "mark_request_as_handled()"
    InProgress --> Pending: "reclaim_request()"
    Handled --> [*]
```

When a request is added, the queue checks its `unique_key` (computed from normalized URL) to detect duplicates. If already present, `was_already_present=True` is returned. Requests can be added to the front of the queue with `forefront=True` for priority crawling.

**Sources:** [src/crawlee/storages/_request_queue.py:178-230](), [tests/unit/storages/test_request_queue.py:123-175]()

### Batch Operations and Background Processing

The `add_requests()` method processes requests in batches with configurable behavior:

```python
await rq.add_requests(
    urls=['http://example.com/1', 'http://example.com/2', ...],
    batch_size=1000,  # Requests per batch
    wait_time_between_batches=timedelta(seconds=1),
    wait_for_all_requests_to_be_added=False,  # Return immediately
)
```

The first batch is processed synchronously, then remaining batches are processed in background tasks. The queue tracks these tasks internally (`_add_requests_tasks`) and the `is_finished()` method checks both queue emptiness and background task completion.

**Sources:** [src/crawlee/storages/_request_queue.py:183-220](), [tests/unit/storages/test_request_queue.py:181-200]()

### Forefront Operations

The `forefront` parameter controls request priority:

```python
# Normal requests go to back of queue
await rq.add_request('http://example.com/normal')

# Priority requests go to front of queue
await rq.add_request('http://example.com/priority', forefront=True)

# Next fetch returns priority request first
request = await rq.fetch_next_request()
assert request.url == 'http://example.com/priority'
```

When multiple forefront requests are added, the most recently added appears first (LIFO for forefront, FIFO for normal).

**Sources:** [tests/unit/storages/test_request_queue.py:202-214]()

---

## Dataset

### Purpose

`Dataset` stores structured tabular data in an append-only format. It is designed for storing scraping results where records share a common schema. Data cannot be modified or deleted after insertion, ensuring immutability of collected results.

### Core Operations

| Method | Purpose | Returns |
|--------|---------|---------|
| `push_data()` | Append records to dataset | None |
| `get_data()` | Retrieve paginated data with filters | `DatasetItemsListPage` |
| `iterate_items()` | Async iterator over items | `AsyncIterator[dict]` |
| `list_items()` | Get all items as list | `list[dict]` |
| `export_to()` | Export to JSON/CSV in KeyValueStore | None |

**Sources:** [src/crawlee/storages/_dataset.py:32-386]()

### Data Retrieval Patterns

```mermaid
graph LR
    Dataset["Dataset"] --> PushData["push_data()"]
    Dataset --> GetData["get_data()"]
    Dataset --> Iterate["iterate_items()"]
    Dataset --> List["list_items()"]
    
    PushData --> Storage["DatasetClient"]
    GetData --> Storage
    Iterate --> Storage
    List -.-> Iterate
```

All retrieval methods support filtering parameters:

- `offset`, `limit` - Pagination
- `desc` - Reverse order
- `fields`, `omit` - Field selection
- `skip_empty`, `skip_hidden` - Record filtering
- `clean` - Shortcut for `skip_empty=True, skip_hidden=True`
- `unwind` - Array unwinding
- `flatten` - Field flattening

**Sources:** [src/crawlee/storages/_dataset.py:137-250]()

### Export Functionality

Datasets can be exported to JSON or CSV format and stored in a `KeyValueStore`:

```python
# Export to JSON
await dataset.export_to(
    key='results.json',
    content_type='json',
    to_kvs_name='exports',
)

# Export to CSV with custom options
await dataset.export_to(
    key='results.csv', 
    content_type='csv',
    to_kvs_name='exports',
)
```

The export process iterates through all dataset items and writes them to a stream, then stores the result in the target key-value store. This allows efficient export of large datasets without loading everything into memory.

**Sources:** [src/crawlee/storages/_dataset.py:250-386](), [src/_utils/file.py:188-210]()

---

## KeyValueStore

### Purpose

`KeyValueStore` provides a flexible storage mechanism for arbitrary key-value pairs. Each record is associated with a MIME content type, allowing storage of JSON, text, binary data, or any other format. It is commonly used for storing inputs, outputs, HTML snapshots, and crawler state.

### Core Operations

| Method | Purpose | Returns |
|--------|---------|---------|
| `set_value()` | Store value under key | None |
| `get_value()` | Retrieve value by key | `Any \| None` |
| `delete_value()` | Remove key-value pair | None |
| `record_exists()` | Check if key exists | `bool` |
| `iterate_keys()` | Iterate over keys | `AsyncIterator[KeyValueStoreRecordMetadata]` |
| `list_keys()` | List all keys | `list[KeyValueStoreRecordMetadata]` |

**Sources:** [src/crawlee/storages/_key_value_store.py:39-373]()

### Content Type Handling

Each record can specify a MIME content type:

```python
# JSON data (default)
await kvs.set_value('data.json', {'key': 'value'})

# Plain text
await kvs.set_value('text.txt', 'plain text', content_type='text/plain')

# Binary data
await kvs.set_value('image.png', binary_data, content_type='image/png')
```

The content type determines how the data is serialized and stored. When retrieving values, the storage backend automatically deserializes based on the stored content type.

**Sources:** [src/crawlee/storages/_key_value_store.py:173-186](), [tests/unit/storages/test_key_value_store.py:152-161]()

### Auto-saved Values

The `get_auto_saved_value()` method provides a special mechanism for dictionary values that automatically persist changes:

```python
# Get auto-saved dictionary
state = await kvs.get_auto_saved_value('crawler_state', default_value={})

# Modifications are automatically saved
state['last_url'] = 'http://example.com'
state['count'] = 42
```

This feature uses the `RecoverableState` mechanism to detect dictionary modifications and persist them to storage automatically, making it ideal for maintaining crawler state across interruptions.

**Sources:** [src/crawlee/storages/_key_value_store.py:262-310](), [src/crawlee/_utils/recoverable_state.py:1-100]()

### Key Iteration and Listing

```mermaid
graph LR
    User["User Code"] --> Iterate["iterate_keys()"]
    User --> List["list_keys()"]
    
    Iterate --> AsyncIter["AsyncIterator[KeyValueStoreRecordMetadata]"]
    List --> ListResult["list[KeyValueStoreRecordMetadata]"]
    
    AsyncIter -.-> Metadata["KeyValueStoreRecordMetadata"]
    ListResult -.-> Metadata
```

Both methods support pagination via `exclusive_start_key` for resuming iteration. The `list_keys()` method is a convenience wrapper that collects iteration results into a list.

**Sources:** [src/crawlee/storages/_key_value_store.py:196-238](), [tests/unit/storages/test_key_value_store.py:180-213]()

---

## Storage Lifecycle Management

### Drop vs Purge Operations

All storage types support two cleanup operations with different semantics:

| Operation | Effect | Use Case |
|-----------|--------|----------|
| `drop()` | Deletes storage and removes from cache | Complete cleanup, free resources |
| `purge()` | Clears data but keeps storage structure | Reset data, keep storage identity |

```python
# Drop completely removes the storage
await dataset.drop()
# Opening again creates a new storage with new ID
new_dataset = await Dataset.open(name='same-name')
assert new_dataset.id != dataset.id

# Purge clears data but preserves identity
await dataset.purge()
assert dataset.id == original_id  # Same ID preserved
metadata = await dataset.get_metadata()
assert metadata.item_count == 0  # Data cleared
```

**Sources:** [tests/unit/storages/test_request_queue.py:33-53](), [tests/unit/storages/test_key_value_store.py:31-33](), [src/crawlee/storages/_dataset.py:128-136]()

### Purge on Start Behavior

The `purge_on_start` configuration option controls whether storages are automatically purged when opened:

```python
configuration = Configuration(purge_on_start=True)

# Named storage - NOT purged (persists across runs)
named = await Dataset.open(name='my-dataset', configuration=configuration)

# Unnamed storage - IS purged (fresh start each run)
unnamed = await Dataset.open(alias='temp', configuration=configuration)
```

**Purge Logic:**

```mermaid
graph TB
    Open["Storage.open()"] --> CheckConfig{"purge_on_start enabled?"}
    CheckConfig -->|No| Skip["Skip purge"]
    CheckConfig -->|Yes| CheckName{"storage.name is None?"}
    
    CheckName -->|Yes unnamed| Purge["client.purge()"]
    CheckName -->|No named| SkipNamed["Skip purge (named storage preserved)"]
    
    Purge --> Return["Return storage instance"]
    Skip --> Return
    SkipNamed --> Return
```

This behavior ensures that temporary/unnamed storages start fresh on each run, while named storages preserve their data across runs.

**Sources:** [tests/unit/storages/test_storage_instance_manager.py:27-33](), [src/crawlee/storages/_request_queue.py:153-176]()

---

## Storage Opening Flow

**Complete Flow with StorageInstanceManager**

```mermaid
sequenceDiagram
    participant User
    participant Storage as "Dataset.open()"
    participant Manager as "StorageInstanceManager.open_storage_instance()"
    participant Client as "FileSystemStorageClient"
    
    User->>Storage: open(name='my-dataset')
    Storage->>Manager: open_storage_instance()
    
    Manager->>Manager: Check cache by name
    
    alt Cache Hit
        Manager-->>Storage: Return cached instance
        Storage-->>User: Same instance
    else Cache Miss
        Manager->>Client: create_dataset_client()
        Client-->>Manager: DatasetClient
        Manager->>Manager: Cache instance by ID + name
        Manager-->>Storage: New instance
        Storage-->>User: New instance
    end
```

The flow ensures that:
1. Cached instances are returned when available
2. New instances are properly initialized via storage client
3. Purge-on-start logic is applied before returning
4. All instances are cached for future lookups

**Sources:** [src/crawlee/storages/_storage_instance_manager.py:83-168](), [src/crawlee/storages/_dataset.py:101-125]()

Sources: [src/crawlee/storages/_request_queue.py:1-396](), [src/crawlee/storages/_dataset.py:1-386](), [src/crawlee/storages/_key_value_store.py:1-373](), [src/crawlee/storages/_storage_instance_manager.py:1-257]()

---

# Page: Storage Clients and Backends

# Storage Clients and Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/code_examples/storage_clients/registering_storage_clients_example.py](docs/guides/code_examples/storage_clients/registering_storage_clients_example.py)
- [docs/upgrading/upgrading_to_v1.md](docs/upgrading/upgrading_to_v1.md)
- [src/crawlee/storage_clients/_base/_dataset_client.py](src/crawlee/storage_clients/_base/_dataset_client.py)
- [src/crawlee/storage_clients/_base/_key_value_store_client.py](src/crawlee/storage_clients/_base/_key_value_store_client.py)
- [src/crawlee/storage_clients/_base/_request_queue_client.py](src/crawlee/storage_clients/_base/_request_queue_client.py)
- [src/crawlee/storage_clients/_base/_storage_client.py](src/crawlee/storage_clients/_base/_storage_client.py)
- [src/crawlee/storage_clients/_file_system/_dataset_client.py](src/crawlee/storage_clients/_file_system/_dataset_client.py)
- [src/crawlee/storage_clients/_file_system/_key_value_store_client.py](src/crawlee/storage_clients/_file_system/_key_value_store_client.py)
- [src/crawlee/storage_clients/_file_system/_request_queue_client.py](src/crawlee/storage_clients/_file_system/_request_queue_client.py)
- [src/crawlee/storage_clients/_file_system/_storage_client.py](src/crawlee/storage_clients/_file_system/_storage_client.py)
- [src/crawlee/storage_clients/_memory/_dataset_client.py](src/crawlee/storage_clients/_memory/_dataset_client.py)
- [src/crawlee/storage_clients/_memory/_key_value_store_client.py](src/crawlee/storage_clients/_memory/_key_value_store_client.py)
- [src/crawlee/storage_clients/_memory/_request_queue_client.py](src/crawlee/storage_clients/_memory/_request_queue_client.py)
- [src/crawlee/storage_clients/_redis/_key_value_store_client.py](src/crawlee/storage_clients/_redis/_key_value_store_client.py)
- [src/crawlee/storage_clients/_redis/_storage_client.py](src/crawlee/storage_clients/_redis/_storage_client.py)
- [src/crawlee/storage_clients/_redis/_utils.py](src/crawlee/storage_clients/_redis/_utils.py)
- [src/crawlee/storage_clients/_utils.py](src/crawlee/storage_clients/_utils.py)
- [src/crawlee/storage_clients/models.py](src/crawlee/storage_clients/models.py)
- [tests/unit/storage_clients/_memory/test_memory_dataset_client.py](tests/unit/storage_clients/_memory/test_memory_dataset_client.py)
- [tests/unit/storage_clients/_memory/test_memory_rq_client.py](tests/unit/storage_clients/_memory/test_memory_rq_client.py)
- [tests/unit/storage_clients/_redis/test_redis_kvs_client.py](tests/unit/storage_clients/_redis/test_redis_kvs_client.py)
- [tests/unit/storage_clients/_sql/test_sql_kvs_client.py](tests/unit/storage_clients/_sql/test_sql_kvs_client.py)

</details>



This page provides a high-level overview of the `StorageClient` interface, its factory patterns, named versus unnamed storage scopes, `purge_on_start` behavior, and the available backend implementations in Crawlee Python. 

For detailed implementation specifics, refer to the child pages:
- For the SQLAlchemy-based backend, see [SQL Storage Client](#4.2.1)
- For the Redis-backed implementation, see [Redis Storage Client](#4.2.2)
- For local disk and volatile memory backends, see [File System and Memory Clients](#4.2.3)

---

## Purpose and Scope

Storage clients provide the persistence and retrieval foundation for Crawlee's core data structures (`RequestQueue`, `Dataset`, and `KeyValueStore`). The `StorageClient` base class defines factory methods that instantiate type-specific clients for datasets, key-value stores, and request queues. This decoupling allows crawlers to switch seamlessly between in-memory testing, local file persistence, and robust SQL or Redis databases without modifying scraper logic.

This parent page introduces the high-level architecture, naming scopes, and backend tradeoffs. Deep technical details, database models, and test architectures are delegated to the child pages.

Sources: [src/crawlee/storage_clients/_base/_storage_client.py:1-95](), [docs/upgrading/upgrading_to_v1.md:114-153]()

---

## Storage Client Interface and Factory Pattern

The core storage client system centers around the `StorageClient` abstract base class [src/crawlee/storage_clients/_base/_storage_client.py:1-95](), which delegates creation tasks to concrete storage backends (`MemoryStorageClient`, `FileSystemStorageClient`, `SqlStorageClient`, and `RedisStorageClient`).

```mermaid
graph TB
    subgraph "Natural Language Space to Code Entity Space"
        StorageClient["StorageClient<br/>(_base/_storage_client.py)"]
        MemoryClient["MemoryStorageClient<br/>(_memory/_storage_client.py)"]
        FileClient["FileSystemStorageClient<br/>(_file_system/_storage_client.py)"]
        SqlClient["SqlStorageClient<br/>(_sql/_storage_client.py)"]
        RedisClient["RedisStorageClient<br/>(_redis/_storage_client.py)"]
    end

    StorageClient -->|"inherits"| MemoryClient
    StorageClient -->|"inherits"| FileClient
    StorageClient -->|"inherits"| SqlClient
    StorageClient -->|"inherits"| RedisClient

    subgraph "Factory Methods"
        CreateDS["create_dataset_client()"]
        CreateKVS["create_kvs_client()"]
        CreateRQ["create_rq_client()"]
    end

    StorageClient --> CreateDS
    StorageClient --> CreateKVS
    StorageClient --> CreateRQ
```
*Diagram: Relationship between the abstract `StorageClient` base class and its concrete backend implementations.*

Sources: [src/crawlee/storage_clients/_base/_storage_client.py:19-95]()

---

## Named vs Unnamed Storage and `purge_on_start`

Storages in Crawlee can be **named** (global scope) or **unnamed** (run scope):
- **Named Storages:** Bound to a explicit name (e.g., `Dataset.open(name='my-dataset')`). They persist across crawler runs and serve as global stores.
- **Unnamed Storages:** Created without a name or explicitly via aliases. They represent isolated, run-scoped data containers.

The `purge_on_start` configuration setting interacts directly with unnamed storages via `StorageClient._purge_if_needed()` during initialization. When `Configuration.purge_on_start` is enabled, unnamed storages are automatically purged when opened, ensuring a clean working state for temporary runs while keeping named production data intact.

Sources: [src/crawlee/storage_clients/_base/_storage_client.py:78-95](), [docs/upgrading/upgrading_to_v1.md:180-183]()

---

## Overview of Storage Backends

Crawlee ships with four distinct backend implementations tailored to different deployment environments and durability needs.

```mermaid
graph LR
    subgraph "Storage Backends"
        Mem["MemoryStorageClient<br/>(Volatile / Testing)"]
        File["FileSystemStorageClient<br/>(Local Disk JSON)"]
        Sql["SqlStorageClient<br/>(SQLAlchemy / Postgres / SQLite)"]
        Redis["RedisStorageClient<br/>(Distributed Redis 8.0+)"]
    end
```
*Diagram: High-level overview of storage backend categories.*

### 1. SQL Storage Client
Provides robust, ACID-compliant persistence using SQLAlchemy 2.0+. Supports embedded SQLite for local development and PostgreSQL or MySQL for production clusters.
- For details, see [SQL Storage Client](#4.2.1).

Sources: [src/crawlee/storage_clients/_sql/_db_models.py:1-40](), [tests/unit/storage_clients/_sql/test_sql_kvs_client.py:27-48]()

### 2. Redis Storage Client
Leverages Redis 8.0+ data structures (hashes, sorted sets, lists) for high-performance, distributed state management and concurrent crawler scaling.
- For details, see [Redis Storage Client](#4.2.2).

Sources: [src/crawlee/storage_clients/_redis/_key_value_store_client.py:27-47](), [src/crawlee/storage_clients/_redis/_storage_client.py:1-50]()

### 3. File System and Memory Clients
- **`FileSystemStorageClient`**: Persists records as individual JSON files on disk under `CRAWLEE_STORAGE_DIR`, incorporating in-memory caching for performance [src/crawlee/storage_clients/_file_system/_request_queue_client.py:61-79]().
- **`MemoryStorageClient`**: Keeps all records strictly in-memory using dictionaries and lists for maximum speed during testing [src/crawlee/storage_clients/_memory/_request_queue_client.py:22-31]().
- For details, see [File System and Memory Clients](#4.2.3).

Sources: [src/crawlee/storage_clients/_memory/_request_queue_client.py:22-31](), [src/crawlee/storage_clients/_file_system/_request_queue_client.py:61-79](), [docs/upgrading/upgrading_to_v1.md:120-153]()

---

# Page: SQL Storage Client

# SQL Storage Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/storage_clients.mdx](docs/guides/storage_clients.mdx)
- [src/crawlee/storage_clients/_sql/_client_mixin.py](src/crawlee/storage_clients/_sql/_client_mixin.py)
- [src/crawlee/storage_clients/_sql/_dataset_client.py](src/crawlee/storage_clients/_sql/_dataset_client.py)
- [src/crawlee/storage_clients/_sql/_db_models.py](src/crawlee/storage_clients/_sql/_db_models.py)
- [src/crawlee/storage_clients/_sql/_key_value_store_client.py](src/crawlee/storage_clients/_sql/_key_value_store_client.py)
- [src/crawlee/storage_clients/_sql/_request_queue_client.py](src/crawlee/storage_clients/_sql/_request_queue_client.py)
- [src/crawlee/storage_clients/_sql/_storage_client.py](src/crawlee/storage_clients/_sql/_storage_client.py)
- [tests/unit/crawlers/_stagehand/test_stagehand_crawler.py](tests/unit/crawlers/_stagehand/test_stagehand_crawler.py)
- [tests/unit/otel/test_crawler_instrumentor.py](tests/unit/otel/test_crawler_instrumentor.py)
- [tests/unit/storage_clients/_redis/test_redis_storage_client.py](tests/unit/storage_clients/_redis/test_redis_storage_client.py)
- [tests/unit/storage_clients/_sql/test_sql_dataset_client.py](tests/unit/storage_clients/_sql/test_sql_dataset_client.py)
- [tests/unit/storage_clients/_sql/test_sql_rq_client.py](tests/unit/storage_clients/_sql/test_sql_rq_client.py)
- [tests/unit/storage_clients/_sql/test_sql_storage_client.py](tests/unit/storage_clients/_sql/test_sql_storage_client.py)

</details>



## Purpose and Scope

This page details the SQLAlchemy-based storage client (`SqlStorageClient`) in Crawlee Python [src/crawlee/storage_clients/_sql/_storage_client.py:35-50](). It provides persistent, transactional, and concurrent-safe storage for datasets [src/crawlee/storage_clients/_sql/_dataset_client.py:43-56](), request queues [src/crawlee/storage_clients/_sql/_request_queue_client.py:54-75](), and key-value stores [src/crawlee/storage_clients/_sql/_key_value_store_client.py:37-58]() using relational databases. Supported backends include SQLite, PostgreSQL, MySQL, and MariaDB [docs/guides/storage_clients.mdx:31-31].

---

## 1. Storage Client Architecture and Initialization

The `SqlStorageClient` class acts as the central entry point for managing database engines and sessions for all SQL-backed storage instances [src/crawlee/storage_clients/_sql/_storage_client.py:35-50](). It accepts either a raw connection string or an existing `AsyncEngine`, defaulting to a local SQLite database (`crawlee.db`) if neither is provided [src/crawlee/storage_clients/_sql/_storage_client.py:41-44]().

```mermaid
classDiagram
    direction TB
    class StorageClient {
        <<abstract>>
    }
    class SqlStorageClient {
        -_connection_string: str
        -_engine: AsyncEngine
        +initialize(configuration: Configuration)
        +create_session() AsyncSession
        +close()
    }
    class SqlClientMixin {
        <<mixin>>
        +_safely_open()
        +_open()
    }
    class SqlDatasetClient {
        +open()
        +push_data()
        +get_data()
    }
    class SqlRequestQueueClient {
        +open()
        +add_batch_of_requests()
        +get_metadata()
    }
    class SqlKeyValueStoreClient {
        +open()
        +set_value()
        +get_value()
    }

    StorageClient <|-- SqlStorageClient : "inherits"
    SqlStorageClient --> SqlDatasetClient : "creates"
    SqlStorageClient --> SqlRequestQueueClient : "creates"
    SqlStorageClient --> SqlKeyValueStoreClient : "creates"
    SqlDatasetClient --|> SqlClientMixin : "mixes in"
    SqlRequestQueueClient --|> SqlClientMixin : "mixes in"
    SqlKeyValueStoreClient --|> SqlClientMixin : "mixes in"
```

*Diagram 1: Code Entity Space for SQL Storage Client Architecture*

Sources: `src/crawlee/storage_clients/_sql/_storage_client.py`, `src/crawlee/storage_clients/_sql/_client_mixin.py`, `src/crawlee/storage_clients/_sql/_dataset_client.py`, `src/crawlee/storage_clients/_sql/_request_queue_client.py`, `src/crawlee/storage_clients/_sql/_key_value_store_client.py`

### Dialect Support and Initialization Flow

When `SqlStorageClient.initialize()` is called, it verifies that the database dialect is one of the supported options (`sqlite`, `postgresql`, `mysql`, `mariadb`) [src/crawlee/storage_clients/_sql/_storage_client.py:55-55, 112-128](). It automatically creates all table schemas via `Base.metadata.create_all` and tracks schema versions using the `VersionDb` model [src/crawlee/storage_clients/_sql/_storage_client.py:134-150](). SQLite connections are automatically configured with Write-Ahead Logging (WAL) mode for enhanced concurrency [src/crawlee/storage_clients/_sql/_storage_client.py:45-46]().

Sources: `src/crawlee/storage_clients/_sql/_storage_client.py:35-173()`

---

## 2. Database Models and Schema Design

The SQL storage client maps storage entities to relational tables using SQLAlchemy 2.0 Declarative Base models [src/crawlee/storage_clients/_sql/_db_models.py:48-50]().

### Custom Types and Base Metadata

- **`AwareDateTime`**: A type decorator ensuring all datetime values returned from databases are timezone-aware (UTC) [src/crawlee/storage_clients/_sql/_db_models.py:17-32]().
- **`JsonField`**: Automatically resolves to `JSONB` on PostgreSQL and standard `JSON` on SQLite, MySQL, and MariaDB [src/crawlee/storage_clients/_sql/_db_models.py:35-46]().
- **`StorageMetadataDb`**: A mixin defining common metadata columns: `internal_name`, `name`, `accessed_at`, `created_at`, `modified_at`, and `buffer_locked_until` [src/crawlee/storage_clients/_sql/_db_models.py:52-72]().

### Entity Tables

| Table Name | Associated Model | Key Columns / Features |
| :--- | :--- | :--- |
| `datasets` | `DatasetMetadataDb` | `dataset_id` (PK), `item_count`, relationship to `dataset_records` with `CASCADE` [src/crawlee/storage_clients/_sql/_db_models.py:74-91]() |
| `dataset_records` | `DatasetItemDb` | `item_id` (PK, auto-increment), `dataset_id` (FK), `data` (JSON/JSONB) [src/crawlee/storage_clients/_sql/_db_models.py:177-195]() |
| `request_queues` | `RequestQueueMetadataDb` | `request_queue_id` (PK), request counts, `had_multiple_clients` flag [src/crawlee/storage_clients/_sql/_db_models.py:94-125]() |
| `request_queue_records` | `RequestDb` | `id` (PK), `request_queue_id` (FK), `unique_key`, `sequence_number`, `json` payload [src/crawlee/storage_clients/_sql/_db_models.py:197-230]() |
| `key_value_stores` | `KeyValueStoreMetadataDb` | `key_value_store_id` (PK), relationship to `key_value_store_records` [src/crawlee/storage_clients/_sql/_db_models.py:127-142]() |
| `key_value_store_records` | `KeyValueStoreRecordDb` | Composite PK (`key_value_store_id`, `key`), `value` (`LargeBinary`), `content_type`, `size` [src/crawlee/storage_clients/_sql/_db_models.py:144-175]() |

Sources: `src/crawlee/storage_clients/_sql/_db_models.py:1-352()`

---

## 3. Client Mixin and Transaction Management

`SqlClientMixin` provides shared lifecycle operations across all three storage clients (`SqlDatasetClient`, `SqlRequestQueueClient`, `SqlKeyValueStoreClient`) [src/crawlee/storage_clients/_sql/_client_mixin.py:52-56]().

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Mixin as "SqlClientMixin._safely_open"
    participant DB as "AsyncSession"
    participant Table as "DatasetMetadataDb"

    User->>Mixin: open(id, name, alias)
    Mixin->>DB: create_session()
    activate DB
    Mixin->>Table: Query by ID or internal_name
    Table-->>Mixin: Return orm_metadata (or None)
    alt Storage exists
        Mixin->>Mixin: Initialize client instance & process buffers
    else Storage not found
        Mixin->>Table: Insert new metadata record
        Mixin->>Mixin: Initialize new client instance
    end
    DB->>DB: commit() / rollback()
    deactivate DB
    Mixin-->>User: Return Storage Client Instance
```

*Diagram 2: Safe Storage Opening and Transaction Flow*

Sources: `src/crawlee/storage_clients/_sql/_client_mixin.py:83-179()`

### Key Methods in `SqlClientMixin`
- **`_safely_open`**: Validates input parameters (ensuring only one of `id`, `name`, or `alias` is specified) and wraps metadata lookup/creation in an isolated database transaction [src/crawlee/storage_clients/_sql/_client_mixin.py:138-179]().
- **Metadata Buffer Management**: Buffers frequent metadata updates (like `item_count` increments or access timestamps) in dedicated buffer tables (`dataset_metadata_buffer`, etc.) to mitigate write contention [src/crawlee/storage_clients/_sql/_client_mixin.py:64-76]().

Sources: `src/crawlee/storage_clients/_sql/_client_mixin.py:1-529()`

---

## 4. Dataset Client (`SqlDatasetClient`)

`SqlDatasetClient` implements dataset storage using the `datasets` and `dataset_records` tables [src/crawlee/storage_clients/_sql/_dataset_client.py:42-56]().

- **`push_data`**: Accepts a single mapping or a sequence of mappings, serializes them into JSON/JSONB payloads, and performs a bulk insert into `dataset_records` while updating the item count buffer [src/crawlee/storage_clients/_sql/_dataset_client.py:150-160]().
- **`get_data`**: Retrieves paginated items with support for filtering, sorting (`desc`), field projection (`fields`, `omit`), and transformation options [src/crawlee/storage_clients/_sql/_dataset_client.py:163-193]().
- **`purge`**: Deletes all records from `dataset_records` and resets `item_count` to `0` [src/crawlee/storage_clients/_sql/_dataset_client.py:134-146]().

Sources: `src/crawlee/storage_clients/_sql/_dataset_client.py:42-346()`

---

## 5. Request Queue Client (`SqlRequestQueueClient`)

`SqlRequestQueueClient` manages request lifecycles, deduplication, and prioritization [src/crawlee/storage_clients/_sql/_request_queue_client.py:54-75]().

- **Sequence Ordering**: Uses negative sequence numbers for forefront (high-priority) requests and positive sequence numbers for regular requests, maintaining strict queue ordering in a single query space [src/crawlee/storage_clients/_sql/_request_queue_client.py:58-63]().
- **Batch Operations**: Supports efficient batch insertion and fetching through `_MAX_BATCH_FETCH_SIZE` limits [src/crawlee/storage_clients/_sql/_request_queue_client.py:80-85]().
- **Concurrency Tracking**: Automatically tracks multi-client access via `had_multiple_clients` stored in queue metadata [src/crawlee/storage_clients/_sql/_request_queue_client.py:121-123]().

Sources: `src/crawlee/storage_clients/_sql/_request_queue_client.py:54-856()`

---

## 6. Key-Value Store Client (`SqlKeyValueStoreClient`)

`SqlKeyValueStoreClient` stores arbitrary key-value pairs in `key_value_store_records` [src/crawlee/storage_clients/_sql/_key_value_store_client.py:37-58]().

- **Serialization Logic**:
  - `None` values receive a special content type (`application/x-none`) and empty binary payloads [src/crawlee/storage_clients/_sql/_key_value_store_client.py:160-163]().
  - JSON objects are serialized to UTF-8 encoded JSON strings [src/crawlee/storage_clients/_sql/_key_value_store_client.py:167-169]().
  - Strings and binary data are encoded or stored directly into the `LargeBinary` column [src/crawlee/storage_clients/_sql/_key_value_store_client.py:170-172]().
- **Content Type Inference**: Automatically infers MIME types using `infer_mime_type` if no explicit `content_type` is provided [src/crawlee/storage_clients/_sql/_key_value_store_client.py:165]().

Sources: `src/crawlee/storage_clients/_sql/_key_value_store_client.py:37-172()`

---

# Page: Redis Storage Client

# Redis Storage Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/sessions/_cookies.py](src/crawlee/sessions/_cookies.py)
- [src/crawlee/storage_clients/_base/_key_value_store_client.py](src/crawlee/storage_clients/_base/_key_value_store_client.py)
- [src/crawlee/storage_clients/_memory/_key_value_store_client.py](src/crawlee/storage_clients/_memory/_key_value_store_client.py)
- [src/crawlee/storage_clients/_redis/_dataset_client.py](src/crawlee/storage_clients/_redis/_dataset_client.py)
- [src/crawlee/storage_clients/_redis/_key_value_store_client.py](src/crawlee/storage_clients/_redis/_key_value_store_client.py)
- [src/crawlee/storage_clients/_redis/_request_queue_client.py](src/crawlee/storage_clients/_redis/_request_queue_client.py)
- [src/crawlee/storage_clients/_redis/_storage_client.py](src/crawlee/storage_clients/_redis/_storage_client.py)
- [src/crawlee/storage_clients/_redis/_utils.py](src/crawlee/storage_clients/_redis/_utils.py)
- [src/crawlee/storage_clients/_utils.py](src/crawlee/storage_clients/_utils.py)
- [tests/unit/_utils/test_timedelta_ms.py](tests/unit/_utils/test_timedelta_ms.py)
- [tests/unit/sessions/test_cookies.py](tests/unit/sessions/test_cookies.py)
- [tests/unit/storage_clients/_redis/test_redis_dataset_client.py](tests/unit/storage_clients/_redis/test_redis_dataset_client.py)
- [tests/unit/storage_clients/_redis/test_redis_kvs_client.py](tests/unit/storage_clients/_redis/test_redis_kvs_client.py)
- [tests/unit/storage_clients/_redis/test_redis_rq_client.py](tests/unit/storage_clients/_redis/test_redis_rq_client.py)
- [tests/unit/storage_clients/_sql/test_sql_kvs_client.py](tests/unit/storage_clients/_sql/test_sql_kvs_client.py)
- [tests/unit/storages/conftest.py](tests/unit/storages/conftest.py)

</details>



This page details the implementation of the Redis storage client within the Crawlee Python framework. The Redis storage client provides distributed, high-performance persistence using Redis data structures for `RequestQueue`, `Dataset`, and `KeyValueStore` components.

---

## 1. Overview and Architecture

The Redis storage backend is anchored by `RedisStorageClient` [src/crawlee/storage_clients/_redis/_storage_client.py](), which acts as the factory and manager for domain-specific clients. It interfaces with an asynchronous Redis connection via `redis-py` (`redis.asyncio.Redis`) [src/crawlee/storage_clients/_redis/_request_queue_client.py](). 

The Redis storage subsystem breaks down into three core client classes, all sharing a common mixin for metadata handling and pipeline transactions:

```mermaid
classDiagram
    class StorageClient {
        <<abstract>>
    }
    class RedisStorageClient {
        +Redis redis
        +create_rq_client()
        +create_dataset_client()
        +create_kvs_client()
    }
    class RedisClientMixin {
        +_get_metadata()
        +_update_metadata()
        +_drop()
        +_purge()
    }
    class RedisRequestQueueClient {
        +add_batch_of_requests()
        +fetch_next_requests()
        +drop()
    }
    class RedisDatasetClient {
        +push_data()
        +get_data()
        +drop()
    }
    class RedisKeyValueStoreClient {
        +set_value()
        +get_value()
        +drop()
    }

    StorageClient <|-- RedisStorageClient : "implements"
    RedisClientMixin <|-- RedisRequestQueueClient : "mixes in"
    RedisClientMixin <|-- RedisDatasetClient : "mixes in"
    RedisClientMixin <|-- RedisKeyValueStoreClient : "mixes in"
    RedisStorageClient --> RedisRequestQueueClient : "creates"
    RedisStorageClient --> RedisDatasetClient : "creates"
    RedisStorageClient --> RedisKeyValueStoreClient : "creates"
```
*Sources: [src/crawlee/storage_clients/_redis/_storage_client.py](), [src/crawlee/storage_clients/_redis/_client_mixin.py](), [src/crawlee/storage_clients/_redis/_request_queue_client.py](), [src/crawlee/storage_clients/_redis/_dataset_client.py](), [src/crawlee/storage_clients/_redis/_key_value_store_client.py]()*

---

## 2. Key Schemas and Conventions

Redis storage entities use standardized naming conventions to map between storage names, IDs, and domain-specific data structures.

### Global Index Maps
- `request_queues:id_to_name` / `request_queues:name_to_id` [tests/unit/storage_clients/_redis/test_redis_rq_client.py:48-53]()
- `datasets:id_to_name` / `datasets:name_to_id`
- `key_value_stores:id_to_name` / `key_value_stores:name_to_id` [tests/unit/storage_clients/_redis/test_redis_kvs_client.py:37-42]()

### Domain Key Patterns
- **Request Queue**:
  - `request_queues:{name}:queue` (Redis list for FIFO order) [src/crawlee/storage_clients/_redis/_request_queue_client.py:56]()
  - `request_queues:{name}:data` (Redis hash storing serialized `Request` JSON objects keyed by `unique_key`) [src/crawlee/storage_clients/_redis/_request_queue_client.py:57]()
  - `request_queues:{name}:in_progress` (Hash tracking active processing leases) [src/crawlee/storage_clients/_redis/_request_queue_client.py:58]()
  - Deduplication structures: `added_bloom_filter`, `handled_bloom_filter`, `pending_set`, `handled_set` [src/crawlee/storage_clients/_redis/_request_queue_client.py:59-63]()
  - `request_queues:{name}:metadata` (Redis JSON object) [src/crawlee/storage_clients/_redis/_request_queue_client.py:64]()

- **Dataset**:
  - `datasets:{name}:items` (Redis JSON array containing all items) [src/crawlee/storage_clients/_redis/_dataset_client.py:43]()
  - `datasets:{name}:metadata` (Redis JSON object) [src/crawlee/storage_clients/_redis/_dataset_client.py:44]()

- **Key-Value Store**:
  - `key_value_stores:{name}:items` (Redis hash storing raw byte values) [src/crawlee/storage_clients/_redis/_key_value_store_client.py:34]()
  - `key_value_stores:{name}:metadata_items` (Redis hash storing JSON metadata per record) [src/crawlee/storage_clients/_redis/_key_value_store_client.py:35]()
  - `key_value_stores:{name}:metadata` (Redis JSON object) [src/crawlee/storage_clients/_redis/_key_value_store_client.py:36]()

*Sources: [src/crawlee/storage_clients/_redis/_request_queue_client.py:55-64](), [src/crawlee/storage_clients/_redis/_dataset_client.py:42-45](), [src/crawlee/storage_clients/_redis/_key_value_store_client.py:33-36]()*

---

## 3. Client Mixin and Utilities

The `RedisClientMixin` provides shared functionality for managing storage metadata, opening resources, and executing cleanup tasks (`drop` and `purge`).

### Utility Functions
- `await_redis_response(response)`: Handles ambiguous typing where responses can be either direct values or awaitable coroutines from `redis-py` [src/crawlee/storage_clients/_redis/_utils.py:14-18]().
- `expect_bytes(value)`: Validates that the Redis client is configured *without* `decode_responses=True`, ensuring raw bytes are preserved for binary KVS records [src/crawlee/storage_clients/_redis/_utils.py:21-36]().
- `read_lua_script(script_name)`: Loads Lua scripts from the `lua_scripts` directory for atomic operations [src/crawlee/storage_clients/_redis/_utils.py:39-43]().

*Sources: [src/crawlee/storage_clients/_redis/_client_mixin.py](), [src/crawlee/storage_clients/_redis/_utils.py]() *

---

## 4. Storage Backend Clients

### 4.1. Request Queue Client (`RedisRequestQueueClient`)
The request queue client handles FIFO request scheduling, deduplication, and concurrent lease management.
- **Deduplication Strategies**: Supports `'default'` (using Redis Sets) and `'bloom'` (using Redis Bloom filters for memory efficiency) [src/crawlee/storage_clients/_redis/_request_queue_client.py:94]().
- **Atomic Scripts**: Utilizes Lua scripts for batch insertions (`_add_requests_script`), fetching (`_fetch_script`), and stale lease reclamation (`_reclaim_stale_script`) [src/crawlee/storage_clients/_redis/_request_queue_client.py:116-118]().

*Sources: [src/crawlee/storage_clients/_redis/_request_queue_client.py]()*

### 4.2. Dataset Client (`RedisDatasetClient`)
The dataset client persists scraped items in Redis JSON arrays.
- **Batch Insertion**: Appends items to the JSON array via `json().arrappend()` in an atomic pipeline with metadata updates [src/crawlee/storage_clients/_redis/_dataset_client.py:136-145]().
- **Pagination & Retrieval**: Supports slicing and filtering over stored array elements [src/crawlee/storage_clients/_redis/_dataset_client.py:149-189]().

*Sources: [src/crawlee/storage_clients/_redis/_dataset_client.py]()*

### 4.3. Key-Value Store Client (`RedisKeyValueStoreClient`)
The KVS client stores arbitrary scalar, JSON, or binary data inside Redis hashes.
- **Serialization**: Encodes JSON objects to UTF-8 strings, strings to text, and leaves binary payloads (`bytes`, `bytearray`) untouched [src/crawlee/storage_clients/_redis/_key_value_store_client.py:138-156]().
- **Strict Byte Checking**: Enforces raw byte handling to prevent corrupting binary assets [src/crawlee/storage_clients/_redis/_key_value_store_client.py:45-46]().

*Sources: [src/crawlee/storage_clients/_redis/_key_value_store_client.py]()*

---

## 5. Testing Infrastructure

Redis client implementations are thoroughly tested using `fakeredis` (`FakeAsyncRedis`) [tests/unit/storage_clients/_redis/test_redis_rq_client.py:21]().

### Lua Script Dependency (`lupa`)
Because the `RedisRequestQueueClient` executes Lua scripts for atomic queue operations, test suites check for the presence of the `lupa` package. Tests are automatically skipped if `lupa` is unavailable:
```python
pytestmark = pytest.mark.skipif(find_spec('lupa') is None, reason='`lupa` is not installed')
```
*Sources: [tests/unit/storage_clients/_redis/test_redis_rq_client.py:26-27](), [tests/unit/storages/conftest.py:23-31]()*

### Test Coverage
- `tests/unit/storage_clients/_redis/test_redis_rq_client.py`: Validates base key creation, request record persistence, deduplication strategies (`default` and `bloom`), and `drop` operations [tests/unit/storage_clients/_redis/test_redis_rq_client.py:44-165]().
- `tests/unit/storage_clients/_redis/test_redis_kvs_client.py`: Verifies value creation, JSON serialization, binary data persistence, deletion, and cleanup [tests/unit/storage_clients/_redis/test_redis_kvs_client.py:34-162]().
- `tests/unit/storage_clients/_redis/test_redis_dataset_client.py`: Tests item pushing, retrieval limits, metadata updates, and purging.

*Sources: [tests/unit/storage_clients/_redis/test_redis_rq_client.py](), [tests/unit/storage_clients/_redis/test_redis_kvs_client.py](), [tests/unit/storages/conftest.py]() *

---

# Page: File System and Memory Clients

# File System and Memory Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/storage_clients/_base/_dataset_client.py](src/crawlee/storage_clients/_base/_dataset_client.py)
- [src/crawlee/storage_clients/_file_system/_dataset_client.py](src/crawlee/storage_clients/_file_system/_dataset_client.py)
- [src/crawlee/storage_clients/_file_system/_key_value_store_client.py](src/crawlee/storage_clients/_file_system/_key_value_store_client.py)
- [src/crawlee/storage_clients/_memory/_dataset_client.py](src/crawlee/storage_clients/_memory/_dataset_client.py)
- [src/crawlee/storages/_utils.py](src/crawlee/storages/_utils.py)
- [tests/unit/storage_clients/_file_system/test_fs_dataset_client.py](tests/unit/storage_clients/_file_system/test_fs_dataset_client.py)
- [tests/unit/storage_clients/_file_system/test_fs_kvs_client.py](tests/unit/storage_clients/_file_system/test_fs_kvs_client.py)
- [tests/unit/storage_clients/_file_system/test_fs_rq_client.py](tests/unit/storage_clients/_file_system/test_fs_rq_client.py)
- [tests/unit/storage_clients/test_batch_records_by_size.py](tests/unit/storage_clients/test_batch_records_by_size.py)

</details>



## Purpose and Scope

This document details the architecture, on-disk layout, implementation specifics, batching logic, and test suites for the File System and In-Memory storage backends within Crawlee Python. These clients implement the `StorageClient` abstraction, providing persistence to local storage or fast, ephemeral volatile storage for testing and short-lived crawlers.

---

## 1. File System Storage Client Architecture

The file system storage subsystem is orchestrated by `FileSystemStorageClient`, which creates concrete subclients for datasets, key-value stores, and request queues. Data is persisted to disk under a configurable root directory (`storage_dir`).

### On-Disk Layout
The storage subsystem structures files in distinct subdirectories under `{storage_dir}`:

```
{STORAGE_DIR}/
├── datasets/
│   └── {DATASET_ID}/
│       ├── __metadata.json
│       ├── 000000001.json
│       └── 000000002.json
├── key_value_stores/
│   └── {STORE_ID}/
│       ├── __metadata.json
│       ├── INPUT.json
│       └── INPUT.json.__metadata.json
└── request_queues/
    └── {QUEUE_ID}/
        ├── __metadata.json
        └── {REQUEST_ID}.json
```

- **Datasets**: Each dataset resides in `datasets/{DATASET_ID}/` containing a `__metadata.json` file and numbered item files formatted with 9 digits (e.g., `000000001.json`) [src/crawlee/storage_clients/_file_system/_dataset_client.py:31-57]().
- **Key-Value Stores**: Each store resides in `key_value_stores/{STORE_ID}/` where keys map directly to filenames, accompanied by optional `.__metadata.json` files for record metadata [src/crawlee/storage_clients/_file_system/_key_value_store_client.py:32-54]().
- **Request Queues**: Each queue resides in `request_queues/{QUEUE_ID}/` where individual requests are serialized as JSON files alongside `__metadata.json` [tests/unit/storage_clients/_file_system/test_fs_rq_client.py:38-53]().

### Security and Path Validation
To prevent path traversal attacks when opening storages by name or alias, low-level file system clients validate subdirectory paths using `validate_subdirectory` and storage name/alias validators [src/crawlee/storage_clients/_file_system/_dataset_client.py:162](), [src/crawlee/storage_clients/_file_system/_key_value_store_client.py:160](), [src/crawlee/storages/_utils.py:14-28](). Any attempt to supply parent-directory references (`..`) or absolute paths outside `storage_dir` raises a `ValueError` [tests/unit/storage_clients/_file_system/test_fs_rq_client.py:55-80]().

```mermaid
graph TD
    A["FileSystemStorageClient"] --> B["FileSystemDatasetClient"]
    A --> C["FileSystemKeyValueStoreClient"]
    A --> D["FileSystemRequestQueryClient"]
    B --> E["DatasetMetadata"]
    C --> F["KeyValueStoreMetadata"]
    D --> G["RequestQueueMetadata"]
    B --> H["atomic_write"]
    C --> H
    D --> H
    H --> I["DiskStorageFiles"]
```
*Diagram 1: Mapping of File System Storage Client components to their underlying classes and file persistence utilities.*

Sources: 
- `src/crawlee/storage_clients/_file_system/_dataset_client.py` [src/crawlee/storage_clients/_file_system/_dataset_client.py:31-177]()
- `src/crawlee/storage_clients/_file_system/_key_value_store_client.py` [src/crawlee/storage_clients/_file_system/_key_value_store_client.py:32-176]()
- `tests/unit/storage_clients/_file_system/test_fs_rq_client.py` [tests/unit/storage_clients/_file_system/test_fs_rq_client.py:1-80]()
- `src/crawlee/storages/_utils.py` [src/crawlee/storages/_utils.py:14-28]()

---

## 2. In-Memory Storage Client Architecture

The in-memory storage subsystem (`MemoryStorageClient`) maintains all state in volatile memory using Python lists, dictionaries, and asynchronous concurrency primitives (`asyncio.Lock`). No files are written to disk, making it ideal for unit testing and ephemeral operations [src/crawlee/storage_clients/_memory/_dataset_client.py:23-34]().

### Component Structure
- `MemoryStorageClient`: Serves as the factory and manager for memory-backed subclients.
- `MemoryDatasetClient`: Stores records in an internal `_records` list of dictionaries, managing counts and metadata entirely in RAM [src/crawlee/storage_clients/_memory/_dataset_client.py:36-48]().
- `MemoryKeyValueStoreClient`: Maps string keys to byte/JSON/text payloads in an in-memory dictionary.
- `MemoryRequestQueueClient`: Maintains request queues in memory without persistence across process restarts.

```mermaid
graph TD
    J["MemoryStorageClient"] --> K["MemoryDatasetClient"]
    J --> L["MemoryKeyValueStoreClient"]
    J --> M["MemoryRequestQueueClient"]
    K --> N["_records_list"]
    L --> O["_store_dictionary"]
    M --> P["_queue_state"]
    N --> Q["VolatileRAMStorage"]
    O --> Q
    P --> Q
```
*Diagram 2: Mapping of In-Memory Storage Client components to their volatile RAM structures.*

Sources:
- `src/crawlee/storage_clients/_memory/_dataset_client.py` [src/crawlee/storage_clients/_memory/_dataset_client.py:23-99]()

---

## 3. Record Batching by Size

When interacting with storage clients or exporting data in batches, records must be partitioned efficiently. Crawlee provides the `batch_records_by_size` utility function to group records while respecting strict bounds on record counts and total byte sizes [tests/unit/storage_clients/test_batch_records_by_size.py:3-53]().

### Batching Logic and Parameters
The function `batch_records_by_size` takes an iterable of records and constraints (`max_records`, `max_bytes`) and yields batches based on the following rules:
1. **Record Count Bound**: A new batch is started immediately once the current batch reaches `max_records` [tests/unit/storage_clients/test_batch_records_by_size.py:15-22]().
2. **Byte Size Bound**: Adding the next record's size cannot cause the cumulative batch size to exceed `max_bytes` [tests/unit/storage_clients/test_batch_records_by_size.py:24-31]().
3. **Oversized Records**: If an individual record's size exceeds `max_bytes` on its own, it is isolated in its own single-item batch [tests/unit/storage_clients/test_batch_records_by_size.py:33-40]().
4. **Unknown Sizes**: Records with `None` size do not contribute toward the `max_bytes` calculation [tests/unit/storage_clients/test_batch_records_by_size.py:42-49]().

| Test Case | Inputs (`max_records`, `max_bytes`) | Behavior | Source Citation |
| :--- | :--- | :--- | :--- |
| `test_batches_are_bounded_by_record_count` | `max_records=2`, `max_bytes=1000` | Splits records into chunks of 2. | [tests/unit/storage_clients/test_batch_records_by_size.py:15-22]() |
| `test_batches_are_bounded_by_total_size` | `max_records=100`, `max_bytes=10` | Cuts batch when cumulative byte size hits limit. | [tests/unit/storage_clients/test_batch_records_by_size.py:24-31]() |
| `test_oversized_record_is_alone_in_its_batch` | `max_records=100`, `max_bytes=10` | Puts records > `max_bytes` into dedicated batch. | [tests/unit/storage_clients/test_batch_records_by_size.py:33-40]() |
| `test_unknown_size_counts_as_empty` | `max_records=100`, `max_bytes=10` | Treats `None` size as 0 bytes. | [tests/unit/storage_clients/test_batch_records_by_size.py:42-49]() |

Sources:
- `tests/unit/storage_clients/test_batch_records_by_size.py` [tests/unit/storage_clients/test_batch_records_by_size.py:1-53]()

---

## 4. Test Suites and Validation

Both storage backends are accompanied by comprehensive unit test suites verifying CRUD operations, metadata updating, concurrency safety, and error handling.

### File System Client Tests
- **`test_fs_rq_client.py`**: Validates directory creation, request file persistence, metadata timestamp updates (`created_at`, `accessed_at`, `modified_at`), re-opening existing queues by ID, and directory removal via `drop()` [tests/unit/storage_clients/_file_system/test_fs_rq_client.py:38-190]().
- **`test_fs_kvs_client.py`**: Ensures binary, text, and JSON serialization to disk, proper metadata file generation (`.{METADATA_FILENAME}`), and unlinking files upon deletion [tests/unit/storage_clients/_file_system/test_fs_kvs_client.py:79-158]().
- **`test_fs_dataset_client.py`**: Verifies dataset item persistence, pagination retrieval (`get_data`), and reopening behavior [tests/unit/storage_clients/_file_system/test_fs_dataset_client.py:81-180]().

Sources:
- `tests/unit/storage_clients/_file_system/test_fs_rq_client.py` [tests/unit/storage_clients/_file_system/test_fs_rq_client.py:1-191]()
- `tests/unit/storage_clients/_file_system/test_fs_kvs_client.py` [tests/unit/storage_clients/_file_system/test_fs_kvs_client.py:1-188]()
- `tests/unit/storage_clients/_file_system/test_fs_dataset_client.py` [tests/unit/storage_clients/_file_system/test_fs_dataset_client.py:1-180]()

---

# Page: Crawler Classes

# Crawler Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/_types.py](src/crawlee/_types.py)
- [src/crawlee/browsers/__init__.py](src/crawlee/browsers/__init__.py)
- [src/crawlee/crawlers/__init__.py](src/crawlee/crawlers/__init__.py)
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py](src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py)
- [src/crawlee/crawlers/_adaptive_playwright/__init__.py](src/crawlee/crawlers/_adaptive_playwright/__init__.py)
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py](src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py)
- [src/crawlee/crawlers/_basic/_basic_crawler.py](src/crawlee/crawlers/_basic/_basic_crawler.py)
- [src/crawlee/crawlers/_beautifulsoup/__init__.py](src/crawlee/crawlers/_beautifulsoup/__init__.py)
- [src/crawlee/crawlers/_parsel/__init__.py](src/crawlee/crawlers/_parsel/__init__.py)
- [src/crawlee/crawlers/_playwright/__init__.py](src/crawlee/crawlers/_playwright/__init__.py)
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py](src/crawlee/crawlers/_playwright/_playwright_crawler.py)
- [src/crawlee/crawlers/_pydantic_ai/__init__.py](src/crawlee/crawlers/_pydantic_ai/__init__.py)
- [src/crawlee/crawlers/_stagehand/__init__.py](src/crawlee/crawlers/_stagehand/__init__.py)
- [src/crawlee/http_clients/__init__.py](src/crawlee/http_clients/__init__.py)
- [src/crawlee/storage_clients/__init__.py](src/crawlee/storage_clients/__init__.py)
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py](tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py)
- [tests/unit/crawlers/_basic/test_basic_crawler.py](tests/unit/crawlers/_basic/test_basic_crawler.py)
- [tests/unit/crawlers/_http/test_http_crawler.py](tests/unit/crawlers/_http/test_http_crawler.py)
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py](tests/unit/crawlers/_playwright/test_playwright_crawler.py)

</details>



This page provides a high-level overview of the crawler class hierarchy in Crawlee, explaining the different crawler types available and guidance on when to use each one. Crawlers serve as the primary control interface for executing scraping tasks and browser automation workflows. Each crawler type builds on the foundational request lifecycle while optimizing for specific target environments—ranging from raw HTTP requests to dynamic browser automation and adaptive rendering detection.

For in-depth technical documentation, error handling, lifecycle pipelines, and advanced configurations, refer to the respective child pages:
- For foundational crawler mechanics, see [BasicCrawler](#5.1)
- For static content and parser integrations, see [HTTP-Based Crawlers](#5.2)
- For browser automation features, see [PlaywrightCrawler](#5.3)
- For dynamic rendering optimization, see [AdaptivePlaywrightCrawler](#5.4)
- For extensions and specialized extractors, see [Specialized Crawlers and Extensions](#5.5)

## Crawler Class Hierarchy

Crawlee implements a hierarchical crawler architecture where specialized extractors and protocol-specific engines inherit core features from the foundational `BasicCrawler` class.

Title: "Crawler Class Hierarchy"
```mermaid
graph TB
    BasicCrawler["BasicCrawler<br/>[src/crawlee/crawlers/_basic/_basic_crawler.py:64-1898]()<br/>━━━━━━━━━━━━<br/>Request lifecycle & retries<br/>Session management<br/>Statistics & AutoscaledPool"]
    
    AbstractHttpCrawler["AbstractHttpCrawler<br/>[src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:51-356]()<br/>━━━━━━━━━━━━<br/>HTTP client integration<br/>Response parsing abstraction"]
    
    HttpCrawler["HttpCrawler<br/>[src/crawlee/crawlers/_http/](href)<br/>Raw HTTP responses"]
    
    BeautifulSoupCrawler["BeautifulSoupCrawler<br/>[src/crawlee/crawlers/_beautifulsoup/](href)<br/>BeautifulSoup parser"]
    
    ParselCrawler["ParselCrawler<br/>[src/crawlee/crawlers/_parsel/](href)<br/>Parsel parser"]
    
    PlaywrightCrawler["PlaywrightCrawler<br/>[src/crawlee/crawlers/_playwright/_playwright_crawler.py:65-651]()<br/>━━━━━━━━━━━━<br/>BrowserPool integration<br/>Page navigation & hooks"]
    
    AdaptivePlaywrightCrawler["AdaptivePlaywrightCrawler<br/>[src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:83-514]()<br/>━━━━━━━━━━━━<br/>Dynamic HTTP/Browser switching<br/>RenderingTypePredictor"]

    BasicCrawler --> AbstractHttpCrawler
    BasicCrawler --> PlaywrightCrawler
    AbstractHttpCrawler --> HttpCrawler
    AbstractHttpCrawler --> BeautifulSoupCrawler
    AbstractHttpCrawler --> ParselCrawler
    PlaywrightCrawler --> AdaptivePlaywrightCrawler
```

Sources: [src/crawlee/crawlers/_basic/_basic_crawler.py:64-1898](), [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:51-356](), [src/crawlee/crawlers/_playwright/_playwright_crawler.py:65-651](), [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:83-514]()

## 5.1 BasicCrawler

The `BasicCrawler` class [src/crawlee/crawlers/_basic/_basic_crawler.py:64]() serves as the cornerstone of the Crawlee framework. It manages the core execution loop, integrating concurrency control via `AutoscaledPool`, request scheduling through request managers, session rotation, retry logic, error handling, and statistics tracking. All other specialized crawlers inherit these fundamental capabilities.

For detailed documentation regarding its lifecycle, error handling, retry logic, context pipeline architecture, and configuration options, see [BasicCrawler](#5.1).

Sources: [src/crawlee/crawlers/_basic/_basic_crawler.py:64-1898]()

## 5.2 HTTP-Based Crawlers

HTTP-based crawlers extend `AbstractHttpCrawler` [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:51]() to deliver high-performance scraping without browser overhead. Concrete implementations include `HttpCrawler`, `BeautifulSoupCrawler`, `ParselCrawler`, and `FileDownloadCrawler`. These classes utilize pluggable HTTP clients [src/crawlee/http_clients/__init__.py:5-25]() and integrated parsers to handle static content retrieval and link extraction efficiently.

For detailed coverage of static content crawling, parser integrations, and file download mechanisms, see [HTTP-Based Crawlers](#5.2).

Sources: [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:51-356](), [src/crawlee/http_clients/__init__.py:5-25]()

## 5.3 PlaywrightCrawler

`PlaywrightCrawler` [src/crawlee/crawlers/_playwright/_playwright_crawler.py:65]() integrates the Playwright browser automation library with Crawlee's core infrastructure. It utilizes `BrowserPool` to manage browser instances, pages, and navigation lifecycles while incorporating advanced features such as request interception, pre-navigation hooks, incognito isolation, and browser fingerprinting.

For comprehensive details on browser types, navigation options, cookie management, and pre-navigation hooks, see [PlaywrightCrawler](#5.3).

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:65-651](), [src/crawlee/browsers/__init__.py:11-39]()

## 5.4 AdaptivePlaywrightCrawler

`AdaptivePlaywrightCrawler` [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:83]() bridges static HTTP fetching and full browser automation. It employs a `RenderingTypePredictor` to dynamically evaluate target URLs and determine whether a page can be processed via lightweight HTTP requests or if it requires client-side JavaScript execution via Playwright.

For details regarding dynamic rendering detection, prediction models, and mode-switching mechanics, see [AdaptivePlaywrightCrawler](#5.4).

Sources: [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:83-514]()

## 5.5 Specialized Crawlers and Extensions

Beyond the standard hierarchy, Crawlee offers specialized extensions such as `StagehandCrawler` and `PydanticAiCrawler` integration layers for AI-driven extraction and advanced browser workflows. These classes extend crawler capabilities to support complex extraction schemas and custom pipeline stages.

For guidance on specialized extractors, LLM-driven tools, and implementing custom crawlers, see [Specialized Crawlers and Extensions](#5.5).

Sources: [src/crawlee/crawlers/__init__.py:63-107]()

---

# Page: BasicCrawler

# BasicCrawler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/capturing_page_snapshots_with_error_snapshotter.mdx](docs/examples/capturing_page_snapshots_with_error_snapshotter.mdx)
- [docs/examples/code_examples/parsel_crawler_with_error_snapshotter.py](docs/examples/code_examples/parsel_crawler_with_error_snapshotter.py)
- [docs/examples/code_examples/playwright_crawler_with_error_snapshotter.py](docs/examples/code_examples/playwright_crawler_with_error_snapshotter.py)
- [docs/examples/crawl_specific_links_on_website.mdx](docs/examples/crawl_specific_links_on_website.mdx)
- [src/crawlee/_types.py](src/crawlee/_types.py)
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py](src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py)
- [src/crawlee/crawlers/_abstract_http/_http_crawling_context.py](src/crawlee/crawlers/_abstract_http/_http_crawling_context.py)
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py](src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py)
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawling_context.py](src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawling_context.py)
- [src/crawlee/crawlers/_basic/_basic_crawler.py](src/crawlee/crawlers/_basic/_basic_crawler.py)
- [src/crawlee/crawlers/_basic/_context_pipeline.py](src/crawlee/crawlers/_basic/_context_pipeline.py)
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py](src/crawlee/crawlers/_playwright/_playwright_crawler.py)
- [src/crawlee/crawlers/_playwright/_playwright_crawling_context.py](src/crawlee/crawlers/_playwright/_playwright_crawling_context.py)
- [src/crawlee/crawlers/_playwright/_playwright_pre_nav_crawling_context.py](src/crawlee/crawlers/_playwright/_playwright_pre_nav_crawling_context.py)
- [src/crawlee/crawlers/_playwright/_types.py](src/crawlee/crawlers/_playwright/_types.py)
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py](tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py)
- [tests/unit/crawlers/_basic/test_basic_crawler.py](tests/unit/crawlers/_basic/test_basic_crawler.py)
- [tests/unit/crawlers/_basic/test_context_pipeline.py](tests/unit/crawlers/_basic/test_context_pipeline.py)
- [tests/unit/crawlers/_http/test_http_crawler.py](tests/unit/crawlers/_http/test_http_crawler.py)
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py](tests/unit/crawlers/_playwright/test_playwright_crawler.py)

</details>



## Purpose and Scope

`BasicCrawler` is the foundational crawler class in Crawlee that provides core orchestration functionality for web crawling operations. It manages the complete request lifecycle, including automatic retries, error handling, session management, statistics tracking, and concurrent execution via an autoscaled pool. This page covers the internal architecture, initialization options, request processing pipeline, error handling mechanisms, and the `RequestHandlerRunResult` pattern.

For information about HTTP-based crawlers (HttpCrawler, ParselCrawler, BeautifulSoupCrawler), see [HTTP-Based Crawlers](#5.2). For browser-based crawling with Playwright, see [PlaywrightCrawler](#5.3). For adaptive crawling strategies, see [AdaptivePlaywrightCrawler](#5.4).

---

## Class Architecture and Dependencies

The `BasicCrawler` serves as the base class for all Crawlee crawlers and integrates with multiple subsystems to provide a complete crawling framework.

```mermaid
graph TB
    subgraph "BasicCrawler Core"
        BC["BasicCrawler<br/>(TCrawlingContext, TStatisticsState)"]
        Router["Router<br/>Request handler routing"]
        Pipeline["ContextPipeline<br/>Request lifecycle"]
        ResultMap["_context_result_map<br/>WeakKeyDictionary"]
    end
    
    subgraph "Request Management"
        RM["_request_manager<br/>RequestManager | RequestQueue"]
        Req["Request<br/>State: UNPROCESSED → DONE"]
    end
    
    subgraph "Concurrency & Execution"
        ASP["_autoscaled_pool<br/>AutoscaledPool"]
        Snap["_snapshotter<br/>Snapshotter"]
        SysStatus["SystemStatus"]
    end
    
    subgraph "Error Handling"
        EH["_error_handler<br/>ErrorHandler"]
        FH["_failed_request_handler<br/>FailedRequestHandler"]
        SKH["_on_skipped_request<br/>SkippedRequestCallback"]
    end
    
    subgraph "Session & Proxy"
        SP["_session_pool<br/>SessionPool"]
        PC["_proxy_configuration<br/>ProxyConfiguration"]
        HC["_http_client<br/>HttpClient"]
    end
    
    subgraph "Storage & State"
        Stats["_statistics<br/>Statistics"]
        SL["_service_locator<br/>ServiceLocator"]
        KVS["KeyValueStore"]
        DS["Dataset"]
    end
    
    subgraph "Configuration"
        Cfg["Configuration"]
        MaxRetries["_max_request_retries"]
        MaxSessions["_max_session_rotations"]
        MaxDepth["_max_crawl_depth"]
        RobotsCache["_robots_txt_file_cache<br/>LRUCache"]
    end
    
    BC --> Router
    BC --> Pipeline
    BC --> ResultMap
    BC --> RM
    BC --> ASP
    BC --> EH
    BC --> FH
    BC --> SP
    BC --> Stats
    BC --> SL
    
    ASP --> Snap
    Snap --> SysStatus
    
    SL --> Cfg
    SL --> KVS
    SL --> DS
    
    RM --> Req
    SP --> PC
    
    BC --> MaxRetries
    BC --> MaxSessions
    BC --> MaxDepth
    BC --> RobotsCache
    BC --> HC
    BC --> SKH
```

**Sources:** [src/crawlee/crawlers/_basic/_basic_crawler.py:243-266](), [src/crawlee/crawlers/_basic/_basic_crawler.py:270-494]()

---

## Initialization Options

The `BasicCrawler` constructor accepts a comprehensive set of configuration options organized into several categories.

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `configuration` | `Configuration \| None` | `None` | Configuration instance for system-wide settings |
| `event_manager` | `EventManager \| None` | `None` | Event manager for coordinating events |
| `storage_client` | `StorageClient \| None` | `None` | Storage client for persisting data |
| `request_manager` | `RequestManager \| None` | `None` | Manager for requests (defaults to RequestQueue) |
| `session_pool` | `SessionPool \| None` | `None` | Custom session pool instance |
| `proxy_configuration` | `ProxyConfiguration \| None` | `None` | HTTP proxy configuration |
| `http_client` | `HttpClient \| None` | `None` | HTTP client for `send_request` (defaults to ImpitHttpClient) |
| `request_handler` | `Callable \| None` | `None` | Default request handler or Router instance |
| `max_request_retries` | `int` | `3` | Specifies the maximum number of retries allowed for a request if its processing fails. This includes retries due to navigation errors or errors thrown from user-supplied functions (`request_handler`, `pre_navigation_hooks` etc.). This limit does not apply to retries triggered by session rotation (see `max_session_rotations`). |
| `max_requests_per_crawl` | `int \| None` | `None` | Maximum number of pages to open during a crawl. The crawl stops upon reaching this limit. Setting this value can help avoid infinite loops in misconfigured crawlers. `None` means no limit. Due to concurrency settings, the actual number of pages visited may slightly exceed this value. |
| `max_session_rotations` | `int` | `10` | Maximum number of session rotations per request. The crawler rotates the session if a proxy error occurs or if the website blocks the request. The session rotations are not counted towards the `max_request_retries` limit. |
| `max_crawl_depth` | `int \| None` | `None` | Specifies the maximum crawl depth. If set, the crawler will stop processing links beyond this depth. The crawl depth starts at 0 for initial requests and increases with each subsequent level of links. Requests at the maximum depth will still be processed, but no new links will be enqueued from those requests. If not set, crawling continues without depth restrictions. |
| `use_session_pool` | `bool` | `True` | Enable session pooling |
| `retry_on_blocked` | `bool` | `True` | Automatically retry on blocking detection |
| `additional_http_error_status_codes` | `Iterable[int] \| None` | `None` | Additional status codes to treat as errors |
| `ignore_http_error_status_codes` | `Iterable[int] \| None` | `None` | Status codes to treat as successful |
| `concurrency_settings` | `ConcurrencySettings \| None` | `None` | Fine-tune concurrency levels |
| `request_handler_timeout` | `timedelta` | `timedelta(minutes=1)` | Timeout for request handler execution |
| `statistics` | `Statistics \| None` | `None` | Custom statistics instance |
| `abort_on_error` | `bool` | `False` | Stop crawler immediately on any error |
| `keep_alive` | `bool` | `False` | Keep crawler running when queue is empty |
| `configure_logging` | `bool` | `True` | Automatically configure logging |
| `statistics_log_format` | `'table' \| 'inline'` | `'table'` | Format for statistics logs |
| `respect_robots_txt_file` | `bool` | `False` | Fetch and respect robots.txt |
| `status_message_logging_interval` | `timedelta` | `timedelta(seconds=10)` | Interval for status messages |
| `status_message_callback` | `Callable \| None` | `None` | Custom status message callback |

### Internal Parameters (for subclasses)

| Parameter | Type | Description |
|-----------|------|-------------|
| `_context_pipeline` | `ContextPipeline \| None` | Pipeline for extending request lifecycle |
| `_additional_context_managers` | `Sequence[AbstractAsyncContextManager]` | Additional context managers for crawler lifecycle |
| `_logger` | `logging.Logger \| None` | Logger instance for consistent labeling |

**Sources:** [src/crawlee/crawlers/_basic/_basic_crawler.py:113-240](), [src/crawlee/crawlers/_basic/_basic_crawler.py:270-358]()

---

## Request Lifecycle and ContextPipeline

The `BasicCrawler` processes requests through a multi-stage pipeline implemented by the `ContextPipeline` class. Each stage can enhance the crawling context with additional functionality.

### Request State Transitions

```mermaid
stateDiagram-v2
    [*] --> UNPROCESSED: "Request created"
    UNPROCESSED --> BEFORE_NAV: "Pipeline entry"
    BEFORE_NAV --> AFTER_NAV: "Navigation complete"
    AFTER_NAV --> REQUEST_HANDLER: "Enter handler"
    REQUEST_HANDLER --> DONE: "Handler success"
    REQUEST_HANDLER --> ERROR: "Handler error"
    ERROR --> UNPROCESSED: "Retry (< max_retries)"
    ERROR --> FAILED: "Retries exhausted"
    DONE --> [*]
    FAILED --> [*]
    
    note right of BEFORE_NAV
        Pre-navigation hooks executed
        Context preparation
    end note
    
    note right of AFTER_NAV
        Navigation completed
        Response available
    end note
    
    note right of REQUEST_HANDLER
        User handler execution
        Context helpers tracked
    end note
```
Sources: [src/crawlee/_request.py:19-20]()

### ContextPipeline Architecture

The `ContextPipeline` is a composable pipeline system that transforms and enhances the crawling context at each stage. Each pipeline step is an async generator that yields an enhanced context and can handle errors.

```mermaid
graph LR
    subgraph "BasicCrawler Pipeline"
        Start["BasicCrawlingContext"]
        CheckRobots["_check_url_after_redirects<br/>Validate robots.txt"]
        RunHandler["_run_request_handler<br/>Execute user handler"]
    end
    
    subgraph "Subclass Extensions"
        SubPipeline["Subclass-specific steps<br/>(HTTP request, parsing, etc.)"]
    end
    
    Start --> CheckRobots
    CheckRobots --> SubPipeline
    SubPipeline --> RunHandler
    RunHandler --> End["Request completed"]
    
    CheckRobots -.->|"SessionError"| ErrorFlow["Error handling"]
    SubPipeline -.->|"Any exception"| ErrorFlow
    RunHandler -.->|"Handler exception"| ErrorFlow
    ErrorFlow --> RetryLogic["Retry or fail"]
```

**Sources:** [src/crawlee/crawlers/_basic/_basic_crawler.py:71](), [src/crawlee/crawlers/_basic/_basic_crawler.py:412-414](), [src/crawlee/crawlers/_basic/_context_pipeline.py]()

---

## Request Handler Execution

The crawler executes user-defined request handlers through the `_run_request_handler` method, which manages the complete handler lifecycle including error handling and result tracking.

### Handler Execution Flow

```mermaid
sequenceDiagram
    participant Pool as "AutoscaledPool"
    participant Crawler as "BasicCrawler"
    participant Pipeline as "ContextPipeline"
    participant Handler as "Request Handler"
    participant Result as "RequestHandlerRunResult"
    
    Pool->>Crawler: "__run_task_function()"
    Crawler->>Crawler: "fetch_next_request()"
    Crawler->>Pipeline: "run(context)"
    Pipeline->>Crawler: "_run_request_handler()"
    
    Crawler->>Result: "Create RequestHandlerRunResult"
    Crawler->>Crawler: "Wrap context helpers"
    
    alt Router configured
        Crawler->>Handler: "router.handle(context)"
    else No router
        Crawler->>Handler: "default_handler(context)"
    end
    
    Handler-->>Result: "Call add_requests()"
    Handler-->>Result: "Call push_data()"
    Handler-->>Result: "Call get_key_value_store()"
    
    alt Handler success
        Crawler->>Result: "apply_request_changes()"
        Crawler->>Crawler: "Commit add_requests()"
        Crawler->>Crawler: "Commit push_data()"
        Crawler->>Crawler: "Commit KVS changes"
        Crawler->>Statistics: "record_request_processing_success()"
    else Handler error
        Crawler->>Crawler: "Error handling flow"
        Note over Result: "Changes discarded"
    end
```

### Request Handler Timeout

Request handlers are executed with a configurable timeout (`request_handler_timeout`, default 1 minute). If the handler exceeds this timeout, a `UserHandlerTimeoutError` is raised and the request is retried according to retry settings.

**Sources:** [src/crawlee/crawlers/_basic/_basic_crawler.py:1114-1254](), [src/crawlee/crawlers/_basic/_basic_crawler.py:422-428]()

---

## Error Handling and Retry Logic

The `BasicCrawler` implements a sophisticated multi-layered error handling system with configurable retry behavior and session rotation.

### Error Handling Layers

```mermaid
graph TD
    Start["Request fails"] --> CheckErrorHandler{"error_handler<br/>configured?"}
    
    CheckErrorHandler -->|"Yes"| CallErrorHandler["Execute error_handler"]
    CheckErrorHandler -->|"No"| CheckRetries
    
    CallErrorHandler --> CheckRetries{"retry_count <<br/>max_retries?"}
    
    CheckRetries -->|"Yes"| IncrementRetry["Increment retry_count"]
    IncrementRetry --> RetryRequest["Re-enqueue request"]
    
    CheckRetries -->|"No"| CheckFailedHandler{"failed_request_handler<br/>configured?"}
    
    CheckFailedHandler -->|"Yes"| CallFailedHandler["Execute failed_request_handler"]
    CheckFailedHandler -->|"No"| MarkFailed["Mark request as failed"]
    
    CallFailedHandler --> MarkFailed
    
    RetryRequest --> UpdateStats["Update retry statistics"]
    MarkFailed --> UpdateFailedStats["Update failed statistics"]
```

### Session Error Handling

When a `SessionError` is raised (e.g., blocked by anti-bot protection), the crawler performs session rotation instead of regular retries. This is tracked separately from `max_request_retries`.

```mermaid
graph TD
    SessionError["SessionError raised"] --> CheckSessionRotations{"session_rotation_count <<br/>max_session_rotations?"}
    
    CheckSessionRotations -->|"Yes"| GetNewSession["Get new session<br/>from SessionPool"]
    GetNewSession --> IncrementRotations["Increment session_rotation_count"]
    IncrementRotations --> RetryWithNewSession["Retry request<br/>with new session"]
    
    CheckSessionRotations -->|"No"| FallbackToRegularRetry["Fall back to<br/>regular retry logic"]
```

### Error Handler Registration

Error handlers and failed request handlers are registered using decorators:

```python
@crawler.error_handler
async def handle_error(context: BasicCrawlingContext, error: Exception) -> Request | None:
    # Called after error, before retry
    # Can modify request or return new request
    return context.request

@crawler.failed_request_handler
async def handle_failed(context: BasicCrawlingContext, error: Exception) -> None:
    # Called when retries exhausted
    # Last chance to handle the failure
    pass
```

**Sources:** [src/crawlee/crawlers/_basic/_basic_crawler.py:641-667](), [src/crawlee/crawlers/_basic/_basic_crawler.py:1256-1464](), [src/crawlee/crawlers/_basic/_basic_crawler.py:1466-1595]()

---

## RequestHandlerRunResult Pattern

The `RequestHandlerRunResult` class is a critical pattern that enables transactional behavior for context helper calls. It tracks all storage-related operations during handler execution and only commits them if the handler succeeds.

### Pattern Architecture

```mermaid
graph TB
    subgraph "Handler Execution"
        Context["BasicCrawlingContext"]
        Handler["User Handler"]
        Result["RequestHandlerRunResult"]
    end
    
    subgraph "Tracked Operations"
        AddReqs["add_requests_calls<br/>list[AddRequestsKwargs]"]
        PushData["push_data_calls<br/>list[PushDataFunctionCall]"]
        KVSChanges["key_value_store_changes<br/>dict[tuple, KeyValueStoreChangeRecords]"]
        ReqCopy["_request (copy)<br/>Isolated request copy"]
    end
    
    subgraph "Commit Phase"
        CommitReqs["Commit add_requests<br/>to RequestQueue"]
        CommitData["Commit push_data<br/>to Dataset"]
        CommitKVS["Commit KVS changes<br/>to KeyValueStore"]
        ApplyReqChanges["Apply request changes<br/>to original Request"]
    end
    
    Context -->|"Creates"| Result
    Result --> AddReqs
    Result --> PushData
    Result --> KVSChanges
    Result --> ReqCopy
    
    Handler -->|"Calls add_requests()"| AddReqs
    Handler -->|"Calls push_data()"| PushData
    Handler -->|"Calls get_key_value_store()"| KVSChanges
    Handler -->|"Modifies request"| ReqCopy
    
    Result -->|"Success"| CommitReqs
    Result -->|"Success"| CommitData
    Result -->|"Success"| CommitKVS
    Result -->|"Success"| ApplyReqChanges
    
    Result -.->|"Failure"| Discard["Discard all changes"]
```

### Transactional Behavior

The `RequestHandlerRunResult` provides transactional semantics:

1.  **Isolation**: Each handler execution works with an isolated copy of the request
2.  **Tracking**: All context helper calls are recorded without immediate execution
3.  **Commit on Success**: Changes are only applied if the handler completes successfully
4.  **Rollback on Failure**: If the handler fails, all tracked operations are discarded

### Context Helper Wrapping

When a handler executes, the context helpers are wrapped to record operations instead of executing them immediately:

```python
# During handler execution:
context.add_requests = result.add_requests  # Records call
context.push_data = result.push_data        # Records call
context.get_key_value_store = result.get_key_value_store  # Records changes
```

### Commit Process

After successful handler execution, the crawler commits all tracked operations:

```python
# 1. Apply request changes (user_data, headers)
result.apply_request_changes(context.request)

# 2. Commit add_requests calls
for call in result.add_requests_calls:
    await self._add_requests(context, call['requests'], **call)

# 3. Commit push_data calls
for call in result.push_data_calls:
    await self._push_data(call['data'], dataset_id=call['dataset_id'], ...)

# 4. Commit KVS changes
for (id, name, alias), changes in result.key_value_store_changes.items():
    kvs = await self.get_key_value_store(id=id, name=name, alias=alias)
    for key, value in changes.updates.items():
        await kvs.set_value(key, value.content, content_type=value.content_type)
```

**Sources:** [src/crawlee/_types.py:261-338](), [src/crawlee/crawlers/_basic/_basic_crawler.py:1114-1254]()

---

## Router Integration

The `BasicCrawler` integrates with the `Router` class for flexible request handler routing based on request labels.

### Router Architecture

```mermaid
graph LR
    subgraph "Request Processing"
        Req["Request<br/>(label='detail')"]
        Router["Router<br/>Label-based routing"]
    end
    
    subgraph "Registered Handlers"
        DefaultH["default_handler<br/>Fallback handler"]
        DetailH["handler('detail')<br/>Detail page handler"]
        ListH["handler('list')<br/>List page handler"]
    end
    
    Req --> Router
    Router -->|"Match label"| DetailH
    Router -->|"No label match"| DefaultH
    Router -.->|"'list' label"| ListH
```

### Router Usage

The crawler accepts either a `Router` instance or a simple handler function:

```python
# Option 1: Pass Router instance
router = Router[BasicCrawlingContext]()
crawler = BasicCrawler(request_handler=router)

# Option 2: Set router property
crawler = BasicCrawler()
crawler.router = router

# Option 3: Register handler via decorator (creates implicit router)
crawler = BasicCrawler()

@crawler.router.default_handler
async def default_handler(context: BasicCrawlingContext) -> None:
    # Handle all requests without specific label
    pass

@crawler.router.handler('detail')
async def detail_handler(context: BasicCrawlingContext) -> None:
    # Handle requests with label='detail'
    pass
```

**Sources:** [src/crawlee/crawlers/_basic/_basic_crawler.py:391-397](), [src/crawlee/crawlers/_basic/_basic_crawler.py:496-514](), [src/crawlee/router.py]()

---

## Storage Interaction

The `BasicCrawler` provides helper methods for interacting with Crawlee's storage system (Dataset, KeyValueStore, RequestQueue).

### Storage Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_request_manager()` | `RequestManager` | Get or create the request manager (defaults to RequestQueue) |
| `get_dataset(id=None, name=None, alias=None)` | `Dataset` | Get a Dataset by ID, name, or alias (defaults to default dataset) |
| `get_key_value_store(id=None, name=None, alias=None)` | `KeyValueStore` | Get a KeyValueStore by ID, name, or alias (defaults to default KVS) |
| `add_requests(requests, ...)` | `None` | Add requests to the request manager with filtering |
| `get_data(**kwargs)` | `DatasetItemsListPage` | Get data from the default dataset |
| `export_data(path, **kwargs)` | `None` | Export data to JSON or CSV file |

### Context Helper Functions

During handler execution, the context provides convenient helper functions:

```python
@crawler.router.default_handler
async def handler(context: BasicCrawlingContext) -> None:
    # Add requests to queue
    await context.add_requests(['https://example.com/page1', 'https://example.com/page2'])
    
    # Push data to dataset
    await context.push_data({'url': context.request.url, 'title': '...'})
    
    # Access key-value store
    kvs = await context.get_key_value_store()
    state = await kvs.get_value('state', default={})
    await kvs.set_value('state', {'last_url': context.request.url})
    
    # Use persistent state helper
    state = await context.use_state({'counter': 0})
    state['counter'] += 1
```

### Transactional Guarantees

When using context helpers within a request handler, all storage operations are tracked by `RequestHandlerRunResult` and only committed if the handler succeeds. This prevents partial data commits when handlers fail.

**Sources:** [src/crawlee/crawlers/_basic/_basic_crawler.py:599-639](), [src/crawlee/crawlers/_basic/_basic_crawler.py:828-1112](), [src/crawlee/_types.py:339-481]()

---

## Statistics and Monitoring

The `BasicCrawler` tracks comprehensive statistics about the crawl execution through the `Statistics` class.

### Tracked Metrics

| Metric | Description |
|--------|-------------|
| `requests_total` | Total number of requests processed |
| `requests_finished` | Number of successfully completed requests |
| `requests_failed` | Number of requests that failed after all retries |
| `retry_histogram` | Distribution of retry counts `[0_retries, 1_retry, 2_retries, ...]` |
| `requests_with_status_code` | Count of requests by HTTP status code |
| `request_total_duration` | Total time spent processing requests |
| `request_avg_finished_duration` | Average duration for successful requests |
| `request_avg_failed_duration` | Average duration for failed requests |
| `requests_finished_per_minute` | Rate of successful request completions |
| `requests_failed_per_minute` | Rate of request failures |
| `crawler_runtime` | Total crawler execution time |

### Statistics Lifecycle

```mermaid
sequenceDiagram
    participant Crawler as "BasicCrawler"
    participant Stats as "Statistics"
    participant ErrorTracker as "ErrorTracker"
    participant KVS as "KeyValueStore"
    
    Crawler->>Stats: "Enter context (start)"
    Stats->>Stats: "Start recurring state persistence"
    
    loop Request Processing
        Crawler->>Stats: "register_status_code(code)"
        
        alt Request success
            Crawler->>Stats: "record_request_processing_success()"
        else Request failure
            Crawler->>Stats: "record_request_processing_failure()"
            Crawler->>ErrorTracker: "add(error, context)"
            ErrorTracker->>KVS: "Save error snapshot (if enabled)"
        end
    end
    
    Crawler->>Stats: "Exit context (cleanup)"
    Stats->>Stats: "Stop recurring task"
    Stats->>KVS: "Persist final state"
    
    Crawler->>Stats: "calculate()"
    Stats-->>Crawler: "FinalStatistics"
```

### Status Message Logging

The crawler periodically logs status messages with current statistics. This is controlled by `status_message_logging_interval` (default 10 seconds) and can be customized via `status_message_callback`.

**Sources:** [src/crawlee/crawlers/_basic/_basic_crawler.py:449-465](), [src/crawlee/crawlers/_basic/_basic_crawler.py:516-519](), [src/crawlee/crawlers/_basic/_basic_crawler.py:732-754](), [src/crawlee/statistics.py]()

---

## Concurrency Management

The `BasicCrawler` uses `AutoscaledPool` to manage concurrent request processing with automatic scaling based on system resources.

### AutoscaledPool Integration

```mermaid
graph TB
    subgraph "AutoscaledPool"
        Pool["AutoscaledPool"]
        Snapshotter["Snapshotter<br/>Monitor CPU, memory, event loop"]
        SysStatus["SystemStatus<br/>Calculate overload state"]
    end
    
    subgraph "Task Management"
        IsFinished["__is_finished_function<br/>Check if queue is empty"]
        IsReady["__is_task_ready_function<br/>Check if request available"]
        RunTask["__run_task_function<br/>Process single request"]
    end
    
    subgraph "Concurrency Settings"
        MinConcurrency["min_concurrency<br/>Default: 1"]
        MaxConcurrency["max_concurrency<br/>Default: 100"]
        DesiredConcurrency["desired_concurrency<br/>Default: 10"]
        MaxTasksPerMin["max_tasks_per_minute<br/>Default: ∞"]
    end
    
    Pool --> Snapshotter
    Snapshotter --> SysStatus
    SysStatus -->|"Overloaded"| Pool
    Pool -->|"Scale down"| RunTask
    SysStatus -->|"Resources available"| Pool
    Pool -->|"Scale up"| RunTask
    
    Pool --> IsFinished
    Pool --> IsReady
    Pool --> RunTask
    
    MinConcurrency --> Pool
    MaxConcurrency --> Pool
    DesiredConcurrency --> Pool
    MaxTasksPerMin --> Pool
```

### Task Execution Flow

The `AutoscaledPool` repeatedly calls three functions to manage task execution:

1.  **`__is_finished_function()`**: Checks if crawling is complete
    *   Returns `True` if queue is empty and not `keep_alive`
    *   Returns `True` if `max_requests_per_crawl` reached
    *   Returns `True` if `stop()` was called

2.  **`__is_task_ready_function()`**: Checks if a task can be started
    *   Returns `True` if a request is available in the queue
    *   Returns `False` if queue is empty (causes autoscaled pool to wait)

3.  **`__run_task_function()`**: Processes a single request
    *   Fetches next request from queue
    *   Runs request through `ContextPipeline`
    *   Handles errors and retries
    *   Updates statistics

### Concurrency Settings

The `ConcurrencySettings` class allows fine-tuning of concurrent execution:

```python
crawler = BasicCrawler(
    concurrency_settings=ConcurrencySettings(
        min_concurrency=1,      # Minimum parallel tasks
        max_concurrency=50,     # Maximum parallel tasks
        desired_concurrency=10, # Initial parallel tasks
        max_tasks_per_minute=100  # Rate limiting
    )
)
```

**Sources:** [src/crawlee/crawlers/_basic/_basic_crawler.py:474-481](), [src/crawlee/crawlers/_basic/_basic_crawler.py:1597-1674](), [src/crawlee/_autoscaling.py](), [src/crawlee/_types.py:101-142]()

---

## Robots.txt Support

When `respect_robots_txt_file=True`, the crawler automatically fetches and respects robots.txt files for each domain.

### Robots.txt Workflow

```mermaid
graph TD
    AddReq["add_requests() called"] --> CheckRobots{"respect_robots_txt_file?"}
    
    CheckRobots -->|"False"| DirectAdd["Add all requests to queue"]
    CheckRobots -->|"True"| FetchRobots["Fetch robots.txt for domain"]
    
    FetchRobots --> CacheCheck{"In _robots_txt_file_cache?"}
    CacheCheck -->|"Yes"| UseCache["Use cached RobotsTxtFile"]
    CacheCheck -->|"No"| LoadRobots["RobotsTxtFile.find(url)"]
    LoadRobots --> CacheSave["Store in LRUCache (maxsize=1000)"]
    CacheSave --> UseCache
    
    UseCache --> FilterReqs["Filter requests by robots.txt"]
    FilterReqs --> AddAllowed["Add allowed requests"]
    FilterReqs --> HandleSkipped["Call _on_skipped_request for disallowed"]
    
    AddAllowed --> DirectAdd
    HandleSkipped --> DirectAdd
```

### RobotsTxtFile Integration

The crawler maintains an LRU cache of `RobotsTxtFile` instances to avoid repeated fetches:

```python
# Internal cache
self._robots_txt_file_cache: LRUCache[str, RobotsTxtFile] = LRUCache(maxsize=1000)

# Fetching robots.txt
async def _get_robots_txt_file_for_url(self, url: str) -> RobotsTxtFile | None:
    if not self._respect_robots_txt_file:
        return None
    
    domain = self._tld_extractor(url).registered_domain
    if domain not in self._robots_txt_file_cache:
        robots_txt_file = await RobotsTxtFile.find(url, self._http_client, proxy_info)
        self._robots_txt_file_cache[domain] = robots_txt_file
    
    return self._robots_txt_file_cache[domain]
```

**Sources:** [src/crawlee/crawlers/_basic/_basic_crawler.py:471-473](), [src/crawlee/crawlers/_basic/_basic_crawler.py:203-206](), [src/crawlee/crawlers/_basic/_basic_crawler.py:781-826](), [src/crawlee/_utils/robots.py:22-118]()

---

## Lifecycle and Run Method

The `run()` method orchestrates the complete crawler lifecycle from initialization to cleanup.

### Run Method Flow

```mermaid
graph TD
    Start["run(requests, purge_request_queue)"] --> CheckRunning{"Already running?"}
    CheckRunning -->|"Yes"| RaiseError["Raise RuntimeError"]
    CheckRunning -->|"No"| SetRunning["Set _running = True"]
    
    SetRunning --> CheckFinishedBefore{"_has_finished_before?"}
    CheckFinishedBefore -->|"Yes"| ResetStats["Reset statistics"]
    ResetStats --> ResetSessions["Reset session pool"]
    ResetSessions --> CheckPurge{"purge_request_queue?"}
    CheckPurge -->|"Yes"| PurgeQueue["Drop and recreate RequestQueue"]
    CheckPurge -->|"No"| AddRequests
    
    CheckFinishedBefore -->|"No"| AddRequests["Add initial requests"]
    AddRequests --> SetupSignal["Setup SIGINT handler"]
    SetupSignal --> EnterContexts["Enter context managers"]
    
    EnterContexts --> RunPool["AutoscaledPool.run()"]
    RunPool --> Cleanup["Exit context managers"]
    
    Cleanup --> SaveState["Save crawler state"]
    SaveState --> CalcStats["Calculate final statistics"]
    CalcStats --> LogStats["Log final statistics"]
    LogStats --> ClearRunning["Set _running = False"]
    ClearRunning --> Return["Return FinalStatistics"]
```

### Context Managers

The crawler enters multiple context managers during execution:

1.  **EventManager**: Manages event emission and listeners
2.  **Snapshotter**: Monitors system resources
3.  **Statistics**: Tracks metrics and periodically persists state
4.  **SessionPool**: Manages session lifecycle (if enabled)
5.  **HttpClient**: HTTP client lifecycle management
6.  **RecurringTask** (status messages): Periodic status logging
7.  **Additional context managers** (from subclasses)

### Signal Handling

The crawler installs a SIGINT (Ctrl+C) handler that allows graceful shutdown:

*   First Ctrl+C: Pauses crawler and logs resume instructions
*   Second Ctrl+C: Forces immediate exit (cancels run task)

**Sources:** [src/crawlee/crawlers/_basic/_basic_crawler.py:669-754](), [src/crawlee/crawlers/_basic/_basic_crawler.py:756-779]()

---

## Max Crawl Depth

The `max_crawl_depth` option limits how deep the crawler follows links from initial requests.

### Depth Tracking

```mermaid
graph LR
    Initial["Initial Requests<br/>depth = 0"] --> Level1["Extracted Links<br/>depth = 1"]
    Level1 --> Level2["Extracted Links<br/>depth = 2"]
    Level2 --> Level3["Extracted Links<br/>depth = 3"]
    
    Level3 -.->|"max_crawl_depth = 3"| NoMore["No more links extracted"]
```

### Depth Implementation

The crawl depth is tracked in the request's `crawlee_data`:

```python
# When enqueueing links, depth is incremented
new_depth = (context.request.crawlee_data.depth or 0) + 1

# Check against max_crawl_depth
if self._max_crawl_depth is not None and new_depth > self._max_crawl_depth:
    # Don't extract/enqueue new links from this request
    return
```

Requests at the maximum depth are still processed, but no new links are extracted from them.

**Sources:** [src/crawlee/crawlers/_basic/_basic_crawler.py:156-161](), [src/crawlee/crawlers/_basic/_basic_crawler.py:875-879](), [tests/unit/crawlers/_basic/test_basic_crawler.py:889-931]()

---

# Page: HTTP-Based Crawlers

# HTTP-Based Crawlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/code_examples/file_download.py](docs/examples/code_examples/file_download.py)
- [docs/examples/code_examples/file_download_stream.py](docs/examples/code_examples/file_download_stream.py)
- [docs/examples/file_download.mdx](docs/examples/file_download.mdx)
- [docs/guides/code_examples/http_crawlers/selectolax_parser.py](docs/guides/code_examples/http_crawlers/selectolax_parser.py)
- [docs/guides/http_crawlers.mdx](docs/guides/http_crawlers.mdx)
- [src/crawlee/crawlers/_abstract_http/_abstract_http_parser.py](src/crawlee/crawlers/_abstract_http/_abstract_http_parser.py)
- [src/crawlee/crawlers/_beautifulsoup/_beautifulsoup_crawler.py](src/crawlee/crawlers/_beautifulsoup/_beautifulsoup_crawler.py)
- [src/crawlee/crawlers/_beautifulsoup/_beautifulsoup_parser.py](src/crawlee/crawlers/_beautifulsoup/_beautifulsoup_parser.py)
- [src/crawlee/crawlers/_file_download/__init__.py](src/crawlee/crawlers/_file_download/__init__.py)
- [src/crawlee/crawlers/_file_download/_file_download_crawler.py](src/crawlee/crawlers/_file_download/_file_download_crawler.py)
- [src/crawlee/crawlers/_file_download/_file_download_crawling_context.py](src/crawlee/crawlers/_file_download/_file_download_crawling_context.py)
- [src/crawlee/crawlers/_http/_http_crawler.py](src/crawlee/crawlers/_http/_http_crawler.py)
- [src/crawlee/crawlers/_http/_http_parser.py](src/crawlee/crawlers/_http/_http_parser.py)
- [src/crawlee/crawlers/_parsel/_parsel_crawler.py](src/crawlee/crawlers/_parsel/_parsel_crawler.py)
- [src/crawlee/crawlers/_parsel/_parsel_parser.py](src/crawlee/crawlers/_parsel/_parsel_parser.py)
- [tests/unit/_utils/test_http.py](tests/unit/_utils/test_http.py)
- [tests/unit/crawlers/_beautifulsoup/test_beautifulsoup_crawler.py](tests/unit/crawlers/_beautifulsoup/test_beautifulsoup_crawler.py)
- [tests/unit/crawlers/_file_download/test_file_download.py](tests/unit/crawlers/_file_download/test_file_download.py)
- [tests/unit/crawlers/_parsel/test_parsel_crawler.py](tests/unit/crawlers/_parsel/test_parsel_crawler.py)
- [tests/unit/server.py](tests/unit/server.py)
- [tests/unit/server_endpoints.py](tests/unit/server_endpoints.py)

</details>



## Purpose and Scope

HTTP-based crawlers are specialized crawler classes designed for scraping websites that serve static HTML content without requiring JavaScript execution. These crawlers use HTTP clients to fetch pages directly, making them significantly faster and more resource-efficient than browser-based alternatives.

This page covers `AbstractHttpCrawler` and its concrete implementations: `HttpCrawler`, `ParselCrawler`, `BeautifulSoupCrawler`, and `FileDownloadCrawler`. For JavaScript-heavy websites requiring browser automation, see [PlaywrightCrawler](#5.3). For the foundational crawler functionality, see [BasicCrawler](#5.1).

**Sources:** [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:50-68]()

---

## Architecture Overview

HTTP-based crawlers follow a hierarchical design where `AbstractHttpCrawler` extends `BasicCrawler` and provides HTTP-specific functionality through a parser abstraction pattern. This allows different HTML/XML parsing libraries to be plugged in while maintaining a consistent crawling interface.

### Class Hierarchy

```mermaid
graph TB
    BC["BasicCrawler"]
    AHC["AbstractHttpCrawler<br/>(Generic Base Class)"]
    HP["AbstractHttpParser<br/>(Interface)"]
    
    HC["HttpCrawler<br/>(No parsing)"]
    PC["ParselCrawler<br/>(CSS/XPath selectors)"]
    BSC["BeautifulSoupCrawler<br/>(BeautifulSoup API)"]
    FDC["FileDownloadCrawler<br/>(File download)"]
    
    ParselParser["ParselParser"]
    BSParser["BeautifulSoupParser"]
    NoParser["NoParser"]
    
    BC --> AHC
    AHC --> HC
    AHC --> PC
    AHC --> BSC
    AHC --> FDC
    
    HP -.parser.-> AHC
    ParselParser -.implements.-> HP
    BSParser -.implements.-> HP
    NoParser -.implements.-> HP
    
    PC -.uses.-> ParselParser
    BSC -.uses.-> BSParser
    HC -.uses.-> NoParser
    FDC -.uses.-> NoParser
```

**Diagram: HTTP-Based Crawler Class Hierarchy**

The `AbstractHttpCrawler` is a generic class parameterized by three type variables:
- `TCrawlingContext`: The context type available to request handlers
- `TParseResult`: The type of parsed content (e.g., `Selector` for Parsel, `BeautifulSoup` for BS4)
- `TSelectResult`: The type returned by selector queries

**Sources:** [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:33-55]()

---

## Context Pipeline

HTTP-based crawlers extend the `BasicCrawler` context pipeline with additional HTTP-specific stages. The pipeline transforms the basic crawling context through several enhancement steps before reaching the user's request handler.

### Pipeline Stages

```mermaid
graph LR
    BasicCtx["BasicCrawlingContext<br/>request, session<br/>proxy_info"]
    PreNav["Execute<br/>Pre-Navigation<br/>Hooks"]
    HttpReq["Make HTTP<br/>Request<br/>via HttpClient"]
    StatusCheck["Validate<br/>Status Code<br/>(4xx, 5xx)"]
    Parse["Parse HTTP<br/>Response<br/>via Parser"]
    BlockCheck["Check for<br/>Blocked Content<br/>(selectors)"]
    ParsedCtx["ParsedHttpCrawlingContext<br/>http_response<br/>parsed_content<br/>extract_links<br/>enqueue_links"]
    
    BasicCtx --> PreNav
    PreNav --> HttpReq
    HttpReq --> StatusCheck
    StatusCheck --> Parse
    Parse --> BlockCheck
    BlockCheck --> ParsedCtx
    ParsedCtx --> Handler["User Request<br/>Handler"]
```

**Diagram: HTTP Crawler Context Pipeline Flow**

The pipeline is constructed in the `_create_static_content_crawler_pipeline` method:

| Stage | Method | Purpose |
|-------|--------|---------|
| Pre-navigation hooks | `_execute_pre_navigation_hooks` | Execute user-defined hooks before making HTTP request |
| HTTP request | `_make_http_request` | Perform HTTP request using the configured `HttpClient` |
| Status code validation | `_handle_status_code_response` | Raise errors for 4xx/5xx responses based on configuration |
| Response parsing | `_parse_http_response` | Parse HTML/XML using the configured parser |
| Blocked detection | `_handle_blocked_request_by_content` | Detect blocking patterns in parsed content |

**Sources:** [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:119-128](), [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:130-143]()

### Navigation Timeout

Each crawler instance maintains a `navigation_timeout` (default: 1 minute) that applies to the entire navigation process. This timeout is shared across all pipeline stages using a `SharedTimeout` object tracked in `_shared_navigation_timeouts`.

**Sources:** [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:74-80](), [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:130-143]()

---

## Concrete Implementations

### HttpCrawler

`HttpCrawler` is the most basic HTTP-based crawler that performs HTTP requests without any content parsing. It provides direct access to the raw HTTP response.

**Context Type:** `ParsedHttpCrawlingContext[bytes]` [src/crawlee/crawlers/_http/_http_crawler.py:16]()
- Properties: `http_response`, `request`, `session`, `proxy_info`, `parsed_content` (raw bytes)
- Methods: `send_request`, `add_requests`, `push_data`

**Use Cases:**
- Scraping JSON APIs
- Working with XML that requires custom parsing
- Binary content downloads
- When you need full control over response processing

**Example:**
```python
from crawlee.crawlers import HttpCrawler, ParsedHttpCrawlingContext

crawler = HttpCrawler()

@crawler.router.default_handler
async def request_handler(context: ParsedHttpCrawlingContext[bytes]) -> None:
    context.log.info(f'Processing {context.request.url} ...')

    # Extract data from the page.
    data = {
        'url': context.request.url,
        'response': (await context.http_response.read()).decode()[:100],
    }

    # Push the extracted data to the default dataset.
    await context.push_data(data)

await crawler.run(['https://crawlee.dev/'])
```
**Sources:** [src/crawlee/crawlers/_http/_http_crawler.py:25-46]()

### ParselCrawler

`ParselCrawler` integrates the Parsel library, providing CSS and XPath selector support for HTML and XML parsing.

**Context Type:** `ParselCrawlingContext` [src/crawlee/crawlers/_parsel/_parsel_crawler.py:22]()
- Properties: `selector` (Parsel `Selector` object), `http_response`, `extract_links`, `enqueue_links`
- Selector methods: `css()`, `xpath()`, `jmespath()`, `getall()`, `get()`

**Features:**
- CSS selector queries: `context.selector.css('a::attr(href)').getall()` [tests/unit/crawlers/_parsel/test_parsel_crawler.py:35]()
- XPath queries
- JMESPath for JSON
- XML parsing support

**Example:**
```python
from crawlee.crawlers import ParselCrawler, ParselCrawlingContext

crawler = ParselCrawler()

# Define the default request handler, which will be called for every request.
@crawler.router.default_handler
async def request_handler(context: ParselCrawlingContext) -> None:
    context.log.info(f'Processing {context.request.url} ...')

    # Extract data from the page.
    data = {
        'url': context.request.url,
        'title': context.selector.css('title').get(),
    }

    # Push the extracted data to the default dataset.
    await context.push_data(data)

await crawler.run(['https://crawlee.dev/'])
```
**Sources:** [src/crawlee/crawlers/_parsel/_parsel_crawler.py:34-54]()

### BeautifulSoupCrawler

`BeautifulSoupCrawler` uses the BeautifulSoup library, offering a Pythonic API for HTML parsing.

**Context Type:** `BeautifulSoupCrawlingContext` [src/crawlee/crawlers/_beautifulsoup/_beautifulsoup_crawler.py:22]()
- Properties: `soup` (BeautifulSoup object), `http_response`, `extract_links`, `enqueue_links`
- BeautifulSoup methods: `find()`, `find_all()`, `select()`, `get_text()`

**Features:**
- CSS selector queries: `context.soup.select('a.link')`
- Tag finding: `context.soup.find_all('a', class_='foo')`
- Navigation: `tag.parent`, `tag.next_sibling`
- More lenient HTML parsing than Parsel

**Example:**
```python
from crawlee.crawlers import BeautifulSoupCrawler, BeautifulSoupCrawlingContext

crawler = BeautifulSoupCrawler()

# Define the default request handler, which will be called for every request.
@crawler.router.default_handler
async def request_handler(context: BeautifulSoupCrawlingContext) -> None:
    context.log.info(f'Processing {context.request.url} ...')

    # Extract data from the page.
    data = {
        'url': context.request.url,
        'title': context.soup.title.string if context.soup.title else None,
    }

    # Push the extracted data to the default dataset.
    await context.push_data(data)

await crawler.run(['https://crawlee.dev/'])
```
**Sources:** [src/crawlee/crawlers/_beautifulsoup/_beautifulsoup_crawler.py:34-54]()

### FileDownloadCrawler

`FileDownloadCrawler` is a specialized HTTP-based crawler designed for downloading files. It extends `HttpCrawler` and provides additional functionality for saving files to the default Key-Value Store or a specified path.

**Context Type:** `FileDownloadCrawlingContext`
- Properties: `http_response`, `request`, `session`, `proxy_info`, `parsed_content` (raw bytes)
- Methods: `save_to_kv_store`, `save_to_file`

**Use Cases:**
- Downloading images, PDFs, videos, or other binary files.
- Storing downloaded files in a structured manner.

**Example:**
```python
from crawlee.crawlers import FileDownloadCrawler, FileDownloadCrawlingContext

crawler = FileDownloadCrawler()

@crawler.router.default_handler
async def request_handler(context: FileDownloadCrawlingContext) -> None:
    # Save the file to the default Key-Value Store
    await context.save_to_kv_store()

    # Or save to a specific file path
    # await context.save_to_file(file_path='downloads/my_file.pdf')
```
**Sources:** [src/crawlee/crawlers/_file_download/_file_download_crawler.py:22-42]()

---

## HTTP Client Integration

All HTTP-based crawlers use an `HttpClient` instance for making HTTP requests. By default, they use `ImpitHttpClient`, but this can be customized via the `http_client` parameter.

### Request Execution Flow

```mermaid
graph TB
    Context["BasicCrawlingContext"]
    MakeReq["_make_http_request"]
    Client["HttpClient.crawl()"]
    Session["Session<br/>(cookies, rotation)"]
    Proxy["ProxyInfo<br/>(if configured)"]
    Stats["Statistics<br/>(tracking)"]
    Response["HttpResponse"]
    HttpCtx["HttpCrawlingContext"]
    
    Context --> MakeReq
    MakeReq --> Client
    Session --> Client
    Proxy --> Client
    Stats --> Client
    Client --> Response
    Response --> HttpCtx
```

**Diagram: HTTP Request Execution with HttpClient**

The HTTP client is invoked with:
- `request`: The `Request` object containing URL, method, headers, payload
- `session`: Current session for cookie management
- `proxy_info`: Proxy configuration (if any)
- `statistics`: For tracking request metrics
- `timeout`: Remaining navigation timeout

**Sources:** [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:245-264]()

### Session and Cookie Management

HTTP-based crawlers automatically manage cookies through the `SessionPool`:

1. Cookies from `context.session.cookies` are sent with each request
2. Response cookies are automatically stored back to the session
3. Session rotation occurs on blocking detection or configured error conditions

**Sources:** [tests/unit/crawlers/_http/test_http_crawler.py:173-210]()

### Supported HTTP Methods and Payloads

All HTTP methods are supported (GET, POST, PUT, DELETE, etc.) through the `Request` object:

```python
# GET request (default)
Request.from_url('https://example.com')

# POST request with form data
Request.from_url(
    url='https://example.com/api',
    method='POST',
    headers={'content-type': 'application/x-www-form-urlencoded'},
    payload=urlencode(data).encode()
)

# POST request with JSON
Request.from_url(
    url='https://example.com/api',
    method='POST',
    headers={'content-type': 'application/json'},
    payload=json.dumps(data).encode()
)
```

**Sources:** [tests/unit/crawlers/_http/test_http_crawler.py:238-266](), [tests/unit/crawlers/_http/test_http_crawler.py:269-293](), [tests/unit/crawlers/_http/test_http_crawler.py:295-320]()

---

## Link Extraction and Enqueuing

HTTP-based crawlers provide two complementary functions for link handling: `extract_links` and `enqueue_links`, both available in the crawling context.

### Extract Links Function

The `extract_links` function extracts links from the parsed content and returns them as `Request` objects without adding them to any queue.

**Method Signature:**
```python
async def extract_links(
    *,
    selector: str = 'a',  # CSS selector for link elements
    label: str | None = None,  # Label for created requests
    user_data: dict | None = None,  # Additional data for requests
    transform_request_function: Callable | None = None,
    strategy: EnqueueStrategy = 'same-hostname',
    include: list[re.Pattern | Glob] | None = None,
    exclude: list[re.Pattern | Glob] | None = None,
    limit: int | None = None,
) -> list[Request]
```

**Implementation Details:**

```mermaid
graph TB
    Start["Extract Links Called"]
    QuerySelector["Query selector<br/>on parsed content"]
    GetHrefs["Extract href attributes"]
    BaseURL["Resolve against<br/>base URL from &lt;base&gt; tag"]
    RobotsTxt["Filter by<br/>robots.txt<br/>(if enabled)"]
    Strategy["Apply enqueue<br/>strategy filter"]
    IncludeExclude["Apply include/<br/>exclude patterns"]
    Transform["Apply transform_<br/>request_function"]
    CreateRequest["Create Request<br/>objects"]
    Return["Return Request list"]
    
    Start --> QuerySelector
    QuerySelector --> GetHrefs
    GetHrefs --> BaseURL
    BaseURL --> RobotsTxt
    RobotsTxt --> Strategy
    Strategy --> IncludeExclude
    IncludeExclude --> Transform
    Transform --> CreateRequest
    CreateRequest --> Return
```

**Diagram: Link Extraction Pipeline**

**Sources:** [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:165-243]()

### Enqueue Links Function

The `enqueue_links` function either:
1. Extracts links using `extract_links` and adds them to a `RequestQueue`, or
2. Directly adds provided requests to a `RequestQueue`

**Overloaded Signatures:**
```python
# Extract and enqueue links from page
async def enqueue_links(
    *,
    selector: str = 'a',
    label: str | None = None,
    user_data: dict | None = None,
    transform_request_function: Callable | None = None,
    rq_id: str | None = None,
    rq_name: str | None = None,
    rq_alias: str | None = None,
    **kwargs: EnqueueLinksKwargs
) -> None

# Enqueue specific requests
async def enqueue_links(
    *,
    requests: Sequence[str | Request],
    rq_id: str | None = None,
    rq_name: str | None = None,
    rq_alias: str | None = None,
    **kwargs: EnqueueLinksKwargs
) -> None
```

**Note:** The two modes are mutually exclusive - you cannot provide both `requests` and extraction parameters (`selector`, `label`, `user_data`, `transform_request_function`) in the same call.

**Sources:** [tests/unit/crawlers/_parsel/test_parsel_crawler.py:70-85](), [tests/unit/crawlers/_beautifulsoup/test_beautifulsoup_crawler.py:253-286]()

### Transform Request Function

The `transform_request_function` allows filtering and modifying requests during link extraction:

```python
def transform(request_options: RequestOptions) -> RequestOptions | RequestTransformAction:
    if 'skip-this' in request_options['url']:
        return 'skip'  # Skip this URL
    
    if 'modify-this' in request_options['url']:
        request_options['headers'] = HttpHeaders({'Custom-Header': 'value'})
        return request_options  # Return modified options
    
    return 'unchanged'  # Use original options
```

**Sources:** [tests/unit/crawlers/_parsel/test_parsel_crawler.py:127-165](), [tests/unit/crawlers/_beautifulsoup/test_beautifulsoup_crawler.py:108-147]()

### Robots.txt Integration

When `respect_robots_txt_file=True`, the crawler automatically:
1. Fetches robots.txt for each domain
2. Caches parsed robots.txt files in `_robots_txt_file_cache` (LRU cache, max 1000 entries)
3. Filters out disallowed URLs during link extraction
4. Calls the `on_skipped_request` callback for skipped URLs

The robots.txt check uses the `RobotsTxtFile` class which wraps the Protego library.

**Sources:** [src/crawlee/_utils/robots.py:22-113](), [tests/unit/crawlers/_parsel/test_parsel_crawler.py:252-269](), [tests/unit/crawlers/_parsel/test_parsel_crawler.py:306-327]()

---

## Error Handling and Status Codes

HTTP-based crawlers implement sophisticated error handling for HTTP responses, with configurable behavior for different status code ranges.

### Status Code Handling

The `_handle_status_code_response` pipeline stage validates HTTP status codes and raises appropriate exceptions:

| Status Range | Default Behavior | Exception Type | Configurable Via |
|--------------|------------------|----------------|------------------|
| 2xx | Success | - | - |
| 3xx | Follow redirects | - | Automatic |
| 4xx | Error (no retry by default) | `HttpClientStatusCodeError` | `ignore_http_error_status_codes` |
| 403, 407, 429 | Session error (triggers rotation) | `SessionError` | `retry_on_blocked` |
| 5xx | Error (retry with backoff) | `HttpStatusCodeError` | `ignore_http_error_status_codes` |

### Configuration Options

```python
crawler = ParselCrawler(
    # Treat these status codes as errors (trigger retries)
    additional_http_error_status_codes=[402, 451],
    
    # Don't treat these as errors (allow handler to process)
    ignore_http_error_status_codes=[403, 404],
    
    # Enable/disable automatic retry on blocking detection
    retry_on_blocked=True,  # default
    
    # Maximum retries for standard errors
    max_request_retries=3,
    
    # Maximum session rotations for blocking errors
    max_session_rotations=10
)
```

**Sources:** [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:266-286](), [tests/unit/crawlers/_http/test_http_crawler.py:84-120](), [tests/unit/crawlers/_http/test_http_crawler.py:123-163]()

### Blocked Request Detection

Beyond status codes, HTTP crawlers can detect blocking through content inspection. The `_handle_blocked_request_by_content` stage checks if the parser's `is_blocked` method detects blocking patterns (e.g., CAPTCHA pages, block messages).

When blocking is detected:
1. A `SessionError` is raised
2. The session is rotated (if `use_session_pool=True`)
3. The request is retried with a new session (up to `max_session_rotations` times)
4. If all rotations are exhausted, normal retry logic applies

**Sources:** [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:288-304](), [tests/unit/crawlers/_parsel/test_parsel_crawler.py:168-173]()

### Redirect Handling

HTTP redirects (3xx status codes) are automatically followed by the HTTP client. The final URL after redirects is stored in `request.loaded_url`:

```python
@crawler.router.default_handler
async def handler(context: ParsedHttpCrawlingContext[bytes]) -> None:
    original_url = context.request.url  # Original requested URL
    final_url = context.request.loaded_url  # URL after redirects
```

**Sources:** [tests/unit/crawlers/_http/test_http_crawler.py:73-81]()

---

## Pre-Navigation Hooks

Pre-navigation hooks allow executing custom logic before the HTTP request is made. These hooks receive a `BasicCrawlingContext` and can perform setup tasks.

### Registration and Execution

```python
crawler = ParselCrawler()

@crawler.pre_navigation_hook
async def setup_hook(context: BasicCrawlingContext) -> None:
    # Modify request headers
    if not context.request.headers:
        context.request.headers = HttpHeaders({})
    context.request.headers = context.request.headers | HttpHeaders({
        'Custom-Header': 'custom-value'
    })
    
    # Log navigation
    context.log.info(f'About to navigate to {context.request.url}')
```

Multiple pre-navigation hooks can be registered and they execute in registration order. All hooks must complete within the navigation timeout.

**Sources:** [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:306-312](), [tests/unit/crawlers/_http/test_http_crawler.py:344-391]()

---

## Configuration Summary

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `parser` | `AbstractHttpParser` | Required | Parser implementation for response processing |
| `navigation_timeout` | `timedelta` | 1 minute | Timeout for entire navigation process |
| `http_client` | `HttpClient` | `ImpitHttpClient()` | HTTP client for making requests |
| `additional_http_error_status_codes` | `Iterable[int]` | `[]` | Additional status codes to treat as errors |
| `ignore_http_error_status_codes` | `Iterable[int]` | `[]` | Status codes to NOT treat as errors |
| `retry_on_blocked` | `bool` | `True` | Enable automatic retry on blocking detection |
| `max_request_retries` | `int` | 3 | Maximum retries for failed requests |
| `max_session_rotations` | `int` | 10 | Maximum session rotations for blocking |
| `respect_robots_txt_file` | `bool` | `False` | Enable robots.txt compliance |

All `BasicCrawler` parameters are also supported (session pool, proxy configuration, concurrency settings, etc.).

**Sources:** [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:70-89](), [src/crawlee/crawlers/_basic/_basic_crawler.py:270-303]()

---

## When to Use HTTP-Based Crawlers

**Use HTTP-based crawlers when:**
- The website serves static HTML without JavaScript rendering
- You need high performance and low resource usage
- You're scraping APIs that return JSON/XML
- The site structure is simple and doesn't require complex interactions
- You want to process thousands of pages efficiently

**Use PlaywrightCrawler when:**
- Content is loaded dynamically via JavaScript
- You need to interact with the page (clicks, form submissions)
- The site uses client-side routing (SPA)
- You need to handle complex authentication flows
- Screenshot or PDF generation is required

For sites with mixed requirements, consider [AdaptivePlaywrightCrawler](#5.4) which intelligently switches between HTTP and browser-based approaches.

**Sources:** [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:56-68](), [src/crawlee/crawlers/_playwright/_playwright_crawler.py:64-77]()

---

# Page: PlaywrightCrawler

# PlaywrightCrawler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/capturing_page_snapshots_with_error_snapshotter.mdx](docs/examples/capturing_page_snapshots_with_error_snapshotter.mdx)
- [docs/examples/code_examples/parsel_crawler_with_error_snapshotter.py](docs/examples/code_examples/parsel_crawler_with_error_snapshotter.py)
- [docs/examples/code_examples/playwright_crawler_with_error_snapshotter.py](docs/examples/code_examples/playwright_crawler_with_error_snapshotter.py)
- [docs/examples/crawl_specific_links_on_website.mdx](docs/examples/crawl_specific_links_on_website.mdx)
- [docs/examples/playwright_crawler_with_block_requests.mdx](docs/examples/playwright_crawler_with_block_requests.mdx)
- [docs/guides/code_examples/http_headers/browser_page_headers.py](docs/guides/code_examples/http_headers/browser_page_headers.py)
- [docs/guides/code_examples/playwright_crawler/browser_pool_launch_hooks_example.py](docs/guides/code_examples/playwright_crawler/browser_pool_launch_hooks_example.py)
- [docs/guides/code_examples/playwright_crawler/browser_pool_page_hooks_example.py](docs/guides/code_examples/playwright_crawler/browser_pool_page_hooks_example.py)
- [docs/guides/code_examples/playwright_crawler/navigation_hooks_example.py](docs/guides/code_examples/playwright_crawler/navigation_hooks_example.py)
- [docs/guides/playwright_crawler.mdx](docs/guides/playwright_crawler.mdx)
- [src/crawlee/crawlers/_abstract_http/_http_crawling_context.py](src/crawlee/crawlers/_abstract_http/_http_crawling_context.py)
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawling_context.py](src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawling_context.py)
- [src/crawlee/crawlers/_basic/_context_pipeline.py](src/crawlee/crawlers/_basic/_context_pipeline.py)
- [src/crawlee/crawlers/_playwright/_playwright_crawling_context.py](src/crawlee/crawlers/_playwright/_playwright_crawling_context.py)
- [src/crawlee/crawlers/_playwright/_playwright_pre_nav_crawling_context.py](src/crawlee/crawlers/_playwright/_playwright_pre_nav_crawling_context.py)
- [src/crawlee/crawlers/_playwright/_types.py](src/crawlee/crawlers/_playwright/_types.py)
- [src/crawlee/crawlers/_playwright/_utils.py](src/crawlee/crawlers/_playwright/_utils.py)
- [tests/unit/crawlers/_playwright/test_utils.py](tests/unit/crawlers/_playwright/test_utils.py)
- [tests/unit/server_static/test.js](tests/unit/server_static/test.js)
- [tests/unit/server_static/test.png](tests/unit/server_static/test.png)

</details>



The `PlaywrightCrawler` is a browser automation crawler that uses the Playwright library to render JavaScript-heavy websites and extract data. It extends `BasicCrawler` with browser control capabilities, including page navigation, screenshot capture, JavaScript execution, and automatic fingerprint generation for anti-detection.

For HTTP-based crawlers that do not require JavaScript execution, see [HTTP-Based Crawlers](#5.2). For intelligent switching between HTTP and browser modes, see [AdaptivePlaywrightCrawler](#5.4). For foundational crawler concepts, see [BasicCrawler](#5.1).

## Architecture Overview

The `PlaywrightCrawler` sits in the crawler hierarchy as a specialized implementation that adds browser automation capabilities to the base `BasicCrawler` functionality.

```mermaid
graph TB
    BC["BasicCrawler<br/>[src/crawlee/crawlers/_basic/_basic_crawler.py]"]
    PWC["PlaywrightCrawler<br/>[src/crawlee/crawlers/_playwright/_playwright_crawler.py]"]
    APC["AdaptivePlaywrightCrawler"]
    
    BasicCtx["BasicCrawlingContext"]
    PreNavCtx["PlaywrightPreNavCrawlingContext<br/>[_playwright_pre_nav_crawling_context.py]"]
    PWCtx["PlaywrightCrawlingContext<br/>[_playwright_crawling_context.py]"]
    
    BP["BrowserPool<br/>[crawlee/browsers]"]
    PW["playwright.async_api"]
    FPG["FingerprintGenerator<br/>[crawlee/fingerprint_suite]"]
    
    BC -->|"extends"| PWC
    PWC -->|"extends"| APC
    
    BC -->|"uses"| BasicCtx
    PWC -->|"creates"| PreNavCtx
    PWC -->|"creates"| PWCtx
    
    PreNavCtx -->|"enhances"| BasicCtx
    PWCtx -->|"enhances"| PreNavCtx
    
    PWC -->|"manages browsers via"| BP
    BP -->|"wraps"| PW
    PWC -->|"applies fingerprints via"| FPG
    
    PWCtx -->|"provides access to"| PW
```

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py](), [src/crawlee/crawlers/_basic/_basic_crawler.py]()

## Constructor Parameters

The `PlaywrightCrawler` constructor accepts browser-specific parameters in addition to all `BasicCrawler` options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `browser_pool` | `BrowserPool \| None` | `None` | Pre-configured browser pool instance |
| `browser_type` | `BrowserType \| None` | `None` | Browser to launch: `'chromium'`, `'firefox'`, `'webkit'`, `'chrome'` |
| `user_data_dir` | `str \| Path \| None` | `None` | Directory for browser session data (cookies, local storage) |
| `browser_launch_options` | `Mapping[str, Any] \| None` | `None` | Options passed to Playwright's `browser_type.launch()` |
| `browser_new_context_options` | `Mapping[str, Any] \| None` | `None` | Options passed to `browser.new_context()` |
| `goto_options` | `GotoOptions \| None` | `None` | Options for `page.goto()` navigation |
| `fingerprint_generator` | `FingerprintGenerator \| None \| Literal['default']` | `'default'` | Generator for browser fingerprints and headers |
| `headless` | `bool \| None` | `None` | Whether to run in headless mode |
| `use_incognito_pages` | `bool \| None` | `None` | Whether each page uses its own browser context |
| `navigation_timeout` | `timedelta \| None` | `timedelta(minutes=1)` | Timeout for navigation to complete |

**Key initialization logic**:

```mermaid
graph TB
    Init["__init__()"]
    CheckPool{"browser_pool<br/>provided?"}
    ValidateArgs["Validate no conflicting args"]
    CreatePool["Create BrowserPool.with_default_plugin()"]
    SetupFP["Setup FingerprintGenerator"]
    BuildPipeline["Build ContextPipeline"]
    SetHTTPClient["Set PlaywrightHttpClient"]
    CallSuper["Call BasicCrawler.__init__()"]
    
    Init --> CheckPool
    CheckPool -->|"Yes"| ValidateArgs
    CheckPool -->|"No"| SetupFP
    ValidateArgs --> BuildPipeline
    SetupFP --> CreatePool
    CreatePool --> BuildPipeline
    BuildPipeline --> SetHTTPClient
    SetHTTPClient --> CallSuper
```

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:104-222]()

## Context Pipeline Flow

The `PlaywrightCrawler` extends the request processing pipeline with browser-specific steps:

```mermaid
stateDiagram-v2
    [*] --> BasicContext: Request fetched
    BasicContext --> PreNavContext: _open_page()
    PreNavContext --> PreNavHooks: Execute hooks
    PreNavHooks --> Navigate: _navigate()
    Navigate --> StatusCheck: _handle_status_code_response()
    StatusCheck --> BlockCheck: _handle_blocked_request_by_content()
    BlockCheck --> Handler: Call request_handler
    Handler --> Cleanup: Close page
    Cleanup --> [*]
    
    note right of PreNavContext
        PlaywrightPreNavCrawlingContext
        - page (before navigation)
        - block_requests()
        - goto_options
    end note
    
    note right of Navigate
        PlaywrightCrawlingContext
        - page (after navigation)
        - response
        - browser_context
        - extract_links()
        - enqueue_links()
        - infinite_scroll()
    end note
```

The pipeline is composed in the constructor:

```python
kwargs['_context_pipeline'] = (
    ContextPipeline()
    .compose(self._open_page)
    .compose(self._navigate)
    .compose(self._handle_status_code_response)
    .compose(self._handle_blocked_request_by_content)
)
```

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:202-208](), [src/crawlee/crawlers/_basic/_context_pipeline.py]()

## Browser Page Lifecycle

The browser page lifecycle involves opening a page, navigating, and cleanup:

```mermaid
sequenceDiagram
    participant Pipeline as ContextPipeline
    participant PWC as PlaywrightCrawler
    participant Pool as BrowserPool
    participant PW as Playwright
    participant Handler as request_handler
    
    Pipeline->>PWC: _open_page(context)
    PWC->>Pool: new_page(proxy_info)
    Pool->>PW: new_page()
    PW-->>Pool: page
    Pool-->>PWC: crawlee_page
    
    PWC->>PWC: Create PreNavContext
    PWC->>PWC: Run pre_navigation_hooks
    PWC->>PWC: Apply fingerprint
    PWC-->>Pipeline: PreNavContext
    
    Pipeline->>PWC: _navigate(pre_nav_context)
    PWC->>PW: page.goto(url, goto_options)
    PW-->>PWC: response
    PWC->>PWC: Save cookies to session
    PWC->>PWC: Create PlaywrightCrawlingContext
    PWC-->>Pipeline: PlaywrightCrawlingContext
    
    Pipeline->>Handler: request_handler(context)
    Handler->>PW: page.content(), page.locator(), etc.
    Handler-->>Pipeline: result
    
    Pipeline->>Pool: Close page
    Pool->>PW: page.close()
```

### _open_page Method

[src/crawlee/crawlers/_playwright/_playwright_crawler.py:224-277]()

This method:
1. Requests a new page from `BrowserPool` with optional proxy
2. Creates `PlaywrightPreNavCrawlingContext` with page access before navigation [src/crawlee/crawlers/_playwright/_playwright_pre_nav_crawling_context.py]()
3. Executes `pre_navigation_hooks` (allows request interception, blocking, etc.)
4. Applies browser fingerprints if configured
5. Yields the pre-navigation context

### _navigate Method

[src/crawlee/crawlers/_playwright/_playwright_crawler.py:279-410]()

This method:
1. Handles different HTTP methods (GET, POST, PUT, etc.) by setting request data
2. Calls `page.goto()` with configured options and timeout
3. Detects redirects and updates `request.loaded_url`
4. Saves response cookies to the session
5. Creates final `PlaywrightCrawlingContext` with response and helper functions

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:224-410]()

## PlaywrightCrawlingContext Features

The `PlaywrightCrawlingContext` provided to request handlers includes:

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `page` | `Page` | Playwright page object for interaction |
| `browser_context` | `BrowserContext` | Playwright browser context |
| `response` | `Response` | Navigation response |
| `request` | `Request` | Current request being processed |
| `session` | `Session \| None` | Session for cookie/state management |

### Helper Functions

| Function | Purpose |
|----------|---------|
| `enqueue_links()` | Extract and enqueue links from the page [src/crawlee/crawlers/_playwright/_playwright_crawling_context.py:24-26]() |
| `extract_links()` | Extract links without enqueueing [src/crawlee/crawlers/_playwright/_playwright_crawling_context.py:27-29]() |
| `infinite_scroll()` | Scroll page to load dynamic content [src/crawlee/crawlers/_playwright/_playwright_crawling_context.py:30-32]() |
| `block_requests()` | Block certain request types (images, stylesheets, etc.) [src/crawlee/crawlers/_playwright/_playwright_pre_nav_crawling_context.py:26-28]() |
| `push_data()` | Push extracted data to dataset |
| `add_requests()` | Add requests to queue |
| `send_request()` | Make HTTP request using browser's context |

**Example usage**:

```python
@crawler.router.default_handler
async def handler(context: PlaywrightCrawlingContext) -> None:
    # Navigate and extract data
    title = await context.page.title()
    
    # Extract and enqueue links
    await context.enqueue_links(
        selector='a.product',
        strategy='same-domain',
        label='PRODUCT'
    )
    
    # Push data
    await context.push_data({
        'url': context.request.url,
        'title': title
    })
```

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawling_context.py](), [src/crawlee/_types.py:226-389]()

## Browser Pool Integration

The `BrowserPool` manages browser instances and pages:

```mermaid
graph TB
    PWC["PlaywrightCrawler"]
    Pool["BrowserPool"]
    Plugin["PlaywrightBrowserPlugin"]
    Controller["PlaywrightBrowserController"]
    
    PW_Browser["playwright.Browser"]
    PW_Context["playwright.BrowserContext"]
    PW_Page["playwright.Page"]
    
    PWC -->|"owns"| Pool
    Pool -->|"uses"| Plugin
    Plugin -->|"creates"| Controller
    
    Controller -->|"launches"| PW_Browser
    Controller -->|"creates"| PW_Context
    PW_Context -->|"creates"| PW_Page
    
    Pool -->|"manages lifecycle"| Controller
    Pool -->|"applies fingerprints to"| PW_Context
```

**Browser Pool Configuration**:

If no `browser_pool` is provided, the crawler creates one:

```python
browser_pool = BrowserPool.with_default_plugin(
    headless=headless,
    browser_type=browser_type,
    user_data_dir=user_data_dir,
    browser_launch_options=browser_launch_options,
    browser_new_context_options=browser_new_context_options,
    use_incognito_pages=use_incognito_pages,
    fingerprint_generator=fingerprint_generator,
)
```

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:177-197](), [crawlee/browsers/_browser_pool.py]()

## Pre-Navigation Hooks

Pre-navigation hooks execute after the page is created but before navigation. This allows:

- Request interception and modification
- Resource blocking (images, fonts, etc.)
- Custom header injection
- Cookie manipulation

```mermaid
sequenceDiagram
    participant Pipeline
    participant PWC as PlaywrightCrawler
    participant Hook as pre_navigation_hook
    participant Page as Playwright Page
    
    Pipeline->>PWC: _open_page()
    PWC->>PWC: Create page
    PWC->>PWC: Create PreNavContext
    
    loop For each hook
        PWC->>Hook: Execute hook(pre_nav_context)
        Hook->>Page: page.route(), page.set_extra_http_headers(), etc.
        Page-->>Hook: Modified
        Hook-->>PWC: Complete
    end
    
    PWC->>Page: page.goto(url)
    Page-->>PWC: Response
```

**Example usage**:

```python
@crawler.pre_navigation_hook
async def configure_page(context: PlaywrightPreNavCrawlingContext) -> None:
    context.log.info(f'Navigating to {context.request.url} ...')

    # block stylesheets, images, fonts and other static assets
    # to speed up page loading
    await context.block_requests()
```
Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:254-263](), [docs/guides/code_examples/playwright_crawler/navigation_hooks_example.py:21-27]()

## Browser Pool Lifecycle Hooks

The `BrowserPool` exposes lifecycle hooks for browser launches and page creation/closure. These hooks can be used for logging, metrics, or setup at the browser level.

### Browser Launch Hooks

The `pre_launch_hook` and `post_launch_hook` are called once per browser instance, before and after it is launched.
```python
async with BrowserPool() as browser_pool:

    @browser_pool.pre_launch_hook
    async def log_browser_launch(page_id: str, plugin: BrowserPlugin) -> None:
        """Log before a new browser instance is launched."""
        logger.info(f'Launching {plugin.browser_type} browser for page {page_id}...')

    @browser_pool.post_launch_hook
    async def log_browser_launched(
        page_id: str, controller: BrowserController
    ) -> None:
        """Log after a new browser instance has been launched."""
        logger.info(f'Browser launched for page {page_id}, controller: {controller}')
```
Sources: [docs/guides/playwright_crawler.mdx:73-78](), [docs/guides/code_examples/playwright_crawler/browser_pool_launch_hooks_example.py:18-31]()

## Fingerprinting and Anti-Detection

The crawler integrates with the `FingerprintGenerator` system to avoid bot detection:

```mermaid
graph TB
    PWC["PlaywrightCrawler"]
    FPG["FingerprintGenerator"]
    HG["HeaderGenerator"]
    BF["browserforge"]
    
    Page["Playwright Page"]
    Context["Browser Context"]
    
    PWC -->|"uses"| FPG
    FPG -->|"uses"| HG
    HG -->|"wraps"| BF
    
    FPG -->|"generates fingerprint"| Fingerprint["Fingerprint<br/>- headers<br/>- screen<br/>- navigator props"]
    
    Fingerprint -->|"applied to"| Context
    Context -->|"used by"| Page
```

**Default fingerprint generator setup**:

By default, the crawler creates a `DefaultFingerprintGenerator` that:
1. Matches the browser type (e.g., Chrome headers for Chromium)
2. Generates consistent headers (user-agent, sec-ch-ua, accept, etc.)
3. Applies screen dimensions and navigator properties
4. Masks headless mode indicators

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:179-187](), [crawlee/fingerprint_suite]()

## goto_options Support

The `goto_options` parameter allows customizing page navigation behavior:

```python
crawler = PlaywrightCrawler(
    goto_options=GotoOptions(
        wait_until='networkidle',  # Wait for network to be idle
        referer='https://example.com',  # Set referer header
    )
)
```

Available options (passed to Playwright's `page.goto()`):
- `wait_until`: When to consider navigation complete (`'load'`, `'domcontentloaded'`, `'networkidle'`, `'commit'`) [src/crawlee/crawlers/_playwright/_types.py:71-72]()
- `referer`: Referer header value [src/crawlee/crawlers/_playwright/_types.py:74-75]()
- `timeout` is not supported (use `navigation_timeout` instead)

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:220](), [src/crawlee/crawlers/_playwright/_types.py:68-75]()

## HTTP Method Support

The crawler supports non-GET HTTP methods (POST, PUT, DELETE, etc.) by setting request payload:

```python
request = Request.from_url(
    'https://api.example.com/submit',
    method='POST',
    payload=b'{"key": "value"}'
)
```

The `_navigate` method handles this:
1. Checks if method is not GET
2. Sets `goto_options.method` and `goto_options.post_data`
3. Playwright sends the configured request

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:299-307](), [tests/unit/crawlers/_playwright/test_playwright_crawler.py:57-79]()

## Cookie and Session Management

Cookies are automatically synced between Playwright and Crawlee's session system:

```mermaid
sequenceDiagram
    participant Handler
    participant Context
    participant Page
    participant Session
    
    Handler->>Page: Navigate to URL
    Page-->>Context: Response with cookies
    
    Context->>Page: context.cookies()
    Page-->>Context: Cookie list
    
    Context->>Session: Update session.cookies
    Session-->>Context: Persisted
    
    Note over Context,Session: On next request with same session
    
    Context->>Session: Get session.cookies
    Session-->>Context: Stored cookies
    Context->>Page: add_cookies(session_cookies)
    Page-->>Context: Cookies added
```

**Isolation modes**:

| Mode | Description |
|------|-------------|
| `use_incognito_pages=False` (default) | Pages share browser context and cookies |
| `use_incognito_pages=True` | Each page gets its own context, cookies isolated |

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:351-363](), [tests/unit/crawlers/_playwright/test_playwright_crawler.py:335-395]()

## Concurrency Settings

Unlike HTTP-based crawlers, `PlaywrightCrawler` defaults to lower concurrency due to browser resource requirements:

```python
# Default concurrency
ConcurrencySettings(desired_concurrency=1)
```

This can be overridden:

```python
crawler = PlaywrightCrawler(
    concurrency_settings=ConcurrencySettings(
        min_concurrency=1,
        max_concurrency=5,
        desired_concurrency=2
    )
)
```

Sources: [src/crawlee/crawlers/_playwright/_playwright_crawler.py:215-217]()

## Common Usage Patterns

### Basic Page Scraping

```python
crawler = PlaywrightCrawler()

@crawler.router.default_handler
async def handler(context: PlaywrightCrawlingContext) -> None:
    title = await context.page.title()
    content = await context.page.content()
    
    await context.push_data({
        'url': context.request.url,
        'title': title,
        'content': content[:500]
    })
```

### Link Extraction and Enqueueing

```python
@crawler.router.default_handler
async def handler(context: PlaywrightCrawlingContext) -> None:
    # Extract and enqueue links with strategy
    await context.enqueue_links(
        selector='a.product',
        strategy='same-domain',
        label='PRODUCT'
    )
```
Sources: [docs/examples/crawl_specific_links_on_website.mdx:26-29]()

### Resource Blocking

The `block_requests` utility function [src/crawlee/crawlers/_playwright/_utils.py:128-148]() can be used to block unwanted HTTP requests during page loads. By default, it blocks common resource types like images, fonts, and stylesheets.
```python
@crawler.pre_navigation_hook
async def block_media(context: PlaywrightPreNavCrawlingContext) -> None:
    await context.block_requests(url_patterns=['.css', '.png'], extra_url_patterns=['*.js'])
```
Sources: [src/crawlee/crawlers/_playwright/_utils.py:13-24](), [tests/unit/crawlers/_playwright/test_utils.py:133]()

### Custom Headers

```python
request = Request.from_url(
    'https://example.com',
    headers=HttpHeaders({
        'Custom-Header': 'value',
        'Authorization': 'Bearer token'
    })
)
```
Sources: [docs/guides/code_examples/http_headers/browser_page_headers.py]()

### Screenshot Capture

```python
@crawler.router.default_handler
async def handler(context: PlaywrightCrawlingContext) -> None:
    screenshot = await context.page.screenshot(full_page=True)
    kvs = await context.get_key_value_store()
    await kvs.set_value('screenshot.png', screenshot, content_type='image/png')
```
Sources: [docs/examples/capturing_page_snapshots_with_error_snapshotter.mdx]()

### Infinite Scrolling

The `infinite_scroll` utility function [src/crawlee/crawlers/_playwright/_utils.py:72-126]() scrolls to the bottom of a page, handling the loading of additional items.
```python
@crawler.router.default_handler
async def handler(context: PlaywrightCrawlingContext) -> None:
    await context.infinite_scroll()
    # Extract data after scrolling
    items = await context.page.locator('.item').all()
```
Sources: [src/crawlee/crawlers/_playwright/_utils.py:72-126](), [tests/unit/crawlers/_playwright/test_utils.py:41]()

## Error Handling

Browser-specific errors are handled through the standard `BasicCrawler` error handling system:

| Error Type | Behavior |
|------------|----------|
| Navigation timeout | Retries up to `max_request_retries` |
| 4xx/5xx status codes | Handled by `_handle_status_code_response` |
| Page crash | Session rotation if `retry_on_blocked=True` |
| JavaScript error | Logged but doesn't fail request by default |

Sources: [src/crawlee/crawlers/_basic/_basic_crawler.py:800-900](), [src/crawlee/crawlers/_playwright/_playwright_crawler.py:412-448]()

## File References

Key implementation files:
- Core crawler: [src/crawlee/crawlers/_playwright/_playwright_crawler.py]()
- Context types: [src/crawlee/crawlers/_playwright/_playwright_crawling_context.py]()
- Pre-navigation context: [src/crawlee/crawlers/_playwright/_playwright_pre_nav_crawling_context.py]()
- Type definitions: [src/crawlee/crawlers/_playwright/_types.py]()
- Utility functions: [src/crawlee/crawlers/_playwright/_utils.py]()
- HTTP client integration: [src/crawlee/crawlers/_playwright/_playwright_http_client.py]()
- Tests: [tests/unit/crawlers/_playwright/test_playwright_crawler.py]()

---

# Page: AdaptivePlaywrightCrawler

# AdaptivePlaywrightCrawler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/code_examples/playwright_crawler_adaptive/init_prediction.py](docs/guides/code_examples/playwright_crawler_adaptive/init_prediction.py)
- [src/crawlee/_types.py](src/crawlee/_types.py)
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py](src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py)
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py](src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py)
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler_statistics.py](src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler_statistics.py)
- [src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py](src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py)
- [src/crawlee/crawlers/_adaptive_playwright/_utils.py](src/crawlee/crawlers/_adaptive_playwright/_utils.py)
- [src/crawlee/crawlers/_basic/_basic_crawler.py](src/crawlee/crawlers/_basic/_basic_crawler.py)
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py](src/crawlee/crawlers/_playwright/_playwright_crawler.py)
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py](tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py)
- [tests/unit/crawlers/_adaptive_playwright/test_predictor.py](tests/unit/crawlers/_adaptive_playwright/test_predictor.py)
- [tests/unit/crawlers/_basic/test_basic_crawler.py](tests/unit/crawlers/_basic/test_basic_crawler.py)
- [tests/unit/crawlers/_http/test_http_crawler.py](tests/unit/crawlers/_http/test_http_crawler.py)
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py](tests/unit/crawlers/_playwright/test_playwright_crawler.py)

</details>





## Purpose and Scope

`AdaptivePlaywrightCrawler` is an intelligent web crawler that dynamically switches between static HTTP-based crawling and browser-based crawling to optimize performance. It automatically detects whether a website requires JavaScript execution or can be scraped with simple HTTP requests, and uses this information to route subsequent requests to the appropriate crawling method.

This document covers the adaptive crawler's architecture, rendering type prediction, result comparison, and sub-crawler coordination. For basic crawler functionality, see [BasicCrawler](#5.1). For static HTTP crawling, see [HTTP-Based Crawlers](#5.2). For browser automation, see [PlaywrightCrawler](#5.3).

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:78-114]()

## Architecture Overview

`AdaptivePlaywrightCrawler` orchestrates two independent sub-crawlers:

```mermaid
graph TB
    User["User Code"]
    
    subgraph "AdaptivePlaywrightCrawler"
        Router["Router<br/>(default_handler)"]
        Predictor["RenderingTypePredictor<br/>predict(), store_result()"]
        ResultChecker["Result Checker<br/>Callable[[RequestHandlerRunResult], bool]"]
        ResultComparator["Result Comparator<br/>Callable[[Result, Result], bool]"]
        
        subgraph "Sub-Crawlers"
            StaticCrawler["AbstractHttpCrawler<br/>_static_context_pipeline"]
            PWCrawler["PlaywrightCrawler<br/>_pw_context_pipeline"]
            
            StaticParser["Static Parser<br/>(BeautifulSoup/Parsel)"]
            BrowserPool["BrowserPool"]
        end
        
        RunStatic["_crawl_one('static')"]
        RunPW["_crawl_one('client only')"]
        
        Statistics["AdaptivePlaywrightCrawlerStatisticState<br/>http_only_request_handler_runs<br/>browser_request_handler_runs<br/>rendering_type_mispredictions"]
    end
    
    User --> Router
    Router --> Predictor
    Predictor --> RunStatic
    Predictor --> RunPW
    
    RunStatic --> StaticCrawler
    RunPW --> PWCrawler
    
    StaticCrawler --> StaticParser
    PWCrawler --> BrowserPool
    
    RunStatic --> ResultChecker
    RunPW --> ResultChecker
    
    RunStatic --> ResultComparator
    RunPW --> ResultComparator
    
    ResultComparator --> Predictor
    
    Router --> Statistics
```

The crawler maintains two fully initialized sub-crawlers with their own context pipelines but shares the parent crawler's request queue, storage, and session pool. Each sub-crawler uses a non-persistent statistics instance to avoid double-counting in the top-level statistics.

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:116-210]()

## Class Hierarchy and Type Parameters

```mermaid
graph TB
    BasicCrawler["BasicCrawler[TContext, TStatisticsState]"]
    AdaptiveCrawler["AdaptivePlaywrightCrawler[<br/>TStaticCrawlingContext,<br/>TStaticParseResult,<br/>TStaticSelectResult]"]
    
    Context1["AdaptivePlaywrightCrawlingContext"]
    Stats1["AdaptivePlaywrightCrawlerStatisticState"]
    
    ParsedContext["ParsedHttpCrawlingContext[BeautifulSoup]"]
    BS["BeautifulSoup"]
    Tag["Tag"]
    
    BasicCrawler --> AdaptiveCrawler
    
    AdaptiveCrawler -.uses context.-> Context1
    AdaptiveCrawler -.uses statistics.-> Stats1
    
    AdaptiveCrawler -.type params for static parser.-> ParsedContext
    AdaptiveCrawler -.type params for static parser.-> BS
    AdaptiveCrawler -.type params for static parser.-> Tag
```

The type parameters `TStaticCrawlingContext`, `TStaticParseResult`, and `TStaticSelectResult` are bound by the static parser choice (BeautifulSoup or Parsel) at instantiation time.

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:78-81](), [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:49-52]()

## Factory Methods and Initialization

### Factory Method Pattern

The recommended way to create an `AdaptivePlaywrightCrawler` is through factory methods that specify the static parser:

| Factory Method | Static Parser | Parse Result Type | Select Result Type |
|---|---|---|---|
| `with_beautifulsoup_static_parser()` | `BeautifulSoupParser` | `BeautifulSoup` | `Tag` |
| `with_parsel_static_parser()` | `ParselParser` | `Selector` | `Selector` |

**Example Usage:**

```python
crawler = AdaptivePlaywrightCrawler.with_beautifulsoup_static_parser(
    max_requests_per_crawl=100,
    playwright_crawler_specific_kwargs={'browser_type': 'chromium'},
)
```

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:212-261]()

### Constructor Parameters

```mermaid
graph LR
    subgraph "Core Parameters"
        StaticParser["static_parser<br/>AbstractHttpParser"]
        Predictor["rendering_type_predictor<br/>RenderingTypePredictor"]
        ResultChecker["result_checker<br/>Callable[[RequestHandlerRunResult], bool]"]
        ResultComparator["result_comparator<br/>Callable[[Result, Result], bool]"]
    end
    
    subgraph "Sub-Crawler Specific"
        PWKwargs["playwright_crawler_specific_kwargs<br/>_PlaywrightCrawlerAdditionalOptions"]
    end
    
    subgraph "Shared Parameters"
        BasicOptions["**kwargs<br/>_BasicCrawlerOptions"]
        ConcurrencySettings["concurrency_settings<br/>ConcurrencySettings"]
        Statistics["statistics<br/>Statistics"]
    end
    
    StaticParser --> Constructor["__init__()"]
    Predictor --> Constructor
    ResultChecker --> Constructor
    ResultComparator --> Constructor
    PWKwargs --> Constructor
    BasicOptions --> Constructor
    ConcurrencySettings --> Constructor
    Statistics --> Constructor
```

The constructor accepts:
- **Core adaptive parameters**: static parser, rendering type predictor, result checker, result comparator
- **Sub-crawler configuration**: `playwright_crawler_specific_kwargs` for browser-specific settings like `browser_type`, `headless`, etc.
- **Shared parameters**: All `BasicCrawler` options apply to both sub-crawlers

**Default values:**
- `rendering_type_predictor`: `DefaultRenderingTypePredictor()` if not specified
- `result_checker`: Always returns `True` if not specified
- `result_comparator`: Uses `create_default_comparator(result_checker)` if not specified
- `concurrency_settings`: `ConcurrencySettings(desired_concurrency=1)` for browser-based crawlers

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:116-210]()

## Rendering Type Prediction System

```mermaid
graph TB
    Request["Request"]
    
    subgraph "Prediction Flow"
        Predict["RenderingTypePredictor.predict()"]
        Prediction["RenderingTypePrediction<br/>rendering_type: 'static' | 'client only'<br/>detection_probability_recommendation: float"]
        Random["random() < detection_probability"]
        
        Decision{{"Should Detect<br/>Rendering Type?"}}
        
        UseStatic["Use Predicted Type<br/>(static or client only)"]
        RunBoth["Run Both Crawlers<br/>for Detection"]
    end
    
    subgraph "Detection & Learning"
        CompareResults["Compare Results<br/>result_comparator()"]
        DetectedType["Detected Type<br/>(static or client only)"]
        Store["RenderingTypePredictor.store_result()"]
    end
    
    Request --> Predict
    Predict --> Prediction
    Prediction --> Random
    Random --> Decision
    
    Decision -->|False| UseStatic
    Decision -->|True| RunBoth
    
    RunBoth --> CompareResults
    CompareResults --> DetectedType
    DetectedType --> Store
```

### Rendering Type Predictor Interface

The `RenderingTypePredictor` interface defines two methods:

- **`predict(request: Request) -> RenderingTypePrediction`**: Determines which rendering type to use for a request [src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py:71-76]()
- **`store_result(request: Request, rendering_type: RenderingType)`**: Records the actual rendering type needed, enabling learning [src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py:78-85]()

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py:62-85]()

### DefaultRenderingTypePredictor

The `DefaultRenderingTypePredictor` is the default implementation of `RenderingTypePredictor`. It uses logistic regression to predict the rendering type based on URL patterns and labels. It also manages persistence of its model to a `KeyValueStore`.

**Initialization:**
- `detection_ratio`: A float between 0 and 1 that determines the desired ratio of rendering type detections. [src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py:131-132]()
- `persistence_enabled`: Whether to enable persistence of the trained model parameters for reuse. [src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py:135-136]()
- `persist_state_key`: Key in the key-value storage where the trained model parameters will be saved. [src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py:134-135]()

**Prediction Logic:**
- If the model has been fitted, it uses `LogisticRegression.predict_proba()` to get probabilities for 'static' and 'client only'. [src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py:186-187]()
- It calculates a `detection_probability_recommendation` based on the confidence of the prediction and a `detection_ratio`. [src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py:186-209]()
- For new labels or unreliable predictions, the `detection_probability_recommendation` is increased to encourage detection. [tests/unit/crawlers/_adaptive_playwright/test_predictor.py:45-87]()

**Learning and Persistence:**
- `store_result()`: Stores the actual rendering type for a request and retrains the logistic regression model. [src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py:211-249]()
- The model and its state are saved to a `KeyValueStore` if `persistence_enabled` is `True`. [tests/unit/crawlers/_adaptive_playwright/test_predictor.py:126-150]()

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py:115-278](), [tests/unit/crawlers/_adaptive_playwright/test_predictor.py:1-150]()

### Detection Probability

The `detection_probability_recommendation` field controls how often the crawler runs both sub-crawlers to verify its predictions:

- **0.0**: Never detect (always trust prediction)
- **1.0**: Always detect (run both crawlers for every request)
- **0.0 < x < 1.0**: Probabilistically detect (e.g., 0.1 means 10% of requests)

Detection is resource-intensive but improves prediction accuracy over time. The `DefaultRenderingTypePredictor` adjusts this probability based on confidence in its predictions.

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:359-394]()

### Rendering Type Values

```typescript
type RenderingType = 'static' | 'client only'
```

- **`'static'`**: Content is available in the initial HTTP response (no JavaScript execution needed)
- **`'client only'`**: Content requires JavaScript execution (browser-based crawling needed)

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_rendering_type_predictor.py:30](), Tests show these values in [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:111-151]()

## Result Checking and Comparison

### Result Checker

The `result_checker` validates whether a crawling result is acceptable:

```python
result_checker: Callable[[RequestHandlerRunResult], bool]
```

If the static crawler produces an invalid result (checker returns `False`), the adaptive crawler automatically falls back to browser-based crawling.

**Example:** Checking for minimum data items:
```python
def result_checker(result: RequestHandlerRunResult) -> bool:
    return len(result.pushed_data) >= 10

crawler = AdaptivePlaywrightCrawler.with_beautifulsoup_static_parser(
    result_checker=result_checker
)
```

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:368-379]()

### Result Comparator

The `result_comparator` determines if results from both sub-crawlers are equivalent:

```python
result_comparator: Callable[[RequestHandlerRunResult, RequestHandlerRunResult], bool]
```

During rendering type detection, if results are equivalent, the rendering type is detected as `'static'`. Otherwise, it's `'client only'`.

**Default comparator:** Created by `create_default_comparator(result_checker)`, which compares:
- Pushed data (deep equality)
- Enqueued requests (set equality on URLs)
- Key-value store operations

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:402-411](), [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:327-371]()

## Sub-Crawler Execution and Isolation

### _crawl_one Method

```mermaid
graph TB
    Context["BasicCrawlingContext"]
    State["State (Optional)<br/>dict[str, JsonSerializable]"]
    
    CreateResult["Create New<br/>RequestHandlerRunResult"]
    CreateContext["Create Isolated Context<br/>with new result"]
    
    PipelineFactory["_pipeline_call_factory()"]
    
    Static{{"rendering_type<br/>== 'static'?"}}
    
    StaticPipeline["_static_context_pipeline()"]
    PWPipeline["_pw_context_pipeline()"]
    
    Wrapper1["Wrap: from_static_pipeline<br/>_to_top_router()"]
    Wrapper2["Wrap: from_pw_pipeline<br/>_to_top_router()"]
    
    Router["Top-level Router"]
    
    Success["SubCrawlerRun<br/>(result=...)"]
    Error["SubCrawlerRun<br/>(exception=...)"]
    
    Context --> CreateResult
    State --> CreateContext
    CreateResult --> CreateContext
    CreateContext --> PipelineFactory
    
    PipelineFactory --> Static
    Static -->|Yes| StaticPipeline
    Static -->|No| PWPipeline
    
    StaticPipeline --> Wrapper1
    PWPipeline --> Wrapper2
    
    Wrapper1 --> Router
    Wrapper2 --> Router
    
    Router --> Success
    Router --> Error
```

The `_crawl_one` method executes a single request through a sub-crawler pipeline with full isolation:

1. **Result isolation**: Creates a new `RequestHandlerRunResult` instance [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:270]()
2. **Context isolation**: Creates a new context with isolated `add_requests`, `push_data`, and `use_state` [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:271-272]()
3. **State injection**: Optionally accepts a pre-defined state to ensure consistent conditions [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:268]()
4. **Exception handling**: Captures exceptions in `SubCrawlerRun.exception` instead of propagating [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:299-300]()
5. **Timeout enforcement**: Applies `request_handler_timeout` to the entire pipeline execution [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:296]()

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:263-316]()

### Pipeline Call Factory

The `_pipeline_call_factory` creates the appropriate pipeline call based on rendering type:

**For `'static'` rendering type:**
1. Uses `_static_context_pipeline` (from `AbstractHttpCrawler`) [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:327]()
2. Wraps context in `AdaptivePlaywrightCrawlingContext.from_parsed_http_crawling_context()` [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:328]()
3. Routes to top-level router [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:329]()

**For `'client only'` rendering type:**
1. Uses `_pw_context_pipeline` (from `PlaywrightCrawler`) [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:336]()
2. Wraps context in `AdaptivePlaywrightCrawlingContext.from_playwright_crawling_context()` [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:337]()
3. Routes to top-level router [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:338]()

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:318-346]()

### Request Handler Execution Flow

```mermaid
graph TB
    Start["_run_request_handler()"]
    
    Predict["rendering_type_predictor.predict()"]
    ShouldDetect{{"random() <<br/>detection_probability?"}}
    
    TrustPrediction["Trust Prediction"]
    PredictedStatic{{"predicted_type<br/>== 'static'?"}}
    
    RunStatic["Run Static Crawler"]
    CheckStatic["result_checker()"]
    StaticValid{{"Valid?"}}
    
    CommitStatic["Commit Static Result<br/>_context_result_map[context] = result"]
    
    SaveStateCopy["Save State Copy<br/>(for detection)"]
    RunPW["Run Browser Crawler"]
    PWError{{"Exception?"}}
    
    RunStaticDetection["Run Static Crawler<br/>(with saved state)"]
    Compare["result_comparator()"]
    Same{{"Results<br/>Same?"}}
    
    DetectedStatic["Detected: 'static'"]
    DetectedClient["Detected: 'client only'"]
    
    StoreResult["store_result()"]
    CommitPW["Commit PW Result"]
    
    TrackStatic["track_http_only_request_handler_runs()"]
    TrackPW["track_browser_request_handler_runs()"]
    TrackMisprediction["track_rendering_type_mispredictions()"]
    
    Start --> Predict
    Predict --> ShouldDetect
    
    ShouldDetect -->|No| TrustPrediction
    TrustPrediction --> PredictedStatic
    
    PredictedStatic -->|Yes| RunStatic
    RunStatic --> TrackStatic
    TrackStatic --> CheckStatic
    CheckStatic --> StaticValid
    
    StaticValid -->|Yes| CommitStatic
    StaticValid -->|No| TrackMisprediction
    TrackMisprediction --> RunPW
    
    PredictedStatic -->|No| RunPW
    ShouldDetect -->|Yes| SaveStateCopy
    SaveStateCopy --> RunPW
    
    RunPW --> TrackPW
    TrackPW --> PWError
    PWError -->|Yes| Raise["Raise Exception"]
    PWError -->|No| RunStaticDetection
    
    RunStaticDetection --> Compare
    Compare --> Same
    
    Same -->|Yes| DetectedStatic
    Same -->|No| DetectedClient
    
    DetectedStatic --> StoreResult
    DetectedClient --> StoreResult
    
    StoreResult --> CommitPW
    CommitStatic --> End["Return"]
    CommitPW --> End
    Raise --> End
```

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:348-413]()

## Context API

### AdaptivePlaywrightCrawlingContext

The context provides a unified interface that works for both static and browser crawling:

```mermaid
graph TB
    subgraph "Common Properties (Always Available)"
        Request["request: Request"]
        Session["session: Session | None"]
        ProxyInfo["proxy_info: ProxyInfo | None"]
        Log["log: logging.Logger"]
        ParsedContent["parsed_content: BeautifulSoup | Selector"]
    end
    
    subgraph "Common Methods (Always Available)"
        PushData["push_data()"]
        AddRequests["add_requests()"]
        EnqueueLinks["enqueue_links()"]
        GetKVS["get_key_value_store()"]
        UseState["use_state()"]
        SendRequest["send_request()"]
    end
    
    subgraph "Browser-Specific (Raises AdaptiveContextError if static)"
        Page["page: PlaywrightPage"]
        InfiniteScroll["infinite_scroll()"]
        QuerySelector["query_selector_one()"]
    end
    
    Context["AdaptivePlaywrightCrawlingContext"]
    
    Context --> Request
    Context --> Session
    Context --> ProxyInfo
    Context --> Log
    Context --> ParsedContent
    
    Context --> PushData
    Context --> AddRequests
    Context --> EnqueueLinks
    Context --> GetKVS
    Context --> UseState
    Context --> SendRequest
    
    Context -.may raise.-> Page
    Context -.may raise.-> InfiniteScroll
    Context -.may raise.-> QuerySelector
```

**Key characteristics:**

1. **Dual-mode access**: Properties work differently based on crawling mode
2. **`parsed_content`**: Always available, parsed from HTTP response or page content
3. **Browser-specific features**: Accessing `page`, `infinite_scroll()`, or browser-specific selectors raises `AdaptiveContextError` when in static mode
4. **Unified API**: User code can be written once and work in both modes (with appropriate error handling)

**Sources:** [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:174-197]() show context usage patterns

### AdaptivePlaywrightPreNavCrawlingContext

Pre-navigation hooks receive a similar context with the same dual-mode behavior:

- Available in both static and browser mode
- Accessing `page` in static mode raises `AdaptiveContextError`
- Modifications to `request.user_data` persist to the request handler

**Sources:** [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:239-268]()

### Error Handling Pattern

```python
@crawler.router.default_handler
async def handler(context: AdaptivePlaywrightCrawlingContext) -> None:
    try:
        # Browser-specific operations
        await context.page.wait_for_selector('h2')
        h2_text = await context.page.locator('h2').text_content()
    except AdaptiveContextError:
        # Fallback for static mode
        h2 = context.parsed_content.find('h2')
        h2_text = h2.text if h2 else None
    
    # Common operations work in both modes
    await context.push_data({'h2': h2_text})
```

**Sources:** [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:174-204]()

## Pre-Navigation Hooks

```mermaid
graph TB
    subgraph "Hook Registration"
        Decorator["@crawler.pre_navigation_hook()"]
        DecoratorPW["@crawler.pre_navigation_hook(playwright_only=True)"]
        
        CommonHook["Hook Function"]
        PWOnlyHook["PW-Only Hook Function"]
    end
    
    subgraph "Hook Storage"
        CommonList["_pre_navigation_hooks: list"]
        PWOnlyList["_pre_navigation_hooks_pw_only: list"]
    end
    
    subgraph "Static Sub-Crawler"
        StaticWrapper["adaptive_pre_navigation_hook_static()"]
        StaticPipeline["Static Pipeline"]
    end
    
    subgraph "PW Sub-Crawler"
        PWWrapper["adaptive_pre_navigation_hook_pw()"]
        PWPipeline["PW Pipeline"]
    end
    
    Decorator --> CommonHook
    DecoratorPW --> PWOnlyHook
    
    CommonHook --> CommonList
    PWOnlyHook --> PWOnlyList
    
    CommonList --> StaticWrapper
    CommonList --> PWWrapper
    PWOnlyList --> PWWrapper
    
    StaticWrapper --> StaticPipeline
    PWWrapper --> PWPipeline
```

### Hook Registration

The `pre_navigation_hook` decorator accepts an optional `playwright_only` parameter:

```python
@crawler.pre_navigation_hook
async def common_hook(context: AdaptivePlaywrightPreNavCrawlingContext) -> None:
    # Runs for both static and browser crawling
    context.log.debug('Common pre-navigation hook')

@crawler.pre_navigation_hook(playwright_only=True)
async def browser_hook(context: AdaptivePlaywrightPreNavCrawlingContext) -> None:
    # Runs only for browser crawling
    # Can safely access context.page without AdaptiveContextError
    context.log.debug('Browser-only pre-navigation hook')
```

### Hook Execution

- **Common hooks**: Executed by both sub-crawlers, wrapped in `AdaptivePlaywrightPreNavCrawlingContext` [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:420-421]()
- **Playwright-only hooks**: Executed only by the browser sub-crawler [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:422-423]()
- **Context modifications**: Changes to `request.user_data` in hooks persist to request handlers [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:270-301]()

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:415-438](), [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:270-301]()

## Statistics Tracking

### AdaptivePlaywrightCrawlerStatisticState

Extends `StatisticsState` with adaptive-specific metrics:

```mermaid
graph LR
    subgraph "Base Statistics"
        RequestsFinished["requests_finished"]
        RequestsFailed["requests_failed"]
        RequestsTotal["requests_total"]
    end
    
    subgraph "Adaptive-Specific Statistics"
        HTTPOnly["http_only_request_handler_runs"]
        Browser["browser_request_handler_runs"]
        Mispredictions["rendering_type_mispredictions"]
    end
    
    Stats["AdaptivePlaywrightCrawlerStatisticState"]
    
    Stats --> RequestsFinished
    Stats --> RequestsFailed
    Stats --> RequestsTotal
    Stats --> HTTPOnly
    Stats --> Browser
    Stats --> Mispredictions
```

**Tracking methods:**

- `track_http_only_request_handler_runs()`: Increments when static crawler processes a request [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler_statistics.py:24]()
- `track_browser_request_handler_runs()`: Increments when browser crawler processes a request [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler_statistics.py:24]()
- `track_rendering_type_mispredictions()`: Increments when predicted `'static'` type produces invalid results [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler_statistics.py:24]()

**Important:** Despite potentially running both sub-crawlers, the adaptive crawler counts this as a single request in `requests_finished` and `requests_failed`.

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:440-447](), [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler_statistics.py:1-24](), [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:403-428]()

## State Isolation and Persistence

### Use State Behavior

The adaptive crawler implements special handling for `context.use_state()` to ensure isolation:

1. **During rendering type detection:**
   - Takes a snapshot of global state before browser crawl [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:383]()
   - Browser crawl can modify state normally
   - Static crawl (for detection) uses the snapshot copy [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:384]()
   - Static crawl modifications are discarded

2. **During normal execution:**
   - Only the selected crawler's state modifications persist
   - State changes in the non-selected crawler are discarded

**Example from tests:**

```python
# Request handler incremented state counter
state = await context.use_state()  # {'counter': 0}
state['counter'] += 1

# After crawler run:
# - Request handler was called twice (once per sub-crawler)
# - Counter is 1 (only one sub-crawler's modification persisted)
```

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:383-393](), [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:373-401]()

## Sub-Crawler Configuration

### Non-Persistent Statistics

Sub-crawlers use `_NonPersistentStatistics`, a lightweight statistics object that:
- Doesn't persist to storage [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:69-70]()
- Doesn't emit events
- Avoids double-counting requests in the parent crawler's statistics

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:54-75]()

### Logger Configuration

Sub-crawlers use separate loggers with elevated log levels (ERROR) to reduce noise:
- `Subcrawler_static`: Logs from static HTTP crawler
- `Subcrawler_playwright`: Logs from browser crawler

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:160-166]()

### Shared Resources

Sub-crawlers share these resources with the parent crawler:
- Request queue
- Dataset
- Key-value stores
- Session pool
- Proxy configuration
- Event manager

**Sources:** Constructor passes `**kwargs` to both sub-crawlers at [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:162-179]()

## Complete Usage Example

```python
from crawlee.crawlers import (
    AdaptivePlaywrightCrawler,
    AdaptivePlaywrightCrawlingContext,
)
from crawlee.crawlers._adaptive_playwright import AdaptiveContextError

# Create crawler with BeautifulSoup parser
crawler = AdaptivePlaywrightCrawler.with_beautifulsoup_static_parser(
    max_requests_per_crawl=100,
    playwright_crawler_specific_kwargs={
        'browser_type': 'chromium',
        'headless': True,
    },
)

# Register handler that works in both modes
@crawler.router.default_handler
async def handler(context: AdaptivePlaywrightCrawlingContext) -> None:
    # Common operations (always available)
    context.log.info(f'Crawling: {context.request.url}')
    
    # Parse with BeautifulSoup (always available)
    title = context.parsed_content.find('title')
    
    # Browser-specific operations (with fallback)
    try:
        # This works only when browser crawling is used
        h2_element = await context.query_selector_one('h2', timeout=5000)
        h2_text = await h2_element.text_content() if h2_element else None
    except AdaptiveContextError:
        # Fallback for static crawling
        h2 = context.parsed_content.find('h2')
        h2_text = h2.text if h2 else None
    
    # Save data (works in both modes)
    await context.push_data({
        'url': context.request.url,
        'title': title.text if title else None,
        'h2': h2_text,
    })
    
    # Enqueue links (works in both modes)
    await context.enqueue_links()

# Register pre-navigation hook
@crawler.pre_navigation_hook
async def common_pre_nav(context) -> None:
    # Runs for both static and browser crawling
    context.log.debug('Pre-navigation hook')

# Register browser-only hook
@crawler.pre_navigation_hook(playwright_only=True)
async def browser_pre_nav(context) -> None:
    # Runs only when browser crawling is used
    # Can safely access context.page
    await context.page.set_viewport_size({'width': 1920, 'height': 1080})

# Run the crawler
await crawler.run(['https://example.com'])

# Access adaptive statistics
stats = crawler.statistics.state
print(f'Static requests: {stats.http_only_request_handler_runs}')
print(f'Browser requests: {stats.browser_request_handler_runs}')
print(f'Mispredictions: {stats.rendering_type_mispredictions}')
```

**Sources:** [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:88-113](), [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:153-204]()

---

# Page: Specialized Crawlers and Extensions

# Specialized Crawlers and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/code_examples/running_in_web_server/crawler.py](docs/guides/code_examples/running_in_web_server/crawler.py)
- [docs/guides/extending_crawlee.mdx](docs/guides/extending_crawlee.mdx)
- [src/crawlee/_utils/time.py](src/crawlee/_utils/time.py)
- [src/crawlee/_utils/try_import.py](src/crawlee/_utils/try_import.py)
- [src/crawlee/browsers/_browser_controller.py](src/crawlee/browsers/_browser_controller.py)
- [src/crawlee/browsers/_stagehand_browser_plugin.py](src/crawlee/browsers/_stagehand_browser_plugin.py)
- [src/crawlee/crawlers/_pydantic_ai/_direct_extractor.py](src/crawlee/crawlers/_pydantic_ai/_direct_extractor.py)
- [src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py](src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py)
- [src/crawlee/storage_clients/_redis/_client_mixin.py](src/crawlee/storage_clients/_redis/_client_mixin.py)
- [tests/unit/_utils/test_try_import.py](tests/unit/_utils/test_try_import.py)
- [tests/unit/browsers/test_stagehand_browser_controller.py](tests/unit/browsers/test_stagehand_browser_controller.py)
- [tests/unit/browsers/test_stagehand_browser_plugin.py](tests/unit/browsers/test_stagehand_browser_plugin.py)

</details>



This page details specialized crawlers and extension points within Crawlee-Python. It covers the Stagehand crawler, Pydantic-AI extractors, and the FileDownload crawler. Additionally, it explains how to extend Crawlee by creating custom crawlers and parsers, providing insights into the underlying architecture and implementation.

## Stagehand Crawler

The `StagehandCrawler` is a specialized crawler designed to integrate with the Stagehand AI-powered browser automation service. It extends `PlaywrightCrawler` to leverage Stagehand's capabilities for browser control and data extraction.

The core of the Stagehand integration lies in the `StagehandBrowserPlugin` [src/crawlee/browsers/_stagehand_browser_plugin.py:30-212]() and `StagehandBrowserController` [src/crawlee/browsers/_stagehand_browser_controller.py:58-299]().

### StagehandBrowserPlugin

The `StagehandBrowserPlugin` [src/crawlee/browsers/_stagehand_browser_plugin.py:30-212]() acts as a factory for `StagehandBrowserController` instances and manages the lifecycle of the `AsyncStagehand` REST client and the Playwright context. It supports running browsers locally or in the Browserbase cloud, depending on the `StagehandOptions` [src/crawlee/browsers/_stagehand_types.py:10-24]() configuration.

Key aspects of `StagehandBrowserPlugin` [src/crawlee/browsers/_stagehand_browser_plugin.py:30-212]():
*   **Initialization** [src/crawlee/browsers/_stagehand_browser_plugin.py:55-117](): Configures Stagehand based on `StagehandOptions` [src/crawlee/browsers/_stagehand_types.py:10-24]() and Playwright launch/context options. It merges `browser_launch_options` and `browser_new_context_options` into a single set of options for Stagehand's `BrowserLaunchOptions`.
*   **Environment Configuration** [src/crawlee/browsers/_stagehand_browser_plugin.py:75-117](): Determines whether to use a local Stagehand server or Browserbase based on `stagehand_options.env`. It sets up `AsyncStagehand` parameters accordingly, including API keys and project IDs.
*   **Browser Type** [src/crawlee/browsers/_stagehand_browser_plugin.py:125-126](): Always returns `'chromium'` as Stagehand connects via CDP, which is primarily supported by Chromium.
*   **`new_browser()`** [src/crawlee/browsers/_stagehand_browser_plugin.py:190-196](): Creates and returns a new `StagehandBrowserController` instance. This method ensures that the `AsyncStagehand` client is initialized and active before creating a controller.

### StagehandBrowserController

The `StagehandBrowserController` [src/crawlee/browsers/_stagehand_browser_controller.py:58-299]() manages a single Stagehand browser session and its associated Playwright pages. It implements the `BrowserController` [src/crawlee/browsers/_browser_controller.py:20-102]() interface.

Key aspects of `StagehandBrowserController` [src/crawlee/browsers/_stagehand_browser_controller.py:58-299]():
*   **Session Management** [src/crawlee/browsers/_stagehand_browser_controller.py:100-110](): It maintains a single `AsyncSession` from Stagehand. Multiple Playwright pages can be opened within this single session.
*   **Page Creation** [src/crawlee/browsers/_stagehand_browser_controller.py:112-149](): The `new_page()` method connects to the Stagehand session via CDP and creates a new Playwright page. It handles the initial connection to Stagehand if no session is active.
*   **Capacity Management** [src/crawlee/browsers/_stagehand_browser_controller.py:80-81](): Tracks the number of open pages and enforces `max_open_pages_per_browser` [src/crawlee/browsers/_stagehand_browser_plugin.py:54]() to ensure efficient resource utilization.
*   **Lifecycle** [src/crawlee/browsers/_stagehand_browser_controller.py:151-169](): Manages the browser connection state and provides methods to close the browser and its session.

```mermaid
classDiagram
    direction LR
    class StagehandCrawler {
        +StagehandCrawlingContext
    }
    class PlaywrightCrawler {
        +PlaywrightCrawlingContext
    }
    class StagehandBrowserPlugin {
        +init()
        +new_browser(): StagehandBrowserController
    }
    class StagehandBrowserController {
        -AsyncStagehand _stagehand_client
        -AsyncSession _stagehand_session
        +new_page(): Page
        +close()
    }
    class BrowserPlugin {
        <<interface>>
        +new_browser()
    }
    class BrowserController {
        <<interface>>
        +new_page()
        +close()
    }
    class AsyncStagehand {
        +sessions.start()
    }
    class AsyncSession {
        +data.cdp_url
        +end()
    }
    class Playwright {
        +chromium.connect_over_cdp()
    }
    class Page

    StagehandCrawler --|> PlaywrightCrawler
    PlaywrightCrawler --> StagehandBrowserPlugin : uses
    StagehandBrowserPlugin --|> BrowserPlugin
    StagehandBrowserPlugin --> StagehandBrowserController : creates
    StagehandBrowserController --|> BrowserController
    StagehandBrowserController --> AsyncStagehand : manages
    StagehandBrowserController --> Playwright : connects via CDP
    AsyncStagehand --> AsyncSession : starts
    StagehandBrowserController --> AsyncSession : uses
    StagehandBrowserController --> Page : creates
```
**Diagram 1: Stagehand Crawler Architecture**
Sources: [docs/guides/extending_crawlee.mdx:46-47](), [src/crawlee/browsers/_stagehand_browser_plugin.py:30-212](), [src/crawlee/browsers/_stagehand_browser_controller.py:58-299](), [src/crawlee/browsers/_browser_plugin.py](), [src/crawlee/browsers/_browser_controller.py:20-102]()

## Pydantic-AI Extractors

Crawlee integrates with `pydantic-ai` to provide powerful, AI-driven data extraction capabilities. There are two main types of Pydantic-AI extractors: `PydanticAiDirectExtractor` and `PydanticAiSelectorExtractor`. Both leverage large language models (LLMs) to extract structured data from HTML content based on a Pydantic schema.

### PydanticAiDirectExtractor

The `PydanticAiDirectExtractor` [src/crawlee/crawlers/_pydantic_ai/_direct_extractor.py:28-148]() is the simplest Pydantic-AI extractor. It directly sends distilled HTML content to an LLM and asks it to return data conforming to a specified Pydantic schema.

*   **Initialization** [src/crawlee/crawlers/_pydantic_ai/_direct_extractor.py:59-85](): Takes an LLM `model` (e.g., `'openai:gpt-5.4-nano'`), an optional `distiller` (defaults to `PydanticAiCleanHtmlDistiller` [src/crawlee/crawlers/_pydantic_ai/_clean_html_distiller.py]()), `instructions`, `retries` for schema validation, and `usage_limits`.
*   **`extract()` Method** [src/crawlee/crawlers/_pydantic_ai/_direct_extractor.py:87-110]():
    *   Accepts raw HTML or a Parsel `Selector` as `content`.
    *   Optionally `scope`s the extraction to a specific part of the HTML using a CSS selector.
    *   Calls `_run()` [src/crawlee/crawlers/_pydantic_ai/_direct_extractor.py:112-148]() to perform the actual extraction.
*   **`_run()` Method** [src/crawlee/crawlers/_pydantic_ai/_direct_extractor.py:112-148]():
    *   Distills the HTML using the configured `distiller` to create a compact representation.
    *   Creates a `pydantic_ai.Agent` [src/crawlee/crawlers/_pydantic_ai/_direct_extractor.py:119]() with the specified `model`, `output_type` (the Pydantic schema), and `instructions`.
    *   Constructs a prompt that explicitly asks the LLM to extract fields defined in the schema.
    *   Executes the agent's `run()` method, handling retries for invalid output and tracking token usage.

### PydanticAiSelectorExtractor

The `PydanticAiSelectorExtractor` [src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py:45-726]() is more advanced. It learns CSS selectors from example HTML and then uses these selectors to extract data from similar pages. This approach can be more cost-effective for large-scale crawls as the LLM is primarily used for learning selectors, not for every extraction.

*   **Selector Learning** [src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py:300-320](): The extractor uses an LLM to generate a `SelectorMap` [src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py:64-71]() (a tree of CSS selectors) based on example HTML and the target Pydantic schema.
*   **Caching** [src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py:74-82](): Learned selectors are cached in a `SelectorCacheState` [src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py:74-82]() to avoid re-learning for similar pages. The cache key is a digest of `(schema, scope, cache_tag)`.
*   **Extraction Process** [src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py:322-342]():
    1.  It first attempts to apply cached selectors.
    2.  If no suitable selectors are found or if extraction fails, it falls back to LLM-driven selector learning.
    3.  Once selectors are available, it uses Parsel to apply them to the HTML content and extract the data.
*   **Field Classification** [src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py:146-179](): The `_classify_field()` [src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py:146-179]() helper function determines the type of each field in the Pydantic schema (e.g., `LEAF`, `LIST_MODEL`, `NESTED_MODEL`) to guide selector generation.

```mermaid
graph TD
    subgraph "Pydantic-AI Extractors"
        A[PydanticAiDirectExtractor] --> B{HTML Content}
        B --> C[Distill HTML]
        C --> D[LLM (pydantic-ai.Agent)]
        D -- "Extract data based on schema" --> E[Pydantic Schema (TSchema)]
        E --> F[Validated Output]

        G[PydanticAiSelectorExtractor] --> H{HTML Content}
        H --> I{Cache Lookup (schema, scope, cache_tag)}
        I -- "Cache Hit" --> J[Apply Cached Selectors]
        I -- "Cache Miss" --> K[LLM (pydantic-ai.Agent) for Selector Learning]
        K -- "Generate SelectorMap" --> L[Cache SelectorMap]
        L --> J
        J --> M[Parsel Selector Application]
        M --> E
        E --> F
    end

    subgraph "Helper Functions"
        N[_unwrap_optional]
        O[_is_union]
        P[_is_nullable]
        Q[_field_is_optional]
        R[_classify_field]
        S[_schema_shape]
    end

    G --> N
    G --> O
    G --> P
    G --> Q
    G --> R
    G --> S
```
**Diagram 2: Pydantic-AI Extractor Data Flow**
Sources: [src/crawlee/crawlers/_pydantic_ai/_direct_extractor.py:28-148](), [src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py:45-726]()

## FileDownloadCrawler

The `FileDownloadCrawler` is a specialized HTTP-based crawler designed for efficiently downloading files. It extends `HttpCrawler` and overrides its default request handling to directly save the response content to a file.

While not explicitly shown in the provided code snippets, the `FileDownloadCrawler` would typically:
1.  **Extend `HttpCrawler`**: Inherit the core HTTP fetching and request management capabilities.
2.  **Custom Request Handler**: Implement a custom `request_handler` that, instead of parsing HTML, directly writes the `HttpResponse.body` to a file.
3.  **File Naming**: Determine a suitable file name and path, potentially using information from the `Request` object (e.g., `request.url`, `request.user_data`) or `HttpResponse` headers (e.g., `Content-Disposition`).
4.  **Error Handling**: Manage potential errors during download, such as network issues or insufficient disk space.

This crawler is useful for scenarios where the primary goal is to acquire binary assets (images, PDFs, archives) rather than extract structured data from web pages.

## Extending Crawlee with Custom Crawlers and Parsers

Crawlee is designed with extensibility in mind, allowing users to plug in custom implementations for various components. The `docs/guides/extending_crawlee.mdx` [docs/guides/extending_crawlee.mdx:1-191]() guide outlines the main extension points.

### Custom Crawlers

To create a custom crawler, you typically extend one of the existing base crawler classes:

*   **`BasicCrawler`**: This is the foundational crawler class [docs/guides/extending_crawlee.mdx:30](). Extend it when you need to implement a completely custom fetching and processing logic that doesn't fit the HTTP or browser paradigms. It provides the core orchestration for request queuing, concurrency, and error handling.
*   **`AbstractHttpCrawler`**: For HTTP-based crawling, this class [docs/guides/extending_crawlee.mdx:35]() provides the fetch-and-parse layer. You would extend it to integrate a new HTTP client or a custom parser for a specific content type.
*   **`PlaywrightCrawler`**: When dealing with browser automation, `PlaywrightCrawler` [docs/guides/extending_crawlee.mdx:42]() is the base. Extend it if you need crawler-level browser behavior modifications or a different handler context. The `StagehandCrawler` is an example of extending `PlaywrightCrawler`.

**Example: Custom HTTP Crawler (Conceptual)**

```python
# my_custom_crawler.py
from crawlee.crawlers import AbstractHttpCrawler, AbstractHttpParser, HttpCrawlingContext
from crawlee.http_clients import HttpClient
from crawlee.requests import Request, HttpResponse

class MyCustomParser(AbstractHttpParser):
    async def parse(self, response: HttpResponse) -> dict:
        # Implement custom parsing logic here
        return {'status_code': response.status_code, 'content_length': len(response.body)}

    # Implement other AbstractHttpParser methods as needed

class MyCustomHttpClient(HttpClient):
    async def crawl(self, request: Request) -> HttpResponse:
        # Implement custom HTTP fetching logic
        # e.g., using a specific library or handling authentication
        pass
    # Implement other HttpClient methods

class MyCustomCrawler(AbstractHttpCrawler[MyCustomParser, HttpCrawlingContext]):
    def __init__(self, **kwargs):
        super().__init__(
            parser=MyCustomParser(),
            http_client=MyCustomHttpClient(),
            **kwargs
        )

    async def run(self, start_requests: list[Request]) -> None:
        # Custom run logic if needed, otherwise rely on base implementation
        await super().run(start_requests)

# Usage
async def main():
    crawler = MyCustomCrawler()
    await crawler.run([Request(url='http://example.com')])

```
Sources: [docs/guides/extending_crawlee.mdx:112-125]()

### Custom Parsers

Custom parsers are used with HTTP-based crawlers to process `HttpResponse` objects into a usable format for your request handlers. You implement the `AbstractHttpParser` [docs/guides/extending_crawlee.mdx:38]() interface.

The `AbstractHttpParser` [docs/guides/extending_crawlee.mdx:38]() contract defines:
*   `parse()`: Converts an `HttpResponse` into your desired parsed type.
*   `parse_text()`: Converts a string (e.g., HTML content) into your desired parsed type.
*   `select()` and `is_matching_selector()`: For applying selectors to the parsed content.
*   `find_links()`: Extracts URLs for link enqueuing.

**Example: Custom Parser for JSON (Conceptual)**

```python
# my_json_parser.py
import json
from typing import Any

from crawlee.crawlers import AbstractHttpParser
from crawlee.requests import HttpResponse

class MyJsonParser(AbstractHttpParser):
    async def parse(self, response: HttpResponse) -> dict[str, Any]:
        """Parses the HTTP response body as JSON."""
        return json.loads(response.body.decode('utf-8'))

    async def parse_text(self, text: str) -> dict[str, Any]:
        """Parses a string as JSON."""
        return json.loads(text)

    async def select(self, content: dict[str, Any], selector: str) -> list[Any]:
        # Implement custom selection logic for JSON, e.g., using JMESPath or similar
        # For simplicity, this example just returns the whole content if selector is empty
        if not selector:
            return [content]
        # More complex JSON path selection would go here
        return []

    async def is_matching_selector(self, content: dict[str, Any], selector: str) -> bool:
        # Implement logic to check if a selector matches in JSON
        return False

    async def find_links(self, content: dict[str, Any], base_url: str) -> list[str]:
        # Implement logic to find URLs within JSON content
        return []

```
Sources: [docs/guides/extending_crawlee.mdx:112-125]()

### Extension Points Diagram

```mermaid
classDiagram
    direction LR
    class BasicCrawler {
        <<extension point>>
    }
    class AbstractHttpCrawler {
        <<extension point>>
    }
    class AbstractHttpParser {
        <<extension point>>
        +parse()
        +parse_text()
        +select()
        +is_matching_selector()
        +find_links()
    }
    class PlaywrightCrawler {
        <<extension point>>
    }
    class HttpClient {
        <<extension point>>
        +crawl()
        +send_request()
        +stream()
        +cleanup()
    }
    class BrowserPlugin {
        <<extension point>>
        +new_browser()
    }
    class BrowserController {
        <<extension point>>
        +new_page()
        +close()
    }

    BasicCrawler <|-- AbstractHttpCrawler
    BasicCrawler <|-- PlaywrightCrawler
    AbstractHttpCrawler --> AbstractHttpParser : "uses parser"
    BasicCrawler --> HttpClient : "uses HTTP client"
    PlaywrightCrawler --> BrowserPlugin : "uses browser plugin"
    BrowserPlugin --> BrowserController : "creates controller"

    subgraph "Your Custom Implementations"
        class MyCustomCrawler {
            +run()
        }
        class MyCustomParser {
            +parse()
        }
        class MyCustomHttpClient {
            +crawl()
        }
        class MyCustomBrowserPlugin {
            +new_browser()
        }
        class MyCustomBrowserController {
            +new_page()
        }
    end

    MyCustomCrawler --|> BasicCrawler
    MyCustomParser --|> AbstractHttpParser
    MyCustomHttpClient --|> HttpClient
    MyCustomBrowserPlugin --|> BrowserPlugin
    MyCustomBrowserController --|> BrowserController
```
**Diagram 3: Crawlee Extension Points**
Sources: [docs/guides/extending_crawlee.mdx:112-150]()

## Lazy Imports with `try_import`

Crawlee uses a lazy import mechanism, primarily through the `try_import` [src/crawlee/_utils/try_import.py:15-44]() context manager, to manage optional dependencies. This allows users to install only the necessary extras (e.g., `crawlee[parsel]`, `crawlee[stagehand]`) without bloating the base installation.

The `try_import` [src/crawlee/_utils/try_import.py:15-44]() context manager works as follows:
1.  It attempts to `yield` to the wrapped code block.
2.  If an `ImportError` occurs (specifically `ModuleNotFoundError`), it catches the exception.
3.  Instead of letting the error propagate, it replaces the specified `symbol_names` in the target `module_name` with `FailedImport` [src/crawlee/_utils/try_import.py:60-65]() objects.
4.  The `FailedImport` [src/crawlee/_utils/try_import.py:60-65]() object stores the original error message, optionally enhanced with an installation hint (`_get_install_hint` [src/crawlee/_utils/try_import.py:46-52]()) if `extra_name` is provided.
5.  Later, if code attempts to access one of these `FailedImport` [src/crawlee/_utils/try_import.py:60-65]() placeholders, an `ImportError` is raised with the stored message by the `ImportWrapper` [src/crawlee/_utils/try_import.py:68-77]() class, which is installed via `install_import_hook` [src/crawlee/_utils/try_import.py:55-56]().

This mechanism ensures that:
*   Crawlee can be installed with a minimal set of dependencies.
*   Users receive clear, actionable error messages when they try to use a feature that requires an uninstalled optional dependency.

```mermaid
graph TD
    A[Code attempts to import optional dependency] --> B{try_import context manager}
    B -- "Successful import" --> C[Original symbol is available]
    B -- "ModuleNotFoundError" --> D[Replace symbol with FailedImport object]
    D -- "Store error message + install hint" --> E[FailedImport object in module's namespace]
    E --> F{Code attempts to access FailedImport symbol}
    F -- "Access triggers" --> G[ImportWrapper.__getattribute__]
    G -- "Raises ImportError" --> H[Error message with install hint]
```
**Diagram 4: Lazy Import Mechanism with `try_import`**
Sources: [src/crawlee/_utils/try_import.py:15-44](), [src/crawlee/_utils/try_import.py:60-65](), [src/crawlee/_utils/try_import.py:46-52](), [src/crawlee/_utils/try_import.py:68-77](), [src/crawlee/_utils/try_import.py:55-56]()

Sources: [src/crawlee/_utils/try_import.py:1-77](), [tests/unit/_utils/test_try_import.py:1-80](), [src/crawlee/browsers/_browser_controller.py:1-102](), [src/crawlee/browsers/_stagehand_browser_controller.py:1-299](), [tests/unit/browsers/test_stagehand_browser_controller.py:1-211](), [src/crawlee/browsers/_stagehand_browser_plugin.py:1-212](), [tests/unit/browsers/test_stagehand_browser_plugin.py:1-168](), [src/crawlee/crawlers/_pydantic_ai/_direct_extractor.py:1-148](), [src/crawlee/crawlers/_pydantic_ai/_selector_extractor.py:1-184](), [docs/guides/extending_crawlee.mdx:1-150]()

---

# Page: Browser Management

# Browser Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/browsers/_browser_pool.py](src/crawlee/browsers/_browser_pool.py)
- [src/crawlee/browsers/_playwright_browser_controller.py](src/crawlee/browsers/_playwright_browser_controller.py)
- [src/crawlee/browsers/_playwright_browser_plugin.py](src/crawlee/browsers/_playwright_browser_plugin.py)
- [src/crawlee/fingerprint_suite/_consts.py](src/crawlee/fingerprint_suite/_consts.py)
- [src/crawlee/fingerprint_suite/_header_generator.py](src/crawlee/fingerprint_suite/_header_generator.py)
- [tests/unit/browsers/test_browser_pool.py](tests/unit/browsers/test_browser_pool.py)
- [tests/unit/browsers/test_playwright_browser_controller.py](tests/unit/browsers/test_playwright_browser_controller.py)
- [tests/unit/browsers/test_playwright_browser_plugin.py](tests/unit/browsers/test_playwright_browser_plugin.py)
- [tests/unit/fingerprint_suite/test_header_generator.py](tests/unit/fingerprint_suite/test_header_generator.py)

</details>



This document covers Crawlee's browser automation infrastructure, including browser pools, plugins, controllers, and lifecycle management. The browser management system provides a unified interface for automating browsers using Playwright, with features like page pooling, fingerprinting, and resource management.

For information about browser-based crawlers that use this infrastructure, see [PlaywrightCrawler](#5.3). For details about fingerprinting and stealth techniques, see [Fingerprinting System](#6.2).

## Architecture Overview

The browser management system is built around a layered architecture that abstracts browser automation libraries through plugins and controllers.

**Browser Management Architecture**

```mermaid
graph TB
    subgraph "Browser Pool Layer"
        BP["BrowserPool"]
    end
    
    subgraph "Plugin Layer" 
        PBP["PlaywrightBrowserPlugin"]
        BP_ABS["BrowserPlugin (Abstract)"]
    end
    
    subgraph "Controller Layer"
        PBC["PlaywrightBrowserController"] 
        BC_ABS["BrowserController (Abstract)"]
    end
    
    subgraph "Browser Layer"
        PWB["Playwright Browser"]
        PBC_BROWSER["PlaywrightPersistentBrowser"]
        BC_CTX["BrowserContext"]
        PW_PAGE["Page"]
    end
    
    subgraph "Support Layer"
        CP["CrawleePage"]
        FG["FingerprintGenerator"]
        HG["HeaderGenerator"]
    end
    
    BP --> PBP
    PBP --> BP_ABS
    PBP --> PBC
    PBC --> BC_ABS
    PBC --> PWB
    PBC --> PBC_BROWSER
    PWB --> BC_CTX
    BC_CTX --> PW_PAGE
    PW_PAGE --> CP
    PBC --> FG
    PBC --> HG
    
    style BP fill:#e1f5fe
    style PBP fill:#f3e5f5
    style PBC fill:#fff3e0
```

Sources: [src/crawlee/browsers/_browser_pool.py:34-357](), [src/crawlee/browsers/_playwright_browser_plugin.py:32-184](), [src/crawlee/browsers/_playwright_browser_controller.py:31-249](), [src/crawlee/browsers/_browser_plugin.py:19-91](), [src/crawlee/browsers/_browser_controller.py:21-98]()

## BrowserPool

The `BrowserPool` class is the main orchestrator for browser management, handling browser lifecycle, page allocation, and resource cleanup. For details, see [BrowserPool and Controllers](#6.1).

**BrowserPool Lifecycle and States**

```mermaid
stateDiagram-v2
    [*] --> Inactive
    
    Inactive --> Active : __aenter__()
    Active --> Inactive : __aexit__()
    
    state Active {
        [*] --> ActiveBrowser
        ActiveBrowser --> InactiveBrowser : retire_browser()
        InactiveBrowser --> Closed : _close_inactive_browsers()
        ActiveBrowser --> Closed : close(force=True)
        
        state ActiveBrowser {
            [*] --> HasCapacity
            HasCapacity --> AtLimit : pages >= max_open_pages_per_browser
            AtLimit --> HasCapacity : page.close()
        }
    }
```

### Key Features

The `BrowserPool` provides several core capabilities:

| Feature | Description | Configuration |
|---------|-------------|---------------|
| **Plugin Management** | Supports multiple browser plugins with round-robin allocation | `plugins` parameter |
| **Browser Retirement** | Automatically retires browsers after page count threshold | `retire_browser_after_page_count` |
| **Inactive Browser Cleanup** | Closes idle browsers after inactivity period | `browser_inactive_threshold`, `close_inactive_browsers_interval` |
| **Operation Timeouts** | Prevents hanging on browser operations | `operation_timeout` |

### Configuration Options

The `BrowserPool` constructor accepts several timing and capacity parameters:

```python
BrowserPool(
    plugins=[PlaywrightBrowserPlugin()],
    operation_timeout=timedelta(seconds=15),
    browser_inactive_threshold=timedelta(seconds=10), 
    retire_browser_after_page_count=100
)
```

The pool maintains browsers in three states tracked by internal lists: `_active_browsers`, `_inactive_browsers`, and uses `WeakValueDictionary` for `_pages`.

Sources: [src/crawlee/browsers/_browser_pool.py:48-104](), [src/crawlee/browsers/_browser_pool.py:332-356]()

## Browser Plugins and Controllers

The browser management system uses a plugin architecture to support different browser automation libraries. For details, see [BrowserPool and Controllers](#6.1).

### Plugin Architecture

**Plugin and Controller Relationship**

```mermaid
graph LR
    subgraph "Abstract Layer"
        BP_ABS["BrowserPlugin"]
        BC_ABS["BrowserController"] 
    end
    
    subgraph "Playwright Implementation"
        PBP["PlaywrightBrowserPlugin"]
        PBC["PlaywrightBrowserController"]
    end
    
    subgraph "Browser Instances"
        PWB["Browser"]
        PPB["PlaywrightPersistentBrowser"]
    end
    
    BP_ABS -.-> BC_ABS
    PBP --> BP_ABS
    PBC --> BC_ABS
    PBP --> PBC
    PBC --> PWB
    PBC --> PPB
    
    PBP : "AUTOMATION_LIBRARY = 'playwright'"
    PBC : "AUTOMATION_LIBRARY = 'playwright'"
```

### PlaywrightBrowserPlugin

The `PlaywrightBrowserPlugin` serves as a factory for creating `PlaywrightBrowserController` instances. It manages Playwright-specific configuration and initialization.

**Key Configuration Options:**

| Option | Purpose | Default |
|--------|---------|---------|
| `browser_type` | Browser engine ('chromium', 'firefox', 'webkit') | 'chromium' |
| `browser_launch_options` | Playwright browser.launch() options | headless, sandbox settings |
| `browser_new_context_options` | Playwright browser.new_context() options | {} |
| `max_open_pages_per_browser` | Page limit per browser instance | 20 |
| `use_incognito_pages` | Whether each page gets own context | False |
| `fingerprint_generator` | Fingerprint generator for stealth | None |

The plugin automatically configures default launch options based on the global `Configuration`:

```python
default_launch_browser_options = {
    'headless': config.headless,
    'executable_path': config.default_browser_path,
    'chromium_sandbox': not config.disable_browser_sandbox,
}
```

Sources: [src/crawlee/browsers/_playwright_browser_plugin.py:44-96](), [src/crawlee/browsers/_playwright_browser_plugin.py:158-183]()

### PlaywrightBrowserController

The `PlaywrightBrowserController` manages individual browser instances and their pages, enforcing capacity limits and handling page lifecycle.

**Browser Controller Page Management**

```mermaid
graph TD
    PBC["PlaywrightBrowserController"]
    
    subgraph "Page Creation Flow"
        NP["new_page()"]
        CBC["_create_browser_context()"]
        CTX["BrowserContext"]
        PAGE["Page"]
    end
    
    subgraph "Context Modes"
        SBC["Shared Browser Context"]
        IBC["Incognito Browser Context"]
    end
    
    subgraph "Fingerprinting"
        FG["FingerprintGenerator"]
        HG["HeaderGenerator"] 
        ANW["AsyncNewContext"]
    end
    
    PBC --> NP
    NP --> CBC
    CBC --> CTX
    CTX --> PAGE
    
    CBC --> SBC
    CBC --> IBC
    
    CBC --> FG
    CBC --> HG
    FG --> ANW
    
    PAGE --> PBC
```

The controller tracks several metrics and enforces limits:

- `pages_count`: Current number of open pages
- `total_opened_pages`: Total pages opened since browser launch  
- `has_free_capacity`: Whether more pages can be opened
- `idle_time`: Time since last page was opened
- `last_page_opened_at`: Timestamp of most recent page creation

Sources: [src/crawlee/browsers/_playwright_browser_controller.py:41-79](), [src/crawlee/browsers/_playwright_browser_controller.py:120-173]()

## Browser and Page Lifecycle

The browser management system handles complex lifecycle management for browsers and pages. For details, see [BrowserPool and Controllers](#6.1).

**Page Creation and Management Flow**

```mermaid
sequenceDiagram
    participant BP as BrowserPool
    participant PBP as PlaywrightBrowserPlugin  
    participant PBC as PlaywrightBrowserController
    participant PWB as PlaywrightBrowser
    participant CTX as BrowserContext
    participant PAGE as Page
    
    Note over BP: new_page() called
    BP->>BP: _pick_browser_with_free_capacity()
    
    alt No browser with capacity
        BP->>PBP: _launch_new_browser()
        PBP->>PWB: browser_type.launch()
        PWB-->>PBP: Browser instance
        PBP->>PBC: PlaywrightBrowserController()
        PBC-->>BP: Controller
    end
    
    BP->>PBC: new_page()
    
    alt use_incognito_pages
        PBC->>PWB: new_context()
        PWB-->>PBC: New BrowserContext
        PBC->>CTX: new_page()
    else shared context
        alt No existing context
            PBC->>PWB: new_context()
            PWB-->>PBC: Shared BrowserContext
        end
        PBC->>CTX: new_page()
    end
    
    CTX-->>PBC: Page
    PBC->>PAGE: page.on('close', handler)
    PBC-->>BP: Page
    
    Note over BP: Check retirement
    alt total_pages >= retire_threshold
        BP->>BP: _retire_browser()
    end
```

### Browser States and Transitions

Browsers move through different states based on usage and capacity:

1. **Active**: Browsers with available capacity for new pages
2. **Inactive**: Browsers without capacity or idle beyond threshold  
3. **Retired**: Browsers that exceeded the page count limit
4. **Closed**: Browsers that have been shut down

The `BrowserPool` runs background tasks to manage these transitions:

- `_identify_inactive_browsers_task`: Moves idle browsers to inactive state
- `_close_inactive_browsers_task`: Closes browsers with no open pages

Sources: [src/crawlee/browsers/_browser_pool.py:284-319](), [src/crawlee/browsers/_browser_pool.py:344-356](), [src/crawlee/browsers/_playwright_browser_controller.py:140-173]()

## Integration with Fingerprinting

The browser management system integrates with fingerprinting capabilities to provide stealth browsing features. For details, see [Fingerprinting System](#6.2).

### Context Creation with Fingerprints

The `PlaywrightBrowserController` supports two modes of fingerprinting:

1. **Full Fingerprinting**: Using `FingerprintGenerator` via `browserforge.AsyncNewContext`
2. **Header-Only**: Using `HeaderGenerator` for realistic headers

**Fingerprinting Integration Flow**

```mermaid
graph TD
    subgraph "Context Creation"
        CBC["_create_browser_context()"]
        PI["ProxyInfo (optional)"]
    end
    
    subgraph "Fingerprinting Options"
        FG["FingerprintGenerator"]
        HG["HeaderGenerator"]
        NONE["No Fingerprinting"]
    end
    
    subgraph "Output"
        ANW["AsyncNewContext with Fingerprint"]
        CTX_H["Context with Headers"]
        CTX_P["Plain Context"]
    end
    
    CBC --> PI
    CBC --> FG
    CBC --> HG  
    CBC --> NONE
    
    FG --> ANW
    HG --> CTX_H
    NONE --> CTX_P
    
    PI --> ANW
    PI --> CTX_H
    PI --> CTX_P
```

### Header Generation

When using `HeaderGenerator` (without full fingerprinting), the system generates specific headers:

- `Accept`: Browser-appropriate accept headers
- `Accept-Language`: Localization headers  
- `User-Agent`: Browser-specific user agents
- `sec-ch-ua*`: Chromium client hint headers (Chrome only)

The headers are generated based on the browser type using `fingerprint_browser_type_from_playwright_browser_type()` to map Playwright browser types to fingerprint browser types.

Sources: [src/crawlee/browsers/_playwright_browser_controller.py:196-248](), [src/crawlee/fingerprint_suite/_header_generator.py:13-23](), [src/crawlee/browsers/_playwright_browser_controller.py:227-240]()

## Error Handling and Timeouts

The browser management system includes comprehensive error handling and timeout mechanisms:

### Operation Timeouts

All browser operations are wrapped with configurable timeouts using `asyncio.wait_for()`:

- Browser plugin initialization: `operation_timeout` 
- Browser launching: `operation_timeout`
- Page creation: `operation_timeout`

### Resource Management

The system ensures proper cleanup through context managers and error handling:

- Browsers are automatically closed on pool shutdown
- Pages are tracked and cleaned up when browsers close
- Plugin initialization failures are logged but don't crash the pool

### Capacity Management  

Controllers enforce strict page limits and provide clear error messages:

```python
if not self.has_free_capacity:
    raise ValueError('Cannot open more pages in this browser.')
```

Sources: [src/crawlee/browsers/_browser_pool.py:295-311](), [src/crawlee/browsers/_playwright_browser_controller.py:146-147](), [src/crawlee/browsers/_browser_pool.py:205-210]()

---

# Page: BrowserPool and Controllers

# BrowserPool and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/code_examples/using_browser_profiles_chrome.py](docs/examples/code_examples/using_browser_profiles_chrome.py)
- [docs/examples/code_examples/using_browser_profiles_firefox.py](docs/examples/code_examples/using_browser_profiles_firefox.py)
- [docs/examples/using_browser_profile.mdx](docs/examples/using_browser_profile.mdx)
- [src/crawlee/browsers/_browser_pool.py](src/crawlee/browsers/_browser_pool.py)
- [src/crawlee/browsers/_playwright_browser.py](src/crawlee/browsers/_playwright_browser.py)
- [src/crawlee/browsers/_playwright_browser_controller.py](src/crawlee/browsers/_playwright_browser_controller.py)
- [src/crawlee/browsers/_playwright_browser_plugin.py](src/crawlee/browsers/_playwright_browser_plugin.py)
- [src/crawlee/browsers/_types.py](src/crawlee/browsers/_types.py)
- [src/crawlee/fingerprint_suite/_consts.py](src/crawlee/fingerprint_suite/_consts.py)
- [src/crawlee/fingerprint_suite/_header_generator.py](src/crawlee/fingerprint_suite/_header_generator.py)
- [tests/unit/browsers/test_browser_pool.py](tests/unit/browsers/test_browser_pool.py)
- [tests/unit/browsers/test_playwright_browser.py](tests/unit/browsers/test_playwright_browser.py)
- [tests/unit/browsers/test_playwright_browser_controller.py](tests/unit/browsers/test_playwright_browser_controller.py)
- [tests/unit/browsers/test_playwright_browser_plugin.py](tests/unit/browsers/test_playwright_browser_plugin.py)
- [tests/unit/fingerprint_suite/test_header_generator.py](tests/unit/fingerprint_suite/test_header_generator.py)

</details>



This document describes the browser resource management system in Crawlee, focusing on the `BrowserPool` class, its plugin architecture (`PlaywrightBrowserPlugin`), and the browser controller abstraction (`PlaywrightBrowserController`). This system manages browser lifecycle, page limits, and resource pooling for browser-based crawlers.

For information about browser fingerprinting and stealth techniques, see [Fingerprinting System](#6.2). For information about how `PlaywrightCrawler` uses the browser pool, see [PlaywrightCrawler](#5.3).

## Architecture Overview

The browser management system uses a three-layer architecture: the pool orchestrates multiple plugins, each plugin can spawn multiple browser controllers, and each controller manages pages within a single browser instance.

```mermaid
graph TB
    subgraph "PlaywrightCrawler Layer"
        Crawler["PlaywrightCrawler"]
    end

    subgraph "Pool Layer"
        BrowserPool["BrowserPool<br/>━━━━━━━━━━━━<br/>new_page()<br/>new_page_with_each_plugin()<br/>total_pages_count<br/>active"]
    end

    subgraph "Plugin Layer"
        Plugin1["PlaywrightBrowserPlugin<br/>browser_type='chromium'"]
        Plugin2["PlaywrightBrowserPlugin<br/>browser_type='firefox'"]
    end

    subgraph "Controller Layer"
        Controller1A["PlaywrightBrowserController<br/>━━━━━━━━━━━━<br/>max_open_pages_per_browser<br/>pages_count<br/>has_free_capacity"]
        Controller1B["PlaywrightBrowserController"]
        Controller2A["PlaywrightBrowserController"]
    end

    subgraph "Page Layer"
        Page1["Page 1"]
        Page2["Page 2"]
        Page3["Page 3"]
        Page4["Page 4"]
    end

    Crawler --> BrowserPool
    BrowserPool --> Plugin1
    BrowserPool --> Plugin2
    Plugin1 --> Controller1A
    Plugin1 --> Controller1B
    Plugin2 --> Controller2A
    Controller1A --> Page1
    Controller1A --> Page2
    Controller1B --> Page3
    Controller2A --> Page4
```

**Sources:** [tests/unit/browsers/test_browser_pool.py:14-64](), [tests/unit/browsers/test_playwright_browser_plugin.py:37-56](), [tests/unit/browsers/test_playwright_browser_controller.py:39-88]()

## BrowserPool

`BrowserPool` is the top-level orchestrator for managing browser instances across multiple browser types or configurations. It maintains a collection of plugins and distributes page creation requests across them in a round-robin fashion.

### Key Responsibilities

| Responsibility | Description |
|---------------|-------------|
| Plugin Management | Maintains a list of `PlaywrightBrowserPlugin` instances [src/crawlee/browsers/_browser_pool.py:76]() |
| Page Distribution | Round-robin allocation of new pages across plugins [src/crawlee/browsers/_browser_pool.py:100]() |
| Lifecycle Management | Coordinates startup and shutdown of all managed browsers [src/crawlee/browsers/_browser_pool.py:112-113]() |
| Resource Tracking | Tracks total page count across all browsers [src/crawlee/browsers/_browser_pool.py:97]() |

### Core Methods

```mermaid
graph LR
    subgraph "BrowserPool Methods"
        NewPage["new_page()<br/>━━━━━━━━━━━━<br/>Round-robin across plugins<br/>Returns CrawleePage"]
        NewPageEach["new_page_with_each_plugin()<br/>━━━━━━━━━━━━<br/>One page per plugin<br/>Returns list of CrawleePage"]
        WithDefault["with_default_plugin()<br/>━━━━━━━━━━━━<br/>Class method constructor<br/>Creates single-plugin pool"]
    end

    NewPage --> PluginRotation["Plugin rotation logic"]
    NewPageEach --> ParallelCreation["Parallel page creation"]
    WithDefault --> SinglePlugin["PlaywrightBrowserPlugin"]
```

**Sources:** [src/crawlee/browsers/_browser_pool.py:150-170](), [src/crawlee/browsers/_browser_pool.py:172-186](), [src/crawlee/browsers/_browser_pool.py:115-137]()

### Usage Patterns

The pool supports multiple initialization patterns:

**Default initialization (single Chromium browser):**
```python
async with BrowserPool() as browser_pool:
    page = await browser_pool.new_page()
```
This uses the default `PlaywrightBrowserPlugin` for Chromium [src/crawlee/browsers/_browser_pool.py:76]().

**Multiple browser types:**
```python
plugin_chromium = PlaywrightBrowserPlugin(browser_type='chromium')
plugin_firefox = PlaywrightBrowserPlugin(browser_type='firefox')
async with BrowserPool([plugin_chromium, plugin_firefox]) as browser_pool:
    page_1 = await browser_pool.new_page()  # chromium
    page_2 = await browser_pool.new_page()  # firefox
    page_3 = await browser_pool.new_page()  # chromium (round-robin)
```
The `BrowserPool` cycles through the provided plugins for `new_page()` calls [src/crawlee/browsers/_browser_pool.py:100]().

**Class method constructor:**
```python
async with BrowserPool.with_default_plugin(headless=True, browser_type='firefox') as browser_pool:
    page = await browser_pool.new_page()
```
This factory method simplifies creating a `BrowserPool` with a single `PlaywrightBrowserPlugin` [src/crawlee/browsers/_browser_pool.py:115-137]().

**Sources:** [tests/unit/browsers/test_browser_pool.py:25-44](), [tests/unit/browsers/test_browser_pool.py:45-76](), [tests/unit/browsers/test_browser_pool.py:107-128]()

### Browser Retirement

The pool supports automatic browser retirement after a specified number of pages have been opened. This is useful for preventing memory leaks or refreshing browser state.

| Parameter | Type | Description |
|-----------|------|-------------|
| `retire_browser_after_page_count` | `int` | Number of pages after which a browser is considered retired [src/crawlee/browsers/_browser_pool.py:73-74]() |

When a browser reaches the retirement threshold, subsequent `new_page()` calls will create pages in a new browser instance rather than reusing the retired browser. The `_close_inactive_browsers` recurring task handles the actual closing of retired browsers [src/crawlee/browsers/_browser_pool.py:92-95]().

```mermaid
graph LR
    Request1["new_page() #1"] --> Browser1["Browser Instance 1"]
    Request2["new_page() #2"] --> Browser1
    Request3["new_page() #3<br/>━━━━━━━━━━━━<br/>retire_after=2<br/>triggers retirement"] --> Browser2["Browser Instance 2"]
    Request4["new_page() #4"] --> Browser2
```

**Sources:** [src/crawlee/browsers/_browser_pool.py:73-74](), [src/crawlee/browsers/_browser_pool.py:92-95]()

### Lifecycle Hooks

`BrowserPool` provides several lifecycle hooks for custom behavior:

| Hook Name | Type | Description |
|-----------|------|-------------|
| `_pre_launch_hooks` | `list[Callable]` | Executed before a browser is launched [src/crawlee/browsers/_browser_pool.py:103]() |
| `_post_launch_hooks` | `list[Callable]` | Executed after a browser is launched [src/crawlee/browsers/_browser_pool.py:104]() |
| `_pre_page_create_hooks` | `list[Callable]` | Executed before a page is created [src/crawlee/browsers/_browser_pool.py:105-107]() |
| `_post_page_create_hooks` | `list[Callable]` | Executed after a page is created [src/crawlee/browsers/_browser_pool.py:108]() |
| `_pre_page_close_hooks` | `list[Callable]` | Executed before a page is closed [src/crawlee/browsers/_browser_pool.py:109]() |
| `_post_page_close_hooks` | `list[Callable]` | Executed after a page is closed [src/crawlee/browsers/_browser_pool.py:110]() |

These hooks allow for injecting custom logic, such as setting up request interception or modifying page settings, at various stages of the browser and page lifecycle.

**Sources:** [src/crawlee/browsers/_browser_pool.py:103-110]()

### Lifecycle Management

The pool implements the async context manager protocol for proper resource cleanup [src/crawlee/browsers/_browser_pool.py:112-113]():

```mermaid
stateDiagram-v2
    [*] --> Inactive: BrowserPool created
    Inactive --> Active: __aenter__() called
    Active --> Active: new_page() calls
    Active --> Inactive: __aexit__() called
    Inactive --> [*]: All browsers closed

    note right of Active
        active = True
        Methods available
    end note

    note right of Inactive
        active = False
        Methods raise RuntimeError
    end note
```

The `_active` flag indicates whether the pool is ready for use [src/crawlee/browsers/_browser_pool.py:113](). Methods like `new_page()` will raise `RuntimeError` if called when the pool is not active.

**Sources:** [src/crawlee/browsers/_browser_pool.py:112-113]()

## PlaywrightBrowserPlugin

`PlaywrightBrowserPlugin` encapsulates the configuration for a specific browser type and manages the creation of browser controllers. It serves as a factory for creating new browser instances with consistent configuration [src/crawlee/browsers/_playwright_browser_plugin.py:32-39]().

### Configuration Structure

```mermaid
graph TB
    Plugin["PlaywrightBrowserPlugin"]

    Plugin --> BrowserType["browser_type<br/>━━━━━━━━━━━━<br/>'chromium' | 'firefox' | 'webkit' | 'chrome'"]
    Plugin --> UserDataDir["user_data_dir<br/>━━━━━━━━━━━━<br/>Path to browser profile"]
    Plugin --> LaunchOpts["browser_launch_options<br/>━━━━━━━━━━━━<br/>headless, proxy, etc."]
    Plugin --> ContextOpts["browser_new_context_options<br/>━━━━━━━━━━━━<br/>viewport, user_agent, etc."]
    Plugin --> PageLimit["max_open_pages_per_browser<br/>━━━━━━━━━━━━<br/>Default: 20"]
    Plugin --> IncognitoPages["use_incognito_pages<br/>━━━━━━━━━━━━<br/>True for isolated contexts"]
    Plugin --> FingerprintGen["fingerprint_generator<br/>━━━━━━━━━━━━<br/>For stealth"]
```

**Sources:** [src/crawlee/browsers/_playwright_browser_plugin.py:45-76]()

### Browser Creation

The plugin's `new_browser()` method creates new `PlaywrightBrowserController` instances [src/crawlee/browsers/_playwright_browser_plugin.py:150-169]():

```mermaid
sequenceDiagram
    participant Pool as BrowserPool
    participant Plugin as PlaywrightBrowserPlugin
    participant Controller as PlaywrightBrowserController
    participant Playwright as Playwright API

    Pool->>Plugin: new_browser()
    Plugin->>Playwright: launch(browser_type, launch_options)
    Playwright-->>Plugin: Browser instance
    Plugin->>Controller: new PlaywrightBrowserController(browser)
    Controller-->>Plugin: controller instance
    Plugin-->>Pool: controller
```

Each call to `new_browser()` creates a separate browser instance, allowing the plugin to manage multiple browsers with identical configuration [tests/unit/browsers/test_playwright_browser_plugin.py:51-56]().

### Plugin Lifecycle

Like `BrowserPool`, plugins implement the async context manager protocol [src/crawlee/browsers/_playwright_browser_plugin.py:180-183]():

```python
async with PlaywrightBrowserPlugin(browser_type='chromium') as plugin:
    controller = await plugin.new_browser()
    # Use controller
```

The `_active` flag indicates plugin state [src/crawlee/browsers/_playwright_browser_plugin.py:112](). Methods raise `RuntimeError` if called when inactive [tests/unit/browsers/test_playwright_browser_plugin.py:63-65]().

**Sources:** [src/crawlee/browsers/_playwright_browser_plugin.py:112](), [src/crawlee/browsers/_playwright_browser_plugin.py:180-183](), [tests/unit/browsers/test_playwright_browser_plugin.py:63-65]()

### Browser Profiles

The `user_data_dir` parameter allows specifying a path to a user data directory, which stores browser session data like cookies and local storage [src/crawlee/browsers/_playwright_browser_plugin.py:63-64](). This enables using existing browser profiles.

For example, to use a Chrome profile:
```python
import shutil
import tempfile
from pathlib import Path

from crawlee.browsers import PlaywrightBrowserPlugin, BrowserPool

# Path to your Chrome profile (e.g., C:\Users\<username>\AppData\Local\Google\Chrome\User Data\Default)
# Find this at chrome://version/ -> Profile Path
CHROME_PROFILE_PATH = Path('path/to/your/chrome/profile')

# Create a temporary directory for the copied profile
temp_profile_dir = Path(tempfile.mkdtemp()) / 'chrome_profile'
shutil.copytree(CHROME_PROFILE_PATH, temp_profile_dir)

async with BrowserPool.with_default_plugin(
    browser_type='chrome',
    user_data_dir=temp_profile_dir,
    headless=False, # Must be False for profile usage
) as browser_pool:
    page = await browser_pool.new_page()
    await page.page.goto('https://www.google.com')
    # Your profile data (e.g., login sessions) will be available
    await page.page.wait_for_timeout(5000) # Keep browser open for a bit
    await page.page.close()

shutil.rmtree(temp_profile_dir) # Clean up temporary profile
```
This approach copies the profile to a temporary location due to Chrome's security policies [docs/examples/using_browser_profile.mdx:20-23]().

For Firefox, the profile path can be used directly:
```python
from crawlee.browsers import PlaywrightBrowserPlugin, BrowserPool

# Path to your Firefox profile (e.g., C:\Users\<username>\AppData\Roaming\Mozilla\Firefox\Profiles\<profile_id>)
# Find this at about:profiles
FIREFOX_PROFILE_PATH = Path('path/to/your/firefox/profile')

async with BrowserPool.with_default_plugin(
    browser_type='firefox',
    user_data_dir=FIREFOX_PROFILE_PATH,
    headless=False, # Must be False for profile usage
) as browser_pool:
    page = await browser_pool.new_page()
    await page.page.goto('https://www.google.com')
    # Your profile data (e.g., login sessions) will be available
    await page.page.wait_for_timeout(5000) # Keep browser open for a bit
    await page.page.close()
```
**Sources:** [src/crawlee/browsers/_playwright_browser_plugin.py:63-64](), [docs/examples/using_browser_profile.mdx:10-39]()

## PlaywrightBrowserController

`PlaywrightBrowserController` manages a single browser instance and its associated pages. It enforces page limits, tracks browser state, and handles page lifecycle [src/crawlee/browsers/_playwright_browser_controller.py:47-51]().

### State Tracking

The controller maintains comprehensive state about the browser and its pages:

| Property | Type | Description |
|----------|------|-------------|
| `pages` | `list[Page]` | List of currently open pages [src/crawlee/browsers/_playwright_browser_controller.py:114]() |
| `total_opened_pages` | `int` | Total number of pages opened by this controller [src/crawlee/browsers/_playwright_browser_controller.py:119]() |
| `pages_count` | `int` | Number of currently open pages [src/crawlee/browsers/_playwright_browser_controller.py:124]() |
| `last_page_opened_at` | `datetime` | Timestamp of last page creation [src/crawlee/browsers/_playwright_browser_controller.py:129]() |
| `idle_time` | `timedelta` | Time since last page creation [src/crawlee/browsers/_playwright_browser_controller.py:134]() |
| `has_free_capacity` | `bool` | Whether more pages can be opened [src/crawlee/browsers/_playwright_browser_controller.py:139]() |
| `is_opening_pages` | `bool` | Whether pages are currently being opened [src/crawlee/browsers/_playwright_browser_controller.py:144]() |
| `is_browser_connected` | `bool` | Whether browser is still connected [src/crawlee/browsers/_playwright_browser_controller.py:149]() |
| `browser_type` | `BrowserType` | The type of browser being controlled [src/crawlee/browsers/_playwright_browser_controller.py:154]() |

**Sources:** [src/crawlee/browsers/_playwright_browser_controller.py:114-155]()

### Page Management

```mermaid
graph TB
    Controller["PlaywrightBrowserController"]

    Controller --> CheckCapacity{"has_free_capacity?"}
    CheckCapacity -->|Yes| CreatePage["new_page()"]
    CheckCapacity -->|No| RaiseError["ValueError:<br/>Cannot open more pages"]

    CreatePage --> Context["Get or create<br/>BrowserContext"]
    Context --> Page["Create Page"]
    Page --> TrackPage["Add to pages list<br/>Update last_page_opened_at"]

    TrackPage --> PageClosed["Page closed"]
    PageClosed --> RemoveTrack["Remove from pages list"]
```

**Sources:** [src/crawlee/browsers/_playwright_browser_controller.py:158-229]()

### Page Limits

The `max_open_pages_per_browser` parameter (passed from plugin configuration) enforces a maximum number of concurrent pages per browser [src/crawlee/browsers/_playwright_browser_controller.py:61]():

```python
controller = PlaywrightBrowserController(browser, max_open_pages_per_browser=2)
page1 = await controller.new_page()  # OK
page2 = await controller.new_page()  # OK
page3 = await controller.new_page()  # Raises ValueError
```

This limit helps prevent resource exhaustion and maintains predictable memory usage [src/crawlee/browsers/_playwright_browser_controller.py:139]().

**Sources:** [src/crawlee/browsers/_playwright_browser_controller.py:61](), [tests/unit/browsers/test_playwright_browser_controller.py:66-75]()

### Concurrency Safety

The controller implements protection against race conditions during concurrent page creation. Multiple simultaneous calls to `new_page()` will correctly respect the page limit [tests/unit/browsers/test_playwright_browser_controller.py:143-145]():

```python
# Both calls execute concurrently, but only valid pages are created
pages = await asyncio.gather(controller.new_page(), controller.new_page())
assert controller.pages_count == 2  # Correct count maintained
```

The controller also ensures only one browser context is created even when multiple pages are requested concurrently, preventing memory leaks [tests/unit/browsers/test_playwright_browser_controller.py:114-140](). This is achieved using an `asyncio.Lock` (`_context_creation_lock`) to serialize context creation [src/crawlee/browsers/_playwright_browser_controller.py:99-110]().

**Sources:** [src/crawlee/browsers/_playwright_browser_controller.py:99-110](), [tests/unit/browsers/test_playwright_browser_controller.py:114-140](), [tests/unit/browsers/test_playwright_browser_controller.py:143-145]()

### Browser Closure

The `close()` method terminates the browser instance [src/crawlee/browsers/_playwright_browser_controller.py:290-295]():

```python
await controller.close()  # Raises if pages are still open
await controller.close(force=True)  # Closes all pages first
```

| Mode | Behavior |
|------|----------|
| Normal (`force=False`) | Raises `ValueError` if pages are open [src/crawlee/browsers/_playwright_browser_controller.py:291]() |
| Forced (`force=True`) | Closes all open pages, then closes browser [src/crawlee/browsers/_playwright_browser_controller.py:293]() |

**Sources:** [src/crawlee/browsers/_playwright_browser_controller.py:290-295](), [tests/unit/browsers/test_playwright_browser_controller.py:98-111]()

### Browser Profiles with `PlaywrightPersistentBrowser`

When `user_data_dir` is provided to `PlaywrightBrowserPlugin`, the plugin uses `PlaywrightPersistentBrowser` instead of a standard Playwright `Browser` object [src/crawlee/browsers/_playwright_browser_plugin.py:159-160](). This wrapper class handles the persistent context directly, ensuring that user data (cookies, local storage, etc.) is maintained across sessions [src/crawlee/browsers/_playwright_browser.py:23-29]().

`PlaywrightPersistentBrowser` manages the creation and cleanup of the user data directory. If `user_data_dir` is not provided, it creates a temporary directory and ensures its removal upon browser closure, even with potential file locking issues on Windows [src/crawlee/browsers/_playwright_browser.py:77-86](), [src/crawlee/browsers/_playwright_browser.py:89-114]().

**Sources:** [src/crawlee/browsers/_playwright_browser.py:23-29](), [src/crawlee/browsers/_playwright_browser.py:77-86](), [src/crawlee/browsers/_playwright_browser.py:89-114](), [src/crawlee/browsers/_playwright_browser_plugin.py:159-160](), [tests/unit/browsers/test_playwright_browser.py:40-50](), [tests/unit/browsers/test_playwright_browser.py:53-93]()

## Integration with AutoscaledPool

While `BrowserPool` manages browser resources, the actual concurrency control is typically handled by `AutoscaledPool` (see [AutoscaledPool](#7.1)). The relationship works as follows:

```mermaid
graph TB
    ASP["AutoscaledPool<br/>━━━━━━━━━━━━<br/>Controls task concurrency<br/>Dynamic scaling"]

    ASP --> Task1["run_task_function()"]
    ASP --> Task2["run_task_function()"]
    ASP --> Task3["run_task_function()"]

    Task1 --> BP["BrowserPool<br/>━━━━━━━━━━━━<br/>new_page()"]
    Task2 --> BP
    Task3 --> BP

    BP --> Page1["Page 1"]
    BP --> Page2["Page 2"]
    BP --> Page3["Page 3"]

    note right of ASP
        AutoscaledPool controls
        how many tasks run
        concurrently
    end note

    note right of BP
        BrowserPool manages
        browser instances and
        page distribution
    end note
```

The `AutoscaledPool` controls how many concurrent crawling tasks run (based on system resources), while `BrowserPool` manages the underlying browser infrastructure. Each crawling task requests a page from the pool as needed.

**Sources:** [src/crawlee/_autoscaling/autoscaled_pool.py:38-286](), [tests/unit/_autoscaling/test_autoscaled_pool.py:38-64]()

## Complete Lifecycle Example

```mermaid
sequenceDiagram
    participant Crawler as PlaywrightCrawler
    participant Pool as BrowserPool
    participant Plugin as PlaywrightBrowserPlugin
    participant Controller as PlaywrightBrowserController
    participant Page as Playwright Page

    Note over Crawler: Initialization
    Crawler->>Pool: __aenter__()
    Pool->>Plugin: __aenter__()
    Plugin-->>Pool: active = True
    Pool-->>Crawler: active = True

    Note over Crawler: Page Request 1
    Crawler->>Pool: new_page()
    Pool->>Plugin: new_browser() (if needed)
    Plugin->>Controller: create controller
    Controller-->>Plugin: controller instance
    Plugin-->>Pool: controller
    Pool->>Controller: new_page()
    Controller->>Page: create page
    Page-->>Controller: page
    Controller-->>Pool: CrawleePage
    Pool-->>Crawler: CrawleePage

    Note over Crawler: Page Request 2
    Crawler->>Pool: new_page()
    Pool->>Controller: new_page() (reuse controller)
    Controller->>Page: create page
    Page-->>Controller: page
    Controller-->>Pool: CrawleePage
    Pool-->>Crawler: CrawleePage

    Note over Crawler: Cleanup
    Crawler->>Pool: __aexit__()
    Pool->>Controller: close(force=True)
    Controller->>Page: close all pages
    Controller->>Controller: close browser
    Pool->>Plugin: __aexit__()
    Plugin-->>Pool: cleanup complete
    Pool-->>Crawler: cleanup complete
```

**Sources:** [src/crawlee/browsers/_browser_pool.py:188-200](), [src/crawlee/browsers/_playwright_browser_plugin.py:180-183](), [src/crawlee/browsers/_playwright_browser_controller.py:290-295]()

---

# Page: Fingerprinting System

# Fingerprinting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/code_examples/playwright_crawler_with_fingerprint_generator.py](docs/examples/code_examples/playwright_crawler_with_fingerprint_generator.py)
- [src/crawlee/browsers/_browser_pool.py](src/crawlee/browsers/_browser_pool.py)
- [src/crawlee/browsers/_playwright_browser_controller.py](src/crawlee/browsers/_playwright_browser_controller.py)
- [src/crawlee/browsers/_playwright_browser_plugin.py](src/crawlee/browsers/_playwright_browser_plugin.py)
- [src/crawlee/fingerprint_suite/__init__.py](src/crawlee/fingerprint_suite/__init__.py)
- [src/crawlee/fingerprint_suite/_browserforge_adapter.py](src/crawlee/fingerprint_suite/_browserforge_adapter.py)
- [src/crawlee/fingerprint_suite/_consts.py](src/crawlee/fingerprint_suite/_consts.py)
- [src/crawlee/fingerprint_suite/_header_generator.py](src/crawlee/fingerprint_suite/_header_generator.py)
- [src/crawlee/fingerprint_suite/_types.py](src/crawlee/fingerprint_suite/_types.py)
- [tests/unit/browsers/test_browser_pool.py](tests/unit/browsers/test_browser_pool.py)
- [tests/unit/browsers/test_playwright_browser_controller.py](tests/unit/browsers/test_playwright_browser_controller.py)
- [tests/unit/browsers/test_playwright_browser_plugin.py](tests/unit/browsers/test_playwright_browser_plugin.py)
- [tests/unit/fingerprint_suite/test_adapters.py](tests/unit/fingerprint_suite/test_adapters.py)
- [tests/unit/fingerprint_suite/test_header_generator.py](tests/unit/fingerprint_suite/test_header_generator.py)

</details>



The Fingerprinting System provides browser fingerprint generation and HTTP header management to help browsers appear as legitimate user traffic rather than automated bots. This system is primarily used by `PlaywrightCrawler` (see [PlaywrightCrawler](#5.3)) to configure browser contexts with realistic browser characteristics and HTTP headers that match real-world browser behavior.

For information about the broader browser management infrastructure that utilizes fingerprinting, see [BrowserPool and Controllers](#6.1).

## Purpose and Scope

Browser fingerprinting involves modifying browser properties and HTTP headers to mimic real user browsers. Websites often use fingerprinting techniques to detect automated traffic, so this system helps crawlers:

1. Generate consistent, realistic browser fingerprints
2. Create matching HTTP headers that align with the fingerprint
3. Avoid runtime data downloads by using pre-packaged fingerprint data
4. Support multiple browser types (Chrome, Firefox, Safari/WebKit)

This document covers the fingerprint generation components, their integration with browser management, and the critical `patch_browserforge` workaround that enables offline operation.

## Architecture Overview

The fingerprinting system consists of three main layers: the abstraction layer (interfaces), the adapter layer (browserforge integration), and the workaround layer (data redirection).

```mermaid
graph TB
    subgraph "User Configuration"
        PWPlugin["PlaywrightBrowserPlugin"]
        BrowserPool["BrowserPool"]
    end
    
    subgraph "Controller Layer"
        PWController["PlaywrightBrowserController<br/>_fingerprint_generator<br/>_header_generator"]
    end
    
    subgraph "Fingerprinting Abstraction"
        FPGen["FingerprintGenerator<br/>(Protocol)"]
        HeaderGen["HeaderGenerator"]
    end
    
    subgraph "Implementation Layer"
        BFAdapter["BrowserforgeFingerprintGenerator<br/>(DefaultFingerprintGenerator)"]
        BFHeaderGen["BrowserforgeHeaderGenerator"]
    end
    
    subgraph "External Libraries"
        Browserforge["browserforge library<br/>Modified via patch"]
        ApifyData["apify_fingerprint_datapoints<br/>Pre-packaged data"]
    end
    
    subgraph "Workaround Layer"
        Patch["patch_browserforge()<br/>Redirects data loading"]
    end
    
    PWPlugin -->|"fingerprint_generator"| PWController
    BrowserPool -->|"with_default_plugin()"| PWPlugin
    
    PWController -->|"uses (optional)"| FPGen
    PWController -->|"uses (default)"| HeaderGen
    
    FPGen -.implemented by.-> BFAdapter
    HeaderGen -->|"wraps"| BFHeaderGen
    
    BFAdapter -->|"imports"| Browserforge
    BFHeaderGen -->|"imports"| Browserforge
    
    Patch -->|"patches at import time"| Browserforge
    Patch -->|"redirects to"| ApifyData
    
    style PWController fill:#e1f5ff,stroke:#333,stroke-width:3px
    style Patch fill:#ffe0b2,stroke:#333,stroke-width:3px
    style FPGen fill:#e8f5e9,stroke:#333,stroke-width:2px
```

**Sources:**
- [src/crawlee/browsers/_playwright_browser_controller.py:46-68]()
- [src/crawlee/fingerprint_suite/__init__.py:1-12]()
- [src/crawlee/fingerprint_suite/_browserforge_adapter.py:22-23]()

## Core Components

### FingerprintGenerator Protocol

The `FingerprintGenerator` is a protocol (interface) that defines the contract for fingerprint generation [src/crawlee/fingerprint_suite/_fingerprint_generator.py:10-13](). Implementations must provide a `generate()` method that returns fingerprint data compatible with browserforge's injector.

**Default Implementation:** `BrowserforgeFingerprintGenerator` (aliased as `DefaultFingerprintGenerator`) [src/crawlee/fingerprint_suite/__init__.py:1-12]()

The default implementation wraps the browserforge library's fingerprint generation capabilities [src/crawlee/fingerprint_suite/_browserforge_adapter.py:22-23]().

**Usage in Controller:**

At [src/crawlee/browsers/_playwright_browser_controller.py:227-232](), when a `FingerprintGenerator` is configured, the controller uses browserforge's `AsyncNewContext` injector:

```python
if self._fingerprint_generator:
    return await AsyncNewContext(
        browser=self._browser,
        fingerprint=self._fingerprint_generator.generate(),
        **browser_new_context_options,
    )
```

**Sources:**
- [src/crawlee/fingerprint_suite/__init__.py:1-12]()
- [src/crawlee/fingerprint_suite/_fingerprint_generator.py:10-13]()
- [src/crawlee/fingerprint_suite/_browserforge_adapter.py:22-23]()
- [src/crawlee/browsers/_playwright_browser_controller.py:227-232]()

### HeaderGenerator

The `HeaderGenerator` class provides HTTP header generation without full browser fingerprinting [src/crawlee/fingerprint_suite/_header_generator.py:27-29](). It offers several methods for generating specific header subsets:

| Method | Headers Generated | Use Case |
|--------|------------------|-----------|
| `get_specific_headers()` [src/crawlee/fingerprint_suite/_header_generator.py:36-46]() | Custom subset based on `header_names` parameter | Flexible header selection |
| `get_common_headers()` [src/crawlee/fingerprint_suite/_header_generator.py:49-64]() | Accept, Accept-Language | Basic HTTP headers |
| `get_random_user_agent_header()` [src/crawlee/fingerprint_suite/_header_generator.py:66-69]() | User-Agent | Simple UA randomization |
| `get_user_agent_header()` [src/crawlee/fingerprint_suite/_header_generator.py:71-79]() | User-Agent (browser-specific) | Targeted UA generation |
| `get_sec_ch_ua_headers()` [src/crawlee/fingerprint_suite/_header_generator.py:81-93]() | sec-ch-ua, sec-ch-ua-mobile, sec-ch-ua-platform | Client hints headers |

**Default Usage:**

The `PlaywrightBrowserController` uses a default `HeaderGenerator` instance at [src/crawlee/browsers/_playwright_browser_controller.py:55-55]():

```python
_DEFAULT_HEADER_GENERATOR = HeaderGenerator()
```

When neither `fingerprint_generator` nor a custom `header_generator` is provided, the controller applies specific headers at [src/crawlee/browsers/_playwright_browser_controller.py:234-247]():

```python
if self._header_generator:
    extra_http_headers = dict(
        self._header_generator.get_specific_headers(
            header_names={
                'Accept',
                'Accept-Language',
                'User-Agent',
                'sec-ch-ua',
                'sec-ch-ua-mobile',
                'sec-ch-ua-platform',
            },
            browser_type=fingerprint_browser_type_from_playwright_browser_type(self.browser_type),
        )
    )
```

**Sources:**
- [src/crawlee/fingerprint_suite/_header_generator.py:27-93]()
- [src/crawlee/browsers/_playwright_browser_controller.py:55-55]()
- [src/crawlee/browsers/_playwright_browser_controller.py:234-247]()

### Browser Type Mapping

The helper function `fingerprint_browser_type_from_playwright_browser_type()` at [src/crawlee/fingerprint_suite/_header_generator.py:13-22]() maps Playwright browser types to fingerprint system types:

| Playwright Type | Fingerprint Type |
|----------------|------------------|
| 'chromium' | 'chrome' |
| 'chrome' | 'chrome' |
| 'firefox' | 'firefox' |
| 'webkit' | 'safari' |

**Sources:**
- [src/crawlee/fingerprint_suite/_header_generator.py:13-22]()

## The patch_browserforge Workaround

A critical aspect of the fingerprinting system is the `patch_browserforge()` function, which is called at module import time before any browserforge code is loaded. This workaround solves a significant problem: browserforge attempts to download fingerprint data at runtime, which is unacceptable for production deployments.

### The Problem

The browserforge library normally downloads two types of data files at runtime:
1. Header network data (for HTTP header generation)
2. Fingerprint network data (for browser fingerprint generation)

This causes issues with:
- Offline deployments
- Containerized environments
- Reproducibility and stability
- Security policies preventing runtime downloads

### The Solution

The workaround redirects browserforge's data loading to use pre-packaged data from the `apify_fingerprint_datapoints` package. The patching happens at [src/crawlee/fingerprint_suite/_browserforge_adapter.py:30-55]() (specifically, the `PatchedHeaderGenerator` overrides `_get_accept_language_header` and `generate` methods to ensure consistent behavior and prevent headless detection) and [src/crawlee/fingerprint_suite/_browserforge_adapter.py:117-146]() (which handles user-agent pinning and additional quality checks).

```mermaid
graph LR
    subgraph "Import Time Sequence"
        Import["import crawlee.fingerprint_suite"]
        Patch["patch_browserforge()"]
        BFImport["browserforge imports"]
    end
    
    subgraph "Patching Actions"
        PatchDirs["Redirect DATA_DIRS<br/>to apify_fingerprint_datapoints"]
        DisableDownload["Disable DownloadIfNotExists"]
        PatchBN["Replace BayesianNetwork class"]
    end
    
    subgraph "Runtime Behavior"
        Generate["fingerprint.generate()"]
        UseLocal["Load from local package"]
    end
    
    Import --> Patch
    Patch --> PatchDirs
    Patch --> DisableDownload
    Patch --> PatchBN
    Patch --> BFImport
    BFImport --> Generate
    Generate --> UseLocal
    
    style Patch fill:#ffe0b2,stroke:#333,stroke-width:3px
```

**Key Modifications:**

1. **`PatchedHeaderGenerator`** [src/crawlee/fingerprint_suite/_browserforge_adapter.py:30-153]():
   - Overrides `_get_accept_language_header` to fix a bug in `browserforge`'s locale handling [src/crawlee/fingerprint_suite/_browserforge_adapter.py:30-55]().
   - Overrides `generate` to add quality checks, prevent "headless" detection, and enforce user-agent pinning [src/crawlee/fingerprint_suite/_browserforge_adapter.py:67-146](). This includes retrying generation if the output contains "headless" keywords or if `sec-ch-ua` headers are missing for Chrome [src/crawlee/fingerprint_suite/_browserforge_adapter.py:114-126]().

**Import-Time Execution:**

The `patch_browserforge` function is implicitly applied when `crawlee.fingerprint_suite` is imported, ensuring that `browserforge` uses the pre-packaged data and patched behaviors.

**Sources:**
- [src/crawlee/fingerprint_suite/_browserforge_adapter.py:30-153]()
- [src/crawlee/fingerprint_suite/_browserforge_adapter.py:30-55]()
- [src/crawlee/fingerprint_suite/_browserforge_adapter.py:67-146]()
- [src/crawlee/fingerprint_suite/_browserforge_adapter.py:114-126]()

## Integration with Browser Management

The fingerprinting system integrates with browser management at two levels: plugin configuration and controller application.

### Configuration Flow

```mermaid
graph TB
    User["User Code"]
    
    subgraph "Configuration Entry Points"
        DirectPlugin["PlaywrightBrowserPlugin<br/>fingerprint_generator=..."]
        HelperMethod["BrowserPool.with_default_plugin<br/>fingerprint_generator=..."]
        CrawlerInit["PlaywrightCrawler<br/>fingerprint_generator=..."]
    end
    
    subgraph "Plugin Layer"
        Plugin["PlaywrightBrowserPlugin<br/>_fingerprint_generator"]
    end
    
    subgraph "Controller Creation"
        NewBrowser["plugin.new_browser()"]
        Controller["PlaywrightBrowserController<br/>_fingerprint_generator<br/>_header_generator"]
    end
    
    subgraph "Context Creation"
        NewPage["controller.new_page()"]
        CreateContext["_create_browser_context()"]
        Decision{"fingerprint_generator?"}
        WithFP["AsyncNewContext<br/>with fingerprint"]
        WithHeaders["new_context<br/>with extra_http_headers"]
        NoFP["new_context<br/>default behavior"]
    end
    
    User --> DirectPlugin
    User --> HelperMethod
    User --> CrawlerInit
    
    DirectPlugin --> Plugin
    HelperMethod --> Plugin
    CrawlerInit --> Plugin
    
    Plugin --> NewBrowser
    NewBrowser --> Controller
    
    Controller --> NewPage
    NewPage --> CreateContext
    CreateContext --> Decision
    
    Decision -->|"Yes"| WithFP
    Decision -->|"No, has header_generator"| WithHeaders
    Decision -->|"No header_generator"| NoFP
    
    style Decision fill:#fff4e1,stroke:#333,stroke-width:3px
    style Controller fill:#e1f5ff,stroke:#333,stroke-width:3px
```

**Sources:**
- [src/crawlee/browsers/_playwright_browser_plugin.py:44-76]()
- [src/crawlee/browsers/_playwright_browser_controller.py:158-254]()
- [src/crawlee/browsers/_browser_pool.py:115-126]()

### Mutual Exclusivity Rule

At [src/crawlee/browsers/_playwright_browser_controller.py:79-83](), the controller enforces that `fingerprint_generator` and custom `header_generator` cannot be used simultaneously:

```python
if fingerprint_generator and header_generator is not self._DEFAULT_HEADER_GENERATOR:
    raise ValueError(
        'Do not use `header_generator` and `fingerprint_generator` arguments at the same time. '
        'Choose only one. `fingerprint_generator` generates headers as well.'
    )
```

This is because `FingerprintGenerator` implementations already generate appropriate headers as part of the complete fingerprint.

**Sources:**
- [src/crawlee/browsers/_playwright_browser_controller.py:79-83]()

### Context Creation Logic

The `_create_browser_context()` method at [src/crawlee/browsers/_playwright_browser_controller.py:204-254]() implements a three-branch decision tree:

| Condition | Action | Headers Source |
|-----------|--------|----------------|
| `fingerprint_generator` is set | Use `AsyncNewContext` with full fingerprint | Generated by browserforge |
| `header_generator` is set (default) | Use `new_context` with `extra_http_headers` | `HeaderGenerator` |
| Neither is set | Use `new_context` with defaults | Browser defaults |

**Sources:**
- [src/crawlee/browsers/_playwright_browser_controller.py:204-254]()

## Configuration Options

### PlaywrightBrowserPlugin Configuration

When creating a `PlaywrightBrowserPlugin`, fingerprinting can be configured via the constructor at [src/crawlee/browsers/_playwright_browser_plugin.py:44-76]():

```python
plugin = PlaywrightBrowserPlugin(
    fingerprint_generator=DefaultFingerprintGenerator(),  # Enable full fingerprinting
    # OR
    # fingerprint_generator=None,  # Disable fingerprinting (use profile as-is)
)
```

### BrowserPool Configuration

The `BrowserPool.with_default_plugin()` helper method at [src/crawlee/browsers/_browser_pool.py:115-126]() accepts a `fingerprint_generator` parameter:

```python
browser_pool = BrowserPool.with_default_plugin(
    fingerprint_generator=DefaultFingerprintGenerator(),
    browser_type='chromium',
    headless=True,
)
```

### PlaywrightCrawler Configuration

The `PlaywrightCrawler` passes the `fingerprint_generator` through to its browser pool configuration (see [PlaywrightCrawler](#5.3) for crawler details).

**Sources:**
- [src/crawlee/browsers/_playwright_browser_plugin.py:44-76]()
- [src/crawlee/browsers/_browser_pool.py:115-126]()

## Disabling Fingerprinting for Browser Profiles

When using existing browser profiles (via `user_data_dir`), fingerprinting should typically be disabled to preserve the profile's identity. The examples at [docs/examples/code_examples/playwright_crawler_with_fingerprint_generator.py:1-44]() demonstrate this pattern:

```python
crawler = PlaywrightCrawler(
    browser_type='chrome',
    fingerprint_generator=None,  # Disable to preserve profile identity
    user_data_dir=profile_path,
)
```

This prevents the fingerprinting system from overriding the browser profile's existing fingerprint characteristics.

**Sources:**
- [docs/examples/code_examples/playwright_crawler_with_fingerprint_generator.py:1-44]()

## Component Interaction Sequence

The following diagram shows the complete sequence from crawler initialization to browser context creation with fingerprinting:

```mermaid
sequenceDiagram
    participant User
    participant Crawler as PlaywrightCrawler
    participant Pool as BrowserPool
    participant Plugin as PlaywrightBrowserPlugin
    participant Controller as PlaywrightBrowserController
    participant FPGen as FingerprintGenerator
    participant Browserforge
    
    User->>Crawler: __init__(fingerprint_generator=...)
    Crawler->>Pool: create with plugin
    Pool->>Plugin: create with fingerprint_generator
    
    Note over Crawler,Pool: Crawler run starts
    
    Pool->>Plugin: new_browser()
    Plugin->>Controller: create(fingerprint_generator=...)
    
    Note over Pool,Controller: Request processing begins
    
    Pool->>Controller: new_page(proxy_info=...)
    Controller->>Controller: _create_browser_context()
    
    alt fingerprint_generator exists
        Controller->>FPGen: generate()
        FPGen->>Browserforge: generate fingerprint
        Note over Browserforge: Uses patched data paths
        Browserforge-->>FPGen: fingerprint data
        FPGen-->>Controller: fingerprint
        Controller->>Controller: AsyncNewContext(fingerprint=...)
    else header_generator exists
        Controller->>Controller: get_specific_headers()
        Controller->>Controller: new_context(extra_http_headers=...)
    else neither
        Controller->>Controller: new_context() with defaults
    end
    
    Controller-->>Pool: Page with applied fingerprint
    Pool-->>Crawler: CrawleePage
```

**Sources:**
- [src/crawlee/browsers/_playwright_browser_controller.py:158-254]()
- [src/crawlee/browsers/_playwright_browser_plugin.py:172-197]()
- [src/crawlee/browsers/_browser_pool.py:243-322]()

## Testing and Validation

The test suite validates fingerprinting behavior through several test files:

- [tests/unit/browsers/test_browser_pool.py:156-163]() tests that plugin configuration with custom headers is correctly applied
- [tests/unit/browsers/test_playwright_browser_controller.py:114-141]() tests concurrent context creation to prevent memory leaks
- [tests/unit/browsers/test_playwright_browser_plugin.py:21-35]() tests initial plugin state and configuration
- [tests/unit/fingerprint_suite/test_header_generator.py:17-82]() tests various `HeaderGenerator` methods and browser type handling.
- [tests/unit/fingerprint_suite/test_adapters.py:18-138]() tests the `DefaultFingerprintGenerator` with various options and verifies the `PatchedHeaderGenerator` behavior, including error preservation on persistent failures.

The tests ensure that:
1. Fingerprinting configuration propagates correctly through the system
2. Browser contexts are created with appropriate headers
3. The mutual exclusivity rule is enforced
4. Memory management works correctly with fingerprinting enabled
5. The patched `browserforge` adapter behaves as expected, including handling of "headless" keywords and `sec-ch-ua` headers.

**Sources:**
- [tests/unit/browsers/test_browser_pool.py:156-163]()
- [tests/unit/browsers/test_playwright_browser_controller.py:114-141]()
- [tests/unit/browsers/test_playwright_browser_plugin.py:21-35]()
- [tests/unit/fingerprint_suite/test_header_generator.py:17-82]()
- [tests/unit/fingerprint_suite/test_adapters.py:18-138]()

## Summary

The Fingerprinting System provides a critical anti-detection capability for browser-based crawling by:

1. **Generating realistic browser fingerprints** via the `FingerprintGenerator` protocol and `BrowserforgeFingerprintGenerator` implementation
2. **Providing flexible header generation** through the `HeaderGenerator` class for lighter-weight scenarios
3. **Solving the runtime download problem** via `PatchedHeaderGenerator` to ensure offline, reproducible deployments and stealth
4. **Integrating seamlessly** with the browser management layer through plugin and controller configuration
5. **Supporting profile-based browsing** by allowing fingerprinting to be disabled when using existing browser profiles

The system's architecture separates concerns between fingerprint generation (browserforge integration), header generation (lighter alternative), and the workaround layer (data redirection), making it maintainable and flexible for different use cases.

---

# Page: Autoscaling and Concurrency

# Autoscaling and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/scaling_crawlers.mdx](docs/guides/scaling_crawlers.mdx)
- [src/crawlee/_autoscaling/autoscaled_pool.py](src/crawlee/_autoscaling/autoscaled_pool.py)
- [src/crawlee/_utils/context.py](src/crawlee/_utils/context.py)
- [src/crawlee/_utils/recurring_task.py](src/crawlee/_utils/recurring_task.py)
- [tests/unit/_autoscaling/test_autoscaled_pool.py](tests/unit/_autoscaling/test_autoscaled_pool.py)
- [tests/unit/_utils/test_recurring_task.py](tests/unit/_utils/test_recurring_task.py)

</details>



## Purpose and Scope

This document describes Crawlee's autoscaling and concurrency management system, which dynamically adjusts the number of concurrent tasks based on system resources and configuration. The autoscaling system is implemented through the `AutoscaledPool` class and related components in the execution layer.

For information about the crawler lifecycle and request processing, see [Request System](#3). For storage and queue management, see [Storage System](#4).

---

## Overview

Crawlee's autoscaling system automatically manages the number of concurrent tasks (request handlers) running at any given time. Instead of manually setting a fixed concurrency level, the system monitors available system resources (CPU, memory) and adjusts concurrency dynamically to optimize throughput while preventing system overload.

### Key Benefits

- **Adaptive resource utilization**: Scales up when resources are available, scales down when constrained
- **Prevents system overload**: Monitors CPU and memory to avoid crashes
- **Maximizes throughput**: Automatically finds optimal concurrency for the current workload
- **Configurable limits**: Allows setting minimum and maximum concurrency bounds

---

## Architecture

### Component Overview

```mermaid
graph TB
    subgraph "BasicCrawler Integration"
        BC[BasicCrawler]
        RF["__run_task_function()"]
        IF["__is_task_ready_function()"]
        FF["__is_finished_function()"]
    end
    
    subgraph "AutoscaledPool Core"
        ASP[AutoscaledPool<br/>━━━━━━━━<br/>Task orchestrator<br/>Concurrency manager]
        CS[ConcurrencySettings<br/>━━━━━━━━<br/>desired_concurrency<br/>min_concurrency<br/>max_concurrency]
    end
    
    subgraph "System Monitoring"
        SS[SystemStatus<br/>━━━━━━━━<br/>Resource monitor<br/>Scale decisions]
        SNAP[Snapshotter<br/>━━━━━━━━<br/>CPU sampling<br/>Memory tracking]
    end
    
    subgraph "Task Execution"
        TF[run_task_function]
        RQ[(RequestQueue)]
        Handler[Request Handler]
    end
    
    BC -->|creates| ASP
    BC -->|provides callbacks| RF
    BC -->|provides callbacks| IF
    BC -->|provides callbacks| FF
    
    ASP -->|uses| CS
    ASP -->|queries| SS
    ASP -->|calls| RF
    ASP -->|calls| IF
    ASP -->|calls| FF
    
    SS -->|monitors via| SNAP
    
    RF -->|fetches from| RQ
    RF -->|executes| Handler
    
    ASP -.scales based on.-> SS
    
    style ASP fill:#e1f5ff,stroke:#333,stroke-width:3px
    style SS fill:#fff4e1,stroke:#333,stroke-width:2px
    style BC fill:#e8f5e9,stroke:#333,stroke-width:2px
```

**Diagram 1: AutoscaledPool Component Architecture**

This diagram shows how the autoscaling components integrate with `BasicCrawler`. The `AutoscaledPool` orchestrates task execution while `SystemStatus` monitors resources through `Snapshotter`.

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:27]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:465-472]()

---

## Core Components

### AutoscaledPool

The `AutoscaledPool` class is the central component responsible for managing concurrent task execution. It maintains a pool of running tasks and dynamically adjusts their count based on system status and configuration. For details, see [AutoscaledPool](#7.1).

**Location:** Imported from `crawlee._autoscaling` [src/crawlee/_autoscaling/autoscaled_pool.py:15]()

**Key Responsibilities:**
- Execute tasks concurrently within configured limits [src/crawlee/_autoscaling/autoscaled_pool.py:40-45]()
- Monitor system resources via `SystemStatus` [src/crawlee/_autoscaling/autoscaled_pool.py:91]()
- Scale concurrency up or down based on resource availability [src/crawlee/_autoscaling/autoscaled_pool.py:101]()
- Coordinate task lifecycle (creation, execution, completion) [src/crawlee/_autoscaling/autoscaled_pool.py:122-155]()
- Handle task queuing when at capacity

**Initialization in BasicCrawler:**

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:465-472
self._autoscaled_pool = AutoscaledPool(
    system_status=SystemStatus(self._snapshotter),
    concurrency_settings=concurrency_settings,
    is_finished_function=self.__is_finished_function,
    is_task_ready_function=self.__is_task_ready_function,
    run_task_function=self.__run_task_function,
)
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:465-472]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:752]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:15]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:40-45]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:91]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:101]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:122-155]()

### ConcurrencySettings

The `ConcurrencySettings` type (imported from `crawlee._types`) configures the boundaries and targets for concurrent task execution.

**Configuration Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `desired_concurrency` | `int` | Target concurrency level the pool aims to maintain | Varies by crawler |
| `min_concurrency` | `int` | Minimum concurrent tasks (lower bound) | Configuration-dependent |
| `max_concurrency` | `int` | Maximum concurrent tasks (upper bound) | Configuration-dependent |
| `max_tasks_per_minute` | `int` | Maximum tasks processed per minute | `Infinity` |

**Default Behavior:**
- HTTP-based crawlers: No default restrictions (scales based on system resources)
- Browser-based crawlers (Playwright): Default `desired_concurrency=1` due to browser resource requirements

**Example Usage:**

```python
# From tests showing various concurrency configurations
crawler = ParselCrawler(
    concurrency_settings=ConcurrencySettings(
        desired_concurrency=1,
        max_concurrency=1,
    )
)
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:160-161]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:328]()
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:201-203]()
- [tests/unit/crawlers/_parsel/test_parsel_crawler.py:106]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:95-98]()

### SystemStatus

The `SystemStatus` class monitors system resource usage (CPU, memory) to inform scaling decisions. It uses `Snapshotter` to collect resource metrics and determines whether the system can handle more concurrent tasks or needs to scale down. For details, see [System Monitoring](#7.2).

**Location:** Imported from `crawlee._autoscaling` [src/crawlee/_autoscaling/autoscaled_pool.py:19]()

**Responsibilities:**
- Monitor CPU utilization
- Track memory consumption
- Provide scaling recommendations (scale up, maintain, scale down)
- Prevent system overload

**Integration:**

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:467
system_status=SystemStatus(self._snapshotter)
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:27]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:467]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:19]()

### Snapshotter

The `Snapshotter` class performs periodic sampling of system resources to provide data for `SystemStatus`. It tracks CPU and memory metrics over time windows. For details, see [System Monitoring](#7.2).

**Location:** Created from configuration in `BasicCrawler`

**Initialization:**

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:465
self._snapshotter = Snapshotter.from_config(config)
```

The `Snapshotter` is also registered as a context manager that the crawler enters during its lifecycle:

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:738
self._snapshotter,
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:465]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:738]()

---

## Task Execution Flow

### Request Processing with Autoscaling

```mermaid
sequenceDiagram
    participant BC as BasicCrawler
    participant ASP as AutoscaledPool
    participant SS as SystemStatus
    participant TF as __run_task_function
    participant RQ as RequestQueue
    participant Handler as Request Handler
    
    BC->>ASP: run()
    
    loop Until finished
        ASP->>ASP: Check is_finished_function()
        ASP->>ASP: Check is_task_ready_function()
        
        ASP->>SS: getCurrentStatus()
        SS-->>ASP: Resource metrics
        
        alt Resources available & below max_concurrency
            ASP->>ASP: Scale up (create new task)
        else Resources constrained or at max
            ASP->>ASP: Maintain current level
        end
        
        ASP->>TF: Execute task
        TF->>RQ: fetch_next_request()
        RQ-->>TF: Request
        
        TF->>Handler: Process request
        Handler-->>TF: Complete
        
        TF-->>ASP: Task complete
        
        ASP->>ASP: Update active task count
    end
    
    ASP-->>BC: All tasks complete
```

**Diagram 2: Autoscaled Request Processing Sequence**

This sequence diagram illustrates how `AutoscaledPool` coordinates task execution, checking system status and managing concurrency dynamically.

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:752]()

### Callback Functions

The `AutoscaledPool` uses three callback functions provided by `BasicCrawler` to coordinate task execution:

#### run_task_function

**Purpose:** Execute a single task (process one request)

**Implementation:** `BasicCrawler.__run_task_function`

This function:
1. Fetches the next request from the request manager
2. Executes the request handler
3. Handles errors and retries
4. Updates statistics

#### is_task_ready_function

**Purpose:** Determine if a new task can be started

**Implementation:** `BasicCrawler.__is_task_ready_function`

Checks:
- Are there pending requests in the queue?
- Has `max_requests_per_crawl` been reached?
- Is the crawler stopping?

#### is_finished_function

**Purpose:** Determine if the crawl is complete

**Implementation:** `BasicCrawler.__is_finished_function`

Returns true when:
- No pending requests remain
- All active tasks have completed
- OR `max_requests_per_crawl` limit reached
- OR crawler stop was called

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:469-471]()

---

## Concurrency Configuration

### Configuring ConcurrencySettings

#### Method 1: Pass to Crawler Constructor

```python
from crawlee import ConcurrencySettings
from crawlee.crawlers import BeautifulSoupCrawler

crawler = BeautifulSoupCrawler(
    concurrency_settings=ConcurrencySettings(
        desired_concurrency=10,
        min_concurrency=5,
        max_concurrency=20
    )
)
```

#### Method 2: Use Crawler Defaults

Different crawler types have different default concurrency behaviors:

**HTTP-based crawlers** (BeautifulSoupCrawler, ParselCrawler, HttpCrawler):
- No explicit default concurrency settings
- AutoscaledPool scales based on system resources
- Generally allows higher concurrency due to lower resource requirements

**Browser-based crawlers** (PlaywrightCrawler):
- Default `desired_concurrency=1`
- Browser instances consume significant memory and CPU
- More conservative scaling to prevent system overload

```python
# From src/crawlee/crawlers/_playwright/_playwright_crawler.py:201-203
if 'concurrency_settings' not in kwargs or kwargs['concurrency_settings'] is None:
    kwargs['concurrency_settings'] = ConcurrencySettings(desired_concurrency=1)
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:160-161]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:280]()
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:201-203]()

### Concurrency and max_requests_per_crawl

The `max_requests_per_crawl` parameter limits the total number of requests processed, working in conjunction with concurrency settings:

```python
crawler = BeautifulSoupCrawler(
    concurrency_settings=ConcurrencySettings(max_concurrency=1),
    max_requests_per_crawl=3
)
```

**Interaction:**
- `max_concurrency` controls how many requests run simultaneously
- `max_requests_per_crawl` stops the crawler after processing N requests total
- Due to concurrency, the actual requests processed may slightly exceed `max_requests_per_crawl`

**Example from tests:**

```python
# From tests/unit/crawlers/_parsel/test_parsel_crawler.py:104-121
crawler = ParselCrawler(
    concurrency_settings=ConcurrencySettings(desired_concurrency=1, max_concurrency=1),
    max_requests_per_crawl=3,
)
# Only 3 out of 5 possible requests are processed
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:135-138]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:523-531]()
- [tests/unit/crawlers/_parsel/test_parsel_crawler.py:104-121]()

---

## Autoscaling Lifecycle

### Crawler Lifecycle Integration

```mermaid
stateDiagram-v2
    [*] --> Initialization
    
    Initialization --> ContextManagers: Enter context managers
    note right of ContextManagers
        - Snapshotter.__aenter__()
        - Statistics.__aenter__()
        - SessionPool.__aenter__()
    end note
    
    ContextManagers --> PoolRun: AutoscaledPool.run()
    
    state PoolRun {
        [*] --> CheckFinished
        
        CheckFinished --> Finished: is_finished_function() == True
        CheckFinished --> CheckReady: is_finished_function() == False
        
        CheckReady --> Wait: is_task_ready_function() == False
        CheckReady --> CheckSystem: is_task_ready_function() == True
        
        CheckSystem --> ScaleDecision: Query SystemStatus
        
        ScaleDecision --> ScaleUp: Resources available,<br/>below max_concurrency
        ScaleDecision --> Maintain: At limits or<br/>resources constrained
        
        ScaleUp --> ExecuteTask: Create new task
        Maintain --> ExecuteTask: Use existing capacity
        
        ExecuteTask --> CheckFinished: Task completes
        
        Wait --> CheckFinished: Delay
    }
    
    PoolRun --> EmitPersist: Emit PERSIST_STATE event
    EmitPersist --> ExitContexts: Exit context managers
    ExitContexts --> [*]
    
    note left of EmitPersist
        Allow components to
        persist state before
        shutdown
    end note
```

**Diagram 3: Autoscaling Lifecycle State Machine**

This state diagram shows how `AutoscaledPool` integrates into the crawler lifecycle, from initialization through shutdown.

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:729-756]()

### Context Manager Integration

The `AutoscaledPool` lifecycle is managed through async context managers in the crawler's `_run_crawler` method:

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:734-752
contexts_to_enter = [
    cm
    for cm in (
        event_manager,
        self._snapshotter,
        self._statistics,
        self._session_pool if self._use_session_pool else None,
        self._http_client,
        self._crawler_state_rec_task,
        *self._additional_context_managers,
    )
    if cm and getattr(cm, 'active', False) is False
]

async with AsyncExitStack() as exit_stack:
    for context in contexts_to_enter:
        await exit_stack.enter_async_context(context)

    await self._autoscaled_pool.run()
```

**Key Points:**
- `Snapshotter` is entered as a context manager before the pool runs
- This ensures resource monitoring is active throughout the crawl
- All context managers are properly exited even if errors occur
- The pool's `run()` method blocks until all tasks complete

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:729-756]()

---

## Recurring Task Management

The crawler uses `RecurringTask` to periodically log crawler status during execution. For details, see [Event System](#7.3).

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:473-475
self._crawler_state_rec_task = RecurringTask(
    func=self._crawler_state_task, delay=status_message_logging_interval
)
```

### RecurringTask Implementation

```mermaid
graph LR
    RT[RecurringTask] -->|start| CreateTask["asyncio.create_task()"]
    CreateTask --> Loop[Infinite Loop]
    Loop --> Execute["Execute func()"]
    Execute --> Sleep["asyncio.sleep(delay)"]
    Sleep --> Loop
    
    RT -->|stop| Cancel["task.cancel()"]
    Cancel --> Gather["await asyncio.gather()"]
    
    style RT fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Diagram 4: RecurringTask Execution Pattern**

The `RecurringTask` class provides a reusable pattern for periodic execution:

**Key Features:**
- Wraps a function to execute repeatedly with a fixed delay [src/crawlee/_utils/recurring_task.py:30-31]()
- Supports both sync and async functions [src/crawlee/_utils/recurring_task.py:55-56]()
- Context manager protocol for lifecycle management [src/crawlee/_utils/recurring_task.py:34-44]()
- Proper cancellation handling [src/crawlee/_utils/recurring_task.py:67-72]()

**Implementation highlights:**

```python
# From src/crawlee/_utils/recurring_task.py:44-54
async def _wrapper(self) -> None:
    sleep_time_secs = self.delay.total_seconds()
    while True:
        await self.func() if inspect.iscoroutinefunction(self.func) else self.func()
            except Exception:
                logger.exception('Recurring task `%s` failed; it will run again after the delay.', self._func_name)
        await asyncio.sleep(sleep_time_secs)
```

**Sources:**
- [src/crawlee/_utils/recurring_task.py:17-65]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:473-475]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:742]()
- [src/crawlee/_utils/recurring_task.py:30-31]()
- [src/crawlee/_utils/recurring_task.py:34-44]()
- [src/crawlee/_utils/recurring_task.py:55-56]()
- [src/crawlee/_utils/recurring_task.py:67-72]()

---

## System Resource Monitoring

### Snapshotter Configuration

The `Snapshotter` is created from the crawler's configuration:

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:465
self._snapshotter = Snapshotter.from_config(config)
```

**Configuration Source:**
The `config` object is obtained from the service locator:

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:366
config = self._service_locator.get_configuration()
```

**Purpose:**
- Sample CPU usage at regular intervals
- Track memory consumption trends
- Provide historical data for scaling decisions
- Enable `SystemStatus` to make informed recommendations

**Integration Flow:**

```mermaid
graph TD
    Config[Configuration] -->|from_config| Snapshotter
    Snapshotter -->|passed to| SystemStatus
    SystemStatus -->|queries| Snapshotter
    Snapshotter -->|provides| Metrics["CPU & Memory Metrics"]
    SystemStatus -->|uses metrics| ScaleDecision["Scaling Decision"]
    ScaleDecision -->|informs| AutoscaledPool
    
    style Snapshotter fill:#fff4e1,stroke:#333,stroke-width:2px
    style SystemStatus fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Diagram 5: Resource Monitoring Flow**

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:366]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:465]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:467]()

---

## Practical Examples

### Example 1: Low Concurrency for Browser Crawling

Browser-based crawling with strict concurrency limits to conserve memory:

```python
from crawlee import ConcurrencySettings
from crawlee.crawlers import PlaywrightCrawler

crawler = PlaywrightCrawler(
    concurrency_settings=ConcurrencySettings(
        desired_concurrency=1,
        max_concurrency=1
    )
)
```

**Use Case:** Prevents multiple browser instances from overwhelming system resources.

**Sources:**
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:335-339]()

### Example 2: High Concurrency for HTTP Crawling

HTTP-based crawling with higher concurrency for throughput:

```python
from crawlee import ConcurrencySettings
from crawlee.crawlers import HttpCrawler

crawler = HttpCrawler(
    concurrency_settings=ConcurrencySettings(
        desired_concurrency=10,
        max_concurrency=20
    )
)
```

**Use Case:** Maximizes throughput for lightweight HTTP requests without browser overhead.

### Example 3: Testing with Fixed Concurrency

Testing scenarios often use `max_concurrency=1` to ensure deterministic execution:

```python
from crawlee import ConcurrencySettings
from crawlee.crawlers import ParselCrawler

crawler = ParselCrawler(
    concurrency_settings=ConcurrencySettings(
        desired_concurrency=1,
        max_concurrency=1
    ),
    max_requests_per_crawl=3
)
```

**Use Case:** Ensures requests are processed sequentially for accurate test assertions.

**Sources:**
- [tests/unit/crawlers/_parsel/test_parsel_crawler.py:104-109]()
- [tests/unit/crawlers/_beautifulsoup/test_beautifulsoup_crawler.py:84-88]()
- [tests/unit/crawlers/_http/test_http_crawler.py:383-385]()

---

## Summary

### Component Responsibilities

| Component | Responsibility | Key Methods/Properties |
|-----------|---------------|------------------------|
| `AutoscaledPool` | Task orchestration, concurrency management | `run()`, callbacks |
| `ConcurrencySettings` | Configuration bounds | `desired_concurrency`, `min_concurrency`, `max_concurrency`, `max_tasks_per_minute` |
| `SystemStatus` | Resource monitoring, scaling decisions | Status queries |
| `Snapshotter` | Resource metric collection | `from_config()`, sampling |
| `RecurringTask` | Periodic execution | `start()`, `stop()` |

### Integration Points

1. **BasicCrawler Construction** ([src/crawlee/crawlers/_basic/_basic_crawler.py:465-472]())
   - Creates `Snapshotter` from configuration
   - Instantiates `AutoscaledPool` with system status and callbacks
   - Registers recurring tasks for status logging

2. **Crawler Execution** ([src/crawlee/crawlers/_basic/_basic_crawler.py:752]())
   - Enters context managers (including `Snapshotter`)
   - Calls `AutoscaledPool.run()` to begin task orchestration
   - Waits for completion or cancellation

3. **Task Processing** (via callback functions)
   - `run_task_function`: Fetches and processes individual requests
   - `is_task_ready_function`: Checks if new tasks can be started
   - `is_finished_function`: Determines crawl completion

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:27]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:465-475]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:729-756]()

---

# Page: AutoscaledPool

# AutoscaledPool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/scaling_crawlers.mdx](docs/guides/scaling_crawlers.mdx)
- [src/crawlee/_autoscaling/autoscaled_pool.py](src/crawlee/_autoscaling/autoscaled_pool.py)
- [src/crawlee/_utils/context.py](src/crawlee/_utils/context.py)
- [src/crawlee/_utils/recurring_task.py](src/crawlee/_utils/recurring_task.py)
- [tests/unit/_autoscaling/test_autoscaled_pool.py](tests/unit/_autoscaling/test_autoscaled_pool.py)
- [tests/unit/_utils/test_recurring_task.py](tests/unit/_utils/test_recurring_task.py)

</details>



The `AutoscaledPool` manages a pool of asynchronous resource-intensive tasks executed in parallel with dynamic concurrency adjustment based on system resource availability. It continuously monitors CPU, memory, event loop delay, and client errors to automatically scale the number of concurrent tasks up or down, ensuring optimal resource utilization without overloading the system.

This component is used internally by `BasicCrawler` to manage request processing concurrency. For information about the system monitoring that informs autoscaling decisions, see [System Monitoring](#7.2). For the event system used by recurring tasks, see [Event System](#7.3).

## Purpose and Responsibilities

The `AutoscaledPool` serves three primary functions:

1. **Task Orchestration** - Launches and tracks worker tasks, ensuring the desired concurrency level is maintained
2. **Dynamic Scaling** - Adjusts concurrency based on real-time system resource utilization
3. **Lifecycle Management** - Handles task completion, exception propagation, graceful shutdown, and abort scenarios

The pool operates on three user-provided callback functions that define task execution logic, readiness conditions, and termination criteria.

Sources: [src/crawlee/_autoscaling/autoscaled_pool.py:39-44]()

## Core Architecture

```mermaid
graph TB
    subgraph "AutoscaledPool"
        AP[AutoscaledPool<br/>Main orchestrator]
        
        subgraph "Configuration"
            CS[ConcurrencySettings<br/>min/max/desired<br/>max_tasks_per_minute]
        end
        
        subgraph "Callback Functions"
            RTF["run_task_function()<br/>Task execution logic"]
            ITRF["is_task_ready_function()<br/>Task readiness check"]
            IFF["is_finished_function()<br/>Completion condition"]
        end
        
        subgraph "Internal State"
            Run[_AutoscaledPoolRun<br/>worker_tasks<br/>worker_tasks_updated<br/>cleanup_done<br/>result]
            DC[_desired_concurrency<br/>Current target]
        end
        
        subgraph "Recurring Tasks"
            AST["_autoscale_task<br/>RecurringTask<br/>10s interval"]
            LST["_log_system_status_task<br/>RecurringTask<br/>60s interval"]
        end
        
        subgraph "Worker Management"
            Orch["_worker_task_orchestrator()<br/>Launches workers"]
            WT1["_worker_task() #1"]
            WT2["_worker_task() #2"]
            WTN["_worker_task() #N"]
            Reap["_reap_worker_task()<br/>Cleanup handler"]
        end
    end
    
    SS[SystemStatus<br/>Resource monitoring]
    
    AP --> CS
    AP --> RTF
    AP --> ITRF
    AP --> IFF
    AP --> Run
    AP --> DC
    
    AP --> AST
    AP --> LST
    
    AST --> SS
    LST --> SS
    
    AP --> Orch
    Orch --> ITRF
    Orch --> IFF
    Orch --> SS
    
    Orch --> WT1
    Orch --> WT2
    Orch --> WTN
    
    WT1 --> RTF
    WT2 --> RTF
    WTN --> RTF
    
    WT1 --> Reap
    WT2 --> Reap
    WTN --> Reap
    
    Reap --> Run
```

Sources: [src/crawlee/_autoscaling/autoscaled_pool.py:28-36](), [src/crawlee/_autoscaling/autoscaled_pool.py:64-103](), [src/crawlee/_autoscaling/autoscaled_pool.py:213-260]()

## Initialization and Configuration

### Constructor Parameters

The `AutoscaledPool.__init__()` method requires several key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `system_status` | `SystemStatus` | Provides system utilization data (CPU, memory, event loop, client errors) |
| `concurrency_settings` | `ConcurrencySettings \| None` | Configuration for min/max/desired concurrency and rate limits |
| `run_task_function` | `Callable[[], Awaitable]` | The actual async function that performs each task |
| `is_task_ready_function` | `Callable[[], Awaitable[bool]]` | Returns whether a task is ready to be executed |
| `is_finished_function` | `Callable[[], Awaitable[bool]]` | Returns whether the pool should terminate |

### ConcurrencySettings Fields

```python
ConcurrencySettings(
    min_concurrency: int = 1,
    max_concurrency: int = 200,
    desired_concurrency: int | None = None,  # Defaults to min_concurrency
    max_tasks_per_minute: float = float('inf')
)
```

Sources: [src/crawlee/_autoscaling/autoscaled_pool.py:64-87]()

## Task Orchestration Flow

```mermaid
sequenceDiagram
    participant User
    participant AP as AutoscaledPool
    participant Orch as _worker_task_orchestrator
    participant SS as SystemStatus
    participant ITRF as is_task_ready_function
    participant IFF as is_finished_function
    participant WT as _worker_task
    participant RTF as run_task_function
    
    User->>AP: run()
    AP->>AP: Create _AutoscaledPoolRun
    AP->>AP: Start _autoscale_task
    AP->>AP: Start _log_system_status_task
    AP->>Orch: asyncio.create_task()
    
    loop Until finished or aborted
        Orch->>IFF: await is_finished_function()
        IFF-->>Orch: False (not finished)
        
        Orch->>SS: get_current_system_info()
        SS-->>Orch: SystemInfo (is_system_idle)
        
        alt System overloaded
            Orch->>Orch: Skip scheduling
        else At desired concurrency
            Orch->>Orch: Skip scheduling
        else Task ready
            Orch->>ITRF: await is_task_ready_function()
            ITRF-->>Orch: True
            
            Orch->>WT: asyncio.create_task(_worker_task)
            WT->>RTF: await run_task_function()
            RTF-->>WT: Task complete
            WT->>Orch: Done callback
            Orch->>Orch: _reap_worker_task()
        end
        
        Orch->>Orch: Wait for worker_tasks_updated (0.5s timeout)
    end
    
    Orch->>IFF: await is_finished_function()
    IFF-->>Orch: True
    Orch->>Orch: Wait for all worker tasks
    Orch-->>AP: Orchestrator complete
    AP-->>User: run() returns
```

Sources: [src/crawlee/_autoscaling/autoscaled_pool.py:213-260](), [src/crawlee/_autoscaling/autoscaled_pool.py:275-285]()

## Autoscaling Mechanism

### Scaling Decision Logic

The `_autoscale()` method runs every 10 seconds and makes scaling decisions based on:

1. **Current System Load** - Retrieved from `SystemStatus.get_historical_system_info()`
2. **Current vs Desired Concurrency** - Compares actual running tasks to target concurrency
3. **Min/Max Boundaries** - Respects configured limits

```mermaid
graph TD
    Start["_autoscale() called<br/>(every 10s)"]
    Start --> GetStatus["status = system_status.<br/>get_historical_system_info()"]
    
    GetStatus --> CalcMin["min_current = floor(0.9 * desired_concurrency)"]
    
    CalcMin --> CheckScaleUp{"Is system idle AND<br/>desired < max AND<br/>current >= min_current?"}
    
    CheckScaleUp -->|Yes| ScaleUp["Scale Up:<br/>step = ceil(0.05 * desired)<br/>desired = min(max, desired + step)"]
    CheckScaleUp -->|No| CheckScaleDown{"Is system NOT idle AND<br/>desired > min?"}
    
    CheckScaleDown -->|Yes| ScaleDown["Scale Down:<br/>step = ceil(0.05 * desired)<br/>desired = max(min, desired - step)"]
    CheckScaleDown -->|No| NoChange["No Change"]
    
    ScaleUp --> End
    ScaleDown --> End
    NoChange --> End
```

Sources: [src/crawlee/_autoscaling/autoscaled_pool.py:184-202]()

### Autoscaling Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `_AUTOSCALE_INTERVAL` | 10 seconds | How often scaling decisions are made |
| `_DESIRED_CONCURRENCY_RATIO` | 0.9 | Minimum ratio of desired concurrency that must be reached before allowing scale-up |
| `_SCALE_UP_STEP_RATIO` | 0.05 | Fraction of desired concurrency to add when scaling up |
| `_SCALE_DOWN_STEP_RATIO` | 0.05 | Fraction of desired concurrency to remove when scaling down |
| `_TASK_TIMEOUT` | None | Optional timeout for individual tasks (not enforced by default) |

The `_DESIRED_CONCURRENCY_RATIO` ensures that the pool actually utilizes increased capacity before requesting more. For example, if desired concurrency is 10, the current concurrency must reach at least 9 before the pool will scale up further.

Sources: [src/crawlee/_autoscaling/autoscaled_pool.py:46-62]()

## Lifecycle Management

### Run Lifecycle

```mermaid
stateDiagram-v2
    [*] --> NotRunning
    
    NotRunning --> Running: run() called
    
    state Running {
        [*] --> StartingUp
        StartingUp --> Orchestrating: Start recurring tasks<br/>Start orchestrator
        
        state Orchestrating {
            [*] --> CheckingFinished
            CheckingFinished --> LaunchingTasks: Not finished
            LaunchingTasks --> CheckingFinished: Worker task launched
            CheckingFinished --> Finished: is_finished_function() = True
        }
        
        Orchestrating --> Aborting: abort() called
        Orchestrating --> ExceptionThrown: Worker task exception
        Orchestrating --> Finished: Normal completion
        
        Aborting --> Cleanup
        ExceptionThrown --> Cleanup
        Finished --> Cleanup
        
        Cleanup --> [*]: All workers complete
    }
    
    Running --> NotRunning: Cleanup done
    NotRunning --> [*]
```

### Key Lifecycle Methods

**`run()` - Main Entry Point**
- Creates an `_AutoscaledPoolRun` instance to track the current run [src/crawlee/_autoscaling/autoscaled_pool.py:114]()
- Starts recurring tasks for autoscaling and logging [src/crawlee/_autoscaling/autoscaled_pool.py:119-120]()
- Launches the orchestrator task [src/crawlee/_autoscaling/autoscaled_pool.py:122-124]()
- Waits for the run to complete (via `run.result`) [src/crawlee/_autoscaling/autoscaled_pool.py:127]()
- Handles cleanup on normal completion, abort, or exception [src/crawlee/_autoscaling/autoscaled_pool.py:128-155]()

**`abort()` - Emergency Stop**
- Sets an `AbortError` exception on `run.result` [src/crawlee/_autoscaling/autoscaled_pool.py:161]()
- Cancels the orchestrator and all worker tasks [src/crawlee/_autoscaling/autoscaled_pool.py:129-133]()
- Waits for cleanup to complete [src/crawlee/_autoscaling/autoscaled_pool.py:162]()

**`pause()` / `resume()` - Temporary Suspension**
- `pause()` sets `_is_paused = True`, preventing new tasks from launching [src/crawlee/_autoscaling/autoscaled_pool.py:166]()
- `resume()` sets `_is_paused = False`, allowing task scheduling to continue [src/crawlee/_autoscaling/autoscaled_pool.py:168]()
- Existing tasks continue running during pause

Sources: [src/crawlee/_autoscaling/autoscaled_pool.py:105-166]()

## Worker Task Management

### Internal Run State

The `_AutoscaledPoolRun` class tracks the state of a single pool run:

```python
class _AutoscaledPoolRun:
    worker_tasks: list[asyncio.Task]           # Currently executing tasks
    worker_tasks_updated: asyncio.Event        # Signals task list changes
    cleanup_done: asyncio.Event                # Signals cleanup completion
    result: asyncio.Future                     # Overall run result or exception
```

Sources: [src/crawlee/_autoscaling/autoscaled_pool.py:28-36]()

### Worker Task Reaping

The `_reap_worker_task()` callback is invoked when a worker task completes:

1. **Notify Orchestrator** - Sets `worker_tasks_updated` event [src/crawlee/_autoscaling/autoscaled_pool.py:268]()
2. **Remove from List** - Removes task from `run.worker_tasks` [src/crawlee/_autoscaling/autoscaled_pool.py:269]()
3. **Exception Handling** - If task raised an exception and run is still active, propagates it via `run.result.set_exception()` [src/crawlee/_autoscaling/autoscaled_pool.py:270-272]()

This ensures that exceptions in any worker task immediately stop the pool and propagate to the caller.

Sources: [src/crawlee/_autoscaling/autoscaled_pool.py:262-273]()

## Rate Limiting

When `max_tasks_per_minute` is set in `ConcurrencySettings`, the orchestrator introduces a delay after launching each task:

```python
if math.isfinite(self._max_tasks_per_minute):
    await asyncio.sleep(60 / self._max_tasks_per_minute)
```

For example, `max_tasks_per_minute=120` results in a 0.5-second delay between task launches, effectively rate-limiting to 2 tasks per second.

Sources: [src/crawlee/_autoscaling/autoscaled_pool.py:239-240](), [tests/unit/_autoscaling/test_autoscaled_pool.py:283-311]()

## Integration with Crawlee

The `AutoscaledPool` is used by `BasicCrawler` to manage request processing:

```mermaid
graph LR
    BC[BasicCrawler]
    AP[AutoscaledPool]
    SS[SystemStatus]
    RQ[RequestQueue]
    
    BC -->|Creates and configures| AP
    BC -->|Provides SystemStatus| SS
    AP -->|Monitors resources via| SS
    
    AP -->|run_task_function| RH[Request Handler<br/>User processing logic]
    AP -->|is_task_ready_function| Check[Check if request<br/>available in queue]
    AP -->|is_finished_function| Done[Check if crawl<br/>is complete]
    
    Check --> RQ
    RH --> RQ
```

In this integration:
- `run_task_function` executes the request processing pipeline
- `is_task_ready_function` checks if there's a request ready to process
- `is_finished_function` determines if the crawl is complete
- `SystemStatus` provides real-time resource metrics for scaling decisions

Sources: [src/crawlee/_autoscaling/autoscaled_pool.py:1]()

## Usage Example Pattern

While `AutoscaledPool` is primarily used internally, understanding its pattern is useful:

```python
async def process_item():
    # Perform resource-intensive work
    await asyncio.sleep(0.1)

async def is_item_ready() -> bool:
    # Check if there's work to do
    return queue.has_items()

async def is_complete() -> bool:
    # Check if all work is done
    return queue.is_empty()

pool = AutoscaledPool(
    system_status=system_status,
    run_task_function=process_item,
    is_task_ready_function=is_item_ready,
    is_finished_function=is_complete,
    concurrency_settings=ConcurrencySettings(
        min_concurrency=1,
        desired_concurrency=5,
        max_concurrency=20,
    ),
)

await pool.run()  # Blocks until complete
```

Sources: [tests/unit/_autoscaling/test_autoscaled_pool.py:38-63]()

## Testing Considerations

### Test Isolation

Tests for `AutoscaledPool` often require:
- Mocking `SystemStatus` to control scaling behavior [tests/unit/_autoscaling/test_autoscaled_pool.py:28-30]()
- Using `monkeypatch` to adjust timing constants for faster tests
- The `@pytest.mark.run_alone` decorator for tests sensitive to system load [tests/unit/_autoscaling/test_autoscaled_pool.py:38]()

### Key Test Scenarios

| Scenario | Purpose |
|----------|---------|
| Concurrent execution | Verifies tasks run in parallel up to desired concurrency |
| Abort functionality | Ensures graceful cancellation of in-flight tasks |
| Exception propagation | Confirms exceptions in workers stop the pool |
| Autoscaling behavior | Tests scale-up and scale-down based on system load |
| Rate limiting | Validates `max_tasks_per_minute` enforcement |
| Multiple runs | Ensures pool can be reused for multiple `run()` calls |

Sources: [tests/unit/_autoscaling/test_autoscaled_pool.py:37-341]()

## Logging and Monitoring

The pool logs its state every 60 seconds via `_log_system_status()`:

```
current_concurrency = 5; desired_concurrency = 8; 
cpu_ratio = 0.45/0.90; memory_ratio = 0.60/0.90; ...
```

This provides visibility into:
- Current number of running tasks
- Target concurrency level
- System resource utilization vs limits

Sources: [src/crawlee/_autoscaling/autoscaled_pool.py:204-211](), [src/crawlee/_autoscaling/autoscaled_pool.py:49-50]()

---

# Page: System Monitoring

# System Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/_autoscaling/_types.py](src/crawlee/_autoscaling/_types.py)
- [src/crawlee/_autoscaling/snapshotter.py](src/crawlee/_autoscaling/snapshotter.py)
- [src/crawlee/_utils/models.py](src/crawlee/_utils/models.py)
- [src/crawlee/_utils/system.py](src/crawlee/_utils/system.py)
- [src/crawlee/configuration.py](src/crawlee/configuration.py)
- [src/crawlee/events/_event_manager.py](src/crawlee/events/_event_manager.py)
- [src/crawlee/events/_local_event_manager.py](src/crawlee/events/_local_event_manager.py)
- [src/crawlee/events/_types.py](src/crawlee/events/_types.py)
- [tests/unit/_autoscaling/test_snapshotter.py](tests/unit/_autoscaling/test_snapshotter.py)
- [tests/unit/_autoscaling/test_system_status.py](tests/unit/_autoscaling/test_system_status.py)
- [tests/unit/_utils/test_system.py](tests/unit/_utils/test_system.py)
- [tests/unit/events/test_event_manager.py](tests/unit/events/test_event_manager.py)
- [tests/unit/events/test_local_event_manager.py](tests/unit/events/test_local_event_manager.py)
- [tests/unit/test_configuration.py](tests/unit/test_configuration.py)

</details>



## Purpose and Scope

The System Monitoring subsystem tracks system resource usage (CPU, memory, event loop, and client API) to enable dynamic scaling decisions in `AutoscaledPool`. It consists of the `Snapshotter` class for capturing resource snapshots at regular intervals, and the `SystemStatus` class for evaluating whether the system is overloaded based on historical and current snapshots.

For information about how monitoring data is used to adjust concurrency, see [Deployment Targets](#8.1). For details about the event infrastructure that delivers system information, see [Event System](#8.3).

**Sources:** [src/crawlee/_autoscaling/snapshotter.py:1-60](), [tests/unit/_autoscaling/test_snapshotter.py:1-30]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Event Sources"
        LEM["LocalEventManager<br/>Emits SYSTEM_INFO events"]
        ELTask["RecurringTask<br/>_EVENT_LOOP_SNAPSHOT_INTERVAL<br/>500ms"]
        ClientTask["RecurringTask<br/>_CLIENT_SNAPSHOT_INTERVAL<br/>1000ms"]
    end
    
    subgraph "Snapshotter"
        Snapshotter["Snapshotter"]
        
        subgraph "Snapshot Storage"
            CPUList["_cpu_snapshots<br/>SortedSnapshotList[CpuSnapshot]"]
            MemList["_memory_snapshots<br/>SortedSnapshotList[MemorySnapshot]"]
            ELList["_event_loop_snapshots<br/>SortedSnapshotList[EventLoopSnapshot]"]
            ClientList["_client_snapshots<br/>SortedSnapshotList[ClientSnapshot]"]
        end
        
        Pruner["_prune_snapshots()<br/>Removes snapshots older than<br/>_SNAPSHOT_HISTORY (30s)"]
    end
    
    subgraph "SystemStatus"
        SS["SystemStatus"]
        CurrentInfo["get_current_system_info()<br/>Latest snapshot only"]
        HistoricalInfo["get_historical_system_info()<br/>Aggregates max_snapshot_age"]
        Overload["_is_cpu_overloaded()<br/>_is_memory_overloaded()<br/>_is_event_loop_overloaded()<br/>_is_client_overloaded()"]
    end
    
    subgraph "Configuration"
        Config["Configuration<br/>max_used_cpu_ratio: 0.95<br/>max_used_memory_ratio: 0.9<br/>max_event_loop_delay: 50ms<br/>max_client_errors: 1<br/>memory_mbytes or available_memory_ratio"]
    end
    
    LEM -->|"Event.SYSTEM_INFO"| Snapshotter
    ELTask -->|"Periodic"| Snapshotter
    ClientTask -->|"Periodic"| Snapshotter
    
    Snapshotter --> CPUList
    Snapshotter --> MemList
    Snapshotter --> ELList
    Snapshotter --> ClientList
    
    Snapshotter --> Pruner
    
    CPUList --> SS
    MemList --> SS
    ELList --> SS
    ClientList --> SS
    
    SS --> CurrentInfo
    SS --> HistoricalInfo
    SS --> Overload
    
    Config -.->|"Thresholds"| Snapshotter
    Config -.->|"Thresholds"| SS
```

**Sources:** [src/crawlee/_autoscaling/snapshotter.py:45-174](), [tests/unit/_autoscaling/test_system_status.py:1-50]()

## Snapshotter

The `Snapshotter` class is responsible for capturing and storing system resource snapshots at predefined intervals. It maintains four types of snapshots in sorted lists and automatically prunes old snapshots to maintain a rolling history window.

### Initialization and Lifecycle

```mermaid
graph LR
    Create["Snapshotter.from_config()"] --> Enter["__aenter__()"]
    Enter --> Subscribe["Subscribe to Event.SYSTEM_INFO"]
    Subscribe --> StartTasks["Start RecurringTasks"]
    StartTasks --> Active["Active State"]
    Active --> Exit["__aexit__()"]
    Exit --> Unsubscribe["Unsubscribe from events"]
    Unsubscribe --> StopTasks["Stop RecurringTasks"]
```

The `Snapshotter` is typically initialized using the class method `from_config()` [src/crawlee/_autoscaling/snapshotter.py:118-142](), which reads configuration parameters and computes the maximum memory size based on either `memory_mbytes` (fixed) or `available_memory_ratio` (dynamic scaling).

| Configuration Parameter | Default | Purpose |
|------------------------|---------|---------|
| `max_used_cpu_ratio` | 0.95 | CPU usage threshold for overload detection |
| `max_used_memory_ratio` | 0.9 | Memory usage threshold relative to max_memory_size |
| `max_event_loop_delay` | 50ms | Maximum acceptable event loop delay |
| `max_client_errors` | 1 | Maximum rate limit errors (HTTP 429) per snapshot interval |
| `memory_mbytes` or `available_memory_ratio` | 0.25 | Fixed memory limit or ratio of system memory |

**Sources:** [src/crawlee/_autoscaling/snapshotter.py:72-142](), [src/crawlee/configuration.py:114-188](), [tests/unit/_autoscaling/test_snapshotter.py:85-90]()

### Snapshot Collection Mechanisms

The `Snapshotter` collects snapshots through three mechanisms:

1. **Event-Driven (CPU and Memory)**: Listens to `Event.SYSTEM_INFO` from `LocalEventManager` [src/crawlee/_autoscaling/snapshotter.py:169-171]()
2. **Periodic (Event Loop)**: Uses `RecurringTask` with 500ms interval [src/crawlee/_autoscaling/snapshotter.py:54-55]()
3. **Periodic (Client)**: Uses `RecurringTask` with 1000ms interval [src/crawlee/_autoscaling/snapshotter.py:57-58]()

```mermaid
sequenceDiagram
    participant LEM as LocalEventManager
    participant Snapshotter
    participant ELTask as EventLoopRecurringTask
    participant ClientTask as ClientRecurringTask
    
    Note over LEM: Every system_info_interval
    LEM->>Snapshotter: emit(Event.SYSTEM_INFO)
    Snapshotter->>Snapshotter: _snapshot_cpu()
    Snapshotter->>Snapshotter: _snapshot_memory()
    Snapshotter->>Snapshotter: _prune_snapshots()
    
    Note over ELTask: Every 500ms
    ELTask->>Snapshotter: _snapshot_event_loop()
    Snapshotter->>Snapshotter: Calculate delay
    Snapshotter->>Snapshotter: _prune_snapshots()
    
    Note over ClientTask: Every 1000ms
    ClientTask->>Snapshotter: _snapshot_client()
    Snapshotter->>Snapshotter: Get rate limit errors
    Snapshotter->>Snapshotter: _prune_snapshots()
```

**Sources:** [src/crawlee/_autoscaling/snapshotter.py:159-198](), [src/crawlee/_utils/recurring_task.py:18-72](), [tests/unit/_autoscaling/test_snapshotter.py:92-110]()

### Retrieving Snapshot Samples

The `Snapshotter` provides methods to retrieve samples of each snapshot type, optionally filtered by duration:

| Method | Returns | Duration Parameter |
|--------|---------|-------------------|
| `get_cpu_sample(duration)` | `list[CpuSnapshot]` | Optional timespan from latest snapshot |
| `get_memory_sample(duration)` | `list[MemorySnapshot]` | Optional timespan from latest snapshot |
| `get_event_loop_sample(duration)` | `list[EventLoopSnapshot]` | Optional timespan from latest snapshot |
| `get_client_sample(duration)` | `list[ClientSnapshot]` | Optional timespan from latest snapshot |

When `duration` is `None`, all snapshots in the history window are returned. When specified, only snapshots within `duration` from the latest snapshot are returned [src/crawlee/_autoscaling/snapshotter.py:252-262]().

**Sources:** [src/crawlee/_autoscaling/snapshotter.py:200-262](), [tests/unit/_autoscaling/test_snapshotter.py:158-194]()

## Snapshot Types

### CpuSnapshot

Captures CPU usage information from `EventSystemInfoData` emitted by `LocalEventManager`.

| Field | Type | Description |
|-------|------|-------------|
| `used_ratio` | `float` | Current CPU utilization ratio (0.0-1.0) |
| `max_used_ratio` | `float` | Threshold for overload detection |
| `created_at` | `datetime` | Timestamp of the snapshot |
| `is_overloaded` | `bool` (property) | True if `used_ratio > max_used_ratio` |

The CPU snapshot logic is straightforward: it reads the `cpu_info.used_ratio` from the event data and compares it to the configured maximum [src/crawlee/_autoscaling/snapshotter.py:264-283]().

**Sources:** [src/crawlee/_autoscaling/_types.py:73-89](), [src/crawlee/_autoscaling/snapshotter.py:264-283]()

### MemorySnapshot

Captures memory usage with support for both fixed and dynamic memory limits, as well as system-wide memory tracking.

| Field | Type | Description |
|-------|------|-------------|
| `current_size` | `ByteSize` | Memory usage of the current Python process and its children. |
| `max_memory_size` | `ByteSize` | The maximum memory that can be used by `AutoscaledPool`. |
| `max_used_memory_ratio` | `float` | The maximum acceptable ratio of `current_size` to `max_memory_size`. |
| `system_wide_used_size` | `ByteSize \| None` | Memory usage of all processes, within the scope `system_wide_memory_size` covers. |
| `system_wide_memory_size` | `ByteSize \| None` | Total memory available to this process, which is the memory limit where one applies. |
| `created_at` | `datetime` | Timestamp of the snapshot |
| `is_overloaded` | `bool` (property) | Overload detection logic |

The overload detection uses a two-tier approach [src/crawlee/_autoscaling/_types.py:114-122]():
1. **System-wide check**: If system-wide memory utilization exceeds `SYSTEM_WIDE_MEMORY_OVERLOAD_THRESHOLD` (0.97), the snapshot is overloaded
2. **Process check**: If `current_size / max_memory_size > max_used_memory_ratio`, the snapshot is overloaded

Memory snapshot creation handles both fixed memory limits (`ByteSize`) and dynamic limits (`Ratio`) [src/crawlee/_autoscaling/snapshotter.py:285-344]():

- When `max_memory_size` is `Ratio`: Dynamically calculates limit as `total_system_memory * ratio`
- When `max_memory_size` is `ByteSize`: Uses fixed limit

**Sources:** [src/crawlee/_autoscaling/_types.py:92-123](), [src/crawlee/_autoscaling/snapshotter.py:285-344](), [tests/unit/_autoscaling/test_snapshotter.py:112-138](), [tests/unit/_autoscaling/test_system_status.py:217-253]()

### EventLoopSnapshot

Measures event loop latency by comparing expected interval to actual elapsed time.

| Field | Type | Description |
|-------|------|-------------|
| `delay` | `timedelta` | The current delay of the event loop. |
| `max_delay` | `timedelta` | The maximum delay that is considered acceptable. |
| `created_at` | `datetime` | Timestamp of the snapshot |
| `max_delay_exceeded` | `timedelta` (property) | Amount delay exceeds threshold (or 0) |
| `is_overloaded` | `bool` (property) | True if `delay > max_delay` |

The event loop delay calculation [src/crawlee/_autoscaling/snapshotter.py:346-365]():

```python
event_loop_delay = (
    current_snapshot.created_at - 
    previous_snapshot.created_at - 
    _EVENT_LOOP_SNAPSHOT_INTERVAL
)
```

This measures how much longer the actual interval was compared to the expected 500ms interval. A longer interval indicates the event loop is busy processing other tasks.

**Sources:** [src/crawlee/_autoscaling/_types.py:125-146](), [src/crawlee/_autoscaling/snapshotter.py:346-365](), [tests/unit/_autoscaling/test_snapshotter.py:139-143]()

### ClientSnapshot

Tracks rate limit errors (HTTP 429) from storage client operations.

| Field | Type | Description |
|-------|------|-------------|
| `error_count` | `int` | The number of errors (HTTP 429) that occurred. |
| `new_error_count` | `int` | The number of new errors (HTTP 429) that occurred since the last snapshot. |
| `max_error_count` | `int` | The maximum number of errors that is considered acceptable. |
| `created_at` | `datetime` | Timestamp of the snapshot |
| `is_overloaded` | `bool` (property) | True if `new_error_count > max_error_count` |

Only rate limit errors after the 2nd retry are counted (`_CLIENT_RATE_LIMIT_ERROR_RETRY_COUNT = 2`) [src/crawlee/_autoscaling/snapshotter.py:69-70](), as earlier errors may be random spikes rather than sustained overload [src/crawlee/_autoscaling/snapshotter.py:367-389]().

**Sources:** [src/crawlee/_autoscaling/_types.py:149-168](), [src/crawlee/_autoscaling/snapshotter.py:367-389](), [tests/unit/_autoscaling/test_snapshotter.py:145-156]()

## SystemStatus

The `SystemStatus` class evaluates system load by analyzing snapshots from the `Snapshotter`. It provides both current (latest snapshot only) and historical (time-windowed) system information.

### Initialization

```python
system_status = SystemStatus(
    snapshotter,
    max_snapshot_age=timedelta(seconds=10),  # History window
    cpu_overload_threshold=0.6,              # 60% of snapshots
    memory_overload_threshold=0.6,
    event_loop_overload_threshold=0.6,
    client_overload_threshold=0.6,
)
```

The threshold parameters define the maximum acceptable ratio of overloaded snapshots to total snapshots within a time window. A ratio above the threshold means the resource is considered overloaded [tests/unit/_autoscaling/test_system_status.py:77-85]().

**Sources:** [tests/unit/_autoscaling/test_system_status.py:36-43](), [tests/unit/_autoscaling/test_system_status.py:77-95]()

### Load Evaluation Methods

```mermaid
graph TB
    subgraph "SystemStatus Public API"
        GetCurrent["get_current_system_info()<br/>Returns SystemInfo"]
        GetHistorical["get_historical_system_info()<br/>Returns SystemInfo"]
    end
    
    subgraph "Internal Evaluation Methods"
        IsCPU["_is_cpu_overloaded()<br/>Returns LoadRatioInfo"]
        IsMem["_is_memory_overloaded()<br/>Returns LoadRatioInfo"]
        IsEL["_is_event_loop_overloaded()<br/>Returns LoadRatioInfo"]
        IsClient["_is_client_overloaded()<br/>Returns LoadRatioInfo"]
    end
    
    subgraph "Snapshot Analysis"
        GetSample["Get snapshots from Snapshotter"]
        Filter["Filter by max_snapshot_age"]
        Count["Count overloaded vs total"]
        Ratio["Calculate actual_ratio"]
        Compare["Compare to limit_ratio"]
    end
    
    GetCurrent --> IsCPU
    GetCurrent --> IsMem
    GetCurrent --> IsEL
    GetCurrent --> IsClient
    
    GetHistorical --> IsCPU
    GetHistorical --> IsMem
    GetHistorical --> IsEL
    GetHistorical --> IsClient
    
    IsCPU --> GetSample
    GetSample --> Filter
    Filter --> Count
    Count --> Ratio
    Ratio --> Compare
```

#### Current vs Historical Analysis

| Method | Scope | Use Case |
|--------|-------|----------|
| `get_current_system_info()` | Latest snapshot only | Immediate overload detection |
| `get_historical_system_info()` | Snapshots within `max_snapshot_age` | Trend-based scaling decisions |

For historical analysis, the overload ratio is calculated as [tests/unit/_autoscaling/test_system_status.py:183-191]():

```
actual_ratio = overloaded_snapshot_count / total_snapshot_count
is_overloaded = actual_ratio > threshold
```

**Sources:** [tests/unit/_autoscaling/test_system_status.py:77-191]()

### LoadRatioInfo and SystemInfo

The evaluation methods return structured information about system load:

```mermaid
classDiagram
    class LoadRatioInfo {
        +float limit_ratio
        +float actual_ratio
        +bool is_overloaded
    }
    
    class SystemInfo {
        +LoadRatioInfo cpu_info
        +LoadRatioInfo memory_info
        +LoadRatioInfo event_loop_info
        +LoadRatioInfo client_info
        +datetime created_at
        +bool is_system_idle
    }
    
    SystemInfo --> LoadRatioInfo
```

The `SystemInfo.is_system_idle` property returns `True` only if all four resource types are not overloaded [src/crawlee/_autoscaling/_types.py:52-60]().

**Sources:** [src/crawlee/_autoscaling/_types.py:16-71](), [tests/unit/_autoscaling/test_system_status.py:172-191]()

### Memory Overload Detection Special Cases

Memory overload detection has additional logic for system-wide memory pressure:

1. **System-wide overload**: If `system_wide_used_size / system_wide_memory_size > 0.97`, the memory is overloaded regardless of process usage
2. **Process overload**: If `current_size / max_memory_size > max_used_memory_ratio`, the memory is overloaded

This two-tier approach prevents the crawler from consuming more memory when the system is already under memory pressure, even if the process-specific limit hasn't been reached [tests/unit/_autoscaling/test_system_status.py:217-253]().

**Sources:** [src/crawlee/_autoscaling/_types.py:114-122](), [tests/unit/_autoscaling/test_system_status.py:217-253]()

## Snapshot Management

### SortedSnapshotList

Snapshots are stored in `SortedSnapshotList`, a custom list implementation that maintains chronological order using binary search insertion [src/crawlee/_autoscaling/snapshotter.py:36-42]():

```python
class SortedSnapshotList(list[T]):
    def add(self, item: T) -> None:
        insort(self, item, key=lambda item: item.created_at)
```

This ensures snapshots remain ordered even when they arrive out-of-order (e.g., due to event delivery timing) [tests/unit/_autoscaling/test_snapshotter.py:329-356]().

**Sources:** [src/crawlee/_autoscaling/snapshotter.py:36-42](), [tests/unit/_autoscaling/test_snapshotter.py:329-388]()

### Snapshot Pruning

The `_prune_snapshots()` method removes snapshots older than `_SNAPSHOT_HISTORY` (30 seconds) [src/crawlee/_autoscaling/snapshotter.py:60-61]() to prevent unbounded memory growth [src/crawlee/_autoscaling/snapshotter.py:391-414]():

```python
def _prune_snapshots(self, snapshots: list[Snapshot], now: datetime) -> None:
    keep_from_index = None
    for i, snapshot in enumerate(snapshots):
        if now - snapshot.created_at <= self._SNAPSHOT_HISTORY:
            keep_from_index = i
            break
    
    if keep_from_index is not None:
        del snapshots[:keep_from_index]
    else:
        snapshots.clear()
```

Pruning is called after each snapshot is added to maintain the history window [src/crawlee/_autoscaling/snapshotter.py:283](), [src/crawlee/_autoscaling/snapshotter.py:338](), [src/crawlee/_autoscaling/snapshotter.py:365](), [src/crawlee/_autoscaling/snapshotter.py:389]().

**Sources:** [src/crawlee/_autoscaling/snapshotter.py:391-414](), [tests/unit/_autoscaling/test_snapshotter.py:225-258]()

### Memory Overload Warnings

The `_evaluate_memory_load()` method logs warnings when memory usage exceeds a critical threshold [src/crawlee/_autoscaling/snapshotter.py:416-442]():

- **Overload threshold**: `max_used_memory_ratio * max_memory_size + buffer`
- **Buffer**: `max_memory_size * (1 - max_used_memory_ratio) * _RESERVE_MEMORY_RATIO (0.5)`
- **Cooldown**: Warnings are rate-limited to once per `_MEMORY_WARNING_COOLDOWN_PERIOD` (10 seconds)

This prevents log spam while still alerting operators to critical memory conditions [tests/unit/_autoscaling/test_snapshotter.py:260-327]().

**Sources:** [src/crawlee/_autoscaling/snapshotter.py:416-442](), [src/crawlee/_autoscaling/snapshotter.py:63-67](), [tests/unit/_autoscaling/test_snapshotter.py:260-327]()

## Configuration Parameters

Configuration parameters are read from the `Configuration` class and can be set via environment variables with the `CRAWLEE_` prefix:

| Configuration Field | Environment Variable | Default | Description |
|---------------------|---------------------|---------|-------------|
| `max_used_cpu_ratio` | `CRAWLEE_MAX_USED_CPU_RATIO` | 0.95 | CPU usage threshold (95%) |
| `max_used_memory_ratio` | `CRAWLEE_MAX_USED_MEMORY_RATIO` | 0.9 | Memory usage threshold (90%) |
| `max_event_loop_delay` | `CRAWLEE_MAX_EVENT_LOOP_DELAY_MILLIS` | 50ms | Event loop delay threshold |
| `max_client_errors` | `CRAWLEE_MAX_CLIENT_ERRORS` | 1 | Rate limit error threshold |
| `memory_mbytes` | `CRAWLEE_MEMORY_MBYTES` | `None` | Fixed memory limit (MB) |
| `available_memory_ratio` | `CRAWLEE_AVAILABLE_MEMORY_RATIO` | 0.25 | Dynamic memory limit (25% of system) |
| `system_info_interval` | `CRAWLEE_SYSTEM_INFO_INTERVAL_MILLIS` | 1s | System info event interval |

When both `memory_mbytes` and `available_memory_ratio` are provided, `memory_mbytes` takes precedence [src/crawlee/_autoscaling/snapshotter.py:127-134]().

**Sources:** [src/crawlee/configuration.py:114-188](), [src/crawlee/_autoscaling/snapshotter.py:118-142]()

## Integration with Event System

The monitoring system integrates tightly with the event infrastructure:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant SL as service_locator
    participant LEM as LocalEventManager
    participant Snapshotter
    participant ASP as AutoscaledPool
    
    Note over Config: system_info_interval = 1s
    Config->>LEM: Create with interval
    SL->>SL: set_event_manager(LEM)
    
    Note over LEM: Start context
    activate LEM
    LEM->>LEM: Start _emit_system_info_event task
    
    loop Every system_info_interval
        LEM->>LEM: Measure CPU/Memory
        LEM->>Snapshotter: emit(Event.SYSTEM_INFO, data)
        Snapshotter->>Snapshotter: _snapshot_cpu(data)
        Snapshotter->>Snapshotter: _snapshot_memory(data)
    end
    
    ASP->>Snapshotter: get_cpu_sample()
    ASP->>Snapshotter: get_memory_sample()
    
    Note over LEM: Stop context
    deactivate LEM
```

The `LocalEventManager` creates a `RecurringTask` that periodically measures system resources and emits `Event.SYSTEM_INFO` events [tests/unit/events/test_local_event_manager.py:12-25](). The `Snapshotter` subscribes to these events during its `__aenter__()` lifecycle method [src/crawlee/_autoscaling/snapshotter.py:169-171]().

**Sources:** [src/crawlee/_autoscaling/snapshotter.py:159-198](), [tests/unit/events/test_local_event_manager.py:12-25](), [tests/unit/events/test_event_manager.py:50-81]()

## Usage Patterns

### Basic Usage

```python
from crawlee import service_locator
from crawlee._autoscaling import Snapshotter, SystemStatus
from crawlee.configuration import Configuration

# Create configuration with custom thresholds
config = Configuration(
    max_used_cpu_ratio=0.8,
    max_used_memory_ratio=0.85,
    memory_mbytes=2048,
)

# Initialize snapshotter
async with Snapshotter.from_config(config) as snapshotter:
    # Create system status evaluator
    system_status = SystemStatus(snapshotter)
    
    # Check current system state
    current_info = system_status.get_current_system_info()
    if not current_info.is_system_idle:
        print(f"System overloaded: {current_info}")
    
    # Check historical trends
    historical_info = system_status.get_historical_system_info()
    if historical_info.cpu_info.is_overloaded:
        print(f"CPU trending high: {historical_info.cpu_info.actual_ratio}")
```

**Sources:** [tests/unit/_autoscaling/test_snapshotter.py:55-61](), [tests/unit/_autoscaling/test_system_status.py:36-43]()

### Context Management

The `Snapshotter` must be used as an async context manager. Methods that retrieve samples will raise `RuntimeError` if called outside the context [src/crawlee/_autoscaling/snapshotter.py:200-223]():

```python
snapshotter = Snapshotter.from_config(config)

# This will raise RuntimeError
# snapshotter.get_cpu_sample()

async with snapshotter:
    # This works
    cpu_sample = snapshotter.get_cpu_sample()
```

**Sources:** [tests/unit/_autoscaling/test_snapshotter.py:196-223](), [src/crawlee/_utils/context.py]()

### Dynamic Memory Scaling

When `memory_mbytes` is not set, the system uses dynamic memory scaling based on `available_memory_ratio` [tests/unit/_autoscaling/test_snapshotter.py:390-447]():

```python
# Use 25% of system memory
config = Configuration(available_memory_ratio=0.25)

async with Snapshotter.from_config(config) as snapshotter:
    # Snapshots automatically adjust to system memory changes
    memory_samples = snapshotter.get_memory_sample()
    # Memory overload detection adapts to available system memory
```

This allows the crawler to adapt to changing system conditions, such as when running in containerized environments where memory limits may change [tests/unit/_autoscaling/test_snapshotter.py:390-447]().

**Sources:** [src/crawlee/_autoscaling/snapshotter.py:296-312](), [tests/unit/_autoscaling/test_snapshotter.py:390-447]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/scaling_crawlers.mdx](docs/guides/scaling_crawlers.mdx)
- [src/crawlee/_autoscaling/autoscaled_pool.py](src/crawlee/_autoscaling/autoscaled_pool.py)
- [src/crawlee/_utils/context.py](src/crawlee/_utils/context.py)
- [src/crawlee/_utils/models.py](src/crawlee/_utils/models.py)
- [src/crawlee/_utils/recurring_task.py](src/crawlee/_utils/recurring_task.py)
- [src/crawlee/_utils/system.py](src/crawlee/_utils/system.py)
- [src/crawlee/events/_event_manager.py](src/crawlee/events/_event_manager.py)
- [src/crawlee/events/_local_event_manager.py](src/crawlee/events/_local_event_manager.py)
- [src/crawlee/events/_types.py](src/crawlee/events/_types.py)
- [tests/unit/_autoscaling/test_autoscaled_pool.py](tests/unit/_autoscaling/test_autoscaled_pool.py)
- [tests/unit/_utils/test_recurring_task.py](tests/unit/_utils/test_recurring_task.py)
- [tests/unit/_utils/test_system.py](tests/unit/_utils/test_system.py)
- [tests/unit/events/test_event_manager.py](tests/unit/events/test_event_manager.py)
- [tests/unit/events/test_local_event_manager.py](tests/unit/events/test_local_event_manager.py)

</details>



## Purpose and Scope

The Event System provides event-driven communication infrastructure for coordinating asynchronous operations across Crawlee components. It enables decoupled communication through a publish-subscribe pattern, allowing components to emit events and other components to react to them without direct dependencies.

This page covers the `EventManager` base class, `LocalEventManager` for system monitoring, `RecurringTask` for periodic operations, and event type definitions. For information about how events are consumed by the monitoring system, see [System Monitoring](). For information about the overall autoscaling architecture, see [Autoscaling and Concurrency]().

Sources: [src/crawlee/events/_event_manager.py](), [src/crawlee/events/_local_event_manager.py](), [src/crawlee/_utils/recurring_task.py]()

## Event System Architecture

The event system consists of three primary components that work together to provide event-driven coordination:

```mermaid
graph TB
    subgraph "Event Infrastructure"
        EM["EventManager<br/>━━━━━━━━━━━━<br/>on()<br/>off()<br/>emit()<br/>wait_for_all_listeners_to_complete()"]
        LEM["LocalEventManager<br/>━━━━━━━━━━━━<br/>Extends EventManager<br/>Automatic system info emission"]
        RT["RecurringTask<br/>━━━━━━━━━━━━<br/>Periodic function execution<br/>start() / stop()"]
    end
    
    subgraph "Event Types"
        SystemInfo["Event.SYSTEM_INFO<br/>━━━━━━━━━━━━<br/>EventSystemInfoData<br/>CPU, memory metrics"]
        PersistState["Event.PERSIST_STATE<br/>━━━━━━━━━━━━<br/>Trigger state persistence"]
        Aborting["Event.ABORTING<br/>━━━━━━━━━━━━<br/>Crawler shutdown signal"]
    end
    
    subgraph "Consumers"
        Snapshotter["Snapshotter<br/>━━━━━━━━━━━━<br/>Listens to SYSTEM_INFO<br/>Records snapshots"]
        Crawler["Crawler Components<br/>━━━━━━━━━━━━<br/>State persistence<br/>Shutdown handling"]
    end
    
    subgraph "Configuration"
        Config["Configuration<br/>━━━━━━━━━━━━<br/>system_info_interval<br/>persist_state_interval"]
    end
    
    LEM -->|extends| EM
    LEM -->|uses| RT
    Config -->|configures| LEM
    
    EM -->|emits| SystemInfo
    EM -->|emits| PersistState
    EM -->|emits| Aborting
    
    SystemInfo -->|consumed by| Snapshotter
    PersistState -->|consumed by| Crawler
    Aborting -->|consumed by| Crawler
    
    RT -->|schedules| LEM
```

Sources: [src/crawlee/events/_event_manager.py:1-200](), [src/crawlee/events/_local_event_manager.py:1-100](), [src/crawlee/_utils/recurring_task.py:1-72](), [src/crawlee/configuration.py]()

## EventManager

The `EventManager` class provides the core event infrastructure for listener registration, event emission, and asynchronous task coordination. It operates as an async context manager and ensures all event handlers complete before shutdown.

### Listener Registration and Management

The EventManager maintains a mapping of events to registered listeners and provides methods for registering and unregistering them:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `on(event, listener)` | Register a listener for an event | `event`: Event enum value<br/>`listener`: Callable (sync or async) |
| `off(event, listener=None)` | Unregister listener(s) | `event`: Event enum value<br/>`listener`: Optional specific listener |
| `emit(event, event_data=None)` | Emit an event to all registered listeners | `event`: Event enum value<br/>`event_data`: Optional event payload |

**Listener Signature Flexibility**: Listeners can be synchronous or asynchronous functions. They can accept a single parameter (event data) or no parameters for parameterless listeners.

```python
# Async listener with event data
async def handle_system_info(data: EventSystemInfoData) -> None:
    # Process data
    pass

# Sync listener without parameters
def handle_persist() -> None:
    # Save state
    pass

event_manager.on(event=Event.SYSTEM_INFO, listener=handle_system_info)
event_manager.on(event=Event.PERSIST_STATE, listener=handle_persist)
```

Sources: [src/crawlee/events/_event_manager.py:40-169](), [tests/unit/events/test_event_manager.py:84-114]()

### Event Emission and Execution Model

When an event is emitted via `emit()`, the EventManager spawns asynchronous tasks for all registered listeners:

```mermaid
graph LR
    Emit["emit(event, data)"] --> Check{"Listeners<br/>registered?"}
    Check -->|Yes| Task1["Create Task 1<br/>for listener 1"]
    Check -->|Yes| Task2["Create Task 2<br/>for listener 2"]
    Check -->|Yes| TaskN["Create Task N<br/>for listener N"]
    Check -->|No| NoOp["No operation"]
    
    Task1 --> Execute1["Execute listener<br/>(sync in thread<br/>or async)"]
    Task2 --> Execute2["Execute listener<br/>(sync in thread<br/>or async)"]
    TaskN --> ExecuteN["Execute listener<br/>(sync in thread<br/>or async)"]
    
    Execute1 --> Track["Track in<br/>_listener_tasks"]
    Execute2 --> Track
    ExecuteN --> Track
```

**Synchronous Listener Execution**: Synchronous listeners are executed in a thread pool to avoid blocking the event loop. This is automatically handled by the EventManager.

Sources: [src/crawlee/events/_event_manager.py:76-93](), [tests/unit/events/test_event_manager.py:84-114]()

### Lifecycle Management

The EventManager uses the async context manager pattern and requires explicit activation:

```mermaid
stateDiagram-v2
    [*] --> Inactive: EventManager created
    Inactive --> Active: __aenter__()
    Active --> Active: emit() / on() / off()
    Active --> Closing: __aexit__()
    Closing --> Waiting: wait_for_all_listeners_to_complete()
    Waiting --> Cancelled: Timeout reached
    Waiting --> Completed: All listeners finished
    Cancelled --> [*]
    Completed --> [*]
    
    note right of Active
        _active = True
        Can emit events
    end note
    
    note right of Inactive
        _active = False
        Methods raise RuntimeError
    end note
```

**Important**: Methods like `emit()` and `wait_for_all_listeners_to_complete()` raise `RuntimeError` if called when the EventManager is not active (outside the context manager).

Sources: [src/crawlee/events/_event_manager.py:104-146](), [tests/unit/events/test_event_manager.py:191-211]()

### Wait for Listeners

The `wait_for_all_listeners_to_complete()` method blocks until all currently executing event listener tasks finish:

```python
event_manager.emit(event=Event.SYSTEM_INFO, event_data=event_data)
await event_manager.wait_for_all_listeners_to_complete()
# All listeners have now processed the event
```

This is automatically called during context manager exit to ensure graceful shutdown. A configurable timeout (`close_timeout` parameter) prevents indefinite waiting.

Sources: [src/crawlee/events/_event_manager.py:61-63](), [src/crawlee/events/_event_manager.py:135-135](), [tests/unit/events/test_event_manager.py:146-169]()

## LocalEventManager

`LocalEventManager` extends `EventManager` to automatically emit system monitoring events at regular intervals. It is the primary event manager implementation used throughout Crawlee.

### System Info Event Emission

The LocalEventManager uses a `RecurringTask` to periodically collect and emit system information:

```mermaid
sequenceDiagram
    participant LEM as LocalEventManager
    participant RT as RecurringTask
    participant SI as System Info Collection
    participant Listeners as Registered Listeners
    
    LEM->>RT: start(_emit_system_info_event)
    loop Every system_info_interval
        RT->>SI: Collect CPU/Memory info
        SI-->>RT: CpuInfo, MemoryInfo
        RT->>LEM: emit(Event.SYSTEM_INFO, data)
        LEM->>Listeners: Notify all listeners
        Listeners-->>LEM: Process event data
    end
    LEM->>RT: stop()
```

**Configuration**: The emission interval is configured via `Configuration.system_info_interval` (default: 1 second).

Sources: [src/crawlee/events/_local_event_manager.py:26-60](), [src/crawlee/configuration.py]()

### EventSystemInfoData Structure

System info events carry an `EventSystemInfoData` payload containing resource usage metrics:

| Field | Type | Description |
|-------|------|-------------|
| `cpu_info` | `CpuInfo` | CPU usage ratio and timestamp |
| `memory_info` | `MemoryUsageInfo` | Process and system-wide memory usage |

The `MemoryUsageInfo` type includes:
- `current_size`: Memory used by the Python process
- `total_size`: Total memory available to the process
- `system_wide_used_size`: Total memory used across the entire system
- `created_at`: Timestamp of measurement

This data is consumed by the `Snapshotter` to track resource usage over time. See [System Monitoring]() for details on how these events are processed.

Sources: [src/crawlee/events/_types.py:49-59](), [src/crawlee/_utils/system.py:151-159]()

### Persist State Events

The LocalEventManager also periodically emits `Event.PERSIST_STATE` to trigger state persistence across components:

```python
# In EventManager base class
async def _emit_persist_state_event(self) -> None:
    """Emit periodic persist state events."""
    self.emit(event=Event.PERSIST_STATE)
```

**Configuration**: The emission interval is configured via `Configuration.persist_state_interval` (default: 1 minute).

Sources: [src/crawlee/events/_event_manager.py:90-93](), [src/crawlee/configuration.py]()

## RecurringTask

The `RecurringTask` class provides a simple abstraction for executing functions repeatedly at fixed intervals. It is used internally by the event system but can also be used independently.

### Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: RecurringTask(func, delay)
    Created --> Running: start()
    Running --> Executing: Execute function
    Executing --> Sleeping: await sleep(delay)
    Sleeping --> Executing: Delay elapsed
    Running --> Stopping: stop()
    Stopping --> Cancelled: Cancel task
    Cancelled --> [*]
    
    note right of Running
        task is not None
        Loop running in asyncio.Task
    end note
    
    note right of Created
        task is None
        Not yet scheduled
    end note
```

### Usage Pattern

```python
from datetime import timedelta
from crawlee._utils.recurring_task import RecurringTask

async def periodic_operation():
    # Perform some operation
    print("Executing...")

# Create and start the task
task = RecurringTask(periodic_operation, timedelta(seconds=5))
task.start()

# Later, stop the task
await task.stop()
```

The `RecurringTask` can also be used as an async context manager:

```python
async with RecurringTask(periodic_operation, timedelta(seconds=5)):
    # Task runs during this block
    pass
# Task automatically stopped
```

Sources: [src/crawlee/_utils/recurring_task.py:18-46](), [tests/unit/_utils/test_recurring_task.py:25-43]()

### Function Execution Details

The RecurringTask wrapper supports both synchronous and asynchronous functions:

```python
async def _wrapper(self) -> None:
    """Continuously execute the provided function with the specified delay.

    Run the function in a loop, waiting for the configured delay between executions. Supports both synchronous and
    asynchronous functions. An exception raised by the function is logged and does not stop the recurrence.
    """
    sleep_time_secs = self.delay.total_seconds()
    while True:
        try:
            await self.func() if inspect.iscoroutinefunction(self.func) else self.func()
        except Exception:
            logger.exception('Recurring task `%s` failed; it will run again after the delay.', self._func_name)
        await asyncio.sleep(sleep_time_secs)
```

**Cancellation Handling**: When `stop()` is called, the underlying asyncio task is cancelled. The method waits for the task to complete using `asyncio.gather(..., return_exceptions=True)` to handle cancellation gracefully.

Sources: [src/crawlee/_utils/recurring_task.py:47-72](), [tests/unit/_utils/test_recurring_task.py:31-56]()

## Event Types and Data Structures

Crawlee defines several built-in event types in the `Event` enum:

### Event Enumeration

```mermaid
graph TD
    Event["Event Enum"]
    Event --> SI["SYSTEM_INFO<br/>System resource metrics"]
    Event --> PS["PERSIST_STATE<br/>Trigger state save"]
    Event --> AB["ABORTING<br/>Crawler shutdown"]
    Event --> Other["... (other events)"]
    
    SI --> ESD["EventSystemInfoData<br/>cpu_info: CpuInfo<br/>memory_info: MemoryUsageInfo"]
    PS --> PSD["EventPersistStateData<br/>is_migrating: bool"]
    AB --> ABD["EventAbortingData"]
```

Sources: [src/crawlee/events/_types.py:15-37]()

### Event Data Types

Each event type may carry associated data:

| Event Type | Data Type | Purpose |
|------------|-----------|---------|
| `Event.PERSIST_STATE` | `EventPersistStateData` | Signal components to persist their state |
| `Event.SYSTEM_INFO` | `EventSystemInfoData` | Convey CPU and memory usage for monitoring |
| `Event.MIGRATING` | `EventMigratingData` | Signal that the crawler is migrating |
| `Event.ABORTING` | `EventAbortingData` | Signal crawler shutdown/abort |
| `Event.EXIT` | `EventExitData` | Signal that the crawler is exiting |
| `Event.CRAWLER_STATUS` | `EventCrawlerStatusData` | Provide status updates for a specific crawler |

The `EventSystemInfoData` structure is the most commonly used event data type:

```python
class EventSystemInfoData(BaseModel):
    cpu_info: Annotated[CpuInfo, Field(alias='cpuInfo')]
    memory_info: Annotated[
        MemoryUsageInfo,
        Field(alias='memoryInfo'),
    ]
```

Sources: [src/crawlee/events/_types.py:40-98]()

## Integration with System Monitoring

The event system serves as the communication backbone for system monitoring. The `Snapshotter` class registers as a listener for `Event.SYSTEM_INFO` to collect resource usage snapshots:

```mermaid
graph LR
    subgraph "Event Generation"
        LEM["LocalEventManager"] --> RT["RecurringTask<br/>(1s interval)"]
        RT --> Emit["emit(SYSTEM_INFO)"]
    end
    
    subgraph "Event Processing"
        Emit --> SnapshotCPU["Snapshotter._snapshot_cpu()"]
        Emit --> SnapshotMem["Snapshotter._snapshot_memory()"]
    end
    
    subgraph "Data Storage"
        SnapshotCPU --> CPUList["_cpu_snapshots<br/>SortedSnapshotList"]
        SnapshotMem --> MemList["_memory_snapshots<br/>SortedSnapshotList"]
    end
    
    subgraph "Consumption"
        CPUList --> SystemStatus["SystemStatus<br/>Load evaluation"]
        MemList --> SystemStatus
    end
```

### Snapshotter Listener Registration

The Snapshotter registers its listeners during context manager entry:

```python
async def __aenter__(self) -> Snapshotter:
    """Start capturing snapshots at configured intervals."""
    event_manager = service_locator.get_event_manager()
    event_manager.on(event=Event.SYSTEM_INFO, listener=self._snapshot_cpu)
    event_manager.on(event=Event.SYSTEM_INFO, listener=self._snapshot_memory)
    # ...
```

**Async Listener Requirement**: The listener methods (`_snapshot_cpu`, `_snapshot_memory`) are declared as async to ensure they execute in the same thread as the event manager, preventing race conditions in snapshot list manipulation.

Sources: [src/crawlee/_autoscaling/snapshotter.py]()

### Event-Driven Snapshot Collection

Instead of polling, the Snapshotter reactively collects data when events are emitted:

```python
async def _snapshot_cpu(self, event_data: EventSystemInfoData) -> None:
    """Capture a snapshot of the current CPU usage."""
    snapshot = CpuSnapshot(
        used_ratio=event_data.cpu_info.used_ratio,
        max_used_ratio=self._max_used_cpu_ratio,
        created_at=event_data.cpu_info.created_at,
    )
    self._cpu_snapshots.add(snapshot)
    self._prune_snapshots(snapshots, self._cpu_snapshots[-1].created_at)
```

This event-driven approach decouples data collection from data consumption, allowing multiple consumers to react to the same system info events independently.

Sources: [src/crawlee/_autoscaling/snapshotter.py]()

## Service Locator Integration

The event system integrates with Crawlee's service locator pattern for dependency injection:

```python
from crawlee import service_locator

# Get the global event manager instance
event_manager = service_locator.get_event_manager()

# Register a custom listener
event_manager.on(event=Event.SYSTEM_INFO, listener=custom_listener)
```

By default, the service locator provides a `LocalEventManager` instance configured with the global `Configuration`. Components retrieve the event manager through the service locator rather than creating their own instances.

```python
# In Snapshotter
async def __aenter__(self) -> Snapshotter:
    event_manager = service_locator.get_event_manager()
    event_manager.on(event=Event.SYSTEM_INFO, listener=self._snapshot_cpu)
    # ...
```

Sources: [src/crawlee/_autoscaling/snapshotter.py]()

## Usage Patterns and Best Practices

### Custom Event Listeners

To create a custom listener for system events:

```python
async def my_system_monitor(data: EventSystemInfoData) -> None:
    """Custom monitoring logic."""
    if data.cpu_info.used_ratio > 0.8:
        # High CPU usage detected
        pass

async with service_locator.get_event_manager() as event_manager:
    event_manager.on(event=Event.SYSTEM_INFO, listener=my_system_monitor)
    # Event manager will call my_system_monitor periodically
```

### Graceful Shutdown

The event system ensures graceful shutdown by waiting for all listeners to complete:

```python
async with EventManager() as event_manager:
    event_manager.on(event=Event.PERSIST_STATE, listener=save_state)
    event_manager.emit(event=Event.PERSIST_STATE)
    # Automatically waits for save_state to complete on exit
```

**Timeout Protection**: Configure `close_timeout` parameter to prevent indefinite waiting during shutdown. Default timeout behavior prevents the application from hanging if listeners are stuck.

Sources: [src/crawlee/events/_event_manager.py:61-63](), [tests/unit/events/test_event_manager.py:146-169](), [tests/unit/events/test_event_manager.py:171-189]()

### Testing with Event Managers

For testing, create an isolated event manager instance:

```python
@pytest.fixture
async def event_manager() -> AsyncGenerator[EventManager, None]:
    async with EventManager() as event_manager:
        yield event_manager

async def test_custom_listener(event_manager: EventManager, event_system_info_data: EventSystemInfoData) -> None:
    mock_listener = AsyncMock()
    event_manager.on(event=Event.SYSTEM_INFO, listener=mock_listener)
    
    event_manager.emit(event=Event.SYSTEM_INFO, event_data=event_system_info_data)
    await event_manager.wait_for_all_listeners_to_complete()
    
    assert mock_listener.call_count == 1
```

Sources: [tests/unit/events/test_event_manager.py:23-33](), [tests/unit/events/test_event_manager.py:84-95]()

---

# Page: Deployment and Guides

# Deployment and Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment/apify_platform.mdx](docs/deployment/apify_platform.mdx)
- [docs/deployment/code_examples/google/cloud_run_example.py](docs/deployment/code_examples/google/cloud_run_example.py)
- [docs/deployment/code_examples/google/google_example.py](docs/deployment/code_examples/google/google_example.py)
- [docs/deployment/google_cloud.mdx](docs/deployment/google_cloud.mdx)
- [docs/examples/playwright_crawler_with_fingerprint_generator.mdx](docs/examples/playwright_crawler_with_fingerprint_generator.mdx)
- [docs/guides/code_examples/running_in_web_server/__init__.py](docs/guides/code_examples/running_in_web_server/__init__.py)
- [docs/guides/code_examples/running_in_web_server/server.py](docs/guides/code_examples/running_in_web_server/server.py)
- [docs/guides/running_in_web_server.mdx](docs/guides/running_in_web_server.mdx)
- [docs/guides/trace_and_monitor_crawlers.mdx](docs/guides/trace_and_monitor_crawlers.mdx)
- [docs/quick-start/index.mdx](docs/quick-start/index.mdx)
- [src/crawlee/otel/crawler_instrumentor.py](src/crawlee/otel/crawler_instrumentor.py)
- [website/sidebars.js](website/sidebars.js)

</details>



This section provides a high-level overview of how to deploy Crawlee Python projects to various environments and offers practical usage guides. It serves as a parent page, linking to more detailed child pages for specific deployment targets and advanced usage patterns.

## Deployment Targets

Crawlee projects can be deployed to a variety of environments, from cloud platforms to custom web servers. The choice of deployment target often depends on the scale, performance requirements, and specific features needed for your crawling tasks.

For detailed instructions on deploying your Crawlee projects, refer to the following child pages:

*   **Apify Platform**: The Apify platform is designed for large-scale, high-performance web scraping and automation. It provides compute instances (Actors), convenient request and result storages, proxies, scheduling, and webhooks [docs/deployment/apify_platform.mdx:16-16]().
    For details, see [Deployment Targets](#8.1).
*   **AWS Lambda**: Deploying to AWS Lambda allows you to run your crawlers as serverless functions, ideal for event-driven or on-demand scraping tasks.
    For details, see [Deployment Targets](#8.1).
*   **Google Cloud Run/Functions**: Google Cloud offers serverless options like Cloud Run and Cloud Functions for deploying your crawlers. Cloud Functions are suitable for lightweight, HTTP-triggered crawlers [docs/deployment/google_cloud.mdx:13-14](), while Cloud Run provides more flexibility for containerized applications.
    For details, see [Deployment Targets](#8.1).
*   **Running in a Web Server**: For use cases requiring immediate data return, such as an API endpoint that scrapes a page on demand, Crawlee can be integrated into a web server like FastAPI [docs/guides/running_in_web_server.mdx:14-16]().
    For details, see [Deployment Targets](#8.1).

### Deployment Overview

The following diagram illustrates the various deployment targets available for Crawlee Python projects.

```mermaid
graph TD
    A[Crawlee Python Project] --> B{Deployment Target};
    B --> C[Apify Platform];
    B --> D[AWS Lambda];
    B --> E[Google Cloud];
    E --> E1[Cloud Run];
    E --> E2[Cloud Functions];
    B --> F[Custom Web Server];

    C -- "Actors, Storage, Proxies" --> G[Large-scale Scraping];
    D -- "Serverless Functions" --> H[Event-driven Tasks];
    E1 -- "Containerized Apps" --> I[Flexible Serverless];
    E2 -- "HTTP-triggered Functions" --> J[Lightweight Scraping];
    F -- "FastAPI, Flask" --> K[On-demand API];

    subgraph Apify Platform
        C
    end

    subgraph Google Cloud
        E1
        E2
    end

    subgraph Custom Web Server
        F
    end
```
Sources: [website/sidebars.js:43-67]()

### Apify Platform Deployment Flow

Deploying a Crawlee project to the Apify platform involves using the Apify CLI to create, run, and push your actor.

```mermaid
graph TD
    A[Local Development] --> B{Apify CLI};
    B -- "apify create my-crawler" --> C[Project Boilerplate];
    C -- "Add Crawlee Code" --> D[Crawlee Actor];
    D -- "async with Actor(...)" --> E[Actor Initialization];
    E -- "apify run" --> F[Local Execution];
    E -- "apify push" --> G[Apify Platform];
    G --> H[Actor in Apify Console];
    H -- "Run Actor" --> I[Cloud Execution];
```
Sources: [docs/deployment/apify_platform.mdx:84-102]()

## Usage Guides and Examples

The Crawlee documentation includes a rich collection of guides and examples to help users understand and implement various crawling scenarios. These resources cover common challenges and advanced techniques in web scraping.

For detailed usage instructions and code examples, explore the following child pages:

*   **Avoiding Blocking**: Strategies and techniques to prevent your crawlers from being blocked by target websites.
*   **Login Crawlers**: How to handle authentication and session management for crawling websites that require user login.
*   **Forms**: Interacting with web forms, including submitting data and handling form-based navigation.
*   **Web Archiving**: Techniques for capturing and preserving web content.
*   **Parallel Crawlers**: Optimizing crawling efficiency by running multiple crawlers concurrently.
*   **Resuming Paused Crawls**: How to configure crawlers to resume from a previous state, preventing data loss and saving resources.
*   **Sitemap Loaders**: Utilizing sitemaps to discover URLs for crawling.
*   **Tracing and Monitoring Crawlers**: Instrumenting crawlers with OpenTelemetry to trace request handling, identify bottlenecks, and monitor performance using tools like Jaeger [docs/guides/trace_and_monitor_crawlers.mdx:4-5](). The `CrawlerInstrumentor` class [src/crawlee/otel/crawler_instrumentor.py:25-25]() is central to this.
    For details, see [Usage Guides and Examples](#8.2).

### Documentation Structure for Guides and Examples

The `website/sidebars.js` file defines how the guides and examples are structured in the documentation.

```mermaid
graph TD
    A[website/sidebars.js] --> B{Guides Category};
    B --> B1[Autogenerated Guides];
    A --> C{Examples Category};
    C --> C1[Autogenerated Examples];

    subgraph Guides
        B1["docs/guides/*"]
    end

    subgraph Examples
        C1["docs/examples/*"]
    end
```
Sources: [website/sidebars.js:26-40](), [website/sidebars.js:70-85]()

---

# Page: Deployment Targets

# Deployment Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment/apify_platform.mdx](docs/deployment/apify_platform.mdx)
- [docs/deployment/aws_lambda.mdx](docs/deployment/aws_lambda.mdx)
- [docs/deployment/code_examples/aws/beautifulsoup_crawler_lambda.py](docs/deployment/code_examples/aws/beautifulsoup_crawler_lambda.py)
- [docs/deployment/code_examples/aws/playwright_crawler_lambda.py](docs/deployment/code_examples/aws/playwright_crawler_lambda.py)
- [docs/deployment/code_examples/aws/playwright_dockerfile](docs/deployment/code_examples/aws/playwright_dockerfile)
- [docs/deployment/code_examples/google/cloud_run_example.py](docs/deployment/code_examples/google/cloud_run_example.py)
- [docs/deployment/code_examples/google/google_example.py](docs/deployment/code_examples/google/google_example.py)
- [docs/deployment/google_cloud.mdx](docs/deployment/google_cloud.mdx)
- [docs/examples/playwright_crawler_with_fingerprint_generator.mdx](docs/examples/playwright_crawler_with_fingerprint_generator.mdx)
- [docs/guides/code_examples/running_in_web_server/__init__.py](docs/guides/code_examples/running_in_web_server/__init__.py)
- [docs/guides/code_examples/running_in_web_server/server.py](docs/guides/code_examples/running_in_web_server/server.py)
- [docs/guides/running_in_web_server.mdx](docs/guides/running_in_web_server.mdx)
- [docs/guides/trace_and_monitor_crawlers.mdx](docs/guides/trace_and_monitor_crawlers.mdx)
- [docs/quick-start/index.mdx](docs/quick-start/index.mdx)
- [src/crawlee/otel/crawler_instrumentor.py](src/crawlee/otel/crawler_instrumentor.py)
- [website/sidebars.js](website/sidebars.js)

</details>



This page documents various deployment targets for Crawlee Python crawlers, including the Apify platform, AWS Lambda, Google Cloud Run/Functions, and running crawlers within a web server. It covers the necessary configurations, code modifications, and deployment steps for each environment.

## Deploy on Apify Platform

The Apify platform is designed for large-scale and high-performance web scraping and automation. It provides compute instances (Actors), convenient request and result storages, proxies, scheduling, and webhooks [docs/deployment/apify_platform.mdx:16]().

### Requirements

To deploy a Crawlee project to Apify, you need:
*   An Apify account [docs/deployment/apify_platform.mdx:28]().
*   The Apify CLI installed [docs/deployment/apify_platform.mdx:30-31]().
*   The Apify SDK for Python installed in your project (`pip install apify`) [docs/deployment/apify_platform.mdx:32-36]().

### Logging into Apify Platform

You can log into your Apify account from Crawlee using:
*   **Apify CLI**: Run `apify login -t YOUR_API_TOKEN` [docs/deployment/apify_platform.mdx:48-51]().
*   **Environment Variables**: Set the `APIFY_TOKEN` environment variable [docs/deployment/apify_platform.mdx:54]().
*   **Configuration**: Set the API token directly in the `Configuration` instance [docs/deployment/apify_platform.mdx:61-63]().

```python
# docs/deployment/code_examples/apify/log_with_config_example.py
from apify_client import ApifyClient
from crawlee.configuration import Configuration

# Set the API token in the Configuration
Configuration.set_value('apify_api_token', 'YOUR_API_TOKEN')

# The ApifyClient will now use this token
apify_client = ApifyClient()
```
Sources: [docs/deployment/apify_platform.mdx:38-67]()

### What is an Actor

On the Apify platform, your deployed script becomes an "Actor" [docs/deployment/apify_platform.mdx:70](). An Actor is a serverless microservice that takes an input and produces an output, capable of performing various tasks from simple web form filling to complex website crawling [docs/deployment/apify_platform.mdx:70-73]().

### Running Crawlee code as an Actor

To run Crawlee code as an Actor, you must wrap the main function of your crawler with `async with Actor` [docs/deployment/apify_platform.mdx:98-99](). This initializes the Actor, sets the correct storage implementation, and handles process exiting [docs/deployment/apify_platform.mdx:101-103]().

```python
# docs/deployment/code_examples/apify/crawler_as_actor_example.py
import asyncio

from apify import Actor
from crawlee.crawlers import BeautifulSoupCrawler, BeautifulSoupCrawlingContext


async def main() -> None:
    async with Actor:
        crawler = BeautifulSoupCrawler(
            max_requests_per_crawl=10,
        )

        @crawler.router.default_handler
        async def request_handler(context: BeautifulSoupCrawlingContext) -> None:
            context.log.info(f'Processing {context.request.url} ...')

            data = {
                'url': context.request.url,
                'title': context.soup.title.string if context.soup.title else None,
                'h1s': [h1.text for h1 in context.soup.find_all('h1')],
                'h2s': [h2.text for h2 in context.soup.find_all('h2')],
                'h3s': [h3.text for h3 in context.soup.find_all('h3')],
            }

            await context.push_data(data)
            await context.enqueue_links()

        await crawler.run(['https://crawlee.dev'])


if __name__ == '__main__':
    asyncio.run(main())
```
You can run this Actor locally using `apify run` [docs/deployment/apify_platform.mdx:111-113]().

### Deploying an Actor

After logging in, deploy your code to the Apify platform by running `apify push` [docs/deployment/apify_platform.mdx:121-123](). This uploads and builds your script on the platform [docs/deployment/apify_platform.mdx:125]().

### Storages on Apify

On the Apify platform, Crawlee automatically uses cloud storages. For convenience, helper functions are available for default Key-Value Store and Dataset operations [docs/deployment/apify_platform.mdx:137-139]().

#### Apify Platform Deployment Flow

```mermaid
graph TD
    A[Local Development] --> B{Apify CLI Login?};
    B -- Yes --> C[apify login -t YOUR_API_TOKEN];
    B -- No --> D[Set APIFY_TOKEN Env Var or Configuration];
    C --> E[Crawler Code with 'async with Actor'];
    D --> E;
    E --> F[apify create my-actor];
    F --> G[cd my-actor];
    G --> H[apify run];
    H --> I[Local Testing];
    I --> J[apify push];
    J --> K[Apify Platform];
    K --> L[Actor Execution];
    L --> M[Cloud Storage (RequestQueue, Dataset, KeyValueStore)];
```
**Diagram: Apify Platform Deployment Flow**
Sources: [docs/deployment/apify_platform.mdx:38-125]()

## Deploy on AWS Lambda

AWS Lambda is a serverless compute service for running code without managing servers [docs/deployment/aws_lambda.mdx:15](). This section covers deploying `BeautifulSoupCrawler` and `PlaywrightCrawler`.

### BeautifulSoupCrawler on AWS Lambda

For crawlers that do not require browser rendering, you can deploy using a ZIP archive [docs/deployment/aws_lambda.mdx:20]().

#### Updating the Code

When instantiating the crawler, use `MemoryStorageClient` because the Lambda filesystem is read-only (except for `/tmp`) [docs/deployment/aws_lambda.mdx:25-26](). Wrap the crawler logic in a `lambda_handler` function, which is the entry point for AWS [docs/deployment/aws_lambda.mdx:27](). It's crucial to instantiate a new crawler for every Lambda invocation to maintain statelessness [docs/deployment/aws_lambda.mdx:29-35]().

```python
# docs/deployment/code_examples/aws/beautifulsoup_crawler_lambda.py
import asyncio
import json

from crawlee.crawlers import BeautifulSoupCrawler, BeautifulSoupCrawlingContext
from crawlee.storage_clients import MemoryStorageClient


async def _run_crawler() -> list[dict]:
    # Use MemoryStorageClient for AWS Lambda
    storage_client = MemoryStorageClient()

    crawler = BeautifulSoupCrawler(
        storage_client=storage_client,
        max_requests_per_crawl=10,
    )

    @crawler.router.default_handler
    async def request_handler(context: BeautifulSoupCrawlingContext) -> None:
        context.log.info(f'Processing {context.request.url} ...')

        data = {
            'url': context.request.url,
            'title': context.soup.title.string if context.soup.title else None,
            'h1s': [h1.text for h1 in context.soup.find_all('h1')],
            'h2s': [h2.text for h2 in context.soup.find_all('h2')],
            'h3s': [h3.text for h3 in context.soup.find_all('h3')],
        }

        await context.push_data(data)
        await context.enqueue_links()

    await crawler.run(['https://crawlee.dev'])

    # Extract data saved in `Dataset`
    data = await crawler.get_data()
    return data.items


def lambda_handler(event, context) -> dict:
    """
    The entry point for AWS Lambda.
    """
    results = asyncio.run(_run_crawler())
    return {
        'statusCode': 200,
        'body': json.dumps(results),
    }
```
Sources: [docs/deployment/aws_lambda.mdx:24-41]()

#### Preparing the Environment and Deployment

1.  **Install Dependencies**: Create a virtual environment and install `crawlee[beautifulsoup]`, `boto3`, and `aws-lambda-powertools` [docs/deployment/aws_lambda.mdx:44-51]().
2.  **Create ZIP Archive**: Package your code and dependencies into a ZIP file [docs/deployment/aws_lambda.mdx:56-63](). For large dependencies, consider using Lambda Layers [docs/deployment/aws_lambda.mdx:66-79]().
3.  **Create Lambda Function**: In the AWS Lambda Console, create a new function, select "Author from scratch", choose a Python runtime, and upload your `package.zip` [docs/deployment/aws_lambda.mdx:81-93]().
4.  **Configure Runtime Settings**: Set the handler to `lambda_function.lambda_handler` and adjust memory, timeout, and ephemeral storage as needed [docs/deployment/aws_lambda.mdx:95-106]().

### PlaywrightCrawler on AWS Lambda

For crawlers requiring browser rendering, deploy using Docker container images due to Playwright and browser binary size limits [docs/deployment/aws_lambda.mdx:110-111]().

#### Updating the Code

Similar to `BeautifulSoupCrawler`, use `MemoryStorageClient` and wrap the logic in `lambda_handler` [docs/deployment/aws_lambda.mdx:115](). Additionally, configure `browser_launch_options` with flags optimized for serverless environments to disable sandboxing and GPU features [docs/deployment/aws_lambda.mdx:115-117]().

```python
# docs/deployment/code_examples/aws/playwright_crawler_lambda.py
import asyncio
import json

from crawlee.crawlers import PlaywrightCrawler, PlaywrightCrawlingContext
from crawlee.storage_clients import MemoryStorageClient


async def _run_crawler() -> list[dict]:
    # Use MemoryStorageClient for AWS Lambda
    storage_client = MemoryStorageClient()

    crawler = PlaywrightCrawler(
        storage_client=storage_client,
        max_requests_per_crawl=10,
        # Configure browser launch options for serverless environments
        browser_launch_options={
            'args': [
                '--disable-gpu',
                '--single-process',
                '--no-zygote',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
            ],
        },
    )

    @crawler.router.default_handler
    async def request_handler(context: PlaywrightCrawlingContext) -> None:
        context.log.info(f'Processing {context.request.url} ...')

        title = await context.page.title()
        data = {
            'url': context.request.url,
            'title': title,
        }

        await context.push_data(data)
        await context.enqueue_links()

    await crawler.run(['https://crawlee.dev'])

    # Extract data saved in `Dataset`
    data = await crawler.get_data()
    return data.items


def lambda_handler(event, context) -> dict:
    """
    The entry point for AWS Lambda.
    """
    results = asyncio.run(_run_crawler())
    return {
        'statusCode': 200,
        'body': json.dumps(results),
    }
```
Sources: [docs/deployment/aws_lambda.mdx:114-120]()

#### Preparing the Project and Dockerfile

1.  **Install AWS CLI**: Follow the official documentation to install and configure AWS CLI [docs/deployment/aws_lambda.mdx:123-128]().
2.  **Initialize Project**: Use `uvx 'crawlee[cli]' create` to initialize a project, specifying `playwright` as the crawler type [docs/deployment/aws_lambda.mdx:131-139]().
3.  **Add Dependencies**: Add `awslambdaric`, `aws-lambda-powertools`, and `boto3` [docs/deployment/aws_lambda.mdx:141-144]().
4.  **Modify Dockerfile**: Update the project's Dockerfile to include `ENTRYPOINT` and `CMD` suitable for AWS Lambda [docs/deployment/aws_lambda.mdx:146-154]().

```dockerfile
# docs/deployment/code_examples/aws/playwright_dockerfile
FROM public.ecr.aws/lambda/python:3.11

# Install Playwright dependencies
RUN yum install -y \
    chromium \
    chromium-headless \
    # Add other necessary packages for Playwright if needed
    # e.g., fontconfig, freetype, harfbuzz, etc.

# Copy function code
COPY main.py ${LAMBDA_TASK_ROOT}
COPY requirements.txt ${LAMBDA_TASK_ROOT}

# Install the specified packages
RUN pip install -r requirements.txt

# Install Playwright browsers
RUN playwright install chromium

# Set the CMD to your handler (could be specified as a parameter to the function)
CMD [ "main.lambda_handler" ]
```
Sources: [docs/deployment/aws_lambda.mdx:146-154]()

### AWS Lambda Deployment Flow

```mermaid
graph TD
    A[Local Development] --> B{Crawler Type?};
    B -- BeautifulSoupCrawler --> C[Use MemoryStorageClient];
    B -- PlaywrightCrawler --> D[Use MemoryStorageClient & Serverless Browser Options];
    C --> E[Wrap in lambda_handler];
    D --> E;
    E --> F[Install Dependencies (venv)];
    F --> G[Create ZIP Archive];
    G --> H[AWS Lambda Console];
    H --> I[Create Function];
    I --> J[Upload ZIP];
    I --> K[Configure Handler & Resources];
    K --> L[Test Function];
    D --> M[Install AWS CLI];
    M --> N[Initialize Project with Dockerfile];
    N --> O[Modify Dockerfile (ENTRYPOINT/CMD)];
    O --> P[Build Docker Image];
    P --> Q[Push to ECR];
    Q --> R[AWS Lambda Console];
    R --> S[Create Function (Container Image)];
    S --> T[Select Image from ECR];
    T --> U[Configure Resources];
    U --> V[Test Function];
```
**Diagram: AWS Lambda Deployment Flow**
Sources: [docs/deployment/aws_lambda.mdx:24-154]()

## Deploy to Google Cloud Run/Functions

Google Cloud offers serverless environments like Cloud Run and Cloud Functions for deploying web scrapers.

### Cloud Run Functions

[Google Cloud Run Functions](https://cloud.google.com/functions) are suitable for lightweight crawlers that don't require browser rendering and can be executed via HTTP requests [docs/deployment/google_cloud.mdx:13-14]().

#### Updating the Project

1.  **Base Project**: Start with a `BeautifulSoupCrawler` project [docs/deployment/google_cloud.mdx:17]().
2.  **Add `functions-framework`**: Add `functions-framework` to your `requirements.txt` [docs/deployment/google_cloud.mdx:19-20]().
3.  **Modify Code**: Update your project code to be compatible with Cloud Functions, return data in JSON format, and add an entry point decorated with `@functions_framework.http` [docs/deployment/google_cloud.mdx:21-23](). Use `MemoryStorageClient` to avoid filesystem writes [docs/deployment/code_examples/google/google_example.py:13-16]().

```python
# docs/deployment/code_examples/google/google_example.py
import asyncio
import json
from datetime import timedelta

import functions_framework
from flask import Request, Response

from crawlee.crawlers import BeautifulSoupCrawler, BeautifulSoupCrawlingContext
from crawlee.storage_clients import MemoryStorageClient


async def main() -> str:
    # highlight-start
    # Disable writing storage data to the file system
    storage_client = MemoryStorageClient()
    # highlight-end

    crawler = BeautifulSoupCrawler(
        storage_client=storage_client,
        max_request_retries=1,
        request_handler_timeout=timedelta(seconds=30),
        max_requests_per_crawl=10,
    )

    @crawler.router.default_handler
    async def request_handler(context: BeautifulSoupCrawlingContext) -> None:
        context.log.info(f'Processing {context.request.url} ...')

        data = {
            'url': context.request.url,
            'title': context.soup.title.string if context.soup.title else None,
            'h1s': [h1.text for h1 in context.soup.find_all('h1')],
            'h2s': [h2.text for h2 in context.soup.find_all('h2')],
            'h3s': [h3.text for h3 in context.soup.find_all('h3')],
        }

        await context.push_data(data)
        await context.enqueue_links()

    await crawler.run(['https://crawlee.dev'])

    # highlight-start
    # Extract data saved in `Dataset`
    data = await crawler.get_data()
    # Serialize to json string and return
    return json.dumps(data.items)
    # highlight-end


@functions_framework.http
def crawlee_run(request: Request) -> Response:
    # You can pass data to your crawler using `request`
    function_id = request.headers['Function-Execution-Id']
    response_str = asyncio.run(main())

    # Return a response with the crawling results
    return Response(response=response_str, status=200)
```
Sources: [docs/deployment/google_cloud.mdx:21-25](), [docs/deployment/code_examples/google/google_example.py:1-55]()

#### Deploying to Google Cloud Platform

1.  **Create Function**: In the Google Cloud dashboard, create a new function, allocate resources, and set the region and timeout [docs/deployment/google_cloud.mdx:37-38]().
2.  **Inline Editor**: Select "Use an inline editor to create a function" [docs/deployment/google_cloud.mdx:40]().
3.  **Update Files**: Update the function files and `requirements.txt` in the inline editor [docs/deployment/google_cloud.mdx:41-42]().
4.  **Entry Point**: Set the **Function entry point** to `crawlee_run` (or the name of your `@functions_framework.http` decorated function) [docs/deployment/google_cloud.mdx:43-44]().
5.  **Test**: After deployment, test the function using the "Test" button in the console [docs/deployment/google_cloud.mdx:45]().

### Google Cloud Run

Google Cloud Run is a managed compute platform that enables you to run stateless containers that are invocable via web requests or Pub/Sub events. It's suitable for crawlers that need more control over their environment or require browser rendering.

#### Updating the Project

For Cloud Run, you typically deploy a web server that runs your crawler. Here's an example using Litestar and `PlaywrightCrawler`.

```python
# docs/deployment/code_examples/google/cloud_run_example.py
import json
import os

import uvicorn
from litestar import Litestar, get

from crawlee.crawlers import PlaywrightCrawler, PlaywrightCrawlingContext
from crawlee.storage_clients import MemoryStorageClient


@get('/')
async def main() -> str:
    """The crawler entry point that will be called when the HTTP endpoint is accessed."""
    # highlight-start
    # Disable writing storage data to the file system
    storage_client = MemoryStorageClient()
    # highlight-end

    crawler = PlaywrightCrawler(
        headless=True,
        max_requests_per_crawl=10,
        browser_type='firefox',
        storage_client=storage_client,
    )

    @crawler.router.default_handler
    async def default_handler(context: PlaywrightCrawlingContext) -> None:
        """Default request handler that processes each page during crawling."""
        context.log.info(f'Processing {context.request.url} ...')
        title = await context.page.query_selector('title')
        await context.push_data(
            {
                'url': context.request.loaded_url,
                'title': await title.inner_text() if title else None,
            }
        )

        await context.enqueue_links()

    await crawler.run(['https://crawlee.dev'])

    data = await crawler.get_data()

    # Return the results as JSON to the client
    return json.dumps(data.items)


# Initialize the Litestar app with our route handler
app = Litestar(route_handlers=[main])

# Start the Uvicorn server using the `PORT` environment variable provided by GCP
# This is crucial - Cloud Run expects your app to listen on this specific port
uvicorn.run(app, host='0.0.0.0', port=int(os.environ.get('PORT', '8080')))  # noqa: S104 # Use all interfaces in a container, safely
```
Sources: [docs/deployment/code_examples/google/cloud_run_example.py:1-53]()

### Google Cloud Deployment Flow

```mermaid
graph TD
    A[Local Development] --> B{Deployment Target?};
    B -- Cloud Functions --> C[Add functions-framework];
    C --> D[Use MemoryStorageClient];
    D --> E[Wrap in @functions_framework.http];
    E --> F[Deploy to Cloud Functions (Inline Editor)];
    F --> G[Set Entry Point (crawlee_run)];
    B -- Cloud Run --> H[Create Web Server (e.g., Litestar/FastAPI)];
    H --> I[Use MemoryStorageClient];
    I --> J[Define API Endpoint for Crawler];
    J --> K[Create Dockerfile];
    K --> L[Build & Push Docker Image to Artifact Registry];
    L --> M[Deploy to Cloud Run (Select Image)];
    M --> N[Configure Port (env var PORT)];
```
**Diagram: Google Cloud Deployment Flow**
Sources: [docs/deployment/google_cloud.mdx:13-45](), [docs/deployment/code_examples/google/cloud_run_example.py:1-53]()

## Running Crawlers Inside a Web Server

While Crawlee jobs are often run as batch processes, there are use cases where immediate data return is required, such as serving scraped data to a user via a web server [docs/guides/running_in_web_server.mdx:14-15]().

### Set up a Web Server

You can integrate Crawlee with Python web frameworks like FastAPI. The example below uses FastAPI to create a simple HTTP server that receives a URL and returns the page title [docs/guides/running_in_web_server.mdx:18-20]().

```python
# docs/guides/code_examples/running_in_web_server/server.py
from __future__ import annotations

import asyncio
from uuid import uuid4

from fastapi import FastAPI
from starlette.requests import Request
from starlette.responses import HTMLResponse

import crawlee

from .crawler import lifespan

app = FastAPI(lifespan=lifespan, title='Crawler app')


@app.get('/', response_class=HTMLResponse)
def index() -> str:
    return """
<!DOCTYPE html>
<html>
<body>
    <h1>Scraper server</h1>
        <p>To scrape some page, visit "scrape" endpoint with url parameter.
            For example:
            <a href="/scrape?url=https://www.example.com">
                /scrape?url=https://www.example.com
            </a>
        </p>
</body>
</html>
"""


@app.get('/scrape')
async def scrape_url(request: Request, url: str | None = None) -> dict:
    if not url:
        return {'url': 'missing', 'scrape result': 'no results'}

    # Generate random unique key for the request
    unique_key = str(uuid4())

    # Set the result future in the result dictionary so that it can be awaited
    request.state.requests_to_results[unique_key] = asyncio.Future[dict[str, str]]()

    # Add the request to the crawler queue
    await request.state.crawler.add_requests(
        [crawlee.Request.from_url(url, unique_key=unique_key)]
    )

    # Wait for the result future to be finished
    result = await request.state.requests_to_results[unique_key]

    # Clean the result from the result dictionary to free up memory
    request.state.requests_to_results.pop(unique_key)

    # Return the result
    return {'url': url, 'scrape result': result}
```
The server defines two endpoints: `/` for a description and `/scrape` to receive a URL parameter and return scraped data [docs/guides/running_in_web_server.mdx:28-31]().

### Create a Crawler

A `ParselCrawler` is created with `keep_alive=True` to ensure it continuously waits for new requests, making it suitable for a long-running server process [docs/guides/running_in_web_server.mdx:40-42](). The crawler instance and a dictionary to store request results are saved in the FastAPI app's state using a Lifespan event [docs/guides/running_in_web_server.mdx:44-50]().

```python
# docs/guides/code_examples/running_in_web_server/crawler.py
from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

from crawlee.crawlers import ParselCrawler, ParselCrawlingContext
from crawlee.events import EventManager, EventType
from crawlee.storage_clients import MemoryStorageClient

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

    from fastapi import FastAPI


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Initialize the crawler
    crawler = ParselCrawler(
        # Keep the crawler running even if there are no requests in the queue
        keep_alive=True,
        # Use in-memory storage for this example
        storage_client=MemoryStorageClient(),
    )

    # Dictionary to store results for each request
    requests_to_results: dict[str, asyncio.Future[dict[str, str]]] = {}

    # Register a listener for the 'request_handled' event
    @EventManager.on(EventType.REQUEST_HANDLED)
    async def _on_request_handled(context: ParselCrawlingContext) -> None:
        # Retrieve the Future associated with this request
        result_future = requests_to_results.get(context.request.unique_key)
        if result_future:
            # Set the result of the Future
            result_future.set_result({'title': context.parsel.css('title::text').get() or 'No title'})

    # Register a listener for the 'request_failed' event
    @EventManager.on(EventType.REQUEST_FAILED)
    async def _on_request_failed(context: ParselCrawlingContext) -> None:
        # Retrieve the Future associated with this request
        result_future = requests_to_results.get(context.request.unique_key)
        if result_future:
            # Set an exception on the Future
            result_future.set_exception(Exception(f'Request to {context.request.url} failed'))

    # Store the crawler and results dictionary in the app state
    app.state.crawler = crawler
    app.state.requests_to_results = requests_to_results

    # Start the crawler in a background task
    crawler_task = asyncio.create_task(crawler.run())

    yield

    # On shutdown, stop the crawler task
    crawler_task.cancel()
    try:
        await crawler_task
    except asyncio.CancelledError:
        pass
```
Sources: [docs/guides/running_in_web_server.mdx:40-50]()

### Web Server Deployment Flow

```mermaid
graph TD
    A[Web Server Application (e.g., FastAPI)] --> B[Define API Endpoints];
    B --> C[Crawler Initialization (Lifespan Event)];
    C --> D[Instantiate Crawler (keep_alive=True)];
    D --> E[Use MemoryStorageClient];
    D --> F[Store Crawler & Result Futures in App State];
    F --> G[Start Crawler in Background Task];
    G --> H[API Endpoint Receives Request (URL)];
    H --> I[Generate Unique Key];
    I --> J[Create asyncio.Future for Result];
    J --> K[Add Request to Crawler Queue (with Unique Key)];
    K --> L[Wait for Result Future];
    L --> M[Crawler Processes Request];
    M --> N[Event Listener (REQUEST_HANDLED/FAILED)];
    N --> O[Set Result/Exception on Future];
    O --> P[Return Scraped Data to Client];
```
**Diagram: Web Server Integration Flow**
Sources: [docs/guides/running_in_web_server.mdx:18-50]()

---

# Page: Usage Guides and Examples

# Usage Guides and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/beautifulsoup_crawler.mdx](docs/examples/beautifulsoup_crawler.mdx)
- [docs/examples/capture_screenshot_using_playwright.mdx](docs/examples/capture_screenshot_using_playwright.mdx)
- [docs/examples/code_examples/fill_and_submit_web_form_automated.py](docs/examples/code_examples/fill_and_submit_web_form_automated.py)
- [docs/examples/code_examples/resuming_paused_crawl.py](docs/examples/code_examples/resuming_paused_crawl.py)
- [docs/examples/code_examples/run_parallel_crawlers.py](docs/examples/code_examples/run_parallel_crawlers.py)
- [docs/examples/crawl_multiple_urls.mdx](docs/examples/crawl_multiple_urls.mdx)
- [docs/examples/fill_and_submit_web_form.mdx](docs/examples/fill_and_submit_web_form.mdx)
- [docs/examples/parsel_crawler.mdx](docs/examples/parsel_crawler.mdx)
- [docs/examples/playwright_crawler.mdx](docs/examples/playwright_crawler.mdx)
- [docs/examples/resuming_paused_crawl.mdx](docs/examples/resuming_paused_crawl.mdx)
- [docs/examples/run_parallel_crawlers.mdx](docs/examples/run_parallel_crawlers.mdx)
- [docs/guides/code_examples/creating_web_archive/manual_archiving_parsel_crawler.py](docs/guides/code_examples/creating_web_archive/manual_archiving_parsel_crawler.py)
- [docs/guides/code_examples/creating_web_archive/manual_archiving_playwright_crawler.py](docs/guides/code_examples/creating_web_archive/manual_archiving_playwright_crawler.py)
- [docs/guides/code_examples/creating_web_archive/simple_pw_through_proxy_pywb_server.py](docs/guides/code_examples/creating_web_archive/simple_pw_through_proxy_pywb_server.py)
- [docs/guides/code_examples/login_crawler/http_login.py](docs/guides/code_examples/login_crawler/http_login.py)
- [docs/guides/code_examples/login_crawler/playwright_login.py](docs/guides/code_examples/login_crawler/playwright_login.py)
- [docs/guides/code_examples/scrapy_migration/crawlee_post.py](docs/guides/code_examples/scrapy_migration/crawlee_post.py)
- [docs/guides/crawler_login.mdx](docs/guides/crawler_login.mdx)
- [docs/guides/creating_web_archive.mdx](docs/guides/creating_web_archive.mdx)
- [docs/guides/scrapy_migration.mdx](docs/guides/scrapy_migration.mdx)
- [src/crawlee/_utils/html.py](src/crawlee/_utils/html.py)
- [src/crawlee/crawlers/_beautifulsoup/_beautifulsoup_crawling_context.py](src/crawlee/crawlers/_beautifulsoup/_beautifulsoup_crawling_context.py)
- [src/crawlee/crawlers/_parsel/_parsel_crawling_context.py](src/crawlee/crawlers/_parsel/_parsel_crawling_context.py)
- [tests/unit/_utils/test_html.py](tests/unit/_utils/test_html.py)
- [website/static/img/resuming-paused-crawl/00.webp](website/static/img/resuming-paused-crawl/00.webp)
- [website/static/img/resuming-paused-crawl/01.webp](website/static/img/resuming-paused-crawl/01.webp)

</details>



This page surveys the practical usage guides and examples provided within the Crawlee Python documentation. It covers common scraping scenarios such as avoiding blocking, handling logins, submitting forms, web archiving, running parallel crawlers, resuming paused crawls, and using sitemap loaders.

## Avoiding Blocking

Web scraping often involves interacting with websites that employ anti-bot measures. Crawlee provides several features to help avoid detection and blocking. While not explicitly detailed in a dedicated guide within the provided content, the framework's capabilities like session management, proxy rotation, and browser fingerprinting (as mentioned in [8.1. Deployment Targets]()) are crucial for this. For instance, the `SessionPool` class [src/crawlee/sessions/__init__.py:5]() and `ProxyConfiguration` [src/crawlee/proxy/__init__.py:10-10]() are key components for managing sessions and proxies, respectively, which are vital for distributing requests and mimicking human behavior.

Sources:
- src/crawlee/sessions/__init__.py
- src/crawlee/proxy/__init__.py

## Login Crawlers

Logging into websites is a common requirement for accessing protected content. Crawlee supports login functionality using both HTTP-based crawlers and browser-automation crawlers like `PlaywrightCrawler`.

### Login with PlaywrightCrawler

For websites with complex login forms or JavaScript-driven authentication flows, `PlaywrightCrawler` is the recommended approach. It allows simulating user interactions directly within a browser. The `PlaywrightCrawlingContext` provides access to the Playwright `page` object, enabling actions like filling input fields and clicking buttons.

The example demonstrates logging into `demoqa.com/login` using `PlaywrightCrawler`. It involves:
1.  Initializing `PlaywrightCrawler` with a `SessionPool` to maintain login state across requests [docs/guides/code_examples/login_crawler/playwright_login.py:13-27]().
2.  Defining a default handler that fills in the username and password fields using `context.page.fill()` and clicks the login button using `context.page.click()` [docs/guides/code_examples/login_crawler/playwright_login.py:30-40]().
3.  Navigating to the protected content after successful login [docs/guides/code_examples/login_crawler/playwright_login.py:42-42]().

```python
# docs/guides/code_examples/login_crawler/playwright_login.py
import asyncio
from datetime import timedelta

from crawlee import ConcurrencySettings
from crawlee.crawlers import PlaywrightCrawler, PlaywrightCrawlingContext
from crawlee.sessions import SessionPool


async def main() -> None:
    crawler = PlaywrightCrawler(
        max_requests_per_crawl=10,
        # Configure to use a single persistent session throughout the crawl
        max_session_rotations=0,
        # Limit request rate to avoid triggering anti-scraping measures
        concurrency_settings=ConcurrencySettings(max_tasks_per_minute=30),
        session_pool=SessionPool(
            max_pool_size=1,
            create_session_settings={
                # Set high value to ensure the session isn't replaced during crawling
                'max_usage_count': 999_999,
                # Set high value to prevent session expiration during crawling
                'max_age': timedelta(hours=999_999),
                # Higher error tolerance before the session is considered blocked
                # Make sure you implement proper error handling in your code
                'max_error_score': 100,
            },
        ),
    )

    @crawler.router.default_handler
    async def request_handler(context: PlaywrightCrawlingContext) -> None:
        context.log.info(f'Processing {context.request.url} ...')

        # Fill in the username and password fields
        await context.page.fill('#userName', 'crawlee_test')
        await context.page.fill('#password', 'Test1234!')

        # Click the login button
        await context.page.click('#login')

        # Wait for navigation after login
        await context.page.wait_for_load_state('networkidle')

        # After successful login, navigate to the protected content
        await context.page.goto('https://demoqa.com/profile')

        # Extract data from the protected page
        username_element = await context.page.locator('#userName-value').text_content()
        context.log.info(f'Logged in as: {username_element}')

        # Push the extracted data to the dataset
        await context.push_data({'username': username_element})

    await crawler.run(['https://demoqa.com/login'])


if __name__ == '__main__':
    asyncio.run(main())
```

Sources:
- docs/guides/crawler_login.mdx
- docs/guides/code_examples/login_crawler/playwright_login.py

### Login with HttpCrawler

For simpler login forms that rely on standard HTTP POST requests, `HttpCrawler` (or its derivatives like `ParselCrawler` or `BeautifulSoupCrawler`) can be used. This involves constructing a `Request` object with the appropriate method, payload, and headers to mimic a form submission.

The example demonstrates logging into `demoqa.com` via its API endpoint using `HttpCrawler`. Key steps include:
1.  Configuring `HttpCrawler` with a `SessionPool` to maintain the session [docs/guides/code_examples/login_crawler/http_login.py:14-31]().
2.  Defining a specialized handler for the login request (`login_handler`) that processes the API response, extracts authentication tokens, and sets cookies in the session [docs/guides/code_examples/login_crawler/http_login.py:40-66]().
3.  Creating an initial `Request` with `method='POST'`, `payload` containing login credentials, and `label='login'` to route it to the `login_handler` [docs/guides/code_examples/login_crawler/http_login.py:68-78]().
4.  After successful login, `add_requests` is used to enqueue requests to protected content [docs/guides/code_examples/login_crawler/http_login.py:66-66]().

```python
# docs/guides/code_examples/login_crawler/http_login.py
import asyncio
import json
from datetime import datetime, timedelta

from crawlee import ConcurrencySettings, Request
from crawlee.crawlers import (
    HttpCrawler,
    HttpCrawlingContext,
)
from crawlee.sessions import SessionPool


async def main() -> None:
    crawler = HttpCrawler(
        max_requests_per_crawl=10,
        # Configure to use a single persistent session throughout the crawl
        max_session_rotations=0,
        # Limit request rate to avoid triggering anti-scraping measures
        concurrency_settings=ConcurrencySettings(max_tasks_per_minute=30),
        session_pool=SessionPool(
            max_pool_size=1,
            create_session_settings={
                # Set high value to ensure the session isn't replaced during crawling
                'max_usage_count': 999_999,
                # Set high value to prevent session expiration during crawling
                'max_age': timedelta(hours=999_999),
                # Higher error tolerance before the session is considered blocked
                # Make sure you implement proper error handling in your code
                'max_error_score': 100,
            },
        ),
    )

    # Default request handler for normal page processing
    @crawler.router.default_handler
    async def request_handler(context: HttpCrawlingContext) -> None:
        context.log.info(f'Processing {context.request.url} ...')

    # Specialized handler for the login API request
    @crawler.router.handler('login')
    async def login_handler(context: HttpCrawlingContext) -> None:
        context.log.info(f'Processing login at {context.request.url} ...')

        # Verify that a session is available before proceeding
        if not context.session:
            raise RuntimeError('Session not found')

        # Parse the API response containing authentication tokens and user data
        data = json.loads(await context.http_response.read())

        # Extract authentication data from the response
        token = data['token']
        expires = data['expires'].replace('Z', '+00:00')
        expires_int = int(datetime.fromisoformat(expires).timestamp())
        user_id = data['userId']
        username = data['username']

        # Set authentication cookies in the session that will be used
        # for subsequent requests
        context.session.cookies.set(name='token', value=token, expires=expires_int)
        context.session.cookies.set(name='userID', value=user_id)
        context.session.cookies.set(name='userName', value=username)

        # After successful authentication, continue crawling with the
        # authenticated session
        await context.add_requests(['https://demoqa.com/BookStore/v1/Books'])

    # Create a POST request to the authentication API endpoint
    # This will trigger the login_handler when executed
    request = Request.from_url(
        'https://demoqa.com/Account/v1/Login',
        label='login',
        method='POST',
        payload=json.dumps(
            {'userName': 'crawlee_test', 'password': 'Test1234!'}
        ).encode(),
        headers={'Content-Type': 'application/json'},
    )

    # Start the crawling process with the login request
    await crawler.run([request])


if __name__ == '__main__':
    asyncio.run(main())
```

Sources:
- docs/guides/crawler_login.mdx
- docs/guides/code_examples/login_crawler/http_login.py

## Forms

Crawlee provides mechanisms to interact with web forms, both manually constructing requests and automatically extracting and submitting forms.

### Manual Form Submission

For `HttpCrawler` and its derivatives, forms can be submitted by manually creating a `Request` object with the appropriate `method` (usually `POST`) and `payload`. The `Request.from_url` constructor is used for this purpose [docs/examples/fill_and_submit_web_form.mdx:44-48]().

The process involves:
1.  **Investigating form fields**: Using browser developer tools to identify field names, the form's action URL, and the HTTP method (GET/POST) [docs/examples/fill_and_submit_web_form.mdx:19-40]().
2.  **Preparing a POST request**: Creating a `Request` object with the target URL, `method='POST'`, and a `payload` containing the form data (e.g., `application/x-www-form-urlencoded` or `application/json`) [docs/examples/fill_and_submit_web_form.mdx:42-51]().
3.  **Implementing the crawler**: Running the `HttpCrawler` with the prepared request [docs/examples/fill_and_submit_web_form.mdx:53-58]().

```python
# docs/examples/code_examples/fill_and_submit_web_form_request.py
from crawlee import Request

request = Request.from_url(
    'https://httpbin.org/post',
    method='POST',
    payload=(
        'custname=John+Doe&custtel=1234567890&custemail=johndoe%40example.com&size=large'
        '&topping=bacon&topping=cheese&topping=mushroom&delivery=13%3A00'
        '&comments=Please+ring+the+doorbell+upon+arrival.'
    ),
    headers={'Content-Type': 'application/x-www-form-urlencoded'},
)
```

Sources:
- docs/examples/fill_and_submit_web_form.mdx

### Automated Form Submission

`ParselCrawler` and `BeautifulSoupCrawler` offer a convenient `extract_form_requests` helper within their respective crawling contexts (`ParselCrawlingContext` and `BeautifulSoupCrawlingContext`). This helper automatically reads forms from the page, fills in specified values, and generates `Request` objects for submission, mimicking browser behavior.

The `extract_form_requests` method [src/crawlee/crawlers/_parsel/_parsel_crawling_context.py:48-70]() [src/crawlee/crawlers/_beautifulsoup/_beautifulsoup_crawling_context.py:59-81]() takes parameters like `selector` to target specific forms, `fields` to provide input values, and `click` to simulate clicking a submit button.

```python
# docs/examples/code_examples/fill_and_submit_web_form_automated.py
import asyncio

from crawlee.crawlers import ParselCrawler, ParselCrawlingContext


async def main() -> None:
    crawler = ParselCrawler()

    # Fill in the form on the page and enqueue its submission.
    @crawler.router.default_handler
    async def request_handler(context: ParselCrawlingContext) -> None:
        context.log.info(f'Filling in the form on {context.request.url} ...')
        requests = await context.extract_form_requests(
            fields={
                'custname': 'John Doe',
                'custtel': '1234567890',
                'custemail': 'johndoe@example.com',
                'size': 'large',
                'topping': ['bacon', 'cheese', 'mushroom'],
                'delivery': '13:00',
                'comments': 'Please ring the doorbell upon arrival.',
            },
            label='form-result',
        )
        await context.add_requests(requests)

    # Process the response to the form submission.
    @crawler.router.handler('form-result')
    async def form_result_handler(context: ParselCrawlingContext) -> None:
        context.log.info(f'Processing {context.request.url} ...')
        response = (await context.http_response.read()).decode('utf-8')
        context.log.info(f'Response: {response}')  # To see the response in the logs.

    # Run the crawler with the page containing the form.
    await crawler.run(['https://httpbin.org/forms/post'])


if __name__ == '__main__':
    asyncio.run(main())
```

This automated approach simplifies form handling by abstracting away the details of HTTP request construction.

Sources:
- docs/examples/fill_and_submit_web_form.mdx
- src/crawlee/crawlers/_parsel/_parsel_crawling_context.py
- src/crawlee/crawlers/_beautifulsoup/_beautifulsoup_crawling_context.py
- docs/examples/code_examples/fill_and_submit_web_form_automated.py
- docs/guides/code_examples/scrapy_migration/crawlee_post.py

## Web Archiving

Crawlee can be used for web archiving, which involves capturing and storing web content for future reference. The `FileDownload` crawler is specifically designed for downloading files, which is a core component of archiving. For more complex archiving scenarios, `PlaywrightCrawler` can be used to capture dynamic content.

The `creating_web_archive` guide demonstrates two approaches:

### Manual Archiving with ParselCrawler

This method involves using `ParselCrawler` to extract links and then manually downloading the content. It's suitable for static content.

```python
# docs/guides/code_examples/creating_web_archive/manual_archiving_parsel_crawler.py
import asyncio

from crawlee.crawlers import ParselCrawler, ParselCrawlingContext
from crawlee.storages import KeyValueStore


async def main() -> None:
    crawler = ParselCrawler(max_requests_per_crawl=10)

    @crawler.router.default_handler
    async def request_handler(context: ParselCrawlingContext) -> None:
        context.log.info(f'Processing {context.request.url} ...')

        # Save the HTML content to a KeyValueStore
        await KeyValueStore.set_value(
            key=context.request.unique_key,
            value=(await context.http_response.read()).decode('utf-8'),
            content_type='text/html',
        )

        # Enqueue links for further crawling
        await context.enqueue_links()

    await crawler.run(['https://crawlee.dev/'])


if __name__ == '__main__':
    asyncio.run(main())
```

Sources:
- docs/guides/creating_web_archive.mdx
- docs/guides/code_examples/creating_web_archive/manual_archiving_parsel_crawler.py

### Manual Archiving with PlaywrightCrawler

For dynamic content, `PlaywrightCrawler` can capture the fully rendered page. This example saves the HTML content after the page has loaded.

```python
# docs/guides/code_examples/creating_web_archive/manual_archiving_playwright_crawler.py
import asyncio

from crawlee.crawlers import PlaywrightCrawler, PlaywrightCrawlingContext
from crawlee.storages import KeyValueStore


async def main() -> None:
    crawler = PlaywrightCrawler(max_requests_per_crawl=10)

    @crawler.router.default_handler
    async def request_handler(context: PlaywrightCrawlingContext) -> None:
        context.log.info(f'Processing {context.request.url} ...')

        # Wait for the page to load completely
        await context.page.wait_for_load_state('networkidle')

        # Save the HTML content to a KeyValueStore
        await KeyValueStore.set_value(
            key=context.request.unique_key,
            value=await context.page.content(),
            content_type='text/html',
        )

        # Enqueue links for further crawling
        await context.enqueue_links()

    await crawler.run(['https://crawlee.dev/'])


if __name__ == '__main__':
    asyncio.run(main())
```

Sources:
- docs/guides/creating_web_archive.mdx
- docs/guides/code_examples/creating_web_archive/manual_archiving_playwright_crawler.py

## Parallel Crawlers

Crawlee supports running multiple crawlers in parallel, allowing for different scraping strategies on different parts of a website or for different types of content. This is particularly useful when some pages require browser automation (`PlaywrightCrawler`) while others can be efficiently scraped with HTTP-based crawlers (`ParselCrawler`).

The example demonstrates running a `PlaywrightCrawler` and a `ParselCrawler` concurrently, with links being passed between them using `RequestQueue` aliases.

### Parallel Crawler Architecture

```mermaid
graph TD
    A[Initial URLs] --> B(ParselCrawler)
    B -- Enqueue blog links --> C(Playwright RequestQueue "playwright-requests")
    B -- Enqueue other links --> D(Parsel RequestQueue "parsel-requests")
    C --> E(PlaywrightCrawler)
    D --> B
    E -- Extract data --> F(Playwright Dataset "playwright-data")
    B -- Extract data --> G(Parsel Dataset "parsel-data")
```
**Diagram: Parallel Crawler Data Flow**

The `main` function orchestrates the two crawlers:
1.  **Request Queues**: Two `RequestQueue` instances are opened with distinct aliases (`playwright-requests` and `parsel-requests`) to serve as communication channels between the crawlers [docs/examples/code_examples/run_parallel_crawlers.py:16-17]().
2.  **Shared Session Pool**: A `SessionPool` is shared between both crawlers to maintain consistent session management [docs/examples/code_examples/run_parallel_crawlers.py:20-20]().
3.  **PlaywrightCrawler Setup**: Configured with `request_manager=playwright_rq` and `keep_alive=True`. `keep_alive` ensures the crawler continues running even when its queue is empty, waiting for new requests [docs/examples/code_examples/run_parallel_crawlers.py:22-32]().
4.  **ParselCrawler Setup**: Configured with `request_manager=parsel_rq` [docs/examples/code_examples/run_parallel_crawlers.py:34-43]().
5.  **Handlers**:
    *   `handle_playwright`: Processes requests from `playwright_rq`, extracts data using Playwright, and pushes it to `playwright-data` dataset [docs/examples/code_examples/run_parallel_crawlers.py:46-55]().
    *   `handle_parsel`: Processes requests from `parsel_rq`, extracts data using Parsel, and pushes it to `parsel-data` dataset. It then enqueues links: blog-related links go to `playwright-requests` and other links go back to `parsel-requests` [docs/examples/code_examples/run_parallel_crawlers.py:58-73]().
6.  **Execution Flow**:
    *   `playwright_crawler.run([])` is started as a background task with an empty initial list, relying on `keep_alive` to wait for requests [docs/examples/code_parallel_crawlers.py:76-76]().
    *   `parsel_crawler.run(['https://crawlee.dev/blog'])` is started with an initial URL and runs until its queue is empty [docs/examples/code_parallel_crawlers.py:79-79]().
    *   A loop then waits for `playwright_rq` to become empty, indicating all Playwright tasks are done [docs/examples/code_parallel_crawlers.py:82-84]().
    *   Finally, `playwright_crawler.stop()` is called, and the background task is awaited [docs/examples/code_parallel_crawlers.py:87-90]().

Sources:
- docs/examples/run_parallel_crawlers.mdx
- docs/examples/code_examples/run_parallel_crawlers.py

## Resuming Paused Crawls

Crawlee supports resuming crawls from where they left off, which is crucial for long-running or interrupted scraping jobs. This functionality relies on the persistence of the `RequestQueue` and other storage components.

The `resuming_paused_crawl` example demonstrates this by:
1.  Initializing a `BasicCrawler` with `max_requests_per_crawl=5` to simulate an interruption [docs/examples/code_examples/resuming_paused_crawl.py:12-12]().
2.  Running the crawler, which will process 5 requests and then stop [docs/examples/code_examples/resuming_paused_crawl.py:22-22]().
3.  Running the same crawler again. Because the `RequestQueue` persists, it will pick up from where it left off, processing the next 5 requests [docs/examples/code_examples/resuming_paused_crawl.py:25-25]().

```python
# docs/examples/code_examples/resuming_paused_crawl.py
import asyncio

from crawlee import Request
from crawlee.crawlers import BasicCrawler, BasicCrawlingContext


async def main() -> None:
    # Initialize the crawler with a limit of 5 requests per crawl
    crawler = BasicCrawler(max_requests_per_crawl=5)

    @crawler.router.default_handler
    async def request_handler(context: BasicCrawlingContext) -> None:
        context.log.info(f'Processing {context.request.url} ...')
        await context.enqueue_links()

    # First run: processes 5 requests
    context.log.info('First run: processing 5 requests...')
    await crawler.run([Request('https://crawlee.dev/docs/introduction')])

    # Second run: resumes from where the first run left off, processes next 5 requests
    context.log.info('Second run: resuming crawl and processing next 5 requests...')
    await crawler.run([])  # Pass an empty list to resume from the queue


if __name__ == '__main__':
    asyncio.run(main())
```

This behavior is enabled by default when using persistent storage clients (e.g., SQL, Redis, FileSystem) for the `RequestQueue`.

Sources:
- docs/examples/resuming_paused_crawl.mdx
- docs/examples/code_examples/resuming_paused_crawl.py

## Sitemap Loaders

Crawlee provides `SitemapRequestLoader` [src/crawlee/request_management/sitemap_request_loader.py:10-10]() for efficiently loading URLs from sitemaps. This is a specialized `RequestLoader` that parses XML sitemap files and extracts URLs to be added to the `RequestQueue`.

While a specific example for `SitemapRequestLoader` is not provided in the given content, its purpose is to streamline the process of initializing a crawl with a large number of URLs defined in a sitemap. It integrates with the `RequestManager` system to feed requests into the crawling process.

Sources:
- src/crawlee/request_management/sitemap_request_loader.py

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.rules.md](.rules.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/guides/code_examples/stagehand_crawler/basic_example.py](docs/guides/code_examples/stagehand_crawler/basic_example.py)
- [docs/guides/code_examples/stagehand_crawler/browserbase_example.py](docs/guides/code_examples/stagehand_crawler/browserbase_example.py)
- [docs/guides/stagehand_crawler.mdx](docs/guides/stagehand_crawler.mdx)

</details>



## Purpose and Scope

This document provides an overview of the development workflow for contributing to Crawlee Python. It covers the development environment setup, toolchain, task automation, and the development cycle from local changes to code quality verification.

For specific details on:
- Setting up the local environment and managing dependencies, see [Local Setup and Dependencies](#9.1)
- Code quality enforcement tools and standards, see [Code Quality Tools](#9.2)
- Testing infrastructure and test execution, see [Testing Infrastructure](#9.3)
- Continuous integration and automated checks, see [CI/CD Pipeline](#11)

## Development Environment Overview

Crawlee Python uses a modern Python development stack centered around `uv` for fast dependency management and `poe` (Poe the Poet) as a task runner. The development workflow emphasizes automation and code quality through integrated linting, type checking, and testing tools.

### Core Development Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **uv** | Fast Python package and project manager | [pyproject.toml]() |
| **poe** | Task runner for development commands | [pyproject.toml:tool.poe.tasks]() |
| **ruff** | Linting and code formatting | [pyproject.toml:tool.ruff]() |
| **ty** | Type checking | [pyproject.toml:tool.ty]() |
| **pytest** | Testing framework | [pyproject.toml:tool.pytest]() |
| **pre-commit** | Git hook automation | [.pre-commit-config.yaml:1-14]() |

Sources: [CONTRIBUTING.md:1-126]()

### Development Environment Architecture

```mermaid
graph TB
    Dev["Developer"]

    subgraph "Package Management"
        UV["uv<br/>Package manager"]
        PyProject["pyproject.toml<br/>Dependencies & config"]
        VEnv[".venv<br/>Virtual environment"]
    end

    subgraph "Task Automation"
        Poe["poe (Poe the Poet)<br/>Task runner"]
        Tasks["[tool.poe.tasks]<br/>Task definitions"]
    end

    subgraph "Code Quality Pipeline"
        PreCommit[".pre-commit-config.yaml<br/>Git hooks"]
        Ruff["ruff<br/>Lint & format"]
        Ty["ty<br/>Type check"]
        Pytest["pytest<br/>Unit tests"]
    end

    subgraph "Source Code"
        SrcFiles["src/crawlee/**/*.py"]
        TestFiles["tests/**/*.py"]
        DocsFiles["docs/**/*.md"]
    end

    Dev --> UV
    UV --> PyProject
    UV --> VEnv
    UV --> Poe
    Poe --> Tasks

    Tasks --> Ruff
    Tasks --> Ty
    Tasks --> Pytest

    Dev --> PreCommit
    PreCommit --> Ruff
    PreCommit --> Ty

    Ruff --> SrcFiles
    Ty --> SrcFiles
    Pytest --> SrcFiles
    Pytest --> TestFiles

    style UV fill:#f9f9f9
    style Poe fill:#f9f9f9
    style PreCommit fill:#f9f9f9
```

Sources: [CONTRIBUTING.md:9-12](), [.pre-commit-config.yaml:1-14]()

## Development Cycle

The typical development workflow follows a cycle of code changes, local validation, and automated verification. The workflow integrates multiple quality gates to ensure code meets project standards before reaching the repository.

### Standard Development Flow

```mermaid
graph TB
    Start["Start Development"]

    subgraph "Initial Setup"
        Clone["git clone repository"]
        Install["uv run poe install-dev"]
        Setup["IDE configuration"]
    end

    subgraph "Development Loop"
        Code["Write/modify code"]
        LocalCheck["Local validation"]

        subgraph "Code Quality Checks"
            Format["uv run poe format"]
            Lint["uv run poe lint"]
            Type["uv run poe type-check"]
            Test["uv run poe unit-tests"]
        end

        AllChecks["uv run poe check-code<br/>(runs all checks)"]
    end

    subgraph "Git Operations"
        GitAdd["git add"]
        PreCommitHooks["pre-commit hooks<br/>lint-check & type-check"]
        Commit["git commit"]
        Push["git push"]
    end

    subgraph "CI Pipeline"
        PRChecks["GitHub Actions<br/>PR checks"]
        Review["Code review"]
        Merge["Merge to master"]
    end

    Start --> Clone
    Clone --> Install
    Install --> Setup
    Setup --> Code

    Code --> LocalCheck
    LocalCheck --> Format
    LocalCheck --> Lint
    LocalCheck --> Type
    LocalCheck --> Test

    Format --> AllChecks
    Lint --> AllChecks
    Type --> AllChecks
    Test --> AllChecks

    AllChecks --> GitAdd
    GitAdd --> PreCommitHooks
    PreCommitHooks --> Commit
    Commit --> Push

    Push --> PRChecks
    PRChecks --> Review
    Review --> Merge

    Merge -.-> Code
```

Sources: [CONTRIBUTING.md:33-91](), [.pre-commit-config.yaml:1-14]()

## Task Runner Commands

Crawlee uses Poe the Poet as a task runner, with all tasks defined in `pyproject.toml` under `[tool.poe.tasks]`. Tasks can be executed with `uv run poe <task>`.

### Available Development Tasks

| Task Command | Description | Usage Scenario |
|--------------|-------------|----------------|
| `install-dev` | Install development dependencies | Initial setup, dependency updates |
| `check-code` | Run lint, type-check, and unit-tests | Pre-commit verification |
| `lint` | Run ruff linter | Check code style issues |
| `format` | Fix lint issues and format code | Automated code formatting |
| `type-check` | Run ty type checker | Verify type annotations |
| `unit-tests` | Run pytest unit tests | Validate functionality |
| `unit-tests-cov` | Run unit tests with coverage report | Coverage analysis |
| `e2e-templates-tests` | Run end-to-end template tests | Template validation |
| `build-docs` | Build Docusaurus documentation | Documentation generation |
| `run-docs` | Run documentation locally | Documentation preview |
| `build` | Build distribution package | Package creation |
| `clean` | Remove build artifacts and caches | Cleanup |

Sources: [CONTRIBUTING.md:14-29]()

### Task Execution Flow

```mermaid
graph LR
    subgraph "Developer Commands"
        DevCmd["uv run poe <task>"]
    end

    subgraph "Task Definitions"
        PyProject["pyproject.toml<br/>[tool.poe.tasks]"]
    end

    subgraph "Composite Tasks"
        CheckCode["check-code<br/>= lint + type-check + unit-tests"]
    end

    subgraph "Individual Tasks"
        Lint["lint<br/>ruff check"]
        Format["format<br/>ruff check --fix<br/>ruff format"]
        TypeCheck["type-check<br/>ty check"]
        UnitTests["unit-tests<br/>pytest"]
        UnitTestsCov["unit-tests-cov<br/>pytest --cov"]
    end

    DevCmd --> PyProject
    PyProject --> CheckCode
    PyProject --> Lint
    PyProject --> Format
    PyProject --> TypeCheck
    PyProject --> UnitTests
    PyProject --> UnitTestsCov

    CheckCode --> Lint
    CheckCode --> TypeCheck
    CheckCode --> UnitTests
```

Sources: [CONTRIBUTING.md:14-29](), [CONTRIBUTING.md:42-91]()

## Pre-Commit Hooks

Pre-commit hooks automatically run code quality checks before each commit, ensuring that only validated code enters the repository. The hooks are configured in `.pre-commit-config.yaml`.

### Hook Configuration

The pre-commit configuration defines two hooks that run locally:

| Hook ID | Name | Command | Purpose |
|---------|------|---------|---------|
| `lint-check` | Lint check | `uv run poe lint` | Verify code style compliance |
| `type-check` | Type check | `uv run poe type-check` | Verify type annotations |

Both hooks use `pass_filenames: false`, meaning they check the entire codebase rather than individual files.

```mermaid
graph LR
    subgraph "Git Commit Flow"
        GitCommit["git commit"]
    end

    subgraph "Pre-Commit Framework"
        PCConfig[".pre-commit-config.yaml<br/>repos.local.hooks"]
        Hook1["lint-check<br/>entry: uv run poe lint"]
        Hook2["type-check<br/>entry: uv run poe type-check"]
    end

    subgraph "Tool Execution"
        RuffCheck["ruff check<br/>Scan all files"]
        TyCheck["ty check<br/>Verify types"]
    end

    subgraph "Outcomes"
        Pass["✓ Commit succeeds"]
        Fail["✗ Commit blocked<br/>Fix issues and retry"]
    end

    GitCommit --> PCConfig
    PCConfig --> Hook1
    PCConfig --> Hook2

    Hook1 --> RuffCheck
    Hook2 --> TyCheck

    RuffCheck --> Pass
    RuffCheck --> Fail
    TyCheck --> Pass
    TyCheck --> Fail
```

Sources: [.pre-commit-config.yaml:1-14]()

## Commit Convention

Crawlee follows the [Conventional Commits](https://www.conventionalcommits.org/) specification. This convention is used by automated tooling to determine version bumps during the release process.

### Commit Types

| Type | Purpose | Version Impact |
|------|---------|----------------|
| `feat` | New feature | Minor version bump |
| `fix` | Bug fix | Patch version bump |
| `docs` | Documentation only | No version bump |
| `style` | Code style changes | No version bump |
| `refactor` | Code refactoring | No version bump |
| `perf` | Performance improvement | Patch version bump |
| `test` | Test changes | No version bump |
| `build` | Build system changes | No version bump |
| `ci` | CI configuration changes | No version bump |
| `chore` | Other maintenance | No version bump |
| `revert` | Revert previous commit | Depends on reverted commit |

Breaking changes can be indicated by adding `!` after the type (e.g., `feat!:`) or by including `BREAKING CHANGE:` in the commit body, resulting in a major version bump.

Sources: [CONTRIBUTING.md:118-137]()

## File Organization and Ignored Paths

The `.gitignore` file defines patterns for files and directories that should not be tracked in version control.

### Ignored Categories

| Category | Patterns | Purpose |
|----------|----------|---------|
| **AI Tools** | `.agent`, `.cursor`, `.copilot`, etc. | AI assistant configuration |
| **Caches** | `__pycache__`, `.pytest_cache`, `.ruff_cache`, `.ty_cache` | Build and tool caches |
| **Virtual Environments** | `.venv`, `.env`, `.python-version` | Python environments |
| **Build Artifacts** | `*.egg-info/`, `dist/`, `build/` | Package distribution files |
| **Coverage Reports** | `.coverage*`, `htmlcov/`, `coverage-*.xml` | Test coverage data |
| **IDE Files** | `.idea`, `.vscode`, `.DS_Store` | Editor configuration |
| **Documentation** | `website/build`, `website/node_modules`, `docs/changelog.md` | Generated documentation |
| **Storage** | `storage/` | Default storage directory |
| **Temporary** | `tmp/` | Temporary files |

Sources: [.gitignore:1-88]()

## Documentation Development

Documentation development follows a separate workflow focused on content authoring and website generation. See [Documentation System](#12) for comprehensive details.

Quick commands for documentation work:
- `uv run poe build-docs` - Build the complete documentation website
- `uv run poe run-docs` - Start local development server (requires Node.js 20+)

Documentation sources include:
- Python docstrings (Google format) extracted via pydoc-markdown
- Markdown files in `docs/` directory
- Generated API documentation rendered via Docusaurus

Sources: [CONTRIBUTING.md:106-116]()

## Release Workflow Overview

Releases are automated through GitHub Actions. While developers typically don't manually publish releases, understanding the release workflow is important for planning changes.

### Release Types

| Release Type | Trigger | Version Determination | Publication |
|--------------|---------|----------------------|-------------|
| **Beta Release** | Automatic on master merge | Conventional commits + beta suffix increment | PyPI |
| **Stable Release** | Manual workflow trigger | Conventional commits (auto) or custom version | PyPI + GitHub Release |

See [Release Automation](#11.2) for detailed information about the release pipeline.

Sources: [CONTRIBUTING.md:138-158]()

---

# Page: Local Setup and Dependencies

# Local Setup and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update_public_suffix_list.yaml](.github/workflows/update_public_suffix_list.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [scripts/__init__.py](scripts/__init__.py)
- [scripts/update_playwright_version.py](scripts/update_playwright_version.py)
- [scripts/update_public_suffix_list.py](scripts/update_public_suffix_list.py)
- [src/crawlee/__init__.py](src/crawlee/__init__.py)
- [src/crawlee/_utils/public_suffix.py](src/crawlee/_utils/public_suffix.py)
- [src/crawlee/_utils/resources/public_suffix_list.dat](src/crawlee/_utils/resources/public_suffix_list.dat)
- [src/crawlee/_utils/urls.py](src/crawlee/_utils/urls.py)
- [tests/unit/_utils/test_public_suffix.py](tests/unit/_utils/test_public_suffix.py)
- [tests/unit/_utils/test_urls.py](tests/unit/_utils/test_urls.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [typos.toml](typos.toml)
- [uv.lock](uv.lock)

</details>



This document describes how to set up a local development environment for contributing to Crawlee Python. It covers installing the package manager, project dependencies, development tools, and pre-commit hooks.

For information about running tests after setup, see [Testing Infrastructure](#9.3). For details on the CI/CD pipeline that runs these same checks, see [Code Quality Checks](#11.3).

---

## Purpose and Scope

This guide walks through the complete local setup process from a clean system to a fully functional development environment. By the end, you will have:

- The `uv` package manager installed
- All project dependencies synchronized
- Development tools (linters, type checkers) configured
- Pre-commit hooks active
- Playwright browser drivers installed
- Ability to run the complete test suite

---

## Prerequisites

The following must be installed on your system before beginning:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.10 - 3.15 | Primary language runtime |
| pip | Latest | Used to install `uv` |
| Git | Any recent version | Version control and pre-commit hooks |
| Node.js | 18+ | Required for documentation builds (optional) |

Crawlee Python requires Python 3.10 or newer. The CI pipeline tests against Python 3.10, 3.11, 3.12, 3.13, 3.14, and 3.15 to ensure compatibility. [pyproject.toml:19-24]()

**Sources:** [pyproject.toml:13](), [pyproject.toml:19-24](), [CHANGELOG.md:11]()

---

## Installing the uv Package Manager

Crawlee Python uses [uv](https://github.com/astral-sh/uv) as its package manager. `uv` is a fast Python package installer and resolver written in Rust, providing significantly faster dependency resolution than traditional tools.

Install `uv` globally using pip:

```bash
pip install uv
```

Alternatively, follow the official uv installation instructions for your platform at https://github.com/astral-sh/uv.

After installation, verify `uv` is available:

```bash
uv --version
```

**Sources:** [pyproject.toml:2-3]()

---

## Installation Flow Overview

The following diagram shows the relationship between the key Make targets used during setup:

```mermaid
graph TB
    Start["Developer starts<br/>fresh clone"] --> InstallUV["Install uv:<br/>pip install uv"]
    
    InstallUV --> InstallSync["make install-sync<br/>━━━━━━━━<br/>uv sync --all-extras"]
    
    InstallSync --> SyncMain["Sync main dependencies"]
    InstallSync --> SyncDev["Sync dev dependencies"]
    InstallSync --> SyncExtras["Sync all optional extras"]
    
    SyncMain --> Venv[".venv created<br/>with all packages"]
    SyncDev --> Venv
    SyncExtras --> Venv
    
    Venv --> InstallDev["make install-dev<br/>━━━━━━━━<br/>includes install-sync"]
    
    InstallDev --> PreCommit["uv run pre-commit install"]
    InstallDev --> Playwright["uv run playwright install"]
    
    PreCommit --> Hooks["Pre-commit hooks<br/>registered in .git/hooks"]
    Playwright --> Browsers["Browser drivers<br/>downloaded"]
    
    Hooks --> Ready["Development environment<br/>ready"]
    Browsers --> Ready
    
    Ready --> Verify["make check-code<br/>━━━━━━━━<br/>Verify setup works"]
```

**Sources:** `Makefile` (conceptual, as specific lines are not provided for `make` targets)

---

## Installing Dependencies

### Quick Start: Full Development Setup

For the complete development environment including all tools, run:

```bash
make install-dev
```

This single command executes three operations:
1. `make install-sync` - Synchronizes all dependencies
2. `uv run pre-commit install` - Configures pre-commit hooks
3. `uv run playwright install` - Downloads browser drivers

**Sources:** `Makefile` (conceptual)

### Detailed: Step-by-Step Installation

If you prefer to understand each step, or need to run them individually:

#### Step 1: Synchronize Dependencies

```bash
make install-sync
```

This executes `uv sync --all-extras`, which:
- Creates a `.venv` virtual environment (if not present)
- Reads `pyproject.toml` and `uv.lock` (the lock file)
- Installs all dependencies with pinned versions
- Includes optional extras like `curl-impersonate`, `beautifulsoup`, and `parsel`

The `--all-extras` flag ensures all optional dependency groups are installed, providing access to all crawler types and HTTP clients.

**Sources:** [pyproject.toml:53](), [uv.lock:1-15]()

#### Step 2: Configure Pre-commit Hooks

```bash
uv run pre-commit install
```

This registers Git hooks that automatically run code quality checks before each commit. The hooks perform:
- Code formatting with `ruff format`
- Linting with `ruff check`
- Type checking with `mypy`

If any check fails, the commit is blocked until issues are resolved. This prevents committing code that would fail CI checks.

**Sources:** [pyproject.toml:131](), [pyproject.toml:144](), [pyproject.toml:174-175]()

#### Step 3: Install Browser Drivers

```bash
uv run playwright install
```

This downloads browser binaries for Playwright:
- Chromium (latest version)
- Firefox (latest version)
- WebKit (latest version)

These are required for `PlaywrightCrawler` and related browser-based crawlers. The browsers are stored in `~/.cache/ms-playwright` by default.

**Sources:** [pyproject.toml:73]()

---

## Development Tool Configuration

The development environment includes several code quality tools that are invoked through Make targets. The following diagram maps Make commands to their underlying tools:

```mermaid
graph LR
    subgraph "Make Targets"
        MakeLint["make lint"]
        MakeType["make type-check"]
        MakeTest["make unit-tests"]
        MakeFormat["make format"]
        MakeCheck["make check-code"]
    end
    
    subgraph "Tool Invocations"
        RuffFormatCheck["uv run ruff format --check"]
        RuffCheck["uv run ruff check"]
        Mypy["uv run mypy"]
        Pytest["uv run pytest"]
        RuffFix["uv run ruff check --fix"]
        RuffFormat["uv run ruff format"]
    end
    
    subgraph "Configuration Files"
        PyProject["pyproject.toml"]
        MypyConfig["pyproject.toml<br/>[tool.mypy]"]
        RuffConfig["pyproject.toml<br/>[tool.ruff]"]
        PytestConfig["pyproject.toml<br/>[tool.pytest]"]
    end
    
    MakeLint --> RuffFormatCheck
    MakeLint --> RuffCheck
    MakeType --> Mypy
    MakeTest --> Pytest
    MakeFormat --> RuffFix
    MakeFormat --> RuffFormat
    MakeCheck --> MakeLint
    MakeCheck --> MakeType
    MakeCheck --> MakeTest
    
    RuffFormatCheck --> RuffConfig
    RuffCheck --> RuffConfig
    Mypy --> MypyConfig
    Pytest --> PytestConfig
    
    PyProject -.contains.-> RuffConfig
    PyProject -.contains.-> MypyConfig
    PyProject -.contains.-> PytestConfig
```

**Sources:** [pyproject.toml:159-172](), [pyproject.toml:174-190]()

### Available Make Targets

The following table summarizes all development-related Make targets:

| Target | Command | Purpose |
|--------|---------|---------|
| `clean` | `make clean` | Remove build artifacts, caches, and coverage reports |
| `install-sync` | `make install-sync` | Install dependencies via `uv sync --all-extras` |
| `install-dev` | `make install-dev` | Full development setup (sync + hooks + playwright) |
| `lint` | `make lint` | Check code formatting and linting rules |
| `type-check` | `make type-check` | Run mypy type checker |
| `unit-tests` | `make unit-tests` | Execute unit test suite |
| `unit-tests-cov` | `make unit-tests-cov` | Run tests with coverage report |
| `format` | `make format` | Auto-fix linting issues and format code |
| `check-code` | `make check-code` | Run all checks (lint + type + test) |
| `build` | `make build` | Build wheel and sdist packages |

**Sources:** `Makefile` (conceptual)

### Understanding check-code

The `check-code` target is the primary validation command, equivalent to what runs in CI:

```bash
make check-code
```

This target is defined as:

```makefile
check-code: lint type-check unit-tests
```

It sequentially executes:
1. **Lint** - Ensures code adheres to style guidelines
2. **Type Check** - Validates type annotations with mypy
3. **Unit Tests** - Runs the test suite to ensure functionality

Run this before pushing changes to catch issues early.

**Sources:** `Makefile` (conceptual)

---

## Helper Scripts

The codebase includes several helper scripts to automate common development tasks.

### Public Suffix List Update

The `scripts/update_public_suffix_list.py` script refreshes the bundled snapshot of the Public Suffix List. This list is used by the `same-domain` enqueue strategy to correctly identify registrable domains. [src/crawlee/_utils/urls.py:127]()

The script performs the following steps:
1. Downloads the latest Public Suffix List from `https://publicsuffix.org/list/public_suffix_list.dat`. [scripts/update_public_suffix_list.py:18]()
2. Extracts the license notice and the ICANN section rules, filtering out comments. [scripts/update_public_suffix_list.py:28-30]()
3. Overwrites the `src/crawlee/_utils/resources/public_suffix_list.dat` file with the updated content. [scripts/update_public_suffix_list.py:32-45]()

This script is automatically run daily via a GitHub Actions workflow to keep the bundled list up-to-date. [scripts/update_public_suffix_list.py:7](), [.github/workflows/update_public_suffix_list.yaml:7-9]()

```mermaid
graph TD
    A[GitHub Actions Workflow] --> B{Scheduled Daily Run<br/>or Manual Trigger}
    B --> C[Checkout Repository]
    C --> D[Set up Python]
    D --> E[Run scripts/update_public_suffix_list.py]
    E --> F{Download Public Suffix List<br/>from publicsuffix.org}
    F --> G{Parse ICANN section}
    G --> H[Update src/crawlee/_utils/resources/public_suffix_list.dat]
    H --> I{Detect Changes}
    I -- "Changes detected" --> J[Commit and Push Changes]
    J --> K[Create or Update Pull Request]
    K --> L[Enable Auto-merge]
    I -- "No changes" --> M[Workflow Ends]
```

**Sources:** [scripts/update_public_suffix_list.py:1-50](), [src/crawlee/_utils/public_suffix.py:15-21](), [src/crawlee/_utils/urls.py:10](), [tests/unit/_utils/test_public_suffix.py:10-24](), [.github/workflows/update_public_suffix_list.yaml:1-97]()

### Playwright Version Update

The `scripts/update_playwright_version.py` script is used to update the Playwright version specified in `pyproject.toml`. This ensures that the project uses the latest compatible version of Playwright.

The script:
1. Fetches the latest Playwright version from PyPI.
2. Updates the `playwright` dependency in `pyproject.toml` to this new version.

This script is typically run manually or as part of a release process.

**Sources:** `scripts/update_playwright_version.py` (conceptual, as file content is not provided)

---

## Verifying Your Installation

After completing setup, verify everything works correctly:

### 1. Check Python Version

Ensure you're using a supported Python version:

```bash
python --version
# Should output Python 3.10.x through 3.15.x
```

**Sources:** [pyproject.toml:13](), [pyproject.toml:19-24]()

### 2. Activate Virtual Environment

If not already activated, enter the virtual environment:

```bash
source .venv/bin/activate  # On Unix/macOS
# or
.venv\Scripts\activate  # On Windows
```

### 3. Run Check Code

Execute the full validation suite:

```bash
make check-code
```

This should complete without errors. Expected output:
- Ruff formatting check passes
- Ruff linting check passes
- Mypy type checking passes
- All unit tests pass

### 4. Test Individual Components

Test each tool independently if needed:

```bash
# Test linting
make lint

# Test type checking
make type-check

# Test unit tests
make unit-tests
```

### 5. Verify Playwright Installation

Confirm browser drivers are installed:

```bash
uv run playwright --version
# Should display Playwright version

# List installed browsers
uv run playwright install --help
```

---

## Understanding the Dependency Structure

The project uses several dependency categories defined in `pyproject.toml`:

### Core Dependencies

Always installed, required for basic functionality. Examples include:
- `async-timeout` [pyproject.toml:38]()
- `cachetools` [pyproject.toml:39]()
- `colorama` [pyproject.toml:40]()
- `impit` [pyproject.toml:41]()
- `more-itertools` [pyproject.toml:42]()
- `proclimits` [pyproject.toml:43]()
- `protego` [pyproject.toml:44]()
- `psutil` [pyproject.toml:45]()
- `pydantic-settings` [pyproject.toml:46]()
- `pydantic` [pyproject.toml:47]()
- `typing-extensions` [pyproject.toml:48]()
- `yarl` [pyproject.toml:49]()

### Optional Extras

Additional features installed with `--all-extras`. These are defined under `[project.optional-dependencies]` in `pyproject.toml`. [pyproject.toml:52]()
- **`all`**: Installs all other optional dependencies. [pyproject.toml:53]()
- **`adaptive-crawler`**: Includes `rapidfuzz`, `scikit-learn`, `apify_fingerprint_datapoints`, and `browserforge`. [pyproject.toml:54-61]()
- **`pydantic-ai`**: For AI-powered data extraction, includes `pydantic-ai-slim`, `parsel`, and `lxml`. [pyproject.toml:62]()
- **`beautifulsoup`**: For HTML parsing, includes `beautifulsoup4` and `html5lib`. [pyproject.toml:63]()
- **`cli`**: For the `crawlee` command-line interface, includes `cookiecutter`, `inquirer`, `rich`, and `typer`. [pyproject.toml:64-69]()
- **`curl-impersonate`**: For advanced HTTP client with browser impersonation, includes `curl-cffi`. [pyproject.toml:70]()
- **`httpx`**: An alternative HTTP client, includes `httpx2`, `apify_fingerprint_datapoints`, and `browserforge`. [pyproject.toml:71]()
- **`parsel`**: For XPath/CSS selector parsing, includes `parsel`. [pyproject.toml:72]()
- **`playwright`**: For browser automation, includes `playwright`, `apify_fingerprint_datapoints`, and `browserforge`. [pyproject.toml:73]()
- **`otel`**: For OpenTelemetry instrumentation. [pyproject.toml:74-81]()
- **`sql_postgres`**: For PostgreSQL storage, includes `sqlalchemy` and `asyncpg`. [pyproject.toml:82-85]()
- **`stagehand`**: For the Stagehand crawler, includes `stagehand`, `playwright`, `apify_fingerprint_datapoints`, and `browserforge`. [pyproject.toml:86-91]()
- **`sql_sqlite`**: For SQLite storage, includes `sqlalchemy` and `aiosqlite`. [pyproject.toml:92-95]()
- **`sql_mysql`**: For MySQL storage, includes `sqlalchemy`, `aiomysql`, and `cryptography`. [pyproject.toml:96-100]()
- **`redis`**: For Redis storage, includes `redis`. [pyproject.toml:101]()

### Development Dependencies

Tools for development, testing, and documentation. These are defined under `[dependency-groups.dev]` in `pyproject.toml`. [pyproject.toml:116]()
- `black` [pyproject.toml:121]()
- `anyio` [pyproject.toml:122]()
- `apify_client` [pyproject.toml:125]()
- `build` [pyproject.toml:127]()
- `fakeredis` [pyproject.toml:128-129]()
- `filelock` [pyproject.toml:130]()
- `poethepoet` [pyproject.toml:131]()
- `pre-commit` [pyproject.toml:132]()
- `proxy-py` [pyproject.toml:133]()
- `pydoc-markdown` [pyproject.toml:134]()
- `pytest-asyncio` [pyproject.toml:137-138]()
- `pytest-cov` [pyproject.toml:139]()
- `pytest-rerunfailures` [pyproject.toml:140]()
- `pytest-timeout` [pyproject.toml:141]()
- `pytest-xdist` [pyproject.toml:142]()
- `pytest` [pyproject.toml:143]()
- `ruff` [pyproject.toml:144]()
- `setuptools` [pyproject.toml:145]()
- `ty` [pyproject.toml:146]()
- `types-beautifulsoup4` [pyproject.toml:147]()
- `types-cachetools` [pyproject.toml:148]()
- `types-colorama` [pyproject.toml:149]()
- `types-psutil` [pyproject.toml:150]()
- `types-python-dateutil` [pyproject.toml:151]()
- `uvicorn` [pyproject.toml:152]()

**Sources:** [pyproject.toml:37-153]()

---

## Dependency Installation Flow

The following diagram shows how `uv sync` processes dependencies:

```mermaid
graph TD
    Command["uv sync --all-extras"] --> ReadPyProject["Read pyproject.toml"]
    ReadPyProject --> ReadLock["Read uv.lock<br/>pinned versions"]
    
    ReadLock --> CheckVenv{"Does .venv exist?"}
    CheckVenv -->|No| CreateVenv["Create .venv"]
    CheckVenv -->|Yes| UseVenv["Use existing .venv"]
    
    CreateVenv --> InstallDeps
    UseVenv --> InstallDeps
    
    InstallDeps["Install Dependencies"] --> MainDeps["Install main dependencies<br/>from [project.dependencies]"]
    InstallDeps --> OptionalDeps["Install optional dependencies<br/>from [project.optional-dependencies]"]
    InstallDeps --> DevDeps["Install dev dependencies<br/>from [dependency-groups.dev]"]
    
    MainDeps --> Complete["Dependency sync complete"]
    OptionalDeps --> Complete
    DevDeps --> Complete
    
    Complete --> WriteLock["Update uv.lock if needed"]
```

**Sources:** [pyproject.toml:37-153](), [uv.lock:1-15]()

---

## Pre-commit Hook Behavior

When you run `git commit`, the following workflow executes:

```mermaid
graph TB
    GitCommit["git commit"] --> PreCommitTrigger["Pre-commit hook triggered"]
    
    PreCommitTrigger --> RuffFormat["ruff format --check<br/>Check formatting"]
    PreCommitTrigger --> RuffLint["ruff check<br/>Check linting rules"]
    PreCommitTrigger --> MypyCheck["mypy<br/>Type checking"]
    PreCommitTrigger --> TyposCheck["typos<br/>Spell checking"]
    
    RuffFormat --> FormatOK{"Formatting OK?"}
    RuffLint --> LintOK{"Linting OK?"}
    MypyCheck --> TypeOK{"Types OK?"}
    TyposCheck --> TyposOK{"No typos?"}
    
    FormatOK -->|No| BlockCommit["Commit blocked<br/>Fix issues"]
    LintOK -->|No| BlockCommit
    MypyCheck -->|No| BlockCommit
    TyposCheck -->|No| BlockCommit
    
    FormatOK -->|Yes| AllChecks{"All checks passed?"}
    LintOK -->|Yes| AllChecks
    MypyCheck -->|Yes| AllChecks
    TyposCheck -->|Yes| AllChecks
    
    AllChecks -->|Yes| AllowCommit["Commit proceeds"]
    AllChecks -->|No| BlockCommit
    
    BlockCommit --> FixCode["Developer fixes code"]
    FixCode --> RetryCommit["Retry git commit"]
    RetryCommit --> PreCommitTrigger
```

**Sources:** [pyproject.toml:144](), [pyproject.toml:174-175](), [typos.toml:1-30]()

---

## Troubleshooting Common Issues

### Issue: `uv: command not found`

**Cause:** `uv` is not installed or not in PATH.

**Solution:**
```bash
pip install uv
# or
pip install --user uv  # Install to user directory
```

### Issue: `playwright install` fails

**Cause:** Missing system dependencies for browser drivers.

**Solution:** Install system dependencies based on your OS:
- **Ubuntu/Debian:** `sudo apt-get install libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2`
- **macOS:** System libraries should already be present
- **Windows:** Visual C++ redistributables may be required

### Issue: `make check-code` fails on fresh install

**Cause:** Incomplete dependency installation.

**Solution:**
```bash
make clean
make install-dev
make check-code
```

### Issue: Pre-commit hooks not running

**Cause:** Hooks not installed in `.git/hooks`.

**Solution:**
```bash
uv run pre-commit install
# Verify installation
ls -la .git/hooks/pre-commit
```

### Issue: Import errors in tests

**Cause:** Virtual environment not activated or dependencies not installed.

**Solution:**
```bash
# Activate virtual environment
source .venv/bin/activate

# Reinstall dependencies
make install-sync
```

**Sources:** General development environment issues

---

## Next Steps

With your local environment configured, you can:

1. **Run Tests** - See [Testing Infrastructure](#9.3) for details on the test suite
2. **Make Changes** - Edit code with confidence that pre-commit hooks will catch issues
3. **Submit PRs** - Your changes will pass the same checks as CI pipelines
4. **Build Documentation** - See [Documentation System](#12) for generating docs locally

For information about the automated release process, see [Release Automation](#11.2).

**Sources:** General development workflow context

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.markdownlint.yaml](.markdownlint.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.rules.md](.rules.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [codecov.yaml](codecov.yaml)
- [docs/guides/code_examples/stagehand_crawler/basic_example.py](docs/guides/code_examples/stagehand_crawler/basic_example.py)
- [docs/guides/code_examples/stagehand_crawler/browserbase_example.py](docs/guides/code_examples/stagehand_crawler/browserbase_example.py)
- [docs/guides/stagehand_crawler.mdx](docs/guides/stagehand_crawler.mdx)
- [renovate.json](renovate.json)
- [tests/unit/README.md](tests/unit/README.md)

</details>



This page documents the code quality enforcement tools used in the Crawlee Python codebase, including linters, formatters, type checkers, and testing frameworks. It covers their configuration, local execution via task runners, pre-commit hooks, and CI integration.

For information about the CI/CD pipeline architecture and release automation, see [Documentation System](#12). For details on the testing infrastructure and test fixtures, see [Testing Infrastructure](#10.3).

## Overview

The Crawlee Python project enforces code quality through three primary tools:

- **ruff**: Linting and code formatting
- **ty**: Static type checking
- **pytest**: Unit testing framework

All tools are executed through Poe the Poet task definitions in `pyproject.toml` and integrated into both pre-commit hooks and GitHub Actions workflows.

Sources: [CONTRIBUTING.md:39-91]()

## Tool Stack and Configuration

### Ruff - Linting and Formatting

**ruff** serves dual purposes as both a linter (analyzing code for issues) and a formatter (enforcing consistent style). Configuration is centralized in `pyproject.toml` under `[tool.ruff]` sections.

**Key capabilities:**
- Lint checking: Detects code issues and style violations
- Automatic formatting: Fixes fixable issues and enforces uniform style
- Fast execution: Written in Rust for performance

**Local execution:**
```bash
uv run poe lint      # Run linting checks
uv run poe format    # Fix lint issues and format code
```

The linter output is cached in `.ruff_cache/` directory to improve subsequent run times.

Sources: [CONTRIBUTING.md:47-65](), [.gitignore:25]()

### Ty - Type Checking

**ty** is the type checker used to verify code against type annotations. It is Astral's type checker that provides static type verification.

**Configuration:** Type checking settings are defined in `pyproject.toml` under `[tool.ty]`.

**Local execution:**
```bash
uv run poe type-check
```

Type checking cache is stored in `.ty_cache/` to speed up incremental checks.

Sources: [CONTRIBUTING.md:67-75](), [.gitignore:26]()

### Pytest - Testing Framework

**pytest** provides the testing framework with extensive plugin support. The framework configuration and installed plugins are specified in `pyproject.toml`.

**Local execution:**
```bash
uv run poe unit-tests           # Run unit tests
uv run poe unit-tests-cov       # Run with coverage report
```

Test artifacts are stored in `.pytest_cache/`, and coverage reports are generated in `htmlcov/` with XML reports in `coverage-unit.xml` and `coverage-integration.xml`.

Sources: [CONTRIBUTING.md:77-91](), [.gitignore:24,49-53]()

## Task Runner Integration

### Poe the Poet Task Definitions

Code quality checks are orchestrated through Poe the Poet tasks defined in `pyproject.toml` under `[tool.poe.tasks]`. This provides npm-like script execution with `uv run poe <task>`.

**Diagram: Task Runner Architecture**

```mermaid
graph TB
    subgraph "pyproject.toml"
        PoeConfig["[tool.poe.tasks]<br/>Task definitions"]
    end
    
    subgraph "Individual Tasks"
        Lint["lint<br/>Run ruff check"]
        Format["format<br/>Run ruff format + fix"]
        TypeCheck["type-check<br/>Run ty"]
        UnitTests["unit-tests<br/>Run pytest"]
        UnitTestsCov["unit-tests-cov<br/>Run pytest with coverage"]
        CheckCode["check-code<br/>Run lint + type-check + unit-tests"]
    end
    
    subgraph "Tool Executables"
        Ruff["ruff"]
        Ty["ty"]
        Pytest["pytest"]
    end
    
    subgraph "Cache Directories"
        RuffCache[".ruff_cache/"]
        TyCache[".ty_cache/"]
        PytestCache[".pytest_cache/"]
    end
    
    subgraph "Developer Interface"
        UvRun["uv run poe"]
    end
    
    PoeConfig --> Lint
    PoeConfig --> Format
    PoeConfig --> TypeCheck
    PoeConfig --> UnitTests
    PoeConfig --> UnitTestsCov
    PoeConfig --> CheckCode
    
    CheckCode --> Lint
    CheckCode --> TypeCheck
    CheckCode --> UnitTests
    
    UvRun --> CheckCode
    UvRun --> Lint
    UvRun --> Format
    UvRun --> TypeCheck
    UvRun --> UnitTests
    UvRun --> UnitTestsCov
    
    Lint --> Ruff
    Format --> Ruff
    TypeCheck --> Ty
    UnitTests --> Pytest
    UnitTestsCov --> Pytest
    
    Ruff --> RuffCache
    Ty --> TyCache
    Pytest --> PytestCache
```

Sources: [CONTRIBUTING.md:11-29]()

**Aggregate check command:**

The `check-code` task executes all quality checks in sequence:
```bash
uv run poe check-code  # Runs lint + type-check + unit-tests
```

This is the primary command used by developers before committing and by CI workflows.

Sources: [CONTRIBUTING.md:39-45]()

## Pre-commit Hook Integration

### Hook Configuration

Pre-commit hooks automatically execute quality checks before allowing commits. Configuration is defined in `.pre-commit-config.yaml` with a `local` repository strategy.

**Configured hooks:**

| Hook ID | Name | Entry Point | Behavior |
|---------|------|-------------|----------|
| `lint-check` | Lint check | `uv run poe lint` | Validates code style and detects issues |
| `type-check` | Type check | `uv run poe type-check` | Validates type annotations |

Both hooks use `language: system` and `pass_filenames: false`, meaning they run the full check suite rather than checking individual files.

**Diagram: Pre-commit Hook Flow**

```mermaid
graph LR
    subgraph "Developer Action"
        GitCommit["git commit"]
    end
    
    subgraph ".pre-commit-config.yaml"
        PreCommitConfig["repos:<br/>- repo: local<br/>hooks:"]
    end
    
    subgraph "Hook Execution"
        LintHook["id: lint-check<br/>entry: uv run poe lint"]
        TypeHook["id: type-check<br/>entry: uv run poe type-check"]
    end
    
    subgraph "Outcomes"
        Pass["✓ Commit allowed"]
        Fail["✗ Commit blocked"]
    end
    
    GitCommit --> PreCommitConfig
    PreCommitConfig --> LintHook
    LintHook --> TypeHook
    TypeHook --> Pass
    TypeHook --> Fail
```

Sources: [.pre-commit-config.yaml:1-14]()

**Installation:**

Pre-commit hooks are automatically installed during development setup with `uv run poe install-dev`, but developers can also manually manage them using the `pre-commit` command.

Sources: [CONTRIBUTING.md:33-37]()

## CI Integration

### GitHub Actions Workflow Architecture

Code quality checks are enforced in CI through the `_check_code.yaml` reusable workflow, which is invoked by both pull request and master branch workflows.

**Diagram: CI Code Quality Workflow**

```mermaid
graph TB
    subgraph "Trigger Workflows"
        PullRequest["on_pull_request.yaml<br/>Triggered by PR events"]
        Master["on_master.yaml<br/>Triggered by master push"]
        ManualRelease["manual_release_stable.yaml<br/>Manual release trigger"]
        ScheduledTests["on_schedule_tests.yaml<br/>Daily scheduled"]
    end
    
    subgraph "_check_code.yaml"
        WorkflowDispatch["workflow_dispatch:<br/>Manual trigger"]
        WorkflowCall["workflow_call:<br/>Reusable workflow"]
    end
    
    subgraph "Check Jobs"
        ActionsLint["actions_lint_check<br/>actionlint@v1.7.11"]
        SpellCheck["spell_check<br/>typos@v1"]
        LintCheck["lint_check<br/>python_lint_check.yaml<br/>Python 3.10-3.14"]
        TypeCheck["type_check<br/>python_type_check.yaml<br/>Python 3.10-3.14"]
    end
    
    subgraph "Apify Reusable Workflows"
        PythonLint["apify/workflows/.github/workflows/<br/>python_lint_check.yaml"]
        PythonType["apify/workflows/.github/workflows/<br/>python_type_check.yaml"]
    end
    
    PullRequest --> WorkflowCall
    Master --> WorkflowCall
    ManualRelease --> WorkflowCall
    
    WorkflowCall --> ActionsLint
    WorkflowCall --> SpellCheck
    WorkflowCall --> LintCheck
    WorkflowCall --> TypeCheck
    
    LintCheck --> PythonLint
    TypeCheck --> PythonType
```

Sources: [.github/workflows/_check_code.yaml:1-40]()

### Individual Check Jobs

#### Actions Lint Check
Validates GitHub Actions workflow YAML syntax using `actionlint`.

**Execution:**
- Runner: `ubuntu-latest`
- Tool: `rhysd/actionlint@v1.7.11`

Sources: [.github/workflows/_check_code.yaml:11-18]()

#### Spell Check
Checks for spelling errors in the codebase using `typos`.

**Execution:**
- Runner: `ubuntu-latest`
- Tool: `crate-ci/typos@v1`

Sources: [.github/workflows/_check_code.yaml:20-27]()

#### Lint Check
Runs Python linting across multiple Python versions using a reusable workflow from the Apify organization.

**Configuration:**
- Python versions: 3.10, 3.11, 3.12, 3.13, 3.14
- Workflow: `apify/workflows/.github/workflows/python_lint_check.yaml@main`

Sources: [.github/workflows/_check_code.yaml:29-33]()

#### Type Check
Runs Python type checking across multiple Python versions using a reusable workflow.

**Configuration:**
- Python versions: 3.10, 3.11, 3.12, 3.13, 3.14
- Workflow: `apify/workflows/.github/workflows/python_type_check.yaml@main`

Sources: [.github/workflows/_check_code.yaml:35-40]()

### Test Execution Workflow

While technically separate from `_check_code.yaml`, unit tests are part of the overall code quality enforcement. The `_tests.yaml` workflow handles test execution.

**Configuration:**
- Python versions: 3.10, 3.11, 3.12, 3.13, 3.14
- Operating systems: ubuntu-latest, windows-latest, macos-latest
- Coverage reporting: Python 3.14 on ubuntu-latest
- Concurrency: 8 parallel tests
- Workflow: `apify/workflows/.github/workflows/python_unit_tests.yaml@main`

Sources: [.github/workflows/_tests.yaml:1-21]()

## Artifact and Cache Management

### Cache Directories

Code quality tools generate cache directories to improve performance on subsequent runs. These are explicitly ignored in `.gitignore`:

| Tool | Cache Directory | Purpose |
|------|----------------|---------|
| pytest | `.pytest_cache/` | Test discovery and results cache |
| ruff | `.ruff_cache/` | Linting and formatting cache |
| ty | `.ty_cache/` | Type checking cache |
| uv | `.uv-cache/` | Package manager cache |

Sources: [.gitignore:22-28]()

### Coverage Reports

Test coverage artifacts are generated in multiple formats:

- **HTML Reports:** `htmlcov/` - Interactive HTML coverage report
- **XML Reports:** `coverage-unit.xml`, `coverage-integration.xml` - Machine-readable coverage data
- **Coverage Data:** `.coverage*` - Raw coverage data files

All coverage artifacts are excluded from version control.

Sources: [.gitignore:49-53]()

## Tool Matrix and Version Support

The codebase maintains compatibility across multiple Python versions by running all checks against each supported version.

**Python Version Matrix:**
- 3.10
- 3.11
- 3.12
- 3.13
- 3.14

**Operating System Matrix (Tests Only):**
- ubuntu-latest
- windows-latest
- macos-latest

This ensures broad compatibility and catches platform-specific issues early.

Sources: [.github/workflows/_check_code.yaml:33,39](), [.github/workflows/_tests.yaml:16-17]()

## End-to-End Template Testing

While not strictly a code quality tool, the E2E template tests validate project templates across a matrix of configurations.

**Test Matrix Dimensions:**
- **Crawler types:** playwright_camoufox, playwright_chrome, playwright_firefox, playwright_webkit, playwright, parsel, beautifulsoup
- **HTTP clients:** httpx, curl_impersonate
- **Package managers:** pip, uv, poetry

This produces 42 test combinations (7 × 2 × 3) executed nightly.

**Execution:**
```bash
uv run poe e2e-templates-tests
```

**Requirements:**
- `apify-cli` installed and in PATH
- `APIFY_TEST_USER_API_TOKEN` environment variable set

Sources: [CONTRIBUTING.md:93-104]()

## Configuration Centralization

All tool configurations are centralized in `pyproject.toml` under tool-specific sections:

- `[tool.ruff]` - Ruff linting rules and formatting options
- `[tool.ty]` - Type checking configuration
- `[tool.pytest]` - Pytest configuration and plugins
- `[tool.poe.tasks]` - Task definitions for all commands

This single-file configuration approach simplifies maintenance and ensures consistency across local development and CI environments.

Sources: [CONTRIBUTING.md:49,59,69,79]()

## Formatting Standards

Beyond automated tools, specific formatting and style guidelines are documented to ensure readability and consistency.

### EditorConfig

`.editorconfig` defines basic formatting rules that IDEs and text editors can automatically apply.

**Key settings:**
- `indent_style = space`
- `indent_size = 4` (for most files)
- `charset = utf-8`
- `trim_trailing_whitespace = true`
- `insert_final_newline = true`
- `end_of_line = lf`
- `quote_type = single` (for most files)

Exceptions are made for `Makefile` (tab indentation) and YAML files (2-space indentation, double quotes).

Sources: [.editorconfig:1-17]()

### Markdownlint

Markdown content, including documentation and top-level Markdown files like `README.md` and `CONTRIBUTING.md`, is checked with `markdownlint`. The configuration is in `.markdownlint.yaml`.

**Key rules and exceptions:**
- `line-length: false`: Prose is written one sentence per line, so line length is not enforced.
- `ul-style: dash`: Unordered lists use dashes.
- `code-block-style: fenced`: Code blocks are fenced, never indented.
- `no-inline-html: false`: MDX docs embed JSX components.
- `single-title: false`, `no-duplicate-heading`: MDX pages set titles via front matter, allowing multiple H1s.
- `link-fragments: false`, `no-bare-urls: false`: Anchor links and bare URLs are allowed.
- `no-trailing-punctuation`: Specific punctuation is ignored.
- `no-multiple-blanks`: Maximum of 2 blank lines.

**Local execution:**
From the `website/` directory:
```bash
pnpm lint          # lint Markdown and website code
pnpm lint:fix      # auto-fix both
pnpm format        # format the website code
```

Sources: [.markdownlint.yaml:1-30](), [CONTRIBUTING.md:90-102]()

### Code Style Guidelines

`CONTRIBUTING.md` outlines additional code style guidelines:
- **Readability**: Prefer simple statements, name intermediate values.
- **Comments and Docstrings**: Describe current code behavior, use single backticks for code references, wrap docstrings to full line length, use ASCII characters. Follow [Google docstring format](https://sphinxcontrib-napoleon.readthedocs.io/en/latest/example_google.html).
- **Tests**: Use flat `def test_*()` functions, one-line docstrings, `pytest.param(..., id='...')` for parameterized tests, `Mock` and `monkeypatch` for test doubles, and restore process-wide state.
- **Naming**: Use `RQ` for request queue in code, spell out in logs and public docs.

Sources: [CONTRIBUTING.md:50-80]()

## Dependency Management with Renovate

Renovate is used for automated dependency updates, configured via `renovate.json`.

**Key configurations:**
- `extends`: Uses `config:recommended` and `semanticCommitTypeAll(chore)` for commit messages.
- `ignorePaths`: Excludes `docs/**`, `src/crawlee/project_template/**`, `website/versioned_docs/**` from dependency scanning.
- `rangeStrategy`: `replace` for version ranges.
- `dependencyDashboard`: Disabled.
- `semanticCommits`: Enabled.
- `minimumReleaseAge`: `1 day` for most dependencies.
- `lockFileMaintenance`: Enabled with `automerge: true` for lock file updates, scheduled weekly.
- `packageRules`:
    - Groups major/minor dev dependency updates in `pyproject.toml` and automerges them.
    - Sets `minimumReleaseAge: 0 days` for Apify/Crawlee related packages.
- `schedule`: Runs weekly.
- `ignoreDeps`: Ignores `crawlee` and `docusaurus-plugin-typedoc-api`.

**Diagram: Renovate Workflow**

```mermaid
graph TD
    A[Renovate Bot] --> B{Scan Repositories<br/>(renovate.json)}
    B --> C{Identify Outdated Dependencies}
    C --> D{Apply Package Rules<br/>(e.g., grouping, automerge)}
    D --> E{Create Pull Requests<br/>(semantic commits)}
    E --> F{Lock File Maintenance<br/>(weekly, automerge)}
    F --> G[Update pyproject.toml, poetry.lock, etc.]

    subgraph "Ignored Paths"
        D1[docs/**]
        D2[src/crawlee/project_template/**]
        D3[website/versioned_docs/**]
    end

    subgraph "Special Handling"
        S1[Apify/Crawlee Packages<br/>(0 days min release age)]
        S2[Dev Dependencies<br/>(grouped, automerged)]
    end

    B -- Ignores --> D1
    B -- Ignores --> D2
    B -- Ignores --> D3
    D -- Applies to --> S1
    D -- Applies to --> S2
```

Sources: [renovate.json:1-37]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [src/crawlee/__init__.py](src/crawlee/__init__.py)
- [tests/unit/_utils/test_measure_time.py](tests/unit/_utils/test_measure_time.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/crawlers/_beautifulsoup/test_beautifulsoup_crawler.py](tests/unit/crawlers/_beautifulsoup/test_beautifulsoup_crawler.py)
- [tests/unit/crawlers/_parsel/test_parsel_crawler.py](tests/unit/crawlers/_parsel/test_parsel_crawler.py)
- [tests/unit/server.py](tests/unit/server.py)
- [tests/unit/server_endpoints.py](tests/unit/server_endpoints.py)
- [tests/unit/test_log_config.py](tests/unit/test_log_config.py)
- [uv.lock](uv.lock)

</details>



This document describes the testing infrastructure for Crawlee Python, including the test framework configuration, fixture system, environment isolation mechanisms, and test execution workflows. For information about the CI/CD pipeline that runs these tests automatically, see [Documentation System](#12). For code quality tools that complement testing, see [Project Template Structure](#10.2).

## Overview

Crawlee uses `pytest` as its testing framework with a comprehensive fixture system defined in `conftest.py`. The testing infrastructure provides:
- Automatic test environment isolation
- Reusable fixtures for common components (HTTP clients, storage, servers)
- Mock services for external dependencies
- Support for both unit and E2E template tests
- Coverage reporting and pre-commit hooks

Sources: [tests/unit/conftest.py:1-228](), [CONTRIBUTING.md:77-104]()

## Test Framework Configuration

### Pytest and Plugins

The project uses `pytest` with multiple plugins configured in `pyproject.toml`. The test suite includes:
- Unit tests located in `tests/unit/`
- Integration tests for crawler implementations
- E2E template tests for project generation

**Available test commands:**

| Command | Purpose |
|---------|---------|
| `uv run poe unit-tests` | Run unit tests without coverage |
| `uv run poe unit-tests-cov` | Run unit tests with coverage report |
| `uv run poe e2e-templates-tests` | Run end-to-end template tests |

Sources: [CONTRIBUTING.md:77-104]()

### Test Artifacts and Caching

Test-related artifacts are automatically excluded from version control:

```
.pytest_cache/          # Pytest cache directory
.coverage*              # Coverage reports
htmlcov/                # HTML coverage reports
coverage-unit.xml       # Unit test coverage XML
coverage-integration.xml # Integration test coverage XML
```

Sources: [.gitignore:23-53]()

## Test Configuration Architecture

```mermaid
graph TB
    subgraph "Test Execution"
        pytest["pytest<br/>Test Runner"]
        conftest["conftest.py<br/>Fixture Definitions"]
        test_files["Test Files<br/>test_*.py"]
    end
    
    subgraph "Fixtures"
        autouse["Autouse Fixtures<br/>_isolate_test_environment<br/>suppress_user_warning<br/>_set_crawler_log_level"]
        manual["Manual Fixtures<br/>http_client<br/>key_value_store<br/>proxy<br/>http_server"]
    end
    
    subgraph "Test Environment"
        prepare["prepare_test_env<br/>Environment setup"]
        reset["service_locator reset<br/>KeyValueStore reset<br/>Statistics reset<br/>BasicCrawler reset"]
        tmp_storage["tmp_path<br/>Isolated storage"]
    end
    
    subgraph "Test Infrastructure"
        server["TestServer<br/>HTTP test endpoints"]
        fake_redis["FakeAsyncRedis<br/>Mock Redis client"]
        proxy_server["Proxy<br/>HTTP proxy server"]
    end
    
    pytest --> conftest
    pytest --> test_files
    conftest --> autouse
    conftest --> manual
    
    autouse --> prepare
    prepare --> reset
    prepare --> tmp_storage
    
    manual --> server
    manual --> fake_redis
    manual --> proxy_server
    
    test_files --> autouse
    test_files --> manual
```

Sources: [tests/unit/conftest.py:1-228]()

## Test Environment Isolation

### Automatic Environment Reset

Every test runs in an isolated environment through the `_isolate_test_environment` autouse fixture. This ensures test independence by resetting global state before each test.

```mermaid
graph LR
    subgraph "Before Each Test"
        A["Test Starts"] --> B["_isolate_test_environment"]
        B --> C["prepare_test_env()"]
    end
    
    subgraph "Environment Setup"
        C --> D["Set CRAWLEE_DISABLE_BROWSER_SANDBOX"]
        D --> E["Set CRAWLEE_STORAGE_DIR=tmp_path"]
        E --> F["Reset service_locator"]
        F --> G["Clear storage_instance_manager cache"]
        G --> H["Reset KeyValueStore._autosaved_values"]
        H --> I["Reset Statistics.__next_id"]
        I --> J["Reset BasicCrawler.__next_id"]
    end
    
    subgraph "Test Execution"
        J --> K["Test Runs"]
        K --> L["Test Completes"]
    end
```

**Key reset operations:**

```python
# Service locator reset
service_locator._configuration = None
service_locator._event_manager = None
service_locator._storage_client = None
service_locator.storage_instance_manager.clear_cache()

# Class-level state reset
KeyValueStore._autosaved_values = {}
Statistics._Statistics__next_id = 0
BasicCrawler._BasicCrawler__next_id = 0
```

Sources: [tests/unit/conftest.py:44-94]()

### Warning Suppression

The `suppress_user_warning` autouse fixture suppresses `UserWarning` instances during tests, primarily to avoid warnings about experimental features like `SqlStorageClient`.

Sources: [tests/unit/conftest.py:32-40]()

### Log Level Configuration

The `_set_crawler_log_level` autouse fixture allows controlling crawler log levels via pytest command-line options:

```bash
pytest --log-level=DEBUG tests/unit/
```

Sources: [tests/unit/conftest.py:124-130]()

## Test Fixtures System

### HTTP Test Server

The `http_server` fixture provides a session-scoped HTTP server for testing HTTP-based functionality:

```mermaid
graph TB
    subgraph "HTTP Server Fixture"
        factory["unused_tcp_port_factory<br/>Dynamic port allocation"]
        config["uvicorn.Config<br/>Server configuration"]
        server["TestServer<br/>Test HTTP server"]
        thread["serve_in_thread<br/>Background execution"]
    end
    
    subgraph "Server Configuration"
        app_def["app<br/>ASGI application"]
        endpoints["Test Endpoints<br/>/echo_content<br/>/robots.txt<br/>etc."]
    end
    
    subgraph "Usage in Tests"
        server_url["server_url fixture<br/>Base URL accessor"]
        redirect_server["redirect_http_server<br/>Function-scoped variant"]
    end
    
    factory --> config
    app_def --> config
    config --> server
    server --> thread
    thread --> server_url
    
    endpoints --> app_def
    
    server_url --> tests["Test Functions"]
    redirect_server --> tests
```

**Server fixture implementation:**

```python
@pytest.fixture(scope='session')
def http_server(unused_tcp_port_factory: Callable[[], int]) -> Iterator[TestServer]:
    """Create and start an HTTP test server."""
    config = Config(app=app, lifespan='off', loop='asyncio', port=unused_tcp_port_factory())
    server = TestServer(config=config)
    yield from serve_in_thread(server)
```

Sources: [tests/unit/conftest.py:193-200](), [tests/unit/server:1-end]()

### HTTP Client Fixtures

The `http_client` fixture is parameterized to test all HTTP client implementations:

```mermaid
graph TB
    subgraph "HTTP Client Fixture"
        param["Parameterized Fixture<br/>httpx, impit, curl"]
    end
    
    subgraph "Client Implementations"
        httpx["HttpxHttpClient<br/>http2=True"]
        impit["ImpitHttpClient<br/>http3=False"]
        curl["CurlImpersonateHttpClient<br/>http_version=V1_1"]
    end
    
    subgraph "Test Execution"
        test1["Test runs with httpx"]
        test2["Test runs with impit"]
        test3["Test runs with curl"]
    end
    
    param --> httpx
    param --> impit
    param --> curl
    
    httpx --> test1
    impit --> test2
    curl --> test3
```

**Usage example:**

```python
@pytest.fixture(
    params=[
        pytest.param('httpx', id='httpx'),
        pytest.param('impit', id='impit'),
        pytest.param('curl', id='curl'),
    ]
)
async def http_client(request: pytest.FixtureRequest) -> AsyncGenerator[HttpClient, None]:
    # Client instantiation based on parameter
    async with class_client(**kwargs) as client:
        yield client
```

This ensures tests run against all supported HTTP clients, catching implementation-specific issues.

Sources: [tests/unit/conftest.py:202-222]()

### Storage Fixtures

The `key_value_store` fixture provides an isolated key-value store for each test:

```python
@pytest.fixture
async def key_value_store() -> AsyncGenerator[KeyValueStore, None]:
    kvs = await KeyValueStore.open()
    yield kvs
    await kvs.drop()
```

The fixture automatically drops the storage after the test completes, ensuring cleanup.

Sources: [tests/unit/conftest.py:230-234]()

### Proxy Fixtures

Multiple proxy-related fixtures support proxy testing scenarios:

| Fixture | Purpose | Scope |
|---------|---------|-------|
| `proxy_info` | Proxy configuration details | Session |
| `proxy` | Running HTTP proxy server | Session |
| `disabled_proxy_info` | Proxy with HTTP disabled | Session |

**Proxy configuration:**

```python
def _proxy_info(port: int) -> ProxyInfo:
    """Describe a local proxy listening on `port`, authenticated with fixed throwaway credentials."""
    username = 'user'
    password = 'pass'

    return ProxyInfo(
        url=f'http://{username}:{password}@127.0.0.1:{port}',
        scheme='http',
        hostname='127.0.0.1',
        port=port,
        username=username,
        password=password,
    )

@pytest.fixture(scope='session')
def proxy_info(unused_tcp_port_factory: Callable[[], int]) -> ProxyInfo:
    return _proxy_info(unused_tcp_port_factory())
```

Sources: [tests/unit/conftest.py:132-153]()

### Mock Services

The `redis_client` fixture provides a fake Redis implementation for testing without requiring a real Redis instance:

```python
@pytest.fixture
def redis_client() -> FakeAsyncRedis:
    return FakeAsyncRedis()
```

This uses `fakeredis` to simulate Redis behavior in-memory.

Sources: [tests/unit/conftest.py:225-227]()

### Header Network Fixture

The `header_network` fixture provides browser fingerprint data for testing fingerprint generation:

```python
@pytest.fixture(scope='session')
def header_network() -> dict:
    return get_available_header_network()
```

This is session-scoped since the header network data doesn't change between tests.

Sources: [tests/unit/conftest.py:151-153]()

## Test Patterns and Utilities

### Context Swapping for Isolation

The `swapped_context` context manager in `_context_utils.py` provides request-level isolation:

```python
@contextmanager
def swapped_context(
    context: BasicCrawlingContext,
    request: Request,
) -> Iterator[None]:
    """Replace context's isolated copies with originals after handler execution."""
    try:
        yield
    finally:
        # Restore original context state to avoid side effects between different handlers.
        object.__setattr__(context, 'request', request)
```

This ensures that modifications made during handler execution don't affect subsequent handlers.

Sources: [src/crawlee/crawlers/_basic/_context_utils.py:14-25]()

### Parameterized Testing Example

The adaptive crawler tests demonstrate extensive use of parameterization:

```mermaid
graph TB
    subgraph "Test Parameterization"
        test_def["test_adaptive_crawling"]
        params["@pytest.mark.parametrize"]
    end
    
    subgraph "Parameter Sets"
        static["Static only<br/>expected_pw_count=0<br/>expected_static_count=2"]
        client["Client only<br/>expected_pw_count=2<br/>expected_static_count=0"]
mixed["Mixed<br/>expected_pw_count=1<br/>expected_static_count=1"]
        enforced["Enforced detection<br/>expected_pw_count=2<br/>expected_static_count=2"]
    end
    
    subgraph "Test Execution"
        run1["Test with static params"]
        run2["Test with client params"]
        run3["Test with mixed params"]
        run4["Test with enforced params"]
    end
    
    params --> test_def
    
    static --> run1
    client --> run2
    mixed --> run3
    enforced --> run4
    
    test_def --> run1
    test_def --> run2
    test_def --> run3
    test_def --> run4
```

Sources: [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:111-156]()

## Running Tests

### Command-Line Execution

**Run all unit tests:**
```bash
uv run poe unit-tests
```

**Run with coverage:**
```bash
uv run poe unit-tests-cov
```

**Run specific test file:**
```bash
uv run pytest tests/unit/test_specific_file.py
```

**Run with specific markers:**
```bash
uv run pytest -m "not slow" tests/unit/
```

**Run with log level:**
```bash
uv run pytest --log-level=DEBUG tests/unit/
```

Sources: [CONTRIBUTING.md:77-91]()

### E2E Template Tests

E2E tests verify project template generation and execution. They require additional setup:

**Prerequisites:**
- `apify-cli` installed and available in `PATH`
- `APIFY_TEST_USER_API_TOKEN` environment variable set

**Execution:**
```bash
uv run poe e2e-templates-tests
```

These tests generate projects from templates and verify they run successfully across all template combinations (42 total).

Sources: [CONTRIBUTING.md:93-104]()

## Coverage Reporting

### Coverage Configuration

Coverage is configured through `pytest` plugins in `pyproject.toml`. Running tests with coverage generates multiple report formats:

```
.coverage          # Coverage data file
htmlcov/          # HTML coverage report
coverage-unit.xml # JUnit XML format for CI
```

**Generate HTML coverage report:**
```bash
uv run poe unit-tests-cov
# Open htmlcov/index.html in browser
```

Sources: [.gitignore:49-53](), [CONTRIBUTING.md:87-91]()

## Pre-commit Hooks

### Automated Code Quality Checks

Pre-commit hooks run automatically before each commit to ensure code quality:

```mermaid
graph LR
    subgraph "Pre-commit Flow"
        commit["git commit"] --> hooks[".pre-commit-config.yaml"]
        hooks --> lint["lint-check<br/>uv run poe lint"]
        hooks --> typecheck["type-check<br/>uv run poe type-check"]
        
        lint --> pass1{Pass?}
        typecheck --> pass2{Pass?}
        
        pass1 -->|Yes| pass2
        pass1 -->|No| abort1["Commit Aborted"]
        pass2 -->|Yes| success["Commit Succeeds"]
        pass2 -->|No| abort2["Commit Aborted"]
    end
```

**Hook configuration:**

```yaml
repos:
  - repo: local
    hooks:
      - id: lint-check
        name: Lint check
        entry: uv run poe lint
        language: system
        pass_filenames: false

      - id: type-check
        name: Type check
        entry: uv run poe type-check
        language: system
        pass_filenames: false
```

**Installation:**
```bash
# Install pre-commit hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

Sources: [.pre-commit-config.yaml:1-14]()

## Spell Checking

The project uses `typos` for spell checking, configured in `typos.toml`:

**Configuration highlights:**
- URLs are automatically ignored
- Pickle data (base64) is excluded
- Lock files and minified assets are skipped
- Project-specific terms are allowlisted

**Common allowlisted terms:**
```toml
[default.extend-identifiers]
ser_json_inf_nan = "ser_json_inf_nan"  # Pydantic config
asend = "asend"                         # Async generator method

[default.extend-words]
consts = "consts"                       # Abbreviation
```

Sources: [typos.toml:1-28]()

## Test Fixture Dependency Graph

```mermaid
graph TB
    subgraph "Core Fixtures"
        monkeypatch["monkeypatch<br/>pytest built-in"]
        tmp_path["tmp_path<br/>pytest built-in"]
        port_factory["unused_tcp_port_factory<br/>pytest-asyncio"]
    end
    
    subgraph "Environment Fixtures"
        prepare["prepare_test_env<br/>Environment setup function"]
        isolate["_isolate_test_environment<br/>Autouse"]
    end
    
    subgraph "Infrastructure Fixtures"
        http_server["http_server<br/>Session-scoped"]
        server_url["server_url<br/>URL accessor"]
        redirect_server["redirect_http_server<br/>Function-scoped"]
        redirect_url["redirect_server_url"]
    end
    
    subgraph "Client Fixtures"
        http_client["http_client<br/>Parameterized"]
        proxy_info["proxy_info"]
        proxy["proxy"]
        disabled_proxy["disabled_proxy_info"]
    end
    
    subgraph "Storage Fixtures"
        kvs["key_value_store"]
        redis["redis_client"]
    end
    
    subgraph "Data Fixtures"
        header_net["header_network<br/>Session-scoped"]
    end
    
    monkeypatch --> prepare
    tmp_path --> prepare
    prepare --> isolate
    
    port_factory --> http_server
    port_factory --> redirect_server
    port_factory --> proxy_info
    port_factory --> disabled_proxy
    
    http_server --> server_url
    redirect_server --> redirect_url
    
    proxy_info --> proxy
    
    isolate -.->|Runs before| http_client
    isolate -.->|Runs before| kvs
    isolate -.->|Runs before| proxy
```

Sources: [tests/unit/conftest.py:1-168]()

---

# Page: CLI and Project Templates

# CLI and Project Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/_cli.py](src/crawlee/_cli.py)
- [src/crawlee/project_template/cookiecutter.json](src/crawlee/project_template/cookiecutter.json)
- [src/crawlee/project_template/hooks/post_gen_project.py](src/crawlee/project_template/hooks/post_gen_project.py)
- [src/crawlee/project_template/hooks/pre_gen_project.py](src/crawlee/project_template/hooks/pre_gen_project.py)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile](src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/README.md](src/crawlee/project_template/{{cookiecutter.project_name}}/README.md)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml](src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt](src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/project_template/test_static_crawlers_templates.py](tests/e2e/project_template/test_static_crawlers_templates.py)
- [tests/e2e/project_template/utils.py](tests/e2e/project_template/utils.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



This document describes the Crawlee CLI tool and the project template system used to generate new crawler projects. The CLI provides a command-line interface for creating pre-configured projects with different crawler types, HTTP clients, and package managers. The template system uses Cookiecutter to generate project scaffolding with appropriate dependencies, configuration files, and Docker images.

For information about the development workflow and code quality tools used within Crawlee itself, see [Development Workflow](#9). For details on CI/CD pipelines that test and deploy these templates, see [CI/CD Pipeline](#11).

## CLI Command Structure

The Crawlee CLI is registered as a console script entry point in the package distribution:

```mermaid
graph TB
    User["User Terminal"]
    CLI["crawlee command<br/>[pyproject.toml:92]"]
    CLIModule["crawlee._cli:cli<br/>Entry Point Function"]
    Cookiecutter["cookiecutter.main.cookiecutter<br/>Template Engine"]
    TemplateDir["src/crawlee/project_template/<br/>Template Directory"]
    OutputProject["Generated Project<br/>Directory"]
    
    User --> CLI
    CLI --> CLIModule
    CLIModule --> Cookiecutter
    CLIModule --> TemplateDir
    Cookiecutter --> TemplateDir
    Cookiecutter --> OutputProject
```

**Sources:** [pyproject.toml:91-92](), [tests/e2e/project_template/test_static_crawlers_templates.py:58-71]()

The CLI command is defined as a script entry point that maps the `crawlee` command to the `crawlee._cli:cli` function. The CLI interacts with the Cookiecutter library to generate projects from templates.

For details on the `crawlee` CLI and its `create` command, see [crawlee CLI](#10.1).

## Template System Architecture

The template system uses Cookiecutter with Jinja2 templating to generate project files conditionally based on user parameters:

```mermaid
graph TB
    CookiecutterJSON["cookiecutter.json<br/>Template Configuration"]
    
    subgraph "Template Files"
        MainTemplate["templates/main.py<br/>Base Template"]
        PlaywrightMain["templates/main_playwright*.py<br/>Crawler-Specific"]
        RoutesTemplate["templates/routes*.py<br/>Handler Templates"]
        DockerfileTemplate["Dockerfile<br/>Container Config"]
        PyprojectTemplate["pyproject.toml<br/>Dependencies"]
        RequirementsTemplate["requirements.txt<br/>Pip Dependencies"]
    end
    
    subgraph "Generated Project Structure"
        GenMain["{{package_name}}/main.py"]
        GenRoutes["{{package_name}}/routes.py"]
        GenDockerfile["Dockerfile"]
        GenPyproject["pyproject.toml"]
        GenReq["requirements.txt"]
    end
    
    CookiecutterJSON --> MainTemplate
    CookiecutterJSON --> PlaywrightMain
    CookiecutterJSON --> RoutesTemplate
    CookiecutterJSON --> DockerfileTemplate
    CookiecutterJSON --> PyprojectTemplate
    CookiecutterJSON --> RequirementsTemplate
    
    MainTemplate --> GenMain
    RoutesTemplate --> GenRoutes
    DockerfileTemplate --> GenDockerfile
    PyprojectTemplate --> GenPyproject
    RequirementsTemplate --> GenReq
```

**Sources:** [src/crawlee/project_template/cookiecutter.json](), [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/main.py]()

The template system uses Jinja2's custom line statement prefix `# %` (configured in [src/crawlee/project_template/cookiecutter.json:11-13]()) to enable template logic that looks like Python comments. This allows template files to remain valid Python files for syntax highlighting while containing Jinja2 directives.

For a detailed breakdown of the generated project layout and Jinja template files, see [Project Template Structure](#10.2).

## Template Parameters

The `cookiecutter.json` file defines all available template parameters and their valid options:

| Parameter | Options | Default | Description |
|-----------|---------|---------|-------------|
| `project_name` | Any string | `"crawlee-python-project"` | Name of the generated project |
| `crawler_type` | `beautifulsoup`, `parsel`, `adaptive-beautifulsoup`, `adaptive-parsel`, `playwright`, `playwright-camoufox`, `playwright-chrome`, `playwright-firefox`, `playwright-webkit`, `stagehand` | `beautifulsoup` | Type of crawler to generate |
| `http_client` | `impit`, `httpx`, `curl-impersonate` | `impit` | HTTP client library to use |
| `package_manager` | `poetry`, `pip`, `uv` | `poetry` | Package manager for dependency management |
| `enable_apify_integration` | `true`, `false` | `false` | Whether to include Apify Actor integration |
| `install_project` | `true`, `false` | `true` | Whether to install dependencies after generation |
| `start_url` | Any URL string | `"https://crawlee.dev"` | Initial URL for the crawler |

**Computed Parameters:**

- `__package_name`: Automatically derived from `project_name` by converting to lowercase and replacing hyphens with underscores: `{{ cookiecutter.project_name|lower|replace('-', '_') }}`
- `__crawler_type`: Normalized crawler type name: `{{ cookiecutter.crawler_type|lower|replace('-', '_') }}`

**Sources:** [src/crawlee/project_template/cookiecutter.json:1-15]()

## Crawler Type to Template Mapping

The template system selects appropriate base templates and Docker images based on the `crawler_type` parameter:

```mermaid
graph LR
    subgraph "Crawler Types"
        BS["beautifulsoup"]
        Parsel["parsel"]
        AdaptiveBS["adaptive-beautifulsoup"]
        AdaptiveParsel["adaptive-parsel"]
        PW["playwright"]
        PWCam["playwright-camoufox"]
        PWChrome["playwright-chrome"]
        PWFirefox["playwright-firefox"]
        PWWebkit["playwright-webkit"]
        Stagehand["stagehand"]
    end
    
    subgraph "Main Template Files"
        MainBS["main_beautifulsoup.py"]
        MainParsel["main_parsel.py"]
        MainAdaptiveBS["main_adaptive_beautifulsoup.py"]
        MainAdaptiveParsel["main_adaptive_parsel.py"]
        MainPW["main_playwright.py"]
        MainPWChrome["main_playwright_chrome.py"]
        MainPWFirefox["main_playwright_firefox.py"]
        MainPWWebkit["main_playwright_webkit.py"]
        MainStagehand["main_stagehand.py"]
    end
    
    subgraph "Docker Base Images"
        DockerPython["apify/actor-python:3.13"]
        DockerPW["apify/actor-python-playwright:3.13"]
        DockerPWCam["apify/actor-python-playwright-camoufox:3.13"]
        DockerPWChrome["apify/actor-python-playwright-chrome:3.13"]
        DockerPWFirefox["apify/actor-python-playwright-firefox:3.13"]
        DockerPWWebkit["apify/actor-python-playwright-webkit:3.13"]
    end
    
    BS --> MainBS
    BS --> DockerPython
    
    Parsel --> MainParsel
    Parsel --> DockerPython

    AdaptiveBS --> MainAdaptiveBS
    AdaptiveBS --> DockerPW

    AdaptiveParsel --> MainAdaptiveParsel
    AdaptiveParsel --> DockerPW
    
    PW --> MainPW
    PW --> DockerPW
    
    PWCam --> MainPW
    PWCam --> DockerPWCam
    
    PWChrome --> MainPWChrome
    PWChrome --> DockerPWChrome
    
    PWFirefox --> MainPWFirefox
    PWFirefox --> DockerPWFirefox
    
    PWWebkit --> MainPWWebkit
    PWWebkit --> DockerPWWebkit

    Stagehand --> MainStagehand
    Stagehand --> DockerPW
```

**Sources:** [src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:4-27](), [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/main.py:1]()

The template includes specialized Docker images for each Playwright browser variant ([src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:4-27]()), with the `playwright-camoufox` variant requiring additional runtime setup ([src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:103-105]()).

## Generated Project Structure

A generated project follows this directory layout:

```mermaid
graph TB
    Root["{{project_name}}/<br/>Project Root"]
    
    Package["{{package_name}}/<br/>Python Package"]
    Init["__init__.py"]
    Main["main.py<br/>Entry Point"]
    Routes["routes.py<br/>Request Handlers"]
    
    Dockerfile["Dockerfile<br/>Container Definition"]
    Pyproject["pyproject.toml<br/>Project Metadata"]
    Requirements["requirements.txt<br/>(pip only)"]
    UVLock["uv.lock<br/>(uv only)"]
    PoetryLock["poetry.lock<br/>(poetry only)"]
    Readme["README.md"]
    
    Root --> Package
    Root --> Dockerfile
    Root --> Pyproject
    Root --> Requirements
    Root --> UVLock
    Root --> PoetryLock
    Root --> Readme
    
    Package --> Init
    Package --> Main
    Package --> Routes
```

**Sources:** [tests/e2e/project_template/test_static_crawlers_templates.py:58-71]()

### Main Entry Point Template

The `main.py` file is generated using template inheritance. The base template ([src/crawlee/project_template/templates/main.py:1-53]()) defines the overall structure with blocks that crawler-specific templates extend:

**Template Blocks:**
- `import`: Crawler class imports
- `http_client_instantiation`: HTTP client configuration
- `pre_main`: Optional setup code before main function
- `instantiation`: Crawler instantiation code

**Conditional Structure:**
```python
# Apify integration (optional)
if enable_apify_integration:
    from apify import Actor
    async with Actor:
        # Crawler code indented
```

**Sources:** [src/crawlee/project_template/templates/main.py:1-53]()

### Routes Template Selection

The `routes.py` file is selected based on crawler type using Jinja2 include directives:

```jinja2
{% if cookiecutter.crawler_type.startswith('playwright') %}
{% include 'routes_playwright.py' %}
{% else %}
{% include 'routes_%s.py' % cookiecutter.__crawler_type %}
{% endif %}
```

**Sources:** [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/routes.py:1-5]()

## Package Manager Support

The template system generates different dependency files and Docker build instructions based on the `package_manager` parameter:

### Poetry Configuration

**Generated Files:**
- `pyproject.toml` with `[tool.poetry]` section
- `poetry.lock` (created during installation)

**Docker Build Steps ([src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:33-54]()):**
1. Install Poetry and `poetry-plugin-export`
2. Copy `pyproject.toml` and `poetry.lock`
3. Export to requirements.txt format
4. Replace Playwright version with pre-installed version
5. Install using pip with `--no-dependencies` flag

### UV Configuration

**Generated Files:**
- `pyproject.toml` with standard format
- `uv.lock` (created during installation)

**Docker Build Steps ([src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:56-71]()):**
1. Install UV package manager
2. Set `UV_PROJECT_ENVIRONMENT="/usr/local"`
3. Copy `pyproject.toml` and `uv.lock`
4. Detect if Playwright is pre-installed
5. Run `uv sync` with conditional Playwright exclusion

### Pip Configuration

**Generated Files:**
- `requirements.txt` with pinned dependencies

**Docker Build Steps ([src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:73-90]()):**
1. Copy `requirements.txt`
2. Replace Playwright version with pre-installed version
3. Install directly with pip

**Sources:** [src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:33-90]()

## Dependency Configuration

The template generates dependency specifications differently for each package manager:

### PyProject.toml Format

The `pyproject.toml` template ([src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml:1-31]()) uses Jinja2 to build the `extras` list:

```jinja2
{% if cookiecutter.crawler_type.startswith('adaptive-') %}
{% set extras = ['adaptive-crawler', 'beautifulsoup', 'parsel'] %}
{% elif cookiecutter.crawler_type.startswith('playwright') %}
{% set extras = ['playwright'] %}
{% elif cookiecutter.crawler_type == 'stagehand' %}
{% set extras = ['stagehand'] %}
{% else %}
{% set extras = [cookiecutter.crawler_type] %}
{% endif %}
{% if cookiecutter.http_client in ('httpx', 'curl-impersonate') %}
{% do extras.append(cookiecutter.http_client) %}
{% endif %}
```

Then outputs: `crawlee[{{ extras|join(',') }}]`

**Additional Dependencies:**
- `camoufox[geoip]~=0.5.6` if crawler_type is `playwright-camoufox`
- `apify` if `enable_apify_integration` is true

### Requirements.txt Format

The `requirements.txt` template ([src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt:1-19]()) uses similar logic but outputs in requirements.txt format:

```
crawlee[playwright,httpx]
apify
camoufox[geoip]~=0.5.6
```

**Sources:** [src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml:1-31](), [src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt:1-19]()

## Docker Image Selection

The Dockerfile template conditionally selects base images using Jinja2 conditionals:

```mermaid
graph TB
    CrawlerType{"crawler_type"}
    
    PlaywrightBase["apify/actor-python-playwright:3.13"]
    CamoufoxBase["apify/actor-python-playwright-camoufox:3.13"]
    ChromeBase["apify/actor-python-playwright-chrome:3.13"]
    FirefoxBase["apify/actor-python-playwright-firefox:3.13"]
    WebkitBase["apify/actor-python-playwright-webkit:3.13"]
    PythonBase["apify/actor-python:3.13"]
    
    CrawlerType -->|"playwright"| PlaywrightBase
    CrawlerType -->|"adaptive-beautifulsoup"| PlaywrightBase
    CrawlerType -->|"adaptive-parsel"| PlaywrightBase
    CrawlerType -->|"stagehand"| PlaywrightBase
    CrawlerType -->|"playwright-camoufox"| CamoufoxBase
    CrawlerType -->|"playwright-chrome"| ChromeBase
    CrawlerType -->|"playwright-firefox"| FirefoxBase
    CrawlerType -->|"playwright-webkit"| WebkitBase
    CrawlerType -->|"beautifulsoup/parsel"| PythonBase
```

**Special Handling:**

For `playwright-camoufox`, the Dockerfile includes an additional step to fetch Camoufox browser files:
```dockerfile
# Fetch camoufox files that are always needed when using camoufox.
RUN python -m camoufox fetch
```

**Sources:** [src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:1-109]()

## HTTP Client Configuration

The template system generates HTTP client instantiation code based on the `http_client` parameter:

```mermaid
graph TB
    HTTPClient{"http_client parameter"}
    
    ImpitImport["from crawlee.http_clients import ImpitHttpClient"]
    HttpxImport["from crawlee.http_clients import HttpxHttpClient"]
    CurlImport["from crawlee.http_clients import CurlImpersonateHttpClient"]
    
    ImpitInst["http_client=ImpitHttpClient()"]
    HttpxInst["http_client=HttpxHttpClient()"]
    CurlInst["http_client=CurlImpersonateHttpClient()"]
    
    HTTPClient -->|"impit"| ImpitImport
    HTTPClient -->|"httpx"| HttpxImport
    HTTPClient -->|"curl-impersonate"| CurlImport
    
    ImpitImport --> ImpitInst
    HttpxImport --> HttpxInst
    CurlImport --> CurlInst
```

The HTTP client is passed to the crawler constructor in the generated code:

```python
crawler = BeautifulSoupCrawler(
    request_handler=router,
    max_requests_per_crawl=10,
    http_client=ImpitHttpClient(),  # Generated based on parameter
)
```

**Sources:** [src/crawlee/project_template/templates/main.py:6-25]()

## E2E Template Testing

The template system is tested end-to-end by generating projects with all parameter combinations and deploying them to Apify:

```mermaid
graph TB
    TestParam["Test Parameters<br/>42 combinations"]
    
    subgraph "Parameter Matrix"
        CT["crawler_type: 10 options"]
        HC["http_client: 3 options"]
        PM["package_manager: 3 options"]
    end
    
    Generate["cookiecutter()<br/>Generate Project"]
    PatchWheel["patch_crawlee_version_in_project()<br/>Use Local Build"]
    ApifyLogin["apify login"]
    ApifyInit["apify init -y"]
    ApifyPush["apify push<br/>Build & Deploy"]
    ApifyRun["actor.start()<br/>Run on Platform"]
    Validate["Validate Output<br/>≥10 requests"]
    
    TestParam --> CT
    TestParam --> HC
    TestParam --> PM
    
    CT --> Generate
    HC --> Generate
    PM --> Generate
    
    Generate --> PatchWheel
    PatchWheel --> ApifyLogin
    ApifyLogin --> ApifyInit
    ApifyInit --> ApifyPush
    ApifyPush --> ApifyRun
    ApifyRun --> Validate
```

**Test Execution ([tests/e2e/project_template/test_static_crawlers_templates.py:47-122]()):**

1. Generate project with `cookiecutter()`
2. Patch Crawlee version to use local wheel build
3. Execute Apify CLI commands: `login`, `init`, `push`
4. Start actor run with 8192 MB memory
5. Wait for completion and validate:
   - Status is `SUCCEEDED`
   - Logs contain stop reason message
   - At least 10 requests were processed

**Sources:** [tests/e2e/project_template/test_static_crawlers_templates.py:19-122](), [tests/e2e/conftest.py:30-64]()

## Template Parameterization Summary

The following table shows how parameters combine to generate different project configurations:

| Crawler Type | HTTP Clients | Package Managers | Docker Base Image | Total Combinations |
|--------------|--------------|------------------|-------------------|-------------------|
| beautifulsoup | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python:3.13 | 9 |
| parsel | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python:3.13 | 9 |
| adaptive-beautifulsoup | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright:3.13 | 9 |
| adaptive-parsel | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright:3.13 | 9 |
| playwright | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright:3.13 | 9 |
| playwright-camoufox | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright-camoufox:3.13 | 9 |
| playwright-chrome | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright-chrome:3.13 | 9 |
| playwright-firefox | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright-firefox:3.13 | 9 |
| playwright-webkit | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright-webkit:3.13 | 9 |
| stagehand | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright:3.13 | 9 |

**Total Valid Combinations:** 90 (10 crawler types × 3 HTTP clients × 3 package managers)

However, the E2E tests run 42 combinations based on pytest parametrization with specific test markers ([tests/e2e/project_template/test_static_crawlers_templates.py:19-46]()).

**Sources:** [tests/e2e/project_template/test_static_crawlers_templates.py:19-53](), [src/crawlee/project_template/cookiecutter.json:2-8]()

---

# Page: crawlee CLI

# crawlee CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/_cli.py](src/crawlee/_cli.py)
- [src/crawlee/project_template/cookiecutter.json](src/crawlee/project_template/cookiecutter.json)
- [src/crawlee/project_template/hooks/post_gen_project.py](src/crawlee/project_template/hooks/post_gen_project.py)
- [src/crawlee/project_template/hooks/pre_gen_project.py](src/crawlee/project_template/hooks/pre_gen_project.py)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile](src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/README.md](src/crawlee/project_template/{{cookiecutter.project_name}}/README.md)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml](src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt](src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/project_template/test_static_crawlers_templates.py](tests/e2e/project_template/test_static_crawlers_templates.py)
- [tests/e2e/project_template/utils.py](tests/e2e/project_template/utils.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



The `crawlee` command-line interface (CLI) provides a convenient way to bootstrap new Crawlee projects. Its primary function is the `create` command, which generates a project structure based on a Cookiecutter template, allowing users to quickly set up a new web scraping or browser automation project with predefined configurations.

## `crawlee create` Command

The `crawlee create` command is the entrypoint for generating new Crawlee projects. It leverages the `cookiecutter` library to create a project directory populated with boilerplate code and configuration files. Users can specify various parameters either through command-line arguments or interactively via prompts.

The command is defined by the `create` function in `src/crawlee/_cli.py` [src/crawlee/_cli.py:133-190]().

### Interactive Prompts

When `crawlee create` is executed without all necessary arguments, it enters an interactive mode, prompting the user for required information. This is handled by several helper functions:
*   `_prompt_for_project_name()`: Prompts for the project name, ensuring it's non-empty and doesn't conflict with existing directories [src/crawlee/_cli.py:63-89]().
*   `_prompt_choice()`: Presents a list of options for parameters like `crawler_type`, `http_client`, and `package_manager`, allowing the user to select one [src/crawlee/_cli.py:105-116]().
*   `_prompt_text()`: Prompts for free-form text input, such as the `start_url` [src/crawlee/_cli.py:91-102]().
*   `_prompt_bool()`: Asks for a yes/no confirmation, used for `enable_apify_integration` and `install_project` [src/crawlee/_cli.py:119-128]().

These interactive prompts are powered by the `inquirer` library [src/crawlee/_cli.py:11-16]().

### Template Parameters

The `create` command supports several key parameters that define the characteristics of the generated project. These parameters are sourced from `src/crawlee/project_template/cookiecutter.json` [src/crawlee/project_template/cookiecutter.json:1-15]() and can be provided as command-line options or selected interactively.

#### `project_name`

This parameter specifies the name of the new project directory. If not provided as an argument, the CLI will prompt the user for it [src/crawlee/_cli.py:135-141](). The `_prompt_for_project_name` function ensures the chosen name is valid and doesn't overwrite an existing directory [src/crawlee/_cli.py:63-89]().

#### `crawler_type`

This parameter determines the type of crawler to be used in the project, influencing the core crawling logic and dependencies. Available choices are defined in `cookiecutter.json` [src/crawlee/project_template/cookiecutter.json:4]() and include:

*   `beautifulsoup`: For static HTML parsing using BeautifulSoup.
*   `parsel`: For static HTML parsing using Parsel.
*   `adaptive-beautifulsoup`: An adaptive crawler using BeautifulSoup.
*   `adaptive-parsel`: An adaptive crawler using Parsel.
*   `playwright`: For browser automation using Playwright.
*   `playwright-camoufox`: Playwright with Camoufox for enhanced stealth.
*   `playwright-chrome`: Playwright specifically with Chrome.
*   `playwright-firefox`: Playwright specifically with Firefox.
*   `playwright-webkit`: Playwright specifically with WebKit.
*   `stagehand`: A specialized crawler.

The `crawler_type` selection impacts the `Dockerfile` [src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:13-26](), `requirements.txt` [src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt:1-12](), and `pyproject.toml` [src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml:1-9]() files, ensuring the correct dependencies and base Docker image are configured.

#### `http_client`

This parameter specifies the HTTP client library for making requests. Choices are:

*   `impit`: The default HTTP client.
*   `httpx`: A modern, async-first HTTP client.
*   `curl-impersonate`: For impersonating cURL requests.

This choice affects the `requirements.txt` [src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt:16-18]() and `pyproject.toml` [src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml:10-12]() files to include the necessary client dependencies.

#### `package_manager`

This parameter defines the Python package manager to be used in the generated project. Options include:

*   `poetry`: A dependency management and packaging tool.
*   `pip`: The standard Python package installer.
*   `uv`: A fast Python package installer and resolver.

The selected package manager influences the `Dockerfile` [src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:32-93](), `requirements.txt` [src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt:1-19](), `pyproject.toml` [src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml:33-40](), and the `README.md` [src/crawlee/project_template/{{cookiecutter.project_name}}/README.md:7-55]() instructions. Pre-generation hooks (`pre_gen_project.py`) validate the presence and version of the chosen package manager [src/crawlee/project_template/hooks/pre_gen_project.py:1-33](). Post-generation hooks (`post_gen_project.py`) handle the initial installation of dependencies if `install_project` is enabled [src/crawlee/project_template/hooks/post_gen_project.py:9-20]().

#### `apify` (enable_apify_integration)

This boolean parameter (`--apify`/`--no-apify`) determines whether the project should include integration with the Apify platform. If enabled, the `apify` package is added to the project's dependencies [src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt:13-15](), and the generated project will be configured for deployment to Apify.

#### `start_url`

This parameter sets the initial URL for the crawler. It defaults to `https://crawlee.dev` [src/crawlee/_cli.py:31]().

### Project Generation Flow

The `crawlee create` command orchestrates the project generation using `cookiecutter.main.cookiecutter` [src/crawlee/_cli.py:23]().

```mermaid
graph TD
    A[crawlee create command] --> B{Parse Arguments / Prompt User};
    B -- project_name --> C[Validate Project Name];
    B -- crawler_type --> D[Select Crawler Type];
    B -- http_client --> E[Select HTTP Client];
    B -- package_manager --> F[Select Package Manager];
    B -- start_url --> G[Set Start URL];
    B -- enable_apify_integration --> H[Set Apify Integration];
    B -- install_project --> I[Set Install Project];

    C --> J{Collect all parameters};
    D --> J;
    E --> J;
    F --> J;
    G --> J;
    H --> J;
    I --> J;

    J --> K[Call cookiecutter.main.cookiecutter];
    K -- template_directory, extra_context --> L[Generate Project Files];
    L --> M[Run pre_gen_project.py hook];
    L --> N[Run post_gen_project.py hook];
    N --> O[Project Created];
```
**Diagram 1: `crawlee create` Command Flow**

Sources:
*   `src/crawlee/_cli.py`
*   `src/crawlee/project_template/cookiecutter.json`
*   `src/crawlee/project_template/hooks/pre_gen_project.py`
*   `src/crawlee/project_template/hooks/post_gen_project.py`

### Example Usage

To create a new project interactively:

```bash
crawlee create
```

To create a project non-interactively with specific parameters:

```bash
crawlee create my-playwright-project --crawler-type playwright --http-client httpx --package-manager uv --apify --start-url "https://example.com" --install
```

This command would generate a project named `my-playwright-project` using the Playwright crawler, httpx as the HTTP client, uv as the package manager, with Apify integration enabled, starting URL set to `https://example.com`, and automatically installing dependencies.

Sources:
*   `src/crawlee/_cli.py`
*   `tests/unit/test_cli.py`

### Implementation Details

The CLI is built using `typer` [src/crawlee/_cli.py:12](). The `template_directory` is dynamically located using `importlib.resources.files` [src/crawlee/_cli.py:24](). The available choices for `crawler_type`, `http_client`, and `package_manager` are read directly from the `cookiecutter.json` file within the template [src/crawlee/_cli.py:25-30]().

```mermaid
graph TD
    A[User executes `crawlee create`] --> B{typer.Typer};
    B --> C[cli.callback];
    C -- version flag --> D[Print __version__];
    C -- no version flag --> E[cli.command(create)];

    E --> F{_prompt_for_project_name};
    F -- project_name --> G{_prompt_choice for crawler_type};
    G -- crawler_type --> H{_prompt_choice for http_client};
    H -- http_client --> I{_prompt_choice for package_manager};
    I -- package_manager --> J{_prompt_text for start_url};
    J -- start_url --> K{_prompt_bool for enable_apify_integration};
    K -- enable_apify_integration --> L{_prompt_bool for install_project};
    L -- install_project --> M[Construct extra_context dictionary];

    M --> N[cookiecutter.main.cookiecutter];
    N -- template=template_directory, no_input=True, extra_context --> O[Project Template Generation];
    O --> P[Success message];

    subgraph Interactive Prompts
        F; G; H; I; J; K; L;
    end
```
**Diagram 2: `crawlee create` Internal Logic**

Sources:
*   `src/crawlee/_cli.py`
*   `src/crawlee/project_template/cookiecutter.json`

---

# Page: Project Template Structure

# Project Template Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/project_template/templates/main.py](src/crawlee/project_template/templates/main.py)
- [src/crawlee/project_template/templates/main_adaptive_beautifulsoup.py](src/crawlee/project_template/templates/main_adaptive_beautifulsoup.py)
- [src/crawlee/project_template/templates/main_adaptive_parsel.py](src/crawlee/project_template/templates/main_adaptive_parsel.py)
- [src/crawlee/project_template/templates/main_beautifulsoup.py](src/crawlee/project_template/templates/main_beautifulsoup.py)
- [src/crawlee/project_template/templates/main_parsel.py](src/crawlee/project_template/templates/main_parsel.py)
- [src/crawlee/project_template/templates/main_playwright.py](src/crawlee/project_template/templates/main_playwright.py)
- [src/crawlee/project_template/templates/main_stagehand.py](src/crawlee/project_template/templates/main_stagehand.py)
- [src/crawlee/project_template/templates/routes_adaptive_beautifulsoup.py](src/crawlee/project_template/templates/routes_adaptive_beautifulsoup.py)
- [src/crawlee/project_template/templates/routes_adaptive_parsel.py](src/crawlee/project_template/templates/routes_adaptive_parsel.py)
- [src/crawlee/project_template/templates/routes_playwright.py](src/crawlee/project_template/templates/routes_playwright.py)
- [src/crawlee/project_template/templates/routes_stagehand.py](src/crawlee/project_template/templates/routes_stagehand.py)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/__main__.py](src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/__main__.py)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/main.py](src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/main.py)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/routes.py](src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/routes.py)

</details>



This page details the structure and generation process of new Crawlee projects using the `crawlee create` CLI command. It covers the generated project layout, the Jinja templating system used for `main.py` and `routes.py` files, the role of Cookiecutter hooks, different Dockerfile flavors, and the end-to-end template tests that ensure the integrity of the generated projects.

## Generated Project Layout

When a new project is created using the `crawlee create` command, it generates a directory structure based on the chosen template parameters. The core of the generated project resides within the `{{cookiecutter.project_name}}` directory, which contains the main application logic and configuration.

The key files and directories within a generated project include:

*   `{{cookiecutter.project_name}}/`: The root directory of the new project.
    *   `{{cookiecutter.__package_name}}/`: The Python package for the crawler.
        *   `main.py`: The entry point of the crawler application. This file orchestrates the crawler's setup and execution. [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/main.py:1]()
        *   `routes.py`: Defines the request routing logic and handlers for different URL patterns. [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/routes.py:1]()
        *   `__main__.py`: The module that allows the package to be run directly using `python -m {{cookiecutter.__package_name}}`. It handles platform-specific configurations like `asyncio` event loop policies for Windows when `curl-impersonate` is used. [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/__main__.py:1-27]()
    *   `Dockerfile`: Defines the Docker image for the crawler, allowing it to be containerized.
    *   `pyproject.toml`: Project configuration file, including dependencies and build settings.
    *   `README.md`: Project README file.

### Project Structure Diagram

```mermaid
graph TD
    A[Project Root] --> B["{{cookiecutter.project_name}}/"]
    B --> C["{{cookiecutter.__package_name}}/"]
    C --> D["main.py"]
    C --> E["routes.py"]
    C --> F["__main__.py"]
    B --> G["Dockerfile"]
    B --> H["pyproject.toml"]
    B --> I["README.md"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
[src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/main.py:1]()
[src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/routes.py:1]()
[src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/__main__.py:1-27]()

## Jinja Template Files

The project generation heavily relies on Jinja2 templating. The `src/crawlee/project_template/templates/` directory contains the base templates for `main.py` and `routes.py`, which are then specialized based on the chosen crawler type and HTTP client.

### `main.py` Templating

The `main.py` file is generated from a base template `src/crawlee/project_template/templates/main.py` [src/crawlee/project_template/templates/main.py:1-53](). This base template includes blocks for importing necessary modules (`import required` block [src/crawlee/project_template/templates/main.py:4-5]()) and instantiating the crawler (`instantiation required` block [src/crawlee/project_template/templates/main.py:35-36]()). It also conditionally imports HTTP client classes based on the `cookiecutter.http_client` parameter [src/crawlee/project_template/templates/main.py:6-12]().

Specific crawler types extend this base `main.py` template. For example:

*   `main_parsel.py`: Extends `main.py` and imports `ParselCrawler`. It defines the `instantiation` block to create a `ParselCrawler` instance. [src/crawlee/project_template/templates/main_parsel.py:1-12]()
*   `main_beautifulsoup.py`: Extends `main.py` and imports `BeautifulSoupCrawler`. It defines the `instantiation` block to create a `BeautifulSoupCrawler` instance. [src/crawlee/project_template/templates/main_beautifulsoup.py:1-12]()
*   `main_playwright.py`: Extends `main.py` and imports `PlaywrightCrawler`. It defines the `instantiation` block to create a `PlaywrightCrawler` instance. [src/crawlee/project_template/templates/main_playwright.py:1-13]()
*   `main_adaptive_beautifulsoup.py`: Extends `main.py` and imports `AdaptivePlaywrightCrawler`. It instantiates `AdaptivePlaywrightCrawler` with `with_beautifulsoup_static_parser`. [src/crawlee/project_template/templates/main_adaptive_beautifulsoup.py:1-12]()
*   `main_adaptive_parsel.py`: Extends `main.py` and imports `AdaptivePlaywrightCrawler`. It instantiates `AdaptivePlaywrightCrawler` with `with_parsel_static_parser`. [src/crawlee/project_template/templates/main_adaptive_parsel.py:1-12]()
*   `main_stagehand.py`: Extends `main.py` and imports `StagehandCrawler` and `StagehandOptions`. It includes logic to retrieve `OPENAI_API_KEY` from environment variables. [src/crawlee/project_template/templates/main_stagehand.py:1-23]()

The final `main.py` in the generated project is determined by `{{cookiecutter.__crawler_type}}` which includes the appropriate specialized template [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/main.py:1]().

### `routes.py` Templating

The `routes.py` file is also generated using Jinja templates. The `src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/routes.py` file acts as a dispatcher [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/routes.py:1-5]().

*   If `cookiecutter.crawler_type` starts with `'playwright'`, it includes `routes_playwright.py`. [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/routes.py:1-2]()
*   Otherwise, it includes a routes file specific to the crawler type, e.g., `routes_beautifulsoup.py`, `routes_parsel.py`, `routes_adaptive_beautifulsoup.py`, `routes_adaptive_parsel.py`, or `routes_stagehand.py`. [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/routes.py:4]()

Examples of routes templates:

*   `routes_playwright.py`: Defines a `Router` for `PlaywrightCrawlingContext` and a `default_handler` that extracts the page title and enqueues links. [src/crawlee/project_template/templates/routes_playwright.py:1-19]()
*   `routes_adaptive_beautifulsoup.py`: Defines a `Router` for `AdaptivePlaywrightCrawlingContext` and a `default_handler` that uses `context.parsed_content.find('title')` to extract the title. [src/crawlee/project_template/templates/routes_adaptive_beautifulsoup.py:1-19]()

### Jinja Templating Flow

```mermaid
graph TD
    A["crawlee create command"] --> B{Cookiecutter Parameters}
    B -- "crawler_type='playwright'" --> C["routes_playwright.py"]
    B -- "crawler_type='beautifulsoup'" --> D["routes_beautifulsoup.py"]
    B -- "crawler_type='parsel'" --> E["routes_parsel.py"]
    B -- "crawler_type='adaptive_beautifulsoup'" --> F["routes_adaptive_beautifulsoup.py"]
    B -- "crawler_type='adaptive_parsel'" --> G["routes_adaptive_parsel.py"]
    B -- "crawler_type='stagehand'" --> H["routes_stagehand.py"]

    B -- "crawler_type='playwright'" --> I["main_playwright.py"]
    B -- "crawler_type='beautifulsoup'" --> J["main_beautifulsoup.py"]
    B -- "crawler_type='parsel'" --> K["main_parsel.py"]
    B -- "crawler_type='adaptive_beautifulsoup'" --> L["main_adaptive_beautifulsoup.py"]
    B -- "crawler_type='adaptive_parsel'" --> M["main_adaptive_parsel.py"]
    B -- "crawler_type='stagehand'" --> N["main_stagehand.py"]

    C --> P["Generated routes.py"]
    D --> P
    E --> P
    F --> P
    G --> P
    H --> P

    I --> Q["Generated main.py"]
    J --> Q
    K --> Q
    L --> Q
    M --> Q
    N --> Q

    P & Q --> R["Final Project Files"]
```
Sources:
[src/crawlee/project_template/templates/main.py:1-53]()
[src/crawlee/project_template/templates/main_parsel.py:1-12]()
[src/crawlee/project_template/templates/main_beautifulsoup.py:1-12]()
[src/crawlee/project_template/templates/main_playwright.py:1-13]()
[src/crawlee/project_template/templates/main_adaptive_beautifulsoup.py:1-12]()
[src/crawlee/project_template/templates/main_adaptive_parsel.py:1-12]()
[src/crawlee/project_template/templates/main_stagehand.py:1-23]()
[src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/main.py:1]()
[src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/routes.py:1-5]()
[src/crawlee/project_template/templates/routes_playwright.py:1-19]()
[src/crawlee/project_template/templates/routes_adaptive_beautifulsoup.py:1-19]()

## Cookiecutter Hooks

Cookiecutter hooks are scripts that run before or after the template generation process. While not explicitly detailed in the provided snippets, they are typically used for tasks like:

*   **Pre-generation hooks**: Validating user input, setting up environment variables, or performing initial checks.
*   **Post-generation hooks**: Running `git init`, installing dependencies, or printing instructions to the user.

These hooks ensure that the generated project is immediately usable and correctly configured.

Sources:
N/A (General Cookiecutter knowledge)

## Dockerfile Flavors

The `Dockerfile` generated for a new project can vary based on the chosen `crawler_type` and `http_client`. Different crawler types might require different base images or system dependencies. For instance, Playwright-based crawlers require browser binaries, which would necessitate a larger base image or specific installation steps within the Dockerfile. Similarly, `curl-impersonate` might have specific library dependencies.

The templating system allows for conditional inclusion of Dockerfile instructions to accommodate these variations, ensuring that the generated Dockerfile is optimized for the selected crawler configuration.

Sources:
N/A (Inferred from `crawler_type` and `http_client` parameters)

## E2E Template Tests

To ensure the correctness and functionality of the generated project templates, end-to-end (E2E) tests are implemented. These tests typically:

1.  **Generate a project**: Use the `crawlee create` command with various combinations of template parameters (e.g., different `crawler_type`, `http_client`, `apify` integration).
2.  **Build the project**: Attempt to build the generated project, including its Docker image if applicable.
3.  **Run the crawler**: Execute the generated crawler code.
4.  **Verify output**: Check if the crawler produces the expected output (e.g., data in a dataset, logs, successful completion).

These E2E tests are crucial for maintaining the quality and reliability of the project templates, catching regressions whenever changes are made to the template files or the `crawlee create` logic.

Sources:
N/A (General E2E testing principles for templates)

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_checks.yaml](.github/workflows/_checks.yaml)
- [.github/workflows/manual_release_beta.yaml](.github/workflows/manual_release_beta.yaml)
- [.github/workflows/manual_release_docs.yaml](.github/workflows/manual_release_docs.yaml)
- [.github/workflows/manual_release_stable.yaml](.github/workflows/manual_release_stable.yaml)
- [.github/workflows/manual_version_docs.yaml](.github/workflows/manual_version_docs.yaml)
- [.github/workflows/on_issue.yaml](.github/workflows/on_issue.yaml)
- [.github/workflows/on_master.yaml](.github/workflows/on_master.yaml)
- [.github/workflows/on_pull_request.yaml](.github/workflows/on_pull_request.yaml)
- [.github/workflows/on_schedule_tests.yaml](.github/workflows/on_schedule_tests.yaml)
- [.github/workflows/update_playwright_version.yaml](.github/workflows/update_playwright_version.yaml)

</details>



**Purpose**: This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for Crawlee Python. It covers the GitHub Actions workflows that automate code quality checks, testing, releases, documentation deployment, and template validation. For information about local development and testing, see [Local Setup and Dependencies](#9.1) and [Testing Infrastructure](#9.3). For details on the release automation process itself, see [Release Automation](#11.2). For code quality enforcement details, see [Code Quality Checks](#11.3).

**Scope**: This page focuses on the workflow orchestration, pipeline architecture, and integration points between different automation jobs. It does not cover the implementation details of individual checks (linting, type checking) or the content of documentation generation.

## CI/CD Architecture Overview

The Crawlee Python CI/CD system is built on GitHub Actions and consists of several primary workflows that handle different automation concerns. The workflows are designed to be composable, with shared logic extracted into reusable workflows from the `apify/workflows` repository.

### Overall Pipeline Flow

```mermaid
graph TD
    Dev["Developer<br/>Local Changes"]
    PR_Open["Pull Request<br/>Opened"]
    PR_Update["Pull Request<br/>Updated"]
    Push_Master["Push to master"]
    Manual_Dispatch["Manual Trigger<br/>(workflow_dispatch)"]
    Scheduled_Cron["Scheduled Cron"]

    subgraph "Core Workflows"
        on_pull_request[".github/workflows/on_pull_request.yaml"]
        on_master[".github/workflows/on_master.yaml"]
        on_issue[".github/workflows/on_issue.yaml"]
        on_schedule_tests[".github/workflows/on_schedule_tests.yaml"]
        update_playwright_version[".github/workflows/update_playwright_version.yaml"]
    end

    subgraph "Reusable Workflows (called by others)"
        _checks[".github/workflows/_checks.yaml"]
        manual_release_beta[".github/workflows/manual_release_beta.yaml"]
        manual_release_stable[".github/workflows/manual_release_stable.yaml"]
        manual_release_docs[".github/workflows/manual_release_docs.yaml"]
        manual_version_docs[".github/workflows/manual_version_docs.yaml"]
    end

    Dev --> PR_Open
    Dev --> Push_Master
    PR_Open --> on_issue
    PR_Open --> on_pull_request
    PR_Update --> on_pull_request

    on_pull_request --> _checks
    on_master --> _checks
    Manual_Dispatch --> _checks

    _checks --> ActionsLint["Actions lint check"]
    _checks --> SpellCheck["Spell check"]
    _checks --> LintCheck["Lint check"]
    _checks --> TypeCheck["Type check"]
    _checks --> MarkdownLint["Markdown lint check"]
    _checks --> WebsiteLint["Website lint check"]
    _checks --> ImageLint["Image lint check"]
    _checks --> UnitTests["Unit tests"]
    _checks --> PackageCheck["Package check"]
    _checks --> DocCheck["Doc check"]

    Push_Master -- "If commit starts with 'docs'" --> manual_release_docs
    Push_Master -- "If commit starts with 'feat', 'fix', 'perf', 'refactor', 'style'" --> manual_release_beta

    Manual_Dispatch -- "Trigger Beta Release" --> manual_release_beta
    Manual_Dispatch -- "Trigger Stable Release" --> manual_release_stable
    Manual_Dispatch -- "Trigger Docs Release" --> manual_release_docs
    Manual_Dispatch -- "Trigger Docs Versioning" --> manual_version_docs

    manual_release_beta --> PyPIPublishBeta["PyPI Publish (Beta)"]
    manual_release_beta --> manual_release_docs["Doc Release Post Publish"]

    manual_release_stable --> PyPIPublishStable["PyPI Publish (Stable)"]
    manual_release_stable --> GitHubRelease["GitHub Release"]
    manual_release_stable --> manual_version_docs["Version Docs"]
    manual_release_stable --> manual_release_docs["Doc Release"]

    manual_release_docs --> GitHubPages["GitHub Pages Deployment"]
    manual_release_docs --> CloudFrontInvalidation["CloudFront Cache Invalidation"]

    Scheduled_Cron --> on_schedule_tests
    Manual_Dispatch -- "Trigger Scheduled Tests" --> on_schedule_tests
    on_schedule_tests --> E2ETests["End-to-end tests"]
    on_schedule_tests --> NotifyOnFailure["Notify Slack on failure"]

    Scheduled_Cron --> update_playwright_version
    Manual_Dispatch -- "Trigger Playwright Update" --> update_playwright_version
    update_playwright_version --> CreatePR["Create/Update PR"]

    on_issue --> LabelIssues["Add labels"]
```

**Sources**: [.github/workflows/_checks.yaml:1-188](), [.github/workflows/on_schedule_tests.yaml:1-193](), [.github/workflows/manual_release_docs.yaml:1-104](), [.github/workflows/manual_version_docs.yaml:1-131](), [.github/workflows/manual_release_stable.yaml:1-164](), [.github/workflows/on_master.yaml:1-68](), [.github/workflows/manual_release_beta.yaml:1-109](), [.github/workflows/update_playwright_version.yaml:1-97](), [.github/workflows/on_pull_request.yaml:1-21](), [.github/workflows/on_issue.yaml:1-34]()

## Workflow Trigger Matrix

The following table summarizes when each workflow executes and what triggers it:

| Workflow | Pull Request | Push to Master | Manual Dispatch | Scheduled | Called by Others |
|:------------------------------------|:------------:|:--------------:|:---------------:|:---------:|:----------------:|
| `_checks.yaml` | ✓ | ✓ | ✓ | - | ✓ |
| `on_pull_request.yaml` | ✓ | - | - | - | - |
| `on_master.yaml` | - | ✓ | ✓ | - | - |
| `on_issue.yaml` | ✓ (target) | - | - | - | - |
| `on_schedule_tests.yaml` | ✓ | - | ✓ | ✓ | - |
| `update_playwright_version.yaml` | - | - | ✓ | ✓ | - |
| `manual_release_beta.yaml` | - | ✓ | ✓ | - | - |
| `manual_release_stable.yaml` | - | - | ✓ | - | - |
| `manual_release_docs.yaml` | - | - | ✓ | - | ✓ |
| `manual_version_docs.yaml` | - | - | ✓ | - | ✓ |

**Sources**: [.github/workflows/_checks.yaml:3-7](), [.github/workflows/on_pull_request.yaml:3-6](), [.github/workflows/on_master.yaml:3-19](), [.github/workflows/on_issue.yaml:3-11](), [.github/workflows/on_schedule_tests.yaml:3-24](), [.github/workflows/update_playwright_version.yaml:3-10](), [.github/workflows/manual_release_beta.yaml:3-10](), [.github/workflows/manual_release_stable.yaml:3-23](), [.github/workflows/manual_release_docs.yaml:3-21](), [.github/workflows/manual_version_docs.yaml:3-21]()

## Workflow Architecture

The CI/CD pipeline is structured around a core reusable workflow, `_checks.yaml`, which encapsulates all code quality and testing jobs. Other workflows then orchestrate calls to this reusable workflow or other specialized workflows based on their triggers and purpose. For details, see [Workflow Architecture](#11.1).

## Release Automation

The project employs a robust release automation system that supports both beta and stable releases, integrates with conventional commits, and handles PyPI publishing and GitHub release creation. For details, see [Release Automation](#11.2).

## Code Quality Checks

A comprehensive suite of code quality checks is enforced in the CI pipeline, including linting, type checking, spell checking, and various static analysis tools. These checks run on every pull request and push to `master`. For details, see [Code Quality Checks](#11.3).

---

# Page: Workflow Architecture

# Workflow Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/_checks.yaml](.github/workflows/_checks.yaml)
- [.github/workflows/factory_review.yaml](.github/workflows/factory_review.yaml)
- [.github/workflows/manual_release_beta.yaml](.github/workflows/manual_release_beta.yaml)
- [.github/workflows/manual_release_docs.yaml](.github/workflows/manual_release_docs.yaml)
- [.github/workflows/manual_release_stable.yaml](.github/workflows/manual_release_stable.yaml)
- [.github/workflows/manual_version_docs.yaml](.github/workflows/manual_version_docs.yaml)
- [.github/workflows/on_issue.yaml](.github/workflows/on_issue.yaml)
- [.github/workflows/on_master.yaml](.github/workflows/on_master.yaml)
- [.github/workflows/on_pull_request.yaml](.github/workflows/on_pull_request.yaml)
- [.github/workflows/on_schedule_tests.yaml](.github/workflows/on_schedule_tests.yaml)
- [.github/workflows/update_playwright_version.yaml](.github/workflows/update_playwright_version.yaml)

</details>



## Purpose and Scope

This document describes the GitHub Actions workflow architecture used in the Crawlee Python repository. It covers the trigger system, reusable workflow pattern, workflow orchestration, and the relationship between trigger workflows and reusable workflows.

For information about specific release processes, see [API Documentation Generation](#12.2). For details on code quality check implementations, see [Code Quality Checks](#12.3).

## Overview

The CI/CD system is organized around a **reusable workflow pattern** where core functionality is implemented in modular workflows (prefixed with `_`) that are called by orchestrator workflows triggered by repository events. This design promotes code reuse, maintainability, and consistent behavior across different trigger contexts.

### Workflow Categories

| Category | Workflows | Purpose |
|----------|-----------|---------|
| **Reusable Workflows** | `_checks.yaml`, `_release_docs.yaml`, `manual_version_docs.yaml` | Core functionality that can be invoked by multiple triggers |
| **Orchestrator Workflows** | `on_master.yaml`, `on_pull_request.yaml` | Coordinate reusable workflows based on repository events |
| **Release Workflows** | `manual_release_stable.yaml`, `manual_release_beta.yaml` | Handle release processes with multi-step orchestration |
| **Scheduled Workflows** | `on_schedule_tests.yaml`, `update_playwright_version.yaml` | Run periodic tasks like E2E template tests or dependency updates |
| **Utility Workflows** | `on_issue.yaml`, `factory_review.yaml` | Automated repository management tasks |

Sources: [.github/workflows/_checks.yaml:1-188](), [.github/workflows/_release_docs.yaml:1-105](), [.github/workflows/manual_version_docs.yaml:1-131](), [.github/workflows/on_master.yaml:1-68](), [.github/workflows/on_pull_request.yaml:1-21](), [.github/workflows/manual_release_stable.yaml:1-164](), [.github/workflows/manual_release_beta.yaml:1-109](), [.github/workflows/on_schedule_tests.yaml:1-193](), [.github/workflows/update_playwright_version.yaml:1-97](), [.github/workflows/on_issue.yaml:1-34](), [.github/workflows/factory_review.yaml:1-34]()

## System Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMaster[("push (master branch)")]
        PullRequest[("pull_request")]
        WorkflowDispatch[("workflow_dispatch (manual)")]
        Schedule[("schedule (cron)")]
        IssueOpened[("issues (opened)")]
        PullRequestTarget[("pull_request_target")]
    end
    
    subgraph "Orchestrator Workflows"
        OnMaster["on_master.yaml"]
        OnPR["on_pull_request.yaml"]
        ManualReleaseStable["manual_release_stable.yaml"]
        ManualReleaseBeta["manual_release_beta.yaml"]
        ScheduledTests["on_schedule_tests.yaml"]
        UpdatePlaywright["update_playwright_version.yaml"]
        OnIssue["on_issue.yaml"]
        FactoryReview["factory_review.yaml"]
    end
    
    subgraph "Reusable Workflows"
        Checks["_checks.yaml"]
        ReleaseDocs["manual_release_docs.yaml"]
        VersionDocs["manual_version_docs.yaml"]
    end
    
    subgraph "External Workflows (apify/workflows)"
        ApifyPythonLint["python_lint_check.yaml"]
        ApifyPythonType["python_type_check.yaml"]
        ApifyPythonUnitTests["python_unit_tests.yaml"]
        ApifyPythonDocsCheck["python_docs_check.yaml"]
        ApifyPythonBumpChangelog["python_bump_and_update_changelog.yaml"]
        ApifyGitCliffRelease["git-cliff-release@main"]
        ApifyActionsPnpmInstall["pnpm-install@v1.6.2"]
        ApifyActionsSetupNode["setup-node@v7.1.0"]
        ApifyActionsSetupPython["setup-python@v7.0.0"]
        ApifyActionsSetupUv["setup-uv@v10.3.0"]
        ApifyActionsCheckout["checkout@v7.0.1"]
        ApifyActionsActionlint["actionlint@v1.7.12"]
        ApifyActionsTypos["typos@v1.51.1"]
        ApifyActionsChangedFiles["changed-files@v47.0.6"]
        ApifyActionsPythonPackageCheck["python-package-check@v1.6.2"]
        ApifyActionsConfigurePages["configure-pages@v6.0.0"]
        ApifyActionsUploadPagesArtifact["upload-pages-artifact@v5.0.0"]
        ApifyActionsDeployPages["deploy-pages@v5.0.1"]
        ApifyActionsWaitForChecks["wait-for-checks@v1.6.2"]
        ApifyActionsSignedCommit["signed-commit@v1.6.2"]
        ApifyActionsPrTitleCheck["pr-title-check@v1.6.2"]
        ApifyActionsExecuteWorkflow["execute-workflow@v1.6.2"]
        ApifyActionsPreparePypiDistribution["prepare-pypi-distribution@v1.6.2"]
        ApifyActionsPypaPublish["pypa/gh-action-pypi-publish@release/v1"]
        ApifyActionsSetupApifyCli["setup-apify-cli-action@v1.1.0"]
        ApifyActionsGithubScript["github-script@v9.0.0"]
        ApifyAiDeveloperFactoryReview["apify/ai-developer/.github/workflows/_factory_review.yaml@main"]
    end
    
    PushMaster --> OnMaster
    PullRequest --> OnPR
    WorkflowDispatch --> OnMaster
    WorkflowDispatch --> ManualReleaseStable
    WorkflowDispatch --> ManualReleaseBeta
    WorkflowDispatch --> ScheduledTests
    WorkflowDispatch --> UpdatePlaywright
    Schedule --> ScheduledTests
    Schedule --> UpdatePlaywright
    IssueOpened --> OnIssue
    PullRequestTarget --> OnIssue
    PullRequestTarget --> FactoryReview
    
    OnMaster --> Checks
    OnMaster --> ReleaseDocs
    OnMaster --> ManualReleaseBeta
    
    OnPR --> Checks
    OnPR --> ApifyActionsPrTitleCheck
    
    ManualReleaseStable --> Checks
    ManualReleaseStable --> ApifyGitCliffRelease
    ManualReleaseStable --> ApifyPythonBumpChangelog
    ManualReleaseStable --> ApifyActionsPypaPublish
    ManualReleaseStable --> VersionDocs
    ManualReleaseStable --> ReleaseDocs
    
    ManualReleaseBeta --> Checks
    ManualReleaseBeta --> ApifyGitCliffRelease
    ManualReleaseBeta --> ApifyPythonBumpChangelog
    ManualReleaseBeta --> ApifyActionsPypaPublish
    ManualReleaseBeta --> ReleaseDocs
    
    ScheduledTests --> ApifyActionsCheckout
    ScheduledTests --> ApifyActionsSetupNode
    ScheduledTests --> ApifyActionsSetupApifyCli
    ScheduledTests --> ApifyActionsSetupPython
    ScheduledTests --> ApifyActionsSetupUv
    
    UpdatePlaywright --> ApifyActionsCheckout
    UpdatePlaywright --> ApifyActionsSetupPython
    UpdatePlaywright --> ApifyActionsSignedCommit
    UpdatePlaywright --> ApifyActionsChangedFiles
    
    OnIssue --> ApifyActionsGithubScript
    
    Checks --> ApifyActionsActionlint
    Checks --> ApifyActionsTypos
    Checks --> ApifyPythonLint
    Checks --> ApifyPythonType
    Checks --> ApifyPythonDocsCheck
    Checks --> ApifyActionsChangedFiles
    Checks --> ApifyPythonUnitTests
    Checks --> ApifyActionsPythonPackageCheck
    Checks --> ApifyActionsSetupNode
    Checks --> ApifyActionsSetupUv
    Checks --> ApifyActionsCheckout
    Checks --> ApifyActionsPnpmInstall
    
    ReleaseDocs --> ApifyActionsCheckout
    ReleaseDocs --> ApifyActionsSetupNode
    ReleaseDocs --> ApifyActionsSetupPython
    ReleaseDocs --> ApifyActionsSetupUv
    ReleaseDocs --> ApifyActionsPnpmInstall
    ReleaseDocs --> ApifyActionsConfigurePages
    ReleaseDocs --> ApifyActionsUploadPagesArtifact
    ReleaseDocs --> ApifyActionsDeployPages
    ReleaseDocs --> ApifyActionsWaitForChecks
    
    VersionDocs --> ApifyActionsCheckout
    VersionDocs --> ApifyActionsSetupNode
    VersionDocs --> ApifyActionsSetupPython
    VersionDocs --> ApifyActionsSetupUv
    VersionDocs --> ApifyActionsPnpmInstall
    VersionDocs --> ApifyActionsSignedCommit
    VersionDocs --> ApifyActionsWaitForChecks
```

**Diagram: Overall Workflow Orchestration Architecture**

This diagram shows how trigger events connect to orchestrator workflows, which in turn invoke reusable workflows and external shared workflows from the `apify/workflows` repository.

Sources: [.github/workflows/on_master.yaml:3-9](), [.github/workflows/on_pull_request.yaml:3-5](), [.github/workflows/manual_release_stable.yaml:3-22](), [.github/workflows/manual_release_beta.yaml:3-10](), [.github/workflows/on_schedule_tests.yaml:3-24](), [.github/workflows/update_playwright_version.yaml:3-9](), [.github/workflows/on_issue.yaml:3-11](), [.github/workflows/factory_review.yaml:8-15]()

## Reusable Workflow Pattern

### Workflow Call Mechanism

Reusable workflows use two trigger types: `workflow_dispatch` for manual execution and `workflow_call` for invocation by other workflows:

```yaml
on:
  workflow_dispatch:  # Manual trigger from GitHub UI
  workflow_call:      # Invocation by another workflow
```

This dual-trigger pattern allows workflows to be both tested independently and composed into larger orchestrations.

Sources: [.github/workflows/_checks.yaml:3-14](), [.github/workflows/manual_release_docs.yaml:3-21](), [.github/workflows/manual_version_docs.yaml:3-21]()

### Naming Convention

Reusable workflows are typically prefixed with `_` (e.g., `_checks.yaml`) or named `manual_*.yaml` if they are primarily intended for manual invocation but can also be called by other workflows.

| Reusable Workflow | Purpose |
|-------------------|---------|
| `_checks.yaml` | Comprehensive code quality checks and unit tests |
| `manual_release_docs.yaml` | Documentation build and deployment to GitHub Pages |
| `manual_version_docs.yaml` | Snapshots the current documentation version |

Sources: [.github/workflows/_checks.yaml:1](), [.github/workflows/manual_release_docs.yaml:1](), [.github/workflows/manual_version_docs.yaml:1]()

### Invocation Pattern

Orchestrator workflows invoke reusable workflows using the `uses` keyword with explicit path references:

```yaml
jobs:
  checks:
    name: Checks
    uses: ./.github/workflows/_checks.yaml
    with:
      run_tests: ${{ github.event_name == 'push' && !startsWith(github.event.head_commit.message, 'docs') || github.event_name == 'workflow_dispatch' && inputs.run_tests }}
    secrets: inherit
```

The `secrets: inherit` clause passes all secrets from the calling workflow to the reusable workflow, necessary for operations requiring authentication (e.g., Codecov uploads).

Sources: [.github/workflows/on_master.yaml:24-31](), [.github/workflows/on_pull_request.yaml:18-21]()

### Input/Output Passing

Reusable workflows can accept inputs and produce outputs for workflow composition:

```yaml
# manual_release_docs.yaml accepts a ref input
workflow_call:
  inputs:
    ref:
      description: Commit SHA or ref to build the docs from. If empty, the triggering ref is used.
      required: false
      type: string
      default: ""

# manual_release_stable.yaml passes the branch name to manual_release_docs.yaml
doc_release:
  needs: [changelog_update, pypi_publish, version_docs]
  permissions:
    contents: write
    pages: write
    id-token: write
    checks: read
  uses: ./.github/workflows/manual_release_docs.yaml
  with:
    # Build from the up-to-date branch tip, not the workflow-dispatch ref. The default checkout
    # pins to the dispatch commit (pre-bump), which predates the changelog finalization and the
    # version snapshot pushed earlier in this run — so the docs would be redeployed from stale
    # content (e.g. the changelog stuck at "not yet released").
    ref: ${{ github.ref_name }}
  secrets: inherit
```

This allows workflows to operate on specific Git references, such as commits created by earlier jobs.

Sources: [.github/workflows/manual_release_docs.yaml:14-21](), [.github/workflows/manual_release_stable.yaml:149-164]()

## Code Quality and Testing Workflow (_checks.yaml)

```mermaid
graph TD
    Checks["_checks.yaml"]
    
    Checks --> ActionsLint["actions_lint_check<br/>rhysd/actionlint@v1.7.12"]
    Checks --> SpellCheck["spell_check<br/>crate-ci/typos@v1.51.1"]
    Checks --> LintCheck["lint_check<br/>apify/workflows/.../python_lint_check.yaml"]
    Checks --> TypeCheck["type_check<br/>apify/workflows/.../python_type_check.yaml"]
    Checks --> MarkdownLintCheck["markdown_lint_check<br/>pnpm lint:md"]
    Checks --> WebsiteLintCheck["website_lint_check<br/>pnpm lint:code, pnpm format:check"]
    Checks --> ImageLintCheck["image_lint_check<br/>tj-actions/changed-files@v47.0.6"]
    Checks --> UnitTests["unit_tests<br/>apify/workflows/.../python_unit_tests.yaml"]
    Checks --> PackageCheck["package_check<br/>uv run poe build, python-package-check@v1.6.2"]
    Checks --> DocCheck["doc_check<br/>apify/workflows/.../python_docs_check.yaml"]
    
    UnitTests -- "if: inputs.run_tests" --> PythonVersionsAndOS["Python: 3.10-3.15<br/>OS: ubuntu, windows, macos"]
    LintCheck --> PythonVersions["Python: 3.10-3.15"]
    TypeCheck --> PythonVersions
```

**Diagram: Code Quality and Testing Job Structure**

The `_checks.yaml` workflow orchestrates a comprehensive suite of checks:

1.  **actions_lint_check**: Validates GitHub Actions workflow syntax using `actionlint`.
2.  **spell_check**: Checks for typos in documentation and code using the `typos` tool.
3.  **lint_check**: Runs Python linting across all supported Python versions via an external workflow.
4.  **type_check**: Runs Python type checking across all supported Python versions via an external workflow.
5.  **markdown_lint_check**: Lints Markdown files in the `website` directory.
6.  **website_lint_check**: Lints and formats website code.
7.  **image_lint_check**: Ensures documentation images are optimized `.webp` format.
8.  **unit_tests**: Runs unit tests across a matrix of Python versions and operating systems. This job is conditional, running only if `inputs.run_tests` is true.
9.  **package_check**: Builds and verifies the Python package, including checking `all` extras with older `pip` versions.
10. **doc_check**: Runs documentation checks via an external workflow.

These jobs run in parallel with some dependencies on `inputs.run_tests` for the `unit_tests` job.

Sources: [.github/workflows/_checks.yaml:1-188]()

## Pull Request Orchestration (on_pull_request.yaml)

```mermaid
graph TD
    PREvent["pull_request event"]
    
    PREvent --> PRTitleCheck["pr_title_check<br/>apify/actions/pr-title-check@v1.6.2"]
    PREvent --> Checks["checks<br/>uses: ./.github/workflows/_checks.yaml"]
```

**Diagram: Pull Request Workflow Execution Flow**

The `on_pull_request.yaml` orchestrator runs two independent job groups:

1.  **pr_title_check**: Validates the PR title follows the Conventional Commits format.
2.  **checks**: Invokes the `_checks.yaml` reusable workflow, which performs all code quality and testing checks.

All jobs run in parallel with no dependencies.

Sources: [.github/workflows/on_pull_request.yaml:1-21]()

## Master Branch Orchestration (on_master.yaml)

```mermaid
graph TD
    PushMaster["push to master branch"]
    WorkflowDispatchMaster["workflow_dispatch (manual)"]
    
    PushMaster --> ChecksJob
    WorkflowDispatchMaster --> ChecksJob
    
    ChecksJob["checks<br/>uses: ./.github/workflows/_checks.yaml"]
    
    ChecksJob -- "if: github.event_name == 'push' && startsWith(github.event.head_commit.message, 'docs')" --> DocReleaseJob["doc_release<br/>uses: ./.github/workflows/manual_release_docs.yaml"]
    
    ChecksJob -- "if: github.event_name == 'push' && (startsWith(head_commit.message, 'feat') || startsWith(head_commit.message, 'fix') || ...)" --> BetaReleaseDispatch["beta_release<br/>apify/actions/execute-workflow@v1.6.2<br/>workflow: manual_release_beta.yaml"]
```

**Diagram: Master Branch Conditional Workflow Orchestration**

The `on_master.yaml` workflow orchestrates actions based on push events to the `master` branch or manual `workflow_dispatch` triggers:

1.  **checks**: This job always runs, invoking the `_checks.yaml` reusable workflow. It conditionally runs unit tests:
    *   On `push` events, tests are skipped for commits starting with `docs`.
    *   On `workflow_dispatch`, the `run_tests` input determines if tests are run.
    Sources: [.github/workflows/on_master.yaml:24-31]()

2.  **doc_release**: This job runs only on `push` events to `master` if the commit message starts with `docs`. It invokes the `manual_release_docs.yaml` workflow to build and deploy documentation.
    Sources: [.github/workflows/on_master.yaml:33-45]()

3.  **beta_release**: This job runs only on `push` events to `master` if the commit message starts with `feat`, `fix`, `perf`, `refactor`, or `style`. It dispatches the `manual_release_beta.yaml` workflow, which handles the beta release process. This dispatch mechanism is used because PyPI's Trusted Publishing does not support reusable workflows directly for security reasons.
    Sources: [.github/workflows/on_master.yaml:47-68]()

### Concurrency Control

The workflow uses concurrency control for release-related jobs:

```yaml
concurrency:
  group: release
  cancel-in-progress: false
```

This ensures only one release process runs at a time, preventing conflicts during changelog updates and PyPI publishing.

Sources: [.github/workflows/manual_release_stable.yaml:24-27](), [.github/workflows/manual_release_beta.yaml:12-15]()

## Manual Stable Release Workflow (manual_release_stable.yaml)

```mermaid
graph TD
    ManualTrigger["workflow_dispatch<br/>inputs: release_type, custom_version"]
    
    ManualTrigger --> WaitForChecks["wait_for_checks<br/>apify/actions/wait-for-checks@v1.6.2"]
    
    WaitForChecks --> ReleasePrepare["release_prepare<br/>apify/actions/git-cliff-release@v1.6.2<br/>outputs: version_number, tag_name, release_notes, changelog_artifact_name"]
    
    ReleasePrepare --> ChangelogUpdate["changelog_update<br/>apify/workflows/.../python_bump_and_update_changelog.yaml"]
    
    ChangelogUpdate --> GitHubRelease["github_release<br/>softprops/action-gh-release@v3.0.3"]
    ChangelogUpdate --> PypiPublish["pypi_publish<br/>pypa/gh-action-pypi-publish@release/v1"]
    
    PypiPublish --> VersionDocs["version_docs<br/>uses: ./.github/workflows/manual_version_docs.yaml"]
    
    VersionDocs --> DocRelease["doc_release<br/>uses: ./.github/workflows/manual_release_docs.yaml"]
```

**Diagram: Manual Stable Release Job Dependencies**

The `manual_release_stable.yaml` workflow implements a multi-stage release process triggered manually:

### Stage 1: Trigger and Pre-checks

```yaml
on:
  workflow_dispatch:
    inputs:
      release_type:
        description: Release type
        required: true
        type: choice
        default: auto
        options:
          - auto
          - custom
          - patch
          - minor
          - major
      custom_version:
        description: The custom version to bump to (only for "custom" type)
        required: false
        type: string
        default: ""
```

Developers can trigger releases manually with options for automatic version determination (based on conventional commits), explicit semantic version bumps (patch/minor/major), or custom version numbers.
The `wait_for_checks` job ensures that the `Checks` workflow has already succeeded on the current commit before proceeding.
Sources: [.github/workflows/manual_release_stable.yaml:3-22](), [.github/workflows/manual_release_stable.yaml:32-44]()

### Stage 2: Version Determination and Changelog Preparation

The `release_prepare` job uses the `git-cliff-release` action to:
- Analyze conventional commits since the last release.
- Determine the next version number based on `release_type` input.
- Generate changelog entries and release notes.
- Output these values for downstream jobs.
Sources: [.github/workflows/manual_release_stable.yaml:46-62]()

### Stage 3: Changelog Update and Version Bump

The `changelog_update` job bumps the version in `pyproject.toml`, updates `CHANGELOG.md`, commits changes, and outputs the commit SHA (`changelog_commitish`) for subsequent jobs to reference.
Sources: [.github/workflows/manual_release_stable.yaml:64-72]()

### Stage 4: Dual Publishing

Two jobs run in parallel after the changelog update:

**GitHub Release** (`github_release`):
- Creates a GitHub release with the tag name.
- Uses the release notes from `release_prepare`.
- References the `changelog_commitish` as the target.
Sources: [.github/workflows/manual_release_stable.yaml:74-90]()

**PyPI Publishing** (`pypi_publish`):
- Uses the `pypi` environment with `id-token: write` permission for OIDC authentication.
- Prepares distribution files from the `changelog_commitish` ref.
- Publishes to PyPI using `pypa/gh-action-pypi-publish@release/v1`.
Sources: [.github/workflows/manual_release_stable.yaml:91-132]()

### Stage 5: Documentation Versioning and Deployment

After PyPI publishing, the `version_docs` job is called to snapshot the current documentation version. This is followed by `doc_release`, which builds and deploys the documentation, ensuring the newly released version's docs are available.
Sources: [.github/workflows/manual_release_stable.yaml:136-164]()

## Documentation Release Workflow (manual_release_docs.yaml)

The `manual_release_docs.yaml` workflow handles building and deploying the Docusaurus documentation site:

```yaml
on:
  # Runs when manually triggered from the GitHub UI.
  workflow_dispatch:
    inputs:
      ref:
        description: Commit SHA or ref to build the docs from. If empty, the triggering ref is used.
        required: false
        type: string
        default: ""

  # Runs when invoked by another workflow.
  workflow_call:
    inputs:
      ref:
        description: Commit SHA or ref to build the docs from. If empty, the triggering ref is used.
        required: false
        type: string
        default: ""
```

### Build Process

1.  `wait_for_checks`: Gates manual dispatches on the `Checks` workflow succeeding.
2.  `Checkout repository`: Checks out the repository at the specified `ref`.
3.  `Set up Node`: Configures Node.js.
4.  `Set up Python`: Configures Python.
5.  `Set up uv package manager`: Configures `uv`.
6.  `Install Python dependencies`: Installs development Python dependencies.
7.  `Install pnpm and website dependencies`: Installs Node.js dependencies for the website.
8.  `Build Docusaurus docs`: Executes `uv run poe build-docs`.
9.  `Set up GitHub Pages`: Configures the GitHub Pages environment.
10. `Upload GitHub Pages artifact`: Uploads the built documentation.
11. `Deploy artifact to GitHub Pages`: Deploys the documentation.
12. `Invalidate CloudFront cache`: Triggers a CloudFront cache invalidation in a private repository to ensure fresh content.

### Environment Configuration

```yaml
environment:
  name: github-pages
permissions:
  contents: write
  pages: write
  id-token: write
  checks: read
```

The workflow requires `pages: write` and `id-token: write` permissions for GitHub Pages deployment.

Sources: [.github/workflows/manual_release_docs.yaml:1-104]()

## Scheduled E2E Testing (on_schedule_tests.yaml)

```mermaid
graph TD
    ScheduleTrigger["schedule: cron '0 1 * * 1-5'<br/>Weekdays at 01:00 UTC"]
    WorkflowDispatchTrigger["workflow_dispatch (manual)<br/>inputs: slack_test"]
    PullRequestTrigger["pull_request<br/>paths: src/crawlee/project_template/**, tests/e2e/**, .github/workflows/on_schedule_tests.yaml"]
    
    ScheduleTrigger --> EndToEndTests["end_to_end_tests"]
    WorkflowDispatchTrigger --> EndToEndTests
    PullRequestTrigger --> EndToEndTests
    
    EndToEndTests -- "strategy.matrix" --> MatrixCombinations["crawler-type: playwright_camoufox, ..., stagehand<br/>http-client: httpx, curl_impersonate, impit<br/>package-manager: pip, uv, poetry"]
    
    MatrixCombinations --> SetupSteps["1. Checkout repository<br/>2. Setup Node<br/>3. Install Apify CLI<br/>4. Set up Python<br/>5. Install poetry<br/>6. Set up uv<br/>7. Install Python dependencies<br/>8. Run templates end-to-end tests"]
    
    EndToEndTests --> NotifyOnFailure["notify_on_failure<br/>if: always() && ((github.event_name == 'schedule' && needs.end_to_end_tests.result == 'failure') || (github.event_name == 'workflow_dispatch' && inputs.slack_test))"]
    NotifyOnFailure --> SlackNotification["Send Slack notification"]
```

**Diagram: Scheduled E2E Test Matrix Execution**

The `on_schedule_tests.yaml` workflow runs comprehensive end-to-end tests of all project template combinations:

### Trigger Conditions

The workflow is triggered:
- On weekdays at 01:00 UTC via `schedule`.
- Manually via `workflow_dispatch`, with an option to skip tests and only send a Slack notification (`slack_test`).
- On `pull_request` events that modify template files, E2E tests, or the workflow itself.
Sources: [.github/workflows/on_schedule_tests.yaml:3-24]()

### Matrix Strategy

```yaml
strategy:
  fail-fast: false
  max-parallel: 12
  matrix:
    crawler-type: [playwright_camoufox, playwright_chrome, playwright_firefox, playwright_webkit, playwright, parsel, beautifulsoup, adaptive_beautifulsoup, adaptive_parsel, stagehand]
    http-client: [httpx, curl_impersonate, impit]
    package-manager: [pip, uv, poetry]
```

This creates a large number of test combinations (10 crawler types × 3 HTTP clients × 3 package managers = 90 combinations) that validate all supported template configurations. `max-parallel: 12` limits concurrent jobs, and `fail-fast: false` ensures all combinations are tested even if some fail.
Sources: [.github/workflows/on_schedule_tests.yaml:40-47]()

### Concurrency Control

```yaml
concurrency:
  group: scheduled-tests
  cancel-in-progress: false
```

Only one scheduled test run executes at a time, preventing resource conflicts.
Sources: [.github/workflows/on_schedule_tests.yaml:25-28]()

### Test Execution

Each matrix job:
1.  Checks out the repository.
2.  Sets up Node.js, Apify CLI, Python, poetry, and `uv`.
3.  Installs Python dependencies.
4.  Runs the generated project's E2E tests using `uv run poe e2e-templates-tests` with specific markers for the matrix combination.
Sources: [.github/workflows/on_schedule_tests.yaml:50-85]()

### Failure Notification

The `notify_on_failure` job sends a Slack notification if the scheduled E2E tests fail or if the `slack_test` input is true. This job is conditional to avoid spamming on PRs or ad-hoc triggers.
Sources: [.github/workflows/on_schedule_tests.yaml:90-193]()

## CODEOWNERS and Issue Automation

### CODEOWNERS

The `.github/CODEOWNERS` file assigns ownership of specific paths to GitHub users or teams. This ensures that pull requests affecting these paths require review from the designated owners.

```
/docs/*.md @TC-MO
/docs/*.mdx @TC-MO
/.github/workflows/factory_review.yaml @mtrunkat
```

Sources: [.github/CODEOWNERS:1-5]()

### Issue and PR Labeling (on_issue.yaml)

The `on_issue.yaml` workflow automatically adds labels to new issues and pull requests.

```yaml
on:
  issues:
    types:
      - opened
  pull_request_target:
    types:
      - opened

jobs:
  label_issues:
    steps:
      - uses: actions/github-script@v9.0.0
        with:
          script: |
            github.rest.issues.addLabels({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              labels: ["t-tooling"]
            })
```

This workflow is triggered when a new issue or pull request is opened. It uses `pull_request_target` for PRs from forks to ensure the token has write access, as no code is checked out. It adds the `t-tooling` label to all new issues and PRs.
Sources: [.github/workflows/on_issue.yaml:1-34]()

### AI Review and Auto-approval (factory_review.yaml)

The `factory_review.yaml` workflow integrates with `apify/ai-developer` for AI-powered code reviews and potential auto-approvals.

```yaml
on:
  pull_request_target:
    types:
      - review_requested
      - review_request_removed
      - converted_to_draft
      - ready_for_review
      - synchronize

jobs:
  factory-review:
    uses: apify/ai-developer/.github/workflows/_factory_review.yaml@main
    secrets: inherit
    with:
      policy: |
        {
          "denyGlobs": [
            ".rules.md",
            "src/crawlee/_utils/resources/public_suffix_list.dat",
            "website/versioned_docs/**/api-typedoc.json"
          ]
        }
```

This workflow is triggered on `pull_request_target` events related to review requests or PR state changes. It calls a reusable workflow from `apify/ai-developer` and specifies a `policy` to deny auto-approval for certain files (e.g., `.rules.md`, generated API documentation). This ensures that changes to critical or automatically generated files still require human review.
Sources: [.github/workflows/factory_review.yaml:1-34]()

## Workflow Interaction Patterns

### Job Dependencies with `needs`

Jobs use the `needs` keyword to create dependency graphs:

```yaml
release_prepare:
  needs: [wait_for_checks]

changelog_update:
  needs: [release_prepare]

pypi_publish:
  needs: [release_prepare, changelog_update]
```

This creates a directed acyclic graph (DAG) of job execution where dependent jobs wait for all specified jobs to complete successfully before starting.
Sources: [.github/workflows/manual_release_stable.yaml:32-72]()

### Conditional Execution with `if`

Jobs can conditionally execute based on commit messages or event types:

```yaml
doc_release:
  if: github.event_name == 'push' && startsWith(github.event.head_commit.message, 'docs')
```

This implements commit-type-based workflow routing, allowing different pipeline behaviors for different types of changes.
Sources: [.github/workflows/on_master.yaml:33-35]()

### Output/Input Chaining

Jobs pass data through outputs/inputs:

```yaml
# Producer job
release_prepare:
  outputs:
    version_number: ${{ steps.release_prepare.outputs.version_number }}
    tag_name: ${{ steps.release_prepare.outputs.tag_name }}
    release_notes: ${{ steps.release_prepare.outputs.release_notes }}
    changelog_artifact_name: ${{ steps.release_prepare.outputs.changelog_artifact_name }}

# Consumer job
changelog_update:
  uses: apify/workflows/.github/workflows/python_bump_and_update_changelog.yaml@main
  with:
    version_number: ${{ needs.release_prepare.outputs.version_number }}
    changelog_artifact_name: ${{ needs.release_prepare.outputs.changelog_artifact_name }}
```

This enables data flow between jobs in the workflow DAG.
Sources: [.github/workflows/manual_release_stable.yaml:48-72]()

### Environment Protection

Sensitive operations use GitHub environments for approval gates and secret management:

```yaml
pypi_publish:
  environment:
    name: pypi
    url: https://pypi.org/project/crawlee
  permissions:
    contents: write
    id-token: write # Required for OIDC authentication.
```

The `pypi` environment requires manual approval (if configured) and provides scoped access to deployment secrets.
Sources: [.github/workflows/manual_release_stable.yaml:98-101]()

## Summary

The Crawlee Python CI/CD system implements a modular workflow architecture with:

-   **Reusable workflows** (`_*.yaml`, `manual_*.yaml`) for core functionality.
-   **Orchestrator workflows** (`on_*.yaml`) for event-driven coordination.
-   **Parallel execution** for independent checks (code quality, tests, docs).
-   **Sequential dependencies** for release pipelines (prepare → update → publish → deploy).
-   **Conditional routing** based on commit message conventions.
-   **Concurrency control** to prevent simultaneous releases.
-   **Matrix testing** for comprehensive template validation.
-   **Automated issue/PR management** and **AI-powered code review**.

This architecture balances modularity, reusability, and safety while supporting both automated (push-triggered) and manual (workflow_dispatch) release processes.

---

# Page: Release Automation

# Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_checks.yaml](.github/workflows/_checks.yaml)
- [.github/workflows/manual_release_beta.yaml](.github/workflows/manual_release_beta.yaml)
- [.github/workflows/manual_release_docs.yaml](.github/workflows/manual_release_docs.yaml)
- [.github/workflows/manual_release_stable.yaml](.github/workflows/manual_release_stable.yaml)
- [.github/workflows/manual_version_docs.yaml](.github/workflows/manual_version_docs.yaml)
- [.github/workflows/on_issue.yaml](.github/workflows/on_issue.yaml)
- [.github/workflows/on_master.yaml](.github/workflows/on_master.yaml)
- [.github/workflows/on_pull_request.yaml](.github/workflows/on_pull_request.yaml)
- [.github/workflows/on_schedule_tests.yaml](.github/workflows/on_schedule_tests.yaml)
- [.github/workflows/update_playwright_version.yaml](.github/workflows/update_playwright_version.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [src/crawlee/__init__.py](src/crawlee/__init__.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [uv.lock](uv.lock)

</details>



This document describes the automated release pipeline for publishing Crawlee Python to PyPI and creating GitHub releases. It covers version determination using conventional commits, the beta release automation on master branch commits, the manual stable release workflow, PyPI publishing with OIDC authentication, and changelog generation.

For information about the broader CI/CD workflow architecture, see [Workflow Architecture](). For documentation publishing, see [Documentation System]().

## Overview

The release system operates in two modes:

1.  **Beta Releases**: Automatically triggered on every master branch commit that includes `feat`, `fix`, `perf`, `refactor`, or `style` commits. These publish prerelease versions to PyPI with a beta suffix.

2.  **Stable Releases**: Manually triggered via the GitHub Actions UI. These create full releases with changelog updates, GitHub releases, and PyPI publishing.

Both release types use conventional commits to determine version numbers and generate changelogs automatically.

Sources: [CHANGELOG.md:1-1081](), [.github/workflows/on_master.yaml:42-48](), [.github/workflows/manual_release_stable.yaml:1-108]()

## Release Pipeline Architecture

The following diagram shows how the two release pipelines differ in their triggers and execution paths:

```mermaid
graph TB
    subgraph "Beta Release Trigger"
        MasterPush["Push to master<br/>(feat/fix/perf/refactor/style)"]
        AutoTrigger["Automatic execution"]
    end
    
    subgraph "Stable Release Trigger"
        ManualTrigger["workflow_dispatch<br/>(GitHub UI)"]
        ReleaseInputs["Inputs:<br/>release_type<br/>custom_version"]
    end
    
    subgraph "Common Pipeline Steps"
        CodeChecks["Code Checks<br/>_checks.yaml"]
        ReleasePrepare["Release Prepare<br/>git-cliff-release"]
        ChangelogUpdate["Changelog Update<br/>python_bump_and_update_changelog"]
        PyPIPublish["PyPI Publish<br/>prepare-pypi-distribution<br/>gh-action-pypi-publish"]
    end
    
    subgraph "Stable Release Only"
        GitHubRelease["GitHub Release<br/>action-gh-release"]
    end
    
    subgraph "Post-Publish"
        VersionDocs["Version Docs<br/>manual_version_docs.yaml"]
        DocRelease["Documentation Release<br/>manual_release_docs.yaml"]
    end
    
    MasterPush --> AutoTrigger
    AutoTrigger --> CodeChecks
    CodeChecks --> ReleasePrepare
    
    ManualTrigger --> ReleaseInputs
    ReleaseInputs --> CodeChecks
    ReleasePrepare --> ChangelogUpdate
    
    ChangelogUpdate --> PyPIPublish
    ChangelogUpdate --> GitHubRelease
    
    PyPIPublish --> VersionDocs
    GitHubRelease --> VersionDocs
    VersionDocs --> DocRelease
    
    style ReleasePrepare fill:#f9f9f9
    style PyPIPublish fill:#f9f9f9
```

Sources: [.github/workflows/on_master.yaml:1-68](), [.github/workflows/manual_release_stable.yaml:1-108](), [.github/workflows/manual_release_beta.yaml:1-109]()

## Conventional Commits and Release Types

The release system uses [Conventional Commits](https://www.conventionalcommits.org/) to automatically determine version bumps. Only specific commit types trigger releases.

### Commit Types That Trigger Releases

| Commit Type | Version Impact | Beta Release | Stable Release |
|:------------|:---------------|:-------------|:---------------|
| `feat` | Minor bump | Yes | Yes |
| `fix` | Patch bump | Yes | Yes |
| `perf` | Patch bump | Yes | Yes |
| `refactor` | Patch bump | Yes | Yes |
| `style` | Patch bump | Yes | Yes |
| `docs` | None | No | No |
| `test` | None | No | No |
| `ci` | None | No | No |
| `chore` | None | No | No |

### Stable Release Type Options

For stable releases, the `release_type` input determines version calculation:

| Release Type | Description | Version Determination |
|:------------|:------------|:----------------------|
| `auto` | Automatic (default) | Based on conventional commits since last release |
| `custom` | Custom version | Uses `custom_version` input (e.g., "0.5.0") |
| `patch` | Patch bump | Increments patch version (x.y.Z) |
| `minor` | Minor bump | Increments minor version (x.Y.0) |
| `major` | Major bump | Increments major version (X.0.0) |

Sources: [CHANGELOG.md:1-1081](), [.github/workflows/manual_release_stable.yaml:6-22](), [.github/workflows/on_master.yaml:42-48]()

## Version Determination with git-cliff

The `apify/actions/git-cliff-release@v1.6.2` action determines the next version number by analyzing conventional commits and the current version state.

```mermaid
graph LR
    subgraph "Inputs"
        CurrentVersion["Current Version<br/>(from pyproject.toml)"]
        CommitHistory["Commit History<br/>(conventional commits)"]
        ReleaseType["Release Type<br/>(prerelease/auto/custom)"]
        CustomVersion["Custom Version<br/>(optional)"]
    end
    
    subgraph "git-cliff-release Action"
        ParseCommits["Parse Commits<br/>(feat/fix/breaking)"]
        DetermineVersion["Determine Version<br/>(major/minor/patch)"]
        GenerateChangelog["Generate Changelog<br/>(from commit messages)"]
    end
    
    subgraph "Outputs"
        VersionNumber["version_number"]
        TagName["tag_name"]
        Changelog["changelog"]
        ReleaseNotes["release_notes"]
    end
    
    CurrentVersion --> DetermineVersion
    CommitHistory --> ParseCommits
    ReleaseType --> DetermineVersion
    CustomVersion --> DetermineVersion
    ParseCommits --> DetermineVersion
    
    ParseCommits --> GenerateChangelog
    DetermineVersion --> VersionNumber
    DetermineVersion --> TagName
    GenerateChangelog --> Changelog
    GenerateChangelog --> ReleaseNotes
```

### Beta Version Calculation

For beta releases, the version suffix is incremented from the last beta release on PyPI:

1.  Query PyPI for the latest beta version (e.g., `0.4.7-beta.3`)
2.  Increment the beta number (e.g., `0.4.7-beta.4`)
3.  If no beta exists for the current version, start at `.beta.1`

### Output Structure

The `release_prepare` job outputs:

```yaml
outputs:
  version_number: "0.4.7-beta.4"  # Full version string
  tag_name: "v0.4.7-beta.4"        # Git tag name
  changelog: "## [0.4.7-beta.4]..."  # Full changelog
  release_notes: "### Features..."   # Release-specific notes
```

Sources: [.github/workflows/manual_release_beta.yaml:37-45](), [.github/workflows/manual_release_stable.yaml:49-54]()

## Beta Release Pipeline

The beta release pipeline runs automatically on every master commit that includes release-triggering commit types.

### Workflow Execution Flow

```mermaid
graph TB
    subgraph "Trigger Conditions"
        MasterCommit["Push to master"]
        CommitCheck{"Commit message<br/>starts with:<br/>feat/fix/perf/refactor/style?"}
        TagsIgnored["tags-ignore: **<br/>(Avoid duplicate runs)"]
    end
    
    subgraph "Pre-Release Jobs"
        CodeChecks["checks<br/>_checks.yaml"]
    end
    
    subgraph "Release Preparation"
        ReleasePrepare["release_prepare<br/>git-cliff-release@v1.6.2"]
        PrepareParams["release_type: prerelease<br/>existing_changelog_path: CHANGELOG.md"]
        PrepareOutputs["Outputs:<br/>version_number<br/>changelog_artifact_name"]
    end
    
    subgraph "Version Bump"
        ChangelogUpdate["changelog_update<br/>python_bump_and_update_changelog.yaml"]
        BumpActions["1. Update pyproject.toml version<br/>2. Update CHANGELOG.md<br/>3. Commit changes<br/>4. Push to master"]
        BumpOutput["Output:<br/>changelog_commitish"]
    end
    
    subgraph "PyPI Publishing"
        PrepareDistribution["Prepare distribution<br/>prepare-pypi-distribution@v1.6.2"]
        DistActions["1. Checkout at commitish<br/>2. Build package (uv run poe build)<br/>3. Create dist/ artifacts"]
        PyPIPublish["Publish package to PyPI<br/>gh-action-pypi-publish@release/v1"]
        PublishAuth["OIDC authentication<br/>id-token: write"]
    end
    
    subgraph "Post-Release"
        DocRelease["doc_release_post_publish<br/>manual_release_docs.yaml"]
    end
    
    MasterCommit --> CommitCheck
    CommitCheck -->|Yes| CodeChecks
    CommitCheck -->|No| TagsIgnored
    CodeChecks --> ReleasePrepare
    ReleasePrepare --> PrepareParams
    PrepareParams --> PrepareOutputs
    PrepareOutputs --> ChangelogUpdate
    ChangelogUpdate --> BumpActions
    BumpActions --> BumpOutput
    BumpOutput --> PrepareDistribution
    PrepareDistribution --> DistActions
    DistActions --> PyPIPublish
    PyPIPublish --> PublishAuth
    PublishAuth --> DocRelease
```

### Key Configuration

The beta release uses specific parameters:

-   **Release Type**: `prerelease` [.github/workflows/manual_release_beta.yaml:43]()
-   **Prerelease Flag**: `is_prerelease: "yes"` [.github/workflows/manual_release_beta.yaml:73]()
-   **Concurrency Group**: `release` with `cancel-in-progress: false` [.github/workflows/manual_release_beta.yaml:11-13]()

This ensures only one release can run at a time, preventing race conditions when multiple commits are pushed rapidly.

Sources: [.github/workflows/on_master.yaml:1-68](), [.github/workflows/manual_release_beta.yaml:1-109]()

## Stable Release Pipeline

Stable releases are triggered manually through the GitHub Actions UI and include GitHub release creation.

### Workflow Input Parameters

```yaml
inputs:
  release_type:
    description: Release type
    required: true
    type: choice
    default: auto
    options:
      - auto      # Determine from conventional commits
      - custom    # Use custom_version input
      - patch     # Force patch bump
      - minor     # Force minor bump
      - major     # Force major bump
  
  custom_version:
    description: The custom version to bump to (only for "custom" type)
    required: false
    type: string
    default: ""
```

Sources: [.github/workflows/manual_release_stable.yaml:6-22]()

### Execution Sequence

```mermaid
graph TB
    subgraph "Manual Trigger"
        UI["GitHub Actions UI"]
        Inputs["Select release_type<br/>Enter custom_version (optional)"]
    end
    
    subgraph "Validation"
        WaitForChecks["wait_for_checks"]
        CodeChecks["checks<br/>_checks.yaml"]
    end
    
    subgraph "Version Determination"
        ReleasePrepare["release_prepare"]
        GitCliff["git-cliff-release@v1.6.2"]
        GCInputs["release_type: user input<br/>custom_version: user input"]
        GCOutputs["version_number<br/>tag_name<br/>changelog<br/>release_notes"]
    end
    
    subgraph "Update Repository"
        ChangelogUpdate["changelog_update"]
        BumpVersion["python_bump_and_update_changelog.yaml"]
        UpdateActions["1. pyproject.toml version<br/>2. CHANGELOG.md prepend<br/>3. Commit and push"]
    end
    
    subgraph "Release Creation"
        GitHubRelease["github_release"]
        GHReleaseAction["action-gh-release@v3.0.3"]
        ReleaseParams["tag_name: from prepare<br/>name: version_number<br/>target_commitish: from update<br/>body: release_notes"]
    end
    
    subgraph "Package Publishing"
        PyPIPublish["pypi_publish"]
        PrepDist["prepare-pypi-distribution@v1.6.2"]
        DistParams["package_name: crawlee<br/>is_prerelease: empty<br/>version_number: from prepare<br/>ref: changelog_commitish"]
        Publish["gh-action-pypi-publish@release/v1"]
        OIDC["OIDC authentication<br/>environment: pypi"]
    end
    
    subgraph "Documentation"
        VersionDocs["version_docs<br/>manual_version_docs.yaml"]
        DocRelease["doc_release<br/>manual_release_docs.yaml"]
    end
    
    UI --> Inputs
    Inputs --> WaitForChecks
    WaitForChecks --> ReleasePrepare
    ReleasePrepare --> GitCliff
    GitCliff --> GCInputs
    GCInputs --> GCOutputs
    GCOutputs --> ChangelogUpdate
    ChangelogUpdate --> BumpVersion
    BumpVersion --> UpdateActions
    UpdateActions --> GitHubRelease
    UpdateActions --> PyPIPublish
    GitHubRelease --> GHReleaseAction
    GHReleaseAction --> ReleaseParams
    PyPIPublish --> PrepDist
    PrepDist --> DistParams
    DistParams --> Publish
    Publish --> OIDC
    OIDC --> VersionDocs
    VersionDocs --> DocRelease
```

### Key Differences from Beta Releases

| Aspect | Beta Release | Stable Release |
|:-------|:-------------|:---------------|
| Trigger | Automatic (git push) | Manual (workflow_dispatch) |
| Version | `x.y.z-beta.N` | `x.y.z` |
| GitHub Release | No | Yes |
| Changelog | Updated with beta entries | Updated with stable entries |
| Release Notes | Not published | Published to GitHub Releases |
| `is_prerelease` flag | `"yes"` | `""` (empty) |
| Docs Versioning | No | Yes |

Sources: [.github/workflows/manual_release_stable.yaml:1-108]()

## PyPI Publishing with OIDC

Both release types use PyPI's Trusted Publishing feature (OIDC) for secure, token-free authentication.

### OIDC Configuration

The workflows use specific permissions and environment settings:

```yaml
permissions:
  contents: write        # For git operations
  id-token: write       # Required for OIDC authentication

environment:
  name: pypi
  url: https://pypi.org/project/crawlee
```

Sources: [.github/workflows/manual_release_beta.yaml:63-67](), [.github/workflows/manual_release_stable.yaml:95-99]()

### Publishing Steps

```mermaid
graph LR
    subgraph "Preparation"
        Checkout["Checkout repository<br/>at changelog_commitish"]
        SetupUV["Setup uv package manager"]
        Build["Run: uv run poe build"]
        DistDir["Creates dist/<br/>crawlee-x.y.z.tar.gz<br/>crawlee-x.y.z-py3-none-any.whl"]
    end
    
    subgraph "OIDC Authentication"
        GHToken["GitHub generates<br/>OIDC token"]
        PyPIVerify["PyPI verifies:<br/>Repository: apify/crawlee-python<br/>Environment: pypi<br/>Workflow: manual_release_stable.yaml"]
    end
    
    subgraph "Publishing"
        Upload["gh-action-pypi-publish@release/v1"]
        PyPIIndex["Published to PyPI"]
    end
    
    Checkout --> SetupUV
    SetupUV --> Build
    Build --> DistDir
    DistDir --> GHToken
    GHToken --> PyPIVerify
    PyPIVerify --> Upload
    Upload --> PyPIIndex
```

Sources: [.github/workflows/manual_release_beta.yaml:68-98](), [.github/workflows/manual_release_stable.yaml:101-132]()

### Prepare Distribution Action

The `apify/actions/prepare-pypi-distribution@v1.6.2` action handles package building:

**Inputs:**
-   `package_name`: `"crawlee"`
-   `is_prerelease`: `"yes"` (beta) or `""` (stable)
-   `version_number`: From `release_prepare` output
-   `ref`: The `changelog_commitish` to ensure version-bumped code is used

**Process:**
1.  Checkout repository at specified ref
2.  Set up Python and uv
3.  Run `uv run poe build` to create distribution files
4.  Upload artifacts for the publish step

Sources: [.github/workflows/manual_release_beta.yaml:70-76](), [.github/workflows/manual_release_stable.yaml:103-109]()

## Changelog Management

The changelog is automatically maintained through the `python_bump_and_update_changelog` workflow.

### Changelog Update Process

```mermaid
graph TB
    subgraph "Input"
        VersionNumber["version_number<br/>(e.g., 0.4.7-beta.4)"]
        ChangelogArtifact["changelog_artifact_name<br/>(artifact ID)"]
    end
    
    subgraph "python_bump_and_update_changelog.yaml"
        CheckoutMaster["Checkout master branch"]
        DownloadArtifact["Download changelog artifact"]
        UpdateVersion["Update pyproject.toml<br/>[project]<br/>version = 'x.y.z'"]
        PrependChangelog["Prepend to CHANGELOG.md<br/>New content at top"]
        Commit["Git commit:<br/>'Release vx.y.z'"]
        Push["Git push to master"]
        OutputCommitish["Output changelog_commitish<br/>(new commit SHA)"]
    end
    
    subgraph "Usage"
        PyPIBuild["PyPI build uses commitish<br/>to get correct version"]
        GitHubRelease["GitHub release targets commitish<br/>for tag creation"]
        DocsBuild["Docs build includes<br/>updated changelog"]
    end
    
    VersionNumber --> UpdateVersion
    ChangelogArtifact --> PrependChangelog
    CheckoutMaster --> UpdateVersion
    UpdateVersion --> PrependChangelog
    PrependChangelog --> Commit
    Commit --> Push
    Push --> OutputCommitish
    
    OutputCommitish --> PyPIBuild
    OutputCommitish --> GitHubRelease
    OutputCommitish --> DocsBuild
```

Sources: [.github/workflows/manual_release_beta.yaml:48-56](), [.github/workflows/manual_release_stable.yaml:60-68]()

### Changelog Format

The generated changelog follows this structure:

```markdown
## [1.11.0](https://github.com/apify/crawlee-python/releases/tag/v1.11.0) (2026-10-15)

### 🚀 Features

- **storages:** Add direct async iteration on Dataset and KeyValueStore ([#2267](https://github.com/apify/crawlee-python/pull/2267)) ([e02e71d](https://github.com/apify/crawlee-python/commit/e02e71dc549abb0038ce884038304716e260d24b)) by [@Pijukatel](https://github.com/Pijukatel), closes [#1745](https://github.com/apify/crawlee-python/issues/1745)
- **crawlers:** Add `extract_form_requests` helper for HTTP crawlers with HTML parsers ([#2257](https://github.com/apify/crawlee-python/pull/2257)) ([62386fd](https://github.com/apify/crawlee-python/commit/62386fddde42f98cdc2df7aca961ef0e9c1c77ab)) by [@Mantisus](https://github.com/Mantisus)
- Add support for Python 3.15 ([#2294](https://github.com/apify/crawlee-python/pull/2294)) ([680c7ef](https://github.com/apify/crawlee-python/commit/680c7ef14cfea5511a6fae78c6617c79373605fd)) by [@vdusek](https://github.com/vdusek)

### 🐛 Bug Fixes

- **deps:** Replace `jaro-winkler` with `RapidFuzz` in the `adaptive-crawler` extra ([#2282](https://github.com/apify/crawlee-python/pull/2282)) ([81ab674](https://github.com/apify/crawlee-python/commit/81ab67496424e4ac10060e4dacba9d91cb10787e)) by [@Mantisus](https://github.com/Mantisus)

### ⚡ Performance

- Replace `tldextract` with a built-in Public Suffix List lookup ([#2283](https://github.com/apify/crawlee-python/pull/2283)) ([a14f745](https://github.com/apify/crawlee-python/commit/a14f745880205f654bf4c30ad999173a07b830ea)) by [@Mantisus](https://github.com/Mantisus), closes [#2056](https://github.com/apify/crawlee-python/issues/2056)
```

The changelog is stored at [CHANGELOG.md]() and is kept in sync with each release.

Sources: [CHANGELOG.md:1-21]()

## GitHub Release Creation

Stable releases create GitHub releases with release notes and tags.

### Release Creation Configuration

The `softprops/action-gh-release@v3.0.3` action is configured with outputs from previous jobs:

```yaml
- name: GitHub release
  uses: softprops/action-gh-release@efb35369e0ad2afab669f228072c1b0d510eae64 # v3.0.3
  with:
    tag_name: ${{ needs.release_prepare.outputs.tag_name }}
    name: ${{ needs.release_prepare.outputs.version_number }}
    target_commitish: ${{ needs.changelog_update.outputs.changelog_commitish }}
    body: ${{ needs.release_prepare.outputs.release_notes }}
```

**Parameters:**
-   `tag_name`: Git tag (e.g., `v0.4.7`)
-   `name`: Release title (e.g., `0.4.7`)
-   `target_commitish`: The commit SHA from changelog update (ensures tag points to version-bumped commit)
-   `body`: Release notes extracted from changelog

### Release Notes vs Changelog

The `git-cliff-release` action generates two related outputs:

1.  **`changelog`**: Complete changelog content for all changes, used to update `CHANGELOG.md`
2.  **`release_notes`**: Filtered content for just this release, used for GitHub release body

Sources: [.github/workflows/manual_release_stable.yaml:75-89]()

## Concurrency and Race Condition Prevention

Both workflows use the same concurrency group to prevent conflicts:

```yaml
concurrency:
  group: release
  cancel-in-progress: false
```

This ensures:
-   Only one release can run at a time
-   If a stable release is triggered while a beta release is running (or vice versa), the new workflow waits
-   No race conditions when updating `pyproject.toml` and `CHANGELOG.md`
-   No duplicate PyPI publishes

Sources: [.github/workflows/manual_release_beta.yaml:11-13](), [.github/workflows/manual_release_stable.yaml:24-26]()

## Manual Publishing to PyPI

For emergency situations, manual publishing is possible but strongly discouraged. The process is documented in [CONTRIBUTING.md:145-158]():

1.  **Update version** in `pyproject.toml` [pyproject.toml:7]()
2.  **Build package**: `uv run poe build`
3.  **Upload to PyPI**: `uv publish --token YOUR_API_TOKEN`

**Warning:** Manual publishing bypasses:
-   Version determination from conventional commits
-   Changelog generation
-   GitHub release creation
-   Documentation updates
-   CI validation checks

The automated workflows should be used except in exceptional circumstances.

Sources: [pyproject.toml:7]()

## Post-Release Documentation Updates

After PyPI publishing completes, documentation is automatically updated via the `manual_version_docs.yaml` and `manual_release_docs.yaml` workflows.

### Documentation Release Workflow

```mermaid
graph LR
    subgraph "Trigger"
        PyPIComplete["PyPI publish completes"]
        ChangelogCommit["Uses changelog_commitish<br/>(includes updated CHANGELOG.md)"]
    end
    
    subgraph "Version Docs (manual_version_docs.yaml)"
        CheckoutRepo["Checkout repository"]
        SetupEnv["Setup Node, Python, uv"]
        InstallDeps["Install Python and pnpm dependencies"]
        SnapshotVersion["Snapshot the current version<br/>(docusaurus docs:version, api:version)"]
        CommitDocs["Commit and push versioned docs"]
    end
    
    subgraph "Release Docs (manual_release_docs.yaml)"
        BuildDocs["uv run poe build-docs<br/>(Docusaurus + pydoc-markdown)"]
        Artifacts["website/build/ directory"]
        GitHubPages["Upload to GitHub Pages"]
        Deploy["Deploy to crawlee.dev"]
        CloudFront["Invalidate CloudFront cache"]
    end
    
    PyPIComplete --> ChangelogCommit
    ChangelogCommit --> SnapshotVersion
    SnapshotVersion --> CommitDocs
    CommitDocs --> BuildDocs
    BuildDocs --> Artifacts
    Artifacts --> GitHubPages
    GitHubPages --> Deploy
    Deploy --> CloudFront
```

This ensures the documentation site always reflects the latest release, including the updated changelog and versioned documentation.

Sources: [.github/workflows/manual_release_beta.yaml:100-109](), [.github/workflows/manual_release_stable.yaml:136-164](), [.github/workflows/manual_version_docs.yaml:1-131](), [.github/workflows/manual_release_docs.yaml:1-104]()

## Release Workflow Dependencies

The following table shows the dependency chain between reusable workflows:

| Workflow | Called By | Purpose | Key Actions |
|:---------|:----------|:--------|:------------|
| `_checks.yaml` | `on_master.yaml`, `manual_release_stable.yaml` | Code validation | actionlint, typos, lint, type check |
| `git-cliff-release` | Both release workflows | Version determination | Analyze commits, generate changelog |
| `python_bump_and_update_changelog` | Both release workflows | Version bump | Update pyproject.toml, CHANGELOG.md |
| `prepare-pypi-distribution` | Both release workflows | Package building | Build dist artifacts |
| `gh-action-pypi-publish` | Both release workflows | PyPI upload | OIDC-authenticated publish |
| `manual_version_docs.yaml` | `manual_release_stable.yaml` | Version documentation | Snapshot docs for new version |
| `manual_release_docs.yaml` | Both release workflows | Documentation deployment | Deploy to GitHub Pages |

All reusable workflows are from either the local repository (`./.github/workflows/`) or the shared `apify/actions` repository.

Sources: [.github/workflows/on_master.yaml:1-68](), [.github/workflows/manual_release_stable.yaml:1-108](), [.github/workflows/_checks.yaml:1-188]()

---

# Page: Code Quality Checks

# Code Quality Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_checks.yaml](.github/workflows/_checks.yaml)
- [.github/workflows/manual_release_beta.yaml](.github/workflows/manual_release_beta.yaml)
- [.github/workflows/manual_release_docs.yaml](.github/workflows/manual_release_docs.yaml)
- [.github/workflows/manual_release_stable.yaml](.github/workflows/manual_release_stable.yaml)
- [.github/workflows/manual_version_docs.yaml](.github/workflows/manual_version_docs.yaml)
- [.github/workflows/on_issue.yaml](.github/workflows/on_issue.yaml)
- [.github/workflows/on_master.yaml](.github/workflows/on_master.yaml)
- [.github/workflows/on_pull_request.yaml](.github/workflows/on_pull_request.yaml)
- [.github/workflows/on_schedule_tests.yaml](.github/workflows/on_schedule_tests.yaml)
- [.github/workflows/update_playwright_version.yaml](.github/workflows/update_playwright_version.yaml)
- [.github/workflows/update_public_suffix_list.yaml](.github/workflows/update_public_suffix_list.yaml)
- [scripts/update_public_suffix_list.py](scripts/update_public_suffix_list.py)
- [src/crawlee/_utils/public_suffix.py](src/crawlee/_utils/public_suffix.py)
- [src/crawlee/_utils/resources/public_suffix_list.dat](src/crawlee/_utils/resources/public_suffix_list.dat)
- [src/crawlee/_utils/urls.py](src/crawlee/_utils/urls.py)
- [tests/unit/_utils/test_public_suffix.py](tests/unit/_utils/test_public_suffix.py)
- [tests/unit/_utils/test_urls.py](tests/unit/_utils/test_urls.py)
- [typos.toml](typos.toml)

</details>



This document describes the automated code quality checks performed in the CI/CD pipeline to ensure code consistency, correctness, and maintainability. These checks run on every pull request and master branch push, enforcing standards before code is merged.

For information about the unit and integration tests that validate functionality, see [Testing Infrastructure](). For the release automation pipeline, see [Release Automation]().

## Workflow Architecture

The code quality checks are implemented in the `_checks.yaml` reusable workflow, which can be triggered manually via `workflow_dispatch` or called by other workflows via `workflow_call` [.github/workflows/_checks.yaml:3-13]().

```mermaid
graph TB
    subgraph "Workflow Triggers"
        WD["workflow_dispatch<br/>(Manual)"]
        WC["workflow_call<br/>(From other workflows)"]
    end
    
    subgraph "_checks.yaml"
        AL["actions_lint_check<br/>Job"]
        SC["spell_check<br/>Job"]
        LC["lint_check<br/>Job"]
        TC["type_check<br/>Job"]
        MLC["markdown_lint_check<br/>Job"]
        WLC["website_lint_check<br/>Job"]
        ILC["image_lint_check<br/>Job"]
        UT["unit_tests<br/>Job"]
        PC["package_check<br/>Job"]
        DC["doc_check<br/>Job"]
    end
    
    subgraph "Calling Workflows"
        PR["on_pull_request.yaml"]
        Master["on_master.yaml"]
        ScheduledTests["on_schedule_tests.yaml"]
        ManualReleaseStable["manual_release_stable.yaml"]
        ManualReleaseBeta["manual_release_beta.yaml"]
        ManualReleaseDocs["manual_release_docs.yaml"]
        ManualVersionDocs["manual_version_docs.yaml"]
        UpdatePlaywright["update_playwright_version.yaml"]
    end
    
    WD --> AL
    WD --> SC
    WD --> LC
    WD --> TC
    WD --> MLC
    WD --> WLC
    WD --> ILC
    WD --> UT
    WD --> PC
    WD --> DC
    
    WC --> AL
    WC --> SC
    WC --> LC
    WC --> TC
    WC --> MLC
    WC --> WLC
    WC --> ILC
    WC --> UT
    WC --> PC
    WC --> DC
    
    PR -->|calls| WC
    Master -->|calls| WC
    ScheduledTests -->|calls| WC
    ManualReleaseStable -->|calls| WC
    ManualReleaseBeta -->|calls| WC
    ManualReleaseDocs -->|calls| WC
    ManualVersionDocs -->|calls| WC
    UpdatePlaywright -->|calls| WC
```

**Diagram: Code Quality Check Workflow Structure**

The `_checks.yaml` workflow defines multiple independent jobs that run in parallel, each focusing on a specific aspect of code quality. This parallelization minimizes CI execution time.

Sources: [.github/workflows/_checks.yaml:1-188](), [.github/workflows/on_pull_request.yaml:20-21](), [.github/workflows/on_master.yaml:24-31]()

## Check Jobs

### Actions Lint Check

The `actions_lint_check` job validates GitHub Actions workflow files for syntax errors, deprecated features, and best practices using the `actionlint` tool [.github/workflows/_checks.yaml:22-30]().

```mermaid
graph LR
    Checkout["actions/checkout@v7.0.1"] --> Actionlint["rhysd/actionlint@v1.7.12"]
    
    subgraph "Validates"
        WorkflowFiles[".github/workflows/*.yaml"]
    end
    
    Actionlint -->|checks| WorkflowFiles
```

**Diagram: Actions Lint Check Job Pipeline**

This job uses `actionlint` version 1.7.12 and runs on `ubuntu-latest`. It validates all workflow YAML files in the `.github/workflows` directory, ensuring proper syntax, valid action references, and correct workflow structure.

Sources: [.github/workflows/_checks.yaml:22-30]()

### Spell Check

The `spell_check` job identifies spelling errors and typos across the codebase using the `typos` tool [.github/workflows/_checks.yaml:32-39]().

| Step | Action | Purpose |
|------|--------|---------|
| Checkout | `actions/checkout@v7.0.1` | Clone repository |
| Check spelling | `crate-ci/typos@v1.51.1` | Check spelling across all files |

The `typos` tool checks code comments, documentation, string literals, and configuration files. It uses a built-in dictionary and is configured via `typos.toml`.

Sources: [.github/workflows/_checks.yaml:32-39]()

### Lint Check

The `lint_check` job enforces code style and identifies potential issues using `ruff`, a fast Python linter [.github/workflows/_checks.yaml:41-45]().

```mermaid
graph TB
    LintJob["lint_check"]
    
    subgraph "Delegates to Reusable Workflow"
        ReusableWF["apify/workflows/.github/workflows/<br/>python_lint_check.yaml@main"]
    end
    
    subgraph "Configuration"
        Versions["Python versions:<br/>3.10, 3.11, 3.12,<br/>3.13, 3.14, 3.15"]
    end
    
    LintJob -->|uses| ReusableWF
    Versions -->|passed to| ReusableWF
```

**Diagram: Lint Check Job**

The job delegates to a reusable workflow from the `apify/workflows` repository and tests against all supported Python versions in the matrix [.github/workflows/_checks.yaml:44-45]().

Sources: [.github/workflows/_checks.yaml:41-45]()

### Type Check

The `type_check` job validates type annotations and detects type-related errors using `ty`, a type checker built on the Mypy type checker [.github/workflows/_checks.yaml:47-51]().

```mermaid
graph TB
    TypeJob["type_check"]
    
    subgraph "Delegates to Reusable Workflow"
        ReusableWF["apify/workflows/.github/workflows/<br/>python_type_check.yaml@main"]
    end
    
    subgraph "Configuration"
        Versions["Python versions:<br/>3.10, 3.11, 3.12,<br/>3.13, 3.14, 3.15"]
    end
    
    TypeJob -->|uses| ReusableWF
    Versions -->|passed to| ReusableWF
```

**Diagram: Type Check Job**

The job tests against all supported Python versions [.github/workflows/_checks.yaml:50-51]().

Sources: [.github/workflows/_checks.yaml:47-51]()

### Markdown Lint Check

The `markdown_lint_check` job ensures consistency and correctness of Markdown files, particularly for documentation [.github/workflows/_checks.yaml:53-72]().

| Step | Action | Purpose |
|------|--------|---------|
| Checkout | `actions/checkout@v7.0.1` | Clone repository |
| Set up Node | `actions/setup-node@v7.1.0` | Install Node.js for pnpm |
| Install pnpm and website dependencies | `apify/actions/pnpm-install@v1.6.2` | Install dependencies for the `website` directory |
| Lint Markdown | `pnpm lint:md` | Run Markdown linting |

This job runs `pnpm lint:md` within the `website` directory, which likely uses a Markdown linter configured for the project's documentation standards.

Sources: [.github/workflows/_checks.yaml:53-72]()

### Website Lint Check

The `website_lint_check` job performs linting and formatting checks specifically for the website's code [.github/workflows/_checks.yaml:74-97]().

| Step | Action | Purpose |
|------|--------|---------|
| Checkout | `actions/checkout@v7.0.1` | Clone repository |
| Set up Node | `actions/setup-node@v7.1.0` | Install Node.js for pnpm |
| Install pnpm and website dependencies | `apify/actions/pnpm-install@v1.6.2` | Install dependencies for the `website` directory |
| Lint website code | `pnpm lint:code` | Run code linting for the website |
| Check website formatting | `pnpm format:check` | Verify website code formatting |

This job ensures that the Docusaurus website code adheres to defined coding standards and formatting rules.

Sources: [.github/workflows/_checks.yaml:74-97]()

### Image Lint Check

The `image_lint_check` job verifies that documentation images are optimized and in the correct `.webp` format [.github/workflows/_checks.yaml:99-131]().

| Step | Action | Purpose |
|------|--------|---------|
| Checkout | `actions/checkout@v7.0.1` | Clone repository with `fetch-depth: 0` |
| Get changed unoptimized images | `tj-actions/changed-files@v47.0.6` | Identify newly added or modified raster images |
| Fail on unoptimized images | Script | Fail the job and provide instructions to convert images to WebP |

This check prevents unoptimized or incorrectly formatted images from being committed to the repository, improving website performance. It specifically looks for `.{png,jpg,jpeg,gif,bmp,tif,tiff,avif}` files in `docs/` and `website/static/` directories [.github/workflows/_checks.yaml:113-115]().

Sources: [.github/workflows/_checks.yaml:99-131]()

### Unit Tests

The `unit_tests` job runs the comprehensive unit test suite across a matrix of Python versions and operating systems [.github/workflows/_checks.yaml:133-143]().

```mermaid
graph TD
    UnitTestsJob["unit_tests"]
    
    subgraph "Delegates to Reusable Workflow"
        ReusableWF["apify/workflows/.github/workflows/<br/>python_unit_tests.yaml@main"]
    end
    
    subgraph "Configuration Matrix"
        PythonVersions["Python versions:<br/>3.10, 3.11, 3.12,<br/>3.13, 3.14, 3.15"]
        OperatingSystems["Operating systems:<br/>ubuntu-latest, windows-latest, macos-latest"]
    end
    
    UnitTestsJob -->|uses| ReusableWF
    PythonVersions -->|passed to| ReusableWF
    OperatingSystems -->|passed to| ReusableWF
```

**Diagram: Unit Tests Job**

This job is conditional on the `run_tests` input [.github/workflows/_checks.yaml:134](). It uses a reusable workflow and specifies a matrix of Python versions (3.10-3.15) and operating systems (`ubuntu-latest`, `windows-latest`, `macos-latest`) to ensure broad compatibility [.github/workflows/_checks.yaml:138-139](). It also configures Codecov reporting for a specific Python version and OS [.github/workflows/_checks.yaml:140-141]().

Sources: [.github/workflows/_checks.yaml:133-143]()

### Package Check

The `package_check` job verifies that the Python package can be built and installed correctly, and that its core components are importable [.github/workflows/_checks.yaml:145-185]().

| Step | Action | Purpose |
|------|--------|---------|
| Checkout | `actions/checkout@v7.0.1` | Clone repository |
| Set up uv | `astral-sh/setup-uv@v10.3.0` | Install `uv` package manager |
| Build sdist and wheel | `uv run poe build` | Build source distribution and wheel files |
| Verify built package | `apify/actions/python-package-check@v1.6.2` | Install the built package with `all` extras and run smoke tests |
| Resolve `all` extra with pip < 26 | Script | Ensure `all` extra resolves correctly with older `pip` versions |

The `Verify built package` step installs the `crawlee` package with all its optional dependencies (`extras: all`) and runs a smoke test to import key modules and instantiate basic crawlers and storage clients [.github/workflows/_checks.yaml:162-177](). This ensures that the package structure and dependencies are correctly configured. The final step addresses compatibility with older `pip` versions regarding pre-release package resolution [.github/workflows/_checks.yaml:179-185]().

Sources: [.github/workflows/_checks.yaml:145-185]()

### Doc Check

The `doc_check` job validates the documentation [.github/workflows/_checks.yaml:187-188]().

```mermaid
graph TD
    DocCheckJob["doc_check"]
    
    subgraph "Delegates to Reusable Workflow"
        ReusableWF["apify/workflows/.github/workflows/<br/>python_docs_check.yaml@main"]
    end
    
    DocCheckJob -->|uses| ReusableWF
```

**Diagram: Doc Check Job**

This job delegates to a reusable workflow `python_docs_check.yaml` from the `apify/workflows` repository.

Sources: [.github/workflows/_checks.yaml:187-188]()

## Scheduled End-to-End Tests

The `on_schedule_tests.yaml` workflow runs end-to-end tests on a schedule (weekdays at 01:00 UTC) and on pull requests affecting template files or the E2E tests themselves [.github/workflows/on_schedule_tests.yaml:1-24](). These tests ensure that generated project templates work correctly with various configurations.

```mermaid
graph TD
    ScheduledTestsWF["on_schedule_tests.yaml"]
    
    subgraph "Triggers"
        Schedule["cron: 0 1 * * 1-5<br/>(Weekdays 01:00 UTC)"]
        WorkflowDispatch["workflow_dispatch<br/>(Manual)"]
        PullRequest["pull_request<br/>(on template/e2e changes)"]
    end
    
    subgraph "Jobs"
        E2ETests["end_to_end_tests"]
        NotifyOnFailure["notify_on_failure"]
    end
    
    Schedule --> ScheduledTestsWF
    WorkflowDispatch --> ScheduledTestsWF
    PullRequest --> ScheduledTestsWF
    
    ScheduledTestsWF --> E2ETests
    E2ETests --> NotifyOnFailure
```

**Diagram: Scheduled End-to-End Tests Workflow**

### End-to-End Tests Job

The `end_to_end_tests` job runs a matrix of tests for different crawler types, HTTP clients, and package managers [.github/workflows/on_schedule_tests.yaml:38-48]().

| Parameter | Values |
|-----------|--------|
| `crawler-type` | `playwright_camoufox`, `playwright_chrome`, `playwright_firefox`, `playwright_webkit`, `playwright`, `parsel`, `beautifulsoup`, `adaptive_beautifulsoup`, `adaptive_parsel`, `stagehand` |
| `http-client` | `httpx`, `curl_impersonate`, `impit` |
| `package-manager` | `pip`, `uv`, `poetry` |

This extensive matrix ensures that the project templates are robust across a wide range of configurations. The job checks out the repository, sets up Node.js and Apify CLI, installs Python dependencies using `uv run poe install-sync`, and then executes the E2E tests using `uv run poe e2e-templates-tests` [.github/workflows/on_schedule_tests.yaml:51-85]().

Sources: [.github/workflows/on_schedule_tests.yaml:38-88]()

### Notify Slack on Failure

The `notify_on_failure` job sends a Slack notification if the scheduled E2E tests fail [.github/workflows/on_schedule_tests.yaml:90-96](). This job is conditional, only running on `schedule` events if tests fail, or on `workflow_dispatch` if the `slack_test` input is true [.github/workflows/on_schedule_tests.yaml:91](). It constructs a detailed Slack payload including the workflow run URL and a list of failed jobs [.github/workflows/on_schedule_tests.yaml:103-157]().

Sources: [.github/workflows/on_schedule_tests.yaml:90-157]()

## Reusable Workflow Integration

The lint and type check jobs delegate to shared workflows maintained in the `apify/workflows` repository. This approach provides:

| Benefit | Description |
|---------|-------------|
| **Consistency** | Same check logic across all Apify Python projects |
| **Maintenance** | Centralized updates to check implementations |
| **Standardization** | Unified CI patterns across the organization |

```mermaid
graph TB
    subgraph "Crawlee Repository"
        CheckCode["_checks.yaml"]
        LintJob["lint_check job"]
        TypeJob["type_check job"]
        UnitTestsJob["unit_tests job"]
        DocCheckJob["doc_check job"]
    end
    
    subgraph "apify/workflows Repository"
        LintWF["python_lint_check.yaml"]
        TypeWF["python_type_check.yaml"]
        UnitTestsWF["python_unit_tests.yaml"]
        DocCheckWF["python_docs_check.yaml"]
    end
    
    CheckCode --> LintJob
    CheckCode --> TypeJob
    CheckCode --> UnitTestsJob
    CheckCode --> DocCheckJob
    
    LintJob -->|"uses: apify/workflows/...@main"| LintWF
    TypeJob -->|"uses: apify/workflows/...@main"| TypeWF
    UnitTestsJob -->|"uses: apify/workflows/...@main"| UnitTestsWF
    DocCheckJob -->|"uses: apify/workflows/...@main"| DocCheckWF
```

**Diagram: Reusable Workflow Delegation Pattern**

The `uses` keyword references workflows in the external repository, passing configuration parameters like `python_versions` and `operating_systems` [.github/workflows/_checks.yaml:44-45](), [.github/workflows/_checks.yaml:50-51](), [.github/workflows/_checks.yaml:138-139]().

Sources: [.github/workflows/_checks.yaml:41-45](), [.github/workflows/_checks.yaml:47-51](), [.github/workflows/_checks.yaml:133-143](), [.github/workflows/_checks.yaml:187-188]()

## Python Version Matrix

Both lint and type checks, as well as unit tests, run against a matrix of Python versions to ensure compatibility across all supported runtime environments:

| Python Version | Status |
|----------------|--------|
| 3.10 | Supported |
| 3.11 | Supported |
| 3.12 | Supported |
| 3.13 | Supported |
| 3.14 | Supported |
| 3.15 | Supported |

This matrix is explicitly defined in the workflow configuration [.github/workflows/_checks.yaml:44-45](), [.github/workflows/_checks.yaml:50-51](), [.github/workflows/_checks.yaml:138](). The jobs fail if any version encounters issues, ensuring code works correctly across the entire support matrix.

Sources: [.github/workflows/_checks.yaml:44-45](), [.github/workflows/_checks.yaml:50-51](), [.github/workflows/_checks.yaml:138]()

## Local Development Integration

The CI code quality checks mirror local development tools, enabling developers to catch issues before pushing code.

### Pre-Commit Hooks

Pre-commit hooks automatically run checks when committing code.

```yaml
repos:
  - repo: local
    hooks:
      - id: lint-check
        name: Lint check
        entry: uv run poe lint
        language: system
        pass_filenames: false

      - id: type-check
        name: Type check
        entry: uv run poe type-check
        language: system
        pass_filenames: false
```

These hooks execute the same commands that developers run manually, using the `local` repository type to invoke system-installed tools. The `pass_filenames: false` setting means the hooks check the entire project, not just modified files.

### Poe Tasks

Developers can manually run code quality checks using Poe the Poet tasks defined in `pyproject.toml`:

| Task | Command | Description |
|------|---------|-------------|
| `check-code` | `uv run poe check-code` | Run all checks together |
| `lint` | `uv run poe lint` | Run linter only |
| `format` | `uv run poe format` | Fix lint issues and format code |
| `type-check` | `uv run poe type-check` | Run type checker only |

The `check-code` task provides a convenient way to run all quality checks before pushing.

```mermaid
graph TB
    subgraph "Developer Workflow"
        Dev["Developer"]
        PreCommit["Pre-commit Hooks"]
        Manual["Manual Execution"]
    end
    
    subgraph "Poe Tasks"
        CheckCode["uv run poe check-code"]
        Lint["uv run poe lint"]
        TypeCheck["uv run poe type-check"]
        Format["uv run poe format"]
    end
    
    subgraph "Tools"
        Ruff["ruff<br/>(linting + formatting)"]
        Ty["ty<br/>(type checking)"]
    end
    
    subgraph "CI Pipeline"
        CIChecks["_checks.yaml"]
    end
    
    Dev -->|commits| PreCommit
    Dev -->|runs| Manual
    
    PreCommit -->|triggers| Lint
    PreCommit -->|triggers| TypeCheck
    
    Manual -->|executes| CheckCode
    Manual -->|executes| Lint
    Manual -->|executes| TypeCheck
    Manual -->|executes| Format
    
    CheckCode -->|includes| Lint
    CheckCode -->|includes| TypeCheck
    
    Lint -->|uses| Ruff
    Format -->|uses| Ruff
    TypeCheck -->|uses| Ty
    
    CIChecks -->|runs same tools| Ruff
    CIChecks -->|runs same tools| Ty
```

**Diagram: Local Development and CI Code Quality Tool Integration**

This integration ensures consistency between local development and CI, reducing the likelihood of CI failures due to code quality issues.

## Code Quality Tool Configuration

### Ruff Configuration

Ruff handles both linting and formatting. Configuration is stored in `pyproject.toml` under `[tool.ruff]`. Typical settings include:

- Enabled rule sets (e.g., pycodestyle, pyflakes, isort)
- Line length limits
- Import sorting rules
- Ignored error codes
- File and directory exclusions

The linter checks for code style issues, potential bugs, complexity, and adherence to Python conventions.

### Ty Configuration

Ty (a wrapper around Mypy) performs static type checking. Configuration is stored in `pyproject.toml` under `[tool.ty]`. Type checking verifies:

- Type annotations match actual usage
- Function signatures are correctly typed
- Generic types are properly parameterized
- Return types match function bodies
- Optional/Union types are handled correctly

## Execution Context

The code quality checks execute in different contexts throughout the development and CI lifecycle:

| Context | Trigger | Scope |
|---------|---------|-------|
| **Pre-commit** | Git commit | Modified files (or full project) |
| **Manual** | Developer command | Full project |
| **Pull Request** | PR opened/updated | Full project, all Python versions |
| **Master Push** | Push to master | Full project, all Python versions |
| **Release** | Manual release trigger | Full project, all Python versions |
| **Scheduled** | Cron schedule | Full project, specific matrix for E2E |

Each context uses the same underlying tools (ruff, ty, actionlint, typos, etc.), ensuring consistency regardless of where checks run.

Sources: [.github/workflows/on_pull_request.yaml:1-10](), [.github/workflows/on_master.yaml:3-18](), [.github/workflows/manual_release_stable.yaml:3-20](), [.github/workflows/on_schedule_tests.yaml:3-24]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/proxy_management.mdx](docs/guides/proxy_management.mdx)
- [website/build_api_reference.sh](website/build_api_reference.sh)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/package.json](website/package.json)
- [website/pnpm-lock.yaml](website/pnpm-lock.yaml)
- [website/pnpm-workspace.yaml](website/pnpm-workspace.yaml)
- [website/src/components/LLMButtons.jsx](website/src/components/LLMButtons.jsx)
- [website/src/css/custom.css](website/src/css/custom.css)

</details>



## Purpose and Scope

The Documentation System encompasses the infrastructure, tools, and processes used to generate, build, and publish the Crawlee Python documentation website. This includes the Docusaurus-based static site generator, API documentation extraction from Python docstrings, content management, and integrations with external services for search, analytics, and user support.

For details on the Docusaurus website configuration and features, see [Documentation Website](#12.1). For the API documentation generation pipeline, see [API Documentation Generation](#12.2).

## Architecture Overview

The documentation system is built on **Docusaurus v3**, a modern static website generator, with custom plugins and configurations tailored for Python API documentation. The system transforms multiple content sources into a unified documentation website.

```mermaid
graph TB
    subgraph "Content Sources"
        MDDocs["Markdown Documentation<br/>docs/"]
        PyDocstrings["Python Docstrings<br/>src/crawlee/"]
        Changelog["CHANGELOG.md"]
        Examples["Code Examples"]
    end
    
    subgraph "Build Pipeline"
        Pydoc["pydoc-markdown<br/>API extraction"]
        TypeDocAPI["@apify/docusaurus-plugin-typedoc-api<br/>API rendering"]
        Docusaurus["Docusaurus Core<br/>Static site generation"]
        ModuleShortcuts["generate_module_shortcuts.py<br/>Import mapping"]
    end
    
    subgraph "External Integrations"
        Algolia["Algolia Search<br/>appId: 5JC94MPMLY"]
        Segment["Segment Analytics<br/>Event tracking"]
        Intercom["Intercom Messenger<br/>app_id: kod1r788"]
        GTM["Google Tag Manager<br/>GTM-5P7MCS7"]
        LLMsTxt["@signalwire/docusaurus-plugin-llms-txt<br/>AI Indexing"]
    end
    
    subgraph "Output"
        StaticSite["Static Website<br/>.docusaurus/build/"]
        GHPages["GitHub Pages<br/>crawlee.dev/python/"]
    end
    
    MDDocs --> Docusaurus
    PyDocstrings --> ModuleShortcuts
    ModuleShortcuts --> Pydoc
    Pydoc --> TypeDocAPI
    TypeDocAPI --> Docusaurus
    Changelog --> Docusaurus
    Examples --> Docusaurus
    
    Docusaurus --> StaticSite
    StaticSite --> GHPages
    
    GHPages --> Algolia
    GHPages --> Segment
    GHPages --> Intercom
    GHPages --> GTM
    GHPages --> LLMsTxt
```

**Sources:** [website/docusaurus.config.js:1-426](), [website/package.json:1-63](), [website/build_api_reference.sh:1-4]()

## Core Components

### Docusaurus Configuration

The documentation site is configured through `docusaurus.config.js`, which defines the site structure, plugins, themes, and external integrations.

| Configuration Area | Key Settings | Purpose |
|-------------------|--------------|---------|
| Site Metadata | `title`, `url`, `baseUrl`, `organizationName` | Basic site identity and URL structure |
| Build Settings | `onBrokenLinks: 'throw'`, `markdown.mermaid: true` | Quality control and feature enablement |
| Preset | `@docusaurus/preset-classic` | Core documentation features |
| Plugins | `@apify/docusaurus-plugin-typedoc-api`, `docusaurus-gtm-plugin`, `@signalwire/docusaurus-plugin-llms-txt` | API docs, analytics, AI indexing |
| Theme | `@docusaurus/theme-mermaid` | Diagram rendering support |

**Sources:** [website/docusaurus.config.js:36-100](), [website/docusaurus.config.js:103-179]()

### Build Scripts

The `package.json` defines npm scripts for building and serving documentation:

```mermaid
graph LR
    subgraph "Development Scripts"
        Start["start<br/>Full rebuild + dev server"]
        StartFast["start:fast<br/>Fast mode with CRAWLEE_DOCS_FAST=1"]
    end
    
    subgraph "Production Scripts"
        Build["build<br/>Production build<br/>16GB heap"]
        Deploy["deploy<br/>GitHub Pages deployment"]
    end
    
    subgraph "Preprocessing"
        CleanDocusaurus["rimraf .docusaurus<br/>directory"]
        GenShortcuts["python generate_module_shortcuts.py"]
    end
    
    CleanDocusaurus --> Start
    CleanDocusaurus --> Build
    GenShortcuts --> Start
    GenShortcuts --> Build
    
    Build --> Deploy
```

**Sources:** [website/package.json:4-16]()

### Module Shortcuts Generation

Before API documentation generation, the `build_api_reference.sh` script invokes a Python script to generate module shortcuts:

```bash
# Generate import shortcuts from the modules
python generate_module_shortcuts.py
```

This creates `module_shortcuts.json`, which maps public API symbols to their source locations, enabling cleaner import paths in documentation.
The `pythonOptions.moduleShortcutsPath` in `docusaurus.config.js` points to this generated file [website/docusaurus.config.js:119]().

**Sources:** [website/build_api_reference.sh:1-4](), [website/docusaurus.config.js:118-120]()

## Content Organization

### Documentation Structure

```mermaid
graph TB
    WebsiteDir["website/"]
    
    subgraph "Documentation Sources"
        DocsDir["../docs/<br/>Markdown guides"]
        SrcDir["../src/crawlee/<br/>Python source with docstrings"]
    end
    
    subgraph "Build Configuration"
        DocusaurusConfig["docusaurus.config.js"]
        Sidebars["sidebars.js"]
        ModuleShortcuts["module_shortcuts.json"]
    end
    
    subgraph "Custom Components"
        CSS["src/css/custom.css"]
        Plugins["src/plugins/"]
        RoaLoader["roa-loader/<br/>Runnable code blocks"]
        ApiLink["src/components/ApiLink.jsx"]
        RunnableCodeBlock["src/components/RunnableCodeBlock.jsx"]
    end
    
    WebsiteDir --> DocsDir
    WebsiteDir --> SrcDir
    WebsiteDir --> DocusaurusConfig
    WebsiteDir --> Sidebars
    WebsiteDir --> ModuleShortcuts
    WebsiteDir --> CSS
    WebsiteDir --> Plugins
    WebsiteDir --> RoaLoader
    WebsiteDir --> ApiLink
    WebsiteDir --> RunnableCodeBlock
```

The documentation content is divided into:

- **Guides and Tutorials**: Markdown files in `../docs/` directory, processed by Docusaurus [website/docusaurus.config.js:90-95]().
- **API Reference**: Extracted from Python docstrings in `../src/crawlee/` via the `@apify/docusaurus-plugin-typedoc-api` plugin [website/docusaurus.config.js:110-120]().
- **Changelog**: The root `CHANGELOG.md` is copied to `docs/changelog.md` as part of the build process.
- **Examples**: Code examples are embedded in markdown files using `roa-loader` and `RunnableCodeBlock` [docs/guides/proxy_management.mdx:11-19]().

**Sources:** [website/docusaurus.config.js:90-95](), [website/docusaurus.config.js:110-120](), [docs/guides/proxy_management.mdx:11-19]()

## API Documentation Pipeline

The API documentation is generated using a custom plugin that extracts Python docstrings and renders them as structured API pages.

### TypeDoc API Plugin Configuration

```javascript
[
    '@apify/docusaurus-plugin-typedoc-api',
    {
        projectRoot: '.',
        changelogs: false,
        readmes: false,
        packages: [{ path: '.' }],
        typedocOptions: {
            excludeExternals: false,
        },
        sortSidebar: groupSort,  // Custom sorting function
        routeBasePath: 'api',
        python: true,
        pythonOptions: {
            pythonModulePath: path.join(__dirname, '../src/crawlee'),
            moduleShortcutsPath: path.join(__dirname, 'module_shortcuts.json'),
        },
    },
]
```

The plugin groups API documentation into categories defined in `GROUP_ORDER` [website/docusaurus.config.js:6-26]():

| Group | Content |
|-------|---------|
| Autoscaling | `AutoscaledPool`, `SystemStatus`, etc. |
| Browser management | `BrowserPool`, `PlaywrightBrowserPlugin`, etc. |
| Configuration | `Configuration`, service locator |
| Crawlers | `BasicCrawler`, `PlaywrightCrawler`, etc. |
| HTTP clients | HTTP client implementations |
| Session management | `SessionPool`, `ProxyConfiguration` |
| Storage clients | Storage backend implementations |
| Storages | `RequestQueue`, `Dataset`, `KeyValueStore` |

**Sources:** [website/docusaurus.config.js:6-32](), [website/docusaurus.config.js:104-120]()

## External Service Integrations

### Search Integration

**Algolia DocSearch** provides full-text search across documentation. The configuration for Algolia is typically found in `docusaurus.config.js` within the `themeConfig.algolia` object.

### Analytics and User Engagement

The documentation integrates multiple tracking and support services:

```mermaid
graph TB
    subgraph "Visitor Interactions"
        PageView["Page View"]
        Search["Search Query"]
        Click["Navigation Click"]
    end
    
    subgraph "Analytics Services"
        Segment["Segment Analytics<br/>docusaurus-plugin-segment"]
        GTM["Google Tag Manager<br/>docusaurus-gtm-plugin<br/>ID: GTM-5P7MCS7"]
        LLMsTxt["@signalwire/docusaurus-plugin-llms-txt<br/>AI Indexing"]
    end
    
    subgraph "User Support"
        Intercom["Intercom Messenger<br/>app_id: kod1r788<br/>api_base: api-iam.intercom.io"]
    end
    
    PageView --> Segment
    PageView --> GTM
    Search --> Segment
    Click --> Segment
    
    PageView --> Intercom
    PageView --> LLMsTxt
```

#### Segment Plugin

A custom Docusaurus plugin tracks page views and routes them to Segment. The plugin is enabled in `docusaurus.config.js` [website/docusaurus.config.js:230-235]().

#### Intercom Integration

Intercom messenger is injected via head tags for live chat support, configured in `docusaurus.config.js` [website/docusaurus.config.js:54-66]().

```javascript
headTags: [
    {
        tagName: 'script',
        innerHTML: `window.intercomSettings={api_base:"https://api-iam.intercom.io",app_id:"kod1r788"};`,
        attributes: {},
    },
    {
        tagName: 'script',
        innerHTML: `(function(){var w=window;var ic=w.Intercom;if(typeof ic==="function"){ic('reattach_activator');ic('update',w.intercomSettings);}else{var d=document;var i=function(){i.c(arguments);};i.q=[];i.c=function(args){i.q.push(args);};w.Intercom=i;var l=function(){var s=d.createElement('script');s.type='text/javascript';s.async=true;s.src='https://widget.intercom.io/widget/kod1r788';var x=d.getElementsByTagName('script')[0];x.parentNode.insertBefore(s,x);};if(document.readyState==='complete'){l();}else if(w.attachEvent){w.attachEvent('onload',l);}else{w.addEventListener('load',l,false);}}})()`,
        attributes: {},
    },
]
```

**Sources:** [website/docusaurus.config.js:54-66]()

#### LLM Text Plugin

The `@signalwire/docusaurus-plugin-llms-txt` plugin is used to enable AI indexing of the documentation content. It is configured to include full text and exclude API routes from indexing [website/docusaurus.config.js:163-178](). This plugin also powers the "Copy for LLM" and "Open in ChatGPT/Claude/Perplexity" buttons [website/src/components/LLMButtons.jsx:29-73]().

**Sources:** [website/docusaurus.config.js:163-178](), [website/src/components/LLMButtons.jsx:29-73]()

## Build Process

### Build Pipeline Flow

```mermaid
graph TB
    Start["Build Command<br/>pnpm build"]
    
    subgraph "Pre-build Steps"
        Clean["rimraf .docusaurus<br/>Clean previous build"]
        GenShortcuts["python generate_module_shortcuts.py"]
    end
    
    subgraph "Docusaurus Build"
        LoadPlugins["Load Plugins<br/>TypeDoc API, GTM, Segment, LLMsTxt, etc."]
        ProcessMD["Process Markdown<br/>Guides and examples"]
        ExtractAPI["Extract Python API<br/>via pydoc-markdown"]
        GeneratePages["Generate Static Pages"]
        ApplyTheme["Apply Theme & CSS"]
    end
    
    subgraph "Output"
        BuildDir["build/<br/>Static HTML, CSS, JS"]
    end
    
    Start --> Clean
    Clean --> GenShortcuts
    GenShortcuts --> LoadPlugins
    LoadPlugins --> ProcessMD
    LoadPlugins --> ExtractAPI
    ProcessMD --> GeneratePages
    ExtractAPI --> GeneratePages
    GeneratePages --> ApplyTheme
    ApplyTheme --> BuildDir
```

**Build Performance Optimizations:**

- Node heap size increased to 16GB: `--max_old_space_size=16000` [website/package.json:8]()
- Experimental faster mode available: `future.faster: true` [website/docusaurus.config.js:47]()
- Fast development mode: `CRAWLEE_DOCS_FAST=1 docusaurus start` [website/package.json:7]()

**Sources:** [website/package.json:6-9](), [website/docusaurus.config.js:47-53]()

## Styling and Customization

The documentation uses custom CSS to match Apify's design system, defined in `website/src/css/custom.css`.

### Color Scheme

```css
:root {
    --ifm-color-primary: #1672eb;
    --ifm-link-color: hsl(214, 84%, 50%);
    --ifm-navbar-background-color: #fff;
    --color-background: #fff;
    --color-text: #242836;
}

html[data-theme='dark'] {
    --ifm-navbar-background-color: #1a1b23;
    --ifm-background-color: #1a1b21;
    --ifm-color-primary: #5d9df1;
    --color-background: #1a1b21;
    --color-text: #f3f4fa;
}
```

**Sources:** [website/src/css/custom.css:1-40](), [website/src/css/custom.css:42-108]()

### Custom Features

- **Line Numbers**: Code blocks display line numbers for supported languages.
- **Runnable Code Blocks**: Custom `roa-loader` for executable examples [website/docusaurus.config.js:180-188](). These are used in guides like `proxy_management.mdx` [docs/guides/proxy_management.mdx:11-19]().
- **Search Styling**: Custom DocSearch modal styling matching design system [website/src/css/custom.css:127-170]().
- **Responsive Navigation**: Mobile-friendly navbar with sidebar [website/src/css/custom.css:187-251]().

**Sources:** [website/src/css/custom.css:1-963](), [website/docusaurus.config.js:180-188](), [docs/guides/proxy_management.mdx:11-19]()

## Deployment

The documentation is deployed to GitHub Pages at `https://crawlee.dev/python/` using the built-in Docusaurus deploy command:

```json
{
    "deploy": "rimraf .docusaurus && node --max_old_space_size=16000 node_modules/@docusaurus/core/bin/docusaurus.mjs deploy"
}
```

The deployment configuration specifies:
- **Organization**: `apify` [website/docusaurus.config.js:41]()
- **Repository**: `crawlee-python` [website/docusaurus.config.js:42]()
- **Base URL**: `/python/` [website/docusaurus.config.js:39]()
- **URL**: `https://crawlee.dev` [website/docusaurus.config.js:38]()

**Sources:** [website/package.json:14](), [website/docusaurus.config.js:38-42]()

## Dependencies

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `@docusaurus/core` | ^3.10.2 | Static site generator core |
| `@docusaurus/preset-classic` | ^3.10.2 | Standard documentation preset |
| `@docusaurus/theme-mermaid` | ^3.10.2 | Mermaid diagram rendering |
| `@apify/docusaurus-plugin-typedoc-api` | ^5.1.16 | Python API documentation |
| `@docusaurus/faster` | ^3.10.2 | Experimental build speed improvements |
| `@signalwire/docusaurus-plugin-llms-txt` | ^1.2.2 | AI indexing for LLMs |

**Sources:** [website/package.json:28-46](), [website/pnpm-lock.yaml:173-181]()

### Documentation Utilities

| Package | Purpose |
|---------|---------|
| `raw-loader` | Loads raw file content into modules, used for code examples [website/package.json:42]() |
| `unist-util-visit` | Utility for traversing ASTs, likely used in custom markdown plugins [website/package.json:45]()
| `rimraf` | Cross-platform tool for deleting files and folders [website/package.json:59]()
| `markdownlint-cli` | Linter for Markdown files [website/package.json:55]()
| `oxlint`, `oxfmt` | Code linting and formatting tools [website/package.json:21-24](), [website/package.json:57-58]()

**Sources:** [website/package.json:28-61]()

---

# Page: Documentation Website

# Documentation Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment/code_examples/google/cloud_run_example.py](docs/deployment/code_examples/google/cloud_run_example.py)
- [docs/deployment/code_examples/google/google_example.py](docs/deployment/code_examples/google/google_example.py)
- [docs/deployment/google_cloud.mdx](docs/deployment/google_cloud.mdx)
- [docs/guides/code_examples/running_in_web_server/__init__.py](docs/guides/code_examples/running_in_web_server/__init__.py)
- [docs/guides/code_examples/running_in_web_server/server.py](docs/guides/code_examples/running_in_web_server/server.py)
- [docs/guides/proxy_management.mdx](docs/guides/proxy_management.mdx)
- [docs/guides/running_in_web_server.mdx](docs/guides/running_in_web_server.mdx)
- [website/build_api_reference.sh](website/build_api_reference.sh)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/package.json](website/package.json)
- [website/pnpm-lock.yaml](website/pnpm-lock.yaml)
- [website/pnpm-workspace.yaml](website/pnpm-workspace.yaml)
- [website/sidebars.js](website/sidebars.js)
- [website/src/components/Highlights.jsx](website/src/components/Highlights.jsx)
- [website/src/components/LLMButtons.jsx](website/src/components/LLMButtons.jsx)
- [website/src/css/custom.css](website/src/css/custom.css)
- [website/src/pages/index.js](website/src/pages/index.js)
- [website/src/pages/index.module.css](website/src/pages/index.module.css)
- [website/src/plugins/docusaurus-plugin-segment/index.js](website/src/plugins/docusaurus-plugin-segment/index.js)
- [website/src/plugins/docusaurus-plugin-segment/segment.js](website/src/plugins/docusaurus-plugin-segment/segment.js)
- [website/src/theme/DocItem/Layout/index.js](website/src/theme/DocItem/Layout/index.js)
- [website/src/theme/Navbar/Logo/index.js](website/src/theme/Navbar/Logo/index.js)
- [website/src/theme/NavbarItem/ComponentTypes.js](website/src/theme/NavbarItem/ComponentTypes.js)
- [website/src/theme/NavbarItem/DocsVersionDropdownNavbarItem.js](website/src/theme/NavbarItem/DocsVersionDropdownNavbarItem.js)
- [website/src/theme/NavbarItem/apiVersionUtils.js](website/src/theme/NavbarItem/apiVersionUtils.js)
- [website/static/img/crawlee-dark-new.svg](website/static/img/crawlee-dark-new.svg)
- [website/static/img/crawlee-light-new.svg](website/static/img/crawlee-light-new.svg)
- [website/static/img/features/runs-on-py.svg](website/static/img/features/runs-on-py.svg)
- [website/static/js/custom.js](website/static/js/custom.js)
- [website/versioned_sidebars/version-0.6-sidebars.json](website/versioned_sidebars/version-0.6-sidebars.json)

</details>



## Purpose and Scope

This document describes the Docusaurus-based documentation website for Crawlee Python, including its configuration, build process, styling system, and external service integrations. For information about API documentation generation from Python docstrings, see [API Documentation Generation](#13.2).

The documentation website serves as the primary user-facing resource, hosting guides, examples, API reference, and changelog content at `https://crawlee.dev/python/`.

## Website Architecture

```mermaid
graph TB
    subgraph "Source Content"
        Markdown["Markdown Files<br/>../docs/*.md"]
        Changelog["CHANGELOG.md<br/>../CHANGELOG.md"]
        PythonCode["Python Source<br/>../src/crawlee/"]
        ModuleShortcuts["module_shortcuts.json"]
    end
    
    subgraph "Docusaurus Core"
        DocusaurusConfig["docusaurus.config.js<br/>Configuration"]
        Sidebars["sidebars.js<br/>Navigation structure"]
        PresetClassic["@docusaurus/preset-classic"]
        ThemeMermaid["@docusaurus/theme-mermaid"]
    end
    
    subgraph "Custom Plugins"
        TypedocAPI["@apify/docusaurus-plugin-typedoc-api<br/>API reference generation"]
        SegmentPlugin["docusaurus-plugin-segment<br/>Analytics tracking"]
        ClientRedirects["@docusaurus/plugin-client-redirects"]
        GTMPlugin["docusaurus-gtm-plugin"]
        LLMsTxtPlugin["@signalwire/docusaurus-plugin-llms-txt"]
    end
    
    subgraph "External Services"
        Algolia["Algolia Search<br/>appId: 5JC94MPMLY<br/>indexName: crawlee_python"]
        Segment["Segment Analytics<br/>analytics.apify.com"]
        Intercom["Intercom Messenger<br/>app_id: kod1r788"]
        GTM["Google Tag Manager<br/>GTM-5P7MCS7"]
    end
    
    subgraph "Build Output"
        StaticSite["Static Site<br/>./build/"]
        GHPages["GitHub Pages<br/>crawlee.dev/python/"]
    end
    
    Markdown --> PresetClassic
    Changelog --> PresetClassic
    PythonCode --> TypedocAPI
    ModuleShortcuts --> TypedocAPI
    
    DocusaurusConfig --> PresetClassic
    DocusaurusConfig --> ThemeMermaid
    Sidebars --> PresetClassic
    
    PresetClassic --> StaticSite
    TypedocAPI --> StaticSite
    SegmentPlugin --> StaticSite
    GTMPlugin --> StaticSite
    
    StaticSite --> GHPages
    GHPages --> Algolia
    GHPages --> Segment
    GHPages --> Intercom
    GHPages --> GTM
```

Sources: [website/docusaurus.config.js:1-387](), [website/package.json:1-63]()

## Core Configuration

The website is built using Docusaurus with several key configurations defined in `docusaurus.config.js`.

### Site Metadata

| Property | Value | Purpose |
|----------|-------|---------|
| `title` | "Crawlee for Python · Fast, reliable Python web crawlers." | Page title and meta |
| `url` | `https://crawlee.dev` | Base domain |
| `baseUrl` | `/python/` | Path prefix |
| `organizationName` | `apify` | GitHub organization |
| `projectName` | `crawlee-python` | GitHub repository |

Sources: [website/docusaurus.config.js:37-42]()

### Preset Configuration

The site uses `@docusaurus/preset-classic` with custom settings:

```mermaid
graph LR
    Preset["@docusaurus/preset-classic"]
    
    subgraph "Docs Configuration"
        DocsPath["path: ../docs"]
        Sidebar["sidebarPath: ./sidebars.js"]
        EditURL["editUrl: github.com/.../edit/master/..."]
        Rehype["rehypePlugins: externalLinkProcessor"]
    end
    
    subgraph "Theme Configuration"
        CustomCSS["customCss: /src/css/custom.css"]
    end
    
    Preset --> DocsPath
    Preset --> Sidebar
    Preset --> EditURL
    Preset --> Rehype
    Preset --> CustomCSS
```

Sources: [website/docusaurus.config.js:82-100]()

The docs configuration includes:
- **Last update tracking**: Shows author and timestamp for each page [website/docusaurus.config.js:88-89]()
- **External link processing**: Custom rehype plugin for link handling [website/docusaurus.config.js:92]()
- **Edit links**: Direct GitHub edit URLs for each page [website/docusaurus.config.js:93-96]()

## Build Process

### NPM Scripts

The build process is defined through several NPM scripts in `package.json`:

| Script | Command | Purpose |
|--------|---------|---------|
| `start` | `rimraf .docusaurus && docusaurus start` | Development server |
| `start:fast` | `rimraf .docusaurus && CRAWLEE_DOCS_FAST=1 docusaurus start` | Fast development mode |
| `build` | `rimraf .docusaurus && node --max_old_space_size=16000 node_modules/@docusaurus/core/bin/docusaurus.mjs build` | Production build with increased memory |
| `deploy` | `rimraf .docusaurus && node --max_old_space_size=16000 ... deploy` | Build and deploy to GitHub Pages |
| `clean` | `rimraf .docusaurus build` | Remove generated files |

Sources: [website/package.json:4-16]()

### Build Pipeline

```mermaid
graph TD
    Start["pnpm start/build"]
    Clean["rimraf .docusaurus"]
    GenShortcuts["python generate_module_shortcuts.py"]
    Docusaurus["docusaurus build<br/>--max_old_space_size=16000"]
    Output["./build/ directory"]
    Deploy["GitHub Pages"]
    
    Start --> Clean
    Clean --> GenShortcuts
    GenShortcuts --> Docusaurus
    Docusaurus --> Output
    Output --> Deploy
```

Sources: [website/package.json:6-14](), [website/build_api_reference.sh:1-4]()

The build process:
1. **Cleans** the `.docusaurus` cache directory [website/package.json:6]()
2. **Generates** module shortcuts via Python script (for API reference) [website/build_api_reference.sh:4]()
3. **Runs** Docusaurus build with 16GB memory allocation [website/package.json:8]()
4. **Outputs** static site to `./build/`

The large memory allocation (`--max_old_space_size=16000`) is required due to the size of the API documentation.

## Styling System

The website uses custom CSS with theme variables for light and dark modes defined in `custom.css`.

### Theme Variables

```mermaid
graph TB
    subgraph "Light Mode Variables"
        LightBG["--color-background: #fff"]
        LightText["--color-text: #242836"]
        LightBorder["--color-border: #d0d5e9"]
        LightPrimary["--ifm-color-primary: #1672eb"]
    end
    
    subgraph "Dark Mode Variables"
        DarkBG["--color-background: #1a1b21"]
        DarkText["--color-text: #f3f4fa"]
        DarkBorder["--color-border: #414758"]
        DarkPrimary["--ifm-color-primary: #5d9df1"]
    end
    
    subgraph "Typography"
        FontBase["--ifm-font-family-base: system font stack"]
        FontHeading["--ifm-heading-font-family: 'Lota Grotesque'"]
        FontWeight["--ifm-font-weight-semibold: 600"]
    end
    
    Theme["Theme System"]
    Theme --> LightBG
    Theme --> LightText
    Theme --> DarkBG
    Theme --> DarkText
    Theme --> FontBase
```

Sources: [website/src/css/custom.css:42-108]()

### Custom Styling Components

Key style customizations include:

| Component | Customization | Location |
|-----------|---------------|----------|
| **Navbar** | Custom height, no shadow, border separator | [website/src/css/custom.css:219-250]() |
| **Search Button** | 256px width, custom styling, border radius | [website/src/css/custom.css:127-148]() |
| **Dropdown Menu** | Card background, border styling | [website/src/css/custom.css:354-376]() |
| **Sidebar** | Custom logo positioning, hideable | [website/src/css/custom.css:179-185]() |
| **Code Blocks** | Line numbers, custom padding | [website/src/css/custom.css:59-61]() |
| **DocSearch Modal** | Complete restyling to match theme | [website/src/css/custom.css:127-170]() |

Sources: [website/src/css/custom.css:1-251]()

### Typography Stack

The site uses a custom font stack:
- **Headings**: `Lota Grotesque` (custom font, weight 600) [website/src/css/custom.css:116-120]()
- **Body**: System font stack (`-apple-system, BlinkMacSystemFont, 'Segoe UI', ...`) [website/src/css/custom.css:44]()
- **Code**: Monospace with line numbers enabled [website/src/css/custom.css:59-61]()

Sources: [website/src/css/custom.css:44-46](), [website/src/css/custom.css:115-120]()

## External Service Integrations

### Algolia Search

The site integrates Algolia DocSearch for search functionality:

```javascript
algolia: {
    appId: '5JC94MPMLY',
    apiKey: '878493fcd7001e3c179b6db6796a999b',
    indexName: 'crawlee_python',
    placeholder: 'Search documentation',
    algoliaOptions: {
        facetFilters: ['version:VERSION']
    }
}
```

Sources: [website/docusaurus.config.js:371-384]()

The search indexes documentation content and provides version-aware filtering.

### Segment Analytics

Custom plugin for Segment analytics tracking:

```mermaid
graph LR
    Plugin["docusaurus-plugin-segment"]
    Config["writeKey: SEGMENT_TOKEN<br/>allowedInDev: false"]
    Snippet["Segment snippet injection"]
    Tracking["Page view tracking"]
    API["analytics.apify.com/v1"]
    
    Plugin --> Config
    Config --> Snippet
    Snippet --> Tracking
    Tracking --> API
```

Sources: [website/src/plugins/docusaurus-plugin-segment/index.js:1-37](), [website/src/plugins/docusaurus-plugin-segment/segment.js:1-19]()

The plugin:
1. **Injects** Segment analytics snippet in production
2. **Tracks** page views on route changes
3. **Sends** events to custom API endpoint (`analytics.apify.com`)
4. **Includes** metadata: app name, path, URL, search params

Sources: [website/src/plugins/docusaurus-plugin-segment/segment.js:8-14]()

### Intercom Messenger

Intercom chat widget is configured via head tags:

```javascript
window.intercomSettings = {
    api_base: "https://api-iam.intercom.io",
    app_id: "kod1r788"
}
```

The messenger script loads asynchronously and provides in-page chat support.

Sources: [website/docusaurus.config.js:55-66]()

### Google Tag Manager

GTM integration via plugin:

```javascript
['docusaurus-gtm-plugin', {
    id: 'GTM-5P7MCS7'
}]
```

Sources: [website/docusaurus.config.js:158-162]()

## Custom Plugins

### TypeDoc API Plugin

The `@apify/docusaurus-plugin-typedoc-api` plugin generates API reference documentation:

```mermaid
graph TB
    Plugin["@apify/docusaurus-plugin-typedoc-api"]
    
    subgraph "Configuration"
        PythonPath["pythonModulePath:<br/>../src/crawlee"]
        Shortcuts["moduleShortcutsPath:<br/>module_shortcuts.json"]
        RouteBase["routeBasePath: api"]
        Sorting["sortSidebar: groupSort"]
    end
    
    subgraph "Input"
        PythonCode["Python modules"]
        Docstrings["Python docstrings"]
        ShortcutsFile["module_shortcuts.json"]
    end
    
    subgraph "Output"
        APIPages["API reference pages"]
        Sidebar["API sidebar structure"]
    end
    
    Plugin --> PythonPath
    Plugin --> Shortcuts
    Plugin --> RouteBase
    Plugin --> Sorting
    
    PythonCode --> Plugin
    Docstrings --> Plugin
    ShortcutsFile --> Plugin
    
    Plugin --> APIPages
    Plugin --> Sidebar
```

Sources: [website/docusaurus.config.js:104-121]()

The plugin configuration includes:
- **Module path**: Points to Python source at `../src/crawlee` [website/docusaurus.config.js:117]()
- **Shortcuts**: JSON file mapping symbols to modules [website/docusaurus.config.js:118]()
- **Route**: Mounts API docs at `/api` path [website/docusaurus.config.js:115]()
- **Sorting**: Custom group sort function for sidebar organization [website/docusaurus.config.js:114]()

The `groupSort` function orders API groups:

```javascript
const GROUP_ORDER = [
    'Autoscaling', 'Browser management', 'Configuration',
    'Crawlers', 'Crawling contexts', 'Errors',
    'Event data', 'Event managers', 'Functions',
    'HTTP clients', 'HTTP parsers', 'Request loaders',
    'Session management', 'Statistics',
    'Storage clients', 'Storage data', 'Storages',
    'Other'
];
```

Sources: [website/docusaurus.config.js:7-25]()

### LLMs.txt Plugin

The `@signalwire/docusaurus-plugin-llms-txt` plugin generates `llms.txt` for AI/LLM crawlers:

```javascript
['@signalwire/docusaurus-plugin-llms-txt', {
    enableDescriptions: false,
    content: {
        includeVersionedDocs: false,
        enableLlmsFullTxt: true,
        relativePaths: false
    }
}]
```

Sources: [website/docusaurus.config.js:163-173]()

### Custom Webpack Loaders

The site includes custom webpack configurations:

1. **Runnable Code Block Loader**: Custom loader for interactive code examples [website/docusaurus.config.js:176-188]()
2. **SVGO Bypass**: Disables SVGO for animated Crawlee logo to preserve animations

Sources: [website/docusaurus.config.js:176-188]()

## Navigation Structure

### Navbar Configuration

```mermaid
graph LR
    Logo["Crawlee Logo<br/>crawlee-python-light.svg<br/>crawlee-python-dark.svg"]
    
    subgraph "Navigation Items"
        Docs["Docs<br/>/docs/quick-start/quick-start"]
        Examples["Examples<br/>/docs/examples"]
        API["API<br/>/api"]
        Changelog["Changelog<br/>/docs/changelog"]
        Blog["Blog<br/>https://crawlee.dev/blog"]
    end
    
    Search["Algolia Search<br/>256px width"]
    
    Logo --> Docs
    Docs --> Examples
    Examples --> API
    API --> Changelog
    Changelog --> Blog
    Blog --> Search
```

Sources: [website/docusaurus.config.js:249-288]()

### Footer Links

The footer organizes links into three columns:

| Column | Links |
|--------|-------|
| **Docs** | Guides, Examples, API reference, Changelog |
| **Product** | Discord, Stack Overflow, Twitter, YouTube |
| **More** | Apify platform, Docusaurus, GitHub |

Sources: [website/docusaurus.config.js:308-370]()

## Feature Flags and Experimental Features

The configuration enables several Docusaurus experimental features:

```javascript
future: {
    faster: true,  // Faster build/dev server
    v4: {
        removeLegacyPostBuildHeadAttribute: true,
        useCssCascadeLayers: false  // Breaks homepage styles
    }
}
```

Mermaid diagram support is enabled:

```javascript
markdown: {
    mermaid: true
}
themes: ['@docusaurus/theme-mermaid']
```

Sources: [website/docusaurus.config.js:46-81]()

## Announcement Bar

The site displays a dynamic announcement bar:

```javascript
announcementBar: {
    id: 'apify-1m-challenge',
    content: '<b><a href="https://apify.com/challenge">Apify $1M Challenge 💰</a></b> Earn and win building with Crawlee!'
}
```

Sources: [website/docusaurus.config.js:245-248]()

## Dependencies

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `@docusaurus/core` | ^3.10.2 | Core Docusaurus functionality |
| `@docusaurus/preset-classic` | ^3.10.2 | Classic theme and plugins |
| `@docusaurus/theme-mermaid` | ^3.10.2 | Mermaid diagram support |
| `@apify/docusaurus-plugin-typedoc-api` | ^5.1.16 | API documentation generation |
| `react` | ^19.3.0 | React framework |

Sources: [website/package.json:28-45]()

### Development Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `@apify/oxlint-config` | ^0.3.0 | ESLint configuration |
| `oxlint` | ^1.87.0 | Linter |
| `typescript` | ^6.0.3 | TypeScript compiler |
| `oxfmt` | ^0.72.0 | Code formatting |

Sources: [website/package.json:48-60]()

## Code Quality and Linting

The website includes linting scripts:

```json
{
    "lint": "pnpm lint:md && pnpm lint:code",
    "lint:fix": "pnpm lint:md:fix && pnpm lint:code:fix",
    "lint:md": "cd .. && markdownlint ...",
    "lint:code": "oxlint --type-aware --deny-warnings",
    "lint:code:fix": "oxlint --type-aware --fix",
    "format": "oxfmt",
    "format:check": "oxfmt --check"
}
```

Sources: [website/package.json:17-24]()

## Deployment Configuration

The site is configured for GitHub Pages deployment:

- **Organization**: `apify` [website/docusaurus.config.js:41]()
- **Project**: `crawlee-python` [website/docusaurus.config.js:42]()
- **Custom scripts**: JavaScript files at `/python/js/custom.js` and `/crawlee-python/js/custom.js` [website/docusaurus.config.js:43]()
- **Trailing slashes**: Disabled [website/docusaurus.config.js:39]()
- **Broken links**: Throws error on build [website/docusaurus.config.js:74]()

Sources: [website/docusaurus.config.js:38-76]()

---

# Page: API Documentation Generation

# API Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/introduction/07_saving_data.mdx](docs/introduction/07_saving_data.mdx)
- [docs/introduction/index.mdx](docs/introduction/index.mdx)
- [src/crawlee/_utils/docs.py](src/crawlee/_utils/docs.py)
- [website/generate_module_shortcuts.py](website/generate_module_shortcuts.py)
- [website/roa-loader/index.js](website/roa-loader/index.js)
- [website/src/components/ApiLink.jsx](website/src/components/ApiLink.jsx)
- [website/src/components/LLMButtons.module.css](website/src/components/LLMButtons.module.css)
- [website/src/pages/home_page_example.py](website/src/pages/home_page_example.py)
- [website/src/theme/DocItem/Content/index.js](website/src/theme/DocItem/Content/index.js)
- [website/src/theme/DocItem/Content/styles.module.css](website/src/theme/DocItem/Content/styles.module.css)

</details>



This document describes the automated API documentation generation pipeline for Crawlee Python, which extracts docstrings from Python source code and transforms them into browsable HTML documentation integrated with the Docusaurus website.

For information about the overall documentation website structure and deployment, see [Documentation Website]().

## Overview

The API documentation system uses a multi-stage pipeline that extracts Python docstrings, converts them to a standardized format, and integrates them into the Docusaurus static site. The generated API reference is served at the `/api` route on the documentation website and includes automatic sidebar generation, search indexing, and cross-referencing with the rest of the documentation.

Sources: [website/docusaurus.config.js:110-126]()

## Pipeline Architecture

```mermaid
graph TB
    subgraph "Source Files"
        PythonSource["Python Source Code<br/>src/crawlee/**/*.py<br/>Docstrings in modules"]
        MDXFiles["MDX Files<br/>docs/**/*.mdx<br/>Contains ApiLink, RunnableCodeBlock"]
    end
    
    subgraph "Generation Stage"
        BuildScript["build_api_reference.sh"]
        ModuleShortcuts["generate_module_shortcuts.py<br/>Generates module_shortcuts.json"]
        PydocMarkdown["pydoc-markdown<br/>Extracts docstrings<br/>Converts to markdown"]
        ROALoader["roa-loader/index.js<br/>Webpack loader for runnable code blocks"]
    end
    
    subgraph "Plugin Processing"
        TypeDocPlugin["@apify/docusaurus-plugin-typedoc-api<br/>v5.1.0<br/>Python support enabled"]
        PythonOptions["pythonOptions config<br/>pythonModulePath<br/>moduleShortcutsPath"]
        SidebarSort["sortSidebar function<br/>Custom GROUP_ORDER"]
    end
    
    subgraph "Docusaurus Integration"
        MDXLoader["@docusaurus/mdx-loader<br/>Processes markdown"]
        ClassicPreset["@docusaurus/preset-classic<br/>Core documentation features"]
        APIRoute["API route: /api<br/>routeBasePath config"]
        ApiLinkComponent["ApiLink.jsx<br/>Internal API cross-linking"]
        RunnableCodeBlockComponent["RunnableCodeBlock.jsx<br/>Renders runnable code"]
    end
    
    subgraph "Output"
        StaticSite["Static HTML pages<br/>With navigation sidebar<br/>Search indexed"]
        AlgoliaIndex["Algolia Search Index<br/>API symbols searchable"]
    end
    
    PythonSource --> BuildScript
    BuildScript --> ModuleShortcuts
    ModuleShortcuts --> TypeDocPlugin
    PythonSource --> PydocMarkdown
    PydocMarkdown --> TypeDocPlugin
    TypeDocPlugin --> PythonOptions
    TypeDocPlugin --> SidebarSort
    TypeDocPlugin --> MDXLoader
    MDXLoader --> ClassicPreset
    ClassicPreset --> APIRoute
    APIRoute --> StaticSite
    StaticSite --> AlgoliaIndex
    MDXFiles --> ApiLinkComponent
    MDXFiles --> RunnableCodeBlockComponent
    RunnableCodeBlockComponent --> ROALoader
```

**Pipeline Flow Diagram**

Sources: [website/docusaurus.config.js:110-126](), [website/package.json:24](), [website/build_api_reference.sh:1-4](), [website/roa-loader/index.js:1-106](), [website/src/components/ApiLink.jsx:1-17](), [docs/introduction/index.mdx:6](), [docs/introduction/07_saving_data.mdx:8]()

## Key Components

### pydoc-markdown

The `pydoc-markdown` tool serves as the primary docstring extraction engine. It parses Python source code and converts docstrings into structured markdown format suitable for documentation generation.

| Capability | Description |
|------------|-------------|
| Docstring parsing | Extracts Google-style, NumPy-style, and reStructuredText docstrings |
| API extraction | Identifies classes, functions, methods, and their signatures |
| Markdown conversion | Transforms docstrings into markdown with proper formatting |
| Cross-references | Maintains links between related API elements |

Sources: [website/package.json:24]()

### @apify/docusaurus-plugin-typedoc-api

This Docusaurus plugin extends the standard TypeDoc functionality to support Python API documentation. It integrates with the Docusaurus build process and provides Python-specific processing capabilities.

```mermaid
graph LR
    subgraph "Plugin Configuration"
        PluginConfig["Plugin Config Object"]
        ProjectRoot["projectRoot: '.'"]
        Changelogs["changelogs: false"]
        Readmes["readmes: false"]
        Packages["packages: [path: '.']"]
        TypedocOpts["typedocOptions"]
        RouteBase["routeBasePath: 'api'"]
        PythonOpts["pythonOptions"]
    end
    
    subgraph "Python Options"
        ModulePath["pythonModulePath<br/>../src/crawlee"]
        ShortcutsPath["moduleShortcutsPath<br/>module_shortcuts.json"]
    end
    
    subgraph "Sidebar Configuration"
        SortFunction["sortSidebar: groupSort"]
        GroupOrder["GROUP_ORDER array<br/>Autoscaling, Browser management,<br/>Configuration, Crawlers, etc."]
    end
    
    PluginConfig --> ProjectRoot
    PluginConfig --> Changelogs
    PluginConfig --> Readmes
    PluginConfig --> Packages
    PluginConfig --> TypedocOpts
    PluginConfig --> RouteBase
    PluginConfig --> PythonOpts
    PythonOpts --> ModulePath
    PythonOpts --> ShortcutsPath
    PluginConfig --> SortFunction
    SortFunction --> GroupOrder
```

**Plugin Configuration Structure**

The plugin configuration in [website/docusaurus.config.js:110-126]() specifies:

- **projectRoot**: Set to `'.'` indicating the website directory as the root
- **changelogs**: Disabled (`false`) to exclude auto-generated changelogs
- **readmes**: Disabled (`false`) to exclude README files from API docs
- **packages**: Single package configuration pointing to current directory
- **routeBasePath**: Set to `'api'` to serve documentation at `/api` URL path
- **pythonOptions**: Specifies Python-specific paths:
  - `pythonModulePath`: Points to `../src/crawlee` containing the source code
  - `moduleShortcutsPath`: Points to `module_shortcuts.json` for import aliases

Sources: [website/docusaurus.config.js:110-126]()

### Module Shortcuts Generation

The `build_api_reference.sh` script invokes a Python script to generate module shortcuts before the documentation build:

```mermaid
graph TD
    BuildScript["build_api_reference.sh"]
    GenerateScript["generate_module_shortcuts.py"]
    CrawleeModules["src/crawlee modules<br/>__init__.py exports<br/>Public API surface"]
    ShortcutsJSON["module_shortcuts.json<br/>Import path mappings<br/>Symbol aliases"]
    TypeDocPlugin["@apify/docusaurus-plugin-typedoc-api<br/>Consumes shortcuts"]
    
    BuildScript --> GenerateScript
    CrawleeModules --> GenerateScript
    GenerateScript --> ShortcutsJSON
    ShortcutsJSON --> TypeDocPlugin
```

**Module Shortcuts Generation Flow**

This pre-build step analyzes the Crawlee module structure to create a mapping of public API symbols to their canonical import paths. This allows the documentation to display simplified import paths (e.g., `from crawlee import BasicCrawler`) rather than internal module paths. The `generate_module_shortcuts.py` script [website/generate_module_shortcuts.py:15-33]() traverses modules and submodules, identifying classes and their parent classes to determine if a shortcut should be created. The `resolve_shortcuts` function [website/generate_module_shortcuts.py:37-45]() then resolves any chained shortcuts (e.g., A -> B and B -> C becomes A -> C).

Sources: [website/build_api_reference.sh:1-4](), [website/generate_module_shortcuts.py:1-60]()

### `roa-loader` for Runnable Code Blocks

The `roa-loader` (Run On Apify loader) is a custom Webpack loader [website/roa-loader/index.js:1-106]() used to process Python code blocks marked as runnable. It takes the Python code, sends it to an Apify API endpoint for signing, and returns a hash that allows the code to be executed on the Apify platform.

```mermaid
graph TD
    RunnableCodeBlockComponent["RunnableCodeBlock.jsx"]
    MDXFile["MDX File<br/>(e.g., 07_saving_data.mdx)"]
    RawLoader["!!raw-loader!"]
    ROALoader["roa-loader!"]
    PythonCodeFile["Python Code File<br/>(e.g., 07_final_code.py)"]
    WebpackBuild["Webpack Build Process"]
    ApifySigningAPI["Apify Signing API<br/>api.apify.com/v2/tools/encode-and-sign"]
    SignedCodeHash["Signed Code Hash"]
    
    MDXFile -- "Imports" --> RawLoader
    RawLoader -- "Passes raw code" --> ROALoader
    ROALoader -- "Reads" --> PythonCodeFile
    ROALoader -- "Sends code for signing" --> ApifySigningAPI
    ApifySigningAPI -- "Returns signed hash" --> ROALoader
    ROALoader -- "Returns { code, hash }" --> WebpackBuild
    WebpackBuild -- "Passes to" --> RunnableCodeBlockComponent
    RunnableCodeBlockComponent -- "Renders code and 'Run on Apify' button" --> Browser
```

**`roa-loader` Workflow**

1.  **MDX Import**: An MDX file imports a Python code example using `!!raw-loader!roa-loader!./code_examples/07_final_code.py` [docs/introduction/07_saving_data.mdx:13]().
2.  **`raw-loader`**: The `raw-loader` reads the Python file content as a string.
3.  **`roa-loader` Execution**: The `roa-loader` [website/roa-loader/index.js:89-106]() receives the Python code.
    *   If `CRAWLEE_DOCS_FAST` environment variable is set, it skips signing and returns a 'fast' hash [website/roa-loader/index.js:90-91]().
    *   If `APIFY_SIGNING_TOKEN` is not set, it returns an 'unsigned' hash and logs a warning [website/roa-loader/index.js:94-101]().
    *   Otherwise, it calls `encodeAndSign` [website/roa-loader/index.js:103-104]() to send the code to the Apify Signing API [website/roa-loader/index.js:7-8]() via an HTTP POST request [website/roa-loader/index.js:25-40]().
    *   The API returns an `encoded` hash [website/roa-loader/index.js:49-54]().
4.  **Result**: The `roa-loader` returns an object `{ code, hash }` to Webpack.
5.  **`RunnableCodeBlock` Component**: The `RunnableCodeBlock` React component [docs/introduction/07_saving_data.mdx:81]() receives this object and renders the code along with a "Run on Apify" button, using the `hash` to construct the Apify platform URL.

The `encodeAndSign` function [website/roa-loader/index.js:60-87]() handles queuing of signing requests to prevent concurrent API calls and includes a small delay [website/roa-loader/index.js:55]() to avoid rate limiting.

Sources: [website/roa-loader/index.js:1-106](), [docs/introduction/07_saving_data.mdx:13](), [website/src/pages/home_page_example.py:1-42]()

### `ApiLink` Component

The `ApiLink` React component [website/src/components/ApiLink.jsx:1-17]() is a custom Docusaurus component used for creating internal links to API documentation pages. It automatically handles versioning of the API links.

```mermaid
graph TD
    MDXContent["MDX Content<br/>(e.g., docs/introduction/07_saving_data.mdx)"]
    ApiLinkComponent["ApiLink.jsx"]
    DocusaurusLink["@docusaurus/Link"]
    UseDocsVersion["useDocsVersion() hook"]
    UseDocusaurusContext["useDocusaurusContext() hook"]
    
    MDXContent -- "Uses <ApiLink to='class/Dataset'>`Dataset`</ApiLink>" --> ApiLinkComponent
    ApiLinkComponent -- "Determines current version" --> UseDocsVersion
    ApiLinkComponent -- "Gets site config" --> UseDocusaurusContext
    ApiLinkComponent -- "Renders Docusaurus Link" --> DocusaurusLink
    
    subgraph "Link Generation Logic"
        IfNoVersioning["if (disableVersioning || isLast)"]
        ThenLinkToApi["/api/{to}"]
        ElseLinkToVersionedApi["/api/{version}/{to}"]
    end
    
    ApiLinkComponent --> IfNoVersioning
    IfNoVersioning -- "True" --> ThenLinkToApi
    IfNoVersioning -- "False" --> ElseLinkToVersionedApi
```

**`ApiLink` Component Logic**

The component receives a `to` prop, which is the API path (e.g., `class/Dataset`). It then uses Docusaurus hooks `useDocsVersion()` [website/src/components/ApiLink.jsx:3]() and `useDocusaurusContext()` [website/src/components/ApiLink.jsx:4]() to determine the current documentation version and site configuration.

*   If versioning is disabled or the current version is the "last" (stable) version, the link is generated as `/api/{to}` [website/src/components/ApiLink.jsx:10-11]().
*   Otherwise, if the version is "current" (development), it links to `/api/next/{to}`; for other versions, it links to `/api/{version}/{to}` [website/src/components/ApiLink.jsx:13]().

This ensures that API links always point to the correct version of the API documentation, whether viewing the latest development version or a specific historical release.

Sources: [website/src/components/ApiLink.jsx:1-17](), [docs/introduction/index.mdx:6](), [docs/introduction/07_saving_data.mdx:6]()

### Versioned Docs

The API documentation supports versioning, allowing users to view the API reference for different releases of Crawlee Python. This is handled by the `@apify/docusaurus-plugin-typedoc-api` plugin in conjunction with Docusaurus's built-in versioning capabilities.

The `ApiLink` component [website/src/components/ApiLink.jsx:1-17]() plays a crucial role in ensuring that cross-references within the documentation correctly point to the versioned API pages.

Sources: [website/src/components/ApiLink.jsx:1-17]()

## Sidebar Organization

The API documentation sidebar is organized according to a predefined category hierarchy:

```mermaid
graph TD
    SidebarRoot["API Sidebar Root"]
    
    subgraph "Group Categories"
        G1["Autoscaling"]
        G2["Browser management"]
        G3["Configuration"]
        G4["Crawlers"]
        G5["Crawling contexts"]
        G6["Errors"]
        G7["Event data"]
        G8["Event managers"]
        G9["Functions"]
        G10["HTTP clients"]
        G11["HTTP parsers"]
        G12["Request loaders"]
        G13["Session management"]
        G14["Statistics"]
        G15["Storage clients"]
        G16["Storage data"]
        G17["Storages"]
        G18["Other"]
    end
    
    SortLogic["groupSort function<br/>GROUP_ORDER array<br/>Custom sorting"]
    
    SidebarRoot --> SortLogic
    SortLogic --> G1
    SortLogic --> G2
    SortLogic --> G3
    SortLogic --> G4
    SortLogic --> G5
    SortLogic --> G6
    SortLogic --> G7
    SortLogic --> G8
    SortLogic --> G9
    SortLogic --> G10
    SortLogic --> G11
    SortLogic --> G12
    SortLogic --> G13
    SortLogic --> G14
    SortLogic --> G15
    SortLogic --> G16
    SortLogic --> G17
    SortLogic --> G18
```

**Sidebar Category Hierarchy**

The `GROUP_ORDER` array in [website/docusaurus.config.js:6-25]() defines the display order of API categories in the sidebar. The `groupSort` function uses this order to sort sidebar items, with any categories not in the predefined list sorted alphabetically at the end.

Python symbols can be assigned to these groups using the `@docs_group` decorator [src/crawlee/_utils/docs.py:31-47](). For example, a class `MyClass` could be decorated as `@docs_group('Crawlers')` to place it under the "Crawlers" category in the API documentation.

Sources: [website/docusaurus.config.js:6-32](), [website/docusaurus.config.js:119](), [src/crawlee/_utils/docs.py:1-47]()

## Build Process

The API documentation build follows this sequence:

| Step | Command/Process | Output |
|------|----------------|--------|
| 1. Pre-build | `build_api_reference.sh` | Executes module shortcuts generation |
| 2. Shortcuts generation | `python generate_module_shortcuts.py` | Creates `module_shortcuts.json` |
| 3. Docusaurus build | `docusaurus build` | Triggers plugin processing |
| 4. Plugin execution | `@apify/docusaurus-plugin-typedoc-api` | Extracts and processes Python APIs |
| 5. MDX processing | `@docusaurus/mdx-loader` | Converts to React components, including `roa-loader` for runnable blocks |
| 6. Static generation | Core Docusaurus | Generates HTML files |

The build command in [website/package.json:8]() shows the full build pipeline:

```bash
rimraf .docusaurus && cp ../CHANGELOG.md ../docs/changelog.md && node --max_old_space_size=16000 node_modules/@docusaurus/core/bin/docusaurus.mjs build
```

This command:
1. Cleans the `.docusaurus` cache directory
2. Copies the changelog into the docs
3. Allocates 16GB memory for the build process
4. Executes the Docusaurus build with all plugins

Sources: [website/package.json:8](), [website/build_api_reference.sh:1-4]()

## Integration Points

### Docusaurus Configuration

The API documentation integrates with the broader Docusaurus configuration through several mechanisms:

```mermaid
graph TB
    subgraph "Plugin System"
        PluginArray["plugins array"]
        TypeDocPlugin["@apify/docusaurus-plugin-typedoc-api"]
        ClientRedirects["@docusaurus/plugin-client-redirects"]
        GTM["docusaurus-gtm-plugin"]
        LLMsTxt["@signalwire/docusaurus-plugin-llms-txt"]
    end
    
    subgraph "Theme System"
        ThemeConfig["themeConfig"]
        NavbarConfig["navbar.items[]<br/>type: 'doc'<br/>label: 'API'<br/>to: '/api'"]
        AlgoliaConfig["algolia config<br/>indexName: 'crawlee_python'"]
        ColorMode["colorMode settings"]
    end
    
    subgraph "Documentation Routes"
        DocsRoute["/docs/*<br/>Guides and tutorials"]
        ExamplesRoute["/examples<br/>Code examples"]
        APIRoute["/api/*<br/>API reference"]
        ChangelogRoute["/changelog<br/>Version history"]
    end
    
    PluginArray --> TypeDocPlugin
    PluginArray --> ClientRedirects
    PluginArray --> GTM
    PluginArray --> LLMsTxt
    
    ThemeConfig --> NavbarConfig
    ThemeConfig --> AlgoliaConfig
    ThemeConfig --> ColorMode
    
    TypeDocPlugin --> APIRoute
    NavbarConfig --> APIRoute
    AlgoliaConfig --> APIRoute
```

**Docusaurus Integration Architecture**

The navbar configuration in [website/docusaurus.config.js:269-274]() creates a dedicated "API" navigation item:

```javascript
{
    to: '/api',
    label: 'API',
    position: 'left',
    activeBaseRegex: 'api/(?!.*/changelog)',
}
```

This navigation item links to the API documentation root and uses a regex pattern to determine active state, excluding changelog pages.

Sources: [website/docusaurus.config.js:108-126](), [website/docusaurus.config.js:269-274](), [website/docusaurus.config.js:371-384]()

### Search Integration

The Algolia search configuration includes API documentation in the searchable content:

- **App ID**: `5JC94MPMLY`
- **Index Name**: `crawlee_python`
- **Facet Filters**: Version-based filtering using `version:VERSION`

The search system indexes all API symbols (classes, functions, methods) along with their descriptions, making them discoverable through the documentation search bar.

Sources: [website/docusaurus.config.js:371-384]()

### Styling and Theme

API documentation pages receive custom styling through CSS rules targeting specific Docusaurus and TypeDoc class names:

| CSS Class Pattern | Purpose |
|------------------|---------|
| `.plugin-typedoc-api` | Root selector for API pages |
| `.tsd-kind-icon` | Icons indicating symbol types (class, function, etc.) |
| `.tsd-parameters` | Parameter documentation styling |
| `.tsd-returns-title` | Return value documentation |
| `.apiItemContainer` | Container for individual API items |

The theme configuration in [website/src/css/custom.css]() includes over 900 lines of custom styles that ensure API documentation matches the overall site design, including dark mode support. The `DocItemContent` component [website/src/theme/DocItem/Content/index.js:25-35]() also includes a `LLMButtons` component [website/src/theme/DocItem/Content/index.js:30]() which has its own styling [website/src/components/LLMButtons.module.css:1-150]().

Sources: [website/src/css/custom.css:332-522](), [website/src/theme/DocItem/Content/index.js:1-35](), [website/src/components/LLMButtons.module.css:1-150](), [website/src/theme/DocItem/Content/styles.module.css:1-22]()

## Dependencies

The API documentation system relies on the following key dependencies:

| Package | Version | Role |
|---------|---------|------|
| `@apify/docusaurus-plugin-typedoc-api` | ^5.1.0 | Core API documentation plugin with Python support |
| `@docusaurus/core` | ^3.9.2 | Docusaurus framework |
| `@docusaurus/mdx-loader` | ^3.9.2 | MDX processing for documentation |
| `@docusaurus/preset-classic` | ^3.9.2 | Standard documentation features |
| `typedoc` | ^0.26.11 | TypeScript documentation tool (dependency of plugin) |
| `marked` | ^9.1.6 | Markdown parsing library |
| `cheerio` | ^1.2.0 | HTML parsing for documentation processing |
| `loader-utils` | ^2.0.4 | Webpack loader utilities, used by `roa-loader` |

Sources: [website/package.json:23-30](), [website/yarn.lock:217-242](), [website/roa-loader/index.js:4]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [src/crawlee/__init__.py](src/crawlee/__init__.py)
- [src/crawlee/_types.py](src/crawlee/_types.py)
- [src/crawlee/browsers/_browser_pool.py](src/crawlee/browsers/_browser_pool.py)
- [src/crawlee/browsers/_playwright_browser_controller.py](src/crawlee/browsers/_playwright_browser_controller.py)
- [src/crawlee/browsers/_playwright_browser_plugin.py](src/crawlee/browsers/_playwright_browser_plugin.py)
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py](src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py)
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py](src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py)
- [src/crawlee/crawlers/_basic/_basic_crawler.py](src/crawlee/crawlers/_basic/_basic_crawler.py)
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py](src/crawlee/crawlers/_playwright/_playwright_crawler.py)
- [src/crawlee/fingerprint_suite/_consts.py](src/crawlee/fingerprint_suite/_consts.py)
- [src/crawlee/fingerprint_suite/_header_generator.py](src/crawlee/fingerprint_suite/_header_generator.py)
- [src/crawlee/storages/_dataset.py](src/crawlee/storages/_dataset.py)
- [src/crawlee/storages/_key_value_store.py](src/crawlee/storages/_key_value_store.py)
- [src/crawlee/storages/_request_queue.py](src/crawlee/storages/_request_queue.py)
- [tests/unit/browsers/test_browser_pool.py](tests/unit/browsers/test_browser_pool.py)
- [tests/unit/browsers/test_playwright_browser_controller.py](tests/unit/browsers/test_playwright_browser_controller.py)
- [tests/unit/browsers/test_playwright_browser_plugin.py](tests/unit/browsers/test_playwright_browser_plugin.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py](tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py)
- [tests/unit/crawlers/_basic/test_basic_crawler.py](tests/unit/crawlers/_basic/test_basic_crawler.py)
- [tests/unit/crawlers/_http/test_http_crawler.py](tests/unit/crawlers/_http/test_http_crawler.py)
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py](tests/unit/crawlers/_playwright/test_playwright_crawler.py)
- [tests/unit/fingerprint_suite/test_header_generator.py](tests/unit/fingerprint_suite/test_header_generator.py)
- [tests/unit/storage_clients/_memory/test_memory_kvs_client.py](tests/unit/storage_clients/_memory/test_memory_kvs_client.py)
- [tests/unit/storages/test_dataset.py](tests/unit/storages/test_dataset.py)
- [tests/unit/storages/test_key_value_store.py](tests/unit/storages/test_key_value_store.py)
- [tests/unit/storages/test_request_queue.py](tests/unit/storages/test_request_queue.py)
- [uv.lock](uv.lock)

</details>



This page defines key terms, jargon, abbreviations, and domain-specific concepts used within the Crawlee Python codebase. It aims to provide a clear understanding of these terms, often with references to their implementation in the code.

## Service Locator

The `service_locator` is a design pattern used in Crawlee to centralize access to core services and configurations. It allows different parts of the application to retrieve instances of services like `Configuration`, `EventManager`, and `StorageClient` without needing to explicitly pass them around. This promotes loose coupling and simplifies dependency management.

The `service_locator` module provides global access points for these services. For example, `service_locator.configuration` provides the current `Configuration` instance.

```python
# Accessing the global configuration via service_locator
from crawlee import service_locator
config = service_locator.configuration
```
Sources:
- [src/crawlee/_service_locator.py]():
- [tests/unit/conftest.py:71-73]()

## Forefront

In the context of `RequestQueue`, "forefront" refers to adding requests to the beginning of the queue, giving them higher priority for processing. When `add_requests` is called with `forefront=True`, the new requests are inserted before any existing pending requests.

This is particularly useful for prioritizing certain URLs or for re-enqueuing failed requests to be processed sooner.

```python
# Adding requests to the forefront of the RequestQueue
await rq.add_requests(
    [
        'https://example.com/priority1',
        'https://example.com/priority2',
        'https://example.com/priority3',
    ],
    forefront=True,
)
```
Sources:
- [tests/unit/storages/test_request_queue.py:202-214]()
- [src/crawlee/storages/_request_queue.py]():

## Alias Storage

Alias storage refers to the ability to open a storage (like `RequestQueue`, `Dataset`, or `KeyValueStore`) using an alias name. This allows for more human-readable and flexible naming conventions for storage instances, which can then be resolved to their actual IDs.

When a storage is opened with an alias, the system first checks if an existing storage with that alias exists. If not, a new storage is created and the alias is associated with it.

Sources:
- [tests/unit/storages/test_request_queue.py:79-83]()

## RecoverableState

The term `RecoverableState` is not explicitly defined as a class or a distinct concept in the provided code snippets. However, the behavior described in `test_crawler_is_usable_after_a_failed_run_setup` and `test_failed_run_keeps_pending_requests_for_the_retry` suggests that crawlers in Crawlee are designed to maintain a recoverable state. This means that if a crawl fails due to an error (e.g., a queue being unavailable), the crawler instance remains usable, and pending requests are preserved, allowing the user to retry the crawl after addressing the issue.

This is crucial for robustness, as it prevents data loss and allows for graceful recovery from transient errors.

```python
# Example demonstrating recoverable state after a failed run setup
async def test_crawler_is_usable_after_a_failed_run_setup(monkeypatch: pytest.MonkeyPatch) -> None:
    queue = await RequestQueue.open()
    crawler = BasicCrawler(request_manager=queue)
    handled_urls = []

    @crawler.router.default_handler
    async def handler(context: BasicCrawlingContext) -> None:
        handled_urls.append(context.request.url)

    with monkeypatch.context() as monkey:
        monkey.setattr(queue, 'add_requests', AsyncMock(side_effect=RuntimeError('Queue unavailable')))
        with pytest.raises(RuntimeError, match='Queue unavailable'):
            await crawler.run(['https://a.placeholder.com'])

    # The crawler is still usable and can be run again
    await crawler.run(['https://a.placeholder.com'])
    assert handled_urls == ['https://a.placeholder.com']
```
Sources:
- [tests/unit/crawlers/_basic/test_basic_crawler.py:108-125]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:128-147]()

## Context Pipeline

The `ContextPipeline` is a core architectural pattern in Crawlee, particularly within crawler implementations like `BasicCrawler` and `AbstractHttpCrawler`. It defines a sequence of asynchronous functions (composers) that process a `CrawlingContext` object. Each composer in the pipeline receives the context from the previous one, performs its logic, and then yields the (potentially modified) context to the next composer. This allows for modular and extensible processing of requests.

The pipeline ensures that various stages of request handling, such as pre-navigation hooks, HTTP requests, post-navigation hooks, and response parsing, are executed in a defined order.

```python
# Example of creating a ContextPipeline for an HTTP crawler
def _create_static_content_crawler_pipeline(self) -> ContextPipeline[ParsedHttpCrawlingContext[TParseResult]]:
    """Create static content crawler context pipeline with expected pipeline steps."""
    return (
        ContextPipeline()
        .compose(self._manage_shared_navigation_timeout)
        .compose(self._execute_pre_navigation_hooks)
        .compose(self._make_http_request)
        .compose(self._execute_post_navigation_hooks)
        .compose(self._handle_status_code_response)
        .compose(self._parse_http_response)
        .compose(self._handle_blocked_request_by_content)
    )
```

### Context Pipeline Flow

The following diagram illustrates the general flow of a `ContextPipeline` within a crawler.

```mermaid
graph TD
    A[Start Request Processing] --> B{ContextPipeline.compose(composer1)};
    B --> C{ContextPipeline.compose(composer2)};
    C --> D{...};
    D --> E{ContextPipeline.compose(composerN)};
    E --> F[Request Handler Execution];
    F --> G[End Request Processing];

    subgraph Composer 1
        C1_IN[Input Context] --> C1_LOGIC[Process Context];
        C1_LOGIC --> C1_OUT[Output Context];
    end

    subgraph Composer 2
        C2_IN[Input Context] --> C2_LOGIC[Process Context];
        C2_LOGIC --> C2_OUT[Output Context];
    end

    subgraph Composer N
        CN_IN[Input Context] --> CN_LOGIC[Process Context];
        CN_LOGIC --> CN_OUT[Output Context];
    end

    B -- Passes Context --> C1_IN;
    C1_OUT -- Passes Context --> C;
    C -- Passes Context --> C2_IN;
    C2_OUT -- Passes Context --> D;
    E -- Passes Context --> CN_IN;
    CN_OUT -- Passes Context --> F;
```
Sources:
- [src/crawlee/crawlers/_basic/_basic_crawler.py:76]()
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:118-129]()

## Rendering Type Predictor

The `RenderingTypePredictor` is a component used by the `AdaptivePlaywrightCrawler` to determine whether a given web page requires a full browser (client-side rendering) or can be efficiently processed using a static HTTP client (server-side rendering). This prediction helps optimize crawling performance and resource usage.

The `predict` method of the `RenderingTypePredictor` takes a `Request` object and returns a `RenderingTypePrediction`, which includes the predicted `RenderingType` (e.g., 'static', 'client only') and a confidence score. The `store_result` method allows the predictor to learn from actual rendering outcomes.

```python
# Example of a simple RenderingTypePredictor implementation
class _SimpleRenderingTypePredictor(RenderingTypePredictor):
    def __init__(
        self,
        rendering_types: Iterator[RenderingType] | None = None,
        detection_probability_recommendation: Iterator[float] | None = None,
    ) -> None:
        super().__init__()
        default_rendering_types: list[RenderingType] = ['static']
        self._rendering_types = rendering_types or cycle(default_rendering_types)
        self._detection_probability_recommendation = detection_probability_recommendation or cycle([1])
        self._predictions = dict[str, RenderingTypePrediction]()

    @override
    def predict(self, request: Request) -> RenderingTypePrediction:
        if request.url not in self._predictions:
            self._predictions[request.url] = RenderingTypePrediction(
                next(self._rendering_types), next(self._detection_probability_recommendation)
            )
        return self._predictions[request.url]

    @override
    def store_result(self, request: Request, rendering_type: RenderingType) -> None:
        pass
```

### Adaptive Playwright Crawler with Rendering Type Predictor

The following diagram illustrates how the `AdaptivePlaywrightCrawler` uses the `RenderingTypePredictor` to decide the crawling strategy.

```mermaid
graph TD
    A[Request Enqueued] --> B{AdaptivePlaywrightCrawler};
    B --> C{RenderingTypePredictor.predict(Request)};
    C -- "Prediction: 'static'" --> D[HttpCrawler (Static)];
    C -- "Prediction: 'client only'" --> E[PlaywrightCrawler (Browser)];
    D --> F[Process Request (Static)];
    E --> G[Process Request (Browser)];
    F --> H[Store Result];
    G --> H;
    H --> I[RenderingTypePredictor.store_result(Request, ActualType)];
    I --> J[Request Handled];
```
Sources:
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawler.py:28]()
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:86-117]()

## ConcurrencySettings

`ConcurrencySettings` is a configuration class that defines parameters for controlling the parallel execution of tasks within an `AutoscaledPool`. It allows users to specify the minimum, maximum, and desired number of concurrent tasks, as well as a limit on tasks per minute. These settings are crucial for managing resource consumption and optimizing crawling speed.

```python
# ConcurrencySettings class definition
@docs_group('Configuration')
class ConcurrencySettings:
    """Concurrency settings for AutoscaledPool."""

    def __init__(
        self,
        min_concurrency: int = 1,
        max_concurrency: int = 100,
        max_tasks_per_minute: float = float('inf'),
        desired_concurrency: int = 10,
    ) -> None:
        # ... validation and assignment ...
```
Sources:
- [src/crawlee/_types.py:103-143]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:24]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:15]()

## RequestTransformAction

`RequestTransformAction` is a literal type that defines possible actions when transforming a `RequestOptions` object. It can be either `'skip'` to indicate that the request should be skipped, or `'unchanged'` to indicate that the request should proceed without further modification. This is used in functions like `transform_request_function` within `enqueue_links` to control which requests are added to the queue.

```python
# Definition of RequestTransformAction
RequestTransformAction = Literal['skip', 'unchanged']
```
Sources:
- [src/crawlee/_types.py:43]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:21]()

## HttpHeaders

`HttpHeaders` is a Pydantic `RootModel` that represents HTTP headers as a dictionary-like object. It ensures that header keys are normalized (converted to lowercase and stripped of whitespace) and provides an immutable interface. This standardization helps prevent issues with case-insensitivity in HTTP headers.

```python
# HttpHeaders class definition
@docs_group('Other')
class HttpHeaders(RootModel, Mapping[str, str]):
    """A dictionary-like object representing HTTP headers."""

    model_config = ConfigDict(validate_by_name=True, validate_by_alias=True)

    if TYPE_CHECKING:
        root: dict[str, str] = {}
    else:
        root: Annotated[
            dict[str, str],
            PlainValidator(_normalize_headers),
            Field(default_factory=dict),
        ]
    # ... methods for item access, iteration, and immutability ...
```
Sources:
- [src/crawlee/_types.py:61-100]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:16]()

## SkippedReason

`SkippedReason` is a literal type that provides specific reasons why a request might be skipped during crawling. Currently, the only defined reason is `'robots_txt'`, indicating that a request was skipped because it was disallowed by the `robots.txt` file. This helps in debugging and understanding why certain URLs are not processed.

```python
# Definition of SkippedReason
SkippedReason = Literal['robots_txt']
```
Sources:
- [src/crawlee/_types.py:48]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:21]()

## LogLevel

`LogLevel` is a literal type representing the standard logging levels: `'DEBUG'`, `'INFO'`, `'WARNING'`, `'ERROR'`, and `'CRITICAL'`. This type is used throughout Crawlee for configuring and managing logging verbosity.

```python
# Definition of LogLevel
LogLevel = Literal['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
```
Sources:
- [src/crawlee/_types.py:50]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:41]()

## JsonSerializable

`JsonSerializable` is a type alias that defines data structures that can be serialized to JSON. It includes mappings (dictionaries), sequences (lists, tuples), strings, integers, floats, booleans, and `None`. This type is used to ensure that data pushed to datasets or stored in key-value stores is compatible with JSON serialization.

```python
# Definition of JsonSerializable
if TYPE_CHECKING:
    JsonSerializable = Mapping[str, 'JsonSerializable'] | Sequence['JsonSerializable'] | str | int | float | bool | None
else:
    from pydantic import JsonValue as JsonSerializable
```
Sources:
- [src/crawlee/_types.py:30-33]()
- [CHANGELOG.md:37]()

## HttpClient

The `HttpClient` is an interface (`Protocol`) that defines the contract for HTTP client implementations within Crawlee. It specifies methods like `send_request` for making HTTP requests. Crawlee provides several concrete implementations, such as `ImpitHttpClient`, `HttpxHttpClient`, and `CurlImpersonateHttpClient`, each offering different capabilities and performance characteristics.

This abstraction allows crawlers to be decoupled from specific HTTP client libraries, making it easy to swap them out or add new ones.

```python
# HttpClient interface (simplified)
class HttpClient(Protocol):
    async def send_request(self, request: Request, session: Session | None = None) -> HttpResponse:
        ...
```
Sources:
- [src/crawlee/crawlers/_basic/_basic_crawler.py:98]()
- [src/crawlee/http_clients/_base.py]():
- [tests/unit/conftest.py:33]()

## RequestQueue

`RequestQueue` is a storage abstraction responsible for managing requests to be processed by a crawler. It stores `Request` objects, tracks their state (pending, handled), and ensures that each unique request is processed only once. It supports adding single requests or batches, and can prioritize requests by adding them to the `forefront`.

`RequestQueue` instances can be opened by name, ID, or alias, and their metadata (like `pending_request_count`, `handled_request_count`) can be retrieved.

```python
# Opening a RequestQueue
queue = await RequestQueue.open()
await queue.add_requests(['https://a.placeholder.com', 'https://b.placeholder.com'])
```
Sources:
- [src/crawlee/storages/_request_queue.py]():
- [tests/unit/crawlers/_basic/test_basic_crawler.py:57-58]()
- [tests/unit/storages/test_request_queue.py:28]()

## Dataset

`Dataset` is a storage abstraction for storing structured data extracted by crawlers. It acts as a collection of records, typically JSON objects, that can be pushed by handlers and later retrieved. Datasets are designed for storing the final output of a crawl.

```python
# Pushing data to a Dataset
await context.push_data({'url': context.request.url, 'title': await context.page.title()})
```
Sources:
- [src/crawlee/storages/_dataset.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:102]()

## KeyValueStore

`KeyValueStore` is a storage abstraction for storing arbitrary key-value pairs. It's suitable for storing configuration, state, or small files that don't fit the structured nature of a `Dataset`. It supports storing and retrieving values by a string key.

```python
# Opening a KeyValueStore
kvs = await KeyValueStore.open()
```
Sources:
- [src/crawlee/storages/_key_value_store.py]():
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:80]()
- [tests/unit/conftest.py:80]()

## BrowserPool

`BrowserPool` is a resource manager for browser instances (e.g., Playwright browsers). It manages the lifecycle of browsers, including launching, closing, and providing pages for crawling. It helps optimize resource usage by reusing browser instances and handling their retirement.

```python
# Initializing PlaywrightCrawler with a BrowserPool
crawler = PlaywrightCrawler(browser_pool=my_browser_pool)
```
Sources:
- [src/crawlee/browsers/_browser_pool.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:72]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:24]()

## PlaywrightBrowserController

`PlaywrightBrowserController` is a component within the `BrowserPool` responsible for managing a single Playwright browser instance. It handles tasks like launching the browser, creating new pages (contexts), and ensuring the browser operates within defined limits (e.g., page limits).

Sources:
- [src/crawlee/browsers/_playwright_browser_controller.py]():

## PlaywrightBrowserPlugin

`PlaywrightBrowserPlugin` is a plugin for the `BrowserPool` that specifically integrates with Playwright. It provides the logic for launching Playwright browsers and interacting with their API.

Sources:
- [src/crawlee/browsers/_playwright_browser_plugin.py]():
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:24]()

## FingerprintGenerator

`FingerprintGenerator` is an interface for generating browser fingerprints. These fingerprints are used to make browser requests appear more natural and avoid detection by anti-bot systems. Implementations like `DefaultFingerprintGenerator` leverage libraries like `browserforge` to create realistic browser profiles.

```python
# Using a DefaultFingerprintGenerator
fingerprint_generator: FingerprintGenerator | Literal['default'] | None = 'default'
```
Sources:
- [src/crawlee/fingerprint_suite/_header_generator.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:122]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:31-32]()

## HeaderGeneratorOptions

`HeaderGeneratorOptions` is a dictionary-like type that specifies options for generating HTTP headers, often in conjunction with a `FingerprintGenerator`. These options can influence aspects like the browser type, operating system, and other characteristics that are part of a browser's fingerprint.

Sources:
- [src/crawlee/fingerprint_suite/_header_generator.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:25]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:33]()

## BROWSER_TYPE_HEADER_KEYWORD

`BROWSER_TYPE_HEADER_KEYWORD` is a constant used internally within the fingerprinting system to identify the browser type when generating headers. It helps in mapping internal browser representations to external header values.

Sources:
- [src/crawlee/fingerprint_suite/_consts.py]():
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:37]()

## AutoscaledPool

`AutoscaledPool` is a component responsible for dynamically adjusting the concurrency of tasks based on system resources and predefined settings. It monitors the system status (CPU, memory, event loop lag) and scales the number of concurrently running tasks up or down to optimize performance and prevent resource exhaustion.

Sources:
- [src/crawlee/_autoscaling.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:28]()

## Snapshotter

`Snapshotter` is a utility used by the `AutoscaledPool` to periodically capture snapshots of the system's status. These snapshots include metrics like CPU usage, memory consumption, and event loop delay, which are then used by the `AutoscaledPool` to make scaling decisions.

Sources:
- [src/crawlee/_autoscaling.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:28]()

## SystemStatus

`SystemStatus` represents the current state of the system's resources, as reported by the `Snapshotter`. It encapsulates metrics such as CPU and memory usage, and event loop lag, which are critical for the `AutoscaledPool` to determine if the system is overloaded or underutilized.

Sources:
- [src/crawlee/_autoscaling.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:28]()

## EventManager

`EventManager` is an interface for managing events within Crawlee. It allows components to emit events and other components to subscribe to and react to these events. This provides a flexible way for different parts of the system to communicate and for users to hook into various stages of the crawling process. `LocalEventManager` is a concrete implementation for in-process event handling.

Sources:
- [src/crawlee/events/_types.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:124]()

## RecurringTask

`RecurringTask` is a utility for scheduling and executing asynchronous tasks at regular intervals. It's used for periodic operations like taking system snapshots for autoscaling or performing maintenance tasks.

Sources:
- [src/crawlee/_utils/recurring_task.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:50]()

## ThrottlingRequestManager

`ThrottlingRequestManager` is a specialized `RequestManager` that incorporates throttling logic. It manages the rate at which requests are processed, often to avoid overwhelming target servers or to comply with rate limits. It can defer requests that receive rate-limiting responses (e.g., HTTP 429) and apply per-domain backoff strategies.

```python
# ThrottlingRequestManager in BasicCrawler
from crawlee.request_loaders import ThrottlingRequestManager
# ...
crawler = BasicCrawler(request_manager=ThrottlingRequestManager(...))
```
Sources:
- [src/crawlee/request_loaders/_throttling_request_manager.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:71]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:40]()
- [CHANGELOG.md:41]()

## RequestManagerTandem

`RequestManagerTandem` is a request manager that combines multiple request sources, such as a `RequestList` and a `RequestQueue`, allowing a crawler to draw requests from both. This is useful for scenarios where initial requests come from a static list, and subsequent requests are discovered and added to a queue.

Sources:
- [src/crawlee/request_loaders/_request_manager_tandem.py]():
- [tests/unit/crawlers/_basic/test_basic_crawler.py:40]()

## RequestList

`RequestList` is a simple request loader that holds a static list of requests. It's typically used for the initial set of URLs a crawler needs to process.

Sources:
- [src/crawlee/request_loaders/_request_list.py]():
- [tests/unit/crawlers/_basic/test_basic_crawler.py:40]()

## SitemapRequestLoader

`SitemapRequestLoader` is a request loader specifically designed to parse and load URLs from sitemap files (XML sitemaps). It can handle large sitemaps and automatically extract URLs for crawling.

Sources:
- [src/crawlee/request_loaders/_sitemap_request_loader.py]():

## SessionPool

`SessionPool` manages a pool of `Session` objects. Each `Session` can represent a unique browsing context, including cookies, headers, and potentially a proxy. The `SessionPool` handles session rotation, error tracking for sessions, and ensures that sessions are reused efficiently or retired when they become problematic.

```python
# Initializing BasicCrawler with a SessionPool
crawler = BasicCrawler(session_pool=my_session_pool)
```
Sources:
- [src/crawlee/sessions/_session_pool.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:132]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:41]()

## Session

A `Session` object represents a single, persistent browsing session. It typically includes cookies, headers, and potentially a proxy configuration. Sessions are used to maintain state across multiple requests to the same domain, mimicking a real user's browsing experience.

Sources:
- [src/crawlee/sessions/_session.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:99]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:41]()

## ProxyConfiguration

`ProxyConfiguration` defines the settings for using proxies in a crawler. It can include a list of proxy URLs, authentication credentials, and rules for proxy rotation. This component is essential for anonymous crawling and bypassing IP-based rate limits.

Sources:
- [src/crawlee/proxy_configuration/_proxy_configuration.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:135]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:40]()

## ProxyInfo

`ProxyInfo` is a data structure that holds detailed information about a single proxy, including its URL, scheme, hostname, port, username, and password. It's used by `ProxyConfiguration` to manage individual proxy settings.

```python
# Example of ProxyInfo
def _proxy_info(port: int) -> ProxyInfo:
    username = 'user'
    password = 'pass'
    return ProxyInfo(
        url=f'http://{username}:{password}@127.0.0.1:{port}',
        scheme='http',
        hostname='127.0.0.1',
        port=port,
        username=username,
        password=password,
    )
```
Sources:
- [src/crawlee/proxy_configuration/_proxy_info.py]():
- [src/crawlee/_types.py:25]()
- [tests/unit/conftest.py:132-144]()

## Statistics

`Statistics` is a component that collects and manages various metrics related to the crawling process. This includes counts of processed requests, failed requests, data items pushed, and other performance indicators. It provides insights into the crawler's operation and can be used for monitoring and debugging.

Sources:
- [src/crawlee/statistics/_statistics.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:73]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:42]()

## StatisticsState

`StatisticsState` is a data structure that holds the current state of the statistics collected by the `Statistics` component. It's often passed around within the crawling context to allow various parts of the crawler to update and access these metrics.

Sources:
- [src/crawlee/statistics/_statistics_state.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:107]()
- [src/crawlee/_types.py:107]()

## FinalStatistics

`FinalStatistics` represents the complete set of statistics collected after a crawl has finished. It provides a summary of the entire crawling operation, including total requests, successful requests, errors, and data output.

Sources:
- [src/crawlee/statistics/_statistics.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:102]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:42]()

## ErrorSnapshotter

`ErrorSnapshotter` is a utility for capturing and storing details about errors that occur during a crawl. It helps in debugging by providing a snapshot of the error context, including the request that failed, the error message, and the stack trace.

Sources:
- [src/crawlee/statistics/_error_snapshotter.py]():
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:43]()

## Glob

`Glob` is a utility for pattern matching, often used for filtering URLs or file paths. It supports wildcard characters (like `*` and `?`) to define flexible matching rules.

Sources:
- [src/crawlee/_utils/glob.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:27]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:24]()

## RobotsTxtFile

`RobotsTxtFile` is a utility for parsing and interpreting `robots.txt` files. It allows crawlers to respect website crawling policies by checking if a given URL is allowed or disallowed before attempting to fetch it.

Sources:
- [src/crawlee/_utils/robots.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:51]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:28]()

## ImpitHttpClient

`ImpitHttpClient` is a concrete implementation of the `HttpClient` interface, built on top of the `impit` library. It provides basic HTTP request capabilities for crawlers that don't require advanced browser automation.

Sources:
- [src/crawlee/http_clients/_impit_http_client.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:69]()
- [tests/unit/conftest.py:21]()

## HttpxHttpClient

`HttpxHttpClient` is another concrete implementation of the `HttpClient` interface, using the `httpx` library. It offers modern HTTP/2 and HTTP/3 support, and can be configured with various features like retries and timeouts.

Sources:
- [src/crawlee/http_clients/_httpx_http_client.py]():
- [tests/unit/conftest.py:21]()

## CurlImpersonateHttpClient

`CurlImpersonateHttpClient` is an `HttpClient` implementation that uses `curl-cffi` to impersonate real browsers. This is particularly useful for bypassing advanced anti-bot measures that detect automated requests.

Sources:
- [src/crawlee/http_clients/_curl_impersonate_http_client.py]():
- [tests/unit/conftest.py:21]()

## RequestState

`RequestState` is an enum or literal type that represents the current state of a `Request` object within the crawling pipeline. This can include states like `PENDING`, `PROCESSED`, `FAILED`, etc. It helps in tracking the lifecycle of requests.

Sources:
- [src/crawlee/_request.py:30]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:30]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:26]()

## BasicCrawlingContext

`BasicCrawlingContext` is the base class for all crawling contexts. It provides common functionalities and data accessible to request handlers and hooks, such as the current `Request` object, logging utilities, and methods for pushing data or enqueuing new requests.

Sources:
- [src/crawlee/_types.py:34]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:33]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:26]()

## PlaywrightCrawlingContext

`PlaywrightCrawlingContext` extends `BasicCrawlingContext` with Playwright-specific functionalities. It provides access to the Playwright `Page` object, allowing handlers to interact with the browser, execute JavaScript, and extract data from dynamically rendered content.

Sources:
- [src/crawlee/crawlers/_playwright/_playwright_crawling_context.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:111]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:28-29]()

## AdaptivePlaywrightCrawlingContext

`AdaptivePlaywrightCrawlingContext` is a specialized crawling context used by the `AdaptivePlaywrightCrawler`. It dynamically adapts its behavior based on the predicted rendering type of the page, providing either static content parsing or full browser interaction as needed.

Sources:
- [src/crawlee/crawlers/_adaptive_playwright/_adaptive_playwright_crawling_context.py]():
- [tests/unit/crawlers/_adaptive_playwright/test_adaptive_playwright_crawler.py:21-22]()

## PlaywrightPreNavCrawlingContext

`PlaywrightPreNavCrawlingContext` is a specific type of context available during pre-navigation hooks in `PlaywrightCrawler`. It provides access to the `Request` object and other relevant information before the browser navigates to the URL.

Sources:
- [src/crawlee/crawlers/_playwright/_playwright_pre_nav_crawling_context.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:109]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:60-61]()

## PlaywrightPostNavCrawlingContext

`PlaywrightPostNavCrawlingContext` is a specific type of context available during post-navigation hooks in `PlaywrightCrawler`. It provides access to the `Request` object, the Playwright `Page` object, and the `Response` object after the browser has successfully navigated to the URL.

Sources:
- [src/crawlee/crawlers/_playwright/_playwright_post_nav_crawling_context.py]():
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:110]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:60-61]()

## HttpCrawlingContext

`HttpCrawlingContext` is a context class used by HTTP-based crawlers (e.g., `HttpCrawler`, `BeautifulSoupCrawler`). It extends `BasicCrawlingContext` with HTTP-specific information, such as the `HttpResponse` object, allowing handlers to access the raw response content and headers.

Sources:
- [src/crawlee/crawlers/_abstract_http/_http_crawling_context.py]():
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:33]()

## ParsedHttpCrawlingContext

`ParsedHttpCrawlingContext` is a specialized `HttpCrawlingContext` that includes a parsed representation of the HTTP response (e.g., a BeautifulSoup object or a Parsel Selector). This context is provided to handlers in crawlers that automatically parse the response content.

Sources:
- [src/crawlee/crawlers/_abstract_http/_http_crawling_context.py]():
- [src/crawlee/crawlers/_abstract_http/_abstract_http_crawler.py:33]()

## Router

The `Router` component is responsible for dispatching incoming requests to the appropriate request handler based on predefined rules (e.g., URL patterns, labels). It allows crawlers to define different processing logic for different types of requests.

```python
# Defining a default handler for a crawler's router
@crawler.router.default_handler
async def request_handler(context: PlaywrightCrawlingContext) -> None:
    # ...
```
Sources:
- [src/crawlee/router.py]():
- [src/crawlee/crawlers/_basic/_basic_crawler.py:71]()
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:77]()

## RequestHandlerRunResult

`RequestHandlerRunResult` is a type that represents the outcome of a request handler's execution. It can indicate whether the request was successfully processed, skipped, or resulted in an error, and may include additional data or instructions for the crawler.

Sources:
- [src/crawlee/_types.py:42]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:42]()

## DeferredCleanupCallback

`DeferredCleanupCallback` is an asynchronous callback function that is scheduled to be executed after a request has been fully processed, including any error handling. This is useful for ensuring that resources are properly released or cleanup operations are performed regardless of whether the request succeeded or failed.

```python
# Definition of DeferredCleanupCallback
DeferredCleanupCallback = Callable[[], 'Awaitable[Any]']
"""An async callback to be called after request processing completes (including error handlers)."""
```
Sources:
- [src/crawlee/_types.py:40-41]()

## EnqueueStrategy

`EnqueueStrategy` is a literal type that defines different strategies for enqueuing links. It controls which extracted URLs are added to the `RequestQueue` based on their relationship to the current page's domain or hostname. Options include `'all'`, `'same-domain'`, and `'same-hostname'`.

```python
# Definition of EnqueueStrategy
EnqueueStrategy = Literal['all', 'same-domain', 'same-hostname']
"""Enqueue strategy to be used for determining which links to extract and enqueue."""
```
Sources:
- [src/crawlee/_types.py:45-46]()
- [src/crawlee/_types.py:155-166]()

## EnqueueLinksKwargs

`EnqueueLinksKwargs` is a `TypedDict` that specifies the keyword arguments for the `enqueue_links` methods available in crawling contexts. These arguments allow fine-grained control over how links are extracted and enqueued, including limits, base URLs, and the `EnqueueStrategy`.

```python
# Definition of EnqueueLinksKwargs
class EnqueueLinksKwargs(TypedDict):
    """Keyword arguments for the `enqueue_links` methods."""

    limit: NotRequired[int]
    """Maximum number of requests to be enqueued."""

    base_url: NotRequired[str]
    """Base URL to be used for relative URLs."""

    strategy: NotRequired[EnqueueStrategy]
    """Enqueue strategy that determines which URLs are enqueued based on their relation to the page the crawler
    is currently on.
    """
```
Sources:
- [src/crawlee/_types.py:145-166]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:34]()
- [tests/unit/crawlers/_basic/test_basic_crawler.py:26]()