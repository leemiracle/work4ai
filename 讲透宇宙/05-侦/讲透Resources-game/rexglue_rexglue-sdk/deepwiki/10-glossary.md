<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ppc/altivec_instructions.pdf](docs/ppc/altivec_instructions.pdf)
- [docs/ppc/core_instructions.pdf](docs/ppc/core_instructions.pdf)
- [docs/ppc/vmx128.txt](docs/ppc/vmx128.txt)
- [include/rex/image_info.h](include/rex/image_info.h)
- [include/rex/ppc/context.h](include/rex/ppc/context.h)
- [include/rex/ppc/function.h](include/rex/ppc/function.h)
- [include/rex/runtime.h](include/rex/runtime.h)
- [include/rex/system/kernel_state.h](include/rex/system/kernel_state.h)
- [include/rex/system/xthread.h](include/rex/system/xthread.h)
- [resources/templates/codegen/init_cpp.inja](resources/templates/codegen/init_cpp.inja)
- [src/codegen/builders.h](src/codegen/builders.h)
- [src/codegen/builders/arithmetic.cpp](src/codegen/builders/arithmetic.cpp)
- [src/codegen/builders/comparison.cpp](src/codegen/builders/comparison.cpp)
- [src/codegen/builders/control_flow.cpp](src/codegen/builders/control_flow.cpp)
- [src/codegen/builders/floating_point.cpp](src/codegen/builders/floating_point.cpp)
- [src/codegen/builders/helpers.h](src/codegen/builders/helpers.h)
- [src/codegen/builders/logical.cpp](src/codegen/builders/logical.cpp)
- [src/codegen/builders/memory.cpp](src/codegen/builders/memory.cpp)
- [src/codegen/builders/system.cpp](src/codegen/builders/system.cpp)
- [src/codegen/builders/vector.cpp](src/codegen/builders/vector.cpp)
- [src/codegen/instruction_dispatch.cpp](src/codegen/instruction_dispatch.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_threading.cpp](src/kernel/xboxkrnl/xboxkrnl_threading.cpp)
- [src/system/kernel_state.cpp](src/system/kernel_state.cpp)
- [src/system/ppc_types.cpp](src/system/ppc_types.cpp)
- [src/system/runtime.cpp](src/system/runtime.cpp)
- [src/system/xthread.cpp](src/system/xthread.cpp)

</details>



This page provides definitions for codebase-specific terminology, architecture-specific jargon (PowerPC/Xbox 360), and key SDK concepts. It serves as a reference for onboarding engineers to understand the mapping between high-level system concepts and their implementation in the ReXGlue SDK.

## Core SDK Concepts

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **Static Recompilation** | The process of translating guest (PPC) machine code into host (C++) source code at build-time, rather than using a JIT or interpreter at runtime. | `rex::codegen::CodegenPipeline` |
| **Guest Space** | The emulated 32-bit virtual address space of the Xbox 360 (typically `0x40000000` to `0xFFFFFFFF`). | `rex::system::KernelState` [src/system/kernel_state.cpp:61-61]() |
| **Host Space** | The 64-bit virtual address space of the process running the recompiled game (Windows or Linux). | `rex::memory::Memory::TranslateVirtual` [src/system/kernel_state.cpp:85-85]() |
| **Builder** | A function responsible for generating C++ code for a specific PowerPC instruction. | `rex::codegen::Builder` [src/codegen/instruction_dispatch.cpp:26-26]() |
| **Dispatch Table** | A static map linking PowerPC instruction IDs to their respective Builder functions. | `rex::codegen::GetDispatchTable` [src/codegen/instruction_dispatch.cpp:29-30]() |
| **HLE (High Level Emulation)** | Emulating system functionality by intercepting library calls (exports) and implementing them in native C++ rather than recompiling the original library code. | `rex::runtime::ExportResolver` [src/system/runtime.cpp:123-123]() |
| **Tool Mode** | A runtime state where graphics initialization is skipped, used for analysis and codegen tools. | `rex::Runtime::tool_mode_` [src/system/runtime.cpp:115-115]() |

### Code Generation Data Flow
The following diagram illustrates how a PowerPC instruction is transformed into C++ code via the Dispatcher and Builder system.

**Instruction Dispatch to Code Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["PPC Instruction (e.g. add)"]
        B["Target Register (rD)"]
        C["Source Registers (rA, rB)"]
    end

    subgraph "Code Entity Space"
        D["PPC_INST_ADD"] -- "Lookup" --> E["GetDispatchTable()"]
        E -- "Calls" --> F["build_add(BuilderContext& ctx)"]
        F -- "Uses" --> G["ctx.println()"]
        G -- "Emits" --> H["rD.u64 = rA.u64 + rB.u64;"]
    end

    A -.-> D
    B -.-> H
    C -.-> H
```
Sources: [src/codegen/instruction_dispatch.cpp:29-34](), [src/codegen/builders.h:45-45](), [src/codegen/builders/logical.cpp:20-25]()

---

## PowerPC & Xbox 360 Architecture Terms

### Registers & State
*   **GPR (General Purpose Register):** 64-bit registers (`r0`-`r31`). In ReXGlue, these are defined in `rex::ppc::Register` [include/rex/ppc/context.h:43-54]() and accessed via `ctx.r(index)` [src/codegen/builders/memory.cpp:22-22]().
*   **FPR (Floating Point Register):** 64-bit double-precision registers (`f0`-`f31`). In the generated code, these are typically members of `PPCContext` [include/rex/ppc/context.h:223-232]().
*   **VR (Vector Register):** 128-bit SIMD registers (`v0`-`v31`) used by the VMX128 (AltiVec) unit. Represented as `VRegister` [include/rex/ppc/context.h:124-135]() and accessed via `ctx.v(index)` [src/codegen/builders/vector.cpp:98-99]().
*   **CR (Condition Register):** A 32-bit register divided into eight 4-bit fields (`cr0`-`cr7`). Implemented as `CRRegister` [include/rex/ppc/context.h:70-118]() with specialized `compare` methods [include/rex/ppc/context.h:88-101]().
*   **XER (Fixed-Point Exception Register):** Contains carry (`ca`), overflow (`ov`), and summary overflow (`so`) bits [include/rex/ppc/context.h:60-64]().
*   **FPSCR (Floating-Point Status and Control Register):** Manages rounding modes and flush-to-zero status [include/rex/ppc/context.h:147-209]().

### Instruction Forms
*   **D-Form:** Instructions using a register and a signed 16-bit immediate displacement (e.g., `lwz`). Handled by `emit_load_d_form` [src/codegen/builders/memory.cpp:152-152]().
*   **X-Form:** Instructions using two registers to calculate an address (e.g., `lwzx`). Handled by `emit_load_x_form` [src/codegen/builders/memory.cpp:161-164]().
*   **Record Form (`.` suffix):** Instructions that update `CR0` based on the result (e.g., `and.`). Handled by `emitRecordFormCompare` [src/codegen/builders/logical.cpp:23-23]().

---

## Kernel & Runtime Terminology

### Execution Model
*   **Function Dispatcher:** The central hub managing guest function calls and interrupt execution. Initialized in `Runtime::Setup` [src/system/runtime.cpp:125-126]().
*   **XThread:** The SDK's representation of an Xbox 360 kernel thread [src/system/xthread.cpp:59-61](). It manages the `PPCContext` and guest-to-host lifecycle.
*   **Fiber:** ReXGlue uses `rex::thread::Fiber` to implement guest threads on the host, allowing for precise control over execution context [src/system/xthread.cpp:91-93]().
*   **APC (Asynchronous Procedure Call):** A mechanism to execute functions in a specific thread context, represented by `XAPC` [src/system/xthread.cpp:48-51]().
*   **DPC (Deferred Procedure Call):** A kernel routine deferred for execution, tracked in the `dpc_list_` within `KernelState` [src/system/kernel_state.cpp:63-63]().

### Memory & Objects
*   **MMIO (Memory Mapped I/O):** Hardware registers mapped into the guest address space. Detected via `isMMIOUpperBits` [src/codegen/builders/memory.cpp:33-33]() to trigger specialized code generation paths.
*   **Object Table:** A kernel structure mapping handles to `XObject` pointers, managed via `util::object_table` [include/rex/system/kernel_state.h:33-33]().
*   **System Heap:** A dedicated memory region for kernel allocations [src/system/kernel_state.cpp:84-84]().
*   **Kernel Guest Globals:** A structure at `kernel_guest_globals_` [src/system/kernel_state.cpp:84-85]() containing global kernel state (like `ExThreadObjectType`) visible to guest code [include/rex/system/kernel_state.h:143-163]().

**Kernel Object Lifecycle**
```mermaid
graph LR
    subgraph "Guest Code"
        A["NtCreateEvent"] -- "Export Call" --> B["xboxkrnl_ob"]
    end

    subgraph "Kernel Subsystem"
        B -- "Allocates" --> C["XEvent : XObject"]
        C -- "Inserts" --> D["ObjectTable"]
        D -- "Returns" --> E["Handle (uint32_t)"]
    end

    subgraph "Memory Space"
        C -- "Guest Pointer" --> F["KernelGuestGlobals"]
    end

    E -- "Used by" --> A
```
Sources: [src/system/kernel_state.cpp:84-99](), [src/system/xthread.cpp:59-65](), [include/rex/system/kernel_state.h:143-163]()

---

## Build System & Tooling Jargon

*   **SIMD Everywhere (SIMDe):** A library used to map PowerPC VMX128 instructions to host SIMD. Extensive use of `simde_mm_ps` intrinsics is found in vector builders [src/codegen/builders/vector.cpp:17-18]().
*   **CVAR:** Configuration Variable. Runtime-tunable settings defined using macros like `REXCVAR_DEFINE_STRING` [src/system/runtime.cpp:31-35]().
*   **VFS (Virtual File System):** The abstraction layer for game and system files, managed by `rex::filesystem::VirtualFileSystem` [src/system/runtime.cpp:129-129]().

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **XEX** | Xbox Executable | The native binary format for Xbox 360 applications [src/system/kernel_state.cpp:122-122](). |
| **EA** | Effective Address | The 32-bit address calculated by a PPC instruction, accessed via `ctx.ea()` [src/codegen/builders/memory.cpp:102-105](). |
| **IRQL** | Interrupt Request Level | A priority level for kernel operations, emulated via `apc_lock_old_irql_` [src/system/xthread.cpp:66-66](). |
| **Flush Mode** | Denormals-are-zero (DAZ) | Floating point state where subnormal numbers are treated as zero [include/rex/ppc/context.h:180-202](). |

Sources: [src/system/kernel_state.cpp:53-124](), [src/codegen/instruction_dispatch.cpp:29-188](), [src/system/runtime.cpp:91-195](), [include/rex/ppc/context.h:1-232](), [src/codegen/builders/memory.cpp:1-214]()