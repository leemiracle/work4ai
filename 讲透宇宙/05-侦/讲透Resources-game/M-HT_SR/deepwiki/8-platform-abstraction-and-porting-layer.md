<!-- source: DeepWiki mcp.deepwiki.com · repo M-HT/SR · page 8 Platform Abstraction and Porting Layer · fetched 2026-11-16 -->

# Platform Abstraction and Porting Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR-games/Albion/SR/arm/external_procedures.sci](SR-games/Albion/SR/arm/external_procedures.sci)
- [SR-games/Albion/SR/arm/instruction_replacements.sci](SR-games/Albion/SR/arm/instruction_replacements.sci)
- [SR-games/Albion/SR/x86/extern.inc](SR-games/Albion/SR/x86/extern.inc)
- [SR-games/Albion/SR/x86/external_procedures.sci](SR-games/Albion/SR/x86/external_procedures.sci)
- [SR-games/Albion/SR/x86/instruction_replacements.sci](SR-games/Albion/SR/x86/instruction_replacements.sci)
- [SR/container_helpers.cpp](SR/container_helpers.cpp)
- [SR/container_helpers.h](SR/container_helpers.h)
- [games/Albion/SR-Main/Albion-3dengine.c](games/Albion/SR-Main/Albion-3dengine.c)
- [games/Albion/SR-Main/Albion-BBOPM.c](games/Albion/SR-Main/Albion-BBOPM.c)
- [games/Albion/SR-Main/Albion-BBOPM.h](games/Albion/SR-Main/Albion-BBOPM.h)
- [games/Albion/SR-Main/arm/SR-asm-calls.s](games/Albion/SR-Main/arm/SR-asm-calls.s)
- [games/Albion/SR-Main/arm/extern.inc](games/Albion/SR-Main/arm/extern.inc)
- [games/Albion/SR-Main/ptr32.h](games/Albion/SR-Main/ptr32.h)
- [games/Albion/SR-Main/x86/SR-asm-calls.asm](games/Albion/SR-Main/x86/SR-asm-calls.asm)
- [games/Albion/SR-Main/x86/extern.inc](games/Albion/SR-Main/x86/extern.inc)
- [games/Septerra Core/SR-Septerra/QTML.h](games/Septerra Core/SR-Septerra/QTML.h)
- [games/Septerra Core/SR-Septerra/WinApi-user32.h](games/Septerra Core/SR-Septerra/WinApi-user32.h)
- [games/Septerra Core/SR-Septerra/ptr32.h](games/Septerra Core/SR-Septerra/ptr32.h)
- [games/Warcraft/SR-War/x64/SR-asm-calls.asm](games/Warcraft/SR-War/x64/SR-asm-calls.asm)
- [games/Warcraft/SR-War/x64/SR-asm-calls.inc](games/Warcraft/SR-War/x64/SR-asm-calls.inc)
- [games/X-Com - Terror from the Deep/SR-Xcom2/x64/SR-asm-calls.inc](games/X-Com - Terror from the Deep/SR-Xcom2/x64/SR-asm-calls.inc)
- [games/X-Com - Ufo Defense/SR-Xcom1/x64/SR-asm-calls.inc](games/X-Com - Ufo Defense/SR-Xcom1/x64/SR-asm-calls.inc)

</details>



The **Platform Abstraction and Porting Layer** provides the necessary infrastructure to execute statically recompiled x86 code on diverse modern architectures (x86, x64, ARM, ARM64, RISC-V) and operating systems (Windows, Linux, macOS). Because the original games relied on specific 32-bit memory layouts, register-based calling conventions, and DOS/Windows-specific hardware interrupts, this layer acts as a translation bridge between the legacy binary logic and the host environment.

### Core Abstraction Components

The abstraction layer is composed of three primary mechanisms:

1.  **Calling Convention Bridges**: Assembly shims that translate between the recompiled game's internal register state and the standard C ABI of the host.
2.  **Pointer Compatibility (`ptr32.h`)**: A template and macro system that ensures 32-bit pointers within recompiled data structures remain valid even when the host application is running in a 64-bit address space.
3.  **Instruction Patching (`.sci`)**: A mechanism for replacing problematic x86 instructions (like self-modifying code or VESA calls) with platform-appropriate logic or high-level C function calls.

### Architecture-to-Code Mapping

The following diagram illustrates how different platform requirements are mapped to specific implementation files and entities within the codebase.

**Platform Bridge Mapping**
```mermaid
graph TD
    subgraph "Host Architecture"
        X64["x86_64 (Linux/Win)"]
        ARM["ARM / ARM64"]
        X86["x86 (Legacy)"]
    end

    subgraph "Abstraction Entities"
        PTR32["ptr32.h (32-bit Pointer Emulation)"]
        ASM_CALLS["SR-asm-calls (.asm / .s)"]
        SCI["instruction_replacements.sci"]
    end

    subgraph "Code Implementation"
        M_CALLS["Game_Call_Asm_RegX Macros"]
        M_PTR["PTR32(type) Macro"]
        M_PATCH["loc_XXXXX replacement"]
    end

    X64 --> PTR32
    X64 --> ASM_CALLS
    ARM --> ASM_CALLS
    ARM --> SCI
    X86 --> ASM_CALLS

    PTR32 --> M_PTR
    ASM_CALLS --> M_CALLS
    SCI --> M_PATCH
```
Sources: [games/Albion/SR-Main/ptr32.h:1-30](), [games/Albion/SR-Main/x86/SR-asm-calls.asm:25-160](), [SR-games/Albion/SR/arm/instruction_replacements.sci:1-60]()

---

### Calling Convention Bridges and Assembly Shims

Recompiled code often expects arguments in specific registers (e.g., `EAX`, `EDX`, `EBX`) rather than on the stack. The `SR-asm-calls` subsystem provides assembly wrappers that:
*   Save the current register state.
*   Extract arguments from registers or the emulated stack.
*   Invoke the high-level C runtime function.
*   Place the return value back into the appropriate register (usually `EAX`).

For 64-bit platforms, these shims also handle stack alignment requirements (16-byte alignment for x64/ARM) and manage the "Red Zone" where applicable.

For details, see [Calling Convention Bridges and Assembly Shims](#8.1).

**Bridge Implementation Flow**
```mermaid
sequenceDiagram
    participant Game as "Recompiled x86 Logic"
    participant Shim as "SR-asm-calls (Assembly)"
    participant Host as "C Runtime (Game_defs.h)"

    Game->>Shim: CALL SR_fopen (Args in EAX, EDX)
    Note over Shim: Save Volatile Registers
    Note over Shim: Game_Call_Asm_Reg2 Macro
    Shim->>Host: call Game_fopen(arg1, arg2)
    Host-->>Shim: return FILE* (in RAX/EAX)
    Note over Shim: Restore Registers
    Shim-->>Game: RET (Result in EAX)
```
Sources: [games/Albion/SR-Main/x86/SR-asm-calls.asm:143-160](), [games/Albion/SR-Main/arm/SR-asm-calls.s:144-167](), [games/Warcraft/SR-War/x64/SR-asm-calls.asm:225-250]()

---

### Instruction Replacement and Binary Patching

The static recompiler cannot always translate instructions literally, especially when they involve self-modifying code, hardware-specific I/O, or length-dependent loops. The `.sci` (Static Code Injection) files define replacements for specific offsets.

*   **Self-Modifying Code**: Replaced with variables (e.g., `self_mod_width`) that are updated by the runtime [SR-games/Albion/SR/x86/instruction_replacements.sci:39-41]().
*   **Graphics**: VESA calls are intercepted and redirected to the `Game_ScreenWindow` pointer [SR-games/Albion/SR/x86/instruction_replacements.sci:7-9]().
*   **ARM Compatibility**: Instructions like `ADC` or `RCR` require carry-bit swapping because the x86 carry flag and ARM carry flag behave differently in certain arithmetic operations [SR-games/Albion/SR/x86/instruction_replacements.sci:104-110]().

For details, see [Instruction Replacement and Binary Patching](#8.2).

---

### 32-bit Pointer Compatibility (`ptr32.h`)

On 64-bit systems, pointers are 8 bytes, but the recompiled game data structures expect 4-byte pointers. The `ptr32.h` header provides the `PTR32` macro, which ensures that these fields are treated as 32-bit integers in memory but can be cast to host pointers during execution.

This is critical for structures shared between the C runtime and the recompiled assembly, such as the `struc_1` viewport structure in Albion [games/Albion/SR-Main/Albion-3dengine.c:51-56]().

| Macro / Type | Purpose | File |
| :--- | :--- | :--- |
| `PTR32(type)` | Defines a 32-bit compatible pointer field | [games/Albion/SR-Main/ptr32.h]() |
| `self_mod_width` | Global variable for patched width-dependent code | [games/Albion/SR-Main/x86/extern.inc:31]() |
| `Game_ScreenWindow` | Abstracted pointer to the VESA-compatible framebuffer | [games/Albion/SR-Main/x86/extern.inc:24]() |

Sources: [games/Albion/SR-Main/ptr32.h:1-30](), [games/Albion/SR-Main/Albion-3dengine.c:51-56](), [games/Albion/SR-Main/x86/extern.inc:24-31]()

---

