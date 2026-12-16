<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/ps3recomp · page 2 Recompilation Pipeline (Tools) · fetched 2026-11-16 -->

# Recompilation Pipeline (Tools)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/MODULE_STATUS.md](docs/MODULE_STATUS.md)
- [docs/RSX_GRAPHICS.md](docs/RSX_GRAPHICS.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [libs/video/rsx_d3d12_shaders.h](libs/video/rsx_d3d12_shaders.h)

</details>



The `ps3recomp` project includes a Python-based toolchain located in the `tools/` directory [README.md:53-66]() that transforms PlayStation 3 ELF, SELF, and PRX binaries into C source code. This process, known as static recompilation, allows PS3 games to run natively on modern platforms without the overhead of dynamic recompilation or interpretation. This page provides a high-level overview of the tools involved and their roles in the recompilation pipeline. Detailed explanations for each tool and its specific functionalities are provided in dedicated child pages.

The overall pipeline involves several stages, starting from binary analysis and progressing through disassembly, lifting to C code, and finally compilation into a native executable. Each stage is designed to be modular, allowing for independent execution and easier debugging.

## Pipeline Overview

The recompilation process can be visualized as a series of transformations:

```mermaid
graph TD
    A[EBOOT.BIN (encrypted SELF)] --> B{elf_parser.py};
    B -- "ELF structure, imports, exports, segments" --> C{ppu_disasm.py};
    C -- "Assembly listing with control flow info" --> D{ppu_lifter.py};
    D -- "C source files with function pointer table" --> E[CMake + Compiler + ps3recomp_runtime];
    E -- "Native executable" --> F[🎮 Run!];

    subgraph Stage 1: Parse and analyze
        B
    end

    subgraph Stage 2: Disassemble
        C
    end

    subgraph Stage 3: Lift to C
        D
    end

    subgraph Stage 4: Compile
        E
    end
```
Sources: [docs/TOOLS.md:22-52]()

## ELF Parsing and Binary Analysis

The initial step in the recompilation pipeline involves thoroughly analyzing the PS3 binary. This stage is primarily handled by `elf_parser.py`, which can decrypt SELF containers, parse ELF headers, extract segments like `.text`, `.data`, `.rodata`, and `.bss`, and process import/export tables [docs/TOOLS.md:60-71](). It also handles relocation entries and symbol table extraction, producing a structured JSON report of the binary's metadata [docs/TOOLS.md:72-99]().

Additionally, `prx_analyzer.py` is used to analyze PRX (PlayStation Executable) module dependencies and assess High-Level Emulation (HLE) coverage, while `nid_database.py` assists in resolving Function Name IDs (NIDs) [README.md:63-64]().

For details, see [ELF Parsing and Binary Analysis](#2.1).

Sources: [README.md:63-64](), [docs/TOOLS.md:60-99]()

## PPU Disassembly and Lifting

After binary analysis, the PowerPC Unified Processor (PPU) code is disassembled and "lifted" into C source code. `ppu_disasm.py` is responsible for disassembling PowerPC 64-bit machine code, including PS3-specific extensions like VMX/AltiVec SIMD instructions [docs/TOOLS.md:119-140](). It performs control flow analysis to identify function boundaries, branch targets, and jump table patterns [docs/TOOLS.md:170-176]().

The disassembled instructions are then processed by `ppu_lifter.py`, which translates them into equivalent C code [docs/TOOLS.md:179-182](). This tool generates C source files that can be compiled by a standard C/C++ compiler, effectively transforming the low-level assembly into a more portable and readable format.

For details, see [PPU Disassembly and Lifting](#2.2).

Sources: [docs/TOOLS.md:119-140](), [docs/TOOLS.md:170-176](), [docs/TOOLS.md:179-182]()

## SPU Disassembly and Lifting

The Synergistic Processor Units (SPUs) are specialized vector processors within the Cell Broadband Engine. The recompilation pipeline also supports disassembling and lifting SPU code. `spu_disasm.py` handles the decoding of SPU Instruction Set Architecture (ISA) instructions, while `spu_lifter.py` generates C code for SPU functions [README.md:57-58]().

Auxiliary tools like `find_spu_functions.py` help in identifying SPU function boundaries, `extract_spu_images.py` extracts embedded SPU images from PRX/ELF files, and `wrap_spu_elf.py` wraps raw SPU blobs as loadable ELFs [README.md:59-61](). The generated SPU C code often follows a specific trampoline pattern and interacts with the `spu_recomp_register` mechanism for runtime dispatch.

For details, see [SPU Disassembly and Lifting](#2.3).

Sources: [README.md:57-61]()

## Ghidra Integration and Stub Generation

For more advanced analysis, `ps3recomp` can integrate with Ghidra, a software reverse engineering suite. This optional pipeline leverages Ghidra's powerful analysis capabilities to enhance the recompilation process. `ghidra_analyze.py` orchestrates headless Ghidra analysis, while `ExportAnalysisJson.java` is a Ghidra script that exports functions, symbols, and strings into a JSON format.

The exported data is then used by `ghidra_names.py` to generate meaningful names for recompiled code. Finally, `generate_stubs.py` automates the creation of High-Level Emulation (HLE) stubs based on RPCS3 modules, which are crucial for bridging the recompiled game code with the host system's functionalities [README.md:65]().

For details, see [Ghidra Integration and Stub Generation](#2.4).

Sources: [README.md:65]()

---

