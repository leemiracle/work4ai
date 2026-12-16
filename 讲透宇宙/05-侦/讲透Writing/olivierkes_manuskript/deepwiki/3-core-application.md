<!-- source: DeepWiki mcp.deepwiki.com · repo olivierkes/manuskript · page 3 Core Application · fetched 2026-11-12 -->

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

