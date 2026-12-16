<!-- source: DeepWiki mcp.deepwiki.com · repo Vineflower/vineflower · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java](src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructField.java](src/org/jetbrains/java/decompiler/struct/StructField.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java](src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructSourceFileAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructSourceFileAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)

</details>



This document provides a high-level overview of Vineflower's architecture, detailing the main components, their relationships, and the processing pipeline. Vineflower is a JVM bytecode decompiler that transforms compiled class files back into readable Java source code.

## System Overview

Vineflower's decompilation process involves several key stages that transform bytecode into structured Java code. The system is designed around a pipeline architecture where bytecode is progressively transformed into higher-level representations.

```mermaid
flowchart TB
    Input["Class Files/.jar Archives"] --> ConsoleDecompiler["ConsoleDecompiler"]
    ConsoleDecompiler --> StructContext["StructContext"]
    StructContext --> ClassesProcessor["ClassesProcessor"]
    ClassesProcessor --> MethodProcessor["MethodProcessor.codeToJava()"]
    MethodProcessor --> ControlFlowGraph["ControlFlowGraph"]
    ControlFlowGraph --> StatementBuilder["Statement Hierarchy"]
    StatementBuilder --> ExprProcessor["ExprProcessor"]
    ExprProcessor --> VarProcessor["VarProcessor"]
    VarProcessor --> ClassWriter["ClassWriter"]
    ClassWriter --> Output["Java Source Files"]

    DecompilerContext["DecompilerContext"] -.-> |"Context & Options"| ConsoleDecompiler
    DecompilerContext -.-> |"Context & Options"| ClassesProcessor
    DecompilerContext -.-> |"Context & Options"| MethodProcessor
```

The decompiler follows a multi-phase approach:
1. **Input Processing**: Reading class files and constructing internal representations.
2. **Structural Analysis**: Analyzing class, method, and field structures.
3. **Control Flow Analysis**: Building control flow graphs from bytecode instructions.
4. **Statement Generation**: Transforming control flow into structured statements.
5. **Expression Processing**: Simplifying expressions and identifying patterns.
6. **Variable Handling**: Managing variable declarations, types, and names.
7. **Output Generation**: Producing formatted Java source code.

Sources: [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:182-199](), [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:92-153](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-112]()

## Core Components

The following diagram bridges the natural language concepts of the decompiler to the specific code entities responsible for them.

```mermaid
classDiagram
    class DecompilerContext {
        +getOption(String)
        +setProperty(String, Object)
        +getClassProcessor()
        +getStructContext()
    }
    
    class StructContext {
        +getClass(String)
        +getOwnClasses()
        +addSpace(File, boolean)
    }
    
    class ClassesProcessor {
        +loadClasses(IIdentifierRenamer)
        +getMapRootClasses()
    }
    
    class MethodProcessor {
        +codeToJava(ClassNode, StructMethod)
    }
    
    class ExprProcessor {
        +processExprent(Exprent)
    }
    
    class VarProcessor {
        +setVarType(VarVersionPair, VarType)
        +setVarName(VarVersionPair, String)
    }
    
    class ClassWriter {
        +writeClass(ClassNode, TextBuffer, int)
        +writeMethod(MethodWrapper, TextBuffer, int)
    }
    
    DecompilerContext --> StructContext : accesses
    DecompilerContext --> ClassesProcessor : accesses
    ClassesProcessor --> MethodProcessor : invokes
    MethodProcessor --> ExprProcessor : uses
    ExprProcessor --> VarProcessor : updates
    ClassWriter --> ClassesProcessor : writes nodes
```

### DecompilerContext
The `DecompilerContext` is a thread-local container that stores global settings and provides access to various components. It maintains references to configuration options, the `ClassesProcessor`, and `StructContext`.
Sources: [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:1-4](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:80-81]()

### StructContext
The `StructContext` holds the raw representation of the classes being decompiled. It is responsible for managing the "space" of classes, including those provided as sources or libraries.
Sources: [src/org/jetbrains/java/decompiler/struct/StructContext.java:1-20](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:128-142]()

### ClassesProcessor
The `ClassesProcessor` manages the class hierarchy and relationships, such as identifying inner, local, and anonymous classes. It builds a tree of `ClassNode` objects.
Sources: [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:44-100](), [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:46-109]()

### MethodProcessor
The `MethodProcessor` is the orchestrator for method-level decompilation. Its primary entry point, `codeToJava`, triggers the pipeline from raw bytecode to a structured `RootStatement`.
Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java:1-10](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:53-59]()

### ClassWriter
The `ClassWriter` is responsible for the final serialization of the decompiled structures (Statements and Exprents) into Java source code. It handles late-stage processing like enum simplification and initializer hiding.
Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:52-145]()

## Decompilation Pipeline

The decompilation process is divided into several discrete stages. For a detailed breakdown of this process, see [Decompilation Pipeline](#3.1).

1.  **Bytecode Reading**: `StructMethod.parseBytecode` reads raw class file data.
2.  **CFG Construction**: `ControlFlowGraph` identifies basic blocks and edges.
3.  **Statement Structuring**: Dominator analysis (`DomHelper`) transforms the graph into a `Statement` hierarchy.
4.  **Expression Parsing**: `ExprProcessor` converts bytecode instructions into `Exprent` objects.
5.  **Stack Variable Simplification**: `StackVarsProcessor` removes temporary stack variables and collapses expressions.
6.  **Variable Processing**: `VarProcessor` handles type inference and naming (LVT or synthetic).
7.  **Java Writing**: `ClassWriter` produces the final text.

Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:91-125](), [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:42-94]()

## Internal Representations

Vineflower uses two primary tree structures to represent code.

### Statement Hierarchy
Represents Java control flow (loops, conditionals, try-catch). The base `Statement` class and its subclasses (e.g., `IfStatement`, `DoStatement`) form the backbone of the decompiled method.
For details, see [Statement Representation](#3.2).
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:29-44]()

### Expression System (Exprents)
Represents Java expressions (method calls, assignments, constants). The base `Exprent` class and its subclasses (e.g., `InvocationExprent`, `VarExprent`) are contained within `BasicBlockStatement` objects.
For details, see [Expression System](#3.3).
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:1-22](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:68-73]()

## Configuration and Preferences

The decompiler's behavior is highly configurable via `IFernflowerPreferences`. These flags affect everything from variable naming (`USE_DEBUG_VAR_NAMES`) to advanced resugaring like pattern matching (`PATTERN_MATCHING`).

| Preference Constant | Description |
| --- | --- |
| `REMOVE_BRIDGE` | Removes bridge methods from output. |
| `DECOMPILE_INNER` | Enables processing of inner classes. |
| `USE_DEBUG_VAR_NAMES` | Uses Local Variable Table (LVT) names if available. |
| `PATTERN_MATCHING` | Enables Java 16+ pattern matching for `instanceof`. |

Sources: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:12-183](), [test/org/jetbrains/java/decompiler/SingleClassesTest.java:15-26]()

---

