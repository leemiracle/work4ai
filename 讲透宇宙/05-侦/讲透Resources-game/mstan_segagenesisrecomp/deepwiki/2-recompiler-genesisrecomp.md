<!-- source: DeepWiki mcp.deepwiki.com · repo mstan/segagenesisrecomp · page 2 Recompiler (GenesisRecomp) · fetched 2026-11-16 -->

# Recompiler (GenesisRecomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [THIRD-PARTY-LICENSES.md](THIRD-PARTY-LICENSES.md)
- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [recompiler/src/code_generator.c](recompiler/src/code_generator.c)
- [recompiler/src/main_genesis.c](recompiler/src/main_genesis.c)
- [runner/include/genesis_runtime.h](runner/include/genesis_runtime.h)
- [tools/package_release.py](tools/package_release.py)

</details>



## Purpose and Scope

The `GenesisRecomp` tool is a static ahead-of-time (AOT) translator designed to convert Sega Genesis, Mega Drive, and Sega CD 68000-series machine code into clean, native C translation units [README.md:11-14, recompiler/CMakeLists.txt:17-23]. Operating as a command-line utility defined in `recompiler/src/main_genesis.c`, the recompiler processes ROM binaries, applies game-specific configurations and function annotations, and emits modular C source files (`_decls.h`, `_partN.c`, and `_dispatch.c`) that integrate directly with the native runner environment [recompiler/src/main_genesis.c:2-8].

This parent page provides a high-level overview of the static recompilation pipeline. Detailed technical specifications are organized into the child pages linked below.

```mermaid
graph TD
    subgraph "Natural Language Space: Static Translation Pipeline"
        A["ROM Input and Parsing"] --> B["Game Configuration and Annotations"]
        B --> C["Control-Flow Discovery"]
        C --> D["Instruction Decoding and Validation"]
        D --> E["C Code Generation and Runtime Binding"]
    end
    subgraph "Code Entity Space: Recompiler Implementation"
        F["rom_parser.c"] --> G["game_config.c"]
        G --> H["function_finder.h"]
        H --> I["m68k-recomp-core"]
        I --> J["code_generator.c & main_genesis.c"]
    end
    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
Sources: `README.md:11-20`, `recompiler/CMakeLists.txt:17-23`, `recompiler/src/main_genesis.c:2-8`

---

## 2.1 ROM Parsing, Game Config and Function Discovery

The initialization phase of the static recompiler reads raw cartridge images and structures their metadata. The module `rom_parser.c` validates ROM sizing, extracts header identifiers, and captures initial vector tables (`initial_sp`, `initial_pc`) [recompiler/src/main_genesis.c:121-133]. Concurrently, `game_config.c` loads targeted TOML configurations (`game.toml`) specifying output prefixes, jump tables, and RAM layout specifications [recompiler/src/main_genesis.c:135-147]. Control-flow function discovery (`function_finder.h`) utilizes these configurations alongside CSV annotations (`annotations.h`) to identify subroutine boundaries and cross-reference branch targets across the guest address space [recompiler/src/main_genesis.c:18-23, 167-186].

For details, see [ROM Parsing, Game Config and Function Discovery](#2.1).

Sources: `recompiler/src/main_genesis.c:18-23, 121-186`, `recompiler/CMakeLists.txt:17-23`

---

## 2.2 M68K Decoder and Validation

Once function boundaries and instruction streams are delineated, the decoding engine processes individual Motorola 68000 instructions. Leveraging the vendored `m68k-recomp-core` submodule, the decoder handles complex addressing modes—such as register indirect with displacement and brief/long index extensions—while translating opcodes into intermediate representations [recompiler/CMakeLists.txt:6-10]. Diagnostic utilities (`codegen_diag.h`) and test harnesses monitor translation safety, reporting unsupported instruction patterns or diagnostic coverage metrics during the build phase [recompiler/src/main_genesis.c:21].

For details, see [M68K Decoder and Validation](#2.2).

Sources: `recompiler/CMakeLists.txt:6-10`, `recompiler/src/main_genesis.c:21`

---

## 2.3 Code Generation and the Runtime ABI

The downstream phase of the translator transforms intermediate instruction graphs into standard C translation units. Managed via `code_generator.c` (which forwards to the `m68k-recomp-core` profile implementation), the generator produces partitioned source files (`_part0.c` through `_partN-1.c`), a centralized dispatcher (`_dispatch.c`), and header declarations [recompiler/src/main_genesis.c:2-8, recompiler/src/code_generator.c:1-3]. Generated native code relies strictly on the runtime contract defined in `runner/include/genesis_runtime.h`, interacting with CPU state structures (`M68KState`), memory access primitives (`m68k_read*`, `m68k_write*`), and tail-call dispatchers [runner/include/genesis_runtime.h:15-23, 72-90].

For details, see [Code Generation and the Runtime ABI](#2.3).

Sources: `recompiler/src/main_genesis.c:2-8`, `recompiler/src/code_generator.c:1-3`, `runner/include/genesis_runtime.h:1-91`

---

## 2.4 M68kStepRecomp: Explicit-PC Step Modules

In addition to the standard cartridge pipeline, the recompiler framework includes an alternative target: `M68kStepRecomp` (`src/main_step.c`) [recompiler/CMakeLists.txt:34-37]. This module builds explicit-PC, context-bound translation units specifically tailored for auxiliary execution contexts, such as original programs and RAM overlays utilized by Sega CD native components [recompiler/CMakeLists.txt:33-37].

For details, see [M68kStepRecomp: Explicit-PC Step Modules](#2.4).

Sources: `recompiler/CMakeLists.txt:33-37`

---

## 2.5 Z80 Static Recompilation

To support secondary sound and co-processor hardware present in the Sega Genesis architecture, the compilation pipeline integrates Z80 static recompilation cores. Working in tandem with the runner's `z80_recomp` shims and the `superzazu/z80` execution environment, this subsystem translates sound-CPU code into native instructions [THIRD-PARTY-LICENSES.md:12-13, 35-36].

For details, see [Z80 Static Recompilation](#2.5).

Sources: `THIRD-PARTY-LICENSES.md:12-13, 35-36`

---

```mermaid
graph TD
    subgraph "Execution Flow: GenesisRecomp to Runner"
        A["rom_parse(rom_path)"] --> B["game_config_load(game_path)"]
        B --> C["annotations_load(ann_path)"]
        C --> D["function_finder_run()"]
        D --> E["code_generator_emit()"]
        E --> F["Emits _decls.h, _partN.c, _dispatch.c"]
        F --> G["runner/ links generated C with genesis_runtime.h"]
    end
```
Sources: `recompiler/src/main_genesis.c:121-189`, `recompiler/src/code_generator.c:1-3`, `runner/include/genesis_runtime.h:1-5`

---

