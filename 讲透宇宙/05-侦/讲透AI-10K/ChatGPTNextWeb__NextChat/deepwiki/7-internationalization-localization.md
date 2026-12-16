<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTNextWeb/NextChat · page 7 Internationalization & Localization · fetched 2026-11-19 -->

# Internationalization & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/settings.tsx](app/components/settings.tsx)
- [app/locales/ar.ts](app/locales/ar.ts)
- [app/locales/bn.ts](app/locales/bn.ts)
- [app/locales/cn.ts](app/locales/cn.ts)
- [app/locales/cs.ts](app/locales/cs.ts)
- [app/locales/da.ts](app/locales/da.ts)
- [app/locales/de.ts](app/locales/de.ts)
- [app/locales/en.ts](app/locales/en.ts)
- [app/locales/es.ts](app/locales/es.ts)
- [app/locales/fr.ts](app/locales/fr.ts)
- [app/locales/id.ts](app/locales/id.ts)
- [app/locales/index.ts](app/locales/index.ts)
- [app/locales/it.ts](app/locales/it.ts)
- [app/locales/jp.ts](app/locales/jp.ts)
- [app/locales/ko.ts](app/locales/ko.ts)
- [app/locales/no.ts](app/locales/no.ts)
- [app/locales/pt.ts](app/locales/pt.ts)
- [app/locales/ru.ts](app/locales/ru.ts)
- [app/locales/sk.ts](app/locales/sk.ts)
- [app/locales/tr.ts](app/locales/tr.ts)
- [app/locales/tw.ts](app/locales/tw.ts)
- [app/locales/vi.ts](app/locales/vi.ts)

</details>



This document explains NextChat's internationalization (i18n) and localization (l10n) system, which provides multi-language support across the application. The system enables translation of all user-facing text through a type-safe locale structure with support for over 20 languages including English, Chinese (Simplified and Traditional), Japanese, Spanish, Italian, Turkish, German, Russian, Czech, and Korean.

For information about the specific structure of locale objects, see [Locale Structure & Type System](#7.1). For a full list of supported languages and how to contribute, see [Supported Languages & Translation Guide](#7.2).

## Locale Type System

NextChat uses a two-tier type system to manage translations: a canonical `LocaleType` and a `PartialLocaleType` for incremental translations.

### LocaleType and PartialLocaleType

The canonical locale type is derived from the base Chinese translation in [app/locales/cn.ts:7](). This serves as the complete reference for all translation keys.

```typescript
// From app/locales/index.ts
export type { LocaleType, PartialLocaleType } from "./cn";
```

The `PartialLocaleType` is a deep partial version of `LocaleType`. It allows translation files for other languages to include only the strings that have been translated so far, falling back to the default language for missing keys [app/locales/index.ts:82-86]().

**Sources**: [app/locales/cn.ts:7-290](), [app/locales/index.ts:24-26](), [app/locales/index.ts:82-86]()

## Locale Loading & Resolution

The application resolves the user's preferred language through a hierarchical check: first checking `localStorage`, then the browser's `navigator.language`, and finally falling back to a default [app/locales/index.ts:98-124]().

### Language Resolution Logic

```mermaid
graph TD
    subgraph "Language Resolution [app/locales/index.ts]"
        Start["getLang()"]
        CheckStorage["Check localStorage 'lang'"]
        CheckBrowser["Check navigator.language"]
        Default["DEFAULT_LANG ('en')"]
        
        Start --> CheckStorage
        CheckStorage -- "Found" --> Return["Return Lang"]
        CheckStorage -- "Not Found" --> CheckBrowser
        CheckBrowser -- "Match in ALL_LANGS" --> Return
        CheckBrowser -- "No Match" --> Default
        Default --> Return
    end

    subgraph "Entity Space"
        LocalStorage["localStorage['lang']"]
        IntlLocale["Intl.Locale"]
        AllLangs["AllLangs Array"]
    end

    CheckStorage -.-> LocalStorage
    CheckBrowser -.-> IntlLocale
    CheckBrowser -.-> AllLangs
```

**Sources**: [app/locales/index.ts:98-124](), [app/locales/index.ts:29-50]()

### Loading Mechanism

NextChat merges the target language with a fallback language (English) to ensure no empty UI elements appear if a translation is missing [app/locales/index.ts:82-86](). When a user changes the language via the settings UI, the `changeLang` function updates `localStorage` and triggers a page reload to apply the new locale globally [app/locales/index.ts:126-129]().

**Sources**: [app/locales/index.ts:82-86](), [app/locales/index.ts:126-129](), [app/components/settings.tsx:46-51]()

## Organization of Translations

Translations are organized into logical sections matching the application's functional areas. Each locale file is a structured object containing strings, nested objects, and dynamic functions.

### Common Sections

| Section | Purpose | File Pointer (CN) |
| :--- | :--- | :--- |
| `Chat` | Main chat interface and input hints | [app/locales/cn.ts:35]() |
| `Settings` | All configuration options and labels | [app/locales/cn.ts:160]() |
| `Export` | Sharing and downloading chat history | [app/locales/cn.ts:112]() |
| `Auth` | Access code and API key entry | [app/locales/cn.ts:20]() |
| `Memory` | Contextual summarization strings | [app/locales/cn.ts:146]() |

### Dynamic and Conditional Strings

The system supports dynamic strings that accept parameters, such as message counts [app/locales/cn.ts:33](). Additionally, it uses an `isApp` flag to provide different instructions for the desktop (Tauri) version versus the web version [app/locales/cn.ts:5-18]().

**Sources**: [app/locales/cn.ts:5-18](), [app/locales/cn.ts:33-36](), [app/locales/en.ts:7-20]()

## Localization Flow in Components

Components consume localized strings by importing the default export from the locales directory.

```mermaid
graph LR
    subgraph "Code Entity Space"
        Comp["app/components/settings.tsx"]
        LocaleIdx["app/locales/index.ts"]
        LangFile["app/locales/en.ts"]
    end

    subgraph "Localization Flow"
        Comp -- "Imports" --> LocaleIdx
        LocaleIdx -- "Merges & Exports" --> LangFile
        Comp -- "Accesses" --> Key["Locale.Settings.Title"]
    end

    subgraph "UI Space"
        Label["'Settings' / '设置'"]
    end

    Key -.-> Label
```

**Sources**: [app/components/settings.tsx:46-51](), [app/components/settings.tsx:161-165](), [app/locales/index.ts:82-88]()

## Detailed Localization Documentation

The following child pages provide more technical depth on the localization system:

*   **[Locale Structure & Type System](#7.1)**: Detailed look at `LocaleType`, `PartialLocaleType`, and the implementation of dynamic translation functions.
*   **[Supported Languages & Translation Guide](#7.2)**: A complete list of the 20+ supported languages and instructions for adding new translations to the project.

---

