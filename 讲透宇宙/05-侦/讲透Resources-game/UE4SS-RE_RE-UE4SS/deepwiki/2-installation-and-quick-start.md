<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 2 Installation and Quick Start · fetched 2026-11-16 -->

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

