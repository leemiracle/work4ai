<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 5 Modding Framework · fetched 2026-11-16 -->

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

