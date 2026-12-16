<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 8 Tools, Web and Research Capabilities · fetched 2026-11-25 -->

# Tools, Web and Research Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/browser-use.md](docs/browser-use.md)
- [docs/playwright.md](docs/playwright.md)
- [docs/researcher.md](docs/researcher.md)
- [pydantic_ai_harness/browser_use/README.md](pydantic_ai_harness/browser_use/README.md)
- [pydantic_ai_harness/playwright/README.md](pydantic_ai_harness/playwright/README.md)

</details>



This page provides a high-level overview of the capabilities within `pydantic-ai-harness` that connect agents to external systems and the open web. These capabilities enable agents to perform research, interact with web pages, and integrate with various SaaS platforms.

## Research and Search Providers

The `Researcher` capability provides a comprehensive stack for web research, enabling agents to find information and cite sources. It combines several core capabilities to offer a robust research workflow. This includes web search tools that leverage either the model's native search capabilities or local fallbacks like DuckDuckGo, and web fetching tools to read content from URLs. For more advanced search, `Exa` and `You.com` capabilities offer specialized search providers with deep research agents and cited results.

For details, see [Researcher and Search Providers](#8.1).

### Research Capability Overview

```mermaid
graph TD
    A["Agent (Natural Language Goal)"] --> B{{"Researcher Capability"}}
    B --> C["WebSearch (Native/DuckDuckGo)"]
    B --> D["WebFetch (Native/Local)"]
    B --> E["SubAgents (Delegated 'researcher' sub-agent)"]
    B --> F["ToolOutputLimits"]
    C --> G["Search Results"]
    D --> H["Page Content"]
    E --> I["Focused Research Findings"]
    F --> J["Bounded Tool Output"]
    G --> B
    H --> B
    I --> B
    B --> K["Source-backed Answer"]

    subgraph "Search Providers"
        C --- Exa["Exa Search"]
        C --- YouCom["You.com Search"]
    end
```
Sources: [docs/researcher.md:6-10](), [docs/researcher.md:41-50]()

## Browser Automation

Browser automation capabilities allow agents to interact with web pages dynamically, going beyond simple content fetching. The `PlaywrightBrowser` capability provides direct control over a real Chromium browser, enabling actions like navigation, clicking, typing, and inspecting page elements. For more complex, open-ended web tasks, the `BrowserUse` capability delegates to an autonomous browser-use agent, which can interpret natural language goals and execute multi-step browsing workflows.

For details, see [Browser Automation](#8.2).

### Browser Automation Capabilities

```mermaid
graph TD
    A["Agent (Natural Language Goal)"] --> B{{"Browser Automation Capabilities"}}

    subgraph "Direct Browser Control"
        B --> PB["PlaywrightBrowser"]
        PB --> PB_NAV("navigate(url)")
        PB --> PB_CLICK("click(selector)")
        PB --> PB_TYPE("type_text(selector, text)")
        PB --> PB_SNAP("snapshot()")
        PB --> PB_SCREEN("screenshot()")
        PB --> PB_JS("execute_js(script)")
    end

    subgraph "Autonomous Browser Agent"
        B --> BU["BrowserUse"]
        BU --> BU_BROWSE("browse_web(goal)")
        BU_BROWSE --> BU_AGENT["browser-use agent"]
        BU_AGENT --> BU_PERCEPT["Perception-Action Loop"]
        BU_PERCEPT --> BU_DOM["Indexed DOM"]
        BU_PERCEPT --> BU_SCREEN["Screenshots"]
        BU_PERCEPT --> BU_PLAN["Planning"]
        BU_AGENT --> BU_RESULT["Text/JSON Result"]
    end

    PB_NAV --> C["Web Page Interaction"]
    PB_CLICK --> C
    PB_TYPE --> C
    PB_SNAP --> C
    PB_SCREEN --> C
    PB_JS --> C
    BU_RESULT --> D["Task Completion"]
```
Sources: [pydantic_ai_harness/playwright/README.md:3-5](), [docs/playwright.md:8-10](), [pydantic_ai_harness/browser_use/README.md:3-8](), [docs/browser-use.md:8-13]()

## StackOne SaaS Integration

The `StackOne` capability provides tools for integrating with various SaaS platforms, including HRIS, ATS, and CRM systems. This capability allows agents to act on linked SaaS accounts by loading and filtering available tools, understanding how to combine them, and utilizing test fixtures for development and testing.

For details, see [StackOne SaaS Integration](#8.3).

---

