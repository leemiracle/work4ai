<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTBox-dev/chatGPTBox · page 3 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [build.mjs](build.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/background/index.mjs](src/background/index.mjs)
- [src/config/index.mjs](src/config/index.mjs)
- [src/manifest.json](src/manifest.json)
- [src/manifest.v2.json](src/manifest.v2.json)
- [src/popup/Popup.jsx](src/popup/Popup.jsx)
- [src/popup/sections/GeneralPart.jsx](src/popup/sections/GeneralPart.jsx)
- [src/popup/styles.scss](src/popup/styles.scss)
- [src/utils/fetch-sse.mjs](src/utils/fetch-sse.mjs)

</details>



This document provides a high-level overview of the system architecture and core design patterns used in the ChatGPTBox browser extension. It covers the interaction between background scripts, content scripts, the user interface, and the AI service layer.

For detailed implementation of specific subsystems, see [Browser Extension Structure](#3.1), [Configuration System](#3.2), and [AI Service Integration](#3.3).

## Overall System Architecture

ChatGPTBox implements a multi-layered browser extension architecture designed to bridge web content with various AI providers. The system is organized into distinct layers with clear separation of concerns.

### High-Level System Overview

```mermaid
graph TB
    subgraph "Browser Extension Environment"
        BG["Background Script<br/>src/background/index.mjs<br/>executeApi() dispatcher"]
        CS["Content Scripts<br/>src/content-script/index.jsx<br/>mountComponent() lifecycle"]
        UI["Popup/Options UI<br/>src/popup/Popup.jsx<br/>updateConfig() transactions"]
        PANEL["Independent Panel<br/>src/pages/IndependentPanel/"]
    end
    
    subgraph "Core Systems"
        CONFIG["Configuration System<br/>src/config/index.mjs<br/>defaultConfig & migrations"]
        WRAPPERS["Service Wrappers<br/>src/services/wrappers.mjs<br/>Token & Port management"]
        PROXY["Proxy Mechanism<br/>src/background/proxy-generation-state.mjs<br/>Web-to-API bridging"]
    end
    
    subgraph "AI Service Integration Layer"
        API_REG["Provider Registry<br/>src/services/apis/provider-registry.mjs"]
        DISPATCH["executeApi Dispatcher<br/>src/background/index.mjs:268-360"]
        
        subgraph "Implementations"
            CHATGPT_W["ChatGPT Web<br/>src/services/apis/chatgpt-web.mjs"]
            OPENAI_A["OpenAI Compatible<br/>src/services/apis/openai-api.mjs"]
            CLAUDE_A["Claude API<br/>src/services/apis/claude-api.mjs"]
            OTHERS["Other Providers<br/>Gemini, Kimi, Ollama, etc."]
        end
    end
    
    BG --> CONFIG
    BG --> WRAPPERS
    CS --> BG
    UI --> CONFIG
    PANEL --> BG
    
    BG --> DISPATCH
    DISPATCH --> API_REG
    API_REG --> CHATGPT_W
    API_REG --> OPENAI_A
    API_REG --> CLAUDE_A
    API_REG --> OTHERS
```

### AI Service Router Architecture

The `executeApi` function in the background script serves as the central dispatcher. It determines which provider to call based on the user's active configuration and handles the complexity of different authentication methods (API keys vs. web sessions).

```mermaid
graph TB
    subgraph "executeApi() Workflow [src/background/index.mjs:268-360]"
        START["Request Received<br/>(session, port)"]
        DETECT["Model Detection<br/>isUsingChatgptWebModel()<br/>isUsingCustomModel()"]
        AUTH["Auth Retrieval<br/>getChatGptAccessToken()<br/>getClaudeSessionKey()"]
        
        subgraph "Execution Branch"
            WEB_MODE["Web Interface Mode<br/>Proxy Tab / WebSocket"]
            API_MODE["Direct API Mode<br/>fetchSSE()"]
        end
        
        STREAM["Response Streaming<br/>port.postMessage()"]
    end

    START --> DETECT
    DETECT --> AUTH
    AUTH --> WEB_MODE
    AUTH --> API_MODE
    WEB_MODE --> STREAM
    API_MODE --> STREAM
```

**Sources:** [src/background/index.mjs:268-360](), [src/config/index.mjs:37-65](), [src/services/wrappers.mjs:40-46](), [src/utils/fetch-sse.mjs:63-162]()

## Core Architectural Patterns

### 1. Multi-Context Extension Pattern
The extension operates across several isolated environments, coordinated via `webextension-polyfill`:
- **Background (Service Worker/Page):** The "brain" of the extension. It holds the persistent `executeApi` logic and manages the `proxyTab` for web-based AI providers [src/manifest.json:34-36]().
- **Content Scripts:** Injected into target pages. They handle DOM scraping, site-specific UI injection (Site Adapters), and text selection tools [src/manifest.json:56-71]().
- **Popup/Options:** React-based interfaces for user configuration, utilizing a transactional `updateConfig` system to ensure settings are persisted correctly to `Browser.storage.local` [src/popup/Popup.jsx:90-125]().

### 2. Transactional Configuration Management
Configuration is managed centrally in `src/config/index.mjs`. The Popup UI uses a queuing mechanism (`writeQueueRef`) to handle concurrent updates and provides automatic rollback if a settings change fails to persist to the browser's storage [src/popup/Popup.jsx:82-125]().

### 3. Proxy Generation Mechanism
For AI services that only offer a web interface (e.g., ChatGPT Free, Kimi Web), the background script orchestrates a "Proxy Tab". It forwards requests from the content script to a hidden or background-connected tab that has the necessary session cookies to interact with the provider's internal APIs [src/background/index.mjs:83-126]().

**Sources:** [src/background/index.mjs:67-75](), [src/popup/Popup.jsx:102-125](), [src/config/index.mjs:1-26]()

## Component Communication Architecture

The system relies on asynchronous message passing between the UI and the Background orchestration layer.

| Component | Role | Primary Code Entrypoint |
| :--- | :--- | :--- |
| **Background** | API Dispatcher | `registerPortListener` [src/background/index.mjs:268]() |
| **Content Script** | UI Injection | `mountComponent` [src/content-script/index.jsx]() |
| **Popup** | Settings UI | `GeneralPart` [src/popup/sections/GeneralPart.jsx]() |
| **API Layer** | SSE Handling | `fetchSSE` [src/utils/fetch-sse.mjs]() |

### Data Flow: User Query to AI Response
1. **Trigger:** User selects text or uses a keyboard shortcut (`Ctrl+B`) [src/manifest.json:83-89]().
2. **Request:** Content script establishes a `Browser.runtime.connect` port to the background script.
3. **Dispatch:** Background calls `executeApi`, which selects the appropriate provider function (e.g., `generateAnswersWithOpenAICompatibleApi`) [src/background/index.mjs:8-11]().
4. **Stream:** The provider function uses `fetchSSE` to stream chunks of text back through the port to the UI [src/utils/fetch-sse.mjs:88-92]().

**Sources:** [src/background/index.mjs:1-37](), [src/manifest.json:82-114](), [src/popup/Popup.jsx:170-191]()

## Platform Compatibility

The architecture is designed to be cross-platform, supporting both **Manifest V2** (for Firefox) and **Manifest V3** (for Chrome/Edge).

- **Manifest V3:** Uses `service_worker` for background tasks and `host_permissions` for cross-origin AI API calls [src/manifest.json:12-20]().
- **Manifest V2:** Uses a persistent background page to maintain long-lived WebSocket connections for services like Bing Web [src/manifest.v2.json:29-34]().
- **Polyfill:** The `webextension-polyfill` library is used throughout to provide a unified `Browser` API across different browser engines [package.json:70]().

For details, see [Browser Extension Structure](#3.1).

**Sources:** [src/manifest.json:1-5](), [src/manifest.v2.json:1-5](), [build.mjs:146-164]()

---

