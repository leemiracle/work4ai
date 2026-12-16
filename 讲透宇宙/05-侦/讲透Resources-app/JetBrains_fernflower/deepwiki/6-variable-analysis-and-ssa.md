<!-- source: DeepWiki mcp.deepwiki.com · repo JetBrains/fernflower · page 6 Variable Analysis and SSA · fetched 2026-11-16 -->

# Variable Analysis and SSA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/CodeConstants.java](src/org/jetbrains/java/decompiler/code/CodeConstants.java)
- [src/org/jetbrains/java/decompiler/main/AssertProcessor.java](src/org/jetbrains/java/decompiler/main/AssertProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java](src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java](src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java)
- [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java](src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)

</details>



## Purpose and Scope

This document provides a high-level overview of variable analysis, type inference, and Static Single Assignment (SSA) construction in Fernflower. These systems transform low-level bytecode register usage into high-level, typed, and named Java variables.

For detailed implementation specifics, see the following child pages:
- [Variable Processing](#6.1) — Detailed coverage of `VarProcessor`, naming, and LVT integration.
- [SSA Construction](#6.2) — Detailed coverage of `SSAConstructorSparseEx`, `DirectGraph`, and versioning.

## Overview

The variable analysis system is responsible for reconstructing the original variable structure from optimized bytecode. It uses SSA form to disambiguate variable usage, performs iterative type inference to handle Java's type system, and integrates debug information (Local Variable Tables) to recover original names.

## Core Architecture

The variable analysis lifecycle is managed primarily by `VarProcessor`, which coordinates with specialized engines for SSA form and type calculations.

```mermaid
graph TB
    subgraph "Variable Analysis Pipeline"
        VarProcessor["VarProcessor<br/>Main Coordinator"]
        VarVersionsProcessor["VarVersionsProcessor<br/>SSA & Version Management"]
        VarTypeProcessor["VarTypeProcessor<br/>Type Inference"]
    end
    
    subgraph "SSA Construction [SSAConstructorSparseEx]"
        SSAConstructorSparseEx["SSAConstructorSparseEx<br/>SSA Form Builder"]
        FlattenStatementsHelper["FlattenStatementsHelper<br/>Graph Builder"]
        DirectGraph["DirectGraph<br/>Control Flow"]
    end
    
    subgraph "Helper Systems"
        VarDefinitionHelper["VarDefinitionHelper<br/>Definition Analysis"]
        FinallyProcessor["FinallyProcessor<br/>Try-Catch-Finally Vars"]
        VarNamesCollector["VarNamesCollector<br/>Name Conflict Resolver"]
    end
    
    subgraph "Data Entities"
        VarVersion["VarVersion<br/>(Index, Version)"]
        VarType["VarType<br/>Type Info"]
        LocalVariable["LocalVariable<br/>LVT Entry"]
    end
    
    VarProcessor --> VarVersionsProcessor
    VarProcessor --> VarDefinitionHelper
    VarVersionsProcessor --> VarTypeProcessor
    VarVersionsProcessor --> SSAConstructorSparseEx
    SSAConstructorSparseEx --> FlattenStatementsHelper
    FlattenStatementsHelper --> DirectGraph
    
    VarProcessor --> VarNamesCollector
    VarVersionsProcessor --> VarVersion
    VarTypeProcessor --> VarType
    VarProcessor --> LocalVariable
```

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:34-70](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:29-59](), [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java:38-81]()

## Variable Processing Pipeline

Variable analysis is integrated into the `MethodProcessorRunnable` and `ClassWrapper` workflows. For each method, a `VarProcessor` is initialized to track variable metadata throughout the decompilation stages.

| Stage | Class/Method | Description |
|-------|--------------|-------------|
| **Initialization** | `ClassWrapper.init()` | Creates `VarProcessor` for each `StructMethod`. [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:51-53]() |
| **SSA Split** | `VarVersionsProcessor.setVarVersions()` | Invokes `SSAConstructorSparseEx` to split variables into versions. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:39-41]() |
| **Type Inference** | `VarTypeProcessor.calculateVarTypes()` | Propagates type constraints across the `DirectGraph`. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:50]() |
| **Definition Analysis** | `VarDefinitionHelper.setVarDefinitions()` | Determines where variables should be declared in Java source. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:72-76]() |
| **Naming** | `VarProcessor.refreshVarNames()` | Assigns final names, avoiding collisions with fields. [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:127-129]() |

**Sources:** [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:48-140](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:39-59]()

## SSA Construction and Versioning

Fernflower uses a sparse SSA construction algorithm. Bytecode registers are initially represented as simple indices; the SSA process transforms these into `VarVersion` objects (index + version number).

- **`FlattenStatementsHelper`**: Converts the hierarchical `Statement` structure into a `DirectGraph` of `DirectNode`s, which is required for SSA dataflow analysis. [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java:50-70]()
- **`SSAConstructorSparseEx`**: Implements the variable splitting logic, handling complex control flow including `finally` blocks and exception ranges. [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java:81-113]()
- **Phi Node Merging**: `VarVersionsProcessor` merges versions associated with Phi nodes to simplify the resulting Java code. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:61-84]()

For details, see [SSA Construction](#6.2).

## Type Inference and Cleanup

Java bytecode is semi-typed; Fernflower must infer precise types (e.g., distinguishing `int` from `boolean` or `char`).

- **`VarTypeProcessor`**: Performs iterative dataflow analysis to determine the most specific type for each variable version. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:50]()
- **Non-Java Type Elimination**: After inference, the system converts internal types (like `BYTECHAR`) back to standard Java types based on usage context. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:121-140]()
- **Null Handling**: Special logic exists to recover types for variables initialized to `null` by looking at other SSA versions of the same slot. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:140-170]()

## Definition and Naming

Once types and versions are stable, the system determines where to place variable declarations.

- **`VarDefinitionHelper`**: Analyzes variable scopes to find the optimal point for declaration (e.g., inside a `for` loop header or at the start of a block). [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:155-185]()
- **LVT Integration**: If debug information is available, `VarProcessor` maps `VarVersion` objects back to original names found in the `LocalVariableTable`. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:108-132]()
- **Conflict Resolution**: `VarNamesCollector` ensures that generated names do not collide with Java keywords, class fields, or other variables in the same scope. [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:127-129]()

For details, see [Variable Processing](#6.1).

## Key Code Entities

| Entity | Role |
|--------|------|
| `VarVersion` | A pair of `(int index, int version)` representing a unique SSA variable. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersion.java]() |
| `VarProcessor` | The primary state holder for variable metadata in a method. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:34]() |
| `DirectGraph` | A flattened representation of method logic used for dataflow analysis. [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java]() |
| `LocalVariable` | Representation of an entry in the bytecode's `LocalVariableTable`. [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java]() |

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:34-56](), [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java:50-55](), [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:51-55]()

---

