<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTBox-dev/chatGPTBox · page 6 Site Adaptations · fetched 2026-11-19 -->

# Site Adaptations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/scripts/verify-search-engine-configs.mjs](.github/workflows/scripts/verify-search-engine-configs.mjs)
- [src/components/DecisionCard/index.jsx](src/components/DecisionCard/index.jsx)
- [src/components/FloatingToolbar/index.jsx](src/components/FloatingToolbar/index.jsx)
- [src/content-script/index.jsx](src/content-script/index.jsx)
- [src/content-script/site-adapters/index.mjs](src/content-script/site-adapters/index.mjs)
- [src/hooks/use-window-theme.mjs](src/hooks/use-window-theme.mjs)

</details>



This document covers the website-specific integration system that enables ChatGPTBox to adapt its behavior and interface to different websites. The site adaptation system provides a unified framework for injecting AI-powered functionality into search engines, video platforms, code repositories, and other web services through configurable CSS selectors and custom initialization logic.

For detailed information about the underlying site adapter architecture, see [Site Adapter System](#6.1). For documentation of individual site implementations, see [Site-Specific Implementations](#6.2).

## Site Configuration Architecture

The site adaptation system is built around a centralized configuration object that maps website hostnames to their specific integration parameters. Each site configuration defines CSS selectors for key page elements and optional custom initialization logic.

### Configuration Entity Mapping
This diagram maps the natural language concepts of site adaptation to the specific code entities defined in `src/content-script/site-adapters/index.mjs`.

```mermaid
graph TB
    subgraph "Site Configuration System"
        ["config Object"] -- "Maps Hostnames to" --> ["SiteConfig Type"]
    end
    
    subgraph "SiteConfig Properties [src/content-script/site-adapters/index.mjs]"
        ["inputQuery"] -- "Target" --> ["Search Input Element"]
        ["sidebarContainerQuery"] -- "Target" --> ["Right Sidebar Area"]
        ["appendContainerQuery"] -- "Target" --> ["Fallback Container"]
        ["resultsContainerQuery"] -- "Target" --> ["Main Content Area"]
        ["action.init"] -- "Logic" --> ["Site-Specific Setup"]
    end
    
    subgraph "Platform Implementations"
        ["youtube.init"]
        ["github.init"]
        ["bilibili.init"]
        ["baidu.init"]
        ["brave.init"]
    end
    
    ["SiteConfig Type"] --> ["inputQuery"]
    ["SiteConfig Type"] --> ["sidebarContainerQuery"]
    ["SiteConfig Type"] --> ["appendContainerQuery"]
    ["SiteConfig Type"] --> ["resultsContainerQuery"]
    ["SiteConfig Type"] --> ["action.init"]
    
    ["action.init"] --> ["youtube.init"]
    ["action.init"] --> ["github.init"]
    ["action.init"] --> ["bilibili.init"]
    ["action.init"] --> ["baidu.init"]
    ["action.init"] --> ["brave.init"]
```

**Site Configuration Data Structure**

The core configuration follows a standardized schema defined in `src/content-script/site-adapters/index.mjs`:

| Property | Type | Purpose |
|----------|------|---------|
| `inputQuery` | `string[] \| function` | CSS selectors for search input elements [src/content-script/site-adapters/index.mjs:23]() |
| `sidebarContainerQuery` | `string[]` | Primary injection points (sidebar areas) [src/content-script/site-adapters/index.mjs:24]() |
| `appendContainerQuery` | `string[]` | Fallback injection points if sidebar unavailable [src/content-script/site-adapters/index.mjs:25]() |
| `resultsContainerQuery` | `string[]` | Results area selectors for top insertion [src/content-script/site-adapters/index.mjs:26]() |
| `action.init` | `function` | Optional custom initialization logic [src/content-script/site-adapters/index.mjs:27]() |

Sources: [src/content-script/site-adapters/index.mjs:17-32]()

## Adapter Implementation Pattern

Site adapters follow a consistent pattern where simple sites use only CSS selector configuration, while complex sites implement custom `init` functions and `inputQuery` functions for content extraction and processing.

```mermaid
graph LR
    subgraph "Adapter Logic Flow"
        ["mountComponent"] -- "Calls" --> ["getInput"]
        ["getInput"] -- "Executes" --> ["inputQuery Function"]
        ["mountComponent"] -- "Selects" --> ["DecisionCard"]
        ["DecisionCard"] -- "Renders" --> ["ConversationCard"]
    end
    
    subgraph "Component Entities"
        ["mountComponent"]:::code
        ["getInput"]:::code
        ["DecisionCard"]:::code
        ["ConversationCard"]:::code
    end
    
    classDef code font-family:monospace;
```

**Custom Initialization Functions**

Complex sites implement `init` functions that handle:
- URL change detection for Single Page Applications.
- DOM mutation observation for dynamic content.
- Conditional mounting based on page context (e.g., GitHub Wiki exclusion [src/content-script/index.jsx:40-42]()).

**Dynamic Content Extraction**

Sites with rich content implement `inputQuery` functions that:
- Extract video subtitles or transcripts.
- Parse repository diffs and issue discussions.
- Generate contextual prompts for AI analysis.

Sources: [src/content-script/index.jsx:39-176](), [src/content-script/index.jsx:178-208](), [src/content-script/site-adapters/index.mjs:133-217]()

## Integration with Content Scripts

The site adaptation system integrates with the main content script through a site detection and mounting pipeline that matches the current hostname against configured sites and injects appropriate UI components.

**Mounting Strategy**

The `mountComponent` function implements a hierarchical injection strategy:
1. **Primary**: Inject into `sidebarContainerQuery` elements (right sidebar) [src/components/DecisionCard/index.jsx:50-52]().
2. **Fallback**: Use `appendContainerQuery` if sidebar unavailable [src/components/DecisionCard/index.jsx:54-57]().
3. **Top Insertion**: Use `resultsContainerQuery` when `config.insertAtTop` is enabled [src/components/DecisionCard/index.jsx:44-49]().

If `alwaysFloatingSidebar` is enabled, the system bypasses site-specific containers and renders a `FloatingToolbar` at a calculated screen position [src/content-script/index.jsx:111-147]().

Sources: [src/content-script/index.jsx:39-176](), [src/components/DecisionCard/index.jsx:19-66](), [src/components/FloatingToolbar/index.jsx:13-161]()

## Site Categories and Use Cases

The site adaptation system supports several distinct categories of websites, each with specialized integration patterns.

**Search Engines**
- **Sites**: Google, Bing, Yahoo, DuckDuckGo, Baidu, Brave, Yandex, etc.
- **Pattern**: CSS selector-based injection into search result sidebars.

| Site | `inputQuery` | `sidebarContainerQuery` |
|------|---------------|-------------------|
| `google` | `input[name='q']`, `textarea[name='q']` | `#rhs` |
| `bing` | `[name='q']` | `#b_context` |
| `baidu` | `input[id='kw']` | `#content_right` |
| `duckduckgo` | `input[name='q']` | `.js-react-sidebar`, `.react-results--sidebar` |

**Specialized Platforms**
- **Video**: YouTube and Bilibili (includes `action.init` for dynamic updates) [src/content-script/site-adapters/index.mjs:133-154]().
- **Code**: GitHub and GitLab (parsing diffs/commits) [src/content-script/site-adapters/index.mjs:155-169]().
- **Q&A/Social**: Stack Overflow, Reddit, Quora, Zhihu [src/content-script/site-adapters/index.mjs:170-193]().

Sources: [src/content-script/site-adapters/index.mjs:32-218]()

## Configuration Verification System

The site adaptation system includes automated verification to ensure CSS selectors remain valid as websites update their layouts. The verification system tests configurations against live websites to detect broken selectors.

The script `.github/workflows/scripts/verify-search-engine-configs.mjs` performs the following:
- Fetches live search pages using `node-fetch` or `globalThis.fetch` [.github/workflows/scripts/verify-search-engine-configs.mjs:146-150]().
- Uses `JSDOM` to parse the response [.github/workflows/scripts/verify-search-engine-configs.mjs:174]().
- Validates `inputQuery`, `sidebarContainerQuery`, `appendContainerQuery`, and `resultsContainerQuery` against the DOM [.github/workflows/scripts/verify-search-engine-configs.mjs:175-193]().

Sources: [.github/workflows/scripts/verify-search-engine-configs.mjs:6-91](), [.github/workflows/scripts/verify-search-engine-configs.mjs:152-204]()

---

