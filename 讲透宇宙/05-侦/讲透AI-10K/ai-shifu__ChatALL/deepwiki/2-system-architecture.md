<!-- source: DeepWiki mcp.deepwiki.com · repo ai-shifu/ChatALL · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/App.vue](src/App.vue)
- [src/background.js](src/background.js)
- [src/components/SettingsModal.vue](src/components/SettingsModal.vue)
- [src/i18n/index.js](src/i18n/index.js)
- [src/main.js](src/main.js)
- [src/store/index.js](src/store/index.js)

</details>



This document provides a high-level overview of ChatALL's technical architecture and design principles. It covers the core application structure, key architectural patterns, and how the major system components interact with each other.

For detailed information about specific subsystems, see [Main Application Architecture](#2.1) for the Electron+Vue.js structure, [User Interface Components](#2.2) for the frontend architecture, [State Management](#2.4) for data flow patterns, and [Bot System](#3) for AI service integrations.

## Application Architecture Overview

ChatALL is built as a cross-platform desktop application using Electron with a Vue.js frontend. The architecture follows a clear separation between the main process (Node.js backend) and renderer process (web frontend), with IPC communication bridging the two.

### High-Level System Structure

```mermaid
graph TB
    subgraph "Electron Main Process"
        background["background.js<br/>Main Process Entry"]
        menu["menu.js<br/>Application Menu"]
        update["update.js<br/>Auto-updater"]
        ipc["IPC Handlers<br/>Inter-Process Communication"]
    end
    
    subgraph "Electron Renderer Process"
        main["main.js<br/>Vue App Bootstrap"]
        app["App.vue<br/>Root Component"]
        store["store/index.js<br/>Vuex State Management"]
        i18n["i18n/index.js<br/>Internationalization"]
    end
    
    subgraph "Data Persistence"
        indexeddb["IndexedDB<br/>via Dexie"]
        localstorage["LocalStorage<br/>via localForage"]
        filesystem["File System<br/>Proxy Settings"]
    end
    
    subgraph "External Services"
        ai_services["AI Services<br/>OpenAI, Anthropic, Google, etc."]
        matomo["Analytics<br/>Matomo Tracking"]
    end
    
    background --> app
    main --> app
    app --> store
    app --> i18n
    store --> indexeddb
    store --> localstorage
    background --> filesystem
    app --> ai_services
    main --> matomo
    
    ipc -.-> background
    ipc -.-> app
```

**Sources:** [src/background.js:1-491](), [src/main.js:1-223](), [src/App.vue:1-425](), [src/store/index.js:1-645](), [src/i18n/index.js:1-45]()

## Core Architectural Patterns

### Model-View-ViewModel (MVVM) Pattern

ChatALL implements the MVVM pattern through Vue.js components and Vuex state management:

```mermaid
graph LR
    subgraph "View Layer"
        AppVue["App.vue"]
        ChatMessages["ChatMessages.vue"]
        FooterBar["FooterBar.vue"]
        SettingsModal["SettingsModal.vue"]
    end
    
    subgraph "ViewModel Layer"
        VuexStore["store/index.js<br/>Vuex Store"]
        VuexMutations["Mutations<br/>setBotSelected, sendPrompt"]
        VuexActions["Actions<br/>updateMessage, sendPromptInThread"]
    end
    
    subgraph "Model Layer"
        ChatsDB["store/chats.js<br/>Chats Database"]
        MessagesDB["store/messages.js<br/>Messages Database"]
        ThreadsDB["store/threads.js<br/>Threads Database"]
    end
    
    AppVue --> VuexStore
    ChatMessages --> VuexStore
    FooterBar --> VuexStore
    SettingsModal --> VuexStore
    
    VuexStore --> VuexMutations
    VuexStore --> VuexActions
    
    VuexMutations --> ChatsDB
    VuexActions --> MessagesDB
    VuexActions --> ThreadsDB
```

**Sources:** [src/App.vue:162-323](), [src/store/index.js:25-619]()

### Event-Driven Architecture

The application uses reactive data flow and event-driven patterns for real-time updates:

| Component | Event Type | Purpose |
|-----------|------------|---------|
| `background.js` | IPC Events | Window management, proxy settings, cookie handling |
| `App.vue` | Vue Events | User interactions, component communication |
| `store/index.js` | Vuex Mutations | State changes, data persistence |
| `queue.js` | Message Queue | Batched message updates, debounced persistence |

**Sources:** [src/background.js:376-433](), [src/App.vue:162-323](), [src/store/index.js:155-466]()

## Technology Stack Composition

### Frontend Stack

```mermaid
graph TB
    subgraph "UI Framework"
        Vue3["Vue.js 3.5.16<br/>Composition API"]
        Vuetify["Vuetify 3.8.8<br/>Material Design"]
        VueI18n["vue-i18n 11.1.5<br/>Internationalization"]
    end
    
    subgraph "State Management"
        Vuex["Vuex 4.1.0<br/>Centralized State"]
        VuexPersist["vuex-persist 3.1.3<br/>State Persistence"]
        Dexie["Dexie 4.0.11<br/>IndexedDB Wrapper"]
    end
    
    subgraph "Content Rendering"
        VMdEditor["@kangc/v-md-editor<br/>Markdown Rendering"]
        Prism["Prism.js<br/>Syntax Highlighting"]
        KaTeX["KaTeX<br/>Math Rendering"]
    end
    
    Vue3 --> Vuetify
    Vue3 --> VueI18n
    Vuex --> VuexPersist
    VuexPersist --> Dexie
    VMdEditor --> Prism
    VMdEditor --> KaTeX
```

**Sources:** [package.json:33-71](), [src/main.js:14-101]()

### Backend Integration Stack

```mermaid
graph TB
    subgraph "AI Service Integration"
        LangChain["LangChain 0.3.27<br/>LLM Abstraction"]
        OpenAI["@langchain/openai<br/>OpenAI Integration"]
        Anthropic["@langchain/anthropic<br/>Claude Integration"]
        Google["@langchain/google-genai<br/>Gemini Integration"]
    end
    
    subgraph "Communication"
        Axios["Axios 1.9.0<br/>HTTP Client"]
        WebSocket["websocket-as-promised<br/>WebSocket Client"]
        Electron["Electron 33.4.11<br/>Desktop Runtime"]
    end
    
    subgraph "Utilities"
        UUID["UUID 11.1.0<br/>Unique Identifiers"]
        RxJS["RxJS 7.8.2<br/>Reactive Programming"]
        AsyncLock["async-lock 1.4.1<br/>Concurrency Control"]
    end
    
    LangChain --> OpenAI
    LangChain --> Anthropic
    LangChain --> Google
    
    Axios -.-> LangChain
    WebSocket -.-> LangChain
    Electron --> Axios
```

**Sources:** [package.json:12-51](), [src/store/index.js:1-11]()

## Inter-Process Communication Architecture

ChatALL's Electron architecture relies heavily on IPC for communication between the main and renderer processes:

### IPC Communication Flow

```mermaid
sequenceDiagram
    participant Renderer as "Renderer Process<br/>(App.vue)"
    participant Main as "Main Process<br/>(background.js)"
    participant System as "System Resources"
    
    Renderer->>Main: ipcRenderer.invoke("create-new-window")
    Main->>System: Create BrowserWindow
    System-->>Main: Window created
    Main-->>Renderer: Window handle
    
    Renderer->>Main: ipcRenderer.invoke("get-native-theme")
    Main->>System: Query nativeTheme
    System-->>Main: Theme info
    Main-->>Renderer: shouldUseDarkColors
    
    Renderer->>Main: ipcRenderer.invoke("set-is-show-menu-bar")
    Main->>System: setMenuBarVisibility()
    
    Main->>Renderer: webContents.send("on-updated-system-theme")
    Renderer->>Renderer: Update theme state
```

**Sources:** [src/background.js:376-433](), [src/App.vue:199-207]()

### Key IPC Handlers

| Handler | Purpose | File Location |
|---------|---------|---------------|
| `create-new-window` | Open bot login windows | [src/background.js:376-381]() |
| `get-native-theme` | Retrieve system theme | [src/background.js:383-387]() |
| `get-proxy-setting-content` | Load proxy configuration | [src/background.js:394-397]() |
| `save-proxy-setting` | Persist proxy settings | [src/background.js:404-414]() |
| `get-cookies` | Access browser cookies | [src/background.js:427-429]() |

**Sources:** [src/background.js:376-433]()

## State Management Architecture

### Vuex Store Structure

```mermaid
graph TB
    subgraph "Vuex Store State"
        AppState["Application State<br/>uuid, lang, columns, theme"]
        BotConfigs["Bot Configurations<br/>openaiApi, claudeApi, geminiApi"]
        ChatState["Chat State<br/>currentChatIndex, messages"]
        UIState["UI State<br/>isChatDrawerOpen, selectedResponses"]
    end
    
    subgraph "Vuex Mutations"
        BotMutations["Bot Mutations<br/>setBotSelected, addFavoriteBot"]
        ChatMutations["Chat Mutations<br/>createChat, selectChat, clearMessages"]
        UIMutations["UI Mutations<br/>setTheme, changeColumns"]
        SettingMutations["Settings Mutations<br/>setOpenaiApi, setGeminiApi"]
    end
    
    subgraph "Vuex Actions"
        PromptActions["Prompt Actions<br/>sendPrompt, sendPromptInThread"]
        MessageActions["Message Actions<br/>updateMessage, updateThreadMessage"]
        BotActions["Bot Actions<br/>setBotSelected"]
    end
    
    subgraph "Persistence Layer"
        VuexPersist["vuex-persist<br/>localForage adapter"]
        IndexedDB["IndexedDB<br/>Chats, Messages, Threads"]
    end
    
    AppState --> BotMutations
    BotConfigs --> SettingMutations
    ChatState --> ChatMutations
    UIState --> UIMutations
    
    BotMutations --> PromptActions
    ChatMutations --> MessageActions
    SettingMutations --> BotActions
    
    VuexPersist --> IndexedDB
    ChatMutations --> IndexedDB
    MessageActions --> IndexedDB
```

**Sources:** [src/store/index.js:25-154](), [src/store/index.js:155-466](), [src/store/index.js:468-605]()

## Data Persistence Strategy

ChatALL employs a multi-tiered persistence approach to handle different types of data:

### Database Schema

| Database | Purpose | Implementation | Key Tables |
|----------|---------|----------------|------------|
| Chats | Chat sessions | Dexie/IndexedDB | `chats.table` |
| Messages | Individual messages | Dexie/IndexedDB | `messages.table` |
| Threads | Threaded conversations | Dexie/IndexedDB | `threads.table` |
| Settings | User preferences | vuex-persist/localForage | N/A (key-value) |

**Sources:** [src/store/chats.js](), [src/store/messages.js](), [src/store/threads.js](), [src/store/index.js:13-23]()

### Configuration Management

```mermaid
graph LR
    subgraph "Application Settings"
        VuexState["Vuex State<br/>API keys, preferences"]
        LocalForage["localForage<br/>IndexedDB storage"]
    end
    
    subgraph "System Settings"
        ProxySettings["proxySetting.json<br/>File system"]
        ElectronPrefs["Electron Store<br/>Window state"]
    end
    
    subgraph "Runtime Config"
        EnvVars["Environment Variables<br/>NODE_ENV, WEBPACK_DEV_SERVER_URL"]
        PackageJSON["package.json<br/>Version, dependencies"]
    end
    
    VuexState <--> LocalForage
    ProxySettings --> ElectronPrefs
    EnvVars --> PackageJSON
```

**Sources:** [src/store/index.js:13-23](), [src/background.js:37-140](), [package.json:1-128]()

---

