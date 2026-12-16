<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 11 Internationalization · fetched 2026-11-13 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src/components/usage/PricingConfigPanel.tsx](src/components/usage/PricingConfigPanel.tsx)
- [src/components/usage/PricingEditModal.tsx](src/components/usage/PricingEditModal.tsx)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/tr.json](src/i18n/locales/tr.json)
- [src/i18n/locales/zh-TW.json](src/i18n/locales/zh-TW.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/types.ts](src/types.ts)
- [tests/components/PricingConfigPanel.test.tsx](tests/components/PricingConfigPanel.test.tsx)

</details>



This page documents the internationalization (i18n) system of CC Switch, covering supported languages, translation asset organization, runtime language switching mechanisms, backend configuration persistence, and multi-language user manuals.

---

## Supported Languages

CC Switch supports five primary language variants. The translation assets are stored as hierarchical JSON files in the `src/i18n/locales/` directory.

| Language | Code | Translation File |
|----------|------|------------------|
| English | `en` | [src/i18n/locales/en.json:1-5]() |
| Chinese (Simplified) | `zh` | [src/i18n/locales/zh.json:1-5]() |
| Chinese (Traditional) | `zh-TW` | [src/i18n/locales/zh-TW.json:1-5]() |
| Japanese | `ja` | [src/i18n/locales/ja.json:1-5]() |
| Turkish | `tr` | [src/i18n/locales/tr.json:1-5]() |

The user's language preference is persisted in application settings. The backend setting management handles the storage of this preference within the configuration layer [src-tauri/src/settings.rs:1-10]().

Sources: [src/i18n/locales/en.json:1-5](), [src/i18n/locales/zh.json:1-5](), [src/i18n/locales/zh-TW.json:1-5](), [src/i18n/locales/ja.json:1-5](), [src/i18n/locales/tr.json:1-5](), [src-tauri/src/settings.rs:1-10]()

---

## I18n System Architecture

The architecture bridges the "Natural Language Space" (JSON translation files) with the "Code Entity Space" (React hooks, Tauri IPC, and Rust settings services).

### Title: Translation Flow: Natural Language to Code Entity
```mermaid
graph TB
    subgraph "Natural Language Space"
        EN["en.json"]
        ZH["zh.json"]
        ZHTW["zh-TW.json"]
        JA["ja.json"]
        TR["tr.json"]
    end
    
    subgraph "Frontend Code Space"
        I18N["i18next Engine"]
        Hook["useTranslation() hook"]
        AppComp["App.tsx"]
        SetPage["SettingsPage.tsx"]
        
        I18N --> Hook
        Hook --> AppComp
        Hook --> SetPage
    end
    
    subgraph "Backend Code Space"
        UpdateCmd["update_settings (src-tauri/src/lib.rs)"]
        SettingsStruct["AppSettings (src-tauri/src/settings.rs)"]
        
        UpdateCmd --> SettingsStruct
    end
    
    EN -.-> I18N
    ZH -.-> I18N
    ZHTW -.-> I18N
    JA -.-> I18N
    TR -.-> I18N
    
    SetPage -- "IPC: invoke('update_settings')" --> UpdateCmd
```

### Implementation Details

1. **React Integration**: The frontend utilizes `react-i18next`. Components access the translation function `t` via the `useTranslation()` hook [src/components/usage/PricingEditModal.tsx:3-3]().
2. **Settings Synchronization**: The settings page components coordinate language selection changes and dispatch updates to the backend services [src/components/usage/PricingConfigPanel.tsx:2-2]().
3. **Backend Persistence**: Settings are structured within `src-tauri/src/settings.rs`.

Sources: [src/components/usage/PricingEditModal.tsx:3-3](), [src/components/usage/PricingConfigPanel.tsx:2-2](), [src-tauri/src/settings.rs:1-10]()

---

## Translation File Structure

Translation files are organized into namespaces that correspond to major application modules or UI sections.

### Key Namespaces

| Namespace | Scope | Example Keys |
|-----------|-------|--------------|
| `common` | Universal UI labels | `add`, `save`, `loading`, `success` [src/i18n/locales/en.json:6-23]() |
| `provider` | Provider Management | `connectivityCheck`, `addNewProvider`, `importCurrent` [src/i18n/locales/en.json:101-110]() |
| `claudeConfig` | Claude Code settings | `configLabel`, `hideAttribution`, `enableToolSearch` [src/i18n/locales/zh.json:70-76]() |
| `header` | Window & Header controls | `windowMinimize`, `switchToChinese`, `viewOnGithub` [src/i18n/locales/zh.json:87-100]() |

Sources: [src/i18n/locales/en.json:6-110](), [src/i18n/locales/zh.json:70-100]()

---

## Technical Patterns

### 1. Interpolation and Plurals
Strings support dynamic injection of variables using `{{var}}` syntax. This is used for error messages, counts, and app names:
* `bulkToggleFailed`: `"Failed to update {{count}} item(s)"` [src/i18n/locales/en.json:43-43]()
* `formatError`: `"格式化失败：{{error}}"` [src/i18n/locales/zh.json:32-32]()

### 2. Nested Property Access
The i18n system uses dot notation for deep object access across forms and panels.

### 3. Language Switching Sequence

### Title: Language Change Operation Sequence
```mermaid
sequenceDiagram
    participant User
    participant SetPage as "SettingsPage.tsx"
    participant i18next as "i18next Engine"
    participant App as "App.tsx"
    participant Backend as "update_settings (src-tauri/src/lib.rs)"

    User->>SetPage: "Select Language (e.g., 'ja')"
    SetPage->>i18next: "changeLanguage('ja')"
    i18next-->>App: "Trigger Re-render with new 't' function"
    SetPage->>Backend: "invoke('update_settings', { settings })"
    Backend-->>Backend: "Save AppSettings to Storage"
    Note over User, Backend: "UI updates immediately; Preference persists across restarts"
```

Sources: [src/i18n/locales/en.json:43-43](), [src/i18n/locales/zh.json:32-32](), [src-tauri/src/settings.rs:1-10]()

---

## Specialized Localizations and Documentation

### First Run and Onboarding
CC Switch provides a localized `firstRunNotice` namespace to explain the transition from legacy CLI configs to the managed provider system [src/i18n/locales/en.json:55-60]().

### Multi-Language User Manuals
In addition to the in-app UI strings, CC Switch maintains a multi-language user manual and documentation tree located under `docs/user-manual/`:
* English: `docs/user-manual/en/README.md`
* Chinese Simplified: `docs/user-manual/zh/README.md`
* Chinese Traditional: `docs/user-manual/zh-TW/`
* Japanese: `docs/user-manual/ja/README.md`

These documents cover advanced feature guides such as proxy testing and local proxy configuration.

Sources: [src/i18n/locales/en.json:55-60]()

---

