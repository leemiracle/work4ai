<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 9 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/i18n/locales/ar-SA.json](lib/i18n/locales/ar-SA.json)
- [lib/i18n/locales/de-DE.json](lib/i18n/locales/de-DE.json)
- [lib/i18n/locales/en-US.json](lib/i18n/locales/en-US.json)
- [lib/i18n/locales/es-MX.json](lib/i18n/locales/es-MX.json)
- [lib/i18n/locales/fr-FR.json](lib/i18n/locales/fr-FR.json)
- [lib/i18n/locales/ja-JP.json](lib/i18n/locales/ja-JP.json)
- [lib/i18n/locales/ko-KR.json](lib/i18n/locales/ko-KR.json)
- [lib/i18n/locales/pt-BR.json](lib/i18n/locales/pt-BR.json)
- [lib/i18n/locales/ru-RU.json](lib/i18n/locales/ru-RU.json)
- [lib/i18n/locales/vi-VN.json](lib/i18n/locales/vi-VN.json)
- [lib/i18n/locales/zh-CN.json](lib/i18n/locales/zh-CN.json)
- [lib/i18n/locales/zh-TW.json](lib/i18n/locales/zh-TW.json)

</details>



OpenMAIC's internationalization (i18n) system provides multilingual support, enabling the platform to cater to a diverse global audience. This system encompasses user interface translation and the localization of AI-generated classroom content, ensuring both the UI and generated educational materials adapt seamlessly to the selected language.

The i18n framework is organized around a registry of supported locales configured in `lib/i18n/locales.ts` [lib/i18n/locales.ts:1-29](), with each language mapped to detailed JSON translation files located under `lib/i18n/locales/` [lib/i18n/locales/en-US.json:1-150](). These locale files categorize strings by UI functional areas, making it straightforward to manage translations and maintain consistency throughout the platform.

Users can configure their preferred language conveniently, influencing both the UI textual elements and the language of generated classroom content. For guidance on configuring language preferences and user settings, please see [User Profile & Preferences](#8.4).

Sources: [lib/i18n/locales.ts:1-29](), [lib/i18n/locales/en-US.json:1-150]()

---

## Supported Languages

OpenMAIC supports twelve distinct languages/locales, each identified in the system's `supportedLocales` registry [lib/i18n/locales.ts:16-29](). Each entry corresponds to a JSON translation file under `lib/i18n/locales/` [lib/i18n/locales/ru-RU.json:1-12](), implementing structured translations per language.

| Language                 | Code   | Translation File Path              |
|--------------------------|--------|------------------------------------|
| Chinese (Simplified)     | `zh-CN` | `lib/i18n/locales/zh-CN.json`      |
| Chinese (Traditional)    | `zh-TW` | `lib/i18n/locales/zh-TW.json`      |
| English                  | `en-US` | `lib/i18n/locales/en-US.json`      |
| Japanese                 | `ja-JP` | `lib/i18n/locales/ja-JP.json`      |
| Russian                  | `ru-RU` | `lib/i18n/locales/ru-RU.json`      |
| Arabic                   | `ar-SA` | `lib/i18n/locales/ar-SA.json`      |
| Portuguese (Brazil)      | `pt-BR` | `lib/i18n/locales/pt-BR.json`      |
| Korean                   | `ko-KR` | `lib/i18n/locales/ko-KR.json`      |
| Spanish (Mexico)         | `es-MX` | `lib/i18n/locales/es-MX.json`      |
| French                   | `fr-FR` | `lib/i18n/locales/fr-FR.json`      |
| Vietnamese               | `vi-VN` | `lib/i18n/locales/vi-VN.json`      |
| German                   | `de-DE` | `lib/i18n/locales/de-DE.json`      |

The selected language impacts both frontend UI texts and AI-generated content generation prompts. For a detailed list of these languages and instructions on runtime switching, see the child page [Supported Languages](#9.1).

Sources: [lib/i18n/locales.ts:16-29](), [lib/i18n/locales/en-US.json:1-150](), [lib/i18n/locales/ru-RU.json:1-12]()

---

## UI Translation System

The UI Translation system uses a category-based approach. Each locale maps to JSON files containing hierarchical keys representing UI categories or features such as `common`, `home`, `toolbar`, and `export` [lib/i18n/locales/en-US.json:1-90](). 

### Translation Architecture: Natural Language to Code Entities

This diagram illustrates how natural language JSON locale files map to code entities in `lib/i18n/locales.ts` and internal translation categories.

```mermaid
graph TB
    subgraph "Natural Language Space"
        zhCN["lib/i18n/locales/zh-CN.json"]
        enUS["lib/i18n/locales/en-US.json"]
        jaJP["lib/i18n/locales/ja-JP.json"]
        ruRU["lib/i18n/locales/ru-RU.json"]
        arSA["lib/i18n/locales/ar-SA.json"]
        ptBR["lib/i18n/locales/pt-BR.json"]
        koKR["lib/i18n/locales/ko-KR.json"]
        esMX["lib/i18n/locales/es-MX.json"]
        frFR["lib/i18n/locales/fr-FR.json"]
        deDE["lib/i18n/locales/de-DE.json"]
        viVN["lib/i18n/locales/vi-VN.json"]
        zhTW["lib/i18n/locales/zh-TW.json"]
    end

    subgraph "Code Entity Space"
        SupportedLocales["lib/i18n/locales.ts:supportedLocales"]
        
        subgraph "Categories"
            common["common"]
            home["home"]
            toolbar["toolbar"]
            export["export"]
        end
    end

    zhCN -.-> SupportedLocales
    enUS -.-> SupportedLocales
    jaJP -.-> SupportedLocales
    ruRU -.-> SupportedLocales
    arSA -.-> SupportedLocales
    ptBR -.-> SupportedLocales
    koKR -.-> SupportedLocales
    esMX -.-> SupportedLocales
    frFR -.-> SupportedLocales
    deDE -.-> SupportedLocales
    viVN -.-> SupportedLocales
    zhTW -.-> SupportedLocales

    SupportedLocales --- common
    SupportedLocales --- home
    SupportedLocales --- toolbar
    SupportedLocales --- export
```

Sources: [lib/i18n/locales.ts:1-29](), [lib/i18n/locales/en-US.json:1-90]()

### UI Component to Translation Key Mapping

This mapping diagram bridges UI functional surfaces to their respective translation namespaces and underlying JSON structures.

```mermaid
graph LR
    subgraph "Natural Language Space (UI Surfaces)"
        ToolbarComp["Toolbar Component"]
        ExportComp["Export Modal"]
        HomeComp["Home Page"]
    end

    subgraph "Code Entity Space (Translation Namespaces)"
        toolbarJson["lib/i18n/locales/en-US.json:toolbar"]
        exportJson["lib/i18n/locales/en-US.json:export"]
        homeJson["lib/i18n/locales/en-US.json:home"]
    end

    ToolbarComp --- toolbarJson
    ExportComp --- exportJson
    HomeComp --- homeJson
```

Sources: [lib/i18n/locales/en-US.json:33-110]()

For detailed instructions on translation key management, adding new locales, and continuous integration parity checks, see [UI Translation System](#9.2).

---

## Usage and Interpolation

OpenMAIC supports dynamic string interpolation using `{{key}}` placeholders [lib/i18n/locales/en-US.json:22](). This mechanism inserts runtime values such as counts, user names, or progress percentages into localized strings.

For further technical specifications on managing keys and localization workflows, consult [UI Translation System](#9.2).

Sources: [lib/i18n/locales/en-US.json:20-30]()

---

# Child Pages Overview

- **[Supported Languages](#9.1)** — List of the 12 available locales, locale resolution rules, and runtime switching mechanisms.
- **[UI Translation System](#9.2)** — In-depth guide to namespace structures, interpolation syntax, key-parity CI checks, and adding new strings.

Sources: [lib/i18n/locales.ts:1-29]()

---

