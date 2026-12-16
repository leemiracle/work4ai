<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 14 Internationalization · fetched 2026-11-13 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/i18n/index.ts](src/lib/i18n/index.ts)
- [src/lib/i18n/locales/languages.json](src/lib/i18n/locales/languages.json)

</details>



## Purpose and scope

Open WebUI’s internationalization (i18n) layer connects a registry of locale codes and display names to translation resources loaded through `i18next`. The frontend exposes language changes through a Svelte store and synchronizes the selected locale with date formatting and the document’s `lang` attribute. This page gives a high-level map; see [Translation System Architecture](#14.1), [Supported Locales](#14.2), and [Variable Interpolation in Translations](#14.3) for details. [src/lib/i18n/index.ts:1-23]()

Sources: [src/lib/i18n/index.ts:1-23](), [src/lib/i18n/index.ts:40-57]()

## System at a glance

Locale selection, resource loading, and frontend updates are coordinated in `src/lib/i18n/index.ts`. The locale registry is maintained separately in `src/lib/i18n/locales/languages.json`; it provides the codes and user-facing titles used by the i18n system. [src/lib/i18n/index.ts:10-23](), [src/lib/i18n/locales/languages.json:1-258]()

Title: "Locale registry and translation resource loading"
```mermaid
flowchart LR
    human["Available language choices"] --> registry["languages.json"]
    registry --> codes["languageCodes"]
    codes --> normalize["toBundleCode()"]
    normalize --> init["initI18n()"]
    init --> loader["loadResource()"]
    loader --> bundled["loadBundledResource()"]
    bundled --> json["locales/{language}/translation.json"]
```

Sources: [src/lib/i18n/locales/languages.json:1-258](), [src/lib/i18n/index.ts:10-23](), [src/lib/i18n/index.ts:77-119]()

Title: "Language selection and frontend synchronization"
```mermaid
flowchart LR
    human["User selects a language"] --> change["changeLanguage()"]
    change --> normalize["toBundleCode()"]
    normalize --> i18next["i18next.changeLanguage()"]
    i18next --> store["createI18nStore()"]
    store --> dayjs["dayjs.locale()"]
    store --> document["document.documentElement lang"]
    store --> ui["Svelte subscribers"]
```

Sources: [src/lib/i18n/index.ts:40-57](), [src/lib/i18n/index.ts:77-88](), [src/lib/i18n/index.ts:125-134]()

## Locale resources and selection

The locale registry contains locale codes paired with display titles. `initI18n()` configures detection from the `lang` query parameter, local storage, an optional default locale, and the browser; it also configures English (`en-US`) as the default fallback and French (`fr`) to fall back to `fr-FR`. `toBundleCode()` maps detected or requested language codes to available bundle codes. [src/lib/i18n/locales/languages.json:1-258](), [src/lib/i18n/index.ts:77-119]()

For the locale list and its codes, see [Supported Locales](#14.2). For detection, fallback, and resource-loading details, see [Translation System Architecture](#14.1).

Sources: [src/lib/i18n/locales/languages.json:1-258](), [src/lib/i18n/index.ts:77-119]()

## Translation loading and frontend integration

`loadBundledResource()` dynamically imports a locale’s `translation.json`; `loadResource()` assembles that resource with the `en-US` resource and any configured overrides. The i18n store publishes updates for initialization, resource loading, and language changes. On a language change, it updates the Day.js locale and sets the document’s `lang` attribute. [src/lib/i18n/index.ts:14-23](), [src/lib/i18n/index.ts:40-57]()

For details on JSON resources, loading, overrides, and Svelte integration, see [Translation System Architecture](#14.1).

Sources: [src/lib/i18n/index.ts:14-23](), [src/lib/i18n/index.ts:40-57]()

## Dynamic translation content

The i18next configuration enables interpolation with `escapeValue: false`, noting that Svelte escapes values by default. The supplied code establishes the interpolation configuration but does not specify individual translation placeholders or their usage. [src/lib/i18n/index.ts:111-118]()

For placeholder syntax, pluralization, and related presentation considerations, see [Variable Interpolation in Translations](#14.3).

Sources: [src/lib/i18n/index.ts:111-118]()

---

