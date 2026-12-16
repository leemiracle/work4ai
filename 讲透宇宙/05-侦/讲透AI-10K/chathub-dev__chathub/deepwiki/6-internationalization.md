<!-- source: DeepWiki mcp.deepwiki.com · repo chathub-dev/chathub · page 6 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_locales/en/messages.json](_locales/en/messages.json)
- [_locales/zh_CN/messages.json](_locales/zh_CN/messages.json)
- [src/app/components/Chat/ErrorAction.tsx](src/app/components/Chat/ErrorAction.tsx)
- [src/app/components/Page.tsx](src/app/components/Page.tsx)
- [src/app/components/Premium/DiscountBadge.tsx](src/app/components/Premium/DiscountBadge.tsx)
- [src/app/i18n/locales/japanese.json](src/app/i18n/locales/japanese.json)
- [src/app/i18n/locales/simplified-chinese.json](src/app/i18n/locales/simplified-chinese.json)
- [src/utils/errors.ts](src/utils/errors.ts)

</details>



This document covers the internationalization (i18n) system in ChatHub, which enables the application to support multiple languages and provide a localized user experience. The internationalization system handles the translation of user interface elements, error messages, and Chrome extension metadata.

For information on error handling specifically, see [Error Handling System](#6.1).

## Architecture Overview

The ChatHub internationalization system is built on the react-i18next library, which provides React bindings for the i18next internationalization framework. The system consists of translation resources stored in JSON files, and components that use the `useTranslation` hook to access translations.

```mermaid
graph TD
    subgraph "Internationalization System"
        i18nConfig["i18n Configuration"]
        reactI18next["react-i18next Library"]
        useTranslationHook["useTranslation Hook"]
        
        i18nConfig --> reactI18next
        reactI18next --> useTranslationHook
    end
    
    subgraph "Translation Resources"
        localeFiles["Application UI Locale Files"]
        chromeLocales["Chrome Extension Locale Files"]
        
        localeFiles --> japaneseJSON["japanese.json"]
        localeFiles --> simplifiedChineseJSON["simplified-chinese.json"]
        localeFiles --> otherLocales["Other Language Files"]
        
        chromeLocales --> enMessages["en/messages.json"]
        chromeLocales --> zhCNMessages["zh_CN/messages.json"]
    end
    
    subgraph "UI Components"
        errorAction["ErrorAction Component"]
        discountBadge["DiscountBadge Component"]
        otherComponents["Other UI Components"]
    end
    
    useTranslationHook --> errorAction
    useTranslationHook --> discountBadge
    useTranslationHook --> otherComponents
    
    i18nConfig --> localeFiles
    i18nConfig --> chromeLocales
```

Sources: [src/app/components/Chat/ErrorAction.tsx:2](), [src/app/components/Premium/DiscountBadge.tsx:2]()

## Translation Resources

### Application UI Translations

The main translation resources for the application UI are stored as JSON files in the `src/app/i18n/locales/` directory. Each file contains key-value pairs where:
- Keys are consistent identifiers across all language files
- Values are the translated strings for the specific language

Here's a sample structure of these files:

| JSON Key | English (Default) | Japanese | Simplified Chinese |
|----------|-------------------|----------|-------------------|
| "Settings" | "Settings" | "設定" | "设置" |
| "Save" | "Save" | "保存する" | "保存" |
| "Cancel" | "Cancel" | "キャンセル" | "取消" |

Sources: [src/app/i18n/locales/japanese.json](), [src/app/i18n/locales/simplified-chinese.json]()

### Chrome Extension Localization

In addition to the application UI translations, ChatHub also uses Chrome's extension localization API for extension metadata. These translations are stored in the `_locales/` directory with subdirectories for each supported language.

Each language directory contains a `messages.json` file with the following structure:

```json
{
  "appName": {
    "message": "ChatHub - All-in-one chatbot client"
  },
  "appDesc": {
    "message": "Use ChatGPT, Bing, Bard, Claude and more chatbots simultaneously"
  }
}
```

Sources: [_locales/en/messages.json](), [_locales/zh_CN/messages.json]()

## Using Translations in Components

Components in ChatHub access translations using the `useTranslation` hook from react-i18next. This hook provides a translation function (typically named `t`) that translates strings based on the current language.

```mermaid
sequenceDiagram
    participant Component as "UI Component"
    participant Hook as "useTranslation Hook"
    participant System as "i18n System"
    participant Files as "Locale Files"
    
    Component->>Hook: Call useTranslation()
    Hook->>System: Request translation function
    System->>Files: Load current language file
    Files-->>System: Return translations
    System-->>Hook: Return translation function (t)
    Hook-->>Component: Return t function
    Component->>Component: Render with t("key")
```

Here's a simplified example of how components use the translation system:

```tsx
import { useTranslation } from 'react-i18next'

// Inside a component
const { t } = useTranslation()
return <button>{t('Save')}</button>
```

Sources: [src/app/components/Premium/DiscountBadge.tsx:4-9]()

## Error Message Translation

The error handling system in ChatHub uses internationalization to display error messages in the user's preferred language. The `ErrorAction` component is responsible for rendering appropriate error messages and action buttons based on error codes.

```mermaid
graph TD
    subgraph "Error Handling and Translation"
        chatError["ChatError Object"] --> errorCode["ErrorCode Enum"]
        errorCode --> errorAction["ErrorAction Component"]
        errorAction --> translationHook["useTranslation Hook"]
        translationHook --> translatedMessage["Translated Error Message/Button"]
    end
```

The `ErrorAction` component uses the error code to determine which message to display and then uses the translation function to translate that message.

For example, when handling a network error:

```tsx
if (error.code === ErrorCode.NETWORK_ERROR) {
  return (
    <div>
      <p className="ml-2 text-secondary-text text-sm">{t('Please check your network connection')}</p>
    </div>
  )
}
```

Sources: [src/app/components/Chat/ErrorAction.tsx:52-54](), [src/app/components/Chat/ErrorAction.tsx:178-187](), [src/utils/errors.ts:1-37]()

## Supported Languages

Based on the provided files, ChatHub currently supports the following languages:

1. English (default)
2. Japanese
3. Simplified Chinese

Additional languages may be supported in the actual application beyond what's shown in the provided files.

Sources: [src/app/i18n/locales/japanese.json](), [src/app/i18n/locales/simplified-chinese.json](), [_locales/en/messages.json](), [_locales/zh_CN/messages.json]()

## Common Translation Keys

The application uses a consistent set of translation keys across different components. Here are some of the most frequently used translation keys:

| Key | Purpose |
|-----|---------|
| "Settings" | Used for the settings page and menu items |
| "Save" | Used on save buttons |
| "Cancel" | Used on cancel buttons |
| "Login to X" | Used for login prompts to different services |
| "Please check your network connection" | Used for network error messages |

This consistent use of translation keys ensures that UI elements maintain the same terminology across the application.

Sources: [src/app/i18n/locales/japanese.json](), [src/app/i18n/locales/simplified-chinese.json]()

## Adding New Translations

To add a new language to ChatHub:

1. Create a new JSON file in the `src/app/i18n/locales/` directory named after the language (e.g., `french.json`)
2. Copy the key structure from an existing language file
3. Translate all values to the new language
4. For Chrome extension metadata, create a new directory in `_locales/` with the appropriate language code and add a `messages.json` file

Similarly, to add a new translatable string to the application:

1. Add the string key and default translation to all language files
2. Use the translation key in components with the `t` function

## Language Selection

While the specific UI for language selection isn't visible in the provided files, it can be presumed that users can select their preferred language in the application settings. The selected language is then stored in the application state and persists across sessions.

Sources: [src/app/i18n/locales/japanese.json:90](), [src/app/i18n/locales/simplified-chinese.json:90]()

---

