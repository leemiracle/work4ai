<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 13 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/_rss-allowed-domains.js](api/_rss-allowed-domains.js)
- [api/rss-proxy.js](api/rss-proxy.js)
- [public/offline.html](public/offline.html)
- [scripts/shared/rss-allowed-domains.json](scripts/shared/rss-allowed-domains.json)
- [scripts/shared/source-tiers.json](scripts/shared/source-tiers.json)
- [scripts/sync-offline-translations.mjs](scripts/sync-offline-translations.mjs)
- [scripts/translate-locales.mjs](scripts/translate-locales.mjs)
- [server/worldmonitor/news/v1/_feeds.ts](server/worldmonitor/news/v1/_feeds.ts)
- [shared/rss-allowed-domains.json](shared/rss-allowed-domains.json)
- [shared/source-tiers.json](shared/source-tiers.json)
- [src/config/feeds.ts](src/config/feeds.ts)
- [src/locales/ar.json](src/locales/ar.json)
- [src/locales/de.json](src/locales/de.json)
- [src/locales/el.json](src/locales/el.json)
- [src/locales/en.json](src/locales/en.json)
- [src/locales/es.json](src/locales/es.json)
- [src/locales/fr.json](src/locales/fr.json)
- [src/locales/it.json](src/locales/it.json)
- [src/locales/ja.json](src/locales/ja.json)
- [src/locales/nl.json](src/locales/nl.json)
- [src/locales/pl.json](src/locales/pl.json)
- [src/locales/pt.json](src/locales/pt.json)
- [src/locales/ru.json](src/locales/ru.json)
- [src/locales/sv.json](src/locales/sv.json)
- [src/locales/th.json](src/locales/th.json)
- [src/locales/tr.json](src/locales/tr.json)
- [src/locales/vi.json](src/locales/vi.json)
- [src/locales/zh.json](src/locales/zh.json)
- [src/services/i18n.ts](src/services/i18n.ts)

</details>



This page documents the i18n system: the locale file structure, supported languages, service initialization, and the `t()` lookup function. It also covers Arabic RTL support, the translation workflow, and how regional feeds are handled in the news system.

---

## Overview

The application uses [i18next](https://www.i18next.com/) with the `i18next-browser-languagedetector` plugin. English is bundled eagerly at build time and serves as the fallback locale. All other languages are lazy-loaded on demand. The i18n system is designed to handle geopolitical nuances, such as state-affiliated media risk profiles and region-specific news feeds.

---

## Supported Languages

The `src/locales/` directory contains one JSON file per language. The system supports 12+ primary languages.

| Code | Language | Script | Direction | File Path |
|------|----------|--------|-----------|-----------|
| `en` | English | Latin | LTR | [src/locales/en.json:1-5]() |
| `fr` | French | Latin | LTR | [src/locales/fr.json:1-5]() |
| `de` | German | Latin | LTR | [src/locales/de.json:1-5]() |
| `es` | Spanish | Latin | LTR | [src/locales/es.json:1-5]() |
| `it` | Italian | Latin | LTR | [src/locales/it.json:1-5]() |
| `pl` | Polish | Latin | LTR | [src/locales/pl.json:1-5]() |
| `pt` | Portuguese | Latin | LTR | [src/locales/pt.json:1-5]() |
| `nl` | Dutch | Latin | LTR | [src/locales/nl.json:1-5]() |
| `sv` | Swedish | Latin | LTR | [src/locales/sv.json:1-5]() |
| `ru` | Russian | Cyrillic | LTR | [src/locales/ru.json:1-5]() |
| `ar` | Arabic | Arabic | **RTL** | [src/locales/ar.json:1-5]() |
| `zh` | Chinese | Han | LTR | [src/locales/zh.json:1-5]() |

**Sources:** [src/locales/en.json:1-5](), [src/locales/fr.json:1-5](), [src/locales/sv.json:1-5](), [src/locales/pt.json:1-5](), [src/locales/nl.json:1-5](), [src/locales/it.json:1-5](), [src/locales/es.json:1-5](), [src/locales/ar.json:1-5](), [src/locales/pl.json:1-5]()

---

## Locale File Structure

Each locale file is a single JSON object. The keys represent namespaces for different UI segments.

**Top-level namespace map:**

| Namespace | Purpose |
|-----------|---------|
| `shell` | Application title and metadata [src/locales/en.json:2-8]() |
| `widgets` | AI Widget Builder strings and examples [src/locales/en.json:9-70]() |
| `countryBrief` | Country intelligence modal strings, levels, and trends [src/locales/en.json:71-166]() |
| `panels` | Panel display names (e.g., `strategicPosture`, `cii`) [src/locales/nl.json:2-109]() |
| `commands` | Command palette categories and tips [src/locales/nl.json:110-196]() |

**Diagram: Locale File Namespace Hierarchy**

```mermaid
graph TD
  enJson["src/locales/en.json"]

  enJson --> NS_shell["shell"]
  enJson --> NS_widgets["widgets"]
  enJson --> NS_countryBrief["countryBrief"]
  enJson --> NS_panels["panels"]
  enJson --> NS_commands["commands"]

  NS_widgets --> W_examples["examples"]
  NS_widgets --> W_pro["proExamples"]

  NS_countryBrief --> CB_signals["signals"]
  NS_countryBrief --> CB_infra["infra"]
  NS_countryBrief --> CB_levels["levels"]
  NS_countryBrief --> CB_china["china"]

  NS_commands --> CMD_tips["tips"]
  NS_commands --> CMD_labels["labels"]
```

**Sources:** [src/locales/en.json:1-166](), [src/locales/nl.json:2-196](), [src/locales/fr.json:2-170]()

---

## Service Initialization & Data Flow

The i18n system manages the transition from natural language selection to code-level string resolution.

**Diagram: Language Space to Code Entity Space Mapping**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserSelect["User selects 'Français'"]
        BrowserLang["navigator.language (e.g. 'nl-BE')"]
    end

    subgraph "Code Entity Space"
        I18nSvc["src/services/i18n.ts"]
        LangDetector["i18next-browser-languagedetector"]
        T_Fn["t() function"]
        JsonRes["src/locales/fr.json"]
        
        subgraph "UI Consumption"
            PanelComp["Panel.tsx"]
            BriefModal["CountryBriefModal.tsx"]
        end
    end

    UserSelect --> I18nSvc
    BrowserLang --> LangDetector
    LangDetector --> I18nSvc
    I18nSvc -->|"Dynamic Import"| JsonRes
    JsonRes --> T_Fn
    T_Fn -->|"t('panels.liveNews')"| PanelComp
    T_Fn -->|"t('countryBrief.identifying')"| BriefModal
```

**Sources:** [src/locales/fr.json:3-3](), [src/locales/nl.json:2-109](), [src/locales/en.json:72-72]()

---

## Geopolitical Localization & News Feeds

Localization extends beyond UI strings into data sourcing. The news system uses locale-aware RSS queries to ensure high-quality regional coverage.

### Regional News Feeds
The `VARIANT_FEEDS` configuration uses `gnLocale` to target specific Google News editions for regional publishers [server/worldmonitor/news/v1/_feeds.ts:15-16]().
- **German:** `Tagesschau` uses `lang: 'de'` [server/worldmonitor/news/v1/_feeds.ts:45-45]().
- **Hungarian:** Feeds like `Telex` and `Index.hu` are tagged with `lang: 'hu'` [server/worldmonitor/news/v1/_feeds.ts:50-57]().
- **Arabic:** `BBC Persian` is tagged with `lang: 'fa'` [server/worldmonitor/news/v1/_feeds.ts:69-69]().

### Propaganda Risk Classification
The system tracks `PropagandaRisk` levels for international sources [src/config/feeds.ts:111-122]().
- **High Risk:** State-controlled media like `Xinhua` (China) and `TASS` (Russia) [src/config/feeds.ts:126-127]().
- **Medium Risk:** State-affiliated sources like `Al Jazeera` (Qatar) [src/config/feeds.ts:138-138]().

**Diagram: News Source Localization Flow**

```mermaid
flowchart LR
    subgraph "Source Configuration"
        FeedsTS["src/config/feeds.ts"]
        ServerFeeds["server/worldmonitor/news/v1/_feeds.ts"]
    end

    subgraph "Processing"
        RssProxy["api/rss-proxy.js"]
        RiskProfile["PropagandaRisk"]
    end

    ServerFeeds -->|"lang: 'de'"| RssProxy
    FeedsTS -->|"SOURCE_PROPAGANDA_RISK"| RiskProfile
    RssProxy -->|"Fetch"| RegionalPublisher["Regional Publisher (e.g. Tagesschau)"]
```

**Sources:** [server/worldmonitor/news/v1/_feeds.ts:15-69](), [src/config/feeds.ts:111-138](), [api/rss-proxy.js:1-90]()

---

## RTL Considerations (Arabic)

Arabic (`ar`) requires layout mirroring. When the `ar` locale is active:
1. `document.documentElement.dir` is set to `rtl`.
2. The UI uses the `ar.json` definitions for specific components like the `instabilityIndex` [src/locales/ar.json:9-9]() and `militaryActivity` [src/locales/ar.json:79-79]().
3. Time strings are localized using the `timeAgo` namespace (e.g., `{{count}}د مضت` for minutes) [src/locales/ar.json:44-44]().

**Sources:** [src/locales/ar.json:9-79]()

---

## Translation Workflow

1. **Interpolation:** Strings use `{{count}}` or `{{country}}` for dynamic data [src/locales/en.json:115-117]().
2. **Pluralization:** Some keys support plural forms, such as `activeDisruptions_one` vs `activeDisruptions_few` in the China snapshot [src/locales/pl.json:154-156]().
3. **Fallback:** If a key is missing in a specific locale (e.g., `it.json`), the system falls back to the definition in `en.json`.

**Sources:** [src/locales/en.json:115-117](), [src/locales/pl.json:154-156]()

---

