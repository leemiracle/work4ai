<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/XPEViewer · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [build_libs/build_libs.pro](build_libs/build_libs.pro)
- [changelog.txt](changelog.txt)
- [gui_source/CMakeLists.txt](gui_source/CMakeLists.txt)

</details>



This page describes the overall structural design of XPEViewer: how the codebase is divided into Git submodules, what layers those submodules form, and how data flows between them at runtime. For a detailed breakdown of individual submodules, see the child pages: [Submodule Organization](#2.1), [Format Layer](#2.2), [Scanning and Detection Engine](#2.3), [Disassembly Stack](#2.4), [UI Widget Layer](#2.5), and [Application Infrastructure](#2.6). For the runtime behavior of the top-level GUI application, see [GUI Application](#3).

---

## Design Philosophy

XPEViewer is not a monolithic application. Almost every functional concern — format parsing, scanning, disassembly, individual UI widgets, settings, theming, translations — lives in its own independently versioned Git submodule hosted under the `horsicq` GitHub organization. The main repository at `XPEViewer` acts as an integrator: it pins specific commits of each submodule and provides only the top-level application shell (`gui_source/`), build scripts, and CI configuration.

This design means:
- Each submodule can be reused by other tools in the `horsicq` ecosystem (e.g., `die_script` is shared with Detect-It-Easy).
- Submodule versions are updated independently; the parent repo controls compatibility through pinned commits.
- The `gui_source/` directory is intentionally thin — it contains only the main window, a handful of dialogs, and `main_gui.cpp`.

The full list of submodules is declared in [.gitmodules:1-163]().

---

## Layer Model

The codebase is organized into five conceptual layers. Dependencies only flow downward.

**Layered Dependency Stack**

```mermaid
graph TD
    AppShell["gui_source/\n(GuiMainWindow, dialogs, main_gui.cpp)"]

    subgraph UILayer["UI Widget Layer"]
        FormatWidgets["FormatWidgets"]
        FormatDialogs["FormatDialogs"]
        XHexView["XHexView"]
        XEntropyWidget["XEntropyWidget"]
        XHashWidget["XHashWidget"]
        XDataConvertorWidget["XDataConvertorWidget"]
        XRegionsWidget["XRegionsWidget"]
        XMemoryMapWidget["XMemoryMapWidget"]
        XVisualizationWidget["XVisualizationWidget"]
        XSymbolsWidget["XSymbolsWidget"]
        XExtractorWidget["XExtractorWidget"]
        die_widget["die_widget"]
        nfd_widget["nfd_widget"]
        yara_widget["yara_widget"]
        archive_widget["archive_widget"]
    end

    subgraph ScanLayer["Scanning and Detection Layer"]
        XScanEngine["XScanEngine"]
        StaticScan["StaticScan"]
        SpecAbstract["SpecAbstract"]
        die_script["die_script"]
        XYara["XYara"]
        XStaticUnpacker["XStaticUnpacker"]
        signatures["signatures\n(crypto.db)"]
    end

    subgraph DisasmLayer["Disassembly Layer"]
        XCapstone["XCapstone"]
        XDisasmCore["XDisasmCore"]
        XDisasmView["XDisasmView"]
        XInfoDB["XInfoDB"]
    end

    subgraph FormatLayer["Format Layer"]
        Formats["Formats"]
        XArchive["XArchive"]
        XDEX["XDEX"]
        XPDF["XPDF"]
    end

    subgraph InfraLayer["Application Infrastructure"]
        XOptions["XOptions"]
        XShortcuts["XShortcuts"]
        XStyles["XStyles"]
        XTranslation["XTranslation"]
        XUpdate["XUpdate"]
        XGithub["XGithub"]
        build_tools["build_tools"]
    end

    AppShell --> UILayer
    AppShell --> InfraLayer
    UILayer --> ScanLayer
    UILayer --> DisasmLayer
    UILayer --> FormatLayer
    UILayer --> InfraLayer
    ScanLayer --> FormatLayer
    DisasmLayer --> FormatLayer
```

Sources: [.gitmodules:1-163](), [CMakeLists.txt:1-36](), [gui_source/CMakeLists.txt:1-86]()

---

## Submodule Count and Grouping

The table below summarizes the 50+ submodules by layer, as declared in [.gitmodules:1-163]().

| Layer | Submodules | Notes |
|---|---|---|
| **Format** | `Formats`, `XArchive`, `XDEX`, `XPDF` | Base parsing; no UI dependencies |
| **Scanning** | `XScanEngine`, `StaticScan`, `SpecAbstract`, `die_script`, `XYara`, `XStaticUnpacker`, `signatures`, `Detect-It-Easy` | Aggregated via `XScanEngine` |
| **Disassembly** | `XCapstone`, `XDisasmCore`, `XDisasmView`, `XInfoDB` | Wraps the Capstone C library |
| **UI Widgets** | `FormatWidgets`, `FormatDialogs`, `XHexView`, `XHexEdit`, `XEntropyWidget`, `XHashWidget`, `XDataConvertorWidget`, `XRegionsWidget`, `XMemoryMapWidget`, `XVisualizationWidget`, `XSymbolsWidget`, `XExtractorWidget`, `XExtractor`, `die_widget`, `nfd_widget`, `yara_widget`, `archive_widget`, `XDemangleWidget`, `XDynStructsWidget`, `XFileInfo`, `XAboutWidget`, `XOnlineTools`, `Controls`, `XQwt` | Reusable Qt widgets |
| **Infrastructure** | `XOptions`, `XShortcuts`, `XStyles`, `XTranslation`, `XUpdate`, `XGithub`, `build_tools` | Settings, theming, CI helpers |
| **Misc / Tools** | `XDemangle`, `XLLVMDemangler`, `XCppfilt`, `XDynStructs`, `XDynStructsEngine`, `XDecompiler`, `hex_templates` | Support utilities |

---

## Application Entry Point and Shell

The `gui_source/` directory is the only source code not in a submodule. It compiles into the `xpeviewer` binary.

| File | Role |
|---|---|
| `gui_source/main_gui.cpp` | `main()` entry point; creates `QApplication` and `GuiMainWindow` |
| `gui_source/guimainwindow.cpp` | `GuiMainWindow` — top-level window, file lifecycle, menu actions |
| `gui_source/guimainwindow.ui` | Qt Designer UI layout for `GuiMainWindow` |
| `gui_source/dialogabout.cpp` | `DialogAbout` — wraps `XAboutWidget` |
| `gui_source/dialogoptions.cpp` | `DialogOptions` — wraps settings panels from infrastructure submodules |
| `gui_source/rsrc.qrc` | Qt resource bundle (icons, images) |

The `gui_source/CMakeLists.txt` pulls in content from submodules via `.cmake` include files — for example, `FormatWidgets/PE/pewidget.cmake` and `XAboutWidget/xaboutwidget.cmake` — rather than adding the submodules as separate CMake targets [gui_source/CMakeLists.txt:34-48]().

**Runtime object graph: application shell to core submodule classes**

```mermaid
graph LR
    main_gui["main_gui.cpp\nmain()"]
    GuiMainWindow["GuiMainWindow\nguimainwindow.cpp"]
    XOptions["XOptions"]
    XShortcuts["XShortcuts"]
    XPE["XPE\n(Formats submodule)"]
    XInfoDB["XInfoDB"]
    PageViewer["PageViewer\n(FormatWidgets::PEWidget)"]
    PageClose["PageClose\n(no file state)"]
    DialogAbout["DialogAbout\ndialogabout.cpp"]
    DialogOptions["DialogOptions\ndialogoptins.cpp"]

    main_gui --> GuiMainWindow
    GuiMainWindow --> XOptions
    GuiMainWindow --> XShortcuts
    GuiMainWindow --> DialogAbout
    GuiMainWindow --> DialogOptions
    GuiMainWindow --> PageViewer
    GuiMainWindow --> PageClose
    PageViewer --> XPE
    PageViewer --> XInfoDB
```

Sources: [gui_source/CMakeLists.txt:37-48](), [gui_source/CMakeLists.txt:34-35]()

---

## Build-Time Dependency Graph

At compile time, the root `CMakeLists.txt` adds four `add_subdirectory` targets for native C/C++ libraries that must be built as static libraries before the main executable:

```mermaid
graph TD
    RootCMake["CMakeLists.txt\n(project: XPEViewer)"]
    XCppfilt["add_subdirectory(XCppfilt)"]
    XCapstone["add_subdirectory(XCapstone)\n→ libcapstone"]
    XArchive["add_subdirectory(XArchive)\n→ libbzip2, liblzma, libzlib, libppmd"]
    XYara["add_subdirectory(XYara)\n→ libyara"]
    gui_source["add_subdirectory(gui_source)\n→ xpeviewer binary"]

    RootCMake --> XCppfilt
    RootCMake --> XCapstone
    RootCMake --> XArchive
    RootCMake --> XYara
    RootCMake --> gui_source

    XCppfilt --> gui_source
    XCapstone --> gui_source
    XArchive --> gui_source
    XYara --> gui_source
```

The `gui_source` target then links against these static libs, plus Qt5 modules: `Widgets`, `Concurrent`, `OpenGL`, `PrintSupport`, `Svg`, `Sql`, `Network`, `Script`, `ScriptTools` [gui_source/CMakeLists.txt:64-85]().

Sources: [CMakeLists.txt:18-23](), [gui_source/CMakeLists.txt:64-85]()

---

## Data Flow Summary

The following diagram traces a file from disk through the major runtime subsystems to the UI.

**File analysis data flow**

```mermaid
flowchart TD
    File(["Input file\n(e.g. .exe, .dll)"])

    subgraph FormatLayer["Format Layer"]
        XPE["XPE\n(Formats/xpe.h)"]
        XArchive["XArchive"]
        XDEX["XDEX"]
        XPDF["XPDF"]
    end

    subgraph ScanLayer["Scanning Layer"]
        SpecAbstract["SpecAbstract"]
        StaticScan["StaticScan"]
        die_script["die_script\n(JS engine)"]
        XYara["XYara\n(YARA engine)"]
        XStaticUnpacker["XStaticUnpacker"]
        XScanEngine["XScanEngine\n(result aggregator)"]
        signatures["signatures/crypto.db"]
    end

    subgraph DisasmLayer["Disassembly Layer"]
        XCapstone["XCapstone\n(libcapstone wrapper)"]
        XDisasmCore["XDisasmCore"]
        XDisasmView["XDisasmView"]
        XInfoDB["XInfoDB\n(SQLite symbol DB)"]
    end

    subgraph UILayer["UI (FormatWidgets::PEWidget)"]
        HexTab["XHexView tab"]
        DisasmTab["XDisasmView tab"]
        EntropyTab["XEntropyWidget tab"]
        ScanTab["die_widget / nfd_widget / yara_widget"]
        HashTab["XHashWidget tab"]
        MemMapTab["XMemoryMapWidget tab"]
    end

    File --> XPE
    File --> XArchive
    File --> XDEX
    File --> XPDF

    XPE --> SpecAbstract
    XPE --> XDisasmCore
    signatures --> SpecAbstract
    SpecAbstract --> StaticScan
    StaticScan --> XScanEngine
    die_script --> XScanEngine
    XYara --> XScanEngine
    XStaticUnpacker --> XScanEngine

    XPE --> HexTab
    XScanEngine --> ScanTab
    XDisasmCore --> XCapstone
    XCapstone --> XDisasmView
    XInfoDB --> XDisasmView
    XDisasmView --> DisasmTab
    XPE --> EntropyTab
    XPE --> HashTab
    XPE --> MemMapTab
```

Sources: [.gitmodules:25-30](), [.gitmodules:31-33](), [.gitmodules:94-96](), [.gitmodules:151-153](), [gui_source/CMakeLists.txt:30-33]()

---

## Key Architectural Constraints

- **Qt5 required.** All UI components target Qt5. Qt6 source-level compatibility was added in v0.03 (see [changelog.txt:28]()) but the build system targets Qt5 explicitly.
- **C++11.** The `gui_source/CMakeLists.txt` sets `CMAKE_CXX_STANDARD 11` [gui_source/CMakeLists.txt:11-12]().
- **No runtime plugin loading.** All submodules are compiled and statically linked into the final binary; there is no plugin discovery at runtime.
- **Submodule coupling is intentional.** `FormatWidgets/PE/pewidget.cmake` is directly included by `gui_source/CMakeLists.txt` [gui_source/CMakeLists.txt:34](), meaning the PE viewer widget and all its transitive dependencies are compiled into the single `xpeviewer` executable.

---

