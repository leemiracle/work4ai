<!-- source: DeepWiki mcp.deepwiki.com · repo nextai-translator/nextai-translator · page 6 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/geo-data.ts](src/common/geo-data.ts)
- [src/common/geo.ts](src/common/geo.ts)
- [src/common/i18n.js](src/common/i18n.js)
- [src/common/i18n/locales/en/translation.json](src/common/i18n/locales/en/translation.json)
- [src/common/i18n/locales/ja/translation.json](src/common/i18n/locales/ja/translation.json)
- [src/common/i18n/locales/ko/translation.json](src/common/i18n/locales/ko/translation.json)
- [src/common/i18n/locales/th/translation.json](src/common/i18n/locales/th/translation.json)
- [src/common/i18n/locales/tr/translation.json](src/common/i18n/locales/tr/translation.json)
- [src/common/i18n/locales/zh-Hans/translation.json](src/common/i18n/locales/zh-Hans/translation.json)
- [src/common/i18n/locales/zh-Hant/translation.json](src/common/i18n/locales/zh-Hant/translation.json)
- [typos.toml](typos.toml)

</details>



This document describes the internationalization (i18n) system in nextai-translator, which provides multi-language support for the user interface across all deployment targets (desktop, browser extensions, and userscripts). The system utilizes `i18next` for translation management and `react-i18next` for integration with the React frontend.

For information about language detection for translation purposes (e.g., detecting the source language of a user's text), see [Language Detection and Management](). This page focuses specifically on UI localization.

---

## System Implementation

The i18n system is initialized in `src/common/i18n.js`. It leverages several `i18next` plugins to handle language detection and backend loading, though resources are primarily bundled directly for performance across platforms.

### Initialization and Data Flow

The system is configured with `fallbackLng: 'en'` to ensure that if a translation key is missing in a specific locale, the English version is shown [src/common/i18n.js:42-44]().

**i18n Architecture**

```mermaid
graph TB
    subgraph "Locale JSON Files"
        EnJSON["en/translation.json"]
        ZhHansJSON["zh-Hans/translation.json"]
        ZhHantJSON["zh-Hant/translation.json"]
        JaJSON["ja/translation.json"]
        KoJSON["ko/translation.json"]
        ThJSON["th/translation.json"]
        TrJSON["tr/translation.json"]
    end
    
    subgraph "src/common/i18n.js"
        I18nInit["i18n.init()"]
        Resources["Resources Object"]
        Detector["LanguageDetector"]
    end
    
    subgraph "React Frontend"
        UseTrans["useTranslation hook"]
        TFunc["t() function"]
        TransComp["Trans Component"]
    end
    
    EnJSON & ZhHansJSON & ZhHantJSON & JaJSON & KoJSON & ThJSON & TrJSON --> Resources
    Resources --> I18nInit
    Detector --> I18nInit
    I18nInit --> UseTrans
    UseTrans --> TFunc
    TFunc --> TransComp
```

**Sources:** [src/common/i18n.js:1-55]()

---

## Supported Languages

The application currently supports seven locales. Each locale is defined by a `translation.json` file containing key-value pairs where the key is the English source string and the value is the localized version.

| Language Code | Language Name | Source File |
|--------------|---------------|-------------|
| `en` | English | [src/common/i18n/locales/en/translation.json:1-221]() |
| `zh-Hans` | Simplified Chinese | [src/common/i18n/locales/zh-Hans/translation.json:1-221]() |
| `zh-Hant` | Traditional Chinese | [src/common/i18n/locales/zh-Hant/translation.json:1-221]() |
| `ja` | Japanese | [src/common/i18n/locales/ja/translation.json:1-207]() |
| `ko` | Korean | [src/common/i18n/locales/ko/translation.json:1-209]() |
| `th` | Thai | [src/common/i18n/locales/th/translation.json:1-206]() |
| `tr` | Turkish | [src/common/i18n/locales/tr/translation.json:1-207]() |

**Sources:** [src/common/i18n.js:7-37]()

---

## Geo-Fencing for OpenAI Regions

A critical component of the i18n and localization system is the geo-fencing check implemented in `src/common/geo.ts`. Because OpenAI restricts access in certain countries, the application includes a mechanism to warn users if their IP address is detected in an unsupported region.

### Implementation Details
The `getIpLocationInfo` function uses a "universal fetch" to query OpenAI's CDN trace endpoint (`https://chat.openai.com/cdn-cgi/trace`) [src/common/geo.ts:40-45](). This endpoint returns raw text including a `loc` field representing the ISO country code [src/common/geo.ts:19-48]().

The detected code is then checked against `ALLOWED_COUNTRY_CODES`, a `Set` of supported regions exported from `src/common/geo-data.ts` [src/common/geo.ts:51](), [src/common/geo-data.ts:1-165]().

**Geo-Check Data Flow**

```mermaid
sequenceDiagram
    participant UI as "Settings/Warning UI"
    participant Geo as "src/common/geo.ts"
    participant Fetch as "getUniversalFetch"
    participant OpenAI as "chat.openai.com/cdn-cgi/trace"
    participant Data as "src/common/geo-data.ts"

    UI->>Geo: getIpLocationInfo()
    Geo->>Fetch: fetch(traceUrl)
    Fetch->>OpenAI: GET Request
    OpenAI-->>Fetch: Trace Response (text)
    Fetch-->>Geo: Raw Response
    Geo->>Geo: parseResponse()
    Geo->>Data: Check ALLOWED_COUNTRY_CODES.has(loc)
    Geo-->>UI: Return { supported: boolean, name: string }
```

**Sources:** [src/common/geo.ts:28-54](), [src/common/geo-data.ts:1-165]()

---

## Translation File Structure

The JSON files use standard `i18next` features including interpolation and pluralization support.

### Interpolation
Variables are wrapped in double curly braces. For example, to show the number of collected words:
- `en`: `"{{collectTotal}} words are collected"` [src/common/i18n/locales/en/translation.json:60]()
- `zh-Hans`: `"已收藏 {{collectTotal}} 个单词"` [src/common/i18n/locales/zh-Hans/translation.json:60]()

### React Component Embedding
Strings can contain tags like `<0></0>` which are replaced by React components at runtime via the `<Trans />` component. This is used for links in warnings:
- `en`: `"You are directly connecting to OpenAI from {{name}}, which is not a <0>supported region</0> of OpenAI."` [src/common/i18n/locales/en/translation.json:58]()

### Key Categorization
Although the JSON is flat, keys are logically grouped:
- **Actions**: `Translate`, `Summarize`, `Polishing` [src/common/i18n/locales/en/translation.json:2-4]()
- **Settings**: `Theme`, `i18n`, `Hotkey` [src/common/i18n/locales/en/translation.json:32-34]()
- **Prompts**: `Role Prompt`, `Command Prompt` [src/common/i18n/locales/en/translation.json:96-99]()

---

## Adding New UI Strings

To add a new string to the UI, developers must:

1.  **Add the key to English**: Insert the new key-value pair into `src/common/i18n/locales/en/translation.json`.
2.  **Add to Locales**: Add the translation to other language files (e.g., `zh-Hans`, `ja`).
3.  **Usage in Code**:
    - For functional components: Use the `useTranslation` hook: `const { t } = useTranslation();`.
    - Call the function: `t('New Key Name')`.
4.  **Handle Dynamic Data**: Use the second argument for interpolation: `t('Update sth', { 0: 'Settings' })` [src/common/i18n/locales/en/translation.json:120]().

**Note on Spell Checking**: The project uses `typos.toml` to manage spell checking. The `src/common/geo-data.ts` and Turkish translations are explicitly excluded from strict spell checking to avoid false positives on country codes and specific linguistic constructs [typos.toml:7]().

**Sources:** [src/common/i18n/locales/en/translation.json:1-221](), [typos.toml:1-7]()

---

