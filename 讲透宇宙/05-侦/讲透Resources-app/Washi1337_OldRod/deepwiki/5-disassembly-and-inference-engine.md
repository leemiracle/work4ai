<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/OldRod · page 5 Disassembly and Inference Engine · fetched 2026-11-16 -->

# Disassembly and Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs](src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs)
- [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs](src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs)

</details>



The disassembly and inference engine is responsible for reading raw KoiVM bytecode from the `#Koi` stream, decoding instructions, performing agenda-driven abstract interpretation, and recovering the structural control flow and data dependencies of virtualised functions. Orchestrated primarily by `InferenceDisassembler` [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:27-379] and invoked during the `VMCodeRecoveryStage` [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:27-95], this subsystem transforms opaque byte streams into graph representations with typed operations and explicit annotations.

Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:27-379](), [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:27-95]()

---

## Component Relationship Overview

The following diagram illustrates how the core components of the disassembly and inference subsystem collaborate to convert raw byte streams into structured control flow graphs.

```mermaid
graph TD
    subgraph "Core Entities"
        KS[KoiStream] --> ID[InstructionDecoder]
        VC[VMConstants] --> ID
        ID --> IP[InstructionProcessor]
        IP --> PS[ProgramState]
        IP --> CFGB[ControlFlowGraphBuilder]
        IDIS[InferenceDisassembler] --> ID
        IDIS --> IP
        IDIS --> CFGB
        CFGB --> CFG[ControlFlowGraph]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:38-46]()

---

## 5.1 Instruction Decoding and Inference Disassembler

The entry point for transforming raw bytecode into higher-level instruction objects is `InstructionDecoder`, which reads byte streams using `VMConstants` for opcode mappings. The `InferenceDisassembler` coordinates an agenda-driven abstract interpretation loop (`DisassembleFunctions`) that traverses basic block branches, discovers new functions dynamically via `IVMFunctionFactory`, resolves unknown exit keys, and detects Self-Modifying Code (SMC) trampolines via `ISMCTrampolineDetector`.

For detailed information, see [Instruction Decoding and Inference Disassembler](#5.1).

Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:27-188]()

---

## 5.2 Data Flow and Program State

To reason about register contents, stack layouts, and runtime values without full concrete execution, the engine tracks abstract state across instructions. `ProgramState` encapsulates the current IP, execution key, `StackState`, `RegisterState`, and `EHFrame` states. Values on the stack and in registers are wrapped as `SymbolicValue` instances, allowing the engine to trace expressions and handle state merging at control flow join points.

For detailed information, see [Data Flow and Program State](#5.2).

Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:164-177]()

---

## 5.3 Instruction Processing and Control Flow Graphs

`InstructionProcessor` handles state transitions for individual opcodes, updating registers, pushing/popping stack values, and determining branch targets. The resulting blocks and branch relationships are fed into `ControlFlowGraphBuilder`, which constructs the final `ControlFlowGraph` complete with basic blocks, exception handling (EH) clusters, and abnormal edge routing.

For detailed information, see [Instruction Processing and Control Flow Graphs](#5.3).

Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:42-44]()

---

## Data Flow and State Tracking Model

The following diagram maps out the data structures responsible for tracking execution state during abstract interpretation.

```mermaid
graph TD
    subgraph "State Tracking Space"
        PS[ProgramState] --> SS[StackState]
        PS --> RS[RegisterState]
        PS --> EHF[EHFrame]
        SS --> SV[SymbolicValue]
        RS --> SV
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:169-176]()

---

## 5.4 VCall Processing and Annotations

Virtual calls (`VCALL`) encapsulate complex operations such as object boxing, runtime environment calls (`ECALL`), field loads/stores (`LDFLD`/`STFLD`), and metadata token resolution (`TOKEN`). The inference engine resolves these instructions and attaches instances from the `Annotation` type family, embedding high-level semantic metadata directly into the decoded instructions.

For detailed information, see [VCall Processing and Annotations](#5.4).

Sources: [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:130-142]()

---

## 5.5 Stack Frame Layout Detection

KoiVM functions store local variables and parameters within a virtual stack frame structure. The `IFrameLayout` interface and `DefaultFrameLayoutDetector` analyze stack references and frame manipulation patterns to reconstruct parameter lists and local variable types, enabling accurate translation back to standard CIL methods later in the pipeline.

For detailed information, see [Stack Frame Layout Detection](#5.5).

Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:27-46]()

---

