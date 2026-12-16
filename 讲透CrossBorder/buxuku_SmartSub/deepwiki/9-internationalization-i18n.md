<!-- source: DeepWiki mcp.deepwiki.com · repo buxuku/SmartSub · page 9 Internationalization (i18n) · fetched 2026-11-17 -->

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/providerManager.ts](main/helpers/providerManager.ts)
- [main/helpers/utils.ts](main/helpers/utils.ts)
- [main/preload.ts](main/preload.ts)
- [main/translate/services/translationProvider.ts](main/translate/services/translationProvider.ts)
- [renderer/components/DeleteModel.tsx](renderer/components/DeleteModel.tsx)
- [renderer/components/settings/CustomLanguageManager.tsx](renderer/components/settings/CustomLanguageManager.tsx)
- [renderer/hooks/useCustomLanguages.ts](renderer/hooks/useCustomLanguages.ts)
- [renderer/pages/[locale]/translateControl.tsx](renderer/pages/[locale]/translateControl.tsx)
- [renderer/pages/_app.tsx](renderer/pages/_app.tsx)
- [renderer/public/locales/en/common.json](renderer/public/locales/en/common.json)
- [renderer/public/locales/en/translateControl.json](renderer/public/locales/en/translateControl.json)
- [renderer/public/locales/zh/common.json](renderer/public/locales/zh/common.json)
- [renderer/public/locales/zh/translateControl.json](renderer/public/locales/zh/translateControl.json)
- [types/provider.ts](types/provider.ts)

</details>



This page details the internationalization (i18n) architecture of SmartSub, covering locale-based routing under `renderer/pages/[locale]`, JSON bundle organization via `next-i18next`, custom language management, and runtime translation handling.

Sources: [renderer/pages/_app.tsx:1-34](), [renderer/hooks/useCustomLanguages.ts:1-37]()

## Locale Routing and Bootstrap

SmartSub uses the Next.js pages router with dynamic locale segments under `renderer/pages/[locale]/`. The application's root component in `renderer/pages/_app.tsx` wraps the UI tree with `appWithTranslation` from `next-i18next`, ensuring locale bundles are loaded according to the active route segment.

```mermaid
graph TD
    User["User Request"] -->|"URL /en/... or /zh/..."| NextRouter["Next.js Router"]
    NextRouter -->|"Route [locale]"| PageComponent["renderer/pages/[locale]/..."]
    PageComponent -->|"AppWrapper"| App["renderer/pages/_app.tsx"]
    App -->|"appWithTranslation"| I18nProvider["next-i18next Provider"]
    I18nProvider -->|"Load Namespaces"| Locales["renderer/public/locales/[locale]/"]
```

Sources: [renderer/pages/_app.tsx:1-34](), [renderer/pages/[locale]/translateControl.tsx:1-21]()

## Locale JSON Bundles and Namespaces

UI translation files are stored as JSON bundles under `renderer/public/locales/`. They are separated by locale codes (such as `en` and `zh`) and feature namespaces (`common`, `settings`, `translateControl`) to optimize bundle delivery and modularity.

```mermaid
graph TD
    subgraph "Locales Root"
        EN["renderer/public/locales/en/"]
        ZH["renderer/public/locales/zh/"]
    end
    subgraph "Namespaces"
        EN --> CommonEN["common.json"]
        EN --> TC_EN["translateControl.json"]
        ZH --> CommonZH["common.json"]
        ZH --> TC_ZH["translateControl.json"]
    end
```

Sources: [renderer/public/locales/en/common.json:1-172](), [renderer/public/locales/zh/common.json:1-217](), [renderer/public/locales/en/translateControl.json:1-79](), [renderer/public/locales/zh/translateControl.json:1-105]()

## Custom Language Management

SmartSub provides a dynamic language extension mechanism through the `useCustomLanguages` hook and `CustomLanguageManager` component. Users can define custom target languages which are sanitized, checked against built-in language codes, and stored in the Electron persistence layer.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Manager as "CustomLanguageManager.tsx"
    participant Hook as "useCustomLanguages.ts"
    participant Store as "Electron Store (getSettings)"
    
    User->>Manager: Add/Remove Custom Language
    Manager->>Hook: Validate & Sanitize
    Hook->>Store: Persist via IPC invoke('setSettings')
    Store->>Hook: Updated Settings
    Hook->>Manager: Render Updated Language List
```

Sources: [renderer/hooks/useCustomLanguages.ts:1-37](), [renderer/components/settings/CustomLanguageManager.tsx:1-251]()

## Adding New Translations and Locales

To introduce a new UI language or expand translation coverage:
1. Create a new locale folder under `renderer/public/locales/<locale_code>/`.
2. Provide the required namespace JSON files (`common.json`, `translateControl.json`, etc.).
3. Register the locale code in validation utilities and configuration mappings where required.

Sources: [renderer/public/locales/en/common.json:73-124](), [renderer/public/locales/zh/common.json:73-124]()

---

