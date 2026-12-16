<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/xboxrecomp · page 3 Runtime Architecture · fetched 2026-11-16 -->

# Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/pipeline/05-runtime.md](docs/pipeline/05-runtime.md)
- [docs/runtime/README.md](docs/runtime/README.md)
- [docs/technical/d3d8ltcg-device-context.md](docs/technical/d3d8ltcg-device-context.md)
- [templates/runtime/recomp_types.h](templates/runtime/recomp_types.h)
- [tools/linux/install_deps.sh](tools/linux/install_deps.sh)

</details>



The **xboxrecomp** runtime environment consists of six C static libraries that replace the original Xbox hardware and kernel at link time. When the recompiled game logic (lifted from x86 to C) executes, it does not run inside an emulator; instead, it calls into these libraries to perform I/O, allocate memory, and render graphics using modern host APIs.

### The Six Core Libraries

| Library | Role | Primary Responsibility |
|---------|------|------------------------|
| `xbox_kernel` | **Kernel HLE** | Maps 147+ Xbox kernel ordinals to Win32 equivalents (File I/O, Threads, Sync). |
| `xbox_d3d8` | **Graphics** | Translates NV2A/D3D8 calls to D3D11 (Windows) or OpenGL (Linux). |
| `xbox_nv2a` | **GPU Emulation** | Simulates hardware registers and handles push buffer parsing via MMIO interception. |
| `xbox_apu` | **Audio HW** | Emulates the MCPX Audio Processing Unit (ADPCM decoding, envelopes). |
| `xbox_dsound` | **Audio API** | Implements the Xbox-specific DirectSound COM interfaces. |
| `xbox_input` | **Input** | Maps Xbox controller states to XInput (Windows) or SDL2 (Linux). |

Sources: [README.md:99-106](), [docs/runtime/README.md:5-32]()

---

### Register Model

The runtime simulates the x86 register state using global variables. This model allows recompiled functions to maintain state across calls, facilitating `stdcall`, `thiscall`, and `fastcall` conventions without needing to modify the function signatures of the lifted C code.

*   **Volatile Registers**: `g_eax`, `g_ecx`, `g_edx`, and `g_esp` are global to reflect their caller-saved nature and their use in passing arguments or return values [templates/runtime/recomp_types.h:91-91]().
*   **Callee-Saved Registers**: `g_ebx`, `g_esi`, and `g_edi` are also global because Xbox code often passes implicit parameters (like `this` in `esi`) through them [templates/runtime/recomp_types.h:92-92]().
*   **Stack Pointer**: `g_esp` tracks the simulated Xbox stack, which is initialized to a valid region within the 64 MB mapped RAM [templates/runtime/recomp_types.h:81-81]().
*   **Frame Pointer**: `ebp` is kept **local** to each C function to support Frame Pointer Omission (FPO) optimizations, with `g_seh_ebp` used as a bridge for Structured Exception Handling [templates/runtime/recomp_types.h:88-102]().

#### Register State Mapping
```mermaid
graph TD
    subgraph "Global State (recomp_types.h)"
        EAX["g_eax (Return / Accumulator)"]
        ECX["g_ecx (thisptr / Counter)"]
        EDX["g_edx (High Dword / General)"]
        ESP["g_esp (Stack Pointer)"]
        EBX["g_ebx (Callee-saved)"]
        ESI["g_esi (Callee-saved)"]
        EDI["g_edi (Callee-saved)"]
    end

    subgraph "Function Local"
        EBP["ebp (Local Scratch / Frame)"]
    end

    EBP -.->|SEH Bridge| SEH_EBP["g_seh_ebp"]
```
Sources: [templates/runtime/recomp_types.h:17-38](), [templates/runtime/recomp_types.h:73-102]()

---

### Memory Layout and Macros

The runtime reproduces the Xbox's 64 MB physical RAM using `CreateFileMapping` and `MapViewOfFileEx`. This allows the recompiled code to use original Xbox Virtual Addresses (VAs) through a translation layer.

*   **Mirror Aliasing**: The Xbox hardware maps the same 64 MB of RAM to multiple 512 MB ranges. The runtime uses `MapViewOfFileEx` to create multiple views of the same shared memory object, ensuring that a write to one mirror is visible in all others [docs/pipeline/05-runtime.md:43-69]().
*   **Address Translation**: The `XBOX_PTR(addr)` macro converts a 32-bit Xbox VA into a host pointer by adding `g_xbox_mem_offset` [templates/runtime/recomp_types.h:138-138]().
*   **Memory Access**: Macros like `MEM32(addr)` and `MEMF(addr)` provide volatile access to the mapped space, ensuring the compiler does not optimize away hardware-like memory reads/writes [templates/runtime/recomp_types.h:140-153]().

For details, see [Register Model and Memory Layout](#3.1).

Sources: [docs/pipeline/05-runtime.md:13-71](), [templates/runtime/recomp_types.h:58-70](), [templates/runtime/recomp_types.h:128-153]()

---

### ICALL Dispatch System

Indirect calls (e.g., `call eax` or vtable lookups) are handled by the `RECOMP_ICALL` system. Since the recompiled code consists of native C functions, an absolute Xbox VA must be resolved to a C function pointer at runtime.

1.  **Manual Overrides**: Checks `recomp_lookup_manual` for hand-written high-level replacements.
2.  **Auto-Dispatch**: Uses a generated lookup table to map original VAs to recompiled C functions.
3.  **Kernel Bridge**: If the VA falls in the `0xFE000000` range, it is routed to the Kernel HLE shim [docs/pipeline/05-runtime.md:162-172]().
4.  **Trace Buffer**: A 16-entry ring buffer (`g_icall_trace`) stores recent targets to assist in debugging unresolved calls [templates/runtime/recomp_types.h:105-118]().

For details, see [ICALL Dispatch and Manual Overrides](#3.2).

#### ICALL Resolution Flow
```mermaid
flowchart TD
    START["RECOMP_ICALL(target_va)"] --> MANUAL{"In recomp_lookup_manual?"}
    MANUAL -- "Yes" --> EXEC_MANUAL["Execute Manual C Function"]
    MANUAL -- "No" --> KERNEL{"VA >= 0xFE000000?"}
    KERNEL -- "Yes" --> KERN_DISPATCH["kernel_thunk_dispatch(ordinal)"]
    KERNEL -- "No" --> AUTO{"In Generated Lookup Table?"}
    AUTO -- "Yes" --> EXEC_GEN["Execute Recompiled C Function"]
    AUTO -- "No" --> FAIL["recomp_icall_fail_log(target_va)"]

    subgraph "Debug Tracking"
        LOG["g_icall_trace[idx] = target_va"]
    end
    START --> LOG
```
Sources: [templates/runtime/recomp_types.h:105-125](), [docs/pipeline/05-runtime.md:162-172](), [docs/technical/d3d8ltcg-device-context.md:133-149]()

---

### Exception Handling (SEH)

Recompiled code must respect the original game's Structured Exception Handling (SEH) logic, especially for RenderWare-based games that use SEH for internal state management.

*   **Prolog/Epilog**: The lifter translates `__SEH_prolog` and `__SEH_epilog` calls. These functions use `g_seh_ebp` to pass the frame pointer between the caller's stack frame and the SEH management logic [templates/runtime/recomp_types.h:95-102]().
*   **VEH Handler**: A Vectored Exception Handler is used to intercept access violations. This is specifically used to "fake" MMIO registers by mapping zero-pages on demand when the game attempts to read NV2A hardware at `0xFD000000` [docs/pipeline/05-runtime.md:107-125]().

For details, see [SEH and Exception Handling](#3.3).

Sources: [templates/runtime/recomp_types.h:95-102](), [docs/pipeline/05-runtime.md:96-125]()

---

