<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTBox-dev/chatGPTBox · page 8 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/_locales/de/main.json](src/_locales/de/main.json)
- [src/_locales/en/main.json](src/_locales/en/main.json)
- [src/_locales/es/main.json](src/_locales/es/main.json)
- [src/_locales/fr/main.json](src/_locales/fr/main.json)
- [src/_locales/i18n-react.mjs](src/_locales/i18n-react.mjs)
- [src/_locales/i18n.mjs](src/_locales/i18n.mjs)
- [src/_locales/in/main.json](src/_locales/in/main.json)
- [src/_locales/it/main.json](src/_locales/it/main.json)
- [src/_locales/ja/main.json](src/_locales/ja/main.json)
- [src/_locales/ko/main.json](src/_locales/ko/main.json)
- [src/_locales/pt/main.json](src/_locales/pt/main.json)
- [src/_locales/resources.mjs](src/_locales/resources.mjs)
- [src/_locales/ru/main.json](src/_locales/ru/main.json)
- [src/_locales/tr/main.json](src/_locales/tr/main.json)
- [src/_locales/zh-hans/main.json](src/_locales/zh-hans/main.json)
- [src/_locales/zh-hant/main.json](src/_locales/zh-hant/main.json)
- [src/config/language.mjs](src/config/language.mjs)

</details>



This document covers the multi-language support system in ChatGPTBox, including the localization file structure, available translations, and the utility functions that bridge raw JSON strings to the UI components.

## Localization System Architecture

The ChatGPTBox extension implements internationalization through a structured localization system using JSON translation files organized by language code directories. It leverages both the standard browser `i18n` API and custom React-friendly wrappers for consistent string consumption.

### Translation File Structure

```mermaid
graph TB
    subgraph "Localization Directory Structure"
        LOCALES["src/_locales/"]
        RESOURCES["resources.mjs<br/>Translation Bundle"]
        I18N_MJS["i18n.mjs<br/>Core Utility"]
        I18N_REACT["i18n-react.mjs<br/>React Hooks"]
        
        EN["en/main.json<br/>English (Base)"]
        DE["de/main.json<br/>German"]
        JA["ja/main.json<br/>Japanese"]  
        IN["in/main.json<br/>Indonesian"]
        ZH_HANS["zh-hans/main.json<br/>Simplified Chinese"]
        ZH_HANT["zh-hant/main.json<br/>Traditional Chinese"]
    end
    
    subgraph "Translation Categories"
        UI_SECTIONS["UI Section Labels<br/>General, Advanced, Sites"]
        ACTIONS["User Actions<br/>Ask ChatGPT, New Chat, Settings"]
        ERRORS["Error Messages<br/>UNAUTHORIZED, Rate limit"]
        MODELS["Model Names<br/>ChatGPT (Web), Claude.ai (Web)"]
        SETTINGS["Settings Options<br/>Always, Manually, Auto"]
    end
    
    LOCALES --> EN
    LOCALES --> DE
    LOCALES --> JA
    LOCALES --> IN
    LOCALES --> ZH_HANS
    LOCALES --> ZH_HANT
    LOCALES --> RESOURCES
    
    RESOURCES --> I18N_MJS
    I18N_MJS --> I18N_REACT
    
    EN --> UI_SECTIONS
    EN --> ACTIONS
    EN --> ERRORS
    EN --> MODELS
    EN --> SETTINGS
```

**Sources:** [src/_locales/en/main.json:1-164](), [src/_locales/de/main.json:1-163](), [src/_locales/ja/main.json:1-163](), [src/_locales/in/main.json:1-163](), [src/_locales/zh-hans/main.json:1-170](), [src/_locales/zh-hant/main.json:1-165](), [src/_locales/resources.mjs:1-10]()

### Translation Key Categories

The localization system organizes translations into several functional categories:

| Category | Example Keys | Purpose |
|----------|--------------|---------|
| **UI Sections** | `"General"`, `"Advanced"`, `"Sites"`, `"Selection Tools"` | Main navigation and section headers [src/_locales/en/main.json:2-5]() |
| **Actions** | `"Ask ChatGPT"`, `"New Chat"`, `"Save Conversation"`, `"Retry"` | User interaction buttons and commands [src/_locales/en/main.json:29-95]() |
| **Error Messages** | `"UNAUTHORIZED"`, `"Rate limit"`, `"Exceeded quota"` | System error and status messages [src/_locales/en/main.json:45-136]() |
| **Model Names** | `"ChatGPT (Web)"`, `"Claude.ai (Web)"`, `"Bing (Web)"` | AI service provider labels [src/_locales/en/main.json:73-83]() |
| **Settings** | `"Always"`, `"Manually"`, `"Auto"`, `"Light"`, `"Dark"` | Configuration option labels [src/_locales/en/main.json:67-72]() |
| **Prompts** | `"Type your question here"`, `"Waiting for response..."` | User interface prompts and status text [src/_locales/en/main.json:27-40]() |

## Available Languages

ChatGPTBox supports a wide array of languages. The `Preferred Language` setting [src/config/language.mjs:1-25]() allows users to override the browser's default locale.

### Language Support Matrix

| Code | Language | Key Count (Approx) |
|------|----------|--------------------|
| `en` | English (Base) | 164 [src/_locales/en/main.json]() |
| `zh-hans` | 简体中文 (Simplified Chinese) | 170 [src/_locales/zh-hans/main.json]() |
| `zh-hant` | 繁體中文 (Traditional Chinese) | 165 [src/_locales/zh-hant/main.json]() |
| `de` | Deutsch (German) | 163 [src/_locales/de/main.json]() |
| `ja` | 日本語 (Japanese) | 163 [src/_locales/ja/main.json]() |
| `in` | Bahasa Indonesia (Indonesian) | 163 [src/_locales/in/main.json]() |
| `es` | Español (Spanish) | 163 [src/_locales/es/main.json]() |
| `fr` | Français (French) | 163 [src/_locales/fr/main.json]() |
| `it` | Italiano (Italian) | 163 [src/_locales/it/main.json]() |
| `ko` | 한국어 (Korean) | 163 [src/_locales/ko/main.json]() |
| `pt` | Português (Portuguese) | 163 [src/_locales/pt/main.json]() |
| `ru` | Русский (Russian) | 163 [src/_locales/ru/main.json]() |
| `tr` | Türkçe (Turkish) | 163 [src/_locales/tr/main.json]() |

**Sources:** [src/_locales/resources.mjs:1-10](), [src/config/language.mjs:1-25]()

## Translation Integration Utilities

The extension uses two primary utility files to handle translations across different contexts (background scripts vs. React UI).

### i18n.mjs: Core Translation Logic

This module provides the base `t()` function. It first attempts to use `browser.i18n.getMessage()` for standard extension localization. If the extension environment is unavailable (e.g., in certain build contexts or standalone pages), it falls back to the `resources.mjs` bundle.

*   **`t(key)`**: The primary translation function. [src/_locales/i18n.mjs:1-15]()
*   **Data Flow**: `key` -> `browser.i18n.getMessage(key)` -> `resources[lang][key]` (Fallback).

### i18n-react.mjs: React Hook Integration

To ensure the UI updates when the user changes their language preference, the extension uses a React-specific wrapper.

*   **`useTranslation()`**: A hook that provides the `t` function and current language state. [src/_locales/i18n-react.mjs:1-10]()
*   **Integration**: It consumes the `language` configuration from `getUserConfig()` to determine which resource bundle to prioritize.

```mermaid
flowchart TD
    subgraph "Translation Consumption Flow"
        CONFIG["getUserConfig().language<br/>src/config/language.mjs"]
        HOOK["useTranslation()<br/>src/_locales/i18n-react.mjs"]
        CORE_T["t(key)<br/>src/_locales/i18n.mjs"]
        BROWSER_API["browser.i18n.getMessage()"]
        RESOURCES["resources.mjs bundle"]
    end
    
    subgraph "UI Components"
        CONV_CARD["ConversationCard.jsx"]
        SETTINGS["Settings.jsx"]
    end
    
    CONFIG --> HOOK
    HOOK --> CORE_T
    CORE_T --> BROWSER_API
    BROWSER_API -- "If Empty" --> RESOURCES
    CORE_T --> CONV_CARD
    CORE_T --> SETTINGS
```

**Sources:** [src/_locales/i18n.mjs:1-15](), [src/_locales/i18n-react.mjs:1-10](), [src/config/language.mjs:1-25]()

## Error and Model Localization Details

### Authentication Error Messages

The system provides localized error messages for common authentication and API issues:

| Key | English | 简体中文 |
|-----|---------|---------|
| `UNAUTHORIZED` | `"UNAUTHORIZED"` | `"未授权"` |
| `Exceeded quota` | `"You exceeded your current quota..."` | `"余额不足或过期..."` |
| `Rate limit` | `"Rate limit exceeded..."` | `"请求频率过高"` |
| `Bing CaptchaChallenge` | `"You must pass Bing's verification..."` | `"你必须通过必应的验证..."` |

**Sources:** [src/_locales/en/main.json:45-136](), [src/_locales/zh-hans/main.json:45-130]()

### AI Service Provider Names

| Service | Key | Localized (zh-hans) |
|---------|-----|--------------------|
| ChatGPT Web | `"ChatGPT (Web)"` | `"ChatGPT (网页版)"` |
| Claude Web | `"Claude.ai (Web)"` | `"Claude.ai (网页版)"` |
| Kimi Web | `"Kimi.Moonshot (Web)"` | `"Kimi.Moonshot (网页版)"` |
| Gemini Web | `"Gemini (Web)"` | `"Gemini (网页版)"` |

**Sources:** [src/_locales/en/main.json:73-164](), [src/_locales/zh-hans/main.json:73-168]()

### Extended Model Contexts (zh-hans)

The Simplified Chinese translation includes specific keys for various model variants used in the provider registry:
*   `"Kimi.Moonshot (网页版, 100k)"` [src/_locales/zh-hans/main.json:166]()
*   `"ChatGLM (GLM4Air, 性价比, 128k)"` [src/_locales/zh-hans/main.json:163]()
*   `"ChatGLM (Emohaa, 专业情绪咨询)"` [src/_locales/zh-hans/main.json:167]()

---

