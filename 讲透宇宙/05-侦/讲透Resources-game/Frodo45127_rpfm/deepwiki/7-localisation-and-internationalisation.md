<!-- source: DeepWiki mcp.deepwiki.com · repo Frodo45127/rpfm · page 7 Localisation and Internationalisation · fetched 2026-11-16 -->

# Localisation and Internationalisation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locale/Chinese_cn.ftl](locale/Chinese_cn.ftl)
- [locale/English_en.ftl](locale/English_en.ftl)
- [locale/Russian_ru.ftl](locale/Russian_ru.ftl)
- [rpfm_ui/src/app_ui/connections.rs](rpfm_ui/src/app_ui/connections.rs)
- [rpfm_ui/src/app_ui/mod.rs](rpfm_ui/src/app_ui/mod.rs)
- [rpfm_ui/src/app_ui/slots.rs](rpfm_ui/src/app_ui/slots.rs)
- [rpfm_ui/src/app_ui/tips.rs](rpfm_ui/src/app_ui/tips.rs)
- [rpfm_ui/src/communications/mod.rs](rpfm_ui/src/communications/mod.rs)
- [rpfm_ui/src/main.rs](rpfm_ui/src/main.rs)
- [rpfm_ui/src/ui/mod.rs](rpfm_ui/src/ui/mod.rs)

</details>



This page describes how Rusted PackFile Manager (RPFM) manages user interface strings and multi-language support. RPFM utilizes the **Fluent** (.ftl) system for localisation, allowing for complex grammatical rules (plurals, genders, etc.) and easy contribution of new translations.

## Fluent System Implementation

RPFM's UI strings are decoupled from the Rust source code. Instead of hardcoded strings, the UI references keys that are resolved at runtime based on the user's selected locale.

### Data Flow and Key Entities

The localisation process flows from static `.ftl` files in the `locale/` directory to the Qt-based UI through a central `Locale` struct and a global utility function `qtr`.

1.  **Fluent Files**: Located in the `/locale` directory (e.g., `English_en.ftl`, `Russian_ru.ftl`). These contain `key = value` pairs [locale/English_en.ftl:1-100]().
2.  **Locale Struct**: Defined in `rpfm_ui_common`, this struct handles the loading and parsing of Fluent resources [rpfm_ui/src/main.rs:59-59]().
3.  **qtr() Function**: A global helper function used throughout the UI to fetch a `QString` for a specific key [rpfm_ui/src/app_ui/tips.rs:17-17]().

### Localisation Data Flow Diagram

The following diagram illustrates how a request for a localized string moves from a UI component to the Fluent backend.

**Title: UI String Resolution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        FTL_EN["English_en.ftl"]
        FTL_RU["Russian_ru.ftl"]
        FTL_ZH["Chinese_cn.ftl"]
    end

    subgraph "Code Entity Space"
        QTR["qtr(key: &str) -> QBox<QString>"]
        LOCALE_MOD["rpfm_ui_common::locale::Locale"]
        APP_UI["AppUI / UI Components"]
        TIPS["rpfm_ui::src::app_ui::tips::set_tips"]
    end

    FTL_EN -->|Parsed by| LOCALE_MOD
    FTL_RU -->|Parsed by| LOCALE_MOD
    FTL_ZH -->|Parsed by| LOCALE_MOD
    
    LOCALE_MOD -->|Backend for| QTR
    QTR -->|Requested by| TIPS
    QTR -->|Requested by| APP_UI
    
    TIPS -->|Sets| STATUS_BAR["QStatusBar Tip"]
```
Sources: [rpfm_ui/src/main.rs:59-62](), [rpfm_ui/src/app_ui/tips.rs:17-28](), [locale/English_en.ftl:1-50]()

## Available Locales

Currently, RPFM provides full or partial support for the following languages:

| Language | File Name | Primary Maintainer / Source |
| :--- | :--- | :--- |
| **English** | `English_en.ftl` | Default (Frodo45127) |
| **Russian** | `Russian_ru.ftl` | im_mortal |
| **Chinese (Simplified)** | `Chinese_cn.ftl` | 热心市民石先生 |

### Language-Specific Features
Fluent allows RPFM to handle complex linguistic requirements. For example, the Russian translation uses variables for grammatical cases (nominative, genitive, etc.) and number plurals (one, few, many) [locale/Russian_ru.ftl:68-105]().

## Integration in UI Code

Localisation is integrated into the UI during the initialization phase. Most strings are set in the `tips` and `mod` files of each UI module.

### Menu and Action Localisation
In `AppUI::new()`, the main window and its menus are constructed. The text for these actions is retrieved via the localisation system.

*   **Menu Bars**: Keys like `menu_bar_packfile` and `menu_bar_view` define the top-level categories [locale/English_en.ftl:51-59]().
*   **Actions**: Individual actions like `new_packfile` or `open_packs` are localized before being added to menus [locale/English_en.ftl:63-65]().

### Status Bar Tips
The `set_tips` function in various modules maps UI actions to their corresponding "Tooltip" keys (prefixed with `tt_`) [rpfm_ui/src/app_ui/tips.rs:19-28]().

**Title: Action to Localised String Association**
```mermaid
graph LR
    subgraph "Code Entities"
        ACT_NEW["app_ui.packfile_new_packfile"]
        SET_TIPS["set_tips()"]
        QTR_FN["qtr()"]
    end

    subgraph "Fluent Keys (FTL)"
        KEY_NEW["new_packfile"]
        KEY_TT["tt_packfile_new_packfile"]
    end

    ACT_NEW -- "Text Label" --> KEY_NEW
    SET_TIPS -- "Calls" --> QTR_FN
    QTR_FN -- "Lookup" --> KEY_TT
    QTR_FN -- "Returns QString" --> SET_TIPS
    SET_TIPS -- "set_status_tip()" --> ACT_NEW
```
Sources: [rpfm_ui/src/app_ui/tips.rs:19-30](), [locale/English_en.ftl:63-63](), [locale/English_en.ftl:1101-1101]()

## Adding New Translations

To add a new language to RPFM:

1.  **Create File**: Create a new `.ftl` file in the `locale/` directory following the `LanguageName_code.ftl` pattern.
2.  **Translate Keys**: Copy the keys from `English_en.ftl` and provide the translated values.
3.  **Special Build Info**: Ensure the `title_only_for_the_brave` and `message_only_for_the_brave` keys are translated, as these are used for beta/unstable release warnings [locale/English_en.ftl:5-31]().
4.  **UI Settings**: RPFM detects available files in the `locale/` folder and allows users to select them via the **Settings** (Preferences) dialog [rpfm_ui/src/app_ui/slots.rs:115-115]().

### Update Checker Localisation
The localisation system also covers the update checker, providing translated messages for schema updates, template updates, and program updates [locale/English_en.ftl:154-162]().

Sources: [rpfm_ui/src/main.rs:110-150](), [rpfm_ui/src/ui/mod.rs:154-160](), [rpfm_ui/src/app_ui/mod.rs:180-200](), [locale/English_en.ftl:1-162]()

---

