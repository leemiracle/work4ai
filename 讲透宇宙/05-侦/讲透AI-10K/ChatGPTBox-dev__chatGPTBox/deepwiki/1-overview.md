<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTBox-dev/chatGPTBox · page 1 Overview · fetched 2026-11-19 -->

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

