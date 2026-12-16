<!-- source: DeepWiki mcp.deepwiki.com · repo brightdata/cli · page 10 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/banner.gif](assets/banner.gif)
- [src/__tests__/browser/snapshot.test.ts](src/__tests__/browser/snapshot.test.ts)
- [src/__tests__/commands/add-mcp.test.ts](src/__tests__/commands/add-mcp.test.ts)
- [src/__tests__/commands/scraper.test.ts](src/__tests__/commands/scraper.test.ts)
- [src/__tests__/utils/client.test.ts](src/__tests__/utils/client.test.ts)
- [src/browser/daemon.ts](src/browser/daemon.ts)
- [src/browser/interaction.ts](src/browser/interaction.ts)
- [src/browser/screenshot.ts](src/browser/screenshot.ts)
- [src/browser/snapshot.ts](src/browser/snapshot.ts)
- [src/commands/add-mcp.ts](src/commands/add-mcp.ts)
- [src/commands/browser.ts](src/commands/browser.ts)
- [src/commands/dataset.ts](src/commands/dataset.ts)
- [src/commands/scraper.ts](src/commands/scraper.ts)
- [src/commands/skill-add.ts](src/commands/skill-add.ts)
- [src/commands/skill.ts](src/commands/skill.ts)
- [src/types/scraper.ts](src/types/scraper.ts)
- [src/utils/client.ts](src/utils/client.ts)
- [src/utils/skill-installer/agents.ts](src/utils/skill-installer/agents.ts)
- [src/utils/skill-installer/brightdata-skills.ts](src/utils/skill-installer/brightdata-skills.ts)
- [src/utils/skill-installer/installer.ts](src/utils/skill-installer/installer.ts)
- [src/utils/skill-installer/prompts/search-multiselect.ts](src/utils/skill-installer/prompts/search-multiselect.ts)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and architectural components within the Bright Data CLI.

## Core Concepts

### AI-Flow
The backend orchestration layer used by Scraper Studio to generate scraper templates from natural language descriptions. The CLI interacts with this via a trigger-and-poll pattern.
*   **Trigger**: `POST /dca/collector/automate_template` [src/commands/scraper.ts:49]()
*   **Polling**: `GET /dca/collector/automate_template/progress` [src/commands/scraper.ts:50]()
*   **Retry Logic**: Implements exponential backoff specifically for the AI-Flow concurrent job cap (HTTP 429) using `AI_TRIGGER_RETRY_BASE_MS` (30s) [src/commands/scraper.ts:74-76]().

### Browser Daemon
A background process that manages a Playwright-controlled Chromium instance. It allows the CLI to maintain a persistent browser session across multiple command executions.
*   **Implementation**: `BrowserDaemon` class in [src/browser/daemon.ts:234]().
*   **Transport**: Uses Unix Domain Sockets on POSIX systems and TCP on Windows (dynamic port assignment based on session name hash) [src/browser/daemon.ts:200-232]().
*   **Lifecycle**: Managed by `ensure_daemon` and `is_daemon_alive` [src/browser/lifecycle.ts:12-15]().

### Collector (DCA)
A "Data Collector Automation" (DCA) entity. In the code, this is synonymous with a "Scraper" created via Scraper Studio.
*   **Collector ID**: A unique identifier (e.g., `c_...`) used to run or heal a scraper [src/types/scraper.ts:56]().
*   **Stub Collector**: A collector created in the Bright Data control panel that does not yet have an AI-generated template [src/commands/scraper.ts:31-39]().

### MCP (Model Context Protocol)
A protocol that allows AI agents (like Claude Code or Cursor) to use the Bright Data CLI as a tool. The CLI provides an `add-mcp` command to inject its configuration into these agents.
*   **Entry Point**: `run_add_mcp` [src/commands/add-mcp.ts:34]().
*   **Config Injection**: Writes to `mcpServers` in agent-specific JSON settings files [src/commands/add-mcp.ts:118-135]().

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CDP** | Chrome DevTools Protocol. Used to connect the Daemon to Bright Data's Scraping Browser. | [src/commands/browser.ts:20]() |
| **DOM Ref** | A unique identifier (`data-bd-ref`) injected into page elements during a `snapshot` to allow subsequent interactions (click, type) to target specific nodes. | [src/browser/snapshot.ts:4]() |
| **Envelope** | A structured JSON object returned by Scraper commands containing status, metadata, and next-step hints. | [src/types/scraper.ts:55-63]() |
| **Hint** | A human-readable suggestion mapped to specific API error patterns (e.g., mapping a 403 to "Check zone permissions"). | [src/utils/client.ts:8-13]() |
| **Pipeline** | A managed dataset scraping job targeting specific platforms (Amazon, LinkedIn, etc.). | [src/commands/dataset.ts:19-63]() |
| **Snapshot** | A semantic representation of the current page's accessibility tree, optimized for LLM consumption. | [src/browser/snapshot.ts:249-252]() |

---

## Data Flow Diagrams

### Scraper Creation Lifecycle
This diagram bridges the natural language prompt provided by the user to the internal API calls and polling states.

Title: Scraper Studio AI Generation Flow
```mermaid
sequenceDiagram
    participant User
    participant CLI as "handle_create_scraper (scraper.ts)"
    participant API as "Bright Data API (/dca/collector)"
    participant AI as "AI-Flow Engine"

    User->>CLI: brightdata scraper create "extract prices"
    CLI->>API: build_template_request() (POST)
    API-->>CLI: collector_id (c_abc)
    CLI->>API: build_ai_request() (POST /automate_template)
    API-->>CLI: trigger_id (ia_xyz)
    
    loop Polling until "done"
        CLI->>API: GET /automate_template/progress
        API-->>CLI: status: "running" | "done" | "failed"
    end

    CLI->>User: build_create_envelope() -> Success
```
**Sources**: [src/commands/scraper.ts:178-193](), [src/commands/scraper.ts:48-60](), [src/types/scraper.ts:10-40]()

### Browser Daemon IPC Architecture
This diagram shows how CLI commands communicate with the persistent `BrowserDaemon`.

Title: Browser CLI to Daemon IPC Mapping
```mermaid
graph TD
    subgraph "CLI Process Space"
        CMD["brightdata browser click --ref 1"]
        SC["send_command (lifecycle.ts)"]
    end

    subgraph "Daemon Process Space"
        BD["BrowserDaemon (daemon.ts)"]
        PH["Page Handler (Playwright)"]
        DRM["dom_refs Map"]
    end

    CMD -->|1. Action: click| SC
    SC -->|2. JSON via Unix/TCP Socket| BD
    BD -->|3. Lookup ref '1'| DRM
    DRM -->|4. Playwright Selector| PH
    PH -->|5. Click Element| PH
    BD -->|6. Daemon_response| SC
    SC -->|7. print()| CMD
```
**Sources**: [src/browser/daemon.ts:234-245](), [src/browser/lifecycle.ts:14-15](), [src/browser/ipc.ts:18](), [src/browser/snapshot.ts:4-5]()

---

## System Components

### HTTP Client Utilities
The `request` wrapper handles Bright Data specific headers and transient error retries.
*   **Backoff**: Uses `compute_backoff` with jitter [src/utils/client.ts:77-85]().
*   **Error Parsing**: Checks for `x-brd-error` or `x-luminati-error` headers [src/utils/client.ts:122-125]().
*   **Body Hints**: Allows commands to provide custom regex patterns to match against error bodies to provide better context [src/utils/client.ts:19-33]().

### Polling Engine
A standardized utility for tracking long-running asynchronous jobs (AI generation, Dataset snapshots).
*   **Function**: `poll_until<T>` [src/utils/polling.ts]().
*   **Terminal States**: Commands define `RUNNING_STATUSES` (e.g., `starting`, `building`, `running`) and poll until the result exits this set [src/commands/dataset.ts:17]().

### Dataset Registry
A hardcoded map of supported managed datasets and their internal Bright Data IDs.
*   **Map**: `DATASET_IDS` [src/commands/dataset.ts:19-63]().
*   **Input Factories**: `build_input` handles platform-specific parameter mapping (e.g., mapping positional CLI args to `keyword` and `url` for Amazon) [src/commands/dataset.ts:122-162]().

**Sources**: [src/utils/client.ts:3-13](), [src/utils/polling.ts:9](), [src/commands/dataset.ts:15-63]()