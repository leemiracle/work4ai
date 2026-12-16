<!-- source: DeepWiki mcp.deepwiki.com · repo uxmal/reko · page 4 Static Analysis System · fetched 2026-11-16 -->

# Static Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Output/TypeFormatter.cs](src/Core/Output/TypeFormatter.cs)
- [src/Core/Output/TypeReferenceFormatter.cs](src/Core/Output/TypeReferenceFormatter.cs)
- [src/Core/Serialization/DataTypeSerializer.cs](src/Core/Serialization/DataTypeSerializer.cs)
- [src/Core/Storage.cs](src/Core/Storage.cs)
- [src/Core/Types/ArrayType.cs](src/Core/Types/ArrayType.cs)
- [src/Core/Types/ClassType.cs](src/Core/Types/ClassType.cs)
- [src/Core/Types/CompositeType.cs](src/Core/Types/CompositeType.cs)
- [src/Core/Types/DataType.cs](src/Core/Types/DataType.cs)
- [src/Core/Types/DataTypeComparer.cs](src/Core/Types/DataTypeComparer.cs)
- [src/Core/Types/DataTypeTransformer.cs](src/Core/Types/DataTypeTransformer.cs)
- [src/Core/Types/Domain.cs](src/Core/Types/Domain.cs)
- [src/Core/Types/MemberPointer.cs](src/Core/Types/MemberPointer.cs)
- [src/Core/Types/PrimitiveType.cs](src/Core/Types/PrimitiveType.cs)
- [src/Core/Types/ReferenceTo.cs](src/Core/Types/ReferenceTo.cs)
- [src/Core/Types/StructureField.cs](src/Core/Types/StructureField.cs)
- [src/Core/Types/StructureType.cs](src/Core/Types/StructureType.cs)
- [src/Core/Types/TypeFactory.cs](src/Core/Types/TypeFactory.cs)
- [src/Core/Types/TypeGraphWriter.cs](src/Core/Types/TypeGraphWriter.cs)
- [src/Core/Types/TypeStore.cs](src/Core/Types/TypeStore.cs)
- [src/Core/Types/TypeVariable.cs](src/Core/Types/TypeVariable.cs)
- [src/Core/Types/Unifier.cs](src/Core/Types/Unifier.cs)
- [src/Core/Types/UnionType.cs](src/Core/Types/UnionType.cs)
- [src/Core/Types/UnknownType.cs](src/Core/Types/UnknownType.cs)
- [src/Decompiler/Analysis/CallApplicationBuilder.cs](src/Decompiler/Analysis/CallApplicationBuilder.cs)
- [src/Decompiler/Analysis/CallRewriter.cs](src/Decompiler/Analysis/CallRewriter.cs)
- [src/Decompiler/Analysis/ConditionCodeEliminator.cs](src/Decompiler/Analysis/ConditionCodeEliminator.cs)
- [src/Decompiler/Analysis/DataFlow.cs](src/Decompiler/Analysis/DataFlow.cs)
- [src/Decompiler/Analysis/DataFlowAnalysis.cs](src/Decompiler/Analysis/DataFlowAnalysis.cs)
- [src/Decompiler/Analysis/EscapedFrameIntervalsFinder.cs](src/Decompiler/Analysis/EscapedFrameIntervalsFinder.cs)
- [src/Decompiler/Analysis/LongAddRewriter.cs](src/Decompiler/Analysis/LongAddRewriter.cs)
- [src/Decompiler/Analysis/ProcedureFlow.cs](src/Decompiler/Analysis/ProcedureFlow.cs)
- [src/Decompiler/Analysis/ProjectionPropagator.cs](src/Decompiler/Analysis/ProjectionPropagator.cs)
- [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs](src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs)
- [src/Decompiler/Analysis/SsaTransform.cs](src/Decompiler/Analysis/SsaTransform.cs)
- [src/Decompiler/Analysis/TrashedRegisterFinder.cs](src/Decompiler/Analysis/TrashedRegisterFinder.cs)
- [src/Decompiler/Analysis/UnusedOutValuesRemover.cs](src/Decompiler/Analysis/UnusedOutValuesRemover.cs)
- [src/Decompiler/Analysis/UsedRegisterFinder.cs](src/Decompiler/Analysis/UsedRegisterFinder.cs)
- [src/Decompiler/Analysis/ValuePropagator.cs](src/Decompiler/Analysis/ValuePropagator.cs)
- [src/Decompiler/Evaluation/ExpressionSimplifier.cs](src/Decompiler/Evaluation/ExpressionSimplifier.cs)
- [src/Decompiler/Typing/ComplexExpressionBuilder.cs](src/Decompiler/Typing/ComplexExpressionBuilder.cs)
- [src/Decompiler/Typing/ComplexTypeNamer.cs](src/Decompiler/Typing/ComplexTypeNamer.cs)
- [src/Decompiler/Typing/DataTypeBuilder.cs](src/Decompiler/Typing/DataTypeBuilder.cs)
- [src/Decompiler/Typing/EquivalenceClassBuilder.cs](src/Decompiler/Typing/EquivalenceClassBuilder.cs)
- [src/Decompiler/Typing/PtrPrimitiveReplacer.cs](src/Decompiler/Typing/PtrPrimitiveReplacer.cs)
- [src/Decompiler/Typing/TraitCollector.cs](src/Decompiler/Typing/TraitCollector.cs)
- [src/Decompiler/Typing/TypeAnalyzer.cs](src/Decompiler/Typing/TypeAnalyzer.cs)
- [src/Decompiler/Typing/TypeCollector.cs](src/Decompiler/Typing/TypeCollector.cs)
- [src/Decompiler/Typing/TypeTransformer.cs](src/Decompiler/Typing/TypeTransformer.cs)
- [src/Decompiler/Typing/TypedConstantRewriter.cs](src/Decompiler/Typing/TypedConstantRewriter.cs)
- [src/Decompiler/Typing/TypedExpressionRewriter.cs](src/Decompiler/Typing/TypedExpressionRewriter.cs)
- [src/UnitTests/Core/StorageTests.cs](src/UnitTests/Core/StorageTests.cs)
- [src/UnitTests/Decompiler/Analysis/ConditionCodeEliminatorTests.cs](src/UnitTests/Decompiler/Analysis/ConditionCodeEliminatorTests.cs)
- [src/UnitTests/Decompiler/Analysis/LongAddRewriterTests.cs](src/UnitTests/Decompiler/Analysis/LongAddRewriterTests.cs)

</details>



The Static Analysis System in Reko is responsible for transforming the low-level decompiled machine code into higher-level representations that are easier to understand and reason about. This system operates on the intermediate representation (IR) of a program after initial disassembly and works through several phases to progressively improve the representation by eliminating machine-specific details, identifying data types, simplifying expressions, and restructuring control flow.

For information about architecture-specific support, see [Architecture Support](#3). For details on the overall decompilation pipeline, see [Decompilation Pipeline](#2).

## System Overview

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Control Flow and SSA"]
        IR["Initial IR"] --> SSA["SsaTransform"]
        SSA --> IDRS["IntraBlockDeadRegisters"]
        IDRS --> ABC["AdjacentBranchCollector"]
    end
    
    subgraph Phase2["Phase 2: Expression Analysis"]
        ABC --> VP["ValuePropagator"]
        VP --> CCE["ConditionCodeEliminator"]
        CCE --> LAR["LongAddRewriter"]
        LAR --> URF["UsedRegisterFinder"]
    end
    
    subgraph Phase3["Phase 3: Type Analysis and Structure"]
        URF --> CR["CallRewriter"]
        CR --> TA["TypeAnalyzer"]
        TA --> ECB["EquivalenceClassBuilder"]
        ECB --> TC["TypeCollector"]
        TC --> TER["TypedExpressionRewriter"]
        TER --> CEB["ComplexExpressionBuilder"]
    end
    
    CEB --> Final["Structured Code"]
```

Sources: [src/Decompiler/Analysis/DataFlowAnalysis.cs:117-123](), [src/Decompiler/Analysis/DataFlowAnalysis.cs:129-177](), [src/Decompiler/Typing/TypeAnalyzer.cs:71-85]()

## Static Single Assignment (SSA) Transformation

SSA form is a program representation where each variable is assigned exactly once, making data dependencies explicit. Reko implements an algorithm for SSA transformation that doesn't require calculation of the dominator graph, based on the paper "Simple and Efficient Construction of Static Single Assignment Form" by Braun et al. [src/Decompiler/Analysis/SsaTransform.cs:41-53]().

For details, see [SSA Transformation](#4.1).

### SSA Transformation Process

```mermaid
flowchart TD
    subgraph SSATransform["SsaTransform.Transform"]
        Input["Procedure IR"] --> RPO["DfsIterator: ReversePostOrder"]
        RPO --> Visit["Visit Block Statements"]
        Visit --> Accept["Instruction.Accept(SsaTransform)"]
        Accept --> PHI["ProcessIncompletePhis"]
        PHI --> Red["RemoveRedundantPhis"]
        Red --> Dead["RemoveDeadSsaIdentifiers"]
    end
```

The transformation visits blocks in Reverse Post Order to ensure predecessors are processed before their successors where possible [src/Decompiler/Analysis/SsaTransform.cs:144-148](). It uses an `IdentifierTransformer` to handle different `Storage` types during the renaming process [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:43-92]().

Sources: [src/Decompiler/Analysis/SsaTransform.cs:135-170](), [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:124-158]()

### Storage System in SSA

The SSA transformation works with various types of storage locations, represented by the `Storage` class hierarchy. These encapsulate architecture-dependent locations for `Identifier`s [src/Core/Storage.cs:31-37]().

| Storage Type | Description |
| :--- | :--- |
| `RegisterStorage` | Machine registers (e.g., `eax`, `r0`) |
| `FlagGroupStorage` | Processor flags (e.g., carry, zero) |
| `FpuStackStorage` | Floating-point stack registers |
| `MemoryStorage` | Global or local memory locations |
| `StackStorage` | Stack-relative locations |
| `SequenceStorage` | A sequence of related storage locations |

Sources: [src/Core/Storage.cs:37-80](), [src/Decompiler/Analysis/ConditionCodeEliminator.cs:148-151]()

## Data Flow Analysis

The `DataFlowAnalysis` component discovers register linkage between procedures [src/Decompiler/Analysis/DataFlowAnalysis.cs:39-46](). It identifies which registers are used as inputs (`LiveIn`) and which are modified and used by callers (`LiveOut`).

### Data Flow Analysis Pipeline

The `AnalyzeProgram` method drives the high-level analysis [src/Decompiler/Analysis/DataFlowAnalysis.cs:117-123]():
1. **Untangle Procedures**: Summarizes net effects on registers and removes trashed registers [src/Decompiler/Analysis/DataFlowAnalysis.cs:129-177]().
2. **SSA Rewrite**: Invokes `RewriteProceduresToSsa` to perform the transformation across the call graph [src/Decompiler/Analysis/DataFlowAnalysis.cs:179-187]().
3. **Unused Out Values**: `UnusedOutValuesRemover` deletes values that are not live-out at call sites [src/Decompiler/Analysis/DataFlowAnalysis.cs:155-161]().
4. **Call Rewriting**: `CallRewriter` converts low-level calls into high-level applications [src/Decompiler/Analysis/CallRewriter.cs:35-44]().

Sources: [src/Decompiler/Analysis/DataFlowAnalysis.cs:117-177](), [src/Decompiler/Analysis/CallRewriter.cs:85-109]()

## Expression Analysis and Simplification

Reko employs several specialized analyzers to simplify the IR after SSA transformation.

### Value Propagation
The `ValuePropagator` iteratively replaces occurrences of expressions with simpler ones, performing constant folding and propagation [src/Decompiler/Analysis/ValuePropagator.cs:37-46](). It uses an `ExpressionSimplifier` to evaluate expressions within an `SsaEvaluationContext` [src/Decompiler/Analysis/ValuePropagator.cs:105-106]().

### Condition Code Elimination
The `ConditionCodeEliminator` removes definitions and uses of processor flags [src/Decompiler/Analysis/ConditionCodeEliminator.cs:39-41](). It traces the closure of statements using a flag group (like `sidGrf`) and transforms them into high-level Boolean expressions [src/Decompiler/Analysis/ConditionCodeEliminator.cs:151-179]().

### Trashed Register Finder
The `TrashedRegisterFinder` computes which registers are trashed by procedures in a Strongly Connected Component (SCC) [src/Decompiler/Analysis/TrashedRegisterFinder.cs:41-44](). It handles recursive functions by assuming stack pointer stability across branches [src/Decompiler/Analysis/TrashedRegisterFinder.cs:103-113]().

Sources: [src/Decompiler/Analysis/ValuePropagator.cs:112-143](), [src/Decompiler/Analysis/ConditionCodeEliminator.cs:151-180](), [src/Decompiler/Analysis/TrashedRegisterFinder.cs:114-164]()

## Type System

Reko's type system performs type inference and reconstruction. It maps low-level bit-widths to high-level types like pointers, structures, and arrays.

For details, see [Type System](#4.2).

### Type Reconstruction Workflow

```mermaid
flowchart LR
    subgraph TypeReconstruction["Type Reconstruction"]
        ECB["EquivalenceClassBuilder"] --> TC["TypeCollector"]
        TC --> TER["TypedExpressionRewriter"]
        TER --> TCR["TypedConstantRewriter"]
    end
```

The `TypedExpressionRewriter` uses information in a `TypeStore` to update the data types of identifiers and rewrite expressions accordingly [src/Decompiler/Typing/TypedExpressionRewriter.cs:34-41](). Constants are refined by the `TypedConstantRewriter`, which can convert machine words into field accesses or pointer offsets [src/Decompiler/Typing/TypedConstantRewriter.cs:32-35]().

Sources: [src/Decompiler/Typing/TypedExpressionRewriter.cs:80-108](), [src/Decompiler/Typing/TypedConstantRewriter.cs:85-108]()

### Primitive Types
The `PrimitiveType` class represents machine data types with no internal structure (integers, booleans, floats) [src/Core/Types/PrimitiveType.cs:29-37](). These are implemented as flyweights to save memory [src/Core/Types/PrimitiveType.cs:36-37]().

Sources: [src/Core/Types/PrimitiveType.cs:38-54](), [src/Core/Types/PrimitiveType.cs:146-173]()

---

