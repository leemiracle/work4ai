<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 13 Glossary · fetched 2026-11-16 -->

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