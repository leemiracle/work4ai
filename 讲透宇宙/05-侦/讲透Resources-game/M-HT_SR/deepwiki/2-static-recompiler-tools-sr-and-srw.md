<!-- source: DeepWiki mcp.deepwiki.com · repo M-HT/SR · page 2 Static Recompiler Tools (SR and SRW) · fetched 2026-11-16 -->

# Static Recompiler Tools (SR and SRW)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR-games/Albion/SR/bssborder.csv](SR-games/Albion/SR/bssborder.csv)
- [SR-games/Albion/SR/compact_source.py](SR-games/Albion/SR/compact_source.py)
- [SR-games/Albion/SR/compact_source_arm.py](SR-games/Albion/SR/compact_source_arm.py)
- [SR/README.md](SR/README.md)
- [SR/SR_basic.c](SR/SR_basic.c)
- [SR/SR_defs.h](SR/SR_defs.h)
- [SR/SR_full.c](SR/SR_full.c)
- [SR/SR_full_arm_instr.c](SR/SR_full_arm_instr.c)
- [SR/SR_full_llasm_instr.c](SR/SR_full_llasm_instr.c)
- [SR/SR_loader.c](SR/SR_loader.c)
- [SR/SR_main.c](SR/SR_main.c)
- [SR/SR_vars.h](SR/SR_vars.h)
- [SR/llasm-support/llasm.llinc](SR/llasm-support/llasm.llinc)
- [SR/llasm-support/llasm_cmps.c](SR/llasm-support/llasm_cmps.c)
- [SR/llasm-support/llasm_cmps.llinc](SR/llasm-support/llasm_cmps.llinc)
- [SR/llasm-support/llasm_float.llinc](SR/llasm-support/llasm_float.llinc)
- [SR/udis86_dep.c](SR/udis86_dep.c)
- [SRW/README.md](SRW/README.md)
- [SRW/SRW_loader.c](SRW/SRW_loader.c)
- [SRW/SR_basic.c](SRW/SR_basic.c)
- [SRW/SR_defs.h](SRW/SR_defs.h)
- [SRW/SR_full.c](SRW/SR_full.c)
- [SRW/SR_full_llasm_instr.c](SRW/SR_full_llasm_instr.c)
- [SRW/SR_main.c](SRW/SR_main.c)
- [SRW/SR_output.c](SRW/SR_output.c)
- [SRW/judy_helpers.c](SRW/judy_helpers.c)
- [SRW/judy_helpers.h](SRW/judy_helpers.h)
- [SRW/udis86_dep.c](SRW/udis86_dep.c)
- [llasm/llasm.d](llasm/llasm.d)

</details>



The core of the recompilation pipeline consists of two primary tools: **SR** and **SRW**. These tools are responsible for ingesting original 16/32-bit x86 executables, disassembling the machine code, and emitting high-level assembly or C-compatible source code for modern architectures.

## Overview and Shared Architecture

While SR and SRW target different executable formats, they share a significant amount of logic and a common internal data representation. Both tools utilize a section-based architecture where the executable is divided into code and data segments, which are then processed to track cross-references and instruction dependencies.

### Common Components
- **Disassembly Engine**: Both tools use the `udis86` library to decode x86 instructions. SR typically uses version 1.6, while SRW uses 1.7.2.
- **Dependency Tracking**: The `udis86_dep.c` module is used by both tools to track CPU flag dependencies (e.g., which instructions affect the Carry or Zero flags), allowing the recompiler to omit unnecessary flag updates in the generated code [SR/udis86_dep.c:1-30]().
- **Output Types**: The tools support multiple output backends defined in `SR_defs.h`, including x86, x64, ARM, and LLASM [SR/SR_defs.h:41-48]().
- **Internal Database**: Both tools use Judy arrays (via `judy_helpers.c`) to efficiently manage lists of fixups, labels, and entry points across large address spaces [SRW/judy_helpers.c:1-25]().

### The Translation Pipeline
```mermaid
graph TD
    subgraph "Input Space (Original Binaries)"
        DOS_EXE["DOS Executable (.EXE/.LE)"]
        WIN_EXE["Windows PE (.EXE)"]
    end

    subgraph "Code Entity Space (Recompiler Tools)"
        SR["SR Tool (SR_main.c)"]
        SRW["SRW Tool (SRW_main.c)"]
        LOADER["SR_loader.c / SRW_loader.c"]
        UDIS["udis86 Disassembler"]
        DEP["udis86_dep.c (Flag Tracking)"]
    end

    subgraph "Intermediate / Output Space"
        LLASM_IR["LLASM (.llasm)"]
        ASM_OUT["Native ASM (.s / .asm)"]
    end

    DOS_EXE --> LOADER
    WIN_EXE --> LOADER
    LOADER --> SR
    LOADER --> SRW
    SR --> UDIS
    SRW --> UDIS
    UDIS --> DEP
    DEP --> LLASM_IR
    DEP --> ASM_OUT
```
**Sources:** [SR/SR_main.c:261-280](), [SRW/SRW_loader.c:1-45](), [SR/SR_defs.h:41-48](), [SR/udis86_dep.c:1-30]()

---

## SR: DOS Executable Recompiler
The `SR` tool is designed for DOS-era executables, specifically supporting the **Linear Executable (LE)** format often used by DOS extenders like DOS/4GW.

- **Loading**: It uses `SR_loader.c` to map the LE header and segments into memory [SR/SR_loader.c:46-93]().
- **Disassembly**: It performs an initial pass to identify code regions and data offsets [SR/SR_basic.c:36-77]().
- **Instruction Replacement**: SR supports a robust patching system via `.sci` files (e.g., `instruction_replacements.sci`) to handle self-modifying code or hardware-specific calls [SR/SR_full.c:90-117]().

For details, see [SR: DOS Executable Recompiler](#2.1).

**Sources:** [SR/SR_loader.c:46-93](), [SR/SR_basic.c:36-77](), [SR/SR_full.c:90-117]()

---

## SRW: Windows Executable Recompiler
The `SRW` tool targets 32-bit Windows **Portable Executable (PE)** files.

- **PE Handling**: It parses the `_IMAGE_NT_HEADERS` and handles complex Windows-specific structures like the Import Address Table (IAT) and Export Table [SRW/SRW_loader.c:114-144]().
- **Relocations**: Unlike DOS executables, SRW must strictly manage base relocations to ensure pointers are correctly translated to the new host address space [SRW/SR_basic.c:136-155]().
- **LLASM Integration**: SRW is heavily optimized for generating LLASM output to facilitate 64-bit compatibility [SRW/SR_full_llasm_instr.c:35-81]().

For details, see [SRW: Windows Executable Recompiler](#2.2).

**Sources:** [SRW/SRW_loader.c:114-144](), [SRW/SR_basic.c:136-155](), [SRW/SR_full_llasm_instr.c:35-81]()

---

## LLASM: Low-Level Assembly Intermediate Representation
LLASM is a custom intermediate representation (IR) used as a bridge between the x86 disassembler and LLVM.

- **Architecture**: It defines a virtual CPU state with registers like `eax`, `ecx`, and `eflags` [llasm/llasm.d:157-158]().
- **Instructions**: The IR includes primitives for memory access (`load`, `store`), arithmetic, and control flow (`tcall` for tail calls) [llasm/llasm.d:160-203]().
- **Compilation**: The `llasm.d` tool (written in D) translates `.llasm` files into LLVM bitcode, allowing the game logic to be optimized by the LLVM compiler [llasm/llasm.d:1-32]().

For details, see [LLASM: Low-Level Assembly Intermediate Representation](#2.3).

### LLASM Data Structures
| Structure | Description | File Pointer |
| :--- | :--- | :--- |
| `RegisterState` | Tracks whether a register is Read, Written, or Empty. | [llasm/llasm.d:117]() |
| `proc_struct` | Represents a recompiled procedure with its IR lines. | [llasm/llasm.d:65-70]() |
| `dataseg_struct` | Manages global data segments and labels. | [llasm/llasm.d:109-114]() |

**Sources:** [llasm/llasm.d:65-70](), [llasm/llasm.d:117](), [llasm/llasm.d:157-203]()

---

## SR64-Loader: Legacy 64-bit Loader
The `SR64-loader` is a specialized utility used in earlier versions of the project to run 32-bit recompiled binaries on 64-bit Linux systems by forcing the process into the lower 4GB of address space.

- **Memory Mapping**: It manually maps ELF segments and sets up a 32-bit compatible stack.
- **Current Status**: Most modern builds now use `PTROFS_64BIT` mode in LLASM, making this loader largely obsolete.

For details, see [SR64-Loader: Legacy 64-bit Loader](#2.4).

---

## Recompiler Tool Logic Flow

The following diagram illustrates the internal function flow within the recompiler tools during the disassembly and output phase.

```mermaid
graph LR
    subgraph "Code Entity Space"
        MAIN["SR_main.c: main()"]
        INIT["SR_basic.c: SR_initial_disassembly()"]
        DIS["SR_full.c: SR_disassemble_offset_init_output()"]
        OUT["SR_output.c: SR_write_output_line()"]
        LL_OUT["SR_full_llasm_instr.c: x862llreg()"]
    end

    MAIN --> INIT
    INIT --> DIS
    DIS --> OUT
    OUT --> LL_OUT
```

**Sources:** [SR/SR_main.c:261-280](), [SR/SR_basic.c:36-77](), [SR/SR_full.c:40-86](), [SRW/SR_output.c:62-166](), [SRW/SR_full_llasm_instr.c:144-152]()

---

