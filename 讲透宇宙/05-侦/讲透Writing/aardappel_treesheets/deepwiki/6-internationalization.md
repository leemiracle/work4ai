<!-- source: DeepWiki mcp.deepwiki.com · repo aardappel/treesheets · page 6 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/docs/tutorial-pt_BR.html
- TS/examples/tutorial-pt_BR.cts
- TS/translations/de/ts.mo
- TS/translations/de/ts.po
- TS/translations/pt_BR/ts.mo
- TS/translations/pt_BR/ts.po
- TS/translations/readme_translations.txt
- TS/translations/ts.pot

</details>



This document describes TreeSheets' internationalization (i18n) system, which enables the user interface to be displayed in multiple languages. The system follows standard GNU gettext conventions for string extraction, translation, and runtime loading.

For information about the build system that compiles translations, see [Build Configuration](#5.1). For runtime application initialization, see [Application Lifecycle](#2.1).

---

## Overview

TreeSheets uses **GNU gettext** for internationalization, providing a proven workflow for managing translations. The system extracts translatable strings from C++ source code into a master template file (`ts.pot`), which translators use to create language-specific translations (`.po` files). These are compiled into binary message catalogs (`.mo` files) that the application loads at runtime based on user language preferences.

The i18n infrastructure supports over 10 languages and allows community members to contribute translations without modifying source code. All UI strings visible to users are wrapped in gettext macros, making them available for translation.

For details on the technical implementation, see [Translation System](#6.1).

**Sources:** [TS/translations/ts.pot:1-20](), [TS/translations/readme_translations.txt:7-9]()

---

## Architecture Overview

The following diagram illustrates the relationship between source code macros, the Gettext toolchain, and the runtime loading mechanism.

### Translation Data Flow
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        POT["ts.pot (Master Template)"]
        PO_DE["de/ts.po (German)"]
        PO_PT["pt_BR/ts.po (Portuguese)"]
    end
    
    subgraph "Code_Entity_Space"
        MACRO["_() Macro / wxGetTranslation"]
        WXLOC["wxLocale Class"]
        SYS["System Class"]
        MO["ts.mo (Binary Catalog)"]
    end
    
    MACRO -- "xgettext (genpot.bat)" --> POT
    POT -- "msginit/msgmerge" --> PO_DE
    POT -- "msginit/msgmerge" --> PO_PT
    
    PO_DE -- "msgfmt (compile.bat)" --> MO
    PO_PT -- "msgfmt (compile.bat)" --> MO
    
    MO -- "AddCatalog()" --> WXLOC
    SYS -- "Initializes" --> WXLOC
    WXLOC -- "Lookup" --> MACRO
```

**Sources:** [TS/translations/ts.pot:1-32](), [TS/translations/de/ts.po:1-16](), [TS/translations/pt_BR/ts.po:1-21](), [TS/translations/readme_translations.txt:10-24]()

---

## File Structure

The translation system organizes files in a hierarchical structure under `TS/translations/`. Each language has its own directory containing the source translation (`.po`) and the compiled binary (`.mo`).

### I18n Directory Hierarchy
```mermaid
graph TD
    ROOT["TS/translations/"]
    
    POT["ts.pot (Master Template)"]
    README["readme_translations.txt"]
    
    subgraph "Language_Directories"
        DE["de/"]
        PT["pt_BR/"]
    end
    
    PO["ts.po (Source)"]
    MO["ts.mo (Compiled)"]
    BATCH["merge.bat / compile.bat"]
    
    ROOT --> POT
    ROOT --> README
    ROOT --> DE
    ROOT --> PT
    
    DE --> PO
    DE --> MO
    DE --> BATCH
    PT --> PO
    PT --> MO
    PT --> BATCH
```

| Path | Purpose |
|------|---------|
| `ts.pot` | Master template file containing all extractable strings from source code [TS/translations/ts.pot:1-11]() |
| `readme_translations.txt` | Documentation for the translation workflow and tools [TS/translations/readme_translations.txt:1-25]() |
| `{lang}/ts.po` | Human-editable translation file for a specific language [TS/translations/de/ts.po:1-16]() |
| `{lang}/ts.mo` | Compiled binary message catalog loaded at runtime [TS/translations/de/ts.mo:1]() |

**Sources:** [TS/translations/ts.pot:1-11](), [TS/translations/de/ts.po:1-16](), [TS/translations/pt_BR/ts.po:1-21](), [TS/translations/readme_translations.txt:1-25]()

---

## Supported Languages

TreeSheets currently supports a wide range of languages including German, French, Italian, Brazilian Portuguese, Russian, Korean, Chinese, and Vietnamese. For a full list including maintainers and completion status, see [Supported Languages](#6.2).

| Language | Locale Code | PO File Path |
|----------|-------------|--------------|
| German | `de` | `TS/translations/de/ts.po` [TS/translations/de/ts.po:13]() |
| Portuguese (Brazil) | `pt_BR` | `TS/translations/pt_BR/ts.po` [TS/translations/pt_BR/ts.po:16]() |

**Sources:** [TS/translations/de/ts.po:1-18](), [TS/translations/pt_BR/ts.po:1-22]()

---

## Translation Workflow

The process of updating translations involves extracting new strings from the C++ source, merging them into existing `.po` files, and recompiling the binary catalogs. For a step-by-step guide, see [Translation Workflow](#6.3).

**Workflow Summary:**
1. **Extraction**: Strings are extracted from source to update `ts.pot` using `genpot.bat` [TS/translations/ts.pot:11](), [TS/translations/readme_translations.txt:10-11]().
2. **Initialization**: New languages are initialized via `msginit` [TS/translations/readme_translations.txt:13-17]().
3. **Merging**: New strings are merged into existing language-specific `.po` files using `msgmerge` via `merge.bat` [TS/translations/readme_translations.txt:19-21]().
4. **Translation**: Use a tool like **Poedit** to fill in `msgstr` entries [TS/translations/pt_BR/ts.po:21]().
5. **Compilation**: Generate the `ts.mo` binary file from the `.po` source using `msgfmt` via `compile.bat` [TS/translations/de/ts.mo:1](), [TS/translations/readme_translations.txt:23-24]().

**Sources:** [TS/translations/ts.pot:11](), [TS/translations/pt_BR/ts.po:21](), [TS/translations/de/ts.mo:1](), [TS/translations/readme_translations.txt:10-24]()

---

## Runtime Loading

The application initializes the translation system during the startup phase. The `System` class coordinates with `wxLocale` to load the appropriate catalog based on user settings.

**Key UI Strings for Language Selection:**
- `msgid "Change language..."` [TS/translations/ts.pot:363]()
- `msgid "Available languages"` [TS/translations/ts.pot:284]()
- `msgid "Change interface language"` [TS/translations/ts.pot:359]()

If a translation for a specific string is missing in the `.mo` file, the system defaults to the original English `msgid`.

**Sources:** [TS/translations/ts.pot:363](), [TS/translations/ts.pot:284](), [TS/translations/ts.pot:359]()

---

## Tutorial Translations

In addition to UI strings, TreeSheets provides translated tutorial files. These are native `.cts` files that provide an interactive introduction to the software in the user's language.

**Example:**
- `TS/examples/tutorial-pt_BR.cts` [TS/examples/tutorial-pt_BR.cts:1]()

These files allow users to learn the hierarchical grid system using content already localized to their native tongue. Documentation for these tutorials is also available in HTML format, such as `tutorial-pt_BR.html`.

**Sources:** [TS/examples/tutorial-pt_BR.cts:1-14](), [TS/docs/tutorial-pt_BR.html:1-5]()

---

