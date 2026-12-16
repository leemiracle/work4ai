<!-- source: DeepWiki mcp.deepwiki.com · repo capstone-engine/capstone · page 3 Architecture-Specific Modules · fetched 2026-11-16 -->

# Architecture-Specific Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCInstrDesc.c](MCInstrDesc.c)
- [MCInstrDesc.h](MCInstrDesc.h)
- [MCRegisterInfo.c](MCRegisterInfo.c)
- [MCRegisterInfo.h](MCRegisterInfo.h)
- [arch/AArch64/AArch64Module.c](arch/AArch64/AArch64Module.c)
- [arch/ARM/ARMGenAsmWriter.inc](arch/ARM/ARMGenAsmWriter.inc)
- [arch/ARM/ARMGenDisassemblerTables.inc](arch/ARM/ARMGenDisassemblerTables.inc)
- [arch/ARM/ARMGenInstrInfo.inc](arch/ARM/ARMGenInstrInfo.inc)
- [arch/ARM/ARMGenRegisterInfo.inc](arch/ARM/ARMGenRegisterInfo.inc)
- [arch/ARM/ARMGenSubtargetInfo.inc](arch/ARM/ARMGenSubtargetInfo.inc)
- [arch/ARM/ARMModule.c](arch/ARM/ARMModule.c)
- [arch/Mips/MipsModule.c](arch/Mips/MipsModule.c)
- [arch/PowerPC/PPCModule.c](arch/PowerPC/PPCModule.c)
- [arch/Sparc/SparcModule.c](arch/Sparc/SparcModule.c)
- [arch/SystemZ/SystemZModule.c](arch/SystemZ/SystemZModule.c)
- [arch/X86/X86GenRegisterInfo.inc](arch/X86/X86GenRegisterInfo.inc)
- [arch/X86/X86Module.c](arch/X86/X86Module.c)
- [arch/XCore/XCoreModule.c](arch/XCore/XCoreModule.c)

</details>



This document provides a high-level overview of how the Capstone Disassembly Engine handles different CPU architectures. Capstone's modular design enables support for a wide range of architectures while maintaining a consistent API. This page explains the common module pattern, the role of LLVM-generated components, and the core data structures used across all architectures.

## Architecture Module Overview

Capstone's architecture-specific modules are located in the `arch/` directory. Each supported architecture follows a standardized structural pattern involving a Disassembler, an Instruction Printer, and a Mapping layer.

```mermaid
graph TD
    A["Capstone Handle (cs_struct)"] --> B["Architecture Module"]
    
    subgraph Module_Components ["Standard Module Pattern"]
        B --> C["Disassembler (Disasm)"]
        B --> D["Instruction Printer (InstPrinter)"]
        B --> E["Mapping Component"]
    end

    subgraph LLVM_Source ["Auto-Sync Source (.inc files)"]
        F["GenDisassemblerTables.inc"] -.-> C
        G["GenAsmWriter.inc"] -.-> D
        H["GenRegisterInfo.inc"] -.-> E
        I["GenInstrInfo.inc"] -.-> E
    end

    C --> J["MCInst (Internal Representation)"]
    J --> D
    J --> E
    E --> K["cs_insn (Public API)"]
```

Sources: [arch/X86/X86Module.c:13-31](), [arch/ARM/ARMModule.c:13-35](), [arch/Mips/MipsModule.c:13-30]()

## The Common Module Pattern

Every architecture module in Capstone (e.g., X86, ARM, MIPS) implements a standard interface to plug into the core engine. This is primarily managed through a "Global Init" function that populates the `cs_struct` with architecture-specific function pointers.

### 1. The Module Entry Point
Each architecture defines a `global_init` function (e.g., `X86_global_init`, `ARM_global_init`) which sets up the dispatch table for the handle.

| Field | Purpose | Example Entity |
|-------|---------|----------------|
| `ud->disasm` | Main decoding logic | `X86_getInstruction` |
| `ud->printer` | Assembly string generation | `ARM_printer` |
| `ud->insn_id` | Map internal opcode to public ID | `Mips_get_insn_id` |
| `ud->reg_name` | String lookup for registers | `AArch64_reg_name` |

Sources: [arch/X86/X86Module.c:13-31](), [arch/AArch64/AArch64Module.c:12-34](), [arch/Sparc/SparcModule.c:11-31]()

### 2. LLVM-Generated Components (.inc files)
Capstone leverages LLVM's TableGen backend to generate massive lookup tables for instruction decoding and printing. These are included as `.inc` files:
*   **`GenDisassemblerTables.inc`**: Contains the state machines for the `MCD_OPC_Decode` logic used to parse raw bytes. [arch/ARM/ARMGenDisassemblerTables.inc:35-126]()
*   **`GenAsmWriter.inc`**: Contains large string buffers (`AsmStrs`) and logic to map opcodes to mnemonics. [arch/ARM/ARMGenAsmWriter.inc:21-180]()
*   **`GenRegisterInfo.inc`**: Defines the register enums and register classes (e.g., `X86_GR32`, `ARM_GPR`). [arch/X86/X86GenRegisterInfo.inc:15-294]()
*   **`GenInstrInfo.inc`**: Provides metadata about instructions, such as implicit registers and operand constraints. [arch/ARM/ARMGenInstrInfo.inc:17-252]()

## Core Internal Structures

The interaction between the disassembler and the printer is mediated by LLVM-derived structures that abstract the hardware details.

### MCInst and MCOperand
`MCInst` is the central "Machine Code Instruction" structure. It holds the internal opcode and an array of `MCOperand` objects representing registers, immediates, or memory references.
Sources: [arch/ARM/ARMGenDisassemblerTables.inc:14-16](), [MCInstrDesc.h:79-96]()

### MCRegisterInfo (MRI)
The `MCRegisterInfo` structure stores the register hierarchy (sub-registers, super-registers) and names. It is initialized during `global_init` using architecture-specific MRI init functions.
Sources: [MCRegisterInfo.c:28-50](), [arch/X86/X86Module.c:15-20]()

```mermaid
graph LR
    subgraph Code_Entities ["Code Entity Space"]
        RI["MCRegisterInfo struct"]
        RD["MCRegisterDesc struct"]
        RC["MCRegisterClass struct"]
    end

    subgraph Logic ["Logic Space"]
        Init["MCRegisterInfo_InitMCRegisterInfo()"]
        Match["MCRegisterInfo_getMatchingSuperReg()"]
        Sub["MCRegisterInfo_getSubReg()"]
    end

    Init -- "populates" --> RI
    RI -- "contains" --> RD
    RI -- "contains" --> RC
    Match -- "queries" --> RI
    Sub -- "queries" --> RI
```

Sources: [MCRegisterInfo.c:28-50](), [MCRegisterInfo.c:86-110](), [MCRegisterInfo.c:112-130]()

## Supported Architecture Groups

For detailed technical implementation of specific architectures, refer to the following child pages:

*   **[X86 Architecture](#3.1)**: Covers the multi-stage decoding pipeline, Intel/AT&T syntax printers, and EFLAGS metadata.
*   **[ARM and AArch64 Architectures](#3.2)**: Covers 32/64-bit ARM, Thumb mode, SME/SVE extensions, and complex addressing modes.
*   **[MIPS Architecture](#3.3)**: Covers MIPS32/64, microMIPS, and MIPS16 variants.
*   **[PowerPC Architecture](#3.4)**: Covers branch predication, Altivec/VSX, and AIX syntax.
*   **[Other Architectures](#3.5)**: Overview of RISC-V, SystemZ, Sparc, TriCore, BPF, WASM, and others.

## Configuration and Options
Architecture modules handle handle-specific configurations via an `option` function. This is where features like syntax (Intel vs AT&T) or modes (32-bit vs 64-bit) are toggled.

```c
// Example from arch/X86/X86Module.c
case CS_OPT_SYNTAX:
    switch (value) {
        case CS_OPT_SYNTAX_INTEL:
            handle->printer = X86_Intel_printInst;
            break;
        case CS_OPT_SYNTAX_ATT:
            handle->printer = X86_ATT_printInst;
            break;
    }
```
Sources: [arch/X86/X86Module.c:59-92](), [arch/PowerPC/PPCModule.c:33-50]()

---

