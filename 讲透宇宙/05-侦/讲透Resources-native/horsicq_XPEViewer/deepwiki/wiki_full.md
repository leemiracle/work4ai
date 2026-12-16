# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This page introduces XPEViewer: its purpose, supported platforms, major capabilities, and the high-level structure of the codebase. For details on any specific subsystem, follow the links to the relevant wiki sections below.

---

## What Is XPEViewer?

XPEViewer is a cross-platform **PE (Portable Executable) file viewer and editor** that runs on Windows, Linux, and macOS. It provides static analysis of PE files through an integrated set of tools: a hex editor, disassembler, entropy visualizer, file-type scanner, YARA engine, and structured field viewers for PE sections, headers, imports, exports, and more.

The application is a Qt5 desktop GUI assembled from over 50 independently versioned Git submodules, each of which provides a focused library or widget. See [Architecture](#2) for a detailed breakdown of how those layers relate.

Sources: [README.md:1-27](), [.gitmodules:1-163]()

---

## Supported Platforms

| Platform | Distribution Method |
|---|---|
| Windows (32-bit) | `.zip` archive (built on `windows-2022`) |
| Windows (64-bit) | `.zip` archive (built on `windows-2022`) |
| Linux (Ubuntu 22.04) | `.deb` package |
| Linux (Ubuntu 24.04) | `.deb` package |
| macOS | Build from source |

Sources: [README.md:6-10]()

---

## Major Capabilities

| Capability | Subsystem(s) Involved |
|---|---|
| PE header and section inspection | `Formats`, `FormatWidgets`, `FormatDialogs` |
| Hex view and editing | `XHexView`, `XHexEdit` |
| Disassembly | `XCapstone`, `XDisasmCore`, `XDisasmView` |
| File-type detection (Detect-It-Easy) | `die_script`, `XScanEngine`, `die_widget` |
| YARA scanning | `XYara`, `yara_widget` |
| NFD (signature-based) detection | `StaticScan`, `SpecAbstract`, `signatures`, `nfd_widget` |
| Entropy visualization | `XEntropyWidget`, `XVisualizationWidget` |
| Hash computation | `XHashWidget` |
| Symbol demangling | `XDemangle`, `XDemangleWidget`, `XLLVMDemangler`, `XCppfilt` |
| Dynamic structure overlay | `XDynStructs`, `XDynStructsEngine`, `XDynStructsWidget` |
| Archive inspection | `XArchive`, `archive_widget` |
| Static unpacking | `XStaticUnpacker` |
| Symbol/address database | `XInfoDB`, `XSymbolsWidget` |
| Memory map view | `XMemoryMapWidget` |
| Online tools integration | `XOnlineTools` |

Sources: [.gitmodules:1-163]()

---

## Codebase Structure at a Glance

The repository root contains the application entry point and GUI source in `gui_source/`, while all library dependencies are pulled in as Git submodules declared in [.gitmodules:1-163]().

**Top-level directory layout:**

```
XPEViewer/
├── gui_source/          # GuiMainWindow, dialogs, resources
├── Formats/             # submodule: PE/DEX/archive parsers
├── FormatWidgets/       # submodule: structured field viewers
├── XScanEngine/         # submodule: scan result aggregator
├── XCapstone/           # submodule: Capstone disasm wrapper
├── XHexView/            # submodule: hex viewer widget
├── die_script/          # submodule: Detect-It-Easy JS rules
├── signatures/          # submodule: crypto.db signature DB
├── build_tools/         # submodule: CI/CD helpers
├── CMakeLists.txt       # primary build definition
└── .gitmodules          # declares all 50+ submodules
```

Sources: [.gitmodules:1-163]()

---

## Subsystem Layer Diagram

The following diagram maps the four primary subsystem layers to their concrete submodule names as they appear in [.gitmodules:1-163]().

```mermaid
graph TD
    subgraph FormatLayer["Format Layer"]
        Formats["Formats"]
        XArchive["XArchive"]
        XDEX["XDEX"]
        XPDF["XPDF"]
    end

    subgraph ScanLayer["Scanning & Detection Layer"]
        XScanEngine["XScanEngine"]
        StaticScan["StaticScan"]
        SpecAbstract["SpecAbstract"]
        die_script["die_script"]
        XYara["XYara"]
        XStaticUnpacker["XStaticUnpacker"]
        signatures["signatures"]
    end

    subgraph DisasmLayer["Disassembly Layer"]
        XCapstone["XCapstone"]
        XDisasmCore["XDisasmCore"]
        XDisasmView["XDisasmView"]
        XInfoDB["XInfoDB"]
    end

    subgraph UILayer["UI Widget Layer"]
        FormatWidgets["FormatWidgets"]
        FormatDialogs["FormatDialogs"]
        XHexView["XHexView"]
        XEntropyWidget["XEntropyWidget"]
        XHashWidget["XHashWidget"]
        die_widget["die_widget"]
        yara_widget["yara_widget"]
        nfd_widget["nfd_widget"]
        XVisualizationWidget["XVisualizationWidget"]
        XExtractorWidget["XExtractorWidget"]
        XSymbolsWidget["XSymbolsWidget"]
        XMemoryMapWidget["XMemoryMapWidget"]
        XDynStructsWidget["XDynStructsWidget"]
    end

    subgraph AppInfra["Application Infrastructure"]
        XOptions["XOptions"]
        XShortcuts["XShortcuts"]
        XStyles["XStyles"]
        XTranslation["XTranslation"]
        XUpdate["XUpdate"]
        XGithub["XGithub"]
        build_tools["build_tools"]
    end

    FormatLayer --> ScanLayer
    FormatLayer --> DisasmLayer
    FormatLayer --> UILayer
    ScanLayer --> UILayer
    DisasmLayer --> UILayer
    AppInfra --> UILayer
```

Sources: [.gitmodules:1-163]()

---

## GUI Application Structure

The runtime application is built around `GuiMainWindow` in `gui_source/`. The diagram below associates the class names used in code with their roles.

```mermaid
graph TD
    GuiMainWindow["GuiMainWindow\n(gui_source/guimainwindow.cpp)"]

    subgraph Dialogs["Dialogs (gui_source/)"]
        DialogAbout["DialogAbout"]
        DialogOptions["DialogOptions"]
        DialogShortcuts["DialogShortcuts"]
        DialogDemangle["DialogDemangle"]
    end

    subgraph CentralContent["Central stacked widget"]
        PageViewer["PageViewer\n(PE analysis tabs)"]
        PageClose["PageClose\n(no file open)"]
    end

    subgraph ExternalModules["Key submodule classes consumed"]
        XOptions["XOptions"]
        XShortcuts["XShortcuts"]
        XPE["XPE\n(from Formats/)"]
        XInfoDB["XInfoDB\n(from XInfoDB/)"]
    end

    GuiMainWindow --> DialogAbout
    GuiMainWindow --> DialogOptions
    GuiMainWindow --> DialogShortcuts
    GuiMainWindow --> DialogDemangle
    GuiMainWindow --> CentralContent

    XOptions --> GuiMainWindow
    XShortcuts --> GuiMainWindow
    XPE --> PageViewer
    XInfoDB --> PageViewer
```

Sources: [.gitmodules:1-163](), [README.md:1-27]()

---

## Where to Go Next

| Topic | Wiki Page |
|---|---|
| Obtaining and running XPEViewer | [Getting Started](#1.1) |
| Submodule organization and layering | [Architecture](#2) |
| Format parsing (`Formats`, `XArchive`, `XDEX`, `XPDF`) | [Format Layer](#2.2) |
| Scanning pipeline (`XScanEngine`, `die_script`, `XYara`) | [Scanning and Detection Engine](#2.3) |
| Disassembly (`XCapstone`, `XDisasmCore`, `XDisasmView`) | [Disassembly Stack](#2.4) |
| UI widgets (`XHexView`, `XEntropyWidget`, etc.) | [UI Widget Layer](#2.5) |
| Settings, styles, localization | [Application Infrastructure](#2.6) |
| `GuiMainWindow`, file lifecycle, dialogs | [GUI Application](#3) |
| CMake configuration and build scripts | [Build System](#4) |
| Translation and contribution | [Contributing](#5) |

Sources: [README.md:1-14]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [build_libs/build_libs.pro](build_libs/build_libs.pro)
- [changelog.txt](changelog.txt)
- [gui_source/CMakeLists.txt](gui_source/CMakeLists.txt)

</details>



This page covers how to obtain and run XPEViewer, targeting users who want to install the tool on their machine. It covers two paths: downloading a pre-built binary and building from source. For a detailed description of the CMake configuration, see [Build System](#4) and [CMake Configuration](#4.1). For an overview of what XPEViewer is and its capabilities, see [Overview](#1).

---

## Onboarding Paths

There are two ways to get XPEViewer running:

| Path | When to use |
|---|---|
| **Pre-built binary** | You want to use XPEViewer on a supported platform without a compiler toolchain |
| **Build from source** | You need a custom build, are on an unsupported platform, or are contributing code |

**Onboarding Decision Flow**

```mermaid
flowchart TD
    Start["Start: want to run XPEViewer"]
    Q1{"Supported platform and\nno source changes needed?"}
    Start --> Q1

    Q1 -- "Yes" --> DownloadRelease["Download from GitHub Releases\n(.deb or .zip)"]
    Q1 -- "No" --> CloneRepo["git clone --recursive\nhorsicq/XPEViewer"]

    DownloadRelease --> RunInstructions["Follow docs/RUN.md"]
    CloneRepo --> BuildInstructions["Follow docs/BUILD.md\n(CMakeLists.txt)"]

    RunInstructions --> Launch["Launch xpeviewer binary"]
    BuildInstructions --> CMakeBuild["cmake + make → release/xpeviewer"]
    CMakeBuild --> Launch
```

Sources: [README.md:8-11](), [CMakeLists.txt:1-35]()

---

## Pre-Built Binaries

Pre-built binaries are produced by the CI/CD pipeline and attached to each GitHub release. The following platforms are covered:

| Platform | Artifact type | CI job |
|---|---|---|
| Ubuntu 22.04 (x86-64) | `.deb` package | `build_dpkg.sh` |
| Ubuntu 24.04 (x86-64) | `.deb` package | `build_dpkg.sh` |
| Windows 32-bit | `.zip` archive | `build_win_generic.cmd` |
| Windows 64-bit | `.zip` archive | `build_win_generic.cmd` |

macOS builds are supported in the CMake configuration ([CMakeLists.txt:11-16]()) but are not distributed as CI artifacts; macOS users must build from source.

After downloading, follow `docs/RUN.md` for platform-specific launch steps. On Linux, installing the `.deb` package places:

- The `xpeviewer` binary at the system binary directory
- Styles under `<libdir>/xpeviewer/qss` (from `XStyles/qss`)
- The signature database at `<libdir>/xpeviewer/signatures/crypto.db`
- Icons under the system `hicolor` icon theme directory

These install paths are declared in [CMakeLists.txt:24-35]().

---

## Building from Source

### Prerequisites

The build requires CMake ≥ 3.5, a C++11-capable compiler, and Qt 5. The full set of required Qt modules is:

| Qt module | Purpose |
|---|---|
| `Qt5::Widgets` | Main UI framework |
| `Qt5::Concurrent` | Threaded scanning |
| `Qt5::OpenGL` | Hex/visualization rendering |
| `Qt5::PrintSupport` | Print support |
| `Qt5::Svg` | SVG icon rendering |
| `Qt5::Sql` | Symbol and configuration databases |
| `Qt5::Network` | Online tools, update checks |
| `Qt5::Script` / `Qt5::ScriptTools` | DIE JavaScript rule engine |

Sources: [gui_source/CMakeLists.txt:19-29]()

Several native C libraries are also required as link targets:

| Library | Source submodule / origin |
|---|---|
| `capstone` | `XCapstone` submodule |
| `yara` | `XYara` submodule |
| `cppfilt` | `XCppfilt` submodule |
| `bzip2`, `lzma`, `zlib`, `ppmd` | `XArchive` submodule |
| `Wintrust`, `Crypt32` | Windows system (Windows only) |

Sources: [gui_source/CMakeLists.txt:64-85](), [CMakeLists.txt:18-22]()

### Clone

The repository uses Git submodules extensively. A shallow clone will be missing all dependencies:

```
git clone --recursive https://github.com/horsicq/XPEViewer
```

If you already cloned without `--recursive`:

```
git submodule update --init --recursive
```

### Build

The root `CMakeLists.txt` orchestrates the full build. It adds the four library subdirectories before the application target:

```
XCppfilt  → cppfilt
XCapstone → capstone
XArchive  → bzip2, lzma, zlib, ppmd
XYara     → yara
gui_source → xpeviewer (executable)
```

Sources: [CMakeLists.txt:18-22]()

A standard CMake out-of-source build:

```
mkdir build && cd build
cmake ..
make -j$(nproc)
```

The compiled binary is placed at `release/xpeviewer` as set by `CMAKE_RUNTIME_OUTPUT_DIRECTORY` in [gui_source/CMakeLists.txt:17]().

On Windows, the `CMakeLists.txt` hard-codes the Qt prefix path to `C:/Qt/5.15.2/msvc2019/` [CMakeLists.txt:6](). Adjust this if your Qt installation differs.

### Alternative: QMake (Libraries Only)

The file [build_libs/build_libs.pro:1-4]() provides a QMake `.pro` build that compiles only the four native library submodules (`XArchive`, `XCapstone`, `XCppfilt`, `XYara`). This is not a full build of the application; it exists as a helper for IDE environments that prefer `.pro` files.

---

## Source Layout After Clone

**Key directories and files involved in a build**

```mermaid
graph TD
    Root["XPEViewer/ (root)"]

    Root --> RootCMake["CMakeLists.txt\n(top-level build entry point)"]
    Root --> GuiSrc["gui_source/\n(application sources)"]
    Root --> Sigs["signatures/crypto.db\n(detection database)"]
    Root --> Styles["XStyles/qss/\n(UI stylesheets)"]
    Root --> SubXCapstone["XCapstone/\n(Capstone wrapper)"]
    Root --> SubXArchive["XArchive/\n(archive format support)"]
    Root --> SubXYara["XYara/\n(YARA engine)"]
    Root --> SubXCppfilt["XCppfilt/\n(C++ demangler)"]
    Root --> Docs["docs/\n(RUN.md, BUILD.md)"]

    GuiSrc --> GuiCMake["CMakeLists.txt\n(xpeviewer executable target)"]
    GuiSrc --> MainGui["main_gui.cpp\n(entry point)"]
    GuiSrc --> GuiMainWin["guimainwindow.cpp/.ui"]
    GuiSrc --> Resources["rsrc.qrc\n(bundled resources)"]

    RootCMake --> SubXCapstone
    RootCMake --> SubXArchive
    RootCMake --> SubXYara
    RootCMake --> SubXCppfilt
    RootCMake --> GuiSrc
```

Sources: [CMakeLists.txt:1-35](), [gui_source/CMakeLists.txt:1-86]()

---

## Version History Reference

The current release version is `0.06`. Notable milestones from [changelog.txt:1-48]():

| Version | Key additions |
|---|---|
| 0.06 | Ubuntu 25.10 bundle, CMake fix |
| 0.05 | YARA analysis, Ubuntu 24.04 bundle |
| 0.04 | VirusTotal analysis, Ubuntu 22.04 bundle |
| 0.03 | Qt6 source compatibility, Apple M1 bundle, editable HexView |
| 0.02 | CMake and autotools build systems, macOS PKG installer, AppImage |
| 0.01 | Initial release |

---

# Page: Architecture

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

# Page: Submodule Organization

# Submodule Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)

</details>



This page catalogs and categorizes all Git submodules declared in [.gitmodules:1-163](), grouping them by functional layer and explaining the role of each group. The full dependency stack—from raw binary parsing through UI presentation—is represented entirely via submodules; there is no monolithic "library" directory in the repository root.

For details about what each layer *does* at runtime, refer to the pages for each individual layer: Format Layer ([2.2](#2.2)), Scanning and Detection Engine ([2.3](#2.3)), Disassembly Stack ([2.4](#2.4)), UI Widget Layer ([2.5](#2.5)), and Application Infrastructure ([2.6](#2.6)).

---

## Summary Count

The `.gitmodules` file declares **54 submodules** across six functional groups.

| Group | Count | Purpose |
|---|---|---|
| Format Layer | 4 | Binary file format parsing |
| Scanning & Detection | 8 | Static analysis, detection, unpacking |
| Disassembly | 4 | Machine-code disassembly and symbol data |
| UI Widgets | 21 | Qt widgets shown in the main window |
| Application Infrastructure | 7 | Settings, themes, translations, build |
| Supporting Libraries | 10 | Engines and data backing the above |

---

## Layer Dependency Overview

**Diagram: Submodule Layer Stack**

```mermaid
graph TD
    subgraph fmt["Format Layer"]
        Formats["Formats"]
        XArchive["XArchive"]
        XDEX["XDEX"]
        XPDF["XPDF"]
    end

    subgraph scan["Scanning & Detection Layer"]
        XScanEngine["XScanEngine"]
        StaticScan["StaticScan"]
        SpecAbstract["SpecAbstract"]
        die_script["die_script"]
        DIE["Detect-It-Easy"]
        XYara["XYara"]
        XStaticUnpacker["XStaticUnpacker"]
        signatures["signatures"]
    end

    subgraph disasm["Disassembly Layer"]
        XCapstone["XCapstone"]
        XDisasmCore["XDisasmCore"]
        XDisasmView["XDisasmView"]
        XInfoDB["XInfoDB"]
    end

    subgraph ui["UI Widget Layer"]
        FormatWidgets["FormatWidgets"]
        FormatDialogs["FormatDialogs"]
        XHexView["XHexView"]
        XEntropyWidget["XEntropyWidget"]
        die_widget["die_widget"]
        yara_widget["yara_widget"]
        nfd_widget["nfd_widget"]
    end

    subgraph infra["Application Infrastructure"]
        XOptions["XOptions"]
        XShortcuts["XShortcuts"]
        XStyles["XStyles"]
        XTranslation["XTranslation"]
        XUpdate["XUpdate"]
        XGithub["XGithub"]
        build_tools["build_tools"]
    end

    fmt --> scan
    fmt --> disasm
    fmt --> ui
    scan --> ui
    disasm --> ui
    infra --> ui
```

Sources: [.gitmodules:1-163]()

---

## Format Layer

These four submodules form the lowest-level dependency tier. They parse binary structures and expose typed data to everything above them.

| Submodule | Path | Role |
|---|---|---|
| `Formats` | `Formats/` | PE, ELF, Mach-O, NE, LE, MS-DOS, and other executable format parsers. The central `XPE` class is used directly by `GuiMainWindow`. |
| `XArchive` | `XArchive/` | ZIP, 7-Zip, CAB, and other archive container parsers. |
| `XDEX` | `XDEX/` | Android Dalvik Executable (DEX) format parser. |
| `XPDF` | `XPDF/` | PDF document structure parser. |

Sources: [.gitmodules:1-3](), [.gitmodules:40-45](), [.gitmodules:91-93]()

---

## Scanning & Detection Layer

These submodules implement the file identification and classification pipeline. `XScanEngine` is the aggregation point; all other scan submodules feed results into it.

| Submodule | Path | Role |
|---|---|---|
| `XScanEngine` | `XScanEngine/` | Aggregates results from all scanner backends; the class `XScanEngine` is the single interface the UI calls. |
| `StaticScan` | `StaticScan/` | Signature-based static scanner that consumes `signatures`. |
| `SpecAbstract` | `SpecAbstract/` | Abstract specification-matching logic shared by `StaticScan`. |
| `die_script` | `die_script/` | JavaScript execution engine for Detect-It-Easy detection rules. |
| `Detect-It-Easy` | `Detect-It-Easy/` | Database of `.js` detection scripts (rules data, not engine code). |
| `XYara` | `XYara/` | Wrapper around the YARA matching engine. |
| `XStaticUnpacker` | `XStaticUnpacker/` | Identifies and unpacks statically packed executables before scanning. |
| `signatures` | `signatures/` | `crypto.db` — the binary signature database consumed by `StaticScan`. |

**Diagram: Scanning Submodule Relationships**

```mermaid
flowchart LR
    F(["Input File"])
    F --> Formats["Formats"]
    F --> XStaticUnpacker["XStaticUnpacker"]
    Formats --> SpecAbstract["SpecAbstract"]
    signatures["signatures\ncrypto.db"] --> SpecAbstract
    SpecAbstract --> StaticScan["StaticScan"]
    StaticScan --> XScanEngine["XScanEngine"]
    die_script["die_script\n.js rules"] --> XScanEngine
    DIE["Detect-It-Easy\nrules db"] --> die_script
    XYara["XYara"] --> XScanEngine
    XStaticUnpacker --> XScanEngine
    signatures --> XScanEngine
    XScanEngine --> die_widget["die_widget"]
    XScanEngine --> nfd_widget["nfd_widget"]
    XScanEngine --> yara_widget["yara_widget"]
```

Sources: [.gitmodules:25-30](), [.gitmodules:61-63](), [.gitmodules:106-111](), [.gitmodules:133-144](), [.gitmodules:145-147](), [.gitmodules:151-153](), [.gitmodules:160-162]()

---

## Disassembly Layer

Four submodules compose the disassembly stack. They have a strict bottom-up dependency order.

| Submodule | Path | Role |
|---|---|---|
| `XCapstone` | `XCapstone/` | C++ wrapper around the Capstone disassembly framework. Provides the raw instruction decode. |
| `XDisasmCore` | `XDisasmCore/` | Builds higher-level disassembly logic (basic blocks, cross-references) on top of `XCapstone`. |
| `XDisasmView` | `XDisasmView/` | Qt widget that renders the disassembly produced by `XDisasmCore`. |
| `XInfoDB` | `XInfoDB/` | SQLite-backed database of symbol names, comments, and known addresses. `XInfoDB` is initialized by `GuiMainWindow` at file-open time. |

**Diagram: Disassembly Submodule Stack**

```mermaid
graph TD
    XCapstone["XCapstone\n(Capstone C++ wrapper)"]
    XDisasmCore["XDisasmCore\n(block/xref analysis)"]
    XDisasmView["XDisasmView\n(Qt disassembly widget)"]
    XInfoDB["XInfoDB\n(symbol SQLite DB)"]

    XCapstone --> XDisasmCore
    XDisasmCore --> XDisasmView
    XInfoDB --> XDisasmView
```

Sources: [.gitmodules:31-33](), [.gitmodules:52-54](), [.gitmodules:94-96](), [.gitmodules:154-156]()

---

## UI Widget Layer

These submodules each provide one or more Qt widget classes shown in the main window's tabbed or docked panels. They consume data from the format, scanning, and disassembly layers but own no parsing logic themselves.

| Submodule | Path | Widget Class(es) | Displays |
|---|---|---|---|
| `FormatWidgets` | `FormatWidgets/` | `XPEWidget`, etc. | PE/ELF/format-specific tab panels |
| `FormatDialogs` | `FormatDialogs/` | Various `*Dialog` classes | Format-related pop-up dialogs |
| `Controls` | `Controls/` | Base control widgets | Shared reusable Qt controls |
| `XHexView` | `XHexView/` | `XHexView` | Read-only hex dump |
| `XHexEdit` | `XHexEdit/` | `XHexEdit` | Editable hex view |
| `XEntropyWidget` | `XEntropyWidget/` | `XEntropyWidget` | Per-section entropy chart |
| `XHashWidget` | `XHashWidget/` | `XHashWidget` | MD5/SHA1/SHA256 hashes |
| `XDataConvertorWidget` | `XDataConvertorWidget/` | `XDataConvertorWidget` | Byte-sequence type converter |
| `XRegionsWidget` | `XRegionsWidget/` | `XRegionsWidget` | Section/segment region list |
| `XMemoryMapWidget` | `XMemoryMapWidget/` | `XMemoryMapWidget` | Virtual memory map |
| `XVisualizationWidget` | `XVisualizationWidget/` | `XVisualizationWidget` | Binary byte-map visualization |
| `XSymbolsWidget` | `XSymbolsWidget/` | `XSymbolsWidget` | Import/export symbol table |
| `XExtractorWidget` | `XExtractorWidget/` | `XExtractorWidget` | Extracted string/data results |
| `XDynStructsWidget` | `XDynStructsWidget/` | `XDynStructsWidget` | Dynamic structure overlay |
| `XDemangleWidget` | `XDemangleWidget/` | `XDemangleWidget` | Demangled name viewer |
| `XAboutWidget` | `XAboutWidget/` | `XAboutWidget` | Application credits panel |
| `archive_widget` | `archive_widget/` | `ArchiveWidget` | Archive entry browser |
| `die_widget` | `die_widget/` | `DIEWidget` | Detect-It-Easy results |
| `yara_widget` | `yara_widget/` | `YARAWidget` | YARA match results |
| `nfd_widget` | `nfd_widget/` | `NFDWidget` | NFD scan results |
| `XQwt` | `XQwt/` | Qwt plotting classes | Charting backend used by entropy widget |

Sources: [.gitmodules:4-21](), [.gitmodules:46-54](), [.gitmodules:59-60](), [.gitmodules:67-69](), [.gitmodules:83-87](), [.gitmodules:97-99](), [.gitmodules:103-105](), [.gitmodules:112-117](), [.gitmodules:127-144](), [.gitmodules:148-150](), [.gitmodules:157-159]()

---

## Application Infrastructure

These submodules provide cross-cutting services consumed by the top-level GUI application and indirectly by widgets.

| Submodule | Path | Primary Class | Role |
|---|---|---|---|
| `XOptions` | `XOptions/` | `XOptions` | Persists and loads all user settings (QSettings wrapper). |
| `XShortcuts` | `XShortcuts/` | `XShortcuts` | Manages keyboard shortcut registration and lookup. |
| `XStyles` | `XStyles/` | `XStyles` | Loads Qt stylesheets; theming support. |
| `XTranslation` | `XTranslation/` | `XTranslation` | Loads `.qm` locale files; drives i18n. |
| `XUpdate` | `XUpdate/` | `XUpdate` | Checks for application updates. |
| `XGithub` | `XGithub/` | `XGithub` | GitHub REST API client used by `XUpdate`. |
| `build_tools` | `build_tools/` | Shell scripts | Platform build scripts (`build_dpkg.sh`, `build_win_generic.cmd`, etc.). |

Sources: [.gitmodules:22-24](), [.gitmodules:34-39](), [.gitmodules:55-57](), [.gitmodules:73-75](), [.gitmodules:121-126]()

---

## Supporting Libraries

These submodules provide engines and data files that back the widget and scanning layers but are not directly instantiated by the top-level GUI.

| Submodule | Path | Role |
|---|---|---|
| `XDemangle` | `XDemangle/` | Demangling orchestration; dispatches to `XLLVMDemangler` or `XCppfilt`. |
| `XLLVMDemangler` | `XLLVMDemangler/` | LLVM-based C++ name demangler backend. |
| `XCppfilt` | `XCppfilt/` | `c++filt`-compatible demangler backend. |
| `XDynStructs` | `XDynStructs/` | Data definitions for dynamic structure overlays. |
| `XDynStructsEngine` | `XDynStructsEngine/` | Parsing engine that applies `XDynStructs` definitions to binary data. |
| `XFileInfo` | `XFileInfo/` | General file metadata extraction (MIME type, timestamps, etc.). |
| `XExtractor` | `XExtractor/` | Core extraction logic for strings and embedded objects (used by `XExtractorWidget`). |
| `XDecompiler` | `XDecompiler/` | Decompiler engine integration point. |
| `XOnlineTools` | `XOnlineTools/` | HTTP client helpers for online lookup services. |
| `hex_templates` | `hex_templates/` | Data files (`.hxt` templates) consumed by the hex editor views. |

Sources: [.gitmodules:64-72](), [.gitmodules:76-93](), [.gitmodules:100-102](), [.gitmodules:109-111](), [.gitmodules:118-120](), [.gitmodules:130-132]()

---

## Complete Submodule Map

**Diagram: All 54 Submodules by Group**

```mermaid
graph LR
    subgraph FMT["Format Layer"]
        Formats["Formats"]
        XArchive["XArchive"]
        XDEX["XDEX"]
        XPDF["XPDF"]
    end

    subgraph SCAN["Scanning & Detection"]
        XScanEngine["XScanEngine"]
        StaticScan["StaticScan"]
        SpecAbstract["SpecAbstract"]
        die_script["die_script"]
        DetectItEasy["Detect-It-Easy"]
        XYara["XYara"]
        XStaticUnpacker["XStaticUnpacker"]
        signatures["signatures"]
    end

    subgraph DISASM["Disassembly"]
        XCapstone["XCapstone"]
        XDisasmCore["XDisasmCore"]
        XDisasmView["XDisasmView"]
        XInfoDB["XInfoDB"]
    end

    subgraph WIDGET["UI Widgets"]
        FormatWidgets["FormatWidgets"]
        FormatDialogs["FormatDialogs"]
        Controls["Controls"]
        XHexView["XHexView"]
        XHexEdit["XHexEdit"]
        XEntropyWidget["XEntropyWidget"]
        XHashWidget["XHashWidget"]
        XDataConvertorWidget["XDataConvertorWidget"]
        XRegionsWidget["XRegionsWidget"]
        XMemoryMapWidget["XMemoryMapWidget"]
        XVisualizationWidget["XVisualizationWidget"]
        XSymbolsWidget["XSymbolsWidget"]
        XExtractorWidget["XExtractorWidget"]
        XDynStructsWidget["XDynStructsWidget"]
        XDemangleWidget["XDemangleWidget"]
        XAboutWidget["XAboutWidget"]
        archive_widget["archive_widget"]
        die_widget["die_widget"]
        yara_widget["yara_widget"]
        nfd_widget["nfd_widget"]
        XQwt["XQwt"]
    end

    subgraph INFRA["Infrastructure"]
        XOptions["XOptions"]
        XShortcuts["XShortcuts"]
        XStyles["XStyles"]
        XTranslation["XTranslation"]
        XUpdate["XUpdate"]
        XGithub["XGithub"]
        build_tools["build_tools"]
    end

    subgraph SUPPORT["Supporting Libraries"]
        XDemangle["XDemangle"]
        XLLVMDemangler["XLLVMDemangler"]
        XCppfilt["XCppfilt"]
        XDynStructs["XDynStructs"]
        XDynStructsEngine["XDynStructsEngine"]
        XFileInfo["XFileInfo"]
        XExtractor["XExtractor"]
        XDecompiler["XDecompiler"]
        XOnlineTools["XOnlineTools"]
        hex_templates["hex_templates"]
    end
```

Sources: [.gitmodules:1-163]()

---

# Page: Format Layer

# Format Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)

</details>



This page documents the **Format Layer** — the lowest tier in XPEViewer's dependency stack. These submodules are responsible for parsing, validating, and providing structured access to binary file data. Every higher layer (scanning, disassembly, UI widgets) consumes data produced here.

For how the Format Layer connects upward to scanning and detection, see [Scanning and Detection Engine](#2.3). For the disassembly layer's dependence on format data, see [Disassembly Stack](#2.4). For the UI components that render format data, see [UI Widget Layer](#2.5).

---

## Role in the Architecture

The Format Layer is the entry point for all file data in XPEViewer. When a file is opened, a format parser is instantiated to validate the file and expose its internal structure (headers, sections, imports, etc.) as typed, queryable objects. All other subsystems receive a pre-parsed handle rather than a raw byte stream.

This design means that detection rules, disassemblers, and UI widgets never need to interpret raw bytes themselves — they operate on structured objects provided by the Format Layer.

**Format Layer dependency direction:**

```mermaid
graph LR
    FormatLayer["Format Layer"] --> ScanLayer["Scanning & Detection Layer"]
    FormatLayer --> DisasmLayer["Disassembly Layer"]
    FormatLayer --> UILayer["UI Widget Layer"]
```

Sources: [.gitmodules:1-162]()

---

## Submodule Summary

The Format Layer is composed of four Git submodules declared in [.gitmodules:1-162]():

| Submodule | Local Path | Primary Responsibility |
|---|---|---|
| `Formats` | `Formats/` | Core binary format parsers: PE, ELF, Mach-O, DEX, NE, LE, and others |
| `XArchive` | `XArchive/` | Archive container formats: ZIP, RAR, 7z, CAB, etc. |
| `XDEX` | `XDEX/` | Android Dalvik Executable (`.dex`) format |
| `XPDF` | `XPDF/` | PDF document format |

Sources: [.gitmodules:1-3](), [.gitmodules:40-45](), [.gitmodules:91-93]()

---

## Formats

The `Formats` submodule ([.gitmodules:1-3]()) is the foundation of the entire codebase. It provides a class hierarchy rooted at a common binary-reading base class, with format-specific subclasses for each supported executable type.

The key public class used by the application is `XPE`, which is instantiated directly by `PageViewer` (the main content area) to validate and inspect an opened PE file. `XPE` exposes structured access to the PE header, section table, import/export directories, resources, and overlay data.

**Class hierarchy in the `Formats` submodule:**

```mermaid
classDiagram
    class XBinary {
        <<base>>
        +isValid()
        +getFileType()
        +getMemoryMap()
        +read_uint32()
        +read_array()
    }
    class XPE {
        +getNtHeaders()
        +getSections()
        +getImports()
        +getExports()
        +getResources()
        +getDataDirectory()
    }
    class XELF {
        +getElf_Ehdr()
        +getSections()
        +getProgramHeaders()
    }
    class XMachO {
        +getMachHeader()
        +getCommands()
    }
    class XDEX_inner["XDEX (inner)"] {
        +getHeader()
        +getClasses()
    }
    XBinary <|-- XPE
    XBinary <|-- XELF
    XBinary <|-- XMachO
    XBinary <|-- XDEX_inner
```

> **Note:** `XDEX (inner)` here refers to the DEX parser class *within* the `Formats` submodule. The `XDEX` submodule (see below) is a separately versioned extension of that parser.

The `Formats` submodule also provides `XFormats`, a static dispatcher class used to detect a file's format and instantiate the correct parser.

Sources: [.gitmodules:1-3]()

---

## XArchive

The `XArchive` submodule ([.gitmodules:40-42]()) handles container/archive formats. It provides an `XArchive` base class and concrete subclasses for specific archive types. The widget layer uses this via `archive_widget` ([.gitmodules:112-114]()) to browse archive contents directly within XPEViewer.

Archive subclasses follow the same `XBinary`-rooted pattern as the rest of the Format Layer, enabling the scanning engine to iterate over archive entries and apply detection rules to each contained file.

**Archive format dispatch:**

```mermaid
graph TD
    XArchive_base["XArchive (base)"] --> XZIP["XZIP"]
    XArchive_base --> XRAR["XRAR"]
    XArchive_base --> X7ZIP["X7ZIP"]
    XArchive_base --> XCAB["XCAB"]
    XZIP --> archive_widget["archive_widget"]
    XRAR --> archive_widget
    X7ZIP --> archive_widget
    XCAB --> archive_widget
```

Sources: [.gitmodules:40-42](), [.gitmodules:112-114]()

---

## XDEX

The `XDEX` submodule ([.gitmodules:43-45]()) provides an extended parser specifically for Android `.dex` files (Dalvik Executable format). While the `Formats` submodule includes basic DEX support, `XDEX` is a separate versioned submodule that extends that support with more detailed class, method, and string table access.

`XDEX` is consumed both by the scanning layer (to detect Android packers and obfuscators) and by `FormatWidgets` (to display DEX internals in the UI).

Sources: [.gitmodules:43-45]()

---

## XPDF

The `XPDF` submodule ([.gitmodules:91-93]()) handles parsing of PDF documents. This allows XPEViewer to inspect PDF internal structure (cross-reference tables, object streams, trailer dictionaries) and pass that data to the scanning engine for detection of embedded malicious content or shellcode.

Sources: [.gitmodules:91-93]()

---

## Supporting Format Submodules

Two additional submodules in the codebase are closely tied to the Format Layer's data model:

| Submodule | Local Path | Role |
|---|---|---|
| `XFileInfo` | `XFileInfo/` | Extracts high-level file metadata (hashes, strings, entropy) from any `XBinary`-backed object |
| `XDynStructs` | `XDynStructs/` | Defines structure overlays that can be applied to raw binary regions using format-aware positioning |
| `XDynStructsEngine` | `XDynStructsEngine/` | Runtime engine that evaluates `XDynStructs` definitions against live `XBinary` data |
| `XDynStructsWidget` | `XDynStructsWidget/` | UI widget that displays `XDynStructsEngine` output |

These are not format parsers themselves, but they depend directly on `XBinary`-derived objects and do not function without the Format Layer.

Sources: [.gitmodules:79-87](), [.gitmodules:88-90]()

---

## How the Format Layer Connects to Higher Layers

The diagram below maps Format Layer classes to the specific consuming code entities in upper layers.

```mermaid
flowchart TD
    subgraph FormatLayer["Format Layer"]
        XBinary["XBinary"]
        XPE["XPE"]
        XArchive_cls["XArchive"]
        XDEX_cls["XDEX"]
        XPDF_cls["XPDF"]
        XFormats["XFormats (dispatcher)"]
    end

    subgraph ScanLayer["Scanning & Detection Layer"]
        SpecAbstract["SpecAbstract"]
        StaticScan["StaticScan"]
    end

    subgraph DisasmLayer["Disassembly Layer"]
        XDisasmCore["XDisasmCore"]
    end

    subgraph UILayer["UI Widget Layer"]
        FormatWidgets["FormatWidgets"]
        FormatDialogs["FormatDialogs"]
        archive_widget_node["archive_widget"]
        XFileInfo_node["XFileInfo"]
    end

    subgraph App["GUI Application"]
        PageViewer["PageViewer"]
    end

    XFormats -->|"detects format,\ninstantiates"| XPE
    XFormats -->|"detects format,\ninstantiates"| XArchive_cls
    XFormats -->|"detects format,\ninstantiates"| XDEX_cls
    XFormats -->|"detects format,\ninstantiates"| XPDF_cls

    XBinary --> SpecAbstract
    XBinary --> StaticScan
    XBinary --> XDisasmCore
    XBinary --> FormatWidgets
    XBinary --> XFileInfo_node

    XPE --> PageViewer
    XPE --> FormatWidgets
    XPE --> FormatDialogs

    XArchive_cls --> archive_widget_node
    XDEX_cls --> FormatWidgets
```

Sources: [.gitmodules:1-162]()

---

## Data Flow Summary

When a file is opened in XPEViewer, the Format Layer is the first code to execute on it:

1. `XFormats` inspects the file's magic bytes and structure to determine its type.
2. The appropriate parser class (e.g., `XPE`) is instantiated over the file's `QIODevice`.
3. `isValid()` is called to confirm the file matches the expected format.
4. The parser object is passed to `PageViewer`, which hands it to `FormatWidgets`, the scan engine, and the disassembler.
5. All subsequent analysis operates on the structured parser object rather than raw bytes.

This single-parse, pass-by-reference model avoids redundant I/O and ensures all layers operate on a consistent view of the file.

Sources: [.gitmodules:1-3](), [.gitmodules:40-45](), [.gitmodules:91-93]()

---

# Page: Scanning and Detection Engine

# Scanning and Detection Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)

</details>



This page covers the scanning and detection subsystem of XPEViewer: the components that identify compilers, packers, protectors, crypto constants, and other signatures present in a loaded binary. This subsystem is distinct from the format-parsing layer (see [Format Layer](#2.2)) and from the UI widgets that display results (see [UI Widget Layer](#2.5)).

---

## Purpose

When a file is loaded into XPEViewer, it is passed through a multi-engine detection pipeline. Each engine applies a different analysis technique: bytecode-level signature matching, JavaScript-based heuristic rules, YARA rules, and static unpacking. The results from all engines are aggregated by `XScanEngine` and routed to the appropriate result widget for display.

---

## Component Inventory

The scanning subsystem is composed entirely of independently versioned Git submodules. All declarations are in [.gitmodules](.gitmodules).

| Submodule | Path | Role |
|-----------|------|------|
| `XScanEngine` | `XScanEngine/` | Central aggregator; merges results from all engines |
| `SpecAbstract` | `SpecAbstract/` | Abstract detection logic; format-aware signature matching |
| `StaticScan` | `StaticScan/` | Concrete scan runner built on top of `SpecAbstract` |
| `signatures` | `signatures/` | Database of known crypto constants (`crypto.db`) |
| `die_script` | `die_script/` | Detect-It-Easy JavaScript detection rule engine |
| `Detect-It-Easy` | `Detect-It-Easy/` | The bundled DIE rule set (`.de` scripts) |
| `XYara` | `XYara/` | Qt wrapper around the YARA pattern-matching engine |
| `XStaticUnpacker` | `XStaticUnpacker/` | Static unpacker; pre-processes packed input before detection |
| `XExtractor` | `XExtractor/` | Extraction logic operating on scan results |
| `XExtractorWidget` | `XExtractorWidget/` | UI widget for `XExtractor` output |
| `die_widget` | `die_widget/` | UI widget displaying DIE scan results |
| `nfd_widget` | `nfd_widget/` | UI widget displaying NFD (nauz file detector) results |
| `yara_widget` | `yara_widget/` | UI widget displaying YARA scan results |

Sources: [.gitmodules:25-30](), [.gitmodules:106-108](), [.gitmodules:133-145](), [.gitmodules:115-120](), [.gitmodules:151-162]()

---

## Pipeline Overview

**Diagram: Detection Pipeline Data Flow (code-entity view)**

```mermaid
flowchart TD
    InputFile["Input file\n(on-disk or mapped)"]

    subgraph Unpacking["Pre-processing"]
        XStaticUnpacker["XStaticUnpacker"]
    end

    subgraph FormatLayer["Format Layer (see §2.2)"]
        Formats["Formats\n(XPE, XDEX, XArchive, ...)"]
    end

    subgraph Detection["Detection Engines"]
        SpecAbstract["SpecAbstract\n(abstract detect logic)"]
        StaticScan["StaticScan\n(scan runner)"]
        die_script["die_script\n(JS rule engine)"]
        XYara["XYara\n(YARA wrapper)"]
        signatures_db["signatures/crypto.db\n(constant DB)"]
    end

    XScanEngine["XScanEngine\n(result aggregator)"]

    subgraph ResultWidgets["Result Widgets"]
        die_widget["die_widget"]
        nfd_widget["nfd_widget"]
        yara_widget["yara_widget"]
        XExtractor["XExtractor → XExtractorWidget"]
    end

    InputFile --> XStaticUnpacker
    InputFile --> Formats

    XStaticUnpacker --> XScanEngine

    Formats --> SpecAbstract
    signatures_db --> SpecAbstract
    signatures_db --> XScanEngine
    SpecAbstract --> StaticScan
    StaticScan --> XScanEngine

    die_script --> XScanEngine
    XYara --> XScanEngine

    XScanEngine --> die_widget
    XScanEngine --> nfd_widget
    XScanEngine --> yara_widget
    XScanEngine --> XExtractor
```

Sources: [.gitmodules:25-30](), [.gitmodules:106-108](), [.gitmodules:133-145](), [.gitmodules:151-162]()

---

## Component Details

### XScanEngine

`XScanEngine` is the central result aggregator. It does not perform detection itself; instead, it:

- Accepts result structures from each detection engine.
- Normalises results into a unified format.
- Routes normalised records to the appropriate display widget (`die_widget`, `nfd_widget`, `yara_widget`).
- Supplies results to `XExtractor` for extraction operations.

It sits at the boundary between the detection engines and the UI layer.

Sources: [.gitmodules:151-153]()

---

### SpecAbstract and StaticScan

`SpecAbstract` provides the abstract base for format-aware binary signature detection. It receives a parsed format object (e.g. an `XPE` instance from the Format Layer) and applies signature matching logic against it.

`StaticScan` is the concrete scan runner that builds on `SpecAbstract`. It orchestrates the detection pass over a file using `SpecAbstract`'s detection methods and the `signatures/crypto.db` constant database.

**Diagram: SpecAbstract / StaticScan relationship to other components**

```mermaid
classDiagram
    class SpecAbstract {
        +detect(formatObject)
        +matchSignatures(db)
    }
    class StaticScan {
        +scan(file)
        +collectResults()
    }
    class XScanEngine {
        +addResult(record)
        +getResults()
    }
    class signatures {
        +crypto_db
    }
    class Formats {
        +XPE
        +XDEX
        +XArchive
    }

    Formats --> SpecAbstract : "parsed object"
    signatures --> SpecAbstract : "crypto.db lookup"
    SpecAbstract <|-- StaticScan : "implements"
    StaticScan --> XScanEngine : "submits results"
```

Sources: [.gitmodules:25-30](), [.gitmodules:61-63]()

---

### signatures (crypto.db)

The `signatures` submodule provides a flat-file database (`crypto.db`) of known cryptographic constants and algorithm signatures (e.g. AES S-boxes, RC4 key schedules, CRC tables).

- Consumed by `SpecAbstract` during the signature-matching pass.
- Also referenced directly by `XScanEngine` for supplementary lookups.
- At install time, `crypto.db` is deployed alongside the binary (see the CMake install rules covered in [Build System](#4)).

Sources: [.gitmodules:61-63]()

---

### die_script (Detect-It-Easy)

`die_script` is the JavaScript rule engine that powers Detect-It-Easy (DIE) detection. Detection rules are authored as `.de` JavaScript files and are bundled in the `Detect-It-Easy` submodule.

At runtime:
1. `die_script` loads the `.de` rule files from the `Detect-It-Easy/` directory.
2. Each rule is evaluated against the target file using an embedded JavaScript interpreter (Qt Script).
3. Matched results (compiler name, version, packer, etc.) are submitted to `XScanEngine`.
4. `die_widget` renders those results in the UI.

| Item | Details |
|------|---------|
| Rule language | JavaScript (`.de` files) |
| Rule set location | `Detect-It-Easy/` submodule |
| JS runtime | Qt Script (`Qt5::Script`) |
| UI consumer | `die_widget` |

Sources: [.gitmodules:106-108](), [.gitmodules:145-147](), [.gitmodules:142-144]()

---

### XYara

`XYara` is a Qt wrapper around the [YARA](https://virustotal.github.io/yara/) pattern-matching engine. It allows YARA rules to be applied to a loaded file directly within the XPEViewer process.

- Results are submitted to `XScanEngine`.
- The `yara_widget` displays matched rule names, metadata, and matched byte offsets.
- YARA rule files can be configured via `XOptions` settings (see [Options and Configuration](#3.2)).

Sources: [.gitmodules:133-135](), [.gitmodules:136-138]()

---

### XStaticUnpacker

`XStaticUnpacker` handles pre-processing of packed executables before the main detection pass. It:

- Attempts to identify and reverse known packing schemes.
- Provides an unpacked memory image to `XScanEngine`.
- Does not modify the on-disk file.

This allows subsequent detection engines (DIE, YARA, StaticScan) to operate against the logical unpacked content rather than the raw packed bytes, improving detection accuracy for common packers.

Sources: [.gitmodules:160-162]()

---

### XExtractor and XExtractorWidget

`XExtractor` operates downstream of `XScanEngine`. It takes aggregated scan results and extracts embedded artefacts (strings, resources, overlays, embedded files) from the scanned binary. The extracted items are displayed via `XExtractorWidget`.

Sources: [.gitmodules:115-120]()

---

## Result Widget Routing

**Diagram: XScanEngine to result widget dispatch**

```mermaid
flowchart LR
    XScanEngine["XScanEngine"]

    subgraph Widgets["UI Widgets (see §2.5)"]
        die_widget["die_widget\n(DIE matches)"]
        nfd_widget["nfd_widget\n(NFD matches)"]
        yara_widget["yara_widget\n(YARA rule hits)"]
        XExtractorWidget["XExtractorWidget\n(extracted artefacts)"]
    end

    XScanEngine -->|"DIE results"| die_widget
    XScanEngine -->|"NFD results"| nfd_widget
    XScanEngine -->|"YARA results"| yara_widget
    XScanEngine -->|"via XExtractor"| XExtractorWidget
```

Each widget renders one category of result independently. A user can inspect DIE, NFD, and YARA outputs in parallel tabs within the `PageViewer` central widget (see [Main Window](#3.1)).

Sources: [.gitmodules:136-144](), [.gitmodules:115-120]()

---

## Position in the Dependency Stack

The scanning subsystem depends on the Format Layer (see [Format Layer](#2.2)) because detection engines require a parsed representation of the binary, not just raw bytes. The UI widgets that display results are part of the UI Widget Layer (see [UI Widget Layer](#2.5)).

```mermaid
graph BT
    FormatLayer["Format Layer\n(XPE, XDEX, XArchive, ...)"]
    ScanLayer["Scanning & Detection Layer\n(XScanEngine, StaticScan, SpecAbstract,\ndie_script, XYara, XStaticUnpacker,\nsignatures)"]
    UILayer["UI Widget Layer\n(die_widget, nfd_widget,\nyara_widget, XExtractorWidget)"]

    FormatLayer --> ScanLayer
    ScanLayer --> UILayer
```

Sources: [.gitmodules:1-162]()

---

# Page: Disassembly Stack

# Disassembly Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)

</details>



This page documents the four submodules that together form the disassembly subsystem of XPEViewer: `XCapstone`, `XDisasmCore`, `XDisasmView`, and `XInfoDB`. It covers what each component does, how they depend on each other, and how they compose to produce an interactive disassembly view from a binary.

For the UI widgets that host this stack (e.g. the disassembly tab inside the PE viewer), see [UI Widget Layer](#2.5). For settings that configure the disassembly display, see [Options and Configuration](#3.2).

---

## Overview

The disassembly stack is a vertical pipeline: raw bytes from the Format Layer are decoded by a Capstone wrapper, enriched with symbol information from a database, passed through a core logic layer, and finally rendered in a Qt custom view widget.

**Layer summary:**

| Submodule | Path | Role |
|---|---|---|
| `XCapstone` | `XCapstone/` | Thin C++ wrapper around the Capstone disassembly engine |
| `XDisasmCore` | `XDisasmCore/` | Architecture-aware disassembly logic; consumes `XCapstone` |
| `XInfoDB` | `XInfoDB/` | SQLite-backed symbol/address/comment database |
| `XDisasmView` | `XDisasmView/` | Qt custom paint widget that renders the disassembly UI |

Sources: [.gitmodules:31-33](), [.gitmodules:52-54](), [.gitmodules:94-96](), [.gitmodules:154-156]()

---

## Component Dependencies

**Diagram: Disassembly stack dependency graph**

```mermaid
graph TD
    FormatLayer["Format Layer\n(XPE, XDEX, XArchive, etc.)"]
    XCapstone["XCapstone\n(Capstone C++ wrapper)"]
    XDisasmCore["XDisasmCore\n(disassembly logic)"]
    XInfoDB["XInfoDB\n(symbol/address DB)"]
    XDisasmView["XDisasmView\n(Qt paint widget)"]
    UILayer["UI Widget Layer\n(FormatWidgets / FormatDialogs)"]

    FormatLayer -->|"raw bytes / mapped regions"| XCapstone
    FormatLayer -->|"section/segment info"| XDisasmCore
    XCapstone -->|"cs_insn structs"| XDisasmCore
    XInfoDB -->|"symbols, labels, comments"| XDisasmCore
    XDisasmCore -->|"decoded instruction records"| XDisasmView
    XInfoDB -->|"address annotations"| XDisasmView
    XDisasmView --> UILayer
```

Sources: [.gitmodules:31-33](), [.gitmodules:52-54](), [.gitmodules:94-96](), [.gitmodules:154-156]()

---

## XCapstone

`XCapstone` is a Git submodule located at `XCapstone/`. It wraps the [Capstone](https://www.capstone-engine.org/) multi-architecture disassembly framework in idiomatic C++/Qt style, isolating the rest of the codebase from Capstone's C API.

**Key responsibilities:**
- Opening and closing a `csh` (Capstone handle) for a given architecture and mode.
- Exposing a Qt-friendly API over `cs_disasm` to iterate over instructions.
- Mapping Capstone's architecture constants to the architecture identifiers used by the rest of the XPEViewer stack.

`XCapstone` has no dependency on the Format Layer or any other XPEViewer submodule — it is a pure adapter over the Capstone C library. This makes it independently testable and reusable outside of XPEViewer.

---

## XDisasmCore

`XDisasmCore` is a Git submodule located at `XDisasmCore/`. It sits directly on top of `XCapstone` and provides the higher-level disassembly operations that the UI needs.

**Key responsibilities:**
- Determining the correct Capstone architecture and mode from format metadata (e.g. PE machine type, bitness).
- Walking a binary region instruction-by-instruction, calling `XCapstone` for each decode step.
- Resolving cross-references and branch targets.
- Accepting annotations from `XInfoDB` (symbol names, function start/end markers, inline comments) and attaching them to decoded instruction records.
- Producing a structured list of disassembly records that `XDisasmView` can render.

`XDisasmCore` is the only layer in the stack that is aware of both binary structure (from the Format Layer) and symbol data (from `XInfoDB`). It acts as the integration point between raw decoding and annotated output.

---

## XInfoDB

`XInfoDB` is a Git submodule located at `XInfoDB/`. It provides a persistent, queryable database of addresses, symbols, function boundaries, and comments associated with a binary.

**Key responsibilities:**
- Storing and retrieving symbol names keyed by virtual address.
- Storing analyst-added comments attached to specific addresses.
- Tracking function start and end addresses.
- Backing all of this with SQLite so that annotations survive across sessions.

`XInfoDB` is consumed by two layers simultaneously:
1. **`XDisasmCore`** — to resolve symbol names during instruction decoding.
2. **`XDisasmView`** — to display inline annotations in the rendered view.

`XInfoDB` is also initialized at the application level in `PageViewer` (see [Main Window](#3.1)), which sets up the database file path before the disassembly tab is opened.

---

## XDisasmView

`XDisasmView` is a Git submodule located at `XDisasmView/`. It is a Qt widget that renders the disassembly output produced by `XDisasmCore`.

**Key responsibilities:**
- Custom-painting instruction rows (address, bytes, mnemonic, operands, comments).
- Virtual scrolling over large disassembly buffers — only visible rows are decoded on demand.
- Highlighting the currently selected instruction.
- Providing context menus for actions such as jumping to an address, copying disassembly text, and cross-reference navigation.
- Receiving keyboard shortcuts via `XShortcuts` (see [Application Infrastructure](#2.6)).

`XDisasmView` is configured at startup via options managed by `XDisasmViewOptionsWidget` (part of the `DialogOptions` dialog, see [Options and Configuration](#3.2)).

---

## Data Flow: Binary to Rendered Disassembly

**Diagram: Instruction decode and render pipeline (class/function level)**

```mermaid
sequenceDiagram
    participant FmtLayer as "Format Layer (XPE)"
    participant Core as "XDisasmCore"
    participant Cap as "XCapstone"
    participant DB as "XInfoDB"
    participant View as "XDisasmView"

    FmtLayer->>Core: "provide mapped region + arch metadata"
    Core->>Cap: "open handle: cs_open(arch, mode)"
    loop "for each visible offset"
        Core->>Cap: "decode: cs_disasm(bytes, offset)"
        Cap-->>Core: "cs_insn record"
        Core->>DB: "query symbol/comment at address"
        DB-->>Core: "annotation (optional)"
        Core-->>View: "annotated instruction record"
    end
    View->>View: "paintEvent: draw rows"
```

Sources: [.gitmodules:31-33](), [.gitmodules:52-54](), [.gitmodules:94-96](), [.gitmodules:154-156]()

---

## Relationship to the Rest of the Application

**Diagram: Disassembly stack as seen from the full application (code entity names)**

```mermaid
graph LR
    subgraph AppLayer["Application (gui_source/)"]
        PageViewer["PageViewer"]
        XInfoDBInit["XInfoDB init\n(path setup)"]
    end

    subgraph DisasmStack["Disassembly Stack"]
        XDisasmView["XDisasmView\n(Qt widget)"]
        XDisasmCore["XDisasmCore\n(decode logic)"]
        XInfoDB["XInfoDB\n(SQLite annotations)"]
        XCapstone["XCapstone\n(Capstone wrapper)"]
    end

    subgraph FormatStack["Format Layer"]
        XPE["XPE\n(PE parser)"]
    end

    subgraph InfraLayer["Infrastructure"]
        XOptions["XOptions\n(settings)"]
        XShortcuts["XShortcuts\n(keybindings)"]
        XDisasmViewOpts["XDisasmViewOptionsWidget"]
    end

    PageViewer --> XDisasmView
    PageViewer --> XInfoDBInit
    XInfoDBInit --> XInfoDB
    XPE --> XDisasmCore
    XDisasmCore --> XCapstone
    XDisasmCore --> XInfoDB
    XDisasmView --> XDisasmCore
    XDisasmView --> XInfoDB
    XOptions --> XDisasmView
    XShortcuts --> XDisasmView
    XDisasmViewOpts --> XOptions
```

Sources: [.gitmodules:31-33](), [.gitmodules:52-54](), [.gitmodules:94-96](), [.gitmodules:154-156]()

---

## Summary of Submodule Locations

| Component | `.gitmodules` entry | Remote |
|---|---|---|
| `XCapstone` | [.gitmodules:31-33]() | `https://github.com/horsicq/XCapstone.git` |
| `XDisasmView` | [.gitmodules:52-54]() | `https://github.com/horsicq/XDisasmView.git` |
| `XInfoDB` | [.gitmodules:94-96]() | `https://github.com/horsicq/XInfoDB` |
| `XDisasmCore` | [.gitmodules:154-156]() | `https://github.com/horsicq/XDisasmCore.git` |

---

# Page: UI Widget Layer

# UI Widget Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This page documents the collection of reusable Qt widget submodules that form the visual interface layer of XPEViewer. These widgets consume structured data from the Format Layer (see [2.2](#2.2)), scan results from the Scanning and Detection Engine (see [2.3](#2.3)), and disassembly output from the Disassembly Stack (see [2.4](#2.4)), and present that data to the user.

This page does **not** cover the top-level application shell (`GuiMainWindow`, `PageViewer`, dialogs) — those are described in [3 (GUI Application)](#3). It also does not cover the application infrastructure widgets that manage settings or shortcuts (`XOptions`, `XShortcuts`, `XStyles`) — those are described in [2.6](#2.6).

---

## Position in the Architecture

The UI Widget Layer sits at the top of the dependency stack. Every widget submodule depends on at least one lower layer; none of the lower layers depend on the widgets.

**Diagram: Widget Layer Dependencies**

```mermaid
graph BT
    subgraph "FormatLayer"
        Formats["Formats"]
        XArchive["XArchive"]
        XDEX["XDEX"]
        XPDF["XPDF"]
    end

    subgraph "ScanLayer"
        XScanEngine["XScanEngine"]
        StaticScan["StaticScan"]
        XYara["XYara"]
        die_script["die_script"]
        XExtractor["XExtractor"]
    end

    subgraph "DisasmLayer"
        XDisasmCore["XDisasmCore"]
        XInfoDB["XInfoDB"]
        XCapstone["XCapstone"]
    end

    subgraph "AppInfra"
        XOptions["XOptions"]
        XShortcuts["XShortcuts"]
        XStyles["XStyles"]
    end

    subgraph "UIWidgetLayer"
        FormatWidgets["FormatWidgets"]
        FormatDialogs["FormatDialogs"]
        XHexView["XHexView"]
        XDisasmView["XDisasmView"]
        XEntropyWidget["XEntropyWidget"]
        XVisualizationWidget["XVisualizationWidget"]
        XHashWidget["XHashWidget"]
        XDataConvertorWidget["XDataConvertorWidget"]
        XMemoryMapWidget["XMemoryMapWidget"]
        XRegionsWidget["XRegionsWidget"]
        XSymbolsWidget["XSymbolsWidget"]
        XExtractorWidget["XExtractorWidget"]
        die_widget["die_widget"]
        nfd_widget["nfd_widget"]
        yara_widget["yara_widget"]
        archive_widget["archive_widget"]
        XDynStructsWidget["XDynStructsWidget"]
        XDemangleWidget["XDemangleWidget"]
        XFileInfo["XFileInfo"]
    end

    FormatLayer --> UIWidgetLayer
    ScanLayer --> UIWidgetLayer
    DisasmLayer --> UIWidgetLayer
    AppInfra --> UIWidgetLayer
```

Sources: [.gitmodules:1-163]()

---

## Widget Inventory

All UI widget submodules are declared in [.gitmodules:1-163](). The table below lists each one, its primary data source, and its general purpose.

| Submodule | Directory | Primary Data Source | Purpose |
|---|---|---|---|
| `FormatWidgets` | `FormatWidgets/` | `Formats` | Tabbed structural views for PE, DEX, and other binary formats |
| `FormatDialogs` | `FormatDialogs/` | `FormatWidgets` | Dialog wrappers around `FormatWidgets` views |
| `Controls` | `Controls/` | — | Base reusable Qt controls shared by other widgets |
| `XHexView` | `XHexView/` | `Formats` / raw `QIODevice` | Read-only hex viewer with offset, hex, and ASCII columns |
| `XHexEdit` | `XHexEdit/` | `Formats` / raw `QIODevice` | Editable hex view for binary patching |
| `XDisasmView` | `XDisasmView/` | `XDisasmCore`, `XInfoDB` | Interactive disassembly listing |
| `XEntropyWidget` | `XEntropyWidget/` | `Formats` | Per-region entropy chart (uses `XQwt` for rendering) |
| `XQwt` | `XQwt/` | — | Qwt plotting library wrapper, used by `XEntropyWidget` and `XVisualizationWidget` |
| `XVisualizationWidget` | `XVisualizationWidget/` | `Formats` | Binary dot-plot/visual layout of file content |
| `XHashWidget` | `XHashWidget/` | `Formats` | Computes and displays MD5, SHA1, SHA256, etc. |
| `XDataConvertorWidget` | `XDataConvertorWidget/` | User input | Converts between data representations (hex, decimal, float, etc.) |
| `XMemoryMapWidget` | `XMemoryMapWidget/` | `Formats` | Displays the virtual memory map of the loaded binary |
| `XRegionsWidget` | `XRegionsWidget/` | `Formats` | Tabular display of file/memory regions and their attributes |
| `XSymbolsWidget` | `XSymbolsWidget/` | `XInfoDB` | Browsable symbol table (imports, exports, debug symbols) |
| `XExtractorWidget` | `XExtractorWidget/` | `XExtractor` | Displays items extracted by `XExtractor` from a binary |
| `die_widget` | `die_widget/` | `XScanEngine` | Shows Detect-It-Easy scan results |
| `nfd_widget` | `nfd_widget/` | `XScanEngine` | Shows NFD (Not Fake Detector) scan results |
| `yara_widget` | `yara_widget/` | `XScanEngine` / `XYara` | Shows YARA rule match results |
| `archive_widget` | `archive_widget/` | `XArchive` | Lists archive contents (ZIP, PE resources, etc.) |
| `XDynStructsWidget` | `XDynStructsWidget/` | `XDynStructsEngine` | Renders dynamic/parsed struct overlays on binary data |
| `XDemangleWidget` | `XDemangleWidget/` | `XDemangle` / `XLLVMDemangler` | Demangler UI for C++/Rust/D symbol names |
| `XFileInfo` | `XFileInfo/` | `Formats` | Summary panel of file metadata (type, size, architecture) |
| `XAboutWidget` | `XAboutWidget/` | Application metadata | Renders the application about/credits content |
| `XOnlineTools` | `XOnlineTools/` | User selection | Bridges selected data to online lookup tools |

Sources: [.gitmodules:1-163]()

---

## Widget Categories

### Binary Viewing Widgets

These widgets render the raw binary content of a file and are foundational to most analysis tabs.

**Diagram: Binary Viewing Widget Dependencies**

```mermaid
graph LR
    QIODevice["QIODevice / file stream"]
    Formats["Formats"]

    XHexView["XHexView"]
    XHexEdit["XHexEdit"]
    XDisasmView["XDisasmView"]
    XDisasmCore["XDisasmCore"]
    XInfoDB["XInfoDB"]
    XCapstone["XCapstone"]

    QIODevice --> XHexView
    QIODevice --> XHexEdit
    Formats --> XHexView
    Formats --> XHexEdit

    XCapstone --> XDisasmCore
    XDisasmCore --> XDisasmView
    XInfoDB --> XDisasmView
    Formats --> XDisasmView
```

- `XHexView` — read-only hex dump. Used widely inside `FormatWidgets` to show raw bytes for individual sections or the whole file.
- `XHexEdit` — extends hex viewing with in-place editing capability, used where patching is permitted.
- `XDisasmView` — feeds decoded instructions from `XDisasmCore` into a scrollable listing. It queries `XInfoDB` for symbolic names at addresses.

Sources: [.gitmodules:49-54](), [.gitmodules:58-60]()

---

### Format Structure Widgets

These widgets present the parsed internal structure of binary formats, rather than raw bytes.

**Diagram: Format Widget Composition**

```mermaid
graph TD
    XPE["XPE (PE parser in Formats)"]
    XDEX["XDEX"]
    XArchive["XArchive"]

    Controls["Controls (base table/tree widgets)"]
    XHexView["XHexView"]

    FormatWidgets["FormatWidgets"]
    FormatDialogs["FormatDialogs"]
    archive_widget["archive_widget"]
    XMemoryMapWidget["XMemoryMapWidget"]
    XRegionsWidget["XRegionsWidget"]
    XFileInfo["XFileInfo"]

    XPE --> FormatWidgets
    XDEX --> FormatWidgets
    Controls --> FormatWidgets
    XHexView --> FormatWidgets
    FormatWidgets --> FormatDialogs

    XArchive --> archive_widget
    XPE --> XMemoryMapWidget
    XPE --> XRegionsWidget
    XPE --> XFileInfo
```

- `FormatWidgets` is the largest widget submodule. It provides format-specific tab views (PE headers, sections, imports, exports, resources, etc.) and internally embeds `XHexView` and `Controls`.
- `FormatDialogs` wraps `FormatWidgets` tabs in standalone `QDialog` windows so they can be opened from context menus or other dialogs.
- `XMemoryMapWidget` shows the virtual address layout produced by the format parser.
- `XRegionsWidget` shows a flat table of all named regions with offset, RVA, size, and permission columns.
- `XFileInfo` shows a brief summary of the file's detected type, architecture, entry point, and size.
- `archive_widget` lists entries inside a parsed `XArchive` (ZIP, Cabinet, PE resource tree).

Sources: [.gitmodules:4-12](), [.gitmodules:13-16](), [.gitmodules:88-90](), [.gitmodules:112-114](), [.gitmodules:157-159]()

---

### Analysis and Visualization Widgets

These widgets derive computed properties from file content rather than displaying parsed structure.

| Widget | Computation | Rendering Backend |
|---|---|---|
| `XEntropyWidget` | Shannon entropy per region | `XQwt` chart |
| `XVisualizationWidget` | Byte-value dot plot / density map | `XQwt` chart |
| `XHashWidget` | MD5, SHA1, SHA256, CRC32, etc. | Plain Qt labels |
| `XDataConvertorWidget` | Numeric/byte representation conversion | Plain Qt widgets |

**Diagram: Analysis Widget Data Flow**

```mermaid
graph LR
    Formats["Formats"]
    XQwt["XQwt (Qwt wrapper)"]

    XEntropyWidget["XEntropyWidget"]
    XVisualizationWidget["XVisualizationWidget"]
    XHashWidget["XHashWidget"]
    XDataConvertorWidget["XDataConvertorWidget"]

    Formats --> XEntropyWidget
    Formats --> XVisualizationWidget
    Formats --> XHashWidget

    XQwt --> XEntropyWidget
    XQwt --> XVisualizationWidget
```

- `XQwt` wraps the Qwt Qt extension library and is a shared dependency for all chart-rendering widgets. It is not a user-facing widget itself.
- `XDataConvertorWidget` takes user-supplied bytes or numeric strings and produces alternative representations; it does not read from files directly.

Sources: [.gitmodules:17-22](), [.gitmodules:127-130](), [.gitmodules:46-48](), [.gitmodules:148-150]()

---

### Scanning Result Widgets

Three widgets visualize the output of the scanning pipeline described in [2.3](#2.3). Each corresponds to one detection backend aggregated by `XScanEngine`.

**Diagram: Scan Result Widget Pipeline**

```mermaid
graph LR
    InputFile["Input file"]

    die_script["die_script"]
    StaticScan["StaticScan"]
    XYara["XYara"]

    XScanEngine["XScanEngine"]
    XExtractor["XExtractor"]

    die_widget["die_widget"]
    nfd_widget["nfd_widget"]
    yara_widget["yara_widget"]
    XExtractorWidget["XExtractorWidget"]

    InputFile --> XScanEngine
    die_script --> XScanEngine
    StaticScan --> XScanEngine
    XYara --> XScanEngine

    XScanEngine --> die_widget
    XScanEngine --> nfd_widget
    XScanEngine --> yara_widget

    InputFile --> XExtractor
    XExtractor --> XExtractorWidget
```

- `die_widget` — displays compiler, packer, and protector identifications produced by Detect-It-Easy JavaScript rules.
- `nfd_widget` — displays results from the NFD (signatures-based) detector.
- `yara_widget` — displays matched YARA rule names and metadata.
- `XExtractorWidget` — shows embedded resources, certificates, overlays, or other artefacts found by `XExtractor`.

Sources: [.gitmodules:115-120](), [.gitmodules:136-144]()

---

### Symbol and Structure Widgets

These widgets operate on symbolic or structural metadata rather than raw bytes.

| Widget | Backend | Description |
|---|---|---|
| `XSymbolsWidget` | `XInfoDB` | Browsable list of imports, exports, and debug symbols with address resolution |
| `XDynStructsWidget` | `XDynStructsEngine` | Overlays parsed C-like struct definitions onto binary data at a given offset |
| `XDemangleWidget` | `XDemangle` / `XLLVMDemangler` / `XCppfilt` | Accepts mangled names and shows demangled output |

Sources: [.gitmodules:79-87](), [.gitmodules:94-99]()

---

## Shared Base: `Controls`

`Controls` ([.gitmodules:7-9]()) is a base widget submodule that provides common Qt widget primitives (custom table views, tree views, toolbars, search bars) reused across `FormatWidgets`, `XSymbolsWidget`, `XMemoryMapWidget`, and others. It has no format or scan layer dependency; it depends only on Qt itself.

---

## How Widgets Are Assembled into Tabs

The `PageViewer` class (part of the GUI application described in [3](#3)) instantiates widgets from this layer and arranges them into a `QTabWidget`. The diagram below shows which submodules supply which tabs.

**Diagram: Widget Submodules to PageViewer Tabs**

```mermaid
graph TD
    PageViewer["PageViewer (gui_source/)"]

    tabFileInfo["Tab: File Info"]
    tabHex["Tab: Hex"]
    tabDisasm["Tab: Disasm"]
    tabHash["Tab: Hash"]
    tabEntropy["Tab: Entropy"]
    tabVisualization["Tab: Visualization"]
    tabMemMap["Tab: Memory Map"]
    tabSections["Tab: Sections / Regions"]
    tabSymbols["Tab: Symbols"]
    tabDIE["Tab: DIE Scan"]
    tabNFD["Tab: NFD Scan"]
    tabYara["Tab: YARA"]
    tabExtractor["Tab: Extractor"]
    tabFormatStructure["Tab: PE Headers / Sections / Imports / Exports ..."]

    PageViewer --> tabFileInfo
    PageViewer --> tabHex
    PageViewer --> tabDisasm
    PageViewer --> tabHash
    PageViewer --> tabEntropy
    PageViewer --> tabVisualization
    PageViewer --> tabMemMap
    PageViewer --> tabSections
    PageViewer --> tabSymbols
    PageViewer --> tabDIE
    PageViewer --> tabNFD
    PageViewer --> tabYara
    PageViewer --> tabExtractor
    PageViewer --> tabFormatStructure

    tabFileInfo --- XFileInfo["XFileInfo"]
    tabHex --- XHexView["XHexView"]
    tabDisasm --- XDisasmView["XDisasmView"]
    tabHash --- XHashWidget["XHashWidget"]
    tabEntropy --- XEntropyWidget["XEntropyWidget"]
    tabVisualization --- XVisualizationWidget["XVisualizationWidget"]
    tabMemMap --- XMemoryMapWidget["XMemoryMapWidget"]
    tabSections --- XRegionsWidget["XRegionsWidget"]
    tabSymbols --- XSymbolsWidget["XSymbolsWidget"]
    tabDIE --- die_widget["die_widget"]
    tabNFD --- nfd_widget["nfd_widget"]
    tabYara --- yara_widget["yara_widget"]
    tabExtractor --- XExtractorWidget["XExtractorWidget"]
    tabFormatStructure --- FormatWidgets["FormatWidgets"]
```

Sources: [.gitmodules:1-163]()

---

## Dependency Summary

The following table lists each widget submodule and its direct submodule-level dependencies within the same repository.

| Widget Submodule | Depends On |
|---|---|
| `FormatWidgets` | `Formats`, `Controls`, `XHexView`, `XOptions`, `XShortcuts` |
| `FormatDialogs` | `FormatWidgets` |
| `XHexView` | `Controls`, `XOptions`, `XShortcuts` |
| `XHexEdit` | `XHexView` |
| `XDisasmView` | `XDisasmCore`, `XCapstone`, `XInfoDB`, `Controls`, `XOptions`, `XShortcuts` |
| `XEntropyWidget` | `Formats`, `XQwt`, `Controls` |
| `XVisualizationWidget` | `Formats`, `XQwt`, `Controls` |
| `XHashWidget` | `Formats`, `Controls` |
| `XDataConvertorWidget` | `Controls` |
| `XMemoryMapWidget` | `Formats`, `Controls` |
| `XRegionsWidget` | `Formats`, `Controls` |
| `XSymbolsWidget` | `XInfoDB`, `Controls` |
| `XExtractorWidget` | `XExtractor`, `Controls` |
| `die_widget` | `XScanEngine`, `die_script`, `Controls` |
| `nfd_widget` | `XScanEngine`, `StaticScan`, `Controls` |
| `yara_widget` | `XScanEngine`, `XYara`, `Controls` |
| `archive_widget` | `XArchive`, `Controls` |
| `XDynStructsWidget` | `XDynStructsEngine`, `XDynStructs`, `Controls` |
| `XDemangleWidget` | `XDemangle`, `XLLVMDemangler`, `XCppfilt` |
| `XFileInfo` | `Formats`, `Controls` |
| `XAboutWidget` | `XOptions` |

Sources: [.gitmodules:1-163]()

---

# Page: Application Infrastructure

# Application Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [configure](configure)
- [configure.ac](configure.ac)
- [global.h](global.h)

</details>



This page covers the supporting infrastructure submodules that provide cross-cutting services to the rest of XPEViewer: settings persistence, keyboard shortcut management, visual styling, localization, and update checking. It also describes `build_tools`, which contains the packaging scripts used by CI/CD.

For the GUI dialogs that *expose* these infrastructure components to the user, see [Options and Configuration](#3.2). For the build system that *uses* `build_tools`, see [CI/CD Pipeline](#4.2).

---

## Overview

The infrastructure layer sits beneath the UI and scanning layers. Its submodules do not parse file formats or display analysis results — they manage application lifecycle concerns such as persistence, input handling, appearance, and distribution.

The submodules in this layer are declared in [.gitmodules:22-76]().

| Submodule | Path | Primary Concern |
|---|---|---|
| `XOptions` | `XOptions/` | Persistent settings (INI file) |
| `XShortcuts` | `XShortcuts/` | Keyboard shortcut bindings |
| `XStyles` | `XStyles/` | Qt stylesheet (QSS) theming |
| `XTranslation` | `XTranslation/` | Localization / `.qm` file loading |
| `XUpdate` | `XUpdate/` | Application update checking |
| `XGithub` | `XGithub/` | GitHub API client (used by XUpdate) |
| `build_tools` | `build_tools/` | Platform packaging scripts |

---

## Application Identity Constants

All infrastructure submodules that need to identify the application read from `global.h`, which defines a small set of compile-time string constants.

**Diagram: `global.h` constants and their consumers**

```mermaid
graph LR
    globalh["global.h"]

    subgraph "Constants"
        appname["X_APPLICATIONNAME\n= xpeviewer"]
        appdisp["X_APPLICATIONDISPLAYNAME\n= XPEViewer"]
        appver["X_APPLICATIONVERSION\n= 0.06"]
        orgname["X_ORGANIZATIONNAME\n= NTInfo"]
        orgdomain["X_ORGANIZATIONDOMAIN\n= ntinfo.biz"]
        optfile["X_OPTIONSFILE\n= xpeviewer.ini"]
        scfile["X_SHORTCUTSFILE\n= shortcuts.ini"]
    end

    globalh --> appname
    globalh --> appdisp
    globalh --> appver
    globalh --> orgname
    globalh --> orgdomain
    globalh --> optfile
    globalh --> scfile

    optfile -->|"read/write path"| XOptions["XOptions"]
    scfile -->|"read/write path"| XShortcuts["XShortcuts"]
    appver -->|"version string"| XUpdate["XUpdate"]
    appdisp -->|"window title"| GuiMainWindow["GuiMainWindow"]
    orgname -->|"QSettings scope"| XOptions
```

Sources: [global.h:26-33]()

---

## XOptions — Persistent Settings

`XOptions` is a Qt-based settings manager that reads from and writes to an INI file. The file path is resolved from `X_OPTIONSFILE` (`xpeviewer.ini`) and located using `QStandardPaths` under the organization name `NTInfo`.

Settings are grouped by functional area. Each subsystem that has configurable parameters (hex view, disasm view, DIE, signatures, online tools, InfoDB) registers its keys with an `XOptions` instance. At startup, `GuiMainWindow` creates an `XOptions` object, loads the INI file, and distributes settings to each subcomponent. On shutdown or when the user saves from `DialogOptions`, settings are written back.

The `XOptions` class exposes a table-driven interface for defining option entries. Each entry has:
- a unique key string
- a type (bool, string, int, etc.)
- a default value

`DialogOptions` (see [Options and Configuration](#3.2)) uses `XOptions` as its data model, passing it to each settings panel widget (e.g., `XHexViewOptionsWidget`, `XDisasmViewOptionsWidget`).

**Diagram: `XOptions` data flow**

```mermaid
flowchart TD
    inifile["xpeviewer.ini\n(disk)"]

    XOptions["XOptions\n(in-memory model)"]

    GuiMainWindow["GuiMainWindow"]
    DialogOptions["DialogOptions"]

    HexOpts["XHexViewOptionsWidget"]
    DisasmOpts["XDisasmViewOptionsWidget"]
    DIEOpts["DIEOptionsWidget"]
    SigOpts["SearchSignaturesOptionsWidget"]
    OnlineOpts["XOnlineToolsOptionsWidget"]
    InfoDBOpts["XInfoDBOptionsWidget"]

    inifile -->|"load on startup"| XOptions
    XOptions -->|"passed to"| GuiMainWindow
    GuiMainWindow -->|"opens"| DialogOptions
    DialogOptions --> HexOpts
    DialogOptions --> DisasmOpts
    DialogOptions --> DIEOpts
    DialogOptions --> SigOpts
    DialogOptions --> OnlineOpts
    DialogOptions --> InfoDBOpts
    DialogOptions -->|"save on accept"| XOptions
    XOptions -->|"write on exit/save"| inifile
```

Sources: [.gitmodules:22-24](), [global.h:31]()

---

## XShortcuts — Keyboard Shortcut Bindings

`XShortcuts` manages the mapping from application actions to `QKeySequence` values. Bindings are persisted in a separate file (`shortcuts.ini` as specified by `X_SHORTCUTSFILE`).

`GuiMainWindow` instantiates `XShortcuts` at startup. Actions on the main window (open, close, options, about, demangle) and within `PageViewer` tabs are registered with `XShortcuts`. The `DialogShortcuts` dialog (launched from the main menu) reads the current bindings from `XShortcuts` and allows the user to remap them; changes are saved back to `shortcuts.ini`.

Because `XShortcuts` is a separate submodule, it can be shared across multiple tools in the horsicq ecosystem with consistent binding semantics.

Sources: [.gitmodules:55-57](), [global.h:32]()

---

## XStyles — Visual Theming

`XStyles` provides Qt stylesheet (QSS) loading and switching. It enumerates available style files and applies them to `QApplication` at startup or when the user changes the theme in `DialogOptions`.

Style files are installed at a well-known path alongside the binary. On Linux, the CMake install rules copy them to the appropriate `share/` location. On Windows, they are included in the ZIP archive next to the executable.

The `XStyles` class typically exposes a static method for retrieving available style names and another for applying a named style by loading the corresponding `.qss` file and calling `QApplication::setStyleSheet`.

Sources: [.gitmodules:34-36]()

---

## XTranslation — Localization

`XTranslation` handles loading of Qt translation files (`.qm` format) at startup. It discovers available translations based on locale and installs them into `QApplication` using a `QTranslator`.

Translation contributions are managed via gitlocalize and are tracked in the `XTranslation` submodule. For details on contributing translations, see [Contributing](#5).

Sources: [.gitmodules:37-39]()

---

## XUpdate and XGithub — Update Checking

`XUpdate` implements a version check against the GitHub releases API. It retrieves the latest release tag, compares it against `X_APPLICATIONVERSION` from `global.h`, and notifies the user if a newer version is available.

`XGithub` is a thin HTTP client that wraps `Qt5::Network` requests to the GitHub API (`api.github.com`). `XUpdate` depends on `XGithub` to make the actual API calls. This dependency means Qt5's `Network` module must be linked — reflected in the `configure.ac` requirement for `Qt5Network` [configure.ac:10]().

**Diagram: Update check dependency chain**

```mermaid
graph LR
    GuiMainWindow["GuiMainWindow"]
    XUpdate["XUpdate"]
    XGithub["XGithub"]
    Qt5Network["Qt5::Network"]
    GitHubAPI["api.github.com\n/repos/horsicq/XPEViewer/releases"]
    globalh["global.h\nX_APPLICATIONVERSION"]

    GuiMainWindow -->|"triggers check"| XUpdate
    XUpdate -->|"uses"| XGithub
    XUpdate -->|"reads current version"| globalh
    XGithub -->|"HTTP GET"| Qt5Network
    Qt5Network -->|"HTTPS request"| GitHubAPI
    GitHubAPI -->|"latest tag"| XUpdate
    XUpdate -->|"show notification if newer"| GuiMainWindow
```

Sources: [.gitmodules:121-126](), [configure.ac:10](), [global.h:28]()

---

## build_tools — Packaging Scripts

`build_tools` is a submodule containing shell and batch scripts used by the CI/CD pipeline to produce distributable artifacts. It is not compiled into the application.

The scripts referenced in the CI workflow include:

| Script | Platform | Output |
|---|---|---|
| `build_dpkg.sh` | Ubuntu | `.deb` package |
| `build_win_generic.cmd` | Windows | `.zip` archive |

These scripts automate steps such as installing Qt dependencies, invoking CMake or QMake, copying required files (styles, signature database, translation files), and packaging the result.

For full details on how these scripts are invoked across build matrix jobs, see [CI/CD Pipeline](#4.2).

Sources: [.gitmodules:73-75]()

---

## Infrastructure Layer in Context

The following diagram shows how the infrastructure submodules connect to the rest of the application at the code level.

**Diagram: Infrastructure integration with GUI application**

```mermaid
graph TD
    subgraph "Application Infrastructure"
        XOptions["XOptions\n(xpeviewer.ini)"]
        XShortcuts["XShortcuts\n(shortcuts.ini)"]
        XStyles["XStyles\n(.qss files)"]
        XTranslation["XTranslation\n(.qm files)"]
        XUpdate["XUpdate"]
        XGithub["XGithub"]
        build_tools["build_tools\n(packaging scripts)"]
    end

    subgraph "GUI Application"
        GuiMainWindow["GuiMainWindow"]
        DialogOptions["DialogOptions"]
        DialogShortcuts["DialogShortcuts"]
    end

    subgraph "CI/CD"
        builder_yml[".github/workflows/builder.yml"]
    end

    XOptions --> GuiMainWindow
    XOptions --> DialogOptions
    XShortcuts --> GuiMainWindow
    XShortcuts --> DialogShortcuts
    XStyles --> GuiMainWindow
    XTranslation --> GuiMainWindow
    XUpdate --> GuiMainWindow
    XGithub --> XUpdate
    build_tools --> builder_yml
```

Sources: [.gitmodules:22-76](), [global.h:26-33]()

---

# Page: GUI Application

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

# Page: Main Window

# Main Window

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



This page documents the `GuiMainWindow` class — the top-level application window of XPEViewer. It covers construction and teardown, the menu system, the stacked-widget content area, and the full file-open/close lifecycle. For the settings panels surfaced through the Options dialog, see [Options and Configuration](#3.2). For the About dialog content and resource bundle, see [Resources and About Dialog](#3.3).

---

## Class Overview

`GuiMainWindow` is defined in [gui_source/guimainwindow.cpp]() and its corresponding UI file [gui_source/guimainwindow.ui](). It subclasses `QMainWindow` and owns the following top-level responsibilities:

| Responsibility | Mechanism |
|---|---|
| Persisted settings | `XOptions g_xOptions` |
| Keyboard shortcuts | `XShortcuts g_xShortcuts` |
| Open file handle | `QFile* g_pFile` |
| Symbol/address database | `XInfoDB* g_pXInfo` |
| Content display | `QStackedWidget stackedWidgetMain` |
| PE analysis widget | `PEWidget widgetViewer` |
| Menu actions | `QMenu`, `QAction` members |

Sources: [gui_source/guimainwindow.cpp:25-98]()

---

## Widget Hierarchy

**Diagram: UI widget tree of GuiMainWindow**

```mermaid
graph TD
    GMW["GuiMainWindow\n(QMainWindow)"]
    MB["menubar\n(QMenuBar)"]
    CW["centralwidget\n(QWidget)"]
    VL["verticalLayout\n(QVBoxLayout)"]
    SW["stackedWidgetMain\n(QStackedWidget)"]
    PC["pageClose\n(index 0)"]
    PV["pageViewer\n(index 1)"]
    LL["labelLogo\n(QLabel, about.png)"]
    WV["widgetViewer\n(PEWidget)"]
    MF["g_pMenuFile\n(File)"]
    MT["g_pMenuTools\n(Tools)"]
    MH["g_pMenuHelp\n(Help)"]

    GMW --> MB
    GMW --> CW
    CW --> VL
    VL --> SW
    SW --> PC
    SW --> PV
    PC --> LL
    PV --> WV
    MB --> MF
    MB --> MT
    MB --> MH
```

Sources: [gui_source/guimainwindow.ui:1-139]()

The `stackedWidgetMain` widget controls what the user sees:
- **Index 0** (`pageClose`): shown when no file is open; displays a centered logo image (`:/images/about.png`), optionally hidden via the "Show Logo" option.
- **Index 1** (`pageViewer`): shown when a file is loaded; contains `PEWidget widgetViewer` which renders all PE analysis tabs.

---

## Construction

**Diagram: GuiMainWindow constructor call sequence**

```mermaid
sequenceDiagram
    participant App as "main()"
    participant GMW as "GuiMainWindow::GuiMainWindow"
    participant Opt as "g_xOptions (XOptions)"
    participant Sct as "g_xShortcuts (XShortcuts)"
    participant WV as "widgetViewer (PEWidget)"

    App->>GMW: construct
    GMW->>GMW: "ui->setupUi(this)"
    GMW->>GMW: "XYara::initialize() [if USE_YARA]"
    GMW->>Opt: "setName(X_OPTIONSFILE)"
    GMW->>Opt: "addID(...) for each option"
    GMW->>Opt: "DIEOptionsWidget::setDefaultValues(&g_xOptions)"
    GMW->>Opt: "g_xOptions.load()"
    GMW->>Sct: "setName(X_SHORTCUTSFILE)"
    GMW->>Sct: "addId(X_ID_FILE_OPEN/CLOSE/EXIT)"
    GMW->>Sct: "addGroup(...) for strings/sigs/hex/disasm/find"
    GMW->>Sct: "g_xShortcuts.load()"
    GMW->>WV: "setGlobal(&g_xShortcuts, &g_xOptions)"
    GMW->>GMW: "createMenus()"
    GMW->>GMW: "updateShortcuts()"
    GMW->>GMW: "adjustView()"
    GMW->>GMW: "processFile(argv[1]) [if CLI arg present]"
```

Sources: [gui_source/guimainwindow.cpp:25-98]()

The constructor registers a fixed set of option IDs on `g_xOptions`. The view-related options and their defaults are:

| Option ID | Default |
|---|---|
| `ID_VIEW_STYLE` | `"Fusion"` |
| `ID_VIEW_LANG` | `"System"` |
| `ID_VIEW_FONT_CONTROLS` | system default font |
| `ID_VIEW_FONT_TABLEVIEWS` | mono font |
| `ID_VIEW_FONT_TREEVIEWS` | system default font |
| `ID_VIEW_FONT_TEXTEDITS` | mono font |
| `ID_VIEW_STAYONTOP` | `false` |
| `ID_VIEW_SHOWLOGO` | `false` |
| `ID_FILE_SAVELASTDIRECTORY` | `true` |
| `ID_FILE_SAVEBACKUP` | `true` |
| `ID_FILE_SAVERECENTFILES` | `true` |
| `ID_FILE_CONTEXT` (Windows only) | `"*"` |

Default values for each subsystem's options are applied by calling the static `setDefaultValues` method on the relevant options widget class before `g_xOptions.load()` is called:

- `DIEOptionsWidget::setDefaultValues`
- `SearchSignaturesOptionsWidget::setDefaultValues`
- `XHexViewOptionsWidget::setDefaultValues`
- `XDisasmViewOptionsWidget::setDefaultValues`
- `XOnlineToolsOptionsWidget::setDefaultValues`
- `XInfoDBOptionsWidget::setDefaultValues`

Sources: [gui_source/guimainwindow.cpp:57-66]()

---

## Teardown

`GuiMainWindow::~GuiMainWindow` [gui_source/guimainwindow.cpp:100-112]() performs cleanup in this order:

1. `closeCurrentFile()` — frees `g_pXInfo` and `g_pFile`, resets the stacked widget to index 0.
2. `g_xOptions.save()` — persists settings to disk.
3. `g_xShortcuts.save()` — persists shortcut bindings to disk.
4. `delete ui` — destroys all child widgets.
5. `XYara::finalize()` — releases YARA engine resources (if compiled with `USE_YARA`).

---

## Menu Structure

`createMenus()` [gui_source/guimainwindow.cpp:114-148]() constructs all menus and actions programmatically (the `.ui` file declares the `QMenuBar` but no menu items). The resulting structure is:

| Menu | Action | Slot | Notes |
|---|---|---|---|
| File | Open | `actionOpenSlot` | opens file dialog |
| File | Recent Files | *(submenu from `g_xOptions.createRecentFilesMenu`)* | dynamically built |
| File | Close | `actionCloseSlot` | calls `closeCurrentFile()` |
| File | Exit | `actionExitSlot` | calls `this->close()` |
| Tools | Demangle | `actionDemangleSlot` | opens `DialogDemangle` |
| Tools | Shortcuts | `actionShortcutsSlot` | opens `DialogShortcuts` |
| Tools | Options | `actionOptionsSlot` | opens `DialogOptions` |
| Help | About | `actionAboutSlot` | opens `DialogAbout` |

Sources: [gui_source/guimainwindow.cpp:114-148]()

---

## File Processing Flow

`processFile(const QString &sFileName)` [gui_source/guimainwindow.cpp:200-244]() is the central entry point for loading a PE file. It is triggered by:
- The **Open** menu action (via file dialog).
- The **Recent Files** submenu (via `XOptions::openFile` signal).
- A file path passed on the command line at startup.
- A drag-and-drop event.

**Diagram: processFile execution flow**

```mermaid
flowchart TD
    A["processFile(sFileName)"]
    B{"file exists?"}
    ERR1["QMessageBox::critical\n'Cannot open file'"]
    C["g_xOptions.setLastFileName(sFileName)"]
    D["closeCurrentFile()"]
    E["new QFile, new XInfoDB"]
    F{"open ReadWrite?"}
    G{"open ReadOnly?"}
    ERR2["closeCurrentFile()"]
    H["XPE pe(g_pFile)"]
    I{"pe.isValid()?"}
    ERR3["QMessageBox::critical\n'Not a valid file'"]
    J["g_pXInfo->setData(g_pFile, pe.getFileType())"]
    K["stackedWidgetMain->setCurrentIndex(1)"]
    L["widgetViewer->setData(g_pFile, g_formatOptions, ...)"]
    M["widgetViewer->setXInfoDB(g_pXInfo)"]
    N["widgetViewer->reload()"]
    O["adjustView()"]
    P["setWindowTitle(sFileName)"]

    A --> B
    B -- no --> ERR1
    B -- yes --> C
    C --> D
    D --> E
    E --> F
    F -- no --> G
    G -- no --> ERR2
    F -- yes --> H
    G -- yes --> H
    H --> I
    I -- no --> ERR3
    I -- yes --> J
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
    O --> P
```

Sources: [gui_source/guimainwindow.cpp:200-244]()

Key behaviors:
- The file is first opened read-write; if that fails, it falls back to read-only. This allows viewing of locked or read-only files.
- `XPE pe(g_pFile)` validates the file as a PE binary. Non-PE files produce an error dialog and no state change.
- `g_formatOptions.nStartType` is set to `SPE::TYPE_INFO`, making the PE info panel the default visible tab.
- The window title changes from the application name to the full file path on successful load.

---

## Closing a File

`closeCurrentFile()` [gui_source/guimainwindow.cpp:251-268]() reverses the load:

1. Deletes `g_pXInfo` and sets it to `nullptr`.
2. Closes and deletes `g_pFile` and sets it to `nullptr`.
3. Calls `stackedWidgetMain->setCurrentIndex(0)` to show `pageClose`.
4. Calls `widgetViewer->cleanup()` to reset the `PEWidget`.
5. Resets the window title to `"AppName vX.Y.Z"` via `XOptions::getTitle`.

---

## Drag and Drop

`GuiMainWindow` accepts drag-and-drop of files. The constructor calls `setAcceptDrops(true)`. Three event handlers are implemented:

- `dragEnterEvent` — accepts the proposed action unconditionally.
- `dragMoveEvent` — accepts the proposed action unconditionally.
- `dropEvent` [gui_source/guimainwindow.cpp:287-302]() — extracts the first URL from the mime data, converts it to a local path via `XBinary::convertFileName`, and forwards it to `processFile`.

---

## View Adjustment

`adjustView()` [gui_source/guimainwindow.cpp:186-198]() is called after construction, after options are changed, and after a file is successfully loaded. It:

1. Calls `g_xOptions.adjustStayOnTop(this)` to apply window-always-on-top setting.
2. Calls `g_xOptions.adjustWidget(this, XOptions::ID_VIEW_FONT_CONTROLS)` to apply the control font.
3. Calls `ui->widgetViewer->adjustView()` to propagate style/font changes into the PE viewer.
4. Shows or hides `labelLogo` based on `g_xOptions.isShowLogo()`.

---

## Shortcut Management

`updateShortcuts()` [gui_source/guimainwindow.cpp:270-275]() reads bindings from `g_xShortcuts` and applies them to the three file-level actions:

| Action | Shortcut ID |
|---|---|
| `g_pActionOpen` | `X_ID_FILE_OPEN` |
| `g_pActionClose` | `X_ID_FILE_CLOSE` |
| `g_pActionExit` | `X_ID_FILE_EXIT` |

Shortcut groups forwarded to child widgets (strings, signatures, hex, disasm, find) are registered during construction and consumed by `PEWidget` via `setGlobal`. `updateShortcuts()` is called both during construction and after the Shortcuts dialog is closed.

---

## Dialog Invocations

**Diagram: Dialog invocations from GuiMainWindow slots**

```mermaid
flowchart LR
    GMW["GuiMainWindow"]
    DA["DialogAbout\n(actionAboutSlot)"]
    DO["DialogOptions\n(actionOptionsSlot)"]
    DS["DialogShortcuts\n(actionShortcutsSlot)"]
    DD["DialogDemangle\n(actionDemangleSlot)"]

    GMW -- "exec()" --> DA
    GMW -- "exec()" --> DO
    GMW -- "exec() then adjustView()+updateShortcuts()" --> DS
    GMW -- "exec()" --> DD

    DO -- "wraps" --> XOW["XOptionsWidget\n(widgetOptions)"]
    XOW -- "pages" --> DIE["DIEOptionsWidget"]
    XOW -- "pages" --> SSW["SearchSignaturesOptionsWidget"]
    XOW -- "pages" --> HEX["XHexViewOptionsWidget"]
    XOW -- "pages" --> DIS["XDisasmViewOptionsWidget"]
    XOW -- "pages" --> ONL["XOnlineToolsOptionsWidget"]
    XOW -- "pages" --> INF["XInfoDBOptionsWidget"]
```

Sources: [gui_source/guimainwindow.cpp:171-184](), [gui_source/guimainwindow.cpp:304-322](), [gui_source/dialogoptions.cpp:25-57]()

- `DialogOptions` is opened with `XOptions::GROUPID_FILE` as the initially selected page.
- After `DialogOptions` or `DialogShortcuts` close, `adjustView()` is called to apply any changed settings immediately.
- `DialogDemangle` and `DialogAbout` have no post-close side effects on the main window state.

---

# Page: Options and Configuration

# Options and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure](configure)
- [configure.ac](configure.ac)
- [global.h](global.h)
- [gui_source/dialogoptions.cpp](gui_source/dialogoptions.cpp)
- [gui_source/dialogoptions.h](gui_source/dialogoptions.h)
- [gui_source/dialogoptions.ui](gui_source/dialogoptions.ui)
- [gui_source/guimainwindow.cpp](gui_source/guimainwindow.cpp)

</details>



This page covers how XPEViewer stores, loads, and applies user settings. It documents the `DialogOptions` dialog, the `XOptions` and `XShortcuts` infrastructure classes, and each settings panel hosted within the dialog.

For the main window that opens `DialogOptions`, see [Main Window](#3.1). For the `XOptions` and `XShortcuts` submodules as architectural components, see [Application Infrastructure](#2.6).

---

## Overview

Settings in XPEViewer are split into two files:

| File | Constant | Class | Contents |
|---|---|---|---|
| `xpeviewer.ini` | `X_OPTIONSFILE` | `XOptions` | All user preferences |
| `shortcuts.ini` | `X_SHORTCUTSFILE` | `XShortcuts` | Keyboard bindings |

Both constants are defined in [global.h:31-32]().

`GuiMainWindow` owns both objects as member fields (`g_xOptions`, `g_xShortcuts`). They are initialized in the constructor, loaded from disk at startup, and saved back to disk in the destructor.

---

## XOptions — Persistent Settings

### Initialization and Loading

`GuiMainWindow::GuiMainWindow` ([gui_source/guimainwindow.cpp:38-66]()) performs all option registration before calling `g_xOptions.load()`. Each call to `addID` registers a key and its default value. `load()` reads `xpeviewer.ini` and overrides defaults with any stored values.

**Option IDs registered by `GuiMainWindow`:**

| Option ID | Default | Description |
|---|---|---|
| `ID_VIEW_STYLE` | `"Fusion"` | Qt widget style |
| `ID_VIEW_QSS` | `""` | Path to a custom QSS stylesheet |
| `ID_VIEW_LANG` | `"System"` | UI language |
| `ID_VIEW_FONT_CONTROLS` | System default font | Font for controls |
| `ID_VIEW_FONT_TABLEVIEWS` | Monospace font | Font for table views |
| `ID_VIEW_FONT_TREEVIEWS` | System default font | Font for tree views |
| `ID_VIEW_FONT_TEXTEDITS` | Monospace font | Font for text editors |
| `ID_VIEW_STAYONTOP` | `false` | Keep window above others |
| `ID_VIEW_SHOWLOGO` | `false` | Show logo widget |
| `ID_FILE_SAVELASTDIRECTORY` | `true` | Remember last open directory |
| `ID_FILE_SAVEBACKUP` | `true` | Write backup before editing |
| `ID_FILE_SAVERECENTFILES` | `true` | Maintain recent files list |
| `ID_FILE_CONTEXT` *(Windows only)* | `"*"` | Shell context menu integration |
| `ID_SCAN_YARARULESPATH` *(if `USE_YARA`)* | `"$data/yara_rules"` | Path to YARA rules directory |

In addition, each settings panel widget registers its own defaults via a static `setDefaultValues` call at startup:

```
DIEOptionsWidget::setDefaultValues(&g_xOptions)
SearchSignaturesOptionsWidget::setDefaultValues(&g_xOptions)
XHexViewOptionsWidget::setDefaultValues(&g_xOptions)
XDisasmViewOptionsWidget::setDefaultValues(&g_xOptions)
XOnlineToolsOptionsWidget::setDefaultValues(&g_xOptions)
XInfoDBOptionsWidget::setDefaultValues(&g_xOptions)
```

[gui_source/guimainwindow.cpp:57-62]()

### Applying Settings at Runtime

After the dialog closes, `GuiMainWindow::adjustView` ([gui_source/guimainwindow.cpp:186-198]()) re-applies settings to the live UI:

- `g_xOptions.adjustStayOnTop(this)` — applies the stay-on-top flag to the window.
- `g_xOptions.adjustWidget(this, XOptions::ID_VIEW_FONT_CONTROLS)` — applies the font to all control widgets.
- `ui->widgetViewer->adjustView()` — propagates settings into the PE viewer.
- Shows or hides `labelLogo` depending on `ID_VIEW_SHOWLOGO`.

### Persistence

`g_xOptions.save()` is called inside `GuiMainWindow::~GuiMainWindow` ([gui_source/guimainwindow.cpp:103]()). The file name is `xpeviewer.ini` as set by `g_xOptions.setName(X_OPTIONSFILE)`.

---

## XShortcuts — Keyboard Bindings

`XShortcuts` manages keyboard shortcuts independently of `XOptions`. It is stored in `shortcuts.ini` ([global.h:32]()).

**Shortcut IDs registered by `GuiMainWindow`** ([gui_source/guimainwindow.cpp:71-81]()):

| ID | Action |
|---|---|
| `X_ID_FILE_OPEN` | Open file |
| `X_ID_FILE_CLOSE` | Close file |
| `X_ID_FILE_EXIT` | Exit application |

**Shortcut groups added** (delegate to widget submodules):

| Group | Covers |
|---|---|
| `GROUPID_STRINGS` | String search shortcuts |
| `GROUPID_SIGNATURES` | Signature search shortcuts |
| `GROUPID_HEX` | Hex view shortcuts |
| `GROUPID_DISASM` | Disassembly shortcuts |
| `GROUPID_FIND` | Find/search shortcuts |

After `DialogShortcuts` closes, `GuiMainWindow::updateShortcuts` ([gui_source/guimainwindow.cpp:270-275]()) re-applies the bindings to the menu actions.

---

## DialogOptions — The Settings Dialog

### Invocation

`DialogOptions` is opened by `GuiMainWindow::actionOptionsSlot` ([gui_source/guimainwindow.cpp:171-178]()):

```cpp
DialogOptions dialogOptions(this, &g_xOptions, XOptions::GROUPID_FILE);
dialogOptions.setGlobal(&g_xShortcuts, &g_xOptions);
dialogOptions.exec();
adjustView();
```

The second argument (`XOptions::GROUPID_FILE`) tells the dialog which tab to display first. `adjustView()` is called after the dialog closes to apply any changes.

### Class Structure

**Diagram: DialogOptions class and its panel widgets**

```mermaid
classDiagram
    class DialogOptions {
        -Ui_DialogOptions* ui
        -DIEOptionsWidget* g_pDIEOptionsWidget
        -SearchSignaturesOptionsWidget* g_pSearchSignaturesOptionsWidget
        -XHexViewOptionsWidget* g_pXHexViewOptionsWidget
        -XDisasmViewOptionsWidget* g_pXDisasmViewOptionsWidget
        -XOnlineToolsOptionsWidget* g_pXOnlineToolsOptionsWidget
        -XInfoDBOptionsWidget* g_pXInfoDBOptionsWidget
        +adjustView()
        +registerShortcuts(bool)
    }
    class XShortcutsDialog {
        +setGlobal(XShortcuts*, XOptions*)
    }
    DialogOptions --|> XShortcutsDialog
    DialogOptions --> DIEOptionsWidget
    DialogOptions --> SearchSignaturesOptionsWidget
    DialogOptions --> XHexViewOptionsWidget
    DialogOptions --> XDisasmViewOptionsWidget
    DialogOptions --> XOnlineToolsOptionsWidget
    DialogOptions --> XInfoDBOptionsWidget
```

Sources: [gui_source/dialogoptions.h:44-64](), [gui_source/dialogoptions.cpp:25-57]()

### UI Layout

The dialog's UI ([gui_source/dialogoptions.ui]()) contains a single `XOptionsWidget` named `widgetOptions`. Each settings panel is registered as a named page inside that host widget via `addPage`. The host widget renders the page list and the active panel's contents.

**Diagram: DialogOptions runtime structure**

```mermaid
flowchart TD
    subgraph "DialogOptions (540x542)"
        XOW["XOptionsWidget\n(widgetOptions)"]
        XOW --> P1["DIEOptionsWidget\ntab: &quot;Scan&quot;"]
        XOW --> P2["SearchSignaturesOptionsWidget\ntab: &quot;Signatures&quot;"]
        XOW --> P3["XHexViewOptionsWidget\ntab: &quot;Hex&quot;"]
        XOW --> P4["XDisasmViewOptionsWidget\ntab: &quot;Disasm&quot;"]
        XOW --> P5["XOnlineToolsOptionsWidget\ntab: &quot;Online tools&quot;"]
        XOW --> P6["XInfoDBOptionsWidget\ntab: &quot;Info&quot;"]
    end
    XOptions["g_xOptions\n(XOptions)"] --> XOW
```

Sources: [gui_source/dialogoptions.cpp:29-56](), [gui_source/dialogoptions.ui:1-45]()

---

## Settings Panels

Each panel widget follows the same contract: it receives the shared `XOptions*` pointer via `setOptions(pOptions)`, reads from it to populate its controls, and writes back to it when the user makes changes.

| Tab Label | Widget Class | Scope |
|---|---|---|
| Scan | `DIEOptionsWidget` | Detect-It-Easy scan engine paths and settings |
| Signatures | `SearchSignaturesOptionsWidget` | Crypto signature database path |
| Hex | `XHexViewOptionsWidget` | Hex view display options (columns, encoding, etc.) |
| Disasm | `XDisasmViewOptionsWidget` | Disassembly view options (syntax, address display) |
| Online tools | `XOnlineToolsOptionsWidget` | URLs and behavior for online lookup integrations |
| Info | `XInfoDBOptionsWidget` | XInfoDB symbol database path |

Sources: [gui_source/dialogoptions.cpp:29-56](), [gui_source/dialogoptions.h:57-63]()

---

## Lifecycle Diagram

**Diagram: Settings lifecycle across GuiMainWindow**

```mermaid
sequenceDiagram
    participant App as "QApplication"
    participant MW as "GuiMainWindow"
    participant Opts as "g_xOptions (XOptions)"
    participant SC as "g_xShortcuts (XShortcuts)"
    participant Dlg as "DialogOptions"

    App->>MW: construct
    MW->>Opts: setName(X_OPTIONSFILE)
    MW->>Opts: addID(...) x14
    MW->>Opts: load()
    MW->>SC: setName(X_SHORTCUTSFILE)
    MW->>SC: addId / addGroup
    MW->>SC: load()
    MW->>MW: adjustView()

    Note over MW: User opens Options menu
    MW->>Dlg: construct(this, &g_xOptions, GROUPID_FILE)
    Dlg->>Opts: setOptions(pOptions) on each panel
    Dlg-->>MW: exec() returns
    MW->>MW: adjustView()

    Note over MW: Window closes
    MW->>Opts: save()
    MW->>SC: save()
```

Sources: [gui_source/guimainwindow.cpp:38-98](), [gui_source/guimainwindow.cpp:100-112](), [gui_source/guimainwindow.cpp:171-178]()

---

## File Reference Summary

| File | Role |
|---|---|
| [global.h]() | Defines `X_OPTIONSFILE` (`xpeviewer.ini`) and `X_SHORTCUTSFILE` (`shortcuts.ini`) |
| [gui_source/guimainwindow.cpp]() | Owns `g_xOptions` and `g_xShortcuts`; registers all IDs; calls load/save |
| [gui_source/dialogoptions.h]() | Declares `DialogOptions` and its six panel widget members |
| [gui_source/dialogoptions.cpp]() | Constructs and wires all panel widgets into `XOptionsWidget` |
| [gui_source/dialogoptions.ui]() | Qt Designer file defining the `XOptionsWidget` host container |

---

# Page: Resources and About Dialog

# Resources and About Dialog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure](configure)
- [configure.ac](configure.ac)
- [global.h](global.h)
- [gui_source/dialogabout.cpp](gui_source/dialogabout.cpp)
- [gui_source/guimainwindow.ui](gui_source/guimainwindow.ui)
- [gui_source/rsrc.qrc](gui_source/rsrc.qrc)

</details>



This page covers two related but distinct concerns in the `gui_source/` directory: the Qt resource bundle (`rsrc.qrc`) that packages all static assets into the application binary, and the `DialogAbout` class that presents application metadata to the user. For information about the options/settings dialogs, see [Options and Configuration](#3.2). For the main window that triggers `DialogAbout`, see [Main Window](#3.1).

---

## Qt Resource File (`rsrc.qrc`)

`rsrc.qrc` is the Qt resource collection file for the application. It is compiled by `rcc` (Qt's resource compiler) and linked directly into the binary, making all listed files accessible at runtime via the `:/` path prefix.

The resource file declares a single resource set under the prefix `/`.

**File:** [gui_source/rsrc.qrc]()

| Category | Resource type | Count |
|---|---|---|
| Icons (`icons/*.16.16.png`) | 16×16 PNG icon files | 81 |
| Images (`images/about.png`) | Application branding image | 1 |

### Icon Inventory

All icons are 16×16 PNGs located in the `icons/` directory under the resource prefix. They are referenced throughout the application using paths like `:/icons/Open.16.16.png`.

The following table groups the icons by functional area:

| Functional area | Icon names |
|---|---|
| **File & navigation** | `Open`, `Save`, `File`, `Exit`, `Extract`, `Download`, `Backward`, `Forward`, `Next`, `Follow`, `Goto`, `Refresh` |
| **Editing** | `Add`, `Remove`, `Edit`, `Copy`, `Resize`, `Patch`, `Select` |
| **PE structure panels** | `Header`, `Section`, `Segment`, `Entry`, `Overlay`, `TLS`, `Exception`, `Certificate`, `DotNet`, `Reloc`, `Resource`, `Export`, `Import`, `Version`, `Manifest` |
| **Analysis tools** | `DIE`, `NFD`, `Yara`, `Signature`, `Entropy`, `Hash`, `Debug`, `Inspector` |
| **Views** | `Disasm`, `MemoryMap`, `Binary`, `Image`, `Structs`, `Table`, `List` |
| **Symbols & references** | `Symbol`, `Function`, `String`, `Address`, `Offset`, `Path`, `Size`, `Value`, `Note`, `Reference`, `Bookmark` |
| **Data & code** | `Data`, `Code`, `Metadata`, `Mime`, `Script`, `Convertor` |
| **UI controls** | `Search`, `Action`, `Info`, `Option`, `Shortcut`, `Demangle`, `Tool` |
| **External** | `Virustotal` |

Sources: [gui_source/rsrc.qrc:1-83]()

### `about.png` — Dual Use

The single non-icon asset, `images/about.png`, is used in two places:

1. **`pageClose` splash** — The main window's stacked widget shows `about.png` centered in `labelLogo` when no file is open ([gui_source/guimainwindow.ui:48-54]()).
2. **`DialogAbout` logo** — `DialogAbout` passes the path `":/images/about.png"` to `XAboutWidget` as `_data.sLogoPath` ([gui_source/dialogabout.cpp:90]()).

**Diagram: `about.png` usage**

```mermaid
graph TD
    rsrc["rsrc.qrc\n(:/images/about.png)"]
    rsrc --> labelLogo["labelLogo\n(pageClose splash,\nguimainwindow.ui)"]
    rsrc --> dialogabout["DialogAbout\n(_data.sLogoPath)"]
    dialogabout --> xabout["XAboutWidget\n(ui->widgetAbout)"]
```

Sources: [gui_source/rsrc.qrc:81](), [gui_source/guimainwindow.ui:48-54](), [gui_source/dialogabout.cpp:90]()

---

## Application Metadata (`global.h`)

All application identity constants are defined as preprocessor macros in `global.h`. These are consumed by `DialogAbout` and by `GuiMainWindow` at startup.

| Macro | Value | Purpose |
|---|---|---|
| `X_APPLICATIONDISPLAYNAME` | `"XPEViewer"` | Human-readable application name |
| `X_APPLICATIONNAME` | `"xpeviewer"` | Internal/lowercase identifier |
| `X_APPLICATIONVERSION` | `"0.06"` | Current version string |
| `X_ORGANIZATIONNAME` | `"NTInfo"` | Qt organization name |
| `X_ORGANIZATIONDOMAIN` | `"ntinfo.biz"` | Qt organization domain |
| `X_OPTIONSFILE` | `"xpeviewer.ini"` | Persisted settings filename |
| `X_SHORTCUTSFILE` | `"shortcuts.ini"` | Keyboard shortcuts filename |

Sources: [global.h:26-33]()

---

## `DialogAbout`

`DialogAbout` is a `QDialog` subclass defined in `gui_source/dialogabout.cpp`. It has no logic beyond construction and the OK button handler — all display logic is delegated to the `XAboutWidget` submodule widget embedded in its UI form.

### Construction

The constructor (`DialogAbout::DialogAbout`) performs the following steps:

1. Calls `ui->setupUi(this)` to load the form layout.
2. Declares a local `XAboutWidget::DATA` struct (`_data`) with zero-initialized fields.
3. Populates `_data.sInfo` with HTML paragraphs for:
   - Application title and version (via `XOptions::getTitle(X_APPLICATIONDISPLAYNAME, X_APPLICATIONVERSION)`)
   - Copyright line (2020–2026, Hors)
   - Bug report email: `horsicq@gmail.com`
   - Website: `http://ntinfo.biz`
   - Donate (PayPal): `ntinfo.re@gmail.com`
   - Donate (BTC): `3DqddVBX9PKqMvNPXZ3gPHBNNRtD9CnmJo`
   - Source code: `https://github.com/horsicq/XPEViewer`
4. Populates `_data.sLibraries` with HTML paragraphs for:
   - Qt version (`QT_VERSION_STR`)
   - QWT version (`QWT_VERSION_STR`)
   - Capstone version (`CS_VERSION_MAJOR.CS_VERSION_MINOR.CS_VERSION_EXTRA`)
5. Sets `_data.sLogoPath = ":/images/about.png"`.
6. Sets `_data.sUpdatesLink` to the GitHub releases URL.
7. Sets `_data.sThanksLink` to the `THANKS.md` URL on GitHub.
8. Calls `ui->widgetAbout->setData(_data)` to hand off all data to `XAboutWidget`.

Sources: [gui_source/dialogabout.cpp:25-95]()

### OK Button Handler

`on_pushButtonOK_clicked` simply calls `this->close()`. There is no validation or state to save.

Sources: [gui_source/dialogabout.cpp:102-105]()

---

## Class and Data Flow Diagram

The diagram below maps the code entities involved in constructing and displaying `DialogAbout`.

**Diagram: `DialogAbout` construction and data flow**

```mermaid
flowchart TD
    globalh["global.h\n(X_APPLICATIONDISPLAYNAME,\nX_APPLICATIONVERSION)"]
    xoptions["XOptions::getTitle()"]
    globalh --> xoptions

    dialogabout_ctor["DialogAbout::DialogAbout()"]
    xoptions --> dialogabout_ctor

    data_struct["XAboutWidget::DATA\n{ sInfo, sLibraries,\nsLogoPath, sUpdatesLink,\nsThanksLink }"]
    dialogabout_ctor --> data_struct

    rsrc[":/images/about.png\n(rsrc.qrc)"]
    rsrc --> data_struct

    xabout_widget["ui->widgetAbout\n(XAboutWidget)"]
    data_struct -->|"setData(_data)"| xabout_widget

    guimainwindow["GuiMainWindow\nactionAbout triggered"]
    guimainwindow -->|"opens"| dialogabout_ctor
```

Sources: [gui_source/dialogabout.cpp:25-95](), [global.h:26-31](), [gui_source/rsrc.qrc:81]()

---

## Resource Registration in the Build

The `rsrc.qrc` file is referenced in two places in the build system:

- **CMake**: listed as a source file in the `gui_source/` target, causing Qt's `rcc` to compile it into a `.cpp` file that is linked into the binary.
- **UI form**: `guimainwindow.ui` lists `rsrc.qrc` under its `<resources>` element ([gui_source/guimainwindow.ui:135-137]()), which allows the Qt Designer-generated form to resolve the `:/images/about.png` pixmap reference at compile time.

All icon paths used elsewhere in the UI widget layer (see [UI Widget Layer](#2.5)) resolve through this same resource bundle at runtime via Qt's resource system (`QIcon(":/icons/Open.16.16.png")` and similar patterns).

Sources: [gui_source/guimainwindow.ui:135-137](), [gui_source/rsrc.qrc:1-83]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build_libs/build_libs.pro](build_libs/build_libs.pro)
- [changelog.txt](changelog.txt)
- [configure](configure)
- [configure.ac](configure.ac)
- [global.h](global.h)
- [gui_source/CMakeLists.txt](gui_source/CMakeLists.txt)

</details>



This page describes how XPEViewer is compiled from source: the CMake project layout, the Qt5 module requirements, third-party native library dependencies, platform-specific settings, and install targets. For details on the automated CI/CD pipeline and release artifact packaging, see [CI/CD Pipeline](#4.2). For the submodule layout that CMake traverses, see [Submodule Organization](#2.1).

---

## Overview

XPEViewer supports three build systems. CMake is the primary and recommended path. QMake (via `.pro` files) is retained as an alternative for library builds. An Autoconf/configure script exists as a legacy option that delegates to QMake.

| Build system | Entry point | Status |
|---|---|---|
| CMake | `CMakeLists.txt` + `gui_source/CMakeLists.txt` | Primary |
| QMake | `build_libs/build_libs.pro` | Alternative (libs only) |
| Autoconf | `configure.ac` / `configure` | Legacy |

The application version (`0.06`) is declared in two places: as the CMake project version in [gui_source/CMakeLists.txt:3]() and as a C preprocessor macro `X_APPLICATIONVERSION` in [global.h:28]().

Sources: [CMakeLists.txt:1-36](), [gui_source/CMakeLists.txt:1-4](), [global.h:26-33](), [configure.ac:1-2](), [build_libs/build_libs.pro:1-4]()

---

## CMake Project Structure

The build is split across two `CMakeLists.txt` files in a parent-child relationship.

**CMake project hierarchy**

```mermaid
graph TD
    root["CMakeLists.txt\n(project: XPEViewer)"]
    gui["gui_source/CMakeLists.txt\n(project: xpeviewer, version 0.06)"]
    xcppfilt["XCppfilt/CMakeLists.txt\n(library: cppfilt)"]
    xcapstone["XCapstone/CMakeLists.txt\n(library: capstone)"]
    xarchive["XArchive/CMakeLists.txt\n(library: bzip2, lzma, zlib, ppmd)"]
    xyara["XYara/CMakeLists.txt\n(library: yara)"]

    root -->|"add_subdirectory"| xcppfilt
    root -->|"add_subdirectory"| xcapstone
    root -->|"add_subdirectory"| xarchive
    root -->|"add_subdirectory"| xyara
    root -->|"add_subdirectory"| gui
    gui -->|"target_link_libraries"| xcppfilt
    gui -->|"target_link_libraries"| xcapstone
    gui -->|"target_link_libraries"| xarchive
    gui -->|"target_link_libraries"| xyara
```

Sources: [CMakeLists.txt:18-23](), [gui_source/CMakeLists.txt:64-70]()

### Root `CMakeLists.txt`

[CMakeLists.txt:1-36]() is responsible for:

- Setting the platform-specific Qt5 prefix path before any `find_package` calls.
  - Windows: `C:/Qt/5.15.2/msvc2019/` [CMakeLists.txt:6]()
  - macOS: `$ENV{HOME}/Qt/5.15.2/clang_64/` [CMakeLists.txt:12]()
- Adding the global preprocessor definition `DQT_SCRIPT_LIB` [CMakeLists.txt:9]().
- Calling `add_subdirectory` for the four native library submodules and then for `gui_source/`.
- Declaring all `install()` rules (see [Install Rules](#install-rules) below).

### `gui_source/CMakeLists.txt`

[gui_source/CMakeLists.txt:1-87]() defines the final `xpeviewer` executable. It:

- Enables Qt's code generation tools via `CMAKE_AUTOUIC`, `CMAKE_AUTOMOC`, and `CMAKE_AUTORCC` [gui_source/CMakeLists.txt:6-8]().
- Sets C++ standard to C++11 [gui_source/CMakeLists.txt:11-12]().
- Directs all output artifacts (`CMAKE_RUNTIME_OUTPUT_DIRECTORY`, etc.) to a `../release/` directory [gui_source/CMakeLists.txt:15-17]().
- Pulls in source file lists from submodule `.cmake` includes (e.g., `pewidget.cmake`, `xaboutwidget.cmake`) [gui_source/CMakeLists.txt:34-36]().
- Compiles the top-level GUI source files into the executable [gui_source/CMakeLists.txt:37-48]().
- On macOS, produces a `MODULE` bundle instead of an executable [gui_source/CMakeLists.txt:50-62]().

---

## Source File Composition

The `PROJECT_SOURCES` variable assembles the compilable units for the `xpeviewer` target:

| Source unit | Type | Origin |
|---|---|---|
| `${PEWIDGET_SOURCES}` | C++/UI files | Pulled in via `pewidget.cmake` from `FormatWidgets/PE/` |
| `${XABOUTWIDGET_SOURCES}` | C++/UI files | Pulled in via `xaboutwidget.cmake` from `XAboutWidget/` |
| `dialogabout.cpp` / `.ui` | GUI dialog | `gui_source/` |
| `dialogoptions.cpp` / `.ui` | GUI dialog | `gui_source/` |
| `guimainwindow.cpp` / `.ui` | Main window | `gui_source/` |
| `main_gui.cpp` | Entry point | `gui_source/` |
| `rsrc.qrc` | Qt resource bundle | `gui_source/` |

Sources: [gui_source/CMakeLists.txt:37-48]()

---

## Qt5 Module Dependencies

All Qt5 modules are required (non-optional). The minimum supported version is Qt 5.2.0 (per the Autoconf check in [configure.ac:4]()).

| Qt5 Module | `find_package` call | `target_link_libraries` |
|---|---|---|
| `Qt5::Widgets` | [gui_source/CMakeLists.txt:20]() | [gui_source/CMakeLists.txt:72]() |
| `Qt5::Concurrent` | [gui_source/CMakeLists.txt:21]() | [gui_source/CMakeLists.txt:73]() |
| `Qt5::OpenGL` | [gui_source/CMakeLists.txt:22]() | [gui_source/CMakeLists.txt:74]() |
| `Qt5::PrintSupport` | [gui_source/CMakeLists.txt:23]() | [gui_source/CMakeLists.txt:75]() |
| `Qt5::Svg` | [gui_source/CMakeLists.txt:24]() | [gui_source/CMakeLists.txt:76]() |
| `Qt5::Sql` | [gui_source/CMakeLists.txt:25]() | [gui_source/CMakeLists.txt:77]() |
| `Qt5::Network` | [gui_source/CMakeLists.txt:26]() | [gui_source/CMakeLists.txt:78]() |
| `Qt5::Script` | [gui_source/CMakeLists.txt:27]() | [gui_source/CMakeLists.txt:79]() |
| `Qt5::ScriptTools` | [gui_source/CMakeLists.txt:28]() | [gui_source/CMakeLists.txt:80]() |

Sources: [gui_source/CMakeLists.txt:19-80](), [configure.ac:4-11]()

---

## Third-Party Native Library Dependencies

The following libraries are built as static libraries via the four native submodule subdirectories and then linked into `xpeviewer`. They are not discovered via `find_package`; instead, they come from the `add_subdirectory` calls in the root `CMakeLists.txt`.

**`xpeviewer` native library link graph**

```mermaid
graph LR
    exe["xpeviewer\n(executable)"]

    bzip2["bzip2\n(from XArchive)"]
    lzma["lzma\n(from XArchive)"]
    zlib["zlib\n(from XArchive)"]
    ppmd["ppmd\n(from XArchive)"]
    capstone["capstone\n(from XCapstone)"]
    cppfilt["cppfilt\n(from XCppfilt)"]
    yara["yara\n(from XYara)"]

    exe --> bzip2
    exe --> lzma
    exe --> zlib
    exe --> ppmd
    exe --> capstone
    exe --> cppfilt
    exe --> yara
```

Sources: [gui_source/CMakeLists.txt:64-70](), [CMakeLists.txt:18-22]()

---

## Preprocessor Definitions

Three feature-enabling definitions are set at the top of `gui_source/CMakeLists.txt` [gui_source/CMakeLists.txt:30-32](). These activate conditional compilation in the format-parsing submodules.

| Definition | Effect |
|---|---|
| `USE_DEX` | Enables DEX (Android bytecode) format support |
| `USE_PDF` | Enables PDF format support |
| `USE_ARCHIVE` | Enables archive format support (ZIP, 7-zip, etc.) |

A fourth definition, `QT_SCRIPT_LIB`, is added in the root file [CMakeLists.txt:9]() to ensure the Qt Script module is available globally.

Sources: [gui_source/CMakeLists.txt:30-32](), [CMakeLists.txt:9]()

---

## Platform-Specific Configuration

### Windows

On Windows, two additional system libraries are linked to support PE Authenticode signature verification:

- `Wintrust` [gui_source/CMakeLists.txt:83]()
- `Crypt32` [gui_source/CMakeLists.txt:84]()

### macOS

On macOS [gui_source/CMakeLists.txt:50-58]():

- The target is built as a `MODULE` (bundle) rather than an executable.
- `MACOSX_BUNDLE_GUI_IDENTIFIER` is set to `ntinfo.xpeviewer`.
- The bundle icon is set to `../icons/main.icns`.
- Two compiler warning suppressions are applied: `-Wno-deprecated-declarations` and `-Wno-switch` [CMakeLists.txt:14-15]().
- The architecture is fixed to `x86_64` via `CMAKE_OSX_ARCHITECTURES` [CMakeLists.txt:13]().

Sources: [CMakeLists.txt:11-16](), [gui_source/CMakeLists.txt:50-62](), [gui_source/CMakeLists.txt:82-85]()

---

## Output Layout

All compiled artifacts are written to a `release/` directory at the root of the repository (one level above `gui_source/`):

```
release/
  xpeviewer           ← executable (Linux/Windows) or .dylib bundle (macOS)
```

This is controlled by the three output directory variables in [gui_source/CMakeLists.txt:15-17]():
- `CMAKE_ARCHIVE_OUTPUT_DIRECTORY`
- `CMAKE_LIBRARY_OUTPUT_DIRECTORY`
- `CMAKE_RUNTIME_OUTPUT_DIRECTORY`

All three are set to `../release`.

Sources: [gui_source/CMakeLists.txt:14-17]()

---

## Install Rules

The `install()` calls in the root `CMakeLists.txt` [CMakeLists.txt:24-36]() use `GNUInstallDirs` standard variables. On Linux, a full system installation places the following items:

| Source path | Destination | Purpose |
|---|---|---|
| `xpeviewer` binary | `${CMAKE_INSTALL_LIBDIR}` (Linux) or default (Windows) | Main executable |
| `LINUX/xpeviewer.desktop` | `${CMAKE_INSTALL_DATAROOTDIR}/applications/` | Desktop menu entry |
| `LINUX/hicolor/` | `${CMAKE_INSTALL_DATAROOTDIR}/icons/` | Application icons (multiple resolutions) |
| `XStyles/qss/` | `${CMAKE_INSTALL_LIBDIR}/xpeviewer/` | Qt style sheets |
| `signatures/crypto.db` | `${CMAKE_INSTALL_LIBDIR}/xpeviewer/signatures/` | Crypto signature database |
| `images/` | `${CMAKE_INSTALL_LIBDIR}/xpeviewer/` | Bundled image assets |

On Windows, only the binary itself is installed (no desktop entry or icon paths).

**Install layout diagram**

```mermaid
graph TD
    install["make install"]
    bin["PREFIX/lib/\n(xpeviewer binary)"]
    desktop["PREFIX/share/applications/\n(xpeviewer.desktop)"]
    icons["PREFIX/share/icons/hicolor/\n(app icons)"]
    qss["PREFIX/lib/xpeviewer/qss/\n(XStyles/qss/)"]
    sigdb["PREFIX/lib/xpeviewer/signatures/\n(signatures/crypto.db)"]
    images["PREFIX/lib/xpeviewer/images/\n(images/)"]

    install --> bin
    install --> desktop
    install --> icons
    install --> qss
    install --> sigdb
    install --> images
```

Sources: [CMakeLists.txt:24-36]()

---

## Alternative Build Systems

### QMake (`build_libs/build_libs.pro`)

[build_libs/build_libs.pro:1-4]() is a Qt `.pro` subdirs project that builds only the four native dependency libraries. It does not build the `xpeviewer` executable.

```
TEMPLATE      = subdirs
SUBDIRS       += ../XArchive
SUBDIRS       += ../XCapstone
SUBDIRS       += ../XCppfilt
SUBDIRS       += ../XYara
```

This file is used by CI scripts on certain platforms as a library pre-build step before a full QMake or CMake build.

### Autoconf / `configure`

[configure.ac:1-24]() verifies that the required Qt5 modules are present via `pkg-config`, then locates `qmake` (or `qmake-qt5`) and invokes it on `xpeviewer_source.pro` to generate the Makefile. Running `./configure && make` is the complete build sequence for this path.

The modules checked are: `Qt5Core`, `Qt5Gui`, `Qt5Widgets`, `Qt5Sql`, `Qt5Script`, `Qt5ScriptTools`, `Qt5Network` — all requiring version ≥ 5.2.0 [configure.ac:4-11]().

The `configure` shell script [configure:1-3]() is a generated file (GNU Autoconf 2.71) and should not be edited directly.

Sources: [configure.ac:1-24](), [configure:1-3](), [build_libs/build_libs.pro:1-4]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build_libs/build_libs.pro](build_libs/build_libs.pro)
- [changelog.txt](changelog.txt)
- [configure](configure)
- [configure.ac](configure.ac)
- [global.h](global.h)
- [gui_source/CMakeLists.txt](gui_source/CMakeLists.txt)

</details>



This page documents how XPEViewer is built with CMake: how the project is structured across two `CMakeLists.txt` files, which source files and libraries are compiled in, which Qt5 modules are required, how platform-specific settings are applied, and what the install rules deploy. For information about how these build artifacts flow through CI/CD pipelines, see [4.2](#4.2). For the alternative QMake build path, see [4](#4).

---

## Build File Layout

The CMake build is split into two files with a clear parent/child relationship:

| File | Project Name | Role |
|---|---|---|
| `CMakeLists.txt` | `XPEViewer` | Root: registers submodule library subdirs, global definitions, install rules |
| `gui_source/CMakeLists.txt` | `xpeviewer` | Leaf: defines the executable target, finds Qt5, links all libraries |

The root file delegates the actual executable definition to `gui_source/` via `add_subdirectory`.

**CMake project structure**

```mermaid
graph TD
    root["CMakeLists.txt\n(project: XPEViewer)"]
    gui["gui_source/CMakeLists.txt\n(project: xpeviewer)"]
    xcppfilt["XCppfilt/\n(add_subdirectory)"]
    xcapstone["XCapstone/\n(add_subdirectory)"]
    xarchive["XArchive/\n(add_subdirectory)"]
    xyara["XYara/\n(add_subdirectory)"]
    release["../release/\n(CMAKE_RUNTIME_OUTPUT_DIRECTORY)"]

    root --> xcppfilt
    root --> xcapstone
    root --> xarchive
    root --> xyara
    root --> gui
    gui --> release
```

Sources: [CMakeLists.txt:1-36](), [gui_source/CMakeLists.txt:1-86]()

---

## Root `CMakeLists.txt`

[CMakeLists.txt:1-36]()

### Global Preprocessor Definitions

The root file adds one global definition before any subdirectory is processed:

```
add_definitions(-DQT_SCRIPT_LIB)
```

This ensures the `Qt5::Script` library symbol is defined across all compilation units.

### Submodule Libraries

Four third-party library submodules are registered before `gui_source`:

| `add_subdirectory` call | Provides |
|---|---|
| `XCppfilt` | `cppfilt` — C++ symbol demangling |
| `XCapstone` | `capstone` — disassembly engine |
| `XArchive` | archive format support (bzip2, lzma, zlib, ppmd) |
| `XYara` | `yara` — YARA pattern matching |

These subdirectory calls make the library targets visible to the `xpeviewer` target in `gui_source/`.

### Platform-Specific Qt Path Hints

The root file sets `CMAKE_PREFIX_PATH` to known Qt installation locations when building on Windows or macOS. These are hardcoded convenience hints:

| Platform | `CMAKE_PREFIX_PATH` |
|---|---|
| Windows (`WIN32`) | `C:/Qt/5.15.2/msvc2019/` |
| macOS (`APPLE`) | `$ENV{HOME}/Qt/5.15.2/clang_64/` |

On macOS, two additional compiler options suppress common deprecation and switch warnings: [CMakeLists.txt:13-15]()

```
-Wno-deprecated-declarations
-Wno-switch
```

Also on macOS, the architecture is pinned to `x86_64` via `CMAKE_OSX_ARCHITECTURES`.

Sources: [CMakeLists.txt:1-36]()

---

## `gui_source/CMakeLists.txt`

[gui_source/CMakeLists.txt:1-86]()

### Project Declaration and C++ Standard

```
project(xpeviewer VERSION 0.06 LANGUAGES CXX)
```

The project version `0.06` matches the value in [global.h:28]() (`X_APPLICATIONVERSION`). The C++ standard is set to C++11 with `CMAKE_CXX_STANDARD 11`.

### Qt Automation

Three CMake automation flags are enabled:

| Variable | Effect |
|---|---|
| `CMAKE_AUTOUIC ON` | Runs `uic` on `.ui` files automatically |
| `CMAKE_AUTOMOC ON` | Runs `moc` on Qt meta-object headers automatically |
| `CMAKE_AUTORCC ON` | Runs `rcc` on `.qrc` resource files automatically |

### Output Directory

All build artifacts (archive, library, runtime) are redirected to `../release/` relative to `gui_source/`:

```
CMAKE_RUNTIME_OUTPUT_DIRECTORY → ../release/
```

The directory is created automatically via `file(MAKE_DIRECTORY ../release)` at [gui_source/CMakeLists.txt:14]().

---

## Qt5 Module Dependencies

All nine Qt5 modules are found with `find_package` and then linked with `target_link_libraries`:

| Qt5 Module | `find_package` | `target_link_libraries` | Primary Use |
|---|---|---|---|
| `Widgets` | Required | `Qt5::Widgets` | All UI widgets |
| `Concurrent` | Required | `Qt5::Concurrent` | Background scan threads |
| `OpenGL` | Required | `Qt5::OpenGL` | Rendering support |
| `PrintSupport` | Required | `Qt5::PrintSupport` | Print dialogs |
| `Svg` | Required | `Qt5::Svg` | SVG icon rendering |
| `Sql` | Required | `Qt5::Sql` | `XInfoDB` symbol database |
| `Network` | Required | `Qt5::Network` | Online tools, update checks |
| `Script` | Required | `Qt5::Script` | DIE JavaScript rules engine |
| `ScriptTools` | Required | `Qt5::ScriptTools` | Script debugging |

Sources: [gui_source/CMakeLists.txt:19-29](), [gui_source/CMakeLists.txt:72-80]()

---

## Third-Party Library Dependencies

In addition to Qt, the following native libraries are linked. All are provided by the registered submodule subdirectories or system packages:

| Library | Origin | Provides |
|---|---|---|
| `bzip2` | XArchive submodule | BZip2 decompression |
| `lzma` | XArchive submodule | LZMA decompression |
| `zlib` | XArchive submodule | Zlib decompression |
| `ppmd` | XArchive submodule | PPMd decompression |
| `capstone` | XCapstone submodule | Disassembly |
| `cppfilt` | XCppfilt submodule | C++ symbol demangling |
| `yara` | XYara submodule | YARA rule scanning |

Sources: [gui_source/CMakeLists.txt:64-70]()

---

## Source Files and Includes

The `PROJECT_SOURCES` variable collects all source files compiled into the `xpeviewer` target:

**Source file composition**

```mermaid
graph LR
    PS["PROJECT_SOURCES"]

    cmake1["pewidget.cmake\n(PEWIDGET_SOURCES)"]
    cmake2["xaboutwidget.cmake\n(XABOUTWIDGET_SOURCES)"]

    da["dialogabout.cpp / .ui"]
    do_["dialogoptions.cpp / .ui"]
    gm["guimainwindow.cpp / .ui"]
    mg["main_gui.cpp"]
    rc["rsrc.qrc"]

    cmake1 --> PS
    cmake2 --> PS
    da --> PS
    do_ --> PS
    gm --> PS
    mg --> PS
    rc --> PS
```

The two `.cmake` include files pull in source lists from their respective submodule directories:

```
include(../FormatWidgets/PE/pewidget.cmake)   → PEWIDGET_SOURCES
include(../XAboutWidget/xaboutwidget.cmake)   → XABOUTWIDGET_SOURCES
```

This pattern allows submodule source lists to be maintained in the submodule itself while being composed into the top-level target.

Sources: [gui_source/CMakeLists.txt:34-48]()

### Format Feature Definitions

Three preprocessor definitions enable optional format parsers:

| Definition | Format Enabled |
|---|---|
| `USE_DEX` | Android DEX |
| `USE_PDF` | PDF |
| `USE_ARCHIVE` | Archive formats (zip, 7z, etc.) |

Sources: [gui_source/CMakeLists.txt:30-32]()

---

## Platform-Specific Target Configuration

### macOS

On macOS, the target is built as a `MODULE` bundle rather than a plain executable:

```
add_library(${PROJECT_NAME} MODULE ${PROJECT_SOURCES})
```

Bundle properties set at [gui_source/CMakeLists.txt:52-57]():

| Property | Value |
|---|---|
| `MACOSX_BUNDLE_GUI_IDENTIFIER` | `ntinfo.xpeviewer` |
| `MACOSX_BUNDLE_BUNDLE_VERSION` | `${PROJECT_VERSION}` (0.06) |
| `MACOSX_BUNDLE_SHORT_VERSION_STRING` | `0.6` |
| `BUNDLE` | `TRUE` |
| Icon file | `../icons/main.icns` |

### Windows

On Windows, two additional system libraries are linked:

| Library | Purpose |
|---|---|
| `Wintrust` | Authenticode signature verification |
| `Crypt32` | Windows cryptographic APIs |

Sources: [gui_source/CMakeLists.txt:50-85]()

### Linux

On Linux, the target is a plain `add_executable` with no extra configuration. Install rules (described below) handle deployment.

---

## Install Rules

The root `CMakeLists.txt` uses `GNUInstallDirs` and defines five install rules:

**Install rule mapping**

```mermaid
graph LR
    bin["xpeviewer binary"]
    desktop["LINUX/xpeviewer.desktop"]
    icons["LINUX/hicolor/\n(icon directory)"]
    qss["XStyles/qss/\n(stylesheets)"]
    db["signatures/crypto.db"]
    img["images/\n(image assets)"]

    bin -->|"WIN32: default\nLinux: CMAKE_INSTALL_LIBDIR"| installbin["install TARGETS xpeviewer"]
    desktop -->|"CMAKE_INSTALL_DATAROOTDIR/applications/"| installdesktop["install FILES"]
    icons -->|"CMAKE_INSTALL_DATAROOTDIR/icons"| installicons["install DIRECTORY"]
    qss -->|"CMAKE_INSTALL_LIBDIR/xpeviewer"| installqss["install DIRECTORY"]
    db -->|"CMAKE_INSTALL_LIBDIR/xpeviewer/signatures"| installdb["install FILES"]
    img -->|"CMAKE_INSTALL_LIBDIR/xpeviewer"| installimg["install DIRECTORY"]
```

| Source | Install Destination | Notes |
|---|---|---|
| `xpeviewer` binary | `${CMAKE_INSTALL_LIBDIR}` (Linux) or default (Windows) | Executable target |
| `LINUX/xpeviewer.desktop` | `${CMAKE_INSTALL_DATAROOTDIR}/applications/` | Desktop entry for app launchers |
| `LINUX/hicolor/` | `${CMAKE_INSTALL_DATAROOTDIR}/icons` | Multi-resolution icon set |
| `XStyles/qss/` | `${CMAKE_INSTALL_LIBDIR}/xpeviewer` | Qt stylesheet files |
| `signatures/crypto.db` | `${CMAKE_INSTALL_LIBDIR}/xpeviewer/signatures` | Signature detection database |
| `images/` | `${CMAKE_INSTALL_LIBDIR}/xpeviewer` | UI image assets |

Sources: [CMakeLists.txt:24-36]()

---

## Application Identity Constants

Application metadata is centralized in [global.h]() and used by the GUI layer, not directly by CMake. The CMake project version is kept in sync with these constants manually:

| Constant | Value | Defined In |
|---|---|---|
| `X_APPLICATIONDISPLAYNAME` | `"XPEViewer"` | [global.h:26]() |
| `X_APPLICATIONNAME` | `"xpeviewer"` | [global.h:27]() |
| `X_APPLICATIONVERSION` | `"0.06"` | [global.h:28]() |
| `X_ORGANIZATIONNAME` | `"NTInfo"` | [global.h:29]() |
| `X_ORGANIZATIONDOMAIN` | `"ntinfo.biz"` | [global.h:30]() |
| `X_OPTIONSFILE` | `"xpeviewer.ini"` | [global.h:31]() |

The CMake `project(xpeviewer VERSION 0.06)` declaration at [gui_source/CMakeLists.txt:3]() mirrors `X_APPLICATIONVERSION`.

---

## Build System Relationship Diagram

This diagram shows how the CMake files, source inputs, and output targets relate to each other at the code-entity level.

**Full CMake dependency graph**

```mermaid
flowchart TD
    subgraph "Root: CMakeLists.txt"
        rootproj["project(XPEViewer)"]
        defQT["add_definitions(-DQT_SCRIPT_LIB)"]
        subXCppfilt["add_subdirectory(XCppfilt)"]
        subXCapstone["add_subdirectory(XCapstone)"]
        subXArchive["add_subdirectory(XArchive)"]
        subXYara["add_subdirectory(XYara)"]
        subGUI["add_subdirectory(gui_source)"]
        install_["GNUInstallDirs + install rules"]
    end

    subgraph "gui_source/CMakeLists.txt"
        guiproj["project(xpeviewer VERSION 0.06)"]
        findQt["find_package(Qt5: Widgets Concurrent\nOpenGL PrintSupport Svg Sql\nNetwork Script ScriptTools)"]
        defs["add_definitions:\nUSE_DEX USE_PDF USE_ARCHIVE"]
        includes["include pewidget.cmake\ninclude xaboutwidget.cmake"]
        sources["PROJECT_SOURCES:\nmain_gui.cpp guimainwindow.cpp\ndialogabout.cpp dialogoptions.cpp\nrsrc.qrc"]
        target["add_executable(xpeviewer)"]
        linkLibs["target_link_libraries:\nbzip2 lzma zlib capstone\ncppfilt ppmd yara\nQt5::Widgets ..."]
        linkWin["WIN32: +Wintrust +Crypt32"]
    end

    rootproj --> defQT
    rootproj --> subXCppfilt & subXCapstone & subXArchive & subXYara
    rootproj --> subGUI --> guiproj
    guiproj --> findQt & defs & includes & sources
    sources --> target
    findQt --> target
    target --> linkLibs
    linkLibs --> linkWin
    rootproj --> install_
```

Sources: [CMakeLists.txt:1-36](), [gui_source/CMakeLists.txt:1-86]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/builder.yml](.github/workflows/builder.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [THANKS.md](THANKS.md)
- [build_libs/build_libs.pro](build_libs/build_libs.pro)
- [changelog.txt](changelog.txt)
- [gui_source/CMakeLists.txt](gui_source/CMakeLists.txt)
- [images/thanks/AdamHenault.json](images/thanks/AdamHenault.json)
- [images/thanks/AdamHenault.png](images/thanks/AdamHenault.png)
- [images/thanks/DavClark.json](images/thanks/DavClark.json)
- [images/thanks/DavClark.png](images/thanks/DavClark.png)
- [images/thanks/IntegralTech.json](images/thanks/IntegralTech.json)
- [images/thanks/IntegralTech.png](images/thanks/IntegralTech.png)

</details>



This page documents the automated build and release pipeline for XPEViewer, defined in [.github/workflows/builder.yml:1-217](). It covers trigger conditions, the per-platform job configurations, the scripts each job invokes, and how artifacts are published to GitHub Releases.

For information about the CMake project structure and how the build is configured, see [CMake Configuration](#4.1).

---

## Trigger Conditions

The workflow named `Build XPEViewer` activates under three conditions:

| Trigger | Detail |
|---|---|
| `workflow_dispatch` | Manual trigger from the GitHub Actions UI |
| `release: created` | Automatically runs when a new GitHub Release is published |
| `schedule` | Cron expression `0 0 * * MON` — every Monday at 00:00 UTC |

[.github/workflows/builder.yml:3-8]()

---

## Environment Variables

Three path variables are declared globally and reused across all jobs:

| Variable | Value |
|---|---|
| `SRC_PATH` | `${{ github.workspace }}/src` |
| `SRC_PATH_WIN` | `${{ github.workspace }}\src` |
| `RELEASE_PATH` | `${{ github.workspace }}/src/release` |

The `release` subdirectory is the CMake output directory for all build artifacts, as configured in [gui_source/CMakeLists.txt:14-17]().

[.github/workflows/builder.yml:10-14]()

---

## Build Matrix

The pipeline runs five parallel jobs, one per target platform:

| Job ID | Runner | Architecture | Build Script | Artifact |
|---|---|---|---|---|
| `build-ubuntu-24` | `ubuntu-24.04` | x86_64 | `build_dpkg.sh` | `*.deb` |
| `build-ubuntu-24-arm` | `ubuntu-24.04-arm` | ARM64 | `build_dpkg.sh` | `*.deb` |
| `build-ubuntu-22` | `ubuntu-22.04` | x86_64 | `build_dpkg.sh` | `*.deb` |
| `build-windows-32` | `windows-2022` | x86 | `build_win_generic.cmd` | `*.zip` |
| `build-windows-64` | `windows-2022` | x64 | `build_win_generic.cmd` | `*.zip` |

All jobs check out the repository with `submodules: 'recursive'` into `${{ env.SRC_PATH }}` to ensure all 30+ Git submodules are available before compilation.

[.github/workflows/builder.yml:16-217]()

---

## Job Flow Diagram

**Build pipeline: per-job steps**

```mermaid
flowchart TD
    T["Trigger\n(workflow_dispatch / release / cron)"]

    T --> L1["build-ubuntu-24\n(ubuntu-24.04 x86_64)"]
    T --> L2["build-ubuntu-24-arm\n(ubuntu-24.04 ARM64)"]
    T --> L3["build-ubuntu-22\n(ubuntu-22.04 x86_64)"]
    T --> W1["build-windows-32\n(windows-2022 x86)"]
    T --> W2["build-windows-64\n(windows-2022 x64)"]

    subgraph LinuxSteps["Linux job steps"]
        LC1["actions/checkout@v4\n(submodules: recursive)"]
        LC2["apt-get install\nqtbase5-dev qtscript5-dev\nqttools5-dev-tools libqt5svg5-dev\nqtchooser qt5-qmake build-essential"]
        LC3["bash -x build_dpkg.sh"]
        LC4["softprops/action-gh-release@v2\ntag: Beta, prerelease: true\nfiles: release/*.deb"]
        LC1 --> LC2 --> LC3 --> LC4
    end

    subgraph WinSteps["Windows job steps"]
        WC1["actions/checkout@v4\n(submodules: recursive)"]
        WC2["ilammy/msvc-dev-cmd@v1\n(arch: x86 or x64)"]
        WC3["jurplel/install-qt-action@v4\nQt 5.15.2 + qtscript"]
        WC4["build_win_generic.cmd\n(sets X_BUILD_NAME, X_BUILD_PREFIX,\nX_RELEASE_VERSION)"]
        WC5["softprops/action-gh-release@v2\ntag: Beta, prerelease: true\nfiles: release/*.zip"]
        WC1 --> WC2 --> WC3 --> WC4 --> WC5
    end

    L1 & L2 & L3 --> LinuxSteps
    W1 & W2 --> WinSteps
```

Sources: [.github/workflows/builder.yml:16-217]()

---

## Linux Jobs

All three Linux jobs follow the same step sequence.

**Dependency installation** — Qt5 packages are installed via `apt-get`:

```
qtbase5-dev  qtscript5-dev  qttools5-dev-tools
libqt5svg5-dev  qtchooser  qt5-qmake  build-essential
```

**Build** — The script `build_dpkg.sh` (in the repository root) is executed with `bash -x` for verbose tracing. This script is responsible for invoking the Qt/CMake or QMake build and packaging the output as a `.deb` package under `$RELEASE_PATH`.

**Upload** — The `.deb` files in `release/` are uploaded to the `Beta` prerelease tag via `softprops/action-gh-release@v2`. The `RELEASE_TOKEN` secret is used for authentication.

[.github/workflows/builder.yml:17-103]()

---

## Windows Jobs

The two Windows jobs (`build-windows-32`, `build-windows-64`) differ only in architecture (`x86` vs `x64`) and the corresponding Qt toolchain.

### MSVC Setup

The `ilammy/msvc-dev-cmd@v1` action configures the MSVC developer environment. The `arch` parameter is set to `x86` for the 32-bit job and `x64` for the 64-bit job.

### Qt Installation

Qt 5.15.2 is installed via `jurplel/install-qt-action@v4`:

| Parameter | 32-bit value | 64-bit value |
|---|---|---|
| `version` | `5.15.2` | `5.15.2` |
| `arch` | `win32_msvc2019` | `win64_msvc2019_64` |
| `modules` | `qtscript` | `qtscript` |

The `qtscript` module is required by the `XScanEngine` detection subsystem (see [Scanning and Detection Engine](#2.3)).

### Build Script Invocation

The `build_win_generic.cmd` script is called after setting several environment variables:

| Variable | 32-bit | 64-bit |
|---|---|---|
| `VSVARS_PATH` | `vcvars32.bat` | `vcvars64.bat` |
| `QMAKE_PATH` | `..\msvc2019\bin\qmake.exe` | `..\msvc2019_64\bin\qmake.exe` |
| `SEVENZIP_PATH` | `C:\Program Files\7-Zip\7z.exe` | same |
| `INNOSETUP_PATH` | `C:\Program Files (x86)\Inno Setup 6\ISCC.exe` | same |
| `X_BUILD_NAME` | `xpeviewer` | `xpeviewer` |
| `X_BUILD_PREFIX` | `win32` | `win64` |
| `X_RELEASE_VERSION` | read from `release_version.txt` | same |

After `build_win_generic.cmd` completes, the job verifies that at least one `.zip` file exists in the `release/` directory. If none is found, the step exits with error code 1.

[.github/workflows/builder.yml:104-216]()

---

## Artifact Publication

All five jobs publish artifacts to the same GitHub Release using `softprops/action-gh-release@v2`:

| Field | Value |
|---|---|
| `tag_name` | `Beta` |
| `draft` | `false` |
| `prerelease` | `true` |
| `files` (Linux) | `${{ env.RELEASE_PATH }}/*.deb` |
| `files` (Windows) | `${{ env.RELEASE_PATH }}/*.zip` |

All releases land under the rolling `Beta` prerelease tag, meaning each successful build overwrites or appends to the same release entry. The `RELEASE_TOKEN` secret must be configured in the repository's GitHub Actions secrets for the upload step to succeed.

[.github/workflows/builder.yml:35-44](), [.github/workflows/builder.yml:64-73](), [.github/workflows/builder.yml:93-102](), [.github/workflows/builder.yml:150-159](), [.github/workflows/builder.yml:207-216]()

---

## Artifact and Script Mapping Diagram

**Code entities involved in the CI/CD pipeline**

```mermaid
flowchart LR
    subgraph WorkflowFile[".github/workflows/builder.yml"]
        JobLinux["build-ubuntu-24\nbuild-ubuntu-24-arm\nbuild-ubuntu-22"]
        JobWin32["build-windows-32"]
        JobWin64["build-windows-64"]
    end

    subgraph Scripts["Build scripts (repo root)"]
        DpkgSh["build_dpkg.sh\n(Linux .deb packager)"]
        WinCmd["build_win_generic.cmd\n(Windows .zip packager)"]
    end

    subgraph VersionFile["release_version.txt"]
        RV["X_RELEASE_VERSION\n(version string)"]
    end

    subgraph CMakeOutput["release/ directory\n(CMAKE_RUNTIME_OUTPUT_DIRECTORY)"]
        DebArtifact["xpeviewer_*.deb"]
        ZipArtifact["xpeviewer_win32_*.zip\nxpeviewer_win64_*.zip"]
    end

    subgraph GHRelease["GitHub Release (tag: Beta)"]
        BetaRelease["prerelease: true\nsoftprops/action-gh-release@v2"]
    end

    JobLinux --> DpkgSh
    JobWin32 --> WinCmd
    JobWin64 --> WinCmd
    RV --> WinCmd
    DpkgSh --> DebArtifact
    WinCmd --> ZipArtifact
    DebArtifact --> BetaRelease
    ZipArtifact --> BetaRelease
```

Sources: [.github/workflows/builder.yml:1-217](), [gui_source/CMakeLists.txt:14-17]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/builder.yml](.github/workflows/builder.yml)
- [README.md](README.md)
- [THANKS.md](THANKS.md)
- [images/thanks/AdamHenault.json](images/thanks/AdamHenault.json)
- [images/thanks/AdamHenault.png](images/thanks/AdamHenault.png)
- [images/thanks/DavClark.json](images/thanks/DavClark.json)
- [images/thanks/DavClark.png](images/thanks/DavClark.png)
- [images/thanks/IntegralTech.json](images/thanks/IntegralTech.json)
- [images/thanks/IntegralTech.png](images/thanks/IntegralTech.png)

</details>



This page covers how to participate in the XPEViewer project: submitting translations, understanding how contributor acknowledgments are structured, and finding communication channels. For building the project from source, see [Build System](#4). For an overview of submodule organization, see [Submodule Organization](#2.1).

---

## Translation

XPEViewer's UI strings are managed through the `XTranslation` submodule (documented as part of [Application Infrastructure](#2.6)). Translation contributions are accepted via the GitLocalize platform, which synchronizes translated strings back into the `XTranslation` repository as pull requests.

The `README.md` includes a GitLocalize status badge linking to project repo `4736`:

[README.md:4]()

### Contribution Workflow

**Translation contribution pipeline:**

```mermaid
flowchart LR
    Contributor["Contributor"]
    GitLocalize["GitLocalize\n(gitlocalize.com/repo/4736)"]
    XTranslation_repo["XTranslation\n(GitHub submodule)"]
    QM_files[".qm files\n(compiled Qt translations)"]
    XOptions_cls["XOptions\n(locale setting)"]
    GuiMainWindow_cls["GuiMainWindow\n(QTranslator applied at startup)"]

    Contributor -->|"translate via web UI"| GitLocalize
    GitLocalize -->|"automated pull request"| XTranslation_repo
    XTranslation_repo -->|"compiled by Qt tools"| QM_files
    QM_files --> XOptions_cls
    XOptions_cls --> GuiMainWindow_cls
```

Sources: [README.md:4](), [README.md:13]()

### Steps to Contribute a Translation

1. Navigate to the `XTranslation` repository (linked from the GitLocalize badge in `README.md`).
2. Use the GitLocalize web interface to add or update strings for your target language.
3. GitLocalize automatically submits a pull request to `XTranslation`.
4. Once merged, the translation becomes available in subsequent XPEViewer builds.

No local build environment is required to contribute translations.

Sources: [README.md:13]()

---

## Project Resources

The primary channels for bug reports and feature requests are the GitHub issue tracker and the project's release page.

| Resource | Reference |
|---|---|
| Binary downloads | GitHub Releases (`release_version.txt` sets the tag) |
| Run instructions | `docs/RUN.md` |
| Build instructions | `docs/BUILD.md` |
| Changelog | `changelog.txt` |
| Translation | `XTranslation` via GitLocalize |
| Donation | PayPal link in `README.md` badge |

Sources: [README.md:1-13]()

---

## Contributor Acknowledgments

Past contributors are listed in `THANKS.md` as an HTML table with avatar images. Each contributor's metadata is stored as a JSON file under `images/thanks/`, following a shared schema.

### Contributor Record Schema

Each entry under `images/thanks/` is a pair of files:

- `<Name>.json` — structured metadata
- `<Name>.png` — avatar image

Example from `images/thanks/AdamHenault.json`:

```
{
    "data": {
        "name": "Adam Henault",
        "website": "http://adamhlt.com/",
        "github": "adamhlt",
        "twitter": "",
        "avatar": "AdamHenault.png"
    }
}
```

**Contributor record structure (code entities):**

```mermaid
graph TD
    ThanksDir["images/thanks/"]
    JSON["NameHere.json\n(name, website, github, twitter, avatar)"]
    PNG["NameHere.png\n(avatar image)"]
    THANKS_MD["THANKS.md\n(rendered as HTML table)"]

    ThanksDir --> JSON
    ThanksDir --> PNG
    JSON -->|"name and links"| THANKS_MD
    PNG -->|"img src attribute"| THANKS_MD
```

Sources: [images/thanks/AdamHenault.json:1-9](), [images/thanks/DavClark.json:1-9](), [images/thanks/IntegralTech.json:1-9](), [THANKS.md:1-20]()

### Acknowledged Contributors

The following individuals and organizations are listed in `THANKS.md`:

| Name | GitHub Handle |
|---|---|
| Adam Henault | `adamhlt` |
| Adric Net | `adricnet` |
| Ali Hadi | `ashemery` |
| Anderson Leite | `buzzer-re` |
| Christopher Layne | `clayne` |
| Dan0xE | `Dan0xE` |
| Dav Clark | `davclark` |
| David Zimmer | `dzzie` |
| Duncan Ogilvie | `mrexodia` |
| elastic | `elastic` |
| Fernando Mercês | `merces` |
| Filip Navara | `filipnavara` |
| fr0zenbag | `fr0zenbag` |
| FrenchYeti | `FrenchYeti` |
| Gilad Reich | `giladreich` |
| Adam (Hexacorn) | — |
| Derick Estrada | `hmstk` |
| Integral-Tech | `Integral-Tech` |
| Jason Jack Tan | `Perthys` |
| Jiří Vinopal | — |
| João Vitor | `keowu` |
| Leandro Fróes | `leandrofroes` |
| misonothx | `miso-xyz` |
| miT231-spec | `miT231-spec` |
| phithon | `phith0n` |
| Robert Musser | `rmusser01` |
| sapdragon | `sapdragon` |
| SpriteOvO | `SpriteOvO` |
| Xylit0l | `Xyl2k` |

Sources: [THANKS.md:1-412]()

---

## Special Thanks

`README.md` lists **PELock Software Protection & Reverse Engineering** as a special acknowledgment outside of the standard `THANKS.md` contributor table.

Sources: [README.md:25-28]()