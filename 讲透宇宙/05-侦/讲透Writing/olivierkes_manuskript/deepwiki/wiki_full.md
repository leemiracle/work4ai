# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- icons/Manuskript/logo-400x104.png
- manuskript/ui/about.py
- manuskript/ui/about_ui.py
- manuskript/ui/about_ui.ui
- manuskript/version.py
- resources/ch.theologeek.Manuskript.appdata.xml

</details>



This page introduces Manuskript as a project: its purpose, features, platform support, and technology stack. For architectural detail on how subsystems interact, see [Architecture Overview](#2). For documentation of specific subsystems, see the pages listed at the bottom of this document.

---

## What Is Manuskript?

Manuskript is an open-source desktop writing application designed to help authors plan and draft long-form works. It combines tools for character development, plot outlining, world-building, and distraction-free writing into a single interface. Projects are saved as plain text files in a folder-based format, making them durable and VCS-friendly.

The current version is **0.17.0**, as defined in [manuskript/version.py:6]().

Manuskript is written in **Python 3** and **PyQt5**, and runs on GNU/Linux, macOS, and Windows.

Sources: [README.md:1-72](), [manuskript/version.py:1-9]()

---

## Feature Summary

| Feature | Description | Relevant Wiki Page |
|---|---|---|
| Premise development | Expand a premise from one sentence to a full summary | [Main Editor](#5.1) |
| Character creation | Define characters with attributes, importance, and POV flags | [Character Model](#4.2) |
| Plot conceiving | Build plots with subplots and step summaries | [Plot and World Models](#4.3) |
| Outliner | Hierarchical scene/chapter tree with index card and table views | [Outline Model](#4.1) |
| Distraction-free editor | Full-screen themed writing environment | [Full Screen Editor](#5.2) |
| World building | Hierarchical world-element trees | [Plot and World Models](#4.3) |
| Cross-entity references | Link characters, plots, and world elements from any text field | [References System](#4.4) |
| Story line view | Visual timeline of scenes and characters | [References System](#4.4) |
| Import | Markdown, OPML, folder, and Pandoc-based document import | [Importing Content](#7) |
| Export | Plain text, HTML, Markdown, PDF, ePub, DocX, ODT, and more | [Exporting Content](#8) |
| Spell checking | Multiple backends: Enchant, PySpellchecker, SymSpell, LanguageTool | [Spellchecking](#9) |
| Localization | UI translated into 20+ languages | [Localization](#10) |
| Plain text project format | Projects saved as folders of `.md`, `.xml`, and `.opml` files | [Project Persistence](#6) |

Sources: [README.md:14-44](), [resources/ch.theologeek.Manuskript.appdata.xml:16-31]()

---

## Technology Stack

| Layer | Technology |
|---|---|
| Language | Python 3 |
| GUI framework | PyQt5 / Qt5 |
| Text editing | `QTextEdit` subclasses with a custom Markdown highlighter |
| Data models | Qt Model/View (`QAbstractItemModel` subclasses) |
| Project persistence | Plain-text folder format (version 1) or ZIP (version 0 legacy) |
| Export pipeline | Built-in formatters + optional `pandoc` binary |
| Spell check | Pluggable backends via `Spellchecker` manager class |
| Build tooling | `pyuic5`, `pyrcc5`, `lrelease`, `pyinstaller` |

Sources: [README.md:65-65](), [manuskript/ui/about.py:1-56]()

---

## High-Level Subsystem Map

The diagram below maps natural-language feature areas to the primary source files and classes that implement them.

**Subsystem-to-Code Map**

```mermaid
graph TD
    subgraph Shell["Application Shell"]
        mainpy["main.py\nrun() / prepare() / launch()"]
        MW["mainWindow.py\nMainWindow"]
        settingspy["settings.py\n(global config dict)"]
        settingsWin["settingsWindow.py\nsettingsWindow"]
    end

    subgraph Models["Data Models"]
        outline["outlineModel.py\noutlineModel / outlineItem"]
        character["characterModel.py\ncharacterModel / character"]
        plot["plotModel.py\nplotModel"]
        world["worldModel.py\nworldModel"]
        refs["references.py\ninfos() / tooltip()"]
    end

    subgraph EditorUI["Editing UI"]
        mainEd["mainEditor.py\nmainEditor / tabSplitter"]
        edWidget["editorWidget.py\neditorWidget"]
        fullScreen["fullScreenEditor.py\nfullScreenEditor"]
        textEdit["textEditView.py / MDEditView.py"]
        highlighter["markdownHighlighter.py\nMarkdownHighlighter"]
    end

    subgraph Persistence["Persistence"]
        loadSave["loadSave.py\nsaveProject() / loadProject()"]
        v1["version_1.py"]
        v0["version_0.py"]
    end

    subgraph IO["Import / Export"]
        importDlg["importerDialog.py"]
        exportDlg["exporterDialog.py"]
        pandoc["pandocExporter.py\nconvert()"]
    end

    subgraph Spell["Spellchecking"]
        spellMgr["spellchecker.py\nSpellchecker"]
        backends["EnchantDictionary\nPySpellcheckerDictionary\nSymSpellDictionary\nLanguageToolDictionary"]
    end

    mainpy --> MW
    MW --> Models
    MW --> EditorUI
    MW --> settingspy
    MW --> Persistence
    MW --> IO
    textEdit --> highlighter
    textEdit --> spellMgr
    spellMgr --> backends
    loadSave --> v1
    loadSave --> v0
```

Sources: [README.md:1-72](), [manuskript/version.py:1-9](), [resources/ch.theologeek.Manuskript.appdata.xml:1-81]()

---

## Project Entry Point and Startup Flow

The application starts from `main.py`. The three key functions are:

- `run()` — top-level entry point; calls `prepare()` then `launch()`
- `prepare()` — initializes `QApplication`, configures logging, loads translations, and processes command-line arguments
- `launch()` — creates the `MainWindow` instance and optionally auto-loads a project

**Startup Sequence**

```mermaid
sequenceDiagram
    participant OS as "OS / Terminal"
    participant main as "main.py"
    participant app as "QApplication"
    participant MW as "MainWindow"
    participant welcome as "Welcome Screen"

    OS->>main: "run()"
    main->>app: "QApplication(sys.argv)"
    main->>main: "prepare() — logging, translations, args"
    main->>MW: "launch() — MainWindow()"
    MW->>welcome: "show welcome screen"
    MW-->>OS: "app.exec_()"
```

For full detail on startup, see [Application Startup](#3.1).

Sources: [README.md:65-65]()

---

## Project File Format

Manuskript projects are stored as a **directory** (`.msk` extension by convention) containing structured plain-text files. The persistence layer in `loadSave.py` dispatches to `version_1.py` for current projects and `version_0.py` for legacy ZIP-format projects.

```
myproject.msk/
├── infos.txt          # project metadata (MMD headers)
├── summary.txt        # project summary
├── characters/        # one file per character
├── plots.xml          # plot data
├── world.opml         # world hierarchy
└── outline/           # recursive folder tree, one .md per scene
```

For full format documentation, see [Project Persistence](#6).

Sources: [CHANGELOG.md:1-10]()

---

## Supported Platforms

| Platform | Distribution Methods |
|---|---|
| GNU/Linux | Source, Snap, Flatpak, AppImage, `.deb` |
| macOS | Source, `.app` bundle |
| Windows | Source, installer `.zip` |

Sources: [README.md:10-10](), [resources/ch.theologeek.Manuskript.appdata.xml:1-81]()

---

## Release History

| Version | Release Date |
|---|---|
| 0.17.0 | 2025-06-30 |
| 0.16.1 | 2023-12-14 |
| 0.16.0 | 2023-12-07 |
| 0.15.0 | 2023-03-04 |
| 0.14.0 | 2022-06-08 |
| 0.13.1 | 2021-12-13 |
| 0.12.0 | 2021-04-30 |

Sources: [resources/ch.theologeek.Manuskript.appdata.xml:67-75](), [manuskript/version.py:6]()

---

## Where to Go Next

| Topic | Page |
|---|---|
| System architecture and subsystem interactions | [Architecture Overview](#2) |
| Application startup (`main.py`, `MainWindow`) | [Core Application](#3) |
| Qt data models (outline, character, plot, world) | [Data Models](#4) |
| Editor UI components | [User Interface](#5) |
| Save/load format | [Project Persistence](#6) |
| Importing documents | [Importing Content](#7) |
| Exporting documents | [Exporting Content](#8) |
| Spell checking backends | [Spellchecking](#9) |
| Translations and `.ts`/`.qm` files | [Localization](#10) |
| Building from source and running tests | [Development](#11) |

---

# Page: Architecture Overview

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

# Page: Core Application

# Core Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/main.py
- manuskript/mainWindow.py
- manuskript/settings.py
- manuskript/settingsWindow.py
- manuskript/ui/collapsibleDockWidgets.py
- manuskript/ui/collapsibleGroupBox2.py
- manuskript/ui/highlighters/searchResultHighlighters/outlineSearchResultHighlighter.py
- manuskript/ui/mainWindow.py
- manuskript/ui/mainWindow.ui
- manuskript/ui/settings_ui.py
- manuskript/ui/settings_ui.ui
- manuskript/ui/welcome.py

</details>



This page summarizes the **application shell**: the code responsible for starting the process, presenting the top-level window, and managing global configuration. It covers three components:

- **Application startup** — `manuskript/main.py` (`run`, `prepare`, `launch`)
- **Main window** — `manuskript/mainWindow.py` (`MainWindow`)
- **Settings** — `manuskript/settings.py` and `manuskript/settingsWindow.py`

For the data models that `MainWindow` hosts, see [Data Models](#4). For the editor widgets embedded in the main window, see [User Interface](#5). For how projects are saved and loaded, see [Project Persistence](#6).

---

## Component Map

**Diagram: Core application shell — files and primary classes**

```mermaid
graph TD
    entrypoint["manuskript/main.py"]
    run["run()"]
    prepare["prepare()"]
    launch["launch()"]

    mwfile["manuskript/mainWindow.py"]
    MW["MainWindow\nextends QMainWindow, Ui_MainWindow"]

    uimwfile["manuskript/ui/mainWindow.py"]
    UiMW["Ui_MainWindow\n(generated)"]

    settingsmod["manuskript/settings.py"]
    settingswin["manuskript/settingsWindow.py"]
    SW["settingsWindow\nextends QWidget, Ui_Settings"]

    welcomefile["manuskript/ui/welcome.py"]
    WC["welcome\nextends QWidget"]

    entrypoint --> run
    run --> prepare
    run --> launch
    prepare --> MW
    MW --> UiMW
    MW --> WC
    MW --> SW
    uimwfile --> UiMW
    settingswin --> SW
    SW --> settingsmod
```

Sources: [manuskript/main.py:1-325](), [manuskript/mainWindow.py:1-100](), [manuskript/settingsWindow.py:1-50](), [manuskript/settings.py:1-50](), [manuskript/ui/mainWindow.py:1-60](), [manuskript/ui/welcome.py:1-50]()

---

## Application Startup

The process entry point is `run()` in `manuskript/main.py`. It separates initialization from event-loop execution into two functions:

| Function | Responsibility |
|---|---|
| `run()` | Parses CLI args, calls `prepare()` then `launch()` |
| `prepare(arguments)` | Creates `QApplication`, configures logging, loads translations, applies style, instantiates `MainWindow` |
| `launch(arguments, app, MW)` | Calls `MW.show()`, starts `qApp.exec_()` |

The split is intentional: `prepare()` can be called alone in tests without running the event loop.

**Diagram: Startup call sequence**

```mermaid
sequenceDiagram
    participant script as "__main__"
    participant run as "run()"
    participant prepare as "prepare()"
    participant launch as "launch()"
    participant MW as "MainWindow"
    participant qApp as "QApplication"

    script->>run: invoke
    run->>prepare: process_commandline args
    prepare->>qApp: "QApplication(sys.argv)"
    prepare->>qApp: "setStyle(), setFont()"
    prepare->>qApp: "installTranslator()"
    prepare->>MW: "MainWindow()"
    prepare-->>run: "app, MW"
    run->>launch: "app, MW"
    launch->>MW: "MW.show()"
    launch->>qApp: "qApp.exec_()"
```

Sources: [manuskript/main.py:25-197](), [manuskript/main.py:199-255](), [manuskript/main.py:304-320]()

### Key startup behaviors

- **Style**: Defaults to `"Fusion"`. If `applicationStyle` is stored in `QSettings`, that value overrides the default. [manuskript/main.py:51-57]()
- **Translation**: Checks `QSettings` for `applicationTranslation`. Falls back to `QLocale().uiLanguages()` for automatic locale detection. Translation files are `.qm` files loaded from the `i18n/` directory. [manuskript/main.py:59-122]()
- **Dark theme (Windows)**: On Windows only, reads `HKCU\...\Themes\Personalize\AppsUseLightTheme` and applies a dark `QPalette` if set to 0. [manuskript/main.py:124-166]()
- **Font size**: If `appFontSize` exists in `QSettings`, it is applied to `qApp.font()` before the window opens. [manuskript/main.py:176-179]()
- **Auto-load project**: If a `.msk` filename is given on the command line, it is stored in `MW._autoLoadProject`, which `welcome.showEvent` reads to open the project automatically. [manuskript/main.py:190-196]()
- **Signal handling**: `setup_signal_handlers()` wires `SIGINT` and `SIGTERM` to close `MainWindow` cleanly. [manuskript/main.py:258-270]()

---

## Main Window

`MainWindow` in `manuskript/mainWindow.py` is the central hub of the application. It extends both `QMainWindow` (Qt) and `Ui_MainWindow` (generated from `manuskript/ui/mainWindow.ui`).

### Tab structure

The project view (`page_4` in the `stack` `QStackedWidget`) hosts a `QTabWidget` named `tabMain`. Tab indices are defined as class-level constants:

| Constant | Index | Content |
|---|---|---|
| `TabInfos` | 0 | General book info |
| `TabSummary` | 1 | Book summary |
| `TabPersos` | 2 | Characters |
| `TabPlots` | 3 | Plots |
| `TabWorld` | 4 | World elements |
| `TabOutline` | 5 | Outline tree |
| `TabRedac` | 6 | Writing editor |
| `TabDebug` | 7 | Debug (hidden by default) |

Sources: [manuskript/mainWindow.py:52-62]()

### Welcome / Project stack

The `QStackedWidget` named `stack` in `Ui_MainWindow` has two pages:

- **Index 0** — `welcomePage`: contains the `welcome` widget centered in a grid layout.
- **Index 1** — `page_4`: contains `tabMain` with all project tabs.

`switchToWelcome()` sets `stack.currentIndex(0)` and hides dock widgets and the toolbar. `switchToProject()` restores them and sets `stack.currentIndex(1)`.

[manuskript/mainWindow.py:227-248]()

**Diagram: MainWindow widget hierarchy**

```mermaid
graph TD
    MW["MainWindow\n(QMainWindow + Ui_MainWindow)"]
    stack["stack\n(QStackedWidget)"]
    welcomePage["welcomePage\n(index 0)"]
    page4["page_4\n(index 1)"]
    welcome["welcome\n(QWidget)"]
    tabMain["tabMain\n(QTabWidget)"]

    MW --> stack
    stack --> welcomePage
    stack --> page4
    welcomePage --> welcome
    page4 --> tabMain

    tabMain --> t0["TabInfos (0)"]
    tabMain --> t2["TabPersos (2)"]
    tabMain --> t3["TabPlots (3)"]
    tabMain --> t4["TabWorld (4)"]
    tabMain --> t5["TabOutline (5)"]
    tabMain --> t6["TabRedac (6)"]

    MW --> dckCheatSheet["dckCheatSheet\n(QDockWidget)"]
    MW --> dckNavigation["dckNavigation\n(QDockWidget)"]
    MW --> dckSearch["dckSearch\n(QDockWidget)"]
    MW --> toolbar["toolbar\n(collapsibleDockWidgets)"]
```

Sources: [manuskript/ui/mainWindow.py:14-60](), [manuskript/mainWindow.py:195-248]()

### Data models hosted by MainWindow

`MainWindow` owns all Qt data models. They are populated during `loadProject` / `loadDatas` and cleared during `closeProject`. The relevant attributes are:

| Attribute | Type | Purpose |
|---|---|---|
| `mdlOutline` | `outlineModel` | Scenes and chapters tree |
| `mdlCharacter` | `characterModel` | Characters list |
| `mdlPlots` | `plotModel` | Plots and subplots |
| `mdlWorld` | `worldModel` | World elements tree |
| `mdlFlatData` | `QStandardItemModel` | Book info / summary flat fields |
| `mdlLabels` | `QStandardItemModel` | Label definitions |
| `mdlStatus` | `QStandardItemModel` | Status definitions |

Sources: [manuskript/mainWindow.py:908-1100]() (see `loadDatas`, `clearData`)

### Navigation history

`MainWindow` tracks navigation using a `History` object (`manuskript/functions/history/History.py`). Each time the user changes the active tab or selects a different item, `pushHistory()` records a typed entry tuple such as `("character", id)` or `("redac", id)`. Back/forward navigation calls `history.back()` / `history.forward()`, which emits an event handled by `navigated()`.

[manuskript/mainWindow.py:824-906]()

### Auto-save timers

`MainWindow` runs two `QTimer` instances for auto-saving:

- `saveTimer` — fires every `settings.autoSaveDelay` minutes when `settings.autoSave` is `True`.
- `saveTimerNoChanges` — fires every `settings.autoSaveNoChangesDelay` seconds when idle, if `settings.autoSaveNoChanges` is `True`.

Both are wired to `saveDatas()`.

---

## Settings and Configuration

### `settings.py` — global module-level state

`manuskript/settings.py` holds all project-level and application-level preferences as **module-level variables**. They are plain Python values (dicts, bools, ints, strings). There are no classes; the module itself is the singleton.

Key variable groups:

| Variable / Group | Type | Purpose |
|---|---|---|
| `viewSettings` | `dict` | Per-view (Tree/Cork/Outline) color/icon/text rules |
| `textEditor` | `dict` | Editor font, margins, spacing, cursor, focus mode |
| `revisions` | `dict` | Revision-keeping rules and intervals |
| `autoSave`, `autoSaveDelay` | `bool`, `int` | Auto-save on timer |
| `autoSaveNoChanges`, `autoSaveNoChangesDelay` | `bool`, `int` | Auto-save on idle |
| `saveOnQuit` | `bool` | Save when closing project |
| `saveToZip` | `bool` | Write project as zip (legacy v0) |
| `spellcheck`, `dict` | `bool`, `str` | Spell-check enabled and dictionary name |
| `fullScreenTheme` | `str` | Theme filename for full-screen editor |
| `viewMode` | `str` | `"fiction"` or `"simple"` |
| `corkBackground` | `dict` | Cork board background image/color |
| `tooltipStyle` | `dict` | Custom tooltip colors |

Settings are serialized to/from JSON via `settings.save()` and `settings.load()`. They are embedded inside the project file (see [Project Persistence](#6)).

Some settings that apply at the OS/application level (style, language, font size, auto-load) are stored separately using Qt's `QSettings` with the organization name `"manuskript"` and application name `"manuskript"`.

**Diagram: Settings storage split**

```mermaid
graph LR
    SW["settingsWindow"]
    S["settings.py\n(module globals)"]
    QS["QSettings\n(OS registry / .ini)"]
    proj["Project file\nsettings.json"]

    SW -->|"writes style, translation, fontSize"| QS
    SW -->|"writes autoSave, viewSettings,\ntextEditor, etc."| S
    S -->|"save() / load()"| proj
    QS -->|"read at startup in prepare()"| app["QApplication\nstyle, font, translator"]
```

Sources: [manuskript/settings.py:1-187](), [manuskript/main.py:54-122](), [manuskript/settingsWindow.py:343-390]()

### `settingsWindow` — preferences UI

`settingsWindow` in `manuskript/settingsWindow.py` is a `QWidget` that extends `Ui_Settings` (generated from `manuskript/ui/settings_ui.ui`). It is opened by `MainWindow.settingsWindow()` and is not modal.

The window uses a `QListWidget` named `lstMenu` for category navigation and a `QStackedWidget` named `stack` to switch between category panels. Categories accessible via `setTab()`:

| Tab name | Index | Controls |
|---|---|---|
| `"General"` | 0 | Style, language, font size, auto-save, auto-load |
| `"Revisions"` | 1 | Revision retention rules |
| `"Views"` | 2 | Tree/Cork/Outline icon/text/background assignments |
| `"Labels"` | 3 | Label colors and names |
| `"Status"` | 4 | Status strings |
| `"Fullscreen"` | 5 | Full-screen theme editor |
| `"Style"` | 6 | Tooltip colors |

[manuskript/settingsWindow.py:324-338]()

Changes made in `settingsWindow` take effect immediately by writing directly to `settings` module globals or calling `QSettings`. The exception is style and language changes, which require an application restart to fully apply.

Sources: [manuskript/settingsWindow.py:30-330](), [manuskript/ui/settings_ui.py:14-60]()

### `initDefaultValues()` and `applyTooltipStyle()`

Two functions in `settings.py` require explicit calls:

- `initDefaultValues()` — called whenever a project is opened or created. Fills `textEditor["background"]` and `textEditor["fontColor"]` from the UI style palette if they are empty. [manuskript/settings.py:121-132]()
- `applyTooltipStyle()` — called during `prepare()`. If `tooltipStyle["useSystemDefaultsForTooltips"]` is `False`, applies a custom `QToolTip` stylesheet to `qApp`. [manuskript/settings.py:134-140]()

---

## Relationships to Other Subsystems

```mermaid
graph TD
    main["main.py\nrun / prepare / launch"]
    MW["MainWindow"]
    settings["settings.py"]
    SW["settingsWindow"]
    welcome["welcome"]
    loadSave["loadSave.py"]
    models["Data Models\n(outlineModel, characterModel,\nplotModel, worldModel)"]
    editors["mainEditor\n(UI)"]

    main -->|"instantiates"| MW
    MW -->|"owns"| models
    MW -->|"owns"| editors
    MW -->|"shows on open"| welcome
    MW -->|"opens"| SW
    SW -->|"reads/writes"| settings
    MW -->|"calls"| loadSave
    loadSave -->|"populates"| models
    settings -->|"saved inside project via"| loadSave
```

Sources: [manuskript/main.py:182-196](), [manuskript/mainWindow.py:64-194](), [manuskript/settingsWindow.py:30-40](), [manuskript/settings.py:142-187]()

---

# Page: Application Startup

# Application Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/main.py
- manuskript/settings.py
- manuskript/settingsWindow.py
- manuskript/ui/settings_ui.py
- manuskript/ui/settings_ui.ui

</details>



This page documents the application entry point in `manuskript/main.py`: how `run()`, `prepare()`, and `launch()` sequence the initialization of the Qt application, logging, translations, visual style, and the main window. It covers everything from the first Python import to the moment the event loop starts running.

For details on what `MainWindow` does after it is created, see [Main Window](#3.2). For user-configurable settings that are read during startup, see [Settings and Configuration](#3.3).

---

## Overview

Startup is split into three distinct phases to improve testability and avoid a known PyQt segfault class:

| Phase | Function | Responsibility |
|---|---|---|
| 1. Argument parsing & log init | `process_commandline()` + `manuskript.logging.setUp()` | Parse CLI args; configure console log handler |
| 2. Prepare | `prepare(arguments)` | Create `QApplication`, configure style/translations/icons, create `MainWindow` |
| 3. Launch | `launch(arguments, app, MW)` | Show window, install OS signal handlers, start event loop |

The split between `prepare` and `launch` is intentional: `prepare` can be called in isolation by the test suite (see [Testing](#11.2)) without entering the event loop.

Sources: [manuskript/main.py:304-320]()

---

## Entry Point: `run()`

`run()` is the top-level function called when the module is executed directly (`if __name__ == "__main__": run()`). It orchestrates the three phases in order:

**Startup flow diagram**

```mermaid
flowchart TD
    A["__main__"] --> B["run()"]
    B --> C["process_commandline(sys.argv[1:])"]
    C --> D["manuskript.logging.setUp(console_level)"]
    D --> E["prepare(arguments)"]
    E --> F["setup_signal_handlers(MW)"]
    F --> G["launch(arguments, app, MW)"]
    G --> H["qApp.exec_()"]
```

Sources: [manuskript/main.py:304-320]()

---

## Phase 1: Command-Line Parsing

`process_commandline(argv)` uses `argparse` to parse the following arguments:

| Argument | Type | Description |
|---|---|---|
| `filename` | positional, optional | Path to a `.msk` project file to open on startup. Validated by `is_valid_project()`. |
| `--console` | flag | Launches an embedded IPython Jupyter Qt Console for debugging. |
| `-v` / `--verbose` | count | Lowers the log level threshold. Each `-v` reduces the level by 10 (starting from WARNING=30). |
| `-L` / `--logfile` | string | Overrides the default log file path. |

The `is_valid_project(parser, arg)` validator enforces that the file has a `.msk` extension and exists on disk before the rest of startup proceeds.

`manuskript.logging.setUp(console_level=arguments.verbose)` is called immediately after parsing — before the `QApplication` is created — to configure the console log handler with the requested verbosity.

Sources: [manuskript/main.py:273-301](), [manuskript/main.py:311-313]()

---

## Phase 2: `prepare(arguments, tests=False)`

`prepare()` performs all initialization that requires a `QApplication` instance. It returns `(app, MW)`.

### QApplication Initialization

```
QApplication.setAttribute(Qt.AA_ShareOpenGLContexts, True)  # must precede QApplication()
app = QApplication(sys.argv)
app.setOrganizationName("manuskript")
app.setOrganizationDomain("www.theologeek.ch")
app.setApplicationName("manuskript")
app.setApplicationVersion(getVersion())
```

When `tests=True`, the organization and application names are suffixed with `_tests` to isolate test `QSettings` from production settings.

### Logging (File and Qt Integration)

After `QApplication` is created, the default log file location becomes available. Three logging steps follow:

1. `manuskript.logging.logToFile(logfile=arguments.logfile)` — begins writing to disk.
2. `manuskript.logging.integrateQtLogging()` — routes Qt's own log messages into Python's `logging`.
3. `manuskript.logging.logRuntimeInformation()` — records Python, Qt, and OS version strings.

Sources: [manuskript/main.py:36-44]()

### Application Style

Style is set in two steps: first the default `"Fusion"` style is applied, then the user's saved preference (if any) overrides it:

```python
app.setStyle("Fusion")
settings = QSettings(app.organizationName(), app.applicationName())
if settings.contains("applicationStyle"):
    app.setStyle(settings.value("applicationStyle"))
```

The key `applicationStyle` is written by `settingsWindow.setStyle()` in [manuskript/settingsWindow.py:343-347]().

### Translation Loading

**Translation resolution diagram**

```mermaid
flowchart TD
    A["prepare()"] --> B{"QSettings contains\n'applicationTranslation'?"}
    B -- "Yes" --> C["translation = settings.value('applicationTranslation')\nsource = 'user setting'"]
    B -- "No" --> D["translation = QLocale().uiLanguages()\nsource = 'available ui languages'"]
    C --> E["activateTranslation(translation, source)"]
    D --> E
    E --> F{"translation == ''?"}
    F -- "Yes (builtin English)" --> G["Use builtin U.S. English"]
    F -- "No" --> H{"translation is str?"}
    H -- "Yes" --> I["tryLoadTranslation(translation, appPath('i18n'))"]
    H -- "No (list of language codes)" --> J["Iterate codes:\ntryLoadTranslation('manuskript_LC.qm')"]
    J --> K{"en_US in list?"}
    K -- "Yes" --> G
    K -- "No, and load succeeded" --> L["app.installTranslator(appTranslator)"]
    I --> L
```

`tryLoadTranslation()` delegates to `QTranslator.load()`, which applies Qt's own locale-simplification heuristics (e.g. `manuskript_en_US.qm` → `manuskript_en.qm` → `manuskript.qm`). The `resetTranslation()` call at the start of `activateTranslation()` removes any previously installed translator before installing the new one.

Sources: [manuskript/main.py:59-122]()

### Windows Dark Theme Support

`respectSystemDarkThemeSetting()` runs only on Windows. It reads the registry key:

```
HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize
```

If `AppsUseLightTheme == 0`, a `QPalette` with dark colors is constructed and applied to the application via `app.setPalette(darkPalette)`.

Sources: [manuskript/main.py:124-166]()

### Tooltip Style

`manuskript_settings.applyTooltipStyle()` is called at [manuskript/main.py:170]() to apply a custom `QToolTip` stylesheet if the user has disabled system-default tooltips. The function is defined in [manuskript/settings.py:134-140]().

### Font Size

```python
if settings.contains("appFontSize"):
    f = qApp.font()
    f.setPointSize(settings.value("appFontSize", type=int))
    app.setFont(f)
```

The key `appFontSize` is written by `settingsWindow.setAppFontSize()`.

Sources: [manuskript/main.py:175-179]()

### Icon Theme

```python
QIcon.setThemeSearchPaths(QIcon.themeSearchPaths() + [appPath("icons")])
QIcon.setThemeName("NumixMsk")
```

This makes `QIcon.fromTheme()` calls resolve against the bundled `NumixMsk` icon set under the `icons/` directory.

Sources: [manuskript/main.py:172-173]()

### MainWindow Creation and Auto-Load Project

`MainWindow` is imported and instantiated at the end of `prepare()`. The system cursor flash time is cached on the instance for later use by `settingsWindow.setApplicationCursorBlinking()`:

```python
MW = MainWindow()
MW._defaultCursorFlashTime = qApp.cursorFlashTime()
```

If a `.msk` filename was passed on the command line, it is stored for deferred loading:

```python
if arguments.filename is not None and arguments.filename[-4:] == ".msk":
    path = os.path.abspath(arguments.filename)
    MW._autoLoadProject = path
```

`MainWindow` itself reads `MW._autoLoadProject` after the event loop starts to trigger the actual file load. The auto-load-last-project feature (the `autoLoad` `QSettings` key) is handled separately inside `MainWindow`.

Sources: [manuskript/main.py:182-197]()

---

## Phase 3: `launch(arguments, app, MW)`

`launch()` shows the window and starts the Qt event loop.

```mermaid
flowchart TD
    A["launch(arguments, app, MW)"] --> B["MW.show()"]
    B --> C{"arguments.console?"}
    C -- "Yes" --> D["IPKernelApp.instance()\nkernel.initialize(['python', '--matplotlib=qt'])\nconnect_qtconsole(...)"]
    D --> E["kernel.start()\n(replaces exec_())"]
    C -- "No" --> F["qApp.exec_()"]
    F --> G["qApp.deleteLater()"]
    E --> G
```

When `--console` is active, `IPKernelApp` replaces `qApp.exec_()` as the event loop driver. The variables `MW`, `app`, `kernel`, and `console` are exported into the IPython namespace. A `console_cleanup` slot connected to `app.lastWindowClosed` ensures the console subprocess and kernel I/O loop are torn down when the main window is closed.

If IPython is unavailable despite `--console` being passed, the error is printed and `qApp.exec_()` runs instead.

Sources: [manuskript/main.py:199-255]()

---

## OS Signal Handling

`setup_signal_handlers(MW)` registers handlers for `SIGINT` and `SIGTERM` after `prepare()` returns and before `launch()` is called:

```python
signal.signal(signal.SIGINT,  sigint_handler("SIGINT",  MW))
signal.signal(signal.SIGTERM, sigint_handler("SIGTERM", MW))
```

`sigint_handler(sig, MW)` returns a closure that logs the signal name and calls `MW.close()`, which triggers Qt's normal window-close path (including save-on-quit logic).

Sources: [manuskript/main.py:258-270]()

---

## `QSettings` Keys Read at Startup

The following `QSettings` keys are consulted during `prepare()`. They are stored under the organization/application name pair `("manuskript", "manuskript")`.

| Key | Type | Where read | Where written |
|---|---|---|---|
| `applicationStyle` | `str` | `prepare()` [main.py:55-57]() | `settingsWindow.setStyle()` |
| `applicationTranslation` | `str` | `prepare()` [main.py:112-115]() | `settingsWindow.setTranslation()` |
| `appFontSize` | `int` | `prepare()` [main.py:176-179]() | `settingsWindow.setAppFontSize()` |
| `autoLoad` | `bool` | `MainWindow` (after startup) | `settingsWindow.saveSettingsChanged()` |

Sources: [manuskript/main.py:54-57](), [manuskript/main.py:112-122](), [manuskript/main.py:176-179](), [manuskript/settingsWindow.py:343-366]()

---

## Faulthandler

At module import time, before any function runs, `faulthandler.enable()` is called unconditionally:

```python
try:
    faulthandler.enable()
except (AttributeError, RuntimeError):
    print("Faulthandler failed")
```

This writes a C-level stack trace to `stderr` if the interpreter receives a fatal signal such as `SIGSEGV`, which is useful for diagnosing segfaults in Qt's C++ layer.

Sources: [manuskript/main.py:3-20]()

---

# Page: Main Window

# Main Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/mainWindow.py
- manuskript/ui/collapsibleDockWidgets.py
- manuskript/ui/collapsibleGroupBox2.py
- manuskript/ui/highlighters/searchResultHighlighters/outlineSearchResultHighlighter.py
- manuskript/ui/mainWindow.py
- manuskript/ui/mainWindow.ui
- manuskript/ui/welcome.py

</details>



The `MainWindow` class is the central hub of the Manuskript application. It owns all data models, hosts the complete project UI, manages the welcome/project toggle, coordinates dock widgets, and routes every menu command to the appropriate subsystem.

This page covers the structure and behavior of `MainWindow` itself. For the application startup sequence that creates the `MainWindow` instance, see [Application Startup](#3.1). For the individual editor, tab, and view components that live inside `MainWindow`, see [Main Editor](#5.1) and [Views and Delegates](#5.4). For how projects are read from and written to disk, see [Project Persistence](#6).

---

## Class Overview

`MainWindow` is defined in [manuskript/mainWindow.py:49-49]() and inherits from both `QMainWindow` and `Ui_MainWindow`.

```
class MainWindow(QMainWindow, Ui_MainWindow):
```

`Ui_MainWindow` is the PyQt5-generated class in [manuskript/ui/mainWindow.py:14-14](), compiled from the Qt Designer file [manuskript/ui/mainWindow.ui](). It provides the full widget hierarchy as Python attributes on `self`.

**Sources:** [manuskript/mainWindow.py:1-48](), [manuskript/ui/mainWindow.py:1-15]()

---

## Initialization Sequence

`__init__` runs in a fixed order:

| Step | Call | Purpose |
|---|---|---|
| 1 | `setupUi(self)` | Build the entire widget tree from the compiled `.ui` definition |
| 2 | `readSettings()` | Restore window geometry, splitter positions, toolbar state |
| 3 | `setupMoreUi()` | Create models, delegates, dock toolbar, make signal connections |
| 4 | `welcome.updateValues()` | Populate recent files list and auto-load checkbox |
| 5 | `switchToWelcome()` | Display the welcome screen and hide project-specific docks |

Key instance variables established at construction:

| Variable | Type | Purpose |
|---|---|---|
| `currentProject` | `str` or `None` | Absolute path to the open `.msk` file |
| `projectDirty` | `bool` or `None` | Whether there are unsaved changes |
| `_lastFocus` | `QWidget` or `None` | Last focused widget among `treeRedacOutline` and `mainEditor` |
| `_lastMDEditView` | `MDEditView` or `None` | Last focused Markdown editor, for routing format commands |
| `history` | `History` | Navigation history stack |
| `sessionStartWordCount` | `int` | Word count snapshot at session start, used by targets |
| `td` | `TargetsDialog` or `None` | Non-modal targets window |
| `fw` | `frequencyAnalyzer` or `None` | Non-modal frequency window |

**Sources:** [manuskript/mainWindow.py:64-194]()

---

## Widget Hierarchy

**Diagram: MainWindow widget structure**

```mermaid
graph TD
    MW["MainWindow\n(QMainWindow + Ui_MainWindow)"]
    CW["centralwidget\n(QWidget)"]
    stack["stack\n(QStackedWidget)"]
    wp["welcomePage\n(index 0)"]
    p4["page_4\n(index 1)"]
    welcome["welcome\n(QWidget)"]
    tabMain["tabMain\n(QTabWidget)"]

    MW --> CW
    CW --> stack
    stack --> wp
    stack --> p4
    wp --> welcome
    p4 --> tabMain

    tabMain --> T0["lytTabOverview\n(Tab 0: General)"]
    tabMain --> T1["lytTabSummary\n(Tab 1: Summary)"]
    tabMain --> T2["lytTabPersos\n(Tab 2: Characters)"]
    tabMain --> T3["lytTabPlot\n(Tab 3: Plots)"]
    tabMain --> T4["lytTabWorld\n(Tab 4: World)"]
    tabMain --> T5["lytTabOutline\n(Tab 5: Outline)"]
    tabMain --> T6["lytTabRedac\n(Tab 6: Write)"]
```

**Sources:** [manuskript/ui/mainWindow.ui:1-135](), [manuskript/ui/mainWindow.py:25-53]()

---

## Stack: Welcome vs Project View

The central widget holds a `QStackedWidget` named `stack` with exactly two pages.

| Index | Page name | When visible |
|---|---|---|
| 0 | `welcomePage` | No project is open |
| 1 | `page_4` | A project is loaded |

Switching is controlled by two methods:

- **`switchToWelcome()`** — [manuskript/mainWindow.py:227-240]()
  - Calls `updateDockVisibility()` to save and hide the three dock widgets
  - Hides `self.toolbar`
  - Sets `self.stack.setCurrentIndex(0)`

- **`switchToProject()`** — [manuskript/mainWindow.py:242-248]()
  - Calls `updateDockVisibility(restore=True)` to restore dock visibility
  - Shows `self.toolbar`
  - Sets `self.stack.setCurrentIndex(1)`

### Dock Visibility During Switching

`updateDockVisibility` manages `_dckVisibility`, a dict keyed by dock `objectName`. On the very first call, a sentinel `"LOCK"` key prevents saving the initial (all-hidden) state, ensuring that docks appear correctly when a project is loaded.

The three managed docks are:
- `dckCheatSheet`
- `dckNavigation`
- `dckSearch`

**Sources:** [manuskript/mainWindow.py:195-248]()

---

## Main Tab Interface

When a project is open, `tabMain` (a `QTabWidget`) provides the primary navigation. Tab indexes are defined as class-level constants:

```python
TabInfos    = 0   # General book info
TabSummary  = 1   # Book summary (sentence/paragraph/page/full)
TabPersos   = 2   # Characters
TabPlots    = 3   # Plots
TabWorld    = 4   # World-building
TabOutline  = 5   # Structural outline
TabRedac    = 6   # Writing editor
TabDebug    = 7   # Debug (hidden unless SHOW_DEBUG_TAB is True)
```

`tabMainChanged()` fires on every tab switch. It updates the enabled state of the Organize and Edit menu items (those items are only active on `TabRedac`) and pushes a new entry to the navigation history.

**Diagram: Tab-to-content mapping**

```mermaid
graph LR
    tabMain["tabMain\n(QTabWidget)"]

    tabMain -->|"index 0"| OV["lytTabOverview\nBook info, Author"]
    tabMain -->|"index 1"| SU["lytTabSummary\nSituation, cmbSummary\ntabSummary (stacked)"]
    tabMain -->|"index 2"| PE["lytTabPersos\nlstCharacters + tabPersos"]
    tabMain -->|"index 3"| PL["lytTabPlot\nlstPlots + tabPlot"]
    tabMain -->|"index 4"| WO["lytTabWorld\ntreeWorld + world fields"]
    tabMain -->|"index 5"| OT["lytTabOutline\ntreeOutlineOutline"]
    tabMain -->|"index 6"| RE["lytTabRedac\ntreeRedacOutline + mainEditor"]
```

**Sources:** [manuskript/mainWindow.py:52-59](), [manuskript/mainWindow.py:254-311](), [manuskript/ui/mainWindow.ui:131-145]()

---

## Dock Widget Toolbar

`self.toolbar` is an instance of `collapsibleDockWidgets` defined in [manuskript/ui/collapsibleDockWidgets.py:10-10](). It is a `QToolBar` that renders every `QDockWidget` in the window as a vertical toggle button. When a dock is toggled, `collapsibleDockWidgets` shows or hides the corresponding dock widget.

`collapsibleDockWidgets` also supports `addCustomWidget()` for non-dock widgets that need similar toggle-button control, using an optional `group` parameter to cluster buttons that should only appear together. The `setCurrentGroup()` method shows only buttons from the given group.

State is persisted through `saveState()` and `restoreState()` methods on the toolbar instance, which `MainWindow.saveSettings()` and `MainWindow.readSettings()` call as part of the overall window state save/restore cycle.

**Sources:** [manuskript/ui/collapsibleDockWidgets.py:10-135](), [manuskript/mainWindow.py:236-248]()

---

## Menu System and Command Routing

`MainWindow.__init__` connects every menu action to a handler. The handlers are organized into sections:

**Diagram: Menu action routing**

```mermaid
graph TD
    subgraph "File Menu"
        actOpen["actOpen"] -->|"triggered"| openFile["welcome.openFile()"]
        actSave["actSave"] -->|"triggered"| saveDatas["saveDatas()"]
        actSaveAs["actSaveAs"] -->|"triggered"| saveAsFile["welcome.saveAsFile()"]
        actImport["actImport"] -->|"triggered"| doImport["doImport()"]
        actCompile["actCompile"] -->|"triggered"| doCompile["doCompile()"]
        actCloseProject["actCloseProject"] -->|"triggered"| closeProject["closeProject()"]
    end

    subgraph "Edit Menu"
        actCopy["actCopy"] -->|"triggered"| documentsCopy["documentsCopy()"]
        actSearch["actSearch"] -->|"triggered"| doSearch["doSearch()"]
        actFormatBold["actFormatBold"] -->|"triggered"| formatBold["formatBold()"]
    end

    subgraph "Organize Menu"
        actMoveUp["actMoveUp"] -->|"triggered"| documentsMoveUp["documentsMoveUp()"]
        actSplitCursor["actSplitCursor"] -->|"triggered"| documentsSplitCursor["documentsSplitCursor()"]
        actMerge["actMerge"] -->|"triggered"| documentsMerge["documentsMerge()"]
    end

    subgraph "Navigate Menu"
        actBack["actBack"] -->|"triggered"| navigateBack["navigateBack()"]
        actForward["actForward"] -->|"triggered"| navigateForward["navigateForward()"]
    end

    subgraph "Tools Menu"
        actToolFrequency["actToolFrequency"] -->|"triggered"| frequencyAnalyzer["frequencyAnalyzer()"]
        actToolTargets["actToolTargets"] -->|"triggered"| sessionTargets["sessionTargets()"]
    end
```

### Focus-Based Command Delegation

Edit and Organize commands follow a consistent delegation pattern. `_lastFocus` holds the last focused widget between `treeRedacOutline` and `mainEditor`. Commands are passed directly to whatever had focus last:

```
def documentsCopy(self):
    if self._lastFocus: self._lastFocus.copy()
```

Format commands (bold, italic, headers, etc.) are delegated to `_lastMDEditView` via `callLastMDEditView()`:

```
def callLastMDEditView(self, functionName, param=[]):
    if self._lastMDEditView:
        function = getattr(self._lastMDEditView, functionName)
        function(*param)
```

`focusChanged(old, new)` is connected to `qApp.focusChanged`. It walks the parent chain of the newly focused widget to determine if it belongs to `treeRedacOutline` or `mainEditor`, and updates `_lastFocus` accordingly. It also separately checks if the focused widget is a subclass of `MDEditView` and updates `_lastMDEditView`.

**Sources:** [manuskript/mainWindow.py:107-183](), [manuskript/mainWindow.py:313-336](), [manuskript/mainWindow.py:739-820]()

---

## Navigation History

`MainWindow` maintains a navigation history through a `History` instance at `self.history` (from `manuskript/functions/history/History.py`).

Every time the user switches tabs, selects a character, plot, world element, or outline item, `pushHistory(entry)` is called with a typed tuple:

| Tuple form | Triggered when |
|---|---|
| `("main", tabIndex)` | General tab switch |
| `("character", characterID)` | Character selected |
| `("plot", plotID)` | Plot selected |
| `("world", worldID)` | World element selected |
| `("outline", itemID)` | Outline item selected |
| `("redac", itemID)` | Write-tab item selected |

`pushHistory` decides whether to call `history.replace(entry)` (if the previous selection was empty) or `history.next(entry)` (otherwise). This avoids polluting the history with transient empty selections.

`navigated(event)` is connected to `self.history`'s navigation signal. When back/forward is triggered, it reads `event.entry`, switches to the appropriate tab, and selects the appropriate item. It also enables/disables `actBack` and `actForward` based on the history cursor position.

**Sources:** [manuskript/mainWindow.py:822-906]()

---

## Data Models

`MainWindow` owns all data models. They are created during `setupMoreUi()` (called from `__init__`) and populated either from disk via `loadProject()` or from defaults via `loadEmptyDatas()`.

**Diagram: Model ownership and tab binding**

```mermaid
graph TD
    MW["MainWindow"]

    MW -->|"owns"| mdlFlatData["mdlFlatData\n(QStandardItemModel)\nBook info + summary rows"]
    MW -->|"owns"| mdlOutline["mdlOutline\n(outlineModel)\nScenes and chapters"]
    MW -->|"owns"| mdlCharacter["mdlCharacter\n(characterModel)\nCharacters"]
    MW -->|"owns"| mdlPlots["mdlPlots\n(plotModel)\nPlots and subplots"]
    MW -->|"owns"| mdlWorld["mdlWorld\n(worldModel)\nWorld elements"]
    MW -->|"owns"| mdlLabels["mdlLabels\n(QStandardItemModel)\nLabel options"]
    MW -->|"owns"| mdlStatus["mdlStatus\n(QStandardItemModel)\nStatus options"]

    mdlFlatData -->|"bound to"| T01["General + Summary tabs"]
    mdlCharacter -->|"bound to"| T2["lstCharacters\n(characterTreeView)"]
    mdlPlots -->|"bound to"| T3["lstPlots\n(plotTreeView)"]
    mdlWorld -->|"bound to"| T4["treeWorld"]
    mdlOutline -->|"bound to"| T5["treeOutlineOutline"]
    mdlOutline -->|"bound to"| T6["treeRedacOutline + mainEditor"]
```

**Sources:** [manuskript/mainWindow.py:20-24](), [manuskript/ui/welcome.py:437-512]()

---

## Tab-Specific Behavior

### Characters Tab (`TabPersos`)

When a character is selected in `lstCharacters`, `handleCharacterSelectionChanged()` fires. For a single selection, it calls `changeCurrentCharacter(character)`, which updates all the form fields (`txtPersoName`, `sldPersoImportance`, `txtPersoMotivation`, etc.) by calling `setCurrentModelIndex(index)` on each.

For multi-selection, `setPersoBulkMode(True)` is invoked. This replaces the `tabPersos` content with a `Ui_BulkInfoManager` widget that allows batching name/value info additions across multiple characters at once. When bulk mode is disabled, the original tabs are restored from `tabsData` (saved by `saveCharacterTabs()` at startup).

### Plots Tab (`TabPlots`)

`changeCurrentPlot()` is called when `lstPlots` selection changes. It enables `tabPlot`, binds the name/description/result/importance fields via `setCurrentModelIndex`, and sets the root index of `lstSubPlots` to the `Plot.steps` column of the selected plot. `changeCurrentSubPlot(index)` binds `txtSubPlotSummary` to the selected subplot row.

### World Tab (`TabWorld`)

`changeCurrentWorld()` binds `txtWorldName`, `txtWorldDescription`, `txtWorldPassion`, and `txtWorldConflict` by calling `setCurrentModelIndex` on the selected `treeWorld` index.

### Write Tab (`TabRedac`)

The write tab hosts `treeRedacOutline` (a tree view of the same `mdlOutline`) on the left and `mainEditor` on the right. `openIndex(index)` and `openIndexes(indexes)` are called by other subsystems to programmatically open items in the editor.

**Sources:** [manuskript/mainWindow.py:371-532](), [manuskript/mainWindow.py:617-688](), [manuskript/mainWindow.py:692-730]()

---

## Project Lifecycle

The three lifecycle methods on `MainWindow` form a clean state machine:

```mermaid
stateDiagram-v2
    [*] --> Welcome: "switchToWelcome()\n(on startup)"
    Welcome --> ProjectLoaded: "loadProject(path)"
    ProjectLoaded --> Welcome: "closeProject()"
    ProjectLoaded --> ProjectLoaded: "saveDatas()\nor auto-save"
    ProjectLoaded --> Welcome: "loadProject(other_path)\n(close first)"
```

**`loadProject(project, loadFromFile=True)`**
- Sets `self.currentProject`
- Calls `loadSave.loadProject(self)` if loading from file
- Calls `self.setupModels()` to wire models to views
- Calls `switchToProject()`
- Enables all menus
- Starts the auto-save timer

**`saveDatas(project=None)`**
- Delegates to `loadSave.saveProject(self)`
- Resets `projectDirty` flag
- Updates window title

**`closeProject()`**
- Prompts for save if `projectDirty`
- Clears all models
- Calls `switchToWelcome()`
- Disables all menus

**Sources:** [manuskript/mainWindow.py:107-113](), [manuskript/mainWindow.py:908-960]()

---

## Settings and Dialogs Launched from MainWindow

`MainWindow` is the entry point for several modal and non-modal dialogs:

| Method | Dialog | Modal? |
|---|---|---|
| `settingsWindow()` | `settingsWindow` | Yes |
| `settingsLabel()` | Label editor dialog | Yes |
| `settingsStatus()` | Status editor dialog | Yes |
| `doImport()` | `importerDialog` | Yes |
| `doCompile()` | `exporterDialog` | Yes |
| `frequencyAnalyzer()` | `frequencyAnalyzer` | No (stored in `self.fw`) |
| `sessionTargets()` | `TargetsDialog` | No (stored in `self.td`) |
| `about()` | `aboutDialog` | Yes |
| `doSearch()` | Shows `dckSearch` dock | N/A (dock) |

For settings details, see [Settings and Configuration](#3.3). For import/export dialogs, see [Importing Content](#7) and [Exporting Content](#8).

**Sources:** [manuskript/mainWindow.py:130-134](), [manuskript/mainWindow.py:176-181]()

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/main.py
- manuskript/settings.py
- manuskript/settingsWindow.py
- manuskript/ui/settings_ui.py
- manuskript/ui/settings_ui.ui

</details>



This page documents the settings subsystem: the `manuskript/settings.py` global module, the `settingsWindow` UI class, all configurable options, and how preferences are persisted. For information on how settings are loaded at application startup, see [Application Startup](#3.1). For how project settings are written to disk as part of a save operation, see [Project Persistence](#6).

---

## Overview

Manuskript uses two independent persistence mechanisms for settings:

1. **Qt `QSettings`** — stores a small set of application-level preferences that survive across projects (style, language, font size, auto-load flag). These are written by `manuskript/main.py` and `manuskript/settingsWindow.py` using the platform-native registry/INI backend under the organization name `manuskript`.

2. **`manuskript/settings.py` module** — holds all other preferences as plain Python module-level variables. These are serialized to JSON via `settings.save()` and loaded via `settings.load()`, and are stored inside the project's `settings` file on disk.

The `settingsWindow` class reads from and writes to both mechanisms depending on which setting is being changed.

---

## The `settings.py` Module

[manuskript/settings.py:1-120]()

`settings.py` is not a class — it is a flat Python module where every variable at module scope is a live setting. Other modules import it with `from manuskript import settings` and read or write attributes directly (e.g., `settings.autoSave = True`).

### Module-Level Variables (Defaults)

The following tables list all variables defined at module scope and their default values.

**Scalar settings**

| Variable | Default | Description |
|---|---|---|
| `spellcheck` | `False` | Whether spell-checking is enabled |
| `dict` | `None` | Name of the active spell-check dictionary |
| `corkSizeFactor` | `100` | Zoom factor for cork board index cards |
| `folderView` | `"cork"` | Default view for folder items (`"cork"` or `"text"`) |
| `lastTab` | `0` | Last active main window tab index |
| `openIndexes` | `[""]` | List of model index paths open in the editor |
| `progressChars` | `False` | Show character count next to word count in progress |
| `countSpaces` | `True` | Count spaces in character count |
| `autoSave` | `False` | Enable timed auto-save |
| `autoSaveDelay` | `5` | Auto-save interval in minutes |
| `autoSaveNoChanges` | `True` | Save after a period with no changes |
| `autoSaveNoChangesDelay` | `5` | Inactivity period in seconds before saving |
| `saveOnQuit` | `True` | Save project when closing it |
| `saveToZip` | `False` | Save project as single zip file instead of folder |
| `corkStyle` | `"new"` | Cork board card style (`"old"` or `"new"`) |
| `defaultTextType` | `"md"` | Default text format for new scene items |
| `fullScreenTheme` | `"spacedreams"` | Name of the active full-screen editor theme |
| `viewMode` | `"fiction"` | Project view mode (`"fiction"` or `"simple"`) |
| `dontShowDeleteWarning` | `False` | Suppress delete confirmation dialog |

**`outlineViewColumns`** defaults to a list of `Outline` enum values: `title`, `POV`, `status`, `compile`, `wordCount`, `goal`, `goalPercentage`, `label`.

**Dict settings**

| Variable | Keys |
|---|---|
| `viewSettings` | `"Tree"`, `"Cork"`, `"Outline"` sub-dicts, each with `"Icon"`, `"Text"`, `"Background"` (and additional keys per view) |
| `fullscreenSettings` | `"autohide-top"`, `"autohide-bottom"`, `"autohide-left"` |
| `corkBackground` | `"color"` (`"#926239"`), `"image"` (`"writingdesk"`) |
| `textEditor` | Font, color, spacing, cursor, layout keys (see below) |
| `revisions` | `"keep"`, `"smartremove"`, `"rules"` |
| `frequencyAnalyzer` | `"wordMin"`, `"wordExclude"`, `"phraseMin"`, `"phraseMax"` |
| `tooltipStyle` | `"useSystemDefaultsForTooltips"`, `"textColor"`, `"backgroundColor"`, `"borderColor"` |

**`textEditor` dict keys and defaults**

| Key | Default | Description |
|---|---|---|
| `"background"` | `""` (filled by `initDefaultValues`) | Editor background color |
| `"fontColor"` | `""` (filled by `initDefaultValues`) | Editor text color |
| `"font"` | system font string | Editor font family + size |
| `"misspelled"` | `"#F00"` | Underline color for misspelled words |
| `"lineSpacing"` | `100` | Line spacing as percentage |
| `"tabWidth"` | `20` | Tab stop width in pixels |
| `"indent"` | `False` | Indent first line of paragraphs |
| `"spacingAbove"` | `5` | Paragraph spacing above in pixels |
| `"spacingBelow"` | `5` | Paragraph spacing below in pixels |
| `"textAlignment"` | `0` | 0=left, 1=center, 2=right, 3=justify |
| `"cursorWidth"` | `1` | Cursor width in pixels (1=standard) |
| `"cursorNotBlinking"` | `False` | Disable cursor blink |
| `"maxWidth"` | `600` | Maximum text column width in pixels (0=unlimited) |
| `"marginsLR"` | `0` | Left/right margins in pixels |
| `"marginsTB"` | `20` | Top/bottom margins in pixels |
| `"backgroundTransparent"` | `False` | Make editor background transparent |
| `"alwaysCenter"` | `False` | Typewriter mode (keep cursor centered) |
| `"focusMode"` | `False` | Focus mode: `False`, `"sentence"`, `"line"`, `"paragraph"` |

### Key Functions

[manuskript/settings.py:121-141]()

**`initDefaultValues()`** is called every time a project is opened or created. It fills in color defaults that depend on the current Qt palette (`S.base` and `S.text` from `manuskript/ui/style.py`), which are not known at module import time.

**`applyTooltipStyle()`** applies a `QToolTip` CSS rule to `qApp` if `tooltipStyle["useSystemDefaultsForTooltips"]` is `False`. Called from `manuskript/main.py` during `prepare()`.

[manuskript/settings.py:142-187]()

**`save(filename=None, protocol=None)`** serializes all module-level variables into a JSON string. The function collects all settings into a local `allSettings` dict and returns `json.dumps(...)` with sorted keys and indent of 4.

[manuskript/settings.py:190-357]()

**`load(string, fromString=False, protocol=None)`** parses a JSON string and assigns each key back to the corresponding global variable. It handles missing keys for backward compatibility by inserting defaults for settings added in newer versions (e.g., `"cursorNotBlinking"` added in 0.6.0, `"alwaysCenter"` in 0.7.0). It also converts `revisions["rules"]` keys from JSON strings back to integers (JSON forces all keys to strings).

---

## Persistence Architecture

**Diagram: Two-Tier Settings Persistence**

```mermaid
flowchart TD
    subgraph "Application Layer (QSettings)"
        QS["QSettings\n(org: manuskript, app: manuskript)"]
        qs_style["key: applicationStyle"]
        qs_trans["key: applicationTranslation"]
        qs_font["key: appFontSize"]
        qs_load["key: autoLoad"]
        QS --> qs_style
        QS --> qs_trans
        QS --> qs_font
        QS --> qs_load
    end

    subgraph "Project Layer (settings.py JSON)"
        SP["settings.py module variables"]
        sp_view["viewSettings"]
        sp_editor["textEditor"]
        sp_rev["revisions"]
        sp_cork["corkBackground / corkStyle"]
        sp_save["autoSave / saveOnQuit / saveToZip"]
        sp_tooltip["tooltipStyle"]
        SP --> sp_view
        SP --> sp_editor
        SP --> sp_rev
        SP --> sp_cork
        SP --> sp_save
        SP --> sp_tooltip
    end

    main_py["main.py prepare()"] -->|"reads at startup"| QS
    settingsWindow_py["settingsWindow.py\nsettingsWindow"] -->|"writes on change"| QS
    settingsWindow_py -->|"writes on change"| SP
    loadSave_py["loadSave.py\n(version_1.py)"] -->|"settings.save() / settings.load()"| SP
```

Sources: [manuskript/main.py:53-58](), [manuskript/main.py:112-119](), [manuskript/main.py:176-179](), [manuskript/settingsWindow.py:343-366](), [manuskript/settings.py:142-358]()

---

## The `settingsWindow` Class

[manuskript/settingsWindow.py:30-323]()

`settingsWindow` is defined in `manuskript/settingsWindow.py`. It inherits from `QWidget` and mixes in `Ui_Settings` (the auto-generated class from `manuskript/ui/settings_ui.py`). It is instantiated by `MainWindow` and opened as a separate dialog.

The UI layout uses a side `QListWidget` (`lstMenu`) as a navigation panel, with a `QStackedWidget` (`stack`) that swaps the visible panel when a list item is selected. The `setTab()` method maps tab names to stack indices.

**Diagram: `settingsWindow` Tab Structure and Corresponding Code Handlers**

```mermaid
flowchart LR
    lstMenu["lstMenu\n(QListWidget)"] --> tab0["General\n(stackedWidgetPage1)"]
    lstMenu --> tab1["Revisions\n(page_3)"]
    lstMenu --> tab2["Views\n(stackedWidgetPage2)"]
    lstMenu --> tab3["Labels\n(stackedWidgetPage3)"]
    lstMenu --> tab4["Status\n(stackedWidgetPage4)"]
    lstMenu --> tab5["Fullscreen\n(stackedWidgetPage5)"]
    lstMenu --> tab6["Style\n(stackedWidgetPage6)"]

    tab0 --> h0a["setStyle()"]
    tab0 --> h0b["setTranslation()"]
    tab0 --> h0c["setAppFontSize()"]
    tab0 --> h0d["saveSettingsChanged()"]
    tab0 --> h0e["charSettingsChanged()"]

    tab1 --> h1["revisionsSettingsChanged()"]

    tab2 --> h2a["viewSettingsChanged()"]
    tab2 --> h2b["outlineColumnsChanged()"]
    tab2 --> h2c["treeViewSettignsChanged()"]
    tab2 --> h2d["updateEditorSettings()"]
    tab2 --> h2e["setCorkBackground()"]
    tab2 --> h2f["setCorkStyle()"]

    tab5 --> h5["populatesThemesList()\nloadTheme()\nsaveTheme()"]

    tab6 --> h6["toggleTooltipCustomization()\nchooseTooltipTextColor()\nchooseTooltipBackgroundColor()\nchooseTooltipBorderColor()"]
```

Sources: [manuskript/settingsWindow.py:30-323](), [manuskript/ui/settings_ui.ui:22-57]()

### General Tab

[manuskript/settingsWindow.py:64-140]()

| Widget | Setting changed | Storage |
|---|---|---|
| `cmbStyle` | Qt application style | `QSettings` key `applicationStyle` |
| `cmbTranslation` | UI language | `QSettings` key `applicationTranslation` |
| `spnGeneralFontSize` | Application font point size | `QSettings` key `appFontSize` |
| `chkProgressChars` | `settings.progressChars` | Project JSON |
| `chkAutoLoad` | Auto-load last project | `QSettings` key `autoLoad` |
| `chkAutoSave` | `settings.autoSave` | Project JSON |
| `txtAutoSave` | `settings.autoSaveDelay` (minutes) | Project JSON |
| `chkAutoSaveNoChanges` | `settings.autoSaveNoChanges` | Project JSON |
| `txtAutoSaveNoChanges` | `settings.autoSaveNoChangesDelay` (seconds) | Project JSON |
| `chkSaveOnQuit` | `settings.saveOnQuit` | Project JSON |
| `chkSaveToZip` | `settings.saveToZip` | Project JSON |

`setStyle()` both applies the style immediately via `qApp.setStyle(style)` and persists it to `QSettings`. `setTranslation()` only persists the translation filename; the change takes effect on next restart. `setAppFontSize()` applies the font immediately to `qApp` and `mainWindow()`.

[manuskript/settingsWindow.py:373-390]()

`saveSettingsChanged()` also calls `self.mw.saveTimer.setInterval(...)` and `self.mw.saveTimerNoChanges.setInterval(...)` immediately, so the timer intervals change without a restart.

### Revisions Tab

[manuskript/settingsWindow.py:396-404]()

Controls `settings.revisions`. The "smart remove" rules are expressed as time-bucket / density pairs. Each `spnRevisions*` spinbox encodes a rate limit for a time window:

| Spinbox | Time window | Rule key |
|---|---|---|
| `spnRevisions10Mn` | Last 10 minutes | `10 * 60` |
| `spnRevisionsHour` | Last hour | `60 * 60` |
| `spnRevisionsDay` | Last day | `60 * 60 * 24` |
| `spnRevisionsMonth` | Last month | `60 * 60 * 24 * 30` |
| `spnRevisionsEternity` | Forever | `None` |

### Views Tab

[manuskript/settingsWindow.py:408-500]()

The Views tab contains four sub-tabs (`tabViews`): Tree, Outline, Index cards (Cork), and Text editor.

**Tree / Outline / Cork color settings** use `viewSettingsDatas()`, which maps each combo box to a `(view_type, attribute)` tuple. The allowed values for each attribute are `["Nothing", "POV", "Label", "Progress", "Compile"]`. Changes go through `mw.setViewSettings(item, part, element)`.

**Outline visible columns** are controlled by `outlineColumnsData()`, which maps checkboxes to `Outline` enum values. Changes update `settings.outlineViewColumns` and call `hideColumns()` on all `outlineView` instances.

**Tree secondary info** (`rdoTree*` radio buttons) sets `settings.viewSettings["Tree"]["InfoFolder"]` and `settings.viewSettings["Tree"]["InfoText"]`.

**Text editor settings** are handled by `updateEditorSettings()`, which reads all editor-related widgets and writes into the `settings.textEditor` dict. A `QTimer` (`timerUpdateWidgets`, 250 ms one-shot) then calls `updateAllWidgets()` to propagate changes to all live `textEditView` and `tabSplitter` instances.

### Labels and Status Tabs

[manuskript/settingsWindow.py:279-292]()

These tabs bind `lstLabels` and `lstStatus` directly to the `MainWindow`'s `mdlLabels` and `mdlStatus` models (`QStandardItemModel`). Adding, removing, or recoloring labels/statuses modifies those models directly — no separate settings variable is used. They are persisted as part of the project data through the normal save path.

### Fullscreen Tab

[manuskript/settingsWindow.py:730-869]()

Manages full-screen editor themes. Themes are `.theme` files (INI format, read by `QSettings`) stored in `resources/themes/`. The methods `populatesThemesList()`, `loadTheme()`, `saveTheme()`, and `cancelEdit()` handle list display, editing the current theme's properties, and writing changes back to the `.theme` file. The active theme name is stored in `settings.fullScreenTheme`. A `QTimer` (`timerUpdateFSPreview`, 250 ms) throttles preview regeneration during editing.

### Style Tab (Tooltips)

[manuskript/settingsWindow.py:313-322]()

Controls `settings.tooltipStyle`. When `chkUseSystemTooltips` is unchecked, the three color pickers (`btnTooltipTextColor`, `btnTooltipBackgroundColor`, `btnTooltipBorderColor`) become enabled. On any change, `settings.applyTooltipStyle()` is called to update the `QToolTip` stylesheet on `qApp`.

---

## Settings Lifecycle

**Diagram: Settings Load and Save Flow**

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant QS as "QSettings"
    participant MW as "MainWindow"
    participant LS as "loadSave.py"
    participant SP as "settings.py"
    participant SW as "settingsWindow"

    main->>QS: read applicationStyle, appFontSize, applicationTranslation
    main->>SP: applyTooltipStyle()
    main->>MW: MainWindow()

    Note over MW,LS: User opens a project
    MW->>LS: loadProject()
    LS->>SP: settings.load(json_string)
    SP-->>SP: assign globals from JSON
    SP->>SP: initDefaultValues()

    Note over MW,SW: User opens Settings dialog
    MW->>SW: settingsWindow(mainWindow)
    SW->>SP: read module variables for initial widget state
    SW->>QS: read applicationStyle, applicationTranslation, appFontSize

    Note over SW,SP: User changes a setting
    SW->>SP: direct assignment (e.g. settings.autoSave = True)
    SW->>QS: QSettings.setValue (for app-level prefs)

    Note over MW,LS: User saves project
    MW->>LS: saveProject()
    LS->>SP: settings.save()
    SP-->>LS: JSON string
    LS->>LS: write to project/settings file
```

Sources: [manuskript/main.py:53-58](), [manuskript/main.py:112-122](), [manuskript/main.py:168-179](), [manuskript/settings.py:121-141](), [manuskript/settings.py:142-187](), [manuskript/settings.py:190-357](), [manuskript/settingsWindow.py:30-323]()

---

## QSettings Keys Reference

The following keys are read and written by the application via Qt's native `QSettings` mechanism and are **not** part of the project JSON. They persist at the OS/user level across all projects.

| Key | Type | Writer | Reader | Effect |
|---|---|---|---|---|
| `applicationStyle` | `str` | `settingsWindow.setStyle()` | `main.py prepare()` | Qt widget style (e.g., `"Fusion"`) |
| `applicationTranslation` | `str` | `settingsWindow.setTranslation()` | `main.py prepare()` | `.qm` filename; takes effect on restart |
| `appFontSize` | `int` | `settingsWindow.setAppFontSize()` | `main.py prepare()` | Point size for `qApp.font()` |
| `autoLoad` | `bool` | `settingsWindow.saveSettingsChanged()` | `welcome.py` | Auto-load last project on startup |

Sources: [manuskript/main.py:53-58](), [manuskript/main.py:112-119](), [manuskript/main.py:176-179](), [manuskript/settingsWindow.py:343-381]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/enums.py
- manuskript/loadSave.py
- manuskript/load_save/__init__.py
- manuskript/load_save/version_0.py
- manuskript/load_save/version_1.py
- manuskript/models/abstractItem.py
- manuskript/models/abstractModel.py
- manuskript/models/characterModel.py
- manuskript/models/outlineItem.py
- manuskript/models/outlineModel.py
- manuskript/models/persosProxyModel.py
- manuskript/models/plotModel.py
- manuskript/models/plotsProxyModel.py
- manuskript/models/references.py
- manuskript/models/worldModel.py
- manuskript/ui/editors/editorWidget.py
- manuskript/ui/views/characterTreeView.py
- manuskript/ui/views/outlineBasics.py
- manuskript/ui/views/outlineView.py
- manuskript/ui/views/plotDelegate.py
- manuskript/ui/views/plotTreeView.py
- manuskript/ui/views/storylineView.py
- manuskript/ui/views/storylineView_ui.ui
- manuskript/ui/views/treeView.py

</details>



This page describes the Qt model layer of Manuskript: the base classes that all models share, the concrete models that represent each domain of project data, and how they are related. Child pages cover specific models in depth: [Outline Model](#4.1), [Character Model](#4.2), [Plot and World Models](#4.3), and the [References System](#4.4). For how models are persisted to disk, see [Project Persistence](#6).

---

## Overview

Manuskript uses the Qt Model/View architecture throughout. Every major domain of writing data—scenes, characters, plots, world elements—is backed by a Qt model class. The models are held as named attributes on the `MainWindow` instance and are passed to views that display and edit them.

**Model instances on MainWindow:**

| Attribute | Class | Module |
|---|---|---|
| `mw.mdlOutline` | `outlineModel` | `manuskript/models/outlineModel.py` |
| `mw.mdlCharacter` | `characterModel` | `manuskript/models/characterModel.py` |
| `mw.mdlPlots` | `plotModel` | `manuskript/models/plotModel.py` |
| `mw.mdlWorld` | `worldModel` | `manuskript/models/worldModel.py` |
| `mw.mdlFlatData` | `QStandardItemModel` | *(Qt built-in)* |
| `mw.mdlLabels` | `QStandardItemModel` | *(Qt built-in)* |
| `mw.mdlStatus` | `QStandardItemModel` | *(Qt built-in)* |

Sources: [manuskript/models/outlineModel.py:1-33](), [manuskript/models/characterModel.py:1-20](), [manuskript/models/plotModel.py:1-25](), [manuskript/models/worldModel.py:1-20]()

---

## Enum Column Definitions

Every model uses an `IntEnum` from `manuskript/enums.py` to name its column indices. This enum is referenced throughout the model, load/save, and UI code to avoid magic numbers.

**Model-to-Enum mapping:**

| Model | Enum class | Example columns |
|---|---|---|
| `outlineModel` / `outlineItem` | `Outline` | `title=0`, `ID=1`, `POV=5`, `text=10`, `wordCount=11` |
| `characterModel` / `Character` | `Character` | `name=0`, `ID=1`, `importance=2`, `pov=11` |
| `plotModel` | `Plot` | `name=0`, `ID=1`, `importance=2`, `steps=6` |
| `plotModel` subplot rows | `PlotStep` | `name=0`, `ID=1`, `meta=2`, `summary=3` |
| `worldModel` | `World` | `name=0`, `ID=1`, `description=2`, `passion=3`, `conflict=4` |
| `abstractItem` internal | `Abstract` | `title=0`, `ID=1`, `type=2` |

All enums are defined at [manuskript/enums.py:1-85]().

The `Outline` enum is the most extensive, covering 19 fields:

```
title=0, ID=1, type=2, summarySentence=3, summaryFull=4,
POV=5, notes=6, label=7, status=8, compile=9, text=10,
wordCount=11, goal=12, goalPercentage=13, setGoal=14,
textFormat=15, revisions=16, customIcon=17, charCount=18
```

Sources: [manuskript/enums.py:1-85]()

---

## Class Hierarchy

**Model class hierarchy diagram:**

```mermaid
graph TD
    subgraph "Qt Base Classes"
        QAbstractItemModel["QAbstractItemModel"]
        QStandardItemModel["QStandardItemModel"]
        QSortFilterProxyModel["QSortFilterProxyModel"]
    end

    subgraph "manuskript/models/"
        abstractModel["abstractModel\n(abstractModel.py)"]
        searchableModel["searchableModel\n(searchableModel.py)"]
        abstractItem["abstractItem\n(abstractItem.py)"]
        searchableItem["searchableItem\n(searchableItem.py)"]

        outlineModel["outlineModel\n(outlineModel.py)"]
        outlineItem["outlineItem\n(outlineItem.py)"]

        characterModel["characterModel\n(characterModel.py)"]
        Character["Character\n(characterModel.py)"]
        CharacterInfo["CharacterInfo\n(characterModel.py)"]

        plotModel["plotModel\n(plotModel.py)"]
        worldModel["worldModel\n(worldModel.py)"]

        plotsProxyModel["plotsProxyModel\n(plotsProxyModel.py)"]
        persosProxyModel["persosProxyModel\n(persosProxyModel.py)"]
    end

    QAbstractItemModel --> abstractModel
    QAbstractItemModel --> characterModel
    abstractModel --> searchableModel
    abstractModel --> outlineModel
    searchableModel --> outlineModel

    abstractItem --> outlineItem
    searchableItem --> outlineItem
    searchableItem --> Character

    QStandardItemModel --> plotModel
    QStandardItemModel --> worldModel
    searchableModel --> plotModel
    searchableModel --> worldModel

    QSortFilterProxyModel --> plotsProxyModel
    QSortFilterProxyModel --> persosProxyModel

    outlineModel -.->|"rootItem"| outlineItem
    outlineItem -.->|"childItems[]"| outlineItem

    characterModel -.->|"characters[]"| Character
    Character -.->|"infos[]"| CharacterInfo
```

Sources: [manuskript/models/abstractModel.py:33-50](), [manuskript/models/abstractItem.py:19-57](), [manuskript/models/outlineModel.py:8-12](), [manuskript/models/outlineItem.py:29-38](), [manuskript/models/characterModel.py:14-20](), [manuskript/models/plotModel.py:19-23](), [manuskript/models/worldModel.py:17-20](), [manuskript/models/plotsProxyModel.py:15-25]()

---

## Base Classes: `abstractItem` and `abstractModel`

### `abstractItem`

Defined in [manuskript/models/abstractItem.py:19-341](), `abstractItem` is the base for tree node objects. It is not itself a Qt model; it is the data container that models hold.

**Key responsibilities:**

- Stores data in `self._data` — a `dict` keyed by enum values (e.g., `Outline.title`, `Abstract.ID`).
- Manages a `childItems` list for tree structure, with `appendChild`, `insertChild`, `removeChild`, `parent`, `children`, `row`, `level`.
- Tracks `_model` reference so items can trigger `dataChanged` signals via `emitDataChanged`.
- Maintains `_lastPath` for use by the load/save layer to detect renames.
- Manages unique IDs: `getUniqueID`, `checkIDs`, `listAllIDs` delegate to the model's `requestNewID`.
- Serializes to/from XML via `toXML` / `setFromXML`, using `lxml.etree`. Subclasses can override `toXMLProcessItem` and `setFromXMLProcessMore`.
- Defines `XMLExclude` and `XMLForce` class attributes (lists of enum values) to control XML serialization.

The `enum` class attribute (default `enums.Abstract`) determines which columns are valid. Subclasses replace this with a richer enum.

### `abstractModel`

Defined in [manuskript/models/abstractModel.py:33-500](), `abstractModel` extends `QAbstractItemModel` and implements the Qt model interface using an `abstractItem` tree.

**Key responsibilities:**

- Translates between `QModelIndex` and `abstractItem` references via `index`, `parent`, `rowCount`, `columnCount`, `data`, `setData`, `indexFromItem`, `getItemByID`, `getIndexByID`.
- Manages a `nextAvailableID` counter; `requestNewID` returns a unique string ID and increments the counter. `updateAvailableIDs` advances the counter when loading existing IDs from disk.
- Implements drag-and-drop via `mimeData` / `dropMimeData` using `application/xml` MIME encoding of XML-serialized `outlineItem` subtrees. Includes a `canDropMimeData` guard that prevents dropping an item into its own descendant.
- Provides `findItemsContaining` for full-text search across the tree.
- Provides `appendItem`, `insertItem`, `removeIndex`, `removeIndexes` for programmatic modification that emits correct Qt signals.
- Saves and loads the entire tree as XML via `saveToXML` / `loadFromXML`.

Sources: [manuskript/models/abstractItem.py:19-341](), [manuskript/models/abstractModel.py:33-500]()

---

## `outlineModel` and `outlineItem`

### `outlineItem`

Defined in [manuskript/models/outlineItem.py:29-560](), `outlineItem` extends `abstractItem` with outline-specific logic. Each item is either a **folder** (type `"folder"`) or a **text** scene (type `"md"`).

**Notable additions over `abstractItem`:**

| Method/Property | Purpose |
|---|---|
| `isFolder()` / `isText()` | Type checks |
| `text()` | Returns `Outline.text` data |
| `compile()` | Whether this item should be included in export; inherits from parent if unset |
| `POV()`, `status()`, `label()`, `customIcon()` | Field accessors using `Outline` enum |
| `wordCount()`, `charCount()` | Cached counts, recomputed by `updateWordCount()` |
| `updateWordCount()` | Propagates word/char counts up the tree to parent folders |
| `split()`, `splitAt()` | Splits a text item at a mark or cursor position |
| `mergeWith(items)` | Merges multiple text items together |
| `findItemsByPOV(POV)` | Recursively finds items whose `Outline.POV` matches a character ID |
| `findItemsContaining(text, columns)` | Recursively searches for text in given columns |
| `appendRevision()`, `addRevision()`, `cleanRevisions()` | Manages time-stamped revision history |

The `setData` override handles special cases: setting `Outline.text` triggers a word count recompute and appends a revision snapshot; setting `Outline.compile` propagates down children recursively.

### `outlineModel`

Defined in [manuskript/models/outlineModel.py:8-33](), `outlineModel` extends both `abstractModel` and `searchableModel`. Its constructor creates the root sentinel: `self.rootItem = outlineItem(model=self, title="Root", ID="0")`.

Additional methods:
- `findItemsByPOV(POV)` — delegates to `rootItem.findItemsByPOV`.
- `searchableItems()` — returns a flat list of all non-root items for the search system.

Sources: [manuskript/models/outlineItem.py:29-560](), [manuskript/models/outlineModel.py:8-33]()

---

## `characterModel`, `Character`, and `CharacterInfo`

### Data structure

`characterModel` (defined in [manuskript/models/characterModel.py:14-252]()) extends `QAbstractItemModel` directly (not `abstractModel`). It stores characters in a flat `self.characters` list of `Character` objects. Each `Character` has an `infos` list of `CharacterInfo` objects.

The model presents a **two-level tree**:
- **Top-level rows**: one row per `Character`, with columns mapped to the `Character` enum (name, ID, importance, etc.).
- **Child rows**: one row per `CharacterInfo` entry, each with two columns: `description` and `value`.

**`Character` class** ([manuskript/models/characterModel.py:258-394]()): stores its data in `self._data` (a dict keyed by `Character` enum int values). Key fields: `C.name`, `C.ID`, `C.importance`, `C.pov`. The `icon` attribute is a `QIcon` with a colored 32×32 pixmap.

**`CharacterInfo` class** ([manuskript/models/characterModel.py:396-401]()): a plain data container with `description`, `value`, and a back-reference `character`.

### Key methods

| Method | Purpose |
|---|---|
| `addCharacter(importance, name)` | Creates a `Character`, appends to `self.characters`, emits `rowsInserted` |
| `removeCharacter(ID)` | Finds by ID, emits `rowsRemoved` |
| `getCharacterByID(ID)` | Linear scan of `self.characters` |
| `getCharactersByImportance()` | Returns `[[main], [secondary], [minor]]` buckets |
| `addCharacterInfo(ID)` / `removeCharacterInfo(ID)` | Mutate the `infos` list on a `Character` |

Sources: [manuskript/models/characterModel.py:14-401]()

---

## `plotModel` and `worldModel`

Both models extend `QStandardItemModel` rather than `abstractModel`, using Qt's built-in item storage.

### `plotModel`

Defined in [manuskript/models/plotModel.py:19-350](), `plotModel` has one row per plot, with columns per the `Plot` enum. Subplots (resolution steps) are stored as child rows under column `Plot.steps`, with columns per the `PlotStep` enum.

**Key methods:**

| Method | Purpose |
|---|---|
| `addPlot(name)` | Appends a new row with default `QStandardItem` values |
| `removePlot(index)` | Calls `takeRow` |
| `addSubPlot()` | Appends a child row under `Plot.steps` of the current plot |
| `getPlotsByImportance()` | Returns `[[main IDs], [secondary IDs], [minor IDs]]` |
| `getPlotNameByID(ID)` | Linear scan by `Plot.ID` column |
| `getIndexFromID(ID)` | Returns `QModelIndex` for a given ID string |
| `getSubPlotsByID(ID)` | Returns list of `(ID, name, summary)` tuples for steps |

### `worldModel`

Defined in [manuskript/models/worldModel.py:17-500](), `worldModel` extends `QStandardItemModel` with a variable-depth tree. Each row has columns per the `World` enum: `name`, `ID`, `description`, `passion`, `conflict`.

**Key methods:**

| Method | Purpose |
|---|---|
| `addItem(title, parent)` | Appends a new row to the selected or specified parent |
| `removeItem()` | Removes selected rows |
| `itemByID(ID)` | Recursive descent to find an item by ID |
| `indexByID(ID)` | `indexFromItem(itemByID(ID))` |
| `listAll()` | Returns `[(name, ID, path), ...]` for all items |
| `path(item)` | Returns `"ancestor > ... > parent"` string |
| `dataSets()` | Returns template structures for guided world-building |

`worldModel` also provides `mimeData` / `dropMimeData` using a custom MIME type `application/x.manuskript.worldmodel` for internal drag-and-drop.

Sources: [manuskript/models/plotModel.py:19-350](), [manuskript/models/worldModel.py:17-500]()

---

## Proxy Models

Two proxy models add category-header rows to flat model data for display in the UI.

**`plotsProxyModel`** ([manuskript/models/plotsProxyModel.py:15-180]()) wraps `plotModel`. It inserts three category `QStandardItem` headers (`"Main"`, `"Secondary"`, `"Minors"`) into the row map. When `Plot.importance` changes, `mapModel()` rebuilds `self._map`, a list that interleaves category items with integer row indices from the source model. `mapToSource` / `mapFromSource` translate indices through this map.

**`persosProxyModel`** ([manuskript/models/persosProxyModel.py:8-150]()) applies the same pattern to an older character model. It uses `Perso.importance` for sorting into the same three categories.

Sources: [manuskript/models/plotsProxyModel.py:15-180](), [manuskript/models/persosProxyModel.py:8-150]()

---

## Data Flow: Models to Views and Persistence

**Data flow diagram:**

```mermaid
graph LR
    subgraph "manuskript/enums.py"
        OutlineEnum["Outline enum"]
        CharacterEnum["Character enum"]
        PlotEnum["Plot enum"]
        WorldEnum["World enum"]
    end

    subgraph "manuskript/models/"
        abstractItem["abstractItem\n_data dict"]
        abstractModel["abstractModel\nQAbstractItemModel"]
        outlineItem["outlineItem"]
        outlineModel["outlineModel\nrootItem: outlineItem"]
        charModel["characterModel\ncharacters: list"]
        Character["Character\n_data dict"]
        plotModel["plotModel\nQStandardItemModel"]
        worldModel["worldModel\nQStandardItemModel"]
    end

    subgraph "manuskript/ui/views/"
        treeView["treeView\n(outlineBasics)"]
        outlineView["outlineView\n(outlineBasics)"]
        characterTreeView["characterTreeView"]
        plotTreeView["plotTreeView"]
        editorWidget["editorWidget"]
    end

    subgraph "manuskript/load_save/"
        version1["version_1.py\nsaveProject / loadProject"]
    end

    OutlineEnum -->|"column keys"| outlineItem
    CharacterEnum -->|"column keys"| Character
    PlotEnum -->|"column keys"| plotModel
    WorldEnum -->|"column keys"| worldModel

    abstractItem -->|"extends"| outlineItem
    abstractModel -->|"rootItem"| outlineModel
    outlineModel -->|"tree of"| outlineItem
    charModel -->|"list of"| Character

    outlineModel -->|"setModel()"| treeView
    outlineModel -->|"setModel()"| outlineView
    outlineModel -->|"setCurrentModelIndex()"| editorWidget
    charModel -->|"setCharactersModel()"| characterTreeView
    plotModel -->|"setPlotModel()"| plotTreeView

    outlineModel <-->|"saveToXML / loadFromXML\noutlineToMMD / outlineFromMMD"| version1
    charModel <-->|"characterMap\naddCharacter / setData"| version1
    plotModel <-->|"addPlotItem / loadPlots"| version1
    worldModel <-->|"addWorldItem / loadWorld"| version1
```

Sources: [manuskript/models/abstractModel.py:33-60](), [manuskript/models/abstractItem.py:30-57](), [manuskript/load_save/version_1.py:99-940](), [manuskript/ui/views/treeView.py:14-32](), [manuskript/ui/views/outlineView.py:14-55](), [manuskript/ui/views/characterTreeView.py:13-40](), [manuskript/ui/views/plotTreeView.py:14-44]()

---

## ID Management

All models share a convention of **string integer IDs** that uniquely identify items within their model.

- `abstractModel.requestNewID()` returns `str(self.nextAvailableID)` and increments the counter ([manuskript/models/abstractModel.py:56-59]()).
- `abstractModel.updateAvailableIDs(addedID)` advances `nextAvailableID` past any ID loaded from disk ([manuskript/models/abstractModel.py:62-64]()).
- After loading, `rootItem.checkIDs()` verifies uniqueness and repairs any duplicates or missing IDs ([manuskript/models/abstractItem.py:218-243]()).
- `characterModel` uses its own `Character.assignUniqueID()` method that scans `self._model.characters` directly ([manuskript/models/characterModel.py:342-352]()).
- `plotModel` and `worldModel` each have a `getUniqueID()` method that scans existing IDs in the model ([manuskript/models/plotModel.py:119-132](), [manuskript/models/worldModel.py:146-163]()).

---

## Cross-Model References

The `references` module ([manuskript/models/references.py:1-670]()) provides the glue that links across model boundaries. References are compact strings of the form `{T:42:}`, `{C:5:}`, `{P:3:}`, `{W:7:}`, where the letter identifies the target model and the number is the entity ID. The module provides:

- `textReference(ID)`, `characterReference(ID)`, `plotReference(ID)`, `worldReference(ID)` — construct reference strings.
- `infos(ref)` — resolves a reference string to an HTML summary panel by querying the appropriate model via `mainWindow()`.
- `tooltip(ref)` — shorter HTML tooltip.
- `findReferencesTo(ref)` — searches `Outline.notes` fields for back-references.

See [References System](#4.4) for full documentation.

Sources: [manuskript/models/references.py:1-100]()

---

# Page: Outline Model

# Outline Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/enums.py
- manuskript/models/abstractItem.py
- manuskript/models/abstractModel.py
- manuskript/models/outlineItem.py
- manuskript/models/outlineModel.py
- manuskript/models/references.py
- manuskript/ui/editors/editorWidget.py
- manuskript/ui/views/outlineBasics.py
- manuskript/ui/views/outlineView.py
- manuskript/ui/views/storylineView.py
- manuskript/ui/views/storylineView_ui.ui
- manuskript/ui/views/treeView.py

</details>



This page documents `outlineModel` and `outlineItem` — the data model that backs Manuskript's story structure: scenes, chapters, and folders arranged as a recursive tree. It covers the item type system, data fields, key query methods, word-count propagation, and how the views `outlineView` and `treeView` bind to the model.

For the editor UI that opens items from this model, see [Main Editor](#5.1). For how the model is persisted to disk, see [Project Persistence](#6). For cross-entity references that link outline items to characters and plots, see [References System](#4.4).

---

## Overview

The outline model is a standard Qt model-view pair built on `QAbstractItemModel`. The model holds a recursive tree of `outlineItem` nodes. Each node is either a **folder** (a structural container) or a **text** node (a leaf holding Markdown content).

**Class hierarchy diagram: Outline Model inheritance**

```mermaid
classDiagram
    direction TB
    class QAbstractItemModel
    class abstractModel {
        +rootItem: outlineItem
        +nextAvailableID: int
        +removed: list
        +index()
        +data()
        +setData()
        +insertItems()
        +removeRows()
        +mimeData()
        +dropMimeData()
        +getItemByID()
        +getIndexByID()
        +findItemsContaining()
        +saveToXML()
        +loadFromXML()
    }
    class searchableModel
    class outlineModel {
        +findItemsByPOV()
        +searchableItems()
    }
    class abstractItem {
        +_data: dict
        +childItems: list
        +_parent
        +_model
        +appendChild()
        +insertChild()
        +removeChild()
        +level()
        +path()
        +pathID()
        +toXML()
        +setFromXML()
    }
    class searchableItem
    class outlineItem {
        +enum: Outline
        +isFolder()
        +isText()
        +POV()
        +compile()
        +updateWordCount()
        +findItemsByPOV()
        +findItemsContaining()
        +split()
        +mergeWith()
        +addRevision()
    }

    QAbstractItemModel <|-- abstractModel
    abstractModel <|-- outlineModel
    searchableModel <|-- outlineModel
    abstractItem <|-- outlineItem
    searchableItem <|-- outlineItem
```

Sources: [manuskript/models/outlineModel.py:1-33](), [manuskript/models/abstractModel.py:33-50](), [manuskript/models/outlineItem.py:29-43](), [manuskript/models/abstractItem.py:19-57]()

---

## Tree Structure

The model maintains a single invisible root node (`outlineItem` with `ID="0"`, `title="Root"`), created in `outlineModel.__init__`. All user-visible items are children (or descendants) of this root.

**Diagram: Runtime tree structure**

```mermaid
graph TD
    root["rootItem (ID=0, folder, hidden)"]
    root --> act1["Act I (folder)"]
    root --> act2["Act II (folder)"]
    act1 --> ch1["Chapter 1 (folder)"]
    act1 --> ch2["Chapter 2 (folder)"]
    ch1 --> sc1["Scene 1 (md/text)"]
    ch1 --> sc2["Scene 2 (md/text)"]
    ch2 --> sc3["Scene 3 (md/text)"]
```

- A **folder** item (`type == "folder"`) aggregates word counts and goals from its children. It cannot hold text content.
- A **text** item (`type == "md"`) holds the actual Markdown prose. `isText()` and `isMD()` both check for this type.

Sources: [manuskript/models/outlineModel.py:9-11](), [manuskript/models/outlineItem.py:48-58]()

---

## `outlineItem` Data Fields

Every `outlineItem` stores its data in a dict (`self._data`) keyed by values from the `Outline` enum (`manuskript/enums.py:45-65`).

| Enum member | Integer value | Description |
|---|---|---|
| `title` | 0 | Display name of the item |
| `ID` | 1 | Unique string integer identifier |
| `type` | 2 | `"folder"` or `"md"` |
| `summarySentence` | 3 | One-sentence summary |
| `summaryFull` | 4 | Long-form summary |
| `POV` | 5 | ID of the POV character |
| `notes` | 6 | Free-form notes (searched by references system) |
| `label` | 7 | Index into `mdlLabels` |
| `status` | 8 | Index into `mdlStatus` |
| `compile` | 9 | Whether to include in export (`0`/`2`) |
| `text` | 10 | Markdown body text (text items only) |
| `wordCount` | 11 | Computed; not saved to XML |
| `goal` | 12 | Effective word goal (computed or set) |
| `goalPercentage` | 13 | `wordCount / goal`; not saved to XML |
| `setGoal` | 14 | User-specified word goal |
| `textFormat` | 15 | (reserved) |
| `revisions` | 16 | List of `(timestamp, text)` tuples |
| `customIcon` | 17 | Theme icon name string |
| `charCount` | 18 | Computed character count; not saved to XML |

Fields excluded from XML serialization: `wordCount`, `charCount`, `goal`, `goalPercentage`, `revisions` (revisions are serialized separately as child `<revision>` XML elements).

Sources: [manuskript/enums.py:45-65](), [manuskript/models/outlineItem.py:490-497]()

---

## Item Type and `compile()` Propagation

`compile()` on `outlineItem` is inherited: if a parent folder has `compile == 0`, all descendants return `False` regardless of their own setting. This is implemented by walking up the parent chain:

[manuskript/models/outlineItem.py:63-69]()

```
compile(self):
  if self._data[compile] in ["0", 0]: return False
  elif self.parent(): return self.parent().compile()
  else: return True   # root always compiles
```

---

## Word Count Propagation

Word counts are kept in sync automatically. When a text item's `text` field is set via `setData()`, `updateWordCount()` is called, which propagates upward to recalculate all ancestor folders.

**Diagram: Word count update flow**

```mermaid
flowchart TD
    setData["outlineItem.setData(Outline.text, ...)"]
    countWords["F.wordCount(data)\nF.charCount(data)"]
    setWC["setData(wordCount, wc)\nsetData(charCount, cc)"]
    updateWC["updateWordCount()"]
    folderSum["sum children wordCount/charCount"]
    goalPct["setData(goalPercentage, wc/goal)"]
    parentUpdate["self.parent().updateWordCount()"]
    emitChanged["emitDataChanged([goal, setGoal, wordCount, charCount, goalPercentage])"]

    setData --> countWords
    countWords --> setWC
    setWC --> updateWC
    updateWC --> folderSum
    folderSum --> goalPct
    goalPct --> emitChanged
    emitChanged --> parentUpdate
    parentUpdate --> updateWC
```

Sources: [manuskript/models/outlineItem.py:148-250]()

For **folder** items, `updateWordCount()` sums the `wordCount` and `charCount` of all direct children, then recursively calls `parent().updateWordCount()`. For **text** items, it updates `goalPercentage` based on `setGoal`.

---

## Key `outlineItem` Methods

### Query Methods

| Method | Description |
|---|---|
| `findItemsByPOV(POV)` | Returns a list of IDs (strings) of all descendant items whose `POV` field equals the given character ID |
| `findItemsContaining(text, columns, ...)` | Recursively finds all item IDs where `text` appears in the specified `columns`; resolves `POV`, `status`, and `label` columns to human-readable names before comparing |
| `itemContains(text, columns, ...)` | Non-recursive single-item search; used internally by `findItemsContaining` |
| `path(sep)` | Returns the human-readable breadcrumb path string, e.g. `"Act I > Chapter 1 > Scene 2"` |
| `pathID()` | Returns the path as a list of `(ID, title)` tuples; used by the references system |
| `level()` | Returns the depth of the item; root returns `-1`, its children return `0` |
| `stats()` | Returns a formatted word count string, e.g. `"1,234 words / 2,000 (61%)"` |

Sources: [manuskript/models/outlineItem.py:361-411](), [manuskript/models/abstractItem.py:167-188]()

### Split and Merge

| Method | Description |
|---|---|
| `split(splitMark, recursive)` | Splits text at all occurrences of `splitMark`, creating sibling items; if called on a folder with `recursive=True`, applies to all descendant text items |
| `splitAt(position, length)` | Splits the item at a character position; if `length > 0`, uses the following `length` characters as the new item's title |
| `mergeWith(items, sep)` | Joins the text of multiple items together with `sep` (default `"\n\n"`), then removes the other items via the model |

Sources: [manuskript/models/outlineItem.py:271-355]()

### Revision Tracking

`outlineItem` has built-in revision history. Every time `setData(Outline.text, ...)` is called, `addRevision()` saves the previous text with a Unix timestamp. The `cleanRevisions()` method applies rules from `settings.revisions["rules"]` to prune old snapshots.

| Method | Description |
|---|---|
| `addRevision()` | Appends the current text to the revision list before it is overwritten; respects `settings.revisions["keep"]` |
| `appendRevision(ts, text)` | Low-level: directly adds `(ts, text)` to the list |
| `cleanRevisions()` | Prunes revisions based on time-span rules defined in `settings.revisions["rules"]` |
| `deleteRevision(ts)` | Removes the specific revision with timestamp `ts` |
| `clearAllRevisions()` | Empties the revision list |

Revisions are serialized as `<revision timestamp="..." text="..."/>` child elements inside the item's XML, separately from the standard attribute serialization.

Sources: [manuskript/models/outlineItem.py:416-484](), [manuskript/models/outlineItem.py:499-527]()

---

## `outlineModel` Methods

`outlineModel` is a thin wrapper over `abstractModel` with two additions:

**`findItemsByPOV(POV)`**  
Delegates to `self.rootItem.findItemsByPOV(POV)`. Returns a list of item ID strings for all items whose `POV` field equals the given character ID. Used by `references.py` when building character info panels.

**`searchableItems()`** and **`_searchableItems(item)`**  
Returns a flat list of all `outlineItem` nodes (excluding the root) for use by the global search system. Implemented as a recursive pre-order traversal.

Sources: [manuskript/models/outlineModel.py:14-33]()

---

## `abstractModel` Infrastructure

`outlineModel` inherits the following from `abstractModel`:

**ID management**

- `requestNewID()` — returns `str(self.nextAvailableID)` and increments the counter
- `updateAvailableIDs(addedID)` — called when loading a saved ID to keep `nextAvailableID` ahead of all existing IDs

**Item lookup**

- `getItemByID(ID, ignore=None)` — depth-first search from root; `ignore` parameter prevents returning a specific item (used during drag-and-drop to avoid stale references)
- `getIndexByID(ID, column, ignore)` — wraps `getItemByID` and converts the result to a `QModelIndex`
- `findItemsContaining(text, columns, caseSensitive)` — delegates to `rootItem.findItemsContaining`

**CRUD operations**

- `insertItems(items, row, parent)` — wraps `beginInsertRows`/`endInsertRows`; inserts only into folder items
- `appendItem(item, parent)` — appends to folder, or inserts next to text items
- `removeIndexes(indexes)` — sorts by level descending then row descending before removing, to avoid index invalidation

**Drag and drop**

Mime type used: `application/xml`. On drag, `mimeData()` serializes selected items with `toXML()` wrapped in an `<outlineItems>` root. On drop, `decodeMimeData()` parses the XML back into `outlineItem` instances. `canDropMimeData()` prevents dropping an item into one of its own descendants.

**XML persistence**

- `saveToXML(xml=None)` — serializes from `rootItem`; writes to file if `xml` is given, otherwise returns a string
- `loadFromXML(xml, fromString=False)` — parses XML into `outlineItem` tree, then calls `rootItem.checkIDs()` to fix any duplicate or missing IDs

Sources: [manuskript/models/abstractModel.py:56-622]()

---

## Views

**Diagram: View class hierarchy and model binding**

```mermaid
graph TD
    subgraph "Qt Base"
        QTreeView["QTreeView"]
        QAbstractItemView["QAbstractItemView"]
    end

    subgraph "Mixin"
        dndView["dndView\n(drag-and-drop handling)"]
        outlineBasics["outlineBasics\n(context menu, CRUD actions)"]
    end

    subgraph "Concrete Views"
        treeView["treeView\n(sidebar navigator,\ntitle column only)"]
        outlineView["outlineView\n(multi-column table,\nfolder view inside editorWidget)"]
    end

    subgraph "Model"
        outlineModel["outlineModel"]
    end

    QTreeView --> treeView
    dndView --> treeView
    outlineBasics --> treeView

    QTreeView --> outlineView
    dndView --> outlineView
    outlineBasics --> outlineView

    outlineModel -- "setModel()" --> treeView
    outlineModel -- "setModel()" --> outlineView
```

Sources: [manuskript/ui/views/treeView.py:14-18](), [manuskript/ui/views/outlineView.py:14-18]()

### `treeView`

Located at [manuskript/ui/views/treeView.py]().

Used as the sidebar navigator (`treeRedacOutline` in `MainWindow`). On `setModel()`, it hides all columns except `Outline.title` and installs a `treeTitleDelegate`. The popup menu extends `outlineBasics.makePopupMenu()` with expand/collapse actions.

### `outlineView`

Located at [manuskript/ui/views/outlineView.py]().

A multi-column table view used inside `editorWidget` when `folderView == "outline"`. It installs per-column delegates:

| Column | Delegate |
|---|---|
| `Outline.title` | `outlineTitleDelegate` |
| `Outline.POV` | `outlineCharacterDelegate` |
| `Outline.compile` | `outlineCompileDelegate` |
| `Outline.status` | `outlineStatusDelegate` |
| `Outline.goalPercentage` | `outlineGoalPercentageDelegate` |
| `Outline.label` | `outlineLabelDelegate` |

Column visibility is controlled by `settings.outlineViewColumns`. The view needs `setModelCharacters()`, `setModelLabels()`, and `setModelStatus()` called before use, so that the delegates can present dropdown options.

Sources: [manuskript/ui/views/outlineView.py:38-81]()

### `outlineBasics`

Located at [manuskript/ui/views/outlineBasics.py]().

A mixin that provides a shared context menu and editing operations to both `treeView` and `outlineView`. It does not subclass `QAbstractItemView` directly — it is always mixed in alongside a concrete Qt view class.

Key methods contributed:

| Method | Description |
|---|---|
| `makePopupMenu()` | Builds a `QMenu` with open, new folder/text, cut/copy/paste, rename, delete, set POV/status/label/icon |
| `addItem(_type)` | Creates a new `outlineItem` and calls `model().appendItem()` |
| `delete()` | Shows an optional confirmation dialog, then calls `model().removeIndexes()` |
| `move(delta)` | Moves selected items up (`-1`) or down (`+1`) within their parent by directly manipulating `childItems`, then emits `layoutChanged` |
| `merge()` | Calls `items[0].mergeWith(items[1:])` after sorting selected non-folder items by row |
| `splitDialog()` | Opens the `splitDialog` tool on selected indexes |

Sources: [manuskript/ui/views/outlineBasics.py:17-477]()

---

## `editorWidget` and View Mode Selection

`editorWidget` ([manuskript/ui/editors/editorWidget.py]()) selects which sub-view to show based on the item type and `self.folderView`:

| Item type | `folderView` | Stack index | View used |
|---|---|---|---|
| text (`md`) | any | 0 | `txtRedacText` (MDEditView) |
| folder | `"text"` | 1 | Scroll area with per-child `MDEditView` instances |
| folder | `"cork"` | 2 | `corkView` |
| folder | `"outline"` | 3 | `outlineView` |

When showing `outlineView` inside `editorWidget`, the model and root index are set via:

```python
self.outlineView.setModel(self._model)
self.outlineView.setRootIndex(self.currentIndex)
```

Sources: [manuskript/ui/editors/editorWidget.py:240-286]()

---

## Interaction with the References System

`outlineModel` is accessed by `references.py` in two ways:

1. **`findItemsByPOV(characterID)`** — called when rendering the info panel for a character reference, to list all scenes where that character is POV.
2. **`getIndexByID(ref)`** — called when resolving a `{T:id:}` text reference to navigate to or display an outline item.
3. **`findItemsContaining(ref, [Outline.notes])`** — called by `findReferencesTo()` to list all scenes that mention a given reference in their notes.

See [References System](#4.4) for full details.

Sources: [manuskript/models/references.py:238-244](), [manuskript/models/references.py:567-585]()

---

# Page: Character Model

# Character Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/enums.py
- manuskript/loadSave.py
- manuskript/load_save/__init__.py
- manuskript/load_save/version_0.py
- manuskript/load_save/version_1.py
- manuskript/models/abstractItem.py
- manuskript/models/abstractModel.py
- manuskript/models/characterModel.py
- manuskript/models/outlineItem.py
- manuskript/ui/views/characterTreeView.py
- manuskript/ui/views/outlineView.py
- manuskript/ui/views/treeView.py

</details>



This page documents the character data model in Manuskript: the `characterModel` class, the `Character` and `CharacterInfo` data classes, their Qt model integration, and how the `characterTreeView` presents the data. It also covers how character data is persisted via the version 1 save format.

For information on how characters are referenced from outline scenes (POV links, `{C:ID:}` references), see [References System](#4.4). For the outline model and POV field on scenes, see [Outline Model](#4.1). For persistence mechanics across all models, see [Project Persistence](#6).

---

## Overview

The character subsystem is built around three cooperating classes defined in `manuskript/models/characterModel.py`:

| Class | Role |
|---|---|
| `characterModel` | Qt item model (`QAbstractItemModel`). Manages the list of characters and exposes them to views. |
| `Character` | Represents one character. Holds all structured fields plus a list of custom info rows. |
| `CharacterInfo` | Represents one custom key-value row attached to a `Character`. |

The model uses a **two-level tree**. Top-level rows are `Character` objects; their children are `CharacterInfo` rows. This maps directly onto Qt's parent/child index structure.

**Model class hierarchy:**

```mermaid
classDiagram
    direction TB
    class characterModel {
        +characters : list
        +rowCount(parent)
        +columnCount(parent)
        +data(index, role)
        +setData(index, value, role)
        +index(row, col, parent)
        +parent(index)
        +addCharacter(importance, name)
        +removeCharacter(ID)
        +getCharactersByImportance()
        +getCharacterByID(ID)
        +addCharacterInfo(ID, desc, val)
        +removeCharacterInfo(ID)
        +searchableItems()
    }
    class Character {
        +_data : dict
        +infos : list
        +lastPath : str
        +name()
        +ID()
        +importance()
        +pov()
        +color()
        +setColor(color)
        +assignUniqueID()
        +setPOVEnabled(enabled)
        +index(column)
        +listInfos()
        +searchOccurrences(regex, col)
    }
    class CharacterInfo {
        +description : str
        +value : str
        +character : Character
    }
    class searchableModel
    class searchableItem
    class QAbstractItemModel

    QAbstractItemModel <|-- characterModel
    searchableModel <|-- characterModel
    searchableItem <|-- Character
    characterModel "1" o-- "many" Character : characters
    Character "1" o-- "many" CharacterInfo : infos
```

Sources: [manuskript/models/characterModel.py:1-401]()

---

## The `Character` Enum

All structured fields on a character are addressed by integer column indices defined in the `Character` enum (`manuskript/enums.py`). The `Character._data` dictionary uses these integer values as keys.

| Enum member | Integer | Saved header name |
|---|---|---|
| `name` | 0 | `Name` |
| `ID` | 1 | `ID` |
| `importance` | 2 | `Importance` |
| `motivation` | 3 | `Motivation` |
| `goal` | 4 | `Goal` |
| `conflict` | 5 | `Conflict` |
| `epiphany` | 6 | `Epiphany` |
| `summarySentence` | 7 | `Phrase Summary` |
| `summaryPara` | 8 | `Paragraph Summary` |
| `summaryFull` | 9 | `Full Summary` |
| `notes` | 10 | `Notes` |
| `pov` | 11 | `POV` |
| `infos` | 12 | *(not a stored field; used as a search column)* |

The saved header names appear in `characterMap` in `version_1.py`.

Sources: [manuskript/enums.py:7-19](), [manuskript/load_save/version_1.py:45-58]()

---

## The `Character` Class

Each `Character` instance stores its data in a plain `dict` (`_data`) keyed by `Character` enum integer values. The class does **not** extend `abstractItem`; it has its own lighter design.

**Initialization** (`Character.__init__`):

1. Sets `_data[C.name.value]` to the provided name.
2. Calls `assignUniqueID()` — iterates `self._model.characters` to find the smallest unused integer ID, stores it as a string in `_data[C.ID.value]`.
3. Calls `assignRandomColor()` — generates a random `QColor`, creates a 32×32 `QPixmap`, and stores the `QIcon` in `self.icon`.
4. Sets importance and POV defaults.
5. Initializes `self.infos = []`.

**Color** is not stored in `_data`. Instead `self.icon` holds a `QIcon` built from a solid-color `QPixmap`. Reading back the color calls `iconColor(self.icon)`, which extracts the color from the pixmap.

**POV flag**: `pov()` returns `True` if `_data[C.pov.value] == 'True'`. The `setPOVEnabled(enabled)` method writes either `'True'` or `'False'`.

**Importance** is stored as a string (`"0"`, `"1"`, or `"2"`), representing minor, secondary, and main respectively.

Sources: [manuskript/models/characterModel.py:258-401]()

---

## The `CharacterInfo` Class

`CharacterInfo` is a plain data class with no Qt inheritance. It stores one custom property row for a character.

```
CharacterInfo
  .description  : str   (e.g. "Hair color")
  .value        : str   (e.g. "Brown")
  .character    : Character  (back-reference to owning Character)
```

`CharacterInfo` instances are held in `Character.infos` list. They appear as **child rows** of the character's top-level row in the Qt model.

Sources: [manuskript/models/characterModel.py:396-401]()

---

## Qt Model Structure

`characterModel` implements `QAbstractItemModel` directly (not via `abstractModel`). The `internalPointer()` of any index is either a `Character` or a `CharacterInfo` object; the `data()` and `setData()` methods branch on `type(c)` to handle both cases.

**Index layout:**

```mermaid
graph TD
    R["root (invalid QModelIndex)"]
    R --> C0["Character row 0\n(internalPointer = Character)"]
    R --> C1["Character row 1\n(internalPointer = Character)"]
    C0 --> I0["CharacterInfo row 0\n(internalPointer = CharacterInfo)"]
    C0 --> I1["CharacterInfo row 1\n(internalPointer = CharacterInfo)"]
```

**`rowCount(parent)`**
- If `parent` is invalid (root): returns `len(self.characters)`.
- If `parent` is valid: returns `len(parent.internalPointer().infos)`.

**`columnCount(parent)`**
- If `parent` is invalid: returns `len(C)` = 13.
- If `parent` is valid: returns `2` (description and value columns for `CharacterInfo`).

**`index(row, column, parent)`**
- If `parent` is invalid: `createIndex(row, column, self.characters[row])`.
- If `parent` is valid: `createIndex(row, column, c.infos[row])`.

**`parent(index)`**
- If `internalPointer` is a `Character`: returns `QModelIndex()` (top-level, no parent).
- If `internalPointer` is a `CharacterInfo`: returns `child.character.index()`.

**`flags(index)`**
- Child rows (`CharacterInfo`) are editable.
- Top-level rows (`Character`) are not directly editable via the standard flags.

Sources: [manuskript/models/characterModel.py:14-120]()

---

## Model Queries

**`getCharactersByImportance()`**

Returns a list of three lists, ordered `[main, secondary, minor]`:

```
[  [Character with importance=="2", ...],   # index 0 = Main
   [Character with importance=="1", ...],   # index 1 = Secondary
   [Character with importance=="0", ...]    # index 2 = Minor
]
```

This is done by computing `r[2 - int(c.importance())]` for each character.

**`getCharacterByID(ID)`**

Linear scan of `self.characters`, comparing `c.ID() == str(ID)`. Returns `None` if not found.

Sources: [manuskript/models/characterModel.py:146-167]()

---

## The `characterTreeView`

`characterTreeView` (in `manuskript/ui/views/characterTreeView.py`) is a `QTreeWidget` — it is **not** a `QTreeView` bound to `characterModel` directly. Instead it reads from `characterModel` manually and populates its own `QTreeWidgetItem` tree.

**Importance grouping:**

```mermaid
graph TD
    T["characterTreeView (QTreeWidget)"]
    T --> CAT0["Category item: Main"]
    T --> CAT1["Category item: Secondary"]
    T --> CAT2["Category item: Minor"]
    CAT0 --> CH0["QTreeWidgetItem\ndata(Qt.UserRole) = character ID"]
    CAT1 --> CH1["QTreeWidgetItem\ndata(Qt.UserRole) = character ID"]
    CAT2 --> CH2["QTreeWidgetItem\ndata(Qt.UserRole) = character ID"]
```

`importanceMap = {"Main": 2, "Secondary": 1, "Minor": 0}` maps category labels to importance integer values. When `updateItems()` runs, it calls `self._model.getCharactersByImportance()` to get the three sub-lists and populates tree widget items under each category header.

Each character `QTreeWidgetItem`:
- Text: `c.name()`
- Icon: 32×32 pixmap filled with `c.color()`
- `data(0, Qt.UserRole)`: `c.ID()` — used for all subsequent lookups

**Signal connections** (set up in `setCharactersModel`):

| Signal | Handler | Effect |
|---|---|---|
| `dataChanged` | `updateMaybe` | If name or importance column changed, triggers `updateNames()` or `updateItems()` |
| `rowsInserted` | `updateMaybe2` | Full `updateItems()` rebuild |
| `rowsRemoved` | `updateMaybe2` | Full `updateItems()` rebuild |

**Key methods:**

| Method | Description |
|---|---|
| `addCharacter()` | Reads selected category or character's importance, calls `self._model.addCharacter(importance=...)` |
| `removeCharacters()` | Collects all selected IDs, confirms with `QMessageBox`, calls `self._model.removeCharacter(ID)` for each |
| `choseCharacterColor()` | Opens `QColorDialog`, calls `c.setColor(color)` |
| `changeCharacterPOVState(state)` | Calls `c.setPOVEnabled(state == Qt.Checked)` |
| `addCharacterInfo()` | Opens `characterInfoDialog`, collects description/value, calls `self._model.addCharacterInfo(ID, desc, val)` |
| `currentCharacterID()` | Reads `Qt.UserRole` from `currentItem()` |
| `currentCharacter()` | Calls `self._model.getCharacterByID(self.currentCharacterID())` |

Sources: [manuskript/ui/views/characterTreeView.py:1-254]()

---

## Save and Load

Characters are saved in version 1 format as individual plain-text files using MultiMarkdown-style headers.

**File path pattern:**

```
characters/{ID}-{slugifiedName}.txt
```

For example, a character with ID `3` and name `"John Doe"` is saved as `characters/3-John_Doe.txt`.

**File format (per character):**

Each field in `characterMap` (the ordered mapping from `Character` enum to header label) is written as an MMD header if non-empty. After the standard fields:
1. `Color` header with the hex color string.
2. One header per `CharacterInfo` entry using `info.description` as the header name and `info.value` as the value.

```
Name:               John Doe
ID:                 3
Importance:         2
Goal:               Recover the artifact
Color:              #a34f2e
Eye color:          Blue
```

**The `characterMap` dict** ([manuskript/load_save/version_1.py:45-58]()) defines the canonical ordering and names of all standard fields.

**Rename tracking:**

`Character.lastPath` stores the relative path the file was last saved to. On save, if the current path differs from `lastPath`, a rename entry is added to the `moves` list so the file is moved rather than rewritten.

**Loading flow** (in `loadProject`):

```mermaid
sequenceDiagram
    participant "loadProject" as LP
    participant "characterModel (mdlCharacter)" as MDL
    participant "Character" as C
    participant "CharacterInfo" as CI

    LP->>LP: "find all files under characters/"
    loop "for each character file"
        LP->>LP: "parseMMDFile(content)"
        LP->>MDL: "addCharacter()"
        MDL-->>LP: "c (Character)"
        LP->>C: "c.lastPath = f"
        loop "for each (desc, val) in metadata"
            alt "desc in characterMap.values()"
                LP->>MDL: "setData(c.index(key), val)"
            else "desc == Color"
                LP->>C: "c.setColor(QColor(val))"
            else "custom info"
                LP->>CI: "CharacterInfo(c, desc, val)"
                LP->>C: "c.infos.append(info)"
            end
        end
    end
```

Sources: [manuskript/load_save/version_1.py:215-252](), [manuskript/load_save/version_1.py:849-879]()

---

## Search Integration

`characterModel` implements `searchableModel` and returns `self.characters` from `searchableItems()`. Each `Character` implements `searchableItem` with:

| Method | Returns |
|---|---|
| `searchID()` | `self.ID()` |
| `searchTitle(column)` | `self.name()` |
| `searchModel()` | `Model.Character` |
| `searchPath(column)` | `["Characters", name, column_label]` |
| `searchData(column)` | `self.infos` list if `column == C.infos`, otherwise `self._data.get(column)` |
| `searchOccurrences(regex, col)` | For `infos` column: searches both `description` and `value` of each `CharacterInfo`. Otherwise delegates to base class. |

Sources: [manuskript/models/characterModel.py:250-394]()

---

## Data Flow Summary

```mermaid
flowchart TD
    disk["characters/*.txt\n(MMD headers on disk)"]
    v1["version_1.loadProject()"]
    mdl["characterModel\n(mdlCharacter)"]
    char["Character\n(_data dict + infos list)"]
    info["CharacterInfo\n(description + value)"]
    tree["characterTreeView\n(QTreeWidget)"]
    mw["MainWindow\n(mdlCharacter attribute)"]

    disk -->|"parseMMDFile"| v1
    v1 -->|"addCharacter()"| mdl
    v1 -->|"setData / setColor / infos.append"| char
    mdl --> char
    char --> info
    mdl <-->|"dataChanged / rowsInserted signals"| tree
    mdl --> mw
    tree -->|"getCharactersByImportance()"| mdl
    tree -->|"getCharacterByID(ID)"| mdl
```

Sources: [manuskript/models/characterModel.py:1-401](), [manuskript/ui/views/characterTreeView.py:1-254](), [manuskript/load_save/version_1.py:45-58](), [manuskript/load_save/version_1.py:215-252](), [manuskript/load_save/version_1.py:849-879]()

---

# Page: Plot and World Models

# Plot and World Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/enums.py
- manuskript/models/abstractItem.py
- manuskript/models/abstractModel.py
- manuskript/models/outlineItem.py
- manuskript/models/persosProxyModel.py
- manuskript/models/plotModel.py
- manuskript/models/plotsProxyModel.py
- manuskript/models/worldModel.py
- manuskript/ui/views/outlineView.py
- manuskript/ui/views/plotDelegate.py
- manuskript/ui/views/plotTreeView.py
- manuskript/ui/views/treeView.py

</details>



This page documents the `plotModel`, `worldModel`, `plotsProxyModel`, and `persosProxyModel` classes, along with the `plotTreeView` and `plotDelegate` UI components that expose these models to the user. These models represent two distinct data domains: plot arcs (with their subplots and associated characters) and world-building elements (a freeform hierarchy of notes).

For information on the underlying base class shared by the outline and character models, see [Data Models](#4). For how characters are structured and stored (the model that `plotModel` queries for character names), see [Character Model](#4.2). For how plots and world elements are cross-referenced in text, see [References System](#4.4).

---

## Enumerations

Both `plotModel` and `worldModel` are column-indexed, using `IntEnum` types defined in `manuskript/enums.py`.

**`Plot` enum** — columns of a plot row [manuskript/enums.py:22-29]():

| Field | Value | Purpose |
|---|---|---|
| `name` | 0 | Display name of the plot |
| `ID` | 1 | Unique integer ID (string-stored) |
| `importance` | 2 | `0`=Minor, `1`=Secondary, `2`=Main |
| `characters` | 3 | Parent item whose children are character ID strings |
| `description` | 4 | Description text |
| `result` | 5 | Outcome text |
| `steps` | 6 | Parent item whose children are subplot rows |
| `summary` | 7 | Short summary |

**`PlotStep` enum** — columns of a subplot (child row under `Plot.steps`) [manuskript/enums.py:32-36]():

| Field | Value | Purpose |
|---|---|---|
| `name` | 0 | Step name |
| `ID` | 1 | Unique ID within its parent plot |
| `meta` | 2 | Right-aligned, gray metadata label |
| `summary` | 3 | Step summary text |

**`World` enum** — columns of a world element [manuskript/enums.py:38-43]():

| Field | Value | Purpose |
|---|---|---|
| `name` | 0 | Element name |
| `ID` | 1 | Unique integer ID (string-stored) |
| `description` | 2 | Description text |
| `passion` | 3 | "Passion" note |
| `conflict` | 4 | "Conflict" note |

Sources: [manuskript/enums.py:22-43]()

---

## `plotModel`

`plotModel` extends both `QStandardItemModel` and `searchableModel` [manuskript/models/plotModel.py:19-23]().

**Structural layout** — each plot occupies one top-level row. Two of its columns are themselves containers with child rows:

```mermaid
graph TD
    root["plotModel (root)"]
    root --> row0["Row 0: Plot row"]
    root --> row1["Row 1: Plot row"]
    row0 --> n0["col 0: name (QStandardItem)"]
    row0 --> id0["col 1: ID (QStandardItem)"]
    row0 --> imp0["col 2: importance (QStandardItem)"]
    row0 --> chars0["col 3: characters (QStandardItem, parent)"]
    row0 --> steps0["col 6: steps (QStandardItem, parent)"]
    chars0 --> c1["child: characterID string"]
    chars0 --> c2["child: characterID string"]
    steps0 --> s1["child row: PlotStep (name, ID, meta, summary)"]
    steps0 --> s2["child row: PlotStep (name, ID, meta, summary)"]
```

Sources: [manuskript/models/plotModel.py:19-117](), [manuskript/enums.py:22-36]()

### Key Methods

| Method | Description |
|---|---|
| `addPlot(name)` | Appends a new top-level row with default fields and a unique ID |
| `removePlot(index)` | Removes the row at `index` via `takeRow` |
| `addSubPlot()` | Appends or inserts a child row under `Plot.steps` of the currently selected plot |
| `removeSubPlot()` | Removes selected rows from `lstSubPlots` |
| `addPlotPerso(v)` | Appends a character ID string as a child of `Plot.characters`, after checking for duplicates |
| `removePlotPerso()` | Removes the selected character from `lstPlotPerso` |
| `getPlotsByImportance()` | Returns `[[main IDs], [secondary IDs], [minor IDs]]` by iterating all rows |
| `getSubPlotsByID(ID)` | Returns list of `(ID, name, summary)` tuples for all steps of a given plot |
| `getPlotNameByID(ID)` | Returns the plot name string for a given ID |
| `getIndexFromID(ID)` | Returns the `QModelIndex` for the row matching a given ID |
| `getUniqueID(parent)` | Finds the smallest integer not in use under `parent` |
| `updatePlotPersoButton()` | Rebuilds the "Add character to plot" dropdown menu, grouping characters by importance |

Sources: [manuskript/models/plotModel.py:30-273]()

### Importance Encoding

The `importance` field uses the integer values `0`, `1`, `2` with the following mapping:

| `importance` text | Category |
|---|---|
| `"2"` | Main |
| `"1"` | Secondary |
| `"0"` | Minor |

`getPlotsByImportance()` produces a list of three buckets. The reversal formula used is `2 - toInt(importance)` → bucket index [manuskript/models/plotModel.py:32-37]().

---

## `plotsProxyModel`

`plotsProxyModel` extends `QSortFilterProxyModel` [manuskript/models/plotsProxyModel.py:15-144](). Its purpose is to present the flat list of plots in `plotModel` as a flat list with interleaved category header rows ("Main", "Secondary", "Minors"), without a parent-child tree structure.

### `_map` Array

The central data structure is `self._map`, a list built by `mapModel()` [manuskript/models/plotsProxyModel.py:78-98](). It interleaves `QStandardItem` header objects with integer source-row indices:

```mermaid
graph LR
    subgraph "_map contents"
        m0["_map[0]: p1 (QStandardItem 'Main')"]
        m1["_map[1]: 3 (source row 3, importance=2)"]
        m2["_map[2]: p2 (QStandardItem 'Secondary')"]
        m3["_map[3]: 0 (source row 0, importance=1)"]
        m4["_map[4]: p3 (QStandardItem 'Minors')"]
        m5["_map[5]: 1 (source row 1, importance=0)"]
        m6["_map[6]: 2 (source row 2, importance=0)"]
    end
```

- When `_map[row]` is a `QStandardItem`, `mapToSource()` returns an invalid index — this row is rendered as a non-selectable category header.
- When `_map[row]` is an `int`, `mapToSource()` returns the corresponding row from the source `plotModel`.

The proxy rebuilds `_map` whenever `dataChanged` fires on `Plot.importance`, or whenever rows are inserted/removed/moved [manuskript/models/plotsProxyModel.py:65-73]().

### Display Roles for Header Rows

The `data()` override returns styled values for header rows [manuskript/models/plotsProxyModel.py:100-121]():

| Role | Value |
|---|---|
| `DisplayRole` | Category label text (e.g. "Main") |
| `ForegroundRole` | `S.highlightedTextDark` |
| `BackgroundRole` | `S.highlightLight` |
| `TextAlignmentRole` | `Qt.AlignCenter` |
| `FontRole` | Bold |

Sources: [manuskript/models/plotsProxyModel.py:15-144]()

---

## `persosProxyModel`

`persosProxyModel` in `manuskript/models/persosProxyModel.py` follows the identical design as `plotsProxyModel`, but wraps the character model instead of the plot model. It uses the same `_map` pattern and the same three category headers ("Main", "Secondary", "Minors"). It reads the importance column via `Perso.importance` (the legacy name for `Character.importance`). This proxy was the earlier version of the pattern, and `plotsProxyModel` is the actively maintained equivalent for plots.

Sources: [manuskript/models/persosProxyModel.py:1-142]()

---

## `worldModel`

`worldModel` extends `QStandardItemModel` and `searchableModel` [manuskript/models/worldModel.py:17-21](). Unlike `plotModel`, the world tree is arbitrarily deep: any item can have children, forming a full hierarchy.

**Tree structure:**

```mermaid
graph TD
    root["invisibleRootItem()"]
    root --> cat["Top-level category (level 0)"]
    cat --> sub1["Sub-element (level 1)"]
    cat --> sub2["Sub-element (level 1)"]
    sub1 --> leaf["Leaf element (level 2+)"]
```

Each item is a row of `World.name` columns, and each row uses column 0 (`World.name`) as the display text and column 1 (`World.ID`) for its unique identifier.

### Key Methods

| Method | Description |
|---|---|
| `addItem(title, parent)` | Creates a new row under `parent` (defaults to selected item), assigns a unique ID, selects it in `treeWorld` |
| `removeItem()` | Removes all currently selected items |
| `getUniqueID()` | Walks the full tree to collect all existing IDs, returns the smallest unused integer as a string |
| `listAll()` | Returns `[(name, ID, path), ...]` for every item in the tree |
| `itemByID(ID)` | Recursively finds and returns the `QStandardItem` with the given ID |
| `indexByID(ID)` | Calls `itemByID` and returns the model index |
| `path(item)` | Returns a `" > "`-separated ancestor path string |
| `children(item)` | Returns a list of all direct `QStandardItem` children |
| `selectedItem()` | Returns the currently selected item in `mw.treeWorld`, or `invisibleRootItem()` if none |

Sources: [manuskript/models/worldModel.py:26-165]()

### Visual Differentiation by Level

`worldModel.data()` customizes appearance based on depth [manuskript/models/worldModel.py:327-360]():

| Level | BackgroundRole | FontRole | TextAlignmentRole | SizeHintRole |
|---|---|---|---|---|
| 0 (top-level) | `S.highlightLight` | Bold | `AlignCenter` | height + 12px |
| 1 | — | Bold | — | height + 6px |
| 2+ | — | — | — | — |

### Templates (`dataSets`)

`worldModel.dataSets()` provides a pre-built "Fantasy world building" hierarchy [manuskript/models/worldModel.py:247-295](). `emptyDataMenu()` exposes these templates as a `QMenu`, and `setEmptyData()` recursively inserts the items via `addItem()`.

The default template includes three top-level categories: **Physical**, **Cultural**, and **Magic system**, with leaf items like `"Climate"`, `"Religion"`, `"Magical places"`, etc.

---

## `plotTreeView`

`plotTreeView` is a `QTreeWidget` (not a model-backed `QTreeView`) that reads from a `plotModel` and renders plots grouped by importance [manuskript/ui/views/plotTreeView.py:14-213]().

**Data flow:**

```mermaid
graph LR
    pm["plotModel"]
    ptv["plotTreeView"]
    pm -- "getPlotsByImportance()" --> ptv
    pm -- "getPlotNameByID(ID)" --> ptv
    pm -- "getSubPlotsByID(ID)" --> ptv
    ptv -- "dataChanged / rowsInserted / rowsRemoved" --> upd["updateItems() / updateNames()"]
```

Sources: [manuskript/ui/views/plotTreeView.py:39-44]()

### `updateItems()`

`updateItems()` fully rebuilds the widget contents [manuskript/ui/views/plotTreeView.py:120-167]():

1. Clears all items
2. Creates three `QTreeWidgetItem` category headers ("Main", "Secondary", "Minor") with styled background and bold font
3. For each category, appends plot items with the plot name text and the plot ID stored in `Qt.UserRole`
4. Optionally adds subplot children when `_showSubPlot` is `True`
5. Restores the previously selected item by matching `_lastID`
6. Calls `expandAll()`

### Filtering

`setFilter(text)` stores a filter string. `updateItems()` skips any plot whose name does not contain the filter text (case-insensitive) [manuskript/ui/views/plotTreeView.py:146-148]().

### Drag-and-Drop

`plotTreeView` exports drag data as `application/xml` containing `outlineItem` elements [manuskript/ui/views/plotTreeView.py:173-199](). Each subplot in the drag produces an `outlineItem` with:
- `title` = subplot name
- `summaryFull` = subplot summary
- `notes` = `**Plot:** {P:plotID:}` (a plot reference string via `Ref.plotReference`)

This allows dragging a plot step directly into the outline as a new scene node.

---

## `plotDelegate`

`plotDelegate` is a `QStyledItemDelegate` applied to the subplot name column [manuskript/ui/views/plotDelegate.py:11-117](). It provides:

- A `QLineEdit` editor with right-aligned text and no frame
- A leading `list-add` icon button that opens a popup `QMenu` with preset plot step names

**Preset categories and steps available in the menu:**

| Category | Example Steps |
|---|---|
| General | Promise, Problem, Progress, Resolution |
| Try / Fail | No and, Yes but |
| Freytag's pyramid | Exposition, Rising action, Climax, Falling action, Resolution |
| Three acts | 1. Setup … 3. Ending (with separators per act) |
| Hero's journey | Ordinary world, Call to adventure … Return |
| Dan Wells 7-point | Hook, Plot Turn 1 … Resolution |

Selecting a menu item calls `submit()`, which sets the editor text, followed by `setModelData()` writing the value back to the model [manuskript/ui/views/plotDelegate.py:106-116]().

---

## Component Relationships

**Component map — Plot subsystem:**

```mermaid
graph TD
    plotModel["plotModel\n(QStandardItemModel)"]
    plotsProxyModel["plotsProxyModel\n(QSortFilterProxyModel)"]
    plotTreeView["plotTreeView\n(QTreeWidget)"]
    plotDelegate["plotDelegate\n(QStyledItemDelegate)"]
    lstPlots["mw.lstPlots\n(plotTreeView)"]
    lstSubPlots["mw.lstSubPlots\n(QTreeView / lstSubPlots)"]

    plotModel --> plotsProxyModel
    plotModel --> plotTreeView
    plotTreeView --> lstPlots
    plotDelegate --> lstSubPlots
    plotModel --> lstSubPlots
```

**Component map — World subsystem:**

```mermaid
graph TD
    worldModel["worldModel\n(QStandardItemModel)"]
    treeWorld["mw.treeWorld\n(QTreeView)"]
    worldModel --> treeWorld
    worldModel -- "selectedItem() / selectedIndex()" --> treeWorld
    worldModel -- "emptyDataMenu()" --> menu["QMenu (template loader)"]
```

Sources: [manuskript/models/plotModel.py:19-284](), [manuskript/models/plotsProxyModel.py:15-144](), [manuskript/models/worldModel.py:17-408](), [manuskript/ui/views/plotTreeView.py:14-213](), [manuskript/ui/views/plotDelegate.py:11-117]()

---

## Search Integration

Both `plotModel` and `worldModel` implement the `searchableModel` interface.

**`plotModel.searchableItems()`** [manuskript/models/plotModel.py:277-282]() returns a list of `plotItemSearchWrapper` instances — one per top-level plot row. `plotItemSearchWrapper.searchOccurrences()` handles:
- Direct column search (name, summary, description)
- Character name lookup for the `Plot.characters` column (resolving IDs to names via `getCharacterByID`)
- Recursive search through all `PlotStep` rows via `searchInPlotSteps()`
- Returns `searchResultModel` instances with Model type `Model.Plot` or `Model.PlotStep`

**`worldModel.searchableItems()`** [manuskript/models/worldModel.py:365-374]() recursively walks the `invisibleRootItem()` tree and wraps each item in a `WorldItemSearchWrapper`. Search data is read by forwarding the column index to the model's `data()` method via the item's index.

Sources: [manuskript/models/plotModel.py:277-388](), [manuskript/models/worldModel.py:365-408]()

---

# Page: References System

# References System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/models/outlineModel.py
- manuskript/models/references.py
- manuskript/ui/editors/editorWidget.py
- manuskript/ui/views/outlineBasics.py
- manuskript/ui/views/storylineView.py
- manuskript/ui/views/storylineView_ui.ui

</details>



This page documents `manuskript/models/references.py`, which provides a cross-entity linking system that connects outline items, characters, plots, and world elements using short reference strings embedded in text fields. For details on the data models these references point into, see the [Outline Model](#4.1), [Character Model](#4.2), and [Plot and World Models](#4.3). For how references are rendered inside the storyline visualization, see the discussion of `storylineView` below.

---

## Purpose and Scope

The References System gives every major entity in a Manuskript project a stable, terse identifier string — for example `{C:3:}` for a character or `{T:17:}` for an outline scene. These strings can appear in any free-text notes field throughout the application. The system provides:

- **Factory functions** to build reference strings from entity IDs.
- **Resolution functions** to look up entities by their reference strings, returning HTML-formatted descriptions or tooltips.
- **Search helpers** to scan the outline tree for items that contain a specific reference.
- **An `open()` function** that navigates the UI to the referenced entity.

---

## Reference String Format

A reference is a short string matching the pattern:

```
{<TypeLetter>:<NumericID>:<optional-text>}
```

| Constant | Value | Entity type |
|---|---|---|
| `CharacterLetter` | `C` | Character |
| `TextLetter` | `T` | Outline item (scene or folder) |
| `PlotLetter` | `P` | Plot |
| `WorldLetter` | `W` | World element |

**Examples:**

| String | Meaning |
|---|---|
| `{C:3:}` | Character with ID 3 |
| `{T:17:}` | Outline item with ID 17 |
| `{P:5:}` | Plot with ID 5 |
| `{W:9:}` | World element with ID 9 |

Two regex patterns are defined at module level for parsing:

- `RegEx = r"{(\w):(\d+):?.*?}"` — capturing, used in full-match and substitution.
- `RegExNonCapturing = r"{\w:\d+:?.*?}"` — used where match groups are not needed.
- `EmptyRef = "{{{}:{}:{}}}"` — string template for constructing references.
- `EmptyRefSearchable = "{{{}:{}:"` — stripped form (no closing brace) used for plain text search.

Sources: [manuskript/models/references.py:26-41]()

---

## Architecture Overview

**Diagram: references.py module structure and relationships to models**

```mermaid
graph TD
    subgraph "references.py"
        Factory["Factory functions\nplotReference / characterReference\ntextReference / worldReference"]
        Resolve["Resolution functions\ninfos / shortInfos / tooltip / title / type / ID"]
        Helpers["Helper functions\nrefToLink / linkifyAllRefs\nfindReferencesTo / listReferences\nbasicFormat / open"]
        Regex["Regex constants\nRegEx / RegExNonCapturing\nEmptyRef / EmptyRefSearchable"]
        Colors["Highlight colors\nTextHighlightColor\nCharacterHighlightColor\nPlotHighlightColor\nWorldHighlightColor"]
    end

    Factory --> Regex
    Resolve --> Regex
    Helpers --> Regex

    Resolve --> mdlOutline["outlineModel\n(mainWindow().mdlOutline)"]
    Resolve --> mdlCharacter["characterModel\n(mainWindow().mdlCharacter)"]
    Resolve --> mdlPlots["plotModel\n(mainWindow().mdlPlots)"]
    Resolve --> mdlWorld["worldModel\n(mainWindow().mdlWorld)"]

    storylineView["storylineView\n(ui/views/storylineView.py)"] --> Factory
    storylineView --> Resolve
    storylineView --> Helpers
```

Sources: [manuskript/models/references.py:1-50](), [manuskript/ui/views/storylineView.py:1-95]()

---

## Factory Functions

These functions construct reference strings from numeric IDs. Each takes an `ID` argument and an optional `searchable` flag.

| Function | Type letter | Example output | Searchable output |
|---|---|---|---|
| `characterReference(ID)` | `C` | `{C:3:}` | `{C:3:` |
| `textReference(ID)` | `T` | `{T:17:}` | `{T:17:` |
| `plotReference(ID)` | `P` | `{P:5:}` | `{P:5:` |
| `worldReference(ID)` | `W` | `{W:9:}` | `{W:9:` |

When `searchable=True`, the closing brace and trailing segment are omitted. This produces a partial string that can be matched with a plain `in` test rather than a regex, used by `findReferencesTo`.

Sources: [manuskript/models/references.py:44-78]()

---

## Resolution Functions

These functions accept a reference string, parse it with `RegEx`, identify the type letter, then delegate to the appropriate model.

**Diagram: resolution call flow**

```mermaid
flowchart TD
    input["ref string\ne.g. {C:3:}"]
    regex["re.fullmatch(RegEx, ref)\nextract _type, _ref"]
    input --> regex

    regex -->|"_type == C"| charModel["mainWindow().mdlCharacter\n.getCharacterByID(_ref)"]
    regex -->|"_type == T"| outlineModel["mainWindow().mdlOutline\n.getIndexByID(_ref)"]
    regex -->|"_type == P"| plotModel["mainWindow().mdlPlots\n.getIndexFromID(_ref)"]
    regex -->|"_type == W"| worldModel["mainWindow().mdlWorld\n.indexByID(_ref)"]

    charModel --> result["HTML or dict"]
    outlineModel --> result
    plotModel --> result
    worldModel --> result
```

Sources: [manuskript/models/references.py:84-468]()

### `shortInfos(ref)`

Returns a plain Python dict with basic entity metadata, or a sentinel value:

- Returns `-1` if `ref` does not match `RegEx` (not a reference at all).
- Returns `None` if it parses as a valid reference but the entity cannot be found in the model.
- Returns a dict on success. Keys always include `"type"` and `"ID"`. Additional keys depend on type:

| Type | Extra keys |
|---|---|
| `T` | `"title"`, `"path"`, `"text_type"` (`"folder"` or `"text"`) |
| `C` | `"title"`, `"name"` |
| `P` | `"title"` |
| `W` | `"title"`, `"path"` |

Sources: [manuskript/models/references.py:405-468]()

### `title(ref)`, `type(ref)`, `ID(ref)`

Thin wrappers around `shortInfos`. Each calls `shortInfos` and returns the corresponding key, or `None` on failure.

Sources: [manuskript/models/references.py:471-487]()

### `tooltip(ref)`

Returns a short HTML string suitable for a `QToolTip`. Delegates to `shortInfos` for data, then formats it per type:

| Type | Tooltip format |
|---|---|
| `T` (folder) | `Folder: <b>title</b><br><i>path</i>` |
| `T` (text) | `Text: <b>title</b><br><i>path</i>` |
| `C` | `Character: <b>name</b>` |
| `P` | `Plot: <b>name</b>` |
| `W` | `World: <b>name</b> (path)` |

Sources: [manuskript/models/references.py:489-516]()

### `infos(ref)`

Returns a full multi-section HTML document describing the referenced entity. Per type, it includes:

- **Text (`T`)**: title, breadcrumb path (as `textReference` links), word stats, POV character link, status, label, short/long summary, notes (with `linkifyAllRefs`), and a "Referenced in" section via `listReferences`.
- **Character (`C`)**: name, "Go to" link, basic fields (motivation, goal, conflict, epiphany, summaries), detailed custom infos, list of scenes where the character is POV, and "Referenced in".
- **Plot (`P`)**: name, "Go to" link, description, result, linked characters, resolution steps, and "Referenced in".
- **World (`W`)**: name, "Go to" link, description, passion, conflict, and "Referenced in".

Sources: [manuskript/models/references.py:84-402]()

---

## Helper Functions

### `refToLink(ref)`

Converts a reference string into an HTML `<a href='...'>` element. The `href` attribute contains the full reference string (e.g. `{C:3:}`), used by the application's internal link handler. The link text is the entity's human-readable name.

Returns the raw `ref` string unchanged if the entity cannot be resolved.

Sources: [manuskript/models/references.py:523-561]()

### `linkifyAllRefs(text)`

Applies `refToLink` to every reference substring found in `text` using `re.sub` with `RegEx`. Used when rendering notes fields in `infos()`.

Sources: [manuskript/models/references.py:563-565]()

### `findReferencesTo(ref, parent=None, recursive=True)`

Searches the outline tree for items whose `Outline.notes` field contains the given reference. Uses plain string search (not regex) by stripping `ref` to its searchable form. Both the searchable form and the bare `{L:ID}` form are searched to handle both serialization styles.

Returns a list of outline item IDs (`str`).

```
findReferencesTo("{C:3:}")
# → searches notes fields for "{C:3:" and "{C:3}"
# → returns list of outline item IDs that contain it
```

Sources: [manuskript/models/references.py:567-585]()

### `listReferences(ref, title=...)`

Calls `findReferencesTo` and formats the results as an HTML `<ul>` list of `<a href>` links to each referencing outline item. Returns an empty string if nothing references `ref`. Used at the bottom of every `infos()` output block.

Sources: [manuskript/models/references.py:587-601]()

### `basicFormat(text)`

Replaces `\n` with `<br>` and applies `linkifyAllRefs`. Used when rendering world element fields (description, passion, conflict) in `infos()`.

Sources: [manuskript/models/references.py:603-608]()

### `open(ref)`

Navigates the main window UI to the entity identified by `ref`. Per type:

| Type | UI action |
|---|---|
| `C` | Switches to character tab, selects the character in `lstCharacters` |
| `T` | Switches to writing tab, opens item in `mainEditor` |
| `P` | Switches to plots tab, selects the plot in `lstPlots` |
| `W` | Switches to world tab, selects the element in `treeWorld` |

Returns `True` on success, `False` if the entity is not found. Logs an error via `LOGGER` on failure.

Sources: [manuskript/models/references.py:610-669]()

---

## Highlight Colors

Four `QColor` constants are defined for use by syntax highlighters and other UI components that color-code reference types inline:

| Constant | Type | Base color blend |
|---|---|---|
| `TextHighlightColor` | `T` | Blue + window background |
| `CharacterHighlightColor` | `C` | Yellow + window background |
| `PlotHighlightColor` | `P` | Red + window background |
| `WorldHighlightColor` | `W` | Green + window background |

Each is blended at 30% saturation against the window background color using `mixColors` from `manuskript.functions`.

Sources: [manuskript/models/references.py:37-41]()

---

## storylineView Integration

`manuskript/ui/views/storylineView.py` is the primary consumer of the references module outside of the HTML info panels. It renders a graphical overview showing how plots and characters relate to scenes across the outline.

**Diagram: storylineView reference usage**

```mermaid
flowchart TD
    setModels["storylineView.setModels(\nmdlOutline, mdlCharacter, mdlPlots)"]

    plotsID["mdlPlots.getPlotsByImportance()"]
    charsID["mdlCharacter.getCharactersByImportance()"]

    plotRef["references.plotReference(ID)"]
    charRef["references.characterReference(c.ID())"]

    trackedItems["trackedItems list\n(array of reference strings)"]

    plotsID --> plotRef --> trackedItems
    charsID --> charRef --> trackedItems

    listItems["listItems(item, rect, level)\n(walks outline tree)"]
    trackedItems --> listItems

    findRef["references.findReferencesTo(ref, c, recursive=False)\n(scans notes of each scene and its parents)"]
    listItems --> findRef

    tooltip1["references.tooltip(textReference(child.ID()))\n(rect tooltip for each scene)"]
    tooltip2["references.tooltip(ref)\n(line and label tooltip)"]
    titleFn["references.title(ref)\n(label text for each tracked item)"]
    typeCheck["references.type(ref) == CharacterLetter\n(branch: POV vs. notes search)"]
    IDfn["references.ID(ref)\n(resolve character ID for POV check)"]
    openFn["references.open(self._ref)\n(RefCircle double-click)"]

    listItems --> tooltip1
    listItems --> typeCheck
    typeCheck --> IDfn
    listItems --> tooltip2
    trackedItems --> titleFn
    trackedItems --> tooltip2
    openFn --> listItems
```

Sources: [manuskript/ui/views/storylineView.py:67-270]()

### Key behaviors

- `plotReferences()` and `charactersReferences()` build the `trackedItems` list by calling `plotReference` and `characterReference` on IDs from the respective models.
- For each text scene in the outline, `storylineView` checks whether any tracked reference appears in the scene's notes (via `findReferencesTo`) or whether a character is the scene's POV.
- When a match is found, a `RefCircle` graphics item is created. Its tooltip is set via `references.tooltip`, and double-clicking it calls `references.open`.
- Each row in the tracked-items panel and each horizontal `PlotLine` also carries a tooltip from `references.tooltip`.

Sources: [manuskript/ui/views/storylineView.py:191-309]()

---

## Data Flow Summary

**Diagram: end-to-end data flow for a reference string**

```mermaid
sequenceDiagram
    participant "User / Text Field" as user
    participant "references.py" as ref
    participant "outlineModel / characterModel / plotModel / worldModel" as models
    participant "MainWindow UI" as mw

    user->>ref: "ref string {C:3:}"
    ref->>ref: "re.fullmatch(RegEx, ref)"
    ref->>models: "getCharacterByID(3)"
    models-->>ref: "character object"
    ref-->>user: "infos() → HTML panel"
    ref-->>user: "tooltip() → QToolTip string"
    user->>ref: "open({C:3:})"
    ref->>mw: "tabMain.setCurrentIndex(TabPersos)"
    ref->>mw: "lstCharacters.setCurrentItem(item)"
```

Sources: [manuskript/models/references.py:84-669]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/functions/__init__.py
- manuskript/logging.py
- manuskript/ui/collapsibleGroupBox.py
- manuskript/ui/editors/fullScreenEditor.py
- manuskript/ui/editors/mainEditor.py
- manuskript/ui/editors/mainEditor_ui.py
- manuskript/ui/editors/mainEditor_ui.ui
- manuskript/ui/editors/tabSplitter.py
- manuskript/ui/editors/themes.py
- manuskript/ui/highlighters/MMDHighlighter.py
- manuskript/ui/highlighters/__init__.py
- manuskript/ui/highlighters/basicHighlighter.py
- manuskript/ui/highlighters/markdownEnums.py
- manuskript/ui/highlighters/markdownHighlighter.py
- manuskript/ui/highlighters/markdownTokenizer.py
- manuskript/ui/style.py
- manuskript/ui/views/MDEditCompleter.py
- manuskript/ui/views/MDEditView.py
- manuskript/ui/views/corkDelegate.py
- manuskript/ui/views/corkView.py
- manuskript/ui/views/metadataView.py
- manuskript/ui/views/outlineDelegates.py
- manuskript/ui/views/textEditView.py
- manuskript/ui/views/treeDelegates.py
- manuskript/ui/views/webView.py

</details>



This page introduces Manuskript's UI component layer: the editing stack, custom text views, and the delegate system used to render outline items. It covers the widgets and classes found under `manuskript/ui/editors/`, `manuskript/ui/views/`, and `manuskript/ui/highlighters/`.

For the application shell that hosts this UI (the `MainWindow`, `QStackedWidget`, and dock widgets), see page [3.2](#3.2). For import/export dialogs, see pages [7](#7) and [8](#8).

---

## Component Overview

The UI is built from a layered set of cooperating widgets. At the top level, `mainEditor` acts as the root editing surface. Inside it, `tabSplitter` manages multiple open documents through tabs and split panes. Each pane holds one `editorWidget`, which selects among several view modes. The text views and highlighters operate at the lowest layer, closest to the model data.

**Diagram: UI Widget Hierarchy**

```mermaid
graph TD
    MainWindow["MainWindow\n(manuskript/mainWindow.py)"]
    ME["mainEditor\n(editors/mainEditor.py)"]
    TS["tabSplitter\n(editors/tabSplitter.py)"]
    EW["editorWidget\n(editors/editorWidget.py)"]
    FSE["fullScreenEditor\n(editors/fullScreenEditor.py)"]
    MV["metadataView\n(views/metadataView.py)"]
    CV["corkView\n(views/corkView.py)"]
    OV["outlineView\n(QTreeView subclass)"]
    TEV["textEditView\n(views/textEditView.py)"]
    MDEV["MDEditView\n(views/MDEditView.py)"]
    MDEC["MDEditCompleter\n(views/MDEditCompleter.py)"]
    BH["BasicHighlighter\n(highlighters/basicHighlighter.py)"]
    MH["MarkdownHighlighter\n(highlighters/markdownHighlighter.py)"]

    MainWindow --> ME
    ME --> TS
    ME --> FSE
    TS --> EW
    EW --> MV
    EW --> CV
    EW --> OV
    EW --> TEV
    TEV --> MDEV
    MDEV --> MDEC
    TEV --> BH
    MDEV --> MH
```

Sources: [manuskript/ui/editors/mainEditor.py:1-65](), [manuskript/ui/editors/tabSplitter.py:1-37](), [manuskript/ui/views/textEditView.py:26-90](), [manuskript/ui/views/MDEditView.py:20-53]()

---

## Editor Stack

### `mainEditor`

`mainEditor` ([manuskript/ui/editors/mainEditor.py]()) is the top-level widget for the writing tab. It owns a `tabSplitter` and a toolbar row containing:

| Widget | Purpose |
|---|---|
| `btnGoUp` | Navigate to the parent `outlineItem` |
| `btnRedacFolderText` | Switch folder view to scrolling text |
| `btnRedacFolderCork` | Switch folder view to cork board |
| `btnRedacFolderOutline` | Switch folder view to outline table |
| `sldCorkSizeFactor` | Scale cork cards (50–200%) |
| `lblRedacWC` | Live word/char count |
| `lblRedacProgress` | Goal progress bar pixmap |
| `btnRedacFullscreen` | Open `fullScreenEditor` |

Key methods:

| Method | Behavior |
|---|---|
| `setCurrentModelIndex(index, newTab, tabWidget)` | Opens an `outlineItem` in the current or new tab |
| `tabChanged()` | Syncs the toolbar state when the active tab changes |
| `selectionChanged()` | Responds to selection changes in `treeRedacOutline` |
| `updateStats()` | Recomputes `lblRedacWC` and `lblRedacProgress` |
| `showFullScreen()` | Constructs and shows a `fullScreenEditor` |
| `setFolderView(view)` | Delegates to `editorWidget.setFolderView()` |
| `closeAllTabs()` | Closes every tab across all splitters |

Sources: [manuskript/ui/editors/mainEditor.py:66-450]()

---

### `tabSplitter`

`tabSplitter` ([manuskript/ui/editors/tabSplitter.py]()) wraps a `QSplitter` containing a `QTabWidget` (`self.tab`). A second `tabSplitter` (`self.secondTab`) can be inserted into the splitter to create recursive horizontal or vertical split panes.

**Split states:**

| `splitState` | Orientation |
|---|---|
| `0` | No split (single pane) |
| `1` | Horizontal split |
| `2` | Vertical split |

Each `tabSplitter` has two overlay buttons:
- `btnSplit` — cycles through split states
- `btnTarget` — toggles `isTarget`; when set, this pane mirrors the selection from the outline tree

The `focusChanged` slot tracks which sub-pane (`focusTab = 1` or `2`) has keyboard focus and notifies `mainEditor.tabChanged()` accordingly.

`tabSplitter` supports drag-and-drop of outline items via `dragEnterEvent` and `dropEvent` ([manuskript/ui/editors/tabSplitter.py:86-96]()).

Sources: [manuskript/ui/editors/tabSplitter.py:17-274]()

---

### `editorWidget`

`editorWidget` (referenced in `mainEditor.py` but defined in `manuskript/ui/editors/editorWidget.py`) displays one `outlineItem` and switches between four view modes based on whether the item is a folder or text node:

| `folderView` value | Widget shown | Applicable to |
|---|---|---|
| `"text"` | Scrolling `textEditView` per child | Folders |
| `"cork"` | `corkView` (index card grid) | Folders |
| `"outline"` | `QTreeView` with outline delegates | Folders |
| *(default)* | Single `MDEditCompleter` + `metadataView` | Text items |

Sources: [manuskript/ui/editors/mainEditor.py:214-244]()

---

### `fullScreenEditor`

`fullScreenEditor` ([manuskript/ui/editors/fullScreenEditor.py]()) is an independent full-screen `QWidget` that wraps an `MDEditView` instance. It is created by `mainEditor.showFullScreen()` and destroyed via `leaveFullscreen()`.

**Diagram: `fullScreenEditor` Widget Composition**

```mermaid
graph TD
    FSE["fullScreenEditor"]
    Editor["MDEditView\n(self.editor)"]
    SB["myScrollBar\n(self.scrollBar)"]
    TP["myPanel\n(self.topPanel)"]
    BP["myPanel\n(self.bottomPanel)"]
    LP["myPanel\n(self.leftPanel)"]
    Locker["locker\n(self.locker)"]
    Path["myPath\n(self.wPath)"]
    Clock["myClockLabel\n(self.lblClock)"]
    Themes["lstThemes\n(QComboBox)"]

    FSE --> Editor
    FSE --> SB
    FSE --> TP
    FSE --> BP
    FSE --> LP
    LP --> Locker
    TP --> Path
    BP --> Clock
    BP --> Themes
```

Panels auto-hide by being moved off-screen to `geometry().bottomRight()` when the cursor is not over their region. Right-clicking a panel shows a context menu to toggle individual widgets and the auto-hide setting, stored in `settings.fullscreenSettings`.

Theme loading is handled by functions in `manuskript/ui/editors/themes.py`:
- `findThemePath(themeName)` — resolves a `.theme` filename to an absolute path
- `loadThemeDatas(themeFile)` — reads a `.theme` ini file into a dict
- `generateTheme(themeDatas, screenRect)` — renders a `QPixmap` background
- `setThemeEditorDatas(editor, themeDatas, pixmap, screenRect)` — applies font, block format, and geometry to the embedded `MDEditView`

Navigation between sibling items uses `previousTextItem()` / `nextTextItem()`, which walk the `outlineItem` tree to find the adjacent non-folder leaf.

Sources: [manuskript/ui/editors/fullScreenEditor.py:25-483](), [manuskript/ui/editors/themes.py:17-215]()

---

## Text Views

### `textEditView`

`textEditView` ([manuskript/ui/views/textEditView.py]()) subclasses `QTextEdit` and is the base for all model-bound text editors. It binds to a single column of an `outlineModel` (or any `QAbstractItemModel`) via `setCurrentModelIndex()`.

**Diagram: `textEditView` Model Binding and Data Flow**

```mermaid
sequenceDiagram
    participant Model as "outlineModel"
    participant TEV as "textEditView"
    participant Timer as "updateTimer (QTimer)"
    participant Doc as "QTextDocument"

    Model->>TEV: "dataChanged signal"
    TEV->>TEV: "update(topLeft, bottomRight)"
    TEV->>Doc: "setPlainText()"
    Note over TEV,Timer: "User types"
    Doc->>Timer: "contentsChanged → start()"
    Timer-->>TEV: "timeout → submit()"
    TEV->>Model: "setData(index, text)"
```

Key methods:

| Method | Role |
|---|---|
| `setCurrentModelIndex(index)` | Binds to a model index; calls `setupEditorForIndex` and `loadFontSettings` |
| `setCurrentModelIndexes(indexes)` | Binds to multiple indexes; shows "Various" placeholder if they differ |
| `updateText()` | Pulls current data from the model into the document |
| `submit()` | Pushes document text back to the model via `setData` |
| `loadFontSettings()` | Reads `settings.textEditor` and applies stylesheet, `QTextBlockFormat`, and cursor width |
| `toggleSpellcheck(v)` | Enables/disables spell checking and triggers rehighlight |
| `setDict(d)` | Swaps the active `Spellchecker` dictionary |

The update timer (`updateTimer`) is a 500 ms single-shot `QTimer`; typing restarts it. `submit()` is also called on `focusOutEvent` and on `Key_Space`. Ctrl+Scroll changes the font size globally across all `textEditView` instances ([manuskript/ui/views/textEditView.py:469-492]()).

The context menu (`createStandardContextMenu`) appends spell correction suggestions and quick-create actions for characters, plot items, and world items based on the selected word.

Sources: [manuskript/ui/views/textEditView.py:26-753]()

---

### `MDEditView`

`MDEditView` ([manuskript/ui/views/MDEditView.py]()) extends `textEditView` with Markdown-specific behavior:

- Forces `_highlighterClass = MarkdownHighlighter`
- Sets `_textFormat = "md"`
- Implements smart `handleCarriageReturn()` for continuing numbered lists, bullet lists, and blockquotes
- Provides inline formatting helpers: `bold()`, `italic()`, `strike()`, `verbatim()`, `blockquote()`, `orderedList()`, `unorderedList()`, `titleATX()`, `titleSetext()`
- Implements typewriter scrolling via `centerCursor()`, connected to `cursorPositionChanged`
- Detects clickable regions (links, images) via `getClickRects()` and opens them on Ctrl+Click
- Implements focus mode: dims text outside the current paragraph, line, or sentence depending on `settings.textEditor["focusMode"]`

### `MDEditCompleter`

`MDEditCompleter` ([manuskript/ui/views/MDEditCompleter.py]()) further extends `MDEditView` by adding an inline reference completer (`completer` widget). It detects `{C:`, `{P:`, `{W:` reference prefixes and pops up a completion list from the relevant models. It also detects and renders reference tags as clickable rectangles (`refRects`) in the editor viewport.

Sources: [manuskript/ui/views/MDEditView.py:20-578](), [manuskript/ui/views/MDEditCompleter.py:14-200]()

---

## Highlighters

All highlighters inherit from `BasicHighlighter` ([manuskript/ui/highlighters/basicHighlighter.py]()), which subclasses `QSyntaxHighlighter`.

**Diagram: Highlighter Class Hierarchy**

```mermaid
classDiagram
    class QSyntaxHighlighter {
        +highlightBlock(text)
    }
    class BasicHighlighter {
        +doHighlightBlock(text)
        +updateColorScheme()
        +spellCheck(text)
        +setDefaultBlockFormat(bf)
        +setMisspelledColor(color)
    }
    class MMDHighlighter {
        +MARKDOWN_REGEX dict
        +doHighlightBlock(text)
    }
    class MarkdownHighlighter {
        +tokenizer MarkdownTokenizer
        +doHighlightBlock(text)
        +unfocusConditions()
        +applyFormattingForToken(token, text)
        +updateColorScheme()
    }

    QSyntaxHighlighter <|-- BasicHighlighter
    BasicHighlighter <|-- MMDHighlighter
    BasicHighlighter <|-- MarkdownHighlighter
```

`BasicHighlighter` handles spell-check underlines using color codes from `_errorColors` (one per LanguageTool issue type), and draws reference link highlights. It reads font and color settings from `settings.textEditor` in `updateColorScheme()`.

`MarkdownHighlighter` uses `MarkdownTokenizer` ([manuskript/ui/highlighters/markdownTokenizer.py]()) to tokenize each block. The tokenizer is a port of GhostWriter's tokenizer; it produces a list of `Token` objects carrying position, length, and type. The highlighter then calls `applyFormattingForToken()` for each token to set character formats for headings, bold, italic, code, links, blockquotes, etc.

Block state is stored in `MarkdownState` enums ([manuskript/ui/highlighters/markdownEnums.py]()); it is used to propagate multi-block constructs (fenced code blocks, blockquotes) across `highlightBlock` calls.

Sources: [manuskript/ui/highlighters/basicHighlighter.py:18-200](), [manuskript/ui/highlighters/markdownHighlighter.py:33-400](), [manuskript/ui/highlighters/markdownTokenizer.py:35-200]()

---

## Custom Views and Delegates

### Cork Board

`corkView` ([manuskript/ui/views/corkView.py]()) is a `QListView` subclass that displays child `outlineItem`s as index cards. It uses `corkDelegate` ([manuskript/ui/views/corkDelegate.py]()) for all painting and editing.

`corkDelegate` supports two visual styles (`settings.corkStyle == "new"` selects `paint_v2`/`updateRects_v2`; the legacy style uses `paint_v1`/`updateRects_v1`). Each card renders:
- A background colored by the `settings.viewSettings["Cork"]["Background"]` mapping
- An icon (colorizable via `colorifyPixmap`)
- A title bar (with optional corner label color)
- A one-line summary (`Outline.summarySentence`) in the `mainLineRect`
- A full summary (`Outline.summaryFull`) in the `mainTextRect`
- A status watermark (rotated 35°) if `Outline.status` is set

Editing is region-hit-tested: clicking in `titleRect`, `mainLineRect`, or `mainTextRect` creates a `QLineEdit` or `QPlainTextEdit` editor targeting the corresponding model column.

Sources: [manuskript/ui/views/corkView.py:12-62](), [manuskript/ui/views/corkDelegate.py:16-600]()

---

### Outline View Delegates

`manuskript/ui/views/outlineDelegates.py` provides delegates for the outline table columns:

| Class | Column | Behavior |
|---|---|---|
| `outlineTitleDelegate` | `Outline.title` | Paints background, icon, text with per-item color from `outlineItemColors()` |
| `outlineCharacterDelegate` | `Outline.POV` | Paints character name+icon; creates `QComboBox` editor grouped by importance |
| `outlineLabelDelegate` | `Outline.label` | Paints label icon+text; creates `QComboBox` editor from `mdlLabels` |
| `outlineStatusDelegate` | `Outline.status` | Paints status text; creates `QComboBox` editor from `mdlStatus` |
| `outlineGoalPercentageDelegate` | `Outline.goalPercentage` | Draws a progress bar using `drawProgress()`, width scaled by nesting level |
| `outlineCompileDelegate` | `Outline.compile` | Suppresses display text |

### Tree View Delegates

`manuskript/ui/views/treeDelegates.py` provides `treeTitleDelegate` for the left-hand outline tree (`treeRedacOutline`). It paints item backgrounds and icon colorization using the same `outlineItemColors()` / `settings.viewSettings["Tree"]` mechanism as the outline delegates, but adapts layout for a `QTreeView` context.

Sources: [manuskript/ui/views/outlineDelegates.py:14-367](), [manuskript/ui/views/treeDelegates.py:15-200]()

---

### `metadataView`

`metadataView` ([manuskript/ui/views/metadataView.py]()) is a panel shown alongside the text editor for text items. It contains `textEditView` instances bound to `Outline.summarySentence`, `Outline.summaryFull`, and `Outline.notes`, plus a `properties` sub-widget and a `revisions` view. It updates via `selectionChanged()`, which accepts either a `QAbstractItemView` or a selection model as sender.

Sources: [manuskript/ui/views/metadataView.py:10-131]()

---

## Styling

`manuskript/ui/style.py` extracts palette colors from `qApp.palette()` at import time and provides a set of stylesheet-generating functions used across the UI:

| Function | Consumer |
|---|---|
| `mainWindowSS()` | `MainWindow` base stylesheet |
| `mainEditorTabSS()` | `tabSplitter` tab bar styling; adapts to `settings.textEditor["background"]` |
| `lineEditSS()` | `metadataView.txtSummarySentence` |
| `transparentSS()` | `metadataView.txtSummaryFull`, `txtNotes` |
| `simpleScrollBarV()` | Scrollbar styling applied to many views |
| `collapsibleGroupBoxButton()` | `collapsibleGroupBox` header |

Named color variables such as `highlight`, `textLight`, `textLighter`, `highlightLight`, and `mid` are used throughout delegate paint code and stylesheet strings.

Sources: [manuskript/ui/style.py:1-250]()

---

## Child Pages

Detailed documentation for each subsystem:

- [5.1 Main Editor](#5.1) — `mainEditor`, `tabSplitter`, `editorWidget` view modes, `metadataView`, `corkView`
- [5.2 Full Screen Editor](#5.2) — `fullScreenEditor`, theme system, status bar, navigation
- [5.3 Text Editing and Markdown Highlighting](#5.3) — `textEditView`, `MDEditView`, `BasicHighlighter`, `MarkdownHighlighter`, `MarkdownTokenizer`, `MDEditCompleter`
- [5.4 Views and Delegates](#5.4) — `corkDelegate`, `outlineTitleDelegate`, `treeTitleDelegate`, goal progress and search result rendering

---

# Page: Main Editor

# Main Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/models/outlineModel.py
- manuskript/models/references.py
- manuskript/ui/editors/editorWidget.py
- manuskript/ui/editors/mainEditor.py
- manuskript/ui/editors/mainEditor_ui.py
- manuskript/ui/editors/mainEditor_ui.ui
- manuskript/ui/editors/tabSplitter.py
- manuskript/ui/style.py
- manuskript/ui/views/corkView.py
- manuskript/ui/views/metadataView.py
- manuskript/ui/views/outlineBasics.py
- manuskript/ui/views/storylineView.py
- manuskript/ui/views/storylineView_ui.ui

</details>



This page documents the **main editing area** of Manuskript's writing interface: the `mainEditor` widget, the `tabSplitter` container, and the `editorWidget` per-item view. It covers how outline items are opened, how tabs and split panes are managed, and how `editorWidget` selects between its four rendering modes.

For the text editing component that displays inside an `editorWidget`, see [Text Editing and Markdown Highlighting](#5.3). For the full-screen writing mode, see [Full Screen Editor](#5.2). For the outline data model that feeds all of these views, see [Outline Model](#4.1).

---

## Component Overview

The main editor is composed of three nested classes that each handle a distinct scope of responsibility:

| Class | File | Responsibility |
|---|---|---|
| `mainEditor` | `manuskript/ui/editors/mainEditor.py` | Toolbar, stats bar, fullscreen launch, top-level coordination |
| `tabSplitter` | `manuskript/ui/editors/tabSplitter.py` | Tab widget + optional split into a second `tabSplitter` |
| `editorWidget` | `manuskript/ui/editors/editorWidget.py` | Renders one `outlineItem` in one of four view modes |

**Class nesting diagram: `mainEditor` → `tabSplitter` → `editorWidget`**

```mermaid
graph TD
    mainEditor["mainEditor\n(QWidget)"]
    tabSplitter["tabSplitter\n(QWidget)"]
    tabSplitter2["tabSplitter (secondTab)\n(optional, recursive)"]
    tab["tab\n(QTabWidget)"]
    tab2["tab\n(QTabWidget)"]
    editorWidget1["editorWidget"]
    editorWidget2["editorWidget"]
    editorWidget3["editorWidget"]
    toolbar["Toolbar row\n(btnGoUp, view buttons, stats, fullscreen)"]

    mainEditor --> tabSplitter
    mainEditor --> toolbar
    tabSplitter --> tab
    tabSplitter --> tabSplitter2
    tabSplitter2 --> tab2
    tab --> editorWidget1
    tab --> editorWidget2
    tab2 --> editorWidget3
```

Sources: [manuskript/ui/editors/mainEditor.py:26-64](), [manuskript/ui/editors/tabSplitter.py:17-36](), [manuskript/ui/editors/editorWidget.py:15-60](), [manuskript/ui/editors/mainEditor_ui.py:12-101]()

---

## `mainEditor`

`mainEditor` is a `QWidget` subclass (mixed with `Ui_mainEditor`) that acts as the root container for the entire writing panel.

### Layout

The widget uses a vertical layout with two regions:

1. **`tabSplitter`** — takes all available vertical space.
2. **Toolbar row** — a fixed-height horizontal bar at the bottom.

**ASCII layout (from source docstring):**

```
+---------------------------| mainEditor |--------------------------------+
|                                                                         |
| +--------| tabSplitter |----------------------------------------------+ |
| |                               +----------| tabSplitter |---------+  | |
| |  +-----| editorWidget |----+  |  +-------| editorWidget |-----+  |  | |
| |  |                         |  |  |                            |  |  | |
| |  +-------------------------+  |  +----------------------------+  |  | |
| +---------------------------------------------------------------------+ |
|                                                                         |
+-------------------------------------------------------------------------+
| ##  ##  ##  ##                toolbar                            ##  ## |
+-------------------------------------------------------------------------+
```

### Toolbar Buttons and Widgets

| Widget | Name | Purpose |
|---|---|---|
| `QPushButton` | `btnGoUp` | Navigate to the parent of the current item (`Alt+Up`) |
| `QPushButton` | `btnRedacFolderText` | Switch folder view to **text scroll** mode |
| `QPushButton` | `btnRedacFolderCork` | Switch folder view to **cork board** mode |
| `QPushButton` | `btnRedacFolderOutline` | Switch folder view to **outline table** mode |
| `QSlider` | `sldCorkSizeFactor` | Resize index cards (50–200, default 100); only visible when cork is active |
| `QLabel` | `lblRedacWC` | Word/character count display |
| `QLabel` | `lblRedacProgress` | Visual progress bar toward goal |
| `QPushButton` | `btnRedacFullscreen` | Open current item in full-screen editor (`F11`) |

`btnRedacFolderText`, `btnRedacFolderCork`, and `btnRedacFolderOutline` are in a `QButtonGroup` so only one can be checked at a time. The folder-related buttons are hidden when the current item is a text item (not a folder); the fullscreen button is visible only for text items. See `updateThingsVisible` [manuskript/ui/editors/mainEditor.py:316-326]().

Sources: [manuskript/ui/editors/mainEditor_ui.py:12-101](), [manuskript/ui/editors/mainEditor.py:66-107](), [manuskript/ui/editors/mainEditor.py:316-400]()

### Tab and Selection Management

`mainEditor` provides the following key methods:

| Method | Description |
|---|---|
| `currentTabWidget()` | Walks the `tabSplitter` chain to find which pane has focus |
| `currentEditor()` | Returns the `editorWidget` in the active tab of the active pane |
| `setCurrentModelIndex(index, newTab, tabWidget)` | Opens an `outlineItem` by its `QModelIndex` |
| `openIndexes(indexes, newTab)` | Opens multiple items, each in a tab |
| `selectionChanged()` | Called when `treeRedacOutline` selection changes |
| `tabChanged()` | Called when the active tab changes; updates toolbar, stats, tree |
| `closeAllTabs()` | Closes all tabs across all splitters |
| `updateTargets()` | Propagates current index to all `tabSplitter`s marked as targets |

When `setCurrentModelIndex` is called without a `tabWidget`, it iterates all `tabSplitter`s and updates any marked as `isTarget`, then always updates the current tabWidget [manuskript/ui/editors/mainEditor.py:214-244]().

Opening a new tab is triggered if:
- The user holds `Ctrl` while clicking an item.
- `newTab=True` is passed explicitly.
- The tab widget has no open tabs yet.

If the exact `QModelIndex` is already open in an existing tab, that tab is activated instead of opening a duplicate [manuskript/ui/editors/mainEditor.py:226-244]().

Sources: [manuskript/ui/editors/mainEditor.py:112-183](), [manuskript/ui/editors/mainEditor.py:189-262]()

### Stats Display

`updateStats()` reads `charCount`, `wordCount`, `goal`, and `goalPercentage` from the current item (or the root if no item is selected). When a word-count goal is set, it renders a progress bar as a `QPixmap` via `drawProgress` and assigns it to `lblRedacProgress`. When `settings.progressChars` is true, the character count is shown inline in `lblRedacWC` [manuskript/ui/editors/mainEditor.py:336-400]().

Sources: [manuskript/ui/editors/mainEditor.py:336-400]()

---

## `tabSplitter`

`tabSplitter` is a `QWidget` that contains a `QSplitter` (`self.splitter`) with one `QTabWidget` (`self.tab`). A second `tabSplitter` instance (`self.secondTab`) can be inserted into the splitter to create a split view.

### Split States

| `splitState` | Orientation |
|---|---|
| `0` | No split (single pane) |
| `1` | Horizontal split (side by side) |
| `2` | Vertical split (top and bottom) |

Clicking `btnSplit` cycles through states: `0 → 1 → 2 → 0`. When a split is created, `addSecondTab()` instantiates a new `tabSplitter` as `self.secondTab` and adds it to `self.splitter` [manuskript/ui/editors/tabSplitter.py:162-199]().

### Focus Tracking

`tabSplitter.focusChanged()` listens to `qApp.focusChanged` and sets `self.focusTab` to `1` or `2` based on which pane gained focus. `mainEditor.currentTabWidget()` uses `focusTab` to find which `QTabWidget` is active [manuskript/ui/editors/mainEditor.py:112-124]().

### Target Mode

`btnTarget` toggles `self.isTarget`. When a target is set, `mainEditor.updateTargets()` will automatically reflect the currently selected index in that pane. This enables a "follow selection" behaviour for split panes [manuskript/ui/editors/tabSplitter.py:148-156]().

### Drag and Drop

`tabSplitter` accepts `application/xml` mime data (the format used by `outlineModel`). Dropping an item decodes it and calls `mainEditor.setCurrentModelIndex` to open it in that pane [manuskript/ui/editors/tabSplitter.py:86-95]().

**Diagram: `tabSplitter` split mechanism**

```mermaid
stateDiagram-v2
    [*] --> NoSplit : "init (splitState=0)"
    NoSplit --> HorizontalSplit : "split() → splitState=1"
    HorizontalSplit --> VerticalSplit : "split() → splitState=2"
    VerticalSplit --> NoSplit : "split() → closeSplit()"
```

Sources: [manuskript/ui/editors/tabSplitter.py:17-274]()

---

## `editorWidget`

`editorWidget` is a `QWidget` responsible for displaying **one** `outlineItem`. It contains a `QStackedWidget` (`self.stack`) that shows exactly one view at a time, selected based on the item type and the current folder view mode.

### The Four View Modes

`setView()` [manuskript/ui/editors/editorWidget.py:156-298]() inspects the current item and sets `self.stack.currentIndex()` accordingly:

| Stack Index | Mode | Trigger Condition | Widget Used |
|---|---|---|---|
| `0` | **Single text** | Item is a text leaf | `self.txtRedacText` (`MDEditView`) |
| `1` | **Folder text scroll** | Item is folder, `folderView == "text"` | Scroll area with `MDEditView` per child |
| `2` | **Cork board** | Item is folder, `folderView == "cork"` | `self.corkView` (`corkView`) |
| `3` | **Outline table** | Item is folder, `folderView == "outline"` | `self.outlineView` (outline view) |

**Diagram: `editorWidget.setView()` decision logic**

```mermaid
flowchart TD
    A["setView() called"]
    B{"item.isFolder()?"}
    C{"folderView == 'text'?"}
    D{"folderView == 'cork'?"}
    E["stack.setCurrentIndex(1)\nBuild MDEditView scroll list\n(folder text mode)"]
    F["stack.setCurrentIndex(2)\ncorkView.setRootIndex(currentIndex)"]
    G["stack.setCurrentIndex(3)\noutlineView.setRootIndex(currentIndex)"]
    H["stack.setCurrentIndex(0)\ntxtRedacText.setCurrentModelIndex(currentIndex)\n(single text mode)"]

    A --> B
    B -->|"Yes"| C
    C -->|"Yes"| E
    C -->|"No"| D
    D -->|"Yes"| F
    D -->|"No"| G
    B -->|"No (isText)"| H
```

Sources: [manuskript/ui/editors/editorWidget.py:156-298]()

### Folder Text Scroll Mode (stack index 1)

When a folder is viewed in text mode, `setView()` builds a new `QWidget` with a `QVBoxLayout`, then recursively adds `MDEditView` widgets for each descendant text item, separated by horizontal lines. Subfolder titles are added as non-editable `MDEditView` HTML headers. The resulting widget is set as the content of `self.scroll` (a `QScrollArea`) [manuskript/ui/editors/editorWidget.py:240-260]().

### Cork Board Mode (stack index 2)

`self.corkView` is a `corkView` (a `QListView` subclass). `setRootIndex` is called with the folder's index, causing it to display one card per child item. Selection in the cork view is connected to `mainWindow().redacMetadata.selectionChanged` and `mainEditor.updateTargets` [manuskript/ui/editors/editorWidget.py:262-271]().

### Outline Table Mode (stack index 3)

`self.outlineView` receives the character, label, and status models in addition to the outline model. Selection is similarly wired to `redacMetadata` and `mainEditor.updateTargets` [manuskript/ui/editors/editorWidget.py:273-286]().

### Index Tracking and Model Responsiveness

`editorWidget` stores:
- `self.currentIndex` — the `QModelIndex` currently displayed.
- `self.currentID` — the persistent string ID of the item (stable across drag-and-drop moves).

`modelDataChanged` [manuskript/ui/editors/editorWidget.py:346-354]() updates the tab title and status bar when the model data changes. `rowsAboutToBeRemoved` [manuskript/ui/editors/editorWidget.py:356-379]() handles deletion by walking up the item hierarchy to check if the displayed item is about to be removed, then calling `updateIndexFromID` to redirect the view.

`updateIndexFromID` [manuskript/ui/editors/editorWidget.py:314-344]() uses the stored `currentID` to re-resolve the `QModelIndex` after drag-and-drop operations that invalidate cached indices.

### Scrollbar Reparenting

To allow the text editor's scrollbar to appear outside the content margins, `editorWidget` reparents `txtRedacText.verticalScrollBar()` to itself and manually repositions it in `resizeEvent` [manuskript/ui/editors/editorWidget.py:73-93]().

### Spellcheck and Dictionary

`editorWidget` exposes `toggleSpellcheck(v)` and `setDict(dct)`, which emit signals (`toggledSpellcheck`, `dictChanged`) connected to `txtRedacText` and any additional `MDEditView` instances created in folder text scroll mode [manuskript/ui/editors/editorWidget.py:391-397]().

Sources: [manuskript/ui/editors/editorWidget.py:15-489]()

---

## `metadataView` Integration

`metadataView` (`manuskript/ui/views/metadataView.py`) is a separate dock panel (not inside `mainEditor`) that shows the metadata of whichever item is selected in `corkView` or `outlineView`. Both views' `selectionChanged` and `clicked` signals are connected to `mainWindow().redacMetadata.selectionChanged`. `metadataView` provides:

- One-line summary (`txtSummarySentence`)
- Full summary (`txtSummaryFull`)
- Notes (`txtNotes`)
- Revisions panel (`revisions`)
- Properties subwidget (`properties`) — label, status, POV, etc.

Sources: [manuskript/ui/views/metadataView.py:1-131](), [manuskript/ui/editors/editorWidget.py:267-285]()

---

## Data Flow: Selection → Editor Update

**Diagram: Selection signal flow between tree, `mainEditor`, and `editorWidget`**

```mermaid
sequenceDiagram
    participant tree as "treeRedacOutline"
    participant mE as "mainEditor"
    participant ts as "tabSplitter"
    participant eW as "editorWidget"
    participant mV as "metadataView (redacMetadata)"

    tree->>mE: "selectionChanged()"
    mE->>mE: "setCurrentModelIndex(idx)"
    mE->>ts: "isTarget? → setCurrentModelIndex"
    mE->>eW: "editorWidget.setCurrentModelIndex(idx)"
    eW->>eW: "setView() → stack.setCurrentIndex(n)"
    eW->>mE: "updateStatusBar() → tabChanged()"
    mE->>mE: "updateStats(), updateThingsVisible()"
    eW-->>mV: "corkView/outlineView selection → selectionChanged()"
```

Sources: [manuskript/ui/editors/mainEditor.py:189-254](), [manuskript/ui/editors/editorWidget.py:302-312](), [manuskript/ui/editors/editorWidget.py:381-389]()

---

## Fullscreen Launch

When `btnRedacFullscreen` is clicked, `showFullScreen()` [manuskript/ui/editors/mainEditor.py:427-437]() retrieves the current item's index from `currentEditor()` and instantiates a `fullScreenEditor`, passing the index and the screen number. When the `fullScreenEditor` emits `exited`, `clearFullScreen()` sets `self._fullScreen = None`. Only one fullscreen instance is allowed at a time. See [Full Screen Editor](#5.2) for details on the fullscreen widget.

Sources: [manuskript/ui/editors/mainEditor.py:427-437]()

---

## Cork View Size Factor

`sldCorkSizeFactor` (range 50–200, default 100) controls card size across **all** open `editorWidget`s. `setCorkSizeFactor(val)` [manuskript/ui/editors/mainEditor.py:410-413]() iterates `allAllTabs()` and calls `w.setCorkSizeFactor(val)` on each, which delegates to `corkView.itemDelegate().setCorkSizeFactor(v)` and triggers a redraw. The value is also persisted to `settings.corkSizeFactor`.

Sources: [manuskript/ui/editors/mainEditor.py:410-413](), [manuskript/ui/editors/editorWidget.py:110-125]()

---

## Tab Title Ellision

Tab titles are truncated to `_maxTabTitleLength = 24` characters by `ellidedTitle()` [manuskript/ui/editors/editorWidget.py:150-154](). The full title is set as the tab's tooltip. `updateTabTitle()` [manuskript/ui/editors/editorWidget.py:127-148]() is called whenever model data changes or a new index is set.

Sources: [manuskript/ui/editors/editorWidget.py:127-154]()

---

## Menu Action Delegation

`mainEditor` implements `copy()`, `cut()`, `paste()`, `rename()`, `duplicate()`, `delete()`, `moveUp()`, `moveDown()`, `splitDialog()`, `splitCursor()`, and `merge()`. Each method delegates to `currentEditor()`, which in turn calls the same method on `getCurrentItemView()` — either `txtRedacText`, `corkView`, or `outlineView` [manuskript/ui/editors/mainEditor.py:268-311](), [manuskript/ui/editors/editorWidget.py:403-488]().

Sources: [manuskript/ui/editors/mainEditor.py:268-311](), [manuskript/ui/editors/editorWidget.py:403-488]()

---

# Page: Full Screen Editor

# Full Screen Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/functions/__init__.py
- manuskript/logging.py
- manuskript/ui/collapsibleGroupBox.py
- manuskript/ui/editors/fullScreenEditor.py
- manuskript/ui/editors/themes.py
- manuskript/ui/views/webView.py

</details>



This page covers the `fullScreenEditor` widget and its supporting components: the theme system (`themes.py`), the custom panel and scroll bar classes, and the navigation and status display logic. For details on the underlying text editor that `fullScreenEditor` wraps, see [Text Editing and Markdown Highlighting](#5.3). For the main editor container that launches the full screen view, see [Main Editor](#5.1).

---

## Overview

`fullScreenEditor` ([manuskript/ui/editors/fullScreenEditor.py:25-482]()) is a `QWidget` subclass that covers the entire screen and provides a distraction-free writing environment. It wraps an `MDEditView` instance, applies a visual theme from a `.theme` ini file, and surrounds the editing area with auto-hiding panels for navigation, status, and theme selection.

The widget is instantiated with a model index pointing to a specific `outlineItem` and optionally a target screen number. It signals `exited` when the user closes it.

---

## Widget Composition

**Full Screen Editor — Widget Hierarchy**

```mermaid
graph TD
    FSE["fullScreenEditor\n(QWidget)"]
    FSE --> ed["editor\n(MDEditView)"]
    FSE --> sb["scrollBar\n(myScrollBar)"]
    FSE --> top["topPanel\n(myPanel, horizontal)"]
    FSE --> bot["bottomPanel\n(myPanel, horizontal)"]
    FSE --> left["leftPanel\n(myPanel, vertical)"]

    top --> btnSpell["btnSpellCheck\n(QPushButton, optional)"]
    top --> btnPrev["btnPrevious\n(QPushButton)"]
    top --> btnNext["btnNext\n(QPushButton)"]
    top --> btnNew["btnNew\n(QPushButton)"]
    top --> wPath["wPath\n(myPath)"]
    top --> btnClose["btnClose\n(QPushButton)"]

    bot --> lstThemes["lstThemes\n(QComboBox)"]
    bot --> lblWC["lblWC\n(QLabel)"]
    bot --> lblProgress["lblProgress\n(QLabel, pixmap)"]
    bot --> lblClock["lblClock\n(myClockLabel)"]

    left --> locker["locker\n(locker widget)"]
```

Sources: [manuskript/ui/editors/fullScreenEditor.py:28-180]()

---

## Initialization Sequence

**fullScreenEditor.__init__ — Initialization Flow**

```mermaid
sequenceDiagram
    participant caller as "Caller (mainEditor)"
    participant fse as "fullScreenEditor"
    participant themes as "themes.py"
    participant mdev as "MDEditView"

    caller->>fse: "__init__(index, screenNumber)"
    fse->>themes: "findThemePath(settings.fullScreenTheme)"
    themes-->>fse: "theme file path"
    fse->>themes: "loadThemeDatas(theme_path)"
    themes-->>fse: "_themeDatas dict"
    fse->>mdev: "MDEditView(index, spellcheck, highlighting, dict)"
    mdev-->>fse: "editor"
    fse->>fse: "Build topPanel, bottomPanel, leftPanel"
    fse->>fse: "Populate lstThemes from resources/themes/*.theme"
    fse->>fse: "updateTopBar() + updateStatusBar()"
    fse->>fse: "showFullScreen()"
    fse->>fse: "updateTheme() via resizeEvent"
```

Sources: [manuskript/ui/editors/fullScreenEditor.py:28-181](), [manuskript/ui/editors/themes.py:17-51](), [manuskript/ui/editors/themes.py:137-142]()

---

## Theme System

Themes are stored as `.ini`-format files with the `.theme` extension under `resources/themes/`. The functions in `themes.py` load, parse, and apply them.

### Theme File Keys

| Section | Key | Type | Default | Description |
|---|---|---|---|---|
| `Background` | `Color` | string | `#000000` | Window background fill color |
| `Background` | `ImageFile` | string | `""` | Optional background image filename |
| `Background` | `Type` | int | `0` | Image display mode: 0=none, 1=tiled, 3=stretched, 4=scaled, 5=zoomed |
| `Foreground` | `Color` | string | `#ffffff` | Text column background color |
| `Foreground` | `Opacity` | int | `50` | Text column background opacity (0–100) |
| `Foreground` | `Margin` | int | `40` | Margin around text column in pixels |
| `Foreground` | `Padding` | int | `10` | Padding inside text column |
| `Foreground` | `Position` | int | `1` | Column alignment: 0=left, 1=center, 2=right, 3=stretched |
| `Foreground` | `Rounding` | int | `5` | Corner rounding radius of text column |
| `Foreground` | `Width` | int | `700` | Maximum width of text column in pixels |
| `Text` | `Color` | string | `#ffffff` | Text color |
| `Text` | `Font` | string | app font | Font descriptor string |
| `Text` | `Misspelled` | string | `#ff0000` | Spell-check underline color |
| `Spacings` | `Alignment` | int | `0` | 0=left, 1=center, 2=right, 3=justify |
| `Spacings` | `IndentFirstLine` | bool | `False` | First-line indent toggle |
| `Spacings` | `LineSpacing` | int | `100` | Line height as percentage |
| `Spacings` | `ParagraphAbove` | int | `0` | Space above paragraphs (px) |
| `Spacings` | `ParagraphBelow` | int | `0` | Space below paragraphs (px) |
| `Spacings` | `TabWidth` | int | `48` | Tab stop width (px) |

Sources: [manuskript/ui/editors/themes.py:17-51]()

### Theme Loading and Rendering Pipeline

**Theme Application — Function Call Chain**

```mermaid
flowchart LR
    fse["fullScreenEditor\n.updateTheme()"]
    fse --> genTheme["generateTheme(\n  themeDatas, rect\n)\n→ QPixmap background"]
    fse --> setEdDatas["setThemeEditorDatas(\n  editor, themeDatas,\n  background, rect\n)"]
    genTheme --> textRect["themeTextRect(\n  themeDatas, screenRect\n)\n→ QRect"]
    setEdDatas --> edGeom["themeEditorGeometry(\n  themeDatas, textRect\n)\n→ x, y, w, h"]
    setEdDatas --> blockFmt["getThemeBlockFormat(\n  themeDatas\n)\n→ QTextBlockFormat"]
    setEdDatas --> stylesheet["editor.setStyleSheet()\ncolor, font, selection"]
```

Sources: [manuskript/ui/editors/fullScreenEditor.py:203-278](), [manuskript/ui/editors/themes.py:145-271]()

`generateTheme()` produces a full-resolution `QPixmap` containing the window background and the rounded text column rectangle. `setThemeEditorDatas()` then positions the `MDEditView` inside that column, sets the stylesheet for text color and font, and updates the `MarkdownHighlighter`'s color scheme.

The background pixmap is stored in `self._background` and is painted directly in `paintEvent()` ([manuskript/ui/editors/fullScreenEditor.py:280-285]()).

### Theme Discovery

`findThemePath(themeName)` searches both the application directory and the user writable data directory under `resources/themes/` for a file named `{themeName}.theme`. If not found, it falls back to the first `.theme` file discovered. Both locations are checked via `allPaths()` from `manuskript/functions/__init__.py`.

The bottom panel's `lstThemes` combo box is populated at construction time by scanning all `resources/themes/` directories and reading the `Name` key from each file. The internal data on each combo item is the base name without extension (which is what `settings.fullScreenTheme` stores).

Sources: [manuskript/ui/editors/themes.py:137-142](), [manuskript/ui/editors/fullScreenEditor.py:119-131]()

---

## Auto-Hiding Panels

All four overlay elements — `topPanel`, `bottomPanel`, `leftPanel`, and `scrollBar` — are auto-hidden when the cursor is not over them.

### Hide/Show Mechanism

Widgets are not made invisible. Instead, `hideWidget()` moves them to `geometry().bottomRight() + QPoint(1,1)`, placing them one pixel outside the screen bounds. `showWidget()` restores them to the position stored in `self._geometries`.

```
hideWidget(w)  →  w.move(bottomRight + QPoint(1,1))
showWidget(w)  →  w.move(_geometries[w].topLeft())
```

`_geometries` is a dict mapping each widget to its intended `QRect`. It is populated lazily on first `hideWidget()` call and cleared on each `updateTheme()` call.

`mouseMoveEvent()` iterates over all four widgets and shows or hides each based on whether the cursor is inside its stored geometry. When the cursor enters the `MDEditView` (detected via `eventFilter()` on `QEvent.Enter`), all panels are hidden.

Each `myPanel` has an `_autoHide` boolean. Setting it to `False` (via the right-click context menu or `setAutoHide()`) causes `hideWidget()` to skip that panel. The variable name in `settings.fullscreenSettings` is configured via `setAutoHideVariable()`.

Sources: [manuskript/ui/editors/fullScreenEditor.py:305-336]()

---

## Panel Configuration

`myPanel` ([manuskript/ui/editors/fullScreenEditor.py:533-615]()) is a `QWidget` with a `QHBoxLayout` or `QVBoxLayout` and a translucent background. It provides a right-click context menu allowing the user to toggle auto-hide and individual sub-widgets on or off.

### Settings Storage

Panel configuration is persisted in `settings.fullscreenSettings`, a dict keyed by string identifiers. Each `myPanel` has two registration methods:

| Method | Purpose |
|---|---|
| `addWidgetSetting(label, config_name, widgets)` | Registers a toggleable group of widgets; visibility is synced to `settings.fullscreenSettings[config_name]` |
| `addSetting(label, config_name, default)` | Registers a boolean setting with no associated widget (e.g. `title-show-full-path`) |
| `setSettingCallback(config_name, callback)` | Registers a callback called when the setting changes |

### Registered Settings

| Panel | Config Key | Widgets Controlled |
|---|---|---|
| `topPanel` | `top-spellcheck` | `btnSpellCheck` |
| `topPanel` | `top-navigation` | `btnPrevious`, `btnNext` |
| `topPanel` | `top-new-doc` | `btnNew` |
| `topPanel` | `top-title` | `wPath` |
| `topPanel` | `title-show-full-path` | (callback: `updateTopBar`) |
| `topPanel` | `autohide-top` | auto-hide toggle |
| `bottomPanel` | `bottom-theme` | `lstThemes`, `themeLabel` |
| `bottomPanel` | `bottom-wc` | `lblWC` |
| `bottomPanel` | `bottom-progress` | `lblProgress` |
| `bottomPanel` | `progress-auto-show` | (programmatic show/hide) |
| `bottomPanel` | `bottom-clock` | `lblClock` |
| `bottomPanel` | `clock-show-seconds` | (used by `myClockLabel`) |
| `bottomPanel` | `autohide-bottom` | auto-hide toggle |
| `leftPanel` | `autohide-left` | auto-hide toggle |

Sources: [manuskript/ui/editors/fullScreenEditor.py:151-167]()

---

## Status Bar

`updateStatusBar()` ([manuskript/ui/editors/fullScreenEditor.py:353-386]()) reads `Outline.wordCount`, `Outline.goal`, and `Outline.goalPercentage` from the current `outlineItem`.

- `lblWC` displays `"{wc} words / {goal}"` if a goal is set, or `"{wc} words"` otherwise.
- `lblProgress` is a `QLabel` that displays a `QPixmap` rendered by `drawProgress()` from `manuskript/functions/__init__.py`. It is automatically shown or hidden depending on whether a goal exists, if `progress-auto-show` is enabled.
- The `locker` widget's target word count is kept synchronized: when a goal is set and the item has existing words, `locker.spnWordTarget` is set to `goal - wc`.

`dataChanged()` ([manuskript/ui/editors/fullScreenEditor.py:338-343]()) is connected to the model's `dataChanged` signal and calls `updateStatusBar()` when the current item's row is affected.

Sources: [manuskript/ui/editors/fullScreenEditor.py:353-386]()

---

## Navigation Between Items

`fullScreenEditor` can navigate through `outlineItem` siblings in the document tree using the previous/next buttons or keyboard shortcuts.

### Navigation Methods

| Method | Description |
|---|---|
| `switchPreviousItem()` | Calls `previousTextItem()` and switches to that item |
| `switchNextItem()` | Calls `nextTextItem()` and switches to that item |
| `switchToItem(item)` | Finds `firstTextItem(item)` and switches to it |
| `createNewText()` | Inserts a new `outlineItem` after the current item and switches to it |

### Tree Traversal Helpers

**Navigation Tree Traversal — Function Relationships**

```mermaid
flowchart TD
    switchPrev["switchPreviousItem()"]
    switchNext["switchNextItem()"]
    prevText["previousTextItem(item)"]
    nextText["nextTextItem(item)"]
    prevModel["previousModelItem(item)"]
    nextModel["nextModelItem(item)"]
    lastText["lastTextItem(item)"]
    firstText["firstTextItem(item)"]

    switchPrev --> prevText
    switchNext --> nextText
    prevText --> prevModel
    prevText --> lastText
    nextText --> nextModel
    nextText --> firstText
    lastText --> lastText
    firstText --> firstText
```

- `previousModelItem()` / `nextModelItem()` walk the flat tree: they move to the previous/next sibling, and bubble up to the parent if at the boundary. They return `None` at the root.
- `firstTextItem()` / `lastTextItem()` recurse into a subtree to find the first or last leaf with `isText() == True`.
- `nextTextItem()` handles folders by descending into their first child before looking sideways.

Navigation is also available via keyboard: `Alt+Left` / `Alt+PageUp` = previous; `Alt+Right` / `Alt+PageDown` = next. `Escape` or `F11` exits the full-screen view (unless the `locker` has locked it).

Sources: [manuskript/ui/editors/fullScreenEditor.py:394-482]()

---

## Path Bar (`myPath`)

`myPath` ([manuskript/ui/editors/fullScreenEditor.py:618-676]()) is a `QWidget` that renders the breadcrumb path to the current item as a row of `QPushButton`s separated by `>` labels.

- `setItem(item)` rebuilds the button row by calling `getItemPath()`, which collects the full ancestor chain from root to current item.
- If `title-show-full-path` is `False`, folder items in the path are hidden and only the leaf item appears.
- Each button triggers `popupPath(item)`, which displays a `QMenu` listing all siblings of that ancestor. Siblings with no text descendants are disabled. Selecting a sibling calls `switchToItem()`.

Sources: [manuskript/ui/editors/fullScreenEditor.py:618-676]()

---

## Scroll Bar (`myScrollBar`)

`myScrollBar` ([manuskript/ui/editors/fullScreenEditor.py:485-530]()) is a `QScrollBar` subclass that:

- Auto-hides after 500 ms of inactivity using a single-shot `QTimer`.
- Becomes visible momentarily when its value changes, by calling `parent().showWidget(self)`.
- Paints only the slider handle, filled with the theme's foreground color, against the background pixmap region.
- If `settings.textEditor["alwaysCenter"]` is `True`, `rangeHasChanged()` extends the scrollbar's maximum by the viewport height so that the cursor can be vertically centered on screen.

Sources: [manuskript/ui/editors/fullScreenEditor.py:485-530]()

---

## Clock (`myClockLabel`)

`myClockLabel` ([manuskript/ui/editors/fullScreenEditor.py:679-699]()) is a `QLabel` that refreshes every second via a `QTimer`. The format is `hh:mm:ss` if `settings.fullscreenSettings["clock-show-seconds"]` is `True`, otherwise `hh:mm`.

Sources: [manuskript/ui/editors/fullScreenEditor.py:679-699]()

---

## Locking

The `locker` widget (from `manuskript/ui/editors/locker.py`) is placed in the left panel. When locked, `setLocked(True)` hides `btnClose`, and the `Escape`/`F11` key handler is also disabled, preventing the user from exiting until the lock condition (typically a word count target) is met.

Sources: [manuskript/ui/editors/fullScreenEditor.py:107-110](), [manuskript/ui/editors/fullScreenEditor.py:192-194](), [manuskript/ui/editors/fullScreenEditor.py:291-293]()

---

## Exit Behavior

`leaveFullscreen()` calls `__exit__()`, which:
1. Calls `showNormal()` to restore window state.
2. Emits the `exited` signal so the caller (e.g. `mainEditor`) can clean up.
3. Calls `close()`, which triggers Qt's `WA_DeleteOnClose` attribute to destroy the widget.

Sources: [manuskript/ui/editors/fullScreenEditor.py:183-190]()

---

# Page: Text Editing and Markdown Highlighting

# Text Editing and Markdown Highlighting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/ui/highlighters/MMDHighlighter.py
- manuskript/ui/highlighters/__init__.py
- manuskript/ui/highlighters/basicHighlighter.py
- manuskript/ui/highlighters/markdownEnums.py
- manuskript/ui/highlighters/markdownHighlighter.py
- manuskript/ui/highlighters/markdownTokenizer.py
- manuskript/ui/views/MDEditCompleter.py
- manuskript/ui/views/MDEditView.py
- manuskript/ui/views/textEditView.py

</details>



This page covers the text editing widget layer and its syntax highlighting pipeline: the `textEditView` base class, the `MDEditView` Markdown editor, the `BasicHighlighter` and `MarkdownHighlighter` classes, the `MarkdownTokenizer`, and the `MDEditCompleter` reference-insertion widget. For the full-screen editor that wraps `MDEditView` in a themed environment, see [Full Screen Editor](#5.2). For the spell checker backends that `textEditView` integrates, see [Spellchecking](#9).

---

## Class Hierarchy

**Class Hierarchy Diagram**

```mermaid
classDiagram
    class QTextEdit
    class textEditView {
        +_index: QPersistentModelIndex
        +_model: outlineModel
        +_column: Outline
        +highlighter: BasicHighlighter
        +spellcheck: bool
        +updateTimer: QTimer
        +setCurrentModelIndex(index)
        +updateText()
        +submit()
        +loadFontSettings()
        +setDict(d)
        +toggleSpellcheck(v)
    }
    class MDEditView {
        +_textFormat: str
        +_highlighterClass: MarkdownHighlighter
        +clickRects: list
        +handleCarriageReturn()
        +insertFormattingMarkup(markup)
        +getClickRects()
        +centerCursor()
    }
    class MDEditCompleter {
        +completer: completer
        +refRects: list
        +setCompleter(completer)
        +popupCompleter()
        +getRefRects()
    }
    QTextEdit <|-- textEditView
    textEditView <|-- MDEditView
    MDEditView <|-- MDEditCompleter
```

Sources: [manuskript/ui/views/textEditView.py:26-753](), [manuskript/ui/views/MDEditView.py:20-578](), [manuskript/ui/views/MDEditCompleter.py:14-167]()

**Highlighter Class Hierarchy Diagram**

```mermaid
classDiagram
    class QSyntaxHighlighter
    class BasicHighlighter {
        +_defaultBlockFormat: QTextBlockFormat
        +_defaultCharFormat: QTextCharFormat
        +spellingErrorColor: QColor
        +updateColorScheme()
        +highlightBlock(text)
        +doHighlightBlock(text)
        +highlightBlockBefore(text)
        +highlightBlockAfter(text)
    }
    class MMDHighlighter {
        +MARKDOWN_REGEX: dict
        +doHighlightBlock(text)
    }
    class MarkdownHighlighter {
        +tokenizer: MarkdownTokenizer
        +theme: dict
        +doHighlightBlock(text)
        +applyFormattingForToken(token, text)
        +formatsFromTheme(theme, format, markupFormat)
        +spellCheck(text)
        +unfocusConditions()
    }
    QSyntaxHighlighter <|-- BasicHighlighter
    BasicHighlighter <|-- MMDHighlighter
    BasicHighlighter <|-- MarkdownHighlighter
```

Sources: [manuskript/ui/highlighters/basicHighlighter.py:18-194](), [manuskript/ui/highlighters/markdownHighlighter.py:33-731](), [manuskript/ui/highlighters/MMDHighlighter.py:11-124]()

---

## `textEditView` — Base Editor Widget

`textEditView` ([manuskript/ui/views/textEditView.py:26-753]()) is a `QTextEdit` subclass that adds model binding, debounced submission, spell-check integration, and configurable typography. Nearly every editable text field in Manuskript (titles, summaries, notes, scene text) is either an instance of this class or a subclass.

### Constructor Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `index` | `QModelIndex` | Pre-selects a model index on construction |
| `html` | `str` | Renders static read-only HTML content |
| `spellcheck` | `bool` | Overrides `settings.spellcheck`; defaults to that setting |
| `highlighting` | `bool` | Whether to attach a `BasicHighlighter` |
| `dict` | `str` | Spellcheck dictionary language code |
| `autoResize` | `bool` | Makes the widget grow to fit its content |

Sources: [manuskript/ui/views/textEditView.py:28-90]()

### Model Binding

The `textEditView` can track a single `QModelIndex` or a list of them.

**Model Binding Flow**

```mermaid
sequenceDiagram
    participant caller as "Caller"
    participant tev as "textEditView"
    participant model as "outlineModel"
    participant timer as "updateTimer (QTimer)"

    caller->>tev: "setCurrentModelIndex(index)"
    tev->>tev: "setModel(index.model())"
    tev->>tev: "setupEditorForIndex()"
    tev->>tev: "loadFontSettings()"
    tev->>tev: "updateText()"

    model-->>tev: "dataChanged signal"
    tev->>tev: "update(topLeft, bottomRight)"
    tev->>tev: "updateText()"

    tev->>tev: "user types"
    tev->>timer: "contentsChanged → start()"
    timer-->>tev: "timeout (500ms)"
    tev->>tev: "submit()"
    tev->>model: "setData(index, text)"
```

Sources: [manuskript/ui/views/textEditView.py:99-169](), [manuskript/ui/views/textEditView.py:254-359]()

Key methods:

- **`setCurrentModelIndex(index)`** [manuskript/ui/views/textEditView.py:117-138]() — stores a `QPersistentModelIndex`, calls `setupEditorForIndex`, `loadFontSettings`, and `updateText`. Disables the widget if the index is invalid.
- **`updateText()`** [manuskript/ui/views/textEditView.py:302-337]() — pulls data from the model into the document. Disconnects/reconnects the `contentsChanged` signal around the update to prevent feedback loops. Uses a `QMutex` for thread safety.
- **`submit()`** [manuskript/ui/views/textEditView.py:339-359]() — pushes the current document text back to the model via `setData`. Only fires if the text has actually changed. Also called on focus-out and after each space key press.
- **`toIdealText()`** [manuskript/ui/views/textEditView.py:295-300]() — reimplements `toPlainText()` to preserve non-breaking spaces while still converting Qt paragraph/line separators to newlines.

### Debounced Submission

Changes are not submitted immediately. A `QTimer` (`updateTimer`) with a 500ms single-shot interval is reset on every `contentsChanged`. When it fires, `submit()` is called. This prevents flooding the model with updates while the user types.

```
document.contentsChanged → updateTimer.start() → [500ms idle] → submit()
```

Also triggered: `focusOutEvent` and pressing `Space`.

Sources: [manuskript/ui/views/textEditView.py:61-69](), [manuskript/ui/views/textEditView.py:361-369](), [manuskript/ui/views/textEditView.py:729-732]()

### Font and Layout Settings

`loadFontSettings()` [manuskript/ui/views/textEditView.py:178-252]() reads from `settings.textEditor` and configures:

| Setting Key | Applied As |
|-------------|-----------|
| `font` | QTextEdit stylesheet `font-family`, `font-size` |
| `background`, `backgroundTransparent` | Stylesheet `background` |
| `fontColor` | Stylesheet `color` |
| `marginsTB`, `marginsLR` | Stylesheet `margin` |
| `maxWidth` | Stylesheet `max-width` |
| `lineSpacing` | `QTextBlockFormat.ProportionalHeight` |
| `indent`, `tabWidth` | `QTextBlockFormat.setTextIndent` |
| `spacingAbove`, `spacingBelow` | Block format top/bottom margin |
| `textAlignment` | Block format alignment |
| `cursorWidth` | `setCursorWidth` |
| `misspelled` | Highlighter misspelled color |

This method skips configuration when `_fromTheme` is true (i.e., the widget is inside the full-screen editor, which applies its own theme).

Sources: [manuskript/ui/views/textEditView.py:178-252]()

### Spell Check Integration

Spell check is controlled by `spellcheck: bool` and `_dict` (a dictionary handle from `Spellchecker.getDictionary`).

- **`setDict(d)`** [manuskript/ui/views/textEditView.py:398-403]() — changes the active dictionary and triggers `rehighlight`.
- **`toggleSpellcheck(v)`** [manuskript/ui/views/textEditView.py:405-416]() — enables or disables spell checking, verifies a dictionary is available.
- The context menu ([manuskript/ui/views/textEditView.py:505-701]()) uses `_dict.findSuggestions()` to list replacement candidates, and exposes "Add to dictionary" / "Remove from custom dictionary" actions.
- Misspelling rendering is delegated entirely to the active highlighter via `highlightBlockAfter` in `BasicHighlighter`.

Sources: [manuskript/ui/views/textEditView.py:398-416](), [manuskript/ui/views/textEditView.py:505-701]()

### Context Menu Extras

The overridden `createStandardContextMenu()` appends three quick-creation actions for any selected word:

- **New Character** → switches to Characters tab and calls `mdlCharacter.addCharacter(name=text)`
- **New Plot Item** → switches to Plots tab and calls `mdlPlots.addPlot(text)`
- **New World Item** → switches to World tab and calls `mdlWorld.addItem(title=text)`

Sources: [manuskript/ui/views/textEditView.py:510-568]()

---

## `MDEditView` — Markdown Editor

`MDEditView` ([manuskript/ui/views/MDEditView.py:20-578]()) extends `textEditView` with:

- Always-on `MarkdownHighlighter` (`_highlighterClass = MarkdownHighlighter`)
- `_textFormat = "md"`
- Smart return handling for lists, blockquotes, and code fences
- Markdown formatting shortcuts
- Clickable link detection

### Smart Return — `handleCarriageReturn()`

[manuskript/ui/views/MDEditView.py:91-165]()

On `Enter` (without modifiers), the method checks the current block's `userState` (set by the tokenizer) and auto-inserts the appropriate prefix for the next line:

| Block State | Behavior |
|-------------|---------|
| `MarkdownStateNumberedList` | Increments list number or letter |
| `MarkdownStateBulletPointList` | Repeats bullet prefix (`- `, `* `, `+ `) |
| `MarkdownStateBlockquote` | Repeats `> ` prefix |
| `MarkdownStateInGithubCodeFence` / `MarkdownStateInPandocCodeFence` | Closes the fence and moves cursor inside |
| Empty list item | Ends the list, reverts to plain paragraph |
| Other | Copies prior indentation |

`Shift+Enter` inserts a Markdown hard line break (`  \n`). `Ctrl+Enter` inserts a literal newline without smart behaviour.

Sources: [manuskript/ui/views/MDEditView.py:58-165]()

### Formatting Methods

All formatting methods insert Markdown markup around the current selection or cursor position:

| Method | Markup |
|--------|--------|
| `bold()` | `**text**` |
| `italic()` | `*text*` |
| `strike()` | `~~text~~` |
| `verbatim()` | `` `text` `` |
| `superscript()` | `^text^` |
| `subscript()` | `~text~` |
| `blockquote()` | `> ` at line start |
| `orderedList()` | ` 1. ` at line start |
| `unorderedList()` | `  - ` at line start |
| `comment()` | `<!-- text -->` |
| `titleATX(level)` | `##` prefix |
| `titleSetext(level)` | Underline with `=` or `-` |

`insertFormattingMarkup(markup)` [manuskript/ui/views/MDEditView.py:305-333]() wraps a selection or inserts two copies of the markup and positions the cursor between them.

`clearFormat()` / `clearedFormat(text)` [manuskript/ui/views/MDEditView.py:335-367]() strip all Markdown syntax from the selected text using a series of regex substitutions.

Sources: [manuskript/ui/views/MDEditView.py:223-367]()

### Typewriter Scrolling

`centerCursor()` [manuskript/ui/views/MDEditView.py:199-207]() keeps the cursor vertically centered in the viewport. It is called on every `cursorPositionChanged` signal and when `alwaysCenter` is set in `settings.textEditor`. The scroll bar range is extended by the viewport height to allow centering even near the end of the document.

Sources: [manuskript/ui/views/MDEditView.py:184-217]()

### Clickable Links and Images

`getClickRects()` [manuskript/ui/views/MDEditView.py:464-508]() parses the full document text using three pre-compiled regexes:

| Regex | Matches |
|-------|---------|
| `imageRegex` | `!alt` |
| `automaticLinkRegex` | `<url>` or `<email>` |
| `inlineLinkRegex` | `text` |

For each match, it computes the bounding `QRect` of the text span using `cursorRect`. Multi-line matches are split into per-line rects. Results are stored in `clickRects`.

On hover, the cursor changes to `PointingHandCursor` and a tooltip shows the link text. `Ctrl+Click` opens the URL via `F.openURL`.

`ImageTooltip` [manuskript/ui/views/MDEditView.py:592-715]() is a standalone class that caches image data keyed by URL (using `QNetworkAccessManager`) and renders them inline in a tooltip as base64-encoded PNG data URIs.

Sources: [manuskript/ui/views/MDEditView.py:456-559](), [manuskript/ui/views/MDEditView.py:592-715]()

---

## Highlighting Pipeline

**Highlighting Data Flow**

```mermaid
flowchart TD
    textEditView["textEditView\n(sets up highlighter)"]
    doc["QTextDocument"]
    BH["BasicHighlighter\nhighlightBlock(text)"]
    MH["MarkdownHighlighter\ndoHighlightBlock(text)"]
    MT["MarkdownTokenizer\ntokenize(text, states)"]
    tokens["Token list\n(position, length, type)"]
    theme["theme dict\n(per token type)"]
    fmt["QTextCharFormat / QTextBlockFormat"]
    spellcheck["spellCheck(text)"]
    refs["Ref.RegEx\n(reference spans)"]

    textEditView --> doc
    doc -- "block changed" --> BH
    BH -- "highlightBlockBefore" --> fmt
    BH -- "doHighlightBlock" --> MH
    MH --> MT
    MT --> tokens
    tokens --> theme
    theme --> fmt
    MH --> spellcheck
    BH -- "highlightBlockAfter" --> refs
    refs --> fmt
    fmt --> doc
```

Sources: [manuskript/ui/highlighters/basicHighlighter.py:115-193](), [manuskript/ui/highlighters/markdownHighlighter.py:137-242]()

### `BasicHighlighter`

[manuskript/ui/highlighters/basicHighlighter.py:18-194]()

The base `QSyntaxHighlighter`. Its `highlightBlock` method calls three methods in order:

1. **`highlightBlockBefore(text)`** — applies `_defaultBlockFormat` to the block via a `QTextCursor`. This sets line spacing, indentation, and margins as configured by `loadFontSettings`.
2. **`doHighlightBlock(text)`** — virtual; overridden by subclasses.
3. **`highlightBlockAfter(text)`** — applies two passes that run on every highlighter:
   - **Reference spans**: scans for `Ref.RegEx` matches and highlights them with colored backgrounds (text refs = one color, character refs = another, etc., defined in `references.py`).
   - **Spell check**: calls `_dict.checkText(text)` and applies `WaveUnderline` in the appropriate error color for each `Match` returned. Colors are keyed by `locqualityissuetype` in `_errorColors`.

`updateColorScheme()` [manuskript/ui/highlighters/basicHighlighter.py:76-113]() reads from `settings.textEditor` or from `_themeData` when running inside the full-screen editor, and sets `defaultTextColor`, `backgroundColor`, `spellingErrorColor`, and `_defaultCharFormat`.

Sources: [manuskript/ui/highlighters/basicHighlighter.py:115-193]()

### `MarkdownHighlighter`

[manuskript/ui/highlighters/markdownHighlighter.py:33-731]()

`MarkdownHighlighter` inherits from `BasicHighlighter` and overrides `doHighlightBlock`. Its pipeline per block:

1. Apply focus-mode fading (see below).
2. Feed the block text to `MarkdownTokenizer.tokenize(text, lastState, previousState, nextState)`.
3. Set the block state from `tokenizer.getState()`.
4. Apply a monospace format to any leading whitespace.
5. Iterate tokens returned by `tokenizer.getTokens()` and call `applyFormattingForToken(token, text)`.
6. If `backtrackRequested()`, re-highlight the previous block via `highlightBlockAtPosition` (a queued signal).
7. Run spell check.

#### Focus Mode

`unfocusConditions()` [manuskript/ui/highlighters/markdownHighlighter.py:85-135]() returns one of:

| Return | Meaning |
|--------|---------|
| `False` | No unfocusing needed |
| `True` | Entire block is unfocused |
| `(start, end)` | Block is focused only in that char range |

Three focus modes are supported (from `settings.textEditor["focusMode"]`):

- `"paragraph"` — only the paragraph under the cursor is focused.
- `"line"` — only the visual line under the cursor is focused.
- `"sentence"` — only the sentence under the cursor is focused.

Unfocused text has its foreground and background colors made semi-transparent via `transparentFormat(fmt, alpha=75)`.

#### `applyFormattingForToken(token, text)`

[manuskript/ui/highlighters/markdownHighlighter.py:442-499]()

For each token, this method:
1. Fetches the current `QTextCharFormat` at the token's content position and at its markup start.
2. Looks up `self.theme[token.type]` for formatting attributes.
3. Calls `formatsFromTheme(theme, fmt, markupFormat)` to build the final formats.
4. Applies markup format to `[position : position + openingMarkupLength]`.
5. Applies content format to the content span.
6. Applies markup format to the closing markup span.

#### Theme Dictionary

`defaultTheme()` [manuskript/ui/highlighters/markdownHighlighter.py:254-436]() returns a `dict` keyed by `MarkdownTokenType` integer constants. Each value is a dict of formatting attributes:

| Attribute | Type | Effect |
|-----------|------|--------|
| `"color"` | `QColor` | Foreground color |
| `"background"` | `QColor` | Background color |
| `"deltaSize"` | `int` | Font size relative to `_defaultFontSize` |
| `"bold"` | `bool` | Bold weight |
| `"italic"` | `bool` | Italic |
| `"monospace"` | `bool` | Monospace font family |
| `"underline"` | `bool` | Underline |
| `"overline"` | `bool` | Overline |
| `"strike"` | `bool` | Strikethrough |
| `"super"` / `"sub"` | `bool` | Super/subscript alignment |
| `"formatMarkup"` | `bool` | Inherit format for markup spans |
| `"markupColor"` | `QColor` | Markup-specific foreground |
| `"markupBackground"` | `QColor` | Markup-specific background |
| `"markupBold"` | `bool` | Bold markup characters |
| `"markupMonospace"` | `bool` | Monospace markup characters |

Sources: [manuskript/ui/highlighters/markdownHighlighter.py:254-545]()

### `MMDHighlighter`

[manuskript/ui/highlighters/MMDHighlighter.py:11-124]()

A simpler regex-based alternative highlighter that extends `BasicHighlighter`. It uses `MARKDOWN_REGEX` patterns compiled at construction and applies formats directly in `doHighlightBlock`. It is described as "quick-n-dirty" in the source comments and is less accurate than `MarkdownHighlighter` for complex Markdown.

---

## Tokenizer

**Tokenizer State Machine**

```mermaid
flowchart TD
    start["tokenize(text, currentState, previousState, nextState)"]
    codeblock["tokenizeCodeBlock\n(inside fence)"]
    parabreak["setState(MarkdownStateParagraphBreak)"]
    setext2["tokenizeSetextHeadingLine2"]
    codeblock2["tokenizeCodeBlock"]
    multicomment["tokenizeMultilineComment"]
    hrule["tokenizeHorizontalRule"]
    tablediv["tokenizeTableDivider"]
    setext1["tokenizeSetextHeadingLine1"]
    atx["tokenizeAtxHeading"]
    blockquote["tokenizeBlockquote"]
    numlist["tokenizeNumberedList"]
    bullet["tokenizeBulletPointList"]
    inline["tokenizeInline"]
    linebreak["tokenizeLineBreak"]
    para["setState(MarkdownStateParagraph)"]

    start --> codeblock
    start --> parabreak
    start --> setext2
    start --> codeblock2
    start --> multicomment
    start --> hrule
    start --> tablediv
    start --> setext1
    start --> atx
    start --> blockquote
    start --> numlist
    start --> bullet
    bullet --> linebreak
    bullet --> inline
    numlist --> linebreak
    numlist --> inline
    setext1 --> linebreak
    setext1 --> inline
    blockquote --> linebreak
    blockquote --> inline
    start --> para
    para --> linebreak
    para --> inline
```

Sources: [manuskript/ui/highlighters/markdownTokenizer.py:132-192]()

### `HighlightTokenizer` and `MarkdownTokenizer`

[manuskript/ui/highlighters/markdownTokenizer.py:35-73]()

`HighlightTokenizer` is the base class with:

- `tokens: list[Token]` — collected during a `tokenize` call
- `clear()` — resets state before each block
- `addToken(token)` — appends to the list
- `setState(state)` / `getState()` — block state result
- `requestBacktrack()` / `backtrackRequested()` — signals the highlighter to re-process the previous block
- `getTokens()` — sorts and returns tokens by position

`MarkdownTokenizer` ([manuskript/ui/highlighters/markdownTokenizer.py:74-]()) extends it with ~30 pre-compiled `QRegExp` patterns and a `tokenize(text, currentState, previousState, nextState)` method that dispatches to individual `tokenize*` methods.

### `Token` Class

[manuskript/ui/highlighters/markdownTokenizer.py:23-29]()

```
Token:
  type: int                   # MarkdownTokenType constant
  position: int               # Start character in the block
  length: int                 # Total length including markup
  openingMarkupLength: int    # Characters of opening syntax (e.g., "## ")
  closingMarkupLength: int    # Characters of closing syntax (e.g., " ##")
```

### Block States — `MarkdownState`

[manuskript/ui/highlighters/markdownEnums.py:8-34]()

Block states are stored as `QTextBlock.userState()`. Selected values:

| Constant | Value | Meaning |
|----------|-------|---------|
| `MarkdownStateUnknown` | -1 | Not yet processed |
| `MarkdownStateParagraphBreak` | 0 | Blank line |
| `MarkdownStateParagraph` | 2 | Normal text |
| `MarkdownStateAtxHeading1`–`6` | 3–8 | ATX heading |
| `MarkdownStateBlockquote` | 9 | `>` quoted line |
| `MarkdownStateCodeBlock` | 10 | Indented code block |
| `MarkdownStateInGithubCodeFence` | 11 | Inside ` ``` ` block |
| `MarkdownStateInPandocCodeFence` | 12 | Inside `~~~` block |
| `MarkdownStateComment` | 14 | Inside `<!-- -->` |
| `MarkdownStateNumberedList` | 16 | Numbered list item |
| `MarkdownStateBulletPointList` | 17 | Bullet list item |
| `MarkdownStatePipeTableHeader`–`Row` | 22–24 | Table rows |

### Token Types — `MarkdownTokenType`

[manuskript/ui/highlighters/markdownEnums.py:40-93]()

Selected token types (42 total):

| Constant | Value | Example Syntax |
|----------|-------|---------------|
| `TokenAtxHeading1`–`6` | 0–5 | `# Heading` |
| `TokenSetextHeading1Line1` | 6 | Text above `===` |
| `TokenEmphasis` | 10 | `*text*` |
| `TokenStrong` | 11 | `**text**` |
| `TokenStrikethrough` | 12 | `~~text~~` |
| `TokenVerbatim` | 13 | `` `code` `` |
| `TokenInlineLink` | 17 | `text` |
| `TokenImage` | 20 | `!alt` |
| `TokenHtmlComment` | 21 | `<!-- -->` |
| `TokenNumberedList` | 22 | `1. item` |
| `TokenBulletPointList` | 23 | `- item` |
| `TokenCodeBlock` | 27 | Indented or fenced |
| `TokenCMAddition`–`CMHighlight` | 37–41 | CriticMarkup |

---

## `MDEditCompleter` — Reference Autocomplete

[manuskript/ui/views/MDEditCompleter.py:14-167]()

`MDEditCompleter` extends `MDEditView` with inline reference insertion. It is used wherever the editor needs to insert `{C:42:}`, `{P:5:}`, `{T:3:}`, or `{W:7:}` cross-reference tokens (see [References System](#4.4)).

**Completer Flow**

```mermaid
sequenceDiagram
    participant user as "User"
    participant MDEditCompleter
    participant completer as "completer (popup widget)"
    participant Ref as "references.py"

    user->>MDEditCompleter: "Ctrl+Space or right-click → Insert reference"
    MDEditCompleter->>MDEditCompleter: "popupCompleter()"
    MDEditCompleter->>MDEditCompleter: "textUnderCursor(select=True)"
    MDEditCompleter->>completer: "popup(word)"
    completer-->>MDEditCompleter: "activated(txt) signal"
    MDEditCompleter->>MDEditCompleter: "insertCompletion(txt)"

    user->>MDEditCompleter: "hover over ref span"
    MDEditCompleter->>MDEditCompleter: "refUnderCursor(cursor)"
    MDEditCompleter->>Ref: "tooltip(ref)"
    Ref-->>MDEditCompleter: "tooltip string"
    MDEditCompleter->>MDEditCompleter: "showTooltip(...)"

    user->>MDEditCompleter: "click on ref span"
    MDEditCompleter->>Ref: "open(ref)"
```

Key behaviors:

- **`_noFocusMode = True`** — disables focus-mode dimming so the full document stays readable in the regular editor.
- **`getRefRects()`** [manuskript/ui/views/MDEditCompleter.py:145-157]() — scans the document for `Ref.RegEx` matches and computes a bounding `QRect` per reference span, stored in `refRects`.
- **`refUnderCursor(cursor)`** [manuskript/ui/views/MDEditCompleter.py:49-57]() — finds which reference token (if any) is under the cursor by scanning the current block with `Ref.RegExNonCapturing`.
- The keyboard shortcut `Ctrl+Space` triggers `popupCompleter()`. When the completer popup is visible, `Enter`, `Escape`, `Tab`, and `Backtab` are forwarded to the popup rather than the editor.

Sources: [manuskript/ui/views/MDEditCompleter.py:14-167]()

---

## Highlighter Selection

Which highlighter class is used depends on the `_highlighterClass` attribute, set at construction:

| Class | `_highlighterClass` | `_textFormat` | Used In |
|-------|---------------------|---------------|---------|
| `textEditView` | `BasicHighlighter` | `"text"` | Title, summary, notes fields |
| `MDEditView` | `MarkdownHighlighter` | `"md"` | Main scene text editor |
| `MDEditCompleter` | `MarkdownHighlighter` | `"md"` | Scene text with reference autocomplete |

The highlighter is instantiated in `setupEditorForIndex()` ([manuskript/ui/views/textEditView.py:171-176]()) when a model index is assigned, ensuring the highlighter is attached to the correct `QTextDocument`.

Sources: [manuskript/ui/views/textEditView.py:44](), [manuskript/ui/views/MDEditView.py:36](), [manuskript/ui/views/textEditView.py:171-176]()

---

# Page: Views and Delegates

# Views and Delegates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/mainWindow.py
- manuskript/ui/collapsibleDockWidgets.py
- manuskript/ui/collapsibleGroupBox2.py
- manuskript/ui/highlighters/searchResultHighlighters/outlineSearchResultHighlighter.py
- manuskript/ui/mainWindow.py
- manuskript/ui/mainWindow.ui
- manuskript/ui/views/corkDelegate.py
- manuskript/ui/views/outlineDelegates.py
- manuskript/ui/views/treeDelegates.py
- manuskript/ui/welcome.py

</details>



This page documents the custom Qt delegate classes that control how outline items are rendered and edited across Manuskript's three item-list views: the cork board, the outline table, and the navigation tree. It also covers the `outlineSearchResultHighlighter`, which bridges search results back to the correct editor widget.

For the editor container that *hosts* these views, see the Main Editor page ([5.1](#5.1)). For the text editor delegate and Markdown highlighting that operate within the writing pane, see [5.3](#5.3). For the plot-tree delegate (`plotDelegate`), see [4.3](#4.3).

---

## Delegate Hierarchy

All delegates inherit from PyQt5's `QStyledItemDelegate`. Each is attached to one or more views at setup time in `MainWindow`.

**Delegate class hierarchy and view assignments:**

```mermaid
graph TD
  QStyledItemDelegate["QStyledItemDelegate"]
  corkDelegate["corkDelegate\n(corkDelegate.py)"]
  outlineTitleDelegate["outlineTitleDelegate\n(outlineDelegates.py)"]
  outlineCharacterDelegate["outlineCharacterDelegate\n(outlineDelegates.py)"]
  outlineCompileDelegate["outlineCompileDelegate\n(outlineDelegates.py)"]
  outlineGoalPercentageDelegate["outlineGoalPercentageDelegate\n(outlineDelegates.py)"]
  outlineStatusDelegate["outlineStatusDelegate\n(outlineDelegates.py)"]
  outlineLabelDelegate["outlineLabelDelegate\n(outlineDelegates.py)"]
  treeTitleDelegate["treeTitleDelegate\n(treeDelegates.py)"]

  QStyledItemDelegate --> corkDelegate
  QStyledItemDelegate --> outlineTitleDelegate
  QStyledItemDelegate --> outlineCharacterDelegate
  QStyledItemDelegate --> outlineCompileDelegate
  QStyledItemDelegate --> outlineGoalPercentageDelegate
  QStyledItemDelegate --> outlineStatusDelegate
  QStyledItemDelegate --> outlineLabelDelegate
  QStyledItemDelegate --> treeTitleDelegate
```

**View-to-delegate assignment:**

```mermaid
graph LR
  corkView["corkView\n(QListView)"] --> corkDelegate
  outlineTableView["outlineTableView / treeOutlineOutline"] --> outlineTitleDelegate
  outlineTableView --> outlineCharacterDelegate
  outlineTableView --> outlineCompileDelegate
  outlineTableView --> outlineGoalPercentageDelegate
  outlineTableView --> outlineStatusDelegate
  outlineTableView --> outlineLabelDelegate
  treeRedacOutline["treeRedacOutline\n(QTreeView)"] --> treeTitleDelegate
  treeOutlineOutline["treeOutlineOutline\n(QTreeView)"] --> treeTitleDelegate
```

Sources: [manuskript/ui/views/corkDelegate.py:1-10](), [manuskript/ui/views/outlineDelegates.py:1-12](), [manuskript/ui/views/treeDelegates.py:1-13](), [manuskript/mainWindow.py:36-43]()

---

## viewSettings and outlineItemColors

Every delegate reads from `settings.viewSettings` (see [3.3](#3.3)) to decide which *semantic attribute* drives each visual property. The helper function `outlineItemColors(item)` (in `manuskript/functions/__init__.py`) maps attribute names to `QColor` values for a given `outlineItem`.

| viewSettings key | Sub-keys | Legal values |
|---|---|---|
| `"Cork"` | `"Background"`, `"Corner"`, `"Border"`, `"Icon"`, `"Text"` | `"Nothing"`, `"Label"`, `"Status"`, `"POV"`, `"Compile"`, `"Importance"` |
| `"Outline"` | `"Background"`, `"Icon"`, `"Text"` | same as above |
| `"Tree"` | `"Background"`, `"Icon"`, `"Text"`, `"InfoFolder"`, `"InfoText"` | Background/Icon/Text same; `InfoFolder`/`InfoText`: `"Nothing"`, `"Count"`, `"WC"`, `"CC"`, `"Progress"`, `"Summary"` |

When a sub-key is `"Nothing"`, the corresponding visual feature is left at its default. When it maps to a semantic attribute, `outlineItemColors` resolves it to a `QColor` at paint time.

Sources: [manuskript/ui/views/corkDelegate.py:253-266](), [manuskript/ui/views/outlineDelegates.py:38-50](), [manuskript/ui/views/treeDelegates.py:43-64]()

---

## corkDelegate

**File:** `manuskript/ui/views/corkDelegate.py`

`corkDelegate` performs full custom painting of cork-card items. It supports two visual styles toggled by `settings.corkStyle`:

| Style | Activated when | Paint method |
|---|---|---|
| `"new"` (v2) | `settings.corkStyle == "new"` | `paint_v2` / `updateRects_v2` |
| classic (v1) | any other value | `paint_v1` / `updateRects_v1` |

### Rect Geometry

Both styles use `updateRects` to pre-compute named `QRect` sub-regions before painting or editor placement. The v2 layout is shown below:

**corkDelegate v2 visual layout:**

```mermaid
graph TD
  itemRect["itemRect\n(full card area)"]
  topRect["topRect\n(folder tab strip)"]
  cardRect["cardRect\n(main card body)"]
  iconRect["iconRect\n(item type icon)"]
  labelRect["labelRect\n(label color corner)"]
  titleRect["titleRect\n(item title text)"]
  mainRect["mainRect\n(summary area)"]
  mainLineRect["mainLineRect\n(one-line summary)"]
  mainTextRect["mainTextRect\n(full summary text)"]

  itemRect --> topRect
  itemRect --> cardRect
  cardRect --> iconRect
  cardRect --> labelRect
  cardRect --> titleRect
  cardRect --> mainRect
  mainRect --> mainLineRect
  mainRect --> mainTextRect
```

Sources: [manuskript/ui/views/corkDelegate.py:155-206]()

### Editor Creation

`createEditor` determines which editor widget to create based on where the user clicked (`self.lastPos`) or, for search-triggered edits, which column was searched (`searchedColumn`). The `self.editing` flag records the active field for subsequent geometry and data calls.

| Clicked region | `self.editing` value | Widget created |
|---|---|---|
| `mainLineRect` or search `Outline.summarySentence` | `Outline.summarySentence` | `QLineEdit` |
| `titleRect` or search `Outline.title` | `Outline.title` | `QLineEdit` |
| elsewhere (default) | `Outline.summaryFull` | `QPlainTextEdit` |

Sources: [manuskript/ui/views/corkDelegate.py:45-104]()

### Paint Logic (v2)

`paint_v2` draws in this order:

1. Selection highlight (if `State_Selected`)
2. Card background — color from `viewSettings["Cork"]["Background"]` mixed 20% with white via `mixColors()`; cached in `self.bgColors[index]`
3. Folder tab polygon (if `item.isFolder()`)
4. Label corner triangle — color from `viewSettings["Cork"]["Corner"]`
5. Item icon — colorized via `colorifyPixmap()` using `viewSettings["Cork"]["Icon"]`
6. Title text — color from `viewSettings["Cork"]["Text"]`; compile-aware dimming
7. Border — `viewSettings["Cork"]["Border"]`
8. Status watermark — rotated text from `mdlStatus`, drawn in light red diagonally
9. One-line summary (`Outline.summarySentence`) — bold
10. Full summary (`Outline.summaryFull`) — word-wrapped

The v1 paint follows the same sequence but uses rounded rectangles and a colored title bar instead of the tab-and-corner geometry.

Sources: [manuskript/ui/views/corkDelegate.py:216-405]()

---

## outlineDelegates

**File:** `manuskript/ui/views/outlineDelegates.py`

These delegates are applied per-column to the flat outline table view and the outline tree view.

### outlineTitleDelegate

Handles the `Outline.title` column in the outline table. `paint` performs:

1. Standard panel background via `style.drawPrimitive`
2. Optional full-width rounded background rect — color from `viewSettings["Outline"]["Background"]`; uses `self._view.visualRect(index)` to extend the rect across the full viewport width
3. Icon colorization via `colorifyPixmap()` using `viewSettings["Outline"]["Icon"]`
4. Title text with color from `viewSettings["Outline"]["Text"]`; compile-aware dimming

The `_view` reference is set by calling `setView(view)` after instantiation.

Sources: [manuskript/ui/views/outlineDelegates.py:14-103]()

### outlineCharacterDelegate

Handles the `Outline.POV` column. Takes a `characterModel` reference at construction.

- `sizeHint`: resolves the character name from the model and measures it, clamping to 100–200 px wide
- `createEditor`: returns a `QComboBox` with `AutoFillBackground=True`
- `setEditorData`: populates the combo with all characters grouped by importance (Main / Secondary / Minor), using `mdlCharacter.importance()`, `mdlCharacter.icon()`, `mdlCharacter.name()`; group header items are non-selectable
- `paint`: renders the character name/icon using a resolved `QStyleOptionViewItem`; adds a dropdown arrow if a character is selected

Sources: [manuskript/ui/views/outlineDelegates.py:106-188]()

### outlineCompileDelegate

Minimal delegate for the compile column. Overrides `displayText` to return `""`, suppressing any text rendering. The checkbox itself is rendered by the default item view.

Sources: [manuskript/ui/views/outlineDelegates.py:191-200]()

### outlineGoalPercentageDelegate

Draws a visual progress bar for `Outline.goalPercentage`. Uses the `drawProgress(painter, rect, p)` helper from `manuskript.functions`.

Key behavior:
- Returns early (delegates to default) if the item has no `Outline.goal` set
- Indents the progress bar by `level` steps relative to `rootIndex` to reflect nesting
- Bar height is clamped between 6 and 12 px
- Overrides `displayText` to return `""` (no numeric label)

Sources: [manuskript/ui/views/outlineDelegates.py:202-251]()

### outlineStatusDelegate

Handles the `Outline.status` column. Takes a `mdlStatus` (`QStandardItemModel`) reference.

- `setEditorData`: populates combo from all rows of `mdlStatus`
- `setModelData`: stores the integer combo index
- `displayText`: resolves index → status text via `mdlStatus.item(int(value), 0).text()`
- `paint`: renders via standard `CE_ItemViewItem`; adds dropdown arrow if a non-empty status is set

Sources: [manuskript/ui/views/outlineDelegates.py:254-300]()

### outlineLabelDelegate

Handles the `Outline.label` column. Takes a `mdlLabels` (`QStandardItemModel`) reference.

- `sizeHint`: resolves the label item and measures its icon+text, clamped to 50–150 px
- `setEditorData`: populates combo with icon+text pairs from `mdlLabels`
- `paint`: renders using the label model's own `QStyleOptionViewItem`; adds dropdown arrow if a non-empty label is set

Sources: [manuskript/ui/views/outlineDelegates.py:303-366]()

---

## treeTitleDelegate

**File:** `manuskript/ui/views/treeDelegates.py`

`treeTitleDelegate` is the tree-view equivalent of `outlineTitleDelegate`. The paint logic is structurally identical (background, icon, text, all driven by `viewSettings["Tree"]`), with one addition: **extra text** appended after the title.

After drawing the primary title, if the item has a goal or structural info, a secondary string in a lighter color is drawn to the right of the title text:

| Setting | Item type | Extra text format |
|---|---|---|
| `"Count"` | folder | ` [N]` (child count) |
| `"WC"` | folder or text | ` (N)` (word count) |
| `"CC"` | folder or text | ` (N)` (character count) |
| `"Progress"` | folder or text | ` (N%)` (goal percentage) |
| `"Summary"` | folder or text | ` - <summarySentence>` |

These are read from `viewSettings["Tree"]["InfoFolder"]` and `viewSettings["Tree"]["InfoText"]` respectively.

Sources: [manuskript/ui/views/treeDelegates.py:15-161]()

---

## outlineSearchResultHighlighter

**File:** `manuskript/ui/highlighters/searchResultHighlighters/outlineSearchResultHighlighter.py`

`outlineSearchResultHighlighter` extends `abstractSearchResultHighlighter` and is responsible for navigating to and highlighting the widget that contains a given outline search result.

**Methods:**

- `openView(searchResult)` — builds a text reference via `Ref.textReference(searchResult.id())` and calls `Ref.open(r)` to navigate to the item in the editor
- `retrieveWidget(searchResult)` — maps the result's `Outline` column enum to the specific widget that displays it

**Column-to-widget mapping:**

| `searchResult.column()` | Widget name | Widget class | Parent container |
|---|---|---|---|
| `Outline.text` | `txtRedacText` | `QTextEdit` | `mainEditor.currentEditor()` |
| `Outline.title` | `txtTitle` | `QLineEdit` | `grpProperties` (inside `metadataView`) |
| `Outline.summarySentence` | `txtSummarySentence` | `QLineEdit` | `grpSummary` (inside `metadataView`) |
| `Outline.summaryFull` | `txtSummaryFull` | `QTextEdit` | `grpSummary` (inside `metadataView`) |
| `Outline.notes` | `txtNotes` | `QTextEdit` | `grpNotes` (inside `metadataView`) |
| `Outline.POV` | `lblPOV` | `QLabel` | `grpProperties` |
| `Outline.status` | `lblStatus` | `QLabel` | `grpProperties` |
| `Outline.label` | `lblLabel` | `QLabel` | `grpProperties` |

When the target column is in the metadata panel (`parentName` is not `None`), the method locates the `metadataView` named `"redacMetadata"`, ensures it is visible by calling `mainWindow().toolbar.switchActionByWidget(metadataViewWidget)`, and searches within it.

Sources: [manuskript/ui/highlighters/searchResultHighlighters/outlineSearchResultHighlighter.py:1-46]()

---

## Data Flow: Paint Call to Screen

The following diagram traces the complete call path from model data to painted pixels for the cork board, as a representative example:

**corkDelegate paint data flow:**

```mermaid
sequenceDiagram
  participant View as "QListView (corkView)"
  participant Delegate as "corkDelegate.paint()"
  participant Settings as "settings.viewSettings[Cork]"
  participant Functions as "outlineItemColors(item)"
  participant Item as "outlineItem"
  participant Painter as "QPainter"

  View->>Delegate: "paint(p, option, index)"
  Delegate->>Item: "index.internalPointer()"
  Delegate->>Functions: "outlineItemColors(item)"
  Functions->>Item: "item.data(Outline.label), item.data(Outline.status), ..."
  Functions-->>Delegate: "dict: {Label: QColor, Status: QColor, ...}"
  Delegate->>Settings: "viewSettings[Cork][Background]"
  Settings-->>Delegate: "e.g. 'Label'"
  Delegate->>Delegate: "mixColors(colors['Label'], white, 0.2)"
  Delegate->>Painter: "setBrush(col); drawRect(cardRect)"
  Delegate->>Painter: "colorifyPixmap(icon, iconColor)"
  Delegate->>Painter: "drawText(titleRect, title)"
  Delegate->>Painter: "drawText(mainTextRect, fullSummary)"
```

Sources: [manuskript/ui/views/corkDelegate.py:210-405]()

---

# Page: Project Persistence

# Project Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/loadSave.py
- manuskript/load_save/__init__.py
- manuskript/load_save/version_0.py
- manuskript/load_save/version_1.py
- manuskript/models/characterModel.py
- manuskript/ui/views/characterTreeView.py

</details>



This page covers how Manuskript projects are saved to and loaded from disk. It describes the `loadSave.py` version dispatcher, the version detection algorithm, the version 1 on-disk folder format (the current standard), and the legacy version 0 zip format.

For information about the data models that persistence populates (e.g., `outlineModel`, `characterModel`), see [Data Models](#4). For settings that are serialized as part of a project, see [Settings and Configuration](#3.3).

---

## Architecture Overview

The persistence layer is split into three modules:

| Module | Role |
|---|---|
| `manuskript/loadSave.py` | Public entry point; dispatches to the correct version handler |
| `manuskript/load_save/version_1.py` | Current folder-based (or zip-based) format |
| `manuskript/load_save/version_0.py` | Legacy zip-only format for backward compatibility |

**Dispatch and version detection diagram:**

```mermaid
flowchart TD
    caller["Caller\n(MainWindow / tests)"]
    dispatcher["loadSave.py\nsaveProject() / loadProject()"]
    v0["version_0.py\nsaveProject() / loadProject()"]
    v1["version_1.py\nsaveProject() / loadProject()"]
    disk[("Disk\n.msk file + folder\nor .msk zip")]

    caller --> dispatcher
    dispatcher -->|"version == 0"| v0
    dispatcher -->|"version >= 1 (default)"| v1
    v0 --> disk
    v1 --> disk
```

Sources: [manuskript/loadSave.py:1-90]()

---

## Version Dispatcher (`loadSave.py`)

`loadSave.py` exposes three public functions:

| Function | Signature | Description |
|---|---|---|
| `saveProject` | `saveProject(version=None)` | Delegates to `v0.saveProject()` if `version == 0`, otherwise to `v1.saveProject()` |
| `loadProject` | `loadProject(project)` | Runs version detection, then delegates to the appropriate loader |
| `clearSaveCache` | `clearSaveCache()` | Resets `v1.cache` to `{}` — used before loading a new project |

### Version Detection Logic

`loadProject` inspects the `.msk` file to determine the format version before delegating:

```mermaid
flowchart TD
    start["loadProject(project)"]
    iszip{"Is the file\na valid zip?"}
    hasVERSION{"zip contains\n'VERSION'?"}
    hasMANUSKRIPT{"zip contains\n'MANUSKRIPT'?"}
    readplain["Read plain-text\n.msk file content"]
    isdigit{"content.isdigit()?"}
    v0call["v0.loadProject(project)"]
    v1call["v1.loadProject(project, zip=isZip)"]
    error["Append error,\nreturn errors"]

    start --> iszip
    iszip -->|"Yes"| hasVERSION
    iszip -->|"No"| readplain
    hasVERSION -->|"Yes — read int"| decide
    hasVERSION -->|"No"| hasMANUSKRIPT
    hasMANUSKRIPT -->|"Yes — read int"| decide
    hasMANUSKRIPT -->|"No (oldest zip)"| v0call
    readplain --> isdigit
    isdigit -->|"Yes — parse int"| decide
    isdigit -->|"No"| error
    decide{"version == 0?"}
    decide -->|"Yes"| v0call
    decide -->|"No"| v1call
```

Sources: [manuskript/loadSave.py:30-89]()

The `MANUSKRIPT` marker (replacing the older `VERSION` marker) is the canonical indicator for version 1+ projects. Plain, non-zip `.msk` files simply contain the format version number as a string (e.g., `"1"`).

---

## Version 1 Format (Current)

Version 1 is the primary save format. It stores a project either as a **directory of plain-text files** (default, enables version control and third-party editing) or as a **single zip archive** (portable, enabled by `settings.saveToZip`).

### On-Disk Structure

For a project file at `~/projects/mynovel.msk`, the associated data lives in `~/projects/mynovel/`:

```
mynovel.msk                  ← plain text file containing "1" (format version)
mynovel/
  MANUSKRIPT                 ← marker, content: "1"
  infos.txt                  ← MMD headers: Title, Subtitle, Author, etc.
  summary.txt                ← MMD headers: Situation, Sentence, Paragraph, Page, Full
  labels.txt                 ← one label per line, optional hex color suffix
  status.txt                 ← one status value per line
  settings.txt               ← JSON-serialized project settings (protocol=0)
  plots.xml                  ← XML tree of plot items and resolution steps
  world.opml                 ← OPML XML tree of world elements
  revisions.xml              ← (optional) XML of all outline item revisions
  characters/
    {ID}-{slugName}.txt      ← one MMD file per character (e.g., "0-Arthur_Dent.txt")
  outline/
    0-Chapter_One/           ← folder item → subfolder named {row}-{slugTitle}
      folder.txt             ← MMD metadata for the folder item
      0-Scene_One.md         ← text item → MMD file
      1-Scene_Two.md
    1-Epilogue.md
```

Sources: [manuskript/load_save/version_1.py:99-445](), [manuskript/load_save/version_1.py:588-636]()

### MMD Header Format

Most plain-text files use a MultiMarkdown-style header block parsed by `parseMMDFile`. Key rules:

- Each header line: `Key:          Value`
- Multi-line values are indented by `tabLength + 1` spaces on continuation lines
- A blank line separates headers from the body text
- Colons in key names are escaped as `_.._`

The `formatMetaData` function [manuskript/load_save/version_1.py:61-78]() produces this format. The `parseMMDFile` function [manuskript/load_save/version_1.py:1078-]() parses it back, returning either a list of `(description, value)` tuples or an `OrderedDict`.

---

### File-by-File Format Reference

| File | Format | Key Fields |
|---|---|---|
| `MANUSKRIPT` | Plain text | Integer version number |
| `infos.txt` | MMD headers | `Title`, `Subtitle`, `Serie`, `Volume`, `Genre`, `License`, `Author`, `Email` |
| `summary.txt` | MMD headers | `Situation`, `Sentence`, `Paragraph`, `Page`, `Full` |
| `labels.txt` | Line-delimited | `LabelName:   #rrggbb` |
| `status.txt` | Line-delimited | `StatusName` |
| `settings.txt` | JSON (pickle protocol 0) | All `settings` module fields |
| `characters/{id}-{slug}.txt` | MMD headers | Fields from `characterMap`, then `Color`, then custom infos |
| `outline/**/*.md` | MMD headers + body | `Outline` enum fields in header; scene text in body |
| `outline/**/folder.txt` | MMD headers | `Outline` enum fields for folder metadata |
| `plots.xml` | XML (`<root><plot>`) | `Plot` enum attributes; `<step>` children for `PlotStep` |
| `world.opml` | OPML XML | `World` enum attributes as XML attributes |
| `revisions.xml` | XML | `<outlineItem ID="..."><revision timestamp="..." text="..."/>` |

Sources: [manuskript/load_save/version_1.py:130-303]()

---

### Save Process (`v1.saveProject`)

`saveProject` builds two lists — `files` (path → content pairs to write) and `moves` (old path → new path for renames) — then writes them all at once.

**Save pipeline diagram:**

```mermaid
flowchart LR
    subgraph "Data Sources (MainWindow)"
        mdlFlatData["mw.mdlFlatData\n(infos + summary)"]
        mdlStatus["mw.mdlStatus"]
        mdlLabels["mw.mdlLabels"]
        mdlCharacter["mw.mdlCharacter"]
        mdlOutline["mw.mdlOutline"]
        mdlWorld["mw.mdlWorld"]
        mdlPlots["mw.mdlPlots"]
        settingsmod["settings module"]
    end

    subgraph "Serializers"
        formatMetaData["formatMetaData()"]
        outlineToMMD["outlineToMMD()"]
        exportOutlineItem["exportOutlineItem()"]
        addWorldItem["addWorldItem()"]
        addPlotItem["addPlotItem()"]
        settingssave["settings.save(protocol=0)"]
    end

    subgraph "Output Files"
        infostxt["infos.txt"]
        summarytxt["summary.txt"]
        statustxt["status.txt"]
        labelstxt["labels.txt"]
        chartxt["characters/{id}-{slug}.txt"]
        outlinemd["outline/**/*.md\noutline/**/folder.txt"]
        worldopml["world.opml"]
        plotsxml["plots.xml"]
        settingstxt["settings.txt"]
    end

    mdlFlatData --> formatMetaData --> infostxt
    mdlFlatData --> formatMetaData --> summarytxt
    mdlStatus --> statustxt
    mdlLabels --> labelstxt
    mdlCharacter --> formatMetaData --> chartxt
    mdlOutline --> exportOutlineItem --> outlineToMMD --> outlinemd
    mdlWorld --> addWorldItem --> worldopml
    mdlPlots --> addPlotItem --> plotsxml
    settingsmod --> settingssave --> settingstxt
```

Sources: [manuskript/load_save/version_1.py:99-444]()

#### Write Cache

Version 1 maintains a module-level `cache` dict (`v1.cache`) that maps relative file paths to their last-written content. On each save, only files whose content has changed are written to disk. This avoids unnecessary disk writes and prevents spurious changes in version control.

- Cache is populated from disk on `loadProject` [manuskript/load_save/version_1.py:707-709]()
- Cache is cleared by `loadSave.clearSaveCache()` [manuskript/loadSave.py:26-27]()
- Files present in the cache but absent from the current `files` list are **deleted** from disk [manuskript/load_save/version_1.py:401-412]()

#### Outline File Naming

`outlineItemPath` [manuskript/load_save/version_1.py:588-615]() produces the path for each `outlineItem`:

- Path is relative to the `outline/` directory
- Each path component is `{zeropadded-row}-{slugifiedTitle}` (or `{slugifiedTitle}-{ID}` if siblings share a name)
- Folders produce a subdirectory; text items append `.md`
- `slugify` [manuskript/load_save/version_1.py:81-96]() converts spaces to `_` and non-alphanumeric characters to `-`

When an item is renamed, `exportOutlineItem` records the old and new paths in the `moves` list, which the save routine uses to call `os.replace()` before writing new content.

---

### Load Process (`v1.loadProject`)

`loadProject` first reads all files into a `dict[path → content]` (either by walking the directory or unzipping), then populates each model in sequence.

**Load sequence:**

```mermaid
sequenceDiagram
    participant caller as "loadProject()"
    participant disk as "Disk / Zip"
    participant settings as "settings.load()"
    participant mdlLabels as "mw.mdlLabels"
    participant mdlStatus as "mw.mdlStatus"
    participant mdlFlatData as "mw.mdlFlatData"
    participant mdlPlots as "mw.mdlPlots"
    participant mdlWorld as "mw.mdlWorld"
    participant mdlCharacter as "mw.mdlCharacter"
    participant mdlOutline as "mw.mdlOutline"

    caller->>disk: walk dir (or unzip)
    disk-->>caller: files dict
    caller->>settings: load settings.txt
    caller->>mdlLabels: parse labels.txt
    caller->>mdlStatus: parse status.txt
    caller->>mdlFlatData: parseMMDFile(infos.txt)
    caller->>mdlFlatData: parseMMDFile(summary.txt)
    caller->>mdlPlots: ET.fromstring(plots.xml)
    caller->>mdlWorld: ET.fromstring(world.opml)
    caller->>mdlCharacter: parseMMDFile per characters/*.txt
    caller->>mdlOutline: addTextItems() from outline/**
    caller->>mdlOutline: appendRevisions() from revisions.xml
    caller->>mdlOutline: rootItem.checkIDs()
```

Sources: [manuskript/load_save/version_1.py:642-939]()

#### Outline Tree Reconstruction

The outline files are sorted alphabetically (which preserves the zero-padded numeric order) and reconstructed into a nested `OrderedDict` tree by `loadProject` [manuskript/load_save/version_1.py:888-920](). The `addTextItems` function [manuskript/load_save/version_1.py:942-977]() recursively walks this dict to create `outlineItem` instances via `outlineFromMMD` [manuskript/load_save/version_1.py:980-1009]().

`outlineFromMMD` also handles legacy file type migration: items stored as `html`, `txt`, or `t2t` are converted to plain text and their type reset to `md`.

#### Revision Loading

If `revisions.xml` is present, `appendRevisions` [manuskript/load_save/version_1.py:1012-1042]() matches each `<revision>` element to an `outlineItem` by `ID` and calls `item.appendRevision(timestamp, text)`. The outline folder takes precedence over revisions for item content.

---

## Version 0 Format (Legacy)

Version 0 is a zip-only format with no folder expansion. All data is stored as XML inside a single `.msk` zip archive.

| File in zip | Contents |
|---|---|
| `flatModel.xml` | `QStandardItemModel` XML for book info and summary |
| `perso.xml` | `QStandardItemModel` XML for characters (note: v0 save skips this with a logged error) |
| `world.xml` | `QStandardItemModel` XML for world |
| `labels.xml` | `QStandardItemModel` XML for labels |
| `status.xml` | `QStandardItemModel` XML for status |
| `plots.xml` | `QStandardItemModel` XML for plots |
| `outline.xml` | `outlineModel.saveToXML()` output |
| `settings.pickle` | Pickle-serialized settings (no longer loaded; ignored with log warning) |

The `loadFilesFromZip` helper [manuskript/load_save/version_0.py:182-191]() is shared with version 1 (imported by `version_1.py` for zip loading).

Sources: [manuskript/load_save/version_0.py:1-299]()

---

## Character File Format (Detail)

Each character is stored as a single MMD file under `characters/`. The file name is `{ID}-{slugName}.txt` (e.g., `0-Arthur_Dent.txt`). The `characterMap` ordered dict [manuskript/load_save/version_1.py:45-58]() defines the standard fields and their file header names:

| Enum field | Header key in file |
|---|---|
| `Character.name` | `Name` |
| `Character.ID` | `ID` |
| `Character.importance` | `Importance` |
| `Character.pov` | `POV` |
| `Character.motivation` | `Motivation` |
| `Character.goal` | `Goal` |
| `Character.conflict` | `Conflict` |
| `Character.epiphany` | `Epiphany` |
| `Character.summarySentence` | `Phrase Summary` |
| `Character.summaryPara` | `Paragraph Summary` |
| `Character.summaryFull` | `Full Summary` |
| `Character.notes` | `Notes` |

After standard fields, a `Color` header stores the hex color. Any additional headers are loaded as `CharacterInfo` entries (freeform key-value pairs).

Sources: [manuskript/load_save/version_1.py:45-58](), [manuskript/load_save/version_1.py:218-251](), [manuskript/load_save/version_1.py:852-879]()

---

## Plot and World XML Formats

### `plots.xml`

Serialized by `addPlotItem` [manuskript/load_save/version_1.py:477-533](). Structure:

```xml
<root>
  <plot name="..." id="..." importance="..." ...>
    <step name="..." notes="..." ... />
  </plot>
</root>
```

Plot character IDs are stored as a comma-separated string in the `characters` attribute.

### `world.opml`

Serialized by `addWorldItem` [manuskript/load_save/version_1.py:447-474](). Structure:

```xml
<opml version="1.0">
  <body>
    <outline name="..." passion="..." ...>
      <outline name="..." ... />
    </outline>
  </body>
</opml>
```

Both formats are parsed back using `getStandardItemRowFromXMLEnum` [manuskript/load_save/version_1.py:1061-1076](), which cross-references the `Plot`, `PlotStep`, and `World` enums to map XML attribute names to model column indices.

Sources: [manuskript/load_save/version_1.py:275-295](), [manuskript/load_save/version_1.py:447-533]()

---

# Page: Importing Content

# Importing Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/importer/__init__.py
- manuskript/importer/abstractImporter.py
- manuskript/importer/folderImporter.py
- manuskript/importer/markdownImporter.py
- manuskript/importer/opmlImporter.py
- manuskript/importer/pandocImporters.py
- manuskript/ui/importers/generalSettings.py
- manuskript/ui/importers/generalSettings_ui.py
- manuskript/ui/importers/generalSettings_ui.ui
- manuskript/ui/importers/importer.py

</details>



This page covers the import subsystem: the dialog UI, the abstract importer interface, all concrete importer implementations, and the general settings that apply across all formats. For information about exporting content, see [Exporting Content](#8).

---

## Overview

The import system lets a user bring external documents into a Manuskript project as `outlineItem` nodes in the outline model. The flow is:

1. The user opens the `importerDialog`, selects a format, and picks a file or folder.
2. A format-specific `abstractImporter` subclass parses the source and builds a tree of `outlineItem` objects.
3. The `generalSettings` widget applies post-processing transformations (folder wrapping, title trimming, scene splitting).
4. The result is inserted into `outlineModel` — either for preview or as a real import.

**Import subsystem entry point:** `manuskript/importer/__init__.py` registers all available importers in the `importers` list, which `importerDialog` consumes directly.

Sources: [manuskript/importer/__init__.py:1-28](), [manuskript/ui/importers/importer.py:1-30]()

---

## Registered Importers

The global `importers` list in `manuskript/importer/__init__.py` defines the order in which formats appear in the dialog.

| Importer Class | Engine | Format | File Filter |
|---|---|---|---|
| `markdownImporter` | Internal | Markdown | `*.md *.txt *` |
| `folderImporter` | Internal | Folder | `<<folder>>` |
| `opmlImporter` | Internal | OPML | `*.opml *.xml` |
| `mindMapImporter` | Internal | Mind Map | — |
| `markdownPandocImporter` | Pandoc | Markdown | `*.md *.txt *` |
| `odtPandocImporter` | Pandoc | ODT | `*.odt` |
| `ePubPandocImporter` | Pandoc | ePub | `*.epub` |
| `docXPandocImporter` | Pandoc | DocX | `*.docx` |
| `HTMLPandocImporter` | Pandoc | HTML | `*.htm *.html` |
| `rstPandocImporter` | Pandoc | reStructuredText | `*.rst` |
| `LaTeXPandocImporter` | Pandoc | LaTeX | `*.tex` |
| `OPMLPandocImporter` | Pandoc | OPML (via Pandoc) | `*.opml *.xml` |

Sources: [manuskript/importer/__init__.py:1-28]()

---

## Architecture

**Class hierarchy and data flow**

```mermaid
graph TD
    subgraph "UI Layer"
        importerDialog["importerDialog\n(manuskript/ui/importers/importer.py)"]
        generalSettings["generalSettings\n(manuskript/ui/importers/generalSettings.py)"]
    end

    subgraph "Importer Base"
        abstractImporter["abstractImporter\n(manuskript/importer/abstractImporter.py)"]
    end

    subgraph "Internal Importers"
        markdownImporter["markdownImporter"]
        folderImporter["folderImporter"]
        opmlImporter["opmlImporter"]
    end

    subgraph "Pandoc Importers"
        pandocImporter["pandocImporter\n(base)"]
        markdownPandocImporter["markdownPandocImporter"]
        ePubPandocImporter["ePubPandocImporter"]
        docXPandocImporter["docXPandocImporter"]
        odtPandocImporter["odtPandocImporter"]
        rstPandocImporter["rstPandocImporter"]
        HTMLPandocImporter["HTMLPandocImporter"]
        LaTeXPandocImporter["LaTeXPandocImporter"]
        OPMLPandocImporter["OPMLPandocImporter"]
    end

    subgraph "Output"
        outlineItem["outlineItem\n(manuskript/models)"]
        outlineModel["outlineModel\n(manuskript/models)"]
    end

    importerDialog --> generalSettings
    importerDialog --> abstractImporter
    abstractImporter --> markdownImporter
    abstractImporter --> folderImporter
    abstractImporter --> opmlImporter
    abstractImporter --> pandocImporter
    pandocImporter --> markdownPandocImporter
    pandocImporter --> ePubPandocImporter
    pandocImporter --> docXPandocImporter
    pandocImporter --> odtPandocImporter
    pandocImporter --> rstPandocImporter
    pandocImporter --> HTMLPandocImporter
    pandocImporter --> LaTeXPandocImporter
    pandocImporter --> OPMLPandocImporter
    markdownImporter --> outlineItem
    folderImporter --> outlineItem
    opmlImporter --> outlineItem
    pandocImporter --> opmlImporter
    pandocImporter --> markdownImporter
    outlineItem --> outlineModel
```

Sources: [manuskript/importer/__init__.py:1-28](), [manuskript/importer/abstractImporter.py:14-43](), [manuskript/importer/pandocImporters.py:13-50]()

---

## `importerDialog`

**File:** `manuskript/ui/importers/importer.py`  
**Class:** `importerDialog(QWidget, Ui_importer)`

The dialog is the top-level UI for the import workflow. It is opened from the main window and contains:

- A combo box (`cmbImporters`) listing all registered formats, grouped by engine.
- A file/folder selector that changes its behavior (`QFileDialog.getExistingDirectory` vs `getOpenFileName`) depending on whether `fileFormat == "<<folder>>"`.
- A `grpSettings` area that hosts the `generalSettings` widget plus format-specific additions provided by the active importer.
- A preview panel (`grpPreview`) with a `tree` view and an `editor` for inspecting imported items before committing.
- **Preview** and **Import** buttons.

### Format Combo Box Population

[manuskript/ui/importers/importer.py:66-98]()

Importers in `importer.importers` are iterated. A header row is inserted whenever `f.engine` changes. If an importer's `isValid()` returns `False`, its item is disabled (`Qt.NoItemFlags`). If `pandocExporter().isValid()` returns `False`, a warning entry with a link to the Pandoc install page is appended.

### Import Flow

**Import sequence diagram**

```mermaid
sequenceDiagram
    actor User
    participant importerDialog
    participant generalSettings
    participant "abstractImporter subclass" as F
    participant outlineModel

    User->>importerDialog: "selects format"
    importerDialog->>importerDialog: "updateSettings() — instantiates generalSettings + F.settingsWidget()"
    User->>importerDialog: "selectFile() / folder chosen"
    importerDialog->>importerDialog: "setFileName(fileName)"
    User->>importerDialog: "btnPreview clicked"
    importerDialog->>outlineModel: "clone current mdlOutline (previewModel)"
    importerDialog->>importerDialog: "startImport(previewModel)"
    importerDialog->>generalSettings: "importUnderID() → parentItem"
    importerDialog->>generalSettings: "importInTopLevelFolder()"
    importerDialog->>F: "startImport(filePath, parentItem, settingsWidget)"
    F-->>importerDialog: "list of outlineItems"
    importerDialog->>importerDialog: "doTransformations(items)"
    importerDialog->>importerDialog: "render tree in preview panel"
    User->>importerDialog: "btnImport clicked"
    importerDialog->>importerDialog: "startImport(mw.mdlOutline)"
    importerDialog->>outlineModel: "layoutChanged.emit()"
    importerDialog->>User: "statusMessage('Import complete!')"
```

Sources: [manuskript/ui/importers/importer.py:116-322]()

### `startImport` and `doTransformations`

[manuskript/ui/importers/importer.py:266-322]()

`startImport(outlineModel)` is called by both `preview()` and `doImport()`:

1. Reads the target parent item from `generalSettings.importUnderID()`.
2. Optionally creates a top-level folder `outlineItem` from the filename.
3. Delegates to the concrete importer's `startImport(filePath, parentItem, settingsWidget)`.
4. Calls `doTransformations(items)`.

`doTransformations` applies two post-processing steps controlled by `generalSettings`:

| Option | Effect |
|---|---|
| `trimLongTitles()` | Truncates any title longer than 32 characters |
| `splitScenes()` | Calls `outlineItem.split(marker)` on each imported item |

---

## `generalSettings`

**File:** `manuskript/ui/importers/generalSettings.py`  
**Class:** `generalSettings(QWidget, Ui_generalSettings)`

This widget is always instantiated and passed to each format's `settingsWidget(widget)` method, which may augment it with format-specific controls.

| Setting | Widget | Method | Description |
|---|---|---|---|
| Import under | `chkGeneralParent` + `treeGeneralParent` | `importUnderID()` | Select a folder in the existing outline as the destination parent. Uses a `QSortFilterProxyModel` filtering on `Outline.type == "folder"`. |
| Top-level folder | `chkGeneralTopLevel` | `importInTopLevelFolder()` | Wraps all imported items in a new folder named after the source file. |
| Split scenes at | `chkGeneralSplitScenes` + `txtGeneralSplitScenes` | `splitScenes()` | Splits imported text items at a given delimiter (default `\n---\n`). |
| Trim long titles | `chkGeneralTrimTitles` | `trimLongTitles()` | Caps all titles at 32 characters. |

`importUnderID()` returns `"0"` (the root) when no parent is selected.

Sources: [manuskript/ui/importers/generalSettings.py:16-91](), [manuskript/ui/importers/generalSettings_ui.py:11-68]()

---

## `abstractImporter`

**File:** `manuskript/importer/abstractImporter.py`  
**Class:** `abstractImporter`

The base class that every concrete importer extends.

### Class Attributes

| Attribute | Purpose |
|---|---|
| `name` | Display name shown in the combo box |
| `description` | Optional description string |
| `fileFormat` | Qt file dialog filter string, or `"<<folder>>"` for directory import |
| `icon` | XDG icon name |
| `engine` | Group header label (`"Internal"` or `"Pandoc"`) |

### Interface Methods

| Method | Signature | Notes |
|---|---|---|
| `startImport` | `(filePath, parentItem, settingsWidget) → [outlineItem]` | Must be overridden. Returns a flat list of all created `outlineItem` nodes. |
| `isValid` | `classmethod → bool` | Returns `False` by default. Internal importers override to return `True`; Pandoc importers check `pandocExporter().isValid()`. |
| `settingsWidget` | `(widget: generalSettings) → generalSettings` | Optional. Augments the settings widget with format-specific controls. |

### Settings Infrastructure

`abstractImporter` bundles its own lightweight settings system for format-specific options. Settings are declared with `addSetting(name, type, label, ...)` and retrieved via `getSetting(name).value()`.

Supported setting types:

| Type string | Widget | `value()` return type |
|---|---|---|
| `"checkbox"` | `QCheckBox` | `bool` |
| `"number"` | `QSpinBox` | `int` |
| `"combo"` | `QComboBox` | `str` |
| `"text"` | `QLineEdit` | `str` |
| `"label"` | `QLabel` | — (display only) |

`addGroup(parent, title)` and `addPage(widget, title)` are convenience helpers for organizing settings inside the `generalSettings.toolBox`.

Sources: [manuskript/importer/abstractImporter.py:14-210]()

---

## Concrete Importers

### `markdownImporter`

**File:** `manuskript/importer/markdownImporter.py`

Parses a Markdown file into a hierarchy of `outlineItem` nodes based on ATX-style (`#`) and setext-style (`===`/`---`) headers.

**Algorithm:**

1. Reads the file (or accepts a `fromString` argument for in-memory use).
2. Iterates line by line. When a header is detected, saves any pending text content as a child `outlineItem`, then creates a new `outlineItem` for the header.
3. Tracks nesting with a `__miLevel` attribute set on each item; walks back up the parent chain when a header's depth is not deeper than the current parent's depth.
4. Post-processes: any folder item with exactly one text child is collapsed into a single text `outlineItem`.

**Limitation:** OPML-level structural constraints (no skipping hierarchy levels) are imposed on Markdown, which can have arbitrary header depth jumps. The importer handles this gracefully by re-parenting.

Format-specific settings added to `generalSettings`:

- An informational label only; no additional controls.

Sources: [manuskript/importer/markdownImporter.py:13-189]()

---

### `folderImporter`

**File:** `manuskript/importer/folderImporter.py`

Walks a directory tree using `os.walk` and mirrors it into `outlineItem` nodes. Subdirectories become folder items; supported text files become text (`"md"` type) items.

**Format-specific settings:**

| Setting name | Type | Default | Description |
|---|---|---|---|
| `ext` | text | `*.txt, *.md` | Comma-separated list of file extensions to include |
| `sortItems` | checkbox | `True` | Sort entries alphabetically within each directory |
| `separateFolderFiles` | checkbox | `True` | List all subdirectories before files (vs. interleaved) |

Files that raise `UnicodeDecodeError` on open (i.e., binary files) are silently skipped.

Sources: [manuskript/importer/folderImporter.py:13-124]()

---

### `opmlImporter`

**File:** `manuskript/importer/opmlImporter.py`

Parses OPML XML using `lxml.etree`. The OPML `<body>` element's `<outline>` children are recursively converted to `outlineItem` nodes.

**Mapping:**

| OPML attribute | `outlineItem` field |
|---|---|
| `text` | title |
| `_note` | `Outline.text` (body content, leaf nodes only) |
| Child `<outline>` elements | Child `outlineItem` nodes (folder type) |

A node becomes a text item (`Outline.type = 'md'`) only when it has no child `<outline>` elements. Nodes with children become folders.

The importer accepts either a file path or a raw string (`fromString`) to support being called by `pandocImporter` with in-memory output.

Sources: [manuskript/importer/opmlImporter.py:12-126]()

---

### Pandoc Importers

**File:** `manuskript/importer/pandocImporters.py`  
**Base class:** `pandocImporter(abstractImporter)`

All Pandoc-based importers share a single `startImport` method in `pandocImporter`. They set `engine = "Pandoc"` and are only enabled when `pandocExporter().isValid()` returns `True`.

**How it works:**

1. Reads `formatTo` (user-selectable: `"markdown"` or `"opml"`) and `wrap` settings.
2. Invokes `pandocExporter().run(args)` with `--from=<formatFrom>` and `--to=<formatTo>`.
3. Pipes the result to either `opmlImporter.startImport(..., fromString=r)` or `markdownImporter.startImport(..., fromString=r)`.

The `settingsWidget` for Pandoc importers appends both `markdownImporter` and `opmlImporter` settings sections, since either may be used depending on the `formatTo` selection.

**Concrete subclasses — `formatFrom` mapping:**

| Class | `formatFrom` |
|---|---|
| `markdownPandocImporter` | `"markdown"` |
| `ePubPandocImporter` | `"epub"` |
| `docXPandocImporter` | `"docx"` |
| `odtPandocImporter` | `"odt"` |
| `rstPandocImporter` | `"rst"` |
| `HTMLPandocImporter` | `"html"` |
| `LaTeXPandocImporter` | `"latex"` |
| `OPMLPandocImporter` | `"opml"` |

**Pandoc import pipeline:**

```mermaid
flowchart LR
    source["Source File\n(epub, docx, odt, etc.)"]
    pandocRun["pandocExporter.run(args)\n--from=formatFrom\n--to=markdown or opml"]
    branch{"formatTo\nsetting"}
    mdImport["markdownImporter.startImport\n(fromString=r)"]
    opmlImport["opmlImporter.startImport\n(fromString=r)"]
    items["outlineItem list"]

    source --> pandocRun
    pandocRun --> branch
    branch -->|"markdown"| mdImport
    branch -->|"opml"| opmlImport
    mdImport --> items
    opmlImport --> items
```

Sources: [manuskript/importer/pandocImporters.py:13-161]()

---

## Mapping to `outlineItem`

All importers return a flat `list` of every `outlineItem` they create (including intermediate folder nodes). Nodes are linked into the tree via `parent=` constructor arguments — the list itself is used only for post-processing by `doTransformations`. Insertion into `outlineModel` happens implicitly because each `outlineItem` is constructed with a `parent` reference that attaches it to the tree.

**How item type is determined during import:**

| Condition | `Outline.type` set to |
|---|---|
| Node has child items | `"folder"` (default) |
| Node is a leaf (Markdown/OPML) | `"md"` |
| File item from `folderImporter` | `"md"` |

For previewing, `importerDialog.preview()` clones the current `outlineModel` via `saveToXML`/`loadFromXML` and inserts the imported items into the clone. This ensures the real project is unaffected until the user clicks **Import**.

Sources: [manuskript/ui/importers/importer.py:227-265](), [manuskript/importer/markdownImporter.py:80-90](), [manuskript/importer/opmlImporter.py:74-98](), [manuskript/importer/folderImporter.py:45-61]()

---

# Page: Exporting Content

# Exporting Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/exporter/basic.py
- manuskript/exporter/manuskript/HTML.py
- manuskript/exporter/manuskript/__init__.py
- manuskript/exporter/manuskript/markdown.py
- manuskript/exporter/manuskript/plainText.py
- manuskript/exporter/pandoc/HTML.py
- manuskript/exporter/pandoc/PDF.py
- manuskript/exporter/pandoc/__init__.py
- manuskript/exporter/pandoc/abstractOutput.py
- manuskript/exporter/pandoc/abstractPlainText.py
- manuskript/exporter/pandoc/outputFormats.py
- manuskript/exporter/pandoc/plainText.py
- manuskript/ui/exporters/exporter.py
- manuskript/ui/views/PDFViewer.py

</details>



This page describes the architecture of Manuskript's export system: how the UI dialog, exporter registry, format classes, and settings widgets work together to produce output files. This page covers the full pipeline from user action to file on disk.

For details on the built-in (Manuskript-native) exporters, see [Built-in Exporters](#8.1). For the Pandoc-based pipeline, see [Pandoc Exporters](#8.2). For the import counterpart, see [Importing Content](#7).

---

## Overview

Manuskript provides two parallel export tracks:

| Track | Entry Class | Formats |
|---|---|---|
| Built-in | `manuskriptExporter` | Plain Text, Markdown, HTML |
| Pandoc | `pandocExporter` | Markdown, LaTeX, HTML, ePub, ODT, DocX, PDF, reST, OPML |

Both tracks share a common base class hierarchy rooted in `basicExporter` and `basicFormat`, and both surface through the same `exporterDialog` UI. Pandoc formats require an external `pandoc` binary; built-in formats have no external dependencies (except HTML, which needs the Python `markdown` package).

Sources: [manuskript/exporter/basic.py:16-66](), [manuskript/exporter/manuskript/__init__.py:14-28](), [manuskript/exporter/pandoc/__init__.py:19-44]()

---

## Class Hierarchy

**Exporter base classes** (one instance per export engine):

**Format base classes** (one instance per output format):

**Diagram: Export Class Hierarchy**

```mermaid
classDiagram
    class basicExporter {
        +name: str
        +description: str
        +exportTo: list
        +cmd: str
        +customPath: str
        +isValid() int
        +path() str
        +run(args) str
        +getFormatByName(name) basicFormat
        +setCustomPath(path)
    }

    class manuskriptExporter {
        +name = "Manuskript"
        +exportTo: [plainText, markdown, HTML, OPML]
        +isValid() True
    }

    class pandocExporter {
        +name = "Pandoc"
        +cmd = "pandoc"
        +absentTip: str
        +absentURL: str
        +exportTo: [markdown, latex, HTML, ePub, ODT, DocX, PDF, reST, OPML]
        +version() str
        +convert(src, args, outputfile) str
    }

    class basicFormat {
        +implemented: bool
        +requires: dict
        +icon: str
        +settingsWidget() QWidget
        +previewWidget() QWidget
        +preview(settingsWidget, previewWidget)
        +export(settingsWidget)
        +isValid() bool
    }

    class plainText {
        +name = "Plain text"
        +exportVarName: str
        +exportFilter: str
        +output(settingsWidget) str
        +concatenate(item, settings) str
        +processTitle(text, level, settings) str
        +processText(content, settings) str
        +export(settingsWidget)
        +preview(settingsWidget, previewWidget)
    }

    class markdown_msk ["markdown (manuskript)"] {
        +name = "Markdown"
        +processTitle(text, level, settings) str
    }

    class HTML_msk ["HTML (manuskript)"] {
        +name = "HTML"
        +isValid() bool
        +output(settingsWidget) str
    }

    class abstractPlainText {
        +toFormat: str
        +src(settingsWidget) str
        +output(settingsWidget, outputfile) str
        +settingsWidget() pandocSettings
    }

    class abstractOutput {
        +requires: Settings=True, Preview=False
        +export(settingsWidget)
    }

    class PDF {
        +name = "PDF"
        +toFormat = "pdf"
        +isValid() bool
        +previewWidget() PDFViewer
        +preview(settingsWidget, previewWidget)
    }

    basicExporter <|-- manuskriptExporter
    basicExporter <|-- pandocExporter
    basicFormat <|-- plainText
    plainText <|-- markdown_msk
    markdown_msk <|-- HTML_msk
    markdown_msk <|-- abstractPlainText
    abstractPlainText <|-- abstractOutput
    abstractOutput <|-- PDF
```

Sources: [manuskript/exporter/basic.py:16-140](), [manuskript/exporter/manuskript/__init__.py:14-28](), [manuskript/exporter/pandoc/__init__.py:19-44](), [manuskript/exporter/pandoc/abstractPlainText.py:16-63](), [manuskript/exporter/pandoc/abstractOutput.py:6-24](), [manuskript/exporter/pandoc/PDF.py:14-52]()

---

## Exporter Registry

The `exporter` package (referred to in the dialog as `exporter.exporters`) is a list of instantiated exporter objects. The `exporterDialog` iterates over this list to populate the combo box.

- `exporter.getExporterByName(name)` — resolves an exporter by name string
- Each exporter's `exportTo` list contains instantiated format objects
- `basicExporter.getFormatByName(name)` — resolves a format within an exporter

`basicExporter.isValid()` returns:
- `2` if the command is found on `PATH` via `shutil.which`
- `1` if a custom path is set and exists
- `0` if neither is available

For Pandoc, when `isValid()` returns `0`, the dialog shows a warning entry linking to the Pandoc install page instead of showing format options.

Sources: [manuskript/exporter/basic.py:43-66](), [manuskript/ui/exporters/exporter.py:40-66]()

---

## The Export Dialog

`exporterDialog` in [manuskript/ui/exporters/exporter.py:17-156]() is the single UI entry point for all exports.

**Diagram: exporterDialog Data Flow**

```mermaid
flowchart TD
    User["User opens Export tab"]
    Dialog["exporterDialog\n(exporter.py)"]
    CmbExporters["cmbExporters\n(QComboBox)"]
    getSelectedExporter["getSelectedExporter()"]
    ExporterObj["basicExporter instance\n(manuskriptExporter / pandocExporter)"]
    FormatObj["basicFormat instance\n(plainText / markdown / HTML / ...)"]
    SettingsW["F.settingsWidget()\n→ placed in grpSettings"]
    PreviewW["F.previewWidget()\n→ placed in grpPreview"]
    BtnPreview["btnPreview clicked\n→ F.preview(settingsWidget, previewWidget)"]
    BtnExport["btnExport clicked\n→ F.export(settingsWidget)"]
    FileOutput["Output file on disk"]

    User --> Dialog
    Dialog --> CmbExporters
    CmbExporters --> getSelectedExporter
    getSelectedExporter --> ExporterObj
    getSelectedExporter --> FormatObj
    FormatObj --> SettingsW
    FormatObj --> PreviewW
    SettingsW --> BtnPreview
    PreviewW --> BtnPreview
    SettingsW --> BtnExport
    BtnExport --> FileOutput
```

Key methods on `exporterDialog`:

| Method | Purpose |
|---|---|
| `populateExportList()` | Fills `cmbExporters` from `exporter.exporters`; adds warning rows for absent exporters |
| `updateUi(index)` | When selection changes: instantiates `settingsWidget` and `previewWidget` for the chosen format |
| `preview()` | Calls `F.preview(settingsWidget, previewWidget)` on the current format |
| `export()` | Calls `F.export(settingsWidget)` on the current format |
| `getSelectedExporter()` | Returns `(exporter, format)` tuple from current combo state |
| `openManager()` | Opens `exportersManager` dialog for configuring exporter paths |

The `requires` dictionary on each `basicFormat` subclass controls which panels are shown:

```python
requires = {
    "Settings": True,   # show grpSettings panel
    "Preview": True,    # show grpPreview panel and btnPreview
}
```

Sources: [manuskript/ui/exporters/exporter.py:17-156](), [manuskript/exporter/basic.py:83-140]()

---

## Built-in Export Pipeline

The `manuskriptExporter` hosts three implemented formats and one stub:

| Format Class | Module | Output |
|---|---|---|
| `plainText` | `manuskript/exporter/manuskript/plainText.py` | `.txt` |
| `markdown` | `manuskript/exporter/manuskript/markdown.py` | `.md` |
| `HTML` | `manuskript/exporter/manuskript/HTML.py` | `.html` |
| `basicFormat("OPML")` | inline in `__init__.py` | not implemented |

The core logic lives in `plainText.concatenate()`, which performs a recursive walk of `outlineItem` nodes. `markdown` and `HTML` both subclass `plainText` and override `processTitle()`.

**Diagram: Built-in Export Text Processing**

```mermaid
flowchart LR
    rootItem["mdlOutline.rootItem\n(outlineItem)"]
    concatenate["plainText.concatenate(item, settings)"]
    processTitle["processTitle(text, level, settings)\n(overridden by markdown)"]
    processText["processText(content, settings)\n(applies Transform settings)"]
    separator["Separator insertion\nFF / TT / FT / TF"]
    output["output(settingsWidget)\n→ final string"]
    previewWidget["QPlainTextEdit.setPlainText(r)"]
    fileWrite["open(filename).write(content)"]

    rootItem --> concatenate
    concatenate --> processTitle
    concatenate --> processText
    concatenate --> separator
    processTitle --> output
    processText --> output
    separator --> output
    output --> previewWidget
    output --> fileWrite
```

`processText()` in [manuskript/exporter/manuskript/plainText.py:184-219]() applies these optional transforms from the settings:

| Setting Key | Transform |
|---|---|
| `Dash` | `---` → `—` |
| `Ellipse` | `...` → `…` |
| `Spaces` | collapse multiple spaces |
| `DoubleQuotes` | wrap with custom open/close quote characters |
| `SingleQuote` | wrap with custom open/close quote characters |
| `Custom` | user-defined find/replace or regex substitution rules |

The separator settings (`FF`, `TT`, `FT`, `TF`) control the string inserted between consecutive items depending on whether they are folders or text nodes.

Sources: [manuskript/exporter/manuskript/plainText.py:122-219](), [manuskript/exporter/manuskript/markdown.py:12-50](), [manuskript/exporter/manuskript/HTML.py:18-90](), [manuskript/exporter/manuskript/__init__.py:14-28]()

---

## Pandoc Export Pipeline

`pandocExporter` wraps the external `pandoc` binary. All pandoc-based formats inherit from `abstractPlainText`, which in turn inherits from the Manuskript-native `markdown` class.

**Diagram: Pandoc Export Pipeline**

```mermaid
flowchart TD
    settingsWidget["pandocSettings.runnableSettings()\n→ list of CLI args"]
    srcMethod["abstractPlainText.src(settingsWidget)\n→ calls markdown.output() for Markdown source"]
    convertMethod["pandocExporter.convert(src, args, outputfile)\n→ subprocess.Popen(pandoc ...)"]
    stdin["src encoded as UTF-8\n→ pandoc stdin"]
    stdout["pandoc stdout\n→ decoded UTF-8 output string"]
    outputfile["--output=filename\n(for binary formats)"]
    metadataInject["--variable=title:...\n--variable=author:...\n--metadata=title:...\n(from mdlFlatData)"]

    settingsWidget --> convertMethod
    srcMethod --> convertMethod
    metadataInject --> convertMethod
    convertMethod --> stdin
    stdin --> stdout
    convertMethod --> outputfile
```

`pandocExporter.convert()` in [manuskript/exporter/pandoc/__init__.py:52-114]() handles:
1. Building the argument list from `runnableSettings()` output
2. Injecting `--variable=` arguments for title, subtitle, author, etc. from `mdlFlatData`
3. Always appending `--metadata=title:` to satisfy pandoc ≥ 2.x requirements
4. Piping the Markdown source string to `stdin`
5. Logging stderr as WARNING or ERROR depending on the return code

### Pandoc Format Classes

| Class | Module | `toFormat` | Inherits |
|---|---|---|---|
| `markdown` | `pandoc/plainText.py` | `markdown` | `abstractPlainText` |
| `reST` | `pandoc/plainText.py` | `rst` | `abstractPlainText` |
| `latex` | `pandoc/plainText.py` | `latex` | `abstractPlainText` |
| `OPML` | `pandoc/plainText.py` | `opml` | `abstractPlainText` |
| `HTML` | `pandoc/HTML.py` | `html` | `abstractPlainText` |
| `ePub` | `pandoc/outputFormats.py` | `epub` | `abstractOutput` |
| `OpenDocument` | `pandoc/outputFormats.py` | `odt` | `abstractOutput` |
| `DocX` | `pandoc/outputFormats.py` | `docx` | `abstractOutput` |
| `PDF` | `pandoc/PDF.py` | `pdf` (via `latex`) | `abstractOutput` |

`abstractPlainText` formats use a `QPlainTextEdit` preview widget and return a string from `output()`. `abstractOutput` formats write directly to a file; their `requires["Preview"]` is `False` by default.

`PDF` is a special case: its `output()` removes `--to=pdf` and substitutes `--to=latex`, then passes an `outputfile` path so pandoc writes the PDF directly to disk. Preview uses `PDFViewer`.

Sources: [manuskript/exporter/pandoc/__init__.py:19-114](), [manuskript/exporter/pandoc/abstractPlainText.py:16-63](), [manuskript/exporter/pandoc/abstractOutput.py:6-24](), [manuskript/exporter/pandoc/outputFormats.py:1-39](), [manuskript/exporter/pandoc/plainText.py:1-55](), [manuskript/exporter/pandoc/PDF.py:14-52]()

---

## pandocSettings and pandocSetting

`pandocSettings` (in [manuskript/exporter/pandoc/abstractPlainText.py:149-405]()) is the settings widget used by all pandoc formats. It extends `markdownSettings` and adds a `Pandoc` section to the `toolBox`.

Each option is described by a `pandocSetting` instance, which carries:

| Attribute | Purpose |
|---|---|
| `arg` | The CLI flag string (e.g., `--standalone`). Prefix `EXT` signals a format extension rather than a flag. |
| `type` | Widget type: `checkbox`, `number`, or `combo` |
| `formats` | Space-separated list of format names this setting applies to (empty = all) |
| `minVersion` / `maxVersion` | Pandoc version range for the setting. Incompatible settings are dropped at construction time. |
| `specific` | If `True`, placed in the "Custom settings for {format}" group |
| `toc` | If `True`, placed in the "Table of Content" group |

`runnableSettings()` in [manuskript/exporter/pandoc/abstractPlainText.py:362-405]() converts the widget state into a list of CLI argument strings, including format extension handling (e.g., disabling `yaml_metadata_block`, enabling `hard_line_breaks`).

Sources: [manuskript/exporter/pandoc/abstractPlainText.py:91-148](), [manuskript/exporter/pandoc/abstractPlainText.py:149-405]()

---

## PDF Preview

`PDFViewer` in [manuskript/ui/views/PDFViewer.py:1-57]() provides an in-app PDF preview. It adapts to whichever Qt web engine is available:

| Engine | Class Used |
|---|---|
| `QtWebKit` | `PDFViewer(QWebView)` |
| `QtWebEngine` | `PDFViewer(QWebEngineView)` |
| Neither | `PDFViewer(QLabel)` with a "no web engine" message |

In all cases, `loadPDF(filename)` loads the file through the bundled `pdf.js` viewer at `libs/pdf.js/web/viewer.html` via a local `file://` URL.

Sources: [manuskript/ui/views/PDFViewer.py:1-57](), [manuskript/exporter/pandoc/PDF.py:43-52]()

---

## Adding a New Export Format

To add a new format to the built-in exporter:

1. Subclass `plainText` (or `markdown`) in `manuskript/exporter/manuskript/`.
2. Set `name`, `icon`, `exportVarName`, `exportFilter`, `exportDefaultSuffix`, and `requires`.
3. Override `output()`, `settingsWidget()`, and `previewWidget()` as needed.
4. Append an instance to `manuskriptExporter.exportTo` in [manuskript/exporter/manuskript/__init__.py:18-23]().

To add a new Pandoc output format:

1. Subclass `abstractPlainText` (for text output) or `abstractOutput` (for binary/file output).
2. Set `toFormat` to the pandoc `--to=` value, plus the other metadata attributes.
3. Append an instance to `pandocExporter.exportTo` in [manuskript/exporter/pandoc/__init__.py:33-43]().

Sources: [manuskript/exporter/manuskript/__init__.py:14-28](), [manuskript/exporter/pandoc/__init__.py:30-43](), [manuskript/exporter/pandoc/abstractOutput.py:6-24]()

---

# Page: Built-in Exporters

# Built-in Exporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/exporter/basic.py
- manuskript/exporter/manuskript/HTML.py
- manuskript/exporter/manuskript/__init__.py
- manuskript/exporter/manuskript/markdown.py
- manuskript/exporter/manuskript/plainText.py
- manuskript/functions/spellchecker.py
- manuskript/ui/exporters/exporter.py
- manuskript/ui/exporters/manuskript/plainTextSettings.py
- manuskript/ui/exporters/manuskript/plainTextSettings_ui.py
- manuskript/ui/exporters/manuskript/plainTextSettings_ui.ui

</details>



This page covers Manuskript's native export pipeline: the `exporterDialog` UI, the `basicExporter` and `basicFormat` base classes, the `manuskriptExporter` exporter, and its three format implementations — `plainText`, `markdown`, and `HTML`. Settings persistence and the text transformation pipeline are also covered here.

For the Pandoc-based export pipeline (PDF, ePub, DocX, ODT, etc.), see [Pandoc Exporters](#8.2).

---

## Overview

The built-in export system is organized into two layers:

- **Exporter**: a named group of formats (e.g. "Manuskript"). Implemented by subclassing `basicExporter`.
- **Format**: a single output type within an exporter (e.g. "Plain Text"). Implemented by subclassing `basicFormat`.

The `exporterDialog` UI presents all registered exporters and their formats in a dropdown. Selecting a format loads its settings widget and preview widget into the dialog.

**Architecture diagram — built-in export pipeline:**

```mermaid
graph TD
  subgraph "UI Layer"
    exporterDialog["exporterDialog\n(manuskript/ui/exporters/exporter.py)"]
    exporterSettings["exporterSettings\n(plainTextSettings.py)"]
    previewWidget["QPlainTextEdit / QTabWidget\n(previewWidget)"]
  end

  subgraph "Exporter Layer"
    manuskriptExporter["manuskriptExporter\n(manuskript/exporter/manuskript/__init__.py)"]
    basicExporter["basicExporter\n(manuskript/exporter/basic.py)"]
  end

  subgraph "Format Layer"
    basicFormat["basicFormat\n(manuskript/exporter/basic.py)"]
    plainText["plainText\n(manuskript/exporter/manuskript/plainText.py)"]
    markdown["markdown\n(manuskript/exporter/manuskript/markdown.py)"]
    HTML["HTML\n(manuskript/exporter/manuskript/HTML.py)"]
  end

  subgraph "Data Layer"
    outlineModel["outlineModel\n(mdlOutline)"]
    outlineItem["outlineItem"]
  end

  exporterDialog --> manuskriptExporter
  manuskriptExporter --> basicExporter
  manuskriptExporter --> plainText
  manuskriptExporter --> markdown
  manuskriptExporter --> HTML

  plainText --> basicFormat
  markdown --> plainText
  HTML --> markdown

  exporterDialog --> exporterSettings
  exporterDialog --> previewWidget
  exporterSettings --> exporterDialog

  plainText --> outlineModel
  outlineModel --> outlineItem
```

Sources: [manuskript/exporter/basic.py:16-139](), [manuskript/exporter/manuskript/__init__.py:1-28](), [manuskript/ui/exporters/exporter.py:1-156]()

---

## exporterDialog

`exporterDialog` ([manuskript/ui/exporters/exporter.py:17-156]()) is a `QWidget` subclass that serves as the top-level export UI.

**Initialization sequence:**

1. `populateExportList()` iterates `exporter.exporters` and fills `cmbExporters` with group headers (one per exporter) and sub-items (one per format). Formats marked `implemented = False` are shown disabled.
2. `cmbExporters.currentIndexChanged` → `updateUi()` instantiates the selected format's `settingsWidget()` and `previewWidget()` and inserts them into `grpSettings` and `grpPreview`.
3. **Preview** button → `F.preview(settingsWidget, previewWidget)`
4. **Export** button → `F.export(settingsWidget)`

`getSelectedExporter()` ([manuskript/ui/exporters/exporter.py:113-127]()) resolves the currently selected `(basicExporter, basicFormat)` pair by matching names against the registered exporter list.

Sources: [manuskript/ui/exporters/exporter.py:17-156]()

---

## Base Classes

### `basicExporter`

Defined in [manuskript/exporter/basic.py:16-66]().

| Attribute / Method | Purpose |
|---|---|
| `name` | Display name of the exporter group |
| `exportTo` | List of `basicFormat` instances this exporter provides |
| `cmd` | Shell command to detect/run (used by Pandoc subclasses; empty for Manuskript exporter) |
| `customPath` | Overridable path to the binary, stored in `QSettings` |
| `isValid()` | Returns `2` if `cmd` is on PATH, `1` if `customPath` exists, `0` otherwise |
| `getFormatByName(name)` | Finds a format object in `exportTo` by name |
| `run(args)` | Executes the command (not used by Manuskript-native formats) |

`basicExporter.__init__` reads `Exporters/{name}_customPath` from `QSettings` on construction.

### `basicFormat`

Defined in [manuskript/exporter/basic.py:83-139]().

| Attribute / Method | Purpose |
|---|---|
| `implemented` | `False` by default; set to `True` in concrete subclasses |
| `requires` | Dict `{"Settings": bool, "Preview": bool}` controlling which panels the dialog shows |
| `settingsWidget()` | Returns the settings `QWidget` for this format |
| `previewWidget()` | Returns the preview `QWidget` for this format |
| `preview(settingsWidget, previewWidget)` | Renders output into the preview widget |
| `export(settingsWidget)` | Writes output to a file |
| `isValid()` | Always `True` for built-in formats (no external binary needed) |
| `shortcodes()` / `escapes()` / `descapes()` | Utility for encoding `\n` in settings text fields |

Sources: [manuskript/exporter/basic.py:16-139]()

---

## manuskriptExporter

`manuskriptExporter` ([manuskript/exporter/manuskript/__init__.py:14-28]()) registers the three built-in formats:

```
exportTo = [
    plainText(),
    markdown(),
    HTML(),
    basicFormat("OPML", icon="text-x-opml+xml")   # stub, not implemented
]
```

`isValid()` unconditionally returns `True` — no external tools are required.

Sources: [manuskript/exporter/manuskript/__init__.py:14-28]()

---

## Format Implementations

### Class hierarchy

```mermaid
classDiagram
  class basicFormat {
    +implemented: bool
    +requires: dict
    +settingsWidget()
    +previewWidget()
    +preview(settingsWidget, previewWidget)
    +export(settingsWidget)
    +isValid()
  }

  class plainText {
    +name: str
    +exportVarName: str
    +exportFilter: str
    +exportDefaultSuffix: str
    +output(settingsWidget) str
    +concatenate(item, settings) str
    +processTitle(text, level, settings) str
    +processText(content, settings) str
    +getExportFilename(settingsWidget) str
    +preview(settingsWidget, previewWidget)
    +export(settingsWidget)
  }

  class markdown {
    +processTitle(text, level, settings) str
    +preparesTextEditViewMarkdown(view, settings)
    +preview(settingsWidget, previewWidget)
  }

  class HTML {
    +output(settingsWidget) str
    +preview(settingsWidget, previewWidget)
    +isValid() bool
  }

  basicFormat <|-- plainText
  plainText <|-- markdown
  markdown <|-- HTML
```

Sources: [manuskript/exporter/manuskript/plainText.py:16-219](), [manuskript/exporter/manuskript/markdown.py:12-76](), [manuskript/exporter/manuskript/HTML.py:18-89]()

---

### `plainText`

[manuskript/exporter/manuskript/plainText.py:16-219]()

The core of the built-in export pipeline. All other format classes inherit from it.

**`output(settingsWidget)`** ([manuskript/exporter/manuskript/plainText.py:46-53]()) calls `self.concatenate(mainWindow().mdlOutline.rootItem, settings)` and returns the complete string. Regex errors from custom transformations produce a warning dialog.

**`concatenate(item, settings)`** ([manuskript/exporter/manuskript/plainText.py:122-179]()) recursively walks the `outlineItem` tree:

1. Skips items where `item.compile()` is `False` (unless `IgnoreCompile` is set).
2. For folders: optionally emits the title via `processTitle()`.
3. For text items: optionally emits the title and body text via `processTitle()` / `processText()`.
4. Inserts separators between sibling items based on the type transition (FF, TT, FT, TF).

**`processTitle(text, level, settings)`** ([manuskript/exporter/manuskript/plainText.py:181-182]()) returns `text + "\n"`. Overridden in `markdown` to emit `#` headers.

**`processText(content, settings)`** ([manuskript/exporter/manuskript/plainText.py:184-219]()) applies the transformations configured in settings:

| Transform key | Action |
|---|---|
| `Dash` | Replace `---` with `—` |
| `Ellipse` | Replace `...` with `…` |
| `Spaces` | Collapse multiple spaces into one |
| `DoubleQuotes` | Replace `"…"` with the selected quote style |
| `SingleQuote` | Replace `'…'` with the selected quote style |
| `Custom` | User-defined string/regex replacement table |

Quote and custom replacements are reduced to `re.sub` calls. If a regex in `Custom` is malformed, `output()` catches `re.error` and displays a warning.

**`export(settingsWidget)`** ([manuskript/exporter/manuskript/plainText.py:86-100]()) opens a `getSaveFileNameWithSuffix` dialog, then writes the output as UTF-8 with `\n` newlines.

---

### `markdown`

[manuskript/exporter/manuskript/markdown.py:12-50]()

Subclass of `plainText`. The only behavioral change is `processTitle`:

```
def processTitle(self, text, level, settings):
    return "{} {}\n".format("#" * (level + 1), text)
```

Level 0 (top of outline) produces `# Title`, level 1 produces `## Title`, etc.

`preview()` optionally activates `MMDHighlighter` on the preview widget based on the `MarkdownHighlighter` setting.

---

### `HTML`

[manuskript/exporter/manuskript/HTML.py:18-89]()

Subclass of `markdown`. Requires the Python `markdown` package (`import markdown as MD`). `isValid()` returns `False` if the package is absent, hiding this format from the dialog.

**`output(settingsWidget)`** calls `markdown.output()` to get Markdown text, then passes it through `MD.markdown()` to produce HTML.

**`previewWidget()`** returns a `QTabWidget` with three tabs:
1. Markdown source (`QPlainTextEdit`)
2. HTML source (`QPlainTextEdit`)
3. Rendered HTML output (`webView` if available, fallback `QTextEdit`)

---

## Settings Widget: `exporterSettings`

[manuskript/ui/exporters/manuskript/plainTextSettings.py:15-421]()

`exporterSettings` is a `QWidget` built from `Ui_exporterSettings` ([manuskript/ui/exporters/manuskript/plainTextSettings_ui.py]()), using a `QToolBox` with four pages:

| Tab | Widget(s) | Purpose |
|---|---|---|
| **Content** | `tblContent`, `chkContentMore`, `grpContentFilters` | Which item types and levels to include; label/status filters |
| **Separations** | `cmbSepFF/TT/FT/TF`, `txtSep*` | Separator strings between item-type transitions |
| **Transformations** | `chkTransEllipse`, `chkTransDash`, quote combos, `tblReplacements` | Typographic and custom replacements |
| **Preview** | `cmbPreviewFont`, `spnPreviewSize` | Font used in the preview pane |

**Settings persistence** is handled by `loadSettings()` / `writeSettings()` / `getSettings()`:

- `getSettingsPath()` returns `<writablePath>/exporter.ini`.
- Settings are serialized as JSON with `json.dump(..., indent=4, sort_keys=True)`.
- `getSettings()` reads from the UI and returns the settings dict; `updateFromSettings()` pushes a loaded dict back to the UI.

**`markdownSettings`** ([manuskript/exporter/manuskript/markdown.py:52-76]()) is a subclass of `exporterSettings` that appends a "Markdown" group box with a `chkMarkdownHighlighter` checkbox to the Preview tab.

---

## Settings Dictionary Structure

The settings dict passed around between `exporterSettings`, `plainText.output()`, and `plainText.concatenate()` has this structure:

```python
{
  "Content": {
    "More": bool,          # simple vs. per-level granularity
    "FolderTitle": bool | list[bool],
    "TextTitle":   bool | list[bool],
    "TextText":    bool | list[bool],
    "IgnoreCompile": bool,
    "Parent": bool,
    "Labels": bool,
    "Status": bool
  },
  "Separator": {
    "FF": str,   # folder → folder
    "TT": str,   # text → text
    "FT": str,   # folder → text
    "TF": str    # text → folder
  },
  "Transform": {
    "Dash": bool,
    "Ellipse": bool,
    "Spaces": bool,
    "DoubleQuotes": str | False,
    "SingleQuote":  str | False,
    "Custom": [[enabled, A, B, isRegex], ...]
  },
  "Preview": {
    "PreviewFont": str,           # QFont.toString() format
    "MarkdownHighlighter": bool   # markdown/HTML only
  },
  "Output": {
    "lastPlainText": str,         # last chosen filename per format
    "lastManuskriptMarkdown": str,
    "lastManuskriptHTML": str
  }
}
```

Sources: [manuskript/ui/exporters/manuskript/plainTextSettings.py:223-297](), [manuskript/exporter/manuskript/plainText.py:46-219]()

---

## End-to-End Export Flow

**Export flow diagram:**

```mermaid
sequenceDiagram
  participant User
  participant exporterDialog
  participant plainText_format as "plainText (format)"
  participant exporterSettings as "exporterSettings (settingsWidget)"
  participant outlineModel as "mdlOutline (outlineModel)"

  User->>exporterDialog: "Select format from cmbExporters"
  exporterDialog->>plainText_format: "settingsWidget()"
  plainText_format-->>exporterDialog: "exporterSettings instance"
  exporterDialog->>plainText_format: "previewWidget()"
  plainText_format-->>exporterDialog: "QPlainTextEdit instance"

  User->>exporterDialog: "Click Preview"
  exporterDialog->>plainText_format: "preview(settingsWidget, previewWidget)"
  plainText_format->>exporterSettings: "writeSettings()"
  plainText_format->>plainText_format: "output(settingsWidget)"
  plainText_format->>outlineModel: "rootItem"
  outlineModel-->>plainText_format: "outlineItem tree"
  plainText_format->>plainText_format: "concatenate(rootItem, settings)"
  plainText_format-->>exporterDialog: "plain text string"
  exporterDialog->>User: "Text shown in previewWidget"

  User->>exporterDialog: "Click Export"
  exporterDialog->>plainText_format: "export(settingsWidget)"
  plainText_format->>plainText_format: "getExportFilename(settingsWidget)"
  plainText_format->>User: "Save file dialog"
  User-->>plainText_format: "filename"
  plainText_format->>plainText_format: "output(settingsWidget)"
  plainText_format->>plainText_format: "open(filename, 'wt')"
```

Sources: [manuskript/ui/exporters/exporter.py:97-107](), [manuskript/exporter/manuskript/plainText.py:86-113]()

---

## Content Selection Logic

The `tblContent` widget in the **Content** tab controls inclusion per item type. When `chkContentMore` (`"I need more granularity"`) is unchecked, there are two rows:

| Row | Columns |
|---|---|
| Folder | Title |
| Text | Title, Text |

When checked, the table expands to one row per outline depth level (populated via `outlineModel.maxLevel()`), with separate folder and text sections. This maps directly to the `More`, `FolderTitle`, `TextTitle`, and `TextText` fields in `settings["Content"]`.

The **Filters** collapsible group (`grpContentFilters`) exposes `IgnoreCompile`, parent selection, labels, and status filters. These are partially implemented — `IgnoreCompile` is respected by `concatenate()`; label/status filtering is noted as not fully implemented.

Sources: [manuskript/ui/exporters/manuskript/plainTextSettings.py:318-353](), [manuskript/exporter/manuskript/plainText.py:122-150]()

---

# Page: Pandoc Exporters

# Pandoc Exporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/exporter/pandoc/HTML.py
- manuskript/exporter/pandoc/PDF.py
- manuskript/exporter/pandoc/__init__.py
- manuskript/exporter/pandoc/abstractOutput.py
- manuskript/exporter/pandoc/abstractPlainText.py
- manuskript/exporter/pandoc/outputFormats.py
- manuskript/exporter/pandoc/plainText.py
- manuskript/ui/views/PDFViewer.py

</details>



This page documents the Pandoc-based export pipeline in Manuskript: the `pandocExporter` class, how the `convert()` method shells out to the `pandoc` binary, the class hierarchy for output formats, the `pandocSettings` configuration widget, and the `PDFViewer` preview component.

For the built-in (non-Pandoc) exporters such as plainText, HTML, and Markdown, see [Built-in Exporters](#8.1). For the overall export system architecture, see [Exporting Content](#8).

---

## Overview

The Pandoc export pipeline converts a Manuskript project's content to a wide variety of output formats by delegating the actual conversion to the external `pandoc` binary. Manuskript assembles the document as Markdown, passes it to `pandoc` via stdin, and collects the output. Each output format is represented by a dedicated class that supplies format-specific pandoc arguments and a matching settings/preview widget.

All Pandoc format classes live under `manuskript/exporter/pandoc/`.

---

## Class Hierarchy

**Diagram: Pandoc Exporter Class Hierarchy**

```mermaid
classDiagram
    class basicExporter {
        +name
        +isValid()
        +run()
    }
    class pandocExporter {
        +name = "Pandoc"
        +cmd = "pandoc"
        +exportTo[]
        +version()
        +convert(src, args, outputfile)
    }
    class abstractPlainText {
        +name
        +toFormat
        +exportVarName
        +settingsWidget()
        +src(settingsWidget)
        +output(settingsWidget, outputfile)
        +preview(settingsWidget, previewWidget)
    }
    class abstractOutput {
        +requires
        +export(settingsWidget)
    }
    class markdown_pandoc["markdown (pandoc)"] {
        +toFormat = "markdown"
    }
    class reST {
        +toFormat = "rst"
    }
    class latex {
        +toFormat = "latex"
    }
    class OPML {
        +toFormat = "opml"
    }
    class HTML_pandoc["HTML (pandoc)"] {
        +toFormat = "html"
        +previewWidget()
        +preview()
    }
    class ePub {
        +toFormat = "epub"
    }
    class OpenDocument {
        +toFormat = "odt"
    }
    class DocX {
        +toFormat = "docx"
    }
    class PDF {
        +toFormat = "pdf"
        +isValid()
        +output()
        +previewWidget()
        +preview()
    }

    basicExporter <|-- pandocExporter
    abstractPlainText <|-- abstractOutput
    abstractPlainText <|-- markdown_pandoc
    abstractPlainText <|-- reST
    abstractPlainText <|-- latex
    abstractPlainText <|-- OPML
    abstractPlainText <|-- HTML_pandoc
    abstractOutput <|-- ePub
    abstractOutput <|-- OpenDocument
    abstractOutput <|-- DocX
    abstractOutput <|-- PDF
```

Sources: [manuskript/exporter/pandoc/__init__.py:1-44](), [manuskript/exporter/pandoc/abstractPlainText.py:16-63](), [manuskript/exporter/pandoc/abstractOutput.py:1-24](), [manuskript/exporter/pandoc/plainText.py:1-55](), [manuskript/exporter/pandoc/outputFormats.py:1-39](), [manuskript/exporter/pandoc/PDF.py:1-53](), [manuskript/exporter/pandoc/HTML.py:1-51]()

---

## `pandocExporter`

Defined in [manuskript/exporter/pandoc/__init__.py:19-114](), `pandocExporter` extends `basicExporter` and acts as the top-level container for all Pandoc-based formats.

**Key attributes:**

| Attribute | Value |
|-----------|-------|
| `name` | `"Pandoc"` |
| `cmd` | `"pandoc"` |
| `absentTip` | Install message shown when pandoc is not found |
| `absentURL` | `http://pandoc.org/installing.html` |

On construction, `pandocExporter.__init__()` populates `self.exportTo` with one instance of every supported format class:

```
markdown, latex, HTML, ePub, OpenDocument, DocX, PDF, reST, OPML
```

### `version()`

[manuskript/exporter/pandoc/__init__.py:45-50]()

Calls `self.run(["--version"])` and returns the first line of the output. Used by `pandocSettings` to detect which command-line flags are available for the installed pandoc version.

### `convert()`

[manuskript/exporter/pandoc/__init__.py:52-114]()

This is the core method that invokes pandoc. It:

1. Selects the pandoc binary path (from `self.cmd` if system-found, or `self.customPath` if user-specified).
2. Appends `--output=<file>` when an output file path is provided.
3. Reads project metadata from `mainWindow().mdlFlatData` and injects `--variable=` and `--metadata=` flags for title, subtitle, author, and other fields.
4. Opens a `subprocess.Popen` with `stdin=PIPE`, `stdout=PIPE`, `stderr=PIPE`.
5. Encodes the Markdown source to UTF-8 and sends it via `p.communicate(src)`.
6. On non-zero return code, logs the error and shows a `QMessageBox.critical` dialog.
7. Returns decoded stdout on success, `None` on failure.

**Diagram: `convert()` Data Flow**

```mermaid
sequenceDiagram
    participant FmtClass as "abstractPlainText.output()"
    participant PandocExp as "pandocExporter.convert()"
    participant MdlFlatData as "mdlFlatData (project metadata)"
    participant Subprocess as "subprocess.Popen (pandoc binary)"

    FmtClass->>PandocExp: "src (markdown text), args, outputfile"
    PandocExp->>MdlFlatData: "read title, author, subtitle..."
    PandocExp->>PandocExp: "build args list with --variable=, --metadata="
    PandocExp->>Subprocess: "Popen([pandoc, ...args], stdin=PIPE)"
    Subprocess-->>PandocExp: "stdout, stderr"
    PandocExp-->>FmtClass: "decoded stdout or None"
```

Sources: [manuskript/exporter/pandoc/__init__.py:52-114]()

---

## `abstractPlainText`

Defined in [manuskript/exporter/pandoc/abstractPlainText.py:16-63](), this is the base class for all Pandoc output formats. It extends the built-in `markdown` class (from `manuskript.exporter.manuskript.markdown`) to gain access to the Markdown rendering pipeline.

**Class-level attributes that subclasses must set:**

| Attribute | Purpose |
|-----------|---------|
| `name` | Display name in the exporter dialog |
| `toFormat` | Pandoc `--to=` argument value |
| `exportVarName` | Settings key for storing the last export path |
| `icon` | XDG icon name |
| `exportFilter` | File dialog filter string |
| `exportDefaultSuffix` | Default file extension |

**Key methods:**

- `settingsWidget()` — Instantiates a `pandocSettings` widget, parsing the pandoc version string to pass `majorVersion` and `minorVersion`.
- `src(settingsWidget)` — Delegates to `markdown.output()` to render the project content as Markdown text.
- `output(settingsWidget, outputfile=None)` — Calls `settingsWidget.runnableSettings()` to get CLI args, then calls `self.exporter.convert(src, args, outputfile)`.
- `preview(settingsWidget, previewWidget)` — Calls `output()` and sets result as plain text in the preview widget.

Sources: [manuskript/exporter/pandoc/abstractPlainText.py:16-63]()

---

## `abstractOutput`

Defined in [manuskript/exporter/pandoc/abstractOutput.py:6-24](), this subclass of `abstractPlainText` is used for binary/file-only output formats (ePub, ODT, DocX) that cannot show a live preview.

It overrides `requires` to disable the preview panel:

```python
requires = {
    "Settings": True,
    "Preview": False,
}
```

It adds an `export(settingsWidget)` method that calls `self.getExportFilename()` and then `self.output(settingsWidget, outputfile=filename)`.

Sources: [manuskript/exporter/pandoc/abstractOutput.py:1-24]()

---

## Supported Output Formats

**Diagram: Format Classes and Their Source Files**

```mermaid
graph LR
    subgraph plainText_py["plainText.py"]
        markdown_cls["markdown\ntoFormat=markdown"]
        reST_cls["reST\ntoFormat=rst"]
        latex_cls["latex\ntoFormat=latex"]
        OPML_cls["OPML\ntoFormat=opml"]
    end
    subgraph HTML_py["HTML.py"]
        HTML_cls["HTML\ntoFormat=html"]
    end
    subgraph outputFormats_py["outputFormats.py"]
        ePub_cls["ePub\ntoFormat=epub"]
        ODT_cls["OpenDocument\ntoFormat=odt"]
        DocX_cls["DocX\ntoFormat=docx"]
    end
    subgraph PDF_py["PDF.py"]
        PDF_cls["PDF\ntoFormat=pdf"]
    end
```

| Class | File | `toFormat` | Base Class | Preview? |
|-------|------|------------|------------|---------|
| `markdown` | `plainText.py` | `markdown` | `abstractPlainText` | Plain text |
| `reST` | `plainText.py` | `rst` | `abstractPlainText` | Plain text |
| `latex` | `plainText.py` | `latex` | `abstractPlainText` | Plain text |
| `OPML` | `plainText.py` | `opml` | `abstractPlainText` | Plain text |
| `HTML` | `HTML.py` | `html` | `abstractPlainText` | Source / raw HTML / rendered |
| `ePub` | `outputFormats.py` | `epub` | `abstractOutput` | None |
| `OpenDocument` | `outputFormats.py` | `odt` | `abstractOutput` | None |
| `DocX` | `outputFormats.py` | `docx` | `abstractOutput` | None |
| `PDF` | `PDF.py` | `pdf` (→ `latex`) | `abstractOutput` | `PDFViewer` |

Sources: [manuskript/exporter/pandoc/plainText.py:1-55](), [manuskript/exporter/pandoc/HTML.py:1-51](), [manuskript/exporter/pandoc/outputFormats.py:1-39](), [manuskript/exporter/pandoc/PDF.py:1-53]()

---

## `PDF` Format

The `PDF` class in [manuskript/exporter/pandoc/PDF.py:14-53]() has special behavior:

- `isValid()` — Checks for `pdflatex` or `xelatex` on `PATH` using `shutil.which`. PDF export requires a LaTeX installation independent of pandoc.
- `output()` — Removes `--to=pdf` from the args and substitutes `--to=latex`, then calls `self.exporter.convert()` with an output file path. Pandoc uses LaTeX internally to produce the PDF.
- `preview()` — Writes output to a temp file via `tempFile("msk_pdfpreview.pdf")`, then calls `previewWidget.loadPDF(filename)`.
- `previewWidget()` — Returns a `PDFViewer` instance.

Sources: [manuskript/exporter/pandoc/PDF.py:1-53]()

---

## `HTML` Format

The `HTML` class in [manuskript/exporter/pandoc/HTML.py:13-51]() provides a three-panel preview widget (inherited from `manuskript.exporter.manuskript.HTML`):

- Panel 0: The Markdown source (with highlighting)
- Panel 1: The raw HTML output as plain text
- Panel 2: The rendered HTML (via `QTextEdit.setHtml()` or a web view depending on the widget type)

Sources: [manuskript/exporter/pandoc/HTML.py:1-51]()

---

## `pandocSettings` Widget

Defined in [manuskript/exporter/pandoc/abstractPlainText.py:149-405](), `pandocSettings` extends `markdownSettings` (the built-in markdown settings widget) and adds a "Pandoc" tool box page with three collapsible group boxes:

| Group | Label | Contents |
|-------|-------|----------|
| `grpPandocGeneral` | "General" | Settings applicable to all formats |
| `grpPandocSpecific` | "Custom settings for {format}" | Format-specific settings |
| `grpPandocTOC` | "Table of Content" | TOC-related settings |

Settings are instances of `pandocSetting`, filtered by the active `toFormat` and the detected pandoc version. The group a setting goes into is determined by its `toc` and `specific` flags.

### `pandocSetting`

[manuskript/exporter/pandoc/abstractPlainText.py:91-146]()

Each setting in `pandocSettings.settingsList` is a `pandocSetting` instance with these properties:

| Property | Purpose |
|----------|---------|
| `arg` | The pandoc CLI flag (or `EXT-...` for Markdown extensions) |
| `type` | Widget type: `"checkbox"`, `"number"`, or `"combo"` |
| `formats` | Space-separated list of format names this setting applies to (empty = all) |
| `default` | Default widget value |
| `minVersion` / `maxVersion` | Pandoc version range for compatibility gating |
| `specific` | If `True`, placed in the format-specific group |
| `toc` | If `True`, placed in the TOC group |

The `"html"` shorthand in `formats` is automatically expanded to include `slidy`, `dzslides`, `revealjs`, `slideous`, `s5`, and `html5`.

Settings whose `arg` starts with `EXT` are not passed as CLI flags — they modify the `--from=markdown+...` extension string instead.

### Defined Settings

| Setting Key | Pandoc Flag | Formats | Type | Version |
|-------------|-------------|---------|------|---------|
| `standalone` | `--standalone` | all | checkbox | all |
| `TOC` | `--toc` | all | checkbox | all |
| `TOC-depth` | `--toc-depth=` | all | number | ≥1.10 |
| `smart` | `--smart` | all | checkbox | ≤1.19.2.4 |
| `normalize` | `--normalize` | all | checkbox | 1.8–1.19.2.4 |
| `base-header` | `--base-header-level=` | all | number | 1.5–2.7.3 |
| `shift-heading` | `--shift-heading-level-by=` | all | number | ≥2.8 |
| `disable-YAML` | `EXT-yaml_metadata_block` | all | checkbox | ≥1.12 |
| `hard-line-breaks` | `EXT-hard_line_block` | all | checkbox | ≥1.16 |
| `ref-link` | `--reference-links` | markdown, rst | checkbox | all |
| `atx` | `--atx-headers` | markdown, asciidoc | checkbox | 1.9–2.11.1 |
| `atx-heading` | `--markdown-headings=atx\|setext` | markdown, asciidoc | checkbox | ≥2.11.2 |
| `self-contained` | `--self-contained` | html | checkbox | ≥1.9 |
| `q-tags` | `--html-q-tags` | html | checkbox | ≥1.10 |
| `latex-engine` | `--latex-engine=` | pdf | combo | 1.9–1.19.2.4 |
| `pdf-engine` | `--pdf-engine=` | pdf | combo | ≥2.0 |
| `epub3` | `EXTepub3` | epub | checkbox | ≥1.10 |
| `latex-ps` | `--variable=papersize:` | pdf, latex | combo | ≥1.4 |
| `latex-fs` | `--variable=fontsize:` | pdf, latex | number | ≥1.4 |
| `latex-class` | `--variable=documentclass:` | pdf, latex | combo | ≥1.4 |
| `latex-ls` | `--variable=linestretch:` | pdf, latex | combo | ≥1.4 |

Sources: [manuskript/exporter/pandoc/abstractPlainText.py:91-231]()

### `runnableSettings()`

[manuskript/exporter/pandoc/abstractPlainText.py:362-405]()

Produces the final list of CLI arguments passed to `pandocExporter.convert()`:

1. Walks `EXT`-prefixed settings to build the Markdown extension string (e.g., `-yaml_metadata_block`, `+hard_line_breaks`).
2. Constructs `--from=markdown<extensions>` and `--to=<toFormat>` as the first two arguments.
3. Appends all active non-`EXT` settings as CLI flags.
4. Returns the complete list.

---

## `PDFViewer`

Defined in [manuskript/ui/views/PDFViewer.py:1-57](), `PDFViewer` renders a PDF file in the export preview panel using the bundled `pdf.js` library. It selects an implementation at import time based on which Qt web engine is available:

**Diagram: PDFViewer Implementation Selection**

```mermaid
graph TD
    import_time["Module import\n(webEngine detection)"]
    webkit["webEngine == QtWebKit"]
    webengine["webEngine == QtWebEngine"]
    fallback["No web engine"]

    PDFViewer_webkit["PDFViewer extends QWebView\n(QtWebKit)"]
    PDFViewer_engine["PDFViewer extends QWebEngineView\n(QtWebEngine)"]
    PDFViewer_label["PDFViewer extends QLabel\n(text-only fallback)"]

    import_time --> webkit --> PDFViewer_webkit
    import_time --> webengine --> PDFViewer_engine
    import_time --> fallback --> PDFViewer_label
```

All three implementations expose the same `loadPDF(pdf)` interface. The active PDF page is:

```
file://<appPath>/libs/pdf.js/web/viewer.html?file=<pdf_path>
```

The `LocalContentCanAccessFileUrls` setting is enabled so the viewer can load local files. The fallback `QLabel` implementation displays a message indicating no suitable web engine was found.

Sources: [manuskript/ui/views/PDFViewer.py:1-57](), [manuskript/exporter/pandoc/PDF.py:43-53]()

---

## End-to-End Export Flow

**Diagram: Pandoc Export Flow (e.g., PDF)**

```mermaid
sequenceDiagram
    participant Dialog as "exporterDialog"
    participant FmtPDF as "PDF.output()"
    participant APT as "abstractPlainText.src()"
    participant MskMD as "markdown.output() (manuskript)"
    participant PandocExp as "pandocExporter.convert()"
    participant PandocBin as "pandoc binary (subprocess)"

    Dialog->>FmtPDF: "export or preview"
    FmtPDF->>APT: "src(settingsWidget)"
    APT->>MskMD: "render project content as Markdown"
    MskMD-->>APT: "markdown string"
    APT-->>FmtPDF: "markdown string"
    FmtPDF->>FmtPDF: "runnableSettings() → CLI args list"
    FmtPDF->>PandocExp: "convert(src, args, outputfile)"
    PandocExp->>PandocBin: "Popen with stdin=markdown"
    PandocBin-->>PandocExp: "stdout (output bytes)"
    PandocExp-->>FmtPDF: "decoded output or None"
    FmtPDF-->>Dialog: "result / file written"
```

Sources: [manuskript/exporter/pandoc/__init__.py:52-114](), [manuskript/exporter/pandoc/abstractPlainText.py:42-63](), [manuskript/exporter/pandoc/PDF.py:36-53]()

---

# Page: Spellchecking

# Spellchecking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/functions/spellchecker.py
- manuskript/ui/exporters/manuskript/plainTextSettings.py
- manuskript/ui/exporters/manuskript/plainTextSettings_ui.py
- manuskript/ui/exporters/manuskript/plainTextSettings_ui.ui
- manuskript/ui/highlighters/MMDHighlighter.py
- manuskript/ui/highlighters/__init__.py
- manuskript/ui/highlighters/basicHighlighter.py
- manuskript/ui/highlighters/markdownEnums.py
- manuskript/ui/highlighters/markdownHighlighter.py
- manuskript/ui/highlighters/markdownTokenizer.py
- manuskript/ui/views/MDEditCompleter.py
- manuskript/ui/views/MDEditView.py
- manuskript/ui/views/textEditView.py

</details>



This page documents the spellchecking subsystem: the `Spellchecker` manager, the `BasicDictionary` abstract interface, all backend implementations, the supporting data types, and how spell checking is wired into the text editor and syntax highlighter. For information about how the text editor and highlighter work in general, see [Text Editing and Markdown Highlighting](#5.3).

---

## Overview

Spellchecking in Manuskript is built around a **pluggable backend** model. A single `Spellchecker` manager class acts as a registry and factory. Backend implementations — one per supported library — are registered at module load time. At runtime, `Spellchecker.getDictionary()` selects the appropriate backend, instantiates it, and caches it. The returned object is used directly by `textEditView` and `BasicHighlighter` to underline errors and present correction menus.

All implementation code lives in `manuskript/functions/spellchecker.py`. Integration with the editor is in `manuskript/ui/views/textEditView.py` and `manuskript/ui/highlighters/basicHighlighter.py`.

---

## Class Hierarchy

**Architecture: Class relationships in the spellchecking system**

```mermaid
classDiagram
    class Spellchecker {
        +dictionaries: dict
        +implementations: list
        +registerImplementation(impl)
        +isInstalled() bool
        +availableLibraries() list
        +availableDictionaries() OrderedDict
        +getDefaultDictionary() str
        +getDictionary(dictionary) BasicDictionary
        +normalizeDictName(lib, dictionary) str
    }

    class BasicDictionary {
        <<abstract>>
        +_lang: str
        +_customDict: set
        +checkText(text) list
        +isMisspelled(word) bool
        +getSuggestions(word) list
        +findSuggestions(text, start, end) list
        +isCustomWord(word) bool
        +addWord(word)
        +removeWord(word)
        +getCustomDictionaryPath() str
        +_saveCustomDict()
    }

    class EnchantDictionary {
        +_dict: enchant.DictWithPWL
        +isMisspelled(word) bool
        +getSuggestions(word) list
    }

    class PySpellcheckerDictionary {
        +_dict: SpellChecker
        +isMisspelled(word) bool
        +getSuggestions(word) list
    }

    class SymSpellDictionary {
        +CUSTOM_COUNT: int
        +DISTANCE: int
        +_dict: SymSpell
        +isMisspelled(word) bool
        +getSuggestions(word) list
        +getCachedDictionaryPath() str
    }

    class LanguageToolDictionary {
        +_tool: LanguageTool
        +_cache: dict
        +checkText(text) list
        +isMisspelled(word) bool
        +findSuggestions(text, start, end) list
    }

    class BasicMatch {
        +start: int
        +end: int
        +locqualityissuetype: str
        +replacements: list
        +msg: str
        +getWord(text) str
    }

    class LanguageToolCache {
        +_length: int
        +_matches: list
        +getMatches() list
        +update(tool, text)
    }

    BasicDictionary <|-- EnchantDictionary
    BasicDictionary <|-- PySpellcheckerDictionary
    BasicDictionary <|-- SymSpellDictionary
    BasicDictionary <|-- LanguageToolDictionary
    Spellchecker --> BasicDictionary : "getDictionary()"
    LanguageToolDictionary --> LanguageToolCache : "caches checks"
    BasicDictionary ..> BasicMatch : "checkText() returns"
    LanguageToolDictionary ..> BasicMatch : "checkText() returns"
```

Sources: [manuskript/functions/spellchecker.py:43-701]()

---

## The `Spellchecker` Manager

`Spellchecker` is a static-only class. It holds two class-level attributes:

| Attribute | Type | Purpose |
|---|---|---|
| `dictionaries` | `dict` | Cache of already-instantiated `BasicDictionary` objects, keyed by `"lib:name"` |
| `implementations` | `list` | Ordered list of registered `BasicDictionary` subclasses |

### Registration

Backends register themselves by calling `Spellchecker.registerImplementation(impl)` at module import time. The order of registration determines priority: the first installed library found wins when no library is explicitly specified.

[manuskript/functions/spellchecker.py:697-701]()

```
Spellchecker.registerImplementation(EnchantDictionary)         # priority 1
Spellchecker.registerImplementation(SymSpellDictionary)        # priority 2
Spellchecker.registerImplementation(PySpellcheckerDictionary)  # priority 3
Spellchecker.registerImplementation(LanguageToolDictionary)    # priority 4
```

### Dictionary Resolution

`getDictionary(dictionary)` accepts a string of the form `"LibraryName:locale"` (e.g., `"PyEnchant:en_US"`). If no library prefix is given, it assumes the first registered implementation. It returns a cached instance if one exists, otherwise instantiates the matching implementation and caches it.

[manuskript/functions/spellchecker.py:107-130]()

### Key Static Methods

| Method | Returns | Description |
|---|---|---|
| `isInstalled()` | `bool` | True if any registered implementation is available |
| `availableLibraries()` | `list[str]` | Names of all installed backends |
| `availableDictionaries()` | `OrderedDict` | Maps library name → list of available locale strings |
| `getDefaultDictionary()` | `str` | First available default, as `"lib:locale"` |
| `getLibraryURL(lib)` | `str` | URL for a given library name |
| `normalizeDictName(lib, name)` | `str` | Produces canonical `"lib:name"` cache key |

Sources: [manuskript/functions/spellchecker.py:43-130]()

---

## `BasicDictionary` — The Abstract Interface

All backends extend `BasicDictionary`. Subclasses must implement `getLibraryName()`, `isInstalled()`, `getDefaultDictionary()`, `availableDictionaries()`, `isMisspelled()`, and `getSuggestions()`.

### Custom Dictionary

`BasicDictionary.__init__` loads a per-language custom word list from a gzip-compressed JSON file at `getCustomDictionaryPath()`. This path resolves to `<writablePath>/resources/dictionaries/<LibraryName>/<lang>.json.gz`.

Words added via `addWord()` are stored in `self._customDict` (a `set`) and persisted via `_saveCustomDict()`. `isCustomWord(word)` checks `self._customDict` directly (case-insensitive).

[manuskript/functions/spellchecker.py:143-278]()

### `checkText(text)` — Core Spell Scan

`BasicDictionary.checkText` scans a block of text using the regex pattern `r'(?iu)((?:[^_\W]|\')+)[^A-Za-z0-9\']'` to extract word-like tokens. For each token, it calls `isMisspelled()`. False positives from leading apostrophes are filtered with a second pattern. Any misspelled, non-custom word produces a `BasicMatch` appended to the result list.

[manuskript/functions/spellchecker.py:188-230]()

### `findSuggestions(text, start, end)` — Position-Based Lookup

Used by the editor to check a specific text range (e.g., a word under the cursor). Returns a list of `BasicMatch` objects. The `LanguageToolDictionary` override additionally checks for overlapping LanguageTool matches across the whole text.

[manuskript/functions/spellchecker.py:238-248]()

---

## `BasicMatch` — Error Descriptor

Each error returned from `checkText` or `findSuggestions` is a `BasicMatch` instance.

| Field | Type | Description |
|---|---|---|
| `start` | `int` | Start index in the text string |
| `end` | `int` | End index in the text string |
| `locqualityissuetype` | `str` | Error category (e.g., `'misspelling'`, `'grammar'`, `'style'`) |
| `replacements` | `list[str]` | Suggested corrections |
| `msg` | `str` | Human-readable description (used for tooltips) |

The `locqualityissuetype` field mirrors the [ITS Issue Type](https://www.w3.org/TR/its20/#lqissue-typevalues) vocabulary used by LanguageTool. For the basic backends, this is always `'misspelling'`. LanguageTool matches map to a wider set of categories.

Sources: [manuskript/functions/spellchecker.py:132-141]()

---

## Backend Implementations

**Architecture: Backend selection and data flow**

```mermaid
flowchart TD
    caller["textEditView or BasicHighlighter"]
    manager["Spellchecker.getDictionary(dictionary)"]
    cache{"dictionaries cache hit?"}
    enchant["EnchantDictionary\n(pyenchant)"]
    symspell["SymSpellDictionary\n(symspellpy >= 6.3.8)"]
    pyspell["PySpellcheckerDictionary\n(pyspellchecker)"]
    lt["LanguageToolDictionary\n(language_tool_python + Java)"]
    result["BasicDictionary instance"]

    caller --> manager
    manager --> cache
    cache -- "yes" --> result
    cache -- "no" --> enchant
    cache -- "no" --> symspell
    cache -- "no" --> pyspell
    cache -- "no" --> lt
    enchant --> result
    symspell --> result
    pyspell --> result
    lt --> result
    result --> caller
```

Sources: [manuskript/functions/spellchecker.py:107-130]()

### `EnchantDictionary`

- **Library**: `pyenchant`
- **`isMisspelled`**: delegates to `enchant.DictWithPWL.check()`
- **`getSuggestions`**: delegates to `enchant.DictWithPWL.suggest()`
- **Custom dict**: uses Enchant's personal word list (PWL) mechanism; custom dict stored as a plain `.txt` file (not gzip), since Enchant manages the file itself
- **`isCustomWord`**: uses `self._dict.is_added()` rather than the in-memory set
- **`addWord` / `removeWord`**: calls `self._dict.add()` / `self._dict.remove()`

[manuskript/functions/spellchecker.py:281-340]()

### `PySpellcheckerDictionary`

- **Library**: `pyspellchecker`
- **Dictionaries**: reads bundled `*.json.gz` files from the `pyspellchecker` package's `resources/` folder; locale is the two-letter language code (e.g., `en`)
- **`isMisspelled`**: `len(self._dict.unknown([word])) > 0`
- **`getSuggestions`**: uses `self._dict.candidates(word)`, filtering out the input word itself
- **Custom words**: loaded via `self._dict.word_frequency.load_words()`

[manuskript/functions/spellchecker.py:342-401]()

### `SymSpellDictionary`

- **Library**: `symspellpy` (minimum version 6.3.8)
- **Algorithm**: Symmetric Delete spelling correction; `DISTANCE = 2`
- **Dictionary source**: builds from `pyspellchecker`'s JSON if available, serializes a cache to `<lang>.sym` via `save_pickle()` for fast subsequent loads
- **`isMisspelled`**: calls `self._dict.lookup(word, Verbosity.TOP)` and checks `distance == 0`; tries both lowercase and original case to handle proper nouns
- **`getSuggestions`**: uses `lookup_compound` and `lookup(Verbosity.CLOSEST)`, respects all-caps and initial-caps
- **`removeWord`**: uses `delete_dictionary_entry()` (added in symspellpy 6.3.8)

[manuskript/functions/spellchecker.py:402-502]()

### `LanguageToolDictionary`

- **Library**: `language_tool_python` (or the older `language_check`)
- **Requirement**: Java must be installed and on `PATH`; `isInstalled()` runs `os.system('java -version')` to verify
- **Capability**: full grammar and style checking, not just spelling. Returns matches with varied `locqualityissuetype` values
- **`checkText`**: caches results in `self._cache` keyed by `hash(text)`. Uses `LanguageToolCache`, which re-checks when text length changes. Filters custom words from misspelling matches
- **`findSuggestions`**: scans all cached matches for overlap with the requested `[start, end]` range
- **Shared tool**: `_tool` is a class-level `LanguageTool` instance shared across all `LanguageToolDictionary` instances

[manuskript/functions/spellchecker.py:504-694]()

### Backend Comparison

| Implementation | Library | Locale format | Grammar checking | Java required | Dictionary source |
|---|---|---|---|---|---|
| `EnchantDictionary` | `pyenchant` | `en_US` | No | No | System dictionaries |
| `SymSpellDictionary` | `symspellpy` | `en` | No | No | pyspellchecker JSON |
| `PySpellcheckerDictionary` | `pyspellchecker` | `en` | No | No | Bundled JSON.gz |
| `LanguageToolDictionary` | `language_tool_python` | `en-US` | Yes | Yes | LanguageTool server |

---

## Integration with `textEditView`

**Architecture: Spellcheck calls from textEditView**

```mermaid
sequenceDiagram
    participant TEV as "textEditView"
    participant SC as "Spellchecker"
    participant Dict as "BasicDictionary"
    participant BH as "BasicHighlighter"

    TEV->>SC: "getDictionary(currentDict)"
    SC-->>TEV: "self._dict (BasicDictionary)"

    Note over TEV: "On mouse move"
    TEV->>Dict: "findSuggestions(text, start, end)"
    Dict-->>TEV: "[BasicMatch, ...]"
    TEV->>TEV: "showTooltip(match.msg)"

    Note over TEV: "On right-click"
    TEV->>Dict: "findSuggestions(text, start, end)"
    Dict-->>TEV: "[BasicMatch, ...]"
    TEV->>TEV: "build SpellAction menu items"

    Note over TEV: "User picks suggestion"
    TEV->>TEV: "correctWord(word)"

    Note over TEV: "User adds word"
    TEV->>Dict: "addWord(word)"
    TEV->>BH: "highlighter.rehighlight()"

    Note over BH: "On each block"
    BH->>Dict: "checkText(text)"
    Dict-->>BH: "[BasicMatch, ...]"
    BH->>BH: "setFormat(WaveUnderline)"
```

Sources: [manuskript/ui/views/textEditView.py:80-86](), [manuskript/ui/views/textEditView.py:398-416](), [manuskript/ui/views/textEditView.py:440-467](), [manuskript/ui/views/textEditView.py:505-701]()

### Initialization

In `textEditView.__init__`, if `spellcheck` is `True` (falling back to `settings.spellcheck`), the constructor calls `Spellchecker.getDictionary(self.currentDict)` and stores the result in `self._dict`. If no dictionary is available, `self.spellcheck` is set to `False`.

[manuskript/ui/views/textEditView.py:46-88]()

### Dictionary Switching

`setDict(d)` updates `self.currentDict`, fetches a new dictionary from `Spellchecker`, and triggers `highlighter.rehighlight()` to reapply all underlines.

`toggleSpellcheck(v)` enables or disables spellchecking at runtime, similarly calling `getDictionary` if enabling and rehighlighting.

[manuskript/ui/views/textEditView.py:398-416]()

### Tooltip on Hover

`mouseMoveEvent` calls `self._dict.findSuggestions(text, cursor.selectionStart(), cursor.selectionEnd())`. If matches are found, the first match's `msg` field is word-wrapped to 48 characters and shown as a `QToolTip`.

[manuskript/ui/views/textEditView.py:440-467]()

### Right-Click Context Menu

`createStandardContextMenu` builds spell-check entries at the top of the standard Qt context menu:

- If `locqualityissuetype == 'misspelling'`: shows a "Spelling Suggestions" submenu with `SpellAction` items, plus an "Add to dictionary" action
- Otherwise (grammar/style issues from LanguageTool): shows the error `msg` as section headers and a "Correction Suggestions" submenu
- For words already in the custom dictionary: shows a "Remove from custom dictionary" action

`SpellAction` is an inner `QAction` subclass that emits a `correct` signal carrying the selected text string; this connects to `correctWord(word)`, which replaces the current cursor selection.

[manuskript/ui/views/textEditView.py:494-701]()

---

## Integration with `BasicHighlighter`

`BasicHighlighter.highlightBlockAfter` is called after all other highlighting for each text block. If `self.editor.spellcheck` is `True` and `self.editor._dict` is set, it calls `self.editor._dict.checkText(textedText)`.

A small hack adds a trailing space to any line where the cursor is not positioned — this prevents the spellchecker from underlining a word while the user is still typing it.

[manuskript/ui/highlighters/basicHighlighter.py:172-193]()

For each `BasicMatch` returned, the highlighter looks up the `locqualityissuetype` in `self._errorColors` and applies a `WaveUnderline` in the appropriate color:

| Issue type | Default color |
|---|---|
| `misspelling` | Red (`#FF0000`) |
| `grammar` | Blue (`#0000FF`) |
| `style` | Lime (`#00FF00`) |
| `typographical` | Yellow (`#FFFF00`) |
| `duplication` | Cyan (`#00FFFF`) |
| *(others)* | See `_errorColors` dict |

The `misspelling` color is user-configurable: `textEditView.loadFontSettings()` calls `self.highlighter.setMisspelledColor(QColor(opt["misspelled"]))`.

[manuskript/ui/highlighters/basicHighlighter.py:28-63](), [manuskript/ui/views/textEditView.py:248-252]()

`MarkdownHighlighter` exposes `setSpellCheckEnabled(enabled)` and a `spellCheckEnabled` flag. Its `doHighlightBlock` calls `self.spellCheck(text)` when enabled.

[manuskript/ui/highlighters/markdownHighlighter.py:619-621](), [manuskript/ui/highlighters/markdownHighlighter.py:233-234]()

---

## Custom Dictionary Storage

Each `BasicDictionary` subclass stores custom words at a path derived from `getResourcesPath()`:

```
<writablePath>/resources/dictionaries/<LibraryName>/<lang>.json.gz
```

For `EnchantDictionary`, the custom dict path is a plain text file (`.txt`) managed by Enchant's PWL system rather than the gzip JSON approach.

[manuskript/functions/spellchecker.py:265-278](), [manuskript/functions/spellchecker.py:339-340]()

---

## Settings Integration

Two keys in `settings` are relevant:

| Key | Purpose |
|---|---|
| `settings.spellcheck` | Global boolean; used as default in `textEditView.__init__` |
| `settings.dict` | Default dictionary string in `"lib:locale"` format |

These are read in `textEditView.__init__`:

[manuskript/ui/views/textEditView.py:46-50]()

---

# Page: Localization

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

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .travis.yml
- makefile
- manuskript/tests/__init__.py
- manuskript/tests/conftest.py
- manuskript/tests/models/conftest.py
- manuskript/tests/models/test_outlineItem.py
- manuskript/tests/models/test_references.py
- manuskript/tests/test_functions.py
- manuskript/tests/ui/__init__.py
- manuskript/tests/ui/test_welcome.py
- package/build_for_windows.sh
- package/create_rpm.sh
- package/create_rpm/manuskript.spec
- package/prepare_linux.sh
- package/prepare_osx.sh

</details>



This page is the parent entry point for developer-oriented documentation. It covers the overall development workflow, the toolchain required to work with the codebase, and the CI/CD pipeline. For detailed documentation of individual subsystems, see:

- [Building and Packaging](#11.1) — `makefile` targets, `.ui` compilation, localization compilation, and platform packaging scripts.
- [Testing](#11.2) — pytest configuration, fixture hierarchy, and test coverage.

---

## Development Environment Overview

Manuskript is a Python 3 / PyQt5 application. Working on it from source requires the following core dependencies:

| Dependency | Purpose |
|---|---|
| Python 3 | Runtime language |
| PyQt5 | Qt5 bindings for UI and models |
| `pyuic5` | Compiles `.ui` XML files to Python modules |
| `pyrcc5` | Compiles `.qrc` resource files to Python modules |
| `lrelease` | Compiles `.ts` translation sources to binary `.qm` files |
| `lxml` | XML parsing used in persistence and exporters |
| `pytest` | Test runner |

Optional dependencies for spell-checking backends (`pyenchant`, `pyspellchecker`, `symspellpy`, `language_tool_python`) and export features (`pandoc`, `markdown`) are not required to run the application from source but are needed for full functionality.

Sources: [package/prepare_linux.sh:1-12](), [package/prepare_osx.sh:1-28]()

---

## Repository Layout

The key directories and files relevant to development are:

```
manuskript/           # Main application package
  tests/              # pytest test suite
    __init__.py       # QApplication bootstrap for tests
    conftest.py       # Shared fixtures (MW, MWNoProject, MWEmptyProject, MWSampleProject)
    models/           # Model-specific tests and fixtures
    ui/               # UI-specific tests
makefile              # Build automation
package/              # Packaging scripts for all platforms
  prepare_linux.sh
  prepare_osx.sh
  build_for_windows.sh
  create_rpm.sh
  create_rpm/
    manuskript.spec
  create_deb/
.travis.yml           # CI pipeline definition
i18n/                 # Translation source (.ts) and binary (.qm) files
manuskript/ui/        # Qt Designer .ui files (compiled to .py by pyuic5)
```

Sources: [makefile:1-54](), [manuskript/tests/__init__.py:1-40](), [manuskript/tests/conftest.py:1-72]()

---

## Build System

All common development tasks are driven by the `makefile`.

**Key makefile targets:**

| Target | Command(s) | Purpose |
|---|---|---|
| `ui` | `pyuic5 *.ui` / `pyrcc5 *.qrc` | Compile all Qt Designer UI files and resource files to Python |
| `run` | `bin/manuskript` | Build UI files then launch the application |
| `debug` | `gdb --args python3 bin/manuskript` | Launch under GDB |
| `i18n` | `lrelease *.ts` | Compile all translation files to `.qm` |
| `translation` | `pylupdate5 i18n/manuskript.pro` | Extract new translatable strings into `.ts` files |
| `linguist` | `linguist` / `lrelease` | Open Qt Linguist for a specific language |
| `pyinstaller` | `pyinstaller manuskript.spec` | Build a standalone distributable |
| `snappkg` | `snapcraft snap` | Build a Snap package |
| `lineprof` | `kernprof` | Run with line profiler |
| `profile` | `python3 -m cProfile` | Run with cProfile |

The UI compilation rules use pattern matching: all `.ui` files under `manuskript/ui/` (including subdirectories) are compiled to sibling `.py` files, and `.qrc` files are compiled to `_rc.py` files.

Sources: [makefile:1-54]()

**UI and resource compilation pipeline:**

```mermaid
flowchart LR
    ui_files["manuskript/ui/**/*.ui"]
    qrc_files["manuskript/ui/**/*.qrc"]
    pyuic5["pyuic5"]
    pyrcc5["pyrcc5"]
    py_ui["manuskript/ui/**/*.py"]
    py_rc["manuskript/ui/**/*_rc.py"]

    ui_files --> pyuic5 --> py_ui
    qrc_files --> pyrcc5 --> py_rc
    py_ui --> app["bin/manuskript"]
    py_rc --> app
```

Sources: [makefile:45-53]()

---

## Continuous Integration

The project uses Travis CI, configured in `.travis.yml`. It runs on both Linux and macOS.

**CI pipeline stages:**

```mermaid
flowchart TD
    trigger["Git push / tag"]
    install_osx["package/prepare_osx.sh\n(brew: enchant, qt, hunspell)\n(pip3: pyinstaller, PyQt5, lxml, pyenchant, pytest, pillow, dmgbuild)"]
    install_linux["package/prepare_linux.sh\n(apt: qt5-default, libxml2-dev, libxslt1-dev, mesa)\n(pip3: pyqt5==5.9, lxml, pytest)"]
    test_osx["python3 -B -m pytest -vs"]
    test_linux["xvfb-run pytest -vs"]
    build_osx["package/build_osx.sh\n(PyInstaller → dist/manuskript-BRANCH-osx.zip)"]
    deploy_release["GitHub Releases\n(on tagged commits, osx only)"]
    deploy_ftp["FTP upload\n(on develop branch, osx only)"]

    trigger --> install_osx & install_linux
    install_osx --> test_osx --> build_osx
    install_linux --> test_linux
    build_osx --> deploy_release & deploy_ftp
```

The Linux CI runs tests inside a virtual framebuffer (`xvfb-run`) because Qt requires a display. The macOS CI builds a distributable artifact and deploys it on tagged commits or pushes to `develop`.

Sources: [.travis.yml:1-35](), [package/prepare_osx.sh:1-28](), [package/prepare_linux.sh:1-12]()

---

## Platform Packaging

### macOS

Preparation installs Homebrew dependencies (`enchant`, `qt`, `hunspell`) and pip packages including `pyinstaller`, `dmgbuild`, and `pillow`. PyInstaller is then invoked via the `pyinstaller` makefile target using `manuskript.spec`. A workaround for PyEnchant is applied by creating `/usr/local/share/aspell`.

Sources: [package/prepare_osx.sh:1-28]()

### Linux

Preparation installs Qt5 development headers, Mesa GL, and pip packages. No PyInstaller step is run in CI for Linux; test-only validation is performed.

Sources: [package/prepare_linux.sh:1-12]()

### Windows

`package/build_for_windows.sh` uses Wine to cross-compile a Windows build. It:

1. Downloads and installs Python 3.8.10 (win32 or win64) under a Wine prefix.
2. Downloads and installs Pandoc.
3. Uses `pip_install` via Wine to install `pyinstaller`, `lxml`, `PyQt5`, and optional spell-checking dependencies.
4. Clones the repository and runs `pyinstaller manuskript.spec` inside Wine.
5. Strips unnecessary DLLs (`Qt5Bluetooth.dll`, `ucrtbase.dll`, `api-ms-win-*`).
6. Runs `manuskript.exe` under Wine as a smoke test.
7. Packages the result as a `.zip` named `manuskript-VERSION-ARCH.zip`.

Sources: [package/build_for_windows.sh:1-123]()

### RPM (Fedora / openSUSE)

`package/create_rpm.sh` creates an RPM package. It reads the version from `manuskript/version.py`, uses `rsync` to copy source files (excluding `.git`, `dist`, etc.), fills in a spec template at `package/create_rpm/manuskript.spec`, and calls `rpmbuild`. The spec declares runtime dependencies on `python3`, `python3-qt5`, `python3-lxml`, `zlib`, `python3-markdown`, and `pandoc`, with platform-specific SVG and enchant variants for openSUSE vs Fedora.

Sources: [package/create_rpm.sh:1-96](), [package/create_rpm/manuskript.spec:1-62]()

**Platform packaging overview:**

```mermaid
flowchart TD
    source["Source Repository"]
    spec["manuskript.spec\n(PyInstaller spec)"]
    osx["package/prepare_osx.sh\n+ package/build_osx.sh\n→ manuskript-VERSION-osx.zip"]
    linux["package/prepare_linux.sh\n(tests only, no artifact)"]
    win["package/build_for_windows.sh\n(Wine cross-compile)\n→ manuskript-VERSION-ARCH.zip"]
    rpm["package/create_rpm.sh\n→ manuskript-VERSION.noarch.rpm"]
    deb["package/create_deb/\n→ .deb package"]

    source --> spec
    source --> osx
    source --> linux
    source --> win
    source --> rpm
    source --> deb
```

Sources: [package/build_for_windows.sh:1-123](), [package/create_rpm.sh:1-96](), [.travis.yml:1-35]()

---

## Test Suite

Tests live under `manuskript/tests/` and are run with `pytest`. See [Testing](#11.2) for a full breakdown of fixtures and test coverage.

### Initialization

`manuskript/tests/__init__.py` bootstraps the test environment. It must create a `QApplication` before any Qt objects are instantiated. The file uses a two-step approach: first creates and discards a bare `QApplication([])`, then calls `main.prepare(arguments, tests=True)` to produce the shared application and `MainWindow` instance used by all tests.

A known workaround is applied at [manuskript/tests/__init__.py:30-31](): `F.AUC` is overridden to `Qt.AutoConnection` to suppress a `TypeError: connection is not unique` that occurs when projects are closed and reopened during a test session.

Sources: [manuskript/tests/__init__.py:1-40]()

### Fixture Hierarchy

Fixtures are defined in `manuskript/tests/conftest.py` and `manuskript/tests/models/conftest.py`.

```mermaid
flowchart TD
    MW["MW fixture\n(conftest.py)\nReturns the shared MainWindow via F.mainWindow()"]
    MWNoProject["MWNoProject fixture\nCalls MW.closeProject()\nAsserts currentProject == None"]
    MWEmptyProject["MWEmptyProject fixture\nCloses project, creates temp .msk file\nCalls MW.welcome.createFile()"]
    MWSampleProject["MWSampleProject fixture\nCopies sample-projects/*.msk to tempfile\nCalls MW.loadProject()"]
    outlineModelBasic["outlineModelBasic fixture\n(models/conftest.py)\nRequires MWEmptyProject\nAdds Folder > Text and root Text to mdlOutline"]

    MW --> MWNoProject
    MW --> MWEmptyProject
    MW --> MWSampleProject
    MWEmptyProject --> outlineModelBasic
```

| Fixture | File | State |
|---|---|---|
| `MW` | `conftest.py` | Shared `MainWindow`, whatever state it's in |
| `MWNoProject` | `conftest.py` | `MainWindow` with no open project |
| `MWEmptyProject` | `conftest.py` | `MainWindow` with a fresh empty `.msk` project |
| `MWSampleProject` | `conftest.py` | `MainWindow` with a copy of the built-in Acts sample project |
| `outlineModelBasic` | `models/conftest.py` | `MWEmptyProject` + 3 outline items pre-inserted |

Sources: [manuskript/tests/conftest.py:1-72](), [manuskript/tests/models/conftest.py:1-23]()

### Running Tests

```bash
# Standard run
pytest -vs

# Linux (requires virtual display)
xvfb-run -s '-screen 0 640x480x24 +extension GLX' pytest -vs

# macOS
python3 -B -m pytest -vs
```

The `-B` flag (suppress `.pyc` writes) is used on macOS to avoid permission issues in CI.

Sources: [.travis.yml:11-12]()

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .travis.yml
- makefile
- package/build_for_windows.sh
- package/create_rpm.sh
- package/create_rpm/manuskript.spec
- package/prepare_linux.sh
- package/prepare_osx.sh

</details>



This page covers the build tooling for Manuskript: compiling UI files and resources, generating translation binaries, running the application from source, and producing distributable packages for Linux, macOS, and Windows. For information about running the test suite, see [Testing](#11.2). For the localization system and `.ts`/`.qm` file formats, see [Localization](#10).

---

## Build System Overview

Manuskript's build process is driven by a `makefile` and a set of platform-specific shell scripts under the `package/` directory. The CI pipeline is defined in `.travis.yml` and runs on both Linux and macOS.

**Build system layout:**

```
makefile                    ← Primary build driver
package/
  prepare_linux.sh          ← Linux CI/dev dependency installer
  prepare_osx.sh            ← macOS CI/dev dependency installer
  build_for_windows.sh      ← Cross-compilation via Wine
  create_rpm.sh             ← Fedora/RPM package builder
  create_rpm/
    manuskript.spec         ← RPM spec template
  create_deb/               ← Debian package support (referenced by RPM script)
.travis.yml                 ← Travis CI pipeline definition
manuskript.spec             ← PyInstaller spec (referenced by makefile/Windows script)
```

Sources: [makefile:1-54](), [package/prepare_osx.sh:1-28](), [package/prepare_linux.sh:1-12](), [package/build_for_windows.sh:1-124](), [package/create_rpm.sh:1-96]()

---

## Makefile Targets

The `makefile` is the central entry point for development tasks. It handles three categories of work: UI compilation, translation compilation, and packaging.

### Variable Definitions

[makefile:1-4]() defines the two primary input sets using `wildcard`:

| Variable | Expands To |
|---|---|
| `UI` | All `.ui` and `.qrc` files under `manuskript/ui/` (recursive) |
| `UIs` | Corresponding `.py` and `_rc.py` output files |
| `TS` | All `.ts` files under `i18n/` |
| `QMs` | Corresponding `.qm` binary output files |

### Target Reference

| Target | Command Invoked | Effect |
|---|---|---|
| `run` | `bin/manuskript` | Compiles UI files, then runs the application |
| `ui` | (pattern rules) | Compiles all `.ui` and `.qrc` files |
| `debug` | `gdb --args python3 bin/manuskript` | Runs under GDB |
| `lineprof` | `kernprof -l -v bin/manuskript` | Line profiling with `kernprof` |
| `profile` | `python3 -m cProfile` | cProfile output sorted by cumulative time |
| `compile` | `python3 setup.py build_ext --inplace` | Builds any C extensions in-place |
| `translation` | `pylupdate5 -noobsolete i18n/manuskript.pro` | Updates `.ts` source strings from Python source |
| `linguist` | `linguist` + `lrelease` | Opens Qt Linguist for French translation |
| `i18n` | (pattern rules) | Compiles all `.ts` → `.qm` |
| `pyinstaller` | `python3 /usr/local/bin/pyinstaller manuskript.spec` | Produces a standalone binary via PyInstaller |
| `snappkg` | `snapcraft snap` | Builds a Snap package |
| `stats` | `python3 libs/gh-release-stats.py` | Prints GitHub release download stats |

Sources: [makefile:1-54]()

---

## Compilation Pipeline

The makefile uses three pattern rules to derive output files from source files.

**Compilation pipeline diagram:**

```mermaid
graph LR
    ui_files[".ui files\n(manuskript/ui/**/*.ui)"]
    qrc_files[".qrc files\n(manuskript/ui/**/*.qrc)"]
    ts_files[".ts files\n(i18n/*.ts)"]

    pyuic5["pyuic5"]
    pyrcc5["pyrcc5"]
    lrelease["lrelease"]

    py_files[".py files\n(compiled UI)"]
    rc_files["_rc.py files\n(compiled resources)"]
    qm_files[".qm files\n(binary translations)"]

    ui_files --> pyuic5 --> py_files
    qrc_files --> pyrcc5 --> rc_files
    ts_files --> lrelease --> qm_files
```

| Pattern Rule | Tool | Input Suffix | Output Suffix |
|---|---|---|---|
| `%.py : %.ui` | `pyuic5` | `.ui` | `.py` |
| `%_rc.py : %.qrc` | `pyrcc5` | `.qrc` | `_rc.py` |
| `%.qm : %.ts` | `lrelease` | `.ts` | `.qm` |

Sources: [makefile:45-54]()

---

## Platform Dependency Setup

### Linux

[package/prepare_linux.sh:1-12]() installs system packages and Python dependencies for CI and local development.

**System packages** installed via `apt-get`:
- `python3-pip`, `python3-dev`, `build-essential`
- `qt5-default`, `libxml2-dev`, `libxslt1-dev`
- `mesa-utils`, `libgl1-mesa-glx`, `libgl1-mesa-dev`

**Python version:** set to `3.6.7` via `pyenv local`.

**Python packages** installed via `pip3`:
- `pyqt5==5.9`, `lxml`, `pytest`, `pytest-faulthandler`

### macOS

[package/prepare_osx.sh:1-28]() uses Homebrew and pip3.

**Homebrew packages:** `enchant`, `hunspell`, `qt`

**Python packages** installed via `pip3`:
- `pyinstaller`, `PyQt5`, `lxml`, `pyenchant`, `pytest`, `pytest-faulthandler`, `pillow`, `dmgbuild`

A workaround for PyEnchant on macOS is applied at [package/prepare_osx.sh:19]():
```
sudo touch /usr/local/share/aspell
```
This creates a dummy file that PyEnchant's discovery logic expects.

Sources: [package/prepare_linux.sh:1-12](), [package/prepare_osx.sh:1-28]()

---

## CI Pipeline (Travis CI)

The `.travis.yml` defines a two-platform matrix build (Linux and macOS).

**Travis CI pipeline diagram:**

```mermaid
flowchart TD
    trigger["Git push / tag"]

    subgraph install["install phase"]
        linux_prep["package/prepare_linux.sh\n(linux only)"]
        osx_prep["package/prepare_osx.sh\n(osx only)"]
    end

    subgraph script["script phase"]
        linux_test["xvfb-run pytest -vs\n(linux)"]
        osx_test["python3 -B -m pytest -vs\n(osx)"]
    end

    subgraph before_deploy["before_deploy phase"]
        set_filename["export FILENAME=manuskript-BRANCH-OS.zip"]
        osx_build["package/build_osx.sh\n(osx only)"]
    end

    subgraph deploy["deploy phase"]
        releases["GitHub Releases\n(osx, tags only)"]
        ftp["FTP upload to theologeek.ch\n(osx, develop branch only)"]
    end

    trigger --> install
    linux_prep --> linux_test
    osx_prep --> osx_test
    linux_test --> before_deploy
    osx_test --> before_deploy
    set_filename --> osx_build
    osx_build --> releases
    osx_build --> ftp
```

Key behaviors:
- Linux CI uses `xvfb-run` with a virtual framebuffer (`640x480x24`) to support Qt's display requirement without a physical screen.
- The `deploy` step only runs on macOS. GitHub Releases deployment fires on tagged commits; FTP deployment fires on the `develop` branch.
- The artifact filename is assembled as `manuskript-$TRAVIS_BRANCH-$TRAVIS_OS_NAME.zip` and placed in `dist/`.

Sources: [.travis.yml:1-35]()

---

## PyInstaller Packaging

The `pyinstaller` makefile target invokes PyInstaller using a spec file:

```
python3 /usr/local/bin/pyinstaller manuskript.spec
```

[makefile:37]()

The `manuskript.spec` file (in the repository root) controls what PyInstaller bundles into the standalone executable. Output is placed in the `dist/` directory, which is excluded from version control via [.gitignore:21]().

---

## Windows Packaging

[package/build_for_windows.sh:1-124]() builds a Windows distributable using Wine on a Linux host. This script is not part of the Travis CI pipeline; it is intended for manual invocation.

**Windows build pipeline diagram:**

```mermaid
flowchart TD
    wine["Wine environment\n(WINEPREFIX, WINEARCH=win32)"]

    py_install["Install Python 3.8.10\nvia .exe installer under Wine"]
    pan_install["Install Pandoc 2.16.1\nvia .msi installer under Wine"]

    pip_deps["pip_install:\npyinstaller (develop),\nlxml, PyQt5,\npyenchant, pyspellchecker,\nsymspellpy,\nlanguage_tool_python,\nmarkdown"]

    git_clone["git clone\ngithub.com/olivierkes/manuskript"]

    pyinstaller_run["wine pyinstaller manuskript.spec"]

    cleanup["Remove Qt5Bluetooth.dll\nucrtbase.dll\napi-ms-win-* libs"]

    smoke_test["wine manuskript.exe\n(5 second smoke test)"]

    zip_out["zip -r manuskript-VERSION-win32.zip manuskript/"]

    wine --> py_install
    wine --> pan_install
    py_install --> pip_deps
    pan_install --> pip_deps
    pip_deps --> git_clone
    git_clone --> pyinstaller_run
    pyinstaller_run --> cleanup
    cleanup --> smoke_test
    smoke_test --> zip_out
```

**Version extraction:** The script reads `manuskript/version.py` using `grep` and `cut` to embed the version string in the output zip filename [package/build_for_windows.sh:75]().

**Smoke test:** After packaging, `manuskript.exe` is launched under Wine and given 5 seconds. If it is no longer running after that interval, the build is considered failed [package/build_for_windows.sh:109-115]().

Sources: [package/build_for_windows.sh:1-124]()

---

## RPM Packaging

[package/create_rpm.sh:1-96]() produces a `.noarch.rpm` for Fedora-compatible distributions.

**Inputs:**
- Version read from `manuskript/version.py` [package/create_rpm.sh:26-28]()
- Optional positional arguments: `AppVersion` and `PkgNumber` (default: `1`)

**Steps:**

1. Creates the `rpmbuild/{BUILD,RPMS,SOURCES,SPECS,tmp}` directory tree under the repository root.
2. Writes `~/.rpmmacros` to redirect `rpmbuild` paths.
3. Copies application files using `rsync`, excluding `.git`, `.gitignore`, `.travis.yml`, `dist/`, `snap/`, and `package/` directories.
4. Copies `package/create_deb/manuskript` (launcher script) and `manuskript.desktop` into the staging tree.
5. Copies and patches `package/create_rpm/manuskript.spec` using `sed` to substitute `{AppVersion}` and `{PkgNumber}`.
6. Creates a `.tar.gz` source archive and runs `rpmbuild --target=noarch -bb`.

**RPM spec runtime dependencies** ([package/create_rpm/manuskript.spec:23-31]()):

| Distribution | Required Packages |
|---|---|
| Fedora and others | `python3`, `python3-qt5`, `python3-lxml`, `zlib`, `python3-markdown`, `pandoc`, `python3-qt5-webkit`, `qt5-qtsvg`, `python3-enchant` |
| openSUSE | Same base + `libQt5Svg5`, `python3-pyenchant` |

Sources: [package/create_rpm.sh:1-96](), [package/create_rpm/manuskript.spec:1-63]()

---

## Build and Package Relationship Summary

```mermaid
graph TD
    makefile["makefile"]

    subgraph compile["Compile (dev)"]
        pyuic5_t["pyuic5\n(.ui → .py)"]
        pyrcc5_t["pyrcc5\n(.qrc → _rc.py)"]
        lrelease_t["lrelease\n(.ts → .qm)"]
    end

    subgraph package_scripts["package/ scripts"]
        prepare_linux["prepare_linux.sh"]
        prepare_osx["prepare_osx.sh"]
        build_windows["build_for_windows.sh"]
        create_rpm_sh["create_rpm.sh"]
    end

    subgraph ci["Travis CI (.travis.yml)"]
        linux_ci["Linux: pytest via xvfb-run"]
        osx_ci["macOS: pytest + build_osx.sh"]
    end

    subgraph artifacts["Artifacts (dist/)"]
        osx_zip["manuskript-BRANCH-osx.zip"]
        win_zip["manuskript-VERSION-win32.zip"]
        rpm_pkg["manuskript-VERSION-N.noarch.rpm"]
        snap_pkg["Snap package"]
    end

    makefile --> pyuic5_t
    makefile --> pyrcc5_t
    makefile --> lrelease_t
    makefile --> pyinstaller_t["pyinstaller manuskript.spec"]
    makefile --> snap_t["snapcraft snap"]

    prepare_linux --> linux_ci
    prepare_osx --> osx_ci
    osx_ci --> osx_zip

    build_windows --> win_zip
    create_rpm_sh --> rpm_pkg
    snap_t --> snap_pkg
    pyinstaller_t --> osx_zip
```

Sources: [makefile:1-54](), [.travis.yml:1-35](), [package/build_for_windows.sh:1-124](), [package/create_rpm.sh:1-96]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/models/outlineModel.py
- manuskript/models/references.py
- manuskript/tests/__init__.py
- manuskript/tests/conftest.py
- manuskript/tests/models/conftest.py
- manuskript/tests/models/test_outlineItem.py
- manuskript/tests/models/test_references.py
- manuskript/tests/test_functions.py
- manuskript/tests/ui/__init__.py
- manuskript/tests/ui/test_welcome.py
- manuskript/ui/editors/editorWidget.py
- manuskript/ui/views/outlineBasics.py
- manuskript/ui/views/storylineView.py
- manuskript/ui/views/storylineView_ui.ui

</details>



This page documents the Manuskript test suite: its layout on disk, how the test environment is initialized, the fixture hierarchy defined in `conftest.py` files, and what each test module covers. For general build and packaging tasks (including how to invoke the test runner via `make`), see [Building and Packaging](#11.1).

---

## Test Suite Layout

All tests live under `manuskript/tests/`. The directory is organized by subsystem:

```
manuskript/tests/
├── __init__.py               # QApplication + MainWindow bootstrap
├── conftest.py               # Shared project-level fixtures
├── test_functions.py         # Tests for manuskript/functions.py
├── models/
│   ├── conftest.py           # outlineModelBasic fixture
│   ├── test_outlineItem.py   # outlineItem property and model tests
│   └── test_references.py   # Cross-entity reference tests
└── ui/
    ├── __init__.py
    └── test_welcome.py       # Welcome screen / auto-load tests
```

The test runner is **pytest**. No `pytest.ini` or `setup.cfg` configuration is present; pytest discovers tests by convention.

Sources: [manuskript/tests/__init__.py:1-40](), [manuskript/tests/conftest.py:1-73](), [manuskript/tests/models/conftest.py:1-23]()

---

## QApplication Bootstrap

Qt requires a `QApplication` instance to exist before any `QWidget` or model operation. The bootstrap lives in [manuskript/tests/__init__.py:1-40]() and runs once when pytest first imports the `manuskript.tests` package.

**Initialization sequence:**

1. Construct and immediately discard a throwaway `QApplication([])` — this is a workaround for a segfault observed on SemaphoreCI when the real application object is created first.
2. Call `main.process_commandline([])` to produce a default `arguments` object.
3. Call `main.prepare(arguments, tests=True)`, which constructs the persistent `QApplication` and a `MainWindow` (`MW`) but does not display the UI.
4. Set `F.AUC = Qt.AutoConnection`, overriding the `UniqueConnection` flag that is used in production. This prevents `TypeError: connection is not unique` errors that occur when fixtures repeatedly open and close projects within the same test session.

```python
# manuskript/tests/__init__.py (simplified)
QApplication([])                                    # throwaway
arguments = main.process_commandline([])
app, MW = main.prepare(arguments, tests=True)       # real app + MW
F.AUC = Qt.AutoConnection                           # relax signal uniqueness
```

Sources: [manuskript/tests/__init__.py:6-30]()

---

## Fixture Hierarchy

Fixtures are defined at two levels: `manuskript/tests/conftest.py` (project-level) and `manuskript/tests/models/conftest.py` (model-level).

### Dependency diagram

**Title: Fixture dependency graph**

```mermaid
graph TD
    MW["MW\n(conftest.py)\nreturns F.mainWindow()"]
    MWNoProject["MWNoProject\n(conftest.py)\ncalls MW.closeProject()"]
    MWEmptyProject["MWEmptyProject\n(conftest.py)\ncreates temp .msk via welcome.createFile()"]
    MWSampleProject["MWSampleProject\n(conftest.py)\ncopies Acts sample, calls MW.loadProject()"]
    outlineModelBasic["outlineModelBasic\n(models/conftest.py)\nreturns MWEmptyProject.mdlOutline with items"]

    MW --> MWNoProject
    MW --> MWEmptyProject
    MW --> MWSampleProject
    MWEmptyProject --> outlineModelBasic
```

Sources: [manuskript/tests/conftest.py:1-73](), [manuskript/tests/models/conftest.py:1-23]()

### Fixture reference table

| Fixture | File | Depends on | Description |
|---|---|---|---|
| `MW` | `conftest.py` | — | Returns the singleton `MainWindow` via `F.mainWindow()` |
| `MWNoProject` | `conftest.py` | `MW` | Calls `MW.closeProject()`; asserts `MW.currentProject == None` |
| `MWEmptyProject` | `conftest.py` | `MW` | Creates a `NamedTemporaryFile` with `.msk` suffix, calls `MW.welcome.createFile(tf.name, overwrite=True)` |
| `MWSampleProject` | `conftest.py` | `MW` | Locates the first sample project in `sample-projects/`, copies it with `shutil`, calls `MW.loadProject()` |
| `outlineModelBasic` | `models/conftest.py` | `MWEmptyProject` | Returns `MWEmptyProject.mdlOutline` pre-populated with a `Folder > Text` and a sibling `Text` |

Sources: [manuskript/tests/conftest.py:8-72](), [manuskript/tests/models/conftest.py:8-23]()

### `outlineModelBasic` tree structure

`outlineModelBasic` creates the following tree inside `MWEmptyProject.mdlOutline`:

```
Root
├── Folder   (outlineItem, default type = folder)
│   └── Text (outlineItem, _type="md")
└── Text     (outlineItem, _type="md")
```

Sources: [manuskript/tests/models/conftest.py:8-23]()

---

## Test Modules

### `test_outlineItem.py`

File: [manuskript/tests/models/test_outlineItem.py:1-148]()

Contains two test functions and two local fixtures.

**Local fixtures (module-scoped):**

| Fixture | Creates |
|---|---|
| `outlineItemFolder` | `outlineItem(title="Folder")` — no parent, no model |
| `outlineItemText` | `outlineItem(title="Text", _type="md")` — no parent, no model |

**`test_outlineItemsProperties`** ([manuskript/tests/models/test_outlineItem.py:21-60]())

Uses the two local fixtures only (no `MainWindow` required). Exercises:

- `isFolder()`, `isText()`, `isMD()` / `isMMD()` — type predicates
- `title()`, `compile()`, `POV()`, `status()`, `label()`, `customIcon()` — getters
- `data(42)` returns `""` for unknown column indices
- `data(enum.title, role=Qt.CheckStateRole)` returns `None`
- `setData(enum.compile, 0)` and `data(enum.compile, role=Qt.CheckStateRole)` — compile toggle
- `setCustomIcon("custom")` / `customIcon()` — round-trip
- Setting `text` on a folder yields `""` (folders ignore text)
- `wordCount()` on a text item with `"Sample **text**."` → `2`
- `goalPercentage` computed from `wordCount` / `goal`

**`test_modelStuff`** ([manuskript/tests/models/test_outlineItem.py:62-148]())

Uses the `outlineModelBasic` fixture. Exercises:

| Category | What is tested |
|---|---|
| Tree structure | `root.children()` length, `child()` access |
| Compile inheritance | Setting compile=0 on a folder propagates to children |
| Word count | `wordCount()` aggregation through parent, `stats()` output |
| Goal propagation | `setGoal` bubbles up through parent |
| Split | `folder.split("\n---\n")` produces two children |
| Merge | `text1.mergeWith([...])` concatenates text |
| `splitAt` | Creates new sibling with extracted title |
| `removeChild` | Reduces `childCount()` |
| `findItemsByPOV` | Returns matching IDs |
| `findItemsContaining` | Case-sensitive vs case-insensitive search across columns |
| `setModel` / model propagation | `folder.setModel(None)` clears `_model` on descendants |
| `columnCount` | Equals `len(folder.enum)` |
| `copy` | Copied item has `ID() == None` until appended to a parent |
| `path` / `pathID` | Returns human-readable path and `(id, title)` pairs |
| ID deduplication | `root.checkIDs()` reassigns a duplicate `"0"` ID |

Sources: [manuskript/tests/models/test_outlineItem.py:1-148]()

---

### `test_references.py`

File: [manuskript/tests/models/test_references.py:1-117]()

Single test function `test_references(MWSampleProject)`. Requires the Acts sample project to be loaded so that real plots, characters, outline items, and world items exist.

**Coverage map:**

| Area tested | Functions called |
|---|---|
| Reference string construction | `plotReference`, `characterReference`, `textReference`, `worldReference` (both `searchable=True/False`) |
| Plot infos | `Ref.infos(plotRef)`, invalid ref, unknown ID |
| `shortInfos` | Valid plot, unknown plot ID (`None`), invalid string (`-1`) |
| Character infos | `Ref.infos(charRef)`, unknown character |
| Text/outline infos | `Ref.infos(textRef)`, unknown text |
| World infos | `Ref.infos(worldRef)`, unknown world item |
| `title(ref)` | Returns name for all four types; `None` for invalid/unknown |
| `type(ref)` | Returns letter constant (`PlotLetter`, etc.) |
| `ID(ref)` | Round-trips the numeric ID |
| `tooltip(ref)` | Returns non-`None` for valid refs; error strings for invalid/unknown |
| `refToLink(ref)` | Returns `<a href...>` for valid, raw ref string for unknown, `None` for invalid |
| `Ref.open(ref)` | Returns `True` for all four known refs; `False` for unknown; `None` for invalid; `False` for unknown type letter |

**Sample project assertions used as anchors:**

```
plots:      3 total (from mdlPlots.getPlotsByImportance())
characters: 6 total (Peter, Paul, Philip, Stephen, Barnabas, Herod)
outline:    3 top-level items (Jerusalem, Samaria, Extremities)
world:      3 top-level items (Places, Culture, Travel)
```

Sources: [manuskript/tests/models/test_references.py:1-117]()

---

### `test_functions.py`

File: [manuskript/tests/test_functions.py:1-146]()

Covers utility functions from `manuskript/functions.py`. No project fixture is required for most tests.

| Test function | What it covers |
|---|---|
| `test_wordCount` | `F.wordCount()` with a sentence and empty string |
| `test_convert` | `F.toInt`, `F.toFloat`, `F.toString` edge cases |
| `test_several` | `drawProgress`, `colorFromProgress`, `iconFromColorString`, `iconColor`, `themeIcon`, `randomColor`, `mixColors`, `colorifyPixmap` |
| `test_outlineItemColors` | `F.outlineItemColors(item)` returns dict with keys `POV`, `Label`, `Progress`, `Compile` |
| `test_paths` | `F.appPath`, `F.writablePath`, `F.allPaths`, `F.tempFile`, `F.findBackground`, `F.customIcons` |
| `test_mainWindow` | `F.mainWindow()`, `F.statusMessage`, `F.printObjects`, `F.findWidgetsOfClass` |
| `test_search_*` | Multiple cases for `F.search(regex, text)`: no match, single-line full/start/end, multi-line, multiple matches, case sensitivity |

Sources: [manuskript/tests/test_functions.py:1-146]()

---

### `test_welcome.py`

File: [manuskript/tests/ui/test_welcome.py:1-22]()

Single test `test_autoLoad(MWNoProject)`. Uses `MWNoProject` (project closed). Exercises:

- `MW.welcome.getAutoLoadValues()` returns `(bool, path)` with `autoLoad == False` when `QSettings` has no `autoLoad` key.
- `MW.welcome.setAutoLoad(v)` for various input types (`True`, `False`, `42`, `"42"`, `None`) always stores and returns a `bool`.

Sources: [manuskript/tests/ui/test_welcome.py:1-22]()

---

## Fixture-to-Test Mapping

**Title: Which fixtures each test function uses**

```mermaid
graph LR
    MW["MW"]
    MWNoProject["MWNoProject"]
    MWEmptyProject["MWEmptyProject"]
    MWSampleProject["MWSampleProject"]
    outlineModelBasic["outlineModelBasic"]

    localFolder["outlineItemFolder\n(local)"]
    localText["outlineItemText\n(local)"]

    t1["test_outlineItemsProperties"]
    t2["test_modelStuff"]
    t3["test_references"]
    t4["test_autoLoad"]
    t5["test_functions\n(no fixture)"]

    localFolder --> t1
    localText --> t1
    outlineModelBasic --> t2
    MWSampleProject --> t3
    MWNoProject --> t4

    MW --> MWNoProject
    MW --> MWEmptyProject
    MW --> MWSampleProject
    MWEmptyProject --> outlineModelBasic
```

Sources: [manuskript/tests/conftest.py:1-73](), [manuskript/tests/models/conftest.py:1-23](), [manuskript/tests/models/test_outlineItem.py:1-148](), [manuskript/tests/models/test_references.py:1-117](), [manuskript/tests/ui/test_welcome.py:1-22]()

---

## Known Limitations and Workarounds

| Issue | Location | Workaround |
|---|---|---|
| Segfault on SemaphoreCI when `QApplication` is first created | [manuskript/tests/__init__.py:8-12]() | A throwaway `QApplication([])` is constructed and discarded before the real one |
| `TypeError: connection is not unique` when reopening a project in the same session | [manuskript/tests/__init__.py:20-30]() | `F.AUC` is set to `Qt.AutoConnection` instead of `Qt.UniqueConnection` |
| `MWSampleProject` modifies disk state | [manuskript/tests/conftest.py:48-72]() | The sample project is copied to a `NamedTemporaryFile` before loading, leaving the original intact |
| Tab closing not implemented | [manuskript/ui/editors/editorWidget.py:330-332]() | `updateIndexFromID` raises `NotImplementedError` if the item is deleted and no fallback is given |