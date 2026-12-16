<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 11 Tutorials and Guides · fetched 2026-11-16 -->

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

