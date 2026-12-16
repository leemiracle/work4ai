# Page: XAPKDetector Overview

# XAPKDetector Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [global.h](global.h)

</details>



**XAPKDetector** is a cross-platform (Windows, Linux, macOS) analysis tool designed to identify build tools, libraries, and protection mechanisms within Android-related files, specifically APK and DEX formats [[README.md:6-9]](). It serves as a specialized frontend for a vast ecosystem of binary analysis libraries, providing both a graphical user interface and a headless command-line interface.

The project is built on the Qt framework and leverages an extensive micro-repository architecture consisting of over 50 git submodules [[.gitmodules:1-165]](). This modular design allows XAPKDetector to share core scanning, parsing, and visualization components with other tools in the "Detect-It-Easy" (DIE) family.

### Key Capabilities

*   **Deep Static Analysis**: Identification of compilers, obfuscators, packers, and third-party SDKs using the `Detect-It-Easy` scripting engine [[.gitmodules:112-114]]() and `XYara` rule matching [[.gitmodules:136-138]]().
*   **Multi-Format Support**: Native parsing of Android-specific formats (DEX, APK) as well as standard binary formats (ELF, PE, Mach-O) via the `Formats` and `XDEX` submodules [[.gitmodules:1-3]]() [[.gitmodules:13-15]]().
*   **Interactive Inspection**: Advanced visualization tools including Hex editors, Disassemblers, Entropy graphs, and Archive browsers [[.gitmodules:55-60]]() [[.gitmodules:40-42]]().
*   **Symbol Resolution**: C++ demangling and symbol browsing to aid in reverse engineering native libraries found within APKs [[.gitmodules:70-75]]().

### System Architecture

XAPKDetector acts as an orchestrator for several specialized layers. The high-level relationship between these subsystems is illustrated below.

#### Subsystem Interaction Map
```mermaid
graph TD
    subgraph "Frontend Layer"
        GUI["GuiMainWindow (Qt)"]
        CLI["xapkdc (Console)"]
    end

    subgraph "Orchestration Layer"
        XSE["XScanEngine"]
        SA["SpecAbstract"]
    end

    subgraph "Analysis Layer"
        DIE["die_script (Signatures)"]
        YARA["XYara (Rules)"]
        XBA["XBinary (Parsers)"]
    end

    subgraph "Data Layer"
        XA["XArchive (APK/ZIP)"]
        XDEX["XDEX (Dalvik)"]
        XELF["Formats (ELF)"]
    end

    GUI --> XSE
    CLI --> XSE
    XSE --> SA
    SA --> DIE
    SA --> YARA
    DIE --> XBA
    XBA --> XA
    XBA --> XDEX
    XBA --> XELF
```
**Sources:** [[.gitmodules:1-15]](), [[.gitmodules:112-114]](), [[.gitmodules:136-138]](), [[.gitmodules:151-153]]()

### Code Entity Mapping

To bridge the gap between natural language features and the codebase, the following diagram maps major functional areas to their primary code entry points and classes.

#### Functional Entity Mapping
```mermaid
graph LR
    subgraph "Core Engines"
        "StaticScan"["StaticScan Submodule"]
        "XScanEngine"["XScanEngine Class"]
        "SpecAbstract"["SpecAbstract Class"]
    end

    subgraph "Format Handlers"
        "XBinary"["XBinary Class"]
        "XArchive"["XArchive Class"]
        "XDEX"["XDEX Class"]
    end

    subgraph "UI Components"
        "GuiMainWindow"["GuiMainWindow Class"]
        "archive_widget"["archive_widget Submodule"]
        "XHexView"["XHexView Class"]
    end

    "GuiMainWindow" -- "Invokes" --> "XScanEngine"
    "XScanEngine" -- "Inherits" --> "SpecAbstract"
    "SpecAbstract" -- "Uses" --> "XBinary"
    "XBinary" -- "Specialized by" --> "XDEX"
    "XBinary" -- "Specialized by" --> "XArchive"
    "archive_widget" -- "Visualizes" --> "XArchive"
```
**Sources:** [[.gitmodules:1-15]](), [[.gitmodules:52-57]](), [[.gitmodules:151-153]](), [[global.h:26-27]]()

### Project Configuration

The application identifies itself internally as `xapkd` with the display name `XAPKDetector` [[global.h:26-27]](). It maintains configuration state across sessions using two primary INI files:
*   **Settings**: `xapkd.ini` (defined via `X_OPTIONSFILE`) [[global.h:31]]()
*   **Keybindings**: `shortcuts.ini` (defined via `X_SHORTCUTSFILE`) [[global.h:32]]()

### Further Information

For detailed technical documentation on specific areas of XAPKDetector, please refer to the following child pages:

*   **[Getting Started](#1.1)**: Step-by-step guide for cloning the repository with its ~50 submodules and building the project using Qt, CMake, or qmake across different platforms.
*   **[Repository Structure and Submodule Architecture](#1.2)**: A deep dive into the micro-repository pattern, explaining how the `Formats`, `StaticScan`, and `Controls` layers are wired together into a cohesive application.

---
**Sources:**
* [[.gitmodules:1-165]]()
* [[global.h:1-35]]()
* [[README.md:1-36]]()
* [[LICENSE:1-21]]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.pri](build.pri)
- [build_libs/build_libs.pro](build_libs/build_libs.pro)
- [build_msvc_win32.bat](build_msvc_win32.bat)
- [build_msvc_win64.bat](build_msvc_win64.bat)
- [build_msvc_winxp.bat](build_msvc_winxp.bat)
- [xapkdetector_source.pro](xapkdetector_source.pro)

</details>



This page provides a technical guide for setting up the development environment, building from source, and deploying **XAPKDetector**. The project is a cross-platform tool designed for APK/XAPK analysis, utilizing the Qt framework and a modular submodule-based architecture.

## 1. Environment Setup

### 1.1 Cloning the Repository
XAPKDetector relies heavily on git submodules (approximately 50) to manage its core engines and UI components. A standard clone is insufficient; you must initialize submodules recursively.

```bash
git clone --recursive https://github.com/horsicq/XAPKDetector.git
cd XAPKDetector
```

### 1.2 Prerequisites
The project supports both **Qt5** and **Qt6**.

*   **Build Systems:** `qmake` (primary for Windows/Legacy) or `CMake` (version 3.10+). [CMakeLists.txt:1-1]()
*   **Compilers:**
    *   **Windows:** MSVC 2013 (for XP compatibility), MSVC 2017, or MSVC 2019. [build.pri:45-56]()
    *   **Linux:** GCC with standard development headers. [build.pri:26-33]()
    *   **macOS:** Clang (Xcode). [build.pri:35-42]()
*   **Dependencies:** 
    *   Qt 5.15.2 is the recommended baseline for modern builds. [CMakeLists.txt:6-10]()
    *   7-Zip and Inno Setup 6 (required for Windows packaging scripts). [build_msvc_win64.bat:3-4]()

---

## 2. Build Process

The project uses a tiered build approach. Libraries must be compiled before the frontend applications.

### 2.1 Building with qmake (Recommended)
The top-level project file `xapkdetector_source.pro` manages the build order via the `subdirs` template. [xapkdetector_source.pro:1-5]()

1.  **Libraries:** Compiled first via `build_libs/build_libs.pro`. This includes `XArchive`, `XCapstone`, `XCppfilt`, and `XYara`. [build_libs/build_libs.pro:1-5]()
2.  **Frontends:** `gui_source` (GUI) and `console_source` (CLI) are compiled after libraries are linked. [xapkdetector_source.pro:4-5]()

**Output Directories:**
The build configuration automatically redirects binaries based on the build type. [build.pri:3-7]()
*   **Debug:** `./build/debug`
*   **Release:** `./build/release`

### 2.2 Building with CMake
CMake can be used for cross-platform consistency. It handles the inclusion of subdirectories for core libraries and applications. [CMakeLists.txt:16-22]()

```bash
mkdir build && cd build
cmake ..
make
```

### 2.3 Build Flow Diagram
The following diagram illustrates how the build system traverses the project structure to resolve dependencies.

**Build Dependency Tree**
```mermaid
graph TD
    subgraph "Top Level: xapkdetector_source.pro"
        ROOT["xapkdetector_source.pro"] --> LIBS["build_libs/build_libs.pro"]
        ROOT --> GUI["gui_source/gui_source.pro"]
        ROOT --> CLI["console_source/console_source.pro"]
    end

    subgraph "Core Libraries (Static)"
        LIBS --> XA["XArchive (APK/ZIP Handling)"]
        LIBS --> XC["XCapstone (Disassembly)"]
        LIBS --> XCF["XCppfilt (Demangling)"]
        LIBS --> XY["XYara (Signature Matching)"]
    end

    GUI -.-> |Links| XA
    GUI -.-> |Links| XC
    CLI -.-> |Links| XA
    
    style ROOT stroke-width:2px
    style LIBS stroke-width:2px
```
**Sources:** [xapkdetector_source.pro:1-5](), [build_libs/build_libs.pro:1-5](), [CMakeLists.txt:16-22]()

---

## 3. Platform-Specific Instructions

### 3.1 Windows
Windows builds often require specific flags for legacy support (e.g., Windows XP). The project uses `/D_USING_V110_SDK71_` and `/SUBSYSTEM:WINDOWS,5.01` when targeting 32-bit MSVC to maintain XP compatibility. [build.pri:48-55]()

Automated build scripts are provided for different architectures:
*   **Win64:** `build_msvc_win64.bat` targets Qt 5.15.2 and MSVC 2019. [build_msvc_win64.bat:1-2]()
*   **Win32:** `build_msvc_win32.bat` targets 32-bit MSVC 2019. [build_msvc_win32.bat:1-2]()
*   **WinXP:** `build_msvc_winxp.bat` targets Qt 5.6.3 and MSVC 2013. [build_msvc_winxp.bat:1-2]()

### 3.2 Linux & Docker
For Linux, the project supports standard installation via `install.sh`. [xapkdetector_source.pro:12]()

**Installation Paths (CMake):**
| Asset | Destination |
| :--- | :--- |
| Binary (`xapkd`) | `${CMAKE_INSTALL_BINDIR}` |
| Desktop Entry | `/usr/share/applications/xapkd.desktop` |
| Icons | `/usr/share/icons/hicolor` |
| Signatures | `${CMAKE_INSTALL_LIBDIR}/xapkd/signatures/crypto.db` |

**Sources:** [CMakeLists.txt:26-31](), [xapkdetector_source.pro:7-13]()

---

## 4. Running the Application

### 4.1 GUI Version (`xapkd`)
The GUI provides an interactive interface for deep-scanning APKs.
*   **Portable Mode:** On Windows, setting `X_PORTABLE=1` in build scripts ensures the application looks for configurations (like `xapkd.ini`) in its local directory rather than system folders. [build_msvc_win64.bat:8]()
*   **Styles:** The application loads QSS themes from the `XStyles/qss` directory. [CMakeLists.txt:30]()

### 4.2 Console Version (`xapkdc`)
The CLI version is designed for automation and headless environments. It shares the same underlying engine as the GUI but outputs to `stdout`.

### 4.3 Data Flow: Initialization to Execution
This diagram maps the natural language "Start Application" to the code entities involved in the boot process.

**Application Entry Logic**
```mermaid
sequenceDiagram
    participant User
    participant Main as "main_gui.cpp / main_console.cpp"
    participant Opt as "XOptions (xapkd.ini)"
    participant Engine as "XScanEngine"
    participant DB as "signatures/crypto.db"

    User->>Main: Execute xapkd/xapkdc
    Main->>Opt: Initialize Settings
    Note over Main,Opt: [xapkdetector_source.pro:4-5]
    Main->>DB: Load Signatures
    Note over Main,DB: [CMakeLists.txt:31]
    User->>Main: Provide File Path
    Main->>Engine: Process(FilePath)
    Engine-->>Main: Return SCAN_RESULT
    Main-->>User: Display Results
```
**Sources:** [xapkdetector_source.pro:4-5](), [CMakeLists.txt:31](), [build.pri:4-7]()

---

## 5. Summary of Build Configurations

| Parameter | Windows (MinGW/MSVC) | Linux (GCC) | macOS (Clang) |
| :--- | :--- | :--- | :--- |
| **Warning Suppression** | `-Wno-missing-field-initializers` | `-Wno-missing-field-initializers` | `-Wno-deprecated-declarations` |
| **Security Flags** | `-Werror=format-security` | `-Werror=format-security` | N/A |
| **XP Support** | Enabled via MSVC flags | N/A | N/A |
| **Architecture** | x86, x64 | x86, x64, ARM | x86_64 |

**Sources:** [build.pri:17-58](), [CMakeLists.txt:11-14]()

---

# Page: Repository Structure and Submodule Architecture

# Repository Structure and Submodule Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [build.pri](build.pri)
- [xapkdetector_source.pro](xapkdetector_source.pro)

</details>



XAPKDetector utilizes a sophisticated micro-repository design pattern, where the project is composed of over 50 independent Git submodules [`.gitmodules`:1-165](). This architecture promotes extreme code reuse across different binary analysis tools (such as Detect-It-Easy and DiE-engine) while maintaining a modular separation between core logic, UI components, and utility layers.

## Submodule Organization

The submodules are logically categorized into functional layers. This layering ensures that core analysis engines remain independent of the graphical user interface, allowing for both the CLI (`xapkdc`) and GUI (`XAPKDetector`) frontends to share the same underlying logic.

### 1. Core Analysis Engines
These submodules provide the "intelligence" of the application, handling file parsing, signature matching, and binary inspection.

| Submodule | Purpose |
|:---|:---|
| `Formats` | The foundation layer for parsing file structures (PE, ELF, MACH-O). [`.gitmodules`:1-3]() |
| `XScanEngine` | The central coordinator for scanning operations. [`.gitmodules`:151-153]() |
| `SpecAbstract` | Abstract base classes for file-type detectors. [`.gitmodules`:7-9]() |
| `die_script` | The scripting engine for Detect-It-Easy signatures. [`.gitmodules`:112-114]() |
| `XArchive` | Handles ZIP/APK/IPA container extraction and parsing. [`.gitmodules`:10-12]() |
| `XDEX` | Specialized parser for Dalvik Executable (Android) files. [`.gitmodules`:13-15]() |

### 2. UI Widgets and Components
XAPKDetector follows a "Widget-Engine" split. UI components are encapsulated in their own repositories, often paired with a corresponding engine.

| Submodule | UI Entity | Linked Engine/Logic |
|:---|:---|:---|
| `XHexView` | `XHexView` [`.gitmodules`:55-57]() | `XBinary` (from `Formats`) |
| `XDisasmView` | `XDisasmView` [`.gitmodules`:58-60]() | `XDisasmCore` [`.gitmodules`:154-156]() |
| `archive_widget` | `ArchiveWidget` [`.gitmodules`:52-54]() | `XArchive` |
| `XEntropyWidget` | `XEntropyWidget` [`.gitmodules`:40-42]() | `XQwt` (Graphing) [`.gitmodules`:46-48]() |
| `FormatWidgets` | Various format-specific views [`.gitmodules`:37-39]() | `Formats` |

### 3. Infrastructure and Utilities
These modules handle cross-cutting concerns like settings, translations, and build tools.

| Submodule | Purpose |
|:---|:---|
| `XOptions` | Handles configuration persistence (`xapkd.ini`). [`.gitmodules`:16-18]() |
| `XTranslation` | Manages multi-language support. [`.gitmodules`:22-24]() |
| `XStyles` | Provides QSS-based UI theming. [`.gitmodules`:19-21]() |
| `XUpdate` | Logic for checking and downloading updates. [`.gitmodules`:124-126]() |

**Sources:** [`.gitmodules`:1-165]()

---

## System Architecture Diagram

The following diagram illustrates how the top-level project wires these submodules together, transitioning from the build system to the functional code entities.

### Build and Entity Mapping
Title: Build System to Code Entity Mapping
```mermaid
graph TD
    subgraph "Build System"
        PRO["xapkdetector_source.pro"]
        BL["build_libs.pro"]
        GS["gui_source.pro"]
        CS["console_source.pro"]
    end

    subgraph "Core Engines (Static Libs)"
        XB["XBinary (Formats)"]
        XSE["XScanEngine"]
        DS["die_script"]
        XA["XArchive"]
    end

    subgraph "UI Layer (Widgets)"
        MW["GuiMainWindow"]
        AW["archive_widget"]
        HV["XHexView"]
        DV["XDisasmView"]
    end

    PRO --> BL
    PRO --> GS
    PRO --> CS

    BL --> XB
    BL --> XSE
    BL --> DS
    BL --> XA

    GS --> MW
    MW --> AW
    MW --> HV
    MW --> DV

    AW -.-> XA
    HV -.-> XB
    XSE -.-> DS
```
**Sources:** [`xapkdetector_source.pro`:1-6](), [`.gitmodules`:1-165]()

---

## Wiring Logic: CMake and Pro Files

The project uses a dual build system: `qmake` for development and `CMake` for cross-platform CI/CD.

### Submodule Integration via qmake
The top-level `xapkdetector_source.pro` uses the `subdirs` template to manage the build order [`xapkdetector_source.pro`:1-6](). 
1. **`build_libs`**: Compiles all submodules as static libraries (`.a` or `.lib`).
2. **`gui_source`**: Links the static libraries into the graphical executable.
3. **`console_source`**: Links the static libraries into the CLI executable.

### Global Build Configuration
The `build.pri` file acts as a central configuration hub for all submodules, defining:
*   **Destination Directories**: Sets `DESTDIR` based on `debug` or `release` configurations [`build.pri`:3-7]().
*   **Compiler Flags**: Standardizes warning suppressions across Linux (`gcc`), macOS (`clang`), and Windows (`mingw`/`msvc`) [`build.pri`:17-42]().
*   **Windows XP Compatibility**: For 32-bit builds, it injects `SDK71` defines and sets the subsystem version to `5.01` to maintain compatibility with legacy systems [`build.pri`:44-58]().

### Submodule Communication Flow
Title: Data Flow and Class Interaction
```mermaid
graph LR
    subgraph "Input Processing"
        F["File / Buffer"] --> XA["XArchive::openDevice()"]
        XA --> XR["XArchive::getRecords()"]
    end

    subgraph "Analysis Pipeline"
        XR --> XSE["XScanEngine::scanDevice()"]
        XSE --> DS["die_script::process()"]
        DS --> SR["SCAN_RESULT"]
    end

    subgraph "UI Presentation"
        SR --> MW["GuiMainWindow::showResult()"]
        MW --> HV["XHexView::setData()"]
    end
```
**Sources:** [`.gitmodules`:10-12](), [`.gitmodules`:151-153](), [`.gitmodules`:112-114](), [`.gitmodules`:55-57]()

## Implementation Details

### The "build_libs" Pattern
Instead of each submodule being compiled multiple times, the `build_libs` directory contains a project file that includes the `.pri` files of all submodules. This generates a set of static libraries in the `build/` directory.

### Header Management
Submodules are included in the main project using their relative paths. For example, to use `XBinary`, the project includes `Formats/xbinary.h`. This ensures that any changes made within a submodule are immediately reflected in the main project upon recompilation, provided the submodule has been updated via `git submodule update`.

**Sources:** [`xapkdetector_source.pro`:1-13](), [`build.pri`:1-66](), [`.gitmodules`:1-165]()

---

# Page: Scan Engine and SpecAbstract

# Scan Engine and SpecAbstract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console_source/console_source.pro](console_source/console_source.pro)
- [console_source/main_console.cpp](console_source/main_console.cpp)

</details>



The scanning logic in XAPKDetector is built upon a modular architecture that separates file format identification, data extraction, and result presentation. At the heart of this system is the `XScanEngine` (provided via the `SpecAbstract` submodule), which coordinates how files are traversed and analyzed based on user-defined parameters.

### XScanEngine and SpecAbstract

The `SpecAbstract` class serves as the primary interface for the scanning engine. It inherits from `XScanEngine` and provides a unified entry point for both the GUI and CLI frontends to perform file analysis.

#### Key Structures and Options

The behavior of the engine is controlled by the `SpecAbstract::SCAN_OPTIONS` structure. This structure defines the depth and methodology of the scan.

| Option | Code Identifier | Description |
| :--- | :--- | :--- |
| **Recursive Scan** | `bIsRecursiveScan` | Enables scanning into subdirectories or nested containers. |
| **Deep Scan** | `bIsDeepScan` | Performs exhaustive analysis of file contents beyond headers. |
| **Heuristic Scan** | `bIsHeuristicScan` | Uses heuristic algorithms to identify unknown or modified formats. |
| **All Types** | `bIsAllTypesScan` | Forces the engine to check against all known file signatures. |

The results of a scan are encapsulated in `XScanEngine::SCAN_RESULT`, which primarily contains a `listRecords` (a list of identified components, versions, and types).

#### Data Flow: From Invocation to Result

The following diagram illustrates how the `main_console.cpp` entry point configures the engine and processes the resulting data.

**Console Scan Initialization Flow**
```mermaid
graph TD
    subgraph "Console Space (main_console.cpp)"
        START["main()"] --> PARSE["QCommandLineParser::process()"]
        PARSE --> OPTS["Initialize SpecAbstract::SCAN_OPTIONS"]
        OPTS --> SF["ScanFiles()"]
    end

    subgraph "Engine Space (SpecAbstract Submodule)"
        SF --> EXEC["SpecAbstract::scanFile()"]
        EXEC --> ENGINE["XScanEngine logic"]
        ENGINE --> RES["XScanEngine::SCAN_RESULT"]
    end

    subgraph "Model Space (ScanItemModel)"
        RES --> MODEL["ScanItemModel::ScanItemModel()"]
        MODEL --> OUT["model.toString() / model.coloredOutput()"]
    end

    OUT --> END["Terminal Output"]
```

**Sources:**
- `console_source/main_console.cpp:29-70` (ScanFiles implementation)
- `console_source/main_console.cpp:129-139` (SCAN_OPTIONS initialization)
- `console_source/main_console.cpp:52-54` (Engine invocation and Model creation)

---

### ScanItemModel and Output Formatting

Once `XScanEngine` produces a `SCAN_RESULT`, the `ScanItemModel` class is responsible for translating the raw scan records into human-readable or machine-parsable formats. 

#### Format Support
The engine supports multiple output formats by mapping `SCAN_OPTIONS` flags to `XBinary::FORMATTYPE` values:
- **Text/Console**: Default mode, often uses `coloredOutput()` for terminal readability.
- **Structured Data**: Supports `JSON`, `XML`, `CSV`, and `TSV` via `ScanItemModel::toString()`.

#### Code Mapping: Frontend to Engine Entities
This diagram maps the CLI arguments to the internal engine flags and the subsequent model transformation.

**CLI to Engine Entity Mapping**
```mermaid
classDiagram
    class "QCommandLineOption" {
        +clRecursiveScan "-r"
        +clDeepScan "-d"
        +clHeuristicScan "-e"
        +clAllTypesScan "-a"
    }

    class "SpecAbstract::SCAN_OPTIONS" {
        +bIsRecursiveScan : bool
        +bIsDeepScan : bool
        +bIsHeuristicScan : bool
        +bIsAllTypesScan : bool
    }

    class "XScanEngine::SCAN_RESULT" {
        +listRecords : QList~SCAN_STRUCT~
    }

    class "ScanItemModel" {
        +toString(formatType)
        +coloredOutput()
    }

    "QCommandLineOption" ..> "SpecAbstract::SCAN_OPTIONS" : maps to
    "SpecAbstract::SCAN_OPTIONS" --> "XScanEngine" : configures
    "XScanEngine" ..> "XScanEngine::SCAN_RESULT" : produces
    "XScanEngine::SCAN_RESULT" --* "ScanItemModel" : ingested by
```

**Sources:**
- `console_source/main_console.cpp:91-114` (Command line options definition)
- `console_source/main_console.cpp:56-61` (Format type mapping)
- `console_source/main_console.cpp:64-67` (Output invocation)

---

### Implementation Details

#### Console Frontend (xapkdc)
The console frontend `xapkdc` is defined in `console_source/console_source.pro`. It is a pure console application (`QT -= gui`) that includes essential modules for mobile and archive analysis:
- `use_dex`: For Dalvik Executable analysis.
- `use_archive`: For APK/ZIP container handling.
- `use_pdf`: For PDF document analysis.

The `main` function utilizes `XBinary::findFiles` to handle directory recursion and wildcard expansion before passing individual files to the `SpecAbstract` engine.

#### SpecAbstract Integration
The engine is integrated as an external library dependency. In the build system, it is included via:
`include(../../_mylibs/SpecAbstract/specabstract.pri)`

This allows XAPKDetector to share the same core scanning logic with other tools in the ecosystem while maintaining specialized detection rules for Android-specific formats (APKs, DEX, Manifests).

**Sources:**
- `console_source/console_source.pro:1-12` (Project configuration)
- `console_source/console_source.pro:21-24` (SpecAbstract library inclusion)
- `console_source/main_console.cpp:37-37` (File discovery via XBinary)

---

# Page: Detect-It-Easy (DIE) and Signature System

# Detect-It-Easy (DIE) and Signature System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)

</details>



The Detect-It-Easy (DIE) integration provides XAPKDetector with advanced binary identification capabilities. It moves beyond simple magic-number checks by employing a custom scripting engine, a comprehensive signature database, and YARA rule matching to identify compilers, linkers, packers, and protection tools within files.

## Architecture Overview

The signature system is built on a multi-layered architecture that separates the detection logic (scripts) from the execution engine and the user interface.

### Component Interaction Diagram
The following diagram illustrates how the core DIE components interact during a file scan.

**DIE Scanning Data Flow**
```mermaid
graph TD
    subgraph "Logic Layer"
        DIE_SCRIPT["die_script::DiE_Script"]
        XYARA["XYara::XYara"]
    end

    subgraph "Data Layer"
        CRYPTO_DB["crypto.db (Signatures)"]
        YARA_RULES["*.yar (YARA Rules)"]
    end

    subgraph "UI Layer"
        DIE_WIDGET["die_widget::DIEScriptsWidget"]
        YARA_WIDGET["yara_widget::YaraWidget"]
    end

    XSCAN["XScanEngine"] --> DIE_SCRIPT
    XSCAN --> XYARA
    DIE_SCRIPT --> CRYPTO_DB
    XYARA --> YARA_RULES
    DIE_SCRIPT --> DIE_WIDGET
    XYARA --> YARA_WIDGET
```
**Sources:** [.gitmodules:112-114](), [.gitmodules:136-144](), [.gitmodules:151-153]()

## The DIE Scripting Engine (`die_script`)

The `die_script` submodule is the heart of the detection system. It utilizes a JavaScript-like syntax to define detection logic. This allows signatures to be highly flexible, performing complex checks such as searching for specific byte patterns, calculating entropy, or parsing header fields.

### Key Features
*   **Virtual Machine Execution:** Scripts are executed in a controlled environment that provides access to the binary data through a standardized API.
*   **Heuristic Analysis:** Scripts can perform calculations to determine the likelihood of a specific packer or compiler.
*   **Signature Database:** The system loads signatures from the `signatures` submodule, which are often compiled into a `crypto.db` SQLite database for performance.

**Sources:** [.gitmodules:67-69](), [.gitmodules:112-114]()

## YARA Integration (`XYara`)

For pattern-based matching, XAPKDetector integrates the YARA engine via the `XYara` submodule. This allows the application to leverage the vast ecosystem of community-developed YARA rules for malware detection and file identification.

### Implementation Details
*   **XYara Wrapper:** A C++ wrapper around the libyara library that provides an interface compatible with the XAPKDetector's scanning pipeline.
*   **Asynchronous Matching:** YARA scans can be performed in separate threads to maintain GUI responsiveness.
*   **Rule Management:** The `yara_widget` provides a user interface for loading, enabling, and viewing the results of YARA rule matches.

**Sources:** [.gitmodules:136-141]()

## Detection Results and UI

Results from both `die_script` and `XYara` are aggregated and displayed to the user.

### Result Flow Diagram
This diagram maps the transition from raw scan data to the UI components.

**Scan Result to UI Mapping**
```mermaid
graph LR
    subgraph "Engine Space"
        SCAN_RES["XScanEngine::SCAN_RESULT"]
        DIE_RES["DiE_Script::SCAN_STRUCT"]
    end

    subgraph "UI Space"
        W_MAIN["GuiMainWindow"]
        W_DIE["die_widget::DIEScriptsWidget"]
        W_YARA["yara_widget::YaraWidget"]
    end

    SCAN_RES -- "Contains" --> DIE_RES
    DIE_RES -- "Displayed in" --> W_DIE
    SCAN_RES -- "Signals update" --> W_MAIN
    W_MAIN -- "Manages" --> W_YARA
```
**Sources:** [.gitmodules:142-144](), [.gitmodules:151-153]()

### UI Components
| Component | Submodule | Purpose |
| :--- | :--- | :--- |
| `DIEScriptsWidget` | `die_widget` | Displays detected signatures, versions, and types (Compiler, Packer, etc.). |
| `YaraWidget` | `yara_widget` | Lists triggered YARA rules and the specific offsets/strings that matched. |
| `DialogSearchSignatures` | `FormatDialogs` | Allows users to manually search for signatures within a specific file range. |

**Sources:** [.gitmodules:34-36](), [.gitmodules:139-144]()

## Signature Database (`crypto.db`)

While individual scripts exist in the `signatures` repository, they are typically processed into a high-performance database.

1.  **Source Scripts:** Located in `signatures/`, organized by file format (PE, ELF, DEX, etc.).
2.  **Compilation:** Scripts are validated and indexed.
3.  **Runtime Access:** `die_script` queries the database during the `XScanEngine` pass to find matching logic for the current file format.

**Sources:** [.gitmodules:67-69](), [.gitmodules:112-114](), [.gitmodules:151-153]()

---

# Page: GUI Application

# GUI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_source/guimainwindow.cpp](gui_source/guimainwindow.cpp)
- [gui_source/guimainwindow.h](gui_source/guimainwindow.h)
- [gui_source/main_gui.cpp](gui_source/main_gui.cpp)

</details>



The XAPKDetector GUI is a Qt-based graphical interface designed to provide an interactive environment for APK and binary analysis. It serves as the orchestration layer that ties together various specialized widgets—such as hex viewers, archive browsers, and signature scanners—into a unified workflow. The application follows a modular architecture where the main window manages the high-level file lifecycle while delegating specific inspection tasks to specialized dialogs and sub-widgets.

### Application Lifecycle and Entry Point

The application initializes in `gui_source/main_gui.cpp`. It configures global application metadata, sets up high-DPI scaling, and initializes the `XOptions` system. `XOptions` is responsible for loading the `xapkd.ini` configuration file, which dictates the UI language, visual style (e.g., Fusion), and custom QSS theming before the `GuiMainWindow` is instantiated.

**GUI Initialization Flow**
```mermaid
graph TD
    subgraph "Startup [main_gui.cpp]"
        START["main()"] --> XOPT_INIT["XOptions::load()"]
        XOPT_INIT --> ADJ_VIEW["XOptions::adjustApplicationView()"]
        ADJ_VIEW --> MW_INIT["GuiMainWindow w"]
    end

    subgraph "Main Window [guimainwindow.cpp]"
        MW_INIT --> SETUP_UI["ui->setupUi(this)"]
        SETUP_UI --> LOAD_SHORTCUTS["g_xShortcuts.load()"]
        LOAD_SHORTCUTS --> HANDLE_ARGS["handleFile(argv[1])"]
    end

    subgraph "File Ingestion"
        HANDLE_ARGS --> ARCH_WIDGET["ui->widgetArchive->setFileName()"]
        ARCH_WIDGET --> SCAN_AUTO["scanFile() if isScanAfterOpen"]
    end
```
**Sources:**
- [gui_source/main_gui.cpp:26-78]()
- [gui_source/guimainwindow.cpp:25-80]()

---

### Main Window Components

The `GuiMainWindow` class acts as the central hub for user interaction. It implements drag-and-drop functionality and provides a toolbar for accessing the primary analysis tools. Key responsibilities include:

*   **File Handling:** Managing file ingestion via `handleFile`, which triggers the `archive_widget` to parse the container (APK/ZIP) [gui_source/guimainwindow.cpp:90-115]().
*   **Tool Integration:** Providing buttons to launch `DialogHexView`, `SearchStringsWidget`, `XHashWidget`, and `XEntropyWidget` [gui_source/guimainwindow.cpp:203-240]().
*   **Format Awareness:** Dynamically enabling/disabling buttons (DEX, ELF, AndroidManifest) based on the contents detected within the loaded file [gui_source/guimainwindow.cpp:99-108]().

For details on the main window's internal logic and archive integration, see [Main Window and Application Entry Point](#3.1).

**Sources:**
- [gui_source/guimainwindow.h:40-86]()
- [gui_source/guimainwindow.cpp:90-115]()

---

### Dialogs and Configuration

XAPKDetector utilizes a variety of modal dialogs to handle complex configurations and secondary analysis views. The GUI relies on two primary persistence objects:
1.  **`XOptions` (xapkd.ini):** Stores UI preferences, scan settings, and search paths [gui_source/guimainwindow.cpp:41-59]().
2.  **`XShortcuts` (shortcuts.ini):** Manages keyboard mappings for different analysis contexts like Hex, Disasm, and Archive views [gui_source/guimainwindow.cpp:61-69]().

Common dialogs include `DialogOptions` for engine tuning and `DialogAbout` for version information.

For details on configuration management and available dialogs, see [Dialogs and Options](#3.2).

**Sources:**
- [gui_source/guimainwindow.cpp:142-158]()
- [gui_source/guimainwindow.cpp:187-194]()

---

### UI Customization and Localization

The interface supports extensive customization through the `XTranslation` and `XStyles` submodules. At startup, `XOptions` detects the system language or loads a user-defined locale from the `gui_source/translation/` directory, which contains numerous `.ts` files for international support. The visual appearance can be modified via QSS (Qt Style Sheets), allowing for "Dark Mode" or other custom themes.

For details on theming and language support, see [Internationalisation and Theming](#3.3).

**Sources:**
- [gui_source/main_gui.cpp:61-72]()
- [gui_source/guimainwindow.cpp:43-45]()

---

### GUI Entity Mapping

The following diagram bridges the high-level UI components to their respective implementation classes in the codebase.

**Component to Class Mapping**
```mermaid
classDiagram
    class "Application Shell" as App {
        main_gui.cpp
    }
    class "Central Hub" as MainWindow {
        GuiMainWindow
        archive_widget
    }
    class "Settings Provider" as Settings {
        XOptions
        XShortcuts
    }
    class "Analysis Dialogs" as Dialogs {
        DialogHexView
        DialogOptions
        DialogShortcuts
    }

    App --> MainWindow : instantiates
    MainWindow *-- Settings : aggregates
    MainWindow ..> Dialogs : launches
    MainWindow o-- "Analysis Widgets" : embeds
```

**Sources:**
- [gui_source/main_gui.cpp:74-77]()
- [gui_source/guimainwindow.h:78-81]()
- [gui_source/guimainwindow.cpp:214-218]()

---

# Page: Main Window and Application Entry Point

# Main Window and Application Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_source/guimainwindow.cpp](gui_source/guimainwindow.cpp)
- [gui_source/main_gui.cpp](gui_source/main_gui.cpp)

</details>



The graphical user interface of XAPKDetector is built using the Qt framework. The application entry point initializes global settings, styles, and high-DPI scaling before launching the `GuiMainWindow`. The main window serves as the central hub for file ingestion, archive exploration, and launching specialized analysis tools for Android-related binary formats.

## Application Entry Point (`main_gui.cpp`)

The `main` function in `gui_source/main_gui.cpp` handles the initial environment setup and application lifecycle.

### Initialization Sequence
1.  **High DPI Support**: Enables `Qt::AA_EnableHighDpiScaling` for compatible Qt versions [gui_source/main_gui.cpp:28-30]().
2.  **Metadata**: Sets organization and application names (e.g., `X_ORGANIZATIONNAME`, `X_APPLICATIONNAME`) [gui_source/main_gui.cpp:39-42]().
3.  **CLI Arguments**: Checks for `--version` or `-v` flags to print version info to the console and exit [gui_source/main_gui.cpp:44-49]().
4.  **XOptions Setup**: Initializes the `XOptions` object, which manages the `xapkd.ini` configuration file. It registers default IDs for font, language, QSS (Qt Style Sheets), and UI styles [gui_source/main_gui.cpp:61-70]().
5.  **View Adjustment**: Applies the loaded theme and style (defaulting to "Fusion") via `XOptions::adjustApplicationView` [gui_source/main_gui.cpp:72]().
6.  **Window Launch**: Instantiates `GuiMainWindow` and enters the Qt event loop [gui_source/main_gui.cpp:74-77]().

**Sources:** [gui_source/main_gui.cpp:26-78]()

## GuiMainWindow: Architecture and Data Flow

`GuiMainWindow` manages the primary UI state, including the file path of the target being analyzed and the availability of format-specific analysis buttons.

### Startup and Configuration
Upon construction, `GuiMainWindow` performs the following:
*   **UI Setup**: Initializes the `Ui::GuiMainWindow` generated from the `.ui` file and sets the window title [gui_source/guimainwindow.cpp:27-29]().
*   **Options and Shortcuts**: Loads `xapkd.ini` and `shortcuts.ini`. It populates `g_xOptions` with default values for DIE (Detect-It-Easy), Hex View, and Disassembly widgets [gui_source/guimainwindow.cpp:41-69]().
*   **Widget Integration**: Connects the `widgetArchive` (an instance of `ArchiveWidget`) to the global options and shortcuts [gui_source/guimainwindow.cpp:71]().
*   **Auto-Open**: If a file path is passed as a command-line argument, it triggers `handleFile` immediately [gui_source/guimainwindow.cpp:77-79]().

### File Ingestion Logic
XAPKDetector supports file opening via a standard dialog, drag-and-drop, or command-line arguments.

| Method | Implementation |
| :--- | :--- |
| **Open Dialog** | `on_pushButtonOpenFile_clicked` uses `QFileDialog::getOpenFileName` [gui_source/guimainwindow.cpp:122-131](). |
| **Drag & Drop** | Re-implements `dragEnterEvent` and `dropEvent` to extract URLs from `QMimeData` [gui_source/guimainwindow.cpp:160-185](). |
| **Internal Processing** | `handleFile(QString sFileName)` validates the file existence and updates the UI [gui_source/guimainwindow.cpp:90-115](). |

### Startup Data Flow
The following diagram illustrates how a file path flows from the OS/User into the internal state and sub-widgets.

**File Ingestion and State Update**
```mermaid
graph TD
    A["OS/User"] -- "argv[1] / Drop / Dialog" --> B["GuiMainWindow::handleFile(sFileName)"]
    B --> C["ui->lineEditFileName->setText"]
    B --> D["ui->widgetArchive->setFileName"]
    D -- "Parses Container" --> E["ArchiveWidget"]
    E -- "getRecordsByFileType" --> F["g_listDEX / g_listELF"]
    B --> G["XArchives::isArchiveRecordPresent"]
    B --> H["XFormats::isSigned"]
    G --> I["Update Button States"]
    H --> I
    F --> I
    B -- "if(isScanAfterOpen)" --> J["GuiMainWindow::scanFile"]
```
**Sources:** [gui_source/guimainwindow.cpp:90-115](), [gui_source/guimainwindow.cpp:171-185]()

## Toolbar and Context Actions

The main window features a series of buttons that launch specialized dialogs. Many of these buttons are dynamically enabled/disabled in `handleFile` based on the contents of the opened file (e.g., if it contains DEX or ELF files).

### Analysis Tool Launchers
*   **Scan**: Calls `scanFile(sFileName)`, which typically invokes the `DialogStaticScan` (part of the DIE engine) [gui_source/guimainwindow.cpp:133-140]().
*   **Hex**: Opens `DialogHexView` after attempting to open the file with `XBinary::tryToOpen` [gui_source/guimainwindow.cpp:203-223]().
*   **Strings**: Launches `DialogSearchStrings` with ANSI/Unicode options [gui_source/guimainwindow.cpp:225-245]().
*   **Hash/Entropy**: Launches `DialogHash` and `DialogEntropy` respectively [gui_source/guimainwindow.cpp:247-285]().
*   **DEX/ELF**: Launches format-specific dialogs (`DialogDEX`, `DialogELF`) using the records extracted by the `widgetArchive` [gui_source/guimainwindow.cpp:307-339]().
*   **Android Manifest**: Checks for `AndroidManifest.xml` within the archive and launches a viewer if present [gui_source/guimainwindow.cpp:341-356]().

### Code Entity Mapping
The following diagram maps UI actions to their corresponding class implementations and logic.

**UI to Code Entity Mapping**
```mermaid
classDiagram
    class GuiMainWindow {
        +handleFile(QString)
        +scanFile(QString)
        +on_pushButtonHex_clicked()
        +on_pushButtonDEX_clicked()
    }
    class XOptions {
        +load()
        +isScanAfterOpen()
    }
    class ArchiveWidget {
        +setFileName()
        +getRecordsByFileType()
    }
    class DialogHexView {
        +setData(QIODevice*, OPTIONS)
    }

    GuiMainWindow *-- XOptions : g_xOptions
    GuiMainWindow *-- ArchiveWidget : ui->widgetArchive
    GuiMainWindow ..> DialogHexView : creates
```
**Sources:** [gui_source/guimainwindow.cpp:25-71](), [gui_source/guimainwindow.h:35-60]()

## Archive Widget Integration

A critical component of `GuiMainWindow` is the `widgetArchive` (class `ArchiveWidget`). Because XAPK files, APKs, and JARs are ZIP-based containers, the main window relies on this widget to provide a virtual filesystem view.

1.  **Integration**: The widget is embedded in the main UI layout and initialized with global settings [gui_source/guimainwindow.cpp:71]().
2.  **Scanning**: When `handleFile` is called, it invokes `ui->widgetArchive->setFileName(...)` [gui_source/guimainwindow.cpp:97]().
3.  **Result Retrieval**: `GuiMainWindow` queries the widget using `getRecordsByFileType` to find internal components like `.dex` or `.so` (ELF) files to enable the respective analysis buttons [gui_source/guimainwindow.cpp:99-104]().

**Sources:** [gui_source/guimainwindow.cpp:97-107]()

---

# Page: Dialogs and Options

# Dialogs and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_source/dialogabout.cpp](gui_source/dialogabout.cpp)
- [gui_source/dialogabout.h](gui_source/dialogabout.h)
- [gui_source/dialogoptions.cpp](gui_source/dialogoptions.cpp)
- [gui_source/dialogoptions.h](gui_source/dialogoptions.h)

</details>



The XAPKDetector GUI provides a suite of modal dialogs for application configuration, metadata display, and directory-level scanning. Settings are managed through a centralized options system that handles persistence to disk, ensuring that user preferences for analysis engines and hex visualization are maintained across sessions.

## Configuration Management

Settings in XAPKDetector are handled by the `XOptions` class, which manages the application's configuration file (typically `xapkd.ini`). This class acts as a central repository for various widget settings, including those for Detect-It-Easy (DIE), hex viewing, and disassembly.

### Data Flow and Persistence
The application uses a modular approach to options where individual functional areas (like the Hex Viewer) have their own specialized options widgets. These are aggregated into the main `DialogOptions` interface.

| Entity | Role | File |
| :--- | :--- | :--- |
| `XOptions` | Core logic for reading/writing `.ini` files and managing setting keys. | [gui_source/dialogoptions.h:36-36]() |
| `DialogOptions` | The main modal dialog containing multiple configuration pages. | [gui_source/dialogoptions.cpp:25-49]() |
| `DIEOptionsWidget` | UI for scan engine settings (e.g., recursive scan, deep scan). | [gui_source/dialogoptions.h:51-51]() |
| `XHexViewOptionsWidget` | UI for hex viewer display settings. | [gui_source/dialogoptions.h:53-53]() |
| `XDisasmViewOptionsWidget` | UI for disassembly engine and syntax highlighting. | [gui_source/dialogoptions.h:54-54]() |

### DialogOptions Implementation
The `DialogOptions` class initializes specialized sub-widgets and adds them to a `widgetOptions` container (of type `XOptionsWidget`). Each sub-widget is linked to the global `XOptions` instance.

**Initialization Sequence:**
1.  `DialogOptions` constructor is called with a pointer to `XOptions` [gui_source/dialogoptions.cpp:25-26]().
2.  Sub-widgets (`DIEOptionsWidget`, `SearchSignaturesOptionsWidget`, `XHexViewOptionsWidget`, `XDisasmViewOptionsWidget`) are instantiated [gui_source/dialogoptions.cpp:29-32]().
3.  Widgets are added as pages to the UI [gui_source/dialogoptions.cpp:36-46]().
4.  `setOptions(pOptions)` is called on each widget to populate current values [gui_source/dialogoptions.cpp:37-46]().

**Sources:**
- [gui_source/dialogoptions.h:42-55]()
- [gui_source/dialogoptions.cpp:25-49]()

## Application Metadata and About Dialog

The `DialogAbout` class provides a standard "About" interface. It displays the application version, developer contact information, and links to the source code repository.

### Component Mapping: Natural Language to Code
The following diagram maps the visual elements of the "About" dialog to the code entities that populate them.

**About Dialog Data Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Title["Application Title & Version"]
        Links["Project Links"]
        Credits["Contributor Credits"]
    end

    subgraph "Code Entity Space"
        X_APP["X_APPLICATIONDISPLAYNAME"]
        X_VER["X_APPLICATIONVERSION"]
        XOptTitle["XOptions::getTitle()"]
        ui_labelVersion["ui->labelVersion"]
        ui_labelSource["ui->labelSourceCode"]
        ui_labelThanks["ui->labelThanks"]
    end

    X_APP --> XOptTitle
    X_VER --> XOptTitle
    XOptTitle --> ui_labelVersion
    Title -.-> ui_labelVersion
    Links -.-> ui_labelSource
    Credits -.-> ui_labelThanks
```

**Implementation Details:**
- The version string is constructed using `XOptions::getTitle` which combines `X_APPLICATIONDISPLAYNAME` and `X_APPLICATIONVERSION` [gui_source/dialogabout.cpp:29-29]().
- External links (GitHub, Website, Donate) are embedded as HTML anchor tags within `QLabel` widgets [gui_source/dialogabout.cpp:31-45]().
- A hardcoded list of contributors is maintained in the `labelThanks` text [gui_source/dialogabout.cpp:46-68]().

**Sources:**
- [gui_source/dialogabout.h:34-46]()
- [gui_source/dialogabout.cpp:25-69]()

## Shortcut Management

Keyboard shortcuts are managed via `XShortcuts`, which persists settings to `shortcuts.ini`. This allows users to redefine key bindings for common actions like opening files, triggering scans, or switching between hex and disassembly views.

### Shortcut Persistence Architecture
The interaction between the UI, the shortcut manager, and the configuration files is depicted below.

**Shortcut Configuration Flow**
```mermaid
graph LR
    subgraph "Storage"
        S_INI["shortcuts.ini"]
    end

    subgraph "Logic Layer"
        XShortcuts["XShortcuts Class"]
        XOptions["XOptions Class"]
    end

    subgraph "UI Layer"
        DialogShortcuts["DialogShortcuts"]
        GuiMainWindow["GuiMainWindow"]
    end

    S_INI <--> XShortcuts
    XShortcuts --> DialogShortcuts
    DialogShortcuts -- "User Edit" --> XShortcuts
    XShortcuts -- "Apply Bindings" --> GuiMainWindow
```

## Specialized Dialogs

### DialogDirectoryScan
This dialog provides the interface for batch processing. Unlike the main window which focuses on a single file/archive, `DialogDirectoryScan` allows:
1.  Selection of a root directory.
2.  Recursive traversal of subdirectories.
3.  Filtering by file extension or binary type.
4.  Exporting the aggregated results of the `XScanEngine`.

### SearchSignaturesOptions
The `SearchSignaturesOptionsWidget` (integrated into `DialogOptions`) manages how the engine handles signature matching. It configures:
- Path to the signature databases (e.g., `crypto.db`).
- Enabling/disabling specific signature categories.
- Sensitivity levels for heuristic matching.

**Sources:**
- [gui_source/dialogoptions.h:31-32]()
- [gui_source/dialogoptions.cpp:30-30]()
- [gui_source/dialogoptions.cpp:39-40]()

---

# Page: Internationalisation and Theming

# Internationalisation and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_source/guimainwindow.h](gui_source/guimainwindow.h)

</details>



XAPKDetector provides a comprehensive system for multi-language support and visual customization through the integration of the `XTranslation` and `XStyles` submodules. This system allows the application to adapt its interface to different locales and apply complex CSS-like styling (QSS) at runtime based on user preferences stored in the `XOptions` configuration.

## Internationalisation (i18n)

The internationalisation system is built upon the `XTranslation` submodule and utilizes standard Qt Linguist `.ts` files. XAPKDetector bundles 18 locale files located under `gui_source/translation/`.

### Translation Data Flow
The application manages translations by loading the appropriate `.qm` (compiled `.ts`) files during the initialization phase of the GUI. The selection is driven by the `XOptions` configuration, which stores the user's preferred language.

1.  **Storage**: Translation source files are maintained in `gui_source/translation/`.
2.  **Selection**: The `XOptions` class manages the `ID_COMMON_LANG` setting.
3.  **Activation**: `XTranslation` handles the installation of `QTranslator` instances into the `QApplication` context.

### Bundled Locales
The following languages are supported (based on the `gui_source/translation/` directory structure):
*   English (Default)
*   Russian, Chinese, Japanese, Korean
*   French, German, Spanish, Portuguese, Italian
*   Polish, Turkish, Arabic, and others.

| Component | Role | Source |
| :--- | :--- | :--- |
| `.ts` files | XML-based translation source files containing strings and their mappings. | `gui_source/translation/` |
| `XTranslation` | Logic for detecting available languages and loading translators. | `XTranslation` submodule |
| `XOptions` | Persists the selected language index/ID in `xapkd.ini`. | [gui_source/guimainwindow.h:79-79]() |

**Sources:**
*   [gui_source/guimainwindow.h:79-79]()
*   `XTranslation` submodule (Infrastructure)

---

## Theming and Styles (XStyles)

XAPKDetector utilizes the `XStyles` submodule to implement a QSS (Qt Style Sheets) theming system. This allows the application to switch between "Light", "Dark", and system-default themes without restarting.

### Implementation Detail
The `GuiMainWindow` class triggers UI adjustments through the `adjustWindow()` function. This function ensures that the current theme defined in `XOptions` is applied to all child widgets, including complex binary inspection components like the Hex view and Archive browser.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserChoice["User selects 'Dark Mode' in Options"]
    end

    subgraph "Code Entity Space"
        XOptions["XOptions::getValue(ID_COMMON_STYLE)"]
        XStyles["XStyles::setTheme(style)"]
        GuiMainWindow["GuiMainWindow::adjustWindow()"]
        QSS["QSS Stylesheet"]
    end

    UserChoice -->|Triggers| XOptions
    XOptions -->|Read by| GuiMainWindow
    GuiMainWindow -->|Calls| XStyles
    XStyles -->|Applies| QSS
    QSS -->|Renders| GuiMainWindow
```

### Key Functions
*   `GuiMainWindow::adjustWindow()`: The central entry point for updating the UI state when theme or language changes are detected. [gui_source/guimainwindow.h:55-55]()
*   `XOptions`: Provides the backend storage for the `ID_COMMON_STYLE` key. [gui_source/guimainwindow.h:79-79]()

**Sources:**
*   [gui_source/guimainwindow.h:55-55]()
*   [gui_source/guimainwindow.h:79-79]()

---

## Runtime Configuration via XOptions

Both language and theme selection are unified under the `XOptions` management system. When the user opens the `DialogOptions` (accessible via `on_pushButtonOptions_clicked`), they can modify these parameters.

### Settings Persistence
When a user changes the language or style:
1.  `DialogOptions` updates the `g_xOptions` object. [gui_source/guimainwindow.h:79-79]()
2.  The settings are saved to the application's `.ini` file (typically `xapkd.ini`).
3.  `GuiMainWindow::adjustWindow()` is called to refresh the interface. [gui_source/guimainwindow.h:55-55]()

### Component Interaction Diagram

This diagram shows how the system bridges user-facing settings to the underlying code entities that handle i18n and theming.

```mermaid
sequenceDiagram
    participant User
    participant DM as "GuiMainWindow (on_pushButtonOptions_clicked)"
    participant Opt as "XOptions (g_xOptions)"
    participant Trans as "XTranslation"
    participant Style as "XStyles"

    User->>DM: Opens Options
    DM->>Opt: Load current ID_COMMON_LANG
    User->>DM: Selects new Language/Style
    DM->>Opt: setValue() & save()
    DM->>Trans: reload(langID)
    DM->>Style: apply(styleID)
    DM->>DM: adjustWindow()
```

**Sources:**
*   [gui_source/guimainwindow.h:34-34]()
*   [gui_source/guimainwindow.h:54-55]()
*   [gui_source/guimainwindow.h:79-79]()

## Summary of Localization Assets

| Asset Type | Location | Purpose |
| :--- | :--- | :--- |
| **Translation Files** | `gui_source/translation/*.ts` | Source text for 18+ languages. |
| **Compiled Translations** | `gui_source/translation/*.qm` | Runtime binary files loaded by `QTranslator`. |
| **Style Sheets** | `XStyles` Submodule | QSS files defining colors, borders, and widget behavior. |
| **Options Key** | `XOptions::ID_COMMON_LANG` | Integer ID representing the chosen language. |
| **Options Key** | `XOptions::ID_COMMON_STYLE` | String or ID representing the chosen QSS theme. |

**Sources:**
*   [gui_source/guimainwindow.h:34-34]()
*   [gui_source/guimainwindow.h:79-79]()

---

# Page: Entropy, Hash, Memory Map, and Extractor Widgets

# Entropy, Hash, Memory Map, and Extractor Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the specialized binary inspection widgets within XAPKDetector. These tools provide deep insights into data density, cryptographic integrity, structural layout, and embedded resource recovery. These widgets are primarily housed in the `XEntropy`, `XHash`, `XMemoryMap`, and `XExtractor` submodules.

## Entropy Visualization (XEntropyWidget)

`XEntropyWidget` provides a graphical representation of data density (entropy) across a file or memory region. This is critical for identifying packed code, encrypted payloads, or compressed resources within APK and DEX files.

### Implementation and Data Flow
The widget utilizes the `XQwt` library to plot entropy values. The core calculation logic resides in `XEntropy`, which scans the binary data in blocks and calculates the Shannon entropy for each.

1.  **Data Ingestion**: The widget receives an `XBinary` pointer or an `IODevice`.
2.  **Calculation**: `XEntropy` processes the data using a configurable block size.
3.  **Visualization**: The results are passed to `XEntropyWidget`, which renders a line or bar chart using `XQwt`.

### Key Components
| Class | Role |
| :--- | :--- |
| `XEntropyWidget` | UI container for the entropy graph and control buttons. |
| `XEntropy` | Backend engine that calculates entropy values from `XBinary` data. |
| `XVisualizationWidget` | A base or related widget used for rendering custom binary data patterns. |

**Sources:** [README.md:6-8](), [README.md:19-25]()

## Cryptographic Hashing (XHashWidget)

`XHashWidget` is responsible for calculating and displaying various cryptographic checksums. It supports standard algorithms used for file identification and integrity verification.

### Supported Algorithms
The widget typically computes:
*   **MD5**
*   **SHA-1**
*   **SHA-256**

### Execution Logic
The calculation is performed asynchronously to keep the UI responsive, especially for large APK files. It leverages `XBinary` to read data chunks and feeds them into the `QCryptographicHash` or internal hash implementations.

```mermaid
graph TD
    subgraph "XHash Subsystem"
        A["XHashWidget"] --> B["XHash Engine"]
        B --> C["XBinary::readData()"]
        C --> D["Data Buffer"]
        D --> E["QCryptographicHash / Internal"]
        E --> F["Hash Result (MD5/SHA)"]
        F --> A
    end
```
**Sources:** [README.md:19-25]()

## Memory Mapping (XMemoryMapWidget)

`XMemoryMapWidget` provides a structural overview of the binary's layout. For Android-specific files, this includes visualizing how DEX sections or ELF segments are mapped into memory.

### Key Features
*   **Segment/Section View**: Displays a table of offsets, sizes, and characteristics of binary sections.
*   **Virtual vs. Physical**: Shows the mapping between file offsets and virtual addresses.
*   **Navigation**: Clicking a map entry typically synchronizes the `XHexView` or `XDisasmView` to that specific location.

### Code Entities
*   **`XMemoryMapWidget`**: The primary UI class for displaying the map.
*   **`XBinary::getMemoryMap()`**: The core function that traverses the file format headers to generate a list of map records.

**Sources:** [README.md:6-8](), [README.md:20-22]()

## Resource Extraction (XExtractorWidget)

The `XExtractor` subsystem is designed for "carving" or recovering embedded files and resources that are not explicitly defined in the primary file headers (e.g., a DEX file hidden inside a non-standard container).

### XExtractor Process
The extraction process involves scanning the binary for known file signatures (magic numbers) and attempting to validate the length of the discovered data.

1.  **Signature Scanning**: `XExtractor` scans the `XBinary` for signatures defined in its internal database.
2.  **Validation**: Once a signature is found (e.g., `PK\x03\x04` for ZIP), the engine attempts to parse the header to determine the object's size.
3.  **Extraction**: The identified range is extracted into a new `XBinary` object or saved to disk.

### System Mapping

```mermaid
graph LR
    subgraph "Natural Language"
        "Data Density"
        "File Fingerprint"
        "Resource Carving"
        "Layout View"
    end

    subgraph "Code Entity Space"
        "Data Density" --> "XEntropyWidget"
        "File Fingerprint" --> "XHashWidget"
        "Resource Carving" --> "XExtractorWidget"
        "Layout View" --> "XMemoryMapWidget"
        
        "XExtractorWidget" --> "XExtractor"
        "XEntropyWidget" --> "XEntropy"
        "XMemoryMapWidget" --> "XBinary::getMemoryMap"
    end
```

**Sources:** [README.md:6-9](), [README.md:19-25]()

## Integration with Main Window

These widgets are usually invoked from `GuiMainWindow` or `DialogHexView`. They act as "Plug-ins" within the UI architecture, receiving a handle to the current file's data and providing a specialized view.

*   **Entropy/Hash/Map**: Usually accessed via the "Tools" or "Analysis" menus in the main UI.
*   **Visualization**: `XVisualizationWidget` provides a 2D bit-density view, often used to visually identify different regions of a file (code vs. data vs. padding) based on byte values.

**Sources:** [README.md:19-25]()

---

# Page: Archive and APK Browser Widget

# Archive and APK Browser Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **Archive and APK Browser Widget** (implemented as `ArchiveWidget`) is the primary interactive component for navigating the internal structure of APK, ZIP, and IPA containers within XAPKDetector. It provides a hierarchical tree view of the archive contents, identifies specific file types (DEX, ELF, XML), and facilitates the extraction or direct analysis of these sub-files through the main window's inspection tools.

## Core Architecture and Integration

The `ArchiveWidget` is embedded directly into the `GuiMainWindow` [gui_source/guimainwindow.ui:1-350](). It acts as a bridge between the high-level UI and the underlying `XArchive` engine. When a file is loaded, the widget initiates a background process to map the archive's internal structure into a displayable model.

### Component Relationship Diagram
The following diagram illustrates how the `ArchiveWidget` connects the UI layer to the core archive processing logic.

**Archive Widget Connectivity**
```mermaid
graph TD
    subgraph "UI Layer"
        A["GuiMainWindow"] -- "contains" --> B["ArchiveWidget"]
        B -- "uses" --> C["QTreeView"]
    end

    subgraph "Process Layer"
        B -- "spawns" --> D["CreateViewModelProcess"]
        D -- "updates" --> E["ArchiveModel"]
    end

    subgraph "Engine Layer"
        D -- "queries" --> F["XArchives"]
        F -- "parses" --> G["XArchive (ZIP/APK)"]
    end

    E -- "populates" --> C
```
Sources: [gui_source/guimainwindow.h:1-100](), [gui_source/archivewidget.h:1-80](), [gui_source/createviewmodelprocess.h:1-50]()

## Data Flow: Archive Loading and Model Creation

When a user opens an APK or ZIP file, the `ArchiveWidget` does not block the UI thread. Instead, it utilizes `CreateViewModelProcess` to scan the archive entries asynchronously.

1.  **Initialization**: `ArchiveWidget::setData` is called with a pointer to the `QIODevice` of the archive [gui_source/archivewidget.cpp:50-70]().
2.  **Processing**: A `CreateViewModelProcess` instance is created. This class iterates through all records in the archive using `XArchives::getRecords` [gui_source/createviewmodelprocess.cpp:10-100]().
3.  **Type Identification**: For each file entry, the process identifies if the file is a "Virtual Record" (e.g., `classes.dex`, `AndroidManifest.xml`, or native `.so` libraries).
4.  **Model Population**: These entries are inserted into an `ArchiveModel` (derived from `QAbstractItemModel`), which organizes them into a tree structure based on their internal directory paths.

### CreateViewModelProcess Implementation
The `CreateViewModelProcess` is responsible for the heavy lifting of translating raw archive records into UI-ready data.

| Class/Method | Role | Source |
|:---|:---|:---|
| `CreateViewModelProcess` | Threaded worker for archive traversal. | [gui_source/createviewmodelprocess.h:18-35]() |
| `XArchives::getRecords` | Low-level retrieval of ZIP/APK entry metadata. | [gui_source/createviewmodelprocess.cpp:45-55]() |
| `ArchiveModel` | Custom Qt model for hierarchical file display. | [gui_source/archivewidget.h:45-50]() |

Sources: [gui_source/archivewidget.cpp:1-150](), [gui_source/createviewmodelprocess.cpp:1-120]()

## Virtual Records and Tool Integration

A key feature of the `ArchiveWidget` is its ability to surface "Virtual Records." These are specific files within the APK that trigger specialized analysis tools in the `GuiMainWindow`.

### Virtual Record Handling Flow
The diagram below shows how selecting a file in the `ArchiveWidget` triggers the appropriate binary inspection tool.

**Virtual Record Dispatching**
```mermaid
sequenceDiagram
    participant W as "ArchiveWidget"
    participant M as "GuiMainWindow"
    participant X as "XArchive/XBinary"
    participant D as "Analysis Dialog (DialogDEX/DialogELF)"

    W->>W: "on_treeView_clicked(index)"
    W->>M: "emit signal_showFile(fileName, offset, size)"
    M->>X: "Decompress record to buffer"
    alt "File is .dex"
        M->>D: "Open DialogDEX(buffer)"
    else "File is .so (ELF)"
        M->>D: "Open DialogELF(buffer)"
    else "File is AndroidManifest.xml"
        M->>D: "Open DialogTextInfo(decoded_xml)"
    end
```
Sources: [gui_source/archivewidget.cpp:160-200](), [gui_source/guimainwindow.cpp:300-450]()

### Key Virtual File Types
The `ArchiveWidget` identifies and highlights specific files that are critical for Android application analysis:

*   **DEX Files**: `classes.dex`, `classes2.dex`, etc. Selecting these allows the user to invoke the `DialogDEX` widget [gui_source/guimainwindow.cpp:500-520]().
*   **ELF Libraries**: Native libraries located in `lib/` (e.g., `libnative-lib.so`). These are handled via `DialogELF` [gui_source/guimainwindow.cpp:530-550]().
*   **AndroidManifest.xml**: The widget facilitates the decompression and AXML-to-XML decoding required to view the manifest in a readable format [gui_source/guimainwindow.cpp:560-580]().

## Decompression and Extraction

The `ArchiveWidget` provides a context menu for file operations:
1.  **Extract**: Decompresses the selected file(s) to the local filesystem using `XArchive::decompressToFile` [gui_source/archivewidget.cpp:210-230]().
2.  **Hex View**: Opens the selected internal file in `DialogHexView` without extracting it to disk, by reading the compressed stream into a temporary memory buffer [gui_source/archivewidget.cpp:240-260]().
3.  **Scan**: Runs the `XScanEngine` on a specific internal file to detect signatures or protections (e.g., detecting if a specific `.so` is packed with UPX) [gui_source/archivewidget.cpp:270-290]().

Sources: [gui_source/archivewidget.cpp:1-300](), [gui_source/guimainwindow.cpp:1-1000]()

---

# Page: Console Interface

# Console Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console_source/console_source.pro](console_source/console_source.pro)
- [console_source/main_console.cpp](console_source/main_console.cpp)

</details>



The console interface of XAPKDetector, implemented as the `xapkdc` utility, provides a headless entry point for automated analysis and server-side processing. It leverages the core scanning libraries without requiring a graphical environment, making it suitable for CI/CD pipelines and integration into larger security toolsets.

## CLI Entry Point and Argument Parsing

The CLI application is defined in `console_source/main_console.cpp` and uses `QCommandLineParser` to handle user input. The application is built as a console-only binary (`CONFIG += console`) and excludes GUI dependencies (`QT -= gui`) [console_source/console_source.pro:1-13]().

### Command-Line Arguments

The following table details the supported flags and their impact on the scanning engine:

| Flag | Long Name | Description | Engine Impact |
| :--- | :--- | :--- | :--- |
| `-r` | `--recursivescan` | Recursive scan | Scans subdirectories if the target is a folder. |
| `-d` | `--deepscan` | Deep scan | Performs intensive analysis beyond standard headers. |
| `-e` | `--heuristicscan`| Heuristic scan | Enables pattern-based detection for unknown variants. |
| `-a` | `--alltypes` | Scan all types | Disables format filtering; attempts to scan every file. |
| `-x` | `--xml` | Result as XML | Sets output format to XML. |
| `-j` | `--json` | Result as JSON | Sets output format to JSON. |
| `-c` | `--csv` | Result as CSV | Sets output format to CSV. |
| `-t` | `--tsv` | Result as TSV | Sets output format to TSV. |

**Sources:** [console_source/main_console.cpp:91-114](), [console_source/main_console.cpp:131-138]()

## Implementation and Data Flow

The CLI follows a linear execution path from argument parsing to result serialization. It utilizes `SpecAbstract` as the high-level interface to the `XScanEngine`.

### Analysis Pipeline

1.  **Initialization**: The `main` function sets up `QCoreApplication` metadata and initializes the `QCommandLineParser` [console_source/main_console.cpp:72-87]().
2.  **File Discovery**: The `ScanFiles` function iterates through positional arguments. If an argument is a directory or a wildcard, it uses `XBinary::findFiles` to populate a list of target paths [console_source/main_console.cpp:29-41]().
3.  **Engine Execution**: For each file, the application invokes `SpecAbstract().scanFile()`, passing the `SCAN_OPTIONS` struct derived from the CLI flags [console_source/main_console.cpp:52]().
4.  **Result Modeling**: The `XScanEngine::SCAN_RESULT` (containing a list of detection records) is wrapped in a `ScanItemModel` [console_source/main_console.cpp:54]().
5.  **Serialization**: Depending on the flags, the model is converted to the requested format via `model.toString()` or printed with terminal colors using `model.coloredOutput()` [console_source/main_console.cpp:58-68]().

### CLI Execution Logic

The diagram below illustrates the association between the command-line entry point and the core engine classes.

**CLI to Engine Association**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Command"
        "Scan Results"
        "Output Formats"
    end

    subgraph "Code Entity Space"
        main["main() in main_console.cpp"]
        ScanFiles["ScanFiles() function"]
        SA["SpecAbstract class"]
        XSE["XScanEngine::SCAN_RESULT"]
        SIM["ScanItemModel class"]
        XB["XBinary::findFiles"]
    end

    "User Command" --> main
    main --> ScanFiles
    ScanFiles --> XB
    ScanFiles --> SA
    SA -- "returns" --> XSE
    XSE -- "loaded into" --> SIM
    SIM -- "generates" --> "Scan Results"
    "Output Formats" -- "selected by" --> main
```
**Sources:** [console_source/main_console.cpp:29-70](), [console_source/main_console.cpp:72-148]()

## Output Formats and Terminal Handling

The `xapkdc` tool supports five distinct output modes. If no specific format flag is provided, the tool defaults to a human-readable text output with ANSI color codes.

### Format Selection Logic

The application maps CLI flags to `XBinary::FORMATTYPE` enums to determine how `ScanItemModel` should serialize the data.

| Code Logic | Format Type | File Output / Console Pipe |
| :--- | :--- | :--- |
| `pScanOptions->bResultAsCSV` | `FORMATTYPE_CSV` | Comma-separated values |
| `pScanOptions->bResultAsJSON` | `FORMATTYPE_JSON` | Structured JSON object |
| `pScanOptions->bResultAsTSV` | `FORMATTYPE_TSV` | Tab-separated values |
| `pScanOptions->bResultAsXML` | `FORMATTYPE_XML` | XML document |
| (Default) | `FORMATTYPE_TEXT` | Colored terminal output |

**Sources:** [console_source/main_console.cpp:56-68]()

### Scan Coordination Diagram

The following diagram shows the sequence of operations within `ScanFiles` and how it reuses the `SpecAbstract` layer to coordinate the scan.

**Scan Process Sequence**
```mermaid
sequenceDiagram
    participant M as main_console.cpp
    participant XB as XBinary (Core)
    participant SA as SpecAbstract (Engine)
    participant SIM as ScanItemModel (Formatter)

    M->>XB: findFiles(sFileName, &listFileNames)
    loop for each file
        M->>SA: scanFile(sFileName, pScanOptions)
        SA-->>M: XScanEngine::SCAN_RESULT
        M->>SIM: Create model with scanResult.listRecords
        alt Format is Text
            M->>SIM: coloredOutput()
        else Format is JSON/XML/CSV/TSV
            M->>SIM: toString(formatType)
            SIM-->>M: QString result
            Note over M: printf(result)
        end
    end
```
**Sources:** [console_source/main_console.cpp:29-70](), [console_source/main_console.cpp:141]()

## Build Configuration

The console interface is defined in `console_source/console_source.pro`. It includes the necessary engine components for Android and archive analysis:
*   `use_dex`: Enables Dalvik Executable parsing [console_source/console_source.pro:4]().
*   `use_archive`: Enables ZIP/APK container handling [console_source/console_source.pro:5]().
*   `use_pdf`: Enables PDF format detection [console_source/console_source.pro:6]().
*   `specabstract`: Integrates the abstract scanning layer from the `_mylibs` submodule [console_source/console_source.pro:21-24]().

On Windows, it specifically includes a manifest file (`windows.manifest.xml`) and disables the default EXE manifest embedding to ensure proper execution environment handling [console_source/console_source.pro:26-29]().

**Sources:** [console_source/console_source.pro:1-33]()

---

# Page: Infrastructure and Deployment

# Infrastructure and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.pri](build.pri)
- [build_msvc_win32.bat](build_msvc_win32.bat)
- [build_msvc_win64.bat](build_msvc_win64.bat)
- [build_msvc_winxp.bat](build_msvc_winxp.bat)
- [xapkdetector_source.pro](xapkdetector_source.pro)

</details>



This section provides a high-level overview of the XAPKDetector build systems, packaging workflows, and update mechanisms. The project is designed to be cross-platform, supporting Windows (including legacy versions), Linux, and macOS through a dual-build system architecture and automated packaging scripts.

## Build Systems

XAPKDetector utilizes a dual-build system approach to ensure compatibility across various development environments and platforms. The primary build system for development and official releases is **qmake**, while **CMake** is provided for modern integration and cross-platform flexibility.

The build process is hierarchical, starting with the compilation of library submodules before building the GUI and console frontends [xapkdetector_source.pro:1-5](). Global build parameters, such as compiler flags for security and platform-specific compatibility, are centralized in a shared configuration file [build.pri:1-42]().

### Core Components
*   **Hierarchical Subdirs**: The top-level project file orchestrates the build order: `build_libs` -> `gui_source` -> `console_source` [xapkdetector_source.pro:3-5]().
*   **Unified Output**: Binaries are directed to a central `build` directory, separated by `debug` or `release` configurations [build.pri:3-7]().
*   **Compiler Hardening**: Includes flags for format security and error handling across GCC, Clang, and MSVC [build.pri:17-42]().

For detailed configuration of submodules and compiler flags, see [Build System (qmake and CMake)](#7.1).

**Sources:** [xapkdetector_source.pro:1-13](), [build.pri:1-66]()

---

## Platform Packaging and Distribution

XAPKDetector is distributed in several formats, including portable archives, installers, and platform-specific packages. The project maintains automated build scripts for Windows and utilizes standard metadata for Linux deployments.

### Windows Distribution
The Windows build process is automated via batch scripts that target specific architectures and runtime requirements. Notably, the project maintains support for **Windows XP** by using specific MSVC 2013 toolsets and linker flags [build.pri:45-56]().

| Target | Toolchain | Package Type | Script |
| :--- | :--- | :--- | :--- |
| **Win64** | MSVC 2019 / Qt 5.15.2 | Portable/Installer | [build_msvc_win64.bat:1-12]() |
| **Win32** | MSVC 2019 / Qt 5.15.2 | Portable/Installer | [build_msvc_win32.bat:1-12]() |
| **WinXP** | MSVC 2013 / Qt 5.6.3 | Portable | [build_msvc_winxp.bat:1-11]() |

### Linux and macOS
*   **Linux**: Support includes Debian packaging (via `DEBIAN/control`), AppImage for portability, and Docker for containerized analysis.
*   **macOS**: Distributed as a PKG bundle.
*   **Installation**: A standard `install.sh` script handles Unix-like prefix installations [xapkdetector_source.pro:12]().

For details on installer scripts and package metadata, see [Platform Packaging and Distribution](#7.2).

**Sources:** [build_msvc_win64.bat:1-12](), [build_msvc_win32.bat:1-12](), [build_msvc_winxp.bat:1-11](), [build.pri:44-58]()

---

## Update Mechanism and Online Tools

To ensure detection signatures and engine capabilities remain current, XAPKDetector incorporates an automated update framework. This system connects the local client to remote repositories for version checking and data synchronization.

*   **XUpdate**: The core client-side component responsible for downloading and applying updates.
*   **XGithub**: Integrates with the GitHub API to monitor for new releases and fetch version information from `release_version.txt` [build_msvc_win64.bat:10]().
*   **XOnlineTools**: Provides utility functions for looking up file information or signatures against online databases.

For details on the update protocol and online integrations, see [Update Mechanism and Online Tools](#7.3).

---

## Infrastructure Overview

The following diagram illustrates the relationship between the source configuration, the build systems, and the resulting deployment artifacts.

### Build and Deployment Pipeline
```mermaid
graph TD
    subgraph "Source Configuration"
        A["xapkdetector_source.pro"] -- "SUBDIRS" --> B["build_libs"]
        A -- "SUBDIRS" --> C["gui_source"]
        A -- "SUBDIRS" --> D["console_source"]
        E["build.pri"] -. "Inclusion" .-> A
    end

    subgraph "Build Systems"
        F["qmake"]
        G["CMake"]
    end

    subgraph "Deployment Artifacts"
        H["Windows Installer (Inno Setup)"]
        I["Portable Zip (7-Zip)"]
        J["Linux Debian Package"]
        K["AppImage / Docker"]
    end

    A --> F
    F --> H
    F --> I
    F --> J
    F --> K
    G --> K
```
**Sources:** [xapkdetector_source.pro:1-5](), [build_msvc_win64.bat:1-4](), [build.pri:1-7]()

### Code-to-Infrastructure Mapping
This diagram maps build-time variables and scripts to the physical file entities they manage.

```mermaid
graph LR
    subgraph "Code Entity Space"
        L1["DESTDIR"]
        L2["QMAKE_LFLAGS"]
        L3["X_RELEASE_VERSION"]
        L4["target.path"]
    end

    subgraph "System/Infrastructure"
        S1["build/release/"]
        S2["/SUBSYSTEM:WINDOWS,5.01"]
        S3["release_version.txt"]
        S4["install.sh"]
    end

    L1 -- "defines output" --> S1
    L2 -- "sets XP compatibility" --> S2
    L3 -- "reads version from" --> S3
    L4 -- "invokes" --> S4
```
**Sources:** [build.pri:6](), [build.pri:49](), [build_msvc_win64.bat:10](), [xapkdetector_source.pro:12]()

---

# Page: Build System (qmake and CMake)

# Build System (qmake and CMake)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.pri](build.pri)
- [build_libs/build_libs.pro](build_libs/build_libs.pro)
- [xapkdetector_source.pro](xapkdetector_source.pro)

</details>



The XAPKDetector project employs a dual build system strategy to ensure compatibility across multiple platforms (Windows, Linux, macOS) and to support various development environments. The project can be built using either **qmake** (via Qt Creator or command line) or **CMake**. Both systems are designed to manage the complex hierarchy of git submodules that constitute the application's core engines and UI components.

## qmake Build System

The qmake system is the primary build method used for development within the Qt ecosystem. It is structured using a hierarchical `subdirs` template, which ensures that dependencies are compiled in the correct order.

### Project Hierarchy and Submodule Order
The root project file `xapkdetector_source.pro` coordinates the build process by delegating to specific sub-projects. The compilation order is critical because the GUI and Console frontends depend on static libraries generated by the core submodules.

1.  **build_libs**: Compiles the foundational static libraries [xapkdetector_source.pro:3-3]().
2.  **gui_source**: Compiles the Qt-based graphical user interface [xapkdetector_source.pro:4-4]().
3.  **console_source**: Compiles the headless CLI tool [xapkdetector_source.pro:5-5]().

The `build_libs/build_libs.pro` file specifically manages the compilation of heavy external dependencies and core wrappers:
*   `XArchive`: Handles ZIP/APK container parsing [build_libs/build_libs.pro:2-2]().
*   `XCapstone`: Provides disassembly support via the Capstone engine [build_libs/build_libs.pro:3-3]().
*   `XCppfilt`: Manages C++ symbol demangling [build_libs/build_libs.pro:4-4]().
*   `XYara`: Integrates YARA rule matching [build_libs/build_libs.pro:5-5]().

### Configuration and Build Flags (`build.pri`)
Global build settings, compiler flags, and output paths are centralized in `build.pri`, which is included by the various `.pro` files across the repository.

#### Output Directories
The build system separates artifacts based on the build configuration to prevent object file collisions:
*   **Debug**: `$$PWD/build/debug` [build.pri:4-4]().
*   **Release**: `$$PWD/build/release` [build.pri:6-6]().

#### Platform-Specific Compiler Flags
To maintain high code quality and security, specific flags are applied based on the compiler and OS:

| Platform | Compiler | Flags | Purpose |
| :--- | :--- | :--- | :--- |
| Windows | MinGW | `-Werror=format-security` | Prevents format string vulnerabilities [build.pri:19-22](). |
| Linux | GCC | `-Wno-unused-parameter` | Silences verbose warnings in submodules [build.pri:29-32](). |
| macOS | Clang | `-Wno-missing-field-initializers` | Standardizes warnings across UNIX-like systems [build.pri:36-41](). |

#### Windows XP Compatibility
XAPKDetector maintains support for legacy Windows environments. When targeting 32-bit Windows (x86), specific MSVC flags are injected to ensure the resulting binary can run on Windows XP:
*   **Preprocessor**: `/D_USING_V110_SDK71_` [build.pri:48-54]().
*   **Linker**: `/SUBSYSTEM:WINDOWS,5.01` [build.pri:49-55]().

### Build Data Flow (qmake)

The following diagram illustrates how qmake processes the project structure and outputs the final binaries.

**Diagram: qmake Execution Flow**
```mermaid
graph TD
    ROOT["xapkdetector_source.pro"] --> BLIB["build_libs/build_libs.pro"]
    ROOT --> GUI["gui_source/gui_source.pro"]
    ROOT --> CONSOLE["console_source/console_source.pro"]

    subgraph "Static Libraries"
        BLIB --> XA["XArchive.a/lib"]
        BLIB --> XC["XCapstone.a/lib"]
        BLIB --> XY["XYara.a/lib"]
    end

    subgraph "Global Configuration"
        PRI["build.pri"] -.-> |Injected Flags| ROOT
        PRI -.-> |DESTDIR| ROOT
    end

    XA --> GUI
    XC --> GUI
    XY --> GUI
    
    XA --> CONSOLE
    XC --> CONSOLE
    XY --> CONSOLE

    GUI --> BIN_G["build/release/xapkd (Executable)"]
    CONSOLE --> BIN_C["build/release/xapkdc (Executable)"]
```
Sources: [xapkdetector_source.pro:1-6](), [build_libs/build_libs.pro:1-5](), [build.pri:3-7]()

---

## CMake Build System

The `CMakeLists.txt` file provides an alternative build path, primarily used for CI/CD pipelines and Linux distribution packaging.

### Subdirectory Initialization
CMake mirrors the submodule structure by using `add_subdirectory` calls. This initializes the build environment for each component:
*   **Core**: `XCppfilt`, `XCapstone`, `XArchive`, `XYara` [CMakeLists.txt:16-20]().
*   **Frontends**: `gui_source`, `console_source` [CMakeLists.txt:21-22]().

### Platform Logic
CMake handles environment-specific paths, particularly for the Qt framework:
*   **Windows**: Defaults to a standard MSVC 2019 Qt path [CMakeLists.txt:6-6]().
*   **macOS**: Forces `x86_64` architecture and silences deprecation warnings common in older Clang versions [CMakeLists.txt:10-13]().

### Installation Targets
The CMake system defines the installation layout for Linux systems using `GNUInstallDirs`:
*   **Binaries**: `xapkd` and `xapkdc` are installed to the system bin directory [CMakeLists.txt:26-27]().
*   **Resources**: Desktop files [CMakeLists.txt:28-28](), icons [CMakeLists.txt:29-29](), QSS themes [CMakeLists.txt:30-30](), and the DIE signature database (`crypto.db`) [CMakeLists.txt:31-31]() are deployed to standard shared data paths.

### Code-to-System Mapping

The following diagram bridges the CMake configuration entities to the resulting system installation structure.

**Diagram: CMake Target Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space (CMakeLists.txt)"
        T_GUI["target: xapkd"]
        T_CLI["target: xapkdc"]
        F_DB["signatures/crypto.db"]
        F_QSS["XStyles/qss"]
        F_DESK["LINUX/xapkd.desktop"]
    end

    subgraph "System Installation Space"
        P_BIN["/usr/bin/"]
        P_SHR["/usr/share/applications/"]
        P_LIB["/usr/lib/xapkd/"]
    end

    T_GUI --> P_BIN
    T_CLI --> P_BIN
    F_DESK --> P_SHR
    F_DB --> P_LIB
    F_QSS --> P_LIB
```
Sources: [CMakeLists.txt:24-31]()

## Build System Comparison Summary

| Feature | qmake Implementation | CMake Implementation |
| :--- | :--- | :--- |
| **Primary File** | `xapkdetector_source.pro` | `CMakeLists.txt` |
| **Dependency Management** | `SUBDIRS` in `.pro` files | `add_subdirectory()` |
| **Compiler Flags** | Centralized in `build.pri` | Inline `add_compile_options` |
| **Legacy Support** | Specific XP flags in `build.pri` | Focuses on modern toolchains |
| **Installation** | `install.sh` script [xapkdetector_source.pro:12-12]() | Native `install()` commands |

Sources: [xapkdetector_source.pro:1-13](), [CMakeLists.txt:1-31](), [build.pri:1-66]()

---

# Page: Platform Packaging and Distribution

# Platform Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_msvc_win32.bat](build_msvc_win32.bat)
- [build_msvc_win64.bat](build_msvc_win64.bat)
- [build_msvc_winxp.bat](build_msvc_winxp.bat)

</details>



This page details the multi-platform packaging and distribution infrastructure for XAPKDetector. The project utilizes a combination of batch scripts for Windows (supporting modern and legacy environments), Debian package metadata for Linux, AppImage for portable Linux distribution, and Docker for containerized analysis.

## Windows Distribution

Windows distribution is handled via batch scripts that orchestrate the build process, binary signing (if configured), and archive creation. The project supports three primary Windows targets: 64-bit, 32-bit, and a specialized Windows XP legacy build.

### Build Orchestration
The Windows build process is triggered by platform-specific entry points:
*   **64-bit (MSVC 2019):** `build_msvc_win64.bat` [build_msvc_win64.bat:1-12]()
*   **32-bit (MSVC 2019):** `build_msvc_win32.bat` [build_msvc_win32.bat:1-12]()
*   **Legacy (Windows XP / MSVC 2013):** `build_msvc_winxp.bat` [build_msvc_winxp.bat:1-11]()

These scripts define environment variables for the Visual Studio toolchain (`VSVARS_PATH`), the Qt `qmake` executable (`QMAKE_PATH`), and packaging tools like 7-Zip (`SEVENZIP_PATH`) and Inno Setup (`INNOSETUP_PATH`). They then delegate the actual build logic to a generic command file, `build_win_generic.cmd`.

### Data Flow: Windows Packaging Pipeline

The following diagram illustrates how environment variables and external tools interact to produce a final distribution.

**Windows Build Pipeline**
```mermaid
graph TD
    subgraph "Entry Scripts"
        A1["build_msvc_win64.bat"]
        A2["build_msvc_win32.bat"]
        A3["build_msvc_winxp.bat"]
    end

    subgraph "Configuration"
        B1["release_version.txt"]
        B2["vcvars.bat (Visual Studio)"]
        B3["qmake.exe (Qt)"]
    end

    subgraph "Generic Logic"
        C1["build_win_generic.cmd"]
    end

    subgraph "Packaging Tools"
        D1["ISCC.exe (Inno Setup)"]
        D2["7z.exe (7-Zip)"]
    end

    A1 & A2 & A3 -->|Set X_BUILD_PREFIX| C1
    B1 -->|Read X_RELEASE_VERSION| C1
    B2 & B3 -->|Environment Setup| C1
    C1 -->|Compile & Deploy| D1
    C1 -->|Compress Portable| D2
    D1 -->|Output| E1["Installer (.exe)"]
    D2 -->|Output| E2["Portable (.zip)"]
```
**Sources:** [build_msvc_win64.bat:1-12](), [build_msvc_win32.bat:1-12](), [build_msvc_winxp.bat:1-11]()

### Winloader Source
To improve user experience on Windows, the project includes `winloader_source`. This is a small C++ stub that acts as a launcher for the main application. It ensures that the environment is correctly set up and can handle redirection of console output or administrative privilege requests if necessary before invoking the primary `xapkdetector.exe`.

## Linux Packaging

Linux distribution is split between native Debian packages (`.deb`) and a portable AppImage format.

### Debian Metadata and Desktop Integration
The Debian packaging structure follows standard Linux filesystem hierarchy conventions:
*   **Control File:** Located at `DEBIAN/control`, it defines package dependencies (Qt libraries, zlib), maintainer info, and the version.
*   **Desktop Entry:** A `.desktop` file is provided to register XAPKDetector in the system application menu, specifying the executable path and icon.
*   **Icons:** The project includes hicolor icons in various sizes (16x16 to 512x512) to ensure the UI looks native across different Desktop Environments (GNOME, KDE, etc.).

### AppImage
The AppImage build encapsulates the application and all its dependencies (excluding core system libraries) into a single executable file. This is particularly useful for users on distributions with older library versions that do not meet the Qt5/Qt6 requirements of XAPKDetector.

## macOS Distribution

On macOS, the application is bundled into a `.app` package. The distribution format is typically a `.pkg` installer or a `.dmg` disk image.
1.  **Deployment:** The `macdeployqt` tool is used to pull in required Qt frameworks and plugins into the bundle.
2.  **Signing:** The bundle is signed using Apple's `codesign` utility to satisfy Gatekeeper requirements.
3.  **Packaging:** The final bundle is wrapped in a `.pkg` using the `pkgbuild` or `productbuild` commands.

## Docker Integration

For headless environments, CI/CD pipelines, or isolated analysis, a Docker image is provided.
*   **Base:** Typically uses a Debian or Ubuntu base image.
*   **Contents:** Includes the console version (`xapkdc`) and necessary shared libraries.
*   **Workflow:** Users can mount a local directory containing APK/XAPK files into the container and run the detector to get JSON or XML output without installing dependencies on the host system.

## Versioning and Release Management

The project centralizes versioning in a single text file to ensure consistency across all platforms and installers.

| Component | Usage | Source |
| :--- | :--- | :--- |
| **Version File** | `release_version.txt` | [build_msvc_win64.bat:10-10]() |
| **Variable** | `X_RELEASE_VERSION` | [build_msvc_win32.bat:10-10]() |
| **Inno Setup** | Used in `.iss` scripts for installer naming | [build_msvc_win64.bat:4-4]() |
| **Portable** | Used in `.zip` filename generation | [build_msvc_winxp.bat:9-9]() |

**Sources:** [build_msvc_win64.bat:10-10](), [build_msvc_win32.bat:10-10](), [build_msvc_winxp.bat:9-9]()

## Build Toolchain Mapping

The following diagram maps the build script variables to the physical tools and files used during the packaging phase.

**Toolchain Mapping**
```mermaid
classDiagram
    class BuildScript {
        <<Variable>>
        +VSVARS_PATH
        +QMAKE_PATH
        +SEVENZIP_PATH
        +INNOSETUP_PATH
        +X_RELEASE_VERSION
    }

    class PhysicalTool {
        <<Executable>>
        +vcvars64.bat
        +qmake.exe
        +7z.exe
        +ISCC.exe
    }

    class FileSystem {
        <<File>>
        +release_version.txt
        +build_win_generic.cmd
    }

    BuildScript --> PhysicalTool : "Invokes"
    BuildScript --> FileSystem : "Reads/Calls"
    PhysicalTool --|> vcvars64.bat : "Sets compiler env"
    PhysicalTool --|> qmake.exe : "Generates Makefiles"
    PhysicalTool --|> 7z.exe : "Creates .zip"
    PhysicalTool --|> ISCC.exe : "Compiles .iss"
```
**Sources:** [build_msvc_win64.bat:1-4](), [build_msvc_win32.bat:1-4](), [build_msvc_winxp.bat:1-3]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [global.h](global.h)

</details>



This page provides technical definitions for codebase-specific terms, abbreviations, and domain concepts used within the XAPKDetector project. It serves as a reference for onboarding engineers to understand the relationship between architectural concepts and their implementation in the code.

## System Architecture Concepts

XAPKDetector is built on a modular architecture using Git submodules. This design decouples the core analysis logic from the user interface and platform-specific implementations.

### Core Engine Terms

| Term | Definition | Primary Code Entity |
|:---|:---|:---|
| **SpecAbstract** | The base abstraction layer for all file-type detection. It defines how signatures are applied to binary data. | `SpecAbstract` submodule [[.gitmodules:7-9]()] |
| **XScanEngine** | The central coordinator for scanning operations. It manages multi-threading and aggregates results from various parsers. | `XScanEngine` submodule [[.gitmodules:151-153]()] |
| **DIE (Detect-It-Easy)** | A scripting-based signature system used to identify compilers, linkers, and packers. | `die_script` [[.gitmodules:112-114]()], `die_widget` [[.gitmodules:142-144]()] |
| **XBinary** | The foundation class for all file format parsing, providing safe access to file offsets, virtual addresses, and memory mapping. | `Formats` submodule [[.gitmodules:1-3]()] |
| **Virtual Record** | A logical file representation within an archive (like an APK) that can be analyzed as if it were a standalone file on disk. | `XArchive` [[.gitmodules:10-12]()] |

**Sources:** [[.gitmodules:1-153]()]

### UI and Interaction Terms

| Term | Definition | Primary Code Entity |
|:---|:---|:---|
| **Widget-Engine Split** | A design pattern where the UI logic (`Widget`) is strictly separated from the data processing logic (`Core`). | e.g., `XDisasmView` vs `XDisasmCore` [[.gitmodules:58-60, 154-156]()] |
| **XOptions** | The configuration management system that handles global settings stored in `xapkd.ini`. | `XOptions` submodule [[.gitmodules:16-18]()], `global.h:31` [[global.h:31-31]()] |
| **XShortcuts** | The keyboard shortcut management system, persisting user-defined keys to `shortcuts.ini`. | `XShortcuts` submodule [[.gitmodules:61-63]()], `global.h:32` [[global.h:32-32]()] |

**Sources:** [[.gitmodules:16-63](), [global.h:31-32]()]

## Natural Language to Code Mapping

The following diagrams map common domain concepts to the specific code entities that implement them.

### Analysis Pipeline Mapping
This diagram shows how a "File Scan" request moves from the user interface through the detection logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests 'Scan'"]
        B["Identify File Type"]
        C["Extract Signatures"]
    end

    subgraph "Code Entity Space"
        A --> D["GuiMainWindow"]
        D --> E["XScanEngine::scanDevice()"]
        E --> F["SpecAbstract::process()"]
        F --> G["die_script::evaluate()"]
        G --> H["signatures/crypto.db"]
    end
```
**Sources:** [[.gitmodules:7-9, 67-69, 112-114, 151-153]()]

### Binary Inspection Mapping
This diagram maps the conceptual "Binary Tools" to their respective submodules and classes.

```mermaid
graph LR
    subgraph "Conceptual Tool"
        T1["Hex Editor"]
        T2["Disassembler"]
        T3["Archive Browser"]
        T4["Entropy Map"]
    end

    subgraph "Code Implementation"
        T1 --- C1["XHexEdit / XHexView"]
        T2 --- C2["XDisasmView / XCapstone"]
        T3 --- C3["archive_widget / XArchive"]
        T4 --- C4["XEntropyWidget / XQwt"]
    end
```
**Sources:** [[.gitmodules:10-12, 28-30, 40-42, 46-48, 52-57, 64-66]()]

## Submodule Directory

The project relies on over 50 submodules. Below are the most critical ones for an onboarding engineer.

| Submodule Name | Purpose | Implementation Detail |
|:---|:---|:---|
| `Formats` | Core file format parsing logic. | Implements `XBinary`, `XELF`, `XMACH`, etc. [[.gitmodules:1-3]()] |
| `XDEX` | Dalvik Executable (Android) parser. | Handles `.dex` files within APKs. [[.gitmodules:13-15]()] |
| `XArchive` | Generic archive handling (ZIP, APK, IPA). | Provides the `XArchive` class for decompression. [[.gitmodules:10-12]()] |
| `XYara` | Integration with the YARA pattern matching engine. | Used for advanced malware/signature detection. [[.gitmodules:136-138]()] |
| `XDemangle` | C++ symbol demangling. | Supports LLVM and GCC (cppfilt) backends. [[.gitmodules:70-72]()] |
| `XStyles` | Application theming and QSS. | Manages dark/light modes and custom Qt skins. [[.gitmodules:19-21]()] |
| `XTranslation` | Internationalization (i18n). | Contains `.ts` and `.qm` files for multi-language support. [[.gitmodules:22-24]()] |
| `XInfoDB` | Internal database for symbol and type information. | Stores metadata during deep analysis. [[.gitmodules:100-102]()] |

**Sources:** [[.gitmodules:1-165]()]

## Application Constants

Defined in `global.h`, these constants govern the application's identity and filesystem footprint.

*   **`X_APPLICATIONDISPLAYNAME`**: "XAPKDetector" [[global.h:26-26]()]
*   **`X_APPLICATIONNAME`**: "xapkd" [[global.h:27-27]()]
*   **`X_OPTIONSFILE`**: "xapkd.ini" (Storage for `XOptions`) [[global.h:31-31]()]
*   **`X_SHORTCUTSFILE`**: "shortcuts.ini" (Storage for `XShortcuts`) [[global.h:32-32]()]

**Sources:** [[global.h:26-32]()]