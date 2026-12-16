<!-- source: DeepWiki mcp.deepwiki.com · repo cjpais/Handy · page 7 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING_TRANSLATIONS.md](CONTRIBUTING_TRANSLATIONS.md)
- [src/components/settings/AppLanguageSelector.tsx](src/components/settings/AppLanguageSelector.tsx)
- [src/i18n/index.ts](src/i18n/index.ts)
- [src/i18n/languages.ts](src/i18n/languages.ts)

</details>



This document describes Handy's internationalization (i18n) system, which provides multilingual support for the user interface. The system is built on `i18next` and currently supports 20+ languages with a hierarchical translation structure.

For information about application settings and user preferences (including language selection), see [Application Settings](). For details on the Settings UI component that displays language options, see [Settings Interface]().

## Overview

The i18n system enables Handy to present its user interface in multiple languages while maintaining a single codebase. All user-facing strings are externalized into structured JSON files, with runtime enforcement to prevent hardcoded text. The system supports dynamic content through variable interpolation and includes validation tooling to ensure translation completeness.

**Supported Languages:**
Handy supports 20+ locales including English (en), Simplified Chinese (zh), Traditional Chinese (zh-TW), Spanish (es), French (fr), German (de), Japanese (ja), Korean (ko), Vietnamese (vi), Polish (pl), Italian (it), Russian (ru), Ukrainian (uk), Portuguese (pt), Czech (cs), Turkish (tr), Arabic (ar), Hebrew (he), Swedish (sv), Bulgarian (bg), Dutch (nl), Nepali (ne), Hindi (hi), Danish (da), Catalan (ca), and Indonesian (id) [src/i18n/languages.ts:19-49]().

For details on the structure of translation files and the full list of supported locales, see [Translation File Structure](#7.1).
For information on how to contribute new translations or validate existing ones, see [Adding and Validating Translations](#7.2).

Sources: [src/i18n/languages.ts:10-49](), [src/i18n/locales/ca/translation.json:1-180](), [src/i18n/locales/id/translation.json:1-185]()

## Architecture

### File Structure

The system is organized into a central configuration file, a metadata registry, and a directory of locale-specific JSON files.

**i18n Organization**
```mermaid
graph TB
    subgraph "i18n_Directory [src/i18n/]"
        Index["index.ts<br/>Initialization & Config"]
        Languages["languages.ts<br/>LANGUAGE_METADATA"]
        
        subgraph "locales/"
            EN["en/translation.json<br/>Primary Source"]
            ZH["zh/translation.json"]
            IT["it/translation.json"]
            AR["ar/translation.json<br/>RTL Support"]
            CA["ca/translation.json"]
            ID["id/translation.json"]
            OTHERS["...18 other languages"]
        end
    end
    
    subgraph "Build_and_Validation"
        ESLint["eslint-plugin-i18next<br/>Enforcement"]
        Validator["check-translations.ts<br/>Key Consistency"]
        TrayI18nRs["tray_i18n.rs<br/>Backend Strings"]
    end
    
    subgraph "React_Entity_Space"
        Components["React Components<br/>useTranslation()"]
        I18nextEngine["i18next Engine<br/>i18n/index.ts"]
    end
    
    Index --> I18nextEngine
    Languages --> Index
    EN --> I18nextEngine
    ZH --> I18nextEngine
    IT --> I18nextEngine
    AR --> I18nextEngine
    CA --> I18nextEngine
    ID --> I18nextEngine
    
    I18nextEngine --> Components
    ESLint -.enforces.-> Components
    EN --> TrayI18nRs
```

Sources: [src/i18n/languages.ts:1-49](), [src/i18n/index.ts:1-10](), [src-tauri/src/tray_i18n.rs:1-13]()

### Natural Language to Code Entity Mapping

The following diagram bridges user-facing language concepts to the internal code entities that manage them.

**Language Mapping Logic**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserLang["User Preferred Language"]
        TransString["Translated UI Text"]
        RTL["Right-to-Left Layout"]
        SystemLocale["System Locale"]
    end

    subgraph "Code_Entity_Space"
        Meta["LANGUAGE_METADATA<br/>(src/i18n/languages.ts)"]
        TFunc["t() function<br/>(react-i18next)"]
        JSON["translation.json<br/>(src/i18n/locales/*)"]
        AppLanguageSetting["app_language<br/>(Settings)"]
        GetSupportedLanguage["getSupportedLanguage()<br/>(src/i18n/index.ts)"]
        I18nChangeLanguage["i18n.changeLanguage()<br/>(src/i18n/index.ts)"]
        TauriLocalePlugin["@tauri-apps/plugin-os::locale()<br/>(src/i18n/index.ts)"]
        TrayI18nGetTranslations["get_tray_translations()<br/>(src-tauri/src/tray_i18n.rs)"]
    end

    UserLang -->|Selected via| AppLanguageSetting
    AppLanguageSetting -->|Determines| GetSupportedLanguage
    SystemLocale -->|Fallback for| TauriLocalePlugin
    TauriLocalePlugin -->|Provides locale to| GetSupportedLanguage
    GetSupportedLanguage -->|Sets active language via| I18nChangeLanguage
    I18nChangeLanguage -->|Updates| TFunc
    TransString -->|Stored_in| JSON
    JSON -->|Accessed_via| TFunc
    Meta -->|Direction_property| RTL
    SystemLocale -->|Used by backend for| TrayI18nGetTranslations
    TrayI18nGetTranslations -->|Provides strings for| TrayI18nRs
```

Sources: [src/i18n/languages.ts:10-18](), [src/i18n/locales/ca/translation.json:1-5](), [src/i18n/index.ts:55-86,103-118](), [src-tauri/src/tray_i18n.rs:24-54](), [src/components/settings/AppLanguageSelector.tsx:22-23]()

## Translation Key Hierarchy

The translation system organizes keys into logical sections. The `onboarding` and `settings` sections are the most complex, containing model-specific descriptions and granular configuration labels.

| Section | Purpose | Example Key |
|---------|---------|-------------|
| `tray` | System tray menu items | `tray.copyLastTranscript` [src/i18n/locales/ca/translation.json:5]() |
| `sidebar` | Main navigation labels | `sidebar.postProcessing` [src/i18n/locales/ca/translation.json:16]() |
| `onboarding` | First-run setup and model cards | `onboarding.models.turbo.description` [src/i18n/locales/ca/translation.json:44]() |
| `modelSelector` | Status and download progress | `modelSelector.extracting` [src/i18n/locales/ca/translation.json:132]() |
| `settings` | Comprehensive app configuration | `settings.modelSettings.title` [src/i18n/locales/ca/translation.json:159]() |

For a detailed breakdown of the translation file structure and namespace schema, see [Translation File Structure](#7.1).

Sources: [src/i18n/locales/ca/translation.json:1-180](), [src/i18n/locales/id/translation.json:1-185]()

## Variable Interpolation

The system supports dynamic value insertion using double curly braces `{{variable}}`.

| Key | Template String | Usage Context |
|-----|-----------------|---------------|
| `onboarding.showAllModels` | `"Tampilkan semua {{total}} model"` | Dynamic model counts [src/i18n/locales/id/translation.json:25]() |
| `modelSelector.verifying` | `"Memverifikasi {{modelName}}..."` | Checksum verification [src/i18n/locales/id/translation.json:130]() |
| `modelSelector.downloading` | `"Mengunduh {{percentage}}%"` | Progress tracking [src/i18n/locales/id/translation.json:135]() |
| `modelSelector.downloadSpeed` | `"{{speed}} MB/s"` | Network throughput display [src/i18n/locales/id/translation.json:144]() |
| `settings.modelSettings.title` | `"Pengaturan {{model}}"` | Model-specific settings title [src/i18n/locales/id/translation.json:159]() |

For more details on interpolation conventions, see [Translation File Structure](#7.1).

Sources: [src/i18n/locales/id/translation.json:25,130,135,144,159](), [CONTRIBUTING_TRANSLATIONS.md:130-141]()

## Language Configuration

### Metadata Registry
The `LANGUAGE_METADATA` object in `src/i18n/languages.ts` defines the behavior of the language system beyond simple strings.

*   **Priority**: Numeric value determining the sort order in the language dropdown [src/i18n/languages.ts:15](). Lower priority values appear higher in the list [src/i18n/index.ts:44-46]().
*   **Direction**: Supports `rtl` (Right-to-Left) for languages like Arabic (`ar`) and Hebrew (`he`) [src/i18n/languages.ts:35-36](). The `getLanguageDirection` utility function determines the text direction, and `updateDocumentDirection` applies it to the HTML document [src/i18n/index.ts:7-8,128-131]().
*   **Native Names**: Stores native scripts (e.g., "简体中文", "Русский", "हिन्दी") to ensure users can identify their language even if the app is currently in a foreign tongue [src/i18n/languages.ts:20,30,41]().

### Integration Flow

**Translation Sequence**
```mermaid
sequenceDiagram
    participant UI as "React UI Component"
    participant Settings as "App Settings"
    participant Tauri as "Tauri Backend"
    participant i18n as "i18next Engine (src/i18n/index.ts)"
    participant Meta as "LANGUAGE_METADATA (src/i18n/languages.ts)"
    participant Locales as "translation.json (src/i18n/locales/*)"
    participant TrayI18n as "tray_i18n.rs (src-tauri/src/tray_i18n.rs)"

    UI->>Settings: User selects language (AppLanguageSelector)
    Settings->>Tauri: updateSetting("app_language", langCode)
    Tauri-->>Settings: Setting updated
    Settings->>i18n: syncLanguageFromSettings()
    i18n->>Tauri: commands.getAppSettings()
    Tauri-->>i18n: app_language from settings
    alt No saved preference
        i18n->>Tauri: @tauri-apps/plugin-os::locale()
        Tauri-->>i18n: System locale
    end
    i18n->>Meta: getSupportedLanguage(langCode)
    Meta-->>i18n: Supported language code (e.g., "fr")
    i18n->>i18n: i18n.changeLanguage("fr")
    i18n->>Locales: Load "fr/translation.json"
    i18n->>UI: Update UI with French strings
    i18n->>UI: Update HTML dir/lang attributes (RTL support)

    Tauri->>TrayI18n: get_tray_translations(system_locale)
    TrayI18n->>Locales: Lookup tray strings (auto-generated from en/translation.json)
    TrayI18n-->>Tauri: Localized tray strings
    Tauri->>Tauri: Display localized tray menu
```

Sources: [src/i18n/languages.ts:10-49](), [src/i18n/index.ts:7-8,44-46,55-86,103-118,128-131](), [src/components/settings/AppLanguageSelector.tsx:22-32](), [src-tauri/src/tray_i18n.rs:24-54]()

## Validation and Enforcement

### ESLint Enforcement
The project uses `eslint-plugin-i18next` to ensure that no hardcoded strings are present in the JSX/TSX files. This forces developers to add new strings to the master translation file before they can be used in components.

### Structural Validation
The project includes validation to ensure that all language files remain synchronized. It validates that:
1.  Every key present in the English master file exists in all other files.
2.  The nesting structure is identical across all locales.
3.  Interpolation variables (e.g., `{{count}}`) are preserved in translations [src/i18n/locales/ca/translation.json:133](), [src/i18n/locales/id/translation.json:135]().

For more details on ESLint enforcement and CI validation, see [Adding and Validating Translations](#7.2).

Sources: [src/i18n/locales/ca/translation.json:133](), [src/i18n/locales/id/translation.json:135]()

## Adding a New Language

To add a new language to Handy, follow these steps [src/i18n/languages.ts:4-9]():

1.  **Create Locale Folder**: Create `src/i18n/locales/{code}/` [src/i18n/languages.ts:5]().
2.  **Add Translation File**: Create `translation.json` within that folder [src/i18n/languages.ts:5]().
3.  **Register Metadata**: Add an entry to `LANGUAGE_METADATA` in `src/i18n/languages.ts` including the `name`, `nativeName`, and `priority` [src/i18n/languages.ts:6-7,10-18]().
4.  **Handle RTL**: If the language is Right-to-Left, set `direction: "rtl"` [src/i18n/languages.ts:8]().

For a step-by-step guide on contributing translations, including file structure, variable handling, and testing, see [Adding and Validating Translations](#7.2).

Sources: [src/i18n/languages.ts:1-49](), [CONTRIBUTING_TRANSLATIONS.md:28-95]()

---

