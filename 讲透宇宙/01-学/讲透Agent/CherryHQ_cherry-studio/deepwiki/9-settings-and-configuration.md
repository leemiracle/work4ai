<!-- source: DeepWiki mcp.deepwiki.com · repo CherryHQ/cherry-studio · page 9 Settings and Configuration · fetched 2026-11-13 -->

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e-regression-test.yml](.github/workflows/e2e-regression-test.yml)
- [scripts/e2e/regression/cases.ts](scripts/e2e/regression/cases.ts)
- [src/renderer/components/VirtualList/DynamicVirtualList.tsx](src/renderer/components/VirtualList/DynamicVirtualList.tsx)
- [src/renderer/components/VirtualList/__tests__/DynamicVirtualList.externalScroll.test.tsx](src/renderer/components/VirtualList/__tests__/DynamicVirtualList.externalScroll.test.tsx)
- [src/renderer/components/VirtualList/__tests__/DynamicVirtualList.test.tsx](src/renderer/components/VirtualList/__tests__/DynamicVirtualList.test.tsx)
- [src/renderer/pages/settings/ProviderSettings/ModelList/ModelList.tsx](src/renderer/pages/settings/ProviderSettings/ModelList/ModelList.tsx)
- [src/renderer/pages/settings/ProviderSettings/ModelList/ModelListSections.tsx](src/renderer/pages/settings/ProviderSettings/ModelList/ModelListSections.tsx)
- [src/renderer/pages/settings/ProviderSettings/ModelList/ProviderModelList.tsx](src/renderer/pages/settings/ProviderSettings/ModelList/ProviderModelList.tsx)
- [src/renderer/pages/settings/ProviderSettings/ProviderSetting.tsx](src/renderer/pages/settings/ProviderSettings/ProviderSetting.tsx)
- [src/renderer/pages/settings/ProviderSettings/primitives/classNames.ts](src/renderer/pages/settings/ProviderSettings/primitives/classNames.ts)
- [tests/e2e/regression/03-models-and-assistants.test.ts](tests/e2e/regression/03-models-and-assistants.test.ts)

</details>



This page documents Cherry Studio's comprehensive settings and configuration system, covering application-wide preferences, provider configuration, and assistant defaults. The system utilizes a multi-tier approach: **BootConfig** for early startup flags, **PreferenceService** for persistent user settings, and the **CacheService** for high-performance, regenerable data management.

**Scope**: This page provides a high-level overview of the settings architecture and persistence strategies. Detailed technical explanations and UI specifics are provided in the child pages linked below.

---

## Settings Architecture

Cherry Studio employs a multi-layered architecture to manage configuration, ensuring that settings are available at the appropriate phase of the application lifecycle. Settings have transitioned from a Redux-based approach to a strictly typed, namespace-driven structure managed by the central `PreferenceService`.

| Data System | Storage Medium         | Responsible Process    | Responsibility                                                               |
|-------------|-----------------------|-----------------------|-----------------------------------------------------------------------------|
| **BootConfig** | `boot-config.json`      | Main Process          | Early startup flags like Chromium command-line switches and window options. Validated against Zod schemas (e.g., `bootConfigSchema`). |
| **Preference** | SQLite (`preferenceTable`) | Main Process          | Persistent user preferences such as UI themes, language, proxy settings, and provider configurations. Enforced typing via preference schemas. |
| **Cache**      | In-memory + IPC sync      | Main Process          | Cross-window ephemeral UI state and session data, rapidly accessible and synchronized with renderers. |

This division ensures that critical startup settings (BootConfig) are applied before window creation, while user-level, persistent configurations govern runtime behavior. The Cache layer enables UI state sharing without persistent storage overhead.

### Settings Flow: From UI Interaction to Persistence

```mermaid
graph TD
    subgraph "User Interaction"
        UI["Settings UI"]
        GEN["General Settings"]
        PROV["Provider Configuration"]
        ASST["Assistant & Agent Settings"]
    end

    subgraph "Renderer Process"
        PREF_HOOK["usePreference Hook"]
        IPC_CLIENT["IPC Request to Main"]
    end

    subgraph "Main Process"
        PREF_SERVICE["PreferenceService"]
        DB["SQLite preferenceTable"]
        BOOT_CFG["BootConfigService"]
    end

    UI --> GEN --> PREF_HOOK
    UI --> PROV --> PREF_HOOK
    UI --> ASST --> PREF_HOOK
    PREF_HOOK --> IPC_CLIENT
    IPC_CLIENT --> PREF_SERVICE
    PREF_SERVICE --> DB
    BOOT_CFG --> DB
```

This diagram illustrates the typical path for settings manipulation: user actions in the renderer UI trigger preference hook calls that send IPC requests to the main process `PreferenceService`, which persists changes to SQLite. BootConfig is accessed early in main process startup from JSON files validated against typed schemas.

**Sources**:  
[src/shared/data/preference/preferenceSchemas.ts:9-16]()  
[src/shared/data/bootConfig/bootConfigSchemas.ts:22-93]()  
[src/renderer/pages/settings/ProviderSettings/ProviderSetting.tsx:1-131]()  

---

## Preference Management and Typing

The `PreferenceService` encapsulates all user preferences in a strictly typed manner using namespaces and keys (e.g., `app.language`, `ui.theme_mode`). Preferences are stored in SQLite table rows with a preference key column following a dot-separated naming convention.

Key features:
- **Namespace and Key Typing**: Ensures safe access and consistency of preference keys across the app and between processes.
- **Default Values**: Centralized defaults provide a consistent baseline on first install or reset.
- **Cross-process Synchronization**: Updates in one window propagate to others through IPC messaging, preserving UI state uniformity.
- **Complex Preference Models**: Certain settings combine multiple values or evolve via migrations to fit new schema requirements.

Given this, developers and UI authors use typed hooks like `usePreference` to read/write settings safely, while the main process handles persistence and change notification.

**Example UI Components:**

- **Provider Settings**: Composed of `ProviderList` on the left and detailed `ProviderSetting` on the right, which includes authentication controls and the `ModelList` for model management.
- **ModelList**: Virtualized list with expandable groups and health status, supporting API key validation and batching model actions.
  
```mermaid
graph LR
    UI["ProviderSettings UI"]
    PL["ProviderList"]
    PS["ProviderSetting"]
    AUTH["AuthenticationSection"]
    ML["ModelList"]
    PREF_SERVICE["PreferenceService"]
    APIKEY_HOOK["useProviderApiKey Hook"]

    UI --> PL
    UI --> PS
    PS --> AUTH
    PS --> ML
    AUTH --> APIKEY_HOOK
    ML --> PREF_SERVICE
    APIKEY_HOOK --> PREF_SERVICE
```

This structure is key for managing multi-provider credentials, OAuth sessions, and model configurations accessible from the UI.

**Sources**:  
[src/renderer/pages/settings/ProviderSettings/ProviderSetting.tsx:1-131]()  
[src/renderer/pages/settings/ProviderSettings/ModelList/ModelList.tsx:1-79]()  
[src/renderer/pages/settings/ProviderSettings/ModelList/ProviderModelList.tsx:1-108]()  

---

## Migration and Defaults

Cherry Studio v2 features a robust data migration engine that automatically upgrades legacy settings from v1 Redux/ElectronStore models to the typed SQLite-backed system.

Migration highlights:
- **Simple Key Mapping**: One-to-one legacy-to-new preference mappings for straightforward keys like zoom factor and language.
- **Transformer Functions**: Custom logic handles non-trivial migrations, such as flattening nested settings or normalizing provider configurations.
- **One-shot Migration Gate**: The app ensures migration runs only once per install, protecting against repeated schema conversions.

This strategy guarantees user settings continuity while transitioning to the new robust storage model.

```mermaid
graph LR
    Legacy["Legacy v1 Preferences"]
    MigrationEngine["MigrationEngine"]
    Mappings["PreferenceMappings"]
    Transformers["PreferenceTransformers"]
    NewPrefs["v2 PreferenceService Keys"]

    Legacy --> MigrationEngine
    MigrationEngine --> Mappings
    Mappings --> Transformers
    Transformers --> NewPrefs
```

**Sources**:  
[src/main/data/migration/v2/migrators/mappings/PreferencesMappings.ts:16-44]()  
[src/main/data/migration/v2/migrators/mappings/ComplexPreferenceMappings.ts:143-174]()  

---

## Child Pages Overview

The settings system is broad and spans multiple closely related domains. Each child page delves into a focused category of configuration:

- **9.1 [Settings Architecture](#9.1)**  
  In-depth explanation of the settings representation as preferences, storage persistence, and renderer-main synchronization flows.

- **9.2 [General Settings](#9.2)**  
  Covers locale/language selection, proxy setup, application launch behavior, update management, privacy controls, and cache cleaning utilities.

- **9.3 [Provider Configuration](#9.3)**  
  Details the provider settings UI (`ProviderList`, `ProviderSetting`, `ModelList`), workflows for adding/editing providers, API key management, OAuth flows, and validation processes.

- **9.4 [Assistant and Agent Configuration](#9.4)**  
  Focuses on assistant and agent dialog settings, parameters tuning like temperature and max tokens, permission modes, and tool usage policies.

- **9.5 [MCP Server Configuration](#9.5)**  
  Explains the MCP Server settings UI, including configuration of different server types (`stdio`, `SSE`, `streamableHttp`), command-line arguments and environment variables, and registry URL management.

- **9.6 [Web Search Settings](#9.6)**  
  Discusses various web search provider setups (Tavily, Exa, SearXNG, Querit, etc.), blacklist settings, and request compression options.

- **9.7 [Document Processing and OCR Settings](#9.7)**  
  Covers OCR provider configuration (system OCR, Tesseract, PPOCR, etc.), document preprocessing pipelines, image-to-text handler registration, file processing orchestration, and screenshot overlay flows.

- **9.8 [Tasks and Scheduled Automation Settings](#9.8)**  
  Describes task scheduling UI, CherryCron trigger types, agent task orchestration, and notification delivery settings.

Each child page presents detailed code architecture, UI construction, and interaction flows specific to its domain.

---

# Summary Diagram: Natural Language Configuration to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        GSET["General Settings"]
        PROV["Provider Config"]
        AGENT["Assistant/Agent Settings"]
        MCP["MCP Server Settings"]
    end

    subgraph "Code Entities"
        PREFS["PreferenceService"]
        PROVIDER_UI["ProviderSettings UI Components"]
        ASSISTANT_UI["AssistantSetting UI"]
        MCP_UI["McpSettings UI"]
        DB["preferenceTable SQLite"]
    end

    GSET --> PREFS
    PROV --> PROVIDER_UI
    AGENT --> ASSISTANT_UI
    MCP --> MCP_UI

    PROVIDER_UI --> PREFS
    ASSISTANT_UI --> PREFS
    MCP_UI --> PREFS

    PREFS --> DB
```

This represents how various user-facing settings areas map to code components, all funneled through the centralized `PreferenceService` for SQLite-backed persistence.

---

**Sources**:

- [src/shared/data/preference/preferenceSchemas.ts:9-16,37-171]()  
- [src/shared/data/bootConfig/bootConfigSchemas.ts:22-93]()  
- [src/renderer/pages/settings/ProviderSettings/ProviderSetting.tsx:1-131]()  
- [src/renderer/pages/settings/ProviderSettings/ModelList/ModelList.tsx:1-79]()  
- [src/renderer/pages/settings/ProviderSettings/ModelList/ProviderModelList.tsx:1-108]()  
- [src/main/data/migration/v2/migrators/mappings/PreferencesMappings.ts:16-44]()  
- [src/main/data/migration/v2/migrators/mappings/ComplexPreferenceMappings.ts:143-174]()  
- [src/renderer/pages/settings/McpSettings/McpSettings.tsx:73-75]()  
- [src/renderer/pages/settings/McpSettings/McpServersList.tsx:53-54]()  

---

For detailed coverage of each topic, see the linked child pages in the sidebar or table of contents.

---

