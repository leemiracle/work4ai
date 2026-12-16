<!-- source: DeepWiki mcp.deepwiki.com · repo jamiepine/voicebox · page 9 Internationalization (i18n) · fetched 2026-11-19 -->

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/Generation/FloatingGenerateBox.tsx](app/src/components/Generation/FloatingGenerateBox.tsx)
- [app/src/i18n/index.ts](app/src/i18n/index.ts)
- [app/src/i18n/locales/es/translation.json](app/src/i18n/locales/es/translation.json)
- [app/src/i18n/locales/fr/translation.json](app/src/i18n/locales/fr/translation.json)
- [app/src/i18n/locales/it/translation.json](app/src/i18n/locales/it/translation.json)
- [app/src/i18n/locales/ko/translation.json](app/src/i18n/locales/ko/translation.json)
- [app/src/i18n/locales/pt-BR/translation.json](app/src/i18n/locales/pt-BR/translation.json)
- [app/src/lib/constants/languages.ts](app/src/lib/constants/languages.ts)
- [app/src/lib/hooks/useGenerationForm.ts](app/src/lib/hooks/useGenerationForm.ts)
- [app/src/lib/utils/format.ts](app/src/lib/utils/format.ts)
- [tauri/vite.config.ts](tauri/vite.config.ts)

</details>



Voicebox utilizes an `i18next`-based system to manage multi-language support across the user interface. This system handles UI translation, browser-based language detection, and local storage persistence. Additionally, the codebase maintains a mapping between international language codes and the specific capabilities of various TTS engines, as well as date formatting through `date-fns`.

## Core Implementation

The i18n system is initialized in the frontend application using `i18next` and `react-i18next`. It is configured to detect the user's preferred language from the browser's `localStorage` (keyed as `voicebox:lang`) or the system navigator [app/src/i18n/index.ts:48-52]().

### Supported UI Languages
The application supports nine locales for the interface:
*   **English (en)**: Default fallback [app/src/i18n/index.ts:15-15](), [app/src/i18n/index.ts:43-43]().
*   **Spanish (es)**: [app/src/i18n/index.ts:16-16]().
*   **Portuguese (Brazilian) (pt-BR)**: [app/src/i18n/index.ts:17-17]().
*   **Japanese (ja)**: [app/src/i18n/index.ts:18-18]().
*   **Korean (ko)**: [app/src/i18n/index.ts:19-19]().
*   **Simplified Chinese (zh-CN)**: [app/src/i18n/index.ts:20-20]().
*   **Traditional Chinese (zh-TW)**: [app/src/i18n/index.ts:21-21]().
*   **French (fr)**: [app/src/i18n/index.ts:22-22]().
*   **Italian (it)**: [app/src/i18n/index.ts:23-23]().

### Initialization Logic
The `i18n` instance is configured with `load: 'currentOnly'` to prevent unnecessary loading of parent locales [app/src/i18n/index.ts:45-45](). It integrates the `initReactI18next` binding to allow React components to re-render when the language changes [app/src/i18n/index.ts:30-30](). Resources are imported from local JSON files and assigned to the translation namespace [app/src/i18n/index.ts:32-42]().

**i18n System Data Flow**
The following diagram illustrates how the `i18next` instance connects translation files to the UI components and external formatting libraries.

Title: i18n Data Flow
```mermaid
graph TD
    subgraph "TranslationResources"
        ["en_json"]["locales/en/translation.json"]
        ["es_json"]["locales/es/translation.json"]
        ["fr_json"]["locales/fr/translation.json"]
        ["pt_BR_json"]["locales/pt-BR/translation.json"]
        ["ja_json"]["locales/ja/translation.json"]
        ["ko_json"]["locales/ko/translation.json"]
        ["zh_CN_json"]["locales/zh-CN/translation.json"]
        ["zh_TW_json"]["locales/zh-TW/translation.json"]
        ["it_json"]["locales/it/translation.json"]
    end

    subgraph "CoreLogic"
        ["i18n_index"]["app/src/i18n/index.ts"]
        ["LanguageDetector"]["i18next-browser-languagedetector"]
        ["FormatUtils"]["app/src/lib/utils/format.ts"]
    end

    subgraph "UIComponents"
        ["AppUI"]["React Components (useTranslation)"]
        ["HistoryTable"]["HistoryTable.tsx"]
    end

    ["en_json"] --> ["i18n_index"]
    ["es_json"] --> ["i18n_index"]
    ["fr_json"] --> ["i18n_index"]
    ["pt_BR_json"] --> ["i18n_index"]
    ["ja_json"] --> ["i18n_index"]
    ["ko_json"] --> ["i18n_index"]
    ["zh_CN_json"] --> ["i18n_index"]
    ["zh_TW_json"] --> ["i18n_index"]
    ["it_json"] --> ["i18n_index"]
    
    ["LanguageDetector"] --> ["i18n_index"]
    ["i18n_index"] --> ["AppUI"]
    ["i18n_index"] --> ["FormatUtils"]
    ["FormatUtils"] -- "Localized Dates" --> ["HistoryTable"]
```
Sources: [app/src/i18n/index.ts:1-55](), [app/src/lib/utils/format.ts:1-26]()

## Language Constants and Engine Mapping

Voicebox distinguishes between **UI Language** (the language of the app buttons and labels) and **Generation Language** (the language the TTS engine should speak).

### Engine-Specific Support
Different TTS engines support different sets of languages. These are defined in `languages.ts` and used to filter options in the `FloatingGenerateBox` [app/src/lib/constants/languages.ts:41-73](), [app/src/components/Generation/FloatingGenerateBox.tsx:19-19]().

*   **Qwen3-TTS / Qwen Custom**: Supports 10 languages (zh, en, ja, ko, de, fr, ru, pt, es, it) [app/src/lib/constants/languages.ts:42-42]().
*   **Chatterbox**: Supports 23 languages including Arabic, Danish, and Swahili [app/src/lib/constants/languages.ts:44-68]().
*   **LuxTTS / Chatterbox Turbo**: English-only [app/src/lib/constants/languages.ts:43-43]().
*   **Kokoro**: Supports 8 languages [app/src/lib/constants/languages.ts:71-71]().

### Formatting Utilities
The `format.ts` utility bridges the `i18n` state with `date-fns` locales to provide localized relative time strings (e.g., "2 minutes ago").
*   **getDateLocale()**: Maps `i18n.language` to `date-fns` locale objects for Spanish, Japanese, Chinese (Simplified/Traditional), and French [app/src/lib/utils/format.ts:11-26]().
*   **formatAbsoluteDate()**: Uses `dateObj.toLocaleString(i18n.language, ...)` to format specific timestamps according to the user's selected locale [app/src/lib/utils/format.ts:47-55]().

**Language Entity Mapping**
This diagram bridges the natural language concepts to the specific code constants and backend structures.

Title: Language Entity Mapping
```mermaid
graph LR
    subgraph "FrontendSpace"
        ["I18N_SUPP"]["SUPPORTED_LANGUAGES (i18n/index.ts)"]
        ["TRANS_JSON"]["translation.json (locales/*)"]
        ["DATE_LOCALE"]["getDateLocale (format.ts)"]
        ["ENGINE_LANGS"]["ENGINE_LANGUAGES (languages.ts)"]
    end

    subgraph "UIComponents"
        ["FloatingGenerateBox"]["FloatingGenerateBox.tsx"]
        ["HistoryTable"]["HistoryTable.tsx"]
        ["VoicesTab"]["VoicesTab.tsx"]
        ["CapturesTab"]["CapturesTab.tsx"]
    end

    ["I18N_SUPP"] -- "Iterated for Selection" --> ["FloatingGenerateBox"]
    ["TRANS_JSON"] -- "t('nav.*')" --> ["AppUI"]
    ["TRANS_JSON"] -- "t('voicesTab.*')" --> ["VoicesTab"]
    ["TRANS_JSON"] -- "t('captures.*')" --> ["CapturesTab"]
    ["DATE_LOCALE"] -- "formatDate()" --> ["HistoryTable"]
    ["ENGINE_LANGS"] -- "getLanguageOptionsForEngine" --> ["FloatingGenerateBox"]
```
Sources: [app/src/i18n/index.ts:14-24](), [app/src/lib/utils/format.ts:11-26](), [app/src/lib/constants/languages.ts:41-82](), [app/src/components/Generation/FloatingGenerateBox.tsx:19-19]()

## Key Components

### Translation JSON Files
The translation files are structured by feature area (e.g., `common`, `nav`, `captures`, `voicesTab`). They support interpolation, such as `{{name}}` or `{{pct}}` for dynamic content [app/src/i18n/locales/pt-BR/translation.json:31-33](), [app/src/i18n/locales/it/translation.json:120-120]().

| Locale File | Purpose |
| :--- | :--- |
| `en/translation.json` | Master English strings. |
| `es/translation.json` | Spanish localization including terms for "Capturas" and "Refinamiento" [app/src/i18n/locales/es/translation.json:25-45](). |
| `pt-BR/translation.json` | Brazilian Portuguese localization [app/src/i18n/locales/pt-BR/translation.json:1-167](). |
| `ko/translation.json` | Korean localization covering "오디오 채널" (Audio Channels) [app/src/i18n/locales/ko/translation.json:197-200](). |
| `it/translation.json` | Italian localization [app/src/i18n/locales/it/translation.json:1-167](). |

### Pluralization and Context
The system supports pluralization through key suffixes (e.g., `_one`, `_other`). This is utilized in the `captures.toast.shortcutNotArmedDescription` keys to handle singular vs. multiple model download requirements [app/src/i18n/locales/es/translation.json:94-96](), [app/src/i18n/locales/ko/translation.json:94-96]().

### Integration with Forms
The `useGenerationForm` hook uses `zod` for validation, ensuring that the selected language code exists within the `LANGUAGE_CODES` constant [app/src/lib/hooks/useGenerationForm.ts:15-17](). It defaults to 'en' but respects the global engine selection [app/src/lib/hooks/useGenerationForm.ts:65-69]().

Sources: [app/src/i18n/index.ts:1-55](), [app/src/lib/utils/format.ts:1-78](), [app/src/lib/constants/languages.ts:1-91](), [app/src/lib/hooks/useGenerationForm.ts:1-193](), [tauri/vite.config.ts:1-40]()

---

