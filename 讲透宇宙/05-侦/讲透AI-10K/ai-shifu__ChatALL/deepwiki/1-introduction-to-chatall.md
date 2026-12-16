<!-- source: DeepWiki mcp.deepwiki.com · repo ai-shifu/ChatALL · page 1 Introduction to ChatALL · fetched 2026-11-19 -->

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

