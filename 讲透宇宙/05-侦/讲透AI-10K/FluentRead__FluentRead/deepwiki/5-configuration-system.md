<!-- source: DeepWiki mcp.deepwiki.com · repo FluentRead/FluentRead · page 5 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/image-translation.md](docs/en/guide/image-translation.md)
- [docs/guide/image-translation.md](docs/guide/image-translation.md)
- [scripts/run-kofi-tooltip-test.cjs](scripts/run-kofi-tooltip-test.cjs)
- [src/app/background/configMessageHandlers.ts](src/app/background/configMessageHandlers.ts)
- [src/app/content/pageLifecycle.ts](src/app/content/pageLifecycle.ts)
- [src/app/content/qqMailFrameRuntime.ts](src/app/content/qqMailFrameRuntime.ts)
- [src/core/config/model.ts](src/core/config/model.ts)
- [src/core/config/scheduling.ts](src/core/config/scheduling.ts)
- [src/features/image-translation/content/controls.ts](src/features/image-translation/content/controls.ts)
- [src/platform/shadow-ui/pageBridgeCore.ts](src/platform/shadow-ui/pageBridgeCore.ts)
- [src/services/config/store.ts](src/services/config/store.ts)
- [src/services/translation/legacyPageCache.ts](src/services/translation/legacyPageCache.ts)
- [tests/config.test.ts](tests/config.test.ts)
- [tests/configDomainBoundaries.test.ts](tests/configDomainBoundaries.test.ts)
- [tests/imageTranslationFlow.test.ts](tests/imageTranslationFlow.test.ts)
- [tests/mainWorldBridgeCore.test.ts](tests/mainWorldBridgeCore.test.ts)
- [tests/translateQueue.test.ts](tests/translateQueue.test.ts)

</details>



The configuration system in FluentRead is a centralized infrastructure responsible for managing user preferences, service credentials, and UI states across multiple browser execution contexts (background, content scripts, popup, options, and offscreen). It ensures that settings are normalized, persisted safely, and synchronized in real-time when changes occur in any context.

The system is built around a unified `Config` class and a reactive persistence layer that handles complex scenarios like storage revision echo suppression, asynchronous write queuing, and credential encryption.

## High-Level Architecture

The configuration lifecycle follows a reactive flow where the "Source of Truth" resides in `browser.storage.local` (for public settings) and a specialized IndexedDB/Session storage (for credentials). Runtime access is provided through a shared, reactive `config` object.

### Configuration Data Flow and Context Synchronization
```mermaid
graph TD
    subgraph "Storage Layer (Persistence)"
        ST["browser.storage.local"]
        IDB["IndexedDB (AES-GCM)"]
        SS["storage.session"]
    end

    subgraph "Background Context"
        BC["config.ts (Background)"]
        BS["Storage Watcher"]
    end

    subgraph "Content Script Context"
        CC["config.ts (Content)"]
        CS["Storage Watcher"]
    end

    subgraph "UI Context (Popup/Options)"
        UC["config.ts (UI)"]
        US["Vue Reactive State"]
    end

    ST -- "Initial Load" --> BC
    IDB -- "Decrypted Credentials" --> BC
    ST -- "Initial Load" --> CC
    ST -- "Initial Load" --> UC
    SS -- "Session Hydration" --> UC

    BC -- "saveConfig()" --> ST
    BC -- "Encrypted Write" --> IDB
    UC -- "saveConfig() Request" --> BC

    ST -- "onChanged Event" --> BS
    ST -- "onChanged Event" --> CS
    ST -- "onChanged Event" --> US

    BS -- "Object.assign" --> BC
    CS -- "Object.assign" --> CC
    US -- "Object.assign" --> UC
```
Sources: [tests/config.test.ts:89-137](), [tests/config.test.ts:139-171](), [wxt.config.ts:46-52]()

## Key Components

### 1. Data Model and Normalization
The `Config` class defines every tunable parameter, from translation services to UI behavior. A normalization pipeline ensures that legacy data structures or malformed values are migrated to the current schema.

*   **Config Class**: The central data model for all user preferences and settings [src/core/config/model.ts:153-174]().
*   **Normalization Pipeline**: The `normalizeConfig` function [src/core/config/model.ts:3]() ensures values are within valid bounds (e.g., translation counts are safe integers) and handles schema migrations.
*   **Service Catalog**: `src/core/config/catalog.ts` defines available translation services, models, and their capabilities.
*   **Interface Appearance Normalizers**: Functions like `normalizeInterfaceSkin` and `normalizePopupModuleOrder` [src/core/config/model.ts:60-70]() ensure UI-related configurations are consistent.

For details on the specific fields and migration logic, see [Config Data Model and Normalization](#5.1).

Sources: [src/core/config/model.ts:11-12](), [src/core/config/catalog.ts:14-14](), [src/core/config/model.ts:153-174](), [src/core/config/model.ts:60-70]()

### 2. Persistence and Synchronization
The system provides a promise-based interface (`configReady`) to ensure components only read settings after hydration. It manages a `writeQueue` to prevent race conditions and utilizes `storage.session` for sensitive credentials.

*   **`src/services/config/store.ts`**: This module coordinates the reading, subscribing, saving, and concurrent persistence of configuration, credentials, and history in the background. [src/services/config/store.ts:2-6]()
*   **Revision Tracking**: Uses `__fluentConfigRevision` [src/services/config/store.ts:50]() to distinguish between local writes and external storage updates, preventing infinite loops.
*   **Credential Security**: API keys are handled via `sanitizeConfigCredentials` [src/core/config/credentials:23]() and can be persisted to an encrypted IndexedDB or kept in volatile session storage. [scripts/run-firefox-config-persistence.mjs:124-171]()
*   **Context Isolation**: Content scripts and unprivileged pages must request the background script to perform saves via the configuration protocol. [src/app/background/handlers/configPersistence.ts:1-5]()

For details on the persistence implementation and the history subsystem, see [Config Persistence and Synchronization](#5.2).

Sources: [src/services/config/store.ts:2-6](), [src/services/config/store.ts:50](), [src/core/config/credentials:23](), [scripts/run-firefox-config-persistence.mjs:124-171](), [src/app/background/handlers/configPersistence.ts:1-5]()

### 3. History, Diff, Backup and Transfer
The configuration system includes mechanisms for tracking changes, generating diffs, and managing backups.

*   **Undo/Redo History**: A history stack allows users to revert configuration changes.
*   **Configuration Diffing**: `buildConfigDiff` [src/core/config/diff:4]() generates structured differences between two configurations, masking sensitive credentials.
*   **Auto-Backup**: The system can automatically back up configuration states.
*   **Export/Import**: Functionality to transfer configurations between installations, with credential previews.

For details on these features, see [Config History, Diff, Backup and Transfer](#5.3).

Sources: [src/core/config/diff:4](), [src/core/config/diff:7-8]()

## System Entity Mapping

The following diagram maps high-level configuration concepts to the specific entities in the codebase.

### Configuration System Code Mapping
```mermaid
classDiagram
    direction LR
    class "User Preferences" as UP {
        +Config class
        +defaultConfig
        +normalizeConfig()
    }
    class "Persistence Engine" as PE {
        +configReady
        +subscribeConfig()
        +saveConfig()
        +configStorage
    }
    class "UI Components" as UI {
        +SettingsSections.vue
        +ServiceCatalog.vue
        +SettingsItem.vue
    }
    class "Background Handlers" as BH {
        +configPersistence.ts
        +createConfigPersistenceHandler()
    }
    class "History & Diff" as HD {
        +buildConfigDiff()
        +ConfigHistoryState
    }

    UP --|> PE : "Managed by"
    PE --|> BH : "Persisted via"
    UI --|> UP : "Binds to"
    UP --|> HD : "Tracked by"
    BH --|> PE : "Calls"
```
Sources: [src/core/config/model.ts:153-174](), [src/core/config/model.ts:3](), [src/services/config/store.ts:122](), [src/services/config/store.ts:70](), [src/services/config/store.ts:75](), [src/platform/storage/configStorageRuntime.ts:1](), [src/features/settings/ui/SettingsSections.vue:7-118](), [src/app/background/handlers/configPersistence.ts:1-5](), [src/app/background/handlers/configPersistence.ts:43](), [src/core/config/diff.ts:4](), [src/services/config/store.ts:42]()

## Summary of Configuration Scopes

| Feature Area | Key Config Fields | UI Component | Logic File |
| :--- | :--- | :--- | :--- |
| **General Settings** | `on`, `uiLanguage`, `theme`, `service` | `SettingsSections.vue` | `model.ts` |
| **Translation Services** | `token`, `model`, `customOpenAIProviders` | `ServiceCatalog.vue` | `catalog.ts`, `credentials.ts`, `customOpenAI.ts` |
| **Interface Appearance** | `interfaceSkin`, `interfaceVisibility`, `popupModuleOrder` | `SettingsSections.vue` | `interfaceAppearance.ts` |
| **Site Rules** | `autoTranslate`, `alwaysTranslateDomains`, `disabledExtensionDomains` | `SettingsSections.vue` | `site-rules/domain.ts` |
| **Video Subtitles** | `videoTranslationEnabled`, `videoService`, `videoSubtitleDisplayMode` | `SettingsSections.vue` | `model.ts` |
| **Advanced Settings** | `translationCacheMaxBytes`, `maxConcurrentTranslations` | `SettingsSections.vue` | `translationCache.ts`, `scheduling.ts` |
| **Data Management** | (Implicit via actions) | `SettingsSections.vue` | `history.ts`, `transfer.ts` |

Sources: [src/features/settings/ui/SettingsSections.vue:7-118](), [src/core/config/model.ts:153-174](), [src/core/config/catalog.ts:14-14](), [src/core/config/credentials:23](), [src/core/config/customOpenAI.ts:23](), [src/core/config/interfaceAppearance.ts:60-70](), [src/core/site-rules/domain.ts:77-79](), [src/core/config/translationCache.ts:35](), [src/core/config/scheduling.ts:81-85](), [src/services/config/history.ts:30-43](), [src/core/config/transfer.ts:13-14]()

## Sub-Pages
*   [Config Data Model and Normalization](#5.1) — Config class fields, normalizeConfig pipeline, model migration map, catalog.ts, scheduling limits, custom OpenAI provider sanitization, interface appearance normalizers, domain boundary tests.
*   [Config Persistence and Synchronization](#5.2) — services/config/store.ts, configReady/subscribeConfig, background configPersistence handlers, storage broadcast and revision echo suppression, encrypted configStorage, Firefox persistence RDP script.
*   [Config History, Diff, Backup and Transfer](#5.3) — Undo/redo history stack, buildConfigDiff change groups with credential masking, auto-backup runtime, local data management UI, export/import transfer and credential previews.

---

