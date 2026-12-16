<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 10 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/assets/static/language-names.json](budget/assets/static/language-names.json)
- [budget/assets/translations/generated/da.json](budget/assets/translations/generated/da.json)
- [budget/assets/translations/generated/hu.json](budget/assets/translations/generated/hu.json)
- [budget/assets/translations/generated/vi.json](budget/assets/translations/generated/vi.json)
- [budget/assets/translations/translations.csv](budget/assets/translations/translations.csv)
- [budget/lib/struct/languageMap.dart](budget/lib/struct/languageMap.dart)

</details>



This section covers how Cashew supports multiple languages and regional localization, enabling users worldwide to interact with the application in their preferred language. Cashew utilizes the `easy_localization` package alongside a centralized CSV-to-JSON generation pipeline and custom locale loaders to manage strings.

This is a parent page. For detailed breakdowns of the translation workflow and language coverage, refer to the following child pages:
- [Translation System](#10.1) — Detail the CSV-to-JSON translation pipeline, `easy_localization` usage, `update_translations` script, and how new languages are added.
- [Language Coverage](#10.2) — Provide an overview of supported locales, their generated bundles, and completeness.

---

## Translation System Overview

Cashew maintains translation strings inside a master CSV file (`[budget/assets/translations/translations.csv:1-13]()`), which maps unique translation keys across over 40 language columns. At build time or via update scripts, these translations are converted into structured JSON bundles stored under `[budget/assets/translations/generated/]()`. 

At runtime, localization is initialized using `InitializeLocalizations` [budget/lib/struct/languageMap.dart:105-121](), which wraps the application with `EasyLocalization` [budget/lib/struct/languageMap.dart:111-120](). A custom asset loader class, `RootBundleAssetLoaderCustomLocaleLoader` [budget/lib/struct/languageMap.dart:80-103](), handles specific script and country subtags such as `zh_Hant` and `pt_PT` based on user preferences stored in `appStateSettings` [budget/lib/struct/languageMap.dart:80-103]().

Diagram: Natural Language Space to Code Entity Space
```mermaid
flowchart TD
    A["translations.csv\n[budget/assets/translations/translations.csv:1-13]()"] -->|"Build Script"| B["Generated JSONs\n[budget/assets/translations/generated/vi.json:1-150]()"]
    B -->|"Loaded at Runtime"| C["RootBundleAssetLoaderCustomLocaleLoader\n[budget/lib/struct/languageMap.dart:80-103]()"]
    C -->|"Resolves Subtags\nzh_Hant / pt_PT"| D["InitializeLocalizations\n[budget/lib/struct/languageMap.dart:105-121]()"]
    D -->|"Provides Locales"| E["supportedLocales Map\n[budget/lib/struct/languageMap.dart:16-63]()"]
```
Sources: [budget/assets/translations/translations.csv:1-13](), [budget/lib/struct/languageMap.dart:16-121]()

For deep technical details on the translation pipeline, script execution, and adding new keys, see [Translation System](#10.1).

---

## Language Coverage & Locales

Cashew supports a wide breadth of languages ranging from major global languages (English, French, Spanish, Simplified/Traditional Chinese, Hindi, Arabic) to regional variants (European Portuguese, Brazilian Portuguese) and localized terms stored in `[budget/assets/static/language-names.json:1-139]()`. 

The `supportedLocales` map explicitly defines all active locales available to the user interface [budget/lib/struct/languageMap.dart:16-63](). Each locale maps to corresponding JSON bundles containing keys for UI components, default account and budget names, and notifications.

Diagram: Locale Resolution Flow
```mermaid
sequenceDiagram
    participant User as "User Locale Setting"
    participant Loader as "RootBundleAssetLoaderCustomLocaleLoader\n[budget/lib/struct/languageMap.dart:80-103]()"
    participant Config as "appStateSettings['locale']"
    participant EasyLoc as "EasyLocalization\n[budget/lib/struct/languageMap.dart:111-120]()"
    
    User->>EasyLoc: App Launch / Language Change
    EasyLoc->>Loader: getLocalePath(basePath, locale)
    Loader->>Config: Check active locale preference
    Loader->>Loader: Evaluate subtag for zh_Hant / pt_PT
    Loader-->>EasyLoc: Return target JSON asset path
    EasyLoc-->>User: Render UI in target language
```
Sources: [budget/lib/struct/languageMap.dart:16-103](), [budget/assets/static/language-names.json:1-139]()

For a comprehensive catalog of supported locales, bundle sizes, and completion metrics, see [Language Coverage](#10.2).

---

