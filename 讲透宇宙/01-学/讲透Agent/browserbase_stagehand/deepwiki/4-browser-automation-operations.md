<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 4 Browser Automation Operations · fetched 2026-11-13 -->

# Browser Automation Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/basics/act.mdx](packages/docs/v4/basics/act.mdx)
- [packages/docs/v4/basics/extract.mdx](packages/docs/v4/basics/extract.mdx)
- [packages/docs/v4/basics/observe.mdx](packages/docs/v4/basics/observe.mdx)
- [packages/docs/v4/best-practices/caching.mdx](packages/docs/v4/best-practices/caching.mdx)
- [packages/docs/v4/best-practices/prompting-best-practices.mdx](packages/docs/v4/best-practices/prompting-best-practices.mdx)
- [packages/docs/v4/migrations/browser-use.mdx](packages/docs/v4/migrations/browser-use.mdx)
- [packages/docs/v4/migrations/v3.mdx](packages/docs/v4/migrations/v3.mdx)
- [packages/extension/handlers/handlerUtils/actHandlerUtils.ts](packages/extension/handlers/handlerUtils/actHandlerUtils.ts)
- [packages/extension/services/actService.ts](packages/extension/services/actService.ts)
- [packages/extension/services/cacheService.ts](packages/extension/services/cacheService.ts)
- [packages/extension/services/extractService.ts](packages/extension/services/extractService.ts)
- [packages/extension/services/observeService.ts](packages/extension/services/observeService.ts)
- [packages/extension/tests/act.test.ts](packages/extension/tests/act.test.ts)
- [packages/extension/tests/cache-service.test.ts](packages/extension/tests/cache-service.test.ts)
- [packages/extension/tests/extract.test.ts](packages/extension/tests/extract.test.ts)
- [packages/extension/tests/observe.test.ts](packages/extension/tests/observe.test.ts)
- [packages/extension/tests/service-progress.test.ts](packages/extension/tests/service-progress.test.ts)
- [packages/extension/tests/stagehand-legacy-logging.test.ts](packages/extension/tests/stagehand-legacy-logging.test.ts)

</details>



## Purpose and Scope

This page documents the fundamental browser automation primitives in the Stagehand v4 SDK. These primitives provide the means to interact with web pages, navigate, extract structured data, and discover actionable elements by combining natural language instructions with robust deterministic controls [packages/docs/v4/migrations/browser-use.mdx:11-13]().

Stagehand v4 introduces a protocol-first architecture that achieves parity across TypeScript, Python, and Go while enabling high-performance client-server interactions tightly integrated with browser runtimes. The core automation operations serve as the foundation for building reliable, cost-effective AI-driven browser automation workflows [packages/docs/v4/migrations/browser-use.mdx:11-13]().

The primary categories of browser automation operations are:

- **Semantic Actions (`act()`)**
- **Structured Data Extraction (`extract()`)**
- **Element Discovery (`observe()`)**
- **Page Operations and Navigation**
- **Locator and Element Interaction**
- **WebMCP: Web Model Context Protocol**

Each category is detailed in dedicated child pages linked below.

Sources: [packages/docs/v4/migrations/browser-use.mdx:11-13]()

---

## Core Operations Overview

The primary interfaces for automation reside in the `Stagehand` [packages/docs/v4/basics/act.mdx:21-27]() and `Page` classes [packages/extension/services/actService.ts:36-36](). These classes provide access to AI primitives `act()`, `extract()`, and `observe()`, along with deterministic APIs for navigation, element interaction, and protocol-level tools.

| Operation               | Method / Interface                      | Purpose                                                      | Returns                  | Detailed Coverage                                   |
|-------------------------|---------------------------------------|--------------------------------------------------------------|--------------------------|----------------------------------------------------|
| **Semantic Actions**    | `stagehand.act(instruction \| action)` | Perform natural language or deterministic web page actions    | `Promise<ActResult>`      | [act() - Semantic Action Execution](#4.1)   |
| **Structured Extraction** | `stagehand.extract(instruction, schema)` | Extract strongly-typed data from page content using schemas   | `Promise<T>`              | [extract() - Structured Data Extraction](#4.2) |
| **Element Discovery**    | `stagehand.observe(instruction)`      | Discover actionable elements and generate `Action`s           | `Promise<Action[]>`       | [observe() - Element Discovery](#4.3)       |
| **Page Navigation**      | `page.goto(url, options)`, `reload()`, etc. | Navigate pages and manage page lifecycle                      | `Promise<Response \| null>` | [Page Operations and Navigation](#4.4)         |
| **Locator and Interaction** | `page.locator(selector)`, coordinate clicks, key presses | Target elements (incl. Shadow DOM, iframes), interact precisely | `Locator` and others       | [Locator and Element Interaction](#4.5)       |
| **WebMCP tools**         | `page.tools()`, `tool.invoke()`       | Access and invoke WebMCP-registered page tools                 | `Promise<WebMCPTool[]>`   | [WebMCP - Web Model Context Protocol](#4.6)   |

### Diagram: Mapping Natural Language and Code Entities

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Instruction["\"Natural language instruction\""]
        Schema["\"Extraction Schema (Zod/Pydantic/Go struct)\""]
    end

    subgraph "Code_Entity_Space"
        Stagehand["Stagehand"]
        ActFn["act(instruction|action)"]
        ExtractFn["extract(instruction, schema)"]
        ObserveFn["observe(instruction)"]
        Page["Page"]
        Locator["Locator"]
    end

    Instruction --> Stagehand
    Schema --> Stagehand

    Stagehand --> ActFn
    Stagehand --> ExtractFn
    Stagehand --> ObserveFn

    ActFn --> Page
    ExtractFn --> Page
    ObserveFn --> Page
    Page --> Locator
```

Sources: [packages/docs/v4/migrations/browser-use.mdx:11-32](), [packages/docs/v4/basics/act.mdx:30-33](), [packages/docs/v4/basics/extract.mdx:48-48](), [packages/docs/v4/basics/observe.mdx:31-31]()

---

## Operation Execution Flow

The interaction flow between your code, Stagehand primitives, browser runtime, and model providers can be depicted as follows:

### Diagram: Execution Flow of Key Operations

```mermaid
sequenceDiagram
    participant ClientCode as User Code
    participant SHPage as Page
    participant LLM as Model Gateway / LLM
    participant Browser as Browser Runtime

    ClientCode->>SHPage: page.goto("https://example.com")
    activate SHPage
    SHPage->>Browser: CDP Navigate URL
    Browser-->>SHPage: Network response
    SHPage-->>ClientCode: Response or null
    deactivate SHPage

    ClientCode->>SHPage: stagehand.act("click submit")
    activate SHPage
    SHPage->>LLM: Run inference (snapshot + instruction)
    LLM-->>SHPage: Action object
    SHPage->>Browser: execute action on page
    Browser-->>SHPage: success/failure
    SHPage-->>ClientCode: ActResult
    deactivate SHPage

    ClientCode->>SHPage: stagehand.extract("extract data", schema)
    activate SHPage
    SHPage->>LLM: Run inference (snapshot + instruction)
    LLM-->>SHPage: Parsed data payload
    SHPage-->>ClientCode: structured data result
    deactivate SHPage
```

Sources: [packages/docs/v4/basics/act.mdx:30-33](), [packages/docs/v4/basics/extract.mdx:48-48](), [packages/docs/v4/basics/observe.mdx:31-31]()

---

## Sub-Topics and Child Pages Overview

### 4.1 `act()` - Semantic Action Execution

`act()` allows executing precise, single-step actions described in natural language or replayed deterministically via `Action` objects from `observe()`. It supports options such as `selfHeal` for selector correction and `cache` to control server-side caching [packages/docs/v4/basics/act.mdx:6-218]().

The return value, `ActResult`, contains execution success, messages, performed actions, and caching metadata. Use `act()` to build robust, understandable automations, breaking flows into small discrete steps for best reliability.

For in-depth usage, options, best practices, and differences from deterministic page APIs, see [act() - Semantic Action Execution](#4.1).

Sources: [packages/docs/v4/basics/act.mdx:6-218]()

### 4.2 `extract()` - Structured Data Extraction

`extract()` extracts structured data guided by a schema specification (Zod in TS, Pydantic in Python, Go structs). It validates extracted data against the schema, returning fully typed results [packages/docs/v4/basics/extract.mdx:6-332]().

`extract()` is ideal for scraping data in the expected shape and handling schema variants such as arrays, primitives, nested objects.

For schema definitions, cross-language compatibility, options, and reliability tips, see [extract() - Structured Data Extraction](#4.2).

Sources: [packages/docs/v4/basics/extract.mdx:6-332]()

### 4.3 `observe()` - Element Discovery

`observe()` discovers actionable elements on a web page matching your instruction. Returns a list of `Action` objects with selectors, descriptions, and methods [packages/docs/v4/basics/observe.mdx:6-256]().

The common pattern is to use `observe()` followed by `act()` with cached `Action`s for deterministic replay and cost reduction. Use `observe()` to validate elements before executing critical steps or to build action maps dynamically.

For detailed usage scenarios, return types, and recommended practices, see [observe() - Element Discovery](#4.3).

Sources: [packages/docs/v4/basics/observe.mdx:6-256]()

### 4.4 Page Operations and Navigation

The `Page` class offers deterministic navigation and context operations complementing AI-powered primitives:

- `goto(url, options)`, `reload()`, `goBack()`, `goForward()`
- `waitForLoadState(state)`
- `evaluate()`, `addInitScript()`
- `screenshot()`
- Navigation state and response handling returning main-document `Response`

These methods integrate seamlessly with AI-driven steps for controlled browsing sessions.

For a comprehensive reference of signatures, options, and behaviors, see [Page Operations and Navigation](#4.4).

Sources: [packages/extension/services/actService.ts:36-36]()

### 4.5 Locator and Element Interaction

Stagehand’s locator system supports deep traversal into Shadow DOMs and cross-iframe (OOPIF) contexts using `deepLocator()` or `>>` selector chains. Methods enable click, hover, drag-and-drop by coordinates or locators, text input (`type()`), key presses (`keyPress()`), and accessibility tree snapshots [packages/extension/handlers/handlerUtils/actHandlerUtils.js:6-6]().

This allows precise and low-level control of complex page elements where natural language is insufficient or inefficient.

For details on locator syntax, element interaction primitives, and useful snapshot structures, see [Locator and Element Interaction](#4.5).

Sources: [packages/extension/handlers/handlerUtils/actHandlerUtils.js:6-6]()

### 4.6 WebMCP - Web Model Context Protocol

WebMCP exposes first-party, page-registered tools accessible via page tools and tool invocation helpers. These tools offer standardized interaction surfaces for extended functionality on pages, often requiring special Chrome flags for enhanced capabilities [packages/docs/v4/migrations/browser-use.mdx:28-30]().

WebMCP supports listing available tools, invoking them with options, and handling invocation results asynchronously.

For in-depth protocol details, tool types, and experimental flags, see [WebMCP - Web Model Context Protocol](#4.6).

Sources: [packages/docs/v4/migrations/browser-use.mdx:28-30]()

---

## Summary Diagram: Natural Language Instructions to Browser Actions

```mermaid
graph TD
    NaturalLang["\"User Instruction\""]
    Schema["\"Extraction Schema\""]
    StagehandAPI["Stagehand SDK"]
    Runtime["Extension Runtime"]
    Browser["Chromium Browser"]

    NaturalLang -->|act()/observe()/extract()| StagehandAPI
    Schema -->|validation| StagehandAPI
    StagehandAPI --> Runtime
    Runtime --> Browser
    Runtime -->|snapshots| StagehandAPI
    StagehandAPI -->|actions| Runtime
```

Sources: [packages/docs/v4/migrations/browser-use.mdx:11-32]()

---

For detailed usage, examples, and best practices, explore the child pages:

- [act() - Semantic Action Execution](#4.1)
- [extract() - Structured Data Extraction](#4.2)
- [observe() - Element Discovery](#4.3)
- [Page Operations and Navigation](#4.4)
- [Locator and Element Interaction](#4.5)
- [WebMCP - Web Model Context Protocol](#4.6)

---

