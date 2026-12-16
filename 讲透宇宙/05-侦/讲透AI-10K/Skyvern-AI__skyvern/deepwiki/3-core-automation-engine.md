<!-- source: DeepWiki mcp.deepwiki.com · repo Skyvern-AI/skyvern · page 3 Core Automation Engine · fetched 2026-11-19 -->

# Core Automation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/constants.py](skyvern/constants.py)
- [skyvern/exceptions.py](skyvern/exceptions.py)
- [skyvern/forge/agent.py](skyvern/forge/agent.py)
- [skyvern/forge/agent_functions.py](skyvern/forge/agent_functions.py)
- [skyvern/forge/sdk/core/rate_limiter.py](skyvern/forge/sdk/core/rate_limiter.py)
- [skyvern/forge/sdk/routes/sdk.py](skyvern/forge/sdk/routes/sdk.py)
- [skyvern/webeye/actions/handler.py](skyvern/webeye/actions/handler.py)
- [skyvern/webeye/browser_artifacts.py](skyvern/webeye/browser_artifacts.py)
- [skyvern/webeye/browser_factory.py](skyvern/webeye/browser_factory.py)
- [skyvern/webeye/browser_manager.py](skyvern/webeye/browser_manager.py)
- [skyvern/webeye/browser_state.py](skyvern/webeye/browser_state.py)
- [skyvern/webeye/real_browser_manager.py](skyvern/webeye/real_browser_manager.py)
- [skyvern/webeye/real_browser_state.py](skyvern/webeye/real_browser_state.py)
- [skyvern/webeye/scraper/domUtils.js](skyvern/webeye/scraper/domUtils.js)
- [skyvern/webeye/scraper/scraper.py](skyvern/webeye/scraper/scraper.py)
- [skyvern/webeye/utils/dom.py](skyvern/webeye/utils/dom.py)
- [skyvern/webeye/utils/page.py](skyvern/webeye/utils/page.py)
- [tests/unit/test_adopted_session_blob_iframe_recovery_e2e.py](tests/unit/test_adopted_session_blob_iframe_recovery_e2e.py)
- [tests/unit/test_adopted_session_download_save.py](tests/unit/test_adopted_session_download_save.py)
- [tests/unit/test_copilot_watchdog.py](tests/unit/test_copilot_watchdog.py)
- [tests/unit/test_download_dir_rebind.py](tests/unit/test_download_dir_rebind.py)
- [tests/unit/test_download_file_action_handler.py](tests/unit/test_download_file_action_handler.py)
- [tests/unit/test_read_blob_url_bytes.py](tests/unit/test_read_blob_url_bytes.py)
- [tests/unit/test_real_browser_manager.py](tests/unit/test_real_browser_manager.py)
- [tests/unit/test_real_browser_state_reload.py](tests/unit/test_real_browser_state_reload.py)
- [tests/unit/test_remote_cdp_driver_release.py](tests/unit/test_remote_cdp_driver_release.py)
- [tests/unit/test_run_sdk_action_failures.py](tests/unit/test_run_sdk_action_failures.py)
- [tests/unit/test_workflow_run_context_eviction.py](tests/unit/test_workflow_run_context_eviction.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Skyvern's core automation engine, which orchestrates end-to-end browser automation workflows. The engine integrates AI-powered agents with Playwright-based browser control to perform intelligent interactions, scraping, and navigation on web pages.

The core automation engine comprises the browser automation engine and an agent system that executes tasks step-by-step, interacting with the web via a richly modeled page element tree. It incorporates scraping, action parsing, action execution, error handling, and browser session management.

For detailed in-depth technical coverage of individual subsystems, consult the related child pages:  
- **ForgeAgent and Step Execution**: [ForgeAgent and Step Execution](#3.1)  
- **Action System**: [Action System](#3.2)  
- **Action Handler and Execution**: [Action Handler and Execution](#3.3)  
- **Web Scraping and Element Identification**: [Web Scraping and Element Identification](#3.4)  
- **Browser Management**: [Browser Management](#3.5)  

## Architecture Overview

The core automation engine is layered into five primary components, integrating with each other seamlessly to perform robust automation. The following diagram maps the high-level system names to their corresponding code entities:

### System to Code Entity Mapping
```mermaid
graph TB
    subgraph "Orchestration Layer"
        ForgeAgent["ForgeAgent<br/>(skyvern/forge/agent.py)"]
        AgentStep["agent_step()"]
        ExecuteStep["execute_step()"]
    end
    
    subgraph "Action Layer"
        ActionHandler["ActionHandler<br/>(skyvern/webeye/actions/handler.py)"]
        ParseActions["parse_actions()<br/>(skyvern/webeye/actions/parse_actions.py)"]
    end
    
    subgraph "Scraping Layer"
        ScrapeWebsite["scrape_website()<br/>(skyvern/webeye/scraper/scraper.py)"]
        ScrapedPage["ScrapedPage<br/>(skyvern/webeye/scraper/scraped_page.py)"]
        InteractableTree["get_interactable_element_tree()"]
        IncrementalScrapePage["IncrementalScrapePage"]
    end
    
    subgraph "Element Interaction Layer"
        DomUtil["DomUtil<br/>(skyvern/webeye/utils/dom.py)"]
        SkyvernElement["SkyvernElement<br/>(skyvern/webeye/utils/dom.py)"]
        SkyvernFrame["SkyvernFrame<br/>(skyvern/webeye/utils/page.py)"]
    end
    
    subgraph "Browser Layer"
        domUtilsJS["domUtils.js<br/>(skyvern/webeye/scraper/domUtils.js)"]
        PlaywrightAPI["Playwright API<br/>Page, Locator, ElementHandle"]
    end
    
    ForgeAgent --> AgentStep
    AgentStep --> ScrapeWebsite
    AgentStep --> ParseActions
    ParseActions --> ActionHandler
    ActionHandler --> DomUtil
    DomUtil --> SkyvernElement
    SkyvernElement --> SkyvernFrame
    SkyvernFrame --> domUtilsJS
    SkyvernFrame --> PlaywrightAPI
    domUtilsJS --> PlaywrightAPI
```

**Sources:** [skyvern/forge/agent.py:159-1030](), [skyvern/webeye/actions/handler.py:1-250](), [skyvern/webeye/scraper/scraper.py:150-230](), [skyvern/webeye/utils/dom.py:90-850](), [skyvern/webeye/scraper/domUtils.js:1-228]()

### Component Responsibilities

| Component                 | Responsibility                                                                                                     | Key Classes/Functions                            |
|---------------------------|-------------------------------------------------------------------------------------------------------------------|-------------------------------------------------|
| **Orchestration Layer**    | Manages the agent lifecycle, step execution, speculative planning, verification, and failure handling.            | `ForgeAgent`, `execute_step()`, `agent_step()`  |
| **Action Layer**           | Parses LLM responses into typed actions and executes them via handlers.                                           | `ActionHandler`, `parse_actions()`, action classes |
| **Scraping Layer**         | Extracts and builds rich interactable element trees and handles incremental scraping and snapshots.               | `scrape_website()`, `ScrapedPage`, `IncrementalScrapePage` |
| **Element Interaction Layer** | Provides high-level element interfaces and DOM utilities for interacting with page elements.                  | `SkyvernElement`, `DomUtil`, `SkyvernFrame`     |
| **Browser Layer**          | Provides low-level browser access, DOM inspection via JS, and Playwright browser management.                      | `domUtils.js`, Playwright APIs                   |

**Sources:** [skyvern/forge/agent.py:159-1030](), [skyvern/webeye/actions/handler.py:1-250](), [skyvern/webeye/scraper/scraper.py:150-230](), [skyvern/webeye/utils/dom.py:90-850](), [skyvern/webeye/scraper/domUtils.js:1-228]()

## Execution Flow

### Step Execution Lifecycle

The following sequence diagram illustrates the core process for executing a single automation step, bridging natural language intent to code execution:

```mermaid
sequenceDiagram
    participant Client
    participant ForgeAgent
    participant BrowserState
    participant ScrapeWebsite
    participant LLM
    participant ParseActions
    participant ActionHandler
    participant SkyvernElement
    participant Playwright
    
    Client->>ForgeAgent: execute_step(task, step)
    ForgeAgent->>BrowserState: get_or_create_for_task()
    BrowserState-->>ForgeAgent: browser_state
    
    ForgeAgent->>ScrapeWebsite: scrape_website(browser_state, url)
    ScrapeWebsite->>Playwright: execute domUtils.js scripts
    Playwright-->>ScrapeWebsite: element tree data
    ScrapeWebsite-->>ForgeAgent: ScrapedPage
    
    ForgeAgent->>ForgeAgent: agent_step(task, step, browser_state)
    ForgeAgent->>LLM: extract_actions_from_llm(scraped_page)
    LLM-->>ForgeAgent: JSON response
    
    ForgeAgent->>ParseActions: parse_actions(json_response)
    ParseActions-->>ForgeAgent: List of Action objects
    
    loop For each Action
        ForgeAgent->>ActionHandler: handle_action(action, page, scraped_page)
        ActionHandler->>SkyvernElement: create_from_incremental(element_id)
        SkyvernElement-->>ActionHandler: skyvern_element
        ActionHandler->>Playwright: perform interaction (click/fill/etc)
        Playwright-->>ActionHandler: ActionResult
        ActionHandler-->>ForgeAgent: ActionResult collected
    end
    
    ForgeAgent-->>Client: (Step, AgentStepOutput, Next Step)
```

**Sources:** [skyvern/forge/agent.py:308-706](), [skyvern/webeye/scraper/scraper.py:140-392](), [skyvern/webeye/actions/handler.py:349-622]()

### Key Phases in `ForgeAgent.execute_step()`

1. **Initialization**: Validates step execution capability and obtains a `BrowserState` via the `BrowserManager`. [skyvern/forge/agent.py:308-350]()
2. **Scraping**: Runs `domUtils.js` to identify interactable elements and constructs a `ScrapedPage`. [skyvern/webeye/scraper/scraper.py:140-230]()
3. **LLM Decision**: Prepares prompts including goals and page snapshots to call the LLM API handler. [skyvern/forge/agent.py:742-915]()
4. **Action Parsing**: Converts LLM JSON into typed `Action` objects (e.g., `ClickAction`, `InputTextAction`). [skyvern/webeye/actions/actions.py:106-270]()
5. **Action Execution**: Dispatches actions to the `ActionHandler` for physical browser interaction. [skyvern/webeye/actions/handler.py:349-622]()
6. **Post-Processing**: Checks for completion criteria and persists artifacts like screenshots and HAR logs. [skyvern/forge/agent.py:600-850]()

For details, see [ForgeAgent and Step Execution](#3.1).

## Core Components Overview

### ForgeAgent: The Agent Orchestrator
The `ForgeAgent` class is the primary orchestrator managing the agent's lifecycle. It maintains an `AsyncOperationPool` for background tasks like monitoring downloads and TOTP polling. [skyvern/forge/agent.py:159-1030]()

### Action System
Actions define atomic browser operations. The system uses a class hierarchy where `WebAction` requires an `element_id` and `DecisiveAction` indicates a terminal state. [skyvern/webeye/actions/actions.py:106-270]()
For details, see [Action System](#3.2).

### Action Handler and Execution
The `ActionHandler` maps logical actions to Playwright commands. It handles complex sequences like `InputTextAction` which might involve clearing fields or handling auto-completes. [skyvern/webeye/actions/handler.py:349-622]()
For details, see [Action Handler and Execution](#3.3).

### Web Scraping and Element Identification
The scraping subsystem extracts a detailed element tree. It uses `domUtils.js` to collect interactable elements and visible bounding rectangles. [skyvern/webeye/scraper/scraper.py:140-230]()
For details, see [Web Scraping and Element Identification](#3.4).

### Browser Management
Browser lifecycle is managed by the `BrowserManager` and `BrowserContextFactory`, supporting persistent sessions and session sharing between workflow runs. [skyvern/webeye/real_browser_manager.py:1-100]()
For details, see [Browser Management](#3.5).

## AI Integration Points

The engine leverages LLMs for decision-making beyond just action extraction:
- **Custom Selection Matching**: Resolving ambiguous dropdown options. [skyvern/webeye/actions/handler.py:1100-1300]()
- **SVG Icon Conversion**: Converting SVG shapes into textual descriptions using AI. [skyvern/forge/agent_functions.py:177-288]()
- **Format Validation**: Checking phone number and date formats before input. [skyvern/webeye/actions/handler.py:258-340]()

## Error Handling and Recovery

Skyvern uses a robust exception hierarchy to handle failures:
- **StepTerminationError**: Marks a task as failed. [skyvern/exceptions.py:50-70]()
- **ScrapingFailed**: Triggers retries of the scraping phase. [skyvern/webeye/scraper/scraper.py:18-20]()
- **MissingElement**: Handled by the `ActionHandler` to record an `ActionFailure` without necessarily crashing the task. [skyvern/webeye/actions/responses.py:124]()

**Sources:** [skyvern/forge/agent.py:707-850](), [skyvern/webeye/actions/handler.py:575-622](), [skyvern/webeye/scraper/scraper.py:140-230]()

## Performance Optimizations

- **Caching**: `domUtils.js` caches client rectangles [skyvern/webeye/scraper/domUtils.js:119-129](), and SVG shapes are cached to reduce LLM calls [skyvern/forge/agent_functions.py:154-162]().
- **Incremental Scraping**: Monitors DOM mutations for dynamic components like autocomplete. [skyvern/webeye/scraper/scraper.py:500-600]()
- **Parallelism**: Uses `AsyncOperationPool` for non-blocking monitoring tasks. [skyvern/forge/agent.py:78]()

---

