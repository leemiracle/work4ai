<!-- source: DeepWiki mcp.deepwiki.com · repo brightdata/cli · page 4 Data Extraction Commands · fetched 2026-11-17 -->

# Data Extraction Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/banner.gif](assets/banner.gif)
- [src/commands/budget.ts](src/commands/budget.ts)
- [src/index.ts](src/index.ts)

</details>



The Bright Data CLI provides four primary commands for extracting structured data from the web. These commands interface with different backend APIs optimized for specific scraping use cases, ranging from raw HTML extraction to AI-powered discovery and managed datasets.

Every extraction command follows a consistent execution pattern:
1.  **Zone Resolution**: The CLI identifies the appropriate proxy zone (e.g., `cli_unlocker` or `cli_serp`) from the user's account [src/commands/scrape.ts:74-85]().
2.  **Request Construction**: Parameters are mapped to specific API endpoints [src/commands/search.ts:77-101]().
3.  **Visual Feedback**: A terminal spinner provides real-time status during network operations [src/commands/discover.ts:133-134]().
4.  **Polling (Async Mode)**: For long-running jobs, the CLI uses a shared polling engine to track progress until completion [src/utils/polling.ts:25-45]().

### Extraction Command Suite

| Command | Backend Service | Primary Use Case |
| :--- | :--- | :--- |
| `scrape` | **Web Unlocker** | Bypassing bot detection and CAPTCHAs on specific URLs. |
| `search` | **SERP API** | Extracting structured results from Google, Bing, and Yandex. |
| `discover` | **Web Discovery** | Finding and ranking pages based on AI intent and relevance. |
| `pipelines` | **Web Scraper API** | High-volume extraction from 40+ pre-defined platforms. |

---

### 4.1 scrape — Web Unlocker
The `scrape` command is the entry point for the **Web Unlocker API**. It is designed to navigate anti-bot protections, solve CAPTCHAs, and handle JavaScript rendering automatically [src/commands/scrape.ts:15-18]().

*   **Core Function**: `handle_scrape` builds a POST request to the Unlocker endpoint, passing the target URL and headers [src/commands/scrape.ts:122-152]().
*   **Formats**: Supports `markdown` (default), `html`, `json`, and `screenshot` [src/commands/scrape.ts:23-28]().
*   **Geo-targeting**: Users can specify a country code via the `--country` flag to route the request through specific regional proxies [src/commands/scrape.ts:30-31]().

For implementation details on request building and screenshot handling, see **[scrape — Web Unlocker](#4.1)**.

**Sources:** [src/commands/scrape.ts:15-152](), [README.md:201-213]()

---

### 4.2 search — SERP API
The `search` command interfaces with the **SERP (Search Engine Results Page) API**. It translates natural language queries into structured search engine requests [src/commands/search.ts:17-20]().

*   **Engine Mapping**: Supports Google, Bing, and Yandex, mapping CLI flags to specific URL parameters like `uule` (location) or `tbm` (search type) [src/commands/search.ts:77-101]().
*   **Search Types**: Specialized parsers exist for `web`, `news`, `images`, and `shopping` results [src/commands/search.ts:25-28]().
*   **Tabular Rendering**: When not using JSON output, the CLI uses specialized renderers like `print_news_table` to display results cleanly in the terminal [src/commands/search.ts:152-198]().

For details on parameter mapping and result parsing, see **[search — SERP API](#4.2)**.

**Sources:** [src/commands/search.ts:17-198](), [README.md:220-231]()

---

### 4.3 discover — AI-Powered Web Discovery
The `discover` command uses AI to find web pages that match a specific intent. Unlike a standard search, it ranks results by a `relevance_score` and can optionally return full page content [src/commands/discover.ts:15-20]().

*   **AI Intent**: The `handle_discover` function sends the query to the Discovery API, which performs intent ranking [src/commands/discover.ts:117-140]().
*   **Async Polling**: Discovery jobs are often asynchronous; the CLI uses `poll_until` to wait for the AI to finish processing the results [src/commands/discover.ts:142-155]().
*   **Filtering**: Supports temporal filters (e.g., "last 24 hours") and geo-restrictions [src/commands/discover.ts:35-45]().

For details on the polling logic and relevance scoring, see **[discover — AI-Powered Web Discovery](#4.3)**.

**Sources:** [src/commands/discover.ts:15-155](), [src/utils/polling.ts:25-45](), [README.md:238-251]()

---

### 4.4 pipelines — Managed Dataset Scraping
The `pipelines` command (also referred to as `dataset`) triggers managed scraping jobs for 40+ supported platforms like Amazon, LinkedIn, and TikTok [src/commands/dataset.ts:12-16]().

*   **Platform Registry**: The CLI maintains a `DATASET_IDS` map to validate supported platforms [src/commands/dataset.ts:18-62]().
*   **Lifecycle Management**: Jobs move through states: `starting` → `building` → `running` → `ready` [src/commands/dataset.ts:165-175]().
*   **Output Formats**: Supports `json`, `csv`, `ndjson`, and `jsonl` for large-scale data ingestion [src/commands/dataset.ts:75-78]().

For details on the snapshot lifecycle and platform-specific input building, see **[pipelines — Managed Dataset Scraping](#4.4)**.

**Sources:** [src/commands/dataset.ts:12-175](), [README.md:315-328]()

---

### System Architecture: Extraction Flow

The following diagram illustrates how natural language commands are translated into API requests through shared internal utilities.

**Data Extraction Request Flow**
```mermaid
graph TD
    User["User Terminal"] -- "brightdata <cmd> <url/query>" --> Commander["Commander.js (src/index.ts)"]
    
    subgraph Commands ["Command Handlers (src/commands/)"]
        Commander --> Scrape["scrape.ts: handle_scrape"]
        Commander --> Search["search.ts: handle_search"]
        Commander --> Discover["discover.ts: handle_discover"]
        Commander --> Pipelines["dataset.ts: handle_pipelines"]
    end

    subgraph Utils ["Shared Utilities (src/utils/)"]
        Scrape & Search & Discover & Pipelines --> Auth["auth.ts: ensure_authenticated"]
        Scrape & Search & Discover & Pipelines --> Client["client.ts: request/post"]
        Discover & Pipelines --> Polling["polling.ts: poll_until"]
    end

    Client -- "HTTP API Call" --> BRD_API["Bright Data Cloud APIs"]
    BRD_API -- "Response Data" --> Client
    Client --> Output["output.ts: print/print_table"]
    Output --> User
```
**Sources:** [src/index.ts:39-53](), [src/utils/client.ts:10-40](), [src/utils/auth.ts:10-25](), [src/utils/output.ts:15-30]()

### Entity Mapping: CLI to Code

This table bridges the high-level command names to their primary implementation entities within the codebase.

| CLI Command | Code Entry Point | Main Logic Function | Primary Utility Dependency |
| :--- | :--- | :--- | :--- |
| `scrape` | `scrape_command` [src/commands/scrape.ts:106]() | `handle_scrape` [src/commands/scrape.ts:122]() | `build_request` [src/commands/scrape.ts:111]() |
| `search` | `search_command` [src/commands/search.ts:107]() | `handle_search` [src/commands/search.ts:118]() | `build_url` [src/commands/search.ts:77]() |
| `discover` | `discover_command` [src/commands/discover.ts:101]() | `handle_discover` [src/commands/discover.ts:117]() | `poll_until` [src/utils/polling.ts:25]() |
| `pipelines` | `pipelines_command` [src/commands/dataset.ts:108]() | `handle_pipelines` [src/commands/dataset.ts:124]() | `build_input` [src/commands/dataset.ts:84]() |

**Sources:** [src/commands/scrape.ts](), [src/commands/search.ts](), [src/commands/discover.ts](), [src/commands/dataset.ts](), [src/utils/polling.ts]()

---

