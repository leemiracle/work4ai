<!-- source: DeepWiki mcp.deepwiki.com · repo olivierkes/manuskript · page 2 Architecture Overview · fetched 2026-11-12 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/loadSave.py
- manuskript/load_save/__init__.py
- manuskript/load_save/version_0.py
- manuskript/load_save/version_1.py
- manuskript/main.py
- manuskript/mainWindow.py
- manuskript/models/characterModel.py
- manuskript/models/outlineModel.py
- manuskript/models/references.py
- manuskript/settings.py
- manuskript/settingsWindow.py
- manuskript/ui/collapsibleDockWidgets.py
- manuskript/ui/collapsibleGroupBox2.py
- manuskript/ui/editors/editorWidget.py
- manuskript/ui/highlighters/searchResultHighlighters/outlineSearchResultHighlighter.py
- manuskript/ui/mainWindow.py
- manuskript/ui/mainWindow.ui
- manuskript/ui/settings_ui.py
- manuskript/ui/settings_ui.ui
- manuskript/ui/views/characterTreeView.py
- manuskript/ui/views/outlineBasics.py
- manuskript/ui/views/storylineView.py
- manuskript/ui/views/storylineView_ui.ui
- manuskript/ui/welcome.py

</details>



This page describes the high-level architecture of Manuskript: how its major subsystems are organized, what responsibilities each carries, and how they communicate. It provides enough context to orient a new contributor before they dive into any one area.

For deeper coverage of individual subsystems, see the child pages linked throughout: the [Core Application](#3), [Data Models](#4), [User Interface](#5), [Project Persistence](#6), [Importing](#7), [Exporting](#8), [Spellchecking](#9), [Localization](#10), and [Development](#11) sections.

---

## Subsystem Map

Manuskript is a PyQt5 desktop application organized into six major subsystems. Each subsystem has a clear owner in code.

| Subsystem | Primary Files | Key Class / Module |
|---|---|---|
| Application Shell | `manuskript/main.py`, `manuskript/mainWindow.py` | `MainWindow` |
| Global Settings | `manuskript/settings.py`, `manuskript/settingsWindow.py` | `settings` module, `settingsWindow` |
| Data Models | `manuskript/models/` | `outlineModel`, `characterModel`, `plotModel`, `worldModel` |
| Editing UI | `manuskript/ui/editors/`, `manuskript/ui/views/` | `editorWidget`, `textEditView`, `MDEditView` |
| Persistence | `manuskript/loadSave.py`, `manuskript/load_save/` | `loadProject()`, `saveProject()` |
| Import / Export | `manuskript/ui/importers/`, `manuskript/ui/exporters/` | `importerDialog`, `exporterDialog` |

Sources: [manuskript/main.py:1-30](), [manuskript/mainWindow.py:49-60](), [manuskript/settings.py:1-120](), [manuskript/loadSave.py:1-89]()

---

## High-Level Subsystem Diagram

**Diagram: Subsystem relationships and data flow**

```mermaid
graph TD
    subgraph Shell["Application Shell"]
        main["main.py\nrun() / prepare() / launch()"]
        MW["MainWindow\nmanuskript/mainWindow.py"]
        settings["settings.py\n(module-level globals)"]
        settingsWin["settingsWindow"]
    end

    subgraph Models["Data Models"]
        mdlOutline["outlineModel"]
        mdlCharacter["characterModel"]
        mdlPlots["plotModel"]
        mdlWorld["worldModel"]
        mdlFlatData["QStandardItemModel\n(mdlFlatData)"]
        refs["references.py"]
    end

    subgraph EditorUI["Editing UI"]
        mainEditor["mainEditor"]
        editorWidget["editorWidget"]
        textEditView["textEditView / MDEditView"]
        fullScreen["fullScreenEditor"]
    end

    subgraph Persistence["Persistence"]
        loadSave["loadSave.py\n(dispatcher)"]
        v1["version_1.py\n(folder format)"]
        v0["version_0.py\n(zip legacy)"]
    end

    subgraph IO["Import / Export"]
        importDlg["importerDialog"]
        exportDlg["exporterDialog"]
    end

    main --> MW
    MW --> settings
    MW --> settingsWin
    MW --> mdlOutline
    MW --> mdlCharacter
    MW --> mdlPlots
    MW --> mdlWorld
    MW --> mdlFlatData
    MW --> mainEditor
    mainEditor --> editorWidget
    editorWidget --> textEditView
    MW --> fullScreen
    mdlOutline --> refs
    mdlCharacter --> refs
    mdlPlots --> refs
    mdlWorld --> refs
    MW --> loadSave
    loadSave --> v1
    loadSave --> v0
    MW --> importDlg
    MW --> exportDlg
```

Sources: [manuskript/main.py:181-197](), [manuskript/mainWindow.py:49-193](), [manuskript/loadSave.py:1-89]()

---

## Application Shell

The application starts in `manuskript/main.py` via three sequential functions:

1. **`run()`** — parses CLI arguments, sets up logging, then calls `prepare()` and `launch()`.
2. **`prepare(arguments)`** — creates `QApplication`, loads Qt style and translations from `QSettings`, instantiates `MainWindow`, and optionally sets `MW._autoLoadProject` for command-line project loading.
3. **`launch(arguments, app, MW)`** — calls `MW.show()` and enters the Qt event loop via `qApp.exec_()`.

`MainWindow` (in `manuskript/mainWindow.py`) subclasses both `QMainWindow` and the generated `Ui_MainWindow` from `manuskript/ui/mainWindow.py`. It owns all data models and serves as the hub for every subsystem.

**Diagram: Entry point to MainWindow instantiation**

```mermaid
sequenceDiagram
    participant CLI as "CLI (run())"
    participant prepare as "prepare()"
    participant QApp as "QApplication"
    participant MW as "MainWindow.__init__()"
    participant welcome as "welcome widget"

    CLI->>prepare: "process_commandline()"
    prepare->>QApp: "QApplication(sys.argv)"
    prepare->>QApp: "setStyle(), loadTranslation()"
    prepare->>MW: "MainWindow()"
    MW->>MW: "setupUi(self)"
    MW->>MW: "readSettings()"
    MW->>MW: "setupMoreUi()"
    MW->>welcome: "updateValues()"
    MW->>MW: "switchToWelcome()"
    prepare-->>CLI: "return app, MW"
    CLI->>MW: "launch() -> MW.show()"
```

Sources: [manuskript/main.py:25-197](), [manuskript/mainWindow.py:64-193]()

### MainWindow Tab Structure

Once a project is loaded, `MainWindow` switches from the welcome screen (`stack.setCurrentIndex(0)`) to the project view (`stack.setCurrentIndex(1)`). The project view is a `QTabWidget` named `tabMain` with these fixed tab indexes:

| Constant | Index | Content |
|---|---|---|
| `TabInfos` | 0 | Book and author metadata (`mdlFlatData`) |
| `TabSummary` | 1 | Story summaries (sentence, paragraph, page, full) |
| `TabPersos` | 2 | Character list and detail (`mdlCharacter`) |
| `TabPlots` | 3 | Plot list and subplots (`mdlPlots`) |
| `TabWorld` | 4 | World hierarchy (`mdlWorld`) |
| `TabOutline` | 5 | Outline tree view (`mdlOutline`) |
| `TabRedac` | 6 | Writing editor (`mainEditor`) |
| `TabDebug` | 7 | Debug panel (hidden by default) |

Sources: [manuskript/mainWindow.py:52-59](), [manuskript/ui/mainWindow.py:49-53]()

---

## Data Models

All models are instantiated by `MainWindow` during project load and stored as instance attributes.

**Diagram: Data model class hierarchy and ownership**

```mermaid
graph TD
    MW["MainWindow"]

    MW -->|"self.mdlOutline"| outlineModel["outlineModel\n(abstractModel + searchableModel)"]
    MW -->|"self.mdlCharacter"| characterModel["characterModel\n(QAbstractItemModel + searchableModel)"]
    MW -->|"self.mdlPlots"| plotModel["plotModel\n(QStandardItemModel)"]
    MW -->|"self.mdlWorld"| worldModel["worldModel\n(QStandardItemModel)"]
    MW -->|"self.mdlFlatData"| flatData["QStandardItemModel\n(infos + summary rows)"]
    MW -->|"self.mdlLabels"| labels["QStandardItemModel\n(label list)"]
    MW -->|"self.mdlStatus"| status["QStandardItemModel\n(status list)"]

    outlineModel -->|"rootItem"| outlineItem["outlineItem\n(recursive tree node)"]
    characterModel -->|"self.characters"| Character["Character\n(name, importance, pov, infos)"]
    Character -->|"c.infos"| CharacterInfo["CharacterInfo\n(description, value)"]

    refs["references.py\n(cross-model links)"]
    outlineModel --> refs
    characterModel --> refs
    plotModel --> refs
    worldModel --> refs
```

Sources: [manuskript/models/outlineModel.py:1-33](), [manuskript/models/characterModel.py:14-185](), [manuskript/models/references.py:26-41](), [manuskript/mainWindow.py:22-24]()

### Cross-Model References

`manuskript/models/references.py` provides a lightweight cross-entity linking system. References are strings of the form `{C:42:}` (character), `{T:7:}` (text/outline), `{P:3:}` (plot), or `{W:5:}` (world). The module exposes:

- `characterReference(ID)`, `textReference(ID)`, `plotReference(ID)`, `worldReference(ID)` — build reference strings.
- `infos(ref)` — returns an HTML paragraph describing the referenced entity by looking it up in the appropriate model via `mainWindow()`.
- `tooltip(ref)` — returns a short tooltip string.

The regex `RegEx = r"{(\w):(\d+):?.*?}"` is used throughout to parse references.

Sources: [manuskript/models/references.py:26-78]()

---

## Editing UI

The editor stack is built from several layers:

**Diagram: Editor component containment hierarchy**

```mermaid
graph TD
    MW["MainWindow\n(TabRedac tab)"]
    mainEditor["mainEditor\n(manages tabs and splits)"]
    tabSplitter["tabSplitter\n(QTabWidget with split support)"]
    editorWidget["editorWidget\n(single outline item view)"]
    stack["editorWidget.stack\n(QStackedWidget)"]

    txtRedacText["MDEditView / textEditView\n(page 0: single text)"]
    scrollFolderText["QScrollArea\n(page 1: folder-scroll-text)"]
    corkView["corkView\n(page 2: cork board)"]
    outlineView["outlineView\n(page 3: outline table)"]

    fullScreenEditor["fullScreenEditor\n(wraps MDEditView with themes)"]

    MW --> mainEditor
    mainEditor --> tabSplitter
    tabSplitter --> editorWidget
    editorWidget --> stack
    stack --> txtRedacText
    stack --> scrollFolderText
    stack --> corkView
    stack --> outlineView
    MW --> fullScreenEditor
    fullScreenEditor --> txtRedacText2["MDEditView"]
```

Sources: [manuskript/ui/editors/editorWidget.py:15-62](), [manuskript/mainWindow.py:183-184]()

`editorWidget.setFolderView(v)` switches the active page of the stack based on whether the current outline item is a folder or a text node, and on the user's preferred folder representation (`cork`, `outline`, or `text`).

---

## Global Settings

`manuskript/settings.py` is a plain Python module where all settings are stored as module-level variables (e.g., `settings.autoSave`, `settings.textEditor`, `settings.viewSettings`). There is no class — importing the module gives direct access to the live variables.

Key setting groups:

| Variable | Type | Purpose |
|---|---|---|
| `viewSettings` | `dict` | Per-view icon/text/background display choices |
| `textEditor` | `dict` | Font, colors, spacing, cursor behavior |
| `revisions` | `dict` | Revision retention rules |
| `fullscreenSettings` | `dict` | Fullscreen autohide flags |
| `tooltipStyle` | `dict` | Custom tooltip colors |
| `autoSave`, `autoSaveDelay` | `bool`, `int` | Auto-save timer config |
| `saveToZip` | `bool` | Whether to save as zip or folder tree |
| `spellcheck`, `dict` | `bool`, `str` | Spellcheck on/off and active dictionary |

`settings.save()` serializes all variables to a JSON string. `settings.load(string)` deserializes and restores them. These are called by the persistence layer.

`settingsWindow` (in `manuskript/settingsWindow.py`) is a `QWidget` subclass that provides the preferences UI. It reads from and writes to both `settings` module globals and `QSettings` (for style and translation, which must persist across sessions independently of any project).

Sources: [manuskript/settings.py:1-188](), [manuskript/settingsWindow.py:30-200]()

---

## Persistence Layer

**Diagram: Save/load dispatch flow**

```mermaid
graph TD
    MW["MainWindow.saveDatas()\nMainWindow.loadProject()"]
    loadSave["loadSave.py\nsaveProject() / loadProject()"]
    detect["Version detection\n(zip? MANUSKRIPT marker? plain int?)"]
    v0["version_0.py\nloadProject() / saveProject()\n(zip-only legacy)"]
    v1["version_1.py\nloadProject() / saveProject()\n(folder or zip, current)"]
    disk_folder["Folder on disk\n*.msk file + sibling folder"]
    disk_zip["Zip file\n*.msk"]

    MW --> loadSave
    loadSave --> detect
    detect -->|"version == 0"| v0
    detect -->|"version == 1"| v1
    v1 -->|"saveToZip=False"| disk_folder
    v1 -->|"saveToZip=True"| disk_zip
    v0 -->|"always zip"| disk_zip
```

Sources: [manuskript/loadSave.py:1-89](), [manuskript/load_save/version_1.py:99-131]()

### Version 1 On-Disk Format

When saving as a folder tree (the default), `version_1.py` produces a directory next to the `.msk` file with the same base name:

```
myproject.msk          ← contains only "1" (format version number)
myproject/
  MANUSKRIPT           ← "1"
  infos.txt            ← MMD header key-value pairs
  summary.txt          ← MMD header key-value pairs
  settings.txt         ← JSON-serialized settings module state
  labels.txt
  status.txt
  plots.xml            ← lxml XML
  world.opml           ← OPML XML
  revisions.xml        ← optional, XML
  characters/
    <ID>-<slug>.txt    ← MMD header key-value pairs per character
  outline/
    <N>-<slug>/        ← folder items
      folder.txt
      <N>-<slug>.md    ← text items (MMD with body)
```

A module-level `cache` dict in `version_1.py` stores the last-written file contents so that unchanged files are not rewritten on every save.

Sources: [manuskript/load_save/version_1.py:99-444]()

---

## Import and Export

Both systems are dialog-driven. `MainWindow` opens them via `doImport()` → `importerDialog` and `doCompile()` → `exporterDialog`.

The import system maps external file formats to `outlineItem` entries in `mdlOutline`. The export system serializes `mdlOutline` content through format-specific pipelines, either built-in (plain text, HTML, Markdown) or Pandoc-based (PDF, ePub, DOCX, etc.).

For detailed coverage see [Importing Content](#7) and [Exporting Content](#8).

---

## Localization

Translation files (`.qm` binaries compiled from `.ts` sources) live in `manuskript/i18n/`. During `prepare()`, the correct `.qm` file is selected based on either the user's saved preference (`QSettings` key `applicationTranslation`) or the system locale (`QLocale().uiLanguages()`), then installed via `QTranslator`.

The `settingsWindow` exposes a `cmbTranslation` combo box that maps display language names to `.qm` filenames such as `manuskript_fr.qm` or `manuskript_zh_CN.qm`.

For the full list of supported languages and how to add one, see [Localization](#10).

Sources: [manuskript/main.py:59-122](), [manuskript/settingsWindow.py:76-114]()

---

## Spellchecking

Spellcheck is an optional subsystem integrated into `textEditView`. The `Spellchecker` manager class handles backend registration and selection at runtime (Enchant, PySpellchecker, SymSpell, or LanguageTool). It is enabled/disabled via `settings.spellcheck` and the active dictionary via `settings.dict`. See [Spellchecking](#9) for details.

---

## Dependency Topology (Code Entity View)

**Diagram: Static import and instantiation dependencies**

```mermaid
graph LR
    main["main.py"]
    MW["mainWindow.py\nMainWindow"]
    settings["settings.py"]
    loadSave["loadSave.py"]
    v1["load_save/version_1.py"]
    v0["load_save/version_0.py"]
    outlineModel["models/outlineModel.py\noutlineModel"]
    characterModel["models/characterModel.py\ncharacterModel"]
    plotModel["models/plotModel.py\nplotModel"]
    worldModel["models/worldModel.py\nworldModel"]
    refs["models/references.py"]
    editorWidget["ui/editors/editorWidget.py\neditorWidget"]
    textEditView["ui/views/textEditView.py\ntextEditView"]
    MDEditView["ui/views/MDEditView.py\nMDEditView"]
    settingsWindow["settingsWindow.py\nsettingsWindow"]
    welcome["ui/welcome.py\nwelcome"]

    main --> MW
    main --> settings
    MW --> loadSave
    MW --> outlineModel
    MW --> characterModel
    MW --> plotModel
    MW --> worldModel
    MW --> editorWidget
    MW --> settingsWindow
    MW --> welcome
    loadSave --> v1
    loadSave --> v0
    v1 --> settings
    outlineModel --> refs
    characterModel --> refs
    plotModel --> refs
    worldModel --> refs
    editorWidget --> textEditView
    editorWidget --> MDEditView
    settingsWindow --> settings
    welcome --> loadSave
```

Sources: [manuskript/main.py:1-25](), [manuskript/mainWindow.py:1-46](), [manuskript/loadSave.py:1-13](), [manuskript/load_save/version_1.py:1-35](), [manuskript/ui/welcome.py:1-25]()

---

