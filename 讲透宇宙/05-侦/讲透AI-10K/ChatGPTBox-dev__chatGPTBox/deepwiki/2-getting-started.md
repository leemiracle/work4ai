<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTBox-dev/chatGPTBox · page 2 Getting Started · fetched 2026-11-19 -->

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

