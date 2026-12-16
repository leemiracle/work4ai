<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/XPEViewer · page 3 GUI Application · fetched 2026-11-16 -->

# GUI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_source/dialogabout.cpp](gui_source/dialogabout.cpp)
- [gui_source/dialogoptions.cpp](gui_source/dialogoptions.cpp)
- [gui_source/dialogoptions.h](gui_source/dialogoptions.h)
- [gui_source/dialogoptions.ui](gui_source/dialogoptions.ui)
- [gui_source/guimainwindow.cpp](gui_source/guimainwindow.cpp)
- [gui_source/guimainwindow.ui](gui_source/guimainwindow.ui)
- [gui_source/rsrc.qrc](gui_source/rsrc.qrc)

</details>



This page describes the top-level GUI application layer of XPEViewer — the code that assembles all subsystems into a runnable desktop tool. It covers the main window class, dialog classes, the file-open lifecycle, and how the UI components are connected.

For the infrastructure that manages persistent settings and keyboard bindings consumed here, see the Application Infrastructure page ([2.6](#2.6)). For the reusable analysis widgets that appear inside the main content area, see the UI Widget Layer page ([2.5](#2.5)).

---

## Source Layout

All application-specific source lives under `gui_source/`.

| File | Purpose |
|---|---|
| `gui_source/guimainwindow.h/.cpp` | `GuiMainWindow` — top-level `QMainWindow` |
| `gui_source/guimainwindow.ui` | Qt Designer form for the main window |
| `gui_source/dialogabout.h/.cpp` | `DialogAbout` — application info dialog |
| `gui_source/dialogabout.ui` | Qt Designer form for the about dialog |
| `gui_source/dialogoptions.h/.cpp` | `DialogOptions` — settings dialog |
| `gui_source/dialogoptions.ui` | Qt Designer form for the options dialog |
| `gui_source/rsrc.qrc` | Qt resource file bundling all icons and images |
| `global.h` | Application constants: name, version, org, file IDs |

---

## Runtime Component Structure

**Diagram: Runtime object graph of the GUI application**

```mermaid
graph TD
    main["main()"]
    GMW["GuiMainWindow\n(QMainWindow)"]

    subgraph Settings["Persistent state"]
        XOpts["g_xOptions\n(XOptions)"]
        XShorts["g_xShortcuts\n(XShortcuts)"]
    end

    subgraph FileState["Per-file state"]
        QF["g_pFile\n(QFile*)"]
        XInfo["g_pXInfo\n(XInfoDB*)"]
    end

    subgraph StackedWidget["stackedWidgetMain\n(QStackedWidget index 0/1)"]
        PageClose["pageClose\n(index 0 — no file open)"]
        PageViewer["pageViewer\n(index 1 — PEWidget)"]
    end

    subgraph Dialogs["Modal dialogs"]
        DAbout["DialogAbout"]
        DOpts["DialogOptions"]
        DShorts["DialogShortcuts"]
        DDemangle["DialogDemangle"]
    end

    main --> GMW
    GMW --> XOpts
    GMW --> XShorts
    GMW --> FileState
    GMW --> StackedWidget
    GMW --> Dialogs

    XOpts --> GMW
    XShorts --> GMW
    QF --> PageViewer
    XInfo --> PageViewer
```

Sources: [gui_source/guimainwindow.cpp:25-98](), [gui_source/guimainwindow.ui:1-139]()

---

## GuiMainWindow

`GuiMainWindow` extends `QMainWindow` and is the single instance created by `main()`. It owns or references every major subsystem object.

### Construction

[gui_source/guimainwindow.cpp:25-98]()

During construction, in order:

1. **YARA initialization** — `XYara::initialize()` is called if compiled with `USE_YARA`.
2. **Window title** — set via `XOptions::getTitle(X_APPLICATIONDISPLAYNAME, X_APPLICATIONVERSION)`.
3. **Drag-and-drop** — `setAcceptDrops(true)` enables file drop onto the window.
4. **Options registration** — `g_xOptions` (`XOptions`) is configured with all option IDs, including view style, fonts, stay-on-top, file backup, and recent-files preferences. On Windows, a file context-menu association option is added.
5. **Widget defaults** — each settings widget class injects its own defaults into `g_xOptions` via static `setDefaultValues()` calls.
6. **Options load** — `g_xOptions.load()` restores persisted values.
7. **Shortcuts registration** — `g_xShortcuts` (`XShortcuts`) is loaded; shortcut groups for strings, signatures, hex, disasm, and find are added.
8. **Widget wiring** — `ui->widgetViewer->setGlobal(&g_xShortcuts, &g_xOptions)` passes settings into the embedded `PEWidget`.
9. **Signal connections** — `g_xOptions.openFile(QString)` is connected to `processFile(QString)` so the recent-files menu can trigger file loads.
10. **Menu creation** — `createMenus()` builds all menus and connects action slots.
11. **View adjustment** — `adjustView()` applies the current style, font, and stay-on-top settings.
12. **Command-line argument** — if `argc > 1`, the first argument is passed to `processFile()`.

### Destructor

[gui_source/guimainwindow.cpp:100-112]()

On destruction:
- `closeCurrentFile()` frees `g_pFile` and `g_pXInfo`.
- `g_xOptions.save()` and `g_xShortcuts.save()` persist settings.
- YARA is finalized with `XYara::finalize()` if applicable.

---

## Menu System

**Diagram: Menu structure and slot connections in GuiMainWindow**

```mermaid
graph LR
    menubar["menubar\n(QMenuBar)"]

    subgraph MenuFile["g_pMenuFile (File)"]
        aOpen["g_pActionOpen → actionOpenSlot()"]
        aRecentFiles["Recent Files submenu\n(g_xOptions.createRecentFilesMenu)"]
        aClose["g_pActionClose → actionCloseSlot()"]
        aExit["g_pActionExit → actionExitSlot()"]
    end

    subgraph MenuTools["g_pMenuTools (Tools)"]
        aDemangle["g_pActionDemangle → actionDemangleSlot()"]
        aShortcuts["g_pActionShortcuts → actionShortcutsSlot()"]
        aOptions["g_pActionOptions → actionOptionsSlot()"]
    end

    subgraph MenuHelp["g_pMenuHelp (Help)"]
        aAbout["g_pActionAbout → actionAboutSlot()"]
    end

    menubar --> MenuFile
    menubar --> MenuTools
    menubar --> MenuHelp
```

Sources: [gui_source/guimainwindow.cpp:114-148]()

Keyboard shortcuts for `Open`, `Close`, and `Exit` are assigned from `g_xShortcuts` via `updateShortcuts()` [gui_source/guimainwindow.cpp:270-275]().

---

## File Processing Lifecycle

**Diagram: processFile() flow**

```mermaid
flowchart TD
    A["processFile(sFileName)"]
    B{"File exists\nand is a file?"}
    C["g_xOptions.setLastFileName(sFileName)"]
    D["closeCurrentFile()"]
    E["new QFile + new XInfoDB"]
    F{"Open ReadWrite?"}
    G{"Open ReadOnly?"}
    H["closeCurrentFile() — error"]
    I["XPE pe(g_pFile)"]
    J{"pe.isValid()?"}
    K["g_pXInfo->setData(g_pFile, pe.getFileType())"]
    L["stackedWidgetMain setCurrentIndex(1)"]
    M["widgetViewer->setData(...)\nwidgetViewer->setXInfoDB(g_pXInfo)\nwidgetViewer->reload()"]
    N["adjustView() + setWindowTitle(sFileName)"]
    ERR1["QMessageBox::critical — not a valid PE"]
    ERR2["QMessageBox::critical — cannot open file"]

    A --> B
    B -- No --> ERR2
    B -- Yes --> C --> D --> E --> F
    F -- Yes --> I
    F -- No --> G
    G -- Yes --> I
    G -- No --> H
    I --> J
    J -- Yes --> K --> L --> M --> N
    J -- No --> ERR1
```

Sources: [gui_source/guimainwindow.cpp:200-244]()

Key decisions:

- The file is first opened `ReadWrite`; if that fails, `ReadOnly` is tried. If both fail, the file handle is discarded and an error is shown.
- `XPE pe(g_pFile)` constructs a PE parser over the open file; `pe.isValid()` gates all further processing.
- `g_pXInfo->setData(g_pFile, pe.getFileType())` initializes the `XInfoDB` symbol database for the file type.
- `ui->stackedWidgetMain->setCurrentIndex(1)` switches from `pageClose` to `pageViewer`.
- `g_formatOptions.nStartType` is set to `SPE::TYPE_INFO` so the viewer opens on the Info tab.

### closeCurrentFile()

[gui_source/guimainwindow.cpp:251-268]()

Frees `g_pXInfo`, closes and frees `g_pFile`, switches the stacked widget back to index 0 (`pageClose`), calls `ui->widgetViewer->cleanup()`, and resets the window title to the application name/version string.

---

## Stacked Widget Layout

The central content area is a `QStackedWidget` named `stackedWidgetMain` with two pages:

| Index | Widget name | Shown when |
|---|---|---|
| 0 | `pageClose` | No file is open; displays `labelLogo` (the about image) |
| 1 | `pageViewer` | A valid PE file is open; contains `widgetViewer` (`PEWidget`) |

The `labelLogo` visibility within `pageClose` is further controlled by `g_xOptions.isShowLogo()` inside `adjustView()` [gui_source/guimainwindow.cpp:186-198]().

Sources: [gui_source/guimainwindow.ui:34-79](), [gui_source/guimainwindow.cpp:186-198]()

---

## Drag-and-Drop

`GuiMainWindow` accepts file drops via three overridden event handlers:

- `dragEnterEvent` — accepts the proposed action unconditionally.
- `dragMoveEvent` — accepts the proposed action unconditionally.
- `dropEvent` — extracts the first URL from the MIME data, converts it with `XBinary::convertFileName()`, and calls `processFile()`.

Sources: [gui_source/guimainwindow.cpp:277-302]()

---

## Dialogs

### DialogAbout

[gui_source/dialogabout.cpp:25-105]()

Instantiated modally from `actionAboutSlot()`. Populates an `XAboutWidget::DATA` struct with:

- Application title and version (via `XOptions::getTitle`)
- Copyright notice (2020–2026 Hors)
- Links: bug reports (`horsicq@gmail.com`), website (`ntinfo.biz`), donation (PayPal and BTC), source code (GitHub)
- Library credits: Qt, QWT, Capstone (with version numbers)
- Logo path: `:/images/about.png`
- Updates link: GitHub releases page
- Thanks link: `THANKS.md` on GitHub

The populated struct is passed to `ui->widgetAbout->setData(_data)` where `XAboutWidget` renders it.

### DialogOptions

[gui_source/dialogoptions.cpp:25-71](), [gui_source/dialogoptions.h:44-66]()

Instantiated modally from `actionOptionsSlot()`. Receives a pointer to `g_xOptions` and an initial `XOptions::GROUPID` (set to `XOptions::GROUPID_FILE`). The dialog hosts an `XOptionsWidget` that organizes settings into named pages:

| Page label | Widget class | Controls |
|---|---|---|
| Scan | `DIEOptionsWidget` | Detect-It-Easy engine paths and behavior |
| Signatures | `SearchSignaturesOptionsWidget` | Crypto/signature database path |
| Hex | `XHexViewOptionsWidget` | Hex view font and display options |
| Disasm | `XDisasmViewOptionsWidget` | Disassembly view preferences |
| Online tools | `XOnlineToolsOptionsWidget` | VirusTotal and other online lookups |
| Info | `XInfoDBOptionsWidget` | Symbol database path |

After `DialogOptions` closes, `adjustView()` is called on `GuiMainWindow` to apply any changed settings.

### DialogShortcuts

Instantiated from `actionShortcutsSlot()`. Receives `&g_xShortcuts` via `setData()`. After the dialog closes, `adjustView()` and `updateShortcuts()` are called to reapply bindings to menu actions.

Sources: [gui_source/guimainwindow.cpp:304-315]()

### DialogDemangle

Instantiated from `actionDemangleSlot()` [gui_source/guimainwindow.cpp:317-322](). A standalone utility dialog for demangling C++ symbol names; it does not interact with the open file state.

---

## Resource File

[gui_source/rsrc.qrc:1-83]()

The Qt resource file bundles all icons and images under the `/` prefix. Icons are 16×16 PNGs. Selected entries by functional category:

| Category | Examples |
|---|---|
| File operations | `Open`, `Save`, `Edit`, `Extract`, `Remove` |
| Navigation | `Backward`, `Forward`, `Goto`, `Next`, `Follow` |
| Analysis views | `Disasm`, `Entropy`, `Hash`, `MemoryMap`, `Structs` |
| PE-specific | `Header`, `Section`, `Import`, `Export`, `Reloc`, `TLS`, `DotNet`, `Certificate` |
| Scanning tools | `DIE`, `NFD`, `Yara`, `Signature`, `Virustotal` |
| UI actions | `Shortcut`, `Option`, `Refresh`, `Search`, `Convertor` |
| Images | `images/about.png` (used in `pageClose` and `DialogAbout`) |

The `about.png` image serves dual duty: it is referenced both in the `labelLogo` widget in `guimainwindow.ui` and as `_data.sLogoPath` in `DialogAbout`.

---

## adjustView()

[gui_source/guimainwindow.cpp:186-198]()

`adjustView()` is the single function responsible for applying the current `XOptions` state to the live window. It is called:

- At the end of `GuiMainWindow` construction.
- After `processFile()` successfully loads a file.
- After `DialogOptions` or `DialogShortcuts` closes.

It performs:
1. `g_xOptions.adjustStayOnTop(this)` — applies the always-on-top window flag.
2. `g_xOptions.adjustWidget(this, XOptions::ID_VIEW_FONT_CONTROLS)` — applies the control font.
3. `ui->widgetViewer->adjustView()` — propagates view changes to the `PEWidget`.
4. Shows or hides `labelLogo` based on `g_xOptions.isShowLogo()`.

---

