<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/llvm-project · page 5 Target Backends · fetched 2026-11-17 -->

# Target Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/include/clang/Basic/TargetID.h](clang/include/clang/Basic/TargetID.h)
- [clang/include/clang/Driver/Driver.h](clang/include/clang/Driver/Driver.h)
- [clang/include/clang/Driver/ToolChain.h](clang/include/clang/Driver/ToolChain.h)
- [clang/lib/Basic/TargetID.cpp](clang/lib/Basic/TargetID.cpp)
- [clang/lib/Basic/Targets/AMDGPU.cpp](clang/lib/Basic/Targets/AMDGPU.cpp)
- [clang/lib/Basic/Targets/AMDGPU.h](clang/lib/Basic/Targets/AMDGPU.h)
- [clang/lib/Driver/CMakeLists.txt](clang/lib/Driver/CMakeLists.txt)
- [clang/lib/Driver/ClangCLArgs.cpp](clang/lib/Driver/ClangCLArgs.cpp)
- [clang/lib/Driver/ClangCLArgs.h](clang/lib/Driver/ClangCLArgs.h)
- [clang/lib/Driver/Compilation.cpp](clang/lib/Driver/Compilation.cpp)
- [clang/lib/Driver/Driver.cpp](clang/lib/Driver/Driver.cpp)
- [clang/lib/Driver/OffloadBundler.cpp](clang/lib/Driver/OffloadBundler.cpp)
- [clang/lib/Driver/ToolChain.cpp](clang/lib/Driver/ToolChain.cpp)
- [clang/lib/Driver/ToolChains/AMDGPU.cpp](clang/lib/Driver/ToolChains/AMDGPU.cpp)
- [clang/lib/Driver/ToolChains/AMDGPU.h](clang/lib/Driver/ToolChains/AMDGPU.h)
- [clang/lib/Driver/ToolChains/MSVC.cpp](clang/lib/Driver/ToolChains/MSVC.cpp)
- [clang/lib/Driver/ToolChains/MSVC.h](clang/lib/Driver/ToolChains/MSVC.h)
- [clang/test/Driver/aarch64-v98a.c](clang/test/Driver/aarch64-v98a.c)
- [clang/test/Driver/print-supported-extensions-aarch64.c](clang/test/Driver/print-supported-extensions-aarch64.c)
- [clang/test/OffloadTools/clang-offload-bundler/basic.c](clang/test/OffloadTools/clang-offload-bundler/basic.c)
- [clang/tools/clang-offload-bundler/ClangOffloadBundler.cpp](clang/tools/clang-offload-bundler/ClangOffloadBundler.cpp)
- [llvm/include/llvm/CodeGen/TargetInstrInfo.h](llvm/include/llvm/CodeGen/TargetInstrInfo.h)
- [llvm/include/llvm/MC/MCRegisterInfo.h](llvm/include/llvm/MC/MCRegisterInfo.h)
- [llvm/include/llvm/TargetParser/AMDGPUTargetParser.h](llvm/include/llvm/TargetParser/AMDGPUTargetParser.h)
- [llvm/lib/CodeGen/MachineVerifier.cpp](llvm/lib/CodeGen/MachineVerifier.cpp)
- [llvm/lib/Target/AArch64/AArch64Features.td](llvm/lib/Target/AArch64/AArch64Features.td)
- [llvm/lib/Target/AArch64/AArch64InstrFormats.td](llvm/lib/Target/AArch64/AArch64InstrFormats.td)
- [llvm/lib/Target/AArch64/AArch64InstrInfo.cpp](llvm/lib/Target/AArch64/AArch64InstrInfo.cpp)
- [llvm/lib/Target/AArch64/AArch64InstrInfo.h](llvm/lib/Target/AArch64/AArch64InstrInfo.h)
- [llvm/lib/Target/AArch64/AArch64InstrInfo.td](llvm/lib/Target/AArch64/AArch64InstrInfo.td)
- [llvm/lib/Target/AArch64/AArch64Processors.td](llvm/lib/Target/AArch64/AArch64Processors.td)
- [llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td](llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td)
- [llvm/lib/Target/AArch64/AsmParser/AArch64AsmParser.cpp](llvm/lib/Target/AArch64/AsmParser/AArch64AsmParser.cpp)
- [llvm/lib/Target/AArch64/SVEInstrFormats.td](llvm/lib/Target/AArch64/SVEInstrFormats.td)
- [llvm/lib/Target/AMDGPU/GCNRewritePartialRegUses.cpp](llvm/lib/Target/AMDGPU/GCNRewritePartialRegUses.cpp)
- [llvm/lib/Target/ARM/ARMBaseInstrInfo.cpp](llvm/lib/Target/ARM/ARMBaseInstrInfo.cpp)
- [llvm/lib/Target/ARM/ARMBaseInstrInfo.h](llvm/lib/Target/ARM/ARMBaseInstrInfo.h)
- [llvm/lib/Target/ARM/ARMInstrInfo.cpp](llvm/lib/Target/ARM/ARMInstrInfo.cpp)
- [llvm/lib/Target/Hexagon/HexagonHardwareLoops.cpp](llvm/lib/Target/Hexagon/HexagonHardwareLoops.cpp)
- [llvm/lib/Target/Hexagon/HexagonInstrInfo.cpp](llvm/lib/Target/Hexagon/HexagonInstrInfo.cpp)
- [llvm/lib/Target/Hexagon/HexagonInstrInfo.h](llvm/lib/Target/Hexagon/HexagonInstrInfo.h)
- [llvm/lib/Target/Hexagon/HexagonOptAddrMode.cpp](llvm/lib/Target/Hexagon/HexagonOptAddrMode.cpp)
- [llvm/lib/Target/Hexagon/HexagonRegisterInfo.cpp](llvm/lib/Target/Hexagon/HexagonRegisterInfo.cpp)
- [llvm/lib/Target/Hexagon/HexagonVLIWPacketizer.cpp](llvm/lib/Target/Hexagon/HexagonVLIWPacketizer.cpp)
- [llvm/lib/Target/Lanai/LanaiInstrInfo.cpp](llvm/lib/Target/Lanai/LanaiInstrInfo.cpp)
- [llvm/lib/Target/Lanai/LanaiInstrInfo.h](llvm/lib/Target/Lanai/LanaiInstrInfo.h)
- [llvm/lib/Target/PowerPC/PPCInstrInfo.cpp](llvm/lib/Target/PowerPC/PPCInstrInfo.cpp)
- [llvm/lib/Target/PowerPC/PPCInstrInfo.h](llvm/lib/Target/PowerPC/PPCInstrInfo.h)
- [llvm/lib/Target/PowerPC/PPCMIPeephole.cpp](llvm/lib/Target/PowerPC/PPCMIPeephole.cpp)
- [llvm/lib/Target/RISCV/RISCVInstrInfo.cpp](llvm/lib/Target/RISCV/RISCVInstrInfo.cpp)
- [llvm/lib/Target/RISCV/RISCVInstrInfo.h](llvm/lib/Target/RISCV/RISCVInstrInfo.h)
- [llvm/lib/Target/SystemZ/SystemZInstrInfo.cpp](llvm/lib/Target/SystemZ/SystemZInstrInfo.cpp)
- [llvm/lib/Target/SystemZ/SystemZInstrInfo.h](llvm/lib/Target/SystemZ/SystemZInstrInfo.h)
- [llvm/lib/Target/X86/X86InstrInfo.cpp](llvm/lib/Target/X86/X86InstrInfo.cpp)
- [llvm/lib/Target/X86/X86InstrInfo.h](llvm/lib/Target/X86/X86InstrInfo.h)
- [llvm/lib/TargetParser/AMDGPUTargetParser.cpp](llvm/lib/TargetParser/AMDGPUTargetParser.cpp)
- [llvm/test/CodeGen/AArch64/dup-ext-load-combine.ll](llvm/test/CodeGen/AArch64/dup-ext-load-combine.ll)
- [llvm/test/CodeGen/AArch64/fdiv-combine.ll](llvm/test/CodeGen/AArch64/fdiv-combine.ll)
- [llvm/test/CodeGen/AArch64/madd-combine.ll](llvm/test/CodeGen/AArch64/madd-combine.ll)
- [llvm/test/CodeGen/AArch64/madd-combine.mir](llvm/test/CodeGen/AArch64/madd-combine.mir)
- [llvm/test/CodeGen/AArch64/reassocmls.ll](llvm/test/CodeGen/AArch64/reassocmls.ll)
- [llvm/test/CodeGen/AArch64/sve-fixed-length-nontemporal-masked-ldst.ll](llvm/test/CodeGen/AArch64/sve-fixed-length-nontemporal-masked-ldst.ll)
- [llvm/test/CodeGen/AArch64/sve-intrinsics-and-not.ll](llvm/test/CodeGen/AArch64/sve-intrinsics-and-not.ll)
- [llvm/test/CodeGen/AArch64/sve-nontemporal-masked-ldst.ll](llvm/test/CodeGen/AArch64/sve-nontemporal-masked-ldst.ll)
- [llvm/test/CodeGen/AArch64/sve-strict-round-discard.ll](llvm/test/CodeGen/AArch64/sve-strict-round-discard.ll)
- [llvm/test/CodeGen/ARM/machine-sink-debug-instr.ll](llvm/test/CodeGen/ARM/machine-sink-debug-instr.ll)
- [llvm/test/CodeGen/PowerPC/aix-cc-abi.ll](llvm/test/CodeGen/PowerPC/aix-cc-abi.ll)
- [llvm/test/CodeGen/PowerPC/cmp-opt-cr0-live.mir](llvm/test/CodeGen/PowerPC/cmp-opt-cr0-live.mir)
- [llvm/test/CodeGen/PowerPC/convert-ri-addi-to-ri.mir](llvm/test/CodeGen/PowerPC/convert-ri-addi-to-ri.mir)
- [llvm/test/CodeGen/PowerPC/convert-rr-to-ri-instrs-out-of-range.mir](llvm/test/CodeGen/PowerPC/convert-rr-to-ri-instrs-out-of-range.mir)
- [llvm/test/CodeGen/PowerPC/convert-rr-to-ri-instrs.mir](llvm/test/CodeGen/PowerPC/convert-rr-to-ri-instrs.mir)
- [llvm/test/CodeGen/PowerPC/fixup-kill-dead-flag-crash.mir](llvm/test/CodeGen/PowerPC/fixup-kill-dead-flag-crash.mir)
- [llvm/test/CodeGen/PowerPC/fold-rlwinm.mir](llvm/test/CodeGen/PowerPC/fold-rlwinm.mir)
- [llvm/test/CodeGen/PowerPC/peephole-elim-extsw-subreg-input.mir](llvm/test/CodeGen/PowerPC/peephole-elim-extsw-subreg-input.mir)
- [llvm/test/CodeGen/PowerPC/peephole-replaceInstr-after-eliminate-extsw.mir](llvm/test/CodeGen/PowerPC/peephole-replaceInstr-after-eliminate-extsw.mir)
- [llvm/test/CodeGen/PowerPC/sext_elimination.mir](llvm/test/CodeGen/PowerPC/sext_elimination.mir)
- [llvm/test/CodeGen/RISCV/GlobalISel/fpr-gpr-copy-rv32.ll](llvm/test/CodeGen/RISCV/GlobalISel/fpr-gpr-copy-rv32.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/fpr-gpr-copy-rv64.ll](llvm/test/CodeGen/RISCV/GlobalISel/fpr-gpr-copy-rv64.ll)
- [llvm/test/CodeGen/RISCV/machine-sink-jumptable-edge-split.ll](llvm/test/CodeGen/RISCV/machine-sink-jumptable-edge-split.ll)
- [llvm/test/CodeGen/SystemZ/twoaddr-risbg-cc-liveintervals.ll](llvm/test/CodeGen/SystemZ/twoaddr-risbg-cc-liveintervals.ll)
- [llvm/test/CodeGen/SystemZ/twoaddr-risbg-cc-liveintervals.mir](llvm/test/CodeGen/SystemZ/twoaddr-risbg-cc-liveintervals.mir)
- [llvm/test/CodeGen/X86/apx/compress-evex-shld-shrd-commute.mir](llvm/test/CodeGen/X86/apx/compress-evex-shld-shrd-commute.mir)
- [llvm/test/CodeGen/X86/apx/two-address-shld-shrd-commute.mir](llvm/test/CodeGen/X86/apx/two-address-shld-shrd-commute.mir)
- [llvm/test/CodeGen/X86/kcfi-conditional-tailcall.ll](llvm/test/CodeGen/X86/kcfi-conditional-tailcall.ll)
- [llvm/test/DebugInfo/ARM/call-site-callee-operand.ll](llvm/test/DebugInfo/ARM/call-site-callee-operand.ll)
- [llvm/test/MC/AArch64/SVE/ldapro-stlro-diagnostics.s](llvm/test/MC/AArch64/SVE/ldapro-stlro-diagnostics.s)
- [llvm/test/MC/AArch64/SVE/ldapro-stlro.s](llvm/test/MC/AArch64/SVE/ldapro-stlro.s)
- [llvm/test/MC/AArch64/SVE2/directive-arch-negative.s](llvm/test/MC/AArch64/SVE2/directive-arch-negative.s)
- [llvm/test/MC/AArch64/SVE2/directive-arch.s](llvm/test/MC/AArch64/SVE2/directive-arch.s)
- [llvm/test/MC/AArch64/SVE2/directive-arch_extension-negative.s](llvm/test/MC/AArch64/SVE2/directive-arch_extension-negative.s)
- [llvm/test/MC/AArch64/SVE2/directive-arch_extension.s](llvm/test/MC/AArch64/SVE2/directive-arch_extension.s)
- [llvm/test/MC/AArch64/directive-arch-negative.s](llvm/test/MC/AArch64/directive-arch-negative.s)
- [llvm/test/MC/AArch64/directive-arch.s](llvm/test/MC/AArch64/directive-arch.s)
- [llvm/test/MC/AArch64/directive-arch_extension-negative.s](llvm/test/MC/AArch64/directive-arch_extension-negative.s)
- [llvm/test/MC/AArch64/directive-arch_extension.s](llvm/test/MC/AArch64/directive-arch_extension.s)
- [llvm/test/MachineVerifier/dead-def-aliasing.mir](llvm/test/MachineVerifier/dead-def-aliasing.mir)
- [llvm/test/TableGen/RegClassByHwMode.td](llvm/test/TableGen/RegClassByHwMode.td)
- [llvm/test/TableGen/RegisterClassCopyCost.td](llvm/test/TableGen/RegisterClassCopyCost.td)
- [llvm/test/TableGen/RegisterInfoEmitter-noncovered-subreg-lanemask.td](llvm/test/TableGen/RegisterInfoEmitter-noncovered-subreg-lanemask.td)
- [llvm/test/TableGen/RegisterInfoEmitter-superreg-masks.td](llvm/test/TableGen/RegisterInfoEmitter-superreg-masks.td)
- [llvm/test/TableGen/aarch64-apple-tuning-features.td](llvm/test/TableGen/aarch64-apple-tuning-features.td)
- [llvm/test/TableGen/getRegClassFromMatchKind.td](llvm/test/TableGen/getRegClassFromMatchKind.td)
- [llvm/unittests/CodeGen/MachineInstrTest.cpp](llvm/unittests/CodeGen/MachineInstrTest.cpp)
- [llvm/unittests/TargetParser/TargetParserTest.cpp](llvm/unittests/TargetParser/TargetParserTest.cpp)
- [llvm/utils/TableGen/AsmMatcherEmitter.cpp](llvm/utils/TableGen/AsmMatcherEmitter.cpp)
- [llvm/utils/TableGen/Common/CodeGenRegisters.cpp](llvm/utils/TableGen/Common/CodeGenRegisters.cpp)
- [llvm/utils/TableGen/Common/CodeGenRegisters.h](llvm/utils/TableGen/Common/CodeGenRegisters.h)
- [llvm/utils/TableGen/Common/SubtargetFeatureInfo.cpp](llvm/utils/TableGen/Common/SubtargetFeatureInfo.cpp)
- [llvm/utils/TableGen/DXILEmitter.cpp](llvm/utils/TableGen/DXILEmitter.cpp)
- [llvm/utils/TableGen/RegisterBankEmitter.cpp](llvm/utils/TableGen/RegisterBankEmitter.cpp)
- [llvm/utils/TableGen/RegisterInfoEmitter.cpp](llvm/utils/TableGen/RegisterInfoEmitter.cpp)
- [mlir/lib/TableGen/Attribute.cpp](mlir/lib/TableGen/Attribute.cpp)
- [mlir/lib/TableGen/Builder.cpp](mlir/lib/TableGen/Builder.cpp)
- [mlir/lib/TableGen/Property.cpp](mlir/lib/TableGen/Property.cpp)
- [mlir/lib/TableGen/Type.cpp](mlir/lib/TableGen/Type.cpp)

</details>



## Purpose and Scope

This document provides an overview of LLVM's target-specific backend systems, which are responsible for lowering target-independent LLVM IR to architecture-specific machine code. Target backends implement instruction selection, register allocation integration, calling conventions, and code emission for specific processor architectures. Each backend provides customized lowering strategies through the `TargetLowering` interface and defines legal operations, types, and optimization patterns for its target architecture.

As a parent page, this overview introduces the common architecture shared across backends—such as subtarget feature management, instruction information (`TargetInstrInfo`), register information (`TargetRegisterInfo`), and target-parsing libraries (`TargetParser`). For deep technical details on individual backends, refer to the child pages:
- [AArch64 Backend](#5.1)
- [X86 Backend](#5.2)
- [RISC-V Backend](#5.3)
- [AMDGPU Backend](#5.4)
- [SPIRV, DirectX, and HLSL Backends](#5.5)
- [Other Backends: ARM, PowerPC, WebAssembly, and LoongArch](#5.6)

For information about the target-independent SelectionDAG framework used by backends, see [SelectionDAG and Target Lowering Framework](#4.1). For architecture-agnostic optimization passes that precede backend lowering, see [LLVM Optimization Infrastructure](#3).

Sources: [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:1-58](), [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:1-42](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47]()

---

## Backend Architecture Overview

LLVM target backends transform target-independent SelectionDAG or GlobalISel representations into machine-specific instructions through a series of lowering, legalization, and selection phases. Each backend inherits from `TargetLowering` and customizes operation legality, type support, and instruction patterns. Target parsing utilities (such as those in `llvm/lib/TargetParser/`) process hardware features and CPU strings at both frontend and backend boundaries.

### Diagram: Backend Compilation Flow
```mermaid
graph TB
    subgraph "Target-Independent IR"
        [LLVMIR] --> [SDBuilder]
        LLVMIR["LLVM IR<br/>(target-independent)"]
        SDBuilder["SelectionDAGBuilder<br/>IR to DAG conversion"]
    end
    
    subgraph "Backend Framework"
        [TLI]
        [SelectDAG]
        [Legalizer]
        [Combiner]
        TLI["TargetLowering<br/>Base class interface"]
        SelectDAG["SelectionDAG<br/>Target-independent DAG"]
        Legalizer["DAGLegalizer<br/>Type/Op legalization"]
        Combiner["DAGCombiner<br/>Optimization"]
    end
    
    subgraph "Backend Implementations"
        [X86TM]
        [AArch64TM]
        [RISCVTM]
        [GCNSub]
        X86TM["X86TargetMachine<br/>X86TargetMachine.cpp"]
        AArch64TM["AArch64TargetMachine<br/>AArch64TargetMachine.cpp"]
        RISCVTM["RISCVTargetMachine<br/>RISCVTargetMachine.cpp"]
        GCNSub["GCNSubtarget<br/>GCNSubtarget.h"]
    end
    
    subgraph "Instruction Selection & Target Parser"
        [ISel]
        [TableGen]
        [TargetParser]
        ISel["InstructionSelector<br/>Pattern matching"]
        TableGen["TableGen Patterns<br/>*.td instruction defs"]
        TargetParser["TargetParser<br/>AMDGPUTargetParser.cpp"]
    end
    
    subgraph "Machine IR"
        [MIR]
        [RegAlloc]
        [AsmPrinter]
        MIR["MachineInstr<br/>Machine instructions"]
        RegAlloc["Register Allocator"]
        AsmPrinter["Assembly Emission"]
    end
    
    SDBuilder --> SelectDAG
    SelectDAG --> TLI
    
    TLI --> X86TM
    TLI --> AArch64TM
    TLI --> RISCVTM
    TLI --> GCNSub
    
    Legalizer["Legalizer<br/>llvm/CodeGen/GlobalISel/Legalizer.h"]
    Combiner["Combiner<br/>llvm/CodeGen/GlobalISel/Combiner.h"]
    ISel["InstructionSelect<br/>llvm/CodeGen/GlobalISel/InstructionSelect.h"]

    X86TM --> Legalizer
    AArch64TM --> Legalizer
    RISCVTM --> Legalizer
    GCNSub --> Legalizer
    
    Legalizer --> Combiner
    Combiner --> ISel
    
    TableGen -.-> ISel
    TargetParser -.-> GCNSub
    ISel --> MIR
    MIR --> RegAlloc
    RegAlloc --> AsmPrinter
```
Sources: [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp:1-30](), [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:12-25](), [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:13-25](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47](), [llvm/lib/Passes/PassBuilder.cpp:113-116]()

---

## Target Lowering and Instruction Info

The `TargetLowering` class provides the primary interface for backend-specific customization. Additionally, `TargetInstrInfo` (implemented as `SIInstrInfo`, `X86InstrInfo`, `AArch64InstrInfo`, and `RISCVInstrInfo`) provides hooks for instruction properties, such as branch analysis, stack slot access, and rematerialization. Subtarget feature management is handled via TableGen-generated subtarget structures (such as `GCNSubtarget` and `AMDGPU::getFeatureBitset`) that configure hardware capabilities at runtime and compile time [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-125]().

### Diagram: Core Backend Class Interaction
```mermaid
graph TD
    subgraph "Backend Interface Classes"
        TII["TargetInstrInfo<br/>llvm/include/llvm/CodeGen/TargetInstrInfo.h"]
        TM["TargetMachine<br/>llvm/Target/TargetMachine.h"]
        Subtarget["TargetSubtargetInfo<br/>llvm/include/llvm/CodeGen/TargetSubtargetInfo.h"]
    end

    subgraph "Backend Implementations"
        SIInstrInfo["SIInstrInfo<br/>llvm/lib/Target/AMDGPU/SIInstrInfo.h<br/>- isVALU()<br/>- resultDependsOnExec()"]
        X86InstrInfo["X86InstrInfo<br/>llvm/lib/Target/X86/X86InstrInfo.h<br/>- isCoalescableExtInstr()"]
        AArch64InstrInfo["AArch64InstrInfo<br/>llvm/lib/Target/AArch64/AArch64InstrInfo.h<br/>- getInstSizeInBytes()"]
        RISCVInstrInfo["RISCVInstrInfo<br/>llvm/lib/Target/RISCV/RISCVInstrInfo.h<br/>- isLoadFromStackSlot()"]
        AArch64TargetMachine["AArch64TargetMachine<br/>llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:12-20"]
        X86TargetMachine["X86TargetMachine<br/>llvm/lib/Target/X86/X86TargetMachine.cpp"]
        RISCVTargetMachine["RISCVTargetMachine<br/>llvm/lib/Target/RISCV/RISCVTargetMachine.cpp"]
        GCNSubtarget["GCNSubtarget<br/>llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47"]
    end

    TII --> SIInstrInfo
    TII --> X86InstrInfo
    TII --> AArch64InstrInfo
    TII --> RISCVInstrInfo

    TM --> AArch64TargetMachine
    TM --> X86TargetMachine
    TM --> RISCVTargetMachine

    Subtarget --> GCNSubtarget
```
Sources: [llvm/include/llvm/CodeGen/TargetInstrInfo.h:1-50](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-125](), [llvm/lib/Target/X86/X86TargetMachine.cpp:1-50](), [llvm/lib/Target/RISCV/RISCVInstrInfo.cpp:104-187]()

### Operation Action Configuration

Backends configure how each operation is handled for each value type through `setOperationAction()`. 

| Action | Description | Example Usage |
|--------|-------------|---------------|
| `Legal` | Supported by target | X86 `i32` `ADD` |
| `Promote` | Promote to larger type | `i8` arithmetic to `i32` |
| `Expand` | Expand to simpler ops | Handled via `TargetLowering` hooks |
| `Custom` | Backend hook | Target-specific legalization |

Sources: [llvm/include/llvm/CodeGen/TargetInstrInfo.h:1-50](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-125](), [llvm/lib/Target/X86/X86TargetMachine.cpp:1-50](), [llvm/lib/Target/RISCV/RISCVInstrInfo.cpp:104-187]()

---

## Major Backends Overview

LLVM includes a wide variety of target backends ranging from general-purpose CPUs to specialized GPU and accelerator architectures.

### 5.1 AArch64 Backend
The AArch64 backend targets the 64-bit ARM architecture. It provides comprehensive support for NEON fixed-length vectors, SVE (Scalable Vector Extension) scalable vectors, and SME (Scalable Matrix Extension) ABI handling. It utilizes TableGen definitions (`AArch64InstrInfo.td`, `AArch64SVEInstrInfo.td`, `SVEInstrFormats.td`) and supports both SelectionDAG and GlobalISel instruction selection paths. The AArch64 pass pipeline is initialized in `LLVMInitializeAArch64Target()` [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:1-166](). For details, see [AArch64 Backend](#5.1).

Sources: [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:12-58](), [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:1-166]()

### 5.2 X86 Backend
The X86 backend supports Intel and AMD x86-32 and x86-64 architectures. It handles complex instruction sets spanning SSE, AVX, and AVX-512, alongside specialized features like PDEP/PEXT, PCLMULQDQ carry-less multiplication, GFNI, APX conditional copies (`CCMP`), big-integer legalization, and AMX matrix intrinsic lowering. The X86 pass pipeline is initialized in `LLVMInitializeX86Target()` [llvm/lib/Target/X86/X86TargetMachine.cpp:1-166](). For details, see [X86 Backend](#5.2).

Sources: [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp:1-40](), [llvm/lib/Target/X86/X86TargetMachine.cpp:1-166]()

### 5.3 RISC-V Backend
The RISC-V backend implements the modular RISC-V ISA, supporting RV32I/RV64I bases as well as the Packed SIMD (`P`) extension, Vector (`V`) extension with scalable vectors, Zvk cryptography instructions, and vendor extensions (such as Qualcomm Xqci and Andes extensions). ISA feature management is driven by TableGen feature definitions. The RISC-V pass pipeline is initialized in `LLVMInitializeRISCVTarget()` [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:114-154](). For details, see [RISC-V Backend](#5.3).

Sources: [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:13-42](), [llvm/lib/Target/RISCV/RISCVFeatures.td:1-30](), [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:114-154]()

### 5.4 AMDGPU Backend
The AMDGPU backend targets AMD GCN and CDNA GPU architectures. It implements custom lowering via `SIISelLowering` and `AMDGPUISelLowering`, hazard recognition in `SIInstrInfo`, register allocation and frame index elimination in `SIRegisterInfo`, and memory synchronization tracking via `SIInsertWaitcnts`. Target parsing is managed through `AMDGPUTargetParser.cpp` and `GCNSubtarget`. For details, see [AMDGPU Backend](#5.4).

Sources: [llvm/lib/TargetParser/AMDGPUTargetParser.cpp:1-25](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47]()

### 5.5 SPIRV, DirectX, and HLSL Backends
These backends target non-traditional and shading language execution environments. The SPIR-V backend supports Vulkan and OpenCL execution models; the DirectX backend translates IR to DXIL via `DXIL.td` and related analysis passes; and the HLSL backend integrates semantic analysis (`SemaHLSL`) and builtin code generation. Additionally, the NVPTX backend supports NVIDIA PTX targets. For details, see [SPIRV, DirectX, and HLSL Backends](#5.5).

Sources: [llvm/docs/ReleaseNotes.md:169-172]()

### 5.6 Other Backends: ARM, PowerPC, WebAssembly, and LoongArch
LLVM also maintains robust support for other architectures: the ARM/Thumb backend with NEON and FastISel [llvm/lib/Target/ARM/ARMFastISel.cpp:1-30](); the PowerPC backend supporting Altivec and VSX vector extensions; the WebAssembly backend featuring `CFGStackify` and Emscripten EH/SjLj handling [llvm/lib/Target/WebAssembly/WebAssemblyCodeGenPassBuilder.cpp:1-30](); and the LoongArch backend with `LSX` and `LASX` vector extensions. The ARM pass pipeline is initialized in `LLVMInitializeARMTarget()` [llvm/lib/Target/ARM/ARMTargetMachine.cpp:91-120](). For details, see [Other Backends: ARM, PowerPC, WebAssembly, and LoongArch](#5.6).

Sources: [llvm/lib/Target/ARM/ARMTargetMachine.cpp:1-30](), [llvm/lib/Target/PowerPC/PPCTargetMachine.cpp:1-30](), [llvm/lib/Target/ARM/ARMFastISel.cpp:1-30](), [llvm/lib/Target/WebAssembly/WebAssemblyCodeGenPassBuilder.cpp:1-30](), [llvm/lib/Target/ARM/ARMTargetMachine.cpp:91-120]()

---

## Target Parser and Feature Management

Target-specific features, CPU names, and subarch mappings are validated and parsed through LLVM's `TargetParser` library (`llvm/lib/TargetParser/`). For instance, `AMDGPUTargetParser.cpp` and `AMDGPUTargetParser.h` define GPU kinds (`GPUKind`), feature bitsets (`AMDGPUFeatureBitset`), ISA versions, and compatibility helpers between driver and backend components [llvm/lib/TargetParser/AMDGPUTargetParser.cpp:1-25](), [llvm/include/llvm/TargetParser/AMDGPUTargetParser.h:32-53](). The `TargetParser` also includes unit tests like `TargetParserTest.cpp` to ensure correct parsing of ARM and AArch64 architectures [llvm/unittests/TargetParser/TargetParserTest.cpp:1-30]().

### Diagram: Target Parser Feature Lookup Flow
```mermaid
graph TD
    subgraph "Driver / Frontend"
        ClangDriver["Clang Driver<br/>clang/lib/Driver/Driver.cpp"]
        AMDGPUToolChain["AMDGPU Toolchain Feature Detection<br/>clang/lib/Driver/ToolChains/AMDGPU.cpp"]
    end

    subgraph "TargetParser Library"
        AMDGPUTargetParser["AMDGPUTargetParser.cpp<br/>- getAMDGPUInfo()<br/>- parseArchAMDGCN()"]
        TargetParserHeader["AMDGPUTargetParser.h<br/>GPUKind, AMDGPUFeatureBitset"]
        TargetParserTest["TargetParserTest.cpp<br/>Unit testing for ARM/AArch64 parsing"]
    end

    subgraph "Backend Subtarget"
        GCNSubtarget["GCNSubtarget<br/>llvm/lib/Target/AMDGPU/GCNSubtarget.h"]
        AMDGPUTargetDefEmitter["AMDGPUTargetDefEmitter.cpp<br/>TableGen GPU table emitter"]
    end

    ClangDriver --> AMDGPUTargetParser
    AMDGPUToolChain --> AMDGPUTargetParser
    AMDGPUTargetParser --> TargetParserHeader
    AMDGPUTargetParser --> GCNSubtarget
    AMDGPUTargetDefEmitter -.-> AMDGPUTargetParser
    TargetParserTest --> AMDGPUTargetParser
```
Sources: [llvm/lib/TargetParser/AMDGPUTargetParser.cpp:1-25](), [llvm/include/llvm/TargetParser/AMDGPUTargetParser.h:32-53](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47](), [llvm/utils/TableGen/Basic/AMDGPUTargetDefEmitter.cpp:1-35](), [llvm/unittests/TargetParser/TargetParserTest.cpp:1-30](), [clang/lib/Driver/Driver.cpp:10-26]()

---

## Key Backend Files and Entry Points

| Backend | Key Instruction Info / Lowering | Purpose |
|---------|-------------------|---------|
| **X86** | `X86CodeGenPassBuilder.cpp` | Pass pipeline construction [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp:1-30]() |
| **AArch64** | `AArch64TargetMachine.cpp` | Target initialization and pass configuration [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:12-58]() |
| **RISC-V** | `RISCVTargetMachine.cpp` | RISC-V target machine definition and subtarget setup [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:13-42]() |
| **AMDGPU** | `GCNSubtarget.h` / `AMDGPUTargetParser.cpp` | Subtarget feature management and ISA versioning [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47](), [llvm/lib/TargetParser/AMDGPUTargetParser.cpp:1-25]() |
| **TargetParser** | `AMDGPUTargetParser.h` | Hardware feature recognition and subarch parsing [llvm/include/llvm/TargetParser/AMDGPUTargetParser.h:32-53]() |

Sources: [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp:1-30](), [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:12-58](), [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:13-42](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47](), [llvm/include/llvm/TargetParser/AMDGPUTargetParser.h:32-53]()

---

