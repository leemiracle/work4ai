<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 13 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TRANSLATIONS.md](TRANSLATIONS.md)
- [apps/web/src/i18n/index.tsx](apps/web/src/i18n/index.tsx)
- [apps/web/src/i18n/locales/ar.ts](apps/web/src/i18n/locales/ar.ts)
- [apps/web/src/i18n/locales/de.ts](apps/web/src/i18n/locales/de.ts)
- [apps/web/src/i18n/locales/en.ts](apps/web/src/i18n/locales/en.ts)
- [apps/web/src/i18n/locales/es-ES.ts](apps/web/src/i18n/locales/es-ES.ts)
- [apps/web/src/i18n/locales/fa.ts](apps/web/src/i18n/locales/fa.ts)
- [apps/web/src/i18n/locales/hu.ts](apps/web/src/i18n/locales/hu.ts)
- [apps/web/src/i18n/locales/ja.ts](apps/web/src/i18n/locales/ja.ts)
- [apps/web/src/i18n/locales/ko.ts](apps/web/src/i18n/locales/ko.ts)
- [apps/web/src/i18n/locales/pl.ts](apps/web/src/i18n/locales/pl.ts)
- [apps/web/src/i18n/locales/pt-BR.ts](apps/web/src/i18n/locales/pt-BR.ts)
- [apps/web/src/i18n/locales/ru.ts](apps/web/src/i18n/locales/ru.ts)
- [apps/web/src/i18n/locales/tr.ts](apps/web/src/i18n/locales/tr.ts)
- [apps/web/src/i18n/locales/zh-CN.ts](apps/web/src/i18n/locales/zh-CN.ts)
- [apps/web/src/i18n/locales/zh-TW.ts](apps/web/src/i18n/locales/zh-TW.ts)
- [apps/web/src/i18n/types.ts](apps/web/src/i18n/types.ts)
- [apps/web/tests/i18n/locales.test.ts](apps/web/tests/i18n/locales.test.ts)

</details>



The Open Design internationalization (i18n) system enables a multi-lingual user interface supporting 19 locales. It is implemented as a React provider-based system that offers locale detection, a flat-key translation dictionary model, and support for Right-to-Left (RTL) languages.

## System Overview

At the core of Open Design's i18n system is the `I18nProvider` React component, which manages the current locale and supplies translation utilities to the UI via React hooks. Instead of deeply nested translation objects, the system uses a flat, dot-namespaced key interface to simplify type checking and translation management.

### Primary Elements

- **`I18nProvider`**: Manages the application's locale and translation state and provides context to all components [apps/web/src/i18n/index.tsx:157-201]().
- **`Dict` Interface**: Defines a comprehensive flat-key structure for translation strings, ensuring that missing keys raise TypeScript errors and improving developer clarity [apps/web/src/i18n/types.ts:32-201]().
- **Locale Detection**: The system detects the locale based on the following priority: explicit user choice saved in `localStorage` (under the key `open-design:locale`), desktop host OS locale (injected from environment), and finally `navigator.languages` from the browser [apps/web/src/i18n/index.tsx:114-140]().

### Supported Locales

Open Design supports the following 19 locales, identified by their standard BCP-47 codes:

`'en'`, `'id'`, `'de'`, `'zh-CN'`, `'zh-TW'`, `'pt-BR'`, `'es-ES'`, `'ru'`, `'fa'`, `'ar'`, `'ja'`, `'ko'`, `'pl'`, `'hu'`, `'fr'`, `'uk'`, `'tr'`, `'th'`, `'it'`

These locales are declared both as a union type and as an array constant in the type system, alongside a `LOCALE_LABEL` mapping that provides user-friendly labels used throughout the UI [apps/web/src/i18n/types.ts:3-27]().

| Feature                           | Implementation Details |
|----------------------------------|-----------------------|
| **RTL Support**                  | Locales `ar` (Arabic) and `fa` (Persian) are treated as Right-to-Left languages. The `<html>` element's `dir` attribute is set dynamically to `rtl` based on these locales, using the `RTL_LOCALES` constant [apps/web/src/i18n/index.tsx:155-169](). |
| **Translation Interpolation**    | The translation function `t()` supports interpolation with `{name}` syntax, allowing dynamic insertion of variables like balance amounts or usernames in translated strings [apps/web/src/i18n/index.tsx:183-191](). |
| **Fallback Hierarchy**            | When a translation key is missing from the selected locale's dictionary, the system falls back to English (`en`) as the default language [apps/web/src/i18n/index.tsx:185-186](). |

### Concept-to-Code Translation Flow

This diagram illustrates the flow mapping between user environment locales, locale detection logic, translation dictionary files, and the UI translation usage:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        EN["English (en)"]
        AR["Arabic (ar)"]
        ZHCN["Simplified Chinese (zh-CN)"]
        FA["Persian (fa)"]
    end

    subgraph "Code_Entity_Space"
        LS["localStorage (open-design:locale)"]
        OS["Desktop OS locale (readDesktopHostOsLocale())"]
        NAV["Browser navigator.languages"]
        DI["detectInitialLocale()"]
        I18nP["I18nProvider"]
        DICT["Dict Interface TypeScript"]
        UT["useT Hook"]
        HTMLELM["<html> lang and dir attributes"]

        subgraph "Locale_Files"
            EN_FILE["locales/en.ts"]
            AR_FILE["locales/ar.ts"]
            ZHCN_FILE["locales/zh-CN.ts"]
            FA_FILE["locales/fa.ts"]
        end
    end

    LS --> DI
    OS --> DI
    NAV --> DI
    DI --> I18nP
    EN_FILE & AR_FILE & ZHCN_FILE & FA_FILE --> I18nP
    I18nP -.-> UT
    UT --> DICT
    I18nP --> HTMLELM
    EN --> EN_FILE
    AR --> AR_FILE
    ZHCN --> ZHCN_FILE
    FA --> FA_FILE
```

Sources: [apps/web/src/i18n/index.tsx:39-140](), [apps/web/src/i18n/types.ts:3-31]()

---

## Type System & Hooks

Translations are strictly typed via the `Dict` interface, ensuring every translation key is defined for each locale at build time. This enforces consistency and helps catch missing or incorrect keys during development.

### Key Hooks

- `useI18n()`: Returns the full i18n context, including the current `locale`, a `setLocale` function to change the language, and the translation function `t` [apps/web/src/i18n/index.tsx:204-215]().
- `useT()`: A lightweight hook returning only the `t` translation function for components that only need to translate strings without changing language state [apps/web/src/i18n/index.tsx:217-220]().

For detailed technical information on the type system, provider implementation, and locale detection logic, see the child page [i18n Type System & Provider](#13.1).

---

## Content Translation & Locale Files

Each supported locale is implemented as a separate TypeScript dictionary file under `apps/web/src/i18n/locales/`. Each file exports a `Dict` object comprising flat keys mapping to localized strings:

- The English locale (`en.ts`) serves as the canonical, base dictionary and includes all keys [apps/web/src/i18n/locales/en.ts:3-104]().
- Other locales implement their own dictionaries that spread the English base and selectively override specific keys for translation. For example, `zh-CN.ts`, `ru.ts`, and `fa.ts` override relevant keys as needed [apps/web/src/i18n/locales/zh-CN.ts:3-148](), [apps/web/src/i18n/locales/ru.ts:3-101](), [apps/web/src/i18n/locales/fa.ts:3-104]().

### Translation Inheritance Diagram

This diagram maps natural language dictionaries to their corresponding code modules, illustrating the base-and-override inheritance structure:

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_EN["English"]
        NL_ZH["Simplified Chinese"]
        NL_RU["Russian"]
        NL_FA["Persian"]
    end

    subgraph "Code_Entity_Space"
        subgraph "Base_Dictionary"
        EN["locales/en.ts (base canonical)"]
        end

        subgraph "Localized_Dictionaries"
        ZHCN["locales/zh-CN.ts"]
        RU["locales/ru.ts"]
        FA["locales/fa.ts"]
        end
    end

    NL_EN --> EN
    NL_ZH --> ZHCN
    NL_RU --> RU
    NL_FA --> FA

    EN -->|"spread ...en" | ZHCN
    EN -->|"spread ...en" | RU
    EN -->|"spread ...en" | FA

    ZHCN -.->|Overrides keys like "common.cancel" with Chinese translations| ZHCN_KEYS["Overrides keys"]
    RU -.->|Overrides keys like "common.cancel" with Russian translations| RU_KEYS["Overrides keys"]
    FA -.->|Overrides keys like "common.cancel" with Persian translations| FA_KEYS["Overrides keys"]
```

Detailed guidelines for adding new translation keys and locales are documented in `TRANSLATIONS.md` [TRANSLATIONS.md:58-110]().

For comprehensive details on the locale files, variable interpolation, CJK font fallbacks, plugin-content localization, and the translation workflow, see the child page [Locale Files & Content Translations](#13.2).

---

## Localized Documentation

The repository includes localized documentation under `docs/i18n/` that complements the UI translations by providing guides, contributing instructions, and changelogs in several languages, leveraging the same i18n dictionary infrastructure for consistency.

---

## Summary

Open Design's internationalization system integrates:

- A **flat-key `Dict` interface** for type-safe and maintainable translations.
- **19 supported locales**, ranging from English and European languages to East Asian and RTL languages.
- An **`I18nProvider` React context** and hooks for localized string access and locale management.
- **Locale detection strategy** based on user settings, host OS, and browser context.
- **RTL support** for Persian and Arabic locales.
- **Content translation files** using an inheritance pattern from a canonical English base.
- **Localized documentation** alongside the UI for comprehensive multi-language support.

This system enables scalable, maintainable multilingual user experience for Open Design.

---

### Child Pages for Details

- See [i18n Type System & Provider](#13.1) for technical details on the type definitions, provider implementation, hooks, and locale detection logic.
- See [Locale Files & Content Translations](#13.2) for detailed insights on the locale dictionary files, translation inheritance, interpolation, plugin-content localization, and documentation localization.

---

Sources:  
- [apps/web/src/i18n/types.ts:1-201]()  
- [apps/web/src/i18n/index.tsx:1-220]()  
- [apps/web/src/i18n/locales/en.ts:1-104]()  
- [apps/web/src/i18n/locales/zh-CN.ts:1-148]()  
- [apps/web/src/i18n/locales/zh-TW.ts:1-142]()  
- [apps/web/src/i18n/locales/ru.ts:1-101]()  
- [apps/web/src/i18n/locales/fa.ts:1-104]()  
- [apps/web/src/i18n/locales/pt-BR.ts:1-101]()  
- [apps/web/src/i18n/locales/ja.ts:1-117]()  
- [apps/web/src/i18n/locales/es-ES.ts:1-101]()  
- [apps/web/src/i18n/locales/de.ts:1-100]()  
- [apps/web/src/i18n/locales/ko.ts:1-117]()  
- [apps/web/src/i18n/locales/hu.ts:1-101]()  
- [TRANSLATIONS.md:1-125]()

---

