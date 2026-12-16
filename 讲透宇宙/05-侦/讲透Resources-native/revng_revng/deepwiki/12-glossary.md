<!-- source: DeepWiki mcp.deepwiki.com · repo revng/revng · page 12 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/CMakeLists.txt](include/CMakeLists.txt)
- [include/revng/Clift/Clift.td](include/revng/Clift/Clift.td)
- [include/revng/CliftPipes/Clifter.h](include/revng/CliftPipes/Clifter.h)
- [include/revng/CliftPipes/ImportDescriptiveInfo.h](include/revng/CliftPipes/ImportDescriptiveInfo.h)
- [include/revng/CliftPipes/ImportTypes.h](include/revng/CliftPipes/ImportTypes.h)
- [include/revng/CliftTransforms/ExpressionHelpers.td](include/revng/CliftTransforms/ExpressionHelpers.td)
- [include/revng/CliftTransforms/Expressions.td](include/revng/CliftTransforms/Expressions.td)
- [include/revng/DataLayoutAnalysis/DLATypeSystem.h](include/revng/DataLayoutAnalysis/DLATypeSystem.h)
- [include/revng/Model/Binary.h](include/revng/Model/Binary.h)
- [include/revng/Model/Helpers.h](include/revng/Model/Helpers.h)
- [include/revng/Model/PrimitiveType.h](include/revng/Model/PrimitiveType.h)
- [include/revng/Model/Type.h](include/revng/Model/Type.h)
- [include/revng/Pipebox/MLIRPipe.h](include/revng/Pipebox/MLIRPipe.h)
- [include/revng/Pipebox/MergeLLVMModules.h](include/revng/Pipebox/MergeLLVMModules.h)
- [include/revng/PromoteStackPointer/SegregateStackAccesses.h](include/revng/PromoteStackPointer/SegregateStackAccesses.h)
- [include/revng/Support/BasicBlockID.h](include/revng/Support/BasicBlockID.h)
- [include/revng/Support/Callgrind.h](include/revng/Support/Callgrind.h)
- [include/revng/Support/ClassSentinel.h](include/revng/Support/ClassSentinel.h)
- [include/revng/Support/Debug.h](include/revng/Support/Debug.h)
- [include/revng/Support/ExplicitSpecializations.h](include/revng/Support/ExplicitSpecializations.h)
- [include/revng/Support/MetaAddress.h](include/revng/Support/MetaAddress.h)
- [lib/Canonicalize/CMakeLists.txt](lib/Canonicalize/CMakeLists.txt)
- [lib/Clift/Clift.cpp](lib/Clift/Clift.cpp)
- [lib/CliftEmitC/CBackend.cpp](lib/CliftEmitC/CBackend.cpp)
- [lib/CliftEmitC/CSemantics.cpp](lib/CliftEmitC/CSemantics.cpp)
- [lib/CliftPipes/ImportDescriptiveInfo.cpp](lib/CliftPipes/ImportDescriptiveInfo.cpp)
- [lib/CliftPipes/ImportTypes.cpp](lib/CliftPipes/ImportTypes.cpp)
- [lib/CliftTransforms/Expressions.cpp](lib/CliftTransforms/Expressions.cpp)
- [lib/CliftTransforms/ImmediateRadixDeduction.cpp](lib/CliftTransforms/ImmediateRadixDeduction.cpp)
- [lib/CliftTransforms/Legalization.cpp](lib/CliftTransforms/Legalization.cpp)
- [lib/CliftTransforms/RewriteHelpers.cpp](lib/CliftTransforms/RewriteHelpers.cpp)
- [lib/Clifter/Clifter.cpp](lib/Clifter/Clifter.cpp)
- [lib/DataLayoutAnalysis/CMakeLists.txt](lib/DataLayoutAnalysis/CMakeLists.txt)
- [lib/DataLayoutAnalysis/DLATypeSystem.cpp](lib/DataLayoutAnalysis/DLATypeSystem.cpp)
- [lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp](lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp)
- [lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp](lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp](lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp](lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAComputeUpperMemberAccess.cpp](lib/DataLayoutAnalysis/Middleend/DLAComputeUpperMemberAccess.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAPruneLayoutNodesWithoutLayout.cpp](lib/DataLayoutAnalysis/Middleend/DLAPruneLayoutNodesWithoutLayout.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAStep.cpp](lib/DataLayoutAnalysis/Middleend/DLAStep.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAStep.h](lib/DataLayoutAnalysis/Middleend/DLAStep.h)
- [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp](lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp)
- [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.h](lib/DataLayoutAnalysis/Middleend/RemoveBackedges.h)
- [lib/Model/Binary.cpp](lib/Model/Binary.cpp)
- [lib/Model/CMakeLists.txt](lib/Model/CMakeLists.txt)
- [lib/Model/Type.cpp](lib/Model/Type.cpp)
- [lib/Pipebox/CMakeLists.txt](lib/Pipebox/CMakeLists.txt)
- [lib/Pipebox/MLIRPipe.cpp](lib/Pipebox/MLIRPipe.cpp)
- [lib/Pipebox/MergeLLVMModules.cpp](lib/Pipebox/MergeLLVMModules.cpp)
- [lib/Pipebox/Pipebox.cpp](lib/Pipebox/Pipebox.cpp)
- [lib/Support/BasicBlockID.cpp](lib/Support/BasicBlockID.cpp)
- [lib/Support/Debug.cpp](lib/Support/Debug.cpp)
- [lib/Support/MetaAddress.cpp](lib/Support/MetaAddress.cpp)
- [python/revng/internal/pipeline.yml](python/revng/internal/pipeline.yml)
- [tests/filecheck/clift/backend/immediate.mlir](tests/filecheck/clift/backend/immediate.mlir)
- [tests/unit/CliftType.cpp](tests/unit/CliftType.cpp)
- [tests/unit/DLASteps.cpp](tests/unit/DLASteps.cpp)
- [tests/unit/ModelType.cpp](tests/unit/ModelType.cpp)
- [tests/unit/ModelType.inc](tests/unit/ModelType.inc)

</details>



## Purpose and Scope

This glossary defines codebase-specific terms, architectural concepts, abbreviations, and domain jargon used throughout the `revng` repository. It provides exact code pointers to locate where these concepts are implemented, structured, or processed.

Sources: [include/revng/Model/Binary.h:1-3](), [lib/Pipebox/Pipebox.cpp:1-4]()

---

## 1. Core Data Structures and Modeling

### `model::Binary`
The central C++ class representing the entire imported binary file, including its segments, functions, types, symbols, and architecture metadata. It acts as the root node of the binary model system.
- Defined in: `include/revng/Model/Binary.h:44-46`()

### `MetaAddress`
An encoded address representation that combines an address value with its architectural interpretation (e.g., `Code_x86_64`, `Code_arm_thumb`, `Generic32`), preventing ambiguities when dealing with multi-architecture binaries or special address spaces.
- Defined in: `include/revng/Support/MetaAddress.h:37-74`()

### TupleTree
A metaprogramming and serialization framework used to define hierarchical model structures, automate JSON/YAML schema generation, handle model diffing, and generate TypeScript bindings.
- Configured in: `lib/Model/CMakeLists.txt:30-60`()

Sources: [include/revng/Model/Binary.h:44-46](), [include/revng/Support/MetaAddress.h:37-74](), [lib/Model/CMakeLists.txt:30-60]()

### Diagram: Domain Concepts to Code Entities
The following diagram maps high-level architectural domain concepts to their concrete C++ classes and file locations in the codebase.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        BinaryModel["Binary Model Root"]
        AddressEncoding["Cross-Architecture Address"]
        ModelSerialization["Hierarchical Model / TupleTree"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ModelBinary["model::Binary\ninclude/revng/Model/Binary.h"]
        MetaAddr["MetaAddress\ninclude/revng/Support/MetaAddress.h"]
        TTGen["target_tuple_tree_generator\nlib/Model/CMakeLists.txt"]
    end

    BinaryModel --> ModelBinary
    AddressEncoding --> MetaAddr
    ModelSerialization --> TTGen
```
Sources: [include/revng/Model/Binary.h:44-46](), [include/revng/Support/MetaAddress.h:37-74](), [lib/Model/CMakeLists.txt:30-60]()

---

## 2. Lifting and Intermediate Representations

### LLVM IR Root Module (`llvm-root`)
The initial lifting output containing a single massive LLVM function where all translated machine code blocks reside before control-flow graph recovery and function isolation.
- Pipeline definition: `python/revng/internal/pipeline.yml:137-156`()

### CSVs (CPU State Variables)
Global or local variables representing the guest architecture's CPU registers and condition flags (e.g., general-purpose registers, program counter) within LLVM IR during lifting.

### Clift
`revng`'s custom MLIR dialect designed to represent C-like high-level control structures, expressions, and statements, serving as the bridge between LLVM IR and C source emission.
- Defined in: `include/revng/Clift/Clift.td:20-24`()
- Context initialization: `lib/Clift/Clift.cpp:16-27`()

Sources: [python/revng/internal/pipeline.yml:137-156](), [include/revng/Clift/Clift.td:20-24](), [lib/Clift/Clift.cpp:16-27]()

### Diagram: Transformation Pipeline Concepts to MLIR/IR Classes
The diagram below connects transformation concepts to their respective MLIR dialects, emitters, and pipeline task configurations.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        LiftingOutput["Lifted Machine Code (LLVM IR)"]
        CStyleIR["C-Like MLIR Representation"]
        CodeEmission["C Source Emitter"]
    end

    subgraph CodeSpace["Code Entity Space"]
        LLVMRoot["llvm-root Container\npython/revng/internal/pipeline.yml"]
        CliftDialect["clift::CliftDialect\ninclude/revng/Clift/Clift.td"]
        CEmitterClass["clift::CliftToCEmitter\nlib/CliftEmitC/CBackend.cpp"]
    end

    LiftingOutput --> LLVMRoot
    CStyleIR --> CliftDialect
    CodeEmission --> CEmitterClass
```
Sources: [python/revng/internal/pipeline.yml:137-156](), [include/revng/Clift/Clift.td:20-24](), [lib/CliftEmitC/CBackend.cpp:70-83]()

---

## 3. Analysis and Subsystems

### ABI (Application Binary Interface)
Defines function calling conventions, argument passing registers, stack layout rules, and data models (`CDataModel`) used to translate between raw low-level function signatures and standard C prototypes (`CABIFunctionDefinition`).
- Target ABI resolution: `lib/Model/Binary.cpp:155-174`()

### DLA (Data Layout Analysis)
A type-recovery subsystem that builds a type system graph from LLVM IR memory accesses, collapses strongly connected components (SCCs), arranges access hierarchies, and writes recovered struct/array layouts back into `model::Binary`.
- Node printing & graph dumps: `lib/DataLayoutAnalysis/DLATypeSystem.cpp:35-51`()

### PTML (Program Text Markup Language)
A markup format and token-emission system used to generate syntax-highlighted C code, documentation comments, and clickable code entity references.
- C token emitter usage: `lib/CliftEmitC/CBackend.cpp:14-16`()

### Pipebox / Pypeline
The pipeline orchestration and container management framework that registers pipes, analyses, and container types, exposing them through Python bindings (`_pipebox`) and CLI runners.
- Registered containers and pipes: `lib/Pipebox/Pipebox.cpp:69-90`()

Sources: [lib/Model/Binary.cpp:155-174](), [lib/DataLayoutAnalysis/DLATypeSystem.cpp:35-51](), [lib/CliftEmitC/CBackend.cpp:14-16](), [lib/Pipebox/Pipebox.cpp:69-90]()