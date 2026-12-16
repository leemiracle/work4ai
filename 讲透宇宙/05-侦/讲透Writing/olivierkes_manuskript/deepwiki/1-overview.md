<!-- source: DeepWiki mcp.deepwiki.com · repo olivierkes/manuskript · page 1 Overview · fetched 2026-11-12 -->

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

