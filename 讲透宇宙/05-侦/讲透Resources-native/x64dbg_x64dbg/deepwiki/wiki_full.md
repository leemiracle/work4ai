# Page: x64dbg Overview

# x64dbg Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/sponsors/malcore.png](.github/sponsors/malcore.png)
- [.github/sponsors/telekom.svg](.github/sponsors/telekom.svg)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake.toml](cmake.toml)
- [cmake/VSFlags.cmake](cmake/VSFlags.cmake)
- [src/dbg/_exports.cpp](src/dbg/_exports.cpp)
- [src/dbg/_global.cpp](src/dbg/_global.cpp)
- [src/dbg/_global.h](src/dbg/_global.h)
- [src/dbg/commands/cmd-debug-control.cpp](src/dbg/commands/cmd-debug-control.cpp)
- [src/dbg/commands/cmd-tracing.cpp](src/dbg/commands/cmd-tracing.cpp)
- [src/dbg/debugger.cpp](src/dbg/debugger.cpp)
- [src/dbg/debugger.h](src/dbg/debugger.h)
- [src/dbg/x64dbg.cpp](src/dbg/x64dbg.cpp)
- [src/gui/Src/main.cpp](src/gui/Src/main.cpp)
- [src/gui/Src/main.h](src/gui/Src/main.h)
- [src/headless/signaturecheck.cpp](src/headless/signaturecheck.cpp)
- [src/third_party/CMakeLists.txt](src/third_party/CMakeLists.txt)

</details>



x64dbg is an open-source binary debugger for Windows, specifically designed for malware analysis and reverse engineering of executables where source code is unavailable [README.md:1-9](). It provides a comprehensive feature set including a robust plugin system, a custom expression engine, and advanced visualization tools like control-flow graphs [README.md:9-11]().

Sources: [README.md:1-11]()

## Core Architecture

x64dbg employs a three-layer architecture designed to separate low-level debugging logic from the high-level graphical interface. This separation ensures stability and allows for alternative front-ends, such as the headless mode used for automated scripts [src/headless/signaturecheck.cpp:1-10](). The project targets both `x86` and `x64` architectures, generating specific binaries for each (e.g., `x32dbg.exe` vs `x64dbg.exe`) [cmake.toml:48-49](), [cmake.toml:137-138](), [cmake.toml:186-187]().

### System Component Relationship

The following diagram illustrates how the major subsystems interact through defined boundaries, specifically focusing on the communication between the GUI and the Engine via the Bridge middleware.

**Architecture Component Map**
```mermaid
graph TD
    subgraph "GUI_Layer_Qt"
        GUI["src/gui (x32gui.dll / x64gui.dll)"]
        MainWindow["MainWindow (src/gui/Src/MainWindow.h)"]
        BridgeQt["Bridge (src/gui/Src/Bridge/Bridge.cpp)"]
    end

    subgraph "Middleware"
        BridgeDLL["src/bridge (x32bridge.dll / x64bridge.dll)"]
        B_Init["BridgeInit (src/bridge/bridgemain.cpp)"]
    end

    subgraph "Debugger_Engine_DBG"
        DBG["src/dbg (x32dbg.dll / x64dbg.dll)"]
        Exports["_exports.cpp"]
        TE["TitanEngine (src/dbg/TitanEngine/TitanEngine.h)"]
        Zydis["zydis_wrapper (src/zydis_wrapper)"]
    end

    MainWindow <-->|"Qt Signals/Slots"| BridgeQt
    BridgeQt <-->|"C-API / _dbg_* Exports"| BridgeDLL
    BridgeDLL <-->|"Function Pointers"| DBG
    DBG <-->|"Debug Events"| TE
    DBG -->|"Disassembly"| Zydis
    
    B_Init -->|"Initialize Subsystems"| BridgeDLL
```
Sources: [src/bridge/bridgemain.cpp:167-183](), [src/dbg/_exports.cpp:47-60](), [src/gui/Src/Bridge/Bridge.cpp:200-212](), [src/dbg/TitanEngine/TitanEngine.h:1-6](), [src/gui/Src/main.h:1-21]()

### Key Subsystems

1.  **The GUI (`x64gui.dll` / `x32gui.dll`)**: A Qt-based front-end [cmake.toml:140-147](). The `MainWindow` class serves as the central hub, managing tabs like `CPUWidget`, `MemoryMapView`, and `LogView`. It connects to the engine via signals defined in the `Bridge` class [src/gui/Src/main.h:1-21]().
2.  **The Bridge (`x64bridge.dll` / `x32bridge.dll`)**: A stable C-interface communication layer [cmake.toml:35-37](). It handles initialization via `BridgeInit` [src/bridge/bridgemain.cpp:167]() and provides cross-layer services like settings management through `BridgeSettingGet` [src/bridge/bridgemain.cpp:1-50]() and memory allocation via `BridgeAlloc` [src/bridge/bridgemain.cpp:1-50]() (though `emalloc` is the primary memory allocation function used internally by the DBG layer [src/dbg/_global.cpp:37-67]()).
3.  **The Engine (`x64dbg.dll` / `x32dbg.dll`)**: The core logic of the debugger, implemented in `src/dbg` [cmake.toml:68-70](). It registers a vast array of commands via `registercommands` [src/dbg/x64dbg.cpp:105]() and exposes functionality through `_exports.cpp` [src/dbg/_exports.cpp:7-41]().
4.  **TitanEngine**: The underlying debugging core used for low-level Windows debugging events and execution control [README.md:50](), integrated through `src/dbg/TitanEngine/TitanEngine.h` [src/dbg/TitanEngine/TitanEngine.h:1-6]().

For details, see [Architecture Overview: Bridge, DBG, and GUI](#1.2).

Sources: [src/bridge/bridgemain.cpp:167-202](), [src/bridge/bridgemain.cpp:1-50](), [src/dbg/_exports.cpp:7-41](), [src/dbg/x64dbg.cpp:105](), [README.md:50](), [cmake.toml:35-37](), [cmake.toml:68-70](), [src/gui/Src/main.h:1-21](), [src/dbg/_global.cpp:37-67](), [src/dbg/TitanEngine/TitanEngine.h:1-6]()

## Code-to-Entity Mapping

The following diagram maps conceptual debugger features to their primary implementation files and exported functions within the `src/dbg` and `src/bridge` directories, bridging natural language descriptions to code entities.

**Feature to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Debugger_Core_Logic"
        CMD["Command System (src/dbg/x64dbg.cpp)"]
        MEM["Memory Management (src/dbg/_exports.cpp)"]
        BP["Breakpoint System (src/dbg/breakpoint.h)"]
        DBG_LOOP["Debug Loop (src/dbg/debugger.cpp)"]
    end

    subgraph "Bridge_Exports"
        B_SET["BridgeSettingGet/Set (src/bridge/bridgemain.cpp)"]
        B_INIT["BridgeInit (src/bridge/bridgemain.cpp)"]
        DbgMemRead["_dbg_memread (src/dbg/_exports.cpp)"]
        DbgCmdExec["DbgCmdExec (src/bridge/bridgemain.cpp)"]
    end

    subgraph "GUI_Dispatch"
        G_MSG["MyApplication::notify (src/gui/Src/main.cpp)"]
        G_UPD["GuiUpdateThreadView (src/dbg/debugger.cpp)"]
    end

    CMD -- "Registers commands" --> x64dbg_registercommands[registercommands]
    x64dbg_registercommands -- "Calls" --> DbgCmdExec
    MEM -- "Exposes" --> DbgMemRead
    DBG_LOOP -- "Updates GUI via" --> G_UPD
    G_MSG -- "Handles events" --> G_UPD
    B_INIT -- "Initializes" --> B_SET
    BP -- "Managed by" --> DBG_LOOP
```
Sources: [src/bridge/bridgemain.cpp:1-50](), [src/dbg/_exports.cpp:52-60](), [src/dbg/x64dbg.cpp:105](), [src/dbg/debugger.cpp:216](), [src/gui/Src/main.cpp:48-91](), [src/dbg/debugger.h:90](), [src/dbg/breakpoint.h:1-8]()

## Getting Started

x64dbg supports both 32-bit (`x32`) and 64-bit (`x64`) architectures. The snapshots are portable and do not require a formal installer [README.md:20-24]().

*   **Installation**: Download a snapshot and run `x96dbg.exe` to choose the architecture or register shell extensions [README.md:22-24]().
*   **Building**: The project uses a build system managed by `CMake` and `cmake.toml` [CMakeLists.txt:1-5](), [cmake.toml:1-15](). It relies on several libraries including Zydis for disassembly and XEDParse/AsmJit for assembly [README.md:50-58]().
*   **Initialization**: During startup, the debugger initializes the user directory and reads settings from an `.ini` file named after the executable [src/bridge/bridgemain.cpp:156-161]().

For details, see [Getting Started: Installation and Building](#1.1).

Sources: [README.md:20-58](), [src/bridge/bridgemain.cpp:156-161](), [CMakeLists.txt:1-5](), [cmake.toml:1-15]()

## Component Summary

| Component | Responsibility | Primary Technologies / Files |
| :--- | :--- | :--- |
| **GUI** | Visualization and user interaction | Qt 5, `MainWindow.h`, `MyApplication::notify` [cmake.toml:140-147](), [src/gui/Src/main.cpp:48-91]() |
| **DBG** | Core debugging, command system, and analysis | C++, `debugger.cpp`, `_exports.cpp` [src/dbg/debugger.cpp:1-7](), [src/dbg/_exports.cpp:1-7]() |
| **Bridge** | Stable C-API middleware and settings | C, `bridgemain.cpp`, `bridgemain.h` [src/bridge/bridgemain.cpp:1-8](), [src/bridge/bridgemain.h:1-50]() |
| **Disassembler** | Instruction decoding and tokenization | `Zydis`, `zydis_wrapper.h` [README.md:50-58](), [src/dbg/zydis_wrapper.h:1-5]() |

Sources: [README.md:50-58](), [src/dbg/_exports.cpp:1-7](), [src/bridge/bridgemain.cpp:1-8](), [cmake.toml:140-147](), [src/gui/Src/main.cpp:48-91](), [src/dbg/debugger.cpp:1-7](), [src/dbg/zydis_wrapper.h:1-5]()

## Engine and GUI Interaction

The debugger engine communicates UI updates back to the GUI through a defined startup and message sequence:

*   **Initialization**: The bridge is initialized via `BridgeInit`, which sets up user directories and prepares the environment [src/bridge/bridgemain.cpp:167-183]().
*   **Message Loop**: The GUI receives updates through `MyApplication::notify` [src/gui/Src/main.cpp:48-91]().
*   **Throttling**: To maintain performance, UI updates are throttled via `Bridge::throttleUpdateSlot`, ensuring views like registers or disassembly aren't refreshed more than once every 100ms [src/gui/Src/Bridge/Bridge.cpp:75-83]().
*   **Command Execution**: Commands entered in the command line are dispatched to the engine via the bridge, which eventually calls the command handlers registered in the engine [src/dbg/x64dbg.cpp:105-178]().

For details on the architecture and communication layer, see [Architecture Overview: Bridge, DBG, and GUI](#1.2).

Sources: [src/bridge/bridgemain.cpp:167-172](), [src/gui/Src/Bridge/Bridge.cpp:75-109](), [src/dbg/x64dbg.cpp:105-178](), [src/gui/Src/main.cpp:48-91]()

---

# Page: Getting Started: Installation and Building

# Getting Started: Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cross.yml](.github/workflows/cross.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake.toml](cmake.toml)
- [cmake/FindQt5.cmake](cmake/FindQt5.cmake)
- [cmake/VSFlags.cmake](cmake/VSFlags.cmake)
- [cmake/deps.cmake](cmake/deps.cmake)
- [cmake/release.cmake](cmake/release.cmake)
- [script-plan.md](script-plan.md)
- [src/dbg/TitanEngine/TitanEngine_x64.lib](src/dbg/TitanEngine/TitanEngine_x64.lib)
- [src/dbg/TitanEngine/TitanEngine_x86.lib](src/dbg/TitanEngine/TitanEngine_x86.lib)
- [src/dbg/XEDParse/XEDParse_x64.lib](src/dbg/XEDParse/XEDParse_x64.lib)
- [src/dbg/XEDParse/XEDParse_x86.lib](src/dbg/XEDParse/XEDParse_x86.lib)
- [src/dbg/testing.cpp](src/dbg/testing.cpp)
- [src/exe/signaturecheck.cpp](src/exe/signaturecheck.cpp)
- [src/exe/signaturecheck.h](src/exe/signaturecheck.h)
- [src/exe/tweetnacl.c](src/exe/tweetnacl.c)
- [src/exe/x64dbg_exe.cpp](src/exe/x64dbg_exe.cpp)
- [src/gui/Src/main.cpp](src/gui/Src/main.cpp)
- [src/gui/Src/main.h](src/gui/Src/main.h)
- [src/headless/headless.cpp](src/headless/headless.cpp)
- [src/headless/signaturecheck.cpp](src/headless/signaturecheck.cpp)
- [src/tests/README.md](src/tests/README.md)
- [src/tests/cmdline_attach/README.md](src/tests/cmdline_attach/README.md)
- [src/tests/cmdline_attach/driver.py](src/tests/cmdline_attach/driver.py)
- [src/tests/cmdline_attach/target.cpp](src/tests/cmdline_attach/target.cpp)
- [src/tests/cmdline_attach/test.txt](src/tests/cmdline_attach/test.txt)
- [src/tests/membp/test.range-write.txt](src/tests/membp/test.range-write.txt)
- [src/tests/run.py](src/tests/run.py)
- [src/third_party/CMakeLists.txt](src/third_party/CMakeLists.txt)

</details>



## Purpose and Scope
This page outlines the procedures for installing pre-built releases of x64dbg, compiling the codebase from source across Windows and Linux/Wine environments, and understanding the core build system mechanisms driven by CMake, `cmake.toml`, batch scripts, automated test runners, and release packaging workflows.

Sources: [cmake.toml:1-304](), [.github/workflows/build.yml:1-177]()

---

## Installation of Pre-built Releases

x64dbg is distributed as a portable application package containing distinct architecture-specific runtimes alongside a universal launcher.

### Directory Structure and Layout
The release layout separates binaries by architecture to allow seamless execution of both 32-bit and 64-bit target applications [cmake.toml:137-138](), [cmake.toml:186-187](), [cmake.toml:234-235]():
*   `x96dbg.exe`: The universal launcher responsible for detecting target architecture and spawning the correct UI executable [cmake.toml:272-295]().
*   `x32/` and `x64/`: Contain the architecture-specific binaries (`x32dbg.exe`, `x32bridge.dll`, `x32gui.dll`, `headless.exe`) [cmake.toml:137-138](), [cmake.toml:186-187](), [cmake.toml:234-235](), [cmake.toml:265-271]().
*   `translations/`: Compiled Qt `.qm` files for internationalization [cmake/release.cmake:92-94]().

Sources: [cmake.toml:137-295](), [cmake/release.cmake:92-94]()

### System Integration and Initialization
Upon execution, the launcher and GUI entry points execute rigorous initialization and system checks:
1.  **Signature Validation**: The executable wrapper invokes verification logic that validates file integrity using WinTrust verification or embedded TweetNaCl signatures via `crypto_sign_open` [src/exe/signaturecheck.cpp:51-111]().
2.  **DPI Awareness**: The GUI handles high-DPI scaling via `handleHighDpiScaling` [src/gui/Src/main.cpp:136-166](), toggling Qt-native scaling (`Qt::AA_EnableHighDpiScaling`) or falling back to Windows GDI scaling via `setDpiUnaware` [src/gui/Src/main.cpp:109-125]() if `EnableQtHighDpiScaling` is disabled [src/gui/Src/main.cpp:151-165]().
3.  **Localization**: `main` queries the `Engine/Language` setting via `BridgeSettingGet` [src/gui/Src/main.cpp:181-187]() and loads matching translation setups [src/gui/Src/main.cpp:189-201]().
4.  **DWM Thumbnail Correction**: `MyApplication::notify` overrides event dispatching to invalidate parent taskbar preview thumbnails via `invalidateParentThumbnail` [src/gui/Src/main.cpp:48-75]() upon modal dialog hiding (`QEvent::Hide`) [src/gui/Src/main.cpp:64-74]().

Title: "Initialization and Startup Workflow"
```mermaid
graph TD
    subgraph "Startup_Execution"
        WM["WinMain src/exe/x64dbg_exe.cpp"]
        ISC["VerifyEmbeddedSignature src/exe/signaturecheck.cpp"]
    end

    subgraph "GUI_Initialization"
        MA["main src/gui/Src/main.cpp"]
        HDPI["handleHighDpiScaling src/gui/Src/main.cpp"]
        LOC["BridgeSettingGet src/gui/Src/main.cpp"]
    end

    WM --> ISC
    ISC --> MA
    MA --> HDPI
    MA --> LOC
```
Sources: [src/gui/Src/main.cpp:48-201](), [src/exe/signaturecheck.cpp:51-111](), [cmake.toml:137-295]()

---

## Building from Source

The build system utilizes **CMake** driven by `cmkr` via `cmake.toml`, which automatically bootstraps and generates `CMakeLists.txt` [CMakeLists.txt:1-22]().

### Windows Build Environment
1.  **Compiler**: Microsoft Visual Studio 2019 or later supporting MSVC.
2.  **Dependencies**: Qt 5.15 (`Widgets` and `WinExtras` components) [cmake.toml:27-28]().
3.  **Build Tools**: CMake 3.15+ and Ninja [.github/workflows/build.yml:33]().
4.  **Flags**: MSVC-specific configuration applies `/DELAYLOAD` for `TitanEngine.dll` [cmake.toml:128-130]() and links with `Delayimp` [cmake.toml:131-133]().

Sources: [CMakeLists.txt:1-22](), [cmake.toml:27-133](), [.github/workflows/build.yml:33]()

### Linux and Cross-Platform Compilation
*   **Linux/Wine Cross-Compilation**: x64dbg binaries can be cross-compiled on Linux using MSVC inside a Wine container [.github/workflows/cross.yml:26-31]().
*   **Native Cross Components**: Standalone utilities such as `hex_viewer` and `ElfBug` located in `src/cross` compile natively on Linux platforms using standard CMake [.github/workflows/cross.yml:38-42]().

Sources: [.github/workflows/cross.yml:26-42]()

### Dependency Management Pipeline
Dependencies are resolved through git submodules, static pre-built libraries, and automated deployment scripts:
*   **Submodules**: `btparser`, `TitanEngine`, and `GleeBug` [.gitmodules:1-13]().
*   **Binary Libraries**: Architecture-specific binaries (`Jansson`, `LZ4`, `XEDParse`) linked via `cmake.toml` [cmake.toml:99-118]().
*   **Qt Deployment (`deps`)**: The custom target defined in `cmake/deps.cmake` executes `windeployqt` to collect required Qt runtime libraries and PDBs based on computed SHA-256 hashes [cmake/deps.cmake:130-149]().

Sources: [.gitmodules:1-13](), [cmake.toml:99-118](), [cmake/deps.cmake:130-149]()

---

## Build System Architecture and Targets

The project structure defines multiple compilation targets managed through `cmake.toml`.

| Target Name | Type | Description | Output Artifact / Path |
| :--- | :--- | :--- | :--- |
| `bridge` | Shared Library | Inter-layer communication middleware [cmake.toml:35-49]() | `x32bridge.dll` / `x64bridge.dll` [cmake.toml:47-48]() |
| `btparser` | Static Library | C-like type parsing engine [cmake.toml:51-67]() | Compiled statically into `dbg` [cmake.toml:92]() |
| `dbg` | Shared Library | Core debugger engine and TitanEngine wrapper [cmake.toml:68-135]() | `x32dbg.dll` / `x64dbg.dll` [cmake.toml:137-138]() |
| `gui` | Shared Library | Qt-based user interface front-end [cmake.toml:140-191]() | `x32gui.dll` / `x64gui.dll` [cmake.toml:186-187]() |
| `exe` | Executable | Main debugger entry point wrapper [cmake.toml:192-241]() | `x32dbg.exe` / `x64dbg.exe` [cmake.toml:234-235]() |
| `loaddll` | Executable | Utility helper for DLL debugging [cmake.toml:242-264]() | `loaddll.exe` [cmake/release.cmake:101]() |
| `headless` | Executable | Console-based headless runner for CI/testing [cmake.toml:265-274]() | `headless.exe` [cmake/release.cmake:102]() |
| `launcher` | Executable | Universal architecture-routing launcher [cmake.toml:275-304]() | `x96dbg.exe` [cmake/release.cmake:85]() |

Sources: [cmake.toml:35-304](), [cmake/release.cmake:85-102]()

Title: "Build Target to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Build_System_Definition"
        TOML["cmake.toml"]
        CMKR["cmkr cmake/cmkr.cmake"]
        CmakeLists["CMakeLists.txt"]
    end

    subgraph "Code_Entity_Space"
        TBridge["target:bridge src/bridge/bridgemain.cpp"]
        TDbg["target:dbg src/dbg/_exports.cpp"]
        TGui["target:gui src/gui/Src/MainWindow.cpp"]
        TExe["target:exe src/exe/x64dbg_exe.cpp"]
        THeadless["target:headless src/headless/headless.cpp"]
    end

    subgraph "Binary_Artifacts"
        OBridge["x64bridge.dll"]
        ODbg["x64dbg.dll"]
        OGui["x64gui.dll"]
        OExe["x64dbg.exe"]
        OHeadless["headless.exe"]
    end

    TOML --> CMKR
    CMKR --> CmakeLists
    CmakeLists --> TBridge --> OBridge
    CmakeLists --> TDbg --> ODbg
    CmakeLists --> TGui --> OGui
    CmakeLists --> TExe --> OExe
    CmakeLists --> THeadless --> OHeadless
```
Sources: [cmake.toml:35-304](), [CMakeLists.txt:1-22]()

---

## Automated Testing and CI Workflows

Automated regression testing is handled via a Python harness (`src/tests/run.py`) executing against the console-based `headless` build target [src/tests/run.py:60-70](), [src/headless/headless.cpp:137-160]().

### Test Suite Architecture
*   **Test Bundles**: Located under `src/tests/`, each test folder contains targets, configuration files, and script instructions (`test.txt`) [src/tests/README.md:7-18]().
*   **Runner Execution**: `run.py` launches `headless.exe` with isolated `-userdir`, engine configuration overrides, and script execution flags (`-cf`) [src/tests/README.md:199-207]().
*   **Assertion & Validation**: Tests output canonical pass/fail states concluding with `[x64dbg-test] FINAL status=pass` or `fail` [src/tests/README.md:208-213]().

Sources: [.github/workflows/build.yml:68-110](), [src/tests/run.py:1-190](), [src/headless/headless.cpp:137-160](), [src/tests/README.md:1-213]()

---

## Release Packaging and Deployment Automation

Release artifacts are assembled via `cmake/release.cmake`, which bundles compiled binaries, PDBs, SDK headers, and translation files [.github/workflows/build.yml:111-177]().

### Packaging Steps
1.  **SDK Generation**: Copies plugin headers (`_plugin_types.h`, `_scriptapi*.h`, `bridge*.h`) and import libraries into `release/pluginsdk` [cmake/release.cmake:12-46]().
2.  **Dependency Gathering**: Processes `.deps_copied` manifests generated by `deps.cmake` to bundle necessary DLLs, excluding blacklisted graphics runtimes [cmake/release.cmake:51-79]().
3.  **Metadata Tracking**: Captures the current Git commit hash via `git rev-parse HEAD` into `commithash.txt` [cmake/release.cmake:115-119]().
4.  **Symbol Archival**: Organizes PDB files for core binaries and debug engines into separate archive directories [.github/workflows/build.yml:158-168]().

Sources: [cmake/release.cmake:1-135](), [.github/workflows/build.yml:111-177]()

---

# Page: Architecture Overview: Bridge, DBG, and GUI

# Architecture Overview: Bridge, DBG, and GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridge/_global.cpp](src/bridge/_global.cpp)
- [src/bridge/_global.h](src/bridge/_global.h)
- [src/bridge/bridgemain.cpp](src/bridge/bridgemain.cpp)
- [src/bridge/bridgemain.h](src/bridge/bridgemain.h)
- [src/dbg/_apichecker.c](src/dbg/_apichecker.c)
- [src/dbg/_exports.h](src/dbg/_exports.h)
- [src/dbg/_plugin_types.h](src/dbg/_plugin_types.h)
- [src/dbg/bridgemain.h](src/dbg/bridgemain.h)
- [src/dbg/dbghelp_safe.cpp](src/dbg/dbghelp_safe.cpp)
- [src/dbg/dbghelp_safe.h](src/dbg/dbghelp_safe.h)
- [src/dbg/msgqueue.cpp](src/dbg/msgqueue.cpp)
- [src/dbg/msgqueue.h](src/dbg/msgqueue.h)
- [src/dbg/symbolundecorator.h](src/dbg/symbolundecorator.h)
- [src/exe/LoadResourceString.h](src/exe/LoadResourceString.h)
- [src/exe/crashdump.cpp](src/exe/crashdump.cpp)
- [src/exe/crashdump.h](src/exe/crashdump.h)
- [src/exe/resource.h](src/exe/resource.h)
- [src/exe/resource.rc](src/exe/resource.rc)
- [src/exe/strings.h](src/exe/strings.h)
- [src/exe/strings.rc](src/exe/strings.rc)
- [src/exe/strings_utf8.rc](src/exe/strings_utf8.rc)
- [src/gui/Src/Bridge/Bridge.cpp](src/gui/Src/Bridge/Bridge.cpp)
- [src/gui/Src/Bridge/Bridge.h](src/gui/Src/Bridge/Bridge.h)
- [src/gui/Src/Bridge/BridgeResult.cpp](src/gui/Src/Bridge/BridgeResult.cpp)
- [src/gui/Src/Exports.h](src/gui/Src/Exports.h)
- [src/gui/Src/Gui/MainWindow.cpp](src/gui/Src/Gui/MainWindow.cpp)
- [src/gui/Src/Gui/MainWindow.h](src/gui/Src/Gui/MainWindow.h)
- [src/gui/Src/Gui/MainWindow.ui](src/gui/Src/Gui/MainWindow.ui)
- [src/gui/Src/Utils/CodeFolding.cpp](src/gui/Src/Utils/CodeFolding.cpp)
- [src/gui/Src/Utils/CodeFolding.h](src/gui/Src/Utils/CodeFolding.h)
- [src/gui/resource.qrc](src/gui/resource.qrc)
- [src/launcher/x64dbg_launcher.cpp](src/launcher/x64dbg_launcher.cpp)

</details>



## Purpose and Scope
This page explains the three-layer architecture of x64dbg: the **Bridge DLL**, the **DBG engine**, and the **Qt GUI**. It details how the application boots up through the launcher and exe host, how the layers communicate via the Bridge C-API and `GUIMSG` dispatch pipelines, and how synchronization and throttling are managed.

---

## The Three-Layer Hierarchy

x64dbg employs a three-layer architecture designed to separate low-level debugging engine logic from the high-level graphical user interface. This separation is facilitated by a middleware layer known as the **Bridge**, which provides a stable C-API and synchronization mechanisms between the engine and the UI.

The architecture consists of three distinct modules loaded into the process space:
1. **DBG (The Engine):** The core debugger logic (`x32dbg.dll` or `x64dbg.dll`), which handles the debug loop, instruction analysis, and process management [src/bridge/bridgemain.cpp:28-34]().
2. **GUI (The Front-end):** The Qt-based interface (`x32gui.dll` or `x64gui.dll`), which handles user interaction, layout, and rendering [src/bridge/bridgemain.cpp:28-34]().
3. **Bridge (The Middleware):** A communication DLL (`x32bridge.dll` or `x64bridge.dll`) that links GUI and DBG, providing shared data structures, setting stores, and message-passing exports [src/bridge/bridgemain.h:4-6]().

### High-Level Component Interaction

Title: System Architecture and Loading Flow
```mermaid
graph TD
    subgraph "Main Process (x64dbg.exe)"
        EXE["x64dbg_launcher.cpp / Launcher"]
        
        subgraph "Middleware Layer"
            BRIDGE["Bridge.dll (\"BridgeInit\")"]
        end

        subgraph "Engine Layer"
            DBG["x64dbg.dll (\"Debugger Engine\")"]
            TE["TitanEngine.dll (\"Debug Loop\")"]
        end

        subgraph "UI Layer"
            GUI["x32gui.dll / x64gui.dll (\"Qt Framework\")"]
        end

        EXE -- "1. BridgeInit(BRIDGE_CONFIG*)" --> BRIDGE
        BRIDGE -- "2. BridgeLoadLibraryCheckedW" --> DBG
        BRIDGE -- "3. BridgeLoadLibraryCheckedW" --> GUI
        
        DBG -- "Uses" --> BRIDGE
        GUI -- "Uses" --> BRIDGE
        
        DBG <.. "Shared Exports / GUIMSG" ..> GUI
    end
```
Sources: [src/bridge/bridgemain.cpp:28-34](), [src/bridge/bridgemain.cpp:167-215](), [src/bridge/bridgemain.h:47-57](), [src/bridge/bridgemain.h:67-67](), [src/launcher/x64dbg_launcher.cpp:1-50]()

---

## 1. The Debugger Engine (DBG)

The Engine is responsible for the heavy lifting of debugging. It encapsulates `TitanEngine` to manage the Windows Debugging API and provides the command-line interface, expression evaluator, and breakpoint management.

*   **Initialization:** The engine is initialized via `_dbg_dbginit` [src/bridge/_global.h:42]().
*   **Function Exports:** The engine exposes its functionality via C-compatible exports defined in `_exports.h`, such as `_dbg_memread`, `_dbg_memwrite`, and `_dbg_valfromstring`.
*   **Command Execution:** The engine provides a command system where the GUI or plugins can execute commands via `_dbg_dbgcmdexec` [src/bridge/_global.h:46]() or `_dbg_dbgcmddirectexec` [src/bridge/_global.h:61]().
*   **Debug State:** The engine maintains the `DBGSTATE` (initialized, paused, running, stopped) [src/bridge/bridgemain.h:208-215]().
*   **Communication:** The engine sends messages to the GUI using `_gui_sendmessage` [src/bridge/_global.h:9]().

Sources: [src/bridge/bridgemain.h:208-215](), [src/bridge/_global.h:9-61]()

---

## 2. The Bridge DLL

The Bridge acts as the "glue" between the DBG engine and the GUI. It is the first DLL initialized by the loader and remains the central point for settings management and cross-layer function calls.

### Key Responsibilities
*   **Module Loading:** It resolves paths for `dbg_lib` and `gui_lib` based on the build architecture [src/bridge/bridgemain.cpp:28-34](). It uses `BridgeLoadLibraryCheckedW` to safely load dependencies like `TitanEngine.dll` [src/bridge/bridgemain.cpp:210](). The `pLoadLibraryCheckedW` and `pLoadLibraryCheckedA` function pointers are initialized from the main module [src/bridge/bridgemain.cpp:176-177]().
*   **Settings Management:** It manages configuration using `Utf8Ini settings` [src/bridge/bridgemain.cpp:15]() and provides `BridgeSettingGet` [src/bridge/bridgemain.h:95-95]() and `BridgeSettingSet` [src/bridge/bridgemain.h:113-113]() exports for both layers.
*   **User Directory Resolution:** It calculates paths for settings in `InitializeUserDirectory` [src/bridge/bridgemain.cpp:72-165](), handling `userdir` redirects or defaulting to `%APPDATA%` [src/bridge/bridgemain.cpp:138-145]().
*   **Synchronization:** It uses Win32 Events (`mResultEvents`) to handle blocking calls where the GUI must wait for the Engine to complete an operation [src/gui/Src/Bridge/Bridge.cpp:203-204]().

### Communication via GUIMSG
The Bridge defines a set of messages (`GUIMSG`) that allow the engine to request UI updates without having a direct dependency on Qt headers.

Title: Bridge Communication Entities
```mermaid
classDiagram
    class BRIDGE_CONFIG {
        +HINSTANCE hGuiModule
        +const wchar_t* szUserDirectory
    }
    class Bridge {
        +BridgeInit(BRIDGE_CONFIG*)
        +BridgeStart()
        +BridgeSettingGet(section, key, value)
        +BridgeSettingSet(section, key, value)
        +throttleUpdateSlot(GUIMSG msg)
        +doUpdate(GUIMSG msg)
    }
    class GUIMSG {
        <<enumeration>>
        GUI_UPDATE_REGISTER_VIEW
        GUI_UPDATE_DISASSEMBLY_VIEW
        GUI_UPDATE_BREAKPOINTS_VIEW
        GUI_UPDATE_DUMP_VIEW
        GUI_UPDATE_THREAD_VIEW
        GUI_UPDATE_MEMORY_VIEW
        GUI_UPDATE_SIDEBAR
        GUI_REPAINT_TABLE_VIEW
        GUI_UPDATE_PATCHES
        GUI_UPDATE_CALLSTACK
        GUI_UPDATE_SEHCHAIN
        GUI_UPDATE_TIME_WASTED_COUNTER
        GUI_UPDATE_ARGUMENT_VIEW
        GUI_UPDATE_WATCH_VIEW
        GUI_UPDATE_GRAPH_VIEW
        GUI_UPDATE_TYPE_WIDGET
        GUI_UPDATE_TRACE_BROWSER
    }
    Bridge -- BRIDGE_CONFIG : "uses"
    Bridge -- GUIMSG : "dispatches"
```
Sources: [src/bridge/bridgemain.h:48-52](), [src/bridge/bridgemain.h:58-58](), [src/bridge/bridgemain.h:95-113](), [src/gui/Src/Bridge/Bridge.cpp:32-73](), [src/gui/Src/Bridge/Bridge.cpp:111-188](), [src/bridge/bridgemain.cpp:15-210](), [src/bridge/bridgemain.cpp:72-165](), [src/gui/Src/Bridge/Bridge.cpp:203-204]()

---

## 3. The GUI Layer (Qt Front-end)

The GUI layer is a Qt-based application housed in `x64gui.dll`. It interacts with the Bridge to receive updates and send user commands to the engine. The `MainWindow` class [src/gui/Src/Gui/MainWindow.h:43]() is the central hub for the GUI, managing various views and connecting to Bridge signals [src/gui/Src/Gui/MainWindow.cpp:90-109]().

*   **Bridge Class:** The `Bridge` class in the GUI layer acts as a `QObject` wrapper for the middleware, connecting C-style callbacks to Qt signals [src/gui/Src/Bridge/Bridge.h:24-66]().
*   **Message Throttling:** To prevent UI freezing during rapid debug events, `Bridge::throttleUpdateSlot` [src/gui/Src/Bridge/Bridge.cpp:75-109]() ensures UI refreshes occur at a maximum frequency of once every 100ms.
*   **Menu API:** The GUI exposes a menu API through Bridge signals like `menuAddMenuToList`, `menuAddMenu`, `menuAddMenuEntry`, etc., allowing plugins and the engine to dynamically modify the GUI menus [src/gui/Src/Gui/MainWindow.cpp:115-129](). These connections are often `Qt::DirectConnection` to avoid race conditions [src/gui/Src/Gui/MainWindow.cpp:115]().

### The Update Pipeline
When the engine hits a breakpoint or finishes a step, it triggers a UI refresh:
1.  **Engine:** Triggers an update by calling `_gui_sendmessage` with a specific `GUIMSG` type [src/bridge/_global.h:9]().
2.  **Bridge:** Receives the request via `processMessage` [src/gui/Src/Bridge/Bridge.h:45](). `Bridge::throttleUpdateSlot` is called on the UI thread [src/gui/Src/Bridge/Bridge.cpp:75-77]().
3.  **GUI:** If the 100ms interval has passed, `doUpdate` is called immediately [src/gui/Src/Bridge/Bridge.cpp:107-108](). Otherwise, a `QTimer` schedules the update [src/gui/Src/Bridge/Bridge.cpp:86-102](). `doUpdate` dispatches to specific functions like `updateRegisters()` or `updateDisassembly()` [src/gui/Src/Bridge/Bridge.cpp:111-188]().

Title: Data Flow: Engine to GUI Update
```mermaid
sequenceDiagram
    participant E as "DBG Engine (x64dbg.dll)"
    participant B as "Bridge (Bridge.dll)"
    participant G as "GUI (x64gui.dll)"
    
    E->>E: "Debug Event (Breakpoint/Step)"
    E->>B: "_gui_sendmessage(GUIMSG_TYPE)"
    Note over B: "Bridge::processMessage"
    B->>B: "emit throttleUpdate(GUIMSG_TYPE)"
    Note over B: "Bridge::throttleUpdateSlot (100ms throttle)"
    alt "If throttled"
        B->>B: "QTimer schedules doUpdate"
    else "No throttle"
        B->>B: "Bridge::doUpdate(GUIMSG_TYPE)"
    end
    B->>G: "emit updateDisassembly()"
    G->>E: "_dbg_memread()"
    E-->>G: "Memory Data"
    G->>G: "Repaint View"
```
Sources: [src/gui/Src/Bridge/Bridge.cpp:75-109](), [src/gui/Src/Bridge/Bridge.cpp:111-188](), [src/bridge/_global.h:9-63](), [src/gui/Src/Bridge/Bridge.h:24-66](), [src/gui/Src/Gui/MainWindow.h:43](), [src/gui/Src/Gui/MainWindow.cpp:90-129]()

---

## Component Summary Table

| Component | Path | Primary Role | Key Code Entities |
| :--- | :--- | :--- | :--- |
| **Engine (DBG)** | `src/dbg/` | Debugging Logic & Command Processing | `_dbg_dbginit` [src/bridge/_global.h:42](), `DBGSTATE` [src/bridge/bridgemain.h:208](), `_dbg_memread`, `dbgcmdnew` [src/dbg/x64dbg.cpp:110]() |
| **Bridge** | `src/bridge/` | Middleware & Configuration | `BridgeInit` [src/bridge/bridgemain.cpp:167](), `BridgeSettingGetUint` [src/bridge/bridgemain.h:104](), `Utf8Ini settings` [src/bridge/bridgemain.cpp:15](), `BridgeLoadLibraryCheckedW` [src/bridge/bridgemain.cpp:38]() |
| **GUI** | `src/gui/` | Qt Interface & Visualization | `Bridge::processMessage` [src/gui/Src/Bridge/Bridge.h:45](), `Bridge::throttleUpdateSlot` [src/gui/Src/Bridge/Bridge.cpp:75](), `GUIMSG` [src/gui/Src/Bridge/Bridge.cpp:32](), `MainWindow` [src/gui/Src/Gui/MainWindow.h:43]() |

Sources: [src/bridge/bridgemain.cpp:15-167](), [src/bridge/bridgemain.h:1-215](), [src/bridge/_global.h:1-65](), [src/gui/Src/Bridge/Bridge.cpp:32-188](), [src/gui/Src/Bridge/Bridge.h:45](), [src/gui/Src/Gui/MainWindow.h:43]()

---

# Page: Debugger Engine (DBG)

# Debugger Engine (DBG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/_dbgfunctions.cpp](src/dbg/_dbgfunctions.cpp)
- [src/dbg/_dbgfunctions.h](src/dbg/_dbgfunctions.h)
- [src/dbg/_exports.cpp](src/dbg/_exports.cpp)
- [src/dbg/_global.cpp](src/dbg/_global.cpp)
- [src/dbg/_global.h](src/dbg/_global.h)
- [src/dbg/commands/cmd-debug-control.cpp](src/dbg/commands/cmd-debug-control.cpp)
- [src/dbg/commands/cmd-tracing.cpp](src/dbg/commands/cmd-tracing.cpp)
- [src/dbg/debugger.cpp](src/dbg/debugger.cpp)
- [src/dbg/debugger.h](src/dbg/debugger.h)
- [src/dbg/stackinfo.cpp](src/dbg/stackinfo.cpp)
- [src/dbg/stackinfo.h](src/dbg/stackinfo.h)
- [src/dbg/x64dbg.cpp](src/dbg/x64dbg.cpp)

</details>



The **Debugger Engine (DBG)** layer, located in `src/dbg`, serves as the core logic provider for x64dbg [src/dbg/debugger.cpp:1-5](). It sits between the low-level debug events provided by the operating system (via TitanEngine) [src/dbg/debugger.h:5]() and the high-level representation required by the GUI. The DBG layer manages the debug loop [src/dbg/debugger.cpp:114](), maintains the state of the debugged process (debuggee) [src/dbg/debugger.cpp:43-114](), handles symbol resolution [src/dbg/_exports.cpp:199](), and implements the command execution system [src/dbg/x64dbg.cpp:105]().

### Architecture Overview

The DBG engine is organized into several specialized subsystems that interact to provide a cohesive debugging experience. It utilizes **TitanEngine** for hardware abstraction and low-level debugging primitives [src/dbg/debugger.h:5]().

#### Core Subsystems and Code Entities
| Subsystem | Key File(s) | Primary Role |
| :--- | :--- | :--- |
| **Execution Control** | [src/dbg/debugger.cpp:43-114]() | Manages `hDebugLoopThread`, `bIsDebugging`, and process lifecycle. |
| **Command System** | [src/dbg/x64dbg.cpp:105-178]() | Registers and dispatches debugger commands via `dbgcmdnew`. |
| **Memory Management** | [src/dbg/_exports.cpp:46-88]() | Tracks memory pages, protection, and provides `_dbg_memread`/`write`. |
| **Breakpoint System** | [src/dbg/_dbgfunctions.h:143-191]() | Manages breakpoint maps and `BREAKPOINT` data structures. |
| **Thread Management** | [src/dbg/debugger.h:161-185](), [src/dbg/debugger.cpp:203-222]() | Maintains thread state and handles background update threads. |
| **Exported API** | [src/dbg/_exports.cpp:1-40]() | Provides a C-style interface for Bridge and Plugins via `DLL_EXPORT`. |

Sources: [src/dbg/debugger.cpp:43-114](), [src/dbg/debugger.h:5](), [src/dbg/debugger.h:161-185](), [src/dbg/x64dbg.cpp:105-178](), [src/dbg/_exports.cpp:1-40](), [src/dbg/_dbgfunctions.h:143-191]()

#### System Component Mapping
The following diagram illustrates how high-level debugger concepts map to specific code entities within the `src/dbg` directory, bridging natural language concepts to code identifiers.

**Title: DBG Component Mapping**
```mermaid
graph TD
    subgraph "Execution Control Logic"
        hDebugLoopThread["src/dbg/debugger.cpp:hDebugLoopThread"] -- "Manages" --> TitanEngine_API["TitanEngine/TitanEngine.h"]
        hDebugLoopThread -- "Dispatches" --> Debug_Callbacks["src/dbg/debugger.h:cbStep"]
        Debug_Callbacks -- "Includes" --> cbUserBreakpoint["src/dbg/debugger.h:cbUserBreakpoint"]
    end

    subgraph "Data State Entities"
        memoryPages["src/dbg/_exports.cpp:memoryPages"] -- "Tracks" --> VirtualQueryEx["VirtualQueryEx"]
        breakpoints["src/dbg/breakpoint.cpp:breakpoints"] -- "Stores" --> BREAKPOINT_struct["src/dbg/breakpoint.h:BREAKPOINT"]
        g_pi["src/dbg/debugger.cpp:g_pi"] -- "Holds" --> fdProcessInfo["src/dbg/debugger.cpp:fdProcessInfo"]
    end

    subgraph "Command Dispatch"
        hCommandLoopThread["src/dbg/x64dbg.cpp:hCommandLoopThread"] -- "Executes" --> CommandRegistry["Command Registry"]
        CommandRegistry -- "Populated By" --> dbgcmdnew["src/dbg/debugger.h:dbgcmdnew"]
        _exports_cpp["src/dbg/_exports.cpp"] -- "Exposes" --> Bridge_DLL["Bridge DLL"]
    end

    hDebugLoopThread -.-> g_pi
    Debug_Callbacks -.-> hCommandLoopThread
    hCommandLoopThread -.-> memoryPages
```
Sources: [src/dbg/debugger.cpp:43-114](), [src/dbg/debugger.h:132-147](), [src/dbg/debugger.h:161-185](), [src/dbg/breakpoint.cpp:17](), [src/dbg/_exports.cpp:64]()

---

### Subsystems

#### 2.1 Debug Loop and Execution Control
The heart of the engine is the debug loop, running in `hDebugLoopThread` [src/dbg/debugger.cpp:114](). It utilizes **TitanEngine** to abstract low-level Windows Debugging API events. The engine handles various execution states (running, paused, stepping) and manages the transition between them via the `unlock(WAITID_RUN)` mechanism [src/dbg/commands/cmd-debug-control.cpp:60](). Process initialization is handled via `cbDebugInit` which prepares the `INIT_STRUCT` [src/dbg/commands/cmd-debug-control.cpp:67-179](). Tracing logic is supported through conditional steps like `cbTraceIntoConditionalStep` [src/dbg/commands/cmd-tracing.cpp:80]().

For details, see [Debug Loop and Execution Control](#2.1).
Sources: [src/dbg/debugger.cpp:114](), [src/dbg/commands/cmd-debug-control.cpp:60](), [src/dbg/commands/cmd-debug-control.cpp:67-179](), [src/dbg/commands/cmd-tracing.cpp:80]()

#### 2.2 Breakpoint System
The engine supports multiple breakpoint types: Software (`BPNORMAL`), Hardware (`BPHARDWARE`), Memory (`BPMEMORY`), DLL (`BPDLL`), and Exception (`BPEXCEPTION`) [src/dbg/breakpoint.h:17-24](). It manages breakpoint persistence and implements conditional logic evaluated in callbacks like `cbUserBreakpoint` [src/dbg/debugger.h:137](). The engine uses `BREAKPOINT` structures to store properties like `breakCondition`, `logText`, and `hitcount` [src/dbg/breakpoint.h:26-47](). The `BP_REF` structure [src/dbg/_dbgfunctions.h:170-191]() provides a reference to a breakpoint for manipulation via the `DbgFunctions` API.

For details, see [Breakpoint System](#2.2).
Sources: [src/dbg/debugger.h:137](), [src/dbg/breakpoint.h:17-47](), [src/dbg/_dbgfunctions.h:170-191]()

#### 2.3 Memory, Modules, and Symbols
Process memory is tracked via `memoryPages` [src/dbg/_exports.cpp:64](). This is updated asynchronously in the `memMapThread` function to reflect the debuggee's address space [src/dbg/debugger.cpp:203-222](). The engine provides safe wrappers for reading and writing memory, such as `_dbg_memread` and `_dbg_memwrite` [src/dbg/_exports.cpp:52-60](), which handle page protections. It also manages module information and symbol resolution via `SymbolFromAddressExact` [src/dbg/_exports.cpp:201]().

For details, see [Memory, Modules, and Symbols](#2.3).
Sources: [src/dbg/debugger.cpp:203-222](), [src/dbg/_exports.cpp:52-60](), [src/dbg/_exports.cpp:64](), [src/dbg/_exports.cpp:201]()

#### 2.4 Threads, Handles, and OS Interaction
The engine maintains process information in `fdProcessInfo` [src/dbg/debugger.cpp:91]() and manages threads via handles such as `hActiveThread` [src/dbg/debugger.cpp:92](). It updates thread wait reasons during the background polling loop [src/dbg/debugger.cpp:216](). OS interaction is supported through helpers like `GetFileNameFromHandle` [src/dbg/_global.cpp:215-219]() and handling of `THREADNAME_INFO` for debugger-aware naming [src/dbg/debugger.h:63-70](). Stack and SEH chain inspection are managed in `stackinfo.cpp` [src/dbg/stackinfo.cpp:24-45]() using `DBGSEHCHAIN` [src/dbg/_dbgfunctions.h:37-42]() and `DBGCALLSTACK` [src/dbg/_dbgfunctions.h:28-30]() structures.

For details, see [Threads, Handles, and OS Interaction](#2.4).
Sources: [src/dbg/debugger.cpp:91-92](), [src/dbg/debugger.cpp:216](), [src/dbg/debugger.h:63-70](), [src/dbg/_global.cpp:215-219](), [src/dbg/stackinfo.cpp:24-45](), [src/dbg/_dbgfunctions.h:28-30](), [src/dbg/_dbgfunctions.h:37-42]()

#### 2.5 Expression Engine and Value System
The expression engine allows users to evaluate C-like expressions. It resolves register names, memory addresses, and symbols into `duint` values using `valfromstring` [src/dbg/_exports.cpp:90-93](). It also supports internal variables and expression functions registered via `expressionfunctions.h` [src/dbg/x64dbg.cpp:29](). String formatting utilities provide infrastructure for `{?:expr}` syntax [src/dbg/debugger.cpp:24]().

For details, see [Expression Engine and Value System](#2.5).
Sources: [src/dbg/debugger.cpp:24](), [src/dbg/_exports.cpp:90-93](), [src/dbg/x64dbg.cpp:29]()

#### 2.6 Command System and Scripting
Commands are registered using `dbgcmdnew` [src/dbg/x64dbg.cpp:110-178]() and processed by a dedicated command loop thread `hCommandLoopThread` [src/dbg/x64dbg.cpp:38](). This system supports interactive user commands and automated scripts via the `simplescript` engine [src/dbg/x64dbg.cpp:12](). Commands are implemented as `CBCOMMAND` callbacks [src/dbg/debugger.h:101]().

For details, see [Command System and Scripting](#2.6).
Sources: [src/dbg/debugger.h:101](), [src/dbg/x64dbg.cpp:12](), [src/dbg/x64dbg.cpp:38](), [src/dbg/x64dbg.cpp:110-178]()

#### 2.7 Static Analysis Engine
The engine includes a static analysis component that performs passes over the code to identify functions, basic blocks, and control flow. It populates `TraceRecord` structures to track execution coverage [src/dbg/debugger.cpp:25]() and provides analysis helpers like `recursiveanalysis.h` [src/dbg/_exports.cpp:36](). The engine also uses `disasmfast` for quick instruction inspection [src/dbg/_exports.cpp:192](). `TRACERECORDBYTETYPE` [src/dbg/_dbgfunctions.h:60-77]() and `TRACERECORDTYPE` [src/dbg/_dbgfunctions.h:79-84]() define the types of trace records.

For details, see [Static Analysis Engine](#2.7).
Sources: [src/dbg/debugger.cpp:25](), [src/dbg/_exports.cpp:36](), [src/dbg/_exports.cpp:192](), [src/dbg/_dbgfunctions.h:60-77](), [src/dbg/_dbgfunctions.h:79-84]()

#### 2.8 Type System and Data Structures
x64dbg features a C-compatible type system that can parse headers and apply structures to memory. This allows the user to view raw bytes as structured data through the `typevisitor` module [src/dbg/_exports.cpp:39](). It integrates with the engine via `types.h` [src/dbg/_dbgfunctions.cpp:34]() and associated command interfaces [src/dbg/x64dbg.cpp:100]().

For details, see [Type System and Data Structures](#2.8).
Sources: [src/dbg/_dbgfunctions.cpp:34](), [src/dbg/_exports.cpp:39](), [src/dbg/x64dbg.cpp:100]()

---

### Data Flow and Inter-Connectivity

The engine uses a series of callback functions (prefixed with `cb`) to respond to debug events from TitanEngine or the OS. The GUI communicates with these subsystems via the Bridge layer.

**Title: Debug Event Data Flow**
```mermaid
sequenceDiagram
    participant TitanEngine as "TitanEngine/TitanEngine.h"
    participant DebugLoop_cpp as "src/dbg/debugger.cpp"
    participant BreakpointSubsystem as "src/dbg/breakpoint.cpp"
    participant Bridge_cpp as "src/bridge/bridge.cpp"
    participant GUI_Views as "src/gui"

    TitanEngine->>DebugLoop_cpp: EXCEPTION_DEBUG_EVENT
    DebugLoop_cpp->>DebugLoop_cpp: UpdateContext(hActiveThread)
    DebugLoop_cpp->>DebugLoop_cpp: cbUserBreakpoint()
    DebugLoop_cpp->>BreakpointSubsystem: BpGet(valfromstring)
    alt "Should Pause"
        DebugLoop_cpp->>Bridge_cpp: GuiSetDebugStateAsync(paused)
        Bridge_cpp->>GUI_Views: throttleUpdateSlot(GUI_UPDATE_*)
        DebugLoop_cpp->>DebugLoop_cpp: unlock(WAITID_PAUSE)
    else "Should Resume"
        DebugLoop_cpp->>DebugLoop_cpp: unlock(WAITID_RUN)
    end
```
Sources: [src/dbg/debugger.h:132-147](), [src/dbg/commands/cmd-debug-control.cpp:59-60](), [src/dbg/breakpoint.cpp:17]()

### Global State and Synchronization
The DBG engine relies on global variables for state tracking, such as `bIsDebugging` [src/dbg/debugger.cpp:116]() and `fdProcessInfo` [src/dbg/debugger.cpp:91](). Access to shared resources like the memory map or breakpoint list is protected by specialized locks [src/dbg/_exports.cpp:64](). Memory allocation within the engine is managed via `emalloc` and `efree` for tracking and safety [src/dbg/_global.cpp:37-122]().

Sources: [src/dbg/debugger.cpp:91](), [src/dbg/debugger.cpp:116](), [src/dbg/_exports.cpp:64](), [src/dbg/_global.cpp:37-122]()

---

# Page: Debug Loop and Execution Control

# Debug Loop and Execution Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/TitanEngine/TitanEngine.def](src/dbg/TitanEngine/TitanEngine.def)
- [src/dbg/TitanEngine/TitanEngine.h](src/dbg/TitanEngine/TitanEngine.h)
- [src/dbg/_exports.cpp](src/dbg/_exports.cpp)
- [src/dbg/_global.cpp](src/dbg/_global.cpp)
- [src/dbg/_global.h](src/dbg/_global.h)
- [src/dbg/animate.cpp](src/dbg/animate.cpp)
- [src/dbg/animate.h](src/dbg/animate.h)
- [src/dbg/commands/cmd-breakpoint-control.h](src/dbg/commands/cmd-breakpoint-control.h)
- [src/dbg/commands/cmd-conditional-breakpoint-control.h](src/dbg/commands/cmd-conditional-breakpoint-control.h)
- [src/dbg/commands/cmd-debug-control.cpp](src/dbg/commands/cmd-debug-control.cpp)
- [src/dbg/commands/cmd-memory-operations.cpp](src/dbg/commands/cmd-memory-operations.cpp)
- [src/dbg/commands/cmd-memory-operations.h](src/dbg/commands/cmd-memory-operations.h)
- [src/dbg/commands/cmd-misc.cpp](src/dbg/commands/cmd-misc.cpp)
- [src/dbg/commands/cmd-misc.h](src/dbg/commands/cmd-misc.h)
- [src/dbg/commands/cmd-operating-system-control.cpp](src/dbg/commands/cmd-operating-system-control.cpp)
- [src/dbg/commands/cmd-operating-system-control.h](src/dbg/commands/cmd-operating-system-control.h)
- [src/dbg/commands/cmd-tracing.cpp](src/dbg/commands/cmd-tracing.cpp)
- [src/dbg/debugger.cpp](src/dbg/debugger.cpp)
- [src/dbg/debugger.h](src/dbg/debugger.h)
- [src/dbg/filemap.h](src/dbg/filemap.h)
- [src/dbg/x64dbg.cpp](src/dbg/x64dbg.cpp)
- [src/tests/swbp_stale/README.md](src/tests/swbp_stale/README.md)
- [src/tests/swbp_stale/target.cpp](src/tests/swbp_stale/target.cpp)
- [src/tests/swbp_stale/test.step.txt](src/tests/swbp_stale/test.step.txt)
- [src/tests/swbp_stale/test.txt](src/tests/swbp_stale/test.txt)

</details>



## Purpose and Scope
This page provides a deep technical dive into x64dbg's core execution engine (`src/dbg`), covering the debug loop thread (`hDebugLoopThread`), TitanEngine integration, debug event handling, stepping and tracing pipelines, execution control flow, animation, history/undo mechanisms, and background helper threads.

Sources: [src/dbg/debugger.cpp:112](), [src/dbg/debugger.h:35-46]()

---

## Debugger Lifecycle

The debugger lifecycle is managed through a dedicated worker thread, `hDebugLoopThread` [src/dbg/debugger.cpp:114](), which executes the main debug event loop. Running this loop on a separate thread ensures that the command line and user interface remain fully responsive while the target application is executing or paused.

### Initialization and Start
When a user initiates a debugging session via commands like `init` or `attach`:
1. **Architecture Validation**: The `cbDebugInit` command handler [src/dbg/commands/cmd-debug-control.cpp:67-68]() validates the target PE architecture. It uses `GetPeArch` [src/dbg/commands/cmd-debug-control.cpp:131]() to verify compatibility between x32dbg/x64dbg and the binary [src/dbg/commands/cmd-debug-control.cpp:138-156]().
2. **Thread Creation**: It populates an `INIT_STRUCT` [src/dbg/debugger.h:35-46]() and invokes `dbgcreatedebugthread` [src/dbg/debugger.h:127](), which spawns the debug loop thread.
3. **TitanEngine Setup**: Within the debug loop thread, TitanEngine initializes the debuggee or attaches using system debug APIs.

### Termination
Termination is triggered by `cbDebugStop` [src/dbg/commands/cmd-debug-control.cpp:181](). It notifies registered plugins via the `CB_STOPPINGDEBUG` callback [src/dbg/commands/cmd-debug-control.cpp:188-190](), stops active animations via `_dbg_animatestop()` [src/dbg/commands/cmd-debug-control.cpp:197](), and calls TitanEngine's `StopDebug` [src/dbg/commands/cmd-debug-control.cpp:198]().

Sources: [src/dbg/debugger.cpp:114](), [src/dbg/commands/cmd-debug-control.cpp:67-198](), [src/dbg/debugger.h:35-46](), [src/dbg/debugger.h:127]()

---

## The Debug Loop and Event Handling

The core debug loop processes events dispatched by the Windows Debugging API wrapped through TitanEngine exports.

### Execution Control Flow
The following diagram illustrates the path from a user execution command down to the engine's event loop and UI state update:

**Execution Control Pipeline**
```mermaid
graph TD
    User["UserCommandRunOrStep"] --> Cmd["cbDebugRunInternal"]
    Cmd --> Sync["threadingLock"]
    Sync --> Loop["hDebugLoopThread"]
    Loop --> TE["TitanEngineDebugLoop"]
    TE --> Handler["cbGenericBreakpointOrCbStep"]
    Handler --> GUI["GuiSetDebugStateAsync"]
```
Sources: [src/dbg/commands/cmd-debug-control.cpp:46-65](), [src/dbg/debugger.cpp:114]()

### Debug Event Callbacks
x64dbg registers callback functions to handle specific CPU and debug exceptions:
* `cbStep`: Triggered after single-stepping operations [src/dbg/debugger.h:132]().
* `cbUserBreakpoint`: Triggered when an `INT3` software breakpoint is hit [src/dbg/debugger.h:137]().
* `cbMemoryBreakpoint`: Triggered by page guard or memory access violations [src/dbg/debugger.h:135]().
* `cbHardwareBreakpoint`: Triggered when a debug register (`DR0`-`DR3`) condition is met [src/dbg/debugger.h:136]().

Sources: [src/dbg/debugger.h:132-137]()

---

## Stepping and Tracing

x64dbg provides fine-grained control over execution through instruction stepping and conditional tracing pipelines.

### Stepping Logic
Stepping relies on TitanEngine functions wrapped by engine logic:
* **Wow64 Workaround**: `StepIntoWow64` [src/dbg/debugger.h:151]() handles transitions between 32-bit and 64-bit code on 64-bit Windows installations.
* **Party Filtering**: Stepping can be filtered by code "Party" (User vs. System modules). Functions like `StepIntoUser` and `StepIntoSystem` [src/dbg/debugger.h:153-154]() continue execution until the instruction pointer reaches a module matching the specified party.
* **INT3 Skipping**: If `bSkipInt3Stepping` is enabled [src/dbg/debugger.cpp:94](), the debugger can automatically swallow `EXCEPTION_BREAKPOINT` events caused by `INT3` instructions via `skipInt3Stepping` [src/dbg/commands/cmd-debug-control.cpp:33-44]().

### Tracing Pipeline
Tracing implements automated conditional execution where the debugger steps repeatedly until an expression evaluates to true or a maximum step count is reached:
1. **Condition Initialization**: `dbgsettracecondition` [src/dbg/debugger.cpp:138]() parses the user expression and sets up `traceState` [src/dbg/debugger.cpp:46]().
2. **Action Callbacks**: During each step, the engine logs data via `dbgsettracelog` [src/dbg/debugger.cpp:149-154]() or executes commands via `dbgsettracecmd` [src/dbg/debugger.cpp:156-161]().
3. **Beyond/Into Trace Record**: Specialized trace modes (e.g., `cbTraceIntoBeyondTraceRecordStep` [src/dbg/debugger.h:141]()) allow execution tracing until unexecuted code (absent from the `TraceRecord` bitmap) is encountered.

**Trace Entity Association**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Expr["ExpressionParser"]
        Log["LogTemplate"]
        Limit["MaxStepCounter"]
    end

    subgraph "CodeEntitySpace"
        traceState["TraceState traceState"]
        dbgtr["dbgsettracecondition"]
        trLog["dbgsettracelog"]
        trCmd["dbgsettracecmd"]
    end

    Expr --> dbgtr
    Log --> trLog
    Limit --> traceState
    Expr --> trCmd
```
Sources: [src/dbg/debugger.cpp:46](), [src/dbg/debugger.cpp:138-161](), [src/dbg/debugger.h:141-156](), [src/dbg/commands/cmd-debug-control.cpp:33-44](), [src/dbg/commands/cmd-tracing.cpp:13-40]()

**Stepping and Party Filtering Concept Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserParty["UserModuleFilter"]
        SystemParty["SystemModuleFilter"]
        Wow64Mode["Wow64TransitionMode"]
    end

    subgraph "CodeEntitySpace"
        StepUsr["StepIntoUser"]
        StepSys["StepIntoSystem"]
        StepW64["StepIntoWow64"]
    end

    UserParty --> StepUsr
    SystemParty --> StepSys
    Wow64Mode --> StepW64
```
Sources: [src/dbg/debugger.h:151-156]()

---

## Animation Subsystem

The animation subsystem allows commands to be executed repeatedly in an automated loop at fixed time intervals without blocking the main event loop or GUI thread.
* **Thread Management**: `dbganimatecommand` [src/dbg/animate.cpp:30-46]() spawns `animateThread` [src/dbg/animate.cpp:9-28]() when an animation command is provided, or stops it when passed `nullptr`.
* **Intervals**: `_dbg_setanimateinterval` [src/dbg/animate.cpp:48-51]() configures the delay (default 50 milliseconds) between command executions.

Sources: [src/dbg/animate.cpp:9-56](), [src/dbg/animate.h:1-10]()

---

## The Breakpoint Pipeline and `cbGenericBreakpoint`

When an exception or breakpoint trap occurs, the debugger executes a pipeline to determine whether execution should pause or continue.

| Stage | Function | Purpose |
| :--- | :--- | :--- |
| **Detection** | `cbUserBreakpoint` / `cbMemoryBreakpoint` | Initial trap intercepted from TitanEngine [src/dbg/debugger.h:135-137](). |
| **Pause** | `GuiSetDebugStateAsync` | Switches GUI state to `paused` if all conditions are met [src/dbg/debugger.h:94](). |
| **Update** | `DebugUpdateGui` | Refreshes registers, disassembly, dump, and stack views [src/dbg/debugger.h:86](). |

Sources: [src/dbg/debugger.h:86-94](), [src/dbg/debugger.h:135-137](), [src/dbg/commands/cmd-debug-control.cpp:46-181]()

---

## Execution History and Undo

x64dbg provides instruction-level undo functionality via the history context subsystem:
* **Recording**: `HistoryRecord` captures CPU register state and memory ranges about to be modified by the current instruction [src/dbg/commands/cmd-debug-control.cpp:49]().
* **Restoring**: `HistoryClear` clears the history [src/dbg/commands/cmd-debug-control.cpp:51]().

Sources: [src/dbg/commands/cmd-debug-control.cpp:49-51]()

---

## Helper Threads

The debugger engine maintains auxiliary background threads to handle periodic tasks without blocking the main debug loop:
* **memMapThread**: Periodically calls `MemUpdateMapAsync` and `ThreadUpdateWaitReasons` to keep memory and thread states synchronized [src/dbg/debugger.cpp:204-217]().
* **timeWastedCounterThread**: Tracks active debugging duration and persists the metric to settings [src/dbg/debugger.cpp:233-246]().
* **animateThread**: Executes commands iteratively at fixed time intervals for the animation feature [src/dbg/animate.cpp:9-28]().

Sources: [src/dbg/debugger.cpp:204-246](), [src/dbg/animate.cpp:9-28](), [src/dbg/animate.h:1-10]()

---

# Page: Breakpoint System

# Breakpoint System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/breakpoint.cpp](src/dbg/breakpoint.cpp)
- [src/dbg/breakpoint.h](src/dbg/breakpoint.h)
- [src/dbg/commands/cmd-breakpoint-control.cpp](src/dbg/commands/cmd-breakpoint-control.cpp)
- [src/gui/Src/Gui/BreakpointsView.cpp](src/gui/Src/Gui/BreakpointsView.cpp)
- [src/gui/Src/Gui/BreakpointsView.h](src/gui/Src/Gui/BreakpointsView.h)
- [src/gui/Src/Gui/EditBreakpointDialog.cpp](src/gui/Src/Gui/EditBreakpointDialog.cpp)
- [src/gui/Src/Gui/EditBreakpointDialog.h](src/gui/Src/Gui/EditBreakpointDialog.h)
- [src/gui/Src/Gui/EditBreakpointDialog.ui](src/gui/Src/Gui/EditBreakpointDialog.ui)
- [src/gui/Src/Utils/Breakpoints.cpp](src/gui/Src/Utils/Breakpoints.cpp)
- [src/gui/Src/Utils/Breakpoints.h](src/gui/Src/Utils/Breakpoints.h)
- [src/tests/membp/README.md](src/tests/membp/README.md)
- [src/tests/membp/target.cpp](src/tests/membp/target.cpp)
- [src/tests/membp/test.range-adjacent-allocations.txt](src/tests/membp/test.range-adjacent-allocations.txt)
- [src/tests/membp/test.range-delete.txt](src/tests/membp/test.range-delete.txt)
- [src/tests/membp/test.range-heap.txt](src/tests/membp/test.range-heap.txt)
- [src/tests/membp/test.range-large-32k-pages.txt](src/tests/membp/test.range-large-32k-pages.txt)
- [src/tests/membp/test.range-same-page-mixed-ignore-read.txt](src/tests/membp/test.range-same-page-mixed-ignore-read.txt)
- [src/tests/membp/test.range-same-page-mixed-ignore-write.txt](src/tests/membp/test.range-same-page-mixed-ignore-write.txt)
- [src/tests/membp/test.range-same-page-same-type.txt](src/tests/membp/test.range-same-page-same-type.txt)
- [src/tests/membp/test.range-shared-boundary-type-isolation.txt](src/tests/membp/test.range-shared-boundary-type-isolation.txt)
- [src/tests/script_run_exit/target.cpp](src/tests/script_run_exit/target.cpp)
- [src/tests/scriptcmd_call/target.cpp](src/tests/scriptcmd_call/target.cpp)

</details>



## Purpose and Scope

This page provides full technical documentation for the x64dbg breakpoint subsystem (`src/dbg/breakpoint.cpp`, `src/dbg/breakpoint.h`, and `src/dbg/commands/cmd-breakpoint-control.cpp`). It covers all breakpoint types (software `INT3`, hardware `DRx`, memory page protection, DLL loading, and structured exceptions), their internal data structures, conditional expression logic, fast-resume optimizations, GUI editing mechanisms, and the programmatic command and field reference APIs.

Sources: [src/dbg/breakpoint.cpp:1-5](), [src/dbg/breakpoint.h:1-100](), [src/dbg/commands/cmd-breakpoint-control.cpp:1-5]()

## Breakpoint Types and Data Structures

x64dbg categorizes breakpoints using the `BP_TYPE` enumeration [src/dbg/breakpoint.h:17-24]().

| Type | Code Identifier | Implementation Mechanism |
| :--- | :--- | :--- |
| **Software** | `BPNORMAL` | Replaces target instruction bytes with `INT3` (`0xCC`), `UD2`, or Long `INT3` [src/dbg/commands/cmd-breakpoint-control.cpp:99-103](). |
| **Hardware** | `BPHARDWARE` | Utilizes CPU Debug Registers (`DR0`-`DR3`) via TitanEngine [src/dbg/breakpoint.h:9-15](). |
| **Memory** | `BPMEMORY` | Uses page protection flags (such as `PAGE_GUARD`) to trigger access exceptions [src/dbg/breakpoint.cpp:57-78](). |
| **DLL/Library** | `BPDLL` | Logical breakpoint triggered on module load events [src/dbg/breakpoint.h:22](). |
| **Exception** | `BPEXCEPTION` | Logical breakpoint triggered on specific structured exception codes [src/dbg/breakpoint.h:23](). |

### The `BREAKPOINT` Structure
All breakpoint instances are represented by the `BREAKPOINT` structure [src/dbg/breakpoint.h:26-47](), which maintains metadata such as RVAs, original instruction bytes, hit counters, and condition strings:
*   **Address/Module**: Breakpoints store an RVA relative to their module base (`module` and `addr`) [src/dbg/breakpoint.h:28](), allowing persistence across sessions despite ASLR [src/dbg/breakpoint.cpp:154-164]().
*   **Conditions**: String expressions for `breakCondition`, `logCondition`, and `commandCondition` [src/dbg/breakpoint.h:38-42]().
*   **Execution Flags**: Flags such as `enabled`, `singleshoot`, `active`, `silent`, and `fastResume` [src/dbg/breakpoint.h:29-35](), [src/dbg/breakpoint.h:45]().

### Breakpoint Storage and Lookup
Breakpoints are stored globally in a `std::map<BreakpointKey, BREAKPOINT>` named `breakpoints`, keyed by a `BreakpointKey` pair (`BP_TYPE` and module hash/address) [src/dbg/breakpoint.cpp:16-17](). The function `BpGetList` enumerates these entries, converting RVAs back to absolute virtual addresses and verifying activation status via `setBpActive` [src/dbg/breakpoint.cpp:32-55](), [src/dbg/breakpoint.cpp:102-127]().

Sources: [src/dbg/breakpoint.h:17-47](), [src/dbg/breakpoint.cpp:16-127](), [src/dbg/commands/cmd-breakpoint-control.cpp:99-103]()

## Breakpoint Exception Handling and Data Flow

When a debug event occurs in the underlying loop, TitanEngine routes exceptions through the breakpoint subsystem to evaluate user actions.

### Breakpoint Exception Handling Flow
Title: "Breakpoint Exception Handling Flow"
```mermaid
graph TD
    A["DebugLoop"] -- "Exception/Event" --> B["cbGenericBreakpoint"]
    B -- "Software BP" --> C["cbUserBreakpoint"]
    B -- "Hardware BP" --> D["cbHardwareBreakpoint"]
    B -- "Memory BP" --> E["cbMemoryBreakpoint"]
    B -- "DLL Load" --> F["cbDebugLoadLibBPX"]
    
    C & D & E & F --> G["BpInfoFromAddr"]
    G --> H{"Evaluate Conditions"}
    
    H -- "Log Condition == true" --> I["Format & Print Log"]
    H -- "Command Condition == true" --> J["Execute Command"]
    H -- "Break Condition == true" --> K["Pause Debugger"]
    H -- "Fast Resume == true" --> L["Silent Step & Resume"]
```
Sources: [src/dbg/breakpoint.cpp:80-100](), [src/dbg/breakpoint.h:17-24]()

## Conditional Logic, Fast Resume, and GUI Editing

Breakpoints support expression-driven conditional logic evaluated through the expression engine.

### Evaluation Pipeline
1.  **Break Condition**: If `breakCondition` evaluates to non-zero, execution halts [src/dbg/breakpoint.h:38]().
2.  **Log Condition & Log Text**: If `logCondition` holds true, the debugger formats `logText` and prints it or writes it to `logFile` [src/dbg/breakpoint.h:39-43](). Logging files are tracked via `breakpointLogFiles` with reference counting [src/dbg/breakpoint.cpp:19-30]().
3.  **Command Condition & Command Text**: If `commandCondition` is met, the associated script command (`commandText`) executes [src/dbg/breakpoint.h:41-42]().

### Fast Resume Optimization
When a breakpoint hits frequently (e.g., inside tight loops) and only requires logging or command execution without pausing, `fastResume` allows the debugger to bypass full GUI, script, and plugin event notification overhead, resuming execution silently [src/dbg/breakpoint.h:45]().

### GUI Editing (`EditBreakpointDialog`)
Users can modify breakpoint parameters via `EditBreakpointDialog` [src/gui/Src/Gui/EditBreakpointDialog.cpp:9-51](). The dialog provides live expression validation: `onExpressionChanged` and `updateExpressionStyle` test whether conditional expressions are valid using `DbgIsValidExpression`, highlighting input fields green on success or red on syntax error [src/gui/Src/Gui/EditBreakpointDialog.cpp:114-135]().

Sources: [src/dbg/breakpoint.h:38-45](), [src/dbg/breakpoint.cpp:19-30]()

## Hardware and Memory Breakpoints

### Hardware Breakpoints (DRx)
Hardware breakpoints use processor debug registers `DR0`-`DR3`. Macro functions handle bit-field manipulation inside `titantype` [src/dbg/breakpoint.h:9-15]():
*   `TITANSETDRX` / `TITANGETDRX`: Manage register indexing [src/dbg/breakpoint.h:9-10]().
*   `TITANSETTYPE` / `TITANGETTYPE`: Encode access modes (execute, write, read/write) [src/dbg/breakpoint.h:12-13]().
*   `TITANSETSIZE` / `TITANGETSIZE`: Encode data size widths [src/dbg/breakpoint.h:14-15]().

### Memory Breakpoints and Range Testing
Memory breakpoints track page accessibility.
*   **Range Lookup**: `findMemoryBreakpoint` uses `breakpoints.upper_bound` to locate overlapping memory ranges in the global map [src/dbg/breakpoint.cpp:57-78]().
*   **Validation**: `setBpActive` ensures memory breakpoints are validated against valid read pointers [src/dbg/breakpoint.cpp:32-55]().
*   **Test Fixtures**: Comprehensive memory breakpoint regression tests (`membp`, `bpmrange`) validate exact range installation, multi-page boundary spanning, access-type isolation, and repeated hits [src/tests/membp/README.md:1-93](). The `target.cpp` executable provides various sequences like `ReadSequence`, `WriteSequence`, `ExecSequence`, and `CrossPageReadSequence` to test different access types and memory layouts [src/tests/membp/target.cpp:24-178](). Tests cover scenarios such as heap allocations (`test.range-heap.txt` [src/tests/membp/test.range-heap.txt:9-10]()), deletion (`test.range-delete.txt` [src/tests/membp/test.range-delete.txt:7-8]()), and mixed access types on the same page (`test.range-same-page-mixed-ignore-write.txt` [src/tests/membp/test.range-same-page-mixed-ignore-write.txt:6-7]()).

Sources: [src/dbg/breakpoint.h:9-15](), [src/dbg/breakpoint.cpp:32-78](), [src/tests/membp/README.md:1-93](), [src/tests/membp/target.cpp:24-178](), [src/tests/membp/test.range-heap.txt:9-10](), [src/tests/membp/test.range-delete.txt:7-8](), [src/tests/membp/test.range-same-page-mixed-ignore-write.txt:6-7]()

## Breakpoint Command and Field API

The debugger engine provides command handlers and a structured field reference API (`BP_REF`) for programmatic inspection and modification [src/dbg/breakpoint.h:87-100]().

### Command API Handlers
*   `cbDebugSetBPX`: Registers software breakpoints (`bp` command) [src/dbg/commands/cmd-breakpoint-control.cpp:65-145](). This command supports specifying breakpoint types like `ss` (singleshoot), `long` (long INT3), or `ud2` [src/dbg/commands/cmd-breakpoint-control.cpp:92-104]().
*   `cbDebugDeleteBPX`: Deletes breakpoints by name or address (`bc` command) [src/dbg/commands/cmd-breakpoint-control.cpp:147-204](). It can delete all breakpoints if no arguments are provided [src/dbg/commands/cmd-breakpoint-control.cpp:149-163]().
*   `cbEnableAllBreakpoints`: Enables all normal breakpoints [src/dbg/commands/cmd-breakpoint-control.cpp:26-44]().
*   `cbDisableAllBreakpoints`: Disables all normal breakpoints [src/dbg/commands/cmd-breakpoint-control.cpp:46-62]().

### Reference-Based Field API
Functions like `BpGetFieldNumber`, `BpSetFieldNumber`, `BpGetFieldText`, and `BpSetFieldText` operate on `BP_REF` handles, abstracting direct structure modifications for plugins and scripts [src/dbg/breakpoint.h:96-100]().

Sources: [src/dbg/breakpoint.h:87-100](), [src/dbg/commands/cmd-breakpoint-control.cpp:26-204]()

## Code Entity Mapping

The following diagrams illustrate the mapping between conceptual breakpoint operations and their underlying C++ classes, structs, and source files.

### Breakpoint System Class Structure
Title: "Breakpoint System Class Structure"
```mermaid
classDiagram
    class BREAKPOINT {
        +duint addr
        +string module
        +string breakCondition
        +uint32 hitcount
        +BP_TYPE type
        +bool fastResume
    }
    
    class BreakpointManager {
        <<breakpoint.cpp>>
        +BpNew()
        +BpGet()
        +BpInfoFromAddr()
        +setBpActive()
    }
    
    class BreakpointKey {
        +BP_TYPE first
        +duint second
    }

    class CommandHandlers {
        <<cmd-breakpoint-control.cpp>>
        +cbDebugSetBPX()
        +cbDebugDeleteBPX()
        +cbEnableAllBreakpoints()
        +cbDeleteAllBreakpoints()
    }

    BreakpointManager -- BREAKPOINT : "manages"
    BreakpointManager -- BreakpointKey : "uses_as_key"
    CommandHandlers ..> BreakpointManager : "invokes"
```
Sources: [src/dbg/breakpoint.h:17-47](), [src/dbg/breakpoint.cpp:16-100](), [src/dbg/commands/cmd-breakpoint-control.cpp:9-62]()

### Natural Language to Code Entity Mapping
Title: "Natural Language to Code Entity Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    BP["Software Breakpoint"]
    HBP["Hardware Breakpoint"]
    MBP["Memory Breakpoint"]
    COND["Condition"]
    end

    subgraph "CodeEntitySpace"
    BPN["BPNORMAL (BP_TYPE)"]
    BPH["BPHARDWARE (BP_TYPE)"]
    BPM["BPMEMORY (BP_TYPE)"]
    EVAL["BREAKPOINT::breakCondition"]
    TITAN_BP["SetBPX (debugger.h)"]
    TITAN_HW["SetHardwareBreakpoint (TitanEngine)"]
    TITAN_MEM["SetMemoryBPXEx (debugger.h)"]
    end

    BP --> BPN
    HBP --> BPH
    MBP --> BPM
    COND --> EVAL
    BPN --> TITAN_BP
    HBP --> TITAN_HW
    BPM --> TITAN_MEM
```
Sources: [src/dbg/breakpoint.h:17-47](), [src/dbg/breakpoint.cpp:32-100]()

---

# Page: Memory, Modules, and Symbols

# Memory, Modules, and Symbols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/_scriptapi_argument.cpp](src/dbg/_scriptapi_argument.cpp)
- [src/dbg/_scriptapi_memory.cpp](src/dbg/_scriptapi_memory.cpp)
- [src/dbg/_scriptapi_memory.h](src/dbg/_scriptapi_memory.h)
- [src/dbg/addrinfo.cpp](src/dbg/addrinfo.cpp)
- [src/dbg/addrinfo.h](src/dbg/addrinfo.h)
- [src/dbg/analysis/FunctionPass.cpp](src/dbg/analysis/FunctionPass.cpp)
- [src/dbg/argument.cpp](src/dbg/argument.cpp)
- [src/dbg/argument.h](src/dbg/argument.h)
- [src/dbg/assemble.cpp](src/dbg/assemble.cpp)
- [src/dbg/assemble.h](src/dbg/assemble.h)
- [src/dbg/bookmark.cpp](src/dbg/bookmark.cpp)
- [src/dbg/bookmark.h](src/dbg/bookmark.h)
- [src/dbg/comment.cpp](src/dbg/comment.cpp)
- [src/dbg/comment.h](src/dbg/comment.h)
- [src/dbg/database_cb_batcher.cpp](src/dbg/database_cb_batcher.cpp)
- [src/dbg/database_cb_batcher.h](src/dbg/database_cb_batcher.h)
- [src/dbg/function.cpp](src/dbg/function.cpp)
- [src/dbg/function.h](src/dbg/function.h)
- [src/dbg/label.cpp](src/dbg/label.cpp)
- [src/dbg/label.h](src/dbg/label.h)
- [src/dbg/loop.cpp](src/dbg/loop.cpp)
- [src/dbg/memory.cpp](src/dbg/memory.cpp)
- [src/dbg/memory.h](src/dbg/memory.h)
- [src/dbg/module.cpp](src/dbg/module.cpp)
- [src/dbg/module.h](src/dbg/module.h)
- [src/dbg/msdia/dia2.h](src/dbg/msdia/dia2.h)
- [src/dbg/patches.cpp](src/dbg/patches.cpp)
- [src/dbg/pdbdiafile.cpp](src/dbg/pdbdiafile.cpp)
- [src/dbg/pdbdiafile.h](src/dbg/pdbdiafile.h)
- [src/dbg/pdbdiatypes.h](src/dbg/pdbdiatypes.h)
- [src/dbg/serializablemap.h](src/dbg/serializablemap.h)
- [src/dbg/symbolinfo.cpp](src/dbg/symbolinfo.cpp)
- [src/dbg/symbolinfo.h](src/dbg/symbolinfo.h)
- [src/dbg/symbolsourcebase.cpp](src/dbg/symbolsourcebase.cpp)
- [src/dbg/symbolsourcebase.h](src/dbg/symbolsourcebase.h)
- [src/dbg/symbolsourcedia.cpp](src/dbg/symbolsourcedia.cpp)
- [src/dbg/symbolsourcedia.h](src/dbg/symbolsourcedia.h)
- [src/tests/database_callbacks/README.md](src/tests/database_callbacks/README.md)
- [src/tests/database_callbacks/plugin.cpp](src/tests/database_callbacks/plugin.cpp)
- [src/tests/database_callbacks/test.comment-reentrant.txt](src/tests/database_callbacks/test.comment-reentrant.txt)

</details>



This wiki page provides a comprehensive technical reference for process memory management, module tracking, symbol resolution (PDB/DIA), address information lookup, and the user-defined metadata database (labels, comments, bookmarks, functions, loops) backed by `SerializableTMap` and `DbCallbackBatcher` in x64dbg (`src/dbg`).

Sources: [src/dbg/memory.cpp:1-15](), [src/dbg/module.cpp:1-18](), [src/dbg/symbolinfo.cpp:1-15]()

---

## Process Memory Management

Process memory management in x64dbg tracks the virtual address space of the debuggee, queries memory attributes, and coordinates read, write, and patch interactions. The debugger engine relies on Windows memory APIs like `VirtualQueryEx` to inspect page states and protection attributes [src/dbg/memory.cpp:55-56]().

### Memory Mapping and Paging
- **Querying**: `QueryMemPages` enumerates committed and reserved memory regions starting from the system minimum application address [src/dbg/memory.cpp:42-58](). The results are stored in a `std::vector<MEMPAGE>` [src/dbg/memory.cpp:38]().
- **Allocation Bases**: Pages are grouped by allocation base unless `bListAllPages` is forced [src/dbg/memory.cpp:62-64]().
- **Mapping Information**: The engine resolves module names via `ModNameFromAddr` [src/dbg/memory.cpp:79]() or checks mapped files using `GetMappedFileNameW` [src/dbg/memory.cpp:83-85]().
- **PE Sections**: `ProcessFileSections` analyzes PE section alignments based on `OptionalHeader.SectionAlignment` to ensure accurate disassembly and memory dump boundaries [src/dbg/memory.cpp:118-180]().

### Read, Write, and Canonical Validation
- `MemRead` and `MemWrite` manage virtual memory transfers across process boundaries.
- `MemPatch` tracks patches while updating breakpoint states.
- `MemIsCanonicalAddress` validates whether an address conforms to architectural constraints [src/dbg/module.cpp:52-53]().

### Diagram: Memory Information Ingestion
The following diagram illustrates how raw operating system memory structures are queried via `VirtualQueryEx` and ingested into internal engine caches like `memoryPages`.

**Memory Information Ingestion**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        OS["OS_Memory_Query_System"]
        FileMap["Mapped_Files"]
    end

    subgraph "Code_Entity_Space"
        VirtualQueryEx["VirtualQueryEx"]
        GetMappedFileNameW["GetMappedFileNameW"]
        MEMPAGE["MEMPAGE_Struct"]
        QueryMemPages["QueryMemPages()"]
        ProcessFileSections["ProcessFileSections()"]
    end

    OS -->|MEMORY_BASIC_INFORMATION| VirtualQueryEx
    FileMap -->|HANDLE| GetMappedFileNameW
    VirtualQueryEx -->|Populate| MEMPAGE
    GetMappedFileNameW -->|Path Info| MEMPAGE
    QueryMemPages -->|Collects MEMPAGEs| MEMPAGE
    ProcessFileSections -->|Analyzes PE Sections| MEMPAGE
```
Sources: [src/dbg/memory.cpp:36-116](), [src/dbg/memory.h:1-50]()

---

## Module Tracking

The debugger tracks loaded DLLs and EXEs using the `MODINFO` structure [src/dbg/module.h:71-138](). Loaded modules are stored in a global map `modinfo` indexed by address ranges [src/dbg/module.cpp:18-19]().

### Module Identification and PE Parsing
- **Hashing**: `MurmurHash` generates unique hash keys (`modhash`) for module names, allowing user database entries to survive ASLR re-allocations [src/dbg/module.cpp:6-7](), [src/dbg/module.cpp:151]().
- **PE Headers**: `ModImageNtHeaders` validates and parses NT headers as a robust fallback for `RtlImageNtHeaderEx` [src/dbg/module.cpp:24-66]().
- **Address Translation**: `ModRvaToOffset` and `ModOffsetToRva` convert between virtual RVAs and file offsets, accommodating low-alignment PE files [src/dbg/module.cpp:100-179]().
- **Exports and Imports**: Export tables, ordinals, and forwarded symbols are processed via internal table lookups [src/dbg/symbolinfo.cpp:48-143]().

### Module Data Structure (`MODINFO`)
| Field | Type | Description |
| :--- | :--- | :--- |
| `base` | `duint` | Module load address in the debuggee [src/dbg/module.h:73]() |
| `size` | `duint` | Virtual size of the module [src/dbg/module.h:74]() |
| `hash` | `duint` | MurmurHash of the module name [src/dbg/module.h:75]() |
| `headers` | `PIMAGE_NT_HEADERS` | Pointer to parsed PE headers. Always use `HEADER_FIELD()` to access `OptionalHeader` values [src/dbg/module.h:83]() |
| `sections` | `std::vector<MODSECTIONINFO>` | PE section headers and ranges [src/dbg/module.h:85]() |
| `exports` | `std::vector<MODEXPORT>` | Exported functions and ordinals [src/dbg/module.h:97]() |
| `imports` | `std::vector<MODIMPORT>` | Imported functions and IAT entries [src/dbg/module.h:103]() |
| `symbols` | `SymbolSourceBase*` | PDB/DIA symbol source handler [src/dbg/module.h:106]() |

Sources: [src/dbg/module.cpp:18-190](), [src/dbg/module.h:71-138]()

---

## Symbols and PDB Integration

Symbol resolution relies on the Debug Interface Access (DIA) SDK through `SymbolSourceDIA` and `PDBDiaFile` [src/dbg/pdbdiafile.cpp:63-140](), [src/dbg/symbolsourcedia.cpp:45-70](). Asynchronous loading is managed via dedicated background threads (`SymbolsThread` and `SourceLinesThread`) [src/dbg/symbolsourcedia.cpp:33-68]().

### PDB Loading and Validation
1. **Validation**: The engine compares PDB GUID, Signature, and Age against the module's debug directory [src/dbg/module.h:109]().
2. **DIA Interfaces**: COM-based objects (`IDiaDataSource`, `IDiaSession`) query symbols and line numbers [src/dbg/pdbdiafile.cpp:63-140]().
3. **Enumeration**: `SymEnum` acts as a unified iterator over PDB symbols, export directories, and import tables within specified RVA boundaries [src/dbg/symbolinfo.cpp:26-146]().

### Diagram: Symbol Resolution Pipeline

**Symbol Resolution Pipeline**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PDBFile["PDB_Symbol_Files"]
        DIASDK["Microsoft_DIA_SDK"]
    end

    subgraph "Code_Entity_Space"
        PDBDiaFile["PDBDiaFile"]
        SymbolSourceDIA["SymbolSourceDIA"]
        MODINFO["MODINFO"]
        SymEnum["SymEnum"]
        SymDownloadSymbol["SymDownloadSymbol()"]
    end

    PDBFile -->|Load| PDBDiaFile
    DIASDK -->|COM_API| PDBDiaFile
    PDBDiaFile -->|Query_Symbols| SymbolSourceDIA
    SymbolSourceDIA -->|Bind_Data| MODINFO
    MODINFO -->|Enumerate_Range| SymEnum
    SymDownloadSymbol -->|Initiates Download| SymbolSourceDIA
```
Sources: [src/dbg/pdbdiafile.cpp:63-140](), [src/dbg/symbolinfo.cpp:26-146](), [src/symbolsourcedia.cpp:33-70]()

---

## User Database, Serializable Maps, and Callbacks

x64dbg maintains user annotations (labels, comments, bookmarks, functions, loops) using a template-based serializable container framework.

### Serializable Maps (`SerializableTMap`)
- **`JSONWrapper`**: Base class providing serialization helpers (`setHex`, `getHex`, `setString`, `getString`, `setBool`, `getBool`) for Jansson JSON objects [src/dbg/serializablemap.h:13-100]().
- **`SerializableTMap`**: Implements thread-safe additions, lookups, and deletions protected by section locks (`TLock`) [src/dbg/serializablemap.h:102-270](). It uses a `std::map` internally for storage [src/dbg/serializablemap.h:134]().
- **Entities**:
  - **Labels**: Managed by `Labels` (an `AddrInfoHashMap` which inherits from `SerializableTMap`) and `tempLabels` (an `std::unordered_map`), supporting prefix search and persistence [src/dbg/label.cpp:39-40](). `LabelSet` handles adding both persistent and temporary labels [src/dbg/label.cpp:43-64]().
  - **Comments**: Textual notes attached to addresses.
  - **Bookmarks**: Flagged execution or memory addresses.
  - **Functions / Loops**: Bounded region metadata (`LOOPSINFO`, `DepthModuleRange`) [src/dbg/loop.cpp:10-22](). `LoopAdd` handles adding new loop information, including parent linking and depth calculation [src/dbg/loop.cpp:32-138]().

### Database Batching (`DbCallbackBatcher`)
The `DbCallbackBatcher` class batch-processes database operations (`DbOperation`) to prevent redundant plugin callback overhead during bulk loads or script executions [src/dbg/database_cb_batcher.cpp:6-117]().
- Reentrant operations are queued and flushed iteratively [src/dbg/database_cb_batcher.cpp:86-117]().
- Dispatches `CB_DBOPERATION` and `CB_DBLOADOPERATION` plugin notifications [src/dbg/database_cb_batcher.cpp:32-56]().
- Strings associated with operations (like comments and labels) are managed internally by the batcher to ensure their lifetime during the callback [src/dbg/database_cb_batcher.cpp:66-75]().

### Diagram: User Database Management
This diagram illustrates the flow of user-defined data, its serialization, and how it interacts with the plugin callback system.

**User Database Management**
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        UserAction["User_Action_LabelSet"]
        SerializableTMap["SerializableTMap"]
        JSONWrapper["JSONWrapper"]
        DbCallbackBatcher["DbCallbackBatcher"]
        PluginCallback["Plugin_Callbacks"]
        JanssonJSON["Jansson_JSON_Objects"]
        Labels["Labels"]
        Loops["loops"]
    end

    UserAction -->|Add/Delete Value| SerializableTMap
    SerializableTMap -->|Populate DbOperation| DbCallbackBatcher
    DbCallbackBatcher -->|Batch Operations| PluginCallback
    SerializableTMap -->|Save/Load Value| JSONWrapper
    JSONWrapper -->|Read/Write JSON| JanssonJSON

    Labels --|> SerializableTMap
    Loops --|> SerializableTMap
    Labels -->|Manages LABELSINFO| UserAction
    Loops -->|Manages LOOPSINFO| UserAction
    DbCallbackBatcher -->|Manages string lifetimes| DbCallbackBatcher
```
Sources: [src/dbg/serializablemap.h:12-270](), [src/dbg/label.cpp:42-179](), [src/dbg/loop.cpp:32-138](), [src/dbg/database_cb_batcher.cpp:6-117](), [src/tests/database_callbacks/plugin.cpp:133-185]()

---

# Page: Threads, Handles, and OS Interaction

# Threads, Handles, and OS Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/commands/thread-control/switchthread.md](docs/commands/thread-control/switchthread.md)
- [src/dbg/commandline.cpp](src/dbg/commandline.cpp)
- [src/dbg/commandline.h](src/dbg/commandline.h)
- [src/dbg/commands/cmd-debug-control.h](src/dbg/commands/cmd-debug-control.h)
- [src/dbg/commands/cmd-plugins.cpp](src/dbg/commands/cmd-plugins.cpp)
- [src/dbg/commands/cmd-plugins.h](src/dbg/commands/cmd-plugins.h)
- [src/dbg/commands/cmd-thread-control.cpp](src/dbg/commands/cmd-thread-control.cpp)
- [src/dbg/commands/cmd-watch-control.cpp](src/dbg/commands/cmd-watch-control.cpp)
- [src/dbg/commands/cmd-watch-control.h](src/dbg/commands/cmd-watch-control.h)
- [src/dbg/exhandlerinfo.cpp](src/dbg/exhandlerinfo.cpp)
- [src/dbg/exhandlerinfo.h](src/dbg/exhandlerinfo.h)
- [src/dbg/handles.cpp](src/dbg/handles.cpp)
- [src/dbg/handles.h](src/dbg/handles.h)
- [src/dbg/historycontext.cpp](src/dbg/historycontext.cpp)
- [src/dbg/historycontext.h](src/dbg/historycontext.h)
- [src/dbg/jit.cpp](src/dbg/jit.cpp)
- [src/dbg/jit.h](src/dbg/jit.h)
- [src/dbg/ntdll/ntdll.h](src/dbg/ntdll/ntdll.h)
- [src/dbg/taskthread.h](src/dbg/taskthread.h)
- [src/dbg/tcpconnections.cpp](src/dbg/tcpconnections.cpp)
- [src/dbg/thread.cpp](src/dbg/thread.cpp)
- [src/dbg/thread.h](src/dbg/thread.h)
- [src/dbg/threading.cpp](src/dbg/threading.cpp)
- [src/dbg/threading.h](src/dbg/threading.h)
- [src/dbg/watch.cpp](src/dbg/watch.cpp)
- [src/dbg/watch.h](src/dbg/watch.h)
- [src/gui/Src/Gui/HandlesView.cpp](src/gui/Src/Gui/HandlesView.cpp)
- [src/gui/Src/Gui/HandlesView.h](src/gui/Src/Gui/HandlesView.h)
- [src/tests/attach_pause/README.md](src/tests/attach_pause/README.md)
- [src/tests/attach_pause/driver.py](src/tests/attach_pause/driver.py)
- [src/tests/attach_pause/target.cpp](src/tests/attach_pause/target.cpp)
- [src/tests/attach_pause/test.breakin.txt](src/tests/attach_pause/test.breakin.txt)
- [src/tests/attach_pause/test.txt](src/tests/attach_pause/test.txt)

</details>



## Purpose and Scope

This page details how x64dbg manages execution units (threads), inspects system resources (handles, windows, TCP connections, and token privileges), coordinates concurrency via synchronization primitives (`SectionLocker` and `TaskThread_`), inspects exception handlers (SEH, VEH, VCH, and top-level filters), and interacts with the Windows operating system through documented and undocumented NT APIs (`ntdll/ntdll.h`).

Sources: `[src/dbg/thread.cpp:1-208]`, `[src/dbg/threading.h:1-242]`, `[src/dbg/ntdll/ntdll.h:1-262]`

---

## Thread Management

The debugger engine tracks target threads using a global `threadList` map and `threadWaitReasons` lookup table defined in `[src/dbg/thread.cpp:12-13]()`. Thread lifecycle events are intercepted from ecosystem debug loops to maintain an accurate view of the target process execution state.

### Thread Lifecycle and Metadata

When a thread is created, `ThreadCreate` parses `CREATE_THREAD_DEBUG_INFO` and populates a `THREADINFO` structure `[src/dbg/thread.cpp:15-49]()`. It queries thread descriptions via `GetThreadDescription` on supported Windows versions `[src/dbg/thread.cpp:26-38]()`.

*   **Thread Count & List:** `ThreadGetCount` and `ThreadGetList` convert the internal C++ `std::unordered_map` into C-compatible structures for the Bridge and GUI layers `[src/dbg/thread.cpp:79-148]()`.
*   **TEB/TIB Access:** `ThreadGetTib` and `ThreadGetTeb` read the Thread Environment Block (`TEB`) and Thread Information Block (`NT_TIB`) using `MemReadUnsafe` `[src/dbg/thread.cpp:177-190]()`.
*   **Suspend Counts & Priorities:** Queried via `NtQueryInformationThread` using `ThreadSuspendCount` and standard process APIs `[src/dbg/thread.cpp:192-203]`, `[src/dbg/thread.h:18-19]()`.
*   **Thread Control Commands:** Commands manipulate target threads via remote thread creation or direct handle operations `[src/dbg/commands/cmd-thread-control.cpp:11-152]()`.

#### Diagram: Thread Creation and Registration Flow
```mermaid
graph TD
    Event["CREATE_THREAD_DEBUG_INFO"] --> ThreadCreate["ThreadCreate(CREATE_THREAD_DEBUG_INFO* CreateThread)"]
    ThreadCreate --> LockThreads["EXCLUSIVE_ACQUIRE(LockThreads)"]
    LockThreads --> Emplace["threadList.emplace(DWORD ThreadId, THREADINFO curInfo)"]
    Emplace --> GuiUpdate["GuiUpdateThreadView()"]
    
    subgraph "Code Entity Space"
        ThreadCreate
        LockThreads
        Emplace
        GuiUpdate
    end
```
Sources: `[src/dbg/thread.cpp:12-49]()`, `[src/dbg/commands/cmd-thread-control.cpp:11-152]`, `[src/dbg/thread.h:1-33]`

### Thread Synchronization (`SectionLocker`)

x64dbg uses a custom `SectionLocker` abstraction backed by Slim Reader/Writer (SRW) locks (`SectionLockerGlobal`) to coordinate concurrent engine operations across multiple threads `[src/dbg/threading.h:24-226]()`.

| Lock Identifier | Protected Resource / Subsystem |
| :--- | :--- |
| `LockThreads` | `threadList` and `threadWaitReasons` maps `[src/dbg/thread.cpp:43]` |
| `LockHandleCache` | Global handle name and type caches `[src/dbg/handles.cpp:65]` |
| `LockCmdLine` | Debuggee command line buffer `[src/dbg/commandline.cpp:86]` |
| `LockSehCache` | SEH chain information cache `[src/dbg/threading.h:59]` |
| `LockWatch` | Watch expressions map `[src/dbg/watch.cpp:147]` |

Sources: `[src/dbg/threading.h:37-84]()`, `[src/dbg/threading.cpp:52-76]`, `[src/dbg/thread.cpp:43]`, `[src/dbg/handles.cpp:65]`, `[src/dbg/commandline.cpp:86]`, `[src/dbg/watch.cpp:147]`

---

## Handle and System Resource Enumeration

x64dbg inspects handles, windows, TCP endpoints, and token privileges inside the debuggee process via `HandlesView` and underlying engine routines.

### Handle Enumeration and Querying

Handle tracking relies on system-wide queries filtered by the target process ID `[src/dbg/handles.cpp:44-82]()`:
1.  **Type Discovery:** `HandleTypesEnum` queries `ObjectTypesInformation` via `NtQueryObject` to resolve type indices to string names `[src/dbg/handles.cpp:13-41]()`.
2.  **Name Resolution:** `HandlesGetName` duplicates target handles locally using `DuplicateHandle` and queries `ObjectNameInformation` `[src/dbg/handles.cpp:108-132]()`.
3.  **Process/Thread Mapping:** Handles pointing to processes or threads resolve to concrete PIDs and TIDs with descriptive names `[src/dbg/handles.cpp:135-175]()`.

#### Diagram: Handle and Object Information Query Pipeline
```mermaid
graph LR
    SysInfo["NtQuerySystemInformation"] --> HandlesEnum["HandlesEnum()"]
    HandlesEnum --> HandlesTable["StdSearchListView mHandlesTable"]
    NtObj["NtQueryObject"] --> HandlesGetName["HandlesGetName()"]
    HandlesGetName --> HandlesTable
    Gui["HandlesView"] --> HandlesTable
    
    subgraph "Code Entity Space"
        HandlesEnum
        HandlesGetName
        HandlesTable
    end
```
Sources: `[src/dbg/handles.cpp:13-175]()`, `[src/gui/Src/Gui/HandlesView.cpp:16-90]`

### GUI Views for System Resources

The `HandlesView` widget manages multiple tabs presenting target resources `[src/gui/Src/Gui/HandlesView.cpp:16-90]()`:
*   **Handles:** Displayed in `mHandlesTable`, listing object types, numbers, handles, access masks, and names `[src/gui/Src/Gui/HandlesView.cpp:19-30]()`.
*   **Windows:** Displayed in `mWindowsTable`, enumerating window titles, classes, threads, styles, and dimensions `[src/gui/Src/Gui/HandlesView.cpp:36-53]()`.
*   **TCP Connections:** Displayed in `mTcpConnectionsTable`, tracking remote/local addresses and connection states `[src/gui/Src/Gui/HandlesView.cpp:55-63]()`.
*   **Privileges:** Displayed in `mPrivilegesTable` for token privilege inspection and state toggling `[src/gui/Src/Gui/HandlesView.cpp:75-82]()`.

Sources: `[src/gui/Src/Gui/HandlesView.cpp:16-90]()`, `[src/gui/Src/Gui/HandlesView.h:14-71]`

---

## Exception Handler Inspection and JIT Registration

The debugger inspects structured exception handling (SEH) chains, vectored handlers, and Just-In-Time (JIT) debugging registrations to assist in crash analysis.

*   **Exception Handler Retrieval:** `ExHandlerGetInfo` dispatches requests based on `EX_HANDLER_TYPE` to retrieve handler addresses into entry vectors `[src/dbg/exhandlerinfo.cpp:23-41]()`.
*   **SEH Chain Inspection:** `ExHandlerGetSEH` walks the linked exception registration records (`EXCEPTION_REGISTRATION_RECORD`) starting from `NtTib.ExceptionList` accessed via `ThreadGetTib` `[src/dbg/exhandlerinfo.cpp:63-85]()`.
*   **VEH and VCH Resolution:** `ExHandlerGetVEH` and `ExHandlerGetVCH` traverse internal NT structures such as `RtlpCalloutEntryList` and `LdrpVectorHandlerList`, decoding pointers using `MemDecodePointer` `[src/dbg/exhandlerinfo.cpp:94-184]()`.
*   **Unhandled Exception Filter:** `ExHandlerGetUnhandled` reads `BasepCurrentTopLevelFilter` pointers from the debuggee address space `[src/dbg/exhandlerinfo.cpp:187-208]()`.
*   **JIT Registration:** JIT debugger configuration is managed by checking and writing registry keys under `AeDebug` to hook or unhook postmortem debuggers.

Sources: `[src/dbg/thread.cpp:177-184]`, `[src/dbg/exhandlerinfo.cpp:1-209]`

---

## Undocumented NT APIs and OS Interaction

The debugger interacts directly with native system services via `ntdll` wrappers declared in `ntdll.h` `[src/dbg/ntdll/ntdll.h:1-262]()`.

| Undocumented API | Purpose in x64dbg |
| :--- | :--- |
| `NtQueryInformationThread` | Querying thread suspend counts directly `[src/dbg/thread.cpp:196]` |
| `NtQueryObject` | Enumerating object types and querying handle names `[src/dbg/handles.cpp:19, 115, 125]` |
| `NtQuerySystemInformation` | Global system handle enumeration (`SystemHandleInformation`) `[src/dbg/handles.cpp:55]` |

### Command Line Management

Process-level configuration, command-line manipulation, and argument parsing are managed through specific engine helpers:
*   **PEB Modification:** `SetCommandLine` updates the command line structure inside the target's `ProcessParameters` block via `dbgsetcmdline` `[src/dbg/commandline.cpp:127-142]()`.
*   **Error Reporting:** Failures are routed through `showcommandlineerror` `[src/dbg/commandline.cpp:10-70]()`.
*   **Persistence:** `CmdLineCacheSave` and `CmdLineCacheLoad` manage serialization to session JSON files `[src/dbg/commandline.cpp:84-120]()`.
*   **Argument Extraction:** `getCommandLineArgs` locates parameter offsets past executable quotes `[src/dbg/commandline.cpp:77-82]()`.

Sources: `[src/dbg/handles.cpp:19-55, 115-125]()`, `[src/dbg/thread.cpp:196]()`, `[src/dbg/ntdll/ntdll.h:1-262]()`, `[src/dbg/commandline.cpp:10-142]`

---

## Task Threads and Concurrency Primitives

Asynchronous tasks and GUI update throttling rely on `TaskThread_`, a template class providing background thread execution with semaphore-based wakeup signaling and argument compression `[src/dbg/taskthread.h:11-156]()`.

*   **Semaphore Synchronization:** `TaskThread_` utilizes `CreateSemaphoreW` and critical sections to queue work items and coalesce redundant wakeups `[src/dbg/taskthread.h:98-127]()`.
*   **Specialized Subclasses:** `StringConcatTaskThread_` inherits from `TaskThread_` to accumulate string messages asynchronously before dispatching `[src/dbg/taskthread.h:38-55]()`.

Sources: `[src/dbg/taskthread.h:11-156]`

---

# Page: Expression Engine and Value System

# Expression Engine and Value System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/mnemdb.json](bin/mnemdb.json)
- [src/dbg/commands/cmd-general-purpose.cpp](src/dbg/commands/cmd-general-purpose.cpp)
- [src/dbg/commands/cmd-general-purpose.h](src/dbg/commands/cmd-general-purpose.h)
- [src/dbg/datainst_helper.cpp](src/dbg/datainst_helper.cpp)
- [src/dbg/disasm_helper.cpp](src/dbg/disasm_helper.cpp)
- [src/dbg/disasm_helper.h](src/dbg/disasm_helper.h)
- [src/dbg/exception.cpp](src/dbg/exception.cpp)
- [src/dbg/exception.h](src/dbg/exception.h)
- [src/dbg/expressionfunctions.cpp](src/dbg/expressionfunctions.cpp)
- [src/dbg/expressionfunctions.h](src/dbg/expressionfunctions.h)
- [src/dbg/expressionparser.cpp](src/dbg/expressionparser.cpp)
- [src/dbg/expressionparser.h](src/dbg/expressionparser.h)
- [src/dbg/exprfunc.cpp](src/dbg/exprfunc.cpp)
- [src/dbg/exprfunc.h](src/dbg/exprfunc.h)
- [src/dbg/formatfunctions.cpp](src/dbg/formatfunctions.cpp)
- [src/dbg/formatfunctions.h](src/dbg/formatfunctions.h)
- [src/dbg/mnemonichelp.cpp](src/dbg/mnemonichelp.cpp)
- [src/dbg/mnemonichelp.h](src/dbg/mnemonichelp.h)
- [src/dbg/stringformat.cpp](src/dbg/stringformat.cpp)
- [src/dbg/stringutils.cpp](src/dbg/stringutils.cpp)
- [src/dbg/stringutils.h](src/dbg/stringutils.h)
- [src/dbg/value.cpp](src/dbg/value.cpp)
- [src/dbg/value.h](src/dbg/value.h)
- [src/dbg/variable.cpp](src/dbg/variable.cpp)
- [src/dbg/variable.h](src/dbg/variable.h)

</details>



The x64dbg expression engine is a robust C-like parser responsible for evaluating mathematical operations, resolving architectural state (registers/flags), accessing memory, and executing built-in or plugin-provided functions. It serves as the foundation for conditional breakpoints, watch views, and command-line arguments.

## Core Architecture

The system is divided into three primary layers: the **Expression Parser**, which handles syntax and operator precedence; the **Value Resolver**, which maps strings to debugger entities; and the **Variable System**, which manages persistent user and system state.

### Data Flow Diagram
This diagram illustrates how a raw string is transformed into a numerical value or string result by mapping natural language queries to concrete code entities.

Expression Evaluation Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["String: '[rax+4]*2'"]
    end

    subgraph "Code Entity Space"
        Parser["ExpressionParser::tokenize() [src/dbg/expressionparser.cpp:185-235]()"]
        SY["ExpressionParser::shuntingYard() [src/dbg/expressionparser.cpp:161-162]()"]
        Calc["ExpressionParser::Calculate() [src/dbg/expressionparser.h:41-43]()"]
        ValRes["valfromstring() [src/dbg/value.cpp:14-14]()"]
        VarMap["variables [src/dbg/variable.cpp:15-15]()"]
        RegRes["isregister() / isflag() [src/dbg/value.cpp:79-109]()"]
    end

    Input --> Parser
    Parser --> SY
    SY --> Calc
    Calc --> ValRes
    ValRes --> RegRes
    ValRes --> VarMap
    Calc --> Output["duint Result"]
```
Sources: `[src/dbg/expressionparser.cpp:161-235]()`, `[src/dbg/expressionparser.h:41-43]()`, `[src/dbg/value.cpp:14-109]()`, `[src/dbg/variable.cpp:15-15]()`

## Expression Parser

The `ExpressionParser` class implements a standard Shunting-yard algorithm to convert infix expressions into Reverse Polish Notation (RPN) for evaluation `[src/dbg/expressionparser.cpp:161-162]()`.

### Features
- **Precedence & Associativity**: Implements standard C operator precedence (e.g., multiplication at level 3, addition at level 4) `[src/dbg/expressionparser.cpp:65-129]()`.
- **Unary Operators**: Supports `+`, `-`, `~` (bitwise NOT), and `!` (logical NOT) `[src/dbg/expressionparser.h:68-71]()`, `[src/dbg/expressionparser.cpp:72-78]()`.
- **Memory Access**: Square brackets `[]` are used for memory dereferencing. The parser tracks nesting levels via `stateMemory` to handle complex pointer arithmetic `[src/dbg/expressionparser.cpp:206-221]()`.
- **Assignment**: Supports both simple `=` and compound assignments like `+=`, `*=`, `&=` `[src/dbg/expressionparser.h:94-107]()`, `[src/dbg/expressionparser.cpp:111-125]()`.

### Implementation Details
The parser automatically fixes unbalanced closing brackets to improve user experience in the command line `[src/dbg/expressionparser.cpp:164-183]()`. It distinguishes between `NumericLiteral`, `Function`, `QuotedData`, and `Data` tokens during the tokenization phase `[src/dbg/expressionparser.h:57-112]()`. Evaluation can be performed in signed or unsigned mode via `valuesetsignedcalc` `[src/dbg/value.cpp:37-40]()`.

Sources: `[src/dbg/expressionparser.cpp:8-183]()`, `[src/dbg/expressionparser.h:8-112]()`, `[src/dbg/value.cpp:37-40]()`

## Value Resolution System

Value resolution is the process of turning a string token (like `rax` or `MyLabel`) into a `duint` (debugger unsigned integer) or an `ExpressionValue` which can hold strings or numbers `[src/dbg/exprfunc.cpp:23-61]()`.

### Resolution Logic
The system handles multiple types of identifiers:
1. **Registers**: Matches architectural registers (e.g., `EAX`, `RIP`, `R8`). Supported registers are hardcoded for performance `[src/dbg/value.cpp:109-209]()`.
2. **Flags**: Matches CPU flags (e.g., `ZF`, `CF`, `OF`) `[src/dbg/value.cpp:79-102]()`.
3. **Variables**: Matches user-defined or system variables starting with `$` `[src/dbg/variable.cpp:172-198]()`.
4. **Constants**: Resolves names from the constant database (e.g., `PAGE_READWRITE`) via `ConstantFromName` `[src/dbg/exception.cpp:68-75]()`.
5. **Labels/Symbols**: Resolves addresses from the user database or loaded debug symbols `[src/dbg/value.cpp:12-15]()`.

### Register Mapping
The system uses a highly optimized `read_string_4char_ucase` function and `MAKE_WORD_INTO_INT` macro to convert 4-character register names into integers for fast `switch` case comparisons `[src/dbg/value.cpp:42-72]()`. It supports cross-architecture aliases like `CIP` (Current Instruction Pointer) and `CSP` (Current Stack Pointer) `[src/dbg/value.cpp:157-165]()`.

Sources: `[src/dbg/value.cpp:12-209]()`, `[src/dbg/variable.cpp:172-198]()`, `[src/dbg/exception.cpp:68-75]()`

## Variable System

Variables in x64dbg are stored in a case-insensitive map: `std::map<String, VAR, StringUtils::CaseInsensitiveLess> variables` (managed in `variable.cpp`) `[src/dbg/variable.cpp:15-15]()`.

### Variable Types
| Type | Prefix | Description |
| :--- | :--- | :--- |
| **User** | None | Created by the user via commands or scripting `[src/dbg/variable.cpp:125-162]()`. |
| **System** | `$` | Internal state like `$result`, `$result1..4`, `$__disasm_refindex` `[src/dbg/variable.cpp:67-74]()`. |
| **Read-Only** | `$` | Values like `$pid`, `$hProcess`, `$tracecounter`, or `$lastalloc` that cannot be modified by the user `[src/dbg/variable.cpp:76-97]()`. |

### Aliases and Assignment
Variables can have aliases (e.g., `$res` for `$result`). When a variable is accessed, the system can resolve these to the primary name `[src/dbg/variable.cpp:150-160]()`. The `varset` function enforces read-only protections, preventing modification of protected system variables unless the `ReadOnly` flag is explicitly passed `[src/dbg/variable.cpp:39-57]()`. 

Sources: `[src/dbg/variable.cpp:15-162]()`

## Expression Functions Library

x64dbg provides a rich library of functions registered in `ExpressionFunctions::Init()` `[src/dbg/expressionfunctions.cpp:50-171]()`.

### Key Function Categories
- **Memory**: `mem.valid(addr)`, `mem.base(addr)`, `mem.isstring(addr)`, `mem.decodepointer(ptr)`, `mem.match(addr, pattern)` `[src/dbg/exprfunc.h:31-37]()`, `[src/dbg/exprfunc.cpp:200-255]()`.
- **Disassembly**: `dis.len(addr)`, `dis.iscond(addr)`, `dis.next(addr)`, `dis.mnemonic(addr)`, `dis.text(addr)` `[src/dbg/exprfunc.h:39-57]()`, `[src/dbg/exprfunc.cpp:257-285]()`, `[src/dbg/expressionfunctions.cpp:117-118]()`.
- **Module**: `mod.base(addr)`, `mod.rva(addr)`, `mod.isexport(addr)`, `mod.fromname(name)` `[src/dbg/exprfunc.h:11-17]()`, `[src/dbg/exprfunc.cpp:81-132]()`.
- **String**: `strstr(s1, s2)`, `streq(s1, s2)`, `ansi(addr)`, `utf16(addr)`, `strlower(s)`, `strupper(s)`, `substr(s, start, len)` `[src/dbg/exprfunc.h:94-120]()`.
- **Process/Thread**: `peb()`, `teb()`, `tid()`, `kusd()` `[src/dbg/exprfunc.h:23-26]()`, `[src/dbg/exprfunc.cpp:165-183]()`.
- **Exceptions**: `ex.addr()`, `ex.code()`, `ex.firstchance()` `[src/dbg/exprfunc.h:84-89]()`, `[src/dbg/expressionfunctions.cpp:150-155]()`.

### Implementation Details
The library uses a template-based registration system `RegisterEasy` to wrap standard C++ functions into the `ExpressionValue` system `[src/dbg/expressionfunctions.cpp:32-48]()`. Functions can accept optional arguments or return complex `ExpressionValue` types like strings `[src/dbg/exprfunc.cpp:23-50]()`.

Sources: `[src/dbg/expressionfunctions.cpp:32-171]()`, `[src/dbg/exprfunc.cpp:23-183]()`, `[src/dbg/exprfunc.h:6-120]()`

## String Formatting and `{?:expr}` Syntax

The string formatting system allows embedding expressions directly into strings, frequently used in logging and the `log` command.

### Common Formatters
- **`{winerror@expr}`**: Resolves the expression and treats the result as a Windows error code, fetching descriptions from system message tables via `formatErrorMsg` `[src/dbg/formatfunctions.cpp:11-53]()`, `[src/dbg/formatfunctions.cpp:155-189]()`.
- **`{ansi@addr}` / `{utf16@addr}`**: Formats memory content as UTF-8 or UTF-16 strings `[src/dbg/formatfunctions.cpp:125-153]()`.
- **`{mem@addr, size}`**: Formats memory as a hex string `[src/dbg/formatfunctions.cpp:100-106]()`.
- **`{float@expr}` / `{double@expr}`**: Formats a number or memory address as a single or double-precision floating-point number. This includes support for SSE registers (e.g., `xmm0`, `ymm1[2]`) by calculating their offset within the `REGDUMP_AVX512` structure `[src/dbg/stringformat.cpp:27-119]()`.

String Formatting Resolution Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        Raw["String: 'Error is {winerror@rax}'"]
    end

    subgraph "Code Entity Space"
        Scanner["FormatFunctions::Init() [src/dbg/formatfunctions.cpp:98-154]()"]
        ExprParser["ExpressionParser::Calculate() [src/dbg/expressionparser.h:41-43]()"]
        ErrRes["formatErrorMsg() [src/dbg/formatfunctions.cpp:11-53]()"]
        MemRead["MemRead() [src/dbg/memory.h]()"]
        GetSSERegOffset["getSSERegisterOffset() [src/dbg/stringformat.cpp:29-94]()"]
        DbgGetRegDumpEx["DbgGetRegDumpEx() [src/dbg/bridge.h]()"]
    end

    Raw --> Scanner
    Scanner --> ExprParser
    Scanner --> ErrRes
    ExprParser --> ErrRes
    ErrRes --> MemRead
    ErrRes --> Result["'Error is ERROR_ACCESS_DENIED'"]
    ExprParser -- "For float/double" --> GetSSERegOffset
    GetSSERegOffset --> DbgGetRegDumpEx
```
Sources: `[src/dbg/formatfunctions.cpp:11-154]()`, `[src/dbg/expressionparser.h:41-43]()`, `[src/dbg/stringformat.cpp:27-119]()`

---

# Page: Command System and Scripting

# Command System and Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/commands/conditional-breakpoint-control/SetBreakpointCondition.md](docs/commands/conditional-breakpoint-control/SetBreakpointCondition.md)
- [docs/commands/index.rst](docs/commands/index.rst)
- [src/bridge/bridgelist.h](src/bridge/bridgelist.h)
- [src/dbg/TitanEngine/TitanEngine.def](src/dbg/TitanEngine/TitanEngine.def)
- [src/dbg/TitanEngine/TitanEngine.h](src/dbg/TitanEngine/TitanEngine.h)
- [src/dbg/_scriptapi_bookmark.cpp](src/dbg/_scriptapi_bookmark.cpp)
- [src/dbg/_scriptapi_bookmark.h](src/dbg/_scriptapi_bookmark.h)
- [src/dbg/_scriptapi_comment.cpp](src/dbg/_scriptapi_comment.cpp)
- [src/dbg/_scriptapi_comment.h](src/dbg/_scriptapi_comment.h)
- [src/dbg/_scriptapi_function.cpp](src/dbg/_scriptapi_function.cpp)
- [src/dbg/_scriptapi_function.h](src/dbg/_scriptapi_function.h)
- [src/dbg/_scriptapi_label.cpp](src/dbg/_scriptapi_label.cpp)
- [src/dbg/_scriptapi_label.h](src/dbg/_scriptapi_label.h)
- [src/dbg/command.cpp](src/dbg/command.cpp)
- [src/dbg/command.h](src/dbg/command.h)
- [src/dbg/commandparser.cpp](src/dbg/commandparser.cpp)
- [src/dbg/commandparser.h](src/dbg/commandparser.h)
- [src/dbg/commands/cmd-breakpoint-control.h](src/dbg/commands/cmd-breakpoint-control.h)
- [src/dbg/commands/cmd-conditional-breakpoint-control.h](src/dbg/commands/cmd-conditional-breakpoint-control.h)
- [src/dbg/commands/cmd-memory-operations.cpp](src/dbg/commands/cmd-memory-operations.cpp)
- [src/dbg/commands/cmd-memory-operations.h](src/dbg/commands/cmd-memory-operations.h)
- [src/dbg/commands/cmd-misc.cpp](src/dbg/commands/cmd-misc.cpp)
- [src/dbg/commands/cmd-misc.h](src/dbg/commands/cmd-misc.h)
- [src/dbg/commands/cmd-operating-system-control.cpp](src/dbg/commands/cmd-operating-system-control.cpp)
- [src/dbg/commands/cmd-operating-system-control.h](src/dbg/commands/cmd-operating-system-control.h)
- [src/dbg/commands/cmd-script.cpp](src/dbg/commands/cmd-script.cpp)
- [src/dbg/commands/cmd-script.h](src/dbg/commands/cmd-script.h)
- [src/dbg/commands/cmd-searching.cpp](src/dbg/commands/cmd-searching.cpp)
- [src/dbg/commands/cmd-searching.h](src/dbg/commands/cmd-searching.h)
- [src/dbg/commands/cmd-user-database.cpp](src/dbg/commands/cmd-user-database.cpp)
- [src/dbg/filemap.h](src/dbg/filemap.h)
- [src/dbg/reference.cpp](src/dbg/reference.cpp)
- [src/dbg/reference.h](src/dbg/reference.h)
- [src/dbg/simplescript.cpp](src/dbg/simplescript.cpp)
- [src/dbg/simplescript.h](src/dbg/simplescript.h)
- [src/tests/commandparser/plugin.cpp](src/tests/commandparser/plugin.cpp)
- [src/tests/commandparser/target.cpp](src/tests/commandparser/target.cpp)
- [src/tests/commandparser/test.txt](src/tests/commandparser/test.txt)

</details>



## Purpose and Scope
The command system in x64dbg provides a centralized mechanism for executing debugger actions via a text-based console interface, user scripts, and plugin-driven automation. It encompasses command registration, string tokenization and argument parsing, command categories, the Simplescript execution engine, the Script API (`_scriptapi_*`), memory searching/reference facilities, and the command reference documentation tree (`docs/commands/`).

Sources: [src/dbg/command.cpp:1-205](), [src/dbg/simplescript.cpp:1-50]()

---

## 1. Command Registration and Management

Commands are registered in a global linked list registry managed by `cmdinit` [src/dbg/command.cpp:67-72]() and `cmdnew` [src/dbg/command.cpp:98-130](). Each command structure (`COMMAND`) binds a callback function pointer (`CBCOMMAND`), a debug-only restriction flag, and a vector of command names/aliases [src/dbg/command.cpp:17-23]().

### Key Registration Functions
- `cmdinit`: Allocates and initializes the global command list head `cmd_list` [src/dbg/command.cpp:67-72]().
- `cmdnew`: Creates a new command entry, parses comma-separated aliases, and appends it to the command list [src/dbg/command.cpp:98-130]().
- `cmdfind`: Searches the command registry for a matching command name or alias [src/dbg/command.cpp:33-51]().
- `cmdfree`: Iterates through the command list, deletes alias vectors, and frees command allocations [src/dbg/command.cpp:78-88]().
- `cmdset`: Modifies an existing command's callback and debugging constraint [src/dbg/command.cpp:161-172]().
- `cmddel`: Unlinks and deletes a command from the registry [src/dbg/command.cpp:180-205]().

Sources: [src/dbg/command.cpp:16-205](), [src/dbg/command.h:17-37]()

---

## 2. The Command Loop Architecture and Parser

Command execution is decoupled from the main debug event loop and utilizes string parsing via the `Command` class [src/dbg/commandparser.cpp:3-178]() and `cmdsplit` [src/dbg/command.cpp:207-253]().

### Command Execution Pipeline

Title: "Command Execution Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserInputCommandLineEdit"]
        B["ScriptFiletxt1337"]
        C["Plugin_plugin_registercommand"]
    end

    subgraph "BridgeDBGInterface"
        D["GUIMSG_DIRECT_COMMAND"]
        E["DbgCmdExec"]
        F["DbgCmdExecDirect"]
    end

    subgraph "CodeEntitySpacesrcdbgcommandcpp"
        G["cmdsplit - Handle ';' and '$'"]
        H["cmdfind - Lookup COMMAND"]
        I["cmdexeccallback - argc/argv parsing"]
        L["Command class - Argument parser"]
    end

    subgraph "Execution"
        J["RegisteredCallbackCBCOMMAND"]
        K["PluginCallbackCB_COMMAND"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> G
    F --> G
    G --> H
    H --> I
    I --> L
    L --> J
    L --> K
```
Sources: [src/dbg/command.cpp:207-265](), [src/dbg/commandparser.cpp:3-178]()

### Components
- **`cmdsplit`**: Handles inline expression formatting (`$` prefix) and splits compound command strings separated by semicolons (`;`) while respecting quotes and escape sequences [src/dbg/command.cpp:207-253]().
- **`Command` Tokenizer**: A state machine parsing command arguments, supporting quoted strings, escaped characters, and inline format specifiers [src/dbg/commandparser.cpp:3-178]().
- **`IsArgumentsLessThan`**: Validates minimum required argument counts for command callbacks and formats HTML error messages [src/dbg/command.cpp:53-61]().

Sources: [src/dbg/command.cpp:53-61](), [src/dbg/command.cpp:207-253](), [src/dbg/commandparser.cpp:3-178]()

---

## 3. Command Categories

Commands are organized into functional domains across various implementation modules (`cmd-*.cpp`).

| Category | Implementation Module | Key Functions / Logic |
| :--- | :--- | :--- |
| **Searching** | `cmd-searching.cpp` | `cbInstrFind`, `cbInstrFindAll` utilizing pattern matching [src/dbg/commands/cmd-searching.cpp:91, 140]() |
| **Scripting** | `cmd-script.cpp` | `cbScriptLoad`, `cbScriptRun`, `cbScriptCmd`, `cbInstrLog` [src/dbg/commands/cmd-script.cpp:11, 35, 47, 83]() |
| **User Database** | `cmd-user-database.cpp` | `cbInstrDbsave`, `cbInstrCommentSet`, `cbInstrLabelSet` [src/dbg/commands/cmd-user-database.cpp:16, 44, 126]() |
| **Memory Operations** | `cmd-memory-operations.cpp` | `cbDebugAlloc`, `cbDebugFree`, `cbDebugMemset`, `cbDebugMemcpy` [src/dbg/commands/cmd-memory-operations.cpp:33, 59, 87, 121]() |
| **Misc & OS Control** | `cmd-misc.cpp`, `cmd-operating-system-control.cpp` | Environment, process, heap flags, and native configuration [src/dbg/commands/cmd-misc.cpp:1-50]() |

Sources: [src/dbg/commands/cmd-searching.cpp:1-215](), [src/dbg/commands/cmd-user-database.cpp:1-210](), [src/dbg/commands/cmd-script.cpp:1-122](), [src/dbg/commands/cmd-memory-operations.cpp:1-146]()

---

## 4. Simplescript Engine

The Simplescript engine executes linear scripts with support for labels, branching, and debugging integration. It is implemented in `simplescript.cpp` [src/dbg/simplescript.cpp:1-958]() and header `simplescript.h` [src/dbg/simplescript.h:1-49]().

### State and Data Structures
- **`LINEMAPENTRY`**: Stores parsed line types (`SCRIPTLINETYPE`), raw text, commands, branch targets, labels, and comments [src/dbg/simplescript.cpp:33-42]().
- **`SCRIPTFRAME`**: Tracks the script instruction pointer (`ip`) and execution state (`SCRIPTSTATE`) [src/dbg/simplescript.cpp:44-48]().
- **`scriptLineMap`**: Global vector holding parsed lines for random access during control flow jumps [src/dbg/simplescript.cpp:50]().
- **`scriptQueue`**: An asynchronous `JobQueue` driving script execution tasks [src/dbg/simplescript.cpp:16]().

### Control Flow and Interrupts
- **Labels**: Located via `scriptLabelFind`, which performs linear scans over `scriptLineMap` [src/dbg/simplescript.cpp:162-170]().
- **Branches**: `scriptGetBranchType` recognizes conditional/unconditional branches such as `jmp`, `goto`, `je`, `jne`, `jb`, `ja`, and `call` [src/dbg/simplescript.cpp:138-160]().
- **Interrupt Handling**: `scriptHandleInterrupt` manages execution pauses, user aborts, and debug event yields using synchronization events (`scriptYieldedEvent`, `scriptResumeEvent`) [src/dbg/simplescript.cpp:68-136]().

Sources: [src/dbg/simplescript.cpp:1-170](), [src/dbg/simplescript.h:1-49]()

---

## 5. Script API (`_scriptapi_*` Modules)

The Script API modules expose clean C-callable wrappers around internal debugger subsystems, enabling plugins and external extensions to interact with modules, labels, functions, comments, and bookmarks.

### Key API Header Modules
- **`_scriptapi_module.h`**: Functions for module enumeration, address-to-module lookups, and module information querying.
- **`_scriptapi_label.h`**: Programmatic setting and retrieval of user labels.
- **`_scriptapi_comment.h`**: Managing disassembly comments and auto-comments.
- **`_scriptapi_bookmark.h`**: Adding and removing user bookmarks.
- **`_scriptapi_function.h`**: Detecting and managing function boundaries.

Sources: [src/dbg/_scriptapi_function.h](), [src/dbg/_scriptapi_label.h](), [src/dbg/_scriptapi_comment.h]()

---

## 6. Searching, Reference, and Documentation Tree

Memory searching and pattern matching are implemented in `cmd-searching.cpp` [src/dbg/commands/cmd-searching.cpp:1-215]() and `reference.cpp` [src/dbg/reference.cpp:1-379]().

### Pattern Transformation Workflow

Title: "Pattern Transformation and Search Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PatternInputbyte4142ff44"]
    end

    subgraph "CodeEntitySpacesrcdbgcommandscmdsearchingcpp"
        B["handlePatternArgument"]
        C["patterntransform"]
        D["VectorPatternByte"]
    end

    subgraph "ExecutionGUI"
        E["MemFindBaseAddr"]
        F["patternfind"]
        G["GuiReferenceInitialize"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```
Sources: [src/dbg/commands/cmd-searching.cpp:18-70](), [src/dbg/reference.cpp:25-79]()

- **Pattern Parsing**: `handlePatternArgument` handles type prefixes (`byte:`, `word:`, `dword:`, `qword:`, `ptr:`) and transforms wildcards into `PatternByte` structures [src/dbg/commands/cmd-searching.cpp:18-70]().
- **Reference Population**: `cbInstrFindAll` coordinates scanning memory buffers and initializing the GUI Reference View to display matching results interactively [src/dbg/commands/cmd-searching.cpp:140-213]().

### Command Documentation Reference Tree (`docs/commands/`)
The `docs/commands/` directory contains documentation for every command supported by x64dbg. Structured as a Sphinx/ReadTheDocs tree rooted at `docs/commands/index.rst`, it documents categories such as breakpoint control, conditional breakpoint control, memory operations, and system control. For instance, command-specific files like `docs/commands/conditional-breakpoint-control/SetBreakpointCondition.md` provide usage syntax, argument descriptions, and examples.

Sources: [docs/commands/index.rst](), [docs/commands/conditional-breakpoint-control/SetBreakpointCondition.md]()

---

# Page: Static Analysis Engine

# Static Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridge/bridgegraph.h](src/bridge/bridgegraph.h)
- [src/dbg/TraceRecord.cpp](src/dbg/TraceRecord.cpp)
- [src/dbg/TraceRecord.h](src/dbg/TraceRecord.h)
- [src/dbg/addresscolor.cpp](src/dbg/addresscolor.cpp)
- [src/dbg/addresscolor.h](src/dbg/addresscolor.h)
- [src/dbg/analysis/advancedanalysis.cpp](src/dbg/analysis/advancedanalysis.cpp)
- [src/dbg/analysis/recursiveanalysis.cpp](src/dbg/analysis/recursiveanalysis.cpp)
- [src/dbg/analysis/recursiveanalysis.h](src/dbg/analysis/recursiveanalysis.h)
- [src/dbg/database.cpp](src/dbg/database.cpp)
- [src/dbg/database.h](src/dbg/database.h)
- [src/dbg/datainst_helper.h](src/dbg/datainst_helper.h)
- [src/dbg/encodemap.cpp](src/dbg/encodemap.cpp)
- [src/dbg/encodemap.h](src/dbg/encodemap.h)
- [src/dbg/xrefs.cpp](src/dbg/xrefs.cpp)
- [src/dbg/xrefs.h](src/dbg/xrefs.h)
- [src/gui/Src/Utils/EncodeMap.cpp](src/gui/Src/Utils/EncodeMap.cpp)
- [src/gui/Src/Utils/EncodeMap.h](src/gui/Src/Utils/EncodeMap.h)
- [src/tests/database_callbacks/test.addresscolor-batch.txt](src/tests/database_callbacks/test.addresscolor-batch.txt)
- [src/tests/database_callbacks/test.addresscolor-load.txt](src/tests/database_callbacks/test.addresscolor-load.txt)
- [src/tests/database_callbacks/test.addresscolor-single.txt](src/tests/database_callbacks/test.addresscolor-single.txt)

</details>



The Static Analysis Engine in x64dbg provides mechanisms for understanding code structure without requiring active execution. It encompasses control flow graph (CFG) generation, function boundary detection, encode mapping, cross-reference (Xref) tracking, and execution coverage recording. These components bridge the gap between raw disassembly and high-level program logic.

---

## Analysis Pipeline and Passes

Analysis in x64dbg is organized into passes and specific analysis types. These classes perform bulk analysis on a module or a specific memory range, leveraging the `Zydis` disassembler wrapper to interpret machine code.

### Core Analysis Classes

| Class | Purpose | Implementation |
| :--- | :--- | :--- |
| `Analysis` | Base class providing memory range and disassembly utilities. | [src/dbg/analysis/recursiveanalysis.cpp:14-15]() |
| `RecursiveAnalysis` | Follows control flow from an entry point to build a CFG and detect loops. | [src/dbg/analysis/recursiveanalysis.cpp:14-27]() |
| `AdvancedAnalysis` | Implements multi-pass analysis including linear Xref passes and fuzzy entry point detection. | [src/dbg/analysis/advancedanalysis.cpp:10-32]() |
| `TraceRecordManager` | Manages execution coverage bitmaps and hit counters. | [src/dbg/TraceRecord.cpp:16-19]() |

### Data Flow: From Disassembly to Database

The analysis engine consumes raw bytes via the disassembler wrapper and produces persistent entries in the user database.

Title: Analysis Engine Data Flow
```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        Z["zydis_wrapper.cpp"]
        RA["RecursiveAnalysis::Analyse"]
        AA["AdvancedAnalysis::Analyse"]
        DB["DbSave"]
    end

    subgraph NaturalLanguageSpace["Natural Language Space"]
        Input["RawBytesAtAddress"]
        Logic["ControlFlowLogic"]
        Storage["PersistentJSONDatabase"]
    end

    Input --> Z
    Z --> AA
    Z --> RA
    RA --> Logic
    AA --> Logic
    Logic --> DB
    DB --> Storage
```
Sources: [src/dbg/database.cpp:65-75](), [src/dbg/analysis/recursiveanalysis.cpp:22-27](), [src/dbg/analysis/advancedanalysis.cpp:23-32]()

---

## Basic Block Identification and Encode Map

The encode map subsystem tracks the classification of every byte in a memory segment (e.g., whether a byte represents code, data, middle of an instruction, or uninitialized padding).

### Encode Map Management
The `EncodeMap` class manages per-module memory classifications through `ENCODEMAP` structures [src/dbg/encodemap.cpp:7-11]().
* `EncodeMapGetBuffer` and `EncodeMapGetorCreate` manage virtual memory allocations for module classification maps [src/dbg/encodemap.cpp:137-188]().
* `EncodeMapGetType` retrieves the specific `ENCODETYPE` (such as `enc_code`, `enc_middle`, `enc_byte`, `enc_dword`, etc.) for any given address [src/dbg/encodemap.cpp:247-252]().

Title: Encode Map Allocation and Classification
```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        EM["EncodeMapGetBuffer"]
        Val["EncodeMapValidateModuleInfo"]
        Buf["EncodeMapGetorCreate"]
        Alloc["VirtualAlloc"]
    end

    subgraph NaturalLanguageSpace["Natural Language Space"]
        Req["AddressClassificationRequest"]
        Map["SegmentEncodingMap"]
        Mem["CommittedMemoryBuffer"]
    end

    Req --> EM
    EM --> Val
    Val --> Buf
    Buf --> Alloc
    Alloc --> Mem
```
Sources: [src/dbg/encodemap.cpp:92-188]()

---

## Function Boundary Detection

The engine identifies where functions start and end using control flow traversal, basic block sorting, and chunk merging heuristics.

### Detection Mechanisms
1. **Recursive Discovery:** `RecursiveAnalysis` follows branches from an entry point to find all blocks belonging to a function [src/dbg/analysis/recursiveanalysis.cpp:151-160]().
2. **Chunk Merging:** In `SetMarkers`, consecutive basic blocks are merged into function ranges. The algorithm orders basic blocks and iterates to grow chunks downwards [src/dbg/analysis/recursiveanalysis.cpp:38-60]().
3. **Padding and Alignment Handling:** Consecutive instruction gaps caused by padding are merged using address alignment checks [src/dbg/analysis/recursiveanalysis.cpp:80-92]().
4. **Marker Insertion:** Results are committed to the database using `FunctionAdd` [src/dbg/analysis/recursiveanalysis.cpp:58]().

Sources: [src/dbg/analysis/recursiveanalysis.cpp:38-104]()

---

## Control Flow Analysis and CFG Generation

The `RecursiveAnalysis` class implements a graph-based approach to explore code starting from a specific entry point.

### Control Flow Graph (CFG) Construction
The `RecursiveAnalysis::analyzeFunction` method performs a Breadth-First Search (BFS) through the disassembly starting at the entry point [src/dbg/analysis/recursiveanalysis.cpp:151-160](). It identifies basic blocks, which are represented by `BridgeCFNode` structures [src/bridge/bridgegraph.h:41-54]().

A `BridgeCFNode` contains:
* `start` and `end` virtual addresses [src/bridge/bridgegraph.h:44-45]().
* `brtrue` and `brfalse` branch targets [src/bridge/bridgegraph.h:46-47]().
* `icount` (instruction count) [src/bridge/bridgegraph.h:48]().
* `terminal` flag [src/bridge/bridgegraph.h:49]().
* `instrs`: A vector of `BridgeCFInstruction` containing virtual addresses and raw bytes [src/bridge/bridgegraph.h:6-8, 54]().

Title: BridgeCFNode Structure
```mermaid
classDiagram
    class BridgeCFNode {
        +duint parentGraph
        +duint start
        +duint end
        +duint brtrue
        +duint brfalse
        +duint icount
        +bool terminal
        +bool split
        +bool indirectcall
        +void* userdata
        +std::vector<duint> exits
        +std::vector<BridgeCFInstruction> instrs
        +static void Free(const BridgeCFNodeList* nodeList)
        +BridgeCFNode(const BridgeCFNodeList* nodeList, bool freedata)
        +BridgeCFNode(duint parentGraph, duint start, duint end)
        +BridgeCFNodeList ToNodeList() const
    }
    class BridgeCFInstruction {
        +duint addr
        +unsigned char data[15]
    }
    BridgeCFNode "1" *-- "many" BridgeCFInstruction : contains
```
Sources: [src/bridge/bridgegraph.h:41-110]()

### Loop Detection
After the function is analyzed, `analyzeLoops` is called to identify backedges in the CFG [src/dbg/analysis/recursiveanalysis.cpp:26](). The engine identifies loop ranges and calculates instruction counts before calling `LoopAdd` to store them in the database [src/dbg/analysis/recursiveanalysis.cpp:106-141]().

Sources: [src/dbg/analysis/recursiveanalysis.cpp:22-27](), [src/bridge/bridgegraph.h:41-110]()

---

## Cross-References (Xrefs) Analysis

Xref analysis scans code segments for references to specific addresses, identifying callers or data accessors.

*   **Linear Xref Pass:** Iterates through a memory range via `AdvancedAnalysis`, disassembling each instruction and resolving operand values [src/dbg/analysis/advancedanalysis.cpp:172-212]().
*   **Storage and Multi-Add:** Commits located references via `XrefAdd` and `XrefAddMulti` utilizing internal caching for performance [src/dbg/xrefs.cpp:67-173]().
*   **Cache Persistence:** Serialized and saved into the database via `XrefCacheSave` [src/dbg/xrefs.cpp:221-225]().

Sources: [src/dbg/analysis/recursiveanalysis.cpp:145-147](), [src/dbg/analysis/advancedanalysis.cpp:172-212](), [src/dbg/xrefs.cpp:67-225]()

---

## TraceRecord: Execution Coverage Bitmap

The `TraceRecord` system provides a bitmap-based coverage engine that tracks which instructions have been executed during a debug session.

### Coverage Bitmaps
The `TraceRecordManager` maintains coverage data at different granularities defined in `TraceRecordType` [src/dbg/TraceRecord.h:41-47]():
*   `TraceRecordBitExec`: 1 bit per byte (executed or not) [src/dbg/TraceRecord.cpp:49-52]().
*   `TraceRecordByteWithExecTypeAndCounter`: 8 bits per byte, including a hit count (6 bits) and 2 bits for instruction part type (`_InstructionHeading`, `_InstructionBody`, etc.) [src/dbg/TraceRecord.cpp:53-56]().
*   `TraceRecordWordWithExecTypeAndCounter`: 16 bits per byte for larger hit counters (14 bits) [src/dbg/TraceRecord.cpp:57-60]().

### Implementation Detail
Coverage is updated via `TraceRecordManager::TraceExecute`. If an instruction execution crosses a page boundary, the manager splits the call into sub-calls [src/dbg/TraceRecord.cpp:114-133]().

Title: TraceRecord Class and Page Management
```mermaid
classDiagram
    class TraceRecordManager {
        -std::unordered_map~duint, TraceRecordPage~ TraceRecord
        +setTraceRecordType(duint pageAddress, TraceRecordType type)
        +TraceExecute(duint address, duint size)
        +getHitCount(duint address)
        +saveToDb(JSON root)
    }
    class TraceRecordPage {
        +void* rawPtr
        +duint rva
        +TraceRecordType dataType
        +unsigned int moduleIndex
    }
    TraceRecordManager "1" *-- "many" TraceRecordPage : manages
```
Sources: [src/dbg/TraceRecord.cpp:16-101](), [src/dbg/TraceRecord.cpp:114-133](), [src/dbg/TraceRecord.h:41-47]()

---

## Database Integration

The results of the static analysis engine are stored in the global JSON database (`dbpath`) associated with the debuggee [src/dbg/database.cpp:43-45]().

| Data Type | Cache Save Function | Implementation |
| :--- | :--- | :--- |
| Comments | `CommentCacheSave` | [src/dbg/database.cpp:66]() |
| Labels | `LabelCacheSave` | [src/dbg/database.cpp:67]() |
| Functions | `FunctionCacheSave` | [src/dbg/database.cpp:69]() |
| Loops | `LoopCacheSave` | [src/dbg/database.cpp:71]() |
| Xrefs | `XrefCacheSave` | [src/dbg/database.cpp:72]() |
| Encode Maps | `EncodeMapCacheSave` | [src/dbg/database.cpp:73]() |
| Coverage | `TraceRecord.saveToDb` | [src/dbg/database.cpp:74]() |
| Address Colors | `AddressColorCacheSave` | [src/dbg/database.cpp:65]() |

The database is saved using `BufferedWriter` to stream JSON content and is compressed via `LZ4_compress_fileW` unless disabled in configuration settings [src/dbg/database.cpp:135-152]().

Sources: [src/dbg/database.cpp:47-124](), [src/dbg/database.cpp:126-161]()

---

# Page: Type System and Data Structures

# Type System and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/commands/cmd-types.cpp](src/dbg/commands/cmd-types.cpp)
- [src/dbg/commands/cmd-types.h](src/dbg/commands/cmd-types.h)
- [src/dbg/types.cpp](src/dbg/types.cpp)
- [src/dbg/types.h](src/dbg/types.h)
- [src/dbg/typesparser.cpp](src/dbg/typesparser.cpp)
- [src/dbg/typevisitor.cpp](src/dbg/typevisitor.cpp)
- [src/dbg/typevisitor.h](src/dbg/typevisitor.h)
- [src/gui/Src/Gui/DisplayTypeDialog.cpp](src/gui/Src/Gui/DisplayTypeDialog.cpp)
- [src/gui/Src/Gui/StructWidget.cpp](src/gui/Src/Gui/StructWidget.cpp)
- [src/gui/Src/Gui/StructWidget.h](src/gui/Src/Gui/StructWidget.h)
- [src/gui/Src/Gui/TypeWidget.cpp](src/gui/Src/Gui/TypeWidget.cpp)
- [src/gui/Src/Gui/TypeWidget.h](src/gui/Src/Gui/TypeWidget.h)

</details>



The purpose of this page is to document the x64dbg type system, which provides a robust mechanism for defining, parsing, and visualizing C-style data structures against debugged memory. It bridges low-level raw memory inspection with high-level semantic debugging by combining an internal type database manager (`Types::TypeManager`), a `btparser`-based C header lexer/parser, a comprehensive command interface (`cmd-types`), and hierarchical Qt tree widgets (`StructWidget` and `TypeWidget`).

---

## 1. Type Management System

The core of the type system is the `TypeManager` class, which maintains an in-memory database of primitive types, typedefs, structures, unions, enumerations, and function prototypes [src/dbg/types.h:111-154](). 

### Core Data Structures
The engine represents types using structured classes defined in the `Types` namespace:

| Structure | Code Entity | Description | Key Members |
| :--- | :--- | :--- | :--- |
| `TypeBase` | `Types::TypeBase` | Abstract base class for all registered types [src/dbg/types.h:31-40]() | `owner`, `name`, `typeId` |
| `Typedef` | `Types::Typedef` | Represents type aliases and primitive mappings [src/dbg/types.h:42-52]() | `alias`, `primitive`, `sizeBits` |
| `Member` | `Types::Member` | A single field within a struct, union, or function [src/dbg/types.h:54-64]() | `name`, `type`, `arraySize`, `sizeBits`, `offsetBits`, `isBitfield` |
| `StructUnion` | `Types::StructUnion` | Complex composite types containing member lists [src/dbg/types.h:66-76]() | `members`, `isUnion`, `sizeBits` |
| `Enum` | `Types::Enum` | Set of named integer constants or bit flags [src/dbg/types.h:99-109]() | `members`, `sizeBits`, `isFlags` |
| `Function` | `Types::Function` | Function signatures used in static analysis [src/dbg/types.h:86-97]() | `returnType`, `callconv`, `noreturn`, `args` |

### Primitive Types
During initialization, the `TypeManager` constructor populates primitive sizes and registers standard C types, mapping them to internal `Primitive` enumeration values [src/dbg/types.cpp:13-37]():
*   **Integers:** `int8_t`, `uint8_t`, `int16_t`, `uint16_t`, `int32_t`, `uint32_t`, `int64_t`, `uint64_t`, along with standard aliases (`char`, `byte`, `short`, `long`, `bool`) [src/dbg/types.cpp:22-29]().
*   **Debugger Integer Types:** `dsint` (signed native pointer size) and `duint`/`size_t` (unsigned native pointer size) [src/dbg/types.cpp:30-31]().
*   **Floating Point:** `float`, `double`, `long double` [src/dbg/types.cpp:32-33]().
*   **Pointers & Strings:** `void*`, `char*` (`PtrString`), and `wchar_t*` (`PtrWString`) [src/dbg/types.cpp:34-36]().

Sources: [src/dbg/types.h:8-109](), [src/dbg/types.cpp:13-37]()

---

## 2. Type Parsing and Definition

x64dbg incorporates a custom `btparser`-based lexer to parse C header files and raw declarations. The parser transforms text-based source files into structured `Model` entities which are then populated into the `TypeManager` [src/dbg/typesparser.cpp:10-43]().

### Parsing Data Flow
The following diagram illustrates how raw C declarations flow from natural language header files into the debugger's C++ type model classes:

Title: "Type Parsing and Model Ingestion Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HeaderFile["CHeaderFile(.h/.hpp)"]
    end

    subgraph "CodeEntitySpace"
        Lexer["Lexer::DoLexing()"]
        TokenVector["std::vector<Lexer::TokenState>"]
        ParseTypedef["parseTypedef()"]
        ParseStructUnion["parseStructUnion()"]
        ModelObj["Model model"]
    end

    subgraph "DebuggerCoreSpace"
        AddStruct["TypeManager::AddStruct()"]
        AddMember["TypeManager::AddStructMember()"]
    end

    HeaderFile -->|"raw_text"| Lexer
    Lexer -->|"tokenizes"| TokenVector
    TokenVector --> ParseTypedef
    TokenVector --> ParseStructUnion
    ParseTypedef -->|"pushes_type"| ModelObj
    ParseStructUnion -->|"pushes_members"| ModelObj
    ModelObj -->|"registers_structure"| AddStruct
    AddStruct -->|"appends_fields"| AddMember
```
Sources: [src/dbg/typesparser.cpp:10-204](), [src/dbg/types.cpp:39-112]()

### Key Parser Functions
*   **`parseTypedef`**: Evaluates `typedef <type> <alias>;` declarations using `Lexer::tok_typedef` tokens [src/dbg/typesparser.cpp:56-104]().
*   **`parseMember`**: Parses individual struct or union fields, handling array allocations (e.g., `int buffer[64];`) via `Lexer::tok_subopen` [src/dbg/typesparser.cpp:105-188]().
*   **`parseStructUnion`**: Processes composite scopes bounded by `struct` or `union` keywords [src/dbg/typesparser.cpp:189-195]().

Sources: [src/dbg/typesparser.cpp:10-204]()

---

## 3. Command Interface (`cmd-types`)

The command system exposes type definition and memory formatting commands via the `cmd-types.cpp` module [src/dbg/commands/cmd-types.cpp:1-244]().

### Command Reference Table
| Command | Implementation Function | Description |
| :--- | :--- | :--- |
| `addtype` | `cbInstrAddType` [src/dbg/commands/cmd-types.cpp:133-145]() | Creates a new type alias (typedef). |
| `addstruct` | `cbInstrAddStruct` [src/dbg/commands/cmd-types.cpp:147-159]() | Initiates a new structure definition. |
| `addunion` | `cbInstrAddUnion` [src/dbg/commands/cmd-types.cpp:161-173]() | Initiates a new union definition. |
| `addmember` | `cbInstrAddMember` [src/dbg/commands/cmd-types.cpp:175-209]() | Adds a typed member field to a specific struct. |
| `appendmember` | `cbInstrAppendMember` [src/dbg/commands/cmd-types.cpp:211-244]() | Appends a member field to the most recently defined struct. |
| `addfunction` | `cbInstrAddFunction` [src/dbg/commands/cmd-types.cpp:246-252]() | Adds a function prototype. |
| `parsetypes` | `cbInstrParseTypes` [src/dbg/commands/cmd-types.h:39]() | Parses an external C header file. |

### EncodeMap Integration
The type subsystem integrates with the memory encoding engine (`EncodeMap`) to control how raw bytes are interpreted in disassembly and dump views. The generic handler `cbInstrDataGeneric` invokes `EncodeMapSetType` to flag memory regions as specific primitive types (`byte`, `word`, `dword`, `qword`, `real4`, `ascii`, etc.) [src/dbg/commands/cmd-types.cpp:12-34]().

Sources: [src/dbg/commands/cmd-types.cpp:1-252](), [src/dbg/commands/cmd-types.h:5-39]()

---

## 4. StructWidget and GUI Visualization

The graphical interface for inspecting typed memory is anchored by `StructWidget` (which inherits from `TypeWidget`), hosted inside the GUI window hierarchy [src/gui/Src/Gui/StructWidget.h:8]().

### GUI Type Visualization Architecture
The diagram below illustrates how GUI actions trigger background engine traversals and populate the Qt widget tree:

Title: "GUI Type Visitation and Rendering Architecture"
```mermaid
graph TD
    subgraph "GUILayer"
        DisplayDialog["DisplayTypeDialog"]
        StructWidget["StructWidget"]
        TypeWidget["TypeWidget"]
    end

    subgraph "BridgeLayer"
        BridgeVisit["Bridge::typeVisit()"]
        BridgeAddNode["Bridge::typeAddNode()"]
    end

    subgraph "DebuggerEngineLayer"
        DbgTypeVisit["DbgTypeVisit()"]
        TypeVisitor["NodeVisitor / TypeManager::Visitor"]
        PrintPrimitive["cbPrintPrimitive()"]
    end

    DisplayDialog -->|"selects_type_and_addr"| BridgeVisit
    StructWidget -->|"connects_slot"| BridgeVisit
    BridgeVisit -->|"calls_engine"| DbgTypeVisit
    DbgTypeVisit -->|"walks_members"| TypeVisitor
    TypeVisitor -->|"emits_node_callback"| BridgeAddNode
    BridgeAddNode -->|"typeAddNodeSlot()"| StructWidget
    StructWidget -->|"inherits_tree_behavior"| TypeWidget
    TypeWidget -->|"reads_memory_values"| PrintPrimitive
```
Sources: [src/gui/Src/Gui/StructWidget.cpp:12-116](), [src/gui/Src/Gui/TypeWidget.h:20-43](), [src/dbg/typevisitor.cpp:27-174]()

### Data Flow for Typed Memory Inspection
1. **Trigger:** The user opens `DisplayTypeDialog`, selects a structure name, and inputs a target memory address expression [src/gui/Src/Gui/DisplayTypeDialog.cpp:42-71]().
2. **Visitation Request:** `DisplayTypeDialog` emits `Bridge::typeVisit`, passing the structure name and evaluated address [src/gui/Src/Gui/DisplayTypeDialog.cpp:67-68]().
3. **Engine Traversal:** The engine executes `DbgTypeVisit`, which utilizes `TypeManager::Visit` to iterate over struct members [src/dbg/types.h:150]().
4. **Tree Node Creation:** For each member, the visitor invokes a callback that calls `TypeWidget::typeAddNode`, instantiating a `QTreeWidgetItem` with calculated offsets, sizes, and addresses [src/gui/Src/Gui/TypeWidget.cpp:61-142]().
5. **Value Formatting:** `TypeWidget::updateValuesSlot` reads process memory and formats values using primitive printers like `cbPrintPrimitive` or `cbPrintEnum`, populating the `ColValue` column [src/dbg/typevisitor.cpp:27-204]().

### Context Menu Actions
`StructWidget` provides a context menu for inspecting memory relationships [src/gui/Src/Gui/StructWidget.cpp:38-81]():
* **Follow address in Dump:** Navigates the Hex Dump view to the member's absolute memory address [src/gui/Src/Gui/StructWidget.cpp:41-44]().
* **Follow value in Dump / Disassembler:** Dereferences pointer members and navigates the Dump or CPU Disassembly view [src/gui/Src/Gui/StructWidget.cpp:45-52]().
* **Parse header / Load JSON:** Triggers dynamic header compilation or JSON schema imports [src/gui/Src/Gui/StructWidget.cpp:59-60]().

Sources: [src/gui/Src/Gui/StructWidget.cpp:38-204](), [src/gui/Src/Gui/TypeWidget.h:20-43](), [src/dbg/typevisitor.cpp:27-204](), [src/gui/Src/Gui/DisplayTypeDialog.cpp:42-71]()

---

# Page: Bridge: Engine–GUI Communication Layer

# Bridge: Engine–GUI Communication Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridge/_global.cpp](src/bridge/_global.cpp)
- [src/bridge/_global.h](src/bridge/_global.h)
- [src/bridge/bridgemain.cpp](src/bridge/bridgemain.cpp)
- [src/bridge/bridgemain.h](src/bridge/bridgemain.h)
- [src/dbg/_exports.h](src/dbg/_exports.h)
- [src/gui/Src/Bridge/Bridge.cpp](src/gui/Src/Bridge/Bridge.cpp)
- [src/gui/Src/Bridge/Bridge.h](src/gui/Src/Bridge/Bridge.h)
- [src/gui/Src/Bridge/BridgeResult.cpp](src/gui/Src/Bridge/BridgeResult.cpp)
- [src/gui/Src/Exports.h](src/gui/Src/Exports.h)
- [src/gui/Src/Gui/MainWindow.cpp](src/gui/Src/Gui/MainWindow.cpp)
- [src/gui/Src/Gui/MainWindow.h](src/gui/Src/Gui/MainWindow.h)
- [src/gui/Src/Gui/MainWindow.ui](src/gui/Src/Gui/MainWindow.ui)
- [src/gui/resource.qrc](src/gui/resource.qrc)

</details>



The **Bridge** is a middleware DLL that decouples the debugger engine (`src/dbg`) from the graphical user interface (`src/gui`). It provides a stable C-API that allows the engine to remain agnostic of the Qt-based GUI implementation, while offering the GUI a thread-safe mechanism to query engine state and control execution [src/bridge/bridgemain.h:46-172]().

As a parent page, this section offers a high-level overview of the communication layer. For deep technical details on specific APIs or the UI update pipeline, see the child pages:
- [Bridge API Reference](#3.1) — Detailed reference for the Bridge C-API: `DbgCmdExec`/`Direct`, `DbgMemRead`/`Write`, `DbgGetRegDumpEx`, `BridgeSettingGet`/`Set`, `DbgValFromString`/`ToString`, and `GUIMSG` types.
- [GUI Update Pipeline and Throttling](#3.2) — How the engine triggers UI refreshes via `_gui_sendmessage`, `throttleUpdateSlot`, `TaskThread_` background updates, `BridgeResult` blocking calls, and the `doUpdate` dispatch chain.

---

## Architecture Role

The Bridge acts as the core communication layer between `src/dbg` and `src/gui`. Its primary responsibilities include function exporting, asynchronous message routing via `GUIMSG`, system initialization, and settings management backed by `Utf8Ini` [src/bridge/bridgemain.h:46-172](), [src/bridge/bridgemain.cpp:12-15]().

### Component Interaction Diagram

This diagram bridges natural language concepts to concrete code entities across the engine, bridge, and GUI layers.

```mermaid
graph TD
    subgraph "Debugger Engine [src/dbg]"
        E_Init["_dbg_dbginit"]
        E_Msg["_dbg_sendmessage"]
        E_Exports["_exports.h"]
    end

    subgraph "Bridge DLL [src/bridge]"
        B_Main["bridgemain.cpp"]
        B_Glob["_global.cpp"]
        B_Bridge["Bridge.cpp"]
    end

    subgraph "GUI [src/gui]"
        G_Main["MainWindow"]
        G_Pipe["Bridge::processMessage"]
        G_Signals["Bridge::throttleUpdateSlot"]
    end

    E_Msg -->|"GUIMSG"| B_Main
    B_Main -->|"processMessage"| G_Pipe
    G_Pipe -->|"emit Signal"| G_Signals
    G_Signals -->|"doUpdate"| G_Main
    G_Main -->|"_dbg_dbgcmdexec"| B_Glob
    B_Glob -->|"Exports"| E_Exports
```

Sources: [src/bridge/bridgemain.cpp:1-45](), [src/bridge/_global.h:7-63](), [src/gui/Src/Bridge/Bridge.cpp:75-109](), [src/dbg/_exports.h:11-28]()

---

## The GUIMSG System

Communication from the engine to the GUI uses the `GUIMSG` message-passing enumeration [src/gui/Src/Bridge/Bridge.cpp:32-73](). When internal debugger state changes, the engine invokes `_gui_sendmessage` [src/bridge/_global.h:9-14](). Incoming messages arrive at `Bridge::processMessage`, which bridges the C runtime world with Qt's event loop [src/gui/Src/Bridge/Bridge.h:45]().

To prevent UI thread starvation during high-frequency debug events, updates are throttled and dispatched via `Bridge::throttleUpdateSlot` and `Bridge::doUpdate` [src/gui/Src/Bridge/Bridge.cpp:75-188](). For complete details on the update pipeline, task threading, and throttling logic, see [GUI Update Pipeline and Throttling](#3.2).

Sources: [src/bridge/_global.h:9-14](), [src/gui/Src/Bridge/Bridge.cpp:32-198](), [src/gui/Src/Bridge/Bridge.h:45]()

---

## Synchronization and BridgeResult

Because the debugger engine runs independently of the GUI thread, blocking queries require explicit synchronization to avoid deadlocks or data corruption. The `BridgeResult` helper uses Win32 manual-reset events (`mResultEvents`) to pause the calling thread until the engine fulfills a request [src/gui/Src/Bridge/BridgeResult.cpp:24-41](), [src/gui/Src/Bridge/Bridge.cpp:203-204](). When invoked from the GUI main thread, `BridgeResult::Wait()` polls the event using `QCoreApplication::processEvents()` to keep the window responsive [src/gui/Src/Bridge/BridgeResult.cpp:32-34]().

For implementation details and synchronization mechanics, see [GUI Update Pipeline and Throttling](#3.2).

Sources: [src/gui/Src/Bridge/BridgeResult.cpp:1-41](), [src/gui/Src/Bridge/Bridge.cpp:200-205]()

---

## Key Exported APIs

The Bridge exposes a flat C-API function pointer table in `_global.h` that enables the GUI and plugins to invoke engine routines directly [src/bridge/_global.h:7-65]().

| Category | Key Functions | File Reference |
| :--- | :--- | :--- |
| **Execution Control** | `_dbg_dbgcmdexec`, `_dbg_dbgcmddirectexec` | [src/bridge/_global.h:22,37]() |
| **Memory Operations** | `_dbg_memread`, `_dbg_memwrite`, `_dbg_memmap` | [src/bridge/_global.h:20-23]() |
| **Debugger State** | `_dbg_getregdump`, `_dbg_isdebugging` | [src/bridge/_global.h:26,32]() |
| **Settings Management**| `BridgeSettingGet`, `BridgeSettingSet` | [src/bridge/bridgemain.h:95,113]() |
| **Value Resolution** | `_dbg_valfromstring` | [src/bridge/_global.h:25]() |

For a comprehensive breakdown of all exported functions, signatures, and GUIMSG handlers, see [Bridge API Reference](#3.1).

Sources: [src/bridge/bridgemain.h:90-125](), [src/bridge/_global.h:17-40]()

---

## Initialization Workflow

Startup is coordinated by `BridgeInit` and `BridgeStart` within `bridgemain.cpp` [src/bridge/bridgemain.cpp:167-210](). This involves setting up the user directory via `InitializeUserDirectory`, safely loading `x64dbg.dll` and `x64gui.dll`, and binding function pointers dynamically using the `LOADEXPORT` macro [src/bridge/bridgemain.cpp:39-46,72-164]() [src/bridge/bridgemain.cpp:28-34]().

### Code Entity Mapping: Startup

```mermaid
graph LR
    subgraph "Initialization Logic [bridgemain.cpp]"
        Init["BridgeInit"]
        UserDir["InitializeUserDirectory"]
        LoadLib["BridgeLoadLibraryCheckedW"]
        MapExp["LOADEXPORT Macro"]
    end

    subgraph "Global Function Pointers [_global.cpp]"
        G_Init["_gui_guiinit"]
        D_Read["_dbg_memread"]
        D_Cmd["_dbg_dbgcmdexec"]
    end

    Init --> UserDir
    Init --> LoadLib
    Init --> MapExp
    MapExp -->|"Binds"| G_Init
    MapExp -->|"Binds"| D_Read
    MapExp -->|"Binds"| D_Cmd
```

| Initialization Step | Code Entity | File Location |
| :--- | :--- | :--- |
| **Bridge Entry Point** | `BridgeInit` | [src/bridge/bridgemain.cpp:167]() |
| **Directory Resolution** | `InitializeUserDirectory` | [src/bridge/bridgemain.cpp:72]() |
| **Export Binding Macro** | `LOADEXPORT` | [src/bridge/bridgemain.cpp:40]() |
| **GUI Entry Point** | `_gui_guiinit` | [src/bridge/_global.cpp:3]() |

Sources: [src/bridge/bridgemain.cpp:39-46,72-164,167-210](), [src/bridge/_global.cpp:3-27]()

---

## Sub-Pages

- [Bridge API Reference](#3.1) — Detailed reference for the Bridge C-API: `DbgCmdExec`/`Direct`, `DbgMemRead`/`Write`, `DbgGetRegDumpEx`, `BridgeSettingGet`/`Set`, `DbgValFromString`/`ToString`, and all `GUIMSG` types handled by `Bridge::processMessage`.
- [GUI Update Pipeline and Throttling](#3.2) — How the engine triggers UI refreshes via `_gui_sendmessage`, the `throttleUpdateSlot` mechanism, `TaskThread_` background updates, `BridgeResult` for blocking calls, and the `doUpdate` dispatch chain.

---

# Page: Bridge API Reference

# Bridge API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridge/_global.cpp](src/bridge/_global.cpp)
- [src/bridge/_global.h](src/bridge/_global.h)
- [src/bridge/bridgemain.cpp](src/bridge/bridgemain.cpp)
- [src/bridge/bridgemain.h](src/bridge/bridgemain.h)
- [src/dbg/_dbgfunctions.cpp](src/dbg/_dbgfunctions.cpp)
- [src/dbg/_dbgfunctions.h](src/dbg/_dbgfunctions.h)
- [src/dbg/_exports.h](src/dbg/_exports.h)
- [src/dbg/stackinfo.cpp](src/dbg/stackinfo.cpp)
- [src/dbg/stackinfo.h](src/dbg/stackinfo.h)
- [src/gui/Src/Bridge/Bridge.cpp](src/gui/Src/Bridge/Bridge.cpp)
- [src/gui/Src/Bridge/Bridge.h](src/gui/Src/Bridge/Bridge.h)
- [src/gui/Src/Bridge/BridgeResult.cpp](src/gui/Src/Bridge/BridgeResult.cpp)
- [src/gui/Src/Exports.h](src/gui/Src/Exports.h)
- [src/gui/Src/Gui/MainWindow.cpp](src/gui/Src/Gui/MainWindow.cpp)
- [src/gui/Src/Gui/MainWindow.h](src/gui/Src/Gui/MainWindow.h)
- [src/gui/Src/Gui/MainWindow.ui](src/gui/Src/Gui/MainWindow.ui)
- [src/gui/resource.qrc](src/gui/resource.qrc)

</details>



The Bridge is the communication middleware of x64dbg, providing a stable C-API that decouples the Debugger Engine (`DBG`) from the User Interface (`GUI`). It acts as a translation layer, converting complex engine states into a format suitable for the GUI and handling message passing, command execution, memory operations, and configuration synchronization between the two layers. This reference provides comprehensive technical details on the Bridge C-API functions (`DbgCmdExec`/`Direct`, `DbgMemRead`/`Write`, `DbgGetRegDumpEx`, `BridgeSettingGet`/`Set`, `DbgValFromString`/`ToString`), `GUIMSG` message dispatching, throttling, and synchronization mechanisms.

Sources: [src/bridge/bridgemain.cpp:1-6](), [src/gui/Src/Bridge/Bridge.cpp:1-10]()

---

## Core Bridge Architecture

The Bridge resides in `src/bridge` and is compiled into a standalone DLL (`x32bridge.dll` or `x64bridge.dll`) [src/bridge/bridgemain.cpp:28-34](). It is initialized by the GUI during startup and subsequently loads the debugger engine.

### Initialization and Startup
The entry point for the Bridge is `BridgeInit`, which performs the following tasks:
1. **Environment Setup**: Initializes critical sections `csIni` and `csTranslate` for thread-safe access to settings and translations [src/bridge/bridgemain.cpp:169-171]().
2. **User Directory Resolution**: Locates the application and user directories (e.g., `%APPDATA%\x64dbg`), handling redirects via a `userdir` file if present [src/bridge/bridgemain.cpp:72-165]().
3. **Dependency Loading**: Loads required libraries including `TitanEngine.dll` (or engine-specific variants like `GleeBug\TitanEngine.dll`) [src/bridge/bridgemain.cpp:190-196]().
4. **Engine Loading**: Loads the debugger engine DLL (`x32dbg.dll` or `x64dbg.dll`) and imports its core functions into the `_dbg_*` function pointers [src/bridge/bridgemain.cpp:185-196](), [src/bridge/_global.h:42-63]().

### Entity Association Diagram
This diagram maps high-level Bridge concepts to their specific code implementations in the codebase, bridging Natural Language Space to Code Entity Space.

Title: Bridge Entity Association

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A1["BridgeInit"] --> A2["InitializeUserDirectory"]
        B1["BridgeSettingGet/Set"] --> B2["Utf8Ini_settings"]
        C1["Bridge::processMessage"] --> C2["GUIMSG_Dispatch"]
        D1["Bridge::throttleUpdateSlot"] --> D2["QTimer_Throttling"]
    end

    subgraph "Code_Entity_Space"
        M_MAIN["src/bridge/bridgemain.cpp"]
        M_BRIDGE["src/gui/Src/Bridge/Bridge.cpp"]
        M_GLOBAL["src/bridge/_global.cpp"]
        M_INI["src/bridge/Utf8Ini.h"]
    end

    A1 --> M_MAIN
    B1 --> M_MAIN
    C1 --> M_BRIDGE
    D1 --> M_BRIDGE
    
    M_MAIN --> M_GLOBAL
    M_MAIN --> M_INI
```
Sources: [src/bridge/bridgemain.cpp:15](), [src/bridge/bridgemain.cpp:72-181](), [src/gui/Src/Bridge/Bridge.cpp:75-109](), [src/bridge/_global.h:42-63]()

---

## Bridge C-API Reference

The Bridge exports a set of C-functions used by the GUI and plugins to interact with the debuggee and the engine configuration. These are defined in `bridgemain.h` and exported via `bridgemain.cpp`.

### Execution and Commands
* **`DbgCmdExec(const char* cmd)`**: Queues a command for asynchronous execution in the engine's command loop. Exported as `_dbg_dbgcmdexec` [src/bridge/_global.h:46]().
* **`DbgCmdExecDirect(const char* cmd)`**: Executes a command immediately on the calling thread without waiting for the command queue loop. Exported as `_dbg_dbgcmddirectexec` [src/bridge/_global.h:61]().

Sources: [src/bridge/bridgemain.h:58-68](), [src/bridge/_global.h:46-61]()

### Memory Operations
* **`DbgMemRead(duint addr, void* dest, duint size, duint* read)`**: Reads virtual memory from the debuggee process via `_dbg_memread` [src/bridge/_global.h:20]().
* **`DbgMemWrite(duint addr, const void* src, duint size, duint* written)`**: Writes virtual memory to the debuggee process via `_dbg_memwrite` [src/bridge/_global.h:21]().
* **`DbgMemMap(MEMMAP* memmap)`**: Populates a `MEMMAP` structure describing all allocated memory pages in the debuggee process via `_dbg_memmap` [src/bridge/_global.h:47]().

Sources: [src/bridge/_global.h:20-47]()

### State, Registers, and Value Evaluation
* **`DbgGetRegDumpEx(REGDUMP_AVX512* regdump)`**: Populates a comprehensive register dump structure including general-purpose registers, floating-point units, SSE, AVX, and AVX-512 state via `_dbg_getregdump` [src/bridge/_global.h:32,56]().
* **`DbgValFromString(const char* string, duint* value)`**: Evaluates a C-like expression string (e.g., `"rip+rax*4"`) and resolves it to a numeric value via `_dbg_valfromstring` [src/bridge/_global.h:25,49]().
* **`DbgValToString` / Scalar-Buffer Setting**: Converts values or evaluates variables back to strings using expression/formatting utilities, and updates variable or register buffers via `_dbg_valsetbuffer` and scalar values via `_dbg_valsetscalar` [src/bridge/_global.h:33-34,57-58]().

Sources: [src/bridge/_global.h:25-58]()

### Configuration Management
The Bridge manages an in-memory INI store via the `Utf8Ini settings` object [src/bridge/bridgemain.cpp:15]().

| Function | Description | Source |
| :--- | :--- | :--- |
| `BridgeSettingGet` | Retrieves a string setting (max `MAX_SETTING_SIZE`). | [src/bridge/bridgemain.h:93-95]() |
| `BridgeSettingGetUint` | Retrieves an integer setting as `duint`. | [src/bridge/bridgemain.h:98-104]() |
| `BridgeSettingSet` | Updates or removes a setting in memory. | [src/bridge/bridgemain.h:107-113]() |
| `BridgeSettingSetUint` | Updates an integer setting in memory. | [src/bridge/bridgemain.h:116-122]() |
| `BridgeSettingFlush` | Writes the in-memory settings to the `.ini` file on disk. | [src/bridge/bridgemain.h:125-128]() |

Sources: [src/bridge/bridgemain.h:93-128](), [src/bridge/bridgemain.cpp:15]()

---

## GUIMSG and Message Processing

The `GUIMSG` enumeration defines the messages sent from the DBG engine to the GUI to trigger updates. These are processed by `Bridge::processMessage` [src/gui/Src/Bridge/Bridge.cpp:45]().

### Data Flow: Engine to GUI Update
The following diagram illustrates how an event in the engine results in a UI refresh via the Bridge throttle, linking natural language concepts to code entities.

Title: Engine to GUI Update Flow

```mermaid
sequenceDiagram
    participant E as "src/dbg/_exports.cpp"
    participant B as "src/gui/Src/Bridge/Bridge.cpp"
    participant G as "src/gui/Src/Gui/MainWindow.cpp"

    E->>B: Bridge::processMessage(GUI_UPDATE_DISASSEMBLY_VIEW)
    B->>B: emit throttleUpdate(msg)
    B->>B: Bridge::throttleUpdateSlot(msg)
    Note over B: Check 100ms interval
    B->>B: Bridge::doUpdate(msg)
    B->>G: updateDisassembly()
```
Sources: [src/gui/Src/Bridge/Bridge.cpp:75-109](), [src/bridge/_global.h:8-16]()

### Key GUIMSG Types Handled in `doUpdate`
The `doUpdate` function dispatches `GUIMSG` types to their respective GUI update handlers [src/gui/Src/Bridge/Bridge.cpp:32-187]().

| Message | Implementation Function | Source |
| :--- | :--- | :--- |
| `GUI_UPDATE_REGISTER_VIEW` | `updateRegisters()` | [src/gui/Src/Bridge/Bridge.cpp:117-119]() |
| `GUI_UPDATE_DISASSEMBLY_VIEW` | `updateDisassembly()` | [src/gui/Src/Bridge/Bridge.cpp:121-123]() |
| `GUI_UPDATE_BREAKPOINTS_VIEW` | `updateBreakpoints()` | [src/gui/Src/Bridge/Bridge.cpp:125-127]() |
| `GUI_UPDATE_DUMP_VIEW` | `updateDump()` | [src/gui/Src/Bridge/Bridge.cpp:129-131]() |
| `GUI_UPDATE_THREAD_VIEW` | `updateThreads()` | [src/gui/Src/Bridge/Bridge.cpp:133-135]() |
| `GUI_UPDATE_MEMORY_VIEW` | `updateMemory()` | [src/gui/Src/Bridge/Bridge.cpp:137-139]() |
| `GUI_UPDATE_SIDEBAR` | `updateSideBar()` | [src/gui/Src/Bridge/Bridge.cpp:141-143]() |
| `GUI_REPAINT_TABLE_VIEW` | `repaintTableView()` | [src/gui/Src/Bridge/Bridge.cpp:145-147]() |
| `GUI_UPDATE_PATCHES` | `updatePatches()` | [src/gui/Src/Bridge/Bridge.cpp:149-151]() |
| `GUI_UPDATE_CALLSTACK` | `updateCallStack()` | [src/gui/Src/Bridge/Bridge.cpp:153-155]() |
| `GUI_UPDATE_SEHCHAIN` | `updateSEHChain()` | [src/gui/Src/Bridge/Bridge.cpp:157-159]() |
| `GUI_UPDATE_TIME_WASTED_COUNTER` | `updateTimeWastedCounter()` | [src/gui/Src/Bridge/Bridge.cpp:161-163]() |
| `GUI_UPDATE_ARGUMENT_VIEW` | `updateArgumentView()` | [src/gui/Src/Bridge/Bridge.cpp:165-167]() |
| `GUI_UPDATE_WATCH_VIEW` | `updateWatch()` | [src/gui/Src/Bridge/Bridge.cpp:169-171]() |
| `GUI_UPDATE_GRAPH_VIEW` | `updateGraph()` | [src/gui/Src/Bridge/Bridge.cpp:173-175]() |
| `GUI_UPDATE_TYPE_WIDGET` | `typeUpdateWidget()` | [src/gui/Src/Bridge/Bridge.cpp:177-179]() |
| `GUI_UPDATE_TRACE_BROWSER` | `updateTraceBrowser()` | [src/gui/Src/Bridge/Bridge.cpp:181-183]() |

Sources: [src/gui/Src/Bridge/Bridge.cpp:32-187]()

### Throttling Mechanism
To prevent the UI from freezing during high-frequency events (e.g., rapid stepping or tracing), the Bridge implements a 100ms throttle in `Bridge::throttleUpdateSlot` [src/gui/Src/Bridge/Bridge.cpp:75-82]().
* If a message arrives within 100ms of the last update, a `QTimer` is created or restarted to delay the refresh [src/gui/Src/Bridge/Bridge.cpp:83-103]().
* If the interval has passed, `doUpdate` is called immediately [src/gui/Src/Bridge/Bridge.cpp:107]().

Sources: [src/gui/Src/Bridge/Bridge.cpp:75-109]()

---

## BridgeResult Synchronization

For operations where the engine must wait for a GUI response (e.g., blocking script execution for user input or prompts), the Bridge uses the `BridgeResult` system.

### Wait Logic and Thread Safety
When `BridgeResult::Wait()` is called, it checks if it is on the GUI main thread to prevent deadlocks. If it is on the main thread, it pumps Qt events using `QCoreApplication::processEvents()` while waiting for the result event. On background threads, it performs a standard blocking wait via `WaitForSingleObject`.

Title: BridgeResult Synchronization Flow

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL1["WaitForGUIResponse"] --> NL2["CheckMainThread"]
        NL2 -->|MainThread| NL3["PumpEvents"]
        NL2 -->|Background| NL4["BlockThread"]
        NL5["SetResult"] --> NL6["SignalEvent"]
    end

    subgraph "Code_Entity_Space"
        R1["BridgeResult::BridgeResult"] --> R2["CreateEventW"]
        W1["BridgeResult::Wait"] --> W2["GetCurrentThreadId"]
        W2 -->|MainThread| W3["QCoreApplication::processEvents"]
        W2 -->|Background| W4["WaitForSingleObject"]
        S1["Bridge::setResult"] --> S2["SetEvent"]
        W3 --> R3["ResultReady"]
        W4 --> R3
    end
```

1. **Initialization**: The Bridge creates Win32 events for each `BridgeResult::Type` during construction [src/gui/Src/Bridge/Bridge.cpp:200-205]().
2. **Completion**: When the GUI finishes the task, it calls `Bridge::setResult`, which sets the result value and signals the corresponding Win32 event [src/gui/Src/Bridge/Bridge.cpp:52-53]().

Sources: [src/gui/Src/Bridge/Bridge.cpp:52-53](), [src/gui/Src/Bridge/Bridge.cpp:200-205]()

---

# Page: GUI Update Pipeline and Throttling

# GUI Update Pipeline and Throttling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridge/bridgemain.cpp](src/bridge/bridgemain.cpp)
- [src/bridge/bridgemain.h](src/bridge/bridgemain.h)
- [src/dbg/_apichecker.c](src/dbg/_apichecker.c)
- [src/dbg/_plugin_types.h](src/dbg/_plugin_types.h)
- [src/dbg/bridgemain.h](src/dbg/bridgemain.h)
- [src/dbg/commands/cmd-watch-control.cpp](src/dbg/commands/cmd-watch-control.cpp)
- [src/dbg/commands/cmd-watch-control.h](src/dbg/commands/cmd-watch-control.h)
- [src/dbg/dbghelp_safe.cpp](src/dbg/dbghelp_safe.cpp)
- [src/dbg/dbghelp_safe.h](src/dbg/dbghelp_safe.h)
- [src/dbg/jit.cpp](src/dbg/jit.cpp)
- [src/dbg/jit.h](src/dbg/jit.h)
- [src/dbg/msgqueue.cpp](src/dbg/msgqueue.cpp)
- [src/dbg/msgqueue.h](src/dbg/msgqueue.h)
- [src/dbg/taskthread.h](src/dbg/taskthread.h)
- [src/dbg/watch.cpp](src/dbg/watch.cpp)
- [src/dbg/watch.h](src/dbg/watch.h)
- [src/exe/crashdump.cpp](src/exe/crashdump.cpp)
- [src/exe/crashdump.h](src/exe/crashdump.h)
- [src/gui/Src/Bridge/Bridge.cpp](src/gui/Src/Bridge/Bridge.cpp)
- [src/gui/Src/Bridge/Bridge.h](src/gui/Src/Bridge/Bridge.h)
- [src/gui/Src/Bridge/BridgeResult.cpp](src/gui/Src/Bridge/BridgeResult.cpp)
- [src/gui/Src/Gui/MainWindow.cpp](src/gui/Src/Gui/MainWindow.cpp)
- [src/gui/Src/Gui/MainWindow.h](src/gui/Src/Gui/MainWindow.h)
- [src/gui/Src/Gui/MainWindow.ui](src/gui/Src/Gui/MainWindow.ui)
- [src/gui/Src/Utils/CodeFolding.cpp](src/gui/Src/Utils/CodeFolding.cpp)
- [src/gui/Src/Utils/CodeFolding.h](src/gui/Src/Utils/CodeFolding.h)
- [src/gui/resource.qrc](src/gui/resource.qrc)

</details>



The GUI update pipeline in x64dbg manages the synchronization and refresh of the Qt front-end in response to events from the debugger engine (DBG). Because the debugger can generate events much faster than the UI can render them (e.g., during rapid stepping or tracing), the Bridge layer implements a throttling mechanism to ensure the GUI remains responsive.

## The _gui_sendmessage Pipeline

The debugger engine triggers UI updates by calling `_gui_sendmessage`. This function pointer is provided to the engine during initialization. This call enters the Bridge's message processing system via the exported `_gui_sendmessage` implementation.

### Data Flow: Engine to GUI
1. **DBG Engine**: Calls `_gui_sendmessage(GUI_UPDATE_..., param1, param2)` when internal state changes (e.g., a breakpoint is hit or a register is modified). The `bDisableGUIUpdate` flag in `bridgemain.cpp` can temporarily disable these updates `[src/bridge/bridgemain.cpp:21-27]()`.
2. **Bridge DLL**: Receives the call in `Bridge::processMessage` `[src/gui/Src/Bridge/Bridge.h:45-45]()`.
3. **Signal Emission**: The Bridge emits a Qt signal corresponding to the message type. For update-related messages, it typically emits the `throttleUpdate(GUIMSG)` signal, which is connected in the constructor `[src/gui/Src/Bridge/Bridge.cpp:210-212]()`.
4. **Throttling**: The signal is handled by `Bridge::throttleUpdateSlot`, which applies the 100ms delay logic `[src/gui/Src/Bridge/Bridge.cpp:75-109]()`.

### GUI Message Dispatch
The following diagram illustrates the transition from the DBG C-style calls to the Bridge's Qt-based dispatch system, bridging natural language system concepts to exact code entities.

**Title: GUI Message Dispatch Flow**
```mermaid
graph TD
    subgraph "DBG_Engine_Space"
        A["_gui_sendmessage"]
    end

    subgraph "Bridge_Layer_Code_Entity_Space"
        B["Bridge_processMessage"]
        C["emit_throttleUpdate"]
        D["Bridge_throttleUpdateSlot"]
        E["QTimer"]
        F["Bridge_doUpdate"]
    end

    subgraph "GUI_Layer"
        G["updateRegisters"]
        H["updateDisassembly"]
        I["updateDump"]
    end

    A --> B
    B --> C
    C -- "Qt::QueuedConnection" --> D
    D -- "If_elapsed_<_100ms" --> E
    E -- "timeout" --> F
    D -- "If_elapsed_>=_100ms" --> F
    F --> G
    F --> H
    F --> I
```
Sources: `[src/gui/Src/Bridge/Bridge.cpp:75-111]`, `[src/gui/Src/Bridge/Bridge.h:45-45]`, `[src/bridge/bridgemain.cpp:21-27]`

---

## Throttling Mechanism

To prevent UI flickering and high CPU usage during intensive debugging tasks, x64dbg enforces a minimum 100ms interval between refreshes for specific views.

### Bridge::throttleUpdateSlot
This function tracks the timestamp of the last successful update for every `GUIMSG` type in the `mLastUpdates` map `[src/gui/Src/Bridge/Bridge.cpp:79-81]()`.
* **Interval**: Defined as 100ms `[src/gui/Src/Bridge/Bridge.cpp:82-82]()`.
* **Delayed Execution**: If a request arrives before 100ms has elapsed since the last update, a single-shot `QTimer` is created (or restarted) for that specific message type. The timer is connected to `doUpdate(msg)` `[src/gui/Src/Bridge/Bridge.cpp:86-102]()`.
* **Direct Execution**: If the interval has passed, `doUpdate(msg)` is called immediately `[src/gui/Src/Bridge/Bridge.cpp:107-107]()`.

### The doUpdate Dispatch Chain
`Bridge::doUpdate` acts as the central dispatcher for all UI refresh logic. It maps `GUIMSG` enums to specific update functions `[src/gui/Src/Bridge/Bridge.cpp:111-112]()`:
* `GUI_UPDATE_REGISTER_VIEW` -> `updateRegisters()` `[src/gui/Src/Bridge/Bridge.cpp:117-119]()`
* `GUI_UPDATE_DISASSEMBLY_VIEW` -> `updateDisassembly()` `[src/gui/Src/Bridge/Bridge.cpp:121-123]()`
* `GUI_UPDATE_BREAKPOINTS_VIEW` -> `updateBreakpoints()` `[src/gui/Src/Bridge/Bridge.cpp:125-127]()`
* `GUI_UPDATE_DUMP_VIEW` -> `updateDump()` `[src/gui/Src/Bridge/Bridge.cpp:129-131]()`
* `GUI_UPDATE_WATCH_VIEW` -> `updateWatch()` `[src/gui/Src/Bridge/Bridge.cpp:169-171]()`

Sources: `[src/gui/Src/Bridge/Bridge.cpp:75-187]`

---

## BridgeResult for Synchronous Calls

While most UI updates are asynchronous, some operations require the debugger engine to wait for a result from the GUI (e.g., getting a string from a dialog). This is handled via the `BridgeResult` class.

### Synchronization Logic
1. **Instantiation**: The caller (often a thread in DBG) creates a `BridgeResult` object for a specific `BridgeResult::Type`.
2. **Wait**: The caller invokes `BridgeResult::Wait()`.
   * If on the **Main Thread**: It enters a loop calling `QCoreApplication::processEvents()` to keep the UI responsive while waiting for the event.
   * If on a **Background Thread**: It performs a blocking `WaitForSingleObject` on a Win32 event handle stored in the Bridge's `mResultEvents` array `[src/gui/Src/Bridge/Bridge.cpp:202-205]()`.
3. **Completion**: Once the GUI sets the result via `Bridge::setResult`, the Win32 event is signaled via `SetEvent`, and the result value is returned to the engine `[src/gui/Src/Bridge/Bridge.cpp:202-205]()`, `[src/gui/Src/Bridge/Bridge.h:52-52]()`.

Sources: `[src/gui/Src/Bridge/Bridge.h:28-28]`, `[src/gui/Src/Bridge/Bridge.cpp:202-205]`

---

## Background Updates and TaskThread

To keep the UI responsive, expensive data retrieval operations are offloaded to background threads. The debugger engine utilizes background refresh threads to avoid blocking the main execution or UI.

### TaskThread_ Implementation
The `TaskThread_` class template provides a generic way to execute functions in a background loop with a minimum sleep time `[src/dbg/taskthread.h:11-36]()`.
* **WakeUp**: Signals the thread to execute the function with provided arguments. It increments a semaphore to trigger the execution loop `[src/dbg/taskthread.h:98-106]()`.
* **Loop**: Runs in a dedicated thread created via `CreateThread`. It waits on a semaphore, latches the arguments, and executes the target routine `[src/dbg/taskthread.h:108-127]()`.

### Watch View Updates
The Watch view uses `TaskThread_` to update asynchronously. `GuiUpdateWatchViewAsync` wakes up a static task thread that executes `GuiUpdateWatchView` with a default sleep interval to prevent excessive GUI churn `[src/dbg/watch.cpp:108-112]()`.

**Title: Synchronization and Threading Model**
```mermaid
sequenceDiagram
    participant DBG as "Debugger_Engine"
    participant BR as "Bridge_DLL"
    participant QT as "Bridge_Class"
    participant GUI as "MainWindow"

    DBG->>BR: "_gui_sendmessage(GUI_UPDATE_DUMP_VIEW)"
    BR->>QT: "emit_throttleUpdate(GUI_UPDATE_DUMP_VIEW)"
    Note over QT: "Bridge::throttleUpdateSlot logic"
    QT->>GUI: "Bridge::doUpdate(GUI_UPDATE_DUMP_VIEW)"
    GUI->>GUI: "Bridge::updateDump()"
    
    Note over DBG, GUI: "Synchronous BridgeResult Example"
    DBG->>BR: "BridgeResult::Wait()"
    BR->>QT: "emit getStrWindow()"
    GUI->>GUI: "MainWindow::getStrWindow()"
    GUI->>QT: "Bridge::setResult(value)"
    QT-->>DBG: "Wait() returns value"
```
Sources: `[src/gui/Src/Bridge/Bridge.cpp:75-109]`, `[src/gui/Src/Bridge/Bridge.cpp:202-205]`, `[src/dbg/taskthread.h:11-36]`

---

## Summary of Key Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `Bridge::processMessage` | Entry point for all engine-to-GUI communication via `GUIMSG`. | `[src/gui/Src/Bridge/Bridge.h:45-45]()` |
| `Bridge::throttleUpdateSlot` | Implements the 100ms logic using `QTimer` and `mLastUpdates`. | `[src/gui/Src/Bridge/Bridge.cpp:75-109]()` |
| `Bridge::doUpdate` | Central dispatcher mapping `GUIMSG` to specific refresh functions. | `[src/gui/Src/Bridge/Bridge.cpp:111-188]()` |
| `BridgeResult` | Provides synchronization primitives (events) for blocking calls. | `[src/gui/Src/Bridge/BridgeResult.h:5-10]()` |
| `mResultEvents` | Array of Win32 Event handles used by `BridgeResult` for signaling. | `[src/gui/Src/Bridge/Bridge.cpp:202-205]()` |
| `bDisableGUIUpdate` | Global flag in `bridgemain.cpp` to disable GUI updates. | `[src/bridge/bridgemain.cpp:21-22]()` |
| `TaskThread_` | Template helper for background execution loops with rate-limiting. | `[src/dbg/taskthread.h:11-36]()` |

Sources: `[src/gui/Src/Bridge/Bridge.cpp:75-212]`, `[src/bridge/bridgemain.cpp:21-22]`, `[src/dbg/taskthread.h:11-36]`

---

# Page: GUI Layer

# GUI Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridge/bridgemain.cpp](src/bridge/bridgemain.cpp)
- [src/bridge/bridgemain.h](src/bridge/bridgemain.h)
- [src/cross/tests/accessibility/README.md](src/cross/tests/accessibility/README.md)
- [src/cross/tests/accessibility/minidump_accessibility.py](src/cross/tests/accessibility/minidump_accessibility.py)
- [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp](src/gui/Src/Accessible/AccessibleAbstractTableView.cpp)
- [src/gui/Src/Accessible/AccessibleAbstractTableView.h](src/gui/Src/Accessible/AccessibleAbstractTableView.h)
- [src/gui/Src/Accessible/AccessibleAbstractTableViewCell.cpp](src/gui/Src/Accessible/AccessibleAbstractTableViewCell.cpp)
- [src/gui/Src/Accessible/AccessibleAbstractTableViewCell.h](src/gui/Src/Accessible/AccessibleAbstractTableViewCell.h)
- [src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.cpp](src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.cpp)
- [src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.h](src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.h)
- [src/gui/Src/Accessible/AccessibleRegistersView.cpp](src/gui/Src/Accessible/AccessibleRegistersView.cpp)
- [src/gui/Src/Accessible/AccessibleStdTable.cpp](src/gui/Src/Accessible/AccessibleStdTable.cpp)
- [src/gui/Src/Accessible/AccessibleStdTable.h](src/gui/Src/Accessible/AccessibleStdTable.h)
- [src/gui/Src/BasicView/AbstractTableView.cpp](src/gui/Src/BasicView/AbstractTableView.cpp)
- [src/gui/Src/BasicView/AbstractTableView.h](src/gui/Src/BasicView/AbstractTableView.h)
- [src/gui/Src/Bridge/Bridge.cpp](src/gui/Src/Bridge/Bridge.cpp)
- [src/gui/Src/Bridge/Bridge.h](src/gui/Src/Bridge/Bridge.h)
- [src/gui/Src/Bridge/BridgeResult.cpp](src/gui/Src/Bridge/BridgeResult.cpp)
- [src/gui/Src/Gui/MainWindow.cpp](src/gui/Src/Gui/MainWindow.cpp)
- [src/gui/Src/Gui/MainWindow.h](src/gui/Src/Gui/MainWindow.h)
- [src/gui/Src/Gui/MainWindow.ui](src/gui/Src/Gui/MainWindow.ui)
- [src/gui/Src/Gui/TabBar.cpp](src/gui/Src/Gui/TabBar.cpp)
- [src/gui/Src/Gui/TabBar.h](src/gui/Src/Gui/TabBar.h)
- [src/gui/Src/Gui/TabWidget.cpp](src/gui/Src/Gui/TabWidget.cpp)
- [src/gui/Src/Gui/TabWidget.h](src/gui/Src/Gui/TabWidget.h)
- [src/gui/resource.qrc](src/gui/resource.qrc)

</details>



The x64dbg GUI is a multi-windowed interface built using the **Qt Framework**. It serves as the primary interaction layer for the user, communicating with the debugger engine through the [Bridge: Engine–GUI Communication Layer](#3). The GUI is designed to be highly customizable, supporting themes, flexible tab management, and various specialized views for low-level debugging.

## Core Architecture

The GUI follows a hub-and-spoke model where `MainWindow` acts as the central coordinator, bridging the gap between the C-based engine and the C++ Qt frontend.

### MainWindow: The Hub
The `MainWindow` class [src/gui/Src/Gui/MainWindow.h:43-44]() is the primary container for the application, defined via Qt Designer in `MainWindow.ui` [src/gui/Src/Gui/MainWindow.ui:4-22](). It manages the menu bar, status bar, command line, and the central tab widget. It is responsible for:
*   **Signal Routing**: Connecting `Bridge` signals to specific UI updates, such as `updateWindowTitleSlot`, `dbgStateChangedSlot`, and `addQWidgetTab` [src/gui/Src/Gui/MainWindow.cpp:90-110]().
*   **View Management**: Creating and switching between specialized views like CPU, Log, and Memory Map [src/gui/Src/Gui/MainWindow.h:158-181]().
*   **Menu API**: Providing an interface for the engine and plugins to dynamically add menus and actions via `initMenuApi` and signal connections [src/gui/Src/Gui/MainWindow.cpp:116-132]().

Sources: [src/gui/Src/Gui/MainWindow.h:43-44](), [src/gui/Src/Gui/MainWindow.ui:4-22](), [src/gui/Src/Gui/MainWindow.cpp:62-132]()

### Communication via Bridge
The GUI layer interacts with the engine through a specialized bridge mechanism defined in `Bridge` [src/gui/Src/Bridge/Bridge.h:24-26](). To maintain UI responsiveness, the GUI implements a throttling mechanism via `throttleUpdateSlot` that limits UI refreshes for heavy messages like disassembly or register updates [src/gui/Src/Bridge/Bridge.cpp:75-109](). The `MainWindow` connects to these signals during initialization [src/gui/Src/Gui/MainWindow.cpp:90-110]().

Sources: [src/gui/Src/Bridge/Bridge.h:24-26](), [src/gui/Src/Bridge/Bridge.cpp:75-109](), [src/gui/Src/Gui/MainWindow.cpp:90-110]()

### GUI Message Flow

Diagram: GUI Message Flow Architecture
```mermaid
graph TD
    subgraph "GUI_Code_Space_Qt"
        MainWindow["MainWindow (MainWindow.cpp)"]
        Bridge["Bridge Singleton (Bridge.h)"]
        MHTabWidget["MHTabWidget (TabWidget.cpp)"]
        CPUWidget["CPUWidget (CPUWidget.h)"]
    end

    subgraph "Bridge_C_API"
        BridgeInit["BridgeInit (bridgemain.cpp)"]
        GUIMSG["GUIMSG Enum (bridgemain.h)"]
    end

    BridgeInit --> Bridge
    GUIMSG --> Bridge
    Bridge -->|"updateWindowTitle"| MainWindow
    Bridge -->|"showCpu"| MainWindow
    MainWindow -->|"manages"| MHTabWidget
    MHTabWidget -->|"contains"| CPUWidget
    MainWindow -->|"dbgStateChangedSlot"| MainWindow
```
Sources: [src/gui/Src/Gui/MainWindow.cpp:90-110](), [src/gui/Src/Gui/MainWindow.h:43-181](), [src/gui/Src/Gui/TabWidget.cpp:11-26](), [src/bridge/bridgemain.cpp:167-172]()

---

## Tab and Window Management

x64dbg uses a custom tabbed interface to manage its numerous views, allowing for both docked and floating windows.
*   **MHTabWidget**: A specialized tab container [src/gui/Src/Gui/TabWidget.h]() that manages the layout of the main debugging views and handles tab history [src/gui/Src/Gui/TabWidget.cpp:11-26]().
*   **TabBar Logic**: The application supports drag-and-drop detaching via `MHTabBar` [src/gui/Src/Gui/TabBar.h]() and `DetachTab` logic which creates a `MHDetachedWindow` [src/gui/Src/Gui/TabWidget.cpp:104-145]().
*   **Dynamic Tabs**: Plugins and the engine can register their own tabs using the `addQWidgetTab` signal, which calls `MainWindow::addQWidgetTab` [src/gui/Src/Gui/MainWindow.cpp:97]().

Sources: [src/gui/Src/Gui/TabWidget.cpp:11-145](), [src/gui/Src/Gui/MainWindow.cpp:97]()

---

## Specialized Views and Base Classes

The GUI is composed of several high-level widgets, many of which inherit from a common table infrastructure.

### AbstractTableView
Most data-heavy views (Breakpoints, Symbols, Memory Map) inherit from `AbstractTableView` [src/gui/Src/BasicView/AbstractTableView.h:28-30](). This class provides:
*   **Custom Painting**: A `paintEvent` that handles row/column rendering manually via `QPainter` [src/gui/Src/BasicView/AbstractTableView.cpp:198-204]().
*   **Column Management**: Loading and saving column widths and order to the configuration [src/gui/Src/BasicView/AbstractTableView.cpp:137-168]().
*   **Accessibility**: Integrated support via `AccessibleAbstractTableView` [src/gui/Src/Accessible/AccessibleAbstractTableView.h]() [src/gui/Src/BasicView/AbstractTableView.cpp:2]().

Sources: [src/gui/Src/BasicView/AbstractTableView.h:28-30](), [src/gui/Src/BasicView/AbstractTableView.cpp:2-204]()

### View Directory and Major Sub-Topics

| View / Topic | Class / Module | Description | Child Page Link |
| :--- | :--- | :--- | :--- |
| **CPU View** | `CPUWidget` | Container for Disassembly, Dump, Stack, InfoBox, and SideBar. | [CPU View: Disassembly, Dump, and Stack](#4.1) |
| **Registers View** | `RegistersView` | Custom-painted widget for GPR, FPU, SIMD/AVX state. | [Registers View and CPU State](#4.2) |
| **Graph View** | `DisassemblerGraphView` | Control flow graph visualization with basic blocks and edges. | [Graph View: Control Flow Visualization](#4.3) |
| **Memory & Symbols** | `MemoryMapView`, `SymbolView` | Process memory map, protections, modules, and symbol tables. | [Memory Map and Symbol Views](#4.4) |
| **Trace View** | `TraceBrowser` | Execution recording browser and trace file parser. | [Trace View and Execution Recording](#4.5) |
| **Breakpoints & Watch** | `BreakpointsView`, `WatchView` | Breakpoint management, call stack, threads, and handles. | [Breakpoints, Watch, and Reference Views](#4.6) |
| **Log & Script** | `LogView`, `ScriptView` | Logging output, script execution, command line, and utilities. | [Log, Script, and Utility Views](#4.7) |
| **Configuration** | `Configuration`, Themes | Settings dialogs, appearance, and `style.ini`/`style.css` engine. | [Configuration, Appearance, and Themes](#4.8) |

Sources: [src/gui/Src/Gui/MainWindow.h:158-181]()

---

## Theming and Appearance

The appearance of x64dbg is controlled by a combination of a global configuration and CSS-based skinning.
*   **Configuration**: The `Configuration` system stores colors, fonts, and boolean settings used by widgets during UI updates [src/gui/Src/BasicView/AbstractTableView.cpp:79-96]().
*   **Theme Engine**: `MainWindow::loadSelectedTheme` [src/gui/Src/Gui/MainWindow.h:59]() handles loading CSS and updating the window palette.
*   **Resource Management**: Icons and default styles are managed via `resource.qrc` [src/gui/resource.qrc:1-165]().

For details, see [Configuration, Appearance, and Themes](#4.8).

Sources: [src/gui/Src/BasicView/AbstractTableView.cpp:79-96](), [src/gui/Src/Gui/MainWindow.h:59](), [src/gui/resource.qrc:1-165]()

---

## Accessibility and Screen Reader Support

x64dbg provides extensive accessibility support for screen readers, implementing custom `QAccessibleInterface` wrappers for complex widgets:
*   **AccessibleRegistersView**: Provides text descriptions for register values and labels [src/gui/Src/Accessible/AccessibleRegistersView.cpp:27-56]() [src/gui/Src/Gui/MainWindow.h:43-44]().
*   **AccessibleAbstractTableView**: Maps logical table coordinates to accessible objects for screen readers [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp:9-16]().
*   **Command Line**: The `CommandLineEdit` [src/gui/Src/Gui/MainWindow.h:160]() provides an interface for executing engine commands with history support.
*   **Status Bar**: Contains `DebugStatusLabel` and `LogStatusLabel` to show the current debugger state [src/gui/Src/Gui/MainWindow.h:180-181]().

Sources: [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp:9-16](), [src/gui/Src/Accessible/AccessibleRegistersView.cpp:27-56](), [src/gui/Src/Gui/MainWindow.h:43-181]()

### Accessibility Mapping

Diagram: Accessibility Architecture Mapping
```mermaid
graph LR
    subgraph "Qt_Accessibility_Framework"
        QAccessibleWidget["QAccessibleWidget"]
    end
    
    subgraph "x64dbg_Implementations"
        AccessibleAbstractTableView["AccessibleAbstractTableView (AccessibleAbstractTableView.cpp)"]
        AccessibleRegistersView["AccessibleRegistersView (AccessibleRegistersView.cpp)"]
    end
    
    subgraph "UI_Widgets"
        AbstractTableView["AbstractTableView (AbstractTableView.h)"]
        RegistersView["RegistersView (RegistersView.h)"]
    end

    QAccessibleWidget --> AccessibleAbstractTableView
    QAccessibleWidget --> AccessibleRegistersView
    AccessibleAbstractTableView -->|"wraps"| AbstractTableView
    AccessibleRegistersView -->|"wraps"| RegistersView
```
Sources: [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp:9-16](), [src/gui/Src/BasicView/AbstractTableView.h:28-30](), [src/gui/Src/Accessible/AccessibleRegistersView.cpp:191-197]()

---

# Page: CPU View: Disassembly, Dump, and Stack

# CPU View: Disassembly, Dump, and Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/Src/BasicView/Disassembly.cpp](src/gui/Src/BasicView/Disassembly.cpp)
- [src/gui/Src/BasicView/Disassembly.h](src/gui/Src/BasicView/Disassembly.h)
- [src/gui/Src/BasicView/HexDump.cpp](src/gui/Src/BasicView/HexDump.cpp)
- [src/gui/Src/BasicView/HexDump.h](src/gui/Src/BasicView/HexDump.h)
- [src/gui/Src/Gui/CPUDisassembly.cpp](src/gui/Src/Gui/CPUDisassembly.cpp)
- [src/gui/Src/Gui/CPUDisassembly.h](src/gui/Src/Gui/CPUDisassembly.h)
- [src/gui/Src/Gui/CPUDump.cpp](src/gui/Src/Gui/CPUDump.cpp)
- [src/gui/Src/Gui/CPUDump.h](src/gui/Src/Gui/CPUDump.h)
- [src/gui/Src/Gui/CPUInfoBox.cpp](src/gui/Src/Gui/CPUInfoBox.cpp)
- [src/gui/Src/Gui/CPUInfoBox.h](src/gui/Src/Gui/CPUInfoBox.h)
- [src/gui/Src/Gui/CPUMultiDump.cpp](src/gui/Src/Gui/CPUMultiDump.cpp)
- [src/gui/Src/Gui/CPUMultiDump.h](src/gui/Src/Gui/CPUMultiDump.h)
- [src/gui/Src/Gui/CPUSideBar.cpp](src/gui/Src/Gui/CPUSideBar.cpp)
- [src/gui/Src/Gui/CPUSideBar.h](src/gui/Src/Gui/CPUSideBar.h)
- [src/gui/Src/Gui/CPUStack.cpp](src/gui/Src/Gui/CPUStack.cpp)
- [src/gui/Src/Gui/CPUStack.h](src/gui/Src/Gui/CPUStack.h)
- [src/gui/Src/Gui/DisassemblyPopup.cpp](src/gui/Src/Gui/DisassemblyPopup.cpp)
- [src/gui/Src/Gui/DisassemblyPopup.h](src/gui/Src/Gui/DisassemblyPopup.h)
- [src/gui/Src/Utils/StringUtil.cpp](src/gui/Src/Utils/StringUtil.cpp)
- [src/gui/Src/Utils/StringUtil.h](src/gui/Src/Utils/StringUtil.h)

</details>



## Purpose and Scope

The purpose of this document is to provide a comprehensive technical specification of the CPU View subsystem within the x64dbg graphical user interface (`src/gui/Src/Gui/`) [src/gui/Src/Gui/CPUDisassembly.cpp:30-32](). The CPU View forms the central workspace during debugging sessions, combining the `CPUWidget` container, `CPUDisassembly`, `CPUDump`, `CPUStack`, `CPUMultiDump`, `CPUInfoBox`, `CPUSideBar`, and `DisassemblyPopup`. This document details their class hierarchies, data synchronization mechanisms, rendering pipelines, and context-menu interactions.

Sources: [src/gui/Src/Gui/CPUDisassembly.cpp:30-32]()

## CPUWidget: The Orchestrator

`CPUWidget` acts as the primary layout coordinator and signal routing hub for the CPU view, embedding child widgets inside hierarchical `QSplitter` instances.

### Subsystem Composition
The orchestrator initializes and coordinates several foundational views:
*   **`CPUDisassembly`**: Renders instruction streams, machine bytes, addresses, comments, and mnemonic briefs using `QZydis` [src/gui/Src/BasicView/Disassembly.cpp:30-31]().
*   **`CPUSideBar`**: Manages margin icons, breakpoint bullets, folding markers, register indicators, and jump vector connector lines [src/gui/Src/Gui/CPUDisassembly.cpp:9]().
*   **`CPUMultiDump`**: Houses tabbed hex dumps, data views, structure viewers, and custom memory inspections [src/gui/Src/Gui/CPUMultiDump.cpp:12-33]().
*   **`CPUStack`**: A specialized `HexDump` layout that formats thread stack frames, return addresses, and stack comments [src/gui/Src/Gui/CPUStack.cpp:12-15]().
*   **`CPUInfoBox`**: A 4-row contextual inspector that dynamically displays effective operands, jump condition evaluations, and target values [src/gui/Src/Gui/CPUInfoBox.cpp:8-20]().

### Subsystem Intercommunication and Code Entity Mapping

The following diagram maps high-level CPU View concepts directly to their underlying C++ classes, functions, and signal/slot wiring, bridging natural language spaces to concrete code identifiers.

Title: "CPUWidget Signal Propagation and Subsystem Coordination"
```mermaid
graph TD
    BridgeDLL["Bridge [src/gui/Src/Bridge.cpp]"] -->|"disassembleAt(duint, duint) [src/gui/Src/Gui/CPUDisassembly.cpp:39]()"| CPUDisassemblyObj["CPUDisassembly [src/gui/Src/Gui/CPUDisassembly.cpp]"]
    BridgeDLL -->|"updateDump() [src/gui/Src/BasicView/HexDump.cpp:55]()"| CPUDumpObj["CPUDump [src/gui/Src/Gui/CPUDump.cpp]"]
    BridgeDLL -->|"dbgStateChanged(DBGSTATE) [src/gui/Src/BasicView/Disassembly.cpp:60]()"| CPUSideBarObj["CPUSideBar [src/gui/Src/Gui/CPUSideBar.cpp]"]
    
    CPUDisassemblyObj -->|"selectionChanged(duint) [src/gui/Src/BasicView/Disassembly.h:102]()"| CPUInfoBoxObj["CPUInfoBox [src/gui/Src/Gui/CPUInfoBox.cpp]"]
    CPUDisassemblyObj -->|"selectionChanged(duint) [src/gui/Src/BasicView/Disassembly.h:102]()"| CPUSideBarObj
    CPUDisassemblyObj -->|"selectionChangedSlot() [src/gui/Src/BasicView/Disassembly.cpp:61]()"| CPUDumpObj
    
    subgraph "CPUWidget [src/gui/Src/Gui/CPUWidget.cpp]"
        CPUDisassemblyObj
        CPUSideBarObj
        CPUDumpObj
        CPUStackObj["CPUStack [src/gui/Src/Gui/CPUStack.cpp]"]
        CPUInfoBoxObj
    end
```
Sources: [src/gui/Src/BasicView/Disassembly.cpp:59-61](), [src/gui/Src/Gui/CPUDump.cpp:29](), [src/gui/Src/Gui/CPUDisassembly.cpp:9](), [src/gui/Src/BasicView/Disassembly.h:102](), [src/gui/Src/BasicView/HexDump.cpp:55]()

## CPUDisassembly and Disassembly Subsystem

`CPUDisassembly` inherits from `Disassembly` [src/gui/Src/Gui/CPUDisassembly.cpp:30-31](), which in turn inherits from `AbstractTableView` [src/gui/Src/BasicView/Disassembly.h:12](). It provides instruction-level interaction, rich tokenization, and code navigation.

### Implementation and Core Features
*   **Token Highlighting**: Hovering or clicking on tokens triggers `hightlightToken` to mark matching registers and constants across the view [src/gui/Src/BasicView/Disassembly.h:94-95]().
*   **Navigation History**: Maintains an internal address history stack (`mVaHistory`) supporting backward and forward history traversal via `historyPrevious` and `historyNext` [src/gui/Src/BasicView/Disassembly.h:74-75]().
*   **RVA Display Modes**: Double-clicking the address column invokes `CPUDisassembly::mouseDoubleClickEvent`, cycling between relative addressing, module-offset addressing, and absolute display modes [src/gui/Src/Gui/CPUDisassembly.cpp:81-102]().
*   **Context Menus**: Right-clicking sets up context actions through `setupRightClickContextMenu`, creating routing options for patching (`AssembleDialog`), cross-references (`XrefBrowseDialog`), and memory dump following [src/gui/Src/Gui/CPUDisassembly.cpp:20-36]().

Sources: [src/gui/Src/Gui/CPUDisassembly.cpp:30-196](), [src/gui/Src/BasicView/Disassembly.h:11-178]()

## CPUSideBar: Visual Indicators and Control-Flow Rendering

`CPUSideBar` is a scroll area attached alongside `CPUDisassembly` that renders execution markers and control flow graph edges [src/gui/Src/Gui/CPUDisassembly.cpp:9]().

### Visual Elements
*   **Breakpoints and Bookmarks**: Paints bullet indicators corresponding to active software/hardware breakpoints and user bookmarks.
*   **Jump Lines**: Identifies jump instructions from `mInstrBuffer` [src/gui/Src/Gui/CPUSideBar.cpp:123](), calculates branch targets using `DbgGetBranchDestination` [src/gui/Src/Gui/CPUSideBar.cpp:132](), and draws solid/dashed connecting lines for conditional and unconditional branches [src/gui/Src/Gui/CPUSideBar.cpp:147-148]().
*   **Register Flags**: Evaluates register context data from `mRegDump` [src/gui/Src/Gui/CPUSideBar.cpp:103]() to draw register tag pills next to matching instruction rows [src/gui/Src/Gui/CPUSideBar.cpp:167-198]().

Sources: [src/gui/Src/Gui/CPUDisassembly.cpp:9](), [src/gui/Src/Gui/CPUSideBar.cpp:1-198]()

## CPUDump and CPUStack: Memory and Stack View Architecture

Both `CPUDump` and `CPUStack` inherit from `HexDump` [src/gui/Src/Gui/CPUDump.cpp:19](), [src/gui/Src/Gui/CPUStack.cpp:13](), providing raw memory inspection and typed data interpretation.

### Class Hierarchy and Code Mapping

The following diagram maps the inheritance and structural relationships of the hex dump and memory visualization classes to their defining source files.

Title: "Memory View Class Hierarchy: HexDump, CPUDump, and CPUStack"
```mermaid
classDiagram
    class AbstractTableView {
        #duint mRowCount
        #reloadData() [src/gui/Src/BasicView/AbstractTableView.cpp]
        #paintContent() [src/gui/Src/BasicView/AbstractTableView.cpp]
    }
    class HexDump {
        #MemoryPage* mMemPage [src/gui/Src/BasicView/HexDump.h:5]
        #QList~ColumnDescriptor~ mDescriptor
        +printDumpAt(duint va) [src/gui/Src/BasicView/HexDump.cpp:132]
        +toString(...) [src/gui/Src/BasicView/HexDump.cpp:113]
    }
    class CPUDump {
        -CPUMultiDump* mMultiDump [src/gui/Src/Gui/CPUDump.h:109]
        -CPUDisassembly* mDisassembly [src/gui/Src/Gui/CPUDump.h:108]
        +binaryEditSlot() [src/gui/Src/Gui/CPUDump.cpp:50]
        +setView(ViewEnum_t view) [src/gui/Src/Gui/CPUDump.cpp:27]
    }
    class CPUStack {
        -duint mCsp [src/gui/Src/Gui/CPUStack.h]
        -duint mGoto [src/gui/Src/Gui/CPUStack.cpp:46]
        +realignSlot() [src/gui/Src/Gui/CPUStack.cpp:92]
    }
    AbstractTableView <|-- HexDump
    HexDump <|-- CPUDump
    HexDump <|-- CPUStack
```
Sources: [src/gui/Src/BasicView/HexDump.h:9-25](), [src/gui/Src/Gui/CPUDump.h:11-15](), [src/gui/Src/Gui/CPUStack.h:12-16]()

### CPUDump Feature Set
`CPUDump` supports multiple representation modes (`ViewHexAscii`, `ViewTextUnicode`, `ViewIntegerSignedLong`, `ViewFloatDouble`, etc.) managed via `DataDescriptor` configurations [src/gui/Src/Gui/CPUDump.cpp:27-142](). Context menus provide binary editing, fill operations, and file export options [src/gui/Src/Gui/CPUDump.cpp:37-64]().

### CPUStack Specialization
`CPUStack` configures fixed pointer-width columns (`void*` / `Qword` or `Dword`) alongside comment buffers [src/gui/Src/Gui/CPUStack.cpp:17-43](). It provides stack alignment functions (`realignSlot` [src/gui/Src/Gui/CPUStack.cpp:92]()) and custom color styling for stack frames, SEH records, and return addresses [src/gui/Src/Gui/CPUStack.cpp:61-95]().

Sources: [src/gui/Src/Gui/CPUDump.cpp:1-142](), [src/gui/Src/Gui/CPUStack.cpp:1-165](), [src/gui/Src/BasicView/HexDump.h:1-215]()

## CPUMultiDump: Multi-Tab Memory Inspector

`CPUMultiDump` subclasses `MHTabWidget` to manage a collection of `CPUDump` tabs alongside auxiliary views like `WatchView`, `LocalVarsView`, and `StructWidget` [src/gui/Src/Gui/CPUMultiDump.cpp:12-50]().

### Tab Management
*   **Dynamic Dump Tabs**: Instantiates a configurable number of `CPUDump` instances (`mMaxCPUDumpTabs`), each connected to bridge synchronization signals (`dumpAt`, `selectionDumpGet`, `selectionDumpSet`) [src/gui/Src/Gui/CPUMultiDump.cpp:24-33](), [src/gui/Src/Gui/CPUMultiDump.cpp:54-57]().
*   **Specialized Inspector Tabs**: Integrates watch expressions (`WatchView`), local variables (`LocalVarsView`), and structure visualization (`StructWidget`) into the tabbed container [src/gui/Src/Gui/CPUMultiDump.cpp:37-50]().
*   **Plugin Integration**: Creates a plugin menu container (`mDumpPluginMenu`) registered with the bridge under `GUI_DUMP_MENU` [src/gui/Src/Gui/CPUMultiDump.cpp:20-22]().

Sources: [src/gui/Src/Gui/CPUMultiDump.cpp:12-64]()

## CPUInfoBox: Dynamic Instruction Inspection

`CPUInfoBox` subclasses `StdTable` and implements a 4-row contextual display panel beneath or beside the disassembly view [src/gui/Src/Gui/CPUInfoBox.cpp:8-20]().

### Inspection Logic
When `CPUInfoBox::disasmSelectionChanged` triggers, it evaluates the instruction at the selected address [src/gui/Src/Gui/CPUInfoBox.cpp:163-185]():
1.  **Branch Evaluation**: Determines if the instruction is a conditional jump and queries `DbgIsJumpGoingToExecute` to display whether the jump is taken [src/gui/Src/Gui/CPUInfoBox.cpp:189-197]().
2.  **Operand Resolution**: Iterates through instruction operands, resolving memory references (e.g., `[rcx+8]`) via `DbgMemRead` and fetching symbol descriptions [src/gui/Src/Gui/CPUInfoBox.cpp:201-216]().
3.  **Vector Formatting**: Formats SSE/AVX vector operands across XMM, YMM, and ZMM registers via `formatSSEOperand` [src/gui/Src/Gui/CPUInfoBox.cpp:96-161]().

Sources: [src/gui/Src/Gui/CPUInfoBox.cpp:8-230]()

---

# Page: Registers View and CPU State

# Registers View and CPU State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/Src/Gui/AppearanceDialog.h](src/gui/Src/Gui/AppearanceDialog.h)
- [src/gui/Src/Gui/BrowseDialog.ui](src/gui/Src/Gui/BrowseDialog.ui)
- [src/gui/Src/Gui/CPURegistersView.cpp](src/gui/Src/Gui/CPURegistersView.cpp)
- [src/gui/Src/Gui/CPURegistersView.h](src/gui/Src/Gui/CPURegistersView.h)
- [src/gui/Src/Gui/CPUWidget.cpp](src/gui/Src/Gui/CPUWidget.cpp)
- [src/gui/Src/Gui/CPUWidget.h](src/gui/Src/Gui/CPUWidget.h)
- [src/gui/Src/Gui/CalculatorDialog.cpp](src/gui/Src/Gui/CalculatorDialog.cpp)
- [src/gui/Src/Gui/CalculatorDialog.h](src/gui/Src/Gui/CalculatorDialog.h)
- [src/gui/Src/Gui/CalculatorDialog.ui](src/gui/Src/Gui/CalculatorDialog.ui)
- [src/gui/Src/Gui/ComboBoxDialog.ui](src/gui/Src/Gui/ComboBoxDialog.ui)
- [src/gui/Src/Gui/EditFloatRegister.cpp](src/gui/Src/Gui/EditFloatRegister.cpp)
- [src/gui/Src/Gui/EditFloatRegister.h](src/gui/Src/Gui/EditFloatRegister.h)
- [src/gui/Src/Gui/EditFloatRegister.ui](src/gui/Src/Gui/EditFloatRegister.ui)
- [src/gui/Src/Gui/ExceptionRangeDialog.ui](src/gui/Src/Gui/ExceptionRangeDialog.ui)
- [src/gui/Src/Gui/MessagesBreakpoints.ui](src/gui/Src/Gui/MessagesBreakpoints.ui)
- [src/gui/Src/Gui/PatchDialog.ui](src/gui/Src/Gui/PatchDialog.ui)
- [src/gui/Src/Gui/RegistersView.cpp](src/gui/Src/Gui/RegistersView.cpp)
- [src/gui/Src/Gui/RegistersView.h](src/gui/Src/Gui/RegistersView.h)
- [src/gui/Src/Gui/WordEditDialog.cpp](src/gui/Src/Gui/WordEditDialog.cpp)
- [src/gui/Src/Gui/WordEditDialog.h](src/gui/Src/Gui/WordEditDialog.h)
- [src/gui/Src/Gui/WordEditDialog.ui](src/gui/Src/Gui/WordEditDialog.ui)
- [src/gui/Src/Tracer/TraceRegisters.cpp](src/gui/Src/Tracer/TraceRegisters.cpp)
- [src/gui/Src/Tracer/TraceRegisters.h](src/gui/Src/Tracer/TraceRegisters.h)
- [src/gui/Src/Utils/HexValidator.cpp](src/gui/Src/Utils/HexValidator.cpp)
- [src/gui/Src/Utils/HexValidator.h](src/gui/Src/Utils/HexValidator.h)
- [src/gui/Src/Utils/LongLongValidator.cpp](src/gui/Src/Utils/LongLongValidator.cpp)
- [src/gui/Src/Utils/LongLongValidator.h](src/gui/Src/Utils/LongLongValidator.h)

</details>



The Registers View provides a real-time visualization of the CPU state, including General Purpose Registers (GPR), Segment Registers, Instruction Pointer, Flags, and various SIMD/Floating Point units (x87 FPU, MMX, XMM, YMM, ZMM, AVX-512). It is implemented as a custom-painted widget to allow for precise control over layout, highlighting, and interactive elements.

## Architecture and Class Hierarchy

The register display system is built around a base class `RegistersView` which handles layout, rendering, and register value mapping. This class is specialized for live debugging (`CPURegistersView`) and for historical data visualization (`TraceRegisters`).

### Key Classes

*   **`RegistersView`**: Defined in `src/gui/Src/Gui/RegistersView.h` [src/gui/Src/Gui/RegistersView.h:11-12]() and `src/gui/Src/Gui/RegistersView.cpp` [src/gui/Src/Gui/RegistersView.cpp:31-67](), inheriting from `QScrollArea`. It manages custom painting via an internal `RegistersCanvas`, coordinate-to-register mapping (`identifyRegister`), and stores the CPU state in a `REGDUMP_EXTENDED` structure [src/gui/Src/Gui/RegistersView.h:88-98]().
*   **`CPURegistersView`**: Defined in `src/gui/Src/Gui/CPURegistersView.h` [src/gui/Src/Gui/CPURegistersView.h:17-18]() and implemented in `src/gui/Src/Gui/CPURegistersView.cpp` [src/gui/Src/Gui/CPURegistersView.cpp:14-22](). It is embedded in the main `CPUWidget` [src/gui/Src/Gui/CPUWidget.cpp:68-75]() and connects to the debugger bridge to receive live updates via `updateRegisters` signals [src/gui/Src/Gui/CPURegistersView.cpp:17-19]().
*   **`TraceRegisters`**: Defined in `src/gui/Src/Tracer/TraceRegisters.h` [src/gui/Src/Tracer/TraceRegisters.h:7-8]() and `src/gui/Src/Tracer/TraceRegisters.cpp` [src/gui/Src/Tracer/TraceRegisters.cpp:12-42](). Used in the `TraceWidget` to display register states captured during instruction tracing.
*   **`REGDUMP_EXTENDED`**: A GUI-side structure encapsulating `REGISTERCONTEXT_AVX512`, `FLAGS`, `X87FPUREGISTER`, and other architectural states for rendering [src/gui/Src/Gui/RegistersView.h:88-98]().

### Data Flow: Live Update Pipeline

The following diagram maps the execution path from the debugging engine to the GUI rendering layer, explicitly identifying the classes and functions responsible for updating register views.

**CPU State Live Update Pipeline**
```mermaid
graph TD
    Engine["TitanEngine / OS API"] -->|GetThreadContext| Breakpoint["cbGenericBreakpoint"]
    Breakpoint -->|DbgGetRegDumpEx| RegDump["REGDUMP_AVX512"]
    RegDump -->|GUIMSG_UPDATE_REGISTERS| BridgeMsg["Bridge::processMessage"]
    BridgeMsg -->|SIGNAL: updateRegisters| CPURegView["CPURegistersView::updateRegistersSlot"]
    CPURegView -->|DbgGetRegDumpEx| BaseSetReg["RegistersView::setRegisters"]
    BaseSetReg -->|paintEvent| Canvas["RegistersCanvas::paintEvent"]
    Canvas -->|RegistersView::drawRegister| Screen["Screen"]
```
Sources: [src/gui/Src/Gui/CPURegistersView.cpp:17-19](), [src/gui/Src/Gui/RegistersView.cpp:31-67](), [src/gui/Src/Gui/RegistersView.h:141-143]()

---

## Display and Layout Management

The view uses a coordinate-based mapping system to handle mouse interactions and rendering. Each register is assigned a `Register_Position` which defines its line, start column, label width, and value size [src/gui/Src/Gui/RegistersView.h:65-86]().

### Register Mapping and Positioning
The `InitMappings()` function populates internal maps that associate `REGISTER_NAME` enums with their display strings and screen positions. This mapping is architecture-dependent (x86 vs x64) [src/gui/Src/Gui/RegistersView.cpp:81-161]().

| Feature | Implementation Details |
| :--- | :--- |
| **GPR Display** | RAX/EAX through R15, including segment registers (`GS`, `FS`, `ES`, `DS`, `CS`, `SS`) [src/gui/Src/Gui/RegistersView.h:21-29](). |
| **SIMD Support** | Supports XMM0-XMM31, YMM, and ZMM if AVX-512 is supported (`isAVX512Supported`) [src/gui/Src/Gui/RegistersView.h:51-58](), [src/gui/Src/Gui/RegistersView.cpp:139](). |
| **FPU Modes** | Toggleable between ST(x), x87r(x), and MMX views via `ShowFPU()` [src/gui/Src/Gui/RegistersView.h:31-34](), [src/gui/Src/Gui/RegistersView.h:148](). |
| **Highlighting** | Registers that changed since the last pause are highlighted using `CompareRegisters()` [src/gui/Src/Gui/RegistersView.h:182](). |

### SIMD Display Modes
Users can cycle through different SIMD data interpretations (Hex, Float, Double, Byte, Word, Dword, Qword) via the context menu [src/gui/Src/Gui/CPURegistersView.cpp:41-97](). `TraceRegisters` defaults `mXMMModeYMMOnly` to true for trace replay contexts where AVX-512 full state is not fully stored [src/gui/Src/Tracer/TraceRegisters.cpp:31-33]().

Sources: [src/gui/Src/Gui/RegistersView.cpp:81-161](), [src/gui/Src/Gui/CPURegistersView.cpp:41-97](), [src/gui/Src/Tracer/TraceRegisters.cpp:31-33]()

---

## Register Modification and Interaction

Double-clicking a register or selecting "Modify" from the context menu launches the appropriate editor based on the register type [src/gui/Src/Gui/CPURegistersView.cpp:58](), [src/gui/Src/Gui/CPURegistersView.cpp:81]().

### Modification Dialogs
*   **`WordEditDialog`**: Defined in `src/gui/Src/Gui/WordEditDialog.h` [src/gui/Src/Gui/WordEditDialog.h:16-17]() and implemented in `src/gui/Src/Gui/WordEditDialog.cpp` [src/gui/Src/Gui/WordEditDialog.cpp:9-33](). Used for standard integer registers (GPRs). It allows input in Hex, Signed/Unsigned Decimal, and ASCII [src/gui/Src/Gui/WordEditDialog.cpp:64-74](). It uses a `ValidateExpressionThread` to evaluate complex expressions (e.g., `rax + 40`) in real-time [src/gui/Src/Gui/WordEditDialog.cpp:26-41]().
*   **`EditFloatRegister`**: A specialized dialog for FPU and SIMD registers, allowing precise floating-point manipulation [src/gui/Src/Gui/CPURegistersView.cpp:9-10](). It is used to display or edit XMM/MMX values [src/gui/Src/Tracer/TraceRegisters.cpp:146-162]().
*   **`SelectFields`**: Used for bit-field registers like `EFLAGS` or `MxCsr`, providing checkboxes for individual bits [src/gui/Src/Gui/CPURegistersView.cpp:10]().
*   **`CalculatorDialog`**: Defined in `src/gui/Src/Gui/CalculatorDialog.cpp` [src/gui/Src/Gui/CalculatorDialog.cpp:43-44](). Provides a multi-format (Hex, Dec, Bin, Oct, ASCII, Unicode) preview of values and expressions, evaluating them via `DbgFunctions()->ValFromString` [src/gui/Src/Gui/CalculatorDialog.cpp:74-80]().

### Integration with Other Views
The `CPURegistersView` coordinates navigation across CPU views via mouse events and action slots:
*   **Follow in Dump**: Sets the Hex Dump address to the value contained in the selected register via `onFollowInDump()` [src/gui/Src/Gui/CPURegistersView.cpp:89](), [src/gui/Src/Gui/CPURegistersView.cpp:156-168]().
*   **Follow in Disassembler**: Navigates the disassembly view to the address in the register via `onFollowInDisassembly()` [src/gui/Src/Gui/CPURegistersView.cpp:88](), [src/gui/Src/Gui/CPURegistersView.cpp:143-154]().
*   **Follow in Stack**: Syncs the stack view to the address via `onFollowInStack()` [src/gui/Src/Gui/CPURegistersView.cpp:90](), [src/gui/Src/Gui/CPURegistersView.cpp:170-179]().
*   **Highlighting Mode**: Allows highlighting of register tokens in the disassembly view by clicking the register via `onHighlightSlot()` [src/gui/Src/Gui/CPURegistersView.cpp:93](), [src/gui/Src/Gui/CPURegistersView.cpp:129-141]().

**Entity Association Diagram**
```mermaid
classDiagram
    class RegistersView {
        +setRegisters(const REGDUMP* reg)
        +identifyRegister(int y, int x, REGISTER_NAME* clickedReg)
        #drawRegister(QPainter* p, REGISTER_NAME reg, char* value)
    }
    class CPURegistersView {
        +updateRegistersSlot()
        +onModifyAction()
        +onFollowInDump()
        -mRegDumpStruct: REGDUMP_EXTENDED
    }
    class WordEditDialog {
        +setup(QString title, duint defVal, int byteCount)
        +getVal() duint
        -mValidateThread: ValidateExpressionThread
    }
    class CalculatorDialog {
        +validateExpression(QString expression)
        -mValidateThread: ValidateExpressionThread
    }

    CPURegistersView --|> RegistersView : "Inherits"
    CPURegistersView ..> WordEditDialog : "Launches_for_GPR_Edit"
    CPURegistersView ..> CalculatorDialog : "Expression_Evaluation"
```
Sources: [src/gui/Src/Gui/RegistersView.h:11-12](), [src/gui/Src/Gui/CPURegistersView.h:17-21](), [src/gui/Src/Gui/WordEditDialog.h:16-25](), [src/gui/Src/Gui/CalculatorDialog.cpp:43-65]()

---

## Trace Registers and Replay

In the Trace View, the `TraceRegisters` widget (`src/gui/Src/Tracer/TraceRegisters.h` [src/gui/Src/Tracer/TraceRegisters.h:7-8](), `src/gui/Src/Tracer/TraceRegisters.cpp` [src/gui/Src/Tracer/TraceRegisters.cpp:12-42]()) displays the CPU state associated with a specific instruction in the trace log.

*   **Static Display**: Unlike `CPURegistersView`, it does not poll the engine via bridge signals. Instead, it is populated via `setRegisters(REGDUMP* registers, const REGDUMP* previousRegisters)` when the user selects a row in the `TraceBrowser` [src/gui/Src/Tracer/TraceRegisters.cpp:44-52]().
*   **Replay Integration**: It includes a "Set as current value" action (`onSetCurrentRegister()`) that writes a historical register value back into the live CPU state, facilitating time-travel debugging workflows [src/gui/Src/Tracer/TraceRegisters.cpp:19-20](), [src/gui/Src/Tracer/TraceRegisters.cpp:164-186]().
*   **AVX-512 Limitation**: Trace register storage in `TraceRegisters` explicitly deletes `SIMDAlwaysShowAVX512` in its constructor, indicating limited support for full 512-bit ZMM states in the current trace file format [src/gui/Src/Tracer/TraceRegisters.cpp:31-32]().

Sources: [src/gui/Src/Tracer/TraceRegisters.h:7-35](), [src/gui/Src/Tracer/TraceRegisters.cpp:12-52](), [src/gui/Src/Tracer/TraceRegisters.cpp:164-186]()

---

# Page: Graph View: Control Flow Visualization

# Graph View: Control Flow Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/themes/Dark/style.ini](bin/themes/Dark/style.ini)
- [src/bridge/bridgegraph.h](src/bridge/bridgegraph.h)
- [src/dbg/analysis/advancedanalysis.cpp](src/dbg/analysis/advancedanalysis.cpp)
- [src/dbg/analysis/recursiveanalysis.cpp](src/dbg/analysis/recursiveanalysis.cpp)
- [src/dbg/analysis/recursiveanalysis.h](src/dbg/analysis/recursiveanalysis.h)
- [src/gui/Src/Gui/AppearanceDialog.cpp](src/gui/Src/Gui/AppearanceDialog.cpp)
- [src/gui/Src/Gui/DisassemblerGraphView.cpp](src/gui/Src/Gui/DisassemblerGraphView.cpp)
- [src/gui/Src/Gui/DisassemblerGraphView.h](src/gui/Src/Gui/DisassemblerGraphView.h)
- [src/gui/Src/Utils/Configuration.cpp](src/gui/Src/Utils/Configuration.cpp)

</details>



The Graph View provides graphical control flow visualization for disassembled functions within x64dbg. It maps basic blocks to nodes and control transfer instructions to directed edges, offering interactive navigation, zooming, token highlighting, and trace overlays. The subsystem is implemented via `DisassemblerGraphView` [src/gui/Src/Gui/DisassemblerGraphView.h:27-28]() within the Qt GUI layer (`src/gui`), communicating with the debugging engine (`src/dbg`) via the Bridge C-API (`src/bridge`).

Sources: [src/gui/Src/Gui/DisassemblerGraphView.h:27-28]()

## Architecture and Data Flow

The Graph View operates on an asynchronous ingestion model where the debugger engine (`RecursiveAnalysis`) performs control flow analysis and pushes graph descriptions to the GUI layer via bridge signals.

### BridgeCFGraphList Ingestion
The GUI receives graph topologies encapsulated in the `BridgeCFGraphList` structure [src/bridge/bridgegraph.h:26-31](). This container holds an array of `BridgeCFNodeList` entries [src/bridge/bridgegraph.h:10-24](), each describing basic block boundaries (`start`, `end`), instruction counts (`icount`), terminal flags (`terminal`), and branch targets (`brtrue`, `brfalse`).

`DisassemblerGraphView` [src/gui/Src/Gui/DisassemblerGraphView.h:27-28]() connects to signals emitted by the `Bridge` subsystem:
* `loadGraph(BridgeCFGraphList*, duint)`: Invoked when structural analysis completes, mapped to `DisassemblerGraphView::loadGraphSlot` [src/gui/Src/Gui/DisassemblerGraphView.cpp:66]().
* `updateGraph()`: Triggers a redraw via `DisassemblerGraphView::updateGraphSlot` [src/gui/Src/Gui/DisassemblerGraphView.cpp:68]().
* `getCurrentGraph(BridgeCFGraphList*)`: Synchronizes graph data queries [src/gui/Src/Gui/DisassemblerGraphView.cpp:71]().
* `dbgStateChanged(DBGSTATE)`: Handles engine state transitions [src/gui/Src/Gui/DisassemblerGraphView.cpp:72]().

Internal graph states are cleared and reset via `DisassemblerGraphView::resetGraph` [src/gui/Src/Gui/DisassemblerGraphView.cpp:85-106](), which initializes the internal block map and `Analysis` structures [src/gui/Src/Gui/DisassemblerGraphView.h:177-194]().

Title: "Graph Data Ingestion Flow"
```mermaid
graph TD
    RecursiveAnalysis["RecursiveAnalysis::Analyse"] --> BridgeCFGraph["BridgeCFGraph"]
    BridgeCFGraph --> BridgeCFNode["BridgeCFNode"]
    BridgeCFNode --> BridgeCFNodeList["BridgeCFNodeList"]
    BridgeCFGraph --> BridgeCFGraphList["BridgeCFGraphList"]
    BridgeCFGraphList -- "loadGraph(BridgeCFGraphList*, duint)" --> DisassemblerGraphView["DisassemblerGraphView::loadGraphSlot"]
    DisassemblerGraphView --> DisassemblerBlock["DisassemblerGraphView::DisassemblerBlock"]
```
Sources: [src/bridge/bridgegraph.h:26-110](), [src/gui/Src/Gui/DisassemblerGraphView.cpp:66-106](), [src/dbg/analysis/recursiveanalysis.cpp:22-27]()

## Layout Engine

The layout engine supports three structural configurations governed by the `LayoutType` enumeration (`Wide`, `Medium`, `Narrow`) [src/gui/Src/Gui/DisassemblerGraphView.h:196-201](), defaulting to `Medium` [src/gui/Src/Gui/DisassemblerGraphView.cpp:26]().

### Basic Block Layout and Edge Routing
Each `DisassemblerBlock` [src/gui/Src/Gui/DisassemblerGraphView.h:149-168]() wraps a `Block` structure containing instruction lists (`instrs`) and metadata. The layout calculation resolves:
1. **Block Dimensions**: Computes `x`, `y`, `width`, and `height` based on font metrics and instruction line counts [src/gui/Src/Gui/DisassemblerGraphView.h:160-163]().
2. **Edge Path Generation**: Produces `DisassemblerEdge` objects containing a sequence of `Point` coordinates (`row`, `col`, `index`) [src/gui/Src/Gui/DisassemblerGraphView.h:33-57]().

Orthogonal Manhattan routing is utilized to connect block exit points to destination entries, avoiding overlapping geometries and storing final coordinates in `QPolygonF polyline` [src/gui/Src/Gui/DisassemblerGraphView.h:47]().

Sources: [src/gui/Src/Gui/DisassemblerGraphView.h:33-57](), [src/gui/Src/Gui/DisassemblerGraphView.h:149-201](), [src/gui/Src/Gui/DisassemblerGraphView.cpp:26]()

## Rendering Pipeline

Rendering is executed via the overridden `paintEvent` mechanism, dispatching to specialized rendering routines depending on the current zoom level and configuration parameters.

| Renderer Function | Operational Purpose | Zoom Threshold / Condition |
| :--- | :--- | :--- |
| `paintNormal` | Renders detailed instruction tokens, opcodes, and edge lines. | `zoomLevel > zoomOverviewValue` [src/gui/Src/Gui/DisassemblerGraphView.cpp:38]() |
| `paintOverview` | Renders simplified bounding boxes and minimal edges without text. | `zoomLevel <= zoomOverviewValue` [src/gui/Src/Gui/DisassemblerGraphView.cpp:38]() |
| `adjustSize` | Handles scaled rendering calculations during free zoom mode. | Active when `graphZoomMode` is true [src/gui/Src/Gui/DisassemblerGraphView.cpp:128]()

### Token Rendering and Trace Overlays
* **Instruction Tokens**: Text within blocks is formatted using `RichTextPainter::List` [src/gui/Src/Gui/DisassemblerGraphView.h:62]() backed by `CachedFontMetrics` to optimize syntax coloring.
* **Heatmap Trace Overlay**: Tracing coverage modifies instruction backgrounds using configuration keys like `DisassemblyTracedBackgroundColor` [src/gui/Src/Utils/Configuration.cpp:43]().
* **Shadows and Exits**: Special control-flow markers (`terminal`, `indirectcall`) trigger dedicated visual shadow rendering around block boundaries [src/gui/Src/Gui/DisassemblerGraphView.h:145-146]().

Title: "Rendering Pipeline and Styling Execution"
```mermaid
graph TD
    DisassemblerGraphView["DisassemblerGraphView::paintEvent"] --> PaintNormal["DisassemblerGraphView::paintNormal"]
    DisassemblerGraphView --> PaintOverview["DisassemblerGraphView::paintOverview"]
    PaintNormal --> RichTextPainter["RichTextPainter::paintRichText"]
    PaintNormal --> CachedFontMetrics["CachedFontMetrics"]
    PaintNormal --> Configuration["Configuration::ConfigColor"]
    ZydisTokenizer["ZydisTokenizer"] --> Text["DisassemblerGraphView::Text"]
    Text --> RichTextPainter
```
Sources: [src/gui/Src/Gui/DisassemblerGraphView.cpp:38-128](), [src/gui/Src/Gui/DisassemblerGraphView.h:62-146](), [src/gui/Src/Utils/Configuration.cpp:43]()

## Interaction Modes

### Token Highlighting Mode
When activated (`mHighlightingModeEnabled`), selecting a token (such as a register or mnemonic) highlights all identical tokens across the graph [src/gui/Src/Gui/DisassemblerGraphView.h:91-92](). The `Text::updateHighlighting` function parses `lineTokens` and dynamically adjusts foreground and background colors in the `RichTextPainter` list elements matching `mHighlightToken` [src/gui/Src/Gui/DisassemblerGraphView.h:75-103]().

### Navigation and Synchronization
* **Zoom Control**: Scaled view navigation is managed via `Gui/GraphZoomMode`, adjusting scaling metrics and viewport translation offsets inside `adjustSize` [src/gui/Src/Gui/DisassemblerGraphView.cpp:34](), [src/gui/Src/Gui/DisassemblerGraphView.cpp:121-182]().
* **Cursor Positioning**: `get_cursor_pos` and `set_cursor_pos` synchronize instruction selection states between the graph view and standard linear disassembly windows [src/gui/Src/Gui/DisassemblerGraphView.h:215-216]().
* **Cross-References**: Integrated with `XrefBrowseDialog` for navigating call targets and data references [src/gui/Src/Gui/DisassemblerGraphView.cpp:6]().

Sources: [src/gui/Src/Gui/DisassemblerGraphView.cpp:6-34](), [src/gui/Src/Gui/DisassemblerGraphView.cpp:121-182](), [src/gui/Src/Gui/DisassemblerGraphView.h:75-103](), [src/gui/Src/Gui/DisassemblerGraphView.h:215-216]()

## Configuration and Themes

Visual parameters including node fills, branch line colors, and selection markers are managed via the `Configuration` singleton [src/gui/Src/Utils/Configuration.cpp:11-21]() and editable through `AppearanceDialog` [src/gui/Src/Gui/AppearanceDialog.cpp:11-29]().

Key configuration identifiers include:
* `DisassemblyBackgroundColor`: Base background color for graph rendering surfaces [src/gui/Src/Utils/Configuration.cpp:41]().
* `DisassemblyCipBackgroundColor`: Highlight background for the active instruction pointer [src/gui/Src/Utils/Configuration.cpp:32]().
* `DisassemblyConditionalJumpLineTrueColor`: Edge color for taken conditional branches [src/gui/Src/Utils/Configuration.cpp:48]().
* Theme-specific definitions in `bin/themes/Dark/style.ini` such as `GraphBrtrueColor`, `GraphBrfalseColor`, and `GraphJmpColor` [bin/themes/Dark/style.ini:82-88]().

Sources: [src/gui/Src/Utils/Configuration.cpp:11-65](), [src/gui/Src/Gui/AppearanceDialog.cpp:11-29](), [bin/themes/Dark/style.ini:80-91]()

---

# Page: Memory Map and Symbol Views

# Memory Map and Symbol Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/gui/Src/BasicView/AbstractStdTable.cpp](src/gui/Src/BasicView/AbstractStdTable.cpp)
- [src/gui/Src/BasicView/AbstractStdTable.h](src/gui/Src/BasicView/AbstractStdTable.h)
- [src/gui/Src/BasicView/SearchListView.cpp](src/gui/Src/BasicView/SearchListView.cpp)
- [src/gui/Src/BasicView/SearchListView.h](src/gui/Src/BasicView/SearchListView.h)
- [src/gui/Src/BasicView/StdIconSearchListView.cpp](src/gui/Src/BasicView/StdIconSearchListView.cpp)
- [src/gui/Src/BasicView/StdIconSearchListView.h](src/gui/Src/BasicView/StdIconSearchListView.h)
- [src/gui/Src/BasicView/StdIconTable.cpp](src/gui/Src/BasicView/StdIconTable.cpp)
- [src/gui/Src/BasicView/StdIconTable.h](src/gui/Src/BasicView/StdIconTable.h)
- [src/gui/Src/BasicView/StdSearchListView.cpp](src/gui/Src/BasicView/StdSearchListView.cpp)
- [src/gui/Src/BasicView/StdSearchListView.h](src/gui/Src/BasicView/StdSearchListView.h)
- [src/gui/Src/BasicView/StdTableSearchList.cpp](src/gui/Src/BasicView/StdTableSearchList.cpp)
- [src/gui/Src/Gui/MemoryMapView.cpp](src/gui/Src/Gui/MemoryMapView.cpp)
- [src/gui/Src/Gui/MemoryMapView.h](src/gui/Src/Gui/MemoryMapView.h)
- [src/gui/Src/Gui/ScriptView.cpp](src/gui/Src/Gui/ScriptView.cpp)
- [src/gui/Src/Gui/ScriptView.h](src/gui/Src/Gui/ScriptView.h)
- [src/gui/Src/Gui/SymbolView.cpp](src/gui/Src/Gui/SymbolView.cpp)
- [src/gui/Src/Gui/SymbolView.h](src/gui/Src/Gui/SymbolView.h)
- [src/gui/Src/Gui/XrefBrowseDialog.cpp](src/gui/Src/Gui/XrefBrowseDialog.cpp)
- [src/gui/Src/Gui/XrefBrowseDialog.h](src/gui/Src/Gui/XrefBrowseDialog.h)
- [src/gui/Src/Gui/ZehSymbolTable.cpp](src/gui/Src/Gui/ZehSymbolTable.cpp)
- [src/gui/Src/Gui/ZehSymbolTable.h](src/gui/Src/Gui/ZehSymbolTable.h)

</details>



The Memory Map and Symbol views provide comprehensive inspection into the target process's virtual address space, loaded modules, symbol tables, and cross-references. These views rely on a high-performance table rendering hierarchy supporting custom painting, rich text, multi-column sorting, and shadow-list filtering.

---

## Abstract Table Rendering Architecture

All tabular views in x64dbg, including the memory map and symbol lists, inherit from a common base class hierarchy designed for large datasets and custom cell rendering.

### Class Hierarchy and Rendering
1.  **`AbstractTableView`**: Root widget inheriting from `QAbstractScrollArea`. Manages scrollbar scaling for 64-bit address spaces, row heights, and column resizing.
2.  **`AbstractStdTable`**: Inherits from `AbstractTableView`, introducing standard features like context menus, multi-row/single-row selection state machines, and base CIP/breakpoint highlighting [src/gui/Src/BasicView/AbstractStdTable.h:5-10]().
3.  **`StdTable`**: Implements raw data storage vectors and multi-column sorting logic.
4.  **`StdIconTable`**: Extends `StdTable` to support rendering icons in designated columns, such as the module party icon [src/gui/Src/BasicView/StdIconTable.h:6-7](). It overrides `StdIconTable::paintContent` to correctly layer background selection highlights and icon painting [src/gui/Src/BasicView/StdIconTable.cpp:57-77]().

Title: "EngineToUiDataFlow"
```mermaid
graph TD
    subgraph EngineSpace["Engine Space"]
        A["DbgMemMap"]
        B["DbgModEnum"]
        S["DbgGetSymbolInfo"]
    end

    subgraph BridgeLayer["Bridge Layer"]
        C["GUIMSG_REFRESH_MEMMAP"]
        D["GUIMSG_REFRESH_SYMBOLS"]
    end

    subgraph GUILayerClasses["GUI Layer Classes"]
        E["Bridge::updateMemory"]
        F["MemoryMapView::refreshMapSlot"]
        G["Bridge::repaintTableView"]
        H["ZehSymbolTable::getCellContent"]
        I["StdIconTable::paintContent"]
    end

    A --> C
    B --> D
    C --> E
    D --> G
    E --> F
    G --> F
    F --> I
    H -- "calls" --> S
    I -- "calls" --> H
```
Sources: [src/gui/Src/Gui/MemoryMapView.cpp:36-42](), [src/gui/Src/Gui/SymbolView.cpp:40-50](), [src/gui/Src/BasicView/StdIconTable.cpp:57-77]()

Sources: [src/gui/Src/BasicView/AbstractStdTable.h:5-10](), [src/gui/Src/BasicView/StdIconTable.h:6-7](), [src/gui/Src/BasicView/StdIconTable.cpp:57-77]()

---

## Memory Map View

The `MemoryMapView` class (`src/gui/Src/Gui/MemoryMapView.cpp`) provides a detailed, searchable breakdown of the target process memory allocation layout. It connects directly to bridge notification signals to automatically refresh when memory or debugger state changes [src/gui/Src/Gui/MemoryMapView.cpp:36-42]().

### Features and Implementation
*   **Columns**: Displays virtual addresses (`ColAddress`), size (`ColSize`), party tags (`ColParty`), page information (`ColPageInfo`), content descriptions (`ColContent`), allocation types (`ColAllocation`), current page protection (`ColCurProtect`), and initial protection flags (`ColAllocProtect`) [src/gui/Src/Gui/MemoryMapView.cpp:25-32](), [src/gui/Src/Gui/MemoryMapView.h:50-60]().
*   **Protection Modification**: Invokes memory protection dialogs via `pageMemoryRightsSlot()` [src/gui/Src/Gui/MemoryMapView.cpp:67-68]().
*   **Memory Breakpoints**: The context menu configures single-shot or persistent memory access, read, write, or execute breakpoints using command strings like `bpm $, 0, a` [src/gui/Src/Gui/MemoryMapView.cpp:82-127]().
*   **Cross-View Navigation**: Provides quick actions (`mFollowDump`, `mFollowDisassembly`, `mFollowSymbols`) to follow selected regions in the Dump, Disassembler, or Symbols views [src/gui/Src/Gui/MemoryMapView.cpp:53-65]().

Sources: [src/gui/Src/Gui/MemoryMapView.cpp:16-48](), [src/gui/Src/Gui/MemoryMapView.h:50-60]()

---

## Symbol View and ZehSymbolTable

The `SymbolView` composite widget coordinates module exploration and symbol resolution [src/gui/Src/Gui/SymbolView.cpp:165-174](). It integrates a `ModuleStdTable` on the left and a search-filtered `ZehSymbolTable` on the right within a splitter layout [src/gui/Src/Gui/SymbolView.cpp:187-202]().

### Module List (`ModuleStdTable`)
Tracks loaded modules, displaying base addresses (`ColBase`), names (`ColModule`), party status (`ColParty`), file paths (`ColPath`), and symbol loading states (`ColStatus`) [src/gui/Src/Gui/SymbolView.cpp:18-23](). It dynamically colors text based on symbol status (`MODSYMUNLOADED`, `MODSYMLOADING`, `MODSYMLOADED`) and module party (`DbgFunctions()->ModGetParty`) [src/gui/Src/Gui/SymbolView.cpp:108-116]().

### Symbol Table (`ZehSymbolTable`)
The `ZehSymbolTable` class (`src/gui/Src/Gui/ZehSymbolTable.cpp`) manages exports, imports, and debugging symbols. It utilizes a recursive mutex (`QMutex mMutex`) to ensure thread-safe data access during asynchronous symbol enumeration and sorting [src/gui/Src/Gui/ZehSymbolTable.cpp:38-41]().

Title: "SymbolViewArchitecture"
```mermaid
graph TD
    subgraph BridgeLayer["Bridge Layer"]
        A["Bridge::updateSymbolList"]
    end

    subgraph GUISymbolSubsystemClasses["GUI Symbol Subsystem Classes"]
        B["SymbolView"]
        C["ModuleStdTable"]
        D["SymbolSearchList"]
        E["ZehSymbolTable"]
        F["SearchListView"]
    end

    subgraph DebuggerEngineFunctions["Debugger Engine Functions"]
        G["DbgFunctions()->ModSymbolStatus"]
        H["DbgGetSymbolInfo"]
    end

    A --> B
    B --> C
    B --> F
    F --> D
    D --> E
    C --> G
    E --> H
```
Sources: [src/gui/Src/Gui/SymbolView.cpp:25-90](), [src/gui/Src/Gui/SymbolView.cpp:165-202](), [src/gui/Src/Gui/ZehSymbolTable.cpp:38-93]()

Sources: [src/gui/Src/Gui/SymbolView.cpp:18-145](), [src/gui/Src/Gui/SymbolView.cpp:165-212](), [src/gui/Src/Gui/ZehSymbolTable.cpp:38-93]()

---

## SearchListView Shadow-List Filtering Architecture

The `SearchListView` widget (`src/gui/Src/BasicView/SearchListView.cpp`) implements a shadow-list filtering architecture used across symbols and reference views [src/gui/Src/BasicView/SearchListView.cpp:10-33](). It maintains two parallel table instances: the full master list (`mList`) and the filtered subset (`mSearchList`) wrapped by an `AbstractSearchList` provider [src/gui/Src/BasicView/SearchListView.cpp:30-38]().

### Filtering Pipeline and Thread Safety
1.  **Input Event**: User typing in `mSearchBox` triggers a debouncing `mTypingTimer` [src/gui/Src/BasicView/SearchListView.cpp:107-109]().
2.  **Filter Execution**: `filterEntries()` hides the master table, displays the search list table, and evaluates each row against case-insensitive text matching or regular expressions (`mRegexCheckbox`) [src/gui/Src/BasicView/SearchListView.cpp:127-165]().
3.  **Thread Locking**: Implementations like `SymbolSearchList::lock()` acquire recursive mutex locks on both tables to prevent race conditions during background symbol loading and filtering [src/gui/Src/Gui/SymbolView.cpp:40-50]().
4.  **Table Population**: `StdTableSearchList::filter()` collects matching row indices and populates `mSearchList` [src/gui/Src/BasicView/StdTableSearchList.cpp:4-37]().

Sources: [src/gui/Src/BasicView/SearchListView.cpp:10-171](), [src/gui/Src/Gui/SymbolView.cpp:25-90](), [src/gui/Src/BasicView/StdTableSearchList.cpp:4-37]()

---

## XrefBrowseDialog

The `XrefBrowseDialog` class (`src/gui/Src/Gui/XrefBrowseDialog.cpp`) provides a dedicated dialog for browsing cross-references (`XREF_RECORD`) to a specific memory address or function.

### Implementation Details
*   **Data Retrieval**: Queries xref records via `DbgXrefGet()` and sorts them by reference type and address [src/gui/Src/Gui/XrefBrowseDialog.cpp:53-65]().
*   **Disassembly Integration**: Resolves instruction disassembly for each reference using `GuiGetDisassembly()` [src/gui/Src/Gui/XrefBrowseDialog.cpp:71-79]().
*   **Context Menus**: Provides quick actions for toggling breakpoints on selected or all xrefs, as well as setting hardware and memory breakpoints [src/gui/Src/Gui/XrefBrowseDialog.cpp:85-160]().

Sources: [src/gui/Src/Gui/XrefBrowseDialog.cpp:1-168](), [src/gui/Src/Gui/XrefBrowseDialog.h:1-50]()

---

# Page: Trace View and Execution Recording

# Trace View and Execution Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/Src/Tracer/TraceBrowser.cpp](src/gui/Src/Tracer/TraceBrowser.cpp)
- [src/gui/Src/Tracer/TraceBrowser.h](src/gui/Src/Tracer/TraceBrowser.h)
- [src/gui/Src/Tracer/TraceDump.cpp](src/gui/Src/Tracer/TraceDump.cpp)
- [src/gui/Src/Tracer/TraceDump.h](src/gui/Src/Tracer/TraceDump.h)
- [src/gui/Src/Tracer/TraceFileDump.cpp](src/gui/Src/Tracer/TraceFileDump.cpp)
- [src/gui/Src/Tracer/TraceFileDump.h](src/gui/Src/Tracer/TraceFileDump.h)
- [src/gui/Src/Tracer/TraceFileReader.cpp](src/gui/Src/Tracer/TraceFileReader.cpp)
- [src/gui/Src/Tracer/TraceFileReader.h](src/gui/Src/Tracer/TraceFileReader.h)
- [src/gui/Src/Tracer/TraceFileReaderInternal.h](src/gui/Src/Tracer/TraceFileReaderInternal.h)
- [src/gui/Src/Tracer/TraceFileSearch.cpp](src/gui/Src/Tracer/TraceFileSearch.cpp)
- [src/gui/Src/Tracer/TraceFileSearch.h](src/gui/Src/Tracer/TraceFileSearch.h)
- [src/gui/Src/Tracer/TraceInfoBox.cpp](src/gui/Src/Tracer/TraceInfoBox.cpp)
- [src/gui/Src/Tracer/TraceInfoBox.h](src/gui/Src/Tracer/TraceInfoBox.h)
- [src/gui/Src/Tracer/TraceManager.cpp](src/gui/Src/Tracer/TraceManager.cpp)
- [src/gui/Src/Tracer/TraceManager.h](src/gui/Src/Tracer/TraceManager.h)
- [src/gui/Src/Tracer/TraceWidget.cpp](src/gui/Src/Tracer/TraceWidget.cpp)
- [src/gui/Src/Tracer/TraceWidget.h](src/gui/Src/Tracer/TraceWidget.h)

</details>



The Trace View system in x64dbg provides a comprehensive interface for recording and analyzing the execution history of a debuggee. It consists of a binary trace file format, a high-performance parser, and a set of specialized UI components that allow users to replay execution, inspect register states at any point in time, and view historical memory modifications.

---

## 1. System Architecture and Component Hierarchy

The tracing subsystem is centered around `TraceWidget` [src/gui/Src/Tracer/TraceWidget.h:23-28](), which acts as a container for the instruction history table (`TraceBrowser`) [src/gui/Src/Tracer/TraceBrowser.h:12-17]() and its associated state views (`TraceRegisters`, `TraceDump`, `TraceStack`, `TraceInfoBox`) [src/gui/Src/Tracer/TraceWidget.h:67-73](). Data is supplied by `TraceFileReader` [src/gui/Src/Tracer/TraceFileReader.h:16-25](), which manages the loading and caching of binary `.trace` files.

The following diagram bridges natural language functional areas to exact code entities in the codebase:

**Trace View Architecture & Code Entities**
```mermaid
graph TD
    TraceWidget["TraceWidget"] --> TraceBrowser["TraceBrowser"]
    TraceWidget --> TraceRegisters["TraceRegisters"]
    TraceWidget --> TraceDump["TraceDump"]
    TraceWidget --> TraceStack["TraceStack"]
    TraceWidget --> TraceInfoBox["TraceInfoBox"]
    TraceWidget --> TraceFileReader["TraceFileReader"]
    TraceFileReader --> TraceFileParser["TraceFileParser"]
    TraceFileReader --> TraceFileDump["TraceFileDump"]
    TraceDump --> TraceFileDumpMemoryPage["TraceFileDumpMemoryPage"]
    TraceFileDumpMemoryPage --> TraceFileDump
    TraceBrowser --> TraceFileReader
    TraceBrowser --> TraceXrefBrowseDialog["TraceXrefBrowseDialog"]
```
Sources: [src/gui/Src/Tracer/TraceWidget.cpp:16-93](), [src/gui/Src/Tracer/TraceBrowser.h:12-204](), [src/gui/Src/Tracer/TraceFileReader.h:16-96](), [src/gui/Src/Tracer/TraceWidget.h:10-17]()

---

## 2. Trace File Format and Parsing

x64dbg uses a custom binary format for execution traces (typically `.trace32` or `.trace64`). `TraceFileReader` [src/gui/Src/Tracer/TraceFileReader.h:16-25]() handles the lifecycle of these files, using a background `TraceFileParser` [src/gui/Src/Tracer/TraceFileReader.h:89]() thread to index the data without blocking the UI.

### Key Data Structures
*   **`TRACEINDEX`**: A unique identifier for each recorded instruction, defined as a `DWORD` sequence number [src/gui/Src/Tracer/TraceFileDump.h:9]().
*   **`TraceFilePage`**: The file is divided into pages to allow random access and efficient memory management. The reader caches these pages to handle large trace files [src/gui/Src/Tracer/TraceFileReader.cpp:174-187]().
*   **`TraceFileDump`**: A specialized container using a `std::map<Key, DumpRecord>` to store memory modifications [src/gui/Src/Tracer/TraceFileDump.h:64](). It maps a `Key` (Address + `TRACEINDEX`) to a `DumpRecord` containing `oldData` and `newData` bytes [src/gui/Src/Tracer/TraceFileDump.h:14-31](). The `Key` comparison operator is inverted to allow `lower_bound()` to efficiently find the last memory access at a specific index [src/gui/Src/Tracer/TraceFileDump.h:18-22]().

### Execution Recording Control
Recording is toggled via `TraceBrowser::toggleTraceRecording` [src/gui/Src/Tracer/TraceBrowser.cpp:74-104](), which issues the `StartTraceRecording` or `StopTraceRecording` commands to the debugger engine via `DbgCmdExecDirect` [src/gui/Src/Tracer/TraceBrowser.cpp:80-100](). The function `isRecording()` queries the engine state using the expression `tr.isrecording()` [src/gui/Src/Tracer/TraceBrowser.cpp:69-72]().

Sources: [src/gui/Src/Tracer/TraceFileReader.cpp:27-56](), [src/gui/Src/Tracer/TraceFileDump.cpp:12-37](), [src/gui/Src/Tracer/TraceFileDump.h:9-31](), [src/gui/Src/Tracer/TraceBrowser.cpp:69-104](), [src/gui/Src/Tracer/TraceFileReader.h:16-96]()

---

## 3. TraceBrowser and Instruction Navigation

`TraceBrowser` [src/gui/Src/Tracer/TraceBrowser.h:12-17]() inherits from `AbstractTableView` to display the chronological list of executed instructions. 

### Key Features
*   **Columns**: Displays Index, Address, Opcode, Disassembly, Registers, Memory, and Comments [src/gui/Src/Tracer/TraceBrowser.cpp:18-24]().
*   **Rich Text Rendering**: Uses `RichTextPainter` to provide syntax highlighting and relocation underlines via `TraceBrowser::getRichBytes` [src/gui/Src/Tracer/TraceBrowser.cpp:156-189]().
*   **CPU Synchronization**: Automatically synchronizes the main CPU view with the selected trace index when `TraceSyncCpu` is enabled [src/gui/Src/Tracer/TraceBrowser.cpp:38-40]().

Sources: [src/gui/Src/Tracer/TraceBrowser.cpp:16-58](), [src/gui/Src/Tracer/TraceFileReader.cpp:216-222](), [src/gui/Src/Tracer/TraceBrowser.h:40-49]()

---

## 4. State Replay Views (`TraceRegisters`, `TraceDump`, `TraceStack`, `TraceInfoBox`)

When a user selects a row in `TraceBrowser`, the `TraceWidget::traceSelectionChanged` slot updates auxiliary views to show processor and memory states at that specific `TRACEINDEX` [src/gui/Src/Tracer/TraceWidget.cpp:106-138]().

### State Replay Data Flow
```mermaid
sequenceDiagram
    participant TraceBrowser as "TraceBrowser"
    participant TraceWidget as "TraceWidget"
    participant TraceFileReader as "TraceFileReader"
    participant TraceFileDump as "TraceFileDump"
    
    TraceBrowser->>TraceWidget: "selectionChanged(TRACEINDEX)"
    TraceWidget->>TraceFileReader: "Registers(TRACEINDEX)"
    TraceWidget->>TraceFileReader: "buildDumpTo(TRACEINDEX)"
    TraceFileReader->>TraceFileDump: "getBytes(addr, size, index, buffer)"
    TraceFileDump-->>TraceFileReader: "historical bytes"
    TraceFileReader-->>TraceWidget: "updated REGDUMP context"
    TraceWidget->>TraceRegisters: "setRegisters(&registers, previousRegistersPtr)"
    TraceWidget->>TraceInfoBox: "update(selection, mTraceFile, registers)"
    TraceWidget->>TraceDump: "reloadData()"
    TraceWidget->>TraceStack: "reloadData()"
```
Sources: [src/gui/Src/Tracer/TraceWidget.cpp:106-138](), [src/gui/Src/Tracer/TraceFileDump.cpp:56-140](), [src/gui/Src/Tracer/TraceFileDump.h:70-83]()

### Memory Reconstruction
`TraceFileDump::getBytes` [src/gui/Src/Tracer/TraceFileDump.cpp:56-140]() reconstructs memory contents at any historical point by querying the delta map using `lower_bound`. It prioritizes `oldData` of the current instruction or `newData` depending on the requested index relative to the recorded mutation. `TraceFileDumpMemoryPage` wraps this functionality to implement the `MemoryPage` interface required by `TraceDump` and `TraceStack` [src/gui/Src/Tracer/TraceFileDump.h:70-83]().

### TraceInfoBox Integration
`TraceInfoBox` evaluates instruction operands, branch target conditions (taken/not taken), and resolved memory operand values against the register context of the selected trace index [src/gui/Src/Tracer/TraceWidget.cpp:122](). The `TraceInfoBox::update` method [src/gui/Src/Tracer/TraceInfoBox.cpp:38-39]() populates the info box with details like jump conditions and memory operand values, including their old and new states [src/gui/Src/Tracer/TraceInfoBox.cpp:61-162]().

Sources: [src/gui/Src/Tracer/TraceWidget.cpp:106-138](), [src/gui/Src/Tracer/TraceFileDump.cpp:56-140](), [src/gui/Src/Tracer/TraceFileDump.h:70-83](), [src/gui/Src/Tracer/TraceInfoBox.cpp:38-162]()

---

## 5. Trace File Search and Analysis

The tracing subsystem supports searching through recorded instruction and memory history.

*   **`TraceFileSearchConstantRange`**: Scans all recorded register contexts and memory accesses for values within a specific numerical range [src/gui/Src/Tracer/TraceFileSearch.cpp:14-90]().
*   **`TraceFileSearchMemReference`**: Uses `TraceFileDump` indexes to find all instructions accessing a specific memory address range [src/gui/Src/Tracer/TraceFileSearch.cpp:92-154]().
*   **`TraceXrefBrowseDialog`**: Provides a dedicated UI dialog to inspect cross-references within trace data and jump directly to target indices via callback functions [src/gui/Src/Tracer/TraceWidget.cpp:140-151]().

Sources: [src/gui/Src/Tracer/TraceFileSearch.cpp:14-154](), [src/gui/Src/Tracer/TraceWidget.cpp:140-151]()

---

# Page: Breakpoints, Watch, and Reference Views

# Breakpoints, Watch, and Reference Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/handles.cpp](src/dbg/handles.cpp)
- [src/dbg/handles.h](src/dbg/handles.h)
- [src/dbg/ntdll/ntdll.h](src/dbg/ntdll/ntdll.h)
- [src/dbg/tcpconnections.cpp](src/dbg/tcpconnections.cpp)
- [src/dbg/threading.cpp](src/dbg/threading.cpp)
- [src/dbg/threading.h](src/dbg/threading.h)
- [src/gui/Src/BasicView/ReferenceView.cpp](src/gui/Src/BasicView/ReferenceView.cpp)
- [src/gui/Src/BasicView/ReferenceView.h](src/gui/Src/BasicView/ReferenceView.h)
- [src/gui/Src/Gui/BreakpointsView.cpp](src/gui/Src/Gui/BreakpointsView.cpp)
- [src/gui/Src/Gui/BreakpointsView.h](src/gui/Src/Gui/BreakpointsView.h)
- [src/gui/Src/Gui/CallStackView.cpp](src/gui/Src/Gui/CallStackView.cpp)
- [src/gui/Src/Gui/CallStackView.h](src/gui/Src/Gui/CallStackView.h)
- [src/gui/Src/Gui/EditBreakpointDialog.cpp](src/gui/Src/Gui/EditBreakpointDialog.cpp)
- [src/gui/Src/Gui/EditBreakpointDialog.h](src/gui/Src/Gui/EditBreakpointDialog.h)
- [src/gui/Src/Gui/EditBreakpointDialog.ui](src/gui/Src/Gui/EditBreakpointDialog.ui)
- [src/gui/Src/Gui/HandlesView.cpp](src/gui/Src/Gui/HandlesView.cpp)
- [src/gui/Src/Gui/HandlesView.h](src/gui/Src/Gui/HandlesView.h)
- [src/gui/Src/Gui/NotesManager.cpp](src/gui/Src/Gui/NotesManager.cpp)
- [src/gui/Src/Gui/NotesManager.h](src/gui/Src/Gui/NotesManager.h)
- [src/gui/Src/Gui/ReferenceManager.cpp](src/gui/Src/Gui/ReferenceManager.cpp)
- [src/gui/Src/Gui/SEHChainView.cpp](src/gui/Src/Gui/SEHChainView.cpp)
- [src/gui/Src/Gui/SourceView.cpp](src/gui/Src/Gui/SourceView.cpp)
- [src/gui/Src/Gui/SourceView.h](src/gui/Src/Gui/SourceView.h)
- [src/gui/Src/Gui/SourceViewerManager.cpp](src/gui/Src/Gui/SourceViewerManager.cpp)
- [src/gui/Src/Gui/SourceViewerManager.h](src/gui/Src/Gui/SourceViewerManager.h)
- [src/gui/Src/Gui/ThreadView.cpp](src/gui/Src/Gui/ThreadView.cpp)
- [src/gui/Src/Gui/ThreadView.h](src/gui/Src/Gui/ThreadView.h)
- [src/gui/Src/Gui/WatchView.cpp](src/gui/Src/Gui/WatchView.cpp)
- [src/gui/Src/Gui/WatchView.h](src/gui/Src/Gui/WatchView.h)
- [src/gui/Src/Utils/Breakpoints.cpp](src/gui/Src/Utils/Breakpoints.cpp)
- [src/gui/Src/Utils/Breakpoints.h](src/gui/Src/Utils/Breakpoints.h)

</details>



This page details the implementation of diagnostic and state-tracking views in the x64dbg GUI (`src/gui/Src/Gui/` and `src/gui/Src/BasicView/`). These views provide interfaces for managing execution flow (`BreakpointsView`), monitoring expressions (`WatchView`), navigating search results (`ReferenceView`), and inspecting OS-level structures (`CallStackView`, `ThreadView`, `SEHChainView`, `HandlesView`, and `SourceView`).

## Breakpoints View (`BreakpointsView`)

The `BreakpointsView` class `[src/gui/Src/Gui/BreakpointsView.h:11]()` provides a centralized table for managing all types of breakpoints supported by the engine: software (`bp_normal`), hardware (`bp_hardware`), memory page (`bp_memory`), DLL librarian (`bp_dll`), and exception breakpoints (`bp_exception`) `[src/gui/Src/Gui/BreakpointsView.cpp:17-23]()`.

### Data Flow and Update Mechanism
The view maintains a local cache of breakpoint data in `mBps` (a vector of `Breakpoints::Data`) `[src/gui/Src/Gui/BreakpointsView.h:56]()`. It synchronizes with the debugger engine through the `updateBreakpoints()` signal emitted by `Bridge` `[src/gui/Src/Gui/BreakpointsView.cpp:32]()`.

1. **Engine Trigger**: The engine modifies the internal breakpoint database.
2. **Bridge Signal**: `Bridge::updateBreakpoints` is emitted `[src/gui/Src/Gui/BreakpointsView.cpp:32]()`.
3. **GUI Slot**: `BreakpointsView::updateBreakpointsSlot` calls engine functions to fetch the updated list `[src/gui/Src/Gui/BreakpointsView.cpp:32]()`.
4. **Rich Text Rendering**: For the "Disassembly" column, the view uses `QZydis` to disassemble the instruction at the breakpoint address and `RichTextPainter` to format syntax `[src/gui/Src/Gui/BreakpointsView.cpp:26-27]()`.

Title: "BreakpointsView Data Flow and Synchronization"
```mermaid
graph TD
    subgraph "Engine Space"
        EngineDB["BreakpointDatabase"]
    end

    subgraph "Bridge"
        BridgeSignal["Bridge::updateBreakpoints"]
    end

    subgraph "Code Entity Space (GUI)"
        BreakpointsView["BreakpointsView::updateBreakpointsSlot"]
        QZydis["QZydis"]
        StdTable["StdTable"]
    end

    EngineDB -->|"Modifies State"| BridgeSignal
    BridgeSignal -->|"Triggers Slot"| BreakpointsView
    BreakpointsView -->|"Requests Disassembly"| QZydis
    BreakpointsView -->|"Populates Rows"| StdTable
```
Sources: `[src/gui/Src/Gui/BreakpointsView.cpp:10-43]`, `[src/gui/Src/Gui/BreakpointsView.h:42-56]()`

### Breakpoint Interactions
User actions in the view (context menu or shortcuts) are translated into debugger commands via the `Breakpoints` utility class `[src/gui/Src/Utils/Breakpoints.cpp:13-45]()`.

| Action | Internal Command Example | Source |
| :--- | :--- | :--- |
| **Set** | `bp <addr>`, `bph <addr>`, `bpm <addr>` | `[src/gui/Src/Utils/Breakpoints.cpp:13-45]()` |
| **Enable** | `be <addr>`, `bphwe <addr>`, `bpme <addr>` | `[src/gui/Src/Utils/Breakpoints.cpp:65-91]()` |
| **Disable** | `bd <addr>`, `bphwd <addr>`, `bpmd <addr>` | `[src/gui/Src/Utils/Breakpoints.cpp:100-126]()` |
| **Remove** | `bc <addr>`, `bphc <addr>`, `bpmc <addr>` | `[src/gui/Src/Utils/Breakpoints.cpp:136-166]()` |

Sources: `[src/gui/Src/Gui/BreakpointsView.cpp:10-43]`, `[src/gui/Src/Gui/BreakpointsView.h:42-56]`, `[src/gui/Src/Utils/Breakpoints.cpp:13-166]()`

## Edit Breakpoint Dialog (`EditBreakpointDialog`)

The `EditBreakpointDialog` provides a specialized UI for configuring conditional breakpoints (`[src/gui/Src/Gui/EditBreakpointDialog.cpp:9-51]()`). It allows users to define logic that determines whether the debugger should break, log a message, or execute a command when the breakpoint is hit.

### Expression Validation
The dialog performs real-time validation of C-like expressions as the user types by invoking `DbgIsValidExpression` `[src/gui/Src/Gui/EditBreakpointDialog.cpp:127]()`. Valid expressions are highlighted with a green border, while invalid ones show a red border `[src/gui/Src/Gui/EditBreakpointDialog.cpp:128-134]()`.

### Configuration Fields
- **Break Condition**: A boolean expression evaluated when hit `[src/gui/Src/Gui/EditBreakpointDialog.cpp:63]()`.
- **Log Text**: A format string supporting variable expansion `[src/gui/Src/Gui/EditBreakpointDialog.cpp:67]()`.
- **Log Condition**: Evaluates whether logging should occur `[src/gui/Src/Gui/EditBreakpointDialog.cpp:68]()`.
- **Command Text**: A debugger command to execute on hit `[src/gui/Src/Gui/EditBreakpointDialog.cpp:69]()`.
- **Fast Resume**: Bypasses GUI notification if the break condition is false, improving performance for high-frequency breakpoints `[src/gui/Src/Gui/EditBreakpointDialog.cpp:64]()`.

Sources: `[src/gui/Src/Gui/EditBreakpointDialog.cpp:9-135]`, `[src/gui/Src/Utils/Breakpoints.cpp:1-253]()`

## Watch View (`WatchView`)

`WatchView` `[src/gui/Src/Gui/WatchView.cpp:7]()` allows monitoring the values of arbitrary expressions during debugging across multiple data types (integers, floats, ASCII/UTF-16 strings) `[src/gui/Src/Gui/WatchView.cpp:42-101]()`.

### Implementation Details
The view fetches data using `DbgGetWatchList` `[src/gui/Src/Gui/WatchView.cpp:34]()`. Each watch entry (`WATCHINFO`) contains an expression, evaluated value, type specifier, and a watchdog mode (`WATCHDOGMODE`) which triggers breaks on condition changes `[src/gui/Src/Gui/WatchView.cpp:41-126]()`.

Sources: `[src/gui/Src/Gui/WatchView.cpp:7-23]`, `[src/gui/Src/Gui/WatchView.cpp:33-128]()`

## Reference View (`ReferenceView`)

`ReferenceView` `[src/gui/Src/BasicView/ReferenceView.cpp:11]()` is an implementation of `StdSearchListView` used to display results from search operations such as references, strings, or patterns.

### Component Architecture
It embeds progress bars (`QProgressBar`) and summary labels to track long-running search tasks executed by the engine `[src/gui/Src/BasicView/ReferenceView.cpp:27-46]()`.

Title: "Reference Search Data Flow"
```mermaid
graph TD
    subgraph "Debugger Engine (DBG)"
        SearchOp["SearchOperation"]
        RefManager["ReferenceManager"]
    end

    subgraph "Bridge"
        SignalProgress["referenceSetProgress"]
        SignalData["referenceReloadData"]
    end

    subgraph "GUI (ReferenceView)"
        mSearchTotalProgress["QProgressBar"]
        stdList["StdSearchListView"]
    end

    SearchOp -->|"Update"| RefManager
    RefManager -->|"Emit"| SignalProgress
    RefManager -->|"Emit"| SignalData
    SignalProgress -->|"Slot"| RefViewProgress["ReferenceView::referenceSetProgressSlot"]
    SignalData -->|"Slot"| RefViewReload["ReferenceView::reloadDataSlot"]
    RefViewProgress --> mSearchTotalProgress
    RefViewReload --> stdList
```
Sources: `[src/gui/Src/BasicView/ReferenceView.cpp:11-61]`, `[src/gui/Src/BasicView/ReferenceView.cpp:109-127]()`

## Call Stack and Thread Views (`CallStackView`, `ThreadView`)

### CallStackView
`CallStackView` `[src/gui/Src/Gui/CallStackView.cpp:6]()` displays the execution thread's call hierarchy. It responds to `updateCallStack` signals `[src/gui/Src/Gui/CallStackView.cpp:23]()`.
- **Highlighting**: Supports filtering and highlighting frames by Module or Symbol `[src/gui/Src/Gui/CallStackView.cpp:68-75]`, `[src/gui/Src/Gui/CallStackView.cpp:117-150]()`.
- **Suspected Frames**: Toggles between verified return addresses and stack-scanned suspected frames using `BridgeSettingGetUint("Engine", "ShowSuspectedCallStack", ...)` `[src/gui/Src/Gui/CallStackView.cpp:83-94]()`.

### ThreadView
`ThreadView` lists all threads in the target process `[src/gui/Src/Gui/ThreadView.h:11]()`. Context menu actions translate directly into engine commands (`suspendthread`, `resumethread`, `switchthread`) `[src/gui/Src/Gui/ThreadView.cpp:28-33]()`. The `$` placeholder in command templates is dynamically replaced with the active thread ID at runtime `[src/gui/Src/Gui/ThreadView.cpp:118-123]()`.

Sources: `[src/gui/Src/Gui/CallStackView.cpp:6-30]`, `[src/gui/Src/Gui/CallStackView.cpp:117-150]`, `[src/gui/Src/Gui/ThreadView.cpp:24-35]`, `[src/gui/Src/Gui/ThreadView.cpp:118-140]`, `[src/gui/Src/Gui/ThreadView.h:11]()`

## OS Structure Views (`SEHChainView`, `HandlesView`)

### SEHChainView
`SEHChainView` inspects the Structured Exception Handler chain for the active thread, displaying handler addresses and module ownership by processing `SEHCHAIN_ENTRY` structures from the engine (`[src/gui/Src/Gui/SEHChainView.cpp:1-50]()`).

### HandlesView
`HandlesView` interfaces with `DbgGetHandleList()` and raw NT APIs (`HandlesEnum`, `NtQuerySystemInformation`) to display OS-level handles, windows, and kernel objects allocated by the debugged process `[src/gui/Src/Gui/HandlesView.cpp:16-53]`, `[src/dbg/handles.cpp:44-82]()`. The `LockHandleCache` `[src/dbg/threading.h:60]()` is used to protect the `HandleTypeCache` `[src/dbg/handles.cpp:11]()` during enumeration `[src/dbg/handles.cpp:65]()`.

Title: "Handles Enumeration and GUI Display"
```mermaid
graph TD
    subgraph "Engine Core"
        NtQuery["NtQuerySystemInformation"]
        HandlesEnum["HandlesEnum"]
    end

    subgraph "Bridge Layer"
        HandleCacheLock["LockHandleCache"]
    end

    subgraph "GUI Layer (HandlesView)"
        mHandlesTable["StdSearchListView"]
        mWindowsTable["StdIconSearchListView"]
    end

    NtQuery -->|"System Data"| HandlesEnum
    HandlesEnum -->|"Acquires Lock"| HandleCacheLock
    HandlesEnum -->|"Populates Entries"| mHandlesTable
    HandlesEnum -->|"Populates Windows"| mWindowsTable
```
Sources: `[src/gui/Src/Gui/HandlesView.cpp:16-90]`, `[src/dbg/handles.cpp:44-82]`, `[src/dbg/threading.h:60]`, `[src/dbg/handles.cpp:11]`, `[src/dbg/handles.cpp:65]()`

## Source View (`SourceView`)

`SourceView` `[src/gui/Src/Gui/SourceView.cpp:11]()` integrates source-code debugging (DWARF/PDB) with disassembly views by mapping virtual addresses to source lines using `DbgFunctions()->GetAddrFromLineEx` `[src/gui/Src/Gui/SourceView.cpp:204-207]()`.

### Implementation
It reads source files via the `FileLines` utility class and presents them using `AbstractStdTable` `[src/gui/Src/Gui/SourceView.cpp:11-26]`, `[src/gui/Src/Gui/SourceView.cpp:218-234]()`.

Title: "Source to Address Mapping"
```mermaid
graph LR
    Addr["VirtualAddress"]
    ModBase["ModuleBase"]
    SrcPath["SourceFilePath"]
    
    subgraph "Engine Resolution"
        GetAddr["DbgFunctions::GetAddrFromLineEx"]
        GetSrc["DbgFunctions::GetSourceFromAddr"]
    end
    
    Addr --> GetSrc
    GetSrc -->|"Returns"| SrcPath
    SrcPath -->|"Parsed by"| FileLines["FileLines::open"]
    FileLines -->|"RowData"| SourceView["SourceView"]
    SourceView -->|"UserAction"| GetAddr
    GetAddr -->|"Sync"| Disassembly["CPUDisassembly"]
```
Sources: `[src/gui/Src/Gui/SourceView.cpp:11-37]`, `[src/gui/Src/Gui/SourceView.cpp:204-234]()`

---

# Page: Log, Script, and Utility Views

# Log, Script, and Utility Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/Src/BasicView/HistoryLineEdit.cpp](src/gui/Src/BasicView/HistoryLineEdit.cpp)
- [src/gui/Src/BasicView/HistoryLineEdit.h](src/gui/Src/BasicView/HistoryLineEdit.h)
- [src/gui/Src/BasicView/StdTable.cpp](src/gui/Src/BasicView/StdTable.cpp)
- [src/gui/Src/BasicView/StdTable.h](src/gui/Src/BasicView/StdTable.h)
- [src/gui/Src/Gui/AppearanceDialog.ui](src/gui/Src/Gui/AppearanceDialog.ui)
- [src/gui/Src/Gui/AssembleDialog.cpp](src/gui/Src/Gui/AssembleDialog.cpp)
- [src/gui/Src/Gui/AssembleDialog.h](src/gui/Src/Gui/AssembleDialog.h)
- [src/gui/Src/Gui/AssembleDialog.ui](src/gui/Src/Gui/AssembleDialog.ui)
- [src/gui/Src/Gui/BrowseDialog.cpp](src/gui/Src/Gui/BrowseDialog.cpp)
- [src/gui/Src/Gui/BrowseDialog.h](src/gui/Src/Gui/BrowseDialog.h)
- [src/gui/Src/Gui/CPUArgumentWidget.cpp](src/gui/Src/Gui/CPUArgumentWidget.cpp)
- [src/gui/Src/Gui/CPUArgumentWidget.h](src/gui/Src/Gui/CPUArgumentWidget.h)
- [src/gui/Src/Gui/CloseDialog.cpp](src/gui/Src/Gui/CloseDialog.cpp)
- [src/gui/Src/Gui/CloseDialog.ui](src/gui/Src/Gui/CloseDialog.ui)
- [src/gui/Src/Gui/CommandLineEdit.cpp](src/gui/Src/Gui/CommandLineEdit.cpp)
- [src/gui/Src/Gui/CommandLineEdit.h](src/gui/Src/Gui/CommandLineEdit.h)
- [src/gui/Src/Gui/DebugStatusLabel.cpp](src/gui/Src/Gui/DebugStatusLabel.cpp)
- [src/gui/Src/Gui/DebugStatusLabel.h](src/gui/Src/Gui/DebugStatusLabel.h)
- [src/gui/Src/Gui/FavouriteTools.cpp](src/gui/Src/Gui/FavouriteTools.cpp)
- [src/gui/Src/Gui/FavouriteTools.h](src/gui/Src/Gui/FavouriteTools.h)
- [src/gui/Src/Gui/FavouriteTools.ui](src/gui/Src/Gui/FavouriteTools.ui)
- [src/gui/Src/Gui/GotoDialog.cpp](src/gui/Src/Gui/GotoDialog.cpp)
- [src/gui/Src/Gui/GotoDialog.h](src/gui/Src/Gui/GotoDialog.h)
- [src/gui/Src/Gui/GotoDialog.ui](src/gui/Src/Gui/GotoDialog.ui)
- [src/gui/Src/Gui/LineEditDialog.cpp](src/gui/Src/Gui/LineEditDialog.cpp)
- [src/gui/Src/Gui/LineEditDialog.h](src/gui/Src/Gui/LineEditDialog.h)
- [src/gui/Src/Gui/LineEditDialog.ui](src/gui/Src/Gui/LineEditDialog.ui)
- [src/gui/Src/Gui/LogStatusLabel.cpp](src/gui/Src/Gui/LogStatusLabel.cpp)
- [src/gui/Src/Gui/LogStatusLabel.h](src/gui/Src/Gui/LogStatusLabel.h)
- [src/gui/Src/Gui/LogView.cpp](src/gui/Src/Gui/LogView.cpp)
- [src/gui/Src/Gui/LogView.h](src/gui/Src/Gui/LogView.h)
- [src/gui/Src/Utils/CommonActions.cpp](src/gui/Src/Utils/CommonActions.cpp)
- [src/gui/Src/Utils/CommonActions.h](src/gui/Src/Utils/CommonActions.h)
- [src/gui/Src/Utils/MiscUtil.cpp](src/gui/Src/Utils/MiscUtil.cpp)
- [src/gui/Src/Utils/MiscUtil.h](src/gui/Src/Utils/MiscUtil.h)
- [src/gui/Src/Utils/RichTextPainter.cpp](src/gui/Src/Utils/RichTextPainter.cpp)
- [src/gui/Src/Utils/RichTextPainter.h](src/gui/Src/Utils/RichTextPainter.h)
- [src/gui/Src/Utils/SymbolAutoCompleteModel.cpp](src/gui/Src/Utils/SymbolAutoCompleteModel.cpp)
- [src/gui/Src/Utils/ValidateExpressionThread.cpp](src/gui/Src/Utils/ValidateExpressionThread.cpp)
- [src/gui/Src/Utils/ValidateExpressionThread.h](src/gui/Src/Utils/ValidateExpressionThread.h)

</details>



## Purpose and Scope
This page details the implementation of auxiliary views, input components, and diagnostic dialogs in the x64dbg Qt GUI layer (`src/gui/Src/Gui/`). It covers the logging subsystem (`LogView`, `LogStatusLabel`), script management (`ScriptView`), command-line interaction (`CommandLineEdit`), argument inspection (`CPUArgumentWidget`), local variables (`LocalVarsView`), document/source visualization (`NotepadView`, `SourceView`), navigation features (`GotoDialog`), and GUI helper utilities (`MiscUtil`).

---

## 1. LogView and Logging Subsystem

The `LogView` class is a specialized text browser derived from `QTextBrowser` that aggregates engine output, plugin messages, and debugger status updates [src/gui/Src/Gui/LogView.cpp:21](). It supports rich text (HTML) formatting, automatic scrolling, anchor-based hyperlink navigation, and stream redirection to disk files [src/gui/Src/Gui/LogView.cpp:21-29]().

### Implementation and Data Flow
Log messages originate in the debugger engine or plugins and are transmitted across the Bridge via Qt signals (`addMsgToLog`, `addMsgToLogHtml`) [src/gui/Src/Gui/LogView.cpp:38-39](). 

*   **Buffering and Batching:** To avoid UI thread starvation during high-frequency logging loops, incoming payloads are accumulated in an internal `logBuffer` [src/gui/Src/Gui/LogView.h:72]() and flushed periodically via a `flushTimer` configured with a 500ms interval [src/gui/Src/Gui/LogView.cpp:31-33]().
*   **File Redirection:** Redirection is managed via standard `FILE*` pointers (`logRedirection`) [src/gui/Src/Gui/LogView.h:71](). The `utf16Redirect` configuration flag determines whether file output is written using UTF-16 encoding [src/gui/Src/Gui/LogView.cpp:52-53]().
*   **Linkification:** Memory addresses and web links are automatically transformed into clickable anchors (`handleLink`, `linkify`) [src/gui/Src/Gui/LogView.h:17-18](). Clicking an address triggers navigation in the Disassembler or Dump views via `onAnchorClicked` [src/gui/Src/Gui/LogView.cpp:47]().
*   **Status Bar Integration:** The `LogStatusLabel` class monitors bridge signals (`addMsgToLog`, `addMsgToLogHtml`, `addMsgToStatusBar`) to maintain a single-line summary of the most recent log message in the main window's status bar [src/gui/Src/Gui/LogStatusLabel.cpp:14-16](). It also emits accessibility notifications (`QAccessibleValueChangeEvent`) for screen readers [src/gui/Src/Gui/LogStatusLabel.cpp:50-55]().

Title: "Log Data Flow Architecture"
```mermaid
graph TD
    subgraph "BridgeLayer"
        B["Bridge::getBridge()"]
        B_LOG["Bridge::addMsgToLog"]
        B_HTML["Bridge::addMsgToLogHtml"]
    end

    subgraph "LogViewImplementation"
        LV["LogView::LogView"]
        SLOT_MSG["LogView::addMsgToLogSlot"]
        SLOT_HTML["LogView::addMsgToLogHtmlSlot"]
        BUF["LogView::logBuffer"]
        FT["LogView::flushTimer"]
        DOC["QTextDocument"]
        FILE_PTR["LogView::logRedirection"]
    end

    subgraph "StatusAndStorage"
        LSL["LogStatusLabel::logUpdate"]
        FS["LogFileDisk"]
    end

    B --> B_LOG
    B --> B_HTML
    B_LOG --> SLOT_MSG
    B_HTML --> SLOT_HTML
    SLOT_MSG --> BUF
    SLOT_HTML --> BUF
    SLOT_MSG -- "if logRedirection != nullptr" --> FS
    SLOT_HTML -- "if logRedirection != nullptr" --> FS
    FT -- "flushTimerSlot()" --> DOC
    BUF -- "batch append" --> DOC
    B_LOG --> LSL
```
Sources: [src/gui/Src/Gui/LogView.cpp:21-46](), [src/gui/Src/Gui/LogView.h:71-74](), [src/gui/Src/Gui/LogStatusLabel.cpp:14-20]()

---

## 2. ScriptView

The `ScriptView` manages the loading, display, and execution control of x64dbg script files. It inherits from `StdTable` to present scripts in a tabular format featuring line numbers, instruction content, breakpoint states, and an execution pointer highlight [src/gui/Src/Gui/ScriptView.cpp:13-24]().

### Key Characteristics
*   **Instruction Pointer Tracking:** Tracks the currently executing script line (`mIpLine`), painting it with the theme-defined `DisassemblyCipBackgroundColor` [src/gui/Src/Gui/ScriptView.cpp:84-86]().
*   **Syntax Highlighting:** Uses `RichTextPainter` inside `paintContent` to colorize script mnemonics and parameters according to configuration schemes [src/gui/Src/Gui/ScriptView.cpp:70-160]().
*   **Script Breakpoints:** Integrates with the engine's script breakpoint database (`DbgScriptBpGet`) to toggle and visualize line breakpoints [src/gui/Src/Gui/ScriptView.cpp:87-101]().
*   **Recent Files:** Maintains a Most Recently Used (MRU) script file list via `MRUList` [src/gui/Src/Gui/ScriptView.cpp:38-40]().

Sources: [src/gui/Src/Gui/ScriptView.cpp:13-60](), [src/gui/Src/Gui/ScriptView.cpp:78-118]()

---

## 3. CommandLineEdit

The `CommandLineEdit` serves as process-level console entry point for user commands and script evaluation. It inherits from `HistoryLineEdit` to support command history navigation using the up and down arrow keys [src/gui/Src/Gui/CommandLineEdit.cpp:5-6]().

### Implementation Details
*   **Language Selector:** A `QComboBox` (`mCmdScriptType`) permits switching between registered script engines and native command execution interpreters [src/gui/Src/Gui/CommandLineEdit.cpp:10-11]().
*   **Autocompletion Pipeline:** Leverages a `QCompleter` backed by a `QStringListModel` [src/gui/Src/Gui/CommandLineEdit.cpp:14-18](). It supports both native command completion dictionaries and dynamic plugin-provided suggestions invoked via the `GUISCRIPTCOMPLETER` callback interface [src/gui/Src/Gui/CommandLineEdit.cpp:155-163]().
*   **Execution Dispatch:** Pressing Enter invokes `CommandLineEdit::execute()`, which looks up the active `SCRIPTTYPEINFO` entry and passes the command text to the engine through the registered `GUISCRIPTEXECUTE` function pointer [src/gui/Src/Gui/CommandLineEdit.cpp:111-127]().

Title: "Command Execution Pipeline"
```mermaid
graph TD
    subgraph "CommandLineEditEntities"
        CLE["CommandLineEdit::execute"]
        MST["CommandLineEdit::mCmdScriptType"]
        SI["CommandLineEdit::mScriptInfo"]
        HL["HistoryLineEdit::addLineToHistory"]
    end

    subgraph "ScriptExecutionInterface"
        EXEC_CB["SCRIPTTYPEINFO::execute"]
    end

    subgraph "BridgeLayer"
        DBG_CMD_EXEC["DbgCmdExec"]
    end

    CLE -- "1. Get current index" --> MST
    CLE -- "2. Retrieve SCRIPTTYPEINFO" --> SI
    CLE -- "3. Invoke callback" --> EXEC_CB
    EXEC_CB -- "4. Dispatches to engine" --> DBG_CMD_EXEC
    CLE -- "5. Record history" --> HL
    CLE -- "6. Reset text" --> CLE
```
Sources: [src/gui/Src/Gui/CommandLineEdit.cpp:5-133](), [src/gui/Src/Gui/CommandLineEdit.h:1-25]()

---

## 4. CPUArgumentWidget and LocalVarsView

### CPUArgumentWidget
The `CPUArgumentWidget` provides a dedicated view for inspecting function arguments during debugging sessions. It automatically parses calling conventions, argument counts, and stack-relative offsets [src/gui/Src/Gui/CPUArgumentWidget.cpp:6-16]().
*   **Stack Offset Resolution:** Calculates stack frame offsets via `CPUArgumentWidget::updateStackOffset()` based on the selected calling convention and whether the current instruction is a `CALL` [src/gui/Src/Gui/CPUArgumentWidget.cpp:42-46]().
*   **Data Refreshing:** The `CPUArgumentWidget::refreshData()` method evaluates expression strings for each argument using `DbgValFromString()` and populates the internal table model [src/gui/Src/Gui/CPUArgumentWidget.cpp:68-111]().
*   **Context Menus:** Right-click options allow users to follow argument values directly in the Disassembler, Dump, or Stack views [src/gui/Src/Gui/CPUArgumentWidget.cpp:121-174]().

### LocalVarsView
The `LocalVarsView` class inherits from `StdTable` (`src/gui/Src/BasicView/StdTable.h`) and automatically inspects stack variables and local parameters within the scope of the current function.
*   **Function Body Disassembly:** Disassembles function byte ranges using `Zydis` to detect memory references and stack offsets relative to the frame base register (`EBP` or `RSP`).
*   **Address Resolution:** Converts bracketed expressions into concrete addresses using `DbgValFromString()` and reads live values via `DbgMemRead()`.
*   **Context Customization:** Supports switching base registers (`EBP`, `ESP`, `RBP`, `RSP`) dynamically through its context menu.

Sources: [src/gui/Src/Gui/CPUArgumentWidget.cpp:6-174](), [src/gui/Src/BasicView/StdTable.h:1-41]()

---

## 5. NotepadView, SourceView, and GotoDialog

### NotepadView
The `NotepadView` provides a tabbed or unified text editing interface for maintaining global and debuggee-specific notes, integrating with configuration storage to persist text across sessions.

### SourceView
The `SourceView` integrates source-level debugging by mapping source file lines to disassembly addresses, interacting with the symbol engine to display source file contents and highlight execution lines.

### GotoDialog
The `GotoDialog` class provides expression evaluation and address navigation across views [src/gui/Src/Gui/GotoDialog.cpp:10-15]().
*   **Background Validation:** Employs a `ValidateExpressionThread` to parse and check expressions asynchronously, preventing UI lockups [src/gui/Src/Gui/GotoDialog.cpp:37-41]().
*   **Engine Queries:** Relies on `DbgFunctions()->ValFromString()` for expression evaluation and `DbgMemIsValidReadPtr()` for pointer validation [src/gui/Src/Gui/GotoDialog.cpp:66-73]().
*   **Auto-completion:** Integrates `SymbolAutoCompleteModel` for symbol and label lookup [src/gui/Src/Gui/GotoDialog.cpp:30-36]().

Title: "GotoDialog Expression Validation Flow"
```mermaid
graph TD
    UI["GotoDialog"]
    TEXT_EDIT["ui->editExpression"]
    VALIDATE_THREAD["ValidateExpressionThread"]
    DBG_FUNCS["DbgFunctions()"]
    SYMBOL_MODEL["SymbolAutoCompleteModel"]
    QCOMPLETER["QCompleter"]

    UI -- "User input" --> TEXT_EDIT
    TEXT_EDIT -- "textChanged(QString)" --> VALIDATE_THREAD
    VALIDATE_THREAD -- "Calls validateExpression(QString)" --> DBG_FUNCS
    DBG_FUNCS -- "ValFromString(), DbgMemIsValidReadPtr()" --> VALIDATE_THREAD
    VALIDATE_THREAD -- "emitExpressionChanged(bool, bool, dsint)" --> UI
    UI -- "Updates labelError, OK button state" --> UI

    TEXT_EDIT -- "textEdited(QString)" --> SYMBOL_MODEL
    SYMBOL_MODEL -- "Provides completions" --> QCOMPLETER
    QCOMPLETER -- "Displays suggestions" --> TEXT_EDIT
```
Sources: [src/gui/Src/Gui/GotoDialog.cpp:10-73]()

---

## 6. Miscellaneous GUI Utilities

The x64dbg GUI framework incorporates a set of utility functions and dialogs to handle common user prompts, clipboard transformations, and tool configuration:
*   **MiscUtil Functions:** `SimpleInputBox`, `SimpleChoiceBox`, `SimpleErrorBox`, and `SimpleWarningBox` wrap standard Qt dialogs (such as `LineEditDialog` and `ComboBoxDialog`) for lightweight user interaction [src/gui/Src/Utils/MiscUtil.cpp:49-120](). Address-to-symbol resolution helpers like `getSymbolicName()` and `getSymbolicNameStr()` format addresses with module names and labels [src/gui/Src/Utils/MiscUtil.cpp:131-180]().
*   **FavouriteTools:** The `FavouriteTools` dialog manages user-defined external tools, script shortcuts, and custom commands stored in settings (`BridgeSettingGet` / `BridgeSettingSet`).

Sources: [src/gui/Src/Utils/MiscUtil.cpp:49-180](), [src/gui/Src/Utils/MiscUtil.h:1-33]()

---

# Page: Configuration, Appearance, and Themes

# Configuration, Appearance, and Themes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/themes/Dark/style.css](bin/themes/Dark/style.css)
- [bin/themes/Dark/style.ini](bin/themes/Dark/style.ini)
- [src/bridge/Utf8Ini.h](src/bridge/Utf8Ini.h)
- [src/gui/Src/BasicView/ShortcutEdit.cpp](src/gui/Src/BasicView/ShortcutEdit.cpp)
- [src/gui/Src/BasicView/ShortcutEdit.h](src/gui/Src/BasicView/ShortcutEdit.h)
- [src/gui/Src/Gui/AboutDialog.cpp](src/gui/Src/Gui/AboutDialog.cpp)
- [src/gui/Src/Gui/AboutDialog.h](src/gui/Src/Gui/AboutDialog.h)
- [src/gui/Src/Gui/AboutDialog.ui](src/gui/Src/Gui/AboutDialog.ui)
- [src/gui/Src/Gui/AppearanceDialog.cpp](src/gui/Src/Gui/AppearanceDialog.cpp)
- [src/gui/Src/Gui/AttachDialog.cpp](src/gui/Src/Gui/AttachDialog.cpp)
- [src/gui/Src/Gui/AttachDialog.h](src/gui/Src/Gui/AttachDialog.h)
- [src/gui/Src/Gui/AttachDialog.ui](src/gui/Src/Gui/AttachDialog.ui)
- [src/gui/Src/Gui/DisassemblerGraphView.cpp](src/gui/Src/Gui/DisassemblerGraphView.cpp)
- [src/gui/Src/Gui/DisassemblerGraphView.h](src/gui/Src/Gui/DisassemblerGraphView.h)
- [src/gui/Src/Gui/ImageTextBrowser.cpp](src/gui/Src/Gui/ImageTextBrowser.cpp)
- [src/gui/Src/Gui/ImageTextBrowser.h](src/gui/Src/Gui/ImageTextBrowser.h)
- [src/gui/Src/Gui/ReleaseNotesDialog.cpp](src/gui/Src/Gui/ReleaseNotesDialog.cpp)
- [src/gui/Src/Gui/ReleaseNotesDialog.ui](src/gui/Src/Gui/ReleaseNotesDialog.ui)
- [src/gui/Src/Gui/SettingsDialog.cpp](src/gui/Src/Gui/SettingsDialog.cpp)
- [src/gui/Src/Gui/SettingsDialog.h](src/gui/Src/Gui/SettingsDialog.h)
- [src/gui/Src/Gui/SettingsDialog.ui](src/gui/Src/Gui/SettingsDialog.ui)
- [src/gui/Src/Gui/ShortcutsDialog.cpp](src/gui/Src/Gui/ShortcutsDialog.cpp)
- [src/gui/Src/Gui/ShortcutsDialog.h](src/gui/Src/Gui/ShortcutsDialog.h)
- [src/gui/Src/Gui/ShortcutsDialog.ui](src/gui/Src/Gui/ShortcutsDialog.ui)
- [src/gui/Src/Utils/Configuration.cpp](src/gui/Src/Utils/Configuration.cpp)
- [src/gui/Src/Utils/Configuration.h](src/gui/Src/Utils/Configuration.h)
- [src/gui/Src/Utils/UpdateChecker.cpp](src/gui/Src/Utils/UpdateChecker.cpp)
- [src/gui/Src/Utils/UpdateChecker.h](src/gui/Src/Utils/UpdateChecker.h)
- [src/gui/default.css](src/gui/default.css)

</details>



This page covers the centralized configuration system (`Configuration`), user interface dialogs for functional behavior (`SettingsDialog`) and visual styling (`AppearanceDialog`), the process attachment workflow (`AttachDialog`), shortcut management (`ShortcutEdit`), the theme engine (`style.ini` + `style.css`), and auxiliary dialogs such as the About and Update checker (`UpdateChecker`).

---

## Configuration Management

The configuration system is managed by the `Configuration` singleton class `[src/gui/Src/Utils/Configuration.h:32]`. It acts as a central repository for all user-defined settings, including colors, fonts, boolean flags, unsigned integers, and keyboard shortcuts.

### Configuration Singleton
The `Configuration` class `[src/gui/Src/Utils/Configuration.h:32-137]()` maintains several `QMap` structures to categorize settings:
*   **Colors**: `QMap<QString, QColor> Colors` `[src/gui/Src/Utils/Configuration.h:91]()`
*   **Booleans**: `QMap<QString, QMap<QString, bool>> Bools` `[src/gui/Src/Utils/Configuration.h:92]()`
*   **Integers**: `QMap<QString, QMap<QString, duint>> Uints` `[src/gui/Src/Utils/Configuration.h:93]()`
*   **Fonts**: `QMap<QString, QFont> Fonts` `[src/gui/Src/Utils/Configuration.h:94]()`
*   **Shortcuts**: `QMap<QString, Shortcut> Shortcuts` `[src/gui/Src/Utils/Configuration.h:95]()`

The singleton is initialized with a large set of default values in its constructor `[src/gui/Src/Utils/Configuration.cpp:19-110]()`, covering UI elements like `AbstractTableViewBackgroundColor` `[src/gui/Src/Utils/Configuration.cpp:25]()` and specific debugger states like `DisassemblyCipColor` `[src/gui/Src/Utils/Configuration.cpp:31]()`. A cross-platform variant of this class also exists in the `src/cross` subtree to support standalone tools.

### Data Flow and Persistence
Settings are synchronized between the GUI memory and the underlying configuration files via the Bridge.
1.  **Loading**: During initialization, `Configuration::load()` `[src/gui/Src/Utils/Configuration.cpp:53]()` is called. It populates the maps by querying the engine via `BridgeSettingGetUint` `[src/gui/Src/Gui/SettingsDialog.cpp:33]()` and related functions.
2.  **Access**: Global macros provide easy access to the singleton instance:
    *   `ConfigColor(x)` `[src/gui/Src/Utils/Configuration.h:21]()`
    *   `ConfigBool(x,y)` `[src/gui/Src/Utils/Configuration.h:22]()`
    *   `ConfigUint(x,y)` `[src/gui/Src/Utils/Configuration.h:23]()`
    *   `ConfigFont(x)` `[src/gui/Src/Utils/Configuration.h:24]()`
    *   `ConfigShortcut(x)` `[src/gui/Src/Utils/Configuration.h:25]()`
3.  **Saving**: When settings are modified (e.g., in `SettingsDialog`), `Configuration::save()` `[src/gui/Src/Utils/Configuration.cpp:54]()` serializes the maps back to the configuration file via the Bridge API.

Sources: `[src/gui/Src/Utils/Configuration.h:20-95]`, `[src/gui/Src/Utils/Configuration.cpp:19-110]`, `[src/gui/Src/Utils/Configuration.cpp:53-64]`, `[src/gui/Src/Gui/SettingsDialog.cpp:30-39]`

---

## Settings, Appearance, and Shortcut Dialogs

The GUI provides dedicated dialogs for functional behavior (`SettingsDialog`), visual styling (`AppearanceDialog`), and shortcut customization (`ShortcutEdit`).

### SettingsDialog
The `SettingsDialog` `[src/gui/Src/Gui/SettingsDialog.cpp:8-22]()` manages engine-level and GUI-level functional preferences. It is divided into several tabs defined in `SettingsDialog.ui` `[src/gui/Src/Gui/SettingsDialog.ui:31-211]()`:
*   **Events**: Configures which debug events (System Breakpoint, TLS Callbacks, DLL Load, etc.) trigger a break `[src/gui/Src/Gui/SettingsDialog.ui:38-197]()`.
*   **Engine**: Configures the underlying debugger engine (`DebugEngineTitanEngine` vs `DebugEngineGleeBug`) `[src/gui/Src/Gui/SettingsDialog.cpp:144-154]()`, calculation types (`calc_signed`/`calc_unsigned`) `[src/gui/Src/Gui/SettingsDialog.h:132-136]()`, and breakpoint instructions (INT3, UD2) `[src/gui/Src/Gui/SettingsDialog.h:138-143]()`.
*   **Exceptions**: Manages how specific exception codes are handled using `ExceptionFilter` structures `[src/gui/Src/Gui/SettingsDialog.h:165-172]()`. Users can set ranges to ignore or break on first/second chance `[src/gui/Src/Gui/SettingsDialog.cpp:72-84]()`.
*   **Disasm**: Controls disassembly formatting, such as argument spaces, uppercase mnemonics, and notation types (C vs MASM) `[src/gui/Src/Gui/SettingsDialog.h:86-101]()`, `[src/gui/Src/Utils/Configuration.h:12-17]()`.

### AppearanceDialog
The `AppearanceDialog` `[src/gui/Src/Gui/AppearanceDialog.cpp:11-29]()` allows users to customize the color palette and fonts for every component of the UI.
*   **Color Mapping**: It maintains a `colorMap` linking UI identifiers (e.g., `DisassemblyCipColor`) to `QColor` values `[src/gui/Src/Utils/Configuration.cpp:31-65]()`.
*   **Live Preview**: Changing a color in the dialog triggers `emit Config()->colorsUpdated()` `[src/gui/Src/Gui/AppearanceDialog.cpp:181]()`, notifying widgets like `DisassemblerGraphView` to repaint immediately `[src/gui/Src/Gui/DisassemblerGraphView.cpp:75]()`.

### Shortcut Editing
Keyboard shortcuts are managed via `ShortcutsDialog` and `ShortcutEdit` `[src/gui/Src/BasicView/ShortcutEdit.cpp:4-88]()`. Each shortcut is represented as a `Configuration::Shortcut` struct containing a display name, a `QKeySequence` hotkey, and a boolean indicating whether it is a global shortcut `[src/gui/Src/Utils/Configuration.h:37-48]()`. Shortcuts are loaded and saved through `Configuration::readShortcuts()` and `Configuration::writeShortcuts()` `[src/gui/Src/Utils/Configuration.h:63-64]()`.

Sources: `[src/gui/Src/Gui/SettingsDialog.cpp:8-157]`, `[src/gui/Src/Gui/SettingsDialog.h:13-180]`, `[src/gui/Src/Gui/AppearanceDialog.cpp:11-227]`, `[src/gui/Src/Utils/Configuration.h:37-48]`, `[src/gui/Src/BasicView/ShortcutEdit.cpp:4-89]`

---

## Attach Dialog

The `AttachDialog` `[src/gui/Src/Gui/AttachDialog.cpp:10-55]()` facilitates attaching the debugger to running processes. It uses a `StdIconSearchListView` to display processes with their PIDs, names, window titles, and paths `[src/gui/Src/Gui/AttachDialog.cpp:31-43]()`.

### Process Enumeration
The dialog populates its list by calling `DbgFunctions()->GetProcessList` `[src/gui/Src/Gui/AttachDialog.cpp:68]()`. It includes a "Find Window" feature that uses the Windows API `FindWindowW` `[src/gui/Src/Gui/AttachDialog.cpp:98]()` and `GetWindowThreadProcessId` `[src/gui/Src/Gui/AttachDialog.cpp:111]()` to resolve a GUI window to a PID.

### Confirmation Logic
If the user is already debugging a process, the dialog checks `ConfigBool("Gui", "ShowAttachConfirmation")` `[src/gui/Src/Gui/AttachDialog.cpp:169]()`. It offers options to terminate the current process or detach before attaching to the new one.

Sources: `[src/gui/Src/Gui/AttachDialog.cpp:10-171]`

---

## Theme Engine and Dark Mode

x64dbg supports a robust theming system based on `.ini` files for logic/colors and `.css` files for Qt widget styling.

### Theme Components
A theme is contained in a folder (e.g., `bin/themes/Dark/`) and consists of:
1.  **style.ini**: Defines the color palette used by custom-painted widgets (Disassembly, Hex Dump, Graph). It maps keys like `GraphBackgroundColor` to hex values `[bin/themes/Dark/style.ini:80]()`.
2.  **style.css**: A standard Qt Stylesheet used to style native widgets (Buttons, Menus, TabBars).

### Dark Theme Implementation
The default Dark theme `[bin/themes/Dark/style.ini:1-182]()` redefines standard colors to a dark palette. 
*   **Custom Painting**: Widgets that do not use standard Qt CSS (like the Disassembler) query the `Configuration` singleton for colors defined in `style.ini`. For example, `DisassemblerGraphView` uses `GraphCipColor` `[bin/themes/Dark/style.ini:84]()` during its paint cycle.

### Configuration Update Propagation

Title: "Configuration Update Propagation"
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        AD["AppearanceDialog"]
        CS["Configuration"]
        GV["DisassemblerGraphView"]
        RV["RegistersView"]
        DV["CPUDisassembly"]
    end

    AD -- "on_editColor_textChanged" --> CS
    CS -- "emit colorsUpdated" --> GV
    CS -- "emit colorsUpdated" --> RV
    CS -- "emit colorsUpdated" --> DV
    
    GV -- "colorsUpdatedSlot" --> GV_Repaint["update"]
    RV -- "colorsUpdatedSlot" --> RV_Repaint["update"]
    DV -- "colorsUpdatedSlot" --> DV_Repaint["update"]
```
Sources: `[bin/themes/Dark/style.ini:1-182]`, `[src/gui/Src/Utils/Configuration.cpp:11-110]`, `[src/gui/Src/Gui/DisassemblerGraphView.cpp:75-80]`, `[src/gui/Src/Gui/AppearanceDialog.cpp:181]`

---

## About and Update Dialogs

x64dbg includes built-in metadata dialogs and an asynchronous update checking mechanism.

### UpdateChecker
The `UpdateChecker` class `[src/gui/Src/Utils/UpdateChecker.h:20]` inherits from `QThread` and manages checking for newer releases via a background HTTP request `[src/gui/Src/Utils/UpdateChecker.cpp:142-178]()`:
*   **Network Request**: Uses WinINet (`httpGet`) to fetch `https://update.x64dbg.com/releases.json` with a custom user-agent string `[src/gui/Src/Utils/UpdateChecker.cpp:175]()`.
*   **Parsing and Dialog**: Parses the returned JSON array of releases and coordinates with `ReleaseNotesDialog` to display markdown-formatted release notes and images `[src/gui/Src/Utils/UpdateChecker.cpp:160]()`.

Sources: `[src/gui/Src/Utils/UpdateChecker.cpp:1-216]`, `[src/gui/Src/Utils/UpdateChecker.h:20]`

---

## System Architecture Diagram

The following diagram illustrates how the Configuration system bridges UI dialogs with rendering components and the Bridge layer.

Title: "Configuration Data Flow"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Settings["User Preferences"]
        Theme["Visual Theme (.ini/.css)"]
        Display["Rendered UI"]
    end

    subgraph "Code_Entity_Space"
        SD["SettingsDialog"]
        AD["AppearanceDialog"]
        Config["Configuration"]
        Bridge["Bridge"]
        Widget["DisassemblerGraphView"]
    end

    Settings --> SD
    Theme --> Bridge
    Bridge --> Config
    SD -- "SaveSettings" --> Config
    AD -- "colorsUpdated" --> Config
    Config -- "ConfigFont" --> Widget
    Config -- "ConfigColor" --> Widget
    Widget --> Display
```

Sources: `[src/gui/Src/Utils/Configuration.h:20-25]`, `[src/gui/Src/Gui/SettingsDialog.cpp:50-52]`, `[src/gui/Src/Gui/DisassemblerGraphView.cpp:108-119]`, `[src/gui/Src/Gui/AppearanceDialog.cpp:181]`, `[src/gui/Src/Utils/Configuration.cpp:53-64]`

---

# Page: Disassembler and Assembler Subsystems

# Disassembler and Assembler Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/addrinfo.cpp](src/dbg/addrinfo.cpp)
- [src/dbg/addrinfo.h](src/dbg/addrinfo.h)
- [src/dbg/assemble.cpp](src/dbg/assemble.cpp)
- [src/dbg/assemble.h](src/dbg/assemble.h)
- [src/dbg/commands/cmd-analysis.cpp](src/dbg/commands/cmd-analysis.cpp)
- [src/dbg/commands/cmd-analysis.h](src/dbg/commands/cmd-analysis.h)
- [src/dbg/commands/cmd-gui.cpp](src/dbg/commands/cmd-gui.cpp)
- [src/dbg/commands/cmd-gui.h](src/dbg/commands/cmd-gui.h)
- [src/dbg/commands/cmd-undocumented.cpp](src/dbg/commands/cmd-undocumented.cpp)
- [src/dbg/commands/cmd-undocumented.h](src/dbg/commands/cmd-undocumented.h)
- [src/dbg/commands/cmd-user-database.h](src/dbg/commands/cmd-user-database.h)
- [src/dbg/disasm_fast.cpp](src/dbg/disasm_fast.cpp)
- [src/dbg/disasm_fast.h](src/dbg/disasm_fast.h)
- [src/zydis_wrapper/zydis_wrapper.cpp](src/zydis_wrapper/zydis_wrapper.cpp)
- [src/zydis_wrapper/zydis_wrapper.h](src/zydis_wrapper/zydis_wrapper.h)

</details>



The Disassembler and Assembler subsystems provide the core engine for interpreting binary machine code into human-readable mnemonics and converting user-input assembly strings back into executable bytes. x64dbg primarily utilizes **Zydis** for high-performance disassembly and a combination of **XEDParse** and **AsmJit** for assembly tasks [src/zydis_wrapper/zydis_wrapper.cpp:57-63](), [src/dbg/assemble.cpp:16-28]().

### Architecture Overview

The disassembly pipeline is centered around a wrapper for the Zydis library, which is consumed by both the debugger engine (`src/dbg`) for analysis and the GUI (`src/gui`) for rich-text rendering via the `ZydisTokenizer`. The assembly pipeline provides a unified interface to multiple backends, allowing the user to choose between different assembly syntaxes and engines [src/zydis_wrapper/zydis_wrapper.cpp:57-75](), [src/dbg/assemble.cpp:16-28]().

#### System Relationship Diagram
This diagram shows how the disassembly and assembly entities bridge the gap between raw memory bytes and the user interface.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AssembleDialogGUI["AssembleDialog GUI"]
        CPUDisassemblyWidget["CPUDisassembly Widget"]
        RichTextColoredTokens["RichText Colored Tokens"]
        LocalVariablesView["Local Variables View"]
    end

    subgraph "Code_Entity_Space"
        ZydisWrapper["Zydis (zydis_wrapper.cpp)"]
        ZydisTokenizer["ZydisTokenizer (ZydisTokenizer.cpp)"]
        AssembleAPI["assemble (assemble.cpp)"]
        XEDParse["XEDParse (XEDParse.h)"]
        AsmJit["asmjit::XEDParseAssemble (assemble.cpp)"]
        LocalVars["LocalVarsView (LocalVarsView.cpp)"]
    end

    CPUDisassemblyWidget --> ZydisTokenizer
    ZydisTokenizer --> ZydisWrapper
    ZydisTokenizer --> RichTextColoredTokens
    AssembleDialogGUI --> AssembleAPI
    AssembleAPI --> XEDParse
    AssembleAPI --> AsmJit
    LocalVariablesView --> LocalVars
    LocalVars --> ZydisWrapper
```
Sources: [src/zydis_wrapper/zydis_wrapper.cpp:57-63](), [src/dbg/assemble.cpp:16-28]()

---

### Disassembly Pipeline

x64dbg uses a custom `Zydis` wrapper class to manage the lifecycle of the Zydis decoder and formatter [src/zydis_wrapper/zydis_wrapper.h:18-135](). This wrapper simplifies common tasks such as rebasing relative addresses and identifying branch types.

*   **Zydis Wrapper**: Encapsulates `ZydisDecoder` and `ZydisFormatter` [src/zydis_wrapper/zydis_wrapper.cpp:57-75](). It provides helper methods like `IsBranchType` [src/zydis_wrapper/zydis_wrapper.h:107]() and `ResolveOpValue` [src/zydis_wrapper/zydis_wrapper.h:53]() to determine the semantic meaning of instructions and calculate effective addresses.
*   **Instruction Handling**: The `Zydis::Disassemble` method [src/zydis_wrapper/zydis_wrapper.cpp:82-131]() handles the core decoding logic, including manual rebasing of relative immediates and memory displacements to absolute addresses [src/zydis_wrapper/zydis_wrapper.cpp:114-127]().
*   **Instruction Semantic Helpers**: The wrapper provides semantic queries such as `IsFilling` (for NOPs/INT3) [src/zydis_wrapper/zydis_wrapper.cpp:218-230]() and branch execution prediction based on EFLAGS [src/zydis_wrapper/zydis_wrapper.h:53-56]().

For details, see [Zydis Disassembler Integration](#5.1).

Sources: [src/zydis_wrapper/zydis_wrapper.cpp:57-131](), [src/zydis_wrapper/zydis_wrapper.h:18-135]()

---

### Assembly Pipeline

The assembly subsystem allows users to modify code by writing assembly instructions directly into the debugged process memory.

*   **Unified Interface**: The assembly logic is exposed via `assemble` and `assembleat` functions implemented in `src/dbg/assemble.cpp` [src/dbg/assemble.cpp:41-102](). This interface takes a virtual address, an instruction string, and writes the resulting opcodes.
*   **Backend Selection**: The `assemblerEngine` global variable supports multiple backends including `XEDParse`, `Keystone`, and `asmjit` [src/dbg/assemble.cpp:6-16]().
*   **Patching Logic**: The `assembleat` function calculates required padding sizes and performs memory patching using `MemPatch`, optionally filling remaining space with `NOP` instructions [src/dbg/assemble.cpp:101-162]().

For details, see [Assembler Integration (XEDParse / AsmJit)](#5.2).

Sources: [src/dbg/assemble.cpp:6-16](), [src/dbg/assemble.cpp:41-162]()

---

### Integration and Compatibility

The disassembler and assembler are tightly integrated with other debugger subsystems:

| Component | Integration Point | Purpose |
| :--- | :--- | :--- |
| **Analysis** | `cbInstrAnalyse` | Uses linear analysis to identify instructions and set markers in the disassembly [src/dbg/commands/cmd-analysis.cpp:21-32](). |
| **GUI View Navigation** | `cbDebugDisasm` | Updates the GUI to show disassembly at a specific address (CIP by default) [src/dbg/commands/cmd-gui.cpp:32-48](). |
| **Control Flow Graph** | `cbInstrGraph` | Uses `RecursiveAnalysis` and `Zydis` to build function graphs [src/dbg/commands/cmd-gui.cpp:122-188](). |

Sources: [src/dbg/commands/cmd-analysis.cpp:21-32](), [src/dbg/commands/cmd-gui.cpp:32-188]()

#### Data Flow: Disassembly to UI
This diagram illustrates how raw bytes are transformed into decoded instruction information for the UI layer.

```mermaid
graph LR
    subgraph "Debugger_Engine"
        MemBytes["Memory Bytes"] --> ZydisWrapperEngine["Zydis (zydis_wrapper.cpp)"]
    end
    subgraph "GUI_Layer"
        ZydisWrapperEngine --> ZydisTokenizer["ZydisTokenizer"]
        ZydisTokenizer --> CPUDisassemblyWidget["CPUDisassembly Widget"]
    end
```
Sources: [src/zydis_wrapper/zydis_wrapper.cpp:133-139]()

---

### Child Pages
- [Zydis Disassembler Integration](#5.1) — Detailed look at `ZydisWrapper`, token types, and the instruction structure.
- [Assembler Integration (XEDParse / AsmJit)](#5.2) — Technical details on the assembly backends, the `assembleat` logic, and the GUI patching workflow.

---

# Page: Zydis Disassembler Integration

# Zydis Disassembler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/mnemdb.json](bin/mnemdb.json)
- [src/dbg/commands/cmd-analysis.cpp](src/dbg/commands/cmd-analysis.cpp)
- [src/dbg/commands/cmd-analysis.h](src/dbg/commands/cmd-analysis.h)
- [src/dbg/commands/cmd-gui.cpp](src/dbg/commands/cmd-gui.cpp)
- [src/dbg/commands/cmd-gui.h](src/dbg/commands/cmd-gui.h)
- [src/dbg/commands/cmd-undocumented.cpp](src/dbg/commands/cmd-undocumented.cpp)
- [src/dbg/commands/cmd-undocumented.h](src/dbg/commands/cmd-undocumented.h)
- [src/dbg/commands/cmd-user-database.h](src/dbg/commands/cmd-user-database.h)
- [src/dbg/datainst_helper.cpp](src/dbg/datainst_helper.cpp)
- [src/dbg/disasm_fast.cpp](src/dbg/disasm_fast.cpp)
- [src/dbg/disasm_fast.h](src/dbg/disasm_fast.h)
- [src/dbg/disasm_helper.cpp](src/dbg/disasm_helper.cpp)
- [src/dbg/disasm_helper.h](src/dbg/disasm_helper.h)
- [src/dbg/mnemonichelp.cpp](src/dbg/mnemonichelp.cpp)
- [src/dbg/mnemonichelp.h](src/dbg/mnemonichelp.h)
- [src/dbg/stringformat.cpp](src/dbg/stringformat.cpp)
- [src/dbg/stringutils.cpp](src/dbg/stringutils.cpp)
- [src/dbg/stringutils.h](src/dbg/stringutils.h)
- [src/dbg/variable.cpp](src/dbg/variable.cpp)
- [src/dbg/variable.h](src/dbg/variable.h)
- [src/gui/Src/Disassembler/ZydisTokenizer.cpp](src/gui/Src/Disassembler/ZydisTokenizer.cpp)
- [src/gui/Src/Disassembler/ZydisTokenizer.h](src/gui/Src/Disassembler/ZydisTokenizer.h)
- [src/gui/Src/Gui/LocalVarsView.cpp](src/gui/Src/Gui/LocalVarsView.cpp)
- [src/gui/Src/Gui/LocalVarsView.h](src/gui/Src/Gui/LocalVarsView.h)
- [src/zydis_wrapper/zydis_wrapper.cpp](src/zydis_wrapper/zydis_wrapper.cpp)
- [src/zydis_wrapper/zydis_wrapper.h](src/zydis_wrapper/zydis_wrapper.h)

</details>



## Purpose and Scope

This page details the integration of the **Zydis** disassembler library within x64dbg. It covers the `zydis_wrapper` abstraction layer, the `ZydisTokenizer` and rich-text coloring pipeline used by GUI widgets, disassembly helpers (`disasm_helper`, `disasm_fast`), the mnemonic brief and help system backed by `bin/mnemdb.json`, and the `EncodeMap` subsystem used during static analysis.

Sources: [src/zydis_wrapper/zydis_wrapper.h:18-136](), [src/zydis_wrapper/zydis_wrapper.cpp:1-230](), [src/dbg/disasm_helper.cpp:1-239]()

---

## Zydis Wrapper and Core Structures

x64dbg utilizes Zydis as its primary disassembler engine through the `Zydis` C++ wrapper class. This layer encapsulates `ZydisDecoder` and `ZydisFormatter` instances, normalizing instruction decoding and formatting for x86 and x64 execution modes [src/zydis_wrapper/zydis_wrapper.h:18-136]().

### Key Classes and Data Structures

*   **`Zydis`**: Manages decoder/formatter state, handles disassembly of memory buffers, rebases relative immediates and absolute displacements, and calculates operand values [src/zydis_wrapper/zydis_wrapper.cpp:57-131](). Defined in `src/zydis_wrapper/zydis_wrapper.h` [src/zydis_wrapper/zydis_wrapper.h:18-136]().
*   **`ZydisDisassembledInstruction`**: A wrapper struct containing the underlying `ZydisDecodedInstruction` info and `ZydisDecodedOperand` array [src/zydis_wrapper/zydis_wrapper.h:133]().
*   **Mnemonic Normalization**: The wrapper hooks `ZydisMnemonicGetStringHook` to map conditional branches and flags (e.g., `ZYDIS_MNEMONIC_JZ` to `"je"`, `ZYDIS_MNEMONIC_JNZ` to `"jne"`) to match standard debugger syntax [src/zydis_wrapper/zydis_wrapper.cpp:11-54]().

### Instruction Decoding Pipeline

Title: Instruction Decoding Pipeline (Natural Language to Code Entities)
```mermaid
graph TD
    subgraph "Engine Space [src/dbg]"
        A["Raw Data Buffer unsigned char* data"] --> B["disasmget()"]
        B --> C["Zydis::Disassemble()"]
    end

    subgraph "Zydis Wrapper [src/zydis_wrapper]"
        C --> D["ZydisDecoderDecodeFull()"]
        D --> E["ZydisFormatterFormatInstruction()"]
        E --> F["ZydisCalcAbsoluteAddress()"]
    end

    subgraph "Output Structures"
        F --> G["ZydisDisassembledInstruction mInstr"]
        F --> H["Instruction Text char mInstrText"]
    end
```
Sources: [src/zydis_wrapper/zydis_wrapper.cpp:77-131](), [src/zydis_wrapper/zydis_wrapper.h:128-136](), [src/dbg/disasm_helper.cpp:221-239]()

---

## Tokenization and Rich-Text Coloring

The `ZydisTokenizer` class parses formatted instructions into discrete tokens for granular syntax highlighting and interactive features in the GUI.

### Token Types and Coloring Pipeline
`ZydisTokenizer::UpdateColors()` registers color configuration keys for various token types, including [src/gui/Src/Disassembler/ZydisTokenizer.cpp:36-76]():
*   **Mnemonics**: `MnemonicNormal`, `MnemonicPushPop`, `MnemonicCall`, `MnemonicRet`, `MnemonicCondJump`, `MnemonicUncondJump`, `MnemonicNop`, `MnemonicInt3`, `MnemonicUnusual` [src/gui/Src/Disassembler/ZydisTokenizer.cpp:50-59]().
*   **Registers**: `GeneralRegister`, `FpuRegister`, `MmxRegister`, `XmmRegister`, `YmmRegister`, `ZmmRegister` [src/gui/Src/Disassembler/ZydisTokenizer.cpp:70-75]().
*   **Memory**: `MemorySize`, `MemorySegment`, `MemoryBrackets`, `MemoryStackBrackets`, `MemoryBaseRegister`, `MemoryIndexRegister`, `MemoryScale`, `MemoryOperator` [src/gui/Src/Disassembler/ZydisTokenizer.cpp:61-68]().
*   **Values & Misc**: `Prefix`, `Address`, `Value`, `Comma`, `Space` [src/gui/Src/Disassembler/ZydisTokenizer.cpp:39-48]().

Title: Tokenization and Rendering Flow (Code Entity Space)
```mermaid
graph LR
    subgraph "Logic [ZydisTokenizer]"
        A["ZydisTokenizer::Tokenize"] --> B["tokenizeMnemonic"]
        A --> C["tokenizeOperand"]
        B --> D["InstructionToken"]
        C --> D
    end

    subgraph "GUI Rendering [RichTextPainter]"
        D --> E["ZydisTokenizer::TokenToRichText"]
        E --> F["RichTextPainter::paintRichText"]
        F --> G["CPUDisassembly"]
    end
```
Sources: [src/gui/Src/Disassembler/ZydisTokenizer.cpp:36-76]()

---

## Disassembly Helpers and Data Instructions

The engine supplies performance-optimized helper routines for instruction navigation, fast size/type checks, and data interpretation.

*   **`disasmback` / `disasmnext`**: These functions in `disasm_helper.cpp` allow navigating backward and forward through instructions. `disasmback` calculates the address `n` instructions before `ip`, handling variable instruction lengths by iteratively disassembling backwards within a buffer [src/dbg/disasm_helper.cpp:17-76](). `disasmnext` calculates the address `n` instructions after `ip` by iteratively disassembling forward [src/dbg/disasm_helper.cpp:78-112](). Both functions use the `Zydis` wrapper to perform the actual disassembly.
*   **`disasmget`**: This function populates a `DISASM_INSTR` structure with detailed information about an instruction at a given address, including its text, size, type (e.g., branch, normal), and parsed operands [src/dbg/disasm_helper.cpp:221-239](). It leverages the `Zydis` wrapper and then processes each operand using `HandleZydisOperand` to extract values, types, and segment information [src/dbg/disasm_helper.cpp:114-219]().
*   **`disasm_fast`**: A lightweight wrapper bypassing expensive string formatting when only instruction size, branch target, or flow control classification is required.
*   **Data Instructions (`datainst_helper`)**: Maps `ENCODETYPE` flags (such as `enc_byte`, `enc_word`, `enc_dword`, `enc_ascii`) to formatted string representations and handles data assembly (`db`, `dw`, `dd`, `dq`) [src/dbg/encodemap.cpp:201-240](), [src/gui/Src/Gui/LocalVarsView.cpp:171-176]().

Sources: [src/dbg/disasm_helper.cpp:17-112](), [src/dbg/disasm_helper.cpp:114-219](), [src/dbg/disasm_helper.cpp:221-239](), [src/dbg/encodemap.cpp:201-240](), [src/gui/Src/Gui/LocalVarsView.cpp:171-176]()

---

## Mnemonic Brief and Help System

The mnemonic help subsystem (`MnemonicHelp`) provides technical summaries and detailed documentation for CPU instructions.

*   **Database Loading**: Loads structured instruction metadata from `bin/mnemdb.json`, parsing both the `x86-64` and `x86-64-brief` JSON arrays.
*   **API**: `MnemonicHelp::getDescription` and `MnemonicHelp::getBriefDescription` query the in-memory maps (protected by `LockMnemonicHelp`) to return localized tooltips and console documentation.

Sources: [src/dbg/commands/cmd-undocumented.cpp:10-15]()

---

## Encode Map and Analysis Integration

The `EncodeMap` tracks the semantic type of every address in memory, distinguishing executable code from data buffers [src/dbg/encodemap.cpp:76-88]().

*   **`ENCODETYPE`**: Categorizes memory regions into execution states (e.g., `enc_code`, `enc_data`, `enc_ascii`) [src/dbg/encodemap.cpp:201-240]().
*   **Analysis Passes**: Analysis engines (such as `LinearAnalysis`, `ControlFlowAnalysis`, and `RecursiveAnalysis`) evaluate code paths using `Zydis` and populate the `EncodeMap` to drive GUI rendering and function boundary detection [src/dbg/commands/cmd-analysis.cpp:21-61](), [src/gui/Src/Gui/LocalVarsView.cpp:171-176]().

Title: Analysis and Encoding Association (Code Entity Space)
```mermaid
graph TD
    subgraph "Analysis Pass [src/dbg]"
        A["LinearAnalysis::Analyse()"] --> B["Zydis::Disassemble()"]
        B --> C["Determine ENCODETYPE"]
    end

    subgraph "State Management [EncodeMap]"
        C --> D["EncodeMap::Set()"]
        D --> E["EncodeMap::isCode()"]
    end

    subgraph "UI Consumer [src/gui]"
        E --> F["DbgGetEncodeTypeAt()"]
        F --> G["CPUDisassembly Render"]
    end
```
Sources: [src/dbg/commands/cmd-analysis.cpp:21-61](), [src/dbg/encodemap.cpp:76-88](), [src/gui/Src/Gui/LocalVarsView.cpp:171-176]()

---

# Page: Assembler Integration (XEDParse / AsmJit)

# Assembler Integration (XEDParse / AsmJit)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/addrinfo.cpp](src/dbg/addrinfo.cpp)
- [src/dbg/addrinfo.h](src/dbg/addrinfo.h)
- [src/dbg/assemble.cpp](src/dbg/assemble.cpp)
- [src/dbg/assemble.h](src/dbg/assemble.h)
- [src/gui/Src/Gui/AppearanceDialog.ui](src/gui/Src/Gui/AppearanceDialog.ui)
- [src/gui/Src/Gui/AssembleDialog.cpp](src/gui/Src/Gui/AssembleDialog.cpp)
- [src/gui/Src/Gui/AssembleDialog.h](src/gui/Src/Gui/AssembleDialog.h)
- [src/gui/Src/Gui/AssembleDialog.ui](src/gui/Src/Gui/AssembleDialog.ui)
- [src/gui/Src/Gui/CloseDialog.cpp](src/gui/Src/Gui/CloseDialog.cpp)
- [src/gui/Src/Gui/CloseDialog.ui](src/gui/Src/Gui/CloseDialog.ui)
- [src/gui/Src/Gui/GotoDialog.cpp](src/gui/Src/Gui/GotoDialog.cpp)
- [src/gui/Src/Gui/GotoDialog.h](src/gui/Src/Gui/GotoDialog.h)
- [src/gui/Src/Gui/GotoDialog.ui](src/gui/Src/Gui/GotoDialog.ui)
- [src/gui/Src/Gui/HexEditDialog.cpp](src/gui/Src/Gui/HexEditDialog.cpp)
- [src/gui/Src/Gui/HexEditDialog.h](src/gui/Src/Gui/HexEditDialog.h)
- [src/gui/Src/Gui/HexEditDialog.ui](src/gui/Src/Gui/HexEditDialog.ui)
- [src/gui/Src/Gui/HexLineEdit.cpp](src/gui/Src/Gui/HexLineEdit.cpp)
- [src/gui/Src/Gui/HexLineEdit.h](src/gui/Src/Gui/HexLineEdit.h)
- [src/gui/Src/Gui/HexLineEdit.ui](src/gui/Src/Gui/HexLineEdit.ui)
- [src/gui/Src/Gui/PageMemoryRights.cpp](src/gui/Src/Gui/PageMemoryRights.cpp)
- [src/gui/Src/Gui/PatchDialog.cpp](src/gui/Src/Gui/PatchDialog.cpp)
- [src/gui/Src/Gui/PatchDialog.h](src/gui/Src/Gui/PatchDialog.h)
- [src/gui/Src/QHexEdit/QHexEdit.cpp](src/gui/Src/QHexEdit/QHexEdit.cpp)
- [src/gui/Src/QHexEdit/QHexEdit.h](src/gui/Src/QHexEdit/QHexEdit.h)
- [src/gui/Src/QHexEdit/QHexEditPrivate.h](src/gui/Src/QHexEdit/QHexEditPrivate.h)
- [src/gui/Src/Utils/SymbolAutoCompleteModel.cpp](src/gui/Src/Utils/SymbolAutoCompleteModel.cpp)
- [src/gui/Src/Utils/ValidateExpressionThread.cpp](src/gui/Src/Utils/ValidateExpressionThread.cpp)
- [src/gui/Src/Utils/ValidateExpressionThread.h](src/gui/Src/Utils/ValidateExpressionThread.h)

</details>



The assembler subsystem in x64dbg provides the capability to convert human-readable assembly mnemonics into binary machine code and patch them directly into the debugged process memory. It supports multiple backends (`XEDParse` and `AsmJit`) and integrates with the GUI through specialized dialogs for instruction assembly, hex editing, and patch management.

## Architecture and Backends

The core assembly logic resides in `[src/dbg/assemble.cpp:1-162]()`. x64dbg uses a unified interface to abstract different assembler engines.

### Supported Engines
1.  **XEDParse**: The default engine, providing a stable interface for x86/x64 assembly `[src/dbg/assemble.cpp:16-16]()`.
2.  **AsmJit**: An alternative engine, often preferred for specific instruction encodings. It is loaded dynamically from `asmjit.dll` using `LoadLibraryW` and `GetProcAddress` to find the `XEDParseAssemble` export `[src/dbg/assemble.cpp:18-28]()`.

The engine is selected via the `assemblerEngine` global variable, which is updated when the user toggles settings in the GUI `[src/dbg/assemble.cpp:16-17]()`, `[src/dbg/assemble.cpp:60-61]()`.

### Data Flow: Mnemonic to Memory
The following diagram illustrates how a string entered by a user is processed and written to the debuggee memory, bridging natural language interaction to explicit code functions in `[src/dbg/assemble.cpp:1-162]()` and `[src/gui/Src/Gui/AssembleDialog.cpp:1-201]()`.

Title: Instruction Assembly Pipeline

```mermaid
graph TD
    subgraph GUI_Space["AssembleDialog.cpp"]
        A["AssembleDialog::validateInstruction"] -->|Mnemonic String| B["DbgFunctions()->Assemble"]
    end

    subgraph DBG_Space["assemble.cpp"]
        B --> C{"isdatainstruction"}
        C -->|Yes| D["tryassembledata"]
        C -->|No| E["assemble"]
        E --> F{"assemblerEngine"}
        F -->|XEDParse| G["XEDParseAssemble"]
        F -->|AsmJit| H["asmjit::XEDParseAssemble"]
        G --> I["Binary_Opcode"]
        H --> I
    end

    subgraph Memory_Operations["assemble.cpp"]
        I --> J["assembleat"]
        J --> K["isInstructionPointingToExMemory"]
        K --> L["MemPatch"]
        L --> M["GuiUpdatePatches"]
    end
```
Sources: `[src/dbg/assemble.cpp:41-75]()`, `[src/gui/Src/Gui/AssembleDialog.cpp:81-118]()`, `[src/dbg/assemble.cpp:101-162]()`

---

## Key Functions and Implementation

### `assemble`
The primary entry point implemented in `[src/dbg/assemble.cpp:41-75]()` for converting strings to opcodes. It handles architecture detection (x86 vs x64) and manages the `XEDPARSE` structure used by the backends `[src/dbg/assemble.cpp:41-55]()`. It also supports a `cbUnknown` callback to resolve symbols and expressions within the assembly string using `valfromstring` `[src/dbg/assemble.cpp:30-39]()`.

Sources: `[src/dbg/assemble.cpp:30-75]()`

### `assembleat`
A higher-level function defined in `[src/dbg/assemble.cpp:101-162]()` that not only assembles the code but also patches it into the process memory at a specific address.
*   **NOP Filling**: If the new instruction is smaller than the original, it can optionally fill the remaining space with `0x90` (NOP) bytes `[src/dbg/assemble.cpp:119-124]()`.
*   **Safety Check**: It calls `isInstructionPointingToExMemory` to warn the user if they are assembling a branch that points to non-executable memory `[src/dbg/assemble.cpp:129-137]()`.

Sources: `[src/dbg/assemble.cpp:101-162]()`

### `isdatainstruction`
Special handling for data-definition mnemonics like `db`, `dw`, `dd`, and `dq`. These are intercepted and handled by `tryassembledata` instead of the formal assembler engines `[src/dbg/assemble.cpp:43-46]()`.

Sources: `[src/dbg/assemble.cpp:41-46]()`

---

## GUI Integration

### AssembleDialog
The `AssembleDialog` defined in `[src/gui/Src/Gui/AssembleDialog.cpp:10-201]()` provides a real-time feedback loop for the user. As the user types, a background thread (`ValidateExpressionThread`) continuously validates the instruction `[src/gui/Src/Gui/AssembleDialog.cpp:23-28]()`.

| Feature | Implementation |
| :--- | :--- |
| **Real-time Validation** | `validateInstruction` is called on every text change via `mValidateThread` `[src/gui/Src/Gui/AssembleDialog.cpp:81-118]()`. |
| **Size Comparison** | Calculates `sizeDifference` between the original and new instruction to show "Instruction bigger/smaller" warnings `[src/gui/Src/Gui/AssembleDialog.cpp:114-117]()`. |
| **Engine Toggle** | Radio buttons switch between `XEDParse` and `AsmJit` by updating `Engine/Assembler` settings `[src/gui/Src/Gui/AssembleDialog.cpp:189-201]()`. |

Sources: `[src/gui/Src/Gui/AssembleDialog.cpp:10-118]()`, `[src/gui/Src/Gui/AssembleDialog.ui:60-75]()`, `[src/gui/Src/Gui/AssembleDialog.h:14-50]()`

### Patching Workflow (PatchDialog)
Once memory is modified via the assembler, the changes are tracked as "Patches". The `PatchDialog` implemented in `[src/gui/Src/Gui/PatchDialog.cpp:11-31]()` manages these modifications.

*   **Enumeration**: Patches are retrieved from the engine using `DbgFunctions()->PatchEnum` `[src/gui/Src/Gui/PatchDialog.cpp:103-110]()`.
*   **Grouping**: The dialog automatically groups adjacent patched bytes (within 10 bytes) into logical blocks `[src/gui/Src/Gui/PatchDialog.cpp:38-48]()`, `[src/gui/Src/Gui/PatchDialog.cpp:146-150]()`.
*   **Restoration**: Users can toggle patches on and off, which writes the `oldbyte` or `newbyte` back to the process memory using `DbgMemWrite` `[src/gui/Src/Gui/PatchDialog.cpp:184-185]()`.

Sources: `[src/gui/Src/Gui/PatchDialog.cpp:91-162]()`, `[src/gui/Src/Gui/PatchDialog.h:1-40]()`

### HexEditDialog
For raw data modification, the `HexEditDialog` utilized in `[src/gui/Src/Gui/HexEditDialog.cpp:18-98]()` relies on the `QHexEdit` widget `[src/gui/Src/Gui/HexEditDialog.cpp:39-43]()`. It supports various data formats including C-Style (BYTE, WORD, DWORD, QWORD), ASM-Style, Pascal, and Python 3 `[src/gui/Src/Gui/HexEditDialog.cpp:56-87]()`. It also handles different character encodings through `QTextCodec` and provides a "Last Codepage" selection for user convenience `[src/gui/Src/Gui/HexEditDialog.cpp:136-149]()`.

Sources: `[src/gui/Src/Gui/HexEditDialog.cpp:18-98]()`, `[src/gui/Src/Gui/HexEditDialog.h:75-110]()`, `[src/gui/Src/Gui/HexEditDialog.ui:22-106]()`

### Memory Rights Management
When patching memory, x64dbg provides the `PageMemoryRights` dialog to modify protection flags (e.g., `ExecuteReadWrite`). It uses `DbgFunctions()->SetPageRights` to apply changes and `DbgFunctions()->MemUpdateMap` to refresh the debugger's internal memory map.

Sources: `[src/gui/Src/Gui/PageMemoryRights.cpp:1-50]()`

---

## Code Entity Relationships

The following diagram bridges the GUI dialogs to the underlying debugger functions and backends, providing clear code identifiers from `[src/dbg/assemble.cpp:1-162]()` and UI classes.

Title: GUI to Engine Mapping

```mermaid
classDiagram
    class AssembleDialog {
        +validateInstruction(QString expression)
        +on_radioAsmjit_clicked()
        +on_radioXEDParse_clicked()
    }
    class PatchDialog {
        +updatePatches()
        +groupToggle()
    }
    class HexEditDialog {
        +dataChangedSlot()
        +updateCodepage()
        -mHexEdit: QHexEdit*
    }
    class PageMemoryRights {
        +on_btnSetrights_clicked()
    }
    class DBGFUNCTIONS {
        +Assemble
        +PatchEnum
        +GetPageRights
        +SetPageRights
        +MemUpdateMap
    }
    class assemble_cpp {
        +assemble(duint addr, ...)
        +assembleat(duint addr, ...)
        +tryassembledata()
    }
    class XEDParse {
        <<External>>
        +XEDParseAssemble()
    }
    class AsmJit {
        <<External>>
        +XEDParseAssemble()
    }

    AssembleDialog ..> DBGFUNCTIONS : "Calls Assemble"
    PatchDialog ..> DBGFUNCTIONS : "Calls PatchEnum"
    PageMemoryRights ..> DBGFUNCTIONS : "Calls SetPageRights"
    HexEditDialog ..> assemble_cpp : "Manual Data Edits"
    DBGFUNCTIONS --> assemble_cpp : "Wraps"
    assemble_cpp --> XEDParse : "Default Backend"
    assemble_cpp --> AsmJit : "Alternative Backend"
```

Sources: `[src/dbg/assemble.cpp:41-101]()`, `[src/gui/Src/Gui/AssembleDialog.cpp:105-105]()`, `[src/gui/Src/Gui/PatchDialog.cpp:103-103]()`, `[src/gui/Src/Gui/HexEditDialog.h:27-27]()`, `[src/gui/Src/Gui/PageMemoryRights.cpp:1-50]()`

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/_plugins.cpp](src/dbg/_plugins.cpp)
- [src/dbg/_plugins.h](src/dbg/_plugins.h)
- [src/dbg/console.cpp](src/dbg/console.cpp)
- [src/dbg/console.h](src/dbg/console.h)
- [src/dbg/plugin_loader.cpp](src/dbg/plugin_loader.cpp)
- [src/dbg/plugin_loader.h](src/dbg/plugin_loader.h)

</details>



The purpose of this page is to provide a high-level overview of the x64dbg plugin architecture, including plugin loading and lifecycle management, the core C-API, callback types, menu integration, and expression/format function extension points. 

The x64dbg plugin system allows developers to extend the debugger's functionality by loading external DLLs using the `.dp32` (x86) or `.dp64` (x64) extensions [src/dbg/plugin_loader.cpp:73](). Plugins can register custom commands, handle debugger events via callbacks, inject menu items into the GUI, and extend the expression evaluator with custom functions.

As a parent page, this section provides a high-level overview. For deep technical details, see the child pages:
- [Plugin Loader and Lifecycle](#6.1)
- [Plugin C-API and Callbacks](#6.2)

---

### Architecture Overview

The plugin system is primarily managed within the `DBG` layer (`src/dbg/`). The `plugin_loader.cpp` component handles the discovery, storage, and lifecycle of plugins, while `_plugins.cpp` provides the exported C-API that plugins use to interact with the debugger core.

**Plugin Discovery and Registry Architecture**
```mermaid
graph TD
    subgraph "Plugin_Discovery_&_Storage"
        Node1["gPluginList"] --> |"stores"| Node2["std::vector<PLUG_DATA> [src/dbg/plugin_loader.cpp:23]"]
        Node3["gCurPluginHandle"] --> |"tracks"| Node4["int handle [src/dbg/plugin_loader.cpp:33]"]
        Node5["gPluginCallbackList"] --> |"indexes"| Node6["std::vector<PLUG_CALLBACK>[CB_LAST] [src/dbg/plugin_loader.cpp:38]"]
    end

    subgraph "Lifecycle_Functions"
        Node7["pluginload() [src/dbg/plugin_loader.h:69]"]
        Node8["pluginunload() [src/dbg/plugin_loader.h:70]"]
        Node9["pluginloadall() [src/dbg/plugin_loader.h:72]"]
    end

    subgraph "Plugin_Exports"
        Node10["pluginit (PLUGINIT) [src/dbg/plugin_loader.h:7]"]
        Node11["plugsetup (PLUGSETUP) [src/dbg/plugin_loader.h:9]"]
        Node12["plugstop (PLUGSTOP) [src/dbg/plugin_loader.h:8]"]
    end

    Node7 --> Node10
    Node7 --> Node11
    Node7 --> Node2
    Node8 --> Node12
    Node8 --> Node2
    Node9 --> Node7
```
Sources: [src/dbg/plugin_loader.cpp:23-43](), [src/dbg/plugin_loader.h:7-40](), [src/dbg/plugin_loader.cpp:68-73]()

---

### Plugin Lifecycle and Loader

Plugins are loaded from the `plugins` directory relative to the x64dbg executable [src/dbg/plugin_loader.cpp:175-188](). The loader performs discovery, normalization, initialization via `pluginit` (`PLUG_INITSTRUCT`), setup via `plugsetup` (`PLUG_SETUPSTRUCT`), and teardown via `plugstop` [src/dbg/plugin_loader.cpp:80-190](), [src/dbg/plugin_loader.h:7-9](), [src/dbg/_plugins.h:50-71]().

For deep technical details on the loading pipeline, thread safety, and registry management, see [Plugin Loader and Lifecycle](#6.1).

Sources: [src/dbg/plugin_loader.cpp:80-190](), [src/dbg/plugin_loader.h:7-9](), [src/dbg/_plugins.h:50-71]()

---

### The C-API and Callbacks

Plugins interact with x64dbg through a stable C-API exposed via functions prefixed with `_plugin_`. Key capabilities include subscribing to events (`_plugin_registercallback`), registering commands (`_plugin_registercommand`), and adding menu entries (`_plugin_menuadd`) [src/dbg/_plugins.cpp:17-86]().

**Callback Execution Flow**
```mermaid
sequenceDiagram
    participant Engine as "DebuggerEngine [debugger.cpp]"
    participant Loader as "plugin_loader.cpp [plugincbcall]"
    participant Plugin as "PluginDLL [cbPlugin]"

    Engine->>Loader: "plugincbcall(CBTYPE, callbackInfo) [src/dbg/plugin_loader.h:79]"
    Note over Loader: "Iterates gPluginCallbackList [src/dbg/plugin_loader.cpp:38]"
    loop "For each PLUG_CALLBACK in gPluginCallbackList[cbType]"
        Loader->>Plugin: "cbPlugin(cbType, callbackInfo) [src/dbg/plugin_loader.h:46]"
    end
    Plugin-->>Loader: "return"
```
Sources: [src/dbg/plugin_loader.cpp:38](), [src/dbg/plugin_loader.h:42-47](), [src/dbg/plugin_loader.h:79](), [src/dbg/_plugins.cpp:17-20]()

For complete reference on all exported functions, `CBTYPE` enumerations, and plugin best practices, see [Plugin C-API and Callbacks](#6.2).

Sources: [src/dbg/_plugins.h:79-266](), [src/dbg/_plugins.cpp:17-86](), [src/dbg/console.cpp:31-68]()

---

### Extension Points

The plugin system allows extending core x64dbg subsystems:

*   **Expression Functions**: Plugins can register custom functions for the expression engine using `_plugin_registerexprfunction` or `_plugin_registerexprfunctionex` [src/dbg/_plugins.cpp:163-171](), [src/dbg/plugin_loader.h:100-102]().
*   **Format Functions**: Plugins can provide custom string formatting logic via `{type;arg}` syntax using `_plugin_registerformatfunction` [src/dbg/_plugins.cpp:193-196]().

| Function Type | Description | Registration Method |
| :--- | :--- | :--- |
| **Standard Expr** | Basic functions taking a fixed number of `duint` arguments. | `_plugin_registerexprfunction` [src/dbg/_plugins.cpp:163-166]() |
| **Extended Expr** | Functions supporting `ValueType` arguments. | `_plugin_registerexprfunctionex` [src/dbg/_plugins.cpp:168-171]() |
| **Formatting** | Custom string expansion logic for logs/labels. | `_plugin_registerformatfunction` [src/dbg/_plugins.cpp:193-196]() |

Sources: [src/dbg/_plugins.cpp:163-196](), [src/dbg/plugin_loader.h:24-104]()

---

### Summary Table of Plugin Components

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Loader** | `plugin_loader.cpp` | Manages DLL loading, `PLUG_DATA` storage, and lifecycle exports. |
| **C-API** | `_plugins.cpp` | Wrapper functions exported to plugins (e.g., `_plugin_logprintf`). |
| **Callbacks** | `CBTYPE` / `PLUG_CALLBACK` | Event notification system for debugger state changes. |
| **Menus** | `PLUG_MENU` / `PLUG_MENUENTRY` | Structures for tracking plugin-added UI elements. |
| **Expressions** | `PLUG_EXPRFUNCTION` | Registry for extending the C-like expression evaluator. |

Sources: [src/dbg/plugin_loader.h:12-65](), [src/dbg/_plugins.h:50-71](), [src/dbg/_plugins.cpp:17-201]()

---

## Child Pages
*   [Plugin Loader and Lifecycle](#6.1)
*   [Plugin C-API and Callbacks](#6.2)

---

# Page: Plugin Loader and Lifecycle

# Plugin Loader and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/_plugins.cpp](src/dbg/_plugins.cpp)
- [src/dbg/_plugins.h](src/dbg/_plugins.h)
- [src/dbg/commandline.cpp](src/dbg/commandline.cpp)
- [src/dbg/commandline.h](src/dbg/commandline.h)
- [src/dbg/commands/cmd-debug-control.h](src/dbg/commands/cmd-debug-control.h)
- [src/dbg/commands/cmd-plugins.cpp](src/dbg/commands/cmd-plugins.cpp)
- [src/dbg/commands/cmd-plugins.h](src/dbg/commands/cmd-plugins.h)
- [src/dbg/console.cpp](src/dbg/console.cpp)
- [src/dbg/console.h](src/dbg/console.h)
- [src/dbg/historycontext.cpp](src/dbg/historycontext.cpp)
- [src/dbg/historycontext.h](src/dbg/historycontext.h)
- [src/dbg/plugin_loader.cpp](src/dbg/plugin_loader.cpp)
- [src/dbg/plugin_loader.h](src/dbg/plugin_loader.h)
- [src/dbg/thread.cpp](src/dbg/thread.cpp)
- [src/dbg/thread.h](src/dbg/thread.h)

</details>



The purpose and scope of this page cover the x64dbg plugin architecture backend (`src/dbg/plugin_loader.cpp`, `src/dbg/plugin_loader.h`, `src/dbg/_plugins.cpp`, and `src/dbg/_plugins.h`), detailing how plugins are discovered, resolved from directories or DLL paths, loaded via the `pluginload`, `pluginloadall`, and `pluginunload` pipeline, tracked via the `pluginHandle` registry and `PLUG_DATA` structures, and synchronized with thread safety.

Sources: [src/dbg/plugin_loader.cpp:1-213](), [src/dbg/plugin_loader.h:1-104](), [src/dbg/_plugins.cpp:1-212](), [src/dbg/_plugins.h:1-321]()

---

## Plugin Discovery and Directory/DLL Resolution

Plugins are identified by specific file extensions: `.dp32` for 32-bit and `.dp64` for 64-bit architectures [src/dbg/plugin_loader.cpp:73-73](). The loader searches for these files within the designated plugin directory set by `pluginsetdirectory` [src/dbg/plugin_loader.h:71-71]().

### Resolution Logic
When a plugin is requested by name or path (e.g., via `pluginload`), the function `resolvePluginLocation` [src/dbg/plugin_loader.cpp:137-190]() performs the following steps:
1. **Normalization**: The name is stripped of paths and extensions using `pluginNormalizeName` [src/dbg/plugin_loader.cpp:80-89]().
2. **Subdirectory Check**: The loader checks if a folder with the plugin's name exists. If it does, it looks for the DLL inside that folder (e.g., `plugins/MyPlugin/MyPlugin.dp64`) [src/dbg/plugin_loader.cpp:177-183](). This allows plugins to bundle their own dependencies without cluttering the main plugin root.
3. **Direct File Check**: If no subdirectory is found, it looks for the file directly in the plugin root (e.g., `plugins/MyPlugin.dp64`) [src/dbg/plugin_loader.cpp:184-187]().

### Directory Environment and Safety
To ensure plugins can load their own dependencies, the loader manages absolute paths and environment checks:
* **Qt Compatibility**: The loader checks if a plugin imports Qt GUI modules via `pluginImportsQtGui` [src/dbg/plugin_loader.cpp:206-213]() to determine UI integration behavior.
* **Path Resolution**: `GetFullPathNameW` is used in `absolutePath` to ensure absolute paths are used during the load process [src/dbg/plugin_loader.cpp:114-127]().

Title: "Plugin Resolution Data Flow"
```mermaid
graph TD
    A["User Request: pluginload"] --> B["resolvePluginLocation(const char* pluginName)"]
    B --> C{"looksLikePluginPath"}
    C -->|Yes| D["absolutePath & GetFileAttributesW"]
    C -->|No| E["gPluginDirectory lookup"]
    D --> F["PLUGIN_LOCATION struct"]
    E --> F
    F --> G["LoadLibraryW"]
```

Sources: [src/dbg/plugin_loader.cpp:73-213](), [src/dbg/plugin_loader.h:68-73]()

---

## Plugin Lifecycle Pipeline

The lifecycle consists of three main phases managed across the `pluginload`, `pluginloadall`, and `pluginunload` pipeline [src/dbg/plugin_loader.h:68-73](). Interactive command triggers invoke these underlying functions.

### 1. Initialization (`pluginit`)
Every plugin must export a `pluginit` function [src/dbg/plugin_loader.h:7-7](). This is the first code executed after `LoadLibraryW`.
* **Purpose**: The plugin provides its name and version info to the debugger.
* **Data Structure**: `PLUG_INITSTRUCT` [src/dbg/_plugins.h:50-58]().
* **Process**: The debugger assigns a unique `pluginHandle` (incremented from `gCurPluginHandle`) and passes it to the plugin [src/dbg/plugin_loader.cpp:33-33](), [src/dbg/_plugins.h:53-53]().

### 2. Setup (`plugsetup`)
This optional export [src/dbg/plugin_loader.h:9-9]() is called after `pluginit`.
* **Purpose**: To receive UI-related handles such as the main window handle (`hwndDlg`) and various context menu handles (Disasm, Dump, Stack, etc.) [src/dbg/_plugins.h:60-71]().
* **UI Integration**: This is where plugins typically add their menu entries using `pluginmenuadd` or `_plugin_menuadd` [src/dbg/plugin_loader.h:83-83](), [src/dbg/_plugins.cpp:78-81]().

### 3. Termination (`plugstop`)
Called when the plugin is being unloaded (via `pluginunload` or on debugger exit) [src/dbg/plugin_loader.h:8-8](), [src/dbg/plugin_loader.h:70-70]().
* **Cleanup**: The debugger automatically unregisters any remaining callbacks, commands, and expression functions associated with the `pluginHandle` via `cleanupLoadingPlugin` [src/dbg/plugin_loader.cpp:192-204]().

Title: "Plugin Loading Sequence"
```mermaid
sequenceDiagram
    participant cbInstrPluginLoad as "cbInstrPluginLoad"
    participant pluginload as "pluginload"
    participant resolvePluginLocation as "resolvePluginLocation"
    participant LoadLibraryW as "LoadLibraryW"
    participant pluginit as "pluginit"
    participant plugsetup as "plugsetup"

    cbInstrPluginLoad->>pluginload: "pluginload(argv[1])"
    pluginload->>resolvePluginLocation: "resolvePluginLocation(pluginname)"
    resolvePluginLocation-->>pluginload: "PLUGIN_LOCATION struct"
    pluginload->>LoadLibraryW: "LoadLibraryW(location.pluginPath)"
    LoadLibraryW-->>pluginload: "HINSTANCE hPlugin"
    pluginload->>pluginit: "pluginit(PLUG_INITSTRUCT*)"
    Note right of pluginit: "Plugin provides Name/Version"
    pluginload->>plugsetup: "plugsetup(PLUG_SETUPSTRUCT*)"
    Note right of plugsetup: "Plugin registers Menus/Callbacks"
```

Sources: [src/dbg/plugin_loader.cpp:137-204](), [src/dbg/_plugins.h:50-71](), [src/dbg/plugin_loader.h:7-40]()

---

## `PLUG_DATA` Structure and `pluginHandle` Registry

The debugger maintains internal registries for all plugin-contributed entities using static vectors in `src/dbg/plugin_loader.cpp`.

### PLUG_DATA
This structure represents a loaded plugin in the debugger's memory [src/dbg/plugin_loader.h:24-40]().

| Field | Description |
| :--- | :--- |
| `hPlugin` | The `HINSTANCE` returned by `LoadLibraryW` [src/dbg/plugin_loader.h:28-28](). |
| `pluginit`/`plugsetup`/`plugstop` | Function pointers to the plugin's exported lifecycle functions [src/dbg/plugin_loader.h:29-31](). |
| `initStruct` | Cached metadata (`PLUG_INITSTRUCT`) provided during init [src/dbg/plugin_loader.h:39-39](). |
| `hMenu` / `hMenuDisasm` / etc. | Plugin-owned menu roots [src/dbg/plugin_loader.h:32-38](). |

### The Registry Lists
* `gPluginList`: Global vector of active `PLUG_DATA` instances [src/dbg/plugin_loader.cpp:23-23]().
* `gPluginCallbackList`: Array of callback vectors indexed by `CBTYPE` [src/dbg/plugin_loader.cpp:38-38]().
* `gPluginCommandList`: Vector of commands registered via `plugincmdregister` [src/dbg/plugin_loader.cpp:43-43]().
* `gPluginExprfunctionList`: Vector of custom expression functions registered by plugins [src/dbg/plugin_loader.cpp:58-58]().
* `gPluginFormatfunctionList`: Vector of custom format functions registered by plugins [src/dbg/plugin_loader.cpp:63-63]().

Sources: [src/dbg/plugin_loader.cpp:23-68](), [src/dbg/plugin_loader.h:12-65]()

---

## Callback Pipeline and Thread Safety

Plugins register for specific events using `CBTYPE`. Common callbacks include `CB_INITDEBUG`, `CB_BREAKPOINT`, and `CB_EXCEPTION` [src/dbg/_plugins.h:79-266]().

### Callback Execution (`plugincbcall`)
When a debug event occurs, the engine invokes callbacks through `plugincbcall` [src/dbg/plugin_loader.h:79-79](). This iterates through the `gPluginCallbackList` for the specified type and executes every registered `CBPLUGIN`.

### Thread Safety
Access to the plugin registries and state transitions is protected by synchronization primitives defined in `threading.h`:
* **SHARED_ACQUIRE**: Used when invoking callbacks to allow concurrent read access to registries.
* **EXCLUSIVE_ACQUIRE**: Used when modifying registries (loading/unloading plugins, registering commands or callbacks) to prevent race conditions.

Title: "Plugin Registry and Dispatch Mapping"
```mermaid
graph TD
    subgraph Code_Entity_Space_Internal
        gPluginList["gPluginList"]
        gPluginCallbackList["gPluginCallbackList"]
        gPluginCommandList["gPluginCommandList"]
        plugincbcall["plugincbcall"]
    end

    subgraph Natural_Language_Developer_API
        _plugin_registercallback["_plugin_registercallback"]
        _plugin_registercommand["_plugin_registercommand"]
        CB_BREAKPOINT["CB_BREAKPOINT Event"]
        CB_INITDEBUG["CB_INITDEBUG Event"]
    end

    _plugin_registercallback -->|Calls| pluginregistercallback["pluginregistercallback"]
    pluginregistercallback -->|Updates| gPluginCallbackList
    _plugin_registercommand -->|Calls| plugincmdregister["plugincmdregister"]
    plugincmdregister -->|Updates| gPluginCommandList
    CB_BREAKPOINT -->|Triggers| plugincbcall
    CB_INITDEBUG -->|Triggers| plugincbcall
    plugincbcall -->|Iterates| gPluginCallbackList
    gPluginList -->|Identifies| pluginHandle["pluginHandle"]
```

Sources: [src/dbg/plugin_loader.cpp:23-68](), [src/dbg/_plugins.cpp:17-30](), [src/dbg/_plugins.h:79-266]()

---

## Expression and Format Function Extensions

Plugins can extend the x64dbg expression evaluator and string formatting system.

### Implementation Details
* **Expression Functions**: Handled via `pluginexprfuncregister` and `_plugin_registerexprfunctionex` [src/dbg/_plugins.cpp:168-171](), [src/dbg/plugin_loader.h:100-101]().
* **Format Functions**: Registered via `pluginformatfuncregister` and `_plugin_registerformatfunction` [src/dbg/_plugins.cpp:193-196](), [src/dbg/plugin_loader.h:103-104](). These allow plugins to handle custom format tokens in string formatting [src/dbg/plugin_loader.cpp:63-63]().
* **Cleanup**: When a plugin is unloaded, all its expression and format functions are automatically removed via `pluginexprfuncunregisterall` and `pluginformatfuncunregisterall` [src/dbg/plugin_loader.cpp:197-198]().

Sources: [src/dbg/_plugins.cpp:163-201](), [src/dbg/plugin_loader.cpp:192-204](), [src/dbg/plugin_loader.h:100-104]()

---

# Page: Plugin C-API and Callbacks

# Plugin C-API and Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridge/bridgelist.h](src/bridge/bridgelist.h)
- [src/cross/widgets/Configuration.cpp](src/cross/widgets/Configuration.cpp)
- [src/cross/widgets/Configuration.h](src/cross/widgets/Configuration.h)
- [src/dbg/_plugins.cpp](src/dbg/_plugins.cpp)
- [src/dbg/_plugins.h](src/dbg/_plugins.h)
- [src/dbg/_scriptapi_bookmark.cpp](src/dbg/_scriptapi_bookmark.cpp)
- [src/dbg/_scriptapi_bookmark.h](src/dbg/_scriptapi_bookmark.h)
- [src/dbg/_scriptapi_comment.cpp](src/dbg/_scriptapi_comment.cpp)
- [src/dbg/_scriptapi_comment.h](src/dbg/_scriptapi_comment.h)
- [src/dbg/_scriptapi_function.cpp](src/dbg/_scriptapi_function.cpp)
- [src/dbg/_scriptapi_function.h](src/dbg/_scriptapi_function.h)
- [src/dbg/_scriptapi_label.cpp](src/dbg/_scriptapi_label.cpp)
- [src/dbg/_scriptapi_label.h](src/dbg/_scriptapi_label.h)
- [src/dbg/_scriptapi_pattern.cpp](src/dbg/_scriptapi_pattern.cpp)
- [src/dbg/_scriptapi_symbol.cpp](src/dbg/_scriptapi_symbol.cpp)
- [src/dbg/_scriptapi_symbol.h](src/dbg/_scriptapi_symbol.h)
- [src/dbg/analysis/FunctionPass.cpp](src/dbg/analysis/FunctionPass.cpp)
- [src/dbg/console.cpp](src/dbg/console.cpp)
- [src/dbg/console.h](src/dbg/console.h)
- [src/dbg/database_cb_batcher.cpp](src/dbg/database_cb_batcher.cpp)
- [src/dbg/database_cb_batcher.h](src/dbg/database_cb_batcher.h)
- [src/dbg/plugin_loader.cpp](src/dbg/plugin_loader.cpp)
- [src/dbg/plugin_loader.h](src/dbg/plugin_loader.h)
- [src/gui/Src/Gui/CustomizeMenuDialog.cpp](src/gui/Src/Gui/CustomizeMenuDialog.cpp)
- [src/gui/Src/Gui/CustomizeMenuDialog.h](src/gui/Src/Gui/CustomizeMenuDialog.h)
- [src/gui/Src/Gui/CustomizeMenuDialog.ui](src/gui/Src/Gui/CustomizeMenuDialog.ui)
- [src/gui/Src/Utils/MenuBuilder.cpp](src/gui/Src/Utils/MenuBuilder.cpp)
- [src/gui/Src/Utils/MenuBuilder.h](src/gui/Src/Utils/MenuBuilder.h)
- [src/tests/database_callbacks/README.md](src/tests/database_callbacks/README.md)
- [src/tests/database_callbacks/plugin.cpp](src/tests/database_callbacks/plugin.cpp)
- [src/tests/database_callbacks/test.comment-reentrant.txt](src/tests/database_callbacks/test.comment-reentrant.txt)

</details>



The x64dbg plugin system provides a stable C-API that allows third-party developers to extend the debugger's functionality. This interface covers command registration, event callbacks, menu manipulation, database operation batching, and expression function extensions. The system is designed to be language-agnostic, provided the target language can interface with C-style exports and calling conventions.

Sources: [src/dbg/_plugins.cpp:17-212](), [src/dbg/plugin_loader.cpp:1-213]()

## Plugin Lifecycle and Initialization

When a plugin is loaded via `pluginload`, the debugger performs a series of handshakes using specific exported functions. The loader specifically looks for architecture-specific extensions (`.dp32` or `.dp64`) [src/dbg/plugin_loader.cpp:73]().

### Key Initialization Structures
Plugins interact with the debugger using two primary structures during the setup phase:

1.  **`PLUG_INITSTRUCT`**: Passed to the plugin's `pluginit` export. It provides the `pluginHandle` assigned by the debugger and requires the plugin to fill in its `sdkVersion`, `pluginVersion`, and `pluginName` [src/dbg/_plugins.h:50-58]().
2.  **`PLUG_SETUPSTRUCT`**: Passed to the plugin's `plugsetup` export. It provides window handles (`hwndDlg`) and parent menu handles for various UI components like Disasm, Dump, Stack, Graph, and Memory Map [src/dbg/_plugins.h:60-71]().

### Data Flow: Plugin Loading
The following diagram bridges the natural language concept of loading a plugin to the concrete code entities in `src/dbg/plugin_loader.cpp` and plugin structures.

**Plugin Loading Sequence**
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        LoadAction["Load Plugin DLL into Debugger"]
        InitAction["Initialize Plugin Metadata"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        LoadFn["pluginload() in plugin_loader.cpp"]
        LoadLib["LoadLibraryW()"]
        GetInit["GetProcAddress('pluginit')"]
        InitStruct["PLUG_INITSTRUCT struct"]
        PushPlugin["gPluginList.push_back()"]
        GetSetup["GetProcAddress('plugsetup')"]
        SetupStruct["PLUG_SETUPSTRUCT struct"]
    end

    LoadAction --> LoadFn
    LoadFn --> LoadLib
    LoadLib --> GetInit
    GetInit --> InitStruct
    InitAction --> InitStruct
    InitStruct --> PushPlugin
    PushPlugin --> GetSetup
    GetSetup --> SetupStruct
```
Sources: [src/dbg/plugin_loader.cpp:23-33](), [src/dbg/plugin_loader.cpp:68-69](), [src/dbg/plugin_loader.h:24-40]()

## The C-API Interface

The C-API consists of functions prefixed with `_plugin_` exported by the debugger engine (`src/dbg/_plugins.cpp`). These wrap internal management routines.

### Command Registration
Plugins register custom commands that can be executed from the command line or scripts:
*   `_plugin_registercommand`: Associates a string command with a `CBPLUGINCOMMAND` callback [src/dbg/_plugins.cpp:27-30](), calling `plugincmdregister` internally [src/dbg/plugin_loader.h:81]().
*   `_plugin_unregistercommand`: Removes a registered command [src/dbg/_plugins.cpp:32-35](), calling `plugincmdunregister` internally [src/dbg/plugin_loader.h:82]().

### Menu Manipulation
Plugins can extend the GUI by adding entries to context menus or the main plugin menu via `_plugin_menuadd`, `_plugin_menuaddentry`, and related functions [src/dbg/_plugins.cpp:78-146]().
*   `_plugin_menuadd`: Creates a new sub-menu [src/dbg/_plugins.cpp:78-81]().
*   `_plugin_menuaddentry`: Adds a clickable item to a menu [src/dbg/_plugins.cpp:83-86]().
*   `_plugin_menuaddseparator`: Adds a separator to a menu [src/dbg/_plugins.cpp:88-91]().
*   `_plugin_menuclear`: Clears all entries from a menu [src/dbg/_plugins.cpp:93-96]().
*   `_plugin_menuentrysetchecked`: Sets the checked state of a menu entry [src/dbg/_plugins.cpp:108-111]().
*   `_plugin_menuentryremove`: Removes a menu entry [src/dbg/_plugins.cpp:143-146]().

### Expression and Format Functions
Plugins can register custom evaluation functions and format functions:
*   `_plugin_registerexprfunction` and `_plugin_registerexprfunctionex`: Registers an expression function for use in the expression parser [src/dbg/_plugins.cpp:163-171]().
*   `_plugin_unregisterexprfunction`: Unregisters an expression function [src/dbg/_plugins.cpp:173-176]().
*   `_plugin_registerformatfunction` / `_plugin_unregisterformatfunction`: Manages custom format functions [src/dbg/_plugins.cpp:193-201]().

Sources: [src/dbg/_plugins.cpp:17-201](), [src/dbg/plugin_loader.h:81-104]()

## Callbacks and CBTYPE

The callback system allows plugins to react to debugger events. Plugins register for these events using `_plugin_registercallback` [src/dbg/_plugins.cpp:17-20]().

### CBTYPE Enumeration
The `CBTYPE` enum defines available event hooks [src/dbg/_plugin_types.h:36]():

| CBTYPE | Description | Structure |
| :--- | :--- | :--- |
| `CB_INITDEBUG` | Debugging session started | `PLUG_CB_INITDEBUG` [src/dbg/_plugins.h:80-82]() |
| `CB_STOPDEBUG` | Debugging session stopped | `PLUG_CB_STOPDEBUG` [src/dbg/_plugins.h:85-87]() |
| `CB_STOPPINGDEBUG` | Debugging session is stopping | `PLUG_CB_STOPPINGDEBUG` [src/dbg/_plugins.h:90-92]() |
| `CB_CREATEPROCESS` | Target process created | `PLUG_CB_CREATEPROCESS` [src/dbg/_plugins.h:95-100]() |
| `CB_EXITPROCESS` | Target process exited | `PLUG_CB_EXITPROCESS` [src/dbg/_plugins.h:103-105]() |
| `CB_CREATETHREAD` | New thread created in target process | `PLUG_CB_CREATETHREAD` [src/dbg/_plugins.h:108-111]() |
| `CB_EXITTHREAD` | Thread exited in target process | `PLUG_CB_EXITTHREAD` [src/dbg/_plugins.h:114-117]() |
| `CB_SYSTEMBREAKPOINT` | System breakpoint hit | `PLUG_CB_SYSTEMBREAKPOINT` [src/dbg/_plugins.h:120-122]() |
| `CB_LOADDLL` | DLL loaded in target process | `PLUG_CB_LOADDLL` [src/dbg/_plugins.h:125-129]() |
| `CB_UNLOADDLL` | DLL unloaded from target process | `PLUG_CB_UNLOADDLL` [src/dbg/_plugins.h:132-134]() |
| `CB_OUTPUTDEBUGSTRING` | Debug string output by target process | `PLUG_CB_OUTPUTDEBUGSTRING` [src/dbg/_plugins.h:137-139]() |
| `CB_EXCEPTION` | Exception occurred | `PLUG_CB_EXCEPTION` [src/dbg/_plugins.h:142-144]() |
| `CB_BREAKPOINT` | Breakpoint hit | `PLUG_CB_BREAKPOINT` [src/dbg/_plugins.h:147-149]() |
| `CB_PAUSEDEBUG` | Debugger paused | `PLUG_CB_PAUSEDEBUG` [src/dbg/_plugins.h:152-154]() |
| `CB_RESUMEDEBUG` | Debugger resumed | `PLUG_CB_RESUMEDEBUG` [src/dbg/_plugins.h:157-159]() |
| `CB_STEPPED` | Single step completed | `PLUG_CB_STEPPED` [src/dbg/_plugins.h:162-164]() |
| `CB_ATTACH` | Debugger attached to process | `PLUG_CB_ATTACH` [src/dbg/_plugins.h:167-169]() |
| `CB_DETACH` | Debugger detached from process | `PLUG_CB_DETACH` [src/dbg/_plugins.h:172-174]() |
| `CB_DEBUGEVENT` | Any debug event occurred | `PLUG_CB_DEBUGEVENT` [src/dbg/_plugins.h:177-179]() |
| `CB_MENUENTRY` | Plugin menu item clicked | `PLUG_CB_MENUENTRY` [src/dbg/_plugins.h:182-184]() |
| `CB_WINEVENT` | Windows event processed by GUI | `PLUG_CB_WINEVENT` [src/dbg/_plugins.h:187-191]() |
| `CB_WINEVENTGLOBAL` | Global Windows event processed by GUI | `PLUG_CB_WINEVENTGLOBAL` [src/dbg/_plugins.h:194-197]() |
| `CB_LOADSAVEDB` | Database loaded or saved | `PLUG_CB_LOADSAVEDB` [src/dbg/_plugins.h:200-203]() |
| `CB_DBOPERATION` | Database item (bookmark, comment, etc.) added/removed | `PLUG_CB_DBOPERATION` [src/dbg/_plugins.h:330-334]() |
| `CB_DBLOADOPERATION` | Database item added/removed during database load | `PLUG_CB_DBOPERATION` [src/dbg/_plugins.h:330-334]() |
| `CB_FILTERSYMBOL` | Symbol filtering event | `PLUG_CB_FILTERSYMBOL` [src/dbg/_plugins.h:206-209]() |
| `CB_TRACEEXECUTE` | Called for every instruction during trace | `PLUG_CB_TRACEEXECUTE` [src/dbg/_plugins.h:212-215]() |
| `CB_SELCHANGED` | Selection changed in a view | `PLUG_CB_SELCHANGED` [src/dbg/_plugins.h:218-221]() |
| `CB_ANALYZE` | Code analysis completed | `PLUG_CB_ANALYZE` [src/dbg/_plugins.h:224-226]() |
| `CB_ADDRINFO` | Address information requested | `PLUG_CB_ADDRINFO` [src/dbg/_plugins.h:229-233]() |
| `CB_VALFROMSTRING` | Custom string-to-value resolution | `PLUG_CB_VALFROMSTRING` [src/dbg/_plugins.h:236-243]() |
| `CB_VALTOSTRING` | Custom value-to-string conversion | `PLUG_CB_VALTOSTRING` [src/dbg/_plugins.h:246-250]() |
| `CB_MENUPREPARE` | Menu is about to be displayed | `PLUG_CB_MENUPREPARE` [src/dbg/_plugins.h:253-255]() |
| `CB_STARTTRACE` | Tracing started | `PLUG_CB_STARTTRACE` [src/dbg/_plugins.h:258-260]() |
| `CB_STOPTRACE` | Tracing stopped | `PLUG_CB_STOPTRACE` [src/dbg/_plugins.h:263-265]() |

### Callback Architecture and Dispatch
The following diagram bridges the natural language concept of debugger event dispatching to internal code structures (`plugincbcall`, `gPluginCallbackList`, and `PLUG_CALLBACK`).

**Callback System Architecture**
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Event["Dispatch Debugger Event to Registered Plugins"]
        Execute["Execute Plugin Callback Function"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Dispatcher["plugincbcall() in plugin_loader.cpp"]
        List["gPluginCallbackList[CB_LAST]"]
        CBStruct["PLUG_CB_BREAKPOINT struct"]
        CallbackPtr["CBPLUGIN function pointer"]
    end

    Event --> Dispatcher
    Dispatcher --> List
    List --> CallbackPtr
    CallbackPtr --> Execute
    Dispatcher -.-> CBStruct
```
Sources: [src/dbg/plugin_loader.cpp:38](), [src/dbg/plugin_loader.h:79](), [src/dbg/_plugin_types.h:36]()

## Database Operation Batching (`DbCallbackBatcher`)

Database mutations (such as bookmarks, comments, labels, functions, loops, arguments, and address colors) support both singular and batch-style operations via `DbCallbackBatcher` [src/dbg/database_cb_batcher.h:6-29](). 

*   **Batching & Throttling**: `DbCallbackBatcher` collects database operations thread-locally (`tActiveBatcher`) and flushes them in batches (up to 8,096 operations per batch) or when the batcher scope exits [src/dbg/database_cb_batcher.cpp:6-117]().
*   **Callbacks**: Depending on whether the operations occur during runtime mutation or database loading, the engine fires `CB_DBOPERATION` or `CB_DBLOADOPERATION` carrying pointers to an array of `DbOperation` structs [src/dbg/database_cb_batcher.cpp:32-56](). The `PLUG_CB_DBOPERATION` structure contains an array of `DbOperation` pointers and the count of operations [src/dbg/_plugins.h:330-334]().
*   **Reentrancy Protection**: Reentrant operations triggered during callback execution are safely queued and drained iteratively after the in-flight batch completes [src/dbg/database_cb_batcher.cpp:86-117](). This is demonstrated in tests like `comment-reentrant` [src/tests/database_callbacks/README.md:69-72](), where a reentrant command is executed only after the initial batch callback completes [src/tests/database_callbacks/plugin.cpp:146-151]().

**Database Callback Batching Flow**
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Mutate["Trigger Database Mutation"]
        Batch["Batch Database Operations for Plugin Delivery"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CheckBatcher["DbCallbackBatcher::IsActive()"]
        AddOp["DbCallbackBatcher::Add()"]
        FlushOp["DbCallbackBatcher::flush()"]
        PlugCall["plugincbcall(CB_DBOPERATION)"]
        PlugCB["PLUG_CB_DBOPERATION struct"]
    end

    Mutate --> CheckBatcher
    CheckBatcher -- Active --> AddOp
    CheckBatcher -- Inactive --> PlugCall
    AddOp --> FlushOp
    FlushOp --> PlugCall
    PlugCall -.-> PlugCB
```
Sources: [src/dbg/database_cb_batcher.cpp:1-117](), [src/dbg/database_cb_batcher.h:1-29](), [src/dbg/_plugins.h:330-334](), [src/tests/database_callbacks/README.md:69-72](), [src/tests/database_callbacks/plugin.cpp:146-151]()

## Script API Headers (`_scriptapi_*.h`)

The Script API provides a higher-level C++ wrapper around engine routines, enabling plugins to interact with functions, symbols, labels, comments, bookmarks, and pattern matching [src/dbg/_scriptapi_function.h:6-30]().

*   `Script::Function`: Manages function boundaries and metadata (`Add`, `Get`, `GetInfo`, `DeleteRange`) [src/dbg/_scriptapi_function.h:19-27]().
*   `Script::Symbol`: Resolves and retrieves symbol lists [src/dbg/_scriptapi_symbol.h:18-28]().
*   `Script::Label`, `Script::Comment`, `Script::Bookmark`: Manage user-database annotations [src/dbg/_scriptapi_label.h:18-28](), [src/dbg/_scriptapi_comment.h:18-28](), [src/dbg/_scriptapi_bookmark.h:18-28]().
*   `Script::Pattern`: Performs pattern searches across process memory [src/dbg/_scriptapi_pattern.h:18-19]().

Sources: [src/dbg/_scriptapi_function.h:6-30](), [src/dbg/_scriptapi_label.h:6-30](), [src/dbg/_scriptapi_symbol.h:18-28](), [src/dbg/_scriptapi_comment.h:18-28](), [src/dbg/_scriptapi_bookmark.h:18-28](), [src/dbg/_scriptapi_pattern.h:18-19]()

## Plugin Development Best Practices

1.  **Thread Safety**: Most callbacks execute on the debugger's main or worker threads. Use `_plugin_waituntilpaused()` to ensure the debugee is in a stable paused state when performing synchronous operations [src/dbg/_plugins.cpp:153-161]().
2.  **Logging**: Use `_plugin_logprintf` or `_plugin_logputs` for console output. These wrap untranslated logging helpers (`dprintf_args_untranslated`, `dputs_untranslated`) to safely push messages to the GUI Log tab [src/dbg/_plugins.cpp:37-54](), [src/dbg/console.cpp:88-109]().
3.  **Unicode Handling**: Strings in the C-API use UTF-8. Use conversion utilities like `StringUtils::Utf8ToUtf16` when interacting with Win32 APIs [src/dbg/plugin_loader.cpp:144-145]().
4.  **Menu Integration**: Parent your custom menus and entries correctly using the handles supplied in `PLUG_SETUPSTRUCT` during `plugsetup` [src/dbg/_plugins.h:60-71](). The `MenuBuilder` class in the GUI layer is responsible for dynamically constructing menus, including those from plugins, and managing their visibility based on configuration [src/gui/Src/Utils/MenuBuilder.h:9-22](), [src/gui/Src/Gui/CustomizeMenuDialog.cpp:12-94]().

Sources: [src/dbg/_plugins.cpp:37-161](), [src/dbg/console.cpp:88-109](), [src/dbg/plugin_loader.cpp:144-145](), [src/dbg/_plugins.h:60-71](), [src/gui/Src/Utils/MenuBuilder.h:9-22](), [src/gui/Src/Gui/CustomizeMenuDialog.cpp:12-94]()

---

# Page: Conditional Breakpoints and Tracing

# Conditional Breakpoints and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/breakpoint.cpp](src/dbg/breakpoint.cpp)
- [src/dbg/breakpoint.h](src/dbg/breakpoint.h)
- [src/dbg/commands/cmd-breakpoint-control.cpp](src/dbg/commands/cmd-breakpoint-control.cpp)
- [src/dbg/commands/cmd-tracing.h](src/dbg/commands/cmd-tracing.h)
- [src/dbg/debugger_tracing.h](src/dbg/debugger_tracing.h)
- [src/gui/Src/Gui/SimpleTraceDialog.cpp](src/gui/Src/Gui/SimpleTraceDialog.cpp)
- [src/gui/Src/Gui/SimpleTraceDialog.h](src/gui/Src/Gui/SimpleTraceDialog.h)
- [src/gui/Src/Gui/SimpleTraceDialog.ui](src/gui/Src/Gui/SimpleTraceDialog.ui)
- [src/tests/trace_cmd_condition/target.cpp](src/tests/trace_cmd_condition/target.cpp)
- [src/tests/trace_cmd_condition/test.txt](src/tests/trace_cmd_condition/test.txt)

</details>



This page provides a high-level overview of conditional breakpoints and conditional tracing within x64dbg. These subsystems allow the debugger engine to evaluate expressions, manage hit counters, log telemetry, execute script commands, and automate trace execution without manual user intervention.

For deep technical details, see the child pages:
*   [Conditional Breakpoint Semantics](#7.1) — How break/log/command conditions are evaluated in `cbGenericBreakpoint`, fast resume, hit counters, and the conditional-breakpoint-control commands.
*   [Conditional Tracing and Trace Recording](#7.2) — `TraceState`, trace into/over commands, trace conditions and limits, `SimpleTraceDialog`, and the `TraceRecord` coverage bitmap.

---

## Conditional Breakpoints Overview

Conditional breakpoints extend standard breakpoints (software `INT3`, hardware `DRx`, memory, DLL, and exception breakpoints) by associating them with rich expression evaluation logic. When a breakpoint is hit, the engine evaluates conditions before deciding whether to pause execution, log information, or execute a script command [src/dbg/breakpoint.h:26-47]().

The `BREAKPOINT` structure defines fields that govern conditional and logging behavior:
*   `breakCondition`: Evaluated when the breakpoint is hit; if non-zero, execution pauses [src/dbg/breakpoint.h:38]().
*   `logText`: Format string supporting `{?:expr}` syntax for logging [src/dbg/breakpoint.h:39]().
*   `logCondition`: Expression determining whether `logText` is emitted [src/dbg/breakpoint.h:40]().
*   `commandText`: Script command executed automatically upon hit [src/dbg/breakpoint.h:41]().
*   `commandCondition`: Expression determining whether `commandText` runs [src/dbg/breakpoint.h:42]().
*   `fastResume`: Optimization flag that resumes execution immediately when the break condition is false, bypassing GUI/script overhead [src/dbg/breakpoint.h:45]().
*   `hitcount`: A counter that tracks how many times the breakpoint has been hit [src/dbg/breakpoint.h:44]().

Title: "Breakpoint Evaluation and Logging Architecture"
```mermaid
graph TD
    UserBreakpoint["Breakpoint Hit Event"] --> BpInfoFromAddr["BREAKPOINT* BpInfoFromAddr(BP_TYPE Type, duint Address)" src/dbg/breakpoint.cpp:80-100]
    BpInfoFromAddr --> BreakpointsMap["std::map<BreakpointKey, BREAKPOINT> breakpoints" src/dbg/breakpoint.cpp:17]
    BreakpointsMap --> EvaluateCond["BREAKPOINT::breakCondition / logText" src/dbg/breakpoint.h:38-40]
    EvaluateCond --> LogFileWriter["struct BreakpointLogFile" src/dbg/breakpoint.cpp:19-29]
    LogFileWriter --> FlushCall["void BpLogFileFlush()" src/dbg/breakpoint.h:85]
```
Sources: [src/dbg/breakpoint.h:26-85](), [src/dbg/breakpoint.cpp:16-30](), [src/dbg/breakpoint.cpp:80-100]()

For details on expression evaluation pipelines, fast resume optimizations, and control commands, see [Conditional Breakpoint Semantics](#7.1).

---

## Conditional Tracing Overview

Conditional tracing combines automated stepping with expression evaluation, stopping or logging based on state rather than fixed instruction counts. The tracing subsystem is centralized around `TraceState` and its helper structures [src/dbg/debugger_tracing.h:46-218]().

The `TraceState` structure manages the conditions for tracing, including:
*   `traceCondition`: An `ExpressionParser` and step counter to determine when to break the trace [src/dbg/debugger_tracing.h:51]().
*   `logCondition`: An `ExpressionParser` and text to determine when and what to log [src/dbg/debugger_tracing.h:117]().
*   `cmdCondition`: An `ExpressionParser` and text to determine when and what command to execute [src/dbg/debugger_tracing.h:149]().
*   `logFile`: The path to a file where trace logs are written [src/dbg/debugger_tracing.h:213]().
*   `partyFilter`: Filters tracing based on whether code is in user or system modules [src/dbg/debugger_tracing.h:217]().

Title: "Trace Step Execution and Control Flow"
```mermaid
graph TD
    TraceCommand["bool cbDebugTraceIntoConditional(int argc, char* argv[])" src/dbg/commands/cmd-tracing.h:5] --> SetCondition["TraceState::InitTraceCondition(const String & expression, duint maxSteps)" src/dbg/debugger_tracing.h:49]
    SetCondition --> TraceStateObj["TraceState traceState" src/dbg/debugger_tracing.h:46]
    TraceStateObj --> BreakTraceMethod["char TraceCondition::BreakTrace()" src/dbg/debugger_tracing.h:16]
    BreakTraceMethod --> RunInternal["bool cbDebugRunInternal(...)" src/dbg/commands/cmd-debug-control.cpp]
    RunInternal --> TitanEngineLoop["TitanEngine Debug Loop"]
```
Sources: [src/dbg/debugger_tracing.h:16-46](), [src/dbg/debugger_tracing.h:49](), [src/dbg/debugger_tracing.h:117](), [src/dbg/debugger_tracing.h:149](), [src/dbg/debugger_tracing.h:213](), [src/dbg/debugger_tracing.h:217](), [src/dbg/commands/cmd-tracing.h:5]()

For details on trace state machines, step limits, party filters, and trace recording coverage bitmaps, see [Conditional Tracing and Trace Recording](#7.2).

---

## SimpleTraceDialog User Interface

The `SimpleTraceDialog` class (`src/gui/Src/Gui/SimpleTraceDialog.cpp`) provides a graphical user interface for configuring conditional trace sessions [src/gui/Src/Gui/SimpleTraceDialog.cpp:9-138](). It allows users to set break conditions, log text, log conditions, command texts, command conditions, maximum trace counts, and module filters (`User Only`, `System Only`, or `All Modules`).

The dialog's UI elements are defined in `SimpleTraceDialog.ui` [src/gui/Src/Gui/SimpleTraceDialog.ui:1-212]().
*   `editBreakCondition`: Input for the trace break condition [src/gui/Src/Gui/SimpleTraceDialog.ui:104]().
*   `editLogText`: Input for the log text [src/gui/Src/Gui/SimpleTraceDialog.ui:121]().
*   `editLogCondition`: Input for the log condition [src/gui/Src/Gui/SimpleTraceDialog.ui:107]().
*   `editCommandText`: Input for the command text [src/gui/Src/Gui/SimpleTraceDialog.ui:117]().
*   `editCommandCondition`: Input for the command condition [src/gui/Src/Gui/SimpleTraceDialog.ui:150]().
*   `spinMaxTraceCount`: Sets the maximum number of trace steps [src/gui/Src/Gui/SimpleTraceDialog.ui:153]().
*   `radioFilterNone`, `radioFilterUser`, `radioFilterSystem`: Radio buttons for module filtering [src/gui/Src/Gui/SimpleTraceDialog.ui:165-195]().
*   `chkRecordTrace`: Checkbox to enable trace recording [src/gui/Src/Gui/SimpleTraceDialog.ui:59]().
*   `btnLogFile`: Button to select a log file [src/gui/Src/Gui/SimpleTraceDialog.ui:66]().

When the user accepts the dialog via `SimpleTraceDialog::on_btnOk_clicked`, a sequence of debugger commands is executed directly via `DbgCmdExecDirect` to synchronize the engine state [src/gui/Src/Gui/SimpleTraceDialog.cpp:43-105](). This includes commands like `TraceSetLog`, `TraceSetCommand`, `TraceSetLogFile`, `TraceSetStepFilter`, and the main trace command (e.g., `TraceIntoConditional`) [src/gui/Src/Gui/SimpleTraceDialog.cpp:67-99]().

Title: "SimpleTraceDialog Interaction Flow"
```mermaid
graph TD
    User["User Interaction"] --> SimpleTraceDialogClass["SimpleTraceDialog" src/gui/Src/Gui/SimpleTraceDialog.h:10]
    SimpleTraceDialogClass --> on_btnOk_clicked["void SimpleTraceDialog::on_btnOk_clicked()" src/gui/Src/Gui/SimpleTraceDialog.cpp:43]
    on_btnOk_clicked --> DbgCmdExecDirect1["DbgCmdExecDirect('TraceSetLog ...')" src/gui/Src/Gui/SimpleTraceDialog.cpp:67]
    on_btnOk_clicked --> DbgCmdExecDirect2["DbgCmdExecDirect('TraceSetCommand ...')" src/gui/Src/Gui/SimpleTraceDialog.cpp:73]
    on_btnOk_clicked --> DbgCmdExecDirect3["DbgCmdExecDirect('TraceSetLogFile ...')" src/gui/Src/Gui/SimpleTraceDialog.cpp:79]
    on_btnOk_clicked --> DbgCmdExecDirect4["DbgCmdExecDirect('TraceSetStepFilter ...')" src/gui/Src/Gui/SimpleTraceDialog.cpp:92]
    on_btnOk_clicked --> DbgCmdExecDirect5["DbgCmdExecDirect('TraceIntoConditional ...')" src/gui/Src/Gui/SimpleTraceDialog.cpp:99]
    DbgCmdExecDirect5 --> TraceStateObj["TraceState" src/dbg/debugger_tracing.h:46]
```
Sources: [src/gui/Src/Gui/SimpleTraceDialog.cpp:9-138](), [src/gui/Src/Gui/SimpleTraceDialog.ui:1-212](), [src/gui/Src/Gui/SimpleTraceDialog.h:10](), [src/dbg/debugger_tracing.h:46]()

---

## Runtime Variables and Expression Support

During conditional expression evaluation, the expression engine exposes runtime variables and format tokens:

| Variable / Construct | Description | Source Reference |
| :--- | :--- | :--- |
| `$hitcount` | Number of times the current breakpoint has been hit. | [src/dbg/breakpoint.h:44]() |
| `$tracecounter` | Number of steps taken in the current trace session. | [src/tests/trace_cmd_condition/test.txt:11]() |
| `$breakpointcondition` | Evaluated result of the latest breakpoint condition. | [src/dbg/debugger_tracing.h:16-27]() |
| `{?:expr}` | String formatting syntax for embedding evaluated expressions in logs. | [src/gui/Src/Gui/SimpleTraceDialog.cpp:21]() |

Sources: [src/dbg/breakpoint.h:44](), [src/dbg/debugger_tracing.h:16-27](), [src/gui/Src/Gui/SimpleTraceDialog.cpp:21](), [src/tests/trace_cmd_condition/test.txt:11]()

---

# Page: Conditional Breakpoint Semantics

# Conditional Breakpoint Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/_exports.cpp](src/dbg/_exports.cpp)
- [src/dbg/_global.cpp](src/dbg/_global.cpp)
- [src/dbg/_global.h](src/dbg/_global.h)
- [src/dbg/breakpoint.cpp](src/dbg/breakpoint.cpp)
- [src/dbg/breakpoint.h](src/dbg/breakpoint.h)
- [src/dbg/commands/cmd-breakpoint-control.cpp](src/dbg/commands/cmd-breakpoint-control.cpp)
- [src/dbg/commands/cmd-debug-control.cpp](src/dbg/commands/cmd-debug-control.cpp)
- [src/dbg/commands/cmd-tracing.cpp](src/dbg/commands/cmd-tracing.cpp)
- [src/dbg/debugger.cpp](src/dbg/debugger.cpp)
- [src/dbg/debugger.h](src/dbg/debugger.h)
- [src/dbg/formatfunctions.cpp](src/dbg/formatfunctions.cpp)
- [src/dbg/formatfunctions.h](src/dbg/formatfunctions.h)
- [src/dbg/x64dbg.cpp](src/dbg/x64dbg.cpp)

</details>



## Purpose and Scope

This document specifies the internal architecture, data structures, and evaluation semantics for conditional breakpoints within the x64dbg debugging engine (`src/dbg`). It outlines how breakpoint metadata (`BREAKPOINT`) is stored, how hit counters and fast-resume optimizations operate, how expression-based break, log, and command conditions are evaluated upon a debug event, and how user-facing commands and dialogs interact with the breakpoint subsystem.

Sources: `[src/dbg/breakpoint.h:26-47]`, `[src/dbg/breakpoint.cpp:17-185]()`

---

## Breakpoint Data Structure (`BREAKPOINT`)

Breakpoints in x64dbg are managed via the `BREAKPOINT` structure defined in `[src/dbg/breakpoint.h:26-47]`. This structure holds all state required for conditional evaluation, logging, and command execution when a breakpoint triggers.

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `addr` | `duint` | Virtual address or relative virtual address (RVA) of the breakpoint `[src/dbg/breakpoint.h:28-28]`. |
| `enabled` | `bool` | Indicates whether the breakpoint is currently enabled `[src/dbg/breakpoint.h:29-29]`. |
| `singleshoot` | `bool` | If `true`, the breakpoint is automatically deleted after its first hit `[src/dbg/breakpoint.h:30-30]`. |
| `active` | `bool` | Indicates whether the breakpoint is active in the current memory/module context `[src/dbg/breakpoint.h:31-31]`. |
| `silent` | `bool` | Suppresses the default notification message when the breakpoint is hit `[src/dbg/breakpoint.h:32-32]`. |
| `hitcount` | `uint32` | Incremented every time the breakpoint is encountered `[src/dbg/breakpoint.h:44-44]`. |
| `fastResume` | `bool` | If `true`, resumes execution immediately without GUI, script, or plugin notification if no break condition is met `[src/dbg/breakpoint.h:45-45]`. |
| `breakCondition` | `std::string` | C-like expression evaluated to determine if execution should halt `[src/dbg/breakpoint.h:38-38]`. |
| `logText` | `std::string` | Format string or text to log when the breakpoint fires `[src/dbg/breakpoint.h:39-39]`. |
| `logCondition` | `std::string` | Expression evaluated to determine whether `logText` should be logged `[src/dbg/breakpoint.h:40-40]`. |
| `commandText` | `std::string` | Script command to execute when the breakpoint fires `[src/dbg/breakpoint.h:41-41]`. |
| `commandCondition`| `std::string` | Expression evaluated to determine whether `commandText` should be executed `[src/dbg/breakpoint.h:42-42]`. |
| `logFile` | `std::string` | Optional file path where log output is redirected `[src/dbg/breakpoint.h:43-43]`. |

Sources: `[src/dbg/breakpoint.h:26-47]()`

---

## Breakpoint Hit Evaluation Pipeline

When a breakpoint triggers in the debug loop, the engine executes a series of evaluation steps before deciding whether to pause execution or resume the debuggee. 

### Evaluation Flow and Code Space Mapping

```mermaid
graph TD
    A["TitanEngineBreakpointCallback"] --> B["BpInfoFromAddr"]
    B --> C["IncrementHitCount"]
    C --> D{{"breakCondition evaluation"}}
    D -->|True or Empty| E["Halt Debugger / Notify GUI"]
    D -->|False| F{{"logCondition evaluation"}}
    F -->|True| G["Format and Write Log"]
    F -->|False| H{{"commandCondition evaluation"}}
    H -->|True| I["DbgCmdExecDirect commandText"]
    H -->|False| J{{"Check fastResume"}}
    G --> H
    I --> J
    J -->|True| K["Fast Resume without UI/Plugins"]
    J -->|False| L["Standard Resume / Pause Handling"]
```
*Figure 1: Breakpoint Hit Evaluation Flow mapping engine callback hooks to conditional execution logic and code entities.*

Sources: `[src/dbg/breakpoint.h:26-47]`, `[src/dbg/breakpoint.cpp:80-100]`, `[src/dbg/expressionparser.h:7-45]()`

---

## Fast Resume and Hit Counters

### Hit Counters
Every `BREAKPOINT` maintains a `hitcount` field `[src/dbg/breakpoint.h:44-44]`. Upon hitting a breakpoint, `hitcount` is atomically or mutually-exclusively incremented. Hit counters can be inspected or reset programmatically via `BpGetHitCount` and `BpResetHitCount` `[src/dbg/breakpoint.h:76-77]`. They can also be viewed and modified via the GUI in `EditBreakpointDialog` (`[src/gui/Src/Gui/EditBreakpointDialog.cpp:62-62]()`).

### Fast Resume Semantics
When `fastResume` is enabled (`[src/dbg/breakpoint.h:45-45]`), the debugger optimizes high-frequency conditional breakpoints. If `breakCondition` evaluates to `false` (or is empty), the engine logs text or executes commands (if their respective conditions match) and immediately resumes the target process without dispatching expensive IPC messages to the GUI layer or notifying loaded plugins. This significantly reduces overhead during tracing or conditional monitoring loops.

Sources: `[src/dbg/breakpoint.h:44-47]`, `[src/gui/Src/Gui/EditBreakpointDialog.cpp:59-112]()`

---

## Condition Evaluation and Scripting Integration

Conditions (`breakCondition`, `logCondition`, `commandCondition`) are parsed and evaluated using x64dbg's expression engine. 

### Expression Parsing
The core of expression evaluation is handled by the `ExpressionParser` class `[src/dbg/expressionparser.h:7-198]()`. This class tokenizes an input string and converts it into a Reverse Polish Notation (RPN) representation using the shunting-yard algorithm. The `Calculate` method then evaluates the RPN expression to produce a `duint` value.

### Variable Injection
Special variables and register states are exposed during expression evaluation. The `valfromstring` function `[src/dbg/_exports.cpp:90-93]` is used to convert string expressions into `duint` values, supporting various data types, registers, and flags.

### Log Formatting
`logText` supports string formatting functions and variable substitution. If `logFile` is specified, logs are routed to the designated file through `BreakpointLogFile` handlers (`[src/dbg/breakpoint.h:19-29]`). The `BpLogFileAcquire`, `BpLogFileRelease`, and `BpLogFileOpen` functions `[src/dbg/breakpoint.h:82-84]` manage file handles for breakpoint logging.

### GUI Validation
The GUI validates expressions dynamically inside `EditBreakpointDialog`, applying visual cues for valid and invalid expressions using `DbgIsValidExpression`.

Sources: `[src/dbg/breakpoint.h:19-47]`, `[src/dbg/expressionparser.h:7-198]`, `[src/dbg/_exports.cpp:90-93]()`

---

## Control Commands and GUI Configuration

Breakpoints and their conditions are managed via command line interfaces (such as `bp`, `bpe`, `bpd`, `bc`) implemented in `[src/dbg/commands/cmd-breakpoint-control.cpp:65-204]` and GUI dialogs (`[src/gui/Src/Gui/EditBreakpointDialog.cpp:99-112]()`).

### Command Line Interface
The `cmd-breakpoint-control.cpp` file `[src/dbg/commands/cmd-breakpoint-control.cpp:1-1535]` implements various commands for managing breakpoints:
- `cbDebugSetBPX`: Sets a new software breakpoint `[src/dbg/commands/cmd-breakpoint-control.cpp:65-145]`.
- `cbDebugDeleteBPX`: Deletes a breakpoint or all breakpoints `[src/dbg/commands/cmd-breakpoint-control.cpp:147-204]`.
- `cbEnableAllBreakpoints`: Enables all breakpoints of a specific type `[src/dbg/commands/cmd-breakpoint-control.cpp:26-44]`.
- `cbDisableAllBreakpoints`: Disables all breakpoints of a specific type `[src/dbg/commands/cmd-breakpoint-control.cpp:46-62]`.

These commands interact with the `BpNew`, `BpDelete`, and `BpEnable` functions `[src/dbg/breakpoint.h:54-60]` to modify the global `breakpoints` map `[src/dbg/breakpoint.cpp:17-17]()`.

### GUI Interaction and Storage Architecture

```mermaid
graph TD
    subgraph GUI_Layer ["GUI Layer"]
        BV["BreakpointsView"]
        EBD["EditBreakpointDialog"]
        BV --> EBD
        EBD --> BP_DATA_GUI["Breakpoints::Data"]
    end
    subgraph DBG_Engine ["Debugger Engine Storage"]
        BP_STORE["breakpoints"]
        BP_API["BpNew / BpSetBreakCondition"]
        BP_STORE --> BP_DATA_ENGINE["BREAKPOINT struct"]
    end
    subgraph Command_System ["Command System"]
        CMD_SETBPX["cbDebugSetBPX"]
        CMD_DELBPX["cbDebugDeleteBPX"]
        CMD_ENABLEALL["cbEnableAllBreakpoints"]
        CMD_DISABLEALL["cbDisableAllBreakpoints"]
    end

    BP_DATA_GUI --> BP_API
    BP_API --> BP_STORE
    CMD_SETBPX --> BP_STORE
    CMD_DELBPX --> BP_STORE
    CMD_ENABLEALL --> BP_STORE
    CMD_DISABLEALL --> BP_STORE
    BP_STORE --> BV
```
*Figure 2: Component Architecture mapping GUI dialogs and command handlers to internal breakpoint storage (`breakpoints`) and API functions.*

Sources: `[src/dbg/breakpoint.h:16-60]`, `[src/dbg/breakpoint.cpp:17-17]`, `[src/dbg/commands/cmd-breakpoint-control.cpp:1-1535]`

---

# Page: Conditional Tracing and Trace Recording

# Conditional Tracing and Trace Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/TraceRecord.cpp](src/dbg/TraceRecord.cpp)
- [src/dbg/TraceRecord.h](src/dbg/TraceRecord.h)
- [src/dbg/commands/cmd-tracing.h](src/dbg/commands/cmd-tracing.h)
- [src/dbg/database.cpp](src/dbg/database.cpp)
- [src/dbg/database.h](src/dbg/database.h)
- [src/dbg/debugger_tracing.h](src/dbg/debugger_tracing.h)
- [src/gui/Src/Gui/SimpleTraceDialog.cpp](src/gui/Src/Gui/SimpleTraceDialog.cpp)
- [src/gui/Src/Gui/SimpleTraceDialog.h](src/gui/Src/Gui/SimpleTraceDialog.h)
- [src/gui/Src/Gui/SimpleTraceDialog.ui](src/gui/Src/Gui/SimpleTraceDialog.ui)
- [src/gui/Src/Tracer/TraceBrowser.cpp](src/gui/Src/Tracer/TraceBrowser.cpp)
- [src/gui/Src/Tracer/TraceBrowser.h](src/gui/Src/Tracer/TraceBrowser.h)
- [src/gui/Src/Tracer/TraceDump.cpp](src/gui/Src/Tracer/TraceDump.cpp)
- [src/gui/Src/Tracer/TraceDump.h](src/gui/Src/Tracer/TraceDump.h)
- [src/gui/Src/Tracer/TraceFileDump.cpp](src/gui/Src/Tracer/TraceFileDump.cpp)
- [src/gui/Src/Tracer/TraceFileDump.h](src/gui/Src/Tracer/TraceFileDump.h)
- [src/gui/Src/Tracer/TraceFileReader.cpp](src/gui/Src/Tracer/TraceFileReader.cpp)
- [src/gui/Src/Tracer/TraceFileReader.h](src/gui/Src/Tracer/TraceFileReader.h)
- [src/gui/Src/Tracer/TraceFileReaderInternal.h](src/gui/Src/Tracer/TraceFileReaderInternal.h)
- [src/gui/Src/Tracer/TraceFileSearch.cpp](src/gui/Src/Tracer/TraceFileSearch.cpp)
- [src/gui/Src/Tracer/TraceFileSearch.h](src/gui/Src/Tracer/TraceFileSearch.h)
- [src/gui/Src/Tracer/TraceWidget.cpp](src/gui/Src/Tracer/TraceWidget.cpp)
- [src/gui/Src/Tracer/TraceWidget.h](src/gui/Src/Tracer/TraceWidget.h)
- [src/tests/trace_cmd_condition/target.cpp](src/tests/trace_cmd_condition/target.cpp)
- [src/tests/trace_cmd_condition/test.txt](src/tests/trace_cmd_condition/test.txt)

</details>



## Purpose and Scope
This page details the implementation of conditional tracing, execution trace recording, and coverage tracking within x64dbg. It covers state management structures (`TraceState`, `TraceCondition`, `TextCondition`), trace control commands in `src/dbg/commands/cmd-tracing.h`, the `SimpleTraceDialog` configuration UI (`src/gui/Src/Gui/SimpleTraceDialog.cpp`) [src/gui/Src/Gui/SimpleTraceDialog.cpp:9-138](), and the `TraceRecordManager` coverage bitmap engine (`src/dbg/TraceRecord.cpp`) [src/dbg/TraceRecord.cpp:14-191]() used for tracking hit counts, instruction boundaries, and persistent trace databases.

---

## 1. Trace State and Conditional Tracing Architecture

Conditional tracing in x64dbg allows stepping through code while dynamically evaluating break conditions, logging expressions, and executing custom scripting commands on each step. 

The core logic is managed by structures defined in the debugger engine:
* **`TraceCondition`**: Tracks step counts against a maximum step limit (`maxSteps`) and evaluates a break expression via the expression parser.
* **`TextCondition`**: Combines an optional evaluation condition with a string payload (used for log and command templates).
* **`TraceState`**: Encapsulates the global active trace context, holding pointers to `TraceCondition`, `TextCondition` (for logging and commands), log file handles (`BufferedWriter`), and module party filters (`partyFilter`).

### Trace Evaluation Pipeline

Title: Trace Evaluation Pipeline

```mermaid
graph TD
    A["TraceExecute / Step Event"] --> B["TraceState::IsActive()"]
    B --> C["TraceCondition::BreakTrace()"]
    C -->|Steps >= maxSteps or Condition True| D["Break Tracing (Stop)"]
    C -->|Continue| E["TraceState::EvaluateLog()"]
    E -->|Log Condition True| F["TraceState::LogWrite()"]
    F --> G["TraceState::EvaluateCmd()"]
    G -->|Command Condition True| H["Execute Trace Command"]
    H --> I["Continue Tracing"]

    classDef default font-family:sans-serif,font-size:12px;
```
Sources: `src/dbg/debugger.cpp:137-166`, `src/dbg/debugger_tracing.h`

---

## 2. Trace Commands and Execution Flow

Tracing operations are triggered via registered debugger commands. These commands configure the global `TraceState` and initiate execution control loops:

*   **`TraceIntoConditional` / `TraceOverConditional`**: Start conditional tracing into or over function calls. These commands internally invoke conditional trace handlers which call `dbgsettracecondition`.
*   **`TraceSetLog` / `TraceSetCommand`**: Configure format strings and conditions for logging and command evaluation during each trace step. Implemented by callback functions that call `dbgsettracelog` and `dbgsettracecmd`.
*   **`TraceSetLogFile`**: Sets the output file path for dumping trace logs. Handled by functions calling `dbgsettracelogfile`.
*   **`TraceSetStepFilter`**: Sets module party filters (`user`, `system`, or `none`) to restrict trace evaluation and stepping behavior.

### Trace Command Flow and Code Mapping

Title: Trace Command Execution Flow

```mermaid
graph TD
    A["User Command Line Input"] --> B["cbDebugTraceIntoConditional / cbDebugTraceOverConditional"]
    B --> C["genericConditionalTraceCommand"]
    C --> D["dbgsettracecondition"]
    D --> E["TraceState::InitTraceCondition"]
    E --> F["TraceState::InitLogFile"]
    F --> G["StepIntoWow64 / StepOverWrapper / StepIntoUser / StepOverUser"]
    G --> H["cbDebugRunInternal"]
    H --> I["Unlock WAITID_RUN & Resume Debugger Loop"]

    classDef default font-family:sans-serif,font-size:12px;
```
Sources: `src/dbg/debugger.cpp:137-160`, `src/dbg/commands/cmd-tracing.h`

---

## 3. SimpleTraceDialog UI and Configuration

The `SimpleTraceDialog` provides a graphical user interface (`src/gui/Src/Gui/SimpleTraceDialog.cpp`, `src/gui/Src/Gui/SimpleTraceDialog.ui`) for configuring and launching conditional traces [src/gui/Src/Gui/SimpleTraceDialog.cpp:9-138]().

### Dialog Workflow and Interaction

Title: SimpleTraceDialog UI Interaction Flow

```mermaid
graph TD
    A["SimpleTraceDialog::SimpleTraceDialog"] --> B["Load Settings MaxTraceCount"]
    B --> C["User Enters Break/Log/Command Conditions"]
    C --> D["User Selects Module Filter"]
    D --> E["SimpleTraceDialog::on_btnOk_clicked"]
    E --> F["DbgCmdExecDirect TraceSetLog"]
    F --> G["DbgCmdExecDirect TraceSetCommand"]
    G --> H["DbgCmdExecDirect TraceSetLogFile"]
    H --> I["DbgCmdExecDirect TraceSetStepFilter"]
    I --> J["DbgCmdExecDirect TraceIntoConditional / TraceOverConditional"]
    J --> K["accept() & Start Trace"]

    classDef default font-family:sans-serif,font-size:12px;
```
Sources: `src/gui/Src/Gui/SimpleTraceDialog.cpp:9-105`

When the user clicks **OK**, `SimpleTraceDialog::on_btnOk_clicked` executes a sequence of debugger commands (`TraceSetLog`, `TraceSetCommand`, `TraceSetLogFile`, `TraceSetStepFilter`) before issuing the final trace command [src/gui/Src/Gui/SimpleTraceDialog.cpp:65-103](). It also supports toggling trace recording via `TraceBrowser::toggleTraceRecording()` [src/gui/Src/Gui/SimpleTraceDialog.cpp:55-64](), interacting directly with `TraceBrowser::isRecording()` [src/gui/Src/Tracer/TraceBrowser.cpp:69-72]() and `DbgCmdExecDirect` [src/gui/Src/Tracer/TraceBrowser.cpp:80]() to start or stop recording sessions.

---

## 4. TraceRecord Coverage Bitmap

The `TraceRecordManager` (`src/dbg/TraceRecord.cpp`, `src/dbg/TraceRecord.h`) maintains memory page coverage bitmaps to track executed instructions, instruction boundaries, and hit counts [src/dbg/TraceRecord.cpp:14-34]().

### Coverage Record Types
*   **`TraceRecordBitExec`**: Allocates 1 bit per byte (4096 / 8 bytes per 4KB page) to track simple execution coverage [src/dbg/TraceRecord.cpp:49-52]().
*   **`TraceRecordByteWithExecTypeAndCounter`**: Allocates 1 byte per address containing a 2-bit execution type (`_InstructionHeading`, `_InstructionBody`, `_InstructionTailing`, `_InstructionOverlapped`) and a 6-bit hit counter [src/dbg/TraceRecord.cpp:53-56]().
*   **`TraceRecordWordWithExecTypeAndCounter`**: Allocates 2 bytes per address containing a 2-bit execution type and a 14-bit hit counter [src/dbg/TraceRecord.cpp:57-60]().

The `TraceRecordManager` singleton instance named `TraceRecord` manages a map of `TraceRecordPage` structures, where each page corresponds to a 4KB memory page in the debuggee [src/dbg/TraceRecord.cpp:14,38-40](). The function `setTraceRecordType` allocates and initializes these pages based on the desired `TraceRecordType` [src/dbg/TraceRecord.cpp:36-101]().

### TraceRecord Data Flow & Persistence

Title: TraceRecord Execution and Database Persistence Pipeline

```mermaid
graph TD
    A["CPU Execution / TraceExecute"] --> B["TraceRecordManager::TraceExecute"]
    B --> C["Lookup Page Hash ModHashFromAddr"]
    C -->|Page Found| D["Identify Record Type dataType"]
    D -->|TraceRecordBitExec| E["Set Bit in rawPtr Bitmap"]
    D -->|TraceRecordByteWithExecTypeAndCounter| F["Update 2-bit Type & Increment 6-bit Counter"]
    D -->|TraceRecordWordWithExecTypeAndCounter| G["Update 2-bit Type & Increment 14-bit Counter"]
    
    H["DbSave Database Event"] --> I["TraceRecordManager::saveToDb"]
    I --> J["Serialize Page RVA and rawPtr Data to JSON Root"]
    J --> K["Write to Database File / LZ4 Compress"]

    classDef default font-family:sans-serif,font-size:12px;
```
Sources: `src/dbg/TraceRecord.cpp:36-191`, `src/dbg/database.cpp:74-151`

### Database Serialization
Trace coverage data is persisted across debugging sessions through the database subsystem (`src/dbg/database.cpp`) [src/dbg/database.cpp:1-5](). When a database is saved via `DbSave`, `TraceRecord.saveToDb(root)` serializes active page records, RVAs, module indexes, and hit counts into the JSON root object, which is then compressed using LZ4 [src/dbg/database.cpp:74-151]().
Sources: `src/dbg/TraceRecord.cpp:14-101`, `src/dbg/database.cpp:74-151`

---

# Page: Cross-Platform and Auxiliary Tools

# Cross-Platform and Auxiliary Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cross/CMakeLists.txt](src/cross/CMakeLists.txt)
- [src/cross/cmake.toml](src/cross/cmake.toml)
- [src/cross/hex_viewer/DataTable.cpp](src/cross/hex_viewer/DataTable.cpp)
- [src/cross/hex_viewer/MainWindow.cpp](src/cross/hex_viewer/MainWindow.cpp)
- [src/cross/hex_viewer/MainWindow.h](src/cross/hex_viewer/MainWindow.h)
- [src/cross/hex_viewer/MiniHexDump.cpp](src/cross/hex_viewer/MiniHexDump.cpp)
- [src/cross/hex_viewer/main.cpp](src/cross/hex_viewer/main.cpp)
- [src/cross/minidump/MiniThreads.cpp](src/cross/minidump/MiniThreads.cpp)
- [src/cross/minidump/main.cpp](src/cross/minidump/main.cpp)
- [src/cross/release_notes/main.cpp](src/cross/release_notes/main.cpp)
- [src/cross/remote_table/main.cpp](src/cross/remote_table/main.cpp)
- [src/cross/widgets/CMakeLists.txt](src/cross/widgets/CMakeLists.txt)

</details>



The `src/cross` directory contains a suite of standalone tools, shared components, and alternative front-ends designed to provide debugger-like functionality outside the main `x64dbg` GUI process [src/cross/CMakeLists.txt:1-128](). Additionally, the automated test suite provides regression validation and automated execution verification [src/cross/CMakeLists.txt:42-45](). 

These auxiliary tools leverage a shared subset of GUI code known as `x64dbg::widgets` to deliver consistent binary inspection, disassembly, and hex dumping capabilities across platforms [src/cross/widgets/CMakeLists.txt:123-128]().

### Subtree Architecture

```mermaid
graph TD
    subgraph "Cross_Subtree_[src/cross]"
        hex_viewer["hex_viewer\n[src/cross/cmake.toml:80-96]"] --> widgets["x64dbg::widgets\n[src/cross/widgets/CMakeLists.txt:123-128]"]
        minidump["minidump\n[src/cross/cmake.toml:38-51]"] --> widgets
        remote_table["remote_table\n[src/cross/cmake.toml:53-64]"] --> widgets
        release_notes["release_notes\n[src/cross/cmake.toml:66-78]"] --> widgets
        debugger["debugger\n[src/cross/cmake.toml:107-124]"] --> ElfBug["ElfBug\n[src/cross/cmake.toml:98-106]"]
        debugger --> widgets
    end

    Sources["Sources: [src/cross/cmake.toml:38-124](), [src/cross/widgets/CMakeLists.txt:123-128]()"]
```

Sources: [src/cross/CMakeLists.txt:1-128](), [src/cross/widgets/CMakeLists.txt:123-128]()

---

## 8.1 Headless Mode

Headless mode provides a mechanism to execute the `dbg` engine and run script files or command sequences without launching the Qt graphical interface. It initializes via `_gui_guiinit` and establishes a command loop to process inputs from standard input or automated drivers.

State mirroring is handled via the `GuiState` struct, which tracks virtual addresses like disassembly (`disasm`), instruction pointers (`cip`), stack pointers (`csp`), and memory map references so that scripts expecting UI state remain compatible. 

For full details on console loops, script language registration, the Python test runner (`run.py`), and CI pipelines, see [Headless Mode](#8.1).

Sources: [src/cross/CMakeLists.txt:1-128]()

---

## 8.2 Cross-Platform Widgets and Hex Viewer

The `src/cross/widgets` library serves as the shared foundation for auxiliary tools, incorporating essential view components like `HexDump`, `Disassembly`, and `RegistersView`, along with accessibility adaptors via `CrossAccessible` [src/cross/widgets/CMakeLists.txt:30-117](). 

Key standalone binaries built upon this library include:
*   **hex_viewer**: A binary inspection tool integrated with `libpl` and pattern language parsing to analyze file structures [src/cross/cmake.toml:80-96](). The `MainWindow` class in `hex_viewer` manages the UI, including a `MiniHexDump` for hex display, a `CodeEditor` for pattern language, and a `DataTable` for inspecting selected data [src/cross/hex_viewer/MainWindow.h:22-64](), [src/cross/hex_viewer/DataTable.cpp:6-74]().
*   **minidump**: A cross-platform Windows minidump parser using `udmp-parser` and `linux-pe` to navigate dump contexts, memory maps, and threads [src/cross/cmake.toml:38-51](). The `minidump` application's `MainWindow` loads dump files and displays thread information using `MiniThreads` and map parsers [src/cross/minidump/MainWindow.h:18-49](), [src/cross/minidump/MainWindow.cpp:40-74]().
*   **remote_table**: A JSON-RPC WebSocket client and server pairing (`TableServer`, `OverlayFrame`) designed to render external tabular data inside an x64dbg-styled widget [src/cross/cmake.toml:53-64](). The `remote_table` application uses `QDarkApplication` for consistent theming [src/cross/remote_table/main.cpp:8-20]().
*   **release_notes**: A standalone dialog utility for viewing application change logs [src/cross/cmake.toml:66-78](). It uses `ReleaseNotesDialog` to display markdown content [src/cross/release_notes/main.cpp:6-31]().

**Auxiliary Tools Component Interaction**
```mermaid
graph TD
    subgraph "Applications"
        hv["hex_viewer\n[src/cross/cmake.toml:80-96]"]
        md["minidump\n[src/cross/cmake.toml:38-51]"]
        rt["remote_table\n[src/cross/cmake.toml:53-64]"]
        rn["release_notes\n[src/cross/cmake.toml:66-78]"]
    end

    subgraph "Shared_Framework"
        w["x64dbg::widgets\n[src/cross/widgets/CMakeLists.txt:123-128]"]
    end

    hv --> w
    md --> w
    rt --> w
    rn --> w

    Sources["Sources: [src/cross/cmake.toml:38-78](), [src/cross/widgets/CMakeLists.txt:123-128]()"]
```

For full details on widget hierarchies, standalone app implementations, and the Linux front-end, see [Cross-Platform Widgets and Hex Viewer](#8.2).

Sources: [src/cross/cmake.toml:38-96](), [src/cross/widgets/CMakeLists.txt:30-117](), [src/cross/hex_viewer/MainWindow.h:22-64](), [src/cross/hex_viewer/DataTable.cpp:6-74](), [src/cross/minidump/MainWindow.h:18-49](), [src/cross/minidump/MainWindow.cpp:40-74](), [src/cross/remote_table/main.cpp:8-20](), [src/cross/release_notes/main.cpp:6-31]()

---

## 8.3 ElfBug: Linux Debugger Core

`ElfBug` is a native Linux debugging engine implemented under `src/cross/ElfBug` [src/cross/cmake.toml:98-106](). It provides a low-level debug loop, signal handling, process/thread/memory abstractions, breakpoints, and register manipulation utilizing `ptrace` [src/cross/cmake.toml:98-106]().

The engine is wrapped by a Qt-based debugger front-end (`debugger`) that integrates `ElfBug` with `x64dbg::widgets` for cross-platform binary analysis on Linux [src/cross/cmake.toml:107-124]().

**ElfBug Architecture**
```mermaid
graph TD
    subgraph "Linux_Frontend"
        debugger["debugger (Qt)\n[src/cross/cmake.toml:107-124]"]
    end

    subgraph "ElfBug_Core"
        elfbug["ElfBug\n[src/cross/cmake.toml:98-106]"]
    end

    debugger --> elfbug

    Sources["Sources: [src/cross/cmake.toml:98-124]()"]
```

For full details on the debug loop, signal handling, abstractions, C API, and test harness, see [ElfBug: Linux Debugger Core](#8.3).

Sources: [src/cross/cmake.toml:98-124]()

---

# Page: Headless Mode

# Headless Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cross.yml](.github/workflows/cross.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [cmake/release.cmake](cmake/release.cmake)
- [script-plan.md](script-plan.md)
- [src/dbg/_plugins.cpp](src/dbg/_plugins.cpp)
- [src/dbg/_plugins.h](src/dbg/_plugins.h)
- [src/dbg/console.cpp](src/dbg/console.cpp)
- [src/dbg/console.h](src/dbg/console.h)
- [src/dbg/plugin_loader.cpp](src/dbg/plugin_loader.cpp)
- [src/dbg/plugin_loader.h](src/dbg/plugin_loader.h)
- [src/dbg/testing.cpp](src/dbg/testing.cpp)
- [src/exe/x64dbg_exe.cpp](src/exe/x64dbg_exe.cpp)
- [src/headless/headless.cpp](src/headless/headless.cpp)
- [src/tests/CMakeLists.txt](src/tests/CMakeLists.txt)
- [src/tests/README.md](src/tests/README.md)
- [src/tests/cmdline_attach/README.md](src/tests/cmdline_attach/README.md)
- [src/tests/cmdline_attach/driver.py](src/tests/cmdline_attach/driver.py)
- [src/tests/cmdline_attach/target.cpp](src/tests/cmdline_attach/target.cpp)
- [src/tests/cmdline_attach/test.txt](src/tests/cmdline_attach/test.txt)
- [src/tests/issue2725/README.md](src/tests/issue2725/README.md)
- [src/tests/issue2725/check.py](src/tests/issue2725/check.py)
- [src/tests/issue2725/target.cpp](src/tests/issue2725/target.cpp)
- [src/tests/issue2725/test.txt](src/tests/issue2725/test.txt)
- [src/tests/membp/test.range-write.txt](src/tests/membp/test.range-write.txt)
- [src/tests/run.py](src/tests/run.py)

</details>



The headless mode subsystem (`src/headless/headless.cpp`) enables automated regression testing, scripting, and remote or server-side debugging workflows by replacing the Qt GUI layer (`x64gui.dll`) with a lightweight command-line driver (`headless.exe`). It initializes the core debugging engine (`dbg`), routes debugger output to standard streams or log files, provides a command loop over standard input (`std::cin`), and hooks into the automated testing harness (`src/tests/run.py`) [src/headless/headless.cpp:1-546](), [src/tests/run.py:1-482](), [src/tests/README.md:1-213]().

Sources: [src/headless/headless.cpp:1-546](), [src/tests/README.md:1-213](), [src/tests/run.py:1-482]()

---

## Purpose and Scope

Headless Mode in x64dbg provides a mechanism to execute the debugger engine without the standard Qt-based Graphical User Interface (`x64gui.dll`). Implemented primarily via `src/headless/headless.cpp`, this mode provides a console-based command loop, thread-safe job queueing, script language registration, and full integration with the automated Python test runner (`src/tests/run.py`) and CI pipelines [src/headless/headless.cpp:1-546](), [src/tests/README.md:1-213]().

Sources: [src/headless/headless.cpp:1-546](), [src/tests/README.md:1-213]()

---

## Architecture and Initialization

Unlike standard execution which starts via `WinMain` in the GUI executable host [src/exe/x64dbg_exe.cpp:28-54](), headless mode initializes through a specialized entry point exported as `_gui_guiinit` [src/headless/headless.cpp:137-138](). 

### Initialization Flow
1. **DLL Export**: The bridge loads the headless DLL and invokes `_gui_guiinit(int argc, char* argv[])` [src/headless/headless.cpp:137-138]().
2. **Standard I/O Buffering**: Disables buffering on `stdout` and `stderr` using `setvbuf` for immediate log visibility [src/headless/headless.cpp:140-141]().
3. **Engine Initialization**: Invokes `DbgInitBlocking()` to start core debugger subsystems and block until ready [src/headless/headless.cpp:149-149]().
4. **Console Control**: Registers a console control handler (`consoleCtrlHandler`) to intercept `CTRL_C_EVENT`, `CTRL_CLOSE_EVENT`, and shutdown events [src/headless/headless.cpp:103-121](), [src/headless/headless.cpp:155-155]().

### Component Relationship

```mermaid
graph TD
    subgraph "Standard_Execution"
        x64dbg_exe["x64dbg_exe.cpp"] -->|Calls WinMain| BridgeStart["BridgeStart"]
        BridgeStart -->|Loads GUI| x64gui["x64gui.dll"]
    end

    subgraph "Headless_Execution"
        headless_exe["headless.exe"] -->|Loads Bridge| x64bridge["x64bridge.dll"]
        x64bridge -->|Invokes Export| guiinit["_gui_guiinit"]
        guiinit -->|Calls| DbgInitBlocking["DbgInitBlocking"]
        DbgInitBlocking -->|Initializes Core| x64dbg_dll["x64dbg.dll"]
    end

    guiinit -.->|Replaces| x64gui
```
Sources: [src/exe/x64dbg_exe.cpp:28-54](), [src/headless/headless.cpp:137-156]()

---

## Implementation Details: `GuiState` and Command Loop

Because many engine components expect a GUI layer to track active UI selections and window states, headless mode maintains a `GuiState` structure [src/headless/headless.cpp:123-135]().

### The `GuiState` Structure

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `disasm` | `duint` | Virtual VA of the disassembly selection [src/headless/headless.cpp:125-125]() |
| `cip` | `duint` | Current instruction pointer tracked by the headless "GUI" [src/headless/headless.cpp:126-126]() |
| `dump` | `duint` | Virtual VA of the hex dump selection [src/headless/headless.cpp:127-127]() |
| `stack` | `duint` | Virtual VA of the stack selection [src/headless/headless.cpp:128-128]() |
| `csp` | `duint` | Current stack pointer tracked by the headless "GUI" [src/headless/headless.cpp:129-129]() |
| `graph` | `duint` | Virtual VA of the graph view selection [src/headless/headless.cpp:130-130]() |
| `memmap` | `duint` | Virtual VA of the memory map selection [src/headless/headless.cpp:131-131]() |
| `symmod` | `duint` | Virtual VA of the symbol/module selection [src/headless/headless.cpp:132-132]() |
| `globalNotes` | `std::string` | Storage for global user notes [src/headless/headless.cpp:133-133]() |
| `debuggeeNotes` | `std::string` | Storage for debuggee-specific user notes [src/headless/headless.cpp:134-134]() |

### Command Loop and Script Language Registration
A dedicated `commandThread` reads commands from `std::cin` [src/headless/headless.cpp:158-161](). 
- **Direct Execution**: Standard commands are dispatched to the engine via `DbgCmdExecDirect` [src/headless/headless.cpp:16-16]().
- **Script Routing**: Commands can be prefixed with a script ID (e.g., `0>command`) to target specific registered script providers stored in the `scriptInfo` vector (`SCRIPTTYPEINFO`) [src/headless/headless.cpp:21-21](), [src/headless/headless.cpp:196-201]().
- **Thread Safety**: Commands are pushed into a `moodycamel::BlockingConcurrentQueue<std::function<bool()>>` queue and consumed synchronously by the main thread loop [src/headless/headless.cpp:25-25](), [src/headless/headless.cpp:206-213](), [src/headless/headless.cpp:218-222]().

```mermaid
sequenceDiagram
    participant Cin as "std::cin"
    participant Thd as "commandThread"
    participant Que as "BlockingConcurrentQueue"
    participant Init as "_gui_guiinit"
    participant Eng as "DbgCmdExecDirect"

    Cin->>Thd: "bp GetProcAddress"
    Thd->>Que: enqueue(job)
    Init->>Que: wait_dequeue(job)
    Que-->>Init: execute()
    Init->>Eng: DbgCmdExecDirect("bp GetProcAddress")
    Eng-->>Init: execution result
    Init->>Cin: printf output
```
Sources: [src/headless/headless.cpp:16-25](), [src/headless/headless.cpp:158-216](), [src/headless/headless.cpp:218-235]()

---

## Automated Testing and the Python Test Runner (`run.py`)

Headless mode serves as the underlying execution engine for the convention-based automated test suite located under `src/tests/` [src/tests/README.md:3-8]().

### Test Bundles and Layout
Each test is a bundle defined under `src/tests/<rel>/` containing:
- `target.cpp`: Compiled as the debuggee executable `bin/<arch>/tests/<rel>.exe` [src/tests/README.md:42-42]()
- `plugin.cpp` (optional): Compiled automatically as `<rel>.dp32` or `<rel>.dp64` [src/tests/README.md:43-43]()
- `test.txt` or `test.<variant>.txt`: Primary script file containing debugger commands and assertions [src/tests/README.md:44-45]()
- `driver.py` (optional): Custom Python driver script for complex process setup before headless attachment [src/tests/README.md:46-46]()

The `src/tests/CMakeLists.txt` file defines how these test bundles are built. The `x64dbg_add_test` function handles the creation of executables and plugins for each test [src/tests/CMakeLists.txt:40-163](). For example, it sets the output directories for test executables and plugins [src/tests/CMakeLists.txt:99-99](), [src/tests/CMakeLists.txt:137-137](). The `run.py` script discovers these tests by scanning `src/tests` for `test*.txt` files and then expects the corresponding built artifacts in `bin/<arch>/tests/` [src/tests/run.py:146-158](), [src/tests/README.md:72-72]().

### Testing Subsystem (`testing.cpp`)
When launched with the `-testing` command-line flag, the debugging engine enables testing primitives:
- **`TestInitialize` / `TestShutdown`**: Manages the global `TEST_STATE` struct [src/dbg/testing.cpp:11-20](), [src/dbg/testing.cpp:84-99]().
- **`TestAssertCommand`**: Evaluates script assertions via `cbInstrTestAssert`, logging failures and triggering `ScriptInterrupt::AbortAssertion` on mismatch [src/dbg/testing.cpp:80-80](), [src/dbg/testing.cpp:118-121](), [src/dbg/testing.cpp:128-150]().
- **`cbInstrTestFinalize`**: Emits the canonical `[x64dbg-test] FINAL status=pass|fail` log line and calls `GuiCloseApplication()` if running in headless mode [src/dbg/testing.cpp:152-190]().

### Test Execution & CI Flow

```mermaid
graph LR
    subgraph "CI_Environment"
        run_py["src/tests/run.py"] -->|Spawns headless.exe with args| headless_exe["bin/<arch>/headless.exe"]
        run_py -- "Collects logs and results" --> CI_Workflow["GitHub Actions Workflow"]
    end

    subgraph "Headless_Process"
        headless_exe -->|_gui_guiinit| headless_cpp["src/headless/headless.cpp"]
        headless_cpp -->|Loads Engine| x64dbg_dll["x64dbg.dll"]
        headless_cpp -->|Redirects Log| LogFile["Per-test Log File"]
        x64dbg_dll -->|Executes Script| testing_cpp["src/dbg/testing.cpp"]
    end

    testing_cpp -->|Asserts & Logs| TestAssertCommand["TestAssertCommand"]
    TestAssertCommand -->|Finalizes| cbInstrTestFinalize["cbInstrTestFinalize"]
    cbInstrTestFinalize -->|Emits FINAL status to LogFile| LogFile
    LogFile --> run_py
```
The `run.py` script is central to the automated testing process. It parses command-line arguments for architecture, debug engine, headless executable path, and test selection [src/tests/run.py:60-70](). It discovers tests based on the `src/tests` directory structure [src/tests/run.py:139-190]() and then launches `headless.exe` for each test with specific configurations, including an isolated user directory, a per-test `headless.ini` to select the debug engine, and log redirection [src/tests/README.md:199-206](). The script then monitors the log file for the `FINAL` status line to determine test success or failure [src/tests/run.py:15-15](), [src/tests/README.md:208-213]().

The CI workflow, defined in `.github/workflows/build.yml`, leverages `run.py` to execute tests for both x64 and x86 architectures, and both TitanEngine and GleeBug debug engines [src/tests/README.md:194-197](), [.github/workflows/build.yml:73-75](). It downloads build artifacts, sets up crash dump directories, and then runs `run.py` [.github/workflows/build.yml:82-99](). Test artifacts, including crash dumps, are uploaded if a test fails [.github/workflows/build.yml:101-109]().

Sources: [src/headless/headless.cpp:137-156](), [src/dbg/testing.cpp:84-190](), [src/tests/run.py:1-190](), [src/tests/README.md:1-213](), [src/tests/CMakeLists.txt:40-163](), [.github/workflows/build.yml:73-109]()

---

## Shutdown and Signal Handling

Headless mode handles clean termination via `requestShutdown()` [src/headless/headless.cpp:74-82]().
- **Console Events**: When `CTRL_C_EVENT` or `CTRL_CLOSE_EVENT` occurs, `consoleCtrlHandler` flags `consoleCloseRequested`, triggers `requestShutdown()`, and calls `CancelSynchronousIo()` on the command thread handle to unblock pending I/O operations [src/headless/headless.cpp:103-121]().
- **Process Teardown**: The main event loop exits, invokes cleanup routines, and terminates gracefully [src/headless/headless.cpp:218-235]().

Sources: [src/headless/headless.cpp:74-121](), [src/headless/headless.cpp:218-235]()

---

# Page: Cross-Platform Widgets and Hex Viewer

# Cross-Platform Widgets and Hex Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cross/CMakeLists.txt](src/cross/CMakeLists.txt)
- [src/cross/cmake.toml](src/cross/cmake.toml)
- [src/cross/debugger/gui/CPUStack.cpp](src/cross/debugger/gui/CPUStack.cpp)
- [src/cross/debugger/gui/CPUStack.h](src/cross/debugger/gui/CPUStack.h)
- [src/cross/hex_viewer/DataTable.cpp](src/cross/hex_viewer/DataTable.cpp)
- [src/cross/hex_viewer/MainWindow.cpp](src/cross/hex_viewer/MainWindow.cpp)
- [src/cross/hex_viewer/MainWindow.h](src/cross/hex_viewer/MainWindow.h)
- [src/cross/hex_viewer/MainWindow.ui](src/cross/hex_viewer/MainWindow.ui)
- [src/cross/hex_viewer/MiniHexDump.cpp](src/cross/hex_viewer/MiniHexDump.cpp)
- [src/cross/hex_viewer/PatternLanguage.cpp](src/cross/hex_viewer/PatternLanguage.cpp)
- [src/cross/hex_viewer/main.cpp](src/cross/hex_viewer/main.cpp)
- [src/cross/minidump/FileParser.cpp](src/cross/minidump/FileParser.cpp)
- [src/cross/minidump/FileParser.h](src/cross/minidump/FileParser.h)
- [src/cross/minidump/MainWindow.cpp](src/cross/minidump/MainWindow.cpp)
- [src/cross/minidump/MainWindow.h](src/cross/minidump/MainWindow.h)
- [src/cross/minidump/MiniThreads.cpp](src/cross/minidump/MiniThreads.cpp)
- [src/cross/minidump/MiniThreads.h](src/cross/minidump/MiniThreads.h)
- [src/cross/minidump/main.cpp](src/cross/minidump/main.cpp)
- [src/cross/release_notes/main.cpp](src/cross/release_notes/main.cpp)
- [src/cross/remote_table/main.cpp](src/cross/remote_table/main.cpp)
- [src/cross/vendor/CMakeLists.txt](src/cross/vendor/CMakeLists.txt)
- [src/cross/vendor/cmake.toml](src/cross/vendor/cmake.toml)
- [src/cross/widgets/Bridge.cpp](src/cross/widgets/Bridge.cpp)
- [src/cross/widgets/Bridge.h](src/cross/widgets/Bridge.h)
- [src/cross/widgets/CMakeLists.txt](src/cross/widgets/CMakeLists.txt)
- [src/cross/widgets/Configuration.cpp](src/cross/widgets/Configuration.cpp)
- [src/cross/widgets/Configuration.h](src/cross/widgets/Configuration.h)
- [src/cross/widgets/QDarkApplication.cpp](src/cross/widgets/QDarkApplication.cpp)
- [src/cross/widgets/Qt.cmake](src/cross/widgets/Qt.cmake)
- [src/dbg/_scriptapi_pattern.cpp](src/dbg/_scriptapi_pattern.cpp)
- [src/dbg/_scriptapi_symbol.cpp](src/dbg/_scriptapi_symbol.cpp)
- [src/dbg/_scriptapi_symbol.h](src/dbg/_scriptapi_symbol.h)
- [src/gui/Src/Gui/CustomizeMenuDialog.cpp](src/gui/Src/Gui/CustomizeMenuDialog.cpp)
- [src/gui/Src/Gui/CustomizeMenuDialog.h](src/gui/Src/Gui/CustomizeMenuDialog.h)
- [src/gui/Src/Gui/CustomizeMenuDialog.ui](src/gui/Src/Gui/CustomizeMenuDialog.ui)
- [src/gui/Src/Utils/MenuBuilder.cpp](src/gui/Src/Utils/MenuBuilder.cpp)
- [src/gui/Src/Utils/MenuBuilder.h](src/gui/Src/Utils/MenuBuilder.h)

</details>



The `src/cross` directory contains components designed to be decoupled from the main x64dbg debugger engine, facilitating standalone tools and cross-platform compatibility. This includes a shared widget library (`src/cross/widgets`) [src/cross/widgets/CMakeLists.txt:123-128](), a specialized standalone hex viewer (`hex_viewer`) [src/cross/CMakeLists.txt:197-223](), a minidump parser (`minidump`) [src/cross/CMakeLists.txt:82-108](), remote table data synchronization via JSON-RPC (`remote_table`) [src/cross/CMakeLists.txt:135-154](), and the native Linux debugging front-end (`debugger`) [src/cross/cmake.toml:108-126]().

---

## 1. Shared Widget Library (`src/cross/widgets`)

The shared widget library provides a bridge between the debugger's UI logic and standalone applications. It replicates or shims essential debugger services to allow complex widgets (such as the Hex Dump, Disassembly, and Stack views) to function without the full x64dbg `Bridge` and `DBG` layers [src/cross/widgets/Bridge.cpp:1-273]().

### 1.1 Configuration and Bridge Shims
Standalone tools use a local configuration system to manage themes, fonts, and colors via the `Configuration` class [src/cross/widgets/Configuration.cpp:1-31](). The `Bridge.h` header provides simplified versions of debugger APIs, such as `DbgMemRead` and `DbgMemWrite`, which are redirected to a `MemoryProvider` interface [src/cross/widgets/Bridge.h:113-124]().

*   **`MemoryProvider`**: A virtual interface implemented by adapters (e.g., `DumpMemoryProvider` [src/cross/minidump/FileParser.cpp:12-36]() or `DbgAdapter` [src/cross/widgets/Bridge.h:113-124]()) used by widgets to read/write memory, find ranges, check pointer attributes, and handle register updates [src/cross/widgets/Bridge.h:113-124]().
*   **`DbgSetMemoryProvider`**: Global registration point for setting the active data source [src/cross/widgets/Bridge.cpp:37-40]().
*   **`DbgFunctions`**: Returns a `DBGFUNCTIONS` struct populated with lambdas wrapping the current `MemoryProvider`, allowing widgets to perform operations like `ModBaseFromAddr` or `MemPatch` [src/cross/widgets/Bridge.cpp:86-151]().
*   **`DbgEval`**: A stubbed expression evaluator that parses basic hex strings and numeric values for standalone use [src/cross/widgets/Bridge.cpp:215-244]().

### 1.2 Build System and Dependencies
The library is compiled as a static library target (`x64dbg_widgets`) and is integrated into various standalone targets like `minidump`, `remote_table`, and `hex_viewer` [src/cross/widgets/CMakeLists.txt:123-151](), [src/cross/cmake.toml:38-96](). It pulls in vendor dependencies via configuration files [src/cross/vendor/cmake.toml:1-33]().

#### Diagram: Bridge and MemoryProvider Architecture
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        MP["MemoryProvider [src/cross/widgets/Bridge.h]"]
        BP["DbgSetMemoryProvider [src/cross/widgets/Bridge.cpp]"]
        DP["DumpMemoryProvider [src/cross/minidump/FileParser.cpp]"]
        DA["DbgAdapter [src/cross/debugger/core/DbgAdapter.h]"]
        FN["DbgFunctions [src/cross/widgets/Bridge.cpp]"]
    end

    subgraph "Widget_Consumers"
        HD["HexDump"]
        ST["CPUStack [src/cross/debugger/gui/CPUStack.h]"]
        DS["Disassembly"]
    end

    DP -->|"inherits"| MP
    DA -->|"inherits"| MP
    BP -->|"registers"| MP
    HD -->|"queries via"| FN
    ST -->|"reads via"| MP
    DS -->|"reads via"| FN
```

#### Entity Mapping: Code to System Names

| Code Entity | System Role | File Path |
| :--- | :--- | :--- |
| `MemoryProvider` | Abstract Data Source Interface | [src/cross/widgets/Bridge.h:113-124]() |
| `DbgSetMemoryProvider` | Data Source Registration Function | [src/cross/widgets/Bridge.cpp:37-40]() |
| `DbgFunctions` | Shim Struct for Engine Exports | [src/cross/widgets/Bridge.cpp:86-151]() |

Sources: [src/cross/widgets/Bridge.cpp:1-273](), [src/cross/widgets/Bridge.h:1-214](), [src/cross/widgets/Configuration.cpp:1-31](), [src/cross/CMakeLists.txt:1-238]()

---

## 2. Standalone Hex Viewer (`hex_viewer`)

The `hex_viewer` is a standalone executable located in `src/cross/hex_viewer` [src/cross/CMakeLists.txt:197-223](). It serves as a primary implementation of pattern language integration, providing a hex editor capable of parsing and visualizing binary file structures using a C-like pattern description syntax [src/cross/hex_viewer/MainWindow.cpp:1-55]().

### 2.1 MainWindow and Data Flow
`MainWindow` coordinates the interaction between the file buffer (`File`), the hex dump widget (`MiniHexDump`), and structural analysis components [src/cross/hex_viewer/MainWindow.cpp:14-54](). It configures memory access to allow the hex dump to inspect raw file contents by calling `DbgSetMemoryProvider` [src/cross/hex_viewer/MainWindow.cpp:30-54]().

### 2.2 Structural Analysis and UI Components
The hex viewer integrates pattern languages and inspector widgets to define and parse binary layouts:
*   **`DataTable`**: An inspector view displaying primitive interpretations (e.g., `uint8`, `int16`, floating-point values) of currently selected bytes [src/cross/hex_viewer/MainWindow.cpp:117-129]().
*   **`TypeWidget`**: Visualizes the parsed structural tree, enabling direct navigation to specific offsets within the hex view [src/cross/hex_viewer/MainWindow.cpp:115-129]().

Sources: [src/cross/CMakeLists.txt:197-223](), [src/cross/hex_viewer/MainWindow.cpp:1-225]()

---

## 3. Minidump Parser (`minidump`)

The `minidump` tool parses Windows minidump files using external parsing utilities and integrates them into cross-platform widgets [src/cross/CMakeLists.txt:82-128](), [src/cross/minidump/FileParser.cpp:1-36]().
*   **`DumpMemoryProvider`**: Implements the `MemoryProvider` interface to bridge minidump memory blocks (`udmpparser::MemBlock_t`) to shared widgets [src/cross/minidump/FileParser.cpp:12-87]().
*   **`DmpFileParser`**: Extracts memory regions, thread contexts (`RIP`/`EIP`), and register states from the underlying dump structure [src/cross/minidump/FileParser.cpp:103-215]().

Sources: [src/cross/CMakeLists.txt:82-128](), [src/cross/minidump/FileParser.cpp:1-215]()

---

## 4. Remote Table and JSON-RPC (`remote_table`)

The `remote_table` executable facilitates remote data visualization and table synchronization via communication protocols [src/cross/CMakeLists.txt:135-164]().
*   **`RemoteTable`**: Implements communication logic and client/server handlers for data synchronization [src/cross/CMakeLists.txt:135-152]().
*   **`OverlayFrame`**: A custom widget for rendering remote UI overlays over debugger views [src/cross/CMakeLists.txt:135-152]().

Sources: [src/cross/CMakeLists.txt:135-164]()

---

## 5. Linux Debugger Front-End (`debugger`)

The Linux debugger front-end (`src/cross/debugger`) provides a native Qt user interface on Linux backed by the `ElfBug` debugging engine [src/cross/cmake.toml:108-126]().

*   **`DbgAdapter`**: Implements `MemoryProvider` and wraps the C-API of `ElfBug` to translate native debug events into Qt signals [src/cross/debugger/gui/CPUStack.cpp:1-38](), [src/cross/debugger/gui/CPUStack.h:1-6]().
*   **`CPUStack`**: Cross-platform stack visualization widget providing stack dumping, realignment (`realignSlot`), stack freezing (`freezeStackSlot`), and disassembly follow support (`followDisasmSlot`) [src/cross/debugger/gui/CPUStack.cpp:14-212](), [src/cross/debugger/gui/CPUStack.h:15-75]().

#### Diagram: Linux Debugger Architecture and ElfBug Integration
```mermaid
graph TD
    subgraph "Code_Entity_Space:[src/cross/debugger]"
        DA["DbgAdapter [DbgAdapter.cpp]"]
        CS["CPUStack [CPUStack.cpp]"]
    end

    subgraph "Native_Engine_Space"
        EB["ElfBugDebugger"]
    end

    DA -->|"invokes C-API"| EB
    EB -->|"callbacks"| DA
    DA -->|"signals registersUpdated"| CS
    CS -->|"reads stack via MemoryProvider"| DA
```

#### Entity Mapping: Code to System Names

| Code Entity | System Role | File Path |
| :--- | :--- | :--- |
| `DbgAdapter` | Qt Adapter / MemoryProvider for ElfBug | [src/cross/debugger/gui/CPUStack.h:6-6]() |
| `CPUStack` | Cross-Platform Stack Dump Widget | [src/cross/debugger/gui/CPUStack.h:15-16]() |

Sources: [src/cross/cmake.toml:108-126](), [src/cross/debugger/gui/CPUStack.cpp:1-212](), [src/cross/debugger/gui/CPUStack.h:1-75]()

---

# Page: ElfBug: Linux Debugger Core

# ElfBug: Linux Debugger Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cross/ElfBug/ElfBug/api/elfbug_api.cpp](src/cross/ElfBug/ElfBug/api/elfbug_api.cpp)
- [src/cross/ElfBug/ElfBug/api/elfbug_api.h](src/cross/ElfBug/ElfBug/api/elfbug_api.h)
- [src/cross/ElfBug/ElfBug/core/Debugger.Attach.cpp](src/cross/ElfBug/ElfBug/core/Debugger.Attach.cpp)
- [src/cross/ElfBug/ElfBug/core/Debugger.Launch.cpp](src/cross/ElfBug/ElfBug/core/Debugger.Launch.cpp)
- [src/cross/ElfBug/ElfBug/core/Debugger.Loop.Events.cpp](src/cross/ElfBug/ElfBug/core/Debugger.Loop.Events.cpp)
- [src/cross/ElfBug/ElfBug/core/Debugger.Loop.Signal.cpp](src/cross/ElfBug/ElfBug/core/Debugger.Loop.Signal.cpp)
- [src/cross/ElfBug/ElfBug/core/Debugger.Loop.cpp](src/cross/ElfBug/ElfBug/core/Debugger.Loop.cpp)
- [src/cross/ElfBug/ElfBug/core/Debugger.cpp](src/cross/ElfBug/ElfBug/core/Debugger.cpp)
- [src/cross/ElfBug/ElfBug/core/Debugger.h](src/cross/ElfBug/ElfBug/core/Debugger.h)
- [src/cross/ElfBug/ElfBug/process/Process.h](src/cross/ElfBug/ElfBug/process/Process.h)
- [src/cross/ElfBug/ElfBug/process/ProcessArch.cpp](src/cross/ElfBug/ElfBug/process/ProcessArch.cpp)
- [src/cross/ElfBug/ElfBug/process/ProcessArch.h](src/cross/ElfBug/ElfBug/process/ProcessArch.h)
- [src/cross/ElfBug/ElfBug/process/ProcessList.cpp](src/cross/ElfBug/ElfBug/process/ProcessList.cpp)
- [src/cross/ElfBug/ElfBug/process/ProcessList.h](src/cross/ElfBug/ElfBug/process/ProcessList.h)
- [src/cross/ElfBug/ElfBug/thread/Registers.cpp](src/cross/ElfBug/ElfBug/thread/Registers.cpp)
- [src/cross/ElfBug/ElfBug/thread/Registers.h](src/cross/ElfBug/ElfBug/thread/Registers.h)
- [src/cross/ElfBug/ElfBug/thread/Thread.cpp](src/cross/ElfBug/ElfBug/thread/Thread.cpp)
- [src/cross/ElfBug/ElfBug/thread/Thread.h](src/cross/ElfBug/ElfBug/thread/Thread.h)
- [src/cross/ElfBug/ElfBug/types/Global.h](src/cross/ElfBug/ElfBug/types/Global.h)
- [src/cross/ElfBug/tests/CMakeLists.txt](src/cross/ElfBug/tests/CMakeLists.txt)
- [src/cross/ElfBug/tests/TestHarness.h](src/cross/ElfBug/tests/TestHarness.h)
- [src/cross/ElfBug/tests/TestSupport.h](src/cross/ElfBug/tests/TestSupport.h)
- [src/cross/ElfBug/tests/cmake.toml](src/cross/ElfBug/tests/cmake.toml)
- [src/cross/ElfBug/tests/targets/TargetUtil.h](src/cross/ElfBug/tests/targets/TargetUtil.h)
- [src/cross/ElfBug/tests/targets/clone_process.cpp](src/cross/ElfBug/tests/targets/clone_process.cpp)
- [src/cross/ElfBug/tests/targets/exit_race.cpp](src/cross/ElfBug/tests/targets/exit_race.cpp)
- [src/cross/ElfBug/tests/targets/segfault.cpp](src/cross/ElfBug/tests/targets/segfault.cpp)
- [src/cross/ElfBug/tests/targets/vfork_wait.cpp](src/cross/ElfBug/tests/targets/vfork_wait.cpp)
- [src/cross/ElfBug/tests/test_api.cpp](src/cross/ElfBug/tests/test_api.cpp)
- [src/cross/ElfBug/tests/test_attach.cpp](src/cross/ElfBug/tests/test_attach.cpp)
- [src/cross/ElfBug/tests/test_breakpoints.cpp](src/cross/ElfBug/tests/test_breakpoints.cpp)
- [src/cross/ElfBug/tests/test_detach.cpp](src/cross/ElfBug/tests/test_detach.cpp)
- [src/cross/ElfBug/tests/test_lifecycle.cpp](src/cross/ElfBug/tests/test_lifecycle.cpp)
- [src/cross/ElfBug/tests/test_multithread.cpp](src/cross/ElfBug/tests/test_multithread.cpp)
- [src/cross/ElfBug/tests/test_signals.cpp](src/cross/ElfBug/tests/test_signals.cpp)
- [src/cross/ElfBug/tests/test_suspend.cpp](src/cross/ElfBug/tests/test_suspend.cpp)
- [src/cross/debugger/core/DbgAdapter.cpp](src/cross/debugger/core/DbgAdapter.cpp)
- [src/cross/debugger/core/DbgAdapter.h](src/cross/debugger/core/DbgAdapter.h)
- [src/cross/debugger/gui/MainWindow.cpp](src/cross/debugger/gui/MainWindow.cpp)
- [src/cross/debugger/gui/MainWindow.h](src/cross/debugger/gui/MainWindow.h)

</details>



## Purpose and Scope

ElfBug is the native Linux debugging engine for x64dbg, located under `src/cross/ElfBug/` [src/cross/ElfBug/ElfBug/core/Debugger.cpp:1](). It provides complete process and thread lifecycle management, raw `ptrace`-based debug loop coordination, multi-threaded signal dispatch, memory page and address translation, breakpoint insertion/removal, register context management, and a C-compatible API (`elfbug_api.h`) designed to feed x64dbg's cross-platform GUI frontend. This page details its architecture, core control loops, internal abstractions, and verification test suite.

---

## 1. Debugger Core Architecture and Control Loop

The core execution engine centers around the `ElfBug::Debugger` class defined in `src/cross/ElfBug/ElfBug/core/Debugger.h` [src/cross/ElfBug/ElfBug/core/Debugger.h:63-79](). It controls tracee creation via `Init()` and initialization sequences [src/cross/ElfBug/ElfBug/core/Debugger.cpp:69-116](), monitors execution via `Start()` [src/cross/ElfBug/ElfBug/core/Debugger.cpp:162-166](), and manages thread synchronization states such as pause, resume, single-stepping, and step-over logic.

The debug loop processes raw Linux kernel stop notifications from `waitpid()` and dispatches corresponding events (`cbCreateProcess`, `cbBreakpoint`, `cbException`) to subclasses or API adapters. When threads must be resumed or temporarily single-stepped off breakpoints, `resumeAllThreads()` implements a two-pass architecture: the first pass steps individual threads off pending breakpoint instructions while keeping others frozen, and the second pass executes `PTRACE_CONT` across all running tracee threads [src/cross/ElfBug/ElfBug/core/Debugger.Loop.cpp:73-180]().

### Diagram: Debugger Lifecycle and Loop Control

```mermaid
graph TD
    UserInit["ElfBug::Debugger::Init"] -->|Sets up paths & args| DebuggerInit["ElfBug::Debugger::Attach"]
    DebuggerInit --> UserStart["ElfBug::Debugger::Start"]
    UserStart --> Launch["ElfBug::Debugger::debugLoop"]
    Launch --> WaitEvent["WaitForStop / waitpid"]
    WaitEvent --> HandleSig["ElfBug::Debugger::repairStoppedThread"]
    HandleSig --> Resume["ElfBug::Debugger::resumeAllThreads"]
    Resume --> Launch
```

Sources: `[src/cross/ElfBug/ElfBug/core/Debugger.cpp:69-166]`, `[src/cross/ElfBug/ElfBug/core/Debugger.Loop.cpp:73-180]`, `[src/cross/ElfBug/ElfBug/core/Debugger.h:63-79]()`

---

## 2. Signal Handling and Event Routing

Linux debugging relies heavily on asynchronous signal delivery through `ptrace`. The `ElfBug::Debugger` signal subsystem handles kernel faults, group stops, and software breakpoints.

- **`repairStoppedThread`**: Inspects stopped threads via `PTRACE_GETSIGINFO`, populates fault addresses using `si_addr` when signals like `SIGSEGV`, `SIGBUS`, `SIGILL`, `SIGFPE`, or `SIGTRAP` occur, and adjusts instruction pointers (`RIP`/`EIP`) if an `INT3` breakpoint trap was encountered [src/cross/ElfBug/ElfBug/core/Debugger.Loop.Signal.cpp:149-169]().
- **`swallowPendingSigstop`**: Intercepts and clears artificial `SIGSTOP` signals injected during thread attachment or multi-threaded synchronization [src/cross/ElfBug/ElfBug/core/Debugger.Loop.Signal.cpp:184-210]().
- **`stopAllThreads`**: Forcefully halts all running threads within a thread group using `tgkill` with `SIGSTOP` during pause requests or breakpoint hits [src/cross/ElfBug/ElfBug/core/Debugger.h:137-138]().

### Diagram: Signal Processing and Thread Repair Flow

```mermaid
graph TD
    KernelSignal["KernelStop: ptrace stop"] --> WaitPid["WaitResult: WaitForStop"]
    WaitPid --> Repair["ElfBug::Debugger::repairStoppedThread"]
    Repair --> GetSigInfo["PTRACE_GETSIGINFO"]
    GetSigInfo --> CheckSig{"StopShouldQueue"}
    CheckSig -->|SIGTRAP| CheckInt3{"ElfBug::Debugger::claimBreakpointTrap"}
    CheckInt3 -->|Yes| Rewind["Rewind RIP by 1"]
    CheckInt3 -->|No| ReportTrap["Report trap / signal"]
    CheckSig -->|SIGSEGV/SIGBUS| QueueFault["FaultAddress extraction"]
    CheckSig -->|SIGSTOP| Swallow["ElfBug::Debugger::swallowPendingSigstop"]
```

Sources: `[src/cross/ElfBug/ElfBug/core/Debugger.Loop.Signal.cpp:39-210]`, `[src/cross/ElfBug/ElfBug/core/Debugger.h:137-138]()`

---

## 3. Process, Thread, and Memory Abstractions

ElfBug encapsulates target OS primitives into robust C++ classes: `ElfBug::Process`, `ElfBug::Thread`, and `ElfBug::Registers`.

- **`ElfBug::Process`**: Manages the collection of threads (`std::unordered_map<pid_t, std::unique_ptr<Thread>>`), breakpoint registries, and virtual memory access [src/cross/ElfBug/ElfBug/process/Process.h:15-21](). Memory reads and writes optimize throughput by interacting directly with `/proc/pid/mem` file descriptors (`memFdLocked()`), falling back to alternative methods when necessary [src/cross/ElfBug/ElfBug/process/Process.h:32-37]() [src/cross/ElfBug/ElfBug/process/Process.h:77-82]().
- **`ElfBug::Thread`**: Tracks execution context, thread state, and pending signals [src/cross/ElfBug/ElfBug/process/Process.h:11-12]().
- **`ElfBug::Registers`**: Wraps architecture-specific register sets (`user_regs_struct` on x86_64), providing uniform accessors for General Purpose Registers, Instruction Pointers (`RIP`), Stack Pointers (`RSP`), and Base Pointers (`RBP`) [src/cross/ElfBug/ElfBug/api/elfbug_api.cpp:30-56]().

### Diagram: Process and Thread Architecture

```mermaid
classDiagram
    class Debugger {
        +Process* mProcess
        +Thread* mThread
        +Start()
        +Continue()
    }
    class Process {
        +pid_t pid
        +Arch arch
        +unordered_map threads
        +MemRead()
        +MemWrite()
        +SetBreakpoint()
    }
    class Thread {
        +pid_t tid
        +Registers registers
        +bool mRunning
        +HasPendingBreakpoint()
    }
    class Registers {
        +Read()
        +Write()
        +Gip()
        +Gsp()
    }
    Debugger --> Process : "owns active"
    Process --> Thread : "contains many"
    Thread --> Registers : "contains"
```

Sources: `[src/cross/ElfBug/ElfBug/process/Process.h:15-83]`, `[src/cross/ElfBug/ElfBug/api/elfbug_api.cpp:30-56]()`

---

## 4. Breakpoint System

The breakpoint subsystem handles software and memory breakpoints across the target process address space.

- **Software Breakpoints**: Implemented via short `INT3` (`0xCC`) opcodes. When setting a software breakpoint via `Process::SetBreakpoint()`, ElfBug reads the original instruction byte, caches it, and replaces it with `0xCC` [src/cross/ElfBug/ElfBug/process/Process.h:40-42]() using internal helper routines.
- **Stepping Past Breakpoints**: When a thread hits a breakpoint, the instruction pointer is rewound. Before resuming execution, `resumeAllThreads()` invokes `stepPastBreakpointByte()`, which temporarily restores the original instruction byte, single-steps the thread past the instruction via `PTRACE_SINGLESTEP`, and re-applies the `0xCC` trap byte [src/cross/ElfBug/ElfBug/core/Debugger.Loop.cpp:73-141]().
- **Memory Breakpoints**: Designed for page-level access monitoring, leveraging virtual memory protections (`mprotect`) and `SIGSEGV` fault handling [src/cross/ElfBug/ElfBug/process/Process.h:55-58]().

Sources: `[src/cross/ElfBug/ElfBug/process/Process.h:40-58]`, `[src/cross/ElfBug/ElfBug/core/Debugger.Loop.cpp:73-141]()`

---

## 5. C API and Adapter Layer

To integrate with the cross-platform GUI and debugging adapters, ElfBug exposes a C-compatible API wrapped by `ElfBugDebugger` [src/cross/ElfBug/ElfBug/api/elfbug_api.cpp:129-164]().

- **Memory Map & Module Queries**: Parses process memory mappings to extract executable code segments, memory permissions, module base addresses, and pathnames via internal helper routines [src/cross/ElfBug/ElfBug/api/elfbug_api.cpp:137-205]().
- **Memory & Register Access**: Exposes thread-safe memory reads/writes and register modification helpers for consumption by higher-level UI widgets and adapters [src/cross/ElfBug/ElfBug/api/elfbug_api.cpp:1-127]().
- **Breakpoint Queuing**: Queues asynchronous breakpoint requests from the UI layer to be safely committed against the tracee process during pauses [src/cross/ElfBug/ElfBug/api/elfbug_api.cpp:146-150]().

### Diagram: ElfBug C API Interaction

```mermaid
graph TD
    GUI["x64dbg GUI (MainWindow)"] --> ElfBugCreate["ElfBugCreate()"]
    GUI --> ElfBugInit["ElfBugInit()"]
    GUI --> ElfBugAttach["ElfBugAttach()"]
    GUI --> ElfBugMemRead["ElfBugMemRead()"]
    GUI --> ElfBugMemWrite["ElfBugMemWrite()"]
    GUI --> ElfBugSetRegister["ElfBugSetRegister()"]
    GUI --> ElfBugGetRegisters["ElfBugGetRegisters()"]
    GUI --> ElfBugSetBreakpoint["ElfBugSetBreakpoint()"]
    GUI --> ElfBugDeleteBreakpoint["ElfBugDeleteBreakpoint()"]
    GUI --> ElfBugContinue["ElfBugContinue()"]
    GUI --> ElfBugStepInto["ElfBugStepInto()"]
    GUI --> ElfBugStepOver["ElfBugStepOver()"]
    GUI --> ElfBugPause["ElfBugPause()"]
    GUI --> ElfBugStop["ElfBugStop()"]
    GUI --> ElfBugDetach["ElfBugDetach()"]
    GUI --> ElfBugDebugger["ElfBugDebugger (internal)"]
    ElfBugDebugger --> DebuggerCore["ElfBug::Debugger"]
    DebuggerCore --> Process["ElfBug::Process"]
    Process --> Thread["ElfBug::Thread"]
    Thread --> Registers["ElfBug::Registers"]
```

Sources: `[src/cross/ElfBug/ElfBug/api/elfbug_api.cpp:1-206]`, `[src/cross/debugger/gui/MainWindow.cpp:37-108]()`

---

## 6. Test Harness and Validation Suite

ElfBug is verified using a comprehensive test suite built on Catch2 (`ElfBug_tests`) and managed via CMake and `cmake.toml` [src/cross/ElfBug/tests/cmake.toml:6-36]() [src/cross/ElfBug/tests/CMakeLists.txt:21-81]().

- **Test Fixtures**: Dedicated minimal ELF binaries compiled with `-g -O0 -pie` under `src/cross/ElfBug/tests/cmake.toml` test specific debugging edge cases [src/cross/ElfBug/tests/cmake.toml:73-77]():
  - `end_immediately`: Validates clean startup and exit [src/cross/ElfBug/tests/cmake.toml:78-82]().
  - `exit_code_42`: Verifies exit code propagation [src/cross/ElfBug/tests/cmake.toml:108-112]().
  - `hello_elfbug`: Exercises software breakpoint hits and round-trip persistence [src/cross/ElfBug/tests/cmake.toml:90-94]().
  - `segfault`: Validates signal capture and fault address reporting [src/cross/ElfBug/tests/cmake.toml:102-106]().
  - `multi_threaded`: Tests multi-threaded process debugging [src/cross/ElfBug/tests/cmake.toml:114-119]().
  - `step_over_targets`: Verifies step-over functionality [src/cross/ElfBug/tests/cmake.toml:121-125]().
  - `exec_target`: Tests `execve` handling [src/cross/ElfBug/tests/cmake.toml:127-131]().
  - `clone_trap`, `clone_relay`, `clone_process`: Test process cloning and `fork`/`vfork` scenarios [src/cross/ElfBug/tests/cmake.toml:167-171](), [src/cross/ElfBug/tests/cmake.toml:193-198](), [src/cross/ElfBug/tests/cmake.toml:200-203]().
- **Recording Debugger**: Tests utilize a specialized wrapper (`RecordingDebugger`) to record asynchronous debug events (`EventType::SystemBreakpoint`, `EventType::Breakpoint`, `EventType::ExitProcess`, `EventType::InternalError`) in a thread-safe queue for assertion verification [src/cross/ElfBug/tests/TestHarness.h:58-91]() [src/cross/ElfBug/tests/TestHarness.h:96-137]().

### Diagram: Test Harness Structure

```mermaid
graph TD
    ElfBugTests["ElfBug_tests (Executable)"] --> Catch2["Catch2 Framework"]
    ElfBugTests --> ElfBugLib["ElfBug Library"]
    ElfBugTests --> TestHarness["TestHarness.h"]
    TestHarness --> RecordingDebugger["RecordingDebugger (Wrapper)"]
    RecordingDebugger --> ElfBugCallbacks["ElfBugCallbacks (API)"]
    ElfBugTests --> TestFiles["test_*.cpp"]
    TestFiles --> Fixtures["elfbug_fixture_* (Executables)"]
    Fixtures --> TargetSources["targets/*.cpp"]
    Fixtures --> CMakeLists["CMakeLists.txt / cmake.toml"]
```

Sources: `[src/cross/ElfBug/tests/cmake.toml:6-203]`, `[src/cross/ElfBug/tests/CMakeLists.txt:21-81]`, `[src/cross/ElfBug/tests/TestHarness.h:58-137]()`

---

# Page: Internationalization and Accessibility

# Internationalization and Accessibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/Src/Accessible/Accessible.cpp](src/gui/Src/Accessible/Accessible.cpp)
- [src/gui/Src/Accessible/Accessible.h](src/gui/Src/Accessible/Accessible.h)
- [src/gui/Src/Accessible/AccessibleDisassembly.cpp](src/gui/Src/Accessible/AccessibleDisassembly.cpp)
- [src/gui/Src/Accessible/AccessibleHexDump.cpp](src/gui/Src/Accessible/AccessibleHexDump.cpp)
- [src/gui/Src/Accessible/AccessibleRegistersView.h](src/gui/Src/Accessible/AccessibleRegistersView.h)

</details>



This page provides a high-level overview of the multi-language support (i18n) and accessibility subsystems in x64dbg. The localization framework relies on Qt's translation architecture, while screen reader accessibility is implemented via custom `QAccessibleInterface` adapters for custom-painted views.

For deep technical details, refer to the child pages:
- [Translation Workflow](#9.1)
- [Accessibility (Screen Reader Support)](#9.2)

---

## Internationalization (i18n)

The localization architecture uses Qt's `QTranslator` system, loading `.ts` source files and compiled `.qm` binaries based on the `Engine.Language` configuration setting. Translation templates are managed through batch scripts and integrated with Crowdin for community contributions, alongside the structured documentation tree located under `docs/`.

| Component | Role |
| :--- | :--- |
| `x64dbg.ts` | Base XML translation template containing all translatable strings. |
| `maketranslatetemplate.bat` | Build script used to regenerate translation templates from source files. |
| **Crowdin** | Platform utilized for external community localization workflows. |

For a complete guide on adding or updating languages, see [Translation Workflow](#9.1).

Sources: `[src/gui/Src/Accessible/Accessible.cpp:10-36]()`

---

## Accessibility (Screen Reader Support)

Because core components like disassembly, memory dumps, and registers are custom-painted widgets rather than standard controls, x64dbg implements a dedicated accessibility namespace with specialized `QAccessibleInterface` wrappers (`[src/gui/Src/Accessible/Accessible.cpp:10-36]()`, `[src/gui/Src/Accessible/AccessibleRegistersView.h:33-52]()`).

### Accessible View Hierarchy
The accessibility subsystem maps UI widgets to assistive technology clients (such as UI Automation on Windows, AT-SPI2 on Linux, and AXUIElement on macOS) using an interface factory pattern (`[src/gui/Src/Accessible/Accessible.cpp:10-36]()`).

**Diagram: Accessibility Factory Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["ScreenReaderUIA_AT-SPI_AXUIElement"]
    end

    subgraph "CodeEntitySpace_Accessible" ["Code Entity Space: src/gui/Src/Accessible"]
        factory["accessibleInterfaceFactory"]
        C["AccessibleDisassembly"]
        D["AccessibleHexDump"]
        E["AccessibleRegistersView"]
        F["AccessibleStdTable"]
        G["AccessibleTraceBrowser"]
    end

    subgraph "CodeEntitySpace_Widgets" ["GUI Widgets: src/gui/Src"]
        W1["Disassembly"]
        W2["HexDump"]
        W3["RegistersView"]
        W4["AbstractStdTable"]
        W5["TraceBrowser"]
    end

    A -- "Queries OS Bridge" --> factory
    factory -- "Instantiates" --> C
    factory -- "Instantiates" --> D
    factory -- "Instantiates" --> E
    factory -- "Instantiates" --> F
    factory -- "Instantiates" --> G

    C -- "Wraps" --> W1
    D -- "Wraps" --> W2
    E -- "Wraps" --> W3
    F -- "Wraps" --> W4
    G -- "Wraps" --> W5
```
Sources: `[src/gui/Src/Accessible/Accessible.cpp:10-36]()`, `[src/gui/Src/Accessible/AccessibleRegistersView.h:33-52]()`, `[src/gui/Src/Accessible/AccessibleHexDump.cpp:7-18]()`, `[src/gui/Src/Accessible/AccessibleDisassembly.cpp:15-30]()`

### Table and View Abstractions
The base table component `AbstractTableView` is exposed via accessible adapters, which construct virtual cells and structural headers to support screen readers. To maintain high performance with large memory and debugging datasets, visible bounds are constrained and cached.

**Diagram: Table Accessibility Structure**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        ATVQuery["AssistiveTableClientNavigation"]
    end

    subgraph "CodeEntitySpace_Widgets" ["Widget Layer: src/gui/Src/BasicView"]
        ATV["AbstractTableView"]
    end

    subgraph "CodeEntitySpace_Accessible" ["Accessibility Layer: src/gui/Src/Accessible"]
        AATV["AccessibleAbstractTableView"]
        AHex["AccessibleHexDump"]
        ADis["AccessibleDisassembly"]
    end

    ATVQuery -- "Requests Row_Col Data" --> AATV
    ATV -- "Supplies Model Data" --> AATV
    AATV -- "Subclasses" --> AHex
    AATV -- "Subclasses" --> ADis
    
    AHex -- "Retrieves Cell Content" --> ATV
    ADis -- "Inspects Instruction Buffer" --> ATV
```
Sources: `[src/gui/Src/Accessible/AccessibleHexDump.cpp:7-78]()`, `[src/gui/Src/Accessible/AccessibleDisassembly.cpp:15-135]()`

Testing and validation are automated across platforms using Python accessibility test suites that inspect element trees, scrolling behavior, and model synchronization.

For full implementation details, class hierarchies, and testing instructions, see [Accessibility (Screen Reader Support)](#9.2).

---

## Related Child Pages
- [Translation Workflow](#9.1) — Detailed guide on `.ts` files, Crowdin, localization scripts, and the `docs/` documentation tree.
- [Accessibility (Screen Reader Support)](#9.2) — Technical breakdown of `QAccessibleInterface` implementations, custom cell proxies (`AccessibleHexDump`, `AccessibleRegistersView`), and UIA script testing.

---

# Page: Translation Workflow

# Translation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/sponsors/malcore.png](.github/sponsors/malcore.png)
- [.github/sponsors/telekom.svg](.github/sponsors/telekom.svg)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake.toml](cmake.toml)
- [cmake/VSFlags.cmake](cmake/VSFlags.cmake)
- [docs/commands/conditional-breakpoint-control/SetBreakpointCondition.md](docs/commands/conditional-breakpoint-control/SetBreakpointCondition.md)
- [docs/commands/index.rst](docs/commands/index.rst)
- [src/dbg/commandparser.cpp](src/dbg/commandparser.cpp)
- [src/dbg/commandparser.h](src/dbg/commandparser.h)
- [src/gui/Src/main.cpp](src/gui/Src/main.cpp)
- [src/gui/Src/main.h](src/gui/Src/main.h)
- [src/headless/signaturecheck.cpp](src/headless/signaturecheck.cpp)
- [src/tests/commandparser/plugin.cpp](src/tests/commandparser/plugin.cpp)
- [src/tests/commandparser/target.cpp](src/tests/commandparser/target.cpp)
- [src/tests/commandparser/test.txt](src/tests/commandparser/test.txt)
- [src/third_party/CMakeLists.txt](src/third_party/CMakeLists.txt)

</details>



## Purpose and Scope
This page details the internationalization (i18n) and localization architecture used within the x64dbg graphical user interface (`src/gui`). It covers how translatable user-interface strings are extracted from source code annotations via `tr()`, managed through Crowdin, compiled into binary Qt message catalogs (`.qm`), loaded at runtime by `MyApplication` and `MainWindow`, and how the documentation tree (`docs/`) is structured.

Sources:
* [src/gui/Src/main.cpp:181-205]()

---

## Translation Architecture & Data Flow

The translation subsystem bridges human-readable text from source code annotations (`tr()`) into XML-based translation source files (`.ts`), compiles them into compact binary message catalogs (`.qm`), and loads them dynamically during application initialization.

### String Localization Pipeline

The following diagram bridges the "Natural Language Space" (where human translators and Crowdin operate) with the "Code Entity Space" (where build scripts, Qt tools, and C++ classes process the files).

Title: String Localization Pipeline Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CrowdinUI["CrowdinWebUI"]
        LocalizedStrings["LocalizedStrings(.ts/.xliff)"]
    end

    subgraph "CodeEntitySpace"
        GUICPP["src/gui/*.cpp"]
        MakeTranslateTemplate["maketranslatetemplate.bat"]
        X64dbgTsTemplate["x64dbg.ts"]
        X64dbgLangTs["x64dbg_[lang].ts"]
        X64dbgLangQm["x64dbg_[lang].qm"]
        X64dbgTranslationsPro["x64dbg_translations.pro"]
    end

    subgraph "RuntimeExecution"
        MyApplication["MyApplication (src/gui/Src/main.cpp)"]
        MainWindow["MainWindow (src/gui/Src/Gui/MainWindow.cpp)"]
        RetranslateUi["retranslateUi() (ui_MainWindow.h)"]
        GUIDisplay["GUIDisplay"]
    end

    CrowdinUI -->|ManualTranslation| LocalizedStrings
    GUICPP -->|trMacros| MakeTranslateTemplate
    MakeTranslateTemplate -->|lupdateEngine| X64dbgTsTemplate
    X64dbgTsTemplate -->|Upload| CrowdinUI
    LocalizedStrings -->|Download| X64dbgLangTs
    X64dbgLangTs -->|lreleaseEngine| X64dbgLangQm
    X64dbgTranslationsPro -->|DefinesTargets| X64dbgLangTs
    X64dbgLangQm -->|QTranslatorLoad| MyApplication
    MyApplication -->|InstallTranslator| MainWindow
    MainWindow -->|LanguageChange| RetranslateUi
    RetranslateUi -->|UpdateLabels| GUIDisplay
```

Sources:
* [src/gui/Src/main.cpp:181-205]()

---

## Components and Files

### 1. Translation Source Files (`.ts`)
XML-based files managed by Qt's `lupdate` and `lrelease` tools:
* **`x64dbg.ts`**: The master template containing all raw strings extracted from source code without target translations.
* **`x64dbg_[lang].ts`**: Language-specific source files (e.g., `x64dbg_zh_CN.ts`) holding source-to-target mappings.

### 2. Compiled Translation Files (`.qm`)
Binary, release-ready files generated via `lrelease`. The GUI runtime loads these binary catalogs during application startup [src/gui/Src/main.cpp:190-205]().

### 3. The Qt Project File (`x64dbg_translations.pro`)
Enumerates all language `.ts` files recognized by the Qt build pipeline for string extraction and binary compilation.

### 4. `maketranslatetemplate.bat`
A developer utility script that invokes Qt's `lupdate.exe` across the `src/gui` directory to discover modified `tr()` invocations and refresh `x64dbg.ts`.

### 5. Documentation Tree (`docs/`)
The `docs/` repository structure contains Markdown and reStructuredText documentation references (such as `docs/commands/index.rst` and individual command markdown files under `docs/commands/`) which parallel the user-facing command system and assist translators with contextual reference manuals.

Sources:
* [src/gui/Src/main.cpp:190-205]()

---

## Crowdin Integration

x64dbg integrates with Crowdin to coordinate community-driven translations:

| Step | Action | Tool / Entity |
| :--- | :--- | :--- |
| 1 | Extract strings to `x64dbg.ts` | `maketranslatetemplate.bat` |
| 2 | Upload `x64dbg.ts` to Crowdin | Project Maintainer |
| 3 | Translate strings in web UI | Community Translators |
| 4 | Download updated `.ts` files | Project Maintainer |
| 5 | Compile to `.qm` | `lrelease.exe` |

Sources:
* [.github/CONTRIBUTING.md:14-14]()
* [README.md:5-5]()

---

## Technical Implementation in Code

The GUI layer (`src/gui`) uses the `MyApplication` class to manage translation loading based on configuration preferences retrieved from the engine settings via the Bridge.

### Code-to-Logic Mapping

Title: Code Entity Mapping for Localization Runtime

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        MyAppClass["MyApplication (src/gui/Src/main.cpp)"]
        BridgeSettingGetFunc["BridgeSettingGet (src/gui/Src/main.cpp)"]
        QTranslatorLoad["QTranslator::load (src/gui/Src/main.cpp)"]
        GCurrentLocale["gCurrentLocale (src/gui/Src/main.h)"]
        MainWindowClass["MainWindow (src/gui/Src/Gui/MainWindow.cpp)"]
    end

    subgraph "SystemLogic"
        LocalizedUI["Localized User Interface"]
    end

    BridgeSettingGetFunc -->|FetchesLanguageKey| GCurrentLocale
    GCurrentLocale -->|DeterminesFilePath| QTranslatorLoad
    QTranslatorLoad -->|LoadsQmFile| MyAppClass
    MainWindowClass -->|UsesTrForUI| MyAppClass
    MyAppClass -->|TranslatesUI| LocalizedUI
```

Sources:
* [src/gui/Src/main.cpp:181-205]()
* [src/gui/Src/main.h:24-31]()

### GUI Update and Initialization
Locale initialization occurs inside the application's `main` routine [src/gui/Src/main.cpp:181-187]():
1. **Setting Retrieval**: Queries the `"Language"` setting via `BridgeSettingGet("Engine", "Language", gCurrentLocale)` [src/gui/Src/main.cpp:181-187]().
2. **Fallback**: Falls back to `QLocale::system().uiLanguages()` if unconfigured [src/gui/Src/main.cpp:181-187]().
3. **Qt Internal Translations**: Loads Qt framework standard translations [src/gui/Src/main.cpp:190-192]().
4. **x64dbg Translations**: Loads `x64dbg_[locale].qm` from the `../translations` directory [src/gui/Src/main.cpp:195-205]().

### Thread Safety and Strings
Thread-local storage manages localized string buffers safely across GUI worker threads via `TLS_TranslatedString` (a `thread_local` instance of `TranslatedStringStorage`) [src/gui/Src/main.cpp:96-96](), [src/gui/Src/main.h:26-31]().

Sources:
* [src/gui/Src/main.cpp:181-205]()
* [src/gui/Src/main.h:26-31]()

---

## Summary of Workflow for Contributors

1. **Adding Strings**: Wrap UI strings with `tr("Your String")` inside `src/gui` classes.
2. **Updating Template**: Execute `maketranslatetemplate.bat` to refresh `x64dbg.ts`.
3. **Translating**: Submit and review translations on Crowdin.
4. **Testing Localizations**:
   - Compile `.ts` to `.qm` using `lrelease`.
   - Place `x64dbg_[lang].qm` into the `translations` directory [src/gui/Src/main.cpp:196-198]().
   - Restart the application to load the locale based on `gCurrentLocale` [src/gui/Src/main.cpp:199-205]().

Sources:
* [src/gui/Src/main.cpp:196-205]()

---

# Page: Accessibility (Screen Reader Support)

# Accessibility (Screen Reader Support)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cross/tests/accessibility/README.md](src/cross/tests/accessibility/README.md)
- [src/cross/tests/accessibility/minidump_accessibility.py](src/cross/tests/accessibility/minidump_accessibility.py)
- [src/gui/Src/Accessible/Accessible.cpp](src/gui/Src/Accessible/Accessible.cpp)
- [src/gui/Src/Accessible/Accessible.h](src/gui/Src/Accessible/Accessible.h)
- [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp](src/gui/Src/Accessible/AccessibleAbstractTableView.cpp)
- [src/gui/Src/Accessible/AccessibleAbstractTableView.h](src/gui/Src/Accessible/AccessibleAbstractTableView.h)
- [src/gui/Src/Accessible/AccessibleAbstractTableViewCell.cpp](src/gui/Src/Accessible/AccessibleAbstractTableViewCell.cpp)
- [src/gui/Src/Accessible/AccessibleAbstractTableViewCell.h](src/gui/Src/Accessible/AccessibleAbstractTableViewCell.h)
- [src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.cpp](src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.cpp)
- [src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.h](src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.h)
- [src/gui/Src/Accessible/AccessibleDisassembly.cpp](src/gui/Src/Accessible/AccessibleDisassembly.cpp)
- [src/gui/Src/Accessible/AccessibleHexDump.cpp](src/gui/Src/Accessible/AccessibleHexDump.cpp)
- [src/gui/Src/Accessible/AccessibleRegistersView.cpp](src/gui/Src/Accessible/AccessibleRegistersView.cpp)
- [src/gui/Src/Accessible/AccessibleRegistersView.h](src/gui/Src/Accessible/AccessibleRegistersView.h)
- [src/gui/Src/Accessible/AccessibleStdTable.cpp](src/gui/Src/Accessible/AccessibleStdTable.cpp)
- [src/gui/Src/Accessible/AccessibleStdTable.h](src/gui/Src/Accessible/AccessibleStdTable.h)
- [src/gui/Src/BasicView/AbstractTableView.cpp](src/gui/Src/BasicView/AbstractTableView.cpp)
- [src/gui/Src/BasicView/AbstractTableView.h](src/gui/Src/BasicView/AbstractTableView.h)

</details>



The x64dbg GUI provides comprehensive accessibility support through a custom hierarchy of `QAccessibleInterface` implementations. Because x64dbg utilizes custom-painted widgets for its most data-intensive views (Disassembly, Hex Dump, Registers), standard Qt accessibility is insufficient. The accessibility subsystem bridges these custom widgets to the Microsoft Active Accessibility (MSAA), IAccessible2, and Windows UI Automation (UIA) frameworks used by screen readers like NVDA and JAWS, as well as AT-SPI2 on Linux and AXUIElement on macOS [src/cross/tests/accessibility/README.md:1-6]().

## Accessibility Architecture

The accessibility system is centered around a factory pattern that intercepts Qt's accessibility requests and provides specialized interface objects for x64dbg's custom widgets [src/gui/Src/Accessible/Accessible.cpp:10-36]().

### The Interface Factory
The `accessibleInterfaceFactory` function in [src/gui/Src/Accessible/Accessible.cpp:10-36]() is the entry point. It maps Qt class names to their corresponding `Accessible*` wrapper classes by performing a `dynamic_cast` on the target object.

| Widget Class | Accessibility Wrapper | Purpose |
| :--- | :--- | :--- |
| `Disassembly` | `AccessibleDisassembly` | Exposes code instructions, addresses, and comments [src/gui/Src/Accessible/Accessible.cpp:15-18]() |
| `HexDump` | `AccessibleHexDump` | Provides byte-level access to memory views [src/gui/Src/Accessible/Accessible.cpp:19-22]() |
| `AbstractStdTable` | `AccessibleStdTable` | Base for standard tables (Breakpoints, Symbols, etc.) [src/gui/Src/Accessible/Accessible.cpp:23-26]() |
| `RegistersView` | `AccessibleRegistersView` | Exposes CPU register names, values, and flags [src/gui/Src/Accessible/Accessible.cpp:27-30]() |
| `TraceBrowser` | `AccessibleTraceBrowser` | Handles historical execution data [src/gui/Src/Accessible/Accessible.cpp:31-34]() |

### Registration and Lifecycle
Accessibility interfaces are registered with the Qt framework during application initialization. Interfaces are created on-demand and cached or deleted by the `QAccessible` manager. For instance, `AccessibleAbstractTableView` cleans up virtual children during destruction to handle Qt 6.11+ synchronous object destruction queries [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp:18-28]().

Sources: [src/gui/Src/Accessible/Accessible.cpp:10-36](), [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp:18-28]()

## Accessible Class Hierarchy

### Table-Based Views
Most views in x64dbg derive from `AbstractTableView` [src/gui/Src/BasicView/AbstractTableView.h:29](). To support screen readers, a parallel hierarchy exists to represent the table, its rows, and individual cells.

1. **`AccessibleAbstractTableView`**: Implements `QAccessibleTableInterface` [src/gui/Src/Accessible/AccessibleAbstractTableView.h:16-17](). It manages a grid of `cellInterfaces`, `columnTitleInterfaces`, and `rowTitleInterfaces` [src/gui/Src/Accessible/AccessibleAbstractTableView.h:18-21]().
2. **`AccessibleAbstractTableViewCell`**: Represents a single data cell. It provides the text content and state (selected/focused) [src/gui/Src/Accessible/AccessibleAbstractTableViewCell.cpp:34-55](), [src/gui/Src/Accessible/AccessibleAbstractTableViewCell.cpp:99-123]().
3. **`AccessibleAbstractTableViewCellTitle`**: Specifically handles structural headers (Column, Row, Corner), providing column names via `getColTitle` [src/gui/Src/Accessible/AccessibleAbstractTableViewCellTitle.cpp:27-28]().

#### Data Flow: Table to Screen Reader
The following diagram illustrates how a request for cell data flows from the OS accessibility layer to the underlying x64dbg data structures, bridging natural language requests to code entities.

Title: Table Accessibility Data Flow
```mermaid
graph TD
    "ScreenReaderQuery" --> QAI["QAccessibleInterface"]
    subgraph "Code_Entity_Space"
    QAI --> AATV["AccessibleAbstractTableView"]
    AATV -->|"logicalColumn(physicalColumn)"| VC["m_visibleColumns"]
    AATV -->|"getCellContent(row, col)"| AATV_GETCELLCONTENT["AccessibleAbstractTableView::getCellContent"]
    AATV_GETCELLCONTENT --> AT["AbstractTableView"]
    AT -->|"prepareData()"| AT_PREPAREDATA["AbstractTableView::prepareData"]
    end
    AT_PREPAREDATA --> "ReturnString"
```
Sources: [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp:132-145](), [src/gui/Src/Accessible/AccessibleAbstractTableView.h:75-76](), [src/gui/Src/Accessible/AccessibleAbstractTableViewCell.cpp:36-51]()

### Registers View Implementation
`RegistersView` is unique because it is not a standard grid. It uses `AccessibleRegistersView` and `AccessibleRegistersViewItem` to expose registers as a list of items [src/gui/Src/Accessible/AccessibleRegistersView.h:10-52]().

*   **`AccessibleRegistersViewItem::text`**: Returns a formatted string containing the register name, its current value from `mRegDumpStruct`, and any associated label [src/gui/Src/Accessible/AccessibleRegistersView.cpp:33-56]().
*   **Color Feedback**: The accessibility interface exposes `foregroundColor`. If a register is in `mRegisterUpdates`, it returns `ConfigColor("RegistersModifiedColor")` [src/gui/Src/Accessible/AccessibleRegistersView.cpp:58-65]().

Title: Register Accessibility Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
    NAME["RegisterNameRAX"]
    VAL["RegisterValue0x1"]
    MOD["RegisterStateModified"]
    end
    
    subgraph "Code_Entity_Space"
    ARVI["AccessibleRegistersViewItem"]
    RV["RegistersView"]
    RMAP["RegistersView::mRegisterMapping"]
    RDUMP["RegistersView::mRegDumpStruct"]
    RMOD["RegistersView::mRegisterUpdates"]
    
    ARVI -->|"calls"| RMAP
    ARVI -->|"calls"| RDUMP
    ARVI -->|"checks"| RMOD
    end
    
    RMAP -.-> NAME
    RDUMP -.-> VAL
    RMOD -.-> MOD
```
Sources: [src/gui/Src/Accessible/AccessibleRegistersView.cpp:33-65](), [src/gui/Src/Accessible/AccessibleRegistersView.h:10-31]()

## Implementation Details

### Coordinate Translation
Since x64dbg views are custom-painted, the accessibility layer must manually calculate the bounding rectangles (`QRect`) for virtual elements.

*   **Row/Column Geometry**: `AccessibleAbstractTableView::elementRect()` determines coordinates based on view dimensions [src/gui/Src/Accessible/AccessibleAbstractTableViewCell.cpp:143-147]().
*   **Register Placement**: `AccessibleRegistersViewItem::rect()` uses `mRegisterPlaces`, `mRowHeight`, and `mCharWidth` to map register IDs to physical screen coordinates [src/gui/Src/Accessible/AccessibleRegistersView.cpp:146-177](). It handles special sizing for registers that occupy a whole line, such as `MM0`-`MM7` or `XMM` registers [src/gui/Src/Accessible/AccessibleRegistersView.cpp:18-25]().

### Model Synchronization
The `ensureModelUpToDate` function in `AccessibleAbstractTableView` ensures that the accessibility tree reflects the current state of the view, triggering `prepareData()` if the model is stale [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp:114-125](). The view also tracks a `modelRevision` to invalidate stale virtual children [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp:104-112]().

### Specialized Table Content
*   **`AccessibleStdTable`**: Overrides `getCellContent` to call the underlying `AccessibleStdTable::getCellContent` (via [src/gui/Src/Accessible/Accessible.cpp:23-26]()).
*   **`AccessibleHexDump`**: Converts rich text tokens from memory views into simplified plain text for screen reader consumption [src/gui/Src/Accessible/Accessible.cpp:19-22]().

Sources: [src/gui/Src/Accessible/AccessibleAbstractTableView.cpp:104-125](), [src/gui/Src/Accessible/AccessibleAbstractTableViewCell.cpp:143-147](), [src/gui/Src/Accessible/AccessibleRegistersView.cpp:18-177]()

## Testing with Screen Readers

Testing accessibility is automated using Python scripts that leverage native accessibility APIs through the `xa11y` library (UI Automation on Windows, AXUIElement on macOS, and AT-SPI2 on Linux) [src/cross/tests/accessibility/README.md:1-6]().

### Cross-Platform Testing (`src/cross/tests/accessibility`)
The tests in `src/cross/tests/accessibility` exercise the cross-platform `minidump` application's accessibility interfaces, which share logic with the main x64dbg GUI [src/cross/tests/accessibility/README.md:1-25]().

*   **`minidump_accessibility.py`**: A discovery-first end-to-end test that activates every tab (Memory Map, Dump, Disassembly, Threads) and verifies the accessibility tree [src/cross/tests/accessibility/minidump_accessibility.py:46-148]().
*   **`ControlSpec`**: Defines expected names, child counts, and exercises scrolling/selection to ensure the `AccessibleAbstractTableView` handles model resets correctly [src/cross/tests/accessibility/minidump_accessibility.py:29-38]().

Sources: [src/cross/tests/accessibility/minidump_accessibility.py:29-148](), [src/cross/tests/accessibility/README.md:1-35]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridge/bridgemain.cpp](src/bridge/bridgemain.cpp)
- [src/bridge/bridgemain.h](src/bridge/bridgemain.h)
- [src/dbg/_exports.cpp](src/dbg/_exports.cpp)
- [src/dbg/_global.cpp](src/dbg/_global.cpp)
- [src/dbg/_global.h](src/dbg/_global.h)
- [src/dbg/commands/cmd-analysis.cpp](src/dbg/commands/cmd-analysis.cpp)
- [src/dbg/commands/cmd-analysis.h](src/dbg/commands/cmd-analysis.h)
- [src/dbg/commands/cmd-debug-control.cpp](src/dbg/commands/cmd-debug-control.cpp)
- [src/dbg/commands/cmd-gui.cpp](src/dbg/commands/cmd-gui.cpp)
- [src/dbg/commands/cmd-gui.h](src/dbg/commands/cmd-gui.h)
- [src/dbg/commands/cmd-tracing.cpp](src/dbg/commands/cmd-tracing.cpp)
- [src/dbg/commands/cmd-undocumented.cpp](src/dbg/commands/cmd-undocumented.cpp)
- [src/dbg/commands/cmd-undocumented.h](src/dbg/commands/cmd-undocumented.h)
- [src/dbg/commands/cmd-user-database.h](src/dbg/commands/cmd-user-database.h)
- [src/dbg/debugger.cpp](src/dbg/debugger.cpp)
- [src/dbg/debugger.h](src/dbg/debugger.h)
- [src/dbg/disasm_fast.cpp](src/dbg/disasm_fast.cpp)
- [src/dbg/disasm_fast.h](src/dbg/disasm_fast.h)
- [src/dbg/module.cpp](src/dbg/module.cpp)
- [src/dbg/module.h](src/dbg/module.h)
- [src/dbg/msdia/dia2.h](src/dbg/msdia/dia2.h)
- [src/dbg/pdbdiafile.cpp](src/dbg/pdbdiafile.cpp)
- [src/dbg/pdbdiafile.h](src/dbg/pdbdiafile.h)
- [src/dbg/pdbdiatypes.h](src/dbg/pdbdiatypes.h)
- [src/dbg/symbolinfo.cpp](src/dbg/symbolinfo.cpp)
- [src/dbg/symbolinfo.h](src/dbg/symbolinfo.h)
- [src/dbg/symbolsourcebase.cpp](src/dbg/symbolsourcebase.cpp)
- [src/dbg/symbolsourcebase.h](src/dbg/symbolsourcebase.h)
- [src/dbg/symbolsourcedia.cpp](src/dbg/symbolsourcedia.cpp)
- [src/dbg/symbolsourcedia.h](src/dbg/symbolsourcedia.h)
- [src/dbg/x64dbg.cpp](src/dbg/x64dbg.cpp)
- [src/gui/Src/Bridge/Bridge.cpp](src/gui/Src/Bridge/Bridge.cpp)
- [src/gui/Src/Bridge/Bridge.h](src/gui/Src/Bridge/Bridge.h)
- [src/gui/Src/Bridge/BridgeResult.cpp](src/gui/Src/Bridge/BridgeResult.cpp)
- [src/gui/Src/Gui/MainWindow.cpp](src/gui/Src/Gui/MainWindow.cpp)
- [src/gui/Src/Gui/MainWindow.h](src/gui/Src/Gui/MainWindow.h)
- [src/gui/Src/Gui/MainWindow.ui](src/gui/Src/Gui/MainWindow.ui)
- [src/gui/resource.qrc](src/gui/resource.qrc)
- [src/zydis_wrapper/zydis_wrapper.cpp](src/zydis_wrapper/zydis_wrapper.cpp)
- [src/zydis_wrapper/zydis_wrapper.h](src/zydis_wrapper/zydis_wrapper.h)

</details>



This page provides a comprehensive technical glossary of codebase-specific terms, abbreviations, data structures, and domain concepts used throughout x64dbg. It serves as a definitive reference bridging architectural concepts to their actual implementations in C++ and Qt across the `src/dbg`, `src/bridge`, and `src/gui` layers.

---

## Core Debugger Types

### duint / dsint
The fundamental unsigned and signed integer types used across the codebase for memory addresses, register values, and sizes. These types automatically adapt to the target architecture's pointer size.
*   **Implementation**: `unsigned long long` / `signed long long` on x64; `unsigned long` / `signed long` on x86.
*   **Sources**: [src/bridge/bridgemain.h:22-28]()

### DBGSTATE
An enumeration representing the high-level operational state of the debugging engine (`initialized`, `paused`, `running`, `stopped`).
*   **Sources**: [src/bridge/bridgemain.h:208-214]()

### String / WString
Type aliases representing UTF-8 (`std::string`) and UTF-16 (`std::wstring`) strings used extensively within the debugger engine and bridge communication.
*   **Sources**: [src/dbg/_global.h:10-11]()

### CookieQuery
A structure used to manage debugger "cookies" and validation states for anti-debugging or initialization checks.
*   **Sources**: [src/dbg/debugger.cpp:78]()

Sources: [src/bridge/bridgemain.h:22-28](), [src/bridge/bridgemain.h:208-214](), [src/dbg/_global.h:10-11](), [src/dbg/debugger.cpp:78]()

---

## Memory and Modules

### MEMMAP / MEMPAGE
Data structures representing the virtual memory layout of the debugged process. `MEMMAP` contains a collection of `MEMPAGE` structs, each detailing attributes such as base address, region size, protection rights, and allocation type.
*   **Data Flow**: The DBG engine queries the OS memory map, stores the pages, and serializes them through `_dbg_memmap` for consumption by the GUI and background threads.
*   **Key Functions**: `_dbg_memmap` [src/dbg/_exports.cpp:62-83](), `memMapThread` [src/dbg/debugger.cpp:201-220](), `MemUpdateMapAsync` [src/dbg/debugger.cpp:213]().
*   **Sources**: [src/dbg/_exports.cpp:62-83](), [src/dbg/debugger.cpp:201-220]()

### MODINFO
A structure holding metadata for a loaded PE module, including its base address, image size, entry point, export directory, and import tables.
*   **Storage**: Tracked in the global `modinfo` map.
*   **Sources**: [src/dbg/module.cpp:19-20]()

### RVA (Relative Virtual Address)
An address expressed as an offset relative to the base address of a module.
*   **Logic**: Computed as `VirtualAddress - ModuleBase`.
*   **Key Functions**: `ModRvaToOffset` [src/dbg/module.cpp:120-156](), `ModOffsetToRva` [src/dbg/module.cpp:158-179]().
*   **Sources**: [src/dbg/module.cpp:120-179]()

### VA (Virtual Address)
An absolute memory address within the virtual address space of the target process.

Sources: [src/dbg/_exports.cpp:62-83](), [src/dbg/debugger.cpp:201-220](), [src/dbg/module.cpp:19-20](), [src/dbg/module.cpp:120-179]()

---

## Breakpoint System

### BPXTYPE
An enumeration categorizing breakpoints by their technical implementation layer:
*   `bp_none`: No breakpoint.
*   `bp_normal`: Software `INT3` (0xCC) breakpoint.
*   `bp_hardware`: CPU debug register-based breakpoint (`DR0`-`DR3`).
*   `bp_memory`: Page-level memory protection breakpoint (`VirtualProtect`).
*   **Sources**: [src/bridge/bridgemain.h:246-252]()

### ExceptionFilter
A structure configuring how specific exception codes are intercepted, logged, or dispatched to the debuggee.
*   **Sources**: [src/dbg/debugger.cpp:64]()

Sources: [src/bridge/bridgemain.h:246-252](), [src/dbg/debugger.cpp:64]()

---

## Execution Control and Tracing

### Debug Loop
The core execution thread (`hDebugLoopThread`) in the DBG engine responsible for waiting on and dispatching OS-level debugging events via TitanEngine.
*   **Sources**: [src/dbg/debugger.cpp:112]()

### TraceState
A class/structure that tracks conditional tracing parameters, step counters, evaluation expressions, and log files during automated stepping operations.
*   **Sources**: [src/dbg/debugger.cpp:46](), [src/dbg/debugger.cpp:137-161]()

### Step Party
A subsystem managing specialized stepping directives (e.g., stepping until user code is reached), utilizing custom step callbacks like `gStepIntoPartyCallback`.
*   **Sources**: [src/dbg/debugger.cpp:112-113](), [src/dbg/debugger.cpp:174-177]()

Sources: [src/dbg/debugger.cpp:46](), [src/dbg/debugger.cpp:112-113](), [src/dbg/debugger.cpp:137-161](), [src/dbg/debugger.cpp:174-177]()

---

## GUI Components and Messaging

### Bridge
The thread-safe communication middleware linking the DBG engine and the Qt GUI via asynchronous message passing (`GUIMSG`) and invocation slots.
*   **Initialization**: `BridgeInit` [src/bridge/bridgemain.cpp:167-184]()
*   **Sources**: [src/bridge/bridgemain.cpp:167-184]()

### MainWindow
The primary Qt container window hosting docking areas, tab widgets, and subordinate views.
*   **Sources**: [src/gui/Src/Gui/MainWindow.cpp:62-66]()

### Time Wasted Counter
A background monitoring thread tracking cumulative active debugging duration.
*   **Sources**: [src/dbg/debugger.cpp:232-248]()

Sources: [src/bridge/bridgemain.cpp:167-184](), [src/gui/Src/Gui/MainWindow.cpp:62-66](), [src/dbg/debugger.cpp:232-248]()

---

## System Integration Diagrams

### Command Execution Flow
This diagram illustrates the bridge between natural language user input in the GUI and the execution of command handlers in the DBG engine.

Title: "Command Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Types 'bp 0x401000'"]
    end

    subgraph "CodeEntitySpace"
        CommandLineEdit["CommandLineEdit (src/gui/Src/Gui/MainWindow.cpp)"]
        DbgCmdExecDirect["DbgCmdExecDirect (src/dbg/x64dbg.cpp)"]
        registercommands["registercommands (src/dbg/x64dbg.cpp)"]
        cbDebugSetBPX["cbDebugSetBPX (src/dbg/commands/cmd-debug-control.cpp)"]
        TitanEngine["TitanEngine (TitanEngine.dll)"]

        CommandLineEdit -->|text| DbgCmdExecDirect
        DbgCmdExecDirect -->|string| registercommands
        registercommands -->|dispatch| cbDebugSetBPX
        cbDebugSetBPX -->|APICall| TitanEngine
    end

    User --> CommandLineEdit
```
Sources: [src/dbg/x64dbg.cpp:105-182](), [src/dbg/debugger.cpp:11-16](), [src/gui/Src/Gui/MainWindow.cpp:23]()

### Disassembly Pipeline
This diagram traces the flow from raw memory bytes to structured tokenized views in the disassembly window.

Title: "Disassembly Pipeline"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        InstructionText["mov eax, 1"]
    end

    subgraph "CodeEntitySpace"
        MemRead["_dbg_memread (src/dbg/_exports.cpp)"]
        Zydis["Zydis (src/dbg/_exports.cpp)"]
        QZydis["QZydis (src/gui/Src/Bridge/Bridge.cpp)"]
        CPUDisassembly["CPUDisassembly (src/gui/Src/Gui/MainWindow.h)"]

        MemRead -->|RawBytes| Zydis
        Zydis -->|instruction_t| QZydis
        QZydis -->|Tokens| CPUDisassembly
    end

    CPUDisassembly --> InstructionText
```
Sources: [src/gui/Src/Gui/MainWindow.h:162](), [src/dbg/_exports.cpp:52-55](), [src/dbg/_exports.cpp:100-126](), [src/gui/Src/Bridge/Bridge.cpp:208-209]()

### Trace Recording and Playback
This diagram illustrates the process of recording execution traces and their subsequent display in the Trace Browser.

Title: "Trace Recording and Playback"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Starts/Stops Trace Recording"]
        TraceData["Recorded Execution Data"]
        TraceView["Trace Browser Display"]
    end

    subgraph "CodeEntitySpace"
        toggleTraceRecording["TraceBrowser::toggleTraceRecording (src/gui/Src/Tracer/TraceBrowser.cpp)"]
        DbgCmdExecDirect["DbgCmdExecDirect (src/dbg/x64dbg.cpp)"]
        StartTraceRecording["StartTraceRecording (src/dbg/commands/cmd-tracing.cpp)"]
        StopTraceRecording["StopTraceRecording (src/dbg/commands/cmd-tracing.cpp)"]
        TraceState["TraceState (src/dbg/debugger.cpp)"]
        TraceFileReader["TraceFileReader (src/gui/Src/Tracer/TraceFileReader.cpp)"]
        TraceBrowser["TraceBrowser (src/gui/Src/Tracer/TraceBrowser.cpp)"]
        updateTraceBrowser["Bridge::updateTraceBrowser (src/gui/Src/Bridge/Bridge.cpp)"]

        User -- "Start/Stop" --> toggleTraceRecording
        toggleTraceRecording -- "StartTraceRecording/StopTraceRecording" --> DbgCmdExecDirect
        DbgCmdExecDirect -- "Command" --> StartTraceRecording
        DbgCmdExecDirect -- "Command" --> StopTraceRecording
        StartTraceRecording --> TraceState
        StopTraceRecording --> TraceState
        TraceState -- "Records" --> TraceFileReader
        TraceFileReader -- "Reads" --> TraceBrowser
        TraceBrowser -- "Updates" --> updateTraceBrowser
        updateTraceBrowser -- "Signal" --> TraceView
    end

    TraceData --> TraceFileReader
    TraceView --> User
```
Sources: [src/gui/Src/Tracer/TraceBrowser.cpp:74-104](), [src/dbg/x64dbg.cpp:97](), [src/dbg/debugger.cpp:46](), [src/dbg/debugger.cpp:137-161](), [src/gui/Src/Tracer/TraceFileReader.cpp](), [src/gui/Src/Tracer/TraceBrowser.cpp:16](), [src/gui/Src/Bridge/Bridge.cpp:181]()

---

## Miscellaneous Definitions and Buffer Limits

| Term / Constant | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CIP** | Current Instruction Pointer (`EIP`/`RIP`), denoting the address of the next instruction to execute. | [src/dbg/_exports.cpp:43]() |
| **Mnemonic Brief** | A short contextual description of an assembly instruction's purpose. | [src/gui/Src/Tracer/TraceBrowser.cpp:45]() |
| **Token** | A parsed semantic component of an instruction (e.g., register, immediate value, mnemonic). | [src/gui/Src/Tracer/TraceBrowser.cpp:156]() |
| **INIT_STRUCT** | Parameter structure used when spawning or attaching to a debuggee process. | [src/dbg/debugger.h:35-46]() |
| **MAX_LABEL_SIZE** | Maximum length for user-defined label strings (256). | [src/bridge/bridgemain.h:186]() |
| **MAX_COMMENT_SIZE** | Maximum length for disassembly/dump comments (512). | [src/bridge/bridgemain.h:187]() |
| **MAX_MODULE_SIZE** | Maximum length for module identifiers (256). | [src/bridge/bridgemain.h:188]() |
| **MAX_BREAKPOINT_SIZE** | Maximum length for breakpoint strings (256). | [src/bridge/bridgemain.h:190]() |
| **MAX_CONDITIONAL_EXPR_SIZE** | Maximum length for conditional breakpoint expressions (256). | [src/bridge/bridgemain.h:191]() |
| **MAX_CONDITIONAL_TEXT_SIZE** | Maximum length for conditional log/command text payloads (256). | [src/bridge/bridgemain.h:192]() |
| **MAX_SCRIPT_LINE_SIZE** | Maximum length for an individual script command line (2048). | [src/bridge/bridgemain.h:193]() |
| **MAX_THREAD_NAME_SIZE** | Maximum length for thread display names (256). | [src/bridge/bridgemain.h:194]() |
| **MAX_WATCH_NAME_SIZE** | Maximum length for watch expression names (256). | [src/bridge/bridgemain.h:195]() |
| **MAX_STRING_SIZE** | General-purpose string buffer limit (512). | [src/bridge/bridgemain.h:196]() |
| **MAX_ERROR_SIZE** | Maximum length for engine error message buffers (512). | [src/bridge/bridgemain.h:197]() |
| **RIGHTS_STRING_SIZE** | Buffer size for memory protection strings (e.g., `"ERWCG"`). | [src/bridge/bridgemain.h:198]() |
| **MAX_SECTION_SIZE** | Maximum length for PE section header names (10). | [src/bridge/bridgemain.h:199]() |
| **MAX_COMMAND_LINE_SIZE** | Maximum length for debuggee command line arguments (256). | [src/bridge/bridgemain.h:200]() |
| **MAX_MNEMONIC_SIZE** | Maximum buffer size for instruction mnemonics (64). | [src/bridge/bridgemain.h:201]() |

Sources: [src/dbg/_exports.cpp:43](), [src/gui/Src/Tracer/TraceBrowser.cpp:45](), [src/gui/Src/Tracer/TraceBrowser.cpp:156](), [src/dbg/debugger.h:35-46](), [src/bridge/bridgemain.h:186-201]()