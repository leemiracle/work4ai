<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/xboxrecomp · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/formats/kernel-exports.md](docs/formats/kernel-exports.md)
- [docs/formats/xbe.md](docs/formats/xbe.md)
- [docs/technical/d3d8ltcg-device-context.md](docs/technical/d3d8ltcg-device-context.md)
- [docs/technical/indirect-calls.md](docs/technical/indirect-calls.md)
- [docs/technical/memory-layout.md](docs/technical/memory-layout.md)
- [src/d3d/CMakeLists.txt](src/d3d/CMakeLists.txt)
- [src/d3d/d3d8_swizzle.h](src/d3d/d3d8_swizzle.h)
- [src/d3d/d3d8_vsh.c](src/d3d/d3d8_vsh.c)
- [src/d3d/d3d8_vsh.h](src/d3d/d3d8_vsh.h)
- [src/kernel/kernel_bridge.c](src/kernel/kernel_bridge.c)
- [src/kernel/kernel_path.c](src/kernel/kernel_path.c)
- [src/nv2a/CMakeLists.txt](src/nv2a/CMakeLists.txt)
- [src/nv2a/nv2a_core.c](src/nv2a/nv2a_core.c)
- [src/platform/win32_compat.c](src/platform/win32_compat.c)
- [src/platform/xbox_winnt.h](src/platform/xbox_winnt.h)
- [templates/runtime/kernel_stubs.h](templates/runtime/kernel_stubs.h)
- [tools/disasm/__main__.py](tools/disasm/__main__.py)
- [tools/disasm/disasm.py](tools/disasm/disasm.py)
- [tools/recomp/config.py](tools/recomp/config.py)
- [tools/recomp/lifter.py](tools/recomp/lifter.py)
- [tools/recomp/translator.py](tools/recomp/translator.py)

</details>



This page provides definitions for codebase-specific terms, architectural concepts, and domain-specific abbreviations used throughout the `xboxrecomp` project.

## Core Architectural Terms

### Static Recompilation
The process of translating machine code (x86) from an Xbox executable into equivalent C source code at "offline" time. Unlike emulation, which uses a JIT or interpreter at runtime, static recompilation produces a native binary that executes directly on the host CPU [README.md:34-42]().

### Python Toolchain
The suite of tools (located in `tools/`) responsible for the ingestion and translation of the Xbox binary. It consists of five primary stages: Parse, Disassemble, Identify, Lift, and Build [README.md:54-93]().

### Runtime Libraries
A set of six C static libraries (e.g., `xbox_kernel`, `xbox_d3d8`) that provide the necessary environment for recompiled code to run. They replace the Xbox hardware and kernel services by mapping them to host-native APIs like Win32, D3D11, or POSIX [README.md:95-107]().

---

## Toolchain & Translation Concepts

### XBE (Xbox Executable)
The standard executable format for the original Xbox. It contains a header, section headers, and a kernel thunk table [README.md:60-62]().
*   **Code Pointer**: `tools/xbe_parser/` [README.md:67]().

### Linear Sweep vs. Recursive Descent
Two disassembly strategies used by the `Disassembler`. Linear sweep processes every byte in a section sequentially [tools/disasm/disasm.py:113-138](), while recursive descent follows the control flow (jumps and calls) to identify reachable code [tools/disasm/disasm.py:170-184]().

### Function Identification (func_id)
The process of classifying discovered functions into categories like CRT (C Runtime), XDK (Xbox Development Kit), or game-specific code. This often uses signature matching or symbol recovery from Ghidra [README.md:18-20]().
*   **Code Pointer**: `tools/func_id/` [README.md:77]().

### Lifting / Function Translation
The transformation of x86 assembly instructions into C statements. The `FunctionTranslator` orchestrates this by building basic blocks and using the `Lifter` to emit C macros [tools/recomp/translator.py:1-12]().
*   **Code Pointer**: `tools/recomp/translator.py` [tools/recomp/translator.py:93-111]().

### ICALL (Indirect Call)
A mechanism to handle calls where the target address is determined at runtime (e.g., function pointers or vtables). The recompiler emits `RECOMP_ICALL` macros which look up the native function pointer corresponding to an Xbox Virtual Address (VA) [src/kernel/kernel_bridge.c:14-16]().
*   **ICALL_SAFE**: A variant that saves `g_esp` before the call to allow recovery if the target is unknown [tools/recomp/translator.py:22-31]().

---

## Runtime & Memory Concepts

### Xbox VA (Virtual Address)
The 32-bit memory address used by the original Xbox game. In the recompiled environment, these are translated to native 64-bit pointers by adding a global offset, `g_xbox_mem_offset` [src/kernel/kernel_bridge.c:23-25]().

### Mirror Aliasing
A memory management technique where the same physical memory is mapped to multiple virtual addresses. This is used to reproduce Xbox-specific memory behaviors using `CreateFileMapping` or `memfd_create` [README.md:18-19]().

### Register Model
The recompiled code operates on global variables representing x86 registers (e.g., `g_eax`, `g_ecx`, `g_esp`). These are updated by the recompiled instructions to maintain state parity with the original hardware [src/kernel/kernel_bridge.c:34-36]().

### SEH (Structured Exception Handling)
The Windows/Xbox mechanism for handling hardware and software exceptions. Recompiled code uses `g_seh_ebp` to bridge the recompiled stack frame with the host's exception handling logic [src/kernel/kernel_bridge.c:36]().

### System Mapping: Address Space to Code Entities
The following diagram illustrates how Xbox Virtual Addresses are mapped to the recompiled execution environment.

**Address Space Mapping**
```mermaid
graph TD
    subgraph "Xbox VA Space (32-bit)"
        VA_TEXT["0x00012000 (.text)"]
        VA_DATA["0x00110220 (.data)"]
        VA_KERN["0xFE000000 (Kernel Synthetic)"]
    end

    subgraph "Recompiled Entity Space"
        MEM_MACRO["MEM32(addr)"]
        BRIDGE["kernel_bridge.c"]
        OFFSET["g_xbox_mem_offset"]
    end

    VA_TEXT -->|"+ g_xbox_mem_offset"| OFFSET
    VA_DATA -->|"+ g_xbox_mem_offset"| OFFSET
    VA_KERN -->|Dispatched by| BRIDGE
    OFFSET -->|Accessed via| MEM_MACRO
```
**Sources**: [src/kernel/kernel_bridge.c:18-26](), [src/kernel/kernel_bridge.c:45-48](), [tools/recomp/config.py:33-40]()

---

## Kernel & Hardware Emulation

### Kernel Bridge
A shim layer that intercepts calls to Xbox kernel ordinals and routes them to native host implementations. It uses a "Synthetic VA" scheme (starting at `0xFE000000`) to represent kernel functions in the Xbox address space [src/kernel/kernel_bridge.c:1-26]().
*   **Code Pointer**: `src/kernel/kernel_bridge.c` [src/kernel/kernel_bridge.c:12-20]().

### Kernel Data Exports
Specific kernel ordinals that represent data structures rather than functions (e.g., `XboxHardwareInfo`). These are mapped to a dedicated "Kernel Data Area" in Xbox memory [src/kernel/kernel_bridge.c:55-64]().
*   **Code Pointer**: `kernel_data_va_for_ordinal` [src/kernel/kernel_bridge.c:73-94]().

### NV2A
The GPU found in the original Xbox. The project emulates its registers and translates its push-buffer commands into D3D11 or OpenGL calls [README.md:102-105]().

### Swizzling / Unswizzling
Xbox textures often use a Morton-order (Z-order) curve layout for better cache locality. The `xbox_d3d8` library "unswizzles" these into linear row-major layouts for modern GPUs [src/d3d/d3d8_swizzle.h:1-26]().
*   **Code Pointer**: `xbox_unswizzle_rect` [src/d3d/d3d8_swizzle.h:136-172]().

### D3D8LTCG
A Link-Time Code Generation version of the Xbox D3D8 library. It often uses a large static "Device Context" structure (approx. 16KB) instead of standard COM objects [docs/technical/d3d8ltcg-device-context.md:1-15]().

### System Mapping: Hardware Interface to Emulation
The following diagram maps Xbox hardware interaction methods to the corresponding recompiled runtime entities.

**Hardware Interaction Mapping**
```mermaid
graph LR
    subgraph "Xbox Hardware Interface"
        MMIO["MMIO Access (0xFD000000)"]
        PB["Push Buffer (D3D8LTCG)"]
        KTHUNK["Kernel Thunk Table"]
    end

    subgraph "Runtime Implementation"
        NV2A_CORE["nv2a_core.c"]
        D3D_TRANS["d3d8_device.c"]
        K_BRIDGE["kernel_bridge.c"]
    end

    MMIO -->|Intercepted by| NV2A_CORE
    PB -->|Parsed by| D3D_TRANS
    KTHUNK -->|Patched by| K_BRIDGE
```
**Sources**: [README.md:101-105](), [src/kernel/kernel_bridge.c:5-16](), [docs/technical/d3d8ltcg-device-context.md:17-35]()

---

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **VA** | Virtual Address | 32-bit address in Xbox memory space [src/kernel/kernel_bridge.c:23](). |
| **XDK** | Xbox Development Kit | The official SDK used to build original Xbox games [README.md:19](). |
| **HLE** | High-Level Emulation | Implementing OS functions in host code rather than emulating the CPU [README.md:101](). |
| **MMIO** | Memory-Mapped I/O | Accessing hardware registers via memory addresses [README.md:105](). |
| **PB** | Push Buffer | The command stream sent from the CPU to the NV2A GPU [docs/technical/d3d8ltcg-device-context.md:17](). |
| **VSH** | Vertex Shader | Microcode executed on the GPU to transform vertices [README.md:26](). |
| **FFP** | Fixed-Function Pipeline | The non-programmable part of the graphics pipeline [README.md:21](). |

**Sources**: [README.md:19-105](), [src/kernel/kernel_bridge.c:23](), [docs/technical/d3d8ltcg-device-context.md:17]()