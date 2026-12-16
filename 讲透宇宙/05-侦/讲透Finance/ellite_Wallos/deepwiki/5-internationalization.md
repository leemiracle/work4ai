<!-- source: DeepWiki mcp.deepwiki.com · repo ellite/Wallos · page 5 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [includes/i18n/ar.php](includes/i18n/ar.php)
- [includes/i18n/de.php](includes/i18n/de.php)
- [includes/i18n/en.php](includes/i18n/en.php)
- [includes/i18n/languages.php](includes/i18n/languages.php)
- [scripts/i18n/ar.js](scripts/i18n/ar.js)
- [scripts/i18n/hu.js](scripts/i18n/hu.js)
- [scripts/i18n/ro.js](scripts/i18n/ro.js)

</details>



This document describes the internationalization (I18N) system in Wallos, which enables the application to support multiple languages. For information about specific translation implementations, see [Server-side Translations](#5.1) and [Client-side Translations](#5.2).

## Overview

The Wallos internationalization system is designed to support a wide range of languages through a dual-layer implementation:

1.  **Server-side translations**: Using PHP associative arrays for content rendered on the server.
2.  **Client-side translations**: Using JavaScript objects for dynamic content handled in the browser, such as toast notifications and confirmation dialogs.

This approach ensures that all text elements throughout the application can be presented in the user's preferred language regardless of where the content is generated.

### System Architecture

The following diagram illustrates the relationship between the language configuration, the selection logic, and the localized resources.

```mermaid
graph TD
    subgraph "Internationalization System"
        direction TB
        I18N["I18N System"] --> Server["Server-side I18N"]
        I18N --> Client["Client-side I18N"]
        
        Server --> PHPArrays["PHP $i18n Arrays"]
        Client --> JSObjects["JavaScript i18n Objects"]
        
        PHPArrays --> LangConfig["languages.php"]
        PHPArrays --> ServerLangFiles["Language Files<br>(en.php, de.php, ar.php, etc.)"]
        
        JSObjects --> ClientLangFiles["JS Language Files<br>(ro.js, hu.js, ar.js, etc.)"]
        
        LangConfig --> LangSelection["getlang.php<br>Language Selection"]
        
        LangSelection --> Cookie["$_COOKIE['language']"]
        LangSelection --> Fallback["English (en) Fallback"]
    end
    
    User((User)) --> Cookie
    WebUI["Web Interface"] --> I18N
    I18N --> WebUI
```

Sources: [includes/i18n/languages.php:3-34](), [includes/i18n/en.php:3-200](), [scripts/i18n/ar.js:1-53]()

## Supported Languages

Wallos supports over 30 languages. All supported languages are defined in `languages.php` with their display name and text direction (LTR or RTL).

| Language Code | Language Name | Direction |
| :--- | :--- | :--- |
| `en` | English | ltr |
| `ar` | العربية | rtl |
| `de` | Deutsch | ltr |
| `es` | Español | ltr |
| `fr` | Français | ltr |
| `ja` | 日本語 | ltr |
| `ru` | Русский | ltr |
| `zh_cn` | 简体中文 | ltr |

The system also includes a migration path and correction mapping for language codes in the `$langname_corrections` array, such as correcting legacy `jp` to the standard ISO code `ja`.

Sources: [includes/i18n/languages.php:3-38]()

## Translation Flow

The translation process follows a standardized path from keys to translated text, depending on the execution context:

```mermaid
sequenceDiagram
    participant UI as "Web Interface"
    participant GL as "getlang.php"
    participant PHP as "Server-side (PHP)"
    participant JS as "Client-side (JS)"
    
    UI->>GL: Request page with Language Cookie
    GL->>GL: Resolve $lang (checks corrections)
    
    alt Server Rendering
        PHP->>PHP: Load includes/i18n/{$lang}.php
        PHP->>PHP: translate(key, $i18n)
        PHP-->>UI: HTML with translated strings
    else Client Interaction
        UI->>JS: Load scripts/i18n/{$lang}.js
        JS->>JS: Access i18n[key]
        JS-->>UI: Update DOM/Toasts
    end
```

Sources: [includes/i18n/languages.php:35-38]()

## Server-side Translations

Server-side translations are implemented using PHP associative arrays named `$i18n` stored in language-specific files within `includes/i18n/`. Each language file contains the same set of keys to maintain consistency across the UI.

### Translation Logic
The translation system utilizes a fallback mechanism. If a key is missing in the user's selected language file, the system is designed to fall back to the English (`en.php`) version to ensure the UI remains functional.

For details, see [Server-side Translations](#5.1).

Sources: [includes/i18n/en.php:3-100](), [includes/i18n/de.php:3-100]()

## Client-side Translations

Client-side translations use JavaScript objects to provide translations for dynamic content. These are essential for interactive elements like the subscription deletion confirmation or network error messages.

### JavaScript Translation Structure
Client-side language files in `scripts/i18n/` define a global `i18n` object:

```javascript
let i18n = {
  subscription_deleted: "تم حذف الاشتراك",
  confirm_delete_subscription: "هل أنت متأكد من رغبتك في حذف هذا الاشتراك؟",
  // ...
}
```

For details, see [Client-side Translations](#5.2).

Sources: [scripts/i18n/ar.js:1-10](), [scripts/i18n/hu.js:1-10]()

## Language Resolution

The system determines the active language via the following hierarchy:

1.  **Cookie Check**: Retrieves the language code from `$_COOKIE['language']`.
2.  **Correction Mapping**: Applies mappings from `$langname_corrections` in `languages.php`.
3.  **Validation**: Checks if the resolved code exists as a key in the `$languages` array.
4.  **Fallback**: Defaults to `en` (English) if no valid selection is found or the cookie is absent.

Sources: [includes/i18n/languages.php:3-38]()

## Code Entity Mapping

This diagram associates translation system concepts with specific code entities and variables.

```mermaid
graph LR
    subgraph "Code Entity Space"
        VAR_I18N["$i18n (PHP Array)"]
        JS_I18N["i18n (JS Object)"]
        VAR_LANGS["$languages (Array)"]
        VAR_CORR["$langname_corrections"]
        FILE_LANGS["languages.php"]
    end

    subgraph "Natural Language Space"
        TR_STR["Translated String"]
        KEY["Translation Key"]
        ISO["ISO Language Code"]
        DIR["Text Direction (ltr/rtl)"]
    end

    KEY --> VAR_I18N
    KEY --> JS_I18N
    VAR_I18N --> TR_STR
    JS_I18N --> TR_STR
    ISO --> VAR_LANGS
    VAR_LANGS --> FILE_LANGS
    ISO --> VAR_CORR
    VAR_LANGS --> DIR
```

Sources: [includes/i18n/languages.php:3-38](), [includes/i18n/en.php:3-15](), [scripts/i18n/ro.js:1-10]()

---

