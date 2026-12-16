# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [UE4SS/include/UE4SSProgram.hpp](UE4SS/include/UE4SSProgram.hpp)
- [UE4SS/src/UE4SSProgram.cpp](UE4SS/src/UE4SSProgram.cpp)
- [UE4SS/xmake.lua](UE4SS/xmake.lua)
- [deps/first/patternsleuth_bind/Cargo.lock](deps/first/patternsleuth_bind/Cargo.lock)
- [deps/first/patternsleuth_bind/Cargo.toml](deps/first/patternsleuth_bind/Cargo.toml)
- [deps/first/patternsleuth_bind/src/lib.rs](deps/first/patternsleuth_bind/src/lib.rs)
- [deps/first/patternsleuth_bind/xmake.lua](deps/first/patternsleuth_bind/xmake.lua)
- [deps/first/xmake.lua](deps/first/xmake.lua)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/cpp-api.md](docs/cpp-api.md)
- [docs/cpp-api/cpp-examples.md](docs/cpp-api/cpp-examples.md)
- [docs/guides/creating-a-c++-mod.md](docs/guides/creating-a-c++-mod.md)
- [docs/guides/creating-a-lua-mod.md](docs/guides/creating-a-lua-mod.md)
- [docs/guides/creating-gui-tabs-with-c++-mod.md](docs/guides/creating-gui-tabs-with-c++-mod.md)
- [docs/guides/installing-a-c++-mod.md](docs/guides/installing-a-c++-mod.md)
- [docs/lua-api.md](docs/lua-api.md)
- [docs/lua-api/global-functions/print.md](docs/lua-api/global-functions/print.md)
- [tools/xmakescripts/modules/cargo/cargo_helpers.lua](tools/xmakescripts/modules/cargo/cargo_helpers.lua)
- [tools/xmakescripts/rules/rust_rules.lua](tools/xmakescripts/rules/rust_rules.lua)
- [xmake.lua](xmake.lua)

</details>



## Purpose and Scope

This document provides a high-level technical introduction to UE4SS (Unreal Engine 4/5 Scripting System), its architecture, and core capabilities. It explains what UE4SS is, how it hooks and integrates with Unreal Engine games at runtime, and the major subsystems that comprise the modding framework.

For detailed installation instructions, see Section 2. For information on creating mods, see the Modding Framework (Sections 5.1, 5.2, 5.3). For build instructions, see Section 8.

Sources: [README.md:1-17]()

## What is UE4SS?

UE4SS is a comprehensive scripting, modding, and debugging platform for Unreal Engine 4 and 5 games (versions 4.7 through 5.8) [README.md:3-18](). It provides multiple runtime mechanisms to inspect, interact with, and modify Unreal Engine titles without requiring game source code [README.md:3-16]():

| Capability | Description | Code / Component Reference |
|------------|-------------|----------------------------|
| **Lua Scripting API** | Write modular Lua mods leveraging the live UE object reflection system | `RC::LuaMod`, [docs/lua-api.md:1-10]() |
| **C++ Modding API** | Create native C++ plugins (`.dll`) implementing custom logic and hooks | `RC::CppUserModBase`, [docs/guides/creating-a-c++-mod.md:54-77]() |
| **Blueprint Mod Loading** | Automatically spawn and initialize Blueprint mod actors at runtime | `BPModLoaderMod`, [README.md:8-8]() |
| **Live Property Viewer and Editor** | Real-time search, inspection, editing, and watching of UObject properties | `RC::GUI::DebuggingGUI`, [UE4SS/include/UE4SSProgram.hpp:130-130]() |
| **SDK & Header Generation** | Generate UHT-compatible C++ headers, offsets, and `.usmap` mapping files | `RC::SDKGenerator`, [UE4SS/src/UE4SSProgram.cpp:35-36]() |
| **Console Enabler** | Unlock the built-in Unreal Engine console and execution hooks | `RC::Unreal::UnrealInitializer`, [README.md:13-13]() |
| **Pattern Scanning** | Locate engine functions and globals across arbitrary game builds using AOBs | `patternsleuth_bind`, [deps/first/patternsleuth_bind/src/lib.rs:122-131]() |

Sources: [README.md:1-17](), [UE4SS/src/UE4SSProgram.cpp:35-36](), [UE4SS/include/UE4SSProgram.hpp:130-130]()

## System Architecture & Code Entity Mapping

UE4SS operates via DLL injection (proxy DLL mechanism) into the target Unreal Engine game process. The architecture maps natural language system concepts directly to their underlying C++ classes and namespaces within the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        GameProcess["Game Process"]
        ProxyLayer["Proxy DLL Injection"]
        CoreOrchestrator["Main Orchestrator"]
        ConfigSys["Configuration System"]
        PatternScanner["Pattern Scanner"]
        UnrealSubsys["Unreal Engine Integration"]
        ModSubsys["Mod Management"]
        DebuggingGUI["Developer GUI & LiveView"]
    end

    subgraph "CodeEntitySpace"
        GameExe["Game.exe"]
        DwmapiDLL["dwmapi.dll / RC::UE4SSProgram"]
        UE4SSProgramClass["RC::UE4SSProgram"]
        SettingsManagerClass["RC::SettingsManager"]
        PatternsleuthBind["patternsleuth_bind::ps_scan_internal"]
        UnrealInitializerNamespace["RC::Unreal::UnrealInitializer"]
        ModBase["RC::CppUserModBase / RC::LuaMod"]
        DebuggingGUIClass["RC::GUI::DebuggingGUI"]
    end

    GameProcess --> GameExe
    ProxyLayer --> DwmapiDLL
    CoreOrchestrator --> UE4SSProgramClass
    ConfigSys --> SettingsManagerClass
    PatternScanner --> PatternsleuthBind
    UnrealSubsys --> UnrealInitializerNamespace
    ModSubsys --> ModBase
    DebuggingGUI --> DebuggingGUIClass
```
Sources: [UE4SS/src/UE4SSProgram.cpp:1-444](), [UE4SS/include/UE4SSProgram.hpp:85-131](), [deps/first/patternsleuth_bind/src/lib.rs:122-131]()

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "GameProcess"
        GameExe["Game.exe"]
        Proxy["dwmapi.dll"]
    end
    
    subgraph "RC::UE4SSProgram"
        Program["UE4SSProgram<br/>(MProgram subclass)"]
        Settings["SettingsManager<br/>settings_manager"]
        EventLoop["m_event_loop<br/>(std::jthread)"]
        RenderThread["m_render_thread<br/>(std::jthread)"]
    end
    
    subgraph "RC::Unreal"
        Scanner["patternsleuth_bind<br/>ps_scan_internal()"]
        Initializer["UnrealInitializer<br/>SetupUnrealModules()"]
        UObjects["UObject System & Hooks"]
    end
    
    subgraph "RC::Mod"
        LuaMod["LuaMod instances"]
        CppMod["CppUserModBase instances"]
        BPMod["BPModLoaderMod"]
    end
    
    subgraph "RC::GUI"
        GUI["DebuggingGUI<br/>m_debugging_gui"]
        LiveView["LiveView Inspector"]
    end
    
    GameExe --> Proxy
    Proxy --> Program
    Program --> Settings
    Program --> EventLoop
    Program --> RenderThread
    Program --> Scanner
    Scanner --> Initializer
    Initializer --> UObjects
    Program --> LuaMod
    Program --> CppMod
    Program --> BPMod
    Program --> GUI
    GUI --> LiveView
```
Sources: [UE4SS/src/UE4SSProgram.cpp:103-444](), [UE4SS/include/UE4SSProgram.hpp:85-131](), [deps/first/patternsleuth_bind/src/lib.rs:122-131]()

## Initialization Flow and Lifecycle

The initialization sequence transitions from the proxy DLL entry point into the asynchronous initialization loop managed by `RC::UE4SSProgram`.

```mermaid
sequenceDiagram
    participant Game as Game.exe
    participant Proxy as dwmapi.dll
    participant Program as "RC::UE4SSProgram"
    participant Scanner as "patternsleuth_bind"
    participant Mods as Mod Subsystem
    
    Game->>Proxy: LoadLibrary("dwmapi.dll")
    Proxy->>Program: UE4SSProgram() Constructor
    Program->>Program: setup_paths()
    Program->>Program: settings_manager.deserialize()
    Program->>Program: setup_mods()
    Program->>Mods: install_cpp_mods() / start_cpp_mods()
    
    Note over Game,Program: Spawns async init() thread
    
    Program->>Program: init()
    Program->>Program: setup_unreal()
    Program->>Scanner: ps_scan_internal()
    Scanner-->>Program: Resolved Engine Addresses (GUObjectArray, etc.)
    Program->>Program: Hook Engine Functions (ProcessEvent, EngineTick)
    Program->>Mods: fire_unreal_init_for_cpp_mods()
    Program->>Mods: install_lua_mods() / start_lua_mods()
    Program->>Program: Start m_event_loop & m_render_thread
```
Sources: [UE4SS/src/UE4SSProgram.cpp:182-444](), [deps/first/patternsleuth_bind/src/lib.rs:122-131]()

### Core Orchestrator (`UE4SSProgram`)

The `UE4SSProgram` class (inheriting from `MProgram`) acts as the central coordinator [UE4SS/include/UE4SSProgram.hpp:85-85](). It manages:
- **Path Resolution**: Sets up module directories, mod paths, and log outputs via `setup_paths()` [UE4SS/src/UE4SSProgram.cpp:446-499]()
- **Configuration**: Loads and applies properties via `SettingsManager` [UE4SS/src/UE4SSProgram.cpp:182-378]()
- **Event Queue**: Handles asynchronous and game-thread event dispatching via `m_queued_events` and `m_event_loop` [UE4SS/include/UE4SSProgram.hpp:107-140]()
- **GUI & Rendering**: Manages ImGui contexts, rendering threads (`m_render_thread`), and debugging windows (`m_debugging_gui`) [UE4SS/include/UE4SSProgram.hpp:110-131](), [UE4SS/include/UE4SSProgram.hpp:28-42]()

Sources: [UE4SS/include/UE4SSProgram.hpp:85-140](), [UE4SS/src/UE4SSProgram.cpp:182-499]()

## Core Subsystems Summary

- **Configuration System**: Managed by `SettingsManager`, parsing `UE4SS-settings.ini` to control logging, debug behavior, and hook toggles [UE4SS/include/UE4SSProgram.hpp:96-96]()
- **Pattern Scanning**: Relies on `patternsleuth_bind` (Rust FFI wrapper around `patternsleuth`) to execute AOB scans across the game binary image at startup [deps/first/patternsleuth_bind/src/lib.rs:122-131]()
- **Mod Framework**: Coordinates three distinct mod types (`LuaMod`, `CppMod`, and `BPModLoaderMod`) through unified lifecycle hooks (`on_update`, `on_unreal_init`, `on_ui_init`) [UE4SS/include/UE4SSProgram.hpp:18-20](), [docs/guides/creating-a-c++-mod.md:54-77]()
- **Developer Tools**: Provides immediate-mode GUI integration via `ImGui`, LiveView object inspection, and script debugging [UE4SS/include/UE4SSProgram.hpp:130-130](), [docs/guides/creating-gui-tabs-with-c++-mod.md:3-4]()

Sources: [UE4SS/include/UE4SSProgram.hpp:18-130](), [deps/first/patternsleuth_bind/src/lib.rs:122-131](), [docs/guides/creating-a-c++-mod.md:54-77]()

---

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [UE4SS/proxy_generator/main.cpp](UE4SS/proxy_generator/main.cpp)
- [UE4SS/src/LuaType/LuaFName.cpp](UE4SS/src/LuaType/LuaFName.cpp)
- [UE4SS/xmake.lua](UE4SS/xmake.lua)
- [deps/first/patternsleuth_bind/Cargo.lock](deps/first/patternsleuth_bind/Cargo.lock)
- [deps/first/patternsleuth_bind/Cargo.toml](deps/first/patternsleuth_bind/Cargo.toml)
- [deps/first/patternsleuth_bind/xmake.lua](deps/first/patternsleuth_bind/xmake.lua)
- [deps/first/xmake.lua](deps/first/xmake.lua)
- [docs/installation-guide.md](docs/installation-guide.md)
- [docs/lua-api/classes/unrealversion.md](docs/lua-api/classes/unrealversion.md)
- [docs/lua-api/global-functions/delayedactions.md](docs/lua-api/global-functions/delayedactions.md)
- [docs/lua-api/global-functions/executeasync.md](docs/lua-api/global-functions/executeasync.md)
- [docs/lua-api/global-functions/executeingamethread.md](docs/lua-api/global-functions/executeingamethread.md)
- [docs/lua-api/global-functions/loopasync.md](docs/lua-api/global-functions/loopasync.md)
- [docs/lua-api/table-definitions/egamethreadmethod.md](docs/lua-api/table-definitions/egamethreadmethod.md)
- [docs/upgrade-guide.md](docs/upgrade-guide.md)
- [tools/xmakescripts/modules/cargo/cargo_helpers.lua](tools/xmakescripts/modules/cargo/cargo_helpers.lua)
- [tools/xmakescripts/rules/rust_rules.lua](tools/xmakescripts/rules/rust_rules.lua)
- [xmake.lua](xmake.lua)

</details>



This document provides technical instructions for installing UE4SS into an Unreal Engine game directory, explaining the proxy DLL injection mechanism, command-line path overrides, configuration parsing via `SettingsManager`, and system initialization through `UE4SSProgram`.

## Installation Overview and Directory Concepts

UE4SS relies on a DLL proxy injection mechanism to hook into Unreal Engine titles at runtime. The installation structure separates logical paths during startup initialization:

1. **Root Directory**: The directory containing `UE4SS.dll` [docs/installation-guide.md:7-8]().
2. **Working Directory**: The directory containing `UE4SS-settings.ini`, log outputs (`UE4SS.log`), and the `Mods/` directory. By default, this coincides with the Root Directory [docs/installation-guide.md:9-10]().
3. **Game Executable Directory**: The directory containing the game's primary executable (`Binaries/Win64/`) [docs/installation-guide.md:15-17]().

### Installation Layout (v4.0.0+)
Modern versions of UE4SS use a subfolder layout (`ue4ss/`) inside the game executable directory to maintain separation of mod files from native game binaries [assets/Changelog.md:5]().

```
GameName/
└── Binaries/
    └── Win64/
        ├── GameName-Win64-Shipping.exe
        ├── dwmapi.dll          (Proxy DLL Export Forwarder)
        └── ue4ss/              (Root / Working Directory)
            ├── UE4SS.dll       (Core Orchestrator)
            ├── UE4SS-settings.ini
            ├── UE4SS.log
            └── Mods/           (Mod Scripts & Manifests)
```
Sources: [assets/Changelog.md:5](), [docs/installation-guide.md:27-36](), [README.md:26]()

Title: UE4SS Loading and Path Resolution Sequence
```mermaid
flowchart TB
    Start["Game Launch"] --> LoadProxy["Game loads dwmapi.dll"]
    LoadProxy --> ProxyIntercept["Proxy forwards calls and locates UE4SS.dll"]
    
    subgraph PathResolution ["Path Resolution Order"]
        ProxyIntercept --> CheckCLI{"Check --ue4ss-path"}
        CheckCLI -->|Specified| UseCLI["Load UE4SS.dll from CLI path"]
        CheckCLI -->|Not Specified| CheckOverride{"Check override.txt"}
        CheckOverride -->|Found| UseOverride["Load UE4SS.dll from override path"]
        CheckOverride -->|Not Found| CheckSubfolder{"Check ue4ss/UE4SS.dll"}
        CheckSubfolder -->|Found| UseSubfolder["Load UE4SS.dll from ue4ss/"]
        CheckSubfolder -->|Not Found| UseDefault["Load UE4SS.dll from Win64/ root"]
    end

    UseCLI --> LoadSettings["RC::SettingsManager parses UE4SS-settings.ini"]
    UseOverride --> LoadSettings
    UseSubfolder --> LoadSettings
    UseDefault --> LoadSettings
    
    LoadSettings --> InitProg["RC::UE4SSProgram::Poll() / Initialize"]
```
Sources: [docs/installation-guide.md:60-93](), [README.md:32-38](), [assets/Changelog.md:5]()

---

## Proxy DLL Mechanism and Implementation

The proxy mechanism uses a wrapper DLL (typically named `dwmapi.dll`) placed in the game executable directory. When the target process starts, Windows loads the proxy DLL instead of the genuine system library.

The proxy generator parses exports from the target system DLL or `.exports` file and generates assembly routing stubs (`.asm`), definition files (`.def`), and a `dllmain.cpp` implementation [UE4SS/proxy_generator/main.cpp:133-205]().

### Runtime Export Forwarding
1. `dllmain.cpp` initializes global pointer arrays (`mProcs`) pointing to the original system DLL functions.
2. Exported functions jump directly through `mProcs` to maintain transparent API compatibility with the engine [UE4SS/proxy_generator/main.cpp:189-202]().
3. During `DLL_PROCESS_ATTACH`, the proxy initializes the UE4SS core library by resolving and loading `UE4SS.dll` according to the load priority sequence.

Sources: [UE4SS/proxy_generator/main.cpp:43-205](), [docs/installation-guide.md:25]()

---

## Command-Line Options and Path Overrides

The proxy installation supports command-line arguments and configuration overrides to manage loading behavior without altering package files:

* `--disable-ue4ss`: Bypasses UE4SS initialization entirely during process startup [README.md:36]().
* `--ue4ss-path <path>`: Specifies an absolute or relative path to `UE4SS.dll`, taking highest priority over local folders [README.md:37](), [docs/installation-guide.md:67-75]().

### Load Priority Order
1. `--ue4ss-path` command-line argument (Highest priority) [docs/installation-guide.md:88-92]()
2. `override.txt` file located in the game executable directory [docs/installation-guide.md:88-92]()
3. `<game executable directory>/ue4ss/UE4SS.dll` (v4.0+ default) [docs/installation-guide.md:88-92]()
4. `<game executable directory>/UE4SS.dll` (Legacy root fallback) [docs/installation-guide.md:88-92]()

### Environment Variables
* `UE4SS_MODS_PATHS`: A semicolon-separated list of additional mod directories. Paths are evaluated in reverse order, where the first entry takes highest priority [README.md:43]().

Sources: [README.md:32-44](), [docs/installation-guide.md:57-93]()

---

## Configuration Management: `UE4SS-settings.ini`

Configuration parameters are managed by the `SettingsManager` subsystem, which parses `UE4SS-settings.ini` into structured configuration blocks during startup.

### Key Settings Reference
| Section | Key | Default | Description |
|---------|-----|---------|-------------|
| `[General]` | `UseCache` | `1` | Enables Array of Bytes (AOB) scan result caching to accelerate subsequent game boots [assets/UE4SS-settings.ini:41]() |
| `[General]` | `bUseUObjectArrayCache` | `true` | Caches `GUObjectArray` lookups for performance. Set to `false` if facing initialization crashes [assets/UE4SS-settings.ini:54]() |
| `[General]` | `EnableAutoReloadingLuaMods` | `0` | Automatically reloads Lua scripts in the `Scripts/` folder on modification [assets/UE4SS-settings.ini:37]() |
| `[Debug]` | `ConsoleEnabled` | `1` | Attaches an external Windows console for logging and diagnostics [assets/UE4SS-settings.ini:144]() |
| `[Debug]` | `RenderMode` | `ExternalThread` | Rendering backend for ImGui GUI (`ExternalThread`, `EngineTick`, or `GameViewportClientTick`) [assets/UE4SS-settings.ini:163]() |
| `[EngineVersionOverride]` | `DebugBuild` | `false` | Forces debug symbol resolution pathways for development builds [assets/UE4SS-settings.ini:81]() |

Sources: [assets/UE4SS-settings.ini:1-193](), [UE4SS/src/SettingsManager.cpp:44-95]()

---

## System Initialization Flow and Orchestration

Once `UE4SS.dll` is loaded, execution control transfers to `UE4SSProgram`, which orchestrates subsystem startup, including logging, settings deserialization, pattern scanning, and mod loading.

Title: Subsystem Orchestration and Code Entity Mapping
```mermaid
classDiagram
class UE4SSProgram {
    +get_program() UE4SSProgram*
    +m_mods vector~Mod~
    +start() void
    +poll() void
    +add_mods_directory(fs::path) void
}
class SettingsManager {
    +initialize() void
    +deserialize(RC::Path) void
    +SectionGeneral General
    +SectionDebug Debug
}
class CrashDumper {
    +enable() void
    +set_full_memory_dump(bool) void
}
class Unreal {
    +initialize_ranges() void
    +g_object_array GUObjectArray
}

UE4SSProgram --> SettingsManager : "parses ini via"
UE4SSProgram --> CrashDumper : "registers exception filter in"
UE4SSProgram --> Unreal : "scans signatures via patternsleuth"
```
Sources: [UE4SS/src/UE4SSProgram.cpp:5-120](), [UE4SS/include/UE4SSProgram.hpp:85-163](), [UE4SS/src/SettingsManager.cpp:4-95]()

### Crash Dumper Integration
The initialization routine binds an unhandled exception handler via `CrashDumper` to capture minidumps (`.dmp`) upon fatal game exceptions. Dumps are written directly to the active working directory for diagnostic inspection [UE4SS/src/UE4SSProgram.cpp:113](), [UE4SS/include/UE4SSProgram.hpp:123]().

Sources: [UE4SS/src/UE4SSProgram.cpp:100-130](), [UE4SS/include/SettingsManager.hpp:87-91]()

---

## Quick Start for Mod Developers

1. **Deploy Developer Package**: Extract the `zDEV-UE4SS_v{version}.zip` release archive into the game executable directory (`Binaries/Win64/`) to enable the debug console, GUI renderer, and Lua debugger by default [docs/installation-guide.md:41-43]().
2. **Verify Build Requirements** (If compiling from source): Ensure MSVC toolset `>= 14.43`, Rust toolchain `>= 1.73.0`, and CMake `>= 3.22` are installed [README.md:67-73]().
3. **Hot Reloading**: Press `Ctrl + R` at runtime to trigger a hot reload of active Lua mods [assets/UE4SS-settings.ini:26-32]().
4. **GUI Synchronization**: If ImGui rendering causes visual artifacts or input locking, switch `RenderMode` in `UE4SS-settings.ini` to `EngineTick` to synchronize execution with the game thread [assets/UE4SS-settings.ini:160]().

Sources: [README.md:24-44](), [docs/installation-guide.md:1-128](), [assets/UE4SS-settings.ini:1-193]()

---

# Page: Core System Architecture

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/UE4SSProgram.hpp](UE4SS/include/UE4SSProgram.hpp)
- [UE4SS/src/UE4SSProgram.cpp](UE4SS/src/UE4SSProgram.cpp)
- [deps/first/patternsleuth_bind/src/lib.rs](deps/first/patternsleuth_bind/src/lib.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of the fundamental architecture of the UE4SS runtime system. It details how the main program orchestrates subsystems, manages configuration, handles execution contexts, and interfaces with support libraries. 

Because this is a parent architecture page, detailed technical deep-dives are delegated to specialized child pages. Use the links provided in each subsection to explore specific subsystems.

Sources: [UE4SS/include/UE4SSProgram.hpp:85-169](), [UE4SS/src/UE4SSProgram.cpp:182-378]()

---

## High-Level System Overview

The UE4SS runtime is centered around the `UE4SSProgram` orchestrator class, which manages subsystem initialization, lifecycle hooks, threading boundaries, and configuration state.

```mermaid
graph TB
    subgraph "Core Runtime Architecture"
        Program["UE4SSProgram<br/>Main Orchestrator"]
        Settings["SettingsManager<br/>INI Configuration"]
        CrashDumper["CrashDumper<br/>Exception Handling"]
    end
    
    subgraph "Subsystems & Utilities"
        EventSystem["Event Queue & Threading"]
        SupportLibs["deps/first Libraries<br/>DynamicOutput / Input / Parsers"]
        ProxyDLL["Proxy DLL<br/>dwmapi.dll Injection"]
    end
    
    ProxyDLL -->|loads| Program
    Program --> Settings
    Program --> CrashDumper
    Program --> EventSystem
    Program --> SupportLibs
```

Sources: [UE4SS/include/UE4SSProgram.hpp:85-169](), [UE4SS/src/UE4SSProgram.cpp:182-214]()

---

## 3.1. UE4SSProgram - Main Orchestrator

The `UE4SSProgram` class (inheriting from `MProgram`) acts as the central coordinator for all UE4SS operations [UE4SS/include/UE4SSProgram.hpp:85](). It manages staged initialization—separating early constructor-phase setup (paths, settings deserialization, crash dumper initialization) from deferred runtime setup (Unreal engine discovery, pattern scanning, property initialization)—and provides static global access via `get_program()` [UE4SS/include/UE4SSProgram.hpp:353-356]().

For detailed information on the `UE4SSProgram` lifecycle, initialization phases, and internal coordination, see [UE4SSProgram - Main Orchestrator](#3.1).

Sources: [UE4SS/include/UE4SSProgram.hpp:85-169](), [UE4SS/src/UE4SSProgram.cpp:182-444]()

---

## 3.2. Settings and Configuration System

Configuration is handled by the `SettingsManager` class [UE4SS/include/UE4SSProgram.hpp:96](), which deserializes user preferences and engine overrides from `UE4SS-settings.ini`. It manages structured sections covering general behavior, debugging options, hook toggles, threading parameters, and crash dumping rules.

For details on configuration loading, INI structures, and application rules, see [Settings and Configuration System](#3.2).

Sources: [UE4SS/include/SettingsManager.hpp:21-131](), [UE4SS/src/SettingsManager.cpp:44-193]()

---

## 3.3. Proxy DLL and Injection Mechanism

UE4SS relies on a proxy DLL mechanism (commonly replacing `dwmapi.dll` in the game binary directory) to intercept execution at game startup. This mechanism handles export forwarding and ensures UE4SS code executes inside the game's address space before the engine fully initializes.

For technical details on proxy DLL generation, export forwarding, and injection mechanics, see [Proxy DLL and Injection Mechanism](#3.3).

Sources: [UE4SS/include/UE4SSProgram.hpp:145-157]()

---

## 3.4. Event System and Threading Model

The runtime operates across multiple execution contexts: the main game thread (executing Unreal Engine logic and hook callbacks), an event loop thread (`m_event_loop`) [UE4SS/include/UE4SSProgram.hpp:107](), and an optional render thread (`m_render_thread`) [UE4SS/include/UE4SSProgram.hpp:110]() for ImGui. Thread-safe communication between asynchronous contexts and the main event loop is maintained via a guarded event queue (`m_queued_events`) [UE4SS/include/UE4SSProgram.hpp:140-141]().

For details on thread synchronization, event queues, and execution context bridging, see [Event System and Threading Model](#3.4).

Sources: [UE4SS/include/UE4SSProgram.hpp:107-144](), [UE4SS/src/UE4SSProgram.cpp:2085-2101]()

---

## 3.5. Support Libraries and Utilities

UE4SS incorporates a collection of first-party support libraries located in `deps/first`. These utilities provide foundational services including `DynamicOutput` logging, file I/O operations, input handling (`Input::Handler`) [UE4SS/include/UE4SSProgram.hpp:105](), JSON/INI parsing, performance profiling, and exception crash dumping (`CrashDumper`) [UE4SS/include/UE4SSProgram.hpp:113]().

For complete documentation on logging, input handling, parsing utilities, and crash dumping, see [Support Libraries and Utilities](#3.5).

Sources: [UE4SS/include/UE4SSProgram.hpp:105-115](), [UE4SS/src/UE4SSProgram.cpp:209-255]()

---

# Page: UE4SSProgram - Main Orchestrator

# UE4SSProgram - Main Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/ExceptionHandling.hpp](UE4SS/include/ExceptionHandling.hpp)
- [UE4SS/include/GUI/Profilers.hpp](UE4SS/include/GUI/Profilers.hpp)
- [UE4SS/include/UE4SSProgram.hpp](UE4SS/include/UE4SSProgram.hpp)
- [UE4SS/include/UE4SSRuntime.hpp](UE4SS/include/UE4SSRuntime.hpp)
- [UE4SS/src/GUI/Profilers.cpp](UE4SS/src/GUI/Profilers.cpp)
- [UE4SS/src/Signatures.cpp](UE4SS/src/Signatures.cpp)
- [UE4SS/src/UE4SSProgram.cpp](UE4SS/src/UE4SSProgram.cpp)
- [UE4SS/src/UE4SSRuntime.cpp](UE4SS/src/UE4SSRuntime.cpp)
- [UE4SS/src/main_ue4ss_rewritten.cpp](UE4SS/src/main_ue4ss_rewritten.cpp)
- [cmake/modules/ProjectConfig.cmake](cmake/modules/ProjectConfig.cmake)
- [deps/first/patternsleuth_bind/src/lib.rs](deps/first/patternsleuth_bind/src/lib.rs)

</details>



## Purpose and Scope

The `UE4SSProgram` class (defined at [UE4SS/include/UE4SSProgram.hpp:85-365]()) is the central orchestrator for the UE4SS framework. It inherits from `MProgram` [UE4SS/include/UE4SSProgram.hpp:85]() and serves as the singleton instance that:

- **Manages lifecycle**: From DLL injection via `DllMain` [UE4SS/src/main_ue4ss_rewritten.cpp:134-158]() through shutdown and cleanup [UE4SS/src/main_ue4ss_rewritten.cpp:145-155]().
- **Coordinates subsystems**: Modding (Lua/C++), GUI (`GUI::DebuggingGUI`), input (`Input::Handler`), and hooks (`PLH::IatHook`).
- **Provides event infrastructure**: Thread-safe event queue (`m_queued_events`) for cross-thread operations [UE4SS/include/UE4SSProgram.hpp:140]().
- **Maintains configuration**: Integrates with `SettingsManager` for `UE4SS-settings.ini` parsing [UE4SS/include/UE4SSProgram.hpp:96-97]().
- **Handles directories**: Manages mod paths, working directory, and legacy compatibility [UE4SS/include/UE4SSProgram.hpp:116-127]().

The class is accessed globally via the static method `UE4SSProgram::get_program()` [UE4SS/include/UE4SSProgram.hpp:349-352]().

Sources: [UE4SS/include/UE4SSProgram.hpp:85-365](), [UE4SS/src/UE4SSProgram.cpp:181-434](), [UE4SS/src/main_ue4ss_rewritten.cpp:134-158]()

---

## Program Architecture Overview

The following diagram illustrates the internal component layout and member organization of the `UE4SSProgram` class, bridging the high-level orchestrator concept to concrete code entities.

Diagram: UE4SSProgram Component Architecture
```mermaid
graph TB
    subgraph "Core Class: UE4SSProgram"
        Constructor["UE4SSProgram()"]
        InitMethod["init()"]
        UpdateLoop["update()"]
    end
    
    subgraph "Member Variables - Paths"
        RootDir["m_root_directory"]
        WorkingDir["m_working_directory"]
        ModsDirs["m_mods_directories"]
        GameExeDir["m_game_executable_directory"]
    end
    
    subgraph "Member Variables - Subsystems"
        SettingsMgr["settings_manager"]
        DebuggingGUI["m_debugging_gui"]
        InputHandler["m_input_handler"]
        EventQueue["m_queued_events"]
        EventMutex["m_event_queue_mutex"]
    end
    
    subgraph "Member Variables - Mods & Shared"
        ModsVector["m_mods"]
        SharedFuncs["m_shared_functions"]
    end
    
    subgraph "Member Variables - Hooks"
        LoadLibHooks["m_load_library_a_hook"]
    end
    
    Constructor --> RootDir
    Constructor --> WorkingDir
    Constructor --> SettingsMgr
    Constructor --> ModsDirs
    Constructor --> DebuggingGUI
    Constructor --> InputHandler
    Constructor --> ModsVector
    
    InitMethod --> UpdateLoop
    InitMethod --> SharedFuncs
    
    UpdateLoop --> EventQueue
    UpdateLoop --> EventMutex
    
    Constructor --> LoadLibHooks
```

Sources: [UE4SS/include/UE4SSProgram.hpp:85-165](), [UE4SS/src/UE4SSProgram.cpp:181-435]()

---

## Initialization Phases

The initialization of `UE4SSProgram` is split into two distinct phases: synchronous construction and asynchronous initialization.

### Phase 1: Constructor (Synchronous)

The constructor (`UE4SSProgram::UE4SSProgram`) executes synchronously when `UE4SS.dll` is loaded into the target process [UE4SS/src/UE4SSProgram.cpp:181-369](). It sets up paths, parses settings, configures output devices, and installs C++ mods.

| Step | Operation / Function Call | File & Line Reference | Purpose |
|------|---------------------------|-----------------------|---------|
| 1 | `setup_paths(moduleFilePath)` | [UE4SS/src/UE4SSProgram.cpp:188]() | Populates root, working, and mod directories |
| 2 | `settings_manager.deserialize()` | [UE4SS/src/UE4SSProgram.cpp:192]() | Loads and parses `UE4SS-settings.ini` |
| 3 | `m_crash_dumper.enable()` | [UE4SS/src/UE4SSProgram.cpp:202]() | Initializes crash dump interception |
| 4 | Output device setup | [UE4SS/src/UE4SSProgram.cpp:210-229]() | Creates log file and console devices |
| 5 | Console initialization | [UE4SS/src/UE4SSProgram.cpp:224]() | Allocates native console window if enabled |
| 6 | GUI and Render thread | [UE4SS/src/UE4SSProgram.cpp:234-245]() | Sets up ImGui context and render thread |
| 7 | Unreal module setup | [UE4SS/src/UE4SSProgram.cpp:327]() | Prepares Unreal module resolution |
| 8 | Mod discovery & loading | [UE4SS/src/UE4SSProgram.cpp:329-333]() | Scans `mods.txt`, loads C++ mod DLLs, starts C++ mods |

Sources: [UE4SS/include/UE4SSProgram.hpp:183-184](), [UE4SS/src/UE4SSProgram.cpp:181-369]()

### Phase 2: init() Method (Asynchronous)

The `init()` method [UE4SS/src/UE4SSProgram.cpp:382-435]() is invoked from `thread_dll_start` [UE4SS/src/main_ue4ss_rewritten.cpp:18-24](). It performs Unreal Engine signature scanning, hook installations, and spawns the event loop thread.

Diagram: init() Method Execution Sequence
```mermaid
sequenceDiagram
    participant Proxy as DllMain / Thread
    participant Ctor as UE4SSProgram()
    participant Init as init()
    participant Loop as update()
    
    Proxy->>Ctor: Instantiate UE4SSProgram
    Note over Ctor: Phase 1: Synchronous Setup
    Ctor->>Ctor: setup_paths() [188]
    Ctor->>Ctor: settings_manager.deserialize() [192]
    Ctor->>Ctor: setup_mods() [331]
    Ctor->>Ctor: install_cpp_mods() [332]
    Ctor-->>Proxy: Constructor complete
    
    Proxy->>Init: Call init()
    Note over Init: Phase 2: Unreal Integration
    Init->>Init: setup_unreal() [389]
    Init->>Init: fire_unreal_init_for_cpp_mods() [404]
    Init->>Init: setup_unreal_properties() [405]
    Init->>Init: output_all_member_offsets() [408]
    Init->>Init: share_lua_functions() [410]
    Init->>Loop: std::jthread{&UE4SSProgram::update} [416]
    Note over Loop: Event Loop Thread Running
    Loop->>Loop: Process m_queued_events
    Loop->>Loop: m_input_handler.process_event()
```

Sources: [UE4SS/src/UE4SSProgram.cpp:382-435](), [UE4SS/src/main_ue4ss_rewritten.cpp:18-24]()

---

## Event Queue System and Threading Model

The event queue infrastructure [UE4SS/include/UE4SSProgram.hpp:132-143]() allows asynchronous worker threads, C++ mods, and hook callbacks to marshal operations safely onto the main event loop thread (`update()`).

| Member Variable / Function | Type / Signature | File & Line Reference | Role |
|----------------------------|------------------|-----------------------|------|
| `m_queued_events` | `std::vector<EventCallable>` | [UE4SS/include/UE4SSProgram.hpp:140]() | Storage vector for queued tasks |
| `m_event_queue_mutex` | `std::mutex` | [UE4SS/include/UE4SSProgram.hpp:141]() | Synchronization primitive for queue access |
| `m_event_loop` | `std::jthread` | [UE4SS/include/UE4SSProgram.hpp:107]() | Dedicated background thread executing `update()` |
| `queue_event()` | `auto queue_event(EventCallable)` | [UE4SS/include/UE4SSProgram.cpp:1470-1486]() | Enqueues a callable task thread-safely |

Sources: [UE4SS/include/UE4SSProgram.hpp:132-143](), [UE4SS/src/UE4SSProgram.cpp:1470-1486]()

---

## Mod Loading and Directory Management

`UE4SSProgram` coordinates discovery across standard mod directories, reads `mods.txt` configurations, loads dynamic link libraries for C++ mods, and executes initialization scripts for Lua mods [UE4SS/src/UE4SSProgram.cpp:1160-1454]().

Paths are resolved relative to the module file path (`m_module_file_path`) and working directory (`m_working_directory`), ensuring compatibility with both modern subfolder layouts (`ue4ss/`) and legacy folder structures [UE4SS/src/UE4SSProgram.cpp:437-490]().

Sources: [UE4SS/src/UE4SSProgram.cpp:437-490](), [UE4SS/src/UE4SSProgram.cpp:1160-1454]()

---

## Integration Points: Hook Systems and Shared Bridge

`UE4SSProgram` manages IAT hooks (`PLH::IatHook`) on `LoadLibrary*` APIs to intercept module loading [UE4SS/include/UE4SSProgram.hpp:145-156](), notifying C++ mods via `fire_dll_load_for_cpp_mods()` [UE4SS/src/UE4SSProgram.cpp:158-179]().

Additionally, the `RecognizableStruct m_shared_functions` [UE4SS/include/UE4SSProgram.hpp:60-73]() exposes a C-compatible API bridge identified by the SHA1 hash `81acd41b7490f7b70ec6455657855733e21d7c0e` for external mod loader integration.

Sources: [UE4SS/include/UE4SSProgram.hpp:60-73](), [UE4SS/include/UE4SSProgram.hpp:145-156](), [UE4SS/src/UE4SSProgram.cpp:158-179]()

---

# Page: Settings and Configuration System

# Settings and Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/SettingsManager.hpp](UE4SS/include/SettingsManager.hpp)
- [UE4SS/src/SettingsManager.cpp](UE4SS/src/SettingsManager.cpp)
- [assets/CustomGameConfigs/Deadly Days Roadtrip/UE4SS-settings.ini](assets/CustomGameConfigs/Deadly Days Roadtrip/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS-settings.ini](assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Final Fantasy 7 Remake/UE4SS-settings.ini](assets/CustomGameConfigs/Final Fantasy 7 Remake/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Lies of P/UE4SS-settings.ini](assets/CustomGameConfigs/Lies of P/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Split Fiction/UE4SS-settings.ini](assets/CustomGameConfigs/Split Fiction/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini](assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini)
- [assets/UE4SS-settings.ini](assets/UE4SS-settings.ini)
- [deps/first/IniParser/include/IniParser/Ini.hpp](deps/first/IniParser/include/IniParser/Ini.hpp)
- [deps/first/IniParser/include/IniParser/Section.hpp](deps/first/IniParser/include/IniParser/Section.hpp)
- [deps/first/IniParser/include/IniParser/TokenParser.hpp](deps/first/IniParser/include/IniParser/TokenParser.hpp)
- [deps/first/IniParser/include/IniParser/Tokens.hpp](deps/first/IniParser/include/IniParser/Tokens.hpp)
- [deps/first/IniParser/src/Ini.cpp](deps/first/IniParser/src/Ini.cpp)
- [deps/first/IniParser/src/TokenParser.cpp](deps/first/IniParser/src/TokenParser.cpp)

</details>



## Purpose and Scope

This page documents the settings and configuration system in UE4SS, which provides centralized control over all aspects of the runtime's behavior through a single INI file. The configuration system includes the `RC::SettingsManager` class, the `UE4SS-settings.ini` file format, and the mechanisms for loading, parsing, and applying settings.

For information about how settings are used during program initialization, see [UE4SSProgram - Main Orchestrator](3.1). For information about mod directory configuration specifically, see [Mod Installation and Directory Structure](5.4).

Sources: [UE4SS/include/SettingsManager.hpp:21-142](), [UE4SS/src/SettingsManager.cpp:44-64]()

---

## Overview

The settings and configuration system in UE4SS consists of:

- **Configuration File**: `UE4SS-settings.ini` - a single INI file containing all user-configurable options. [assets/UE4SS-settings.ini:1-175]()
- **SettingsManager**: A class that parses the INI file and provides structured access to all settings via `RC::SettingsManager`. [UE4SS/include/SettingsManager.hpp:21-142]()
- **Structured Sections**: Settings organized into logical categories (Debug, Hooks, Memory, etc.). [UE4SS/include/SettingsManager.hpp:24-135]()
- **Path Resolution**: Automatic detection of game-specific configuration files and legacy paths. [UE4SS/src/UE4SSProgram.cpp:446-499]()
- **Environment Variables**: Support for `UE4SS_MODS_PATHS` to add additional mod directories. [UE4SS/src/UE4SSProgram.cpp:222-231]()

The entire configuration is loaded during `UE4SSProgram` construction and is accessible statically throughout the codebase via `UE4SSProgram::settings_manager`. [UE4SS/src/UE4SSProgram.cpp:182-199]()

Sources: [UE4SS/include/SettingsManager.hpp:21-142](), [UE4SS/src/SettingsManager.cpp:44-194](), [UE4SS/src/UE4SSProgram.cpp:182-231]()

---

## Configuration File Structure

The configuration file is divided into major sections, each controlling a different aspect of UE4SS functionality. Settings use standard INI format with key-value pairs parsed by `RC::Ini::Parser`.

Title: Configuration File Section Hierarchy
```mermaid
graph TB
    INI[""UE4SS-settings.ini""]
    
    INI --> Overrides[""[Overrides]<br/>Path configuration""]
    INI --> General[""[General]<br/>Core behavior""]
    INI --> EngineVersion[""[EngineVersionOverride]<br/>UE version detection""]
    INI --> ObjectDumper[""[ObjectDumper]<br/>Object dump settings""]
    INI --> CXXGen[""[CXXHeaderGenerator]<br/>C++ header generation""]
    INI --> UHTGen[""[UHTHeaderGenerator]<br/>UHT header generation""]
    INI --> Debug["[Debug]<br/>Console and GUI"]
    INI --> Threads["[Threads]<br/>Scanner threading"]
    INI --> Memory["[Memory]<br/>Memory management"]
    INI --> Hooks["[Hooks]<br/>Hook enable flags"]
    INI --> CrashDump["[CrashDump]<br/>Crash dump settings"]
    
    Overrides --> OP1["ModsFolderPath"]
    Overrides --> OP2["+/-ModsFolderPaths"]
    Overrides --> OP3["ControllingModsTxt"]
    
    General --> GP1["EnableHotReloadSystem"]
    General --> GP2["HotReloadKey"]
    General --> GP3["UseCache"]
    General --> GP4["InvalidateCacheIfDLLDiffers"]
    General --> GP5["SecondsToScanBeforeGivingUp"]
    General --> GP6["bUseUObjectArrayCache"]
    General --> GP7["DefaultExecuteInGameThreadMethod"]
    
    Debug --> DP1["ConsoleEnabled"]
    Debug --> DP2["GuiConsoleEnabled"]
    Debug --> DP3["GuiConsoleVisible"]
    Debug --> DP4["GraphicsAPI"]
    Debug --> DP5["RenderMode"]
    
    Hooks --> HP1["HookProcessInternal"]
    Hooks --> HP2["HookEngineTick"]
    Hooks --> HP3["HookLoadMap"]
    Hooks --> HP4["HookBeginPlay"]
```
Sources: [assets/UE4SS-settings.ini:1-175](), [UE4SS/include/SettingsManager.hpp:24-135]()

---

## SettingsManager Class Architecture

The `RC::SettingsManager` class contains nested structs for each configuration section. Each struct contains public member variables corresponding to settings in that section. The `deserialize` method populates these structs from the INI file via `RC::Ini::Parser`. [UE4SS/include/SettingsManager.hpp:21-142](), [UE4SS/src/SettingsManager.cpp:44-64]()

Title: SettingsManager Class Structure Bridging to Code Entities
```mermaid
classDiagram
    class SettingsManager {
        +SectionOverrides Overrides
        +SectionGeneral General
        +SectionEngineVersionOverride EngineVersionOverride
        +SectionObjectDumper ObjectDumper
        +SectionCXXHeaderGenerator CXXHeaderGenerator
        +SectionUHTHeaderGenerator UHTHeaderGenerator
        +SectionDebug Debug
        +SectionCrashDump CrashDump
        +SectionThreads Threads
        +SectionMemory Memory
        +SectionHooks Hooks
        +ExperimentalFeatures Experimental
        +deserialize(std::filesystem::path& file_name) void
    }
    
    class SectionOverrides {
        +File::StringType ModsFolderPath
        +File::StringType ControllingModsTxt
    }
    
    class SectionGeneral {
        +bool EnableHotReloadSystem
        +Input::Key HotReloadKey
        +bool UseCache
        +bool InvalidateCacheIfDLLDiffers
        +int64_t SecondsToScanBeforeGivingUp
        +bool UseUObjectArrayCache
        +bool DoEarlyScan
        +GameThreadExecutionMethod DefaultExecuteInGameThreadMethod
    }
    
    class SectionDebug {
        +bool SimpleConsoleEnabled
        +bool DebugConsoleEnabled
        +bool DebugConsoleVisible
        +float DebugGUIFontScaling
        +GUI::GfxBackend GraphicsAPI
        +GUI::RenderMode RenderMode
    }
    
    class SectionHooks {
        +bool HookProcessInternal
        +bool HookProcessLocalScriptFunction
        +bool HookInitGameState
        +bool HookLoadMap
        +bool HookCallFunctionByNameWithArguments
        +bool HookBeginPlay
        +bool HookEndPlay
        +bool HookLocalPlayerExec
        +bool HookAActorTick
        +bool HookEngineTick
        +bool HookGameViewportClientTick
        +bool HookUObjectProcessEvent
        +bool HookProcessConsoleExec
        +bool HookUStructLink
    }
    
    SettingsManager --> SectionOverrides
    SettingsManager --> SectionGeneral
    SettingsManager --> SectionDebug
    SettingsManager --> SectionHooks
```
Sources: [UE4SS/include/SettingsManager.hpp:21-132](), [UE4SS/src/SettingsManager.cpp:44-193]()

---

## Configuration Loading Process

The configuration loading process occurs during `RC::UE4SSProgram` construction. Path resolution determines the target configuration file, after which `RC::SettingsManager::deserialize` parses and assigns each field. [UE4SS/src/UE4SSProgram.cpp:182-199](), [UE4SS/src/SettingsManager.cpp:44-64]()

Title: Configuration Loading Sequence
```mermaid
sequenceDiagram
    participant Constructor as "UE4SSProgram::UE4SSProgram"
    participant PathSetup as "setup_paths"
    participant Parser as "RC::Ini::Parser"
    participant SettingsMgr as "RC::SettingsManager"
    participant FileSystem as "File::open"
    
    Constructor->>PathSetup: setup_paths(moduleFilePath)
    PathSetup->>PathSetup: Determine m_root_directory
    PathSetup->>PathSetup: Check for game-specific directory
    PathSetup->>PathSetup: Set m_settings_path_and_file
    PathSetup-->>Constructor: Paths configured
    
    Constructor->>SettingsMgr: settings_manager.deserialize(m_settings_path_and_file)
    SettingsMgr->>FileSystem: File::open(file_name, Reading)
    FileSystem-->>SettingsMgr: file handle
    
    SettingsMgr->>Parser: parse(file)
    Parser->>Parser: Parse INI sections and keys
    Parser-->>SettingsMgr: Parsed data
    
    SettingsMgr->>SettingsMgr: REGISTER_STRING_SETTING for strings
    SettingsMgr->>SettingsMgr: REGISTER_INT64_SETTING for int64
    SettingsMgr->>SettingsMgr: REGISTER_BOOL_SETTING for bool
    SettingsMgr->>SettingsMgr: REGISTER_FLOAT_SETTING for float
    
    SettingsMgr->>Parser: get_list for ModsFolderPaths
    Parser-->>SettingsMgr: List of paths with +/- prefixes
    SettingsMgr->>Constructor: add_mods_directory(path)
    SettingsMgr->>Constructor: remove_mods_directory(path)
    
    SettingsMgr-->>Constructor: Settings loaded
```
Sources: [UE4SS/src/UE4SSProgram.cpp:182-199](), [UE4SS/src/SettingsManager.cpp:44-64]()

---

## INI Parsing Implementation

The INI parsing implementation uses macro helpers (`REGISTER_STRING_SETTING`, `REGISTER_INT64_SETTING`, `REGISTER_BOOL_SETTING`, `REGISTER_FLOAT_SETTING`) defined in `SettingsManager.cpp` [UE4SS/src/SettingsManager.cpp:6-40]():

- Each macro is wrapped in a `try-catch` block. If a configuration key is missing or invalid, the exception is caught, retaining the default field value [UE4SS/src/SettingsManager.cpp:6-40]().
- List parsing (`ModsFolderPaths`) uses `parser.get_list()` and checks whether keys start with `+` or `-` to dynamically invoke `UE4SSProgram::add_mods_directory()` or `remove_mods_directory()` [UE4SS/src/SettingsManager.cpp:54-64]().
- Hot reload keys are parsed using `Input::string_to_key()` [UE4SS/src/SettingsManager.cpp:70-83]().

Sources: [UE4SS/src/SettingsManager.cpp:6-83]()

---

## Path Resolution and Game-Specific Configuration

Path resolution identifies whether a game-specific configuration folder exists within `Mods/` or the root module directory [UE4SS/src/UE4SSProgram.cpp:446-499]().

Title: Path Resolution and Configuration Selection
```mermaid
flowchart TD
    Start["UE4SSProgram constructor"] --> GetModulePath["Get UE4SS.dll module path"]
    GetModulePath --> SetRoot["m_root_directory = module_path.parent_path()"]
    SetRoot --> SetExePath["GetModuleFileName for game executable"]
    SetExePath --> CheckGameDir{For each subdirectory<br/>in m_root_directory}
    CheckGameDir -->|Match Game Name| FoundGameDir["m_working_directory = directory<br/>m_settings_path_and_file = directory"]
    CheckGameDir -->|No Match| UseDefault["m_settings_path_and_file = m_root_directory"]
    FoundGameDir --> AppendFilename["m_settings_path_and_file.append('UE4SS-settings.ini')"]
    UseDefault --> AppendFilename
    AppendFilename --> Parse["SettingsManager::deserialize(...)"]
```
Sources: [UE4SS/src/UE4SSProgram.cpp:446-499]()

---

## Environment Variables

UE4SS inspects the `UE4SS_MODS_PATHS` environment variable to append auxiliary mod directory paths during initialization [UE4SS/src/UE4SSProgram.cpp:222-231](). Semicolon-delimited paths are split, canonicalized via `std::filesystem::weakly_canonical`, and prepended or registered with `add_mods_directory()`.

Sources: [UE4SS/src/UE4SSProgram.cpp:222-231]()

---

# Page: Proxy DLL and Injection Mechanism

# Proxy DLL and Injection Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [UE4SS/CMakeLists.txt](UE4SS/CMakeLists.txt)
- [UE4SS/proxy_generator/CMakeLists.txt](UE4SS/proxy_generator/CMakeLists.txt)
- [UE4SS/proxy_generator/main.cpp](UE4SS/proxy_generator/main.cpp)
- [UE4SS/proxy_generator/proxy/CMakeLists.txt](UE4SS/proxy_generator/proxy/CMakeLists.txt)
- [UVTD/CMakeLists.txt](UVTD/CMakeLists.txt)
- [deps/third/CMakeLists.txt](deps/third/CMakeLists.txt)
- [docs/installation-guide.md](docs/installation-guide.md)
- [docs/lua-api/classes/unrealversion.md](docs/lua-api/classes/unrealversion.md)

</details>



## Purpose and Scope

This document details the proxy DLL injection mechanism used by UE4SS to integrate with Unreal Engine games. It covers the build-time generation of proxy files, the redirection of system calls, and the runtime logic for loading the main UE4SS library.

## Overview

UE4SS primarily injects itself into game processes using **DLL Proxying**. Instead of modifying the game's executable or using an external launcher, UE4SS provides a DLL with the same name as a system library (typically `dwmapi.dll`) that the game naturally imports.

When the game starts:
1. It searches its own directory for required DLLs before checking system folders [docs/installation-guide.md:21-35]().
2. It finds and loads the UE4SS proxy DLL [docs/installation-guide.md:21-35]().
3. The proxy DLL's entry point executes, loading `UE4SS.dll` [docs/installation-guide.md:21-35]().
4. The proxy forwards all functional calls to the real system DLL in `C:\Windows\System32\`, ensuring game stability [UE4SS/proxy_generator/proxy/CMakeLists.txt:34-36]().

**Sources:** [docs/installation-guide.md:21-46](), [UE4SS/proxy_generator/proxy/CMakeLists.txt:34-36]()

## Proxy DLL Architecture

The proxy mechanism consists of three generated components that work together to mimic a system DLL while providing an injection hook.

### Component Interaction and Code Entities

```mermaid
graph TB
    subgraph "Game Process Space"
        GameExe["Game-Win64-Shipping.exe"]
        ProxyDLL["dwmapi.dll (Proxy)"]
        UE4SSDLL["UE4SS.dll (Main)"]
    end
    
    subgraph "System Space"
        RealDLL["C:\\Windows\\System32\\dwmapi.dll"]
    end
    
    subgraph "Proxy Internals"
        DLLMain["DllMain (dllmain.cpp)"]
        ASMStubs["dwmapi.asm (f0, f1, ...)"]
        ExportTable["dwmapi.def (EXPORTS)"]
        ProcTable["mProcs Array"]
    end
    
    GameExe -->|"Static Import"| ProxyDLL
    ProxyDLL -->|"Executes"| DLLMain
    DLLMain -->|"Loads"| UE4SSDLL
    
    GameExe -->|"Exports Call"| ASMStubs
    ASMStubs -->|"jmp mProcs[8*i]"| ProcTable
    ProcTable -->|"Forwards"| RealDLL
    
    ExportTable -.->|"Defines Symbols"| ProxyDLL
```
*Figure 1: Component interaction mapping game execution flow to code structures like `DllMain`, `mProcs`, and assembly stubs.*

### Key Files and Roles

| File | Role | Code Entity / Source |
| :--- | :--- | :--- |
| `dllmain.cpp` | **Injection Hook**: Identifies the real system DLL, loads it into memory, populates the `mProcs` function pointer table, and loads `UE4SS.dll`. | [UE4SS/proxy_generator/main.cpp:203-214]() |
| `[ProxyName].asm` | **Forwarding Stubs**: Contains assembly procedures (`f0`, `f1`, etc.) performing direct jumps using `mProcs`. | [UE4SS/proxy_generator/main.cpp:189-201]() |
| `[ProxyName].def` | **Export Definition**: Instructs the linker to export names and ordinals mapping to assembly stubs. | [UE4SS/proxy_generator/main.cpp:179-187]() |

**Sources:** [UE4SS/proxy_generator/main.cpp:179-214]()

## Build-Time Proxy Generation

The proxy is generated dynamically during the build process based on a target system DLL or an `.exports` definition file [UE4SS/proxy_generator/proxy/CMakeLists.txt:64-108]().

### The `proxy_generator` Tool

The `proxy_generator` utility is a standalone program (`proxy_generator`) that analyzes a DLL's export table to produce the source files [UE4SS/proxy_generator/CMakeLists.txt:3-11]().

1. **Analysis**: Uses `ImageDirectoryEntryToData` and `ImageRvaToVa` from `imagehlp.lib` to parse the `IMAGE_EXPORT_DIRECTORY` [UE4SS/proxy_generator/main.cpp:43-65]().
2. **Export Mapping**: Extracts every function's name, ordinal, and RVA via the `ExportFunction` struct in `[UE4SS/proxy_generator/main.cpp:32-41]()` via `DumpExports()` [UE4SS/proxy_generator/main.cpp:43-93]() or `ReadExportsFile()` [UE4SS/proxy_generator/main.cpp:95-131]().
3. **Source Output**: Writes `.def`, `.asm`, and `dllmain.cpp` files [UE4SS/proxy_generator/main.cpp:179-214]().

### Build System Integration Flow

```mermaid
graph LR
    subgraph "Input Space"
        PathVar["UE4SS_PROXY_PATH"]
        DefaultExp["dwmapi.exports"]
    end

    subgraph "Execution Space"
        GenBin["proxy_generator"]
        DumpFn["DumpExports()"]
        ReadFn["ReadExportsFile()"]
    end

    subgraph "Generated Code Artifacts"
        ASM["dwmapi.asm"]
        DEF["dwmapi.def"]
        CPP["dllmain.cpp"]
    end

    PathVar --> GenBin
    DefaultExp --> GenBin
    GenBin --> DumpFn
    GenBin --> ReadFn
    DumpFn --> ASM & DEF & CPP
    ReadFn --> ASM & DEF & CPP
```
*Figure 2: Build-time generation pipeline mapping CMake inputs to `proxy_generator` functions and output files.*

**Selection Logic:**
- **CMake**: Uses `UE4SS_PROXY_PATH` or falls back to `C:\Windows\System32\dwmapi.dll` or local `.exports` files [UE4SS/proxy_generator/proxy/CMakeLists.txt:12-44]().

**Sources:** [UE4SS/proxy_generator/main.cpp:32-131](), [UE4SS/proxy_generator/proxy/CMakeLists.txt:12-114]()

## Runtime Injection Behavior

### Load Priority and Overrides

UE4SS locates the main `UE4SS.dll` after proxy initialization according to this priority order:

1. **Command Line**: `--ue4ss-path <path>` [docs/installation-guide.md:69-81]()
2. **Override File**: `override.txt` in the game executable directory [docs/installation-guide.md:59-66]()
3. **Subdirectory**: `<game_dir>/ue4ss/UE4SS.dll` [docs/installation-guide.md:91-91]()
4. **Local Directory**: `<game_dir>/UE4SS.dll` [docs/installation-guide.md:92-92]()

### Initialization Flow

When `DllMain` attaches:
1. **System DLL Loading**: Loads the real system DLL from `GetSystemDirectoryW`.
2. **Function Table Population**: Resolves entries using `GetProcAddress` and populates `mProcs`.
3. **UE4SS Loading**: Resolves the path to `UE4SS.dll` and invokes `LoadLibraryW`.

**Sources:** [docs/installation-guide.md:88-93](), [UE4SS/proxy_generator/main.cpp:203-214]()

## Cross-Compilation Support

For Linux-to-Windows cross-compilation, local Windows DLLs cannot be analyzed directly.

- **Export Files**: Text files containing function ordinals and names read via `ReadExportsFile()` [UE4SS/proxy_generator/main.cpp:95-131]().
- **Build Rules**: Handled via custom commands in `UE4SS/proxy_generator/proxy/CMakeLists.txt` [UE4SS/proxy_generator/proxy/CMakeLists.txt:77-94]().

**Sources:** [UE4SS/proxy_generator/main.cpp:95-131](), [UE4SS/proxy_generator/proxy/CMakeLists.txt:77-94]()

---

# Page: Event System and Threading Model

# Event System and Threading Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/Mod/LuaMod.hpp](UE4SS/include/Mod/LuaMod.hpp)
- [UE4SS/include/UE4SSProgram.hpp](UE4SS/include/UE4SSProgram.hpp)
- [UE4SS/src/LuaType/LuaModRef.cpp](UE4SS/src/LuaType/LuaModRef.cpp)
- [UE4SS/src/Mod/LuaMod.cpp](UE4SS/src/Mod/LuaMod.cpp)
- [UE4SS/src/UE4SSProgram.cpp](UE4SS/src/UE4SSProgram.cpp)
- [assets/Changelog.md](assets/Changelog.md)
- [assets/Mods/shared/Types.lua](assets/Mods/shared/Types.lua)
- [deps/first/patternsleuth_bind/src/lib.rs](deps/first/patternsleuth_bind/src/lib.rs)
- [docs/lua-api/classes/mod.md](docs/lua-api/classes/mod.md)

</details>



This page documents UE4SS's multi-threaded architecture and event-driven execution model. It covers the different threads that run within UE4SS, how events are queued and processed across thread boundaries, and how Lua scripts can schedule delayed actions and execute code in the game thread.

## Overview

UE4SS operates across multiple threads to separate concerns and maintain responsiveness:

- **Event Loop Thread**: Processes queued events and manages program lifecycle.
- **Render Thread**: Optional GUI rendering (configurable via `RenderMode`).
- **Async Threads**: Per-Lua-mod threads for background processing.
- **Game Thread**: Unreal Engine's main thread, accessed via hooks like `UObject::ProcessEvent` and `UEngine::Tick`.

Events can be queued from any thread and are processed sequentially by the event loop thread. Lua mods can schedule delayed actions that execute in the game thread using either the `ProcessEvent` or `EngineTick` hooks.

Sources: [UE4SS/include/UE4SSProgram.hpp:107-143](), [UE4SS/src/UE4SSProgram.cpp:1086-1152]()

## Threading Architecture

### Event Loop Thread

The event loop thread is the primary thread for UE4SS's internal operations. It runs continuously until shutdown and processes queued events via `UE4SSProgram::update()`.

Title: Event Loop Lifecycle and Code Mapping
```mermaid
graph TB
    Start["UE4SSProgram::init()"]
    CreateThread["std::jthread m_event_loop"]
    EventLoop["UE4SSProgram::update()"]
    ProcessQueue["Process m_queued_events"]
    CheckShutdown{"m_processing_events"}
    Sleep["std::this_thread::sleep_for(50ms)"]
    
    Start --> CreateThread
    CreateThread --> EventLoop
    EventLoop --> CheckShutdown
    CheckShutdown -->|Yes| ProcessQueue
    CheckShutdown -->|No| Start
    ProcessQueue --> Sleep
    Sleep --> CheckShutdown
```

**Event Loop Thread - Key Components**

| Component | Type | Purpose |
|-----------|------|---------|
| `m_event_loop` | `std::jthread` | The event loop thread handle [UE4SS/include/UE4SSProgram.hpp:107]() |
| `m_event_loop_thread_id` | `std::thread::id` | Thread ID for identification [UE4SS/include/UE4SSProgram.hpp:143]() |
| `m_processing_events` | `bool` | Controls whether events are processed [UE4SS/include/UE4SSProgram.hpp:166]() |
| `m_pause_events_processing` | `bool` | Temporarily pauses event processing [UE4SS/include/UE4SSProgram.hpp:167]() |

The event loop function `UE4SSProgram::update()` continuously polls the event queue and executes queued events [UE4SS/src/UE4SSProgram.cpp:1086-1152]().

Sources: [UE4SS/include/UE4SSProgram.hpp:107-143](), [UE4SS/src/UE4SSProgram.cpp:1086-1152]()

### Render Thread

The render thread is optional and only created when GUI debugging is enabled. It handles ImGui rendering independently of the game thread if configured to do so.

Title: Render Mode Dispatch
```mermaid
graph LR
    Config["RenderMode Setting"]
    ExternalThread["m_render_thread (std::jthread)"]
    EngineTick["UEngine::Tick Hook"]
    ViewportTick["UGameViewportClient::Tick Hook"]
    
    Config -->|"ExternalThread"| ExternalThread
    Config -->|"EngineTick"| EngineTick
    Config -->|"GameViewportClientTick"| ViewportTick
```

**Render Modes**

| Mode | Thread | Behavior |
|------|--------|----------|
| `ExternalThread` | Separate `m_render_thread` | GUI rendered in dedicated thread [UE4SS/include/UE4SSProgram.hpp:110]() |
| `EngineTick` | Game Thread | GUI rendered during `UEngine::Tick` [assets/Changelog.md:64-65]() |
| `GameViewportClientTick` | Game Thread | GUI rendered during `UGameViewportClient::Tick` [assets/Changelog.md:64-65]() |

The render mode is configured via the `RenderMode` setting in `UE4SS-settings.ini` [assets/UE4SS-settings.ini:157-163]() and controls whether GUI rendering happens on a dedicated thread or within game thread hooks [UE4SS/src/UE4SSProgram.cpp:243-254]().

Sources: [UE4SS/include/UE4SSProgram.hpp:110](), [UE4SS/src/UE4SSProgram.cpp:243-254](), [assets/Changelog.md:64-65](), [assets/UE4SS-settings.ini:157-163]()

### Async Threads (Per Lua Mod)

Each Lua mod has its own async thread for background processing, separate from both the event loop and game thread.

Title: Lua Mod Async Context
```mermaid
graph TB
    LuaMod["RC::LuaMod Instance"]
    AsyncThread["m_async_thread (std::jthread)"]
    AsyncLua["m_async_lua (LuaMadeSimple::Lua)"]
    PendingActions["m_pending_actions (std::vector)"]
    DelayedActions["m_delayed_actions (std::vector)"]
    
    LuaMod --> AsyncThread
    AsyncThread --> AsyncLua
    AsyncLua --> PendingActions
    AsyncLua --> DelayedActions
```

**Async Thread Components**

| Component | Type | Purpose |
|-----------|------|---------|
| `m_async_thread` | `std::jthread` | The mod's async thread [UE4SS/include/Mod/LuaMod.hpp:164]() |
| `m_async_lua` | `LuaMadeSimple::Lua*` | Lua state for async operations [UE4SS/include/Mod/LuaMod.hpp:41]() |
| `m_pending_actions` | `std::vector<AsyncAction>` | Actions to be executed [UE4SS/include/Mod/LuaMod.hpp:97]() |
| `m_delayed_actions` | `std::vector<AsyncAction>` | Time-delayed actions [UE4SS/include/Mod/LuaMod.hpp:98]() |
| `m_actions_lock` | `std::mutex` | Protects async action vectors [UE4SS/include/Mod/LuaMod.hpp:170]() |

The async thread executes `LuaMod::update_async()`, which processes background operations [UE4SS/src/Mod/LuaMod.cpp:5846-5902]().

Sources: [UE4SS/include/Mod/LuaMod.hpp:163-170](), [UE4SS/src/Mod/LuaMod.cpp:5846-5902]()

### Game Thread Execution

The game thread is Unreal Engine's main thread. UE4SS executes code in the game thread by installing hooks on engine functions like `UObject::ProcessEvent` and `UEngine::Tick`.

Title: Game Thread Interaction Space and Code Entity Mapping
```mermaid
graph TB
    subgraph "Unreal Engine Execution Context"
        ProcessEvent["Unreal::UObject::ProcessEvent"]
        EngineTick["Unreal::UEngine::Tick"]
    end
    
    subgraph "UE4SS Hook Dispatch"
        PEHook["ProcessEvent Hook Handler"]
        ETHook["EngineTick Hook Handler"]
    end
    
    subgraph "LuaMod Storage"
        GameThreadActions["LuaMod::m_game_thread_actions"]
        EngineTickActions["LuaMod::m_engine_tick_actions"]
        DelayedActions["LuaMod::m_delayed_game_thread_actions"]
    end
    
    ProcessEvent --> PEHook
    EngineTick --> ETHook
    
    PEHook --> GameThreadActions
    PEHook --> DelayedActions
    ETHook --> EngineTickActions
    ETHook --> DelayedActions
```

**Game Thread Execution Methods**

The `GameThreadExecutionMethod` enum defines how callbacks execute in the game thread [UE4SS/include/SettingsManager.hpp:15-19]():

| Method | Hook | Frequency | Use Case |
|--------|------|-----------|----------|
| `ProcessEvent` | `UObject::ProcessEvent` | Very frequent | Low latency, executes on every UFunction call [UE4SS/include/UE4SSRuntime.hpp:35-42]() |
| `EngineTick` | `UEngine::Tick` | Once per frame | Predictable timing, frame-aligned [UE4SS/include/UE4SSRuntime.hpp:25-33]() |

Sources: [UE4SS/include/UE4SSRuntime.hpp:25-42](), [UE4SS/include/Mod/LuaMod.hpp:143-146](), [UE4SS/include/SettingsManager.hpp:15-19](), [assets/UE4SS-settings.ini:64-69]()

## Event Queue System

The event queue system enables thread-safe communication between subsystems. Any thread can queue an event, and the event loop thread processes them sequentially.

### Event Queue Architecture

Title: Event Queue Flow
```mermaid
sequenceDiagram
    participant CT as "Calling Thread"
    participant Mutex as "UE4SSProgram::m_event_queue_mutex"
    participant Queue as "UE4SSProgram::m_queued_events"
    participant EL as "Event Loop Thread (UE4SSProgram::update())"
    
    CT->>Mutex: std::lock_guard
    CT->>Queue: Push EventCallable
    CT->>Mutex: Unlock
    
    Note over EL: update() polls queue
    
    EL->>Mutex: std::lock_guard
    EL->>Queue: Pop all EventCallables
    EL->>Mutex: Unlock
    EL->>EL: Execute EventCallables
```

### Queuing Events

Events are queued using `UE4SSProgram::queue_event()` [UE4SS/src/UE4SSProgram.cpp:1237-1249]():

```cpp
auto queue_event(EventCallable callable) -> void;
```

The `EventCallable` type is defined as `std::function<void()>` [UE4SS/include/UE4SSProgram.hpp:132](). The queue is protected by `m_event_queue_mutex` [UE4SS/include/UE4SSProgram.hpp:141]().

Sources: [UE4SS/include/UE4SSProgram.hpp:132-143](), [UE4SS/src/UE4SSProgram.cpp:1237-1249]()

## Lua Delayed Action System

The delayed action system allows Lua mods to schedule callbacks that execute in the game thread after a delay or repeatedly at intervals.

### Delayed Action Types

| Function | Delay Type | Repeating | Handle Required |
|----------|-----------|-----------|-----------------|
| `ExecuteInGameThread` | None | No | No |
| `ExecuteInGameThreadWithDelay` | Time | No | Optional |
| `RetriggerableExecuteInGameThreadWithDelay` | Time | No | Yes |
| `LoopInGameThreadWithDelay` | Time | Yes | Yes |
| `ExecuteInGameThreadAfterFrames` | Frames | No | Yes |
| `LoopInGameThreadAfterFrames` | Frames | Yes | Yes |

Sources: [UE4SS/include/Mod/LuaMod.hpp:68-83]()

### Delayed Action Lifecycle

The `DelayedActionStatus` enum tracks action state throughout its lifecycle [UE4SS/include/Mod/LuaMod.hpp:59-66]():

| Status | Description |
|--------|-------------|
| `Pending` | Created but not yet started |
| `Active` | Running, waiting for delay to expire |
| `Paused` | Timer paused, will resume when unpaused |
| `Executing` | Currently executing callback |
| `PendingRemoval` | Marked for removal, will be cleaned up |

Sources: [UE4SS/include/Mod/LuaMod.hpp:59-66]()

### Processing Delayed Actions

Delayed actions are processed by `LuaMod::process_delayed_actions()` [UE4SS/src/Mod/LuaMod.cpp:5904-6081](), which is called from game thread hooks.

Title: Delayed Action Processing Loop
```mermaid
graph TB
    Start["LuaMod::process_delayed_actions()"]
    Lock["std::lock_guard m_thread_actions_mutex"]
    IterateActions["Iterate m_delayed_game_thread_actions"]
    CheckStatus{"Status == Active"}
    CheckTime{"Time/Frame Ready"}
    SetExecuting["Status = Executing"]
    ExecuteCallback["Execute Lua callback ref"]
    HandleLoop{"is_looping == true"}
    ResetTimer["Reset timer, stay Active"]
    MarkRemoval["Status = PendingRemoval"]
    RemoveActions["Erase PendingRemoval actions"]
    Unlock["Release lock"]
    
    Start --> Lock
    Lock --> IterateActions
    IterateActions --> CheckStatus
    CheckStatus -->|Yes| CheckTime
    CheckStatus -->|No| IterateActions
    CheckTime -->|Yes| SetExecuting
    CheckTime -->|No| IterateActions
    SetExecuting --> ExecuteCallback
    ExecuteCallback --> HandleLoop
    HandleLoop -->|Yes| ResetTimer
    HandleLoop -->|No| MarkRemoval
    ResetTimer --> IterateActions
    MarkRemoval --> IterateActions
    IterateActions --> RemoveActions
    RemoveActions --> Unlock
```

Sources: [UE4SS/src/Mod/LuaMod.cpp:5904-6081]()

## Thread Synchronization

Thread safety is critical across UE4SS. Subsystems use distinct synchronization primitives to prevent data corruption.

### Synchronization Primitives

| Mutex / Primitive | Type | Protects |
|-------------------|------|----------|
| `m_event_queue_mutex` | `std::mutex` | `m_queued_events` [UE4SS/include/UE4SSProgram.hpp:141]() |
| `m_render_thread_mutex` | `std::mutex` | Render operations [UE4SS/include/UE4SSProgram.hpp:142]() |
| `m_actions_lock` | `std::mutex` | Async action vectors [UE4SS/include/Mod/LuaMod.hpp:170]() |
| `m_thread_actions_mutex` | `std::recursive_mutex` | Game thread action vectors [UE4SS/include/Mod/LuaMod.hpp:161]() |

**Recursive Mutex**: `m_thread_actions_mutex` is a recursive mutex because game thread callbacks frequently trigger additional game thread actions, requiring re-entrant locking semantics [UE4SS/include/Mod/LuaMod.hpp:161]().

Sources: [UE4SS/include/UE4SSProgram.hpp:141-142](), [UE4SS/include/Mod/LuaMod.hpp:160-170]()

### Runtime Availability Checks

The `UE4SSRuntime` struct provides runtime checks to verify if engine hooks are available [UE4SS/include/UE4SSRuntime.hpp:19-49]():

```cpp
bool engineTickAvailable = UE4SSRuntime::IsEngineTickAvailable(); // [UE4SS/src/UE4SSRuntime.cpp:7-13]
bool processEventAvailable = UE4SSRuntime::IsProcessEventAvailable(); // [UE4SS/src/UE4SSRuntime.cpp:15-21]
```

Sources: [UE4SS/include/UE4SSRuntime.hpp:1-50](), [UE4SS/src/UE4SSRuntime.cpp:1-23]()

## Filesystem Watching and Hot Reloading

UE4SS includes a `FilesystemWatcher` that monitors mod directories for changes to trigger hot reloads [UE4SS/include/FilesystemWatcher.hpp:3-5]().

Title: Filesystem Watcher Threading
```mermaid
graph LR
    MainThread["Main Thread"]
    WatcherThread["FilesystemWatcher::m_polling_thread"]
    OS["OS File System API"]
    ReloadEvent["Hot Reload Event Queue"]

    MainThread -->|"start_async_polling()"| WatcherThread
    WatcherThread -->|"poll()"| OS
    OS -->|"File Changed"| WatcherThread
    WatcherThread -->|"queue_event()"| ReloadEvent
```

The watcher uses a dedicated polling thread [UE4SS/include/FilesystemWatcher.hpp:45]() and communicates changes back to the main system via the event queue. Hot reloading is configured via `EnableHotReloadSystem` and `EnableAutoReloadingLuaMods` in settings [assets/UE4SS-settings.ini:23-37]().

Sources: [UE4SS/include/FilesystemWatcher.hpp:1-73](), [UE4SS/src/FilesystemWatcher.cpp:1-46](), [assets/UE4SS-settings.ini:23-37](), [UE4SS/src/Sync.cpp:1-23]()

---

# Page: Support Libraries and Utilities

# Support Libraries and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/CrashDumper.hpp](UE4SS/include/CrashDumper.hpp)
- [UE4SS/src/CrashDumper.cpp](UE4SS/src/CrashDumper.cpp)
- [UE4SS/src/Mod/CppUserModBase.cpp](UE4SS/src/Mod/CppUserModBase.cpp)
- [deps/first/CMakeLists.txt](deps/first/CMakeLists.txt)
- [deps/first/DynamicOutput/include/DynamicOutput/Macros.hpp](deps/first/DynamicOutput/include/DynamicOutput/Macros.hpp)
- [deps/first/DynamicOutput/include/DynamicOutput/Output.hpp](deps/first/DynamicOutput/include/DynamicOutput/Output.hpp)
- [deps/first/DynamicOutput/include/DynamicOutput/OutputDevice.hpp](deps/first/DynamicOutput/include/DynamicOutput/OutputDevice.hpp)
- [deps/first/DynamicOutput/include/DynamicOutput/TestDevice.hpp](deps/first/DynamicOutput/include/DynamicOutput/TestDevice.hpp)
- [deps/first/DynamicOutput/src/DebugConsoleDevice.cpp](deps/first/DynamicOutput/src/DebugConsoleDevice.cpp)
- [deps/first/DynamicOutput/src/OutputDevice.cpp](deps/first/DynamicOutput/src/OutputDevice.cpp)
- [deps/first/File/include/File/Enums.hpp](deps/first/File/include/File/Enums.hpp)
- [deps/first/File/include/File/FileDef.hpp](deps/first/File/include/File/FileDef.hpp)
- [deps/first/File/include/File/FileType/LinuxFile.hpp](deps/first/File/include/File/FileType/LinuxFile.hpp)
- [deps/first/File/include/File/FileType/WinFile.hpp](deps/first/File/include/File/FileType/WinFile.hpp)
- [deps/first/File/src/FileType/WinFile.cpp](deps/first/File/src/FileType/WinFile.cpp)
- [deps/first/Helpers/CMakeLists.txt](deps/first/Helpers/CMakeLists.txt)
- [deps/first/Helpers/include/Helpers/Debug.hpp](deps/first/Helpers/include/Helpers/Debug.hpp)
- [deps/first/Helpers/include/Helpers/Time.hpp](deps/first/Helpers/include/Helpers/Time.hpp)
- [deps/first/Helpers/src/Debug.cpp](deps/first/Helpers/src/Debug.cpp)
- [deps/first/Helpers/src/SysError.cpp](deps/first/Helpers/src/SysError.cpp)
- [deps/first/Helpers/src/Time.cpp](deps/first/Helpers/src/Time.cpp)
- [deps/first/Input/include/Input/Handler.hpp](deps/first/Input/include/Input/Handler.hpp)
- [deps/first/Input/include/Input/KeyDef.hpp](deps/first/Input/include/Input/KeyDef.hpp)
- [deps/first/Input/include/Input/Platform/GLFW3InputSource.hpp](deps/first/Input/include/Input/Platform/GLFW3InputSource.hpp)
- [deps/first/Input/include/Input/Platform/QueueInputSource.hpp](deps/first/Input/include/Input/Platform/QueueInputSource.hpp)
- [deps/first/Input/include/Input/Platform/Win32AsyncInputSource.hpp](deps/first/Input/include/Input/Platform/Win32AsyncInputSource.hpp)
- [deps/first/Input/src/Handler.cpp](deps/first/Input/src/Handler.cpp)
- [deps/first/Input/src/Platform/QueueInputSource.cpp](deps/first/Input/src/Platform/QueueInputSource.cpp)
- [deps/first/JSON/include/JSON/Common.hpp](deps/first/JSON/include/JSON/Common.hpp)
- [deps/first/JSON/include/JSON/Object.hpp](deps/first/JSON/include/JSON/Object.hpp)
- [deps/first/JSON/include/JSON/String.hpp](deps/first/JSON/include/JSON/String.hpp)
- [deps/first/JSON/include/JSON/Value.hpp](deps/first/JSON/include/JSON/Value.hpp)
- [deps/first/JSON/src/Array.cpp](deps/first/JSON/src/Array.cpp)
- [deps/first/Profiler/CMakeLists.txt](deps/first/Profiler/CMakeLists.txt)
- [deps/first/Profiler/deps/Tracy/CMakeLists.txt](deps/first/Profiler/deps/Tracy/CMakeLists.txt)
- [deps/first/Profiler/include/Profiler/Profiler.hpp](deps/first/Profiler/include/Profiler/Profiler.hpp)
- [deps/first/String/CMakeLists.txt](deps/first/String/CMakeLists.txt)
- [deps/first/String/include/String/StringType.hpp](deps/first/String/include/String/StringType.hpp)

</details>



## Purpose and Scope
The `deps/first` directory and related internal modules house UE4SS's first-party support libraries. These libraries provide cross-platform primitives, structured logging, file management, input routing, parsing, error handling, performance profiling, and crash telemetry. They are engineered to be modular, header-heavy or lightweight static libraries (`C++23`), minimizing external dependencies while guaranteeing predictable runtime performance inside high-frequency Unreal Engine game threads.

---

## 1. DynamicOutput Logging Subsystem
The DynamicOutput library (`deps/first/DynamicOutput`) manages text output streaming to multiple configurable destinations (consoles, files, IDE debuggers) with support for colors, format strings, and variable log levels.

### Key Classes and Architecture
- `RC::Output::OutputDevice` [deps/first/DynamicOutput/include/OutputDevice.hpp]() (base class for log sinks): Defines virtual interfaces for receiving formatted logs via `receive()` and `receive_with_optional_arg()` [deps/first/DynamicOutput/src/OutputDevice.cpp:18-28]().
- `RC::Output::DebugConsoleDevice` [deps/first/DynamicOutput/include/DebugConsoleDevice.hpp](): Implements console output handling, managing Windows virtual terminal sequence processing (`ENABLE_VIRTUAL_TERMINAL_PROCESSING`) [deps/first/DynamicOutput/src/DebugConsoleDevice.cpp:17-33]().
- `RC::Output::Targets` [deps/first/DynamicOutput/include/Output.hpp:106-193](): An RAII-based wrapper managing temporary or scoped sets of output devices.
- `RC::Output::DirectTargets` / `DefaultTargets` [deps/first/DynamicOutput/include/Output.hpp:87-102](): Manages static default logging sinks for application-wide logging.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        OutputClass["RC::Output::Targets"]
        BaseDevice["RC::Output::OutputDevice"]
        ConsoleDevice["RC::Output::DebugConsoleDevice"]
        MacroPrint["RC_DEVICE_PRINT_FUNC"]
    end

    subnl ["Natural Language Space"]
        UserCode["Mod or System Log Call"] -->| "sends text & color" | OutputClass
        OutputClass -->| "iterates targets" | BaseDevice
        BaseDevice <|-- ConsoleDevice
        ConsoleDevice -->| "invokes" | MacroPrint
        MacroPrint -->| "renders ansi/win32" | ConsoleOutput["System Console Sink"]
    end

    style subcode fill:#f9f,stroke:#333,stroke-width:2px
    style subnl fill:#bbf,stroke:#333,stroke-width:2px
```
*Diagram 1: DynamicOutput subsystem mapping log routing from `RC::Output::Targets` to concrete implementations like `RC::Output::DebugConsoleDevice`.*

Sources: `deps/first/DynamicOutput/include/OutputDevice.hpp`, `deps/first/DynamicOutput/src/OutputDevice.cpp`, `deps/first/DynamicOutput/src/DebugConsoleDevice.cpp`, `deps/first/DynamicOutput/include/Output.hpp`.

---

## 2. File I/O Subsystem
The File library (`deps/first/File`) abstracts operating-system-specific file descriptors and provides high-performance file operations, memory-mapped file access, and identifying property serialization.

### Implementation and Serialization
- `RC::File::WinFile` [deps/first/File/include/File/FileType/WinFile.hpp]() / `LinuxFile`: Platform-specific concrete file handlers. `WinFile` wraps Win32 file handles (`HANDLE`), supporting native creation, validation, and deletion via `DeleteFileW` [deps/first/File/src/FileType/WinFile.cpp:31-49]().
- **Identifying Properties Serialization**: `WinFile::serialize_identifying_properties()` extracts volume serial numbers, file indices, creation times, last write times, and file sizes using `GetFileInformationByHandle` to securely cache and verify file integrity on disk [deps/first/File/src/FileType/WinFile.cpp:112-147]().

Sources: `deps/first/File/include/File/FileType/WinFile.hpp`, `deps/first/File/src/FileType/WinFile.cpp`.

---

## 3. Input Handling Subsystem
The Input library (`deps/first/Input`) provides platform-agnostic key capture, modifier tracking, and callback dispatching for hotkeys, console menus, and ImGui overlays.

### Key Classes and Data Structures
- `RC::Input::Handler` [deps/first/Input/include/Input/Handler.hpp:45-104](): Core input coordinator managing subscribed keys, processing events via `process_event()`, and storing callback bindings.
- `RC::Input::Key` [deps/first/Input/include/Input/KeyDef.hpp:15-238](): Enumeration of standard virtual keys covering mouse inputs, ASCII alphanumeric keys, function keys, and media controls.
- `RC::Input::KeyData` [deps/first/Input/include/Input/Handler.hpp:26-34](): Struct storing required modifier keys, callback functions (`EventCallbackCallable`), custom user data pointers, and key-state flags (`is_down`).

Sources: `deps/first/Input/include/Input/Handler.hpp`, `deps/first/Input/include/Input/KeyDef.hpp`.

---

## 4. JSON and Parsing Utilities
The JSON library (`deps/first/JSON`) implements an internal typed DOM for parsing, manipulating, and serializing JSON files and configuration documents.

### Hierarchy and Value Types
- `RC::JSON::Value` [deps/first/JSON/include/JSON/Value.hpp](): Base polymorphic class for all JSON types (Object, Array, String, Number, Boolean, Null).
- `RC::JSON::String` [deps/first/JSON/include/JSON/String.hpp:11-40](): Represents string values, extending `Value` and wrapping `StringType` [deps/first/JSON/include/JSON/String.hpp:17]().
- `RC::JSON::Object` and `Array` [deps/first/JSON/src/Array.cpp](): Provide key-value maps and indexed lists respectively, supporting serialization back to string format.

Sources: `deps/first/JSON/include/JSON/String.hpp`, `deps/first/JSON/include/JSON/Value.hpp`, `deps/first/JSON/src/Array.cpp`.

---

## 5. Helpers Library
The Helpers library (`deps/first/Helpers`) collects utility functions utilized across all core modules.

### Modules
- **SysError** (`deps/first/Helpers/src/SysError.cpp`): Wraps operating system error codes into human-readable strings.
- **Time** (`deps/first/Helpers/src/Time.cpp`): High-precision clock utilities and timestamp string formatters used by logging and crash dumping.
- **Casting & Debug** (`deps/first/Helpers/src/Casting.cpp`, `deps/first/Helpers/src/Debug.cpp`): Safe type casting macros and assertion helpers.

Sources: `deps/first/Helpers/CMakeLists.txt`, `deps/first/Helpers/src/SysError.cpp`, `deps/first/Helpers/src/Time.cpp`, `deps/first/Helpers/src/Debug.cpp`.

---

## 6. Profiler Integration
The Profiler library (`deps/first/Profiler`) offers a unified abstraction layer over commercial and open-source profiling backends.

### Flavors and Macros
- Controlled via the `RC_PROFILER_FLAVOR` CMake option (`Tracy`, `Superluminal`, or `None`) [deps/first/Profiler/CMakeLists.txt:10-14]().
- Provides lightweight instrumentation macros in `Profiler.hpp` [deps/first/Profiler/include/Profiler/Profiler.hpp]() such as `ProfilerScope()`, `ProfilerFrameMark()`, and `ProfilerSetThreadName()`. When profiling is disabled (`None`), these macros compile away completely.

Sources: `deps/first/Profiler/CMakeLists.txt`, `deps/first/Profiler/include/Profiler/Profiler.hpp`.

---

## 7. Crash Dumper System
The crash dumping mechanism (`UE4SS/src/CrashDumper.cpp`) captures unhandled exceptions and writes full or mini debug dumps to disk using Win32 DbgHelp routines.

### Implementation Details
- `RC::CrashDumper::enable()` configures `SetUnhandledExceptionFilter` to intercept fatal application faults [UE4SS/src/CrashDumper.cpp:84-96]().
- `ExceptionHandler()` constructs a timestamped crash dump path (`crash_YYYY_MM_DD_HH_MM_SS.dmp`), opens a file handle via `CreateFileW`, and invokes `MiniDumpWriteDump` with extended flags (`MiniDumpNormal`, `MiniDumpWithThreadInfo`, `MiniDumpWithAvxXStateContext`) [UE4SS/src/CrashDumper.cpp:27-67]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        Filter["RC::ExceptionHandler"]
        WinApiDump["MiniDumpWriteDump"]
        CrashClass["RC::CrashDumper"]
    end

    subnl ["Natural Language Space"]
        FatalException["Unhandled Win32 Exception"] -->| "triggers callback" | CrashClass
        CrashClass -->| "invokes" | Filter
        Filter -->| "gathers thread & process info" | WinApiDump
        WinApiDump -->| "writes dump file" | DiskFile["crash_YYYY_MM_DD.dmp"]
    end

    style subcode fill:#f9f,stroke:#333,stroke-width:2px
    style subnl fill:#bbf,stroke:#333,stroke-width:2px
```
*Diagram 2: Crash Dumper lifecycle showing interception via `RC::CrashDumper` and file generation via `MiniDumpWriteDump`.*

Sources: `UE4SS/src/CrashDumper.cpp`, `UE4SS/include/CrashDumper.hpp`.

---

# Page: Unreal Engine Integration

# Unreal Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/UE4SSProgram.hpp](UE4SS/include/UE4SSProgram.hpp)
- [UE4SS/src/UE4SSProgram.cpp](UE4SS/src/UE4SSProgram.cpp)
- [deps/first/patternsleuth_bind/src/lib.rs](deps/first/patternsleuth_bind/src/lib.rs)

</details>



UE4SS integrates with Unreal Engine through a layered architecture that operates entirely at runtime without requiring source code access. The integration establishes access to engine internals through memory scanning, wraps Unreal objects for script access, and intercepts function execution.

## Integration Architecture

The integration system consists of four primary layers working together to bridge Lua scripts to Unreal Engine's C++ runtime:

**Integration Layer Stack:**

```mermaid
graph TB
    subgraph LuaScript["Lua Script Layer"]
        LuaMod["Lua Mod Scripts<br/>'main.lua' files"]
    end
    
    subgraph LuaBridge["Lua-C++ Bridge (RC::LuaType namespace)"]
        LuaUObjectClass["LuaType::ObjectBase wrapper"]
        PropertyPushers["handle_unreal_property_value<br/>Type conversion logic"]
        CallUFunction["call_ufunction_from_lua<br/>Function dispatcher"]
    end
    
    subgraph CoreRuntime["UE4SS Core Runtime"]
        Signatures["SignatureContainer<br/>Pattern definitions"]
        ObjectTracking["s_lua_unreal_objects<br/>Object lifetime tracking"]
        DeleteListener["FLuaObjectDeleteListener<br/>NotifyUObjectDeleted"]
    end
    
    subgraph PatternScan["Pattern Resolution Layer"]
        SinglePass["SinglePassScanner<br/>AOB memory search"]
        PatternsleuthRust["patternsleuth_bind<br/>PDB symbol resolver"]
        LuaOverrides["UE4SS_Signatures/*.lua<br/>Game-specific patterns"]
    end
    
    subgraph UnrealEngine["Unreal Engine Runtime"]
        GUObjectArray["GUObjectArray<br/>ChunkedFixedUObjectArray"]
        ProcessEvent["UObject::ProcessEvent<br/>Script VM entry point"]
        FNameToString["FName::ToString<br/>Name table access"]
        GMalloc["GMalloc<br/>Memory allocator"]
    end
    
    LuaMod --> LuaUObjectClass
    LuaUObjectClass --> PropertyPushers
    LuaUObjectClass --> CallUFunction
    
    PropertyPushers --> ObjectTracking
    CallUFunction --> ProcessEvent
    
    ObjectTracking --> GUObjectArray
    DeleteListener --> ObjectTracking
    
    Signatures --> SinglePass
    Signatures --> PatternsleuthRust
    Signatures --> LuaOverrides
    
    SinglePass --> GUObjectArray
    PatternsleuthRust --> FNameToString
    LuaOverrides --> GMalloc
```

**Layer Responsibilities:**

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| Lua Script | User-facing modding API | `RegisterHook()`, `StaticFindObject()`, `FText()` |
| Lua-C++ Bridge | Type marshalling between Lua and C++ | `LuaType::ObjectBase`, `UScriptStruct::handle_unreal_property_value` |
| Core Runtime | Object tracking and hook management | `FLuaObjectDeleteListener`, `s_lua_unreal_objects` map |
| Pattern Resolution | Locating engine addresses at startup | `SinglePassScanner`, `patternsleuth_bind`, `scan_from_lua_script` |
| Unreal Engine | Target game's engine runtime | `GUObjectArray`, `ProcessEvent`, `FName` system, `GMalloc` |

Sources: [UE4SS/src/LuaType/LuaUObject.cpp:41-53](), [UE4SS/include/LuaType/LuaUObject.hpp:29-131](), [UE4SS/src/Signatures.cpp:33-121](), [UE4SS/src/LuaType/LuaUScriptStruct.cpp:168-176]()

## Integration Subsystems

This page provides an overview of the four major integration subsystems. Each subsystem is documented in detail in its respective child page.

### 4.1 Signature Scanning and Pattern Matching

The signature scanning system locates critical Unreal Engine structures and functions in the game's memory at runtime. It uses three resolution strategies: PDB-based symbol resolution via `patternsleuth_bind` (Rust), byte pattern scanning via `SinglePassScanner`, and game-specific Lua override scripts located in the `UE4SS_Signatures` directory. The system resolves addresses for `GUObjectArray`, `FName::ToString`, `GMalloc`, and other core engine symbols.

For details, see [Signature Scanning and Pattern Matching](#4.1).

Sources: [UE4SS/src/Signatures.cpp:123-150](), [deps/first/patternsleuth_bind/src/lib.rs:23-38](), [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:13-35]()

### 4.2 Lua-Unreal Object Bridge

The Lua-UObject bridge provides safe access to Unreal Engine objects from Lua scripts using the `LuaType::ObjectBase` template. The system maintains a parallel object tracking registry (`s_lua_unreal_objects`) that monitors object lifetimes through `FLuaObjectDeleteListener::NotifyUObjectDeleted`. When Lua code accesses an object, the system creates strongly-typed Lua userdata wrappers (e.g., `LuaType::UFunction`, `LuaType::UClass`) that check validity against the global map before access.

For details, see [Lua-Unreal Object Bridge](#4.2).

Sources: [UE4SS/src/LuaType/LuaUObject.cpp:43-77](), [UE4SS/include/LuaType/LuaUObject.hpp:31-41](), [UE4SS/include/LuaType/LuaUObject.hpp:134-166]()

### 4.3 Property Value Pusher System

The property value pusher system handles bidirectional type conversion between Unreal Engine properties and Lua values. In complex types like `UScriptStruct`, the system dispatches property access through `handle_unreal_property_value`, which resolves `FProperty` offsets and converts data based on the property's class. Custom properties can also be registered and managed via the `LuaCustomProperty::PropertyList` system.

For details, see [Property Value Pusher System](#4.3).

Sources: [UE4SS/src/LuaType/LuaUScriptStruct.cpp:168-176](), [UE4SS/src/LuaType/LuaCustomProperty.cpp:19-22](), [UE4SS/src/LuaType/LuaCustomProperty.cpp:78-92]()

### 4.4 UFunction Call and Hook System

The UFunction call system enables Lua scripts to invoke Unreal functions through `call_ufunction_from_lua()`. When Lua calls a function, the system validates the `calling_context`, iterates the function's parameters using `Unreal::TFieldRange<Unreal::FProperty>`, populates a data buffer with converted Lua values, and prepares to handle return values and out-parameters before invoking the engine's function execution logic.

For details, see [UFunction Call and Hook System](#4.4).

Sources: [UE4SS/src/LuaType/LuaUObject.cpp:79-158](), [UE4SS/include/LuaType/LuaUObject.hpp:43-43]()

## Runtime Engine Access

Once pattern scanning completes, UE4SS establishes access to the Unreal Engine runtime through the resolved addresses. These addresses provide entry points to core engine systems that remain constant throughout the game's execution.

### Engine Runtime Access Points

**Resolved Address Usage:**

```mermaid
graph TB
    subgraph ResolvedAddresses["Resolved Static Addresses"]
        GUObjectArrayAddr["Unreal::UObjectArray::SetupGUObjectArrayAddress<br/>Global Object Array"]
        FNameToStringAddr["FNameToString<br/>Name Resolution"]
        GMallocAddr["GMalloc<br/>FMemory::Malloc"]
        StaticConstructAddr["StaticConstructObjectInternal<br/>Object Creation"]
    end
    
    subgraph RuntimeOperations["Runtime Operations"]
        FindObject["UObjectGlobals::FindObject<br/>Search by name"]
        FindAllOf["UObjectGlobals::FindAllOf<br/>Search by class"]
        NameToString["FName::ToString<br/>Name resolution"]
        AllocMemory["FMemory::Malloc<br/>Memory allocation"]
        CreateObject["StaticConstructObject<br/>New UObject instance"]
    end
    
    subgraph LuaAPI["Lua API Exposure"]
        StaticFindObject["StaticFindObject<br/>Lua global function"]
        RegisterHook["RegisterHook<br/>Function interception"]
        ExecuteInGameThread["ExecuteInGameThread<br/>Thread-safe execution"]
    end
    
    GUObjectArrayAddr --> FindObject
    GUObjectArrayAddr --> FindAllOf
    FNameToStringAddr --> NameToString
    GMallocAddr --> AllocMemory
    StaticConstructAddr --> CreateObject
    
    FindObject --> StaticFindObject
    CreateObject --> StaticFindObject
```

**Critical Engine Systems:**

| Engine System | Access Method | Usage |
|---------------|---------------|-------|
| Object Registry | `GUObjectArray` | Enumerate all UObjects, find by name/class |
| Name Table | `FName::ToString` | Convert `FName` to string for display/comparison |
| Memory Allocator | `GMalloc` | Direct memory allocation via `FMemory` |
| Script VM | `GNatives` | Access to engine native function table |

Sources: [UE4SS/src/Signatures.cpp:125-147](), [UE4SS/src/LuaLibrary.cpp:143-147](), [deps/first/patternsleuth_bind/src/lib.rs:91-103]()

## UFunction Call System

UE4SS enables Lua scripts to call Unreal functions through the `call_ufunction_from_lua()` dispatcher, which bridges Lua stack arguments to Unreal's native parameter buffers.

### Function Call Dispatch Flow

**UFunction Call from Lua:**

```mermaid
flowchart TD
    LuaCall["Lua: my_object:MyFunction(param1, param2)"] --> CallMeta["__call metamethod triggered"]
    
    CallMeta --> CallDispatcher["call_ufunction_from_lua(lua)<br/>LuaUObject.cpp:79"]
    CallDispatcher --> ExtractUserdata["lua.get_userdata&lt;LuaType::UFunction&gt;()"]
    
    ExtractUserdata --> CheckFirstUD{"First userdata<br/>is UFunction?"}
    CheckFirstUD -->|Yes| ExtractContext["calling_context = lua_object.get_base()"]
    CheckFirstUD -->|No| SecondUD["calling_context = first userdata<br/>func = second userdata"]
    
    ExtractContext --> ValidateInputs{"func && calling_context<br/>both valid?"}
    SecondUD --> ValidateInputs
    ValidateInputs -->|No| ThrowError["lua.throw_error()"]
    ValidateInputs -->|Yes| GetFuncInfo["func->GetNumParms()<br/>func->GetReturnValueOffset()"]
    
    GetFuncInfo --> IterateParams["TFieldRange&lt;FProperty&gt;(func)"]
    
    IterateParams --> ParamLoop["For each FProperty* param_next"]
    ParamLoop --> CheckParmFlag{"HasAnyPropertyFlags<br/>(CPF_Parm)?"}
    CheckParmFlag -->|No| SkipParam["continue"]
    CheckParmFlag -->|Yes| GetOffset["int32_t offset = param_next->GetOffset_Internal()"]
    
    GetOffset --> IsReturnValue{"offset ==<br/>return_value_offset?"}
    IsReturnValue -->|Yes| StoreReturnInfo["Store return_value_property"]
    IsReturnValue -->|No| ProcessRegularParam["Convert Lua value to buffer"]
    
    ProcessRegularParam --> NextParam{"More parameters?"}
    StoreReturnInfo --> NextParam
    SkipParam --> NextParam
    NextParam -->|No| InvokeEngine["Invoke Unreal Engine Logic"]
```

Sources: [UE4SS/src/LuaType/LuaUObject.cpp:79-180]()

---

# Page: Signature Scanning and Pattern Matching

# Signature Scanning and Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [UE4SS/include/ExceptionHandling.hpp](UE4SS/include/ExceptionHandling.hpp)
- [UE4SS/include/GUI/Profilers.hpp](UE4SS/include/GUI/Profilers.hpp)
- [UE4SS/include/UE4SSRuntime.hpp](UE4SS/include/UE4SSRuntime.hpp)
- [UE4SS/src/GUI/Profilers.cpp](UE4SS/src/GUI/Profilers.cpp)
- [UE4SS/src/Signatures.cpp](UE4SS/src/Signatures.cpp)
- [UE4SS/src/UE4SSRuntime.cpp](UE4SS/src/UE4SSRuntime.cpp)
- [UE4SS/src/main_ue4ss_rewritten.cpp](UE4SS/src/main_ue4ss_rewritten.cpp)
- [UE4SS/xmake.lua](UE4SS/xmake.lua)
- [cmake/modules/ProjectConfig.cmake](cmake/modules/ProjectConfig.cmake)
- [deps/first/SinglePassSigScanner/include/SigScanner/SinglePassSigScanner.hpp](deps/first/SinglePassSigScanner/include/SigScanner/SinglePassSigScanner.hpp)
- [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp](deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp)
- [deps/first/patternsleuth_bind/Cargo.lock](deps/first/patternsleuth_bind/Cargo.lock)
- [deps/first/patternsleuth_bind/Cargo.toml](deps/first/patternsleuth_bind/Cargo.toml)
- [deps/first/patternsleuth_bind/xmake.lua](deps/first/patternsleuth_bind/xmake.lua)
- [deps/first/xmake.lua](deps/first/xmake.lua)
- [tools/xmakescripts/modules/cargo/cargo_helpers.lua](tools/xmakescripts/modules/cargo/cargo_helpers.lua)
- [tools/xmakescripts/rules/rust_rules.lua](tools/xmakescripts/rules/rust_rules.lua)
- [xmake.lua](xmake.lua)

</details>



This page documents the pattern scanning system within UE4SS, including the Rust-based `patternsleuth_bind` library, Array of Bytes (AOB) scanning via `SinglePassScanner`, Lua-based signature overrides, and how engine functions and structures are dynamically located at runtime across different Unreal Engine versions.

---

## 1. Purpose and Architecture

UE4SS uses dynamic signature scanning to locate critical Unreal Engine functions, global variables, and data structure offsets in a game's executable and loaded modules at runtime. Because different games and engine versions compile code to varying memory addresses, hardcoded offsets are unviable. The pattern scanner searches memory sections for distinctive byte sequences (signatures/AOBs) or applies pattern matching heuristics via Rust libraries.

```mermaid
graph TB
    subgraph "RustLibrarySpace"
        PSLeuth["patternsleuth_crate"]
        PSBind["patternsleuth_bind<br/>(deps/first/patternsleuth_bind/src/lib.rs)"]
    end
    
    subgraph "CppLayerSpace"
        SigScanner["SinglePassScanner<br/>(SinglePassSigScanner.cpp)"]
        UnrealInit["UnrealInitializer::SetupUnrealModules()"]
        LuaScan["scan_from_lua_script<br/>(UE4SS/src/Signatures.cpp)"]
    end
    
    subgraph "ConfigurationSpace"
        Settings["SettingsManager<br/>(UE4SS-settings.ini)"]
        LuaSigs["UE4SS_Signatures/*.lua<br/>(Lua Scan Overrides)"]
    end
    
    subgraph "MemorySpace"
        MainExe["ScanTarget::MainExe"]
        CoreUObj["ScanTarget::CoreUObject"]
        EngineCore["ScanTarget::Engine"]
    end
    
    Settings --> SigScanner
    LuaSigs --> LuaScan
    PSLeuth --> PSBind
    PSBind --> UnrealInit
    SigScanner --> UnrealInit
    LuaScan --> UnrealInit
    UnrealInit --> MainExe
    UnrealInit --> CoreUObj
    UnrealInit --> EngineCore
```

**Diagram: Pattern Scanning System Architecture**

Sources: [deps/first/patternsleuth_bind/src/lib.rs:5-38](), [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:18-21](), [UE4SS/src/Signatures.cpp:33-121]()

---

## 2. Pattern Scanner Core (`patternsleuth_bind`)

The `patternsleuth_bind` library establishes a Rust-to-C Foreign Function Interface (FFI) layer enabling UE4SS to leverage the high-performance `patternsleuth` Rust crate. It maps engine symbols to their respective resolvers.

### Symbol Resolution Mapping

| Symbol Name | Rust Resolver Entity | Lua Override File |
|-------------|----------------------|-------------------|
| `GUObjectArray` | `guobject_array: GUObjectArray` | `GUObjectArray.lua` |
| `FName::ToString` | `fname_tostring: FNameToString` | `FName_ToString.lua` |
| `FName::FName(wchar_t*)` | `fname_ctor_wchar: FNameCtorWchar` | `FName_Constructor.lua` |
| `GMalloc` | `gmalloc: GMalloc` | `GMalloc.lua` |
| `StaticConstructObject_Internal` | `static_construct_object_internal: StaticConstructObjectInternal` | `StaticConstructObject.lua` |
| `GNatives` | `gnatives: GNatives` | `GNatives.lua` |
| `UGameEngine::Tick` | `gameengine_tick: UGameEngineTick` | `GameEngineTick.lua` |
| `ConsoleManagerSingleton` | `console_manager_singleton: ConsoleManagerSingleton` | `ConsoleManager.lua` |

Sources: [deps/first/patternsleuth_bind/src/lib.rs:23-38](), [deps/first/patternsleuth_bind/src/lib.rs:171-217]()

### FFI Entry Point

The primary entry point invoked by C++ code is `ps_scan`, which takes a configuration and logging context `PsCtx` and populates `PsScanResults`.

```rust
#[no_mangle]
pub extern "C" fn ps_scan(ctx: &PsCtx, results: &mut PsScanResults) -> bool {
    if let Err(_err) = ps_scan_internal(ctx, results) {
        warning!(ctx, "Scan failed\n");
        false
    } else {
        true
    }
}
```

Sources: [deps/first/patternsleuth_bind/src/lib.rs:50-57](), [deps/first/patternsleuth_bind/src/lib.rs:91-103]()

---

## 3. Lua-Based Signature Overrides

When built-in signatures fail or need customization for a specific game build, UE4SS processes custom Lua scripts located in `UE4SS_Signatures/`. This execution is coordinated by `scan_from_lua_script` in `UE4SS/src/Signatures.cpp`.

```mermaid
graph TD
    Start["UnrealInitializer::Config::ScanOverrides"] --> LoadScript["scan_from_lua_script(path)"]
    LoadScript --> NewState["LuaMadeSimple::new_state()"]
    NewState --> RegFuncs["Register 'Print', 'DerefToInt32', 'LoadExport'"]
    RegFuncs --> ExecFile["lua.execute_file()"]
    
    ExecFile --> CheckGlobal{"Has 'Register' and 'OnMatchFound'?"}
    CheckGlobal -->|Yes| CallRegister["Call Register() -> Get AOB String"]
    CheckGlobal -->|No| ReturnDirect["Return address if script returned integer"]
    
    CallRegister --> EmplaceSig["Emplace SignatureContainer"]
    EmplaceSig --> Scanner["SinglePassScanner finds match"]
    Scanner --> CallMatch["Call OnMatchFound(address)"]
    CallMatch --> Success["Update found address in Engine"]
```

**Diagram: Lua Signature Override Flow**

Sources: [UE4SS/src/Signatures.cpp:33-48](), [UE4SS/src/Signatures.cpp:64-101](), [UE4SS/src/Signatures.cpp:123-145]()

### Scripting API Helpers for Signatures
- `DerefToInt32(address)`: Safely dereferences a pointer to a 32-bit integer, used for retrieving relative offsets (e.g., branch/call targets) [UE4SS/src/Signatures.cpp:44]().
- `LoadExport(symbol_name)`: Resolves an exported symbol address from game binaries [UE4SS/src/Signatures.cpp:46]().

Sources: [UE4SS/src/Signatures.cpp:34-122](), [UE4SS/src/Signatures.cpp:124-138]()

---

## 4. Module Scanning and Target Selection

The `SinglePassScanner` scans specific memory regions depending on whether the game is monolithic or modular. It targets modules defined via `ScanTarget`:

| ScanTarget | Target Module | Source |
|------------|--------------|--------|
| `MainExe` | Game Executable | [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:40-41]() |
| `Core` | `Core.dll` | [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:102-103]() |
| `CoreUObject` | `CoreUObject.dll` | [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:104-105]() |
| `Engine` | `Engine.dll` | [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:112-113]() |

Module base addresses and image sizes are cataloged in `SigScannerStaticData::m_modules_info`.

Sources: [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:15-41](), [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:102-113]()

---

## 5. Multi-threading and Performance

`SinglePassScanner` implements concurrent scanning blocks to optimize throughput over large binaries:
- `m_num_threads`: Controls worker thread allocations (default: `8`) [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:18]().
- `m_multithreading_module_size_threshold`: Minimum byte size (`0x1000000` / 16MB) required before triggering multi-threaded scanning [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:20]().
- `m_scanner_mutex`: Serializes match reporting across background threads [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:21]().

Sources: [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:18-21]()

---

## 6. Engine Version Detection and Runtime Checks

The scanner queries the `engine_version` resolver to inspect target version metadata, configuring layout offsets for structs like `FName` and `UObjectArray`. Runtime availability of core features can also be verified through `UE4SSRuntime`:

```cpp
bool tickReady = RC::UE4SSRuntime::IsEngineTickAvailable();
bool processEventReady = RC::UE4SSRuntime::IsProcessEventAvailable();
```

Sources: [deps/first/patternsleuth_bind/src/lib.rs:154-170](), [UE4SS/include/UE4SSRuntime.hpp:19-58](), [UE4SS/src/UE4SSRuntime.cpp:11-30]()

---

# Page: Lua-Unreal Object Bridge

# Lua-Unreal Object Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/GUI/Console.hpp](UE4SS/include/GUI/Console.hpp)
- [UE4SS/include/LuaType/LuaCustomProperty.hpp](UE4SS/include/LuaType/LuaCustomProperty.hpp)
- [UE4SS/include/LuaType/LuaFString.hpp](UE4SS/include/LuaType/LuaFString.hpp)
- [UE4SS/include/LuaType/LuaUObject.hpp](UE4SS/include/LuaType/LuaUObject.hpp)
- [UE4SS/include/LuaType/LuaUScriptStruct.hpp](UE4SS/include/LuaType/LuaUScriptStruct.hpp)
- [UE4SS/include/LuaType/LuaUnrealString.hpp](UE4SS/include/LuaType/LuaUnrealString.hpp)
- [UE4SS/src/LuaType/LuaCustomProperty.cpp](UE4SS/src/LuaType/LuaCustomProperty.cpp)
- [UE4SS/src/LuaType/LuaFSoftObjectPath.cpp](UE4SS/src/LuaType/LuaFSoftObjectPath.cpp)
- [UE4SS/src/LuaType/LuaUObject.cpp](UE4SS/src/LuaType/LuaUObject.cpp)
- [UE4SS/src/LuaType/LuaUScriptStruct.cpp](UE4SS/src/LuaType/LuaUScriptStruct.cpp)
- [deps/first/Helpers/include/Helpers/String.hpp](deps/first/Helpers/include/Helpers/String.hpp)
- [deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaMadeSimple.hpp](deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaMadeSimple.hpp)
- [deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp](deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp)
- [deps/first/LuaMadeSimple/src/LuaMadeSimple.cpp](deps/first/LuaMadeSimple/src/LuaMadeSimple.cpp)

</details>



## Purpose and Scope

The Lua-Unreal Object Bridge is the core type system located in `[UE4SS/include/LuaType/LuaUObject.hpp]()` and `[UE4SS/src/LuaType/LuaUObject.cpp]()` that enables Lua scripts to interact with Unreal Engine's object model. It provides bidirectional type conversion between Lua and C++, handles property access and modification via metamethods, enables `UFunction` invocation from Lua (`call_ufunction_from_lua`), and manages the lifecycle of Lua-wrapped `UObjects` using deletion listeners.

---

## Architecture Overview

The bridge connects the Lua scripting layer to Unreal Engine's reflection and object systems using template abstractions defined in `[UE4SS/include/LuaType/LuaUObject.hpp]()` and `[deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp]()`.

Title: Bridge Subsystem Interaction
```mermaid
graph TB
    subgraph "Lua Script Layer"
        LuaCode["Lua Mod Scripts"]
    end
    
    subgraph "RC::LuaType Namespace"
        AutoConstruct["auto_construct_object<br/>Type Router"]
        ObjectBase["RC::LuaType::ObjectBase<br/>RemoteObject / LocalObject"]
        Metamethods["RC::LuaMadeSimple::Lua::MetaMethods<br/>__index, __newindex, __call"]
    end
    
    subgraph "Property and Function Routing"
        CustomProp["RC::LuaType::LuaCustomProperty::PropertyList"]
        CallUFunc["RC::LuaType::call_ufunction_from_lua"]
    end
    
    subgraph "Object Lifecycle"
        GlobalMap["s_lua_unreal_objects<br/>Tracked Object Hashes"]
        DeleteListener["RC::LuaType::FLuaObjectDeleteListener<br/>FUObjectDeleteListener"]
    end
    
    subgraph "Unreal Engine"
        UObjectSystem["Unreal::UObject<br/>Unreal::FProperty<br/>Unreal::UFunction"]
    end
    
    LuaCode --> AutoConstruct
    LuaCode --> Metamethods
    
    AutoConstruct --> ObjectBase
    ObjectBase --> Metamethods
    
    Metamethods --> CustomProp
    CustomProp --> UObjectSystem
    
    Metamethods --> CallUFunc
    CallUFunc --> UObjectSystem
    
    AutoConstruct --> GlobalMap
    UObjectSystem --> DeleteListener
    DeleteListener --> GlobalMap
```
**Sources:** [UE4SS/src/LuaType/LuaUObject.cpp:43-77](), [UE4SS/include/LuaType/LuaUObject.hpp:31-52](), [UE4SS/src/LuaType/LuaUObject.cpp:79-327]()

---

## Object Type Routing System

### auto_construct_object Function

The `auto_construct_object()` function acts as the central routing mechanism that inspects a runtime `Unreal::UObject` pointer and instantiates the correct derived wrapper class within the Lua state `[UE4SS/include/LuaType/LuaUObject.hpp]()`.

Title: auto_construct_object Type Routing Pipeline
```mermaid
graph TD
    Start["auto_construct_object(lua, unreal_object)"]
    CheckNull{"unreal_object == nullptr?"}
    CheckUFunc{"unreal_object->IsA<Unreal::UFunction>()?"}
    CheckUClass{"unreal_object->IsA<Unreal::UClass>()?"}
    CheckUScriptStruct{"unreal_object->IsA<Unreal::UScriptStruct>()?"}
    CheckUDataTable{"unreal_object->IsA<Unreal::UDataTable>()?"}
    CheckUStruct{"unreal_object->IsA<Unreal::UStruct>()?"}
    CheckUEnum{"unreal_object->IsA<Unreal::UEnum>()?"}
    CheckUWorld{"unreal_object->IsA<Unreal::UWorld>()?"}
    CheckAActor{"unreal_object->IsA<Unreal::AActor>()?"}
    
    ConstructEmpty["RC::LuaType::UObject::construct"]
    ConstructUFunc["RC::LuaType::UFunction::construct"]
    ConstructUClass["RC::LuaType::UClass::construct"]
    ConstructScriptStruct["RC::LuaType::UScriptStruct::construct"]
    ConstructUDataTable["RC::LuaType::UDataTable::construct"]
    ConstructUStruct["RC::LuaType::UStruct::construct"]
    ConstructUEnum["RC::LuaType::UEnum::construct"]
    ConstructUWorld["RC::LuaType::UWorld::construct"]
    ConstructAActor["RC::LuaType::AActor::construct"]
    ConstructUObject["RC::LuaType::UObject::construct"]
    
    Start --> CheckNull
    CheckNull -->|Yes| ConstructEmpty
    CheckNull -->|No| CheckUFunc
    CheckUFunc -->|Yes| ConstructUFunc
    CheckUFunc -->|No| CheckUClass
    CheckUClass -->|Yes| ConstructUClass
    CheckUClass -->|No| CheckUScriptStruct
    CheckUScriptStruct -->|Yes| ConstructScriptStruct
    CheckUScriptStruct -->|No| CheckUDataTable
    CheckUDataTable -->|Yes| ConstructUDataTable
    CheckUDataTable -->|No| CheckUStruct
    CheckUStruct -->|Yes| ConstructUStruct
    CheckUStruct -->|No| CheckUEnum
    CheckUEnum -->|Yes| ConstructUEnum
    CheckUEnum -->|No| CheckUWorld
    CheckUWorld -->|Yes| ConstructUWorld
    CheckUWorld -->|No| CheckAActor
    CheckAActor -->|Yes| ConstructAActor
    CheckAActor -->|No| ConstructUObject
```

| Priority | Type Check | Constructor Method | Lua Type Wrapper |
|----------|-----------|--------------------|------------------|
| 1 | `nullptr` | `RC::LuaType::UObject::construct` | Empty object wrapper |
| 2 | `Unreal::UFunction` | `RC::LuaType::UFunction::construct` | `UFunction` |
| 3 | `Unreal::UClass` | `RC::LuaType::UClass::construct` | `UClass` |
| 4 | `Unreal::UScriptStruct` | `RC::LuaType::UScriptStruct::construct` | `UScriptStruct` |
| 5 | `Unreal::UDataTable` | `RC::LuaType::UDataTable::construct` | `UDataTable` |
| 6 | `Unreal::UStruct` | `RC::LuaType::UStruct::construct` | `UStruct` |
| 7 | `Unreal::UEnum` | `RC::LuaType::UEnum::construct` | `UEnum` |
| 8 | `Unreal::UWorld` | `RC::LuaType::UWorld::construct` | `UWorld` |
| 9 | `Unreal::AActor` | `RC::LuaType::AActor::construct` | `AActor` |
| 10 | Default | `RC::LuaType::UObject::construct` | `UObject` |

**Sources:** [UE4SS/include/LuaType/LuaUObject.hpp:344]()

---

## Object Base Templates

The bridge utilizes C++ class templates to structure Lua userdata metatables and handle memory ownership (`[UE4SS/include/LuaType/LuaUObject.hpp:46-52]()`, `[deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp:70-154]`).

Title: Bridge Template Class Hierarchy
```mermaid
graph TB
    BaseObject["RC::LuaMadeSimple::Type::BaseObject"]
    RemoteObject["RC::LuaMadeSimple::Type::RemoteObject<ObjectType><br/>Non-owning pointer storage"]
    LocalObject["RC::LuaMadeSimple::Type::LocalObject<ObjectType><br/>Owning value storage"]
    ObjectBase["RC::LuaType::ObjectBase<ObjectType, LuaObjectBase, ObjectName>"]
    
    UObject["RC::LuaType::UObject"]
    UScriptStruct["RC::LuaType::UScriptStruct"]
    
    BaseObject --> RemoteObject
    BaseObject --> LocalObject
    RemoteObject --> ObjectBase
    LocalObject --> ObjectBase
    ObjectBase --> UObject
    ObjectBase --> UScriptStruct
```

### Template Parameter Specifications

- **`ObjectType`**: The underlying C++ Unreal type (e.g., `Unreal::UObject`, `ScriptStructWrapper`) `[UE4SS/include/LuaType/LuaUObject.hpp:46-52]()`.
- **`LuaObjectBase`**: Base lifecycle policy template, either `RC::LuaMadeSimple::Type::RemoteObject` or `RC::LuaMadeSimple::Type::LocalObject` `[UE4SS/include/LuaType/LuaUObject.hpp:46-52]`, `[deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp:70-154]`.
- **`ObjectName`**: Struct implementing a static `ToString()` method returning the metatable name `[UE4SS/include/LuaType/LuaUObject.hpp:46-52]()`.

**Sources:** [UE4SS/include/LuaType/LuaUObject.hpp:46-204](), [deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp:70-154]()

---

## Property Value Pusher System

The property pusher subsystem facilitates marshalling between Lua values and C++ `Unreal::FProperty` memory layouts.

### PusherParams Structure

The `PusherParams` structure carries state across conversion routines `[UE4SS/include/LuaType/LuaUObject.hpp:222-251]`:

| Field | Type | Role |
|-------|------|------|
| `operation` | `RC::LuaMadeSimple::Type::Operation` | Identifies `Get`, `GetNonTrivialLocal`, `Set`, or `GetParam` |
| `lua` | `const RC::LuaMadeSimple::Lua&` | Reference to the active Lua state |
| `base` | `Unreal::UObject*` | Outer object owning or referencing the property |
| `data` | `void*` | Raw memory pointer to the property value |
| `property` | `Unreal::FProperty*` | Reflection metadata describing the property |
| `stored_at_index` | `int32_t` | Stack index for assignment operations |

**Operation Enum Values:** `[deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp:14-20]()`
- `Operation::Get`: Return a consumable representation to Lua.
- `Operation::GetNonTrivialLocal`: Convert non-trivial types (e.g., structs) into Lua-accessible tables/local objects.
- `Operation::Set`: Extract a value from Lua and write it into C++ property memory.
- `Operation::GetParam`: Package a property value as a function parameter container.

**Sources:** [UE4SS/include/LuaType/LuaUObject.hpp:222-329](), [deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp:14-20]()

---

## UFunction Call System

The `call_ufunction_from_lua()` function handles invocation of Unreal `UFunctions` from Lua scripts `[UE4SS/src/LuaType/LuaUObject.cpp:79]()`.

### Call Pipeline

Title: UFunction Execution Flow
```mermaid
sequenceDiagram
    participant Lua as Lua Script
    participant MetaCall as RC::LuaType::UFunction::__call
    participant CallUFunc as RC::LuaType::call_ufunction_from_lua
    participant Engine as Unreal::UObject::ProcessEvent
    
    Lua->>MetaCall: object:FunctionName(param1, param2)
    MetaCall->>CallUFunc: Process stack userdata
    CallUFunc->>CallUFunc: Validate parameter counts against UFunction
    
    loop Parameter Marshalling
        CallUFunc->>CallUFunc: Push property using Operation::Set
    end
    
    CallUFunc->>Engine: ProcessEvent(UFunction, ParamBuffer)
    Engine->>CallUFunc: Execution complete
    
    alt Return Value Present
        CallUFunc->>CallUFunc: Extract return offset using Operation::Get
        CallUFunc->>Lua: Push return value onto stack
    end
```

**Sources:** [UE4SS/src/LuaType/LuaUObject.cpp:79-327]()

---

## Object Lifecycle Management

To prevent dangling pointers when Unreal garbage collects objects, UE4SS tracks all Lua-wrapped instances `[UE4SS/src/LuaType/LuaUObject.cpp:43-45]()`.

### FLuaObjectDeleteListener

`RC::LuaType::FLuaObjectDeleteListener` inherits from `Unreal::FUObjectDeleteListener` to intercept deletions `[UE4SS/include/LuaType/LuaUObject.hpp:31-41]`:

- `NotifyUObjectDeleted`: Erases object hashes from `s_lua_unreal_objects` upon destruction `[UE4SS/src/LuaType/LuaUObject.cpp:74-77]()`.
- `add_to_global_unreal_objects_map`: Tracks newly allocated wrappers `[UE4SS/src/LuaType/LuaUObject.cpp:46-53]()`.
- `is_object_in_global_unreal_object_map`: Verifies object validity prior to executing member lookups `[UE4SS/src/LuaType/LuaUObject.cpp:67-71]()`.

**Sources:** [UE4SS/src/LuaType/LuaUObject.cpp:43-77](), [UE4SS/include/LuaType/LuaUObject.hpp:31-41]()

---

## Metamethods and Property Access

Object properties are resolved dynamically via `RC::LuaType::UScriptStruct::setup_metamethods()` and custom property registries `[UE4SS/src/LuaType/LuaUScriptStruct.cpp:56-67]`, `[UE4SS/src/LuaType/LuaCustomProperty.cpp:78-92]`.

**Sources:** [UE4SS/src/LuaType/LuaUScriptStruct.cpp:56-67](), [UE4SS/src/LuaType/LuaCustomProperty.cpp:78-92]()

---

# Page: Property Value Pusher System

# Property Value Pusher System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/GUI/Console.hpp](UE4SS/include/GUI/Console.hpp)
- [UE4SS/include/LuaType/LuaCustomProperty.hpp](UE4SS/include/LuaType/LuaCustomProperty.hpp)
- [UE4SS/include/LuaType/LuaUDataTable.hpp](UE4SS/include/LuaType/LuaUDataTable.hpp)
- [UE4SS/include/LuaType/LuaUObject.hpp](UE4SS/include/LuaType/LuaUObject.hpp)
- [UE4SS/include/LuaType/LuaUScriptStruct.hpp](UE4SS/include/LuaType/LuaUScriptStruct.hpp)
- [UE4SS/src/LuaType/LuaCustomProperty.cpp](UE4SS/src/LuaType/LuaCustomProperty.cpp)
- [UE4SS/src/LuaType/LuaTArray.cpp](UE4SS/src/LuaType/LuaTArray.cpp)
- [UE4SS/src/LuaType/LuaTMap.cpp](UE4SS/src/LuaType/LuaTMap.cpp)
- [UE4SS/src/LuaType/LuaTSet.cpp](UE4SS/src/LuaType/LuaTSet.cpp)
- [UE4SS/src/LuaType/LuaUDataTable.cpp](UE4SS/src/LuaType/LuaUDataTable.cpp)
- [UE4SS/src/LuaType/LuaUObject.cpp](UE4SS/src/LuaType/LuaUObject.cpp)
- [UE4SS/src/LuaType/LuaUScriptStruct.cpp](UE4SS/src/LuaType/LuaUScriptStruct.cpp)
- [deps/first/Helpers/include/Helpers/String.hpp](deps/first/Helpers/include/Helpers/String.hpp)
- [deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp](deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp)
- [docs/lua-api/classes/tmap.md](docs/lua-api/classes/tmap.md)
- [docs/lua-api/classes/tset.md](docs/lua-api/classes/tset.md)
- [docs/lua-api/classes/udatatable.md](docs/lua-api/classes/udatatable.md)

</details>



## Purpose and Scope

The Property Value Pusher System is the core type conversion mechanism that bridges Lua script values and Unreal Engine's reflection system. It provides bidirectional marshalling between Lua types (numbers, strings, tables, userdata) and Unreal property values (integers, objects, structs, arrays, etc.). This system enables Lua scripts to read and write `UObject` properties, call `UFunction`s with proper parameter marshalling, and work with complex Unreal data structures.

For information about the higher-level Lua-UObject bridge and object construction, see [4.2. Lua-Unreal Object Bridge](). For details on `UFunction` calling mechanics, see [4.4. UFunction Call and Hook System]().

Sources: [UE4SS/include/LuaType/LuaUObject.hpp:1-25](), [UE4SS/src/LuaType/LuaUObject.cpp:1-45]()

## Architecture Overview

The system is built around a central registry that maps Unreal property types to specialized conversion functions called "pushers."

### Property Value Pusher Registry

```mermaid
graph TB
    subgraph "LuaScriptSpace"
        LuaValue["Lua Value"]
    end
    
    subgraph "PusherSystemCore"
        Registry["StaticState::m_property_value_pushers"]
        PusherParams["PusherParams"]
        Operation["Operation Enum"]
    end
    
    subgraph "PropertyTypeHandlers"
        PushInt["push_intproperty"]
        PushObject["push_objectproperty"]
        PushStruct["push_structproperty"]
        PushArray["push_arrayproperty"]
        PushBool["push_boolproperty"]
        PushMap["push_mapproperty"]
        PushStr["push_strproperty"]
        PushEnum["push_enumproperty"]
        PushOther["Other Handlers"]
    end
    
    subgraph "UnrealEngineSpace"
        FProperty["FProperty"]
        PropertyData["void* data"]
        UObject["UObject*"]
    end
    
    LuaValue -->|Operation::Set| PusherParams
    PusherParams -->|Get| LuaValue
    
    PusherParams -->|Lookup| Registry
    Registry --> PushInt
    Registry --> PushObject
    Registry --> PushStruct
    Registry --> PushArray
    Registry --> PushBool
    Registry --> PushMap
    Registry --> PushStr
    Registry --> PushEnum
    Registry -.-> PushOther
    
    PushInt --> PropertyData
    PushObject --> PropertyData
    PushStruct --> PropertyData
    PushArray --> PropertyData
    
    FProperty --> PropertyData
    UObject --> PropertyData
```

Sources: [UE4SS/include/LuaType/LuaUObject.hpp:1-25](), [UE4SS/src/LuaType/LuaUObject.cpp:79-170]()

## Core Components

### PusherParams Structure

The `PusherParams` struct is the primary parameter container passed to all pusher functions. It encapsulates all context needed for type conversion.

| Field | Type | Purpose |
|-------|------|---------|
| `operation` | `Operation` | Specifies Get, Set, GetNonTrivialLocal, or GetParam |
| `lua` | `const LuaMadeSimple::Lua&` | Lua state for stack manipulation |
| `base` | `Unreal::UObject*` | Base object pointer for property offset calculation |
| `data` | `void*` | Pointer to property data in memory |
| `property` | `Unreal::FProperty*` | Property metadata describing the type |
| `stored_at_index` | `int32_t` | Lua stack index where value is stored (default: 1) |
| `create_new_if_get_non_trivial_local` | `bool` | Whether to create new Lua table or reuse existing |

**Key Helper Methods:**
- `get_operation()` - Returns human-readable operation name for error messages.
- `throw_error()` - Throws formatted error with context information.

Sources: [UE4SS/include/LuaType/LuaUObject.hpp:1-25]()

### StaticState Registry

The `StaticState` class provides static storage for the pusher registry:

```cpp
struct StaticState
{
    using PropertyValuePusherCallable = std::function<void(const PusherParams&)>;
    static inline std::unordered_map<int32_t, PropertyValuePusherCallable> m_property_value_pushers;
};
```

The registry maps `FProperty` class name comparison indices to pusher callables. Lookup is performed using the property's class name index.

Sources: [UE4SS/include/LuaType/LuaUObject.hpp:1-25](), [UE4SS/src/LuaType/LuaUObject.cpp:1-45]()

### Operation Types

The `Operation` enum (from `LuaMadeSimple`) defines four conversion modes:

| Operation | Direction | Use Case |
|-----------|-----------|----------|
| `Get` | C++ → Lua | Property access (simple types) |
| `GetNonTrivialLocal` | C++ → Lua | Complex types, return values |
| `Set` | Lua → C++ | Property assignment, function parameters |
| `GetParam` | C++ → Lua | Function parameter wrapping |

Sources: [deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp:14-20](), [UE4SS/include/LuaType/LuaUObject.hpp:45-45]()

## Property Type Handlers

### Numeric and Boolean Handlers

```mermaid
graph LR
    subgraph "SignedIntegers"
        Int8["push_int8property"]
        Int32["push_intproperty"]
    end
    
    subgraph "UnsignedIntegers"
        Byte["push_byteproperty"]
        UInt32["push_uint32property"]
    end
    
    subgraph "FloatingPoint"
        Float["push_floatproperty"]
        Double["push_doubleproperty"]
    end
    
    Int8 -->|push_integer| LuaInt["Lua Integer"]
    Int32 -->|push_integer| LuaInt
    Byte -->|push_integer| LuaInt
    UInt32 -->|push_integer| LuaInt
    
    Float -->|push_number| LuaNum["Lua Number"]
    Double -->|push_number| LuaNum
```

Numeric handlers delegate to template functions `push_integer<T>` or `push_number<T>` for conversion. Boolean properties handle bitfield logic.

Sources: [UE4SS/include/LuaType/LuaUObject.hpp:1-25](), [UE4SS/src/LuaType/LuaUObject.cpp:1-45]()

### Object and Reference Handlers

Object handlers construct appropriate Lua wrapper types using object construction routines which route to constructors like `LuaType::UClass`, `LuaType::UFunction`, or `LuaType::AActor` based on the object's actual type.

| Handler | Unreal Type | Lua Representation |
|---------|-------------|-------------------|
| `push_objectproperty` | `FObjectProperty` | `LuaType::UObject` (or derived) |
| `push_weakobjectproperty` | `FWeakObjectProperty` | `LuaType::FWeakObjectPtr` |
| `push_softobjectproperty` | `FSoftObjectProperty` | `LuaType::FSoftObjectPtr` |
| `push_interfaceproperty` | `FInterfaceProperty` | `LuaType::UInterface` |

Sources: [UE4SS/src/LuaType/LuaUObject.hpp:1-25](), [UE4SS/src/LuaType/LuaUObject.cpp:1-45]()

### Container Property Handlers

Container handlers recursively invoke the pusher system for their element types.

- **TArray:** Uses `FArrayProperty` and `FScriptArray`. Supports `ForEach`, `Empty`, and index-based access [UE4SS/src/LuaType/LuaTArray.cpp:12-117]().
- **TMap:** Uses `FMapProperty` and `FScriptMap`. Provides `Find`, `Add`, `Contains`, and `Remove` [UE4SS/src/LuaType/LuaTMap.cpp:10-112]().
- **TSet:** Uses `FSetProperty` and `FScriptSet`. Provides `Add`, `Contains`, and `Remove` [UE4SS/src/LuaType/LuaTSet.cpp:1-105]().

Sources: [UE4SS/src/LuaType/LuaTArray.cpp:12-117](), [UE4SS/src/LuaType/LuaTMap.cpp:10-112](), [UE4SS/src/LuaType/LuaTSet.cpp:1-105]()

### Struct Property Handler

The struct handler supports both userdata and table representations:

- **Get:** Returns `UScriptStruct` userdata wrapper (reference access) or converts to Lua table.
- **Set:** Copies from `UScriptStruct` userdata via `CopyCompleteValue()` or converts from Lua table.

Sources: [UE4SS/src/LuaType/LuaUScriptStruct.cpp:1-55](), [UE4SS/include/LuaType/LuaUScriptStruct.hpp:18-30]()

## Struct Conversion System

### Struct to Lua Table Conversion

The conversion functions iterate over all properties (custom then native), checking if each has a registered pusher. Properties without handlers are skipped.

```mermaid
sequenceDiagram
    participant Converter as convert_struct_to_lua_table
    participant LuaTable as Lua Table
    participant Pusher as Property Pushers
    participant CustomProps as LuaCustomProperty
    
    Converter->>CustomProps: for_each(script_struct)
    loop For Each Custom Property
        Converter->>Pusher: m_property_value_pushers[type_index]
        Pusher->>LuaTable: push value
    end
    
    loop For Each Native Property
        Converter->>Pusher: m_property_value_pushers[type_index]
        Pusher->>LuaTable: push value
    end
```

Sources: [UE4SS/src/LuaType/LuaCustomProperty.cpp:29-76](), [UE4SS/src/LuaType/LuaUScriptStruct.cpp:1-55]()

### Lua Table to Struct Conversion

The table-to-struct conversion functions retrieve values from the Lua table by field name. If the value is nil, the field retains its default value. Otherwise, the pusher is invoked with `Operation::Set`.

Sources: [UE4SS/src/LuaType/LuaUScriptStruct.cpp:1-55]()

## Integration with UFunction Calls

The pusher system is utilized in `call_ufunction_from_lua()` for parameter marshalling:

1. **Input Parameters:** Pusher system invoked with `Operation::Set` to write Lua values into the function's parameter block [UE4SS/src/LuaType/LuaUObject.cpp:79-170]().
2. **Output Parameters:** Marshalled back to Lua after `ProcessEvent` using `Operation::GetNonTrivialLocal` [UE4SS/src/LuaType/LuaUObject.cpp:79-170]().
3. **Return Value:** Pushed to Lua using `Operation::GetNonTrivialLocal` [UE4SS/src/LuaType/LuaUObject.cpp:79-170]().

Sources: [UE4SS/src/LuaType/LuaUObject.cpp:79-170]()

## Integration with DataTables

DataTables utilize the pusher system via `UScriptStruct` wrappers to provide reference-based access to rows.

- `FindRow`: Returns a `UScriptStruct` wrapper pointing to the row memory [docs/lua-api/classes/udatatable.md:28-32]().
- `AddRow`: Accepts a Lua table and uses conversion helpers to populate the row [docs/lua-api/classes/udatatable.md:34-41]().
- `GetRowMap`: Iterates the `TMap` of rows and creates wrappers for each [UE4SS/src/LuaType/LuaUDataTable.cpp:84-126]().

Sources: [UE4SS/src/LuaType/LuaUDataTable.cpp:60-126](), [docs/lua-api/classes/udatatable.md:1-77]()

## Custom Properties

The system integrates with `LuaCustomProperty` to support dynamically added properties. Custom properties are checked before native properties during:
- Struct-to-table conversion [UE4SS/src/LuaType/LuaCustomProperty.cpp:29-76]()
- Table-to-struct conversion [UE4SS/src/LuaType/LuaCustomProperty.cpp:29-76]()
- Direct property access in `UScriptStruct` [UE4SS/src/LuaType/LuaUScriptStruct.cpp:56-102]()

Sources: [UE4SS/src/LuaType/LuaCustomProperty.cpp:29-92](), [UE4SS/include/LuaType/LuaCustomProperty.hpp:20-50](), [UE4SS/src/LuaType/LuaUScriptStruct.cpp:56-102]()

---

# Page: UFunction Call and Hook System

# UFunction Call and Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/GUI/Console.hpp](UE4SS/include/GUI/Console.hpp)
- [UE4SS/include/LuaType/LuaCustomProperty.hpp](UE4SS/include/LuaType/LuaCustomProperty.hpp)
- [UE4SS/include/LuaType/LuaUObject.hpp](UE4SS/include/LuaType/LuaUObject.hpp)
- [UE4SS/include/LuaType/LuaUScriptStruct.hpp](UE4SS/include/LuaType/LuaUScriptStruct.hpp)
- [UE4SS/src/LuaType/LuaCustomProperty.cpp](UE4SS/src/LuaType/LuaCustomProperty.cpp)
- [UE4SS/src/LuaType/LuaUObject.cpp](UE4SS/src/LuaType/LuaUObject.cpp)
- [UE4SS/src/LuaType/LuaUScriptStruct.cpp](UE4SS/src/LuaType/LuaUScriptStruct.cpp)
- [deps/first/Helpers/include/Helpers/String.hpp](deps/first/Helpers/include/Helpers/String.hpp)
- [deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp](deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaObject.hpp)
- [docs/lua-api/global-functions/foreachuobject.md](docs/lua-api/global-functions/foreachuobject.md)
- [docs/lua-api/global-functions/iskeybindregistered.md](docs/lua-api/global-functions/iskeybindregistered.md)
- [docs/lua-api/global-functions/registerhook.md](docs/lua-api/global-functions/registerhook.md)
- [docs/lua-api/global-functions/registerkeybind.md](docs/lua-api/global-functions/registerkeybind.md)
- [docs/lua-api/global-functions/staticfindobject.md](docs/lua-api/global-functions/staticfindobject.md)

</details>



This page explains how UE4SS enables calling Unreal Engine UFunctions from Lua via `call_ufunction_from_lua` and how the hook system allows registering pre- and post-hook callbacks to intercept and modify UFunction execution. For information on object type conversion, see [Lua-Unreal Object Bridge](4.2). For property conversion details, see [Property Value Pusher System](4.3).

---

## 1. Overview

The UFunction call and hook system provides three main runtime capabilities:
1. **Direct UFunction Invocation**: Calling UFunctions dynamically from Lua through `call_ufunction_from_lua` [UE4SS/src/LuaType/LuaUObject.cpp:79-80]().
2. **Pre/Post-Hook Interception**: Registering callbacks via `RegisterHook` that intercept function entry and exit [docs/lua-api/global-functions/registerhook.md:1-22]().
3. **Parameter and Return Value Modification**: Inspecting and altering arguments and return values using `RemoteUnrealParam` wrappers [docs/lua-api/global-functions/registerhook.md:31-40]().

---

## 2. System Architecture

The subsystem bridges Lua script execution with Unreal Engine's reflection and execution pipeline (`UObject::ProcessEvent`).

```mermaid
graph TB
    LuaScript["Lua Script<br/>(main.lua)"]
    CallAPI["call_ufunction_from_lua<br/>[UE4SS/src/LuaType/LuaUObject.cpp:79]"]
    RegisterHook["RegisterHook API<br/>[docs/lua-api/global-functions/registerhook.md:1]"]
    
    HookData["LuaUnrealScriptFunctionData<br/>[UE4SS/src/Mod/LuaMod.cpp:97]"]
    PreHook["lua_unreal_script_function_hook_pre<br/>[UE4SS/src/Mod/LuaMod.cpp:128]"]
    PostHook["lua_unreal_script_function_hook_post<br/>[UE4SS/src/Mod/LuaMod.cpp:230]"]
    
    PropertyPushers["Property Value Pushers<br/>[UE4SS/include/LuaType/LuaUObject.hpp:222]"]
    ParamStruct["DynamicUnrealFunctionData<br/>[UE4SS/src/LuaType/LuaUObject.cpp:132]"]
    
    UFunction["Unreal::UFunction"]
    ProcessEvent["Unreal::UObject::ProcessEvent"]
    
    LuaScript -->|"UObject:Function(params)"| CallAPI
    LuaScript -->|"RegisterHook"| RegisterHook
    
    RegisterHook --> HookData
    HookData --> PreHook
    HookData --> PostHook
    
    CallAPI --> PropertyPushers
    PreHook --> PropertyPushers
    PostHook --> PropertyPushers
    
    PropertyPushers --> ParamStruct
    CallAPI --> ProcessEvent
    PreHook --> ProcessEvent
    PostHook --> ProcessEvent
    
    ProcessEvent --> UFunction
```

**Sources**: [UE4SS/src/LuaType/LuaUObject.cpp:79-132](), [UE4SS/include/LuaType/LuaUObject.hpp:222-252](), [docs/lua-api/global-functions/registerhook.md:1-29]()

---

## 3. UFunction Direct Invocation

### Calling Functions from Lua
UFunctions are invoked via the `call_ufunction_from_lua` function, which acts as the `__call` metamethod for UFunction userdata objects [UE4SS/src/LuaType/LuaUObject.cpp:79-84](). 

Invocation syntax from Lua:
```lua
-- Called directly on a UObject instance
local result = MyObject:MyFunction(param1, param2)

-- Called explicitly with a UFunction object
local result = MyUFunction(MyObject, param1, param2)
```

### Invocation Flow

```mermaid
sequenceDiagram
    participant Lua as Lua Script
    participant Call as call_ufunction_from_lua
    participant Props as Property Pushers
    participant PE as ProcessEvent
    participant UF as Unreal::UFunction
    
    Lua->>Call: UObject:Function(params)
    Call->>Call: Validate UFunction and calling context<br/>[UE4SS/src/LuaType/LuaUObject.cpp:88-122]
    Call->>Call: Count and verify parameters<br/>[UE4SS/src/LuaType/LuaUObject.cpp:124-153]
    
    loop For Each Parameter
        Call->>Props: Push param into DynamicUnrealFunctionData<br/>[UE4SS/src/LuaType/LuaUObject.cpp:157-238]
    end
    
    Call->>PE: ProcessEvent(function, params)
    PE->>UF: Execute function logic
    UF-->>PE: Return
    
    alt Has Out Parameters
        Call->>Props: Update Lua tables with out params<br/>[UE4SS/src/LuaType/LuaUObject.cpp:247-294]
    end
    
    alt Has Return Value
        Call->>Props: Push return value to Lua<br/>[UE4SS/src/LuaType/LuaUObject.cpp:297-322]
        Call-->>Lua: Return value
    else
        Call-->>Lua: nil
    end
```

**Sources**: [UE4SS/src/LuaType/LuaUObject.cpp:79-327]()

### Parameter Marshalling and Validation
`call_ufunction_from_lua` enforces strict argument count checks against `func->GetNumParms()` [UE4SS/src/LuaType/LuaUObject.cpp:124-153](). Parameters are serialized into `DynamicUnrealFunctionData` using a 4096-byte parameter buffer [UE4SS/src/LuaType/LuaUObject.cpp:132](). Iteration over function parameters uses `Unreal::TFieldRange<Unreal::FProperty>` [UE4SS/src/LuaType/LuaUObject.cpp:157-171]().

---

## 4. Hook Registration and Management

Hooks are registered using the `RegisterHook` global API function, which takes a target UFunction path and one or two callback functions [docs/lua-api/global-functions/registerhook.md:1-22]().

### Hook Data Tracking
Each active hook instantiates a `LuaUnrealScriptFunctionData` object to maintain registry references and removal flags [UE4SS/src/Mod/LuaMod.cpp:97-125]().

| Field | Purpose |
|-------|---------|
| `pre_callback_id` | Identifier returned by the engine hook system for the pre-callback |
| `post_callback_id` | Identifier returned by the engine hook system for the post-callback |
| `lua_callback_ref` | Reference index for the pre-hook function in the Lua registry |
| `lua_post_callback_ref` | Reference index for the post-hook function in the Lua registry |
| `scheduled_for_removal` | Atomic flag indicating pending unregistration [UE4SS/src/Mod/LuaMod.cpp:123]() |

**Sources**: [UE4SS/src/Mod/LuaMod.cpp:97-125](), [docs/lua-api/global-functions/registerhook.md:1-29]()

---

## 5. Pre- and Post-Hook Callbacks

Callbacks receive `RemoteUnrealParam` objects corresponding to the calling context (`self`) and function parameters [docs/lua-api/global-functions/registerhook.md:31-34]().

### Return Value Modification
Callbacks can override function return values by returning a value from the Lua function [docs/lua-api/global-functions/registerhook.md:36-40]() (processed via [UE4SS/src/Mod/LuaMod.cpp:272-314]()):
- Returning `nil` or omitting a return statement leaves the original return value intact [docs/lua-api/global-functions/registerhook.md:40]().
- Returning a compatible type converts the Lua value and writes it directly to the return property memory buffer.

**Sources**: [UE4SS/src/Mod/LuaMod.cpp:272-314](), [docs/lua-api/global-functions/registerhook.md:31-41]()

---

## 6. Property System Integration

Function argument and return value marshalling rely heavily on property pushers defined in `StaticState::m_property_value_pushers` [UE4SS/include/LuaType/LuaUObject.hpp:222](). 

Additionally, custom properties registered under `LuaCustomProperty::StaticStorage::property_list` are evaluated when resolving struct or class fields during dynamic calls and hook parameter extraction [UE4SS/src/LuaType/LuaCustomProperty.cpp:13-92](), [UE4SS/src/LuaType/LuaUScriptStruct.cpp:168-176]().

**Sources**: [UE4SS/src/LuaType/LuaCustomProperty.cpp:13-92](), [UE4SS/src/LuaType/LuaUScriptStruct.cpp:168-176](), [UE4SS/include/LuaType/LuaUObject.hpp:222-252]()

---

# Page: Modding Framework

# Modding Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/Mod/LuaMod.hpp](UE4SS/include/Mod/LuaMod.hpp)
- [UE4SS/include/Mod/Mod.hpp](UE4SS/include/Mod/Mod.hpp)
- [UE4SS/include/ObjectDumper/ObjectToString.hpp](UE4SS/include/ObjectDumper/ObjectToString.hpp)
- [UE4SS/src/GUI/Dumpers.cpp](UE4SS/src/GUI/Dumpers.cpp)
- [UE4SS/src/LuaType/LuaModRef.cpp](UE4SS/src/LuaType/LuaModRef.cpp)
- [UE4SS/src/Mod/LuaMod.cpp](UE4SS/src/Mod/LuaMod.cpp)
- [UE4SS/src/Mod/Mod.cpp](UE4SS/src/Mod/Mod.cpp)
- [UE4SS/src/ObjectDumper/ObjectToString.cpp](UE4SS/src/ObjectDumper/ObjectToString.cpp)
- [assets/Changelog.md](assets/Changelog.md)
- [assets/Mods/shared/Types.lua](assets/Mods/shared/Types.lua)
- [deps/first/JSON/include/JSON/Array.hpp](deps/first/JSON/include/JSON/Array.hpp)
- [docs/lua-api/classes/mod.md](docs/lua-api/classes/mod.md)

</details>



## Purpose and Scope

The Modding Framework is the core subsystem of UE4SS responsible for discovering, loading, managing, and executing user mods across three distinct paradigms: Lua scripts, compiled C++ dynamic libraries, and Blueprint `.pak` files. This parent page provides a high-level architectural overview of the mod management pipeline and links to dedicated child pages for detailed implementation mechanics.

For deep technical details on specific mod systems, see:
- [Lua Modding System](#5.1) — Document the `LuaMod` class, Lua state management (main/async/hook states), delayed actions, and callback registration.
- [C++ Modding System](#5.2) — Document the `CppMod` loader, `CppUserModBase` interface, DLL loading mechanism, and lifecycle callbacks.
- [Blueprint Mod Loader](#5.3) — Explain the `BPModLoaderMod` system, mod configuration (`config.lua`), load order, and `ModActor_C` spawning.
- [Mod Installation and Directory Structure](#5.4) — Document the `Mods/` directory structure, `mods.txt` format, `UE4SS_MODS_PATHS` environment variable, and mod discovery.
- [Hot Reload and Mod Lifecycle Management](#5.5) — Explain the hot reload system (Ctrl+R), mod lifecycle states, uninstall/reinstall flow, and lifecycle callbacks.
- [Bundled Lua Mods and Shared Libraries](#5.6) — Document the built-in Lua mods shipped in `assets/Mods` and the shared `UEHelpers`/`Types` libraries.

Sources:
- [UE4SS/include/UE4SSProgram.hpp:85-366]()
- [UE4SS/include/Mod/Mod.hpp:27-89]()

---

## Architectural Overview

The modding framework is orchestrated by `UE4SSProgram` [UE4SS/include/UE4SSProgram.hpp:85-366](), which maintains a collection of active `Mod` instances (`m_mods`) and coordinates their discovery, installation, and lifecycle events.

### Mod Hierarchy and Subsystems

```mermaid
graph TB
    subgraph "Core Orchestration"
        ["UE4SSProgram"]
    end
    
    subgraph "Base Mod Representation"
        ["Mod"]
    end
    
    subgraph "Concrete Mod Types"
        ["LuaMod"]
        ["CppMod"]
        ["BPModLoaderMod"]
    end
    
    ["UE4SSProgram"] -- "Manages collection" --> ["Mod"]
    ["Mod"] -- "Inherited by" --> ["LuaMod"]
    ["Mod"] -- "Inherited by" --> ["CppMod"]
    ["Mod"] -- "Inherited by" --> ["BPModLoaderMod"]
```

Sources:
- [UE4SS/include/UE4SSProgram.hpp:85-366]()
- [UE4SS/include/Mod/Mod.hpp:27-89]()
- [UE4SS/include/Mod/LuaMod.hpp:32-35]()
- [UE4SS/include/Mod/CppMod.hpp:19-25]()

---

## Mod Types Overview

UE4SS supports three distinct modding approaches, allowing developers to choose the appropriate abstraction level for their mods.

### 1. Lua Modding System
Lua mods provide lightweight, script-based extensibility without requiring compilation. Each `LuaMod` instance manages isolated Lua states (`m_main_lua`, `m_async_lua`, `m_hook_lua`) [UE4SS/include/Mod/LuaMod.hpp:39-42]() and exposes rich interaction with Unreal Engine through proxy objects and property pushers.  
For details, see [Lua Modding System](#5.1).

Sources:
- [UE4SS/include/Mod/LuaMod.hpp:32-100]()

### 2. C++ Modding System
C++ mods are compiled dynamic libraries (`.dll`) loaded via standard Windows APIs (`LoadLibraryExW`) [UE4SS/src/Mod/CppMod.cpp:15-36](). They implement the `CppUserModBase` interface to receive low-level lifecycle callbacks, per-frame updates, and integration points with ImGui GUI rendering.  
For details, see [C++ Modding System](#5.2).

Sources:
- [UE4SS/include/Mod/CppMod.hpp:19-68]()
- [UE4SS/src/Mod/CppMod.cpp:13-88]()

### 3. Blueprint Mod Loader
Blueprint mods consist of Unreal Engine assets packaged into `.pak` files. The built-in loader (`BPModLoaderMod`) handles mounting these packages, reading configuration files (`config.lua`), ordering dependencies, and spawning `ModActor_C` instances into the game world.  
For details, see [Blueprint Mod Loader](#5.3).

Sources:
- [UE4SS/include/Mod/Mod.hpp:27-89]()

---

## Mod Management and Discovery

Mods are discovered across local directories and optional environment overrides such as `UE4SS_MODS_PATHS` [assets/Changelog.md:45-45](). Discovery order and activation state are governed by configuration files like `mods.txt` or individual `enabled.txt` markers inside each mod directory.

For details on directory layouts and discovery mechanics, see [Mod Installation and Directory Structure](#5.4).

Sources:
- [assets/Changelog.md:45-45]()
- [UE4SS/include/Mod/Mod.hpp:27-89]()

---

## Lifecycle Management and Hot Reload

UE4SS supports runtime mod lifecycle management, including dynamic starting, stopping, uninstalling, and hot reloading (via `Ctrl+R`). Lifecycle states ensure proper cleanup of registered hooks, garbage collection of Lua states, and freeing of dynamic libraries.

For details on hot reload and state transitions, see [Hot Reload and Mod Lifecycle Management](#5.5).

Sources:
- [UE4SS/include/Mod/Mod.hpp:27-89]()

---

## Bundled Mods and Shared Libraries

UE4SS ships with a collection of first-party utility mods in `assets/Mods` (such as `ConsoleEnabler`, `Keybinds`, and `CheatManagerEnabler`) alongside shared Lua library modules like `UEHelpers` and `Types.lua` [assets/Mods/shared/Types.lua:1-170](). These provide boilerplate functionality and standard definitions for custom mod development.

For details, see [Bundled Lua Mods and Shared Libraries](#5.6).

Sources:
- [assets/Mods/shared/Types.lua:1-170]()

---

# Page: Lua Modding System

# Lua Modding System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/LuaType/LuaFString.hpp](UE4SS/include/LuaType/LuaFString.hpp)
- [UE4SS/include/LuaType/LuaUnrealString.hpp](UE4SS/include/LuaType/LuaUnrealString.hpp)
- [UE4SS/include/Mod/LuaMod.hpp](UE4SS/include/Mod/LuaMod.hpp)
- [UE4SS/src/LuaType/LuaFSoftObjectPath.cpp](UE4SS/src/LuaType/LuaFSoftObjectPath.cpp)
- [UE4SS/src/LuaType/LuaModRef.cpp](UE4SS/src/LuaType/LuaModRef.cpp)
- [UE4SS/src/Mod/LuaMod.cpp](UE4SS/src/Mod/LuaMod.cpp)
- [assets/Changelog.md](assets/Changelog.md)
- [assets/Mods/shared/Types.lua](assets/Mods/shared/Types.lua)
- [deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaMadeSimple.hpp](deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaMadeSimple.hpp)
- [deps/first/LuaMadeSimple/src/LuaMadeSimple.cpp](deps/first/LuaMadeSimple/src/LuaMadeSimple.cpp)
- [docs/lua-api/classes/mod.md](docs/lua-api/classes/mod.md)

</details>



## Purpose and Scope

This document describes the Lua Modding System implemented by the `RC::LuaMod` class (`[UE4SS/include/Mod/LuaMod.hpp:32]`), which enables runtime scripting of Unreal Engine games through Lua. It covers Lua state management across main, async, and hook states, action execution systems, timer-based delayed actions, callback registration, and the mod lifecycle.

For information about creating Lua mods from a user perspective, see [Creating Your First Lua Mod](#11.1). For the C++ modding system, see [5.2. C++ Modding System](). For Blueprint mods, see [5.3. Blueprint Mod Loader]().

---

## System Overview

The Lua Modding System allows users to write Lua scripts that interact with Unreal Engine objects at runtime. Each Lua mod is represented by a `LuaMod` instance (`[UE4SS/include/Mod/LuaMod.hpp:32]`) that manages multiple isolated Lua states, executes scripts, and provides APIs for hooking engine functions, scheduling delayed actions, and accessing Unreal objects.

### High-Level Architecture

```mermaid
graph TB
    subgraph UE4SSProgram["UE4SSProgram"]
        Program["UE4SSProgram"]
        ModsVector["m_mods<br/>vector[unique_ptr[Mod]]"]
    end
    
    subgraph LuaModInstance["LuaMod"]
        LuaModObj["LuaMod"]
        MainLua["m_main_lua<br/>Main Lua State"]
        AsyncLua["m_async_lua<br/>Async Lua State"]
        HookLua["m_hook_lua<br/>Hook Lua State"]
        ScriptsPath["m_scripts_path<br/>Mod Directory"]
    end
    
    subgraph LuaScripts["Lua Scripts"]
        MainScript["scripts/main.lua"]
        OtherScripts["Other .lua files"]
    end
    
    subgraph ActionSystems["Action Systems"]
        GameThreadActions["m_game_thread_actions<br/>SimpleLuaAction[]"]
        DelayedActions["m_delayed_game_thread_actions<br/>DelayedGameThreadAction[]"]
        AsyncActions["m_pending_actions<br/>AsyncAction[]"]
    end
    
    subgraph HookSystems["Hook Systems"]
        ScriptHooks["g_hooked_script_function_data<br/>LuaUnrealScriptFunctionData[]"]
        ConsoleHooksPre["m_process_console_exec_pre_callbacks"]
        NewObjectHooks["m_static_construct_object_lua_callbacks"]
    end
    
    subgraph SharedStorage["Shared Storage"]
        SharedVars["m_shared_lua_variables<br/>unordered_map[string, SharedLuaVariable]"]
    end
    
    Program --> ModsVector
    ModsVector --> LuaModObj
    LuaModObj --> MainLua
    LuaModObj --> AsyncLua
    LuaModObj --> HookLua
    LuaModObj --> ScriptsPath
    
    ScriptsPath --> MainScript
    ScriptsPath --> OtherScripts
    
    MainLua -.->|"executes"| MainScript
    MainScript -.->|"registers"| GameThreadActions
    MainScript -.->|"registers"| DelayedActions
    AsyncLua -.->|"executes"| AsyncActions
    
    MainScript -.->|"RegisterHook"| ScriptHooks
    MainScript -.->|"NotifyOnNewObject"| NewObjectHooks
    MainScript -.->|"RegisterProcessConsoleExecPreHook"| ConsoleHooksPre
    
    LuaModObj -.->|"persists across hot reload"| SharedVars
```

Sources: [UE4SS/include/Mod/LuaMod.hpp:32-161](), [UE4SS/src/Mod/LuaMod.cpp:73-127](), [UE4SS/include/UE4SSProgram.hpp:159]()

---

## LuaMod Class Structure

The `LuaMod` class inherits from the `Mod` base class and implements Lua-specific functionality. Each mod instance manages its own Lua execution environment and lifecycle.

### Core Components

```mermaid
classDiagram
    class Mod {
        <<abstract>>
        +ModId m_mod_id
        +StringType m_mod_name
        +filesystem::path m_mod_path
        +bool m_installable
        +bool m_installed
        +bool m_is_started
        +start_mod() void
        +uninstall() void
    }
    
    class LuaMod {
        -filesystem::path m_scripts_path
        -LuaMadeSimple::Lua& m_lua
        +LuaMadeSimple::Lua* m_hook_lua
        +LuaMadeSimple::Lua* m_main_lua
        +LuaMadeSimple::Lua* m_async_lua
        +start_mod() void
        +uninstall() void
        +process_delayed_actions() void
    }
    
    class SimpleLuaAction {
        +LuaMadeSimple::Lua* lua
        +int32_t lua_action_function_ref
        +int32_t lua_action_thread_ref
    }
    
    class DelayedGameThreadAction {
        +LuaMadeSimple::Lua* lua
        +int32_t lua_action_function_ref
        +int32_t lua_action_thread_ref
        +GameThreadExecutionMethod method
        +DelayedActionStatus status
        +steady_clock::time_point execute_at
        +int64_t time_remaining_ms
        +int64_t frames_remaining
        +int64_t delay_ms
        +int64_t handle
        +bool is_retriggerable
        +bool is_looping
    }
    
    class SharedLuaVariable {
        +int lua_type
        +void* value
        +bool is_integer
    }
    
    Mod <|-- LuaMod
    LuaMod --> SimpleLuaAction
    LuaMod --> DelayedGameThreadAction
    LuaMod --> SharedLuaVariable
```

Sources: [UE4SS/include/Mod/LuaMod.hpp:32-161](), [UE4SS/include/Mod/Mod.hpp:27-89]()

### Key Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `m_scripts_path` | `filesystem::path` | Path to the mod's `scripts/` directory [UE4SS/include/Mod/LuaMod.hpp:35]() |
| `m_main_lua` | `LuaMadeSimple::Lua*` | Primary Lua state for main thread execution [UE4SS/include/Mod/LuaMod.hpp:40]() |
| `m_async_lua` | `LuaMadeSimple::Lua*` | Lua state for async operations (`ExecuteAsync`, `LoopAsync`) [UE4SS/include/Mod/LuaMod.hpp:41]() |
| `m_hook_lua` | `LuaMadeSimple::Lua*` | Lua state for UFunction hooks registered via `RegisterHook` [UE4SS/include/Mod/LuaMod.hpp:39]() |
| `m_game_thread_actions` | `vector<SimpleLuaAction>` | Actions queued for immediate game thread execution [UE4SS/include/Mod/LuaMod.hpp:156]() |
| `m_delayed_game_thread_actions` | `vector<DelayedGameThreadAction>` | Timer-based delayed/looping actions [UE4SS/include/Mod/LuaMod.hpp:158]() |
| `m_shared_lua_variables` | `unordered_map<string, SharedLuaVariable>` | Variables that persist across hot reloads [UE4SS/include/Mod/LuaMod.hpp:168]() |

Sources: [UE4SS/include/Mod/LuaMod.hpp:32-168]()

---

## Lua State Management

Each `LuaMod` manages multiple isolated Lua states (`[UE4SS/include/Mod/LuaMod.hpp:39-41]()`) using the `LuaMadeSimple::Lua` wrapper (`[deps/first/LuaMadeSimple/include/LuaMadeSimple/LuaMadeSimple.hpp:80]()`) to prevent interference between different execution contexts and enable proper cleanup during hot reloads.

### Multiple Lua States

```mermaid
graph TB
    subgraph MainThreadContext["Main Thread Context"]
        MainLua["m_main_lua<br/>Main Lua State"]
        MainScript["scripts/main.lua"]
        GlobalFuncs["Global API Functions<br/>RegisterHook, StaticFindObject, etc."]
    end
    
    subgraph AsyncContext["Async Context"]
        AsyncLua["m_async_lua<br/>Async Lua State"]
        AsyncActions["Async Actions<br/>ExecuteAsync, LoopAsync"]
    end
    
    subgraph HookContext["Hook Context"]
        HookLua["m_hook_lua<br/>Hook Lua State"]
        HookCallbacks["UFunction Hook Callbacks"]
    end
    
    subgraph GameThreadExecution["Game Thread Execution"]
        GameThreadActions["ExecuteInGameThread"]
        DelayedActions["ExecuteInGameThreadWithDelay"]
        EngineTickHook["EngineTick Hook"]
    end
    
    MainLua --> MainScript
    MainScript --> GlobalFuncs
    GlobalFuncs -.->|"schedules"| GameThreadActions
    GlobalFuncs -.->|"schedules"| DelayedActions
    GlobalFuncs -.->|"registers"| HookCallbacks
    
    AsyncLua --> AsyncActions
    
    HookLua --> HookCallbacks
    
    EngineTickHook -.->|"executes"| GameThreadActions
    EngineTickHook -.->|"executes"| DelayedActions
```

Sources: [UE4SS/include/Mod/LuaMod.hpp:39-41](), [UE4SS/src/Mod/LuaMod.cpp:73-83]()

### State Lifecycle

The Lua states are created during mod initialization and destroyed during uninstallation:
1. **Main State Creation**: Initialized with global API functions and classes.
2. **Hook State Creation**: Managed separately to ensure hooks do not block the main execution flow [UE4SS/include/Mod/LuaMod.hpp:39]().
3. **Async State Creation**: Specifically for actions intended to run outside the main thread or with delayed/looping logic [UE4SS/include/Mod/LuaMod.hpp:41]().
4. **State Destruction**: All states are cleaned up in the mod's destructor or during a hot reload cycle.

Sources: [UE4SS/include/Mod/LuaMod.hpp:39-41]()

---

## Mod Lifecycle

### Directory Structure

A Lua mod must follow this structure:
```
Mods/
  MyLuaMod/
    scripts/
      main.lua         # Entry point (required)
      other_file.lua   # Additional scripts (optional)
```

The mod is enabled via `mods.txt` or by placing an `enabled.txt` file in the mod directory.

### Lifecycle Methods

| Method | When Called | Purpose |
|--------|-------------|---------|
| `start_mod()` | Initial load or hot reload | Executes `scripts/main.lua`, registers APIs |
| `uninstall()` | Hot reload or program shutdown | Cleans up Lua states, preserves shared variables |
| `process_delayed_actions()` | Every engine tick | Iterates and executes timer-based callbacks [UE4SS/include/Mod/LuaMod.hpp:196]() |

Sources: [UE4SS/include/Mod/LuaMod.hpp:196]()

---

## Action Execution System

The system provides robust mechanisms for executing Lua code in specific contexts, particularly the Game Thread.

### Game Thread Execution Methods

The execution method is configurable via `UE4SS-settings.ini`:
- **EngineTick**: Execute once per engine frame (default).
- **ProcessEvent**: Execute on the next `ProcessEvent` call (lower latency).

Sources: [assets/UE4SS-settings.ini:64-69]()

### Delayed Action System

The delayed action system supports time-based and frame-based delays with full lifecycle control.

#### DelayedActionStatus States

| Status | Meaning |
|--------|---------|
| `Pending` | Created but not yet started [UE4SS/include/Mod/LuaMod.hpp:61]() |
| `Active` | Running, waiting for delay to expire [UE4SS/include/Mod/LuaMod.hpp:62]() |
| `Paused` | Timer paused, will resume when unpaused [UE4SS/include/Mod/LuaMod.hpp:63]() |
| `Executing` | Currently executing callback [UE4SS/include/Mod/LuaMod.hpp:64]() |
| `PendingRemoval` | Marked for removal, will be cleaned up [UE4SS/include/Mod/LuaMod.hpp:65]() |

#### Action Data Structures

```mermaid
classDiagram
    class SimpleLuaAction {
        +LuaMadeSimple::Lua* lua
        +int32_t lua_action_function_ref
        +int32_t lua_action_thread_ref
    }
    
    class DelayedGameThreadAction {
        +LuaMadeSimple::Lua* lua
        +int32_t lua_action_function_ref
        +int32_t lua_action_thread_ref
        +GameThreadExecutionMethod method
        +DelayedActionStatus status
        +steady_clock::time_point execute_at
        +int64_t frames_remaining
        +int64_t delay_ms
        +int64_t handle
        +bool is_looping
    }
    
    class LuaMod {
        +vector~SimpleLuaAction~ m_game_thread_actions
        +vector~DelayedGameThreadAction~ m_delayed_game_thread_actions
    }
    
    LuaMod --> SimpleLuaAction
    LuaMod --> DelayedGameThreadAction
```

Sources: [UE4SS/include/Mod/LuaMod.hpp:51-84]()

---

## Hook and Callback System

### Function Hooking

Lua mods can hook `UFunction` calls using `RegisterHook`. The system handles parameter marshaling between the Unreal Engine stack and the Lua stack.

#### LuaUnrealScriptFunctionData

This internal structure tracks the state of a hooked function (`[UE4SS/src/Mod/LuaMod.cpp:101-129]()`):
- `pre_callback_id` / `post_callback_id`: IDs from the Unreal hook system [UE4SS/src/Mod/LuaMod.cpp:103-104]().
- `lua_callback_ref`: Registry index for the Lua function [UE4SS/src/Mod/LuaMod.cpp:108]().
- `unreal_function`: Pointer to the hooked `UFunction` [UE4SS/src/Mod/LuaMod.cpp:105]().

#### Execution Flow

1. **Pre-hook**: `lua_unreal_script_function_hook_pre` is called. It fetches parameters from `context.TheStack` and pushes them to Lua [UE4SS/src/Mod/LuaMod.cpp:132-149]().
2. **Lua Execution**: The registered Lua function is called.
3. **Post-hook**: `lua_unreal_script_function_hook_post` is called after the original Unreal function executes to handle return values.

Sources: [UE4SS/src/Mod/LuaMod.cpp:101-170]()

### Specialized Callbacks

The system supports several specialized callback types:
- **NotifyOnNewObject**: Triggers when a `UObject` is constructed [UE4SS/include/Mod/LuaMod.hpp:135-140]().
- **ProcessConsoleExec**: Intercepts console command execution [UE4SS/include/Mod/LuaMod.hpp:148-149]().
- **LocalPlayerExec**: Intercepts input commands from the local player [UE4SS/include/Mod/LuaMod.hpp:152-153]().

Sources: [UE4SS/include/Mod/LuaMod.hpp:135-153]()

---

## Hot Reload and Shared Variables

The hot reload system allows developers to update scripts without restarting the game.

### Shared Variables

`m_shared_lua_variables` allows data to persist across reloads or be shared between different mods (`[UE4SS/src/LuaType/LuaModRef.cpp:61-153]()`).

```mermaid
classDiagram
    class SharedLuaVariable {
        +int lua_type
        +void* value
        +bool is_integer
    }
    
    class UserdataContainer {
        +void* userdata
    }
    
    SharedLuaVariable --> UserdataContainer
```

Sources: [UE4SS/include/Mod/LuaMod.hpp:101-110]()

The `SharedLuaVariable` stores the Lua type and a pointer to the value. If the variable is an integer, `is_integer` is set to true to ensure correct type restoration [UE4SS/include/Mod/LuaMod.hpp:109]().

---

## Integration with UE4SSProgram

`UE4SSProgram` acts as the orchestrator, managing the lifecycle of all `LuaMod` instances.

```mermaid
graph LR
    subgraph UE4SSProgramLifecycle["UE4SSProgram Lifecycle"]
        Init["Init"]
        SetupMods["setup_mods()"]
        Update["update()"]
    end
    
    subgraph ModManagement["Mod Management"]
        Mods["m_mods: vector[unique_ptr[Mod]]"]
        LuaModInst["LuaMod Instance"]
    end
    
    Init --> SetupMods
    SetupMods --> Mods
    Mods --> LuaModInst
    Update --> LuaModInst
    LuaModInst -.->|"process_delayed_actions"| Update
```

Sources: [UE4SS/include/UE4SSProgram.hpp:159]()

---

# Page: C++ Modding System

# C++ Modding System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/LuaLibrary.hpp](UE4SS/include/LuaLibrary.hpp)
- [UE4SS/include/Mod/CppMod.hpp](UE4SS/include/Mod/CppMod.hpp)
- [UE4SS/include/Mod/CppUserModBase.hpp](UE4SS/include/Mod/CppUserModBase.hpp)
- [UE4SS/src/LuaLibrary.cpp](UE4SS/src/LuaLibrary.cpp)
- [UE4SS/src/Mod/CppMod.cpp](UE4SS/src/Mod/CppMod.cpp)
- [UE4SS/src/Mod/CppUserModBase.cpp](UE4SS/src/Mod/CppUserModBase.cpp)
- [deps/first/Input/include/Input/Handler.hpp](deps/first/Input/include/Input/Handler.hpp)
- [deps/first/Input/include/Input/KeyDef.hpp](deps/first/Input/include/Input/KeyDef.hpp)
- [deps/first/Input/include/Input/Platform/GLFW3InputSource.hpp](deps/first/Input/include/Input/Platform/GLFW3InputSource.hpp)
- [deps/first/Input/include/Input/Platform/QueueInputSource.hpp](deps/first/Input/include/Input/Platform/QueueInputSource.hpp)
- [deps/first/Input/include/Input/Platform/Win32AsyncInputSource.hpp](deps/first/Input/include/Input/Platform/Win32AsyncInputSource.hpp)
- [deps/first/Input/src/Handler.cpp](deps/first/Input/src/Handler.cpp)
- [deps/first/Input/src/Platform/QueueInputSource.cpp](deps/first/Input/src/Platform/QueueInputSource.cpp)

</details>



## Purpose and Scope

This document covers the C++ modding system in UE4SS, which provides a native code interface for creating performance-critical mods with full access to Unreal Engine internals. C++ mods are implemented as dynamically-loaded libraries (DLLs) managed by `RC::CppMod` [UE4SS/include/Mod/CppMod.hpp:19]() that inherit from `RC::CppUserModBase` [UE4SS/include/Mod/CppUserModBase.hpp:31]() and receive lifecycle callbacks.

Sources: `[UE4SS/include/Mod/CppMod.hpp:19](), [UE4SS/include/Mod/CppUserModBase.hpp:31]()`

---

## Architecture Overview

The C++ modding system scans mod directories for a `dlls/` subfolder containing `main.dll` or `<ModName>.dll`, loads the module using `LoadLibraryExW`, and resolves the exported entry points `start_mod` and `uninstall_mod` using `GetProcAddress` [UE4SS/src/Mod/CppMod.cpp:24-54]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        CppModClass["RC::CppMod"]
        LoadLib["LoadLibraryExW"]
        GetProc["GetProcAddress"]
        StartModExport["start_mod()"]
        UninstallModExport["uninstall_mod()"]
        ModBase["RC::CppUserModBase"]
    end

    subgraph "System Process"
        ScanDll["Scan dlls folder"]
        LoadDLLModule["Load module DLL"]
        ResolveFuncs["Resolve lifecycle functions"]
        InstantiateMod["Instantiate user mod"]
    end

    ScanDll --> LoadLib
    LoadLib --> CppModClass
    CppModClass --> LoadDLLModule
    LoadDLLModule --> GetProc
    GetProc --> ResolveFuncs
    ResolveFuncs --> StartModExport
    StartModExport --> InstantiateMod
    InstantiateMod --> ModBase
```

**Diagram: C++ Mod Loading Bridge**

Sources: `[UE4SS/src/Mod/CppMod.cpp:13-64]()`

---

## CppUserModBase Interface and Metadata

All C++ mods must inherit from `RC::CppUserModBase` [UE4SS/include/Mod/CppUserModBase.hpp:31](), which defines the virtual contract between UE4SS and the mod. Metadata fields such as `ModName`, `ModVersion`, `ModDescription`, `ModAuthors`, and `ModIntendedSDKVersion` are initialized in `CppUserModBase::CppUserModBase()` [UE4SS/src/Mod/CppUserModBase.cpp:10-16]().

```mermaid
classDiagram
    class CppMod {
        +CppMod()
        +start_mod() void
        +uninstall() void
        -m_main_dll_module: HMODULE
        -m_mod: CppUserModBase*
    }

    class CppUserModBase {
        +ModName: StringType
        +ModVersion: StringType
        +ModDescription: StringType
        +ModAuthors: StringType
        +ModIntendedSDKVersion: StringType
        +on_update() void
        +on_unreal_init() void
        +on_ui_init() void
        +register_tab() void
        +register_keydown_event() void
    }

    class UE4SSProgram {
        +add_gui_tab() void
        +remove_gui_tab() void
        +register_keydown_event() void
    }

    CppMod --> CppUserModBase : "instantiates & manages"
    CppUserModBase --> UE4SSProgram : "registers GUI/Input"
```

**Diagram: CppUserModBase and CppMod Code Entities**

Sources: `[UE4SS/include/Mod/CppMod.hpp:19-68](), [UE4SS/include/Mod/CppUserModBase.hpp:31-67](), [UE4SS/src/Mod/CppUserModBase.cpp:10-60]()`

---

## Lifecycle Callbacks

`RC::CppMod` relays lifecycle events from `UE4SSProgram` to the underlying `CppUserModBase` instance [UE4SS/src/Mod/CppMod.cpp:67-195]().

| Callback Function | File / Line Range | Description |
|-------------------|-------------------|-------------|
| `on_update()` | `[UE4SS/include/Mod/CppUserModBase.hpp:48-50]()` | Called every frame during engine tick. |
| `on_unreal_init()` | `[UE4SS/include/Mod/CppUserModBase.hpp:54-56]()` | Called after the Unreal Engine module is initialized. |
| `on_ui_init()` | `[UE4SS/include/Mod/CppUserModBase.hpp:60-62]()` | Called when the ImGui UI subsystem is initialized. |
| `on_program_start()` | `[UE4SS/include/Mod/CppUserModBase.hpp:64-66]()` | Called when program startup sequence completes. |
| `on_dll_load()` | `[UE4SS/include/Mod/CppUserModBase.hpp:136-138]()` | Called when a DLL is loaded into the process. |
| `on_lua_start()` / `on_lua_stop()` | `[UE4SS/src/Mod/CppMod.cpp:99-176]()` | Called when Lua mods start or stop. |

Sources: `[UE4SS/src/Mod/CppMod.cpp:67-195](), [UE4SS/include/Mod/CppUserModBase.hpp:48-138]()`

---

## GUI Integration and Input Handling

C++ mods can register custom ImGui tabs via `CppUserModBase::register_tab()` [UE4SS/src/Mod/CppUserModBase.cpp:56-60]() which pushes a `GUI::GUITab` object [UE4SS/include/Mod/CppUserModBase.hpp:34]() to `UE4SSProgram`. Keyboard input events can be registered using `CppUserModBase::register_keydown_event()` [UE4SS/src/Mod/CppUserModBase.cpp:62-73](), which forwards subscriptions to `RC::Input::Handler` [deps/first/Input/src/Handler.cpp:48-69]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        ModBase["RC::CppUserModBase"]
        RegTab["register_tab()"]
        RegKey["register_keydown_event()"]
        InputHandler["RC::Input::Handler"]
        Program["RC::UE4SSProgram"]
    end

    ModBase --> RegTab
    RegTab --> Program
    ModBase --> RegKey
    RegKey --> InputHandler
```

**Diagram: GUI and Input Registration Code Flow**

Sources: `[UE4SS/src/Mod/CppUserModBase.cpp:56-73](), [deps/first/Input/src/Handler.cpp:48-69]()`

---

# Page: Blueprint Mod Loader

# Blueprint Mod Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/MapGenBP/Content/MapGen/MapCreator.uasset](assets/MapGenBP/Content/MapGen/MapCreator.uasset)
- [assets/MapGenBP/Content/MapGen/MapSpawnStruct.uasset](assets/MapGenBP/Content/MapGen/MapSpawnStruct.uasset)
- [assets/MapGenBP/Content/MapGen/MeshStruct.uasset](assets/MapGenBP/Content/MapGen/MeshStruct.uasset)
- [assets/Mods/BPML_GenericFunctions/Scripts/main.lua](assets/Mods/BPML_GenericFunctions/Scripts/main.lua)
- [assets/Mods/BPModLoaderMod/Scripts/main.lua](assets/Mods/BPModLoaderMod/Scripts/main.lua)
- [assets/Mods/mods.txt](assets/Mods/mods.txt)
- [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp](cppmods/KismetDebuggerMod/include/KismetDebugger.hpp)
- [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp](cppmods/KismetDebuggerMod/src/KismetDebugger.cpp)
- [cppmods/KismetDebuggerMod/src/dllmain.cpp](cppmods/KismetDebuggerMod/src/dllmain.cpp)
- [cppmods/KismetDebuggerMod/xmake.lua](cppmods/KismetDebuggerMod/xmake.lua)
- [cppmods/xmake.lua](cppmods/xmake.lua)

</details>



The Blueprint Mod Loader (`BPModLoaderMod`) is a Lua-based subsystem that enables loading and executing Blueprint mods packaged as `.pak` files. It discovers mod packages in the game's `Content/Paks/LogicMods` directory, spawns Blueprint actors from those packages, and executes their lifecycle methods.

For information about creating Lua mods or C++ mods, see [Lua Modding System](5.1) and [C++ Modding System](5.2) respectively. For general mod installation and directory structure, see [Mod Installation and Directory Structure](5.4).

---

## System Architecture

The Blueprint Mod Loader operates as a Lua mod that orchestrates the discovery, configuration, and spawning of Blueprint-based mods. It consists of two primary components:

1.  **BPModLoaderMod** - The core loader that handles mod discovery, configuration, and actor spawning [assets/Mods/BPModLoaderMod/Scripts/main.lua:1-301]().
2.  **BPML_GenericFunctions** - A companion mod that provides utility functions callable from Blueprint mods via custom events [assets/Mods/BPML_GenericFunctions/Scripts/main.lua:1-67]().

### Component Interaction

```mermaid
graph TB
    subgraph "UE4SS_Runtime_Code_Space"
        LuaMod["BPModLoaderMod<br/>(main.lua)"]
        GenericFuncs["BPML_GenericFunctions<br/>(main.lua)"]
    end
    
    subgraph "Game_Directory_Structure"
        LogicMods["Content/Paks/LogicMods/"]
        PakFiles["*.pak Files"]
        ConfigFiles["config.lua Files"]
        LoadOrder["load_order.txt"]
    end
    
    subgraph "Unreal_Engine_Entity_Space"
        AssetRegistry["AssetRegistryHelpers"]
        World["UWorld"]
        SpawnActor["SpawnActor"]
    end
    
    subgraph "Blueprint_Mod_Runtime"
        ModActor["ModActor_C Instances"]
        PreBeginPlay["PreBeginPlay()"]
        PostBeginPlay["PostBeginPlay()"]
        CustomEvents["Custom Events<br/>PrintToModLoader<br/>ConstructPersistentObject"]
    end
    
    LuaMod -->|"Scans"| LogicMods
    LogicMods --> PakFiles
    LogicMods --> ConfigFiles
    LogicMods --> LoadOrder
    
    LuaMod -->|"Reads"| ConfigFiles
    LuaMod -->|"Reads"| LoadOrder
    
    LuaMod -->|"GetAsset()"| AssetRegistry
    AssetRegistry -->|"Returns UClass"| LuaMod
    
    LuaMod -->|"SpawnActor()"| World
    World --> ModActor
    
    LuaMod -->|"Calls"| PreBeginPlay
    LuaMod -->|"Hooks"| PostBeginPlay
    
    GenericFuncs -->|"RegisterCustomEvent()"| CustomEvents
    ModActor -->|"Invokes"| CustomEvents
```

Sources: [assets/Mods/BPModLoaderMod/Scripts/main.lua:1-301](), [assets/Mods/BPML_GenericFunctions/Scripts/main.lua:1-67]()

---

## Mod Discovery and Configuration

### Directory Structure

Blueprint mods are stored as `.pak` files in the `Content/Paks/LogicMods` directory within the game installation. The loader scans this directory using the `IterateGameDirectories()` API [assets/Mods/BPModLoaderMod/Scripts/main.lua:115-119](). If the directory does not exist, the loader attempts to create it [assets/Mods/BPModLoaderMod/Scripts/main.lua:122-126]().

```mermaid
graph LR
    GameRoot["Game Root"]
    Content["Content/"]
    Paks["Paks/"]
    LogicMods["LogicMods/"]
    
    Mod1Dir["MyMod1/"]
    Mod1Pak["MyMod1.pak"]
    Mod1Config["config.lua"]
    
    Mod2Pak["MyMod2.pak"]
    
    GameRoot --> Content
    Content --> Paks
    Paks --> LogicMods
    LogicMods --> Mod1Dir
    LogicMods --> Mod2Pak
    Mod1Dir --> Mod1Pak
    Mod1Dir --> Mod1Config
```

Sources: [assets/Mods/BPModLoaderMod/Scripts/main.lua:115-127]()

### Configuration Files

Each mod can optionally provide a `config.lua` file that configures how the mod is loaded. The configuration file sets properties in the global `Mods` table [assets/Mods/BPModLoaderMod/Scripts/main.lua:131-137]().

**Configuration Schema:**

| Property | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `AssetName` | string | No | Name of the Blueprint class to spawn (default: `"ModActor_C"`) [assets/Mods/BPModLoaderMod/Scripts/main.lua:19-20]() |
| `AssetPath` | string | No | Full path to the Blueprint asset (default: `/Game/Mods/{ModName}/ModActor`) [assets/Mods/BPModLoaderMod/Scripts/main.lua:161]() |

**Example config.lua:**

```lua
Mods["MyCustomMod"] = {
    AssetName = "BP_CustomModActor_C",
    AssetPath = "/Game/Mods/MyCustomMod/BP_CustomModActor"
}
```

If no configuration file is provided, the loader applies default values [assets/Mods/BPModLoaderMod/Scripts/main.lua:149-163]().

### Default Configuration

```lua
DefaultModConfig.AssetName = "ModActor_C"
DefaultModConfig.AssetNameAsFName = UEHelpers.FindOrAddFName("ModActor_C")
-- AssetPath is auto-generated as: /Game/Mods/{ModName}/ModActor
```

Sources: [assets/Mods/BPModLoaderMod/Scripts/main.lua:19-21](), [assets/Mods/BPModLoaderMod/Scripts/main.lua:158-162]()

---

## Load Order Management

### Load Order File

The `Mods/BPModLoaderMod/load_order.txt` file specifies the order in which Blueprint mods should be loaded [assets/Mods/BPModLoaderMod/Scripts/main.lua:54]().

**load_order.txt Format:**

```
; Comments start with semicolon
ModName1
ModName2
ModName3
```

Mods listed in `load_order.txt` are assigned priority indices and loaded first. Mods not in the file are loaded afterwards in arbitrary order [assets/Mods/BPModLoaderMod/Scripts/main.lua:78-111]().

Sources: [assets/Mods/BPModLoaderMod/Scripts/main.lua:16-17](), [assets/Mods/BPModLoaderMod/Scripts/main.lua:52-76]()

### Load Order Processing

```mermaid
graph TB
    Start["LoadModConfigs()"]
    LoadOrder["LoadModOrder()"]
    SetupOrder["SetupModOrder()"]
    
    ReadFile["Read load_order.txt"]
    PopulateList["Populate ModOrderList"]
    
    AssignPriority["Assign Priority Indices"]
    PriorityMods["Add Priority Mods to OrderedMods"]
    RemainingMods["Add Remaining Mods to OrderedMods"]
    
    Start --> LoadOrder
    LoadOrder --> ReadFile
    ReadFile --> PopulateList
    
    Start --> SetupOrder
    SetupOrder --> AssignPriority
    AssignPriority --> PriorityMods
    PriorityMods --> RemainingMods
```

Sources: [assets/Mods/BPModLoaderMod/Scripts/main.lua:78-111]()

---

## Asset Loading and Actor Spawning

### Asset Registry Integration

The loader uses Unreal Engine's Asset Registry system to resolve Blueprint class references [assets/Mods/BPModLoaderMod/Scripts/main.lua:238-253]().

### AssetData Structure

The structure of `AssetData` varies by Unreal Engine version to accommodate changes in engine internals, specifically handling the shift in property locations between UE4 and UE5.1+ [assets/Mods/BPModLoaderMod/Scripts/main.lua:197-206]().

### Spawning Process

The loader identifies the correct `UClass` via `AssetRegistryHelpers:GetAsset(AssetData)` and then calls `World:SpawnActor` [assets/Mods/BPModLoaderMod/Scripts/main.lua:208-223]().

```mermaid
sequenceDiagram
    participant Loader as BPModLoaderMod
    participant AR as AssetRegistryHelpers
    participant World as UWorld
    participant Actor as ModActor_C
    
    Loader->>AR: GetAsset(AssetData)
    AR-->>Loader: UClass (Blueprint)
    
    Loader->>World: SpawnActor(ModClass, {}, {})
    World-->>Loader: Actor Instance
    
    Loader->>Actor: PreBeginPlay()
    Note over Actor: Execute pre-initialization logic
    
    Note over Loader: Hook fires later
    Loader->>Actor: PostBeginPlay()
    Note over Actor: Execute post-initialization logic
```

Sources: [assets/Mods/BPModLoaderMod/Scripts/main.lua:184-236](), [assets/Mods/BPModLoaderMod/Scripts/main.lua:275-290]()

---

## Lifecycle Callbacks

Blueprint mod actors receive two lifecycle callbacks:

### PreBeginPlay

Called immediately after the actor is spawned, before the game's normal `BeginPlay` sequence [assets/Mods/BPModLoaderMod/Scripts/main.lua:228-234]().

### PostBeginPlay

Called via a hook registered on `RegisterBeginPlayPostHook`, which fires after the actor's normal `BeginPlay` has completed [assets/Mods/BPModLoaderMod/Scripts/main.lua:275-290]().

---

## Loading Triggers

Blueprint mods are loaded at three different points:

1.  **Map Load Hook**: `RegisterLoadMapPostHook` triggers `LoadMods` when a map finishes loading [assets/Mods/BPModLoaderMod/Scripts/main.lua:292-294]().
2.  **Initial Load**: If the game is already running, `ExecuteInGameThread` checks for existing actors and triggers loading [assets/Mods/BPModLoaderMod/Scripts/main.lua:296-301]().
3.  **Manual Load**: The `INS` key triggers a manual reload via `RegisterKeyBind` [assets/Mods/BPModLoaderMod/Scripts/main.lua:269-273]().

---

## Generic Blueprint Functions

The `BPML_GenericFunctions` mod provides utility functions that Blueprint mods can invoke via `RegisterCustomEvent` [assets/Mods/BPML_GenericFunctions/Scripts/main.lua:29-67]().

### Available Custom Events

| Event Name | Parameters | Return | Description |
| :--- | :--- | :--- | :--- |
| `PrintToModLoader` | `FString Message` | None | Logs a message to the UE4SS console with the mod name prefix [assets/Mods/BPML_GenericFunctions/Scripts/main.lua:29-42]() |
| `ConstructPersistentObject` | `UClass Class` | `UObject` | Creates a persistent object that survives garbage collection by using the `GarbageCollectionKeepFlags` [assets/Mods/BPML_GenericFunctions/Scripts/main.lua:45-67]() |

Sources: [assets/Mods/BPML_GenericFunctions/Scripts/main.lua:29-67]()

---

## Debugging and Troubleshooting

### Verbose Logging

Enable verbose logging by setting `VerboseLogging = true` in the script to see detailed load information and mod discovery logs [assets/Mods/BPModLoaderMod/Scripts/main.lua:3]().

### Kismet Debugger Integration

For deeper inspection of Blueprint execution, the `KismetDebuggerMod` (C++) hooks the Unreal Engine bytecode interpreter (`GNatives_Internal`) to provide a debugging interface [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:46-86](). It allows setting breakpoints on specific instructions within `UFunction` script data [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:120-142]().

The debugger captures the execution context including the `FFrame` stack and current `UObject` context [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:16-21]().

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:46-142](), [assets/Mods/BPModLoaderMod/Scripts/main.lua:3](), [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:16-21]()

---

# Page: Mod Installation and Directory Structure

# Mod Installation and Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/Mods/CheatManagerEnablerMod/Scripts/main.lua](assets/Mods/CheatManagerEnablerMod/Scripts/main.lua)
- [assets/Mods/ConsoleCommandsMod/Scripts/main.lua](assets/Mods/ConsoleCommandsMod/Scripts/main.lua)
- [assets/Mods/LineTraceMod/Scripts/main.lua](assets/Mods/LineTraceMod/Scripts/main.lua)
- [assets/Mods/SplitScreenMod/Scripts/main.lua](assets/Mods/SplitScreenMod/Scripts/main.lua)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/cpp-api.md](docs/cpp-api.md)
- [docs/cpp-api/cpp-examples.md](docs/cpp-api/cpp-examples.md)
- [docs/guides/creating-a-c++-mod.md](docs/guides/creating-a-c++-mod.md)
- [docs/guides/creating-a-lua-mod.md](docs/guides/creating-a-lua-mod.md)
- [docs/guides/creating-gui-tabs-with-c++-mod.md](docs/guides/creating-gui-tabs-with-c++-mod.md)
- [docs/guides/installing-a-c++-mod.md](docs/guides/installing-a-c++-mod.md)
- [docs/lua-api.md](docs/lua-api.md)
- [docs/lua-api/global-functions/print.md](docs/lua-api/global-functions/print.md)

</details>



This document covers the technical implementation of mod discovery, installation, and directory management within UE4SS. It details how the system locates mods across multiple paths, handles the `mods.txt` configuration, and manages the directory lifecycle.

## Mod Directory Architecture

UE4SS utilizes a hierarchical directory structure. By default, the system looks for a `Mods/` directory relative to the `UE4SS.dll` location.

### Standard Structure
```
GameName/Binaries/Win64/
├── dwmapi.dll (Proxy)
└── ue4ss/
    ├── UE4SS.dll
    ├── UE4SS-settings.ini
    └── Mods/
        ├── mods.txt
        ├── MyLuaMod/
        │   └── scripts/main.lua
        └── MyCppMod/
            └── dlls/main.dll
```

### Mod Type Requirements
1.  **Lua Mods**: Must contain `scripts/main.lua` [UE4SS/src/Mod/Mod.cpp:14]().
2.  **C++ Mods**: Must contain `dlls/main.dll` or a DLL named after the mod folder (e.g., `MyAwesomeMod/dlls/MyAwesomeMod.dll`) [docs/guides/installing-a-c++-mod.md:9-19]().
3.  **Blueprint Mods**: Handled by the `BPModLoaderMod` subsystem. This mod specifically searches for `.pak` files in the game's `Content/Paks/LogicMods` directory [assets/Mods/BPModLoaderMod/Scripts/main.lua:113-126]().

Sources: [UE4SS/include/Mod/Mod.hpp:27-46](), [assets/Mods/BPModLoaderMod/Scripts/main.lua:113-163](), [docs/guides/installing-a-c++-mod.md:9-19]()

## Mod Discovery and Path Resolution

UE4SS supports multiple mod root directories via configuration and environment variables. This allows for shared mod libraries or developer-specific paths.

### Path Priority and Data Flow
The system aggregates mod paths from three sources in descending order of priority:
1.  **Environment Variable**: `UE4SS_MODS_PATHS` (semicolon-separated list). Paths are processed in reverse order (first entry has highest priority) [README.md:41-43]().
2.  **Configuration File**: Entries in `UE4SS-settings.ini` [UE4SS/src/Mod/Mod.cpp:44-47]().
3.  **Default Path**: The `Mods/` folder relative to the UE4SS binary [UE4SS/src/Mod/Mod.cpp:44-47]().

### Discovery Logic Diagram
This diagram shows how `UE4SSProgram` interacts with the base `Mod` class and its specialized implementations during the setup phase.

**Mod Discovery and Entity Mapping**
```mermaid
graph TD
    subgraph "Filesystem Space"
        MTXT["mods.txt"]
        LDIR["Mods/MyLuaMod/scripts/main.lua"]
        CDIR["Mods/MyCppMod/dlls/main.dll"]
        ENV["ENV: UE4SS_MODS_PATHS"]
    end

    subgraph "Code Entity Space (RC Namespace)"
        PROG["UE4SSProgram"]
        MOD_BASE["class Mod"]
        LMOD["class LuaMod"]
        CMOD["class CppMod"]
        SET["SettingsManager"]
    end

    PROG -->|"Queries"| ENV
    PROG -->|"Parses"| MTXT
    PROG -->|"Uses"| SET
    PROG -->|"Instantiates"| LMOD
    PROG -->|"Instantiates"| CMOD
    
    LMOD --|> MOD_BASE
    CMOD --|> MOD_BASE

    LMOD -->|"Loads"| LDIR
    CMOD -->|"Loads"| CDIR
```
Sources: [UE4SS/include/Mod/Mod.hpp:27-46](), [UE4SS/src/Mod/Mod.cpp:44-47](), [README.md:41-43]()

## The mods.txt Configuration

The `mods.txt` file is the central authority for mod state (enabled/disabled) and load order.

### Format and Parsing
The file uses a simple `ModName : State` format:
-   `1`: Enabled
-   `0`: Disabled

```text
; Example mods.txt
MyAwesomeMod : 1
ExperimentalMod : 0
BPModLoaderMod : 1
Keybinds : 1
```

### Loading Order
`UE4SSProgram` processes mods in the order they appear in `mods.txt`. 
- **Priority**: Mods listed higher in the file are initialized first [docs/guides/installing-a-c++-mod.md:39-43]().
- **Blueprint Load Order**: The `BPModLoaderMod` uses its own `load_order.txt` located at `Mods/BPModLoaderMod/load_order.txt` to determine the specific injection order of `.pak` files [assets/Mods/BPModLoaderMod/Scripts/main.lua:53-76]().

Sources: [assets/Mods/BPModLoaderMod/Scripts/main.lua:16-17](), [assets/Mods/BPModLoaderMod/Scripts/main.lua:53-76](), [docs/guides/installing-a-c++-mod.md:39-43]()

## Mod Lifecycle Management

The `UE4SSProgram` class manages the transition of mods through various states. Both Lua and C++ mods share common lifecycle triggers defined in the `Mod` base class.

### Lifecycle Callback Sequence
| Stage | Code Entity / Method | Description |
| :--- | :--- | :--- |
| **Discovery** | `Mod::Mod()` | `Mod` object created in memory [UE4SS/include/Mod/Mod.hpp:55-56](). |
| **Initialization** | `Mod::start_mod()` | Pure virtual. Mod-specific setup logic runs [UE4SS/include/Mod/Mod.hpp:63](). |
| **UE Ready** | `Mod::fire_unreal_init()` | Fired when Unreal Engine structures are scanned and ready [UE4SS/include/Mod/Mod.hpp:78](). |
| **GUI Ready** | `Mod::fire_ui_init()` | Fired when the ImGui backend is initialized [UE4SS/include/Mod/Mod.hpp:80](). |
| **Update** | `Mod::fire_update()` | Main update from the program [UE4SS/include/Mod/Mod.hpp:76](). |
| **Async Update** | `Mod::update_async()` | Used when the main update would block other mods [UE4SS/include/Mod/Mod.hpp:87](). |
| **Shutdown** | `Mod::uninstall()` | Pure virtual. Cleanup before unloading or hot-reload [UE4SS/include/Mod/Mod.hpp:64](). |

### Hot Reload Mechanism
Hot reloading (triggered via `CTRL+R`) forces a complete teardown and rebuild of the mod list.

**Hot Reload State Transition**
```mermaid
stateDiagram-v2
    direction TB
    state "Active State" as S1
    state "UE4SSProgram::uninstall_mods()" as S2
    state "Mod::uninstall()" as S3
    state "UE4SSProgram::setup_mods()" as S4
    
    S1 --> S2: CTRL+R Triggered
    S2 --> S3: Iterate m_mods
    S3 --> S4: Clear m_mods container
    S4 --> S1: Re-scan & Re-initialize
```
Sources: [UE4SS/include/Mod/Mod.hpp:63-70](), [UE4SS/src/Mod/Mod.cpp:79-85]()

## Programmatic Mod Access

Both Lua and C++ provide APIs to interact with the mod directory structure.

### Lua API
- `IterateGameDirectories()`: Used by subsystems like `BPModLoaderMod` to locate `Content/Paks/LogicMods` and other engine paths [assets/Mods/BPModLoaderMod/Scripts/main.lua:115-120]().
- `package.path`: The Lua environment prepends mod-specific directories to the package search path to allow `require` calls [assets/Mods/BPModLoaderMod/Scripts/main.lua:10-11]().

### C++ API
C++ mods can access their own metadata via members of the `Mod` class:
- `m_mod_name`: The name of the mod folder [UE4SS/include/Mod/Mod.hpp:37]().
- `m_mod_path`: The absolute path to the mod folder [UE4SS/include/Mod/Mod.hpp:38]().
- `m_program`: Reference to the `UE4SSProgram` orchestrator [UE4SS/include/Mod/Mod.hpp:33]().

Sources: [UE4SS/include/Mod/Mod.hpp:27-88](), [assets/Mods/BPModLoaderMod/Scripts/main.lua:10-120]()

## Installation Troubleshooting

| Issue | Root Cause | Resolution |
| :--- | :--- | :--- |
| **Mod not loading** | `m_installable` is false | Verify `scripts/main.lua` or `dlls/main.dll` existence [UE4SS/include/Mod/Mod.hpp:41-43](). |
| **BP Mod order incorrect** | `load_order.txt` missing | Create `Mods/BPModLoaderMod/load_order.txt` [assets/Mods/BPModLoaderMod/Scripts/main.lua:73-76](). |
| **Mod ignored by system** | Missing `mods.txt` entry | Add `ModName : 1` to `Mods/mods.txt` [docs/guides/installing-a-c++-mod.md:39-43](). |
| **Path resolution failure** | Incorrect `UE4SS_MODS_PATHS` | Check semicolon separation and path validity [README.md:41-43](). |

Sources: [UE4SS/include/Mod/Mod.hpp:41-43](), [assets/Mods/BPModLoaderMod/Scripts/main.lua:73-76](), [docs/guides/installing-a-c++-mod.md:39-43](), [README.md:41-43]()

---

# Page: Hot Reload and Mod Lifecycle Management

# Hot Reload and Mod Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/Mod/LuaMod.hpp](UE4SS/include/Mod/LuaMod.hpp)
- [UE4SS/include/UE4SSProgram.hpp](UE4SS/include/UE4SSProgram.hpp)
- [UE4SS/src/LuaType/LuaModRef.cpp](UE4SS/src/LuaType/LuaModRef.cpp)
- [UE4SS/src/Mod/LuaMod.cpp](UE4SS/src/Mod/LuaMod.cpp)
- [UE4SS/src/UE4SSProgram.cpp](UE4SS/src/UE4SSProgram.cpp)
- [assets/Changelog.md](assets/Changelog.md)
- [assets/Mods/shared/Types.lua](assets/Mods/shared/Types.lua)
- [deps/first/patternsleuth_bind/src/lib.rs](deps/first/patternsleuth_bind/src/lib.rs)
- [docs/lua-api/classes/mod.md](docs/lua-api/classes/mod.md)

</details>



## Purpose and Scope

This document describes the hot reload system and mod lifecycle management in UE4SS, covering:

- The hot reload system (`Ctrl + R`) and its configuration in `UE4SS-settings.ini` [assets/UE4SS-settings.ini:23-37]().
- Mod lifecycle states (Installable, Installed, Started) and state transitions.
- Lifecycle callbacks for both Lua and C++ mods (`on_unreal_init`, `on_lua_start`, etc.).
- Individual mod control APIs and the asynchronous event queue system.
- Thread-safe mod operations and state persistence through shared variables.

For information about setting up mods and directory structure, see [Mod Installation and Directory Structure](5.4). For details on creating Lua mods, see [Lua Modding System](5.1). For C++ mod development, see [C++ Modding System](5.2).

## Hot Reload System

### Overview

The hot reload system allows developers to reload all mods without restarting the game. When triggered, UE4SS performs a complete uninstall-reinstall cycle: it uninstalls all mods, re-discovers them from the mods directories, and reinstalls them. This is particularly useful during development for iterating on mod code without closing the game client.

### Triggering Hot Reload

Hot reload is triggered by pressing `Ctrl + [HotReloadKey]` (default: `Ctrl + R`). Both the enabling of the feature and the specific key can be configured in `UE4SS-settings.ini` [assets/UE4SS-settings.ini:23-32]():

```ini
[General]
; Whether to reload all mods when the key defined by HotReloadKey is hit.
; Default: 1
EnableHotReloadSystem = 1

; The key that will trigger a reload of all mods.
; The CTRL key is always required.
HotReloadKey = R

; Whether to automatically reload mods when a change is detected.
EnableAutoReloadingLuaMods = 0
```

UE4SS also supports `EnableAutoReloadingLuaMods`, which triggers a reload when file changes are detected in the `Scripts` directory [assets/UE4SS-settings.ini:34-37](). This is managed via the `FilesystemWatcher` [UE4SS/src/UE4SSProgram.cpp:69]().

**Sources**: [UE4SS/include/SettingsManager.hpp:32-34](), [assets/UE4SS-settings.ini:23-37](), [UE4SS/src/SettingsManager.cpp:69-84]()

### Hot Reload Execution Flow

When hot reload is triggered, the following sequence occurs in the `UE4SSProgram` event loop:

1. **Uninstall Phase**: `UE4SSProgram::uninstall_mods()` removes all mods.
   - Fires `on_lua_stop()` callbacks for all C++ mods [UE4SS/src/Mod/CppMod.cpp:140-176]().
   - Calls `uninstall()` on each mod object. For C++ mods, this executes the exported `uninstall_mod` function [UE4SS/src/Mod/CppMod.cpp:90-97]().
   - Clears hooks, callbacks, and delayed actions in the Lua system [UE4SS/include/Mod/LuaMod.hpp:158-164]().
   - Deletes mod objects from the `m_mods` vector [UE4SS/include/UE4SSProgram.hpp:159]().

2. **Discovery Phase**: `UE4SSProgram::setup_mods()` rediscovers mods.
   - Scans directories, including those defined in the `UE4SS_MODS_PATHS` environment variable [assets/Changelog.md:45]().
   - Creates new `LuaMod` and `CppMod` objects.
   - Validates mod structure (e.g., checking for `main.dll` or `main.lua`) and sets the `m_installable` flag [UE4SS/src/Mod/CppMod.cpp:17-35]().

3. **Installation Phase**: Mods are installed and started.
   - `UE4SSProgram::install_cpp_mods()` calls `start_mod()` on C++ mods [UE4SS/src/Mod/CppMod.cpp:67-88]().
   - Fires lifecycle callbacks: `on_unreal_init`, `on_ui_init`, and `on_program_start` [UE4SS/src/Mod/CppMod.cpp:178-200]().
   - `UE4SSProgram::start_lua_mods()` executes `main.lua` for all enabled Lua mods.

```mermaid
sequenceDiagram
    participant User
    participant UE4SSProgram as "UE4SSProgram"
    participant CppMod as "CppMod"
    participant CppUserModBase as "CppUserModBase"
    participant LuaMod as "LuaMod"

    User->>UE4SSProgram: "PressCtrl+R"
    UE4SSProgram->>UE4SSProgram: "uninstall_mods()"
    UE4SSProgram->>CppMod: "fire_on_lua_stop()"
    CppMod->>CppUserModBase: "on_lua_stop()"
    UE4SSProgram->>LuaMod: "uninstall()"
    UE4SSProgram->>CppMod: "uninstall()"
    CppMod->>CppUserModBase: "uninstall_mod()"
    
    UE4SSProgram->>UE4SSProgram: "setup_mods()"
    Note over UE4SSProgram: "Discovery & Validation"
    
    UE4SSProgram->>CppMod: "start_mod()"
    CppMod->>CppUserModBase: "start_mod()"
    UE4SSProgram->>CppMod: "fire_unreal_init()"
    CppMod->>CppUserModBase: "on_unreal_init()"
    
    UE4SSProgram->>LuaMod: "start_mod()"
    LuaMod->>CppMod: "fire_on_lua_start()"
    CppMod->>CppUserModBase: "on_lua_start()"
```

**Title**: Hot Reload Execution Sequence

**Sources**: [UE4SS/src/Mod/CppMod.cpp:42-65](), [UE4SS/src/Mod/CppMod.cpp:90-97](), [UE4SS/src/Mod/CppMod.cpp:140-176](), [UE4SS/include/UE4SSProgram.hpp:159]()

## Mod Lifecycle States

Each mod progresses through several lifecycle states tracked by boolean flags in the `Mod` base class.

### State Flags

| State Flag | Member Variable | Set When | Purpose |
|-----------|-----------------|----------|---------|
| **Installable** | `m_installable` | During discovery | Indicates mod structure is valid (required files found). |
| **Installed** | `m_installed` | After `start_mod()` | Indicates the mod object is fully initialized in memory. |
| **Started** | `m_is_started` | After successful entry | For Lua: `main.lua` executed. For C++: `start_mod` export returned a valid pointer [UE4SS/src/Mod/CppMod.cpp:72](). |

**Sources**: [UE4SS/include/Mod/Mod.hpp:40-45](), [UE4SS/src/Mod/CppMod.cpp:67-88]()

### State Machine

```mermaid
stateDiagram-v2
    [*] --> Discovered: "setup_mods()"
    Discovered --> Installable: "Validation succeeds\n(m_installable = true)"
    Discovered --> NotInstallable: "Validation fails\n(m_installable = false)"
    NotInstallable --> [*]: "Skipped"
    
    Installable --> Installed: "start_mod()"
    Installed --> Started: "Execution succeeds\n(m_is_started = true)"
    
    Started --> Uninstalled: "uninstall()"
    Uninstalled --> [*]: "Cleanup and destruction"
```

**Title**: Mod Lifecycle State Machine

**Sources**: [UE4SS/include/Mod/Mod.hpp:40-45](), [UE4SS/src/Mod/CppMod.cpp:17-50]()

## Lifecycle Callbacks

### C++ Mod Callbacks (`CppUserModBase`)

C++ mods implement the `CppUserModBase` interface and receive events fired by the `CppMod` wrapper class.

| Callback | Code Entity | When Called | Purpose |
|----------|-------------|-------------|---------|
| `on_unreal_init()` | `CppUserModBase::on_unreal_init` | After Unreal Engine integration is ready [UE4SS/src/Mod/CppMod.cpp:178-184]() | Safe to use Unreal types (`UObject`, etc.) |
| `on_ui_init()` | `CppUserModBase::on_ui_init` | After ImGui context is created [UE4SS/src/Mod/CppMod.cpp:186-192]() | Register GUI tabs via `UE4SS_ENABLE_IMGUI()` [UE4SS/include/UE4SSProgram.hpp:28-42]() |
| `on_program_start()` | `CppUserModBase::on_program_start` | After all mods are loaded [UE4SS/src/Mod/CppMod.cpp:194-200]() | Final initialization before mod execution |
| `on_update()` | `CppUserModBase::on_update` | Every frame [UE4SS/src/Mod/CppMod.cpp:202-208]() | Main mod logic loop |
| `on_lua_start()` | `CppUserModBase::on_lua_start` | When a Lua mod starts [UE4SS/src/Mod/CppMod.cpp:99-138]() | Inject functions or variables into Lua states |
| `on_lua_stop()` | `CppUserModBase::on_lua_stop` | Before a Lua mod stops [UE4SS/src/Mod/CppMod.cpp:140-176]() | Clean up Lua-related resources |
| `on_dll_load()` | `CppUserModBase::on_dll_load` | When game loads a DLL [UE4SS/src/Mod/CppMod.cpp:210-216]() | Patch or hook newly loaded modules |

**Sources**: [UE4SS/include/Mod/CppUserModBase.hpp:48-208](), [UE4SS/src/Mod/CppMod.cpp:99-216](), [UE4SS/include/UE4SSProgram.hpp:28-42]()

### Lua Mod Callbacks and Deferrals

Lua mods register for events using global functions. Because Lua is not thread-safe, many operations are deferred to the game thread.

- **`ExecuteInGameThread`**: Queues an action to run during the next engine tick or process event [UE4SS/include/Mod/LuaMod.hpp:156-157](). The default method is configurable via `DefaultExecuteInGameThreadMethod` [assets/UE4SS-settings.ini:64-69]().
- **`NotifyOnNewObject`**: Static construct object callbacks are deferred to `m_pending_notify_on_new_object_callbacks` for thread-safe processing [UE4SS/include/Mod/LuaMod.hpp:163-164]().

**Sources**: [UE4SS/include/Mod/LuaMod.hpp:132-168](), [UE4SS/src/Mod/LuaMod.cpp:129-160](), [assets/UE4SS-settings.ini:64-69]()

## Individual Mod Control

UE4SS supports restarting or uninstalling specific mods without affecting the rest of the system. This is managed through an asynchronous event queue to prevent race conditions during mod iteration.

### Event Queue System

Mod lifecycle operations (start/stop/restart) are queued as `EventCallable` objects in `UE4SSProgram`.

- **`m_queued_events`**: A vector of `std::function<void()>` protected by `m_event_queue_mutex` [UE4SS/include/UE4SSProgram.hpp:140-141]().
- **Processing**: The event loop thread `m_event_loop` processes these events to ensure they do not conflict with mod execution [UE4SS/include/UE4SSProgram.hpp:107]().

### Mod Control Flow (Code Entity Space)

```mermaid
graph TB
    subgraph "ExecutionContexts"
        LuaCall["Lua: RestartMod('ModName')"]
        CppCall["CppMod: queue_reinstall_mod(id)"]
    end

    subgraph "UE4SSProgramOrchestration"
        Queue["m_queued_events"]
        Mutex["m_event_queue_mutex"]
        Loop["m_event_loop"]
    end

    subgraph "ModEntities"
        LMod["LuaMod::uninstall()"]
        CMod["CppMod::uninstall()"]
    end

    LuaCall --> Mutex
    CppCall --> Mutex
    Mutex --> Queue
    Loop --> Queue
    Queue --> LMod
    Queue --> CMod
```

**Title**: Individual Mod Control Flow (Code Entity Space)

**Sources**: [UE4SS/include/UE4SSProgram.hpp:107-143](), [UE4SS/src/Mod/CppMod.cpp:90-97]()

## Implementation Details

### State Persistence: Shared Lua Variables

To allow data to survive a hot reload or a mod restart, UE4SS provides a shared variable system. These variables are stored in a way that allows them to persist across mod reinstalls [docs/lua-api/classes/mod.md:10-15]().

- **Storage**: `LuaMod::SharedLuaVariable` containers store integer or userdata values [UE4SS/include/Mod/LuaMod.hpp:101-110]().
- **Access**: Lua mods use `SetSharedVariable` and `GetSharedVariable` to communicate across states or across reloads [docs/lua-api/classes/mod.md:10-44]().

**Sources**: [docs/lua-api/classes/mod.md:10-44](), [UE4SS/include/Mod/LuaMod.hpp:101-110]()

### Safe Shutdown and Cleanup

When a mod is uninstalled, the system must clean up all active hooks and timers to prevent crashes.

- **Delayed Actions**: `m_delayed_game_thread_actions` and `m_pending_actions` are cleared for the specific mod [UE4SS/include/Mod/LuaMod.hpp:68-99]().
- **UFunction Hooks**: `LuaUnrealScriptFunctionData` entries are marked with `scheduled_for_removal` to ensure the hook dispatcher does not call into a destroyed Lua state [UE4SS/src/Mod/LuaMod.cpp:112-113]().
- **Lua State Cleanup**: `m_main_lua`, `m_async_lua`, and `m_hook_lua` are destroyed, which closes the Lua states and frees associated memory [UE4SS/include/Mod/LuaMod.hpp:39-41]().

**Sources**: [UE4SS/include/Mod/LuaMod.hpp:39-110](), [UE4SS/src/Mod/LuaMod.cpp:112-160]()

---

# Page: Bundled Lua Mods and Shared Libraries

# Bundled Lua Mods and Shared Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/Mod/LuaMod.hpp](UE4SS/include/Mod/LuaMod.hpp)
- [UE4SS/src/LuaType/LuaModRef.cpp](UE4SS/src/LuaType/LuaModRef.cpp)
- [UE4SS/src/Mod/LuaMod.cpp](UE4SS/src/Mod/LuaMod.cpp)
- [assets/Changelog.md](assets/Changelog.md)
- [assets/Mods/CheatManagerEnablerMod/Scripts/main.lua](assets/Mods/CheatManagerEnablerMod/Scripts/main.lua)
- [assets/Mods/ConsoleCommandsMod/Scripts/dump_object.lua](assets/Mods/ConsoleCommandsMod/Scripts/dump_object.lua)
- [assets/Mods/ConsoleCommandsMod/Scripts/main.lua](assets/Mods/ConsoleCommandsMod/Scripts/main.lua)
- [assets/Mods/ConsoleEnablerMod/Scripts/main.lua](assets/Mods/ConsoleEnablerMod/Scripts/main.lua)
- [assets/Mods/LineTraceMod/Scripts/main.lua](assets/Mods/LineTraceMod/Scripts/main.lua)
- [assets/Mods/SplitScreenMod/Scripts/main.lua](assets/Mods/SplitScreenMod/Scripts/main.lua)
- [assets/Mods/shared/Types.lua](assets/Mods/shared/Types.lua)
- [assets/Mods/shared/UEHelpers/UEHelpers.lua](assets/Mods/shared/UEHelpers/UEHelpers.lua)
- [assets/Mods/shared/jsbProfiler/jsbProfi.lua](assets/Mods/shared/jsbProfiler/jsbProfi.lua)
- [docs/lua-api/classes/mod.md](docs/lua-api/classes/mod.md)
- [docs/lua-api/table-definitions/efindname.md](docs/lua-api/table-definitions/efindname.md)

</details>



## Purpose and Scope
This page documents the first-party Lua mods and shared utility libraries shipped within the `assets/Mods` directory of UE4SS. These components provide ready-to-use solutions for common Unreal Engine modding tasks—such as enabling the developer console, managing split-screen, performing raycasts, and accessing common engine singletons—while serving as reference implementations for custom mod development.

---

## 1. Shared Libraries (`UEHelpers` and `Types`)

The `assets/Mods/shared/` directory contains foundational libraries required by many bundled and user-created mods. 

### `UEHelpers` Library
`UEHelpers.lua` abstracts repetitive reflection queries into clean, cached Lua functions. It standardizes access to critical Unreal Engine singletons like `UEngine`, `UGameInstance`, `UWorld`, and `APlayerController`.

*   `UEHelpers.GetEngine()`: Fetches and caches the main `UEngine` instance using `FindFirstOf("Engine")`.
*   `UEHelpers.GetGameInstance()`: Retrieves the `UGameInstance` singleton.
*   `UEHelpers.GetPlayerController()`: Iterates over controllers via `FindAllOf("PlayerController")` or `FindAllOf("Controller")` to find a valid local player controller.
*   `UEHelpers.GetWorld()`: Resolves the active `UWorld` via the player controller or game instance.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Get Player Controller"]
        B["Get Active World"]
        C["Get Engine Instance"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D["UEHelpers.GetPlayerController()"] -->|Calls| E["FindAllOf(\"PlayerController\")"]
        B -->|Calls| F["PlayerController:GetWorld()"]
        C -->|Calls| G["FindFirstOf(\"Engine\")"]
    end

    A --> D
    B --> F
    C --> G

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `assets/Mods/shared/UEHelpers/UEHelpers.lua:31-157`*

### `Types` Library
`Types.lua` provides comprehensive enumeration tables mapping Windows virtual key codes and Unreal Engine object metadata to Lua tables.
*   `Key`: Defines hex values for mouse buttons, keyboard numbers, alphabet keys, and function keys (e.g., `Key.Tilde = 0xC0`, `Key.F1 = 0x70`).
*   `EObjectFlags`: Maps bitmask flags for object states (e.g., `RF_Public = 0x00000001`, `RF_ClassDefaultObject = 0x00000010`).
*   `PropertyTypes`: Lists supported reflection property types (`ObjectProperty`, `IntProperty`, `ArrayProperty`, etc.).

*Sources: `assets/Mods/shared/Types.lua:3-242`*

---

## 2. Core Bundled Lua Mods

UE4SS ships with several production-ready Lua mods located in `assets/Mods/`. Each mod demonstrates specific capabilities of the Lua API, such as hook registration, console manipulation, and input handling.

### ConsoleEnablerMod
`ConsoleEnabler` forces the initialization of the in-game developer console (`UConsole`) and remaps input keys (defaulting to Tilde and F10) in `UInputSettings`.

*   **Initialization**: Checks if `GameViewport.ViewportConsole` exists; if missing, constructs a new `UConsole` instance using `StaticConstructObject`.
*   **Hooking**: Hooks into `/Script/Engine.PlayerController:ClientRestart` to ensure the console is recreated or remapped if viewport changes occur dynamically.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        H1["Check Console Existence"]
        H2["Construct UConsole"]
        H3["Remap Console Keys"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        H1 --> I1["StaticFindObject(\"/Script/Engine.Console\")"]
        H2 --> I2["StaticConstructObject(ConsoleClass, GameViewport)"]
        H3 --> I3["InputSettings.ConsoleKeys"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `assets/Mods/ConsoleEnablerMod/Scripts/main.lua:20-88`*

### CheatManagerEnablerMod
`CheatManagerEnabler` ensures that a valid `CheatManager` instance is attached to the local `PlayerController`, enabling standard cheat commands in games where they have been stripped or disabled.

*   **Logic**: Hooks `/Script/Engine.PlayerController:ClientRestart`. If `PlayerController.CheatManager` is invalid, it retrieves `PlayerController.CheatClass` (falling back to `/Script/Engine.CheatManager`), instantiates it via `StaticConstructObject`, and assigns it.

*Sources: `assets/Mods/CheatManagerEnablerMod/Scripts/main.lua:3-32`*

### SplitScreenMod
`SplitScreenMod` enables split-screen gameplay and provides shortcuts to spawn, destroy, and teleport secondary player controllers.

*   **Configuration**: Modifies `GetGameMapsSettings().bUseSplitscreen = true` and configures gamepad ID offsets.
*   **Actions**: Registers keybinds (`CTRL+Y`, `CTRL+U`, `CTRL+I`) using `RegisterKeyBind` to invoke `UGameplayStatics:CreatePlayer` and `UGameplayStatics:RemovePlayer` inside game-thread wrappers (`ExecuteInGameThread`).

*Sources: `assets/Mods/SplitScreenMod/Scripts/main.lua:12-111`*

### LineTraceMod
`LineTraceMod` performs single-line raycasts originating from the player camera forward vector.

*   **Raycasting**: Utilizes `GetKismetSystemLibrary():LineTraceSingle` with version-conditional handling of `HitResult` structures across Unreal Engine 4 and 5 (handling `HitObjectHandle` changes).
*   **Trigger**: Bound to `Key.F3` via `RegisterKeyBind`.

*Sources: `assets/Mods/LineTraceMod/Scripts/main.lua:11-79`*

### ConsoleCommandsMod & Supporting Utilities
`ConsoleCommandsMod` acts as a container for diagnostic and utility scripts.
*   `dump_object.lua`: Dumps properties and reflection data of targeted objects.
*   `set.lua`: Utility functions for modifying object properties at runtime.
*   `summon_unloaded_assets.lua`: Forces streaming or spawning of unloaded assets.

*Sources: `assets/Mods/ConsoleCommandsMod/Scripts/main.lua:1-12`*

### Additional Bundled Mods
*   **Keybinds**: General framework for mapping arbitrary Windows virtual keys to Lua callbacks.
*   **ActorDumper**: Iterates through active world actors and serializes their hierarchy/properties to disk.
*   **jsbLuaProfiler**: Integrates performance profiling routines (`jsbProfi.lua`) to benchmark Lua functions and engine bindings.

*Sources: `assets/Mods/shared/jsbProfiler/jsbProfi.lua:1-50`*

---

## 3. Mod Interoperability and Shared Variables

Bundled and user mods communicate across isolated Lua states using the `ModRef` global object and shared variables managed by `LuaMod`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        S1["Set Shared Variable"]
        S2["Get Shared Variable In Another Mod"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        S1 --> T1["ModRef:SetSharedVariable(VariableName, Value)"]
        S2 --> T2["ModRef:GetSharedVariable(VariableName)"]
        T1 --> T3["RC::LuaMod::m_shared_lua_variables"]
        T2 --> T3
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [UE4SS/src/LuaType/LuaModRef.cpp:61-124](), [docs/lua-api/classes/mod.md:10-44]()*,

*   `ModRef:SetSharedVariable(name, value)`: Stores primitive types, `lightuserdata`, or valid `UObject` references in a static program-wide map (`RC::LuaMod::m_shared_lua_variables`).
*   `ModRef:GetSharedVariable(name)`: Retrieves stored state across separate mod scopes, commonly used by helper libraries to cache singleton lookups.

*Sources: [UE4SS/src/LuaType/LuaModRef.cpp:61-153](), [assets/Mods/shared/UEHelpers/UEHelpers.lua:14-26]()*

---

# Page: Development and Debugging Tools

# Development and Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/GUI/GLFW3_OpenGL3.hpp](UE4SS/include/GUI/GLFW3_OpenGL3.hpp)
- [UE4SS/include/GUI/GUI.hpp](UE4SS/include/GUI/GUI.hpp)
- [UE4SS/include/GUI/LuaDebugger.hpp](UE4SS/include/GUI/LuaDebugger.hpp)
- [UE4SS/include/GUI/Windows.hpp](UE4SS/include/GUI/Windows.hpp)
- [UE4SS/src/GUI/GLFW3_OpenGL3.cpp](UE4SS/src/GUI/GLFW3_OpenGL3.cpp)
- [UE4SS/src/GUI/GUI.cpp](UE4SS/src/GUI/GUI.cpp)
- [UE4SS/src/GUI/LuaDebugger.cpp](UE4SS/src/GUI/LuaDebugger.cpp)
- [UE4SS/src/GUI/Windows.cpp](UE4SS/src/GUI/Windows.cpp)

</details>



This section covers the GUI-based development and debugging tools provided by UE4SS for inspecting, modifying, and debugging Unreal Engine games at runtime. These tools provide real-time introspection of game state, Lua script debugging, Blueprint bytecode analysis, and data extraction capabilities built on top of Dear ImGui.

For information about the Lua API that mods use to interact with the game, see [Lua Global Functions Reference](#10.1). For information about the mod loading system itself, see [Modding Framework](#5).

Sources: [UE4SS/src/GUI/GUI.cpp:30-175](), [UE4SS/include/GUI/GUI.hpp:1-252]()

## Overview

UE4SS includes a comprehensive suite of development tools integrated into a unified ImGui-based user interface (`RC::GUI::DebuggingGUI`) [UE4SS/src/GUI/GUI.cpp:56-81](). These tools operate within the game process and provide direct access to engine internals through the Unreal object system and registered mod states.

The debugging tools ecosystem consists of major subsystem components managed through tab registrations and render loops:

| Component | Class / Namespace | Purpose |
|-----------|-------------------|---------|
| LiveView | `RC::GUI::LiveView` | Real-time object inspector with property editing and watches [UE4SS/include/GUI/LiveView.hpp:1-263]() |
| Lua Debugger | `RC::GUI::LuaDebugger` | Full-featured Lua script debugger with breakpoints, call stacks, and REPL [UE4SS/include/GUI/LuaDebugger.hpp:133-145]() |
| Kismet Debugger | External Mod / Hook | Blueprint bytecode debugger and script disassembly rendering |
| Console System | `RC::GUI::Console` | Command execution, search box, and debug output [UE4SS/include/GUI/Console.hpp:1-49]() |
| Dumpers | `RC::GUI::Dumpers` | SDK header generation and data extraction utilities [UE4SS/include/GUI/Dumpers.hpp:1-24]() |

Sources: [UE4SS/src/GUI/GUI.cpp:81-175](), [UE4SS/include/GUI/GUI.hpp:198-236](), [UE4SS/include/GUI/LuaDebugger.hpp:133-145]()

## Architecture Overview

The debugging tools integrate with the UE4SS core program through event queues, render loops, and thread synchronization. The core rendering loop is orchestrated by `RC::GUI::DebuggingGUI::on_update()`, which manages window states and tab bars [UE4SS/src/GUI/GUI.cpp:57-81]().

```mermaid
graph TB
    subgraph "Core System"
        UE4SSProgram["RC::UE4SSProgram"]
        EventLoop["Queue Event / Thread Sync"]
    end
    
    subgraph "GUI Framework Namespace RC::GUI"
        DebuggingGUI["RC::GUI::DebuggingGUI"]
        OSBackend["RC::GUI::OSBackendBase<br/>Backend_Windows"]
        GfxBackend["RC::GUI::GfxBackendBase<br/>Backend_DX11 / Backend_GLFW3_OpenGL3"]
    end
    
    subgraph "Debugging Tools Subsystem"
        LiveView["RC::GUI::LiveView"]
        LuaDebugger["RC::GUI::LuaDebugger"]
        Console["RC::GUI::Console"]
        Dumpers["RC::GUI::Dumpers"]
    end
    
    UE4SSProgram --> DebuggingGUI
    DebuggingGUI --> OSBackend
    DebuggingGUI --> GfxBackend
    DebuggingGUI --> LiveView
    DebuggingGUI --> LuaDebugger
    DebuggingGUI --> Console
    DebuggingGUI --> Dumpers
    EventLoop --> UE4SSProgram
```

**Debugging Tools Architecture and Code Entity Mapping**

The architecture separates window management and rendering backends from the concrete tool implementations. Each tool renders its UI within the main tab bar context established by `RC::GUI::DebuggingGUI::on_update()` [UE4SS/src/GUI/GUI.cpp:81-175]().

Sources: [UE4SS/src/GUI/GUI.cpp:56-175](), [UE4SS/include/GUI/GUI.hpp:63-133]()

## GUI Rendering Backend

UE4SS supports abstract rendering and windowing backends to accommodate various Direct3D and OpenGL contexts found across different Unreal Engine versions and platforms.

```mermaid
graph TB
    subgraph "Backend Abstraction"
        GfxBase["RC::GUI::GfxBackendBase"]
        OSBase["RC::GUI::OSBackendBase"]
    end
    
    subgraph "Concrete Implementations"
        WinBackend["RC::GUI::Backend_Windows<br/>Windows.cpp"]
        DX11Backend["RC::GUI::Backend_DX11<br/>DX11.hpp"]
        OpenGLBackend["RC::GUI::Backend_GLFW3_OpenGL3<br/>GLFW3_OpenGL3.cpp"]
    end
    
    OSBase --> WinBackend
    GfxBase --> DX11Backend
    GfxBase --> OpenGLBackend
    WinBackend --> DX11Backend
```

**Rendering Backend Hierarchy and Classes**

- **OS Backend**: `RC::GUI::Backend_Windows` manages the Win32 window creation, message loop processing, and window procedure message handling (`WndProc`) [UE4SS/src/GUI/Windows.cpp:28-84]().
- **Graphics Backends**: `RC::GUI::Backend_DX11` provides DirectX 11 integration, while `RC::GUI::Backend_GLFW3_OpenGL3` implements OpenGL 3.2 rendering via GLFW and Glad [UE4SS/src/GUI/GLFW3_OpenGL3.cpp:21-57]().
- **Render Modes**: Configured via `RenderMode` (`ExternalThread`, `EngineTick`, or `GameViewportClientTick`) in `UE4SS-settings.ini` [UE4SS/include/GUI/GUI.hpp:25-30]().

Sources: [UE4SS/include/GUI/GUI.hpp:19-50](), [UE4SS/src/GUI/Windows.cpp:28-84](), [UE4SS/src/GUI/GLFW3_OpenGL3.cpp:21-57]()

## Shared Infrastructure

The debugging tools rely on shared infrastructure for safe execution, error tracking, and object introspection. For example, `RC::GUI::LuaDebugger` registers global error callbacks via `RC::LuaMadeSimple::register_error_callback()` to capture script execution faults and retain stack frames [UE4SS/src/GUI/LuaDebugger.cpp:146-160](). Thread safety across UI rendering and background engine threads is enforced via dedicated mutexes and event queue dispatching.

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:146-160](), [UE4SS/include/GUI/LuaDebugger.hpp:133-145]()

## Child Pages

- [LiveView Object Inspector](#6.1) — Document the LiveView system for real-time object inspection, including search, filters, property editing, and watches. For details, see [LiveView Object Inspector](#6.1).
- [Lua Debugger](#6.2) — Explain the Lua debugger features including breakpoints, call stack inspection, local variables, REPL, and error history. For details, see [Lua Debugger](#6.2).
- [Kismet/Blueprint Debugger](#6.3) — Document the Kismet bytecode debugger, GNatives_Internal hooking, breakpoint system, and script disassembly rendering. For details, see [Kismet/Blueprint Debugger](#6.3).
- [Console and Debug Output](#6.4) — Explain the console system, debug output mechanisms, and console command registration. For details, see [Console and Debug Output](#6.4).
- [Object and Data Dumpers](#6.5) — Document the various dumper tools: UHT dumper, C++ header dumper, actor dumper, JSON/object dumpers and their outputs. For details, see [Object and Data Dumpers](#6.5).
- [GUI System and ImGui Integration](#6.6) — Explain the GUI rendering system, ImGui integration, GLFW/OpenGL and Windows backends, fonts, tab registration for C++ mods, and render thread options. For details, see [GUI System and ImGui Integration](#6.6).
- [EventViewer Mod - Call Flow Inspector](#6.7) — Document the EventViewerMod C++ mod that captures and visualizes Unreal Engine call flow in real time, including its middleware/client architecture, filtering system, stack and frequency modes, and persistence. For details, see [EventViewer Mod - Call Flow Inspector](#6.7).

Sources: [UE4SS/src/GUI/GUI.cpp:82-175](), [UE4SS/include/GUI/Dumpers.hpp:1-24]()

---

# Page: LiveView Object Inspector

# LiveView Object Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/FlagsStringifier.hpp](UE4SS/include/FlagsStringifier.hpp)
- [UE4SS/include/GUI/Dumpers.hpp](UE4SS/include/GUI/Dumpers.hpp)
- [UE4SS/include/GUI/LiveView.hpp](UE4SS/include/GUI/LiveView.hpp)
- [UE4SS/include/GUI/LiveView/Filter/ClassNamesFilter.hpp](UE4SS/include/GUI/LiveView/Filter/ClassNamesFilter.hpp)
- [UE4SS/include/GUI/LiveView/Filter/HasProperty.hpp](UE4SS/include/GUI/LiveView/Filter/HasProperty.hpp)
- [UE4SS/include/GUI/LiveView/Filter/HasPropertyType.hpp](UE4SS/include/GUI/LiveView/Filter/HasPropertyType.hpp)
- [UE4SS/include/GUI/LiveView/Filter/IncludeDefaultObjects.hpp](UE4SS/include/GUI/LiveView/Filter/IncludeDefaultObjects.hpp)
- [UE4SS/include/GUI/LiveView/Filter/InstancesOnly.hpp](UE4SS/include/GUI/LiveView/Filter/InstancesOnly.hpp)
- [UE4SS/include/GUI/LiveView/Filter/SearchFilter.hpp](UE4SS/include/GUI/LiveView/Filter/SearchFilter.hpp)
- [UE4SS/src/GUI/LiveView.cpp](UE4SS/src/GUI/LiveView.cpp)
- [deps/first/JSON/include/JSON/Parser/TokenParser.hpp](deps/first/JSON/include/JSON/Parser/TokenParser.hpp)
- [deps/first/JSON/include/JSON/Parser/Tokens.hpp](deps/first/JSON/include/JSON/Parser/Tokens.hpp)
- [deps/first/JSON/src/Parser/Parser.cpp](deps/first/JSON/src/Parser/Parser.cpp)
- [deps/first/JSON/src/Parser/TokenParser.cpp](deps/first/JSON/src/Parser/TokenParser.cpp)
- [docs/feature-overview/live-view.md](docs/feature-overview/live-view.md)

</details>



## Overview

The **LiveView Object Inspector** is a runtime GUI tool implemented via the `LiveView` class that provides real-time inspection, manipulation, and monitoring of Unreal Engine objects during game execution. It enables developers to search for objects, view and edit their properties, track property changes over time, and apply sophisticated filtering rules to narrow down search results.

For information about other debugging tools, see [6.2 Lua Debugger]() and [6.3 Kismet/Blueprint Debugger](). For SDK generation tools, see [6.5 Object and Data Dumpers]().

Sources: [UE4SS/include/GUI/LiveView.hpp:29-166](), [docs/feature-overview/live-view.md:1-13]()

## Architecture and Core Components

The system is built around the `LiveView` class (`RC::GUI::LiveView`), which manages search state, navigation history, and the watch system (`LiveView::Watch`). It relies on Unreal Engine's reflection system (`UObject`, `FProperty`, `FUObjectItem`) to introspect memory.

Title: LiveView System Architecture and Code Mapping
```mermaid
graph TB
    subgraph "Code Entity Space: RC::GUI"
        Main["LiveView Class<br/>(LiveView.hpp:29)"]
        Search["Search State<br/>m_search_by_name_buffer<br/>s_name_to_search_by"]
        History["Navigation History<br/>s_object_view_history<br/>s_currently_selected_object_index"]
        Watches["Watch System<br/>s_watches<br/>s_watch_map"]
    end
    
    subgraph "Unreal Object Listeners"
        CreateListener["FLiveViewCreateListener<br/>NotifyUObjectCreated()"]
        DeleteListener["FLiveViewDeleteListener<br/>NotifyUObjectDeleted()"]
    end
    
    subgraph "Search Results Datastores"
        ResultSet["s_name_search_results<br/>(std::vector)"]
        ResultSetFast["s_name_search_results_set<br/>(std::unordered_set)"]
        FullNameCache["s_object_ptr_to_full_name<br/>(std::unordered_map)"]
    end
    
    subgraph "Filter System Pipeline"
        FilterTypes["SearchFilters<br/>Filter::Types"]
        PreFilters["eval_pre_search_filters()"]
        PostFilters["eval_post_search_filters()"]
    end
    
    subgraph "Persistence and Rendering"
        WatchesMeta["watches/watches.meta.json"]
        FiltersMeta["liveview/filters.meta.json"]
        InfoPanel["render_info_panel()"]
        BottomPanel["render_bottom_panel()"]
        PropertyRender["render_property_value()"]
        WatchesRender["render_watches()"]
    end
    
    Main --> Search
    Main --> History
    Main --> Watches
    
    CreateListener --> ResultSet
    DeleteListener --> ResultSet
    DeleteListener --> Watches
    
    Search --> FilterTypes
    FilterTypes --> PreFilters
    FilterTypes --> PostFilters
    
    Search --> ResultSet
    ResultSet --> ResultSetFast
    
    Main --> WatchesMeta
    Main --> FiltersMeta
    
    Main --> InfoPanel
    Main --> BottomPanel
    InfoPanel --> PropertyRender
    Main --> WatchesRender
    
    ResultSet --> FullNameCache
```

**Key Data Structures:**

| Component | Type | Purpose |
|-----------|------|---------|
| `s_object_view_history` | `std::vector<ObjectOrProperty>` | Stores navigation history for back/forward navigation [UE4SS/src/GUI/LiveView.cpp:68]() |
| `s_name_search_results` | `std::vector<UObject*>` | Ordered list of search results [UE4SS/src/GUI/LiveView.cpp:71]() |
| `s_name_search_results_set` | `std::unordered_set<UObject*>` | Fast lookup for search results membership [UE4SS/src/GUI/LiveView.cpp:72]() |
| `s_watches` | `std::vector<std::unique_ptr<Watch>>` | All active watches [UE4SS/src/GUI/LiveView.cpp:74]() |
| `s_watch_map` | `std::unordered_map<WatchIdentifier, Watch*>` | Fast watch lookup by container+property [UE4SS/src/GUI/LiveView.cpp:75]() |
| `s_watch_containers` | `std::unordered_map<void*, std::vector<Watch*>>` | Watches grouped by container object [UE4SS/src/GUI/LiveView.cpp:76]() |

Sources: [UE4SS/include/GUI/LiveView.hpp:113-146](), [UE4SS/src/GUI/LiveView.cpp:62-88]()

## Object Search System

The search system iterates through the engine's global object array (`guobjectarray_iterator`) or filtered subsets to find objects matching user criteria.

Title: Search Logic Flow and Code Entities
```mermaid
graph TB
    SearchInput["User Search Input<br/>m_search_by_name_buffer"]
    SearchMode{"Search Mode Selection"}
    
    ByName["Search by Name<br/>s_use_regex_for_search"]
    ByAddress["Search by Address<br/>s_search_by_address"]
    ByInheritance["Include Inheritance<br/>s_include_inheritance"]
    
    Iterator{"Iterator Dispatch"}
    GUObjectArray["guobjectarray_iterator()<br/>iterate all objects"]
    ByNameIterator["guobjectarray_by_name_iterator()<br/>iterate s_name_search_results"]
    
    FilterPipeline["Filter Pipeline Execution"]
    PreFilters["eval_pre_search_filters()"]
    NameMatch["Name and Address Matching"]
    PostFilters["eval_post_search_filters()"]
    
    Results["Search Results Storage<br/>s_name_search_results"]
    
    SearchInput --> SearchMode
    SearchMode --> ByName
    SearchMode --> ByAddress
    SearchMode --> ByInheritance
    
    ByName --> Iterator
    ByAddress --> Iterator
    
    Iterator --> GUObjectArray
    Iterator --> ByNameIterator
    
    GUObjectArray --> FilterPipeline
    ByNameIterator --> FilterPipeline
    
    FilterPipeline --> PreFilters
    PreFilters --> NameMatch
    NameMatch --> PostFilters
    PostFilters --> Results
```

### Search Modes

1. **Name Search**: Uses `get_object_full_name_cxx_string` to retrieve object names and performs substring or regex matching [UE4SS/src/GUI/LiveView.cpp:146-173]().
2. **Address Search**: Enabled via `s_search_by_address`. It checks if a hexadecimal input matches an object's memory address or property offset [UE4SS/src/GUI/LiveView.cpp:216-231]().
3. **Inheritance Search**: When `s_include_inheritance` is true, the search iterates through `TSuperStructRange` to match against parent class names [UE4SS/src/GUI/LiveView.cpp:160-173]().

Sources: [UE4SS/src/GUI/LiveView.cpp:136-231](), [UE4SS/include/GUI/LiveView.hpp:84-106]()

## Filter System

The filter system uses a compile-time template-based architecture in `SearchFilter.hpp` that evaluates filters in two phases: pre-search and post-search.

Title: Filter Pipeline and Entity Mapping
```mermaid
graph TB
    FilterTypes["SearchFilters = Types<<br/>InstancesOnly,<br/>NonInstancesOnly,<br/>IncludeDefaultObjects,<br/>DefaultObjectsOnly,<br/>FunctionParamFlags,<br/>ClassNamesFilter,<br/>HasProperty,<br/>HasPropertyType>"]
    
    PreEval["eval_pre_search_filters()"]
    PostEval["eval_post_search_filters()"]
    
    Object["UObject* candidate"]
    
    PrePhase["Pre-Search Filters<br/>(before name matching)"]
    PostPhase["Post-Search Filters<br/>(after name matching)"]
    
    InstancesOnly["InstancesOnly::pre_eval()"]
    NonInstancesOnly["NonInstancesOnly::pre_eval()"]
    IncludeDefault["IncludeDefaultObjects::pre_eval()"]
    DefaultOnly["DefaultObjectsOnly::pre_eval()"]
    
    ClassNames["ClassNamesFilter::post_eval()"]
    HasProp["HasProperty::post_eval()"]
    HasPropType["HasPropertyType::post_eval()"]
    
    FilterTypes --> PreEval
    FilterTypes --> PostEval
    
    Object --> PrePhase
    PrePhase --> PreEval
    PreEval --> InstancesOnly
    PreEval --> NonInstancesOnly
    PreEval --> IncludeDefault
    PreEval --> DefaultOnly
    
    Object --> PostPhase
    PostPhase --> PostEval
    PostEval --> ClassNames
    PostEval --> HasProp
    PostEval --> HasPropType
```

### Built-in Filters

| Filter | Phase | Purpose |
|--------|-------|---------|
| `InstancesOnly` | Pre | Shows only object instances (excludes UClass, UStruct, etc.) [UE4SS/include/GUI/LiveView/Filter/InstancesOnly.hpp:13-16]() |
| `IncludeDefaultObjects` | Pre | Controls whether CDOs and archetypes are shown [UE4SS/include/GUI/LiveView/Filter/IncludeDefaultObjects.hpp:13-18]() |
| `HasProperty` | Post | Shows only objects with specified property names [UE4SS/include/GUI/LiveView/Filter/HasProperty.hpp:16-57]() |
| `HasPropertyType` | Post | Shows only objects with properties of specified types [UE4SS/include/GUI/LiveView/Filter/HasPropertyType.hpp:18-57]() |
| `ClassNamesFilter` | Post | Includes or excludes specific classes [UE4SS/include/GUI/LiveView/Filter/ClassNamesFilter.hpp:16-32]() |

**Filter Evaluation Pattern:**
Filters implement `pre_eval` or `post_eval` static methods. The system uses C++ concepts `CanPreEval` and `CanPostEval` to determine which phase a filter belongs to [UE4SS/include/GUI/LiveView/Filter/SearchFilter.hpp:75-84]().

Sources: [UE4SS/include/GUI/LiveView/Filter/SearchFilter.hpp:40-166](), [UE4SS/src/GUI/LiveView.cpp:53-60](), [UE4SS/include/GUI/LiveView/Filter/HasProperty.hpp:8-58](), [UE4SS/include/GUI/LiveView/Filter/HasPropertyType.hpp:11-58]()

## Property Inspection and Editing

The property viewer allows real-time inspection of `FProperty` values.

Title: Property Rendering Pipeline
```mermaid
graph TB
    SelectObject["select_object()<br/>or select_property()"]
    History["Update s_object_view_history"]
    
    RenderInfo["render_info_panel()"]
    IsObject{"is_object?"}
    
    RenderAsObject["render_info_panel_as_object()"]
    RenderAsProperty["render_info_panel_as_property()"]
    
    ObjectDetails["Display:<br/>- Full name<br/>- Address<br/>- Flags<br/>- Class info"]
    
    PropertyDetails["Display:<br/>- Property type<br/>- Offset<br/>- Size<br/>- Flags"]
    
    RenderProperties["render_properties()"]
    PropertyTree["Iterate FProperty chain"]
    
    RenderValue["render_property_value()"]
    ContainerType{"Container Type"}
    
    ObjectContainer["ContainerType::Object"]
    ArrayContainer["ContainerType::Array"]
    StructContainer["ContainerType::Struct"]
    
    ValueDisplay["Display property value"]
    EditButton["Edit button (editable types)"]
    WatchButton["Watch button"]
    
    SelectObject --> History
    History --> RenderInfo
    
    RenderInfo --> IsObject
    IsObject -->|Yes| RenderAsObject
    IsObject -->|No| RenderAsProperty
    
    RenderAsObject --> ObjectDetails
    RenderAsObject --> RenderProperties
    
    RenderAsProperty --> PropertyDetails
    
    RenderProperties --> PropertyTree
    PropertyTree --> RenderValue
    
    RenderValue --> ContainerType
    ContainerType --> ObjectContainer
    ContainerType --> ArrayContainer
    ContainerType --> StructContainer
    
    ObjectContainer --> ValueDisplay
    ArrayContainer --> ValueDisplay
    StructContainer --> ValueDisplay
    
    ValueDisplay --> EditButton
    ValueDisplay --> WatchButton
```

### Property Value Rendering
The `render_property_value` function handles type-specific display for primitives, objects, structs, arrays, and maps [UE4SS/include/GUI/LiveView.hpp:180-186](). 

**Deferred Editing**: To prevent ImGui ID conflicts during property modification, the system uses `DeferredPropertyEditPopup` [UE4SS/src/GUI/LiveView.cpp:91-102](). This stores the property and container pointers to perform the edit on the next frame. Enum editing is handled similarly via `DeferredEnumEditPopup` [UE4SS/src/GUI/LiveView.cpp:104-115]().

Sources: [UE4SS/include/GUI/LiveView.hpp:169-186](), [UE4SS/src/GUI/LiveView.cpp:91-115]()

## Watch System

The watch system monitors properties and functions for changes, logging them to files and displaying them in a dedicated GUI panel.

### Watch Class Structure
```cpp
struct Watch {
    Output::Targets<Output::FileDevice> output;
    FProperty* property;
    UObject* container;
    StringType object_name;
    StringType property_name;
    StringType property_value;
    bool write_to_file;
    bool enabled;
    // ...
};
```
Sources: [UE4SS/include/GUI/LiveView.hpp:45-81]()

### Function Watches
Functions are watched by registering hooks via `UFunctionCallerWidget`. When a watched function is called, parameter and return value logging is handled. The system stores function hook IDs in `function_hook_ids` [UE4SS/include/GUI/LiveView.hpp:76-77]().

### Thread Safety
The watch system uses `Watch::s_watch_lock` to ensure thread-safe access to watch data, as watches can be updated from the game thread (via hooks) while being rendered on the GUI thread [UE4SS/include/GUI/LiveView.hpp:59](), [UE4SS/src/GUI/LiveView.cpp:66]().

Sources: [UE4SS/include/GUI/LiveView.hpp:34-81](), [UE4SS/src/GUI/LiveView.cpp:66-76]()

## Object Lifecycle Listeners

LiveView maintains search result integrity by listening to `GUObjectArray` events.

*   **FLiveViewCreateListener**: Triggers `NotifyUObjectCreated`. It attempts to add the new object to the current search results if it passes filters.
*   **FLiveViewDeleteListener**: Triggers `NotifyUObjectDeleted`. It removes the object from search results, history, and active watches to prevent use-after-free crashes.

Sources: [UE4SS/src/GUI/LiveView.cpp:79-81](), [UE4SS/include/GUI/LiveView.hpp:138-140]()

---

# Page: Lua Debugger

# Lua Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/GUI/GLFW3_OpenGL3.hpp](UE4SS/include/GUI/GLFW3_OpenGL3.hpp)
- [UE4SS/include/GUI/GUI.hpp](UE4SS/include/GUI/GUI.hpp)
- [UE4SS/include/GUI/LuaDebugger.hpp](UE4SS/include/GUI/LuaDebugger.hpp)
- [UE4SS/include/GUI/Windows.hpp](UE4SS/include/GUI/Windows.hpp)
- [UE4SS/src/GUI/GLFW3_OpenGL3.cpp](UE4SS/src/GUI/GLFW3_OpenGL3.cpp)
- [UE4SS/src/GUI/GUI.cpp](UE4SS/src/GUI/GUI.cpp)
- [UE4SS/src/GUI/LuaDebugger.cpp](UE4SS/src/GUI/LuaDebugger.cpp)
- [UE4SS/src/GUI/Windows.cpp](UE4SS/src/GUI/Windows.cpp)

</details>



The Lua Debugger (`RC::GUI::LuaDebugger`) is a comprehensive development tool for debugging Lua mods within UE4SS. It provides breakpoint-based debugging, stack inspection, local variable visualization, error tracking, interactive REPL execution, and script editing capabilities. The debugger operates as a GUI component that tracks multiple `lua_State` instances simultaneously, allowing inspection and control of script execution without requiring external tools.

For information about the broader development tools ecosystem, see [Development and Debugging Tools](#6). For general Lua modding concepts, see [Lua Modding System](#5.1).

## Architecture Overview

The Lua Debugger is implemented as a singleton class `RC::GUI::LuaDebugger` (`[UE4SS/include/GUI/LuaDebugger.hpp:133-210]()`) that integrates with the `LuaMadeSimple` library's error callback system and Lua's native debug hook mechanism (`lua_sethook`). It tracks multiple Lua states across different mods and coordinates UI panels with background thread execution safely.

Title: "LuaDebugger Architecture and Data Flow"
```mermaid
graph TB
    subgraph "LuaExecution"
        LS["lua_State"] -- "Executing Script" --> DH["debug_hook"]
        DH -- "LINE/CALL/RETURN" --> LEC["lua_error_callback"]
        LEC -- "Captures Error" --> LD["RC::GUI::LuaDebugger"]
    end
    
    subgraph "LuaDebugger Singleton"
        LD -- "Manages" --> SL["m_lua_states"]
        LD -- "Logs" --> EH["m_error_history"]
        LD -- "Evaluates" --> BP["m_breakpoints"]
        LD -- "Controls" --> PS["m_is_paused"]
    end
    
    subgraph "GUI Panels"
        LD --> RS["render_state_list"]
        LD --> SS["render_stack_view"]
        LD --> EL["render_error_log"]
        LD --> DV["render_debug_view"]
        LD --> RP["render_repl"]
        LD --> SE["render_script_editor"]
    end
    
    subgraph "Inspection Utilities"
        LD --> GSL["get_stack_slots"]
        LD --> GCS["get_call_stack"]
        LD --> FVS["format_stack_value_safe"]
    end
```

**Sources:** `[UE4SS/include/GUI/LuaDebugger.hpp:133-210]()`, `[UE4SS/src/GUI/LuaDebugger.cpp:154-181]()`

## Core Data Structures

The debugger relies on structured data types defined in `[UE4SS/include/GUI/LuaDebugger.hpp:29-131]()` to mirror Lua stack frames, breakpoints, and error histories:

| Structure | Code Entity / Purpose | Key Fields |
|-----------|------------------------|------------|
| `LuaStateInfo` | Tracks registered Lua state metadata `[UE4SS/include/GUI/LuaDebugger.hpp:123-131]()` | `lua_state`, `mod_name`, `state_type`, `current_stack`, `is_active` |
| `LuaBreakpoint` | Represents a line breakpoint `[UE4SS/include/GUI/LuaDebugger.hpp:84-91]()` | `source_file`, `line`, `enabled`, `condition`, `hit_count` |
| `LuaErrorRecord` | Captured Lua error context `[UE4SS/include/GUI/LuaDebugger.hpp:112-120]()` | `timestamp`, `mod_name`, `error_message`, `traceback`, `call_stack`, `stack_snapshot` |
| `LuaCallStackEntry` | Call stack frame info `[UE4SS/include/GUI/LuaDebugger.hpp:29-37]()` | `function_name`, `source`, `line_number`, `current_line`, `what`, `name_what` |
| `LuaStackSlot` | Individual stack slot value `[UE4SS/include/GUI/LuaDebugger.hpp:39-47]()` | `index`, `type_name`, `value_preview`, `is_table`, `is_userdata` |
| `LuaLocalVariable` | Local variable at stack frame `[UE4SS/include/GUI/LuaDebugger.hpp:49-57]()` | `name`, `type_name`, `value_preview`, `is_table`, `is_userdata` |
| `LuaStackFrame` | Frame with local variables `[UE4SS/include/GUI/LuaDebugger.hpp:59-68]()` | `function_name`, `source`, `current_line`, `locals` |
| `LuaValueNode` | Tree node for nested table inspection `[UE4SS/include/GUI/LuaDebugger.hpp:71-81]()` | `key`, `type_name`, `value_preview`, `is_expandable`, `children`, `path` |

**Sources:** `[UE4SS/include/GUI/LuaDebugger.hpp:29-131]()`

## State Tracking System

The debugger monitors all `lua_State` instances created by `LuaMod` instances (`[UE4SS/src/GUI/LuaDebugger.cpp:183-206]()`). Each mod can instantiate multiple state types, including `main`, `async`, and `hook` states.

Title: "Lua State Registration and Tracking Flow"
```mermaid
graph LR
    subgraph "LuaMod Lifecycle"
        LM["LuaMod::start_mod"] --> CS["Create lua_State"]
    end
    
    subgraph "RC::GUI::LuaDebugger"
        CS --> RLS["LuaDebugger::register_lua_state"]
        RLS --> LSI["LuaStateInfo"]
        LSI --> MLS["m_lua_states"]
    end
    
    subgraph "Execution & Inspection"
        MLS --> USS["update_state_stack"]
        USS --> GSS["get_stack_slots"]
    end
```

The registration logic (`register_lua_state`) automatically restores debug hooks if a mod had debugging enabled prior to a hot reload event by inspecting `m_debug_enabled_mods` (`[UE4SS/src/GUI/LuaDebugger.cpp:196-200]()`).

**Sources:** `[UE4SS/src/GUI/LuaDebugger.cpp:183-206]()`

## Error Recording System

The debugger integrates with the `LuaMadeSimple` error callback mechanism via `lua_error_callback` (`[UE4SS/src/GUI/LuaDebugger.cpp:146-152]()`), capturing runtime exceptions and traces as `LuaErrorRecord` instances.

Title: "Error Capture Sequence"
```mermaid
sequenceDiagram
    participant LS as lua_State
    participant LMS as LuaMadeSimple
    participant CB as lua_error_callback
    participant LD as RC::GUI::LuaDebugger
    participant EH as m_error_history

    LS->>LMS: "Runtime Error Occurs"
    LMS->>LMS: "pcall_error_handler()"
    LMS->>CB: "notify_error_callbacks(L, msg, traceback)"
    CB->>LD: "record_error(L, error_message, traceback)"
    LD->>LD: "get_call_stack(L) & get_stack_slots(L)"
    LD->>EH: "push_back(LuaErrorRecord)"
```

Error records retain full stack snapshots and tracebacks captured while the Lua stack remains intact (`[UE4SS/include/GUI/LuaDebugger.hpp:112-120]()`). The error handler in `LuaMadeSimple` guarantees traceback generation prior to stack unwinding (`[deps/first/LuaMadeSimple/src/LuaMadeSimple.cpp:39-68]()`).

**Sources:** `[UE4SS/src/GUI/LuaDebugger.cpp:146-152]()`, `[deps/first/LuaMadeSimple/src/LuaMadeSimple.cpp:39-68]()`

## Breakpoint System and Debug Hooks

The breakpoint system utilizes Lua's native debugging hooks (`lua_sethook`) to intercept line execution, calls, and returns.

Title: "Debug Hook and Breakpoint Execution Flow"
```mermaid
graph TB
    LE["Lua Execution"] -- "lua_sethook" --> DH["debug_hook"]
    DH --> CB["check_breakpoint"]
    
    CB -- "Breakpoint Matched" --> PE["Pause Execution"]
    CB -- "No Match" --> CS["Check Step Requested"]
    CS -- "Step Active" --> PE
    
    PE --> CMP["Capture m_paused_stack_frames"]
    CMP --> WFC["Wait for Continue (m_pause_cv)"]
```

**Sources:** `[UE4SS/src/GUI/LuaDebugger.cpp:1161-1324]()`

## Value Formatting for UE4SS Types

The function `format_stack_value_safe` utilizes `get_ue4ss_userdata_info` to parse and format specialized UE4SS C++ userdata types exposed to Lua (`[UE4SS/src/GUI/LuaDebugger.cpp:44-124]()`).

| UE4SS / Lua Type | Formatting Logic / Code Entity | Example Output |
|------------------|--------------------------------|----------------|
| `UObject` (`LuaType::UObject`) | Calls `GetFullName()` on remote object `[UE4SS/src/GUI/LuaDebugger.cpp:49-62]()` | `"BlueprintGeneratedClass /Game/MyActor.MyActor_C"` |
| `Property` (`LuaType::XProperty`) | Inspects property class & `GetFName()` `[UE4SS/src/GUI/LuaDebugger.cpp:64-86]()` | `"IntProperty Health"` |
| `FName` (`LuaType::FName`) | Extracts local `Unreal::FName` string `[UE4SS/src/GUI/LuaDebugger.cpp:88-93]()` | `"MyFunctionName"` |
| `FText` (`LuaType::FText`) | Extracts local `Unreal::FText` string `[UE4SS/src/GUI/LuaDebugger.hpp]()` / `[UE4SS/src/GUI/LuaDebugger.cpp:94-100]()` | `"Localized text"` |
| `FString` (`LuaType::FString`) | Dereferences unreal string pointer `[UE4SS/src/GUI/LuaDebugger.cpp:101-107]()` | `"My string"` |
| `TArray` (`LuaType::TArray`) | Retrieves remote container count `[UE4SS/src/GUI/LuaDebugger.cpp:108-118]()` | `"count=5"` |

**Sources:** `[UE4SS/src/GUI/LuaDebugger.cpp:42-144]()`, `[UE4SS/include/LuaType/LuaUnrealString.hpp:68-72]()`

## Interactive REPL Execution

The REPL component allows developers to execute Lua code snippets interactively within the execution context of a selected `lua_State`.

Title: "REPL Execution Sequence"
```mermaid
sequenceDiagram
    participant GT as GUI Thread
    participant LD as RC::GUI::LuaDebugger
    participant LT as Lua Thread
    participant LS as lua_State

    GT->>LD: "User submits REPL input"
    LD->>LD: "Queue input & set m_repl_pending = true"
    Note over LT: "Next Lua Update Cycle"
    LT->>LS: "luaL_loadstring() & lua_pcall()"
    LT->>LD: "Capture output / error, set m_repl_pending = false"
    GT->>LD: "Display result in history (m_repl_history)"
```

The REPL maintains input histories via `m_repl_input_history` and execution results via `m_repl_history` (`[UE4SS/include/GUI/LuaDebugger.hpp:203-211]`).

**Sources:** `[UE4SS/src/GUI/LuaDebugger.cpp:1835-1912]()`

## Thread Safety Considerations

Because the Lua Debugger operates across the background Lua execution thread, game threads, and the ImGui GUI rendering thread, strict synchronization mechanisms are enforced:

| Mutex / Sync Primitive | Protected Resource / Purpose |
|------------------------|------------------------------|
| `m_states_mutex` | Protects the `m_lua_states` lookup map (`[UE4SS/include/GUI/LuaDebugger.hpp:144]()`) |
| `m_errors_mutex` | Protects the `m_error_history` deque (`[UE4SS/include/GUI/LuaDebugger.hpp:147]()`) |
| `m_breakpoints_mutex` | Protects the `m_breakpoints` vector (`[UE4SS/include/GUI/LuaDebugger.hpp:161]()`) |
| `m_paused_data_mutex` | Protects cached stack frames and slot data (`[UE4SS/include/GUI/LuaDebugger.hpp:179]()`) |
| `m_pause_cv` / `m_pause_mutex` | Condition variable used to pause and resume thread execution (`[UE4SS/include/GUI/LuaDebugger.hpp:170-171]()`) |

**IMPORTANT:** The GUI rendering thread must never manipulate active `lua_State` instances directly during a pause. All inspection data is safely captured on the Lua thread and copied into cache structures for rendering (`[UE4SS/include/GUI/LuaDebugger.hpp:174-175]()`).

**Sources:** `[UE4SS/include/GUI/LuaDebugger.hpp:133-210]()`

---

# Page: Kismet/Blueprint Debugger

# Kismet/Blueprint Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/Mods/BPML_GenericFunctions/Scripts/main.lua](assets/Mods/BPML_GenericFunctions/Scripts/main.lua)
- [assets/Mods/BPModLoaderMod/Scripts/main.lua](assets/Mods/BPModLoaderMod/Scripts/main.lua)
- [assets/Mods/mods.txt](assets/Mods/mods.txt)
- [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp](cppmods/KismetDebuggerMod/include/KismetDebugger.hpp)
- [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp](cppmods/KismetDebuggerMod/src/KismetDebugger.cpp)
- [cppmods/KismetDebuggerMod/src/dllmain.cpp](cppmods/KismetDebuggerMod/src/dllmain.cpp)
- [cppmods/KismetDebuggerMod/xmake.lua](cppmods/KismetDebuggerMod/xmake.lua)
- [cppmods/xmake.lua](cppmods/xmake.lua)

</details>



## Purpose and Scope

The Kismet/Blueprint Debugger provides runtime debugging capabilities for Unreal Engine's Blueprint/Kismet bytecode. It allows developers to set breakpoints, inspect execution state, view call stacks, examine local variables, and step through Blueprint function execution at the bytecode instruction level.

For information about debugging Lua scripts, see [Lua Debugger](#6.2). For general development tools overview, see [Development and Debugging Tools](#6).

Sources: [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:1-127](), [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:1-199]()

---

## Architecture Overview

The Kismet Debugger is implemented as a C++ mod (`KismetDebuggerMod`) that hooks into Unreal Engine's native bytecode execution system (`GNatives_Internal`) to intercept every bytecode instruction (`EExprToken`). It provides an ImGui-based interface for controlling execution and inspecting state.

**Diagram: Kismet Debugger System Architecture**

```mermaid
graph TB
    subgraph "KismetDebuggerMod_Dll"
        [dllmain.cpp] --> [KismetDebuggerMod]
        [KismetDebuggerMod] --> [Debugger]
        [Debugger] --> [BreakpointStore]
        [Debugger] --> [ScriptRenderContext]
    end
    
    subgraph "Hook_System"
        [hook_expr] --> [hook_expr_internal]
        [hook_expr_internal] --> [GNativesOriginal]
    end
    
    subgraph "Unreal_Engine_Runtime"
        [GNatives_Internal] --> [FFrame]
        [FFrame] --> [UFunction]
    end
    
    subgraph "State_Management"
        [PausedContext] --> [context_mutex]
        [should_pause] --> [context_mutex]
    end
    
    subgraph "Persistence"
        [BreakpointStore] --> [glz_json]
    end
    
    [KismetDebuggerMod] -- "register_tab" --> [Debugger]
    [Debugger] -- "enable" --> [hook_expr]
    [hook_expr] -- "hooks" --> [GNatives_Internal]
    [hook_expr_internal] -- "checks" --> [BreakpointStore]
    [hook_expr_internal] -- "updates" --> [PausedContext]
    [ScriptRenderContext] -- "disassembles" --> [UFunction]
```

Sources: [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:1-127](), [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:1-74](), [cppmods/KismetDebuggerMod/src/dllmain.cpp:1-43]()

---

## Core Components

### Debugger Class

The `Debugger` class manages the debugging session lifecycle and GUI rendering. It maintains navigation history, layout state, and references to the `BreakpointStore`.

**Key Members:**
- `m_function_name_map` - Maps function full names to `UFunction*` for navigation [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:63]().
- `m_nav_history` - Back/forward navigation history [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:64]().
- `m_nav_history_index` - Current position in navigation history [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:65]().
- `m_split_left`, `m_split_right` - Layout dimensions for ImGui splitters [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:69-70]().
- `m_last_code` - Pointer to last executed instruction, used to detect position changes [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:72]().
- `m_breakpoints` - Reference to global `BreakpointStore` [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:73]().
- `m_save_path` - Static path for breakpoint persistence [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:76]().

**Key Methods:**
- `enable()` - Initializes hooking system [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:50]().
- `disable()` - Restores original `GNatives_Internal` handlers [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:51]().
- `render()` - Main ImGui rendering loop [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:53]().
- `render_nav_bar()` - Function search and navigation UI [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:54]().
- `nav_to_function()` - Adds function to navigation history [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:56-57]().

Sources: [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:44-77]()

---

### BreakpointStore

The `BreakpointStore` class manages breakpoint storage with dual indexing by both function pointer and function name, allowing breakpoints to persist across game restarts when function pointers change.

**Storage Structure:**

| Map Type | Key Type | Value Type | Purpose |
|----------|----------|------------|---------|
| `m_breakpoints_by_function` | `UFunction*` | `shared_ptr<FunctionBreakpoints>` | Runtime lookup by pointer [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:40]() |
| `m_breakpoints_by_name` | `StringType` | `shared_ptr<FunctionBreakpoints>` | Persistence and cross-session lookup [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:41]() |

Where `FunctionBreakpoints = std::unordered_set<size_t>` (set of bytecode indices) [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:38]().

**Key Methods:**
- `load(path)` - Deserializes breakpoints from JSON using the `glaze` library [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:96-109]().
- `save()` - Serializes breakpoints to JSON [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:110-118]().
- `has_breakpoint(fn, index)` - Checks if an instruction has a breakpoint [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:120-142]().
- `add_breakpoint(fn, index)` - Creates a breakpoint and auto-saves [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:143-195]().

Sources: [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:23-42](), [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:88-199]()

---

## Bytecode Interception Mechanism

The debugger intercepts bytecode execution by hooking entries in the `GNatives_Internal` array, which contains function pointers for each `EExprToken` bytecode instruction handler.

**Diagram: Hook Installation and Execution Flow**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Debugger as "Debugger"
    participant HookAll as "hook_all"
    participant GNatives as "GNatives_Internal"
    participant HookExpr as "hook_expr"
    participant HookInternal as "hook_expr_internal"
    participant Original as "GNativesOriginal"
    participant BP as "BreakpointStore"
    
    User->>Debugger: "enable()"
    Debugger->>HookAll: "Invoke hook_all<EX_Max>()"
    
    loop For each token
        HookAll->>GNatives: "Store original pointer"
        HookAll->>GNatives: "Assign hook_expr"
    end
    
    Note over GNatives: "Blueprint execution..."
    
    GNatives->>HookExpr: "Execute instruction"
    HookExpr->>HookInternal: "hook_expr_internal()"
    
    HookInternal->>BP: "has_breakpoint(fn, index)"
    
    alt Breakpoint hit or paused
        HookInternal->>HookInternal: "Acquire context_mutex"
        HookInternal->>HookInternal: "Sleep until should_next"
    end
    
    HookInternal->>Original: "GNativesOriginal[N]()"
```

**Hook Installation:**

The hook system uses template metaprogramming to generate hooks for all bytecode instructions at compile time [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:76-86]():

```cpp
template <unsigned N> void hook_all() {
    GNativesOriginal[N - 1] = GNatives_Internal[N - 1];
    GNatives_Internal[N - 1] = &hook_expr<N - 1>;
    hook_all<N - 1>();
}
template <> void hook_all<0>() {}
```

**Unified Hook Handler:**

All hooks delegate to `hook_expr_internal()` [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:46-74](), which identifies the current `UFunction` and bytecode index from `FFrame`, checks breakpoints, updates `PausedContext`, and coordinates thread suspension.

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:36-86]()

---

## Execution Control

The debugger uses volatile flags for inter-thread communication between the GUI rendering thread and the game thread executing Blueprint bytecode.

**Control Variables:**

| Variable | Type | Purpose |
|----------|------|---------|
| `should_pause` | `volatile bool` | Signals that execution should pause [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:39]() |
| `should_next` | `volatile bool` | Signals single-step to next instruction [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:40]() |
| `is_hooked` | `volatile bool` | Indicates hooks are active [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:37]() |
| `context` | `std::optional<PausedContext>` | Current paused state [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:41]() |
| `context_mutex` | `std::mutex` | Synchronizes access to `context` [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:42]() |

**State Machine:**

```mermaid
stateDiagram-v2
    [*] --> Running: "enable()"
    Running --> Paused: "Breakpoint hit"
    Paused --> Running: "Continue"
    Paused --> Stepping: "Next step"
    Stepping --> Paused: "Instruction reached"
    Running --> [*]: "disable()"
```

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:36-74]()

---

## GUI Interface and Script Disassembly

The debugger GUI is implemented using ImGui and registered as a tab in the UE4SS GUI system [cppmods/KismetDebuggerMod/src/dllmain.cpp:21-24]().

The `ScriptRenderContext` class renders Blueprint bytecode as human-readable disassembly, handling expression token dispatching via `render_expr()`, property inspection via `render_property()`, and helper stream reads via `read<T>()` [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:79-127]().

Sources: [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:79-127](), [cppmods/KismetDebuggerMod/src/dllmain.cpp:21-24]()

---

# Page: Console and Debug Output

# Console and Debug Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deps/first/DynamicOutput/include/DynamicOutput/Macros.hpp](deps/first/DynamicOutput/include/DynamicOutput/Macros.hpp)
- [deps/first/DynamicOutput/include/DynamicOutput/Output.hpp](deps/first/DynamicOutput/include/DynamicOutput/Output.hpp)
- [deps/first/DynamicOutput/include/DynamicOutput/TestDevice.hpp](deps/first/DynamicOutput/include/DynamicOutput/TestDevice.hpp)
- [deps/first/DynamicOutput/src/DebugConsoleDevice.cpp](deps/first/DynamicOutput/src/DebugConsoleDevice.cpp)
- [deps/first/File/include/File/Enums.hpp](deps/first/File/include/File/Enums.hpp)
- [deps/first/File/include/File/FileDef.hpp](deps/first/File/include/File/FileDef.hpp)
- [deps/first/File/include/File/FileType/LinuxFile.hpp](deps/first/File/include/File/FileType/LinuxFile.hpp)
- [deps/first/File/include/File/FileType/WinFile.hpp](deps/first/File/include/File/FileType/WinFile.hpp)
- [deps/first/File/src/FileType/WinFile.cpp](deps/first/File/src/FileType/WinFile.cpp)
- [deps/first/Helpers/src/SysError.cpp](deps/first/Helpers/src/SysError.cpp)
- [deps/first/String/include/String/StringType.hpp](deps/first/String/include/String/StringType.hpp)
- [docs/guides/using-custom-lua-bindings.md](docs/guides/using-custom-lua-bindings.md)
- [docs/lua-api/global-functions/findobject.md](docs/lua-api/global-functions/findobject.md)
- [docs/lua-api/global-functions/findobjects.md](docs/lua-api/global-functions/findobjects.md)
- [docs/lua-api/global-functions/fname.md](docs/lua-api/global-functions/fname.md)
- [docs/lua-api/global-functions/iterategamedirectories.md](docs/lua-api/global-functions/iterategamedirectories.md)
- [docs/lua-api/global-functions/registerconsolecommandglobalhandler.md](docs/lua-api/global-functions/registerconsolecommandglobalhandler.md)
- [docs/lua-api/global-functions/registerconsolecommandhandler.md](docs/lua-api/global-functions/registerconsolecommandhandler.md)
- [docs/lua-api/global-functions/registerprocessconsoleexecposthook.md](docs/lua-api/global-functions/registerprocessconsoleexecposthook.md)
- [docs/lua-api/global-functions/registerprocessconsoleexecprehook.md](docs/lua-api/global-functions/registerprocessconsoleexecprehook.md)
- [docs/lua-api/global-functions/staticconstructobject.md](docs/lua-api/global-functions/staticconstructobject.md)

</details>



## Purpose and Scope

This document details the console system, debug output mechanisms, and console command registration infrastructure in UE4SS. It covers native console output via `DebugConsoleDevice`, GUI-based log rendering via `Console`, the unified `DynamicOutput` logging framework, graphics/OS backends, and Lua-exposed console command handlers (`RegisterConsoleCommandHandler` and `RegisterConsoleCommandGlobalHandler`).

For GUI debugging tools, see [6.1 LiveView Object Inspector](), [6.2 Lua Debugger](), and [6.3 Kismet/Blueprint Debugger](). For dumpers, see [6.5 Object and Data Dumpers]().

---

## 1. Overview of Console and Logging Mechanisms

UE4SS provides multiple concurrent output channels for diagnostics, logging, and interactive debugging:
- **Simple Console** (`DebugConsoleDevice`): A native Windows console window allocated via `AllocConsole()`.
- **GUI Console** (`Console`): An ImGui-based interactive text editor component embedded in the debugging GUI.
- **Log File**: A persistent file-based output device writing to `UE4SS.log`.
- **DynamicOutput Framework**: A centralized logging coordinator (`RC::Output::Targets` and `RC::Output::DefaultTargets`) that multiplexes strings across registered `OutputDevice` instances [deps/first/DynamicOutput/include/DynamicOutput/Output.hpp:27-102]().

Sources: [deps/first/DynamicOutput/include/DynamicOutput/Output.hpp:27-102](), [deps/first/DynamicOutput/src/DebugConsoleDevice.cpp:15-55]()

---

## 2. Simple Console (`DebugConsoleDevice`) and Terminal Output

The simple console handles native OS-level terminal output, serving as an early diagnostic channel during DLL injection before the graphical user interface initializes.

- **Implementation**: Managed by the `DebugConsoleDevice` class [deps/first/DynamicOutput/src/DebugConsoleDevice.cpp:15-16]().
- **Virtual Terminal Processing**: On Windows, `set_windows_console_out_mode_if_needed` queries `GetStdHandle(STD_OUTPUT_HANDLE)` and enables `ENABLE_VIRTUAL_TERMINAL_PROCESSING` to natively render ANSI escape color sequences [deps/first/DynamicOutput/src/DebugConsoleDevice.cpp:17-33]().
- **Printing Macro**: The `RC_DEVICE_PRINT_FUNC` macro handles platform-specific printing (e.g., `wprintf_s` on Windows for `CharType` / `wchar_t` strings) [deps/first/DynamicOutput/include/DynamicOutput/Macros.hpp:21-31]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ConsolePrintRequest"]
        B["TerminalColorMapping"]
    end

    subgraph "Code Entity Space"
        A --> C["RC::Output::DebugConsoleDevice::receive_with_optional_arg"]
        C --> D["RC::Output::DebugConsoleDevice::set_windows_console_out_mode_if_needed"]
        B --> E["RC::Output::log_level_to_color"]
        C --> F["RC_DEVICE_PRINT_FUNC"]
    end
```
Sources: [deps/first/DynamicOutput/src/DebugConsoleDevice.cpp:17-54](), [deps/first/DynamicOutput/include/DynamicOutput/Macros.hpp:21-31]()

---

## 3. GUI Console (`Console`)

The GUI console renders log messages inside an ImGui tab using an internal text editor widget.

- **Rendering Loop**: Driven by the main GUI coordinator calling `get_console().render()` [UE4SS/src/GUI/GUI.cpp:126]().
- **Filtering**: Implements text filtering via `ImGuiTextFilter` (`m_filter`) to dynamically show or hide log entries matching search queries [UE4SS/src/GUI/Console.cpp:139-142]().
- **Color Mapping**: Translates `Color::Color` enumeration values into ImGui color structures (`ImColor`) via mapping helpers [UE4SS/src/GUI/Console.cpp:144-160]().
- **Auto-Scrolling**: Automatically tracks scroll offsets to lock to the bottom when new logs arrive using `ImGui_AutoScroll` [UE4SS/src/GUI/Console.cpp:135]().

Sources: [UE4SS/src/GUI/Console.cpp:65-160](), [UE4SS/src/GUI/GUI.cpp:82-129]()

---

## 4. DynamicOutput System Architecture

The `DynamicOutput` library abstracts output targets into distinct `OutputDevice` subclasses, allowing runtime broadcasting across files, windows, and custom buffers [deps/first/DynamicOutput/include/DynamicOutput/Output.hpp:27-102]().

**System Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LoggingAPI"]
        B["OutputTarget"]
        C["StringFormatting"]
    end

    subgraph "Code Entity Space"
        A --> D["RC::Output::Targets"]
        A --> E["RC::Output::DefaultTargets"]
        B --> F["RC::Output::OutputDevice"]
        B --> G["RC::Output::DebugConsoleDevice"]
        C --> H["RC::Output::log_level_to_color"]
        C --> I["RC_STD_MAKE_FORMAT_ARGS"]
    end
```
Sources: [deps/first/DynamicOutput/include/DynamicOutput/Output.hpp:27-102](), [deps/first/DynamicOutput/include/DynamicOutput/Macros.hpp:21-31]()

### Log Levels and Color Schemes

UE4SS standardizes log severity using color codes mapped across both ANSI terminal streams and GUI components.

| Color Enum | ANSI Sequence | GUI Color Target |
| :--- | :--- | :--- |
| `Cyan` | `\033[1;36m` | `g_imgui_text_editor_verbose_text_color` |
| `Yellow` | `\033[1;33m` | `g_imgui_text_editor_warning_text_color` |
| `Red` | `\033[1;31m` | `g_imgui_text_editor_error_text_color` |
| `Green` | `\033[1;32m` | `g_imgui_text_green_color` |

Sources: [deps/first/DynamicOutput/include/DynamicOutput/Output.hpp:36-58](), [UE4SS/src/GUI/GUI.cpp:31-48](), [UE4SS/src/GUI/Console.cpp:144-160]()

---

## 5. Console Command Registration

UE4SS allows Lua mods to register custom command handlers that intercept strings typed into the Unreal Engine in-game console.

- **`RegisterConsoleCommandHandler`**: Registers a callback function executed when the specified command is entered in the active context [docs/lua-api/global-functions/registerconsolecommandhandler.md:1-8]().
- **`RegisterConsoleCommandGlobalHandler`**: Registers a global callback executed across all execution contexts whenever the command is invoked [docs/lua-api/global-functions/registerconsolecommandglobalhandler.md:1-5]().
- **Callback Signature**: Handlers receive `FullCommand` (`string`), `Parameters` (`table`), and an `OutputDevice` (`FOutputDevice`) instance, returning a `boolean` indicating whether to halt further handler propagation [docs/lua-api/global-functions/registerconsolecommandhandler.md:10-21]().

Sources: [docs/lua-api/global-functions/registerconsolecommandhandler.md:1-38](), [docs/lua-api/global-functions/registerconsolecommandglobalhandler.md:1-40]()

---

## 6. GUI and Backend Integration

The debugging GUI relies on abstracted graphics and windowing backends to render the console interface without interfering with the host Unreal Engine window.

**GUI Rendering Flow**
```mermaid
sequenceDiagram
    participant P as UE4SSProgram
    participant G as RC::GUI::DebuggingGUI
    participant B as RC::GUI::GfxBackendBase
    participant C as RC::GUI::Console

    P->>G: on_update()
    G->>B: imgui_backend_newframe()
    G->>C: render()
    C->>C: m_text_editor.Render("TextEditor")
    G->>B: render(clear_color)
```
Sources: [UE4SS/src/GUI/GUI.cpp:56-137](), [UE4SS/include/GUI/GUI.hpp:63-100](), [UE4SS/src/GUI/Console.cpp:132-137]()

### Supported Graphics & OS Backends

1.  **Windows OS Backend** (`Backend_Windows`): Manages Win32 window hooks and message processing via `WndProc` [UE4SS/src/GUI/Windows.cpp:28-164]().
2.  **DirectX 11 Backend** (`Backend_DX11`): Implements DirectX 11 presentation hooks for UI overlays [UE4SS/include/GUI/GUI.hpp:21]().
3.  **OpenGL/GLFW Backend** (`Backend_GLFW3_OpenGL3`): Provides cross-platform context rendering for standalone diagnostics [UE4SS/src/GUI/GLFW3_OpenGL3.cpp:21-57]().

Sources: [UE4SS/include/GUI/GUI.hpp:19-49](), [UE4SS/src/GUI/Windows.cpp:28-164](), [UE4SS/src/GUI/GLFW3_OpenGL3.cpp:21-57]()

---

## 7. Debugging Utilities

### Exception Handling and System Errors
File I/O failures and initialization errors format operating system error codes into human-readable strings using the `SysError` utility class.

- **`SysError`**: Encapsulates `GetLastError()` or Win32 `HRESULT` values, formatting them via `std::system_error` [deps/first/Helpers/src/SysError.cpp:18-75]().
- **File Errors**: The `WinFile` class triggers detailed exceptions wrapping `SysError` when Win32 API calls fail [deps/first/File/src/FileType/WinFile.cpp:31-49]().

Sources: [deps/first/Helpers/src/SysError.cpp:18-75](), [deps/first/File/src/FileType/WinFile.cpp:31-49]()

### File Serialization and Identity
The `WinFile` subsystem provides metadata capture to verify file integrity and state changes across sessions.

- **Serialization**: Captures volume serial identifiers, file index tokens, and creation/write timestamps using `GetFileInformationByHandle` [deps/first/File/src/FileType/WinFile.cpp:123-147]().
- **Verification**: `is_deserialized_and_live_equal` validates live disk metadata against cached state headers [deps/first/File/src/FileType/WinFile.cpp:169-182]().

Sources: [deps/first/File/src/FileType/WinFile.cpp:123-182]()

---

# Page: Object and Data Dumpers

# Object and Data Dumpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/Mod/Mod.hpp](UE4SS/include/Mod/Mod.hpp)
- [UE4SS/include/ObjectDumper/ObjectToString.hpp](UE4SS/include/ObjectDumper/ObjectToString.hpp)
- [UE4SS/src/GUI/Dumpers.cpp](UE4SS/src/GUI/Dumpers.cpp)
- [UE4SS/src/Mod/Mod.cpp](UE4SS/src/Mod/Mod.cpp)
- [UE4SS/src/ObjectDumper/ObjectToString.cpp](UE4SS/src/ObjectDumper/ObjectToString.cpp)
- [deps/first/JSON/include/JSON/Array.hpp](deps/first/JSON/include/JSON/Array.hpp)
- [docs/feature-overview/dumpers.md](docs/feature-overview/dumpers.md)
- [docs/lua-api/global-functions/createinvalidobject.md](docs/lua-api/global-functions/createinvalidobject.md)
- [docs/lua-api/global-functions/dumpallactors.md](docs/lua-api/global-functions/dumpallactors.md)
- [docs/lua-api/global-functions/dumpallobjects.md](docs/lua-api/global-functions/dumpallobjects.md)
- [docs/lua-api/global-functions/dumpjmap.md](docs/lua-api/global-functions/dumpjmap.md)
- [docs/lua-api/global-functions/dumpstaticmeshes.md](docs/lua-api/global-functions/dumpstaticmeshes.md)
- [docs/lua-api/global-functions/dumpusmap.md](docs/lua-api/global-functions/dumpusmap.md)
- [docs/lua-api/global-functions/generateluatypes.md](docs/lua-api/global-functions/generateluatypes.md)
- [docs/lua-api/global-functions/generatesdk.md](docs/lua-api/global-functions/generatesdk.md)
- [docs/lua-api/global-functions/generateuhtcompatibleheaders.md](docs/lua-api/global-functions/generateuhtcompatibleheaders.md)

</details>



This page documents UE4SS's runtime object dumping utilities, C++ header generators, UHT dumper, USMAP/JMAP mapping generators, and CSV actor/mesh dumpers. These tools serialize internal Unreal Engine reflection data and object states to disk for reverse engineering, debugging, and asset reconstruction.

---

## 1. Overview and Architecture

The dumper subsystem comprises several specialized serialization components integrated into both Lua global functions and the ImGui debugging interface. 

The following diagram bridges natural language dumper concepts to their concrete C++ implementation entities:

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_ObjectDumper["Object Dumper"]
        NL_USMAPDumper["USMAP Mapping Dumper"]
        NL_JMAPDumper["JMAP Reflection Dumper"]
        NL_ActorMeshDumper["Actor and Mesh CSV Dumper"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Code_ObjectToString["RC::ObjectDumper::object_to_string<br/>UE4SS/src/ObjectDumper/ObjectToString.cpp"]
        Code_USMapGen["RC::USMapGenerator::Generator<br/>USMapGenerator/Generator.hpp"]
        Code_JMapGen["RC::JMapGenerator::Generator<br/>JMapGenerator/JMapGenerator.hpp"]
        Code_GUIDumpers["RC::GUI::Dumpers::generate_actors_csv_file<br/>UE4SS/src/GUI/Dumpers.cpp"]
    end

    NL_ObjectDumper --> Code_ObjectToString
    NL_USMAPDumper --> Code_USMapGen
    NL_JMAPDumper --> Code_JMapGen
    NL_ActorMeshDumper --> Code_GUIDumpers
```

Sources: [UE4SS/src/GUI/Dumpers.cpp:114-160](), [UE4SS/src/ObjectDumper/ObjectToString.cpp:19-76](), [docs/feature-overview/dumpers.md:1-111]()

---

## 2. Object Dumper and String Serialization

The Object Dumper iterates over loaded `UObject` instances and serializes their hierarchy, properties, and flags into `UE4SS_ObjectDump.txt`.

### Implementation and Registries
Object serialization relies on function lookup tables keyed by class type hashes:
- `object_to_string_functions`: Stores flat formatting declarations (`ObjectToStringDecl`) `[UE4SS/src/ObjectDumper/ObjectToString.cpp:23]()`.
- `object_to_string_complex_functions`: Stores complex recursive serialization declarations (`ObjectToStringComplexDecl`) for nested types like arrays and maps `[UE4SS/src/ObjectDumper/ObjectToString.cpp:24]()`.

Trivial formatting is handled by `object_trivial_dump_to_string` and `property_trivial_dump_to_string`, which append memory addresses, full names, and internal flags:
```cpp
auto object_trivial_dump_to_string(void* p_this, StringType& out_line, const CharType* post_delimiter) -> void
```
[UE4SS/src/ObjectDumper/ObjectToString.cpp:61-71]()

### Output Metadata Tags
The output includes short metadata tags representing Unreal Engine member variables:

| Tag | Meaning | Unreal Member Variable |
|-----|---------|------------------------|
| `n` | Name | `NamePrivate` [docs/feature-overview/dumpers.md:79]() |
| `c` | Class | `ClassPrivate` [docs/feature-overview/dumpers.md:80]() |
| `or` | Outer | `OuterPrivate` [docs/feature-overview/dumpers.md:81]() |
| `o` | Offset | `Offset_Internal` [docs/feature-overview/dumpers.md:82]() |
| `owr` | Owner | `Owner` (4.25+) [docs/feature-overview/dumpers.md:83]() |
| `kp` | Key Property | `KeyProp` (`FMapProperty`) [docs/feature-overview/dumpers.md:84]() |
| `vp` | Value Property | `ValueProp` (`FMapProperty`) [docs/feature-overview/dumpers.md:85]() |
| `ai` | Array Inner | `Inner` (`FArrayProperty`) [docs/feature-overview/dumpers.md:96]() |

Sources: [UE4SS/src/ObjectDumper/ObjectToString.cpp:23-93](), [docs/feature-overview/dumpers.md:62-97]()

---

## 3. Actor and Mesh Dumpers

World introspection utilities such as `generate_actors_csv_file` extract spatial and mesh data from actors to CSV format [UE4SS/src/GUI/Dumpers.cpp:114-160]().

### Data Extraction Flow
1. **Actor Filtering**: Iterates through object search results, skipping Class Default Objects (CDOs) `[UE4SS/src/GUI/Dumpers.cpp:121-125]()`.
2. **Root Component Resolution**: Retrieves `RootComponent` and extracts `RelativeLocation`, `RelativeRotation`, and `RelativeScale3D` via `GetValuePtrByPropertyNameInChain` `[UE4SS/src/GUI/Dumpers.cpp:88-112]()`.
3. **Static Mesh Enumeration**: Uses `K2_GetComponentsByClass` with `StaticMeshComponent` to locate assigned static meshes and export their paths `[UE4SS/src/GUI/Dumpers.cpp:148-157]()`.

Sources: [UE4SS/src/GUI/Dumpers.cpp:88-160](), [docs/lua-api/global-functions/dumpstaticmeshes.md:1-10]()

---

## 4. Header Generators and Mapping Tools

UE4SS includes dedicated subsystems for generating C++ headers, UHT-compatible wrappers, and reflection maps.

- **C++ Header Generator**: Generates `.hpp` files containing classes, structs, and enums, controlled by configurations like `DumpOffsetsAndSizes` and `KeepMemoryLayout` [docs/feature-overview/dumpers.md:3-27]().
- **Unreal Header Tool (UHT) Dumper**: Generates UHT-compliant header files (`.h`) to construct mirror `.uproject` structures [docs/feature-overview/dumpers.md:28-61]().
- **USMap Dumper**: Generates `.usmap` mapping files for unversioned property serialization via `DumpUSMAP()` [docs/lua-api/global-functions/dumpusmap.md:1-21]().
- **JMAP Dumper**: Generates `.jmap` JSON reflection dumps containing complete reflection data, property offsets, and vtable layouts via `DumpJMAP()` [docs/lua-api/global-functions/dumpjmap.md:1-25]().

Sources: [docs/feature-overview/dumpers.md:3-61](), [docs/lua-api/global-functions/dumpusmap.md:1-21](), [docs/lua-api/global-functions/dumpjmap.md:1-25]()

---

## 5. Complex Type Serialization Flow

Complex types like arrays and maps require recursive traversal to inspect inner property layouts. 

The following diagram bridges the abstract complex serialization flow to the underlying code entities:

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_ComplexFlow["Recursive Array/Map Property Dumper"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Code_ArrayToStringComplex["RC::ObjectDumper::arrayproperty_to_string_complex<br/>ObjectToString.cpp"]
        Code_MapToStringComplex["RC::ObjectDumper::mapproperty_to_string_complex<br/>ObjectToString.cpp"]
        Code_GetToString["RC::ObjectDumper::get_to_string<br/>ObjectToString.cpp"]
    end

    NL_ComplexFlow --> Code_ArrayToStringComplex
    NL_ComplexFlow --> Code_MapToStringComplex
    Code_ArrayToStringComplex --> Code_GetToString
    Code_MapToStringComplex --> Code_GetToString
```

Sources: [UE4SS/src/ObjectDumper/ObjectToString.cpp:108-166](), [UE4SS/include/ObjectDumper/ObjectToString.hpp:38-42]()

---

# Page: GUI System and ImGui Integration

# GUI System and ImGui Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/GUI/GLFW3_OpenGL3.hpp](UE4SS/include/GUI/GLFW3_OpenGL3.hpp)
- [UE4SS/include/GUI/GUI.hpp](UE4SS/include/GUI/GUI.hpp)
- [UE4SS/include/GUI/ImGuiUtility.hpp](UE4SS/include/GUI/ImGuiUtility.hpp)
- [UE4SS/include/GUI/LuaDebugger.hpp](UE4SS/include/GUI/LuaDebugger.hpp)
- [UE4SS/include/GUI/Windows.hpp](UE4SS/include/GUI/Windows.hpp)
- [UE4SS/include/fonts/FaSolid900.hpp](UE4SS/include/fonts/FaSolid900.hpp)
- [UE4SS/include/fonts/LICENSE_Droid.txt](UE4SS/include/fonts/LICENSE_Droid.txt)
- [UE4SS/include/fonts/LICENSE_Roboto.txt](UE4SS/include/fonts/LICENSE_Roboto.txt)
- [UE4SS/include/fonts/Roboto.hpp](UE4SS/include/fonts/Roboto.hpp)
- [UE4SS/include/fonts/RobotoMono.hpp](UE4SS/include/fonts/RobotoMono.hpp)
- [UE4SS/include/fonts/droidsansfallback.hpp](UE4SS/include/fonts/droidsansfallback.hpp)
- [UE4SS/src/GUI/GLFW3_OpenGL3.cpp](UE4SS/src/GUI/GLFW3_OpenGL3.cpp)
- [UE4SS/src/GUI/GUI.cpp](UE4SS/src/GUI/GUI.cpp)
- [UE4SS/src/GUI/ImGuiUtility.cpp](UE4SS/src/GUI/ImGuiUtility.cpp)
- [UE4SS/src/GUI/LuaDebugger.cpp](UE4SS/src/GUI/LuaDebugger.cpp)
- [UE4SS/src/GUI/Windows.cpp](UE4SS/src/GUI/Windows.cpp)

</details>



## Purpose and Scope

This page documents the GUI rendering system in UE4SS and its integration with the Dear ImGui library. It covers the architecture of the tab-based GUI system, backend abstraction for different graphics and operating system APIs, font loading mechanics, render thread configurations, visual styling, and how C++ mods can register custom GUI tabs.

Sources: [UE4SS/src/GUI/GUI.cpp:1-29](), [UE4SS/include/GUI/GUI.hpp:1-178]()

## ImGui Integration and Backend Abstraction

UE4SS embeds the Dear ImGui library for its debugging and inspection tools [UE4SS/src/GUI/GUI.cpp:26](). To support different game rendering pipelines and operating systems, the GUI layer is decoupled into separate graphics and OS backend interfaces defined in `GUI.hpp`.

### Backend Interfaces
- **`GfxBackendBase`**: Abstract base class defining graphics API operations such as initialization, frame rendering (`render`), device management (`create_device`, `cleanup_device`), and window sizing [UE4SS/include/GUI/GUI.hpp:63-100]().
- **`OSBackendBase`**: Abstract base class managing OS-level windowing, message loops (`exec_message_loop`), window handles, and window position/size [UE4SS/include/GUI/GUI.hpp:102-133]().

### Concrete Backends
- **Graphics Backends**: 
  - `Backend_DX11`: Direct3D 11 rendering pipeline integration [UE4SS/src/GUI/Windows.cpp:41]().
  - `Backend_GLFW3_OpenGL3`: GLFW and OpenGL 3.2 Core Profile rendering pipeline [UE4SS/src/GUI/GLFW3_OpenGL3.cpp:21-34]().
- **OS Backends**:
  - `Backend_Windows`: Win32 native window management, `HWND` creation, and `WndProc` message handling [UE4SS/include/GUI/Windows.hpp:7](), [UE4SS/src/GUI/Windows.cpp:22-164]().
  - `Backend_NoOS`: Stub OS backend used when rendering directly within an existing engine viewport without creating a standalone window [UE4SS/include/GUI/GUI.hpp:135-178]().

Sources: [UE4SS/include/GUI/GUI.hpp:63-178](), [UE4SS/src/GUI/GLFW3_OpenGL3.cpp:21-57](), [UE4SS/src/GUI/Windows.cpp:22-84]()

## Font Management and Typography

The GUI system loads custom fonts and icon sets from embedded byte arrays during initialization. The font atlas incorporates standard typefaces and FontAwesome symbols:
- **Proportional Font**: `Roboto.hpp` [UE4SS/src/GUI/GUI.cpp:22]()
- **Monospace Font**: `RobotoMono.hpp` [UE4SS/src/GUI/GUI.cpp:23]() (`m_texteditor_font` [UE4SS/include/GUI/GUI.hpp:233]())
- **Icons**: FontAwesome (`FaSolid900.hpp`, `IconsFontAwesome5.h`) [UE4SS/src/GUI/GUI.cpp:24-27]()
- **Fallback Font**: `droidsansfallback.hpp` for international character sets [UE4SS/src/GUI/GUI.cpp:25]()

Sources: [UE4SS/src/GUI/GUI.cpp:22-29](), [UE4SS/include/GUI/GUI.hpp:233]()

## GUI System Architecture

### Component Overview

```mermaid
graph TB
    subgraph "OS_and_Gfx_Abstraction"
        OSBase["OSBackendBase"]
        GfxBase["GfxBackendBase"]
        WinBackend["Backend_Windows"]
        DX11Backend["Backend_DX11"]
        GLFWBackend["Backend_GLFW3_OpenGL3"]
    end

    subgraph "Core_GUI_Orchestration"
        DGUI["DebuggingGUI"]
        MainTab["MainWindow"]
        TabBar["MainTabBar"]
    end
    
    subgraph "Built_in_Tabs"
        Console["Console"]
        LiveView["LiveView"]
        Watches["Watches"]
        Dumpers["Dumpers"]
        LuaDebug["LuaDebugger"]
    end

    WinBackend --|> OSBase
    DX11Backend --|> GfxBase
    GLFWBackend --|> GfxBase

    DGUI -->|"owns"| OSBase
    DGUI -->|"owns"| GfxBase
    DGUI -->|"renders"| MainTab
    MainTab --> TabBar
    
    TabBar --> Console
    TabBar --> LiveView
    TabBar --> Watches
    TabBar --> Dumpers
    TabBar --> LuaDebug
```

Sources: [UE4SS/include/GUI/GUI.hpp:217-260](), [UE4SS/src/GUI/GUI.cpp:75-183]()

### Code Entity Mapping

This diagram maps the conceptual GUI lifecycle to specific classes and execution methods in the codebase.

```mermaid
graph LR
    subgraph "Initialization_Space"
        Init["GUI::init()"] -->|"instantiates"| DGUI["RC::GUI::DebuggingGUI"]
        DGUI -->|"calls"| OSInit["OSBackendBase::init()"]
        DGUI -->|"calls"| GfxInit["GfxBackendBase::init()"]
    end

    subgraph "Render_Loop_Space"
        Update["DebuggingGUI::on_update()"] -->|"starts"| Win["ImGui::Begin('MainWindow')"]
        Win -->|"creates"| Tabs["ImGui::BeginTabBar('##MainTabBar')"]
        Tabs -->|"calls"| CRef["Console::render()"]
        Tabs -->|"calls"| LVRef["LiveView::render()"]
        Tabs -->|"calls"| LDRef["LuaDebugger::render()"]
    end

    subgraph "Data_Space"
        Prog["UE4SSProgram"] -->|"contains"| DGUI
        DGUI -->|"manages"| GUITabList["std::vector&lt;shared_ptr&lt;GUITab&gt;&gt; m_tabs"]
    end
```

Sources: [UE4SS/include/GUI/GUI.hpp:231-238](), [UE4SS/src/GUI/GUI.cpp:56-183]()

## Tab Registration for C++ Mods

C++ mods can extend the built-in debugging interface by registering custom ImGui tabs. 

| Feature | Implementation Details |
| :--- | :--- |
| **Container Class** | `GUI::GUITab` represents an individual mod-provided tab [UE4SS/include/GUI/GUI.hpp:8]() |
| **Registration API** | Handled via `DebuggingGUI::add_gui_tab(std::shared_ptr<GUITab> tab)` [UE4SS/include/GUI/GUI.hpp:258]() |
| **Thread Safety** | Tab vector modifications are protected by synchronization mechanisms in `DebuggingGUI` [UE4SS/include/GUI/GUI.hpp:239]() |
| **Removal** | Mods must invoke `remove_gui_tab` during shutdown to unregister and prevent invalid memory access [UE4SS/include/GUI/GUI.hpp:259]() |

Sources: [UE4SS/include/GUI/GUI.hpp:8](), [UE4SS/include/GUI/GUI.hpp:238-259]()

## Rendering Pipeline and Thread Options

### Render Modes
The `RenderMode` enum defines how and when the ImGui draw data is processed [UE4SS/include/GUI/GUI.hpp:25-30]():
1. **`ExternalThread`**: The GUI runs on a separate dedicated thread with its own OS window and message loop [UE4SS/include/GUI/GUI.hpp:27]().
2. **`EngineTick`**: Renders synchronously during the standard Unreal Engine tick event [UE4SS/include/GUI/GUI.hpp:28]().
3. **`GameViewportClientTick`**: Renders during the `UGameViewportClient` draw or tick call [UE4SS/include/GUI/GUI.hpp:29]().

### Frame Lifecycle (`on_update`)
`DebuggingGUI::on_update()` executes the following pipeline per frame [UE4SS/src/GUI/GUI.cpp:56-206]():
1. Checks validation flags (`is_valid()`) [UE4SS/src/GUI/GUI.cpp:61-64]().
2. Saves ImGui ini settings if marked dirty (`imgui_ue4ss_data_should_save()`) [UE4SS/src/GUI/GUI.cpp:68-71]().
3. Sets up the root ImGui window ("MainWindow" with flags disabling title bars, moving, and resizing) [UE4SS/src/GUI/GUI.cpp:73-79]().
4. Evaluates `ImGui::BeginTabBar("##MainTabBar")` to render built-in tabs (Console, Live View, Watches, Dumpers, Lua Debugger) and dynamic mod tabs [UE4SS/src/GUI/GUI.cpp:81-197]().
5. Invokes registered `EndOfFrameCallback` routines (`s_end_of_frame_callbacks`) [UE4SS/src/GUI/GUI.cpp:50]().

Sources: [UE4SS/src/GUI/GUI.hpp:25-44](), [UE4SS/src/GUI/GUI.cpp:50-206]()

## Visual Styling and Themes

UE4SS defines global `ImColor` variables to maintain a unified color palette across components and log viewers [UE4SS/src/GUI/GUI.cpp:31-48]().

| Element | Variable Name | Default Color Profile |
| :--- | :--- | :--- |
| **Window Background** | `g_imgui_bg_color` | Dark Gray (`0.22f, 0.22f, 0.22f`) [UE4SS/src/GUI/GUI.cpp:32]() |
| **Standard Text** | `g_imgui_text_color` | Off-White (`0.95f, 0.95f, 0.95f`) [UE4SS/src/GUI/GUI.cpp:33]() |
| **Verbose Log** | `g_imgui_text_editor_verbose_bg_color` | Blue-tinted background [UE4SS/src/GUI/GUI.cpp:39]() |
| **Warning Log** | `g_imgui_text_editor_warning_bg_color` | Orange-tinted background [UE4SS/src/GUI/GUI.cpp:41]() |
| **Error Log** | `g_imgui_text_editor_error_bg_color` | Red-tinted background [UE4SS/src/GUI/GUI.cpp:43]() |
| **Unreflected Data** | `g_imgui_text_live_view_unreflected_data_color` | Orange highlight [UE4SS/src/GUI/GUI.cpp:45]() |

Sources: [UE4SS/src/GUI/GUI.cpp:31-48](), [UE4SS/include/GUI/GUI.hpp:180-196]()

---

# Page: EventViewer Mod - Call Flow Inspector

# EventViewer Mod - Call Flow Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/LuaLibrary.hpp](UE4SS/include/LuaLibrary.hpp)
- [UE4SS/include/Mod/CppMod.hpp](UE4SS/include/Mod/CppMod.hpp)
- [UE4SS/include/Mod/CppUserModBase.hpp](UE4SS/include/Mod/CppUserModBase.hpp)
- [UE4SS/src/LuaLibrary.cpp](UE4SS/src/LuaLibrary.cpp)
- [UE4SS/src/Mod/CppMod.cpp](UE4SS/src/Mod/CppMod.cpp)
- [assets/Mods/BPML_GenericFunctions/Scripts/main.lua](assets/Mods/BPML_GenericFunctions/Scripts/main.lua)
- [assets/Mods/BPModLoaderMod/Scripts/main.lua](assets/Mods/BPModLoaderMod/Scripts/main.lua)
- [assets/Mods/mods.txt](assets/Mods/mods.txt)
- [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp](cppmods/KismetDebuggerMod/include/KismetDebugger.hpp)
- [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp](cppmods/KismetDebuggerMod/src/KismetDebugger.cpp)
- [cppmods/KismetDebuggerMod/src/dllmain.cpp](cppmods/KismetDebuggerMod/src/dllmain.cpp)
- [cppmods/KismetDebuggerMod/xmake.lua](cppmods/KismetDebuggerMod/xmake.lua)
- [cppmods/xmake.lua](cppmods/xmake.lua)

</details>



The **EventViewerMod** is a specialized C++ mod designed to capture, filter, and visualize Unreal Engine call flows in real time. It hooks core engine execution paths—such as `ProcessEvent`, `ProcessInternal`, and `ProcessLocalScriptFunction`—to provide a high-fidelity view of function call hierarchies and execution frequency.

## Overview and Architecture

The mod utilizes a **Middleware/Client** architecture to decouple high-frequency engine hooking from the UI rendering logic. This ensures that the performance impact on the game's hot path is minimized while providing a responsive interface for the developer.

### Data Flow Diagram
The following diagram illustrates how Unreal Engine events are captured by the Middleware and eventually consumed by the Client UI, bridging system concepts to concrete code entities.

```mermaid
graph TD
    subgraph "Unreal Engine Context"
        UE_PE["ProcessEvent Hook"]
        UE_PI["ProcessInternal Hook"]
        UE_PLSF["ProcessLocalScriptFunction Hook"]
    end

    subgraph "EventViewerMod Middleware"
        Queue["moodycamel::ConcurrentQueue"]
        Pool["RC::EventViewerMod::StringPool"]
        HookManager["Middleware::install_hooks()"]
    end

    subgraph "EventViewerMod Client (ImGui Thread)"
        UI["RC::EventViewerMod::Client::render()"]
        History["RC::EventViewerMod::ThreadInfo (Per-Thread Buffers)"]
        Filter["Filter Logic"]
    end

    UE_PE --> HookManager
    UE_PI --> HookManager
    UE_PLSF --> HookManager
    
    HookManager -->|Enqueue CallStackEntry| Queue
    HookManager -.->|Dedup Strings| Pool
    
    Queue -->|Dequeue| UI
    UI -->|Store & Filter| History
    History -->|Render| UI
```
Sources: [cppmods/EventViewerMod/include/Client.hpp:5-7](), [cppmods/EventViewerMod/README.md:94-109](), [cppmods/EventViewerMod/CMakeLists.txt:7-12]()

---

## Key Components

### 1. Middleware (The Producer)
The `Middleware` class is responsible for the "hot path." It manages the installation of hooks into the Unreal Engine and pushes captured data into a lock-free concurrent queue.

- **Hooking Targets:** It targets `ProcessEvent`, `ProcessInternal`, and `ProcessLocalScriptFunction` concurrently using a unified depth counter [cppmods/EventViewerMod/README.md:5-6](). These targets are defined as bitmask flags in `EMiddlewareHookTarget` [cppmods/EventViewerMod/include/Enums.hpp:15-19]().
- **String Pooling:** To reduce memory overhead and allocation frequency during hooking, the `StringPool` interns function and caller strings, caching both original and lowercased variants for filtering [cppmods/EventViewerMod/README.md:105-108]().
- **Lock-free Queue:** It utilizes `moodycamel::ConcurrentQueue` with thread-local producer tokens to minimize overhead under high call volume [cppmods/EventViewerMod/README.md:96-100]().
- **Safety Barriers:** A one-time barrier flag prevents enqueuing until all hooks are installed to ensure indentation depth remains sane [cppmods/EventViewerMod/README.md:98-99]().

Sources: [cppmods/EventViewerMod/include/Enums.hpp:15-19](), [cppmods/EventViewerMod/README.md:5-108]()

### 2. Client (The Consumer)
The `RC::EventViewerMod::Client` class handles the persistent UI state, including filters, view modes, and per-thread history buffers.

- **Throttled Dequeue:** The client pulls entries from the middleware queue during the ImGui render frame via `Client::dequeue()` [cppmods/EventViewerMod/include/Client.hpp:62-62](). It can be throttled using `Max MS Read Time` and `Max Count Per Iteration` settings to prevent UI lag [cppmods/EventViewerMod/README.md:44-46]().
- **Filtering System:** Implements a case-insensitive whitelist/blacklist system using comma-separated tokens [cppmods/EventViewerMod/README.md:53-61](). Filters are managed via `add_to_white_list` and `add_to_black_list` [cppmods/EventViewerMod/include/Client.hpp:36-39]().
- **Persistence:** The client manages loading and saving the mod state (filters, settings) to `Mods/EventViewerMod/config/settings.json` [cppmods/EventViewerMod/README.md:114-116]().

Sources: [cppmods/EventViewerMod/include/Client.hpp:36-62](), [cppmods/EventViewerMod/README.md:44-61]()

---

## Visualization Modes

The EventViewer provides two primary modes for inspecting call data, defined in the `EMode` enum [cppmods/EventViewerMod/include/Enums.hpp:21-23]().

| Mode | Description | Use Case |
| :--- | :--- | :--- |
| **Stack** | A chronological, indented list of calls. Shows the exact order and hierarchy of execution [cppmods/EventViewerMod/README.md:36-36](). | Debugging complex logic flows and state changes. |
| **Frequency** | Aggregates calls by function and tracks how often they appear [cppmods/EventViewerMod/README.md:37-37](). | Identifying performance bottlenecks or "spammy" functions. |

Sources: [cppmods/EventViewerMod/include/Enums.hpp:21-23](), [cppmods/EventViewerMod/README.md:36-37]()

### Call Stack Inspector
When an entry is selected in **Stack** mode (and the stream is paused), the `EntryCallStackRenderer` can be invoked to show a "focused slice" of the execution in a modal [cppmods/EventViewerMod/include/EntryCallStackRenderer.hpp:3-15]().

- **Root Context:** Shows the entire call chain starting from the depth-0 caller [cppmods/EventViewerMod/include/EntryCallStackRenderer.hpp:9-9]().
- **Focused Context:** Shows the path leading to the selected entry and everything that occurred beneath it [cppmods/EventViewerMod/include/EntryCallStackRenderer.hpp:11-12]().
- **Indentation Colors:** The UI supports color-coded indentation which can be toggled via `m_disable_indent_colors` [cppmods/EventViewerMod/include/EntryCallStackRenderer.hpp:42-42]().

Sources: [cppmods/EventViewerMod/include/EntryCallStackRenderer.hpp:3-48]()

---

## Implementation Details

### Mod Lifecycle and UI Integration
The mod follows the standard `CppUserModBase` lifecycle. It registers itself as a tab within the UE4SS GUI system during `on_unreal_init` [cppmods/EventViewerMod/include/EventViewer.hpp:17-17]().

```mermaid
sequenceDiagram
    participant P as UE4SSProgram
    participant M as RC::EventViewerMod::EventViewerMod
    participant G as GUI Subsystem
    participant C as RC::EventViewerMod::Client

    P->>M: start_mod()
    M->>P: Register CppUserModBase
    P->>M: on_unreal_init()
    M->>G: register_tab("Event Viewer", render_callback)
    Note over G, C: Every Frame (ImGui Thread)
    G->>C: Client::render()
    C->>C: Client::dequeue()
    C->>C: Client::apply_filters_to_history()
    C->>G: Draw ImGui Windows
```
Sources: [cppmods/EventViewerMod/include/EventViewer.hpp:13-22](), [cppmods/EventViewerMod/include/Client.hpp:26-30](), [cppmods/EventViewerMod/include/Client.hpp:61-62](), [UE4SS/include/Mod/CppUserModBase.hpp:60-63]()

### Data Structures
The core unit of data is the `CallStackEntry`, which contains the necessary metadata to reconstruct the call flow across threads.
- **Depth**: The nesting level of the call, used for indentation.
- **Names**: Stable `std::string_view` pairs provided by the `StringPool`.
- **HookTarget**: An `EMiddlewareHookTarget` value indicating which engine hook produced the entry [cppmods/EventViewerMod/include/Enums.hpp:15-19]().
- **Thread ID**: Entries are grouped by `std::thread::id`, with the Game Thread labeled specifically [cppmods/EventViewerMod/README.md:39-42]().

Sources: [cppmods/EventViewerMod/include/Structs.hpp:1-20](), [cppmods/EventViewerMod/include/Client.hpp:79-80](), [cppmods/EventViewerMod/include/Enums.hpp:15-19]()

## Configuration and Persistence
The mod state is serialized to a JSON configuration file, allowing developers to maintain complex filter sets across game restarts.
- **Location:** Settings are stored at `Mods/EventViewerMod/config/settings.json` [cppmods/EventViewerMod/README.md:115-116]().
- **Serialization:** Handled by `Client::save_state()` and `Client::load_state()` [cppmods/EventViewerMod/include/Client.hpp:57-58]().
- **Dumping:** Captured data can be exported to timestamped files in `Mods/EventViewerMod/captures/` using `Client::save(ESaveMode mode)` [cppmods/EventViewerMod/include/Client.hpp:73-73](), [cppmods/EventViewerMod/README.md:117-118]().

Sources: [cppmods/EventViewerMod/include/Client.hpp:57-88](), [cppmods/EventViewerMod/README.md:114-118]()

---

# Page: Code Generation and SDK Tools

# Code Generation and SDK Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/SDKGenerator/BuiltinSDKBackend.hpp.in](UE4SS/include/SDKGenerator/BuiltinSDKBackend.hpp.in)
- [UE4SS/include/SDKGenerator/Common.hpp](UE4SS/include/SDKGenerator/Common.hpp)
- [UE4SS/include/SDKGenerator/SDKGenerator.hpp](UE4SS/include/SDKGenerator/SDKGenerator.hpp)
- [UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp](UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp)
- [UE4SS/src/SDKGenerator/Common.cpp](UE4SS/src/SDKGenerator/Common.cpp)
- [UE4SS/src/SDKGenerator/SDKGenerator.cpp](UE4SS/src/SDKGenerator/SDKGenerator.cpp)
- [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp](UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp)
- [assets/UE4SS_SDK_Backends/UE4SS.json](assets/UE4SS_SDK_Backends/UE4SS.json)
- [docs/feature-overview/sdk-generator.md](docs/feature-overview/sdk-generator.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the build-time and runtime code generation systems that enable UE4SS to support multiple Unreal Engine versions and provide powerful development tools for modders. The system is split into two primary operational domains:

1.  **Build-Time Code Generation (UVTD)**: Processes PDB debug symbols during the build pipeline to generate version-specific wrapper code and structural layouts (`RC::UVTD`).
2.  **Runtime Code Generation**: Operates while attached to a live game process to inspect reflection data, construct C++ SDK headers (`RC::UEGenerator::UEHeaderGenerator`), and export unversioned property maps (`RC::USMapGenerator`).

For deep technical details, refer to the child pages:
*   SDK Header Generation: see [SDK Header Generation System](#7.1)
*   Property Mapping (.usmap and JMap): see [USMap and JMap Generators](#7.2)
*   PDB Analysis and VTable Dumping Pipeline: see [UVTD - PDB Analysis and VTable Dumping](#7.3)

**Sources:** [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:1-46](), [UVTD/src/UVTD.cpp:34-127]()

## Architecture Overview

The following diagram maps natural language descriptions of the code generation subsystems to their corresponding code entities in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        BuildTimeAnalysis["Build-Time PDB Analysis"]
        RuntimeSDKGen["Runtime SDK Header Generation"]
        PropertyMapping["Unversioned Property Mapping"]
    end
    
    subgraph "Code Entity Space"
        UVTDMain["RC::UVTD::main()<br/>UVTD/src/UVTD.cpp"]
        UEHeaderGen["RC::UEGenerator::UEHeaderGenerator<br/>UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp"]
        USMapGen["RC::USMapGenerator<br/>UE4SS/src/USMapGenerator/Generator.cpp"]
    end
    
    BuildTimeAnalysis --> UVTDMain
    RuntimeSDKGen --> UEHeaderGen
    PropertyMapping --> USMapGen
```

**Sources:** [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:1-46](), [UVTD/src/UVTD.cpp:34-127]()

## 7.1 SDK Header Generation System

The runtime SDK header generator (`UEHeaderGenerator`) iterates through live `UPackage` and reflection instances within a running Unreal Engine process [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:14-46](). It validates subtypes, structures, and properties to emit memory-accurate C++ headers complete with proper member offsets, padding, and type mappings [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:48-122]().

For comprehensive documentation on validation rules, backend configuration settings, and disk serialization, see [SDK Header Generation System](#7.1).

**Sources:** [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:1-122](), [UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp:1-50]()

## 7.2 USMap and JMap Generators

To support games utilizing unversioned property serialization, UE4SS includes property mapping generators [UE4SS/src/USMapGenerator/Generator.cpp:27-74](). The USMap generator converts reflection properties (`FProperty` subclasses) into `.usmap` layout files [UE4SS/src/USMapGenerator/Generator.cpp:76-206](). Alongside USMap, the JMap generator produces JSON-formatted reflection data structures for external analysis tools.

For details on property type translation and output structures, see [USMap and JMap Generators](#7.2).

**Sources:** [UE4SS/src/USMapGenerator/Generator.cpp:27-206]()

## 7.3 UVTD - PDB Analysis and VTable Dumping

The UnrealVTableDumper (UVTD) tool acts as the core build-time code generator. It ingests Program Database (`.pdb`) files, parses streams via `PDB::RawFile` and `PDB::TPIStream`, and resolves class definitions, virtual method tables, and bitfield alignments across multiple engine versions [UVTD/src/Symbols.cpp:181-233](), [UVTD/src/TypeContainer.cpp:56-147]().

For detailed breakdowns of individual dumpers, template generation, JSON configuration filters (`types_filter.json`, `pdbs_to_dump.json`), and layout INIs, see [UVTD - PDB Analysis and VTable Dumping](#7.3).

**Sources:** [UVTD/src/UVTD.cpp:34-127](), [UVTD/src/Symbols.cpp:181-233](), [UVTD/src/TypeContainer.cpp:56-147]()

---

# Page: SDK Header Generation System

# SDK Header Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/GUI/LiveView/Filter/FunctionParamFlags.hpp](UE4SS/include/GUI/LiveView/Filter/FunctionParamFlags.hpp)
- [UE4SS/include/SDKGenerator/BuiltinSDKBackend.hpp.in](UE4SS/include/SDKGenerator/BuiltinSDKBackend.hpp.in)
- [UE4SS/include/SDKGenerator/Common.hpp](UE4SS/include/SDKGenerator/Common.hpp)
- [UE4SS/include/SDKGenerator/SDKGenerator.hpp](UE4SS/include/SDKGenerator/SDKGenerator.hpp)
- [UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp](UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp)
- [UE4SS/include/UnrealDef.hpp](UE4SS/include/UnrealDef.hpp)
- [UE4SS/src/GUI/BPMods.cpp](UE4SS/src/GUI/BPMods.cpp)
- [UE4SS/src/GUI/UFunctionCallerWidget.cpp](UE4SS/src/GUI/UFunctionCallerWidget.cpp)
- [UE4SS/src/LuaType/LuaFText.cpp](UE4SS/src/LuaType/LuaFText.cpp)
- [UE4SS/src/LuaType/LuaUStruct.cpp](UE4SS/src/LuaType/LuaUStruct.cpp)
- [UE4SS/src/LuaType/LuaXDelegateProperty.cpp](UE4SS/src/LuaType/LuaXDelegateProperty.cpp)
- [UE4SS/src/SDKGenerator/Common.cpp](UE4SS/src/SDKGenerator/Common.cpp)
- [UE4SS/src/SDKGenerator/Generator.cpp](UE4SS/src/SDKGenerator/Generator.cpp)
- [UE4SS/src/SDKGenerator/JSONDumper.cpp](UE4SS/src/SDKGenerator/JSONDumper.cpp)
- [UE4SS/src/SDKGenerator/SDKGenerator.cpp](UE4SS/src/SDKGenerator/SDKGenerator.cpp)
- [UE4SS/src/SDKGenerator/TMapOverrideGen.cpp](UE4SS/src/SDKGenerator/TMapOverrideGen.cpp)
- [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp](UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp)
- [assets/UE4SS_SDK_Backends/UE4SS.json](assets/UE4SS_SDK_Backends/UE4SS.json)
- [docs/feature-overview/sdk-generator.md](docs/feature-overview/sdk-generator.md)

</details>



## Purpose and Scope

The SDK Header Generation System in UE4SS inspects runtime Unreal Engine reflection data (`GUObjectArray`, `UPackage`, `UClass`, `UScriptStruct`, `UEnum`, and `FProperty`) and generates memory-accurate C++ headers (`.hpp`) and implementation files. This system enables C++ mod developers to compile mods with precise knowledge of class sizes, member offsets, padding, and function signatures.

Sources: `[docs/feature-overview/sdk-generator.md:1-12]()`, `[UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp:1-30]()`

---

## System Architecture and Data Flow

The generator traverses packages and objects registered in the engine's global object array, constructs a dependency graph, processes name sanitization and type mapping, and serializes the resulting structures to disk.

```mermaid
graph TD
    subgraph "UnrealEngineRuntime"
        GUObj["GUObjectArray"] --> UPkg["UPackage"]
        UPkg --> UCls["UClass / UScriptStruct"]
        UPkg --> UEnm["UEnum"]
        UCls --> FPrp["FProperty"]
        UCls --> UFn["UFunction"]
    end

    subgraph "RC::UEGenerator"
        HDRGen["UEHeaderGenerator"]
        SrcFile["GeneratedSourceFile"]
        GenFile["GeneratedFile"]
    end

    GUObj --> HDRGen
    HDRGen --> SrcFile
    SrcFile --> GenFile
    GenFile --> DiskIO[".hpp / .cpp Files"]

    style HDRGen fill:transparent,stroke-width:2px
    style SrcFile fill:transparent,stroke-width:2px
    style GenFile fill:transparent,stroke-width:2px
```
*Figure 1: SDK Generation Pipeline bridging runtime objects to file serialization.*

Sources: `[UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:43-46]`, `[UE4SS/src/SDKGenerator/SDKGenerator.cpp:64-213]()`

---

## Key Classes and Orchestration

The core logic is coordinated through specialized classes within the `RC::UEGenerator` namespace that track generation state, filenames, and include dependencies.

### UEHeaderGenerator
Maintains global session state for unique naming collisions and cross-object references.
* `m_used_file_names`: Tracks file name uniqueness across generated headers (`[UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:43]()`).
* `m_dependency_object_to_unique_id`: Maps `UObject` pointers to unique numeric identifiers (`[UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:44]()`).

### GeneratedFile and GeneratedSourceFile
Represent individual output files being written to disk, managing buffering, indentation, and include directives.
* `DependencyLevel`: Enum defining whether an object dependency requires `NoDependency`, `PreDeclaration`, or `Include` (`[UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp:42-49]()`).
* `m_dependencies`: Stores object-to-dependency relationships for a given source file (`[UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp:137]()`).
* `serialize_file_content_to_disk()`: Commits the internal buffer to storage (`[UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp:127]()`).

Sources: `[UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp:42-199]`, `[UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:43-45]()`

---

## Type Conversion and Sanitization

Unreal reflection names and types are parsed and converted into standard C++ equivalents using helper routines.

* `get_native_class_name()`: Prepends `U`, `A`, or `I` prefixes depending on class inheritance (`[UE4SS/src/SDKGenerator/Common.cpp:26-49]()`).
* `get_native_struct_name()`: Prepends the `F` prefix to script structs (`[UE4SS/src/SDKGenerator/Common.cpp:79-87]()`).
* `get_native_enum_name()`: Formats enumeration names and handles namespaced enums (`[UE4SS/src/SDKGenerator/Common.cpp:63-77]()`).
* `sanitize_property_name()`: Strips leading underscores or private member prefixes (`m`) and normalizes case (`[UE4SS/src/SDKGenerator/Common.cpp:89-110]()`).

Sources: `[UE4SS/src/SDKGenerator/Common.cpp:26-110]()`

---

## Dependency Resolution and Validation

To avoid invalid definitions and circular dependencies, properties and structs undergo strict validation checks before generation.

* `is_subtype_valid()`: Inspects property subtypes (arrays, maps, structs, enums) and rejects unsupported pointer or weak reference types (`[UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:84-121]()`).
* `is_subtype_struct_valid()`: Filters out hardcoded, engine-specific problematic structs such as `FloatInterval` or `PredictionKey` (`[UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:48-83]()`).

Sources: `[UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:48-121]()`

---

## Code Entity Association

```mermaid
classDiagram
    class UEHeaderGenerator {
        +map m_used_file_names
        +map m_dependency_object_to_unique_id
    }
    class GeneratedFile {
        #StringType m_file_base_name
        #FFilePath m_full_file_path
        +append_line()
        +serialize_file_content_to_disk()
    }
    class GeneratedSourceFile {
        -map m_dependencies
        -set m_extra_includes
        +add_dependency_object()
        +generate_file_contents()
    }
    class Common_Namespace {
        <<Namespace>>
        +get_native_class_name()
        +get_native_struct_name()
        +sanitize_property_name()
        +is_integral_type()
    }

    GeneratedFile <|-- GeneratedSourceFile : inherits
    UEHeaderGenerator ..> GeneratedSourceFile : manages
    GeneratedSourceFile ..> Common_Namespace : utilizes
```
*Figure 2: Component architecture linking high-level generation concepts to code entities in RC::UEGenerator.*

Sources: `[UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp:42-199]`, `[UE4SS/src/SDKGenerator/Common.cpp:26-110]()`

---

# Page: USMap and JMap Generators

# USMap and JMap Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/JMapGenerator/JMapGenerator.hpp](UE4SS/include/JMapGenerator/JMapGenerator.hpp)
- [UE4SS/include/USMapGenerator/Generator.hpp](UE4SS/include/USMapGenerator/Generator.hpp)
- [UE4SS/include/USMapGenerator/writer.h](UE4SS/include/USMapGenerator/writer.h)
- [UE4SS/src/JMapGenerator/JMapGenerator.cpp](UE4SS/src/JMapGenerator/JMapGenerator.cpp)
- [UE4SS/src/USMapGenerator/Generator.cpp](UE4SS/src/USMapGenerator/Generator.cpp)
- [assets/Mods/Keybinds/Scripts/main.lua](assets/Mods/Keybinds/Scripts/main.lua)
- [deps/first/ParserBase/include/ParserBase/TokenParser.hpp](deps/first/ParserBase/include/ParserBase/TokenParser.hpp)
- [docs/feature-overview/dumpers.md](docs/feature-overview/dumpers.md)
- [docs/lua-api/global-functions/createinvalidobject.md](docs/lua-api/global-functions/createinvalidobject.md)
- [docs/lua-api/global-functions/dumpallactors.md](docs/lua-api/global-functions/dumpallactors.md)
- [docs/lua-api/global-functions/dumpallobjects.md](docs/lua-api/global-functions/dumpallobjects.md)
- [docs/lua-api/global-functions/dumpjmap.md](docs/lua-api/global-functions/dumpjmap.md)
- [docs/lua-api/global-functions/dumpstaticmeshes.md](docs/lua-api/global-functions/dumpstaticmeshes.md)
- [docs/lua-api/global-functions/dumpusmap.md](docs/lua-api/global-functions/dumpusmap.md)
- [docs/lua-api/global-functions/generateluatypes.md](docs/lua-api/global-functions/generateluatypes.md)
- [docs/lua-api/global-functions/generatesdk.md](docs/lua-api/global-functions/generatesdk.md)
- [docs/lua-api/global-functions/generateuhtcompatibleheaders.md](docs/lua-api/global-functions/generateuhtcompatibleheaders.md)

</details>



## Purpose and Scope

The USMap and JMap generators provide mechanisms to extract and serialize Unreal Engine reflection data into standalone mapping files (`.usmap`) and JSON reflection dumps (`.jmap`). These artifacts enable external modding, asset parsing, and reverse engineering tools (such as FModel, UEAssetToolkit, trumank's `jmap` CLI, and Binary Ninja via `ue_binja`) to inspect game assets, unversioned properties, vtable layouts, and class default object (CDO) property values without needing full C++ SDK headers.

- **USMap Generator (`.usmap`)**: Scans `UObject` instances at runtime, extracts property metadata, and serializes it into a compact binary format designed for unversioned property mapping.
- **JMap Generator (`.jmap`)**: Dumps the full reflection graph (classes, functions, structs, enums, property flags/offsets/sizes, CDO values, and approximate vtable layouts) into a structured JSON format compatible with ecosystem tools.

Sources: `[UE4SS/include/USMapGenerator/Generator.hpp:1-8]()`, `[UE4SS/include/JMapGenerator/JMapGenerator.hpp:1-10](), [docs/lua-api/global-functions/dumpjmap.md:1-10]()`

---

## System Architecture and Code Entity Bridge

The following diagram bridges natural language concepts of the generation systems to their underlying C++ code entities within the UE4SS codebase.

Title: System-to-Code Entity Bridge for USMap and JMap Generators
```mermaid
graph TB
    subgraph "Natural Language Space"
        USMapSub["USMap Generator System"]
        JMapSub["JMap Generator System"]
        NameWriter["Name Table Deduplication"]
        JsonDOM["JSON DOM & Serializer"]
        IOBuffers["Binary & File Output Writers"]
    end

    subgraph "Code Entity Space"
        GenUSMap["RC::OutTheShade::generate_usmap()<br/>Generator.cpp"]
        GenJMap["RC::JMapGenerator::generate_jmap()<br/>JMapGenerator.cpp"]
        GetPropType["RC::OutTheShade::GetPropertyType()<br/>Generator.cpp:76"]
        JsonStructs["RC::JMapGenerator::JsonObject / JsonValue<br/>JMapGenerator.cpp:60"]
        Writers["StreamWriter & FileWriter<br/>writer.h:24,77"]
    end

    USMapSub --> GenUSMap
    JMapSub --> GenJMap
    NameWriter --> GenUSMap
    GenUSMap --> GetPropType
    JsonDOM --> JsonStructs
    GenJMap --> JsonStructs
    GenUSMap --> Writers
    GenJMap --> Writers
```

Sources: `[UE4SS/src/USMapGenerator/Generator.cpp:76-224](), [UE4SS/src/JMapGenerator/JMapGenerator.cpp:50-87](), [UE4SS/include/USMapGenerator/writer.h:13-154]()`

---

## USMap Generator Architecture

The USMap generator operates within the `RC::OutTheShade` namespace and integrates directly with the Unreal Engine reflection architecture.

Title: USMap Generation Data Flow
```mermaid
graph TB
    subgraph "Entry Points"
        LuaAPI["DumpUSMAP()<br/>dumpusmap.md"]
        Keybind["Ctrl + Numpad 6<br/>main.lua:19"]
    end

    subgraph "Core Orchestration"
        MainFunc["generate_usmap()<br/>Generator.cpp:224"]
        NameBuilder["Name Map Builder<br/>std::unordered_map&lt;FName, int&gt;"]
        StructCollector["Struct & Enum Collectors"]
    end

    subgraph "Serialization"
        TypeDetector["GetPropertyType()<br/>Generator.cpp:76"]
        StreamWriter["StreamWriter<br/>writer.h:24"]
        FileWriter["FileWriter<br/>writer.h:77"]
    end

    LuaAPI --> MainFunc
    Keybind --> MainFunc
    MainFunc --> StructCollector
    StructCollector --> NameBuilder
    StructCollector --> TypeDetector
    TypeDetector --> StreamWriter
    StreamWriter --> FileWriter
    FileWriter --> OutputFile["GameName-EngineVersion-SHA.usmap"]
```

Sources: `[UE4SS/src/USMapGenerator/Generator.cpp:224-553](), [UE4SS/include/USMapGenerator/writer.h:13-155](), [assets/Mods/Keybinds/Scripts/main.lua:19]()`

### Property Type System Mapping

The generator maps Unreal Engine property classes to a simplified `EPropertyType` enumeration:

| EPropertyType | Unreal Cast Flags / Classes | Notes |
|---------------|-----------------------------|-------|
| `ByteProperty` | `CASTCLASS_FByteProperty` | Without associated enum `[UE4SS/src/USMapGenerator/Generator.cpp:87-91]()` |
| `BoolProperty` | `CASTCLASS_FBoolProperty` | Boolean properties `[UE4SS/src/USMapGenerator/Generator.cpp:133-136]()` |
| `IntProperty` | `CASTCLASS_FIntProperty` | 32-bit signed integer `[UE4SS/src/USMapGenerator/Generator.cpp:101-104]()` |
| `ObjectProperty` | `CASTCLASS_FObjectProperty` (+ Class/Ptr) | Object reference `[UE4SS/src/USMapGenerator/Generator.cpp:79-82]()` |
| `StructProperty` | `CASTCLASS_FStructProperty` | Script struct reference `[UE4SS/src/USMapGenerator/Generator.cpp:83-86]()` |
| `ArrayProperty` | `CASTCLASS_FArrayProperty` | `TArray<T>` container `[UE4SS/src/USMapGenerator/Generator.cpp:121-124]()` |
| `MapProperty` | `CASTCLASS_FMapProperty` | `TMap<K,V>` container `[UE4SS/src/USMapGenerator/Generator.cpp:157-160]()` |
| `SetProperty` | `CASTCLASS_FSetProperty` | `TSet<T>` container `[UE4SS/src/USMapGenerator/Generator.cpp:182-185]()` |
| `EnumProperty` | `CASTCLASS_FEnumProperty` or Enum Byte | Enum reference `[UE4SS/src/USMapGenerator/Generator.cpp:149-152]()` |

Sources: `[UE4SS/src/USMapGenerator/Generator.cpp:39-74](), [UE4SS/src/USMapGenerator/Generator.cpp:76-206]()`

### USMap Binary Layout & Extensions

The output file begins with a magic header (`0x30C4`), version metadata (`EUsmapVersion`), followed by the name table, enum data, struct data, and optional extension blocks (`PPTH` for paths and `EATR` for extended attributes).

Sources: `[UE4SS/src/USMapGenerator/Generator.cpp:431-548]()`

---

## JMap Generator Architecture

The JMap generator (`RC::JMapGenerator::generate_jmap`) dumps full reflection data into a JSON file adhering to trumank's `jmap` specification.

Title: JMap Generation Flow
```mermaid
graph TB
    subgraph "JMap Entry"
        LuaAPI["DumpJMAP()<br/>dumpjmap.md"]
        Keybind["Ctrl + Numpad 5<br/>main.lua:20"]
    end

    subgraph "JMap Engine"
        GenFunc["generate_jmap()<br/>JMapGenerator.cpp"]
        JsonDOM["JsonObject / JsonValue<br/>JMapGenerator.cpp:60"]
        Serializers["json_escape_to / json_float_to<br/>JMapGenerator.cpp:107,151"]
        Sinks["StringSink & StreamSink<br/>JMapGenerator.cpp:172,185"]
    end

    LuaAPI --> GenFunc
    Keybind --> GenFunc
    GenFunc --> JsonDOM
    JsonDOM --> Serializers
    Serializers --> Sinks
    Sinks --> OutputFile["GameName-EngineVersion-SHA.jmap"]
```

Sources: `[UE4SS/src/JMapGenerator/JMapGenerator.cpp:1-200](), [UE4SS/include/JMapGenerator/JMapGenerator.hpp:1-10](), [assets/Mods/Keybinds/Scripts/main.lua:20]()`

### Implementation Details

- **Minimal Ordered JSON DOM**: Built using `JsonValue` (backed by `std::variant`) and `JsonObject` (backed by a vector of member pairs) to maintain key ordering `[UE4SS/src/JMapGenerator/JMapGenerator.cpp:60-87]()`.
- **Serialization Sinks**: Implements `StringSink` for compact sorted keys and `StreamSink` for streaming pretty-printed output directly to disk `[UE4SS/src/JMapGenerator/JMapGenerator.cpp:172-196]()`.
- **Parameters**: 
  - `include_blueprint_types` (bool, default `true`): Determines whether to include Blueprint-generated types (`UBlueprintGeneratedClass`, `UUserDefinedStruct`, `UUserDefinedEnum`) and their Class Default Objects (CDOs).
  - `skip_property_values` (bool, default `false`): Omits CDO property values to reduce file size when only layout data is needed `[UE4SS/include/JMapGenerator/JMapGenerator.hpp:1-10]()`.

Sources: `[UE4SS/src/JMapGenerator/JMapGenerator.cpp:55-200](), [UE4SS/include/JMapGenerator/JMapGenerator.hpp:1-10]()`

---

## Lua API and Keybindings Integration

Both generators are exposed to Lua mods via global functions and default keybindings:

- **`DumpUSMAP(include_blueprint_types)`**: Generates `Mappings.usmap` or game-specific mapping files. Exposed via `DumpUSMAP()` and bound to `Ctrl` + `Numpad 6` `[assets/Mods/Keybinds/Scripts/main.lua:19](), [docs/lua-api/global-functions/dumpusmap.md:1-21]()`.
- **`DumpJMAP(include_blueprint_types, skip_property_values)`**: Generates `<GameName>-<EngineVersion>-<UE4SSCommitSHA>.jmap`. Exposed via `DumpJMAP()` and bound to `Ctrl` + `Numpad 5` `[assets/Mods/Keybinds/Scripts/main.lua:20](), [docs/lua-api/global-functions/dumpjmap.md:1-25]()`.

Sources: `[assets/Mods/Keybinds/Scripts/main.lua:13-36](), [docs/lua-api/global-functions/dumpusmap.md:1-21](), [docs/lua-api/global-functions/dumpjmap.md:1-25]()`

---

# Page: UVTD - PDB Analysis and VTable Dumping

# UVTD - PDB Analysis and VTable Dumping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UVTD/LICENSE](UVTD/LICENSE)
- [UVTD/README.md](UVTD/README.md)
- [UVTD/include/UVTD/Helpers.hpp](UVTD/include/UVTD/Helpers.hpp)
- [UVTD/include/UVTD/Symbols.hpp](UVTD/include/UVTD/Symbols.hpp)
- [UVTD/src/Helpers.cpp](UVTD/src/Helpers.cpp)
- [UVTD/src/MemberVarsDumper.cpp](UVTD/src/MemberVarsDumper.cpp)
- [UVTD/src/MemberVarsWrapperGenerator.cpp](UVTD/src/MemberVarsWrapperGenerator.cpp)
- [UVTD/src/SolBindingsGenerator.cpp](UVTD/src/SolBindingsGenerator.cpp)
- [UVTD/src/Symbols.cpp](UVTD/src/Symbols.cpp)
- [UVTD/src/TypeContainer.cpp](UVTD/src/TypeContainer.cpp)
- [UVTD/src/UVTD.cpp](UVTD/src/UVTD.cpp)
- [UVTD/src/UnrealVirtualGenerator.cpp](UVTD/src/UnrealVirtualGenerator.cpp)
- [UVTD/src/VTableDumper.cpp](UVTD/src/VTableDumper.cpp)

</details>



## Overview and Scope

UVTD (UnrealVTableDumper) is a build-time code generation tool that analyzes Program Database (`.pdb`) files from multiple Unreal Engine versions. Its primary responsibility is extracting class layouts, member variable offsets, bitfield metadata, and virtual function table (vtable) structures. By processing PDBs across engine versions 4.10 through 5.8, UVTD produces version-aware wrapper code and layout templates that allow UE4SS to maintain binary compatibility across diverse game builds without requiring game-specific C++ recompilation.

This page serves as a high-level overview of the UVTD pipeline. For deep technical details on internal symbol parsing and code generators, see [UVTD Dumpers and Generators](#7.3.1). For information on JSON configuration files and layout template INIs, see [UVTD Configuration and Layout Templates](#7.3.2).

**Sources:** [UVTD/src/UVTD.cpp:34-128](), [UVTD/include/UVTD/Symbols.hpp:18-23]()

## Architecture Overview

The UVTD execution flow is orchestrated by `RC::UVTD::main` [UVTD/src/UVTD.cpp:34-128](). It loads a list of configured PDB paths via `ConfigUtil::GetPDBsToDump()`, initializes a raw PDB parsing context through `RC::UVTD::Symbols`, and feeds extracted symbols into specialized dumpers (`RC::UVTD::VTableDumper`, `RC::UVTD::MemberVarsDumper`). The results are aggregated in `RC::UVTD::TypeContainer` and handed off to various code generators.

Title: UVTD Architecture Overview
```mermaid
graph TB
    subgraph "InputSources"
        [PDBFiles]
        [ConfigDir]
    end
    
    subgraph "CorePipeline"
        ["RC::UVTD::Symbols"]
        ["RC::UVTD::VTableDumper"]
        ["RC::UVTD::MemberVarsDumper"]
        ["RC::UVTD::TypeContainer"]
    end
    
    subgraph "Generators"
        ["RC::UVTD::MemberVarsWrapperGenerator"]
        ["RC::UVTD::UnrealVirtualGenerator"]
        ["RC::UVTD::SolBindingsGenerator"]
    end
    
    [PDBFiles] --> ["RC::UVTD::Symbols"]
    [ConfigDir] --> ["RC::UVTD::Symbols"]
    ["RC::UVTD::Symbols"] --> ["RC::UVTD::VTableDumper"]
    ["RC::UVTD::Symbols"] --> ["RC::UVTD::MemberVarsDumper"]
    ["RC::UVTD::VTableDumper"] --> ["RC::UVTD::TypeContainer"]
    ["RC::UVTD::MemberVarsDumper"] --> ["RC::UVTD::TypeContainer"]
    ["RC::UVTD::TypeContainer"] --> ["RC::UVTD::MemberVarsWrapperGenerator"]
    ["RC::UVTD::TypeContainer"] --> ["RC::UVTD::UnrealVirtualGenerator"]
    ["RC::UVTD::TypeContainer"] --> ["RC::UVTD::SolBindingsGenerator"]
```

**Sources:** [UVTD/src/UVTD.cpp:34-128](), [UVTD/include/UVTD/Symbols.hpp:18-46]()

## PDB Processing and Subsystems

UVTD is organized into distinct functional domains covering symbol parsing, layout extraction, code generation, and configuration management:

- **Symbol Parsing & Dumpers**: The `RC::UVTD::Symbols` class reads TPI and DBI streams from PDB files. `RC::UVTD::VTableDumper` and `RC::UVTD::MemberVarsDumper` inspect class records, field lists, and numeric leaves to extract exact offsets and function signatures. For details, see [UVTD Dumpers and Generators](#7.3.1).
- **Code Generators**: `RC::UVTD::MemberVarsWrapperGenerator`, `RC::UVTD::UnrealVirtualGenerator`, and `RC::UVTD::SolBindingsGenerator` consume aggregated types from `RC::UVTD::TypeContainer` to emit C++ wrapper headers, function bodies, and Lua binding files. For details, see [UVTD Dumpers and Generators](#7.3.1).
- **Configuration & Templates**: JSON configuration files (`types_filter.json`, `pdbs_to_dump.json`, rename maps) control filtering and mapping behavior, while layout template INIs store version-specific offsets. For details, see [UVTD Configuration and Layout Templates](#7.3.2).

**Sources:** [UVTD/src/UVTD.cpp:34-128](), [UVTD/include/UVTD/Symbols.hpp:18-23](), [UVTD/src/TypeContainer.cpp:1-54]()

---

# Page: UVTD Dumpers and Generators

# UVTD Dumpers and Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UVTD/include/UVTD/ExceptionHandling.hpp](UVTD/include/UVTD/ExceptionHandling.hpp)
- [UVTD/include/UVTD/Helpers.hpp](UVTD/include/UVTD/Helpers.hpp)
- [UVTD/include/UVTD/MemberVarsDumper.hpp](UVTD/include/UVTD/MemberVarsDumper.hpp)
- [UVTD/include/UVTD/MemberVarsWrapperGenerator.hpp](UVTD/include/UVTD/MemberVarsWrapperGenerator.hpp)
- [UVTD/include/UVTD/SolBindingsGenerator.hpp](UVTD/include/UVTD/SolBindingsGenerator.hpp)
- [UVTD/include/UVTD/Symbols.hpp](UVTD/include/UVTD/Symbols.hpp)
- [UVTD/include/UVTD/TemplateClassParser.hpp](UVTD/include/UVTD/TemplateClassParser.hpp)
- [UVTD/include/UVTD/TypeContainer.hpp](UVTD/include/UVTD/TypeContainer.hpp)
- [UVTD/include/UVTD/UVTD.hpp](UVTD/include/UVTD/UVTD.hpp)
- [UVTD/include/UVTD/UnrealVirtualGenerator.hpp](UVTD/include/UVTD/UnrealVirtualGenerator.hpp)
- [UVTD/include/UVTD/VTableDumper.hpp](UVTD/include/UVTD/VTableDumper.hpp)
- [UVTD/src/Helpers.cpp](UVTD/src/Helpers.cpp)
- [UVTD/src/MemberVarsDumper.cpp](UVTD/src/MemberVarsDumper.cpp)
- [UVTD/src/MemberVarsWrapperGenerator.cpp](UVTD/src/MemberVarsWrapperGenerator.cpp)
- [UVTD/src/SolBindingsGenerator.cpp](UVTD/src/SolBindingsGenerator.cpp)
- [UVTD/src/Symbols.cpp](UVTD/src/Symbols.cpp)
- [UVTD/src/TypeContainer.cpp](UVTD/src/TypeContainer.cpp)
- [UVTD/src/UVTD.cpp](UVTD/src/UVTD.cpp)
- [UVTD/src/UnrealVirtualGenerator.cpp](UVTD/src/UnrealVirtualGenerator.cpp)
- [UVTD/src/VTableDumper.cpp](UVTD/src/VTableDumper.cpp)
- [UVTD/src/main.cpp](UVTD/src/main.cpp)

</details>



This leaf page details the implementation internals of the Unreal Virtual Table Dumper (UVTD) dumpers and code generators. It covers raw PDB symbol parsing, class and member variable extraction (`MemberVarsDumper`), virtual table layout and mangling extraction (`VTableDumper`), versioned wrapper generation (`MemberVarsWrapperGenerator`, `UnrealVirtualGenerator`), Sol2 binding generation (`SolBindingsGenerator`), and cross-version type harmonization (`TypeContainer`).

---

## 1. PDB Symbol Parsing and Management Internals

The foundational layer of UVTD relies on parsing Microsoft Program Database (`.pdb`) files via CodeView type records. The `Symbols` class coordinates raw PDB opening, stream initialization (`TPIStream`, `DBIStream`), and CPU architecture classification [UVTD/include/UVTD/Symbols.hpp:185-210]().

```mermaid
graph TD
    subcode["PDB Ingestion Pipeline"]
    A["RawPDBFile"] -->| "CreateDBIStream" | B["DBIStream"]
    A -->| "CreateTPIStream" | C["TPIStream"]
    C -->| "GetTypeRecords" | D["TypeRecordKind::LF_CLASS / LF_STRUCTURE"]
    D -->| "Symbols::for_each_field" | E["MemberVarsDumper & VTableDumper"]
```
*Diagram 1: PDB ingestion pipeline connecting raw stream processing to class and member extractors.*

Key operations in the symbol parsing layer include:
* **Prefix Transformation:** Pre-4.25 Unreal Engine versions used `F` prefixes where later versions use `U`. The `change_prefix()` function handles this swap or applies overrides from the class rename map [UVTD/src/Helpers.cpp:28-51]().
* **Numeric Leaf Decoding:** Variable-length numeric leaves (such as class sizes and field offsets) are parsed safely using helper routines that inspect CodeView leaf type tags (`LF_CHAR`, `LF_SHORT`, `LF_USHORT`, `LF_LONG`, `LF_ULONG`, `LF_QUADWORD`, `LF_UQUADWORD`) [UVTD/src/Symbols.cpp:100-175]().
* **UObject Array Unification:** Because Unreal changed its global object array container across engine versions (from `TStaticIndirectArrayThreadSafeRead` to `FFixedUObjectArray` and finally `FChunkedFixedUObjectArray`), `is_inactive_uobject_array_variant()` and `unify_uobject_array_if_needed()` normalize these containers to a uniform `TUObjectArray` representation [UVTD/src/Helpers.cpp:53-77,169-174]().

Sources:
- `UVTD/include/UVTD/Symbols.hpp`
- `UVTD/src/Symbols.cpp`
- `UVTD/src/Helpers.cpp`

---

## 2. Member Variables Dumper (`MemberVarsDumper`)

The `MemberVarsDumper` class iterates over CodeView type records, filtering for structures and classes (`LF_CLASS`, `LF_STRUCTURE`) that are marked valid for member variable extraction [UVTD/src/MemberVarsDumper.cpp:12-37,104-123]().

### Processing Flow
1. **Class Filtering:** It checks whether a class is a forward reference (`fwdref`) or an inactive UObject array variant, then verifies its presence in the configured symbol name map [UVTD/src/MemberVarsDumper.cpp:109-119]().
2. **Size Extraction:** The total class size is read directly from the PDB numeric leaf attached to `class_record->data.LF_CLASS.data` [UVTD/src/MemberVarsDumper.cpp:25-28]().
3. **Field Iteration:** `Symbols::for_each_field()` scans the `field_list` record, triggering `process_member()` for every `LF_MEMBER` entry encountered [UVTD/src/MemberVarsDumper.cpp:31-36]().
4. **Bitfield & Offset Extraction:** For each member, the offset is extracted as a variable-length numeric leaf, size is resolved via `Symbols::get_type_size()`, and bitfield metrics (`is_bitfield`, `bit_position`, `bit_length`) are retrieved [UVTD/src/MemberVarsDumper.cpp:62-93]().

Sources:
- `UVTD/src/MemberVarsDumper.cpp`
- `UVTD/include/UVTD/MemberVarsDumper.hpp`

---

## 3. VTable Dumper (`VTableDumper`)

The `VTableDumper` class extracts virtual function offsets, parameter signatures, and mangled suffixes to produce version-specific virtual table layout definition files (`VTableLayoutTemplates`) [UVTD/include/UVTD/Helpers.hpp:29]().

### Method Signature Sanitization and Mangling
Because function signatures change across engine builds or contain platform-specific types, `VTableDumper` implements type sanitization and mangling:
* `sanitize_type_for_identifier()` strips CV-qualifiers (`const`, `volatile`), reference modifiers (`&`, `&&`), and pointer markers (`*`), replacing template brackets and punctuation with clean underscores [UVTD/src/VTableDumper.cpp:28-100]().
* `normalize_type_for_mangling()` maps equivalent allocators (`TSizedDefaultAllocator<32>` to `FDefaultAllocator`) and `TObjectPtr<X>` to `X*` so that generated identifiers remain stable across engine versions [UVTD/src/VTableDumper.cpp:105-148]().
* `generate_mangled_suffix()` builds parameter-aware mangled suffixes for overloaded virtual methods [UVTD/src/VTableDumper.cpp:150-195]().

Sources:
- `UVTD/src/VTableDumper.cpp`
- `UVTD/include/UVTD/VTableDumper.hpp`

---

## 4. Code Generators

Once raw structures and virtual tables are parsed into memory, code generators convert this data into C++ headers, implementation source files, and template INIs.

```mermaid
graph TD
    subcode["Code Generation Subsystems"]
    A["TypeContainer"] -->| "Shared Container State" | B["UnrealVirtualGenerator"]
    A -->| "Versioned Member Variable Maps" | C["MemberVarsWrapperGenerator"]
    D["Symbols"] -->| "PDB Record Stream" | E["SolBindingsGenerator"]
    B -->| "Writes" | F["UnrealVirtualXX.hpp / .cpp"]
    C -->| "Writes" | G["MacroSetter.hpp"]
    E -->| "Writes" | H["GeneratedSolBindings"]
```
*Diagram 2: Code generation subsystems producing versioned Unreal virtual classes, macro setters, and Lua bindings.*

### Unreal Virtual Generator (`UnrealVirtualGenerator`)
`UnrealVirtualGenerator` generates version-specific header and source files (e.g., `UnrealVirtual427.hpp` and `UnrealVirtual427.cpp`) inside the Unreal dependency include tree [UVTD/src/UnrealVirtualGenerator.cpp:26-48](). It injects `#include` directives for VTable function bodies and handles conditional compilation blocks (`#ifdef`) for engine variants defined in JSON configuration [UVTD/src/UnrealVirtualGenerator.cpp:102-124]().

### Member Variables Wrapper Generator (`MemberVarsWrapperGenerator`)
`MemberVarsWrapperGenerator` consumes the aggregated `TypeContainer` data to output `MacroSetter.hpp` [UVTD/src/MemberVarsWrapperGenerator.cpp:151](). It emits accessor functions that perform runtime offset lookups from `MemberOffsets` maps, throwing a `std::runtime_error` if a variable does not exist in the targeted engine build [UVTD/src/MemberVarsWrapperGenerator.cpp:89-128]().

### Sol Bindings Generator (`SolBindingsGenerator`)
`SolBindingsGenerator` parses PDB symbols to generate Sol2 C++-to-Lua binding code, allowing scripting systems inside UE4SS to interact directly with engine types [UVTD/src/SolBindingsGenerator.cpp]().

Sources:
- `UVTD/src/UnrealVirtualGenerator.cpp`
- `UVTD/src/MemberVarsWrapperGenerator.cpp`
- `UVTD/src/SolBindingsGenerator.cpp`
- `UVTD/include/UVTD/Helpers.hpp`

---

## 5. Cross-Version Type Normalization and Merging (`TypeContainer`)

When processing multiple PDB versions sequentially, `TypeContainer::join()` merges type definitions while detecting breaking type or layout changes across engine versions [UVTD/src/TypeContainer.cpp:18-145]().

* **Type Comparison:** `types_are_different()` normalizes both types via `normalize_type_for_comparison()` before flagging a divergence, preventing false positives caused by allocator renames or whitespace variances [UVTD/src/TypeContainer.cpp:7-16]().
* **Versioned Storage:** When a type change is detected for a class member, the original type and version metadata are recorded in `MemberVariable::types_by_version` indexed by the base version string (e.g., `"4_27"`, `"5_01"`), while updating the active layout to the newer type [UVTD/src/TypeContainer.cpp:80-118]().

Sources:
- `UVTD/src/TypeContainer.cpp`
- `UVTD/include/UVTD/TypeContainer.hpp`
- `UVTD/src/Helpers.cpp`

---

# Page: UVTD Configuration and Layout Templates

# UVTD Configuration and Layout Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/generated_include/MacroSetter.hpp](UE4SS/generated_include/MacroSetter.hpp)
- [UVTD/include/UVTD/Config.hpp](UVTD/include/UVTD/Config.hpp)
- [UVTD/include/UVTD/ConfigUtil.hpp](UVTD/include/UVTD/ConfigUtil.hpp)
- [UVTD/include/UVTD/PDBNameInfo.hpp](UVTD/include/UVTD/PDBNameInfo.hpp)
- [UVTD/src/Config.cpp](UVTD/src/Config.cpp)
- [assets/Default_UVTD_Configs/Config/class_rename_map.json](assets/Default_UVTD_Configs/Config/class_rename_map.json)
- [assets/Default_UVTD_Configs/Config/member_rename_map.json](assets/Default_UVTD_Configs/Config/member_rename_map.json)
- [assets/Default_UVTD_Configs/Config/object_items.json](assets/Default_UVTD_Configs/Config/object_items.json)
- [assets/Default_UVTD_Configs/Config/pdbs_to_dump.json](assets/Default_UVTD_Configs/Config/pdbs_to_dump.json)
- [assets/Default_UVTD_Configs/Config/suffix_definitions.json](assets/Default_UVTD_Configs/Config/suffix_definitions.json)
- [assets/Default_UVTD_Configs/Config/types_filter.json](assets/Default_UVTD_Configs/Config/types_filter.json)
- [assets/Default_UVTD_Configs/Config/types_not_to_dump.json](assets/Default_UVTD_Configs/Config/types_not_to_dump.json)
- [assets/Default_UVTD_Configs/Config/valid_udt_names.json](assets/Default_UVTD_Configs/Config/valid_udt_names.json)
- [assets/Default_UVTD_Configs/Config/virtual_generator_includes.json](assets/Default_UVTD_Configs/Config/virtual_generator_includes.json)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_17_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_17_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_23_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_23_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_24_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_24_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_25_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_25_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_27_CasePreserving_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_27_CasePreserving_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_27_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_27_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_00_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_00_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_01_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_01_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_02_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_02_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_03_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_03_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_04_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_04_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_05_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_05_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_08_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_08_Template.ini)
- [assets/VTableLayoutTemplates/VTableLayout_5_08_Template.ini](assets/VTableLayoutTemplates/VTableLayout_5_08_Template.ini)

</details>



## Purpose and Scope
This document details the configuration system and generated layout templates of the UnrealVTableDumper (UVTD) tool within the UE4SS codebase. It covers the JSON-based configuration schema (`types_filter.json`, `pdbs_to_dump.json`, rename maps, `object_items.json`), the singleton configuration loader (`RC::UVTD::UVTDConfig`), the utility access layer (`RC::UVTD::ConfigUtil`), PDB filename parsing (`RC::UVTD::PDBNameInfo`), and the structure and parsing of engine-version-specific `MemberVariableLayout` and `VTableLayout` template INI files used during code generation and runtime initialization.

---

## 1. UVTD Configuration Architecture (`UVTDConfig` and `ConfigUtil`)

The configuration subsystem relies on a singleton pattern managed by `RC::UVTD::UVTDConfig` [UVTD/include/UVTD/Config.hpp:55-101]() and accessed via inline utility functions inside the `RC::UVTD::ConfigUtil` namespace [UVTD/include/UVTD/ConfigUtil.hpp:12-188](). During initialization, the configuration loader reads schema definitions from the configuration directory using the Glaze JSON library (`glz::read_json`) [UVTD/src/Config.cpp:75-150]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    direction TB
    ConfigDir["Config Directory"] -->|Load JSON| UVTDConfig["RC::UVTD::UVTDConfig (Singleton)"]
    UVTDConfig -->|Exposes Collections| ConfigUtil["RC::UVTD::ConfigUtil Namespace"]
    ConfigUtil -->|Provides Getters| Dumpers["UVTD Dumpers & Generators"]
    
    style UVTDConfig fill:#none
    style ConfigUtil fill:#none
    style Dumpers fill:#none
    
    classDef default stroke:#333,stroke-width:2px;
```
*Diagram 1: Configuration Loading and Access Architecture linking JSON files to `UVTDConfig` and `ConfigUtil`.*

Sources: [UVTD/include/UVTD/Config.hpp:55-101](), [UVTD/include/UVTD/ConfigUtil.hpp:12-188](), [UVTD/src/Config.cpp:75-150]()

---

##. 2. JSON Configuration Files and Filters

UVTD uses several JSON configuration files located under the configuration directory to control symbol processing, type filtering, and target PDB selection.

### Type Filtering (`types_filter.json`)
The `types_filter.json` file categorizes types into distinct filter lists managed by `RC::UVTD::TypeFilterCategory`:
* **Complete Exclusion (`CompleteExclusion`)**: Types entirely omitted from reflection and dumping (e.g., helper structs, system internals).
* **Exclude From Getters (`ExcludeFromGetters`)**: Types excluded from automated getter method generation.
* **Exclude From Sol Bindings (`ExcludeFromSolBindings`)**: Types excluded from Sol2 Lua binding generation.

```json
{
  "complete_exclusion": [
    "FUnversionedStructSchema",
    "UAISystemBase",
    "UBlueprint"
  ],
  "exclude_from_getters": [
    "FVector2D",
    "TStatId"
  ]
}
```
*[assets/Default_UVTD_Configs/Config/types_filter.json:1-131]() provides the comprehensive default exclusion lists.*

### Object Items (`object_items.json`)
`object_items.json` defines the core UDTs and engine classes inspected by UVTD, specifying bit flags indicating whether an item is valid for VTable analysis (`valid_for_vtable`) and/or member variable offset collection (`valid_for_member_vars`) [assets/Default_UVTD_Configs/Config/object_items.json:1-303]().

### Target PDBs (`pdbs_to_dump.json`)
`pdbs_to_dump.json` maintains an ordered array of relative paths pointing to engine PDB files spanning Unreal Engine versions `4.07` through `5.08` [assets/Default_UVTD_Configs/Config/pdbs_to_dump.json:1-33]().

Sources: [assets/Default_UVTD_Configs/Config/types_filter.json:1-131](), [assets/Default_UVTD_Configs/Config/object_items.json:1-303](), [assets/Default_UVTD_Configs/Config/pdbs_to_dump.json:1-33]()

---

## 3. Rename Maps and Version Normalization

To handle engine refactoring across minor and major versions without breaking client code, UVTD implements both class and member-level rename maps.

### Class Rename Map (`class_rename_map`)
The `class_rename_map` maps a PDB class name to the normalized name under which it is emitted [UVTD/include/UVTD/Config.hpp:77-82](). For instance, if the engine renamed a class outright (such as `UAssetClassProperty` becoming `USoftClassProperty` in `4.18` with an identical memory layout), emitting the old class under the unified new name guarantees a single set of member offsets across all versions.

### Member Rename Map (`member_rename_map`)
`member_rename_map.json` defines structured member renames using the `MemberRenameInfo` schema [assets/Default_UVTD_Configs/Config/member_rename_map.json:1-68](), [UVTD/include/UVTD/Config.hpp:22-28]():

```cpp
struct MemberRenameInfo
{
    File::StringType mapped_name{};
    File::StringType mapped_type_name{};
    bool generate_alias_setter{false};
    File::StringType description{};
};
```
For example, private fields in `UObjectBase` (`Class`, `Name`, `Outer`) are mapped to their internal reflections (`ClassPrivate`, `NamePrivate`, `OuterPrivate`) with alias setter generation enabled [assets/Default_UVTD_Configs/Config/member_rename_map.json:1-23]().

Sources: [UVTD/include/UVTD/Config.hpp:22-82](), [assets/Default_UVTD_Configs/Config/member_rename_map.json:1-68]()

---

## 4. PDB Naming and Suffix Mechanics (`PDBNameInfo`)

PDB files follow the naming convention `Major_Minor[_Suffix1][_Suffix2]` (e.g., `4_27`, `5_01_CasePreserving`) [UVTD/include/UVTD/PDBNameInfo.hpp:18-21](). The `RC::UVTD::PDBNameInfo` struct parses these strings into structured components to support specialized build variants and macro generation.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    direction TB
    PDBFile["PDB Filename Stem"] -->|"PDBNameInfo::parse()"| Parser["RC::UVTD::PDBNameInfo"]
    Parser -->|Extracts| MajMin["Major & Minor Version"]
    Parser -->|Extracts| Suffixes["Suffix Array & Count"]
    Parser -->|Derives| BaseVer["base_version (e.g. 4_27)"]
    Parser -->|Derives| MacroGen["suffix_to_macro() -> WithMacro"]
    
    style Parser fill:#none
    style MajMin fill:#none
    style Suffixes fill:#none
    style BaseVer fill:#none
    style MacroGen fill:#none
    
    classDef default stroke:#333,stroke-width:2px;
```
*Diagram 2: PDB filename parsing and suffix resolution flow utilizing `RC::UVTD::PDBNameInfo`.*

The helper `ConfigUtil::HasSuffixVariant` scans `pdbs_to_dump` to verify if a suffix variant exists for a specific base version [UVTD/include/UVTD/ConfigUtil.hpp:172-179](), while `GetSuffixIfdefMacro` resolves preprocessor guards such as `WITH_CASE_PRESERVING_NAME` [UVTD/include/UVTD/ConfigUtil.hpp:159-168]().

Sources: [UVTD/include/UVTD/PDBNameInfo.hpp:18-176](), [UVTD/include/UVTD/ConfigUtil.hpp:159-179]()

---

## 5. Generated Layout Template INIs

UVTD generates and consumes layout template INIs (e.g., `MemberVariableLayout_4_26_Template.ini` and `VTableLayout_5_08_Template.ini`) per engine version. These files define absolute byte offsets, total struct sizes, and bitfield packing rules.

### Structure of `MemberVariableLayout` INIs
Each section corresponds to a reflected class or struct, listing member offsets in hexadecimal notation alongside metadata comments detailing type sizes and bitfield specifications [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini:1-127]():

```ini
[UObjectBase]
; Total Size: 0x28
; EObjectFlags                        Size: 0x0004
ObjectFlags = 0x8
; int32                               Size: 0x0004
InternalIndex = 0xC
; UClass*                             Size: 0x0008
ClassPrivate = 0x10
; FName                               Size: 0x0008
NamePrivate = 0x18
; UObject*                            Size: 0x0008
OuterPrivate = 0x20
UEP_TotalSize = 0x28

[UGameViewportClient]
; uint32                              Size: 0x0004
bShowTitleSafeZone = 0x6C:0:1:4
```

### INI Parsing and Macro Application
At build and initialization time, UE4SS parses these template INIs using helper macro setters [UE4SS/generated_include/MacroSetter.hpp:1-22](). Bitfield indicators are parsed to extract bit positions, bit lengths, and storage sizes:

```cpp
auto ParseMemberOffset = [](const File::StringType& val_str, auto& offsets, auto& bitfields, const File::StringType& member_name)
{
    try {
        int32_t offset = std::stoi(val_str, nullptr, 0);
        offsets.emplace(member_name, offset);
        size_t colon1 = val_str.find(':');
        if (colon1 != File::StringType::npos && colon1 + 1 < val_str.size()) {
            uint8_t bit_pos = static_cast<uint8_t>(std::stoi(val_str.substr(colon1 + 1)));
            uint8_t bit_len = 1;
            uint8_t storage_size = 1;
            // Additional bitfield extraction...
            bitfields.emplace(member_name, Unreal::BitfieldInfo{bit_pos, bit_len, storage_size});
        }
    } catch (const std::exception&) {}
};
```

Sources: [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini:1-127](), [UE4SS/generated_include/MacroSetter.hpp:1-22]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [UE4SS/CMakeLists.txt](UE4SS/CMakeLists.txt)
- [UE4SS/proxy_generator/CMakeLists.txt](UE4SS/proxy_generator/CMakeLists.txt)
- [UE4SS/proxy_generator/proxy/CMakeLists.txt](UE4SS/proxy_generator/proxy/CMakeLists.txt)
- [UE4SS/xmake.lua](UE4SS/xmake.lua)
- [UVTD/CMakeLists.txt](UVTD/CMakeLists.txt)
- [deps/first/patternsleuth_bind/Cargo.lock](deps/first/patternsleuth_bind/Cargo.lock)
- [deps/first/patternsleuth_bind/Cargo.toml](deps/first/patternsleuth_bind/Cargo.toml)
- [deps/first/patternsleuth_bind/xmake.lua](deps/first/patternsleuth_bind/xmake.lua)
- [deps/first/xmake.lua](deps/first/xmake.lua)
- [deps/third/CMakeLists.txt](deps/third/CMakeLists.txt)
- [tools/xmakescripts/modules/cargo/cargo_helpers.lua](tools/xmakescripts/modules/cargo/cargo_helpers.lua)
- [tools/xmakescripts/rules/rust_rules.lua](tools/xmakescripts/rules/rust_rules.lua)
- [xmake.lua](xmake.lua)

</details>



This document describes the build infrastructure for UE4SS, covering both CMake and XMake build systems, build configuration generation, proxy DLL creation, cross-compilation support, and Rust integration. For CI/CD workflows that use these build systems, see [CI/CD and Release Pipeline](#9). For compiler version requirements and detection, see [Compiler Detection and Version Requirements](#8.5).

## Overview

UE4SS supports two build systems that can be used interchangeably:

1.  **CMake** (version 3.22+) - Primary build system with Visual Studio and Ninja generator support [CMakeLists.txt:1-107]()
2.  **XMake** (version 2.9.3+) - Alternative build system with advanced Lua-based scripting [xmake.lua:1-75]()

Both systems produce identical outputs and support the same build configurations. The build infrastructure includes:

*   Multi-configuration build modes (Target, Config, Platform) [README.md:88-106]()
*   Automatic proxy DLL generation from system DLLs or export files [UE4SS/proxy_generator/CMakeLists.txt:1-13]()
*   Linux-to-Windows cross-compilation via `xwin-clang` or `wine-msvc` [xmake.lua:62-67]()
*   Integrated Rust toolchain for the `patternsleuth` pattern scanner [deps/first/patternsleuth_bind/Cargo.toml:1-10]()
*   Compiler version validation (MSVC 14.43+, Rust 1.73.0+) [CMakeLists.txt:54]() [README.md:67-72]()

Sources: [CMakeLists.txt:1-107](), [xmake.lua:1-75](), [README.md:63-106](), [UE4SS/proxy_generator/CMakeLists.txt:1-13](), [deps/first/patternsleuth_bind/Cargo.toml:1-10]()

## Build Configuration System

Build modes follow the structure: `<Target>__<Config>__<Platform>` [README.md:90]()

| Component | Options | Description |
| :--- | :--- | :--- |
| **Target** | `Game`, `LessEqual421`, `CasePreserving` | UE version and feature compatibility [README.md:94-98]() |
| **Config** | `Shipping`, `Dev`, `Debug`, `Test` | Optimization and debug settings [README.md:99-103]() |
| **Platform** | `Win64` | Target architecture (64-bit Windows) [README.md:105-106]() |

**Example configurations:**

*   `Game__Shipping__Win64` - Release build for UE 4.22+
*   `Game__Dev__Win64` - Development build with stats/profiling
*   `LessEqual421__Shipping__Win64` - Release build for UE 4.21 and earlier

### CMake Configuration Generation

Title: CMake Build Mode Flow
```mermaid
graph TD
    subgraph "Logic [cmake/modules]"
        ProjectConfig["ProjectConfig.cmake<br/>ue4ss_initialize_project()"]
        UtilitiesMod["Utilities.cmake<br/>generate_build_configurations()"]
    end

    subgraph "Output Modes"
        BuildModes["Build Modes<br/>Game__Shipping__Win64<br/>Game__Dev__Win64"]
        CMakeConfigs["CMAKE_CONFIGURATION_TYPES"]
    end
    
    ProjectConfig --> UtilitiesMod
    UtilitiesMod --> BuildModes
    BuildModes --> CMakeConfigs
    
    CMakeConfigs --> NinjaGen["Ninja Generator<br/>(Single-config)"]
    CMakeConfigs --> MSVCGen["Visual Studio 17 2022<br/>(Multi-config)"]
```

The `generate_build_configurations()` function processes the project list to create all valid mode combinations [CMakeLists.txt:81-82](). The resulting configurations are set via `CMAKE_CONFIGURATION_TYPES` for multi-config generators or `CMAKE_BUILD_TYPE` for single-config generators [CMakeLists.txt:79-86]().

Sources: [CMakeLists.txt:79-86]()

### XMake Mode Generation

Title: XMake Mode Architecture
```mermaid
graph TD
    subgraph "Configuration Space"
        XMakeRoot["xmake.lua<br/>set_config()"]
        ModeGen["generate_compilation_modes()<br/>(xmakescripts/modules)"]
    end

    subgraph "Rule Application"
        BaseRule["rule('ue4ss.base')<br/>add_deps()"]
        CoreRule["rule('ue4ss.core')<br/>Applied to targets"]
    end
    
    XMakeRoot --> ModeGen
    ModeGen --> BaseRule
    BaseRule --> CoreRule
    
    CoreRule --> UE4SS_T["target('UE4SS')"]
    CoreRule --> UVTD_T["target('UnrealVTableDumper')"]
```

XMake generates modes dynamically using the scripts in `tools/xmakescripts/rules/` and adds them as dependencies to the `ue4ss.base` rule [xmake.lua:21-31](). All targets automatically inherit these mode rules through `add_rules("ue4ss.core")` [xmake.lua:34]().

Sources: [xmake.lua:21-41]()

## CMake Build System

### Project Structure

Title: CMake Monorepo Target Hierarchy
```mermaid
graph TB
    Root["CMakeLists.txt<br/>(UE4SSMonorepo)"]
    
    subgraph "Infrastructure Modules"
        CompilerDet["CompilerDetection.cmake<br/>detect_and_print_compiler()"]
        VersionCheck["VersionChecks.cmake<br/>perform_version_checks()"]
        ProjectConf["ProjectConfig.cmake<br/>ue4ss_initialize_project()"]
    end
    
    subgraph "Primary Targets"
        Deps["deps/<br/>Third-party & First-party"]
        UE4SSProj["UE4SS/<br/>Main Library"]
        ProxyGen["UE4SS/proxy_generator/<br/>Proxy DLL Generator"]
        UVTD["UVTD/<br/>UnrealVTableDumper"]
        CppMods["cppmods/<br/>Built-in Mods"]
    end
    
    Root --> CompilerDet
    Root --> VersionCheck
    Root --> ProjectConf
    
    Root --> Deps
    Root --> UE4SSProj
    Root --> UVTD
    Root --> CppMods
    
    UE4SSProj --> ProxyGen
```

The primary build system is driven by CMake 3.22+, utilizing `CMakeLists.txt` at the root and target-specific configurations across subdirectories [CMakeLists.txt:1-107](). Dependencies are managed via subdirectories and FetchContent [deps/third/CMakeLists.txt:1-116]().

For details, see [CMake Build System](#8.1).

Sources: [CMakeLists.txt:1-107](), [deps/third/CMakeLists.txt:1-116]()

## XMake Build System

XMake provides a lightweight, scripting-driven alternative using `xmake.lua` configurations [xmake.lua:1-75](). It integrates natively with Cargo for Rust library compilation [deps/first/xmake.lua:31-38]() and handles package requirements dynamically [UE4SS/xmake.lua:5-12]().

For details, see [XMake Build System](#8.4).

Sources: [xmake.lua:1-75](), [UE4SS/xmake.lua:1-124](), [deps/first/xmake.lua:1-50]()

## Proxy Generation System

The `proxy_generator` tool automatically creates proxy DLL export wrappers allowing UE4SS to hook into host processes via DLL redirection (e.g., `dwmapi.dll`) [UE4SS/proxy_generator/CMakeLists.txt:1-13]().

For details, see [CMake Proxy Generation](#8.2).

Sources: [UE4SS/proxy_generator/CMakeLists.txt:1-13]()

## Cross-Compilation Support

Cross-compilation from Linux environments targeting Windows is supported through specialized toolchain configurations using `xwin-clang` or `wine-msvc` integration within XMake [xmake.lua:62-67](), [deps/first/xmake.lua:15-50]().

For details, see [Cross-Compilation Support](#8.3).

Sources: [xmake.lua:62-67](), [deps/first/xmake.lua:15-50]()

## Compiler Detection and Version Requirements

Both build systems enforce strict toolchain version constraints to guarantee C++23 and Rust compilation compatibility:
*   **MSVC**: Toolset version >= 14.43.0 [README.md:68-70]()
*   **Rust**: Version >= 1.73.0 [README.md:72]()

Checks are executed automatically during configuration steps [CMakeLists.txt:54](), [tools/xmakescripts/rules/version_rules.lua:26-86]().

For details, see [Compiler Detection and Version Requirements](#8.5).

Sources: [CMakeLists.txt:54](), [README.md:67-72](), [tools/xmakescripts/rules/version_rules.lua:1-86]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [UE4SS/CMakeLists.txt](UE4SS/CMakeLists.txt)
- [UE4SS/proxy_generator/CMakeLists.txt](UE4SS/proxy_generator/CMakeLists.txt)
- [UE4SS/proxy_generator/proxy/CMakeLists.txt](UE4SS/proxy_generator/proxy/CMakeLists.txt)
- [UVTD/CMakeLists.txt](UVTD/CMakeLists.txt)
- [cmake/modules/ArchitectureDetection.cmake](cmake/modules/ArchitectureDetection.cmake)
- [cmake/modules/CompilerDetection.cmake](cmake/modules/CompilerDetection.cmake)
- [cmake/modules/CompilerOptions/CMakeLists.txt](cmake/modules/CompilerOptions/CMakeLists.txt)
- [cmake/modules/CompilerOptions/clang.cmake](cmake/modules/CompilerOptions/clang.cmake)
- [cmake/modules/CompilerOptions/gnu.cmake](cmake/modules/CompilerOptions/gnu.cmake)
- [cmake/modules/CompilerOptions/msvc-compatible.cmake](cmake/modules/CompilerOptions/msvc-compatible.cmake)
- [cmake/modules/FindLLVMTools.cmake](cmake/modules/FindLLVMTools.cmake)
- [cmake/modules/IDEOrganization.cmake](cmake/modules/IDEOrganization.cmake)
- [cmake/modules/Utilities.cmake](cmake/modules/Utilities.cmake)
- [deps/CMakeLists.txt](deps/CMakeLists.txt)
- [deps/first/ASMHelper/CMakeLists.txt](deps/first/ASMHelper/CMakeLists.txt)
- [deps/first/DynamicOutput/CMakeLists.txt](deps/first/DynamicOutput/CMakeLists.txt)
- [deps/first/File/CMakeLists.txt](deps/first/File/CMakeLists.txt)
- [deps/first/IniParser/CMakeLists.txt](deps/first/IniParser/CMakeLists.txt)
- [deps/first/Input/CMakeLists.txt](deps/first/Input/CMakeLists.txt)
- [deps/first/JSON/CMakeLists.txt](deps/first/JSON/CMakeLists.txt)
- [deps/first/LuaMadeSimple/CMakeLists.txt](deps/first/LuaMadeSimple/CMakeLists.txt)
- [deps/first/LuaRaw/CMakeLists.txt](deps/first/LuaRaw/CMakeLists.txt)
- [deps/first/ParserBase/CMakeLists.txt](deps/first/ParserBase/CMakeLists.txt)
- [deps/first/SinglePassSigScanner/CMakeLists.txt](deps/first/SinglePassSigScanner/CMakeLists.txt)
- [deps/third/CMakeLists.txt](deps/third/CMakeLists.txt)
- [deps/third/GLFW/CMakeLists.txt](deps/third/GLFW/CMakeLists.txt)
- [deps/third/PolyHook_2_0/CMakeLists.txt](deps/third/PolyHook_2_0/CMakeLists.txt)
- [deps/third/corrosion/CMakeLists.txt](deps/third/corrosion/CMakeLists.txt)
- [deps/third/imgui/CMakeLists.txt](deps/third/imgui/CMakeLists.txt)
- [deps/third/raw_pdb/CMakeLists.txt](deps/third/raw_pdb/CMakeLists.txt)
- [deps/third/zydis/CMakeLists.txt](deps/third/zydis/CMakeLists.txt)

</details>



This document describes the CMake build configuration for UE4SS, including the root build structure, target organization, dependency management via `FetchContent`, and build mode generation. For information about proxy DLL generation, see [8.2 CMake Proxy Generation](). For cross-compilation setup, see [8.3 Cross-Compilation Support](). For alternative build systems, see [8.4 XMake Build System]().

## Overview

The UE4SS CMake build system is organized as a monorepo project that builds multiple targets including the core `UE4SS` shared library, the `UnrealVTableDumper` executable, proxy DLLs, and C++ mods. The build system uses CMake 3.22+ `[CMakeLists.txt:1-1]()` and requires C++23 support `[CMakeLists.txt:6-8]()`, with modular configuration through custom CMake modules located in `cmake/modules/`.

Sources: `[CMakeLists.txt:1-10]()`

## Root Build Structure

The root `CMakeLists.txt` establishes the build environment and orchestrates the compilation of all targets through a modular design:

Title: Build System Orchestration
```mermaid
graph TB
    Root["CMakeLists.txt"]
    Modules["cmake/modules/"]
    Deps["deps/"]
    UE4SS_Dir["UE4SS/"]
    UVTD_Dir["UVTD/"]
    CppMods["cppmods/"]
    
    ProjectConfig["ue4ss_initialize_project()"]
    CompilerDet["detect_and_print_compiler()"]
    VersionCheck["perform_version_checks()"]
    Utilities["generate_build_configurations()"]
    IDEOrg["organize_all_targets()"]
    
    Root --> Modules
    Modules --> ProjectConfig
    Modules --> CompilerDet
    Modules --> VersionCheck
    Modules --> Utilities
    Modules --> IDEOrg
    
    Root --> Deps
    Root --> UE4SS_Dir
    Root --> UVTD_Dir
    Root --> CppMods
    
    UE4SS_Dir --> ProxyGen["proxy_generator/"]
```

**Root CMakeLists.txt Configuration Structure**

The root CMakeLists performs initialization in this sequence:

| Step | Function/Module | Purpose |
|------|----------------|---------|
| 1 | `enable_language(CXX ASM_MASM)` | Enable C++ and MASM assembly `[CMakeLists.txt:10-10]()` |
| 2 | `CMAKE_MODULE_PATH` setup | Add custom module directories `[CMakeLists.txt:15-15]()` |
| 3 | `ue4ss_initialize_project()` | Initialize project configuration `[CMakeLists.txt:39-39]()` |
| 4 | `detect_and_print_compiler()` | Detect and report compiler info `[CMakeLists.txt:50-50]()` |
| 5 | `perform_version_checks()` | Validate compiler/tool versions `[CMakeLists.txt:54-54]()` |
| 6 | `ue4ss_initialize_compiler_flags()` | Set up compiler flags `[CMakeLists.txt:77-77]()` |
| 7 | `generate_build_configurations()` | Generate build mode combinations `[CMakeLists.txt:82-82]()` |
| 8 | `setup_build_configuration()` | Set default configuration `[CMakeLists.txt:86-86]()` |
| 9 | `add_subdirectory()` calls | Add all project subdirectories `[CMakeLists.txt:89-94]()` |
| 10 | `organize_all_targets()` | Organize targets in IDE folders `[CMakeLists.txt:98-98]()` |
| 11 | `apply_compiler_settings_to_targets()` | Apply compiler options to all targets `[CMakeLists.txt:107-107]()` |

Sources: `[CMakeLists.txt:1-107]()`

## CMake Module System

The build system uses custom CMake modules to organize configuration logic:

Title: Configuration Logic Flow
```mermaid
graph LR
    subgraph ConfigurationModules
        PC["ProjectConfig.cmake"]
        CD["CompilerDetection.cmake"]
        VC["VersionChecks.cmake"]
    end
    
    subgraph BuildUtilities
        Util["Utilities.cmake"]
        CO["CompilerOptions"]
    end
    
    subgraph IDEOrganization
        IO["IDEOrganization.cmake"]
        IV["IDEVisibility.cmake"]
        TPW["ThirdPartyWarnings.cmake"]
    end
    
    PC --> Util
    CD --> VC
    Util --> CO
    IO --> IV
    IO --> TPW
```

**Key Module Functions**

| Module | Key Functions | Purpose |
|------|---------------|---------|
| `ProjectConfig.cmake` | `ue4ss_initialize_project()` | Sets `UE4SS_PROJECTS` list, global definitions `[CMakeLists.txt:39-42]()` |
| `CompilerDetection.cmake` | `detect_and_print_compiler()` | Identifies MSVC/Clang/GCC and reports version `[CMakeLists.txt:50-50]()` |
| `VersionChecks.cmake` | `perform_version_checks()` | Validates compiler and tool requirements `[CMakeLists.txt:54-54]()` |
| `Utilities.cmake` | `ue4ss_initialize_compiler_flags()`<br/>`generate_build_configurations()` | Initializes compiler flags and creates triplet build configurations `[CMakeLists.txt:77-82](), [cmake/modules/Utilities.cmake:40-135]()` |
| `IDEOrganization.cmake` | `organize_all_targets()`<br/>`apply_compiler_settings_to_targets()` | Organizes targets in IDE folders and applies PUBLIC compiler options `[CMakeLists.txt:98-107](), [cmake/modules/IDEOrganization.cmake:177-181]()` |

Sources: `[CMakeLists.txt:14-26](), [cmake/modules/Utilities.cmake:1-135]()`

## Target Hierarchy

The build produces multiple output targets organized in a hierarchy:

Title: Build Target Dependencies
```mermaid
graph TB
    subgraph MainTargets
        UE4SS["UE4SS"]
        UVTD["UnrealVTableDumper"]
    end
    
    subgraph ProxySubsystem
        ProxyGen["proxy_generator"]
        ProxyDLL["proxy"]
    end
    
    subgraph Dependencies
        FirstParty["File, Unreal, LuaMadeSimple, SinglePassSigScanner"]
        ThirdParty["fmt, ImGui, PolyHook_2, glaze, raw_pdb"]
        Rust["patternsleuth_bind"]
    end
    
    ProxyGen --> ProxyDLL
    UE4SS --> FirstParty
    UE4SS --> ThirdParty
    UE4SS --> Rust
    UVTD --> FirstParty
    UVTD --> ThirdParty
    ProxyDLL --> ProxyGen
```

### UE4SS Target

The `UE4SS` target is defined in `[UE4SS/CMakeLists.txt:59-59]()` and produces the core `UE4SS.dll` library:

| Property | Value |
|----------|-------|
| Type | `SHARED` library `[UE4SS/CMakeLists.txt:59-59]()` |
| Standard | C++23 (`cxx_std_23`) `[UE4SS/CMakeLists.txt:62-62]()` |
| Output Name | `UE4SS` `[UE4SS/CMakeLists.txt:165-166]()` |
| IPO/LTO | Enabled `[UE4SS/CMakeLists.txt:158-158]()` |
| Runtime Library | Dynamic CRT (`/MD`, `/MDd`) `[UE4SS/CMakeLists.txt:162-162]()` |

**Compile Definitions** (PRIVATE):
- `RC_UE4SS_EXPORTS` - Export symbols `[UE4SS/CMakeLists.txt:114-114]()`
- `RC_*_BUILD_STATIC` - Static linking flags for first-party dependencies `[UE4SS/CMakeLists.txt:115-130]()`

Sources: `[UE4SS/CMakeLists.txt:1-172]()`

### UVTD Target

The `UnrealVTableDumper` target is defined in `[UVTD/CMakeLists.txt:11-11]()`:

| Property | Value |
|----------|-------|
| Type | `EXECUTABLE` `[UVTD/CMakeLists.txt:11-11]()` |
| Standard | C++23 `[UVTD/CMakeLists.txt:22-22]()` |
| Static Defines | `RC_UNREAL_BUILD_STATIC`, etc. `[UVTD/CMakeLists.txt:27-40]()` |

Sources: `[UVTD/CMakeLists.txt:1-49]()`

## Dependency Management

Dependencies are linked to targets with appropriate visibility:

**First-Party (Internal)**: Linked to UE4SS in `[UE4SS/CMakeLists.txt:137-144]()`, including `File`, `DynamicOutput`, `Unreal`, and `LuaMadeSimple`.

**Third-Party (External)**: Managed via `FetchContent` in `[deps/third/CMakeLists.txt:1-115]()`:
- `glaze`: JSON library `[deps/third/CMakeLists.txt:10-15]()`
- `ImGui`: GUI framework `[deps/third/CMakeLists.txt:27-33]()`
- `PolyHook2`: Hooking library `[deps/third/CMakeLists.txt:63-68]()`
- `Corrosion`: Rust integration for `patternsleuth_bind` `[deps/third/CMakeLists.txt:81-88]()`

Sources: `[UE4SS/CMakeLists.txt:137-151](), [deps/third/CMakeLists.txt:1-183]()`

## Build Configurations

The build system generates triplet configurations `{TargetType}__{ConfigType}__{Platform}`:

**Target Types**:
- `Game`: Standard Unreal game `[cmake/modules/Utilities.cmake:40-65]()`
- `CasePreserving`: Enables case-preserving support
- `LessEqual421`: Enables compatibility flags

**Configuration Types**:
- `Debug`: Debug build flags `[cmake/modules/Utilities.cmake:54-55]()`
- `Dev`: Development build flags
- `Shipping`: Shipping build flags with optimizations
- `Test`: Test build flags

**Output Directory Structure**: Configured in `[CMakeLists.txt:60-62]()` to create paths like `[BuildDir]/Game__Shipping__Win64/bin/`.

Sources: `[CMakeLists.txt:58-63](), [cmake/modules/Utilities.cmake:40-135]()`

## Compiler Settings Application

Compiler options are applied to all targets through `apply_compiler_settings_to_targets()` `[cmake/modules/IDEOrganization.cmake:177-181]`.

**MSVC/Clang-cl Options**: Configured in `[cmake/modules/CompilerOptions/msvc-compatible.cmake:1-46]()`.
- Base flags: `/W3`, `/Zc:inline`, `/Zc:strictStrings`, `/Gy` `[cmake/modules/CompilerOptions/msvc-compatible.cmake:7-7]()`
- Shipping flags: `/Zi` (debug symbols in release), `/LTCG`, `/OPT:REF`, `/OPT:ICF` `[cmake/modules/CompilerOptions/msvc-compatible.cmake:33-46]()`
- Default Linker: `/DEBUG:FULL` for executables `[cmake/modules/CompilerOptions/msvc-compatible.cmake:27-27]()`

Sources: `[cmake/modules/CompilerOptions/msvc-compatible.cmake:1-46](), [cmake/modules/IDEOrganization.cmake:177-192]()`

## Version Management

The version is extracted from `UE4SS/generated_src/version.cache` `[UE4SS/CMakeLists.txt:22-22]()` and parsed into major, minor, hotfix, prerelease, and beta components `[UE4SS/CMakeLists.txt:23-28]()`. Git SHA is retrieved via the Git executable `[UE4SS/CMakeLists.txt:31-46]()`.

Sources: `[UE4SS/CMakeLists.txt:17-49]()`

## IDE Organization

Targets are organized into logical folders for IDE project views:

**Folder Mapping**: Defined in `organize_targets_by_source_dir()` `[cmake/modules/IDEOrganization.cmake:120-174]()`:
- `UE4SS` -> `"RE-UE4SS"` `[cmake/modules/IDEOrganization.cmake:167-168]()`
- `UVTD` -> `"Programs"` `[cmake/modules/IDEOrganization.cmake:169-170]()`
- `cppmods` -> `"Mods"` `[cmake/modules/IDEOrganization.cmake:165-166]()`
- `deps/third` -> `"deps/third"` `[cmake/modules/IDEOrganization.cmake:163-164]()`

Sources: `[cmake/modules/IDEOrganization.cmake:120-174]()`

---

# Page: CMake Proxy Generation

# CMake Pump/Proxy Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [UE4SS/CMakeLists.txt](UE4SS/CMakeLists.txt)
- [UE4SS/proxy_generator/CMakeLists.txt](UE4SS/proxy_generator/CMakeLists.txt)
- [UE4SS/proxy_generator/main.cpp](UE4SS/proxy_generator/main.cpp)
- [UE4SS/proxy_generator/proxy/CMakeLists.txt](UE4SS/proxy_generator/proxy/CMakeLists.txt)
- [UVTD/CMakeLists.txt](UVTD/CMakeLists.txt)
- [deps/third/CMakeLists.txt](deps/third/CMakeLists.txt)
- [docs/installation-guide.md](docs/installation-guide.md)
- [docs/lua-api/classes/unrealversion.md](docs/lua-api/classes/unrealversion.md)

</details>



## Purpose and Scope

This document describes the CMake-based proxy DLL generation system used by UE4SS to create DLL injection proxies. The `proxy_generator` system analyzes Windows system DLLs or pre-generated export files to create proxy DLLs that forward calls to the original system DLL while simultaneously loading the UE4SS core.

For information about how the proxy DLL is used at runtime to inject UE4SS into the game process, see [Proxy DLL and Injection Mechanism](). For information about the overall CMake build system, see [CMake Build System]().

## System Overview

The proxy generation system consists of two primary components defined in the `UE4SS` subproject:

1.  **`proxy_generator` executable**: A C++ tool that performs PE analysis on DLLs or parses `.exports` files to generate source code. [UE4SS/proxy_generator/CMakeLists.txt:3-6]()
2.  **`proxy` library target**: A CMake target that compiles the generated source, assembly, and module definition files into the final proxy DLL (e.g., `dwmapi.dll`). [UE4SS/proxy_generator/proxy/CMakeLists.txt:45-49]()

The system enables UE4SS to masquerade as a legitimate Windows system DLL, causing the game to load UE4SS when it attempts to load the system dependency.

**Key Features:**
*   **PE Analysis**: Extracts ordinal and named exports from Windows DLLs using `imagehlp`. [UE4SS/proxy_generator/main.cpp:43-57]()
*   **Code Generation**: Produces C++ entry points, MASM assembly stubs, and Linker `.def` files. [UE4SS/proxy_generator/main.cpp:179-201]()
*   **Cross-Compilation Support**: Uses `.exports` text files as metadata when the host system cannot read Windows PE files. [UE4SS/proxy_generator/proxy/CMakeLists.txt:77-94]()
*   **Configurable Injection**: Supports custom proxy targets via the `UE4SS_PROXY_PATH` CMake variable. [UE4SS/proxy_generator/proxy/CMakeLists.txt:12-20]()

Sources: [UE4SS/CMakeLists.txt:7](), [UE4SS/proxy_generator/CMakeLists.txt:1-13](), [UE4SS/proxy_generator/proxy/CMakeLists.txt:1-53]()

## System Architecture and Data Flow

The following diagram bridges the build-system logic to the code entities responsible for generating the proxy.

```mermaid
graph TB
    subgraph "CMake Build Logic"
        C_Proxy["proxy (target)"]
        C_Gen["proxy_generator (target)"]
        C_Files["proxy_files (custom_target)"]
    end

    subgraph "Code Entity Space (proxy_generator.exe)"
        Main["_tmain (main.cpp)"]
        Dump["DumpExports (main.cpp)"]
        Read["ReadExportsFile (main.cpp)"]
        ExportFunc["ExportFunction (struct)"]
    end

    subgraph "Generated Artifacts"
        CPP["dllmain.cpp"]
        ASM["[proxy_name].asm"]
        DEF["[proxy_name].def"]
    end

    C_Gen -->|"Produces"| Main
    Main -->|"Uses"| ExportFunc
    Main -->|"Calls if DLL"| Dump
    Main -->|"Calls if .exports"| Read
    
    Dump -->|"Generates"| CPP
    Dump -->|"Generates"| ASM
    Dump -->|"Generates"| DEF
    
    Read -->|"Generates"| CPP
    Read -->|"Generates"| ASM
    Read -->|"Generates"| DEF

    C_Files -->|"Depends on"| CPP
    C_Files -->|"Depends on"| ASM
    C_Files -->|"Depends on"| DEF
    
    C_Proxy -->|"Links"| C_Files
    C_Proxy -->|"Compiles"| CPP
    C_Proxy -->|"Assembles"| ASM
```

**Diagram: Proxy Generation Build Structure**

Sources: [UE4SS/proxy_generator/main.cpp:32-41](), [UE4SS/proxy_generator/main.cpp:133-152](), [UE4SS/proxy_generator/proxy/CMakeLists.txt:45-49](), [UE4SS/proxy_generator/proxy/CMakeLists.txt:110-114]()

## The proxy_generator Implementation

The `proxy_generator` is a standalone utility built using the `Constructs` and `File` first-party libraries. [UE4SS/proxy_generator/CMakeLists.txt:7-8]()

### Export Analysis Logic
The tool supports two input modes:

1.  **DLL Analysis (`DumpExports`)**: Uses `ImageDirectoryEntryToData` and `ImageRvaToVa` from the Windows `imagehlp` library to iterate through the `IMAGE_EXPORT_DIRECTORY`. It captures the function name (if present), ordinal, and RVA. [UE4SS/proxy_generator/main.cpp:43-93]()
2.  **Export File Parsing (`ReadExportsFile`)**: Reads a text-based `.exports` file containing the original DLL path and a list of ordinals/names. This is used primarily for Linux-to-Windows cross-compilation. [UE4SS/proxy_generator/main.cpp:95-131]()

### Output Generation
The `_tmain` function orchestrates the creation of three specific files in the `CMAKE_CURRENT_BINARY_DIR`:

*   **Module Definition (`.def`)**: Maps the proxy's exported names to internal function identifiers (e.g., `FunctionName=f0 @ordinal`). [UE4SS/proxy_generator/main.cpp:179-187]()
*   **Assembly Stubs (`.asm`)**: Implements MASM procedures (`f0 proc ... f0 endp`) that perform a direct `jmp` to an address stored in the `mProcs` array. [UE4SS/proxy_generator/main.cpp:189-201]()
*   **Proxy Entry Point (`dllmain.cpp`)**: Contains the `DllMain` logic to load the original system DLL and the `UE4SS.dll` core. [UE4SS/proxy_generator/main.cpp:203-214]()

Sources: [UE4SS/proxy_generator/main.cpp:43-214]()

## Proxy Configuration and Priority

The CMake configuration determines which DLL to proxy and where to find its metadata.

```mermaid
flowchart TD
    Start["Proxy Configuration Start"]
    VarCheck{"UE4SS_PROXY_PATH defined?"}
    
    subgraph "Path Resolution Logic"
        UserPath["Use User Path"]
        CheckExp{"Check exports/dwmapi.exports"}
        Native{"Native Build?"}
        Sys32["Use C:/Windows/System32/dwmapi.dll"]
        Fail["FATAL_ERROR: Export file required"]
    end

    Start --> VarCheck
    VarCheck -- "Yes" --> UserPath
    VarCheck -- "No" --> CheckExp
    
    CheckExp -- "Exists" --> UserPath
    CheckExp -- "Missing" --> Native
    
    Native -- "Yes" --> Sys32
    Native -- "No" --> Fail
```

**Diagram: Proxy Path Resolution Priority**

### Configuration Variables
*   **`UE4SS_PROXY_PATH`**: Explicit path to a DLL or `.exports` file. If provided, the proxy name is derived from the filename stem. [UE4SS/proxy_generator/proxy/CMakeLists.txt:12-20]()
*   **`DEFAULT_PROXY_NAME`**: Defaults to `dwmapi`. [UE4SS/proxy_generator/proxy/CMakeLists.txt:23]()
*   **`USING_EXPORT_FILE`**: A boolean flag set if the input path ends in `.exports`, signaling the generator to use `ReadExportsFile`. [UE4SS/proxy_generator/proxy/CMakeLists.txt:55-61]()

Sources: [UE4SS/proxy_generator/proxy/CMakeLists.txt:12-44](), [UE4SS/proxy_generator/proxy/CMakeLists.txt:55-61]()

## Build-Time Generation Process

The generation is integrated into the CMake graph via `add_custom_command`.

### Native Generation
On Windows, the build system invokes `proxy_generator.exe` against the live system DLL (typically `C:\Windows\System32\dwmapi.dll`). This ensures the proxy exactly matches the version of the DLL on the developer's machine. [UE4SS/proxy_generator/proxy/CMakeLists.txt:97-107]()

### Cross-Compilation
When `CMAKE_CROSSCOMPILING` is true, the system attempts to find a fallback `.exports` file in the `exports/` directory. If missing, the build fails as the generator cannot analyze PE files on non-Windows hosts. [UE4SS/proxy_generator/proxy/CMakeLists.txt:77-94]()

```cmake
add_custom_command(
    OUTPUT
        "${CMAKE_CURRENT_BINARY_DIR}/dllmain.cpp"
        "${CMAKE_CURRENT_BINARY_DIR}/${PROXY_NAME}.asm"
        "${CMAKE_CURRENT_BINARY_DIR}/${PROXY_NAME}.def"
    COMMAND "$<TARGET_FILE:proxy_generator>" ${UE4SS_PROXY_PATH} ${CMAKE_CURRENT_BINARY_DIR}
    DEPENDS
        proxy_generator
        ${UE4SS_PROXY_PATH}
    COMMENT "Generating proxy files..."
)
```

Sources: [UE4SS/proxy_generator/proxy/CMakeLists.txt:66-108]()

## Proxy Library Target Configuration

The `proxy` target is a `SHARED` library that combines handwritten resource files with generated source code.

| Property | Implementation |
| :--- | :--- |
| **Target Name** | `proxy` [UE4SS/proxy_generator/proxy/CMakeLists.txt:3]() |
| **Output Name** | `${PROXY_NAME}` (e.g., `dwmapi.dll`) [UE4SS/proxy_generator/proxy/CMakeLists.txt:51]() |
| **Languages** | `CXX`, `ASM_MASM` [UE4SS/proxy_generator/proxy/CMakeLists.txt:5]() |
| **Dependencies** | `File` (first-party) [UE4SS/proxy_generator/proxy/CMakeLists.txt:52]() |
| **IDE Folder** | `Programs/proxy` [UE4SS/proxy_generator/proxy/CMakeLists.txt:117]() |

The use of `ASM_MASM` is critical for the jump stubs, as C++ does not provide a naked jump mechanism that preserves the stack frame and registers perfectly for arbitrary function signatures. [UE4SS/proxy_generator/main.cpp:190-200]()

Sources: [UE4SS/proxy_generator/proxy/CMakeLists.txt:1-53](), [UE4SS/proxy_generator/proxy/CMakeLists.txt:110-118]()

---

# Page: Cross-Compilation Support

# Cross-Compilation Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [UE4SS/xmake.lua](UE4SS/xmake.lua)
- [cmake/Findzydis.cmake](cmake/Findzydis.cmake)
- [cmake/modules/MacroPatch.cmake](cmake/modules/MacroPatch.cmake)
- [deps/first/patternsleuth_bind/Cargo.lock](deps/first/patternsleuth_bind/Cargo.lock)
- [deps/first/patternsleuth_bind/Cargo.toml](deps/first/patternsleuth_bind/Cargo.toml)
- [deps/first/patternsleuth_bind/xmake.lua](deps/first/patternsleuth_bind/xmake.lua)
- [deps/first/xmake.lua](deps/first/xmake.lua)
- [deps/third/fmt/CMakeLists.txt](deps/third/fmt/CMakeLists.txt)
- [deps/third/fmt/patch_fmt.cmake](deps/third/fmt/patch_fmt.cmake)
- [deps/third/glad/CMakeLists.txt](deps/third/glad/CMakeLists.txt)
- [tools/xmakescripts/modules/cargo/cargo_helpers.lua](tools/xmakescripts/modules/cargo/cargo_helpers.lua)
- [tools/xmakescripts/rules/rust_rules.lua](tools/xmakescripts/rules/rust_rules.lua)
- [xmake.lua](xmake.lua)

</details>



## Purpose and Scope

This document describes the UE4SS cross-compilation infrastructure, which enables building Windows binaries (`.dll` and `.exe` files) on Linux systems. UE4SS supports cross-compilation primarily using `xmake` or `CMake` with specialized toolchains such as `msvc-wine` or LLVM-based toolchains to target the `x86_64-pc-windows-msvc` architecture. This capability is critical for maintaining compatibility with Unreal Engine's Windows-centric runtime environment while allowing developers to use Linux-based CI/CD pipelines or development environments.

For general build system architecture, see [CMake Build System](8.1) or [XMake Build System](8.4). For compiler version requirements, see [Compiler Detection and Version Requirements](8.5).

Sources: [xmake.lua:62-67](), [README.md:63-75]()

---

## Cross-Compilation Architecture

The UE4SS build system is designed to be compiler-agnostic where possible, but it requires specific flags and tools when targeting Windows from Linux. The system leverages configuration options in `xmake.lua` to route toolchain behaviors.

### Toolchain and Tool Discovery

The build system is responsible for conditionally loading components depending on the selected cross-compilation mode. In `xmake`, this is controlled via the `ue4ssCross` option, which can be set to `msvc-wine` or `None` [xmake.lua:62-67](). When `ue4ssCross` is active, certain targets like `proxy_generator` and `UVTD` are conditionally skipped or built via alternate workflows [UE4SS/xmake.lua:1-3](), [xmake.lua:53-55]().

**Cross-Compilation Tool Discovery and Routing**
```mermaid
graph TB
    subgraph "Configuration Space"
        XMakeConfig["xmake.lua"] --> OptionCheck["ue4ssCross option (xmake.lua:62-67)"]
    end

    subgraph "Conditional Inclusion"
        OptionCheck -->|msvc-wine| SkipProxy["Skip proxy_generator (UE4SS/xmake.lua:1-3)"]
        OptionCheck -->|msvc-wine| AltPatternsleuth["Run manuallyBuildLocalPatternsleuth (deps/first/xmake.lua:24-27)"]
        OptionCheck -->|None| StandardBuild["Standard Native Windows Build"]
    end

    subgraph "Target Execution"
        SkipProxy --> TargetUE4SS["UE4SS Target (UE4SS/xmake.lua:54)"]
        AltPatternsleuth --> TargetBind["patternsleuth_bind Target (deps/first/xmake.lua:40)"]
    end
```
Sources: [xmake.lua:62-67](), [UE4SS/xmake.lua:1-3](), [deps/first/xmake.lua:24-27](), [xmake.lua:53-55]()

### Compiler Flag Compatibility

When cross-compiling for Windows, the system must use flags that are MSVC-compatible. In the CMake path, this is handled via compilation definitions that propagate flags to downstream projects [deps/third/fmt/CMakeLists.txt](). For xmake, rules like `ue4ss.base` and `cargo.build` handle the application of compilation targets and profile parameters [tools/xmakescripts/rules/rust_rules.lua:52-77]().

Sources: [xmake.lua:26-31](), [tools/xmakescripts/rules/rust_rules.lua:52-77]()

---

## Proxy DLL Cross-Compilation

The proxy DLL (`dwmapi.dll`) is a specialized component that requires generating assembly wrappers for exported functions. During cross-compilation, especially using the `msvc-wine` toolchain, certain generation steps are bypassed or modified because running native Windows PE generators directly under a pure cross-compiler environment without Wine isn't always feasible.

### Proxy Generation Logic

The logic in `UE4SS/xmake.lua` manages the configuration flow. If `ue4ssCross` is set to `msvc-wine`, the `proxy_generator` inclusion is explicitly omitted [UE4SS/xmake.lua:1-3]().

| Scenario | Logic Path | Result |
| :--- | :--- | :--- |
| **Native Windows** | Standard generation using `proxy_generator` | Direct generation from DLL/Export tables. |
| **Cross-Compiling (`msvc-wine`)** | Skip `proxy_generator` subproject in `UE4SS/xmake.lua` [UE4SS/xmake.lua:1-3]() | Uses pre-generated files or alternative paths. |

Sources: [UE4SS/xmake.lua:1-3]()

---

## Dependency Management and Rust Integration

Cross-compilation requires all dependencies to be compatible with the target architecture (`x86_64-pc-windows-msvc`). UE4SS manages Rust-based dependencies like `patternsleuth` differently when cross-compiling.

### Rust Integration (`patternsleuth_bind`)

The `patternsleuth_bind` dependency is a Rust-based component. During cross-compilation with `msvc-wine`, standard cargo auto-discovery is replaced by a manual task `manuallyBuildLocalPatternsleuth` defined in `deps/first/xmake.lua` [deps/first/xmake.lua:24-27]().

- **Target Architecture**: `x86_64-pc-windows-msvc` [deps/first/xmake.lua:26]()
- **Crate Type**: `staticlib` [deps/first/patternsleuth_bind/Cargo.toml:10]()
- **Link Libraries**: Explicit linking against `ws2_32`, `userenv`, `ntdll`, and `bcrypt` to support the Rust static library under cross-compilation [deps/first/patternsleuth_bind/xmake.lua:7](), [deps/first/xmake.lua:43-44]().

**Rust Cross-Compilation Dependency Flow**
```mermaid
graph LR
    subgraph "Build Rules Space"
        CargoBuildRule["cargo.build rule (rust_rules.lua:52)"]
        RustLinkRule["rust.link rule (rust_rules.lua:5)"]
    end

    subgraph "Target & Task Definitions"
        TaskBuild["manuallyBuildLocalPatternsleuth (deps/first/xmake.lua:24)"]
        TargetBind["patternsleuth_bind target (deps/first/xmake.lua:40)"]
    end

    subgraph "Output Artifacts"
        StaticLib["libpatternsleuth_bind.a / .lib"]
        NativeLibs["native-libs.txt"]
    end

    CargoBuildRule --> TaskBuild
    TaskBuild --> TargetBind
    RustLinkRule --> NativeLibs
    TargetBind --> StaticLib
```
Sources: [deps/first/xmake.lua:24-50](), [deps/first/patternsleuth_bind/Cargo.toml:1-10](), [tools/xmakescripts/rules/rust_rules.lua:5-48]()

Sources: [deps/first/xmake.lua:24-50](), [deps/first/patternsleuth_bind/Cargo.toml:1-10](), [tools/xmakescripts/rules/rust_rules.lua:5-77]()

---

## Build Configurations and Output

Cross-compilation supports the triplet build configuration system. Non-binary outputs and intermediate build artifacts are redirected to structured directories to avoid host-target pollution.

### Output Organization
The build system organizes outputs into specific directories:
- **XMake Intermediates**: All non-binary outputs are written to the `Intermediates` directory [xmake.lua:8]().
- **Installation Stage**: Custom `on_install()` blocks copy target files and symbol files into designated installation directories [UE4SS/xmake.lua:118-124]().

Sources: [xmake.lua:8](), [UE4SS/xmake.lua:118-124]()

---

# Page: XMake Build System

# XMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [UE4SS/proxy_generator/proxy/xmake.lua](UE4SS/proxy_generator/proxy/xmake.lua)
- [UE4SS/proxy_generator/xmake.lua](UE4SS/proxy_generator/xmake.lua)
- [UE4SS/xmake.lua](UE4SS/xmake.lua)
- [UVTD/xmake.lua](UVTD/xmake.lua)
- [deps/first/Profiler/xmake.lua](deps/first/Profiler/xmake.lua)
- [deps/first/patternsleuth_bind/Cargo.lock](deps/first/patternsleuth_bind/Cargo.lock)
- [deps/first/patternsleuth_bind/Cargo.toml](deps/first/patternsleuth_bind/Cargo.toml)
- [deps/first/patternsleuth_bind/xmake.lua](deps/first/patternsleuth_bind/xmake.lua)
- [deps/first/xmake.lua](deps/first/xmake.lua)
- [deps/third-repo/packages/i/iconfontcppheaders/xmake.lua](deps/third-repo/packages/i/iconfontcppheaders/xmake.lua)
- [deps/third-repo/packages/i/imguitextedit/xmake.lua](deps/third-repo/packages/i/imguitextedit/xmake.lua)
- [deps/third-repo/packages/p/polyhook_2/CMakeLists.txt](deps/third-repo/packages/p/polyhook_2/CMakeLists.txt)
- [deps/third-repo/packages/p/polyhook_2/xmake.lua](deps/third-repo/packages/p/polyhook_2/xmake.lua)
- [deps/third-repo/packages/r/raw_pdb/xmake.lua](deps/third-repo/packages/r/raw_pdb/xmake.lua)
- [deps/third-repo/packages/t/tracy/xmake.lua](deps/third-repo/packages/t/tracy/xmake.lua)
- [deps/third-repo/packages/z/zycore/xmake.lua](deps/third-repo/packages/z/zycore/xmake.lua)
- [deps/third-repo/packages/z/zydis/xmake.lua](deps/third-repo/packages/z/zydis/xmake.lua)
- [deps/third/xmake.lua](deps/third/xmake.lua)
- [deps/xmake.lua](deps/xmake.lua)
- [tools/xmakescripts/build_configs.lua](tools/xmakescripts/build_configs.lua)
- [tools/xmakescripts/modules/cargo/cargo_helpers.lua](tools/xmakescripts/modules/cargo/cargo_helpers.lua)
- [tools/xmakescripts/modules/mods/install.lua](tools/xmakescripts/modules/mods/install.lua)
- [tools/xmakescripts/rules/build_rules.lua](tools/xmakescripts/rules/build_rules.lua)
- [tools/xmakescripts/rules/rust_rules.lua](tools/xmakescripts/rules/rust_rules.lua)
- [xmake.lua](xmake.lua)

</details>



This page documents the technical implementation of the XMake build configuration, Rust integration, custom rules, and compilation mode generation.

## Overview

The XMake build system provides a dynamic, Lua-based configuration for UE4SS. It manages C++ compilation, integrates Rust via Cargo, and enforces environmental requirements. The system is designed to handle complex dependency chains and provides custom rules for Unreal Engine-style build configurations, allowing developers to target specific engine versions and build profiles seamlessly [xmake.lua:1-57](), [UE4SS/xmake.lua:54-124]().

Sources: [xmake.lua:1-57](), [UE4SS/xmake.lua:54-124]()

## System Architecture

The build system is organized into a root configuration that delegates to subdirectory targets and custom scripts. It uses a modular approach where rules and modules are separated from target definitions [xmake.lua:1-60]().

### Build Orchestration

```mermaid
graph TD
    Root["xmake.lua (Root)"]
    Rules["tools/xmakescripts/rules/"]
    Modules["tools/xmakescripts/modules/"]
    Targets["Target Configurations"]

    Root -->|includes| Rules
    Root -->|add_moduledirs| Modules
    Root -->|includes| Targets

    subgraph "Rules_and_Logic"
        BR["build_rules.lua<br/>(generate_compilation_modes)"]
        RR["rust_rules.lua<br/>(cargo.build)"]
    end

    subgraph "Core_Targets"
        U4["UE4SS/xmake.lua (target 'UE4SS')"]
        PS["deps/first/xmake.lua (target 'patternsleuth')"]
        PG["UE4SS/proxy_generator/xmake.lua (target 'proxy_generator')"]
    end

    Rules --> BR
    Rules --> RR

    Targets --> U4
    Targets --> PS
    Targets --> PG
```
Sources: [xmake.lua:1-20](), [UE4SS/xmake.lua:54-85](), [deps/first/xmake.lua:1-22]()

## Compilation Mode Generation

UE4SS uses a custom mode generation system to create Unreal Engine-compatible build configurations (e.g., `Game__Shipping__Win64`). These modes combine target types, configurations, and platforms into a single string identifier [tools/xmakescripts/rules/build_rules.lua:127-153]().

### Implementation
The function `generate_compilation_modes` in `tools/xmakescripts/rules/build_rules.lua` iterates through permutations of `TARGET_TYPES`, `CONFIG_TYPES`, and `PLATFORM_TYPES` to create XMake rules for each mode [tools/xmakescripts/rules/build_rules.lua:127-153]().

| Component | Example Values | Purpose |
| :--- | :--- | :--- |
| **Target** | `Game`, `CasePreserving`, `LessEqual421` | Defines UE-specific macros like `WITH_CASE_PRESERVING_NAME` [tools/xmakescripts/rules/build_rules.lua:7-25]() |
| **Config** | `Dev`, `Debug`, `Shipping`, `Test` | Controls optimization levels and `UE_BUILD_X` defines [tools/xmakescripts/rules/build_rules.lua:27-58]() |
| **Platform** | `Win64` | Sets platform-specific defines like `PLATFORM_WINDOWS` [tools/xmakescripts/rules/build_rules.lua:60-72]() |

### Mode Permutation Logic
The `generate_compilation_modes` function dynamically defines XMake rules using the `mode.` prefix [tools/xmakescripts/rules/build_rules.lua:135-136](). When a specific mode is selected via `xmake f -m <mode>`, the `on_config` block applies the corresponding options from the type tables [tools/xmakescripts/rules/build_rules.lua:138-145]().

```mermaid
graph LR
    subgraph "Mode_Definition_Space"
        T["TARGET_TYPES"] --> P["Permute"]
        C["CONFIG_TYPES"] --> P
        PL["PLATFORM_TYPES"] --> P
        P --> Rule["rule('mode.Target__Config__Platform')"]
    end

    subgraph "Execution_Space"
        Rule -->|is_mode| App["mode_builder.apply_mode_options()"]
        App --> Target["target:add('defines', ...)<br/>target:set('optimize', ...)"]
    end
```
Sources: [tools/xmakescripts/rules/build_rules.lua:127-153](), [tools/xmakescripts/rules/build_rules.lua:136-147]()

## Rust and Cargo Integration

The system integrates Rust code (specifically the `patternsleuth` library) into the C++ build pipeline. This is handled differently depending on whether the build is native or cross-compiled [deps/first/xmake.lua:1-50]().

### Cargo Integration Logic
The `patternsleuth` target is managed by the `cargo.build` rule, which executes `cargo` to produce a static library [deps/first/xmake.lua:32-35]().

| Feature | Implementation |
| :--- | :--- |
| **Cargo Build** | Uses `add_rules("cargo.build", ...)` to compile `patternsleuth/Cargo.toml` [deps/first/xmake.lua:34-35]() |
| **Cross-Compilation** | Uses a custom task `manuallyBuildLocalPatternsleuth` to run `cargo rustc` with an explicit MSVC target when `ue4ssCross` is `msvc-wine` [deps/first/xmake.lua:24-27](), [deps/first/xmake.lua:46-49]() |
| **Linking** | Links system libraries required by Rust such as `ws2_32`, `ntdll`, and `bcrypt` [deps/first/patternsleuth_bind/xmake.lua:7]() |

### Rust Build Data Flow

```mermaid
graph TD
    TOML["Cargo.toml"]
    RS["*.rs Source Files"]
    Task["task('manuallyBuildLocalPatternsleuth')"]
    Cargo["cargo rustc --target x86_64-pc-windows-msvc"]
    Lib["patternsleuth_bind.lib"]

    RS --> TOML
    TOML --> Task
    Task --> Cargo
    Cargo --> Lib
    Lib --> Final["UE4SS.dll"]
```
Sources: [deps/first/xmake.lua:24-50](), [deps/first/patternsleuth_bind/xmake.lua:1-7]()

## Proxy Generation Pipeline

The `proxy_generator` target creates a proxy DLL (typically `dwmapi.dll`) to facilitate injection into Unreal Engine games by mimicking a system library [UE4SS/proxy_generator/xmake.lua:6-41](), [UE4SS/proxy_generator/proxy/xmake.lua:5-32]().

### Generation Workflow
1. **Target Identification**: The `proxy_generator` searches for a matching `.exports` file in `exports/*.exports` based on the DLL name provided in `ue4ssProxyPath` [UE4SS/proxy_generator/xmake.lua:23-35]().
2. **Task Execution**: The `after_build` hook runs the `proxy_files` task, which executes the compiled `proxy_generator.exe` [UE4SS/proxy_generator/xmake.lua:18-41]().
3. **File Generation**: The generator produces `dllmain.cpp`, an assembly file (`.asm`), and a module definition file (`.def`) in the target's automatic generation directory [UE4SS/proxy_generator/xmake.lua:44-48]().
4. **Proxy Compilation**: The `proxy` target adds these generated files `after_load` to build the final proxy DLL [UE4SS/proxy_generator/proxy/xmake.lua:21-27]().

Sources: [UE4SS/proxy_generator/xmake.lua:1-50](), [UE4SS/proxy_generator/proxy/xmake.lua:1-32]()

## Main Target Configuration (`UE4SS`)

The primary `UE4SS` target is a shared library that orchestrates the core functionality [UE4SS/proxy_generator/proxy/xmake.lua:5](), [UE4SS/xmake.lua:54-55](). It is configured with specific preprocessor defines and dependencies [UE4SS/xmake.lua:59-84]().

### Versioning and Metadata
The `after_load` block in `UE4SS/xmake.lua` extracts version information and git metadata:
- **Version Cache**: Reads `generated_src/version.cache` and defines `UE4SS_LIB_VERSION_MAJOR`, etc. [UE4SS/xmake.lua:88-95]().
- **Git SHA**: Executes `git rev-parse --short HEAD` to define `UE4SS_LIB_BUILD_GITSHA` [UE4SS/xmake.lua:104-114]().
- **Configuration**: Defines `UE4SS_CONFIGURATION` based on the current build mode [UE4SS/xmake.lua:115]().

### Core Dependencies
The target depends on several internal modules and external packages:
- **Internal**: `Unreal`, `LuaMadeSimple`, `patternsleuth_bind`, `MProgram`, `IniParser` [UE4SS/xmake.lua:69-76]().
- **External**: `imgui`, `glaze`, `fmt`, `polyhook_2`, `glfw` [UE4SS/xmake.lua:5-11](), [UE4SS/xmake.lua:78-83]().

Sources: [UE4SS/xmake.lua:39-116]()

## Build Configuration Options

Users can customize the build via the XMake CLI using `xmake f --option=value`.

| Option | Default | Description |
| :--- | :--- | :--- |
| `ue4ssBetaIsStarted` | `true` | Indicates if beta releases have started for the current major version [UE4SS/xmake.lua:13-20](). |
| `ue4ssIsBeta` | `true` | Marks the current build as a beta release [UE4SS/xmake.lua:21-28](). |
| `versionCheck` | `true` | Whether to check MSVC and Rust versions during configuration [UE4SS/xmake.lua:29-36](). |
| `ue4ssCross` | `None` | Selects the cross-compilation toolchain (e.g., `msvc-wine`) [xmake.lua:62-68](). |
| `ue4ssInput` | `true` | Enables the input system and defines `HAS_INPUT` [xmake.lua:69-75](). |
| `ue4ssProxyPath` | `C:\Windows\System32\dwmapi.dll` | Path to the DLL used as a base for proxy generation [UE4SS/proxy_generator/proxy/xmake.lua:1-3](). |

Sources: [xmake.lua:62-75](), [UE4SS/xmake.lua:13-36](), [UE4SS/proxy_generator/proxy/xmake.lua:1-3]()

---

# Page: Compiler Detection and Version Requirements

# Compiler Detection and Version Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/modules/ArchitectureDetection.cmake](cmake/modules/ArchitectureDetection.cmake)
- [cmake/modules/CompilerDetection.cmake](cmake/modules/CompilerDetection.cmake)
- [cmake/modules/CompilerOptions/CMakeLists.txt](cmake/modules/CompilerOptions/CMakeLists.txt)
- [cmake/modules/CompilerOptions/clang.cmake](cmake/modules/CompilerOptions/clang.cmake)
- [cmake/modules/CompilerOptions/gnu.cmake](cmake/modules/CompilerOptions/gnu.cmake)
- [cmake/modules/CompilerOptions/msvc-compatible.cmake](cmake/modules/CompilerOptions/msvc-compatible.cmake)
- [cmake/modules/FindLLVMTools.cmake](cmake/modules/FindLLVMTools.cmake)
- [cmake/modules/IDEOrganization.cmake](cmake/modules/IDEOrganization.cmake)
- [cmake/modules/Utilities.cmake](cmake/modules/Utilities.cmake)
- [cmake/modules/VersionChecks.cmake](cmake/modules/VersionChecks.cmake)
- [tools/xmakescripts/rules/version_rules.lua](tools/xmakescripts/rules/version_rules.lua)

</details>



## Purpose and Scope

This page documents UE4SS's compiler and toolchain version detection system, which ensures that the build environment meets minimum requirements for C++23 support and Rust compilation. The system performs validation during CMake or xmake configuration and provides mechanisms to bypass checks when necessary.

For information about the overall build system architecture, see [8. Build System](). For build toolchain options including cross-compilation, see [8.3. Cross-Compilation Support]().

Sources: [README.md:67-72](), [cmake/modules/VersionChecks.cmake:5-6](), [tools/xmakescripts/rules/version_rules.lua:1-2]()

## Minimum Version Requirements

UE4SS requires modern compiler toolchains to support C++23 language features and Rust-based components like `patternsleuth_bind`. The following table lists the minimum required versions:

| Component | Minimum Version | Corresponds To | Rationale |
|-----------|----------------|----------------|-----------|
| MSVC Toolset | 14.43.0 | MSVC version 1943 | C++23 standard library support |
| Visual Studio | 17.13 | VS2022 17.13 | Includes required MSVC toolset |
| Rust | 1.73.0 | rustc 1.73.0 | Required for `patternsleuth_bind` compilation |

The version constants are defined in:
- CMake: [cmake/modules/VersionChecks.cmake:5-6]()
- xmake: [tools/xmakescripts/rules/version_rules.lua:1-2]()

Sources: [README.md:67-72](), [cmake/modules/VersionChecks.cmake:5-6](), [tools/xmakescripts/rules/version_rules.lua:1-2]()

## Version Checking Architecture

The system bridges natural language requirements to code entities through specific check functions and rules across both CMake and xmake subsystems.

### Diagram: Version Checking Control Flow (Natural Language to Code Entity Space)
```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Concepts"]
        NL_MSVC[""MSVC Toolset >= 14.43""]
        NL_Rust[""Rustc >= 1.73.0""]
        NL_Bypass[""Bypass Check Enabled""]
    end

    subgraph CodeSpace["Code Entities and Modules"]
        CMakeMod[""cmake/modules/VersionChecks.cmake""]
        XMakeRule[""tools/xmakescripts/rules/version_rules.lua""]
        PerformChecks[""perform_version_checks()""]
        CheckMSVC[""check_msvc_version()""]
        CheckRust[""check_rust_version()""]
        RuleMSVC[""check.msvc.ver""]
        RuleRust[""check.rust.ver""]
        VarCheck[""UE4SS_VERSION_CHECK / versionCheck""]
    end

    NL_MSVC --> CheckMSVC
    NL_Rust --> CheckRust
    NL_Bypass --> VarCheck

    CMakeMod --> PerformChecks
    PerformChecks --> VarCheck
    VarCheck --> CheckMSVC
    VarCheck --> CheckRust

    XMakeRule --> RuleMSVC
    XMakeRule --> RuleRust
    RuleMSVC --> VarCheck
    RuleRust --> VarCheck
```
Sources: [cmake/modules/VersionChecks.cmake:141-154](), [tools/xmakescripts/rules/version_rules.lua:26-86]()

## CMake Version Checking and Compiler Detection

### VersionChecks Module

The `VersionChecks.cmake` module implements version validation for CMake builds. It is included in the root `CMakeLists.txt` and executed via `perform_version_checks()` during configuration [cmake/modules/VersionChecks.cmake:141-154]().

**Key Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `perform_version_checks()` | Entry point that orchestrates all checks | [cmake/modules/VersionChecks.cmake:141-154]() |
| `check_msvc_version()` | Validates MSVC compiler version | [cmake/modules/VersionChecks.cmake:23-69]() |
| `check_rust_version()` | Validates rustc version | [cmake/modules/VersionChecks.cmake:82-128]() |

Sources: [cmake/modules/VersionChecks.cmake:23-154]()

### MSVC Version Detection

The MSVC check uses CMake's built-in `MSVC_VERSION` variable. The check at [cmake/modules/VersionChecks.cmake:40-46]() compares `MSVC_VERSION` directly against `UE4SS_MINIMUM_MSVC_VERSION` (1943). 

**Special Handling for clang-cl:**
When using `clang-cl`, the check is skipped because `CMAKE_CXX_COMPILER_ID` is "Clang" and `CMAKE_CXX_COMPILER_FRONTEND_VARIANT` is "MSVC". This is implemented at [cmake/modules/VersionChecks.cmake:32-36]().

Sources: [cmake/modules/VersionChecks.cmake:29-68]()

### Rust Version Detection

The Rust check performs the following steps at [cmake/modules/VersionChecks.cmake:89-128]():
1. **Find rustc**: Uses `find_program(RUSTC_EXECUTABLE rustc)` [cmake/modules/VersionChecks.cmake:89]().
2. **Execute rustc**: Runs `${RUSTC_EXECUTABLE} --version` [cmake/modules/VersionChecks.cmake:97]().
3. **Parse version**: Extracts semantic version from output string using `MATCHES "rustc ([0-9]+\\.[0-9]+\\.[0-9]+)"` [cmake/modules/VersionChecks.cmake:105]().
4. **Compare**: Uses `VERSION_LESS` comparison against `UE4SS_MINIMUM_RUST_VERSION` [cmake/modules/VersionChecks.cmake:109]().

Sources: [cmake/modules/VersionChecks.cmake:82-128]()

### Additional Compiler and Tool Utilities

The build system includes auxiliary modules for compiler detection and feature testing:
- `detect_and_print_compiler()` in [cmake/modules/CompilerDetection.cmake:15-52]() logs compiler type (`msvc`, `clang-cl`, `clang`, `gcc`) and version details.
- `find_llvm_tool()` in [cmake/modules/FindLLVMTools.cmake:41-79]() resolves LLVM components with version suffixes.
- `detect_and_configure_feature()` in [cmake/modules/ArchitectureDetection.cmake:31-60]() handles CPU instruction set flags (e.g., SSE2, AVX2).

Sources: [cmake/modules/CompilerDetection.cmake:15-52](), [cmake/modules/FindLLVMTools.cmake:41-79](), [cmake/modules/ArchitectureDetection.cmake:31-60]()

### Bypassing CMake Version Checks

Version checks can be disabled by setting the CMake cache variable:
```bash
cmake -B build -DUE4SS_VERSION_CHECK=OFF
```
This causes `perform_version_checks()` to return early at [cmake/modules/VersionChecks.cmake:142-153]().

Sources: [cmake/modules/VersionChecks.cmake:142-153]()

## xmake Version Checking

### Version Rules Module

The xmake build system implements version checking through custom rules in `tools/xmakescripts/rules/version_rules.lua`. The main rule `ue4ss.check.minimum.version` depends on two sub-rules: `check.msvc.ver` and `check.rust.ver` [tools/xmakescripts/rules/version_rules.lua:26-27]().

Sources: [tools/xmakescripts/rules/version_rules.lua:1-28]()

### xmake MSVC Check

The `check.msvc.ver` rule executes during target configuration via `on_config()` at [tools/xmakescripts/rules/version_rules.lua:30-59]():
1. **Get toolchain**: Retrieves the MSVC toolchain from `target:toolchain("msvc")` [tools/xmakescripts/rules/version_rules.lua:32]().
2. **Extract version**: Reads `VCToolsVersion` from the `vcvars` table [tools/xmakescripts/rules/version_rules.lua:34]().
3. **Parse version**: Splits the version string into numeric components via `parse_version` [tools/xmakescripts/rules/version_rules.lua:17-24]().
4. **Compare**: Uses a custom `compare_versions()` function [tools/xmakescripts/rules/version_rules.lua:4-15]().

Sources: [tools/xmakescripts/rules/version_rules.lua:30-59]()

### xmake Rust Check

The `check.rust.ver` rule at [tools/xmakescripts/rules/version_rules.lua:61-86]() follows a similar pattern:
1. **Find rustc**: Uses `find_tool("rustc")` [tools/xmakescripts/rules/version_rules.lua:64]().
2. **Execute**: Runs `os.iorunv(rustc.program, {"--version"})` [tools/xmakescripts/rules/version_rules.lua:69]().
3. **Parse**: Extracts version with pattern matching `version:match("rustc (%d+.%d+.%d+)")` [tools/xmakescripts/rules/version_rules.lua:70]().
4. **Compare**: Compares against `MINIMUM_RUST_VERSION` [tools/xmakescripts/rules/version_rules.lua:79]().

Sources: [tools/xmakescripts/rules/version_rules.lua:61-86]()

### Bypassing xmake Version Checks

Version checking can be disabled in xmake through the `versionCheck` option:
```bash
xmake f --versionCheck=false
xmake build
```
This logic is handled by checking `get_config("versionCheck")` within the configuration phase of the rules [tools/xmakescripts/rules/version_rules.lua:38-42]().

Sources: [tools/xmakescripts/rules/version_rules.lua:38-42]()

## MSVC Version Number Mapping

The system handles multiple identifiers for the same toolchain between MSVC internals and build system variables.

### Diagram: MSVC Version Mapping (Natural Language to Code Entity Space)
```mermaid
graph LR
    subgraph NaturalLanguage["User Concepts"]
        VSConcept[""Visual Studio 17.13""]
        ToolsetConcept[""MSVC Toolset 14.43""]
    end

    subgraph CodeSpace["Code Entities"]
        MSVCMacro[""MSVC_VERSION (1943)""]
        VCVARSProp[""VCToolsVersion (14.43)""]
        MinConst[""UE4SS_MINIMUM_MSVC_VERSION""]
    end

    VSConcept --> ToolsetConcept
    ToolsetConcept --> VCVARSProp
    ToolsetConcept --> MSVCMacro
    MSVCMacro --- MinConst
```
Sources: [cmake/modules/VersionChecks.cmake:38-66](), [tools/xmakescripts/rules/version_rules.lua:34-51]()

**Conversion Formula:**
For `MSVC_VERSION` 1943:
- Major version: `19` (first two digits)
- Minor version: `43` (last two digits)
- Toolset version: `14.43` (derived as `14` + minor)

The conversion logic for display in CMake uses `math(EXPR ... "% 100")` to extract the minor version [cmake/modules/VersionChecks.cmake:42-44]().

Sources: [cmake/modules/VersionChecks.cmake:38-66](), [tools/xmakescripts/rules/version_rules.lua:34-51]()

## Troubleshooting Version Check Failures

### Common Error Messages

**MSVC too old (CMake):**
```
FATAL_ERROR: MSVC version 1939 (toolset 14.39) is too low. 
Minimum required: 1943 (toolset 14.43)
```
**Solution:** Update Visual Studio to version 17.13 or later, or set `-DUE4SS_VERSION_CHECK=OFF` [cmake/modules/VersionChecks.cmake:44-45]().

**Rust not found (xmake):**
```
raise("rustc not found! Please install Rust from https://www.rust-lang.org/tools/install")
```
**Solution:** Install the Rust toolchain and ensure `rustc` is in your PATH [tools/xmakescripts/rules/version_rules.lua:65-67]().

**Rust too old (xmake):**
```
raise("your Rust version is too low, please update to this version or higher: (1.73.0)")
```
**Solution:** Run `rustup update` or set `--versionCheck=false` [tools/xmakescripts/rules/version_rules.lua:79-81]().

Sources: [cmake/modules/VersionChecks.cmake:40-127](), [tools/xmakescripts/rules/version_rules.lua:46-84]()

---

# Page: CI/CD and Release Pipeline

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-ci.yml](.github/workflows/cmake-ci.yml)
- [.github/workflows/cmake-experimental.yml](.github/workflows/cmake-experimental.yml)
- [.github/workflows/cmake-release.yml](.github/workflows/cmake-release.yml)
- [.github/workflows/cmake_build_ue4ss.yml](.github/workflows/cmake_build_ue4ss.yml)
- [.github/workflows/experimental.yml.disabled](.github/workflows/experimental.yml.disabled)
- [.github/workflows/msvc_build_ue4ss.yml.disabled](.github/workflows/msvc_build_ue4ss.yml.disabled)
- [.github/workflows/release.yml.disabled](.github/workflows/release.yml.disabled)
- [.github/workflows/ue4ss-ci.yml.disabled](.github/workflows/ue4ss-ci.yml.disabled)

</details>



## Purpose and Scope

This document provides an overview of the automated build, testing, release, and documentation deployment pipeline for UE4SS. The CI/CD infrastructure is implemented using GitHub Actions workflows and supporting Python scripts, ensuring consistent validation of pull requests, automated experimental builds from the `main` branch, production versioned releases, and documentation publishing.

For details on the shared build infrastructure and submodule workflows, see [Build Workflow Architecture](#9.1). For pull request validation, see [CI Validation Pipeline](#9.2). For experimental and stable release processes, see [Experimental and Stable Releases](#9.3). For documentation publishing, see [Documentation Deployment](#9.4).

Sources: [.github/workflows/cmake_build_ue4ss.yml:1-45](), [.github/workflows/cmake-ci.yml:1-30]()

---

## Workflow File Structure

The pipeline consists of several specialized workflows located in `.github/workflows/`:

| Workflow File | Trigger | Purpose |
|---------------|---------|---------|
| `cmake_build_ue4ss.yml` | Reusable call (`workflow_call`) | Shared build logic for CMake compilation, dependencies, and artifacts [.github/workflows/cmake_build_ue4ss.yml:1-45](). |
| `cmake-ci.yml` | `pull_request`, `workflow_dispatch` | Matrix validation builds across target modes and compilers [.github/workflows/cmake-ci.yml:1-30](). |
| `cmake-experimental.yml` | Push to `main`, `workflow_dispatch` | Change detection and experimental release publishing [.github/workflows/cmake-experimental.yml:1-25](). |
| `cmake-release.yml` | `workflow_dispatch` | Stable versioned releases, tagging, and packaging [.github/workflows/cmake-release.yml:1-15](). |
| `pushdocs.yml` | Push to `main`, `workflow_dispatch` | mdBook documentation building and GitHub Pages deployment [.github/workflows/pushdocs.yml:1-15](). |

Sources: [.github/workflows/cmake_build_ue4ss.yml:1-45](), [.github/workflows/cmake-ci.yml:1-30](), [.github/workflows/cmake-experimental.yml:1-25](), [.github/workflows/cmake-release.yml:1-15]()

---

## Pipeline Architecture Overview

The UE4SS CI/CD system centers around a reusable workflow (`cmake_build_ue4ss.yml`) that standardizes CMake configuration, dependency caching, and compilation across multiple triggers.

Pipeline Orchestration Workflow

```mermaid
graph TB
    subgraph "Trigger_Events"
        PREvent["on: pull_request"]
        PushEvent["on: push (main)"]
        DispatchEvent["on: workflow_dispatch"]
    end
    
    subgraph "cmake-ci.yml"
        GenMatrix["Job: calculate-matrix<br/>ProjectConfig.cmake"]
        BuildJob["Job: build"]
        ClangJob["Job: build-clang"]
    end
    
    subgraph "cmake-experimental.yml"
        DetectChanges["Job: check-changes"]
        ExpBuild["Job: build"]
    end
    
    subgraph "cmake-release.yml"
        PrepareRelease["Job: prepare-release<br/>release.py"]
        RelBuild["Job: build"]
    end
    
    subgraph "cmake_build_ue4ss.yml"
        BuildWorkflow["Reusable Workflow<br/>Inputs: build-mode, commit-sha"]
        CMakeConfig["cmake -S . -B build_dir"]
        NinjaBuild["ninja build targets"]
    end
    
    PREvent --> GenMatrix
    PushEvent --> DetectChanges
    DispatchEvent --> PrepareRelease
    
    GenMatrix --> BuildJob
    GenMatrix --> ClangJob
    DetectChanges --> ExpBuild
    PrepareRelease --> RelBuild
    
    BuildJob --> BuildWorkflow
    ClangJob --> BuildWorkflow
    ExpBuild --> BuildWorkflow
    RelBuild --> BuildWorkflow
    
    BuildWorkflow --> CMakeConfig
    CMakeConfig --> NinjaBuild
```

Sources: [.github/workflows/cmake_build_ue4ss.yml:1-49](), [.github/workflows/cmake-ci.yml:1-130](), [.github/workflows/cmake-experimental.yml:1-244](), [.github/workflows/cmake-release.yml:1-115]()

---

## Build Workflow Architecture
For details, see [Build Workflow Architecture](#9.1).

The reusable workflow `cmake_build_ue4ss.yml` provides the foundation for all compilation jobs in UE4SS. It encapsulates dependency caching (`actions/cache@v4`), compiler initialization (MSVC or Clang-CL), and build execution via CMake and Ninja.

Sources: [.github/workflows/cmake_build_ue4ss.yml:62-135]()

---

## CI Validation Pipeline
For details, see [CI Validation Pipeline](#9.2).

The `cmake-ci.yml` workflow dynamically builds matrix configurations derived from `cmake/modules/ProjectConfig.cmake` to ensure PRs do not break compilation across supported Unreal Engine targets and configurations.

Sources: [.github/workflows/cmake-ci.yml:45-71]()

---

## Experimental and Stable Releases
For details, see [Experimental and Stable Releases](#9.3).

UE4SS manages releases through two distinct workflows:
1. **Experimental Releases (`cmake-experimental.yml`)**: Automatically builds and pushes development versions on pushes to `main`, utilizing change detection (`git diff`) to reuse prior builds when only assets change [.github/workflows/cmake-experimental.yml:29-93]().
2. **Stable Releases (`cmake-release.yml`)**: Manual production releases coordinated via `tools/buildscripts/release.py` to bump versions, tag commits, package assets, and publish GitHub releases [.github/workflows/cmake-release.yml:36-96]().

Sources: [.github/workflows/cmake-experimental.yml:29-93](), [.github/workflows/cmake-release.yml:36-96]()

---

## Documentation Deployment
For details, see [Documentation Deployment](#9.4).

Documentation deployment is handled by `.github/workflows/pushdocs.yml`, which compiles the mdBook documentation structure and exports multi-versioned guides to GitHub Pages using Python helper scripts in `docs-export/` and `docs-repo-template/`.

Sources: [.github/workflows/pushdocs.yml:1-37](), [docs-export/export.py:63-80]()

---

# Page: Build Workflow Architecture

# Build Workflow Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/docs_report.md](.github/ISSUE_TEMPLATE/docs_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/UpdateUESubmodule.yml](.github/workflows/UpdateUESubmodule.yml)
- [.github/workflows/cmake-ci.yml](.github/workflows/cmake-ci.yml)
- [.github/workflows/cmake-experimental.yml](.github/workflows/cmake-experimental.yml)
- [.github/workflows/cmake-release.yml](.github/workflows/cmake-release.yml)
- [.github/workflows/cmake_build_ue4ss.yml](.github/workflows/cmake_build_ue4ss.yml)
- [.github/workflows/experimental.yml.disabled](.github/workflows/experimental.yml.disabled)
- [.github/workflows/msvc_build_ue4ss.yml.disabled](.github/workflows/msvc_build_ue4ss.yml.disabled)
- [.github/workflows/release.yml.disabled](.github/workflows/release.yml.disabled)
- [.github/workflows/ue4ss-ci.yml.disabled](.github/workflows/ue4ss-ci.yml.disabled)

</details>



## Purpose and Scope

This document describes the common build infrastructure, reusable components, and maintenance workflows shared across all GitHub Actions CI/CD pipelines in the UE4SS project. It covers the workflow composition structure, reusable build steps (`cmake_build_ue4ss.yml`), platform matrix configuration, dependency management, caching, the Unreal Engine submodule update workflow (`UpdateUESubmodule.yml`), and standard issue/PR templates [.github/workflows/cmake_build_ue4ss.yml:2-45](), [.github/workflows/UpdateUESubmodule.yml:1-11](), [.github/ISSUE_TEMPLATE/bug_report.md:1-6]().

For related CI/CD workflows, see:
- [CI Validation Pipeline](9.2) for pull request validation
- [Experimental Release Management](9.3) for development builds
- [Stable Release Process](9.4) for versioned releases
- [Documentation Deployment](9.5) for documentation builds

Sources: [.github/workflows/cmake_build_ue4ss.yml:2-45](), [.github/workflows/UpdateUESubmodule.yml:1-11](), [.github/ISSUE_TEMPLATE/bug_report.md:1-6]()

## Workflow Composition and Reusability

The architecture relies on **Reusable Workflows** to ensure consistency across different triggers (pull requests, pushes, and manual releases). The core build logic is encapsulated in `cmake_build_ue4ss.yml` [.github/workflows/cmake_build_ue4ss.yml:2-8]().

### Core Workflow Entities

The following diagram maps high-level CI orchestration to specific GitHub Action workflow files and build targets in the codebase.

Title: Workflow Interaction and Target Mapping
```mermaid
graph TD
    subgraph "CallerWorkflows[Caller Workflows (Trigger Layer)]"
        CI[".github/workflows/cmake-ci.yml"]
        Exp[".github/workflows/cmake-experimental.yml"]
        Rel[".github/workflows/cmake-release.yml"]
    end

    subgraph "CoreWorkflow[Reusable Core (Implementation Layer)]"
        Core[".github/workflows/cmake_build_ue4ss.yml"]
    end

    subgraph "BuildTargets[Build Targets (Code Entity Space)]"
        UE4SS["UE4SS.dll"]
        Proxy["dwmapi.dll / Proxy DLLs"]
        CppMods["cppmods/ (C++ Mods)"]
        UVTD["UnrealVTableDumper (UVTD)"]
    end

    CI -- "calls with matrix.mode" --> Core
    Exp -- "calls for Shipping" --> Core
    Rel -- "calls for Shipping" --> Core

    Core -- "inputs: build-ue4ss: true" --> UE4SS
    Core -- "inputs: build-ue4ss: true" --> Proxy
    Core -- "inputs: build-cppmods: true" --> CppMods
    Core -- "inputs: build-uvtd: true" --> UVTD
```

**Workflow Call Mechanism**: The reusable workflow accepts inputs such as `build-mode` (e.g., `Game__Shipping__Win64`), `use-clang`, and boolean feature flags like `build-ue4ss`, `build-cppmods`, and `build-uvtd` [.github/workflows/cmake_build_ue4ss.yml:9-45]().

Sources: [.github/workflows/cmake_build_ue4ss.yml:1-45](), [.github/workflows/cmake-ci.yml:91-106](), [.github/workflows/cmake-experimental.yml:95-107]()

## Build Matrix and Configuration

The build system dynamically computes required configurations to ensure comprehensive test and release coverage.

### Dynamic Matrix Calculation
In the CI pipeline, the `calculate-matrix` job parses `cmake/modules/ProjectConfig.cmake` to extract target and platform definitions [.github/workflows/cmake-ci.yml:33-72](). This ensures that updating build targets in CMake automatically cascades into the CI pipeline.

| Dimension | Values (Examples) | Code Reference |
|-----------|-------------------|----------------|
| **Target Type** | `Game`, `Client` | `UE4SS_TARGET_TYPES` [.github/workflows/cmake-ci.yml:51]() |
| **Configuration** | `Shipping`, `Debug`, `Release` | `UE4SS_CONFIGURATION_TYPES` [.github/workflows/cmake-ci.yml:52]() |
| **Platform** | `Win64` | `UE4SS_PLATFORM_TYPES` [.github/workflows/cmake-ci.yml:53]() |

### Toolchain Support
The architecture supports two primary Windows toolchains:
1.  **MSVC**: Default build toolchain using `ilammy/msvc-dev-cmd@v1` with `vsversion: "18"` (Visual Studio 2022) [.github/workflows/cmake_build_ue4ss.yml:111-116]().
2.  **Clang-CL**: Used to verify cross-compiler compatibility via LLVM toolchains in `GITHUB_PATH` [.github/workflows/cmake_build_ue4ss.yml:118-135]().

Sources: [.github/workflows/cmake-ci.yml:45-89](), [.github/workflows/cmake_build_ue4ss.yml:111-135]()

## Dependency Management and Caching

To optimize build times, the architecture employs a multi-layered caching strategy targeting CMake dependencies and compiler output directories.

### Caching Logic and Code Entities

The diagram below illustrates how filesystem paths map to cache keys derived from project files and submodule statuses.

Title: Dependency Caching Data Flow
```mermaid
graph TB
    subgraph "KeyGeneration[Key Generation (Natural Language -> Code)]"
        Config["cmake/modules/*.cmake"]
        Submodules["git submodule status"]
        
        Config -- "Get-FileHash" --> CMakeHash["cmake-deps- hash"]
        Submodules -- "Get-FileHash" --> SubHash["submodule_status.txt hash"]
    end

    subgraph "CachedEntities[Cached Entities (Code Entity Space)]"
        PkgCache["~/.cmake/packages"]
        VcpkgArch["~/AppData/Local/vcpkg/archives"]
        DepsDir["build_cmake_shared_deps/_deps"]
        EP["build_cmake_shared_deps/ep_downloads"]
    end

    CMakeHash --> CombinedKey["cmake-deps-{OS}-{CombinedHash}"]
    SubHash --> CombinedKey
    
    CombinedKey -- "actions/cache@v4" --> PkgCache
    CombinedKey -- "actions/cache@v4" --> VcpkgArch
    CombinedKey -- "actions/cache@v4" --> DepsDir
    CombinedKey -- "actions/cache@v4" --> EP
```

**Implementation Details**:
- **Dependency Cache**: Caches third-party dependencies fetched via CMake `FetchContent` or `vcpkg`. The cache key relies on combined hashes of `.cmake` configuration files and submodule pointer states [.github/workflows/cmake_build_ue4ss.yml:62-109]().
- **Build Directory Cache**: Caches compiler-specific object files. This is disabled for production releases (`enable-caching: false`) to guarantee pristine builds [.github/workflows/cmake_build_ue4ss.yml:157-169](), [.github/workflows/cmake-release.yml:50]().
- **Rust Integration**: The `PatternSleuth` dependency handles pattern scanning via compiled Rust libraries within the `_deps` directory [.github/workflows/cmake_build_ue4ss.yml:104]().

Sources: [.github/workflows/cmake_build_ue4ss.yml:62-109](), [.github/workflows/cmake_build_ue4ss.yml:157-169](), [.github/workflows/cmake-release.yml:50]()

## Unreal Engine Submodule Update Workflow

The repository manages Unreal Engine bindings and headers under `deps/first/Unreal` as a Git submodule. The automated maintenance workflow `.github/workflows/UpdateUESubmodule.yml` handles updating this submodule to the upstream `main` branch [.github/workflows/UpdateUESubmodule.yml:1-70]().

### Submodule Pipeline Steps
1. **Authentication**: Sets up an SSH key via `shimataro/ssh-key-action@v2` using secrets configured for `UEPseudo` [.github/workflows/UpdateUESubmodule.yml:12-16]().
2. **Checkout & Initialization**: Checks out the repository and initializes submodules recursively [.github/workflows/UpdateUESubmodule.yml:18-23]().
3. **Commit Comparison**: Fetches upstream `main` in `deps/first/Unreal`, parses the remote repository URL (supporting both HTTPS and SSH formats), and generates a Markdown changelog listing commits with direct PR links [.github/workflows/UpdateUESubmodule.yml:25-53]().
4. **Submodule Update**: Checks out and pulls the latest `main` branch inside the submodule directory [.github/workflows/UpdateUESubmodule.yml:55-60]().
5. **Pull Request Generation**: Uses `peter-evans/create-pull-request@v5` to open a pull request targeting `main` with the title `Update UE Submodule` and populated commit summaries [.github/workflows/UpdateUESubmodule.yml:61-70]().

Sources: [.github/workflows/UpdateUESubmodule.yml:1-70]()

## Issue and Pull Request Templates

To maintain consistency and gather necessary diagnostic info for build failures and runtime bugs, UE4SS provides structured templates under `.github/ISSUE_TEMPLATE/` and `.github/pull_request_template.md`.

### Template Types and Fields
- **Bug Report (`bug_report.md`)**: Prompts users for branch/release tags, game and engine versions, steps to reproduce, mod directory archives, desktop OS, and log/dump file attachments [.github/ISSUE_TEMPLATE/bug_report.md:1-45]().
- **Feature Request (`feature_request.md`)**: Gathers problem descriptions, proposed solutions, and alternative approaches [.github/ISSUE_TEMPLATE/feature_request.md:1-22]().
- **Documentation Report (`docs_report.md`)**: Collects documentation errors, target page URLs, and context [.github/ISSUE_TEMPLATE/docs_report.md:1-24]().
- **Pull Request Template (`pull_request_template.md`)**: Requires summary of changes, linked issue references, classification checkboxes (bug fix, feature, breaking change, docs update), testing procedures, and a merge checklist [.github/pull_request_template.md:1-34]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-45](), [.github/ISSUE_TEMPLATE/feature_request.md:1-22](), [.github/ISSUE_TEMPLATE/docs_report.md:1-24](), [.github/pull_request_template.md:1-34]()

## Artifact Production and Packaging

Workflows package binaries and generate artifacts depending on the invocation context.

### Experimental Release Logic
The `cmake-experimental.yml` workflow optimizes build overhead using a `check-changes` job [.github/workflows/cmake-experimental.yml:29-92]().
- **Asset-Only Changes**: If no code changes are detected under `UE4SS/`, `deps/`, or `cppmods/`, building is skipped, and binaries are downloaded from the latest experimental GitHub release [.github/workflows/cmake-experimental.yml:87-92](), [.github/workflows/cmake-experimental.yml:125-131]().
- **Code Changes**: If code modifications are present, a full build runs via the reusable workflow [.github/workflows/cmake-experimental.yml:76-80]().

### Packaging Pipeline
Final packaging is orchestrated via `tools/buildscripts/release.py`.
1.  **Verification**: Ensures `UE4SS.dll` and `dwmapi.dll` exist in build output directories [.github/workflows/cmake-release.yml:79-92]().
2.  **Packaging**: Aggregates DLLs, built-in mods, and configuration files into distribution archives (`UE4SS_v*.zip`, `zDEV-UE4SS_v*.zip`, etc.) [.github/workflows/cmake-release.yml:94-96](), [.github/workflows/cmake-release.yml:111-114]().
3.  **Deployment**: Publishes releases using `softprops/action-gh-release` [.github/workflows/cmake-release.yml:105-115]().

Sources: [.github/workflows/cmake-experimental.yml:41-92](), [.github/workflows/cmake-experimental.yml:117-158](), [.github/workflows/cmake-release.yml:85-115]()

## Build System Integration (Legacy vs. Current)

While the project standardizes on CMake for current CI/CD pipelines, legacy configurations for `xmake` remain preserved in disabled workflow files.

| Feature | CMake Implementation | XMake Implementation (Disabled) |
|-----------|----------------------|--------------------------------|
| **Command** | `cmake --build <dir>` | `xmake build` [.github/workflows/msvc_build_ue4ss.yml.disabled:103]() |
| **Matrix** | Calculated via `ProjectConfig.cmake` | Calculated via `xmake ci --dump=modes` [.github/workflows/ue4ss-ci.yml.disabled:65]() |
| **Toolchain** | `msvc-dev-cmd` / `clang-cl` | `visualstudio2022buildtools` (v17.9.7) [.github/workflows/release.yml.disabled:31]() |
| **Workflow** | `cmake_build_ue4ss.yml` | `msvc_build_ue4ss.yml.disabled` |

Sources: [.github/workflows/cmake_build_ue4ss.yml:170-200](), [.github/workflows/ue4ss-ci.yml.disabled:60-66](), [.github/workflows/msvc_build_ue4ss.yml.disabled:86-104]()

---

# Page: CI Validation Pipeline

# CI Validation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-ci.yml](.github/workflows/cmake-ci.yml)
- [.github/workflows/cmake-experimental.yml](.github/workflows/cmake-experimental.yml)
- [.github/workflows/cmake-release.yml](.github/workflows/cmake-release.yml)
- [.github/workflows/cmake_build_ue4ss.yml](.github/workflows/cmake_build_ue4ss.yml)
- [.github/workflows/experimental.yml.disabled](.github/workflows/experimental.yml.disabled)
- [.github/workflows/msvc_build_ue4ss.yml.disabled](.github/workflows/msvc_build_ue4ss.yml.disabled)
- [.github/workflows/release.yml.disabled](.github/workflows/release.yml.disabled)
- [.github/workflows/ue4ss-ci.yml.disabled](.github/workflows/ue4ss-ci.yml.disabled)

</details>



## Purpose and Scope

The CI Validation Pipeline is the automated build system that validates pull requests before they are merged into the `main` branch. This workflow ensures that code changes successfully compile across all supported build modes and compiler configurations. The pipeline builds UE4SS and C++ mods, uploads artifacts for manual testing, and reports build results directly to pull request comments.

For information about the reusable build workflow used by this pipeline, see [Build Workflow Architecture](9.1). For experimental and stable release pipelines, see [Experimental and Stable Releases](9.3).

Sources: [.github/workflows/cmake-ci.yml:1-130]()

## Workflow Overview

The CI validation pipeline consists of four sequential job groups that execute when a pull request is opened or updated:

Title: "CIPipelineJobFlow"
```mermaid
graph TB
    PR["PullRequestEvent<br/>(to main branch)"]
    CalcMatrix["calculate-matrix Job<br/>Extract build modes from CMake"]
    BuildMSVC["build Job<br/>MSVC builds matrix"]
    BuildClang["build-clang Job<br/>Clang-CL validation"]
    Report["report-artifacts Job<br/>Post PR comment"]
    
    PR --> CalcMatrix
    CalcMatrix --> BuildMSVC
    CalcMatrix --> BuildClang
    BuildMSVC --> Report
    BuildClang --> Report
```

Sources: [.github/workflows/cmake-ci.yml:4-31](), [.github/workflows/cmake-ci.yml:91-118]()

The workflow is defined in [.github/workflows/cmake-ci.yml]() and delegates actual building to the reusable workflow at [.github/workflows/cmake_build_ue4ss.yml]().

Sources: [.github/workflows/cmake-ci.yml:4-31](), [.github/workflows/cmake_build_ue4ss.yml:1-50]()

## Trigger Conditions and Concurrency

### Event Triggers

The workflow activates on two event types:

| Event | Description |
|-------|-------------|
| `pull_request` | Automatic trigger for PRs targeting `main` branch |
| `workflow_dispatch` | Manual trigger from GitHub Actions UI |

Sources: [.github/workflows/cmake-ci.yml:8-12]()

### Path Filters

The workflow excludes certain paths to avoid unnecessary builds:

```yaml
paths-ignore:
    - 'README.md'
    - 'LICENSE'
    - 'CNAME'
    - '.github/workflows/pushdocs.yml'
    - '.github/pull_request_template.md'
    - '.github/ISSUE_TEMPLATE/**'
    - 'assets/**'
    - 'docs/**'
    - 'docs-export/**'
    - 'docs-repo-template/**'
```

Documentation, assets, and issue templates do not trigger validation builds. This optimization prevents wasting CI resources on changes that don't affect code compilation.

Sources: [.github/workflows/cmake-ci.yml:13-24]()

### Concurrency Control

The workflow implements cancellation of in-progress builds:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

When a developer pushes new commits to a PR branch, any running validation for the previous commit is immediately cancelled. This ensures CI resources are allocated to the most recent code.

Sources: [.github/workflows/cmake-ci.yml:27-29]()

## Dynamic Matrix Calculation

The `calculate-matrix` job dynamically generates the build matrix by parsing CMake configuration files, ensuring the CI system always builds exactly the modes defined in the project.

Title: "DynamicMatrixLogic"
```mermaid
graph LR
    Checkout["Checkout Repository"]
    Extract["Extract CMake Build Modes"]
    Generate["Generate Combinations"]
    Finalize["Finalize Matrix JSON"]
    
    Checkout --> Extract
    Extract --> Generate
    Generate --> Finalize
    
    Extract --> ProjectConfig["ProjectConfig.cmake<br/>UE4SS_TARGET_TYPES<br/>UE4SS_CONFIGURATION_TYPES<br/>UE4SS_PLATFORM_TYPES"]
    Generate --> Modes["All Mode Combinations<br/>Target__Config__Platform"]
    Finalize --> Output["Matrix JSON<br/>mode + artifact flag"]
```

Sources: [.github/workflows/cmake-ci.yml:33-88]()

### Mode Extraction Process

The job uses shell commands to extract build configuration from `cmake/modules/ProjectConfig.cmake`:

```bash
TARGET_TYPES=$(grep 'set(UE4SS_TARGET_TYPES' cmake/modules/ProjectConfig.cmake | sed 's/.*set(UE4SS_TARGET_TYPES//' | sed 's/CACHE.*//' | sed 's/"//g' | xargs)
CONFIG_TYPES=$(grep 'set(UE4SS_CONFIGURATION_TYPES' cmake/modules/ProjectConfig.cmake | sed 's/.*set(UE4SS_CONFIGURATION_TYPES//' | sed 's/CACHE.*//' | sed 's/"//g' | xargs)
PLATFORM_TYPES=$(grep 'set(UE4SS_PLATFORM_TYPES' cmake/modules/ProjectConfig.cmake | sed 's/.*set(UE4SS_PLATFORM_TYPES//' | sed 's/CACHE.*//' | sed 's/"//g' | xargs)
```

These variables are combined using nested loops to produce mode strings like `Game__Shipping__Win64`, `Game__Debug__Win64`, etc.

Sources: [.github/workflows/cmake-ci.yml:45-71]()

### Artifact Selection

The `Finalize Mode Matrix` step determines which modes should upload artifacts for manual testing:

```javascript
const requestedModes = ["Game__Shipping__Win64", "Game__Debug__Win64"];
const modeSchema = JSON.parse(ALL_MODES).map(m => ({
  mode: m,
  artifact: requestedModes.includes(m)
}));
```

This produces a JSON array where each mode has an `artifact` boolean flag. Only the two most commonly used modes (`Game__Shipping__Win64` and `Game__Debug__Win64`) upload artifacts to reduce storage requirements.

Sources: [.github/workflows/cmake-ci.yml:73-88]()

## Build Execution Strategy

The pipeline executes two parallel build strategies to validate both compiler compatibility and all build mode configurations.

### MSVC Multi-Mode Builds

The primary `build` job uses a matrix strategy to build all modes in parallel:

Title: "ParallelBuildStrategy"
```mermaid
graph TB
    Matrix["Matrix from calculate-matrix"]
    
    subgraph ParallelMSVCBuilds["Parallel MSVC Builds"]
        Build1["MSVC Game__Shipping__Win64<br/>artifact: true"]
        Build2["MSVC Game__Debug__Win64<br/>artifact: true"]
        Build3["MSVC other modes<br/>artifact: false"]
    end
    
    Reusable["cmake_build_ue4ss.yml<br/>Reusable Workflow"]
    
    Matrix --> Build1
    Matrix --> Build2
    Matrix --> Build3
    
    Build1 --> Reusable
    Build2 --> Reusable
    Build3 --> Reusable
```

Sources: [.github/workflows/cmake-ci.yml:91-105]()

Key configuration:
- `fail-fast: false`: All modes are built regardless of individual failures, allowing developers to see the full scope of compilation issues.
- `commit-sha`: Uses `${{ github.sha }}`, which for PRs is the SHA of the merge result.
- Artifact retention: 14 days for manual testing of PR builds.

Sources: [.github/workflows/cmake-ci.yml:91-105]()

### Clang-CL Compatibility Build

A separate job validates that the codebase compiles with Clang-CL:

```yaml
build-clang:
  name: Clang-CL Game__Debug__Win64
  needs: [calculate-matrix]
  uses: ./.github/workflows/cmake_build_ue4ss.yml
  with:
    build-mode: Game__Debug__Win64
    use-clang: true
    should-upload-artifact: false
```

This job:
- Tests one mode (`Game__Debug__Win64`) to balance coverage with CI time.
- Uses the same reusable workflow with `use-clang: true` flag.
- Does not upload artifacts (compilation validation only).
- Runs in parallel with MSVC builds.

Sources: [.github/workflows/cmake-ci.yml:108-118]()

## Build Targets and Configuration

The pipeline builds different targets based on the inputs provided to the reusable workflow [.github/workflows/cmake_build_ue4ss.yml]():

| Input | Default | Description |
|-------|---------|-------------|
| `build-ue4ss` | `true` | Builds the main UE4SS library and proxy DLLs |
| `build-cppmods` | `true` | Builds all C++ mods located in `cppmods/` |
| `build-uvtd` | `true` | Builds the Unreal VTable Dumper (`Game__Shipping__Win64` only) |

The reusable workflow automatically sets up the environment, including `msvc-dev-cmd` for MSVC builds or ensuring `C:\Program Files\LLVM\bin` is in the path for Clang-CL builds.

Sources: [.github/workflows/cmake_build_ue4ss.yml:34-45](), [.github/workflows/cmake_build_ue4ss.yml:111-135]()

## Artifact Collection and Validation

The reusable workflow handles artifact packaging, verifying that critical binaries were produced.

Title: "ArtifactPackagingPipeline"
```mermaid
graph TB
    BuildComplete["Build Targets Complete"]
    
    subgraph RequiredArtifacts["Required Artifacts"]
        UE4SS["UE4SS.dll and UE4SS.pdb"]
        Proxy["dwmapi.dll"]
        Mods["C++ Mod DLLs"]
    end
    
    Upload["Upload Artifact<br/>CMAKE-{mode}"]
    
    BuildComplete --> UE4SS
    BuildComplete --> Proxy
    BuildComplete --> Mods
    
    UE4SS --> Upload
    Proxy --> Upload
    Mods --> Upload
```

Sources: [.github/workflows/cmake_build_ue4ss.yml:1-50]()

### Artifact Naming Convention

Artifacts are uploaded with mode-specific names to distinguish between configurations:
- `CMAKE-Game__Shipping__Win64`
- `CMAKE-Game__Debug__Win64`

Sources: [.github/workflows/cmake_build_ue4ss.yml:1-50]()

## PR Artifact Reporting

The `report-artifacts` job posts a comment to the pull request with links to all uploaded build artifacts.

### Execution Conditions

The job runs if:
1. The `calculate-matrix` job succeeded.
2. The event is a `pull_request` (not `workflow_dispatch`).

```yaml
if: ${{ always() && contains(needs.calculate-matrix.result, 'success') && github.event_name == 'pull_request' }}
```

The `always()` condition ensures the reporting job runs even if some builds failed, allowing developers to see partial results.

Sources: [.github/workflows/cmake-ci.yml:122-130]()

### Comment Format

The workflow uses the `bitonality/PRtifact@v0.1.0` action with `CreateOrUpdate` mode, which creates a new comment on first run and updates the same comment on subsequent pushes to the PR.

Sources: [.github/workflows/cmake-ci.yml:127-130]()

## Caching Strategy

The CI pipeline uses a sophisticated caching strategy to minimize build times.

### Dependency Cache

```yaml
key: cmake-deps-${{ runner.os }}-${{ steps.cache_key.outputs.hash }}
```

- Hash Calculation: Combines hashes of all `CMakeLists.txt` and `.cmake` files with `git submodule status`.
- Paths: Caches `~/.cmake/packages`, `vcpkg/archives`, and `_deps` directories.

Sources: [.github/workflows/cmake_build_ue4ss.yml:62-109]()

### Build Cache

```yaml
key: cmake-build-${{ inputs.use-clang && 'clang' || 'msvc' }}-${{ inputs.build-mode }}-${{ steps.cache_key.outputs.hash }}
```

- Compiler-specific: MSVC and Clang-CL object files are stored separately.
- Mode-specific: Each build mode has its own cache.
- Invalidation: Cache is invalidated if the CMake configuration changes.

Sources: [.github/workflows/cmake_build_ue4ss.yml:157-169]()

## Performance Optimizations

The CI pipeline includes several optimizations:
1. Concurrency cancellation: Stops outdated builds when new commits arrive.
2. Path filtering: Skips builds for documentation/asset-only changes.
3. Incremental builds: CMake build directory caching reduces rebuild time.
4. Shared dependencies: FetchContent cache shared across runs where possible.
5. Selective artifacts: Only primary modes upload artifacts to save storage.
6. Parallel execution: All matrix modes and the Clang-CL job run simultaneously.

Sources: [.github/workflows/cmake-ci.yml:13-29](), [.github/workflows/cmake-ci.yml:95](), [.github/workflows/cmake_build_ue4ss.yml:91-168]()

---

# Page: Experimental and Stable Releases

# Experimental and Stable Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-ci.yml](.github/workflows/cmake-ci.yml)
- [.github/workflows/cmake-experimental.yml](.github/workflows/cmake-experimental.yml)
- [.github/workflows/cmake-release.yml](.github/workflows/cmake-release.yml)
- [.github/workflows/cmake_build_ue4ss.yml](.github/workflows/cmake_build_ue4ss.yml)
- [.github/workflows/experimental.yml.disabled](.github/workflows/experimental.yml.disabled)
- [.github/workflows/msvc_build_ue4ss.yml.disabled](.github/workflows/msvc_build_ue4ss.yml.disabled)
- [.github/workflows/release.yml.disabled](.github/workflows/release.yml.disabled)
- [.github/workflows/ue4ss-ci.yml.disabled](.github/workflows/ue4ss-ci.yml.disabled)
- [UE4SS/generated_src/version.cache](UE4SS/generated_src/version.cache)
- [tools/buildscripts/release.py](tools/buildscripts/release.py)

</details>



## Purpose and Scope

This wiki page documents the release and packaging infrastructure for UE4SS, covering both the automated experimental workflow for continuous development builds and the formal stable release workflow. It details how the Python script `tools/buildscripts/release.py` (`ReleaseHandler`) coordinates asset packaging, staging, and configuration modification, alongside GitHub Actions workflows that automate compilation and publication.

Sources: [.github/workflows/cmake-experimental.yml:1-19](), [.github/workflows/cmake-release.yml:1-16](), [tools/buildscripts/release.py:12-19]()

---

## 1. Release Automation and Script Architecture (`release.py`)

The core script governing packaging for both experimental and stable builds is `tools/buildscripts/release.py`. At its center is the `ReleaseHandler` class, which manages directory staging, file filtering, configuration adjustments, and mod organization [tools/buildscripts/release.py:12-19]().

### Initialization Parameters
The `ReleaseHandler` constructor accepts flags that dictate the build target:
- `is_dev_release`: Determines if development symbols (`.pdb`) and tooling are included [tools/buildscripts/release.py:13-17]().
- `is_experimental`: Controls whether changelog modification timestamps are bypassed [tools/buildscripts/release.py:13-17]().
- `release_output`: Specifies the target output directory (defaulting to `release/`) [tools/buildscripts/release.py:13-17]().

```mermaid
graph TD
    subgraph "Code Entity Space: release.py"
        RH["ReleaseHandler"]
        Init["ReleaseHandler::__init__"]
        Staging["ReleaseHandler::make_staging_dirs"]
        Scan["ReleaseHandler::scan_directories"]
        Settings["ReleaseHandler::modify_settings"]
        Pkg["ReleaseHandler package CLI"]
    end

    Init --> Staging
    Staging --> Scan
    Staging --> Settings
    Staging --> Pkg
```

**Diagram: Natural Language to Code Entity Mapping for Release Handling**

Sources: [tools/buildscripts/release.py:12-61]()

---

## 2. Experimental Release Workflow (`cmake-experimental.yml`)

The experimental release pipeline automatically builds and publishes development snapshots on every push to the `main` branch or via manual dispatch [.github/workflows/cmake-experimental.yml:1-19]().

### Change Detection and Build Optimization
To optimize CI runner time, the workflow evaluates whether rebuilding UE4SS is necessary via the `check-changes` job [.github/workflows/cmake-experimental.yml:30-125]():
1. It queries the latest experimental release (`experimental-latest`) to retrieve the `built-from-sha` marker from its body [.github/workflows/cmake-experimental.yml:57-58]().
2. If no code changes are detected in `UE4SS/`, `deps/`, `CMakeLists.txt`, or `cppmods/`, the workflow marks `assets-only=true` [.github/workflows/cmake-experimental.yml:100-124]().
3. In the `download-existing` job, it fetches the existing `zDEV-UE4SS_*.zip` from `experimental-latest` rather than recompiling [.github/workflows/cmake-experimental.yml:141-173]().
4. If code changes are present, it invokes the reusable build workflow [.github/workflows/cmake-experimental.yml:127-139]() defined in [.github/workflows/cmake_build_ue4ss.yml:8-41]().

```mermaid
graph TD
    subgraph "Code Entity Space: cmake-experimental.yml"
        CheckChanges["check-changes job"]
        GHView["gh release view experimental-latest"]
        GitDiff["git diff --name-only"]
        BuildJob["build job (.github/workflows/cmake_build_ue4ss.yml)"]
        DownloadJob["download-existing job"]
    end

    CheckChanges --> GHView
    GHView --> GitDiff
    GitDiff -->|"Code Modified"| BuildJob
    GitDiff -->|"Assets Only"| DownloadJob
```

**Diagram: Experimental Workflow Code Execution Flow**

Sources: [.github/workflows/cmake-experimental.yml:30-173]()

---

## 3. Stable Release Workflow (`cmake-release.yml`)

Stable releases are triggered manually via `workflow_dispatch`, allowing maintainers to toggle pre-release states [.github/workflows/cmake-release.yml:2-9]().

### Execution Phases
1. **Preparation**: The `prepare-release` job checks out the repository and executes `python release.py release_commit` to establish versioning tags [.github/workflows/cmake-release.yml:18-40]().
2. **Compilation**: The `build` job calls `cmake_build_ue4ss.yml` using `Game__Shipping__Win64` with caching disabled (`enable-caching: false`) to ensure a pristine, non-cached compilation [.github/workflows/cmake-release.yml:41-54]().
3. **Packaging & Publishing**: The `make-release` job downloads build artifacts, executes `python tools/buildscripts/release.py package`, pushes generated tags, and publishes archives to GitHub Releases via `softprops/action-gh-release` [.github/workflows/cmake-release.yml:55-115]().

Sources: [.github/workflows/cmake-release.yml:1-115]()

---

## 4. Staging, Filtering, and Packaging Logic (`ReleaseHandler`)

The method `ReleaseHandler::make_staging_dirs` orchestrates the conversion of raw assets into distributable `.zip` archives [tools/buildscripts/release.py:62-99]().

### Release vs. Dev Variants
Depending on whether a standard release or developer release is targeted, `ReleaseHandler` applies distinct filtering rules:

| Category | Target Entity | Standard Release Handling | Dev Release Handling |
| :--- | :--- | :--- | :--- |
| **Lua Mods** | `ActorDumperMod`, `jsbLuaProfilerMod` | Removed from `Mods/` [tools/buildscripts/release.py:27-32]() | Included [tools/buildscripts/release.py:84-86]() |
| **Disabled Mods** | `LineTraceMod` | Kept but disabled in `mods.txt` [tools/buildscripts/release.py:34-37]() | Enabled / Unmodified |
| **Asset Files** | `CustomGameConfigs/`, `VTableLayoutTemplates/` | Excluded from archive [tools/buildscripts/release.py:39-50]() | Included |
| **Debug Symbols** | `UE4SS.pdb`, `*.pdb` | Excluded [tools/buildscripts/release.py:66-74]() | Included [tools/buildscripts/release.py:84-86]() |

### Configuration Overrides
For standard stable releases, `ReleaseHandler::modify_settings` updates `UE4SS-settings.ini` via regular expression replacement [tools/buildscripts/release.py:100-111]() to enforce production defaults:

| Setting Key | Override Value | Code Reference |
| :--- | :--- | :--- |
| `GuiConsoleVisible` | `0` | [tools/buildscripts/release.py:54-54]() |
| `GuiConsoleEnabled` | `0` | [tools/buildscripts/release.py:55-55]() |
| `ConsoleEnabled` | `0` | [tools/buildscripts/release.py:56-56]() |
| `EnableHotReloadSystem` | `0` | [tools/buildscripts/release.py:57-57]() |
| `MaxMemoryUsageDuringAssetLoading` | `80` | [tools/buildscripts/release.py:58-58]() |
| `bUseUObjectArrayCache` | `false` | [tools/buildscripts/release.py:59-59]() |

Sources: [tools/buildscripts/release.py:20-111]()

---

## 5. Artifact Packaging Mapping

```mermaid
graph TD
    subgraph "ReleaseHandler Staging"
        Assets["assets/ directory"]
        Binaries["build_output/ binaries"]
    end

    subgraph "ZIP Packaging Output"
        StdZip["UE4SS_v*.zip"]
        DevZip["zDEV-UE4SS_v*.zip"]
        ConfigZip["zCustomGameConfigs.zip"]
        MapGenZip["zMapGenBP.zip"]
    end

    Assets --> StdZip
    Assets --> DevZip
    Binaries --> StdZip
    Binaries --> DevZip
    Assets --> ConfigZip
    Assets --> MapGenZip
```

**Diagram: Release Asset Mapping Flow**

Sources: [tools/buildscripts/release.py:12-99](), [.github/workflows/cmake-release.yml:111-115]()

Sources: [.github/workflows/cmake_build_ue4ss.yml](), [tools/buildscripts/release.py](), [.github/workflows/cmake-experimental.yml](), [.github/workflows/cmake-release.yml]()

---

# Page: Documentation Deployment

# Documentation Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pushdocs.yml](.github/workflows/pushdocs.yml)
- [.gitignore](.gitignore)
- [docs-export/book.toml](docs-export/book.toml)
- [docs-export/css/custom.css](docs-export/css/custom.css)
- [docs-export/deduplicate_summary.py](docs-export/deduplicate_summary.py)
- [docs-export/export.py](docs-export/export.py)
- [docs-repo-template/.nojekyll](docs-repo-template/.nojekyll)
- [docs-repo-template/README.md](docs-repo-template/README.md)
- [docs-repo-template/build.py](docs-repo-template/build.py)
- [docs/cpp-api/bp-macros.md](docs/cpp-api/bp-macros.md)
- [docs/devlogs.md](docs/devlogs.md)
- [docs/devlogs/datatables-in-ue4ss.md](docs/devlogs/datatables-in-ue4ss.md)

</details>



## Purpose and Scope

This document describes the documentation deployment system that builds and publishes the UE4SS documentation website to GitHub Pages. The system is implemented in the `pushdocs.yml` workflow and associated Python scripts that export documentation from multiple git versions, build them using mdBook, and deploy them to `docs.ue4ss.com`.

For information about other CI/CD workflows, see [Build Workflow Architecture](#9.1), [CI Validation Pipeline](#9.2), [Experimental and Stable Releases](#9.3), and [Documentation Deployment](#9.4).

Sources: [.github/workflows/pushdocs.yml:1-61](), [docs-export/export.py:1-125]()

## Workflow Overview

The `pushdocs` workflow is triggered on pushes to the `main` branch or manually via `workflow_dispatch` [.github/workflows/pushdocs.yml:3-7](). It performs a two-stage process: build and deploy.

Title: Documentation Deployment Pipeline
```mermaid
graph TB
    Trigger["Trigger: Push to main<br/>or workflow_dispatch"]
    Checkout["Checkout Repository<br/>fetch-depth: 0"]
    SetupPython["PythonSetup: actions/setup-python@v4"]
    SetupMdBook["Download mdBook v0.5.1"]
    InstallPreproc["cargo binstall: mdbook-mermaid, mdbook-alerts"]
    ExportScript["Run export.py<br/>Extract docs from git tags"]
    BuildScript["Run build.py<br/>Build all versions"]
    UploadArtifact["Upload docs-repo/docs/<br/>as Pages artifact"]
    DeployPages["Deploy to GitHub Pages<br/>actions/deploy-pages@v4"]
    
    Trigger --> Checkout
    Checkout --> SetupPython
    SetupPython --> SetupMdBook
    SetupMdBook --> InstallPreproc
    InstallPreproc --> ExportScript
    ExportScript --> BuildScript
    BuildScript --> UploadArtifact
    UploadArtifact --> DeployPages
```

Sources: [.github/workflows/pushdocs.yml:1-61]()

## Workflow Configuration

The workflow consists of two jobs: `build` and `deploy`.

### Build Job

The build job runs on Ubuntu and sets up the necessary tools:

| Step | Action | Purpose |
|------|--------|---------|
| Checkout | `actions/checkout@v3` with `fetch-depth: 0` | Fetches entire git history for tag extraction [.github/workflows/pushdocs.yml:13-16]() |
| Setup Python | `actions/setup-python@v4` with Python 3.x | Required for `export.py` and `build.py` scripts [.github/workflows/pushdocs.yml:18-21]() |
| Setup mdBook Preprocessors | `cargo-bins/cargo-binstall@v1.16.2` | Prepares for preprocessor installation [.github/workflows/pushdocs.yml:23-24]() |
| Setup mdBook | Download mdBook v0.5.1 tarball | Static site generator for documentation [.github/workflows/pushdocs.yml:26-31]() |
| Install Preprocessors | Install `mdbook-mermaid` and `mdbook-alerts` | Adds diagram and alert box support [.github/workflows/pushdocs.yml:32-37]() |
| Build | Execute `export.py` and `build.py` | Generates multi-version documentation [.github/workflows/pushdocs.yml:38-42]() |
| Upload Artifact | `actions/upload-pages-artifact@v3` | Prepares docs for deployment [.github/workflows/pushdocs.yml:43-45]() |

Sources: [.github/workflows/pushdocs.yml:10-45]()

### Deploy Job

The deploy job depends on the build job and requires specific permissions for GitHub Pages:

```yaml
permissions:
  pages: write
  id-token: write
```

It deploys the artifact to GitHub Pages using `actions/deploy-pages@v4` [.github/workflows/pushdocs.yml:59-61]().

Sources: [.github/workflows/pushdocs.yml:46-61]()

## Documentation Export System

The `export.py` script is the core of the multi-version documentation system. It extracts documentation from git tags and prepares them for building.

Title: export.py Versioning Logic
```mermaid
graph TB
    Start["export.py execution"]
    GetTags["git tag -l v*<br/>Sort by version"]
    ClearOutput["Clear docs-repo/<br/>Copy docs-repo-template/"]
    CreateVersions["Create docs-repo/versions/"]
    
    ExportMain["export_version('main', 'dev')"]
    ExportRelease["export_version(tags[-1], 'release')"]
    ExportAllTags["for tag in tags:<br/>export_version(tag, tag)"]
    
    subgraph "export_version(ref, name)"
        CheckDocs["git show ref:docs<br/>Check if docs/ exists"]
        CreateDir["mkdir versions/name/"]
        ExtractDocs["git archive ref:docs<br/>Extract to versions/name/src/"]
        Deduplicate["deduplicate_summary()<br/>Remove duplicate SUMMARY.md entries"]
        CopyReadme["Copy README.md<br/>Transform absolute URLs"]
        InsertBanner["Insert dev warning banner<br/>if name != 'release'"]
        CopyTemplates["Copy book.toml, css/,<br/>mermaid files"]
    end
    
    Start --> GetTags
    GetTags --> ClearOutput
    ClearOutput --> CreateVersions
    CreateVersions --> ExportMain
    ExportMain --> ExportRelease
    ExportRelease --> ExportAllTags
    
    ExportMain --> CheckDocs
    CheckDocs --> CreateDir
    CreateDir --> ExtractDocs
    ExtractDocs --> Deduplicate
    Deduplicate --> CopyReadme
    CopyReadme --> InsertBanner
    InsertBanner --> CopyTemplates
```

Sources: [docs-export/export.py:1-125]()

### Version Export Process

The `export_version()` function performs the following operations for each git reference:

1. **Validation**: Checks if the `docs/` directory exists in the specified ref using `git show` [docs-export/export.py:64-70]().
2. **Directory Creation**: Creates `versions/<name>/` directory structure [docs-export/export.py:72-73]().
3. **Documentation Extraction**: Uses `git archive` to extract the `docs/` directory to `versions/<name>/src/` [docs-export/export.py:75-80]().
4. **Deduplication**: Processes `SUMMARY.md` to remove duplicate file references using `deduplicate_summary()` [docs-export/export.py:82-86]().
5. **README Processing**: Copies and transforms `README.md`, converting absolute URLs to relative mdBook URLs using `copy_transform()` [docs-export/export.py:88-90]().
6. **Banner Injection**: Inserts a warning banner for non-release versions [docs-export/export.py:92-99]().
7. **Template Files**: Copies `book.toml`, CSS, and mermaid preprocessor files [docs-export/export.py:101-110]().

Sources: [docs-export/export.py:63-112]()

### URL Transformation

The README transformation converts absolute documentation URLs to relative mdBook paths using a regular expression [docs-export/export.py:90]():

```python
lambda content: re.sub(r'\(https://docs.ue4ss.com/dev/([^)#]+)\.html(#[^)]*)?\)', r'(\1.md\2)', content)
```

This regex replaces patterns like `(https://docs.ue4ss.com/dev/page.html#anchor)` with `(page.md#anchor)` [docs-export/export.py:90]().

Sources: [docs-export/export.py:90]()

### Dev Version Warning Banner

For non-release versions, a warning banner is inserted after the second line of the `README.md` [docs-export/export.py:93-97]():

```markdown
> [!WARNING]
> WARNING: This is the dev version of the UE4SS docs. The API and features are subject to change at any time. If you are developing mods for UE4SS, you should reference the [latest release](../release) instead.
```

Sources: [docs-export/export.py:93-99]()

## SUMMARY.md Deduplication

The `deduplicate_summary()` function handles a compatibility issue with mdBook v0.5+, which enforces unique file paths. Older release tags may contain duplicate entries in `SUMMARY.md` [docs-export/export.py:82-86]().

Title: deduplicate_summary Logic
```mermaid
graph TB
    ReadSummary["Read SUMMARY.md lines"]
    InitTracking["Initialize seen_paths set<br/>Initialize new_lines list"]
    ParseLine["For each line"]
    ExtractLinks["Extract markdown links<br/>[text](path)"]
    CheckDuplicate["Is clean_path in seen_paths?"]
    SkipLine["Skip line entirely<br/>is_duplicate = True"]
    TrackPath["Add clean_path to seen_paths<br/>Add line to new_lines"]
    WriteSummary["Write new_lines to SUMMARY.md"]
    
    ReadSummary --> InitTracking
    InitTracking --> ParseLine
    ParseLine --> ExtractLinks
    ExtractLinks --> CheckDuplicate
    CheckDuplicate -->|Yes| SkipLine
    CheckDuplicate -->|No| TrackPath
    SkipLine --> ParseLine
    TrackPath --> ParseLine
    ParseLine -->|Done| WriteSummary
```

The function uses regex `r'\[([^\]]+)\]\(([^)]+)\)'` to extract links and removes anchor portions (`#anchor`) before checking for duplicates [docs-export/export.py:40-48](). Duplicate lines are completely removed rather than commented out [docs-export/export.py:51-58](). A standalone version of this logic is also maintained in `docs-export/deduplicate_summary.py` [docs-export/deduplicate_summary.py:7-50]().

Sources: [docs-export/export.py:30-61](), [docs-export/deduplicate_summary.py:7-50]()

## Multi-Version Documentation Structure

The export process creates a specific directory structure in `docs-repo` [docs-export/export.py:11-21]():

```
docs-repo/
├── versions/
│   ├── dev/
│   │   ├── src/
│   │   │   ├── SUMMARY.md
│   │   │   ├── README.md
│   │   │   └── [extracted docs files]
│   │   ├── book.toml
│   │   ├── css/
│   │   └── mermaid files
│   ├── release/
│   │   └── [same structure as dev]
│   ├── v3.0.0/
│   │   └── [same structure]
│   └── [other version tags]
└── docs/ (created by build.py)
    ├── [release version files]
    ├── dev/
    └── [version tag directories]
```

Sources: [docs-export/export.py:11-21](), [docs-repo-template/build.py:9-22]()

## Build Process

The `build.py` script builds all version directories using `mdbook` [docs-repo-template/build.py:1-22]().

Title: build.py Execution Flow
```mermaid
graph TB
    Start["build.py execution"]
    BuildRelease["mdbook build versions/release/<br/>-d docs/"]
    CheckRelease{"Build success?"}
    ExitError["exit(1)"]
    IterateVersions["for version in os.listdir('versions')"]
    BuildVersion["mdbook build versions/version/<br/>-d docs/version/"]
    CheckVersion{"Build success?"}
    LogWarning["Print WARNING and skip"]
    NextVersion["Continue to next version"]
    Complete["Build complete"]
    
    Start --> BuildRelease
    BuildRelease --> CheckRelease
    CheckRelease -->|No| ExitError
    CheckRelease -->|Yes| IterateVersions
    IterateVersions --> BuildVersion
    BuildVersion --> CheckVersion
    CheckVersion -->|No| LogWarning
    CheckVersion -->|Yes| NextVersion
    LogWarning --> NextVersion
    NextVersion --> IterateVersions
    IterateVersions -->|Done| Complete
```

Sources: [docs-repo-template/build.py:1-22]()

### Build Priority

The release version is built first and serves as the root documentation site [docs-repo-template/build.py:12](). This ensures that if the build fails, the process exits immediately [docs-repo-template/build.py:13-15](). Other version builds that fail only generate warnings and are skipped [docs-repo-template/build.py:20-22]().

Sources: [docs-repo-template/build.py:11-22]()

### mdBook Invocation

Each version is built with `mdbook build`. For the release version, the destination is the root `docs/` directory [docs-repo-template/build.py:12](). For other versions, the destination is `docs/<version>/` [docs-repo-template/build.py:19]().

Sources: [docs-repo-template/build.py:12-22]()

## mdBook Configuration

The `book.toml` configuration file defines the documentation settings:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `language` | `"en"` | Sets documentation language [docs-export/book.toml:2]() |
| `src` | `"src"` | Source directory for markdown files [docs-export/book.toml:3]() |
| `title` | `"UE4SS Documentation"` | Browser tab title [docs-export/book.toml:4]() |
| `additional-css` | `["css/custom.css"]` | Includes custom styling [docs-export/book.toml:7]() |
| `fold.enable` | `true` | Enables collapsible sidebar sections [docs-export/book.toml:9-10]() |
| `fold.level` | `1` | Collapses sections at level 1 by default [docs-export/book.toml:11]() |

Sources: [docs-export/book.toml:1-11]()

## Custom Styling

The `custom.css` file provides styling overrides for the mdBook theme, widening the content area and adjusting sidebar spacing [docs-export/css/custom.css:1-16]().

Sources: [docs-export/css/custom.css:1-16]()

## mdBook Preprocessors

The workflow installs preprocessors using `cargo-binstall` [.github/workflows/pushdocs.yml:34-36]():

### mdbook-mermaid

Renders mermaid diagrams within code blocks. It is initialized with `mdbook-mermaid install docs-export/` [.github/workflows/pushdocs.yml:35](). This generates `mermaid.min.js` and `mermaid-init.js` files that are copied to each version directory [docs-export/export.py:107-108]().

Sources: [.github/workflows/pushdocs.yml:34-35](), [docs-export/export.py:106-110]()

### mdbook-alerts

Enables GitHub-style alert boxes using syntax like `[!WARNING]` [.github/workflows/pushdocs.yml:36]().

Sources: [.github/workflows/pushdocs.yml:36]()

## Version Management Strategy

The system maintains three categories of documentation:

| Version Type | Git Reference | Directory Name | Fallback Behavior |
|--------------|--------------|----------------|-------------------|
| Development | `main` branch | `dev/` | Always exported [docs-export/export.py:114]() |
| Latest Release | Last version tag | `release/` | Falls back to `main` if no tags exist [docs-export/export.py:116-122]() |
| Historical | Each version tag | `v3.0.0/`, etc. | Skipped if no `docs/` directory [docs-export/export.py:124-125]() |

Sources: [docs-export/export.py:114-125]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/cpp-api.md](docs/cpp-api.md)
- [docs/cpp-api/cpp-examples.md](docs/cpp-api/cpp-examples.md)
- [docs/guides/creating-a-c++-mod.md](docs/guides/creating-a-c++-mod.md)
- [docs/guides/creating-a-lua-mod.md](docs/guides/creating-a-lua-mod.md)
- [docs/guides/creating-gui-tabs-with-c++-mod.md](docs/guides/creating-gui-tabs-with-c++-mod.md)
- [docs/guides/installing-a-c++-mod.md](docs/guides/installing-a-c++-mod.md)
- [docs/lua-api.md](docs/lua-api.md)
- [docs/lua-api/global-functions/print.md](docs/lua-api/global-functions/print.md)

</details>



This page serves as the parent documentation for all APIs exposed by UE4SS to mod developers. UE4SS provides multiple integration layers—primarily a rich Lua scripting environment, a high-performance C++ modding base, and a hierarchical configuration system—allowing developers to interact directly with Unreal Engine reflection, memory structures, and runtime events.

For specific details, refer to the child pages:
- [Lua Global Functions Reference](#10.1)
- [Lua Type System Reference](#10.2)
- [C++ Mod API Reference](#10.3)
- [Configuration File Reference](#10.4)

---

## API Architecture Overview

UE4SS provides multiple layers of APIs that expose different levels of control and abstraction over Unreal Engine internals, bridging user scripts and native C++ mods to engine subsystems like `GUObjectArray` and `ProcessEvent`.

Title: API Layer Interaction
```mermaid
graph TB
    subgraph "Mod Developer Interface"
        LuaMod[ "Lua Mod main.lua" ]
        CppMod[ "C++ Mod CppUserModBase" ]
        Config[ "Configuration UE4SS-settings.ini" ]
    end
    
    subgraph "UE4SS API Layer"
        LuaAPI[ "Lua API Global Functions & Classes" ]
        CppAPI[ "C++ API CppUserModBase interface" ]
        SettingsAPI[ "Settings Manager INI parser" ]
    end
    
    subgraph "Core Systems"
        LuaMadeSimple[ "LuaMadeSimple Lua-C++ bridge" ]
        UObjectBridge[ "Lua-Unreal Bridge LuaUObject system" ]
        HookSystem[ "Hook System RegisterHook/UnregisterHook" ]
        EventQueue[ "Event Queue Thread-safe operations" ]
    end
    
    subgraph "Unreal Engine Integration"
        UObjectArray[ "GUObjectArray All game objects" ]
        ProcessEvent[ "ProcessEvent UFunction execution" ]
        UProperty[ "FProperty system Property access" ]
        NameSystem[ "FName system Name resolution" ]
    end
    
    LuaMod --> LuaAPI
    CppMod --> CppAPI
    Config --> SettingsAPI
    
    LuaAPI --> LuaMadeSimple
    LuaAPI --> UObjectBridge
    LuaAPI --> HookSystem
    
    CppAPI --> EventQueue
    CppAPI --> HookSystem
    
    LuaMadeSimple --> UObjectBridge
    UObjectBridge --> UObjectArray
    HookSystem --> ProcessEvent
    EventQueue --> ProcessEvent
    
    UObjectBridge --> UProperty
    UObjectBridge --> NameSystem
```

Sources: [docs/SUMMARY.md:16-121](), [docs/lua-api.md:1-11](), [docs/cpp-api.md:1-10]()

---

## API Categories

### Lua API Overview
The Lua API exposes global functions for object discovery (`StaticFindObject`, `FindAllOf`), hook management (`RegisterHook`), concurrency (`ExecuteInGameThread`), and metadata inspection, alongside full object wrappers for `UObject`, `UStruct`, containers (`TArray`, `TMap`, `TSet`), and primitives (`FName`, `FString`). For complete details, see [Lua Global Functions Reference](#10.1) and [Lua Type System Reference](#10.2).

Sources: [docs/SUMMARY.md:16-112](), [docs/lua-api.md:20-160](), [assets/Mods/shared/Types.lua:1-267]()

### C++ API Overview
The C++ API provides native access via `RC::CppUserModBase` [docs/guides/creating-a-c++-mod.md:54](), supporting lifecycle overrides like `on_update()` [docs/guides/creating-a-c++-mod.md:74-76]() and `on_unreal_init()` [docs/guides/creating-a-c++-mod.md:139-144](), dynamic logging via `Output::send<LogLevel>()` [docs/guides/creating-a-c++-mod.md:126-127](), and ImGui GUI extension through `register_tab()` [docs/guides/creating-gui-tabs-with-c++-mod.md:29-44](). For complete details, see [C++ Mod API Reference](#10.3).

Sources: [docs/guides/creating-a-c++-mod.md:1-153](), [docs/guides/creating-gui-tabs-with-c++-mod.md:1-91](), [docs/cpp-api.md:1-10]()

---

## API Communication Flow

The interaction between user-facing Lua hooks and native Unreal Engine execution contexts involves thread marshalling and hook registry lookups.

Title: Lua Hook Registration and Execution Flow
```mermaid
graph LR
    subgraph "Lua Mod Execution"
        LuaScript[ "main.lua RegisterHook call" ]
        LuaState[ "Lua State Main/Hook/Async contexts" ]
        GlobalFunc[ "Global Function RegisterHook()" ]
    end
    
    subgraph "Bridge Layer"
        LuaMadeSimple_RegisterHook[ "LuaMadeSimple lua_CFunction wrapper" ]
        HookRegistry[ "Hook Registry UFunctionName -> Callbacks" ]
    end
    
    subgraph "Hook Execution"
        ProcessEventHook[ "ProcessEvent Hook UObject::ProcessEvent" ]
        PreCallback[ "Pre-callback RemoteUnrealParam context" ]
        UFunction[ "UFunction::Invoke Original function" ]
        PostCallback[ "Post-callback Parameter access" ]
    end
    
    subgraph "Thread Safety"
        EventQueue_Hook[ "Event Queue Thread Marshalling" ]
        GameThread[ "Game Thread Safe UObject access" ]
    end
    
    LuaScript --> LuaState
    LuaState --> GlobalFunc
    GlobalFunc --> LuaMadeSimple_RegisterHook
    LuaMadeSimple_RegisterHook --> HookRegistry
    
    HookRegistry --> ProcessEventHook
    ProcessEventHook --> PreCallback
    PreCallback --> UFunction
    UFunction --> PostCallback
    PostCallback --> EventQueue_Hook
    EventQueue_Hook --> GameThread
    GameThread --> LuaState
```

Sources: [docs/lua-api/global-functions/registerhook.md:1-57](), [docs/lua-api.md:137-142]()

---

## Code Entity Mapping

The following table associates conceptual API operations with concrete code symbols across the codebase:

| API Concept | Code Entity | Location |
|-------------|-------------|----------|
| Lua Global Functions | `lua_CFunction` registrations | [docs/lua-api.md:109-160]() |
| `RegisterHook` | `RegisterHook` global function | [docs/lua-api/global-functions/registerhook.md:1-9]() |
| `StaticFindObject` | `UObjectGlobals::StaticFindObject` | [docs/guides/creating-a-c++-mod.md:142]() |
| `UObject` Lua class | `UObject` meta-class | [docs/SUMMARY.md:36]() |
| `UEnum` Lua class | `RC::LuaType::UEnum` | [UE4SS/src/LuaType/LuaUEnum.cpp:7]() |
| C++ Mod Base | `RC::CppUserModBase` | [docs/guides/creating-a-c++-mod.md:54]() |
| Mod entry point | `extern "C" start_mod()` | [docs/guides/creating-a-c++-mod.md:82-85]() |
| GUI tab registration | `register_tab()` | [docs/guides/creating-gui-tabs-with-c++-mod.md:29-44]() |
| Dynamic logging | `Output::send<LogLevel>()` | [docs/guides/creating-a-c++-mod.md:126-127]() |
| Thread Execution | `ExecuteInGameThread()` | [docs/lua-api.md:146-149]() |

Sources: [docs/guides/creating-a-c++-mod.md:50-150](), [docs/lua-api.md:100-160](), [docs/guides/creating-gui-tabs-with-c++-mod.md:1-90](), [UE4SS/src/LuaType/LuaUEnum.cpp:7-130]()

---

## API Subsections

- **[Lua Global Functions Reference](#10.1)**: Comprehensive documentation for global Lua functions including object finders, hook registrations, and thread execution utilities. For details, see the child page.
- **[Lua Type System Reference](#10.2)**: Reference for Lua type wrappers representing UObjects, structs, containers, strings, and property types. For details, see the child page.
- **[C++ Mod API Reference](#10.3)**: Documentation covering `CppUserModBase`, lifecycle hooks, dynamic output logging, and GUI integration helpers. For details, see the child page.
- **[Configuration File Reference](#10.4)**: Reference for configuration options across `UE4SS-settings.ini`, `mods.txt`, and layout files. For details, see the child page.

Sources: [docs/SUMMARY.md:16-121](), [docs/lua-api.md:1-160](), [docs/cpp-api.md:1-10]()

---

# Page: Lua Global Functions Reference

# Lua Global Functions Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/using-custom-lua-bindings.md](docs/guides/using-custom-lua-bindings.md)
- [docs/lua-api/global-functions/executewithdelay.md](docs/lua-api/global-functions/executewithdelay.md)
- [docs/lua-api/global-functions/findallof.md](docs/lua-api/global-functions/findallof.md)
- [docs/lua-api/global-functions/findfirstof.md](docs/lua-api/global-functions/findfirstof.md)
- [docs/lua-api/global-functions/findobject.md](docs/lua-api/global-functions/findobject.md)
- [docs/lua-api/global-functions/findobjects.md](docs/lua-api/global-functions/findobjects.md)
- [docs/lua-api/global-functions/fname.md](docs/lua-api/global-functions/fname.md)
- [docs/lua-api/global-functions/foreachuobject.md](docs/lua-api/global-functions/foreachuobject.md)
- [docs/lua-api/global-functions/iskeybindregistered.md](docs/lua-api/global-functions/iskeybindregistered.md)
- [docs/lua-api/global-functions/iterategamedirectories.md](docs/lua-api/global-functions/iterategamedirectories.md)
- [docs/lua-api/global-functions/loadexport.md](docs/lua-api/global-functions/loadexport.md)
- [docs/lua-api/global-functions/registerconsolecommandglobalhandler.md](docs/lua-api/global-functions/registerconsolecommandglobalhandler.md)
- [docs/lua-api/global-functions/registerconsolecommandhandler.md](docs/lua-api/global-functions/registerconsolecommandhandler.md)
- [docs/lua-api/global-functions/registerhook.md](docs/lua-api/global-functions/registerhook.md)
- [docs/lua-api/global-functions/registerkeybind.md](docs/lua-api/global-functions/registerkeybind.md)
- [docs/lua-api/global-functions/registerprocessconsoleexecposthook.md](docs/lua-api/global-functions/registerprocessconsoleexecposthook.md)
- [docs/lua-api/global-functions/registerprocessconsoleexecprehook.md](docs/lua-api/global-functions/registerprocessconsoleexecprehook.md)
- [docs/lua-api/global-functions/staticconstructobject.md](docs/lua-api/global-functions/staticconstructobject.md)
- [docs/lua-api/global-functions/staticfindobject.md](docs/lua-api/global-functions/staticfindobject.md)

</details>



This document provides a comprehensive technical reference for the global Lua functions provided by UE4SS. These functions serve as the primary interface for interacting with Unreal Engine's object system, hooking function execution, loading exports, and managing mod lifecycles.

## Purpose and Scope

The global functions in UE4SS bridge the Lua scripting environment with the Unreal Engine runtime. They allow for object discovery, memory-safe property access, interception of engine events, and low-level symbol loading. Most functions return wrapped objects that adhere to UE4SS conventions (e.g., returning invalid `UObject` wrappers instead of `nil` to prevent script crashes).

Sources: [docs/lua-api/global-functions/registerhook.md:1-41](), [docs/lua-api/global-functions/loadexport.md:1-18]()

## Object Discovery and Manipulation

These functions are used to locate existing `UObject` instances, search object arrays, or instantiate new objects within the engine's memory space.

### FindObject, FindObjects, and FindAllOf
`FindObject` provides two overloads for locating specific objects. Overload #1 is optimized for short names and class-based filtering, while Overload #2 mimics the engine's internal `StaticFindObject` logic [docs/lua-api/global-functions/findobject.md:1-28](). `FindAllOf` retrieves all non-default instances of a supplied class name by scanning the global object array [docs/lua-api/global-functions/findallof.md:1-5]().

| Function | Description |
| :--- | :--- |
| `FindObject` | Finds a single object based on class, name, or path. [docs/lua-api/global-functions/findobject.md:1-34]() |
| `FindObjects` | Returns a table of objects matching criteria. Can limit the number of results. [docs/lua-api/global-functions/findobjects.md:1-23]() |
| `FindAllOf` | Finds all non-default instances of a class name by traversing global objects. [docs/lua-api/global-functions/findallof.md:1-18]() |
| `StaticFindObject` | A direct wrapper for the engine's `StaticFindObject`. [docs/lua-api/global-functions/staticfindobject.md:1-25]() |
| `FindFirstOf` | A shorthand for finding the first instance of a specific class. [docs/guides/using-custom-lua-bindings.md:51-51]() |
| `ForEachUObject` | Iterates over all `UObject` instances in the global object array. [docs/lua-api/global-functions/foreachuobject.md:1-20]() |

### Construction and Memory Symbols
| Function | Description |
| :--- | :--- |
| `StaticConstructObject` | Mimics `StaticConstructObject_Internal` to instantiate new UE objects. [docs/lua-api/global-functions/staticconstructobject.md:1-43]() |
| `LoadExport` | Loads a symbol exported by the game binary/DLL (e.g., `GUObjectArray`). [docs/lua-api/global-functions/loadexport.md:1-18]() |
| `CreateInvalidObject` | Returns a dummy object where `IsValid()` is always `false`. Used for API consistency. [docs/lua-api/global-functions/createinvalidobject.md:1-6]() |

Sources: [docs/lua-api/global-functions/findobject.md:1-34](), [docs/lua-api/global-functions/findobjects.md:1-23](), [docs/lua-api/global-functions/findallof.md:1-81](), [docs/lua-api/global-functions/staticconstructobject.md:1-43](), [docs/lua-api/global-functions/loadexport.md:1-18](), [docs/lua-api/global-functions/createinvalidobject.md:1-6](), [docs/lua-api/global-functions/staticfindobject.md:1-25](), [docs/lua-api/global-functions/foreachuobject.md:1-20]()

## Function Hooking System

The hooking system is the core of UE4SS modding, allowing scripts to intercept and modify engine behavior.

### RegisterHook
`RegisterHook` allows callbacks to be executed before or after a `UFunction`. It uses `RemoteUnrealParam` to wrap parameters, providing a safe way to read or modify values passed between engine functions [docs/lua-api/global-functions/registerhook.md:1-35]().

Title: UFunction Hooking Execution Flow bridging Natural Language to Code Entities
```mermaid
graph TD
    subgraph "Lua_Global_Space"
        RH["RegisterHook"]
    end

    subgraph "Code_Entity_Space"
        UE_ProcessEvent["UObject::ProcessEvent"]
        Pre_CB["Lua Pre-Hook Callback"]
        Orig_Func["Original UFunction execution"]
        Post_CB["Lua Post-Hook Callback"]
    end

    RH -->|"registers callback"| UE_ProcessEvent
    UE_ProcessEvent -->|"invokes pre-hook"| Pre_CB
    Pre_CB -->|"conditional override"| Orig_Func
    Orig_Func -->|"invokes post-hook"| Post_CB
    Post_CB -->|"returns to engine"| UE_ProcessEvent
```

- **Callback Params:** The first parameter is always `Context` (the `this` pointer/self, wrapped as `RemoteUnrealParam`). Subsequent parameters match the `UFunction` signature [docs/lua-api/global-functions/registerhook.md:30-35]().
- **Return Values:** Returning a value from the Lua callback will attempt to override the original `UFunction` return value [docs/lua-api/global-functions/registerhook.md:36-41]().
- **Unregistering:** Returns two IDs (`PreId`, `PostId`) which must be passed to `UnregisterHook` to remove the hook [docs/lua-api/global-functions/registerhook.md:9-9]().

Sources: [docs/lua-api/global-functions/registerhook.md:1-58]()

## Threading and Async Execution

UE4SS provides mechanisms to execute code outside the main Lua thread or synchronized with the engine's heartbeat.

### Game Thread Synchronization
`ExecuteInGameThread` ensures a function runs within the context of the Unreal Engine game thread, which is required for many engine API calls.

| Variable/Function | Description |
| :--- | :--- |
| `ExecuteInGameThread` | Schedules a callback to run on the game thread via `ProcessEvent` or `EngineTick`. [docs/lua-api/global-functions/executeingamethread.md:1-12]() |
| `EngineTickAvailable` | Boolean indicating if the `EngineTick` hook is functional. [docs/lua-api/global-functions/executeingamethread.md:39-39]() |
| `ProcessEventAvailable` | Boolean indicating if the `ProcessEvent` hook is functional. [docs/lua-api/global-functions/executeingamethread.md:40-40]() |

### Delayed and Async Actions
| Function | Description |
| :--- | :--- |
| `ExecuteAsync` | Runs a function in a separate thread. [docs/lua-api/global-functions/executeasync.md:1-10]() |
| `ExecuteWithDelay` | Runs a function after a specified number of milliseconds. [docs/lua-api/global-functions/delayedactions.md:1-15]() |
| `LoopAsync` | **Deprecated.** Repeatedly executes a function with a sleep interval. [docs/lua-api/global-functions/loopasync.md:1-12]() |
| `LoopInGameThreadWithDelay` | Recommended replacement for `LoopAsync` with cancellation support. [docs/lua-api/global-functions/delayedactions.md:25-35]() |

Sources: [docs/lua-api/global-functions/executeingamethread.md:1-46](), [docs/lua-api/global-functions/delayedactions.md:1-40](), [docs/lua-api/global-functions/loopasync.md:1-12](), [docs/lua-api/global-functions/executeasync.md:1-10]()

## Console and Input Integration

UE4SS allows mods to extend the Unreal Engine console and respond to hardware input.

### Console Commands
| Function | Description |
| :--- | :--- |
| `RegisterConsoleCommandHandler` | Registers a command that triggers Lua code when typed in the UE console [docs/lua-api/global-functions/registerconsolecommandhandler.md:1-9](). |
| `RegisterConsoleCommandGlobalHandler` | Similar to the above, but executes across all contexts [docs/lua-api/global-functions/registerconsolecommandglobalhandler.md:1-11](). |
| `RegisterProcessConsoleExecPreHook` | Hooks the engine's internal console execution logic (Pre) [docs/lua-api/global-functions/registerprocessconsoleexecprehook.md:1-28](). |
| `RegisterProcessConsoleExecPostHook` | Hooks the engine's internal console execution logic (Post) [docs/lua-api/global-functions/registerprocessconsoleexecposthook.md:1-28](). |

### Key Bindings
`RegisterKeyBind` maps keyboard keys to Lua functions [docs/lua-api/global-functions/registerkeybind.md:1-4](). These are only active when the game or the UE4SS console is in focus [docs/lua-api/global-functions/registerkeybind.md:5-5](). `IsKeyBindRegistered` checks if specific keys or key combinations have active bindings [docs/lua-api/global-functions/iskeybindregistered.md:1-15]().

Sources: [docs/lua-api/global-functions/registerconsolecommandhandler.md:1-21](), [docs/lua-api/global-functions/registerconsolecommandglobalhandler.md:1-23](), [docs/lua-api/global-functions/registerprocessconsoleexecprehook.md:1-28](), [docs/lua-api/global-functions/registerkeybind.md:1-35](), [docs/lua-api/global-functions/iskeybindregistered.md:1-15]()

## Utility and Data Export

Functions designed for development-time data extraction and system introspection.

### Data Dumpers
| Function | Description |
| :--- | :--- |
| `GenerateSDK` | Generates C++ headers based on reflection data. [docs/lua-api/global-functions/generatesdk.md:1-10]() |
| `GenerateLuaTypes` | Dumps files for VS Code Intellisense. [docs/lua-api/global-functions/generateluatypes.md:1-10]() |
| `DumpUSMap` | Generates `.usmap` files for unversioned property mapping. [docs/lua-api/global-functions/dumpusmap.md:1-10]() |
| `DumpAllObjects` | Exports a list of every `UObject` in memory. [docs/lua-api/global-functions/dumpallobjects.md:1-10]() |
| `DumpAllActors` | Exports a list of all current `AActor` instances. [docs/lua-api/global-functions/dumpallactors.md:1-10]() |
| `DumpStaticMeshes` | Exports a list of static mesh data. [docs/lua-api/global-functions/dumpstaticmeshes.md:1-10]() |

### Internal Helpers
- **FName:** The `FName` global function acts as a constructor. It takes a string or integer and returns a `LuaType::FName` wrapper [UE4SS/src/LuaType/LuaFName.cpp:48-101](). By default, it uses `FNAME_Add` [docs/lua-api/global-functions/fname.md:7-13]().
- **IterateGameDirectories:** Allows traversing the game's filesystem via a callback [docs/lua-api/global-functions/iterategamedirectories.md:1-10]().

Sources: [docs/lua-api/global-functions/fname.md:1-26](), [UE4SS/src/LuaType/LuaFName.cpp:48-101](), [docs/lua-api/global-functions/iterategamedirectories.md:1-10]()

## Implementation Mapping

Title: Lua API to UE4SS Core Mapping bridging Natural Language to Code Entities
```mermaid
graph LR
    subgraph "Lua_Global_Space"
        G_Hook["RegisterHook"]
        G_Find["FindObject"]
        G_Cmd["RegisterConsoleCommandHandler"]
        G_Bind["RegisterKeyBind"]
        G_Async["ExecuteAsync"]
        G_Load["LoadExport"]
    end

    subgraph "UE4SS_Core_CPP"
        HookSys["UnrealModFramework::RegisterHook"]
        ObjSys["UObjectGlobals::StaticFindObject"]
        ConsSys["Console::RegisterConsoleCommandHandler"]
        InpSys["Input::RegisterKeyBind"]
        TaskSys["Scheduler::ExecuteAsync"]
        ExpSys["SymbolLoader::LoadExport"]
    end

    G_Hook -.->|maps_to| HookSys
    G_Find -.->|maps_to| ObjSys
    G_Cmd -.->|maps_to| ConsSys
    G_Bind -.->|maps_to| InpSys
    G_Async -.->|maps_to| TaskSys
    G_Load -.->|maps_to| ExpSys
```

Sources: [docs/lua-api/global-functions/registerhook.md:1-10](), [docs/lua-api/global-functions/findobject.md:1-8](), [docs/lua-api/global-functions/registerconsolecommandhandler.md:1-4](), [docs/lua-api/global-functions/registerkeybind.md:1-6](), [docs/lua-api/global-functions/loadexport.md:1-5](), [UE4SS/src/LuaType/LuaFName.cpp:48-55]()

---

# Page: Lua Type System Reference

# Lua Type System Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/LuaType/LuaUDataTable.hpp](UE4SS/include/LuaType/LuaUDataTable.hpp)
- [UE4SS/include/LuaType/LuaUInterface.hpp](UE4SS/include/LuaType/LuaUInterface.hpp)
- [UE4SS/include/LuaType/LuaXDelegateProperty.hpp](UE4SS/include/LuaType/LuaXDelegateProperty.hpp)
- [UE4SS/src/LuaType/LuaAActor.cpp](UE4SS/src/LuaType/LuaAActor.cpp)
- [UE4SS/src/LuaType/LuaFWeakObjectPtr.cpp](UE4SS/src/LuaType/LuaFWeakObjectPtr.cpp)
- [UE4SS/src/LuaType/LuaTArray.cpp](UE4SS/src/LuaType/LuaTArray.cpp)
- [UE4SS/src/LuaType/LuaTMap.cpp](UE4SS/src/LuaType/LuaTMap.cpp)
- [UE4SS/src/LuaType/LuaTSet.cpp](UE4SS/src/LuaType/LuaTSet.cpp)
- [UE4SS/src/LuaType/LuaUDataTable.cpp](UE4SS/src/LuaType/LuaUDataTable.cpp)
- [UE4SS/src/LuaType/LuaUEnum.cpp](UE4SS/src/LuaType/LuaUEnum.cpp)
- [UE4SS/src/LuaType/LuaUInterface.cpp](UE4SS/src/LuaType/LuaUInterface.cpp)
- [docs/lua-api/classes/aactor.md](docs/lua-api/classes/aactor.md)
- [docs/lua-api/classes/delegateproperty.md](docs/lua-api/classes/delegateproperty.md)
- [docs/lua-api/classes/fansistring.md](docs/lua-api/classes/fansistring.md)
- [docs/lua-api/classes/fieldclass.md](docs/lua-api/classes/fieldclass.md)
- [docs/lua-api/classes/fname.md](docs/lua-api/classes/fname.md)
- [docs/lua-api/classes/fstring.md](docs/lua-api/classes/fstring.md)
- [docs/lua-api/classes/futf8string.md](docs/lua-api/classes/futf8string.md)
- [docs/lua-api/classes/fweakobjectptr.md](docs/lua-api/classes/fweakobjectptr.md)
- [docs/lua-api/classes/localunrealparam.md](docs/lua-api/classes/localunrealparam.md)
- [docs/lua-api/classes/multicastdelegateproperty.md](docs/lua-api/classes/multicastdelegateproperty.md)
- [docs/lua-api/classes/multicastsparsedelegateproperty.md](docs/lua-api/classes/multicastsparsedelegateproperty.md)
- [docs/lua-api/classes/remoteunrealparam.md](docs/lua-api/classes/remoteunrealparam.md)
- [docs/lua-api/classes/tarray.md](docs/lua-api/classes/tarray.md)
- [docs/lua-api/classes/tmap.md](docs/lua-api/classes/tmap.md)
- [docs/lua-api/classes/tset.md](docs/lua-api/classes/tset.md)
- [docs/lua-api/classes/uclass.md](docs/lua-api/classes/uclass.md)
- [docs/lua-api/classes/udatatable.md](docs/lua-api/classes/udatatable.md)
- [docs/lua-api/classes/uenum.md](docs/lua-api/classes/uenum.md)
- [docs/lua-api/classes/ufunction.md](docs/lua-api/classes/ufunction.md)
- [docs/lua-api/classes/uobject.md](docs/lua-api/classes/uobject.md)
- [docs/lua-api/classes/uscriptstruct.md](docs/lua-api/classes/uscriptstruct.md)
- [docs/lua-api/classes/ustruct.md](docs/lua-api/classes/ustruct.md)
- [docs/lua-api/table-definitions/propertytypes.md](docs/lua-api/table-definitions/propertytypes.md)

</details>



This document describes the Lua type wrappers that expose Unreal Engine objects and data structures to Lua scripts in UE4SS. These wrappers enable Lua mods to interact with `UObject` instances, call `UFunction`s, access properties, and manipulate containers like `TArray`, `TMap`, and `TSet`.

## System Architecture

The Lua type system bridges Unreal Engine's C++ object model to Lua by wrapping native types in Lua userdata objects with appropriate metatables. The system automatically selects the correct wrapper type based on the underlying Unreal class hierarchy.

### Type Wrapper Architecture

```mermaid
graph TB
    subgraph "LuaScriptLayer"
        LuaScript["LuaScriptCode<br/>main.lua"]
        LuaAPI["LuaApiCalls<br/>StaticFindObject, FindFirstOf"]
    end
    
    subgraph "LuaTypeWrapperLayer"
        ObjectBase["ObjectBase<br/>Base Template"]
        RemoteBase["RemoteObjectBase<br/>Points to C++ Memory"]
        LocalBase["LocalObjectBase<br/>Owns C++ Data"]
        
        UObjectWrapper["LuaType::UObject<br/>Wraps UObject*"]
        UStructWrapper["LuaType::UStruct<br/>Wraps UStruct*"]
        UClassWrapper["LuaType::UClass<br/>Wraps UClass*"]
        UFunctionWrapper["LuaType::UFunction<br/>Wraps UFunction*"]
        UScriptStructWrapper["LuaType::UScriptStruct<br/>Wraps UScriptStruct*"]
        AActorWrapper["LuaType::AActor<br/>Wraps AActor*"]
        UDataTableWrapper["LuaType::UDataTable<br/>Wraps UDataTable*"]
        UEnumWrapper["LuaType::UEnum<br/>Wraps UEnum*"]
        
        FNameWrapper["LuaType::FName<br/>Owns FName"]
        FTextWrapper["LuaType::FText<br/>Owns FText"]
        TArrayWrapper["LuaType::TArray<br/>Wraps TArray*"]
        TMapWrapper["LuaType::TMap<br/>Wraps TMap*"]
    end
    
    subgraph "TypeRoutingSystem"
        AutoConstruct["auto_construct_object<br/>Type-Based Dispatch"]
        PropertyPusher["Property Value Pushers<br/>StaticState::m_property_value_pushers"]
    end
    
    subgraph "UnrealEngineLayer"
        UObjectCpp["Unreal::UObject*<br/>C++ Object"]
        UStructCpp["Unreal::UStruct*<br/>Type Info"]
        FPropertyCpp["Unreal::FProperty*<br/>Property Data"]
        ContainersCpp["TArray, TMap, TSet<br/>Container Data"]
    end
    
    LuaScript --> LuaAPI
    LuaAPI --> AutoConstruct
    AutoConstruct --> UObjectWrapper
    AutoConstruct --> UFunctionWrapper
    AutoConstruct --> UClassWrapper
    AutoConstruct --> UStructWrapper
    AutoConstruct --> UScriptStructWrapper
    AutoConstruct --> AActorWrapper
    AutoConstruct --> UDataTableWrapper
    AutoConstruct --> UEnumWrapper
    
    ObjectBase --> RemoteBase
    ObjectBase --> LocalBase
    
    RemoteBase --> UObjectWrapper
    RemoteBase --> UStructWrapper
    RemoteBase --> UClassWrapper
    RemoteBase --> UFunctionWrapper
    RemoteBase --> AActorWrapper
    RemoteBase --> UDataTableWrapper
    RemoteBase --> UEnumWrapper
    
    LocalBase --> FNameWrapper
    LocalBase --> FTextWrapper
    LocalBase --> UScriptStructWrapper
    
    PropertyPusher --> TArrayWrapper
    PropertyPusher --> TMapWrapper
    
    UObjectWrapper -.->|"Points To"| UObjectCpp
    UStructWrapper -.->|"Points To"| UStructCpp
    FPropertyCpp -.->|"Accessed Via"| PropertyPusher
    TArrayWrapper -.->|"Wraps"| ContainersCpp
```

Sources: [UE4SS/src/LuaType/LuaUObject.cpp:329-373](), [UE4SS/src/LuaType/LuaUDataTable.cpp:13-35](), [UE4SS/src/LuaType/LuaUEnum.cpp:7-33]()

### Object Lifecycle Management

```mermaid
graph TB
    subgraph "ObjectDiscovery"
        FindFunc["StaticFindObject<br/>FindFirstOf, FindAllOf"]
        HookCallback["UFunction Hook Callback<br/>RegisterHook"]
        NotifyNew["NotifyOnNewObject<br/>Construction Notification"]
    end
    
    subgraph "ConstructionPhase"
        CheckExists["Check s_lua_unreal_objects<br/>Object Already Wrapped?"]
        SelectType["auto_construct_object<br/>Select Wrapper Type"]
        CreateUserdata["LuaType::T::construct<br/>Create Lua Userdata"]
        SetupMeta["setup_metamethods<br/>__index, __newindex, __call"]
        AddToMap["add_to_global_unreal_objects_map<br/>Track Object"]
    end
    
    subgraph "LifetimeTracking"
        DeleteListener["FLuaObjectDeleteListener<br/>UObjectDeleteListener"]
        RemoveMap["remove_from_global_unreal_objects_map<br/>On Object Delete"]
    end
    
    subgraph "CleanupPhase"
        LuaGC["Lua Garbage Collection<br/>__gc Metamethod"]
        UObjectDelete["Unreal Object Deletion<br/>GC or Explicit"]
    end
    
    FindFunc --> CheckExists
    HookCallback --> CheckExists
    NotifyNew --> CheckExists
    
    CheckExists -->|"Not Wrapped"| SelectType
    CheckExists -->|"Already Wrapped"| CreateUserdata
    SelectType --> CreateUserdata
    CreateUserdata --> SetupMeta
    SetupMeta --> AddToMap
    
    AddToMap --> DeleteListener
    DeleteListener --> UObjectDelete
    UObjectDelete --> RemoveMap
    
    LuaGC -.->|"May Occur"| RemoveMap
```

Sources: [UE4SS/src/LuaType/LuaUObject.cpp:46-77](), [UE4SS/src/LuaType/LuaUDataTable.cpp:15-15](), [UE4SS/src/LuaType/LuaUEnum.cpp:13-13]()

## Type Hierarchy

The Lua type system mirrors the Unreal Engine type hierarchy. All wrapper types inherit from either `RemoteObjectBase` (for types that point to C++ memory) or `LocalObjectBase` (for types that own their data).

### Core Type Hierarchy

```mermaid
graph TB
    ObjectBase["ObjectBase<br/>Template Base"]
    
    RemoteObjectBase["RemoteObjectBase<br/>Wraps Pointer to C++ Object"]
    LocalObjectBase["LocalObjectBase<br/>Owns C++ Object Value"]
    
    UE4SSBaseObject["UE4SSBaseObject<br/>Type Checking Base"]
    
    UObject["LuaType::UObject<br/>Unreal::UObject*"]
    UStruct["LuaType::UStruct<br/>Unreal::UStruct*"]
    UClass["LuaType::UClass<br/>Unreal::UClass*"]
    UFunction["LuaType::UFunction<br/>Unreal::UFunction*"]
    UEnum["LuaType::UEnum<br/>Unreal::UEnum*"]
    AActor["LuaType::AActor<br/>Unreal::AActor*"]
    UDataTable["LuaType::UDataTable<br/>Unreal::UDataTable*"]
    
    UScriptStruct["LuaType::UScriptStruct<br/>ScriptStructWrapper"]
    FName["LuaType::FName<br/>Unreal::FName"]
    FText["LuaType::FText<br/>Unreal::FText"]
    FString["LuaType::FString<br/>Unreal::FString"]
    FUtf8String["LuaType::FUtf8String<br/>Unreal::FUtf8String"]
    
    ObjectBase --> RemoteObjectBase
    ObjectBase --> LocalObjectBase
    
    RemoteObjectBase --> UE4SSBaseObject
    UE4SSBaseObject --> UObject
    
    UObject --> UStruct
    UStruct --> UClass
    UStruct --> UFunction
    UObject --> UEnum
    UObject --> AActor
    UObject --> UDataTable
    
    LocalObjectBase --> UScriptStruct
    LocalObjectBase --> FName
    LocalObjectBase --> FText
    LocalObjectBase --> FString
    LocalObjectBase --> FUtf8String
```

Sources: [UE4SS/src/LuaType/LuaUEnum.cpp:7-7](), [UE4SS/src/LuaType/LuaUDataTable.cpp:8-11](), [UE4SS/src/LuaType/LuaAActor.cpp:11-14]()

## Property Value Pusher System

The property value pusher system handles bidirectional conversion between Lua values and Unreal Engine property values. Each property type has a registered pusher function that can perform `Get`, `Set`, `GetNonTrivialLocal`, and `GetParam` operations.

### Pusher Operation Flow

```mermaid
graph TB
    subgraph "LuaAccess"
        LuaIndex["lua_object.PropertyName<br/>__index Metamethod"]
        LuaNewIndex["lua_object.PropertyName = value<br/>__newindex Metamethod"]
        UFunctionCall["lua_object:FunctionName(params)<br/>UFunction Call"]
    end
    
    subgraph "PropertyResolution"
        FindProperty["UStruct::FindProperty<br/>Locate FProperty*"]
        CheckCustom["LuaCustomProperty::StaticStorage<br/>Check Custom Properties"]
        GetType["FProperty::GetClass().GetFName<br/>Get Property Type"]
    end
    
    subgraph "PusherDispatch"
        LookupPusher["StaticState::m_property_value_pushers<br/>Map: FName::ComparisonIndex -> Callable"]
        CreateParams["PusherParams<br/>{operation, lua, base, data, property}"]
        CallPusher["pusher_callable(params)<br/>Execute Type-Specific Logic"]
    end
    
    subgraph "TypeSpecificPushers"
        PushObject["push_objectproperty<br/>UObject* Properties"]
        PushStruct["push_structproperty<br/>Struct Properties"]
        PushArray["push_arrayproperty<br/>TArray Properties"]
        PushMap["push_mapproperty<br/>TMap Properties"]
        PushInt["push_intproperty<br/>Numeric Properties"]
        PushBool["push_boolproperty<br/>Boolean Properties"]
        PushString["push_strproperty<br/>String Properties"]
    end
    
    LuaIndex --> FindProperty
    LuaNewIndex --> FindProperty
    UFunctionCall --> FindProperty
    
    FindProperty --> CheckCustom
    CheckCustom --> GetType
    GetType --> LookupPusher
    
    LookupPusher --> CreateParams
    CreateParams --> CallPusher
    
    CallPusher --> PushObject
    CallPusher --> PushStruct
    CallPusher --> PushArray
    CallPusher --> PushMap
    CallPusher --> PushInt
    CallPusher --> PushBool
    CallPusher --> PushString
```

Sources: [UE4SS/src/LuaType/LuaTArray.cpp:121-150](), [UE4SS/src/LuaType/LuaTMap.cpp:113-145]()

## Core Object Types

### UObject
The base type for all Unreal Engine objects. All other object types inherit from `LuaType::UObject`.

| Metamethod | Usage | Description |
|------------|-------|-------------|
| `__index` | `obj.Prop` | Get property value or call member function |
| `__newindex` | `obj.Prop = val` | Set property value |
| `__call` | `obj(params)` | Call a `UFunction` with the object as context |

Sources: [docs/lua-api/classes/uobject.md:1-20]()

### UDataTable
Specialized wrapper for `UDataTable` objects, providing methods to manipulate rows and access data.

| Method | Returns | Description |
|--------|---------|-------------|
| `GetRowStruct()` | `UScriptStruct` | Returns the `UScriptStruct` defining the row structure [UE4SS/src/LuaType/LuaUDataTable.cpp:62-82]() |
| `GetRowMap()` | `table` | Returns a Lua table of all rows, using row names as keys [UE4SS/src/LuaType/LuaUDataTable.cpp:84-126]() |
| `FindRow(Name)` | `UScriptStruct` | Returns row data as a reference-based `UScriptStruct` [docs/lua-api/classes/udatatable.md:28-32]() |
| `AddRow(Name, Data)` | `void` | Adds/replaces a row using a table or struct [docs/lua-api/classes/udatatable.md:34-41]() |
| `ForEachRow(Func)` | `void` | Iterates all rows with a callback [UE4SS/src/LuaType/LuaUDataTable.cpp:164-180]() |

Sources: [UE4SS/src/LuaType/LuaUDataTable.cpp:60-180](), [docs/lua-api/classes/udatatable.md:1-77]()

### UEnum
Represents an Unreal Engine enumeration.

| Method | Returns | Description |
|--------|---------|-------------|
| `GetNameByValue(Val)` | `FName` | Returns the `FName` for a specified integer value [UE4SS/src/LuaType/LuaUEnum.cpp:54-70]() |
| `ForEachName(Func)` | `void` | Iterates every `FName`/`Value` pair in the enum [UE4SS/src/LuaType/LuaUEnum.cpp:72-109]() |
| `GetEnumNameByIndex(Idx)` | `FName, Int` | Returns the name and value at a specific index [UE4SS/src/LuaType/LuaUEnum.cpp:111-131]() |
| `InsertIntoNames(Name, Val, Idx, Shift)` | `void` | Inserts a new entry into the enum [UE4SS/src/LuaType/LuaUEnum.cpp:133-199]() |

Sources: [UE4SS/src/LuaType/LuaUEnum.cpp:51-133](), [docs/lua-api/classes/uenum.md:1-36]()

### UScriptStruct
Represents a struct instance. Unlike `UStruct`, this wraps actual struct data memory.

| Method | Returns | Description |
|--------|---------|-------------|
| `GetStructAddress()` | `integer` | Address where the struct data is located [docs/lua-api/classes/uscriptstruct.md:45-49]() |
| `GetBaseAddress()` | `integer` | Address of the `UObject` this struct belongs to [docs/lua-api/classes/uscriptstruct.md:40-43]() |
| `GetPropertyAddress()` | `integer` | Address of the corresponding `FProperty` [docs/lua-api/classes/uscriptstruct.md:50-54]() |

Sources: [docs/lua-api/classes/uscriptstruct.md:1-73]()

## Container Types

### TArray
Wraps `FScriptArray` for dynamic array access.

| Metamethod | Usage | Description |
|------------|-------|-------------|
| `__index` | `arr[i]` | 1-based index access [UE4SS/src/LuaType/LuaTArray.cpp:59-62]() |
| `__newindex` | `arr[i] = v` | 1-based index assignment [UE4SS/src/LuaType/LuaTArray.cpp:64-67]() |
| `__len` | `#arr` | Returns current element count [UE4SS/src/LuaType/LuaTArray.cpp:69-73]() |

| Method | Description |
|--------|-------------|
| `Empty()` | Clears the array [UE4SS/src/LuaType/LuaTArray.cpp:111-117]() |
| `ForEach(Func)` | Iterates with callback `(index, element)` [UE4SS/src/LuaType/LuaTArray.cpp:121-163]() |
| `GetArrayDataAddress()` | Address where the array data is stored [docs/lua-api/classes/tarray.md:37-39]() |

Sources: [UE4SS/src/LuaType/LuaTArray.cpp:57-163](), [docs/lua-api/classes/tarray.md:1-48]()

### TMap
Wraps `FScriptMap` for key-value pair access.

| Method | Description |
|--------|-------------|
| `Find(Key)` | Finds a value by key [UE4SS/src/LuaType/LuaTMap.cpp:83-87]() |
| `Add(Key, Val)` | Adds or updates a key-value pair [UE4SS/src/LuaType/LuaTMap.cpp:89-93]() |
| `ForEach(Func)` | Iterates with callback `(key, value)` [UE4SS/src/LuaType/LuaTMap.cpp:113-151]() |

Sources: [UE4SS/src/LuaType/LuaTMap.cpp:60-151](), [docs/lua-api/classes/tmap.md:1-20]()

## Param Wrappers

### RemoteUnrealParam / LocalUnrealParam
Dynamic wrappers used for passing and receiving any type of Unreal Engine data, particularly in `ForEach` loops or function calls.

| Method | Returns | Description |
|--------|---------|-------------|
| `Get()` / `get()` | `auto` | Returns the underlying value [docs/lua-api/classes/remoteunrealparam.md:12-15]() |
| `set(NewValue)` | `void` | Sets the underlying value [docs/lua-api/classes/remoteunrealparam.md:17-19]() |
| `type()` | `string` | Returns the param type name [docs/lua-api/classes/remoteunrealparam.md:21-24]() |

Sources: [docs/lua-api/classes/remoteunrealparam.md:1-33](), [docs/lua-api/classes/localunrealparam.md:1-33]()

## String Types

### FString / FUtf8String
UE4SS provides specialized wrappers for Unreal's string types.

| Method | FString (Wide) | FUtf8String (UTF-8) |
|--------|----------------|---------------------|
| `ToString()` | Returns Lua string | Returns Lua string [docs/lua-api/classes/futf8string.md:14-17]() |
| `Len()` | Character count | Byte count (code units) [docs/lua-api/classes/futf8string.md:27-30]() |
| `ToUpper()` | Full conversion | ASCII only conversion [docs/lua-api/classes/futf8string.md:60-64]() |
| `Append(str)` | Appends string | Appends string [docs/lua-api/classes/futf8string.md:37-41]() |

Sources: [docs/lua-api/classes/fstring.md:1-86](), [docs/lua-api/classes/futf8string.md:1-120]()

## Property Type Reference

The system uses `FProperty` descriptors to handle data conversion. These are represented in Lua by the `PropertyTypes` enum.

| Property Type Enum | Lua Class | Notes |
|--------------------|-----------|-------|
| `ObjectProperty` | `UObject` | Wraps `UObject*` [assets/Mods/shared/Types.lua:173]() |
| `StructProperty` | `UScriptStruct` | Accesses struct data [assets/Mods/shared/Types.lua:189]() |
| `ArrayProperty` | `TArray` | Creates dynamic array wrapper [assets/Mods/shared/Types.lua:187]() |
| `MapProperty` | `TMap` | Creates key-value map wrapper [assets/Mods/shared/Types.lua:188]() |
| `EnumProperty` | `UEnum` | Represents enum values [assets/Mods/shared/Types.lua:192]() |

Sources: [assets/Mods/shared/Types.lua:172-194](), [UE4SS/src/LuaType/LuaTArray.cpp:12-17](), [UE4SS/src/LuaType/LuaUEnum.cpp:15-15]()

---

# Page: C++ Mod API Reference

# C++ Mod API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [UE4SS/include/LuaLibrary.hpp](UE4SS/include/LuaLibrary.hpp)
- [UE4SS/include/Mod/CppMod.hpp](UE4SS/include/Mod/CppMod.hpp)
- [UE4SS/include/Mod/CppUserModBase.hpp](UE4SS/include/Mod/CppUserModBase.hpp)
- [UE4SS/src/LuaLibrary.cpp](UE4SS/src/LuaLibrary.cpp)
- [UE4SS/src/Mod/CppMod.cpp](UE4SS/src/Mod/CppMod.cpp)
- [docs-repo-template/README.md](docs-repo-template/README.md)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/cpp-api.md](docs/cpp-api.md)
- [docs/cpp-api/bp-macros.md](docs/cpp-api/bp-macros.md)
- [docs/cpp-api/cpp-examples.md](docs/cpp-api/cpp-examples.md)
- [docs/devlogs.md](docs/devlogs.md)
- [docs/devlogs/datatables-in-ue4ss.md](docs/devlogs/datatables-in-ue4ss.md)
- [docs/guides/creating-a-c++-mod.md](docs/guides/creating-a-c++-mod.md)
- [docs/guides/creating-a-lua-mod.md](docs/guides/creating-a-lua-mod.md)
- [docs/guides/creating-gui-tabs-with-c++-mod.md](docs/guides/creating-gui-tabs-with-c++-mod.md)
- [docs/guides/installing-a-c++-mod.md](docs/guides/installing-a-c++-mod.md)
- [docs/lua-api.md](docs/lua-api.md)
- [docs/lua-api/global-functions/print.md](docs/lua-api/global-functions/print.md)

</details>



This document provides a technical reference for the C++ API available in UE4SS. It covers the core `CppUserModBase` interface, the native mod loading mechanism via `CppMod`, lifecycle callbacks, GUI integration, and logging/helper utilities.

## Core Mod Development Framework

The C++ API centers around the `CppUserModBase` class, which serves as the base class for all native C++ mods. This class provides the fundamental interface for mod lifecycle management, metadata definition, and event handling.

### CppUserModBase Interface

The `CppUserModBase` class defines the virtual interface that all native C++ mods inherit from [UE4SS/include/Mod/CppUserModBase.hpp:31-32](). It exposes metadata fields for mod identification and virtual lifecycle hooks called by the UE4SS subsystem.

Title: "CppUserModBase Hierarchy and Lifecycle Callbacks"
```mermaid
graph TD
    CppUserModBase["RC::CppUserModBase"]
    UserMod["MyAwesomeMod"]
    UE4SSProgram["RC::UE4SSProgram"]
    DLLExports["DLL Exports<br/>\"start_mod\"<br/>\"uninstall_mod\""]
    
    UserMod -->|"inherits"| CppUserModBase
    UE4SSProgram -->|"calls"| DLLExports
    DLLExports -->|"instantiates"| UserMod
    
    subgraph "Lifecycle Callbacks"
    CppUserModBase --> on_update["on_update()"]
    CppUserModBase --> on_unreal_init["on_unreal_init()"]
    CppUserModBase --> on_ui_init["on_ui_init()"]
    CppUserModBase --> on_lua_start["on_lua_start()"]
    CppUserModBase --> on_dll_load["on_dll_load()"]
    end
    
    subgraph "Mod Metadata"
    CppUserModBase --> ModName["ModName"]
    CppUserModBase --> ModVersion["ModVersion"]
    CppUserModBase --> ModIntendedSDKVersion["ModIntendedSDKVersion"]
    end
```
Sources: [UE4SS/include/Mod/CppUserModBase.hpp:31-152](), [docs/guides/creating-a-c++-mod.md:54-77]()

**Key Members & Methods:**

| Member / Method | Type | Purpose |
|-----------------|------|---------|
| `ModName` | `StringType` | Display name of the mod. [UE4SS/include/Mod/CppUserModBase.hpp:37-37]() |
| `ModVersion` | `StringType` | Version string. [UE4SS/include/Mod/CppUserModBase.hpp:38-38]() |
| `ModDescription` | `StringType` | Short description. [UE4SS/include/Mod/CppUserModBase.hpp:39-39]() |
| `ModAuthors` | `StringType` | Author metadata. [UE4SS/include/Mod/CppUserModBase.hpp:40-40]() |
| `ModIntendedSDKVersion` | `StringType` | Target UE4SS SDK version. [UE4SS/include/Mod/CppUserModBase.hpp:41-41]() |
| `on_update()` | `virtual void` | Called every frame during the program update loop. [UE4SS/include/Mod/CppUserModBase.hpp:48-50]() |
| `on_unreal_init()` | `virtual void` | Called once the Unreal Engine module is initialized. Safe to use `Unreal` namespace. [UE4SS/include/Mod/CppUserModBase.hpp:54-56]() |
| `on_ui_init()` | `virtual void` | Called when the GUI module is ready. Required for ImGui context macros. [UE4SS/include/Mod/CppUserModBase.hpp:60-62]() |
| `on_lua_start()` | `virtual void` | Called when a Lua mod starts, providing access to Lua states. [UE4SS/include/Mod/CppUserModBase.hpp:143-152]() |
| `on_dll_load()` | `virtual void` | Called when an external DLL is loaded by the engine. [UE4SS/include/Mod/CppUserModBase.hpp:136-138]() |

Sources: [UE4SS/include/Mod/CppUserModBase.hpp:31-152]()

---

### Mod Loading and Lifecycle

C++ mods are loaded as DLL files (`main.dll` or `<ModName>.dll`) located within a mod's `dlls` directory [UE4SS/src/Mod/CppMod.cpp:24-36](). The `CppMod` class manages loading via Win32 API (`LoadLibraryExW`) and resolves required export symbols [UE4SS/src/Mod/CppMod.cpp:42-54]().

Title: "CppMod Loading Sequence"
```mermaid
sequenceDiagram
    participant P as RC::UE4SSProgram
    participant CM as RC::CppMod
    participant DLL as main.dll
    participant UM as RC::CppUserModBase
    
    P->>CM: Constructor("MyAwesomeMod", path)
    CM->>DLL: LoadLibraryExW("dlls/main.dll")
    CM->>DLL: GetProcAddress("start_mod")
    CM->>DLL: GetProcAddress("uninstall_mod")
    
    P->>CM: start_mod()
    CM->>DLL: start_mod()
    DLL->>UM: new MyAwesomeMod()
    UM-->>CM: return instance
    
    P->>CM: fire_unreal_init()
    CM->>UM: on_unreal_init()
    
    Note over P,UM: Runtime Execution Loop (fire_update)
    
    P->>CM: uninstall()
    CM->>DLL: uninstall_mod(instance)
    DLL->>UM: delete instance
```
Sources: [UE4SS/src/Mod/CppMod.cpp:13-97](), [UE4SS/include/Mod/CppMod.hpp:19-68]()

**Required DLL Exports:**
Native mods must export two C-linkage functions for the loader to interact with them:
- `start_mod()`: Returns a pointer to a newly allocated instance of the user mod class [UE4SS/src/Mod/CppMod.cpp:52-52](), [docs/guides/creating-a-c++-mod.md:82-85]().
- `uninstall_mod(CppUserModBase*)`: Cleans up and deletes the mod instance [UE4SS/src/Mod/CppMod.cpp:53-53](), [docs/guides/creating-a-c++-mod.md:87-90]().

Sources: [UE4SS/src/Mod/CppMod.cpp:13-97](), [UE4SS/include/Mod/CppMod.hpp:19-68](), [docs/guides/creating-a-c++-mod.md:79-91]()

---

## Unreal Engine Integration

### Object Access and Reflection
C++ mods interact directly with Unreal Engine's object system using reflection headers and helper functions [docs/guides/creating-a-c++-mod.md:131-145]().

| Utility / Function | Purpose |
|--------------------|---------|
| `UObjectGlobals::StaticFindObject<T>` | Finds an object by outer, class, and path. [docs/guides/creating-a-c++-mod.md:142-142]() |
| `UObject::GetFullName()` | Retrieves the full path name of an Unreal object. [docs/guides/creating-a-c++-mod.md:143-143]() |
| `UE4SSRuntime` | Queries runtime availability of core engine hooks. [UE4SS/include/UE4SSRuntime.hpp:19-49]() |

Sources: [docs/guides/creating-a-c++-mod.md:131-145](), [UE4SS/include/UE4SSRuntime.hpp:19-49]()

### Runtime Availability Checks
The `UE4SSRuntime` struct provides static methods to verify whether core engine hooks (such as `Tick` or `ProcessEvent`) were successfully resolved during pattern scanning:

- `IsEngineTickAvailable()`: Checks if `RC::Unreal::UEngine::TickInternal` is ready [UE4SS/src/UE4SSRuntime.cpp:7-13]().
- `IsProcessEventAvailable()`: Checks if `RC::Unreal::UObject::ProcessEventInternal` is ready [UE4SS/src/UE4SSRuntime.cpp:15-21]().

Sources: [UE4SS/src/UE4SSRuntime.cpp:5-22](), [UE4SS/include/UE4SSRuntime.hpp:19-49]()

---

## GUI Integration and ImGui Support

UE4SS embeds the ImGui library to power its graphical console and introspection tools. C++ mods can register custom tabs directly into the main UE4SS GUI window [docs/guides/creating-gui-tabs-with-c++-mod.md:5-44]().

- `UE4SS_ENABLE_IMGUI()`: Macro that must be invoked inside `on_ui_init()` to bind the ImGui context to the mod DLL boundary [docs/guides/creating-gui-tabs-with-c++-mod.md:64-69]().
- `register_tab(name, callback)`: Registers a managed ImGui tab. The tab and its cleanup handlers are automatically managed and cleaned up when the mod is destructed [docs/guides/creating-gui-tabs-with-c++-mod.md:24-44]().
- `UE4SSProgram::get_program().add_gui_tab(...)`: Manual tab registration API requiring explicit cleanup in the mod destructor to avoid memory corruption or crashes [docs/guides/creating-gui-tabs-with-c++-mod.md:46-62]().

Sources: [docs/guides/creating-gui-tabs-with-c++-mod.md:5-76]()

---

## Logging, Output, and Helpers

### DynamicOutput Logging
The `Output::send` system allows native C++ mods to log formatted messages to the UE4SS console, GUI output, and log file simultaneously. It utilizes `std::format` under the hood [docs/guides/creating-a-c++-mod.md:126-147]().

```cpp
Output::send<LogLevel::Verbose>(STR("Object Name: {}\n"), Object->GetFullName());
```

Sources: [docs/guides/creating-a-c++-mod.md:118-147]()

### Project Structure & Directory Layout
A typical C++ mod layout requires a `dlls` directory containing the compiled binary [docs/guides/installing-a-c++-mod.md:8-20]():

```text
Mods/
  MyAwesomeMod/
    enabled.txt (or entry in mods.txt)
    dlls/
      main.dll  <-- Compiled C++ mod binary
```

Sources: [docs/guides/creating-a-c++-mod.md:23-30](), [docs/guides/installing-a-c++-mod.md:8-20](), [UE4SS/src/Mod/CppMod.cpp:15-38]()

---

# Page: Configuration File Reference

# Configuration File Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/SettingsManager.hpp](UE4SS/include/SettingsManager.hpp)
- [UE4SS/src/SettingsManager.cpp](UE4SS/src/SettingsManager.cpp)
- [UVTD/include/UVTD/Config.hpp](UVTD/include/UVTD/Config.hpp)
- [UVTD/include/UVTD/ConfigUtil.hpp](UVTD/include/UVTD/ConfigUtil.hpp)
- [UVTD/include/UVTD/PDBNameInfo.hpp](UVTD/include/UVTD/PDBNameInfo.hpp)
- [UVTD/src/Config.cpp](UVTD/src/Config.cpp)
- [assets/CustomGameConfigs/Deadly Days Roadtrip/UE4SS-settings.ini](assets/CustomGameConfigs/Deadly Days Roadtrip/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS-settings.ini](assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Final Fantasy 7 Remake/UE4SS-settings.ini](assets/CustomGameConfigs/Final Fantasy 7 Remake/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Lies of P/UE4SS-settings.ini](assets/CustomGameConfigs/Lies of P/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Split Fiction/UE4SS-settings.ini](assets/CustomGameConfigs/Split Fiction/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini](assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini)
- [assets/Default_UVTD_Configs/Config/class_rename_map.json](assets/Default_UVTD_Configs/Config/class_rename_map.json)
- [assets/Default_UVTD_Configs/Config/valid_udt_names.json](assets/Default_UVTD_Configs/Config/valid_udt_names.json)
- [assets/UE4SS-settings.ini](assets/UE4SS-settings.ini)

</details>



This page provides a complete technical reference for all configuration files used by UE4SS. It documents every available setting, its valid values, code storage structures, and its effect on system behavior. For information about how the configuration system is structured and loaded at runtime, see [Settings and Configuration System](#3.2). For details regarding mod-specific configuration files such as `mods.txt`, see [Mod Installation and Directory Structure](#5.4).

## Configuration File Overview

UE4SS relies on INI configuration files for core runtime settings (`UE4SS-settings.ini`) and JSON-based configuration files for the UVTD code generation and PDB analysis pipeline (`assets/Default_UVTD_Configs/Config/`). Game-specific overrides can also be placed in custom game configuration directories [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS-settings.ini:1-207]().

### Configuration Processing Architecture

Title: "Configuration Parsing Flow and Data Structures"
```mermaid
graph TB
    subgraph "Files"
        MainConfig["UE4SS-settings.ini"]
        GameConfig["CustomGameConfigs/UE4SS-settings.ini"]
        UVTDJson["UVTD JSON Configs"]
    end
    
    subgraph "CodeEntities"
        FileOpen["RC::File::open()"]
        IniParser["RC::Ini::Parser::parse()"]
        SettingsMgr["RC::SettingsManager::deserialize()"]
        UVTDConfig["RC::UVTD::UVTDConfig::Initialize()"]
    end
    
    subgraph "RuntimeStateStructs"
        SecOverrides["RC::SettingsManager::SectionOverrides"]
        SecGeneral["RC::SettingsManager::SectionGeneral"]
        SecHooks["RC::SettingsManager::SectionHooks"]
        UVTDObj["RC::UVTD::UVTDConfig::object_items"]
        UVTDTypes["RC::UVTD::UVTDConfig::types_to_filter"]
    end
    
    MainConfig --> FileOpen
    GameConfig --> FileOpen
    FileOpen --> IniParser
    IniParser --> SettingsMgr
    SettingsMgr --> SecOverrides
    SettingsMgr --> SecGeneral
    SettingsMgr --> SecHooks
    
    UVTDJson --> UVTDConfig
    UVTDConfig --> UVTDObj
    UVTDConfig --> UVTDTypes
```
Sources: [UE4SS/src/SettingsManager.cpp:44-64](), [UVTD/src/Config.cpp:131-150](), [UE4SS/include/SettingsManager.hpp:21-132]()

---

## UE4SS-settings.ini Reference

The main settings file is parsed by `RC::SettingsManager::deserialize()` using `RC::Ini::Parser` [UE4SS/src/SettingsManager.cpp:44-49](). Macros such as `REGISTER_STRING_SETTING`, `REGISTER_INT64_SETTING`, `REGISTER_BOOL_SETTING`, and `REGISTER_FLOAT_SETTING` extract configuration values safely [UE4SS/src/SettingsManager.cpp:6-40]().

### [Overrides] Section

Controls mod discovery paths and controlling mod list files.

| Setting | Type | Code Storage | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `ModsFolderPath` | String | `Overrides.ModsFolderPath` | Empty | Primary mods directory path |
| `+ModsFolderPaths` | List | `m_mods_directories` | None | Add auxiliary mods directory via `UE4SSProgram::add_mods_directory()` [UE4SS/src/SettingsManager.cpp:58]() |
| `-ModsFolderPaths` | List | `m_mods_directories_to_remove` | None | Remove mods directory via `UE4SSProgram::remove_mods_directory()` [UE4SS/src/SettingsManager.cpp:62]() |
| `ControllingModsTxt` | String | `Overrides.ControllingModsTxt` | Empty | Path to a single controlling `mods.txt` file [assets/UE4SS-settings.ini:16-21]() |

Sources: [assets/UE4SS-settings.ini:1-21](), [UE4SS/src/SettingsManager.cpp:51-66](), [UE4SS/include/SettingsManager.hpp:24-28]()

### [General] Section

Core execution and scanner configuration options.

| Setting | Type | Code Storage | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `EnableHotReloadSystem` | Boolean | `General.EnableHotReloadSystem` | `1` | Enable hot reload system [assets/UE4SS-settings.ini:26]() |
| `HotReloadKey` | Key | `General.HotReloadKey` | `R` | Key combined with Ctrl to trigger reload [assets/UE4SS-settings.ini:32]() |
| `EnableAutoReloadingLuaMods` | Boolean | `General.EnableAutoReloadingLuaMods` | `0` | Automatically reload Lua mods on file change [assets/UE4SS-settings.ini:37]() |
| `UseCache` | Boolean | `General.UseCache` | `1` | Enable AOB scanner cache system [assets/UE4SS-settings.ini:41]() |
| `InvalidateCacheIfDLLDiffers` | Boolean | `General.InvalidateCacheIfDLLDiffers` | `1` | Invalidate cache if `ue4ss.dll` changes [assets/UE4SS-settings.ini:45]() |
| `SecondsToScanBeforeGivingUp` | int64_t | `General.SecondsToScanBeforeGivingUp` | `120` | Timeout for signature scanning [assets/UE4SS-settings.ini:49]() |
| `bUseUObjectArrayCache` | Boolean | `General.UseUObjectArrayCache` | `true` | Create fast cache for `GUObjectArray` [assets/UE4SS-settings.ini:55]() |
| `bForceGUObjectArrayForIteration` | Boolean | `General.ForceGUObjectArrayForIteration` | `false` | Force slow `GUObjectArray` iteration [UE4SS/include/SettingsManager.hpp:40]() |
| `DoEarlyScan` | Boolean | `General.DoEarlyScan` | `0` | Perform early AOB scan on startup [assets/UE4SS-settings.ini:64]() |
| `bEnableSeachByMemoryAddress` | Boolean | `General.SearchByAddress` | `false` | Enable memory address lookup in Live View [assets/UE4SS-settings.ini:68]() |
| `DefaultExecuteInGameThreadMethod` | Enum | `General.DefaultExecuteInGameThreadMethod` | `EngineTick` | Execution method (`EngineTick` or `ProcessEvent`) [UE4SS/include/SettingsManager.hpp:44]() |
| `DefaultFNameToStringMethod` | Enum | `General.DefaultFNameToStringMethod` | `Scan` | Method for converting `FName` to string (`Scan` or `Conv_NameToString`) [UE4SS/include/SettingsManager.hpp:45]() |

Sources: [assets/UE4SS-settings.ini:23-81](), [UE4SS/src/SettingsManager.cpp:68-100](), [UE4SS/include/SettingsManager.hpp:30-46]()

### [EngineVersionOverride] Section

Overrides automatic Unreal Engine version detection.

| Setting | Type | Code Storage | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `MajorVersion` | int64_t | `EngineVersionOverride.MajorVersion` | `-1` | Engine major version (e.g. `4` or `5`) [UE4SS/include/SettingsManager.hpp:50]() |
| `MinorVersion` | int64_t | `EngineVersionOverride.MinorVersion` | `-1` | Engine minor version (e.g. `26` or `4`) [UE4SS/include/SettingsManager.hpp:51]() |
| `DebugBuild` | Enum | `EngineVersionOverride.DebugBuild` | `Detect` | Debug build mode (`Detect`, `true`, `false`) [UE4SS/include/SettingsManager.hpp:52]() |
| `Stats` | Enum | `EngineVersionOverride.Stats` | `Detect` | STATS macro state (`Detect`, `true`, `false`) [UE4SS/include/SettingsManager.hpp:53]() |

Sources: [assets/UE4SS-settings.ini:82-96](), [UE4SS/src/SettingsManager.cpp:102-105](), [UE4SS/include/SettingsManager.hpp:48-54]()

### [ObjectDumper], [CXXHeaderGenerator], [UHTHeaderGenerator], [SDKGenerator]

Configure header generation and dumping tools.

| Section | Setting | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `[ObjectDumper]` | `LoadAllAssetsBeforeDumping` | Boolean | `0` | Force asset loading before dumping objects [assets/UE4SS-settings.ini:102]() |
| `[ObjectDumper]` | `UseModuleOffsets` | Boolean | `0` | Use module-relative function offsets [assets/UE4SS-settings.ini:106]() |
| `[CXXHeaderGenerator]` | `DumpOffsetsAndSizes` | Boolean | `1` | Include property offsets and sizes [assets/UE4SS-settings.ini:111]() |
| `[CXXHeaderGenerator]` | `KeepMemoryLayout` | Boolean | `0` | Generate padding members [assets/UE4SS-settings.ini:118]() |
| `[UHTHeaderGenerator]` | `IgnoreAllCoreEngineModules`| Boolean | `0` | Skip core engine modules [assets/UE4SS-settings.ini:130]() |
| `[UHTHeaderGenerator]` | `MakeAllFunctionsBlueprintCallable` | Boolean | `1` | Force `BlueprintCallable` macro [assets/UE4SS-settings.ini:139]() |
| `[SDKGenerator]` | `OutputPath` | String | Empty | Custom output path for generated SDK [UE4SS/include/SettingsManager.hpp:81]() |

Sources: [assets/UE4SS-settings.ini:97-161](), [UE4SS/src/SettingsManager.cpp:107-122](), [UE4SS/include/SettingsManager.hpp:56-82]()

### [Debug], [CrashDump], [Threads], [Memory], [Hooks]

Additional runtime subsystem configurations.

| Section | Setting | Code Storage | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `[Debug]` | `ConsoleEnabled` | `Debug.SimpleConsoleEnabled` | `1` | Enable external debug console [UE4SS/include/SettingsManager.hpp:86]() |
| `[Debug]` | `GraphicsAPI` | `Debug.GraphicsAPI` | `GLFW3_OpenGL3` | ImGui graphics backend (`opengl`, `dx11`) [UE4SS/include/SettingsManager.hpp:91]() |
| `[CrashDump]` | `EnableDumping` | `CrashDump.EnableDumping` | `true` | Enable crash dump creation [UE4SS/include/SettingsManager.hpp:98]() |
| `[Threads]` | `SigScannerNumThreads` | `Threads.SigScannerNumThreads` | `8` | Thread count for signature scanner [UE4SS/include/SettingsManager.hpp:104]() |
| `[Memory]` | `MaxMemoryUsageDuringAssetLoading` | `Memory.MaxMemoryUsage` | `85` | Max memory % allowed during loading [UE4SS/include/SettingsManager.hpp:110]() |
| `[Hooks]` | `HookProcessEvent` | `Hooks.HookUObjectProcessEvent` | `true` | Hook `UObject::ProcessEvent` [UE4SS/include/SettingsManager.hpp:127]() |

Sources: [assets/UE4SS-settings.ini:162-175](), [UE4SS/src/SettingsManager.cpp:124-190](), [UE4SS/include/SettingsManager.hpp:84-131]()

---

## UVTD Configuration Files

UnrealVTableDumper (UVTD) uses JSON files located in `Config/` (or `assets/Default_UVTD_Configs/Config/`) managed by `RC::UVTD::UVTDConfig` and accessed via `RC::UVTD::ConfigUtil` [UVTD/include/UVTD/Config.hpp:55-101](), [UVTD/include/UVTD/ConfigUtil.hpp:12-188]().

### Configuration Mapping Architecture

Title: "UVTD Config Loading and Utility Access"
```mermaid
graph TB
    subgraph "JSONFiles"
        ObjectItems["object_items.json"]
        MemberRename["member_rename_map.json"]
        TypesFilter["types_filter.json"]
        PDBList["pdbs_to_dump.json"]
    end
    
    subgraph "CodeEntities"
        Init["RC::UVTD::UVTDConfig::Initialize()"]
        ConfigInstance["RC::UVTD::UVTDConfig::Get()"]
        Getters["RC::UVTD::ConfigUtil::<Function>()"]
    end
    
    subgraph "Consumers"
        MemberDumper["MemberVarsDumper"]
        VTableDumper["VTableDumper"]
        SolBindings["SolBindingsGenerator"]
    end
    
    ObjectItems --> Init
    MemberRename --> Init
    TypesFilter --> Init
    PDBList --> Init
    
    Init --> ConfigInstance
    ConfigInstance --> Getters
    Getters --> MemberDumper
    Getters --> VTableDumper
    Getters --> SolBindings
```
Sources: [UVTD/src/Config.cpp:131-177](), [UVTD/include/UVTD/ConfigUtil.hpp:12-146]()

### Key JSON Configurations

*   **`object_items.json`**: Maps C++ class names to parsing flags (`valid_for_vtable`, `valid_for_member_vars`) [UVTD/include/UVTD/Config.hpp:14-19]().
*   **`member_rename_map.json`**: Defines member renames, mapped type names, and alias setters per class or globally [UVTD/include/UVTD/Config.hpp:22-28]().
*   **`types_filter.json`**: Categorizes types into `complete_exclusion`, `exclude_from_getters`, and `exclude_from_sol_bindings` [UVTD/include/UVTD/Config.hpp:38-44]().
*   **`pdbs_to_dump.json`**: Lists PDB files spanning Unreal Engine versions from 4.10 to 5.07 [UVTD/include/UVTD/Config.hpp:87]()
*   **`suffix_definitions.json`**: Maps build suffixes to preprocessor macros like `WITH_CASE_PRESERVING_NAME` [UVTD/include/UVTD/Config.hpp:47-53]().

Sources: [UVTD/src/Config.cpp:39-121](), [UVTD/include/UVTD/Config.hpp:14-95](), [UVTD/include/UVTD/ConfigUtil.hpp:15-168]()

---

## Game-Specific Configurations

UE4SS supports game-specific overrides located in `assets/CustomGameConfigs/<Game Name>/UE4SS-settings.ini` [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS-settings.ini:1-207](). These configuration files allow adjusting engine version overrides, debug console visibility, rendering backends (`GraphicsAPI`), and specific hook toggles tailored to individual game titles (e.g., *Final Fantasy VII Remake/Rebirth*, *Lies of P*, *Star Wars Jedi: Survivor*) [assets/CustomGameConfigs/Final Fantasy 7 Remake/UE4SS-settings.ini:70-150](), [assets/CustomGameConfigs/Lies of P/UE4SS-settings.ini:70-188](), [assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini:76-170]().

Sources: [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS-settings.ini:1-207](), [assets/CustomGameConfigs/Lies of P/UE4SS-settings.ini:1-196](), [assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini:1-220]()

---

# Page: Tutorials and Guides

# Tutorials and Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/cpp-api.md](docs/cpp-api.md)
- [docs/cpp-api/cpp-examples.md](docs/cpp-api/cpp-examples.md)
- [docs/guides/creating-a-c++-mod.md](docs/guides/creating-a-c++-mod.md)
- [docs/guides/creating-a-lua-mod.md](docs/guides/creating-a-lua-mod.md)
- [docs/guides/creating-gui-tabs-with-c++-mod.md](docs/guides/creating-gui-tabs-with-c++-mod.md)
- [docs/guides/installing-a-c++-mod.md](docs/guides/installing-a-c++-mod.md)
- [docs/lua-api.md](docs/lua-api.md)
- [docs/lua-api/global-functions/print.md](docs/lua-api/global-functions/print.md)

</details>



This section provides practical, step-by-step tutorials for common UE4SS modding tasks. These guides cover the complete development lifecycle from project setup through testing, debugging, and advanced UI integration.

For API reference documentation, see [Lua Global Functions Reference](#10.1) and [C++ Mod API Reference](#10.3). For installation instructions, see [Installation and Quick Start](#2). For troubleshooting compatibility issues, see [Fixing Compatibility Problems](#12.1).

---

## Modding Approach Overview

UE4SS supports three primary modding interfaces, each with distinct characteristics and use cases:

| Approach | Entry Point | Language | Hot Reload | Requires UE Source | Best For |
|----------|-------------|----------|------------|-------------------|----------|
| Lua Mods | `Mods/ModName/scripts/main.lua` | Lua 5.4 | Yes (Ctrl+R) | No | Rapid prototyping, gameplay tweaks, hooks |
| C++ Mods | `Mods/ModName/dlls/main.dll` (exports `start_mod`) | C++20 | No | Yes (Epic account) | Performance-critical code, deep engine access |
| Blueprint Mods | `Mods/ModName/*.pak` (via BPModLoaderMod) | Blueprints | No | No | Asset modifications, visual scripting |

**Modding Interface Architecture:**

Title: Modding Interface to Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language: Mod Entry Points"
        LuaEntry["Lua Mod<br/>main.lua"]
        CppEntry["C++ Mod<br/>main.dll"]
        BPEntry["Blueprint Mod<br/>.pak file"]
    end
    
    subgraph "Code Entity Space: UE4SS Mod Loaders"
        LuaModClass["class LuaMod<br/>[UE4SS/include/Mod/LuaMod.hpp]"]
        CppModClass["class CppMod<br/>[UE4SS/include/Mod/CppMod.hpp]"]
        BPModLoader["BPModLoaderMod<br/>[assets/Mods/BPModLoaderMod]"]
    end
    
    subgraph "Code Entity Space: Base Interfaces"
        CppBase["RC::CppUserModBase<br/>[UE4SS/include/Mod/CppUserModBase.hpp]"]
        LuaState["sol::state<br/>(Lua VM Instance)"]
    end
    
    LuaEntry -- "Loaded by" --> LuaModClass
    CppEntry -- "Instantiates" --> CppModClass
    BPEntry -- "Managed by" --> BPModLoader
    
    CppModClass -- "Calls start_mod() to get" --> CppBase
    LuaModClass -- "Initializes" --> LuaState
```
Sources: [docs/guides/creating-a-lua-mod.md:15-23](), [docs/guides/creating-a-c++-mod.md:52-85](), [docs/guides/installing-a-c++-mod.md:9-12](), [docs/SUMMARY.md:12-125]()

---

## Prerequisites and Setup

### Lua Mod Development

**Required:**
- UE4SS installed and operational (see [Installation and Quick Start](#2)) [docs/guides/creating-a-lua-mod.md:4-5]()
- Basic Lua programming knowledge [docs/guides/creating-a-lua-mod.md:6-6]()
- Text editor with Lua syntax support

**Recommended:**
- VSCode with Lua Language Server extension [docs/guides/creating-a-lua-mod.md:56-56]()
- `Mods/shared/Types.lua` for API auto-completion [docs/guides/creating-a-lua-mod.md:58-59]()
- Understanding of Unreal Engine's UObject system [docs/guides/creating-a-lua-mod.md:7-7]()

**No compilation required.** Changes take effect via hot reload (`Ctrl+R` by default) [docs/guides/creating-a-lua-mod.md:66-70]().

Sources: [docs/guides/creating-a-lua-mod.md:3-62]()

### C++ Mod Development

**Required:**
- Epic Games account linked to GitHub (for Unreal Engine source access) [docs/guides/creating-a-c++-mod.md:15-16]()
- SSH keys configured for GitHub [docs/guides/creating-a-c++-mod.md:17-17]()
- CMake 3.22+ [docs/guides/creating-a-c++-mod.md:25-25]()
- Visual Studio 2022 or Ninja build system [docs/guides/creating-a-c++-mod.md:94-105]()
- Git with submodule support [docs/guides/creating-a-c++-mod.md:20-20]()

**Build process:**
1. Clone RE-UE4SS repository [docs/guides/creating-a-c++-mod.md:19-19]()
2. Run `git submodule update --init --recursive` [docs/guides/creating-a-c++-mod.md:20-20]()
3. Configure CMake with appropriate build configuration [docs/guides/creating-a-c++-mod.md:97-108]()
4. Build produces `MyMod.dll` → rename to `main.dll` [docs/guides/installing-a-c++-mod.md:10-10]()

Sources: [docs/guides/creating-a-c++-mod.md:10-108](), [docs/guides/installing-a-c++-mod.md:1-13]()

---

## Development Workflow

**Typical Lua Mod Development Cycle:**

Title: Lua Mod Development Loop
```mermaid
graph LR
    subgraph "Development_Loop"
        Edit["Edit main.lua"]
        Test["Observe console output"]
        HotReload["Ctrl+R<br/>(Hot Reload)"]
    end
    
    subgraph "Code Entities"
        PrintFunc["print()<br/>[docs/lua-api/global-functions/print.md]"]
        RestartFunc["RestartCurrentMod()<br/>[docs/lua-api/global-functions/modmanagement.md]"]
    end
    
    Edit --> Test
    Test --> HotReload
    HotReload --> Edit
    
    Edit -.-> PrintFunc
    HotReload -.-> RestartFunc
```
Sources: [docs/guides/creating-a-lua-mod.md:15-35](), [docs/guides/creating-a-lua-mod.md:64-80](), [docs/lua-api.md:115-115]()

**Typical C++ Mod Development Cycle:**

```mermaid
graph LR
    subgraph "Development_Loop_Slower"
        EditCpp["Edit dllmain.cpp"]
        Build["Build in VS 2022"]
        Install["Copy to Mods/ModName/dlls/main.dll"]
        TestCpp["Restart Game"]
    end
    
    subgraph "Initial_Setup"
        CloneRepo["Clone RE-UE4SS"]
        CreateCMake["Create CMakeLists.txt"]
        ImplClass["Implement RC::CppUserModBase"]
    end
    
    CloneRepo --> CreateCMake
    CreateCMake --> ImplClass
    ImplClass --> EditCpp
    
    EditCpp --> Build
    Build --> Install
    Install --> TestCpp
    TestCpp --> EditCpp
```
Sources: [docs/guides/creating-a-c++-mod.md:1-153](), [docs/guides/installing-a-c++-mod.md:1-51]()

---

## Quick Start Paths

### 11.1. Creating Your First Lua Mod
For a detailed step-by-step walkthrough on setting up directory structures (`Mods/ModName/scripts/main.lua`), basic object finding with `StaticFindObject`, and registering event hooks, see [Creating Your First Lua Mod](#11.1).
Sources: [docs/guides/creating-a-lua-mod.md:1-127]()

### 11.2. Creating a C++ Mod
For a complete guide on project setup, implementing `RC::CppUserModBase`, handling lifecycle overrides (`on_update`, `on_unreal_init`), and building the DLL export exports (`start_mod`), see [Creating a C++ Mod](#11.2).
Sources: [docs/guides/creating-a-c++-mod.md:1-153]()

### 11.3. Adding GUI Tabs to C++ Mods
For instructions on integrating ImGui widgets into your C++ mod via `register_tab()` and `UE4SS_ENABLE_IMGUI()`, see [Adding GUI Tabs to C++ Mods](#11.3).
Sources: [docs/guides/creating-gui-tabs-with-c++-mod.md:1-91]()

### 11.4. Using the Lua Debugger
For details on configuring breakpoints, inspecting local variables, and utilizing the Lua REPL console environment, see [Using the Lua Debugger](#11.4).
Sources: [docs/SUMMARY.md:120-120]()

### 11.5. Using the Kismet Debugger
For instructions on debugging Blueprint and Kismet bytecode utilizing the `KismetDebuggerMod`, see [Using the Kismet Debugger](#11.5).
Sources: [docs/SUMMARY.md:121-121]()

### 11.6. Working with Delayed Actions
For working with asynchronous execution models, `ExecuteWithDelay`, `LoopAsync`, and timer management, see [Working with Delayed Actions](#11.6).
Sources: [docs/SUMMARY.md:122-122]()

---

## Common Development Patterns

### Pattern: Safe UObject Access

Always check object validity before performing operations on game instances:

**Lua:**
```lua
local FirstPlayerController = UEHelpers:GetPlayerController()
if FirstPlayerController and FirstPlayerController:IsValid() then
    -- Safe to access
end
```
[docs/guides/creating-a-lua-mod.md:105-108]()

**C++:**
```cpp
auto Object = UObjectGlobals::StaticFindObject<UObject*>(nullptr, nullptr, STR("/Script/CoreUObject.Object"));
if (Object) {
    Output::send<LogLevel::Verbose>(STR("Object Name: {}\n"), Object->GetFullName());
}
```
[docs/guides/creating-a-c++-mod.md:142-144]()

Sources: [docs/guides/creating-a-lua-mod.md:106-108](), [docs/guides/creating-a-c++-mod.md:142-144]()

### Pattern: Thread-Safe Game Object Manipulation

UObject operations must execute on the game thread:

**Lua** [docs/guides/creating-a-lua-mod.md:120-125]():
```lua
RegisterKeyBind(Key.F1, { ModifierKey.CONTROL }, function()
    ExecuteInGameThread(function()
        -- Safe to access UObjects here
        ReadPlayerLocation()
    end)
end)
```

**C++** - Use `on_unreal_init()` or other engine thread callbacks for initialization safety [docs/guides/creating-a-c++-mod.md:139-141]().

Sources: [docs/guides/creating-a-lua-mod.md:120-125](), [docs/lua-api.md:1-146](), [docs/guides/creating-a-c++-mod.md:139-141]()

### Pattern: Function Hooking

**Lua** [docs/lua-api.md:137-141]():
```lua
Pre, Post = RegisterHook("/Script/Engine.PlayerController:ClientRestart", function(Context)
    -- Context contains self and params
    if not WasConsoleCreated then
        CreateConsole()
    end
end)
```
Returns two IDs required for subsequent calls to `UnregisterHook` [docs/lua-api.md:141-141]().

Sources: [docs/lua-api.md:137-144]()

---

## Debugging and Testing

### Lua Debugging
Basic logging uses `print()` which writes directly to the UE4SS console output [docs/lua-api/global-functions/print.md:3-7](). For interactive debugging features, refer to [Using the Lua Debugger](#11.4).

Sources: [docs/lua-api/global-functions/print.md:1-18]()

### C++ Debugging
Attach the Visual Studio debugger to the running game process:
1. Build your mod in `Game__Shipping__Win64` configuration [docs/guides/creating-a-c++-mod.md:113-113]().
2. Launch the target game with UE4SS installed.
3. Attach Visual Studio to the game executable and set breakpoints.
4. Utilize `Output::send` for robust log routing to both log files and the GUI console [docs/guides/creating-a-c++-mod.md:126-128]().

Sources: [docs/guides/creating-a-c++-mod.md:113-150]()

---

## Mod Lifecycle Management

Runtime management functions allow dynamic control of mods from scripts or the console:
```lua
-- Restart current mod
RestartCurrentMod()

-- Uninstall current mod
UninstallCurrentMod()
```
Operations are queued internally to execute safely on the next update cycle [docs/lua-api.md:1-146]().

Sources: [docs/lua-api.md:1-146]()

---

## Tutorial Index

| Tutorial | Page | Focus |
|----------|------|-------|
| Creating Your First Lua Mod | [Creating Your First Lua Mod](#11.1) | Lua mod structure, API basics, hot reload |
| Creating a C++ Mod | [Creating a C++ Mod](#11.2) | C++ mod setup, CppUserModBase, building |
| Adding GUI Tabs to C++ Mods | [Adding GUI Tabs to C++ Mods](#11.3) | ImGui integration, register_tab, UE4SS_ENABLE_IMGUI |
| Using the Lua Debugger | [Using the Lua Debugger](#11.4) | Breakpoints, stepping, REPL console |
| Using the Kismet Debugger | [Using the Kismet Debugger](#11.5) | Blueprint debugging, bytecode inspection |
| Working with Delayed Actions | [Working with Delayed Actions](#11.6) | ExecuteWithDelay, LoopAsync, async logic |

Sources: [docs/SUMMARY.md:112-129]()

---

# Page: Creating Your First Lua Mod

# Creating Your First Lua Mod

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/Mods/ConsoleCommandsMod/Scripts/dump_object.lua](assets/Mods/ConsoleCommandsMod/Scripts/dump_object.lua)
- [assets/Mods/ConsoleEnablerMod/Scripts/main.lua](assets/Mods/ConsoleEnablerMod/Scripts/main.lua)
- [assets/Mods/shared/UEHelpers/UEHelpers.lua](assets/Mods/shared/UEHelpers/UEHelpers.lua)
- [assets/Mods/shared/jsbProfiler/jsbProfi.lua](assets/Mods/shared/jsbProfiler/jsbProfi.lua)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/cpp-api.md](docs/cpp-api.md)
- [docs/cpp-api/cpp-examples.md](docs/cpp-api/cpp-examples.md)
- [docs/guides/creating-a-c++-mod.md](docs/guides/creating-a-c++-mod.md)
- [docs/guides/creating-a-lua-mod.md](docs/guides/creating-a-lua-mod.md)
- [docs/guides/creating-gui-tabs-with-c++-mod.md](docs/guides/creating-gui-tabs-with-c++-mod.md)
- [docs/guides/installing-a-c++-mod.md](docs/guides/installing-a-c++-mod.md)
- [docs/lua-api.md](docs/lua-api.md)
- [docs/lua-api/global-functions/print.md](docs/lua-api/global-functions/print.md)
- [docs/lua-api/table-definitions/efindname.md](docs/lua-api/table-definitions/efindname.md)

</details>



This page provides a complete guide for creating a basic Lua mod from scratch using UE4SS. It covers directory setup, the `main.lua` entry point structure, object discovery, property access, function hooking, threading considerations, and iterative development via hot reload.

For full reference documentation on Lua bindings and functions, see the [Lua API Reference]() and [Lua API]() chapters.

---

## Prerequisites and Environment Setup

Before creating a Lua mod, ensure:
- UE4SS is installed and running correctly in your target game directory [docs/guides/creating-a-lua-mod.md:5-5]()
- You have basic Lua programming knowledge [docs/guides/creating-a-lua-mod.md:6-6]()
- You understand Unreal Engine's object model concepts (`UObject`, `AActor`, properties, functions) [docs/guides/creating-a-lua-mod.md:7-7]()

For IDE support, ensure your build of UE4SS includes `Mods/shared/Types.lua` or dump custom bindings to enable auto-completion in editors like VS Code [docs/guides/creating-a-lua-mod.md:52-62]().

Sources: [docs/guides/creating-a-lua-mod.md:3-62]()

---

## Mod Directory Structure

Lua mods reside in individual folders under the `Mods/` directory of your UE4SS installation [docs/guides/creating-a-lua-mod.md:11-12]().

```
<Game>/Binaries/Win64/
    Mods/
        MyFirstMod/
            scripts/
                main.lua
        mods.txt
```

### Required Components
- `Mods/MyFirstMod/` — Mod root directory (name must match the mod identifier) [docs/guides/creating-a-lua-mod.md:11-12]()
- `scripts/` — Subdirectory containing all Lua scripts for the mod [docs/guides/creating-a-lua-mod.md:15-15]()
- `scripts/main.lua` — Main entry point executed upon mod loading [docs/guides/creating-a-lua-mod.md:15-21]()

### Enabling the Mod
Add an entry to `Mods/mods.txt` to control load order and activation state [docs/guides/installing-a-c++-mod.md:22-43]() (`1` = enabled, `0` = disabled) [docs/guides/creating-a-lua-mod.md:30-35]():
```
MyFirstMod : 1
```

Sources: [docs/guides/creating-a-lua-mod.md:9-35](), [docs/guides/installing-a-c++-mod.md:22-43]()

---

## Basic main.lua Structure

A standard `main.lua` file defines state variables, initialization logic, and event callbacks.

```lua
-- Global scope: executes once during mod initialization
print("[MyFirstMod] Initializing mod\n")

local modData = {
    initialized = false,
    callCount = 0
}

local function InitializeMod()
    print("[MyFirstMod] Running initialization logic\n")
    modData.initialized = true
end

InitializeMod()

RegisterKeyBind(Key.F1, function()
    modData.callCount = modData.callCount + 1
    print(string.format("[MyFirstMod] Key pressed %d times\n", modData.callCount))
end)

print("[MyFirstMod] Mod loaded successfully\n")
```

### Key Concepts
- **Global Scope**: Code evaluated immediately when the mod script is loaded by `LuaMod` [docs/guides/creating-a-lua-mod.md:37-37]().
- **State Persistence**: Local variables scoped outside functions persist for the lifetime of the mod session.
- **`print()`**: Outputs directly to the UE4SS console without automatic newlines; `\n` must be explicit [docs/lua-api.md:110-111](), [docs/lua-api/global-functions/print.md:7-7]().

Sources: [docs/guides/creating-a-lua-mod.md:72-127](), [docs/lua-api.md:110-111](), [docs/lua-api/global-functions/print.md:1-18]()

---

## Finding Game Objects

UE4SS provides global object lookup helpers that interface directly with the internal `GUObjectArray` and reflection registry.

Title: Object Discovery Mapping
```mermaid
graph TB
    subgraph "Lua Global Space"
        FFO["FindFirstOf(ShortClassName)"]
        FAO["FindAllOf(ShortClassName)"]
        SFO["StaticFindObject(FullPath)"]
    end
    
    subgraph "RC::Unreal::UObjectGlobals"
        FFO --> SearchShort["Search GUObjectArray for Short Name"]
        FAO --> SearchAll["Iterate All Instances by Class"]
        SFO --> SearchPath["Find Object by Path /Script/Package.Object"]
    end
```

### Discovery Examples

```lua
-- Find first instance by short class name
local PlayerController = FindFirstOf("PlayerController") -- [docs/lua-api.md:120-122]
if not PlayerController:IsValid() then
    print("[MyFirstMod] PlayerController not found\n")
    return
end

-- Find specific object by full path
local CoreObject = StaticFindObject("/Script/CoreUObject.Object") -- [docs/lua-api.md:116-118]

-- Find all instances of a class
local AllActors = FindAllOf("Actor") -- [docs/lua-api.md:124-126]
if AllActors then
    print(string.format("[MyFirstMod] Found %d actors\n", #AllActors))
end
```

Sources: [docs/lua-api.md:116-126](), [assets/Mods/SplitScreenMod/Scripts/main.lua:23-29]()

---

## Accessing Object Properties and Structs

Properties and nested struct fields (such as `FVector`) can be read and written directly via metamethods.

```lua
local PlayerController = FindFirstOf("PlayerController")
local Pawn = PlayerController.Pawn

if Pawn:IsValid() then
    -- Read struct properties (X, Y, Z fields of FVector)
    local Location = Pawn:K2_GetActorLocation()
    print(string.format("[MyFirstMod] Location: X=%.2f Y=%.2f Z=%.2f\n", 
        Location.X, Location.Y, Location.Z))
    
    -- Write properties
    Pawn.CustomTimeDilation = 0.5
end

-- Pass a Lua table where an Unreal struct (FVector) is expected
Pawn:K2_SetActorLocation({X=100, Y=200, Z=300}, false, nil, false)
```

Sources: [docs/guides/creating-a-lua-mod.md:45-46](), [docs/guides/creating-a-lua-mod.md:103-117]()

---

## Hooking UFunction Execution

You can intercept calls to any `UFunction` using `RegisterHook()`, allowing pre- and post-execution logic execution [docs/lua-api.md:137-141]().

Title: Hook Execution Flow
```mermaid
graph LR
    subgraph "Unreal Engine"
        PE["ProcessEvent(UFunction, Params)"]
    end

    subgraph "RC::LuaMod"
        RH["RegisterHook(UFunctionName, Callback)"] --> PE
        PE --> CB["Lua Callback(self, params...)"]
    end
```

### Hook Registration Example

```lua
-- Register a pre/post-hook on Actor::ReceiveBeginPlay
local PreId, PostId = RegisterHook("/Script/Engine.Actor:ReceiveBeginPlay", function(self)
    print(string.format("[MyFirstMod] Actor spawned: %s\n", self:GetFullName()))
end) -- [docs/lua-api.md:137-141]

-- Hooking with parameters
RegisterHook("/Script/Engine.PlayerController:ClientRestart", function(self, NewPawn)
    local PlayerController = self:get()
    print("[MyFirstMod] ClientRestart triggered\n")
end) -- [assets/Mods/CheatManagerEnablerMod/Scripts/main.lua:3-32]
```

Sources: [docs/lua-api.md:137-144](), [assets/Mods/CheatManagerEnablerMod/Scripts/main.lua:3-32]()

---

## Thread Safety and ExecuteInGameThread

Unreal Engine object manipulations and `UFunction` calls must occur on the **Game Thread**. Callbacks from asynchronous sources like keybinds must be wrapped in `ExecuteInGameThread()` [docs/lua-api.md:146-148]().

```lua
RegisterKeyBind(Key.F1, { ModifierKey.CONTROL }, function()
    -- Keybinds execute asynchronously; wrap Unreal operations in ExecuteInGameThread
    ExecuteInGameThread(function()
        local Pawn = FindFirstOf("Pawn")
        if Pawn:IsValid() then
            Pawn:K2_GetActorLocation()
        end
    end)
end)
```

Sources: [docs/lua-api.md:146-148](), [docs/guides/creating-a-lua-mod.md:120-125]()

---

## Hot Reload Workflow

Iterative development is supported via the hot reload mechanism:
1. Enable `Hot reload` in `UE4SS-settings.ini` [docs/guides/creating-a-lua-mod.md:70-70]().
2. Press `Ctrl+R` (default) to reload all active mods [docs/guides/creating-a-lua-mod.md:70-70]().
3. Alternatively, click "Restart All Mods" in the UE4SS GUI Console [docs/guides/creating-a-lua-mod.md:69-69]().

Sources: [docs/guides/creating-a-lua-mod.md:64-71]()

---

## Complete Example: Player Location Logger

Below is a complete mod script using `UEHelpers` to track player movement coordinates via hotkey [docs/guides/creating-a-lua-mod.md:98-127]().

```lua
local UEHelpers = require("UEHelpers") -- [assets/Mods/LineTraceMod/Scripts/main.lua:2]

print("[MyFirstMod] Mod loaded\n")

local lastLocation = nil

local function LogPlayerLocation()
    local PC = UEHelpers.GetPlayerController()
    if PC:IsValid() and PC.Pawn:IsValid() then
        local Location = PC.Pawn:K2_GetActorLocation()
        print(string.format("[MyFirstMod] Player location: {X=%.3f, Y=%.3f, Z=%.3f}\n", Location.X, Location.Y, Location.Z))
        if lastLocation then
            print(string.format("[MyFirstMod] Player moved: {delta_X=%.3f, delta_Y=%.3f, delta_Z=%.3f}\n",
                Location.X - lastLocation.X,
                Location.Y - lastLocation.Y,
                Location.Z - lastLocation.Z)
            )
        end
        lastLocation = Location
    else
        print("[MyFirstMod] Player Pawn not found\n")
    end
end

RegisterKeyBind(Key.F1, { ModifierKey.CONTROL }, function()
    print("[MyFirstMod] Key pressed\n")
    ExecuteInGameThread(function()
        LogPlayerLocation()
    end)
end)
```

Sources: [docs/guides/creating-a-lua-mod.md:98-127](), [assets/Mods/LineTraceMod/Scripts/main.lua:2-7]()

---

## Mod Management Functions

Lua scripts can programmatically manage mod execution states:

| Function | Description |
|----------|-------------|
| `RestartCurrentMod()` | Queues the current mod for restart [docs/lua-api/global-functions/modmanagement.md:5-14]() |
| `UninstallCurrentMod()` | Queues the current mod for uninstallation [docs/lua-api/global-functions/modmanagement.md:16-25]() |
| `RestartMod(name)` | Restarts another mod by folder name [docs/lua-api/global-functions/modmanagement.md:27-44]() |
| `UninstallMod(name)` | Uninstalls another mod by folder name [docs/lua-api/global-functions/modmanagement.md:46-63]() |

Sources: [docs/lua-api/global-functions/modmanagement.md:1-63]()

---

# Page: Creating a C++ Mod

# Creating a C++ Mod

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/LuaLibrary.hpp](UE4SS/include/LuaLibrary.hpp)
- [UE4SS/include/Mod/CppMod.hpp](UE4SS/include/Mod/CppMod.hpp)
- [UE4SS/include/Mod/CppUserModBase.hpp](UE4SS/include/Mod/CppUserModBase.hpp)
- [UE4SS/src/LuaLibrary.cpp](UE4SS/src/LuaLibrary.cpp)
- [UE4SS/src/Mod/CppMod.cpp](UE4SS/src/Mod/CppMod.cpp)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/cpp-api.md](docs/cpp-api.md)
- [docs/cpp-api/cpp-examples.md](docs/cpp-api/cpp-examples.md)
- [docs/guides/creating-a-c++-mod.md](docs/guides/creating-a-c++-mod.md)
- [docs/guides/creating-a-lua-mod.md](docs/guides/creating-a-lua-mod.md)
- [docs/guides/creating-gui-tabs-with-c++-mod.md](docs/guides/creating-gui-tabs-with-c++-mod.md)
- [docs/guides/installing-a-c++-mod.md](docs/guides/installing-a-c++-mod.md)
- [docs/lua-api.md](docs/lua-api.md)
- [docs/lua-api/global-functions/print.md](docs/lua-api/global-functions/print.md)

</details>



This wiki page provides a comprehensive technical guide for setting up, implementing, building, and installing C++ mods within the UE4SS framework. C++ mods compile directly into shared libraries (`.dll`) loaded at runtime by `RC::CppMod`, providing direct access to Unreal Engine reflection, memory manipulation, and UE4SS runtime subsystems.

For Lua mod creation, see [Creating Your First Lua Mod](#11.1). For details on installing built C++ mods, see [Installing a C++ Mod](docs/guides/installing-a-c++-mod.md:1-51)().

## Prerequisites

Before initializing a C++ mod project, ensure your development environment meets the core requirements of UE4SS:

1. **Epic Games Account with GitHub Access**: Required for Unreal Engine source headers and SDK bindings [docs/guides/creating-a-c++-mod.md:15-16]().
2. **Build Toolchain**: CMake 3.22+ and a C++20 compatible compiler (Visual Studio 2022 MSVC or Clang) [docs/guides/creating-a-c++-mod.md:10-13]().
3. **Git Submodules**: RE-UE4SS repository cloned with all submodules updated (`git submodule update --init --recursive`) [docs/guides/creating-a-c++-mod.md:19-20]().

**Sources**: [docs/guides/creating-a-c++-mod.md:10-20]()

## C++ Mod Architecture

### CppUserModBase Class

All C++ mods must define a class that inherits from `RC::CppUserModBase` [UE4SS/include/Mod/CppUserModBase.hpp:31-32](). This base class exposes virtual lifecycle methods that `RC::CppMod` invokes during initialization, runtime ticking, Lua interoperability events, and UI rendering.

#### Lifecycle and Entity Mapping
This diagram bridges conceptual mod lifecycle phases to their concrete code entities in the UE4SS codebase.

```mermaid
graph TB
    subgraph "Natural Language: Mod Lifecycle"
        Load["DLL Loading"]
        Init["Initialization"]
        Tick["Runtime Execution"]
        Shutdown["Uninstallation"]
    end

    subgraph "Code Entity Space"
        CppMod["RC::CppMod"]
        CppUserModBase["RC::CppUserModBase"]
        StartMod["start_mod() export"]
        UninstallMod["uninstall_mod() export"]
        OnUnrealInit["on_unreal_init()"]
        OnUpdate["on_update()"]
    end

    CppMod -- "Loads main.dll via LoadLibraryExW" --> StartMod
    StartMod -- "Returns instance" --> CppUserModBase
    CppMod -- "fire_unreal_init()" --> OnUnrealInit
    CppMod -- "fire_update()" --> OnUpdate
    CppMod -- "uninstall()" --> UninstallMod
    UninstallMod -- "Deletes instance" --> CppUserModBase
```
**Sources**: [UE4SS/src/Mod/CppMod.cpp:42-53](), [UE4SS/src/Mod/CppMod.cpp:178-184](), [UE4SS/src/Mod/CppMod.cpp:202-208](), [UE4SS/include/Mod/CppUserModBase.hpp:31-62]()

### Virtual Methods

| Method | Purpose | When Called |
| :--- | :--- | :--- |
| `on_update()` | Per-frame execution | Every game tick [UE4SS/include/Mod/CppUserModBase.hpp:48-50]() |
| `on_unreal_init()` | Access UObject reflection system | After Unreal module initialization [UE4SS/include/Mod/CppUserModBase.hpp:54-56]() |
| `on_ui_init()` | ImGui GUI context initialization | When ImGui system is ready [UE4SS/include/Mod/CppUserModBase.hpp:60-62]() |
| `on_program_start()` | Early startup logic | Before engine systems are fully initialized [UE4SS/include/Mod/CppUserModBase.hpp:64-66]() |
| `on_lua_start()` | Interoperability with Lua state | After a Lua mod is started [UE4SS/include/Mod/CppUserModBase.hpp:143-154]() |

**Sources**: [UE4SS/include/Mod/CppUserModBase.hpp:48-154](), [docs/guides/creating-a-c++-mod.md:54-77]()

## Project Structure

A C++ mod project integrates directly into the UE4SS build hierarchy via CMake subdirectory inclusion.

```mermaid
graph TB
    subgraph "Development Directory Structure"
        MyMods["MyMods/ (Root)"]
        REUE4SS["RE-UE4SS/ (Submodule)"]
        ModFolder["MyAwesomeMod/ (Mod Source)"]
        
        RootCMake["CMakeLists.txt (Root)"]
        ModCMake["MyAwesomeMod/CMakeLists.txt"]
        DllMain["MyAwesomeMod/dllmain.cpp"]
    end
    
    MyMods --> RootCMake
    MyMods --> REUE4SS
    MyMods --> ModFolder
    
    ModFolder --> ModCMake
    ModFolder --> DllMain
    
    RootCMake -- "add_subdirectory" --> REUE4SS
    RootCMake -- "add_subdirectory" --> ModFolder
```

### Root and Mod CMake Configuration

The root `CMakeLists.txt` coordinates building UE4SS alongside custom mods to guarantee binary and ABI compatibility [docs/guides/creating-a-c++-mod.md:23-30]() [UE4SS/include/Mod/CppUserModBase.hpp:29-30](). Individual mods compile as shared libraries (`SHARED`) linking against the `UE4SS` target [docs/guides/creating-a-c++-mod.md:37-42]().

**Sources**: [docs/guides/creating-a-c++-mod.md:23-48]()

## Implementing the Mod

### Basic Implementation

The mod entry point (`dllmain.cpp`) must export `start_mod()` and `uninstall_mod()` using `extern "C"` linkage so `RC::CppMod` can resolve them dynamically via `GetProcAddress` [UE4SS/src/Mod/CppMod.cpp:52-53]() [docs/guides/creating-a-c++-mod.md:80-91]().

```cpp
#include <Mod/CppUserModBase.hpp>

class MyAwesomeMod : public RC::CppUserModBase
{
public:
    MyAwesomeMod() : CppUserModBase()
    {
        ModName = STR("MyAwesomeMod");
        ModVersion = STR("1.0");
        ModDescription = STR("This is my awesome mod");
        ModAuthors = STR("UE4SS Team");
    }

    ~MyAwesomeMod() override {}
    auto on_update() -> void override {}
};

extern "C"
{
    __declspec(dllexport) RC::CppUserModBase* start_mod()
    {
        return new MyAwesomeMod();
    }

    __declspec(dllexport) void uninstall_mod(RC::CppUserModBase* mod)
    {
        delete mod;
    }
}
```

**Sources**: [docs/guides/creating-a-c++-mod.md:49-92](), [UE4SS/src/Mod/CppMod.cpp:52-53]()

### Accessing UE4SS and Unreal Engine Features

C++ mods can interact with engine objects and log messages through first-party support libraries:

| Header | Purpose |
| :--- | :--- |
| `DynamicOutput/DynamicOutput.hpp` | Multi-destination logging (`Output::send`) [docs/guides/creating-a-c++-mod.md:118]() |
| `Unreal/UObjectGlobals.hpp` | Global reflection queries (`StaticFindObject`) [docs/guides/creating-a-c++-mod.md:133]() |
| `Unreal/UObject.hpp` | Base UObject class representation [docs/guides/creating-a-c++-mod.md:134]() |

```cpp
#include <DynamicOutput/DynamicOutput.hpp>
#include <Unreal/UObjectGlobals.hpp>
#include <Unreal/UObject.hpp>

using namespace RC;
using namespace RC::Unreal;

class MyAwesomeMod : public CppUserModBase
{
    auto on_unreal_init() -> void override
    {
        auto Object = UObjectGlobals::StaticFindObject<UObject*>(nullptr, nullptr, STR("/Script/CoreUObject.Object"));
        Output::send<LogLevel::Verbose>(STR("Object Name: {}\n"), Object->GetFullName());
    }
};
```

**Sources**: [docs/guides/creating-a-c++-mod.md:116-150](), [UE4SS/include/Mod/CppUserModBase.hpp:54-56]()

## Building the Mod

Generate the build system configuration and compile the mod binary matching your target UE4SS build configuration (e.g., `Game__Shipping__Win64`) [docs/guides/creating-a-c++-mod.md:93-115]().

**Sources**: [docs/guides/creating-a-c++-mod.md:93-115]()

## GUI Integration

```mermaid
graph LR
    subgraph "GUI System"
        CppMod["MyAwesomeMod"]
        RegisterTab["register_tab()"]
        OnUIInit["on_ui_init()"]
        ImGuiEnable["UE4SS_ENABLE_IMGUI()"]
    end

    CppMod -- "Initialization" --> RegisterTab
    CppMod -- "Initialization" --> OnUIInit
    OnUIInit -- "Required for rendering" --> ImGuiEnable
```

Mods can render custom ImGui interface tabs by registering a render callback during construction using `register_tab()` [docs/guides/creating-gui-tabs-with-c++-mod.md:29](). `on_ui_init()` must invoke `UE4SS_ENABLE_IMGUI()` to initialize the ImGui rendering context safely [docs/guides/creating-gui-tabs-with-c++-mod.md:64-69]().

**Sources**: [docs/guides/creating-gui-tabs-with-c++-mod.md:10-69]()

## Installation

Built DLL binaries must be placed in the game directory under `Mods/<ModName>/dlls/main.dll` (or `<ModName>.dll`) [UE4SS/src/Mod/CppMod.cpp:24-35]() [docs/guides/installing-a-c++-mod.md:8-19](). The mod must be enabled inside `Mods/mods.txt` [docs/guides/installing-a-c++-mod.md:22-47]().

**Sources**: [docs/guides/installing-a-c++-mod.md:8-47](), [UE4SS/src/Mod/CppMod.cpp:15-38]()

---

# Page: Adding GUI Tabs to C++ Mods

# Adding GUI Tabs to C++ Mods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/GUI/GLFW3_OpenGL3.hpp](UE4SS/include/GUI/GLFW3_OpenGL3.hpp)
- [UE4SS/include/GUI/GUI.hpp](UE4SS/include/GUI/GUI.hpp)
- [UE4SS/include/GUI/LuaDebugger.hpp](UE4SS/include/GUI/LuaDebugger.hpp)
- [UE4SS/include/GUI/Windows.hpp](UE4SS/include/GUI/Windows.hpp)
- [UE4SS/src/GUI/GLFW3_OpenGL3.cpp](UE4SS/src/GUI/GLFW3_OpenGL3.cpp)
- [UE4SS/src/GUI/GUI.cpp](UE4SS/src/GUI/GUI.cpp)
- [UE4SS/src/GUI/LuaDebugger.cpp](UE4SS/src/GUI/LuaDebugger.cpp)
- [UE4SS/src/GUI/Windows.cpp](UE4SS/src/GUI/Windows.cpp)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/cpp-api.md](docs/cpp-api.md)
- [docs/cpp-api/cpp-examples.md](docs/cpp-api/cpp-examples.md)
- [docs/guides/creating-a-c++-mod.md](docs/guides/creating-a-c++-mod.md)
- [docs/guides/creating-a-lua-mod.md](docs/guides/creating-a-lua-mod.md)
- [docs/guides/creating-gui-tabs-with-c++-mod.md](docs/guides/creating-gui-tabs-with-c++-mod.md)
- [docs/guides/installing-a-c++-mod.md](docs/guides/installing-a-c++-mod.md)
- [docs/lua-api.md](docs/lua-api.md)
- [docs/lua-api/global-functions/print.md](docs/lua-api/global-functions/print.md)

</details>



This guide explains how to add custom ImGui-based GUI tabs to C++ mods. These tabs integrate with the UE4SS GUI system, appearing alongside built-in tabs like the Console and LiveView.

For information about creating C++ mods in general, see [Creating a C++ Mod]() [docs/guides/creating-a-c++-mod.md:1-153](). For the broader GUI system architecture, see [GUI System and ImGui Integration]() [docs/SUMMARY.md:141-141]().

## Purpose and Scope

This document covers:
- Registering custom GUI tabs in C++ mods
- Using the `register_tab()` function (recommended approach)
- Using `UE4SSProgram::add_gui_tab()` (manual approach)
- Required lifecycle callbacks for ImGui initialization
- Accessing mod instance data from tab render callbacks

This guide assumes you have a working C++ mod project set up and are familiar with basic ImGui rendering concepts.

Sources: [docs/guides/creating-gui-tabs-with-c++-mod.md:1-91]()

## Architecture Overview

The following diagram bridges natural language modding concepts to concrete codebase classes and functions (`RC::CppUserModBase`, `RC::GUI::DebuggingGUI`, `register_tab`), showing how C++ mods integrate with the UE4SS GUI rendering loop.

Title: "CppModToDebuggingGUIArchitecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Mod["C++ Mod DLL"]
        TabSystem["GUI Tab System"]
        Renderer["ImGui Render Loop"]
    end

    subgraph "CodeEntitySpace"
        CppUserModBase["RC::CppUserModBase<br/>docs/guides/creating-gui-tabs-with-c++-mod.md"]
        RegisterTab["register_tab()<br/>docs/guides/creating-gui-tabs-with-c++-mod.md"]
        GUITab["RC::GUI::GUITab<br/>UE4SS/include/GUI/GUITab.hpp"]
        DebuggingGUI["RC::GUI::DebuggingGUI::on_update()<br/>UE4SS/src/GUI/GUI.cpp"]
        UE4SSProgram["RC::UE4SSProgram<br/>UE4SS/src/UE4SSProgram.cpp"]
    end

    Mod --> CppUserModBase
    TabSystem --> RegisterTab
    RegisterTab --> GUITab
    DebuggingGUI --> UE4SSProgram
    GUITab --> DebuggingGUI
```

Sources: [docs/guides/creating-gui-tabs-with-c++-mod.md:1-91](), [UE4SS/include/GUI/GUI.hpp:238-251](), [UE4SS/src/GUI/GUI.cpp:80-129]()

## Tab Registration Methods

UE4SS provides two methods for registering GUI tabs, each with different lifecycle management characteristics:

| Method | Cleanup | Safety | Use Case |
|--------|---------|--------|----------|
| `register_tab()` | Automatic | Safe | Recommended for all mods |
| `UE4SSProgram::add_gui_tab()` | Manual | Unsafe | Legacy/advanced usage only |

### Method 1: `register_tab()` (Recommended)

The `register_tab()` function is inherited from `RC::CppUserModBase` and handles tab lifecycle automatically. Internally, these tabs are stored in a member vector within the base class and unregistered during destruction.

Title: "RegisterTabSequence"
```mermaid
sequenceDiagram
    participant Mod as "MyAwesomeMod"
    participant Base as "RC::CppUserModBase"
    participant Tab as "RC::GUI::GUITab"
    participant System as "RC::GUI::DebuggingGUI"
    
    Mod->>Base: register_tab(name, callback)
    Base->>Tab: create shared_ptr<GUITab>
    Base->>Base: store in m_tabs vector
    Base->>System: register via UE4SSProgram
    
    Note over Mod,System: Tab renders in DebuggingGUI::on_update()
    
    Mod->>Base: ~Destructor()
    Base->>System: remove_gui_tab() for all stored tabs
    Base->>Tab: destroy shared_ptr
```

The signature is:
```cpp
void register_tab(
    std::wstring tab_name,
    std::function<void(CppUserModBase*)> render_callback
)
```

**Parameters:**
- `tab_name`: Display name shown in the GUI tab bar.
- `render_callback`: Function called every frame to render tab contents; receives pointer to mod instance.

Sources: [docs/guides/creating-gui-tabs-with-c++-mod.md:24-44](), [UE4SS/include/GUI/GUI.hpp:238-239]()

### Method 2: `UE4SSProgram::add_gui_tab()` (Manual)

This method requires manual cleanup in the destructor. It involves interacting directly with the `UE4SSProgram` singleton.

```cpp
// Member variable required
std::shared_ptr<GUI::GUITab> m_less_safe_tab{};

// Constructor
m_less_safe_tab = std::make_shared<GUI::GUITab>(STR("My Less Safe Tab"), [](CppUserModBase* instance) {
    // This callback instance is always nullptr when using this manual method
    ImGui::Text("This is the contents of the less safe tab");
});
UE4SSProgram::get_program().add_gui_tab(m_less_safe_tab);

// Destructor - REQUIRED
UE4SSProgram::get_program().remove_gui_tab(m_less_safe_tab);
```

**Warning:** Failure to call `remove_gui_tab()` in the destructor will cause a crash when the mod unloads because the GUI system will attempt to call a callback belonging to a deleted DLL.

Sources: [docs/guides/creating-gui-tabs-with-c++-mod.md:46-62](), [UE4SS/src/GUI/GUI.cpp:238-242]()

## Lifecycle Integration

GUI tabs require proper initialization through the mod lifecycle system. The GUI rendering happens in the `RC::GUI::DebuggingGUI::on_update()` loop.

Title: "GUIModLifecycle"
```mermaid
sequenceDiagram
    participant UE4SS as "RC::UE4SSProgram"
    participant Mod as "C++ Mod Instance"
    participant GUI as "RC::GUI::DebuggingGUI"
    participant ImGui as "ImGui System"
    
    UE4SS->>Mod: start_mod()
    Note over Mod: Constructor runs<br/>register_tab() called
    
    UE4SS->>Mod: on_ui_init()
    Mod->>ImGui: UE4SS_ENABLE_IMGUI()
    Note over ImGui: ImGui context enabled for this DLL
    
    loop Every Frame
        GUI->>Mod: Render Callback(mod_instance)
        Mod->>ImGui: ImGui::Text(), etc.
    end
    
    UE4SS->>Mod: uninstall_mod()
    Note over Mod: Destructor runs<br/>tabs auto-cleanup via Base Class
```

### Required Lifecycle Callbacks

**`on_ui_init()` Override:**

This callback must enable ImGui before any ImGui functions are called. C++ mods are separate DLLs and must initialize their own ImGui context bindings provided by UE4SS.

```cpp
auto on_ui_init() -> void override
{
    // Critical: enables ImGui context for the mod's DLL
    UE4SS_ENABLE_IMGUI()
}
```

Without this call, any ImGui rendering will crash immediately upon calling an ImGui function.

Sources: [docs/guides/creating-gui-tabs-with-c++-mod.md:64-69]()

## Implementing Tab Content

The render callback receives a pointer to your mod instance, allowing access to member variables and methods.

Title: "TabRenderFlow"
```mermaid
graph LR
    Callback["Render Callback<br/>void(CppUserModBase*)"]
    Cast["dynamic_cast<br/>to MyAwesomeMod*"]
    Members["Access mod<br/>member variables"]
    ImGui["ImGui rendering<br/>calls"]
    
    Callback --> Cast
    Cast --> Members
    Cast --> ImGui
    Members --> ImGui
```

### Basic Tab Rendering

```cpp
register_tab(STR("My Tab"), [](CppUserModBase* instance) {
    // Direct ImGui calls
    ImGui::Text("Static text");
});
```

### Accessing Mod Instance

To access member variables, cast the `instance` pointer to your derived class type:

```cpp
register_tab(STR("My Test Tab"), [](CppUserModBase* instance) {
    // Access members of your mod class with the 'instance' param.
    auto mod = dynamic_cast<MyAwesomeMod*>(instance);
    if (!mod)
    {
        // Something went wrong or instance is invalid
        return;
    }
    
    // Access both public and private members.
    mod->render_some_stuff(mod->m_private_number);
});
```

**Safety Note:** Always check the cast result before dereferencing to prevent crashes if the instance is not what you expect.

Sources: [docs/guides/creating-gui-tabs-with-c++-mod.md:29-44]()

## Complete Example

This example demonstrates a functional C++ mod that adds a tab and interacts with internal data.

```cpp
#include <Mod/CppUserModBase.hpp>
#include <UE4SSProgram.hpp>

class MyAwesomeMod : public RC::CppUserModBase
{
private:
    int m_private_number{33};

public:
    MyAwesomeMod() : CppUserModBase()
    {
        ModName = STR("MyAwesomeMod");
        ModVersion = STR("1.0");
        
        // Recommended way: register_tab
        register_tab(STR("My Test Tab"), [](CppUserModBase* instance) {
            ImGui::Text("This is the contents of the tab");
            
            auto mod = dynamic_cast<MyAwesomeMod*>(instance);
            if (mod)
            {
                mod->render_some_stuff(mod->m_private_number);
            }
        });
    }

    ~MyAwesomeMod() override = default;
    
    auto on_ui_init() -> void override
    {
        // Critical for using ImGui
        UE4SS_ENABLE_IMGUI()
    }
    
    auto render_some_stuff(int Number) -> void
    {
        auto calculated_value = Number + 1;
        ImGui::Text(std::format("calculated_value: {}", calculated_value).c_str());
    }
};

#define MY_AWESOME_MOD_API __declspec(dllexport)
extern "C"
{
    MY_AWESOME_MOD_API RC::CppUserModBase* start_mod() { return new MyAwesomeMod(); }
    MY_AWESOME_MOD_API void uninstall_mod(RC::CppUserModBase* mod) { delete mod; }
}
```

Sources: [docs/guides/creating-gui-tabs-with-c++-mod.md:1-91](), [docs/guides/creating-a-c++-mod.md:49-92]()

## ImGui Reference

UE4SS includes the ImGui library from the [UE4SS-RE/imgui](https://github.com/UE4SS-RE/imgui) repository. The GUI system uses various themes and colors defined in `RC::GUI`.

| Resource | Description | Code Location |
|----------|-------------|---------------|
| `g_imgui_bg_color` | Standard background color for UE4SS GUI | [UE4SS/src/GUI/GUI.cpp:31-31]() |
| `g_imgui_text_color` | Standard text color | [UE4SS/src/GUI/GUI.cpp:32-32]() |
| `ICON_FA_TERMINAL` | FontAwesome icon used for the Console tab | [UE4SS/src/GUI/GUI.cpp:82-82]() |

For comprehensive ImGui documentation, refer to the [official ImGui documentation](https://github.com/UE4SS-RE/imgui/tree/master/docs).

Sources: [docs/guides/creating-gui-tabs-with-c++-mod.md:3-3](), [UE4SS/src/GUI/GUI.cpp:31-47]()

## Advanced Patterns

### Multiple Tabs Per Mod

You can register multiple tabs from a single mod. `RC::CppUserModBase` maintains a `std::vector<std::shared_ptr<GUITab>>` to track all tabs registered via `register_tab()`.

```cpp
MyMod()
{
    register_tab(STR("Main"), [](CppUserModBase* i) { /* ... */ });
    register_tab(STR("Settings"), [](CppUserModBase* i) { /* ... */ });
}
```

Sources: [UE4SS/include/GUI/GUI.hpp:238-239]()

### Conditional Rendering and Helper Methods

It is common to extract rendering logic into helper methods. Note that since the callback is often a lambda, you must capture `this` or use the `instance` parameter to call these helpers.

```cpp
auto render_some_stuff(int Number) -> void
{
    auto calculated_value = Number + 1;
    ImGui::Text(std::format("calculated_value: {}", calculated_value).c_str());
}
```

Sources: [docs/guides/creating-gui-tabs-with-c++-mod.md:71-75]()

## Class Reference

The following diagram maps high-level class concepts to exact codebase entity symbols (`RC::CppUserModBase`, `RC::GUI::GUITab`, `RC::UE4SSProgram`, `RC::GUI::DebuggingGUI`) to illustrate object relationships during GUI tab rendering.

Title: "GUIClassRelationship"
```mermaid
classDiagram
    class CppUserModBase {
        +StringType ModName
        +StringType ModVersion
        +register_tab(name, callback)
        +on_ui_init()
        #vector~shared_ptr~GUITab~~ m_tabs
    }
    
    class GUITab {
        +StringType name
        +function callback
    }
    
    class UE4SSProgram {
        +static get_program()
        +add_gui_tab(tab)
        +remove_gui_tab(tab)
    }
    
    class DebuggingGUI {
        -vector~shared_ptr~GUITab~~ m_tabs
        +on_update()
    }
    
    CppUserModBase --> GUITab : creates/stores
    UE4SSProgram --> DebuggingGUI : owns
    DebuggingGUI --> GUITab : renders
```

Sources: [docs/guides/creating-gui-tabs-with-c++-mod.md:1-91](), [UE4SS/include/GUI/GUI.hpp:231-251](), [UE4SS/src/GUI/GUI.cpp:80-129]()

---

# Page: Using the Lua Debugger

# Using the Lua Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/GUI/GLFW3_OpenGL3.hpp](UE4SS/include/GUI/GLFW3_OpenGL3.hpp)
- [UE4SS/include/GUI/GUI.hpp](UE4SS/include/GUI/GUI.hpp)
- [UE4SS/include/GUI/LuaDebugger.hpp](UE4SS/include/GUI/LuaDebugger.hpp)
- [UE4SS/include/GUI/Windows.hpp](UE4SS/include/GUI/Windows.hpp)
- [UE4SS/src/GUI/GLFW3_OpenGL3.cpp](UE4SS/src/GUI/GLFW3_OpenGL3.cpp)
- [UE4SS/src/GUI/GUI.cpp](UE4SS/src/GUI/GUI.cpp)
- [UE4SS/src/GUI/LuaDebugger.cpp](UE4SS/src/GUI/LuaDebugger.cpp)
- [UE4SS/src/GUI/Windows.cpp](UE4SS/src/GUI/Windows.cpp)

</details>



The Lua Debugger provides IDE-like debugging capabilities for Lua mods, including breakpoints, step execution, variable inspection, and a REPL console. This page covers the architecture, workflow, and implementation details for debugging Lua scripts during mod development using UE4SS.

For information about Lua mod structure and lifecycle, see [Creating Your First Lua Mod](). For Blueprint debugging, see [Using the Kismet Debugger]().

---

## Overview

The Lua Debugger tracks all Lua states created by the modding system (`RC::LuaDebugger::m_lua_states`) and provides runtime debugging tools through the UE4SS GUI. The debugger operates on multiple Lua states simultaneously (main, hook, and async states for each mod) and captures execution context at breakpoints and errors.

**Key capabilities:**
- Conditional breakpoints with hit count tracking
- Step debugging (into, over, out)
- Call stack inspection with local variables (`RC::GUI::LuaStackFrame`)
- Global variable browsing and table expansion (`RC::GUI::LuaValueNode`)
- REPL for live code evaluation (`RC::GUI::ReplHistoryEntry`)
- Error history with automatic pause-on-error (`RC::GUI::LuaErrorRecord`)
- Script editing with hot reload integration (`RC::GUI::LuaScriptFile`)

Sources: [UE4SS/include/GUI/LuaDebugger.hpp:133-219](), [UE4SS/src/GUI/LuaDebugger.cpp:154-170]()

---

## Enabling Debug Mode

### Per-Mod Activation

Debug hooks must be enabled for each mod individually to avoid performance overhead on mods that do not need debugging.

**To enable debugging for a mod:**

1. Open the UE4SS GUI (typically with the tilde key `~`)
2. Navigate to the **Lua Debugger** tab
3. In the **Mods** sub-tab, locate your mod in the list
4. Click **Enable Debugging** for the target mod

This invokes `install_debug_hook(lua_State*)` [UE4SS/src/GUI/LuaDebugger.cpp:1277-1305](), which calls `lua_sethook` with mask `LUA_MASKCALL | LUA_MASKLINE | LUA_MASKRET` for all Lua states associated with that mod. The debugger persists this preference in `m_debug_enabled_mods` and automatically restores the debug hook when the mod is restarted via `register_lua_state` [UE4SS/src/GUI/LuaDebugger.cpp:183-200]().

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:1277-1305](), [UE4SS/src/GUI/LuaDebugger.cpp:183-200]()

### Debug Hook Architecture

Title: Lua Debugger Hook and Pause Flow Bridge
```mermaid
graph TB
    subgraph "LuaVMExecutionSpace"
        Script["LuaScript<br/>main.lua"]
        VMExec["LuaVM<br/>BytecodeExecution"]
        Hook["lua_sethook<br/>LUA_MASKCALL | LUA_MASKLINE | LUA_MASKRET"]
    end
    
    subgraph "LuaDebuggerClassSpace"
        DHook["debug_hook<br/>(lua_State*, lua_Debug*)"]
        CheckBP["check_breakpoint<br/>EvaluateConditions"]
        Pause["wait_for_continue<br/>std::condition_variable"]
        Cache["CaptureStackState<br/>get_stack_frames_with_locals"]
    end
    
    subgraph "GUISystemSpace"
        Render["render_debug_view<br/>DisplayState"]
        Controls["DebugControls<br/>Step / Continue"]
        Inspect["VariableInspection<br/>Locals / Globals"]
    end
    
    Script --> VMExec
    VMExec -->|"EveryLineOrCallOrReturn"| Hook
    Hook --> DHook
    DHook --> CheckBP
    CheckBP -->|"BreakpointHit"| Cache
    Cache --> Pause
    Pause --> Render
    Render --> Inspect
    Controls -->|"m_continue_requested.store(true)"| Pause
    Pause -->|"m_pause_cv.notify_all()"| VMExec
```

The static callback `debug_hook(lua_State* L, lua_Debug* ar)` is registered via `install_debug_hook` and invoked by Lua's debug system on every line, call, and return event.

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:1161-1275](), [UE4SS/src/GUI/LuaDebugger.cpp:1277-1305]()

---

## Setting Breakpoints

### Creating Breakpoints

Breakpoints can be set in three ways:

1. **Via Debug View**: When viewing a script in the Debug tab, click in the line number gutter to toggle a breakpoint.
2. **Programmatically**: Call `add_breakpoint(source_path, line_number, condition)`.
3. **During Pause**: Set breakpoints while execution is paused at another breakpoint.

**Breakpoint Structure (`RC::GUI::LuaBreakpoint`):**

| Field | Type | Description |
|-------|------|-------------|
| `source_file` | `std::string` | Full path to script file |
| `line` | `int` | Line number (1-indexed) |
| `enabled` | `bool` | Whether breakpoint is active |
| `condition` | `std::string` | Optional Lua expression |
| `hit_count` | `int` | Number of times hit |

Sources: [UE4SS/include/GUI/LuaDebugger.hpp:84-91](), [UE4SS/src/GUI/LuaDebugger.cpp:1039-1092]()

### Conditional Breakpoints

Conditional breakpoints evaluate a Lua expression when the line is reached. Execution only pauses if the condition evaluates to `true`.

**Example conditions:**
```lua
-- Break when variable exceeds threshold
player_health < 50

-- Break on specific object
self:GetName() == "BP_MyActor_C"
```

The condition is evaluated in the context of the current stack frame, with access to all local variables visible at that line.

**Implementation:** The condition string is passed to `check_breakpoint`, which uses `luaL_loadstring` and `lua_pcall` to evaluate it in the paused state's context.

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:1161-1230]()

### Breakpoint Management

Title: Breakpoint Management and Evaluation Pipeline
```mermaid
graph LR
    subgraph "BreakpointStorage"
        Vec["std::vector<LuaBreakpoint><br/>m_breakpoints"]
        Mutex["std::mutex<br/>m_breakpoints_mutex"]
    end
    
    subgraph "ManagementOperations"
        Add["add_breakpoint"]
        Remove["remove_breakpoint"]
        Toggle["toggle_breakpoint"]
        Clear["clear_all_breakpoints"]
    end
    
    subgraph "QueryOperations"
        Has["has_breakpoint<br/>(source, line)"]
        Check["check_breakpoint<br/>(lua_State*, lua_Debug*)"]
    end
    
    Add --> Vec
    Remove --> Vec
    Toggle --> Vec
    Clear --> Vec
    
    Vec --> Has
    Vec --> Check
    
    Mutex -.->|"Protects"| Vec
    
    Check -->|"MatchFound"| Eval["EvaluateCondition"]
    Eval -->|"TrueOrEmpty"| Hit["PauseExecution"]
    Eval -->|"False"| Continue["Continue"]
```

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:1039-1112](), [UE4SS/src/GUI/LuaDebugger.cpp:1161-1230]()

---

## Step Debugging

### Execution Controls

When execution is paused at a breakpoint, use these controls to navigate through code:

| Control | Action | Stack Depth Behavior |
|---------|--------|---------------------|
| **Continue** (`F5`) | Resume normal execution until next breakpoint | N/A |
| **Step Into** (`F11`) | Execute next line, entering function calls | Any depth |
| **Step Over** (`F10`) | Execute next line, skipping over function calls | Same depth or shallower |
| **Step Out** (`Shift+F11`) | Continue until current function returns | Shallower than start |

**Control State Variables (`RC::GUI::LuaDebugger`):**

```cpp
std::atomic<bool> m_continue_requested
std::atomic<bool> m_step_requested
std::atomic<bool> m_step_over_requested  
std::atomic<bool> m_step_out_requested
int m_step_start_depth  // Captured at step-over/step-out start
```

Sources: [UE4SS/include/GUI/LuaDebugger.hpp:162-172](), [UE4SS/src/GUI/LuaDebugger.cpp:1114-1148]()

### Step Execution Implementation

The debug hook (`debug_hook`) evaluates stepping conditions on every line:

Title: Debug Hook Stepping Logic
```mermaid
graph TD
    Entry["debug_hook called<br/>(LUA_MASKLINE)"]
    CheckPause["Is execution paused?"]
    CheckStep["Check step conditions"]
    
    StepInto["m_step_requested?"]
    StepOver["m_step_over_requested?<br/>depth <= m_step_start_depth?"]
    StepOut["m_step_out_requested?<br/>depth < m_step_start_depth?"]
    Continue["m_continue_requested?<br/>No breakpoint hit?"]
    
    PauseExec["Pause execution<br/>wait_for_continue()"]
    Resume["Return to Lua VM"]
    
    Entry --> CheckPause
    CheckPause -->|"No"| CheckStep
    CheckPause -->|"Yes"| Resume
    
    CheckStep --> StepInto
    StepInto -->|"Yes"| PauseExec
    StepInto -->|"No"| StepOver
    StepOver -->|"Yes"| PauseExec
    StepOver -->|"No"| StepOut
    StepOut -->|"Yes"| PauseExec
    StepOut -->|"No"| Continue
    Continue -->|"Continue"| Resume
    Continue -->|"Breakpoint"| PauseExec
    
    PauseExec --> Resume
```

The call depth is calculated using `get_call_depth`, which iterates the stack with `lua_getstack` until it returns false. Step-over and step-out operations compare the current depth to `m_step_start_depth` to determine whether to pause.

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:1231-1275](), [UE4SS/src/GUI/LuaDebugger.cpp:1150-1159]()

### Pause Mechanism

When a pause condition is met, the debug hook calls `wait_for_continue`:

```cpp
auto LuaDebugger::wait_for_continue() -> void
{
    std::unique_lock<std::mutex> lock(m_pause_mutex);
    m_pause_cv.wait(lock, [this] {
        return m_continue_requested.load() || 
               m_step_requested.load() || 
               m_step_over_requested.load() || 
               m_step_out_requested.load();
    });
}
```

This blocks the Lua execution thread until the GUI thread signals one of the control atomics and calls `m_pause_cv.notify_all()`.

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:1307-1319]()

---

## Inspecting Variables

### Call Stack View

When paused, the **Call Stack** panel displays all active stack frames from the current execution point back to the entry point:

Title: Call Stack and Local Variables Structure
```mermaid
graph TB
    subgraph "LuaStackFrameHierarchy"
        Frame0["Frame 0 (Current)<br/>function_name: process_input<br/>source: input_handler.lua<br/>current_line: 42"]
        Frame1["Frame 1<br/>function_name: on_key_press<br/>source: main.lua<br/>current_line: 156"]
    end
    
    subgraph "LocalVariablesFrame0"
        Local1["key_code: number = 70"]
        Local2["player: UObject<br/>Default__BP_Player_C"]
    end
    
    Frame0 --> Local1
    Frame0 --> Local2
    
    Frame0 -.->|"CalledBy"| Frame1
```

Each frame is represented by `RC::GUI::LuaStackFrame`:

| Field | Source | Description |
|-------|--------|-------------|
| `function_name` | `lua_Debug.name` | Function identifier or "(anonymous)" |
| `source` | `lua_Debug.source` | Source file path (@ prefix stripped) |
| `current_line` | `lua_Debug.currentline` | Current execution line |
| `locals` | `lua_getlocal` iteration | Vector of local variables |

Sources: [UE4SS/include/GUI/LuaDebugger.hpp:60-68](), [UE4SS/src/GUI/LuaDebugger.cpp:353-408]()

### Local Variables

Local variables are extracted using `lua_getlocal` for each stack frame. The `format_stack_value_safe` helper function provides rich representations for UE4SS types:

- **UObject types**: Shows `GetFullName()` via `RC::Unreal::UObject` through `LuaType::UObject::get_remote_cpp_object()`.
- **Property types**: Shows class name and property name via `LuaType::XProperty`.
- **FName/FText/FString**: Shows string content.
- **TArray**: Shows element count via `arr->Num()`.

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:44-124](), [UE4SS/src/GUI/LuaDebugger.cpp:411-561]()

### Global Variables

The **Globals** tab displays all global variables in the current Lua state's global table:

Title: Global Variable Inspection Flow
```mermaid
graph LR
    subgraph "GlobalTableAccess"
        State["lua_State* L"]
        Push["lua_pushglobaltable(L)"]
        Iterate["lua_next iteration"]
    end
    
    subgraph "Filtering"
        Filter["m_globals_filter<br/>StringSearch"]
    end
    
    subgraph "CachedResults"
        Cache["m_globals_tree<br/>std::vector<LuaValueNode>"]
        Render["RenderInGUIThread"]
    end
    
    State --> Push
    Push --> Iterate
    Iterate --> Filter
    Filter --> Cache
    Cache --> Render
```

Globals are captured on the Lua thread when `request_globals_refresh` is called, then the cached results are rendered in the GUI thread. Table expansion is tracked in `m_expanded_paths`, and children are fetched using `get_table_children` up to `MAX_TABLE_DEPTH` (10 levels).

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:816-890](), [UE4SS/src/GUI/LuaDebugger.cpp:892-1017]()

---

## REPL Console

The **REPL** (Read-Eval-Print Loop) tab allows executing arbitrary Lua code in the context of the paused state.

Title: REPL Execution Lifecycle
```mermaid
graph TB
    Input["UserInput<br/>m_repl_input"]
    Submit["ExecuteButtonClicked"]
    
    CheckState["IsStatePaused?"]
    Queue["QueueForExecution<br/>m_repl_pending = true"]
    
    Hook["debug_hook detects<br/>m_repl_pending"]
    Eval["luaL_loadstring<br/>lua_pcall"]
    Capture["CaptureResultsOrErrors"]
    
    Store["AddToReplHistory<br/>ReplHistoryEntry"]
    Display["RenderInOutputPanel"]
    
    Input --> Submit
    Submit --> CheckState
    CheckState -->|"Yes"| Queue
    CheckState -->|"No"| Error["ShowError:<br/>MustBePaused"]
    
    Queue --> Hook
    Hook --> Eval
    Eval -->|"Success"| Capture
    Eval -->|"Error"| Capture
    Capture --> Store
    Store --> Display
```

The REPL can only execute when the debugger is paused because it requires direct access to the Lua state. History is limited to `MAX_REPL_HISTORY` (100) entries.

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:2029-2094](), [UE4SS/include/GUI/LuaDebugger.hpp:138]()

---

## Error History

### Automatic Error Capture

The debugger registers an error callback with `LuaMadeSimple` to capture all Lua errors. `RC::LuaMadeSimple::pcall_error_handler` generates the traceback before the stack unwinds.

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:146-152](), [deps/first/LuaMadeSimple/src/LuaMadeSimple.cpp:53-68]()

### Error Record Structure

Title: Lua Error Context Capture
```mermaid
graph TB
    subgraph "LuaErrorRecord"
        Time["timestamp"]
        Mod["mod_name"]
        Msg["error_message"]
        TB["traceback"]
    end
    
    subgraph "StructuredCallStack"
        F0["Frame 0: calculate_damage"]
        F1["Frame 1: on_hit"]
    end
    
    subgraph "StackSnapshot"
        S1["[1] nil"]
        S2["[2] UObject: BP_Enemy_C"]
    end
    
    Time --> History["m_error_history"]
    Mod --> History
    Msg --> History
    TB --> History
    F0 --> History
    S1 --> History
```

Sources: [UE4SS/include/GUI/LuaDebugger.hpp:112-120](), [UE4SS/src/GUI/LuaDebugger.cpp:220-241]()

### Pause on Error

Enable **Pause on Error** in the Errors tab to automatically enter debug mode when an error occurs. This pauses execution at the point of error, allowing inspection of the exact state that caused the failure.

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:243-260]()

---

## Architecture Overview

Title: System Component Interaction Bridge
```mermaid
graph TB
    subgraph "LuaModInstanceSpace"
        MainState["MainLuaState"]
        HookState["HookLuaState"]
        AsyncState["AsyncLuaState"]
    end
    
    subgraph "LuaDebuggerClassSpace"
        StateReg["StateRegistry<br/>m_lua_states"]
        BP["Breakpoints<br/>m_breakpoints"]
        Errors["ErrorHistory<br/>m_error_history"]
        Cache["CachedState<br/>m_paused_stack_frames"]
    end
    
    subgraph "LuaMadeSimpleBridgeSpace"
        ErrCB["ErrorCallback<br/>register_error_callback"]
        Hook["DebugHook<br/>lua_sethook"]
    end
    
    subgraph "GUISystemSpace"
        Tabs["DebuggerTabs"]
        Views["StackGlobalsReplViews"]
    end
    
    MainState -->|"register_lua_state"| StateReg
    MainState -->|"Errors"| ErrCB
    ErrCB -->|"lua_error_callback"| Errors
    
    StateReg -->|"install_debug_hook"| Hook
    Hook -->|"debug_hook callback"| BP
    BP -->|"PauseExecution"| Cache
    
    Cache --> Views
    Tabs --> Views
```

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:154-170](), [UE4SS/src/GUI/LuaDebugger.cpp:183-200](), [deps/first/LuaMadeSimple/src/LuaMadeSimple.cpp:25-49]()

---

# Page: Using the Kismet Debugger

# Using the Kismet Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/Mods/BPML_GenericFunctions/Scripts/main.lua](assets/Mods/BPML_GenericFunctions/Scripts/main.lua)
- [assets/Mods/BPModLoaderMod/Scripts/main.lua](assets/Mods/BPModLoaderMod/Scripts/main.lua)
- [assets/Mods/mods.txt](assets/Mods/mods.txt)
- [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp](cppmods/KismetDebuggerMod/include/KismetDebugger.hpp)
- [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp](cppmods/KismetDebuggerMod/src/KismetDebugger.cpp)
- [cppmods/KismetDebuggerMod/src/dllmain.cpp](cppmods/KismetDebuggerMod/src/dllmain.cpp)
- [cppmods/KismetDebuggerMod/xmake.lua](cppmods/KismetDebuggerMod/xmake.lua)
- [cppmods/xmake.lua](cppmods/xmake.lua)

</details>



This guide explains how to use the Kismet Debugger to debug Blueprint/Kismet bytecode execution at runtime. The Kismet Debugger allows you to set breakpoints, pause execution, step through bytecode instructions, inspect call stacks, and examine local variables in Blueprint functions.

For information about debugging Lua mods, see [Using the Lua Debugger](). For general Blueprint mod loading, see [Blueprint Mod Loader]().

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:1-1437](), [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:1-127]()

## Overview

The Kismet Debugger is a C++ mod that provides a GUI-based debugger for Unreal Engine's Kismet bytecode (the compiled form of Blueprint scripts). It works by hooking the `GNatives_Internal` array, which contains function pointers for all Kismet expression handlers. When execution reaches a breakpoint or is manually paused, the debugger captures the execution context and displays the disassembled bytecode, allowing you to inspect and control script execution.

**Key Features:**
- Set breakpoints on any bytecode instruction [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:143-156]()
- Pause and resume script execution [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:52-71]()
- Step through bytecode instruction-by-instruction [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:63-70]()
- View complete call stack with frame navigation [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:401-418]()
- Inspect local variables and their values [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:429-458]()
- Navigate between functions with history [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:63-66]()
- Persistent breakpoints saved across sessions [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:110-118]()

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:36-87](), [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:1-127]()

## Accessing the Kismet Debugger

The Kismet Debugger is implemented as a C++ mod that registers a GUI tab. To access it:

1. Ensure the `KismetDebuggerMod` is built and loaded (check `assets/Mods/mods.txt` if needed) [assets/Mods/mods.txt:1-15]()
2. Open the UE4SS GUI (default: `F10` or `Insert` key)
3. Navigate to the "Kismet Debugger" tab [cppmods/KismetDebuggerMod/src/dllmain.cpp:21-25]()

The debugger interface will display with controls on the left and the bytecode disassembly view on the right.

Sources: [cppmods/KismetDebuggerMod/src/dllmain.cpp:8-25](), [assets/Mods/mods.txt:1-15]()

## Kismet Debugger Architecture

```mermaid
graph TB
    subgraph "Game Process Space"
        UE["Unreal Engine"]
        GNatives["GNatives_Internal[]"]
        FFrame["FFrame"]
        UFunc["UFunction"]
    end
    
    subgraph "KismetDebuggerMod Entity Space"
        KDMod["KismetDebuggerMod"]
        Debugger["RC::GUI::KismetDebuggerMod::Debugger"]
        BPStore["RC::GUI::KismetDebuggerMod::BreakpointStore"]
        ScriptCtx["RC::GUI::KismetDebuggerMod::ScriptRenderContext"]
    end
    
    subgraph "Hook System"
        HookOriginal["GNativesOriginal[]"]
        HookWrapper["hook_expr"]
        HookInternal["hook_expr_internal"]
    end
    
    subgraph "Persistent Storage"
        JSON["breakpoints.json"]
    end
    
    subgraph "Execution State"
        PausedCtx["PausedContext"]
        Mutex["context_mutex"]
    end
    
    UE --> GNatives
    GNatives --> UFunc
    UFunc --> FFrame
    
    KDMod --> Debugger
    Debugger --> BPStore
    Debugger --> ScriptCtx
    
    Debugger -->|"hook_all"| HookWrapper
    HookWrapper --> HookOriginal
    HookWrapper --> HookInternal
    
    HookInternal -->|"check"| BPStore
    HookInternal -->|"pause"| PausedCtx
    HookInternal -->|"protect"| Mutex
    HookInternal -->|"call"| HookOriginal
    
    HookOriginal --> GNatives
    
    BPStore -->|"load/save"| JSON
    
    ScriptCtx -->|"read"| UFunc
    ScriptCtx -->|"check"| BPStore
    ScriptCtx -->|"render"| PausedCtx
```
**Diagram: Kismet Debugger Hook Architecture**

This diagram bridges natural language concepts to code entities by showing how the `RC::GUI::KismetDebuggerMod::Debugger` coordinates with `BreakpointStore` and hooks `GNatives_Internal` via `hook_expr_internal`.

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:36-87](), [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:16-42]()

## Enabling and Disabling the Debugger

The debugger must be explicitly enabled before it will intercept bytecode execution.

### Enable Button

Click the **"enable"** button at the top of the interface. This triggers the following sequence:

1. Loads persistent breakpoints from `breakpoints.json` via `BreakpointStore::load`. [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:96-109]()
2. Calls `hook_all<EExprToken::EX_Max>()` to install hooks on all `GNatives_Internal` entries. [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:81-86]()
3. Sets `is_hooked = true` to indicate the debugger is active. [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:37]()

```mermaid
sequenceDiagram
    participant User
    participant Debugger as RC::GUI::KismetDebuggerMod::Debugger
    participant BPStore as RC::GUI::KismetDebuggerMod::BreakpointStore
    participant Hooks as hook_all<N>
    participant GNatives as GNatives_Internal
    
    User->>Debugger: Click enable
    Debugger->>BPStore: load(m_save_path)
    BPStore-->>Debugger: breakpoints loaded
    
    alt GNatives_Internal != nullptr
        Debugger->>Hooks: hook_all<EX_Max>()
        loop For each expression type
            Hooks->>Hooks: GNativesOriginal[N] = GNatives[N]
            Hooks->>GNatives: GNatives[N] = hook_expr<N>
        end
        Hooks-->>Debugger: hooks installed
        Debugger->>Debugger: is_hooked = true
    else GNatives_Internal == nullptr
        Debugger->>User: Error: GNatives not found
    end
```
**Diagram: Debugger Enable Sequence**

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:36-87](), [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:96-109]()

### Disable Button

Click **"disable"** to stop intercepting bytecode execution. This:

1. Restores all original handlers from `GNativesOriginal[]` back to `GNatives_Internal[]`. [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:284-293]()
2. Sets `is_hooked = false`.
3. Clears any pause state (`should_pause = false`, `should_next = false`). [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:39-40]()

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:39-40](), [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:284-293]()

## Interface Layout

The Kismet Debugger interface is split into two main sections:

| Section | Width | Description |
|---------|-------|-------------|
| **Left Pane** | `m_split_left` (default 400px) | Controls, execution state, call stack, and local variables [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:70]() |
| **Right Pane** | `m_split_right` (remainder) | Navigation bar and bytecode disassembly view [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:69]() |

The split can be adjusted by dragging the splitter bar between the panes.

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:364-479](), [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:68-70]()

## Setting and Managing Breakpoints

Breakpoints are set by clicking on line numbers in the disassembly view. Each bytecode instruction has a line number displayed on the left.

### Adding a Breakpoint

1. Navigate to the desired `UFunction`.
2. Click on the line number (index) where you want to break. [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:886-896]()
3. The line number will highlight to indicate the breakpoint is set.
4. The breakpoint is immediately saved to `breakpoints.json` via `BreakpointStore::save()`. [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:110-118]()

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:110-118](), [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:143-156](), [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:886-896]()

### Breakpoint Storage

Breakpoints are persisted using the `glaze` JSON library. The `BreakpointStore` maintains two maps:
- `m_breakpoints_by_function`: `std::unordered_map<UFunction*, std::shared_ptr<FunctionBreakpoints>>` [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:40]()
- `m_breakpoints_by_name`: `std::unordered_map<StringType, std::shared_ptr<FunctionBreakpoints>>` [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:41]()

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:90-221](), [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:23-42]()

## Debugging Controls

When the debugger is enabled, you can control execution using the following:

| Button | State | Action |
|--------|-------|--------|
| **pause** | Running | Sets `should_pause = true` [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:39]() |
| **continue** | Paused | Sets `should_pause = false` |
| **next** | Paused | Sets `should_next = true` [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:40]() |

### Pause Mechanism

When `should_pause` is true or a breakpoint is hit, the `hook_expr_internal()` function enters a spin loop, effectively halting the game thread's execution of that script while allowing the GUI thread to continue rendering.

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:46-74]()

### Step (Next) Operation

The "next" button implements single-step debugging by temporarily breaking the spin loop in `hook_expr_internal` to allow exactly one expression to execute before re-entering the loop.

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:63-70]()

## Inspecting Execution State

### Call Stack Inspection

The debugger walks the `FFrame` linked list via `PreviousFrame()` pointers to reconstruct the call stack of the paused thread.

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:401-418]()

### Local Variables

Local variables are inspected using `TFieldRange<FProperty>` on the current `UFunction`. Values are extracted via `ExportTextItem()`.

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:322-345](), [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:429-458]()

## Navigation

### Function Search

The navigation bar uses `UObjectGlobals::ForEachUObject()` to scan all loaded `UFunction` objects for matches against user input.

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:522-584]()

### Navigation History

The debugger maintains a history of visited functions in `m_nav_history`, allowing users to jump back and forth between different scripts.

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:494-609](), [cppmods/KismetDebuggerMod/include/KismetDebugger.hpp:62-66]()

## Bytecode Disassembly View

The `ScriptRenderContext` class provides the disassembly logic.

### Rendering Process

It reads the `UFunction::GetScript()` data and recursively renders sub-expressions with indentation.

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:822-840](), [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:875-1437]()

### Active Instruction Highlighting

The current instruction is highlighted by comparing the current script offset to the `FFrame::Code` pointer.

Sources: [cppmods/KismetDebuggerMod/src/KismetDebugger.cpp:877-908]()

---

# Page: Working with Delayed Actions

# Working With Delayed Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/Mod/LuaMod.hpp](UE4SS/include/Mod/LuaMod.hpp)
- [UE4SS/src/LuaType/LuaFName.cpp](UE4SS/src/LuaType/LuaFName.cpp)
- [UE4SS/src/LuaType/LuaModRef.cpp](UE4SS/src/LuaType/LuaModRef.cpp)
- [UE4SS/src/Mod/LuaMod.cpp](UE4SS/src/Mod/LuaMod.cpp)
- [assets/Changelog.md](assets/Changelog.md)
- [assets/Mods/shared/Types.lua](assets/Mods/shared/Types.lua)
- [docs/lua-api/classes/mod.md](docs/lua-api/classes/mod.md)
- [docs/lua-api/global-functions/delayedactions.md](docs/lua-api/global-functions/delayedactions.md)
- [docs/lua-api/global-functions/executeasync.md](docs/lua-api/global-functions/executeasync.md)
- [docs/lua-api/global-functions/executeingamethread.md](docs/lua-api/global-functions/executeingamethread.md)
- [docs/lua-api/global-functions/loopasync.md](docs/lua-api/global-functions/loopasync.md)
- [docs/lua-api/table-definitions/egamethreadmethod.md](docs/lua-api/table-definitions/egamethreadmethod.md)
- [docs/upgrade-guide.md](docs/upgrade-guide.md)

</details>



This tutorial and technical guide covers the delayed action system in UE4SS, including `ExecuteWithDelay`, `LoopAsync`, game thread execution methods, and the underlying C++ data structures.

## Purpose and Scope

The Delayed Actions system provides timers and deferred execution mechanisms for Lua mods. It mirrors Unreal Engine's native timer and tick infrastructure while safely bridging asynchronous or deferred work back to the game thread where `UObject` manipulation is safe.

Sources: [UE4SS/include/Mod/LuaMod.hpp:68-84](), [docs/lua-api/global-functions/executeingamethread.md:1-6]()

---

## System Overview

The delayed action system manages tasks within `LuaMod` instances [UE4SS/include/Mod/LuaMod.hpp:68-84](). Actions are ticked during engine hooks such as `ProcessEvent` or `EngineTick` [docs/lua-api/global-functions/executeingamethread.md:3-4]().

- **Game Thread Safety**: All callbacks execute on the game thread.
- **Handles**: Actions return unique integer handles for state management, pausing, unpausing, and cancellation.
- **Mod Ownership**: Actions are tied to the mod context.
- **Timing Support**: Supports both time-based (milliseconds) and frame-based delays [UE4SS/include/Mod/LuaMod.hpp:77-79]().

Sources: [UE4SS/include/Mod/LuaMod.hpp:68-84](), [docs/lua-api/global-functions/executeingamethread.md:1-6]()

### Architecture Diagram

```mermaid
graph TB
    subgraph "Lua Mod"
        ModScript["Mod Script<br/>(main.lua)"]
        Callback["Lua Callback Function"]
    end
    
    subgraph "UE4SS C++ Backend"
        LuaMod["LuaMod Class<br/>[UE4SS/include/Mod/LuaMod.hpp]()"]
        ActionStore["m_delayed_game_thread_actions<br/>[UE4SS/include/Mod/LuaMod.hpp]()"]
        HandleGen["m_next_delayed_action_handle<br/>[UE4SS/include/Mod/LuaMod.hpp]()"]
    end
    
    subgraph "Game Thread Hooks"
        ProcessEvent["ProcessEvent Hook"]
        EngineTick["EngineTick Hook"]
    end
    
    ModScript -->|"registers callback"| LuaMod
    LuaMod -->|"assigns handle"| HandleGen
    LuaMod -->|"stores action"| ActionStore
    
    ProcessEvent -->|"ticks actions"| ActionStore
    EngineTick -->|"ticks actions"| ActionStore
    
    ActionStore -->|"executes when ready"| Callback
```

Sources: [UE4SS/include/Mod/LuaMod.hpp:68-86](), [docs/lua-api/global-functions/executeingamethread.md:1-6]()

### Code Entity Mapping

```mermaid
classDiagram
    class LuaMod {
        +std::vector~DelayedGameThreadAction~ m_delayed_game_thread_actions
        +int64_t m_next_delayed_action_handle
    }
    
    class DelayedGameThreadAction {
        +const LuaMadeSimple::Lua* lua
        +int32_t lua_action_function_ref
        +int32_t lua_action_thread_ref
        +GameThreadExecutionMethod method
        +DelayedActionStatus status
        +std::chrono::steady_clock::time_point execute_at
        +int64_t time_remaining_ms
        +int64_t frames_remaining
        +int64_t delay_ms
        +int64_t delay_frames
        +int64_t handle
        +bool is_retriggerable
        +bool is_looping
        +bool pause_after_execution
    }
    
    class DelayedActionStatus {
        <<enumeration>>
        Pending
        Active
        Paused
        Executing
        PendingRemoval
    }
    
    LuaMod --> DelayedGameThreadAction : manages
    DelayedGameThreadAction --> DelayedActionStatus : has status
```

Sources: [UE4SS/include/Mod/LuaMod.hpp:58-86]()

---

## Basic Usage Patterns

### Simple Delayed Execution

Execute code after a millisecond delay:

```lua
local handle = ExecuteInGameThreadWithDelay(2000, function()
    print("2 seconds have passed!\n")
end)
```

Cancel an action before execution:

```lua
local handle = ExecuteInGameThreadWithDelay(5000, function()
    print("This will not print if cancelled\n")
end)

if CancelDelayedAction(handle) then
    print("Action cancelled successfully\n")
end
```

Sources: [docs/lua-api/global-functions/delayedactions.md]()

### Repeating Timers

Use `LoopInGameThreadWithDelay` for periodic tasks:

```lua
local loopHandle = LoopInGameThreadWithDelay(1000, function()
    print("One second tick\n")
end)

-- Stop the loop later
CancelDelayedAction(loopHandle)
```

Sources: [docs/lua-api/global-functions/delayedactions.md]()

### Frame-Based Delays

Frame-based synchronization requires `EngineTick`:

```lua
if EngineTickAvailable then
    ExecuteInGameThreadAfterFrames(60, function()
        print("60 frames have passed!\n")
    end)
    
    local frameLoop = LoopInGameThreadAfterFrames(10, function()
        print("10-frame tick\n")
    end)
end
```

Sources: [docs/lua-api/global-functions/delayedactions.md](), [docs/lua-api/global-functions/executeingamethread.md:39-41]()

---

## Advanced Patterns

### Debouncing with Retriggerable Delays

```lua
local debounceHandle = MakeActionHandle()

local function OnSomethingChanged()
    RetriggerableExecuteInGameThreadWithDelay(debounceHandle, 500, function()
        print("Activity stopped for 500ms, processing...\n")
    end)
end
```

Sources: [docs/lua-api/global-functions/delayedactions.md]()

### Pause and Resume

```lua
local handle = ExecuteInGameThreadWithDelay(10000, function()
    print("10 seconds elapsed!\n")
end)

PauseDelayedAction(handle)
UnpauseDelayedAction(handle)
```

Sources: [docs/lua-api/global-functions/delayedactions.md]()

---

## Execution Methods

Timing can be driven by either `ProcessEvent` or `EngineTick` hooks.

| Method | Frequency | Context |
|--------|-----------|----------|
| `ProcessEvent` | Multiple times per frame | Triggered during `UObject` event calls [docs/lua-api/global-functions/executeingamethread.md:46-46]() |
| `EngineTick` | Once per frame | Triggered by the main engine loop [docs/lua-api/global-functions/executeingamethread.md:46-46]() |

Sources: [docs/lua-api/global-functions/executeingamethread.md:42-46](), [docs/lua-api/table-definitions/egamethreadmethod.md:1-10]()

---

## Migration from Deprecated Functions

`ExecuteAsync` and `LoopAsync` are deprecated in favor of `ExecuteInGameThreadWithDelay` and `LoopInGameThreadWithDelay`.

```lua
-- OLD (deprecated)
ExecuteAsync(function() ... end)
LoopAsync(1000, function() ... end)

-- NEW (recommended)
local handle1 = ExecuteInGameThreadWithDelay(0, function() ... end)
local handle2 = LoopInGameThreadWithDelay(1000, function() ... end)
```

Sources: [docs/lua-api/global-functions/executeasync.md:1-5](), [docs/lua-api/global-functions/loopasync.md:1-5]()

---

## Common Pitfalls

- **Losing Handle References**: Untracked handles cannot be explicitly cancelled or paused.
- **Missing Hooks**: Frame-based delays require `EngineTickAvailable` to be true [docs/lua-api/global-functions/executeingamethread.md:39-41]().
- **Blocking Operations**: Callbacks run on the game thread; avoid long-running or blocking loops inside timer callbacks [docs/lua-api/global-functions/executeingamethread.md:3-5]().

Sources: [docs/lua-api/global-functions/delayedactions.md](), [docs/lua-api/global-functions/executeingamethread.md:3-5](), [docs/lua-api/global-functions/executeingamethread.md:39-41]()

---

# Page: Advanced Topics and Troubleshooting

# Advanced Topics and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/CustomGameConfigs/Readme.md](assets/CustomGameConfigs/Readme.md)
- [docs/custom-game-configs.md](docs/custom-game-configs.md)
- [docs/guides/fixing-compatibility-problems-advanced.md](docs/guides/fixing-compatibility-problems-advanced.md)
- [docs/guides/fixing-compatibility-problems.md](docs/guides/fixing-compatibility-problems.md)
- [docs/guides/generating-uht-compatible-headers.md](docs/guides/generating-uht-compatible-headers.md)
- [docs/lua-api/classes/ftext.md](docs/lua-api/classes/ftext.md)
- [docs/lua-api/examples.md](docs/lua-api/examples.md)
- [docs/lua-api/global-functions/ftext.md](docs/lua-api/global-functions/ftext.md)
- [docs/lua-api/global-functions/notifyonnewobject.md](docs/lua-api/global-functions/notifyonnewobject.md)

</details>



## Purpose and Scope

This section covers advanced usage scenarios, diagnostic techniques, and solutions for common problems encountered when working with UE4SS. It addresses compatibility issues across different Unreal Engine versions, custom game configurations, pattern scanning failures, performance optimization, and build-related problems.

For basic installation instructions, see [Installation and Quick Start](#2). For creating mods, see [Lua Modding System](#5.1) or [C++ Modding System](#5.2). For debugging your mods, see [Development and Debugging Tools](#6).

Sources: [docs/guides/fixing-compatibility-problems.md:1-23](), [assets/CustomGameConfigs/ReadMe.md:1-4]()

---

## Common Troubleshooting Workflow

When UE4SS fails to work correctly with a game, follow this diagnostic approach to isolate the issue:

```mermaid
flowchart TD
    Start["UE4SSProgram Initialization"]
    CheckLog["Check UE4SS.log in working directory"]
    
    AOBFail{"Log shows<br/>AOB scan failure?"}
    CacheFail{"Log shows<br/>cache issues?"}
    GUIFail{"GUI window<br/>blank/white?"}
    CrashStart{"Crashes on<br/>startup?"}
    
    FixAOB["See Fixing Compatibility Problems (#12.1)"]
    FixCache["Set UseCache = 0 or InvalidateCacheIfDLLDiffers = 1"]
    FixGUI["Set GraphicsAPI = dx11 in UE4SS-settings.ini"]
    FixCache2["Set bUseUObjectArrayCache = false in UE4SS-settings.ini"]
    
    CheckGameConfig{"Game has<br/>custom config?"}
    UseGameConfig["Copy custom config from assets/CustomGameConfigs/"]
    
    Start --> CheckLog
    CheckLog --> AOBFail
    AOBFail -->|Yes| FixAOB
    AOBFail -->|No| CacheFail
    CacheFail -->|Yes| FixCache
    CacheFail -->|No| GUIFail
    GUIFail -->|Yes| FixGUI
    GUIFail -->|No| CrashStart
    CrashStart -->|Yes| FixCache2
    CrashStart -->|No| CheckGameConfig
    CheckGameConfig -->|Yes| UseGameConfig
```

Sources: [assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini:34-58](), [docs/guides/fixing-compatibility-problems.md:27-35]()

---

## Fixing Compatibility Problems

If a game is not supported out-of-the-box, it usually results from missing Array of Bytes (AOB) signatures or engine modifications. Users can provide custom signatures via Lua scripts in the `UE4SS_Signatures` directory, implementing `Register` and `OnMatchFound` functions.

For details, see [Fixing Compatibility Problems](#12.1).

Sources: [docs/guides/fixing-compatibility-problems.md:25-55]()

---

## Advanced AOB and Pattern Matching Techniques

The internal pattern scanner uses advanced matching via patternsleuth to locate engine symbols at runtime. When standard signatures fail due to compiler optimizations or custom engine builds, custom AOB patterns and helper utilities like `DerefToInt32` or `LoadExport` can be employed within Lua signature files.

For details, see [Advanced AOB and Pattern Matching Techniques](#12.2).

Sources: [docs/guides/fixing-compatibility-problems.md:100-116](), [docs/guides/fixing-compatibility-problems-advanced.md:21-35]()

---

## Unreal Engine Version Compatibility Guide

UE4SS maintains compatibility across a wide range of Unreal Engine versions (from 4.12 up to 5.8). Differences in internal object structures, VTable layouts, and property flags are handled through version-specific layouts and the UVTD (Unreal VTable Dumper) pipeline.

For details, see [Unreal Engine Version Compatibility Guide](#12.3).

Sources: [docs/guides/generating-uht-compatible-headers.md:3-5](), [docs/custom-game-configs.md:6-8]()

---

## Custom Game Configurations

Certain titles alter the Unreal Engine runtime in ways that prevent standard initialization. Game-specific configurations located in `assets/CustomGameConfigs` provide targeted settings overrides, signature Lua files, and layout INIs for memory offsets.

For details, see [Custom Game Configurations](#12.4).

Sources: [assets/CustomGameConfigs/ReadMe.md:1-4](), [docs/custom-game-configs.md:6-21]()

---

## Performance Optimization and Profiling

Mod performance can be impacted by inefficient object iteration, frequent hooking, or excessive asset loading. UE4SS provides configuration safeguards such as `MaxMemoryUsageDuringAssetLoading` and integrations with profiling tools like Tracy and Superluminal to diagnose bottlenecks.

For details, see [Performance Optimization and Profiling](#12.5).

Sources: [docs/lua-api/global-functions/notifyonnewobject.md:47-50]()

---

# Page: Fixing Compatibility Problems

# Fixing Compatibility Problems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/CrashDumper.hpp](UE4SS/include/CrashDumper.hpp)
- [UE4SS/src/CrashDumper.cpp](UE4SS/src/CrashDumper.cpp)
- [assets/CustomGameConfigs/Readme.md](assets/CustomGameConfigs/Readme.md)
- [deps/first/DynamicOutput/include/DynamicOutput/OutputDevice.hpp](deps/first/DynamicOutput/include/DynamicOutput/OutputDevice.hpp)
- [deps/first/DynamicOutput/src/OutputDevice.cpp](deps/first/DynamicOutput/src/OutputDevice.cpp)
- [deps/first/Helpers/include/Helpers/Time.hpp](deps/first/Helpers/include/Helpers/Time.hpp)
- [deps/first/Helpers/src/Time.cpp](deps/first/Helpers/src/Time.cpp)
- [docs/custom-game-configs.md](docs/custom-game-configs.md)
- [docs/guides/fixing-compatibility-problems-advanced.md](docs/guides/fixing-compatibility-problems-advanced.md)
- [docs/guides/fixing-compatibility-problems.md](docs/guides/fixing-compatibility-problems.md)
- [docs/guides/generating-uht-compatible-headers.md](docs/guides/generating-uht-compatible-headers.md)
- [docs/lua-api/classes/ftext.md](docs/lua-api/classes/ftext.md)
- [docs/lua-api/examples.md](docs/lua-api/examples.md)
- [docs/lua-api/global-functions/ftext.md](docs/lua-api/global-functions/ftext.md)
- [docs/lua-api/global-functions/notifyonnewobject.md](docs/lua-api/global-functions/notifyonnewobject.md)

</details>



This document provides a guide for troubleshooting UE4SS compatibility problems with games, focusing on game-specific issues, AOB (Array of Bytes) scan failures, and engine version incompatibilities. When UE4SS fails to load or function correctly, the issue typically manifests through scan failures, hook registration errors, memory layout mismatches, or non-standard compiler output.

Sources: [docs/guides/fixing-compatibility-problems.md:1-8](), [docs/guides/fixing-compatibility-problems-advanced.md:21-26]()

## Common Compatibility Problems

UE4SS compatibility issues manifest in several ways across target games:

| Issue Category | Symptoms | Primary Causes |
|----------------|----------|----------------|
| **AOB Scan Failures** | "Was unable to find AOB for X" errors, startup crashes | Non-standard compiler (Clang), custom engine modifications, version drift |
| **Hook Failures** | Mods don't work, no ProcessEvent calls, functions not triggering | Incorrect function addresses, vtable layout differences, inlined functions |
| **Version Mismatches** | Crashes on object access, incorrect offsets, memory corruption | Wrong UE version detected, Debug/Development builds, custom engine changes |
| **Configuration Issues** | Excessive memory usage, slow startup, features not working | Settings incompatible with game, incorrect paths, disabled hooks |

Sources: [docs/guides/fixing-compatibility-problems.md:1-8](), [docs/guides/fixing-compatibility-problems-advanced.md:21-26](), [deps/first/patternsleuth_bind/src/lib.rs:137-152]()

### Understanding AOB Scanning

AOBs (Array of Bytes) are byte patterns used to locate functions and global variables in game memory. UE4SS relies on pattern scanning (via the Rust-based `patternsleuth` and the C++ `SinglePassScanner`) to find critical Unreal Engine structures:

- `GUObjectArray`: The global object registry [docs/guides/fixing-compatibility-problems.md:57-58]().
- `FName::ToString`: String conversion for names [docs/guides/fixing-compatibility-problems.md:59-61]().
- `FName::FName`: Name constructor [docs/guides/fixing-compatibility-problems.md:62-66]().
- `StaticConstructObject_Internal`: Object instantiation [docs/guides/fixing-compatibility-problems.md:67-70]().
- `GMalloc`: Memory allocator [docs/guides/fixing-compatibility-problems.md:71-73]().

Sources: [UE4SS/src/Signatures.cpp:123-145](), [deps/first/patternsleuth_bind/src/lib.rs:23-38](), [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:18-21]()

## Finding Missing AOBs

If UE4SS fails to start due to missing AOBs, custom patterns and callback handlers can be supplied via Lua scripts placed in the signature lookup paths.

### High-Level Overview of the Search Process
1. **Identify Missing Signatures**: Determine which functions or variables UE4SS cannot locate [docs/guides/fixing-compatibility-problems-advanced.md:29]().
2. **Setup Reference Environment**: Create a blank Unreal Engine game (Shipping target) with PDBs using the target engine version [docs/guides/fixing-compatibility-problems-advanced.md:30]().
3. **Locate in x64dbg**: Open the reference game in `x64dbg`, locate the target function via the **Symbols** tab, and navigate to the CPU disassembly view [docs/guides/fixing-compatibility-problems-advanced.md:87-97]().
4. **Extract Signature**: Utilize memory extraction tools like **Swiss Army Knife** or **Baymax Tools** to copy a unique byte sequence [docs/guides/fixing-compatibility-problems.md:21](), [docs/guides/fixing-compatibility-problems-advanced.md:102-107]().
5. **Create Lua Override**: Implement a signature Lua script inside `UE4SS_Signatures` [docs/guides/fixing-compatibility-problems.md:27-41]().

Sources: [docs/guides/fixing-compatibility-problems.md:9-23](), [docs/guides/fixing-compatibility-problems-advanced.md:27-34]()

## The Signature Override System

### Directory Structure
UE4SS checks for custom signature scripts inside the `UE4SS_Signatures` directory, located relative to the root containing `ue4ss.dll` or a game-specific working directory [docs/guides/fixing-compatibility-problems.md:5-7](), [docs/guides/fixing-compatibility-problems.md:27]().

```mermaid
graph TB
    RootDir["UE4SSRootContainsUe4ssDll"]
    GameSpecificDir["GameSpecificDirectory"]
    SigDir["UE4SS_Signatures"]
    
    RootDir --> SigDir
    GameSpecificDir --> SigDir
    
    SigDir --> GUObj["GUObjectArray.lua"]
    SigDir --> FNameTS["FName_ToString.lua"]
    SigDir --> FNameCtor["FName_Constructor.lua"]
    SigDir --> SCO["StaticConstructObject.lua"]
    SigDir --> GMalloc["GMalloc.lua"]
    SigDir --> Optional["OptionalScripts"]

    style SigDir stroke-dasharray: 5 5
```
Sources: [docs/guides/fixing-compatibility-problems.md:5-7](), [docs/guides/fixing-compatibility-problems.md:27-40]()

### Signature Resolution Workflow

The following diagram illustrates how `Signatures.cpp` interacts with the Lua execution environment to resolve engine symbols.

```mermaid
sequenceDiagram
    participant P as "UnrealInitializer"
    participant S as "Signatures"
    participant L as "Lua"
    participant M as "SinglePassScanner"
    
    P->>S: "setup_lua_scan_overrides()"
    S->>S: "Check for .lua files in UE4SS_Signatures/"
    
    Note over S, L: For each file (e.g., GUObjectArray.lua)
    S->>L: "execute_file()"
    S->>L: "call_function('Register')"
    L-->>S: "Return AOB String"
    
    S->>M: "Scan memory for AOB"
    M-->>S: "Return MatchAddress"
    
    S->>L: "call_function('OnMatchFound', MatchAddress)"
    L->>L: "Perform calculations (DerefToInt32)"
    L-->>S: "Return Final Symbol Address"
    
    S->>P: "UObjectArray::SetupGUObjectArrayAddress(found_address)"
```
Sources: [UE4SS/src/Signatures.cpp:33-121](), [UE4SS/src/Signatures.cpp:123-136](), [docs/guides/fixing-compatibility-problems.md:41-54]()

## Lua Signature Scripts

### The Register/OnMatchFound Pattern
Inside custom signature files, two functions must be defined: `Register` and `OnMatchFound`. Function names are case-sensitive [docs/guides/fixing-compatibility-problems.md:41-42]().

| Function | Parameter | Return Type | Description |
|----------|-----------|-------------|-------------|
| `Register` | None | `string` | Returns the AOB pattern (hex nibbles, spaces allowed, `??` wildcards) [docs/guides/fixing-compatibility-problems.md:44-49](). |
| `OnMatchFound` | `MatchAddress` | `integer` | Receives the match address and returns the final symbol address [docs/guides/fixing-compatibility-problems.md:50-53](). |

### Available Helper Functions
When executing signature scripts, UE4SS exposes helper utilities via `LuaLibrary`:
- `DerefToInt32(address)`: Returns a 32-bit integer read from memory or `nil` on failure [UE4SS/src/LuaLibrary.cpp:111-132](), [docs/guides/fixing-compatibility-problems.md:54]().
- `print(message)`: Outputs diagnostic messages to the console [UE4SS/src/LuaLibrary.cpp:34-109](), [docs/guides/fixing-compatibility-problems.md:54]().
- `LoadExport(symbol_name)`: Resolves an address from module exports in modular games [UE4SS/src/LuaLibrary.cpp:134-147](), [docs/guides/fixing-compatibility-problems.md:43]().

Sources: [UE4SS/src/Signatures.cpp:38-48](), [UE4SS/src/LuaLibrary.cpp:1-147](), [docs/guides/fixing-compatibility-problems.md:41-54]()

## Troubleshooting via Configuration

Many engine differences and compatibility problems can be mitigated by adjusting `UE4SS-settings.ini`.

### Critical Settings for Stability
| Setting | Recommended Value | Impact |
|---------|-------------------|--------|
| `bUseUObjectArrayCache` | `false` | Disables listeners in `GUObjectArray` to prevent startup crashes [assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini:51-54](). |
| `UseCache` | `0` (for testing) | Disables AOB caching to ensure fresh scans occur on every launch [assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini:34-36](). |
| `SecondsToScanBeforeGivingUp` | `60`+ | Extends scanner timeout for large or heavily obfuscated binaries [assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini:47-49](). |
| `GraphicsAPI` | `opengl` or `dx11` | Changes the ImGui backend for overlay rendering [assets/CustomGameConfigs/Lies of P/UE4SS-settings.ini:146-149](). |
| `MajorVersion` / `MinorVersion` | (Game Specific) | Manual engine version override if auto-detection fails [assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini:76-78](). |

Sources: [assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini:34-78](), [assets/CustomGameConfigs/Lies of P/UE4SS-settings.ini:146-149]()

## Example Scripts

### Simple Direct Scan
Used when the matched AOB points directly to the target function entry point.
```lua
function Register()
    return "48 8B C4 57 48 83 EC 70 80 3D ?? ?? ?? ?? ?? 48 89"
end

function OnMatchFound(MatchAddress)
    return MatchAddress
end
```
Sources: [docs/guides/fixing-compatibility-problems.md:90-98]()

### Advanced Indirect Scan
Used when locating an instruction (such as a call or jump) and calculating a RIP-relative offset.
```lua
function Register()
    return "41 B8 01 00 00 00 48 8D 15 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? E9"
end

function OnMatchFound(MatchAddress)
    local InstrSize = 0x05
    local JmpInstr = MatchAddress + 0x14
    local Offset = DerefTrader32 and DerefToInt32(JmpInstr + 0x1) or 0
    local Destination = JmpInstr + Offset + InstrSize
    return Destination
end
```
Sources: [docs/guides/fixing-compatibility-problems.md:102-116]()

## Required Signatures Summary

The following table summarizes core engine symbols handled by signature scanning routines and their expected override outputs.

| Signature Name | Expected Return Value | Mandatory? |
|----------------|-----------------------|------------|
| `GUObjectArray` | Exact address of global variable `GUObjectArray`. | Yes |
| `FName_ToString` | Start address of `FName::ToString(FString&)`. | No (Optional) |
| `FName_Constructor` | Start address of `FName::FName(wchar_t const*, EFindName)`. | Yes |
| `StaticConstructObject` | Start address of `StaticConstructObject_Internal`. | Yes |
| `GMalloc` | Exact address of global variable `GMalloc`. | Yes |
| `GNatives` | Exact address of global variable `GNatives`. | No (Optional) |

Sources: [docs/guides/fixing-compatibility-problems.md:56-86](), [deps/first/patternsleuth_bind/src/lib.rs:171-217](), [UE4SS/src/Signatures.cpp:128-429]()

---

# Page: Advanced AOB and Pattern Matching Techniques

# Advanced AOB and Pattern Matching Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/ExceptionHandling.hpp](UE4SS/include/ExceptionHandling.hpp)
- [UE4SS/include/GUI/Profilers.hpp](UE4SS/include/GUI/Profilers.hpp)
- [UE4SS/include/UE4SSRuntime.hpp](UE4SS/include/UE4SSRuntime.hpp)
- [UE4SS/src/GUI/Profilers.cpp](UE4SS/src/GUI/Profilers.cpp)
- [UE4SS/src/Signatures.cpp](UE4SS/src/Signatures.cpp)
- [UE4SS/src/UE4SSRuntime.cpp](UE4SS/src/UE4SSRuntime.cpp)
- [UE4SS/src/main_ue4ss_rewritten.cpp](UE4SS/src/main_ue4ss_rewritten.cpp)
- [assets/CustomGameConfigs/Halo Campaign Evolved/README.md](assets/CustomGameConfigs/Halo Campaign Evolved/README.md)
- [assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS-settings.ini](assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/FName_Constructor.lua](assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/FName_Constructor.lua)
- [assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/GUObjectArray.lua](assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/GUObjectArray.lua)
- [assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/GUObjectHashTables.lua](assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/GUObjectHashTables.lua)
- [assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/ProcessLocalScriptFunction.lua](assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/ProcessLocalScriptFunction.lua)
- [assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/gamepass/GUObjectHashTables.lua](assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/gamepass/GUObjectHashTables.lua)
- [cmake/modules/ProjectConfig.cmake](cmake/modules/ProjectConfig.cmake)
- [deps/first/SinglePassSigScanner/include/SigScanner/SinglePassSigScanner.hpp](deps/first/SinglePassSigScanner/include/SigScanner/SinglePassSigScanner.hpp)
- [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp](deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp)

</details>



This page provides an in-depth technical examination of UE4SS's signature scanning system, detailing the PatternSleuth Rust integration, the SinglePassScanner C++ multi-threaded implementation, Lua-driven override scripts, and advanced offset resolution techniques.

## Purpose and Scope

When UE4SS initializes inside an Unreal Engine process, it must locate critical engine symbols (such as `GUObjectArray`, `FNameToString`, `GMalloc`, and `ProcessEvent`) that change across different game builds, compiler flags, and engine versions. This page documents how the three-tier scanning system operates, how raw strings and byte patterns are converted into memory masks, and how custom Lua override scripts resolve complex RIP-relative instructions.

---

## 1. Signature Scanning Architecture

UE4SS employs a robust fallback strategy to locate critical addresses. The orchestrator attempts to resolve symbols via **PatternSleuth** (Rust-based heuristic/PDB analyzer), falls back to native multi-threaded **SinglePassScanner** (C++ AOB scanning), and finally checks for user-defined **Lua script overrides** [UE4SS/src/Signatures.cpp:34-143]().

### Scanning Fallback Chain

```mermaid
graph TD
    Start["UnrealInitializer::StaticStorage (UnrealInitializer.hpp)"]
    PatternSleuth["PatternSleuth Scan (patternsleuth_bind)"]
    CheckPS["PatternSleuth Success?"]
    SinglePass["SinglePassScanner::scanner_work_thread (SinglePassSigScanner.cpp)"]
    CheckSP["SinglePass Success?"]
    LuaOverride["Lua Script Override scan_from_lua_script (Signatures.cpp)"]
    CheckLua["Lua Success?"]
    Success["Address Assigned e.g. UObjectArray::SetupGUObjectArrayAddress (Signatures.cpp)"]
    Fail["ScanResult.Errors.emplace_back() (Signatures.cpp)"]
    
    Start --> PatternSleuth
    PatternSleuth --> CheckPS
    CheckPS -->|"Yes"| Success
    CheckPS -->|"No"| SinglePass
    SinglePass --> CheckSP
    CheckSP -->|"Yes"| Success
    CheckSP -->|"No"| LuaOverride
    LuaOverride --> CheckLua
    CheckLua -->|"Yes"| Success
    CheckLua -->|"No"| Fail
```

*Diagram 1: Bridging high-level scanning stages to exact C++ functions and files.*

**Sources:** [deps/first/patternsleuth_bind/src/lib.rs:227-234](), [UE4SS/src/Signatures.cpp:34-143]()

| Method | Speed | Reliability | Requirements | Code Entity Implementation |
|--------|-------|-------------|--------------|----------------------------|
| PatternSleuth | Fast | High | Binary structure / heuristics | `patternsleuth_bind` FFI |
| SinglePassScanner | Medium | Medium | Matching AOB string | `SinglePassScanner::scanner_work_thread()` [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:192-202]() |
| Lua Override | Varies | Custom | User-provided script file | `RC::scan_from_lua_script()` [UE4SS/src/Signatures.cpp:34-122]() |

---

## 2. Pattern Creation and Mask Generation

The C++ scanner processes raw signature strings using `SinglePassScanner::string_to_vector()` [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:31-50]() and `make_mask()` [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:150-190]().

### Wildcard and Nibble Parsing
- **Full byte wildcard (`??`)**: Converted to `0x00` pattern byte with a `0x00` mask byte [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:168-177]().
- **Exact byte (`48`)**: Converted via `CharToByte()` into a packed `uint8_t` with an `0xff` mask byte [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:180-185]().
- **Whitespace**: Ignored during mask compilation [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:163-166]().

```mermaid
graph TB
    RawString["Signature String e.g. 48 C7 ? 10 00 (GUObjectArray.lua)"]
    Parse["SinglePassScanner::make_mask (SinglePassSigScanner.cpp)"]
    CheckValid["Validate Pattern != Wildcard Start"]
    Loop["Iterate Characters / Tokens"]
    Wildcard{"Is '?'?"}
    ByteConvert["CharToByte & Shift Nibbles (SinglePassSigScanner.cpp)"]
    PatternData["PatternData struct { pattern, mask, container }"]

    RawString --> Parse
    Parse --> CheckValid
    CheckValid --> Loop
    Loop --> Wildcard
    Wildcard -->|"Yes"| PushZero["Push 0x00 pattern, 0x00 mask"]
    Wildcard -->|"No"| ByteConvert
    ByteConvert --> PushByte["Push Packed Byte pattern, 0xff mask"]
    PushZero --> Loop
    PushByte --> Loop
    Loop -->|"End"| PatternData
```

*Diagram 2: Flow of raw signature strings into binary matching structures.*

**Sources:** [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:130-190](), [assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/GUObjectArray.lua:1-10]()

---

## 3. Advanced Resolution Techniques and Lua Scripts

When built-in patterns fail or require complex post-processing (such as decoding RIP-relative `LEA` or `CALL` instructions), UE4SS executes standalone Lua scripts located in the `UE4SS_Signatures/` directory [UE4SS/src/Signatures.cpp:34-122]().

### Lua Script Execution Pipeline
1. **State Initialization**: A temporary Lua state is created via `LuaMadeSimple::new_state()` [UE4SS/src/Signatures.cpp:39]() with helper bindings (`DerefToInt32`, `LoadExport`, `Print`) [UE4SS/src/Signatures.cpp:42-47]().
2. **Global Registration**: The script must expose a `Register()` function returning the AOB string and an `OnMatchFound(MatchAddress)` function calculating the target offset [UE4SS/src/Signatures.cpp:65-91]().
3. **Displacement Resolution**: Using functions like `DerefToInt32`, Lua scripts parse relative displacements from matched instruction pointers [assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/GUObjectArray.lua:5-10]().

**Sources:** [UE4SS/src/Signatures.cpp:34-122](), [assets/CustomGameConfigs/Halo Campaign Evolved/UE4SS_Signatures/GUObjectArray.lua:1-10]()

---

## 4. PatternSleuth Integration

PatternSleuth is a Rust-based symbol resolver integrated through the `patternsleuth_bind` FFI library [deps/first/patternsleuth_bind/src/lib.rs:50-103]().

### Symbol Resolver Mapping

```mermaid
graph LR
    RustFFI["ps_ctx (patternsleuth_bind/src/lib.rs)"]
    Resolver["UE4SSResolution::resolver()"]
    Scan["patternsleuth::process::internal::read_image()"]
    Results["PsScanResults struct"]
    
    GUObjectArray["guobject_array -> UObjectArray"]
    FNameToString["fname_tostring -> FName::ToString"]
    GMalloc["gmalloc -> FMemory::GMalloc"]
    StaticConstruct["static_construct_object_internal -> StaticConstructObject"]
    
    RustFFI --> Resolver
    Resolver --> Scan
    Scan --> Results
    Results --> GUObjectArray
    Results --> FNameToString
    Results --> GMalloc
    Results --> StaticConstruct
```

*Diagram 3: PatternSleuth symbol resolution flow mapping internal Rust resolvers to UE4SS memory targets.*

**Sources:** [deps/first/patternsleuth_bind/src/lib.rs:50-103](), [deps/first/patternsleuth_bind/src/lib.rs:227-234]()

---

## 5. SinglePassScanner Native Implementation & Threading

The native scanner supports multi-threaded scanning across modules based on size thresholds defined in configuration [UE4SS-settings.ini:166-180]().

### Performance Configuration Options
- `SigScannerNumThreads`: Controls worker allocation for parallel region scanning [UE4SS-settings.ini:172]().
- `SigScannerMultithreadingModuleSizeThreshold`: Minimum module byte size required before enabling multi-threaded scanning [UE4SS-settings.ini:178]().

**Sources:** [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:18-21](), [UE4SS-settings.ini:166-180]()

---

# Page: Unreal Engine Version Compatibility Guide

# Unreal Engine Version Compatibility Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/generated_include/MacroSetter.hpp](UE4SS/generated_include/MacroSetter.hpp)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_15_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_15_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_16_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_16_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_17_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_17_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_18_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_18_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_19_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_19_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_20_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_20_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_21_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_21_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_22_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_22_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_23_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_23_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_00_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_00_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_01_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_01_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_05_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_05_Template.ini)
- [deps/first/Helpers/include/Helpers/Common.hpp](deps/first/Helpers/include/Helpers/Common.hpp)
- [deps/first/Helpers/include/Helpers/UETargetModules.hpp](deps/first/Helpers/include/Helpers/UETargetModules.hpp)
- [deps/first/Helpers/src/UETargetModules.cpp](deps/first/Helpers/src/UETargetModules.cpp)

</details>



## Purpose and Scope

This document explains how UE4SS achieves compatibility across Unreal Engine versions 4.12 through 5.8. UE4SS must work with different engine versions that have varying struct layouts, vtable offsets, and member variable positions. The system uses a two-phase approach: **build-time code generation** from PDB files using the Unreal VTable Dumper (`UVTD`) and **runtime version detection** to select appropriate offsets.

For information about fixing game-specific compatibility issues, see [Fixing Compatibility Problems](). For details on pattern scanning techniques, see [Advanced AOB and Pattern Matching Techniques]().

Sources: [UVTD/src/UVTD.cpp:34-127](), [UVTD/src/UnrealVirtualGenerator.cpp:9-78]()

---

## Overview: Build-Time and Runtime Compatibility

UE4SS's multi-version support operates through two distinct phases: build-time PDB analysis via `UVTD` and runtime offset mapping via `MacroSetter.hpp` and version layout templates.

Title: UE4SS Version Compatibility Data Flow
```mermaid
graph TB
    subgraph "Build Time - UVTD Tool"
        PDBFiles["PDBFiles (\"4_10.pdb\" to \"5_8.pdb\")"]
        UVTD["UVTDMain (\"RC::UVTD::main\")"]
        GenCode["GeneratedCode (\"RC::UVTD::UnrealVirtualGenerator\")"]
    end
    
    subgraph "Generated Artifacts"
        VTableOffsets["VTableOffsets (\"4_27_VTableOffsets_*.cpp\")"]
        MemberLayouts["MemberLayouts (\"4_27_MemberVariableLayout_*.cpp\")"]
        VirtualImpls["VirtualImpls (\"RC::Unreal::UnrealVirtualBaseVC\")"]
        Templates["Templates (\"MemberVariableLayout_*.ini\")"]
    end
    
    subgraph "Runtime - UE4SS"
        GameProcess["GameProcess (\"Unreal Engine\")"]
        VersionDetect["VersionDetect (\"UE4SS-settings.ini\")"]
        OffsetLoader["OffsetLoader (\"RC::Unreal::UnrealVirtualBaseVC::set_virtual_offsets\")"]
        UE4SSCore["UE4SSCore (\"Unreal::UObjectBase::MemberOffsets\")"]
    end
    
    PDBFiles --> UVTD
    UVTD --> GenCode
    GenCode --> VTableOffsets
    GenCode --> MemberLayouts
    GenCode --> VirtualImpls
    GenCode --> Templates
    
    VTableOffsets --> UE4SSCore
    MemberLayouts --> UE4SSCore
    VirtualImpls --> OffsetLoader
    
    GameProcess --> VersionDetect
    VersionDetect --> OffsetLoader
    OffsetLoader --> UE4SSCore
```
Sources: [UVTD/src/UVTD.cpp:34-127](), [UVTD/src/UnrealVirtualGenerator.cpp:9-78](), [UE4SS/generated_include/MacroSetter.hpp:24-91]()

---

## PDB-Based Code Generation with `UVTD`

### PDB Naming Convention

`UVTD` processes PDB files whose names encode version information. The naming format is standardized:

**Format:** `Major_Minor[-Suffix1][-Suffix2].pdb`

| Component | Description | Examples |
|-----------|-------------|----------|
| `Major` | Major version number | `4`, `5` |
| `Minor` | Minor version (2 digits) | `27`, `01`, `08` |
| `Suffix1` | Optional first suffix | `CasePreserving` |
| `Suffix2` | Optional second suffix | `Debug`, `CustomBuild` |

**Examples:**
- `4_27.pdb` - UE 4.27 base version
- `5_08.pdb` - UE 5.8 base version  
- `4_27_CasePreserving.pdb` - UE 4.27 with case-preserving `FName`

Title: PDB Name Parsing to Code Entities
```mermaid
graph LR
    PDBName["PDBName (\"4_27_CasePreserving.pdb\")"]
    Parser["ParserFunction (\"RC::UVTD::PDBNameInfo::parse\")"]
    Components["ComponentsStruct (\"RC::UVTD::PDBNameInfo\")"]
    
    PDBName --> Parser
    Parser --> Components
    
    Components --> Major["major_version: int"]
    Components --> Minor["minor_version: int"]
    Components --> BaseVer["base_version: File::StringType"]
    Components --> NoSep["version_no_separator: File::StringType"]
    Components --> Suffix["suffixes: std::vector"]
    Components --> FullName["full_name: File::StringType"]
```
Sources: [UVTD/src/UVTD.cpp:59-62](), [UVTD/src/UnrealVirtualGenerator.cpp:11-16]()

### `UVTD` Processing Pipeline

`UVTD` processes each PDB file through multiple generators to produce version-specific code. The `RC::UVTD::main` function orchestrates this flow:

1.  **PDB Parsing**: `RC::UVTD::Symbols` uses the `PDB` library to map and parse the TPI (Type Program Information) stream [UVTD/src/Symbols.cpp:181-201]().
2.  **VTable Dumping**: `RC::UVTD::VTableDumper` extracts virtual methods and calculates offsets [UVTD/src/VTableDumper.cpp:149-179]().
3.  **Member Variable Dumping**: `RC::UVTD::MemberVarsDumper` extracts member offsets and bitfield info [UVTD/src/MemberVarsDumper.cpp:11-40]().
4.  **Virtual Dispatcher Generation**: `RC::UVTD::UnrealVirtualGenerator` creates the C++ classes that UE4SS uses at runtime to initialize versioned offsets [UVTD/src/UnrealVirtualGenerator.cpp:50-78]().

Sources: [UVTD/src/UVTD.cpp:34-127](), [UVTD/src/Symbols.cpp:100-119](), [UVTD/src/MemberVarsDumper.cpp:96-121]()

---

## Member Variable Layout Versioning

### Tracking Type Changes Across Versions

When member variable types change between UE versions, `UVTD` tracks these differences in the `types_by_version` map within each `RC::UVTD::MemberVariable` struct [UVTD/include/UVTD/Symbols.hpp:61-81]().

The `RC::UVTD::TypeContainer::join` function detects when a member exists in multiple PDBs but has a different type signature. It populates `RC::UVTD::VersionedType` entries to record the transition [UVTD/src/TypeContainer.cpp:77-118]().

Title: Type Change Detection Logic
```mermaid
graph TB
    subgraph "TypeContainerJoin (\"RC::UVTD::TypeContainer::join\")"
        Compare["CompareFunction (\"RC::UVTD::types_are_different\")"]
        ExistCheck["FindExistingVariable (\"std::find_if\")"]
        NewType["CreateVersionedType (\"RC::UVTD::VersionedType\")"]
    end
    
    subgraph "MemberVariableStruct (\"RC::UVTD::MemberVariable\")"
        BaseInfo["VariableBase (\"name, offset, size\")"]
        VerMap["VersionMap (\"types_by_version\")"]
    end
    
    Compare -->|"Different"| NewType
    NewType --> VerMap
    ExistCheck -->|"Found"| Compare
```
Sources: [UVTD/src/TypeContainer.cpp:7-16](), [UVTD/src/TypeContainer.cpp:71-118](), [UVTD/include/UVTD/Symbols.hpp:48-59]()

### Type Normalization Rules

To avoid unnecessary versioned getters, `UVTD` normalizes certain engine-specific variations:
- **UObject Array Unification**: `FFixedUObjectArray`, `FChunkedFixedUObjectArray`, and older indirect arrays are all normalized to `TUObjectArray` [UVTD/src/Helpers.cpp:44-68]().
- **Prefix Handling**: The `change_prefix` function handles transitions between `U` and `F` prefixes (e.g., in UE 4.25+) [UVTD/src/Helpers.cpp:28-42]().

Sources: [UVTD/src/Helpers.cpp:28-68](), [UVTD/src/MemberVarsDumper.cpp:16-21]()

### Runtime Offset Loading

At runtime, UE4SS uses the `ParseMemberOffset` lambda to ingest offsets from INI files. This system supports both standard offsets and complex bitfield descriptors [UE4SS/generated_include/MacroSetter.hpp:1-22]().

The `MacroSetter.hpp` file contains the hardcoded mapping of member names to their respective Unreal class structures, such as `Unreal::UObjectBase::MemberOffsets` [UE4SS/generated_include/MacroSetter.hpp:24-47]().

Sources: [UE4SS/generated_include/MacroSetter.hpp:1-91]()

---

## VTable Offset Versioning

### VTable Generation and Mangling

`UVTD` generates vtable offsets by analyzing virtual methods in the PDB. Because Unreal often overloads virtual functions, `UVTD` uses a mangling scheme to create unique identifiers for each overload [UVTD/src/VTableDumper.cpp:102-147]().

**Mangling Rules (`RC::UVTD::generate_mangled_suffix`):**
- `_C`: const [UVTD/src/VTableDumper.cpp:116]()
- `_V`: volatile [UVTD/src/VTableDumper.cpp:120]()
- `_L`: lvalue reference (`&`) [UVTD/src/VTableDumper.cpp:126]()
- `_R`: rvalue reference (`&&`) [UVTD/src/VTableDumper.cpp:130]()
- `__ParameterType`: Appended for each parameter to resolve overloads [UVTD/src/VTableDumper.cpp:138-144]().

### Virtual Dispatcher

The `RC::UVTD::UnrealVirtualGenerator` generates a `set_virtual_offsets` function for each version (e.g., `UnrealVirtual427`). This function includes version-specific `.cpp` snippets that populate the `VTableLayoutMap` [UVTD/src/UnrealVirtualGenerator.cpp:76-106]().

Sources: [UVTD/src/VTableDumper.cpp:102-147](), [UVTD/src/UnrealVirtualGenerator.cpp:55-78]()

---

## Suffix Variants and Conditional Compilation

Some engine versions have variants that change binary layout without changing the version number (e.g., `CasePreserving` `FName`s). `UVTD` handles this using `#ifdef` blocks in the generated source code.

The `RC::UVTD::UnrealVirtualGenerator::generate_files` function queries `RC::UVTD::ConfigUtil::GetSuffixDefinitions` to wrap variant includes in the appropriate preprocessor macros, such as those defined in `suffix_definitions.json` [UVTD/src/UnrealVirtualGenerator.cpp:110-157]().

Title: Conditional Version Inclusion
```mermaid
graph TB
    subgraph "VirtualDispatcherMethod (\"RC::Unreal::UnrealVirtualXX::set_virtual_offsets\")"
        BaseInc["IncludeBaseBodies (\"#include base function bodies\")"]
        MacroCheck["CheckSuffixMacro (\"#ifdef SUFFIX_MACRO\")"]
        VariantInc["IncludeVariantBodies (\"#include variant function bodies\")"]
    end
    
    BaseInc --> MacroCheck
    MacroCheck -->|"True"| VariantInc
```
Sources: [UVTD/src/UnrealVirtualGenerator.cpp:123-157](), [UVTD/src/UnrealVirtualGenerator.cpp:102-106]()

---

## Supported Version Range

UE4SS maintains compatibility for the following range:

| Version | Status | Key Consideration |
| :--- | :--- | :--- |
| **4.12 - 4.24** | Legacy Support | Uses older `UObjectArray` structures and `U` prefix for many structs. [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_17_Template.ini:153-171]() |
| **4.25 - 4.27** | Mature Support | Significant changes to `FUObjectItem` and `FName` layout. [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini:129-139]() |
| **5.0 - 5.4** | Modern Support | Transition to `TObjectPtr` and `TSizedDefaultAllocator`. [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_00_Template.ini:7-12]() |
| **5.5 - 5.8** | Modern Support | Refined `TNonAccessTrackedObjectPtr`, `RefCount` in `FUObjectItem`, and updated target modules. [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_05_Template.ini:7-12](), [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_05_Template.ini:148](), [deps/first/Helpers/include/Helpers/UETargetModules.hpp:26-165]() |

**Bitfield Handling:**
Bitfields are stored in the `MemberVariableLayout.ini` templates using the format `Offset:BitPos:BitLen:StorageSize`.
*   Example (UE 5.0): `bShowTitleSafeZone = 0x6C:0:1:16` [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_00_Template.ini:70]()
*   Example (UE 4.26): `bShowTitleSafeZone = 0x6C:0:1:4` [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini:70]()

The `ParseMemberOffset` lambda extracts these components to populate `Unreal::BitfieldInfo` [UE4SS/generated_include/MacroSetter.hpp:6-20]().

Sources: [UVTD/include/UVTD/Symbols.hpp:235-241](), [UE4SS/generated_include/MacroSetter.hpp:1-22](), [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini:70-74](), [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_05_Template.ini:148](), [deps/first/Helpers/include/Helpers/UETargetModules.hpp:26-165]()

---

# Page: Custom Game Configurations

# Custom Game Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/CustomGameConfigs/Atomic Heart/UE4SS-settings.ini](assets/CustomGameConfigs/Atomic Heart/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Borderlands 3/UE4SS-settings.ini](assets/CustomGameConfigs/Borderlands 3/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Drainsim/UE4SS-settings.ini](assets/CustomGameConfigs/Drainsim/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Drainsim/UE4SS_Signatures/StaticConstructObject.lua](assets/CustomGameConfigs/Drainsim/UE4SS_Signatures/StaticConstructObject.lua)
- [assets/CustomGameConfigs/Far Far West/UE4SS-settings.ini](assets/CustomGameConfigs/Far Far West/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Far Far West/UE4SS_Signatures/GNatives.lua](assets/CustomGameConfigs/Far Far West/UE4SS_Signatures/GNatives.lua)
- [assets/CustomGameConfigs/Far Far West/UE4SS_Signatures/ProcessLocalScriptFunction.lua](assets/CustomGameConfigs/Far Far West/UE4SS_Signatures/ProcessLocalScriptFunction.lua)
- [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/MemberVariableLayout.ini](assets/CustomGameConfigs/Final Fantasy 7 Rebirth/MemberVariableLayout.ini)
- [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/CallFunctionByNameWithArguments.lua](assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/CallFunctionByNameWithArguments.lua)
- [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/FName_Constructor.lua](assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/FName_Constructor.lua)
- [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/FText_Constructor.lua](assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/FText_Constructor.lua)
- [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/GNatives.lua](assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/GNatives.lua)
- [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/GUObjectArray.lua](assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/GUObjectArray.lua)
- [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/GUObjectHashTables.lua](assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/GUObjectHashTables.lua)
- [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/ProcessLocalScriptFunction.lua](assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/ProcessLocalScriptFunction.lua)
- [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/VTableLayout.ini](assets/CustomGameConfigs/Final Fantasy 7 Rebirth/VTableLayout.ini)
- [assets/CustomGameConfigs/Kingdom Hearts 3/UE4SS-settings.ini](assets/CustomGameConfigs/Kingdom Hearts 3/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Satisfactory/UE4SS-settings.ini](assets/CustomGameConfigs/Satisfactory/UE4SS-settings.ini)
- [assets/CustomGameConfigs/Satisfactory/UE4SS_Signatures/FName_Constructor.lua](assets/CustomGameConfigs/Satisfactory/UE4SS_Signatures/FName_Constructor.lua)
- [assets/CustomGameConfigs/Satisfactory/UE4SS_Signatures/FName_ToString.lua](assets/CustomGameConfigs/Satisfactory/UE4SS_Signatures/FName_ToString.lua)
- [assets/CustomGameConfigs/Satisfactory/UE4SS_Signatures/GMalloc.lua](assets/CustomGameConfigs/Satisfactory/UE4SS_Signatures/GMalloc.lua)
- [assets/CustomGameConfigs/Satisfactory/UE4SS_Signatures/GNatives.lua](assets/CustomGameConfigs/Satisfactory/UE4SS_Signatures/GNatives.lua)
- [assets/CustomGameConfigs/Satisfactory/UE4SS_Signatures/GUObjectArray.lua](assets/CustomGameConfigs/Satisfactory/UE4SS_Signatures/GUObjectArray.lua)
- [assets/CustomGameConfigs/Satisfactory/UE4SS_Signatures/StaticConstructObject.lua](assets/CustomGameConfigs/Satisfactory/UE4SS_Signatures/StaticConstructObject.lua)
- [assets/CustomGameConfigs/Satisfactory/VTableLayout.ini](assets/CustomGameConfigs/Satisfactory/VTableLayout.ini)
- [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini](assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini)
- [assets/CustomGameConfigs/The Outer Worlds/UE4SS-settings.ini](assets/CustomGameConfigs/The Outer Worlds/UE4SS-settings.ini)

</details>



This page documents the architecture and implementation of game-specific configurations in UE4SS, located within `assets/CustomGameConfigs/`. It covers settings overrides, custom AOB signature Lua scripts, VTable/member layout templates, working directory resolution, and command-line parameters.

## Installation Layout and Path Configuration

UE4SS expects files to be placed in a `ue4ss` subfolder adjacent to the game executable, while the proxy DLL resides directly in the game's binary directory. The installation root can be adjusted using command-line arguments.

```
GameName/
└── Binaries/
    └── Win64/
        ├── GameExecutable.exe
        ├── dwmapi.dll                    # Proxy DLL only
        └── ue4ss/                        # All UE4SS files
            ├── UE4SS.dll
            ├── UE4SS-settings.ini
            ├── Mods/
            └── UE4SS_Signatures/
```

Sources: [assets/CustomGameConfigs/Atomic Heart/UE4SS-settings.ini:1-187]()

## Command-Line Options and Environment Variables

UE4SS supports options for controlling initialization and locating mods.

### Command-Line Options
| Option | Purpose |
|--------|---------|
| `--disable-ue4ss` | Prevents UE4SS from loading while keeping the proxy DLL installed |
| `--ue4ss-path <path>` | Specifies a custom path to load `UE4SS.dll` from |

### Environment Variables
The `UE4SS_MODS_PATHS` environment variable permits adding search directories for mods, allowing shared mod repositories across different titles.

Sources: [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:6-14]()

## Working Directory and Custom Game Configs

UE4SS determines its working directory by scanning for a subdirectory matching the executable name. If present, configuration settings and mods are loaded from that path; otherwise, it falls back to the default root.

Title: Working Directory Resolution Flow
```mermaid
graph TB
    Start["UE4SS Initialization"]
    RootDir["RootDirectory ContainingDLL"]
    CheckGameDir["CheckForGameSpecificSubdirectory"]
    GameDir["WorkingDirectory Equals Root GameName"]
    DefaultDir["WorkingDirectory Equals RootDirectory"]
    LoadConfig["Load UE4SSSettingsIni"]
    
    Start --> RootDir
    RootDir --> CheckGameDir
    CheckGameDir -->|"Exists"| GameDir
    CheckGameDir -->|"DoesNotExist"| DefaultDir
    GameDir --> LoadConfig
    DefaultDir --> LoadConfig
```

Sources: [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:1-21]()

## Custom AOB Signature Scripts

Custom signature scripts override standard pattern matching. Placed under `UE4SS_Signatures/`, these Lua scripts implement specialized offset calculation and instruction decoding (e.g., handling RIP-relative addresses).

### Supported Signature Files
| Script Filename | Target Symbol |
|-----------------|---------------|
| `GUObjectArray.lua` | `GUObjectArray` |
| `GUObjectHashTables.lua` | `GUObjectHashTables` |
| `FName_Constructor.lua` | `FName::FName` |
| `GMalloc.lua` | `GMalloc` |
| `StaticConstructObject.lua` | `StaticConstructObject_Internal` |
| `ProcessLocalScriptFunction.lua` | `ProcessLocalScriptFunction` |
| `GNatives.lua` | `GNatives` |

Title: Signature Script Execution Flow
```mermaid
graph TD
    LoadScript["scan_from_lua_script"]
    RegisterFuncs["RegisterHelpers Print DerefToInt32 LoadExport"]
    CheckDirect["CheckDirectReturnMatchAddress"]
    DirectReturn["ReturnAddressImmediately"]
    CallRegister["CallRegisterFunction"]
    ScanMemory["PerformNativeAOBScan"]
    CallOnMatch["CallOnMatchFoundMatchAddress"]
    AssignAddress["AssignResolvedAddressToSymbol"]
    
    LoadScript --> RegisterFuncs
    RegisterFuncs --> CheckDirect
    CheckDirect -->|"Integer"| DirectReturn
    CheckDirect -->|"Nil"| CallRegister
    CallRegister --> ScanMemory
    ScanMemory --> CallOnMatch
    CallOnMatch --> AssignAddress
```

For instance, the `GNatives.lua` signature script in Far Far West evaluates RIP-relative offsets from a `mov` instruction [assets/CustomGameConfigs/Far Far West/UE4SS_Signatures/GNatives.lua:3-15](), while Final Fantasy 7 Rebirth uses direct match evaluation in `ProcessLocalScriptFunction.lua` [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/ProcessLocalScriptFunction.lua:1-8]().

Sources: [assets/CustomGameConfigs/Far Far West/UE4SS_Signatures/GNatives.lua:1-15](), [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/UE4SS_Signatures/ProcessLocalScriptFunction.lua:1-8]()

## Settings Loading and Configuration Categories

The configuration manager parses INI files containing multiple operational categories.

### Overrides Section
Controls directory redirection and controlling mod lists.
| Setting | Purpose |
|---------|---------|
| `ModsFolderPath` | Path to the mods directory [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:4]() |
| `+ModsFolderPaths` | Additional mod directories [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:11]() |
| `ControllingModsTxt` | Exclusive mod list file [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:21]() |

### General Section
Defines scanning attempts, caching, and loop behavior.
| Setting | Purpose |
|---------|---------|
| `EnableHotReloadSystem` | Enable Ctrl+R reloading [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:26]() |
| `MaxScanAttemptsNormal` | Max attempts for normal scans [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:45]() |
| `MaxScanAttemptsModular` | Max attempts for modular games [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:49]() |
| `bUseUObjectArrayCache` | UObject array cache listener [assets/CustomGameConfigs/Atomic Heart/UE4SS-settings.ini:54]() |

### Engine Version Override
Allows explicit targeting of engine versions.
| Game | MajorVersion | MinorVersion | Source |
|------|--------------|--------------|--------|
| **The Outer Worlds Spacer's Choice** | 4 | 27 | [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:66-67]() |
| **Far Far West** | 5 | 8 | [assets/CustomGameConfigs/Far Far West/UE4SS-settings.ini:72-73]() |
| **Satisfactory** | 5 | 6 | [assets/CustomGameConfigs/Satisfactory/UE4SS-settings.ini:70-71]() |

### Hook Configuration
Enables or disables function interception hooks.
| Setting | Default | Example Override |
|---------|---------|------------------|
| `HookProcessInternal` | 1 | [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:143]() |
| `HookUObjectProcessEvent` | 1 | [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:155]() |
| `FExecVTableOffsetInLocalPlayer` | 0x28 | 0x30 in Atomic Heart [assets/CustomGameConfigs/Atomic Heart/UE4SS-settings.ini:186]() |

Sources: [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:1-158](), [assets/CustomGameConfigs/Atomic Heart/UE4SS-settings.ini:1-187]()

## Comparison of Game-Specific Profiles

Title: Profile Configuration Matrix
| Feature | Spacer's Choice | Atomic Heart | Far Far West | Satisfactory |
|---------|-----------------|--------------|--------------|--------------|
| **UE Version** | 4.27 | Auto | 5.8 | 5.6 |
| **UObject Cache**| True | True | False | False |
| **Graphics API**| N/A | opengl | opengl | opengl |
| **Hot Reload** | 0 | 1 | 0 | 1 |

Sources: [assets/CustomGameConfigs/The Outer Worlds Spacer's Choice/UE4SS-settings.ini:26,66-67](), [assets/CustomGameConfigs/Atomic Heart/UE4SS-settings.ini:26,54,142](), [assets/CustomGameConfigs/Far Far West/UE4SS-settings.ini:26,49,72-73,150](), [assets/CustomGameConfigs/Satisfactory/UE4SS-settings.ini:26,49,70-71,148]()

## VTable and Member Layout Overrides
Games with altered layouts require explicit vtable mappings via `VTableLayout.ini`. This defines virtual function order for classes such as `UObject`, `FArchive`, and `FProperty`.

Title: Layout Definition Mapping
```mermaid
classDiagram
    class VTableLayoutIni {
        [UObject]
        ProcessEvent
        ProcessConsoleExec
    }
    class ReflectionManager {
        VTableOffsets
        MemberOffsets
    }
    VTableLayoutIni --> ReflectionManager : "OverridesVTableIndexes"
```

Sources: [assets/CustomGameConfigs/Final Fantasy 7 Rebirth/VTableLayout.ini:1-310]()

---

# Page: Performance Optimization and Profiling

# Performance Optimization and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/ExceptionHandling.hpp](UE4SS/include/ExceptionHandling.hpp)
- [UE4SS/include/GUI/Profilers.hpp](UE4SS/include/GUI/Profilers.hpp)
- [UE4SS/include/UE4SSRuntime.hpp](UE4SS/include/UE4SSRuntime.hpp)
- [UE4SS/src/GUI/Profilers.cpp](UE4SS/src/GUI/Profilers.cpp)
- [UE4SS/src/Signatures.cpp](UE4SS/src/Signatures.cpp)
- [UE4SS/src/UE4SSRuntime.cpp](UE4SS/src/UE4SSRuntime.cpp)
- [UE4SS/src/main_ue4ss_rewritten.cpp](UE4SS/src/main_ue4ss_rewritten.cpp)
- [cmake/modules/ProjectConfig.cmake](cmake/modules/ProjectConfig.cmake)
- [deps/first/CMakeLists.txt](deps/first/CMakeLists.txt)
- [deps/first/Profiler/CMakeLists.txt](deps/first/Profiler/CMakeLists.txt)
- [deps/first/Profiler/deps/Tracy/CMakeLists.txt](deps/first/Profiler/deps/Tracy/CMakeLists.txt)
- [deps/first/Profiler/include/Profiler/Profiler.hpp](deps/first/Profiler/include/Profiler/Profiler.hpp)

</details>



## Purpose and Scope
This page covers performance tuning techniques for UE4SS, including AOB scanning cache settings, UObject array caching, the built-in Profilers GUI tab (`RC::GUI::Profilers`), external profiler integration (`Profiler::Profiler.hpp`), and best practices for developing performant mods. For fixing compatibility issues with signature scanning, see [Fixing Compatibility Problems](#12.1). For configuration reference, see [Configuration File Reference](#10.4).

Sources: [assets/UE4SS-settings.ini:39-49](), [UE4SS/include/SettingsManager.hpp:35-38](), [UE4SS/src/GUI/Profilers.cpp:1-27]()

---

## AOB Scanning Performance

UE4SS uses Array of Bytes (AOB) scanning to locate critical Unreal Engine functions and data structures at runtime via `RC::scan_from_lua_script` [UE4SS/src/Signatures.cpp:34-38]() and single-pass sig scanners. The performance of these scans can impact startup times.

### Cache System

The cache system stores previously found AOB scan results to avoid re-scanning on subsequent launches.

Title: "AOB Cache Flow"
```mermaid
graph TB
    GameStart["GameStart"]
    CheckCache["Check cache/AOB results"]
    CacheValid{"CacheValid? (UseCache=true & DLL unchanged)"}
    LoadCache["Load cached addresses"]
    PerformScan["Perform full AOB scan (RC::scan_from_lua_script)"]
    SaveCache["Save results to cache"]
    InitComplete["Initialization Complete"]
    
    GameStart --> CheckCache
    CheckCache --> CacheValid
    CacheValid -->|Yes| LoadCache
    CacheValid -->|No| PerformScan
    LoadCache --> InitComplete
    PerformScan --> SaveCache
    SaveCache --> InitComplete
```

**Configuration in UE4SS-settings.ini:**

| Setting | Default | Description |
|---------|---------|-------------|
| `UseCache` | `1` | Enable/disable AOB cache system |
| `InvalidateCacheIfDLLDiffers` | `1` | Invalidate cache if UE4SS.dll changes |
| `SecondsToScanBeforeGivingUp` | `30` | Maximum time for AOB scanning |

Sources: [assets/UE4SS-settings.ini:39-49](), [UE4SS/include/SettingsManager.hpp:35-38](), [UE4SS/src/SettingsManager.cpp:85-88]()

### Multi-threaded Scanning

UE4SS uses multiple threads for AOB pattern matching to improve scan performance when modules exceed size thresholds.

Title: "Multithreaded SigScanner Configuration"
```mermaid
graph LR
    subgraph "Configuration"
        NumThreads["SigScannerNumThreads (Default: 8)"]
        SizeThreshold["SigScannerMultithreadingModuleSizeThreshold (Default: 16777216 bytes)"]
    end
    
    subgraph "Scan Process"
        ModuleCheck["Check module size"]
        ThreadDecision{"Size >= Threshold?"}
        MultiThread["Multi-threaded scan (SinglePassSigScanner)"]
        SingleThread["Single-threaded scan"]
    end
    
    NumThreads -.->|"Thread count"| MultiThread
    SizeThreshold -.->|"Minimum size"| ThreadDecision
    
    ModuleCheck --> ThreadDecision
    ThreadDecision -->|Yes| MultiThread
    ThreadDecision -->|No| SingleThread
```

**Threading Settings:**

| Setting | Min | Max | Default | Description |
|---------|-----|-----|---------|-------------|
| `SigScannerNumThreads` | 1 | 4294967295 | 8 | Number of scanner threads |
| `SigScannerMultithreadingModuleSizeThreshold` | 0 | 4294967295 | 16777216 | Minimum module size for multi-threading |

Sources: [assets/UE4SS-settings.ini:165-178](), [UE4SS/include/SettingsManager.hpp:93-97](), [UE4SS/src/SettingsManager.cpp:113-115]()

Sources for AOB Scanning Performance: [UE4SS/src/Signatures.cpp:34-122](), [assets/UE4SS-settings.ini:39-49]()

---

## UObject Array Caching

UE4SS can create listeners on `GUObjectArray` via `UnrealInitializer` to build a fast lookup cache instead of iterating the entire global object array on each query.

### How It Works

Title: "UObject Array Cache Architecture"
```mermaid
graph TB
    subgraph "Without Cache (bUseUObjectArrayCache=false)"
        Query1["FindObject / FindAllOf"]
        Iterate1["Iterate entire GUObjectArray"]
        Result1["Return results"]
        Query1 --> Iterate1
        Iterate1 --> Result1
    end
    
    subgraph "With Cache (bUseUObjectArrayCache=true)"
        Listeners["FUObjectCreateListener / FUObjectDeleteListener"]
        Cache["Fast lookup cache hash maps"]
        Query2["FindObject / FindAllOf"]
        CacheLookup["Query cache"]
        Result2["Return results"]
        
        Listeners -->|"Update on create/delete"| Cache
        Query2 --> CacheLookup
        CacheLookup --> Result2
    end
```

**Configuration:**

| Setting | Default | Description |
|---------|---------|-------------|
| `bUseUObjectArrayCache` | `true` | Enable fast UObject cache to avoid O(N) iteration |

Sources: [assets/UE4SS-settings.ini:51-54](), [UE4SS/include/SettingsManager.hpp:39](), [UE4SS/src/SettingsManager.cpp:89]()

---

## Profilers GUI Tab

UE4SS includes a built-in Profilers tab (`RC::GUI::Profilers::render`) in the debugging GUI for monitoring internal performance. This tab is conditionally compiled using `UE4SS_PROFILERS` and `UE4SS_PROFILER_TAB`.

### Accessing the Profilers Tab

The Profilers tab appears in the main debugging GUI window when `UE4SS_PROFILERS` build definitions are active. It monitors high-frequency operations like object searches and hook executions.

**Configuration in UE4SS-settings.ini**:
- `GuiConsoleEnabled = 1`
- `GuiConsoleVisible = 1`

Sources: [assets/UE4SS-settings.ini:145-146](), [UE4SS/include/GUI/Profilers.hpp:1-15](), [UE4SS/src/GUI/Profilers.cpp:26-80]()

### ObjectSearcher Pool Profiler

The profiler tracks performance of `ObjectSearcherProfiler` and `ObjectSearcherPool`, which cache frequently accessed object types like `AActor` and `UClass`.

Title: "ObjectSearcherPool Architecture and Metrics"
```mermaid
graph TB
    subgraph "ObjectSearcherPools"
        ActorPool["ObjectSearcherPool<AActor, AnySuperStruct>"]
        ClassPool["ObjectSearcherPool<UClass, AnySuperStruct>"]
        ActorClassPool["ObjectSearcherPool<UClass, AActor>"]
        InstancePool["ObjectSearcherPool<AnyInstance, AnyInstance>"]
    end
    
    subgraph "OperationsTracked"
        Add["AddCount / TotalAddTimeMs"]
        Remove["RemoveCount / TotalRemoveTimeMs"]
        Search["SearchCount / TotalSearchTimeMs"]
    end
    
    subgraph "MetricsReporting"
        FastStats["ObjectSearcherProfiler::FastStats"]
        SlowStats["ObjectSearcherProfiler::SlowStats"]
        UI["RC::GUI::Profilers::render()"]
    end
    
    ActorPool --> Add
    ActorPool --> Remove
    ActorPool --> Search
    Add --> FastStats
    Remove --> FastStats
    Search --> FastStats
    FastStats --> UI
    SlowStats --> UI
```

Sources: [UE4SS/src/GUI/Profilers.cpp:26-165]()

---

## External Profiler Integration

UE4SS supports integration with external profilers (`Tracy` or `Superluminal`) for deep performance analysis via a header-only wrapper defined in `deps/first/Profiler/include/Profiler/Profiler.hpp`.

### Supported Profilers

The profiler flavor is selected at build time via the `RC_PROFILER_FLAVOR` CMake variable (`Tracy`, `Superluminal`, or `None`).

Title: "Profiler Integration Flow"
```mermaid
graph TB
    subgraph "CMakeConfiguration"
        Flavor["RC_PROFILER_FLAVOR (ProjectConfig.cmake)"]
    end
    
    subgraph "DependencyResolution"
        TracyFetch["FetchContent(Tracy) (deps/first/Profiler/CMakeLists.txt)"]
        SuperFind["find_package(SuperluminalAPI)"]
    end
    
    subgraph "CodeMacros"
        Scope["ProfilerScope() (Profiler/Profiler.hpp)"]
        Mark["ProfilerFrameMark()"]
    end
    
    Flavor -- "Tracy" --> TracyFetch
    Flavor -- "Superluminal" --> SuperFind
    
    TracyFetch -->|"IS_TRACY=1"| Scope
    SuperFind -->|"IS_SUPERLUMINAL=1"| Scope
```

**Profiler Options**:
- **Tracy**: Fetched from GitHub during build (`v0.10`). Uses `TRACY_ENABLE`.
- **Superluminal**: Requires local installation of Superluminal Performance API.
- **None**: Profiling macros are compiled out (`DISABLE_PROFILER`).

Sources: [cmake/modules/ProjectConfig.cmake:31-35](), [deps/first/Profiler/CMakeLists.txt:10-49](), [deps/first/Profiler/include/Profiler/Profiler.hpp:3-54]()

### Profiler Macros

The `Profiler.hpp` header defines unified macros that map to the selected profiler's API:

| Macro | Tracy Implementation | Superluminal Implementation |
|-------|----------------------|-----------------------------|
| `ProfilerScope()` | `ZoneScoped` | `PERFORMANCEAPI_INSTRUMENT_FUNCTION()` |
| `ProfilerFrameMark()` | `FrameMark` | `PERFORMANCEAPI_INSTRUMENT_FUNCTION()` |
| `ProfilerSetThreadName(name)` | `tracy::SetThreadName(name)` | `PerformanceAPI::SetCurrentThreadName(name)` |
| `ProfilerScopeColor(color)` | `ZoneScopedC(color)` | `PERFORMANCEAPI_INSTRUMENT_FUNCTION_COLOR(color)` |

Sources: [deps/first/Profiler/include/Profiler/Profiler.hpp:5-35]()

---

## Common Performance Pitfalls for Mod Developers

### Polling in Update Loops
Repeatedly calling `StaticFindObject` or iterating `TFieldRange` in a loop (like `ExecuteInGameThread` or `LoopAsync`) causes significant overhead.
**Optimization**: Cache the result of a find operation once and reuse the pointer.

### Excessive Hooking
Hooking functions that execute every frame (like `AActor::Tick` or `UObject::ProcessEvent`) for every object can cause frame rate drops.
**Optimization**: Use filters within your hooks to exit as early as possible if the context is not relevant.

### Large Memory Usage During Asset Loading
UE4SS can be configured to stop loading assets if memory usage exceeds a threshold during dumping operations.
**Setting**: `MaxMemoryUsageDuringAssetLoading` (default: `85%`)

Sources: [assets/UE4SS-settings.ini:181-184](), [UE4SS/include/SettingsManager.hpp:101](), [UE4SS/src/Mod/LuaMod.cpp:166-175]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [UE4SS/CMakeLists.txt](UE4SS/CMakeLists.txt)
- [UE4SS/include/Mod/LuaMod.hpp](UE4SS/include/Mod/LuaMod.hpp)
- [UE4SS/include/UE4SSProgram.hpp](UE4SS/include/UE4SSProgram.hpp)
- [UE4SS/proxy_generator/CMakeLists.txt](UE4SS/proxy_generator/CMakeLists.txt)
- [UE4SS/proxy_generator/proxy/CMakeLists.txt](UE4SS/proxy_generator/proxy/CMakeLists.txt)
- [UE4SS/src/LuaType/LuaModRef.cpp](UE4SS/src/LuaType/LuaModRef.cpp)
- [UE4SS/src/Mod/LuaMod.cpp](UE4SS/src/Mod/LuaMod.cpp)
- [UE4SS/src/UE4SSProgram.cpp](UE4SS/src/UE4SSProgram.cpp)
- [UVTD/CMakeLists.txt](UVTD/CMakeLists.txt)
- [UVTD/include/UVTD/Helpers.hpp](UVTD/include/UVTD/Helpers.hpp)
- [UVTD/include/UVTD/Symbols.hpp](UVTD/include/UVTD/Symbols.hpp)
- [UVTD/src/Helpers.cpp](UVTD/src/Helpers.cpp)
- [UVTD/src/MemberVarsDumper.cpp](UVTD/src/MemberVarsDumper.cpp)
- [UVTD/src/MemberVarsWrapperGenerator.cpp](UVTD/src/MemberVarsWrapperGenerator.cpp)
- [UVTD/src/SolBindingsGenerator.cpp](UVTD/src/SolBindingsGenerator.cpp)
- [UVTD/src/Symbols.cpp](UVTD/src/Symbols.cpp)
- [UVTD/src/TypeContainer.cpp](UVTD/src/TypeContainer.cpp)
- [UVTD/src/UVTD.cpp](UVTD/src/UVTD.cpp)
- [UVTD/src/UnrealVirtualGenerator.cpp](UVTD/src/UnrealVirtualGenerator.cpp)
- [UVTD/src/VTableDumper.cpp](UVTD/src/VTableDumper.cpp)
- [assets/Changelog.md](assets/Changelog.md)
- [assets/Mods/shared/Types.lua](assets/Mods/shared/Types.lua)
- [deps/first/patternsleuth_bind/src/lib.rs](deps/first/patternsleuth_bind/src/lib.rs)
- [deps/third/CMakeLists.txt](deps/third/CMakeLists.txt)
- [docs/lua-api/classes/mod.md](docs/lua-api/classes/mod.md)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, and abbreviations used throughout the RE-UE4SS project. It serves as a technical reference for onboarding engineers to bridge the gap between Unreal Engine concepts and the UE4SS implementation, providing precise code pointers for each defined term.

---

## Core UE4SS Concepts

### Proxy DLL
A technique used to inject UE4SS into a game process by hijacking a standard system DLL that the game expects to load.
*   **Implementation:** UE4SS typically uses `dwmapi.dll` as a proxy. The proxy contains a `DllMain` that initializes the `UE4SSProgram` orchestrator.
*   **Build Logic:** Managed by build system targets and CMake configurations [UE4SS/CMakeLists.txt:7-7]().
*   **CLI Support:** Users can disable loading via `--disable-ue4ss` or specify a custom path via `--ue4ss-path` [assets/Changelog.md:41-43]().

Sources: [UE4SS/CMakeLists.txt:7-7](), [assets/Changelog.md:41-43]()

### UE4SSProgram
The central singleton orchestrator that manages the lifecycle of the system, including mod loading, event loops, and GUI rendering.
*   **Class:** `RC::UE4SSProgram` [UE4SS/include/UE4SSProgram.hpp:85-85]()
*   **Key Function:** `get_program()` returns the global instance.
*   **Lifecycle:** Manages the `m_event_loop` and `m_render_thread` [UE4SS/include/UE4SSProgram.hpp:107-110]().

Sources: [UE4SS/include/UE4SSProgram.hpp:85-110]()

### MemberVariableLayout
A configuration format (usually `.ini`) used to define the memory offsets of class members when the engine version's reflection data is unavailable or has been stripped.
*   **Generation:** Created by the `MemberVarsDumper` in the UVTD tool [UVTD/src/MemberVarsDumper.cpp:127-139]().
*   **Usage:** UE4SS loads these at runtime to align its internal pointers with the game's memory layout [UE4SS/src/UE4SSProgram.cpp:115-161]().

Sources: [UVTD/src/MemberVarsDumper.cpp:127-139](), [UE4SS/src/UE4SSProgram.cpp:115-161]()

---

## Unreal Engine Terminology in Codebase

### AOB (Array of Bytes) / Pattern Scanning
A method of finding code locations (functions, globals) by searching for a specific sequence of machine code bytes.
*   **Implementation:** Handled by `SinglePassSigScanner` and pattern matching utilities [UE4SS/src/UE4SSProgram.cpp:37-37]().
*   **Usage:** Used to locate runtime addresses for engine singletons and hooks [assets/Changelog.md:68-68]().

Sources: [UE4SS/src/UE4SSProgram.cpp:37-37](), [assets/Changelog.md:68-68]()

### FProperty / XProperty
The Unreal Engine reflection system's representation of a member variable. 
*   **Compatibility:** UE4SS handles various property types including `FEnumProperty`, `FStrProperty`, and `FTextProperty` [UE4SS/src/Mod/LuaMod.cpp:47-51]().

Sources: [UE4SS/src/Mod/LuaMod.cpp:47-51]()

### UFunction Hooking
The process of intercepting calls to Unreal Engine functions.
*   **Mechanism:** UE4SS hooks the engine's internal function execution to provide `Pre` and `Post` callbacks to mods via structures like `LuaUnrealScriptFunctionData` [UE4SS/src/Mod/LuaMod.cpp:101-129]().
*   **Code Pointer:** `lua_unreal_script_function_hook_pre` handles registry lookups for Lua callbacks [UE4SS/src/Mod/LuaMod.cpp:132-137]().

Sources: [UE4SS/src/Mod/LuaMod.cpp:101-137]()

---

## Tooling and Build Terms

### UVTD (Unreal VTable Dumper)
A standalone tool within the monorepo used to process PDB (Program Database) files to extract virtual function offsets and member variable layouts.
*   **Core Logic:** `MemberVarsDumper` processes class records from the TPI stream [UVTD/src/MemberVarsDumper.cpp:12-37]().
*   **PDB Handling:** Uses `RC::UVTD::Symbols` to map and parse the PDB file [UVTD/include/UVTD/Symbols.hpp:185-210]().

Sources: [UVTD/src/MemberVarsDumper.cpp:12-37](), [UVTD/include/UVTD/Symbols.hpp:185-210]()

### USMap & JMap
Mapping file formats used to describe the properties of objects in games that use unversioned properties or full reflection graphs.
*   **Generators:** Handled by `USMapGenerator` and `JMapGenerator` integrations [UE4SS/src/Mod/LuaMod.cpp:37-38]().

Sources: [UE4SS/src/Mod/LuaMod.cpp:37-38]()

---

## System Integration Diagrams

### Conceptual to Code Mapping
"Conceptual to Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1[""TheProxy""]
        N2[""ModLoader""]
        N3[""ReflectionBridge""]
        N4[""OffsetDumper""]
    end

    subgraph "CodeEntitySpace"
        C1[""proxy_generator""]
        C2[""RC::UE4SSProgram""]
        C3[""RC::UEHeaderGenerator""]
        C4[""RC::UVTD::MemberVarsDumper""]
    end

    N1 -->|implemented_by| C1
    N2 -->|orchestrated_by| C2
    N3 -->|logic_in| C3
    N4 -->|logic_in| C4
```
Sources: [UE4SS/include/UE4SSProgram.hpp:85-85](), [UE4SS/src/UE4SSProgram.cpp:36-36](), [UVTD/src/MemberVarsDumper.cpp:12-37](), [UE4SS/CMakeLists.txt:7-7]()

### Lua-to-Unreal Call Flow
"Lua-to-Unreal Call Flow"
```mermaid
sequenceDiagram
    participant L as "LuaScript"
    participant M as "RC::LuaType::UFunction"
    participant C as "call_ufunction_from_lua"
    participant E as "UnrealEngine"

    L->>M: "__call()"
    M->>C: "RC::LuaType::call_ufunction_from_lua"
    C->>C: "ProcessParameters"
    C->>E: "calling_context->ProcessEvent(func, params)"
    E-->>C: "ReturnData"
    C-->>L: "LuaValue"
```
Sources: [UE4SS/src/Mod/LuaMod.cpp:132-167]()

---

## Summary Table of Key Classes

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **Program Root** | `RC::UE4SSProgram` | Main entry point and subsystem manager. [UE4SS/include/UE4SSProgram.hpp:85]() |
| **Lua Wrapper** | `RC::LuaMod` | Class representing a loaded Lua mod and its state. [UE4SS/include/Mod/LuaMod.hpp:32]() |
| **PDB Parser** | `RC::UVTD::Symbols` | Logic for reading and processing Microsoft PDB files. [UVTD/include/UVTD/Symbols.hpp:185]() |
| **Header Gen** | `RC::UEHeaderGenerator` | Generates C++ SDK headers from reflection. [UE4SS/src/UE4SSProgram.cpp:36]() |

Sources: [UE4SS/include/UE4SSProgram.hpp:85-85](), [UE4SS/include/Mod/LuaMod.hpp:32-32](), [UVTD/include/UVTD/Symbols.hpp:185-210](), [UE4SS/src/UE4SSProgram.cpp:36-36]()