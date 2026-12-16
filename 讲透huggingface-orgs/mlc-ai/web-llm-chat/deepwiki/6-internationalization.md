<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm-chat · page 6 Internationalization · fetched 2026-11-18 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/locales/ar.ts](app/locales/ar.ts)
- [app/locales/bn.ts](app/locales/bn.ts)
- [app/locales/cn.ts](app/locales/cn.ts)
- [app/locales/cs.ts](app/locales/cs.ts)
- [app/locales/de.ts](app/locales/de.ts)
- [app/locales/en.ts](app/locales/en.ts)
- [app/locales/es.ts](app/locales/es.ts)
- [app/locales/id.ts](app/locales/id.ts)
- [app/locales/it.ts](app/locales/it.ts)
- [app/locales/jp.ts](app/locales/jp.ts)
- [app/locales/pt.ts](app/locales/pt.ts)
- [app/locales/ru.ts](app/locales/ru.ts)
- [app/locales/sk.ts](app/locales/sk.ts)
- [app/locales/tr.ts](app/locales/tr.ts)
- [app/locales/tw.ts](app/locales/tw.ts)
- [app/locales/vi.ts](app/locales/vi.ts)

</details>



This document explains the internationalization (i18n) system in the WebLLM Chat application. It covers how the application supports multiple languages through structured translation files, and provides guidance on implementing new translations.

## Architecture

The internationalization system is built around locale files in the `app/locales` directory. Each supported language has its own file containing translations for all UI text in the application.

```mermaid
graph TD
    subgraph "Locale Files"
        EN["en.ts (Base English)"]
        CN["cn.ts (Chinese)"]
        JP["jp.ts (Japanese)"]
        Other["Other Languages..."]
    end

    subgraph "Type System"
        LocaleType["LocaleType<br>Complete Type Definition"]
        PartialLocaleType["PartialLocaleType<br>Allows Partial Implementations"]
    end

    EN --> LocaleType
    LocaleType --> PartialLocaleType
    CN & JP & Other --> PartialLocaleType
```

The English locale file (`en.ts`) serves as the base definition, while other language files can provide complete or partial translations. The type system ensures consistency while allowing flexibility.

Sources: [app/locales/en.ts:1-399]()

## Translation Structure

Each locale file exports an object containing nested properties for different parts of the UI. The translations are organized hierarchically to maintain clarity and structure.

```mermaid
graph TD
    Root["Translation Object"] --> Title["Title"]
    Root --> Subtitle["Subtitle"]
    Root --> Chat["Chat"]
    Root --> Export["Export"]
    Root --> Settings["Settings"]
    Root --> Store["Store"]
    Root --> UI["UI"]
    
    Chat --> ChatSubTitle["SubTitle"]
    Chat --> ChatActions["Actions"]
    Chat --> ChatCommands["Commands"]
    Chat --> ChatInputActions["InputActions"]
    
    Settings --> SettingsTitle["Title"]
    Settings --> SettingsLang["Lang"]
    Settings --> SettingsTheme["Theme"]
    Settings --> SettingsModel["Model"]
```

Here's a simplified example from the English locale file:

```typescript
const en = {
  Title: "WebLLM Chat",
  Subtitle: "AI Models Running in Browser",
  Chat: {
    SubTitle: (count: number) => `${count} messages`,
    Actions: {
      ChatList: "Go To Chat List",
      Export: "Export All Messages as Markdown",
      // ...more actions
    },
    // ...more chat-related translations
  },
  // ...more sections
};

export default en;
```

Sources: [app/locales/en.ts:5-387]()

## Type System

The internationalization system uses TypeScript to ensure type safety and consistency:

```typescript
type DeepPartial<T> = T extends object
  ? {
      [P in keyof T]?: DeepPartial<T[P]>;
    }
  : T;

export type LocaleType = typeof en;
export type PartialLocaleType = DeepPartial<typeof en>;
```

These type definitions allow:

- `LocaleType`: The complete type definition based on the English translations
- `PartialLocaleType`: A flexible type that allows other languages to implement only a subset of translations

This type system ensures that new language implementations maintain structural compatibility while providing the flexibility to implement translations gradually.

Sources: [app/locales/en.ts:391-398](), [app/locales/tw.ts:377-384]()

## Dynamic Translations

Many translations require dynamic content that varies at runtime. The system supports this through function-based translations:

### Simple Parameter Substitution
```typescript
ChatItemCount: (count: number) => `${count} messages`,
```

### Conditional Content
```typescript
Input: (submitKey: string) => {
  var inputHints = `${submitKey} to send`;
  if (submitKey === String(SubmitKey.Enter)) {
    inputHints += ", Shift + Enter to wrap";
  }
  return inputHints + ", / to search prompts, : to use commands";
},
```

### Multiple Parameters
```typescript
ListCount: (builtin: number, custom: number) =>
  `${builtin} built-in, ${custom} user-defined`,
```

These dynamic translations allow UI text to adapt based on application state, user preferences, or data quantities.

Sources: [app/locales/en.ts:10-67](), [app/locales/en.ts:187-188]()

## Supported Languages

The application currently supports the following languages:

| Language | File Path |
|---|---|
| English | app/locales/en.ts |
| Chinese (Simplified) | app/locales/cn.ts |
| Chinese (Traditional) | app/locales/tw.ts |
| Japanese | app/locales/jp.ts |
| German | app/locales/de.ts |
| Spanish | app/locales/es.ts |
| Italian | app/locales/it.ts |
| Turkish | app/locales/tr.ts |
| Czech | app/locales/cs.ts |
| Slovak | app/locales/sk.ts |
| Indonesian | app/locales/id.ts |
| Arabic | app/locales/ar.ts |
| Bengali | app/locales/bn.ts |
| Russian | app/locales/ru.ts |
| Vietnamese | app/locales/vi.ts |
| Portuguese | app/locales/pt.ts |

Sources: All locale files listed in the table

## Adding a New Language

To add a new language:

1. Create a new file in the `app/locales` directory (e.g., `fr.ts` for French)
2. Import the required dependencies
3. Define your translations using the `PartialLocaleType`
4. Export the translations as the default export

```typescript
import { SubmitKey } from "../store/config";
import type { PartialLocaleType } from "./index";

const fr: PartialLocaleType = {
  Title: "WebLLM Chat", // Translated title
  Chat: {
    SubTitle: (count: number) => `${count} messages`, // Translated with count
    // ...more translations
  },
  // ...more sections
};

export default fr;
```

### Important Translation Notes

- The `Lang.Name` property should remain as `"Language"` in all translations as specified in the comments:

```typescript
Lang: {
  Name: "Language", // ATTENTION: if you wanna add a new translation, please do not translate this value, leave it as `Language`
  All: "All Languages", // Translate this normally
},
```

- Pay special attention to dynamic content functions, ensuring they properly handle parameters according to the grammar and syntax of your target language
- Maintain the same property structure as the original English file for compatibility

Sources: [app/locales/en.ts:138-140](), [app/locales/cn.ts:131-134](), [app/locales/es.ts:2-4]()

## Conclusion

This internationalization system provides a flexible framework for supporting multiple languages in the WebLLM Chat application. By using a type-safe approach with partial implementations, the system allows for gradual translation of the interface while maintaining compatibility across all supported languages.

---

