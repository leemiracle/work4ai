<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/XPEViewer · page 1 Overview · fetched 2026-11-16 -->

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

