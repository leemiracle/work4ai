<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/psxrecomp · page 7 Mods and Plugins · fetched 2026-11-16 -->

# Mods and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/MOD_PACKAGES.md](docs/MOD_PACKAGES.md)
- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [runtime/CMakeLists.txt](runtime/CMakeLists.txt)
- [runtime/include/gpu_gl_renderer.h](runtime/include/gpu_gl_renderer.h)
- [runtime/include/mod_packages.h](runtime/include/mod_packages.h)
- [runtime/include/mod_plugins.h](runtime/include/mod_plugins.h)
- [runtime/include/mod_runtime.h](runtime/include/mod_runtime.h)
- [runtime/runtime.cmake](runtime/runtime.cmake)
- [runtime/src/debug_server.c](runtime/src/debug_server.c)
- [runtime/src/gpu_gl_renderer.c](runtime/src/gpu_gl_renderer.c)
- [runtime/src/mod_packages.cpp](runtime/src/mod_packages.cpp)
- [runtime/src/mod_runtime.cpp](runtime/src/mod_runtime.cpp)
- [runtime/tests/test_mod_packages.cpp](runtime/tests/test_mod_packages.cpp)
- [runtime/tests/test_mod_runtime.cpp](runtime/tests/test_mod_runtime.cpp)

</details>



This section provides a high-level overview of the **mod package ecosystem** and the **in-runtime plugin hook architecture** in the psxrecomp project. Mods and plugins enable flexible enhancements and modifications of PlayStation 1 games at runtime or via disc/textual overlays without modifying the original game binaries directly.

The page is a **parent** to detailed child pages covering mod package formats, resolution, manifests, and plugin registrations.

---

## Overview of the Mod Package Ecosystem

The psxrecomp project supports **versioned mod packages** (`.psxmod` archives) which serve as a focus for installation, trust, provenance, and feature grouping. A mod package may expose any number of **independently configurable features**, and players enable or disable these features selectively through the launcher UI.

**Identity and state:**

- Each feature is uniquely identified by a combination of `(package_id, feature_id)` to avoid conflicts.
- The launcher uses these features as the primary units for players to enable or disable mods.
- Mod packages are stored on disk in two **catalog roots**:
  - `mods/bundled/` — readonly, created fresh by each build from framework-built or preloaded title mods.
  - `mods/installed/` — user-installed, mutable mods applied outside of build-time control.
- A user selection state is stored in `mods/state.toml`, which records enabled features and option values for persistence.

**Mod package format and layout:**

- Package manifests support formats versions 1 through 8, supporting complex patching and overlays.
- The **resolution phase** selects the effective mod application plan based on the current game executable SHA256, disc SHA256, user settings, and mod manifest constraints.
- Mods may patch:
  - The main executable image,
  - Raw disc sectors or user disc overlays,
  - Provide guest functions or other resources bound within the runtime.

**Build integration:**

- Titles declare their mod package directory via `PRELOADED_MODS_DIR` in CMake, which is staged (wiped and copied) into `mods/bundled` on each build.
- The build system validates mod catalog integrity and layout, preventing silent misconfigurations.
- Framework **builtin mods** ship by default but may be excluded explicitly by a title to avoid conflicts or shipping unwanted features.

For details on mod package structure, manifest formats, resolutions, overlays, and packaging, see the child page: [Mod Packages and Resolution](#7.1).

---

## Runtime Plugin Hook Architecture

The runtime supports a **plugin registration API** exposing hooks within the emulation and rendering pipelines to dynamically extend or modify behavior at runtime. Plugins can be:

- **Statically linked** (trusted) plugins registered in C code,
- **Resident mods** activated dynamically by the mod resolution plan,
- Accessors for **guest services**, mod-defined guest functions,
- Texture bank management for OpenGL and other enhancements.

**Hook types and registration:**

- **Activation hooks:** Called once when a mod or plugin is enabled.
- **VBlank hooks:** Called each vertical blank interrupt (VBlank) during emulation.
- **Savestate restore hooks:** Called after guest state is restored, before normal execution resumes.
- **Function-entry hooks:** Registered to intercept execution at specific guest code addresses, allowing callbacks to modify or replace the original guest function.
- **Instruction hooks:** Guarded callbacks executed immediately before specific MIPS instructions run, allowing inspection and modification of live instructions.
- **Render pass hooks:** Plugins may participate during GPU render pass phases with fine control over rendering behavior.
- **Guest function plugins:** Provide native replacements or extended guest functions at reserved address ranges (0x0F000000..0x0FFFFFFF).

**API and state management:**

- Hook sets are flattened and optimized for fast lookup in the runtime, ensuring efficient dispatch for function-entry and instruction hooks.
- Active hooks and plugins are maintained per the current mod resolution plan, rebuilt on mod activation.
- Callback scope objects manage nested guest calls and VBlank interactions carefully, preserving consistent runtime state.
- Texture bank management allows mods to define immutable texture assets that may be used by registered plugins directly in the OpenGL backend.
- The runtime publishes counters and events to trusted plugins for observability and diagnostics.

For detailed API reference and examples of built-in mods and plugin usage, see the child page: [Plugin Hook APIs and Built-in Mods](#7.2).

---

## Relationship Between Mods and Plugins

- **Mod packages** primarily provide declarative descriptors (manifest.toml), overlays, patches, and metadata that the **mod resolver** uses to build an active plan for runtime.
- This **resolution plan** activates a select set of plugin callbacks and applies overlays dynamically to the disc image or executable image text, applying sandboxed and guarded patches.
- Plugins implement the logic behind features declared in mod packages, hooking into runtime systems (CPU instructions, function entries, rendering) to alter game behavior.
- The layered design separates static package management and runtime hook dispatch for maximal flexibility and minimal coupling.

---

## Summary Diagram: Mod Ecosystem to Runtime Interaction

```mermaid
flowchart TB
    A[Mod Package (.psxmod archive)] -->|Manifest.toml + Features| B[Mod Catalog: Bundled/Installed]
    B --> C[Mod Resolution Phase]
    C -->|Active mod plan and enabled features| D[ModRuntime State]
    D --> E[Activate Plugin Hooks & Overlays]
    E --> F[Runtime Plugin Callbacks]
    E --> G[Disc and Executable Overlays]
    F --> H[Function Entry Hooks]
    F --> I[Instruction Hooks]
    F --> J[Guest Function Plugins]
    F --> K[VBlank and Savestate Hooks]
    F --> L[Texture Bank Services]
    H --> M[CPUState Manipulation]
    I --> M
```

---

## Summary Diagram: Plugin Hook API Structure in Code

```mermaid
classDiagram
    class PSXModActivationCallback {
        <<function pointer>>
        + void callback()
    }
    class PSXModVBlankCallback {
        <<function pointer>>
        + void callback()
    }
    class PSXModFunctionEntryCallback {
        <<function pointer>>
        + void callback(CPUState* cpu, uint32_t address)
    }
    class PSXModFunctionFilterCallback {
        <<function pointer>>
        + int callback(CPUState* cpu, uint32_t address)
    }
    class PSXModInstructionPlugin {
        + int psx_mod_register_instruction_plugin(id, address, expected, callback)
    }
    class ModResolution {
        + std::vector<Plugin> plugins
    }
    class RuntimeMods {
        - ModResolution plan
        - std::vector<ActiveFunctionEntryHook> function_hooks
    }
    class mod_runtime.cpp {
        + build_function_entry_hooks()
        + clear_function_entry_hooks()
    }

    PSXModActivationCallback <|-- RuntimeMods
    PSXModVBlankCallback <|-- RuntimeMods
    PSXModFunctionEntryCallback <|-- RuntimeMods
    PSXModFunctionFilterCallback <|-- RuntimeMods

    RuntimeMods o-- ModResolution
    RuntimeMods ..> mod_runtime.cpp : manages
```

The plugin callbacks are defined in `runtime/include/mod_plugins.h` and managed primarily by routines in `runtime/src/mod_runtime.cpp` that build and dispatch hooks from the active mod resolution plan.

---

## Next Steps: Detailed Subtopics

- **Mod Packages and Resolution (#7.1):** Learn about manifest versions, catalog structure, package sources, overlay data, and the complete mod resolution plan including writes and patching logic.
- **Plugin Hook APIs and Built-in Mods (#7.2):** Explore the concrete API functions for registering various hooks, guest service contracts, resident plugins, texture bank handling, and built-in PGXP and display-control mods.

---

# References and Sources

- `runtime/include/mod_plugins.h` [runtime/include/mod_plugins.h:1-116]()
- `runtime/src/mod_runtime.cpp` [runtime/src/mod_runtime.cpp:1-185]()
- `runtime/src/mod_packages.cpp` [runtime/src/mod_packages.cpp:1-207]()
- `docs/MOD_PACKAGES.md` [docs/MOD_PACKAGES.md:1-142]()
- `runtime/CMakeLists.txt` [runtime/CMakeLists.txt:1-119]()

These files provide most of the detailed code APIs for mod package parsing, plugin hook management, and runtime state, as well as user-facing mod package layout and integration.

---

This page introduces the big picture of mods and plugins in psxrecomp. For technical details, please see the dedicated child pages.

---

