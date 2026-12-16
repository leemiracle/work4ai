<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/x64dbg · page 1 x64dbg Overview · fetched 2026-11-16 -->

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

