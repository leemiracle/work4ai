<!-- source: DeepWiki mcp.deepwiki.com · repo N64Recomp/N64ModernRuntime · page 5 Modding System · fetched 2026-11-16 -->

# Modding System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librecomp/include/librecomp/mods.hpp](librecomp/include/librecomp/mods.hpp)
- [librecomp/src/mods.cpp](librecomp/src/mods.cpp)

</details>



The N64ModernRuntime modding system provides a robust framework for extending recompiled N64 games. It supports both runtime MIPS recompilation and native code execution (C/C++), allowing for deep integration with the game's logic, memory, and hardware state. The system is built around the `.nrm` (N64 Recomp Mod) format and a multi-layered loading pipeline that ensures dependency safety and performance.

### Modding Architecture Overview

The modding framework operates in three primary layers, managed by the `recomp::mods` namespace:

1.  **Discovery and Manifest Parsing**: Scanning for mods in the `mods/` directory, validating their `mod.json` manifests, and resolving dependencies.
2.  **Code Loading and Injection**: Loading mod binaries into RDRAM, performing symbol relocation, and patching the game's original functions to redirect execution to modded code.
3.  **Runtime Hooking and Events**: Executing mod-defined logic at specific function entry/exit points and dispatching events (e.g., frame updates, input polling).

#### The Mod Life Cycle

```mermaid
graph TD
    subgraph Discovery ["1. Discovery & Manifest Parsing"]
        A["Scan mods/ directory"] --> B["Open ModFileHandle"]
        B --> C["Parse mod.json"]
        C --> D["Validate Game ID & Version"]
    end

    subgraph Loading ["2. Code Loading & Injection"]
        D --> E["Resolve Dependencies"]
        E --> F["Allocate Mod RDRAM"]
        F --> G["Load Binary & Symbols"]
        G --> H["Apply Relocations"]
        H --> I["Patch MIPS Functions"]
    end

    subgraph Runtime ["3. Runtime Hooking & Events"]
        I --> J["Register Event Callbacks"]
        J --> K["Install Function Hooks"]
        K --> L["Game Loop Execution"]
        L --> M["recomp_trigger_event"]
        L --> N["run_hook (Entry/Return)"]
    end
```

**Sources:**
- [librecomp/src/mods.cpp:252-258]() (Mod path constants)
- [librecomp/include/librecomp/mods.hpp:67-134]() (Error enumerations for lifecycle stages)
- [librecomp/include/librecomp/mods.hpp:175-203]() (`ModFileHandle` abstractions)

---

### Core Components

The system bridges high-level mod metadata with low-level runtime execution through several key entities.

| Entity | Role |
| :--- | :--- |
| `mod.json` | The manifest file defining metadata, dependencies, and native libraries. |
| `ModFileHandle` | Abstract interface for reading mod contents from either a `.nrm` (ZIP) or a loose folder. |
| `LiveRecompilerCodeHandle` | Manages MIPS-based mod code that is recompiled at runtime. |
| `DynamicLibraryCodeHandle` | Manages native `.dll`, `.so`, or `.dylib` libraries exported by the mod. |
| `HookDefinition` | Defines a target VRAM address and whether to hook at function entry or return. |

#### Code Entity Mapping

This diagram illustrates how the logical modding concepts map to specific classes and functions in the codebase.

```mermaid
classDiagram
    class ModContext {
        +ModDetails details
        +std::unique_ptr~CodeHandle~ code_handle
        +Config config
        +load_code()
    }
    class ModFileHandle {
        <<interface>>
        +read_file()
        +file_exists()
    }
    class ZipModFileHandle {
        +mz_zip_archive archive
    }
    class LooseModFileHandle {
        +filesystem::path root_path
    }
    class HookDefinition {
        +uint32_t section_rom
        +uint32_t function_vram
        +bool at_return
    }

    ModContext *-- ModFileHandle
    ModFileHandle <|-- ZipModFileHandle
    ModFileHandle <|-- LooseModFileHandle
    ModContext *-- HookDefinition
```

**Sources:**
- [librecomp/include/librecomp/mods.hpp:175-203]() (`ModFileHandle` and implementations)
- [librecomp/include/librecomp/mods.hpp:40-47]() (`HookDefinition`)
- [librecomp/include/librecomp/mods.hpp:216-248]() (`ModDetails` and `ModContext` structures)

---

### Subsystem Details

The modding system is divided into four functional areas, each covered in detail on its own page:

#### [5.1 Mod Manifest and Discovery](#)
Focuses on the initial phase of mod loading. It describes the `mod.json` schema, how the runtime uses `miniz` to read `.nrm` archives via `ZipModFileHandle`, and the validation logic that prevents incompatible mods from loading.
*   **Key Symbols**: `ModOpenError`, `parse_manifest`, `ModDetails`.

#### [5.2 Mod Loading and Code Injection](#)
Covers the technical process of bringing mod code into the game's memory space. This includes allocating memory in the `mod_rdram` region, resolving symbols against the base game, and the architecture-specific `patch_func` which writes jumps in host memory (x86_64/ARM64) to redirect N64 function calls.
*   **Key Symbols**: `load_mods`, `R_MIPS_32`, `patch_func`, `DynamicLibraryCodeHandle`.

#### [5.3 Mod Hooks and Events](#)
Details the runtime execution framework. It explains how `recomp_trigger_event` notifies mods of game state changes and how the `HookDefinition` system allows mods to wrap or replace original game functions without modifying the original binary.
*   **Key Symbols**: `run_hook`, `recomp_trigger_event`, `hook_contexts`, `recomphook_get_return_value`.

#### [5.4 Mod Configuration API](#)
Explains how mods can expose user-adjustable settings. It covers the `ConfigSchema` (Enum, Number, String, Bool), the thread-safe `ModConfigQueue` for saving changes, and the API functions available to mod code for retrieving these values.
*   **Key Symbols**: `ConfigOption`, `ConfigValueVariant`, `recomp_get_config_int`.

---

### Mod Storage and Paths

Mods are stored in a specific directory structure relative to the executable:
*   **`mods/`**: Contains `.nrm` files or subfolders for each mod. [librecomp/include/librecomp/mods.hpp:64]()
*   **`mod_config/`**: Contains `.json` files storing the user's saved configuration for each mod. [librecomp/include/librecomp/mods.hpp:65]()

The runtime uses `read_json_with_backups` to ensure that if a configuration file is corrupted during a crash, a backup is used to restore settings. [librecomp/src/mods.cpp:28-41]()

**Sources:**
- [librecomp/src/mods.cpp:252-258]() (Internal mod file paths)
- [librecomp/include/librecomp/mods.hpp:64-65]() (Directory constants)

---

