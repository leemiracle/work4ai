<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/llvm-project · page 4 LLVM Code Generation and Instruction Selection · fetched 2026-11-17 -->

# LLVM Code Generation and Instruction Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lld/wasm/Writer.cpp](lld/wasm/Writer.cpp)
- [llvm/include/llvm/CodeGen/FunctionLoweringInfo.h](llvm/include/llvm/CodeGen/FunctionLoweringInfo.h)
- [llvm/include/llvm/CodeGen/MachineBasicBlock.h](llvm/include/llvm/CodeGen/MachineBasicBlock.h)
- [llvm/include/llvm/CodeGen/MachineConstantPool.h](llvm/include/llvm/CodeGen/MachineConstantPool.h)
- [llvm/include/llvm/CodeGen/MachineFunction.h](llvm/include/llvm/CodeGen/MachineFunction.h)
- [llvm/include/llvm/IR/EHPersonalities.h](llvm/include/llvm/IR/EHPersonalities.h)
- [llvm/include/llvm/IR/InlineAsm.h](llvm/include/llvm/IR/InlineAsm.h)
- [llvm/include/llvm/MC/MCRegisterInfo.h](llvm/include/llvm/MC/MCRegisterInfo.h)
- [llvm/lib/CodeGen/CodeGenPrepare.cpp](llvm/lib/CodeGen/CodeGenPrepare.cpp)
- [llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp](llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp)
- [llvm/lib/CodeGen/LiveIntervalUnion.cpp](llvm/lib/CodeGen/LiveIntervalUnion.cpp)
- [llvm/lib/CodeGen/MIRParser/MILexer.cpp](llvm/lib/CodeGen/MIRParser/MILexer.cpp)
- [llvm/lib/CodeGen/MIRParser/MILexer.h](llvm/lib/CodeGen/MIRParser/MILexer.h)
- [llvm/lib/CodeGen/MIRParser/MIParser.cpp](llvm/lib/CodeGen/MIRParser/MIParser.cpp)
- [llvm/lib/CodeGen/MachineBasicBlock.cpp](llvm/lib/CodeGen/MachineBasicBlock.cpp)
- [llvm/lib/CodeGen/MachineIDFSSAUpdater.cpp](llvm/lib/CodeGen/MachineIDFSSAUpdater.cpp)
- [llvm/lib/CodeGen/MachineSink.cpp](llvm/lib/CodeGen/MachineSink.cpp)
- [llvm/lib/CodeGen/OptimizePHIs.cpp](llvm/lib/CodeGen/OptimizePHIs.cpp)
- [llvm/lib/CodeGen/PHIElimination.cpp](llvm/lib/CodeGen/PHIElimination.cpp)
- [llvm/lib/CodeGen/ProcessImplicitDefs.cpp](llvm/lib/CodeGen/ProcessImplicitDefs.cpp)
- [llvm/lib/CodeGen/RDFGraph.cpp](llvm/lib/CodeGen/RDFGraph.cpp)
- [llvm/lib/CodeGen/SelectionDAG/FunctionLoweringInfo.cpp](llvm/lib/CodeGen/SelectionDAG/FunctionLoweringInfo.cpp)
- [llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp](llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp)
- [llvm/lib/CodeGen/SelectionDAG/SelectionDAGISel.cpp](llvm/lib/CodeGen/SelectionDAG/SelectionDAGISel.cpp)
- [llvm/lib/CodeGen/SelectionDAG/StatepointLowering.cpp](llvm/lib/CodeGen/SelectionDAG/StatepointLowering.cpp)
- [llvm/lib/DebugInfo/DWARF/DWARFExpressionPrinter.cpp](llvm/lib/DebugInfo/DWARF/DWARFExpressionPrinter.cpp)
- [llvm/lib/DebugInfo/PDB/Native/PDBFile.cpp](llvm/lib/DebugInfo/PDB/Native/PDBFile.cpp)
- [llvm/lib/DebugInfo/PDB/PDBSymbolFunc.cpp](llvm/lib/DebugInfo/PDB/PDBSymbolFunc.cpp)
- [llvm/lib/IR/EHPersonalities.cpp](llvm/lib/IR/EHPersonalities.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUAsmPrinter.h](llvm/lib/Target/AMDGPU/AMDGPUAsmPrinter.h)
- [llvm/lib/Target/AMDGPU/GCNRewritePartialRegUses.cpp](llvm/lib/Target/AMDGPU/GCNRewritePartialRegUses.cpp)
- [llvm/lib/Target/ARM/ARMFrameLowering.cpp](llvm/lib/Target/ARM/ARMFrameLowering.cpp)
- [llvm/lib/Target/ARM/ARMSubtarget.cpp](llvm/lib/Target/ARM/ARMSubtarget.cpp)
- [llvm/lib/Target/XCore/XCoreFrameLowering.cpp](llvm/lib/Target/XCore/XCoreFrameLowering.cpp)
- [llvm/lib/Transforms/IPO/SampleProfile.cpp](llvm/lib/Transforms/IPO/SampleProfile.cpp)
- [llvm/lib/Transforms/Scalar/GVNHoist.cpp](llvm/lib/Transforms/Scalar/GVNHoist.cpp)
- [llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp](llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp)
- [llvm/lib/Transforms/Scalar/RewriteStatepointsForGC.cpp](llvm/lib/Transforms/Scalar/RewriteStatepointsForGC.cpp)
- [llvm/lib/Transforms/Scalar/SROA.cpp](llvm/lib/Transforms/Scalar/SROA.cpp)
- [llvm/lib/Transforms/Utils/StripGCRelocates.cpp](llvm/lib/Transforms/Utils/StripGCRelocates.cpp)
- [llvm/test/CodeGen/AMDGPU/phi-elimination-split-critical-edge-undef-phi-source.mir](llvm/test/CodeGen/AMDGPU/phi-elimination-split-critical-edge-undef-phi-source.mir)
- [llvm/test/CodeGen/AMDGPU/phi-elimination-subrange-liveintervals.mir](llvm/test/CodeGen/AMDGPU/phi-elimination-subrange-liveintervals.mir)
- [llvm/test/CodeGen/AMDGPU/process-implicit-defs-set-dead.mir](llvm/test/CodeGen/AMDGPU/process-implicit-defs-set-dead.mir)
- [llvm/test/CodeGen/Hexagon/phi-elim-subreg-lanes.mir](llvm/test/CodeGen/Hexagon/phi-elim-subreg-lanes.mir)
- [llvm/test/CodeGen/MIR/Generic/basic-blocks.mir](llvm/test/CodeGen/MIR/Generic/basic-blocks.mir)
- [llvm/test/CodeGen/MIR/Generic/fp-infinity.mir](llvm/test/CodeGen/MIR/Generic/fp-infinity.mir)
- [llvm/test/CodeGen/MIR/Generic/machine-basic-block-cleanup-funclet-entry.mir](llvm/test/CodeGen/MIR/Generic/machine-basic-block-cleanup-funclet-entry.mir)
- [llvm/test/CodeGen/MIR/Generic/machine-basic-block-ehcont-target.mir](llvm/test/CodeGen/MIR/Generic/machine-basic-block-ehcont-target.mir)
- [llvm/test/CodeGen/MIR/Generic/machine-basic-block-max-bytes-for-alignment-errors.mir](llvm/test/CodeGen/MIR/Generic/machine-basic-block-max-bytes-for-alignment-errors.mir)
- [llvm/test/CodeGen/WebAssembly/function-bitcasts.ll](llvm/test/CodeGen/WebAssembly/function-bitcasts.ll)
- [llvm/test/CodeGen/X86/phi-elimination-dead-def.mir](llvm/test/CodeGen/X86/phi-elimination-dead-def.mir)
- [llvm/test/CodeGen/X86/postra-machine-sink-eh-pad.mir](llvm/test/CodeGen/X86/postra-machine-sink-eh-pad.mir)
- [llvm/test/CodeGen/X86/process-implicit-defs-physreg-dead.mir](llvm/test/CodeGen/X86/process-implicit-defs-physreg-dead.mir)
- [llvm/test/CodeGen/X86/statepoint-relocate-eh.ll](llvm/test/CodeGen/X86/statepoint-relocate-eh.ll)
- [llvm/test/TableGen/RegClassByHwMode.td](llvm/test/TableGen/RegClassByHwMode.td)
- [llvm/test/TableGen/RegisterClassCopyCost.td](llvm/test/TableGen/RegisterClassCopyCost.td)
- [llvm/test/TableGen/RegisterInfoEmitter-noncovered-subreg-lanemask.td](llvm/test/TableGen/RegisterInfoEmitter-noncovered-subreg-lanemask.td)
- [llvm/test/TableGen/RegisterInfoEmitter-superreg-masks.td](llvm/test/TableGen/RegisterInfoEmitter-superreg-masks.td)
- [llvm/test/TableGen/getRegClassFromMatchKind.td](llvm/test/TableGen/getRegClassFromMatchKind.td)
- [llvm/test/Transforms/CodeGenPrepare/X86/freeze-brcond.ll](llvm/test/Transforms/CodeGenPrepare/X86/freeze-brcond.ll)
- [llvm/test/Transforms/SROA/load-store-overlap.ll](llvm/test/Transforms/SROA/load-store-overlap.ll)
- [llvm/test/Transforms/Util/strip-gc-relocates.ll](llvm/test/Transforms/Util/strip-gc-relocates.ll)
- [llvm/test/Verifier/gc_relocate_type.ll](llvm/test/Verifier/gc_relocate_type.ll)
- [llvm/unittests/CodeGen/MachineInstrTest.cpp](llvm/unittests/CodeGen/MachineInstrTest.cpp)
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

This page documents LLVM's code generation infrastructure that transforms target-independent LLVM IR into target-specific machine instructions. It covers the instruction selection phase, which sits between LLVM IR optimization (see [LLVM Optimization Infrastructure](#3)) and the target-specific backends (see [Target Backends](#5)).

The material focuses on:
- The SelectionDAG instruction selection framework (the mature and most widely used path).
- The GlobalISel alternative instruction selection framework.
- Type and operation legalization mechanisms.
- The `TargetLowering` interface for target-specific customization.
- The AsmPrinter for emitting assembly or object files.
- Target machine and pass pipeline construction (`CodeGenPassBuilder`, `PassRegistry.def`).

For details on specific optimizations within SelectionDAG, see [SelectionDAG and Target Lowering Framework](#4.1). For details on the GlobalISel pipeline and post-selection passes, see [GlobalISel and Machine-Level Passes](#4.2).

Sources: `[llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:1-12](), [llvm/include/llvm/Target/TargetMachine.h:8-20]()`

## Code Generation Pipeline Overview

The code generation pipeline transforms optimized LLVM IR into machine code through several distinct phases. LLVM provides two primary instruction selection frameworks: SelectionDAG (the mature, production path) and GlobalISel (an alternative designed for performance and flexibility). Target machines construct their pass pipelines using `CodeGenPassBuilder` and register passes via `PassRegistry.def` `[llvm/lib/Passes/CodeGenPassBuilder.cpp:1-16]`.

### Pipeline Flow and Code Entities

The following diagram maps the high-level compilation flow to the specific C++ classes and files responsible for each stage.

```mermaid
graph TB
    IR["LLVMIR<br/>(Optimized Module)"]
    
    subgraph "Instruction Selection Phase"
        SELDAG_PATH["SelectionDAGPath"]
        GISEL_PATH["GlobalISelPath"]
    end
    
    subgraph "SelectionDAG Pipeline"
        BUILDER["SelectionDAGBuilder::visitInstruction<br/>[SelectionDAGBuilder.cpp:1-12]"]
        INIT_DAG["InitialDAG<br/>(ISD Opcodes)<br/>[ISDOpcodes.h]"]
        COMBINE1["DAGCombiner::run<br/>[DAGCombiner.cpp]"]
        TYPE_LEG["TypeLegalization<br/>DAGTypeLegalizer<br/>[LegalizeTypes.h]"]
        COMBINE2["DAGCombiner::run<br/>[DAGCombiner.cpp]"]
        OP_LEG["OperationLegalization<br/>LegalizeOp<br/>[LegalizeDAG.cpp]"]
        COMBINE3["DAGCombiner::run<br/>[DAGCombiner.cpp]"]
        ISEL["SelectionDAGISel::SelectCode<br/>[SelectionDAGISel.cpp]"]
    end
    
    subgraph "GlobalISel Pipeline"
        IRXLATOR["IRTranslator<br/>[IRTranslator.cpp:1-12]"]
        LEGALIZER["Legalizer<br/>[Legalizer.h]"]
        REGBANK["RegBankSelect<br/>[RegBankSelect.h]"]
        INSTSEL["InstructionSelect<br/>[InstructionSelect.h]"]
    end
    
    subgraph "Common Backend"
        MIR["MachineIR<br/>(MachineInstr)<br/>[MachineInstr.h]"]
        REGALLOC["RegisterAllocation<br/>(RegAllocFast)<br/>[RegAllocFast.cpp:1-24]"]
        ASMPRINTER["AsmPrinter::runOnMachineFunction<br/>[AsmPrinter.cpp:87-87]"]
        MCODE["MachineCode / Assembly"]
    end
    
    IR --> SELDAG_PATH
    IR --> GISEL_PATH
    
    SELDAG_PATH --> BUILDER
    BUILDER --> INIT_DAG
    INIT_DAG --> COMBINE1
    COMBINE1 --> TYPE_LEG
    TYPE_LEG --> COMBINE2
    COMBINE2 --> OP_LEG
    OP_LEG --> COMBINE3
    COMBINE3 --> ISEL
    
    GISEL_PATH --> IRXLATOR
    IRXLATOR --> LEGALIZER
    LEGALIZER --> REGBANK
    REGBANK --> INSTSEL
    
    ISEL --> MIR
    INSTSEL --> MIR
    MIR --> REGALLOC
    REGALLOC --> ASMPRINTER
    ASMPRINTER --> MCODE
```

Sources: `[llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp:1-12](), [llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp:1-12](), [llvm/lib/CodeGen/RegAllocFast.cpp:1-24](), [llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:87-87]()`

### Pass Pipeline Construction and Target Machine

The target machine infrastructure orchestrates how target-specific passes and pipeline builders (`CodeGenPassBuilder`) configure the backend flow. Target initializations register their target-specific passes via `PassRegistry.def` `[llvm/include/llvm/Passes/MachinePassRegistry.def]()` and helper functions such as `initializeGlobalISel()` `[llvm/include/llvm/InitializePasses.h:48-48]()` and target-specific pass initializers as seen in `RISCVTargetMachine.cpp` `[llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:114-154]()`. The `TargetPassConfig` class `[llvm/lib/CodeGen/TargetPassConfig.cpp:14-14]()` is responsible for adding target-specific passes to the pipeline.

Sources: `[llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:114-154](), [llvm/include/llvm/Passes/MachinePassRegistry.def](), [llvm/include/llvm/InitializePasses.h:48-48](), [llvm/lib/CodeGen/TargetPassConfig.cpp:14-14]()`

## SelectionDAG Framework

SelectionDAG represents computation as a directed acyclic graph (DAG) of operations. This representation allows the compiler to perform optimizations that are difficult at the IR level, such as combining multiple operations into a single complex machine instruction. For full details on the inner workings of SelectionDAG, DAG construction, and LegalizeDAG, see [SelectionDAG and Target Lowering Framework](#4.1).

### Key Classes and Data Structures

The `SelectionDAG` class manages the lifecycle of nodes and provides common subexpression elimination (CSE) via a `FoldingSet` and `SDNodeKey`.

| Class | File Path | Role |
|-------|-----------|------|
| `SelectionDAG` | `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp]()` | Main container for the DAG and node factory. |
| `SDNode` | `[llvm/include/llvm/CodeGen/SelectionDAGNodes.h]()` | A node in the DAG representing an operation or value. |
| `SDValue` | `[llvm/include/llvm/CodeGen/SelectionDAGNodes.h]()` | A wrapper around `SDNode*` and a result index, representing an edge. |
| `SelectionDAGBuilder` | `[llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp:1-12]()` | Translates LLVM IR into the initial DAG. |
| `TargetLowering` | `[llvm/include/llvm/CodeGen/TargetLowering.h]()` | Interface for target-specific lowering and legalization rules. |

Sources: `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp](), [llvm/include/llvm/CodeGen/SelectionDAGNodes.h](), [llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp:1-12](), [llvm/include/llvm/CodeGen/TargetLowering.h]()`

### SelectionDAGBuilder: IR to DAG Translation

The `SelectionDAGBuilder` translates LLVM IR instructions into `ISD` opcodes (e.g., `ISD::ADD`, `ISD::LOAD`). For operations not natively supported by the target, it may emit runtime library calls using `TargetLowering::makeLibCall`. It handles complex logic such as tail call positioning and parameter mapping to callee-saved registers.

Sources: `[llvm/lib/Target/AMDGPU/AMDGPULibCalls.cpp:1-12]()`

### DAG Combining and Legalization

The `DAGCombiner` performs peephole optimizations at multiple stages of the pipeline, including before and after legalization. Legalization ensures that the DAG only contains types and operations that the target hardware can execute.

- **Type Legalization**: Handled by `DAGTypeLegalizer`, which promotes or expands integer types and splits or scalarizes vector types.
- **Operation Legalization**: Controlled by `TargetLowering::LegalizeAction` (Legal, Promote, Expand, LibCall, Custom). Integer promotion converts illegal types to larger registers, while vector legalization unrolls or custom-lowers unsupported vector ops.

For more detail, see [SelectionDAG and Target Lowering Framework](#4.1).

Sources: `[llvm/lib/CodeGen/SelectionDAG/LegalizeVectorTypes.cpp]()`

## Instruction Selection and TableGen

The final step of the SelectionDAG path is instruction selection, where legalized `ISD` nodes are replaced with target-specific `MachineInstr` nodes.

### TableGen Matcher Infrastructure and Code Mapping

The instruction selector is largely generated from TableGen descriptions (`.td` files). These files define patterns that map DAG subtrees to machine instructions. Runtime libcalls and target predicates are also described via TableGen files like `RuntimeLibcalls.td`.

```mermaid
graph TD
    subgraph "TableGen Input"
        PAT["PatternISDADD<br/>[TargetSelectionDAG.td]"]
        INST["TargetInstructionX86ADD32rr<br/>[X86InstrInfo.td]"]
    end
    
    subgraph "TableGen Backend"
        GEN["DAGISelMatcherGen<br/>[DAGISelMatcherGen.cpp]"]
        EMIT["MatcherTableEmitter<br/>[DAGISelMatcherEmitter.cpp]"]
    end
    
    subgraph "Runtime Selection"
        TABLE["MatcherBytecodeTable<br/>(X86GenDAGISel.inc)"]
        ISEL["SelectionDAGISel::SelectCode<br/>[SelectionDAGISel.cpp]"]
    end
    
    PAT --> GEN
    INST --> GEN
    GEN --> EMIT
    EMIT --> TABLE
    TABLE --> ISEL
```

Sources: `[llvm/utils/TableGen/RegisterInfoEmitter.cpp:70-123](), [llvm/lib/CodeGen/SelectionDAG/SelectionDAGISel.cpp:1-12]()`

### Pattern Matching with SDPatternMatch

For C++-based lowering and combines, the `SDPatternMatch` namespace provides a declarative API for matching DAG structures. This allows for concise matching of constants, splat vectors, and complex nested nodes.

Sources: `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp]()`

## GlobalISel Alternative Path

GlobalISel is designed to be faster and more modular than SelectionDAG. It works on the entire function at once and avoids the complex DAG representation in favor of Generic Machine IR (GMIR).

- **IRTranslator**: Converts LLVM IR to GMIR `[llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp:1-12]()`.
- **Legalizer**: Transforms GMIR to use only target-supported types and operations `[llvm/lib/CodeGen/GlobalISel/Legalizer.h]()`.
- **RegBankSelect**: Assigns virtual registers to register banks `[llvm/lib/CodeGen/GlobalISel/RegBankSelect.h]()`.
- **InstructionSelect**: Replaces generic opcodes with target instructions `[llvm/lib/CodeGen/GlobalISel/InstructionSelect.h]()`.

For more detail on GlobalISel passes, combine rules, and legalizer info, see [GlobalISel and Machine-Level Passes](#4.2).

Sources: `[llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp:1-12](), [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:22-25]()`

## Register Allocation, Rematerialization, and the AsmPrinter

Once instruction selection produces machine instructions (`MachineInstr`) referencing virtual registers, the register allocator (`RegAllocRegistry`, `LiveIntervals`) maps virtual registers to physical registers. The `RegAllocFast` class `[llvm/lib/CodeGen/RegAllocFast.cpp:1-24]()` is an example of a fast register allocator. When register pressure is high, the rematerialization pass recomputes values instead of spilling them to stack slots.

The `AsmPrinter` class `[llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:1-12]()` is the final stage of the code generation pipeline. It translates `MachineInstr` objects into assembly language or object code via the `MCStreamer` interface `[llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:87-87]()`. It handles target-specific assembly syntax and emits debug information and other metadata. For example, `RISCVAsmPrinter` `[llvm/lib/Target/RISCV/RISCVAsmPrinter.cpp:59-59]()` is the RISC-V specific implementation.

Sources: `[llvm/lib/CodeGen/RegAllocFast.cpp:1-24](), [llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:1-12](), [llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:87-87](), [llvm/lib/Target/RISCV/RISCVAsmPrinter.cpp:59-59]()`

## Target Customization: TargetLowering

The `TargetLowering` class is the central point for a backend to describe its capabilities to the instruction selectors.

- **Operation Actions**: Targets specify how to handle opcodes (e.g., `ISD::SHL`, `ISD::MUL`) for specific `EVT` types.
- **Libcall Mapping**: Defines which runtime library functions correspond to illegal operations using `RuntimeLibcalls.td` definitions.
- **Cost Modeling**: Provides thresholds for operations like `memset` or `memcpy` expansion via the `MemOp` structure.

Sources: `[llvm/include/llvm/CodeGen/TargetLowering.h]()`

---

### Related Pages
- [SelectionDAG and Target Lowering Framework](#4.1) — Detailed look at DAG nodes, combining, and legalization.
- [GlobalISel and Machine-Level Passes](#4.2) — Detailed look at the GlobalISel pipeline and post-RA passes.
- [Target Backends](#5) — Target-specific implementations of the `TargetLowering` and `AsmPrinter` interfaces.

---

