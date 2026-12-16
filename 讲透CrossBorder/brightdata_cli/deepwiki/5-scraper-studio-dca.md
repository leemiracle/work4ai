<!-- source: DeepWiki mcp.deepwiki.com · repo brightdata/cli · page 5 Scraper Studio (DCA) · fetched 2026-11-17 -->

# Scraper Studio (DCA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/banner.gif](assets/banner.gif)
- [src/commands/scraper.ts](src/commands/scraper.ts)
- [src/types/scraper.ts](src/types/scraper.ts)

</details>



Scraper Studio (also referred to as DCA, or Data Collector Automation) is the AI-powered subsystem of the Bright Data CLI that enables users to generate, execute, and maintain custom web scrapers using natural language descriptions. Unlike the static `pipelines` command, Scraper Studio dynamically builds scraping logic (templates) tailored to specific target sites.

## Overview

The Scraper Studio lifecycle consists of four primary phases managed via the `brightdata scraper` command group. The system follows a **Collector/DCA model** where a "Collector" entity acts as the container for scraping logic, delivery settings, and versioned templates.

| Phase | Command | Primary API Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Create** | `scraper create` | `/dca/collector` | Generates a new scraper template from a URL and description using AI. |
| **Run** | `scraper run` | `/dca/crawl` / `/dca/trigger` | Executes a scraper against one or more URLs in synchronous or batch mode. |
| **Heal** | `scraper heal` | `refactor_template` | Uses AI to fix broken selectors or logic in an existing scraper. |
| **Approve** | `scraper approve` | `resume_automation_job` | Manually commits or discards changes proposed during a "Heal" operation. |

### System Architecture
The following diagram illustrates the relationship between CLI commands and the underlying DCA API entities.

**DCA Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Extract prices from example.com'"]
    end

    subgraph "CLI Entity Space (src/commands/scraper.ts)"
        CMD_Create["handle_create_scraper"]
        CMD_Run["handle_run_scraper"]
        CMD_Heal["handle_heal_scraper"]
    end

    subgraph "Code Entity Space (src/types/scraper.ts)"
        Collector["Create_template_response (Collector ID)"]
        Template["Ai_progress_response (Template Logic)"]
        Job["Trigger_immediate_response (Execution Job)"]
    end

    UserPrompt --> CMD_Create
    CMD_Create --> Collector
    Collector --> Template
    CMD_Run --> Job
    CMD_Heal --> Template
```

Sources: [src/commands/scraper.ts:1-76](), [src/types/scraper.ts:10-40]()

---

## 5.1 Scraper Create and AI Flow
The creation process is an asynchronous "trigger-and-poll" flow. The CLI first creates a "stub" collector and then triggers an AI automation job to generate the scraping template.

- **Triggering:** The CLI sends a `Trigger_ai_request` containing the target URL and description [src/types/scraper.ts:23-26]().
- **Polling:** It uses `poll_until` to track the `Ai_progress_response` until the status reaches `done` [src/commands/scraper.ts:52-53]().
- **Error Handling:** The system includes specific handling for `429` errors (AI-Flow parallel-job cap) with exponential backoff using `AI_TRIGGER_RETRY_BASE_MS` [src/commands/scraper.ts:74-76]().

For details, see [Scraper Create and AI Flow](#5.1).

Sources: [src/commands/scraper.ts:126-154](), [src/commands/scraper.ts:189-197]()

---

## 5.2 Scraper Run
Running a scraper supports three execution modes depending on the volume of data and urgency. The CLI automatically resolves inputs from positional arguments, the `--urls` flag, or local files.

- **Execution Modes:**
    - **Sync:** Uses `/dca/crawl` for immediate, blocking results [src/commands/scraper.ts:59]().
    - **Immediate:** Uses `/dca/trigger_immediate` for async execution [src/commands/scraper.ts:57]().
    - **Batch:** Uses `/dca/trigger` for high-volume jobs [src/commands/scraper.ts:60]().
- **Automatic Fallback:** If a realtime job exceeds limits (e.g., `realtime job limit`), the CLI can transition the request to batch mode [src/commands/scraper.ts:72]().

For details, see [Scraper Run](#5.2).

Sources: [src/commands/scraper.ts:57-61](), [src/types/scraper.ts:79-92]()

---

## 5.3 Scraper Heal and Approve
When a website's structure changes, the "Heal" flow allows the AI to refactor the template. This process introduces a safety gate where changes are not applied until approved.

- **Healing:** Initiates a `refactor_template` request. The AI generates a diff which is summarized for the user [src/commands/scraper.ts:62](), [src/commands/scraper.ts:110-119]().
- **Approval Gate:** If the status is `pending_answer`, the scraper enters an `AWAITING_APPROVAL` state [src/commands/scraper.ts:54-55]().
- **Resolution:** The `approve` command uses `resume_automation_job` to either `commit` the new template or `discard` it [src/commands/scraper.ts:56]().

For details, see [Scraper Heal and Approve](#5.3).

Sources: [src/commands/scraper.ts:88-102](), [src/types/scraper.ts:104-120]()

---

## Technical Reference Summary

**DCA State Machine**
```mermaid
stateDiagram-v2
    [*] --> Creating: scraper create
    Creating --> Ready: AI Flow Done
    Ready --> Running: scraper run
    Running --> Ready: Job Finished
    Ready --> Healing: scraper heal
    Healing --> AwaitingApproval: status == pending_answer
    AwaitingApproval --> Ready: scraper approve (commit)
    AwaitingApproval --> Ready: scraper approve (discard)
```

Sources: [src/commands/scraper.ts:48-68](), [src/types/scraper.ts:33-39]()

---

