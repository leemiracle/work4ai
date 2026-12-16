<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 1 Overview · fetched 2026-11-16 -->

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

