<!-- source: DeepWiki mcp.deepwiki.com · repo olivierkes/manuskript · page 10 Localization · fetched 2026-11-12 -->

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- i18n/manuskript.pro
- i18n/manuskript_ca.ts
- i18n/manuskript_da.qm
- i18n/manuskript_da.ts
- i18n/manuskript_de.qm
- i18n/manuskript_de.ts
- i18n/manuskript_el.ts
- i18n/manuskript_en_GB.qm
- i18n/manuskript_eo.qm
- i18n/manuskript_eo.ts
- i18n/manuskript_es.qm
- i18n/manuskript_es.ts
- i18n/manuskript_fi.ts
- i18n/manuskript_fr.qm
- i18n/manuskript_fr.ts
- i18n/manuskript_he.ts
- i18n/manuskript_hr.qm
- i18n/manuskript_hr.ts
- i18n/manuskript_id.ts
- i18n/manuskript_it.qm
- i18n/manuskript_it.ts
- i18n/manuskript_ja.ts
- i18n/manuskript_mr.ts
- i18n/manuskript_nb_NO.qm
- i18n/manuskript_nb_NO.ts
- i18n/manuskript_nl.qm
- i18n/manuskript_nl.ts
- i18n/manuskript_pl.qm
- i18n/manuskript_pl.ts
- i18n/manuskript_pt.qm
- i18n/manuskript_pt_BR.qm
- i18n/manuskript_pt_BR.ts
- i18n/manuskript_pt_PT.qm
- i18n/manuskript_pt_PT.ts
- i18n/manuskript_ru.qm
- i18n/manuskript_ru.ts
- i18n/manuskript_sv.qm
- i18n/manuskript_sv.ts
- i18n/manuskript_uk.qm
- i18n/manuskript_uk.ts
- i18n/manuskript_zh_CN.qm
- i18n/manuskript_zh_CN.ts

</details>



This page documents Manuskript's internationalization (i18n) system: how UI strings are marked for translation, how `.ts` source files are structured, how they are compiled to binary `.qm` files, which translation contexts exist, how the correct translation is loaded at startup, and how to add a new language.

For information about where language selection is exposed in the UI, see [Settings and Configuration](#3.3). For information about how the language setting is applied during application launch, see [Application Startup](#3.1). For build tooling that compiles translations, see [Building and Packaging](#11.1).

---

## Overview

Manuskript uses Qt's standard translation mechanism. UI strings are wrapped in `tr()` calls in Python source files and `<string>` elements in `.ui` files. The Qt toolchain extracts these strings into `.ts` XML files (one per language), which human translators edit. The `lrelease` tool then compiles each `.ts` file into a binary `.qm` file that is loaded at runtime via `QTranslator`.

All translation artifacts live in the `i18n/` directory.

**Translation pipeline:**

```mermaid
flowchart LR
  src["Python source files\n(.py)"]
  ui["UI definition files\n(.ui)"]
  pro["i18n/manuskript.pro\n(lupdate project file)"]
  ts[".ts XML source files\n(one per language)"]
  translator["Translator edits\n.ts file"]
  qm[".qm binary files\n(compiled translations)"]
  runtime["QTranslator\n(loaded at startup)"]

  src --> pro
  ui --> pro
  pro -->|"lupdate"| ts
  ts --> translator
  translator -->|"lrelease"| qm
  qm --> runtime
```

Sources: [i18n/manuskript.pro:1-60](), [i18n/manuskript_fr.ts:1-5](), [i18n/manuskript_zh_CN.ts:1-5]()

---

## Supported Languages

Each language has one `.ts` source file and one compiled `.qm` binary in `i18n/`.

| Language | Locale Code | `.ts` File | `.qm` File Present |
|---|---|---|---|
| Chinese (Simplified) | `zh_CN` | `manuskript_zh_CN.ts` | — |
| French | `fr_FR` | `manuskript_fr.ts` | `manuskript_fr.qm` ✓ |
| Spanish | `es_ES` | `manuskript_es.ts` | `manuskript_es.qm` ✓ |
| German | `de_DE` | `manuskript_de.ts` | `manuskript_de.qm` ✓ |
| Russian | `ru_RU` | `manuskript_ru.ts` | — |
| Portuguese (Portugal) | `pt_PT` | `manuskript_pt_PT.ts` | — |
| Polish | `pl_PL` | `manuskript_pl.ts` | — |
| Ukrainian | `uk_UA` | `manuskript_uk.ts` | — |
| Italian | `it_IT` | `manuskript_it.ts` | — |
| Portuguese (Brazil) | `pt_BR` | `manuskript_pt_BR.ts` | — |
| Dutch | `nl_NL` | `manuskript_nl.ts` | — |
| Norwegian Bokmål | `nb_NO` | `manuskript_nb_NO.ts` | — |
| Indonesian | `id_ID` | `manuskript_id.ts` | — |
| Japanese | `ja_JP` | `manuskript_ja.ts` | — |
| Croatian | `hr_HR` | `manuskript_hr.ts` | — |
| Greek | `el_GR` | `manuskript_el.ts` | — |
| Swedish | `sv_SE` | `manuskript_sv.ts` | — |

Sources: [i18n/manuskript_zh_CN.ts:1-4](), [i18n/manuskript_fr.ts:1-4](), [i18n/manuskript_es.ts:1-4](), [i18n/manuskript_de.ts:1-4](), [i18n/manuskript_ru.ts:1-4](), [i18n/manuskript_pt_PT.ts:1-4](), [i18n/manuskript_pl.ts:1-4](), [i18n/manuskript_uk.ts:1-4](), [i18n/manuskript_it.ts:1-4](), [i18n/manuskript_pt_BR.ts:1-4](), [i18n/manuskript_nl.ts:1-4](), [i18n/manuskript_nb_NO.ts:1-4](), [i18n/manuskript_id.ts:1-4](), [i18n/manuskript_ja.ts:1-4](), [i18n/manuskript_hr.ts:1-4](), [i18n/manuskript_el.ts:1-4](), [i18n/manuskript_sv.ts:1-4]()

---

## The `.ts` File Format

Each `.ts` file is an XML document following the Qt Translation Source schema. The root element carries the locale codes:

```xml
<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="fr_FR" sourcelanguage="en_US">
```

Strings are grouped by **context**, which corresponds to the Qt class name in which `tr()` is called. Each `<message>` element contains a `<location>` reference (source file + line), the original English `<source>` text, and the translated `<translation>`:

```xml
<context>
    <name>MainWindow</name>
    <message>
        <location filename="../manuskript/mainWindow.py" line="1217"/>
        <source>Project {} saved.</source>
        <translation>Le projet {} a été sauvegardé.</translation>
    </message>
</context>
```

If a translation is incomplete or pending, the `<translation>` element carries `type="unfinished"`.

Sources: [i18n/manuskript_fr.ts:1-12](), [i18n/manuskript_pl.ts:139-146]()

---

## Translation Contexts

A context maps to a Python class name. Qt routes `self.tr("Some string")` calls to the correct context using the calling class's name. The following contexts appear in the Manuskript `.ts` files:

**Diagram: Contexts mapped to source classes and files**

```mermaid
graph TD
  ts[".ts file contexts"]

  ts --> MW["MainWindow\n(manuskript/mainWindow.py\nmanuskript/ui/mainWindow.py)"]
  ts --> EM["ExportersManager\n(manuskript/ui/exporters/exportersManager_ui.py)"]
  ts --> FA["FrequencyAnalyzer\n(manuskript/ui/tools/frequency_ui.py)"]
  ts --> GLD["GenericListDialog\n(manuskript/ui/listDialog_ui.py)"]
  ts --> ITM["ImageTooltip.manager\n(manuskript/ui/views/MDEditView.py)"]
  ts --> MEC["MDEditCompleter\n(manuskript/ui/views/MDEditCompleter.py)"]
  ts --> MEV["MDEditView\n(manuskript/ui/views/MDEditView.py)"]
```

Sources: [i18n/manuskript_fr.ts:4-147](), [i18n/manuskript_de.ts:4-147]()

### Context Reference Table

| Context Name | Source File(s) | Representative Strings |
|---|---|---|
| `MainWindow` | `manuskript/mainWindow.py`, `manuskript/ui/mainWindow.py` | Menu labels, dock widget titles, status bar messages, dialog text, cork-board color labels |
| `ExportersManager` | `manuskript/ui/exporters/exportersManager_ui.py` | "Manage Exporters", "Status:", "Version:", "Path:" |
| `FrequencyAnalyzer` | `manuskript/ui/tools/frequency_ui.py` | "Frequency Analyzer", "Word frequency", "Analyze", "Phrase frequency" |
| `GenericListDialog` | `manuskript/ui/listDialog_ui.py` | "Title", "Text" |
| `ImageTooltip.manager` | `manuskript/ui/views/MDEditView.py` | Image path error messages |
| `MDEditCompleter` | `manuskript/ui/views/MDEditCompleter.py` | "Insert reference" |
| `MDEditView` | `manuskript/ui/views/MDEditView.py` | CTRL+Click tooltip format string |

Sources: [i18n/manuskript_zh_CN.ts:4-147](), [i18n/manuskript_es.ts:4-147](), [i18n/manuskript_de.ts:4-147]()

### The `MainWindow` Context

`MainWindow` is by far the largest context and covers the bulk of visible UI text. It is split across two source files:

- **`manuskript/ui/mainWindow.py`** — auto-generated from `.ui` files; contains tab labels, toolbar/menu strings, field placeholders, and button labels for Characters, Plots, World, Outline, and Editor panels.
- **`manuskript/mainWindow.py`** — hand-written; contains runtime status messages (project saved/loaded), dialog prompts (save on close), spellcheck action labels, cork-board color names, and dock widget titles.

Representative strings from `MainWindow`:

| Source String | Where Used |
|---|---|
| `"Project {} saved."` | Status bar after save |
| `"Save changes to project \"{}\" before closing?"` | Unsaved-changes dialog |
| `"Install {}{} to use spellcheck"` | Spellcheck menu item |
| `"{} has no installed dictionaries"` | Spellcheck menu item |
| `"Words: {}{}"` | Word count display |
| `" (~{} pages)"` | Word count suffix |
| `"Book summary"`, `"Project tree"`, `"Metadata"`, `"Story line"` | Dock widget titles |

Sources: [i18n/manuskript_zh_CN.ts:148-983](), [i18n/manuskript_fr.ts:148-750]()

---

## The `manuskript.pro` Project File

The file `i18n/manuskript.pro` is a Qt project file consumed by `lupdate`, the Qt string-extraction tool. It lists every `.ui` form file and every `.py` source file that should be scanned for translatable strings.

```
FORMS += ../manuskript/ui/exporters/exportersManager_ui.ui
FORMS += ../manuskript/ui/mainWindow.ui
FORMS += ../manuskript/ui/settings_ui.ui
...
SOURCES += ../manuskript/mainWindow.py
SOURCES += ../manuskript/main.py
...
TRANSLATIONS += manuskript_fr.ts
TRANSLATIONS += manuskript_de.ts
...
```

Running `lupdate i18n/manuskript.pro` updates all listed `.ts` files with any new source strings and marks removed strings as obsolete, without deleting existing translations.

Sources: [i18n/manuskript.pro:1-60]()

---

## Compiling `.ts` to `.qm`

The binary `.qm` file is what the application actually loads at runtime. It is produced from a `.ts` file using Qt's `lrelease` tool:

```
lrelease i18n/manuskript_fr.ts -qm i18n/manuskript_fr.qm
```

This is automated via the `make i18n` makefile target (see [Building and Packaging](#11.1)). The `.qm` file is a compact binary that the `QTranslator` class can load efficiently. Only strings with a non-empty, non-`unfinished` `<translation>` element are included in the output.

Sources: [i18n/manuskript_fr.qm:1-10](), [i18n/manuskript.pro:1-5]()

---

## Runtime Translation Loading

At application startup, `prepare()` in `manuskript/main.py` reads the stored language preference from `QSettings` and installs the matching `QTranslator` on the `QApplication` instance. After installation, all `tr()` calls throughout the application automatically return translated strings.

**Diagram: Runtime translation loading flow**

```mermaid
sequenceDiagram
  participant main as "main.py\nprepare()"
  participant settings as "QSettings\n(settings.py)"
  participant translator as "QTranslator"
  participant app as "QApplication"
  participant i18n as "i18n/manuskript_XX.qm"

  main->>settings: read language preference
  settings-->>main: locale string (e.g. \"fr\")
  main->>translator: load(\"manuskript_fr\", \"i18n/\")
  translator->>i18n: open binary .qm file
  i18n-->>translator: translation table loaded
  main->>app: installTranslator(translator)
  app-->>main: translator active
  note over app: all tr() calls now return\ntranslated strings
```

Sources: [i18n/manuskript_fr.qm:1-5](), [i18n/manuskript.pro:1-5]()

The language can be changed in **Tools → Settings** (see [Settings and Configuration](#3.3)). A restart is required for the change to take effect, as `QTranslator` must be installed before the main window's widgets are constructed.

---

## Contributing a New Translation

To add a new language, follow these steps:

1. **Add the locale to `manuskript.pro`**
   Append a `TRANSLATIONS` entry to [i18n/manuskript.pro]():
   ```
   TRANSLATIONS += manuskript_XX.ts
   ```
   where `XX` is the BCP 47 locale code (e.g. `ko` for Korean).

2. **Generate the `.ts` file**
   Run `lupdate` from the repository root:
   ```
   lupdate i18n/manuskript.pro
   ```
   This creates `i18n/manuskript_XX.ts` with all source strings and empty `<translation>` elements.

3. **Translate strings**
   Edit `i18n/manuskript_XX.ts` using Qt Linguist or any XML editor. Fill in `<translation>` text for each `<message>`. Remove `type="unfinished"` attributes when a string is complete.

4. **Compile to `.qm`**
   ```
   lrelease i18n/manuskript_XX.ts
   ```
   This produces `i18n/manuskript_XX.qm`.

5. **Register the language in settings**
   The language must appear in the language selection list in the settings window. This is managed in the settings UI (see [Settings and Configuration](#3.3)).

### Key Contexts to Prioritize

When translating, the contexts below have the highest user-facing impact:

| Priority | Context | Rationale |
|---|---|---|
| 1 | `MainWindow` | Covers all menus, dock widgets, dialogs, and status messages |
| 2 | `FrequencyAnalyzer` | Commonly used writing tool |
| 3 | `ExportersManager` | Required for export workflow |
| 4 | `MDEditCompleter`, `MDEditView` | Editor-facing strings |
| 5 | `GenericListDialog`, `ImageTooltip.manager` | Smaller surface area |

Sources: [i18n/manuskript_zh_CN.ts:1-130](), [i18n/manuskript_fr.ts:1-130](), [i18n/manuskript_de.ts:1-130]()

---

