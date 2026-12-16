# Page: Introduction to ChatALL

# Introduction to ChatALL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_DE-DE.md](README_DE-DE.md)
- [README_ES-ES.md](README_ES-ES.md)
- [README_FR-FR.md](README_FR-FR.md)
- [README_IT-IT.md](README_IT-IT.md)
- [README_JA-JP.md](README_JA-JP.md)
- [README_KO-KR.md](README_KO-KR.md)
- [README_RU-RU.md](README_RU-RU.md)
- [README_VI-VN.md](README_VI-VN.md)
- [README_ZH-CN.md](README_ZH-CN.md)
- [screenshots/screenshot-2.png](screenshots/screenshot-2.png)

</details>



ChatALL is a desktop application that enables users to send prompts to multiple AI language models simultaneously and compare their responses side-by-side. Its name reflects its primary functionality: chatting with "ALL" AI bots at once (the Chinese name "齐叨" carries a similar meaning).

## Purpose and Scope

This document provides an overview of the ChatALL application, including its purpose, core features, and high-level architecture. It serves as an entry point for understanding the system before exploring specific components in depth. For detailed information about the technical architecture, see [System Architecture](#2). For information about implementing bots, see [Bot System](#3).

Sources: [README.md:11-17](), [package.json:3-4]()

## Key Features

ChatALL offers a comprehensive set of features designed to help users effectively interact with multiple AI systems simultaneously:

- Simultaneous interaction with 30+ AI bots and services
- Support for both web-based and API-based AI connections
- Multi-column display options (one, two, or three columns)
- Local storage of chat history and settings for privacy
- Prompt management for saving and reusing effective prompts
- Multi-language support (10 languages available)
- Cross-platform compatibility (Windows, macOS, Linux)
- Dark mode and light mode themes
- Keyboard shortcuts for efficient operation

Sources: [README.md:15-85](), [src/main.js:43-51](), [src/store/index.js:25-153]()

## Target Users

ChatALL is designed primarily for three types of users:

1. **LLM Enthusiasts** seeking the best answers or creative outputs from various AI models
2. **AI Researchers** who want to compare different models' strengths and weaknesses
3. **LLM Application Developers** debugging prompts and finding the best-performing foundation models

Sources: [README.md:19-26](), [README_ZH-CN.md:19-26]()

## Supported AI Models

ChatALL integrates with a wide range of AI models through different connection methods:

| Connection Type | Description | Examples |
|----------------|-------------|----------|
| Web Access | Connects to AI services via their web interfaces | ChatGPT, Claude, Bing/Copilot, HuggingChat |
| API | Connects directly to AI services via their APIs | OpenAI API, Anthropic API, Google Gemini API |

The full list of supported AI models is maintained in the README file and is regularly updated as new integrations are added.

Sources: [README.md:27-64](), [src/components/SettingsModal.vue:144-173]()

## System Architecture Overview

### High-Level Architecture Diagram

```mermaid
graph TD
    User["User"] -->|"interacts with"| UI["Vue Components"]
    UI -->|"dispatches actions"| Store["Vuex Store (store/index.js)"]
    Store -->|"updates state"| UI
    Store -.->|"persists"| LocalStorage["LocalStorage/IndexedDB (Dexie.js)"]
    
    Store -->|"sendPrompt action"| BotSystem["Bot Class Hierarchy"]
    BotSystem -->|"creates instances"| WebBots["Web-based Bots (BingChatBot, ChatGPTBot, etc.)"]
    BotSystem -->|"creates instances"| APIBots["API-based Bots (OpenAIAPIBot, GeminiAPIBot, etc.)"]
    
    WebBots -->|"network requests"| WebServices["AI Web Services"]
    APIBots -->|"API calls"| APIServices["AI API Services"]
    
    WebBots -->|"updateMessage action"| Store
    APIBots -->|"updateMessage action"| Store
    
    subgraph "Main UI Components"
        UI --- AppVue["App.vue"]
        AppVue --- ChatDrawer["ChatDrawer.vue"]
        AppVue --- ChatMessages["ChatMessages.vue"]
        AppVue --- FooterBar["FooterBar.vue"]
        AppVue --- SettingsModal["SettingsModal.vue"]
    end
```

Sources: [src/App.vue:1-159](), [src/background.js:1-47](), [src/store/index.js:1-30]()

## Core Components

### User Interface Components

ChatALL's UI is implemented as a set of Vue.js components:

```mermaid
graph TD
    AppVue["App.vue (Main Container)"] --> ChatDrawer["ChatDrawer.vue (Chat Navigation)"]
    AppVue --> Main["v-main (Content Area)"]
    AppVue --> Modals["Modal Components"]
    
    Main --> ChatMessages["ChatMessages.vue (Message Display)"]
    Main --> FooterBar["FooterBar.vue (Input & Controls)"]
    
    Modals --> SettingsModal["SettingsModal.vue"]
    Modals --> FindModal["FindModal.vue"]
    Modals --> ConfirmModal["ConfirmModal.vue"]
    Modals --> ShortcutGuide["ShortcutGuide.vue"]
    
    ChatMessages --> ChatMessage["ChatMessage.vue"]
    ChatMessages --> ChatResponse["ChatResponse.vue"]
    
    FooterBar --> PromptTextarea["Prompt Textarea"]
    FooterBar --> BotsMenu["BotsMenu.vue"]
    
    SettingsModal --> BotSettings["Bot Settings"]
    SettingsModal --> ProxySettings["ProxySetting.vue"]
    SettingsModal --> ChatSettings["ChatSetting.vue"]
```

The UI adapts to user preferences through responsive design and supports both light and dark themes via the Vuetify theming system.

Sources: [src/App.vue:1-424](), [src/components/SettingsModal.vue:1-245]()

### Bot System Architecture

The bot system is implemented as a class hierarchy that provides a uniform interface for interacting with different AI services:

```mermaid
classDiagram
    class Bot {
        +static _brandId: string
        +static _className: string
        +static _loginUrl: string
        +static _model: string
        +createChatContext()
        +sendPrompt(prompt, callback, messageId)
        +isAvailable(): boolean
        +getClassname(): string
        +getOutputFormat(): string
    }
    
    Bot <|-- LangChainBot
    Bot <|-- GradioBot
    Bot <|-- BingChatBot
    Bot <|-- ChatGPTBot
    Bot <|-- HuggingChatBot
    
    LangChainBot <|-- OpenAIAPIBot
    LangChainBot <|-- AzureOpenAIAPIBot
    LangChainBot <|-- GeminiAPIBot
    LangChainBot <|-- ClaudeAPIBot
    
    BingChatBot <|-- BingChatCreativeBot
    BingChatBot <|-- BingChatBalancedBot
    BingChatBot <|-- BingChatPreciseBot
    
    class LangChainBot {
        +setupModel()
        +getPastRounds()
    }
    
    class GradioBot {
        +_sendFnIndex()
        +parseData()
    }
```

This design allows new AI services to be added by implementing the appropriate interfaces, either as web-based or API-based bots.

Sources: [src/store/index.js:469-605](), [src/components/SettingsModal.vue:144-173]()

### State Management

The application state is centralized in a Vuex store, which includes:

- User preferences and settings
- Bot configurations and API credentials
- Chat history and message data
- UI state (selected responses, column view, etc.)

The state is persisted locally using `vuex-persist` with `localForage` as the storage backend:

```javascript
const vuexPersist = new VuexPersistence({
  key: "chatall-app",
  storage: localForage,
  asyncStorage: true,
  reducer: (state) => {
    const { updateCounter, selectedResponses, ...persistedState } = state;
    return deepToRaw(persistedState);
  },
});
```

Sources: [src/store/index.js:13-645](), [src/main.js:42-52]()

## Data Flow

The following sequence diagram illustrates how data flows through the system when a user sends a prompt:

```mermaid
sequenceDiagram
    participant User
    participant FooterBar as "FooterBar.vue"
    participant Store as "store/index.js"
    participant Bot as "Bot Instances"
    participant AI as "AI Services"
    participant Messages as "ChatMessages.vue"
    
    User->>FooterBar: Enter prompt
    User->>FooterBar: Select AI bots
    User->>FooterBar: Click send
    
    FooterBar->>Store: dispatch("sendPrompt", {prompt, bots})
    
    Store->>Store: Create prompt message in store
    
    loop For each selected bot
        Store->>Store: Create response placeholder
        Store->>Bot: sendPrompt(prompt, callback, messageId)
        
        Bot->>Bot: createChatContext()
        Bot->>AI: Send request
        
        loop Response streaming
            AI-->>Bot: Partial response
            Bot-->>Store: callback(messageId, {content, done: false})
            Store-->>Messages: Reactive state update
            Messages-->>User: Display partial response
        end
        
        AI-->>Bot: Complete response
        Bot-->>Store: callback(messageId, {content, done: true})
        Store-->>Messages: Reactive state update
        Messages-->>User: Display complete response
    end
```

This architecture allows for streaming responses from multiple AI services simultaneously, with updates displayed in real-time.

Sources: [src/store/index.js:482-528](), [src/App.vue:138-142]()

## Electron Integration

ChatALL is built on Electron, which provides:

1. Cross-platform desktop application support
2. System integration (file system, clipboard, etc.)
3. Native UI capabilities

The Electron implementation consists of:
- **Main Process** (`background.js`): Handles window creation, system integration, and proxy settings
- **Renderer Process** (`main.js`): Initializes Vue.js and loads the application
- **IPC Communication**: Allows the UI to interact with system-level features

Sources: [src/background.js:1-492](), [src/main.js:1-224]()

## Internationalization

ChatALL supports multiple languages through Vue I18n:

```mermaid
graph TD
    I18n["i18n/index.js"] -->|"imports"| Locales["Language Files"]
    Locales -->|"en.json"| English["English"]
    Locales -->|"zh.json"| Chinese["Chinese"]
    Locales -->|"de.json"| German["German"]
    Locales -->|"fr.json"| French["French"]
    Locales -->|"ja.json"| Japanese["Japanese"]
    Locales -->|"ko.json"| Korean["Korean"]
    Locales -->|"ru.json"| Russian["Russian"]
    Locales -->|"es.json"| Spanish["Spanish"]
    Locales -->|"vi.json"| Vietnamese["Vietnamese"]
    Locales -->|"it.json"| Italian["Italian"]
    
    I18n -->|"provides translations"| Components["UI Components"]
    Components -->|"display localized text"| User["User Interface"]
    
    SettingsModal["SettingsModal.vue"] -->|"language selection"| I18n
```

The language selection is available in the Settings modal, and the application will use the system language by default.

Sources: [src/i18n/index.js:1-46](), [src/components/SettingsModal.vue:178-191]()

## Local Storage

ChatALL stores all user data locally:

1. **Chat History**: Messages and responses are stored in IndexedDB
2. **Settings**: Application and bot settings are stored in LocalStorage
3. **Prompts**: Saved prompts are stored in the Vuex store and persisted

This approach ensures user privacy by keeping all data on the local device.

Sources: [src/store/index.js:13-23](), [src/store/chats.js](), [src/store/messages.js]()

## Next Steps

For more detailed information about specific aspects of ChatALL, please refer to these wiki pages:

- [System Architecture](#2) for a detailed breakdown of the technical components
- [User Interface Components](#2.1) for in-depth UI documentation
- [State Management](#2.2) for details on how application state is handled
- [Bot System](#3) for comprehensive information on bot integrations
- [Bot Base Classes](#3.1) for details on the bot class hierarchy
- [User Guide](#4) for documentation on using ChatALL effectively

---

# Page: System Architecture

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

# Page: Main Application Architecture

# Main Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [babel.config.js](babel.config.js)
- [jsconfig.json](jsconfig.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/favicon.ico](public/favicon.ico)
- [public/index.html](public/index.html)
- [src/App.vue](src/App.vue)
- [src/background.js](src/background.js)
- [src/components/SettingsModal.vue](src/components/SettingsModal.vue)
- [src/i18n/index.js](src/i18n/index.js)
- [src/main.js](src/main.js)
- [src/store/index.js](src/store/index.js)

</details>



This document covers the core application architecture of ChatALL, focusing on the Electron + Vue.js hybrid desktop application structure, main process vs renderer process responsibilities, and the fundamental application setup and initialization flow.

For information about the bot integration system, see [Bot System](#3). For details about UI components and user interface patterns, see [User Interface Components](#2.2). For state management specifics, see [State Management](#2.4).

## Electron Application Framework

ChatALL is built as an Electron desktop application that combines a Node.js main process with a Chromium-based renderer process running a Vue.js application. This hybrid architecture enables the application to provide native desktop functionality while leveraging modern web technologies for the user interface.

### Main Process vs Renderer Process Architecture

```mermaid
graph TB
    subgraph "Main Process (Node.js)"
        mainJs["background.js"]
        ipcMain["IPC Main Handlers"]
        windowMgmt["Window Management"]
        nativeFeatures["Native Features"]
        proxyMgmt["Proxy Management"]
        cookieMgmt["Cookie Management"]
        themeMgmt["Native Theme Detection"]
    end
    
    subgraph "Renderer Process (Chromium + Vue.js)"
        vueApp["Vue.js Application"]
        mainJsRenderer["main.js (Renderer)"]
        appVue["App.vue"]
        vuexStore["Vuex Store"]
        i18nSystem["i18n System"]
        vuetifyUI["Vuetify UI"]
    end
    
    mainJs --> windowMgmt
    mainJs --> ipcMain
    mainJs --> nativeFeatures
    mainJs --> proxyMgmt
    mainJs --> cookieMgmt
    mainJs --> themeMgmt
    
    ipcMain <--> vueApp
    mainJsRenderer --> vueApp
    vueApp --> appVue
    vueApp --> vuexStore
    vueApp --> i18nSystem
    vueApp --> vuetifyUI
```

The main process in [`src/background.js`](src/background.js:1-492) handles system-level operations including window creation, native theme detection, proxy configuration, and IPC communication. The renderer process initialized in [`src/main.js`](src/main.js:1-224) creates and mounts the Vue.js application with all necessary plugins and configurations.

**Sources:** [`src/background.js`](src/background.js:1-492), [`src/main.js`](src/main.js:1-224), [`package.json`](package.json:1-128)

### Application Entry Points and Initialization

```mermaid
sequenceDiagram
    participant Electron as "Electron Runtime"
    participant MainProcess as "background.js"
    participant RendererProcess as "main.js"
    participant VueApp as "Vue Application"
    participant Store as "Vuex Store"
    
    Electron->>MainProcess: "App Ready Event"
    MainProcess->>MainProcess: "Initialize Proxy Settings"
    MainProcess->>MainProcess: "Create Browser Window"
    MainProcess->>RendererProcess: "Load Renderer"
    
    RendererProcess->>Store: "await store.restored"
    RendererProcess->>RendererProcess: "Migrate Settings"
    RendererProcess->>RendererProcess: "Initialize Theme"
    RendererProcess->>RendererProcess: "Setup IPC Listeners"
    RendererProcess->>VueApp: "createApp(App)"
    VueApp->>VueApp: "Mount to #app"
```

The initialization process begins when Electron triggers the `ready` event in [`src/background.js:453`](src/background.js:453-470). The main process configures proxy settings, creates the browser window, and loads the renderer. The renderer process in [`src/main.js`](src/main.js:42-52) waits for Vuex state restoration, performs data migrations, and initializes the Vue.js application with all required plugins.

**Sources:** [`src/background.js:453-470`](src/background.js:453-470), [`src/main.js:42-52`](src/main.js:42-52)

## Vue.js Application Structure

### Core Application Dependencies and Plugins

The Vue.js application integrates multiple plugins and libraries to provide a comprehensive desktop experience:

| Plugin/Library | Purpose | Configuration Location |
|---|---|---|
| `Vuex` | State management and persistence | [`src/store/index.js`](src/store/index.js:25-620) |
| `Vuetify` | Material Design UI components | [`src/main.js:57-101`](src/main.js:57-101) |
| `vue-i18n` | Internationalization | [`src/i18n/index.js`](src/i18n/index.js:38-45) |
| `vue3-shortkey` | Keyboard shortcuts | [`src/main.js:117`](src/main.js:117) |
| `vue-matomo` | Analytics tracking | [`src/main.js:118-222`](src/main.js:118-222) |
| `@kangc/v-md-editor` | Markdown rendering | [`src/main.js:21-38`](src/main.js:21-38) |

**Sources:** [`src/main.js:1-224`](src/main.js:1-224), [`package.json:33-71`](package.json:33-71)

### Root Component Architecture

```mermaid
graph TB
    appVue["App.vue"]
    
    subgraph "Header Components"
        appBar["v-app-bar"]
        chatDrawer["ChatDrawer"]
        settingsModal["SettingsModal"]
    end
    
    subgraph "Main Content"
        chatMessages["ChatMessages"]
        footerBar["FooterBar"]
    end
    
    subgraph "Modal Components"
        confirmModal["ConfirmModal"]
        findModal["FindModal"]
        shortcutGuide["ShortcutGuide"]
        chatAction["ChatAction"]
        updateNotification["UpdateNotification"]
    end
    
    appVue --> appBar
    appVue --> chatDrawer
    appVue --> settingsModal
    appVue --> chatMessages
    appVue --> footerBar
    appVue --> confirmModal
    appVue --> findModal
    appVue --> shortcutGuide
    appVue --> chatAction
    appVue --> updateNotification
```

The root component [`src/App.vue`](src/App.vue:1-425) orchestrates the entire application layout using Vuetify's `v-app` container. It manages the main navigation, chat interface, and various modal dialogs while handling global shortcuts and theme application.

**Sources:** [`src/App.vue:1-425`](src/App.vue:1-425)

## Inter-Process Communication (IPC)

### IPC Handler Registration and Usage

The main process registers several IPC handlers to expose native functionality to the renderer process:

```mermaid
graph LR
    subgraph "Renderer Process"
        ipcRenderer["ipcRenderer.invoke()"]
    end
    
    subgraph "Main Process IPC Handlers"
        createWindow["create-new-window"]
        getNativeTheme["get-native-theme"]
        getProxySetting["get-proxy-setting-*"]
        setMenuBar["set-is-show-menu-bar"]
        getCookies["get-cookies"]
    end
    
    ipcRenderer --> createWindow
    ipcRenderer --> getNativeTheme
    ipcRenderer --> getProxySetting
    ipcRenderer --> setMenuBar
    ipcRenderer --> getCookies
```

Key IPC handlers include:
- `create-new-window` at [`src/background.js:376-381`](src/background.js:376-381) for opening bot login windows
- `get-native-theme` at [`src/background.js:383-387`](src/background.js:383-387) for theme detection
- `set-is-show-menu-bar` at [`src/background.js:423-425`](src/background.js:423-425) for menu bar control
- Proxy configuration handlers at [`src/background.js:390-421`](src/background.js:390-421)

The renderer process accesses these through `window.require("electron").ipcRenderer` as seen in [`src/App.vue:199`](src/App.vue:199).

**Sources:** [`src/background.js:376-433`](src/background.js:376-433), [`src/App.vue:199`](src/App.vue:199)

## Application Configuration and Build System

### Development vs Production Configuration

The application supports both development and production modes with different configurations:

```mermaid
graph TB
    subgraph "Development Mode"
        devServer["Webpack Dev Server"]
        devTools["Vue DevTools"]
        hotReload["Hot Module Reload"]
    end
    
    subgraph "Production Mode"
        builtFiles["Built Static Files"]
        electronBuilder["Electron Builder"]
        codeSign["Code Signing"]
    end
    
    subgraph "Build Scripts"
        vueServe["vue-cli-service serve"]
        vueBuild["vue-cli-service build"]
        electronServe["electron:serve"]
        electronBuild["electron:build"]
    end
    
    vueServe --> devServer
    electronServe --> devTools
    vueBuild --> builtFiles
    electronBuild --> electronBuilder
```

Development mode loads from `process.env.WEBPACK_DEV_SERVER_URL` while production uses the `app://` protocol. Build scripts in [`package.json:17-31`](package.json:17-31) handle different target platforms and architectures.

**Sources:** [`src/background.js:273-283`](src/background.js:273-283), [`package.json:17-31`](package.json:17-31)

### Application Metadata and Versioning

Application metadata is centralized in `package.json` and used throughout the codebase:

- Application name: `chatall` with display title "ChatALL.ai"
- Version management through `package.json` version field
- Window title dynamically set in [`src/App.vue:286-287`](src/App.vue:286-287)
- Analytics version tracking in [`src/main.js:194-200`](src/main.js:194-200)

**Sources:** [`package.json:1-12`](package.json:1-12), [`src/App.vue:286-287`](src/App.vue:286-287), [`src/main.js:194-200`](src/main.js:194-200)

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ChatAction.vue](src/components/ChatAction.vue)
- [src/components/ChatDrawer/ChatDrawer.vue](src/components/ChatDrawer/ChatDrawer.vue)
- [src/components/ChatDrawer/ChatDrawerItem.vue](src/components/ChatDrawer/ChatDrawerItem.vue)
- [src/components/ChatSetting.vue](src/components/ChatSetting.vue)
- [src/components/FindModal.vue](src/components/FindModal.vue)
- [src/components/Footer/BotLogo.vue](src/components/Footer/BotLogo.vue)
- [src/components/Footer/BotsMenu.vue](src/components/Footer/BotsMenu.vue)
- [src/components/Footer/FooterBar.vue](src/components/Footer/FooterBar.vue)
- [src/components/Messages/ChatResponse.vue](src/components/Messages/ChatResponse.vue)
- [src/components/PromptModal.vue](src/components/PromptModal.vue)
- [src/components/ShortcutGuide/ShortcutGuide.vue](src/components/ShortcutGuide/ShortcutGuide.vue)
- [src/components/ShortcutGuide/shortcut.const.js](src/components/ShortcutGuide/shortcut.const.js)

</details>



This document covers the Vue.js component architecture that makes up ChatALL's user interface. It details the primary UI components, their relationships, and how they interact to provide the multi-bot chat experience.

For information about how messages are rendered and stored, see [Message Display System](#2.3). For details about reactive data flow and Vuex state management, see [State Management](#2.4).

## Component Architecture Overview

ChatALL's UI is built using Vue.js components with Vuetify as the design system. The interface consists of several main areas: a chat drawer for navigation, a central message display area, and a footer with input controls.

```mermaid
graph TB
    subgraph "App.vue"
        subgraph "Layout Areas"
            DRAWER["ChatDrawer"]
            MESSAGES["Messages Area"]
            FOOTER["FooterBar"]
            MODALS["Modal Components"]
        end
    end
    
    subgraph "Footer Components"
        TEXTAREA["v-textarea<br/>Prompt Input"]
        BOTLOGOS["BotLogo[]<br/>Active Bots"]
        BOTSMENU["BotsMenu<br/>Bot Selection"]
        PROMPTBTN["Prompt Management"]
    end
    
    subgraph "Message Components"
        CHATRESPONSE["ChatResponse<br/>Bot Responses"]
        CHATTHREAD["ChatThread<br/>Threaded Replies"]
        CHATPROMPT["ChatPrompt<br/>User Messages"]
    end
    
    subgraph "Navigation Components"
        CHATDRAWERITEM["ChatDrawerItem[]<br/>Chat History"]
        NEWCHAT["New Chat Button"]
    end
    
    subgraph "Modal Components"
        PROMPTMODAL["PromptModal<br/>Prompt Library"]
        FINDMODAL["FindModal<br/>Search Interface"]
        SHORTCUTGUIDE["ShortcutGuide<br/>Keyboard Help"]
        CHATSETTING["ChatSetting<br/>Configuration"]
        CHATACTION["ChatAction<br/>Response Actions"]
    end
    
    FOOTER --> TEXTAREA
    FOOTER --> BOTLOGOS
    FOOTER --> BOTSMENU
    FOOTER --> PROMPTBTN
    
    MESSAGES --> CHATRESPONSE
    MESSAGES --> CHATTHREAD
    MESSAGES --> CHATPROMPT
    
    DRAWER --> CHATDRAWERITEM
    DRAWER --> NEWCHAT
    
    MODALS --> PROMPTMODAL
    MODALS --> FINDMODAL
    MODALS --> SHORTCUTGUIDE
    MODALS --> CHATSETTING
    MODALS --> CHATACTION
    
    BOTLOGOS --> BOTSMENU
    CHATRESPONSE --> CHATTHREAD
    PROMPTBTN --> PROMPTMODAL
```

**Sources:** [src/components/Footer/FooterBar.vue:1-530](), [src/components/Messages/ChatResponse.vue:1-606](), [src/components/ChatDrawer/ChatDrawer.vue:1-112]()

## Footer Input System

The `FooterBar` component serves as the primary user input interface, containing the prompt textarea, bot selection controls, and action buttons.

```mermaid
graph LR
    subgraph "FooterBar.vue"
        TEXTAREA["`v-textarea
        #prompt-textarea
        auto-grow, max-rows: 8.5`"]
        SENDBTN["`v-btn
        .send-prompt-btn
        sendPromptToBots()`"]
        BOTAREA["`div
        .bot-logos
        Sortable.js enabled`"]
        BOTSMENU["`BotsMenu
        ref: botsMenuRef
        toggleMenu()`"]
        PROMPTMGMT["`v-btn
        mdi-creation-outline
        PromptModal trigger`"]
    end
    
    subgraph "Bot Management"
        BOTLOGO["`BotLogo
        v-for favBots
        toggleSelected()`"]
        CONTEXTMENU["`v-menu
        enableAll/disableAll
        removeAll`"]
    end
    
    subgraph "Modal Integration"
        PROMPTMODAL["`PromptModal
        v-model: isPromptManagementOpen
        usePrompt()`"]
        MAKEAVAILABLE["`MakeAvailableModal
        bot configuration`"]
    end
    
    TEXTAREA --> SENDBTN
    BOTAREA --> BOTLOGO
    BOTAREA --> CONTEXTMENU
    BOTSMENU --> BOTLOGO
    PROMPTMGMT --> PROMPTMODAL
    BOTLOGO --> MAKEAVAILABLE
```

**Key Interactions:**
- **Prompt Submission**: `filterEnterKey()` handles Enter key to call `sendPromptToBots()` [src/components/Footer/FooterBar.vue:238-249]()
- **Bot Selection**: `toggleSelected()` manages active bot states [src/components/Footer/FooterBar.vue:324-343]()  
- **Drag & Drop**: Sortable.js enables bot reordering [src/components/Footer/FooterBar.vue:383-406]()
- **History Navigation**: Ctrl/Cmd + Up/Down cycles through prompt history [src/components/Footer/FooterBar.vue:251-265]()

**Sources:** [src/components/Footer/FooterBar.vue:19-111](), [src/components/Footer/BotsMenu.vue:1-138](), [src/components/Footer/BotLogo.vue:1-41]()

## Message Display Components

The message display system uses a grid layout to show responses from multiple AI services simultaneously.

```mermaid
graph TB
    subgraph "ChatResponse.vue"
        CARD["`v-card
        .message.response
        grid-column: auto/span 1`"]
        HEADER["`v-card-title
        bot logo + name + actions`"]
        CONTENT["`v-md-preview
        or v-carousel`"]
        ACTIONS["`v-card action buttons
        resend/reply/pagination`"]
    end
    
    subgraph "Response Actions"
        HIGHLIGHT["`toggleHighlight()
        mdi-lightbulb-on-outline`"]
        COPY["`copyToClipboard()
        mdi-content-copy`"]
        HIDE["`hide()
        mdi-delete`"]
        SELECT["`select()
        mdi-check-circle`"]
        RESEND["`resendPrompt()
        mdi-refresh`"]
        REPLY["`sendPromptToBot()
        mdi-reply`"]
    end
    
    subgraph "Multi-Response Handling"
        CAROUSEL["`v-carousel
        carouselModel
        multiple bot responses`"]
        PAGINATION["`pageLeft()/pageRight()
        mdi-menu-left/right`"]
    end
    
    subgraph "Threading System"
        CHATTHREAD["`ChatThread
        nested responses
        messageIndex/promptIndex`"]
        REPLYFIELD["`v-textarea
        isShowReplyTextField
        thread replies`"]
    end
    
    CARD --> HEADER
    CARD --> CONTENT
    CARD --> ACTIONS
    
    HEADER --> HIGHLIGHT
    HEADER --> COPY
    HEADER --> HIDE
    HEADER --> SELECT
    
    ACTIONS --> RESEND
    ACTIONS --> REPLY
    ACTIONS --> PAGINATION
    
    CONTENT --> CAROUSEL
    CAROUSEL --> PAGINATION
    
    REPLY --> REPLYFIELD
    REPLYFIELD --> CHATTHREAD
```

**Key Features:**
- **Multi-Response Carousel**: Handles multiple responses per bot using `v-carousel` [src/components/Messages/ChatResponse.vue:66-83]()
- **Response Selection**: `select()` method for comparing responses across bots [src/components/Messages/ChatResponse.vue:468-490]()
- **Threading**: Nested `ChatThread` components for follow-up conversations [src/components/Messages/ChatResponse.vue:58-64]()
- **Conditional Actions**: Shows/hides buttons based on bot state and response status [src/components/Messages/ChatResponse.vue:260-301]()

**Sources:** [src/components/Messages/ChatResponse.vue:1-509](), [src/components/Messages/ChatThread.vue:75-82]()

## Navigation and Chat Management

The `ChatDrawer` provides navigation between different chat sessions and chat management functionality.

```mermaid
graph TB
    subgraph "ChatDrawer.vue"
        DRAWER["`v-navigation-drawer
        permanent drawer`"]
        NEWCHAT["`v-list-item
        #new-chat-list-item
        onAddChat()`"]
        ITEMLIST["`ChatDrawerItem[]
        v-for drawerItems`"]
    end
    
    subgraph "ChatDrawerItem.vue"
        LISTITEM["`v-list-item
        density: comfortable
        :active based on currentChatIndex`"]
        EDITMODE["`v-text-field
        isEditMode toggle
        inline editing`"]
        ACTIONS["`v-btn edit/delete
        only on active chat`"]
    end
    
    subgraph "Data Source"
        LIVEQUERY["`useObservable(
        liveQuery(() => 
        Chats.table.orderBy('modifiedTime'))
        )`"]
    end
    
    subgraph "Chat Operations"
        SELECT["`selectChat(index)
        store.commit('selectChat')`"]
        HIDE["`hideChat()
        confirmModal + update`"]
        EDIT["`editChatTitle()
        inline text field`"]
        ADD["`onAddChat()
        Chats.add() + focus`"]
    end
    
    DRAWER --> NEWCHAT
    DRAWER --> ITEMLIST
    ITEMLIST --> LISTITEM
    LISTITEM --> EDITMODE
    LISTITEM --> ACTIONS
    
    LIVEQUERY --> ITEMLIST
    
    NEWCHAT --> ADD
    ACTIONS --> EDIT
    ACTIONS --> HIDE
    LISTITEM --> SELECT
```

**Real-time Updates**: Uses `liveQuery` from Dexie to reactively update the chat list [src/components/ChatDrawer/ChatDrawer.vue:49-51]()

**Sources:** [src/components/ChatDrawer/ChatDrawer.vue:1-112](), [src/components/ChatDrawer/ChatDrawerItem.vue:1-134]()

## Modal Components System

ChatALL uses several modal components for extended functionality like prompt management, search, and settings.

### Prompt Management Modal

```mermaid
graph TB
    subgraph "PromptModal.vue"
        DIALOG["`v-dialog
        width: auto, height: 70vh`"]
        SEARCH["`v-text-field
        append-icon: mdi-magnify
        live search`"]
        DATATABLE["`v-data-table
        :items=data computed
        hover, fixed-header`"]
        LANGUAGE["`v-select
        :items=prompts.languages
        setPromptLanguage()`"]
    end
    
    subgraph "Data Sources"
        USERPROMPTS["`userPrompts computed
        store.state.prompts
        filtered, sorted by pin`"]
        DEFAULTPROMPTS["`prompts[language.value]
        built-in prompt library`"]
        COMBINED["`data computed
        [...userPrompts, ...defaultPrompts]`"]
    end
    
    subgraph "Actions"
        USE["`usePrompt(row)
        selectedPrompt = row.prompt
        emit afterLeave`"]
        PIN["`pin(row)
        toggle isPin state`"]
        ADDEDIT["`add()/edit()
        nested dialog form`"]
        DELETE["`deletePrompt()
        with confirmation`"]
    end
    
    DIALOG --> SEARCH
    DIALOG --> DATATABLE
    DIALOG --> LANGUAGE
    
    USERPROMPTS --> COMBINED
    DEFAULTPROMPTS --> COMBINED
    COMBINED --> DATATABLE
    
    DATATABLE --> USE
    DATATABLE --> PIN
    DATATABLE --> ADDEDIT
    DATATABLE --> DELETE
```

**Sources:** [src/components/PromptModal.vue:1-318]()

### Find Modal

The `FindModal` provides in-page search functionality with case-sensitive and wrap-around options.

```mermaid
graph LR
    subgraph "FindModal.vue"
        FORM["`v-form
        position: fixed, right: 0
        width: 400px`"]
        TEXTFIELD["`v-text-field
        #find-text-field
        variant: solo`"]
        CONTROLS["`v-btn-group
        up/down navigation`"]
        TOGGLES["`v-btn-toggle
        case/wrap options`"]
    end
    
    subgraph "Search Logic"
        FIND["`find(backward)
        window.find() API
        validate matches`"]
        SHORTCUTS["`SHORTCUT_FIND
        Ctrl/Cmd + F`"]
    end
    
    FORM --> TEXTFIELD
    FORM --> CONTROLS
    FORM --> TOGGLES
    
    TEXTFIELD --> FIND
    CONTROLS --> FIND
    SHORTCUTS --> FORM
```

**Sources:** [src/components/FindModal.vue:1-150]()

## Keyboard Shortcuts System

The `ShortcutGuide` component provides an overlay showing all available keyboard shortcuts.

```mermaid
graph TB
    subgraph "ShortcutGuide.vue"
        OVERLAY["`v-overlay
        scrim: true
        click to close`"]
        CONTENT["`div
        shortcutGuideContentRef
        position: relative`"]
    end
    
    subgraph "SHORTCUT_LIST Constants"
        CONST["`shortcut.const.js
        SHORTCUT_PROMPT_TEXTAREA
        SHORTCUT_BOTS_MENU
        SHORTCUT_FIND etc.`"]
    end
    
    subgraph "Dynamic Label Generation"
        LABELS["`getShortcutLabelHTML()
        keys.map(kbd).join('+')`"]
        POSITIONING["`getBoundingClientRect()
        offset calculations`"]
        FORMATTING["`formatModifierText()
        'meta' -> 'cmd'`"]
    end
    
    OVERLAY --> CONTENT
    CONST --> LABELS
    LABELS --> POSITIONING
    POSITIONING --> FORMATTING
    CONTENT --> LABELS
```

**Key Features:**
- Dynamically positions labels over UI elements based on `elementId` [src/components/ShortcutGuide/ShortcutGuide.vue:38-57]()
- Platform-aware modifier key display (Cmd on macOS, Ctrl on others) [src/components/ShortcutGuide/shortcut.const.js:1-2]()
- Comprehensive shortcut definitions for all major UI actions [src/components/ShortcutGuide/shortcut.const.js:106-211]()

**Sources:** [src/components/ShortcutGuide/ShortcutGuide.vue:1-134](), [src/components/ShortcutGuide/shortcut.const.js:1-212]()

## Component Communication Patterns

ChatALL components communicate through several patterns: Vuex store mutations, direct event emission, and prop passing.

```mermaid
graph TB
    subgraph "State Management Flow"
        STORE["`Vuex Store
        currentChatIndex
        selectedResponses
        activeBots`"]
        MUTATIONS["`Store Mutations
        setBotSelected
        selectChat
        sendPrompt`"]
    end
    
    subgraph "Event Emission"
        PARENT["`Parent Components
        App.vue, ChatDrawer`"]
        CHILD["`Child Components
        FooterBar, ChatResponse`"]
        EVENTS["`Custom Events
        @update:open
        @focusTextarea
        @updateActiveBots`"]
    end
    
    subgraph "Prop Passing"
        PROPS["`Component Props
        :chat, :messages
        :columns, :activeBots`"]
        COMPUTED["`Computed Properties
        reactive updates`"]
    end
    
    STORE --> MUTATIONS
    MUTATIONS --> PARENT
    PARENT --> CHILD
    CHILD --> EVENTS
    EVENTS --> PARENT
    
    PARENT --> PROPS
    PROPS --> COMPUTED
    COMPUTED --> CHILD
```

**Key Communication Examples:**
- **Bot State Updates**: `FooterBar` emits `updateActiveBots` to parent [src/components/Footer/FooterBar.vue:149]()
- **Chat Selection**: `ChatDrawerItem` emits `selectChat` event [src/components/ChatDrawer/ChatDrawerItem.vue:84]()
- **Modal Control**: Components use `v-model:open` pattern for modal visibility [src/components/PromptModal.vue:147]()

**Sources:** [src/components/Footer/FooterBar.vue:147-218](), [src/components/ChatDrawer/ChatDrawerItem.vue:62-67](), [src/components/PromptModal.vue:146-147]()

---

# Page: Message Display System

# Message Display System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Messages/ChatMessages.vue](src/components/Messages/ChatMessages.vue)
- [src/components/Messages/ChatPrompt.vue](src/components/Messages/ChatPrompt.vue)
- [src/components/Messages/ChatThread.vue](src/components/Messages/ChatThread.vue)
- [src/helpers/scroll-helper.js](src/helpers/scroll-helper.js)

</details>



## Purpose and Scope

The Message Display System is responsible for rendering chat conversations between users and multiple AI bots in ChatALL's main interface. This system handles the visual presentation of user prompts and bot responses, implements message grouping logic, manages threading for follow-up conversations, and provides automatic scrolling behavior. The system integrates with ChatALL's IndexedDB-based message storage and supports both grid-based multi-bot response display and single-column thread views.

For information about how messages are stored and persisted, see [State Management](#2.4). For details about the bot integration that generates these messages, see [Bot System](#3).

## Core Components Architecture

The message display system consists of three main Vue.js components that work together to render chat conversations:

```mermaid
graph TB
    subgraph "Message Display Components"
        ChatMessages["ChatMessages.vue<br/>Main message container"]
        ChatPrompt["ChatPrompt.vue<br/>User prompt display"]
        ChatResponse["ChatResponse.vue<br/>Bot response display"]
        ChatThread["ChatThread.vue<br/>Thread conversation view"]
    end
    
    subgraph "Data Sources"
        MessagesTable["Messages.table<br/>IndexedDB"]
        ThreadsTable["Threads.table<br/>IndexedDB"]
        VuexStore["Vuex Store<br/>currentChatIndex"]
    end
    
    subgraph "Helper Systems"
        ScrollHelper["scroll-helper.js<br/>Auto-scroll logic"]
        DexieLiveQuery["Dexie liveQuery<br/>Reactive data"]
    end
    
    ChatMessages --> ChatPrompt
    ChatMessages --> ChatResponse
    ChatMessages --> MessagesTable
    ChatMessages --> VuexStore
    ChatMessages --> ScrollHelper
    ChatMessages --> DexieLiveQuery
    
    ChatThread --> ChatPrompt
    ChatThread --> ChatResponse
    ChatThread --> ThreadsTable
    ChatThread --> DexieLiveQuery
```

Sources: [src/components/Messages/ChatMessages.vue:1-147](), [src/components/Messages/ChatPrompt.vue:1-69](), [src/components/Messages/ChatThread.vue:1-86](), [src/helpers/scroll-helper.js:1-20]()

## Message Data Flow and Rendering

The system uses Dexie's `liveQuery` to reactively update the display when new messages arrive. The data flow follows this pattern:

```mermaid
sequenceDiagram
    participant Store as "Vuex Store"
    participant ChatMessages as "ChatMessages.vue"
    participant LiveQuery as "createChatMessageLiveQuery"
    participant MessagesTable as "Messages.table"
    participant UI as "Message Grid"
    
    Store->>ChatMessages: "currentChatIndex change"
    ChatMessages->>LiveQuery: "Subscribe to chat messages"
    LiveQuery->>MessagesTable: "Query by chatIndex"
    MessagesTable-->>LiveQuery: "Raw message array"
    LiveQuery->>LiveQuery: "Group messages by type and className"
    LiveQuery-->>ChatMessages: "currentChatMessages.value = groupedMessage"
    ChatMessages->>UI: "Render ChatPrompt and ChatResponse components"
    ChatMessages->>ChatMessages: "autoScrollToBottom()"
```

The core message querying and grouping logic is implemented in the `createChatMessageLiveQuery` function at [src/components/Messages/ChatMessages.vue:58-92](). This function:

1. Queries all messages for the current chat using `Messages.table.where("chatIndex").equals(index)`
2. Sorts messages by `createdTime` 
3. Groups responses by `className` (bot type) while preserving prompt order
4. Excludes hidden messages (`message.hide !== true`)

Sources: [src/components/Messages/ChatMessages.vue:58-92](), [src/components/Messages/ChatMessages.vue:94-118]()

## Message Grouping and Threading System

### Main Chat Message Grouping

Messages are organized into two types with different grouping behavior:

| Message Type | Grouping Logic | Display Behavior |
|--------------|----------------|------------------|
| `prompt` | Individual messages | Spans full grid width |
| Response | Grouped by `className` | One column per bot type |

The grouping algorithm at [src/components/Messages/ChatMessages.vue:66-88]() creates arrays of responses from the same bot class, enabling carousel-style display of multiple responses from the same bot.

### Threading System

The threading system uses a separate `ChatThread` component for follow-up conversations:

```mermaid
graph LR
    subgraph "Main Chat View"
        MainPrompt["User Prompt<br/>grid-column: 1 / span columns"]
        BotResponse1["Bot Response 1<br/>className: ChatGPTBot"]
        BotResponse2["Bot Response 2<br/>className: ClaudeBot"] 
        BotResponse3["Bot Response 3<br/>className: GeminiBot"]
    end
    
    subgraph "Thread View"
        ThreadPrompt["Follow-up Prompt<br/>isThread: true"]
        ThreadResponse["Thread Response<br/>columns: 1"]
    end
    
    MainPrompt -.-> ThreadPrompt
    BotResponse1 -.-> ThreadResponse
```

Thread messages are stored in the `Threads.table` and queried by `messageIndex` at [src/components/Messages/ChatThread.vue:44-83](). The threading system reuses the same grouping logic but renders in a single-column layout.

Sources: [src/components/Messages/ChatMessages.vue:66-88](), [src/components/Messages/ChatThread.vue:44-83]()

## Grid Layout System

The message display uses CSS Grid to arrange prompts and responses in a multi-column layout:

### Grid Configuration

The grid system is controlled by the `columns` prop and implements these layout rules:

- **Prompts**: Span full width using `grid-column: 1 / span var(--columns)` 
- **Responses**: Each bot response takes one column in the grid
- **Dynamic columns**: Grid template updates reactively via `gridTemplateColumns` computed property

The grid template is calculated as `repeat(${props.columns}, 1fr)` at [src/components/Messages/ChatMessages.vue:56]().

### Component Layout Properties

| Component | CSS Grid Behavior | Width |
|-----------|------------------|-------|
| `ChatPrompt` | `grid-column: 1 / span var(--columns)` | `fit-content` |
| `ChatResponse` | Auto-placement in available column | `100%` |
| Thread components | `columns: 1` override | Single column |

Sources: [src/components/Messages/ChatMessages.vue:12](), [src/components/Messages/ChatPrompt.vue:54](), [src/components/Messages/ChatMessages.vue:56]()

## Scroll Management

The system implements intelligent auto-scrolling behavior to keep the latest messages visible:

### Auto-Scroll Logic

```mermaid
flowchart TD
    NewMessage["New message arrives"]
    CheckAutoScroll{"autoScroll === true?"}
    ScrollToBottom["scrollToBottom({immediately: true})"]
    NoScroll["No automatic scroll"]
    UserScroll["User scrolls manually"]
    UpdateAutoScroll["onScroll() updates autoScroll flag"]
    
    NewMessage --> CheckAutoScroll
    CheckAutoScroll -->|Yes| ScrollToBottom
    CheckAutoScroll -->|No| NoScroll
    UserScroll --> UpdateAutoScroll
    UpdateAutoScroll --> CheckAutoScroll
```

The auto-scroll system tracks user scroll position and only auto-scrolls when the user is already near the bottom of the page. The threshold is 40 pixels from the bottom at [src/helpers/scroll-helper.js:16]().

### Scroll Triggers

- **Chat switching**: Immediate scroll to bottom when `currentChatIndex` changes
- **New messages**: Auto-scroll if user is near bottom (`autoScrollToBottom()`)
- **Thread updates**: Auto-scroll in thread view after message grouping

Sources: [src/helpers/scroll-helper.js:1-20](), [src/components/Messages/ChatMessages.vue:90](), [src/components/Messages/ChatMessages.vue:110-113]()

## Data Persistence Integration

The message display system integrates with ChatALL's IndexedDB storage through two main tables:

### Message Storage Schema

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `Messages.table` | Main chat messages | `chatIndex`, `type`, `className`, `hide`, `createdTime` |
| `Threads.table` | Thread conversations | `messageIndex`, `messagePromptIndex`, `type`, `className` |

### Loading State Management

The system handles loading states during chat transitions:

1. Set `loading.value = true` when switching chats
2. Unsubscribe from previous chat's live query  
3. Subscribe to new chat's message query
4. Set `loading.value = false` when first data arrives
5. Perform initial scroll to bottom

Message completion tracking is handled by marking incomplete messages as `done: true` on component mount at [src/components/Messages/ChatMessages.vue:121-124]().

Sources: [src/components/Messages/ChatMessages.vue:97-118](), [src/components/Messages/ChatMessages.vue:121-124](), [src/components/Messages/ChatThread.vue:44-50]()

---

# Page: State Management

# State Management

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



## Purpose and Scope

This document covers ChatALL's state management architecture, including the Vuex store structure, data persistence mechanisms, and reactive data flow patterns. It explains how application state is organized, persisted, and synchronized across the Vue.js frontend and Electron main process.

For information about the user interface components that consume this state, see [User Interface Components](#2.2). For details about the message display system's state integration, see [Message Display System](#2.3).

## State Management Architecture

ChatALL uses a layered state management approach combining Vuex for reactive state, local persistence for settings, and IndexedDB for structured data storage.

```mermaid
graph TB
    subgraph "Vue Components"
        APP["App.vue"]
        COMPONENTS["UI Components"]
        SETTINGS["SettingsModal.vue"]
    end
    
    subgraph "Vuex Store Layer"
        STORE["store/index.js"]
        MUTATIONS["Mutations"]
        ACTIONS["Actions"]
        GETTERS["Getters"]
    end
    
    subgraph "Persistence Layer"
        VUEX_PERSIST["VuexPersistence"]
        LOCALFORAGE["localforage"]
        LOCALSTORAGE["localStorage"]
    end
    
    subgraph "Database Layer"
        CHATS_DB["Chats (Dexie)"]
        MESSAGES_DB["Messages (Dexie)"]
        THREADS_DB["Threads (Dexie)"]
    end
    
    subgraph "Queue System"
        MESSAGE_QUEUE["messageQueue"]
        THREAD_QUEUE["threadMessageQueue"]
    end
    
    APP --> STORE
    COMPONENTS --> STORE
    SETTINGS --> STORE
    
    STORE --> MUTATIONS
    STORE --> ACTIONS
    STORE --> GETTERS
    
    VUEX_PERSIST --> LOCALFORAGE
    VUEX_PERSIST --> LOCALSTORAGE
    
    STORE --> VUEX_PERSIST
    
    ACTIONS --> CHATS_DB
    ACTIONS --> MESSAGES_DB
    ACTIONS --> THREADS_DB
    
    ACTIONS --> MESSAGE_QUEUE
    ACTIONS --> THREAD_QUEUE
```

Sources: [src/store/index.js:1-646](), [src/App.vue:162-323](), [src/main.js:42-55]()

## State Structure and Organization

The Vuex store maintains a comprehensive state object containing application settings, bot configurations, and UI preferences.

### Core State Properties

| Category | Properties | Purpose |
|----------|------------|---------|
| **Application** | `uuid`, `lang`, `theme`, `mode` | App identity and appearance |
| **UI Layout** | `columns`, `isChatDrawerOpen`, `general` | Interface configuration |
| **Bot APIs** | `openaiApi`, `claudeApi`, `geminiApi`, etc. | API credentials and settings |
| **Chat System** | `currentChatIndex`, `prompts`, `actions` | Chat management |
| **User Selections** | `selectedResponses` | Multi-response selection state |

```mermaid
graph LR
    subgraph "State Categories"
        APP_STATE["Application State<br/>uuid, lang, theme"]
        BOT_CONFIGS["Bot Configurations<br/>openaiApi, claudeApi, etc."]
        UI_STATE["UI State<br/>columns, drawer, general"]
        CHAT_STATE["Chat State<br/>currentChatIndex, prompts"]
        SELECTION_STATE["Selection State<br/>selectedResponses"]
    end
    
    subgraph "Persistence Strategies"
        VUEX_PERSIST_LAYER["VuexPersistence<br/>localforage"]
        INDEXEDDB_LAYER["IndexedDB<br/>Dexie tables"]
        MEMORY_ONLY["Memory Only<br/>updateCounter"]
    end
    
    APP_STATE --> VUEX_PERSIST_LAYER
    BOT_CONFIGS --> VUEX_PERSIST_LAYER
    UI_STATE --> VUEX_PERSIST_LAYER
    CHAT_STATE --> INDEXEDDB_LAYER
    SELECTION_STATE --> MEMORY_ONLY
```

Sources: [src/store/index.js:25-154](), [src/store/index.js:13-23]()

## Data Persistence Architecture

ChatALL implements a dual-persistence strategy: Vuex-persist for application settings and Dexie for structured chat data.

```mermaid
graph TB
    subgraph "Application Layer"
        VUEX_STORE["Vuex Store"]
        COMPONENTS["Vue Components"]
    end
    
    subgraph "Persistence Middleware"
        VUEX_PERSIST["VuexPersistence<br/>key: 'chatall-app'"]
        DEEP_TO_RAW["deepToRaw()<br/>Sanitization"]
    end
    
    subgraph "Storage Backends"
        LOCALFORAGE["localforage<br/>Settings & Config"]
        INDEXEDDB["IndexedDB<br/>via Dexie"]
    end
    
    subgraph "Database Tables"
        CHATS_TABLE["Chats.table<br/>Chat metadata"]
        MESSAGES_TABLE["Messages.table<br/>Prompt/Response pairs"]
        THREADS_TABLE["Threads.table<br/>Thread conversations"]
    end
    
    VUEX_STORE --> VUEX_PERSIST
    VUEX_PERSIST --> DEEP_TO_RAW
    DEEP_TO_RAW --> LOCALFORAGE
    
    COMPONENTS --> CHATS_TABLE
    COMPONENTS --> MESSAGES_TABLE
    COMPONENTS --> THREADS_TABLE
    
    CHATS_TABLE --> INDEXEDDB
    MESSAGES_TABLE --> INDEXEDDB
    THREADS_TABLE --> INDEXEDDB
```

Sources: [src/store/index.js:13-23](), [src/store/index.js:622-645](), [src/store/chats.js](), [src/store/messages.js](), [src/store/threads.js]()

### Persistence Strategy Details

**VuexPersistence Configuration:**
- Key: `"chatall-app"`
- Storage: `localforage` (IndexedDB fallback to localStorage)
- Reducer function excludes transient state (`updateCounter`, `selectedResponses`)
- `deepToRaw()` function sanitizes Vue reactivity proxies before storage

**Dexie Database Tables:**
- **Chats**: Chat metadata, bot selections, context
- **Messages**: Individual prompts and responses  
- **Threads**: Threaded conversations within messages

Sources: [src/store/index.js:13-23](), [src/store/index.js:622-645]()

## State Mutations and Data Flow

ChatALL uses a structured approach to state changes through Vuex mutations and actions, with specialized handling for async operations.

### Mutation Categories

| Category | Examples | Purpose |
|----------|----------|---------|
| **Bot Management** | `setBotSelected`, `addFavoriteBot` | Bot configuration |
| **API Settings** | `setOpenaiApi`, `setClaudeApi` | Credential management |
| **Chat Operations** | `clearMessages`, `setLatestPromptIndex` | Chat state updates |
| **UI Controls** | `changeColumns`, `setIsChatDrawerOpen` | Interface state |
| **Prompt System** | `addPrompt`, `editPrompt` | Prompt management |

```mermaid
sequenceDiagram
    participant COMPONENT as "Vue Component"
    participant STORE as "Vuex Store"
    participant PERSISTENCE as "VuexPersistence"
    participant LOCALFORAGE as "localforage"
    participant DEXIE as "Dexie Tables"
    
    COMPONENT->>STORE: "commit('setBotSelected')"
    STORE->>DEXIE: "Chats.table.update()"
    STORE->>PERSISTENCE: "State changed"
    PERSISTENCE->>LOCALFORAGE: "Persist to storage"
    
    COMPONENT->>STORE: "dispatch('sendPrompt')"
    STORE->>DEXIE: "Messages.add()"
    STORE->>COMPONENT: "Bot response updates"
```

Sources: [src/store/index.js:155-467](), [src/store/index.js:468-606]()

### Async Action Pattern

The store implements async actions for operations involving database persistence and bot communication:

**Action Examples:**
- `sendPrompt`: Creates messages, dispatches to bots
- `sendPromptInThread`: Handles threaded conversations  
- `updateMessage`: Queues message updates for batch processing
- `setBotSelected`: Updates bot selection state

Sources: [src/store/index.js:482-606]()

## Component Integration Patterns

Vue components integrate with the state management system through computed properties, reactive queries, and direct store access.

```mermaid
graph LR
    subgraph "Component Layer"
        APP_VUE["App.vue<br/>Root component"]
        SETTINGS_VUE["SettingsModal.vue<br/>Settings editor"]
        CHAT_COMPONENTS["Chat Components<br/>Messages, Footer"]
    end
    
    subgraph "State Access Patterns"
        USE_STORE["useStore()<br/>Composition API"]
        COMPUTED["computed(() => store.state)"]
        LIVE_QUERY["useObservable(liveQuery())"]
        DIRECT_COMMIT["store.commit()"]
    end
    
    subgraph "State Sources"
        VUEX_STATE["Vuex State"]
        DEXIE_QUERIES["Dexie Live Queries"]
        IPC_EVENTS["IPC Events"]
    end
    
    APP_VUE --> USE_STORE
    SETTINGS_VUE --> COMPUTED
    CHAT_COMPONENTS --> LIVE_QUERY
    
    USE_STORE --> VUEX_STATE
    COMPUTED --> VUEX_STATE
    LIVE_QUERY --> DEXIE_QUERIES
    DIRECT_COMMIT --> VUEX_STATE
    
    IPC_EVENTS --> VUEX_STATE
```

Sources: [src/App.vue:162-167](), [src/App.vue:209-216](), [src/components/SettingsModal.vue:89-135]()

### Key Integration Examples

**Reactive Current Chat:**
```javascript
const currentChat = useObservable(
  liveQuery(() => Chats.table.orderBy("selectedTime").last())
);
```

**Settings State Binding:**
```javascript
const lang = computed(() => store.state.lang);
const setCurrentLanguage = (lang) => {
  store.commit("setCurrentLanguage", lang);
};
```

**IPC State Synchronization:**
```javascript
ipcRenderer.on("commit", (e, mutation, value) => {
  store.commit(mutation, value);
});
```

Sources: [src/App.vue:209-216](), [src/components/SettingsModal.vue:197-203](), [src/main.js:53-55]()

## Queue-Based Message Updates

ChatALL implements a queue system for handling high-frequency message updates during bot streaming responses.

```mermaid
graph TD
    subgraph "Update Sources"
        BOT_RESPONSES["Bot Streaming<br/>Responses"]
        THREAD_RESPONSES["Thread<br/>Responses"]
    end
    
    subgraph "Queue System"
        MESSAGE_QUEUE["messageQueue<br/>Main messages"]
        THREAD_QUEUE["threadMessageQueue<br/>Thread messages"]
        QUEUE_PROCESSOR["Queue Processor<br/>Debounced updates"]
    end
    
    subgraph "Database Updates"
        MESSAGES_UPDATE["Messages.table.update()"]
        THREADS_UPDATE["Threads.table.update()"]
        UI_REFRESH["UI Reactivity"]
    end
    
    BOT_RESPONSES --> MESSAGE_QUEUE
    THREAD_RESPONSES --> THREAD_QUEUE
    
    MESSAGE_QUEUE --> QUEUE_PROCESSOR
    THREAD_QUEUE --> QUEUE_PROCESSOR
    
    QUEUE_PROCESSOR --> MESSAGES_UPDATE
    QUEUE_PROCESSOR --> THREADS_UPDATE
    
    MESSAGES_UPDATE --> UI_REFRESH
    THREADS_UPDATE --> UI_REFRESH
```

Sources: [src/store/queue.js](), [src/store/index.js:576-601](), [src/App.vue:289-291]()

The queue system prevents database write contention during rapid bot response streaming while maintaining UI responsiveness through debounced batch updates.

---

# Page: Internationalization System

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bots/index.js](src/bots/index.js)
- [src/i18n/locales/de.json](src/i18n/locales/de.json)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/es.json](src/i18n/locales/es.json)
- [src/i18n/locales/fr.json](src/i18n/locales/fr.json)
- [src/i18n/locales/it.json](src/i18n/locales/it.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/ko.json](src/i18n/locales/ko.json)
- [src/i18n/locales/ru.json](src/i18n/locales/ru.json)
- [src/i18n/locales/vi.json](src/i18n/locales/vi.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/i18n/locales/zhtw.json](src/i18n/locales/zhtw.json)

</details>



The internationalization (i18n) system provides multi-language support throughout ChatALL's user interface and bot integrations. This system manages translations for UI components, error messages, bot names, and configuration options across multiple languages including English, Chinese (Simplified and Traditional), Japanese, Korean, Spanish, German, Italian, Russian, and Vietnamese.

For information about user interface components that consume these translations, see [User Interface Components](#2.2). For details about bot configuration and settings, see [Bot Settings and Configuration](#4.1).

## Architecture Overview

The i18n system operates as a centralized translation service that maps locale keys to localized strings across the entire application. The system follows a hierarchical key structure that mirrors the application's component organization.

```mermaid
graph TB
    subgraph "Application Layer"
        VueApp["Vue.js Application"]
        BotManager["Bot Manager"]
        SettingsUI["Settings UI"]
        ChatUI["Chat Interface"]
    end
    
    subgraph "I18n System"
        I18nCore["Vue I18n Core"]
        LocaleLoader["Locale Loader"]
    end
    
    subgraph "Locale Files"
        EnLocale["en.json"]
        ZhLocale["zh.json"]
        JaLocale["ja.json"]
        KoLocale["ko.json"]
        EsLocale["es.json"]
        DeLocale["de.json"]
        ItLocale["it.json"]
        RuLocale["ru.json"]
        ViLocale["vi.json"]
        ZhtwLocale["zhtw.json"]
    end
    
    VueApp --> I18nCore
    BotManager --> I18nCore
    SettingsUI --> I18nCore
    ChatUI --> I18nCore
    
    I18nCore --> LocaleLoader
    
    LocaleLoader --> EnLocale
    LocaleLoader --> ZhLocale
    LocaleLoader --> JaLocale
    LocaleLoader --> KoLocale
    LocaleLoader --> EsLocale
    LocaleLoader --> DeLocale
    LocaleLoader --> ItLocale
    LocaleLoader --> RuLocale
    LocaleLoader --> ViLocale
    LocaleLoader --> ZhtwLocale
```

Sources: [src/i18n/locales/en.json:1-400](), [src/i18n/locales/zh.json:1-397](), [src/bots/index.js:1-249]()

## Locale File Structure

Each locale file follows a standardized hierarchical structure that organizes translations into logical groups corresponding to application features and components.

### Translation Hierarchy

```mermaid
graph TD
    LocaleFile["Locale File (e.g., en.json)"]
    
    LocaleFile --> Settings["settings"]
    LocaleFile --> Common["common"]
    LocaleFile --> Header["header"]
    LocaleFile --> Footer["footer"]
    LocaleFile --> Error["error"]
    LocaleFile --> Modal["modal"]
    LocaleFile --> Chat["chat"]
    LocaleFile --> Bot["bot"]
    LocaleFile --> BotSpecific["Bot-Specific Sections"]
    LocaleFile --> Vuetify["$vuetify"]
    
    Settings --> SettingsKeys["enable, title, language, theme, etc."]
    Common --> CommonKeys["apiKey"]
    Header --> HeaderKeys["clearMessages, yes, no, columns"]
    Footer --> FooterKeys["chooseFavorite, sendPrompt, tags"]
    Error --> ErrorKeys["error, failedConnectUrl, requireLogin"]
    Modal --> ModalKeys["confirmHide, done, cancel"]
    Chat --> ChatKeys["name, newChat, actions, export/import"]
    Bot --> BotKeys["creatingConversation, disabled, waiting"]
    
    BotSpecific --> OpenAI["openaiApi"]
    BotSpecific --> Claude["claudeApi"]
    BotSpecific --> Gemini["geminiApi"]
    BotSpecific --> Azure["azureOpenaiApi"]
    BotSpecific --> Bing["bingChat"]
    
    OpenAI --> OpenAIKeys["name, temperature, models"]
    Claude --> ClaudeKeys["name, model variants"]
    Gemini --> GeminiKeys["name, topK, topP"]
```

Sources: [src/i18n/locales/en.json:2-19](), [src/i18n/locales/zh.json:2-19]()

### Core Translation Categories

| Category | Purpose | Example Keys |
|----------|---------|-------------|
| `settings` | Application configuration UI | `language`, `theme`, `loginOrOut` |
| `common` | Shared UI elements | `apiKey` |
| `header` | Top navigation and controls | `clearMessages`, `singleColumn` |
| `footer` | Bottom UI with bot selection | `chooseFavorite`, `enableAll` |
| `error` | Error messages and notifications | `failedConnectUrl`, `requireLogin` |
| `modal` | Dialog and confirmation windows | `confirmHide`, `done`, `cancel` |
| `chat` | Chat interface and history | `newChat`, `exportImport`, `actions` |
| `bot` | General bot behavior | `disabled`, `waiting`, `pastRounds` |

Sources: [src/i18n/locales/en.json:2-105]()

## Bot Name Localization System

The i18n system provides specialized support for localizing bot names and their model variants. Each bot integration defines its own translation section with localized display names and configuration options.

### Bot Translation Mapping

```mermaid
graph LR
    subgraph "Bot Classes"
        OpenAIAPIBot["OpenAIAPI35Bot"]
        ClaudeAPIBot["ClaudeAPIOpusBot"]
        GeminiAPIBot["GeminiAPIBot"]
        BingChatBot["BingChatBalancedBot"]
        AzureOpenAIBot["AzureOpenAIAPIBot"]
    end
    
    subgraph "Translation Keys"
        OpenAIKey["openaiApi.name"]
        ClaudeKey["claudeApi.name"]
        GeminiKey["geminiApi.name"]
        BingKey["bingChat.name"]
        AzureKey["azureOpenaiApi.name"]
    end
    
    subgraph "Localized Names"
        OpenAINames["'OpenAI API' | 'OpenAI API'"]
        ClaudeNames["'Claude API' | 'Claude API'"]
        GeminiNames["'Gemini API' | 'Gemini API'"]
        BingNames["'Copilot' | 'Copilot'"]
        AzureNames["'Azure OpenAI Service' | 'Azure OpenAI 服务'"]
    end
    
    OpenAIAPIBot --> OpenAIKey
    ClaudeAPIBot --> ClaudeKey
    GeminiAPIBot --> GeminiKey
    BingChatBot --> BingKey
    AzureOpenAIBot --> AzureKey
    
    OpenAIKey --> OpenAINames
    ClaudeKey --> ClaudeNames
    GeminiKey --> GeminiNames
    BingKey --> BingNames
    AzureKey --> AzureNames
```

Sources: [src/i18n/locales/en.json:230-252](), [src/i18n/locales/zh.json:230-252](), [src/bots/index.js:18-47]()

### Model Variant Translations

Many bots support multiple model variants, each with its own localized name:

| Bot Family | Translation Key | Model Variants |
|------------|----------------|----------------|
| OpenAI API | `openaiApi` | `gpt-35-turbo`, `gpt-4`, `gpt-4o`, `o1`, `o3` |
| Claude API | `claudeApi` | `claude-3-opus`, `claude-3-5-sonnet`, `claude-3-5-haiku` |
| Gemini API | `geminiApi` | `gemini-pro`, `gemini-15-pro-latest`, `gemini-20-flash-001` |
| Azure OpenAI | `azureOpenaiApi` | Includes temperature settings and deployment configuration |

Sources: [src/i18n/locales/en.json:234-251](), [src/i18n/locales/en.json:130-135](), [src/i18n/locales/en.json:166-170]()

### Bot Configuration Parameters

Each bot type includes localized strings for its configuration parameters:

```mermaid
graph TD
    BotConfig["Bot Configuration"]
    
    BotConfig --> OpenAIConfig["OpenAI Configuration"]
    BotConfig --> ClaudeConfig["Claude Configuration"]
    BotConfig --> GeminiConfig["Gemini Configuration"]
    BotConfig --> AzureConfig["Azure Configuration"]
    
    OpenAIConfig --> OpenAIParams["temperature, alterUrl, model selection"]
    ClaudeConfig --> ClaudeParams["model variants"]
    GeminiConfig --> GeminiParams["topK, topP, model selection"]
    AzureConfig --> AzureParams["apiKey, instanceName, deploymentName, apiVersion"]
    
    OpenAIParams --> OpenAILabels["'Temperature', 'Alternate Base URL'"]
    ClaudeParams --> ClaudeLabels["'claude-3-opus', 'claude-3.5-sonnet'"]
    GeminiParams --> GeminiLabels["'topK', 'topP'"]
    AzureParams --> AzureLabels["'Key', 'Instance Name', 'Deployment Name'"]
```

Sources: [src/i18n/locales/en.json:109-122](), [src/i18n/locales/en.json:230-252](), [src/i18n/locales/en.json:164-175]()

## Regional Bot Name Variations

The system supports region-specific bot names and cultural adaptations:

### Chinese AI Services

Chinese AI services receive special localization treatment with native names:

| Bot Class | English Name | Chinese Name (Simplified) | Chinese Name (Traditional) |
|-----------|--------------|---------------------------|----------------------------|
| `QianWenBot` | QianWen | 通义千问 | 通義千問 |
| `ErnieBot` | ERNIE | 文心一言 | 文心一言 |
| `SparkBot` | iFlytek Spark | 讯飞星火 | 訊飛星火 |
| `ChatGLMBot` | ChatGLM | 智谱清言 | 智譜清言 |
| `SkyWorkBot` | SkyWork | 天工 | 天工 |

Sources: [src/i18n/locales/en.json:263-282](), [src/i18n/locales/zh.json:263-282](), [src/i18n/locales/zhtw.json:263-282]()

### Bot Categorization Tags

The i18n system supports localized bot categorization through footer tags:

```mermaid
graph LR
    BotTags["Bot Tags"]
    
    BotTags --> Free["free"]
    BotTags --> Paid["paid"]
    BotTags --> OpenSource["openSource"]
    BotTags --> API["api"]
    BotTags --> MadeInChina["madeInChina"]
    
    Free --> FreeLabels["'Free' | '免费' | '무료'"]
    Paid --> PaidLabels["'Paid' | '付费' | '유료'"]
    OpenSource --> OSLabels["'Open Source' | '开源' | '오픈 소스'"]
    API --> APILabels["'API' | 'API' | 'API'"]
    MadeInChina --> ChinaLabels["'Made in China' | '中国制造' | '중국산'"]
```

Sources: [src/i18n/locales/en.json:36-43](), [src/i18n/locales/zh.json:36-43](), [src/i18n/locales/ko.json:36-43](), [src/bots/index.js:234-246]()

## Integration Points

The internationalization system integrates with multiple application components through standardized translation key lookups and dynamic content rendering.

### Vue.js Component Integration

Vue components access translations through the i18n system using key-based lookups that correspond to the hierarchical structure in locale files.

### Settings and Configuration

The settings interface relies heavily on i18n for:
- Language selection prompts
- Theme configuration labels  
- Bot configuration parameter names
- Help text and descriptions

Sources: [src/i18n/locales/en.json:2-19](), [src/i18n/locales/en.json:109-122]()

### Error Message Localization

Error handling throughout the application uses localized error messages for:
- Connection failures
- Authentication requirements
- Server communication issues
- CAPTCHA and challenge prompts

Sources: [src/i18n/locales/en.json:45-51]()

### Dynamic Content Support

The system supports dynamic content insertion through parameterized translations using Vue i18n's interpolation syntax, enabling contextual error messages and status updates with bot names and URLs.

Sources: [src/i18n/locales/en.json:47-50](), [src/i18n/locales/en.json:197]()

---

# Page: Bot System

# Bot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bots/Bot.js](src/bots/Bot.js)
- [src/bots/SparkBot.js](src/bots/SparkBot.js)

</details>



The Bot System is the core architecture that enables ChatALL to communicate with multiple AI services simultaneously. It provides a unified interface for sending prompts to various AI models and processing their responses, whether they are web-based services or API-based models.

For information about creating new bot integrations, see [Adding New Bots](#5.2).

## Overview

The Bot System consists of a base class hierarchy, a bot registry, message handling mechanisms, and integration with the state management system. It supports different types of AI services through specialized bot implementations while maintaining a consistent interface for the rest of the application.

### System Architecture Diagram

```mermaid
graph TD
    User["User"] -->|"enters prompt"| ChatInterface["Chat Interface"]
    ChatInterface -->|"sendPrompt action"| VuexStore["Vuex Store"]
    VuexStore -->|"calls all[]"| BotsIndex["bots/index.js"]
    BotsIndex -->|"returns instances"| BotInstances["Bot.getInstance()"]
    VuexStore -->|"calls sendPrompt()"| BotInstances
    
    BotInstances -->|"calls _sendPrompt()"| ConcreteBot["SparkBot, OpenAIAPIBot, etc."]
    ConcreteBot -->|"HTTP/SSE requests"| AIServices["External AI APIs"]
    AIServices -->|"streaming response"| ConcreteBot
    ConcreteBot -->|"onUpdateResponse()"| VuexStore
    VuexStore -->|"reactive updates"| ChatInterface
    
    subgraph "Bot Registry (bots/index.js)"
        AllBots["all[] array"]
        BotTags["botTags object"]
        GetBotByClassName["getBotByClassName()"]
    end
    
    subgraph "Base Classes"
        BotJS["Bot.js"]
        LangChainBot["LangChainBot.js"]  
        GradioBot["GradioBot.js"]
    end
    
    BotsIndex -->|"exports"| AllBots
    BotsIndex -->|"exports"| BotTags
    BotsIndex -->|"exports"| GetBotByClassName
```

Sources:
- [src/bots/index.js:1-239]()
- [src/bots/Bot.js:1-307]()
- [src/bots/SparkBot.js:1-131]()

## Bot Class Hierarchy

The Bot System is built around a class hierarchy that defines common behavior while allowing specialized implementations for different AI services.

### Bot Class Hierarchy

```mermaid
classDiagram
    class Bot {
        +static _brandId: string
        +static _className: string  
        +static _model: string
        +static _logoFilename: string
        +static _isDarkLogo: boolean
        +static _loginUrl: string
        +static _userAgent: string
        +static _lock: AsyncLock
        +static _isAvailable: boolean
        +static _settingsComponent: string
        +static _outputFormat: string
        +disabled: boolean
        +getInstance()
        +getLogo()
        +getBrandName()
        +getModelName() 
        +getFullname()
        +sendPrompt(prompt, onUpdateResponse, callbackParam)
        +_sendPrompt(prompt, onUpdateResponse, callbackParam)*
        +checkAvailability()
        +_checkAvailability()*
        +createChatContext()
        +getChatContext(createIfNotExists)
        +setChatContext(context)
        +acquireLock(key, lockedFn, onLockUnavailable)
    }
    
    class SparkBot {
        +static _brandId: "spark"
        +static _className: "SparkBot"
        +static _logoFilename: "spark-logo.png"
        +static _loginUrl: "https://xinghuo.xfyun.cn/"
        +static _lock: AsyncLock
        +getGtToken()
        +_checkAvailability()
        +createChatContext()
        +_sendPrompt(prompt, onUpdateResponse, callbackParam)
    }
    
    class LoginError {
        +name: "LoginError"
        +message: string
    }
    
    Bot <|-- SparkBot
    Error <|-- LoginError
```

Sources:
- [src/bots/Bot.js:5-307]()
- [src/bots/SparkBot.js:8-131]()

### Base Bot Class

The `Bot` class in [src/bots/Bot.js:5-307]() provides the foundation for all bot implementations. It defines static properties, abstract methods, and common functionality.

#### Static Properties

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `_brandId` | string | i18n key for bot name | `"spark"` |
| `_className` | string | Class identifier | `"SparkBot"` |
| `_model` | string | Model identifier | `"text-davinci-002"` |
| `_logoFilename` | string | Logo file in public/bots/ | `"spark-logo.png"` |
| `_loginUrl` | string | Login page URL | `"https://xinghuo.xfyun.cn/"` |
| `_lock` | AsyncLock | Concurrency control | `new AsyncLock()` |
| `_isAvailable` | boolean | Availability status | `true/false` |
| `_settingsComponent` | string | Settings Vue component | `"SparkBotSettings.vue"` |

#### Core Methods

The `sendPrompt()` method [src/bots/Bot.js:172-218]() orchestrates the entire prompt sending flow:

1. **Availability Check**: Uses `isAvailable()` to verify bot status
2. **Lock Acquisition**: Calls `acquireLock()` for concurrent request management
3. **Delegate to Implementation**: Calls abstract `_sendPrompt()` method
4. **Error Handling**: Wraps errors with user-friendly messages using `wrapCollapsedSection()`

Abstract methods that subclasses must implement:
- `_sendPrompt(prompt, onUpdateResponse, callbackParam)` [src/bots/Bot.js:167-169]()
- `_checkAvailability()` [src/bots/Bot.js:231-233]()

#### Example Implementation (SparkBot)

```mermaid
sequenceDiagram
    participant User as "User"
    participant SparkBot as "SparkBot"
    participant XinghuoAPI as "xinghuo.xfyun.cn"
    participant SSE as "SSE Stream"
    
    User->>SparkBot: "_sendPrompt(prompt)"
    SparkBot->>SparkBot: "getChatContext()"
    SparkBot->>SparkBot: "getGtToken()"
    SparkBot->>XinghuoAPI: "POST /iflygpt-chat/u/chat_message/chat"
    XinghuoAPI->>SSE: "SSE stream"
    
    loop "Stream Response"
        SSE->>SparkBot: "event.data"
        SparkBot->>SparkBot: "Buffer.from(event.data, 'base64')"
        SparkBot->>User: "onUpdateResponse(callbackParam, {content, done: false})"
    end
    
    SSE->>SparkBot: "<end>"
    SparkBot->>User: "onUpdateResponse(callbackParam, {done: true})"
```

Sources:
- [src/bots/Bot.js:5-307]()
- [src/bots/SparkBot.js:8-131]()

## Bot Registry

The bot registry manages all available bot implementations and provides methods to access and categorize them.

```mermaid
graph TD
    BotRegistry["Bot Registry (bots/index.js)"]
    BotRegistry -->|"registers"| AllBots["all[] Array"]
    BotRegistry -->|"exports"| BotTags["botTags Categories"]
    
    subgraph "Bot Instances"
        OpenAIAPIBot["OpenAI API Bots"]
        BingChatBot["Bing Chat Bots"]
        ClaudeAPIBot["Claude API Bots"]
        OtherBots["Other Bots"]
    end
    
    AllBots -->|"contains"| OpenAIAPIBot
    AllBots -->|"contains"| BingChatBot
    AllBots -->|"contains"| ClaudeAPIBot
    AllBots -->|"contains"| OtherBots
    
    subgraph "Bot Categories"
        FreeBots["Free Bots"]
        PaidBots["Paid Bots"]
        APIBots["API Bots"]
        OpenSourceBots["Open Source Bots"]
    end
    
    BotTags -->|"contains"| FreeBots
    BotTags -->|"contains"| PaidBots
    BotTags -->|"contains"| APIBots
    BotTags -->|"contains"| OpenSourceBots
```

The bot registry in ChatALL:

1. Creates singleton instances of all available bots
2. Provides a method (`getBotByClassName`) to retrieve bots by their class name
3. Categorizes bots by type (free, paid, API, open source, etc.)
4. Handles bot disabling when needed

Sources:
- [src/bots/index.js:1-239]()

## Communication Flow

When a user sends a prompt, the following sequence occurs within the Bot System:

### Communication Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant ChatInterface as "Chat Interface"
    participant VuexStore as "Vuex Store"  
    participant BotsIndex as "bots/index.js"
    participant BotInstance as "Bot.sendPrompt()"
    participant ConcreteBot as "SparkBot._sendPrompt()"
    participant AIService as "xinghuo.xfyun.cn"
    
    User->>ChatInterface: "Enter prompt"
    ChatInterface->>VuexStore: "dispatch('sendPrompt', prompt)"
    VuexStore->>BotsIndex: "bots.all.filter(enabled)"
    BotsIndex-->>VuexStore: "selected bot instances"
    
    loop "For each enabled bot"
        VuexStore->>BotInstance: "bot.sendPrompt(prompt, onUpdateResponse, callbackParam)"
        BotInstance->>BotInstance: "isAvailable() check"
        BotInstance->>BotInstance: "acquireLock('sendPrompt', ...)"
        BotInstance->>ConcreteBot: "_sendPrompt(prompt, onUpdateResponse, callbackParam)"
        ConcreteBot->>AIService: "SSE POST request"
        
        loop "Stream response chunks"
            AIService-->>ConcreteBot: "event.data (base64)"
            ConcreteBot->>ConcreteBot: "Buffer.from(event.data, 'base64')"
            ConcreteBot-->>VuexStore: "onUpdateResponse(callbackParam, {content, done: false})"
            VuexStore-->>ChatInterface: "reactive state update"
        end
        
        AIService-->>ConcreteBot: "event.data === '<end>'"
        ConcreteBot-->>VuexStore: "onUpdateResponse(callbackParam, {done: true})"
    end
```

The `onUpdateResponse` callback pattern allows real-time streaming updates to the UI without blocking the main thread.

Sources:
- [src/bots/Bot.js:172-218]()
- [src/bots/SparkBot.js:64-129]()

## Chat Context Management

The Bot System handles persistence of conversation context for multi-turn interactions with AI services. Each bot can define its own structure for context.

### Chat Context Management

```mermaid
graph TD
    BotGetChatContext["Bot.getChatContext()"] -->|"reads from"| ChatsGetCurrentChat["Chats.getCurrentChat()"]
    ChatsGetCurrentChat -->|"returns chat.contexts[className]"| ExistingContext["Existing Context"]
    BotGetChatContext -->|"if null, calls"| BotCreateChatContext["Bot.createChatContext()"]
    
    BotCreateChatContext -->|"SparkBot: POST /create-chat-list"| XinghuoAPI["xinghuo.xfyun.cn"]
    XinghuoAPI -->|"returns response.data.id"| ChatId["Chat ID"]
    ChatId -->|"stored via"| BotSetChatContext["Bot.setChatContext()"]
    
    BotSetChatContext -->|"commit('setChatContext')"| VuexStore["Vuex Store"]  
    VuexStore -->|"updates chat.contexts[botClassname]"| IndexedDB["IndexedDB"]
    
    ExistingContext -->|"used in"| SendPrompt["_sendPrompt()"]
    ChatId -->|"used in"| SendPrompt
```

#### Context Structure by Bot Type

| Bot Type | Context Structure | Example |
|----------|------------------|---------|
| SparkBot | Chat ID (integer) | `42` |
| OpenAIAPIBot | Conversation array | `[{role: "user", content: "..."}, ...]` |
| BingChatBot | Conversation object | `{conversationId: "...", clientId: "..."}` |

The `getChatContext()` method [src/bots/Bot.js:254-263]() automatically creates new contexts when `createIfNotExists=true`.

Sources:
- [src/bots/Bot.js:254-274]()
- [src/bots/SparkBot.js:32-44]()

## Bot Types

ChatALL implements various bot types to interact with different AI services:

### 1. API-Based Bots

Typically extend `LangChainBot` and use API keys to communicate with AI services.

Examples:
- OpenAI API bots
- Claude API bots
- Gemini API bots

These bots handle API authentication, rate limiting, and streaming responses directly from the service APIs.

### 2. Web-Based Bots

Use browser interactions to communicate with AI services that don't have public APIs.

Examples:
- Bing Chat (Microsoft Copilot)
- ChatGPT via web interface
- Claude via web interface

These bots often require more complex interaction patterns, including browser session management and HTML parsing.

### 3. Specialized Bots

Bots with unique requirements that don't fit into the above categories.

Examples:
- Gradio App Bot (for connecting to Hugging Face Spaces)
- Custom protocol bots

### Bot Registry Structure

The bot registry in [src/bots/index.js:1-239]() exports several key structures:

#### Main Exports

```mermaid
graph TD
    BotsIndex["bots/index.js"] -->|"exports"| AllArray["all[]"]
    BotsIndex -->|"exports"| BotTags["botTags{}"]
    BotsIndex -->|"exports"| GetBotByClassName["getBotByClassName()"]
    
    AllArray -->|"contains instances"| BotInstances["Bot.getInstance() calls"]
    BotTags -->|"categorizes by"| Categories["free, paid, api, openSource, madeInChina"]
    GetBotByClassName -->|"finds by"| ClassName["bot._className property"]
    
    subgraph "Bot Categories"
        Free["botTags.free[]"]
        Paid["botTags.paid[]"] 
        API["botTags.api[]"]
        OpenSource["botTags.openSource[]"]
        MadeInChina["botTags.madeInChina[]"]
    end
    
    Categories -->|"includes"| Free
    Categories -->|"includes"| Paid
    Categories -->|"includes"| API
    Categories -->|"includes"| OpenSource
    Categories -->|"includes"| MadeInChina
```

#### Bot Categories in `botTags`

| Category | Description | Bot Classes |
|----------|-------------|-------------|
| `free` | No payment required | `BingChatBot`, `HuggingChatBot`, `LMSYSBot` |
| `paid` | Requires subscription | `ChatGPTBot`, `ClaudeBot` |
| `api` | Uses official APIs | `OpenAIAPIBot`, `ClaudeAPIBot`, `GeminiAPIBot` |
| `openSource` | Open source models | `HuggingChatBot`, `GradioAppBot` |
| `madeInChina` | Chinese AI services | `SparkBot`, `QianWenBot`, `ERNIEBot` |

The `getBotByClassName(className)` function provides lookup by the static `_className` property.

Sources:
- [src/bots/index.js:1-239]()

## Integration with UI and State Management

The Bot System integrates with the application's UI through Vuex state management:

```mermaid
graph TD
    UI["UI Components"] -->|"trigger"| Actions["Vuex Actions"]
    Actions -->|"commit"| Mutations["Vuex Mutations"]
    Actions -->|"call"| BotSystem["Bot System"]
    BotSystem -->|"update"| Mutations
    Mutations -->|"change"| State["Vuex State"]
    State -->|"reflect in"| UI
    
    subgraph "Bot-Related State"
        Messages["Messages"]
        BotSettings["Bot Settings"]
        BotAvailability["Bot Availability"]
        ChatContexts["Chat Contexts"]
    end
    
    State -.->|"includes"| BotRelatedState["Bot-Related State"]
    BotRelatedState -.->|"contains"| Messages
    BotRelatedState -.->|"contains"| BotSettings
    BotRelatedState -.->|"contains"| BotAvailability
    BotRelatedState -.->|"contains"| ChatContexts
```

The main integration points include:

1. Bot settings are stored in Vuex and accessed through settings components
2. Bot availability is checked and updated in the store
3. Messages are stored and updated through Vuex actions and mutations
4. Chat contexts are persisted in the store and database

Sources:
- [src/store/index.js:25-143]()
- [src/components/SettingsModal.vue:144-174]()
- [src/App.vue:1-424]()

## Bot Settings

Each bot has a dedicated settings component for configuring its behavior. The settings are accessed through the settings modal and stored in the Vuex store.

```mermaid
graph TD
    SettingsModal["SettingsModal"] -->|"contains"| BotSettingsTabs["Bot Settings Tabs"]
    BotSettingsTabs -->|"includes"| OpenAISettings["OpenAI API Settings"]
    BotSettingsTabs -->|"includes"| ClaudeSettings["Claude API Settings"]
    BotSettingsTabs -->|"includes"| BingSettings["Bing Chat Settings"]
    BotSettingsTabs -->|"includes"| OtherSettings["Other Bot Settings"]
    
    BotSettingsTabs -->|"interacts with"| VuexStore["Vuex Store"]
    VuexStore -->|"stores"| APIKeys["API Keys"]
    VuexStore -->|"stores"| BotConfigurations["Bot Configurations"]
    VuexStore -->|"stores"| UserPreferences["User Preferences"]
```

Example of bot settings management:

```javascript
// In a bot settings component
computed: {
  ...mapState(["openaiApi"]),
  apiKey: {
    get() {
      return this.openaiApi.apiKey;
    },
    set(value) {
      this.$store.commit("setOpenaiApi", { apiKey: value });
    }
  }
}
```

Sources:
- [src/components/SettingsModal.vue:144-174]()
- [src/components/BotSettings/ChatGPTBotSettings.vue:1-59]()

## Internationalization

The Bot System supports internationalization for bot names, model names, and error messages through the i18n system:

```mermaid
graph TD
    Bot["Bot Class"] -->|"uses"| I18n["i18n System"]
    I18n -->|"loads"| Translations["Translation Files"]
    Translations -->|"contain"| BotNames["Bot Names"]
    Translations -->|"contain"| ModelNames["Model Names"]
    Translations -->|"contain"| ErrorMessages["Error Messages"]
    
    subgraph "Translation Files"
        EN["en.json"]
        ZH["zh.json"]
        OtherLang["Other Languages"]
    end
```

Bot-related translations are organized by bot brand ID:

```json
{
  "bot": {
    "notAvailable": "The bot is not available because not login or not configured correctly.",
    "waiting": "Waiting for other { botName } request(s) to complete..."
  },
  "openaiApi": {
    "name": "OpenAI API",
    "gpt-35-turbo": "gpt-3.5-turbo",
    "gpt-4": "gpt-4"
  }
}
```

Sources:
- [src/i18n/locales/en.json:95-105]()
- [src/i18n/locales/zh.json:95-105]()
- [src/i18n/index.js:1-46]()

## Error Handling

The Bot System includes comprehensive error handling to manage common issues like:

1. Authentication failures
2. Rate limiting
3. Network errors
4. Service unavailability

Errors are presented to users with appropriate context and guidance:

### Error Handling

```mermaid
graph TD
    BotSendPrompt["Bot.sendPrompt()"] -->|"try/catch"| ErrorHandling["Error Handling"]
    ErrorHandling -->|"instanceof LoginError"| LoginError["LoginError class"]
    ErrorHandling -->|"other errors"| GenericError["Generic Error"]
    
    LoginError -->|"creates message"| LoginMessage["error.requireLogin i18n"]
    LoginMessage -->|"includes"| LoginHyperlink["getLoginHyperlink()"]
    LoginHyperlink -->|"creates"| TargetWindow["target='innerWindow'"]
    
    GenericError -->|"calls"| WrapCollapsedSection["wrapCollapsedSection()"]
    WrapCollapsedSection -->|"creates"| ErrorDetails["<details><summary>Error</summary><pre>"]
    
    LoginMessage -->|"calls"| OnUpdateResponse["onUpdateResponse(callbackParam, {content, done: true})"]
    ErrorDetails -->|"calls"| OnUpdateResponse
```

#### Error Types and Handling

| Error Type | Handler | Output |
|------------|---------|--------|
| `LoginError` | [src/bots/Bot.js:206-210]() | Login prompt with clickable URL |
| Network/SSE errors | [src/bots/Bot.js:285-293]() | Cloudflare challenge detection |
| Generic errors | [src/bots/Bot.js:276-283]() | Collapsible error section |

#### LoginError Class

The `LoginError` class [src/bots/Bot.js:301-306]() extends the built-in `Error` class with a specific `name` property for `instanceof` checks.

Example from SparkBot error handling:
```javascript
// In SparkBot._sendPrompt()
if (chatId === 0) {
  reject(new Error(i18n.global.t("bot.failedToCreateConversation")));
}
```

Sources:
- [src/bots/Bot.js:204-218]()
- [src/bots/Bot.js:276-306]()
- [src/bots/SparkBot.js:69-71]()

## Conclusion

The Bot System is a flexible and extensible architecture that allows ChatALL to connect to a wide variety of AI services. Its key strengths include:

1. A unified interface for diverse AI services
2. Support for both API and web-based models
3. Robust error handling and user feedback
4. Integration with the application state management
5. Internationalization support

This architecture makes it straightforward to add new bot integrations as new AI services become available.

---

# Page: Bot Base Classes

# Bot Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bots/Bot.js](src/bots/Bot.js)
- [src/bots/SparkBot.js](src/bots/SparkBot.js)

</details>



The Bot Base Classes system provides the foundational architecture for integrating various AI chatbot services into ChatALL. This document covers the abstract `Bot` class and the common interfaces that all bot implementations must follow to enable uniform interaction across different AI services.

For information about specific bot implementations, see [OpenAI-based Bots](#3.3), [Microsoft Bing Chat Bots](#3.4), [Chinese AI Services](#3.6), and [Other Platform Bots](#3.7). For LangChain-specific integration patterns, see [LangChain Integration](#3.2).

## Class Hierarchy and Inheritance Model

All bot implementations in ChatALL inherit from the base `Bot` class, which defines the essential interface and common functionality. The inheritance model ensures consistent behavior across different AI services while allowing for service-specific customizations.

### Bot Class Structure

```mermaid
classDiagram
    class Bot {
        +static _brandId: string
        +static _className: string
        +static _model: string
        +static _logoFilename: string
        +static _isDarkLogo: boolean
        +static _loginUrl: string
        +static _userAgent: string
        +static _lock: AsyncLock
        +static _settingsComponent: string
        +static _outputFormat: string
        +disabled: boolean
        
        +static getInstance()
        +getBrandName() string
        +getModelName() string
        +getFullname() string
        +isAvailable() boolean
        +sendPrompt(prompt, onUpdateResponse, callbackParam)
        +_sendPrompt(prompt, onUpdateResponse, callbackParam)*
        +checkAvailability() boolean
        +_checkAvailability() boolean*
        +createChatContext() any
        +getChatContext(createIfNotExists) object
        +setChatContext(context)
    }
    
    class SparkBot {
        +static _brandId: "spark"
        +static _className: "SparkBot"
        +static _logoFilename: "spark-logo.png"
        +static _loginUrl: "https://xinghuo.xfyun.cn/"
        +static _lock: AsyncLock
        
        +_checkAvailability() boolean
        +_sendPrompt(prompt, onUpdateResponse, callbackParam)
        +createChatContext() string
        +getGtToken() string
    }
    
    class LoginError {
        +name: "LoginError"
        +message: string
    }
    
    Bot <|-- SparkBot
    Bot ..> LoginError : throws
```

**Sources**: [src/bots/Bot.js:1-307](), [src/bots/SparkBot.js:1-131]()

## Static Configuration Properties

Each bot class defines its characteristics through static properties that configure its appearance, behavior, and integration requirements.

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `_brandId` | string | Unique identifier for i18n translations | `"spark"` |
| `_className` | string | Class name for internal identification | `"SparkBot"` |
| `_model` | string | Model identifier for display purposes | `"text-davinci-002-render-sha"` |
| `_logoFilename` | string | Logo file in `public/bots/` directory | `"spark-logo.png"` |
| `_isDarkLogo` | boolean | Whether logo is dark for theme adaptation | `false` |
| `_loginUrl` | string | URL for user authentication | `"https://xinghuo.xfyun.cn/"` |
| `_userAgent` | string | Custom user agent string | `""` |
| `_lock` | AsyncLock | Synchronization for rate limiting | `new AsyncLock()` |
| `_settingsComponent` | string | Vue component for bot settings | `"SparkBotSettings"` |
| `_outputFormat` | string | Response format type | `"markdown"` or `"html"` |

**Sources**: [src/bots/Bot.js:6-18](), [src/bots/SparkBot.js:9-13]()

## Core Methods and Abstract Interface

The `Bot` class defines several abstract methods that subclasses must implement, along with concrete methods that provide common functionality.

### Abstract Methods

Subclasses must implement these core methods:

```mermaid
graph TD
    subgraph "Abstract Methods"
        _sendPrompt["_sendPrompt(prompt, onUpdateResponse, callbackParam)"]
        _checkAvailability["_checkAvailability()"]
    end
    
    subgraph "Concrete Wrapper Methods"
        sendPrompt["sendPrompt()"]
        checkAvailability["checkAvailability()"]
    end
    
    subgraph "Optional Override Methods"
        createChatContext["createChatContext()"]
        confirmBeforeUsing["confirmBeforeUsing(confirmModal)"]
    end
    
    sendPrompt --> _sendPrompt
    checkAvailability --> _checkAvailability
    
    _sendPrompt -.-> createChatContext
    sendPrompt -.-> confirmBeforeUsing
```

**Sources**: [src/bots/Bot.js:167-169](), [src/bots/Bot.js:231-233](), [src/bots/Bot.js:245-247](), [src/bots/Bot.js:112-114]()

### Prompt Sending Flow

The prompt sending mechanism implements a sophisticated flow with availability checking, locking, and error handling:

```mermaid
sequenceDiagram
    participant Client
    participant Bot
    participant Lock as "_lock"
    participant Subclass
    participant AI as "AI Service"
    
    Client->>Bot: sendPrompt(prompt, callback, param)
    
    alt not available
        Bot->>Client: callback(param, {content: "not available", done: true})
    else available
        Bot->>Bot: executeSendPrompt()
        
        alt has _lock
            Bot->>Lock: acquireLock("sendPrompt")
            Lock-->>Bot: lock acquired or waiting
            
            alt lock unavailable
                Bot->>Client: callback(param, {content: "waiting...", done: false})
            end
        end
        
        Bot->>Client: callback(param, {content: "...", done: false})
        Bot->>Subclass: _sendPrompt(prompt, callback, param)
        Subclass->>AI: HTTP request/WebSocket
        AI-->>Subclass: streaming response
        Subclass->>Client: callback(param, {content: text, done: false})
        Subclass->>Client: callback(param, {content: finalText, done: true})
    end
```

**Sources**: [src/bots/Bot.js:172-218](), [src/bots/Bot.js:124-156]()

## Lifecycle and State Management

### Availability Management

Bot availability is managed through a two-tier system combining static class-level availability and instance-level disabled state:

```mermaid
stateDiagram-v2
    [*] --> Unavailable
    Unavailable --> Available: _checkAvailability() returns true
    Available --> Unavailable: _checkAvailability() returns false
    Available --> Disabled: disable() called
    Disabled --> [*]: instance destroyed
    
    state Available {
        [*] --> Ready
        Ready --> Processing: sendPrompt() called
        Processing --> Ready: response completed
    }
```

**Sources**: [src/bots/Bot.js:220-224](), [src/bots/Bot.js:235-237](), [src/bots/Bot.js:97-103]()

### Chat Context Management

For bots supporting multi-chat conversations, the base class provides context management through the Vuex store:

```mermaid
graph LR
    subgraph "Bot Instance"
        getChatContext["getChatContext(createIfNotExists)"]
        setChatContext["setChatContext(context)"]
        createChatContext["createChatContext()"]
    end
    
    subgraph "Store Layer"
        VuexStore["store.commit('setChatContext')"]
        ChatsModule["Chats.getCurrentChat()"]
    end
    
    getChatContext --> ChatsModule
    getChatContext --> createChatContext
    setChatContext --> VuexStore
    createChatContext -.-> setChatContext
```

**Sources**: [src/bots/Bot.js:254-273]()

## Error Handling and User Communication

### Error Types and Display

The base class provides standardized error handling with user-friendly display formatting:

```mermaid
graph TD
    subgraph "Error Sources"
        LoginError["LoginError"]
        NetworkError["Network/API Errors"]
        CloudflareChallenge["Cloudflare Challenge"]
        GenericError["Generic Errors"]
    end
    
    subgraph "Error Processing"
        wrapCollapsedSection["wrapCollapsedSection()"]
        getSSEDisplayError["getSSEDisplayError()"]
        getLoginHyperlink["getLoginHyperlink()"]
    end
    
    subgraph "User Display"
        CollapsedDetails["<details> HTML element"]
        LoginLink["Clickable login link"]
        ChallengePrompt["Challenge solving prompt"]
    end
    
    LoginError --> wrapCollapsedSection
    NetworkError --> wrapCollapsedSection
    CloudflareChallenge --> getSSEDisplayError
    GenericError --> wrapCollapsedSection
    
    wrapCollapsedSection --> CollapsedDetails
    getSSEDisplayError --> ChallengePrompt
    getLoginHyperlink --> LoginLink
```

**Sources**: [src/bots/Bot.js:276-298](), [src/bots/Bot.js:301-306](), [src/bots/Bot.js:285-293]()

## Settings Component Integration

Bot classes can specify custom Vue components for their configuration UI through a dynamic import system:

```mermaid
graph TD
    subgraph "Settings Component Resolution"
        getSettingsComponent["getSettingsComponent()"]
        hasCustomComponent{"_settingsComponent set?"}
        findParentClass["Walk up inheritance chain"]
        loadCustom["Import custom component"]
        loadDefault["Import {ClassName}Settings.vue"]
    end
    
    getSettingsComponent --> hasCustomComponent
    hasCustomComponent -->|Yes| loadCustom
    hasCustomComponent -->|No| findParentClass
    findParentClass --> loadDefault
    
    loadCustom --> ComponentInstance
    loadDefault --> ComponentInstance
```

**Sources**: [src/bots/Bot.js:76-95]()

## Implementation Example

The `SparkBot` class demonstrates a typical implementation pattern:

- **Static Configuration**: Defines brand identity and connection requirements [src/bots/SparkBot.js:9-13]()
- **Availability Check**: Validates user authentication status [src/bots/SparkBot.js:19-30]()
- **Chat Context**: Creates conversation sessions with the service [src/bots/SparkBot.js:32-44]()
- **Prompt Processing**: Handles streaming responses with proper formatting [src/bots/SparkBot.js:64-129]()

The implementation showcases the integration of service-specific authentication (GtToken), rate limiting through shared locks, and streaming response handling.

**Sources**: [src/bots/SparkBot.js:1-131]()

---

# Page: LangChain Integration

# LangChain Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/bots/gemini-chat-adv-logo.svg](public/bots/gemini-chat-adv-logo.svg)
- [src/bots/LangChainBot.js](src/bots/LangChainBot.js)
- [src/bots/google/BardBot.js](src/bots/google/BardBot.js)
- [src/bots/google/GeminiAdvBot.js](src/bots/google/GeminiAdvBot.js)

</details>



This document covers ChatALL's integration with the LangChain framework for standardized Language Model interactions. The LangChain integration provides a structured base class for bots that want to leverage LangChain's memory management, message formatting, and streaming capabilities.

For information about the general bot system architecture, see [Bot Base Classes](#3.1). For specific bot implementations that use LangChain, see [OpenAI-based Bots](#3.3) and [Chinese AI Services](#3.6).

## LangChain Bot Architecture

The `LangChainBot` class serves as an abstract base class that bridges ChatALL's bot system with LangChain's standardized LLM interfaces. It extends the core `Bot` class and provides LangChain-specific functionality while maintaining compatibility with ChatALL's messaging system.

### LangChainBot Class Structure

```mermaid
classDiagram
    class Bot {
        +getChatContext()
        +setChatContext()
        +_sendPrompt()
        +createChatContext()
    }
    
    class LangChainBot {
        -static _brandId : "langChainBot"
        -static _chatModel : ChatModel
        +constructor()
        +_sendPrompt(prompt, onUpdateResponse, callbackParam)
        +createChatContext()
        +setupModel()
        +_setupModel()* 
        +getPastRounds()*
    }
    
    class BufferMemory {
        +chatHistory
        +humanPrefix
        +aiPrefix
        +addUserMessage()
        +addAIChatMessage()
        +getMessages()
    }
    
    class ChatModel {
        +callbacks
        +call(messages)
    }
    
    Bot <|-- LangChainBot
    LangChainBot --> BufferMemory : "uses for memory"
    LangChainBot --> ChatModel : "configures and calls"
    
    note for LangChainBot "Abstract methods marked with *\nmust be implemented by subclasses"
```

Sources: [src/bots/LangChainBot.js:1-82]()

### Core Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `LangChainBot` | Abstract base class for LangChain-enabled bots | [src/bots/LangChainBot.js:4-82]() |
| `BufferMemory` | LangChain memory management for conversation history | [src/bots/LangChainBot.js:2]() |
| `_chatModel` | Static ChatModel instance shared across bot instances | [src/bots/LangChainBot.js:6]() |

## Memory Management System

The LangChain integration uses `BufferMemory` to manage conversation context and message history. This provides structured memory management that's compatible with LangChain's message format requirements.

### Memory Flow Diagram

```mermaid
sequenceDiagram
    participant LB as "LangChainBot"
    participant BM as "BufferMemory"
    participant CC as "ChatContext"
    participant CM as "ChatModel"
    
    LB->>CC: "getChatContext()"
    CC->>LB: "serialized messages[]"
    
    LB->>BM: "new BufferMemory()"
    
    loop "for each stored message"
        LB->>LB: "JSON.parse(message)"
        alt "humanPrefix message"
            LB->>BM: "addUserMessage(data)"
        else "aiPrefix message"
            LB->>BM: "addAIChatMessage(data)"
        else "system message"
            LB->>BM: "addMessage(data)"
        end
    end
    
    LB->>BM: "addUserMessage(prompt)"
    LB->>BM: "getMessages()"
    BM->>LB: "formatted messages[]"
    
    LB->>CM: "call(messages)"
    CM->>LB: "streaming response via callbacks"
    
    LB->>BM: "addAIChatMessage(response)"
    LB->>BM: "getMessages()"
    BM->>LB: "updated messages[]"
    
    LB->>LB: "JSON.stringify(message.toDict())"
    LB->>CC: "setChatContext(serialized)"
```

Sources: [src/bots/LangChainBot.js:12-61]()

### Message Context Management

The system manages conversation history by:

1. **Loading Context**: Retrieving and deserializing stored messages from ChatALL's context system
2. **Filtering History**: Limiting messages based on `getPastRounds()` to manage context window size
3. **Format Conversion**: Converting between ChatALL's serialized format and LangChain's message objects
4. **Memory Population**: Adding messages to `BufferMemory` based on message type

```mermaid
flowchart TD
    CC["getChatContext()"] --> Filter["Filter messages by pastRounds limit"]
    Filter --> Parse["Parse JSON messages"]
    Parse --> TypeCheck{"Message type?"}
    
    TypeCheck -->|humanPrefix| AddUser["bufferMemory.addUserMessage()"]
    TypeCheck -->|aiPrefix| AddAI["bufferMemory.addAIChatMessage()"]
    TypeCheck -->|system| AddSystem["bufferMemory.addMessage()"]
    
    AddUser --> NewPrompt["Add new prompt"]
    AddAI --> NewPrompt
    AddSystem --> NewPrompt
    
    NewPrompt --> GetMessages["bufferMemory.getMessages()"]
    GetMessages --> CallModel["model.call(messages)"]
    CallModel --> StreamResponse["Stream response via callbacks"]
    StreamResponse --> AddResponse["Add response to memory"]
    AddResponse --> Serialize["Serialize messages"]
    Serialize --> Store["setChatContext()"]
```

Sources: [src/bots/LangChainBot.js:13-60]()

## Streaming Response Implementation

The LangChain integration implements real-time response streaming through callback mechanisms that integrate with ChatALL's UI update system.

### Callback Architecture

```mermaid
graph LR
    CM["ChatModel"] --> Callbacks["callbacks array"]
    Callbacks --> HNT["handleLLMNewToken(token)"]
    Callbacks --> HLE["handleLLMEnd()"]
    
    HNT --> UpdateRes["res += token"]
    UpdateRes --> Notify["onUpdateResponse(callbackParam, {content, done: false})"]
    
    HLE --> FinalNotify["onUpdateResponse(callbackParam, {done: true})"]
    
    subgraph "Response Building"
        UpdateRes
        res["res variable accumulates tokens"]
    end
    
    subgraph "UI Integration"
        Notify
        FinalNotify
        onUpdateResponse["ChatALL UI callback"]
    end
```

Sources: [src/bots/LangChainBot.js:44-56]()

The streaming implementation provides:

| Callback Method | Purpose | Parameters |
|----------------|---------|------------|
| `handleLLMNewToken` | Process each token as it arrives | `token` - individual response token |
| `handleLLMEnd` | Signal completion of response | None |

## Abstract Interface Requirements

Subclasses of `LangChainBot` must implement specific abstract methods to provide bot-specific functionality while maintaining compatibility with the LangChain integration.

### Required Implementation Methods

```mermaid
classDiagram
    class LangChainBot {
        <<abstract>>
        +_setupModel()* 
        +getPastRounds()*
    }
    
    class ConcreteBot {
        +_setupModel() ChatModel
        +getPastRounds() number
        +setupModel()
    }
    
    LangChainBot <|-- ConcreteBot
    
    note for ConcreteBot "Must implement abstract methods\nto configure specific LLM provider"
```

### Method Implementation Requirements

| Method | Return Type | Purpose | Implementation Notes |
|--------|-------------|---------|---------------------|
| `_setupModel()` | `ChatModel` | Create and configure LangChain ChatModel instance | Must return configured model for specific provider |
| `getPastRounds()` | `number` | Define conversation history limit | Controls memory usage and context window |

Sources: [src/bots/LangChainBot.js:67-81]()

### Model Setup Pattern

The `setupModel()` method follows a template pattern where concrete implementations provide the actual model configuration:

```mermaid
sequenceDiagram
    participant Subclass
    participant LangChainBot
    participant ChatModel
    
    Subclass->>LangChainBot: "setupModel()"
    LangChainBot->>Subclass: "_setupModel()"
    Subclass->>ChatModel: "new ChatModel(config)"
    ChatModel->>Subclass: "configured instance"
    Subclass->>LangChainBot: "return model"
    LangChainBot->>LangChainBot: "_chatModel = model"
```

Sources: [src/bots/LangChainBot.js:67-74]()

## Message Serialization System

The LangChain integration handles conversion between ChatALL's persistent storage format and LangChain's runtime message objects through a serialization system.

### Serialization Flow

| Stage | Format | Location | Purpose |
|-------|--------|----------|---------|
| Storage | JSON strings | ChatALL context storage | Persistent conversation history |
| Runtime | LangChain Message objects | `BufferMemory` | Active conversation processing |
| Transmission | Serialized dictionaries | `message.toDict()` | Storage preparation |

### Message Type Mapping

The system maps between ChatALL's message types and LangChain's message prefixes:

```mermaid
graph TD
    Storage["Stored JSON Messages"] --> Parse["JSON.parse()"]
    Parse --> TypeCheck{"storedMessage.type"}
    
    TypeCheck -->|humanPrefix| UserMsg["addUserMessage()"]
    TypeCheck -->|aiPrefix| AIMsg["addAIChatMessage()"]
    TypeCheck -->|system| SysMsg["addMessage()"]
    
    UserMsg --> Memory["BufferMemory"]
    AIMsg --> Memory
    SysMsg --> Memory
    
    Memory --> Process["LangChain Processing"]
    Process --> Response["AI Response"]
    Response --> AddAI["addAIChatMessage(response)"]
    AddAI --> Serialize["message.toDict()"]
    Serialize --> JSONStringify["JSON.stringify()"]
    JSONStringify --> Store["setChatContext()"]
```

Sources: [src/bots/LangChainBot.js:21-60]()

---

# Page: OpenAI-based Bots

# OpenAI-based Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bots/MOSSBot.js](src/bots/MOSSBot.js)
- [src/bots/TemplateBot.js](src/bots/TemplateBot.js)
- [src/bots/baidu/WenxinQianfanBot.js](src/bots/baidu/WenxinQianfanBot.js)
- [src/bots/huggingface/HuggingChatBot.js](src/bots/huggingface/HuggingChatBot.js)
- [src/bots/microsoft/AzureOpenAIAPIBot.js](src/bots/microsoft/AzureOpenAIAPIBot.js)
- [src/bots/openai/ChatGPT4Bot.js](src/bots/openai/ChatGPT4Bot.js)
- [src/bots/openai/ChatGPTBot.js](src/bots/openai/ChatGPTBot.js)
- [src/bots/openai/OpenAIAPIBot.js](src/bots/openai/OpenAIAPIBot.js)

</details>



This document covers the implementation of bots that integrate with OpenAI's services in ChatALL. It includes both web interface scraping approaches for ChatGPT and official API integrations for OpenAI and Azure OpenAI services.

For information about the base bot architecture and common interfaces, see [Bot Base Classes](#3.1). For LangChain-based implementations used by API bots, see [LangChain Integration](#3.2).

## Overview

ChatALL implements multiple OpenAI-based bot classes that provide different approaches to accessing OpenAI's language models:

| Bot Class | Interface Type | Authentication | Models Supported |
|-----------|---------------|----------------|------------------|
| `ChatGPTBot` | Web Interface | Session-based | GPT-3.5 |
| `ChatGPT4Bot` | Web Interface | Session-based | GPT-4 (paid accounts) |
| `OpenAIAPIBot` | Official API | API Key | Configurable |
| `AzureOpenAIAPIBot` | Azure API | Azure Credentials | Azure-hosted models |

## Class Hierarchy and Relationships

```mermaid
graph TD
    Bot["Bot Base Class"]
    LangChainBot["LangChainBot"]
    
    ChatGPTBot["ChatGPTBot"]
    ChatGPT4Bot["ChatGPT4Bot"]
    OpenAIAPIBot["OpenAIAPIBot"]
    AzureOpenAIAPIBot["AzureOpenAIAPIBot"]
    
    Bot --> ChatGPTBot
    Bot --> LangChainBot
    ChatGPTBot --> ChatGPT4Bot
    LangChainBot --> OpenAIAPIBot
    LangChainBot --> AzureOpenAIAPIBot
    
    ChatGPTBot -.-> WebInterface["Web Interface\nchatgpt.com"]
    ChatGPT4Bot -.-> WebInterface
    OpenAIAPIBot -.-> OpenAIAPI["OpenAI Official API\napi.openai.com"]
    AzureOpenAIAPIBot -.-> AzureAPI["Azure OpenAI API\n{instance}.openai.azure.com"]
```

Sources: [src/bots/openai/ChatGPTBot.js:13-15](), [src/bots/openai/ChatGPT4Bot.js:4-7](), [src/bots/openai/OpenAIAPIBot.js:5-7](), [src/bots/microsoft/AzureOpenAIAPIBot.js:5-9]()

## ChatGPT Web Interface Bots

### ChatGPTBot Implementation

The `ChatGPTBot` class implements web scraping access to ChatGPT's web interface at `chatgpt.com`. It handles complex authentication, session management, and anti-bot protection mechanisms.

#### Key Features

- **Session Management**: Automatic access token retrieval and periodic session refresh
- **Arkose Labs Protection**: Integrated anti-bot challenge handling  
- **Conversation Threading**: UUID-based conversation and message tracking
- **Streaming Responses**: SSE-based real-time response streaming
- **Code Execution Support**: Special handling for Python code execution results

#### Authentication Flow

```mermaid
sequenceDiagram
    participant Bot as "ChatGPTBot"
    participant Session as "Session API"
    participant Arkose as "Arkose Labs"
    participant Chat as "Chat API"
    
    Bot->>Session: "GET /api/auth/session"
    Session-->>Bot: "accessToken"
    
    Bot->>Chat: "POST /backend-api/sentinel/chat-requirements"
    Chat-->>Bot: "requirement token + arkose.required"
    
    opt Arkose Required
        Bot->>Arkose: "Load arkose script"
        Arkose-->>Bot: "enforcement setup"
        Bot->>Arkose: "run enforcement"
        Arkose-->>Bot: "arkose_token"
    end
    
    Bot->>Chat: "POST /backend-api/conversation"
    Note over Bot,Chat: "Headers: Bearer accessToken,<br/>Openai-Sentinel-Chat-Requirements-Token"
    Chat-->>Bot: "SSE response stream"
```

Sources: [src/bots/openai/ChatGPTBot.js:40-60](), [src/bots/openai/ChatGPTBot.js:158-325]()

### ChatGPT4Bot Extension

The `ChatGPT4Bot` extends `ChatGPTBot` with additional subscription verification for GPT-4 access.

#### Availability Check Enhancement

```mermaid
graph TD
    Start["ChatGPT4Bot._checkAvailability()"]
    ParentCheck["super._checkAvailability()"]
    Available{"Parent Available?"}
    AccountCheck["GET /backend-api/accounts/check"]
    PaidCheck{"isPaidSubscriptionActive?"}
    Success["Return true"]
    Failure["Return false"]
    
    Start --> ParentCheck
    ParentCheck --> Available
    Available -->|Yes| AccountCheck
    Available -->|No| Failure
    AccountCheck --> PaidCheck
    PaidCheck -->|Yes| Success
    PaidCheck -->|No| Failure
```

Sources: [src/bots/openai/ChatGPT4Bot.js:13-36]()

## OpenAI API Bot

The `OpenAIAPIBot` class provides access to OpenAI's official API through LangChain integration, offering a more stable and feature-rich alternative to web scraping.

### Configuration and Setup

The bot uses Vuex store configuration for API credentials and model parameters:

| Store Property | Purpose | Default |
|----------------|---------|---------|
| `openaiApi.apiKey` | OpenAI API key | Required |
| `openaiApi.alterUrl` | Custom base URL | Empty (uses default) |
| `openaiApi.temperature` | Model temperature | Configurable |
| `openaiApi.pastRounds` | Conversation history length | Configurable |

### Model Setup Process

```mermaid
graph LR
    Check["_checkAvailability()"]
    HasKey{"API Key exists?"}
    Setup["_setupModel()"]
    CreateChat["new ChatOpenAI()"]
    Configure["Configure model parameters"]
    Ready["Bot available"]
    
    Check --> HasKey
    HasKey -->|Yes| Setup
    HasKey -->|No| NotAvailable["Not available"]
    Setup --> CreateChat
    CreateChat --> Configure
    Configure --> Ready
    
    Configure -.-> Config["Configuration:<br/>• basePath (alterUrl)<br/>• openAIApiKey<br/>• modelName<br/>• temperature<br/>• streaming: true"]
```

Sources: [src/bots/openai/OpenAIAPIBot.js:13-21](), [src/bots/openai/OpenAIAPIBot.js:23-38]()

## Azure OpenAI API Bot

The `AzureOpenAIAPIBot` implements integration with Microsoft's Azure OpenAI service, requiring Azure-specific configuration parameters.

### Required Configuration

The bot requires four Azure-specific configuration values from the store:

```mermaid
graph TD
    Check["_checkAvailability()"]
    
    ApiKey{"azureApiKey?"}
    Instance{"azureApiInstanceName?"}
    Deployment{"azureOpenAIApiDeploymentName?"}
    Version{"azureOpenAIApiVersion?"}
    
    Setup["_setupModel()"]
    CreateModel["new ChatOpenAI() with Azure config"]
    Available["Bot available"]
    NotAvailable["Not available"]
    
    Check --> ApiKey
    ApiKey -->|No| NotAvailable
    ApiKey -->|Yes| Instance
    Instance -->|No| NotAvailable
    Instance -->|Yes| Deployment
    Deployment -->|No| NotAvailable
    Deployment -->|Yes| Version
    Version -->|No| NotAvailable
    Version -->|Yes| Setup
    Setup --> CreateModel
    CreateModel --> Available
```

Sources: [src/bots/microsoft/AzureOpenAIAPIBot.js:15-26](), [src/bots/microsoft/AzureOpenAIAPIBot.js:29-41]()

## Message Flow Architecture

### Web Interface Bot Message Flow

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant ChatGPT as "ChatGPTBot"
    participant Context as "Chat Context"
    participant API as "ChatGPT API"
    participant SSE as "SSE Stream"
    
    UI->>ChatGPT: "_sendPrompt(prompt, callback, param)"
    ChatGPT->>Context: "getChatContext()"
    Context-->>ChatGPT: "conversationId, parentMessageId"
    
    ChatGPT->>API: "POST /backend-api/conversation"
    Note over ChatGPT,API: "Payload: conversation_id,<br/>parent_message_id, messages"
    
    API->>SSE: "Create SSE connection"
    
    loop Stream Processing
        SSE-->>ChatGPT: "Stream chunk"
        ChatGPT->>ChatGPT: "Parse JSON data"
        alt Content Type: text
            ChatGPT->>UI: "onUpdateResponse(param, {content, done: false})"
        else Content Type: code
            ChatGPT->>ChatGPT: "Format as code block"
            ChatGPT->>UI: "onUpdateResponse(param, {content, done: false})"
        end
    end
    
    SSE-->>ChatGPT: "[DONE] signal"
    ChatGPT->>Context: "setChatContext(newIds)"
    ChatGPT->>UI: "onUpdateResponse(param, {done: true})"
```

Sources: [src/bots/openai/ChatGPTBot.js:158-325]()

### API Bot Message Flow

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant APIBot as "OpenAIAPIBot/AzureOpenAIAPIBot"
    participant LangChain as "LangChainBot"
    participant OpenAI as "ChatOpenAI"
    participant API as "OpenAI/Azure API"
    
    UI->>APIBot: "_sendPrompt(prompt, callback, param)"
    APIBot->>LangChain: "Inherited prompt handling"
    LangChain->>OpenAI: "model.stream(messages)"
    OpenAI->>API: "HTTP request with streaming"
    
    loop Streaming Response
        API-->>OpenAI: "Stream chunk"
        OpenAI-->>LangChain: "Chunk data"
        LangChain->>UI: "onUpdateResponse(param, {content, done: false})"
    end
    
    API-->>OpenAI: "End of stream"
    LangChain->>UI: "onUpdateResponse(param, {done: true})"
```

Sources: [src/bots/openai/OpenAIAPIBot.js:23-43](), [src/bots/microsoft/AzureOpenAIAPIBot.js:29-46]()

## Session and Context Management

### ChatGPT Session Refresh Mechanism

The web interface bots implement a sophisticated session refresh system to maintain authentication:

```mermaid
stateDiagram-v2
    [*] --> CheckAvailability
    CheckAvailability --> SessionRefreshEnabled : Available
    CheckAvailability --> SessionRefreshDisabled : Not Available
    
    SessionRefreshEnabled --> RefreshInterval : setRefreshCycle()
    RefreshInterval --> PeriodicRefresh : interval > 0
    RefreshInterval --> SessionRefreshDisabled : interval = 0
    
    PeriodicRefresh --> RefreshRequest : Timer fires
    RefreshRequest --> SessionValid : 404 response
    RefreshRequest --> SessionExpired : 403 response
    
    SessionValid --> PeriodicRefresh
    SessionExpired --> SessionRefreshDisabled
    SessionRefreshDisabled --> [*]
```

Sources: [src/bots/openai/ChatGPTBot.js:66-98](), [src/bots/openai/ChatGPTBot.js:24-28]()

### Conversation Context Structure

Both web and API bots maintain conversation context differently:

| Bot Type | Context Structure | Purpose |
|----------|------------------|----------|
| `ChatGPTBot` | `{conversationId, parentMessageId}` | Thread messages in ChatGPT UI |
| `ChatGPT4Bot` | Inherits from `ChatGPTBot` | Same as parent |
| `OpenAIAPIBot` | Handled by LangChain | Message history management |
| `AzureOpenAIAPIBot` | Handled by LangChain | Message history management |

Sources: [src/bots/openai/ChatGPTBot.js:62-64](), [src/bots/openai/OpenAIAPIBot.js:40-42](), [src/bots/microsoft/AzureOpenAIAPIBot.js:43-45]()

---

# Page: Microsoft Bing Chat Bots

# Microsoft Bing Chat Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/bots/bing-balanced-logo.png](public/bots/bing-balanced-logo.png)
- [public/bots/bing-creative-logo.png](public/bots/bing-creative-logo.png)
- [public/bots/bing-precise-logo.png](public/bots/bing-precise-logo.png)
- [src/bots/microsoft/BingChatBalancedBot.js](src/bots/microsoft/BingChatBalancedBot.js)
- [src/bots/microsoft/BingChatBot.js](src/bots/microsoft/BingChatBot.js)
- [src/bots/microsoft/BingChatCreativeBot.js](src/bots/microsoft/BingChatCreativeBot.js)
- [src/bots/microsoft/BingChatPreciseBot.js](src/bots/microsoft/BingChatPreciseBot.js)

</details>



This page documents the implementation of Microsoft Bing Chat (now Microsoft Copilot) bots in ChatALL. It covers the class architecture, communication protocol, bot personalities, and error handling mechanisms specific to the Bing integration.

## Bot Types and Personalities

ChatALL implements three different Bing Chat personalities, each configured with specific option sets and tones:

| Bot Type | Model | Tone | Description |
|----------|-------|------|-------------|
| Creative | h3imaginative | Creative | More imaginative and creative responses, suitable for brainstorming and creative writing |
| Precise | h3precise | Precise | Factual and to-the-point responses for technical or factual questions |
| Balanced | galileo | Balanced | A balance between creative and precise, suitable for general-purpose use |

Each bot type uses different `optionsSets` configurations that instruct Bing's API on how to respond to prompts.

### Bot Personality Configuration

```mermaid
graph TD
    subgraph "Bot Personality Types"
        Creative["BingChatCreativeBot
        model: h3imaginative"]
        Precise["BingChatPreciseBot
        model: h3precise"]
        Balanced["BingChatBalancedBot
        model: galileo"]
    end
    
    Creative --> CreativeOptions["Creative Options:
    h3imaginative, gencontentv3, etc."]
    
    Precise --> PreciseOptions["Precise Options:
    h3precise, bicfluxv2, etc."]
    
    Balanced --> BalancedOptions["Balanced Options:
    galileo, saharagenconv5, etc."]
    
    CreativeOptions --> API["Bing/Copilot API"]
    PreciseOptions --> API
    BalancedOptions --> API
```

Sources: [src/bots/microsoft/BingChatCreativeBot.js:7-31](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatCreativeBot.js), [src/bots/microsoft/BingChatPreciseBot.js:6-31](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatPreciseBot.js), [src/bots/microsoft/BingChatBalancedBot.js:6-28](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBalancedBot.js)

## Class Architecture

The Bing Chat implementation uses class inheritance to share common functionality while allowing personality-specific configuration.

```mermaid
classDiagram
    Bot <|-- BingChatBot
    BingChatBot <|-- BingChatCreativeBot
    BingChatBot <|-- BingChatPreciseBot
    BingChatBot <|-- BingChatBalancedBot
    
    class Bot {
        +static _brandId
        +static _className
        +static _loginUrl
        +_checkAvailability()
        +_sendPrompt()
        +createChatContext()
        +getChatContext()
        +isAvailable()
    }
    
    class BingChatBot {
        +static _model
        +static _logoFilename
        +static _optionsSets
        +static _tone
        +createChatContext()
        +_checkAvailability()
        +makePromptRequest()
        +_sendPrompt()
        +isAnonymous()
    }
    
    class BingChatCreativeBot {
        +static _className: "BingChatCreativeBot"
        +static _logoFilename: "bing-creative-logo.png"
        +static _model: "h3imaginative"
        +static _lock: AsyncLock
        +static _optionsSets: Array
        +static _tone: "Creative"
    }
    
    class BingChatPreciseBot {
        +static _className: "BingChatPreciseBot"
        +static _logoFilename: "bing-precise-logo.png"
        +static _model: "h3precise"
        +static _lock: AsyncLock
        +static _optionsSets: Array
        +static _tone: "Precise"
    }
    
    class BingChatBalancedBot {
        +static _className: "BingChatBalancedBot"
        +static _logoFilename: "bing-balanced-logo.png"
        +static _model: "galileo"
        +static _lock: AsyncLock
        +static _optionsSets: Array
        +static _tone: "Balanced"
    }
```

Sources: [src/bots/microsoft/BingChatBot.js:7-286](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js), [src/bots/microsoft/BingChatCreativeBot.js:1-37](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatCreativeBot.js), [src/bots/microsoft/BingChatPreciseBot.js:1-37](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatPreciseBot.js), [src/bots/microsoft/BingChatBalancedBot.js:1-34](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBalancedBot.js)

### Key Class Components

- **Base Bot Class**: Provides foundation for all bot implementations with common methods
- **BingChatBot**: The base class for all Bing Chat interactions with common functionality
- **Specialized Bot Classes**: Configure specific option sets and tones for different personalities
- **AsyncLock**: Each specialized bot uses an AsyncLock to ensure requests are processed in sequence

## Communication Flow

The Bing Chat bots communicate with Microsoft's services using WebSockets, which enables streaming responses.

```mermaid
sequenceDiagram
    participant User
    participant ChatALL as "ChatALL App"
    participant BingBot as "BingChatBot"
    participant WebSocket as "WebSocketAsPromised"
    participant Sydney as "Sydney WebSocket API"
    
    User->>ChatALL: Enters prompt
    ChatALL->>BingBot: _sendPrompt(prompt, onUpdateResponse)
    
    BingBot->>BingBot: Check if context exists
    
    alt No existing context
        BingBot->>Sydney: Create conversation context (HTTPS)
        Sydney-->>BingBot: Return conversationId, signature, etc.
        BingBot->>BingBot: Store context
    end
    
    BingBot->>WebSocket: Initialize WebSocket
    WebSocket->>Sydney: Connect to wss://sydney.bing.com/sydney/ChatHub
    WebSocket->>Sydney: Send protocol handshake
    
    Sydney-->>WebSocket: Empty object response
    WebSocket->>BingBot: Notify of empty object
    BingBot->>WebSocket: Send prompt request
    WebSocket->>Sydney: Forward prompt with personality settings
    
    loop Type 1 messages (content updates)
        Sydney-->>WebSocket: Send message content
        WebSocket-->>BingBot: Parse message
        BingBot->>BingBot: Extract from adaptiveCards
        BingBot-->>ChatALL: Update with partial response
        ChatALL-->>User: Display partial response
    end
    
    Sydney-->>WebSocket: Send type 2 message (completion)
    WebSocket-->>BingBot: Parse completion
    
    alt Max messages reached
        BingBot->>BingBot: Create new conversation
    end
    
    BingBot-->>ChatALL: Mark as complete
    ChatALL-->>User: Show completed response
    WebSocket->>WebSocket: Close connection
```

Sources: [src/bots/microsoft/BingChatBot.js:135-281](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js)

### WebSocket Protocol Details

The BingChatBot uses a WebSocket connection to Microsoft's Sydney API to send prompts and receive streaming responses. The connection follows these steps:

1. **Connection Establishment**:
   - Creates a WebSocket connection to `wss://sydney.bing.com/sydney/ChatHub`
   - Passes `sec_access_token` if available
   - Uses `WebSocketAsPromised` to manage the connection

2. **Message Format**:
   - Messages are separated by char code 30 (record separator)
   - Requests are packed into JSON and appended with the separator
   - Responses are split at the separator and parsed as JSON

3. **Message Types**:
   - Type 1: Content updates with message text
   - Type 2: Completion signal with result info
   - Type 3: End of connection
   - Type 6: Ping/acknowledgment
   - Type 7: Error message

Sources: [src/bots/microsoft/BingChatBot.js:139-147](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js), [src/bots/microsoft/BingChatBot.js:166-254](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js)

### Prompt Request Structure

```mermaid
graph TD
    PromptRequest["makePromptRequest(prompt)"] --> Arguments["arguments array"]
    Arguments --> Arg1["First argument - request settings"]
    
    Arg1 --> Source["source: 'cib'"]
    Arg1 --> OptionsSets["optionsSets: personality specific"]
    Arg1 --> MessageTypes["allowedMessageTypes: ['Chat', 'InternalSearchQuery']"]
    Arg1 --> Verbosity["verbosity: 'verbose'"]
    Arg1 --> IsStartOfSession["isStartOfSession: context.invocationId === 0"]
    Arg1 --> RequestId["requestId: UUID"]
    
    Arg1 --> Message["message object"]
    Message --> Author["author: 'user'"]
    Message --> Text["text: prompt"]
    Message --> InputMethod["inputMethod: 'Keyboard'"]
    
    Arg1 --> Tone["tone: bot specific tone"]
    Arg1 --> ConversationInfo["conversationSignature, conversationId, clientId"]
    
    PromptRequest --> InvocationId["invocationId: context.invocationId.toString()"]
    PromptRequest --> Target["target: 'chat'"]
    PromptRequest --> Type["type: 4"]
```

Sources: [src/bots/microsoft/BingChatBot.js:77-133](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js)

## Authentication and Error Handling

### Authentication Process

The Bing Chat bots require users to be logged in to Microsoft's Copilot service. Anonymous users are not supported.

1. **Login URL**: Points to `https://copilot.microsoft.com/`
2. **Authentication Check**:
   - Uses `_checkAvailability()` to verify if user is logged in
   - Checks `clientId` format to determine if user is anonymous
   - Clears the chat context if the logged-in user has changed

Sources: [src/bots/microsoft/BingChatBot.js:12-13](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js), [src/bots/microsoft/BingChatBot.js:54-75](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js), [src/bots/microsoft/BingChatBot.js:283-285](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js)

### Error Handling

The BingChatBot implements several error handling mechanisms:

| Error Type | Handling Strategy |
|------------|------------------|
| InvalidSession | Create a new conversation and retry |
| UnauthorizedRequest | Create a new conversation and retry |
| Throttled | Display login error if anonymous, otherwise show throttling message |
| CaptchaChallenge | Display CAPTCHA challenge link to the user |
| WebSocket error | Display connection error with the URL |
| Maximum messages reached | Create a new conversation automatically |

```mermaid
graph TD
    Error["Error Detection"] --> TypeCheck["Check error type"]
    
    TypeCheck --> InvalidSession["InvalidSession or UnauthorizedRequest"]
    TypeCheck --> Throttled["Throttled"]
    TypeCheck --> Captcha["CaptchaChallenge"]
    TypeCheck --> WSError["WebSocket Error"]
    TypeCheck --> MaxMessages["Max Messages Reached"]
    
    InvalidSession --> CreateNew["Create new conversation"]
    CreateNew --> Retry["Retry request"]
    
    Throttled --> IsAnon{"Is anonymous?"}
    IsAnon -- Yes --> LoginErr["Show login error"]
    IsAnon -- No --> ThrottleErr["Show throttle message"]
    
    Captcha --> CaptchaUI["Show CAPTCHA challenge UI"]
    WSError --> ConnErr["Show connection error"]
    
    MaxMessages --> AutoNew["Automatically create new conversation"]
```

Sources: [src/bots/microsoft/BingChatBot.js:181-217](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js), [src/bots/microsoft/BingChatBot.js:218-224](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js), [src/bots/microsoft/BingChatBot.js:260-270](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js)

## Conversation Context Management

The BingChatBot maintains a conversation context that includes:

1. **clientId**: Identifies the logged-in user
2. **conversationId**: Identifies the current conversation
3. **conversationSignature**: Authentication signature for the conversation
4. **secAccessToken**: Encrypted conversation signature for secure access
5. **invocationId**: Incremented counter for each message in the conversation

This context is created via an HTTP request to `https://copilot.microsoft.com/turing/conversation/create` and stored for subsequent interactions.

Sources: [src/bots/microsoft/BingChatBot.js:20-52](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js)

## Response Processing

The BingChatBot processes responses from the WebSocket:

1. **Content Extraction**:
   - Extracts text from `adaptiveCards[0].body[0].text`
   - Processes "More Links" from `adaptiveCards[0].body[1].text` if available
   - Handles internal search queries with a special prefix formatting

2. **Streaming Updates**:
   - Continuously updates the UI with partial responses
   - Uses the provided `onUpdateResponse` callback to update the UI in real-time

Sources: [src/bots/microsoft/BingChatBot.js:230-246](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js)

## Settings Component

The Bing Chat bots use a simple settings component that implements login functionality.

```mermaid
graph TD
    BotSettings["BotSettings Component"] --> BingChatBotSettings["BingChatBotSettings.vue"]
    BingChatBotSettings --> LoginSetting["LoginSetting.vue"]
    LoginSetting --> BingBot["Bot.getInstance()"]
    LoginSetting --> LoginURL["Login URL: https://copilot.microsoft.com/"]
    LoginSetting --> StatusDisplay["Login Status Display"]
```

Sources: [src/components/BotSettings/BingChatBotSettings.vue:1-19](https://github.com/ai-shifu/ChatALL/blob/main/src/components/BotSettings/BingChatBotSettings.vue)

## Message Format Examples

### Request Message Example

```javascript
{
  arguments: [
    {
      source: "cib",
      optionsSets: [...], // Varies by bot personality
      allowedMessageTypes: ["Chat", "InternalSearchQuery"],
      sliceIds: [...],
      verbosity: "verbose",
      scenario: "SERP",
      plugins: [],
      isStartOfSession: context.invocationId === 0,
      requestId: uuid,
      message: {
        timestamp: new Date().toISOString(),
        author: "user",
        inputMethod: "Keyboard",
        text: prompt,
        messageType: "Chat",
        requestId: uuid,
        messageId: uuid,
      },
      tone: this.constructor._tone, // "Creative", "Precise", or "Balanced"
      conversationSignature: context.conversationSignature,
      participant: { id: context.clientId },
      conversationId: context.conversationId,
    },
  ],
  invocationId: context.invocationId.toString(),
  target: "chat",
  type: 4,
}
```

### Response Format

Responses are streamed through WebSocket and have different types:

1. **Type 1**: Content updates
   ```javascript
   {
     type: 1,
     arguments: [
       {
         messages: [
           {
             adaptiveCards: [
               {
                 body: [
                   { text: "Message content text" },
                   { text: "Optional more links" }
                 ]
               }
             ],
             messageType: "Chat"
           }
         ]
       }
     ]
   }
   ```

2. **Type 2**: Completion signal
3. **Type 3**: End connection
4. **Type 6**: Ping/acknowledgment
5. **Type 7**: Error

Sources: [src/bots/microsoft/BingChatBot.js:77-133](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js), [src/bots/microsoft/BingChatBot.js:166-254](https://github.com/ai-shifu/ChatALL/blob/main/src/bots/microsoft/BingChatBot.js)

---

# Page: Anthropic Claude Bots

# Anthropic Claude Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/bots/claude-ai-logo.svg](public/bots/claude-ai-logo.svg)
- [src/bots/ClaudeAIBot.js](src/bots/ClaudeAIBot.js)
- [src/components/BotSettings/ClaudeAIBotSettings.vue](src/components/BotSettings/ClaudeAIBotSettings.vue)

</details>



This document covers ChatALL's integration with Anthropic's Claude AI service. The implementation provides access to Claude through the web interface at claude.ai, enabling users to include Claude responses alongside other AI services in their multi-bot conversations.

For information about other AI service integrations, see [OpenAI-based Bots](#3.3), [Microsoft Bing Chat Bots](#3.4), and [Chinese AI Services](#3.6). For the foundational bot architecture, see [Bot Base Classes](#3.1).

## Overview

ChatALL integrates with Claude AI through a web-based approach rather than using official APIs. The `ClaudeAIBot` class handles authentication, conversation management, and real-time response streaming from the Claude.ai web interface.

## Class Structure

The Claude integration follows ChatALL's standard bot architecture pattern:

```mermaid
classDiagram
    class Bot {
        <<abstract>>
        +_checkAvailability() boolean
        +_sendPrompt(prompt, onUpdateResponse, callbackParam)
        +createChatContext() object
        +getChatContext() object
    }
    
    class ClaudeAIBot {
        -static _brandId = "claudeAi"
        -static _className = "ClaudeAIBot"
        -static _logoFilename = "claude-ai-logo.svg"
        -static _isDarkLogo = true
        -static _loginUrl = "https://claude.ai/"
        -static _lock = AsyncLock
        +_checkAvailability() boolean
        +_sendPrompt(prompt, onUpdateResponse, callbackParam)
        +createChatContext() object
    }
    
    class ClaudeAIBotSettings {
        +bot ClaudeAIBot
        +setClaudeAi(org)
    }
    
    Bot <|-- ClaudeAIBot
    ClaudeAIBot <-- ClaudeAIBotSettings
```

**Sources:** [src/bots/ClaudeAIBot.js:8-18](), [src/components/BotSettings/ClaudeAIBotSettings.vue:9-16]()

## Authentication and Availability

The Claude bot requires an organization ID to function. The availability check verifies both the presence of this organization ID and the validity of the user's session:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Organization ID | Required for API endpoints | Stored in `store.state.claudeAi.org` |
| Session Validation | Confirms active login | GET request to `/api/account` |
| Background Process | Extracts org ID from web session | IPC message `CLAUDE-2-ORG` |

### Availability Check Flow

```mermaid
sequenceDiagram
    participant ClaudeAIBot
    participant Store as "Vuex Store"
    participant ClaudeAPI as "claude.ai/api/account"
    
    ClaudeAIBot->>Store: Check store.state.claudeAi.org
    alt Organization ID exists
        ClaudeAIBot->>ClaudeAPI: GET /api/account
        ClaudeAPI-->>ClaudeAIBot: HTTP 200 (success)
        ClaudeAIBot-->>ClaudeAIBot: Return true (available)
    else No organization ID
        ClaudeAIBot-->>ClaudeAIBot: Return false (unavailable)
    end
```

**Sources:** [src/bots/ClaudeAIBot.js:24-38](), [src/components/BotSettings/ClaudeAIBotSettings.vue:19-22]()

## Prompt Sending and Response Handling

The Claude bot uses Server-Sent Events (SSE) to receive streaming responses from the Claude.ai web interface:

### Request Structure

| Field | Value | Purpose |
|-------|--------|---------|
| URL | `https://claude.ai/api/organizations/{org}/chat_conversations/{uuid}/completion` | Endpoint for sending prompts |
| Method | POST with SSE | Allows streaming responses |
| Headers | `text/event-stream, application/json` | Configures streaming |
| Payload | `{prompt, attachments, files, timezone}` | User input and metadata |

### Response Processing Flow

```mermaid
flowchart TD
    sendPrompt["_sendPrompt()"] --> createSSE["new SSE(url, {headers, payload})"]
    createSSE --> streamStart["source.stream()"]
    
    streamStart --> completionEvent["'completion' event"]
    streamStart --> stateChangeEvent["'readystatechange' event"]
    streamStart --> errorEvent["'error' event"]
    
    completionEvent --> parseData["JSON.parse(event.data)"]
    parseData --> updateResponse["onUpdateResponse(callbackParam, {content, done: false})"]
    
    stateChangeEvent --> checkClosed{"source.CLOSED?"}
    checkClosed -->|Yes| finalUpdate["onUpdateResponse(callbackParam, {content, done: true})"]
    checkClosed -->|No| streamStart
    
    errorEvent --> handleError["getSSEDisplayError(event)"]
    finalUpdate --> resolve["Promise.resolve()"]
    handleError --> reject["Promise.reject()"]
```

**Sources:** [src/bots/ClaudeAIBot.js:47-103]()

## Chat Context Management

Each conversation with Claude requires a unique chat context identified by a UUID:

### Context Creation Process

```mermaid
sequenceDiagram
    participant Bot as "ClaudeAIBot"
    participant UUID as "uuidv4()"
    participant ClaudeAPI as "claude.ai/api/organizations/{org}/chat_conversations"
    participant Store as "Chat Context"
    
    Bot->>UUID: Generate UUID
    UUID-->>Bot: Return unique identifier
    Bot->>ClaudeAPI: POST {name: "", uuid: uuid}
    ClaudeAPI-->>Bot: HTTP 201 (created)
    Bot->>Store: Save {uuid} as context
    Store-->>Bot: Context ready for prompts
```

The context structure is minimal but essential:

```javascript
// Context object stored for each conversation
{
  uuid: "generated-uuid-v4-string"
}
```

**Sources:** [src/bots/ClaudeAIBot.js:110-133]()

## User Interface Integration

The Claude bot integrates with ChatALL's settings system through a dedicated Vue component:

### Settings Component Structure

```mermaid
graph TB
    ClaudeAIBotSettings["ClaudeAIBotSettings.vue"] --> LoginSetting["LoginSetting.vue"]
    ClaudeAIBotSettings --> IPC["IPC Listener"]
    ClaudeAIBotSettings --> VuexMutation["setClaudeAi mutation"]
    
    IPC --> BackgroundProcess["background.js"]
    BackgroundProcess --> OrgExtraction["Organization ID extraction"]
    VuexMutation --> Store["store.state.claudeAi.org"]
    
    LoginSetting --> BotInstance["ClaudeAIBot.getInstance()"]
```

### Configuration Flow

| Step | Component | Action |
|------|-----------|--------|
| 1 | Background Process | Extracts organization ID from web session |
| 2 | IPC Channel | Sends `CLAUDE-2-ORG` message with org ID |
| 3 | Settings Component | Receives message and updates Vuex store |
| 4 | Bot Instance | Reads org ID from store for API calls |

**Sources:** [src/components/BotSettings/ClaudeAIBotSettings.vue:1-28](), [public/bots/claude-ai-logo.svg:1-9]()

## Error Handling and Reliability

The Claude bot implementation includes several error handling mechanisms:

- **SSE Error Recovery**: Uses `getSSEDisplayError()` to format streaming errors
- **Async Locking**: Prevents concurrent prompt requests with `AsyncLock`
- **Session Validation**: Checks account status before sending prompts
- **Response Validation**: Parses JSON responses with error catching

The bot requires users to be logged into claude.ai in their browser, and ChatALL extracts the necessary session information to maintain authenticated access to the Claude API endpoints.

**Sources:** [src/bots/ClaudeAIBot.js:14](), [src/bots/ClaudeAIBot.js:78-81](), [src/bots/ClaudeAIBot.js:93-96]()

---

# Page: Chinese AI Services

# Chinese AI Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/bots/you-logo.png](public/bots/you-logo.png)
- [src/bots/PiBot.js](src/bots/PiBot.js)
- [src/bots/QianWenBot.js](src/bots/QianWenBot.js)
- [src/bots/YouChatBot.js](src/bots/YouChatBot.js)

</details>



This document covers the integration of Chinese domestic AI platforms within ChatALL, including implementation details for QianWen, ERNIE, Spark, and other Chinese AI services. These bots provide access to AI models developed and hosted by Chinese technology companies.

For information about other international AI services, see [OpenAI-based Bots](#3.3), [Microsoft Bing Chat Bots](#3.4), and [Other Platform Bots](#3.7).

## Overview

Chinese AI services in ChatALL are implemented as specialized bot classes that extend the base `Bot` class. These services often require different authentication mechanisms, API endpoints, and response parsing compared to international services. The primary Chinese AI service currently implemented is QianWen (通义千问) from Alibaba Cloud.

```mermaid
graph TB
    subgraph "Chinese AI Services"
        QianWenBot["QianWenBot"]
        ERNIEBot["ERNIEBot"]
        SparkBot["SparkBot"]
        ChatGLMBot["ChatGLMBot"]
        KimiBot["KimiBot"]
    end
    
    subgraph "Base Infrastructure"
        Bot["Bot (Base Class)"]
        AsyncLock["AsyncLock"]
        SSE["SSE (Server-Sent Events)"]
        Store["Vuex Store"]
    end
    
    subgraph "External APIs"
        QianWenAPI["qianwen.aliyun.com"]
        ERNIECloud["ERNIE Cloud API"]
        SparkAPI["Spark API"]
        ChatGLMAPI["ChatGLM API"]
    end
    
    Bot --> QianWenBot
    Bot --> ERNIEBot
    Bot --> SparkBot
    Bot --> ChatGLMBot
    Bot --> KimiBot
    
    QianWenBot --> AsyncLock
    QianWenBot --> SSE
    QianWenBot --> Store
    
    QianWenBot --> QianWenAPI
    ERNIEBot --> ERNIECloud
    SparkBot --> SparkAPI
    ChatGLMBot --> ChatGLMAPI
```

Sources: [src/bots/QianWenBot.js:1-225]()

## QianWen Bot Implementation

QianWen (通义千问) is Alibaba Cloud's large language model service. The `QianWenBot` class provides integration with this service using web-based authentication and streaming responses.

### Class Structure

```mermaid
classDiagram
    class QianWenBot {
        +static _brandId: "qianWen"
        +static _className: "QianWenBot"
        +static _logoFilename: "qianwen-logo.png"
        +static _loginUrl: "https://qianwen.aliyun.com/"
        +static _lock: AsyncLock
        
        +getRequestHeaders() Object
        +_checkAvailability() Promise~boolean~
        +_sendPrompt(prompt, onUpdateResponse, callbackParam) Promise
        +createChatContext() Promise~Object~
    }
    
    class Bot {
        <<abstract>>
        +getChatContext() Promise~Object~
        +setChatContext(context) void
        +getSSEDisplayError(event) Error
    }
    
    QianWenBot --|> Bot
```

Sources: [src/bots/QianWenBot.js:15-24]()

### Authentication and Headers

The QianWen service requires XSRF token authentication stored in the Vuex store. The bot retrieves authentication headers from the application state:

```javascript
getRequestHeaders() {
  return {
    "x-xsrf-token": store.state.qianWen?.xsrfToken,
  };
}
```

Sources: [src/bots/QianWenBot.js:26-30]()

### Availability Check

The bot verifies user authentication by making a request to the QianWen query sign endpoint:

```mermaid
sequenceDiagram
    participant QianWenBot
    participant QianWenAPI as "qianwen.aliyun.com"
    participant Store as "Vuex Store"
    
    QianWenBot->>Store: Get xsrfToken
    QianWenBot->>QianWenAPI: POST /querySign
    QianWenAPI-->>QianWenBot: Response with success status
    QianWenBot->>QianWenBot: Return availability boolean
```

Sources: [src/bots/QianWenBot.js:36-55]()

### Chat Context Management

QianWen maintains conversation state through session and message IDs. The `createChatContext` method establishes a new chat session:

```javascript
async createChatContext() {
  // Creates session with sessionId, parentMsgId, userId
  // Returns context object or exception details
}
```

The context structure includes:
- `sessionId`: Unique session identifier
- `parentMsgId`: ID of the previous message in conversation
- `userId`: User identifier
- `exception`: Error information if session creation fails

Sources: [src/bots/QianWenBot.js:192-223]()

## Response Handling and Content Types

QianWen supports multiple content types in its responses, which are processed and formatted appropriately:

```mermaid
flowchart TD
    SSEEvent["SSE Event Received"]
    ParseJSON["Parse JSON Data"]
    CheckContentType{"Check Content Type"}
    
    TextContent["Text Content<br/>contentType: 'text'"]
    PluginContent["Plugin Content<br/>contentType: 'plugin'"]
    ReferenceLink["Reference Links<br/>contentType: 'referenceLink'"]
    UnknownContent["Unknown Content Type"]
    
    FormatText["Append text content"]
    FormatPlugin["Format as '> Plugin: {name}'"]
    FormatLinks["Format as markdown links"]
    FormatUnknown["Mark as unknown type"]
    
    UpdateResponse["Call onUpdateResponse"]
    CheckStop{"Stop Reason?"}
    Complete["Mark response complete"]
    
    SSEEvent --> ParseJSON
    ParseJSON --> CheckContentType
    
    CheckContentType --> TextContent
    CheckContentType --> PluginContent
    CheckContentType --> ReferenceLink
    CheckContentType --> UnknownContent
    
    TextContent --> FormatText
    PluginContent --> FormatPlugin
    ReferenceLink --> FormatLinks
    UnknownContent --> FormatUnknown
    
    FormatText --> UpdateResponse
    FormatPlugin --> UpdateResponse
    FormatLinks --> UpdateResponse
    FormatUnknown --> UpdateResponse
    
    UpdateResponse --> CheckStop
    CheckStop -->|stop| Complete
    CheckStop -->|continue| SSEEvent
```

Sources: [src/bots/QianWenBot.js:129-172]()

### Content Type Processing

The bot handles different response content types:

1. **Text Content**: Direct text responses from the model
2. **Plugin Content**: Indicates when QianWen uses plugins, formatted as `> Plugin: {pluginName}`
3. **Reference Links**: External links provided by the model, formatted as markdown with Chinese text "相关链接"
4. **Unknown Types**: Fallback for unrecognized content types

Sources: [src/bots/QianWenBot.js:131-160]()

## Request Flow Architecture

```mermaid
sequenceDiagram
    participant User
    participant QianWenBot
    participant Store as "Vuex Store"
    participant SSE as "SSE Connection"
    participant API as "qianwen.biz.aliyun.com"
    
    User->>QianWenBot: _sendPrompt(prompt)
    QianWenBot->>QianWenBot: getChatContext()
    QianWenBot->>Store: Get xsrfToken
    
    Note over QianWenBot: Prepare request payload
    QianWenBot->>QianWenBot: generateRandomId()
    
    QianWenBot->>SSE: Create SSE connection
    SSE->>API: POST /dialog/conversation
    
    loop Streaming Response
        API-->>SSE: Stream chunk
        SSE-->>QianWenBot: message event
        QianWenBot->>QianWenBot: Parse content
        QianWenBot->>User: onUpdateResponse()
    end
    
    API-->>SSE: [DONE]
    QianWenBot->>QianWenBot: setChatContext()
    QianWenBot->>User: Final response
```

Sources: [src/bots/QianWenBot.js:65-184]()

## Payload Structure

The request payload sent to QianWen includes:

```javascript
{
  action: "next",
  contents: [{
    contentType: "text",
    content: prompt,
    role: "user"
  }],
  mode: "chat",
  model: "",
  parentMsgId: context.parentMessageId || "",
  requestId: generateRandomId(),
  sessionId: context.sessionId,
  sessionType: "text_chat",
  userAction: context.parentMessageId ? "chat" : "new_top"
}
```

The `userAction` field differentiates between new conversations (`"new_top"`) and continuing existing conversations (`"chat"`).

Sources: [src/bots/QianWenBot.js:72-88]()

## Error Handling

The implementation includes comprehensive error handling for:

1. **Authentication Failures**: Missing or invalid XSRF tokens
2. **Network Errors**: Connection issues with the QianWen API
3. **Response Parsing Errors**: Malformed JSON in streaming responses
4. **Session Creation Failures**: Problems establishing chat contexts

Error information is captured in the chat context as exception objects containing `errorCode` and `errorMsg` fields.

Sources: [src/bots/QianWenBot.js:91-98](), [src/bots/QianWenBot.js:119-122](), [src/bots/QianWenBot.js:174-177]()

## Utility Functions

The implementation includes a utility function for generating random request IDs:

```javascript
function generateRandomId() {
  let randomStr = "";
  for (let i = 0; i < 32; i++) {
    randomStr += Math.floor(Math.random() * 16).toString(16);
  }
  return randomStr;
}
```

This 32-character hexadecimal string serves as a unique identifier for each request to the QianWen API.

Sources: [src/bots/QianWenBot.js:7-13]()

---

# Page: Other Platform Bots

# Other Platform Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bots/DevBot.js](src/bots/DevBot.js)
- [src/bots/huggingface/GradioBot.js](src/bots/huggingface/GradioBot.js)
- [src/bots/lmsys/LMSYSBot.js](src/bots/lmsys/LMSYSBot.js)
- [src/bots/poe/PoeBot.js](src/bots/poe/PoeBot.js)
- [src/components/BotSettings/HuggingChatBotSettings.vue](src/components/BotSettings/HuggingChatBotSettings.vue)
- [src/components/BotSettings/PoeBotSettings.vue](src/components/BotSettings/PoeBotSettings.vue)
- [src/components/BotSettings/QianWenBotSettings.vue](src/components/BotSettings/QianWenBotSettings.vue)

</details>



This document covers additional bot integrations in ChatALL that extend beyond the major AI platform categories. These include research platforms like LMSYS Chatbot Arena, community platforms like Poe, Gradio-based service integrations, and development utilities. For OpenAI-based bots, see [OpenAI-based Bots](#3.3). For Chinese AI services, see [Chinese AI Services](#3.6).

## LMSYS Chatbot Arena Integration

The `LMSYSBot` class provides integration with LMSYS Chatbot Arena, a research platform for comparing different large language models. This bot extends the `GradioBot` base class since LMSYS uses a Gradio interface.

### LMSYSBot Implementation

The `LMSYSBot` is implemented as a specialized Gradio bot with specific configuration for the LMSYS service:

```mermaid
classDiagram
    class Bot {
        +_brandId: string
        +_className: string
        +_logoFilename: string
        +_checkAvailability()
        +_sendPrompt()
        +createChatContext()
    }
    
    class GradioBot {
        +_fnIndexes: Array
        +config: Object
        +eventListeners: Map
        +_sendFnIndex()
        +makeData()
        +parseData()
        +parseError()
    }
    
    class LMSYSBot {
        +_brandId: "lmsys"
        +_loginUrl: "https://chat.lmsys.org/"
        +_fnIndexes: [41, 42]
        +_triggerId: 93
        +_lock: AsyncLock
        +makeData()
        +parseData()
        +parseError()
    }
    
    Bot <|-- GradioBot
    GradioBot <|-- LMSYSBot
```

**Sources:** [src/bots/lmsys/LMSYSBot.js:1-70](), [src/bots/huggingface/GradioBot.js:1-195]()

### LMSYS Request Queuing

The `LMSYSBot` implements request queuing using `AsyncLock` to prevent overwhelming the LMSYS service:

| Property | Value | Purpose |
|----------|-------|---------|
| `_fnIndexes` | `[41, 42]` | API endpoints for prompt and generation |
| `_triggerId` | `93` | Session trigger identifier |
| `_lock` | `AsyncLock` | Serializes requests to LMSYS |

The bot implements custom data parsing for LMSYS responses in the `parseData()` method [src/bots/lmsys/LMSYSBot.js:41-54]() and error handling that includes session refresh functionality [src/bots/lmsys/LMSYSBot.js:56-68]().

**Sources:** [src/bots/lmsys/LMSYSBot.js:12-15](), [src/bots/lmsys/LMSYSBot.js:29-39]()

## Poe Platform Integration

The `PoeBot` class integrates with Poe.com, Quora's AI platform that provides access to multiple AI models through a unified interface. Unlike other bots, Poe uses a complex GraphQL API with WebSocket streaming.

### Poe Authentication and Communication

```mermaid
sequenceDiagram
    participant PoeBot
    participant "PoeBotSettings" as Settings
    participant "background.js" as Main
    participant "Poe API" as API
    participant WebSocket as WS
    
    Settings->>Main: Request formkey via IPC
    Main->>API: Extract formkey from page
    Main->>Settings: Send POE-FORMKEY via IPC
    Settings->>PoeBot: Store formkey in Vuex store
    
    PoeBot->>API: gqlPost("subscriptionsMutation")
    PoeBot->>WS: Connect to tch subdomain
    PoeBot->>API: gqlPost("sendMessageMutation")
    WS->>PoeBot: Stream messageAdded events
    PoeBot->>PoeBot: Parse streaming response
```

**Sources:** [src/bots/poe/PoeBot.js:26-58](), [src/components/BotSettings/PoeBotSettings.vue:18-26]()

### Poe GraphQL Operations

The `PoeBot` implements several GraphQL operations with specific query hashes:

| Operation | Hash | Purpose |
|-----------|------|---------|
| `chatHelpers_sendMessageMutation_Mutation` | `dc684d8e0aab4cee...` | Send user prompt |
| `subscriptionsMutation` | `61c1bfa1ba167fd0...` | Subscribe to message updates |
| `AnnotateWithIdsProviderQuery` | `b4e6992c3af8f208...` | Context annotation |
| `ChatListPaginationQuery` | `c2e523bd328fee74...` | Chat history pagination |

The bot maintains context state including `buildId`, `chatId`, `settings`, and `lastMessageId` [src/bots/poe/PoeBot.js:15-20]().

**Sources:** [src/bots/poe/PoeBot.js:29-38](), [src/bots/poe/PoeBot.js:104-215]()

## Gradio-Based Services

The `GradioBot` class serves as a base implementation for integrating with any Gradio-powered AI service. Gradio is a popular framework for creating web interfaces for machine learning models.

### Gradio Communication Pattern

```mermaid
flowchart TD
    A["GradioBot._sendPrompt()"] --> B["_sendFnIndex() for each fnIndex"]
    B --> C["POST /queue/join"]
    C --> D["SSE /queue/data"]
    D --> E{Event Type}
    E -->|"estimation"| F["Show queue position"]
    E -->|"process_generating"| G["Parse partial response"]
    E -->|"process_completed"| H["Parse final response"]
    E -->|"queue_full"| I["Reject with queue full error"]
    
    F --> D
    G --> D
    H --> J["resolve()"]
    I --> K["reject()"]
```

**Sources:** [src/bots/huggingface/GradioBot.js:57-173]()

### Gradio Configuration System

The `GradioBot` fetches configuration from the `/config` endpoint and maintains several key properties:

| Property | Description | Source |
|----------|-------------|---------|
| `config.path` | API path prefix | `/config` response |
| `config.root` | Base URL | Constructor `_loginUrl` |
| `_fnIndexes` | Function call sequence | Subclass definition |
| `session_hash` | Session identifier | `createChatContext()` |

**Sources:** [src/bots/huggingface/GradioBot.js:24-48](), [src/bots/huggingface/GradioBot.js:181-183]()

### HuggingChat Integration

The `HuggingChatBot` extends `GradioBot` to provide access to Hugging Face's chat interface. It uses the standard login setting component for authentication:

```mermaid
classDiagram
    class GradioBot {
        +_loginUrl: string
        +_fnIndexes: Array
        +makeData()
        +parseData()
    }
    
    class HuggingChatBot {
        +_brandId: "huggingchat"
        +_loginUrl: "huggingface.co/chat"
    }
    
    class HuggingChatBotSettings {
        +LoginSetting component
        +bot: HuggingChatBot instance
    }
    
    GradioBot <|-- HuggingChatBot
    HuggingChatBot <-- HuggingChatBotSettings
```

**Sources:** [src/components/BotSettings/HuggingChatBotSettings.vue:1-17]()

## Development and Testing Bots

### DevBot Implementation

The `DevBot` class provides a simple echo bot for development and testing purposes. It always returns the input prompt as the response and is always available:

| Property | Value | Purpose |
|----------|-------|---------|
| `_brandId` | `"dev"` | Development bot identifier |
| `_isAvailable` | `true` | Always available for testing |
| `_isDarkLogo` | `true` | UI theming hint |

The `DevBot` implements the minimal `Bot` interface with a trivial `_sendPrompt()` method that immediately returns the input prompt [src/bots/DevBot.js:30-51]().

**Sources:** [src/bots/DevBot.js:1-63]()

## Platform Bot Architecture Summary

```mermaid
graph TB
    subgraph "Bot Base Classes"
        Bot["Bot (Base)"]
        GradioBot["GradioBot (Gradio Services)"]
    end
    
    subgraph "Research Platforms"
        LMSYSBot["LMSYSBot"]
    end
    
    subgraph "Community Platforms" 
        PoeBot["PoeBot"]
    end
    
    subgraph "ML Platform Services"
        HuggingChatBot["HuggingChatBot"]
        GradioBasedBot["Other Gradio Services"]
    end
    
    subgraph "Development Tools"
        DevBot["DevBot"]
    end
    
    subgraph "Settings Components"
        PoeBotSettings["PoeBotSettings.vue"]
        HuggingChatBotSettings["HuggingChatBotSettings.vue"]
    end
    
    Bot --> PoeBot
    Bot --> DevBot
    Bot --> GradioBot
    GradioBot --> LMSYSBot
    GradioBot --> HuggingChatBot
    GradioBot --> GradioBasedBot
    
    PoeBot --> PoeBotSettings
    HuggingChatBot --> HuggingChatBotSettings
```

**Sources:** [src/bots/Bot.js](), [src/bots/huggingface/GradioBot.js:6-18](), [src/bots/lmsys/LMSYSBot.js:4-12](), [src/bots/poe/PoeBot.js:8-13](), [src/bots/DevBot.js:3-9]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/BotSettings/AzureOpenAIAPIBotSettings.vue](src/components/BotSettings/AzureOpenAIAPIBotSettings.vue)
- [src/components/BotSettings/CommonBotSettings.vue](src/components/BotSettings/CommonBotSettings.vue)
- [src/components/BotSettings/GradioAppBotSettings.vue](src/components/BotSettings/GradioAppBotSettings.vue)
- [src/components/BotSettings/OpenAIAPIBotSettings.vue](src/components/BotSettings/OpenAIAPIBotSettings.vue)
- [src/components/BotSettings/PhindBotSettings.vue](src/components/BotSettings/PhindBotSettings.vue)
- [src/components/BotSettings/WenxinQianfanBotSettings.vue](src/components/BotSettings/WenxinQianfanBotSettings.vue)
- [src/components/BotSettings/settings.const.js](src/components/BotSettings/settings.const.js)

</details>



This guide covers how to use ChatALL effectively, explaining the interface, features, and workflows to help you get the most out of the application. ChatALL allows you to send prompts to multiple AI bots simultaneously, compare their responses, and manage your conversations.

For information about developing or extending ChatALL, see the [Development Guide](#5).

## Interface Overview

ChatALL's interface is designed to make it easy to interact with multiple AI bots simultaneously:

```mermaid
graph TB
    subgraph "ChatALL Main Interface"
        HeaderBar["Header Bar"]
        ChatMessagesArea["Chat Messages Area"]
        FooterBar["Footer Bar (User Input)"]
        ChatDrawer["Chat Drawer (Multiple Chats)"]
    end
    
    HeaderBar --> FindBtn["Find Button"]
    HeaderBar --> ClearMessagesBtn["Clear Messages Button"]
    HeaderBar --> SettingsBtn["Settings Button"]
    HeaderBar --> ShortcutGuideBtn["Shortcut Guide Button"]
    HeaderBar --> ChatDrawerBtn["Chat Drawer Toggle"]
    HeaderBar --> ColumnView["Column View Selectors"]
    
    ChatMessagesArea --> UserPrompt["User Prompt"]
    ChatMessagesArea --> BotResponses["Bot Responses"]
    ChatMessagesArea --> ResponseActions["Response Actions (Highlight/Delete)"]
    
    FooterBar --> PromptTextarea["Prompt Textarea"]
    FooterBar --> SendPromptBtn["Send Prompt Button"]
    FooterBar --> BotLogos["Bot Selection Icons"]
    FooterBar --> BotsMenuBtn["Bots Menu Button"]
    FooterBar --> PromptManagementBtn["Prompt Management"]
    
    ChatDrawer --> NewChatListItem["New Chat Button"]
    ChatDrawer --> ChatDrawerItems["Chat List Items"]
```

Sources: [src/components/Footer/FooterBar.vue:1-531](), [src/components/Footer/BotsMenu.vue:1-146](), [src/components/ChatDrawer/ChatDrawer.vue:1-113]()

## Basic Usage

### Sending Prompts and Receiving Responses

The primary workflow in ChatALL involves these steps:

```mermaid
sequenceDiagram
    participant User
    participant FooterBar as "FooterBar.vue"
    participant Store as "Vuex Store"
    participant Bots as "Bot Instances"
    participant AI as "AI Services"
    
    User->>FooterBar: Type prompt in PromptTextarea
    User->>FooterBar: Select bots via BotLogo components
    User->>FooterBar: Click SendPromptBtn/Press Enter
    
    FooterBar->>Store: dispatch("sendPrompt")
    Note over Store: Prompt and bot list passed to store
    
    Store->>Bots: For each selected bot
    
    loop Each Bot
        Bots->>AI: Send prompt to API/Web
        AI-->>Bots: Stream responses
        Bots-->>Store: Update responses in store
        Store-->>User: Display in ChatMessagesArea
    end
```

1. Type your question or request in the text area at the bottom of the window
2. Select which AI bots to use by clicking their icons in the footer bar
3. Click "Send Prompt" or press Enter
4. View the responses as they stream in from each selected bot

Sources: [src/components/Footer/FooterBar.vue:270-301]()

## Bot Settings and Configuration

ChatALL provides comprehensive configuration options for each bot through its settings system. To access bot settings, click the settings button in the header bar and navigate to the specific bot you want to configure.

### Settings System Architecture

The settings system is built around a common interface that supports multiple input types:

```mermaid
graph TB
    subgraph "Bot Settings Architecture"
        CommonBotSettings["CommonBotSettings.vue"]
        SettingsConst["settings.const.js"]
        BotSpecificSettings["Bot-Specific Settings"]
    end
    
    subgraph "Setting Types (Type enum)"
        TypeText["Type.Text (0)"]
        TypeSlider["Type.Slider (1)"]
        TypeSelect["Type.Select (2)"]
        TypeCombobox["Type.Combobox (3)"]
        TypeCheckbox["Type.Checkbox (4)"]
    end
    
    subgraph "Bot Settings Components"
        OpenAISettings["OpenAIAPIBotSettings.vue"]
        AzureSettings["AzureOpenAIAPIBotSettings.vue"]
        WenxinSettings["WenxinQianfanBotSettings.vue"]
        GradioSettings["GradioAppBotSettings.vue"]
        PhindSettings["PhindBotSettings.vue"]
    end
    
    CommonBotSettings --> SettingsConst
    SettingsConst --> TypeText
    SettingsConst --> TypeSlider
    SettingsConst --> TypeSelect
    SettingsConst --> TypeCombobox
    SettingsConst --> TypeCheckbox
    
    BotSpecificSettings --> OpenAISettings
    BotSpecificSettings --> AzureSettings
    BotSpecificSettings --> WenxinSettings
    BotSpecificSettings --> GradioSettings
    BotSpecificSettings --> PhindSettings
    
    OpenAISettings --> CommonBotSettings
    AzureSettings --> CommonBotSettings
    WenxinSettings --> CommonBotSettings
    GradioSettings --> CommonBotSettings
    PhindSettings --> CommonBotSettings
```

Sources: [src/components/BotSettings/CommonBotSettings.vue:1-189](), [src/components/BotSettings/settings.const.js:1-8]()

### Common Setting Types

Each bot can use different types of configuration inputs:

| Setting Type | Purpose | Example Use Cases |
|-------------|---------|-------------------|
| `Type.Text` | Text input fields | API keys, URLs, deployment names |
| `Type.Slider` | Numeric sliders with min/max | Temperature (0-2), past rounds (0-10) |
| `Type.Select` | Dropdown selection | Model selection, conversation modes |
| `Type.Combobox` | Editable dropdown | Custom model names with suggestions |
| `Type.Checkbox` | Boolean toggles | Feature enable/disable flags |

Sources: [src/components/BotSettings/settings.const.js:1-8](), [src/components/BotSettings/CommonBotSettings.vue:10-101]()

### API-Based Bot Configuration

For bots that use official APIs, you typically need to configure:

#### OpenAI API Bot Settings
- **API Key**: Your OpenAI API key (format: `sk-...`)
- **Temperature**: Response randomness (0.0 = deterministic, 2.0 = very random)
- **Past Rounds**: Number of previous conversation rounds to include (0-10)
- **Alternative URL**: Custom API endpoint for proxies or compatible services

#### Azure OpenAI API Settings
- **Azure API Key**: Your Azure OpenAI resource key
- **Instance Name**: Azure OpenAI resource instance name
- **Deployment Name**: Model deployment name in Azure
- **API Version**: Azure OpenAI API version to use
- **Temperature**: Response randomness (0.0-2.0)
- **Past Rounds**: Conversation context length (0-10)

#### Chinese AI Services (Example: Wenxin Qianfan)
- **API Key**: Service API key
- **Secret Key**: Service secret key for authentication
- **Past Rounds**: Context window size (0-10)

Sources: [src/components/BotSettings/OpenAIAPIBotSettings.vue:17-54](), [src/components/BotSettings/AzureOpenAIAPIBotSettings.vue:16-64](), [src/components/BotSettings/WenxinQianfanBotSettings.vue:15-40]()

### Web-Based Bot Configuration

Some bots access services through web interfaces and require different configuration:

#### Gradio App Bot Settings
- **URL**: Gradio application URL (e.g., `https://*.hf.space`, `http://127.0.0.1:7861`)
- **Function Index**: Gradio function index to call (typically `0`)

#### Model Selection Bots
Some services allow model selection:
- **Model**: Choose from available models (e.g., "Phind Model", "GPT-3.5-Turbo", "GPT-4")

Sources: [src/components/BotSettings/GradioAppBotSettings.vue:16-33](), [src/components/BotSettings/PhindBotSettings.vue:15-22]()

### Configuration Best Practices

1. **API Keys**: Store your API keys securely. ChatALL stores them locally and marks them as secrets in the UI
2. **Temperature Settings**: Start with 0.7-1.0 for balanced responses. Use lower values (0.0-0.3) for factual queries, higher values (1.0-2.0) for creative tasks
3. **Past Rounds**: Higher values provide better context but use more tokens. Start with 3-5 rounds for most conversations
4. **Alternative URLs**: Use custom endpoints for proxy services or self-hosted models that implement OpenAI-compatible APIs

### Settings Persistence

Bot settings are automatically saved to your local configuration and persist between sessions. The `CommonBotSettings` component handles:
- Real-time validation of slider inputs
- Automatic saving to Vuex store via mutation types (e.g., `setOpenaiApi`, `setAzureOpenaiApi`)
- Localized setting titles and descriptions through the i18n system

Sources: [src/components/BotSettings/CommonBotSettings.vue:132-142](), [src/components/BotSettings/CommonBotSettings.vue:168-182]()

### Bot Selection

You can control which bots receive your prompts:

1. **Quick Selection**: Click bot icons in the footer to toggle them on/off
2. **Bots Menu**: Click the three dots icon to see all available bots
3. **Keyboard Shortcuts**: Use Ctrl+1 through Ctrl+9 to toggle favorite bots
4. **Context Menu**: Right-click in the bot area for options to enable/disable all bots

Sources: [src/components/Footer/FooterBar.vue:85-102](), [src/components/Footer/BotsMenu.vue:1-146](), [src/components/ShortcutGuide/shortcut.const.js:140-210]()

### Working with Responses

Each bot response appears in the chat area. You can:

- **Highlight** a useful response by hovering over it and clicking the star icon
- **Delete** an unwanted response using the trash icon
- **Copy** response text using the copy icon
- **Compare** responses side-by-side using the column view options (1, 2, or 3 columns)

Sources: [README.md:75-76]()

## Managing Chats

ChatALL supports multiple conversation threads:

```mermaid
graph TB
    subgraph "Chat Management System"
        ChatDrawer["ChatDrawer.vue"]
        ChatDrawerItem["ChatDrawerItem.vue"]
        Store["Vuex Store (currentChatIndex)"]
        DB["IndexedDB (Chats/Messages)"]
    end
    
    ChatDrawer --> NewChatBtn["New Chat Button"]
    ChatDrawer --> ChatItems["Chat Items List"]
    
    ChatItems --> ChatDrawerItem
    ChatDrawerItem --> EditChat["Edit Button (Rename)"]
    ChatDrawerItem --> DeleteChat["Delete Button"]
    
    ChatDrawerItem --> Store
    Store --> DB
    
    User --> ChatDrawerItem
    ChatDrawerItem --"selectChat()"--> Store
    NewChatBtn --"onAddChat()"--> Store
    Store --"Updated Chat List"--> ChatDrawer
```

### Creating and Switching Chats

1. Open the chat drawer by clicking the drawer icon in the header or pressing Ctrl+D
2. Create a new chat by clicking "New Chat" or pressing Ctrl+N
3. Switch between chats by clicking on them in the drawer

Sources: [src/components/ChatDrawer/ChatDrawer.vue:1-113](), [src/components/ChatDrawer/ChatDrawerItem.vue:1-135](), [src/components/ShortcutGuide/shortcut.const.js:67-84]()

### Editing and Deleting Chats

- **Rename**: Click the pencil icon next to a chat, enter a new name, and confirm
- **Delete**: Click the trash icon next to a chat and confirm deletion

Note: The first prompt you send in a new chat will automatically become its title unless you manually rename it.

Sources: [src/components/ChatDrawer/ChatDrawerItem.vue:1-135](), [src/components/Footer/FooterBar.vue:411-420]()

## Prompt Management

ChatALL allows you to save and reuse prompts:

```mermaid
graph TB
    subgraph "Prompt Management System"
        PromptMgmtBtn["PromptManagementBtn"]
        PromptModal["PromptModal.vue"]
        Store["Vuex Store (prompts)"]
    end
    
    PromptMgmtBtn --> PromptModal
    PromptModal --> Search["Search Field"]
    PromptModal --> PromptList["Prompt List (DataTable)"]
    PromptModal --> AddBtn["Add Prompt Button"]
    PromptModal --> LanguageSelect["Language Selector"]
    
    PromptList --> UsePrompt["Click to Use"]
    PromptList --> EditPrompt["Edit Button"]
    PromptList --> PinPrompt["Pin/Star Button"]
    PromptList --> DeletePrompt["Delete Button"]
    
    AddBtn --> AddEditDialog["Add/Edit Dialog"]
    EditPrompt --> AddEditDialog
    
    AddEditDialog --> Store
    Store --> PromptList
```

### Saving and Using Prompts

1. Click the prompt management button (next to the text area) or press Ctrl+P
2. To add a new prompt:
   - Click "Add Prompt"
   - Enter a title and prompt text
   - Click "Done"
3. To use a saved prompt:
   - Find it in the list (you can search or filter by language)
   - Click on it to insert into the input field

### Managing Prompts

- **Pin**: Click the star icon to pin/unpin a prompt (pinned prompts appear at the top)
- **Edit**: Click the pencil icon to modify a prompt
- **Delete**: Click the trash icon to remove a prompt
- **Filter by Language**: Use the language selector to show prompts in a specific language

Sources: [src/components/PromptModal.vue:1-288](), [src/components/Footer/FooterBar.vue:107-113](), [src/components/ShortcutGuide/shortcut.const.js:86-94]()

## Advanced Features

### Keyboard Shortcuts

ChatALL provides numerous keyboard shortcuts for efficient operation:

| Action | Shortcut |
|--------|----------|
| Show all shortcuts | Ctrl+/ or Cmd+/ |
| Focus prompt textarea | Ctrl+K or Cmd+K |
| Find in chat | Ctrl+F or Cmd+F |
| Clear messages | Ctrl+E or Cmd+E |
| Settings | Ctrl+, or Cmd+, |
| Toggle bot menu | Ctrl+Tab |
| Toggle chat drawer | Ctrl+D or Cmd+D |
| New chat | Ctrl+N or Cmd+N |
| Prompt management | Ctrl+P or Cmd+P |
| Browse prompt history | Ctrl+↑/↓ or Cmd+↑/↓ |
| Column view (1/2/3) | F1 / F2 / F3 |
| Toggle favorite bots 1-9 | Ctrl+1 through Ctrl+9 |

Press Ctrl+/ (or Cmd+/ on macOS) to see all available shortcuts with visual guides.

Sources: [src/components/ShortcutGuide/shortcut.const.js:1-211](), [src/components/ShortcutGuide/ShortcutGuide.vue:1-129](), [README.md:80]()

### Multi-Column View

Change how responses are displayed:
- Click the column buttons in the header
- Use F1, F2, or F3 function keys
- This allows for easier side-by-side comparison of responses

Sources: [src/components/ShortcutGuide/shortcut.const.js:119-138](), [README.md:76]()

### Custom Actions

Actions are powerful tools for processing multiple bot responses:

1. Go to Settings > Chat
2. In the Actions section, click "Add Action"
3. Configure:
   - **Name**: Descriptive name for the action (e.g., "Summarize")
   - **Prefix**: Text to appear before processed responses
   - **Template**: How each response should be formatted using {botName} and {botResponse} variables
   - **Suffix**: Text to appear after processed responses
4. Use the action by selecting responses and choosing your custom action

Example: Create a summary action that compares different bot responses in a table format.

Sources: [src/components/ChatSetting.vue:42-83](), [src/components/ChatAction.vue:1-199](), [src/helpers/template-helper.js:1-39]()

### Export/Import Data

To backup or transfer your chat history and settings:

1. Go to Settings > Chat
2. Use the Export button to save your data
3. Use the Import button to restore from a backup file

Sources: [src/components/ChatSetting.vue:17-40](), [README.md:82-84]()

## Supported AI Bots

ChatALL supports a wide range of AI bots through both API access and web interfaces:

| Bot | Access Method | Notes |
|-----|---------------|-------|
| ChatGPT | Web & API | Includes web browsing, Azure OpenAI service |
| Claude | Web & API | Anthropic's AI assistant |
| Gemini | Web & API | Google's AI model |
| Copilot (Bing Chat) | Web | Microsoft's AI assistant |
| Baidu ERNIE | API | Chinese language model |
| Cohere Command | API | Various specialized models |
| Groq Cloud | API | High-performance inference |
| xAI Grok | API | Elon Musk's AI company |
| Many others | Web | Including Character.AI, HuggingChat, Perplexity, etc. |

For web-based bots, you'll need:
1. A valid account for the service
2. To log in through ChatALL's interface

For API-based bots, you'll need:
1. A valid API key
2. To enter it in the bot's settings in ChatALL

Note: Web-based connections (marked with "Web Access") are inherently less reliable as service providers regularly update their interfaces. API connections are recommended for consistent performance.

Sources: [README.md:29-63](), [README.md:67-69]()

## Quick Tips

- **Quick-prompt mode**: Send a new prompt without waiting for previous responses to complete
- **Find text**: Use Ctrl+F to search within the chat
- **Prompt history**: Press Ctrl+↑/↓ to cycle through previously sent prompts
- **Drag to reorder**: Rearrange bot icons in the footer by dragging them
- **Right-click menu**: Right-click in the bot area for options to enable/disable all bots

Sources: [README.md:73-84](), [src/components/FindModal.vue:1-152](), [src/components/Footer/FooterBar.vue:385-408]()

## Troubleshooting

If you encounter issues:

1. **Refresh**: Press Ctrl+R or Cmd+R
2. **Restart**: Exit ChatALL and run it again
3. **Re-login**: Open settings and click the login/logout link for problematic bots
4. **Create a new chat**: Sometimes starting fresh helps resolve issues

If problems persist, you can reset ChatALL by deleting its data directory:
- Windows: `C:\Users\<user>\AppData\Roaming\chatall\`
- Linux: `/home/<user>/.config/chatall/`
- macOS: `/Users/<user>/Library/Application Support/chatall/`

Sources: [README.md:135-152]()

## System Requirements

ChatALL is a client application, not a proxy. To use it effectively, you need:

1. Working accounts and/or API tokens for the bots you wish to use
2. Reliable network connections to these services
3. Windows, macOS, or Linux operating system

Sources: [README.md:102-107]()

---

# Page: Bot Settings and Configuration

# Bot Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/BotSettings/AzureOpenAIAPIBotSettings.vue](src/components/BotSettings/AzureOpenAIAPIBotSettings.vue)
- [src/components/BotSettings/BardBotSettings.vue](src/components/BotSettings/BardBotSettings.vue)
- [src/components/BotSettings/BingChatBotSettings.vue](src/components/BotSettings/BingChatBotSettings.vue)
- [src/components/BotSettings/ChatGPTBotSettings.vue](src/components/BotSettings/ChatGPTBotSettings.vue)
- [src/components/BotSettings/CommonBotSettings.vue](src/components/BotSettings/CommonBotSettings.vue)
- [src/components/BotSettings/GradioAppBotSettings.vue](src/components/BotSettings/GradioAppBotSettings.vue)
- [src/components/BotSettings/LMSYSBotSettings.vue](src/components/BotSettings/LMSYSBotSettings.vue)
- [src/components/BotSettings/MOSSBotSettings.vue](src/components/BotSettings/MOSSBotSettings.vue)
- [src/components/BotSettings/OpenAIAPIBotSettings.vue](src/components/BotSettings/OpenAIAPIBotSettings.vue)
- [src/components/BotSettings/PhindBotSettings.vue](src/components/BotSettings/PhindBotSettings.vue)
- [src/components/BotSettings/SparkBotSettings.vue](src/components/BotSettings/SparkBotSettings.vue)
- [src/components/BotSettings/WenxinQianfanBotSettings.vue](src/components/BotSettings/WenxinQianfanBotSettings.vue)
- [src/components/BotSettings/settings.const.js](src/components/BotSettings/settings.const.js)

</details>



This document covers ChatALL's bot configuration system, which allows users to configure API keys, model parameters, and authentication settings for individual AI bots through the user interface. The system provides a standardized framework for managing diverse bot configurations ranging from simple login credentials to complex API parameters.

For information about adding new bots to the system, see [Adding New Bots](#5.2). For details about the bot system architecture, see [Bot System](#3).

## Overview

ChatALL's bot settings system is built around a modular architecture that accommodates different types of AI service integrations. The system handles two primary categories of bot configurations:

1. **API-based bots** - Services that require API keys, endpoints, and model parameters
2. **Web-based bots** - Services that require browser-based authentication and session management

## Settings Architecture

The bot settings system uses a component-based architecture with shared utilities for common configuration patterns.

```mermaid
graph TB
    subgraph "Settings UI Layer"
        Individual["Individual Bot Settings Components"]
        CommonBotSettings["CommonBotSettings.vue"]
        LoginSetting["LoginSetting.vue"]
    end
    
    subgraph "Configuration Types"
        TextType["Text Input (API Keys)"]
        SliderType["Slider (Temperature, Past Rounds)"]
        SelectType["Select (Model Choice)"]
        ComboboxType["Combobox (Custom Options)"]
        CheckboxType["Checkbox (Toggles)"]
    end
    
    subgraph "State Management"
        VuexStore["Vuex Store"]
        Mutations["Bot-specific Mutations"]
        LocalStorage["Browser LocalStorage"]
    end
    
    subgraph "Bot Instances"
        APIBots["API-based Bots"]
        WebBots["Web-based Bots"]
        BotInstances["Bot.getInstance()"]
    end
    
    Individual --> CommonBotSettings
    Individual --> LoginSetting
    CommonBotSettings --> TextType
    CommonBotSettings --> SliderType
    CommonBotSettings --> SelectType
    CommonBotSettings --> ComboboxType
    CommonBotSettings --> CheckboxType
    
    CommonBotSettings --> VuexStore
    LoginSetting --> VuexStore
    VuexStore --> Mutations
    VuexStore --> LocalStorage
    
    VuexStore --> APIBots
    VuexStore --> WebBots
    APIBots --> BotInstances
    WebBots --> BotInstances
```

**Sources:** [src/components/BotSettings/CommonBotSettings.vue](), [src/components/BotSettings/settings.const.js]()

## Setting Types and Components

### CommonBotSettings Component

The `CommonBotSettings` component provides a reusable framework for rendering bot configuration interfaces. It accepts a settings array that defines the UI controls and their behavior.

| Setting Type | Usage | Example Configuration |
|--------------|-------|----------------------|
| `Type.Text` | API keys, URLs, text input | API keys, custom endpoints |
| `Type.Slider` | Numeric parameters with ranges | Temperature (0-2), past rounds (0-10) |
| `Type.Select` | Predefined option selection | Model selection, conversation modes |
| `Type.Combobox` | Flexible input with suggestions | Custom model names |
| `Type.Checkbox` | Boolean toggles | Feature enablement |

The component uses Vue's reactive system to automatically sync changes with the Vuex store via mutation types specified in each bot's settings configuration.

**Sources:** [src/components/BotSettings/CommonBotSettings.vue:107-142](), [src/components/BotSettings/settings.const.js:1-7]()

### API-based Bot Configuration

API-based bots use `CommonBotSettings` with structured configuration arrays. The most common pattern includes:

```mermaid
graph LR
    subgraph "OpenAI API Configuration"
        APIKey["apiKey (Text)"]
        Temperature["temperature (Slider 0-2)"]
        PastRounds["pastRounds (Slider 0-10)"]
        AlterURL["alterUrl (Text)"]
    end
    
    subgraph "Azure OpenAI Configuration"
        AzureKey["azureApiKey (Text)"]
        InstanceName["azureApiInstanceName (Text)"]
        DeploymentName["azureOpenAIApiDeploymentName (Text)"]
        APIVersion["azureOpenAIApiVersion (Text)"]
        AzureTemp["temperature (Slider 0-2)"]
        AzurePast["pastRounds (Slider 0-10)"]
    end
    
    subgraph "Wenxin Qianfan Configuration"
        WXAPIKey["apiKey (Text)"]
        WXSecretKey["secretKey (Text)"]
        WXPastRounds["pastRounds (Slider 0-10)"]
    end
```

**Sources:** [src/components/BotSettings/OpenAIAPIBotSettings.vue:17-54](), [src/components/BotSettings/AzureOpenAIAPIBotSettings.vue:16-64](), [src/components/BotSettings/WenxinQianfanBotSettings.vue:15-40]()

### Web-based Bot Configuration

Web-based bots typically use the `LoginSetting` component for browser-based authentication. Some bots include additional configuration options:

- **ChatGPT Bot**: Includes auto-refresh toggle for session management
- **Basic Web Bots**: Only require login credentials (Bing Chat, Bard, LMSYS, Spark)

```mermaid
graph TB
    subgraph "ChatGPT Settings"
        LoginComp["LoginSetting Component"]
        AutoRefresh["autoRefresh Checkbox"]
        RefreshCycle["AUTO_REFRESH_CYCLE (45s)"]
    end
    
    subgraph "Simple Web Bots"
        BingLogin["BingChatBot LoginSetting"]
        BardLogin["BardBot LoginSetting"]
        LMSYSLogin["LMSYSBot LoginSetting"]
        SparkLogin["SparkBot LoginSetting"]
    end
    
    LoginComp --> AutoRefresh
    AutoRefresh --> RefreshCycle
```

**Sources:** [src/components/BotSettings/ChatGPTBotSettings.vue:26-56](), [src/components/BotSettings/BingChatBotSettings.vue:1-17](), [src/components/BotSettings/BardBotSettings.vue:1-17]()

## State Management Integration

Bot settings integrate with ChatALL's Vuex store through mutation-based updates. Each bot defines:

1. **Brand ID**: Unique identifier for the bot type
2. **Mutation Type**: Vuex mutation name for state updates
3. **Watcher Function**: Optional callback for configuration changes

```mermaid
sequenceDiagram
    participant User
    participant SettingsUI as "Settings UI Component"
    participant CommonBotSettings as "CommonBotSettings"
    participant VuexStore as "Vuex Store"
    participant BotInstance as "Bot Instance"
    
    User->>SettingsUI: Change setting value
    SettingsUI->>CommonBotSettings: Update model value
    CommonBotSettings->>VuexStore: Commit mutation (mutationType)
    VuexStore->>BotInstance: Trigger watcher function
    BotInstance->>BotInstance: setupModel() / reconfigure
    VuexStore->>CommonBotSettings: Update reactive state
    CommonBotSettings->>SettingsUI: Reflect new value
```

**Sources:** [src/components/BotSettings/CommonBotSettings.vue:134-142](), [src/components/BotSettings/OpenAIAPIBotSettings.vue:66-72]()

## Special Configuration Patterns

### Gradio App Configuration

Gradio apps require custom URL and function index configuration for connecting to Hugging Face Spaces or local Gradio instances:

- **URL**: Gradio app endpoint (e.g., `https://*.hf.space`, `http://127.0.0.1:7861`)
- **Function Index**: API endpoint identifier (typically `0`)

### MOSS Bot IPC Integration

The MOSS bot uses Electron's IPC system for secure credential handling, listening for `moss-secret` messages from the main process.

**Sources:** [src/components/BotSettings/GradioAppBotSettings.vue:16-33](), [src/components/BotSettings/MOSSBotSettings.vue:20-26]()

## Configuration Persistence

Bot configurations are persisted through the Vuex store's integration with browser storage. Settings are automatically saved when users modify them and restored when the application starts.

The persistence layer handles:
- API keys and sensitive credentials
- Model parameters and preferences
- Session-related settings
- Custom endpoint configurations

**Sources:** [src/components/BotSettings/CommonBotSettings.vue:18-21](), [src/components/BotSettings/CommonBotSettings.vue:50-53]()

---

# Page: Prompt Management

# Prompt Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prompts/index.js](src/prompts/index.js)
- [src/prompts/prompts-en.json](src/prompts/prompts-en.json)
- [src/prompts/prompts-es.json](src/prompts/prompts-es.json)
- [src/prompts/prompts-zh.json](src/prompts/prompts-zh.json)
- [src/prompts/prompts-zhtw.json](src/prompts/prompts-zhtw.json)

</details>



The Prompt Management system in ChatALL provides a way for users to save, organize, and reuse prompts when interacting with AI bots. This document outlines how to use the prompt management features, including creating, editing, searching, and applying prompts to your conversations.

## Overview

Prompt Management allows users to:
- Store frequently used prompts for quick access
- Organize prompts with pinning functionality
- Filter prompts by language
- Search through saved prompts
- Insert prompts directly into conversations

Sources: [src/components/PromptModal.vue:1-134](), [src/components/Footer/FooterBar.vue:35-43]()

## Accessing Prompt Management

You can access the Prompt Management interface in two ways:

1. **Button access**: Click the prompt management button (document icon) located in the prompt textarea in the footer bar
2. **Keyboard shortcut**: Use the keyboard shortcut `Ctrl+P` (Windows/Linux) or `Cmd+P` (macOS)

```mermaid
flowchart TD
    subgraph "User Interface"
        A["Prompt Textarea"] -->|"Click prompt button"| B["Prompt Management Modal"]
        C["Keyboard Shortcut (Ctrl/Cmd+P)"] -->|"Open"| B
    end
```

Sources: [src/components/Footer/FooterBar.vue:35-43](), [src/components/ShortcutGuide/shortcut.const.js:86-94]()

## Prompt Management Interface

The Prompt Management interface consists of:

1. **Search bar**: Filter prompts by title or content
2. **Add button**: Create new prompts
3. **Language selector**: Switch between different language prompt libraries
4. **Prompt table**: Display prompts with title, content, and action buttons
5. **Action buttons**: Pin, edit, or delete prompts

```mermaid
graph TD
    subgraph "PromptModal"
        Search["Search bar"]
        AddBtn["Add button"]
        LangSelect["Language selector"]
        PromptTable["Prompt table"]
        subgraph "Table Rows"
            Title["Title column"]
            Content["Content column"]
            Actions["Action column (Pin/Edit/Delete)"]
        end
    end

    Search --> PromptTable
    AddBtn --> |"Opens editor"| Editor
    LangSelect --> |"Filters"| PromptTable
    PromptTable --> Title
    PromptTable --> Content
    PromptTable --> Actions
    
    subgraph "Prompt Editor"
        Editor["Add/Edit prompt dialog"]
        TitleField["Title field"]
        PromptField["Prompt content field"]
        SaveBtn["Save button"]
    end
```

Sources: [src/components/PromptModal.vue:8-93](), [src/components/PromptModal.vue:96-132]()

## Prompt Types

ChatALL supports two types of prompts:

1. **System prompts**: Pre-defined prompts that come with the application
2. **User prompts**: Custom prompts created by users

### System Prompts

System prompts are organized by language and stored in JSON files. Each language has its own collection of prompts for various use cases.

Available languages:
- English (`en`)
- Simplified Chinese (`zh`) 
- Traditional Chinese (`zhtw`)
- Spanish (`es`)

Sources: [src/prompts/index.js:1-19](), [src/prompts/prompts-zh.json:1-498](), [src/prompts/prompts-en.json:1-36](), [src/prompts/prompts-zhtw.json:1-40](), [src/prompts/prompts-es.json:1-38]()

## Adding and Editing Prompts

### Creating a New Prompt

1. Click the "Add Prompt" button in the Prompt Management interface
2. Enter a title for your prompt
3. Enter the prompt content
4. Click "Done" to save

### Editing an Existing Prompt

1. Click the "Edit" button (pencil icon) next to the prompt you want to edit
2. Modify the title and/or content
3. Click "Done" to save changes

Sources: [src/components/PromptModal.vue:96-132](), [src/components/PromptModal.vue:186-232]()

## Using Prompts in Conversations

To use a prompt in your conversation:

1. Open the Prompt Management modal using the button or keyboard shortcut
2. Find the prompt you want to use by scrolling or using the search function
3. Click on the prompt title or content to select it
4. The prompt will be inserted into the current prompt textarea
5. The prompt modal will close automatically
6. Now you can send the prompt or edit it further before sending

```mermaid
sequenceDiagram
    participant User
    participant PromptModal as "Prompt Management"
    participant Textarea as "Prompt Textarea"
    participant Bots as "AI Bots"
    
    User->>PromptModal: Open prompt management
    User->>PromptModal: Select prompt
    PromptModal->>Textarea: Insert prompt text
    PromptModal-->>User: Close modal
    User->>Textarea: Edit prompt (optional)
    User->>Textarea: Send prompt
    Textarea->>Bots: Forward prompt to selected bots
    Bots-->>User: Display responses
```

Sources: [src/components/Footer/FooterBar.vue:421-426](), [src/components/PromptModal.vue:162-175]()

## Organizing Prompts

### Pinning Prompts

You can pin important prompts to keep them at the top of the list:

1. Click the star icon next to the prompt
2. Pinned prompts will display a filled star icon
3. To unpin, click the star icon again

### Searching Prompts

The search function lets you quickly find prompts:

1. Enter keywords in the search field at the top of the prompt management interface
2. The prompt list will filter in real-time to show only matching prompts
3. The search covers both prompt titles and contents

Sources: [src/components/PromptModal.vue:10-17](), [src/components/PromptModal.vue:69-74](), [src/components/PromptModal.vue:290-295]()

## Deleting Prompts

To delete a prompt:

1. Click the delete button (trash icon) next to the prompt
2. Confirm the deletion when prompted
3. The prompt will be permanently removed from your saved prompts

Note that system prompts cannot be deleted, only user-created prompts can be removed.

Sources: [src/components/PromptModal.vue:82-88](), [src/components/PromptModal.vue:239-251]()

## Data Structure

The system handles prompts with the following structure:

```
{
  "index": "unique-identifier",  // For user prompts
  "act": "Title",                // For system prompts 
  "title": "Display title",      // For user prompts
  "prompt": "Prompt content",
  "isPin": true/false,           // Pinned status (user prompts only)
  "language": "en"               // Language code (system prompts)
}
```

```mermaid
classDiagram
    class SystemPrompt {
        String act
        String prompt
    }
    
    class UserPrompt {
        String index
        String title
        String prompt
        Boolean isPin
    }
    
    class PromptManager {
        Array systemPrompts
        Array userPrompts
        String currentLanguage
        searchPrompts(query)
        addPrompt(title, prompt)
        editPrompt(index, title, prompt)
        deletePrompt(index)
        pinPrompt(index)
        usePrompt(prompt)
    }
    
    PromptManager o-- SystemPrompt : "contains"
    PromptManager o-- UserPrompt : "contains"
```

Sources: [src/components/PromptModal.vue:136-265](), [src/prompts/prompts-zh.json:2-8]()

## Integration with Chat Interface

The Prompt Management system is tightly integrated with ChatALL's main interface:

1. **Prompt button**: Located within the chat input area for quick access
2. **Shortcut support**: Keyboard shortcut for opening the prompt modal
3. **Direct insertion**: Selected prompts are inserted directly into the active chat

```mermaid
graph TD
    subgraph "ChatALL Interface"
        UI["Main UI"]
        Footer["Footer Bar"]
        Textarea["Prompt Textarea"]
        PromptBtn["Prompt Button"]
        StoreSys["State Management System"]
    end
    
    subgraph "Prompt Management System"
        PromptModal["Prompt Modal"]
        UserPrompts["User Prompts Store"]
        SystemPrompts["System Prompts"]
    end
    
    UI --> Footer
    Footer --> Textarea
    Textarea --> PromptBtn
    PromptBtn -->|"Open"| PromptModal
    
    StoreSys <-->|"Store/Retrieve"| UserPrompts
    SystemPrompts -->|"Load"| PromptModal
    UserPrompts -->|"Load"| PromptModal
    
    PromptModal -->|"Insert text"| Textarea
```

Sources: [src/components/Footer/FooterBar.vue:35-43](), [src/components/Footer/FooterBar.vue:108-114](), [src/components/Footer/FooterBar.vue:421-426]()

## Multilingual Support

The Prompt Management system supports multiple languages for system prompts:

1. The language selector in the prompt modal lets you switch between available languages
2. Each language has its own collection of pre-defined prompts
3. System prompts are automatically displayed in the selected language
4. User prompts are not affected by language selection

Sources: [src/prompts/index.js:6-17](), [src/components/PromptModal.vue:30-39](), [src/components/PromptModal.vue:266-289]()

## Keyboard Shortcuts

The Prompt Management system includes the following keyboard shortcuts:

| Action | Windows/Linux | macOS |
|--------|---------------|-------|
| Open Prompt Management | Ctrl+P | Cmd+P |

You can view all available shortcuts by pressing `Ctrl+/` or `Cmd+/` to open the shortcut guide.

Sources: [src/components/ShortcutGuide/shortcut.const.js:86-94](), [src/components/ShortcutGuide/ShortcutGuide.vue:1-129]()

## Benefits of Using Prompt Management

1. **Efficiency**: Save time by reusing complex prompts
2. **Consistency**: Maintain consistent interactions with AI bots
3. **Organization**: Manage a library of effective prompts
4. **Accessibility**: Quickly access prompts through search and pinning
5. **Multilingual Support**: Access prompts in multiple languages

## Conclusion

The Prompt Management system in ChatALL enhances productivity by allowing users to maintain a library of useful prompts. By leveraging this feature, users can save time, ensure consistency in their interactions with AI bots, and organize their workflow more efficiently.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [vue.config.js](vue.config.js)

</details>



This document provides an overview of ChatALL's development process, build system, and key architectural considerations for contributors. It covers the essential information developers need to understand before working on ChatALL, including the development environment, build pipeline, and project structure.

For specific information about building and releasing the application, see [Building and Releasing](#5.1). For guidance on implementing new bot integrations, see [Adding New Bots](#5.2). For details about the application update mechanism, see [Application Updates](#5.3). For contribution guidelines and workflows, see [Contributing](#5.4).

## Development Environment Overview

ChatALL is built using Electron with Vue.js as the frontend framework. The application uses a hybrid architecture where the main process handles system-level operations while the renderer process manages the user interface and bot interactions.

### Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Desktop Framework | Electron | Cross-platform desktop application |
| Frontend Framework | Vue.js 3 | Reactive user interface |
| UI Library | Vuetify | Material Design components |
| State Management | Vuex | Centralized application state |
| Build Tool | Vue CLI | Development and build tooling |
| Package Manager | npm | Dependency management |

The development setup requires Node.js 20.x and Python 3.11 for building native dependencies. The build configuration is defined in `vue.config.js` which configures both Vue CLI and electron-builder settings.

**Sources:** [vue.config.js:1-50](), [.github/workflows/release.yml:16-18](), [.github/workflows/release.yml:74-76]()

## Build System Architecture

The build system uses electron-builder to create platform-specific packages and Vue CLI to compile the frontend application. The configuration supports multiple target platforms with specific optimizations for each.

### Build Configuration Flow

```mermaid
graph TD
    subgraph "Build Configuration"
        VueConfig["vue.config.js"]
        ElectronBuilder["electronBuilder options"]
        BuilderOptions["builderOptions"]
    end
    
    subgraph "Platform Targets"
        MacTarget["mac: { target: default, notarize: true }"]
        WinTarget["win: { target: nsis, arch: x64 }"]
        LinuxTarget["linux: { target: [AppImage, deb] }"]
    end
    
    subgraph "Build Artifacts"
        MacArtifact["ChatALL-version-mac-arch.dmg"]
        WinArtifact["ChatALL-version-win-x64.exe"]
        LinuxArtifact["ChatALL-version-linux.AppImage"]
        DebArtifact["ChatALL-version-linux.deb"]
    end
    
    VueConfig --> ElectronBuilder
    ElectronBuilder --> BuilderOptions
    BuilderOptions --> MacTarget
    BuilderOptions --> WinTarget
    BuilderOptions --> LinuxTarget
    
    MacTarget --> MacArtifact
    WinTarget --> WinArtifact
    LinuxTarget --> LinuxArtifact
    LinuxTarget --> DebArtifact
```

The build system includes several key configurations:
- **App Identity**: `appId: "ai.chatall"` and `productName: "ChatALL"`
- **Artifact Naming**: `"${productName}-${version}-${os}-${arch}.${ext}"`
- **Compression**: `compression: "maximum"` for smaller package sizes
- **Custom File Protocol**: `customFileProtocol: "./"` to resolve asset loading issues

**Sources:** [vue.config.js:6-50]()

## CI/CD Pipeline Architecture

The continuous integration and deployment system uses GitHub Actions to automate building and releasing across all supported platforms. The pipeline is triggered by version tags and runs parallel builds for each platform.

### Release Pipeline Flow

```mermaid
graph TB
    subgraph "Trigger"
        TagPush["git push tag v*.*.*"]
    end
    
    subgraph "Parallel Builds"
        MacOSJob["build-and-release-macos"]
        UbuntuJob["build-and-release-ubuntu"] 
        WindowsJob["build-and-release-windows"]
    end
    
    subgraph "Build Steps"
        Checkout["actions/checkout@v2"]
        NodeSetup["actions/setup-node@v3 (Node 20.x)"]
        PythonSetup["actions/setup-python@v4 (Python 3.11)"]
        NpmInstall["npm install"]
        BuildRelease["npm run release-{platform}"]
    end
    
    subgraph "Platform-Specific"
        MacSigning["CSC_LINK + CSC_KEY_PASSWORD"]
        MacNotarize["APPLE_ID + APPLE_APP_SPECIFIC_PASSWORD"]
        AllPlatforms["GH_TOKEN for release"]
    end
    
    subgraph "Outputs"
        GitHubRelease["GitHub Release"]
        Artifacts["Platform-specific packages"]
    end
    
    TagPush --> MacOSJob
    TagPush --> UbuntuJob
    TagPush --> WindowsJob
    
    MacOSJob --> Checkout
    UbuntuJob --> Checkout
    WindowsJob --> Checkout
    
    Checkout --> NodeSetup
    NodeSetup --> PythonSetup
    PythonSetup --> NpmInstall
    NpmInstall --> BuildRelease
    
    BuildRelease --> MacSigning
    BuildRelease --> MacNotarize
    BuildRelease --> AllPlatforms
    
    MacSigning --> GitHubRelease
    MacNotarize --> GitHubRelease
    AllPlatforms --> GitHubRelease
    
    GitHubRelease --> Artifacts
```

Each platform job includes:
- **Environment Setup**: Node.js 20.x and Python 3.11 installation
- **Dependency Installation**: `npm install` for all project dependencies
- **Platform-Specific Building**: Using dedicated npm scripts for each platform
- **Code Signing**: macOS builds include certificate signing and notarization
- **Release Publishing**: Automated upload to GitHub Releases

**Sources:** [.github/workflows/release.yml:1-86]()

## Development Workflow

### Local Development Setup

The development environment requires specific Node.js and Python versions to ensure compatibility with native dependencies. The build system automatically handles the compilation of both the Vue.js frontend and Electron main process.

### Development vs Production Builds

| Aspect | Development | Production |
|--------|-------------|------------|
| File Protocol | Standard web protocols | Custom file protocol (`./`) |
| Asset Loading | Hot reload enabled | Optimized bundling |
| Debugging | Vue DevTools enabled | DevTools disabled |
| Performance | Development optimizations | Maximum compression |

The `customFileProtocol: "./"` configuration in `vue.config.js` resolves asset loading issues specific to Electron production builds where CSS resources with `app://` URLs fail to load.

**Sources:** [vue.config.js:42-47]()

## Documentation Deployment

A separate CI/CD pipeline handles documentation deployment to GitHub Pages. This pipeline builds the project documentation and deploys it automatically when changes are pushed to the main branch.

### Documentation Pipeline

```mermaid
graph LR
    subgraph "Documentation Deploy"
        MainPush["Push to main branch"]
        BuildStep["npm run build"]
        DeployStep["github-pages-deploy-action"]
        GitHubPages["GitHub Pages (gh-pages branch)"]
    end
    
    MainPush --> BuildStep
    BuildStep --> DeployStep
    DeployStep --> GitHubPages
```

The documentation build uses the same Node.js 20 environment and deploys the `dist` folder contents to the `gh-pages` branch for GitHub Pages hosting.

**Sources:** [.github/workflows/deploy.yml:1-32]()

## Architecture Considerations for Developers

### Build System Integration Points

When working on ChatALL, developers should understand these key integration points:

1. **Electron Builder Configuration**: Platform-specific settings in `vue.config.js`
2. **Asset Management**: Icon files and build resources in `src/assets`
3. **Cross-Platform Compatibility**: Different target architectures and package formats
4. **Code Signing**: Certificate management for macOS and Windows distributions

### Development Environment Requirements

The build system dependencies include:
- **Node.js 20.x**: Required for modern JavaScript features and Vue 3 compatibility
- **Python 3.11**: Needed for native module compilation (particularly for bot integrations)
- **Platform-specific tools**: Xcode Command Line Tools (macOS), Visual Studio Build Tools (Windows)

Understanding these requirements is essential for successful local development and debugging build issues.

**Sources:** [vue.config.js:1-50](), [.github/workflows/release.yml:16-24](), [.github/workflows/release.yml:48-53](), [.github/workflows/release.yml:70-77]()

---

# Page: Building and Releasing

# Building and Releasing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [vue.config.js](vue.config.js)

</details>



This document covers the build system, release process, and CI/CD pipeline for ChatALL. It explains how the application is compiled from source code into distributable packages for Windows, macOS, and Linux platforms, as well as the automated deployment processes.

For information about adding new features or bots, see [Adding New Bots](#5.2). For application update mechanisms, see [Application Updates](#5.3).

## Build System Overview

ChatALL uses a Vue.js + Electron architecture with `vue-cli-plugin-electron-builder` as the primary build tool. The build system generates native desktop applications for multiple platforms from a single codebase.

### Build Architecture

```mermaid
graph TD
    subgraph "Source Code"
        VUE_SRC["Vue.js Components"]
        ELECTRON_MAIN["background.js"]
        ASSETS["src/assets"]
        CONFIG["vue.config.js"]
    end
    
    subgraph "Build Tools"
        VUE_CLI["@vue/cli-service"]
        ELECTRON_BUILDER["vue-cli-plugin-electron-builder"]
        BUILDER_CONFIG["electron-builder"]
    end
    
    subgraph "Build Outputs"
        MACOS_APP["ChatALL.app"]
        MACOS_DMG["ChatALL-x.x.x-mac-x64.dmg"]
        WIN_EXE["ChatALL-x.x.x-win-x64.exe"]
        LINUX_APPIMAGE["ChatALL-x.x.x-linux-x64.AppImage"]
        LINUX_DEB["ChatALL-x.x.x-linux-x64.deb"]
    end
    
    VUE_SRC --> VUE_CLI
    ELECTRON_MAIN --> VUE_CLI
    ASSETS --> VUE_CLI
    CONFIG --> ELECTRON_BUILDER
    
    VUE_CLI --> ELECTRON_BUILDER
    ELECTRON_BUILDER --> BUILDER_CONFIG
    
    BUILDER_CONFIG --> MACOS_APP
    BUILDER_CONFIG --> MACOS_DMG
    BUILDER_CONFIG --> WIN_EXE
    BUILDER_CONFIG --> LINUX_APPIMAGE
    BUILDER_CONFIG --> LINUX_DEB
```

Sources: [vue.config.js:1-50]()

## Local Development Builds

### Build Configuration

The main build configuration is defined in `vue.config.js` using the `electronBuilder.builderOptions` section. Key configuration elements include:

| Property | Value | Purpose |
|----------|-------|---------|
| `appId` | `"ai.chatall"` | Application identifier |
| `productName` | `"ChatALL"` | Display name for the application |
| `artifactName` | `"${productName}-${version}-${os}-${arch}.${ext}"` | Output file naming pattern |
| `compression` | `"maximum"` | Archive compression level |

### Platform-Specific Configurations

```mermaid
graph LR
    subgraph "macOS Configuration"
        MAC_CATEGORY["category: public.app-category.utilities"]
        MAC_ICON["icon: src/assets/icon.icns"]
        MAC_HARDENED["hardenedRuntime: true"]
        MAC_NOTARIZE["notarize.teamId: M4934264PN"]
    end
    
    subgraph "Windows Configuration"
        WIN_TARGET["target: nsis"]
        WIN_ARCH["arch: x64"]
        WIN_ICON["icon: src/assets/icon.ico"]
        WIN_ONECLICK["oneClick: false"]
        WIN_INSTALLDIR["allowToChangeInstallationDirectory: true"]
    end
    
    subgraph "Linux Configuration"
        LINUX_APPIMAGE["target: AppImage"]
        LINUX_DEB["target: deb"]
    end
```

Sources: [vue.config.js:16-40]()

### Custom File Protocol

The configuration includes a workaround for asset loading issues in production builds:

```javascript
customFileProtocol: "./"
```

This addresses URL resolution problems where resources defined in CSS files cannot be loaded when URLs start with `app://`. 

Sources: [vue.config.js:43-47]()

## Release Process

### Automated Release Pipeline

The release process is fully automated through GitHub Actions and is triggered when a git tag matching the pattern `v*.*.*` is pushed to the repository.

```mermaid
graph TD
    subgraph "Release Trigger"
        TAG_PUSH["git tag v*.*.*"]
        WORKFLOW_START[".github/workflows/release.yml"]
    end
    
    subgraph "Parallel Build Jobs"
        MACOS_JOB["build-and-release-macos"]
        UBUNTU_JOB["build-and-release-ubuntu"]  
        WINDOWS_JOB["build-and-release-windows"]
    end
    
    subgraph "Build Environment"
        NODE_20["Node.js 20.x"]
        PYTHON_311["Python 3.11"]
        NPM_INSTALL["npm install"]
    end
    
    subgraph "Platform Outputs"
        MACOS_RELEASE["npm run release-macos"]
        LINUX_RELEASE["npm run release-linux"]
        WINDOWS_RELEASE["npm run release-windows"]
    end
    
    TAG_PUSH --> WORKFLOW_START
    WORKFLOW_START --> MACOS_JOB
    WORKFLOW_START --> UBUNTU_JOB
    WORKFLOW_START --> WINDOWS_JOB
    
    MACOS_JOB --> NODE_20
    UBUNTU_JOB --> NODE_20
    WINDOWS_JOB --> NODE_20
    
    NODE_20 --> PYTHON_311
    PYTHON_311 --> NPM_INSTALL
    
    NPM_INSTALL --> MACOS_RELEASE
    NPM_INSTALL --> LINUX_RELEASE
    NPM_INSTALL --> WINDOWS_RELEASE
```

Sources: [.github/workflows/release.yml:1-86]()

### macOS Build and Notarization

The macOS build process includes code signing and notarization:

| Environment Variable | Purpose |
|---------------------|---------|
| `CSC_LINK` | Certificate for code signing |
| `CSC_KEY_PASSWORD` | Certificate password |
| `APPLE_ID` | Apple ID for notarization |
| `APPLE_APP_SPECIFIC_PASSWORD` | App-specific password |

The build runs on `macos-latest` and executes `npm run release-macos`.

Sources: [.github/workflows/release.yml:9-37]()

### Windows Build Process

The Windows build uses the following configuration:
- Runs on `windows-latest`
- Generates NSIS installer targeting x64 architecture
- Uses `npm run release-windows` command
- Requires `GH_TOKEN` for GitHub release creation

Sources: [.github/workflows/release.yml:63-85]()

### Linux Build Process

The Linux build process:
- Runs on `ubuntu-latest`  
- Generates both AppImage and Debian packages
- Uses `npm run release-linux` command
- Requires only `GH_TOKEN` (no additional signing)

Sources: [.github/workflows/release.yml:39-61]()

## Documentation Deployment

### GitHub Pages Deployment

A separate workflow handles documentation deployment to GitHub Pages:

```mermaid
graph LR
    subgraph "Deployment Trigger"
        MAIN_PUSH["Push to main branch"]
        DEPLOY_WORKFLOW[".github/workflows/deploy.yml"]
    end
    
    subgraph "Build Process"
        NODE_SETUP["Node.js 20"]
        NPM_CI["npm ci"]
        NPM_BUILD["npm run build"]
    end
    
    subgraph "Deployment"
        DIST_FOLDER["dist folder"]
        GH_PAGES["gh-pages branch"]
        PAGES_ACTION["JamesIves/github-pages-deploy-action@v4"]
    end
    
    MAIN_PUSH --> DEPLOY_WORKFLOW
    DEPLOY_WORKFLOW --> NODE_SETUP
    NODE_SETUP --> NPM_CI
    NPM_CI --> NPM_BUILD
    NPM_BUILD --> DIST_FOLDER
    DIST_FOLDER --> PAGES_ACTION
    PAGES_ACTION --> GH_PAGES
```

Sources: [.github/workflows/deploy.yml:1-32]()

### Build Commands

The deployment uses standard Vue.js build commands:
- `npm ci` for clean dependency installation
- `npm run build` for production build generation
- Deploys the `dist` folder to the `gh-pages` branch

Sources: [.github/workflows/deploy.yml:22-31]()

## Build Asset Management

### Icon Resources

The build system uses platform-specific icon formats:
- macOS: `src/assets/icon.icns`  
- Windows: `src/assets/icon.ico`
- Build resources directory: `src/assets`

### Artifact Naming

All build artifacts follow the naming pattern defined in `artifactName`:
```
${productName}-${version}-${os}-${arch}.${ext}
```

This generates files like:
- `ChatALL-1.0.0-mac-x64.dmg`
- `ChatALL-1.0.0-win-x64.exe`
- `ChatALL-1.0.0-linux-x64.AppImage`

Sources: [vue.config.js:11-11](), [vue.config.js:13-13](), [vue.config.js:19-19](), [vue.config.js:32-32]()

---

# Page: Adding New Bots

# Adding New Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bots/Bot.js](src/bots/Bot.js)
- [src/bots/SparkBot.js](src/bots/SparkBot.js)

</details>



This document provides a comprehensive guide for developers to add new AI bot integrations to ChatALL. It covers the implementation steps, required methods, and configuration needed to extend the bot system with new AI services.

For information about the bot system architecture and base classes, see [Bot Base Classes](#3.1). For details about existing bot implementations, see sections [3.2](#3.2) through [3.7](#3.7).

## Overview of Bot Integration

ChatALL uses an object-oriented approach where each bot integration extends the base `Bot` class and implements specific methods for authentication, prompt handling, and response streaming. New bots are automatically discovered and registered through the module system.

### Bot Integration Flow

```mermaid
flowchart TD
    A["Create New Bot Class"] --> B["Extend Bot Base Class"]
    B --> C["Set Static Properties"]
    C --> D["Implement Core Methods"]
    D --> E["Add Logo and Assets"]
    E --> F["Configure Internationalization"]
    F --> G["Register in Module System"]
    G --> H["Test Integration"]
    
    D --> D1["_checkAvailability()"]
    D --> D2["_sendPrompt()"]
    D --> D3["createChatContext() (optional)"]
```

Sources: [src/bots/Bot.js:1-307](), [src/bots/SparkBot.js:1-131]()

## Step-by-Step Implementation

### 1. Create the Bot Class File

Create a new file in the `src/bots/` directory following the naming convention `{ServiceName}Bot.js`. The class should extend the base `Bot` class and implement the required interface.

### 2. Configure Static Properties

Set the essential static properties that define the bot's identity and behavior:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `_brandId` | string | Yes | Unique identifier for i18n keys |
| `_className` | string | Yes | Exact class name for registration |
| `_logoFilename` | string | Yes | Logo file in `public/bots/` directory |
| `_loginUrl` | string | Yes | URL for user authentication |
| `_model` | string | No | Model identifier for display |
| `_isDarkLogo` | boolean | No | Logo color theme preference |
| `_userAgent` | string | No | Custom user agent string |
| `_lock` | AsyncLock | No | Rate limiting lock instance |
| `_settingsComponent` | string | No | Vue settings component filename |
| `_outputFormat` | string | No | "markdown" or "html" output format |

```javascript
export default class ExampleBot extends Bot {
  static _brandId = "example";
  static _className = "ExampleBot";
  static _logoFilename = "example-logo.png";
  static _loginUrl = "https://example.com/login";
  static _lock = new AsyncLock();
}
```

Sources: [src/bots/Bot.js:9-18](), [src/bots/SparkBot.js:9-13]()

### 3. Implement Core Methods

#### Authentication Check Method

Implement `_checkAvailability()` to verify the bot's authentication status and readiness:

```mermaid
flowchart LR
    A["_checkAvailability()"] --> B["Check Login Status"]
    B --> C{"Authenticated?"}
    C -->|Yes| D["Return true"]
    C -->|No| E["Return false"]
    
    B --> B1["API Key Valid"]
    B --> B2["Session Active"]
    B --> B3["Service Available"]
```

The method should return `true` if the bot is ready to handle prompts, `false` otherwise.

Sources: [src/bots/Bot.js:231-233](), [src/bots/SparkBot.js:19-30]()

#### Prompt Handling Method

Implement `_sendPrompt(prompt, onUpdateResponse, callbackParam)` to handle user prompts and stream responses:

```mermaid
sequenceDiagram
    participant UI as "Chat Interface"
    participant Bot as "Custom Bot"
    participant API as "External AI Service"
    
    UI->>Bot: _sendPrompt(prompt, callback, param)
    Bot->>API: Send HTTP/WebSocket Request
    
    loop Streaming Response
        API-->>Bot: Partial Response
        Bot->>UI: onUpdateResponse(param, {content, done: false})
    end
    
    API-->>Bot: Final Response
    Bot->>UI: onUpdateResponse(param, {content, done: true})
```

The callback function `onUpdateResponse` expects:
- `callbackParam`: Pass-through parameter from the original call
- Response object: `{content: string, done: boolean}`

Sources: [src/bots/Bot.js:167-169](), [src/bots/SparkBot.js:64-129]()

#### Chat Context Method (Optional)

For bots supporting conversation history, implement `createChatContext()` to manage chat sessions:

```javascript
async createChatContext() {
  // Create new conversation/thread with the AI service
  // Return context object (conversation ID, thread reference, etc.)
  return chatContextObject;
}
```

Sources: [src/bots/Bot.js:245-247](), [src/bots/SparkBot.js:32-44]()

### 4. Bot Class Hierarchy

```mermaid
classDiagram
    class Bot {
        <<abstract>>
        +static _brandId: string
        +static _className: string
        +static _logoFilename: string
        +static _loginUrl: string
        +getBrandName() string
        +getFullname() string
        +sendPrompt() Promise
        +_checkAvailability()* boolean
        +_sendPrompt()* Promise
        +createChatContext() any
    }
    
    class ExampleBot {
        +static _brandId = "example"
        +static _className = "ExampleBot"
        +_checkAvailability() boolean
        +_sendPrompt() Promise
        +createChatContext() string
    }
    
    class SparkBot {
        +static _brandId = "spark"
        +static _className = "SparkBot"
        +_checkAvailability() boolean
        +_sendPrompt() Promise
        +createChatContext() string
        +getGtToken() Promise
    }
    
    Bot <|-- ExampleBot
    Bot <|-- SparkBot
```

Sources: [src/bots/Bot.js:5-307](), [src/bots/SparkBot.js:8-131]()

## Configuration and Assets

### Logo and Visual Assets

1. Add the bot logo to `public/bots/` directory
2. Use standard formats: PNG, SVG, or JPG
3. Recommended size: 32x32 or 64x64 pixels
4. Set `_isDarkLogo` appropriately for theme compatibility

### Internationalization Setup

Add translation keys to the i18n locale files following the pattern:

```json
{
  "example": {
    "name": "Example AI",
    "model-name": "Example Model"
  }
}
```

The `_brandId` property maps to the i18n key namespace for bot names and model identifiers.

Sources: [src/bots/Bot.js:37-44]()

### Settings Component (Optional)

Create a Vue component for bot-specific settings in `src/components/BotSettings/`:

```javascript
// In bot class
static _settingsComponent = "ExampleBotSettings.vue";

// Or use automatic naming: {ClassName}Settings.vue
// ExampleBotSettings.vue will be loaded automatically
```

Sources: [src/bots/Bot.js:76-95]()

## Error Handling and Best Practices

### Error Management

Implement proper error handling in `_sendPrompt()`:

```javascript
try {
  // API call logic
} catch (error) {
  if (error.status === 401) {
    throw new LoginError("Authentication required");
  }
  throw error;
}
```

### Rate Limiting

For services requiring rate limiting, use `AsyncLock`:

```javascript
static _lock = new AsyncLock();

// The base class automatically uses this lock in sendPrompt()
```

### Response Streaming

For optimal user experience, stream responses incrementally:

```javascript
let content = "";
// On each chunk received
content += newChunk;
onUpdateResponse(callbackParam, { content, done: false });

// On completion
onUpdateResponse(callbackParam, { content, done: true });
```

Sources: [src/bots/Bot.js:124-156](), [src/bots/Bot.js:172-218](), [src/bots/SparkBot.js:88-114]()

## Testing and Registration

### Module Registration

Bot classes are automatically discovered through the ES6 module system. Ensure your bot class is properly exported as the default export:

```javascript
export default class ExampleBot extends Bot {
  // Implementation
}
```

### Testing Checklist

1. **Authentication**: Verify `_checkAvailability()` correctly detects login status
2. **Prompt Handling**: Test `_sendPrompt()` with various input types
3. **Response Streaming**: Ensure incremental updates work properly
4. **Error Handling**: Test error scenarios and recovery
5. **UI Integration**: Verify logo, name, and settings display correctly
6. **Internationalization**: Test with different language settings

Sources: [src/bots/Bot.js:24-26](), [src/bots/SparkBot.js:15-17]()

---

# Page: Application Updates

# Application Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Notification/UpdateNotificationModal.vue](src/components/Notification/UpdateNotificationModal.vue)
- [src/update.js](src/update.js)

</details>



This document explains the update detection, notification, and update management system in ChatALL. It covers how the application checks for new versions, notifies users of available updates, and how users can interact with update notifications.

## Overview

ChatALL implements an automatic update checking system that uses both Electron's built-in update mechanism and a GitHub API fallback. The system periodically checks for new releases, compares version numbers, and notifies users when updates are available.

**Update System Components:**

- Automatic update detection via `update-electron-app`
- GitHub API fallback mechanism
- Version comparison
- Update notification UI
- User preference tracking for skipped versions

Sources: [src/update.js](), [src/background.js:469](), [package.json:58]()

## Update Detection Flow

### Update Detection Mechanism

ChatALL uses the `update-electron-app` package to check for updates. This is initialized when the application starts. If the primary update mechanism fails, the application falls back to directly querying the GitHub API to check for the latest release.

**Update Initialization**

When the Electron app is ready, the main process initializes the update system:

```mermaid
flowchart TD
    subgraph "Main Process"
        appReady["app.on('ready')"] --> createWindow["createWindow()"]
        createWindow --> updateApp["updateApp(mainWindow)"]
        updateApp --> setupAutoUpdater["autoUpdater.on('error', getLatestVersionFromGithub)"]
        setupAutoUpdater --> initUpdater["update-electron-app()"]
    end
    
    subgraph "Update Checks"
        initUpdater -- "Primary update mechanism" --> electronjsServer["Electronjs update server"]
        setupAutoUpdater -- "Error fallback" --> getLatestVersionFromGithub["getLatestVersionFromGithub()"]
        getLatestVersionFromGithub --> githubAPI["GitHub API\n/repos/ai-shifu/ChatALL/releases/latest"]
        githubAPI --> saveLatestVersion["saveLatestVersion(data)"]
    end
    
    saveLatestVersion --> storeVersions["Store versions in localStorage"]
    storeVersions --> sendEvent["Send 'version-saved' event\nto renderer process"]
```

Sources: [src/update.js:45-49](), [src/background.js:469]()

### Version Storage

When new version information is retrieved, it's stored in the browser's localStorage with the key `chatall-versions`. This contains:

- `current`: The current installed version
- `latest`: The latest available version
- `skip`: The version the user has chosen to skip (if any)

Sources: [src/update.js:10-22](), [src/components/Notification/UpdateNotificationModal.vue:41-53]()

## Update Notification System

### Update Check Process

The update check and notification process involves communication between the main Electron process and the renderer process:

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant Renderer as "Renderer Process"
    participant GitHub as "GitHub API"
    participant Storage as "localStorage"
    
    Main->>Main: Initialize updateApp()
    Main->>Main: Setup error listener
    Main->>GitHub: Try update-electron-app
    Note over Main,GitHub: If primary update fails
    Main->>GitHub: Request latest release info
    GitHub-->>Main: Return release data
    Main->>Main: Extract version from data
    Main->>Renderer: Execute script to save versions
    Renderer->>Storage: Save current & latest versions
    Main->>Renderer: Send 'version-saved' event
    Renderer->>Renderer: checkVersion()
    Renderer->>Storage: Get stored versions
    Renderer->>Renderer: Compare versions
    Note over Renderer: If update available and not skipped
    Renderer->>Renderer: Show update notification
```

Sources: [src/update.js](), [src/components/Notification/UpdateNotificationModal.vue:37-53]()

### Version Comparison

When version information is saved, the renderer process compares the latest version with the current version using the `compare-versions` library. If the latest version is newer than the current version, and the user hasn't chosen to skip this version, an update notification is shown.

```javascript
// Simplified version of the comparison logic
if (compare(versions.latest, versions.current, ">")) {
  if (!versions?.skip || compare(versions.latest, versions.skip, ">")) {
    // Show notification
  }
}
```

Sources: [src/components/Notification/UpdateNotificationModal.vue:41-53]()

## User Interaction with Updates

### Update Notification UI

The update notification is displayed as a snackbar at the bottom of the application. It provides the user with information about the current and latest versions, and offers several actions:

```mermaid
graph TD
    subgraph "UpdateNotificationModal Component"
        checkVersion["checkVersion()"] --> compareVersions["Compare versions"]
        compareVersions --> shouldShow{{"Show notification?"}}
        shouldShow -- "Yes" --> showSnackbar["Show snackbar notification"]
        shouldShow -- "No" --> end["End"]
        
        showSnackbar --> userAction{{"User action"}}
        userAction -- "Download" --> openReleasePage["openReleasePage()\nOpen GitHub releases in browser"]
        userAction -- "Skip this version" --> skipVersion["skip()\nMark version as skipped"]
        userAction -- "Close" --> closeNotification["Close notification"]
        
        skipVersion --> saveSkipPreference["Save skip preference\nto localStorage"]
    end
```

Sources: [src/components/Notification/UpdateNotificationModal.vue]()

### User Options

When notified of an update, users have three options:

1. **Download from GitHub**: Opens the latest release page in the default browser
2. **Skip this version**: Marks the current latest version as skipped, so the notification won't appear again for this version
3. **Close**: Dismisses the notification but will show again the next time the app starts

Sources: [src/components/Notification/UpdateNotificationModal.vue:22-27](), [src/components/Notification/UpdateNotificationModal.vue:55-64]()

## Technical Implementation

### GitHub API Integration

If the primary update mechanism fails, ChatALL falls back to directly querying the GitHub API:

```javascript
const request = net.request({
  method: "GET",
  protocol: "https:",
  hostname: "api.github.com",
  path: "/repos/ai-shifu/ChatALL/releases/latest",
});
```

The response provides information about the latest release, including the tag name which contains the version number.

Sources: [src/update.js:31-43]()

### Version Management

Version information is stored in localStorage under the key `chatall-versions`. This object contains:

| Property | Description |
|----------|-------------|
| current  | The currently installed version of ChatALL |
| latest   | The latest available version detected by the update system |
| skip     | The version the user has chosen to skip (if any) |

The application compares these values to determine if an update notification should be shown.

Sources: [src/components/Notification/UpdateNotificationModal.vue:41-53](), [src/components/Notification/UpdateNotificationModal.vue:55-59]()

### Integration with Electron

The update system is integrated into the Electron application lifecycle:

1. When the app starts, the update system is initialized
2. The application first tries to use Electron's built-in update mechanism
3. If that fails, it falls back to the GitHub API
4. Version information is saved to localStorage
5. The renderer process is notified via IPC
6. The update notification is shown if needed

This integration ensures updates are checked at the appropriate time without disrupting the user experience.

Sources: [src/background.js:469](), [src/update.js]()

## Component Architecture

The application update system consists of the following key components:

```mermaid
classDiagram
    class updateApp {
        +Function updateApp(mainWindow)
        -Function saveLatestVersion(data)
        -Function getLatestVersionFromGithub()
    }
    
    class UpdateNotificationModal {
        +Boolean snackbar
        +Object versions
        +Function checkVersion()
        +Function skip()
        +Function openReleasePage()
    }
    
    class update_electron_app {
        +Function updateElectronApp()
    }
    
    class compare_versions {
        +Function compare(version1, version2, operator)
    }
    
    updateApp --> update_electron_app: uses
    updateApp ..> UpdateNotificationModal: sends events to
    UpdateNotificationModal --> compare_versions: uses
```

Sources: [src/update.js](), [src/components/Notification/UpdateNotificationModal.vue](), [package.json:58]()

## Update Lifecycle

The complete update lifecycle in ChatALL is as follows:

```mermaid
stateDiagram-v2
    [*] --> AppLaunch: Application starts
    AppLaunch --> InitializeUpdate: Call updateApp(mainWindow)
    InitializeUpdate --> PrimaryUpdateCheck: Use update-electron-app
    
    PrimaryUpdateCheck --> UpdateAvailable: Success
    PrimaryUpdateCheck --> FallbackCheck: Error
    
    FallbackCheck --> GitHubAPIRequest: Query GitHub API
    GitHubAPIRequest --> ProcessAPIResponse: Parse response
    ProcessAPIResponse --> SaveVersionInfo: Store version info
    
    SaveVersionInfo --> SendNotificationEvent: Emit 'version-saved'
    SendNotificationEvent --> CompareVersions: In renderer process
    
    CompareVersions --> ShowNotification: Update available & not skipped
    CompareVersions --> NoNotification: No update or skipped
    
    ShowNotification --> UserAction
    
    UserAction --> OpenGitHub: Download from GitHub
    UserAction --> SkipVersion: Skip this version
    UserAction --> CloseNotification: Close
    
    OpenGitHub --> [*]
    SkipVersion --> StoreSkipPreference
    StoreSkipPreference --> [*]
    CloseNotification --> [*]
    NoNotification --> [*]
```

Sources: [src/update.js](), [src/components/Notification/UpdateNotificationModal.vue](), [src/background.js:469]()

## Conclusion

The application update system in ChatALL provides a robust mechanism for detecting, notifying, and managing updates. By using both Electron's built-in update mechanism and a GitHub API fallback, it ensures users are informed about new versions even when the primary update mechanism fails. The system respects user preferences by allowing them to skip specific versions and provides easy access to download updates directly from GitHub.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)

</details>



This document provides guidelines and workflows for contributing to the ChatALL project, including issue reporting, code contributions, testing requirements, and integration with the development pipeline. For information about building and releasing the application, see [Building and Releasing](#5.1). For guidance on implementing new bot integrations specifically, see [Adding New Bots](#5.2).

## Development Workflow Overview

ChatALL follows a standard GitHub-based development workflow with structured issue templates, pull request reviews, and automated CI/CD integration. The project welcomes contributions ranging from bug reports and feature requests to code implementations and documentation improvements.

### Contribution Flow Diagram

```mermaid
flowchart TD
    IDEA["Contributor Idea"]
    ISSUE_SEARCH["Search Existing Issues"]
    CREATE_ISSUE["Create New Issue"]
    DISCUSS["Community Discussion"]
    FORK["Fork Repository"]
    BRANCH["Create Feature Branch"]
    DEVELOP["Implement Changes"]
    TEST["Local Testing"]
    PR["Create Pull Request"]
    REVIEW["Code Review"]
    CI["CI/CD Pipeline"]
    MERGE["Merge to Main"]
    RELEASE["Release Process"]
    
    IDEA --> ISSUE_SEARCH
    ISSUE_SEARCH --> CREATE_ISSUE
    CREATE_ISSUE --> DISCUSS
    DISCUSS --> FORK
    FORK --> BRANCH
    BRANCH --> DEVELOP
    DEVELOP --> TEST
    TEST --> PR
    PR --> REVIEW
    PR --> CI
    REVIEW --> MERGE
    CI --> MERGE
    MERGE --> RELEASE
```

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:1-42]()

## Issue Reporting and Feature Requests

The project uses structured GitHub issue templates to standardize bug reports and feature requests. These templates ensure consistent information collection and facilitate efficient triage and resolution.

### Issue Template Structure

| Template Type | File Location | Purpose |
|---------------|---------------|---------|
| Feature Request | `.github/ISSUE_TEMPLATE/feature_request.yml` | Structured feature proposals |
| Bug Report | `.github/ISSUE_TEMPLATE/` (inferred) | Standardized bug reporting |

### Feature Request Process

The feature request template includes the following required and optional sections:

```mermaid
flowchart LR
    PROBLEM["Problem Description"]
    SOLUTION["Proposed Solution"]
    ALTERNATIVES["Alternative Approaches"]
    CONTEXT["Additional Context"]
    
    PROBLEM --> SOLUTION
    SOLUTION --> ALTERNATIVES
    ALTERNATIVES --> CONTEXT
    
    subgraph "Required Fields"
        PROBLEM
        SOLUTION
    end
    
    subgraph "Optional Fields"
        ALTERNATIVES
        CONTEXT
    end
```

**Required Information:**
- Problem statement with clear context ([.github/ISSUE_TEMPLATE/feature_request.yml:7-14]())
- Detailed solution description ([.github/ISSUE_TEMPLATE/feature_request.yml:16-23]())

**Optional Information:**
- Alternative solutions considered ([.github/ISSUE_TEMPLATE/feature_request.yml:25-32]())
- Additional context and screenshots ([.github/ISSUE_TEMPLATE/feature_request.yml:34-41]())

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:1-42]()

## Code Contribution Guidelines

### Repository Structure for Contributors

Understanding the codebase structure is essential for effective contributions:

```mermaid
graph TD
    ROOT["Repository Root"]
    SRC["src/ - Vue.js Application"]
    PUBLIC["public/ - Static Assets"]
    BOTS["src/bots/ - Bot Implementations"]
    COMPONENTS["src/components/ - Vue Components"]
    STORES["src/store/ - Vuex State Management"]
    I18N["src/i18n/ - Internationalization"]
    ELECTRON["src/background.js - Electron Main Process"]
    BUILD[".github/workflows/ - CI/CD Configuration"]
    CONFIG["vue.config.js - Build Configuration"]
    
    ROOT --> SRC
    ROOT --> PUBLIC
    ROOT --> BUILD
    ROOT --> CONFIG
    
    SRC --> BOTS
    SRC --> COMPONENTS
    SRC --> STORES
    SRC --> I18N
    SRC --> ELECTRON
```

### Development Environment Setup

Contributors must establish a complete development environment that includes:

1. **Node.js Environment**: Compatible version for Electron and Vue.js development
2. **Dependencies Installation**: All npm packages required for building and testing
3. **Bot Configuration**: API keys and settings for testing bot integrations
4. **Build Tools**: Electron Builder and Vue CLI for packaging

### Code Standards and Requirements

All code contributions must adhere to established patterns within the codebase:

**Bot Implementation Standards:**
- Extend appropriate base classes (`Bot`, `LangChainBot`, etc.)
- Implement required methods for message handling and configuration
- Follow naming conventions for consistency with existing bots

**Vue.js Component Standards:**
- Use composition API patterns where established
- Maintain reactive data binding principles
- Implement proper internationalization support

**Testing Requirements:**
- Functional testing of new bot integrations
- UI component testing for interface changes
- Cross-platform compatibility verification

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:1-42]()

## Testing and Quality Assurance

### Multi-Platform Testing Matrix

ChatALL supports multiple platforms and requires comprehensive testing:

```mermaid
graph LR
    subgraph "Operating Systems"
        WINDOWS["Windows"]
        MACOS["macOS"]
        LINUX["Linux"]
    end
    
    subgraph "Bot Categories"
        API_BOTS["API-based Bots"]
        WEB_BOTS["Web-scraping Bots"]
        LANGCHAIN_BOTS["LangChain Integrations"]
    end
    
    subgraph "UI Components"
        CHAT_UI["Chat Interface"]
        SETTINGS_UI["Settings Panel"]
        BOT_CONFIG["Bot Configuration"]
    end
    
    WINDOWS --> API_BOTS
    WINDOWS --> WEB_BOTS
    WINDOWS --> LANGCHAIN_BOTS
    
    MACOS --> API_BOTS
    MACOS --> WEB_BOTS
    MACOS --> LANGCHAIN_BOTS
    
    LINUX --> API_BOTS
    LINUX --> WEB_BOTS
    LINUX --> LANGCHAIN_BOTS
    
    API_BOTS --> CHAT_UI
    WEB_BOTS --> SETTINGS_UI
    LANGCHAIN_BOTS --> BOT_CONFIG
```

### Testing Scope Requirements

Contributors must verify:

1. **Bot Functionality**: All integrated bots respond correctly to prompts
2. **UI Responsiveness**: Interface elements function across different screen sizes
3. **Data Persistence**: Chat history and settings save/load correctly
4. **Internationalization**: Text displays properly in supported languages
5. **Performance**: Application startup and response times remain acceptable

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:1-42]()

## Documentation Standards

### Required Documentation Updates

When contributing code changes, corresponding documentation updates are required:

**For New Bot Integrations:**
- Update bot configuration documentation
- Add API key setup instructions
- Include troubleshooting guidelines

**For UI Changes:**
- Update user interface screenshots
- Modify user guide content
- Revise workflow descriptions

**For API Changes:**
- Document new configuration options
- Update integration examples
- Revise technical specifications

### Internationalization Requirements

All user-facing text must support the project's internationalization system:

- Add new text keys to all supported locale files
- Follow existing key naming conventions
- Test text rendering in different languages
- Verify proper text length handling in UI components

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:1-42]()

## Integration with Release Process

### CI/CD Pipeline Integration

Contributions automatically trigger the project's continuous integration pipeline:

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GH as "GitHub"
    participant CI as "GitHub Actions"
    participant BUILD as "Build Pipeline"
    participant TEST as "Test Suite"
    participant DEPLOY as "Release System"
    
    DEV->>GH: "Push to Feature Branch"
    GH->>CI: "Trigger CI Workflow"
    CI->>BUILD: "Execute Build Process"
    BUILD->>TEST: "Run Test Suite"
    TEST-->>CI: "Test Results"
    CI-->>GH: "Build Status"
    
    DEV->>GH: "Create Pull Request"
    GH->>CI: "Trigger PR Checks"
    CI->>BUILD: "Build All Platforms"
    BUILD-->>CI: "Build Artifacts"
    CI-->>GH: "PR Status Update"
    
    GH->>GH: "Code Review & Approval"
    GH->>CI: "Merge to Main Branch"
    CI->>DEPLOY: "Release Pipeline"
    DEPLOY-->>GH: "Release Artifacts"
```

### Version Management

The project follows semantic versioning principles:

- **Major versions**: Breaking changes or significant feature additions
- **Minor versions**: New features with backward compatibility
- **Patch versions**: Bug fixes and minor improvements

Contributors should understand how their changes impact version incrementing and coordinate with maintainers for proper release planning.

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:1-42]()

## Community Guidelines

### Communication Channels

- **GitHub Issues**: Primary channel for bug reports and feature requests
- **Pull Request Discussions**: Code review and implementation feedback
- **Project Documentation**: Technical specifications and user guides

### Response Expectations

- **Issue Acknowledgment**: Maintainers typically respond within 48-72 hours
- **Pull Request Review**: Initial feedback provided within one week
- **Community Support**: Contributors are encouraged to help each other

### Contribution Recognition

The project recognizes contributors through:
- Commit attribution in git history
- Contributor listings in project documentation
- Release notes acknowledgments for significant contributions

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:1-42]()