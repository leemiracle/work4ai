<!-- source: DeepWiki mcp.deepwiki.com · repo jina-ai/reader · page 3 Crawling Pipeline · fetched 2026-11-19 -->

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

