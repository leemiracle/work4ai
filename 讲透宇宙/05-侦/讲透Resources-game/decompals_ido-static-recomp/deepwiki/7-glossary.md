<!-- source: DeepWiki mcp.deepwiki.com · repo decompals/ido-static-recomp · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [DOCS.md](DOCS.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [header.h](header.h)
- [helpers.h](helpers.h)
- [ido/5.3/usr/lib/err.english.cc](ido/5.3/usr/lib/err.english.cc)
- [ido/5.3/usr/lib/upas](ido/5.3/usr/lib/upas)
- [ido/7.1/usr/lib/err.english.cc](ido/7.1/usr/lib/err.english.cc)
- [ido/7.1/usr/lib/upas](ido/7.1/usr/lib/upas)
- [libc_impl.c](libc_impl.c)
- [libc_impl.h](libc_impl.h)
- [recomp.cpp](recomp.cpp)
- [version_info.c](version_info.c)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the `ido-static-recomp` codebase. It serves as a reference for engineers to understand the mapping between MIPS architectural concepts and their recompiled C implementations.

## Core Concepts

### Static Recompilation
The process of translating an executable binary from one architecture (MIPS/IRIX) to another (C source code) without using a runtime interpreter or JIT. In this project, the recompiler `recomp.elf` analyzes MIPS binaries and emits C code that logically equivalents the original instructions.
- **Implementation**: [recomp.cpp:1-203]()
- **Data Flow**: ELF Binary $\rightarrow$ `recomp.elf` $\rightarrow$ C Source $\rightarrow$ Host Compiler $\rightarrow$ Native Binary.

### Guest Memory
The emulated address space used by the recompiled IRIX programs. It is a contiguous block of memory allocated on the host process to simulate the MIPS memory layout.
- **Base Address**: Defined as `MEM_REGION_START` (`0xfb00000`) in [libc_impl.c:57-57]().
- **Size**: 512MB, defined as `MEM_REGION_SIZE` in [libc_impl.c:58-58]().
- **Access**: Managed via macros in `helpers.h` which handle pointer arithmetic and byte-swapping.

### Byte Swapping (Endianness)
IRIX IDO binaries are Big-Endian (MIPS). Modern host systems (x86_64, ARM64) are typically Little-Endian. The codebase uses XOR-based address swizzling to simulate Big-Endian access on Little-Endian hosts.
- **Implementation**: [helpers.h:6-13]()
- **Logic**: `(a) ^ 3` for 8-bit access, `(a) ^ 2` for 16-bit access.

---

## Code Entities and Terminology

| Term | Definition | Relevant Code |
| :--- | :--- | :--- |
| **`recomp`** | The recompiler tool that converts MIPS ELF files to C. | [recomp.cpp]() |
| **`rabbitizer`** | The MIPS instruction decoding library used for disassembly and analysis. | [tools/rabbitizer/]() |
| **`libc_impl`** | The emulation layer providing IRIX-compatible syscalls and C library functions. | [libc_impl.c](), [libc_impl.h]() |
| **`Insn`** | A C++ struct representing a single MIPS instruction, its metadata, and CFG edges. | [recomp.cpp:80-203]() |
| **`EdgeType`** | Enum defining the relationship between instructions (e.g., `NORMAL`, `FUNCTION_CALL`). | [recomp.cpp:66-73]() |
| **`FloatReg`** | A union used to simulate MIPS floating-point registers. | [libc_impl.h:6-10](), [header.h:21-53]() |
| **`fptr_trampoline`** | A function pointer type used to call back into recompiled guest code from host C wrappers. | [libc_impl.h:12-13]() |
| **`wrapper_*`** | Prefix for functions in `libc_impl.c` that intercept and emulate IRIX library calls. | [libc_impl.c:21-123]() |

---

## Architectural Mapping

The following diagram illustrates how recompiled entities bridge the gap between the original MIPS binary concepts and the generated C code.

### From MIPS to C Entity Space
```mermaid
graph TD
    subgraph "MIPS Binary (Guest Space)"
        M_PC["Program Counter (VRAM)"]
        M_REG["GPRs (zero, sp, v0, etc)"]
        M_MEM["MIPS RAM (Big Endian)"]
        M_JAL["JAL Instruction"]
    end

    subgraph "Recompiled C (Host Space)"
        C_FUNC["C Function (VRAM as Name)"]
        C_VARS["Static uint32_t registers"]
        C_MEM["uint8_t* mem (Allocated)"]
        C_WRAP["wrapper_ (libc_impl.c)"]
    end

    M_PC -.->|Translated to| C_FUNC
    M_REG -.->|Mapped to| C_VARS
    M_MEM -.->|Accessed via MEM_U32| C_MEM
    M_JAL -.->|Calls| C_WRAP

    style C_FUNC stroke-dasharray: 5 5
```
**Sources**: [recomp.cpp:205-212](), [helpers.h:6-13](), [libc_impl.c:57-58]()

---

## Memory Management Terms

### Bin-based Allocator
A custom allocator implemented in `libc_impl.c` to manage the `MEM_REGION`. It uses "bins" for power-of-two allocation sizes to satisfy IRIX `malloc` requests.
- **Implementation**: `wrapper_malloc` [libc_impl.h:20-20]().
- **Data Pointer**: `MALLOC_BINS_ADDR` [libc_impl.c:106-106]().

### Path Redirection
A system to map legacy IRIX filesystem paths (like `/usr/lib/cpp`) to the actual location of recompiled binaries on the host system.
- **Variables**: `USR_LIB` and `USR_INCLUDE` environment variables [DOCS.md:11-21]().
- **Functions**: `wrapper_open` [libc_impl.c:30-30](), `init_file` [DOCS.md:15-15]().

---

## Recompiler Pipeline Diagram

This diagram shows the internal data flow of the `recomp.elf` tool as it processes an ELF binary into a C source file.

### Recompilation Data Flow
```mermaid
graph LR
    ELF["ELF Binary"] --> PARSE["ELF Parser"]
    PARSE --> DISASM["Disassemble (rabbitizer)"]
    DISASM --> PASS1["Pass 1: Branch Targets"]
    PASS1 --> PASS2["Pass 2: Returns & Patches"]
    PASS2 --> PASS3["Pass 3: CFG Generation"]
    PASS3 --> PASS4["Pass 4/5: Liveness Analysis"]
    PASS4 --> DUMP["C Code Emission (dump_c)"]
    DUMP --> COUT["Generated .c File"]

    subgraph "recomp.cpp Logic"
        PASS1
        PASS2
        PASS3
        PASS4
    end
```
**Sources**: [recomp.cpp:243-245](), [recomp.cpp:66-78](), [recomp.cpp:116-136]()

---

## Toolchain Specifics

- **IDO**: (Integrated Device Optimization) The compiler toolchain originally developed by SGI for IRIX. Versions 5.3 and 7.1 are the primary targets.
- **`err.english.cc`**: A diagnostic catalog file used by the IDO front-end (`cfe`) and preprocessor (`acpp`) to issue error messages. The build system copies these to the output directory.
  - **Reference**: [Makefile:126-126](), [Makefile:214-215]()
- **`ugen`**: The IDO code generator. The 5.3 version requires "conservative" recompilation due to stack-based Undefined Behavior.
  - **Flag**: `--conservative` in [Makefile:138-138]().

**Sources**:
- [libc_impl.c:1-203]()
- [recomp.cpp:1-245]()
- [Makefile:1-235]()
- [libc_impl.h:1-123]()
- [helpers.h:1-39]()
- [DOCS.md:1-26]()
- [version_info.c:1-65]()