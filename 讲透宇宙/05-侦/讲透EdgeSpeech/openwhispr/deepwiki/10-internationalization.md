<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 10 Internationalization · fetched 2026-11-25 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/i18nMain.js](src/helpers/i18nMain.js)
- [src/i18n.ts](src/i18n.ts)
- [src/locales/de/translation.json](src/locales/de/translation.json)
- [src/locales/en/translation.json](src/locales/en/translation.json)
- [src/locales/es/translation.json](src/locales/es/translation.json)
- [src/locales/fr/translation.json](src/locales/fr/translation.json)
- [src/locales/it/translation.json](src/locales/it/translation.json)
- [src/locales/ja/translation.json](src/locales/ja/translation.json)
- [src/locales/prompts.ts](src/locales/prompts.ts)
- [src/locales/pt/translation.json](src/locales/pt/translation.json)
- [src/locales/ru/translation.json](src/locales/ru/translation.json)
- [src/locales/translations.ts](src/locales/translations.ts)
- [src/locales/zh-CN/translation.json](src/locales/zh-CN/translation.json)
- [src/locales/zh-TW/translation.json](src/locales/zh-TW/translation.json)
- [test/locales/i18nImports.test.js](test/locales/i18nImports.test.js)

</details>



OpenWhispr implements a robust internationalization (i18n) system to support its global user base across multiple desktop platforms. The system is built on `react-i18next` for the frontend and a custom `i18nMain` instance for the Electron main process, ensuring consistent messaging across UI components, system menus, and AI-generated prompts.

### Supported Locales
The application currently supports 10 locales:
*   **English (en)** (Default fallback)
*   **German (de)**
*   **French (fr)**
*   **Spanish (es)**
*   **Italian (it)**
*   **Portuguese (pt)**
*   **Japanese (ja)**
*   **Russian (ru)**
*   **Chinese - Simplified (zh-CN)**
*   **Chinese - Traditional (zh-TW)**

Sources: [src/i18n.ts:6-17](), [src/helpers/i18nMain.js:25-25]()

---

## System Architecture

The i18n system is bifurcated to handle the specific requirements of the Electron environment. The Renderer process uses the standard `react-i18next` integration for reactive UI updates, while the Main process uses a standalone `i18next` instance to handle localized system dialogs, tray menus, and window titles.

### Language Normalization and Loading
Both processes utilize a `normalizeUiLanguage` function to map system or browser language strings (e.g., `en-US` or `zh_CN`) to the supported internal locale keys [src/i18n.ts:20-37](), [src/helpers/i18nMain.js:27-40](). In the main process, the language is initialized via `process.env.UI_LANGUAGE` [src/helpers/i18nMain.js:100-100](), while the renderer checks `localStorage` or `navigator.language` [src/i18n.ts:96-99]().

#### Process-Code Association
The following diagram illustrates how the i18n logic is distributed between the Main and Renderer processes.

**i18n Process Bridge**
```mermaid
graph TD
    subgraph "Main Process (Node.js)"
        M1["src/helpers/i18nMain.js"]
        M2["i18next.createInstance()"]
        M3["System Menus / Dialogs"]
        M1 --> M2
        M2 --> M3
    end

    subgraph "Renderer Process (React)"
        R1["src/i18n.ts"]
        R2["initReactI18next"]
        R3["UI Components (useTranslation)"]
        R1 --> R2
        R2 --> R3
    end

    ENV["process.env.UI_LANGUAGE"] --> M1
    LS["localStorage: uiLanguage"] --> R1
```
Sources: [src/helpers/i18nMain.js:42-97](), [src/i18n.ts:96-101]()

---

## Translation Management

Translations are stored as hierarchical JSON files within `src/locales/`. Each locale directory contains a `translation.json` for UI strings and a `prompts.json` for AI-specific system instructions.

### Core Translation Files
The `translation.json` file is organized into functional namespaces such as `settings`, `onboarding`, `controlPanel`, and `common` [src/locales/en/translation.json:1-169](). This structure allows for scoped translation keys (e.g., `t('settings.language.uiLabel')`). The system supports complex interpolation, such as `{{used}} of {{limit}} words used` [src/locales/en/translation.json:142-142]().

### Localized AI Prompts
Beyond simple UI strings, OpenWhisper localizes the system prompts used by AI models for transcription cleanup and reasoning. These are aggregated in `src/locales/prompts.ts` and provided as a separate i18next namespace called `prompts` [src/locales/prompts.ts:12-40](), [src/i18n.ts:53-90]().

**Data Flow: Locale Assets to Code**
```mermaid
graph LR
    subgraph "Filesystem (src/locales/)"
        F1["[locale]/translation.json"]
        F2["[locale]/prompts.json"]
    end

    subgraph "Aggregators"
        A1["src/locales/translations.ts"]
        A2["src/locales/prompts.ts"]
    end

    subgraph "Initialization"
        I1["src/i18n.ts (Renderer)"]
        I2["src/helpers/i18nMain.js (Main)"]
    end

    F1 --> A1
    F2 --> A2
    A1 --> I1
    A1 --> I2
    A2 --> I1
    A2 --> I2
```
Sources: [src/locales/translations.ts:1-23](), [src/locales/prompts.ts:1-40](), [src/helpers/i18nMain.js:3-23]()

---

## Detailed Documentation

For more specific information on managing translations or extending the system, refer to the following child pages:

### [Translation Schema and Locale Files](#10.1)
Details the internal structure of `translation.json`, the use of interpolation (e.g., `{{url}}`), and how the `translation` namespace is consumed by React components.
*   **Key Topics**: JSON hierarchy, Namespace organization (settings, tray, menu, window, dialog), UI string consumption.

### [Localized Prompts and Adding Translations](#10.2)
Explains the `PromptBundle` interface, the relationship between locales and AI reasoning, and the step-by-step process for adding support for a new language.
*   **Key Topics**: `prompts.json` schema (cleanupPrompt, fullPrompt, dictionarySuffix), `PromptBundle` interface, adding new locales to `SUPPORTED_UI_LANGUAGES`.

Sources: [src/locales/en/translation.json:57-57](), [src/locales/prompts.ts:12-16](), [src/i18n.ts:6-18]()

---

