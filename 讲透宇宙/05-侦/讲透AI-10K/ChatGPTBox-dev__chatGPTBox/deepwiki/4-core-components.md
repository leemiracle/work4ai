<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTBox-dev/chatGPTBox · page 4 Core Components · fetched 2026-11-19 -->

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

