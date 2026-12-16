# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_IN.md](README_IN.md)
- [README_ZH.md](README_ZH.md)
- [screenshots/preview_github_rightclickmenu.jpg](screenshots/preview_github_rightclickmenu.jpg)
- [screenshots/preview_google_floatingwindow_conversationbranch.jpg](screenshots/preview_google_floatingwindow_conversationbranch.jpg)
- [screenshots/preview_independentpanel.jpg](screenshots/preview_independentpanel.jpg)
- [screenshots/preview_reddit_selectiontools.jpg](screenshots/preview_reddit_selectiontools.jpg)
- [screenshots/preview_settings.jpg](screenshots/preview_settings.jpg)
- [screenshots/preview_youtube.jpg](screenshots/preview_youtube.jpg)
- [src/manifest.json](src/manifest.json)
- [src/manifest.v2.json](src/manifest.v2.json)
- [src/popup/Popup.jsx](src/popup/Popup.jsx)
- [src/popup/styles.scss](src/popup/styles.scss)
- [src/utils/fetch-sse.mjs](src/utils/fetch-sse.mjs)

</details>



## Purpose and Scope

ChatGPTBox is a multi-AI browser extension designed to integrate advanced artificial intelligence capabilities deeply into the web browsing experience. It serves as a unified interface for multiple LLM (Large Language Model) providers, including ChatGPT (Web/API), Claude, Bing, Moonshot, and custom OpenAI-compatible endpoints [README.md:80-90](). 

The extension enables real-time interaction through floating dialogs, search engine integrations, page summarization, and an independent conversation dashboard [README.md:86-95](). It is built to be privacy-conscious, transmitting data only when AI features are explicitly triggered [README.md:76-78]().

## System Architecture Overview

ChatGPTBox follows a standard browser extension architecture, utilizing both Manifest V2 and V3 structures to maintain cross-browser compatibility [src/manifest.json:5]()[src/manifest.v2.json:5]().

### Core Extension Architecture

```mermaid
graph TB
    subgraph "Browser Extension Framework"
        BG["background.js<br/>Service Worker / Background Script"]
        CS["content-script.js<br/>Page Injection & Interaction"]
        POP["popup.html / Popup.jsx<br/>Settings Interface"]
        PANEL["IndependentPanel.html<br/>Standalone Chat UI"]
    end
    
    subgraph "Core Logic & State"
        CONFIG["Configuration System<br/>src/config/index.mjs"]
        SSE["fetchSSE<br/>src/utils/fetch-sse.mjs"]
        UTILS["Utility Layer<br/>src/utils/index.mjs"]
    end
    
    subgraph "UI Layer (Preact/React)"
        CONV_CARD["ConversationCard<br/>Chat Logic"]
        INPUT_BOX["InputBox<br/>Text Input"]
        MD_RENDER["MarkdownRender<br/>Formatting"]
    end
    
    subgraph "External AI Services"
        OPENAI["OpenAI / ChatGPT"]
        CLAUDE["Claude.ai"]
        MOONSHOT["Moonshot.cn"]
        BING["Bing.com"]
    end
    
    BG --> CONFIG
    CS --> CONV_CARD
    POP --> CONFIG
    PANEL --> CONV_CARD
    
    CONV_CARD --> INPUT_BOX
    CONV_CARD --> MD_RENDER
    
    BG -.-> SSE
    SSE -.-> OPENAI
    SSE -.-> CLAUDE
    SSE -.-> MOONSHOT
    SSE -.-> BING
```
Sources: [src/manifest.json:34-71](), [src/popup/Popup.jsx:3-26](), [src/utils/fetch-sse.mjs:63-162](), [README.md:90-95]()

### Data Flow and Message Handling

The extension relies on a robust message-passing system between the content scripts (running in the context of web pages) and the background script (handling API orchestration and persistence).

```mermaid
graph LR
    subgraph "Content Script Context"
        Selection["Text Selection / Trigger"]
        UI["ConversationCard.jsx"]
    end

    subgraph "Background Context"
        Dispatcher["executeApi Router"]
        ConfigMgr["getUserConfig / setUserConfig"]
        NetHandler["fetchSSE.mjs"]
    end

    Selection -- "Trigger Message" --> Dispatcher
    UI -- "Request Stream" --> NetHandler
    NetHandler -- "SSE Events" --> UI
    Dispatcher -- "Read/Write" --> ConfigMgr
    ConfigMgr -- "Storage API" --> BrowserStorage[("Browser.storage")]
```
Sources: [src/popup/Popup.jsx:6-8](), [src/utils/fetch-sse.mjs:88-92](), [src/manifest.json:21-30]()

## Key Capabilities

### Multi-AI Service Integration
ChatGPTBox abstracts various AI providers into a common interface. Supported services include:
*   **Web-based**: ChatGPT (Free/Plus), Claude.ai, New Bing, Moonshot [README.md:90]().
*   **API-based**: GPT-3.5/4, Azure OpenAI, Claude API [README.md:90]().
*   **Custom/Self-Hosted**: Supports Ollama, LiteLLM, and One-API via OpenAI-compatible endpoints [README_ZH.md:80-86]().

### Website Integration Framework
The extension injects specialized logic into mainstream sites to enhance their native functionality:
*   **Search Engines**: Google, Bing, DuckDuckGo, Brave [README.md:92]().
*   **Developer Platforms**: GitHub, GitLab, StackOverflow [README.md:91]().
*   **Content Platforms**: YouTube (video summaries), Reddit, Quora, Bilibili, Zhihu [README.md:91]().

### Advanced User Interface
*   **Floating Toolbar**: A context-sensitive bubble that appears upon text selection to trigger translation, summarization, or code explanation [README.md:93]().
*   **Conversation Branches**: Support for multi-branch chat histories within the same session [README.md:95]().
*   **Rendering**: High-fidelity rendering of Markdown, LaTeX math formulas, and syntax-highlighted code blocks [README.md:97]().

## Configuration and Persistence
The extension uses a centralized configuration manager located in `src/config/index.mjs`. 

*   **Default State**: Defined in `defaultConfig` [src/popup/Popup.jsx:4-8]().
*   **Transaction Writes**: The popup interface uses a `writeQueueRef` to ensure configuration updates are handled sequentially, preventing race conditions during storage persistence [src/popup/Popup.jsx:82-105]().
*   **Theme Management**: Supports 'light', 'dark', and 'auto' (system-preference) modes, applied via the `data-theme` attribute [src/popup/styles.scss:1-24]()[src/popup/Popup.jsx:159-161]().

## Technical Structure

| Component | Path | Responsibility |
| :--- | :--- | :--- |
| **Manifest** | `src/manifest.json` | Permissions, background scripts, and content script matches [src/manifest.json:1-114](). |
| **Background** | `background.js` | Orchestrates API calls, manages `cookies` and `webRequest` interception [src/manifest.json:21-36](). |
| **Content Scripts** | `content-script.js` | Injects UI into DOM, handles selection events [src/manifest.json:56-71](). |
| **Popup UI** | `src/popup/Popup.jsx` | Main settings interface using Preact/React and Pico.css [src/popup/Popup.jsx:1-27](). |
| **Network** | `src/utils/fetch-sse.mjs` | Handles Server-Sent Events (SSE) for streaming AI responses [src/utils/fetch-sse.mjs:63-162](). |

Sources: [src/manifest.json](), [src/popup/Popup.jsx](), [src/utils/fetch-sse.mjs](), [src/popup/styles.scss]()

## Getting Started and Architecture Details
For further technical deep-dives, refer to the following sections:
*   **[Getting Started](2)**: Installation and first-time configuration.
*   **[Architecture](3)**: Detailed breakdown of background and content script interactions.
*   **[AI Service Implementations](5)**: How individual providers like OpenAI and Claude are integrated.
*   **[Development Guide](9)**: Build system and contribution workflow.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [README.md](README.md)
- [README_IN.md](README_IN.md)
- [README_JA.md](README_JA.md)
- [README_TR.md](README_TR.md)
- [README_ZH.md](README_ZH.md)
- [src/_locales/en/main.json](src/_locales/en/main.json)
- [src/_locales/zh-hans/main.json](src/_locales/zh-hans/main.json)
- [src/_locales/zh-hant/main.json](src/_locales/zh-hant/main.json)

</details>



This guide covers the installation, initial setup, and basic usage of ChatGPTBox. It provides essential information for getting the extension running and performing common tasks. For detailed system architecture information, see **Architecture**. For comprehensive configuration options, see **Configuration System**.

## Installation

ChatGPTBox is available as a browser extension for multiple platforms. The extension supports both Manifest V2 and V3 browser extension formats for maximum compatibility.

### Browser Store Installation

| Browser | Installation Link | Manifest Support |
|---------|-------------------|-----------------|
| Chrome | [Chrome Web Store](https://chrome.google.com/webstore/detail/chatgptbox/eobbhoofkanlmddnplfhnmkfbnlhpbbo) | V3 Primary |
| Edge | [Microsoft Edge Add-ons](https://microsoftedge.microsoft.com/addons/detail/fission-chatbox-best/enjmfilpkbbabhgeoadmdpjjpnahkogf) | V3 Primary |
| Firefox | [Firefox Add-ons](https://addons.mozilla.org/firefox/addon/chatgptbox/) | V2 Primary |
| Safari | [GitHub Guide](https://github.com/ChatGPTBox-dev/chatGPTBox/wiki/Install#install-to-safarimacos) | Native Safari Extension |
| Android | [GitHub Guide](https://github.com/ChatGPTBox-dev/chatGPTBox/wiki/Install#install-to-android) | Mobile Browser Support |

Sources: [README.md:21-26](), [README.md:50-70]()

### Extension Permissions

The extension requires several permissions to function across different websites and AI services. These are defined in the manifest files.

```mermaid
graph TB
    subgraph "Core Permissions [manifest.json]"
        STORAGE["storage<br/>User Configuration Persistence"]
        COOKIES["cookies<br/>AI Service Authentication"]
        TABS["tabs<br/>Page Content Access"]
        CONTEXT["contextMenus<br/>Right-click Integration"]
    end
    
    subgraph "AI Service Host Permissions"
        CHATGPT["chatgpt.com<br/>ChatGPT Web Integration"]
        OPENAI["openai.com<br/>API Access"]
        CLAUDE["claude.ai<br/>Claude Web Integration"]
        BING["bing.com<br/>Bing Chat Integration"]
        MOONSHOT["moonshot.cn<br/>Moonshot/Kimi Integration"]
    end
    
    subgraph "Universal Access"
        ALL_URLS["host_permissions<br/>Content Script Injection"]
        WEB_REQUEST["webRequest<br/>API Interception"]
    end
    
    STORAGE --> CONFIG["getUserConfig / setUserConfig"]
    COOKIES --> AUTH["Session Management"]
    TABS --> INJECT["run() Entrypoint"]
    CONTEXT --> MENU["Context Menu Actions"]
    
    CHATGPT --> API_ROUTER["executeApi Dispatcher"]
    OPENAI --> API_ROUTER
    CLAUDE --> API_ROUTER
    
    ALL_URLS --> CONTENT_SCRIPTS["content-script.js"]
    WEB_REQUEST --> PROXY["Background Request Proxy"]
```

Sources: [src/manifest.json:12-40](), [src/manifest.v2.json:12-27]()

## Initial Setup and Configuration

### First Launch Configuration

When first installed, ChatGPTBox opens the configuration interface via the `Popup` component. The setup process involves several key configuration areas managed in `src/popup/Popup.jsx`.

```mermaid
graph LR
    subgraph "Popup UI [Popup.jsx]"
        GENERAL["GeneralPart<br/>Basic Settings"]
        FEATURE["FeaturePages<br/>Site Integration"]
        MODULES["ModulesPart<br/>Feature Control"]
        ADVANCED["AdvancedPart<br/>Expert Options"]
        SELECTION["SelectionTools<br/>Bubble Config"]
    end
    
    subgraph "Key State [config.js]"
        LANGUAGE["preferredLanguage<br/>i18n Preference"]
        THEME["themeMode<br/>Light/Dark/Auto"]
        TRIGGER["triggerMode<br/>Always/Manually/Smart"]
        API_MODE["apiMode<br/>Provider Selection"]
    end
    
    GENERAL --> LANGUAGE
    GENERAL --> THEME
    GENERAL --> TRIGGER
    GENERAL --> API_MODE
    
    FEATURE --> SITE_ADAPTERS["Site Adapters"]
    MODULES --> FEATURE_TOGGLE["Module Toggles"]
    SELECTION --> BUBBLE_TOOLS["Floating Toolbar"]
```

Sources: [src/_locales/en/main.json:2-9](), [src/_locales/en/main.json:67-72]()

### Essential Configuration Steps

1.  **Language Selection**: The extension supports multiple languages including English, Chinese (Simplified/Traditional), Japanese, Indonesian, and Turkish.
2.  **AI Service Setup**: Choose between `ChatGPT (Web)`, `Claude.ai (Web)`, `Bing (Web)`, or `Custom Model` (API).
3.  **Trigger Mode**: 
    *   **Always**: Automatically triggers on search results.
    *   **Manually**: Requires clicking the icon or using a shortcut.
    *   **Smart**: Triggers when a query ends with a question mark (?).
4.  **Site Integration**: Enable/disable integration for specific sites like YouTube, GitHub, or Reddit.

Sources: [src/_locales/en/main.json:67-83](), [README.md:98]()

## Basic Usage Patterns

### Keyboard Shortcuts

ChatGPTBox provides several keyboard shortcuts for quick access, defined in the browser manifest.

| Shortcut | Command Name | Description |
|----------|--------------|-------------|
| `Ctrl+B` | `newChat` | Call up the chat dialog box on any page |
| `Alt+B` | `summarizePage` | Summarize the current page via context menu action |
| `Ctrl+Shift+H` | `openConversationPage` | Open the independent standalone chat page |
| - | `openConversationWindow` | Open a standalone conversation window |
| - | `closeAllChats` | Close all active floating chat cards on the current page |

Sources: [src/manifest.json:83-113](), [README.md:86-90]()

### Interaction Flow

The following diagram bridges the user actions to the internal message routing logic.

```mermaid
graph TB
    subgraph "User Input"
        KBD["Keyboard Shortcuts"]
        SEL["Text Selection"]
        RCLK["Right Click"]
    end

    subgraph "Content Script [content-script.js]"
        TOOLBAR["FloatingToolbar Component"]
        CARD["ConversationCard Component"]
        SELECTOR["Selection Tool Bubble"]
    end

    subgraph "Background Script [background.js]"
        CMD_LSTN["onCommand Listener"]
        MSG_LSTN["onMessage Listener"]
        API_EXEC["executeApi() Function"]
    end

    KBD -- "browser.commands" --> CMD_LSTN
    SEL -- "Selection Change" --> TOOLBAR
    RCLK -- "Context Menu" --> MSG_LSTN
    
    TOOLBAR -- "sendMessage" --> MSG_LSTN
    MSG_LSTN -- "dispatch" --> API_EXEC
    API_EXEC -- "Stream Response" --> CARD
```

Sources: [src/manifest.json:83-113](), [README.md:93-97]()

## AI Service Integration

The extension supports a wide array of AI providers through the `executeApi` dispatch system:

*   **Web-based (Free)**: Uses browser sessions for `ChatGPT (Web)`, `Claude.ai (Web)`, and `Bing (Web)`. Requires being logged into the respective official websites.
*   **API-based**: Supports `OpenAI API`, `Azure OpenAI`, and `Anthropic API`. Requires an `API Key`.
*   **Custom/Self-hosted**: Supports `Ollama`, `LiteLLM`, and `One-API` via the `Custom Model` mode using OpenAI-compatible endpoints.

Sources: [README.md:80-83](), [src/_locales/en/main.json:73-83]()

## Quick Start Checklist

1.  **Install** the extension for your preferred browser.
2.  **Login** to your chosen AI service (e.g., [chatgpt.com](https://chatgpt.com)) or enter your **API Key** in the settings popup.
3.  **Open any website** and press `Ctrl+B` to verify the floating chat window appears.
4.  **Select text** on a page to see the floating selection toolbar for quick translations or summaries.
5.  **Visit a Search Engine** (Google/Bing) to see the integrated AI response sidebar (if `Always` trigger mode is enabled).

Sources: [README.md:86-93](), [src/_locales/en/main.json:45-54]()

---

# Page: Architecture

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

# Page: Browser Extension Structure

# Browser Extension Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [build.mjs](build.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/manifest.json](src/manifest.json)
- [src/manifest.v2.json](src/manifest.v2.json)
- [src/popup/Popup.jsx](src/popup/Popup.jsx)
- [src/popup/styles.scss](src/popup/styles.scss)
- [src/rules.json](src/rules.json)
- [src/utils/fetch-sse.mjs](src/utils/fetch-sse.mjs)

</details>



This document explains the core browser extension architecture of ChatGPTBox, including manifest configuration, component types, permission systems, and extension lifecycle management. For detailed implementation of individual components, see [Background Script Orchestration]() and [Content Script Integration](). For configuration management specifics, see [Configuration System]().

## Extension Architecture Overview

ChatGPTBox is implemented as a cross-browser extension supporting both Manifest V2 and V3 specifications. The extension follows a modular architecture with distinct component types that communicate through the browser's extension messaging system.

### Extension Component Relationship

```mermaid
graph TB
    subgraph "Browser Extension Environment"
        MANIFEST_V2["manifest.v2.json<br/>Legacy Support"]
        MANIFEST_V3["manifest.json<br/>Modern Standard"]
        
        subgraph "Background Layer"
            BG_V2["background.js<br/>(Persistent Script)"]
            BG_V3["background.js<br/>(Service Worker)"]
        end
        
        subgraph "Content Layer"
            SHARED["shared.js<br/>Common Utilities"]
            CONTENT["content-script.js<br/>Page Integration"]
            CSS["content-script.css<br/>Styling"]
        end
        
        subgraph "UI Layer"
            POPUP["popup.html<br/>Extension Popup"]
            POPUP_JS["Popup.jsx<br/>Settings Interface"]
            PANEL["IndependentPanel.html<br/>Side Panel (V3)"]
            OPTIONS["Options UI<br/>Configuration"]
        end
        
        subgraph "Resources"
            LOGO["logo.png<br/>Extension Icon"]
            RULES["rules.json<br/>Network Rules (V3)"]
        end
    end
    
    MANIFEST_V2 --> BG_V2
    MANIFEST_V3 --> BG_V3
    MANIFEST_V2 --> CONTENT
    MANIFEST_V3 --> CONTENT
    MANIFEST_V2 --> POPUP
    MANIFEST_V3 --> POPUP
    MANIFEST_V3 --> PANEL
    
    BG_V2 --> CONTENT
    BG_V3 --> CONTENT
    POPUP --> POPUP_JS
    CONTENT --> SHARED
    CONTENT --> CSS
```

Sources: [src/manifest.v2.json:1-90](), [src/manifest.json:1-114](), [src/popup/Popup.jsx:1-133]()

## Manifest Configuration Comparison

ChatGPTBox maintains compatibility with both Manifest V2 and V3 through separate manifest files. The build system generates variants for different browsers based on these files.

| Component | Manifest V2 (`manifest.v2.json`) | Manifest V3 (`manifest.json`) |
|-----------|---------------------------------|-------------------------------|
| Background Script | Persistent background page [src/manifest.v2.json:33]() | Service worker [src/manifest.json:35]() |
| Action API | `browser_action` [src/manifest.v2.json:35]() | `action` [src/manifest.json:37]() |
| Host Permissions | Combined with `permissions` [src/manifest.v2.json:12-27]() | Separate `host_permissions` [src/manifest.json:12-20]() |
| Network Control | `webRequestBlocking` [src/manifest.v2.json:19]() | `declarative_net_request` [src/manifest.json:43-51]() |
| Side Panel | Not supported | Native `side_panel` [src/manifest.json:40-42]() |

### Cross-Browser Compatibility
The project utilizes `webextension-polyfill` to provide a unified `Browser` API across different browser engines (Chromium, Firefox, Safari).

Sources: [src/manifest.v2.json:1-90](), [src/manifest.json:1-114](), [package.json:70]()

## Component Communication and Data Flow

The following diagram bridges the high-level system components with the specific code entities responsible for browser integration.

```mermaid
graph LR
    subgraph "Extension Context"
        BG["background.js<br/>(Background Script)"]
        CS["content-script.js<br/>(Content Script)"]
        POPUP["Popup.jsx<br/>(Popup Interface)"]
        
        subgraph "Storage & Config"
            STORAGE["chrome.storage<br/>(Storage API)"]
            CONFIG["index.mjs<br/>(getUserConfig/setUserConfig)"]
        end
    end
    
    subgraph "Web Page Context"
        DOM["Page DOM"]
        SSE["fetch-sse.mjs<br/>(Server-Sent Events)"]
    end
    
    subgraph "External Services"
        AI_API["AI Provider APIs<br/>(OpenAI, Bing, Claude)"]
    end
    
    BG <--> |"runtime.sendMessage"| CS
    BG <--> |"runtime.sendMessage"| POPUP
    POPUP --> |"setUserConfig"| CONFIG
    CONFIG <--> STORAGE
    CS --> |"fetchSSE"| SSE
    SSE --> AI_API
    CS --> |"DOM Injection"| DOM
```

Sources: [src/manifest.v2.json:29-57](), [src/manifest.json:34-71](), [src/popup/Popup.jsx:6-7](), [src/utils/fetch-sse.mjs:63-162]()

## Permission Model

The extension requests comprehensive permissions to integrate with AI services and provide universal website compatibility.

### Core Permissions
| Permission | Purpose |
|------------|---------|
| `storage` | Configuration persistence and user settings [src/manifest.json:23](). |
| `unlimitedStorage` | Prevents storage limits for large conversation histories [src/manifest.json:25](). |
| `tabs` | Required for proxy tab mechanisms and tab management [src/manifest.json:26](). |
| `webRequest` | Used for intercepting and modifying headers for AI services [src/manifest.json:27](). |
| `cookies` | Accessing session cookies for web-mode providers [src/manifest.json:22](). |
| `contextMenus` | Injecting "Ask ChatGPT" into the right-click menu [src/manifest.json:24](). |

### Host Permissions and Network Rules
In Manifest V3, host access is strictly separated. The extension also uses `rules.json` to modify request headers (like `origin` and `referer`) to bypass CSRF protections on AI service domains.

```mermaid
graph TD
    subgraph "Network Layer (MV3)"
        RULES["rules.json<br/>(declarativeNetRequest)"]
        BING_RULE["Rule 1: bing.com<br/>(Modify Headers)"]
        GPT_RULE["Rule 2: chatgpt.com<br/>(Modify Headers)"]
        CLAUDE_RULE["Rule 3: claude.ai<br/>(Modify Headers)"]
    end
    
    RULES --> BING_RULE
    RULES --> GPT_RULE
    RULES --> CLAUDE_RULE
```

Sources: [src/manifest.json:12-30](), [src/rules.json:1-68]()

## Extension Lifecycle and Entry Points

### Background Script Entrypoint
- **V2**: `background.js` is a persistent script [src/manifest.v2.json:33]().
- **V3**: `background.js` is a Service Worker [src/manifest.json:35]().
It handles centralized tasks like context menu creation, keyboard command listening, and AI API dispatching.

### Content Script Injection
Content scripts are injected into all pages matching `https://*/*`, `http://*/*`, and `file://*/*` [src/manifest.json:58-61]().
- **JS Bundle**: `shared.js` followed by `content-script.js` [src/manifest.json:64-65]().
- **CSS Bundle**: `content-script.css` for UI components [src/manifest.json:68]().

### UI Access Points
1. **Popup**: Triggered from the browser toolbar. Implemented in `Popup.jsx` using Preact [src/popup/Popup.jsx:66]().
2. **Independent Panel**: A standalone page `IndependentPanel.html` used for side panel integration in V3 [src/manifest.json:41]().
3. **Keyboard Commands**:
    - `newChat`: Default `Ctrl+B` [src/manifest.json:83-89]().
    - `summarizePage`: Default `Alt+B` [src/manifest.json:90-96]().
    - `openConversationPage`: Default `Ctrl+Shift+H` [src/manifest.json:97-103]().

Sources: [src/manifest.v2.json:29-89](), [src/manifest.json:34-114](), [src/popup/Popup.jsx:1-133]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/index.mjs](src/background/index.mjs)
- [src/config/index.mjs](src/config/index.mjs)
- [src/config/language.mjs](src/config/language.mjs)
- [src/popup/sections/GeneralPart.jsx](src/popup/sections/GeneralPart.jsx)
- [src/popup/sections/import-data-cleanup.mjs](src/popup/sections/import-data-cleanup.mjs)
- [src/services/apis/openai-token-params.mjs](src/services/apis/openai-token-params.mjs)
- [tests/unit/config/config-predicates.test.mjs](tests/unit/config/config-predicates.test.mjs)
- [tests/unit/config/migrate-user-config.test.mjs](tests/unit/config/migrate-user-config.test.mjs)
- [tests/unit/popup/import-data-cleanup.test.mjs](tests/unit/popup/import-data-cleanup.test.mjs)
- [tests/unit/services/apis/openai-api-compat.test.mjs](tests/unit/services/apis/openai-api-compat.test.mjs)
- [tests/unit/services/apis/openai-token-params.test.mjs](tests/unit/services/apis/openai-token-params.test.mjs)
- [tests/unit/utils/model-name-convert.test.mjs](tests/unit/utils/model-name-convert.test.mjs)

</details>



The Configuration System manages all user preferences, model definitions, and API configurations for the ChatGPTBox extension. It provides a centralized system for defining default settings, managing user customizations, persistence through browser storage, and a migration pipeline for legacy settings.

For information about how configurations are used during API execution, see [AI Service Integration](#3.3). For details about the settings UI components, see [Settings and Popup Interface](#4.4).

## Core Configuration Structure

The configuration system is built around the `defaultConfig` object in [src/config/index.mjs:444-619](), which defines all available settings with their default values. This configuration includes several categories of settings:

| Category | Purpose | Key Settings |
|----------|---------|-------------|
| General | Basic user preferences | `triggerMode`, `themeMode`, `preferredLanguage` |
| AI Models | Model selection and API keys | `modelName`, `apiMode`, `apiKey`, various service keys |
| UI Behavior | Interface customization | `insertAtTop`, `alwaysFloatingSidebar`, `lockWhenAnswer` |
| Advanced | Technical parameters | `maxResponseTokenLength`, `temperature`, custom URLs |
| Provider Secrets | Secure credential storage | `providerSecrets` (Map of provider ID to API key) |

```mermaid
graph TB
    subgraph "Configuration Architecture"
        DC["defaultConfig"] --> UC["UserConfig"]
        UC --> BS["Browser Storage"]
        UC --> UI["UI Components"]
        UC --> BG["Background Script"]
    end
    
    subgraph "Configuration Categories"
        GEN["General Settings<br/>triggerMode, themeMode"]
        MODELS["Model Configuration<br/>modelName, apiMode"]
        BEHAVIOR["UI Behavior<br/>insertAtTop, lockWhenAnswer"]
        ADVANCED["Advanced Settings<br/>temperature, custom URLs"]
        SECRETS["Secrets Management<br/>providerSecrets"]
    end
    
    subgraph "Storage & Access"
        GET["getUserConfig"]
        SET["setUserConfig"]
        DEFAULTS["defaults merge"]
    end
    
    DC --> GEN
    DC --> MODELS
    DC --> BEHAVIOR
    DC --> ADVANCED
    DC --> SECRETS
    
    BS --> GET
    SET --> BS
    GET --> DEFAULTS
    DEFAULTS --> UC
```

Sources: [src/config/index.mjs:444-619](), [src/config/index.mjs:720-733]()

## Model Definition System

The system defines AI models through two primary structures: `Models` and `ModelGroups`. The `Models` object maps internal model keys to their API values and descriptions. The system supports a vast array of providers including OpenAI, Anthropic, Mistral, DeepSeek, Google, and more [src/config/index.mjs:61-195]().

```mermaid
graph TB
    subgraph "Model Definition Hierarchy"
        MG["ModelGroups"] --> WEB["Web Models<br/>chatgptWebModelKeys<br/>claudeWebModelKeys<br/>moonshotWebModelKeys"]
        MG --> API["API Models<br/>chatgptApiModelKeys<br/>claudeApiModelKeys<br/>customApiModelKeys"]
        
        WEB --> CGWEB["chatgptFree35<br/>chatgptFree4oMini<br/>chatgptPlus4"]
        API --> CGAPI["chatgptApi4o_128k<br/>chatgptApi5Latest<br/>chatgptApi4oMini"]
        
        MODELS["Models"] --> CGWEB
        MODELS --> CGAPI
        MODELS --> CUSTOM["customModel<br/>ollamaModel<br/>azureOpenAi"]
    end
    
    subgraph "Model Properties"
        VALUE["value: API identifier"]
        DESC["desc: Human readable name"]
    end
    
    MODELS --> VALUE
    MODELS --> DESC
```

The system categorizes models into groups like `AlwaysCustomGroups` (e.g., Ollama, Azure) and `CustomUrlGroups` to determine which UI fields (like custom URLs or API keys) should be visible [src/config/index.mjs:197-203]().

Sources: [src/config/index.mjs:44-195](), [src/config/index.mjs:197-203](), [src/config/index.mjs:204-428]()

## Migration and Import Pipeline

The extension maintains a robust migration pipeline to handle legacy model keys and schema changes. When user configuration is loaded via `getUserConfig()`, it passes through several normalization steps.

### Migration Logic
1.  **Model Key Migration**: Legacy keys (e.g., `chatgptFree4o`) are mapped to current canonical keys (e.g., `chatgptFree4oMini`) using `canonicalizeModelKey` [src/config/model-key-migrations.mjs:33-58]().
2.  **Provider Secrets Promotion**: Legacy individual API key fields (like `customApiKey` or `xaiApiKey`) are migrated into the centralized `providerSecrets` map [src/config/index.mjs:41-42]().
3.  **Data Import Cleanup**: When importing backups, `prepareImportData` ensures that conflicting keys (like `claudeApiKey` vs `anthropicApiKey`) are synchronized and stale fields are removed [src/popup/sections/import-data-cleanup.mjs:81-141]().

```mermaid
graph LR
    subgraph "Migration Pipeline"
        RAW["Raw Storage Data"] --> CMK["canonicalizeModelKey"]
        CMK --> CAM["canonicalizeApiMode"]
        CAM --> PSP["Provider Secret Promotion"]
        PSP --> MFS["reconcileMaterializedApiModeDefaults"]
        MFS --> FINAL["Migrated UserConfig"]
    end
```

Sources: [src/config/model-key-migrations.mjs:33-58](), [src/popup/sections/import-data-cleanup.mjs:81-141](), [src/utils/model-name-convert.mjs:18-19]()

## API Mode Management

The API Mode system allows users to configure custom model integrations. This is managed through `activeApiModes` and `customApiModes` arrays in the configuration. The system provides utility functions in [src/utils/model-name-convert.mjs]() for managing these objects:

- `modelNameToApiMode(modelName)`: Parses a string identifier into a structured `ApiMode` object [src/utils/model-name-convert.mjs:60-78]().
- `apiModeToModelName(apiMode)`: Serializes an `ApiMode` object back to a string for storage or selection [src/utils/model-name-convert.mjs:80-90]().
- `reconcileMaterializedApiModeDefaults(...)`: Ensures that new default models introduced in extension updates are added to the user's custom mode list without overwriting existing customizations [src/utils/model-name-convert.mjs:168-234]().

Sources: [src/utils/model-name-convert.mjs:60-90](), [src/utils/model-name-convert.mjs:168-234]()

## Provider Secrets Management

To improve security and maintainability, ChatGPTBox uses a centralized `providerSecrets` object within the configuration [src/config/index.mjs:598]().

- **Target Identification**: `resolveProviderSecretTargetId` determines which provider ID a specific API request belongs to [src/popup/sections/provider-secret-utils.mjs:43-52]().
- **Override System**: Users can override a global provider key for a specific API mode (e.g., using a different OpenAI key for a specific custom endpoint). This is tracked via `providerSecretOverrides` [src/popup/sections/GeneralPart.jsx:135-138]().
- **Persistence**: Updates to keys are handled transactionally in the UI via `commitSelectedModeProviderKeyOverride`, which manages loading states and error rollbacks [src/popup/sections/GeneralPart.jsx:190-255]().

Sources: [src/popup/sections/GeneralPart.jsx:190-255](), [src/popup/sections/provider-secret-utils.mjs:43-52](), [src/config/index.mjs:598-605]()

## Model Type Detection

The configuration system provides helper functions to detect the service type for routing requests in the background script. These follow the `isUsing*Model(configOrSession)` pattern:

| Function | Logic |
|----------|-------|
| `isUsingChatgptWebModel` | Checks if `modelName` is in `chatgptWebModelKeys` [src/config/index.mjs:627-629]() |
| `isUsingCustomModel` | Checks if the model is `customModel` or has the `isCustom` flag set [src/config/index.mjs:642-647]() |
| `isUsingOpenRouterApiModel` | Detects OpenRouter via `isInApiModeGroup` [src/config/index.mjs:684-686]() |
| `getChatCompletionsTokenParams` | Determines if `max_tokens` or `max_completion_tokens` should be used based on model name (e.g., GPT-5 models) [src/services/apis/openai-token-params.mjs:16-21]() |

Sources: [src/config/index.mjs:627-701](), [src/services/apis/openai-token-params.mjs:16-21](), [src/utils/model-name-convert.mjs:158-166]()

---

# Page: AI Service Integration

# AI Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/index.mjs](src/background/index.mjs)
- [src/config/index.mjs](src/config/index.mjs)
- [src/config/model-key-migrations.mjs](src/config/model-key-migrations.mjs)
- [src/config/openai-provider-mappings.mjs](src/config/openai-provider-mappings.mjs)
- [src/popup/sections/GeneralPart.jsx](src/popup/sections/GeneralPart.jsx)
- [src/services/apis/bard-web.mjs](src/services/apis/bard-web.mjs)
- [src/services/apis/provider-registry.mjs](src/services/apis/provider-registry.mjs)
- [src/services/apis/shared.mjs](src/services/apis/shared.mjs)
- [src/services/apis/waylaidwanderer-api.mjs](src/services/apis/waylaidwanderer-api.mjs)
- [src/services/local-session.mjs](src/services/local-session.mjs)
- [tests/setup/browser-shim.mjs](tests/setup/browser-shim.mjs)
- [tests/unit/services/apis/provider-registry.test.mjs](tests/unit/services/apis/provider-registry.test.mjs)
- [tests/unit/services/apis/thin-adapters.test.mjs](tests/unit/services/apis/thin-adapters.test.mjs)
- [tests/unit/services/local-session.test.mjs](tests/unit/services/local-session.test.mjs)
- [tests/unit/services/wrappers-register.test.mjs](tests/unit/services/wrappers-register.test.mjs)

</details>



This document describes the AI service integration architecture in ChatGPTBox, which provides a unified interface for interacting with multiple AI providers through both web interfaces and APIs. The system acts as a central dispatcher that routes user requests to the appropriate AI service based on the selected model configuration.

For information about the configuration system that defines available models and their groupings, see [Configuration System](#3.2). For details about authentication mechanisms and session persistence, see [Authentication and Session Management](#5.3).

## Central Dispatch Architecture

The AI service integration centers around the `registerPortListener` and its executor in [src/background/index.mjs:264-325](), which acts as the primary router for all AI service requests. This function receives a session object, port for communication, and configuration, then determines which specific AI service implementation to invoke.

```mermaid
graph TB
    subgraph "Natural Language Space"
        USER_PROMPT["User Question / Prompt"]
    end

    subgraph "Code Entity Space"
        PORT_LISTENER["registerPortListener()"]
        EXECUTE["executeApi()"]
        REGISTRY["provider-registry.mjs"]
        WRAPPERS["wrappers.mjs"]
        
        USER_PROMPT --> PORT_LISTENER
        PORT_LISTENER --> EXECUTE
        EXECUTE --> REGISTRY
        EXECUTE --> WRAPPERS
    end

    EXECUTE --> CHATGPT_WEB["generateAnswersWithChatgptWebApi()"]
    EXECUTE --> BING_WEB["generateAnswersWithBingWebApi()"]
    EXECUTE --> OPENAI_COMPAT["generateAnswersWithOpenAICompatibleApi()"]
    EXECUTE --> CLAUDE_API["generateAnswersWithClaudeApi()"]
    EXECUTE --> WAYLAID["generateAnswersWithWaylaidwandererApi()"]
    
    CHATGPT_WEB --> RESPONSE["Streaming Response"]
    BING_WEB --> RESPONSE
    OPENAI_COMPAT --> RESPONSE
    CLAUDE_API --> RESPONSE
    WAYLAID --> RESPONSE
```

**Sources:** [src/background/index.mjs:264-325](), [src/background/index.mjs:4-11](), [src/services/wrappers.mjs:45-72]()

## Provider Registry and API Resolution

A significant architectural shift introduced a central `provider-registry.mjs` to manage the growing number of OpenAI-compatible providers. Instead of hardcoded logic for every provider, the system now resolves requests using a provider ID and a set of templates.

### Provider Resolution Flow

The system uses `resolveOpenAICompatibleRequest` to determine the base URL, API key, and specific endpoint for a given session.

```mermaid
graph TD
    subgraph "Natural Language Space"
        SELECTION["User selects 'DeepSeek' in Popup"]
    end

    subgraph "Code Entity Space"
        SESSION["Session Object<br/>{ apiMode: { providerId: 'deepseek' } }"]
        CONFIG["User Config<br/>{ providerSecrets: { deepseek: 'sk-...' } }"]
        RESOLVE["resolveOpenAICompatibleRequest()"]
        REGISTRY_DATA["BUILTIN_PROVIDER_TEMPLATE"]
        
        SELECTION --> SESSION
        SESSION --> RESOLVE
        CONFIG --> RESOLVE
        REGISTRY_DATA --> RESOLVE
        
        RESOLVE --> RESULT["{ providerId: 'deepseek',<br/>requestUrl: 'https://api.deepseek.com/chat/completions',<br/>apiKey: 'sk-...' }"]
    end
```

**Sources:** [src/services/apis/provider-registry.mjs:11-114](), [src/services/apis/provider-registry.mjs:246-300](), [tests/unit/services/apis/provider-registry.test.mjs:103-132]()

### Registry Templates
The registry defines standard paths and base URLs for built-in providers:
*   **OpenAI**: `/v1/chat/completions` [src/services/apis/provider-registry.mjs:13-19]()
*   **DeepSeek**: `https://api.deepseek.com` [src/services/apis/provider-registry.mjs:21-28]()
*   **Mistral AI**: `https://api.mistral.ai/v1` [src/services/apis/provider-registry.mjs:47-53]()
*   **Ollama**: Localhost defaults [src/services/apis/provider-registry.mjs:81-88]()

## Model Detection and Service Selection

The system uses a series of utility functions to determine which AI service should handle a request. Each model type has a corresponding detection function that checks the session configuration against predefined model groups.

| Detection Function | Model Group | Service Implementation |
|---|---|---|
| `isUsingChatgptWebModel()` | `chatgptWebModelKeys` | `generateAnswersWithChatgptWebApi()` |
| `isUsingOpenAICompatible()` | Multiple (DeepSeek, xAI, etc.) | `generateAnswersWithOpenAICompatibleApi()` |
| `isUsingClaudeWebModel()` | `claudeWebModelKeys` | `generateAnswersWithClaudeWebApi()` |
| `isUsingClaudeApiModel()` | `claudeApiModelKeys` | `generateAnswersWithClaudeApi()` |
| `isUsingMoonshotWebModel()` | `moonshotWebModelKeys` | `generateAnswersWithMoonshotWebApi()` |
| `isUsingAzureOpenAiApiModel()`| `azureOpenAiApiModelKeys` | `generateAnswersWithAzureOpenaiApi()` |

**Sources:** [src/background/index.mjs:12-37](), [src/config/index.mjs:204-257](), [src/services/apis/provider-registry.mjs:23-38]()

## Service Implementation Patterns

All AI service implementations follow a consistent pattern for handling streaming responses, error management, and session state updates.

### Thin Adapter Pattern
For OpenAI-compatible services, the extension uses a "Thin Adapter" approach. `generateAnswersWithOpenAICompatibleApi` handles the heavy lifting of SSE streaming and session management, while the `provider-registry` provides the specific endpoint details.

```mermaid
graph TB
    SERVICE["generateAnswersWithOpenAICompatibleApi"] --> ABORT["setAbortController()"]
    SERVICE --> RESOLVE["resolveOpenAICompatibleRequest()"]
    
    RESOLVE --> FETCH["fetchSSE(requestUrl, { headers: { Authorization: Bearer apiKey } })"]
    
    FETCH --> STREAM["onMessage()"]
    STREAM --> PARSE["JSON.parse(message)"]
    PARSE --> UPDATE["port.postMessage({ answer, done: false })"]
    
    FETCH --> END["onEnd()"]
    END --> PUSH["pushRecord(session, question, answer)"]
```

**Sources:** [src/services/apis/openai-api.mjs:135-195](), [tests/unit/services/apis/thin-adapters.test.mjs:92-119](), [src/services/apis/shared.mjs:78-85]()

## Authentication and Token Management

The system handles authentication differently for web-based and API-based services. Web services require session cookies or access tokens extracted from browser sessions via `wrappers.mjs`, while API services use conventional API keys stored in `providerSecrets`.

### Wrapper Layer
The `wrappers.mjs` layer provides a bridge to browser-specific auth states:
*   `getChatGptAccessToken()`: Fetches the session token for ChatGPT Web. [src/services/wrappers.mjs:43]()
*   `getBingAccessToken()`: Retrieves cookies for Bing/Sydney. [src/services/wrappers.mjs:42]()
*   `getClaudeSessionKey()`: Extracts session keys for Claude.ai. [src/services/wrappers.mjs:44]()

### Provider Secrets
API keys are now primarily managed in a centralized `providerSecrets` object within the user configuration, indexed by `providerId`. This replaced the legacy practice of having individual top-level fields like `chatgptApiKey`.

**Sources:** [src/config/index.mjs:620-650](), [src/popup/sections/GeneralPart.jsx:130-140](), [src/config/openai-provider-mappings.mjs:1-14]()

## Session Initialization

Before an API is executed, the session must be initialized and validated. `init-session.mjs` creates the structure required by the background script.

```javascript
// src/services/local-session.mjs:6-15
export const initDefaultSession = async () => {
  const config = await getUserConfig()
  return initSession({
    sessionName: new Date().toLocaleString(),
    modelName: config.modelName,
    apiMode: config.apiMode,
    autoClean: false,
    extraCustomModelName: config.customModelName,
  })
}
```

**Sources:** [src/services/local-session.mjs:6-15](), [src/services/init-session.mjs]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ConversationCard/index.jsx](src/components/ConversationCard/index.jsx)
- [src/components/ConversationItem/index.jsx](src/components/ConversationItem/index.jsx)
- [src/components/DecisionCard/index.jsx](src/components/DecisionCard/index.jsx)
- [src/components/FloatingToolbar/index.jsx](src/components/FloatingToolbar/index.jsx)
- [src/components/InputBox/index.jsx](src/components/InputBox/index.jsx)
- [src/content-script/index.jsx](src/content-script/index.jsx)
- [src/content-script/styles.scss](src/content-script/styles.scss)
- [src/hooks/use-window-theme.mjs](src/hooks/use-window-theme.mjs)

</details>



This document provides detailed documentation of the main functional components that make up the ChatGPTBox browser extension. These components handle background orchestration, page integration, conversation state, and user interface rendering.

For information about high-level system architecture, see [Architecture](#3). For browser extension structure details, see [Browser Extension Structure](#3.1). For AI service integration specifics, see [AI Service Integration](#3.3).

## Component Architecture Overview

The extension is built around several core functional components that work together to provide AI integration across websites:

```mermaid
graph TB
    subgraph "Core Component System"
        CONFIG["defaultConfig<br/>getUserConfig()<br/>setUserConfig()"]
        CONV_CARD["ConversationCard<br/>index.jsx"]
        BG_SCRIPT["executeApi()<br/>background/index.mjs"]
        CONTENT_SCRIPT["mountComponent()<br/>content-script/index.jsx"]
    end
    
    subgraph "UI Component Layer"
        FLOATING["FloatingToolbar<br/>index.jsx"]
        CONV_ITEM["ConversationItem<br/>index.jsx"]
        INPUT_BOX["InputBox<br/>index.jsx"]
        MARKDOWN["MarkdownRender<br/>markdown.jsx"]
    end
    
    subgraph "State Management"
        SESSION["Session Objects<br/>initSession()"]
        CONV_DATA["ConversationItemData<br/>class"]
        USER_CONFIG["UserConfig<br/>browser.storage.local"]
    end
    
    subgraph "Event Handling"
        PORT_MSG["portMessageListener<br/>message handler"]
        POST_MSG["postMessage()<br/>async function"]
        UPDATE_ANSWER["updateAnswer()<br/>state updater"]
    end
    
    CONFIG --> CONV_CARD
    CONFIG --> CONTENT_SCRIPT
    BG_SCRIPT --> CONV_CARD
    CONTENT_SCRIPT --> FLOATING
    CONTENT_SCRIPT --> CONV_CARD
    
    CONV_CARD --> CONV_ITEM
    CONV_CARD --> INPUT_BOX
    CONV_ITEM --> MARKDOWN
    FLOATING --> CONV_CARD
    
    SESSION --> CONV_CARD
    CONV_DATA --> CONV_CARD
    USER_CONFIG --> CONFIG
    
    PORT_MSG --> UPDATE_ANSWER
    POST_MSG --> BG_SCRIPT
    UPDATE_ANSWER --> CONV_DATA
```

Sources: [src/config/index.mjs:444-733](), [src/components/ConversationCard/index.jsx:57-190](), [src/content-script/index.jsx:39-176]()

## Background Script Orchestration

The background script serves as the central hub for the extension, handling long-running tasks and coordinating communication between different parts of the extension. It manages API request dispatching via `executeApi`, intercepts web requests for authentication, and maintains the proxy tab mechanism for web-based AI providers.

For details, see [Background Script Orchestration](#4.1).

Sources: [src/background/index.mjs:1-343]()

## Content Script Integration

The content script system is responsible for injecting the extension's UI into third-party websites. It uses a `mountComponent` entry point to detect suitable injection sites based on `site-adapters` and manages the lifecycle of components like `DecisionCard` and `FloatingToolbar`.

### Entry Point Lifecycle
The `run()` function in the content script initializes the integration by checking user configurations and site-specific rules before calling `mountComponent`.

```mermaid
graph LR
    RUN["run() entrypoint"] --> CHECK_CFG["getUserConfig()"]
    CHECK_CFG --> ADAPTER["Match SiteAdapter"]
    ADAPTER --> MOUNT["mountComponent()"]
    MOUNT --> DECISION["DecisionCard<br/>(Sidebar/Search)"]
    MOUNT --> FLOAT["FloatingToolbar<br/>(Floating Mode)"]
```

For details, see [Content Script Integration](#4.2).

Sources: [src/content-script/index.jsx:39-176](), [src/content-script/index.jsx:274-320]()

## Conversation Interface

The conversation system centers around the `ConversationCard` component, which manages chat state, message streaming, and user interactions. It utilizes `ConversationItemData` to track the state of individual messages (questions, answers, or errors).

### Key Conversation Components

| Component | Responsibility | File |
|-----------|----------------|------|
| `ConversationCard` | Main container, session management, and message streaming. | [src/components/ConversationCard/index.jsx:71]() |
| `ConversationItem` | Renders individual message bubbles with markdown support. | [src/components/ConversationItem/index.jsx:19]() |
| `InputBox` | Handles user text input with auto-resize and submission logic. | [src/components/InputBox/index.jsx:15]() |
| `FloatingToolbar` | Contextual UI for text selections and floating chat windows. | [src/components/FloatingToolbar/index.jsx:13]() |

For details, see [Conversation Interface](#4.3).

Sources: [src/components/ConversationCard/index.jsx:57-69](), [src/components/InputBox/index.jsx:157-213]()

## Settings and Popup Interface

The settings interface allows users to configure providers, trigger modes, and UI preferences. The system uses a transactional configuration write system to ensure settings are persisted correctly to `browser.storage.local`.

### Configuration Flow
The UI components consume settings via the `useConfig` hook, which provides reactive updates when the underlying storage changes.

```mermaid
graph TD
    POPUP["Popup / Settings UI"] -- "setUserConfig()" --> STORAGE["browser.storage.local"]
    STORAGE -- "Storage Event" --> HOOK["useConfig Hook"]
    HOOK --> UI["UI Components<br/>(ConversationCard, etc.)"]
```

For details, see [Settings and Popup Interface](#4.4).

Sources: [src/config/index.mjs:720-733](), [src/hooks/use-config.mjs:1-30]()

---

# Page: Background Script Orchestration

# Background Script Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/commands.mjs](src/background/commands.mjs)
- [src/background/index.mjs](src/background/index.mjs)
- [src/background/menus.mjs](src/background/menus.mjs)
- [src/config/index.mjs](src/config/index.mjs)
- [src/content-script/menu-tools/index.mjs](src/content-script/menu-tools/index.mjs)
- [src/popup/index.jsx](src/popup/index.jsx)
- [src/popup/sections/GeneralPart.jsx](src/popup/sections/GeneralPart.jsx)
- [tests/unit/background/commands.test.mjs](tests/unit/background/commands.test.mjs)
- [tests/unit/background/proxy-generation-state.test.mjs](tests/unit/background/proxy-generation-state.test.mjs)
- [tests/unit/content-script/menu-tools.test.mjs](tests/unit/content-script/menu-tools.test.mjs)

</details>



The background script serves as the central coordinator for the ChatGPTBox browser extension, orchestrating API requests, managing communication between components, and handling browser-level operations. This document covers the background script's responsibilities including message routing, API service dispatch, port management, and web request interception.

For information about specific AI service implementations, see [AI Service Integration](3.3). For content script integration patterns, see [Content Script Integration](4.2).

## Core Architecture

The background script operates as a stateless message dispatcher and API coordinator. It receives requests from content scripts and popup interfaces, determines the appropriate AI service to use, and manages the communication flow.

Title: Background Orchestration Overview
```mermaid
graph TB
    subgraph "Background Script Core [src/background/index.mjs]"
        MSG_LISTENER["Browser.runtime.onMessage.addListener"]
        PORT_LISTENER["registerPortListener"]
        EXECUTE_API["executeApi"]
    end
    
    subgraph "Message Types"
        FEEDBACK["FEEDBACK"]
        DELETE_CONV["DELETE_CONVERSATION"] 
        NEW_URL["NEW_URL"]
        SET_TAB["SET_CHATGPT_TAB"]
        OPEN_CHAT["OPEN_CHAT_WINDOW"]
        FETCH["FETCH"]
    end
    
    subgraph "API Service Dispatch"
        WEB_MODELS["Web Model Detection"]
        API_MODELS["API Model Detection"]
        SERVICE_CALLS["generateAnswersWith* functions"]
    end
    
    subgraph "Port Management"
        SET_PROXY["setPortProxy"]
        PORT_COMM["Port Communication"]
        PROXY_STATE["proxy-generation-state.mjs"]
    end
    
    MSG_LISTENER --> FEEDBACK
    MSG_LISTENER --> DELETE_CONV
    MSG_LISTENER --> NEW_URL
    MSG_LISTENER --> SET_TAB
    MSG_LISTENER --> OPEN_CHAT
    MSG_LISTENER --> FETCH
    
    PORT_LISTENER --> EXECUTE_API
    EXECUTE_API --> WEB_MODELS
    EXECUTE_API --> API_MODELS
    WEB_MODELS --> SERVICE_CALLS
    API_MODELS --> SERVICE_CALLS
    
    EXECUTE_API --> SET_PROXY
    SET_PROXY --> PROXY_STATE
    SET_PROXY --> PORT_COMM
```

Sources: [src/background/index.mjs:45-65](), [src/background/index.mjs:83-185](), [src/background/index.mjs:340-450]()

## Message Handling System

The background script implements a comprehensive message handling system that processes requests from content scripts, popup interfaces, and other extension components via `Browser.runtime.onMessage.addListener` [src/background/index.mjs:364]().

| Message Type | Purpose | Handler Logic / Function |
|--------------|---------|------------------|
| `FEEDBACK` | Send user feedback to ChatGPT | `sendMessageFeedback` [src/background/index.mjs:366]() |
| `DELETE_CONVERSATION` | Delete ChatGPT conversation | `deleteConversation` [src/background/index.mjs:371]() |
| `NEW_URL` | Open new tab with URL | `Browser.tabs.create` [src/background/index.mjs:375]() |
| `SET_CHATGPT_TAB` | Set current tab as ChatGPT tab | `setUserConfig({ chatgptTabId: ... })` [src/background/index.mjs:382]() |
| `OPEN_CHAT_WINDOW` | Open independent chat window | `Browser.windows.create` [src/background/index.mjs:390]() |
| `FETCH` | Proxy fetch requests to bypass CORS | native `fetch` [src/background/index.mjs:416]() |
| `GET_COOKIE` | Retrieve browser cookies | `Browser.cookies.get` [src/background/index.mjs:439]() |

Sources: [src/background/index.mjs:364-458]()

## API Dispatch System

The dispatch logic determines which AI service to use based on the session configuration. The extension supports a wide range of models, categorized into Web-based and API-based services.

Title: AI Service Dispatching Logic
```mermaid
graph TB
    subgraph "executeApi [src/background/index.mjs]"
        SESSION_INPUT["session, port, config"]
        MODEL_DETECTION["Model Type Detection"]
    end
    
    subgraph "Detection Logic [src/config/index.mjs]"
        IS_CHATGPT_WEB["isUsingChatgptWebModel"]
        IS_CLAUDE_WEB["isUsingClaudeWebModel"]
        IS_BING_WEB["isUsingBingWebModel"]
        IS_CHATGPT_API["isUsingChatgptApiModel"]
        IS_CLAUDE_API["isUsingClaudeApi"]
    end
    
    subgraph "Implementation Dispatch"
        CHATGPT_WEB_CALL["generateAnswersWithChatgptWebApi"]
        CLAUDE_WEB_CALL["generateAnswersWithClaudeWebApi"]
        BING_WEB_CALL["generateAnswersWithBingWebApi"]
        OPENAI_API_CALL["generateAnswersWithOpenAICompatibleApi"]
    end
    
    SESSION_INPUT --> MODEL_DETECTION
    MODEL_DETECTION --> IS_CHATGPT_WEB
    MODEL_DETECTION --> IS_CLAUDE_WEB
    MODEL_DETECTION --> IS_BING_WEB
    MODEL_DETECTION --> IS_CHATGPT_API
    
    IS_CHATGPT_WEB --> CHATGPT_WEB_CALL
    IS_CLAUDE_WEB --> CLAUDE_WEB_CALL
    IS_BING_WEB --> BING_WEB_CALL
    IS_CHATGPT_API --> OPENAI_API_CALL
```

The dispatch logic follows a specific order of checks:
1. **Web Services**: Checks for ChatGPT Web [src/background/index.mjs:490](), Bing Web [src/background/index.mjs:500](), and Claude/Moonshot/Gemini Web integrations.
2. **API Services**: Handles direct API calls to OpenAI [src/background/index.mjs:513](), Azure [src/background/index.mjs:525](), Claude API [src/background/index.mjs:536](), and others like DeepSeek, Mistral, and Ollama.

Sources: [src/background/index.mjs:485-610](), [src/config/index.mjs:627-701]()

## Proxy Tab Mechanism

For web-based models (e.g., ChatGPT Web), the extension uses a "Proxy Tab" to perform requests within the context of the official website. The background script manages this connection via `setPortProxy` [src/background/index.mjs:83]().

### Connection Lifecycle
1. **Establishment**: Background connects to a content script in a specific tab using `Browser.tabs.connect` [src/background/index.mjs:123]().
2. **Message Forwarding**: The background script forwards messages between the UI (popup/sidebar) and the proxy tab using `forwardProxyMessage` [src/background/index.mjs:159]().
3. **State Tracking**: `proxy-generation-state.mjs` tracks `proxyGenerationId` and `requestGenerationId` to ensure messages from superseded generations are ignored [src/background/index.mjs:139-143]().
4. **Reconnection**: If a proxy tab disconnects, the script attempts exponential backoff reconnection logic [src/background/index.mjs:199-215]().

Sources: [src/background/index.mjs:83-185](), [src/background/proxy-generation-state.mjs:1-41]()

## Context Menus and Commands

The background script orchestrates UI entry points including right-click context menus and keyboard shortcuts.

### Context Menus
The `refreshMenu` function [src/background/menus.mjs:110]() dynamically builds the context menu based on the user's `selectionTools` and `menuConfig`. 
- **Trigger**: `onClickMenu` [src/background/menus.mjs:7]() handles menu clicks.
- **Action**: It either triggers a `CREATE_CHAT` message to the content script [src/background/menus.mjs:62]() or executes a predefined action like `openSidePanel` [src/background/menus.mjs:14]().

### Keyboard Commands
`registerCommands` [src/background/commands.mjs:4]() listens for browser command events defined in the manifest.
- It maps command strings to `menuConfig` items [src/background/commands.mjs:13]().
- It can trigger prompt generation (`genPrompt`) or direct UI actions like opening the side panel [src/background/commands.mjs:24]().

Sources: [src/background/menus.mjs:7-109](), [src/background/commands.mjs:5-69](), [src/content-script/menu-tools/index.mjs:6-106]()

## Web Request Interception

The background script intercepts network requests to facilitate authentication and bypass security restrictions for specific providers.

- **Arkose Token Capture**: Intercepts requests to OpenAI/ChatGPT to capture Arkose tokens required for message submission [src/background/index.mjs:262-280]().
- **Header Modification**: Modifies `Origin` and `Referer` headers for Bing [src/background/index.mjs:300-310]() and Claude [src/background/index.mjs:315-325]() to satisfy CSRF/CORS requirements during web-mode API calls.

Sources: [src/background/index.mjs:262-338]()

---

# Page: Content Script Integration

# Content Script Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/DecisionCard/index.jsx](src/components/DecisionCard/index.jsx)
- [src/components/FloatingToolbar/index.jsx](src/components/FloatingToolbar/index.jsx)
- [src/content-script/index.jsx](src/content-script/index.jsx)
- [src/content-script/port-error.mjs](src/content-script/port-error.mjs)
- [src/content-script/site-adapters/brave/index.mjs](src/content-script/site-adapters/brave/index.mjs)
- [src/content-script/site-adapters/duckduckgo/index.mjs](src/content-script/site-adapters/duckduckgo/index.mjs)
- [src/hooks/use-window-theme.mjs](src/hooks/use-window-theme.mjs)
- [src/utils/index.mjs](src/utils/index.mjs)
- [src/utils/wait-for-element-to-exist-and-select.mjs](src/utils/wait-for-element-to-exist-and-select.mjs)
- [tests/unit/utils/wait-for-element-to-exist-and-select.test.mjs](tests/unit/utils/wait-for-element-to-exist-and-select.test.mjs)

</details>



The content script system provides the primary interface between the ChatGPTBox extension and web pages through the main entry point at `src/content-script/index.jsx` [[src/content-script/index.jsx:1-504]](). It handles DOM injection, site-specific adaptations, user interaction detection, and component mounting across different websites. The system coordinates multiple subsystems including site adapters, selection tools, menu tools, and authentication token management.

For information about the background script orchestration and API routing, see [Background Script Orchestration](4.1). For details about the conversation interface components themselves, see [Conversation Interface](4.3).

## Content Script Architecture Overview

The content script system operates through the main `run()` function which initializes multiple preparation functions that set up different interaction patterns [[src/content-script/index.jsx:481-502]](). The system integrates three configuration modules: `siteConfig`, `toolsConfig`, and `menuConfig` to provide contextual AI integration.

### Main Content Script Initialization

```mermaid
flowchart TD
    run["run()"] --> getPreferredLanguageKey["getPreferredLanguageKey()"]
    getPreferredLanguageKey --> changeLanguage["changeLanguage(lang)"]
    changeLanguage --> overwriteAccessToken["overwriteAccessToken()"]
    overwriteAccessToken --> prepareForForegroundRequests["prepareForForegroundRequests()"]
    prepareForForegroundRequests --> prepareForSelectionTools["prepareForSelectionTools()"]
    prepareForSelectionTools --> prepareForSelectionToolsTouch["prepareForSelectionToolsTouch()"]
    prepareForSelectionToolsTouch --> prepareForStaticCard["prepareForStaticCard()"]
    prepareForStaticCard --> prepareForRightClickMenu["prepareForRightClickMenu()"]
    prepareForRightClickMenu --> prepareForJumpBackNotification["prepareForJumpBackNotification()"]
```

Sources: [src/content-script/index.jsx:481-502]()

### Component Mounting and Site Detection

The mounting logic determines whether to inject a `FloatingToolbar` or a `DecisionCard` based on user settings like `alwaysFloatingSidebar` [[src/content-script/index.jsx:48-111]]().

```mermaid
flowchart TD
    prepareForStaticCard["prepareForStaticCard()"] --> userConfig["getUserConfig()"]
    userConfig --> siteRegex["siteRegex construction"]
    siteRegex --> locationMatch["location.hostname.match(siteRegex)"]
    locationMatch --> siteConfig["siteConfig[siteName]"]
    siteConfig --> siteActionInit["siteAction.init()"]
    siteActionInit --> mountComponent["mountComponent(siteName, siteConfig[siteName])"]
    
    mountComponent --> alwaysFloatingSidebar{"userConfig.alwaysFloatingSidebar"}
    alwaysFloatingSidebar -->|true| createElementAtPosition["createElementAtPosition(x, y)"]
    alwaysFloatingSidebar -->|false| containerQueries["Container Query Search"]
    
    containerQueries --> sidebarContainerQuery["sidebarContainerQuery"]
    containerQueries --> appendContainerQuery["appendContainerQuery"] 
    containerQueries --> resultsContainerQuery["resultsContainerQuery"]
    
    createElementAtPosition --> renderFloatingToolbar["render(<FloatingToolbar />)"]
    containerQueries --> renderDecisionCard["render(<DecisionCard />)"]
```

Sources: [src/content-script/index.jsx:321-349](), [src/content-script/index.jsx:39-176]()

## Site Adapter Integration System

The site adapter system uses the `siteConfig` imported from `./site-adapters` to detect supported websites and apply site-specific configurations through CSS selectors and custom initialization functions [[src/content-script/index.jsx:5]]().

### Site Detection and Configuration Loading

The `prepareForStaticCard` function constructs a regex to match the current hostname against supported site adapters [[src/content-script/index.jsx:321-349]]().

```mermaid
graph TB
    prepareForStaticCard["prepareForStaticCard()"] --> getUserConfig["getUserConfig()"]
    getUserConfig --> useSiteRegexOnly{"userConfig.useSiteRegexOnly"}
    useSiteRegexOnly -->|true| userSiteRegex["userConfig.siteRegex"]
    useSiteRegexOnly -->|false| combinedRegex["userConfig.siteRegex + Object.keys(siteConfig)"]
    
    userSiteRegex --> newRegExp["new RegExp()"]
    combinedRegex --> newRegExp
    newRegExp --> locationMatch["location.hostname.match(siteRegex)"]
    locationMatch --> siteName["siteName = matches[0]"]
    
    siteName --> siteAdaptersCheck{"userConfig.siteAdapters.includes(siteName)"}
    siteAdaptersCheck --> activeSiteAdaptersCheck{"userConfig.activeSiteAdapters.includes(siteName)"}
    activeSiteAdaptersCheck --> siteConfigCheck{"siteName in siteConfig"}
    
    siteConfigCheck --> siteActionInit["siteConfig[siteName].action.init()"]
    siteActionInit --> mountComponent["mountComponent(siteName, siteConfig[siteName])"]
```

Sources: [src/content-script/index.jsx:321-349]()

### Site Configuration and Initialization
Adapters can implement an `init` function to wait for specific DOM elements before mounting [[src/content-script/site-adapters/brave/index.mjs:5-13]](). The utility `waitForSiteAdapterElement` is commonly used to poll for these elements with a 5-second timeout [[src/utils/wait-for-element-to-exist-and-select.mjs:31-33]]().

| Adapter | Initialization Logic | Source |
|---------|----------------------|--------|
| `brave` | Waits for `resultsContainerQuery` or `sidebarContainerQuery` | [[src/content-script/site-adapters/brave/index.mjs:5-13]]() |
| `duckduckgo` | Waits for `resultsContainerQuery` if `insertAtTop` is enabled | [[src/content-script/site-adapters/duckduckgo/index.mjs:5-10]]() |

## User Interaction Handling

The content script implements multiple event handlers to detect user interactions and trigger AI conversations through text selection, right-click menus, and site-specific triggers.

### Selection Tools Event System

The `FloatingToolbar` component handles both the display of selection tools (like "Summarize" or "Explain") and the resulting conversation card [[src/components/FloatingToolbar/index.jsx:13-161]]().

```mermaid
sequenceDiagram
    participant mouseup as "mouseup event"
    participant prepareForSelectionTools as "prepareForSelectionTools()"
    participant windowGetSelection as "window.getSelection()"
    participant createElementAtPosition as "createElementAtPosition()"
    participant createSelectionTools as "createSelectionTools()"
    participant FloatingToolbar as "render(<FloatingToolbar />)"
    
    mouseup->>prepareForSelectionTools: "addEventListener('mouseup')"
    prepareForSelectionTools->>windowGetSelection: "getSelection().toString().trim()"
    windowGetSelection->>createElementAtPosition: "Position calculation"
    createElementAtPosition->>createSelectionTools: "toolbarContainer"
    createSelectionTools->>FloatingToolbar: "selection prop"
    
    Note over mouseup,FloatingToolbar: "deleteToolbar() on mousedown/touchstart"
```

Sources: [src/content-script/index.jsx:187-240](), [src/content-script/index.jsx:169-185]()

### Selection Tools Configuration

The selection tools system uses `toolsConfig` imported from `./selection-tools` to provide contextual actions [[src/content-script/index.jsx:6]]().

| Component | Function | Purpose |
|-----------|----------|---------|
| `prepareForSelectionTools()` | Mouse event listener | Detects text selection on desktop [[src/content-script/index.jsx:187]]() |
| `prepareForSelectionToolsTouch()` | Touch event listener | Detects text selection on mobile [[src/content-script/index.jsx:242]]() |
| `createSelectionTools()` | Toolbar creation | Renders `FloatingToolbar` with selection [[src/content-script/index.jsx:259]]() |
| `deleteToolbar()` | Cleanup function | Removes toolbar from DOM [[src/content-script/index.jsx:169]]() |

Sources: [src/content-script/index.jsx:169-273]()

### Context Menu Integration

The `prepareForRightClickMenu()` function handles browser context menu integration through runtime message listeners [[src/content-script/index.jsx:277-318]]().

```mermaid
flowchart LR
    contextmenu["contextmenu event"] --> menuCoords["menuX = e.clientX, menuY = e.clientY"]
    runtimeMessage["Browser.runtime.onMessage"] --> createChat["message.type === 'CREATE_CHAT'"]
    createChat --> toolsConfigCheck{"data.itemId in toolsConfig"}
    createChat --> menuConfigCheck{"data.itemId in menuConfig"}
    
    toolsConfigCheck --> toolsGenPrompt["toolsConfig[itemId].genPrompt()"]
    menuConfigCheck --> menuGenPrompt["menuConfig[itemId].genPrompt()"]
    
    toolsGenPrompt --> createElementAtPosition["createElementAtPosition()"]
    menuGenPrompt --> createElementAtPosition
    createElementAtPosition --> renderFloatingToolbar["render(<FloatingToolbar />)"]
```

Sources: [src/content-script/index.jsx:277-318]()

## Component Mounting and DOM Injection

The `mountComponent()` function implements the core DOM injection logic, choosing between `FloatingToolbar` and `DecisionCard` components based on user configuration and available container elements [[src/content-script/index.jsx:39-176]]().

### DecisionCard Mounting Strategy

The `DecisionCard` component manages its own position within the DOM by looking for site-specific containers or user-defined queries [[src/components/DecisionCard/index.jsx:19-66]]().

```mermaid
flowchart TD
    DecisionCard_updatePosition["DecisionCard.updatePosition()"] --> checkUserQuery{"config.appendQuery / prependQuery"}
    checkUserQuery -->|Found| injectUser["Inject into user container"]
    checkUserQuery -->|Not Found| checkSiteConfig{"siteConfig exists?"}
    
    checkSiteConfig -->|Yes| checkInsertTop{"config.insertAtTop?"}
    checkInsertTop -->|Yes| prependResults["Prepend to resultsContainerQuery"]
    checkInsertTop -->|No| checkSidebar{"sidebarContainerQuery exists?"}
    
    checkSidebar -->|Yes| prependSidebar["Prepend to sidebarContainerQuery"]
    checkSidebar -->|No| appendFallback["Append to appendContainerQuery"]
```

Sources: [src/components/DecisionCard/index.jsx:19-66]()

### Input Extraction System

The `getInput()` function handles different input extraction patterns from web pages, including adding preferred language instructions [[src/content-script/index.jsx:178-212]]().

```mermaid
flowchart LR
    getInput["getInput(inputQuery)"] --> inputQueryType{"typeof inputQuery"}
    inputQueryType -->|function| executeFunction["await inputQuery()"]
    inputQueryType -->|array| getPossibleElementByQuerySelector["getPossibleElementByQuerySelector(inputQuery)"]
    
    executeFunction --> addLanguagePrompt["Add preferred language prompt"]
    getPossibleElementByQuerySelector --> extractValue["Extract .value or .textContent"]
    extractValue --> addSearchPrompt["Add search context prompt"]
    
    addLanguagePrompt --> returnInput["return input"]
    addSearchPrompt --> returnInput
```

Sources: [src/content-script/index.jsx:178-212]()

## Authentication Token Management

The content script manages authentication tokens for AI services through the `overwriteAccessToken()` function [[src/content-script/index.jsx:352-378]]().

### Token Extraction by Service

| Service | Hostname | Extraction Method |
|---------|----------|-------------------|
| ChatGPT | `chatgpt.com` | Fetches `/api/auth/session` or reads `<pre>` if on that URL [[src/content-script/index.jsx:355-368]]() |
| Kimi | `kimi.moonshot.cn` | Reads `refresh_token` from `window.localStorage` [[src/content-script/index.jsx:370-376]]() |

Sources: [src/content-script/index.jsx:352-378]()

### Foreground Request Setup

The `prepareForForegroundRequests()` function sets up ChatGPT web integration for models that require foreground execution, using `registerPortListener` to handle streaming communication with the background script [[src/content-script/index.jsx:380-415]]().

## Jump-Back Notification System

The extension implements a notification system through `prepareForJumpBackNotification()` to handle authentication flows that require redirecting to AI service websites [[src/content-script/index.jsx:424-478]]().

### Authentication Flow Monitoring

```mermaid
sequenceDiagram
    participant url as "URL with chatgptbox_notification param"
    participant prepareForJumpBackNotification as "prepareForJumpBackNotification()"
    participant authCheck as "Authentication Check"
    participant WebJumpBackNotification as "WebJumpBackNotification"
    
    url->>prepareForJumpBackNotification: "searchParams.has('chatgptbox_notification')"
    prepareForJumpBackNotification->>authCheck: "Service-specific auth check"
    
    alt "ChatGPT"
        authCheck->>authCheck: "Check login button absence"
    end
    
    alt "Claude"
        authCheck->>authCheck: "await getClaudeSessionKey()"
    end
    
    alt "Kimi"
        authCheck->>authCheck: "window.localStorage.refresh_token"
    end
    
    authCheck->>WebJumpBackNotification: "render(<WebJumpBackNotification />)"
```

Sources: [src/content-script/index.jsx:424-478]()

### Service-Specific Authentication Checks

| Service | Hostname | Authentication Check |
|---------|----------|---------------------|
| ChatGPT | `chatgpt.com` | Absence of `button[data-testid=login-button]` [[src/content-script/index.jsx:442]]() |
| Claude | `claude.ai` | Presence of `sessionKey` cookie via `getClaudeSessionKey()` [[src/content-script/index.jsx:455]]() |
| Kimi | `kimi.moonshot.cn` | Presence of `refresh_token` in `localStorage` [[src/content-script/index.jsx:465]]() |

Sources: [src/content-script/index.jsx:424-478]()

---

# Page: Conversation Interface

# Conversation Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/proxy-generation-state.mjs](src/background/proxy-generation-state.mjs)
- [src/components/ConversationCard/index.jsx](src/components/ConversationCard/index.jsx)
- [src/components/ConversationCard/session.mjs](src/components/ConversationCard/session.mjs)
- [src/components/ConversationItem/index.jsx](src/components/ConversationItem/index.jsx)
- [src/components/InputBox/index.jsx](src/components/InputBox/index.jsx)
- [src/content-script/styles.scss](src/content-script/styles.scss)
- [src/hooks/use-config.mjs](src/hooks/use-config.mjs)
- [src/pages/IndependentPanel/App.jsx](src/pages/IndependentPanel/App.jsx)
- [src/pages/IndependentPanel/styles.scss](src/pages/IndependentPanel/styles.scss)
- [tests/unit/components/conversation-card-session.test.mjs](tests/unit/components/conversation-card-session.test.mjs)

</details>



This document covers the core conversation UI components that handle real-time chat interactions between users and AI services. The conversation interface manages message display, streaming responses, user input, and conversation state.

For AI service integration details, see [AI Service Integration](3.3). For background message orchestration, see [Background Script Orchestration](4.1).

## Overview

The conversation interface consists of several key components that work together to provide a seamless chat experience:

- **ConversationCard**: Main container managing conversation state and real-time updates [src/components/ConversationCard/index.jsx:71]().
- **ConversationItem**: Individual message display for questions, answers, and errors [src/components/ConversationItem/index.jsx:19]().
- **InputBox**: User input handling with submit/stop functionality and dynamic resizing [src/components/InputBox/index.jsx:15]().
- **IndependentPanel**: A standalone chat page that provides a full-screen conversation management interface [src/pages/IndependentPanel/App.jsx:20]().

## Architecture

### Core Component Structure

```mermaid
graph TB
    subgraph "Conversation Interface (UI Space)"
        CC["ConversationCard (index.jsx)"]
        CI["ConversationItem (index.jsx)"]
        IB["InputBox (index.jsx)"]
        IP["IndependentPanel (App.jsx)"]
    end

    subgraph "Data & State (Code Entity Space)"
        CID["ConversationItemData (Class)"]
        SESS["Session (Object)"]
        PORT["Browser.runtime.Port"]
        REC["conversationRecords (Array)"]
    end

    CC --> CI
    CC --> IB
    IP --> CC
    CC -- manages --> CID
    CC -- maintains --> SESS
    CC -- communicates via --> PORT
    SESS -- contains --> REC
```

**Sources**: [src/components/ConversationCard/index.jsx:57-76](), [src/components/ConversationItem/index.jsx:19](), [src/components/InputBox/index.jsx:15](), [src/pages/IndependentPanel/App.jsx:169-182]()

### ConversationCard State Management

The `ConversationCard` component manages conversation state through several key state variables and hooks:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `conversationItemData` | `ConversationItemData[]` | Array of conversation messages used for UI rendering [src/components/ConversationCard/index.jsx:91](). |
| `session` | `Session` | Current conversation session containing history and model config [src/components/ConversationCard/index.jsx:76](). |
| `port` | `Browser.runtime.Port` | Communication channel to background script [src/components/ConversationCard/index.jsx:74](). |
| `isReady` | `boolean` | Whether interface is ready for new input [src/components/ConversationCard/index.jsx:73](). |
| `triggered` | `boolean` | Whether conversation has been initiated [src/components/ConversationCard/index.jsx:75](). |

**Sources**: [src/components/ConversationCard/index.jsx:71-92]()

### ConversationItemData Structure

The `ConversationItemData` class is a plain object wrapper used to track the state of individual message bubbles.

```mermaid
classDiagram
    class ConversationItemData {
        +string type
        +string content
        +boolean done
        +constructor(type, content, done)
    }
    note for ConversationItemData "Types: 'question' | 'answer' | 'error'"
```

**Sources**: [src/components/ConversationCard/index.jsx:57-69]()

## Message Flow and Real-time Updates

### Streaming Response Architecture

Responses are streamed from the background script to the UI via a `runtime.Port`. The `portMessageListener` handles incoming chunks and updates the UI state.

```mermaid
sequenceDiagram
    participant U as "User"
    participant CC as "ConversationCard"
    participant PORT as "Runtime Port"
    participant BG as "Background Script"
    
    U->>CC: onSubmit(value)
    CC->>CC: updateAnswer(placeholder)
    CC->>PORT: postMessage({session})
    
    loop Streaming
        BG-->>PORT: {answer: "chunk"}
        PORT-->>CC: portMessageListener(msg)
        CC->>CC: updateAnswer(chunk, appended:false)
    end
    
    BG-->>PORT: {done: true, session}
    PORT-->>CC: portMessageListener(msg)
    CC->>CC: finalizeInterruptedSession()
```

**Sources**: [src/components/ConversationCard/index.jsx:191-266](), [src/components/ConversationCard/session.mjs:3-25]()

### Session Management & Interruption Logic

The extension uses a set of utility functions in `session.mjs` to handle complex conversation states, such as when a generation is interrupted or needs to be retried.

- `finalizeInterruptedSession`: Merges partial answers into the session's `conversationRecords` when a stream is cut off [src/components/ConversationCard/session.mjs:3-25]().
- `isSupersededGenerationMessage`: Ensures that late-arriving messages from an old generation request do not overwrite newer content [src/components/ConversationCard/session.mjs:27-32]().
- `createRetrySession`: Prepares a session object for a retry attempt by removing the failed record [src/components/ConversationCard/session.mjs:55-61]().

**Sources**: [src/components/ConversationCard/session.mjs:1-80]()

## IndependentPanel Standalone Chat

The `IndependentPanel` provides a full-page chat experience, typically accessed via the extension icon or "Archive" button.

### Implementation Details
- **Session Persistence**: It interacts with `local-session.mjs` to load, create, and delete chat histories [src/pages/IndependentPanel/App.jsx:1-8]().
- **Sidebar Management**: Includes a collapsible sidebar for switching between different conversation sessions [src/pages/IndependentPanel/App.jsx:109-165]().
- **Export/Clear**: Supports exporting all conversations as JSON and clearing the local database [src/pages/IndependentPanel/App.jsx:94-104]().

**Sources**: [src/pages/IndependentPanel/App.jsx:20-189]()

## User Interface Components

### ConversationItem Display

The `ConversationItem` component handles the rendering of different message types:
- **Question**: Renders user input with "You" header and utility buttons (Copy, Read, Collapse) [src/components/ConversationItem/index.jsx:24-53]().
- **Answer**: Renders AI responses with the AI's name and a "Retry" button [src/components/ConversationItem/index.jsx:54-90]().
- **Error**: Renders error messages in a distinct style with a retry option [src/components/ConversationItem/index.jsx:91-125]().

### InputBox Resizing Logic

The `InputBox` features a sophisticated resizing mechanism, especially in standalone or page modes.
- **Pointer Handling**: `handleResizePointerDown` and `handleResizePointerMove` allow manual dragging of the input height [src/components/InputBox/index.jsx:108-132]().
- **Keyboard Resizing**: Users can resize the input box using `ArrowUp`/`ArrowDown` keys when focused on the handle [src/components/InputBox/index.jsx:145-154]().
- **Constraints**: Height is clamped between `MIN_INPUT_HEIGHT` and a calculated `maxInputHeight` based on the available container space [src/components/InputBox/index.jsx:56-70]().

**Sources**: [src/components/InputBox/index.jsx:1-222](), [src/components/InputBox/resize.mjs:1-13]()

## Styling and Theming

The conversation interface uses SCSS with CSS variables to support light, dark, and auto (system) themes.

| Theme Variable | Dark Mode Value | Light Mode Value |
|----------------|-----------------|------------------|
| `--theme-color` | `#202124` | `#ffffff` |
| `--font-color` | `#c9d1d9` | `#24292f` |
| `--theme-border-color` | `#3c4043` | `#dbdbde` |
| `--question-bg-color` | `#2d2e33` | `#f7f7f7` |

**Sources**: [src/content-script/styles.scss:4-58](), [src/pages/IndependentPanel/styles.scss:1-32]()

---

# Page: Settings and Popup Interface

# Settings and Popup Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/index.mjs](src/background/index.mjs)
- [src/config/index.mjs](src/config/index.mjs)
- [src/manifest.json](src/manifest.json)
- [src/manifest.v2.json](src/manifest.v2.json)
- [src/pages/IndependentPanel/index.html](src/pages/IndependentPanel/index.html)
- [src/popup/Popup.jsx](src/popup/Popup.jsx)
- [src/popup/index.html](src/popup/index.html)
- [src/popup/sections/AdvancedPart.jsx](src/popup/sections/AdvancedPart.jsx)
- [src/popup/sections/FeaturePages.jsx](src/popup/sections/FeaturePages.jsx)
- [src/popup/sections/GeneralPart.jsx](src/popup/sections/GeneralPart.jsx)
- [src/popup/sections/ModulesPart.jsx](src/popup/sections/ModulesPart.jsx)
- [src/popup/sections/SelectionTools.jsx](src/popup/sections/SelectionTools.jsx)
- [src/popup/sections/SiteAdapters.jsx](src/popup/sections/SiteAdapters.jsx)
- [src/popup/styles.scss](src/popup/styles.scss)
- [src/utils/fetch-sse.mjs](src/utils/fetch-sse.mjs)

</details>



The Settings and Popup Interface system provides the primary configuration UI for ChatGPTBox through the `Popup.jsx` component. This React-based interface serves as both a browser action popup and standalone options page, managing AI model configurations, site integrations, and advanced parameters through a tabbed interface system.

For information about how the background script processes these configurations, see [Background Script Orchestration](src/background/index.mjs). For details about how configurations are applied to content scripts, see [Content Script Integration](src/content-script/index.mjs).

## Extension Entry Points and Component Architecture

The popup system integrates with the browser extension through multiple entry points defined in the manifest files, routing to a unified React application.

Title: Popup Entry and Component Architecture
```mermaid
graph TB
    subgraph "ManifestEntryPoints"
        BrowserActionV2["browser_action.default_popup<br/>manifest.v2.json:36"]
        ActionV3["action.default_popup<br/>manifest.json:38"]
        OptionsV2["options_ui.page<br/>manifest.v2.json:39"]
        OptionsV3["options_ui.page<br/>manifest.json:53"]
    end
    
    subgraph "PopupApplication"
        PopupHTML["popup.html"]
        PopupJSX["Popup.jsx"]
        ReactTabs["react-tabs<br/>Tabs, TabList, TabPanel"]
        URLSearchParams["URLSearchParams<br/>popup detection"]
    end
    
    subgraph "ConfigurationSections" 
        GeneralPart["GeneralPart.jsx<br/>AI models, theme, language"]
        FeaturePages["FeaturePages.jsx<br/>Site integrations"]
        ModulesPart["ModulesPart.jsx<br/>Optional features"]
        AdvancedPart["AdvancedPart.jsx<br/>API parameters"]
    end
    
    subgraph "StateManagement"
        UseState["useState hooks<br/>config, tabIndex"]
        UpdateConfig["updateConfig function<br/>setConfig + setUserConfig"]
        GetUserConfig["getUserConfig()<br/>Browser.storage.local"]
        SetUserConfig["setUserConfig()<br/>Persistence"]
    end
    
    BrowserActionV2 --> PopupHTML
    ActionV3 --> PopupHTML  
    OptionsV2 --> PopupHTML
    OptionsV3 --> PopupHTML
    
    PopupHTML --> PopupJSX
    PopupJSX --> ReactTabs
    PopupJSX --> URLSearchParams
    
    ReactTabs --> GeneralPart
    ReactTabs --> FeaturePages
    ReactTabs --> ModulesPart
    ReactTabs --> AdvancedPart
    
    PopupJSX --> UseState
    UseState --> UpdateConfig
    UpdateConfig --> SetUserConfig
    GeneralPart --> GetUserConfig
```
Sources: [src/manifest.json:37-42](), [src/manifest.json:52-55](), [src/manifest.v2.json:35-41](), [src/popup/Popup.jsx:66-132]()

The `Popup` component detects its operating mode through `URLSearchParams` and applies conditional styling:

| Mode Detection | CSS Class Application | Container Style |
|----------------|----------------------|-----------------|
| `search.get('popup') === 'true'` | `container-popup-mode` | Fixed popup dimensions (460x560px) |
| Default (options page) | `container-page-mode` | Full page layout with flex centering |

Sources: [src/popup/Popup.jsx:163-167](), [src/popup/styles.scss:26-46]()

## Transactional Configuration Write System

The settings system implements a centralized configuration flow with a transactional write queue to prevent race conditions and ensure data consistency. It uses a rollback mechanism to revert the UI state if persistence fails.

Title: Transactional Config Write Data Flow
```mermaid
graph TB
    subgraph "UI_State"
        ConfigState["useState(config)"]
        LatestConfigRef["latestConfigRef"]
        PersistedConfigRef["persistedConfigRef"]
    end

    subgraph "Logic_Entity_Space"
        UpdateConfig["updateConfig(value, options)"]
        MergeConfigUpdate["mergeConfigUpdate()"]
        QueueConfigWrite["queueConfigWrite()"]
        BuildConfigRollback["buildConfigRollbackPatch()"]
    end

    subgraph "Persistence_Layer"
        WriteQueueRef["writeQueueRef (Promise)"]
        SetUserConfig["setUserConfig(value)"]
        BrowserStorage["Browser.storage.local"]
    end

    UpdateConfig --> MergeConfigUpdate
    MergeConfigUpdate --> ConfigState
    MergeConfigUpdate --> LatestConfigRef
    UpdateConfig --> QueueConfigWrite
    QueueConfigWrite --> WriteQueueRef
    WriteQueueRef --> SetUserConfig
    SetUserConfig --> BrowserStorage
    
    SetUserConfig -- "Failure" --> BuildConfigRollback
    BuildConfigRollback --> ConfigState
    SetUserConfig -- "Success" --> PersistedConfigRef
```
Sources: [src/popup/Popup.jsx:90-125](), [src/popup/popup-config-utils.mjs:1-20]()

### Key Functions and Persistence Logic
- `updateConfig`: The primary entry point for modifying settings. It increments `updateConfigRequestIdRef` and updates the UI state immediately (optimistic UI), then chains the write operation to `writeQueueRef`. [src/popup/Popup.jsx:90-105]()
- `queueConfigWrite`: Manages the serial execution of `setUserConfig` calls using a promise chain to avoid concurrent storage writes. [src/popup/Popup.jsx:102-105]()
- `rollbackPatch`: If a write fails, `buildConfigRollbackPatch` compares the failed update with the `persistedConfigRef` and reverts only the keys that haven't been touched by a newer request (via `latestTouchedRequestByKeyRef`). [src/popup/Popup.jsx:111-120]()

## Configuration Sections

### General Settings (`GeneralPart.jsx`)
Manages core AI model configuration and basic application behavior. It handles the complex logic of provider secret management and API mode selection.
- **Model Selection**: Uses `getApiModesFromConfig` to populate the model dropdown. [src/popup/sections/GeneralPart.jsx:108]()
- **Secret Management**: Implements `commitSelectedModeProviderKeyOverride` to allow users to override API keys for specific providers (e.g., OpenAI, xAI, Mistral). [src/popup/sections/GeneralPart.jsx:190-210]()
- **Data Portability**: Includes `importDataIntoStorage` and `FileSaver` for exporting/importing configuration and session data. [src/popup/sections/GeneralPart.jsx:3-22]()

### Advanced Settings (`AdvancedPart.jsx`)
Provides granular control over the AI's behavior and extension internals.

Title: Advanced Parameters and Code Entities
```mermaid
graph TB
    subgraph "Natural_Language_Interface"
        Tokens["Max Response Tokens"]
        Context["Conversation Length"]
        Temp["Temperature"]
        CustomURL["Custom API Endpoints"]
        Regex["Custom Site Regex"]
    end

    subgraph "Code_Entity_Space"
        MaxTokenField["config.maxResponseTokenLength"]
        ContextField["config.maxConversationContextLength"]
        TempField["config.temperature"]
        URLFields["config.customChatGptWebApiUrl<br/>config.customOpenAiApiUrl"]
        RegexField["config.siteRegex"]
        UpdateFn["updateConfig()"]
    end

    Tokens --> MaxTokenField
    Context --> ContextField
    Temp --> TempField
    CustomURL --> URLFields
    Regex --> RegexField
    
    MaxTokenField --> UpdateFn
    ContextField --> UpdateFn
    TempField --> UpdateFn
```
Sources: [src/popup/sections/AdvancedPart.jsx:12-216]()

### Modules and Tools
- **Selection Tools (`SelectionTools.jsx`)**: Allows users to enable/disable built-in tools (Explain, Summarize) and create `customSelectionTools` with custom prompts containing the `{{selection}}` placeholder. [src/popup/sections/SelectionTools.jsx:13-181]()
- **Site Adapters (`SiteAdapters.jsx`)**: Manages the `activeSiteAdapters` list, controlling which websites (YouTube, GitHub, Bilibili, etc.) the extension injects its interface into. [src/popup/sections/SiteAdapters.jsx:23-43]()
- **Feature Pages (`FeaturePages.jsx`)**: Configures specific features like search engine integration and the independent conversation panel. [src/popup/sections/FeaturePages.jsx]()

## Theme and Styling
The popup uses `@picocss/pico` for base styling and a custom SCSS system for theme management. [src/popup/Popup.jsx:1](), [src/popup/styles.scss]()

- **Theme Resolution**: `config.themeMode` (auto/light/dark) is combined with the system theme (from `useWindowTheme`) to set `document.documentElement.dataset.theme`. [src/popup/Popup.jsx:159-161]()
- **Custom Properties**: Theme-specific colors are defined in `styles.scss` using CSS variables like `--theme-color` and `--active-color`. [src/popup/styles.scss:1-24]()

Sources: [src/popup/Popup.jsx:159-161](), [src/popup/styles.scss:1-24](), [src/hooks/use-window-theme.mjs]()

---

# Page: AI Service Implementations

# AI Service Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/openai-provider-mappings.mjs](src/config/openai-provider-mappings.mjs)
- [src/services/apis/bard-web.mjs](src/services/apis/bard-web.mjs)
- [src/services/apis/provider-registry.mjs](src/services/apis/provider-registry.mjs)
- [src/services/apis/shared.mjs](src/services/apis/shared.mjs)
- [src/services/apis/waylaidwanderer-api.mjs](src/services/apis/waylaidwanderer-api.mjs)
- [tests/unit/services/apis/provider-registry.test.mjs](tests/unit/services/apis/provider-registry.test.mjs)
- [tests/unit/services/apis/thin-adapters.test.mjs](tests/unit/services/apis/thin-adapters.test.mjs)

</details>



This document covers the implementation details of AI service integrations within ChatGPTBox. It focuses on the specific implementation of each AI service adapter, their communication patterns, authentication mechanisms, and response processing. For information about the central API dispatch system that routes requests to these implementations, see [AI Service Integration](#3.3). For details about session management and conversation state, see [Authentication and Session Management](#5.3).

## Architecture Overview

The AI service implementations form the core integration layer between ChatGPTBox and various AI providers. Each service implementation follows a consistent pattern while handling provider-specific authentication, request formatting, and response processing.

### Service Implementation Architecture

```mermaid
graph TB
    subgraph "API Dispatch Layer"
        ROUTER["executeApi()"]
        MODEL_DETECT["Model Detection"]
    end
    
    subgraph "Common Utilities"
        SHARED["shared.mjs"]
        ABORT["setAbortController()"]
        RECORD["pushRecord()"]
        FETCH_SSE["fetchSSE()"]
    end
    
    subgraph "Web-based Services"
        CHATGPT_WEB["generateAnswersWithChatgptWebApi()"]
        CLAUDE_WEB["generateAnswersWithClaudeWebApi()"]
        MOONSHOT_WEB["generateAnswersWithMoonshotWebApi()"]
        BING_WEB["generateAnswersWithBingWebApi()"]
        BARD_WEB["generateAnswersWithBardWebApi()"]
    end
    
    subgraph "API-based Services"
        OPENAI_API["generateAnswersWithChatgptApi()"]
        CLAUDE_API["generateAnswersWithClaudeApi()"]
        AZURE_API["generateAnswersWithAzureOpenaiApi()"]
        CUSTOM_API["generateAnswersWithCustomApi()"]
        OPENAI_COMPAT["generateAnswersWithOpenAICompatibleApi()"]
    end
    
    subgraph "Authentication Handlers"
        TOKENS["Access Tokens"]
        SESSION_KEYS["Session Keys"]
        API_KEYS["API Keys"]
        ARKOSE["Arkose Token Generation"]
    end
    
    subgraph "Response Processing"
        SSE_HANDLER["SSE Stream Processing"]
        WS_HANDLER["WebSocket Processing"]
        JSON_PARSER["Response Parsing"]
        SESSION_UPDATE["Session State Updates"]
    end
    
    ROUTER --> MODEL_DETECT
    MODEL_DETECT --> CHATGPT_WEB
    MODEL_DETECT --> CLAUDE_WEB
    MODEL_DETECT --> MOONSHOT_WEB
    MODEL_DETECT --> BING_WEB
    MODEL_DETECT --> BARD_WEB
    MODEL_DETECT --> OPENAI_API
    MODEL_DETECT --> CLAUDE_API
    MODEL_DETECT --> AZURE_API
    MODEL_DETECT --> CUSTOM_API
    MODEL_DETECT --> OPENAI_COMPAT
    
    SHARED --> ABORT
    SHARED --> RECORD
    SHARED --> FETCH_SSE
    
    CHATGPT_WEB --> ABORT
    CHATGPT_WEB --> RECORD
    CHATGPT_WEB --> FETCH_SSE
    CLAUDE_WEB --> ABORT
    OPENAI_API --> ABORT
    OPENAI_API --> FETCH_SSE
    OPENAI_COMPAT --> ABORT
    
    CHATGPT_WEB --> ARKOSE
    CHATGPT_WEB --> TOKENS
    CLAUDE_WEB --> SESSION_KEYS
    OPENAI_API --> API_KEYS
    OPENAI_COMPAT --> API_KEYS
    
    CHATGPT_WEB --> SSE_HANDLER
    CHATGPT_WEB --> WS_HANDLER
    OPENAI_API --> SSE_HANDLER
    CLAUDE_API --> SSE_HANDLER
    OPENAI_COMPAT --> SSE_HANDLER
    
    SSE_HANDLER --> JSON_PARSER
    WS_HANDLER --> JSON_PARSER
    JSON_PARSER --> SESSION_UPDATE
```

**Sources:** [src/services/apis/chatgpt-web.mjs:214-449](), [src/services/apis/openai-api.mjs:98-196](), [src/services/apis/shared.mjs:35-76](), [src/services/apis/bard-web.mjs:11-36]()

## Common Implementation Patterns

All AI service implementations follow a standardized pattern for handling requests, managing state, and processing responses.

### Standard Function Signature

Each service implementation follows this pattern:

| Parameter | Type | Description |
|-----------|------|-------------|
| `port` | `Browser.Runtime.Port` | Communication channel with content script |
| `question` | `string` | User input text |
| `session` | `Session` | Conversation state and history |
| `authToken` | `string` / `cookies` | Service-specific authentication |

### Abort Controller Pattern

The `setAbortController` utility in `shared.mjs` manages the lifecycle of a request, listening for `stop` messages from the UI to abort the fetch signal.

```mermaid
graph LR
    subgraph "setAbortController Flow"
        PORT["port"]
        CONTROLLER["AbortController"]
        CLEANUP["cleanController()"]
        MESSAGE_LISTENER["messageListener"]
        DISCONNECT_LISTENER["disconnectListener"]
    end
    
    PORT --> CONTROLLER
    CONTROLLER --> MESSAGE_LISTENER
    CONTROLLER --> DISCONNECT_LISTENER
    MESSAGE_LISTENER --> CLEANUP
    DISCONNECT_LISTENER --> CLEANUP
    
    subgraph "Usage in Services"
        CHATGPT["chatgpt-web.mjs:215-224"]
        OPENAI["openai-api.mjs:117"]
        COMPAT["openai-api.mjs:220"]
        WAYLAID["waylaidwanderer-api.mjs:12"]
    end
    
    CONTROLLER --> CHATGPT
    CONTROLLER --> OPENAI
    CONTROLLER --> COMPAT
    CONTROLLER --> WAYLAID
```

**Sources:** [src/services/apis/shared.mjs:35-76](), [src/services/apis/chatgpt-web.mjs:215-224](), [src/services/apis/openai-api.mjs:117](), [src/services/apis/waylaidwanderer-api.mjs:12]()

### Response Processing Flow

```mermaid
sequenceDiagram
    participant CS as "Content Script"
    participant Port as "Runtime Port"
    participant Service as "AI Service"
    participant SSE as "fetchSSE"
    participant AI as "AI Provider"
    
    CS->>Port: Send question
    Port->>Service: generateAnswersWithXXX()
    Service->>SSE: Initialize stream
    SSE->>AI: HTTP Request
    
    loop Streaming Response
        AI->>SSE: SSE Message
        SSE->>Service: onMessage()
        Service->>Service: Parse & accumulate
        Service->>Port: postMessage({answer, done: false})
        Port->>CS: Update UI
    end
    
    AI->>SSE: [DONE]
    SSE->>Service: onMessage('[DONE]')
    Service->>Service: pushRecord()
    Service->>Port: postMessage({done: true, session})
    Port->>CS: Finalize response
```

**Sources:** [src/services/apis/openai-api.mjs:150-181](), [src/services/apis/shared.mjs:78-85](), [src/services/apis/waylaidwanderer-api.mjs:37-64]()

## API Service Framework

The extension uses a flexible framework to support numerous OpenAI-compatible providers through a registry and thin-adapter pattern.

### Provider Registry and Resolution

The `provider-registry.mjs` defines built-in providers like DeepSeek, Mistral, and Ollama, and handles the resolution of custom provider configurations.

| Function | Role |
|----------|------|
| `resolveProviderIdFromLegacyModelName` | Maps legacy model strings to provider IDs [src/services/apis/provider-registry.mjs:122-154]() |
| `resolveOpenAICompatibleRequest` | Resolves the final URL and API key for a session [src/services/apis/provider-registry.mjs:226-267]() |
| `getProviderById` | Retrieves provider metadata from the template [src/services/apis/provider-registry.mjs:304-307]() |

### Thin-Adapter Pattern

Most modern API integrations (DeepSeek, NVIDIA NIM, Moonshot, etc.) use the `generateAnswersWithOpenAICompatibleApi` function, which acts as a thin adapter over the standard OpenAI schema.

**Sources:** [src/services/apis/provider-registry.mjs:11-114](), [src/services/apis/openai-api.mjs:209-322](), [tests/unit/services/apis/thin-adapters.test.mjs:30-90]()

For more details on API integration patterns, see [API Service Framework](#5.2).

## Web-based Service Implementations

Web-based services integrate with AI providers through their web interfaces, handling complex authentication flows and session management.

### ChatGPT Web Integration

The `generateAnswersWithChatgptWebApi` function handles the most complex integration, supporting both Server-Sent Events and WebSocket communication. For details, see [ChatGPT Web Integration](#5.1).

### Authentication and Session Management

Different services use various authentication approaches based on their provider requirements.

| Service | Auth Mechanism | Source |
|---------|----------------|--------|
| ChatGPT Web | Access Token + Arkose | [src/services/apis/chatgpt-web.mjs:64-95]() |
| Bard (Gemini) Web | Cookies | [src/services/apis/bard-web.mjs:19]() |
| OpenAI API | Bearer Token | [src/services/apis/openai-api.mjs:142]() |
| Waylaidwanderer | JSON Payload | [src/services/apis/waylaidwanderer-api.mjs:26-31]() |

For details on session lifecycles, see [Authentication and Session Management](#5.3).

## Streaming Response Processing

All services implement real-time streaming to provide immediate user feedback.

### SSE Message Processing Pattern

```mermaid
graph TB
    subgraph "fetchSSE Event Handlers"
        ON_MESSAGE["onMessage(message)"]
        ON_START["onStart()"]
        ON_END["onEnd()"]
        ON_ERROR["onError(resp)"]
    end
    
    subgraph "Message Processing Flow"
        JSON_PARSE["JSON.parse(message)"]
        CONTENT_EXTRACT["Extract content/delta"]
        ANSWER_UPDATE["answer += content"]
        PORT_MESSAGE["port.postMessage()"]
    end
    
    subgraph "Completion Detection"
        DONE_CHECK["message === '[DONE]'"]
        FINISH_REASON["data.choices[0].finish_reason"]
        PUSH_RECORD["pushRecord(session, question, answer)"]
    end
    
    ON_MESSAGE --> JSON_PARSE
    JSON_PARSE --> CONTENT_EXTRACT
    CONTENT_EXTRACT --> ANSWER_UPDATE
    ANSWER_UPDATE --> PORT_MESSAGE
    
    ON_MESSAGE --> DONE_CHECK
    ON_MESSAGE --> FINISH_REASON
    DONE_CHECK --> PUSH_RECORD
    FINISH_REASON --> PUSH_RECORD
```

**Sources:** [src/services/apis/openai-api.mjs:150-181](), [src/services/apis/shared.mjs:78-85](), [src/utils/fetch-sse.mjs]()

---

# Page: ChatGPT Web Integration

# ChatGPT Web Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/index.mjs](src/background/index.mjs)
- [src/components/DecisionCard/index.jsx](src/components/DecisionCard/index.jsx)
- [src/components/FloatingToolbar/index.jsx](src/components/FloatingToolbar/index.jsx)
- [src/config/index.mjs](src/config/index.mjs)
- [src/content-script/index.jsx](src/content-script/index.jsx)
- [src/hooks/use-window-theme.mjs](src/hooks/use-window-theme.mjs)
- [src/popup/sections/GeneralPart.jsx](src/popup/sections/GeneralPart.jsx)
- [src/services/apis/chatgpt-web.mjs](src/services/apis/chatgpt-web.mjs)
- [src/services/apis/claude-web.mjs](src/services/apis/claude-web.mjs)
- [src/services/apis/moonshot-web.mjs](src/services/apis/moonshot-web.mjs)
- [src/services/clients/claude/index.mjs](src/services/clients/claude/index.mjs)
- [src/services/init-session.mjs](src/services/init-session.mjs)
- [src/services/wrappers.mjs](src/services/wrappers.mjs)

</details>



This document covers the ChatGPT web interface integration system, which enables the extension to communicate with ChatGPT's web interface through authenticated sessions, WebSocket connections, and security token management. This integration mimics how a user would interact with ChatGPT through the web browser, allowing access to web-specific features and models.

For information about ChatGPT API integration and other service APIs, see [API Service Framework](#5.2). For broader authentication patterns across all services, see [Authentication and Session Management](#5.3).

## Architecture Overview

The ChatGPT web integration operates as a sophisticated client that replicates browser-based interactions with ChatGPT's web interface. It handles multiple security layers, communication protocols, and conversation state management.

```mermaid
graph TD
    subgraph "Entry_Point"
        [generateAnswersWithChatgptWebApi]
    end
    
    subgraph "Authentication_Layer"
        [getChatGptAccessToken]
        [getRequirements]
        [getArkoseToken]
        [generateProofToken]
    end
    
    subgraph "Communication_Protocols"
        [isNeedWebsocket]
        [registerWebsocket]
        [sendWebsocketConversation]
        [fetchSSE]
    end
    
    subgraph "Message_Processing"
        [handleMessage]
        [pushRecord]
    end
    
    [generateAnswersWithChatgptWebApi] --> [getChatGptAccessToken]
    [generateAnswersWithChatgptWebApi] --> [getRequirements]
    [generateAnswersWithChatgptWebApi] --> [getArkoseToken]
    [generateAnswersWithChatgptWebApi] --> [generateProofToken]
    
    [generateAnswersWithChatgptWebApi] --> [isNeedWebsocket]
    [isNeedWebsocket] --> [registerWebsocket]
    [isNeedWebsocket] --> [fetchSSE]
    [registerWebsocket] --> [sendWebsocketConversation]
    
    [sendWebsocketConversation] --> [handleMessage]
    [fetchSSE] --> [handleMessage]
    [handleMessage] --> [pushRecord]
```

**Sources:** [src/services/apis/chatgpt-web.mjs:214-449](), [src/services/wrappers.mjs:24-54]()

## Authentication and Security Tokens

The ChatGPT web integration implements a multi-layered security system that includes access tokens, Arkose tokens for bot protection, and proof-of-work tokens.

### Access Token Management

The extension retrieves the ChatGPT access token by checking the user configuration or scraping the session from `https://chatgpt.com/api/auth/session`.

| Function | Logic |
|----------|-------|
| `getChatGptAccessToken` | Checks `userConfig.accessToken`. If empty, fetches from OpenAI auth endpoint using browser cookies. |
| `setAccessToken` | Persists the retrieved token to the user configuration. |
| `clearOldAccessToken` | Removes expired or invalid tokens before a fresh retrieval. |

**Sources:** [src/services/wrappers.mjs:24-54](), [src/config/index.mjs:13-15]()

### Arkose Token Generation

The Arkose token system provides bot protection by requiring interaction with ChatGPT's security service. The `getArkoseToken` function utilizes a specific request URL and form data stored in the user configuration.

```mermaid
graph LR
    subgraph "Arkose_Token_Flow"
        "config.chatgptArkoseReqUrl"
        "config.chatgptArkoseReqParams" 
        "config.chatgptArkoseReqForm"
        "arkoseRequest"["POST Request"]
        "arkoseToken"["arkose_token"]
    end
    
    "config.chatgptArkoseReqUrl" --> "arkoseRequest"
    "config.chatgptArkoseReqParams" --> "arkoseRequest"
    "config.chatgptArkoseReqForm" --> "arkoseRequest"
    "arkoseRequest" --> "arkoseToken"
```

**Sources:** [src/services/apis/chatgpt-web.mjs:64-95]()

### Proof-of-Work Token Generation

When rate limiting or advanced bot detection is active, ChatGPT requires a proof-of-work token generated via the `generateProofToken` function. This involves an iterative hashing loop (up to 200,000 iterations) to satisfy a difficulty requirement set by the server.

**Sources:** [src/services/apis/chatgpt-web.mjs:99-150]()

## Communication Protocols

The integration supports both WebSocket and Server-Sent Events (SSE) protocols. The system checks if the account requires a shared WebSocket connection via `isNeedWebsocket`.

### Protocol Selection and WebSocket Lifecycle

If `shared_websocket` is required, the extension uses `registerWebsocket` to establish a global connection.

```mermaid
graph TD
    subgraph "WebSocket_State"
        "websocket"["let websocket"]
        "expires_at"["let expires_at"]
        "wsCallbacks"["let wsCallbacks"]
    end
    
    subgraph "WebSocket_Lifecycle"
        [registerWebsocket]
        "onopen"["websocket.onopen"]
        "onmessage"["websocket.onmessage"]
        "onclose"["websocket.onclose"]
    end
    
    [registerWebsocket] --> "websocket"
    "websocket" --> "onopen"
    "websocket" --> "onmessage"
    "onmessage" --> "wsCallbacks"
    "websocket" --> "onclose"
```

**Sources:** [src/services/apis/chatgpt-web.mjs:152-206]()

## Message Processing and Streaming

The `generateAnswersWithChatgptWebApi` function coordinates the request. It handles different content types, including standard text and multimodal content.

### Content Type Handling

The message processor extracts data based on the `content_type` field in the JSON response:

| Content Type | Behavior |
|--------------|----------|
| `text` | Standard text completion. |
| `code` | Displays "Generating..." status. |
| `multimodal_text` | Handles image asset pointers and rich content. |

**Sources:** [src/services/apis/chatgpt-web.mjs:406-437]()

## Conversation Management

Conversations are managed using a `Session` object, which tracks IDs and history.

### Session Entity Structure

The `Session` object is initialized via `initSession` and contains fields specific to ChatGPT Web:
* `conversationId`: The unique ID of the chat thread. [src/services/init-session.mjs:80]()
* `messageId`: The ID of the current response. [src/services/init-session.mjs:81]()
* `parentMessageId`: The ID of the previous message in the chain. [src/services/init-session.mjs:82]()
* `wsRequestId`: Used for tracking requests over WebSockets. [src/services/init-session.mjs:83]()

### Conversation Operations

| Function | Role |
|----------|------|
| `deleteConversation` | Marks a conversation as invisible on the web interface. [src/services/apis/chatgpt-web.mjs:37-39]() |
| `sendMessageFeedback` | Sends thumbs up/down feedback to OpenAI. [src/services/apis/chatgpt-web.mjs:29-31]() |
| `sendModerations` | Triggers the moderation endpoint for safety checks. [src/services/apis/chatgpt-web.mjs:41-48]() |

**Sources:** [src/services/apis/chatgpt-web.mjs:29-48](), [src/services/init-session.mjs:46-104]()

## Proxy Tab Mechanism

For background requests that must originate from a ChatGPT domain to bypass security restrictions, the extension uses a proxy tab mechanism managed in the background script.

1. **Connection**: `setPortProxy` connects a runtime port to a specific proxy tab. [src/background/index.mjs:83-126]()
2. **Forwarding**: `forwardProxyMessage` sends messages from the background script to the content script running on `chatgpt.com`. [src/background/index.mjs:159]()
3. **State Tracking**: `markProxyGenerationStarted` and `markProxyGenerationFinished` track the lifecycle of requests handled by the proxy. [src/background/index.mjs:74-143]()

**Sources:** [src/background/index.mjs:83-200](), [src/background/proxy-generation-state.mjs:1-65]()

---

# Page: API Service Framework

# API Service Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/redact.mjs](src/background/redact.mjs)
- [src/config/openai-provider-mappings.mjs](src/config/openai-provider-mappings.mjs)
- [src/services/apis/azure-openai-api.mjs](src/services/apis/azure-openai-api.mjs)
- [src/services/apis/custom-api.mjs](src/services/apis/custom-api.mjs)
- [src/services/apis/openai-api.mjs](src/services/apis/openai-api.mjs)
- [src/services/apis/openai-compatible-core.mjs](src/services/apis/openai-compatible-core.mjs)
- [src/services/apis/openai-token-params.mjs](src/services/apis/openai-token-params.mjs)
- [src/services/apis/provider-registry.mjs](src/services/apis/provider-registry.mjs)
- [tests/setup/jsx-loader-hooks.mjs](tests/setup/jsx-loader-hooks.mjs)
- [tests/unit/background/redact.test.mjs](tests/unit/background/redact.test.mjs)
- [tests/unit/config/config-predicates.test.mjs](tests/unit/config/config-predicates.test.mjs)
- [tests/unit/content-script/selection-tools.test.mjs](tests/unit/content-script/selection-tools.test.mjs)
- [tests/unit/services/apis/azure-openai-api.test.mjs](tests/unit/services/apis/azure-openai-api.test.mjs)
- [tests/unit/services/apis/custom-api.test.mjs](tests/unit/services/apis/custom-api.test.mjs)
- [tests/unit/services/apis/openai-api-compat.test.mjs](tests/unit/services/apis/openai-api-compat.test.mjs)
- [tests/unit/services/apis/openai-token-params.test.mjs](tests/unit/services/apis/openai-token-params.test.mjs)
- [tests/unit/services/apis/provider-registry.test.mjs](tests/unit/services/apis/provider-registry.test.mjs)
- [tests/unit/services/apis/thin-adapters.test.mjs](tests/unit/services/apis/thin-adapters.test.mjs)
- [tests/unit/utils/model-name-convert.test.mjs](tests/unit/utils/model-name-convert.test.mjs)

</details>



## Purpose and Scope

The API Service Framework provides a unified abstraction layer for integrating ChatGPTBox with various AI service providers through their REST APIs. This framework handles HTTP-based API communication, streaming responses, session management, and error handling for providers like OpenAI, Azure OpenAI, Ollama, and custom API endpoints.

This document covers API-based service integrations. For web-based service integrations that interact with provider websites directly, see [ChatGPT Web Integration](5.1). For authentication and session management across all services, see [Authentication and Session Management](5.3).

## Framework Architecture

The API Service Framework follows a consistent pattern across all provider implementations, built around streaming Server-Sent Events (SSE) communication and port-based messaging with the browser extension's background script. It utilizes a provider registry to map internal model keys to specific API configurations.

### Data Flow and Service Layer

```mermaid
graph TB
    subgraph "Background Script"
        PORT["Browser.Runtime.Port"]
        ROUTER["executeApi (wrappers.mjs)"]
        CONFIG["getUserConfig()"]
    end
    
    subgraph "API Service Framework"
        REGISTRY["provider-registry.mjs"]
        OPENAI_COMPAT["openai-compatible-core.mjs"]
        OPENAI["generateAnswersWithOpenAiApi()"]
        AZURE["generateAnswersWithAzureOpenaiApi()"]
        CUSTOM["generateAnswersWithCustomApi()"]
    end
    
    subgraph "Shared Utilities"
        FETCH_SSE["fetchSSE()"]
        ABORT_CTRL["setAbortController()"]
        PUSH_RECORD["pushRecord()"]
        CONV_PAIRS["getConversationPairs()"]
    end
    
    subgraph "External APIs"
        OPENAI_API["OpenAI API<br/>/v1/chat/completions"]
        AZURE_API["Azure OpenAI<br/>/openai/deployments/{model}/chat/completions"]
        CUSTOM_API["Custom API Endpoints"]
        OLLAMA_API["Ollama API<br/>/v1/chat/completions"]
    end
    
    PORT --> ROUTER
    ROUTER --> CONFIG
    ROUTER --> REGISTRY
    REGISTRY --> OPENAI
    REGISTRY --> AZURE
    REGISTRY --> CUSTOM
    
    OPENAI --> OPENAI_COMPAT
    CUSTOM --> OPENAI_COMPAT
    
    OPENAI_COMPAT --> FETCH_SSE
    AZURE --> FETCH_SSE
    
    FETCH_SSE --> ABORT_CTRL
    OPENAI_COMPAT --> PUSH_RECORD
    AZURE --> PUSH_RECORD
    
    OPENAI_COMPAT --> CONV_PAIRS
    AZURE --> CONV_PAIRS
    
    FETCH_SSE --> OPENAI_API
    FETCH_SSE --> AZURE_API
    FETCH_SSE --> CUSTOM_API
    FETCH_SSE --> OLLAMA_API
```

Sources: [src/services/apis/openai-api.mjs](), [src/services/apis/azure-openai-api.mjs](), [src/services/apis/custom-api.mjs](), [src/services/apis/provider-registry.mjs](), [src/services/apis/openai-compatible-core.mjs]()

## Provider Registry and Resolution

The framework uses a central registry to manage both built-in and user-defined API providers. This allows the extension to handle a vast array of "OpenAI-compatible" services using a unified logic path.

### Provider Mapping Logic
The `provider-registry.mjs` file contains the `BUILTIN_PROVIDER_TEMPLATE`, defining endpoints for DeepSeek, Mistral, OpenRouter, and others [src/services/apis/provider-registry.mjs:11-114]().

- **Resolution**: `resolveOpenAICompatibleRequest` takes the current `config` and `session` to determine the correct `requestUrl`, `apiKey`, and `providerId` [src/services/apis/provider-registry.mjs:264-325]().
- **Legacy Support**: `resolveProviderIdFromLegacyModelName` maps older model keys (e.g., `gptApiInstruct`) to modern provider IDs [src/services/apis/provider-registry.mjs:122-154]().
- **Custom Providers**: Users can define their own providers in settings, which are stored in `customOpenAIProviders` and resolved dynamically [src/services/apis/provider-registry.mjs:209-228]().

Sources: [src/services/apis/provider-registry.mjs:11-154](), [src/services/apis/provider-registry.mjs:264-325]()

## Core API Service Pattern

All API services follow a consistent implementation pattern with these key components:

### Standard Function Signature

```javascript
async function generateAnswersWith*Api(port, question, session, ...params)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `port` | `Browser.Runtime.Port` | Communication channel with background script |
| `question` | `string` | User's input question |
| `session` | `Session` | Conversation session state |

### Implementation Logic: openai-compatible-core

Most modern integrations (Mistral, DeepSeek, OpenRouter, Custom) delegate to `generateAnswersWithOpenAICompatible` in `openai-compatible-core.mjs`.

```mermaid
flowchart TD
    START["generateAnswersWithOpenAICompatible"] --> ABORT["setAbortController(port)"]
    ABORT --> TOKEN_PARAMS["getChatCompletionsTokenParams()"]
    TOKEN_PARAMS --> PROMPT["getConversationPairs()"]
    PROMPT --> FETCH["fetchSSE(requestUrl, options)"]
    
    subgraph "SSE Handler"
        ON_MSG["onMessage(message)"] --> PARSE["JSON.parse"]
        PARSE --> DATA_CHECK{"Legacy field?"}
        DATA_CHECK -->|Yes| EXTRACT_LEGACY["data.response"]
        DATA_CHECK -->|No| EXTRACT_STD["data.choices[0].delta.content"]
    end
    
    FETCH --> ON_MSG
    EXTRACT_STD --> SEND["port.postMessage()"]
    SEND --> FINISH{"finish_reason?"}
    FINISH -->|Yes| RECORD["pushRecord(session, question, answer)"]
```

Sources: [src/services/apis/openai-compatible-core.mjs:22-140](), [src/services/apis/openai-token-params.mjs:16-21]()

## API Service Implementations

### OpenAI API Service
The `generateAnswersWithOpenAiApi` function handles standard OpenAI requests. It includes logic to switch between `max_tokens` and the newer `max_completion_tokens` parameter required by GPT-5 series models [src/services/apis/openai-token-params.mjs:1-14]().

### Azure OpenAI Service
The `generateAnswersWithAzureOpenaiApi` function integrates with Microsoft's Azure OpenAI service.
- **Endpoint**: `${config.azureEndpoint}/openai/deployments/${model}/chat/completions?api-version=2024-02-01` [src/services/apis/azure-openai-api.mjs:27-30]().
- **Auth**: Uses the `api-key` header instead of `Bearer` token [src/services/apis/azure-openai-api.mjs:36]().

### Thin-Adapter Pattern
The extension uses "thin adapters" for providers like DeepSeek, Mistral, and Moonshot. These are simple wrappers that call the core OpenAI-compatible logic with pre-defined base URLs from the registry.

| Provider | Base URL | Implementation Method |
|----------|----------|-----------------------|
| DeepSeek | `https://api.deepseek.com` | Registry + Core |
| Mistral | `https://api.mistral.ai/v1` | Registry + Core |
| Moonshot | `https://api.moonshot.cn/v1` | Registry + Core |
| OpenRouter| `https://openrouter.ai/api/v1` | Registry + Core |

Sources: [src/services/apis/provider-registry.mjs:21-71](), [tests/unit/services/apis/thin-adapters.test.mjs:30-90]()

### Custom API Service
The `generateAnswersWithCustomApi` function allows users to point the extension at any OpenAI-compatible endpoint. It enables `allowLegacyResponseField: true` to support older self-hosted models that might return a simple `response` field instead of the `choices` array [src/services/apis/custom-api.mjs:12-33]().

## Ollama Local Integration

Local Ollama integration is handled via the OpenAI-compatible path, but with additional "Keep-Alive" logic.

1. **Main Request**: Sent to Ollama's `/v1/chat/completions` endpoint [src/services/apis/openai-api.mjs:160]().
2. **Keep-Alive**: The function `touchOllamaKeepAlive` is called to ensure the local model stays loaded in memory based on the `ollamaKeepAliveTime` setting [src/services/apis/openai-api.mjs:176-202]().
3. **Endpoint Resolution**: The system automatically detects if the user is using the native Ollama API path (`/api/chat`) or the compatibility path (`/v1/chat/completions`) [src/services/apis/openai-api.mjs:130-164]().

Sources: [src/services/apis/openai-api.mjs:101-202]()

## Configuration and Predicates

The framework relies on predicates to determine which logic path to take based on the active model.

- **Predicates**: Functions like `isUsingAzureOpenAiApiModel` or `isUsingCustomModel` are used throughout the background script to dispatch to the correct service [tests/unit/config/config-predicates.test.mjs:16-35]().
- **Model Key Canonicalization**: Legacy keys are migrated to standard formats using `canonicalizeModelKey` before being processed by the services [tests/unit/config/config-predicates.test.mjs:39-40]().

Sources: [tests/unit/config/config-predicates.test.mjs:16-115]()

---

# Page: Authentication and Session Management

# Authentication and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/model-key-migrations.mjs](src/config/model-key-migrations.mjs)
- [src/services/apis/bing-web.mjs](src/services/apis/bing-web.mjs)
- [src/services/apis/chatgpt-web.mjs](src/services/apis/chatgpt-web.mjs)
- [src/services/apis/claude-api.mjs](src/services/apis/claude-api.mjs)
- [src/services/apis/claude-web.mjs](src/services/apis/claude-web.mjs)
- [src/services/apis/moonshot-web.mjs](src/services/apis/moonshot-web.mjs)
- [src/services/clients/bing/BingImageCreator.js](src/services/clients/bing/BingImageCreator.js)
- [src/services/clients/bing/index.mjs](src/services/clients/bing/index.mjs)
- [src/services/clients/claude/index.mjs](src/services/clients/claude/index.mjs)
- [src/services/init-session.mjs](src/services/init-session.mjs)
- [src/services/local-session.mjs](src/services/local-session.mjs)
- [src/services/wrappers.mjs](src/services/wrappers.mjs)
- [tests/setup/browser-shim.mjs](tests/setup/browser-shim.mjs)
- [tests/unit/services/apis/claude-api.test.mjs](tests/unit/services/apis/claude-api.test.mjs)
- [tests/unit/services/init-session.test.mjs](tests/unit/services/init-session.test.mjs)
- [tests/unit/services/local-session.test.mjs](tests/unit/services/local-session.test.mjs)
- [tests/unit/services/wrappers-register.test.mjs](tests/unit/services/wrappers-register.test.mjs)

</details>



This document covers the authentication mechanisms and session management system used by ChatGPTBox to maintain conversation state and authenticate with various AI services. It details how sessions are initialized, how authentication tokens are managed across different AI platforms, and how conversation state is maintained throughout the user's interaction with the extension.

## Session Architecture Overview

The session management system serves as the central state container for conversations across multiple AI services. Each session maintains both common conversation data and service-specific state information.

### Session Data Structure

```mermaid
graph TB
    subgraph "Session Object [src/services/init-session.mjs]"
        SESSION["Session Interface"]
        
        subgraph "Common Properties"
            COMMON_PROPS["question<br/>conversationRecords<br/>sessionName<br/>sessionId<br/>createdAt/updatedAt<br/>aiName<br/>modelName<br/>autoClean"]
        end
        
        subgraph "ChatGPT Web Properties"
            CHATGPT_PROPS["conversationId<br/>messageId<br/>parentMessageId<br/>wsRequestId"]
        end
        
        subgraph "Bing Web Properties"  
            BING_PROPS["bingWeb_encryptedConversationSignature<br/>bingWeb_conversationId<br/>bingWeb_clientId<br/>bingWeb_invocationId<br/>bingWeb_jailbreakConversationId"]
        end
        
        subgraph "Other Service Properties"
            OTHER_PROPS["bard_conversationObj<br/>claude_conversation<br/>moonshot_conversation"]
        end
        
        SESSION --> COMMON_PROPS
        SESSION --> CHATGPT_PROPS  
        SESSION --> BING_PROPS
        SESSION --> OTHER_PROPS
    end
```

**Sources:** [src/services/init-session.mjs:10-35](), [src/services/init-session.mjs:46-104]()

## Session Lifecycle and Persistence

### Local Session Management
Sessions are persisted in `Browser.storage.local` under the `sessions` key. The `local-session.mjs` module provides the CRUD interface for these objects.

| Function | Description | Source |
|---|---|---|
| `createSession(newSession)` | Adds a new session to the beginning of the storage array. | [src/services/local-session.mjs:17-34]() |
| `updateSession(newSession)` | Updates an existing session and refreshes `updatedAt`. | [src/services/local-session.mjs:55-63]() |
| `getSessions()` | Retrieves all sessions and applies `canonicalizeSessionModelFields` migrations. | [src/services/local-session.mjs:71-81]() |
| `initDefaultSession()` | Creates a new session using the current global `userConfig`. | [src/services/local-session.mjs:6-15]() |

### Session Initialization
The `initSession` function creates new session objects with unique identifiers (`uuidv4`) and timestamps.

```mermaid
graph LR
    START["User Action"] --> INIT["initSession()"]
    INIT --> UUID["Generate sessionId (uuidv4)"]
    UUID --> TIMESTAMPS["Set createdAt/updatedAt"]
    TIMESTAMPS --> MODEL_INFO["Resolve aiName via modelNameToDesc()"]
    MODEL_INFO --> READY["Session Ready"]
    
    subgraph "Session Fields [src/services/init-session.mjs]"
        PROPS["question: null<br/>conversationRecords: []<br/>isRetry: false<br/>Service Fields: null"]
    end
    
    READY --> PROPS
```

**Sources:** [src/services/init-session.mjs:46-104](), [src/services/local-session.mjs:6-15]()

## Authentication Flow for Web-Mode Providers

The extension manages authentication through service-specific token retrieval functions that primarily leverage browser cookies or internal session endpoints.

### ChatGPT Web Authentication
ChatGPT authentication follows a multi-tier approach: checking stored tokens, then attempting to fetch from the official session endpoint using existing browser cookies.

```mermaid
sequenceDiagram
    participant BG as Background Script
    participant C as Browser Cookies
    participant API as chatgpt.com/api/auth/session
    
    BG->>BG: getChatGptAccessToken()
    alt Has userConfig.accessToken
        BG-->>BG: Return stored token
    else No stored token
        BG->>C: Browser.cookies.getAll('https://chatgpt.com/')
        C-->>BG: cookie string
        BG->>API: fetch(..., {credentials: 'include', headers: {Cookie}})
        API-->>BG: { accessToken, ... }
        BG->>BG: setAccessToken(token)
    end
```
**Sources:** [src/services/wrappers.mjs:24-54]()

### Claude, Bing, and Kimi (Moonshot)
These providers rely on specific session keys or tokens extracted from cookies:

*   **Claude:** Retrieves the `sessionKey` cookie from `claude.ai`. [src/services/wrappers.mjs:66-68]()
*   **Bing:** Retrieves the `_U` cookie from `bing.com`. [src/services/wrappers.mjs:56-58]()
*   **Kimi/Moonshot:** Uses a `refreshToken` and `accessToken` pair stored in `userConfig`. It automatically attempts a refresh via `/api/auth/token/refresh` if the access token is invalid. [src/services/apis/moonshot-web.mjs:137-171]()

## Conversation State Management

### ChatGPT Web Sentinel and Arkose
For ChatGPT Web, the extension must handle "Sentinel" requirements, including Arkose tokens and proof tokens to bypass bot detection.
*   `getRequirements(accessToken)`: Fetches chat requirements from `/sentinel/chat-requirements`. [src/services/apis/chatgpt-web.mjs:55-62]()
*   `generateProofToken(seed, diff, userAgent)`: Implements a proof-of-work algorithm using `sha3_512` to satisfy sentinel checks. [src/services/apis/chatgpt-web.mjs:99-150]()
*   `getArkoseToken(config)`: Requests a token from the configured Arkose endpoint. [src/services/apis/chatgpt-web.mjs:64-95]()

### Bing Conversation State
Bing uses a complex state object to maintain context across the Sydney WebSocket.
*   **Sydney Mode:** Stores `bingWeb_jailbreakConversationId` and `bingWeb_parentMessageId`. [src/services/apis/bing-web.mjs:71-77]()
*   **Standard Mode:** Stores `encryptedConversationSignature`, `conversationId`, `clientId`, and `invocationId`. [src/services/apis/bing-web.mjs:66-70]()
*   **Persistence:** The `conversationsCache` in `BingAIClient` is populated from the session's `bingWeb_jailbreakConversationCache`. [src/services/apis/bing-web.mjs:28-32]()

## Error Handling and Recovery

The `handlePortError` function in `wrappers.mjs` maps low-level errors to user-friendly messages and triggers re-authentication flows.

| Error Pattern | Action / Result | Source |
|---|---|---|
| `'authentication token has expired'` | Returns `UNAUTHORIZED` to trigger refresh. | [src/services/wrappers.mjs:139-140]() |
| `'Invalid authorization'` (Claude) | Prompts user to login at `claude.ai`. | [src/services/wrappers.mjs:142-147]() |
| `'failed to parse response body'` (Bing) | Prompts user to login at `bing.com`. | [src/services/wrappers.mjs:149-154]() |
| `FETCH_REQUEST_FAILED` | Localized error: "Browser could not complete the request". | [src/services/wrappers.mjs:88-91]() |

**Sources:** [src/services/wrappers.mjs:93-162]()

---

# Page: Site Adaptations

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

# Page: Site Adapter System

# Site Adapter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/scripts/verify-search-engine-configs.mjs](.github/workflows/scripts/verify-search-engine-configs.mjs)
- [src/content-script/site-adapters/index.mjs](src/content-script/site-adapters/index.mjs)
- [src/utils/get-core-content-text.mjs](src/utils/get-core-content-text.mjs)
- [src/utils/get-possible-element-by-query-selector.mjs](src/utils/get-possible-element-by-query-selector.mjs)

</details>



The Site Adapter System enables ChatGPTBox to integrate seamlessly with different websites by providing site-specific configurations and custom behaviors. This system defines how the extension locates DOM elements, positions UI components, and handles website-specific functionality across search engines, social platforms, and content sites.

For information about the specific implementations of individual site adapters, see [Site-Specific Implementations](#6.2). For details about how these adapters are used by content scripts, see [Content Script Integration](#4.2).

## Architecture Overview

The Site Adapter System consists of a centralized configuration registry and optional site-specific initialization modules. The system maps website hostnames to configuration objects that define DOM element selectors and custom behaviors.

```mermaid
graph TB
    subgraph "Site Adapter System"
        CONFIG["config object<br/>(index.mjs)"]
        SELECTOR_GROUPS["Selector Groups"]
        ACTIONS["Site Actions"]
    end
    
    subgraph "Configuration Registry"
        INPUT_QUERY["inputQuery<br/>Search box selectors"]
        SIDEBAR_QUERY["sidebarContainerQuery<br/>Sidebar positioning"]
        APPEND_QUERY["appendContainerQuery<br/>Fallback positioning"]
        RESULTS_QUERY["resultsContainerQuery<br/>Results integration"]
    end
    
    subgraph "Site-Specific Modules"
        BAIDU_ADAPTER["baidu/index.mjs"]
        YOUTUBE_ADAPTER["youtube/index.mjs"]
        GITHUB_ADAPTER["github/index.mjs"]
        BRAVE_ADAPTER["brave/index.mjs"]
        BILIBILI_ADAPTER["bilibili/index.mjs"]
    end
    
    subgraph "Verification System"
        VERIFY_SCRIPT["verify-search-engine-configs.mjs"]
        DOM_TESTING["DOM Element Testing"]
        CONFIG_VALIDATION["Configuration Validation"]
    end
    
    CONFIG --> SELECTOR_GROUPS
    CONFIG --> ACTIONS
    
    SELECTOR_GROUPS --> INPUT_QUERY
    SELECTOR_GROUPS --> SIDEBAR_QUERY
    SELECTOR_GROUPS --> APPEND_QUERY
    SELECTOR_GROUPS --> RESULTS_QUERY
    
    ACTIONS --> BAIDU_ADAPTER
    ACTIONS --> YOUTUBE_ADAPTER
    ACTIONS --> GITHUB_ADAPTER
    ACTIONS --> BRAVE_ADAPTER
    ACTIONS --> BILIBILI_ADAPTER
    
    CONFIG --> VERIFY_SCRIPT
    VERIFY_SCRIPT --> DOM_TESTING
    VERIFY_SCRIPT --> CONFIG_VALIDATION
```

Sources: [src/content-script/site-adapters/index.mjs:1-218](), [.github/workflows/scripts/verify-search-engine-configs.mjs:1-91]()

## Configuration Structure

The core of the system is the `config` object which maps website hostnames to `SiteConfig` objects. Each configuration defines how ChatGPTBox should integrate with a specific website through CSS selectors and optional custom actions.

### Configuration Schema

```mermaid
graph LR
    subgraph "SiteConfig Object"
        SITE_CONFIG["SiteConfig"]
        INPUT_Q["inputQuery: string[] | function"]
        SIDEBAR_Q["sidebarContainerQuery: string[]"]
        APPEND_Q["appendContainerQuery: string[]"]
        RESULTS_Q["resultsContainerQuery: string[]"]
        ACTION_OBJ["action?: SiteConfigAction"]
    end
    
    subgraph "SiteConfigAction"
        INIT_FUNC["init: function"]
    end
    
    SITE_CONFIG --> INPUT_Q
    SITE_CONFIG --> SIDEBAR_Q
    SITE_CONFIG --> APPEND_Q
    SITE_CONFIG --> RESULTS_Q
    SITE_CONFIG --> ACTION_OBJ
    
    ACTION_OBJ --> INIT_FUNC
```

The configuration properties serve specific purposes:

| Property | Purpose | Example |
|----------|---------|---------|
| `inputQuery` | Locates search input elements for context extraction | `["input[name='q']", "textarea[name='q']"]` |
| `sidebarContainerQuery` | Primary positioning target (prepend child to) | `['#rhs']` |
| `appendContainerQuery` | Fallback positioning target if sidebar not found | `['#rcnt']` |
| `resultsContainerQuery` | Results area integration (prepend if `insertAtTop` is true) | `['#rso']` |
| `action.init` | Custom initialization function for the site | `duckduckgo.init` |

Sources: [src/content-script/site-adapters/index.mjs:17-31]()

## Selector Resolution Strategy

The system implements a hierarchical selector resolution strategy to handle different website layouts and responsive designs. Multiple selectors are provided as fallbacks to ensure compatibility across website updates. The utility `getPossibleElementByQuerySelector` is used to iterate through these arrays and return the first matching DOM element.

```mermaid
flowchart TD
    START["Website Detection"]
    HOSTNAME_MATCH["Match hostname to config"]
    
    subgraph "Selector Resolution (index.mjs)"
        TRY_SIDEBAR["Try sidebarContainerQuery selectors"]
        SIDEBAR_FOUND{"Sidebar element found?"}
        TRY_APPEND["Try appendContainerQuery selectors"]
        APPEND_FOUND{"Append element found?"}
        TRY_RESULTS["Try resultsContainerQuery selectors"]
        FALLBACK["Use fallback positioning"]
    end
    
    subgraph "Action Execution"
        CUSTOM_INIT["Execute action.init if exists"]
        GET_EL["getPossibleElementByQuerySelector"]
        COMPLETE["Positioning complete"]
    end
    
    START --> HOSTNAME_MATCH
    HOSTNAME_MATCH --> TRY_SIDEBAR
    TRY_SIDEBAR --> SIDEBAR_FOUND
    SIDEBAR_FOUND -->|Yes| CUSTOM_INIT
    SIDEBAR_FOUND -->|No| TRY_APPEND
    TRY_APPEND --> APPEND_FOUND
    APPEND_FOUND -->|Yes| CUSTOM_INIT
    APPEND_FOUND -->|No| TRY_RESULTS
    TRY_RESULTS --> FALLBACK
    FALLBACK --> CUSTOM_INIT
    CUSTOM_INIT --> GET_EL
    GET_EL --> COMPLETE
```

Sources: [src/content-script/site-adapters/index.mjs:32-218](), [src/utils/get-possible-element-by-query-selector.mjs:1-15]()

## Search Engine Configurations

The system supports a comprehensive range of search engines with specific selector configurations optimized for each platform's DOM structure.

### Major Search Engine Support

| Search Engine | Input Selector | Sidebar Selector | Append Selector |
|---------------|----------------|------------------|-----------------|
| Google | `input[name='q']`, `textarea[name='q']` | `#rhs` | `#rcnt` |
| Bing | `[name='q']` | `#b_context` | `[]` |
| DuckDuckGo | `input[name='q']` | `.js-react-sidebar`, `.react-results--sidebar` | `#links_wrapper` |
| Baidu | `input[id='kw']` | `#content_right` | `#container` |
| Yahoo | `input[name='p']` | `#right`, `.Contents__inner.Contents__inner--sub` | `#cols`, `#contents__wrap` |
| Brave | `input[name='q']` | `.sidebar` | `[]` |

### Complex Selector Examples

Some websites require sophisticated selector strategies to handle dynamic layouts:

```javascript
// DuckDuckGo with React components
sidebarContainerQuery: ['.js-react-sidebar', '.react-results--sidebar']

// Yahoo with multiple layout variants  
sidebarContainerQuery: ['#right', '.Contents__inner.Contents__inner--sub']
appendContainerQuery: ['#cols', '#contents__wrap']

// Presearch with complex CSS class names
sidebarContainerQuery: [
  'div.w-full.\\32 lg\\:flex.\\32 lg\\:flex-row-reverse.\\32 lg\\:justify-end > div.flex.flex-col > div.z-1'
]
```

Sources: [src/content-script/site-adapters/index.mjs:33-132]()

## Content Platform Adapters

Beyond search engines, the system supports content platforms like YouTube, GitHub, and social media sites through specialized adapters with custom input query handling and initialization logic.

### Platform-Specific Configurations

```mermaid
graph TB
    subgraph "Content Platforms"
        YOUTUBE["youtube<br/>Video platform"]
        GITHUB["github<br/>Code repository"]
        BILIBILI["bilibili<br/>Video platform"]
        REDDIT["reddit<br/>Social platform"]
        ZHIHU["zhihu<br/>Q&A platform"]
    end
    
    subgraph "Custom Input Queries"
        YT_INPUT["youtube.inputQuery<br/>Dynamic function"]
        GH_INPUT["github.inputQuery<br/>Dynamic function"]
        BB_INPUT["bilibili.inputQuery<br/>Dynamic function"]
        RD_INPUT["reddit.inputQuery<br/>Dynamic function"]
        ZH_INPUT["zhihu.inputQuery<br/>Dynamic function"]
    end
    
    subgraph "Custom Actions"
        YT_INIT["youtube.init"]
        GH_INIT["github.init"]
        BB_INIT["bilibili.init"]
        BRAVE_INIT["brave.init"]
        BAIDU_INIT["baidu.init"]
    end
    
    YOUTUBE --> YT_INPUT
    GITHUB --> GH_INPUT
    BILIBILI --> BB_INPUT
    REDDIT --> RD_INPUT
    ZHIHU --> ZH_INPUT
    
    YOUTUBE --> YT_INIT
    GITHUB --> GH_INIT
    BILIBILI --> BB_INIT
```

Sources: [src/content-script/site-adapters/index.mjs:133-217]()

## Core Content Extraction

The Site Adapter System is also utilized by `getCoreContentText` to extract the primary textual content of a page for summarization or context. It uses a specific set of `adapters` mapping site names to selectors, falling back to `@mozilla/readability` or a DOM traversal algorithm that finds the largest element.

| Site | Primary Selector |
|------|------------------|
| Google Search | `#search` |
| Google Scholar | `#gs_res_ccl_mid` |
| Wikipedia | `#mw-content-text` |
| CSDN | `#content_views` |

Sources: [src/utils/get-core-content-text.mjs:4-14, 59-105]()

## Configuration Verification Tooling

A comprehensive verification system (`verify-search-engine-configs.mjs`) validates site adapter configurations by testing actual website responses to ensure selectors remain functional as websites evolve.

### Verification Workflow

```mermaid
sequenceDiagram
    participant VS as "verify-search-engine-configs.mjs"
    participant FETCH as "node-fetch / global.fetch"
    participant DOM as "JSDOM Parser"
    participant CONFIG as "Site Config"
    
    VS->>CONFIG: Load site configurations
    VS->>FETCH: Request website URLs (e.g. google.com/search?q=hello)
    FETCH->>VS: Return HTML content
    VS->>DOM: Parse HTML with JSDOM
    
    loop For each query type (inputQuery, sidebarContainerQuery, etc.)
        VS->>DOM: Test selector queries (querySelector)
        DOM->>VS: Return element matches
        alt Element found
            VS->>VS: Log success
        else Element not found
            VS->>VS: Record error in errors string
        end
    end
    
    VS->>VS: Generate final report
```

The verification system tests multiple query types for both desktop and mobile configurations using specific headers:

| Query Type | Desktop Testing | Mobile Testing |
|------------|----------------|----------------|
| `inputQuery` | ✓ | ✓ |
| `sidebarContainerQuery` | ✓ | ✗ |
| `appendContainerQuery` | ✓ | ✗ |
| `resultsContainerQuery` | ✓ | ✓ |

Sources: [.github/workflows/scripts/verify-search-engine-configs.mjs:1-204]()

---

# Page: Site-Specific Implementations

# Site-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/content-script/site-adapters/arxiv/index.mjs](src/content-script/site-adapters/arxiv/index.mjs)
- [src/content-script/site-adapters/baidu/index.mjs](src/content-script/site-adapters/baidu/index.mjs)
- [src/content-script/site-adapters/bilibili/index.mjs](src/content-script/site-adapters/bilibili/index.mjs)
- [src/content-script/site-adapters/followin/index.mjs](src/content-script/site-adapters/followin/index.mjs)
- [src/content-script/site-adapters/github/index.mjs](src/content-script/site-adapters/github/index.mjs)
- [src/content-script/site-adapters/gitlab/index.mjs](src/content-script/site-adapters/gitlab/index.mjs)
- [src/content-script/site-adapters/juejin/index.mjs](src/content-script/site-adapters/juejin/index.mjs)
- [src/content-script/site-adapters/quora/index.mjs](src/content-script/site-adapters/quora/index.mjs)
- [src/content-script/site-adapters/reddit/index.mjs](src/content-script/site-adapters/reddit/index.mjs)
- [src/content-script/site-adapters/stackoverflow/index.mjs](src/content-script/site-adapters/stackoverflow/index.mjs)
- [src/content-script/site-adapters/weixin/index.mjs](src/content-script/site-adapters/weixin/index.mjs)
- [src/content-script/site-adapters/youtube/index.mjs](src/content-script/site-adapters/youtube/index.mjs)
- [src/content-script/site-adapters/zhihu/index.mjs](src/content-script/site-adapters/zhihu/index.mjs)
- [src/utils/crop-text.mjs](src/utils/crop-text.mjs)

</details>



This document covers the individual site adapter implementations for major platforms including YouTube, GitHub, Bilibili, Reddit, Arxiv, GitLab, Zhihu, StackOverflow, and others. These adapters provide website-specific integration logic, content extraction, and prompt generation tailored to each platform's unique structure and functionality.

For information about the overall site adapter architecture and configuration system, see [Site Adapter System](6.1). For details on how these adapters integrate with the content script system, see [Content Script Integration](4.2).

## Site Adapter Implementation Pattern

All site adapters follow a consistent implementation pattern with two primary functions: `init` for setup and lifecycle management, and `inputQuery` for content extraction and prompt generation.

### Adapter Interface to Code Entity Mapping

```mermaid
graph TB
    subgraph "Site Adapter Interface (Code Entities)"
        INIT["init(hostname, userConfig, getInput, mountComponent)"]
        INPUT_QUERY["inputQuery()"]
    end
    
    subgraph "Common Responsibilities"
        URL_MONITOR["URL Change Monitoring"]
        COMPONENT_MOUNT["Component Mounting"]
        CONTENT_EXTRACT["Content Extraction"]
        PROMPT_GEN["Prompt Generation"]
    end
    
    subgraph "Site-Specific Implementations"
        BILIBILI_IMPL["bilibili/index.mjs"]
        YOUTUBE_IMPL["youtube/index.mjs"] 
        GITHUB_IMPL["github/index.mjs"]
        BAIDU_IMPL["baidu/index.mjs"]
        REDDIT_IMPL["reddit/index.mjs"]
    end
    
    INIT --> URL_MONITOR
    INIT --> COMPONENT_MOUNT
    INPUT_QUERY --> CONTENT_EXTRACT
    INPUT_QUERY --> PROMPT_GEN
    
    URL_MONITOR --> BILIBILI_IMPL
    URL_MONITOR --> YOUTUBE_IMPL
    URL_MONITOR --> GITHUB_IMPL
    COMPONENT_MOUNT --> BAIDU_IMPL
    
    CONTENT_EXTRACT --> REDDIT_IMPL
    CONTENT_EXTRACT --> BILIBILI_IMPL
    CONTENT_EXTRACT --> YOUTUBE_IMPL
    CONTENT_EXTRACT --> GITHUB_IMPL
```

**Sources:** [src/content-script/site-adapters/bilibili/index.mjs:4-25](), [src/content-script/site-adapters/youtube/index.mjs:10-25](), [src/content-script/site-adapters/github/index.mjs:125-148](), [src/content-script/site-adapters/baidu/index.mjs:3-27](), [src/content-script/site-adapters/reddit/index.mjs:3-27]()

## Video Platform Adapters

### Bilibili Implementation

The Bilibili adapter handles Chinese video platform integration with subtitle extraction and video summarization capabilities. It excludes `bangumi` pages [src/content-script/site-adapters/bilibili/index.mjs:6-6]().

The adapter uses a multi-step process for subtitle extraction:

```mermaid
graph LR
    subgraph "Bilibili Video Processing"
        BVID["Extract bvid from pathname"]
        PAGELIST["Fetch /x/player/pagelist API"]
        CID["Extract cid from video list"]
        WBI["Fetch /x/player/wbi/v2 API"]
        SUBTITLE_URL["Extract subtitle_url"]
        SUBTITLE_DATA["Fetch subtitle content"]
        CROP["cropText() processing"]
    end
    
    BVID --> PAGELIST
    PAGELIST --> CID
    CID --> WBI
    WBI --> SUBTITLE_URL
    SUBTITLE_URL --> SUBTITLE_DATA
    SUBTITLE_DATA --> CROP
```

The implementation handles SSR (Server-Side Rendering) compatibility by waiting for `img.bili-avatar-img` to ensure proper page loading [src/content-script/site-adapters/bilibili/index.mjs:8-9](). URL changes are monitored using `setInterval` with `getVideoPath()` to detect navigation between video parts [src/content-script/site-adapters/bilibili/index.mjs:10-20]().

**Sources:** [src/content-script/site-adapters/bilibili/index.mjs:1-71]()

### YouTube Implementation

The YouTube adapter provides video summarization through subtitle extraction with authentication handling. It implements a sophisticated subtitle extraction process that handles YouTube's authentication requirements:

```mermaid
graph TB
    subgraph "YouTube Subtitle Extraction Logic"
        PAGE_FETCH["Fetch current page HTML"]
        SUBTITLE_URL["Extract timedtext URL from page source"]
        TITLE_EXTRACT["Extract video title"]
        POTOKEN_CHECK["Check performance entries for potoken"]
        BUTTON_CLICK["Trigger subtitle button clicks"]
        POTOKEN_EXTRACT["Extract potoken from network requests"] 
        SUBTITLE_FETCH["Fetch subtitles with potoken"]
        HTML_DECODE["replaceHtmlEntities() processing"]
    end
    
    PAGE_FETCH --> SUBTITLE_URL
    PAGE_FETCH --> TITLE_EXTRACT
    SUBTITLE_URL --> POTOKEN_CHECK
    POTOKEN_CHECK --> BUTTON_CLICK
    BUTTON_CLICK --> POTOKEN_EXTRACT
    POTOKEN_EXTRACT --> SUBTITLE_FETCH
    SUBTITLE_FETCH --> HTML_DECODE
```

The implementation includes a custom `replaceHtmlEntities` function for proper text decoding [src/content-script/site-adapters/youtube/index.mjs:5-8]() and handles YouTube's `potoken` authentication by monitoring network resource entries [src/content-script/site-adapters/youtube/index.mjs:44-62]().

**Sources:** [src/content-script/site-adapters/youtube/index.mjs:1-86]()

## Development Platform Adapters

### GitHub Implementation

The GitHub adapter provides comprehensive support for issues, pull requests, and commit patches.

| Content Type | Detection Method | Processing Function |
|--------------|------------------|-------------------|
| Pull Requests | `isPull()` regex match | `parseGitHubIssueData()` |
| Issues | `isIssue()` regex match | `parseGitHubIssueData()` |
| Patches | `getPatchUrl()` HEAD request | `getPatchData()` |

The `parseGitHubIssueData` function extracts comprehensive discussion data including timestamps, authors, and comment content [src/content-script/site-adapters/github/index.mjs:27-81](). The `createChatGPtSummaryPrompt` function generates different prompts for issues versus pull requests [src/content-script/site-adapters/github/index.mjs:83-123]().

**Sources:** [src/content-script/site-adapters/github/index.mjs:1-174]()

### GitLab Implementation

The GitLab adapter distinguishes between file browsing and commit analysis. If the URL contains `/blob`, it fetches the raw file content via `limitedFetch` for code analysis [src/content-script/site-adapters/gitlab/index.mjs:21-32](). Otherwise, it attempts to fetch a `.patch` file to summarize commit changes [src/content-script/site-adapters/gitlab/index.mjs:34-46]().

**Sources:** [src/content-script/site-adapters/gitlab/index.mjs:1-52]()

### StackOverflow Implementation

The StackOverflow adapter extracts the question title (`#question-header .question-hyperlink`), description (`.postcell .s-prose`), and the first two answers (`.answercell .s-prose`) [src/content-script/site-adapters/stackoverflow/index.mjs:6-14](). It prompts the AI to provide a direct solution and an overview of different approaches [src/content-script/site-adapters/stackoverflow/index.mjs:17-27]().

**Sources:** [src/content-script/site-adapters/stackoverflow/index.mjs:1-34]()

## Social and Knowledge Platforms

### Reddit Implementation

The Reddit adapter extracts the post title, description from `shreddit-post`, and comments from `shreddit-comment div.md` [src/content-script/site-adapters/reddit/index.mjs:6-14](). It generates a prompt asking for a summary of the discussion and an expert opinion [src/content-script/site-adapters/reddit/index.mjs:17-22]().

**Sources:** [src/content-script/site-adapters/reddit/index.mjs:1-28]()

### Zhihu Implementation

The Zhihu adapter handles both Q&A pages and Articles.
- For Q&A: It extracts the question title and description. If on a specific answer page, it extracts that answer; otherwise, it grabs the first 4 answers [src/content-script/site-adapters/zhihu/index.mjs:6-33]().
- For Articles: It extracts the `Post-Title` and `Post-RichText` content [src/content-script/site-adapters/zhihu/index.mjs:35-45]().

**Sources:** [src/content-script/site-adapters/zhihu/index.mjs:1-52]()

### Arxiv Implementation

The Arxiv adapter targets academic preprints, extracting the title, authors, and the abstract from the `blockquote.abstract` element [src/content-script/site-adapters/arxiv/index.mjs:6-8](). The prompt is tailored for academic analysis, focusing on findings, methodology, and conclusions [src/content-script/site-adapters/arxiv/index.mjs:11-19]().

**Sources:** [src/content-script/site-adapters/arxiv/index.mjs:1-25]()

### WeChat (Weixin) Implementation

The WeChat adapter extracts the article title (`#activity-name`), content (`#js_content`), and author (`#js_name`) [src/content-script/site-adapters/weixin/index.mjs:6-9](). It also repositions the sidebar QR code to prevent UI overlap [src/content-script/site-adapters/weixin/index.mjs:11-20]().

**Sources:** [src/content-script/site-adapters/weixin/index.mjs:1-35]()

## Search Platform Adapters

### Baidu Implementation

The Baidu adapter uses a `MutationObserver` on `#wrapper_wrapper` to detect when the `#container` element is added to the DOM, signaling that search results are ready for component mounting [src/content-script/site-adapters/baidu/index.mjs:6-21]().

**Sources:** [src/content-script/site-adapters/baidu/index.mjs:1-28]()

## Core Utilities for Adapters

### Prompt Length Management: `cropText`

Most adapters pass their generated prompts through the `cropText` utility to ensure they fit within the AI model's context window.

```mermaid
graph TD
    subgraph "cropText(text, maxLength, ...)"
        CONFIG["Get userConfig.cropText"]
        MODEL["Determine Model Name/Limit"]
        SPLIT["Split text by punctuation"]
        ENCODE["Calculate Tiktoken/Length"]
        CROP_LOGIC["Calculate Crop Step/Target"]
        JOIN["Reconstruct Cropped Text"]
    end
    
    CONFIG --> MODEL
    MODEL --> SPLIT
    SPLIT --> ENCODE
    ENCODE --> CROP_LOGIC
    CROP_LOGIC --> JOIN
```

The utility dynamically adjusts the `maxLength` based on the selected model's "k" value (e.g., 4k, 8k, 128k) and subtracts the `maxResponseTokenLength` to reserve space for the AI's output [src/utils/crop-text.mjs:41-51]().

**Sources:** [src/utils/crop-text.mjs:31-103]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ConversationCard/index.jsx](src/components/ConversationCard/index.jsx)
- [src/components/ConversationItem/index.jsx](src/components/ConversationItem/index.jsx)
- [src/components/InputBox/index.jsx](src/components/InputBox/index.jsx)
- [src/components/ReadButton/index.jsx](src/components/ReadButton/index.jsx)
- [src/components/index.mjs](src/components/index.mjs)
- [src/content-script/styles.scss](src/content-script/styles.scss)

</details>



This document covers the user interface components that make up the ChatGPTBox browser extension's visual and interactive elements. These components handle user interactions, display conversations, and provide the main interface between users and AI services.

For information about the underlying conversation logic and AI service integration, see [Conversation Interface](#4.3). For details about site-specific UI adaptations, see [Site Adaptations](#6).

## Component Architecture Overview

The ChatGPTBox UI is built using React (and Preact) components that follow a hierarchical structure. The main components handle different aspects of the user experience, from conversation display to text selection tools.

```mermaid
graph TD
    subgraph "Core UI Components"
        ConversationCard["ConversationCard<br/>Main chat interface"]
        FloatingToolbar["FloatingToolbar<br/>Selection tools & floating chat"]
        ConversationItem["ConversationItem<br/>Individual messages"]
        InputBox["InputBox<br/>Message input handling"]
        MarkdownRender["MarkdownRender<br/>Content display & rendering"]
    end
    
    subgraph "Utility Components"
        CopyButton["CopyButton<br/>Copy functionality"]
        ReadButton["ReadButton<br/>Text-to-speech"]
        DeleteButton["DeleteButton<br/>Clear conversations"]
        ConfirmButton["ConfirmButton<br/>Action confirmation"]
    end
    
    subgraph "UI State Management"
        useConfig["useConfig<br/>Configuration hook"]
        useClampWindowSize["useClampWindowSize<br/>Responsive sizing"]
    end
    
    ConversationCard --> ConversationItem
    ConversationCard --> InputBox
    ConversationCard --> DeleteButton
    ConversationItem --> MarkdownRender
    ConversationItem --> CopyButton
    ConversationItem --> ReadButton
    
    FloatingToolbar --> ConversationCard
    
    ConversationCard --> useConfig
    FloatingToolbar --> useClampWindowSize
```

**Sources:** [src/components/ConversationCard/index.jsx:1-52](), [src/components/ConversationItem/index.jsx:1-7](), [src/components/InputBox/index.jsx:1-13](), [src/components/index.mjs:1-11]()

## Sub-Topics and Details

The UI system is divided into three primary functional areas:

### [Floating Toolbar and Selection Tools](#7.1)
The `FloatingToolbar` component provides a context-sensitive interface that appears upon text selection. It handles the transition from a simple tool row to a full `ConversationCard` window. This section covers text selection listeners, the `DecisionCard` injection logic for search engines, and right-click menu integration.
*For details, see [Floating Toolbar and Selection Tools](#7.1).*

### [Input and Rendering Components](#7.2)
This section details how the extension processes and displays information. It covers the `InputBox` component with its complex resize logic [src/components/InputBox/index.jsx:108-154](), and the `MarkdownRender` system which handles syntax highlighting via `highlight.js` and mathematical notation via `KaTeX`. It also covers utility components like `CopyButton` and `ReadButton` [src/components/ReadButton/index.jsx:15-63]().
*For details, see [Input and Rendering Components](#7.2).*

### [Model Configuration Interface](#7.3)
The configuration UI allows users to manage multiple AI providers and API modes. This includes the `ApiModes.jsx` component used in the popup, model selection dropdowns in the `ConversationCard` [src/components/ConversationCard/index.jsx:97-109](), and the utilities for managing provider secrets and overrides.
*For details, see [Model Configuration Interface](#7.3).*

## ConversationCard - Main Chat Interface

The `ConversationCard` component serves as the primary conversation interface, handling the complete chat experience including message display, input, and session management. It manages a collection of `ConversationItemData` objects to represent the chat history [src/components/ConversationCard/index.jsx:57-69]().

### Core Structure and Interaction
The component establishes a connection to the background script via `Browser.runtime.connect()` to stream AI responses [src/components/ConversationCard/index.jsx:74](). It uses a `portMessageListener` to handle incoming chunks of text and update the UI state in real-time [src/components/ConversationCard/index.jsx:191-205]().

**Sources:** [src/components/ConversationCard/index.jsx:71-205]()

## ConversationItem - Message Display

The `ConversationItem` component renders individual messages within conversations, supporting three types: `question`, `answer`, and `error` [src/components/ConversationItem/index.jsx:23-91]().

### Utility Features
Each message type includes specific utility buttons:
- **Copy**: Copies message content, stripping internal HTML like `<hr/>` [src/components/ConversationItem/index.jsx:30]().
- **Read**: Text-to-speech functionality using `window.speechSynthesis` [src/components/ReadButton/index.jsx:13-15]().
- **Collapse/Expand**: Toggles message visibility to save vertical space [src/components/ConversationItem/index.jsx:32-48]().
- **Retry**: Triggers a re-generation for the last message [src/components/ConversationItem/index.jsx:60-64]().

**Sources:** [src/components/ConversationItem/index.jsx:19-126](), [src/components/ReadButton/index.jsx:1-63]()

## UI Styling and Theming

The extension uses a comprehensive SCSS-based styling system that supports `light`, `dark`, and `auto` themes [src/content-script/styles.scss:4-58]().

### Theme System
The styling system implements CSS custom properties (variables) to ensure consistent appearance across different browser environments and host websites.

```mermaid
graph LR
    subgraph "Theme Logic (styles.scss)"
        AutoTheme["[data-theme='auto']"]
        LightTheme["[data-theme='light']"]
        DarkTheme["[data-theme='dark']"]
    end
    
    subgraph "CSS Variables"
        FontColor["--font-color"]
        ThemeColor["--theme-color"]
        BorderColor["--theme-border-color"]
        CodeBg["--code-background-color"]
    end
    
    AutoTheme --> FontColor
    LightTheme --> FontColor
    DarkTheme --> FontColor
    
    FontColor --> MarkdownBody[".markdown-body"]
    ThemeColor --> GptInner[".gpt-inner"]
    BorderColor --> GptHeader[".gpt-header"]
```

**Sources:** [src/content-script/styles.scss:4-95]()

## InputBox and Resize Logic

The `InputBox` provides a specialized `textarea` for user queries. It features sophisticated resizing behavior:
- **Standard Resize**: Uses CSS `resize: vertical` for default behavior [src/components/InputBox/index.jsx:189]().
- **Controlled Resize**: Implements `handleResizePointerDown` and `handleResizePointerMove` for custom drag handles, ensuring the input does not overlap or hide the conversation history [src/components/InputBox/index.jsx:108-132]().
- **Keyboard Shortcuts**: Supports `Enter` to submit and `Shift + Enter` for new lines [src/components/InputBox/index.jsx:96-106]().

**Sources:** [src/components/InputBox/index.jsx:15-213](), [src/components/InputBox/resize.mjs:1-13]()

---

# Page: Floating Toolbar and Selection Tools

# Floating Toolbar and Selection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/commands.mjs](src/background/commands.mjs)
- [src/background/menus.mjs](src/background/menus.mjs)
- [src/components/DecisionCard/index.jsx](src/components/DecisionCard/index.jsx)
- [src/components/FloatingToolbar/index.jsx](src/components/FloatingToolbar/index.jsx)
- [src/content-script/index.jsx](src/content-script/index.jsx)
- [src/content-script/menu-tools/index.mjs](src/content-script/menu-tools/index.mjs)
- [src/content-script/selection-tools/index.mjs](src/content-script/selection-tools/index.mjs)
- [src/hooks/use-clamp-window-size.mjs](src/hooks/use-clamp-window-size.mjs)
- [src/hooks/use-window-size.mjs](src/hooks/use-window-size.mjs)
- [src/hooks/use-window-theme.mjs](src/hooks/use-window-theme.mjs)
- [src/popup/index.jsx](src/popup/index.jsx)
- [src/utils/get-client-position.mjs](src/utils/get-client-position.mjs)
- [src/utils/set-element-position-in-viewport.mjs](src/utils/set-element-position-in-viewport.mjs)

</details>



The floating toolbar system provides context-sensitive AI tools when users select text on web pages. It encompasses selection detection, a configurable set of AI actions (Selection Tools), and dynamic positioning logic that allows the toolbar to transform into a floating conversation window.

## System Architecture

The floating toolbar system operates as a bridge between text selection events and AI conversation interfaces. It is primarily managed by the `FloatingToolbar` component, which is injected into pages by the content script.

```mermaid
graph TB
    subgraph "Selection Layer"
        selection["Text Selection Event"]
        selectionchange["selectionchange listener"]
        getSelection["window.getSelection()"]
    end
    
    subgraph "FloatingToolbar Component [src/components/FloatingToolbar/index.jsx]"
        toolbar["FloatingToolbar"]
        toolsConfig["toolsConfig [src/content-script/selection-tools/index.mjs]"]
        activeTools["config.activeSelectionTools"]
        customTools["config.customSelectionTools"]
    end
    
    subgraph "Tool Logic"
        genPrompt["tool.genPrompt()"]
        builtinTools["Built-in Selection Tools"]
        customUserTools["Custom Selection Tools"]
    end
    
    subgraph "UI Presentation"
        convCard["ConversationCard [src/components/ConversationCard/index.jsx]"]
        decisionCard["DecisionCard [src/components/DecisionCard/index.jsx]"]
    end
    
    selection --> selectionchange
    selectionchange --> getSelection
    getSelection --> toolbar
    
    toolbar --> toolsConfig
    toolbar --> activeTools
    toolbar --> customTools
    
    toolsConfig --> builtinTools
    customTools --> customUserTools
    builtinTools --> genPrompt
    customUserTools --> genPrompt
    
    genPrompt --> convCard
    toolbar -- "State: triggered" --> convCard
```

Sources: [src/components/FloatingToolbar/index.jsx:13-174](), [src/content-script/selection-tools/index.mjs:39-132](), [src/content-script/index.jsx:111-147]()

## FloatingToolbar Component

The `FloatingToolbar` component manages two distinct states: a compact selection toolbar (icon row) and an expanded conversation window.

### State and Lifecycle
The component tracks the current selection, whether the AI prompt has been "triggered", and its physical position in the viewport.

| State Variable | Purpose | Definition |
|:---|:---|:---|
| `selection` | The raw text selected by the user. | [src/components/FloatingToolbar/index.jsx:15]() |
| `prompt` | The AI prompt generated by a selection tool. | [src/components/FloatingToolbar/index.jsx:16]() |
| `triggered` | Boolean flag indicating if the conversation UI should be shown. | [src/components/FloatingToolbar/index.jsx:17]() |
| `position` | The `{x, y}` coordinates of the toolbar/window. | [src/components/FloatingToolbar/index.jsx:20]() |

### Selection Handling
For mobile devices, the component attaches a `selectionchange` listener to the document to capture text selection, as traditional hover/click patterns differ from desktop [src/components/FloatingToolbar/index.jsx:38-48]().

## Selection Tools Index

The selection tools are defined in a central configuration that maps tool keys to icons and prompt generation functions.

### Built-in Selection Tools
Built-in tools use the `createGenPrompt` helper to construct consistent prompts, often including language preferences [src/content-script/selection-tools/index.mjs:14-37]().

| Tool Key | Label | Functionality |
|:---|:---|:---|
| `explain` | Explain | Explains content in simple terms [src/content-script/selection-tools/index.mjs:40-48](). |
| `translate` | Translate | Translates to preferred language [src/content-script/selection-tools/index.mjs:49-55](). |
| `summary` | Summary | Summarizes into a few sentences [src/content-script/selection-tools/index.mjs:80-88](). |
| `polish` | Polish | Corrects grammar and improves flow [src/content-script/selection-tools/index.mjs:89-96](). |
| `code` | Code Explain | Breaks down code logic step-by-step [src/content-script/selection-tools/index.mjs:114-122](). |

### Custom Selection Tools
Users can define their own tools in the settings. These are processed by replacing the `{{selection}}` placeholder in the user-provided prompt string [src/components/FloatingToolbar/index.jsx:147-153]().

Sources: [src/content-script/selection-tools/index.mjs:39-132](), [src/components/FloatingToolbar/index.jsx:141-154]()

## DecisionCard and Injection

When a page is loaded, the content script evaluates whether to inject a `DecisionCard` or a `FloatingToolbar` based on the `alwaysFloatingSidebar` configuration and the presence of a search query/question.

### Injection Logic
The `mountComponent` function in `src/content-script/index.jsx` handles the placement:
1. **Floating Sidebar**: If `alwaysFloatingSidebar` is enabled, it renders a `FloatingToolbar` at a fixed offset from the window edge [src/content-script/index.jsx:111-147]().
2. **DecisionCard**: If a search engine is detected, it renders a `DecisionCard` which decides whether to automatically trigger a conversation based on `triggerMode` (e.g., `always`, `manually`, or `questionMark`) [src/components/DecisionCard/index.jsx:73-103]().

```mermaid
graph LR
    subgraph "mountComponent [src/content-script/index.jsx]"
        checkConfig{"Check alwaysFloatingSidebar"}
        findTarget["Find Container (sidebar/results)"]
        renderFloating["Render FloatingToolbar"]
        renderDecision["Render DecisionCard"]
    end

    subgraph "DecisionCard Logic [src/components/DecisionCard/index.jsx]"
        triggerCheck{"Check triggerMode"}
        showManual["Show 'Ask ChatGPT' button"]
        showConv["Show ConversationCard"]
    end

    checkConfig -- "true" --> renderFloating
    checkConfig -- "false" --> findTarget
    findTarget --> renderDecision
    renderDecision --> triggerCheck
    triggerCheck -- "manually" --> showManual
    triggerCheck -- "always" --> showConv
```

Sources: [src/content-script/index.jsx:39-176](), [src/components/DecisionCard/index.jsx:9-116]()

## Right-Click Menu Integration

The extension integrates its tools into the browser's native context menu.

### Menu Construction
The `refreshMenu` function in the background script dynamically builds the context menu using `menuConfig` and the `selectionTools` list from `defaultConfig` [src/background/menus.mjs:110-152]().

### Menu Actions
When a menu item is clicked, `onClickMenu` determines the action:
- **Selection Tools**: Sends a `CREATE_CHAT` message to the content script [src/background/menus.mjs:61-68]().
- **Menu Tools**: Executes specific actions like `openSidePanel`, `openConversationPage`, or `summarizePage` [src/background/menus.mjs:69-102]().

### Menu Tools Index (`menu-tools/index.mjs`)
These tools are distinct from selection tools as they often perform browser-level actions:
- `summarizePage`: Uses `getCoreContentText()` to grab page content for a summary [src/content-script/menu-tools/index.mjs:13-18]().
- `openSidePanel`: Utilizes `chrome.sidePanel.open` (if available) [src/content-script/menu-tools/index.mjs:60-86]().
- `closeAllChats`: Sends a `CLOSE_CHATS` message to the active tab [src/content-script/menu-tools/index.mjs:87-105]().

Sources: [src/background/menus.mjs:7-109](), [src/content-script/menu-tools/index.mjs:6-106]()

## Positioning and Dragging

The `FloatingToolbar` uses `react-draggable` to allow users to reposition the conversation window.

1. **Viewport Constraints**: The `setElementPositionInViewport` utility ensures the window stays within the visible bounds of the browser [src/utils/set-element-position-in-viewport.mjs:1-7]().
2. **Virtual Position**: During a drag, a `virtualPosition` state is updated to provide immediate visual feedback [src/components/FloatingToolbar/index.jsx:59-61]().
3. **Commit Position**: On `onStop`, the `virtualPosition` is added to the base `position`, and the virtual offset is reset to zero to prevent jitter [src/components/FloatingToolbar/index.jsx:62-65]().

Sources: [src/components/FloatingToolbar/index.jsx:53-70](), [src/utils/set-element-position-in-viewport.mjs:1-7]()

---

# Page: Input and Rendering Components

# Input and Rendering Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ConversationCard/index.jsx](src/components/ConversationCard/index.jsx)
- [src/components/ConversationItem/index.jsx](src/components/ConversationItem/index.jsx)
- [src/components/CopyButton/index.jsx](src/components/CopyButton/index.jsx)
- [src/components/FeedbackForChatGPTWeb/index.jsx](src/components/FeedbackForChatGPTWeb/index.jsx)
- [src/components/InputBox/index.jsx](src/components/InputBox/index.jsx)
- [src/components/InputBox/resize.mjs](src/components/InputBox/resize.mjs)
- [src/components/MarkdownRender/Hyperlink.jsx](src/components/MarkdownRender/Hyperlink.jsx)
- [src/components/MarkdownRender/Pre.jsx](src/components/MarkdownRender/Pre.jsx)
- [src/components/MarkdownRender/markdown-without-katex.jsx](src/components/MarkdownRender/markdown-without-katex.jsx)
- [src/components/MarkdownRender/markdown.jsx](src/components/MarkdownRender/markdown.jsx)
- [src/components/MarkdownRender/mykatex.min.css](src/components/MarkdownRender/mykatex.min.css)
- [src/components/ReadButton/index.jsx](src/components/ReadButton/index.jsx)
- [src/components/index.mjs](src/components/index.mjs)
- [src/content-script/styles.scss](src/content-script/styles.scss)
- [src/utils/change-children-font-size.mjs](src/utils/change-children-font-size.mjs)

</details>



This section covers the core UI components responsible for user input collection and AI response rendering within the ChatGPTBox extension. These components handle the fundamental interaction loop between users and AI services, managing text input, submission workflows, and the sophisticated rendering of AI responses including markdown, mathematics, and special AI-specific content.

For information about the conversation management and higher-level chat interface, see [Conversation Interface](#4.3). For details about site-specific UI adaptations, see [Site Adaptations](#6).

## Component Architecture Overview

The input and rendering system consists of two primary components that work together to facilitate the user-AI interaction cycle:

```mermaid
graph TB
    subgraph "User Interaction Flow"
        USER["User Types Input"]
        SUBMIT["Input Submission"]
        AI_RESPONSE["AI Response Stream"]
        DISPLAY["Rendered Display"]
    end
    
    subgraph "InputBox Component"
        INPUT_COMP["InputBox"]
        TEXTAREA["textarea.interact-input"]
        SUBMIT_BTN["button.submit-button"]
        RESIZE_LOGIC["Resize Handling"]
        FOCUS_MGR["Focus Management"]
        KEY_HANDLER["handleKeyDownOrClick"]
    end
    
    subgraph "MarkdownRender System"
        MD_RENDER["MarkdownRender"]
        REACT_MD["ReactMarkdown"]
        PLUGINS["Remark/Rehype Plugins"]
        CUSTOM_COMP["Custom Components"]
        THINK_COMP["ThinkComponent"]
    end
    
    USER --> INPUT_COMP
    INPUT_COMP --> TEXTAREA
    INPUT_COMP --> SUBMIT_BTN
    INPUT_COMP --> RESIZE_LOGIC
    INPUT_COMP --> FOCUS_MGR
    SUBMIT_BTN --> KEY_HANDLER
    TEXTAREA --> KEY_HANDLER
    
    KEY_HANDLER --> SUBMIT
    SUBMIT --> AI_RESPONSE
    AI_RESPONSE --> MD_RENDER
    MD_RENDER --> REACT_MD
    REACT_MD --> PLUGINS
    REACT_MD --> CUSTOM_COMP
    CUSTOM_COMP --> THINK_COMP
    MD_RENDER --> DISPLAY
    
    style INPUT_COMP fill:#e1f5fe
    style MD_RENDER fill:#e8f5e8
    style THINK_COMP fill:#fff3e0
```

Sources: [src/components/InputBox/index.jsx:1-212](), [src/components/MarkdownRender/markdown.jsx:1-211]()

## InputBox Component

The `InputBox` component manages user text input with sophisticated interaction patterns including dynamic resizing, cross-platform compatibility, and dual-mode operation for both question submission and response interruption.

### Core Functionality

```mermaid
graph TB
    subgraph "InputBox Props Interface"
        ON_SUBMIT["onSubmit: func"]
        ENABLED["enabled: bool"]
        POST_MSG["postMessage: func"]
        REVERSE_DIR["reverseResizeDir: bool"]
    end
    
    subgraph "State Management"
        VALUE_STATE["value: useState"]
        INPUT_HEIGHT["inputHeight: useState"]
        MAX_HEIGHT["maxInputHeight: useState"]
        RESIZE_REF["resizedRef: useRef"]
        INPUT_REF["inputRef: useRef"]
    end
    
    subgraph "Interaction Logic"
        POINTER_HANDLER["handleResizePointerMove"]
        KEYBOARD_HANDLER["handleResizeKeyDown"]
        CLAMP_LOGIC["clampInputHeight"]
    end
    
    subgraph "Event Handling"
        KEY_DOWN["handleKeyDownOrClick"]
        SUBMIT_ACTION["onSubmit / postMessage(stop)"]
    end
    
    ON_SUBMIT --> KEY_DOWN
    ENABLED --> KEY_DOWN
    POST_MSG --> KEY_DOWN
    
    VALUE_STATE --> KEY_DOWN
    INPUT_REF --> KEY_DOWN
    
    POINTER_HANDLER --> INPUT_HEIGHT
    KEYBOARD_HANDLER --> INPUT_HEIGHT
    INPUT_HEIGHT --> CLAMP_LOGIC
    
    KEY_DOWN --> SUBMIT_ACTION
```

Sources: [src/components/InputBox/index.jsx:15-25](), [src/components/InputBox/index.jsx:94-106](), [src/components/InputBox/resize.mjs:8-32]()

### Resizing Logic

The component supports two resizing paradigms:
1.  **Standard Vertical Resize**: Uses standard CSS `resize: vertical` for simple environments [src/components/InputBox/index.jsx:189]().
2.  **Top-Handle Resize**: Used in panels where the input is at the bottom (e.g., Independent Panel). This uses `PointerCapture` and `setPointerCapture` to track movement and update `inputHeight` [src/components/InputBox/index.jsx:108-143]().

Key resize constants and constraints:
*   `DEFAULT_INPUT_HEIGHT`: 160px [src/components/InputBox/resize.mjs:1]()
*   `MIN_INPUT_HEIGHT`: 70px [src/components/InputBox/resize.mjs:2]()
*   `MIN_CONVERSATION_HEIGHT`: 80px (Ensures the message list remains visible) [src/components/InputBox/resize.mjs:3]()

### Input Processing

The `handleKeyDownOrClick` function manages dual-mode operation based on the `enabled` prop:
*   **Enabled Mode**: Submit user input on `Enter` (unless `Shift` is pressed) [src/components/InputBox/index.jsx:96-101]().
*   **Disabled Mode** (Generating): Send a stop signal `postMessage({ stop: true })` to interrupt the current AI generation [src/components/InputBox/index.jsx:103]().

## MarkdownRender System

The `MarkdownRender` component provides comprehensive markdown rendering with support for mathematics, syntax highlighting, and AI-specific content formatting.

### Plugin Architecture

The extension uses `react-markdown` with a suite of Remark and Rehype plugins to handle various syntax types:

| Plugin | Purpose | Source |
| :--- | :--- | :--- |
| `remarkMath` | Parses mathematical syntax ($...$ or $$...$$) | [src/components/MarkdownRender/markdown.jsx:181]() |
| `remarkGfm` | GitHub Flavored Markdown (tables, tasklists) | [src/components/MarkdownRender/markdown.jsx:181]() |
| `remarkBreaks` | Turns soft-line breaks into `<br>` | [src/components/MarkdownRender/markdown.jsx:181]() |
| `rehypeKatex` | Renders math using KaTeX | [src/components/MarkdownRender/markdown.jsx:183]() |
| `rehypeHighlight` | Syntax highlighting for code blocks | [src/components/MarkdownRender/markdown.jsx:186-192]() |
| `rehypeRaw` | Allows rendering of raw HTML within markdown | [src/components/MarkdownRender/markdown.jsx:184]() |

### Custom Component Mapping

The system overrides default HTML element rendering with custom React components:
*   **`a` (Hyperlink)**: Intercepts links to AI web interfaces (ChatGPT, Claude, Kimi) to open them via internal extension messaging [src/components/MarkdownRender/Hyperlink.jsx:11-31]().
*   **`pre` (Pre)**: Wraps code blocks with utility buttons (Copy) [src/components/MarkdownRender/markdown.jsx:196]().
*   **`think` (ThinkComponent)**: Handles the special `<think>` tags used by reasoning models (like DeepSeek) [src/components/MarkdownRender/markdown.jsx:197]().

## Utility Components

Several small components provide interactive features within the conversation items:

### CopyButton and ReadButton
*   **CopyButton**: Uses the clipboard API to copy content.
*   **ReadButton**: Interfaces with `window.speechSynthesis`. It selects a voice based on the user's `preferredLanguage` or browser locale (e.g., 'Microsoft Aria' for English, 'Xiaoyi' for Chinese) [src/components/ReadButton/index.jsx:20-47]().

### FeedbackForChatGPTWeb
Used specifically for ChatGPT Web mode to provide thumbs up/down feedback. It sends a `FEEDBACK` message to the background script containing the `conversation_id` and `message_id` [src/components/FeedbackForChatGPTWeb/index.jsx:11-41]().

### Hyperlink Handling
The `Hyperlink` component checks if a URL belongs to a supported AI service. If it does, it appends `chatgptbox_notification=true` and sends a `NEW_URL` message to the extension runtime instead of a standard browser navigation [src/components/MarkdownRender/Hyperlink.jsx:11-28]().

## Style Management

Styles are defined in `src/content-script/styles.scss`, which imports `highlight.js` themes and defines CSS variables for light/dark modes:
*   **Dark Mode**: Uses `github-dark.scss` for code and defines colors like `--theme-color: #202124` [src/content-script/styles.scss:32-44]().
*   **Light Mode**: Uses `github.scss` and defines colors like `--theme-color: #ffffff` [src/content-script/styles.scss:46-58]().

Sources: [src/components/ReadButton/index.jsx:1-63](), [src/components/MarkdownRender/Hyperlink.jsx:1-37](), [src/components/FeedbackForChatGPTWeb/index.jsx:7-61](), [src/content-script/styles.scss:1-58]()

---

# Page: Model Configuration Interface

# Model Configuration Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/content-script/site-adapters/brave/index.mjs](src/content-script/site-adapters/brave/index.mjs)
- [src/content-script/site-adapters/duckduckgo/index.mjs](src/content-script/site-adapters/duckduckgo/index.mjs)
- [src/popup/api-mode-config-utils.mjs](src/popup/api-mode-config-utils.mjs)
- [src/popup/sections/ApiModes.jsx](src/popup/sections/ApiModes.jsx)
- [src/popup/sections/api-modes-provider-utils.mjs](src/popup/sections/api-modes-provider-utils.mjs)
- [src/utils/index.mjs](src/utils/index.mjs)
- [src/utils/model-name-convert.mjs](src/utils/model-name-convert.mjs)
- [src/utils/wait-for-element-to-exist-and-select.mjs](src/utils/wait-for-element-to-exist-and-select.mjs)
- [tests/unit/popup/api-mode-config-utils.test.mjs](tests/unit/popup/api-mode-config-utils.test.mjs)
- [tests/unit/popup/api-modes-provider-utils.test.mjs](tests/unit/popup/api-modes-provider-utils.test.mjs)
- [tests/unit/utils/wait-for-element-to-exist-and-select.test.mjs](tests/unit/utils/wait-for-element-to-exist-and-select.test.mjs)

</details>



This document covers the model configuration interface system in ChatGPTBox, which enables users to configure and manage different AI model connections through the browser extension's popup interface. This includes the utilities for converting between model names and API modes, the user interface for creating and editing API configurations, provider secret management, and integration with the session management system.

For information about the core configuration system and default model definitions, see [Configuration System](3.2). For details about AI service implementations that use these configurations, see [AI Service Implementations](5).

## Model Name and API Mode System

The extension uses a dual representation system for model configurations: **model names** (simple string identifiers) and **API modes** (structured objects containing detailed configuration). This system allows both backward compatibility with simple model selections and advanced configuration of custom API endpoints.

```mermaid
graph TB
    subgraph "Model Representation Formats"
        ModelName["[modelName] (String)<br/>e.g. 'chatgptFree35'<br/>'azureOpenAi-deployment1'"]
        ApiMode["[apiMode] (Object)<br/>{groupName, itemName,<br/>isCustom, customName,<br/>customUrl, apiKey, providerId}"]
    end
    
    subgraph "Conversion Functions"
        modelNameToApiMode["modelNameToApiMode()"]
        apiModeToModelName["apiModeToModelName()"]
        modelNameToDesc["modelNameToDesc()"]
        modelNameToValue["modelNameToValue()"]
    end
    
    subgraph "Configuration Sources"
        Models["Models (config/index.mjs)<br/>Built-in model definitions"]
        ModelGroups["ModelGroups (config/index.mjs)<br/>Service group definitions"]
        CustomApiModes["config.customApiModes<br/>User-defined configurations"]
    end
    
    subgraph "Usage Contexts"
        SessionConfig["Session Configuration<br/>session.modelName<br/>session.apiMode"]
        UserConfig["User Configuration<br/>config.modelName<br/>config.apiMode"]
        ApiDispatch["API Service Dispatch<br/>executeApi routing"]
    end
    
    ModelName --> modelNameToApiMode
    ApiMode --> apiModeToModelName
    ModelName --> modelNameToDesc
    ModelName --> modelNameToValue
    
    Models --> modelNameToDesc
    ModelGroups --> modelNameToApiMode
    CustomApiModes --> ApiMode
    
    SessionConfig --> modelNameToApiMode
    UserConfig --> apiModeToModelName
    ApiDispatch --> modelNameToValue
```

The system supports both preset models defined in the configuration and custom models with user-specified parameters. Custom model names use a hyphen-separated format where the prefix identifies the service group and the suffix provides the custom identifier [src/utils/model-name-convert.mjs:36-51]().

**Sources:** [src/utils/model-name-convert.mjs:1-167]()

## Model Configuration Utilities

The `model-name-convert.mjs` module handles the conversion between different representation formats and extracts specific components from model identifiers.

### Core Conversion Functions

```mermaid
graph LR
    subgraph "Input Processing"
        InputModelName["modelName input<br/>'chatgptFree35-custom'"]
        InputApiMode["apiMode input<br/>{groupName: 'chatgptWebModelKeys'}"]
    end
    
    subgraph "Parsing Functions"
        isCustomModelName["isCustomModelName()<br/>checks for hyphen separator"]
        modelNameToPresetPart["modelNameToPresetPart()<br/>extracts service identifier"]
        modelNameToCustomPart["modelNameToCustomPart()<br/>extracts custom suffix"]
    end
    
    subgraph "Conversion Functions"
        modelNameToApiMode2["modelNameToApiMode()<br/>creates structured object"]
        apiModeToModelName2["apiModeToModelName()<br/>creates string identifier"]
        modelNameToDesc2["modelNameToDesc()<br/>generates display text"]
        modelNameToValue2["modelNameToValue()<br/>extracts API value"]
    end
    
    subgraph "Validation Functions"
        isApiModeSelected["isApiModeSelected()<br/>compares configurations"]
        getModelNameGroup["getModelNameGroup()<br/>finds service group"]
    end
    
    InputModelName --> isCustomModelName
    InputModelName --> modelNameToPresetPart
    InputModelName --> modelNameToCustomPart
    InputModelName --> modelNameToApiMode2
    InputApiMode --> apiModeToModelName2
    
    modelNameToPresetPart --> modelNameToDesc2
    modelNameToCustomPart --> modelNameToValue2
    
    modelNameToApiMode2 --> isApiModeSelected
```

| Function | Purpose | Example Input | Example Output |
|----------|---------|---------------|----------------|
| `isCustomModelName()` | Detect custom model names | `"chatgptFree35-fast"` | `true` |
| `modelNameToPresetPart()` | Extract service identifier | `"azureOpenAi-deployment1"` | `"azureOpenAi"` |
| `modelNameToCustomPart()` | Extract custom suffix | `"ollama-llama2"` | `"llama2"` |
| `modelNameToDesc()` | Generate display text | `"chatgptFree35"` | `"ChatGPT (GPT-3.5)"` |
| `modelNameToValue()` | Extract API value | `"chatgptPlus4-turbo"` | `"turbo"` |

**Sources:** [src/utils/model-name-convert.mjs:26-166](), [src/utils/index.mjs:22-22]()

## API Modes Management Interface

The `ApiModes.jsx` component provides the user interface for configuring and managing API modes in the browser extension's popup. It supports a "Provider" abstraction for OpenAI-compatible services, allowing shared API keys and base URLs across multiple model entries [src/popup/sections/ApiModes.jsx:81-85]().

### Component Architecture and Data Flow

```mermaid
graph TB
    subgraph "ApiModes Component (UI Layer)"
        ApiModesUI["[ApiModes.jsx]"]
        ProviderEditor["[Provider Editor]<br/>Manages Base URL/Key"]
        ApiModeEditor["[ApiMode Editor]<br/>Manages Model Selection"]
    end
    
    subgraph "Provider Management (Logic Layer)"
        applyPendingChanges["applyPendingProviderChanges()"]
        createProviderId["createProviderId()"]
        validateEndpoint["validateProviderEndpointDraft()"]
    end
    
    subgraph "Configuration Persistence"
        buildUpdate["buildApiModeListConfigUpdate()"]
        persistUpdate["persistApiModeConfigUpdate()"]
        storage["Browser.storage.local"]
    end
    
    ApiModesUI --> ProviderEditor
    ApiModesUI --> ApiModeEditor
    ProviderEditor --> validateEndpoint
    ProviderEditor --> applyPendingChanges
    ApiModesUI --> buildUpdate
    buildUpdate --> persistUpdate
    persistUpdate --> storage
```

### Provider and Secret Management
The interface manages `customOpenAIProviders`, which are shared configuration entities [src/popup/sections/ApiModes.jsx:103](). 
- **Provider Reference Checks**: The UI prevents deletion of providers currently referenced by active API modes or active chat sessions to prevent broken conversations [src/popup/sections/api-modes-provider-utils.mjs:324-338]().
- **Normalization**: Provider IDs are normalized to lowercase alphanumeric strings with hyphens to ensure consistent lookup [src/popup/sections/api-modes-provider-utils.mjs:21-26]().
- **Endpoint Validation**: The system validates that custom endpoints are full URLs (e.g., ending in `/v1/chat/completions`) and rejects native Ollama paths to ensure compatibility with the extension's API client [src/popup/sections/api-modes-provider-utils.mjs:41-43](), [src/popup/sections/api-modes-provider-utils.mjs:213-225]().

**Sources:** [src/popup/sections/ApiModes.jsx:75-198](), [src/popup/sections/api-modes-provider-utils.mjs:102-194](), [src/popup/api-mode-config-utils.mjs:5-23]()

## Atomic Configuration Updates

Updates to the API mode list are handled atomically via `buildApiModeListConfigUpdate` and `expandApiModeListConfigUpdate`. This ensures that when a user enables or disables a mode, the selection state (`modelName` and `apiMode`) is patched correctly if the currently selected mode is the one being disabled [src/popup/api-mode-config-utils.mjs:25-36]().

```javascript
// Example of a selection patch when a mode is disabled
export function getSelectionPatchWhenApiModeDisabled(apiMode, apiModes, config) {
  if (!isApiModeSelected(apiMode, config)) return {}

  const fallbackConfig = { ...config, apiMode: null }
  const hasFallback = apiModes.some((candidate) => isApiModeSelected(candidate, fallbackConfig))
  
  return {
    modelName: hasFallback ? config.modelName : 'customModel',
    apiMode: null,
  }
}
```

**Sources:** [src/popup/api-mode-config-utils.mjs:1-60](), [tests/unit/popup/api-mode-config-utils.test.mjs:15-113]()

## Session Integration

The model configuration system integrates with session management to ensure that conversation contexts maintain their associated AI model settings. The extension monitors `Browser.storage.onChanged` for session updates to refresh reference counts for custom providers [src/popup/sections/ApiModes.jsx:112-141]().

Sessions inherit the current model configuration from user settings but can be individually modified. The `getReferencedCustomProviderIdsFromSessions` utility scans all stored sessions to identify which custom providers are "in use," preventing accidental deletion of credentials needed for existing chat history [src/popup/sections/api-modes-provider-utils.mjs:300-318]().

**Sources:** [src/popup/sections/ApiModes.jsx:112-141](), [src/popup/sections/api-modes-provider-utils.mjs:274-318](), [tests/unit/popup/api-modes-provider-utils.test.mjs:190-204]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/_locales/de/main.json](src/_locales/de/main.json)
- [src/_locales/en/main.json](src/_locales/en/main.json)
- [src/_locales/es/main.json](src/_locales/es/main.json)
- [src/_locales/fr/main.json](src/_locales/fr/main.json)
- [src/_locales/i18n-react.mjs](src/_locales/i18n-react.mjs)
- [src/_locales/i18n.mjs](src/_locales/i18n.mjs)
- [src/_locales/in/main.json](src/_locales/in/main.json)
- [src/_locales/it/main.json](src/_locales/it/main.json)
- [src/_locales/ja/main.json](src/_locales/ja/main.json)
- [src/_locales/ko/main.json](src/_locales/ko/main.json)
- [src/_locales/pt/main.json](src/_locales/pt/main.json)
- [src/_locales/resources.mjs](src/_locales/resources.mjs)
- [src/_locales/ru/main.json](src/_locales/ru/main.json)
- [src/_locales/tr/main.json](src/_locales/tr/main.json)
- [src/_locales/zh-hans/main.json](src/_locales/zh-hans/main.json)
- [src/_locales/zh-hant/main.json](src/_locales/zh-hant/main.json)
- [src/config/language.mjs](src/config/language.mjs)

</details>



This document covers the multi-language support system in ChatGPTBox, including the localization file structure, available translations, and the utility functions that bridge raw JSON strings to the UI components.

## Localization System Architecture

The ChatGPTBox extension implements internationalization through a structured localization system using JSON translation files organized by language code directories. It leverages both the standard browser `i18n` API and custom React-friendly wrappers for consistent string consumption.

### Translation File Structure

```mermaid
graph TB
    subgraph "Localization Directory Structure"
        LOCALES["src/_locales/"]
        RESOURCES["resources.mjs<br/>Translation Bundle"]
        I18N_MJS["i18n.mjs<br/>Core Utility"]
        I18N_REACT["i18n-react.mjs<br/>React Hooks"]
        
        EN["en/main.json<br/>English (Base)"]
        DE["de/main.json<br/>German"]
        JA["ja/main.json<br/>Japanese"]  
        IN["in/main.json<br/>Indonesian"]
        ZH_HANS["zh-hans/main.json<br/>Simplified Chinese"]
        ZH_HANT["zh-hant/main.json<br/>Traditional Chinese"]
    end
    
    subgraph "Translation Categories"
        UI_SECTIONS["UI Section Labels<br/>General, Advanced, Sites"]
        ACTIONS["User Actions<br/>Ask ChatGPT, New Chat, Settings"]
        ERRORS["Error Messages<br/>UNAUTHORIZED, Rate limit"]
        MODELS["Model Names<br/>ChatGPT (Web), Claude.ai (Web)"]
        SETTINGS["Settings Options<br/>Always, Manually, Auto"]
    end
    
    LOCALES --> EN
    LOCALES --> DE
    LOCALES --> JA
    LOCALES --> IN
    LOCALES --> ZH_HANS
    LOCALES --> ZH_HANT
    LOCALES --> RESOURCES
    
    RESOURCES --> I18N_MJS
    I18N_MJS --> I18N_REACT
    
    EN --> UI_SECTIONS
    EN --> ACTIONS
    EN --> ERRORS
    EN --> MODELS
    EN --> SETTINGS
```

**Sources:** [src/_locales/en/main.json:1-164](), [src/_locales/de/main.json:1-163](), [src/_locales/ja/main.json:1-163](), [src/_locales/in/main.json:1-163](), [src/_locales/zh-hans/main.json:1-170](), [src/_locales/zh-hant/main.json:1-165](), [src/_locales/resources.mjs:1-10]()

### Translation Key Categories

The localization system organizes translations into several functional categories:

| Category | Example Keys | Purpose |
|----------|--------------|---------|
| **UI Sections** | `"General"`, `"Advanced"`, `"Sites"`, `"Selection Tools"` | Main navigation and section headers [src/_locales/en/main.json:2-5]() |
| **Actions** | `"Ask ChatGPT"`, `"New Chat"`, `"Save Conversation"`, `"Retry"` | User interaction buttons and commands [src/_locales/en/main.json:29-95]() |
| **Error Messages** | `"UNAUTHORIZED"`, `"Rate limit"`, `"Exceeded quota"` | System error and status messages [src/_locales/en/main.json:45-136]() |
| **Model Names** | `"ChatGPT (Web)"`, `"Claude.ai (Web)"`, `"Bing (Web)"` | AI service provider labels [src/_locales/en/main.json:73-83]() |
| **Settings** | `"Always"`, `"Manually"`, `"Auto"`, `"Light"`, `"Dark"` | Configuration option labels [src/_locales/en/main.json:67-72]() |
| **Prompts** | `"Type your question here"`, `"Waiting for response..."` | User interface prompts and status text [src/_locales/en/main.json:27-40]() |

## Available Languages

ChatGPTBox supports a wide array of languages. The `Preferred Language` setting [src/config/language.mjs:1-25]() allows users to override the browser's default locale.

### Language Support Matrix

| Code | Language | Key Count (Approx) |
|------|----------|--------------------|
| `en` | English (Base) | 164 [src/_locales/en/main.json]() |
| `zh-hans` | 简体中文 (Simplified Chinese) | 170 [src/_locales/zh-hans/main.json]() |
| `zh-hant` | 繁體中文 (Traditional Chinese) | 165 [src/_locales/zh-hant/main.json]() |
| `de` | Deutsch (German) | 163 [src/_locales/de/main.json]() |
| `ja` | 日本語 (Japanese) | 163 [src/_locales/ja/main.json]() |
| `in` | Bahasa Indonesia (Indonesian) | 163 [src/_locales/in/main.json]() |
| `es` | Español (Spanish) | 163 [src/_locales/es/main.json]() |
| `fr` | Français (French) | 163 [src/_locales/fr/main.json]() |
| `it` | Italiano (Italian) | 163 [src/_locales/it/main.json]() |
| `ko` | 한국어 (Korean) | 163 [src/_locales/ko/main.json]() |
| `pt` | Português (Portuguese) | 163 [src/_locales/pt/main.json]() |
| `ru` | Русский (Russian) | 163 [src/_locales/ru/main.json]() |
| `tr` | Türkçe (Turkish) | 163 [src/_locales/tr/main.json]() |

**Sources:** [src/_locales/resources.mjs:1-10](), [src/config/language.mjs:1-25]()

## Translation Integration Utilities

The extension uses two primary utility files to handle translations across different contexts (background scripts vs. React UI).

### i18n.mjs: Core Translation Logic

This module provides the base `t()` function. It first attempts to use `browser.i18n.getMessage()` for standard extension localization. If the extension environment is unavailable (e.g., in certain build contexts or standalone pages), it falls back to the `resources.mjs` bundle.

*   **`t(key)`**: The primary translation function. [src/_locales/i18n.mjs:1-15]()
*   **Data Flow**: `key` -> `browser.i18n.getMessage(key)` -> `resources[lang][key]` (Fallback).

### i18n-react.mjs: React Hook Integration

To ensure the UI updates when the user changes their language preference, the extension uses a React-specific wrapper.

*   **`useTranslation()`**: A hook that provides the `t` function and current language state. [src/_locales/i18n-react.mjs:1-10]()
*   **Integration**: It consumes the `language` configuration from `getUserConfig()` to determine which resource bundle to prioritize.

```mermaid
flowchart TD
    subgraph "Translation Consumption Flow"
        CONFIG["getUserConfig().language<br/>src/config/language.mjs"]
        HOOK["useTranslation()<br/>src/_locales/i18n-react.mjs"]
        CORE_T["t(key)<br/>src/_locales/i18n.mjs"]
        BROWSER_API["browser.i18n.getMessage()"]
        RESOURCES["resources.mjs bundle"]
    end
    
    subgraph "UI Components"
        CONV_CARD["ConversationCard.jsx"]
        SETTINGS["Settings.jsx"]
    end
    
    CONFIG --> HOOK
    HOOK --> CORE_T
    CORE_T --> BROWSER_API
    BROWSER_API -- "If Empty" --> RESOURCES
    CORE_T --> CONV_CARD
    CORE_T --> SETTINGS
```

**Sources:** [src/_locales/i18n.mjs:1-15](), [src/_locales/i18n-react.mjs:1-10](), [src/config/language.mjs:1-25]()

## Error and Model Localization Details

### Authentication Error Messages

The system provides localized error messages for common authentication and API issues:

| Key | English | 简体中文 |
|-----|---------|---------|
| `UNAUTHORIZED` | `"UNAUTHORIZED"` | `"未授权"` |
| `Exceeded quota` | `"You exceeded your current quota..."` | `"余额不足或过期..."` |
| `Rate limit` | `"Rate limit exceeded..."` | `"请求频率过高"` |
| `Bing CaptchaChallenge` | `"You must pass Bing's verification..."` | `"你必须通过必应的验证..."` |

**Sources:** [src/_locales/en/main.json:45-136](), [src/_locales/zh-hans/main.json:45-130]()

### AI Service Provider Names

| Service | Key | Localized (zh-hans) |
|---------|-----|--------------------|
| ChatGPT Web | `"ChatGPT (Web)"` | `"ChatGPT (网页版)"` |
| Claude Web | `"Claude.ai (Web)"` | `"Claude.ai (网页版)"` |
| Kimi Web | `"Kimi.Moonshot (Web)"` | `"Kimi.Moonshot (网页版)"` |
| Gemini Web | `"Gemini (Web)"` | `"Gemini (网页版)"` |

**Sources:** [src/_locales/en/main.json:73-164](), [src/_locales/zh-hans/main.json:73-168]()

### Extended Model Contexts (zh-hans)

The Simplified Chinese translation includes specific keys for various model variants used in the provider registry:
*   `"Kimi.Moonshot (网页版, 100k)"` [src/_locales/zh-hans/main.json:166]()
*   `"ChatGLM (GLM4Air, 性价比, 128k)"` [src/_locales/zh-hans/main.json:163]()
*   `"ChatGLM (Emohaa, 专业情绪咨询)"` [src/_locales/zh-hans/main.json:167]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-tests.yml](.github/workflows/pr-tests.yml)
- [.github/workflows/pre-release-build.yml](.github/workflows/pre-release-build.yml)
- [.github/workflows/tagged-release.yml](.github/workflows/tagged-release.yml)
- [.github/workflows/verify-configs.yml](.github/workflows/verify-configs.yml)
- [.nvmrc](.nvmrc)
- [AGENTS.md](AGENTS.md)
- [CURRENT_CHANGE.md](CURRENT_CHANGE.md)
- [build.mjs](build.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides essential information for developers working on the ChatGPTBox browser extension codebase. It covers the development environment setup, build system, project structure, and development workflows.

For architectural overview and component interactions, see [Architecture](#3). For detailed implementation of specific systems, refer to [Core Components](#4) and [AI Service Implementations](#5).

## Development Environment Setup

ChatGPTBox uses a modern JavaScript development stack with Webpack as the build system and supports multiple browser platforms.

### Prerequisites

The project requires Node.js 22 or higher for development and build processes [package.json:4-5](). The build system supports multiple target browsers:

- **Chromium-based browsers**: Chrome, Edge, Opera (Manifest V3) [src/manifest.json]()
- **Firefox**: Standard Firefox extension format (Manifest V2) [src/manifest.v2.json]()
- **Safari**: macOS-specific build with Xcode integration [package.json:8](), [safari/build.sh]()

### Package Management

The project uses npm with a lockfile for dependency management. Key development dependencies include:

| Category | Dependencies |
|----------|-------------|
| Build System | `webpack`, `esbuild`, `babel-loader`, `css-loader`, `sass-loader` |
| Code Quality | `eslint`, `prettier`, `pre-commit` |
| Testing | `c8` (coverage), `jsdom` |
| Bundling | `archiver`, `fs-extra` |

**Sources:** [package.json:1-112](), [package-lock.json:1-92]()

## Build System Architecture

The build system is centered around `build.mjs`, which orchestrates Webpack to produce various browser-specific artifacts.

```mermaid
graph TB
    SRC["src/"]
    BUILD_SCRIPT["build.mjs"]
    WEBPACK["webpack.run()"]
    
    subgraph "Build Targets (build/)"
        CHROMIUM["chromium/ (MV3)"]
        FIREFOX["firefox/ (MV2)"] 
        SAFARI["safari.dmg"]
        CHROMIUM_LITE["chromium-without-katex-and-tiktoken/"]
        FIREFOX_LITE["firefox-without-katex-and-tiktoken/"]
    end
    
    subgraph "Code Entities"
        CS["content-script.js"]
        BG["background.js"]
        POP["popup.js"]
    end
    
    SRC --> BUILD_SCRIPT
    BUILD_SCRIPT --> WEBPACK
    WEBPACK --> CHROMIUM
    WEBPACK --> FIREFOX
    WEBPACK --> SAFARI
    WEBPACK --> CHROMIUM_LITE
    WEBPACK --> FIREFOX_LITE
    
    CHROMIUM --> CS
    CHROMIUM --> BG
    CHROMIUM --> POP
```

The build system provides several npm scripts for different development scenarios:

| Script | Purpose | Environment |
|--------|---------|-------------|
| `npm run dev` | Development build with watch mode [package.json:9]() | Development |
| `npm run build` | Production build for all platforms [package.json:7]() | Production |
| `npm run build:safari` | Safari-specific build with macOS tooling [package.json:8]() | Production |
| `npm run analyze` | Bundle analysis for optimization [package.json:10]() | Development |
| `npm run lint` | Code linting with ESLint [package.json:11]() | Development |
| `npm run pretty` | Code formatting with Prettier [package.json:15]() | Development |

**Sources:** [build.mjs:119-210](), [package.json:6-25](), [AGENTS.md:9-40]()

## Development Workflow

### Code Quality Pipeline

The project implements automated code quality checks through pre-commit hooks defined in `package.json` [package.json:26-30]():

```mermaid
graph LR
    COMMIT["git commit"]
    PRETTIER["prettier --write"]
    STAGE["git add"]
    LINT["eslint"]
    SUCCESS["Commit Success"]
    
    COMMIT --> PRETTIER
    PRETTIER --> STAGE
    STAGE --> LINT
    LINT --> SUCCESS
```

### Build Performance Options

Developers can tune the build process using environment variables in `build.mjs`:
- `BUILD_PARALLEL`: Toggles parallel build of production variants [build.mjs:31]().
- `BUILD_THREAD`: Controls `thread-loader` for Babel parallelism [build.mjs:82]().
- `BUILD_CACHE_COMPRESSION`: Webpack filesystem cache compression settings [build.mjs:42]().

**Sources:** [build.mjs:18-85](), [AGENTS.md:20-39]()

## Release Process

### Automated Release Pipeline

The release process is fully automated through GitHub Actions when version tags (e.g., `v2.6.1`) are pushed or manually triggered.

```mermaid
graph TB
    TAG["git push tag v*"]
    TRIGGER["tagged-release.yml"]
    
    subgraph "Release Steps"
        UPDATE_VERSION["Update manifest versions"]
        GH_RELEASE["gh release create"]
        BUILD_ALL["npm run build"]
        UPLOAD_ASSETS["gh release upload"]
        SUBMIT["npm run release:submit"]
    end
    
    TAG --> TRIGGER
    TRIGGER --> UPDATE_VERSION
    UPDATE_VERSION --> GH_RELEASE
    GH_RELEASE --> BUILD_ALL
    BUILD_ALL --> UPLOAD_ASSETS
    UPLOAD_ASSETS --> SUBMIT
```

### Version Management

Version numbers are automatically synchronized across multiple manifest files during the release workflow:
- `src/manifest.json` (Manifest V3) [.github/workflows/tagged-release.yml:60-67]()
- `src/manifest.v2.json` (Manifest V2) [.github/workflows/tagged-release.yml:68-75]()

**Sources:** [.github/workflows/tagged-release.yml:1-137](), [CURRENT_CHANGE.md:1-26]()

## Testing Infrastructure

The project utilizes a custom test runner setup involving `browser-shim.mjs` to simulate extension environments.

| Component | Description |
|-----------|-------------|
| **Unit Tests** | Located in `tests/`, covering utils, config, and services [package.json:12](). |
| **Coverage** | Managed via `c8`, reporting to `badges/coverage.json` [package.json:13](). |
| **CI Integration** | `pr-tests.yml` runs tests on every pull request [ .github/workflows/pr-tests.yml:1-48](). |

**Sources:** [package.json:12-13](), [.github/workflows/pr-tests.yml:34-48]()

## Detailed Development Guides

For deeper technical details, please refer to the following child pages:

- **[Project Structure and Dependencies](#9.1)**: Details on directory layout, `package.json` dependencies, and module aliasing.
- **[Build System and Release Process](#9.2)**: In-depth look at `build.mjs`, GitHub Action workflows, and store submission scripts.
- **[Testing Infrastructure](#9.3)**: Documentation on writing unit tests, the browser shim, and coverage reporting.

---

# Page: Project Structure and Dependencies

# Project Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.prettierignore](.prettierignore)
- [.prettierrc](.prettierrc)
- [AGENTS.md](AGENTS.md)
- [LICENSE](LICENSE)
- [build.mjs](build.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/content-script/site-adapters/brave/index.mjs](src/content-script/site-adapters/brave/index.mjs)
- [src/content-script/site-adapters/duckduckgo/index.mjs](src/content-script/site-adapters/duckduckgo/index.mjs)
- [src/fonts/SLXVc1nY6HkvangtZmpQdkhzfH5lkSscQyyS4J0.woff2](src/fonts/SLXVc1nY6HkvangtZmpQdkhzfH5lkSscQyyS4J0.woff2)
- [src/fonts/SLXVc1nY6HkvangtZmpQdkhzfH5lkSscRiyS.woff2](src/fonts/SLXVc1nY6HkvangtZmpQdkhzfH5lkSscRiyS.woff2)
- [src/fonts/SLXVc1nY6HkvangtZmpQdkhzfH5lkSscSCyS4J0.woff2](src/fonts/SLXVc1nY6HkvangtZmpQdkhzfH5lkSscSCyS4J0.woff2)
- [src/fonts/styles.css](src/fonts/styles.css)
- [src/utils/fetch-bg.mjs](src/utils/fetch-bg.mjs)
- [src/utils/index.mjs](src/utils/index.mjs)
- [src/utils/wait-for-element-to-exist-and-select.mjs](src/utils/wait-for-element-to-exist-and-select.mjs)
- [tests/unit/utils/fetch-bg.test.mjs](tests/unit/utils/fetch-bg.test.mjs)
- [tests/unit/utils/wait-for-element-to-exist-and-select.test.mjs](tests/unit/utils/wait-for-element-to-exist-and-select.test.mjs)

</details>



This document covers the project organization, build system configuration, and dependency management for the ChatGPTBox browser extension. It provides a technical overview of how the codebase is structured and what external libraries and tools are required for development and runtime operation.

For information about the high-level system architecture, see [Architecture](#3). For details about the build process and release workflow, see [Build System and Release Process](#9.2).

## Project Overview

ChatGPTBox is organized as a modern JavaScript browser extension built with Preact/React and bundled using Webpack. The project follows a modular architecture with distinct components for background processing, content script injection, popup interface, and internationalization support.

```mermaid
graph TB
    subgraph "Project_Root"
        PJ["package.json<br/>Project Configuration"]
        BM["build.mjs<br/>Build Script"]
        PL["package-lock.json<br/>Dependency Lock"]
    end
    
    subgraph "Source_Code"
        SRC["src/"]
        BG["src/background/<br/>Background Scripts"]
        CS["src/content-script/<br/>Content Scripts"]
        POP["src/popup/<br/>Popup Interface"]
        LOC["src/_locales/<br/>Internationalization"]
        UTIL["src/utils/<br/>Utility Modules"]
    end
    
    subgraph "Build_Artifacts"
        DIST["build/"]
        CHROM["build/chromium/"]
        FF["build/firefox/"]
    end
    
    subgraph "Development_Tools"
        GH[".github/workflows/"]
        TESTS["tests/<br/>Unit & Integration Tests"]
    end
    
    PJ --> BM
    BM --> SRC
    SRC --> BG
    SRC --> CS
    SRC --> POP
    SRC --> LOC
    SRC --> UTIL
    BM --> DIST
    DIST --> CHROM
    DIST --> FF
```

**Sources**: [package.json:1-112](), [build.mjs:1-12](), [AGENTS.md:40-52]()

## Build System Architecture

The build system is orchestrated through a custom Node.js script (`build.mjs`) using Webpack 5. It supports parallel builds for different browser targets and utilizes `esbuild-loader` for high-performance minification.

### Build Configuration and Environment
The build process is controlled via environment variables defined in `build.mjs`:
*   `BUILD_PARALLEL`: Toggles parallel variant building [build.mjs:31]().
*   `BUILD_THREAD`: Controls `thread-loader` for Babel parallelism [build.mjs:82]().
*   `BUILD_CACHE_COMPRESSION`: Configures Webpack filesystem cache compression [build.mjs:42]().
*   `BUILD_RESOLVE_SYMLINKS`: Opt-in for symlink resolution in linked development [build.mjs:84]().

### Build Pipeline
The `runWebpack` function handles the core bundling logic, supporting specific variants such as `no-katex` or `minimal` [build.mjs:119-144]().

```mermaid
graph LR
    subgraph "Entry_Points"
        CS_IDX["content-script/index.jsx"]
        BG_IDX["background/index.mjs"]
        POP_IDX["popup/index.jsx"]
        PANEL_IDX["pages/IndependentPanel/index.jsx"]
    end
    
    subgraph "Processing_Layer"
        WEBPACK["Webpack 5"]
        ESBUILD["EsbuildPlugin<br/>Minification"]
        SASS["sass-embedded<br/>Styles"]
        BABEL["babel-loader<br/>JSX Transform"]
    end
    
    subgraph "Output_Variants"
        CHROM_V3["build/chromium/<br/>Manifest V3"]
        FF_V2["build/firefox/<br/>Manifest V2"]
        MIN_BUILD["build/chromium-without-katex..."]
    end
    
    CS_IDX & BG_IDX & POP_IDX & PANEL_IDX --> WEBPACK
    WEBPACK --> BABEL & SASS
    BABEL & SASS --> ESBUILD
    ESBUILD --> CHROM_V3 & FF_V2 & MIN_BUILD
```

**Sources**: [build.mjs:146-168](), [build.mjs:188-199](), [AGENTS.md:22-38]()

## Runtime Dependencies

The extension relies on several categories of runtime dependencies for UI rendering, AI service integration, and browser compatibility.

### UI Framework: Preact/React Aliasing
To optimize bundle size, the project uses Preact but aliases React calls to `preact/compat`.
*   `preact`: Core UI library [package.json:49]().
*   `react`: Aliased to `npm:@preact/compat@^17.1.2` [package.json:53]().
*   `react-dom`: Aliased to `npm:@preact/compat@^17.1.2` [package.json:55]().

### AI and Text Processing
| Package | Version | Purpose |
|---------|---------|---------|
| `@mozilla/readability` | `^0.6.0` | DOM content extraction for summaries [package.json:33]() |
| `gpt-3-encoder` | `^1.1.4` | Token estimation for prompt management [package.json:42]() |
| `katex` | `^0.16.11` | Math formula rendering [package.json:46]() |
| `react-markdown` | `^8.0.7` | Markdown message rendering [package.json:58]() |
| `jsonwebtoken` | `9.0.2` | Auth token handling for AI providers [package.json:45]() |

### Browser Polyfills and Assets
*   `webextension-polyfill`: Provides a promise-based wrapper for cross-browser extension API support (Chrome/Firefox/Edge) [package.json:70]().
*   **Font Assets**: The project bundles local font files (e.g., `.woff2` files) in `src/fonts/` to ensure consistent UI appearance without external requests [src/fonts/styles.css:1-5]().

**Sources**: [package.json:31-71](), [src/fonts/SLXVc1nY6HkvangtZmpQdkhzfH5lkSscQyyS4J0.woff2:1]()

## Utility Module Overview

The `src/utils/` directory contains core helper functions used across background and content scripts.

### Key Utility Functions
*   `fetchBg`: A wrapper around `Browser.runtime.sendMessage` that offloads network requests to the background script to bypass CORS and CSP restrictions [src/utils/fetch-bg.mjs:8-32]().
*   `waitForElementToExistAndSelect`: Uses `MutationObserver` to detect when specific DOM elements (like search results) are injected, allowing site adapters to mount the UI [src/utils/wait-for-element-to-exist-and-select.mjs:1-29]().
*   `waitForSiteAdapterElement`: A specialized version of the above with a 5-second timeout for site-specific integrations [src/utils/wait-for-element-to-exist-and-select.mjs:31-33]().

```mermaid
sequenceDiagram
    participant CS as Content Script
    participant Util as src/utils/fetch-bg.mjs
    participant BG as Background Script
    
    CS->>Util: fetchBg(url, init)
    Util->>BG: Browser.runtime.sendMessage({type: "FETCH"})
    Note over BG: background/index.mjs handles FETCH
    BG-->>Util: [response, error]
    Util->>CS: Promise<Response>
```

**Sources**: [src/utils/index.mjs:1-23](), [src/utils/fetch-bg.mjs:8-32](), [src/content-script/site-adapters/brave/index.mjs:11]()

## Development Workflow

### Dependency Management
The project requires Node.js >= 22 [package.json:4]().
*   `npm ci`: Clean installation of dependencies.
*   `npm run dev`: Starts Webpack in watch mode [package.json:9]().
*   `npm run lint`: Executes ESLint with React plugin [package.json:11]().

### Testing Infrastructure
Unit tests are located in `tests/unit/` and use the native Node.js test runner.
*   `tests/setup/browser-shim.mjs`: Provides a mock environment for browser-specific APIs during testing [package.json:12]().
*   `c8`: Used for code coverage reporting [package.json:83]().

**Sources**: [package.json:6-25](), [tests/unit/utils/fetch-bg.test.mjs:20-50](), [tests/unit/utils/wait-for-element-to-exist-and-select.test.mjs:47-63]()

---

# Page: Build System and Release Process

# Build System and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/edge-api-key-expiry.yml](.github/workflows/edge-api-key-expiry.yml)
- [.github/workflows/firefox-metadata.yml](.github/workflows/firefox-metadata.yml)
- [.github/workflows/pr-tests.yml](.github/workflows/pr-tests.yml)
- [.github/workflows/pre-release-build.yml](.github/workflows/pre-release-build.yml)
- [.github/workflows/scripts/update-coverage-badge.mjs](.github/workflows/scripts/update-coverage-badge.mjs)
- [.github/workflows/tagged-release.yml](.github/workflows/tagged-release.yml)
- [.github/workflows/verify-configs.yml](.github/workflows/verify-configs.yml)
- [.gitignore](.gitignore)
- [.nvmrc](.nvmrc)
- [AGENTS.md](AGENTS.md)
- [CURRENT_CHANGE.md](CURRENT_CHANGE.md)
- [SOURCE_CODE_REVIEW.md](SOURCE_CODE_REVIEW.md)
- [badges/coverage.json](badges/coverage.json)
- [build.mjs](build.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [safari/appdmg.json](safari/appdmg.json)
- [safari/build.sh](safari/build.sh)
- [scripts/check-edge-api-key-expiry.mjs](scripts/check-edge-api-key-expiry.mjs)
- [scripts/create-firefox-sources-zip.mjs](scripts/create-firefox-sources-zip.mjs)
- [scripts/submit-stores.mjs](scripts/submit-stores.mjs)
- [scripts/update-firefox-metadata.mjs](scripts/update-firefox-metadata.mjs)
- [tests/unit/release/check-edge-api-key-expiry.test.mjs](tests/unit/release/check-edge-api-key-expiry.test.mjs)
- [tests/unit/release/create-firefox-sources-zip.test.mjs](tests/unit/release/create-firefox-sources-zip.test.mjs)
- [tests/unit/release/submit-stores.test.mjs](tests/unit/release/submit-stores.test.mjs)
- [tests/unit/release/update-firefox-metadata.test.mjs](tests/unit/release/update-firefox-metadata.test.mjs)

</details>



This document details the build system architecture, release workflows, and maintenance scripts for ChatGPTBox. The system is designed to produce cross-browser extension packages while managing complex dependencies like KaTeX and Tiktoken.

## Build System (build.mjs)

The build system is centered around `build.mjs`, a custom execution script that orchestrates Webpack to generate multiple extension variants.

### Core Build Architecture
The build system uses a multi-threaded approach to handle heavy compilation tasks, such as Babel transformations and CSS processing.

```mermaid
graph TD
    subgraph "Execution Layer [build.mjs]"
        ENTRY["build.mjs Entry"]
        ENV_PARSER["getBooleanEnv / parseThreadWorkerCount"]
        SASS_IMPL["getSassImplementation (sass-embedded)"]
    end

    subgraph "Webpack Configuration [runWebpack]"
        WP_COMPILER["webpack() Instance"]
        FS_CACHE["Filesystem Cache (webpack-variantId)"]
        ESBUILD_OPT["EsbuildPlugin (JS/CSS Minify)"]
        THREAD_POOL["thread-loader (Worker Pool)"]
    end

    subgraph "Output Variants"
        CHROMIUM["build/chromium"]
        FIREFOX["build/firefox"]
        MINIMAL["build/*-without-katex-and-tiktoken"]
    end

    ENTRY --> ENV_PARSER
    ENV_PARSER --> WP_COMPILER
    SASS_IMPL --> WP_COMPILER
    WP_COMPILER --> FS_CACHE
    WP_COMPILER --> THREAD_POOL
    THREAD_POOL --> ESBUILD_OPT
    ESBUILD_OPT --> CHROMIUM
    ESBUILD_OPT --> FIREFOX
    ESBUILD_OPT --> MINIMAL
```
**Sources:** [build.mjs:15-42](), [build.mjs:119-145](), [build.mjs:171-187](), [build.mjs:191-198]()

### Build Performance Tuning
The build system exposes several environment variables to control performance and resource usage:
*   `BUILD_PARALLEL`: Toggles parallel building of production variants (Default: `true`) [build.mjs:31]().
*   `BUILD_THREAD`: Enables `thread-loader` for parallelizing Babel/loader tasks (Default: `true`) [build.mjs:82]().
*   `BUILD_THREAD_WORKERS`: Sets the number of worker threads, capped by CPU count [build.mjs:67]().
*   `BUILD_CACHE_COMPRESSION`: Configures Webpack filesystem cache compression (`gzip`, `brotli`, or `false`) [build.mjs:42]().

### Variant Generation Logic
The `runWebpack` function handles the logic for including or excluding heavy dependencies like KaTeX and Tiktoken based on the `isWithoutKatex` and `isWithoutTiktoken` flags [build.mjs:119-133]().

## Release Workflows

### Tagged Release Process (`tagged-release.yml`)
Triggered by pushing a version tag (e.g., `v2.6.1`), this workflow automates the entire distribution pipeline.

1.  **Version Synchronization**: Extracts the version from the tag and updates `src/manifest.json` and `src/manifest.v2.json` [.github/workflows/tagged-release.yml:51-75]().
2.  **Asset Compilation**: Runs `npm run build` and `npm run build:safari` [.github/workflows/tagged-release.yml:89-93]().
3.  **Source Archiving**: Generates a ZIP of source code specifically for Firefox reviewer requirements using `scripts/create-firefox-sources-zip.mjs` [package.json:20](), [.github/workflows/tagged-release.yml:95]().
4.  **GitHub Release**: Creates a draft release using `CURRENT_CHANGE.md` as the body and uploads all `.zip` and `.dmg` artifacts [.github/workflows/tagged-release.yml:85-104]().
5.  **Store Submission**: Executes `scripts/submit-stores.mjs` to push to Chrome, Firefox, and Edge stores [package.json:21](), [.github/workflows/tagged-release.yml:105-116]().

### Pre-release Workflow (`pre-release-build.yml`)
Triggered manually via `workflow_dispatch`, this workflow generates development builds labeled as "latest" with a `prerelease: true` flag [.github/workflows/pre-release-build.yml:3-72](). It utilizes a Webpack filesystem cache stored in GitHub Actions to speed up repeated builds [.github/workflows/pre-release-build.yml:32-40]().

## Maintenance and Submission Scripts

### Store Submission (`submit-stores.mjs`)
This script manages the API interactions with various browser web stores. It requires environment variables for credentials (e.g., `CHROME_CLIENT_SECRET`, `FIREFOX_JWT_SECRET`, `EDGE_API_KEY`) [.github/workflows/tagged-release.yml:118-132]().

### Firefox Metadata (`update-firefox-metadata.mjs`)
Used to update extension metadata on AMO (Add-ons for Firefox) without necessarily pushing a new binary [package.json:23](), [.github/workflows/firefox-metadata.yml:29-43]().

### Edge API Key Expiry (`check-edge-api-key-expiry.mjs`)
A scheduled task runs every Monday to check if the `EDGE_API_KEY` is nearing its expiration date, preventing silent failures in the release pipeline [package.json:24](), [.github/workflows/edge-api-key-expiry.yml:3-26]().

### Safari Build (`safari/build.sh`)
Safari builds are unique as they require a macOS environment with Xcode and the `appdmg` utility [package.json:8](), [.github/workflows/tagged-release.yml:33-48](). The process involves signing the app bundle and packaging it into a `.dmg` [.github/workflows/pr-tests.yml:69-85]().

## Quality Assurance and Metrics

### Test Coverage Badges
The project tracks test coverage and automatically updates a badge in the repository.
1.  `npm run test:coverage` runs `c8` and outputs a `json-summary` [package.json:13]().
2.  `.github/workflows/scripts/update-coverage-badge.mjs` parses the results and updates `badges/coverage.json` [badges/coverage.json:1-6](), [.github/workflows/pr-tests.yml:102]().
3.  The CI bot commits the updated badge back to the `master` branch [.github/workflows/pr-tests.yml:113-121]().

### Configuration Verification
The `verify-configs.yml` workflow runs `scripts/verify-search-engine-configs.mjs` daily to ensure that site-specific adapters and search engine injection patterns remain valid [package.json:19](), [.github/workflows/verify-configs.yml:3-18]().

### Changelog Management
The `CURRENT_CHANGE.md` file acts as a staging area for the next release's notes. It is consumed by the `tagged-release` workflow to populate the GitHub Release description [CURRENT_CHANGE.md:1-26](), [.github/workflows/tagged-release.yml:87]().

```mermaid
graph LR
    subgraph "Change Tracking"
        CC_MD["CURRENT_CHANGE.md"]
        COMMIT_MSG["Git Commit Messages"]
    end

    subgraph "CI/CD Pipeline"
        TR_YML["tagged-release.yml"]
        COV_JS["update-coverage-badge.mjs"]
    end

    subgraph "External Assets"
        GH_REL["GitHub Release Body"]
        BADGE["badges/coverage.json"]
    end

    CC_MD --> TR_YML
    TR_YML --> GH_REL
    COV_JS --> BADGE
```
**Sources:** [CURRENT_CHANGE.md:5-25](), [.github/workflows/tagged-release.yml:87](), [.github/workflows/scripts/update-coverage-badge.mjs]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/scripts/update-coverage-badge.mjs](.github/workflows/scripts/update-coverage-badge.mjs)
- [.gitignore](.gitignore)
- [badges/coverage.json](badges/coverage.json)
- [src/background/redact.mjs](src/background/redact.mjs)
- [src/config/model-key-migrations.mjs](src/config/model-key-migrations.mjs)
- [src/popup/sections/import-data-cleanup.mjs](src/popup/sections/import-data-cleanup.mjs)
- [src/services/apis/openai-token-params.mjs](src/services/apis/openai-token-params.mjs)
- [src/services/local-session.mjs](src/services/local-session.mjs)
- [src/utils/limited-fetch.mjs](src/utils/limited-fetch.mjs)
- [tests/setup/browser-shim.mjs](tests/setup/browser-shim.mjs)
- [tests/setup/jsx-loader-hooks.mjs](tests/setup/jsx-loader-hooks.mjs)
- [tests/unit/background/redact.test.mjs](tests/unit/background/redact.test.mjs)
- [tests/unit/config/config-predicates.test.mjs](tests/unit/config/config-predicates.test.mjs)
- [tests/unit/config/migrate-user-config.test.mjs](tests/unit/config/migrate-user-config.test.mjs)
- [tests/unit/config/user-config.test.mjs](tests/unit/config/user-config.test.mjs)
- [tests/unit/content-script/selection-tools.test.mjs](tests/unit/content-script/selection-tools.test.mjs)
- [tests/unit/helpers/port.mjs](tests/unit/helpers/port.mjs)
- [tests/unit/helpers/sse-response.mjs](tests/unit/helpers/sse-response.mjs)
- [tests/unit/popup/import-data-cleanup.test.mjs](tests/unit/popup/import-data-cleanup.test.mjs)
- [tests/unit/services/apis/azure-openai-api.test.mjs](tests/unit/services/apis/azure-openai-api.test.mjs)
- [tests/unit/services/apis/custom-api.test.mjs](tests/unit/services/apis/custom-api.test.mjs)
- [tests/unit/services/apis/openai-api-compat.test.mjs](tests/unit/services/apis/openai-api-compat.test.mjs)
- [tests/unit/services/apis/openai-token-params.test.mjs](tests/unit/services/apis/openai-token-params.test.mjs)
- [tests/unit/services/apis/shared.test.mjs](tests/unit/services/apis/shared.test.mjs)
- [tests/unit/services/handle-port-error.test.mjs](tests/unit/services/handle-port-error.test.mjs)
- [tests/unit/services/local-session.test.mjs](tests/unit/services/local-session.test.mjs)
- [tests/unit/services/wrappers-register.test.mjs](tests/unit/services/wrappers-register.test.mjs)
- [tests/unit/setup/browser-shim.test.mjs](tests/unit/setup/browser-shim.test.mjs)
- [tests/unit/utils/basic-guards.test.mjs](tests/unit/utils/basic-guards.test.mjs)
- [tests/unit/utils/browser-detection.test.mjs](tests/unit/utils/browser-detection.test.mjs)
- [tests/unit/utils/fetch-sse.test.mjs](tests/unit/utils/fetch-sse.test.mjs)
- [tests/unit/utils/get-client-position.test.mjs](tests/unit/utils/get-client-position.test.mjs)
- [tests/unit/utils/get-core-content-text.test.mjs](tests/unit/utils/get-core-content-text.test.mjs)
- [tests/unit/utils/get-possible-element-by-query-selector.test.mjs](tests/unit/utils/get-possible-element-by-query-selector.test.mjs)
- [tests/unit/utils/limited-fetch.test.mjs](tests/unit/utils/limited-fetch.test.mjs)
- [tests/unit/utils/model-name-convert.test.mjs](tests/unit/utils/model-name-convert.test.mjs)
- [tests/unit/utils/set-element-position-in-viewport.test.mjs](tests/unit/utils/set-element-position-in-viewport.test.mjs)

</details>



The ChatGPTBox testing infrastructure provides a robust environment for verifying the extension's complex logic, including configuration migrations, AI service integrations, and utility functions. It leverages the native Node.js test runner combined with specialized shims to simulate a browser environment.

## Test Environment Setup

The codebase utilizes a custom setup to handle the unique requirements of a browser extension running in a Node.js environment.

### Browser Shim
Since the tests run in Node.js, the `globalThis` object is augmented with a browser-like environment. The `tests/setup/browser-shim.mjs` provides a comprehensive mock of the `chrome` and `webextension-polyfill` APIs.

*   **Storage Simulation**: It includes a `replaceStorage` method and `clearStorage` to manage state between tests [tests/unit/services/apis/openai-api-compat.test.mjs:30-31, 64-64]().
*   **Port Communication**: A `createFakePort` helper simulates the `chrome.runtime.Port` interface, allowing tests to verify message passing between background and content scripts [tests/unit/helpers/port.mjs:1-11]().
*   **Cookie Management**: The shim includes a `cookieJar` to simulate browser cookie storage for session-based AI providers [tests/unit/services/wrappers-register.test.mjs:19-38]().

### JSX and Module Loading
To support Preact/React components and modern ESM features, the infrastructure uses:
*   **jsx-loader-hooks**: A Node.js loader hook (`tests/setup/jsx-loader-hooks.mjs`) that enables the direct execution of `.jsx` and `.mjs` files without a heavy pre-compilation step.

## Test Patterns and Data Flow

The infrastructure follows a pattern of mocking external dependencies (like AI APIs) while exercising the core logic of the extension.

### AI Service Testing (SSE Aggregation)
A critical part of the testing infrastructure is verifying the Server-Sent Events (SSE) aggregation logic used for streaming AI responses.

```mermaid
graph TD
    subgraph "Test Execution Space"
        T["Test Case"] -->|"1. Setup Storage/Mock Fetch"| BS["Browser Shim"]
        T -->|"2. Call Service Function"| API["openai-api.mjs"]
    end

    subgraph "Code Entity Space"
        API -->|"3. Request SSE"| F["globalThis.fetch (Mocked)"]
        F -->|"4. Yield Chunks"| MSR["createMockSseResponse"]
        MSR -->|"5. SSE Data"| API
        API -->|"6. Aggregate Deltas"| P["FakePort.postMessage"]
    end

    subgraph "Verification"
        P -->|"7. Assert postedMessages"| T
    end
```
Sources: [tests/unit/services/apis/openai-api-compat.test.mjs:67-129](), [tests/unit/helpers/sse-response.mjs:1-12]()

### Configuration and Migration Testing
Testing the configuration system ensures that user settings are correctly migrated across versions and that model predicates correctly identify providers.

*   **Predicate Testing**: Verifies that functions like `isUsingChatgptApiModel` correctly identify model strings [tests/unit/config/config-predicates.test.mjs:132-137]().
*   **Migration Testing**: Simulates old storage states and verifies that `getUserConfig` correctly promotes legacy keys to the new provider-based architecture [tests/unit/config/migrate-user-config.test.mjs:35-58]().

## Key Test Areas

### 1. Configuration (`src/config`)
Tests verify the schema versioning and the complex model-key migration logic.
*   **Canonicalization**: Ensures legacy model names (e.g., `chatgptFree4o`) are mapped to current internal identifiers [tests/unit/config/config-predicates.test.mjs:90-95]().
*   **Import/Export**: The `import-data-cleanup.mjs` logic is tested to ensure that importing an old backup file correctly normalizes data before writing to storage [tests/unit/popup/import-data-cleanup.test.mjs:114-171]().

### 2. AI Services (`src/services/apis`)
Tests cover the dispatching and execution of API requests.
*   **Token Parameters**: `getChatCompletionsTokenParams` is tested against various model patterns to ensure the correct field (`max_tokens` vs `max_completion_tokens`) is sent to OpenAI [tests/unit/services/apis/openai-token-params.test.mjs:5-21]().
*   **Provider Registry**: Verifies that the system correctly resolves the appropriate request handler based on the `providerId` [tests/unit/config/migrate-user-config.test.mjs:9-9]().

### 3. Utilities (`src/utils`)
*   **Limited Fetch**: A specialized utility `limitedFetch` is tested to ensure it correctly truncates and aborts requests that exceed byte limits, preventing memory exhaustion [tests/unit/utils/limited-fetch.test.mjs:90-102]().
*   **Model Name Conversion**: Functions like `apiModeToModelName` and `modelNameToApiMode` are tested for round-trip consistency, especially for custom providers [tests/unit/utils/model-name-convert.test.mjs:22-31]().

## Coverage Reporting

The project tracks test coverage to ensure critical paths are exercised. Coverage data is generated during CI and summarized in a badge.

| Metric | Status | Source |
| :--- | :--- | :--- |
| **Current Coverage** | ~40.95% | [badges/coverage.json:4-4]() |
| **CI Script** | `update-coverage-badge.mjs` | [.github/workflows/scripts/update-coverage-badge.mjs]() |

## Infrastructure Diagram: Service Dispatch

This diagram illustrates how a test exercises the flow from a message port to the AI provider implementation.

```mermaid
sequenceDiagram
    participant T as Test (Node.js)
    participant W as wrappers.mjs (registerPortListener)
    participant PR as provider-registry.mjs
    participant API as openai-api.mjs (Handler)

    T->>W: triggerConnect(fakePort)
    T->>T: fakePort.emitMessage({ session })
    W->>W: claimLatestPortSessionRequest()
    W->>PR: resolveOpenAICompatibleRequest(session)
    PR-->>W: Returns API Handler
    W->>API: generateAnswersWithOpenAiApiCompat(port, question, session)
    API->>T: fetch (Mocked)
    API->>T: port.postMessage({ answer, done })
```
Sources: [tests/unit/services/wrappers-register.test.mjs:93-117](), [src/services/apis/provider-registry.mjs:9-9](), [tests/unit/services/apis/openai-api-compat.test.mjs:67-129]()

Sources:
- [tests/setup/browser-shim.mjs]()
- [tests/setup/jsx-loader-hooks.mjs]()
- [tests/unit/helpers/port.mjs:1-11]()
- [tests/unit/helpers/sse-response.mjs:1-12]()
- [tests/unit/services/apis/openai-api-compat.test.mjs:30-129]()
- [tests/unit/services/apis/openai-token-params.test.mjs:5-21]()
- [tests/unit/config/config-predicates.test.mjs:90-137]()
- [tests/unit/config/migrate-user-config.test.mjs:35-58]()
- [tests/unit/popup/import-data-cleanup.test.mjs:114-171]()
- [tests/unit/utils/limited-fetch.test.mjs:90-102]()
- [tests/unit/utils/model-name-convert.test.mjs:22-31]()
- [badges/coverage.json:4-4]()

---

# Page: Glossary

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