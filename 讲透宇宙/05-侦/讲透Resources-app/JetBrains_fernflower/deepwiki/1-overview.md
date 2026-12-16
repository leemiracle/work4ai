<!-- source: DeepWiki mcp.deepwiki.com · repo JetBrains/fernflower · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE.txt](NOTICE.txt)
- [README.md](README.md)
- [build.gradle.kts](build.gradle.kts)
- [intellij.java.decompiler.engine.iml](intellij.java.decompiler.engine.iml)
- [intellij.java.decompiler.engine.tests.iml](intellij.java.decompiler.engine.tests.iml)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/CancellationManager.java](src/org/jetbrains/java/decompiler/main/CancellationManager.java)
- [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java](src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java](test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java)
- [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java](test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java)
- [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java](test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java)

</details>



This document provides a technical overview of the Fernflower Java Decompiler system, covering its architecture, core components, and decompilation pipeline. Fernflower is an analytical decompiler that converts Java bytecode (`.class` files) back into readable Java source code.

For information about specific decompilation processes, see [Core Decompilation Pipeline](#2). For details about expression and statement handling, see [Expression System](#3) and [Statement Processing](#4). For advanced language feature support, see [Advanced Language Features](#5).

## Purpose and Scope

Fernflower serves as both a standalone command-line tool and the decompilation engine for IntelliJ IDEA [README.md:11-14](). The system takes compiled Java bytecode as input and produces human-readable Java source code that closely matches the original source structure, handling modern Java features including lambdas, records, pattern matching, and advanced control flow constructs [README.md:48-93]().

Sources: [README.md:1-140](), [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:1-123]()

## System Architecture

The Fernflower system is organized into several interconnected subsystems that work together to transform bytecode into readable Java source code.

### High-Level Component Overview

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["ConsoleDecompiler"]
        Gradle["build.gradle.kts"] 
        Fernflower["Fernflower Engine"]
    end
    
    subgraph "Core Engine"
        Ctx["DecompilerContext"]
        ClassesProc["ClassesProcessor"]
        StructCtx["StructContext"]
    end
    
    subgraph "Bytecode Analysis"
        StructCls["StructClass"]
        StructMth["StructMethod"]
        CFG["ControlFlowGraph"]
    end
    
    subgraph "Transformation"
        SSA["SSAConstructorSparseEx"]
        StackProc["StackVarsProcessor"]
        NestedProc["NestedClassProcessor"]
    end
    
    subgraph "Code Generation"
        ExprProc["ExprProcessor"]
        Stmt["Statement Hierarchy"]
        Buffer["TextBuffer"]
    end
    
    CLI --> Fernflower
    Fernflower --> ClassesProc
    ClassesProc --> StructCtx
    StructCtx --> StructCls
    StructCls --> StructMth
    StructMth --> CFG
    CFG --> SSA
    SSA --> StackProc
    StackProc --> ExprProc
    ExprProc --> Stmt
    Stmt --> Buffer
    NestedProc --> ClassesProc
```

Sources: [src/org/jetbrains/java/decompiler/main/Fernflower.java:28-91](), [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:32-153](), [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:32-57]()

### Core Decompilation Pipeline

The decompilation process follows a systematic pipeline from bytecode input to Java source output:

```mermaid
graph LR
    Input["Bytecode"] --> Loader["LazyLoader"]
    Loader --> SContext["StructContext"]
    SContext --> CProc["ClassesProcessor.loadClasses()"]
    
    subgraph "Analysis & Transformation"
        CProc --> MethodInit["Method processing"]
        MethodInit --> CFG["ControlFlowGraph"]
        CFG --> SSA["SSAConstructorSparseEx"]
        SSA --> StackVars["StackVarsProcessor.simplifyStackVars()"]
    end
    
    subgraph "High-Level Reconstruction"
        StackVars --> Nested["NestedClassProcessor.processClass()"]
        Nested --> Generic["GenericMain.parseClassSignature()"]
    end
    
    Generic --> Output["Java Source"]
```

Sources: [src/org/jetbrains/java/decompiler/main/Fernflower.java:119-127](), [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:48-92](), [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:52-107]()

## Key Components

### ClassesProcessor and Context Management

The `ClassesProcessor` serves as the central coordinator for managing class hierarchies and orchestrating the decompilation process [src/org/jetbrains/java/decompiler/main/Fernflower.java:30-53](). The `StructContext` manages the raw bytecode data and class structures [src/org/jetbrains/java/decompiler/struct/StructContext.java:1-50]().

| Component | Responsibility | Key File |
|-----------|---------------|-------------|
| `Fernflower` | Main entry point for the engine | [src/org/jetbrains/java/decompiler/main/Fernflower.java:28-168]() |
| `DecompilerContext` | Thread-local state and configuration | [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:1-100]() |
| `StructClass` | Internal representation of a class file | [src/org/jetbrains/java/decompiler/struct/StructClass.java:1-100]() |

Sources: [src/org/jetbrains/java/decompiler/main/Fernflower.java:28-91](), [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:119-153]()

### Expression and Statement System

Fernflower uses a hierarchical system to represent Java language constructs, transitioning from low-level `ControlFlowGraph` blocks to high-level `Statement` and `Exprent` objects.

```mermaid
graph TD
    subgraph "Statements"
        S["Statement"] --> BB["BasicBlockStatement"]
        S --> IF["IfStatement"]
        S --> DO["DoStatement"]
        S --> CAT["CatchStatement"]
    end
    
    subgraph "Expressions"
        E["Exprent"] --> INV["InvocationExprent"]
        E --> VAR["VarExprent"]
        E --> CONST["ConstExprent"]
        E --> ASSIGN["AssignmentExprent"]
    end
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:36-79](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:1-50]()

### Variable Processing and SSA Construction

The variable processing subsystem handles type inference and constructs Static Single Assignment (SSA) form for optimization via `SSAConstructorSparseEx` [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:58-60](). `StackVarsProcessor` simplifies these variables to reconstruct high-level Java expressions [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:48-55]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:48-92](), [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:32-201]()

## Configuration and Options

Fernflower provides extensive configuration options through the `IFernflowerPreferences` interface, which can be passed via the CLI or the engine constructor [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-42]().

| Category | Key Options | Purpose |
|----------|-------------|---------|
| **Control Flow** | `rbr`, `fdi` | Hide bridge methods, de-inline finally [README.md:56-75]() |
| **Naming** | `ren`, `urc`, `udv` | Rename obfuscated entities, use debug names [README.md:72-78]() |
| **Modern Java** | `lac`, `crp`, `cps` | Lambda to anonymous, record/switch patterns [README.md:80-84]() |

Sources: [README.md:49-93](), [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:1-123]()

## Testing Infrastructure

The system includes a comprehensive testing framework that validates decompilation accuracy against "golden" source files.

```mermaid
graph LR
    Test["SingleClassesTest"] --> Fixture["DecompilerTestFixture"]
    Fixture --> Console["ConsoleDecompiler"]
    Console --> Compare["Result Comparison"]
```

The framework supports round-trip testing and validation of complex constructs like generics and type annotations [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java:16-108]().

Sources: [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:1-100](), [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:1-20]()

## Build System and Distribution

Fernflower uses a dual build system supporting both Gradle and Bazel [build.gradle.kts:1-57](), [BUILD.bazel:1-86]().

- **Standalone JAR**: Built via Gradle `jar` task, setting `ConsoleDecompiler` as the entry point [build.gradle.kts:47-52]().
- **Module Structure**: Organized into `engine` and `tests` modules [intellij.java.decompiler.engine.iml:1-19]().
- **Compatibility**: Target compatibility is set to Java 21 [build.gradle.kts:7-10]().

Sources: [build.gradle.kts:1-57](), [BUILD.bazel:1-86](), [README.md:112-120]()

---

