<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · page 6 Settings and Configuration · fetched 2026-11-19 -->

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/setting/ai/create.tsx](src/app/core/setting/ai/create.tsx)
- [src/app/core/setting/ai/page.tsx](src/app/core/setting/ai/page.tsx)
- [src/app/core/setting/config.tsx](src/app/core/setting/config.tsx)
- [src/app/core/setting/page.tsx](src/app/core/setting/page.tsx)
- [src/lib/ai/provider-templates-runtime.ts](src/lib/ai/provider-templates-runtime.ts)

</details>



This page provides an overview of NoteGen's settings and configuration system, including the settings UI navigation structure, state management architecture, and data persistence mechanisms. The application provides a comprehensive settings interface organized into multiple categories, each accessible through a dedicated settings page.

For detailed information about specific settings categories, see:
- [AI Configuration](#6.1) — Managing AI providers, models, API keys, feature-specific model assignments (chat, embedding, TTS, STT), and provider templates
- [Synchronization Settings](#6.2) — Git provider credentials, repository names, auto-sync intervals, and sync exclusion rules
- [Internationalization](#6.3) — Multi-language support system (zh, en, ja, pt-BR, zh-TW), translation key structure, and locale management
- [UI Customization](#6.4) — Theme settings, UI scaling, custom CSS injection, toolbar configuration (drag-and-drop reordering), and text size controls

## Settings System Architecture

NoteGen's settings system is built on a three-layer architecture that provides state management, data persistence, and a user-friendly interface.

```mermaid
graph TB
    subgraph "UI_Layer[UI Layer]"
        SettingsPage["src/app/core/setting/page.tsx"]
        CategoryPages["Category Pages<br/>(ai, sync, editor, etc.)"]
        SettingComponents["Setting Components<br/>(FormItem, ModelSelect, etc.)"]
    end
    
    subgraph "State_Layer[State Management Layer]"
        useSettingStore["useSettingStore<br/>(Zustand Store)"]
        SettingState["Application State<br/>- aiModelList<br/>- primaryModel<br/>- language<br/>- darkMode<br/>- etc."]
    end
    
    subgraph "Persistence_Layer[Persistence Layer]"
        TauriStore["@tauri-apps/plugin-store"]
        StoreJSON["store.json<br/>(Key-Value Storage)"]
    end
    
    subgraph "Config_Types[Configuration Types]"
        baseConfig["baseConfig<br/>(Navigation Structure)"]
        AiConfig["AiConfig<br/>(AI Provider Settings)"]
        ModelConfig["ModelConfig<br/>(Specific Model Settings)"]
    end
    
    SettingsPage --> CategoryPages
    CategoryPages --> SettingComponents
    SettingComponents --> useSettingStore
    useSettingStore --> SettingState
    
    useSettingStore <-->|"store.get/set"| TauriStore
    TauriStore <-->|"read/write"| StoreJSON
    
    baseConfig -.->|"defines"| CategoryPages
    AiConfig -.->|"typed by"| SettingState
    ModelConfig -.->|"child of"| AiConfig
```

**Architecture Layers:**

| Layer | Components | Responsibilities |
|-------|-----------|------------------|
| **UI Layer** | Settings pages, form components | User interaction, input validation, display. |
| **State Management** | `useSettingStore` (Zustand) | In-memory state, reactive updates, computed values. |
| **Persistence** | Tauri Store (`store.json`) | Durable storage, cross-session data retention. |

Sources: [src/app/core/setting/config.tsx:23-104](), [src/app/core/setting/page.tsx:7-18](), [src/app/core/setting/ai/page.tsx:127-137]()

## Settings Navigation Structure

The settings interface is organized into a sidebar navigation system defined by `baseConfig` in [src/app/core/setting/config.tsx:23-104](), which maps icons to setting page anchors. The system supports automatic navigation state persistence through `lastSettingPage` [src/app/core/setting/page.tsx:8-17]().

**Settings Navigation Configuration:**

```mermaid
graph TB
    subgraph "Navigation_Config[baseConfig Navigation]"
        IconConfig["Icon + Anchor Mapping"]
        Separators["Divider Entries ('-')"]
    end
    
    subgraph "Settings_Categories[Settings Categories]"
        About["about<br/>(Store icon)"]
        General["general<br/>(Settings icon)"]
        Chat["chat<br/>(MessageSquare icon)"]
        Sync["sync<br/>(DatabaseBackup icon)"]
        AI["ai<br/>(BotMessageSquare icon)"]
        RAG["rag<br/>(Book icon)"]
        File["file<br/>(FolderOpen icon)"]
        Shortcuts["shortcuts<br/>(KeyboardIcon icon)"]
        Dev["dev<br/>(UserRoundCog icon)"]
    end
    
    subgraph "Navigation_Logic[Navigation Logic]"
        MainPage["src/app/core/setting/page.tsx"]
        RedirectLogic["redirect()"]
        LastPageState["lastSettingPage state"]
        CategoryRoute["/core/setting/{anchor}"]
    end
    
    IconConfig --> About
    IconConfig --> General
    IconConfig --> Sync
    IconConfig --> AI
    IconConfig --> File
    IconConfig --> Dev
    
    MainPage --> RedirectLogic
    RedirectLogic --> LastPageState
    LastPageState --> CategoryRoute
    
    CategoryRoute -.->|"sets"| LastPageState
```

The settings are organized into logical groups separated by dividers in the `baseConfig` array [src/app/core/setting/config.tsx:44-99]().

Sources: [src/app/core/setting/config.tsx:23-104](), [src/app/core/setting/page.tsx:1-24]()

## AI Configuration and Provider Templates

The AI settings are built around `AiConfig` and `ModelConfig` interfaces [src/app/core/setting/config.tsx:110-139](). NoteGen supports multi-model configurations per provider, allowing users to define specific models for different tasks (Chat, TTS, STT, Embedding, etc.).

### Provider Templates
NoteGen includes both built-in and remote provider templates to simplify the setup process:
*   **Built-in Templates**: Defined in `builtinProviderTemplates` including ChatGPT, Gemini, Ollama, and LM Studio [src/app/core/setting/config.tsx:149-176]().
*   **Remote Templates**: Fetched dynamically via `fetchRemoteProviderTemplates` from a configuration service [src/lib/ai/provider-templates-runtime.ts:182-220]().
*   **Template Sources**: Configurations are flagged as `builtin`, `remote`, or `custom` [src/app/core/setting/config.tsx:126]().

### Configuration Creation Workflow
The `CreateConfig` component [src/app/core/setting/ai/create.tsx:173-210]() allows users to add new providers. It utilizes `loadProviderTemplates` to merge local and remote options, providing a unified list of templates for the user to choose from [src/app/core/setting/ai/create.tsx:47-75]().

Sources: [src/app/core/setting/config.tsx:110-176](), [src/app/core/setting/ai/create.tsx:1-210](), [src/lib/ai/provider-templates-runtime.ts:141-160]()

## Data Persistence with Tauri Store

NoteGen uses Tauri's key-value store plugin (`@tauri-apps/plugin-store`) to persist settings across application sessions. The store file (`store.json`) is automatically managed by the Tauri runtime.

**Persistence Flow:**

```mermaid
graph LR
    subgraph "Write_Flow[Write Flow]"
        UserAction["User Changes Setting"]
        UpdateConfig["updateAiConfig()"]
        StoreSet["await store.set('aiModelList', list)"]
        StoreJSON["store.json updated"]
    end
    
    subgraph "Read_Flow[Read Flow]"
        AppStart["Application Startup"]
        LoadTemplates["loadProviderTemplates()"]
        StoreGet["await store.get(PROVIDER_TEMPLATE_CACHE_KEY)"]
        ZustandState["Zustand Store Updated"]
    end
    
    subgraph "Store_Operations[Store Operations]"
        LoadStore["Store.load('store.json')"]
        GetKey["store.get(key)"]
        SetKey["store.set(key, value)"]
        SaveStore["store.save()"]
    end
    
    UserAction --> UpdateConfig
    UpdateConfig --> StoreSet
    StoreSet --> StoreJSON
    
    AppStart --> LoadTemplates
    LoadTemplates --> StoreGet
    StoreGet --> ZustandState
    
    LoadStore --> GetKey
    GetKey --> SetKey
    SetKey --> SaveStore
```

The application uses `Store.load('store.json')` to interact with the filesystem [src/app/core/setting/ai/page.tsx:128](). Updates to the AI configuration are saved immediately to ensure data integrity [src/app/core/setting/ai/page.tsx:132-136]().

Sources: [src/app/core/setting/ai/page.tsx:127-137](), [src/lib/ai/provider-templates-runtime.ts:151-160](), [src/app/core/setting/ai/create.tsx:87-108]()

## Security and API Key Management

NoteGen implements secure handling of sensitive configuration data:
*   **Visibility Control**: API keys in the UI can be toggled between masked and visible states using `apiKeyVisible` [src/app/core/setting/ai/page.tsx:42]().
*   **Direct Links**: Provider templates include `apiKeyUrl` to direct users to the official provider dashboard for key generation [src/app/core/setting/config.tsx:155-162]().
*   **Custom Headers**: Users can define arbitrary key-value pairs for headers, supporting specialized proxy or authentication requirements [src/app/core/setting/ai/page.tsx:55-65]().

Sources: [src/app/core/setting/ai/page.tsx:42-65](), [src/app/core/setting/config.tsx:128-129]()

---

