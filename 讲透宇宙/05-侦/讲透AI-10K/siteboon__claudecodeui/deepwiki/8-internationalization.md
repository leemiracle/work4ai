<!-- source: DeepWiki mcp.deepwiki.com · repo siteboon/claudecodeui · page 8 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/i18n/config.ts](src/modules/i18n/config.ts)
- [src/modules/i18n/languages.ts](src/modules/i18n/languages.ts)
- [src/modules/i18n/locales/pt-BR/auth.json](src/modules/i18n/locales/pt-BR/auth.json)
- [src/modules/i18n/locales/pt-BR/codeEditor.json](src/modules/i18n/locales/pt-BR/codeEditor.json)
- [src/modules/i18n/locales/pt-BR/git.json](src/modules/i18n/locales/pt-BR/git.json)
- [src/modules/i18n/locales/pt-BR/sidebar.json](src/modules/i18n/locales/pt-BR/sidebar.json)
- [src/modules/i18n/locales/pt-BR/tasks.json](src/modules/i18n/locales/pt-BR/tasks.json)
- [src/modules/i18n/locales/tr/auth.json](src/modules/i18n/locales/tr/auth.json)
- [src/modules/i18n/locales/tr/codeEditor.json](src/modules/i18n/locales/tr/codeEditor.json)
- [src/modules/i18n/locales/tr/common.json](src/modules/i18n/locales/tr/common.json)
- [src/modules/i18n/locales/tr/git.json](src/modules/i18n/locales/tr/git.json)
- [src/modules/i18n/locales/tr/tasks.json](src/modules/i18n/locales/tr/tasks.json)

</details>



The CloudCLI internationalization (i18n) system provides multi-language support for the entire user interface. It is built on `i18next` and `react-i18next`, utilizing a namespace-based architecture to manage translation resources efficiently [src/modules/i18n/config.ts:1-13](). The system supports dynamic language switching, persistent user preferences, and specialized handling for various character sets across its supported locales.

## System Overview

The i18n system is initialized in `src/modules/i18n/config.ts` [src/modules/i18n/config.ts:1-13](), where it configures the `i18next` instance with React integration [src/modules/i18n/config.ts:12-13](). It identifies user preferences, primarily relying on `localStorage` to persist selected locales.

### Core Components and Logic Flow

The following diagram illustrates how the i18n configuration bridges the natural language requirements to the code entities that manage them.

**i18n Initialization and Resource Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        EN["English (en)"]
        ZH["SimplifiedChinese (zh-CN)"]
        JA["Japanese (ja)"]
        KO["Korean (ko)"]
        TR["Turkish (tr)"]
        PT["PortugueseBrazil (pt-BR)"]
    end

    subgraph "Code Entity Space"
        I18N_INIT["i18nInit() in config.ts"]
        LANG_REG["languagesRegistry in languages.ts"]
        GET_SAVED["getLanguage()"]
        STORE["localStorageUserLanguage"]
        
        subgraph "Namespaces (ns)"
            NS_COMMON["common.json"]
            NS_CHAT["chat.json"]
            NS_SETTINGS["settings.json"]
            NS_TASKS["tasks.json"]
            NS_GIT["git.json"]
        end
    end

    EN --> LANG_REG
    ZH --> LANG_REG
    JA --> LANG_REG
    TR --> LANG_REG
    PT --> LANG_REG
    
    LANG_REG --> I18N_INIT
    STORE --> GET_SAVED
    GET_SAVED --> I18N_INIT
    I18N_INIT --> NS_COMMON
    I18N_INIT --> NS_CHAT
    I18N_INIT --> NS_SETTINGS
    I18N_INIT --> NS_TASKS
    I18N_INIT --> NS_GIT
```
Sources: [src/modules/i18n/config.ts:1-137](), [src/modules/i18n/languages.ts:11-93]()

## Supported Languages

The application currently supports fifteen locales. These are registered in a central registry `src/modules/i18n/languages.ts` [src/modules/i18n/languages.ts:17-93]() that provides metadata for UI selectors, such as native names for display.

| Language | Code | Native Name | File Reference |
| :--- | :--- | :--- | :--- |
| English | `en` | English | [src/modules/i18n/languages.ts:18-22]() |
| French | `fr` | Français | [src/modules/i18n/languages.ts:23-27]() |
| Spanish | `es` | Español | [src/modules/i18n/languages.ts:28-32]() |
| Korean | `ko` | 한국어 | [src/modules/i18n/languages.ts:33-37]() |
| Simplified Chinese | `zh-CN` | 简体中文 | [src/modules/i18n/languages.ts:38-42]() |
| Traditional Chinese | `zh-TW` | 繁體中文 | [src/modules/i18n/languages.ts:43-47]() |
| Japanese | `ja` | 日本語 | [src/modules/i18n/languages.ts:48-52]() |
| Russian | `ru` | Русский | [src/modules/i18n/languages.ts:53-57]() |
| German | `de` | Deutsch | [src/modules/i18n/languages.ts:58-62]() |
| Turkish | `tr` | Türkçe | [src/modules/i18n/languages.ts:63-67]() |
| Italian | `it` | Italiano | [src/modules/i18n/languages.ts:68-72]() |
| Indonesian | `id` | Bahasa Indonesia | [src/modules/i18n/languages.ts:73-77]() |
| Czech | `cs` | Čeština | [src/modules/i18n/languages.ts:78-82]() |
| Hebrew | `he` | עברית | [src/modules/i18n/languages.ts:83-87]() |
| Portuguese (Brazil) | `pt-BR` | Português (Brasil) | [src/modules/i18n/languages.ts:88-92]() |

For details on adding new locales, configuration initialization, and translation coverage testing, see [i18n Configuration and Language Support](#8.1).

Sources: [src/modules/i18n/languages.ts:11-98]()

## Locale File Structure

Translations are organized into **Namespaces**. This prevents a single monolithic JSON file and allows for better maintainability. Each locale directory (e.g., `src/modules/i18n/locales/tr/`) contains separate JSON files for different functional areas of the app [src/modules/i18n/locales/tr/common.json:1-19]().

**Translation Key Resolution**
```mermaid
graph LR
    subgraph "UI Component"
        COMP["useTranslation()"]
    end

    subgraph "Key Taxonomy"
        KEY["common:buttons.save"]
    end

    subgraph "Resource Bundle"
        FILE["en/common.json"]
        VAL["Save"]
        VAL_TR["Kaydet"]
    end

    COMP -->|requests| KEY
    KEY -->|mapped to| FILE
    FILE -->|returns| VAL
    FILE -.->|tr| VAL_TR
```
Sources: [src/modules/i18n/locales/tr/common.json:2-3](), [src/modules/i18n/locales/tr/codeEditor.json:1-11](), [src/modules/i18n/locales/tr/auth.json:1-10]()

### Primary Namespaces
*   `common`: Shared UI elements like buttons (`save`, `cancel`), status indicators, and general navigation [src/modules/i18n/locales/tr/common.json:2-59]().
*   `chat`: Messaging interface, tool outputs, and provider-specific prompts [src/modules/i18n/config.ts:20-114]().
*   `settings`: Configuration panels, MCP server management, and appearance options [src/modules/i18n/config.ts:17-111]().
*   `sidebar`: Project and session navigation, search, and activity history [src/modules/i18n/locales/pt-BR/sidebar.json:1-69]().
*   `codeEditor`: Editor toolbars, diff viewing controls, and file operations [src/modules/i18n/locales/tr/codeEditor.json:1-11]().
*   `git`: Version control, branch management, and commit composers [src/modules/i18n/locales/tr/git.json:1-12]().
*   `tasks`: TaskMaster-specific terminology and implementation plan labels [src/modules/i18n/locales/tr/tasks.json:1-25]().
*   `auth`: Login, registration, and onboarding flows [src/modules/i18n/locales/tr/auth.json:1-75]().

For a full breakdown of the key taxonomy, namespace structures, and interpolation patterns (e.g., `{{count}}`), see [Locale Namespaces and Translation Keys](#8.2).

Sources: [src/modules/i18n/locales/tr/common.json:1-186](), [src/modules/i18n/locales/tr/git.json:1-166]()

## Implementation Details

The i18n system is designed with several robust behaviors:
1.  **Fallback to English**: If a specific translation key is missing in the selected language, the system defaults to the `en` locale resource bundle.
2.  **Persistent Selection**: Utility functions like `getLanguage` and registry checks ensure user preferences remain consistent across sessions [src/modules/i18n/languages.ts:95-108]().
3.  **React Integration**: Uses `initReactI18next` for seamless hook bindings (`useTranslation`) across all frontend modules [src/modules/i18n/config.ts:12-13]().

### Sub-pages
- [i18n Configuration and Language Support](#8.1) — Technical setup of `i18next`, the language registry [src/modules/i18n/languages.ts:11-93](), supported locales, RTL handling, and translation coverage tests.
- [Locale Namespaces and Translation Keys](#8.2) — Detailed guide to the translation files, namespace taxonomy, key naming conventions, and interpolation placeholders.

Sources: [src/modules/i18n/config.ts:1-137](), [src/modules/i18n/languages.ts:1-108]()

---

