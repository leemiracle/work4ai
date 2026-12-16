<!-- source: DeepWiki mcp.deepwiki.com · repo DayuanJiang/next-ai-draw-io · page 10 Internationalization & Localization · fetched 2026-11-19 -->

# Internationalization & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[lang]/about/cn/page.tsx](app/[lang]/about/cn/page.tsx)
- [app/[lang]/about/ja/page.tsx](app/[lang]/about/ja/page.tsx)
- [app/[lang]/about/page.tsx](app/[lang]/about/page.tsx)
- [app/[lang]/layout.tsx](app/[lang]/layout.tsx)
- [app/api/config/route.ts](app/api/config/route.ts)
- [components/quota-limit-toast.tsx](components/quota-limit-toast.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [electron/main/app-menu.ts](electron/main/app-menu.ts)
- [electron/main/menu-i18n.ts](electron/main/menu-i18n.ts)
- [electron/preload/index.ts](electron/preload/index.ts)
- [lib/i18n/config.ts](lib/i18n/config.ts)
- [lib/i18n/dictionaries.ts](lib/i18n/dictionaries.ts)
- [lib/i18n/dictionaries/en.json](lib/i18n/dictionaries/en.json)
- [lib/i18n/dictionaries/ja.json](lib/i18n/dictionaries/ja.json)
- [lib/i18n/dictionaries/zh-Hant.json](lib/i18n/dictionaries/zh-Hant.json)
- [lib/i18n/dictionaries/zh.json](lib/i18n/dictionaries/zh.json)
- [lib/storage.ts](lib/storage.ts)

</details>



This document covers the i18n (internationalization) and l10n (localization) system that provides multi-language support across the application. The system supports 4 languages with a comprehensive dictionary-based translation approach integrated into the Next.js App Router.

---

## System Overview

The application implements a static dictionary-based i18n system with server-side language detection and client-side translation access. The architecture uses Next.js dynamic routing with language parameters `[lang]` and a React context-based provider.

**Supported Languages:**

| Language Code | Language | Dictionary File |
|--------------|----------|----------------|
| `en` | English | `lib/i18n/dictionaries/en.json` |
| `zh` | Simplified Chinese (简体中文) | `lib/i18n/dictionaries/zh.json` |
| `ja` | Japanese (日本語) | `lib/i18n/dictionaries/ja.json` |
| `zh-Hant` | Traditional Chinese (繁體中文) | `lib/i18n/dictionaries/zh-Hant.json` |

The configuration is centralized in `lib/i18n/config.ts`, where `en` is defined as the `defaultLocale` [lib/i18n/config.ts:1-4]().

Sources: [lib/i18n/config.ts:1-4](), [lib/i18n/dictionaries.ts:5-11](), [lib/i18n/dictionaries/en.json:1-158](), [lib/i18n/dictionaries/zh.json:1-159](), [lib/i18n/dictionaries/ja.json:1-158](), [lib/i18n/dictionaries/zh-Hant.json:1-159]()

---

## Architecture: Language Routing & Data Flow

The system bridges the "Natural Language Space" (JSON dictionaries) to the "Code Entity Space" (React Components) via a structured pipeline involving layout params and context providers.

### Localization Pipeline

"Natural Language Space" (JSON) -> "Code Entity Space" (Next.js/React)

Title: i18n Data Flow Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        EN["en.json"]
        ZH["zh.json"]
        JA["ja.json"]
        ZHT["zh-Hant.json"]
    end
    
    subgraph "Data Access Layer"
        Config["lib/i18n/config.ts<br/>'i18n' object"]
        DictLoader["lib/i18n/dictionaries.ts<br/>'getDictionary(locale)'"]
    end
    
    subgraph "Code Entity Space (Server)"
        Layout["app/[lang]/layout.tsx<br/>'RootLayout'"]
        StaticParams["'generateStaticParams()'"]
    end

    subgraph "Code Entity Space (Client)"
        Provider["'DictionaryProvider'<br/>(via use-dictionary hook)"]
        Hook["'useDictionary()'<br/>React Hook"]
        UI["React Components<br/>(e.g. SettingsDialog)"]
    end
    
    EN & ZH & JA & ZHT --> DictLoader
    Config --> StaticParams
    DictLoader --> Layout
    Layout --> Provider
    Provider --> Hook
    Hook --> UI
```

Sources: [lib/i18n/config.ts:1-6](), [lib/i18n/dictionaries.ts:5-20](), [app/[lang]/layout.tsx:136-185]()

### Key Functions and Classes

- **`i18n` constant**: Defines supported locales and the default fallback [lib/i18n/config.ts:1-4]().
- **`getDictionary(locale)`**: An asynchronous function that dynamically imports the requested JSON dictionary. It uses `server-only` to ensure dictionaries are processed on the server [lib/i18n/dictionaries.ts:1-20]().
- **`generateStaticParams()`**: Used in the root layout to pre-render pages for all supported languages at build time [app/[lang]/layout.tsx:33-35]().
- **`DictionaryProvider`**: Wraps the application body to provide the loaded dictionary to all client components [app/[lang]/layout.tsx:176-178]().

---

## Dictionary Structure

All dictionary files follow a nested JSON structure. While the provided snippets are truncated, they reveal a highly organized schema for UI elements, error messages, and AI-specific configurations.

### Schema Categories

| Category | Purpose | Example Keys |
|----------|---------|--------------|
| `common` | Generic UI labels | `save`, `cancel`, `loading` |
| `nav` | Navigation and header | `editor`, `settings`, `aiChat` |
| `providers` | AI Model Provider names | `openai`, `anthropic`, `deepseek` |
| `chat` | Chat interface controls | `placeholder`, `stopGeneration`, `minimalStyle` |
| `examples` | AI prompt templates | `paperToDiagram`, `awsArchitecture` |
| `settings` | Application configuration | `apiKeysModels`, `language`, `theme` |
| `save` | Export/Save dialog | `format`, `filename`, `xmlsvg` |
| `history` | Diagram versioning | `restoreTo`, `noHistory` |
| `errors` | System & AI error messages | `maxFiles`, `malformedXml`, `networkError` |
| `quota` | Usage limit messaging | `dailyLimit`, `tpmLimit`, `tip` |

Sources: [lib/i18n/dictionaries/en.json:2-158](), [lib/i18n/dictionaries/zh.json:2-159](), [lib/i18n/dictionaries/ja.json:2-158](), [lib/i18n/dictionaries/zh-Hant.json:2-159]()

---

## Implementation Details

### Metadata Localization
The system dynamically generates SEO metadata (titles and descriptions) based on the active language parameter in the URL.

Title: Metadata Localization Mapping
```mermaid
graph LR
    subgraph "app/[lang]/layout.tsx"
        Params["'params.lang'"]
        Titles["'titles' Record"]
        Descs["'descriptions' Record"]
        Result["'Metadata' Object"]
    end
    
    Params --> Titles
    Params --> Descs
    Titles & Descs --> Result
```

The `generateMetadata` function in `app/[lang]/layout.tsx` maps the `lang` parameter to localized strings for OpenGraph and Twitter cards [app/[lang]/layout.tsx:38-134](). It handles mapping specific locales to regional codes, such as `zh` to `zh_CN` and `zh-Hant` to `zh_HK` [app/[lang]/layout.tsx:88-95]().

### Language Switching & Persistence
The root layout validates the `lang` parameter using `hasLocale(lang)` [app/[lang]/layout.tsx:144](). If an unsupported language is requested, it triggers a `notFound()` response [app/[lang]/layout.tsx:144](). The system also generates `alternates` for SEO to help search engines find different language versions of the page [app/[lang]/layout.tsx:125-132]().

The `SettingsContent` component [components/settings-dialog.tsx:92]() manages the current language state using `useState("en")` [components/settings-dialog.tsx:119](). It detects the current language from the `pathname` and updates `currentLang` accordingly [components/settings-dialog.tsx:167-174](). When a user selects a new language from the dropdown, the `handleLanguageChange` function constructs a new URL with the selected locale and navigates to it using `router.push()` [components/settings-dialog.tsx:200-206]().

Sources: [app/[lang]/layout.tsx:38-134](), [app/[lang]/layout.tsx:143-146](), [lib/i18n/dictionaries.ts:15-16](), [components/settings-dialog.tsx:92](), [components/settings-dialog.tsx:119](), [components/settings-dialog.tsx:167-174](), [components/settings-dialog.tsx:200-206]()

### Localized Documentation Pages
The application includes localized "About" pages for each supported language. These pages are located under `app/[lang]/about/` and provide translated content about the application's features and sponsorship.

- **English**: `app/[lang]/about/page.tsx` [app/[lang]/about/page.tsx:1-419]()
- **Simplified Chinese**: `app/[lang]/about/cn/page.tsx` [app/[lang]/about/cn/page.tsx:1-403]()
- **Japanese**: `app/[lang]/about/ja/page.tsx` [app/[lang]/about/ja/page.tsx:1-401]()
- **Traditional Chinese**: `app/[lang]/about/zh-Hant/page.tsx` (not shown in full, but implied by the pattern)

These pages use hardcoded translated strings for their content and metadata, ensuring that the "About" section is fully localized.

Sources: [app/[lang]/about/page.tsx:1-419](), [app/[lang]/about/cn/page.tsx:1-403](), [app/[lang]/about/ja/page.tsx:1-401]()

### Electron Menu Internationalization

The Electron desktop application provides localized menus. This is handled in the main process using `electron/main/menu-i18n.ts`.

Title: Electron Menu i18n Flow
```mermaid
graph TD
    A[Electron App Locale] --> B{detectSystemLocale}
    B --> C{getUserLocale (from config)}
    C -- Found --> D[Saved Locale]
    C -- Not Found --> B
    D --> E[getMenuTranslations]
    B --> E
    E --> F[MenuTranslations Object]
    F --> G[app-menu.ts: buildMenu]
    G --> H[Electron Menu]
```

The `electron/main/menu-i18n.ts` module defines `MenuTranslations` for `en`, `zh`, `ja`, and `zh-Hant` [electron/main/menu-i18n.ts:38-150]().
- `detectSystemLocale(appLocale)`: Determines the system's preferred locale, distinguishing between Simplified and Traditional Chinese [electron/main/menu-i18n.ts:179-196]().
- `getPreferredLocale(appLocale)`: Checks for a user-saved locale preference first using `getUserLocale()` from `config-manager`, then falls back to the system locale [electron/main/menu-i18n.ts:199-211]().
- `getMenuTranslations(locale)`: Retrieves the appropriate translation object based on the determined locale, defaulting to English if a specific translation is not found [electron/main/menu-i18n.ts:156-173]().

These translations are then used by `electron/main/app-menu.ts` to construct the Electron application menu.

Sources: [electron/main/menu-i18n.ts:38-150](), [electron/main/menu-i18n.ts:156-173](), [electron/main/menu-i18n.ts:179-196](), [electron/main/menu-i18n.ts:199-211](), [electron/main/app-menu.ts]()

---

## Localized Content Examples

### 1. AI Provider Configuration
The `providers` category ensures that AI services are named consistently across languages, while the `settings` category provides localized instructions for API key management.

- **English**: "Use your own API key to bypass usage limits." [lib/i18n/dictionaries/en.json:90]()
- **Chinese**: "使用您自己的 API 密钥来绕过使用限制。" [lib/i18n/dictionaries/zh.json:90]()
- **Japanese**: "独自の API キーを使用して使用制限を回避できます。" [lib/i18n/dictionaries/ja.json:90]()
- **Traditional Chinese**: "使用您自己的 API 金鑰來繞過使用限制。" [lib/i18n/dictionaries/zh-Hant.json:90]()

### 2. Error & Quota Handling
Complex error messages include variable interpolation (e.g., `{max}`, `{name}`) to provide specific feedback while maintaining localization. The `QuotaLimitToast` component uses `formatMessage` from `lib/i18n/utils` to handle these interpolations [components/quota-limit-toast.tsx:79]().

- **Quota Tip (English)**: `<strong>Tip:</strong> You can use your own API key...` [lib/i18n/dictionaries/en.json:200]()
- **Quota Tip (Chinese)**: `<strong>提示：</strong>您可以使用自己的 API 密钥...` [lib/i18n/dictionaries/zh.json:200]()
- **Quota Tip (Traditional Chinese)**: `<strong>提示：</strong>您可以使用自己的 API 金鑰...` [lib/i18n/dictionaries/zh-Hant.json:200]()

Sources: [lib/i18n/dictionaries/en.json:90-200](), [lib/i18n/dictionaries/zh.json:90-200](), [lib/i18n/dictionaries/ja.json:90-200](), [lib/i18n/dictionaries/zh-Hant.json:90-200](), [components/quota-limit-toast.tsx:79]()

---

## Development Workflow for i18n

To add a new localized string:
1. Define the key in `lib/i18n/dictionaries/en.json`.
2. Add the corresponding translations in `zh.json`, `ja.json`, and `zh-Hant.json`.
3. Use the `useDictionary` hook in the React component:
   ```typescript
   const dict = useDictionary();
   return <span>{dict.common.save}</span>;
   ```

The `DictionaryProvider` in the root layout ensures the `dictionary` object is available to the client-side context [app/[lang]/layout.tsx:176-178]().

Sources: [lib/i18n/dictionaries.ts:13-20](), [app/[lang]/layout.tsx:176-178]()

---

