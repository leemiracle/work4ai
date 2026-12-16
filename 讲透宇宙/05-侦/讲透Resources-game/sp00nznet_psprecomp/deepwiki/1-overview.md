<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/psprecomp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [tools/allegrexrecomp/CMakeLists.txt](tools/allegrexrecomp/CMakeLists.txt)
- [tools/allegrexrecomp/emit.h](tools/allegrexrecomp/emit.h)

</details>



`psprecomp` is an open-source toolkit designed for the static recompilation of PlayStation Portable (PSP) games into native executables. Instead of interpreting or JIT-compiling MIPS Allegrex instructions at runtime, `psprecomp` translates PSP binaries ahead of time into readable, standard C code that links against a native runtime library and compiles with any modern C compiler. 

For further details on how to set up the project and build targets, see [Getting Started and Build System](#1.1). For details on executing toolchain commands, see [CLI Usage (allegrexrecomp)](#1.2). For practical steps on getting a game to boot and run, see [Bring-Up Guide](#1.3).

## System Architecture Map

The project is structured into two main components: an offline analysis and code-generation pipeline (`tools/allegrexrecomp`) and a companion runtime library (`src` and `include/psprecomp`) providing CPU context, memory mapping, dispatch tables, VFPU emulation, and High-Level Emulation (HLE) firmware services.

### Diagram: High-Level Architecture Map

```mermaid
graph TD
    subgraph Toolchain ["Static Toolchain (tools/allegrexrecomp/)"]
        Container["Container Peeling & Crypto<br/>container.c / keys.c / kirk.c"] --> Decode["Instruction Decoder<br/>decode.c"]
        Decode --> Analyze["Function Analysis & Discovery<br/>analyze.c"]
        Analyze --> Emit["C Code Emitter<br/>emit.c / emit.h"]
    end

    subgraph Runtime ["Native Runtime (src/ & include/psprecomp/)"]
        CPU["CPU State & Helpers<br/>src/cpu.c"]
        Mem["Memory Map & Auditing<br/>src/mem.c"]
        Dispatch["Dispatch & Tracing<br/>src/dispatch.c"]
        VFPU["VFPU Runtime<br/>src/vfpu.c"]
        HLE["HLE Firmware Layer<br/>src/hle/"]
    end

    Emit --> GeneratedC["Generated C Files<br/>_funcs.h, _funcs_NNN.c"]
    GeneratedC --> Runtime
    Runtime --> HostApp["Native Executable"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [README.md:80-111](), [tools/allegrexrecomp/emit.h:38-42]()

---

## Recompilation and Execution Flow

The transformation pipeline converts a retail PSP disk image or package into a compiled native application through container peeling, cryptographic decryption, MIPS instruction decoding, control-flow graph analysis, and C source emission.

### Diagram: Compilation and Runtime Pipeline

```mermaid
graph LR
    ISO["game.iso"] -->|allegrexrecomp| PBP["EBOOT.BIN / PBP"]
    PBP -->|Decrypt| ELF["PRX / ELF32"]
    ELF -->|allegrexrecomp| CFiles["Generated C Code"]
    CFiles -->|gcc / clang| NativeExe["Native Binary"]
    NativeExe -->|Links to| RuntimeLib["psp_dispatch & HLE"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [README.md:117-130]()

---

## Child Pages Reference

- **[Getting Started and Build System](#1.1)**: Details CMake targets, compilation options such as `PSPRECOMP_REAL_THREADS`, submodule usage, platform linking requirements, and CI workflows.
- **[CLI Usage (allegrexrecomp)](#1.2)**: Covers `allegrexrecomp` command-line options (`info`, `ls`, `extract`, `dis`, `cover`, `funcs`, `emit`, `dump`, `decrypt`) and typical workflows.
- **[Bring-Up Guide](#1.3)**: Explains game bring-up procedures, handling `module_start`, dispatch misses, heap and reentrancy configurations, and stack balance debugging.

Sources: [README.md:1-130]()

---

