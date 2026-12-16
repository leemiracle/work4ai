<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/psxrecomp · page 2 Recompiler (Static MIPS-to-C Translation) · fetched 2026-11-16 -->

# Recompiler (Static MIPS-to-C Translation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bios/SCPH5500.toml](bios/SCPH5500.toml)
- [bios/SCPH5501.toml](bios/SCPH5501.toml)
- [generated/SCPH1001_dispatch.c](generated/SCPH1001_dispatch.c)
- [generated/SCPH1001_full.c](generated/SCPH1001_full.c)
- [recompiler/include/code_generator.h](recompiler/include/code_generator.h)
- [recompiler/seeds/phase2_ghidra_seeds.json](recompiler/seeds/phase2_ghidra_seeds.json)
- [recompiler/seeds/phase2_ghidra_seeds_SCPH5500.json](recompiler/seeds/phase2_ghidra_seeds_SCPH5500.json)
- [recompiler/seeds/phase2_ghidra_seeds_SCPH5501.json](recompiler/seeds/phase2_ghidra_seeds_SCPH5501.json)
- [recompiler/src/code_generator.cpp](recompiler/src/code_generator.cpp)
- [recompiler/src/config_loader.cpp](recompiler/src/config_loader.cpp)
- [recompiler/src/config_loader.h](recompiler/src/config_loader.h)
- [recompiler/src/full_function_emitter.cpp](recompiler/src/full_function_emitter.cpp)
- [recompiler/src/main_cli.cpp](recompiler/src/main_cli.cpp)
- [recompiler/src/main_psx.cpp](recompiler/src/main_psx.cpp)
- [recompiler/src/strict_translator.cpp](recompiler/src/strict_translator.cpp)
- [recompiler/tests/test_cli_project_packaging.py](recompiler/tests/test_cli_project_packaging.py)
- [runtime/include/debug_server.h](runtime/include/debug_server.h)
- [runtime/include/dirty_ram_interp.h](runtime/include/dirty_ram_interp.h)
- [runtime/include/gpu.h](runtime/include/gpu.h)
- [runtime/include/psx_bios_known_images.h](runtime/include/psx_bios_known_images.h)
- [runtime/src/dirty_ram_interp.c](runtime/src/dirty_ram_interp.c)
- [runtime/src/gpu.c](runtime/src/gpu.c)
- [runtime/src/main.cpp](runtime/src/main.cpp)
- [tools/build_cli.py](tools/build_cli.py)

</details>



This section provides a high-level overview of the offline static recompiler subsystem within the PSXRecomp project. The primary focus of this subsystem is the transformation of PlayStation 1 MIPS executable code into C source code via a static translation pipeline, which is then compiled and linked with a native runtime. This chapter introduces the main offline recompiler tools, explains their roles in the translation pipeline, and connects to detailed sub-pages covering each aspect of the recompiler in depth.

---

## Purpose and Scope of the Recompiler

The static recompiler translates PS1 MIPS machine code into C source code offline, before runtime. This approach contrasts with dynamic recompilation or interpretation and enables better performance and easier debugging through generated readable C code.

The recompiler workflow produces:
- **Emitter source code** representing each translated function or dispatch block.
- **Generated C code files** that are then compiled by a native C compiler.
- A **native runtime** that manages CPU state, BIOS interfaces, peripheral emulation, interrupts, and scheduling to faithfully reproduce PS1 behavior.

The recompiler tools operate offline and generate C sources based on:
- The **main game executable (PS1-EXE)** or BIOS ROM image.
- Configuration manifests describing function discovery, overlays, BIOS layouts, and various annotation sites.
- Analysis data including function seeds, control-flow graphs, and discovered basic blocks.

The generated C sources include both:
- The **bulk game code emitter(s)** converted from static PS1-EXE code.
- The **BIOS emitter(s)**, generated separately with special address models and HLE hooks.

---

## Offline Recompiler Tools: psxrecomp-game, psxrecomp-bios, and psxrecomp-analyze

The recompiler offline pipeline is orchestrated primarily by three command-line tools, each focusing on distinct input targets:

| Tool              | Role                                                                                     | Output                           |
|-------------------|------------------------------------------------------------------------------------------|---------------------------------|
| `psxrecomp-game`  | Parses a PS1 game executable, performs function discovery and full code generation.       | Generated C files for game code  |
| `psxrecomp-bios`  | Processes BIOS ROM images to produce an HLE-capable, segment-aware full BIOS emitter.     | BIOS C source implementing BIOS |
| `psxrecomp-analyze`| Runs analysis passes such as reachable function discovery and control-flow graph building.| Analysis databases, seeds        |

### psxrecomp-game

- Reads a PlayStation EXE file and optional seeds files describing function entry points.
- Performs static function discovery, control-flow analysis, and alias grouping.
- Produces functional C emitter files for the entire game's codebase.
- Supports segment- and overlay-aware translation to enable runtime overlays.
- Implements guards against stale static dispatch and segment misalignments.
- Supports instrumentation for widescreen rendering and mod hooks.

### psxrecomp-bios

- Uses specialized BIOS profiles describing address relocations and HLE anchors.
- Generates a full C recompiled BIOS image, including dispatch-entry points.
- Emits BIOS-specific function names with a profile-driven symbol namespace.
- Applies BIOS address models for code relocations in RAM windows.
- Produces emitter code that integrates with the runtime's BIOS backend and HLE system.

### psxrecomp-analyze

- Performs program analysis necessary for reliable code generation.
- Handles PS1-EXE parsing, reachable function identification, and CFG extraction.
- Produces function discovery seeds and dispatch-miss entry points.
- Supports integration with external tools like Ghidra by emitting seed files.
- Provides the foundation for subsequent codegen and emission passes.

---

## The Static Translation Pipeline Overview

The recompiler transform pipeline can be viewed as a multi-stage processing flow that produces native C implementations of PS1 machine code. The stages include:

```mermaid
flowchart TD
    EXE[PlayStation EXE / BIOS ROM input]
    ANALYZE[psxrecomp-analyze]
    FUNCTION_DISCOVERY[Function & CFG Discovery]
    CONFIG[Load game/bios config toml]
    CODEGEN[Code Generation (code_generator.cpp)]
    EMITTERS[Emitter Classes]
    EMIT_C[Emit C Source files]
    BUILD[Native Compilation & Linking]
    RUNTIME[Runtime (native code)]
    
    EXE --> ANALYZE
    ANALYZE --> FUNCTION_DISCOVERY
    FUNCTION_DISCOVERY --> CONFIG
    CONFIG --> CODEGEN
    CODEGEN --> EMITTERS
    EMITTERS --> EMIT_C
    EMIT_C --> BUILD
    BUILD --> RUNTIME
```

- **Inputs:** Include PS1 EXE or BIOS ROM files plus their respective TOML configurations.
- **Analysis Phase:** Determines function entry points and internal control-flow, producing seeds.
- **Code Generation:** Translates MIPS instructions into C functions with control-flow constructs.
- **Emission:** Formats code into C source with function bodies, dispatch entry points, and segment-aware overlays.
- **Runtime Integration:** Compiled C code is linked with a PSXRecomp runtime implementing CPU, GPU, and device simulation.

---

## Code Entity to System Name Mapping

To clarify the correspondence between natural language components and code entities, these diagrams map the main concepts to their associated files and functions.

### Mapping of Offline Tools to Code Entities

```mermaid
graph TB
    A["psxrecomp-game CLI"] --> B[main_psx.cpp]
    B --> C[FunctionAnalysisResult (function_analysis.h)]
    B --> D[CodeGenerator class (code_generator.cpp)]
    D --> E[game_dispatch_emitter.cpp]
    
    F["psxrecomp-bios CLI"] --> G[full_function_emitter.cpp]
    G --> H[BiosAddressModel (bios_address_model.h)]
    G --> I[BiosConfig (config_loader.h)]
    
    J["psxrecomp-analyze CLI"] --> K[function_analysis.cpp]
    K --> L[ControlFlowGraph (control_flow.h)]
    K --> M[PS1ExeParser (ps1_exe_parser.h)]
```

**Notes:**

- `main_psx.cpp` contains the `main()` entry for `psxrecomp-game`, parsing CLI options and dispatching to generation.
- `full_function_emitter.cpp` implements BIOS-specific static C emitter logic.
- `code_generator.cpp` contains the main game code emitter logic, including segment awareness and guarded MIPS patching.
- `function_analysis.cpp` and `control_flow.h` represent the program analysis core.
- `ps1_exe_parser.h` enables PS1 executable parsing.

### Translation Pipeline Classes & Files

```mermaid
flowchart LR
    PS1_EXE["PS1 EXE/BIOS ROM"] -->|Parsing| PS1ExeParser

    PS1ExeParser --> FuncDiscovery[Function Discovery]
    FuncDiscovery --> CFG[Control-Flow Graph]
    
    CFG --> CodeGen["CodeGenerator"]
    CodeGen --> Emitter["Emitters (FullFunctionEmitter, StrictTranslator, GameDispatchEmitter)"]
    Emitter --> CSource["Generated C Source"]
    CSource -->|Compiled| Runtime["PSXRecomp Runtime"]

    subgraph Analysis
        direction TB
        FuncDiscovery
        CFG
    end

    subgraph Generation
        direction TB
        CodeGen
        Emitter
    end
```

---

## Relation to Child Pages

This section serves as a gateway to more detailed discussions of the subcomponents of the recompiler:

- [Program Analysis & Function Discovery](#2.1)  
  Comprehensive description of PS1-EXE parsing, reachable function detection, and control-flow/basic-block analysis that feeds the code generator.

- [Code Generation & Emitters](#2.2)  
  Detailed explanation of the `FullFunctionEmitter`, `StrictTranslator`, code generation configuration and hash sources, segment-aware emission targeting dynamic overlays, and guarded MIPS patch insertion.

- [BIOS Recompilation](#2.3)  
  In-depth look at BIOS-specific recompiler address models, TOML profiles, emitter fingerprinting, the generation of the BIOS dispatch C, HLE anchors, and integration with the runtime BIOS module.

For implementation and development, consult those child pages for details of algorithms, data structures, and emitter design. This page focuses on the high-level pipeline and tool roles.

---

## Summary

The PSXRecomp static recompiler represents a sophisticated, multi-tool offline pipeline to transform PS1 MIPS binaries into native C code. The principal tools—`psxrecomp-game`, `psxrecomp-bios`, and `psxrecomp-analyze`—combine detailed function discovery, program analysis, and codegen to create an efficiently compilable C implementation of both game and BIOS code. This output integrates with a native runtime framework emulating PS1 devices faithfully and efficiently.

---

Sources:  
- `recompiler/src/main_psx.cpp:1-165`  
- `recompiler/src/code_generator.cpp:1-153`  
- `recompiler/src/full_function_emitter.cpp:1-162`  
- `recompiler/src/config_loader.h:1-146`  
- `runtime/src/main.cpp:1-197`

---

