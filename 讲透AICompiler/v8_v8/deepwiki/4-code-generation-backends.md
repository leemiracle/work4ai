<!-- source: DeepWiki mcp.deepwiki.com · repo v8/v8 · page 4 Code Generation Backends · fetched 2026-11-17 -->

# Code Generation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/builtins/arm/builtins-arm.cc](src/builtins/arm/builtins-arm.cc)
- [src/builtins/arm64/builtins-arm64.cc](src/builtins/arm64/builtins-arm64.cc)
- [src/builtins/ia32/builtins-ia32.cc](src/builtins/ia32/builtins-ia32.cc)
- [src/builtins/x64/builtins-x64.cc](src/builtins/x64/builtins-x64.cc)
- [src/codegen/arm/macro-assembler-arm.cc](src/codegen/arm/macro-assembler-arm.cc)
- [src/codegen/arm/macro-assembler-arm.h](src/codegen/arm/macro-assembler-arm.h)
- [src/codegen/arm64/macro-assembler-arm64.cc](src/codegen/arm64/macro-assembler-arm64.cc)
- [src/codegen/arm64/macro-assembler-arm64.h](src/codegen/arm64/macro-assembler-arm64.h)
- [src/codegen/arm64/register-arm64.cc](src/codegen/arm64/register-arm64.cc)
- [src/codegen/arm64/register-arm64.h](src/codegen/arm64/register-arm64.h)
- [src/codegen/ia32/macro-assembler-ia32.cc](src/codegen/ia32/macro-assembler-ia32.cc)
- [src/codegen/ia32/macro-assembler-ia32.h](src/codegen/ia32/macro-assembler-ia32.h)
- [src/codegen/x64/macro-assembler-x64.cc](src/codegen/x64/macro-assembler-x64.cc)
- [src/codegen/x64/macro-assembler-x64.h](src/codegen/x64/macro-assembler-x64.h)
- [src/compiler/backend/arm/code-generator-arm.cc](src/compiler/backend/arm/code-generator-arm.cc)
- [src/compiler/backend/arm/instruction-selector-arm.cc](src/compiler/backend/arm/instruction-selector-arm.cc)
- [src/compiler/backend/arm64/code-generator-arm64.cc](src/compiler/backend/arm64/code-generator-arm64.cc)
- [src/compiler/backend/arm64/instruction-codes-arm64.h](src/compiler/backend/arm64/instruction-codes-arm64.h)
- [src/compiler/backend/arm64/instruction-scheduler-arm64.cc](src/compiler/backend/arm64/instruction-scheduler-arm64.cc)
- [src/compiler/backend/arm64/instruction-selector-arm64.cc](src/compiler/backend/arm64/instruction-selector-arm64.cc)
- [src/compiler/backend/ia32/code-generator-ia32.cc](src/compiler/backend/ia32/code-generator-ia32.cc)
- [src/compiler/backend/ia32/instruction-selector-ia32.cc](src/compiler/backend/ia32/instruction-selector-ia32.cc)
- [src/compiler/backend/instruction-codes.h](src/compiler/backend/instruction-codes.h)
- [src/compiler/backend/instruction-scheduler.cc](src/compiler/backend/instruction-scheduler.cc)
- [src/compiler/backend/instruction-selector.cc](src/compiler/backend/instruction-selector.cc)
- [src/compiler/backend/instruction-selector.h](src/compiler/backend/instruction-selector.h)
- [src/compiler/backend/x64/code-generator-x64.cc](src/compiler/backend/x64/code-generator-x64.cc)
- [src/compiler/backend/x64/instruction-selector-x64.cc](src/compiler/backend/x64/instruction-selector-x64.cc)
- [src/wasm/simd-shuffle.cc](src/wasm/simd-shuffle.cc)
- [src/wasm/simd-shuffle.h](src/wasm/simd-shuffle.h)
- [src/wasm/wasm-external-refs.cc](src/wasm/wasm-external-refs.cc)
- [src/wasm/wasm-external-refs.h](src/wasm/wasm-external-refs.h)
- [test/mjsunit/wasm/half-shuffles.js](test/mjsunit/wasm/half-shuffles.js)
- [test/mjsunit/wasm/quarter-shuffles.js](test/mjsunit/wasm/quarter-shuffles.js)
- [test/mjsunit/wasm/simd-replace-lane-zero.js](test/mjsunit/wasm/simd-replace-lane-zero.js)
- [test/unittests/compiler/arm64/turboshaft-instruction-selector-arm64-unittest.cc](test/unittests/compiler/arm64/turboshaft-instruction-selector-arm64-unittest.cc)
- [test/unittests/compiler/backend/turboshaft-instruction-selector-unittest.h](test/unittests/compiler/backend/turboshaft-instruction-selector-unittest.h)
- [test/unittests/compiler/x64/turboshaft-instruction-selector-x64-unittest.cc](test/unittests/compiler/x64/turboshaft-instruction-selector-x64-unittest.cc)
- [test/unittests/wasm/simd-shuffle-unittest.cc](test/unittests/wasm/simd-shuffle-unittest.cc)

</details>



The code generation backend translates optimized Turboshaft IR into native machine code for target CPU architectures. This is the final stage of the optimizing compiler pipeline.

For earlier compilation stages, see [JavaScript Compilation Pipeline](#3). For detailed instruction selection and FlagsContinuation mechanics, see [Instruction Selection and Scheduling](#4.1). For MacroAssembler details by architecture, see [MacroAssembler Implementations](#4.2). For architecture-specific built-ins, see [Architecture-Specific Builtins](#4.3). For RISC-V specific backend details, see [RISC-V Architecture Support](#4.4).

## Overview

The backend pipeline consists of three phases executed by `Pipeline::GenerateCode()`:

1.  **Instruction Selection**: `InstructionSelector::SelectInstructions()` translates Turboshaft operations into `Instruction` objects with virtual registers.
2.  **Register Allocation**: `RegisterAllocator::AllocateRegisters()` assigns physical registers to virtual registers.
3.  **Code Generation**: `CodeGenerator::AssembleCode()` emits native machine code via `MacroAssembler`.

Title: Backend Pipeline: turboshaft::Graph to Code object
```mermaid
graph TB
    TSGraph["turboshaft::Graph<br/>optimized IR"]
    
    InstrSel["InstructionSelector"]
    InstrSeq["InstructionSequence<br/>instructions_<br/>blocks_"]
    
    RegAlloc["RegisterAllocator"]
    
    CodeGen["CodeGenerator"]
    MacroAsm["MacroAssembler<br/>architecture-specific"]
    Code["Code object"]
    
    TSGraph --> InstrSel
    InstrSel --> InstrSeq
    RegAlloc --> CodeGen
    CodeGen --> MacroAsm
    MacroAsm --> Code
```

Sources: [src/compiler/backend/instruction-selector.h:51-118](), [src/compiler/backend/instruction-selector.cc:119-172](), [src/compiler/backend/arm64/code-generator-arm64.cc:11-23]()

## Instruction Selection

`InstructionSelector` traverses the `turboshaft::Graph` in reverse post-order, converting each `turboshaft::Operation` into one or more `Instruction` objects. The selection is architecture-specific and uses pattern matching to generate optimal instruction sequences. For details, see [Instruction Selection and Scheduling](#4.1).

### InstructionSelector Class Hierarchy

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `InstructionSelector` | [src/compiler/backend/instruction-selector.h]() | Base class with `SelectInstructions()`, `VisitBlock()`, platform dispatch. |
| `OperandGenerator` | [src/compiler/backend/instruction-selector-impl.h]() | Creates `InstructionOperand` (registers, immediates, stack slots). |
| `Arm64OperandGenerator` | [src/compiler/backend/arm64/instruction-selector-arm64.cc:46-193]() | ARM64 immediate encoding, addressing modes. |
| `X64OperandConverter` | [src/compiler/backend/x64/code-generator-x64.cc:132-276]() | x64 memory operands, scale factors. |

Title: InstructionSelector class relationships
```mermaid
graph TB
    InstrSel["InstructionSelector<br/>SelectInstructions()<br/>VisitBlock(Block*)<br/>Emit(InstructionCode)"]
    
    OpGen["OperandGenerator<br/>UseRegister(OpIndex)<br/>DefineAsRegister(OpIndex)<br/>UseImmediate(OpIndex)"]
    
    InstrSeq["InstructionSequence<br/>AddInstruction(Instruction*)<br/>NextVirtualRegister()<br/>instructions_"]
    
    Arm64OpGen["Arm64OperandGenerator<br/>CanBeImmediate(OpIndex, ImmediateMode)<br/>UseOperand(OpIndex, ImmediateMode)"]
    
    X64OpGen["X64OperandConverter<br/>MemoryOperand(size_t*)<br/>ToOperand(InstructionOperand*)"]
    
    InstrSel --> OpGen
    OpGen --> InstrSeq
    InstrSel --> Arm64OpGen
    InstrSel --> X64OpGen
```

Sources: [src/compiler/backend/instruction-selector.h:51-118](), [src/compiler/backend/arm64/instruction-selector-arm64.cc:46-193](), [src/compiler/backend/x64/code-generator-x64.cc:132-276]()

### Pattern Matching and Addressing Modes

Instruction selection pattern-matches `turboshaft::LoadOp` and `turboshaft::StoreOp` to select optimal addressing modes. The selected mode is encoded in the `Instruction` opcode via `AddressingModeField`.

Title: ARM64 addressing mode selection from turboshaft::LoadOp
```mermaid
graph TD
    LoadStoreOp["turboshaft::LoadOp<br/>turboshaft::StoreOp"]
    
    kMode_MRI["kMode_MRI<br/>[base + imm12]<br/>Arm64OperandConverter::MemoryOperand()"]
    
    kMode_MRR["kMode_MRR<br/>[base + index]"]
    
    kMode_Root["kMode_Root<br/>[kRootRegister + offset]"]
    
    kMode_Operand2_R_LSL_I["kMode_Operand2_R_LSL_I<br/>[base + (index << scale)]"]
    
    LoadStoreOp --> kMode_MRI
    LoadStoreOp --> kMode_MRR
    LoadStoreOp --> kMode_Root
    LoadStoreOp --> kMode_Operand2_R_LSL_I
```

Sources: [src/compiler/backend/arm64/code-generator-arm64.cc:203-204](), [src/compiler/backend/arm64/code-generator-arm64.cc:143-168](), [src/compiler/backend/instruction-codes.h:28-45]()

`Arm64OperandGenerator::CanBeImmediate()` determines if a `turboshaft::ConstantOp` can be encoded as an immediate operand:

| ImmediateMode | Method | ARM64 Constraint |
| :--- | :--- | :--- |
| `kArithmeticImm` | `Assembler::IsImmAddSub()` | 12-bit unsigned, optional LSL #12. |
| `kLogical32Imm` | `Assembler::IsImmLogical()` | Bitmask pattern, 32-bit. |
| `kLogical64Imm` | `Assembler::IsImmLogical()` | Bitmask pattern, 64-bit. |
| `kLoadStoreImm8/16/32/64` | `Assembler::IsImmLSScaled()` | Scaled offset or signed 9-bit. |

Sources: [src/compiler/backend/arm64/instruction-selector-arm64.cc:112-177](), [test/unittests/compiler/arm64/turboshaft-instruction-selector-arm64-unittest.cc:74-115]()

## Code Generation

`CodeGenerator::AssembleCode()` emits native machine code by iterating through the register-allocated `InstructionSequence` and calling `MacroAssembler` methods for each `Instruction`.

### CodeGenerator Methods

| Method | Responsibility | Key Operations |
| :--- | :--- | :--- |
| `AssembleCode()` | Main entry point | Iterates blocks, calls `AssembleBlock()`. |
| `AssembleBlock()` | Assembles one block | Emits instructions, handles block connectors. |
| `AssembleInstruction()` | Dispatches instruction | Calls `AssembleArchInstruction()` or `AssembleMove()`. |
| `AssembleArchInstruction()` | Emits arch-specific code | Switch on `ArchOpcode`, calls `masm()->`. |

Title: CodeGenerator method call hierarchy
```mermaid
graph TB
    AssembleCode["CodeGenerator::AssembleCode()"]
    
    AssembleBlock["AssembleBlock(InstructionBlock*)"]
    
    AssembleInstr["AssembleInstruction(Instruction*)"]
    
    AssembleArch["AssembleArchInstruction(Instruction*)<br/>switch(instr->arch_opcode())"]
    
    MacroAsm["MacroAssembler::Add()<br/>MacroAssembler::Ldr()<br/>etc."]
    
    FinishCode["FinishCode()<br/>creates Code object"]
    
    AssembleCode --> AssembleBlock
    AssembleBlock --> AssembleInstr
    AssembleInstr --> AssembleArch
    AssembleArch --> MacroAsm
    AssembleCode --> FinishCode
```

Sources: [src/compiler/backend/arm64/code-generator-arm64.cc:32-299](), [src/compiler/backend/x64/code-generator-x64.cc:132-276]()

### Out-of-Line Code

Complex operations that would bloat the main code stream are implemented as `OutOfLineCode` subclasses.

| OutOfLineCode Subclass | Purpose | Architectures |
| :--- | :--- | :--- |
| `OutOfLineRecordWrite` | Emits write barrier stub call. | x64, ARM64. |

`OutOfLineRecordWrite::Generate()` for ARM64:
1.  Decompress `value_` if pointer compression is enabled.
2.  Check page flags to see if pointers are interesting.
3.  Call appropriate barrier (Ephemeron, Indirect, or standard).

Sources: [src/compiler/backend/arm64/code-generator-arm64.cc:203-204]()

## MacroAssembler Abstraction

`MacroAssembler` provides an abstraction layer over the raw `Assembler`. It handles memory operations, tagged field access, and root register conventions. For details, see [MacroAssembler Implementations](#4.2).

### Root Register Convention
V8 uses a dedicated register (`kRootRegister`) to point to the `IsolateData` roots table.
-   **x64**: Uses `kRootRegister` (r13) [src/codegen/x64/macro-assembler-x64.cc:76-82]().
-   **ARM64**: Uses `x26` as the root register.

### Pointer Compression and Sandboxing
When pointer compression is enabled, `MacroAssembler` provides methods to load/store 32-bit compressed values and decompress them using the cage base.
-   `DecompressTagged`: Expands a 32-bit value to a 64-bit pointer.
-   `LoadTaggedField`: Handles decompression automatically [src/codegen/x64/macro-assembler-x64.cc:112-115]().
-   **Sandboxing**: `MacroAssembler` on x64 includes `EnterSandbox()` and `ExitSandbox()` for hardware-supported sandboxing [src/codegen/x64/macro-assembler-x64.cc:63-73]().

Sources: [src/codegen/x64/macro-assembler-x64.cc:59-133](), [src/codegen/arm64/macro-assembler-arm64.cc:59-97]()

## Multi-Architecture Support

V8 supports a wide range of architectures, each with its own `MacroAssembler` and `InstructionSelector` implementations.

| Architecture | Builtins Implementation | Liftoff (Wasm) Implementation |
| :--- | :--- | :--- |
| **x64** | [src/builtins/x64/builtins-x64.cc]() | `src/wasm/baseline/x64/liftoff-assembler-x64.h` |
| **ARM64** | [src/builtins/arm64/builtins-arm64.cc]() | `src/wasm/baseline/arm64/liftoff-assembler-arm64.h` |
| **ARM** | [src/builtins/arm/builtins-arm.cc]() | `src/wasm/baseline/arm/liftoff-assembler-arm.h` |
| **IA32** | [src/builtins/ia32/builtins-ia32.cc]() | `src/wasm/baseline/ia32/liftoff-assembler-ia32.h` |

### Architecture-Specific Builtins
Builtins like `JSConstructStubGeneric` are implemented manually in assembly for each architecture to handle frame setup and argument passing efficiently.
-   **x64**: `Generate_JSConstructStubGeneric` enters a `CONSTRUCT` frame and allocates the receiver [src/builtins/x64/builtins-x64.cc:169-196]().
-   **ARM64**: `Generate_JSConstructStubGeneric` handles frame setup and argument copying [src/builtins/arm64/builtins-arm64.cc:188-203]().
-   **ARM**: `Generate_JSConstructStubGeneric` pushes parameters and calls `Builtin::kFastNewObject` [src/builtins/arm/builtins-arm.cc:149-187]().
-   **IA32**: `Generate_JSConstructStubGeneric` pushes parameters and calls `Builtin::kFastNewObject` [src/builtins/ia32/builtins-ia32.cc:146-187]().

Sources: [src/builtins/x64/builtins-x64.cc:169-196](), [src/builtins/arm64/builtins-arm64.cc:188-203](), [src/builtins/arm/builtins-arm.cc:149-187](), [src/builtins/ia32/builtins-ia32.cc:146-187]()

## Instruction Scheduling

`InstructionScheduler` reorders instructions within a block to reduce pipeline stalls. It is used at the end of instruction selection [src/compiler/backend/instruction-selector.cc:144-146]().

Title: Instruction Scheduling Data Flow
```mermaid
graph LR
    InstrSeq["InstructionSequence"]
    Sched["InstructionScheduler"]
    Block["InstructionBlock"]
    
    InstrSeq --> Sched
    Sched -->|"Reorder"| Block
    Block -->|"Emit"| CodeGen["CodeGenerator"]
```

Sources: [src/compiler/backend/instruction-selector.cc:144-146](), [src/compiler/backend/instruction-selector.cc:174-190]()

---

