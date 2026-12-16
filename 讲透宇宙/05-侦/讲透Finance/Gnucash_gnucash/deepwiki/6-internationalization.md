<!-- source: DeepWiki mcp.deepwiki.com · repo Gnucash/gnucash · page 6 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [po/ca.po](po/ca.po)
- [po/cs.po](po/cs.po)
- [po/da.po](po/da.po)
- [po/de.po](po/de.po)
- [po/en_AU.po](po/en_AU.po)
- [po/en_GB.po](po/en_GB.po)
- [po/en_NZ.po](po/en_NZ.po)
- [po/eu.po](po/eu.po)
- [po/fa.po](po/fa.po)
- [po/fr.po](po/fr.po)
- [po/glossary/ar.po](po/glossary/ar.po)
- [po/glossary/bg.po](po/glossary/bg.po)
- [po/glossary/ca.po](po/glossary/ca.po)
- [po/glossary/da.po](po/glossary/da.po)
- [po/glossary/de.po](po/glossary/de.po)
- [po/glossary/de_CH.po](po/glossary/de_CH.po)
- [po/glossary/fr.po](po/glossary/fr.po)
- [po/glossary/gnc-glossary.txt](po/glossary/gnc-glossary.txt)
- [po/glossary/he.po](po/glossary/he.po)
- [po/glossary/hu.po](po/glossary/hu.po)
- [po/glossary/lt.po](po/glossary/lt.po)
- [po/glossary/nb.po](po/glossary/nb.po)
- [po/glossary/pt_BR.po](po/glossary/pt_BR.po)
- [po/glossary/ru.po](po/glossary/ru.po)
- [po/glossary/zh_CN.po](po/glossary/zh_CN.po)
- [po/gu.po](po/gu.po)
- [po/he.po](po/he.po)
- [po/hi.po](po/hi.po)
- [po/hu.po](po/hu.po)
- [po/ja.po](po/ja.po)
- [po/nb.po](po/nb.po)
- [po/ne.po](po/ne.po)
- [po/nl.po](po/nl.po)
- [po/pl.po](po/pl.po)
- [po/pt.po](po/pt.po)
- [po/pt_BR.po](po/pt_BR.po)
- [po/rw.po](po/rw.po)
- [po/sk.po](po/sk.po)
- [po/sv.po](po/sv.po)
- [po/tr.po](po/tr.po)
- [po/uk.po](po/uk.po)
- [po/zh_CN.po](po/zh_CN.po)

</details>



GnuCash's internationalization (i18n) system enables the software to be translated and used in multiple languages. This page explains how translation is implemented in the codebase, covering the technical architecture from string marking to runtime display, and the tools and processes used for translation management.

For deep technical details on the implementation, see the child pages:
- [Translation System](#6.1) — Detailed description of the PO-based workflow, `gettext` pipeline, and Weblate integration.
- [Glossary and Terminology](#6.2) — Documentation of the glossary infrastructure for consistent financial terminology.

## Translation System Architecture

GnuCash uses the GNU `gettext` framework for internationalization. This system follows a well-established workflow:

1. Developers mark strings for translation in source code.
2. These strings are extracted to create a template file (`.pot`).
3. Translators create language-specific files (`.po`) containing translations, often managed via [Weblate](https://hosted.weblate.org/projects/gnucash/).
4. At runtime, GnuCash loads the appropriate binary translations (`.mo`) based on the user's locale.

### Translation Workflow Diagram

The diagram below illustrates the complete translation workflow:

```mermaid
flowchart TD
    SourceFiles["Source Files\nC/C++, Scheme, UI Templates"] --> POTFILESIN["po/POTFILES.in\n(Manifest of translatable files)"]
    POTFILESIN --> XGetText["xgettext Extraction\n(via CMake)"]
    XGetText --> POTFile["po/gnucash.pot\n(Template File)"]
    POTFile --> Weblate["Weblate Integration\n(Hosted Translation)"]
    Weblate --> LanguagePO["Language PO Files\n(po/de.po, po/fr.po, etc.)"]
    LanguagePO --> MsgFmt["msgfmt\n(Compile to Binary)"]
    MsgFmt --> MOFiles["MO Files\n(Binary Translation)"]
    MOFiles --> Runtime["GnuCash Runtime\n(gettext/bindtextdomain)"]
    Runtime --> TranslatedUI["Translated User Interface"]
```

Sources: [po/de.po:42-56](), [po/POTFILES.in:1-20]()

### Translation Files Organization

The GnuCash repository includes translation files for dozens of languages, organized in the `po/` directory:

```mermaid
flowchart TD
    PODir["po/ Directory"] --> POTFILESIN["POTFILES.in\n(Source Manifest)"]
    PODir --> LanguageFiles["PO Language Files"]
    LanguageFiles --> DE["de.po (German)"]
    LanguageFiles --> FR["fr.po (French)"]
    LanguageFiles --> ZH["zh_CN.po (Chinese)"]
    LanguageFiles --> HE["he.po (Hebrew)"]
    PODir --> GlossaryDir["po/glossary/"]
    GlossaryDir --> GlossaryFiles["gnc-glossary.txt\n(Master Terminology)"]
```

Sources: [po/de.po:1-35](), [po/fr.po:1-40](), [po/zh_CN.po:1-39](), [po/he.po:1-8](), [po/glossary/gnc-glossary.txt]()

## Code Implementation

### String Marking for Translation

GnuCash uses different methods to mark strings for translation depending on the file type:

#### C/C++ Source Files
C and C++ files use the `_()` macro (an alias for `gettext`) to mark translatable strings:
[libgnucash/engine/gnc-option-date.cpp:264-288]()

#### Scheme/Guile Files
Scheme files use the `(_ "string")` syntax, often processed by `scheme-format`:
[bindings/guile/date-utilities.scm:519-522]()

#### UI Template Files
GTK Builder XML files use the `translatable="yes"` attribute, which is extracted by the build system.

### Code to Translation Mapping

This diagram bridges the "Code Entity Space" (source files and functions) to the "Natural Language Space" (translated strings):

```mermaid
flowchart LR
    subgraph "Code_Entity_Space"
        CppOption["libgnucash/engine/gnc-option-date.cpp\n_(\"Start of this year\")"]
        ScmUtil["bindings/guile/date-utilities.scm\n(msgid \"~a to ~a\")"]
        TopLevel["gnucash/gnome/top-level.c\n_(\"B...\")"]
    end
    
    subgraph "Translation_Space"
        DE_PO["po/de.po\nmsgstr \"Anfang dieses Jahres\""]
        HE_PO["po/he.po\nmsgstr \"תחילת שנה נוכחית\""]
        HU_PO["po/hu.po\nmsgstr \"Folyó év kezdete\""]
    end
    
    CppOption --> DE_PO
    CppOption --> HE_PO
    CppOption --> HU_PO
```

Sources: [libgnucash/engine/gnc-option-date.cpp:264-265](), [po/de.po:71-72](), [po/he.po:39-40](), [po/hu.po:42-43]()

## Translation File Structure

Each language-specific translation file follows the GNU `gettext` PO file format, including metadata, plural forms, and location references.

| Field | Description | Example (from `po/de.po`) |
| :--- | :--- | :--- |
| `Project-Id-Version` | Version of the translation | `GnuCash 5.16` |
| `POT-Creation-Date` | When the template was generated | `2026-06-20 15:18-0700` |
| `Plural-Forms` | Rules for pluralization | `nplurals=2; plural=n != 1;` |
| `msgid` | The original English string | `Start of accounting period` |
| `msgstr` | The translated string | `Anfang der Buchführungsperiode` |

Sources: [po/de.po:43-55](), [po/de.po:112-115]()

## Supported Languages

GnuCash currently supports a wide array of languages. Metadata in the PO headers identifies the translation teams and Weblate projects.

*   **German (de):** [po/de.po:49-51]()
*   **Hungarian (hu):** [po/hu.po:20-22]()
*   **Chinese (zh_CN):** [po/zh_CN.po:48-50]()
*   **Hebrew (he):** [po/he.po:17-19]()
*   **French (fr):** [po/fr.po:52-54]()
*   **Dutch (nl):** [po/nl.po:29-31]()
*   **Portuguese (pt/pt_BR):** [po/pt.po:16-18](), [po/pt_BR.po:31-33]()
*   **Japanese (ja):** [po/ja.po:29-31]()
*   **Ukrainian (uk):** [po/uk.po:22-24]()
*   **Norwegian (nb):** [po/nb.po:22-24]()

## Glossary and Terminology

To maintain consistency across financial terms (e.g., "Equity", "Liability", "Split"), GnuCash utilizes a glossary system. Translators use these glossaries to ensure that accounting jargon is translated consistently within a specific language.

For details, see [Glossary and Terminology](#6.2).

Sources: [po/glossary/gnc-glossary.txt](), [po/glossary/hu.po]()

---

