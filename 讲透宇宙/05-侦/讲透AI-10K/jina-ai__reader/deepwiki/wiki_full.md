# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [architecture.md](architecture.md)
- [package.json](package.json)

</details>



The Jina Reader project provides a robust, scalable system designed to convert the World Wide Web into a format that Large Language Models (LLMs) can easily digest. It bridges the gap between raw web content (HTML, JS, CSS, PDFs) and clean, structured, LLM-friendly Markdown.

## Core Services

The project is structured around two primary public-facing services:

1.  **Reader (`r.jina.ai`)**: Converts a single URL into Markdown. It handles browser rendering, JavaScript execution, and content extraction to ensure the most relevant text is preserved while noise (ads, navbars) is removed [README.md:8-9](), [README.md:40-43]().
2.  **Search (`s.jina.ai`)**: Orchestrates a web search for a given query, fetches the top results, and processes each through the Reader pipeline. This allows LLMs to access real-time world knowledge [README.md:10-10](), [README.md:47-52]().

## System Architecture

The codebase is built on a layered architecture using a dependency injection (DI) pattern powered by `tsyringe` and `civkit` [package.json:39-39](), [package.json:61-61](). It is designed to run as multiple specialized stand-alone servers, often deployed as Docker images on serverless platforms like GCP Cloud Run [architecture.md:78-83]().

### High-Level Service Mapping
This diagram shows how the external service names map to internal entrypoint files and their respective Koa server classes.

Internal Service Mapping
```mermaid
graph TD
    subgraph "External Access"
        R["r.jina.ai"]
        S["s.jina.ai"]
        SERP["SERP API"]
    end

    subgraph "Code Entity Space (Entrypoints)"
        CrawlServer["CrawlStandAloneServer"]
        SearchServer["SearchStandAloneServer"]
        SerpServer["SERPStandAloneServer"]
        
        C_File["build/stand-alone/crawl.js"]
        S_File["build/stand-alone/search.js"]
        P_File["build/stand-alone/serp.js"]
    end

    R --> CrawlServer
    S --> SearchServer
    SERP --> SerpServer

    CrawlServer --- C_File
    SearchServer --- S_File
    SerpServer --- P_File
```
Sources: [package.json:12-13](), [package.json:26-31](), [CLAUDE.md:27-30]()

### Request Lifecycle Overview
When a request enters the system, it is routed through a series of orchestrators that select the best engine (e.g., Puppeteer for SPAs or Curl for static pages) and formatting pipeline.

Request Processing Flow
```mermaid
graph LR
    subgraph "Input Layer"
        Req["HTTP Request"]
    end

    subgraph "Orchestration Layer"
        CH["CrawlerHost"]
        SH["SearcherHost"]
    end

    subgraph "Execution Engines"
        PC["PuppeteerControl"]
        CC["CurlControl"]
        LLM["LLMManager"]
    end

    subgraph "Output Formatting"
        SF["SnapshotFormatter"]
        MS["MarkifyService"]
    end

    Req --> CH
    Req --> SH
    SH --> CH
    CH --> PC
    CH --> CC
    CH --> SF
    SF --> MS
    SF --> LLM
```
Sources: [README.md:52-52](), [architecture.md:32-46](), [architecture.md:47-60](), [CLAUDE.md:84-88]()

## Key Features

*   **Adaptive Crawling**: Intelligently selects between engines to extract content from both static and dynamic web pages [README.md:33-33](), [architecture.md:44-46]().
*   **Multi-Engine Support**: Switches between `BROWSER` (Puppeteer), `CURL` (libcurl-impersonate), and `CF-BROWSER-RENDERING` based on the target site's complexity [architecture.md:32-43](), [package.json:38-38](), [package.json:53-53]().
*   **Document Extraction**: Native support for PDFs via `pdfjs-dist` and Office documents (Word, Excel, PowerPoint) via LibreOffice integration [README.md:34-35](), [architecture.md:9-11](), [package.json:52-52]().
*   **Vision Integration**: Uses Vision Language Models (VLMs) to generate captions for images, ensuring downstream LLMs receive visual context as text [README.md:36-37](), [architecture.md:29-30]().
*   **Search Grounding**: Integrated web search that fetches and processes the top 5 results automatically, reusing the Reader tech stack [README.md:52-52]().

## Child Pages

For deep dives into specific areas of the codebase, refer to the following pages:

*   **[Getting Started](#1.1)**: Instructions for local setup using `npm install` and `docker compose`, understanding the build pipeline (including the `integrity-check.cjs` step), and package scripts [package.json:4-20](), [CLAUDE.md:16-25]().
*   **[API Reference](#1.2)**: Detailed documentation of all HTTP endpoints, custom `X-` headers (like `x-respond-with`, `x-engine`, and `x-target-selector`), and response formats [README.md:67-91]().

Sources: [README.md:1-91](), [package.json:1-81](), [architecture.md:1-84](), [CLAUDE.md:1-105]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/exensions.json](.vscode/exensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [download-external-assets.sh](download-external-assets.sh)
- [integrity-check.cjs](integrity-check.cjs)
- [package.json](package.json)
- [src/services/blackhole-detector.ts](src/services/blackhole-detector.ts)
- [tsconfig.json](tsconfig.json)

</details>



This page provides technical instructions for setting up, configuring, and deploying the Jina Reader codebase. It covers the local development workflow, build pipeline, and the environment configuration system.

## Environment Requirements

The project requires **Node.js >= 22.15** [package.json:21-23](). It leverages modern JavaScript features and `node16` module resolution [tsconfig.json:3-3]().

### Core Dependencies
- **civkit**: Provides the `AsyncService` for lifecycle management and utilities like `delay` [package.json:39-39](), [src/services/blackhole-detector.ts:2-4]().
- **tsyringe**: Used for constructor-based dependency injection and singleton management [package.json:61-61](), [src/services/blackhole-detector.ts:1-1]().
- **Koa**: The underlying web framework for the stand-alone servers [package.json:45-45]().
- **Puppeteer**: Manages browser automation for complex page rendering [package.json:53-53]().
- **node-libcurl-impersonate**: Used for stealthy HTTP fetching via `libcurl` [package.json:38-38]().

## Local Development Workflow

### Installation
To install dependencies, run:
```bash
npm install
```

### Build Pipeline
The build process is managed via `tsc` and an integrity check script.

1.  **Asset Download**: External artifacts (GeoIP databases, fonts, useragent lists) are downloaded into `./licensed/` via `download-external-assets.sh` [download-external-assets.sh:17-22]().
2.  **Integrity Check**: Before compilation, `node ./integrity-check.cjs` is executed as part of the `build` script [package.json:7-7](). This script verifies the existence of `licensed/GeoLite2-City.mmdb` [integrity-check.cjs:6-11]().
3.  **Compilation**: The TypeScript compiler outputs to the `./build` directory [tsconfig.json:7-7]().
4.  **Scripts**:
    *   `npm run build`: Runs integrity check and compiles [package.json:7-7]().
    *   `npm run build:watch`: Runs `tsc --watch` for incremental builds [package.json:8-8]().
    *   `npm run build:clean`: Removes the `./build` directory [package.json:9-9]().
    *   `npm run serve`: Builds the project and starts the crawl entrypoint [package.json:10-10]().
    *   `npm run start`: Directly starts `build/stand-alone/crawl.js` [package.json:12-12]().
    *   `npm run dry-run`: Runs `search.js` in `dry-run` mode to warm up the DI graph [package.json:13-13]().

### VS Code Integration
The repository includes pre-configured debug targets in `.vscode/launch.json`:
- **Debug Stand Alone Crawl**: Launches `build/stand-alone/crawl.js` using `--env-file=.secret.local` [.vscode/launch.json:5-23]().
- **Debug Stand Alone Search**: Launches `build/stand-alone/search.js` [.vscode/launch.json:68-88]().
- **Debug Stand Alone SERP**: Launches `build/stand-alone/serp.js` [.vscode/launch.json:112-132]().

Tasks in `.vscode/tasks.json` automate the background build and Docker environment setup (e.g., `Backend:prepare` depends on `docker-compose:up` and `build:watch`) [.vscode/tasks.json:57-62]().

Sources: [package.json:1-82](), [tsconfig.json:1-25](), [.vscode/launch.json:1-152](), [.vscode/tasks.json:1-64](), [download-external-assets.sh:1-50](), [integrity-check.cjs:1-12]()

## Environment Configuration

The system picks up configuration from environment variables. Local development often uses a `.secret.local` file [.vscode/launch.json:9-9]().

### Key Environment Variables
| Variable | Purpose |
| :--- | :--- |
| `GCLOUD_PROJECT` | Google Cloud project ID, used to trigger bucket-cached mode [CONTRIBUTING.md:63-63](). |
| `GCP_STORAGE_ENDPOINT` | Object storage endpoint (e.g., MinIO for local dev) [CONTRIBUTING.md:58-58](). |
| `OVERRIDE_CHROME_EXECUTABLE_PATH` | Path to a specific Chrome/Chromium binary [Dockerfile:13-13](). |
| `SECRETS_COMBINED` | Base64-encoded JSON object for bundling multiple secrets [CONTRIBUTING.md:97-99](). |
| `DEBUG_BROWSER` | Enables non-headless mode for browser debugging [.vscode/launch.json:33-33](). |

### Infrastructure Service Diagram
This diagram shows how the system entrypoints relate to the configuration and health entities.

**Infrastructure Service Registry**
```mermaid
graph TD
    subgraph "Entrypoints (Natural Language Space)"
        CRAWL["CrawlStandAloneServer (crawl.js)"]
        SEARCH["SearchStandAloneServer (search.js)"]
        SERP["SERPStandAloneServer (serp.js)"]
    end

    subgraph "Code Entity Space (Core Services)"
        BHD["BlackHoleDetector"]
        DI["tsyringe (container)"]
        ENV["process.env"]
    end

    CRAWL -- "resolves" --> DI
    SEARCH -- "resolves" --> DI
    SERP -- "resolves" --> DI
    
    DI -- "manages" --> BHD
    BHD -- "monitors" --> CRAWL
    BHD -- "reads" --> ENV
    
    class BHD,DI internalCode;
```
Sources: [src/services/blackhole-detector.ts:7-38](), [package.json:26-31](), [.vscode/launch.json:15-132]()

## Docker Deployment

The `Dockerfile` uses a multi-stage build to support both `amd64` and `arm64` architectures.

### Build Stages
*   **build-amd64**: Installs `google-chrome-stable` and `libreoffice` [Dockerfile:4-13]().
*   **build-arm64**: Installs `chromium` and `libreoffice` [Dockerfile:15-20]().
*   **final**: 
    *   Creates a non-privileged `jina` user [Dockerfile:23-25]().
    *   Copies the compiled `build`, `public`, and `licensed` directories [Dockerfile:29-31]().
    *   Runs `npm run dry-run` with `NODE_COMPILE_CACHE` to warm up the Node.js compilation cache [Dockerfile:33-34]().

### Deployment Configuration
The container exposes ports `8080` and `8081` [Dockerfile:37-37](). The default entrypoint starts the Reader service (`crawl.js`) [Dockerfile:38-39]().

### Build and Deployment Diagram
This diagram maps the deployment process from source to a running Docker container.

**Deployment Pipeline**
```mermaid
graph LR
    subgraph "Source Space"
        PJ["package.json"]
        TS["TypeScript Source"]
        DS["download-external-assets.sh"]
    end

    subgraph "Build Space (Code Entities)"
        TSC["tsc (npm run build)"]
        IC["integrity-check.cjs"]
        DRY["npm run dry-run"]
    end

    subgraph "Runtime Space (Docker)"
        CONT["Docker Container"]
        CJS["crawl.js (Entrypoint)"]
        BHD["BlackHoleDetector"]
    end

    DS -- "populates ./licensed" --> IC
    PJ --> TSC
    TS --> TSC
    TSC -- "preceded by" --> IC
    TSC --> DRY
    DRY -- "Warm up Cache" --> CONT
    CONT --> CJS
    CJS -- "Tracked by" --> BHD
```
Sources: [Dockerfile:1-40](), [package.json:4-19](), [integrity-check.cjs:1-12](), [src/services/blackhole-detector.ts:67-80]()

## Health Monitoring

The `BlackHoleDetector` service monitors the health of the request pipeline [src/services/blackhole-detector.ts:8-9]().
- **Detection**: It tracks `concurrentRequests` and the time since the last successful request (`lastWorkedTs`) [src/services/blackhole-detector.ts:11-16]().
- **Strikes**: If requests are incoming but not being processed within `maxDelay` (30s), it increments a `strikes` counter [src/services/blackhole-detector.ts:49-56]().
- **Action**: After 3 strikes, it emits an error which can trigger process termination [src/services/blackhole-detector.ts:58-64]().

Sources: [src/services/blackhole-detector.ts:1-82]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cookbooks.md](cookbooks.md)
- [src/api/crawler.ts](src/api/crawler.ts)
- [src/api/searcher.ts](src/api/searcher.ts)
- [src/dto/crawler-options.ts](src/dto/crawler-options.ts)

</details>



This page provides a complete technical reference for the HTTP endpoints, request headers, and response formats of the Jina Reader and Search services. It describes how the `CrawlerHost` and `SearcherHost` components handle incoming requests and the specific `X-` headers used to control the crawling and searching pipelines.

## Endpoint Overview

The system exposes service entrypoints via Koa-based servers. These are handled by the `CrawlerHost` (for `r.jina.ai`) and `SearcherHost` (for `s.jina.ai`) classes, which extend `RPCHost` [src/api/crawler.ts:97-97](), [src/api/searcher.ts:50-50]().

### Reader Service (`r.jina.ai`)
*   **GET/POST `/:url`**: Fetches and converts a single URL into an LLM-friendly format.
*   **POST `/`**: Accepts a `url` field or a `file` (PDF/Office) in the request body [src/api/crawler.ts:251-255]().
*   **Implementation**: `CrawlerHost.crawl` [src/api/crawler.ts:251-255]().

### Search Service (`s.jina.ai`)
*   **GET/POST `/search`**: Searches the web for a query and returns enriched results.
*   **GET/POST `/::q`**: Shortcut for search queries where `::q` is the query string [src/api/searcher.ts:96-105]().
*   **Implementation**: `SearcherHost.search` [src/api/searcher.ts:106-127]().

### SERP Service (`serp.jina.ai`)
*   **GET/POST `/`**: Returns search engine results page (SERP) links without full content extraction.
*   **Implementation**: `SerpHost.search` (handled in a separate entrypoint).

---

## Request Headers (`X-` Headers)

The behavior of the Reader and Search engines is primarily controlled via custom HTTP headers. These headers are mapped to the `CrawlerOptions` DTO [src/dto/crawler-options.ts:81-220]().

### Content Control
| Header | Description | Default |
| :--- | :--- | :--- |
| `X-Respond-With` | Specifies output format: `markdown`, `html`, `text`, `pageshot`, `screenshot`, `vlm`, `readerlm-v2`. | `content` |
| `X-Target-Selector` | CSS selector to extract a specific part of the page. | N/A |
| `X-Wait-For-Selector`| CSS selector to wait for before capturing content. | N/A |
| `X-Remove-Selector` | CSS selector(s) to remove from the output. | N/A |
| `X-With-Generated-Alt`| Enables VLM-based image captioning (Alt-text) [src/dto/crawler-options.ts:182-186](). | `false` |
| `X-Keep-Img-Data-Url` | Prevents transformation of data-urls to object-urls in Markdown. | `false` |
| `X-With-Links-Summary`| Appends a deduplicated list of all links at the end of the document [src/dto/crawler-options.ts:210-214](). | `false` |

### Engine & Network
| Header | Description | Implementation |
| :--- | :--- | :--- |
| `X-Engine` | Selects engine: `auto`, `browser`, `curl`, `cf-browser-rendering`. | [src/dto/crawler-options.ts:21-26]() |
| `X-Proxy-Url` | Custom proxy URL (http, socks5, etc.) for the request. | [src/dto/crawler-options.ts:150-160]() |
| `X-Proxy` | Use internal proxy provider with optional country code. | [src/dto/crawler-options.ts:161-165]() |
| `X-Set-Cookie` | Forwards cookies to the headless browser. | [src/dto/crawler-options.ts:176-181]() |
| `X-Robots-Txt` | Enforces `robots.txt` compliance for a specific UA. | [src/api/crawler.ts:120-120]() |

### Cache Control
| Header | Description |
| :--- | :--- |
| `X-No-Cache` | Bypasses internal cache if set to `true`. Equivalent to `X-Cache-Tolerance: 0`. |
| `X-Cache-Tolerance`| Integer (seconds) defining how old a cached result can be. |
| `DNT` | "Do Not Track" - prevents the result from being stored in the cache [src/dto/crawler-options.ts:171-175]().

**Sources:** [src/dto/crawler-options.ts:81-220](), [src/api/crawler.ts:251-300](), [src/dto/crawler-options.ts:21-35]()

---

## Data Flow: Request to Code Entities

The following diagrams bridge the HTTP request space to the internal class instances and methods that process them.

### Reader Request Lifecycle
"A request to `r.jina.ai` is validated, checked against domain blockades, and then dispatched to `CrawlerHost` for processing."

```mermaid
graph TD
    subgraph "Natural Language Space"
        R["User Request (URL/File)"]
    end

    subgraph "Code Entity Space"
        K["Koa Middleware"]
        CH["CrawlerHost.crawl"]
        DB["DomainBlockade (DB Model)"]
        PC["PuppeteerControl.scrap"]
        CC["CurlControl.scrap"]
        SF["SnapshotFormatter.format"]
        BE["BinaryExtractorService.createSnapshotFromBlob"]
    end

    R --> K
    K --> CH
    CH --> DB
    CH -- "ENGINE_TYPE.BROWSER" --> PC
    CH -- "ENGINE_TYPE.CURL" --> CC
    CH -- "Binary/PDF/Office" --> BE
    PC & CC & BE --> SF
    SF --> K
```
**Sources:** [src/api/crawler.ts:251-350](), [src/api/crawler.ts:56-59](), [src/api/crawler.ts:112-128](), [src/dto/crawler-options.ts:21-26]()

---

## Response Formats and Accept Header

The system uses the `Accept` header to determine the envelope of the response [src/dto/crawler-options.ts:85-94]().

| Accept Header | Response Type | Content Type |
| :--- | :--- | :--- |
| `text/plain` | Raw string (Markdown/Text) | `text/plain` |
| `application/json` | JSON Object (includes title, content, metadata) | `application/json` |
| `text/event-stream`| Server-Sent Events (SSE) for streaming results | `text/event-stream` |

### JSON Response Structure
When `Accept: application/json` is used, the `FormattedPageDto` is returned [src/services/snapshot-formatter.ts:27-50]():
*   `title`: The page title.
*   `url`: The final URL after redirects.
*   `content`: The formatted content (usually Markdown).
*   `usage`: Token counts (estimated via `countGPTToken` [src/api/crawler.ts:43-43]()).
*   `description`: Meta description of the page.
*   `images`: Dictionary of images found, including generated alt-text if requested.
*   `links`: Dictionary of links found (if `x-with-links-summary` is active).

**Sources:** [src/services/snapshot-formatter.ts:27-50](), [src/dto/crawler-options.ts:85-94](), [src/api/crawler.ts:43-43]()

---

## Search Implementation (`s.jina.ai`)

The `SearcherHost` orchestrates the search process by racing multiple SERP providers and then concurrently crawling the results using `CrawlerHost`.

### Search Execution Logic
```mermaid
graph TD
    subgraph "SearcherHost.search"
        Q["Query Input"]
        SH["SearcherHost.search"]
        SGS["SerperGoogleSearchService"]
        SBS["SerperBingSearchService"]
        BGS["BingSERP (Browser)"]
        GGS["GoogleSERP"]
        CH["CrawlerHost.crawl (Concurrent)"]
    end

    Q --> SH
    SH --> SGS
    SH --> SBS
    SH --> BGS
    SH --> GGS
    SGS & SBS & BGS & GGS -->|"WebSearchEntry"| CH
    CH -->|"FormattedPageDto"| Output["HTTP Response"]
```
**Sources:** [src/api/searcher.ts:49-76](), [src/api/searcher.ts:22-27](), [src/api/searcher.ts:106-127]()

### Search-Specific Parameters
In addition to `CrawlerOptions`, the search endpoint accepts:
*   `q`: The search query.
*   `site`: Restricts search to specific domains (via `searchExplicitOperators`) [src/api/searcher.ts:173-173]().
*   `count` / `num`: Number of results to return (max 20) [src/api/searcher.ts:114-116]().
*   `gl`: Country code for search localization (e.g., `us`) [src/api/searcher.ts:120-120]().
*   `hl`: Language code for search localization (e.g., `en`) [src/api/searcher.ts:121-121]().
*   `provider` / `engine`: Manual selection of `google`, `bing`, or `reader` [src/api/searcher.ts:117-119]().

**Sources:** [src/api/searcher.ts:106-127](), [src/api/searcher.ts:173-173](), [src/api/searcher.ts:114-121]()

---

## Security and Validation

Before any crawling occurs, several layers of validation are applied:
1.  **Rate Limiting**: `StorageLayer.rateLimit` is called to check user quotas and credits [src/api/crawler.ts:265-270]().
2.  **Authentication**: `BaseAuthDTO` ensures requests have valid bearer tokens if required [src/dto/base-auth.ts:1-1]().
3.  **Domain Blockade**: Checks `DomainBlockade` model to see if the target host is prohibited [src/api/crawler.ts:380-385]().
4.  **Robots.txt**: `RobotsTxtService` is utilized by `CrawlerHost` to ensure compliance with target site policies [src/api/crawler.ts:120-120]().
5.  **Security Errors**: Specific errors like `SecurityCompromiseError` are thrown for malicious requests [src/api/crawler.ts:38-41]().

**Sources:** [src/api/crawler.ts:265-270](), [src/api/crawler.ts:380-385](), [src/api/crawler.ts:120-120](), [src/db/models.ts:56-56]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/async-context.ts](src/services/async-context.ts)
- [src/services/registry.ts](src/services/registry.ts)
- [src/services/threaded.ts](src/services/threaded.ts)
- [src/stand-alone/crawl.ts](src/stand-alone/crawl.ts)
- [src/stand-alone/search.ts](src/stand-alone/search.ts)
- [src/stand-alone/serp.ts](src/stand-alone/serp.ts)

</details>



The Jina Reader codebase is built on a layered, service-oriented architecture designed for high-concurrency web crawling and search processing. It utilizes a Dependency Injection (DI) pattern to manage the lifecycle of various subsystems, from browser automation to LLM-based content extraction.

The system is primarily composed of three stand-alone server entrypoints that share a common core of services. These services are orchestrated via a registry system that handles request routing, serialization, and worker thread management.

### System Overview Diagram

This diagram illustrates how the entrypoint servers relate to the core orchestration layer and the underlying worker infrastructure.

**System Component Mapping**
```mermaid
graph TD
    subgraph "Entrypoint Layer (Koa Servers)"
        C["CrawlStandAloneServer (crawl.ts)"]
        S["SearchStandAloneServer (search.ts)"]
        SE["SERPStandAloneServer (serp.ts)"]
    end

    subgraph "Orchestration Layer (RPCRegistry)"
        R["RPCRegistry (registry.ts)"]
        ALC["AsyncLocalContext (async-context.ts)"]
        BE["ReaderEnvelope (registry.ts)"]
    end

    subgraph "Execution Layer"
        CH["CrawlerHost (api/crawler.ts)"]
        SH["SearcherHost (api/searcher.ts)"]
        SRH["SerpHost (api/serp.ts)"]
    end

    subgraph "Infrastructure"
        TSR["ThreadedServiceRegistry (threaded.ts)"]
        W["Worker Threads"]
        PT["PseudoTransfer (pseudo-transfer.ts)"]
    end

    C --> R
    S --> R
    SE --> R
    R --> ALC
    R --> BE
    
    R -- "Routes to" --> CH
    R -- "Routes to" --> SH
    R -- "Routes to" --> SRH
    
    CH & SH & SRH --> TSR
    TSR --> W
    TSR --> PT
```
**Sources:** [src/stand-alone/crawl.ts:24-38](), [src/stand-alone/search.ts:24-38](), [src/stand-alone/serp.ts:24-38](), [src/services/registry.ts:69-110](), [src/services/threaded.ts:17-30]().

---

## Stand-Alone Server Entrypoints

The application provides three distinct entrypoints, each optimized for a specific role. These are built using `KoaServer` from the `civkit` framework and support HTTP/2 (`h2c`) for efficient streaming [src/stand-alone/crawl.ts:4-50]().

*   **Crawl Server (`crawl.ts`)**: The primary engine for `r.jina.ai`. It instantiates `CrawlerHost` to handle URL-to-Markdown conversion [src/stand-alone/crawl.ts:7-38]().
*   **Search Server (`search.ts`)**: The engine for `s.jina.ai`. It uses `SearcherHost` to orchestrate web searches and subsequent page crawling [src/stand-alone/search.ts:7-38]().
*   **SERP Server (`serp.ts`)**: A specialized server for Search Engine Results Page (SERP) scraping, using `SerpHost` [src/stand-alone/serp.ts:20-33]().

Each server performs an asset walk on initialization to serve static files from the `public` directory [src/stand-alone/crawl.ts:57-66](). They also implement an `httpAlternativeServer` to listen on an alternative port (standard HTTP/1.1) alongside the HTTP/2 server [src/stand-alone/crawl.ts:68-86]().

For details, see [Stand-Alone Server Entrypoints](#2.1).

---

## Dependency Injection and Service Lifecycle

The codebase extensively uses `tsyringe` for dependency injection and `civkit`'s `AsyncService` for managing asynchronous initialization.

*   **Registry**: The `RPCRegistry` class manages the registration of RPC methods and provides the `makeShimController` to bridge Koa requests to service methods [src/services/registry.ts:69-110](). It uses a custom `ReaderEnvelope` to wrap responses based on the request's `Accept` header (JSON, Markdown, or Event-Stream) [src/services/registry.ts:18-66]().
*   **Context Management**: `AsyncLocalContext` tracks per-request state (like `traceId`) across asynchronous calls using `AsyncResource` to ensure trace continuity in HTTP/2 multiplexed environments [src/stand-alone/crawl.ts:123-139]().
*   **Threading**: `ThreadedServiceRegistry` manages a pool of worker threads, automatically scaling based on CPU cores and hyper-threading detection [src/services/threaded.ts:32-41](). It uses `PseudoTransfer` for cross-thread object serialization [src/services/threaded.ts:9-26]().
*   **Graceful Shutdown**: The `@Finalizer()` decorator is used to ensure services like HTTP servers and worker threads stand down cleanly by closing idle connections and stopping listeners [src/stand-alone/crawl.ts:141-158](), [src/services/threaded.ts:71-80]().

For details, see [Dependency Injection and Service Lifecycle](#2.2).

---

## Request Lifecycle

When a request hits one of the stand-alone servers, it follows a structured path through the architecture:

**Code Entity Request Flow**
```mermaid
sequenceDiagram
    participant K as KoaServer (crawl.ts/search.ts)
    participant M as AsyncHookMiddleware
    participant R as RPCRegistry
    participant E as ReaderEnvelope
    participant H as Host (CrawlerHost/SearcherHost)

    K->>M: HTTP Request
    activate M
    M->>M: setup AsyncLocalContext (traceId, googleTraceId)
    M->>R: next()
    deactivate M
    activate R
    R->>R: makeShimController()
    R->>H: Invoke RPC Method (e.g., CrawlerHost.crawl)
    activate H
    H-->>R: Return Result/Stream
    deactivate H
    R->>E: wrapOutput() / wrapError()
    activate E
    E-->>R: Formatted Output (JSON/Markdown/SSE)
    deactivate E
    R-->>K: Enveloped Response
    deactivate R
```
**Sources:** [src/stand-alone/crawl.ts:126-139](), [src/services/registry.ts:19-67](), [src/services/registry.ts:102-104](), [src/stand-alone/crawl.ts:120-120]().

---

## Data Models and Storage Layer

The system maintains a persistence layer for caching crawled content, tracking errors, and managing domain-specific configurations. The architecture is designed to support various storage backends through a unified interface.

*   **Caching**: The system caches results to improve performance and reduce costs, particularly for SERP results and crawled page content. 
*   **Models**: Key entities include `DomainBlockade` (for rate limiting/blocking), `ImgAlt` (for cached VLM-generated image descriptions), and `Crawled` (for page snapshots).
*   **Health Monitoring**: The `BlackHoleDetector` monitors network health and request success rates, integrated directly into the `RPCRegistry` lifecycle [src/services/registry.ts:98-105]().

For details, see [Data Models and Storage Layer](#2.3).

---

# Page: Stand-Alone Server Entrypoints

# Stand-Alone Server Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/robots.txt](public/robots.txt)
- [src/lib/koa-compress.ts](src/lib/koa-compress.ts)
- [src/lib/transform-server-event-stream.ts](src/lib/transform-server-event-stream.ts)
- [src/stand-alone/crawl.ts](src/stand-alone/crawl.ts)
- [src/stand-alone/search.ts](src/stand-alone/search.ts)
- [src/stand-alone/serp.ts](src/stand-alone/serp.ts)

</details>



The Jina Reader codebase provides three distinct stand-alone server entrypoints, each specialized for a specific high-level task: crawling, searching, or SERP (Search Engine Results Page) scraping. These servers are built on the `KoaServer` class from the `civkit` library and utilize HTTP/2 (h2c) for efficient communication.

### Purpose and Scope
Each entrypoint encapsulates a specific domain of the application's functionality, allowing them to be deployed as independent microservices. They share a common architecture for route registration, middleware execution, static asset serving, and graceful shutdown.

| Server Class | Entrypoint File | Primary Host Service |
| :--- | :--- | :--- |
| `CrawlStandAloneServer` | [src/stand-alone/crawl.ts:24-24]() | `CrawlerHost` |
| `SearchStandAloneServer` | [src/stand-alone/search.ts:24-24]() | `SearcherHost` |
| `SERPStandAloneServer` | [src/stand-alone/serp.ts:24-24]() | `SerpHost` |

---

### Server Architecture and Lifecycle

The stand-alone servers follow a standardized initialization and execution flow. They use `tsyringe` for dependency injection and `civkit` for the underlying HTTP server implementation.

#### Implementation Diagram: Server Startup & Request Flow
The following diagram illustrates how the server instances are constructed and how a request flows through the registered middlewares to the specialized host services.

**Server Request Lifecycle**
```mermaid
graph TD
    subgraph "Initialization_Space"
        A["container.resolve(ServerClass)"] --> B["init()"]
        B --> C["walkForAssets()"]
        B --> D["dependencyReady()"]
        D --> E["super.init()"]
        E --> F["registerRoutes()"]
    end

    subgraph "Runtime_Space"
        REQ["Incoming_HTTP_Request"] --> MH["insertAsyncHookMiddleware()"]
        MH --> ALC["AsyncLocalContext.setup()"]
        ALC --> COMP["koaCompress()"]
        COMP --> ASSETS["makeAssetsServingController()"]
        ASSETS --> SHIM["RPCRegistry.makeShimController()"]
        
        SHIM -->|"Route_Match"| HOST["Host_Service"]
        HOST --> CH["CrawlerHost_(crawl.js)"]
        HOST --> SH["SearcherHost_(search.js)"]
        HOST --> SPH["SerpHost_(serp.js)"]
    end
```
**Sources:** [src/stand-alone/crawl.ts:52-55](), [src/stand-alone/search.ts:109-129](), [src/stand-alone/serp.ts:135-148]()

---

### Common Features

#### HTTP/2 (h2c) and Alternative Server
All servers support `h2c` (HTTP/2 over TCP). When `h2c()` is invoked, the server creates an `http2.createServer` instance [src/stand-alone/crawl.ts:43-46](). They also maintain an `httpAlternativeServer` which listens on `PORT + 1` to provide a fallback or alternative access point for non-HTTP/2 clients [src/stand-alone/crawl.ts:70-76]().

#### Async Local Context
To handle request-bound state (like Trace IDs) across asynchronous operations, the servers override `insertAsyncHookMiddleware`. This middleware extracts the `x-cloud-trace-context` from headers and generates a unique internal `traceId` using `randomUUID()`, storing them in `AsyncLocalContext` [src/stand-alone/crawl.ts:126-139]().

#### Asset Serving
Static assets located in the `public` directory are indexed during the `init()` phase via `walkForAssets()` [src/stand-alone/crawl.ts:57-66](). The `makeAssetsServingController` creates a stream-based middleware to serve these files from the `assets` Map [src/stand-alone/crawl.ts:80-98]().

#### Graceful Shutdown
The servers use the `@Finalizer()` decorator to handle clean exits. The `standDown()` method ensures that idle connections are closed and the HTTP servers (including the alternative server) are stopped before the process terminates [src/stand-alone/crawl.ts:142-158]().

---

### Entrypoint Specializations

While the servers share a base, they differ in the host services they inject and how they filter the `RPCRegistry`.

#### 1. CrawlStandAloneServer (`crawl.ts`)
Dedicated to content extraction from specific URLs.
*   **Host Service:** `CrawlerHost` [src/stand-alone/crawl.ts:33-33]().
*   **Behavior:** This is the primary implementation for the reader service (`r.jina.ai`).

#### 2. SearchStandAloneServer (`search.ts`)
Dedicated to executing search queries and aggregating results.
*   **Host Service:** `SearcherHost` [src/stand-alone/search.ts:33-33]().
*   **Route Filtering:** During `init()`, it removes any RPC methods tagged with `'crawl'` from its `registry` to ensure it only exposes search-related endpoints [src/stand-alone/search.ts:56-60]().

#### 3. SERPStandAloneServer (`serp.ts`)
Dedicated to raw Search Engine Result Page scraping.
*   **Host Service:** `SerpHost` [src/stand-alone/serp.ts:33-33]().
*   **Route Filtering:** Similar to the Search server, it purges `'crawl'` tagged methods from the `RPCRegistry` during `init()` [src/stand-alone/serp.ts:56-60]().

---

### Data Flow: From Entrypoint to Host

This diagram bridges the entrypoint classes to the internal API logic.

**Entrypoint to API Mapping**
```mermaid
graph LR
    subgraph "Stand-Alone_Entrypoints"
        C["CrawlStandAloneServer"]
        S["SearchStandAloneServer"]
        SR["SERPStandAloneServer"]
    end

    subgraph "API_Host_Layer"
        CH["CrawlerHost"]
        SH["SearcherHost"]
        SPH["SerpHost"]
    end

    C -->|"Injects"| CH
    S -->|"Injects"| SH
    SR -->|"Injects"| SPH

    subgraph "Registry_Service"
        REG["RPCRegistry"]
    end

    CH & SH & SPH -->|"Register_Methods"| REG
    REG -->|"makeShimController()"| C & S & SR
```
**Sources:** [src/stand-alone/crawl.ts:33](), [src/stand-alone/search.ts:33](), [src/stand-alone/serp.ts:33](), [src/stand-alone/crawl.ts:120]()

### Middleware Configuration
The `registerRoutes` method [src/stand-alone/crawl.ts:101-121]() configures the Koa middleware stack in the following order:
1.  **Compression:** A custom `koaCompress` implementation [src/lib/koa-compress.ts:124-132]() is configured to filter for `text/`, `application/json`, `+json`, `+xml`, and `application/x-ndjson` types [src/stand-alone/crawl.ts:102-117](). It supports `zstd`, `br`, `gzip`, and `deflate` [src/lib/koa-compress.ts:19-24]().
2.  **Asset Serving:** Static files from the `/public` directory [src/stand-alone/crawl.ts:119](). This includes the `robots.txt` which defines crawler access rules [public/robots.txt:1-15]().
3.  **RPC Shim:** The `RPCRegistry` shim which routes requests to the decorated methods in the Host services [src/stand-alone/crawl.ts:120]().

### Deployment and Runtime
The servers are typically packaged via Docker. During the boot sequence, the instance calls `serviceReady()` and then starts the `h2c` listener on the designated `PORT` [src/stand-alone/crawl.ts:169-169](). If a `dry-run` environment variable is detected, the server initializes and then immediately terminates via the `finalizer` [src/stand-alone/crawl.ts:166-167]().

**Sources:**
*   `src/stand-alone/crawl.ts` [1-171]()
*   `src/stand-alone/search.ts` [1-179]()
*   `src/stand-alone/serp.ts` [1-179]()
*   `src/lib/koa-compress.ts` [1-201]()
*   `public/robots.txt` [1-15]()

---

# Page: Dependency Injection and Service Lifecycle

# Dependency Injection and Service Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/async-context.ts](src/services/async-context.ts)
- [src/services/finalizer.ts](src/services/finalizer.ts)
- [src/services/logger.ts](src/services/logger.ts)
- [src/services/registry.ts](src/services/registry.ts)
- [src/services/temp-file.ts](src/services/temp-file.ts)
- [src/services/threaded.ts](src/services/threaded.ts)

</details>



Jina Reader utilizes a robust Dependency Injection (DI) and service management architecture built on top of `tsyringe` and `civkit`. This system ensures that complex services—such as browser controllers, search orchestrators, and scrapers—are initialized in the correct order, maintain consistent state across asynchronous operations, and shut down gracefully.

## Core DI Framework: tsyringe and AsyncService

The project uses `tsyringe` for constructor-based dependency injection and singleton management. Most core components are decorated with `@singleton()` to ensure a single instance exists within the process container.

### AsyncService Implementation
To handle services that require asynchronous initialization (e.g., connecting to a database or launching a browser), the project uses `civkit`'s `AsyncService`.

*   **Initialization Flow**: Services extending `AsyncService` must implement an `init()` method.
*   **Dependency Ordering**: Services call `await this.dependencyReady()` within their `init()` method to ensure all injected dependencies (passed via constructor) are fully initialized before the service starts its own logic [src/services/registry.ts:108](), [src/services/threaded.ts:42](), [src/services/temp-file.ts:12]().
*   **Ready State**: Once initialization is complete, services emit a `'ready'` event [src/services/temp-file.ts:14](), [src/services/registry.ts:109](), [src/services/threaded.ts:61](), [src/services/logger.ts:40]().

### Service Initialization Diagram
The following diagram illustrates how `AsyncService` manages the transition from instantiation to a ready state within the `tsyringe` container.

**Service Initialization Flow**
```mermaid
sequenceDiagram
    participant C as "tsyringe.container"
    participant S as "AsyncService Instance"
    participant D as "Dependencies"

    C->>S: "resolve()"
    Note over S: "constructor() called"
    S->>S: "init()"
    activate S
    S->>D: "dependencyReady()"
    D-->>S: "All dependencies 'ready'"
    Note over S: "Internal setup logic"
    S->>S: "emit('ready')"
    deactivate S
    Note over S: "Service is fully operational"
```
Sources: [src/services/registry.ts:107-110](), [src/services/temp-file.ts:11-15](), [src/services/threaded.ts:41-62]().

---

## Per-Request State and Envelope Handling

In a highly concurrent environment, tracking request-specific state across asynchronous calls is handled by `AsyncLocalContext`.

*   **Implementation**: `AsyncLocalContext` extends `GlobalAsyncContext` from `civkit` and is registered as a singleton [src/services/async-context.ts:4-5](). It is globally accessible via `process.asyncLocalContext` [src/services/async-context.ts:8]().
*   **ReaderEnvelope**: The `RPCRegistry` uses a custom `ReaderEnvelope` to wrap responses and errors [src/services/registry.ts:76](). This envelope uses the injected `AsyncLocalContext` to determine the appropriate response format (JSON, Plain Text, Markdown, or Event Stream) based on the request's `Accept` header [src/services/registry.ts:21-62]().
*   **Property Injection**: The `InjectProperty` factory allows for lazy property injection in classes like `ReaderEnvelope` that might not be managed directly by the primary DI container [src/services/registry.ts:16-22]().

Sources: [src/services/async-context.ts:1-11](), [src/services/registry.ts:16-67]().

---

## ThreadedServiceRegistry and Worker Threads

For CPU-intensive tasks, the `ThreadedServiceRegistry` manages a pool of worker threads.

*   **CPU Scaling**: The registry calculates the optimal number of workers using `setMaxWorkersByCpu()` [src/services/threaded.ts:30-39](). It detects hyper-threading by comparing CPU cycles across even and odd cores [src/services/threaded.ts:33-38]().
*   **Environment Propagation**: Workers are initialized with a copy of the main thread's environment variables via `EnvConfig`, ensuring consistent configuration across threads [src/services/threaded.ts:64-69]().
*   **Worker Lifecycle**: In the main thread, the registry creates an initial pool of workers during its `init()` phase [src/services/threaded.ts:45-59]().

Sources: [src/services/threaded.ts:15-80]().

---

## Graceful Teardown and Finalizer

Graceful shutdown is managed by the `FinalizerService`, which intercepts process termination signals.

*   **Process Exit Overriding**: The service replaces `process.exit` with a custom implementation that triggers the `terminate()` sequence on the main thread [src/services/finalizer.ts:31-37]().
*   **@Finalizer Decorator**: Methods decorated with `@Finalizer()` are automatically executed during the shutdown sequence. This is used for cleaning up resources like temporary files [src/services/temp-file.ts:17-22]() or terminating worker threads [src/services/threaded.ts:71-78]().

### Teardown Coordination Diagram
This diagram maps the natural language concept of "Graceful Shutdown" to the specific code entities involved in the teardown.

**Graceful Teardown Sequence**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Process Termination Signal"]
        B["Cleanup Resources"]
        C["Exit Process"]
    end

    subgraph "Code Entity Space"
        A --> SIG["process.exit override"]
        SIG --> FS["FinalizerService.terminate()"]
        FS --> D1["@Finalizer standDown() in TempFileManager"]
        FS --> D2["@Finalizer standDown() in ThreadedServiceRegistry"]
        D1 --> RM["fs.promises.rm(rootDir)"]
        D2 --> WT["worker.terminate()"]
        WT --> EXIT["realProcessExit(code)"]
        RM --> EXIT
    end
```
Sources: [src/services/finalizer.ts:6-41](), [src/services/temp-file.ts:17-22](), [src/services/threaded.ts:71-80]().

---

## Summary of Core Service Classes

| Class | Role | Implementation Detail |
| :--- | :--- | :--- |
| `FinalizerService` | Orchestrates shutdown | Overrides `process.exit` and calls `terminate()` [src/services/finalizer.ts:9-37]() |
| `ThreadedServiceRegistry` | Worker thread pool | Manages `worker_threads` and scales by CPU [src/services/threaded.ts:16-39]() |
| `TempFileManager` | File cleanup | Uses `@Finalizer` to `rm` the `rootDir` on exit [src/services/temp-file.ts:7-22]() |
| `RPCRegistry` | Request lifecycle | Configures Koa middleware and RPC method routing [src/services/registry.ts:71-118]() |
| `AsyncLocalContext` | Request state | Provides `GlobalAsyncContext` for per-request tracking [src/services/async-context.ts:5]() |
| `GlobalLogger` | Structured logging | Extends `AbstractPinoLogger` with thread and trace ID support [src/services/logger.ts:17-54]() |

Sources: [src/services/finalizer.ts](), [src/services/threaded.ts](), [src/services/temp-file.ts](), [src/services/registry.ts](), [src/services/async-context.ts](), [src/services/logger.ts]().

---

# Page: Data Models and Storage Layer

# Data Models and Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/db/bucket-storage.ts](src/db/bucket-storage.ts)
- [src/db/models.ts](src/db/models.ts)
- [src/db/noop-storage.ts](src/db/noop-storage.ts)
- [src/services/default-bucket.ts](src/services/default-bucket.ts)

</details>



This page describes the persistence architecture of the Jina Reader project. The system utilizes a tiered storage approach, combining a primary database for structured metadata and a bucket-based storage layer for large assets (HTML snapshots, PDFs, images).

## Overview

The storage layer is designed to be pluggable and resilient. It handles caching for crawled pages, search results, and image alt-texts to reduce redundant processing and external API costs. The system uses `tsyringe` for dependency injection, allowing the `StorageLayer` to be swapped based on environment configuration [src/db/noop-storage.ts:12-13]().

### Data Flow and Storage Logic
1.  **Request Ingestion**: When a request arrives, the system checks the `StorageLayer` for a valid cached version.
2.  **Cache Validation**: If a record exists (e.g., `Crawled` or `SERPResult`), it is returned if it meets the validity criteria defined by the calling service [src/db/bucket-storage.ts:197-214]().
3.  **Persistence**: After processing, data is persisted via the `StorageLayer`. Metadata is stored as JSON objects, while binary blobs are managed by the `DefaultBucket` [src/db/bucket-storage.ts:216-228]().

## Database Models

The system defines several core models using `civkit`'s `Coercible` and `Prop` decorators. These models represent the structured data stored in the persistence layer.

| Model | Purpose | Key Fields |
| :--- | :--- | :--- |
| `Crawled` | Metadata and content for a successfully crawled URL. | `url`, `urlPathDigest`, `snapshot`, `expireAt` [src/db/models.ts:42-86]() |
| `SERPResult` | Cached search engine results (Google/Bing). | `query`, `queryDigest`, `response`, `expireAt` [src/db/models.ts:267-293]() |
| `ImgAlt` | Cached AI-generated descriptions for images. | `src`, `urlDigest`, `generatedAlt`, `width`, `height` [src/db/models.ts:142-178]() |
| `DomainBlockade` | Records of domains that are temporarily blocked. | `domain`, `triggerReason`, `expireAt` [src/db/models.ts:92-116]() |
| `ASNBlockade` | Records of Autonomous System Numbers (ASNs) that are blocked. | `_id` (ASN number), `note`, `expireAt` [src/db/models.ts:121-137]() |
| `ConsecutiveError` | Tracks repeated failures for a specific target URL. | `url`, `count`, `lastError`, `expireAt` [src/db/models.ts:8-37]() |
| `IndexedPage` | High-level index for the search engine. | `url`, `domain`, `title`, `semanticText` [src/db/models.ts:181-221]() |
| `PDFContent` | Extracted text and metadata from PDF files. | `src`, `urlDigest`, `text`, `content` [src/db/models.ts:227-261]() |

### Code-to-Entity Mapping (Models)

The following diagram bridges the natural language concepts to the specific TypeScript classes defined in the codebase.

Title: Database Model Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        CrawlRecord["Crawled Web Page"]
        SearchCache["Search Result Cache"]
        ImageDesc["Image Alt Text"]
        BlockList["Domain Blocklist"]
        ErrorTracker["Error Counter"]
        PDFExtract["PDF Content"]
    end

    subgraph "Code Entity Space (src/db/models.ts)"
        CrawledModel["class Crawled"]
        SERPModel["class SERPResult"]
        ImgAltModel["class ImgAlt"]
        BlockadeModel["class DomainBlockade"]
        ErrorModel["class ConsecutiveError"]
        PDFModel["class PDFContent"]
    end

    CrawlRecord -.-> CrawledModel
    SearchCache -.-> SERPModel
    ImageDesc -.-> ImgAltModel
    BlockList -.-> BlockadeModel
    ErrorTracker -.-> ErrorModel
    PDFExtract -.-> PDFModel
```
Sources: [src/db/models.ts:8-293]()

## Storage Layer Interface

The `StorageLayer` is the primary service responsible for data persistence, rate limiting, and cache management.

### StorageLayer (Base)
Defined in `src/db/noop-storage.ts`, this class acts as a base provider. By default, it returns `undefined` for lookups, serving as a "no-op" implementation [src/db/noop-storage.ts:13-21](). It defines the interface for:
*   **Rate Limiting**: `rateLimit(ctx, rpcReflect, auth)` handles identity tracking and usage reporting [src/db/noop-storage.ts:46-77]().
*   **Object Persistence**: Methods like `storePageCache`, `storeSERPResult`, and `storeImageAlt` [src/db/noop-storage.ts:102,145,25]().
*   **File Storage**: `storeFile`, `readFile`, and `signDownloadUrl` for binary assets [src/db/noop-storage.ts:153-167]().

### BucketStorageLayer
This implementation (in `src/db/bucket-storage.ts`) handles persistence by storing model data as JSON files within a bucket structure. It uses `HashManager` (md5) to generate deterministic file paths [src/db/bucket-storage.ts:14-17]().
*   **Pathing Strategy**: Records are stored in subdirectories: `page-cache/`, `image-alts/`, `domain-blockade/`, `asn-blockade/`, `consecutive-error/`, and `serp-results/` [src/db/bucket-storage.ts:36,63,85,152,198,245]().
*   **DefaultBucket Integration**: It relies on the `DefaultBucket` service to perform the actual I/O operations [src/db/bucket-storage.ts:19-21]().

Title: Storage Implementation Association
```mermaid
graph LR
    subgraph "Interface"
        SL["StorageLayer (noop-storage.ts)"]
    end

    subgraph "Implementation"
        BSL["BucketStorageLayer (bucket-storage.ts)"]
    end

    subgraph "I/O Provider"
        DB["DefaultBucket (default-bucket.ts)"]
    end

    SL <|-- BSL
    BSL --> DB
```
Sources: [src/db/noop-storage.ts:13](), [src/db/bucket-storage.ts:17-21](), [src/services/default-bucket.ts:8]()

## Bucket Storage Implementation

The `DefaultBucket` service manages the connection to object storage (GCS or S3-compatible like Minio) by extending `AbstractObjectStorageService` [src/services/default-bucket.ts:8]().

### Configuration
The service initializes based on environment variables within the `init()` method [src/services/default-bucket.ts:20-34]():
*   `GCP_STORAGE_ENDPOINT`: Target URL (defaults to `https://storage.googleapis.com`) [src/services/default-bucket.ts:22]().
*   `GCP_STORAGE_REGION`: Bucket region (defaults to `us-central1`) [src/services/default-bucket.ts:24]().
*   `GCP_STORAGE_BUCKET`: The specific bucket name [src/services/default-bucket.ts:25]().
*   `GCP_STORAGE_ACCESS_KEY` / `SECRET_KEY`: Credentials for authentication [src/services/default-bucket.ts:29-30]().

### Key Functions
*   `readSingleFile(path)`: Retrieves a buffer from the bucket using the underlying `minioClient` [src/services/default-bucket.ts:36-45]().
*   `putBuffer(path, buffer, metadata)`: Uploads data to the bucket [src/services/default-bucket.ts:47-51]().
*   `putBufferIfNotExist(path, buffer, metadata)`: Performs a `statObject` check before uploading to avoid overwrites [src/services/default-bucket.ts:53-61]().

Title: Storage Interaction Flow
```mermaid
sequenceDiagram
    participant S as "Service (e.g. CrawlerHost)"
    participant BSL as "BucketStorageLayer"
    participant DB as "DefaultBucket"
    participant MC as "minioClient (External)"

    S->>BSL: "findPageCache(query)"
    BSL->>DB: "readSingleFile('page-cache/digest')"
    DB->>MC: "getObject(bucket, path)"
    MC-->>DB: "Stream"
    DB-->>BSL: "Buffer"
    BSL-->>S: "Crawled Model"
```
Sources: [src/db/bucket-storage.ts:197-214](), [src/services/default-bucket.ts:36-45]()

## Rate Limiting and Usage Tracking

The `StorageLayer` interface defines how the system tracks user identity and consumption.

*   **Identity Resolution**: The `rateLimit` method uses `auth.solveUID()` to determine the user ID (`uid`) and whether the request is anonymous [src/db/bucket-storage.ts:115-116]().
*   **Usage Reporting**: It returns callbacks that services use during the request lifecycle:
    *   `reportOptions`: Captures the crawler options used for the request [src/db/bucket-storage.ts:124]().
    *   `reportUsage`: Logs the `chargeAmount` (tokens/credits) consumed by the operation [src/db/bucket-storage.ts:125-127]().
*   **Data Record**: The `apiRoll` object accumulates these metrics, including the user's IP address and UID [src/db/bucket-storage.ts:120-123]().

Sources: [src/db/noop-storage.ts:46-77](), [src/db/bucket-storage.ts:107-138]()

---

# Page: Crawling Pipeline

# Crawling Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/crawler.ts](src/api/crawler.ts)
- [src/dto/crawler-options.ts](src/dto/crawler-options.ts)

</details>



The Crawling Pipeline is the core engine of Jina Reader, responsible for transforming a raw URL into a structured, LLM-friendly format. It orchestrates a complex sequence of tasks including URL validation, engine selection (HTTP vs. Browser), content extraction, and Markdown formatting.

### Pipeline Overview

The pipeline is managed by the `CrawlerHost` orchestrator [src/api/crawler.ts:96-97](). When a request arrives, the system follows a multi-stage lifecycle to ensure the highest quality content extraction while maintaining performance and stealth.

#### High-Level Flow
1.  **Ingestion & Normalization**: The input URL is cleaned and validated against security policies using `MiscService` [src/services/misc.ts:34-34]().
2.  **Orchestration**: `CrawlerHost` checks the cache [src/api/crawler.ts:125-125]() and determines the best engine (`CURL`, `BROWSER`, or `CF_BROWSER_RENDERING`) [src/dto/crawler-options.ts:21-26]().
3.  **Fetching**: The selected engine retrieves the page content, handling JavaScript execution or TLS impersonation as needed.
4.  **Extraction & Formatting**: Raw HTML or binary data is processed into Markdown, with specialized handling for images, links, and documents (PDF/Office).

### Pipeline Architecture

The following diagram illustrates the flow from a request to the final formatted output, mapping high-level stages to their respective code entities.

**Diagram: End-to-End Crawl Flow**
```mermaid
graph TD
    Request["Request (URL + Options)"] --> CH["CrawlerHost (Orchestrator)"]
    
    subgraph "Validation & Security"
        CH --> Misc["MiscService.assertNormalizedUrl()"]
        CH --> Robots["RobotsTxtService.assertAccessAllowed()"]
        CH --> Bogo["BogoSitesControl.isBogo()"]
    end
    
    subgraph "Execution Engines"
        CH --> CC["CurlControl (HTTP Fetching)"]
        CH --> PC["PuppeteerControl (Browser Automation)"]
        CH --> CF["CFBrowserRendering (Cloudflare Worker)"]
    end
    
    CC --> Snapshot["PageSnapshot Object"]
    PC --> Snapshot
    CF --> Snapshot
    
    subgraph "Post-Processing"
        Snapshot --> SF["SnapshotFormatter"]
        SF --> JS["JSDomControl (DOM Cleaning)"]
        SF --> MS["MarkifyService (HTML to MD)"]
        SF --> BE["BinaryExtractorService (PDF/Office)"]
    end
    
    MS --> Final["Formatted Output (Markdown/JSON)"]
    BE --> Final
```
**Sources:** [src/api/crawler.ts:110-127](), [src/dto/crawler-options.ts:10-35](), [src/services/robots-text.ts:46-46](), [src/services/bogo-sites.ts:64-64]()

---

### Core Components

#### 3.1 [CrawlerHost Orchestrator](#3.1)
The `CrawlerHost` class is the central coordinator. It handles URL normalization via `MiscService`, enforces `robots.txt` rules [src/api/crawler.ts:46-46](), and manages the result cache using `StorageLayer` [src/api/crawler.ts:125-125](). It dynamically selects the fetching engine based on the `ENGINE_TYPE` requested or detected [src/dto/crawler-options.ts:21-26]().
*   **For details, see [CrawlerHost Orchestrator](#3.1).**

#### 3.2 [Browser Automation (Puppeteer)](#3.2)
For heavy JavaScript-rendered sites, the system uses `PuppeteerControl` [src/api/crawler.ts:112-112](). This component manages a pool of headless Chrome instances, handles shadow DOM expansion, and uses mutation-idle detection to ensure the page is fully loaded before taking a snapshot [src/api/crawler.ts:157-160]().
*   **For details, see [Browser Automation (Puppeteer)](#3.2).**

#### 3.3 [HTTP Fetching (CurlControl)](#3.3)
`CurlControl` [src/api/crawler.ts:113-113]() provides a high-performance, stealthy alternative to browser automation. It utilizes `libcurl-impersonate` to mimic browser TLS fingerprints and headers, making it ideal for fast, server-side rendered content while bypassing basic bot detection [src/api/crawler.ts:28-28]().
*   **For details, see [HTTP Fetching (CurlControl)](#3.3).**

#### 3.4 [Content Formatting and Snapshot Processing](#3.4)
Once a `PageSnapshot` is captured, the `SnapshotFormatter` transforms raw HTML into clean Markdown. This involves `JSDomControl` for structural analysis (using Mozilla's Readability) and `MarkifyService` for the final conversion [src/api/crawler.ts:117-118]().
*   **For details, see [Content Formatting and Snapshot Processing](#3.4).**

#### 3.5 [Binary and Document Extraction](#3.5)
If the target URL points to a non-HTML file (PDF, DOCX, XLSX, etc.), the `BinaryExtractorService` [src/api/crawler.ts:59-59]() routes the data to specialized extractors like `PDFExtractor` or `SOffice` (LibreOffice) to ensure text content is recovered [src/api/crawler.ts:126-126]().
*   **For details, see [Binary and Document Extraction](#3.5).**

---

### Execution Engine Matrix

The pipeline chooses an engine based on the desired balance of speed and rendering accuracy.

| Engine Type | Code Entity | Best For | Characteristics |
| :--- | :--- | :--- | :--- |
| `CURL` | `CurlControl` | Static sites, APIs | Fast, low resource usage, stealthy TLS [src/dto/crawler-options.ts:24-24](). |
| `BROWSER` | `PuppeteerControl` | SPAs (React/Vue), heavy JS | Full rendering, handles interaction/scrolling [src/dto/crawler-options.ts:23-23](). |
| `CF_BROWSER_RENDERING` | `CFBrowserRendering` | High-volume crawling | Offloads rendering to Cloudflare Workers [src/dto/crawler-options.ts:25-25](). |
| `AUTO` | `CrawlerHost` logic | Default | Attempts `CURL` first, falls back if needed [src/dto/crawler-options.ts:22-22](). |

**Sources:** [src/dto/crawler-options.ts:21-26](), [src/api/crawler.ts:112-114]()

### System Entity Mapping

This diagram maps the logical crawling steps to the specific classes and methods that implement them in the codebase.

**Diagram: Code Entity Map**
```mermaid
graph LR
    subgraph "Ingress"
        URL["URL String"] --> CH_Crawl["CrawlerHost.crawl()"]
    end

    subgraph "Processing Logic"
        CH_Crawl --> SelectEngine["Engine Selection"]
        SelectEngine -- "Puppeteer" --> PC_Scrap["PuppeteerControl.scrap()"]
        SelectEngine -- "Curl" --> CC_Scrap["CurlControl.scrap()"]
    end

    subgraph "Output Generation"
        PC_Scrap --> SF_Format["SnapshotFormatter.format()"]
        CC_Scrap --> SF_Format
        SF_Format --> JS_Read["JSDomControl.readability()"]
        SF_Format --> MS_Mark["MarkifyService.transform()"]
    end
```
**Sources:** [src/api/crawler.ts:110-127](), [src/services/snapshot-formatter.ts:27-27]()

---

# Page: CrawlerHost Orchestrator

# CrawlerHost Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/crawler.ts](src/api/crawler.ts)
- [src/dto/crawler-options.ts](src/dto/crawler-options.ts)
- [src/services/bogo-sites.ts](src/services/bogo-sites.ts)
- [src/services/cf-browser-rendering.ts](src/services/cf-browser-rendering.ts)
- [src/services/errors.ts](src/services/errors.ts)
- [src/services/robots-text.ts](src/services/robots-text.ts)

</details>



The `CrawlerHost` is the central coordination engine of the Jina Reader pipeline. It manages the lifecycle of a crawl request, from initial URL validation and security checks to engine selection, content extraction, and final formatting. It acts as a high-level manager that delegates specific tasks to specialized services like `PuppeteerControl`, `CurlControl`, and `SnapshotFormatter`.

## Core Responsibilities

The orchestrator handles the following critical path operations:
1.  **URL Normalization & Security**: Validating protocols and preventing SSRF (Server-Side Request Forgery) by blocking non-public IP ranges [src/api/crawler.ts:93-95]().
2.  **Cache Management**: Performing lookups in the `StorageLayer` to avoid redundant fetches and storing fresh snapshots [src/api/crawler.ts:129-175]().
3.  **Engine Selection**: Deciding between `CURL`, `BROWSER`, or `CF_BROWSER_RENDERING` based on user preference or automatic heuristics [src/api/crawler.ts:21-31]().
4.  **Policy Enforcement**: Checking `robots.txt` compliance and domain-level blockades [src/api/crawler.ts:120-127]().
5.  **Resource Handling**: Processing binary files (PDFs, Office docs) via `BinaryExtractorService` [src/api/crawler.ts:59-61]().
6.  **Bogo Site Handling**: Detecting and routing requests for known "bogus" or problematic sites to specialized handlers via `BogoSitesControl` [src/api/crawler.ts:64]().

## System Flow and Entity Mapping

The following diagram illustrates how the `CrawlerHost` bridges the high-level crawl request to specific code entities and services.

### Request Orchestration Flow
"This diagram maps the logical crawl steps to the classes and methods responsible for execution."

```mermaid
graph TD
    Request["Incoming URL Request"] --> MH["MiscService.assertNormalizedUrl()"]
    MH --> RT["RobotsTxtService.assertAccessAllowed()"]
    RT --> CH["CrawlerHost.crawl()"]
    
    subgraph "Orchestration Logic (CrawlerHost)"
        CH --> CacheCheck{"Cache Lookup"}
        CacheCheck -- "Hit" --> Formatter["SnapshotFormatter.format()"]
        CacheCheck -- "Miss" --> BogoCheck{"BogoSitesControl.attempt()"}
        BogoCheck -- "Found" --> Snapshot["PageSnapshot Object"]
        BogoCheck -- "Not Found" --> EngineSelection{"Engine Selection"}
        
        EngineSelection -- "AUTO/BROWSER" --> PC["PuppeteerControl.scrap()"]
        EngineSelection -- "CURL" --> CC["CurlControl.scrap()"]
        EngineSelection -- "CF" --> CFB["CFBrowserRendering.fetchContent()"]
    end

    PC --> Snapshot
    CC --> Snapshot
    CFB --> Snapshot
    
    Snapshot --> BE["BinaryExtractorService"]
    BE -- "If Binary" --> PDF["PDFExtractor / SOffice"]
    Snapshot -- "If HTML" --> JS["JSDomControl"]
    
    JS --> Formatter
    Formatter --> Output["FormattedPageDto"]
```
Sources: [src/api/crawler.ts:97-128](), [src/services/bogo-sites.ts:87-103](), [src/api/crawler.ts:131-160](), [src/services/cf-browser-rendering.ts:31-35]()

## Engine Selection Logic

`CrawlerHost` supports multiple execution engines defined in `ENGINE_TYPE` [src/dto/crawler-options.ts:21-26](). The selection logic is primarily handled within the `crawl` method:

| Engine | Code Entity | Best For |
| :--- | :--- | :--- |
| `CURL` | `CurlControl` | Static pages, fast execution, high stealth (impersonation) [src/api/crawler.ts:28](). |
| `BROWSER` | `PuppeteerControl` | SPAs, heavy JavaScript, Shadow DOM, and complex interactions [src/api/crawler.ts:25](). |
| `CF_BROWSER_RENDERING` | `CFBrowserRendering` | Cloudflare-specific browser rendering workers [src/api/crawler.ts:31](). |
| `AUTO` | Heuristic | Defaults to `CURL` for speed, falling back to `BROWSER` if content is missing or blocked [src/dto/crawler-options.ts:22](). |

## Implementation Details

### URL Normalization and Security
Before any request is made, the orchestrator ensures URL integrity.
- **Normalization**: Redundant protocols (e.g., `view-source:http://...`) are trimmed using internal regex maps [src/api/crawler.ts:93-95]().
- **SSRF Protection**: `CrawlerHost` uses `MiscService` to validate that target IPs are public and not part of internal infrastructure [src/api/crawler.ts:123]().
- **Domain Blockade**: Checks the `DomainBlockade` model in the database to see if the target host has been temporarily or permanently banned due to abuse or consecutive errors [src/api/crawler.ts:56]().

### Robots.txt Enforcement
If requested via the `X-Robots-Txt` header [src/dto/crawler-options.ts:166-170](), the `RobotsTxtService` [src/api/crawler.ts:120]() is consulted. It fetches the site's `robots.txt` via `getCachedRobotTxt` [src/services/robots-text.ts:32-54]() and performs a path-based check in `assertAccessAllowed` [src/services/robots-text.ts:57-125]() to ensure the crawl is permitted for the specified User-Agent.

### Snapshot Iteration and Caching
The `CrawlerHost` listens for `index-snapshot` events to determine if a result is eligible for caching [src/api/crawler.ts:131]().
- **Cache Ineligibility**: Snapshots are not cached if they contain privacy-sensitive data (cookies), use `private` mode, or use injected scripts [src/api/crawler.ts:148-155]().
- **Content Quality**: Snapshots that never reached `mutationIdle` (likely due to timeouts) or those with fewer than 200 tokens (lite analysis via `jsdomControl.analyzeHTMLTextLite`) are generally excluded from the index [src/api/crawler.ts:159-170]().

### Token Estimation and Rate Limiting
`CrawlerHost` utilizes `countGPTToken` (aliased as `estimateToken`) to calculate the token count of the resulting content [src/api/crawler.ts:43]().

### Binary and Document Extraction
When the engine returns a snapshot that contains binary data, `CrawlerHost` routes the data through `BinaryExtractorService` [src/api/crawler.ts:59]().
- **MIME Detection**: Uses `detectBuff` to identify file types if the header is missing [src/api/crawler.ts:61]().
- **Extraction**: Delegates to specialized extractors to convert binary blobs into structured `PageSnapshot` objects [src/api/crawler.ts:126]().

### Bogo Sites Handling
The `BogoSitesControl` service allows the orchestrator to offload requests for specific domains to external specialized handlers [src/services/bogo-sites.ts:31](). It synchronizes regex-based handlers from a resort origin [src/services/bogo-sites.ts:50-58]() and attempts to `access` problematic URLs through these clients before falling back to standard engines [src/services/bogo-sites.ts:87-103]().

## Class Interaction Diagram

This diagram shows the dependency injection and service relationships within the `CrawlerHost` context.

```mermaid
classDiagram
    class CrawlerHost {
        +crawl(url, options)
        +cacheRetentionMs
        -globalLogger: GlobalLogger
        -puppeteerControl: PuppeteerControl
        -curlControl: CurlControl
        -storageLayer: StorageLayer
        -bogoSitesControl: BogoSitesControl
    }
    class BogoSitesControl {
        +attempt(url)
        +synchronizeHandlers()
    }
    class RobotsTxtService {
        +assertAccessAllowed(url, ua)
    }
    class SnapshotFormatter {
        +format(snapshot, options)
    }
    class BinaryExtractorService {
        +extract(blob, mime)
    }
    class CFBrowserRendering {
        +fetchContent(url)
    }

    CrawlerHost --> BogoSitesControl : Handles specific domains
    CrawlerHost --> RobotsTxtService : Checks Policy
    CrawlerHost --> PuppeteerControl : Browser Scrape
    CrawlerHost --> CurlControl : HTTP Scrape
    CrawlerHost --> CFBrowserRendering : Cloudflare Workers
    CrawlerHost --> SnapshotFormatter : Markdown/Text generation
    CrawlerHost --> BinaryExtractorService : Handles PDFs/Docs
```
Sources: [src/api/crawler.ts:110-128](), [src/services/bogo-sites.ts:31-45](), [src/api/crawler.ts:27-28](), [src/services/cf-browser-rendering.ts:10-13]()

## Error Taxonomy in Orchestration

The orchestrator maps internal failures to specific `ApplicationError` subclasses defined in `src/services/errors.ts`:

- **ServiceBadAttemptError**: Thrown when a crawl fails due to remote server issues or connection timeouts [src/services/errors.ts:18]().
- **SecurityCompromiseError**: Triggered for illegal IP access or protocol violations [src/services/errors.ts:45]().
- **BudgetExceededError**: Triggered when token limits or credit limits are reached [src/services/errors.ts:39]().
- **RateLimitTriggeredError**: Includes `Retry-After` headers for protocol-level backoff [src/services/errors.ts:63-86]().
- **ServiceNodeResourceDrainError**: Thrown when external dependencies like Cloudflare Browser Rendering are at capacity [src/services/cf-browser-rendering.ts:42]().

Sources: [src/api/crawler.ts:36-41](), [src/services/errors.ts:1-87](), [src/services/cf-browser-rendering.ts:42]()

---

# Page: Browser Automation (Puppeteer)

# Browser Automation (Puppeteer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/minimal-stealth.js](src/services/minimal-stealth.js)
- [src/services/puppeteer.ts](src/services/puppeteer.ts)
- [src/services/serp/puppeteer.ts](src/services/serp/puppeteer.ts)

</details>



The Jina Reader project utilizes Puppeteer to manage headless Chrome instances for high-fidelity web scraping. This system is designed to handle complex Single Page Applications (SPAs), bypass bot detection, and extract content from modern web features like Shadow DOM and lazy-loaded elements.

## PuppeteerControl

`PuppeteerControl` is the primary service responsible for managing the lifecycle of browser instances and pages. It implements a robust pipeline for request interception, stealth execution, and content extraction.

### Browser Lifecycle and Page Pooling
`PuppeteerControl` maintains a singleton browser instance that is initialized lazily. It handles resource exhaustion by monitoring for crashes or resource drains and provides a mechanism for graceful teardown via the `Finalizer`.

*   **Initialization**: The browser is launched with specific flags to disable sandboxing and shared memory limitations, which improves stability in Docker environments [src/services/puppeteer.ts:466-487]().
*   **Resource Management**: The service monitors for `ServiceNodeResourceDrainError` and `ServiceCrashedError`. If the browser disconnects or crashes, the service attempts to restart it [src/services/puppeteer.ts:503-518]().
*   **Page Cleanup**: Pages are created and destroyed per request to ensure isolation, with explicit timeouts and error handling [src/services/puppeteer.ts:553-575]().
*   **Teardown**: The service registers a cleanup task with the `Finalizer` to ensure the browser process is terminated when the service stops [src/services/puppeteer.ts:536-542]().

### Request Interception Pipeline
To optimize performance and maintain stealth, `PuppeteerControl` implements a sophisticated request interception layer using `page.setRequestInterception(true)`.

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Sideloading** | Injects pre-fetched content (impersonation) or hints into the browser's network layer to avoid redundant network calls. | [src/services/puppeteer.ts:119-137]() |
| **Resource Filtering** | Blocks unnecessary resources (images, fonts, media) unless explicitly required to save bandwidth and speed up rendering. | [src/services/puppeteer.ts:607-640]() |
| **Proxy Routing** | Routes requests through specified proxies at the page level. | [src/services/puppeteer.ts:585-603]() |
| **Header Orchestration** | Manages `User-Agent`, `Referer`, and custom `X-` headers. | [src/services/puppeteer.ts:109-113]() |

### The `scrap()` AsyncGenerator
The core extraction logic resides in the `scrap()` method, which returns an `AsyncGenerator<PageSnapshot>`. This allows the system to yield intermediate states of a page (e.g., after initial load, then after DOM mutations) as it loads.

1.  **Page Provisioning**: Calls `_provisionPage()` to set viewport, user agent, and cookies [src/services/puppeteer.ts:553-583]().
2.  **Script Injection**: Injects stealth scripts (`minimalStealth`), mutation observers, and scroll simulators before navigation [src/services/puppeteer.ts:643-653]().
3.  **Navigation**: Navigates to the target URL using `page.goto()` with a configurable timeout [src/services/puppeteer.ts:655-667]().
4.  **Wait Logic**: Supports waiting for specific selectors or a "mutation idle" state where the DOM stops changing [src/services/puppeteer.ts:672-700]().
5.  **Snapshot Generation**: Captures HTML, text, screenshots, and metadata into a `PageSnapshot` object [src/services/puppeteer.ts:61-96]().

### System Architecture Diagram: Puppeteer Workflow

The following diagram illustrates the flow from a crawl request to the generated snapshot.

"Puppeteer Execution Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Request"]
    end

    subgraph "Code Entity Space: PuppeteerControl"
        B["scrap(url, options)"]
        C["_provisionPage()"]
        D["Request Interception"]
        E["Navigation & Wait"]
        F["DOM Processing Scripts"]
        G["PageSnapshot Generator"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> B
    
    subgraph "Injected Scripts"
        F1["minimalStealth()"]
        F2["SIMULATE_SCROLL"]
        F3["MUTATION_IDLE_WATCH"]
        F4["Shadow DOM Expansion"]
    end
    F --- F1
    F --- F2
    F --- F3
    F --- F4
```
Sources: [src/services/puppeteer.ts:544-550](), [src/services/puppeteer.ts:141-146](), [src/services/puppeteer.ts:22-22](), [src/services/puppeteer.ts:61-96]()

## Advanced Automation Features

### Stealth and Evasion
The system uses a `minimalStealth()` script [src/services/minimal-stealth.js:3-15]() that is injected into every page and frame. This script patches sensitive browser APIs (like `navigator.webdriver`) to prevent detection by anti-bot services. It includes utilities to strip proxy traces from error stacks to prevent the browser environment from leaking internal implementation details [src/services/minimal-stealth.js:75-120]().

### Shadow DOM and Mutation Detection
*   **Shadow DOM Expansion**: A specialized script traverses the DOM and flattens Shadow Roots into the main document to ensure that content inside web components is visible to the LLM [src/services/puppeteer.ts:68-68]().
*   **Mutation-Idle Detection**: Instead of waiting for a fixed timer, the system uses a `MutationObserver` in the browser context. It triggers a `mutationIdle` event when no DOM changes have occurred for a specific threshold (default 200ms) [src/services/puppeteer.ts:148-171]().
*   **Scroll Simulation**: To trigger lazy-loading of images and content, the system injects a `simulateScroll` function that mocks `IntersectionObserver` entries, making the page believe elements have entered the viewport without actual pixel movement [src/services/puppeteer.ts:141-215]().

### SERPSpecializedPuppeteerControl
For search engine results, `SERPSpecializedPuppeteerControl` provides a tuned environment. It includes specific logic for handling Google and Bing consent popups and specialized wait conditions for search result containers [src/services/serp/puppeteer.ts:4-12](). It overrides the `scrap()` method to include SERP-specific cleanup and wait logic [src/services/serp/puppeteer.ts:245-280]().

## Data Flow: Code Entities

This diagram maps the primary classes and their interactions during a browser-based crawl.

"Browser Automation Entity Mapping"
```mermaid
graph LR
    subgraph "External Services"
        Chrome["Headless Chrome Binary"]
    end

    subgraph "Service Layer"
        PC["PuppeteerControl"]
        SPC["SERPSpecializedPuppeteerControl"]
        CC["CurlControl"]
        JD["JSDomControl"]
    end

    subgraph "Data Structures"
        PS["PageSnapshot"]
        SO["ScrappingOptions"]
    end

    PC -- "manages" --> Chrome
    PC -- "uses" --> CC
    SPC -- "extends/uses" --> PC
    PC -- "produces" --> PS
    JD -- "narrows" --> PS
    SO -- "configures" --> PC
    
    PC -- "injects" --> MS["minimalStealth()"]
```
Sources: [src/services/puppeteer.ts:6-25](), [src/services/serp/puppeteer.ts:4-22](), [src/services/curl.ts:1-10]()

## Key Implementation Details

### JSDomControl Integration
While Puppeteer handles the initial rendering, `JSDomControl` is often used to "narrow" the snapshot. It uses `linkedom` to parse the HTML captured by Puppeteer and applies selectors or removes unwanted elements in a separate thread.

### Page Snapshot Structure
The `PageSnapshot` interface is the standard data exchange format between the browser and the formatting pipeline.

| Property | Type | Purpose |
| :--- | :--- | :--- |
| `html` | `string` | The raw outerHTML of the page [src/services/puppeteer.ts:66-66](). |
| `shadowExpanded` | `string` | HTML with Shadow DOMs hoisted into the light DOM [src/services/puppeteer.ts:68-68](). |
| `imgs` | `ImgBrief[]` | Metadata and buffers for discovered images [src/services/puppeteer.ts:31-40](). |
| `lastMutationIdle` | `number` | Timestamp of the last detected DOM stability [src/services/puppeteer.ts:84-84](). |
| `blobs` | `BlobDesc[]` | References to binary files discovered during navigation [src/services/puppeteer.ts:55-59](). |

Sources: [src/services/puppeteer.ts:61-96]()

### Error Handling
The service maps Puppeteer-specific errors to internal error classes:
*   `TimeoutError` from Puppeteer is caught and converted into structured logs or retries [src/services/puppeteer.ts:10-10]().
*   `SecurityCompromiseError` is thrown if navigation is redirected to unsafe protocols or internal IPs [src/services/puppeteer.ts:23-23]().
*   `ServiceNodeResourceDrainError` is triggered if the system detects the browser is consuming excessive memory or CPU [src/services/puppeteer.ts:23-23]().
*   `ServiceCrashedError` is used when the browser process becomes unresponsive [src/services/puppeteer.ts:23-23]().

Sources: [src/services/puppeteer.ts:1-25](), [src/services/serp/puppeteer.ts:1-22]()

---

# Page: HTTP Fetching (CurlControl)

# HTTP Fetching (CurlControl)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/cf-browser-rendering.ts](src/services/cf-browser-rendering.ts)
- [src/services/curl.ts](src/services/curl.ts)
- [src/services/errors.ts](src/services/errors.ts)

</details>



The `CurlControl` service provides a high-stealth HTTP fetching mechanism designed to bypass anti-bot protections that target standard library fingerprints. It leverages `libcurl-impersonate` to mimic the TLS and HTTP/2 fingerprints of modern web browsers (primarily Google Chrome) while providing granular control over headers, redirects, and resource management.

## Overview

`CurlControl` is used as an alternative to `PuppeteerControl` for scenarios where full browser rendering is unnecessary but high-fidelity request impersonation is required. It manages the lifecycle of `libcurl` handles, handles complex cookie logic, and maps native curl errors to internal system errors.

### Key Capabilities
- **TLS Fingerprinting**: Uses `libcurl-impersonate` to match JA3, JA4, and Akamai fingerprints of Chrome [src/services/curl.ts:68-75]().
- **Header Orchestration**: Automatically generates and mixes browser-specific headers (e.g., `sec-ch-ua`, `Sec-Fetch-Mode`) with user-provided headers [src/services/curl.ts:92-122]().
- **Stream Management**: Supports streaming responses to handle large files without exhausting memory [src/services/curl.ts:137-140]().
- **Sideloading**: Injects custom scripts or styles into the fetched content, primarily used for SERP scraping and specialized extraction [src/services/curl.ts:246-248]().

---

## Request Lifecycle and Data Flow

The primary entry point for fetching is `fetch()`, which wraps the streaming logic in a higher-level interface that handles redirects, retries, and proxy allocation.

### Fetch Flow Diagram
The following diagram illustrates the transition from a URL request to a `FancyFile` object.

"CurlControl Fetch Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Request["User Request (URL)"]
        Output["Processed Content (FancyFile)"]
    end

    subgraph "Code Entity Space"
        CC["CurlControl.fetch()"]
        UTS["CurlControl.urlToStream()"]
        LCI["libcurl-impersonate (Native)"]
        FF["FancyFile"]
        TFM["TempFileManager"]
        BHD["BlackHoleDetector"]
    end

    Request --> CC
    CC --> UTS
    UTS --> LCI
    LCI -- "Stream Data" --> UTS
    UTS -- "Readable Stream" --> CC
    CC -- "Write to Temp" --> TFM
    TFM -- "Buffer/Path" --> FF
    CC -- "Network Check" --> BHD
    FF --> Output
```
Sources: [src/services/curl.ts:205-274](), [src/services/curl.ts:127-185](), [src/services/curl.ts:18-18]()

---

## Core Implementation Details

### Browser Impersonation
The `impersonateChrome` method configures the service to mimic specific browser versions. It calculates the `User-Agent` and sets the `impersonateCfg` used by the underlying curl handle.

```typescript
// Example of fingerprint configuration
this.impersonateCfg = getChromeConfig({
    version: this.chromeVersion,
    fingerprint: {
        ja3: '772,4865-4866-4867-49195-49199-49196-49200-52393-52392-49171-49172-156-157-47-53,23-0-45-17613-65281-18-43-65037-5-51-16-10-27-13-35-11,4588-29-23-24,0',
        ja4: 't13d1514h2_002f,0035,009c,009d,1301,1302,1303,c013,c014,c02b,c02c,c02f,c030,cca8,cca9_0005,000a,000b,000d,0012,0017,001b,0023,002b,002d,0033,44cd,fe0d,ff01_0401,0403,0501,0503,0601,0804,0805,0806',
        akami: '1:65536;2:0;4:6291456;6:262144|15663105|0|m,a,s,p'
    }
});
```
Sources: [src/services/curl.ts:64-76]()

### Header Orchestration
The `curlImpersonateHeader` function ensures that requests appear legitimate by adding mandatory browser headers. It intelligently merges these with `extraHeaders` provided in `CURLScrappingOptions` [src/services/curl.ts:78-125]().

| Header | Purpose |
| :--- | :--- |
| `sec-ch-ua` | Client Hints for browser versioning [src/services/curl.ts:93]() |
| `sec-ch-ua-platform` | Identifies the OS platform (e.g., macOS, Windows) [src/services/curl.ts:95]() |
| `Sec-Fetch-Mode` | Set to `navigate` to mimic top-level document requests [src/services/curl.ts:100]() |
| `Accept` | Mimics standard browser content negotiation [src/services/curl.ts:98]() |

### Resource Management (FancyFile)
To handle large downloads and binary content efficiently, `CurlControl` uses `FancyFile`.
1. **Streaming**: `urlToStream` returns a `Readable` stream using `CurlFeature.StreamResponse` [src/services/curl.ts:128-137]().
2. **Size Limiting**: The service monitors the stream size and throws `TargetFileTooLargeError` if the `maxSize` (default 30MB) is exceeded [src/services/curl.ts:24-25](), [src/services/curl.ts:255-258]().
3. **Temporary Storage**: Downloaded content is piped into a temporary file via `TempFileManager` [src/services/curl.ts:249-251]().

---

## Error Mapping

`CurlControl` translates native `CurlCode` and HTTP status codes into internal exception classes to allow the `CrawlerHost` to make informed decisions about retries or engine switching.

| Native Condition | Internal Error Class | Description |
| :--- | :--- | :--- |
| `CurlCode.CURLE_COULDNT_RESOLVE_HOST` | `ServiceBadAttemptError` | DNS failure [src/services/curl.ts:175]() |
| `CurlCode.CURLE_OPERATION_TIMEDOUT` | `ServiceBadAttemptError` | Request timeout [src/services/curl.ts:176]() |
| `403 Forbidden` | `ServiceBadApproachError` | Access denied, potentially blocked [src/services/curl.ts:227]() |
| `429 Too Many Requests` | `RateLimitTriggeredError` | Upstream rate limiting [src/services/curl.ts:233]() |

Sources: [src/services/curl.ts:174-183](), [src/services/curl.ts:225-244](), [src/services/errors.ts:18-21](), [src/services/errors.ts:63-63]()

---

## Internal Class Structure

The following diagram maps the `CurlControl` class to its dependencies and the primary data structures it interacts with.

"CurlControl Class Architecture"
```mermaid
classDiagram
    class CurlControl {
        +ua: string
        +chromeVersion: string
        +impersonateChrome(ua: string)
        +fetch(url: URL, opts: CURLScrappingOptions) FancyFile
        +urlToStream(url: URL, opts: CURLScrappingOptions)
        -curlImpersonateHeader(curl: Curl, headers: object)
    }

    class CURLScrappingOptions {
        +method: string
        +body: string
        +maxSize: number
        +extraHeaders: object
    }

    class FancyFile {
        +buffer: Buffer
        +path: string
        +contentType: string
    }

    class TempFileManager {
        +createTempFile()
    }

    class BlackHoleDetector {
        +incomingRequest()
        +doneWithRequest()
    }

    CurlControl ..> CURLScrappingOptions : uses
    CurlControl --> TempFileManager : manages files
    CurlControl --> BlackHoleDetector : validates network
    CurlControl --|> FancyFile : produces
```
Sources: [src/services/curl.ts:21-30](), [src/services/curl.ts:43-48](), [src/services/curl.ts:205-210](), [src/services/curl.ts:11-11]()

---

## Redirect Handling
Unlike standard browser behavior, `CurlControl` manually handles redirects when `FOLLOWLOCATION` is set to `false` [src/services/curl.ts:139](). It tracks the redirect chain and updates the `cookies` and `referer` for subsequent requests [src/services/curl.ts:212-223](). This prevents redirect loops and allows the system to capture intermediate headers and cookies using `set-cookie-parser` [src/services/curl.ts:6]().

Sources: [src/services/curl.ts:27-28](), [src/services/curl.ts:212-224](), [src/services/curl.ts:154-172]()

---

# Page: Content Formatting and Snapshot Processing

# Content Formatting and Snapshot Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dto/turndown-tweakable-options.ts](src/dto/turndown-tweakable-options.ts)
- [src/services/alt-text.ts](src/services/alt-text.ts)
- [src/services/canvas.ts](src/services/canvas.ts)
- [src/services/jsdom.ts](src/services/jsdom.ts)
- [src/services/markify.ts](src/services/markify.ts)
- [src/services/snapshot-formatter.ts](src/services/snapshot-formatter.ts)
- [src/utils/encoding.ts](src/utils/encoding.ts)
- [src/utils/misc.ts](src/utils/misc.ts)

</details>



This page details the transformation pipeline that converts raw `PageSnapshot` objects (captured via Puppeteer or Curl) into structured, LLM-friendly formats such as Markdown, clean HTML, or plain text.

## Overview

The transformation process is managed primarily by the `SnapshotFormatter`. It orchestrates several specialized services to narrow the DOM, extract core content, generate image descriptions, and convert HTML to Markdown.

### Data Flow Transformation

The following diagram illustrates how a raw snapshot moves through the system to become a `FormattedPageDto`.

Title: Content Transformation Pipeline
```mermaid
graph TD
    subgraph "Raw Input Space"
        A["PageSnapshot"] --> B["SnapshotFormatter.formatSnapshot()"]
    end

    subgraph "Processing Space (Code Entities)"
        B --> C["JSDomControl.narrowSnapshot()"]
        C --> D["JSDomControl.actualNarrowSnapshot()"]
        D --> E["linkedom.parseHTML()"]
        E --> F["Readability (Content Extraction)"]
        F --> G["MarkifyService.markify()"]
        G --> H["AltTextService.getAltText()"]
    end

    subgraph "Output Space"
        H --> I["FormattedPageDto"]
        I --> J["FormattedPageDto.textRepresentation"]
    end

    style A fill:none,stroke-width:2px
    style J fill:none,stroke-width:2px
```
Sources: [src/services/snapshot-formatter.ts:211-218](), [src/services/jsdom.ts:35-57](), [src/services/jsdom.ts:63-63](), [src/services/snapshot-formatter.ts:61-183](), [src/services/alt-text.ts:116-116]()

---

## SnapshotFormatter

The `SnapshotFormatter` is the central orchestrator for content processing. It is a `@singleton` service that utilizes `@Threaded` methods to perform heavy DOM manipulation and string processing outside the main event loop [src/services/snapshot-formatter.ts:191-211]().

### Key Responsibilities:
- **Format Routing**: Dispatches processing based on the requested `mode` (markdown, html, text, screenshot, or pageshot) [src/services/snapshot-formatter.ts:212-223]().
- **General Snapshot Routine**: Handles the initial extraction of `documentElement` and basic metadata using `generalSnapshotRoutine` [src/services/snapshot-formatter.ts:217-217]().
- **Token Budgeting**: Trims content to fit within LLM token limits using `tokenTrim` and `countGPTToken` [src/utils/openai.ts:44-96]().
- **Metadata Aggregation**: Collects page titles, descriptions, and published times from the processed DOM to populate the `FormattedPageDto` [src/services/snapshot-formatter.ts:61-114]().

Sources: [src/services/snapshot-formatter.ts:191-223](), [src/services/snapshot-formatter.ts:61-114](), [src/utils/openai.ts:44-96]()

---

## JSDomControl and DOM Narrowing

`JSDomControl` uses `linkedom` (a lightweight alternative to JSDom) to parse and manipulate the HTML structure [src/services/jsdom.ts:14-31]().

### Narrowing Logic
The `narrowSnapshot` method applies filters based on `ExtraScrappingOptions`:
1. **Selector Filtering**: `targetSelector` keeps only specific elements, while `removeSelector` strips unwanted ones (e.g., ads, nav) [src/services/jsdom.ts:104-131]().
2. **Shadow DOM Expansion**: If `withShadowDom` is enabled, it uses the `shadowExpanded` tree captured during the browser phase [src/services/jsdom.ts:60-62]().
3. **Iframe Injection**: Can inline iframe content from `childFrames` or represent it as quoted text blocks via the `withIframe` option [src/services/jsdom.ts:69-102]().
4. **Readability**: Integrates `@mozilla/readability` to extract the "main" article content, stripping sidebars and footers [src/services/jsdom.ts:5-5]().

Sources: [src/services/jsdom.ts:1-131](), [src/services/jsdom.ts:5-5]()

---

## MarkifyService (HTML to Markdown)

The `MarkifyService` is a custom implementation for converting DOM elements into Markdown, optimized for LLM readability. Unlike standard Turndown, it uses a functional mapping (`fnMap`) to handle different tags [src/services/markify.ts:116-124]().

### Features:
- **Tweakable Options**: Supports `TurnDownTweakableOptions` which allow users to configure heading styles (`atx` vs `setext`), link styles (`inlined`, `referenced`, or `discarded`), and delimiters [src/dto/turndown-tweakable-options.ts:6-48]().
- **Rule-Based Processing**: Maps HTML tags to specific processing functions like `processHeading`, `processAnchor`, and `processImage` [src/services/markify.ts:67-114]().
- **Math and GFM Support**: Includes specialized handling for MathML (via `MathMLToLaTeX`) and GitHub Flavored Markdown tables [src/services/markify.ts:1-1(), 102-114]().
- **Link/Image Tracking**: Maintains internal arrays of `links` and `images` discovered during the conversion process [src/services/markify.ts:42-50]().

Title: Markify Internal Logic
```mermaid
graph LR
    subgraph "MarkifyService"
        A["markify(element)"] --> B["processNode(element)"]
        B --> C{"Tag Type?"}
        C -- "h1-h6" --> D["processHeading"]
        C -- "a" --> E["processAnchor"]
        C -- "img" --> F["processImage"]
        C -- "table" --> G["processTable"]
        D & E & F & G --> H["Markdown String"]
    end
```
Sources: [src/services/markify.ts:150-173](), [src/services/markify.ts:67-114](), [src/dto/turndown-tweakable-options.ts:1-61]()

---

## AltTextService and Vision Integration

The `AltTextService` handles image description generation, crucial for providing context to LLMs when processing visual content.

- **VLM Integration**: Uses `ImageInterrogationManager` to call Vision Language Models (e.g., Gemini 2.0 Flash Lite) [src/services/alt-text.ts:22-30]().
- **Canvas Processing**: Resizes images using `CanvasService` to fit within a 1024px square box before interrogation to optimize performance and token usage [src/services/alt-text.ts:57-58]().
- **SVG Handling**: Automatically converts SVGs to PNGs via `svg2png-wasm` before processing [src/services/canvas.ts:49-62(), 112-113]().
- **Caching**: Generated captions are cached in the `StorageLayer` using the `ImgAlt` model to avoid redundant LLM calls [src/services/alt-text.ts:151-155]().

Sources: [src/services/alt-text.ts:17-160](), [src/services/canvas.ts:49-113]()

---

## Contextual Chunking

For very long pages, `SnapshotFormatter` provides structured chunking to facilitate RAG (Retrieval-Augmented Generation) workflows.

Title: Markdown Chunking Logic
| Strategy | Implementation | Description |
| :--- | :--- | :--- |
| **Header-based** | `mdChunkingRegExp` | Splits by `\n(?=#{1,6} )`. Each chunk starts with a markdown header [src/services/snapshot-formatter.ts:189](). |
| **Hierarchical** | `ChunkNode` | Creates a tree structure where chunks know their parents, levels, and cleaned titles [src/services/snapshot-formatter.ts:23-30](). |
| **Representation** | `textRepresentation` | Joins chunks with the `\u001d` (Group Separator) character for clear delimitation in output [src/services/snapshot-formatter.ts:131-133](). |

Sources: [src/services/snapshot-formatter.ts:23-30](), [src/services/snapshot-formatter.ts:131-133](), [src/services/snapshot-formatter.ts:189-189]()

---

## Safety and Guardrails

The processing pipeline includes several guardrails to ensure output quality and system security:

1. **Encoding Detection**: `decodeFileStream` and `readBlob` utilize `TextDecoderStream` to handle various character encodings correctly, defaulting to `utf-8` [src/utils/encoding.ts:11-55]().
2. **Attribute Cleaning**: `cleanAttribute` is used during formatting to sanitize metadata and URL strings by collapsing excessive whitespace and newlines [src/utils/misc.ts:3-5]().
3. **URL Validation**: `tryDecodeURIComponent` ensures that URI components are safely decoded or identified as invalid early in the pipeline [src/utils/misc.ts:8-18]().

Sources: [src/utils/encoding.ts:11-55](), [src/utils/misc.ts:3-18]()

---

# Page: Binary and Document Extraction

# Binary and Document Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/misc.ts](src/services/misc.ts)
- [src/services/pdf-extract.ts](src/services/pdf-extract.ts)
- [src/utils/ip.ts](src/utils/ip.ts)

</details>



This page describes how the Jina Reader system handles non-HTML content. While the primary pipeline is optimized for web scraping, the system includes specialized extractors for PDF files and Microsoft Office documents (DOCX, XLSX, PPTX) to ensure they are converted into clean, LLM-friendly Markdown.

## Overview of Binary Handling

When a URL points to a binary resource rather than an HTML page, the system routes the request through the `BinaryExtractorService`. This service selects the appropriate extraction strategy based on the MIME type or file extension.

The high-level flow for binary extraction is:
1.  **Detection**: The crawler identifies a binary MIME type (e.g., `application/pdf`) or a file extension.
2.  **Routing**: The blob is passed to `createSnapshotFromBlob` [src/services/binary-extractor.ts:44-120]().
3.  **Transformation**: The extractor parses the binary format and generates a `PageSnapshot` object containing structured text and metadata.
4.  **Formatting**: The resulting snapshot is processed by the standard formatting pipeline to produce Markdown.

### System Mapping: Binary Extraction Flow

The following diagram maps the logical extraction steps to the specific code entities responsible for them.

"Binary Extraction Architecture"
```mermaid
graph TD
    subgraph "Crawler Orchestration"
        A["CrawlerHost"] -- "Identifies Binary" --> B["BinaryExtractorService.createSnapshotFromBlob"]
    end

    subgraph "Specialized Extractors"
        B -- "MIME: application/pdf" --> C["PDFExtractor"]
        B -- "MIME: Office Docs" --> D["SOffice Service"]
        B -- "MIME: Image" --> E["AltTextService"]
    end

    subgraph "Implementation Details"
        C -- "Uses" --> C1["pdfjs-dist/legacy/build/pdf.mjs"]
        C -- "Layout Analysis" --> C2["calcArticleHeightsStats"]
        D -- "CLI Execution" --> D1["LibreOffice (soffice)"]
        E -- "VLM Inference" --> E1["ImageInterrogationManager"]
    end

    subgraph "Output Generation"
        C1 & D1 & E1 --> F["PageSnapshot"]
        F --> G["SnapshotFormatter"]
    end
```
**Sources:** [src/services/binary-extractor.ts:22-36](), [src/services/pdf-extract.ts:56-76](), [src/services/soffice.ts:14-26](), [src/services/alt-text.ts:17-33]()

---

## PDF Extraction (PDFExtractor)

The `PDFExtractor` class handles PDF documents using the `pdfjs-dist` library. Unlike simple text dumpers, it performs a heuristic layout analysis to reconstruct document hierarchy (headings vs. body text) based on font metrics.

### Key Implementation Details
-   **Initialization**: It loads the legacy build of `pdfjs-dist` to ensure compatibility with Node.js environments [src/services/pdf-extract.ts:18-18](). It also resolves character maps (`cmaps`) from the package directory [src/services/pdf-extract.ts:19-19]().
-   **Heuristic Layout Analysis**: The service calculates font height statistics across the document to distinguish between headers and paragraphs [src/services/pdf-extract.ts:100-112]().
    -   **H1**: Text height > Average + 3 * Standard Deviation [src/services/pdf-extract.ts:142-144]().
    -   **H2**: Text height > Average + 2 * Standard Deviation [src/services/pdf-extract.ts:144-146]().
    -   **Appendix**: Text that is significantly smaller than average or rotated by more than 35 degrees [src/services/pdf-extract.ts:146-157]().
-   **Rotation Detection**: It uses the PDF transform matrix to detect vertical or angled text (using `Math.atan2`), which is typically metadata or margin notes, and marks it as "appendix" [src/services/pdf-extract.ts:29-45]().

### PDF Data Flow
"PDF Text to Markdown Pipeline"
```mermaid
sequenceDiagram
    participant BE as "BinaryExtractorService"
    participant PE as "PDFExtractor"
    participant JS as "pdfjs-dist"

    BE->>PE: "extractRendered(pdfFilePath)"
    PE->>JS: "getDocument(pdfBuffer)"
    JS-->>PE: "PDFDocumentProxy"
    loop "Every Page"
        PE->>JS: "getTextContent()"
        PE->>PE: "calcArticleHeightsStats()"
        PE->>PE: "digestTextItems()"
    end
    PE->>PE: "Reconstruct Markdown Structure"
    PE-->>BE: "ExtractedPDF { content, meta, text }"
```
**Sources:** [src/services/pdf-extract.ts:114-170](), [src/services/pdf-extract.ts:56-69](), [src/services/pdf-extract.ts:100-112]()

---

## Office Document Extraction (SOffice)

For Microsoft Office formats (`.docx`, `.xlsx`, `.pptx`), the system relies on **LibreOffice** (specifically the `soffice` binary) to perform headless conversion via the `SOffice` service.

-   **Supported Types**: Includes legacy (`.doc`, `.xls`, `.ppt`) and modern XML-based (`.docx`, `.xlsx`, `.pptx`) formats [src/services/soffice.ts:38-49]().
-   **Conversion Process**: 
    -   Uses `spawn` to run `soffice --headless --convert-to` [src/services/soffice.ts:51-53]().
    -   Calculations (XLSX) are converted first to HTML/XHTML and then to PDF for accurate layout and text extraction [src/services/soffice.ts:109-142]().
    -   The system captures `stdout` and `stderr` via `AsyncLocalContext.bridged` to maintain request tracing [src/services/soffice.ts:54-67]().
-   **Temporary Storage**: The `TempFileManager` is used to allocate paths for the binary blobs and the resulting output directories [src/services/binary-extractor.ts:102-108](). These paths are bound to the request context for automatic cleanup.

**Sources:** [src/services/soffice.ts:51-100](), [src/services/binary-extractor.ts:102-108]()

---

## Binary Extractor Service Logic

The `BinaryExtractorService` acts as the primary router for non-HTML content.

### createSnapshotFromBlob
This function takes a `Blob` and determines the processing path:
1.  **Text/JSON Handling**: If the MIME type is `text/*` or `application/json`, it reads the blob using `readBlob` with detected or default encoding (UTF-8) [src/services/binary-extractor.ts:68-91]().
2.  **Binary Routing**: For true binaries, it writes the blob to a temporary file and calls `localFileToSnapshot` [src/services/binary-extractor.ts:101-119]().
3.  **MIME Correction**: The `argumentContentType` helper maps file extensions to MIME types if the provided `contentType` is generic (e.g., `application/octet-stream`) [src/services/binary-extractor.ts:122-165]().

### Image Handling and Alt-Text
When an image is encountered as a primary resource:
-   The `AltTextService` can generate descriptions using Vision Language Models (VLMs) like Gemini [src/services/alt-text.ts:22-45]().
-   It uses `CanvasService` to resize images to a 1024px square box before interrogation to optimize token usage [src/services/alt-text.ts:57-58]().
-   Small images (under 64px) are automatically identified as logos or icons without VLM inference [src/services/alt-text.ts:54-56]().

**Sources:** [src/services/binary-extractor.ts:44-120](), [src/services/alt-text.ts:47-76](), [src/services/binary-extractor.ts:122-165]()

---

## Security and Validation

The `MiscService` provides critical validation for URLs, especially when handling binary resources that might trigger SSRF (Server-Side Request Forgery).

-   **Protocol Validation**: Only `http:`, `https:`, and `blob:` protocols are permitted [src/services/misc.ts:57-62]().
-   **Network Sanitization**: If `privateIpNotAcceptable` is enabled (production environments), the service prevents requests to `localhost` or non-public IP ranges [src/services/misc.ts:70-80]().
-   **DNS Resolution Check**: For non-IP hostnames, it performs a DNS lookup and verifies that the resolved addresses are not in restricted ranges [src/services/misc.ts:81-105]().

**Sources:** [src/services/misc.ts:57-105](), [src/utils/ip.ts:158-168]()

---

## Content-Type Routing Table

| MIME Type / Extension | Internal Handler | Output Strategy |
| :--- | :--- | :--- |
| `application/pdf` | `PDFExtractor` | Heuristic layout reconstruction to Markdown |
| `application/vnd.openxmlformats-*` | `SOffice` | Headless conversion to HTML/PDF then extracted |
| `text/plain`, `application/json` | `readBlob` | Wrapped in `<pre>` tags in the snapshot |
| `image/*` | `AltTextService` | VLM-generated caption as main content |

**Sources:** [src/services/binary-extractor.ts:122-165](), [src/services/binary-extractor.ts:68-91]()

---

# Page: Search Pipeline

# Search Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/searcher.ts](src/api/searcher.ts)
- [src/api/serp.ts](src/api/serp.ts)
- [src/services/serp/google.ts](src/services/serp/google.ts)

</details>



The Search Pipeline is responsible for transforming natural language queries into structured, enriched search results. It orchestrates the flow from query parsing and Search Engine Results Page (SERP) retrieval to deep content extraction via the crawling subsystem. This pipeline powers the `s.jina.ai` service.

The process begins at the `SearcherHost`, which manages a "search race" between different retrieval strategies, followed by a content enrichment phase where top search results are crawled in parallel to provide LLM-friendly markdown content instead of just snippets.

### High-Level Architecture

The search subsystem is built on a tiered architecture that separates query orchestration, provider abstraction, and raw scraping logic.

```mermaid
graph TD
    subgraph "SearcherHost_Orchestrator [src/api/searcher.ts]"
        A["SearcherHost.search()"] --> B["SearcherHost.cachedSearch()"]
        A --> C["SearcherHost.readerLocalSearch()"]
        B -.-> D["Search Race"]
        C -.-> D
    end

    subgraph "SerpHost_Abstraction [src/api/serp.ts]"
        D --> E["SerpHost.search()"]
        E --> F["Provider Selection"]
        F --> G["SerperSearchService / GoogleSERP / BingSERP"]
    end

    subgraph "Content_Enrichment [src/api/crawler.ts]"
        D --> H["CrawlerHost.crawl()"]
        H --> I["Markdown Output"]
    end

    Sources: [src/api/searcher.ts:106-180](), [src/api/serp.ts:118-186]()
```

### SearcherHost Orchestrator
The `SearcherHost` is the primary entry point for search requests [src/api/searcher.ts:50-50](). It handles complex query logic, including the coordination of multiple search providers and the subsequent crawling of discovered URLs.

Key responsibilities include:
*   **Query Dispatching**: Parsing incoming queries and applying explicit operators (like `site:`, `filetype:`, `intitle:`) via `GoogleSearchExplicitOperatorsDto` [src/api/searcher.ts:111-111](), [src/api/searcher.ts:173-174]().
*   **The Search Race**: Concurrently invoking `cachedSearch` (fetching from SERP providers) and `readerLocalSearch` (searching the internal index) using utilities like `raceAsyncGenerators` to ensure the fastest response [src/api/searcher.ts:23-23](), [src/api/searcher.ts:192-205]().
*   **Content Enrichment**: Using `CrawlerHost` to fetch and format the full content of the top results into Markdown [src/api/searcher.ts:12-12](), [src/api/searcher.ts:65-65]().
*   **Result Reorganization**: Filtering and qualifying results based on the `targetResultCount` (defaulting to 6) [src/api/searcher.ts:59-59]().

For details, see [SearcherHost Orchestrator](#4.1).

### SERP Provider Abstraction (SerpHost)
The `SerpHost` acts as a unified interface for various search engines [src/api/serp.ts:44-44](). It abstracts the differences between providers like Google and Bing, and handles low-level search concerns.

*   **Provider Selection**: Logic to choose between browser-based scraping (e.g., `GoogleSERP`, `BingSERP`) and API-based services (like `SerperGoogleSearchService` or `SerperBingSearchService`) [src/api/serp.ts:81-86]().
*   **Fallback Mechanism**: If a primary search fails or returns no results, the system can relax query terms or switch providers, especially for RTL languages [src/api/serp.ts:189-200]().
*   **Caching Tiers**: Implements a multi-stage cache (Valid vs. Stale) using `cacheValidMs` (1 hour) and `cacheRetentionMs` (7 days) to reduce latency and costs [src/api/serp.ts:47-49]().
*   **Localization**: Supports `gl` (country) and `hl` (language) parameters, validated against `WORLD_COUNTRIES` and `WORLD_LANGUAGES` [src/api/serp.ts:131-132](), [src/api/serp.ts:16-16]().

For details, see [SERP Provider Abstraction (SerpHost)](#4.2).

### SERP Scrapers and Serper Integration
The bottom layer of the pipeline consists of specific implementations for fetching search results. These range from direct API integrations to complex browser automation.

| Component | Description |
| :--- | :--- |
| `SerperGoogleSearchService` | Specific Serper.dev integration for Google results [src/services/serp/serper.ts:22-22](). |
| `SerperBingSearchService` | Specific Serper.dev integration for Bing results [src/services/serp/serper.ts:22-22](). |
| `BingSERP` | Browser-based scraper for Bing [src/api/serp.ts:24-24](). |
| `GoogleSERP` | Direct scraper for Google search results using a `contextPool` and GSA user agents [src/services/serp/google.ts:33-107](). |
| `CommonGoogleSERP` | Shared logic for standard Google result parsing [src/api/serp.ts:23-23](). |

For details, see [SERP Scrapers and Serper Integration](#4.3).

### Data Flow and Code Entities

The following diagram maps the conceptual search flow to the specific classes and methods that handle the data.

```mermaid
sequenceDiagram
    participant User
    participant SH as "SearcherHost [src/api/searcher.ts]"
    participant SPH as "SerpHost [src/api/serp.ts]"
    participant CH as "CrawlerHost [src/api/crawler.ts]"
    participant SL as "StorageLayer [src/db/noop-storage.ts]"

    User->>SH: search(q, crawlerOptions)
    SH->>SL: rateLimit(ctx, rpcReflect, auth)
    SH->>SPH: cachedSearch(variant, params)
    SPH->>SPH: providerSelection()
    SPH-->>SH: SERPResult[]
    loop For each Top Result
        SH->>CH: crawl(url, crawlOpts)
        CH-->>SH: PageSnapshot
    end
    SH->>SH: snapshotFormatter.format()
    SH-->>User: Markdown / JSON Results
```
Sources: [src/api/searcher.ts:49-76](), [src/api/serp.ts:44-90](), [src/api/searcher.ts:151-165]()

---

# Page: SearcherHost Orchestrator

# SearcherHost Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/searcher.ts](src/api/searcher.ts)
- [src/services/lm.ts](src/services/lm.ts)
- [src/services/serper-search.ts](src/services/serper-search.ts)

</details>



The `SearcherHost` is the central orchestrator for the search functionality (s.jina.ai). It manages the lifecycle of a search request, from query parsing and provider selection to concurrent content extraction and final result synthesis. Its primary goal is to provide high-quality, LLM-friendly search results by combining traditional Search Engine Results Pages (SERP) with deep content crawling.

## Core Responsibilities and Workflow

`SearcherHost` implements a "search race" strategy to minimize latency while maximizing content depth. It concurrently queries search engines and local caches, then kicks off a massive parallel enrichment phase where it crawls the top search results to extract their full text.

### High-Level Logic Flow
1.  **Query Normalization**: Parses the search query and applies explicit operators (e.g., `site:`, `filetype:`) using `GoogleSearchExplicitOperatorsDto` [src/api/searcher.ts:172-173]().
2.  **The Search Race**: Executes `cachedSearch` and `readerLocalSearch` (and potentially remote providers) in parallel using `raceAsyncGenerators` [src/api/searcher.ts:246-251]().
3.  **Content Enrichment**: For each discovered URL, it invokes `CrawlerHost.crawl()` to fetch and format the page content [src/api/searcher.ts:400-410]().
4.  **Qualification & Reorganization**: Filters results based on quality, removes duplicates, and organizes them into a structured response, often involving `JSDomControl` for DOM-based cleaning [src/api/searcher.ts:460-500]().
5.  **Accounting**: Reports usage and token charges via the `StorageLayer` [src/api/searcher.ts:161-164]().

### System Architecture Diagram
The following diagram maps the logical flow to the specific code entities involved in the search orchestration.

**Search Orchestration Entity Map**
```mermaid
graph TD
    subgraph "Entry Point [src/api/searcher.ts]"
        SearcherHost["SearcherHost.search()"]
    end

    subgraph "Search Execution"
        SearcherHost -->|"raceAsyncGenerators"| CachedSearch["SearcherHost.cachedSearch()"]
        SearcherHost -->|"raceAsyncGenerators"| LocalSearch["SearcherHost.readerLocalSearch()"]
        LocalSearch --> SerperGoogle["SerperGoogleSearchService"]
        LocalSearch --> SerperBing["SerperBingSearchService"]
        LocalSearch --> CommonGoogle["CommonGoogleSERP"]
    end

    subgraph "Content Enrichment"
        SearcherHost -->|"parallel map"| CrawlerHost["CrawlerHost.crawl()"]
        CrawlerHost --> SnapshotFormatter["SnapshotFormatter.format()"]
        SearcherHost --> LmControl["LmControl.readerLMMarkdownFromSnapshot()"]
    end

    subgraph "Persistence & Accounting"
        SearcherHost --> StorageLayer["StorageLayer.rateLimit()"]
        SearcherHost --> SERPResult["SERPResult (DB Model)"]
    end

    SearcherHost["src/api/searcher.ts:106"]
    CachedSearch["src/api/searcher.ts:318"]
    LocalSearch["src/api/searcher.ts:337"]
    CrawlerHost["src/api/crawler.ts:47"]
    SerperGoogle["src/services/serper-search.ts:17"]
    CommonGoogle["src/services/serp/common-serp.ts:10"]
    StorageLayer["src/db/noop-storage.ts:10"]
    LmControl["src/services/lm.ts:14"]
```
**Sources:** [src/api/searcher.ts:49-106](), [src/api/searcher.ts:246-251](), [src/api/searcher.ts:318](), [src/api/searcher.ts:337](), [src/services/serper-search.ts:17](), [src/services/lm.ts:14](), [src/db/noop-storage.ts:10]()

---

## The Search Race Strategy

To optimize for "Time to First Result," `SearcherHost` uses `raceAsyncGenerators` [src/api/searcher.ts:246-251]() to aggregate results from multiple sources as they arrive.

| Source | Implementation | Description |
| :--- | :--- | :--- |
| **Cache** | `cachedSearch` | Looks up the query hash in `SERPResult` model. Returns immediately if valid results exist [src/api/searcher.ts:318-335](). |
| **Local Providers** | `readerLocalSearch` | Uses internal scrapers (`BingSERP`, `GoogleSERP`) or the `Serper` services to get fresh links [src/api/searcher.ts:337-378](). |
| **Reasonable Delay** | `timeoutGenerator` | Ensures the race doesn't hang indefinitely if upstream providers are slow (default 25s) [src/api/searcher.ts:57](), [src/api/searcher.ts:249](). |

### Query Parsing and Operators
Before searching, the query is processed by `parseSearchQuery` [src/utils/search-query.ts:25]() to extract special tokens like `site:` or `-site:`. These are mapped to `queryMixins` which can be used for downstream filtering. Explicit operators provided in the request body are handled by `GoogleSearchExplicitOperatorsDto.addTo()` [src/services/serper-search.ts:177]().

**Sources:** [src/api/searcher.ts:246-251](), [src/api/searcher.ts:318](), [src/api/searcher.ts:337](), [src/services/serper-search.ts:177](), [src/utils/search-query.ts:25]()

---

## Content Enrichment and AI Integration

Once a list of URLs (`WebSearchEntry`) is obtained, `SearcherHost` attempts to "read" the content of the top results.

1.  **Concurrency Control**: It iterates through search results and triggers `this.crawler.crawl()` for each URL in parallel [src/api/searcher.ts:400-410]().
2.  **Options Propagation**: Search-level `CrawlerOptions` (like `respondWith`, `proxyCountry`, `respondTiming`) are passed down to the crawler [src/api/searcher.ts:131](), [src/api/searcher.ts:170-171]().
3.  **Favicon Collection**: If the `X-With-Favicons` header is present, `SearcherHost` sets a thread-local context to collect favicons during enrichment [src/api/searcher.ts:130-131]().
4.  **AI Refinement**: For high-quality extraction, the system can utilize `LmControl`. Functions like `readerLMMarkdownFromSnapshot` use models like `readerlm-v2` to extract main content from raw HTML snapshots [src/services/lm.ts:72-111]().
5.  **Vision Support**: `LmControl.geminiFromBrowserSnapshot` allows using multimodal models (e.g., Gemini) to convert a page screenshot and HTML into structured Markdown [src/services/lm.ts:32-70]().

**Sources:** [src/api/searcher.ts:130-131](), [src/api/searcher.ts:170](), [src/api/searcher.ts:400-410](), [src/services/lm.ts:32-111]()

---

## Usage and Token Accounting

`SearcherHost` integrates with the `StorageLayer` to enforce rate limits and track costs for search operations.

-   **Rate Limiting**: At the start of the `search` method, it calls `storageLayer.rateLimit(ctx, rpcReflect, auth)`. This returns the user identity and callback functions [src/api/searcher.ts:151-156]().
-   **Charge Calculation**: The `chargeAmount` is tracked and updated based on the search variant and complexity [src/api/searcher.ts:134]().
-   **Finalization**: Using `rpcReflect.finally()`, the service ensures that even if a request fails mid-way, the consumed tokens and usage statistics (specifically for `reader-search`) are reported back [src/api/searcher.ts:161-164]().

**Sources:** [src/api/searcher.ts:151-164](), [src/db/noop-storage.ts:10]()

---

## Data Flow: From Query to Markdown

The following sequence diagram illustrates the interaction between the `SearcherHost` and its core dependencies during a typical search request.

**Search Execution Sequence**
```mermaid
sequenceDiagram
    participant C as Client
    participant SH as SearcherHost
    participant SL as StorageLayer
    participant SS as SerperSearchService
    participant CH as CrawlerHost
    participant LM as LmControl

    C->>SH: GET /search?q=jina+ai
    SH->>SL: rateLimit(auth)
    SH->>SH: parseSearchQuery(q)
    
    par Search Race
        SH->>SL: cachedSearch(queryHash)
        SH->>SS: webSearch(query)
    end

    SS-->>SH: Return WebSearchEntry[]
    
    loop Parallel Enrichment
        SH->>CH: crawl(url, options)
        CH-->>SH: Return PageSnapshot
        SH->>LM: readerLMMarkdownFromSnapshot(snapshot)
        LM-->>SH: Return Refined Markdown
    end

    SH->>SH: Qualify and Reorganize Results
    SH->>SL: reportUsage(chargeAmount, 'reader-search')
    SH-->>C: Return Search Results (SSE or JSON)
```
**Sources:** [src/api/searcher.ts:106-164](), [src/api/searcher.ts:246-251](), [src/api/searcher.ts:400-410](), [src/services/lm.ts:72](), [src/services/serper-search.ts:134]()

### Key Functions in SearcherHost
- `search()`: Main entry point handling HTTP parameters, auth, and the high-level orchestration loop [src/api/searcher.ts:106]().
- `cachedSearch()`: Logic for retrieving and validating results from the `SERPResult` database model [src/api/searcher.ts:318]().
- `readerLocalSearch()`: Logic for triggering fresh searches via configured SERP providers like `googleSERP` or `bingSERP` [src/api/searcher.ts:337]().
- `init()`: Initializes the service and waits for dependencies to be ready [src/api/searcher.ts:79-83]().

**Sources:** [src/api/searcher.ts:79](), [src/api/searcher.ts:106](), [src/api/searcher.ts:318](), [src/api/searcher.ts:337]()

---

# Page: SERP Provider Abstraction (SerpHost)

# SERP Provider Abstraction (SerpHost)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/serp.ts](src/api/serp.ts)
- [src/services/serp/compat.ts](src/services/serp/compat.ts)
- [src/services/serp/google.ts](src/services/serp/google.ts)

</details>



The `SerpHost` class serves as the primary orchestrator for Search Engine Results Page (SERP) operations within the Jina Reader system. It abstracts the complexities of multiple search providers (Google, Bing, Serper), handles query refinement, implements multi-tier caching, and manages result normalization into a consistent format.

## Implementation Overview

`SerpHost` is implemented as an `RPCHost` [src/api/serp.ts:44](), making it the entry point for search-related API requests. It coordinates between local scrapers (e.g., `GoogleSERP`, `BingSERP`) and external API-based services (e.g., `SerperGoogleSearchService`).

### Provider Selection and Execution Flow

The system selects a search engine based on the `searchEngine` parameter [src/api/serp.ts:128](). If no provider is specified, it defaults to Google. The execution flow follows a tiered approach:
1.  **Cache Lookup**: Checks the storage layer for valid or stale results via `cachedSearch()` [src/api/serp.ts:177]().
2.  **Primary Search**: Executes the search using the preferred provider (e.g., `googleSerp`, `serperGoogle`, `bingSERP`) [src/api/serp.ts:81-86]().
3.  **Fallback Logic**: If the primary search yields no results, it performs query relaxation [src/api/serp.ts:189-195]().

### Search Execution Logic
The following diagram illustrates the relationship between `SerpHost` and its underlying service providers.

**SERP Provider Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Search Query"]
    end

    subgraph "Code Entity Space: SerpHost"
        SerpHost["SerpHost (src/api/serp.ts)"]
        CachedSearch["cachedSearch()"]
        StorageLayer["StorageLayer (src/db/noop-storage.ts)"]
    end

    subgraph "Code Entity Space: Providers"
        GoogleSERP["GoogleSERP (src/services/serp/google.ts)"]
        BingSERP["BingSERP (src/services/serp/bing.ts)"]
        SerperGoogle["SerperGoogleSearchService (src/services/serp/serper.ts)"]
        SerperBing["SerperBingSearchService (src/services/serp/serper.ts)"]
    end

    UserQuery --> SerpHost
    SerpHost --> CachedSearch
    CachedSearch -- "Check Cache" --> StorageLayer
    CachedSearch -- "Provider: google" --> GoogleSERP
    CachedSearch -- "Provider: bing" --> BingSERP
    CachedSearch -- "External API" --> SerperGoogle
    CachedSearch -- "External API" --> SerperBing
```
Sources: [src/api/serp.ts:44-90](), [src/services/serp/serper.ts:13](), [src/services/serp/serper.ts:83]()

## Fallback and Query Relaxation

When a query returns zero results and the `fallback` parameter is enabled [src/api/serp.ts:135](), `SerpHost` attempts to relax the query constraints. This is particularly useful for complex queries or those in specific languages.

*   **RTL Handling**: The system detects Right-to-Left (RTL) languages using a regex pattern covering Arabic, Hebrew, and other RTL scripts [src/api/serp.ts:191]().
*   **Term Dropping**: For RTL queries, it slices terms from the beginning (using `queryTerms.slice(queryTerms.length / 2)`); for others, it removes the last terms to broaden the search [src/api/serp.ts:192-195]().
*   **Recursive Retry**: The system recursively calls `cachedSearch` with the relaxed `realQuery` [src/api/serp.ts:197]().

Sources: [src/api/serp.ts:189-200]()

## Caching Tiers

`SerpHost` implements a sophisticated caching strategy to minimize costs and latency.

| Tier | Duration | Code Reference |
| :--- | :--- | :--- |
| **Valid Cache** | 1 Hour | `cacheValidMs = 1000 * 3600` [src/api/serp.ts:48]() |
| **Stale Cache** | 7 Days | `cacheRetentionMs = 1000 * 3600 * 24 * 7` [src/api/serp.ts:47]() |
| **Tolerance** | 24 Hours | `pageCacheToleranceMs = 1000 * 3600 * 24` [src/api/serp.ts:49]() |

The `cachedSearch` method first attempts to retrieve data from the `StorageLayer` using a hash of the search parameters [src/api/serp.ts:177](). If a result exists but is older than `cacheValidMs`, the system may still serve it while triggering a background refresh, or decide to fetch fresh data if the user's `Cache-Control` headers demand it.

Sources: [src/api/serp.ts:47-50](), [src/api/serp.ts:177-186]()

## Charge Calculation

The system calculates a "charge" for each search request, which is reported back to the storage layer for rate limiting and accounting via `reportUsage` [src/api/serp.ts:155-164]().

*   **Base Scaler**: Default is 1.
*   **Bing Surcharge**: Bing searches are scaled by 3x [src/api/serp.ts:168]().
*   **Variant Surcharge**: Image or News searches (as opposed to standard `web`) are scaled by 5x [src/api/serp.ts:171]().

Sources: [src/api/serp.ts:155-172]()

## Result Normalization

Regardless of the provider (Google, Bing, or Serper), all results are normalized into the `WebSearchEntry` interface [src/services/serp/compat.ts:1]().

**WebSearchEntry Schema**
*   `link`: The destination URL [src/services/serp/compat.ts:2]().
*   `title`: The page title [src/services/serp/compat.ts:3]().
*   `snippet`: A brief description of the content [src/services/serp/compat.ts:6]().
*   `source`: The domain or site name [src/services/serp/compat.ts:4]().
*   `imageUrl`: Thumbnail for image or news searches [src/services/serp/compat.ts:7]().
*   `date`: Publication date if available [src/services/serp/compat.ts:5]().

Sources: [src/services/serp/compat.ts:1-12]()

## Provider Implementation Details

### GoogleSERP (Local Scraper)
The `GoogleSERP` service manages a `contextPool` (via `generic-pool`) to maintain browser contexts and user agents for search sessions [src/services/serp/google.ts:39-62]().
*   **User Agent Rotation**: It loads GSA (Google Search App) user agents from a licensed file to mimic mobile app traffic [src/services/serp/google.ts:92-97]().
*   **Stealth Requests**: Uses `CurlControl.sideLoadBlob` with impersonated headers and allocated proxies [src/services/serp/google.ts:134-142]().
*   **Proxy Resilience**: If a proxy returns a 429, it throws a `ServiceBadAttemptError` to trigger a retry with a different proxy [src/services/serp/google.ts:144-146]().
*   **Query Digestion**: `digestQuery` maps standard search parameters to Google-specific ones like `start` (for pagination) and `nfpr` (to disable autocorrect) [src/services/serp/google.ts:155-188]().

### Serper Services
`SerperGoogleSearchService` and `SerperBingSearchService` act as wrappers around the Serper.dev API. They map internal query parameters like `gl` (country) and `hl` (language) to the Serper API format.

**Data Flow: API to Provider**
```mermaid
sequenceDiagram
    participant API as SerpHost.search()
    participant SH as SerpHost.cachedSearch()
    participant DB as StorageLayer (SERPResult)
    participant GPROV as GoogleSERP
    participant SPROV as SerperGoogleSearchService

    API->>SH: Request search (q, gl, hl)
    SH->>DB: findOne({hash})
    alt Cache Hit (Valid)
        DB-->>SH: Return cached results
    else Cache Miss / Stale
        alt Provider: google
            SH->>GPROV: webSearch(query)
            GPROV-->>SH: Return normalized results
        else Provider: serper
            SH->>SPROV: webSearch(query)
            SPROV-->>SH: Return normalized results
        end
        SH->>DB: save(SERPResult)
    end
    SH-->>API: Return WebSearchEntry[]
```
Sources: [src/api/serp.ts:118-187](), [src/services/serp/google.ts:191-210](), [src/services/serp/serper.ts:39-67]()

---

# Page: SERP Scrapers and Serper Integration

# SERP Scrapers and Serper Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/3rd-party/serper-search.ts](src/3rd-party/serper-search.ts)
- [src/api/serp.ts](src/api/serp.ts)
- [src/services/lm.ts](src/services/lm.ts)
- [src/services/puppeteer.ts](src/services/puppeteer.ts)
- [src/services/serp/google.ts](src/services/serp/google.ts)
- [src/services/serp/puppeteer.ts](src/services/serp/puppeteer.ts)
- [src/services/serp/serper.ts](src/services/serp/serper.ts)
- [src/services/serper-search.ts](src/services/serper-search.ts)

</details>



This page details the implementation of individual Search Engine Results Page (SERP) scrapers and the integration with the Serper.dev API. These components are responsible for fetching raw search results from providers like Google and Bing, either through browser-based scraping or managed API services.

## Overview of SERP Components

The system employs three primary strategies for obtaining search results:
1.  **Browser-Based Scraping**: Utilizing `SERPSpecializedPuppeteerControl` to navigate search engines, handle bot detection, and extract data directly from the DOM [src/services/serp/puppeteer.ts:241-241]().
2.  **API Integration (Serper.dev)**: Using the `SerperSearchService` to communicate with Serper.dev for stable Google and Bing results [src/services/serper-search.ts:17-17]().
3.  **Third-Party Aggregators**: Using `CommonGoogleSERP` to interface with external scrapers like ThorData or BrightData [src/services/serp/common-serp.ts:12-12]().

### Natural Language to Code Entity Mapping

The following diagram maps high-level search concepts to specific classes and services in the codebase.

**Search Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        "SearchQuery" ["Search Query"]
        "GoogleSearch" ["Google Search"]
        "BingSearch" ["Bing Search"]
        "ManagedAPI" ["Managed API (Serper)"]
        "BrowserScraping" ["Browser Scraping"]
        "ProxyScraping" ["Proxy Aggregators"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        "SearchQuery" --> "SerperSearchQueryParams[src/3rd-party/serper-search.ts]"
        "GoogleSearch" --> "GoogleSERP[src/services/serp/google.ts]"
        "BingSearch" --> "BingSERP[src/services/serp/bing.ts]"
        "ManagedAPI" --> "SerperSearchService[src/services/serper-search.ts]"
        "BrowserScraping" --> "SERPSpecializedPuppeteerControl[src/services/serp/puppeteer.ts]"
        "ProxyScraping" --> "CommonGoogleSERP[src/services/serp/common-serp.ts]"
    end
```
Sources: [src/services/serp/google.ts:33-33](), [src/services/serper-search.ts:17-17](), [src/services/serp/puppeteer.ts:241-241](), [src/services/serp/common-serp.ts:12-12]()

---

## Browser-Based Scrapers

### GoogleSERP Implementation
The `GoogleSERP` class provides a robust implementation for scraping Google. It features a sophisticated context pooling mechanism to manage browser resources and maintain "healthy" search sessions.

-   **Context Pooling**: Uses `generic-pool` to manage `SerpContext` objects [src/services/serp/google.ts:39-62]().
-   **User Agent Rotation**: Loads a list of Google Search App (GSA) user agents from a local file to mimic mobile app traffic [src/services/serp/google.ts:92-97]().
-   **Proxy Management**: Integrates with `SERPProxyProviderService` to allocate proxies specifically for search tasks [src/services/serp/google.ts:137-142]().
-   **Native IP Health**: Tracks if the local IP is blocked (429 errors) and temporarily disables it for 60 minutes if necessary [src/services/serp/google.ts:109-116]().

### BingSERP Implementation
The `BingSERP` class mirrors the `GoogleSERP` architecture but is tailored for Bing's parameters.
-   **Query Digestion**: Maps standard search parameters to Bing-specific ones like `first` (for pagination) and `FORM` (for session tracking).
-   **Cookie Handling**: Injects specific cookies to set the language (`hl`) and region (`gl`) on the browser instance.

### SERPSpecializedPuppeteerControl
A specialized version of the standard `PuppeteerControl`, optimized for the unique requirements of SERP scraping.

-   **Stealth & Scripts**: Injects `minimalStealth` and a `SIMULATE_SCROLL` script to trigger lazy-loaded search results [src/services/serp/puppeteer.ts:173-176]().
-   **Mutation Idle**: Watches for `mutationIdle` events to ensure the dynamic SERP has finished rendering before extraction [src/services/serp/puppeteer.ts:148-171]().

**Browser-Based Scraping Flow**
```mermaid
sequenceDiagram
    participant GS as "GoogleSERP"
    participant CP as "contextPool"
    participant CC as "CurlControl"
    participant P as "SERPProxyProviderService"

    GS->>CP: "acquire()"
    CP->>GS: "return SerpContext (UA + MagicID)"
    GS->>P: "alloc()"
    P-->>GS: "proxyUrl"
    GS->>CC: "sideLoadBlob(url, opts)"
    Note over CC: Uses libcurl-impersonate
    CC-->>GS: "Response Data"
    GS->>CP: "release(ctx)"
```
Sources: [src/services/serp/google.ts:201-210](), [src/services/serp/google.ts:39-62](), [src/services/serp/google.ts:137-142]()

---

## Serper.dev Integration

The `SerperSearchService` and its specialized variants provide a wrapper around the Serper.dev API.

### SerperSearchService
This service handles the orchestration of requests to both Google and Bing through the Serper API.

-   **Client Iteration**: The `iterClient()` generator determines whether to use Google or Bing based on the `bing-preferred` context flag [src/services/serper-search.ts:41-49]().
-   **Retry Logic**: Implements a 3-try retry loop with randomized delays for 429 (Rate Limit) responses [src/services/serper-search.ts:61-121]().
-   **Black Hole Detection**: Calls `itWorked()` on success to signal network health to the `BlackHoleDetector` [src/services/serper-search.ts:111-111]().

### Specialized Serper Services
-   **SerperGoogleSearchService**: Dedicated singleton for Google searches via Serper [src/services/serp/serper.ts:13-13]().
-   **SerperBingSearchService**: Extends the Google service but initializes with a `SerperBingHTTP` client [src/services/serp/serper.ts:83-92]().

### Search Operators (GoogleSearchExplicitOperatorsDto)
The system supports explicit Google search operators (e.g., `site:`, `filetype:`, `intitle:`) via a Data Transfer Object (DTO).

-   **Mapping**: Maps properties like `ext`, `filetype`, and `loc` to their respective Google search strings [src/services/serp/serper.ts:94-124]().
-   **Header Integration**: Automatically extracts these operators from request headers (e.g., `x-site`) via the `Context` object during DTO instantiation [src/services/serp/serper.ts:145-164]().

**Serper API Data Flow**
```mermaid
graph LR
    subgraph "RequestHandling" ["Request Handling"]
        A["SerpHost"] --> B["SerperSearchService"]
    end

    subgraph "ProviderSelection" ["Provider Selection"]
        B --> C{"iterClient()"}
        C -- "Default" --> D["SerperGoogleHTTP"]
        C -- "bing-preferred" --> E["SerperBingHTTP"]
    end

    subgraph "APICall" ["API Call"]
        D --> F["Serper.dev API"]
        E --> F
    end

    subgraph "Normalization" ["Normalization"]
        F --> G["SerperWebSearchResponse"]
        G --> H["WebSearchEntry[]"]
    end
```
Sources: [src/services/serper-search.ts:41-55](), [src/services/serp/serper.ts:39-67](), [src/services/serp/serper.ts:83-92]()

---

## Key Functions and Data Models

### WebSearchEntry
The common interface used to normalize results from all SERP providers.

| Property | Type | Description |
| :--- | :--- | :--- |
| `link` | `string` | The destination URL of the search result. |
| `title` | `string` | The title of the page. |
| `snippet` | `string` | A brief summary of the content. |
| `date` | `string` | (Optional) Publication date. |
| `imageUrl` | `string` | (Optional) URL for image results. |

### Error Handling
The scrapers utilize custom error classes to drive the search fallback logic:
-   **ServiceBadAttemptError**: Thrown when a specific search attempt fails (e.g., 429 or empty results), triggering a retry [src/services/serp/google.ts:122-125]().
-   **ServiceBadApproachError**: Thrown when the current scraping method is fundamentally blocked, suggesting a switch of strategy [src/services/serp/google.ts:119-121]().
-   **DownstreamServiceFailureError**: Thrown when an external API (like Serper) fails consistently [src/services/serper-search.ts:126-126]().

Sources: [src/services/serp/google.ts:118-131](), [src/services/serper-search.ts:115-127](), [src/services/serp/serper.ts:39-67]()

---

# Page: AI and LLM Integration

# AI and LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/common-llm/base.ts](src/services/common-llm/base.ts)
- [src/services/common-llm/registry.ts](src/services/common-llm/registry.ts)

</details>



The Jina Reader system leverages Large Language Models (LLMs) and Vision Language Models (VLMs) to enhance content extraction beyond traditional heuristic parsing. This integration allows the system to handle complex web layouts, generate high-quality Markdown, and provide accessibility through automated image captioning.

### System Overview

The AI capabilities are primarily orchestrated through specialized services that manage model selection, prompt engineering, and response parsing:
1.  **`LLMManager`**: The central registry that dynamically loads and manages LLM backends (OpenAI, Gemini, Anthropic, etc.) [src/services/common-llm/registry.ts:57-61]().
2.  **`AbstractLLM`**: The base class for all model providers, defining the unified interface for text generation and function calling [src/services/common-llm/base.ts:164-181]().
3.  **`AltTextService`**: Manages the generation of descriptive text for images found during the crawling process, ensuring that the resulting Markdown is both informative and accessible [src/services/alt-text.ts:17-18]().

### Component Interaction

The following diagram illustrates how natural language requirements (like "Summarize this page" or "Describe this image") are bridged to the internal code entities and external model providers.

**AI Service Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Convert to Markdown'"]
        ImageQuery["'What is in this image?'"]
    end

    subgraph "Code Entity Space"
        direction TB
        LM["LmControl"]
        ATS["AltTextService"]
        MGR["LLMManager"]
        IMG["ImageInterrogationManager"]
        ALLM["AbstractLLM"]
        CVS["CanvasService"]

        LM -->|Uses| MGR
        ATS -->|Uses| IMG
        ATS -->|Processes Images| CVS
        IMG -->|Inherits Registry| MGR
        MGR -->|Resolves| ALLM
    end

    subgraph "External Model Providers"
        OpenAI["OpenAI / OpenRouter"]
        Google["Google Gemini / Vertex AI"]
        Local["ReaderLM (Local/Sideload)"]
    end

    ALLM --> OpenAI
    ALLM --> Google
    ALLM --> Local
```
Sources: [src/services/common-llm/registry.ts:57-84](), [src/services/alt-text.ts:24-31](), [src/services/common-llm/base.ts:164-181]().

---

## LLM Manager and Model Registry

The `LLMManager` serves as the central registry and factory for all language model interactions. It abstracts the differences between various providers into a unified interface.

- **Dynamic Loading**: It automatically discovers and loads model backend classes from the file system at runtime [src/services/common-llm/registry.ts:69-82]().
- **Unified Interface**: All models extend `AbstractLLM`, which provides a standardized `_run` method and supports features like function calling and streaming [src/services/common-llm/base.ts:164-188]().
- **OpenRouter Integration**: Supports dynamic model importing from OpenRouter, allowing the system to expand its model library without code changes [src/services/common-llm/registry.ts:92-142]().
- **Prompt Profiles**: Uses a `PromptProfile` system to manage complex prompts and runtime metadata [src/services/common-llm/registry.ts:10-11]().
- **JSON and Function Calling**: Provides `LLMDto` and schema generation utilities to facilitate structured data extraction via LLM function calling [src/services/common-llm/base.ts:61-104]().

For details, see [LLM Manager and Model Registry](#5.1).

Sources: [src/services/common-llm/registry.ts:57-142](), [src/services/common-llm/base.ts:164-188]().

---

## Alt-Text and Vision Language Model Service

The `AltTextService` is responsible for generating "Alt Text" for images that lack descriptive attributes in the original HTML. It uses Vision Language Models (VLMs) to "interrogate" images and produce concise captions.

- **Image Processing**: Utilizes `CanvasService` to load, resize, and normalize images (including SVG-to-PNG conversion) before interrogation [src/services/alt-text.ts:49-58]().
- **Filtering**: The service automatically filters out generic alt text (e.g., "image", "pic") [src/services/alt-text.ts:19-19]() and identifies small images like logos or tracking pixels based on dimensions [src/services/alt-text.ts:51-56]().
- **Caching and Persistence**: To minimize costs and latency, generated captions are cached in the `StorageLayer` using the `ImgAlt` model, keyed by the MD5 hash of the image URL [src/services/alt-text.ts:123-155]().
- **VLM Integration**: Primarily uses Gemini-based models (e.g., `gemini-2.0-flash-lite`) via `ImageInterrogationManager` to perform Visual Question Answering (VQA) and captioning [src/services/alt-text.ts:22-39]().

**Image Captioning Workflow**
```mermaid
sequenceDiagram
    participant S as "SnapshotFormatter"
    participant A as "AltTextService"
    participant C as "CanvasService"
    participant I as "ImageInterrogationManager"
    participant DB as "StorageLayer (ImgAlt)"

    S->>A: getAltText(imgBrief)
    A->>DB: findImageAlt(urlDigest)
    alt Cache Hit
        DB-->>A: existingAlt
    else Cache Miss
        A->>C: loadImage(src)
        C-->>A: ImageBuffer
        A->>I: interrogate(model, ImageBuffer)
        I-->>A: generatedCaption
        A->>DB: save (generatedCaption)
    end
    A-->>S: finalAltText
```
Sources: [src/services/alt-text.ts:116-163](), [src/services/alt-text.ts:47-67]().

For details, see [Alt-Text and Vision Language Model Service](#5.2).

---

# Page: LLM Manager and Model Registry

# LLM Manager and Model Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/3rd-party/google-gemini.ts](src/3rd-party/google-gemini.ts)
- [src/services/common-llm/base.ts](src/services/common-llm/base.ts)
- [src/services/common-llm/google-gemini.ts](src/services/common-llm/google-gemini.ts)
- [src/services/common-llm/gpt-1106.ts](src/services/common-llm/gpt-1106.ts)
- [src/services/common-llm/gpt-35.ts](src/services/common-llm/gpt-35.ts)
- [src/services/common-llm/misc.ts](src/services/common-llm/misc.ts)
- [src/services/common-llm/open-router.ts](src/services/common-llm/open-router.ts)
- [src/services/common-llm/prompt-profile.ts](src/services/common-llm/prompt-profile.ts)
- [src/services/common-llm/registry.ts](src/services/common-llm/registry.ts)
- [src/services/common-llm/vertex-gemini.ts](src/services/common-llm/vertex-gemini.ts)
- [src/services/lm.ts](src/services/lm.ts)
- [src/services/serper-search.ts](src/services/serper-search.ts)

</details>



The LLM (Large Language Model) integration in Jina Reader is managed by a centralized registry system that abstracts various model providers into a unified interface. This allows the system to perform complex tasks like HTML-to-Markdown conversion, structured data extraction, and visual webpage analysis using a diverse set of backends including OpenAI, Anthropic, Google Gemini, and local models like ReaderLM-v2.

## LLM Management Architecture

The system uses `LLMManager` as the primary orchestrator for all language model interactions [src/services/common-llm/registry.ts:57-57](). It dynamically loads model backends from the file system and provides a standardized interface for model selection and execution [src/services/common-llm/registry.ts:69-72]().

### Dynamic Model Loading
The `LLMManager` utilizes `loadModulesDynamically` to scan its directory for `.js` files (excluding `index.js`) and identifies classes that extend `AsyncService` and define a `windowSize` [src/services/common-llm/registry.ts:21-54]().

1.  **Discovery**: Scans `src/services/common-llm/` for model implementations [src/services/common-llm/registry.ts:69-69]().
2.  **Registration**: Instances are resolved via the DI container and mapped by their class name and `aliases` [src/services/common-llm/registry.ts:72-78]().
3.  **Lifecycle**: The manager declares dependencies on all loaded model instances to ensure they are initialized before use [src/services/common-llm/registry.ts:83-83]().

### Entity Association: Registry to Implementation

The following diagram maps the registry management to specific code entities and their inheritance patterns.

**Model Registry and Inheritance**
```mermaid
graph TD
    subgraph "Registry Layer (src/services/common-llm/registry.ts)"
        LLMM["LLMManager"]
        LMD["loadModulesDynamically()"]
        MM["modelMap: Record<string, AbstractLLM>"]
    end

    subgraph "Base Abstractions (src/services/common-llm/base.ts)"
        ALLM["AbstractLLM<T, C>"]
        LDTO["LLMDto"]
    end

    subgraph "Concrete Implementations"
        GPRO["GeminiPro (google-gemini.ts)"]
        VGPRO["VertexGeminiPro (vertex-gemini.ts)"]
        GPT35["ChatGPT0613 (gpt-35.ts)"]
        GPT1106["ChatGPT1106 (gpt-1106.ts)"]
        RLM2["ReaderLM2 (reader-lm.ts)"]
    end

    LLMM --> LMD
    LMD --> MM
    GPRO -- "extends" --> ALLM
    VGPRO -- "extends" --> GPRO
    GPT35 -- "extends" --> ALLM
    GPT1106 -- "extends" --> GPT35
    RLM2 -- "extends" --> GPT35
```
Sources: [src/services/common-llm/registry.ts:57-84](), [src/services/common-llm/base.ts:164-164](), [src/services/common-llm/vertex-gemini.ts:19-19](), [src/services/common-llm/gpt-35.ts:2-2](), [src/services/common-llm/gpt-1106.ts:22-22]()

## Supported Providers and Model Registry

The system supports a wide array of providers, each with specific configuration and authentication logic.

| Provider Backend | Implementation Class | Key Features |
| :--- | :--- | :--- |
| **OpenAI** | `ChatGPT1106`, `GPT4o` | Native tool calling, JSON mode [src/services/common-llm/gpt-1106.ts:33-35](), [src/services/common-llm/gpt-4.ts:29-39]() |
| **Google Gemini** | `GeminiPro` | Safety settings, multimodal parts [src/services/common-llm/google-gemini.ts:148-160]() |
| **Vertex AI** | `VertexGeminiPro` | GCloud Auth, GCS blob storage [src/services/common-llm/vertex-gemini.ts:24-26](), [src/services/common-llm/vertex-gemini.ts:122-128]() |
| **OpenRouter** | `OpenRouterLLM` | Dynamic model importing [src/services/common-llm/registry.ts:92-142]() |
| **ReaderLM-v2** | `ReaderLM2` | Optimized for HTML-to-Markdown and structured JSON [src/services/lm.ts:79-111]() |

### OpenRouter Dynamic Import
The `LLMManager` can dynamically import models from OpenRouter at runtime. It fetches the model list via `OpenRouterHTTP`, filters for text-modality architectures, and dynamically creates `CustomizedOpenRouterLLM` classes with appropriate `windowSize` and `functionCalling` capabilities [src/services/common-llm/registry.ts:101-135]().

## Implementation Details

### Vertex AI and GCS Integration
`VertexGeminiPro` handles multimodal inputs by automatically offloading large binary data to Google Cloud Storage (GCS).

*   **Credential Refresh**: Uses `google-auth-library` to maintain a valid access token via `refreshCreds()` [src/services/common-llm/vertex-gemini.ts:68-86]().
*   **Blob Handling**: When `encodePromptChunks` encounters a `Buffer` or `Blob`, it generates a SHA256 hash, uploads the content to `DefaultBucket` if it doesn't exist, and converts the input to a `fileData` part with a `gs://` URI [src/services/common-llm/vertex-gemini.ts:120-130](), [src/services/common-llm/vertex-gemini.ts:153-168]().

### Structured Output and Function Calling
The system provides a robust framework for structured data extraction via the `LLMDto` class [src/services/common-llm/base.ts:61-61]().

1.  **Schema Generation**: `LLMDto.JSONSchema` uses `civkit/civ-rpc`'s `OpenAPIManager` to generate a JSON Schema from class properties [src/services/common-llm/base.ts:72-85]().
2.  **Function Calling Abstraction**: Models like `ChatGPT1106` use "native" function calling [src/services/common-llm/gpt-1106.ts:33-33](). `LLMDto.toFunctionCallPartialOptions()` generates the tool definitions required by the LLM [src/services/common-llm/base.ts:88-99]().
3.  **JSON Mode**: For models supporting it, the system injects a `toJSONModeSystemPromptFragment` to enforce valid JSON responses [src/services/common-llm/base.ts:101-103](), [src/services/common-llm/gpt-1106.ts:110-134]().

### Prompt Profiles
The `PromptProfile` system allows for encapsulating prompt logic, model selection, and output validation into reusable classes [src/services/common-llm/prompt-profile.ts:15-15](). It defines how to render system prompts [src/services/common-llm/prompt-profile.ts:24-24](), user prompts [src/services/common-llm/prompt-profile.ts:32-32](), and how to accept and validate the model's output [src/services/common-llm/prompt-profile.ts:51-66]().

### Data Flow: Request Execution

**LLM Execution Sequence**
```mermaid
sequenceDiagram
    participant App as Application Logic (LmControl)
    participant MGR as LLMManager
    participant MDL as AbstractLLM (e.g. ChatGPT1106)
    participant CL as Provider Client (e.g. OpenAIHTTP)

    App->>MGR: iterRun("readerlm-v2", options)
    MGR->>MGR: assertModel("readerlm-v2")
    MGR->>MDL: serviceReady()
    MGR->>MDL: iterRun(prompt, options)
    MDL->>MDL: _run(client, prompt, modelOpts)
    MDL->>CL: POST /chat/completions
    CL-->>MDL: Server-Sent Events (SSE)
    MDL->>MDL: Transform Stream (ChatGPTResponseStream)
    MDL-->>App: AsyncGenerator<string>
```
Sources: [src/services/common-llm/registry.ts:163-189](), [src/services/common-llm/gpt-1106.ts:39-135](), [src/services/common-llm/base.ts:182-187](), [src/services/lm.ts:79-95]()

### Streaming and Chunk Aggregation
`GeminiResponseStream` and `ChatGPTResponseStream` (used by OpenAI and OpenRouter) are `Transform` streams that handle partial deltas [src/services/common-llm/google-gemini.ts:231-231](), [src/services/common-llm/gpt-35.ts:251-251]().

*   **Delta Merging**: `GeminiResponseStream.applyDelta` uses `_.mergeWith` to accumulate chunks into a final object [src/services/common-llm/google-gemini.ts:255-263]().
*   **Token Counting**: The system uses `countGPTToken` to estimate token usage for OpenAI-compatible models [src/services/common-llm/gpt-35.ts:10-10](), [src/services/utils/openai.ts:4-4]().

Sources:
* `src/services/common-llm/registry.ts`
* `src/services/common-llm/base.ts`
* `src/services/common-llm/vertex-gemini.ts`
* `src/services/common-llm/google-gemini.ts`
* `src/services/common-llm/gpt-1106.ts`
* `src/services/common-llm/gpt-35.ts`
* `src/services/common-llm/open-router.ts`
* `src/services/common-llm/misc.ts`
* `src/services/common-llm/prompt-profile.ts`
* `src/services/lm.ts`

---

# Page: Alt-Text and Vision Language Model Service

# Alt-Text and Vision Language Model Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/alt-text.ts](src/services/alt-text.ts)
- [src/services/canvas.ts](src/services/canvas.ts)
- [src/services/common-iminterrogate/base.ts](src/services/common-iminterrogate/base.ts)
- [src/services/common-iminterrogate/instruct-blip.ts](src/services/common-iminterrogate/instruct-blip.ts)
- [src/services/jsdom.ts](src/services/jsdom.ts)

</details>



The **Alt-Text and Vision Language Model Service** is responsible for enhancing Markdown output by generating descriptive captions for images that lack meaningful alternative text. It leverages Vision Language Models (VLMs), specifically Google Gemini and Vertex AI, to "interrogate" images and produce human-readable descriptions for accessibility (a11y) and SEO purposes.

## AltTextService Implementation

The `AltTextService` [src/services/alt-text.ts:17-17]() is the primary orchestrator for image captioning. It manages the lifecycle of an image interrogation request, including dimension checking, image preprocessing via `CanvasService`, and interaction with the `ImageInterrogationManager`.

### Key Behaviors
- **Filtering**: It maintains a list of generic alt-text values to ignore (e.g., "image", "photo", "picture", "图片") [src/services/alt-text.ts:19-19]().
- **Dimension Guards**: Images with a minimum dimension (width or height) of 1px or less are treated as tracker probes [src/services/alt-text.ts:51-52](). Images smaller than 64x64 are treated as icons, logos, or avatars [src/services/alt-text.ts:54-56]().
- **Model Selection**: Defaults to `google/gemini-2.5-flash-lite` [src/services/alt-text.ts:22-22](). It switches to `vertex-gemini-2.5-flash-lite` if `GCLOUD_PROJECT` is set in the environment [src/services/alt-text.ts:38-39](). If not using Vertex and the model isn't in the registry, it imports it via `OpenRouter` [src/services/alt-text.ts:40-42]().

### Image Preprocessing
Before sending an image to a VLM, the service uses `CanvasService` [src/services/canvas.ts:33-33]() to:
1.  **Load**: Fetch the image from a URL, data URI, or Buffer via `_loadImage` [src/services/canvas.ts:74-120]().
2.  **Convert**: Render SVGs into PNGs using `svg2png-wasm` on a `#D3D3D3` gray background to ensure visibility [src/services/canvas.ts:70-72]().
3.  **Resize**: Fit the image into a 1024x1024 square box via `fitImageToSquareBox` to optimize token usage [src/services/alt-text.ts:57-58]().

### Caching Mechanism
Captions are cached in the `StorageLayer` [src/services/alt-text.ts:29-29]() using the `ImgAlt` model [src/services/alt-text.ts:10-10]().
- The cache key is an MD5 hash of the image source URL [src/services/alt-text.ts:123-123]().
- If a caption already exists for a digest, it returns `generatedAlt` or `originalAlt` [src/services/alt-text.ts:151-155]().
- Caching is bypassed if the "Do Not Track" (`DNT`) flag is set in the `AsyncLocalContext` [src/services/alt-text.ts:165-168]().

**Sources:** [src/services/alt-text.ts:1-169](), [src/services/canvas.ts:33-165](), [src/db/models.ts]()

---

## Data Flow: Image to Caption

The following diagram illustrates the transition from a raw image URL discovered during crawling to a descriptive caption injected into the final Markdown.

### Sequence: Caption Generation
Title: "Alt-Text Generation Pipeline"
```mermaid
sequenceDiagram
    participant SF as "SnapshotFormatter"
    participant ATS as "AltTextService"
    participant CS as "CanvasService"
    participant IIM as "ImageInterrogationManager"
    participant SL as "StorageLayer"

    SF->>ATS: "getAltText(imgBrief)"
    ATS->>SL: "findImageAlt({ urlDigest })"
    alt Cache Hit
        SL-->>ATS: "return ImgAlt model"
    else Cache Miss
        ATS->>CS: "loadImage(src)"
        CS-->>ATS: "return Image Object"
        ATS->>CS: "fitImageToSquareBox(img, 1024)"
        ATS->>IIM: "interrogate(model, { image, prompt })"
        IIM-->>ATS: "return 'A sunset over mountains'"
        ATS->>SL: "createImageAlt(...) / updateImageAlt(...)"
    end
    ATS-->>SF: "return caption string"
```
**Sources:** [src/services/alt-text.ts:116-169](), [src/services/canvas.ts:122-165]()

---

## Image Interrogation Manager

The `ImageInterrogationManager` [src/services/alt-text.ts:26-26]() (referenced via `imageInterrogator`) provides a unified interface for different VLM backends. It uses an abstraction `AbstractImageInterrogationModel` [src/services/common-iminterrogate/base.ts:24-24]() to handle multiple clients and retry logic.

| Feature | Implementation Detail |
| :--- | :--- |
| **Prompting** | Uses a concise system prompt: "You are BLIP2... You must not start with 'This image is sth...', instead, start directly with 'sth...'" [src/services/alt-text.ts:65-66]() |
| **SVG Handling** | Injects `svgHint` if the source was an SVG, warning the model that the gray background is not part of the image [src/services/alt-text.ts:60-61]() |
| **VQA Mode** | Supports Visual Question Answering via `vqa()` with custom instructions and model-specific stop sequences [src/services/alt-text.ts:78-114]() |
| **Model Params** | For VQA, sets `max_tokens: 768`, `temperature: 0`, and stop sequences `['.', '\n']` [src/services/alt-text.ts:100-104]() |
| **Backend Models** | Includes `InstructBLIP` [src/services/common-iminterrogate/instruct-blip.ts:77-77]() (Replicate) and LLM-derived interrogators. |
| **Retry Logic** | `withClient` implements retries with `delayFactor` and filters clients by availability using `clientBlockade` [src/services/common-iminterrogate/base.ts:51-111](). |

**Sources:** [src/services/alt-text.ts:60-114](), [src/services/common-iminterrogate/base.ts:24-111](), [src/services/common-iminterrogate/instruct-blip.ts:77-129]()

---

## Integration with Markdown Output

Captions are injected during the content formatting phase. The system also supports direct Markdown generation from page snapshots using VLMs via `LmControl`.

### Markdown Injection Logic
1.  **Extraction**: Images are identified as `ImgBrief` objects containing `src`, `alt`, and dimensions [src/services/alt-text.ts:8-8]().
2.  **Interrogation**: If an image lacks an `alt` attribute or has a generic one (e.g., "pic"), `AltTextService.getAltText` is triggered [src/services/alt-text.ts:120-122]().
3.  **Refinement**: The service cleans the VLM output by removing newlines, quotes, and trailing periods to ensure it fits cleanly as an alt-text string [src/services/alt-text.ts:69-69]().

### Vision-Language Model Service Mapping
Title: "Vision-Language Model Service Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Describe this image'"]
        A11yGoal["'Generate Alt-Text for accessibility'"]
        VLM_MD["'Convert webpage to Markdown via VLM'"]
    end

    subgraph "Code Entity Space"
        AltTextService["AltTextService (src/services/alt-text.ts)"]
        CanvasService["CanvasService (src/services/canvas.ts)"]
        IIM["ImageInterrogationManager (src/services/common-iminterrogate/registry.ts)"]
        LLMManager["LLMManager (src/services/common-llm/index.ts)"]
        LmControl["LmControl (src/services/lm.ts)"]
        ImgAltModel["ImgAlt Model (src/db/models.ts)"]
        InstructBLIP["InstructBLIP (src/services/common-iminterrogate/instruct-blip.ts)"]
        
        AltTextService -- "uses" --> CanvasService
        AltTextService -- "calls" --> IIM
        AltTextService -- "persists to" --> ImgAltModel
        AltTextService -- "configures models via" --> LLMManager
        IIM -- "dispatches to" --> InstructBLIP
        LmControl -- "uses" --> LLMManager
    end

    UserRequest --> AltTextService
    A11yGoal --> AltTextService
    VLM_MD --> LmControl
```
**Sources:** [src/services/alt-text.ts:17-45](), [src/services/canvas.ts:33-44](), [src/db/models.ts](), [src/services/common-iminterrogate/instruct-blip.ts:77-77]()

---

# Page: Infrastructure and Supporting Services

# Infrastructure and Supporting Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/cf-browser-rendering.ts](src/services/cf-browser-rendering.ts)
- [src/services/errors.ts](src/services/errors.ts)
- [src/services/finalizer.ts](src/services/finalizer.ts)
- [src/services/geoip.ts](src/services/geoip.ts)
- [src/services/temp-file.ts](src/services/temp-file.ts)

</details>



This section provides an overview of the cross-cutting infrastructure services that support the Jina Reader and Search pipelines. These services handle essential background tasks such as network proxying, geographic localization, error handling, and resource lifecycle management.

## Overview

The infrastructure layer is designed for resilience and global scalability. It manages complex networking requirements (proxies and GeoIP), provides a unified error taxonomy for consistent failure handling, and ensures system health through monitoring and cleanup utilities.

- **Proxy and Networking**: Manages pools of residential and data-center proxies to bypass rate limits and geographic restrictions.
- **Error Taxonomy**: A centralized hierarchy of application errors that map to specific HTTP status codes and retry behaviors.
- **Utility Services**: Low-level helpers for temporary files, network health detection, and process finalization.

---

## Proxy Management and GeoIP

The system relies on a sophisticated proxy allocation strategy to ensure high availability and bypass regional blocks. The `ProxyProviderService` and `SERPProxyProviderService` manage pools from providers like ThorData and BrightData.

- **Proxy Allocation**: Supports country-specific routing and `iterAlloc` logic for retrying requests across different proxy nodes.
- **GeoIP Lookups**: The `GeoIPService` utilizes MaxMind's GeoLite2 database to perform IP geolocation, identifying the country, city, and EU status of incoming or outgoing IP addresses [src/services/geoip.ts:60-64]().
- **Threaded Execution**: GeoIP lookups are marked as `@Threaded()` to offload intensive database queries to worker threads [src/services/geoip.ts:91-92]().
- **Lazy Loading**: The MaxMind database is loaded into memory on first use via `_lazyload()` to optimize startup time [src/services/geoip.ts:79-88]().

For details, see [Proxy Management and GeoIP](#6.1).

**Sources:** [src/services/geoip.ts:1-135]()

---

## Error Taxonomy and Resilience

Jina Reader uses a structured error hierarchy defined in `errors.ts`. This allows the system to distinguish between transient network failures, client-side budget issues, and permanent service blocks.

### Common Error Classes

| Error Class | HTTP Code | Purpose |
| :--- | :--- | :--- |
| `ServiceBadAttemptError` | `50304` | General failure of a specific crawl/search attempt [src/services/errors.ts:18-19](). |
| `ServiceBadApproachError` | `50305` | A specialized attempt error suggesting the current method (e.g., engine) won't work [src/services/errors.ts:21](). |
| `ServiceNodeResourceDrainError` | `50303` | Indicates the service or a specific engine is at capacity [src/services/errors.ts:14-15](). |
| `RateLimitTriggeredError`| `42903` | Triggered when limits are hit; includes logic to inject `Retry-After` headers [src/services/errors.ts:63-86](). |
| `InsufficientCreditsError`| `40201` | User has run out of credits for the operation [src/services/errors.ts:26-27](). |
| `BudgetExceededError` | `40904` | Request exceeded the defined token or financial budget [src/services/errors.ts:38-39](). |

For details, see [Error Taxonomy and Resilience](#6.2).

**Sources:** [src/services/errors.ts:1-87]()

---

## Utility Services

Supporting utilities manage the operational health of the application, from temporary file cleanup to detecting "black hole" network states.

### Resource Lifecycle
- **`TempFileManager`**: Manages the lifecycle of temporary files generated during PDF extraction or document conversion. It uses a `@Finalizer()` decorator to ensure the `rootDir` is recursively deleted when the service stands down [src/services/temp-file.ts:6-23]().
- **`FinalizerService`**: Extends `AbstractFinalizerService` to intercept `process.exit` and unhandled rejections, ensuring graceful shutdown of all registered services [src/services/finalizer.ts:8-41]().
- **`CFBrowserRendering`**: Integrates with Cloudflare's browser rendering API. It maps Cloudflare's 429 rate limits to the internal `ServiceNodeResourceDrainError` [src/services/cf-browser-rendering.ts:37-43]().

### Health Monitoring
- **`BlackHoleDetector`**: Monitors system throughput by tracking concurrent requests and the time since the last successful operation. If requests are incoming but not completing within a defined threshold, it signals a stalled process.
- **`SerperSearchService` integration**: External search providers call the detector upon receiving valid results to reset strike counters.

For details, see [Utility Services](#6.3).

**Sources:** [src/services/temp-file.ts:1-24](), [src/services/finalizer.ts:1-42](), [src/services/cf-browser-rendering.ts:1-55]()

---

## System Infrastructure Mapping

The following diagrams illustrate how infrastructure concepts map to specific code entities and how they monitor the system state.

### Infrastructure Service Components
```mermaid
graph TD
    subgraph "Infrastructure Layer"
        TF["TempFileManager (temp-file.ts)"]
        FZ["FinalizerService (finalizer.ts)"]
        GS["GeoIPService (geoip.ts)"]
        CFB["CFBrowserRendering (cf-browser-rendering.ts)"]
    end

    subgraph "External Resources"
        FS[("Local Filesystem")]
        MMDB[("GeoLite2-City.mmdb")]
        CFAPI["Cloudflare API"]
    end

    TF -->|cleans| FS
    FZ -->|invokes| TF
    GS -->|reads| MMDB
    CFB -->|calls| CFAPI
```
**Sources:** [src/services/temp-file.ts:17-21](), [src/services/geoip.ts:81-85](), [src/services/cf-browser-rendering.ts:31-35]()

### Error and Resilience Flow
```mermaid
graph LR
    subgraph "Natural Language Status"
        RL["Rate Limited"]
        OB["Out of Money"]
        SF["Service Fail"]
        DR["Resource Drained"]
    end

    subgraph "Code Entity (errors.ts)"
        RLC["RateLimitTriggeredError (42903)"]
        IBC["InsufficientCreditsError (40201)"]
        SBC["ServiceBadAttemptError (50304)"]
        RDC["ServiceNodeResourceDrainError (50303)"]
    end

    RL --> RLC
    OB --> IBC
    SF --> SBC
    DR --> RDC

    RLC -->|Injects| H["Retry-After Header"]
    CFB["CFBrowserRendering.fetchContent"] -.->|Throws| RDC
```
**Sources:** [src/services/errors.ts:14-15](), [src/services/errors.ts:18-19](), [src/services/errors.ts:26-27](), [src/services/errors.ts:63-86](), [src/services/cf-browser-rendering.ts:42]()

---

# Page: Proxy Management and GeoIP

# Proxy Management and GeoIP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/geoip.ts](src/services/geoip.ts)
- [src/services/ipasn.ts](src/services/ipasn.ts)
- [src/services/pdf-extract.ts](src/services/pdf-extract.ts)
- [src/utils/ip.ts](src/utils/ip.ts)

</details>



Jina Reader utilizes a sophisticated proxy management system to ensure high availability, bypass geo-blocking, and maintain stealth during crawling and search operations. The system abstracts multiple proxy providers and integrates geographic location lookups to route requests through appropriate regional gateways.

## Proxy Architecture and Providers

The system manages proxies through two primary services: `ProxyProviderService` for general crawling and `SERPProxyProviderService` for search engine results page scraping. These services interface with upstream providers like **ThorData** and **BrightData**.

### Key Components

| Class | Responsibility |
| :--- | :--- |
| `ProxyProviderService` | Manages the pool of residential and datacenter proxies for general web crawling [src/services/proxy-provider/index.ts:18-105](). |
| `SERPProxyProviderService` | Specialized proxy management for search engines, inheriting from `ProxyProviderService` [src/services/proxy-provider/index.ts:108-123](). |
| `ThorDataProxyProvider` | Implementation for ThorData, supporting regional routing via hostname manipulation (e.g., `na.`, `eu.`, `as.`) [src/services/proxy-provider/thordata.ts:14-96](). |
| `BrightDataProxyProvider` | Implementation for BrightData, utilizing username-based session and country routing [src/services/proxy-provider/brightdata.ts:7-63](). |
| `GeoIPService` | Provides IP geolocation lookups using MaxMind databases [src/services/geoip.ts:60-130](). |
| `IPASNService` | Provides Autonomous System Number (ASN) and Organization lookups [src/services/ipasn.ts:21-75](). |

### Proxy Allocation Flow

The system uses an `iterAlloc` pattern to provide a retry-capable generator for proxy credentials. This allows calling services to attempt multiple proxies if one fails or is rate-limited. Regional routing is driven by input country codes or defaults to "Tier 1" English-speaking countries (`us`, `ca`, `gb`, `au`, `nz`, `sg`) [src/services/proxy-provider/index.ts:10-10]().

#### Logic Flow: Proxy Selection and Allocation
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Request["Request_with_Country_Requirement"]
        Retry["Retry_Loop"]
    end

    subgraph "Code_Entity_Space"
        PPS["ProxyProviderService"]
        IA["iterAlloc(countryCode, maxAttempt)"]
        TDPP["ThorDataProxyProvider"]
        BDPP["BrightDataProxyProvider"]
        ENV["PREFERRED_PROXY_COUNTRY"]
    end

    Request --> PPS
    PPS --> IA
    IA -->|"Loop_through_clients"| TDPP
    IA -->|"Loop_through_clients"| BDPP
    ENV -.->|"Default_Country"| IA
    TDPP -->|"Yield_URL"| IA
    IA -->|"Yield_Proxy_URL"| Retry
```
**Sources:** [src/services/proxy-provider/index.ts:10-10](), [src/services/proxy-provider/index.ts:77-103](), [src/services/proxy-provider/thordata.ts:31-79]()

---

## GeoIP and ASN Services (MaxMind)

The `GeoIPService` and `IPASNService` are singletons that wrap the `maxmind` library to perform lookups against local `.mmdb` databases.

### Implementation Details
- **Lazy Loading**: Databases are loaded into memory only upon the first lookup request via `_lazyload()` to optimize startup time [src/services/geoip.ts:80-88](), [src/services/ipasn.ts:41-49]().
- **Threaded Execution**: Lookups are decorated with `@Threaded()`, offloading work to worker threads via the `ThreadedServiceRegistry` to maintain main-loop responsiveness [src/services/geoip.ts:91-92](), [src/services/ipasn.ts:52-53]().
- **Multilingual Support**: `GeoIPService` supports multiple languages (EN, ZH, JA, etc.) for location names via the `GEOIP_SUPPORTED_LANGUAGES` enum [src/services/geoip.ts:11-20]().

### Data Structures
- **GeoIPCityResponse**: Contains `continent`, `country` (with ISO code and EU status), `subdivisions`, `city`, `timezone`, and `coordinates` [src/services/geoip.ts:35-57]().
- **ASNInfo**: Contains the `asn` (number) and `org` (organization name) [src/services/ipasn.ts:12-18]().

**Sources:** [src/services/geoip.ts:92-121](), [src/services/ipasn.ts:53-66]()

---

## IP Range Validation and Security

The system includes utilities to prevent "Server-Side Request Forgery" (SSRF) by blocking access to internal or non-public IP ranges.

### `isIPInNonPublicRange`
This function checks if an IP address belongs to private networks (e.g., `10.0.0.0/8`, `127.0.0.0/8`, `fc00::/7`) [src/utils/ip.ts:131-156](). It uses a custom `CIDR` class for bitwise mask comparisons.

#### IP Validation Logic
```mermaid
graph LR
    subgraph "Input_Space"
        IP["Target_IP_String"]
    end

    subgraph "Validation_Logic_(src/utils/ip.ts)"
        Parse["parseIp()"]
        CIDRClass["CIDR.test()"]
        Ranges4["nonPublicNetworks4"]
        Ranges6["nonPublicNetworks6"]
    end

    IP --> Parse
    Parse --> CIDRClass
    Ranges4 --> CIDRClass
    Ranges6 --> CIDRClass
    CIDRClass -->|"True"| Block["Block_Request"]
    CIDRClass -->|"False"| Allow["Allow_Proxy/Crawl"]
```

### Key IP Utility Functions
- `parseIp(ip: string)`: Converts IPv4/IPv6 strings into a `Buffer`. Handles `::` expansion and IPv4-in-IPv6 parsing [src/utils/ip.ts:3-53]().
- `CIDR.test(ip)`: Validates if a parsed IP buffer falls within a CIDR range using bitwise `AND` against the subnet mask [src/utils/ip.ts:106-128]().
- `ipBufferToString(ipBuff: Buffer)`: Converts buffers back to canonical string representations, including IPv6 zero-compression logic [src/utils/ip.ts:171-229]().

**Sources:** [src/utils/ip.ts:56-87](), [src/utils/ip.ts:158-168]()

---

## External Search Integration

Proxy management is closely tied to the `SerperSearchService`, which handles external search queries via the Serper.dev API.

- **Client Iteration**: `SerperSearchService` can alternate between Google and Bing clients based on `AsyncLocalContext` preferences (e.g., `bing-preferred`) [src/services/serper-search.ts:41-49]().
- **Retry with Fallback**: If a search variant (web, images, news) returns no results, the service catches a `ServiceBadAttemptError` and tries the next available client [src/services/serper-search.ts:63-128]().
- **Health Monitoring**: Successfully completed searches call `blackHoleDetector.itWorked()` to signal network health [src/services/serper-search.ts:111-111]().

**Sources:** [src/services/serper-search.ts:17-39](), [src/services/serp/serper.ts:13-92]()

---

# Page: Error Taxonomy and Resilience

# Error Taxonomy and Resilience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/cf-browser-rendering.ts](src/services/cf-browser-rendering.ts)
- [src/services/errors.ts](src/services/errors.ts)

</details>



The Reader project utilizes a structured hierarchy of custom error classes to manage failure modes across its crawling and search pipelines. These errors are not merely for logging; they carry semantic meaning that drives the system's retry logic, engine switching, and HTTP response mapping.

## Error Hierarchy and Taxonomy

All custom errors extend `ApplicationError` from the `civkit` library. They are decorated with specific internal status codes using the `@StatusCode` decorator [src/services/errors.ts:8-63](). These codes are used by the transport layer to communicate the nature of the failure to the client.

### Service Availability and Health Errors
These errors indicate issues with the infrastructure or the specific node's ability to fulfill a request.

| Class Name | Status Code | Description |
| :--- | :--- | :--- |
| `ServiceDisabledError` | `50301` | The requested service is currently disabled in the configuration [src/services/errors.ts:8-9](). |
| `ServiceCrashedError` | `50302` | An unrecoverable internal failure occurred during processing [src/services/errors.ts:11-12](). |
| `ServiceNodeResourceDrainError` | `50303` | The current node is under heavy load or out of resources (e.g., memory/CPU). Also used when downstream providers like Cloudflare hit limits [src/services/errors.ts:14-15](), [src/services/cf-browser-rendering.ts:42](). |

### Execution and Approach Errors
These errors drive the core resilience logic, determining whether a request should be retried with a different strategy (e.g., switching from `CURL` to `BROWSER`).

| Class Name | Status Code | Description |
| :--- | :--- | :--- |
| `ServiceBadAttemptError` | `50304` | A specific attempt failed (e.g., a timeout or empty result), but the approach might still be valid [src/services/errors.ts:17-18](). |
| `ServiceBadApproachError` | `50305` | Inherits from `ServiceBadAttemptError`. Indicates the current method (e.g., `CURL`) is likely blocked or incapable of handling the target [src/services/errors.ts:20-21](). |

### Resource and Constraint Errors
These handle billing, rate limiting, and safety boundaries.

| Class Name | Status Code | Description |
| :--- | :--- | :--- |
| `InsufficientCreditsError` | `40201` | The user's account has run out of credits [src/services/errors.ts:26-27](). |
| `InsufficientBalanceError` | `40203` | User balance is insufficient for the operation [src/services/errors.ts:32-33](). |
| `BudgetExceededError` | `40904` | The request exceeded its allocated token or resource budget [src/services/errors.ts:38-39](). |
| `TargetFileTooLargeError` | `41302` | The target URL points to a file exceeding processing limits [src/services/errors.ts:59-60](). |
| `RateLimitTriggeredError` | `42903` | The user or IP has exceeded the allowed request frequency [src/services/errors.ts:62-63](). |

**Sources:**
- [src/services/errors.ts:1-87]()
- [src/services/cf-browser-rendering.ts:36-47]()

---

## Resilience and Retry Logic

The system uses error types to decide how to recover. For example, in the `CFBrowserRendering` service, if a downstream `HTTPServiceError` with status `429` is caught, it is re-thrown as a `ServiceNodeResourceDrainError` to signal to the orchestrator that this specific engine is at capacity [src/services/cf-browser-rendering.ts:37-43]().

### Error Propagation and Engine Switching
When an engine (like `CurlControl` or `PuppeteerControl`) fails, the orchestrator evaluates the error type. 
- A `ServiceBadApproachError` typically triggers an immediate switch to a more heavy-duty engine (e.g., from `CURL` to `BROWSER`).
- A `ServiceNodeResourceDrainError` indicates the current infrastructure is exhausted, prompting the system to try alternative providers or signal the client to wait [src/services/cf-browser-rendering.ts:42]().

**Sources:**
- [src/services/cf-browser-rendering.ts:31-48]()
- [src/services/errors.ts:20-21]()

---

## Data Flow: From Error to Response

Errors generated in low-level services propagate through orchestrators and are eventually transformed into HTTP responses with appropriate headers.

### Error Propagation and Mapping
```mermaid
graph TD
    subgraph "Service_Layer"
        CFB["CFBrowserRendering"] -- "catches HTTP 429" --> SNRDE["ServiceNodeResourceDrainError"]
        CURL["CurlControl"] -- "Block detected" --> SBA["ServiceBadApproachError"]
    end

    subgraph "Transport_Layer"
        RPC["RPCHost (civkit)"] -- "intercepts Error" --> Meta["Extract @StatusCode"]
        Meta -- "42903" --> HTTP429["HTTP 429 Too Many Requests"]
        Meta -- "50303" --> HTTP503["HTTP 503 Service Unavailable"]
        HTTP429 -- "Header Mapping" --> RA["Retry-After (Header)"]
    end

    CFB --> RPC
    CURL --> RPC
```

**Sources:**
- [src/services/errors.ts:63-86]()
- [src/services/cf-browser-rendering.ts:36-47]()

---

## Entity Mapping: Code to Logic

This diagram bridges the natural language concepts of "Rate Limiting" and "Service Exhaustion" to the specific classes and methods that implement them.

### Resilience Mechanism Mapping
```mermaid
classDiagram
    class ApplicationError {
        <<civkit>>
        +message
        +status
    }
    class RateLimitTriggeredError {
        +retryAfter: number
        +retryAfterDate: Date
        +get [RPC_TRANSFER_PROTOCOL_META_SYMBOL]()
    }
    class CFBrowserRendering {
        +fetchContent(url)
        +client: CloudFlareHTTP
    }
    class ServiceNodeResourceDrainError {
        <<StatusCode 50303>>
    }

    RateLimitTriggeredError --|> ApplicationError
    ServiceNodeResourceDrainError --|> ApplicationError
    CFBrowserRendering ..> ServiceNodeResourceDrainError : throws on 429
    
    note for RateLimitTriggeredError "Maps internal 42903 to HTTP 429\nand generates Retry-After header"
    note for CFBrowserRendering "Converts provider 429 into\ninternal 50303 resource drain"
```

### Rate Limit Protocol Metadata
The `RateLimitTriggeredError` class implements a custom getter for `RPC_TRANSFER_PROTOCOL_META_SYMBOL` [src/services/errors.ts:75-86](). This allows it to dynamically inject the standard `Retry-After` header into the HTTP response.

- **Dynamic Header Injection**: The getter merges existing metadata with a `Retry-After` header [src/services/errors.ts:81-85]().
- **Format Handling**: If `retryAfter` (seconds) is provided, it is used directly [src/services/errors.ts:68](). If `retryAfterDate` is provided, it is formatted as a UTC GMT string per RFC 7231 (e.g., `ddd, DD MMM YYYY HH:mm:ss GMT`) using `dayjs` [src/services/errors.ts:83]().

**Sources:**
- [src/services/errors.ts:63-87]()
- [src/services/cf-browser-rendering.ts:31-48]()

---

# Page: Utility Services

# Utility Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [src/dto/turndown-tweakable-options.ts](src/dto/turndown-tweakable-options.ts)
- [src/lib/json-parse-stream.ts](src/lib/json-parse-stream.ts)
- [src/services/blackhole-detector.ts](src/services/blackhole-detector.ts)
- [src/services/finalizer.ts](src/services/finalizer.ts)
- [src/services/misc.ts](src/services/misc.ts)
- [src/services/snapshot-formatter.ts](src/services/snapshot-formatter.ts)
- [src/services/temp-file.ts](src/services/temp-file.ts)
- [src/utils/encoding.ts](src/utils/encoding.ts)
- [src/utils/misc.ts](src/utils/misc.ts)

</details>



Utility services in the Jina Reader codebase provide cross-cutting infrastructure support, ranging from filesystem management and network health monitoring to data serialization across execution contexts. These utilities ensure the system remains resilient, handles non-public network security, and maintains clean temporary data lifecycles.

## TempFileManager

The `TempFileManager` is responsible for managing the lifecycle of temporary files generated during crawling or document processing (e.g., PDF extraction or Office document conversion). It extends the `AbstractTempFileManger` from the `civkit` library and integrates with the system's global finalization logic.

*   **Initialization**: Sets up a temporary root directory for the current process [src/services/temp-file.ts:11-15]().
*   **Cleanup**: Utilizes the `@Finalizer()` decorator to ensure that all temporary files and the root directory are recursively deleted when the service stands down or the process exits [src/services/temp-file.ts:17-22]().

**Sources:**
* [src/services/temp-file.ts:6-23]()
* [src/services/finalizer.ts:8-25]()

## BlackHoleDetector

The `BlackHoleDetector` monitors the health of the Node.js event loop and request processing pipeline. It is designed to detect "Black Hole" states where the process is alive but failing to make progress on concurrent requests, often due to upstream network stalls or internal deadlocks.

### Monitoring Logic
The detector runs a routine every 30 seconds in production environments [src/services/blackhole-detector.ts:23-27](). It tracks three primary timestamps:
1.  `lastIncomingRequestTs`: When the last request started [src/services/blackhole-detector.ts:67-71]().
2.  `lastWorkedTs`: The last time a piece of work successfully completed, updated via `itWorked()` [src/services/blackhole-detector.ts:77-80]().
3.  `lastDoneRequestTs`: When the last request finished [src/services/blackhole-detector.ts:72-75]().

If `concurrentRequests` are high but `lastWorkedTs` has not been updated beyond a calculated `maxDelay` (factoring in a "strike" system), the service logs warnings [src/services/blackhole-detector.ts:48-56](). After 3 strikes, it emits an error which typically triggers a process restart via the infrastructure provider [src/services/blackhole-detector.ts:58-64]().

**Sources:**
* [src/services/blackhole-detector.ts:8-82]()

## PseudoTransfer and Serialization

The `PseudoTransfer` service facilitates the serialization and de-serialization of complex objects (like `Error`, `URL`, and `Buffer`) across thread boundaries, such as when passing data between the main thread and worker threads.

| Object Type | Marshalling Strategy | Unmarshalling Strategy |
| :--- | :--- | :--- |
| `Error` | Uses `marshalErrorLike` to capture stack and properties [src/services/pseudo-transfer.ts:23]() | Restores prototype chain [src/services/pseudo-transfer.ts:24-27]() |
| `URL` | Extracts `href` string [src/services/pseudo-transfer.ts:44]() | Reconstructs `new URL(input.href)` [src/services/pseudo-transfer.ts:45]() |
| `Buffer` | Passes raw `Uint8Array` or `Buffer` [src/services/pseudo-transfer.ts:57]() | Wraps in `Buffer.from()` if input is not already a Buffer [src/services/pseudo-transfer.ts:56]() |

**Sources:**
* [src/services/pseudo-transfer.ts:7-65]()

## Encoding and Stream Utilities

The codebase provides specialized utilities for decoding file streams and blobs into strings, ensuring robust handling of various character encodings beyond standard UTF-8.

*   **`decodeFileStream`**: Converts a Node.js `Readable` stream into a string by piping it through a `TextDecoderStream` [src/utils/encoding.ts:11-24]().
*   **`readBlob`**: Asynchronously reads a `Blob` object and decodes its content using the specified encoding [src/utils/encoding.ts:42-55]().
*   **`WEB_SUPPORTED_ENCODINGS`**: A comprehensive set of supported encodings including legacy windows (e.g., `cp1252`) and ISO-8859 variants to ensure compatibility with diverse web content [src/utils/encoding.ts:7-9]().

**Sources:**
* [src/utils/encoding.ts:7-55]()

## Markdown and Formatting Utilities

### FormattedPageDto
The `FormattedPageDto` is a data transfer object that standardizes the representation of a crawled page. It includes a `textRepresentation` getter that intelligently constructs a Markdown summary based on available fields like `title`, `url`, `content`, `images`, and `links` [src/services/snapshot-formatter.ts:61-183](). It is marked as pseudo-transferable to allow movement across worker threads [src/services/snapshot-formatter.ts:185]().

### Snapshot Formatting Routine
The `SnapshotFormatter` uses the `generalSnapshotRoutine` to prepare the DOM and metadata [src/services/snapshot-formatter.ts:217](). It supports multiple output modes including `markdown`, `html`, `text`, `screenshot`, and `pageshot` [src/services/snapshot-formatter.ts:212-215]().

### Attribute Cleaning
The `cleanAttribute` utility is used to normalize string attributes by replacing excessive whitespace and newlines with a single newline character [src/utils/misc.ts:3-5]().

**Sources:**
* [src/services/snapshot-formatter.ts:61-220]()
* [src/utils/misc.ts:3-5]()

## Network and IP Utilities

The system includes robust utilities for validating IP addresses and CIDR ranges to prevent Server-Side Request Forgery (SSRF) and ensure requests do not target internal infrastructure.

### Non-Public Range Validation
The `isIPInNonPublicRange` function checks if a given IP belongs to private or reserved ranges (RFC 1918, Loopback, etc.) [src/utils/ip.ts:158-168](). This is enforced in `MiscService.assertNormalizedUrl` when `privateIpNotAcceptable` is true [src/services/misc.ts:71-80]().

*   **IPv4 Ranges**: Includes `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `127.0.0.0/8`, and `169.254.0.0/16` [src/utils/ip.ts:131-143]().
*   **IPv6 Ranges**: Includes `fc00::/7`, `fe80::/10`, and loopback `::1/128` [src/utils/ip.ts:146-154]().

### Data Flow: IP Validation
This diagram shows how a raw IP string is processed into a buffer and compared against the `nonPublicCIDRs` registry.

Title: IP Range Validation Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputURL["User Provided URL"]
        IsPrivate["Is this a Private IP?"]
    end

    subgraph "Code Entity Space"
        InputURL -->|extract IP| parseIp["parseIp(ip: string)"]
        parseIp -->|Buffer| CIDRTest["CIDR.test(ip: Buffer)"]
        
        subgraph "Internal Registry"
            nonPublicCIDRs["nonPublicCIDRs: CIDR[]"]
        end
        
        nonPublicCIDRs -->|iterate| CIDRTest
        CIDRTest -->|boolean| isIPInNonPublicRange["isIPInNonPublicRange()"]
    end
    
    isIPInNonPublicRange --> IsPrivate
```

**Sources:**
* [src/utils/ip.ts:56-129]()
* [src/utils/ip.ts:156-168]()
* [src/services/misc.ts:64-105]()

## JSON and Event Stream Utilities

### JSONParserStream
A specialized `Transform` stream for parsing JSON incrementally. It handles complex states such as `EXPECT_VALUE`, `EXPECT_OBJECT`, and `EXPECT_STRING` [src/lib/json-parse-stream.ts:6-20](). It supports handling contaminated inputs (e.g., JSON embedded in other text) via the `expectContaminated` option [src/lib/json-parse-stream.ts:46]().

### Server-Sent Events (SSE)
The system provides two primary classes for handling SSE:
*   **`InputServerEventStream`**: Decodes a raw stream into structured event objects containing `event`, `data`, `id`, and `retry` fields [src/lib/transform-server-event-stream.ts:5-35]().
*   **`OutputServerEventStream`**: Encodes objects or strings into the `text/event-stream` format for delivery to clients [src/lib/transform-server-event-stream.ts:94-135]().

### Data Flow: SSE Encoding
Title: Server-Sent Event Encoding Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        DataObject["Structured Data"]
        SSEStream["text/event-stream"]
    end

    subgraph "Code Entity Space"
        DataObject --> OutputServerEventStream["OutputServerEventStream.encodeRoutine()"]
        
        subgraph "Formatting"
            eventLine["'event: ' + chunk.event"]
            dataLine["'data: ' + JSON.stringify(chunk.data)"]
        end
        
        OutputServerEventStream --> eventLine
        OutputServerEventStream --> dataLine
        
        eventLine --> SSEStream
        dataLine --> SSEStream
    end
```

**Sources:**
* [src/lib/json-parse-stream.ts:93-245]()
* [src/lib/transform-server-event-stream.ts:5-159]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.c8rc.json](.c8rc.json)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [tests/e2e/crawler-options-dto.test.ts](tests/e2e/crawler-options-dto.test.ts)
- [tests/helpers/client.ts](tests/helpers/client.ts)
- [tests/helpers/fixture-server.ts](tests/helpers/fixture-server.ts)

</details>



The Jina Reader codebase employs a robust test infrastructure centered around end-to-end (e2e) verification. The test suite ensures that the crawling, search, and formatting pipelines behave correctly across various configurations, such as different markdown styles, proxy settings, and token budgets.

## Test Infrastructure Overview

The testing process is integrated into the project's build pipeline. Tests are written in TypeScript but are executed against the compiled JavaScript in the `build/` directory to ensure they validate the actual code that runs in production [tests/e2e/crawler-options-dto.test.ts:5-11]().

### CI/CD Integration

The testing suite is a mandatory gate in the CI pipeline, triggered on pull requests and pushes to non-main branches [.github/workflows/ci.yml:1-14]().
*   **Environment**: Tests run on `ubuntu-latest` using Node.js [ .github/workflows/_test.yml:11-22]().
*   **Build Dependency**: The application must be built (`npm run build`) before tests are executed [.github/workflows/_test.yml:30-31]().
*   **Coverage**: Code coverage is tracked using `c8` and uploaded to Codecov [.github/workflows/_test.yml:33-41](). Configuration for coverage includes all source files while excluding test files and scripts [.c8rc.json:1-15]().

### Global Setup and Teardown

The test environment utilizes a global setup pattern to initialize necessary services and a teardown pattern to ensure graceful shutdown.
*   **Fixture Server**: For tests requiring real network paths (e.g., `engine: 'curl'`), a `startFixtureServer` helper provides a local HTTP server that supports status code overrides, redirects, and slow responses [tests/helpers/fixture-server.ts:33-113]().
*   **Service Registry**: The `ThreadedServiceRegistry` manages the lifecycle of worker threads and services during tests.
*   **Finalization**: The system uses a `@Finalizer()` decorator to clean up resources like headless browsers or worker threads after the test suite completes.

## Test Categories

The test suite is categorized based on the functional areas of the Reader and Search services. These categories validate the behavior of the system when processing various HTTP headers and DTO configurations.

| Category | Description | Key Code Symbols |
| :--- | :--- | :--- |
| **DTO Parsing** | Verifies HTTP headers and body fields produce expected `CrawlerOptions`. | `CrawlerOptions` [tests/e2e/crawler-options-dto.test.ts:5-11]() |
| **Content Formats** | Validates compound formats (e.g., `markdown+html`) and SSE transport. | `respondWith`, `Accept` [tests/e2e/crawler-options-dto.test.ts:23-71]() |
| **Validation** | Ensures parameter constraints (e.g., `page` must be positive integer). | `ParamValidationError` [tests/e2e/crawler-options-dto.test.ts:93-116]() |
| **Search Logic** | Validates search query dispatching and result normalization. | `SearcherHost`, `SerpHost` |
| **Markdown Options** | Tests specific markdown transformations and link retention. | `X-Retain-Links`, `gpt-oss` [tests/e2e/crawler-options-dto.test.ts:144-161]() |

### System Test Flow

The following diagram illustrates how the test runner interacts with the system components during an e2e test execution, bridging the test suite to the stand-alone server entrypoints.

**Test Execution Architecture**
```mermaid
graph TD
    subgraph "Test Space"
        Client["tests/helpers/client.ts"]
        Suite["tests/e2e/*.test.ts"]
        Fixture["tests/helpers/fixture-server.ts"]
    end

    subgraph "Code Entity Space"
        CrawlServer["CrawlStandAloneServer"]
        C_Options["CrawlerOptions"]
        Supertest["supertest"]
    end

    Suite -->|"Uses"| Client
    Client -->|"Wraps"| Supertest
    Supertest -->|"POST /"| CrawlServer
    CrawlServer -->|"Parses"| C_Options
    CrawlServer -.->|"Crawls (Optional)"| Fixture
```
Sources: [tests/helpers/client.ts:4-21](), [tests/e2e/crawler-options-dto.test.ts:12-20](), [tests/helpers/fixture-server.ts:1-19]().

## Content Formatting Validation

A significant portion of the tests focuses on the formatting pipeline using `fixtures/sample.html` as a baseline [tests/helpers/client.ts:10-13](). This ensures that raw browser snapshots are transformed into the final LLM-friendly output correctly. Tests verify that retention modes for images and links filter attributes as expected.

**Formatting Logic Mapping**
```mermaid
graph LR
    subgraph "Natural Language Options"
        Compound["Compound Formats"]
        Links["Link Summary"]
        Readability["Readability Bypass"]
    end

    subgraph "Code Implementation"
        C_Options_DTO["crawler-options-dto.test.ts"]
        SSE_Logic["parseSSELines"]
        Retain_Links["X-Retain-Links"]
    end

    Compound --> C_Options_DTO
    Links --> Retain_Links
    Readability --> C_Options_DTO
    C_Options_DTO --> SSE_Logic
```
Sources: [tests/e2e/crawler-options-dto.test.ts:23-71](), [tests/e2e/crawler-options-dto.test.ts:144-161](), [tests/helpers/client.ts:51-59]().

## Child Pages

For detailed information on specific test implementations and how to extend the suite, see the following:

*   **[End-to-End Test Suite](#7.1)**: A deep dive into the individual test files within `tests/e2e/`, covering specific DTO validations (like `X-Page` and `X-Respond-With`), response timing logic, content fidelity assertions, and the non-concurrent execution model of the test runner.

---

# Page: End-to-End Test Suite

# End-to-End Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/e2e/assert-status-code.test.ts](tests/e2e/assert-status-code.test.ts)
- [tests/e2e/compression.test.ts](tests/e2e/compression.test.ts)
- [tests/e2e/content-fidelity.test.ts](tests/e2e/content-fidelity.test.ts)
- [tests/e2e/cookbook-recipes.test.ts](tests/e2e/cookbook-recipes.test.ts)
- [tests/e2e/cookbook-uploads.test.ts](tests/e2e/cookbook-uploads.test.ts)
- [tests/e2e/crawler-options-dto.test.ts](tests/e2e/crawler-options-dto.test.ts)
- [tests/e2e/error-handling.test.ts](tests/e2e/error-handling.test.ts)
- [tests/e2e/html-input.test.ts](tests/e2e/html-input.test.ts)
- [tests/e2e/retain-images.test.ts](tests/e2e/retain-images.test.ts)
- [tests/e2e/retain-links.test.ts](tests/e2e/retain-links.test.ts)
- [tests/e2e/selectors.test.ts](tests/e2e/selectors.test.ts)
- [tests/e2e/stream-output.test.ts](tests/e2e/stream-output.test.ts)
- [tests/e2e/summaries.test.ts](tests/e2e/summaries.test.ts)
- [tests/helpers/client.ts](tests/helpers/client.ts)
- [tests/helpers/fixture-server.ts](tests/helpers/fixture-server.ts)
- [tests/helpers/pdf-fixture.ts](tests/helpers/pdf-fixture.ts)
- [tests/run-unit.ts](tests/run-unit.ts)
- [tests/unit/crawler-options-dto.test.ts](tests/unit/crawler-options-dto.test.ts)
- [tests/unit/filtered-stream.test.ts](tests/unit/filtered-stream.test.ts)
- [tests/unit/ip-utils.test.ts](tests/unit/ip-utils.test.ts)
- [tests/unit/json-parse-stream.test.ts](tests/unit/json-parse-stream.test.ts)
- [tests/unit/languages.test.ts](tests/unit/languages.test.ts)
- [tests/unit/markdown-utils.test.ts](tests/unit/markdown-utils.test.ts)
- [tests/unit/markify.test.ts](tests/unit/markify.test.ts)
- [tests/unit/misc-utils.test.ts](tests/unit/misc-utils.test.ts)
- [tests/unit/pseudo-boolean.test.ts](tests/unit/pseudo-boolean.test.ts)
- [tests/unit/sse-stream.test.ts](tests/unit/sse-stream.test.ts)

</details>



The End-to-End (E2E) test suite for the Jina Reader project provides comprehensive validation of the crawling and search pipelines. These tests run against the compiled build of the application, simulating real-world HTTP requests to the Koa-based servers to ensure that all subsystems—from browser automation to content formatting—work in harmony.

## Test Infrastructure and Runner

The E2E suite is designed to be executed after a full project build. It utilizes the native `node:test` runner but is orchestrated through a custom entry point to manage the lifecycle of the standalone servers.

### Execution Workflow
1.  **Build**: The project is compiled using `tsc` into the `build/` directory [package.json:12]().
2.  **Orchestration**: Tests are executed using `node:test`. The `run-unit.ts` helper demonstrates the pattern of using `run` from `node:test` with `concurrency: false` to ensure stable execution and avoid port conflicts [tests/run-unit.ts:14-21]().
3.  **No Concurrency**: E2E tests are run without concurrency to prevent resource exhaustion on the headless browser pool and ensure predictable timing for performance-sensitive tests.
4.  **Client Helpers**: A centralized client helper in `tests/helpers/client.ts` provides a `supertest` agent tied to the `CrawlStandAloneServer` [tests/helpers/client.ts:4-8](). It includes utility functions like `crawl()` and `crawlWithHeaders()` which default to using a local `sample.html` fixture to ensure tests are deterministic and do not rely on external network stability [tests/helpers/client.ts:10-21]().

### Natural Language to Code Entity Mapping: Test Infrastructure

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| Test Runner | `node:test` | Native Node.js test runner used for all suites [tests/e2e/crawler-options-dto.test.ts:12](). |
| Mock Client | `supertest` | Library used to dispatch HTTP requests to the Koa app [tests/helpers/client.ts:1](). |
| Test Server | `server` (from `crawl.js`) | The `CrawlStandAloneServer` instance targeted by tests [tests/helpers/client.ts:4-7](). |
| HTML Fixture | `SAMPLE_HTML` | A static `sample.html` used to simulate web pages without network calls [tests/helpers/client.ts:10-13](). |
| Fixture Server | `FixtureServer` | A local HTTP server used for testing real network behaviors like status code assertions [tests/helpers/fixture-server.ts:1-30](). |

**Sources:** [tests/helpers/client.ts:1-68](), [tests/run-unit.ts:1-27](), [package.json:12](), [tests/e2e/assert-status-code.test.ts:13-16]()

## Test Coverage Areas

The E2E tests are located in `tests/e2e/` and verify the system's response to various `CrawlerOptions` and HTTP headers.

### 1. Crawler Options and Protocol Logic
*   **DTO Validation**: `crawler-options-dto.test.ts` verifies that the `CrawlerOptions` parser in `src/dto/crawler-options.ts` correctly handles compound formats (e.g., `markdown+html`), `Accept` header negotiation, and parameter validation for fields like `page` [tests/e2e/crawler-options-dto.test.ts:23-116]().
*   **Compression**: `compression.test.ts` validates the `koa-compress.ts` middleware, checking `Accept-Encoding` negotiation (zstd, br, gzip) and the `X-Decompressed-Content-Length` header [tests/e2e/compression.test.ts:4-12]().
*   **SSE Streaming**: `stream-output.test.ts` ensures that compound response formats correctly trigger `text/event-stream` responses and produce valid JSON-encoded events [tests/e2e/stream-output.test.ts:11-39]().
*   **Status Assertions**: `assert-status-code.test.ts` uses a real network fixture to verify that the `assertStatusCode` option correctly throws `AssertionFailureError` on mismatches [tests/e2e/assert-status-code.test.ts:18-145]().

### 2. Content Fidelity and Formatting
*   **Semantic Preservation**: `content-fidelity.test.ts` ensures HTML elements like `<h1>`, `<strong>`, `<blockquote>`, and `<ul>` are correctly transformed into their Markdown equivalents [tests/e2e/content-fidelity.test.ts:11-70]().
*   **Selectors**: `selectors.test.ts` validates `targetSelector` (narrowing content to a specific ID/class) and `removeSelector` (stripping ads or nav bars) [tests/e2e/selectors.test.ts:10-90]().
*   **Images & Links**: `retain-images.test.ts` and `retain-links.test.ts` verify the various retention modes (e.g., `all`, `none`, `alt`, `text`, `gpt-oss`) for handling media and hyperlinks [tests/e2e/retain-images.test.ts:10-113](), [tests/e2e/retain-links.test.ts:10-93]().
*   **HTML Input**: `html-input.test.ts` tests the direct HTML submission path, ensuring entity decoding (e.g., `&amp;`) and Unicode/Emoji preservation [tests/e2e/html-input.test.ts:33-65]().

### 3. Specialized Content and Recipes
*   **Cookbook Recipes**: `cookbook-recipes.test.ts` exercises exact header/body combinations documented for RAG, semantic indexing, and deep research [tests/e2e/cookbook-recipes.test.ts:23-145]().
*   **File Uploads**: `cookbook-uploads.test.ts` verifies multipart/form-data uploads for PDFs, testing text extraction via `pdfjs` and page selection via the `page` parameter [tests/e2e/cookbook-uploads.test.ts:23-150]().
*   **Error Handling**: `error-handling.test.ts` validates the API's error contract, ensuring that `ParamValidationError` or `BudgetExceededError` return consistent JSON bodies [tests/e2e/error-handling.test.ts:11-62]().

**Sources:** [tests/e2e/crawler-options-dto.test.ts:1-165](), [tests/e2e/compression.test.ts:1-163](), [tests/e2e/cookbook-uploads.test.ts:1-150](), [tests/e2e/assert-status-code.test.ts:1-155](), [tests/e2e/stream-output.test.ts:1-54]()

## Implementation Detail: Request Lifecycle in Tests

The following diagram illustrates how an E2E test interacts with the `CrawlStandAloneServer` using the helper client and optional fixture server.

### E2E Test Flow
```mermaid
sequenceDiagram
    participant T as "Test File (e.g. selectors.test.ts)"
    participant H as "tests/helpers/client.ts"
    participant S as "CrawlStandAloneServer"
    participant F as "fixtures/sample.html"
    participant NX as "tests/helpers/fixture-server.ts"

    T->>H: crawl({ targetSelector: '#main' })
    alt Local Fixture
        H->>F: readFileSync()
        F-->>H: HTML Content
    else Real Network Fixture
        T->>NX: startFixtureServer()
        NX-->>T: Fixture URL
    end
    H->>S: POST / (Accept: application/json)
    Note over S: Process via CrawlerHost
    S-->>H: 200 OK (JSON Data)
    H-->>T: Response Object
    T->>T: assert.match(res.body.data.content, /.../)
```

**Sources:** [tests/helpers/client.ts:15-21](), [tests/e2e/selectors.test.ts:11-16](), [tests/e2e/assert-status-code.test.ts:21-23]()

## Adding New Tests

To add a new E2E test, follow these steps:

1.  **Create Test File**: Add a new `.test.ts` file in `tests/e2e/`.
2.  **Import Helpers**: Use `crawl` or `crawlWithHeaders` from `../helpers/client` to simplify request construction [tests/helpers/client.ts:15, 23]().
3.  **Write Assertions**: Use the native `node:test` `describe` and `it` blocks along with `node:assert` [tests/e2e/content-fidelity.test.ts:7-8]().
4.  **Use Fixtures**: For network-level features (like status codes or specific headers), use `startFixtureServer` from `../helpers/fixture-server` [tests/e2e/assert-status-code.test.ts:16, 22]().
5.  **Reference Compiled Code**: When testing internal logic (like DTOs), import from the `../../build/` directory to ensure you are testing the code as it will be deployed [tests/e2e/compression.test.ts:23]().

### Code Entity Association: Testing Utilities

| Utility | File Path | Description |
| :--- | :--- | :--- |
| `crawl` | `tests/helpers/client.ts` | Sends a POST request with default `sample.html` [tests/helpers/client.ts:15](). |
| `getContent` | `tests/helpers/client.ts` | Extracts the `data.content` string from a JSON response [tests/helpers/client.ts:43](). |
| `parseSSELines` | `tests/helpers/client.ts` | Parses `text/event-stream` responses for streaming tests [tests/helpers/client.ts:51](). |
| `startFixtureServer` | `tests/helpers/fixture-server.ts` | Spawns a local HTTP server for network-bound tests [tests/helpers/fixture-server.ts:17](). |
| `buildSimplePdf` | `tests/helpers/pdf-fixture.ts` | Generates an in-memory PDF for upload tests [tests/helpers/pdf-fixture.ts:1-20](). |

**Sources:** [tests/helpers/client.ts:1-68](), [tests/helpers/fixture-server.ts:1-30](), [tests/e2e/cookbook-uploads.test.ts:10-17]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/api/crawler.ts](src/api/crawler.ts)
- [src/api/searcher.ts](src/api/searcher.ts)
- [src/api/serp.ts](src/api/serp.ts)
- [src/dto/crawler-options.ts](src/dto/crawler-options.ts)
- [src/dto/turndown-tweakable-options.ts](src/dto/turndown-tweakable-options.ts)
- [src/services/cf-browser-rendering.ts](src/services/cf-browser-rendering.ts)
- [src/services/common-llm/base.ts](src/services/common-llm/base.ts)
- [src/services/curl.ts](src/services/curl.ts)
- [src/services/errors.ts](src/services/errors.ts)
- [src/services/puppeteer.ts](src/services/puppeteer.ts)
- [src/services/serp/google.ts](src/services/serp/google.ts)
- [src/services/serp/puppeteer.ts](src/services/serp/puppeteer.ts)
- [src/services/snapshot-formatter.ts](src/services/snapshot-formatter.ts)
- [src/utils/encoding.ts](src/utils/encoding.ts)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used within the Jina Reader project. It serves as a technical reference for onboarding engineers to understand the mapping between abstract concepts and their implementation in code.

## Core Concepts

### Snapshot
A `PageSnapshot` is the primary data structure representing the state of a webpage at a specific point in time after it has been processed by a crawler engine. It contains the raw HTML, extracted text, metadata, and optional binary assets like screenshots.

*   **Implementation**: Defined as an interface in `src/services/puppeteer.ts` [src/services/puppeteer.ts:61-96]().
*   **Data Flow**: Generated by `PuppeteerControl`, `CurlControl`, or `CFBrowserRendering`, then passed to `SnapshotFormatter` for transformation into the final output [src/api/crawler.ts:131-170]().
*   **Key Fields**:
    *   `html`: The raw HTML content [src/services/puppeteer.ts:66]().
    *   `shadowExpanded`: HTML with Shadow DOM components flattened [src/services/puppeteer.ts:68]().
    *   `lastMutationIdle`: Timestamp of when the DOM stopped changing [src/services/puppeteer.ts:84]().

### Crawler Engine
An abstraction for the method used to fetch and render a URL. The system supports multiple engines to balance speed, stealth, and rendering accuracy.

| Engine Type | Code Symbol | Description |
| :--- | :--- | :--- |
| **Auto** | `ENGINE_TYPE.AUTO` | Automatically selects between Browser and Curl based on URL heuristics [src/dto/crawler-options.ts:22](). |
| **Browser** | `ENGINE_TYPE.BROWSER` | Uses Puppeteer (Headless Chrome) for full JS rendering [src/dto/crawler-options.ts:23](). |
| **Curl** | `ENGINE_TYPE.CURL` | Uses `libcurl-impersonate` for fast, stealthy HTTP requests without JS [src/dto/crawler-options.ts:24](). |
| **Cloudflare** | `ENGINE_TYPE.CF_BROWSER_RENDERING` | Offloads rendering to Cloudflare's Browser Rendering API [src/dto/crawler-options.ts:25](). |

### SERP (Search Engine Results Page)
Refers to the result set returned by a search engine (Google or Bing). The `SerpHost` orchestrates the retrieval and normalization of these results.

*   **Implementation**: `SerpHost` class in `src/api/serp.ts` [src/api/serp.ts:44]().
*   **Providers**: Includes `GoogleSERP`, `BingSERP`, and API-based providers like `SerperGoogleSearchService` [src/api/serp.ts:81-86]().

---

## Domain Terminology

### Mutation Idle
A state where the DOM has stopped changing for a predefined period (usually 200ms). This is used as a signal that a Single Page Application (SPA) has finished its initial rendering.

*   **Logic**: Tracked via a `MutationObserver` injected into the page [src/services/serp/puppeteer.ts:148-171]().
*   **Trigger**: `CrawlerHost` uses this to decide when a snapshot is "ready" [src/api/crawler.ts:159-162]().

### Sideloading
The process of intercepting browser network requests and fulfilling them with pre-fetched or simulated data. This is used to bypass certain blocks or to inject custom content into a rendered page.

*   **Configuration**: Defined in `ScrappingOptions.sideLoad` [src/services/puppeteer.ts:119-137]().
*   **Mechanism**: `PuppeteerControl` implements this to impersonate resources or proxy specific origins [src/services/puppeteer.ts:120-128]().

### Token Estimation
Calculating the number of tokens a piece of text will consume in an LLM context, specifically using GPT-style encoding.

*   **Function**: `estimateToken` (aliased from `countGPTToken`) [src/api/crawler.ts:43]().
*   **Usage**: Used for budget enforcement and usage reporting [src/api/crawler.ts:269]().

### Bogo Sites
A mechanism to handle specific websites that require specialized access methods or "resort" origins to bypass heavy anti-bot protections.

*   **Implementation**: `BogoSitesControl` manages a list of regex-based handlers [src/api/crawler.ts:127]().
*   **Mechanism**: If a URL matches a registered regex, specialized logic is applied to handle the site's unique requirements [src/api/crawler.ts:127]().

---

## Technical Architecture Diagrams

### Request Lifecycle: From URL to Markdown
The following diagram bridges the natural language request ("Read this URL") to the internal code entities that process it.

**Diagram: Reader Request Flow**
```mermaid
graph TD
    subgraph "Entry Layer"
        URL["Incoming URL Request"] --> CrawlerHost["CrawlerHost (src/api/crawler.ts)"]
    end

    subgraph "Engine Selection"
        CrawlerHost -->|"engine=browser"| Pptr["PuppeteerControl (src/services/puppeteer.ts)"]
        CrawlerHost -->|"engine=curl"| Curl["CurlControl (src/services/curl.ts)"]
        CrawlerHost -->|"engine=cf"| CF["CFBrowserRendering (src/services/cf-browser-rendering.ts)"]
        CrawlerHost -->|"match=bogo"| Bogo["BogoSitesControl (src/services/bogo-sites.ts)"]
    end

    subgraph "Processing Layer"
        Pptr --> Snapshot["PageSnapshot Object"]
        Curl --> Snapshot
        CF --> Snapshot
        Bogo --> Snapshot
        Snapshot --> Formatter["SnapshotFormatter (src/services/snapshot-formatter.ts)"]
        Formatter --> JSDom["JSDomControl (src/services/jsdom.ts)"]
        Formatter --> Markify["MarkifyService (src/services/markify.ts)"]
    end

    subgraph "Output Space"
        Markify --> MD["Markdown Output"]
        JSDom --> Readability["Readability Content"]
    end
```
**Sources**: [src/api/crawler.ts:96-126](), [src/services/snapshot-formatter.ts:192-215](), [src/dto/crawler-options.ts:21-26]().

### Search Orchestration
The search service (`s.jina.ai`) involves a "race" between cached results and live crawling.

**Diagram: Search Execution Logic**
```mermaid
graph LR
    subgraph "SearcherHost (src/api/searcher.ts)"
        Q["Search Query"] --> SearchMethod["search()"]
        SearchMethod -->|"Provider=google"| GSerp["GoogleSERP / SerperGoogleSearchService"]
        SearchMethod -->|"Provider=bing"| BSerp["BingSERP / SerperBingSearchService"]
    end

    subgraph "Enrichment"
        GSerp --> ResultList["WebSearchEntry[]"]
        BSerp --> ResultList
        ResultList --> CrawlerHost["CrawlerHost.crawl() (Concurrent)"]
    end

    subgraph "Persistence"
        CrawlerHost --> Storage["StorageLayer (src/db/noop-storage.ts)"]
        Storage --> DB[("SERPResult Model")]
    end
```
**Sources**: [src/api/searcher.ts:49-76](), [src/api/searcher.ts:105-174](), [src/api/serp.ts:118-186]().

---

## Error Taxonomy

The system uses a custom error hierarchy to drive retry logic and HTTP status mapping.

| Error Class | HTTP Status Mapping | Meaning |
| :--- | :--- | :--- |
| `ServiceBadAttemptError` | 50304 | The request failed but might succeed with a different configuration [src/services/errors.ts:18](). |
| `ServiceBadApproachError` | 50305 | The engine used was blocked or unsuitable for the target [src/services/errors.ts:21](). |
| `SecurityCompromiseError` | 45102 | Request blocked due to potential security/SSRF risks [src/services/errors.ts:45](). |
| `BudgetExceededError` | 40904 | Token or credit budget for the request was exceeded [src/services/errors.ts:39](). |
| `TargetFileTooLargeError` | 41302 | The target file exceeds the maximum allowed size [src/services/errors.ts:60](). |

**Sources**: [src/services/errors.ts:1-63](), [src/api/crawler.ts:37-41](), [src/services/curl.ts:13]().

---

## Utility Definitions

*   **`ProxyProviderService`**: Manages the allocation of proxy IP addresses for crawling [src/api/crawler.ts:44]().
*   **`Readability`**: An integration of Mozilla's Readability library to extract the "main" content of an HTML page, stripping menus and ads [src/services/puppeteer.ts:28]().
*   **`MarkifyService`**: The internal service responsible for converting cleaned HTML into Markdown using Turndown logic [src/services/snapshot-formatter.ts:17]().
*   **`PseudoTransfer`**: A mechanism for serializing complex objects (like `FormattedPageDto`) across worker threads or RPC boundaries [src/services/snapshot-formatter.ts:185]().
*   **`RobotsTxtService`**: Enforces `robots.txt` rules. It fetches and caches the `robots.txt` of an origin and checks if a specific URL is crawlable [src/api/crawler.ts:46]().
*   **`FancyFile`**: A specialized file wrapper used within the `civkit` framework for handling binary data streams [src/api/crawler.ts:19]().
*   **`AsyncLocalContext`**: Provides storage for request-specific state (like favicons or tracking IDs) that persists across asynchronous calls [src/api/crawler.ts:34]().

**Sources**: [src/api/crawler.ts:19-50](), [src/services/snapshot-formatter.ts:17-185]().