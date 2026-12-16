<!-- source: DeepWiki mcp.deepwiki.com · repo libretro/RetroArch · page 9 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/Settings-Checks.yml
- config.def.h
- configuration.c
- configuration.h
- intl/h2json.py
- intl/json2h.py
- intl/msg_hash_ar.h
- intl/msg_hash_ast.h
- intl/msg_hash_be.h
- intl/msg_hash_ca.h
- intl/msg_hash_chs.h
- intl/msg_hash_cht.h
- intl/msg_hash_cs.h
- intl/msg_hash_de.h
- intl/msg_hash_el.h
- intl/msg_hash_eo.h
- intl/msg_hash_es.h
- intl/msg_hash_fi.h
- intl/msg_hash_fr.h
- intl/msg_hash_ga.h
- intl/msg_hash_gl.h
- intl/msg_hash_hu.h
- intl/msg_hash_it.h
- intl/msg_hash_ja.h
- intl/msg_hash_ko.h
- intl/msg_hash_lbl.h
- intl/msg_hash_nl.h
- intl/msg_hash_pl.h
- intl/msg_hash_pt_br.h
- intl/msg_hash_pt_pt.h
- intl/msg_hash_ru.h
- intl/msg_hash_sk.h
- intl/msg_hash_sv.h
- intl/msg_hash_tr.h
- intl/msg_hash_uk.h
- intl/msg_hash_us.c
- intl/msg_hash_us.h
- intl/msg_hash_vn.h
- intl/progress.h
- menu/cbs/menu_cbs_deferred_push.c
- menu/cbs/menu_cbs_ok.c
- menu/cbs/menu_cbs_sublabel.c
- menu/cbs/menu_cbs_title.c
- menu/menu_cbs.h
- menu/menu_displaylist.c
- menu/menu_displaylist.h
- menu/menu_setting.c
- msg_hash.h
- msg_hash_lbl_str.h
- retroarch.c
- retroarch.h
- tools/msg_hash_name_harness.py
- tools/settings_migrate_group.py
- tools/settings_migrate_selftest.py

</details>



This document explains RetroArch's internationalization (i18n) system, which provides multi-language support across the frontend. It covers the architecture of the message hash system, the Crowdin-based translation workflow, UTF-8 handling for non-Latin scripts, and the maturity metrics used to track language coverage.

## Overview

RetroArch's internationalization system is built on a high-performance message lookup architecture. Instead of using traditional `gettext` (.po/.mo) files which can be heavy for console platforms or rely on external libraries, RetroArch uses a specialized string table (`msg_hash_strtab_t`) system. Translations are compiled into the binary as packed constant string tables, ensuring zero relocations and minimal memory overhead, as languages that are never activated do not become memory-resident.

The system manages:
- **UI Strings**: Labels for menu items, buttons, and tabs.
- **Sublabels**: Descriptive text appearing under menu entries.
- **Contextual Help**: Detailed instructions displayed when a user requests help for a specific setting.
- **Maturity Tracking**: Metrics on translation completeness and approval.

Sources: [msg_hash.h:56-71](), [intl/progress.h:1-172]()

## Architecture and Data Flow

The system uses a unique identifier (enum `msg_hash_enums`) for every string. These identifiers are mapped to localized strings using the `MSG_HASH` macro and resolved via the `msg_hash_strtab_lookup` function.

### Logic to Entity Mapping

The following diagram bridges the "Natural Language Space" (what the user sees) to the "Code Entity Space" (how the developer interacts with the strings).

**Title: i18n Data Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        ENUM["msg_hash_enums (MENU_ENUM_LABEL_VALUE_MAIN_MENU)"]
        STRTAB["msg_hash_strtab_t"]
        INDEX["msg_hash_strtab_index_t"]
        LOOKUP["msg_hash_strtab_lookup()"]
    end

    subgraph "Natural Language Space"
        EN["Main Menu"]
        FR["Menu principal"]
        RU["Главное меню"]
        JA["メインメニュー"]
    end

    ENUM --> LOOKUP
    STRTAB --> LOOKUP
    INDEX --> LOOKUP
    
    LOOKUP -- "msg_hash_us.c" --> EN
    LOOKUP -- "msg_hash_fr.h" --> FR
    LOOKUP -- "msg_hash_ru.h" --> RU
    LOOKUP -- "msg_hash_ja.h" --> JA

    subgraph "Runtime Resolution"
        LANG_SET["settings->uints.menu_language"]
        ACTIVATE["msg_hash_set_uint(MSG_HASH_USER_LANGUAGE, lang)"]
    end

    LANG_SET --> ACTIVATE
    ACTIVATE --> LOOKUP
    LOOKUP -- "Returns const char*" --> UI["Menu Display"]
```
Sources: [msg_hash.h:87-116](), [intl/msg_hash_ru.h:15-80](), [retroarch.c:9811]()

### Label, Sublabel, and Help Hierarchy

RetroArch strings are often grouped into a hierarchy to provide a rich user interface. A single setting typically has three to four associated strings defined via the `MENU_LABEL` or `MENU_LBL_H` macros:
1.  **Label**: The short name of the setting.
2.  **Sublabel**: A brief description appearing below the label.
3.  **Help**: A verbose explanation of the functionality.

Example implementation in Russian:
[intl/msg_hash_ru.h:191-193]()
```c
/* ad397ac8 */
"Этот параметр позволяет выбрать, какое ядро RetroArch будет использовать."
/* 5468d309 */
"Загрузить ядро"
```
In the code, these are resolved by the menu callback system, specifically `menu_cbs_sublabel.c` and `menu_cbs_title.c`.

Sources: [msg_hash.h:74-84](), [menu/cbs/menu_cbs_sublabel.c:70-75](), [menu/cbs/menu_cbs_title.c:38-45]()

## Translation Workflow and Crowdin

RetroArch utilizes **Crowdin** for community translations. This is a strict requirement: manual modifications to `msg_hash_*.h` files (except for the base English file `msg_hash_us.h`) are prohibited because they are machine-generated by `intl/json2h.py`.

**Title: Translation Lifecycle**
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant US as "msg_hash_us.h"
    participant CRW as "Crowdin Platform"
    participant TR as "Community Translators"
    participant PY as "intl/json2h.py"
    participant INT as "intl/msg_hash_*.h"

    Dev->>US: Add new MSG_HASH(ID, "string")
    US->>CRW: Automated Sync (Source)
    TR->>CRW: Translate and Approve
    CRW->>PY: Export JSON
    PY->>INT: Generate Packed String Tables
    INT->>Dev: Compile-ready localized headers
```
Sources: [intl/msg_hash_us.h:9-21](), [intl/msg_hash_ru.h:1-10](), [intl/msg_hash_fr.h:1-10]()

## Technical Implementation Details

### Packed String Tables and Indexing
To minimize memory usage, translations (other than English) are stored as "Packed Blobs". A `msg_hash_strtab_t` contains a single `blob` where all strings are concatenated. An index is built eagerly on language activation to allow $O(1)$ lookups.

[msg_hash.h:88-97]()
```c
typedef struct msg_hash_strtab
{
   const uint32_t     *ids;  /* one id per row */
   const char *const  *strs; /* NULL when blob is used */
   uint32_t            count;
   const char         *blob; /* packed encoding */
} msg_hash_strtab_t;
```
The function `msg_hash_strtab_index_build` walks the blob once to recover offsets and populate the `id_slots` lookup table.

Sources: [msg_hash.h:88-110](), [intl/msg_hash_ru.h:15-140]()

### UTF-8 and Non-Latin Script Handling
RetroArch mandates UTF-8 for all translation files. To ensure compatibility with MSVC compilers (which may default to local codepages), every translation header includes a pragma to force UTF-8 interpretation.

[intl/msg_hash_us.h:1-7]()
```c
#if defined(_MSC_VER) && !defined(_XBOX) && (_MSC_VER >= 1500 && _MSC_VER < 1900)
#if (_MSC_VER >= 1700)
#pragma execution_character_set("utf-8")
#endif
#pragma warning(disable:4566)
#endif
```
Sources: [intl/msg_hash_us.h:1-7](), [intl/msg_hash_ru.h:4-13](), [intl/msg_hash_ja.h:1-7]()

### Progress and Maturity Metrics
The file `intl/progress.h` tracks translation health via two metrics per language:
1.  `_TRANSLATED`: Percentage of strings with a translation.
2.  `_APPROVED`: Percentage of strings reviewed/approved on Crowdin.

| Language | Translated % | Approved % |
| :--- | :--- | :--- |
| French | 100 | 100 |
| Spanish | 100 | 96 |
| Russian | 98 | 7 |
| Japanese | 82 | 0 |
| Chinese (Simplified) | 89 | 37 |

Sources: [intl/progress.h:49-51](), [intl/progress.h:61-63](), [intl/progress.h:93-95](), [intl/progress.h:125-127](), [intl/progress.h:165-167]()

## Language Coverage Summary

RetroArch supports over 40 languages across various scripts:
- **Latin**: English (US/UK), French, German, Spanish, Italian, Portuguese, etc.
- **Cyrillic**: Russian, Belarusian, Ukrainian, Bulgarian.
- **East Asian (CJK)**: Chinese (Simplified/Traditional), Japanese, Korean.
- **RTL**: Arabic, Hebrew, Persian.
- **Others**: Greek, Thai, Vietnamese, Turkish, Asturian, Esperanto, Galician.

Sources: [intl/progress.h:1-172](), [intl/msg_hash_ar.h:1-10](), [intl/msg_hash_th.h:1-10](), [intl/msg_hash_vn.h:1-10]()

---

