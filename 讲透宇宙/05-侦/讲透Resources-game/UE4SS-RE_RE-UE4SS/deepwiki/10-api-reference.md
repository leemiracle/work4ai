<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 10 API Reference · fetched 2026-11-16 -->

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

