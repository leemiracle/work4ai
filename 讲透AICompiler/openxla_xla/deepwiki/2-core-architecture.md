<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/xla · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/client/BUILD](xla/client/BUILD)
- [xla/client/compile_only_client.cc](xla/client/compile_only_client.cc)
- [xla/client/compile_only_client.h](xla/client/compile_only_client.h)
- [xla/client/executable_build_options_test.cc](xla/client/executable_build_options_test.cc)
- [xla/client/local_client.h](xla/client/local_client.h)
- [xla/hlo/ir/BUILD](xla/hlo/ir/BUILD)
- [xla/hlo/ir/dfs_hlo_visitor_test.cc](xla/hlo/ir/dfs_hlo_visitor_test.cc)
- [xla/hlo/ir/dfs_hlo_visitor_with_default.h](xla/hlo/ir/dfs_hlo_visitor_with_default.h)
- [xla/hlo/ir/hlo_computation.cc](xla/hlo/ir/hlo_computation.cc)
- [xla/hlo/ir/hlo_computation.h](xla/hlo/ir/hlo_computation.h)
- [xla/hlo/ir/hlo_instruction.cc](xla/hlo/ir/hlo_instruction.cc)
- [xla/hlo/ir/hlo_instruction.h](xla/hlo/ir/hlo_instruction.h)
- [xla/hlo/ir/hlo_instruction_test.cc](xla/hlo/ir/hlo_instruction_test.cc)
- [xla/hlo/ir/hlo_instructions.cc](xla/hlo/ir/hlo_instructions.cc)
- [xla/hlo/ir/hlo_instructions.h](xla/hlo/ir/hlo_instructions.h)
- [xla/hlo/ir/hlo_module.cc](xla/hlo/ir/hlo_module.cc)
- [xla/hlo/ir/hlo_module.h](xla/hlo/ir/hlo_module.h)
- [xla/hlo/ir/hlo_module_metadata.h](xla/hlo/ir/hlo_module_metadata.h)
- [xla/hlo/ir/hlo_module_test.cc](xla/hlo/ir/hlo_module_test.cc)
- [xla/hlo/ir/hlo_schedule.cc](xla/hlo/ir/hlo_schedule.cc)
- [xla/hlo/ir/hlo_schedule.h](xla/hlo/ir/hlo_schedule.h)
- [xla/hlo/ir/stack_frames.cc](xla/hlo/ir/stack_frames.cc)
- [xla/hlo/ir/stack_frames.h](xla/hlo/ir/stack_frames.h)
- [xla/hlo/ir/stack_frames_test.cc](xla/hlo/ir/stack_frames_test.cc)
- [xla/hlo/parser/hlo_parser.cc](xla/hlo/parser/hlo_parser.cc)
- [xla/hlo/parser/hlo_parser_test.cc](xla/hlo/parser/hlo_parser_test.cc)
- [xla/hlo/transforms/simplifiers/BUILD](xla/hlo/transforms/simplifiers/BUILD)
- [xla/hlo/transforms/simplifiers/algebraic_simplifier.cc](xla/hlo/transforms/simplifiers/algebraic_simplifier.cc)
- [xla/hlo/transforms/simplifiers/algebraic_simplifier.h](xla/hlo/transforms/simplifiers/algebraic_simplifier.h)
- [xla/hlo/transforms/simplifiers/algebraic_simplifier_test.cc](xla/hlo/transforms/simplifiers/algebraic_simplifier_test.cc)
- [xla/hlo/transforms/simplifiers/conv_operand_swapper.cc](xla/hlo/transforms/simplifiers/conv_operand_swapper.cc)
- [xla/hlo/transforms/simplifiers/conv_operand_swapper.h](xla/hlo/transforms/simplifiers/conv_operand_swapper.h)
- [xla/hlo/transforms/simplifiers/conv_operand_swapper_test.cc](xla/hlo/transforms/simplifiers/conv_operand_swapper_test.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.cc](xla/hlo/transforms/simplifiers/flatten_call_graph.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.h](xla/hlo/transforms/simplifiers/flatten_call_graph.h)
- [xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc](xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc)
- [xla/hlo/transforms/simplifiers/hlo_constant_folding.cc](xla/hlo/transforms/simplifiers/hlo_constant_folding.cc)
- [xla/hlo/transforms/simplifiers/hlo_constant_folding_test.cc](xla/hlo/transforms/simplifiers/hlo_constant_folding_test.cc)
- [xla/hlo/transforms/simplifiers/hlo_memory_scheduler.cc](xla/hlo/transforms/simplifiers/hlo_memory_scheduler.cc)
- [xla/hlo/transforms/simplifiers/hlo_memory_scheduler.h](xla/hlo/transforms/simplifiers/hlo_memory_scheduler.h)
- [xla/service/compile_only_service.cc](xla/service/compile_only_service.cc)
- [xla/service/compile_only_service.h](xla/service/compile_only_service.h)
- [xla/service/compiler.cc](xla/service/compiler.cc)
- [xla/service/compiler.h](xla/service/compiler.h)
- [xla/service/compiler_test.cc](xla/service/compiler_test.cc)
- [xla/service/hlo.proto](xla/service/hlo.proto)
- [xla/service/hlo_cse.cc](xla/service/hlo_cse.cc)
- [xla/service/hlo_cse_constant_key.h](xla/service/hlo_cse_constant_key.h)
- [xla/service/hlo_cse_constant_key_test.cc](xla/service/hlo_cse_constant_key_test.cc)
- [xla/service/hlo_cse_test.cc](xla/service/hlo_cse_test.cc)
- [xla/service/hlo_instruction_test.cc](xla/service/hlo_instruction_test.cc)
- [xla/service/hlo_module_test.cc](xla/service/hlo_module_test.cc)
- [xla/service/hlo_verifier.cc](xla/service/hlo_verifier.cc)
- [xla/service/hlo_verifier.h](xla/service/hlo_verifier.h)
- [xla/service/hlo_verifier_test.cc](xla/service/hlo_verifier_test.cc)
- [xla/service/platform_util.cc](xla/service/platform_util.cc)
- [xla/service/platform_util.h](xla/service/platform_util.h)
- [xla/service/platform_util_test.cc](xla/service/platform_util_test.cc)
- [xla/side_effect_util.cc](xla/side_effect_util.cc)
- [xla/side_effect_util.h](xla/side_effect_util.h)
- [xla/tests/get_default_platform_test.cc](xla/tests/get_default_platform_test.cc)

</details>



## Purpose and Scope

This page provides a high-level overview of XLA's foundational data structures and compilation abstractions. These components form the basis upon which all XLA compilation and execution is built, spanning from the HLO intermediate representation to the MLIR-based transformation pipeline.

**Key Architectural Pillars:**
- **HLO IR**: High-Level Optimizer intermediate representation for hardware-independent optimizations.
- **MLIR Integration**: Modern infrastructure for dialect-based transformations (StableHLO, MHLO).
- **Compilation Pipeline**: The end-to-end flow from high-level graph to optimized executable.
- **Analysis Framework**: Tools for dataflow, indexing, and tiling analysis.

**For detailed information about specific components, see the following child pages:**
- [HLO IR and Shape System](#2.1) — Deep dive into `HloModule`, `HloComputation`, and `HloInstruction`.
- [MLIR Integration and Transformations](#2.2) — Infrastructure for StableHLO, MHLO, and bufferization.
- [Compilation Pipeline Overview](#2.3) — The complete flow from input HLO to executable output.
- [HLO Analysis and Indexing](#2.4) — Dataflow and symbolic indexing analysis.

---

## HLO Intermediate Representation

The High-Level Optimizer (HLO) IR is the primary representation used by XLA for hardware-independent optimizations. It is organized into a hierarchy of modules, computations, and instructions.

### HLO Hierarchy

```mermaid
graph TD
    subgraph "HLO Module [HloModule]"
        Entry["Entry Computation [HloComputation]"]
        Embedded["Embedded Computations [HloComputation]"]
    end
    
    subgraph "HloComputation Structure"
        Root["Root Instruction [HloInstruction]"]
        Instrs["Instruction List [std::vector&lt;HloInstruction*&gt;]"]
    end
    
    Entry --> Root
    Root --> Instrs
    Embedded --> Instrs
    
    subgraph "HloInstruction Components"
        Opcode["Opcode [HloOpcode]"]
        Shape["Shape [Shape]"]
        Operands["Operands [std::vector&lt;HloInstruction*&gt;]"]
        CalledComps["Called Computations [std::vector&lt;HloComputation*&gt;]"]
    end
    
    Instrs --> Opcode
    Instrs --> Shape
    Instrs --> Operands
    Instrs --> CalledComps
```

**Core Classes:**
- `HloModule`: Represents a complete program. It contains exactly one entry computation [xla/hlo/ir/hlo_module.h:94-111]().
- `HloComputation`: A collection of HLO instructions forming a functional unit. Computations can be nested (e.g., for fusions or conditionals) [xla/hlo/ir/hlo_computation.h:60-100]().
- `HloInstruction`: The atomic unit of execution, characterized by an `HloOpcode`, a `Shape`, and a set of operands [xla/hlo/ir/hlo_instruction.h:104-220]().

**Sources:** [xla/hlo/ir/hlo_module.h:94-111](), [xla/hlo/ir/hlo_computation.h:60-100](), [xla/hlo/ir/hlo_instruction.h:104-220]()

---

## MLIR Integration

XLA increasingly leverages MLIR (Multi-Level Intermediate Representation) for advanced transformations and interoperability. This integration provides a bridge between high-level frameworks and the low-level HLO representation.

### MLIR Dialect Ecosystem

| Dialect | Role | Purpose |
| :--- | :--- | :--- |
| **StableHLO** | Serialization/Compatibility | High-level operations with backward compatibility guarantees. |
| **MHLO** | Internal Optimization | Meta-HLO dialect used for early-stage transformations and fusion. |
| **XTile** | Tiling/Codegen | Specialized dialect for tiling analysis and Triton-based code generation. |
| **Shardy** | Sharding/SPMD | Advanced sharding propagation and partitioning infrastructure. |

For details, see [MLIR Integration and Transformations](#2.2).

---

## Compilation Pipeline Flow

The compilation process transforms a high-level `HloModule` into a target-specific `Executable`. This pipeline is divided into three primary phases.

### End-to-End Compilation Flow

```mermaid
graph LR
    subgraph "Frontend"
        Input["HLO / StableHLO"]
        HloOpt["HLO Optimizers<br/>(AlgebraicSimplifier)"]
    end
    
    subgraph "Middle-end"
        BufferAsm["Buffer Assignment"]
        Sharding["SPMD Partitioning"]
        Analysis["HLO Analysis"]
    end
    
    subgraph "Backend"
        GpuComp["GPU Compiler / Thunks"]
        CpuComp["CPU Compiler / LLVM"]
        Output["Executable"]
    end
    
    Input --> HloOpt
    HloOpt --> Sharding
    Sharding --> BufferAsm
    BufferAsm --> Analysis
    Analysis --> GpuComp
    Analysis --> CpuComp
    GpuComp --> Output
    CpuComp --> Output
```

**Key Pipeline Stages:**
1.  **HLO Optimization**: Passes like `AlgebraicSimplifier` [xla/hlo/transforms/simplifiers/algebraic_simplifier.cc:16-80]() and `HloConstantFolding` perform hardware-independent graph rewrites.
2.  **SPMD Partitioning**: The `SpmdPartitioner` transforms a single-device program into a multi-device distributed program based on sharding specifications.
3.  **Buffer Assignment**: Determines memory allocation and reuse strategies for the program buffers.
4.  **Backend Codegen**: Target-specific compilers (e.g., `GpuCompiler`, `CpuCompiler`) lower the optimized HLO to machine code or runtime commands (Thunks).

**Sources:** [xla/hlo/transforms/simplifiers/algebraic_simplifier.cc:16-80](), [xla/service/compiler.h:50-100](), [xla/hlo/ir/hlo_module.cc:152-190]()

---

## HLO Analysis and Verification

To ensure correctness and performance, XLA includes a robust analysis and verification infrastructure.

### The HloVerifier

The `HloVerifier` is a critical pass that runs between transformations to ensure the HLO graph remains valid. It checks:
- **Shape Consistency**: Operands and outputs must match opcode requirements [xla/service/hlo_verifier.cc:144-200]().
- **Instruction Invariants**: Ensures instructions are correctly parented and arity is respected [xla/service/hlo_verifier.cc:118-141]().
- **Layout Validity**: Validates that memory layouts are consistent with dimension sizes.

### Indexing and Tiling Analysis
XLA uses symbolic indexing maps to understand how input indices map to output indices. This is essential for:
- **Fusion Decisions**: Determining if multiple ops can be merged into a single kernel.
- **Tiling**: Breaking large tensors into smaller blocks that fit in hardware caches.

For details, see [HLO Analysis and Indexing](#2.4).

**Sources:** [xla/service/hlo_verifier.cc:118-200](), [xla/hlo/parser/hlo_parser.cc:123-216]()

---

## Summary of Core Data Structures

| Class | Description | Source |
| :--- | :--- | :--- |
| `HloModule` | Top-level container for an XLA program. | [xla/hlo/ir/hlo_module.h:94]() |
| `HloComputation` | A collection of instructions; the entry point is `main`. | [xla/hlo/ir/hlo_computation.h:60]() |
| `HloInstruction` | An individual operation (e.g., `Add`, `Dot`, `Convolution`). | [xla/hlo/ir/hlo_instruction.h:104]() |
| `Shape` | Metadata describing tensor rank, dimensions, and element type. | [xla/shape.h]() |
| `Literal` | Concrete data values used for constants and inputs/outputs. | [xla/literal.h]() |

**Sources:** [xla/hlo/ir/hlo_module.h:94](), [xla/hlo/ir/hlo_computation.h:60](), [xla/hlo/ir/hlo_instruction.h:104]()

---

