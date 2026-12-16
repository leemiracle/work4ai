<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTBox-dev/chatGPTBox · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [build.mjs](build.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/_locales/en/main.json](src/_locales/en/main.json)
- [src/_locales/zh-hans/main.json](src/_locales/zh-hans/main.json)
- [src/_locales/zh-hant/main.json](src/_locales/zh-hant/main.json)
- [src/background/index.mjs](src/background/index.mjs)
- [src/components/ConversationCard/index.jsx](src/components/ConversationCard/index.jsx)
- [src/components/ConversationItem/index.jsx](src/components/ConversationItem/index.jsx)
- [src/components/DecisionCard/index.jsx](src/components/DecisionCard/index.jsx)
- [src/components/FloatingToolbar/index.jsx](src/components/FloatingToolbar/index.jsx)
- [src/components/InputBox/index.jsx](src/components/InputBox/index.jsx)
- [src/config/index.mjs](src/config/index.mjs)
- [src/config/openai-provider-mappings.mjs](src/config/openai-provider-mappings.mjs)
- [src/content-script/index.jsx](src/content-script/index.jsx)
- [src/content-script/styles.scss](src/content-script/styles.scss)
- [src/hooks/use-window-theme.mjs](src/hooks/use-window-theme.mjs)
- [src/manifest.json](src/manifest.json)
- [src/manifest.v2.json](src/manifest.v2.json)
- [src/popup/Popup.jsx](src/popup/Popup.jsx)
- [src/popup/sections/GeneralPart.jsx](src/popup/sections/GeneralPart.jsx)
- [src/popup/styles.scss](src/popup/styles.scss)
- [src/services/apis/provider-registry.mjs](src/services/apis/provider-registry.mjs)
- [src/utils/fetch-sse.mjs](src/utils/fetch-sse.mjs)
- [tests/unit/services/apis/provider-registry.test.mjs](tests/unit/services/apis/provider-registry.test.mjs)
- [tests/unit/services/apis/thin-adapters.test.mjs](tests/unit/services/apis/thin-adapters.test.mjs)

</details>



This glossary defines technical terms, domain concepts, and architectural jargon specific to the **ChatGPTBox** codebase.

## Core Domain Concepts

### API Mode
A configuration object or identifier representing a specific AI provider and model combination. Unlike the legacy `modelName` string, an `apiMode` can be a complex object containing provider-specific parameters (e.g., `max_tokens`, `temperature`).

*   **Implementation**: Defined as a union of strings (for built-in models) and objects (for custom providers) [src/config/index.mjs:204-270]().
*   **Reconciliation**: The function `reconcileMaterializedApiModeDefaults` ensures that UI selections map correctly to underlying provider configurations [src/config/index.mjs:8-9]().
*   **Sources**: [src/config/index.mjs](), [src/popup/sections/GeneralPart.jsx]()

### Session
The primary data structure representing a single conversation thread. It encapsulates the model configuration, conversation history (records), and current state (e.g., `isRetry`, `done`).

*   **Structure**: Managed via `initSession` [src/services/init-session.mjs:29-29]() and persisted in local storage [src/components/ConversationCard/index.jsx:33-33]().
*   **Data Flow**: 
    1. Created in `mountComponent` [src/content-script/index.jsx:132-136]().
    2. Passed to `ConversationCard` [src/components/ConversationCard/index.jsx:71-76]().
    3. Sent to background via `postMessage` [src/components/ConversationCard/index.jsx:158-158]().
*   **Sources**: [src/components/ConversationCard/index.jsx](), [src/content-script/index.jsx]()

### Proxy Tab
A mechanism used primarily for **ChatGPT Web** integration to bypass cross-origin restrictions and manage authentication. The background script connects to a specific tab (the proxy) to execute requests within that tab's context.

*   **Logic**: Orchestrated by `setPortProxy` which establishes a `runtime.connect` link between the background and a content script acting as a bridge [src/background/index.mjs:83-126]().
*   **Message Forwarding**: Handled by `forwardProxyMessage` to route user queries through the authenticated web session [src/background/index.mjs:57-57]().
*   **Sources**: [src/background/index.mjs]()

---

## Code Entities & Jargon

### Trigger Mode
Determines when the AI assistant should automatically activate on a search engine results page (SERP).
*   `always`: Triggers on every search.
*   `questionMark`: Triggers only if the query ends with `?`.
*   `manually`: Requires a user click.
*   **Reference**: `TriggerMode` enum [src/config/index.mjs:22-26]().

### Selection Tools
A UI feature where a floating toolbar appears when a user selects text on any webpage.
*   **Entry Point**: `toolsConfig` in the content script [src/content-script/index.jsx:6-6]().
*   **Component**: `FloatingToolbar` [src/components/FloatingToolbar/index.jsx]().

### Site Adapter
A configuration object that tells the extension how to scrape search queries and where to inject the AI response UI on specific websites (e.g., Google, GitHub, Bilibili).
*   **Fields**: Includes `sidebarContainerQuery`, `appendContainerQuery`, and `inputQuery` [src/content-script/index.jsx:57-64]().
*   **Sources**: [src/content-script/index.jsx]()

---

## Data Flow Diagrams

### From User Selection to AI Response
This diagram maps the natural language action of "selecting text" to the specific code entities that handle the data flow.

```mermaid
graph TD
    User["User Selects Text"] --> CS_Index["content-script/index.jsx"]
    CS_Index --> FT_Comp["FloatingToolbar Component"]
    FT_Comp --> Init_Sess["initSession() in services/init-session.mjs"]
    Init_Sess --> Port_Conn["Browser.runtime.connect()"]
    Port_Conn --> BG_Index["background/index.mjs"]
    BG_Index --> Exec_API["executeApi Dispatcher"]
    Exec_API --> Provider["Provider API (OpenAI/Claude/etc)"]
    Provider -- "Stream SSE" --> BG_Index
    BG_Index -- "postMessage" --> Conv_Card["ConversationCard/index.jsx"]
    Conv_Card --> MD_Render["MarkdownRender Component"]
```
**Sources**: [src/content-script/index.jsx:130-144](), [src/background/index.mjs:128-149](), [src/components/ConversationCard/index.jsx:191-205]()

### Configuration & Secret Management
How user settings and API keys move from the UI to persistent storage.

```mermaid
graph LR
    subgraph "UI Space (Popup)"
        GP["GeneralPart.jsx"]
        API_Draft["providerApiKeyDraft (State)"]
    end

    subgraph "Logic Space"
        UPC["updateConfig()"]
        PSA["buildProviderSecretUpdate()"]
    end

    subgraph "Storage Space"
        B_Store["Browser.storage.local"]
        D_Config["defaultConfig in config/index.mjs"]
    end

    GP --> API_Draft
    API_Draft --> PSA
    PSA --> UPC
    UPC --> B_Store
    B_Store -- "Hydrate" --> D_Config
```
**Sources**: [src/popup/sections/GeneralPart.jsx:177-180](), [src/popup/sections/GeneralPart.jsx:190-200](), [src/config/index.mjs:1-40]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Context in ChatGPTBox |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events | Used for streaming AI responses in real-time [src/utils/fetch-sse.mjs](). |
| **MV3** | Manifest V3 | The modern browser extension architecture used in `manifest.json` [src/manifest.json:5-5](). |
| **MV2** | Manifest V2 | Legacy architecture supported for specific browsers [src/manifest.v2.json:5-5](). |
| **DNR** | Declarative Net Request | Used in MV3 to modify headers for API authentication [src/manifest.json:43-51](). |
| **SERP** | Search Engine Results Page | The primary target for `Site Adapters` injection [src/content-script/index.jsx:39-76](). |

**Sources**: [src/manifest.json](), [src/manifest.v2.json](), [src/content-script/index.jsx]()