# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [build.gradle.kts](build.gradle.kts)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [intellij.java.decompiler.engine.iml](intellij.java.decompiler.engine.iml)
- [intellij.java.decompiler.engine.tests.iml](intellij.java.decompiler.engine.tests.iml)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/CancellationManager.java](src/org/jetbrains/java/decompiler/main/CancellationManager.java)
- [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java](src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/PrintStreamLogger.java](src/org/jetbrains/java/decompiler/main/decompiler/PrintStreamLogger.java)
- [src/org/jetbrains/java/decompiler/main/extern/IBytecodeProvider.java](src/org/jetbrains/java/decompiler/main/extern/IBytecodeProvider.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerLogger.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerLogger.java)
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



This page provides instructions for building, installing, and using the Fernflower Java Decompiler. It covers command-line usage, library integration, and the main entry points into the codebase.

## Prerequisites

Fernflower requires Java 21 or later for building and running. The project uses Gradle as its primary build system, with additional Bazel support for enterprise environments.

Sources: [build.gradle.kts:7-10]()

## Building the Project

### Using Gradle

The project provides a Gradle wrapper for consistent builds across environments. The `build.gradle.kts` file defines the build configuration, including source sets and dependencies.

```bash
# Build the project
./gradlew build

# Create an executable JAR
./gradlew jar
```

The executable JAR is generated as `fernflower.jar` in the `build/libs/` directory. The build configuration sets `ConsoleDecompiler` as the main class in the JAR manifest.

Sources: [build.gradle.kts:12-19](), [build.gradle.kts:47-52](), [gradle/wrapper/gradle-wrapper.properties:3]()

### Using Bazel

For environments using Bazel, the `BUILD.bazel` file defines the `engine` and `engine_test_lib` targets.

```bash
# Build the engine library
bazel build //:engine

# Run engine tests
bazel test //:java-decompiler-engine-tests_test
```

**Build System Architecture**

```mermaid
graph TD
    subgraph "Gradle_Space"
    G_WRAP["gradlew"] --> G_KTS["build.gradle.kts"]
    G_KTS --> G_JAR["tasks.jar"]
    G_JAR --> JAR_FILE["fernflower.jar"]
    end

    subgraph "Bazel_Space"
    B_FILE["BUILD.bazel"] --> B_LIB["jvm_library: engine"]
    B_FILE --> B_TEST["jvm_library: java-decompiler-engine-tests"]
    end

    JAR_FILE --> MAIN_CLI["org.jetbrains.java.decompiler.main.decompiler.ConsoleDecompiler"]
    B_LIB --> ENGINE_CORE["org.jetbrains.java.decompiler.main.Fernflower"]
```

Sources: [build.gradle.kts:47-52](), [BUILD.bazel:10-17](), [BUILD.bazel:44-49]()

## Command Line Usage

### Basic Syntax

The `ConsoleDecompiler` class serves as the command-line entry point. It parses options, initializes the engine, and manages the decompilation process.

```bash
java -jar fernflower.jar [-<option>=<value>]* [<source>]+ <destination>
```

- `<source>`: Input files or directories (`.class`, `.jar`, `.zip`).
- `<destination>`: Output directory for decompiled Java source files.
- `-e=<path>`: Adds a library for external reference (not decompiled).
- `-only=<prefix>`: Restricts decompilation to specific classes/packages.

Sources: [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:34-40](), [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:65-74]()

### Key Command Line Options

Options are passed using the `-<opt>=<val>` syntax. Boolean values `true`/`false` are converted to `1`/`0` internally.

| Option | Description |
|--------|-------------|
| `dgs`  | Decompile generic signatures |
| `rsy`  | Hide synthetic entities |
| `ind`  | Indentation string |
| `lit`  | Output numeric literals "as-is" |
| `ren`  | Rename ambiguous identifiers |

Sources: [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:51-61]()

## Using as a Library

### Programmatic Usage

To embed Fernflower, instantiate `Fernflower` or `ConsoleDecompiler`. The engine requires an `IBytecodeProvider` to read bytes and an `IResultSaver` to handle output.

```java
// Example: Basic programmatic integration
Map<String, Object> options = new HashMap<>();
options.put(IFernflowerPreferences.DECOMPILE_GENERIC_SIGNATURES, "1");

ConsoleDecompiler decompiler = new ConsoleDecompiler(destinationDir, options, logger);
decompiler.addSource(new File("my_app.jar"));
decompiler.addLibrary(new File("rt.jar"));
decompiler.decompileContext();
```

**Engine Initialization Flow**

```mermaid
graph TD
    CLI["ConsoleDecompiler.main"] --> CD_INIT["new ConsoleDecompiler(dest, options, logger)"]
    CD_INIT --> FF_INIT["new Fernflower(provider, saver, options, logger)"]
    FF_INIT --> CTX_INIT["new StructContext(saver, data, loader)"]
    FF_INIT --> PROC_INIT["new ClassesProcessor(structContext)"]
    FF_INIT --> D_CTX["DecompilerContext.setCurrentContext(context)"]
```

Sources: [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:124-127](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-53](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:84-86]()

## Implementation Details

### Core Components

| Class | Role |
|-------|------|
| `ConsoleDecompiler` | Implements `IBytecodeProvider` and `IResultSaver` for CLI usage. |
| `Fernflower` | The main engine class. Orchestrates the `StructContext` and `ClassesProcessor`. |
| `StructContext` | Holds the internal representation of all loaded classes and libraries. |
| `ClassesProcessor` | Manages the high-level decompilation pipeline for class hierarchies. |

Sources: [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:32](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:28-32](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:119-127]()

### Data Flow

1.  **Loading**: `StructContext` loads bytecode via `LazyLoader`.
2.  **Analysis**: `Fernflower.decompileContext()` triggers `IdentifierConverter` (if renaming is enabled) and `ClassesProcessor.loadClasses()`.
3.  **Transformation**: For each class, `ClassesProcessor.writeClass()` is called, which utilizes various processors (e.g., `NestedClassProcessor`, `ClassReference14Processor`).
4.  **Output**: Decompiled text is collected into a `TextBuffer` and saved via the `IResultSaver`.

**Decompilation Pipeline**

```mermaid
sequenceDiagram
    participant CLI as ConsoleDecompiler
    participant FF as Fernflower
    participant CP as ClassesProcessor
    participant NCP as NestedClassProcessor
    participant CW as ClassWriter (via CP)

    CLI->>FF: decompileContext()
    FF->>CP: loadClasses(renamer)
    FF->>CP: writeClass(structClass, buffer)
    CP->>NCP: processClass(root, node)
    Note over CP, CW: Transform Bytecode to Statements/Expressions
    CP->>CW: write class content to TextBuffer
    FF->>CLI: saveClassFile(...)
```

Sources: [src/org/jetbrains/java/decompiler/main/Fernflower.java:119-127](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:153-167](), [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:52-107]()

## Testing

The codebase includes a testing framework located in the `test/` directory. It supports "round-trip" testing and comparison against expected golden files.

- `DecompilerTestFixture`: Sets up the environment for running decompiler tests.
- `DecompilerFileComparisonFailedError`: Custom error thrown when decompiled output deviates from expected results.

Sources: [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:1-20](), [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:1-10]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java](src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java](src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)

</details>



This document explains the fundamental concepts underlying the Fernflower Java Decompiler, including how bytecode is represented, processed, and transformed back into readable Java source code. This covers the core data structures, the expression and statement hierarchies, and the overall decompilation pipeline.

## Bytecode Structure Representation

Fernflower represents Java bytecode using a hierarchical structure that mirrors the class file format while providing convenient access to bytecode elements.

### Core Structural Classes

The foundation of bytecode representation consists of several key classes managed within a `StructContext` [src/org/jetbrains/java/decompiler/main/Fernflower.java:52-53]().

Title: Structural Data Entities
```mermaid
graph TD
    StructContext["StructContext"] --> StructClass["StructClass"]
    StructClass --> StructMethod["StructMethod"]
    StructClass --> StructField["StructField"]
    StructMethod --> InstructionSequence["InstructionSequence"]
    StructMethod --> ControlFlowGraph["ControlFlowGraph"]
    
    ClassesProcessor["ClassesProcessor"] --> ClassNode["ClassNode"]
    ClassNode --> ClassWrapper["ClassWrapper"]
    ClassWrapper --> MethodWrapper["MethodWrapper"]
```

*   **`StructContext`**: The main container managing all classes, libraries, and sources being decompiled [src/org/jetbrains/java/decompiler/main/Fernflower.java:111-117]().
*   **`StructClass`**: Represents a parsed class file, providing access to its constant pool, methods, and fields [src/org/jetbrains/java/decompiler/main/Fernflower.java:138-140]().
*   **`StructMethod`**: Represents an individual method, containing the raw `InstructionSequence` and metadata like `MethodDescriptor` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:105-106]().
*   **`ControlFlowGraph`**: Constructed from an `InstructionSequence`, it organizes bytecode into `BasicBlock` nodes connected by edges [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:55-57]().

Sources: [src/org/jetbrains/java/decompiler/main/Fernflower.java:28-53](), [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:32-57](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:104-106]()

### Processing Wrappers

The decompiler wraps structural classes with processing-specific classes that maintain decompilation state during the pipeline execution.

*   **`ClassNode`**: Used by `ClassesProcessor` to represent a class's place in the hierarchy (root, inner, anonymous, or lambda) [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:52-59]().
*   **`MethodWrapper`**: Holds the `RootStatement`, `VarProcessor`, and the `DirectGraph` used for variable analysis [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:114-116]().
*   **`VarProcessor`**: Manages variable naming, type inference, and versioning (SSA) for a specific method [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:47-55]().

Sources: [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:52-137](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:40-65]()

## Expression Hierarchy (`Exprent`)

Expressions represent individual operations and values. All expressions inherit from the base `Exprent` class [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:36]().

### Expression Types

Title: Exprent Hierarchy and Code Entities
```mermaid
graph TD
    Exprent["Exprent (Base Class)"]
    Exprent --> VarExprent["VarExprent (Local Variables)"]
    Exprent --> ConstExprent["ConstExprent (Literals)"]
    Exprent --> InvocationExprent["InvocationExprent (Method Calls)"]
    Exprent --> NewExprent["NewExprent (Object/Array Creation)"]
    Exprent --> FunctionExprent["FunctionExprent (Operators)"]
    Exprent --> AssignmentExprent["AssignmentExprent (a = b)"]
    Exprent --> ExitExprent["ExitExprent (return/throw)"]
    
    InvocationExprent -.-> LinkConstant["LinkConstant (Pool Ref)"]
    VarExprent -.-> VarProcessor["VarProcessor (Naming)"]
    NewExprent -.-> VarType["VarType (Type Info)"]
```

*   **`VarExprent`**: Represents a local variable or stack slot. It tracks an `index` and `version` (for SSA) and uses a `VarProcessor` to determine the final Java name [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:40-55]().
*   **`ConstExprent`**: Wraps primitive values, Strings, or Class literals. It handles complex constant folding, such as representing `Math.PI` or `Integer.MAX_VALUE` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:31-132]().
*   **`InvocationExprent`**: Handles `invokevirtual`, `invokestatic`, `invokespecial`, `invokeinterface`, and `invokedynamic`. It parses method descriptors to map stack values to parameters [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:43-109]().
*   **`FunctionExprent`**: Represents Java operators (e.g., `+`, `-`, `&&`, `instanceof`). It maintains a `funcType` and a list of operands (`lstOperands`) [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:29-200]().
*   **`NewExprent`**: Manages `new` operations for objects and arrays, including anonymous inner classes and lambdas [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:30-66]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:36-55](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:40-65](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:31-150](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:43-139](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:29-215](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:30-66]()

## Statement Hierarchy (`Statement`)

Statements represent high-level control flow structures. Unlike bytecode, which uses jumps, the `Statement` hierarchy uses nested blocks [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:36-53]().

### Statement Structure

Title: Statement Tree Construction
```mermaid
graph TD
    RootStatement["RootStatement"] --> SequenceStatement["SequenceStatement"]
    SequenceStatement --> IfStatement["IfStatement"]
    SequenceStatement --> DoStatement["DoStatement (Loops)"]
    SequenceStatement --> BasicBlockStatement["BasicBlockStatement"]
    BasicBlockStatement --> ExprentList["List&lt;Exprent&gt;"]
    
    IfStatement --> IfBranch["Statement (if)"]
    IfStatement --> ElseBranch["Statement (else)"]
```

*   **`BasicBlockStatement`**: A leaf node in the statement tree containing a linear list of `Exprent` objects [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:53]().
*   **`SequenceStatement`**: A container for a series of statements executed in order [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:50]().
*   **`DoStatement`**: Represents all loop types (while, for, do-while). It identifies the loop type and the loop condition [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:17-20]().
*   **`CatchAllStatement`**: Handles `finally` and `synchronized` blocks by wrapping a protected range and a handler [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:59-60]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:36-79](), [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:19-23]()

## Decompilation Pipeline High-Level

The decompilation process is managed by the `Fernflower` engine and follows a structured pipeline.

1.  **Loading**: `StructContext` loads classes via an `IBytecodeProvider` [src/org/jetbrains/java/decompiler/main/Fernflower.java:52-53]().
2.  **Structuring**: `ControlFlowGraph` is built from bytecode. It is then transformed into a `Statement` hierarchy using dominance analysis [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:182-201]().
3.  **Variable Analysis**:
    *   **SSA Construction**: `SSAConstructorSparseEx` and `SSAUConstructorSparseEx` split variables into versions based on assignments [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:58-72]().
    *   **Stack Simplification**: `StackVarsProcessor` eliminates temporary stack variables, merging expressions into complex trees [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:48-65]().
4.  **Transformation**: High-level patterns (lambdas, loops, switches) are recognized and simplified [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:52-107]().
5.  **Code Generation**: `ClassWriter` traverses the `Statement` and `Exprent` trees to produce Java source code, using a `BytecodeMappingTracer` to map source lines back to bytecode offsets [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:111-133]().

Sources: [src/org/jetbrains/java/decompiler/main/Fernflower.java:119-127](), [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:48-92](), [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:182-201](), [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:52-107]()

---

# Page: Core Decompilation Pipeline

# Core Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/CodeConstants.java](src/org/jetbrains/java/decompiler/code/CodeConstants.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/AssertProcessor.java](src/org/jetbrains/java/decompiler/main/AssertProcessor.java)
- [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java](src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/collectors/LimitContainer.java](src/org/jetbrains/java/decompiler/main/collectors/LimitContainer.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java](src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java](src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java](src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)

</details>



## Purpose and Scope

This document describes the core decompilation pipeline that transforms Java bytecode (`.class` files) into readable Java source code. The pipeline encompasses the main workflow from initial bytecode loading through final source code generation, including control flow analysis, expression processing, and code optimization phases.

For information about specific language features (lambdas, switch patterns, etc.), see [Advanced Language Features](#5). For details about expression and statement processing internals, see [Expression System](#3) and [Statement Processing](#4). For variable analysis and SSA construction details, see [Variable Analysis and SSA](#6).

## Pipeline Overview

The decompilation pipeline consists of major phases executed sequentially for each class, managed by the `Fernflower` engine [src/org/jetbrains/java/decompiler/main/Fernflower.java:28-168]().

```mermaid
graph TB
    A["Java Bytecode (.class files)"] --> B["ClassesProcessor"]
    B --> C["ClassWrapper Initialization"]
    C --> D["MethodProcessorRunnable"]
    D --> E["ClassWriter"]
    E --> F["Java Source Code (.java files)"]
    
    subgraph "Phase Logic"
    B1["Class loading<br/>Nested class analysis<br/>Relationship building"] 
    C1["Method enumeration<br/>VarProcessor setup<br/>Error handling"]
    D1["CFG construction<br/>Expression processing<br/>Statement analysis<br/>Optimizations"]
    E1["Code generation<br/>Import management<br/>Source formatting"]
    end
    
    B -.-> B1
    C -.-> C1  
    D -.-> D1
    E -.-> E1
```

**Pipeline Phases:**
1. **Class Loading**: `ClassesProcessor` parses bytecode structure and builds class hierarchy [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:99-124]().
2. **Wrapper Initialization**: `ClassWrapper` sets up processing context for each class and iterates through methods [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:40-48]().
3. **Method Processing**: `MethodProcessorRunnable` performs the core decompilation of method bytecode [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-156]().
4. **Code Generation**: `ClassWriter` converts internal representation to Java source [src/org/jetbrains/java/decompiler/main/ClassWriter.java:153-158]().

Sources: [src/org/jetbrains/java/decompiler/main/Fernflower.java:119-127](), [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:99-124](), [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:40-140](), [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-156]()

## Core Pipeline Components

The following diagram shows the key classes and their relationships in the decompilation pipeline:

```mermaid
graph TB
    subgraph "Input Processing"
        CP["ClassesProcessor"]
        CW["ClassWrapper"] 
        CN["ClassNode"]
    end
    
    subgraph "Method Processing Core"
        MPR["MethodProcessorRunnable"]
        EP["ExprProcessor"]
        VP["VarProcessor"]
        CFG["ControlFlowGraph"]
    end
    
    subgraph "Code Generation"
        CWR["ClassWriter"]
        MW["MethodWrapper"]
        RS["RootStatement"]
    end
    
    CP --> CW
    CP --> CN
    CW --> MPR
    MPR --> EP
    MPR --> VP
    MPR --> CFG
    MPR --> RS
    RS --> CWR
    MW --> CWR
    VP --> MW
    
    CP -.- CP1["loadClasses()<br/>writeClass()"]
    CW -.- CW1["init()<br/>methods collection"]
    MPR -.- MPR1["codeToJava()<br/>run()"]
    CWR -.- CWR1["classToJava()<br/>methodToJava()"]
```

**Component Responsibilities:**

| Component | Primary Role | Key Methods |
|-----------|-------------|-------------|
| `ClassesProcessor` | Class hierarchy and loading | `loadClasses()`, `writeClass()` [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:99]() |
| `ClassWrapper` | Method enumeration and setup | `init()` [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:40]() |
| `MethodProcessorRunnable` | Core method decompilation | `codeToJava()`, `run()` [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:74]() |
| `ExprProcessor` | Expression analysis | `processStatement()`, `processBlock()` [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:66]() |
| `ClassWriter` | Source code generation | `classToJava()`, `methodToJava()` [src/org/jetbrains/java/decompiler/main/ClassWriter.java:70]() |

Sources: [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:45-51](), [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:29-38](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:70-75]()

## Method Processing Pipeline

The core decompilation logic resides in `MethodProcessorRunnable.codeToJava()`, which transforms bytecode into a structured `RootStatement`. For details, see [ClassesProcessor and Method Processing](#2.1).

```mermaid
graph TD
    A["Bytecode Input"] --> B["mt.expandData()"]
    B --> C["ControlFlowGraph Construction"]
    C --> D["DeadCodeHelper.removeDeadBlocks()"]
    D --> E["JSR Inlining (pre-Java 7)"]
    E --> F["Exception Deobfuscation"]
    F --> G["DomHelper.parseGraph()"]
    G --> H["FinallyProcessor.iterateGraph()"]
    H --> I["ExprProcessor.processStatement()"]
    I --> J["StackVarsProcessor.simplifyStackVars()"]
    J --> K["Loop & Control Flow Optimization"]
    K --> L["SecondaryFunctionsHelper"]
    L --> M["Pattern & Switch Processing"]
    M --> N["RootStatement Output"]
```

**Processing Phases in Detail:**
- **CFG Construction**: Converts raw instructions into a `ControlFlowGraph` [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:55-57](). For details, see [Control Flow Graph Construction](#2.2).
- **JSR Processing**: Inlines `jsr` instructions for class files older than Java 7 [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:117-119]().
- **Exception Deobfuscation**: Handles obfuscated exception ranges and multiple entry points [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java:153-156]().
- **Expression Processing**: Maps opcodes to `Exprent` objects and simplifies them [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:72-117]().

Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-156](), [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:32-57]()

## Code Generation Phase

The final phase uses `ClassWriter` to serialize the `Statement` and `Exprent` hierarchy back to Java source. For details, see [Code Generation](#2.3).

**Code Generation Components:**
- `classToJava()`: Generates the class header, fields, and nested classes [src/org/jetbrains/java/decompiler/main/ClassWriter.java:153]().
- `methodToJava()`: Converts method statements to source strings [src/org/jetbrains/java/decompiler/main/ClassWriter.java:139]().
- `TextBuffer`: A specialized string buffer that tracks line mappings and indentation [src/org/jetbrains/java/decompiler/util/TextBuffer.java:1-56]().

Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:70-140](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:153-168]()

## Pipeline Configuration and Options

The decompilation pipeline behavior is controlled through `IFernflowerPreferences`. These options are passed to the `Fernflower` engine during initialization [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-42]().

| Option | Impact on Pipeline | Default |
|--------|-------------------|---------|
| `DECOMPILE_INNER` | Enables nested class processing | `1` [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:78]() |
| `DECOMPILE_GENERIC_SIGNATURES` | Processes generic type information | `0` [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:83]() |
| `REMOVE_SYNTHETIC` | Filters synthetic members | `0` [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:77]() |
| `BYTECODE_SOURCE_MAPPING` | Enables bytecode-to-source mapping | `0` [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:99]() |
| `FINALLY_DEINLINE` | De-inlines `finally` blocks | `1` [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:96]() |

Sources: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:10-126](), [src/org/jetbrains/java/decompiler/main/Fernflower.java:39-42]()

---

# Page: ClassesProcessor and Method Processing

# ClassesProcessor and Method Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/CodeConstants.java](src/org/jetbrains/java/decompiler/code/CodeConstants.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/AssertProcessor.java](src/org/jetbrains/java/decompiler/main/AssertProcessor.java)
- [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java](src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/collectors/LimitContainer.java](src/org/jetbrains/java/decompiler/main/collectors/LimitContainer.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java](src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java)
- [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java](src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java](src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java](src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/struct/ContextUnit.java](src/org/jetbrains/java/decompiler/struct/ContextUnit.java)
- [src/org/jetbrains/java/decompiler/struct/IDecompiledData.java](src/org/jetbrains/java/decompiler/struct/IDecompiledData.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructContext.java](src/org/jetbrains/java/decompiler/struct/StructContext.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java](src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java)
- [src/org/jetbrains/java/decompiler/util/DataInputFullStream.java](src/org/jetbrains/java/decompiler/util/DataInputFullStream.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)
- [test/org/jetbrains/java/decompiler/roundTrip/JavaWithoutLVTDecompilerTest.java](test/org/jetbrains/java/decompiler/roundTrip/JavaWithoutLVTDecompilerTest.java)
- [testData/manual/results/TestVarArgCalls.dec](testData/manual/results/TestVarArgCalls.dec)
- [testData/roundTrip/java/withoutLVT/results/DeadVariableCode.dec](testData/roundTrip/java/withoutLVT/results/DeadVariableCode.dec)
- [testData/roundTrip/java/withoutLVT/src/DeadVariableCode.java](testData/roundTrip/java/withoutLVT/src/DeadVariableCode.java)

</details>



This document covers the core decompilation pipeline components responsible for loading classes, analyzing their structure, and processing individual methods from bytecode to Java source code. This includes the `ClassesProcessor` orchestration layer and the detailed method processing pipeline that converts bytecode instructions into Java expressions and statements.

For information about the resulting expression and statement hierarchies, see **3. Expression System** and **4. Statement Processing**. For details about control flow graph construction, see **2.2. Control Flow Graph Construction**.

## Overview

The `ClassesProcessor` and method processing subsystem forms the heart of Fernflower's decompilation pipeline. The `ClassesProcessor` manages the loading and structural analysis of Java classes, while the method processing components handle the complex transformation of bytecode instructions into readable Java code.

**ClassesProcessor Architecture**

```mermaid
graph TB
    subgraph "Input Sources"
        SC["StructContext"]
        CLASSES["StructClass[]"]
    end
    
    subgraph "ClassesProcessor Core"
        CP["ClassesProcessor"]
        ROOTMAP["mapRootClasses"]
        NESTED["NestedClassProcessor"]
    end
    
    subgraph "Class Hierarchy"
        CN["ClassNode"]
        CW["ClassWrapper"]
        MW["MethodWrapper[]"]
    end
    
    subgraph "Method Processing"
        MPR["MethodProcessorRunnable"]
        CODECONV["codeToJava()"]
        EXPRPROC["ExprProcessor"]
    end
    
    SC --> CLASSES
    CLASSES --> CP
    CP --> ROOTMAP
    CP --> NESTED
    ROOTMAP --> CN
    CN --> CW
    CW --> MW
    MW --> MPR
    MPR --> CODECONV
    CODECONV --> EXPRPROC
```

Sources: [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:45-50](), [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:29-35](), [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:49-61]()

## Class Loading and Analysis Phase

The `ClassesProcessor` begins by loading classes from the `StructContext` and building a hierarchy of `ClassNode` objects that represent the relationships between classes, particularly nested and inner classes.

**Class Loading Pipeline**

```mermaid
graph LR
    subgraph "Phase 1: Discovery"
        LOAD["loadClasses()"]
        INNER["Inner Class Analysis"]
        ENCL["Enclosing Method Links"]
    end
    
    subgraph "Phase 2: Hierarchy"
        NODES["ClassNode Creation"]
        NESTING["Nested Class Connection"]
        ANON["Anonymous Class Validation"]
    end
    
    subgraph "Phase 3: Initialization"
        WRAP["ClassWrapper.init()"]
        MPROC["Method Processing"]
        OUTPUT["writeClass()"]
    end
    
    LOAD --> INNER
    INNER --> ENCL
    ENCL --> NODES
    NODES --> NESTING
    NESTING --> ANON
    ANON --> WRAP
    WRAP --> MPROC
    MPROC --> OUTPUT
```

The `ClassesProcessor.loadClasses()` method performs several key operations:

1.  **Inner Class Discovery**: Parses `StructInnerClassesAttribute` to identify nested class relationships [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:112-115]().
2.  **ClassNode Creation**: Creates `ClassNode` instances for each root class with type classification (root, member, local, anonymous, lambda) [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:133-155]().
3.  **Hierarchy Building**: Connects nested classes to their parents and validates anonymous class structures [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:163-220]().
4.  **Lambda Processing**: Specifically identifies and processes lambda expressions as specialized class nodes [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:312-320]().

Sources: [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:99-350](), [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:52-107]()

## Method Processing Pipeline

Each method undergoes a comprehensive processing pipeline that transforms bytecode into structured Java code. This pipeline is orchestrated by the `ClassWrapper.init()` method and executed by `MethodProcessorRunnable`.

**Method Processing Flow**

```mermaid
graph TB
    subgraph "Initialization"
        CWRAPPER["ClassWrapper.init()"]
        MWRAPPER["MethodWrapper Creation"]
        VARPROC["VarProcessor Setup"]
    end
    
    subgraph "Bytecode Processing"
        MRUNNABLE["MethodProcessorRunnable"]
        CODETOJAVA["codeToJava()"]
        CFG["ControlFlowGraph"]
    end
    
    subgraph "Decompilation Stages"
        DEADCODE["DeadCodeHelper"]
        EXCEPTION["ExceptionDeobfuscator"]
        DOMPARSE["DomHelper.parseGraph()"]
        FINALLY["FinallyProcessor"]
    end
    
    subgraph "Expression Processing"
        EXPRPROC["ExprProcessor"]
        STATEMENTS["Statement Generation"]
        OPTIMIZATION["Loop/If Optimization"]
    end
    
    CWRAPPER --> MWRAPPER
    MWRAPPER --> VARPROC
    VARPROC --> MRUNNABLE
    MRUNNABLE --> CODETOJAVA
    CODETOJAVA --> CFG
    CFG --> DEADCODE
    DEADCODE --> EXCEPTION
    EXCEPTION --> DOMPARSE
    DOMPARSE --> FINALLY
    FINALLY --> EXPRPROC
    EXPRPROC --> STATEMENTS
    STATEMENTS --> OPTIMIZATION
```

Sources: [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:40-140](), [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-261]()

## Core Processing Steps

The `MethodProcessorRunnable.codeToJava()` method implements the main decompilation algorithm through these sequential steps:

### Bytecode Preparation
1.  **Instruction Sequence Loading**: Expands method bytecode from the `StructMethod` [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:101-102]().
2.  **Control Flow Graph Construction**: Creates a `ControlFlowGraph` from instruction sequences [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:103]().
3.  **Dead Code Removal**: Eliminates unreachable code blocks via `DeadCodeHelper` [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:106]().
4.  **JSR Inlining**: Handles legacy `jsr`/`ret` instructions for pre-Java 7 bytecode [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:117-119]().

### Exception Processing
1.  **Exception Deobfuscation**: Handles various obfuscation patterns using `ExceptionDeobfuscator` [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:126-130]().
2.  **Range Processing**: Manages try-catch block boundaries and nested exception handlers [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:132-134]().
3.  **Synchronized Block Enhancement**: Extends synchronized ranges to include `monitorexit` instructions if `ENSURE_SYNCHRONIZED_MONITOR` is enabled [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:136-139]().

### Statement Construction
1.  **Dominance Analysis**: Uses `DomHelper.parseGraph()` to build the initial statement hierarchy [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:172]().
2.  **Finally Processing**: Processes `finally` blocks using `FinallyProcessor` [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:181]().
3.  **Statement Optimization**: Applies various optimization passes such as `LoopExtractHelper`, `IfHelper`, and `SequenceHelper` [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:200-245]().

### Expression Processing
The `ExprProcessor` handles the conversion of basic blocks into expression trees. It converts bytecode opcodes into `Exprent` objects [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:66-117]().

Key transformations include:
-   **Stack to Expression**: Uses an expression stack to map bytecode's stack-based nature to Java's tree-based expressions.
-   **Arithmetic**: Maps opcodes like `iadd`, `fsub` to `FunctionExprent` [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:91-94]().
-   **Invocations**: Converts `invokevirtual`, `invokestatic`, etc., into `InvocationExprent`.

Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-261](), [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:72-117]()

## Variable Processing Integration

The method processing pipeline integrates closely with the variable processing system through the `VarProcessor`:

| Component | Role | Key Methods |
| :--- | :--- | :--- |
| `VarProcessor` | Manages variable naming, versions, and types | `setVarName()`, `getVarNamesCollector()` |
| `VarNamesCollector` | Generates unique, non-conflicting variable names | `getFreeName()`, `addName()` |
| `MethodWrapper` | Container for the `VarProcessor` and the `RootStatement` | `new MethodWrapper(...)` |

The integration ensures that:
-   Variables are properly named without conflicts with fields [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:126-129]().
-   Debug information (Local Variable Table) is applied when available [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:133]().
-   Parameter names from `MethodParameters` attributes are utilized [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:131]().

Sources: [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:51-56](), [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:119-134]()

## Error Handling and Robustness

The processing pipeline includes comprehensive error handling mechanisms:

### Cancellation Management
-   `CancellationManager.checkCanceled()` is called frequently to allow stopping long-running tasks [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:98]().
-   Timeouts can be enforced per method [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:104-108]().

### Error Recovery
-   If a method fails to decompile, the error is logged, and the method is marked with `decompiledWithErrors` [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:112-121]().
-   The decompiler can skip over invalid bytecode if `IGNORE_INVALID_BYTECODE` is set [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:35]().

### Configuration Options
Key preferences affecting processing behavior from `IFernflowerPreferences`:

| Preference | Impact |
| :--- | :--- |
| `DECOMPILE_INNER` | Enables/disables processing of inner classes [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:13](). |
| `REMOVE_BRIDGE` | Removes synthetic bridge methods from the output [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:11](). |
| `USE_METHOD_PARAMETERS` | Uses names from the MethodParameters attribute [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:29](). |
| `MAX_PROCESSING_METHOD` | Sets a time limit (in seconds) for method decompilation [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:46](). |

Sources: [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:97-117](), [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:10-126]()

---

# Page: Control Flow Graph Construction

# Control Flow Graph Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/CodeConstants.java](src/org/jetbrains/java/decompiler/code/CodeConstants.java)
- [src/org/jetbrains/java/decompiler/code/Instruction.java](src/org/jetbrains/java/decompiler/code/Instruction.java)
- [src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java](src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ExceptionRangeCFG.java](src/org/jetbrains/java/decompiler/code/cfg/ExceptionRangeCFG.java)
- [src/org/jetbrains/java/decompiler/main/AssertProcessor.java](src/org/jetbrains/java/decompiler/main/AssertProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java](src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java](src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java](src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorTreeExceptionFilter.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/DominatorTreeExceptionFilter.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java](src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java)
- [src/org/jetbrains/java/decompiler/struct/consts/LinkConstant.java](src/org/jetbrains/java/decompiler/struct/consts/LinkConstant.java)
- [src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java](src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)
- [src/org/jetbrains/java/decompiler/util/InterpreterUtil.java](src/org/jetbrains/java/decompiler/util/InterpreterUtil.java)
- [src/org/jetbrains/java/decompiler/util/StartEndPair.java](src/org/jetbrains/java/decompiler/util/StartEndPair.java)
- [src/org/jetbrains/java/decompiler/util/TextUtil.java](src/org/jetbrains/java/decompiler/util/TextUtil.java)

</details>



This document explains how Fernflower constructs control flow graphs from Java bytecode and transforms them into statement hierarchies for decompilation. The process involves multiple phases: parsing bytecode into basic blocks, building control flow graphs, and converting them into high-level statement representations.

## Overview

Control flow graph construction is the foundation of Fernflower's decompilation process. It transforms raw bytecode instructions into structured representations that can be analyzed and converted back to readable Java source code. The entry point for this process is typically `MethodProcessorRunnable.codeToJava`, which orchestrates the transformation from `InstructionSequence` to a structured `RootStatement`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Bytecode["Raw Bytecode"]
        CFG["Control Flow Graph"]
        Hierarchy["Statement Hierarchy"]
        FlatGraph["SSA Direct Graph"]
    end

    subgraph "Code Entity Space"
        InstructionSequence["InstructionSequence"]
        ControlFlowGraph["ControlFlowGraph"]
        BasicBlock["BasicBlock"]
        Statement["Statement / RootStatement"]
        DirectGraph["DirectGraph"]
        DomHelper["DomHelper"]
    end

    Bytecode -.-> InstructionSequence
    InstructionSequence --> ControlFlowGraph
    ControlFlowGraph --> BasicBlock
    BasicBlock --> DomHelper
    DomHelper --> Statement
    Statement --> DirectGraph
    DirectGraph -.-> FlatGraph
```
Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-103](), [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:45-111]()

## Basic Block Construction

The initial phase converts an `InstructionSequence` into a `ControlFlowGraph` containing `BasicBlock` nodes.

### Control Flow Graph Initialization
The `ControlFlowGraph` constructor takes an `InstructionSequence` and identifies the boundaries of basic blocks. A basic block is a sequence of instructions with exactly one entry point and one exit point.

Key steps in `ControlFlowGraph` construction:
1. **Boundary Identification**: Identifying jump targets and instructions following jumps.
2. **Block Creation**: Grouping instructions into `BasicBlock` objects.
3. **Edge Connection**: Establishing `StatEdge` relationships between blocks based on jump opcodes (e.g., `goto`, `if_icmpne`).
4. **Exception Handling**: Mapping `ExceptionTable` entries to blocks to create exception edges.

Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:102-103](), [src/org/jetbrains/java/decompiler/struct/StructMethod.java:101-103]()

### CFG Refinement and Deobfuscation
Before conversion to statements, the graph undergoes several cleaning passes in `MethodProcessorRunnable`:
- **Dead Code Removal**: `DeadCodeHelper.removeDeadBlocks` eliminates unreachable nodes.
- **JSR Inlining**: For class versions prior to Java 7, `graph.inlineJsr` replaces subroutine calls with inlined code.
- **Exception Deobfuscator**: Handles complex or obfuscated try-catch structures using `ExceptionDeobfuscator`.
- **Block Merging**: `DeadCodeHelper.mergeBasicBlocks` combines sequential blocks that can be represented as a single unit.

Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:106-149]()

## Statement Hierarchy Construction

The second phase converts the `ControlFlowGraph` into a hierarchy of `Statement` objects using `DomHelper`.

### DomHelper and Graph Transformation
The `DomHelper.graphToStatement` method performs the core transformation. It wraps each `BasicBlock` in a `BasicBlockStatement` and establishes the initial `GeneralStatement` or `RootStatement`.

```mermaid
graph TD
    CFG["ControlFlowGraph"] --> |"graphToStatement()"| Stats["VBStyleCollection<Statement, Integer>"]
    Stats --> |"Wrap Blocks"| BBS["BasicBlockStatement"]
    BBS --> |"Analyze Edges"| Edges["StatEdge (BREAK, CONTINUE, REGULAR, EXCEPTION)"]
    Edges --> Root["RootStatement"]
    
    subgraph "DomHelper Logic"
        DomHelper["DomHelper"]
        PostDom["calcPostDominators()"]
        StrongConn["StrongConnectivityHelper"]
    end
    
    Root --> DomHelper
    DomHelper --> PostDom
    PostDom --> StrongConn
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:45-70](), [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:113-118]()

### Statement Type Recognition
Fernflower uses a recursive pattern recognition approach to identify high-level Java constructs. Each statement class provides an `isHead` method to detect if a specific subgraph matches its structure:

- **SwitchStatement**: Detected by `SwitchStatement.isHead` when a basic block ends with a switch instruction.
- **CatchStatement**: Detected by `CatchStatement.isHead` when a block is the target of exception edges.
- **CatchAllStatement**: Specifically handles `finally` blocks where the handler is a `GENERAL` statement type.
- **IfStatement**: Recognizes conditional branching patterns.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:156-172](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:74-148](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:67-100]()

## SSA and Direct Graph Generation

Once the statement hierarchy is built, Fernflower generates a `DirectGraph` to facilitate variable analysis and Static Single Assignment (SSA) form construction.

### Flattening the Hierarchy
The `FlattenStatementsHelper` traverses the `Statement` tree and "flattens" it into a `DirectGraph`. This graph consists of `DirectNode` objects, which are simpler than statements and more suitable for data flow analysis.

### SSA Construction
The `SSAUConstructorSparseEx` class uses the `DirectGraph` to perform variable splitting and versioning.

| Component | Function |
|-----------|----------|
| `SSAUConstructorSparseEx.splitVariables` | Entry point for SSA construction on a `RootStatement`. |
| `DirectGraph` | The flat representation used for version propagation. |
| `SFormsFastMapDirect` | Tracks variable versions at the entry/exit of each node. |
| `VarVersionsGraph` | Stores the resulting version relationships and dependencies. |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:38-86](), [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:120-135]()

## Key Classes Summary

| Class | Responsibility |
|-------|----------------|
| `ControlFlowGraph` | Low-level representation of bytecode blocks and jump/exception edges. |
| `BasicBlock` | A container for a sequence of bytecode instructions. |
| `DomHelper` | Helper for dominator analysis and converting graphs to statements. |
| `Statement` | Base class for all high-level structures (If, Switch, Try, etc.). |
| `StatEdge` | Represents a control flow connection between statements with specific types (e.g., `EdgeType.BREAK`). |
| `RootStatement` | The top-level container for a method's logic. |

Sources: [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:1](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:1](), [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:42]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/EnumProcessor.java](src/org/jetbrains/java/decompiler/main/EnumProcessor.java)
- [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java](src/org/jetbrains/java/decompiler/main/InitializerProcessor.java)
- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java)
- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java)
- [src/org/jetbrains/java/decompiler/main/collectors/ImportCollector.java](src/org/jetbrains/java/decompiler/main/collectors/ImportCollector.java)
- [src/org/jetbrains/java/decompiler/main/collectors/LimitContainer.java](src/org/jetbrains/java/decompiler/main/collectors/LimitContainer.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java](src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statements.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statements.java)

</details>



The code generation phase transforms Fernflower's internal representation of decompiled Java code into readable Java source text. This process occurs after control flow analysis, expression processing, and statement reconstruction have been completed. The generated code includes proper formatting, type information, and optional bytecode-to-source line mappings for debugging purposes.

## Code Generation Pipeline

The code generation pipeline transforms the processed internal representation into formatted Java source code through a hierarchical rendering process:

```mermaid
graph TB
    A["ClassesProcessor.writeClass()"] --> B["ClassWriter.classToJava()"]
    B --> C["Class Definition Generation"]
    B --> D["Field Generation"]  
    B --> E["Method Generation"]
    B --> F["Inner Class Generation"]
    
    C --> G["writeClassDefinition()"]
    D --> H["fieldToJava()"]
    E --> I["methodToJava()"] 
    F --> J["Recursive classToJava()"]
    
    I --> K["Statement.toJava()"]
    K --> L["Exprent.toJava()"]
    
    subgraph "Text Generation Entities"
        M["TextBuffer"]
        N["BytecodeMappingTracer"]
        O["ImportCollector"]
    end
    
    G --> M
    H --> M
    I --> M
    J --> M
    
    K --> N
    L --> N
    
    B --> O
```
Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:236-361](), [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:408-480]()

## ClassWriter - The Main Orchestrator

The `ClassWriter` class serves as the primary orchestrator for code generation, coordinating the conversion of `ClassNode` and `ClassWrapper` objects into Java source code. It handles the structural elements of a Java file, including package declarations, imports (via `ImportCollector`), and class members.

```mermaid
graph TB
    CW["ClassWriter"] --> CD["writeClassDefinition()"]
    CW --> FTJ["fieldToJava()"]
    CW --> MTJ["methodToJava()"]
    CW --> CTJ["classToJava()"]
    CW --> LTJ["classLambdaToJava()"]
    
    subgraph "Class Structure"
        CD --> MOD["appendModifiers()"]
        CD --> ANN["appendAnnotations()"]
        CD --> TP["appendTypeParameters()"]
        CD --> EXT["extends/implements"]
    end
    
    subgraph "Method Logic"
        MTJ --> SIG["Method Signature"]
        MTJ --> BODY["Method Body"]
        SIG --> MSIG["MethodDescriptor.params"]
        BODY --> ROOT["RootStatement.toJava()"]
    end
    
    subgraph "Field Logic"  
        FTJ --> FSIG["Field Signature"]
        FTJ --> INIT["InitializerProcessor.extractInitializers()"]
    end
```
Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:70-100](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:428-572](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:737-1024]()

### Key ClassWriter Methods

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `classToJava()` | Main class generation entry point, handles recursive inner class writing. | [src/org/jetbrains/java/decompiler/main/ClassWriter.java:236-361]() |
| `methodToJava()` | Generates method signatures, parameters, and delegates body rendering to `Statement.toJava()`. | [src/org/jetbrains/java/decompiler/main/ClassWriter.java:737-1024]() |
| `fieldToJava()` | Generates field declarations and integrates initializers extracted by `InitializerProcessor`. | [src/org/jetbrains/java/decompiler/main/ClassWriter.java:574-654]() |
| `classLambdaToJava()` | Specialized rendering for `invokedynamic` targets, generating lambda syntax or anonymous classes. | [src/org/jetbrains/java/decompiler/main/ClassWriter.java:99-180]() |
| `invokeProcessors()` | Runs post-processing steps like `EnumProcessor` and `InitializerProcessor` before writing. | [src/org/jetbrains/java/decompiler/main/ClassWriter.java:77-97]() |

Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:70-1500](), [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java:33-49]()

## Import Management

The `ImportCollector` tracks all class references within a decompiled class to generate a concise list of `import` statements and determine when to use short names versus fully qualified names.

- **Shading Detection**: `getNestedNameInClassContext()` checks if a simple class name is shaded by a field name in the current context [src/org/jetbrains/java/decompiler/main/collectors/ImportCollector.java:94-102]().
- **Short Name Resolution**: `getNestedName()` determines if a class can be imported or if it conflicts with existing names in the current package or `java.lang` [src/org/jetbrains/java/decompiler/main/collectors/ImportCollector.java:108-175]().
- **Serialization**: `writeImports()` appends the collected `import` statements to the `TextBuffer` [src/org/jetbrains/java/decompiler/main/collectors/ImportCollector.java:177-185]().

Sources: [src/org/jetbrains/java/decompiler/main/collectors/ImportCollector.java:22-185]()

## Expression and Statement Rendering

Each element in the `Exprent` and `Statement` hierarchy implements a `toJava()` method. These methods are recursive, building the final string representation from the leaves of the tree up to the root.

### Expression Rendering (`ExprProcessor`)
The `ExprProcessor` provides static utilities for formatting types and handling casts during expression rendering:
- `getCastTypeName()`: Formats a `VarType` for use in a Java cast expression [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:536-545]().
- `UNDEFINED_TYPE_STRING`: Used when type inference fails to resolve a specific type [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:68]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:66-126]()

## TextBuffer and Formatting

The `TextBuffer` class is the primary container for the generated source. It is more than a string builder; it tracks line numbers and manages indentation levels to ensure the output is readable.

- **Indentation**: Controlled by `appendIndent(int level)` [src/org/jetbrains/java/decompiler/util/TextBuffer.java]().
- **Line Tracking**: Every time `appendLineSeparator()` is called, the internal line counter increments, which is vital for the `BytecodeMappingTracer` [src/org/jetbrains/java/decompiler/util/TextBuffer.java]().

Sources: [src/org/jetbrains/java/decompiler/util/TextBuffer.java](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:28-34]()

## Bytecode-to-Source Mapping

Fernflower supports mapping generated source lines back to original bytecode offsets via `BytecodeMappingTracer` and `BytecodeSourceMapper`.

```mermaid
graph LR
    subgraph "Tracer (Method Level)"
        BMT["BytecodeMappingTracer"]
        BMT --> MAP["mapping (Offset -> Line)"]
        BMT --> LNT["StructLineNumberTableAttribute"]
    end
    
    subgraph "Mapper (Class Level)"
        BSM["BytecodeSourceMapper"]
        BSM --> DUMP["dumpMapping()"]
    end
    
    BMT -- "addTracer()" --> BSM
    MAP -- "getOriginalLinesMapping()" --> BSM
```
Sources: [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:15-20](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:18-42]()

- **Tracer**: Used during the `toJava()` calls of statements and expressions to record which bytecode offset generated the current source line [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:36-46]().
- **Mapper**: Collects tracers from all methods in a class and can "dump" a debug mapping file or a `LineNumberTable` for the decompiled code [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:44-97]().
- **Line Number Table**: `getOriginalLinesMapping()` correlates the decompiler's internal mapping with the original `LineNumberTable` attribute from the bytecode [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:78-108]().

Sources: [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:15-109](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:18-117]()

---

# Page: Expression System

# Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssertExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssertExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/IfExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/IfExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/MonitorExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/MonitorExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java)

</details>



The Expression System is the core abstraction layer that represents Java expressions as an internal AST during the decompilation process. It provides a structured hierarchy of expression types that correspond to different Java language constructs, handles type inference and checking, and generates readable Java source code.

For information about statement processing and control flow reconstruction, see [Statement Processing](#4). For details about variable analysis and SSA construction, see [Variable Analysis and SSA](#6).

## Expression Hierarchy

The expression system is built around a polymorphic hierarchy rooted in the abstract `Exprent` class [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:36](). Each expression type corresponds to specific Java language constructs and bytecode patterns.

### Core Expression Types

```mermaid
graph TD
    Exprent["Exprent<br/>Base abstract class"]
    
    Exprent --> ArrayExprent["ArrayExprent<br/>Array access: arr[idx]"]
    Exprent --> AssignmentExprent["AssignmentExprent<br/>Assignments: a = b, a += b"]
    Exprent --> ConstExprent["ConstExprent<br/>Literals: 42, 'hello', null"]
    Exprent --> ExitExprent["ExitExprent<br/>return/throw statements"]
    Exprent --> FieldExprent["FieldExprent<br/>Field access: obj.field"]
    Exprent --> FunctionExprent["FunctionExprent<br/>Operations: +, -, cast, instanceof"]
    Exprent --> InvocationExprent["InvocationExprent<br/>Method calls: obj.method()"]
    Exprent --> NewExprent["NewExprent<br/>Object creation: new Class()"]
    Exprent --> SwitchExprent["SwitchExprent<br/>Switch expressions"]
    Exprent --> VarExprent["VarExprent<br/>Variable references: var"]
    
    InvocationExprent --> |"invocationType"| StaticCall["INVOKE_STATIC"]
    InvocationExprent --> |"invocationType"| VirtualCall["INVOKE_VIRTUAL"]
    InvocationExprent --> |"invocationType"| SpecialCall["INVOKE_SPECIAL"]
    InvocationExprent --> |"invocationType"| InterfaceCall["INVOKE_INTERFACE"]
    InvocationExprent --> |"invocationType"| DynamicCall["INVOKE_DYNAMIC"]
    
    NewExprent --> |"anonymous=true"| AnonymousClass["Anonymous classes"]
    NewExprent --> |"lambda=true"| LambdaExpr["Lambda expressions"]
    NewExprent --> |"arrayDim > 0"| ArrayCreation["Array creation"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:41-55](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:44-48](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:30-40]()

### Base Expression Functionality

The `Exprent` base class provides common functionality shared by all expression types:

| Method | Purpose |
|--------|---------|
| `getExprType()` | Returns the Java type of the expression [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:69]() |
| `getAllExprents()` | Gets child expressions for traversal [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:137]() |
| `copy()` | Creates deep copy of expression tree [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:148]() |
| `toJava()` | Generates Java source code [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:156]() |
| `replaceExprent()` | Replaces child expressions [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:160]() |
| `checkExprTypeBounds()` | Validates type constraints [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:86]() |
| `inferExprType()` | Infers generic types [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:79]() |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:61-160]()

## Expression Processing Pipeline

Expressions flow through multiple processing stages during decompilation, from initial creation from bytecode to final code generation.

### Expression Creation and Processing Flow

```mermaid
graph LR
    Bytecode["Java Bytecode<br/>Instructions"] --> ExprProcessor["ExprProcessor<br/>Expression builder"]
    
    ExprProcessor --> Stack["Expression Stack<br/>ListStack&lt;Exprent&gt;"]
    Stack --> Creation["Expression Creation<br/>Constructor calls"]
    
    Creation --> InvocationExprent_new["new InvocationExprent()"]
    Creation --> ConstExprent_new["new ConstExprent()"]
    Creation --> VarExprent_new["new VarExprent()"]
    Creation --> FunctionExprent_new["new FunctionExprent()"]
    
    InvocationExprent_new --> Processing["Expression Processing"]
    ConstExprent_new --> Processing
    VarExprent_new --> Processing
    FunctionExprent_new --> Processing
    
    Processing --> TypeInference["Type Inference<br/>inferExprType()"]
    Processing --> TypeChecking["Type Checking<br/>checkExprTypeBounds()"]
    Processing --> Optimization["Expression Optimization"]
    
    TypeInference --> CodeGen["Code Generation<br/>toJava()"]
    TypeChecking --> CodeGen
    Optimization --> CodeGen
    
    CodeGen --> JavaSource["Java Source Code<br/>TextBuffer"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:74-78](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:79-88]()

## Type System Integration

The expression system integrates deeply with Java's type system, handling primitive types, objects, arrays, and generics.

### Type Inference and Checking

```mermaid
graph TD
    upperBound["VarType upperBound<br/>Context type constraint"]
    
    upperBound --> inferExprType["inferExprType(VarType upperBound)<br/>Infers generic types"]
    
    inferExprType --> InvocationInfer["InvocationExprent<br/>Method signature matching"]
    inferExprType --> NewInfer["NewExprent<br/>Constructor signature"]
    inferExprType --> VarInfer["VarExprent<br/>LVT signature lookup"]
    inferExprType --> FieldInfer["FieldExprent<br/>Field signature"]
    
    InvocationInfer --> GenericResolution["Generic Type Resolution<br/>Map&lt;VarType, VarType&gt;"]
    NewInfer --> GenericResolution
    VarInfer --> LVTLookup["Local Variable Table<br/>Signature resolution"]
    FieldInfer --> FieldSig["Field Signature<br/>Generic field types"]
    
    GenericResolution --> TypeBounds["checkExprTypeBounds()<br/>Type constraint validation"]
    LVTLookup --> TypeBounds
    FieldSig --> TypeBounds
    
    TypeBounds --> CheckTypesResult["CheckTypesResult<br/>Min/max type constraints"]
    
    CheckTypesResult --> VarProcessor["VarProcessor<br/>Variable type assignment"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:79-88](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:181-190](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:90-103](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:73-86](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java:67-82]()

### Generic Type Handling

The system handles Java generics through specialized processing in expressions that can have generic types:

| Expression Type | Generic Handling |
|----------------|------------------|
| `InvocationExprent` | Method signature matching with type parameter inference [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:181-190]() |
| `NewExprent` | Constructor generics and class type parameters [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:90-103]() |
| `VarExprent` | Local variable table signature parsing [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:154-161]() |
| `FieldExprent` | Field signature generic type resolution [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java:79-82]() |

For details, see [Expression Types](#3.1).

## Code Generation

Each expression type implements `toJava()` to generate readable Java source code with proper precedence, casting, and formatting.

### Code Generation Architecture

```mermaid
graph TD
    toJava["toJava(int indent, BytecodeMappingTracer tracer)<br/>Main generation method"]
    
    toJava --> Precedence["getPrecedence()<br/>Operator precedence"]
    toJava --> Casting["wrapInCast()<br/>Type casting logic"]
    toJava --> TextBuffer["TextBuffer<br/>Output accumulator"]
    
    Precedence --> ParenWrap["Parentheses Wrapping<br/>Based on precedence"]
    Casting --> TypeCast["Type Cast Generation<br/>(Type)expression"]
    
    ParenWrap --> SpecificGen["Expression-Specific Generation"]
    TypeCast --> SpecificGen
    TextBuffer --> SpecificGen
    
    SpecificGen --> InvocationGen["InvocationExprent.toJava()<br/>obj.method(args)"]
    SpecificGen --> ConstGen["ConstExprent.toJava()<br/>Literal formatting"]
    SpecificGen --> FunctionGen["FunctionExprent.toJava()<br/>Operator formatting"]
    SpecificGen --> VarGen["VarExprent.toJava()<br/>Variable names"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:156]()

### Precedence and Parentheses Management

The system uses operator precedence to minimize unnecessary parentheses in generated code:

| Precedence Level | Operators | Expression Types |
|-----------------|-----------|------------------|
| 0 | Primary expressions | `VarExprent`, `FieldExprent`, array access |
| 1 | Unary operators, casts | `FunctionExprent` (unary), `NewExprent` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:165]() |
| 2-3 | Multiplicative, additive | `FunctionExprent` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:138-142]() |
| 4-12 | Shift, relational, logical | `FunctionExprent` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:147-189]() |
| 13 | Assignment | `AssignmentExprent` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:93]() |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:138-190](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:93-95]()

## Advanced Expression Features

### Method Invocation and Dynamic Support
`InvocationExprent` supports standard calls as well as `INVOKE_DYNAMIC` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:89](). It manages parameter lists, instance mapping for virtual calls, and inferred types based on descriptors [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:107-136]().

### Constant Expression Optimization
`ConstExprent` provides sophisticated constant formatting, including character escapes [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:48-56]() and recognition of mathematical constants like `Math.PI` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:65-117]().

### Anonymous Class and Lambda Support
`NewExprent` handles modern Java constructs such as anonymous classes and lambdas by checking the `ClassNode` type from the `DecompilerContext` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:55-63]().

For details on how expressions are simplified and transformed, see [Expression Processing](#3.2).

---

# Page: Expression Types

# Expression Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/modules/decompiler/PatternHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/PatternHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssertExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssertExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/IfExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/IfExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/MonitorExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/MonitorExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/RecordVarExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/RecordVarExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java)

</details>



This document details the expression type system in Fernflower, which represents Java expressions during the decompilation process. These expression objects form the intermediate representation between bytecode instructions and generated Java source code.

For information about expression processing and transformation, see [Expression Processing](#3.2). For statement processing, see [Statement Processing](#4).

## Expression Hierarchy

The expression system is built around an abstract base class `Exprent` with concrete implementations for each type of Java expression. All expressions support type inference, code generation, and bytecode mapping.

### Expression Type Constants

```mermaid
graph TD
    Exprent["Exprent (Base Class)"] --> Constants["Expression Type Constants"]
    Constants --> EXPRENT_ARRAY["EXPRENT_ARRAY = 1"]
    Constants --> EXPRENT_ASSIGNMENT["EXPRENT_ASSIGNMENT = 2"] 
    Constants --> EXPRENT_CONST["EXPRENT_CONST = 3"]
    Constants --> EXPRENT_EXIT["EXPRENT_EXIT = 4"]
    Constants --> EXPRENT_FIELD["EXPRENT_FIELD = 5"]
    Constants --> EXPRENT_FUNCTION["EXPRENT_FUNCTION = 6"]
    Constants --> EXPRENT_IF["EXPRENT_IF = 7"]
    Constants --> EXPRENT_INVOCATION["EXPRENT_INVOCATION = 8"]
    Constants --> EXPRENT_MONITOR["EXPRENT_MONITOR = 9"]
    Constants --> EXPRENT_NEW["EXPRENT_NEW = 10"]
    Constants --> EXPRENT_SWITCH["EXPRENT_SWITCH = 11"]
    Constants --> EXPRENT_VAR["EXPRENT_VAR = 12"]
    Constants --> EXPRENT_ANNOTATION["EXPRENT_ANNOTATION = 13"]
    Constants --> EXPRENT_ASSERT["EXPRENT_ASSERT = 14"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:41-54]()

### Core Expression Classes

```mermaid
graph TD
    Exprent["Exprent"] --> ArrayExprent["ArrayExprent<br/>Array element access"]
    Exprent --> AssignmentExprent["AssignmentExprent<br/>Variable assignments"]
    Exprent --> ConstExprent["ConstExprent<br/>Literal constants"]
    Exprent --> ExitExprent["ExitExprent<br/>Return/throw statements"]
    Exprent --> FieldExprent["FieldExprent<br/>Field access"]
    Exprent --> FunctionExprent["FunctionExprent<br/>Operations & casts"]
    Exprent --> InvocationExprent["InvocationExprent<br/>Method calls"]
    Exprent --> NewExprent["NewExprent<br/>Object creation"]
    Exprent --> SwitchExprent["SwitchExprent<br/>Switch expressions"]
    Exprent --> VarExprent["VarExprent<br/>Variable references"]
    
    ArrayExprent --> array["array: Exprent"]
    ArrayExprent --> index["index: Exprent"]
    
    InvocationExprent --> name["name: String"]
    InvocationExprent --> className["className: String"]
    InvocationExprent --> parameters["parameters: List<Exprent>"]
    InvocationExprent --> instance["instance: Exprent"]
    
    ConstExprent --> constType["constType: VarType"]
    ConstExprent --> value["value: Object"]
    
    VarExprent --> varindex["index: int"]
    VarExprent --> varType["varType: VarType"]
    VarExprent --> processor["processor: VarProcessor"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:43-69](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:40-53](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:31-137]()

## Primary Expression Types

### InvocationExprent - Method Calls

`InvocationExprent` handles all forms of method invocation including static calls, instance calls, constructors, and dynamic calls (lambdas).

| Invocation Type | Constant | Description |
|----------------|----------|-------------|
| Special | `INVOKE_SPECIAL` | Constructor/super calls |
| Virtual | `INVOKE_VIRTUAL` | Instance method calls |
| Static | `INVOKE_STATIC` | Static method calls |
| Interface | `INVOKE_INTERFACE` | Interface method calls |
| Dynamic | `INVOKE_DYNAMIC` | Lambda expressions and dynamic calls |

Key features:
- **Boxing/Unboxing Detection**: Automatically detects and can eliminate unnecessary boxing calls [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:59-59]().
- **Constructor Identification**: Distinguishes between general methods, `<init>` (`TYPE_INIT`), and `<clinit>` (`TYPE_CLINIT`) [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:50-52]().
- **Lambda Support**: Uses `INVOKE_DYNAMIC` to reconstruct lambda expressions, generating dummy class names and lambda suffixes [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:89-94]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:44-52](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:74-139]()

### NewExprent - Object Creation

`NewExprent` represents object instantiation, including arrays, anonymous classes, and lambda expressions.

```mermaid
graph TD
    NewExprent["NewExprent"] --> ObjectCreation["Object Creation"]
    NewExprent --> ArrayCreation["Array Creation"]
    NewExprent --> AnonymousClass["Anonymous Classes"]
    NewExprent --> LambdaExpr["Lambda Expressions"]
    
    ObjectCreation --> constructor["constructor: InvocationExprent"]
    ObjectCreation --> newType["newType: VarType"]
    
    ArrayCreation --> lstDims["lstDims: List<Exprent>"]
    ArrayCreation --> lstArrayElements["lstArrayElements: List<Exprent>"]
    ArrayCreation --> directArrayInit["directArrayInit: boolean"]
    
    AnonymousClass --> anonymous["anonymous: boolean"]
    LambdaExpr --> lambda["lambda: boolean"]
    LambdaExpr --> methodReference["methodReference: boolean"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:30-42](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:52-63]()

### ConstExprent - Literal Constants

`ConstExprent` handles all literal values with sophisticated constant optimization and representation.

**Supported Constant Types**:
- Primitive types: `boolean`, `byte`, `short`, `int`, `long`, `float`, `double`, `char`
- Object types: `String`, `Class` literals
- Special values: `null`, `NaN`, infinity values

**Special Constant Handling**:
- **Math Constants**: Recognizes `Math.PI` and `Math.E` derivatives [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:65-122]().
- **Extreme Values**: Uses field references for `Integer.MAX_VALUE`, `Long.MIN_VALUE`, etc. [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:124-131]().
- **Character Escapes**: Proper escaping for special characters like `\n`, `\t`, `\r` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:48-56]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:31-137]()

### VarExprent - Variable References

`VarExprent` represents variable references with support for local variable table information and type inference.

Key properties:
- **Index and Version**: Identification using `VarVersion` (index and version pair) [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:142-148]().
- **Local Variable Table**: Integration with `StructLocalVariableTableAttribute` for debug names [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:151-163]().
- **Type Inference**: Dynamic type resolution via `inferExprType` using LVT signatures [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:73-86]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:40-66]()

### FunctionExprent - Operations

`FunctionExprent` handles arithmetic, logical, comparison, and cast operations.

| Category | Type Constants (Examples) | Operator |
|----------|---------------------------|----------|
| Arithmetic | `FUNCTION_ADD`, `FUNCTION_SUB` | `+`, `-` |
| Logical | `FUNCTION_AND`, `FUNCTION_OR` | `&`, `\|` |
| Bitwise | `FUNCTION_SHL`, `FUNCTION_SHR` | `<<`, `>>` |
| Casts | `FUNCTION_CAST` | `(Type)` |
| Comparison | `FUNCTION_EQ`, `FUNCTION_LT` | `==`, `<` |
| Special | `FUNCTION_INSTANCEOF`, `FUNCTION_ARRAY_LENGTH` | `instanceof`, `.length` |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:31-95](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:115-136]()

### AssignmentExprent - Assignments

`AssignmentExprent` represents the assignment of a right-hand side expression to a left-hand side expression.

- **Compound Assignments**: Supports `+=`, `-=`, `*=`, etc., mapped via `condType` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:24-36]().
- **Hidden Field Logic**: Can detect and suppress assignments to hidden fields in class wrappers [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:104-123]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:20-48]()

### ExitExprent - Return and Throw

`ExitExprent` manages method termination via `return` or `throw`.

- **Types**: `EXIT_RETURN` (0) and `EXIT_THROW` (1) [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java:26-27]().
- **Exception Handling**: Integrates with `StructExceptionsAttribute` to verify thrown exceptions against the method signature [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java:92-106]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java:24-42]()

### AnnotationExprent - Annotations

`AnnotationExprent` represents Java annotations applied to classes, methods, or fields.

- **Styles**: `ANNOTATION_NORMAL`, `ANNOTATION_MARKER` (no params), and `ANNOTATION_SINGLE_ELEMENT` (param named "value") [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java:15-17]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java:14-28](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java:83-93]()

## Type System Integration

### Type Inference Flow

```mermaid
graph LR
    Bytecode["Bytecode Instructions"] --> CreateExpr["Expression Creation"]
    CreateExpr --> InitialType["Initial Type Assignment"]
    InitialType --> TypeInference["Type Inference"]
    TypeInference --> TypeChecking["Type Bounds Checking"]
    TypeChecking --> CodeGen["Java Code Generation"]
    
    TypeInference --> getExprType["getExprType()"]
    TypeInference --> inferExprType["inferExprType(upperBound)"]
    TypeChecking --> checkExprTypeBounds["checkExprTypeBounds()"]
    CodeGen --> toJava["toJava(indent, tracer)"]
```

**Core Type Methods**:
- `getExprType()`: Returns the current expression type [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:69-71]().
- `inferExprType(VarType upperBound)`: Performs type inference with constraints [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:79-80]().
- `checkExprTypeBounds()`: Validates type compatibility and generates type constraints [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:86-88]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:69-88]()

## Expression Processing Pipeline

### Bytecode to Expression Conversion

```mermaid
graph TD
    BytecodeInstr["Bytecode Instructions"] --> ExprCreation["Expression Creation"]
    ExprCreation --> InvocCreation["InvocationExprent.new()"]
    ExprCreation --> ConstCreation["ConstExprent.new()"]
    ExprCreation --> VarCreation["VarExprent.new()"]
    ExprCreation --> FuncCreation["FunctionExprent.new()"]
    
    ExprCreation --> InitialState["Initial Expression State"]
    InitialState --> TypeInference["Type Inference Pass"]
    TypeInference --> Optimization["Expression Optimization"]
    Optimization --> CodeGeneration["Code Generation"]
    
    CodeGeneration --> toJavaMethod["toJava() calls"]
    toJavaMethod --> JavaSource["Generated Java Source"]
```

**Key Processing Methods**:
- `copy()`: Creates deep copies for transformation [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:148-150]().
- `replaceExprent(old, new)`: Substitutes sub-expressions [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:160-160]().
- `getAllExprents()`: Traverses expression trees [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:137-141]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:137-160]()

## Bytecode Integration

### Bytecode Mapping

Each expression maintains bytecode offset information for debugging and source mapping.

- **Offset Tracking**: Uses a `BitSet` to store offsets of bytecode instructions decompiled into the expression [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:58-58]().
- **Range Filling**: `fillBytecodeRange(BitSet values)` allows gathering all offsets from a sub-tree of expressions [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:172-175]().
- **Mapping Tracer**: `toJava` methods utilize `BytecodeMappingTracer` to associate generated source lines with original offsets [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:156-158]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:58-58](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:162-175]()

---

# Page: Expression Processing

# Expression Processing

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
- [src/org/jetbrains/java/decompiler/modules/decompiler/ClasspathHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ClasspathHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/PPandMMHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/PPandMMHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/IrreducibleCFGDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/IrreducibleCFGDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/gen/VarType.java](src/org/jetbrains/java/decompiler/struct/gen/VarType.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)

</details>



Expression processing is a core phase of the Fernflower decompilation pipeline that converts bytecode instructions into structured expression trees and transforms them into readable Java source code. This phase occurs after control flow graph construction and statement processing, operating on individual expressions within statement blocks.

For information about statement-level processing and control flow reconstruction, see [Statement Processing](4.1). For details about the overall decompilation pipeline, see [Core Decompilation Pipeline](2).

## Expression Type Hierarchy

Fernflower represents all Java expressions through a unified type hierarchy rooted in the `Exprent` abstract class. Each expression type corresponds to a specific Java language construct or bytecode operation.

### Core Expression Types

```mermaid
graph TD
    Exprent["Exprent<br/>(Base Class)"]
    
    Exprent --> VarExprent["VarExprent<br/>(Variables)"]
    Exprent --> ConstExprent["ConstExprent<br/>(Constants)"]
    Exprent --> InvocationExprent["InvocationExprent<br/>(Method Calls)"]
    Exprent --> NewExprent["NewExprent<br/>(Object Creation)"]
    Exprent --> FieldExprent["FieldExprent<br/>(Field Access)"]
    Exprent --> AssignmentExprent["AssignmentExprent<br/>(Assignments)"]
    Exprent --> FunctionExprent["FunctionExprent<br/>(Operations)"]
    Exprent --> ArrayExprent["ArrayExprent<br/>(Array Access)"]
    Exprent --> SwitchExprent["SwitchExprent<br/>(Switch Values)"]
    Exprent --> ExitExprent["ExitExprent<br/>(Return/Throw)"]
    Exprent --> MonitorExprent["MonitorExprent<br/>(Synchronization)"]
```

Each expression type implements key methods for processing:
- `getExprType()` - Returns the Java type of the expression.
- `toJava()` - Generates Java source code.
- `inferExprType()` - Performs type inference.
- `copy()` - Creates deep copies for transformations.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:28-186](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:40](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:37]()

## Expression Processing Pipeline

The expression processing pipeline transforms bytecode instructions into expression trees through several phases coordinated by the `ExprProcessor` class and executed within `MethodProcessorRunnable`.

### Processing Flow

```mermaid
graph TD
    CFG["ControlFlowGraph<br/>(from StructMethod)"] --> ExprProcessor["ExprProcessor.processStatement()"]
    
    ExprProcessor --> FlattenHelper["FlattenStatementsHelper<br/>(builds DirectGraph)"]
    FlattenHelper --> DirectGraph["DirectGraph<br/>(flattened statements)"]
    
    DirectGraph --> BlockProcessing["processBlock()<br/>(per BasicBlock)"]
    BlockProcessing --> InstructionLoop["Instruction Loop<br/>(bytecode → expressions)"]
    
    InstructionLoop --> ExprStack["ExpressionStack<br/>(operand stack simulation)"]
    InstructionLoop --> ExprList["List<Exprent><br/>(statement expressions)"]
    
    ExprStack --> pushEx["pushEx()<br/>(stack operations)"]
    
    ExprList --> Simplify["SimplifyExprentsHelper<br/>(simplification)"]
    Simplify --> Secondary["SecondaryFunctionsHelper<br/>(compound ops)"]
    Secondary --> PPMM["PPandMMHelper<br/>(++ and --)"]
```

### Bytecode to Expression Conversion

The conversion occurs primarily in `ExprProcessor.processBlock`. It maps bytecode instructions to expression objects:

- **Stack Operations**: Instructions like `aload`, `istore` create `VarExprent` objects and manage an `ExpressionStack` that simulates the JVM operand stack. [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:265-612]()
- **Method Calls**: `invokevirtual`, `invokestatic`, etc., create `InvocationExprent` objects with parameter lists populated from the expression stack. [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:37]()
- **Object Creation**: `new`, `anewarray` instructions create `NewExprent` objects. [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:20]()
- **Field Access**: `getfield`, `putfield` create `FieldExprent` objects, with assignments wrapped in `AssignmentExprent`. [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java:15]()

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java:116-218](), [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-150]()

## Simplification and Transformation

Once raw expressions are generated, Fernflower applies a series of helpers to transform low-level patterns into high-level Java constructs.

### SimplifyExprentsHelper
This helper performs structural simplifications on expression lists within statements. It handles:
- **Constructor Inlining**: Merges `new` and `<init>` calls into a single `NewExprent`. [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java:151-156]()
- **Array Initializers**: Detects sequences of `newarray` followed by index assignments and converts them into `{val1, val2}` style initializers. [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java:168-182]()
- **Monitor Removal**: Removes `monitorexit` instructions that are part of standard `synchronized` blocks. [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java:131-136]()

### SecondaryFunctionsHelper
Focuses on identifying complex expressions that are represented as multiple instructions in bytecode:
- **Boolean Negation**: Propagates `!` operators and applies De Morgan's laws. [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java:150-157]()
- **Ternary Operators**: Reconstructs `cond ? a : b` from conditional branches. [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java:132]()
- **Compound Assignments**: Converts `x = x + y` into `x += y`. [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java:133]()

### PPandMMHelper
Specifically targets increment and decrement operations (`++` and `--`). It looks for assignment patterns like `x = x + 1` and transforms them into `x++` or `++x` depending on whether the result is used.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/PPandMMHelper.java:30-40](), [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java:26-48](), [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java:41-73]()

## Type Inference and SSA

Fernflower uses Static Single Assignment (SSA) form to track variable versions and infer types accurately.

### SSA and Variable Processing
The `SSAUConstructorSparseEx` class builds a versioned graph of variables. This allows the decompiler to:
- Distinguish between different usages of the same local variable slot. [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:38-81]()
- Propagate types from method signatures and field descriptors back to local variables.
- Identify "phantom" nodes for increment/decrement operations. [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:63-67]()

### Generic Type Resolution
The system handles complex generic signatures by remapping types through `GenericMain` and `GenericType`. This ensures that decompiled code retains type parameters for collections and other generic classes.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:115-150](), [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java:16](), [src/org/jetbrains/java/decompiler/struct/gen/VarType.java:14]()

## Integration with Statement Processing

Expression processing is not isolated; it interacts with the statement hierarchy to ensure correct control flow representation.

| Class | Role in Expression Processing |
|-------|-------------------------------|
| `MethodProcessorRunnable` | Orchestrates the pipeline: CFG -> SSA -> Expression Processing -> Statement Structuring. |
| `ClassWrapper` | Manages the context for a class, including field initializers and method wrappers. |
| `DecompilerContext` | Provides thread-local access to the current `VarProcessor` and `CounterContainer`. |
| `ExceptionDeobfuscator` | Cleans up stack-related instructions (like `pop`) in exception handlers before expression conversion. |

Sources: [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-120](), [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:40-60](), [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:20-40](), [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java:51-71]()

---

# Page: Statement Processing

# Statement Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java](src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java)
- [src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java](src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java)
- [src/org/jetbrains/java/decompiler/util/InterpreterUtil.java](src/org/jetbrains/java/decompiler/util/InterpreterUtil.java)

</details>



Statement processing is responsible for reconstructing Java control flow structures (if statements, loops, try-catch blocks, switch statements, etc.) from analyzed bytecode control flow graphs. This system transforms the low-level control flow representation into a high-level statement hierarchy suitable for conversion back to readable Java source code.

For details on specific statement implementations, see [Statement Types](#4.1). For the algorithms used to simplify complex control flow, see [Control Flow Transformation](#4.2).

## Statement Hierarchy

The decompiler uses a comprehensive statement hierarchy where all structures inherit from the base `Statement` class. Each structure is identified by a `StatementType` and managed through specialized subclasses.

### Core Statement Types

```mermaid
graph TD
    Statement["Statement (Base Class)"] --> BasicBlockStatement["BasicBlockStatement"]
    Statement --> IfStatement["IfStatement"]  
    Statement --> SwitchStatement["SwitchStatement"]
    Statement --> DoStatement["DoStatement (Loops)"]
    Statement --> CatchStatement["CatchStatement (try-catch)"]
    Statement --> CatchAllStatement["CatchAllStatement (finally)"]
    Statement --> SynchronizedStatement["SynchronizedStatement"]
    Statement --> SequenceStatement["SequenceStatement"]
    Statement --> GeneralStatement["GeneralStatement"]
    Statement --> RootStatement["RootStatement"]
    
    DoStatement --> LoopTypes["LoopType: DO, DO_WHILE, WHILE, FOR"]
    IfStatement --> IfTypes["iftype: IFTYPE_IF, IFTYPE_IFELSE"]
    CatchStatement --> CatchTypes["CatchStatementType: NORMAL, RESOURCES"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:1-50](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:18-25](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:22-27](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:25-28]()

### Statement Identification Pattern

Each statement type implements a static `isHead()` method. This method performs structural analysis on a candidate `Statement` (usually a `BasicBlockStatement`) to determine if it can form the head of a more complex structure.

| Statement Type | Recognition Criteria |
|----------------|---------------------|
| `IfStatement` | Head is a `BASIC_BLOCK` ending in an `IF` opcode [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:161-164]() |
| `SwitchStatement` | Head is a `BASIC_BLOCK` ending in a `SWITCH` opcode [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:156-157]() |
| `CatchStatement` | Head has unique predecessor exceptions and valid handlers [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:74-80]() |
| `CatchAllStatement` | Head has exactly one unique exception handler (typically `finally`) [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:67-75]() |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:161-190](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:156-172](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:74-148](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:67-100]()

## Control Flow Graph Conversion

The transition from raw `BasicBlock` objects to a `Statement` hierarchy is managed by `DomHelper`. It converts a `ControlFlowGraph` into a `RootStatement` containing a nested tree of statements.

### CFG to Statement Mapping

```mermaid
graph LR
    subgraph "Code Entity Space (CFG)"
        BB["BasicBlock"]
        CFG["ControlFlowGraph"]
    </subgraph>

    subgraph "Natural Language Space (Statements)"
        BBS["BasicBlockStatement"]
        RS["RootStatement"]
        GS["GeneralStatement"]
    end

    BB -- "wrapped by" --> BBS
    CFG -- "graphToStatement()" --> RS
    BBS -- "contained in" --> GS
    GS -- "contained in" --> RS
```

The process involves:
1. Creating `BasicBlockStatement` instances for every `BasicBlock` in the graph [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:47-52]().
2. Connecting statements via `StatEdge` objects based on the original graph successors [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:71-95]().
3. Handling exception edges by mapping them to handler statements [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:98-106]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:45-111]()

## Analysis and Transformation

Once the initial hierarchy is built, Fernflower applies several passes to simplify the graph into high-level Java constructs.

### Dominance Analysis
`DomHelper` calculates post-dominators to identify where branches merge, which is critical for determining the scope of `if` and `try` blocks [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:113-185](). `FastExtendedPostdominanceHelper` provides more advanced analysis for complex irreducible graphs [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java:24-76]().

### Label Management
`LabelHelper` identifies where explicit labels and `break`/`continue` statements are required. It "lowers" closures and identifies edges that cannot be represented by standard block nesting [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:29-51]().

### Variable and Type Analysis
`VarTypeProcessor` traverses the statement tree to calculate variable types, specifically handling variables introduced in `catch` and `finally` blocks [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:41-86]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:113-185](), [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:26-51](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:66-86]()

## Java Code Generation

The final stage of statement processing is the conversion to Java source code via the `toJava()` method implemented by every `Statement` subclass.

### Code Generation Workflow

```mermaid
graph TD
    ToJVM["Statement.toJava()"]
    ToJVM --> Defs["ExprProcessor.listToJava(varDefinitions)"]
    ToJVM --> Head["Output Header (e.g., 'if (cond) {')"]
    ToJVM --> Body["ExprProcessor.jmpWrapper(body)"]
    ToJVM --> Tail["Output Footer (e.g., '}')"]

    subgraph "Helper Classes"
        EP["ExprProcessor"]
        BMT["BytecodeMappingTracer"]
    end

    Body -- "uses" --> EP
    ToJVM -- "tracks lines with" --> BMT
```

Key features of code generation:
- **Nesting**: `ExprProcessor.jmpWrapper` is used to recursively generate code for nested statements while handling indentation [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:230]().
- **Line Mapping**: `BytecodeMappingTracer` tracks the relationship between original bytecode offsets and generated source lines [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:187-191]().
- **Simplification**: Helpers like `ConcatenationHelper` are called during or before generation to simplify complex expressions (like string concatenation) back into readable forms [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:31-44]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:193-232](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:151-199](), [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:31-44]()

---

# Page: Statement Types

# Statement Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/ExceptionTable.java](src/org/jetbrains/java/decompiler/code/ExceptionTable.java)
- [src/org/jetbrains/java/decompiler/code/FullInstructionSequence.java](src/org/jetbrains/java/decompiler/code/FullInstructionSequence.java)
- [src/org/jetbrains/java/decompiler/code/SimpleInstructionSequence.java](src/org/jetbrains/java/decompiler/code/SimpleInstructionSequence.java)
- [src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java](src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java)
- [src/org/jetbrains/java/decompiler/main/EnumProcessor.java](src/org/jetbrains/java/decompiler/main/EnumProcessor.java)
- [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java](src/org/jetbrains/java/decompiler/main/InitializerProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ExpressionStack.java](src/org/jetbrains/java/decompiler/modules/decompiler/ExpressionStack.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/PrimitiveExpressionList.java](src/org/jetbrains/java/decompiler/modules/decompiler/PrimitiveExpressionList.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statements.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statements.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java)
- [src/org/jetbrains/java/decompiler/struct/gen/DataPoint.java](src/org/jetbrains/java/decompiler/struct/gen/DataPoint.java)
- [src/org/jetbrains/java/decompiler/util/ListStack.java](src/org/jetbrains/java/decompiler/util/ListStack.java)

</details>



This document covers the different types of statements in the Fernflower decompiler and their role in reconstructing Java control flow structures from bytecode. Statement types represent various control flow constructs like loops, conditionals, exception handling, and basic blocks.

## Statement Type Hierarchy

The Fernflower decompiler uses a hierarchy of statement types to represent different Java language constructs during the decompilation process. All statement types inherit from the base `Statement` class and are categorized by their `StatementType` enumeration [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java]().

### Statement Type Classification

```mermaid
graph TD
    Statement["Statement (base class)"]
    BasicBlockStatement["BasicBlockStatement"]
    SequenceStatement["SequenceStatement"] 
    IfStatement["IfStatement"]
    SwitchStatement["SwitchStatement"]
    DoStatement["DoStatement"]
    CatchStatement["CatchStatement"]
    CatchAllStatement["CatchAllStatement"]
    SynchronizedStatement["SynchronizedStatement"]
    GeneralStatement["GeneralStatement"]
    RootStatement["RootStatement"]
    
    Statement --> BasicBlockStatement
    Statement --> SequenceStatement
    Statement --> IfStatement
    Statement --> SwitchStatement
    Statement --> DoStatement
    Statement --> CatchStatement
    Statement --> CatchAllStatement
    Statement --> SynchronizedStatement
    Statement --> GeneralStatement
    Statement --> RootStatement
    
    BasicBlockStatement -.-> BASIC_BLOCK["StatementType.BASIC_BLOCK"]
    SequenceStatement -.-> SEQUENCE["StatementType.SEQUENCE"]
    IfStatement -.-> IF["StatementType.IF"]
    SwitchStatement -.-> SWITCH["StatementType.SWITCH"]
    DoStatement -.-> DO["StatementType.DO"]
    CatchStatement -.-> TRY_CATCH["StatementType.TRY_CATCH"]
    CatchAllStatement -.-> CATCH_ALL["StatementType.CATCH_ALL"]
    SynchronizedStatement -.-> SYNCHRONIZED["StatementType.SYNCHRONIZED"]
    GeneralStatement -.-> GENERAL["StatementType.GENERAL"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:1-20](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java:16-21](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:22-48](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:18-26]()

## Core Statement Types

### BasicBlockStatement

`BasicBlockStatement` represents the fundamental unit of execution - a sequence of instructions with no internal control flow jumps. It wraps a `BasicBlock` from the control flow graph [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java:17-19]().

The constructor analyzes the last instruction to set the `lastBasicType`, which helps the structuring engine identify potential heads for higher-level statements [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java:28-36]():
- `GROUP_JUMP` instructions (except `goto`) → `StatementType.IF` [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java:30-32]()
- `GROUP_SWITCH` instructions → `StatementType.SWITCH` [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java:33-35]()

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java:16-78]()

### SequenceStatement  

`SequenceStatement` represents a sequence of statements that execute in order without complex control flow. It is typically formed by merging two adjacent statements where the first flows directly into the second [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java:39-51]().

**Detection Logic**: The `isHead2Block()` method identifies sequences by finding statements with:
- Exactly one `REGULAR` outgoing edge [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java:66-71]()
- Target statement has exactly one `REGULAR` incoming edge and is not a monitor entry [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java:74-75]()
- Both statements pass exception validation via `DecHelper.checkStatementExceptions()` [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java:78-80]()

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java:58-86](), [src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java:18-59]()

### IfStatement

`IfStatement` handles conditional branching with support for both `if` and `if-else` constructs [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:24-27]().

| If Type | Constant | Description |
|---------|----------|-------------|
| Simple If | `IFTYPE_IF` (0) | Single conditional branch |
| If-Else | `IFTYPE_IFELSE` (1) | Conditional with alternative branch |

**Key Components**:
- `headexprent`: Contains the `IfExprent` condition [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:41]()
- `ifstat`: Statement for the "then" branch [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:33]()
- `elsestat`: Statement for the "else" branch [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:34]()

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:22-154]()

### SwitchStatement

`SwitchStatement` represents switch constructs. It manages the mapping between bytecode switch targets and Java case blocks [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:40-49]().

**Core Structure**:
- `caseStatements`: List of statements for each case block [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:41]()
- `caseValues`: List of constant values (or null for `default`) associated with each block [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:43]()
- `guards`: Pattern guards for switch cases (Java 14+) [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:44]()

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:40-81]()

### DoStatement

`DoStatement` handles all loop constructs. The specific Java loop type is determined by the `loopType` field [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:18-31]().

```mermaid
graph LR
    subgraph "DoStatement.LoopType"
        DO["DO (while true)"]
        WHILE["WHILE"]
        DO_WHILE["DO_WHILE"]
        FOR["FOR"]
        FOREACH["FOREACH"]
    end
```

**Expression Components**:
- `initExprent`: Loop initialization (for/foreach) [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:19]()
- `conditionExprent`: Loop condition (while/for) [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:20]()
- `incExprent`: Loop increment (for) or iteration variable (foreach) [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:21]()

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:18-31](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:69-122]()

## Exception Handling Statements

### CatchStatement

`CatchStatement` represents try-catch blocks with support for multi-catch and try-with-resources [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:25-34]().

**Components**:
- `exctstrings`: List of exception type names for each catch block [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:30]()
- `vars`: `VarExprent` objects representing the exception variables in catch clauses [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:31]()
- `resources`: Resource expressions for try-with-resources [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:32]()

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:25-68]()

### CatchAllStatement

`CatchAllStatement` handles blocks that must execute regardless of how the try block exits, primarily used for `finally` and `synchronized` cleanup [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:21-30]().

**Key Properties**:
- `handler`: The statement representing the finally/cleanup block [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:23]()
- `isFinally`: Boolean flag indicating if this is a Java `finally` block [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:25]()
- `monitor`: Used for tracking monitor variables in synchronized blocks [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:27]()

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:21-60]()

### SynchronizedStatement

`SynchronizedStatement` represents explicit `synchronized(obj) { ... }` blocks [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java:19-24]().

**Structure**:
- `headexprent`: The expression representing the object being synchronized on [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java:23]()
- `body`: The statement representing the synchronized block's contents [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java:21]()

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java:19-54]()

## Detection and Construction

The decompiler uses static `isHead()` methods in each statement class to identify if a given statement can serve as the head of a more complex structure.

| Method | Role |
|--------|------|
| `IfStatement.isHead()` | Checks for `IF` bytecode instructions and validates branch targets [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:161-190](). |
| `DoStatement.isHead()` | Identifies loop heads by looking for backward edges or `continue` targets [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:40-59](). |
| `SwitchStatement.isHead()` | Validates if a basic block ends in a switch instruction and can be structured [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:156-172](). |
| `CatchStatement.isHead()` | Analyzes exception edges and handler destinations to form try-catch blocks [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:74-148](). |
| `CatchAllStatement.isHead()` | Specifically looks for single "catch-all" exception handlers [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:67-100](). |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:161-190](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:40-59](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:156-172](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:74-148](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:67-100]()

---

# Page: Control Flow Transformation

# Control Flow Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java](src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ExitHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ExitHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/InlineSingleBlockHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/InlineSingleBlockHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LoopExtractHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LoopExtractHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/PPandMMHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/PPandMMHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/IrreducibleCFGDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/IrreducibleCFGDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java)
- [src/org/jetbrains/java/decompiler/struct/gen/VarType.java](src/org/jetbrains/java/decompiler/struct/gen/VarType.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java)
- [src/org/jetbrains/java/decompiler/util/InterpreterUtil.java](src/org/jetbrains/java/decompiler/util/InterpreterUtil.java)
- [test/org/jetbrains/java/decompiler/manual/SingleClassesTest.java](test/org/jetbrains/java/decompiler/manual/SingleClassesTest.java)
- [testData/manual/classes/pkg/TestDoubleCompoundOr.class](testData/manual/classes/pkg/TestDoubleCompoundOr.class)
- [testData/manual/classes/pkg/TestDoubleCompoundXor.class](testData/manual/classes/pkg/TestDoubleCompoundXor.class)
- [testData/manual/results/TestDoubleCompoundOr.dec](testData/manual/results/TestDoubleCompoundOr.dec)
- [testData/manual/results/TestDoubleCompoundXor.dec](testData/manual/results/TestDoubleCompoundXor.dec)
- [testData/manual/src/pkg/DoubleCompoundOr.java](testData/manual/src/pkg/DoubleCompoundOr.java)
- [testData/manual/src/pkg/DoubleCompoundXor.java](testData/manual/src/pkg/DoubleCompoundXor.java)

</details>



This page details the control flow transformation system in Fernflower, which converts low-level bytecode control flow graphs (CFG) into high-level, readable Java control structures. This phase takes the raw statement representation and applies a series of complex structural transformations to produce idiomatic Java code.

## Overview

The transformation system operates on a hierarchy of `Statement` objects. After the initial construction of the CFG into a `RootStatement`, Fernflower runs a pipeline of "Helpers" to simplify the graph. These helpers identify patterns like `while`, `for`, `foreach`, and `try-with-resources`, and merge complex `if-else` chains.

## Core Transformation Pipeline

The transformation process follows a structured sequence that progressively simplifies the statement tree.

Title: Control Flow Transformation Pipeline
```mermaid
graph TD
    A["ControlFlowGraph"] --> B["DomHelper.graphToStatement()"]
    B --> C["Initial RootStatement"]
    C --> D["FinallyProcessor.iterateGraph()"]
    D --> E["LoopExtractHelper.extractLoops()"]
    E --> F["MergeHelper.enhanceLoops()"]
    F --> G["SimplifyExprentsHelper.simplifyStackVarsStatement()"]
    G --> H["IfHelper.mergeAllIfs()"]
    H --> I["ExitHelper.condenseExits()"]
    I --> J["InlineSingleBlockHelper.inlineSingleBlocks()"]
    J --> K["SequenceHelper.condenseSequences()"]
    K --> L["LabelHelper.cleanUpEdges()"]
    L --> M["Final Structured Statement Tree"]

    subgraph "Code Entity Space"
        B1["DomHelper.java"]
        D1["FinallyProcessor.java"]
        F1["MergeHelper.java"]
        G1["SimplifyExprentsHelper.java"]
        L1["LabelHelper.java"]
    end

    B --- B1
    D --- D1
    F --- F1
    G --- G1
    L --- L1
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:45-111](), [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java:54-57](), [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java:73-107]()

## Statement Hierarchy Construction

The `DomHelper` class converts the `ControlFlowGraph` into a tree of `Statement` objects using dominance analysis.

1.  **Basic Block Mapping**: Every `BasicBlock` from the CFG is wrapped in a `BasicBlockStatement` [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:50-52]().
2.  **Edge Initialization**: Successor edges are created as `StatEdge` objects with types like `REGULAR`, `BREAK`, or `CONTINUE` [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:77-91]().
3.  **Post-Dominance Calculation**: The helper calculates post-dominators to identify where divergent paths converge, which is essential for defining the boundaries of `IfStatement` and `SwitchStatement` [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:113-185]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:45-111](), [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:113-185]()

## Loop Enhancement and Extraction

Loop processing is split between identifying the loop boundaries and refining the loop type (e.g., converting a generic `while(true)` into a `for` or `foreach`).

### Loop Enhancement (`MergeHelper`)
`MergeHelper.enhanceLoops` recursively traverses the statement tree to upgrade `DoStatement` types.

-   **While Loops**: Matches `if` conditions at the loop head to convert `LOOP_DO` to `LOOP_WHILE` [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java:170-205]().
-   **For Loops**: Detects increment expressions and initialization patterns to form standard `for(init; cond; inc)` blocks [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java:452-460]().
-   **ForEach Loops**: Identifies `Iterator` patterns (calls to `hasNext()` and `next()`) or array indexing patterns to reconstruct enhanced for-loops [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java:613-665]().

### Loop Extraction (`LoopExtractHelper`)
This helper handles cases where the loop condition is buried inside the body. It can "extract" an `if` statement from the beginning or end of a loop body and move its condition into the loop header [src/org/jetbrains/java/decompiler/modules/decompiler/LoopExtractHelper.java:18-30]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java:54-100](), [src/org/jetbrains/java/decompiler/modules/decompiler/MergeHelper.java:613-665](), [src/org/jetbrains/java/decompiler/modules/decompiler/LoopExtractHelper.java:14-30]()

## Expression Simplification

`SimplifyExprentsHelper` works alongside control flow transformations to collapse low-level expression patterns into high-level Java constructs.

-   **Boolean Folding**: Simplifies logic like `!!x` to `x` or applies De Morgan's laws [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java:150-157]().
-   **Compound Assignments**: Recognizes `x = x + 1` and transforms it into `x++` or `x += 1` using `PPandMMHelper` [src/org/jetbrains/java/decompiler/modules/decompiler/PPandMMHelper.java:109-178]().
-   **Ternary Operators**: Collapses `if-else` assignments into `(cond ? a : b)` expressions [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java:87]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java:109-200](), [src/org/jetbrains/java/decompiler/modules/decompiler/PPandMMHelper.java:109-178](), [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java:145-165]()

## Edge and Label Management

The `LabelHelper` is responsible for determining which `break` or `continue` statements require explicit labels.

Title: Label Identification Logic
```mermaid
graph TD
    A["RootStatement"] --> B["LabelHelper.cleanUpEdges()"]
    B --> C["LabelHelper.liftClosures()"]
    C --> D["LabelHelper.lowContinueLabels()"]
    D --> E["LabelHelper.identifyLabels()"]
    
    subgraph "Implementation Details"
        C1["Move edge closure to highest possible parent"]
        D1["Lower continue edges to specific loop headers"]
        E1["Set StatEdge.labeled = true where needed"]
    end
    
    C --- C1
    D --- D1
    E --- E1
```
-   **Closure Lifting**: Moves the "closure" (the statement an edge breaks out of) to the highest possible level in the hierarchy [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:53-87]().
-   **Explicit Edges**: Marks edges as `explicit` if they cannot be represented by natural fall-through in Java [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:182-211]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:29-51](), [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:53-87](), [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:182-211]()

## Sequence and Block Optimization

These final passes clean up the structure before code generation.

-   **`InlineSingleBlockHelper`**: Inlines blocks that are only referenced once and don't break the structured flow [src/org/jetbrains/java/decompiler/modules/decompiler/InlineSingleBlockHelper.java:16-47]().
-   **`SequenceHelper`**: Condenses `SequenceStatement` objects by removing empty statements and merging adjacent blocks [src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java:56-114]().
-   **`ExitHelper`**: Simplifies method exits, such as removing redundant `return` statements at the end of `void` methods or merging multiple `return` paths [src/org/jetbrains/java/decompiler/modules/decompiler/ExitHelper.java:21-50]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/InlineSingleBlockHelper.java:16-47](), [src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java:56-114](), [src/org/jetbrains/java/decompiler/modules/decompiler/ExitHelper.java:21-50]()

## Specialized Pattern Recognition

### Switch Patterns
`SwitchPatternHelper` recognizes modern Java switch patterns (Java 17+), including type patterns and record patterns. It looks for `typeSwitch` or `enumSwitch` bootstrap calls [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java:72-82]().

### Concatenation
`ConcatenationHelper` identifies `StringBuilder` or `makeConcatWithConstants` patterns to reconstruct the `+` operator for String concatenation [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:25-50]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java:72-82](), [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:25-50]()

---

# Page: Advanced Language Features

# Advanced Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java](src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/PatternHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/PatternHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/RecordVarExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/RecordVarExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java](src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotationWriteHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotationWriteHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java)
- [src/org/jetbrains/java/decompiler/struct/StructField.java](src/org/jetbrains/java/decompiler/struct/StructField.java)
- [src/org/jetbrains/java/decompiler/struct/StructTypePathEntry.java](src/org/jetbrains/java/decompiler/struct/StructTypePathEntry.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructLineNumberTableAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructLineNumberTableAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java)

</details>



This document provides a high-level overview of how Fernflower handles complex modern Java language constructs that require specialized processing beyond basic expressions and statements. This includes lambdas, records, advanced switch patterns, try-with-resources, and type annotations.

## Overview

Advanced language features in Fernflower are handled by specialized helpers and processors that integrate with the core decompilation pipeline. These components transform low-level bytecode patterns (like `invokedynamic` or synthetic bridge methods) into high-level Java source constructs.

### Advanced Feature Processing Architecture

```mermaid
graph TB
    subgraph "Core Pipeline"
        MPR["MethodProcessorRunnable"]
        CP["ClassesProcessor"]
    end
    
    subgraph "Specialized Helpers"
        SH["SwitchHelper"]
        PH["PatternHelper"]
        FP["FinallyProcessor"]
        VP["VarProcessor"]
    end
    
    subgraph "Modern Java Features"
        LMB["Lambdas & Method Refs"]
        REC["Records & Sealed Classes"]
        SWP["Switch Pattern Matching"]
        TWR["Try-with-Resources"]
        TAN["Type Annotations"]
    end
    
    CP --> LMB
    MPR --> SH
    SH --> SWP
    PH --> REC
    MPR --> FP
    FP --> TWR
    VP --> TAN
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:46-89](), [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:50-118](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:34-76]()

---

## Nested Classes and Lambdas

The reconstruction of nested classes and lambda expressions involves mapping captured variables from the enclosing scope and identifying synthetic methods generated by `invokedynamic`.

*   **Lambdas**: Processed by identifying `invokedynamic` calls and mapping them back to functional interfaces.
*   **Anonymous Classes**: Reconstructed by analyzing class attributes and constructor signatures that capture local variables.
*   **Variable Capture**: Handled by the `VarProcessor` which tracks variables used across different method scopes.

For details, see [Nested Classes and Lambdas](#5.1).

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:46-56](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:73-109]()

---

## Switch Patterns and Records

Modern Java (Java 14+) introduced records and advanced switch expressions with pattern matching. Fernflower uses specialized recognizers to detect these patterns.

*   **Records**: Identified via the `StructRecordAttribute` and `StructRecordComponent`. Deconstruction patterns are represented using `RecordVarExprent`.
*   **Switch Patterns**: The `SwitchHelper` and `SwitchPatternHelper` simplify complex switch logic, including `instanceof` patterns and null checks within switches.
*   **Pattern Matching**: `PatternHelper` replaces explicit casts and `instanceof` checks with pattern variables.

| Component | Role |
|-----------|------|
| `SwitchHelper` | Simplifies switches on Enums, Strings, and References. |
| `PatternHelper` | Replaces assignments with pattern variables. |
| `RecordVarExprent` | Represents record deconstruction in patterns. |

For details, see [Switch Patterns and Records](#5.2).

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:46-89](), [src/org/jetbrains/java/decompiler/modules/decompiler/PatternHelper.java:42-114](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/RecordVarExprent.java:15-45]()

---

## Try-with-Resources and Exception Handling

Exception handling reconstruction is one of the most complex parts of decompilation due to "finally" block inlining and synthetic code generated for try-with-resources.

*   **Finally De-inlining**: The `FinallyProcessor` attempts to identify and merge duplicated code segments that represent a single `finally` block.
*   **Try-with-Resources**: Reconstructed by identifying specific bytecode patterns involving `Throwable.addSuppressed()` and `AutoCloseable.close()`.
*   **Catch-All**: Represented by `CatchAllStatement`, which serves as the foundation for both `finally` and `synchronized` blocks.

For details, see [Try-with-Resources and Exception Handling](#5.3).

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:62-118](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:1-20](), [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java:126-142]()

---

## Type Annotations and Generics

Fernflower preserves type information across the decompilation process to ensure generic signatures and JSR-308 type annotations are correctly placed in the output.

*   **Generics**: Parsed from the `Signature` attribute and maintained through `VarType` and `GenericType` classes.
*   **Type Annotations**: Handled by `TypeAnnotation` and `StructTypeAnnotationAttribute`. These can be attached to almost any use of a type (e.g., `List<@NonNull String>`).
*   **Target Info**: The `TargetInfo` subclasses determine where an annotation belongs (field, method return, type parameter, etc.).

### Type Annotation Placement Logic

```mermaid
graph LR
    subgraph "Bytecode Entities"
        SM["StructMember"]
        STA["StructTypeAnnotationAttribute"]
    end
    
    subgraph "Internal Model"
        TA["TypeAnnotation"]
        TI["TargetInfo"]
        TP["StructTypePathEntry"]
    end
    
    subgraph "Output Stage"
        TAWH["TypeAnnotationWriteHelper"]
        TB["TextBuffer"]
    end
    
    SM --> STA
    STA --> TA
    TA --> TI
    TA --> TP
    TA --> TAWH
    TAWH --> TB
```

For details, see [Type Annotations and Generics](#5.4).

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java:20-59](), [src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java:1-30](), [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java:31-34]()

---

# Page: Nested Classes and Lambdas

# Nested Classes and Lambdas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java](src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/collectors/VarNamesCollector.java](src/org/jetbrains/java/decompiler/main/collectors/VarNamesCollector.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java](src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/util/InterpreterUtil.java](src/org/jetbrains/java/decompiler/util/InterpreterUtil.java)

</details>



This document covers Fernflower's handling of nested classes, inner classes, anonymous classes, and lambda expressions during decompilation. These language features require special processing to reconstruct proper variable capture, synthetic member handling, and class relationships from bytecode.

For general expression processing, see [Expression System](#3). For method-level decompilation, see [ClassesProcessor and Method Processing](#2.1).

## Overview

Fernflower processes four main types of nested constructs defined in the `ClassNode` structure:

| Type | ClassNode Constant | Description |
|------|--------------------|-------------|
| Member Classes | `CLASS_MEMBER` | Static or inner nested classes defined at the class level. |
| Local Classes | `CLASS_LOCAL` | Classes defined within methods. |
| Anonymous Classes | `CLASS_ANONYMOUS` | Unnamed classes created with the `new` keyword. |
| Lambda Classes | `CLASS_LAMBDA` | Synthetic classes or method handles representing lambda expressions. |

Each type requires different handling for variable capture, synthetic parameter reconstruction, and proper Java source generation.

Sources: [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:54-92](), [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:1-50]()

## NestedClassProcessor Architecture

The `NestedClassProcessor` serves as the central component for handling all nested class scenarios. It is invoked during the class processing phase to resolve dependencies between parent and child classes.

### Process Logic Flow

```mermaid
graph TB
    subgraph "Main Entry: processClass(root, node)"
        PCL["processClass()"]
        HSC["Hide Synthetic Content"]
        CLV["computeLocalVarsAndDefinitions()"]
        ILV["insertLocalVars()"]
        SLV["setLambdaVars()"]
    end

    subgraph "Code Entity Space"
        node_cl["ClassNode node"]
        child_cl["ClassNode child"]
        m_wrp["MethodWrapper"]
        v_proc["VarProcessor"]
    end

    PCL --> HSC
    HSC -- "If node is CLASS_LAMBDA" --> node_cl
    PCL --> CLV
    CLV -- "Populates mapFieldsToVars" --> child_cl
    PCL --> ILV
    ILV -- "Updates VarProcessor" --> v_proc
    PCL --> SLV
    SLV -- "Maps captured vars" --> m_wrp
```

Sources: [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:52-107]()

## Lambda Expression Processing

Lambda expressions are often represented via `invokedynamic` instructions that point to synthetic methods. Fernflower reconstructs the original lambda syntax by analyzing these synthetic constructs and the `lambdaInformation` stored in the `ClassNode`.

### Lambda Processing Flow

The `setLambdaVars()` method performs the heavy lifting for lambda variable reconstruction:

1.  **Content Method Hiding**: Synthetic lambda content methods (the actual code of the lambda) are marked as hidden in the `ClassWrapper` so they don't appear as separate methods in the output [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:53-59]().
2.  **Parameter Mapping**: It calculates the difference between the lambda descriptor and the content method descriptor to identify captured variables [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:117-120]().
3.  **Variable Injection**: It iterates through `NewExprent` objects in the enclosing method to find the lambda creation site and maps the captured `VarVersion` from the parent scope to the lambda's parameters [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:137-185]().

```mermaid
graph LR
    subgraph "Natural Language: Lambda Reconstruction"
        LR["Reconstruct Lambda Syntax"]
        HV["Hide Captured Vars"]
        MN["Match Names"]
    end

    subgraph "Code Entity Space"
        SLV["setLambdaVars()"]
        LINFO["lambdaInformation"]
        MW["MethodWrapper"]
        VPROC["VarProcessor"]
        NEXP["NewExprent.isLambda()"]
    end

    LR --> SLV
    SLV --> LINFO
    HV --> MW
    MW --> VPROC
    MN --> NEXP
    NEXP --> VPROC
```

Sources: [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:109-190](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:1-50]()

## Variable Capture and Synthetic Fields

Nested and anonymous classes capture variables from their enclosing scope. This is implemented in bytecode via synthetic fields and extra constructor parameters.

### Capture Analysis
`computeLocalVarsAndDefinitions()` analyzes constructors to find assignments from parameters to fields. If a field is assigned a value from a parameter that corresponds to an outer variable, it is marked as a "captured" variable.

-   **VarFieldPair**: A utility class that stores the mapping between a synthetic field and the variable it captures [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:1000-1050]().
-   **Field Hiding**: Fields identified as capturing outer variables are added to the `hiddenMembers` set of the `ClassWrapper` to prevent them from being rendered as standard fields [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:444-460]().

Sources: [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:258-431](), [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:1-30]()

## ClassReference14Processor

This specialized processor handles the legacy Java 1.4 way of handling `.class` literals (e.g., `String.class`). In older bytecode, this was implemented using a synthetic static method (usually named `class$`) and a `try-catch` block calling `Class.forName()`.

### Processing Steps
1.  **Detection**: `mapClassMethods()` identifies the synthetic `class$(String)` method [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java:136-160]().
2.  **Replacement**: `replaceInvocations()` searches the code for calls to this synthetic method and replaces them with a `ConstExprent` of type `VARTYPE_CLASS` [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java:180-210]().
3.  **Cleanup**: The synthetic method and associated synthetic fields used for caching the `Class` object are hidden from the final output [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java:80-87]().

Sources: [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java:38-88](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:1-20]()

## Local Class Definition Placement

Local classes (classes defined inside a method body) must be defined before their first use in the Java source.

### Definition Placement Algorithm
The `setLocalClassDefinition()` method determines the correct `Statement` where the class declaration should be inserted:
1.  It searches for the first `Exprent` that references the local class [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:820-840]().
2.  It identifies the `Statement` containing this reference.
3.  It adds the class node to the `varDefinitions` list of that statement, ensuring the `ClassWriter` renders the definition at that scope [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:850-874]().

Sources: [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:809-874](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:54-54]()

## Summary of Key Functions

| Class | Method | Purpose |
|-------|--------|---------|
| `NestedClassProcessor` | `processClass` | Entry point for nested class and lambda analysis. |
| `NestedClassProcessor` | `setLambdaVars` | Maps captured variables into lambda scopes. |
| `NestedClassProcessor` | `insertLocalVars` | Injects captured variables into local/anonymous class scopes. |
| `ClassReference14Processor` | `processClassReferences` | Converts legacy `class$` method calls back to `.class` literals. |
| `NestedClassProcessor` | `computeLocalVarsAndDefinitions` | Identifies synthetic fields and parameters used for variable capture. |

Sources: [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java:51-107](), [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java:38-71]()

---

# Page: Switch Patterns and Records

# Switch Patterns and Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/PPandMMHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/PPandMMHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/PatternHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/PatternHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/IrreducibleCFGDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/IrreducibleCFGDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/RecordVarExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/RecordVarExprent.java)
- [src/org/jetbrains/java/decompiler/struct/gen/VarType.java](src/org/jetbrains/java/decompiler/struct/gen/VarType.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java)

</details>



This document covers Fernflower's support for modern Java switch expressions, pattern matching, and record deconstruction patterns introduced in Java 14+ with preview features and finalized in later versions. This includes pattern matching in `switch` statements, record patterns in `instanceof` expressions, and the transformation of compiler-generated bytecode back into readable pattern matching syntax.

For information about basic switch statement processing, see [Statement Processing](4.1). For lambda expressions and other advanced features, see [Nested Classes and Lambdas](5.1).

## Overview

Fernflower's switch pattern and record system transforms complex compiler-generated bytecode back into modern Java pattern matching syntax. The system handles multiple compiler strategies (primarily javac and ECJ) and recognizes various patterns including string switches, enum switches, record deconstruction, and pattern guards.

Title: Switch and Pattern Entity Mapping
```mermaid
graph TB
    subgraph "Input Patterns (Natural Language Concepts)"
        A["Switch on String/Enum"]
        B["Record Pattern Matching"]
        C["Pattern Guards (when clauses)"]
        D["Nested Record Patterns"]
    end
    
    subgraph "Core Processing Classes (Code Entity Space)"
        E["SwitchHelper"]
        F["PatternHelper"]
        G["RecordVarExprent"]
    end
    
    subgraph "Recognition Strategies"
        H["JavacStringRecognizer"]
        I["EcjStringRecognizer"]
        J["JavacReferenceRecognizer"]
    end
    
    subgraph "Output Syntax"
        K["Modern Switch Rules (->)"]
        L["Pattern Variables"]
        M["Record Deconstruction"]
    end
    
    A --> E
    B --> F
    C --> F
    D --> G
    
    E --> H
    E --> I
    E --> J
    
    F --> G
    
    H --> K
    I --> K
    J --> L
    F --> M
    G --> M
```

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:46-89](), [src/org/jetbrains/java/decompiler/modules/decompiler/PatternHelper.java:42-67](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/RecordVarExprent.java:15-24]()

## Switch Pattern Processing Pipeline

The switch pattern processing begins in `SwitchHelper` which provides the main entry points for recognizing and simplifying various switch patterns.

### Main Processing Flow

The method `simplifySwitchesOnReferences` is the entry point for modern reference-based switches, including patterns and strings. It utilizes a list of `SwitchRecognizer` implementations to identify specific bytecode patterns.

Title: Switch Simplification Data Flow
```mermaid
graph LR
    A["SwitchStatement"] --> B["SwitchHelper.simplifySwitchesOnReferences"]
    B --> C["Collect SwitchRecognizer list"]
    C --> D{"Recognizer Match?"}
    
    D -->|"String (Javac)"| E["JavacStringRecognizer"]
    D -->|"Pattern (Javac)"| F["JavacReferenceRecognizer"]
    D -->|"Enum"| G["simplifySwitchOnEnum"]
    
    E --> H["SwitchOnCandidate"]
    F --> I["SwitchOnCandidate"]
    G --> J["Direct replacement"]
    
    H --> K["SwitchOnCandidate.simplify()"]
    I --> K
    J --> L["Simplified AST"]
    K --> L
```

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:53-65](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:73-89](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java:89-95]()

### Switch Recognizer System

The system uses multiple recognizer implementations to handle different compiler output patterns. `SwitchPatternHelper.JavacReferenceRecognizer` specifically handles pattern matching switches by checking for bootstrap methods like `typeSwitch` or `enumSwitch`.

| Recognizer Class | Purpose | Compiler |
|------------------|---------|-----------|
| `JavacStringRecognizer` | String switch with hash-based lookup | javac |
| `EcjStringRecognizer` | String switch with direct comparison | ECJ |
| `JavacReferenceRecognizer` | Pattern matching switches (records/types) | javac |

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:75-79](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java:72-82](), [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java:89-95]()

## Record Pattern Processing

Record patterns are handled by `PatternHelper`, which transforms `instanceof` expressions with record deconstruction and complex pattern matching scenarios. It specifically looks for the `java/lang/MatchException` which is often generated for exhaustive patterns that fail at runtime.

### Pattern Variable Recognition

The method `replaceAssignmentsWithPatternVariables` scans for `instanceof` patterns. If a record pattern is supported, it attempts to find deconstruction candidates using `findInitPatternVarCandidate`.

Title: Pattern Matching Code Entities
```mermaid
graph TB
    A["RootStatement"] --> B["PatternHelper.replaceAssignmentsWithPatternVariables"]
    B --> C["Find instanceof Exprent"]
    C --> D["findInstanceofExprent()"]
    D --> E{"Is instanceof?"}
    
    E -->|"Yes"| F["findInitPatternVarCandidate()"]
    E -->|"No"| G["Next Statement"]
    
    F --> H{"Record Deconstruction?"}
    H -->|"Yes"| I["findInitRecordPatternCandidate()"]
    H -->|"No"| J["Simple Pattern Variable"]
    
    I --> K["VarTracker"]
    K --> L["RecordVarExprent"]
    J --> M["VarExprent replacement"]
```

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/PatternHelper.java:54-67](), [src/org/jetbrains/java/decompiler/modules/decompiler/PatternHelper.java:115-120](), [src/org/jetbrains/java/decompiler/modules/decompiler/PatternHelper.java:122-132]()

### VarTracker System

The `VarTracker` class (internal to `PatternHelper`) manages the complex relationships between pattern variables and record components during record pattern processing. It tracks temporary assignments that the compiler generates to store deconstructed record components.

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/PatternHelper.java:42-52]() (Context of PatternHelper usage).

## RecordVarExprent Structure

`RecordVarExprent` extends `VarExprent` to represent record deconstruction patterns in the expression tree. It maintains a list of `components`, which can themselves be `RecordVarExprent` instances for nested deconstruction.

### Component Hierarchy

Title: RecordVarExprent Component Mapping
```mermaid
graph TB
    A["RecordVarExprent (Root)"] --> B["VarExprent (Base)"]
    A --> C["List<RecordVarExprent> components"]
    
    subgraph "Nested Components"
        C --> D["Component 0: VarExprent"]
        C --> E["Component 1: RecordVarExprent"]
    end
    
    subgraph "Operations"
        F["addComponent()"]
        G["getDirectComponent()"]
        H["toJava()"]
    end
    
    A --> F
    A --> G
    A --> H
```

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/exps/RecordVarExprent.java:15-24](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/RecordVarExprent.java:47-49](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/RecordVarExprent.java:97-104]()

### Java Code Generation

The `toJava()` method in `RecordVarExprent` handles the recursive generation of the deconstruction syntax. If components exist, it wraps them in parentheses; otherwise, it treats the expression as a standard variable definition.

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/exps/RecordVarExprent.java:27-45]()

## Pattern Recognition Algorithms

### String Switch Recognition

Fernflower handles both `JavacStringRecognizer` and `EcjStringRecognizer`. Javac typically generates a two-step switch:
1. A switch on the `hashCode()` of the string.
2. Inside the hash cases, an `if` check using `String.equals()`.
3. A second switch on a temporary integer variable assigned in the first step.

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:75-76]()

### Record Pattern Processing Flow

`SwitchPatternHelper` identifies "bootstrap" switches. A switch is considered a bootstrap switch if its selector is a dynamic call to `typeSwitch` or `enumSwitch`. This is a hallmark of Java's modern pattern matching implementation in bytecode using `invokedynamic`.

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java:72-82]()

### Type and Generic Handling

Pattern matching often involves generic types. `GenericType` and `VarType` are used to represent the types being checked in `instanceof` or `switch` patterns. `GenericType.parse` handles complex signatures including wildcards (`EXTENDS`, `SUPER`, `UNBOUND`) that may appear in pattern matching contexts.

**Sources:** [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java:20-34](), [src/org/jetbrains/java/decompiler/struct/gen/VarType.java:14-34]()

---

# Page: Try-with-Resources and Exception Handling

# Try-with-Resources and Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java](src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java)
- [src/org/jetbrains/java/decompiler/util/JADNameProvider.java](src/org/jetbrains/java/decompiler/util/JADNameProvider.java)

</details>



This page documents Fernflower's advanced exception handling capabilities, focusing on the reconstruction of try-with-resources statements from bytecode and the processing of complex finally blocks. The system handles both traditional Java 8 finally-based try-with-resources bytecode patterns and the newer Java 11+ exception-based patterns.

For general statement processing, see [Statement Processing](#4). For basic control flow transformation, see [Control Flow Transformation](#4.2).

## Core Architecture

The exception handling system consists of several specialized processors that work together to reconstruct high-level Java exception handling constructs from bytecode control flow graphs.

### Exception Handling Components

```mermaid
graph TD
    subgraph "Exception Processing Pipeline"
        A["FinallyProcessor"] --> B["TryHelper"]
        B --> C["CatchStatement/CatchAllStatement"]
        C --> D["Resource Management"]
    end
    
    subgraph "Control Flow Integration"
        E["ControlFlowGraph"] --> A
        F["BasicBlock"] --> A
        G["ExceptionRangeCFG"] --> A
    end
    
    subgraph "Statement Types"
        H["CatchStatement"] --> I["TryStatementType.RESOURCES"]
        J["CatchAllStatement"] --> K["Finally Blocks"]
        L["DummyExitStatement"] --> M["Exception Exits"]
    end
    
    A["FinallyProcessor.iterateGraph()"] --> H
    A --> J
    B["TryHelper.enhanceTryStats()"] --> I
    E --> B
```

**Exception Processing Pipeline**
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:62-118](), [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java:37-51]()

The `FinallyProcessor` is the main entry point for exception handling, working with `TryHelper` to identify and reconstruct try-with-resources patterns. Both processors analyze `ControlFlowGraph` structures and transform them into appropriate statement hierarchies.

## Try-with-Resources Processing

Fernflower supports two distinct bytecode patterns for try-with-resources, depending on the Java version used during compilation.

### Java 8 Pattern (Finally-Based)

The Java 8 compiler generates complex finally blocks that contain resource cleanup logic. The decompiler must identify this synthetic pattern and reconstruct the original try-with-resources syntax.

```mermaid
graph TD
    A["makeTryWithResource()"] --> B["Analyze Finally Block Structure"]
    B --> C["Check for Required Pattern"]
    C --> D["if (resource != null)"]
    D --> E["if (throwable != null)"]
    E --> F["try { resource.close() }"]
    F --> G["catch (Throwable t) { throwable.addSuppressed(t) }"]
    G --> H["else { resource.close() }"]
    H --> I["Convert to Try-with-Resources"]
    
    J["findResourceDef()"] --> K["Locate Resource Assignment"]
    K --> L["Extract Resource Initialization"]
    L --> I
```

**Java 8 Try-with-Resources Pattern Recognition**
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java:141-210]()

The method `makeTryWithResource` in `TryHelper` implements the detection algorithm for Java 8 patterns. It looks for the specific nested if-statement structure that the Java 8 compiler generates for resource cleanup, specifically checking for the presence of `addSuppressed` calls and null checks on the resource and exception variables.

### Java 11+ Pattern (Exception-Based)

Java 11+ compilers generate simpler bytecode that directly uses exception handling for resource management without complex finally blocks.

```mermaid
graph TD
    A["addTryWithResourceJ11()"] --> B["Analyze CatchStatement"]
    B --> C["Check for Throwable Catch"]
    C --> D["Examine Inner Structure"]
    D --> E["Non-null Resource Path"]
    E --> F["CatchStatement with close() call"]
    F --> G["Nullable Resource Path"]
    G --> H["IfStatement with null check"]
    H --> I["Extract VarExprent"]
    I --> J["Find Exit Points"]
    J --> K["Validate Resource Usage"]
    K --> L["Convert to Try-with-Resources"]
```

**Java 11+ Try-with-Resources Pattern Recognition**
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java:53-75](), [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java:61-63]()

The `addTryWithResourceJ11` method handles the newer bytecode patterns. It identifies resources by analyzing catch blocks that contain `close()` method calls and validates the resource usage patterns throughout the try block. It also manages a stack of `TryStatementJ11` records to handle nested resources.

## Finally Block Processing

The `FinallyProcessor` handles complex finally block analysis and transformation, including de-inlining and semaphore insertion for proper control flow reconstruction.

### Semaphore-Based Finally Processing

```mermaid
graph TD
    A["FinallyProcessor.iterateGraph()"] --> B["Identify CatchAllStatement"]
    B --> C["Check if Finally Block"]
    C --> D["getFinallyInformation()"]
    D --> E["Analyze SSA Variables"]
    E --> F["Determine Finally Type"]
    F --> G["insertSemaphore()"]
    G --> H["0: Normal Path"]
    G --> I["1: Exception Path"]
    H --> J["DeadCodeHelper.removeDeadBlocks()"]
    I --> J
```

**Finally Block Semaphore System**
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:75-112](), [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:130-154]()

The processor inserts semaphore variables to distinguish between normal and exceptional execution paths through finally blocks. The `insertSemaphore` method creates additional basic blocks with `bipush` and `istore` instructions to track execution context, while `DeadCodeHelper` cleans up resulting redundant blocks.

### Finally Type Classification

The system classifies finally blocks into different types based on their starting bytecode instructions:

| Code | Instruction | Description |
|------|-------------|-------------|
| 0    | Default     | Standard finally block |
| 1    | `opc_pop`   | Exception value is discarded |
| 2    | `opc_astore`| Exception value is stored in a local variable |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:137-141]()

## Exception Range Processing

Exception handling relies on analyzing `ExceptionRangeCFG` structures to understand the scope and targets of exception handlers.

### Exception Edge Analysis

```mermaid
graph TD
    A["BasicBlock"] --> B["getSuccessorExceptions()"]
    B --> C["ExceptionRangeCFG"]
    C --> D["Protected Range"]
    C --> E["Handler Block"]
    D --> F["Source BasicBlocks"]
    E --> G["Exception Handler Code"]
    
    H["DeadCodeHelper.removeEmptyBlock()"] --> I["Check Common Exception Handlers"]
    I --> J["Maintain Exception Consistency"]
```

**Exception Range Management**
Sources: [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java:103-124](), [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:11-12]()

The `DeadCodeHelper` ensures that when empty blocks are removed, common exception handlers between predecessors and successors are maintained. If a block is the sole member of a protected range, it can only be removed if `IFernflowerPreferences.REMOVE_EMPTY_RANGES` is enabled.

## Resource Lifecycle Management

The try-with-resources system tracks resource variables throughout their lifecycle to ensure proper reconstruction.

### Resource Definition and Variable Processing

```mermaid
graph TD
    A["VarDefinitionHelper.initStatement()"] --> B["CatchAllStatement Analysis"]
    B --> C["getVars() / getResources()"]
    C --> D["Set VarExprent.setDefinition(true)"]
    
    E["VarProcessor.setDebugVarNames()"] --> F["Map Original Indices"]
    F --> G["Apply LVT Names"]
    G --> H["Resolve Variable Conflicts"]
```

**Resource Definition and Naming**
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:121-147](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:108-144]()

The `VarDefinitionHelper` identifies catch and resource variables as implicitly defined. `VarProcessor` then handles naming, prioritizing names from the Local Variable Table (LVT) while ensuring uniqueness across the method scope.

## Control Flow Integration

Exception handling integrates closely with the overall control flow processing system through specialized edge types and statement transformations.

### SSA and Variable Versioning

```mermaid
graph TD
    A["VarVersionsProcessor.setVarVersions()"] --> B["SSAConstructorSparseEx.splitVariables()"]
    B --> C["FlattenStatementsHelper.buildDirectGraph()"]
    C --> D["mergePhiVersions()"]
    D --> E["VarTypeProcessor.calculateVarTypes()"]
    E --> F["eliminateNonJavaTypes()"]
```

**SSA and Type Inference for Exceptions**
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:39-59](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:121-173]()

Fernflower uses SSA (Static Single Assignment) form to track variable versions through exception paths. `eliminateNonJavaTypes` handles special cases like `null` initialization, looking across SSA versions to find concrete types for variables that might be initialized to null before a try block.

Sources:
- `src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java`
- `src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java`
- `src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java`
- `src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java`
- `src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java`
- `src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java`
- `src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java`

---

# Page: Type Annotations and Generics

# Type Annotations and Generics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/IfHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/PPandMMHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/PPandMMHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SequenceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SwitchPatternHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/IrreducibleCFGDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/IrreducibleCFGDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TargetInfo.java](src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TargetInfo.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java](src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotationWriteHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotationWriteHelper.java)
- [src/org/jetbrains/java/decompiler/struct/StructField.java](src/org/jetbrains/java/decompiler/struct/StructField.java)
- [src/org/jetbrains/java/decompiler/struct/StructTypePathEntry.java](src/org/jetbrains/java/decompiler/struct/StructTypePathEntry.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructLineNumberTableAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructLineNumberTableAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/gen/VarType.java](src/org/jetbrains/java/decompiler/struct/gen/VarType.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java)

</details>



This document covers Fernflower's support for Java type annotations and generic type processing. Type annotations (introduced in Java 8) allow annotations to be placed on type uses, while generics provide parameterized types. For information about regular annotations on declarations, see the annotation processing documentation elsewhere in the codebase.

## Overview

Fernflower handles two related but distinct Java language features:

1.  **Generic Types**: Parameterized types like `List<String>` and type parameters like `<T extends Number>`.
2.  **Type Annotations**: Annotations that can be applied to type uses, such as `@NonNull String` or `List<@Immutable Person>`.

The system parses these constructs from bytecode signatures and type annotation attributes, then reconstructs proper Java source code during decompilation.

## Architecture Overview

The following diagram bridges the conceptual "Natural Language Space" of Java features to the "Code Entity Space" of Fernflower's implementation classes.

### System Mapping: Features to Code Entities

```mermaid
graph TB
    subgraph "Bytecode Attributes"
        A["StructTypeAnnotationAttribute"] -- "Parses" --> B["TypeAnnotation"]
        C["StructGenericSignatureAttribute"] -- "Contains" --> D["Generic Signatures"]
        E["StructLocalVariableTableAttribute"] -- "Versions" --> F["VarVersion"]
    end
    
    subgraph "Generic Representation"
        D -- "Parsed by GenericMain" --> G["GenericType"]
        G -- "Inherits" --> H["VarType"]
        I["GenericClassDescriptor"] -- "Describes" --> J["Class Generics"]
        K["GenericMethodDescriptor"] -- "Describes" --> L["Method Generics"]
    end
    
    subgraph "Type Annotation Logic"
        B -- "Wrapped by" --> M["TypeAnnotationWriteHelper"]
        B -- "Locates via" --> N["TargetInfo"]
        B -- "Navigates via" --> O["StructTypePathEntry"]
    end

    subgraph "Code Generation"
        M -- "writeTo()" --> P["TextBuffer"]
        G -- "toJava()" --> P
    end
```

**Sources:** [src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java:34-85](), [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java:44-59](), [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java:18-34](), [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java:31-60]()

## Generic Type Processing

### Signature Parsing and Representation

The `GenericType` class extends `VarType` to support complex type signatures. It handles wildcards, type arguments, and nested generic types.

| Constant | Value | Description |
| :--- | :--- | :--- |
| `WILDCARD_EXTENDS` | 1 | `? extends T` |
| `WILDCARD_SUPER` | 2 | `? super T` |
| `WILDCARD_UNBOUND` | 3 | `?` |
| `WILDCARD_NO` | 4 | No wildcard |

**Sources:** [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java:20-34]()

The `GenericType.parse()` method recursively decomposes signature strings into `GenericType` instances, identifying array dimensions, object types (`L...;`), and type variables (`T...;`).

**Sources:** [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java:36-135]()

### Variable Type Hierarchy

Fernflower maintains a strict hierarchy for type representation. All types ultimately derive from `VarType`, which stores the base type, array dimensions, and string value.

```mermaid
graph TD
    subgraph "Type Hierarchy"
        A["Type (Interface)"] --> B["VarType"]
        B --> C["GenericType"]
    end

    subgraph "VarType Instances"
        B --> D["VARTYPE_INT"]
        B --> E["VARTYPE_STRING"]
        B --> F["VARTYPE_OBJECT"]
    end

    subgraph "Generic Specifics"
        C --> G["arguments: List<VarType>"]
        C --> H["wildcard: int"]
        C --> I["parent: VarType"]
    end
```

**Sources:** [src/org/jetbrains/java/decompiler/struct/gen/VarType.java:10-41](), [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericType.java:18-34]()

## Type Annotation System

### Structure and Target Information

A `TypeAnnotation` links an `AnnotationExprent` to a specific location in the bytecode via `TargetInfo`.

```mermaid
graph LR
    subgraph "TargetInfo Subtypes"
        A["TypeParameterTargetInfo"]
        B["SupertypeTargetInfo"]
        C["TypeParameterBoundTargetInfo"]
        D["EmptyTargetInfo"]
        E["FormalParameterTargetInfo"]
        F["ThrowsTargetInfo"]
        G["LocalVarTargetInfo"]
        H["CatchTargetInfo"]
        I["OffsetTargetInfo"]
        J["TypeArgumentTargetInfo"]
    end
    K["TypeAnnotation"] -- "contains" --> L["TargetInfo"]
```

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java:44-59](), [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TargetInfo.java:1-100]() (TargetInfo is mentioned in imports and structure).

### Type Path Navigation

The `StructTypePathEntry` allows Fernflower to place annotations inside nested types (e.g., `List<@Ann String>`).

- **Kind 0 (ARRAY)**: Annotation is on an array element type.
- **Kind 1 (INNER_TYPE)**: Annotation is on a nested type.
- **Kind 2 (WILDCARD)**: Annotation is on a wildcard bound.
- **Kind 3 (TYPE_ARGUMENT)**: Annotation is on a specific type argument of a parameterized type.

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotationWriteHelper.java:52-54](), [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java:106-116]()

## Code Generation and Writing

### Writing Logic

The `TypeAnnotationWriteHelper` is used during the final code generation phase to track which parts of a type's path have already been processed.

- `writeTo(TextBuffer)`: Appends the annotation string to the output buffer. [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotationWriteHelper.java:48-50]()
- `isWrittenBeforeType(Type)`: Determines if the annotation should precede the type name based on array dimensions and path entries. [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java:106-116]()

### Attribute Parsing

The `StructTypeAnnotationAttribute` handles the low-level reading of `RuntimeVisibleTypeAnnotations` and `RuntimeInvisibleTypeAnnotations`. These are aggregated via `TypeAnnotation.listFrom(StructMember)`.

**Sources:** [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java:93-104](), [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java:31-34]()

## Secondary Simplification and Types

While generics and type annotations define the "shape" of types, the `SecondaryFunctionsHelper` and `PPandMMHelper` use type information to simplify expressions.

- **Type Folding**: `SecondaryFunctionsHelper` folds comparisons for `long`, `float`, and `double`. [src/org/jetbrains/java/decompiler/modules/decompiler/SecondaryFunctionsHelper.java:131]()
- **Increment Detection**: `PPandMMHelper` uses `VarType` to ensure that `++` and `--` operations are applied to compatible integer families. [src/org/jetbrains/java/decompiler/modules/decompiler/PPandMMHelper.java:160-174]()

### Variable Table Integration

Fernflower integrates type information with the `LocalVariableTable` to improve variable naming and signature accuracy.

- `StructLocalVariableTableAttribute` versions variables using `VarVersion`. [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java:105-117]()
- `mergeSignatures()`: Merges information from the `LocalVariableTypeTable` (which contains generic signatures) into the standard `LocalVariableTable`. [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java:119-121]()

**Sources:** [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java:1-188]()

---

# Page: Variable Analysis and SSA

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

# Page: Variable Processing

# Variable Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/main/IdentityRenamerFactory.java](src/org/jetbrains/java/decompiler/main/IdentityRenamerFactory.java)
- [src/org/jetbrains/java/decompiler/main/extern/IVariableNameProvider.java](src/org/jetbrains/java/decompiler/main/extern/IVariableNameProvider.java)
- [src/org/jetbrains/java/decompiler/main/extern/IVariableNamingFactory.java](src/org/jetbrains/java/decompiler/main/extern/IVariableNamingFactory.java)
- [src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java](src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java](src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java)
- [src/org/jetbrains/java/decompiler/util/InterpreterUtil.java](src/org/jetbrains/java/decompiler/util/InterpreterUtil.java)
- [src/org/jetbrains/java/decompiler/util/JADNameProvider.java](src/org/jetbrains/java/decompiler/util/JADNameProvider.java)
- [src/org/jetbrains/java/decompiler/util/StatementIterator.java](src/org/jetbrains/java/decompiler/util/StatementIterator.java)

</details>



This document covers the variable processing subsystem in Fernflower, which handles variable naming, type inference, definition analysis, and integration with the Local Variable Table (LVT). For detailed information about Static Single Assignment (SSA) form construction, see [SSA Construction](6.2). For broader context on expression processing, see [Expression System](3).

## Core Variable Processing Pipeline

Variable processing in Fernflower follows a multi-stage pipeline that transforms bytecode variables into properly named and typed Java variables. The process is orchestrated by `VarProcessor`, which maintains the state for a single method's variables.

### Variable Processing Architecture

```mermaid
flowchart TD
    A["StructMethod"] --> B["VarProcessor"]
    B -- "creates" --> C["VarVersionsProcessor"]
    C -- "uses" --> D["VarTypeProcessor"]
    
    B -- "manages" --> E["Variable Naming"]
    B -- "manages" --> F["LVT Integration"]
    B -- "tracks" --> G["Finality Analysis"]
    
    C -- "calls" --> H["SSAConstructorSparseEx"]
    C -- "maintains" --> I["Version Mapping"]
    
    D -- "performs" --> J["Type Inference"]
    D -- "applies" --> K["Type Constraints"]
    
    E -- "via" --> L["VarNamesCollector"]
    F -- "stores" --> M["LocalVariable Entries"]
    G -- "uses" --> N["finalParameters BitSet"]
    
    H -- "builds" --> O["DirectGraph"]
    I -- "stores in" --> P["mapOriginalVarIndices"]
    
    J -- "populates" --> Q["minExprentTypes"]
    K -- "populates" --> R["maxExprentTypes"]
    
    L --> S["Final Variable Names"]
    M --> S
    N --> S
    O --> S
    P --> S
    Q --> S
    R --> S
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:34-56](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:29-37](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:28-39]()

### Variable Processing Flow

The pipeline begins with SSA construction and type calculation, followed by scope-based definition analysis and finally name resolution.

```mermaid
flowchart LR
    A["Method Input"] --> B["setVarVersions()"]
    B --> C["SSAConstructorSparseEx.splitVariables()"]
    C --> D["VarTypeProcessor.calculateVarTypes()"]
    D --> E["setVarDefinitions()"]
    E --> F["VarDefinitionHelper.setVarDefinitions()"]
    F --> G["setDebugVarNames()"]
    G --> H["LVT Integration"]
    H --> I["refreshVarNames()"]
    I --> J["Final Names"]
    
    subgraph "VarVersionsProcessor.setVarVersions()"
        C
        D
    end
    
    subgraph "VarDefinitionHelper"
        F
    end
    
    subgraph "LVT Processing"
        G
        H
    end
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:66-76](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:39-59]()

## Variable Naming and Definition Analysis

The variable naming system manages the assignment of meaningful names to variables while avoiding conflicts and preserving debug information (LVT) when available.

### Variable Name Management

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `VarNamesCollector` | Manages name uniqueness and provides free names. | `getFreeName()` [src/org/jetbrains/java/decompiler/main/collectors/VarNamesCollector.java:1](), `addName()` |
| `mapVarNames` | Stores the mapping from `VarVersion` to the final string name. | `getVarName()`, `setVarName()` [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:176-182]() |
| `mapPurgedAssignmentNames` | Stores names derived from assignments that were otherwise removed. | `getAssignedVarName()` [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:47]() |
| `mapDebugVarNames` | Temporary storage for names retrieved from the Local Variable Table. | `setDebugVarNames()` [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:108-144]() |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:43-51]()

### Variable Definition Process

`VarDefinitionHelper` is responsible for determining the optimal statement where a variable should be declared. It attempts to "sink" definitions into the smallest possible scope (e.g., inside a loop or if-block) to improve readability.

```mermaid
flowchart TD
    A["VarDefinitionHelper"] --> B["initStatement()"]
    B --> C["Analyze Statements"]
    C --> D["mergeVars()"]
    D --> E["Find Variable Scopes"]
    E --> F["setVarDefinitions()"]
    
    F --> G["Check implDefVars"]
    G -- "Skip parameters/catch" --> H["setVarName()"]
    H --> I["setDefinition(true)"]
    
    subgraph "Scope Analysis"
        B
        C
        D
        E
    end
    
    subgraph "Definition Assignment"
        F
        G
        H
        I
    end
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:47-153](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java:155-194]()

## Type Inference System

The type inference system determines the most appropriate types for variables based on their usage patterns and constraints, especially for ambiguous bytecode types like `int` vs `boolean`.

### Type Processing Architecture

The `VarTypeProcessor` uses an iterative approach to propagate type constraints through the `DirectGraph`.

```mermaid
flowchart TD
    A["VarTypeProcessor"] --> B["calculateVarTypes()"]
    B --> C["setInitVariables()"]
    B --> D["setCatchBlockVariables()"]
    B --> E["resetExprentTypes()"]
    B --> F["processVarTypes() loop"]
    
    C --> G["Method Parameters"]
    C --> H["'this' Variable"]
    
    D --> I["Exception Variables"]
    
    F --> K["Type Constraint Propagation"]
    K --> L["checkTypeExprent()"]
    L --> M["changeExprentType()"]
    
    M --> P["Type Bounds Check"]
    P -- "refine" --> Q["minExprentTypes / maxExprentTypes"]
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:41-47](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:49-64](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:117-120]()

### Type Constraint Categories

| Constraint Type | Purpose | Implementation Detail |
|----------------|---------|-----------------------|
| `minExprentTypes` | Minimum type bounds (lower bound). | Stores the most specific known type. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:32]() |
| `maxExprentTypes` | Maximum type bounds (upper bound). | Used to prevent illegal type widening. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:33]() |
| Method Parameters | Initial type constraints. | Derived from `MethodDescriptor.params`. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:58-63]() |
| Catch Variables | Exception type constraints. | From `CatchStatement.getVars()`. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:66-86]() |
| Constant Types | Literal value constraints. | Analyzed via `ConstExprent.getConstType()`. [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:92-100]() |

## Local Variable Table Integration

The LVT integration system preserves debug information from the original bytecode when available. `VarProcessor` maps SSA versions back to their original bytecode indices to look up names in the `LocalVariableTable`.

### LVT Processing Flow

```mermaid
flowchart LR
    A["setDebugVarNames()"] --> B["getMapOriginalVarIndices()"]
    B --> C["Match VarVersion to index"]
    C --> D{"hasNotInsideLVT?"}
    D -- "No" --> E["Lookup in debug names map"]
    E --> F["Validate Identifier"]
    F --> G["Apply name to mapVarNames"]
    
    G --> H["Handle Name Collisions"]
    H --> I["Suffixing (e.g. var1, var2)"]
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:108-144]()

## Variable Finality Analysis

Fernflower analyzes variable assignments to determine if the `final` modifier is appropriate.

### Finality Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `VAR_NON_FINAL` | 1 | Variable is reassigned. |
| `VAR_EXPLICIT_FINAL` | 2 | Variable is marked final in bytecode attributes. |
| `VAR_FINAL` | 3 | Variable is effectively final (single assignment). |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:35-37]()

## Integration with SSA and Finally Blocks

Variable processing must account for complex control flow, particularly `finally` blocks where variables might be "semaphore" indices used to track return addresses.

### Finally Processor Integration

`FinallyProcessor` often creates new variables to handle the de-inlining of `finally` blocks. These variables are tracked by `VarProcessor` just like standard local variables.

```mermaid
flowchart TD
    A["FinallyProcessor.iterateGraph()"] --> B["insertSemaphore()"]
    B --> C["VAR_COUNTER increment"]
    C --> D["New VarExprent created"]
    D --> E["VarProcessor.setVarVersions()"]
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:95-103](), [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:143-147]()

### Version Merging

During `VarVersionsProcessor.setVarVersions()`, the decompiler merges different SSA versions that are connected by Phi nodes if they share compatible types.

```mermaid
flowchart TD
    A["setVarVersions()"] --> B["SSAConstructorSparseEx.splitVariables()"]
    B --> C["mergePhiVersions()"]
    C --> D["VarTypeProcessor.calculateVarTypes()"]
    D --> E["eliminateNonJavaTypes()"]
    E --> F["setNewVarIndices()"]
```
Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:39-59](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:61-97]()

---

# Page: SSA Construction

# SSA Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/CodeConstants.java](src/org/jetbrains/java/decompiler/code/CodeConstants.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/AssertProcessor.java](src/org/jetbrains/java/decompiler/main/AssertProcessor.java)
- [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java](src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java](src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java](src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java)
- [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java](src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)

</details>



## Purpose and Scope

The SSA (Static Single Assignment) construction system transforms the intermediate representation of Java methods into SSA form, where each variable is assigned exactly once and every use is preceded by exactly one definition. This transformation is essential for advanced variable analysis, type inference, and optimization during decompilation.

The SSA construction process occurs within the `MethodProcessorRunnable.codeToJava` pipeline [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-156](), specifically during the variable processing phase managed by `StackVarsProcessor.simplifyStackVars` [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:48-92]().

## SSA Construction Overview

SSA construction in Fernflower operates on the `DirectGraph` representation of methods, creating versioned variables and phi nodes to maintain the single assignment property. The system handles complex Java constructs including exception handling, finally blocks, and increment/decrement operations.

### High-Level SSA Workflow

```mermaid
graph TB
    subgraph "Input Data"
        A["DirectGraph (Flattened)"] 
        B["RootStatement"]
        C["StructMethod"]
    end
    
    subgraph "SSA Construction Engine"
        D["SSAUConstructorSparseEx.splitVariables()"]
        E["Variable Version Creation"]
        F["Phi Node Generation"] 
        G["Phantom Node Handling"]
        H["Finally Block Processing"]
        I["Live Variable Analysis"]
    end
    
    subgraph "Resulting Structures"
        J["VarVersionsGraph"]
        K["VarVersionNode & VarVersionEdge"]
        L["Phi Node Maps"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    I --> K
    I --> L
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:69-101](), [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:128-130]()

## Core SSA Constructor Classes

The system provides two main SSA constructor implementations with different capabilities and complexity levels.

### SSAUConstructorSparseEx
The primary SSA constructor used for variable splitting and advanced analysis. It provides full functionality including live variable analysis, phantom node support, and complex finally block handling.

| Feature | Description |
|---------|-------------|
| **Variable Versioning** | Tracks input/output versions for each control flow node via `SFormsFastMapDirect` [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:29-32](). |
| **Phi Nodes** | Creates and manages phi nodes for variable merging at convergence points. |
| **Phantom Nodes** | Handles increment/decrement operations with phantom versions [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:47-50](). |
| **Live Analysis** | Computes live variable information during construction to prune unnecessary versions. |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:27-60]()

### SSAConstructorSparseEx
A simpler SSA constructor implementation. It is often used in the initial stages of variable simplification before the more expensive `SSAUConstructorSparseEx` is invoked [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:58-65]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java:26-45]()

## Variable Versioning System

The SSA construction process assigns unique versions to each variable definition, ensuring the single assignment property while tracking variable flow through the control flow graph.

### Version Tracking
Each variable is identified by an index and assigned incrementing version numbers. The `lastversion` map tracks the highest version assigned to each variable [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:44]().

```mermaid
graph TD
    subgraph "Variable Version Assignment Logic"
        A["VarExprent.setVersion()"]
        B["getNextFreeVersion()"]
        C["lastversion Map<br/>Integer (Index) -> Integer (Version)"]
        D["VarVersionsGraph.createNode()"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> B
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:479-500](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java:21-35]()

### Version Maps
The system maintains separate version maps for different control flow scenarios:
* `inVarVersions`: Variable versions entering each `DirectNode`.
* `outVarVersions`: Variable versions leaving each node via a direct branch.
* `outNegVarVersions`: Variable versions leaving each node via a negative branch (e.g., the `false` path of an `if`).
* `extraVarVersions`: Additional versions for catch blocks and method parameters.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:29-42]()

## Phi Node Creation and Management

Phi nodes are created when multiple control flow paths with different variable versions converge at a single point in the `DirectGraph`.

### Phi Node Algorithm
When a variable use encounters multiple incoming versions, the constructor:
1. **Detection**: Identifies that a node has multiple predecessors with different versions of the same variable [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:413-420]().
2. **Creation**: Invokes `createOrUpdatePhiNode()` to establish a merge point [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:422-468]().
3. **Graph Integration**: Connects incoming versions to the new phi version in the `VarVersionsGraph` using `VarVersionEdge` [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java:37-45]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:413-468](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java:13-20]()

## Phantom Nodes for Special Operations

Phantom nodes handle operations that modify variables in place, such as increment/decrement (`++`, `--`), which require special treatment in SSA form to represent the "before" and "after" states.

### Operation Mapping

| Opcode / Function | Phantom Handling |
|-------------------|------------------|
| `FUNCTION_IPP` / `FUNCTION_PPI` | Creates a phantom version for the incremented value [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:314-330](). |
| `FUNCTION_IMM` / `FUNCTION_MMI` | Creates a phantom version for the decremented value [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:331-347](). |
| Finally Exits | Creates phantom versions to represent variable states when exiting `finally` blocks [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:636-660](). |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:314-351](), [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:636-660]()

## Finally Block and Exception Handling

SSA construction must handle the complex control flow patterns created by finally blocks and exception handling. Fernflower uses a "de-inlining" approach or semaphore insertion to handle `finally` blocks.

### Finally SSA Processing
The `FinallyProcessor` identifies inconsistent finally blocks and can insert semaphores or de-inline code to restore correct SSA flow [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:89-108]().

| Component | Function |
|-----------|----------|
| `getFilteredOutMap()` | Determines which variables are modified within a `finally` block and need version updates [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:531-560](). |
| `phantomexitnodes` | Tracks virtual versions for variables that "leak" out of protected ranges via exceptions or `finally` exits [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:49-50](). |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java:62-118](), [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:531-665]()

## Integration with Variable Analysis

The SSA construction is a prerequisite for `VarVersionsProcessor`, which manages the high-level mapping of variables to their versions and types.

```mermaid
graph LR
    subgraph "Fernflower Variable Stack"
        VProc["VarProcessor"]
        VVProc["VarVersionsProcessor"]
        SSAU["SSAUConstructorSparseEx"]
        VVGraph["VarVersionsGraph"]
    end

    VProc -- "setVarVersions()" --> VVProc
    VVProc -- "splitVariables()" --> SSAU
    SSAU -- "Populates" --> VVGraph
    VVProc -- "Uses Result" --> VProc
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java:66-70](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java:34-60]()

### Key Data Structures

* **`VarVersionsGraph`**: The central graph containing `VarVersionNode` objects. Each node represents a specific version of a variable [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java:13-20]().
* **`FlattenStatementsHelper`**: Converts the hierarchical `Statement` structure into a flat `DirectGraph` suitable for iterative SSA analysis [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java:25-50]().
* **`DirectGraph`**: A control flow graph where nodes contain `Exprent` lists, used as the substrate for SSA version propagation [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java:19-35]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java:13-20](), [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java:25-50](), [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java:19-35]()

---

# Page: Bytecode Structure Representation

# Bytecode Structure Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/CodeConstants.java](src/org/jetbrains/java/decompiler/code/CodeConstants.java)
- [src/org/jetbrains/java/decompiler/code/Instruction.java](src/org/jetbrains/java/decompiler/code/Instruction.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ExceptionRangeCFG.java](src/org/jetbrains/java/decompiler/code/cfg/ExceptionRangeCFG.java)
- [src/org/jetbrains/java/decompiler/main/AssertProcessor.java](src/org/jetbrains/java/decompiler/main/AssertProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java](src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java](src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java](src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java)
- [src/org/jetbrains/java/decompiler/struct/consts/LinkConstant.java](src/org/jetbrains/java/decompiler/struct/consts/LinkConstant.java)
- [src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java](src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)
- [src/org/jetbrains/java/decompiler/util/StartEndPair.java](src/org/jetbrains/java/decompiler/util/StartEndPair.java)
- [src/org/jetbrains/java/decompiler/util/TextUtil.java](src/org/jetbrains/java/decompiler/util/TextUtil.java)

</details>



This document covers the low-level bytecode parsing and representation system in Fernflower. This system is responsible for reading Java bytecode (`.class` files) and converting them into internal data structures that can be processed by the decompilation pipeline.

For information about higher-level class and method processing, see [Class and Method Structure](#7.1). For details about constant pool parsing and context management, see [Constant Pool and Context Management](#7.2).

## Purpose and Scope

The bytecode structure representation layer provides the foundation for all decompilation operations by:

- Parsing raw bytecode according to the JVM class file format specification.
- Creating structured representations of classes, methods, fields, and attributes.
- Managing bytecode version compatibility and feature detection.
- Providing access to constant pool data and metadata.
- Supporting lazy loading for memory efficiency.

## Bytecode Format Overview

The system follows the standard JVM class file format. The bytecode structure is represented internally using several key components in the `org.jetbrains.java.decompiler.struct` package.

```mermaid
graph TB
    subgraph "JVM Class File Format"
        A["ClassFile"] --> B["Magic Number"]
        A --> C["Version Info"]
        A --> D["Constant Pool"]
        A --> E["Access Flags"]
        A --> F["this_class / super_class"]
        A --> G["interfaces[]"]
        A --> H["fields[]"]
        A --> I["methods[]"]
        A --> J["attributes[]"]
    end
    
    subgraph "Internal Representation"
        K["StructClass"]
        L["ConstantPool"]
        M["StructField"]
        N["StructMethod"]
        O["StructGeneralAttribute"]
    end
    
    A --> K
    D --> L
    H --> M
    I --> N
    J --> O
```

**Class File Structure Mapping**  
Sources: [src/org/jetbrains/java/decompiler/struct/StructClass.java:33-50](), [src/org/jetbrains/java/decompiler/struct/StructClass.java:52-103]()

The bytecode format maps directly to internal structures:

| Bytecode Component | Internal Class | Purpose |
|-------------------|----------------|---------|
| `class_file` | `StructClass` | Top-level class representation [src/org/jetbrains/java/decompiler/struct/StructClass.java:52]() |
| `constant_pool` | `ConstantPool` | String, numeric, and reference constants [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:21]() |
| `field_info` | `StructField` | Field definitions and metadata |
| `method_info` | `StructMethod` | Method definitions and bytecode [src/org/jetbrains/java/decompiler/struct/StructMethod.java:107]() |
| `attribute_info` | `StructGeneralAttribute` | Additional metadata and annotations [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java:1]() |

## Core Representation Classes

The bytecode representation system centers around several key classes that maintain the structural information from the original bytecode.

```mermaid
graph TB
    subgraph "Core Structure Classes"
        A["StructClass"]
        B["StructMember"]
        C["StructField"]
        D["StructMethod"]
        E["ConstantPool"]
        F["LazyLoader"]
    end
    
    subgraph "Logic & Processing"
        G["ClassWrapper"]
        H["MethodProcessorRunnable"]
        I["Instruction"]
    end
    
    B -- "extends" --- A
    B -- "extends" --- C
    B -- "extends" --- D
    A -- "contains" --- E
    A -- "uses" --- F
    
    G -- "wraps" --- A
    H -- "processes" --- D
    D -- "contains" --- I
```

**Structure Architecture**  
Sources: [src/org/jetbrains/java/decompiler/struct/StructClass.java:52](), [src/org/jetbrains/java/decompiler/struct/StructMember.java:29](), [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:29](), [src/org/jetbrains/java/decompiler/code/Instruction.java:7]()

### StructClass and StructMember

`StructClass` inherits from `StructMember`, which provides common functionality for access flags and attribute management [src/org/jetbrains/java/decompiler/struct/StructMember.java:29-36]().

**Key Features of StructClass:**
- **Qualified Name:** Maintains the internal JVM name of the class [src/org/jetbrains/java/decompiler/struct/StructClass.java:105]().
- **Member Collections:** Holds `VBStyleCollection` instances for fields and methods [src/org/jetbrains/java/decompiler/struct/StructClass.java:113-114]().
- **Attribute Access:** Provides methods to retrieve specific attributes like `StructRecordAttribute` for Java Records [src/org/jetbrains/java/decompiler/struct/StructClass.java:182-184]().

### Instruction Representation

Individual bytecode instructions are represented by the `Instruction` class [src/org/jetbrains/java/decompiler/code/Instruction.java:7]().
- **Opcode and Group:** Tracks the JVM opcode and its functional group (e.g., `GROUP_INVOCATION`) [src/org/jetbrains/java/decompiler/code/Instruction.java:34-35]().
- **Operands:** Stores raw operand data as an integer array [src/org/jetbrains/java/decompiler/code/Instruction.java:40]().
- **Jump/Switch Specialization:** Uses `JumpInstruction` or `SwitchInstruction` for control flow opcodes [src/org/jetbrains/java/decompiler/code/Instruction.java:12-20]().

## Bytecode Parsing Process

The parsing process transforms raw bytecode into structured representations via the `create` factory methods.

```mermaid
graph LR
    subgraph "Input"
        A["DataInputFullStream"]
    end
    
    subgraph "StructClass.create()"
        B["Read Magic/Version"]
        C["Parse ConstantPool"]
        D["Parse AccessFlags"]
        E["Parse Interfaces"]
        F["Parse Fields"]
        G["Parse Methods"]
        H["Parse Attributes"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

**Bytecode Parsing Pipeline**  
Sources: [src/org/jetbrains/java/decompiler/struct/StructClass.java:53-103]()

1. **Header Parsing:** Reads magic bytes and version numbers [src/org/jetbrains/java/decompiler/struct/StructClass.java:54-56]().
2. **Constant Pool:** The `ConstantPool` constructor handles complex multi-pass resolution of UTF8, Class, and Linkage constants [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:28-88]().
3. **Members:** Fields and methods are parsed using their respective `create` methods, passing the shared `ConstantPool` for reference resolution [src/org/jetbrains/java/decompiler/struct/StructClass.java:78-85]().

### Memory Management and Lazy Loading

To handle large codebases, Fernflower uses a `LazyLoader`. The `ConstantPool` can be released and reloaded on demand to save memory [src/org/jetbrains/java/decompiler/struct/StructClass.java:166-177]().

## Integration with Decompilation

Once the structural representation is loaded, it is wrapped by higher-level processors:

- **ClassWrapper:** Acts as a container for decompilation state, initializing `MethodWrapper` objects for every method in the `StructClass` [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:36-48]().
- **MethodProcessorRunnable:** Executes the actual transformation from `InstructionSequence` to `RootStatement` [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-103]().
- **SSA Construction:** Low-level structural data is used by `SSAUConstructorSparseEx` to build the variable version graphs [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:81-85]().

Sources: [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:29-48](), [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-103](), [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:38-85]()

---

# Page: Class and Method Structure

# Class and Method Structure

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
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java](src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotationWriteHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotationWriteHelper.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructField.java](src/org/jetbrains/java/decompiler/struct/StructField.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/StructTypePathEntry.java](src/org/jetbrains/java/decompiler/struct/StructTypePathEntry.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructAnnDefaultAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructAnnDefaultAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationParameterAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructAnnotationParameterAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructBootstrapMethodsAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructBootstrapMethodsAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructConstantValueAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructConstantValueAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructEnclosingMethodAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructEnclosingMethodAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructExceptionsAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructExceptionsAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructGenericSignatureAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructGenericSignatureAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructInnerClassesAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructInnerClassesAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructLineNumberTableAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructLineNumberTableAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructModuleAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructModuleAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructTypeAnnotationAttribute.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)

</details>



This page documents the fundamental bytecode structure representation classes that parse and represent Java class files in their raw form. These classes form the foundation layer that converts binary bytecode into structured objects before higher-level decompilation processing begins.

For information about how these structures are managed and how the constant pool is handled, see [7.2 Constant Pool and Context Management](). For details on how these structures feed into the main decompilation pipeline, see [2. Core Decompilation Pipeline]().

## Bytecode Structure Overview

The Fernflower decompiler represents Java class files using structure classes that directly correspond to the JVM class file format specification.

### Class File Format Mapping

The following diagram maps JVM specification entities to the internal Fernflower "Code Entity Space".

| JVM Class File Entity | Fernflower Code Entity | Source Location |
| :--- | :--- | :--- |
| `class_file` | `StructClass` | [src/org/jetbrains/java/decompiler/struct/StructClass.java:52-52]() |
| `method_info` | `StructMethod` | [src/org/jetbrains/java/decompiler/struct/StructMethod.java:114-114]() |
| `field_info` | `StructField` | [src/org/jetbrains/java/decompiler/struct/StructField.java:27-27]() |
| `attribute_info` | `StructGeneralAttribute` | [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java:10-10]() |
| `cp_info` | `ConstantPool` | [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:15-15]() |
| `record_component_info` | `StructRecordComponent` | [src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java:13-13]() |

```mermaid
graph TB
    subgraph "JVM Class File Format"
        JVM_CF["class_file"] --> JVM_CP["constant_pool"]
        JVM_CF --> JVM_AF["access_flags"]
        JVM_CF --> JVM_F["field_info[]"]
        JVM_CF --> JVM_M["method_info[]"]
        JVM_CF --> JVM_A["attribute_info[]"]
    end
    
    subgraph "Fernflower Code Entity Space"
        SC["StructClass"]
        SM["StructMethod"]
        SF["StructField"]
        SGA["StructGeneralAttribute"]
        CP["ConstantPool"]
    end
    
    JVM_CP -.-> CP
    JVM_CF -.-> SC
    JVM_F -.-> SF
    JVM_M -.-> SM
    JVM_A -.-> SGA
```
Sources: [src/org/jetbrains/java/decompiler/struct/StructClass.java:33-52]()

## StructMember: The Base Representation

`StructMember` is the abstract base class for classes, methods, and fields. It manages access flags and the mapping of attributes.

- **Access Flags**: Stored as an `int`, providing methods like `hasModifier(int modifier)` to check for flags like `ACC_STATIC` or `ACC_SYNTHETIC` [src/org/jetbrains/java/decompiler/struct/StructMember.java:51-64]().
- **Attributes**: Managed via a `Map<String, StructGeneralAttribute>`. The `readAttributes` method handles the parsing of the attribute table, including merging multiple `LocalVariableTable` attributes [src/org/jetbrains/java/decompiler/struct/StructMember.java:109-143]().

Sources: [src/org/jetbrains/java/decompiler/struct/StructMember.java:29-31]()

## StructClass: Class File Representation

`StructClass` represents a parsed Java class. It contains the constant pool, field/method collections, and version metadata.

### Core Components

| Component | Type | Purpose |
| :--- | :--- | :--- |
| `qualifiedName` | `String` | Fully qualified class name (e.g., `java/lang/String`) [src/org/jetbrains/java/decompiler/struct/StructClass.java:105-105]() |
| `fields` | `VBStyleCollection` | Collection of `StructField` objects [src/org/jetbrains/java/decompiler/struct/StructClass.java:113-113]() |
| `methods` | `VBStyleCollection` | Collection of `StructMethod` objects [src/org/jetbrains/java/decompiler/struct/StructClass.java:114-114]() |
| `majorVersion` | `int` | Class file major version (e.g., 52 for Java 8) [src/org/jetbrains/java/decompiler/struct/StructClass.java:110-110]() |

### Parsing and Creation
The `create` method performs the initial scan of the class file. It uses `DataInputFullStream` to read the header, initialize the `ConstantPool`, and then iterates through interfaces, fields, and methods [src/org/jetbrains/java/decompiler/struct/StructClass.java:53-103]().

### Records Support
For Java 14+ records, `StructClass` provides `getRecordComponents()`, which parses the `StructRecordAttribute` to return a list of `StructRecordComponent` objects [src/org/jetbrains/java/decompiler/struct/StructClass.java:182-186]().

Sources: [src/org/jetbrains/java/decompiler/struct/StructClass.java:53-115]()

## StructMethod: Method and Bytecode Parsing

`StructMethod` represents individual methods. Its primary responsibility is managing method metadata and triggering bytecode expansion.

### Method Attributes and Data Flow
When a class is wrapped for decompilation in `ClassWrapper`, each `StructMethod` is processed. If the method contains code, `MethodProcessorRunnable.codeToJava` is called [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:64-73]().

```mermaid
graph LR
    subgraph "Method Processing Flow"
        CW["ClassWrapper.init()"] --> SM_EXP["StructMethod.expandData()"]
        SM_EXP --> SM_PARSE["StructMethod.parseBytecode()"]
        SM_PARSE --> IS["InstructionSequence"]
        IS --> CFG["ControlFlowGraph"]
        CFG --> MPR["MethodProcessorRunnable.run()"]
    end
```
Sources: [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:48-74](), [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-103]()

### Instruction Parsing
`StructMethod` handles the conversion of raw bytes into an `InstructionSequence`.
- **Code Attribute**: Bytecode is extracted from the `StructCodeAttribute` [src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java:10-10]().
- **Local Variables**: The number of local variable slots is parsed and stored, later used to initialize the `VarProcessor` [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:52-52]().

Sources: [src/org/jetbrains/java/decompiler/struct/StructMethod.java:114-117](), [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:101-103]()

## StructField and StructRecordComponent

- **StructField**: A simple implementation of `StructMember` representing class variables. It includes logic to handle the `ConstantValue` attribute for final static fields [src/org/jetbrains/java/decompiler/struct/StructField.java:18-45]().
- **StructRecordComponent**: Represents components of a Java Record. It stores the component name, descriptor, and associated attributes (like annotations or generic signatures) [src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java:13-25]().

Sources: [src/org/jetbrains/java/decompiler/struct/StructField.java:18-45](), [src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java:13-25]()

## Attribute Parsing and Type Annotations

Attributes provide metadata such as line numbers, local variable names, and annotations.

### Attribute Types
- **StructLocalVariableTableAttribute**: Maps bytecode slots to variable names and types [src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java:31-31]().
- **StructTypeAnnotationAttribute**: Handles JSR-308 type annotations. It tracks the `target_type` (e.g., `METHOD_RETURN_TYPE`, `FIELD`) and the `type_path` for nested types [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java:21-43]().

### Type Annotation Collision
`StructMember` contains logic to determine if an annotation should be placed on the member itself or on its type. `memberAnnCollidesWithTypeAnnotation` checks if a standard annotation is duplicated in the `StructTypeAnnotationAttribute` [src/org/jetbrains/java/decompiler/struct/StructMember.java:75-83]().

Sources: [src/org/jetbrains/java/decompiler/struct/StructMember.java:75-107](), [src/org/jetbrains/java/decompiler/modules/decompiler/typeann/TypeAnnotation.java:93-104]()

## Integration with SSA and Variable Analysis

The structural representation directly feeds the Variable and SSA analysis phases:
1. `ClassWrapper` initializes a `VarProcessor` for every `StructMethod` [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:52-52]().
2. `SSAConstructorSparseEx` uses the `StructMethod` to determine the initial variable map, accounting for `this` and method parameters [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java:55-70]().
3. `SSAUConstructorSparseEx` further refines this by building a `DirectGraph` from the `RootStatement` derived from the method's bytecode [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:81-85]().

Sources: [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:52-53](), [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java:55-70](), [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:81-85]()

---

# Page: Constant Pool and Context Management

# Constant Pool and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/ExceptionHandler.java](src/org/jetbrains/java/decompiler/code/ExceptionHandler.java)
- [src/org/jetbrains/java/decompiler/code/Instruction.java](src/org/jetbrains/java/decompiler/code/Instruction.java)
- [src/org/jetbrains/java/decompiler/code/InstructionSequence.java](src/org/jetbrains/java/decompiler/code/InstructionSequence.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ExceptionRangeCFG.java](src/org/jetbrains/java/decompiler/code/cfg/ExceptionRangeCFG.java)
- [src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java](src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java)
- [src/org/jetbrains/java/decompiler/struct/ContextUnit.java](src/org/jetbrains/java/decompiler/struct/ContextUnit.java)
- [src/org/jetbrains/java/decompiler/struct/IDecompiledData.java](src/org/jetbrains/java/decompiler/struct/IDecompiledData.java)
- [src/org/jetbrains/java/decompiler/struct/StructContext.java](src/org/jetbrains/java/decompiler/struct/StructContext.java)
- [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java](src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java)
- [src/org/jetbrains/java/decompiler/struct/consts/LinkConstant.java](src/org/jetbrains/java/decompiler/struct/consts/LinkConstant.java)
- [src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java](src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java](src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java)
- [src/org/jetbrains/java/decompiler/struct/match/IMatchable.java](src/org/jetbrains/java/decompiler/struct/match/IMatchable.java)
- [src/org/jetbrains/java/decompiler/struct/match/MatchNode.java](src/org/jetbrains/java/decompiler/struct/match/MatchNode.java)
- [src/org/jetbrains/java/decompiler/util/DataInputFullStream.java](src/org/jetbrains/java/decompiler/util/DataInputFullStream.java)
- [src/org/jetbrains/java/decompiler/util/FastFixedSetFactory.java](src/org/jetbrains/java/decompiler/util/FastFixedSetFactory.java)
- [src/org/jetbrains/java/decompiler/util/FastSparseSetFactory.java](src/org/jetbrains/java/decompiler/util/FastSparseSetFactory.java)
- [src/org/jetbrains/java/decompiler/util/SFormsFastMapDirect.java](src/org/jetbrains/java/decompiler/util/SFormsFastMapDirect.java)
- [src/org/jetbrains/java/decompiler/util/StartEndPair.java](src/org/jetbrains/java/decompiler/util/StartEndPair.java)
- [src/org/jetbrains/java/decompiler/util/TextUtil.java](src/org/jetbrains/java/decompiler/util/TextUtil.java)
- [test/org/jetbrains/java/decompiler/roundTrip/JavaWithoutLVTDecompilerTest.java](test/org/jetbrains/java/decompiler/roundTrip/JavaWithoutLVTDecompilerTest.java)
- [testData/manual/results/TestVarArgCalls.dec](testData/manual/results/TestVarArgCalls.dec)
- [testData/roundTrip/java/withoutLVT/results/DeadVariableCode.dec](testData/roundTrip/java/withoutLVT/results/DeadVariableCode.dec)
- [testData/roundTrip/java/withoutLVT/src/DeadVariableCode.java](testData/roundTrip/java/withoutLVT/src/DeadVariableCode.java)

</details>



## Purpose and Scope

This document covers the low-level bytecode structure representation and context management systems in Fernflower. It focuses on how Java class constant pools are parsed and managed, how the decompiler organizes multiple classes into compilation units, and how lazy loading enables efficient memory usage during decompilation.

For details about higher-level class and method structure representation, see [Class and Method Structure](#7.1). For information about how these systems integrate with the overall decompilation workflow, see [Core Decompilation Pipeline](#2).

## System Architecture Overview

The following diagram illustrates the relationship between the management layers and the underlying data structures.

### Component Relationship Diagram

```mermaid
graph TB
    subgraph "Context Management Layer"
        SC["StructContext"]
        CU_FOLDER["ContextUnit (TYPE_FOLDER)"]
        CU_JAR["ContextUnit (TYPE_JAR)"]
        CU_ZIP["ContextUnit (TYPE_ZIP)"]
        IRS["IResultSaver"]
        IDD["IDecompiledData"]
    end
    
    subgraph "Constant Pool Layer"
        CP["ConstantPool"]
        PC["PrimitiveConstant"]
        LC["LinkConstant"]
        PI["PoolInterceptor"]
    end
    
    subgraph "Lazy Loading Layer"
        LL["LazyLoader"]
        Link["LazyLoader.Link"]
        DIFS["DataInputFullStream"]
    end
    
    subgraph "Structure Classes"
        STCl["StructClass"]
        STM["StructMethod"]
    end
    
    SC --> CU_FOLDER
    SC --> CU_JAR
    SC --> CU_ZIP
    SC --> STCl
    CU_FOLDER --> IRS
    CU_JAR --> IRS
    CU_ZIP --> IRS
    CU_FOLDER --> IDD
    
    STCl --> CP
    CP --> PC
    CP --> LC
    CP --> PI
    
    LL --> Link
    LL --> DIFS
    LL --> CP
    LL --> STCl
    
    SC --> LL
    STCl --> STM
```

Sources: [src/org/jetbrains/java/decompiler/struct/StructContext.java:21-35](), [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:21-26](), [src/org/jetbrains/java/decompiler/struct/ContextUnit.java:17-45]()

## Constant Pool Management

### Constant Pool Structure and Parsing

The `ConstantPool` class handles parsing Java bytecode constant pools using a multi-pass approach to resolve dependencies between constants.

### Parsing Logic Flow

```mermaid
graph TD
    subgraph "ConstantPool Parsing Flow"
        Start["DataInputStream"]
        ReadSize["readUnsignedShort() size"]
        FirstPass["First Pass: Read basic constants"]
        SecondPass["Second Pass: Resolve dependencies"]
        GetInterceptor["DecompilerContext.getPoolInterceptor()"]
    end
    
    subgraph "Constant Types (CodeConstants)"
        UTF8["CONSTANT_Utf8"]
        Integer["CONSTANT_Integer"]
        Float["CONSTANT_Float"]
        Long["CONSTANT_Long"]
        Double["CONSTANT_Double"]
        Class["CONSTANT_Class"]
        NameAndType["CONSTANT_NameAndType"]
        Fieldref["CONSTANT_Fieldref"]
        MethodHandle["CONSTANT_MethodHandle"]
    end
    
    subgraph "Resolution Process"
        BitSet0["nextPass[0] BitSet"]
        BitSet1["nextPass[1] BitSet"]
        BitSet2["nextPass[2] BitSet"]
        ResolveConstant["resolveConstant(ConstantPool)"]
    end
    
    Start --> ReadSize
    ReadSize --> FirstPass
    FirstPass --> UTF8
    FirstPass --> Integer
    FirstPass --> Long
    FirstPass --> Class
    FirstPass --> NameAndType
    FirstPass --> Fieldref
    FirstPass --> MethodHandle
    
    Class --> BitSet0
    NameAndType --> BitSet0
    Fieldref --> BitSet1
    MethodHandle --> BitSet2
    
    FirstPass --> SecondPass
    SecondPass --> BitSet0
    BitSet0 --> ResolveConstant
    SecondPass --> BitSet1
    BitSet1 --> ResolveConstant
    SecondPass --> BitSet2
    BitSet2 --> ResolveConstant
    SecondPass --> GetInterceptor
```

The parsing process uses three passes with `BitSet` arrays to track which constants need resolution in each phase [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:31-87](). Long and Double constants consume two pool slots, requiring the loop index to be manually incremented [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:47-55]().

Sources: [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:28-91](), [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:40-78]()

### Constant Pool Access and Interception

The `ConstantPool` provides several access methods that integrate with the renaming system:

| Method | Return Type | Purpose | Interception |
|--------|-------------|---------|--------------|
| `getConstant(int)` | `PooledConstant` | Raw constant access [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:137-139]() | None |
| `getPrimitiveConstant(int)` | `PrimitiveConstant` | Primitive constant with renaming [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:141-154]() | Class names |
| `getLinkConstant(int)` | `LinkConstant` | Link constant with renaming [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:156-177]() | Fields/methods |
| `getClassElement(int, String, int, int)` | `String[]` | Class element with descriptor [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:113-135]() | Full renaming |

The `PoolInterceptor` enables name obfuscation/renaming during decompilation by checking for mapped names before returning strings [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:117-135](), [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:159-177]().

Sources: [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:113-135](), [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:137-177]()

## Context Management System

### StructContext Architecture

`StructContext` serves as the central registry for all classes and compilation units in the decompilation process.

### Data Management Map

```mermaid
graph LR
    subgraph "StructContext Entity Mapping"
        SC["StructContext"]
        UnitsMap["Map units"]
        ClassesMap["Map classes"]
    end
    
    subgraph "Input Operations"
        AddSpace["addSpace(File, boolean)"]
        AddArchive["addArchive(String, File, int, boolean)"]
        AddData["addData(String, String, byte[], boolean)"]
    end
    
    subgraph "Entities"
        CU["ContextUnit"]
        SCl["StructClass"]
    end
    
    AddSpace --> SC
    AddArchive --> SC
    AddData --> SC
    
    SC --> UnitsMap
    SC --> ClassesMap
    
    UnitsMap --> CU
    ClassesMap --> SCl
```

The context maintains two primary maps: one for organizing files into units and another for fast class lookup by qualified name [src/org/jetbrains/java/decompiler/struct/StructContext.java:25-26]().

Sources: [src/org/jetbrains/java/decompiler/struct/StructContext.java:21-35](), [src/org/jetbrains/java/decompiler/struct/StructContext.java:64-124]()

### ContextUnit System

`ContextUnit` represents different types of compilation units with distinct behaviors:

| Unit Type | Constant | Purpose | File Handling |
|-----------|----------|---------|---------------|
| `TYPE_FOLDER` | 0 | Directory structure | Direct file copying |
| `TYPE_JAR` | 1 | JAR archive | Manifest support |
| `TYPE_ZIP` | 2 | ZIP archive | Standard ZIP entries |

The `save()` method handles output generation differently based on unit type. For archives, it uses `resultSaver.createArchive()` and `resultSaver.saveClassEntry()`, while for folders it uses `resultSaver.saveFolder()` and `resultSaver.saveClassFile()` [src/org/jetbrains/java/decompiler/struct/ContextUnit.java:83-143]().

Sources: [src/org/jetbrains/java/decompiler/struct/ContextUnit.java:19-21](), [src/org/jetbrains/java/decompiler/struct/ContextUnit.java:83-143]()

### Class Loading and Organization

The archive processing handles ZIP slip protection and multi-release JAR filtering:

1. **Filtering**: It skips entries starting with `META-INF/versions` to avoid processing duplicate multi-release classes [src/org/jetbrains/java/decompiler/struct/StructContext.java:132]().
2. **Security**: It validates that canonical paths of entries do not escape the target directory [src/org/jetbrains/java/decompiler/struct/StructContext.java:144-146]().
3. **Registration**: For each `.class` entry, it creates a `StructClass`, adds it to the unit, and registers a `LazyLoader.Link` [src/org/jetbrains/java/decompiler/struct/StructContext.java:149-156]().

Sources: [src/org/jetbrains/java/decompiler/struct/StructContext.java:126-166]()

## Lazy Loading System

### LazyLoader and Link Management

`LazyLoader` enables efficient memory usage by loading class data on demand. It maintains a mapping between class names and `Link` objects that describe the source location.

- **Link Types**: Links can point to absolute file paths, archive entries, or raw byte arrays [src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java:133-147]().
- **On-Demand Parsing**: When a class needs to be reloaded, `ContextUnit.reload()` uses the loader to obtain a fresh `DataInputFullStream` for the class [src/org/jetbrains/java/decompiler/struct/ContextUnit.java:62-81]().

Sources: [src/org/jetbrains/java/decompiler/struct/ContextUnit.java:62-81](), [src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java:15-33]()

## Integration with Decompilation Pipeline

The constant pool and context management systems integrate at several key points:

- **Instruction Representation**: The `Instruction` class uses the `ConstantPool` to resolve operand values for group types like `GROUP_INVOCATION` or `GROUP_FIELDACCESS` during `toString()` conversion [src/org/jetbrains/java/decompiler/code/Instruction.java:87-90]().
- **Method Descriptors**: `MethodDescriptor` uses constant pool string data to parse parameter and return types [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java:30-76]().
- **Inheritance Checking**: `StructContext.instanceOf()` resolves the class hierarchy by looking up superclasses in the context's class map [src/org/jetbrains/java/decompiler/struct/StructContext.java:185-195]().

Sources: [src/org/jetbrains/java/decompiler/code/Instruction.java:87-90](), [src/org/jetbrains/java/decompiler/struct/StructContext.java:184-208](), [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java:78-101]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [build.gradle.kts](build.gradle.kts)
- [intellij.java.decompiler.engine.iml](intellij.java.decompiler.engine.iml)
- [intellij.java.decompiler.engine.tests.iml](intellij.java.decompiler.engine.tests.iml)
- [src/org/jetbrains/java/decompiler/main/CancellationManager.java](src/org/jetbrains/java/decompiler/main/CancellationManager.java)
- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java)
- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java)
- [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java](test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java)
- [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java](test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java)
- [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java](test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java)

</details>



This document provides an overview of Fernflower's comprehensive testing infrastructure and validation systems. The testing framework ensures decompilation accuracy by comparing expected "golden" output against actual results, supported by a sophisticated bytecode-to-source mapping system for debugging and verification.

## Test Infrastructure Overview

The testing framework validates decompilation correctness through systematic comparison of expected versus actual decompiled output. The core of the testing logic resides in the `test` directory, utilizing JUnit 5 (Jupiter) to drive execution.

### High-Level Test Components

```mermaid
graph TD
    subgraph "Test Runners"
        A["SingleClassesTest"]
        B["BulkDecompilationTest"]
        C["CancellableTest"]
    end

    subgraph "Infrastructure & Fixtures"
        D["DecompilerTestFixture"]
        E["DecompilerRoundTripTestCase"]
        F["TestConsoleDecompiler"]
    end

    subgraph "Validation & Data"
        G["DecompilerFileComparisonFailedError"]
        H[".dec Golden Files"]
        I["DecompilerTestDataUtil"]
    end

    A --> D
    B --> D
    C --> D
    D --> F
    E --> G
    F --> G
    G --> H
    D --> I
```

The infrastructure uses `DecompilerTestFixture` to set up temporary environments and configure `IFernflowerPreferences` for test runs [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:35-63](). A specialized `TestConsoleDecompiler` extends the standard CLI to handle in-memory bytecode and zip file caching during test execution [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:143-183]().

For details on test data organization and specific test runners, see [Test Infrastructure](#8.1).

**Sources:** [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:28-63](), [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:28-50]()

## Bytecode Source Mapping

The `BytecodeSourceMapper` and `BytecodeMappingTracer` system provides the core functionality for tracking relationships between original bytecode offsets and reconstructed Java source lines. This is critical for generating valid `LineNumberTable` attributes in decompiled classes and for verifying decompiler logic.

### Mapping Data Flow

```mermaid
graph LR
    subgraph "Code Entity Space"
        BC["Bytecode Offsets"]
        TB["TextBuffer"]
        BMT["BytecodeMappingTracer"]
        BSM["BytecodeSourceMapper"]
    end

    subgraph "Output Space"
        DEC[".dec Mapping Block"]
        LNT["LineNumberTable"]
    end

    BC --> BMT
    BMT -- "addMapping()" --> BSM
    TB -- "line tracking" --> BMT
    BSM -- "dumpMapping()" --> DEC
    BSM -- "getOriginalLinesMapping()" --> LNT
```

The system uses a nested map structure to associate class names and method signatures with specific bytecode-to-line correlations [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:18-26]().

For details on the mapping format and the tracer implementation, see [Bytecode Source Mapping](#8.2).

**Sources:** [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:18-42](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:15-54]()

## Validation Systems

### Golden File Comparison
Fernflower uses `.dec` files as "golden" references. These files contain the expected Java source followed by a dump of the bytecode mapping. The `DecompilerFileComparisonFailedError` class implements `FileComparisonData`, allowing IDEs like IntelliJ IDEA to provide a visual diff and a "one-click" update for expected results [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:16-45]().

### Round-Trip Testing
The `DecompilerRoundTripTestCase` facilitates a complex validation flow:
1. Compile source code using a specific compiler (e.g., Javac, ECJ).
2. Decompile the resulting bytecode using Fernflower.
3. Compare the output against expected results [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:41-63]().

### Cancellation & Timeout
To prevent the decompiler from hanging on obfuscated or extremely complex code, the framework includes `CancellationManager`. Tests like `CancellableTest` verify that the engine respects interruption points and timeouts [src/org/jetbrains/java/decompiler/main/CancellationManager.java:8-42]().

**Sources:** [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:39-50](), [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:89-91](), [src/org/jetbrains/java/decompiler/main/CancellationManager.java:44-72]()

## Child Pages
- [Test Infrastructure](#8.1) — Detailed guide to `DecompilerTestFixture`, bulk testing, and test data management.
- [Bytecode Source Mapping](#8.2) — Technical deep-dive into `BytecodeMappingTracer`, line number reconstruction, and the mapping dump format.

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [build.gradle.kts](build.gradle.kts)
- [intellij.java.decompiler.engine.iml](intellij.java.decompiler.engine.iml)
- [intellij.java.decompiler.engine.tests.iml](intellij.java.decompiler.engine.tests.iml)
- [src/org/jetbrains/java/decompiler/main/CancellationManager.java](src/org/jetbrains/java/decompiler/main/CancellationManager.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ClasspathHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ClasspathHelper.java)
- [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java](test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java)
- [test/org/jetbrains/java/decompiler/DecompilerTestDataUtil.java](test/org/jetbrains/java/decompiler/DecompilerTestDataUtil.java)
- [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java](test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java)
- [test/org/jetbrains/java/decompiler/roundTrip/fixtures/Compiler.java](test/org/jetbrains/java/decompiler/roundTrip/fixtures/Compiler.java)
- [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java](test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java)
- [test/org/jetbrains/java/decompiler/roundTrip/fixtures/groovy/GroovyDecompilerRoundTripTestCase.java](test/org/jetbrains/java/decompiler/roundTrip/fixtures/groovy/GroovyDecompilerRoundTripTestCase.java)
- [test/org/jetbrains/java/decompiler/roundTrip/fixtures/java/JavaDecompilerRoundTripTestCase.java](test/org/jetbrains/java/decompiler/roundTrip/fixtures/java/JavaDecompilerRoundTripTestCase.java)

</details>



The Fernflower test infrastructure provides a robust framework for validating decompilation accuracy across various Java versions and compilers. It supports automated comparison of decompiled source against "golden" files, round-trip testing involving multiple compilers (javac, ecj, groovyc), and specialized validation for modern Java features.

## Core Testing Components

The testing system is built upon several key classes that manage the decompilation lifecycle and result validation.

```mermaid
graph TD
    subgraph "Test Execution"
        A["SingleClassesTest / BulkDecompilationTest"] --> B["DecompilerTestFixture"]
        B --> C["TestConsoleDecompiler"]
    end

    subgraph "Validation Engine"
        C --> D["DecompilerFileComparisonFailedError"]
        D --> E["FileComparisonData (IntelliJ Integration)"]
    end

    subgraph "Round-Trip Testing"
        F["DecompilerRoundTripTestCase"] --> G["Compiler Enum"]
        G --> H["javac / ecj / groovyc"]
        H --> I["RoundTripTestUtil"]
    end

    B -.-> J["testData/manual/"]
    F -.-> K["testData/roundTrip/"]
```

Sources: [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:28-32](), [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:28-41](), [test/org/jetbrains/java/decompiler/roundTrip/fixtures/Compiler.java:25-43]()

### DecompilerTestFixture
The `DecompilerTestFixture` is the primary utility for setting up the decompiler environment. It manages temporary directories for output, configures default `IFernflowerPreferences`, and provides file comparison utilities.

- **Environment Setup**: Creates a temporary directory for decompiled files and initializes a `TestConsoleDecompiler` [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:39-63]().
- **Preference Configuration**: Sets default testing flags such as `UNIT_TEST_MODE`, `NEW_LINE_SEPARATOR`, and `LOG_LEVEL` [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:47-55]().
- **Cleanup**: Recursively deletes temporary test artifacts after execution [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:65-74]().

### DecompilerFileComparisonFailedError
This specialized error class facilitates "Golden File" testing. When the decompiler's output differs from the expected `.dec` file, this error is thrown.

- **IntelliJ Integration**: By implementing `FileComparisonData`, it allows the IntelliJ IDEA test runner to show a diff dialog and provide a "one-click" update for the expected golden file [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:16-25]().
- **Content Normalization**: Before comparison, it normalizes line endings (`\r\n` to `\n`) and strips trailing whitespace to prevent false negatives due to platform-specific formatting [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:39-49]().

Sources: [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:1-51]()

## Round-Trip Testing

Round-trip tests verify that Fernflower can handle bytecode generated by different compilers. The `DecompilerRoundTripTestCase` orchestrates the compilation of source files and subsequent decompilation of the resulting class files.

### Supported Compilers
The system uses an abstraction layer to support multiple backends:

| Compiler | Backend Implementation | File Extension |
| :--- | :--- | :--- |
| `JAVAC` | `javax.tools.JavaCompiler` | `.java` |
| `ECJ` | `org.eclipse.jdt.internal.compiler.tool.EclipseCompiler` | `.java` |
| `GROOVYC` | `org.codehaus.groovy.control.CompilationUnit` | `.groovy` |

Sources: [test/org/jetbrains/java/decompiler/roundTrip/fixtures/Compiler.java:26-43]()

### Execution Flow
1. **Source Discovery**: Locates the primary source and any companion files in `testData/roundTrip/` [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:72-88]().
2. **In-Memory Compilation**: Compiles sources into a `Map<String, byte[]>` using the selected `Compiler` [test/org/jetbrains/java/decompiler/roundTrip/fixtures/Compiler.java:63-77]().
3. **Decompilation**: Uses `RoundTripTestUtil.decompileInMemory` to process the bytes without writing to disk [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:89-91]().
4. **Validation**: Compares the result against a compiler-specific expected file (e.g., `MyTest.javac.dec`) or a generic fallback (`MyTest.dec`) [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:46-59]().

## Specialized Test Scenarios

### Cancellable Testing
The infrastructure supports testing the decompiler's responsiveness to cancellation via `CancellationManager`.

- **Timeout Management**: `TimeoutCancellationManager` tracks time spent on individual methods and throws `TimeExceedException` if a threshold is surpassed [src/org/jetbrains/java/decompiler/main/CancellationManager.java:44-72]().
- **Integration**: `DecompilerTestFixture` can be initialized with a custom `CancellationManager` to simulate long-running tasks or interruptions [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:39-63]().

### Bulk and Single Class Tests
- **SingleClassesTest**: Focuses on individual class files to verify specific language features (e.g., records, sealed classes).
- **BulkDecompilationTest**: Processes entire JARs or directories to ensure stability and performance across large codebases.

## Test Data Resolution
The `DecompilerTestDataUtil` class provides a centralized mechanism for finding the `testData` directory across different build environments (IntelliJ project structure vs. standalone Gradle/Bazel builds). It searches multiple relative paths including `community/plugins/java-decompiler/engine/testData` and `plugins/java-decompiler/engine/testData` [test/org/jetbrains/java/decompiler/DecompilerTestDataUtil.java:13-35]().

## Build System Integration
The test suite is integrated into both Gradle and Bazel:
- **Gradle**: Uses `useJUnitPlatform()` and allocates 1024m heap for tests [build.gradle.kts:54-57]().
- **Bazel**: Defines `java-decompiler-engine-tests_test` using the `jps_test` rule, depending on libraries like JUnit 6, ECJ, and Groovy [BUILD.bazel:43-85]().

Sources: [build.gradle.kts:28-37](), [BUILD.bazel:51-70]()

---

# Page: Bytecode Source Mapping

# Bytecode Source Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java)
- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java)

</details>



The bytecode source mapping system tracks the relationship between original Java source code, bytecode instructions, and decompiled output. This system provides essential debugging and verification capabilities for the decompiler by maintaining precise mappings at the instruction level.

## Purpose and Architecture

The mapping system is built around two primary classes: `BytecodeSourceMapper` and `BytecodeMappingTracer`. While `BytecodeMappingTracer` collects data during the decompilation of a single method or class, `BytecodeSourceMapper` aggregates this data into a final report for the entire decompilation unit.

### Core Components and Data Flow

The following diagram illustrates how mapping data flows from the decompilation process into the final storage structures.

**Mapping Collection and Storage**
```mermaid
graph TB
    subgraph "Natural Language Space"
        NL1["Bytecode Offset"]
        NL2["Source Line Number"]
        NL3["Decompiled Line Number"]
    end

    subgraph "Code Entity Space: BytecodeMappingTracer"
        BMT["BytecodeMappingTracer"]
        BMT_M["mapping: Map<Integer, Integer>"]
        BMT_LNT["lineNumberTable: StructLineNumberTableAttribute"]
        BMT_ADD["addMapping(bytecode_offset)"]
    end

    subgraph "Code Entity Space: BytecodeSourceMapper"
        BSM["BytecodeSourceMapper"]
        BSM_M["mapping: Map<String, Map<String, Map<Integer, Integer>>>"]
        BSM_LM["linesMapping: Map<Integer, Integer>"]
        BSM_UL["unmappedLines: Set<Integer>"]
        BSM_DUMP["dumpMapping(TextBuffer, boolean)"]
    end

    NL1 -.-> BMT_ADD
    BMT_ADD --> BMT_M
    BMT_M -- "tracer.getMapping()" --> BSM_M
    BMT_LNT -- "tracer.getOriginalLinesMapping()" --> BSM_LM
    BSM_M --> BSM_DUMP
    BSM_LM --> BSM_DUMP
```
Sources: [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:15-20](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:18-26]()

## BytecodeMappingTracer: Method-Level Tracking

The `BytecodeMappingTracer` is the active agent during the generation of the decompiled text. It tracks the `currentSourceLine` as the `TextBuffer` is populated.

### Key Functions
- **Line Tracking**: `incrementCurrentSourceLine()` is called whenever a newline is appended to the output buffer [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:28-34]().
- **Offset Recording**: `addMapping(int bytecode_offset)` associates a specific bytecode instruction with the line currently being written in the decompiled source [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:36-38]().
- **BitSet Support**: `addMapping(BitSet bytecode_offsets)` allows mapping multiple instructions (e.g., from a complex expression) to a single line [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:40-46]().

### Original Line Reconstruction
The tracer uses the `StructLineNumberTableAttribute` (parsed from the original class file) to bridge decompiled lines back to the original source lines via bytecode offsets.

**Line Reconstruction Logic**
```mermaid
graph TD
    A["BytecodeMappingTracer.getOriginalLinesMapping()"] --> B{"Has lineNumberTable?"}
    B -- "No" --> C["Return empty Map"]
    B -- "Yes" --> D["Iterate Raw Data (Offset, Line)"]
    D --> E["Lookup Offset in local 'mapping'"]
    E -- "Found" --> F["Map Original Line -> New Decompiled Line"]
    E -- "Not Found" --> G["Add to unmappedLines"]
    F --> H["Secondary check: Match remaining decompiler mappings"]
```
Sources: [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:78-108]()

## BytecodeSourceMapper: Aggregation and Output

`BytecodeSourceMapper` stores the final mapping hierarchy and provides methods to serialize this data into the `.dec` file format.

### Mapping Data Structure
The mapper maintains a three-level nested map to organize data by class and method:
`Map<String, Map<String, Map<Integer, Integer>>> mapping` [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:22]().

| Level | Identifier | Purpose |
| :--- | :--- | :--- |
| **Class** | `className` | Top-level grouping by class [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:29](). |
| **Method** | `methodName` | Grouping within class by method signature [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:30](). |
| **Offset** | `bytecodeOffset` | The specific instruction index [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:33](). |
| **Value** | `sourceLine` | The corresponding line in the decompiled output [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:33](). |

### Serialization (dumpMapping)
The `dumpMapping` function writes the collected data into a `TextBuffer`. It can output bytecode offsets as decimal or hexadecimal [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:44-73]().

The output includes:
1.  **Class/Method Mappings**: Detailed instruction-to-line lists [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:51-80]().
2.  **Lines Mapping**: A summary of `Original Line <-> Decompiled Line` [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:83-87]().
3.  **Not Mapped**: A list of original lines that could not be correlated to any decompiled instruction [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:89-96]().

## Integration with Decompilation Units

When multiple classes or inner classes are decompiled into a single file, the `offset_total` field is used to adjust line numbers globally [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:19, 99-101]().

### IDE and Debugger Support
The `getOriginalLinesMapping()` method returns a flat `int[]` containing pairs of `[Original Line, Decompiled Line]`. This array is 1-based and includes the `offset_total` adjustment, making it directly consumable by IDEs for debugger line synchronization [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:106-116]().

Sources: [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:106-116](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:78-108]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [build.gradle.kts](build.gradle.kts)
- [intellij.java.decompiler.engine.iml](intellij.java.decompiler.engine.iml)
- [intellij.java.decompiler.engine.tests.iml](intellij.java.decompiler.engine.tests.iml)
- [src/org/jetbrains/java/decompiler/main/CancellationManager.java](src/org/jetbrains/java/decompiler/main/CancellationManager.java)
- [src/org/jetbrains/java/decompiler/main/EnumProcessor.java](src/org/jetbrains/java/decompiler/main/EnumProcessor.java)
- [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java](src/org/jetbrains/java/decompiler/main/InitializerProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statements.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statements.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java](src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java)
- [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java](test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java)
- [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java](test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java)
- [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java](test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java)

</details>



This document covers the lower-level implementation details of the Fernflower decompiler, focusing on specialized processors that refine and optimize the decompiled code after the main pipeline has processed it, as well as the underlying infrastructure.

For information about the core decompilation pipeline, see [Core Decompilation Pipeline](#2). For details about expression and statement processing, see [Expression System](#3) and [Statement Processing](#4).

## Overview

The implementation details layer consists of specialized processors that operate after the main decompilation pipeline has converted bytecode into an internal representation. These components handle:

- **Code Cleanup**: Removing synthetic methods and fields introduced by the compiler (e.g., `EnumProcessor`).
- **Initialization Processing**: Extracting and organizing field initializers from constructors via `InitializerProcessor`.
- **Control Flow Optimization**: Eliminating redundant loop structures with `EliminateLoopsHelper`.
- **System Services**: Managing renaming via `IdentifierConverter` and handling timeouts through `CancellationManager`.
- **Infrastructure**: The dual build system (Gradle and Bazel) and testing frameworks that ensure decompiler correctness.

### Specialized Processor Integration

```mermaid
graph TB
    subgraph "Main Pipeline [org.jetbrains.java.decompiler.main]"
        A["ClassesProcessor"]
        B["MethodProcessorRunnable"] 
        C["Expression/Statement Processing"]
    end
    
    subgraph "Specialized Processors"
        D["InitializerProcessor"]
        E["EnumProcessor"]
        F["EliminateLoopsHelper"]
        G["IdentifierConverter"]
    end
    
    subgraph "System Infrastructure"
        H["CancellationManager"]
        I["StructContext"]
    end
    
    A --> D
    C --> D
    C --> E
    C --> F
    
    G --> I
    B --> H
    
    D -.-> "extractInitializers()"
    E -.-> "clearEnum()"
    F -.-> "eliminateLoops()"
    G -.-> "rename()"
    H -.-> "checkCanceled()"
```

Sources: [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java:33-48](), [src/org/jetbrains/java/decompiler/main/EnumProcessor.java:17-57](), [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java:43-59](), [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java:38-49](), [src/org/jetbrains/java/decompiler/main/CancellationManager.java:8-23]()

## Core Specialized Processors

### InitializerProcessor
The `InitializerProcessor` extracts field initialization code from constructors and static initializers. It performs "Constructor Lifting" to reorganize `this()` or `super()` calls and field assignments [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java:50-91](). It also hides empty `super()` calls when configured [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java:93-131]().

### EnumProcessor
The `EnumProcessor` handles the special requirements of enum classes by hiding compiler-generated `values()` and `valueOf()` methods [src/org/jetbrains/java/decompiler/main/EnumProcessor.java:26-35](). It also identifies and hides the synthetic array field used to store enum constants [src/org/jetbrains/java/decompiler/main/EnumProcessor.java:51-56]().

### EliminateLoopsHelper
This helper optimizes control flow by removing redundant nested loops that are artifacts of the bytecode-to-statement conversion process [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java:19-42](). It uses `SequenceHelper.condenseSequences()` to clean up the statement graph after elimination [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java:48-55]().

### IdentifierConverter
The `IdentifierConverter` implements `NewClassNameBuilder` to perform bulk renaming of classes, methods, and fields [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java:24-36](). it builds an inheritance tree to ensure consistent renaming across class hierarchies [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java:40-43]().

For further details on these and other specialized components like `IdeaNotNullHelper` or `AssertProcessor`, see [Specialized Processors](#9.1).

## Infrastructure and Build System

The Fernflower project maintains a dual-build configuration to support both standalone development and integration into the IntelliJ IDEA ecosystem.

### Build Systems
- **Gradle**: Uses `build.gradle.kts` for standard builds, defining the `ConsoleDecompiler` as the main class [build.gradle.kts:39-41](). It targets Java 21 [build.gradle.kts:7-10]().
- **Bazel**: Uses `BUILD.bazel` to define `jvm_library` targets like `:engine` and `:java-decompiler-engine-tests` [BUILD.bazel:10-17](), [BUILD.bazel:44-49]().
- **IntelliJ Modules**: `.iml` files (e.g., `intellij.java.decompiler.engine.iml`) define the module structure for the IDE [intellij.java.decompiler.engine.iml:1-19]().

### Testing Framework
The testing infrastructure supports complex validation, including "Round Trip" tests where code is compiled, decompiled, and compared against "golden" `.dec` files [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:41-63]().

| Component | Role | Source |
|-----------|------|--------|
| `DecompilerTestFixture` | Sets up temporary environments for decompilation tests. | [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:28-63]() |
| `DecompilerFileComparisonFailedError` | Specialized error that enables IntelliJ's diff view for test failures. | [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:16-26]() |
| `CancellationManager` | Provides `checkCanceled()` to abort long-running decompilations. | [src/org/jetbrains/java/decompiler/main/CancellationManager.java:8-12]() |

```mermaid
graph LR
    subgraph "Build Artifacts"
        A["fernflower.jar"]
        B["ConsoleDecompiler"]
    end
    
    subgraph "Build Tools"
        C["build.gradle.kts"]
        D["BUILD.bazel"]
        E["intellij.java.decompiler.engine.iml"]
    end
    
    C --> A
    D --> B
    E --> B
    
    subgraph "Test Infrastructure"
        F["DecompilerRoundTripTestCase"]
        G["DecompilerTestFixture"]
        H[".dec Golden Files"]
    end
    
    F --> G
    G --> H
```

For details on the project structure and build configurations, see [Build System and Module Structure](#9.2).

Sources: [BUILD.bazel:1-86](), [build.gradle.kts:1-57](), [intellij.java.decompiler.engine.iml:1-19](), [src/org/jetbrains/java/decompiler/main/CancellationManager.java:1-73](), [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:28-121](), [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:28-185](), [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:1-51]()

---

# Page: Specialized Processors

# Specialized Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [build.gradle.kts](build.gradle.kts)
- [intellij.java.decompiler.engine.iml](intellij.java.decompiler.engine.iml)
- [intellij.java.decompiler.engine.tests.iml](intellij.java.decompiler.engine.tests.iml)
- [src/org/jetbrains/java/decompiler/main/CancellationManager.java](src/org/jetbrains/java/decompiler/main/CancellationManager.java)
- [src/org/jetbrains/java/decompiler/main/EnumProcessor.java](src/org/jetbrains/java/decompiler/main/EnumProcessor.java)
- [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java](src/org/jetbrains/java/decompiler/main/InitializerProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/IdeaNotNullHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/IdeaNotNullHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statements.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statements.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java](src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java)
- [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java](test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java)
- [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java](test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java)
- [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java](test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java)

</details>



This document covers the specialized processors that handle specific aspects of Java decompilation beyond the core pipeline. These processors target particular language constructs, compiler-generated artifacts, and optimization scenarios that require dedicated logic.

## Overview

Specialized processors in Fernflower are focused components that handle specific decompilation tasks. Unlike the main pipeline processors that work on general statement and expression processing, these processors target particular Java language constructs or perform specialized optimizations.

### Component Map: Natural Language to Code Entity Space

The following diagram maps high-level decompilation tasks to the specific classes and methods responsible for them in the codebase.

```mermaid
graph TD
    subgraph "Class-Level Processors"
        C1["InitializerProcessor"]
        C2["EnumProcessor"]
        C3["IdentifierConverter"]
    end
    
    subgraph "Method-Level Processors"
        M1["EliminateLoopsHelper"]
        M2["IdeaNotNullHelper"]
        M3["CancellationManager"]
    end

    subgraph "Utility Helpers"
        U1["Statements"]
    end

    "Field Initialization" --> C1
    "Enum Metadata Cleanup" --> C2
    "Obfuscation Renaming" --> C3
    "Redundant Loop Removal" --> M1
    "IntelliJ @NotNull Removal" --> M2
    "Decompilation Timeout" --> M3
    "Flow Analysis Utils" --> U1

    style C1 stroke-width:2px
    style C2 stroke-width:2px
    style M1 stroke-width:2px
    style M2 stroke-width:2px
```

Sources: [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java:32](), [src/org/jetbrains/java/decompiler/main/EnumProcessor.java:16](), [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java:24](), [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java:17](), [src/org/jetbrains/java/decompiler/modules/decompiler/IdeaNotNullHelper.java:27](), [src/org/jetbrains/java/decompiler/main/CancellationManager.java:8]()

## InitializerProcessor

The `InitializerProcessor` handles extraction of field initializers, constructor optimization, and synthetic member management. It operates on `ClassWrapper` instances to reorganize initialization code for better readability.

### Core Operations

```mermaid
graph LR
    A["extractInitializers()"] --> B["extractStaticInitializers()"]
    A --> C["extractDynamicInitializers()"]
    A --> D["liftConstructor()"]
    A --> E["hideEmptySuper()"]
    
    F["hideInitalizers()"] --> G["Hide synthetic constructors"]
    
    B --> H["Move static field assignments"]
    C --> I["Move instance field assignments"] 
    D --> J["Reorder constructor statements"]
    E --> K["Remove empty super() calls"]
```

Sources: [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java:33-48]()

### Static and Dynamic Initializers
The processor extracts static field initializers from `<clinit>` [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java:34-37]() and instance initializers from `<init>` methods [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java:39-40]().

- **Static Extraction**: Moves assignments from the static block to field declarations if the expression is independent [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java:156-188]().
- **Dynamic Extraction**: Identifies common field assignments across all constructors and moves them to the field declaration [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java:190-220]().
- **Constructor Lifting**: Reorders statements in constructors, ensuring `this()` or `super()` calls are properly positioned [src/org/jetbrains/java/decompiler/main/InitializerProcessor.java:50-91]().

## EnumProcessor

The `EnumProcessor` specializes in cleaning up enum classes by removing synthetic methods and fields automatically generated by the Java compiler.

### Enum Cleanup Operations
The `clearEnum` method targets several specific compiler-generated artifacts:
- **Methods**: Hides `values()` and `valueOf(String)` methods [src/org/jetbrains/java/decompiler/main/EnumProcessor.java:26-35]().
- **Constructors**: Removes the mandatory `super(name, ordinal)` call from enum constructors to match source-level syntax [src/org/jetbrains/java/decompiler/main/EnumProcessor.java:36-47]().
- **Fields**: Hides the synthetic `$VALUES` array field used to back the enum [src/org/jetbrains/java/decompiler/main/EnumProcessor.java:51-56]().

Sources: [src/org/jetbrains/java/decompiler/main/EnumProcessor.java:17-57]()

## IdeaNotNullHelper

This processor removes hardcoded null checks generated by the IntelliJ IDEA compiler for parameters or return values marked with `@NotNull`.

### Removal Logic
- **Parameter Checks**: Searches for `if (param == null) throw new IllegalArgumentException(...)` or calls to `$$$reportNull$$$` at the start of methods [src/org/jetbrains/java/decompiler/modules/decompiler/IdeaNotNullHelper.java:49-144]().
- **Return Checks**: Removes checks applied to the return value before exiting the method [src/org/jetbrains/java/decompiler/modules/decompiler/IdeaNotNullHelper.java:42-44]().
- **Verification**: It verifies that the variable being checked actually has the `org/jetbrains/annotations/NotNull` annotation in the class attributes before removing the code [src/org/jetbrains/java/decompiler/modules/decompiler/IdeaNotNullHelper.java:117-121]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/IdeaNotNullHelper.java:32-47]()

## EliminateLoopsHelper

The `EliminateLoopsHelper` performs control flow optimization by removing redundant nested loops that result from specific bytecode compilation patterns, such as labeled breaks.

### Loop Reduction Process
The algorithm identifies "redundant" loops where a nested loop shares the same header as its parent [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java:88-90](). If the break edges of the inner loop can be safely lifted to the outer loop without increasing label complexity, the inner loop is dissolved [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java:168-184]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java:43-59](), [src/org/jetbrains/java/decompiler/modules/decompiler/EliminateLoopsHelper.java:76-185]()

## IdentifierConverter

`IdentifierConverter` is the engine behind member renaming (de-obfuscation). It implements `NewClassNameBuilder` [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java:24]().

### Data Flow for Renaming

```mermaid
sequenceDiagram
    participant IC as IdentifierConverter
    participant CTX as StructContext
    participant H as IMemberIdentifierRenamer
    participant PI as PoolInterceptor

    IC->>IC: buildInheritanceTree()
    IC->>H: toBeRenamed(CLASS)
    H-->>IC: newClassName
    IC->>PI: addName(old, new)
    IC->>IC: renameInterfaces()
    IC->>IC: renameClasses()
    IC->>CTX: reloadContext()
```

Sources: [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java:38-49](), [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java:147-168]()

## CancellationManager

The `CancellationManager` provides a mechanism to abort decompilation if it exceeds a time limit or is manually cancelled.

- **Timeout Implementation**: `TimeoutCancellationManager` tracks `startMilis` and `maxMilis` [src/org/jetbrains/java/decompiler/main/CancellationManager.java:44-46]().
- **Check Points**: `checkCanceled()` is called throughout the pipeline. If `System.currentTimeMillis() - startMilis > maxMilis`, a `TimeExceedException` is thrown [src/org/jetbrains/java/decompiler/main/CancellationManager.java:53-61]().
- **Lifecycle**: The manager is notified via `startMethod` and `finishMethod` to reset timers for each individual method [src/org/jetbrains/java/decompiler/main/CancellationManager.java:64-72]().

Sources: [src/org/jetbrains/java/decompiler/main/CancellationManager.java:8-42]()

## Statement Utilities

The `Statements` class provides common analysis functions used across specialized processors.

| Function | Description |
| :--- | :--- |
| `findFirstData(Statement)` | Recursively finds the first child statement that contains actual expressions (ignoring empty containers) [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statements.java:12-24](). |
| `isInvocationInitConstructor(...)` | Checks if an `InvocationExprent` is a call to `this()` or `super()` by verifying the instance is the `this` variable [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statements.java:26-37](). |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statements.java:11-38]()

---

# Page: Build System and Module Structure

# Build System and Module Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [build.gradle.kts](build.gradle.kts)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [intellij.java.decompiler.engine.iml](intellij.java.decompiler.engine.iml)
- [intellij.java.decompiler.engine.tests.iml](intellij.java.decompiler.engine.tests.iml)
- [src/org/jetbrains/java/decompiler/main/CancellationManager.java](src/org/jetbrains/java/decompiler/main/CancellationManager.java)
- [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java](test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java)
- [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java](test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java)
- [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java](test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java)

</details>



This document details the build system configuration, module organization, and project structure of the Fernflower Java Decompiler. Fernflower utilizes a dual-build setup, supporting both **Bazel** and **Gradle**, alongside IntelliJ IDEA module files for IDE integration.

## Build System Overview

Fernflower is primarily built using **Bazel** for internal JetBrains ecosystem integration and **Gradle** for standalone development and distribution. Both systems target Java 21 as the minimum compatibility level [build.gradle.kts:8-9]().

### Main Build Targets

The build system defines several key targets in `BUILD.bazel`:

| Target | Type | Purpose |
|--------|------|---------|
| `engine` | `jvm_library` | Main decompiler engine library [BUILD.bazel:10-17]() |
| `engine_resources` | `resourcegroup` | Resource files for the engine [BUILD.bazel:4-8]() |
| `java-decompiler-engine-tests_test_lib` | `jvm_library` | Test library containing test sources [BUILD.bazel:51-70]() |
| `java-decompiler-engine-tests_test` | `jps_test` | Test execution target using JPS runner [BUILD.bazel:82-85]() |

### Build Configuration Architecture

The following diagram maps the build configuration to the source entities:

```mermaid
graph TD
    subgraph "Build Definitions"
        BAZEL["BUILD.bazel"]
        GRADLE["build.gradle.kts"]
    end

    subgraph "Code Entities"
        CONSOLE["ConsoleDecompiler"]
        CANCEL["CancellationManager"]
        ENGINE["Decompiler Engine"]
    end

    BAZEL -- "defines target" --> ENGINE_TARGET["name: 'engine'"]
    ENGINE_TARGET -- "includes" --> CONSOLE
    ENGINE_TARGET -- "includes" --> CANCEL
    
    GRADLE -- "mainClass" --> CONSOLE
    GRADLE -- "compileJava" --> COMPAT["Compatibility: Java 21"]

    subgraph "Testing Entities"
        TEST_LIB["java-decompiler-engine-tests_test_lib"]
        ROUNDTRIP["DecompilerRoundTripTestCase"]
        FIXTURE["DecompilerTestFixture"]
    end

    BAZEL -- "test target" --> TEST_LIB
    TEST_LIB -- "sources" --> ROUNDTRIP
    TEST_LIB -- "sources" --> FIXTURE
```

**Sources:** [BUILD.bazel:1-86](), [build.gradle.kts:1-57](), [src/org/jetbrains/java/decompiler/main/CancellationManager.java:8-12](), [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:28-32]()

## Module Structure

The project is organized into two logical modules: the core engine and the test suite.

### Primary Engine Module

The `engine` module (`intellij.java.decompiler.engine`) encapsulates the core logic:

- **Module Name**: `intellij.java.decompiler.engine` [BUILD.bazel:12]()
- **Visibility**: Public [BUILD.bazel:13]()
- **Source Sets**: Includes Java, Kotlin, and `.form` files from the `src/` directory [BUILD.bazel:14](), [build.gradle.kts:14]()
- **Resources**: Bundles all files in the `resources/` directory, stripping the prefix for the final artifact [BUILD.bazel:4-8]()

### Test Module

The test infrastructure is separated to manage heavy dependencies like JUnit 6 and the Eclipse compiler (ECJ) used for round-trip validation:

- **Module Name**: `intellij.java.decompiler.engine.tests` [BUILD.bazel:46]()
- **Associates**: The test library is "associated" with the engine, allowing access to package-private members [BUILD.bazel:55-58]()
- **Dependencies**: Includes `junit6`, `eclipse` (ECJ), and `groovy` [BUILD.bazel:63-67](), [build.gradle.kts:30-35]()

**Sources:** [BUILD.bazel:10-22](), [BUILD.bazel:44-70](), [intellij.java.decompiler.engine.iml:1-19]()

## Directory Organization

Fernflower uses a standard project layout, with specialized directories for test data.

### Project Layout

```mermaid
graph TD
    ROOT["/ (Project Root)"]
    ROOT --> SRC["src/ (Engine Sources)"]
    ROOT --> TEST["test/ (Test Sources)"]
    ROOT --> RES["resources/ (Engine Resources)"]
    ROOT --> GRADLE_DIR["gradle/ (Wrapper & Config)"]

    subgraph "Source Files"
        SRC --> MAIN_PKG["org.jetbrains.java.decompiler.main"]
        MAIN_PKG --> CANCEL_MGR["CancellationManager.java"]
    end

    subgraph "Test Infrastructure"
        TEST --> RT_TEST["roundTrip/fixtures"]
        RT_TEST --> RT_CASE["DecompilerRoundTripTestCase.java"]
        TEST --> MAN_TEST["manual/fixtures"]
        MAN_TEST --> TEST_FIX["DecompilerTestFixture.java"]
    end
```

### Key Build Files

| File | Role |
|------|------|
| `BUILD.bazel` | Primary Bazel build definitions [BUILD.bazel:1]() |
| `build.gradle.kts` | Standalone Gradle build script [build.gradle.kts:2]() |
| `gradlew` / `gradlew.bat` | Gradle wrapper scripts for POSIX and Windows [gradlew:1](), [gradlew.bat:1]() |
| `intellij.java.decompiler.engine.iml` | IntelliJ IDEA module configuration [intellij.java.decompiler.engine.iml:2]() |

**Sources:** [src/org/jetbrains/java/decompiler/main/CancellationManager.java:2-8](), [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:28](), [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:28]()

## Gradle Build Configuration

The Gradle setup is optimized for producing a standalone "Fernflower" jar and executable.

- **Application**: The `mainClass` is set to `org.jetbrains.java.decompiler.main.decompiler.ConsoleDecompiler` [build.gradle.kts:40]().
- **Artifact**: The `jar` task produces `fernflower.jar` with the appropriate `Main-Class` manifest attribute [build.gradle.kts:47-52]().
- **Testing**: Configured to use the JUnit Platform with a 1024MB max heap size [build.gradle.kts:54-57]().
- **Dependencies**: Pulls `annotations` and test libraries from Maven Central and the JetBrains IntelliJ repository [build.gradle.kts:21-37]().

**Sources:** [build.gradle.kts:21-57](), [gradle/wrapper/gradle-wrapper.properties:3]()

## External Dependencies

The build systems manage a variety of libraries required for compilation and rigorous testing.

### Runtime Dependencies
- **JetBrains Annotations**: Used throughout the codebase for nullability and API status [BUILD.bazel:16](), [build.gradle.kts:29](), [src/org/jetbrains/java/decompiler/main/CancellationManager.java:4-5]().

### Test-Time Dependencies
- **JUnit 6**: The primary testing framework [BUILD.bazel:63](), [build.gradle.kts:31]().
- **Eclipse JDT (ECJ)**: Used to compile source code during round-trip tests to verify decompiler output [BUILD.bazel:66](), [build.gradle.kts:34](), [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:41]().
- **Groovy**: Required for specific test scenarios [BUILD.bazel:67](), [build.gradle.kts:35]().
- **IntelliJ Java RT**: Provides `FileComparisonData` to enable rich diffing in the IDE when tests fail [build.gradle.kts:36](), [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:4]().

**Sources:** [BUILD.bazel:59-68](), [build.gradle.kts:28-37](), [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:16]()

## Build Process Integration

### IDE Integration
The project maintains `.iml` files to ensure that developers using IntelliJ IDEA have a consistent experience. The `intellij.java.decompiler.engine.iml` file specifies source folders, resource folders, and library dependencies that mirror the Bazel and Gradle configurations [intellij.java.decompiler.engine.iml:5-17]().

### Auto-Generated Sections
The `BUILD.bazel` file contains markers like `### auto-generated section build intellij.java.decompiler.engine start`. These indicate that parts of the Bazel configuration are managed by internal JetBrains tooling to keep it synchronized with the IntelliJ project structure [BUILD.bazel:1-2](), [BUILD.bazel:37]().

**Sources:** [BUILD.bazel:1-86](), [intellij.java.decompiler.engine.iml:1-20]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/CodeConstants.java](src/org/jetbrains/java/decompiler/code/CodeConstants.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/AssertProcessor.java](src/org/jetbrains/java/decompiler/main/AssertProcessor.java)
- [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java](src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java)
- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java](src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java](src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java](src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java)
- [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java](src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)
- [src/org/jetbrains/java/decompiler/util/InterpreterUtil.java](src/org/jetbrains/java/decompiler/util/InterpreterUtil.java)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the Fernflower decompiler. It serves as a technical reference for onboarding engineers to understand the mapping between high-level decompilation concepts and their implementation in the code.

## Core Domain Terms

| Term | Definition | Key Code Pointers |
| :--- | :--- | :--- |
| **Exprent** | Short for "Expression". The base class for all code elements that yield a value or perform an operation within a statement. | `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:30-30]()` |
| **Statement** | A high-level control flow unit (e.g., `IfStatement`, `DoStatement`). Statements form a hierarchical tree representing the program structure. | `[src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:36-36]()` |
| **Struct** | Classes prefixed with `Struct` represent the raw, static structure of the Java class file as parsed from bytecode. | `[src/org/jetbrains/java/decompiler/struct/StructClass.java:27-27]()`, `[src/org/jetbrains/java/decompiler/struct/StructMethod.java:25-25]()` |
| **Wrapper** | Classes ending in `Wrapper` contain the state of a class or method during the active decompilation process, including the statement graph and variable analysis. | `[src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:29-29]()`, `[src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java:18-18]()` |
| **LVT** | Local Variable Table. A bytecode attribute used to recover original variable names and scopes. | `[src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java:13-13]()` |
| **SSA** | Static Single Assignment. A form where every variable is assigned exactly once. Fernflower uses a sparse SSA representation for type inference. | `[src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java:31-31]()` |

**Sources:** `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java]()`, `[src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java]()`, `[src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java]()`

---

## Technical Jargon & Abbreviations

### CFG (Control Flow Graph)
The initial representation of a method's logic, consisting of `BasicBlock` objects connected by edges. It is constructed directly from the `InstructionSequence` of a `StructMethod`.
*   **Implementation:** `[src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:32-32]()`
*   **Data Flow:** `ControlFlowGraph` -> `DomHelper` (Dominance analysis) -> `Statement` hierarchy.

### VarVersion
A pair consisting of a variable index and a version number. Used during SSA construction and variable renaming to distinguish between different usages of the same stack slot or local variable index.
*   **Implementation:** `[src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersion.java:10-10]()`
*   **Usage in Code:** `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:147-149]()`

### Exprent Types
Fernflower categorizes expressions into specific types for specialized processing:
*   **InvocationExprent:** Represents method calls (`invokevirtual`, `invokestatic`, etc.). `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:43-43]()`
*   **NewExprent:** Represents object or array instantiation. `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:30-30]()`
*   **FunctionExprent:** Represents operators like `+`, `-`, `&&`, and casts. `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:29-29]()`
*   **ConstExprent:** Represents literal values (null, numbers, strings). `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:31-31]()`

**Sources:** `[src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java]()`

---

## System Architecture Diagrams

### From Bytecode Structure to Decompiled Source
The following diagram illustrates how the system transitions from "Natural Language" domain concepts to specific "Code Entities" during the high-level decompilation flow.

**Decompilation Entity Mapping**
```mermaid
graph TD
    subgraph "Bytecode Representation Space"
        A["Class File"] -- "parsed into" --> B["StructClass"]
        C["Method Body"] -- "parsed into" --> D["StructMethod"]
        E["Bytecode Instructions"] -- "wrapped in" --> F["InstructionSequence"]
    end

    subgraph "Processing & Analysis Space"
        B -- "managed by" --> G["ClassWrapper"]
        D -- "processed by" --> H["MethodProcessorRunnable"]
        F -- "converted to" --> I["ControlFlowGraph"]
        I -- "structured into" --> J["RootStatement"]
    end

    subgraph "Output Generation Space"
        J -- "serialized by" --> K["ClassWriter"]
        K -- "writes to" --> L["TextBuffer"]
        L -- "final result" --> M["Java Source Code"]
    end

    style B font-weight:bold
    style G font-weight:bold
    style H font-weight:bold
    style J font-weight:bold
```
**Sources:** `[src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:29-34]()`, `[src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:49-58]()`, `[src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:55-57]()`, `[src/org/jetbrains/java/decompiler/main/ClassWriter.java:18-18]()`

### Expression System Hierarchy
This diagram maps Java language expressions to the `Exprent` hierarchy in the codebase.

**Expression Entity Association**
```mermaid
graph TD
    subgraph "Language Concept"
        LC1["Method Call"]
        LC2["Object Creation"]
        LC3["Math/Logic Ops"]
        LC4["Variable Access"]
        LC5["Constants"]
    end

    subgraph "Code Entity (Exprent Subclasses)"
        E1["InvocationExprent"]
        E2["NewExprent"]
        E3["FunctionExprent"]
        E4["VarExprent"]
        E5["ConstExprent"]
    end

    LC1 --> E1
    LC2 --> E2
    LC3 --> E3
    LC4 --> E4
    LC5 --> E5

    E1 & E2 & E3 & E4 & E5 -- "Inherit from" --> BASE["Exprent"]
```
**Sources:** `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:30-30]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:43-43]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:30-30]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:29-29]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:40-40]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:31-31]()`

---

## Key Processing Classes

### ClassesProcessor
The central coordinator for loading and processing classes. It maintains the `ClassNode` tree which represents the relationship between outer classes, inner classes, and lambdas.
*   **Code Pointer:** `[src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:32-32]()`
*   **Key Function:** `loadClasses(IMemberIdentifierRenamer helper)` parses the input and initializes the node structure. `[src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:124-124]()`

### MethodProcessorRunnable
A task-based processor that handles the decompilation of a single method. It executes the pipeline: CFG construction -> Structuring -> Variable Analysis -> SSA.
*   **Code Pointer:** `[src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:49-49]()`
*   **Key Function:** `codeToJava(...)` is the entry point for the method decompilation logic. `[src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-96]()`

### DecompilerContext
A thread-local container that holds the current state of the decompiler, including preferences, the current `StructContext`, and the `CancellationManager`.
*   **Code Pointer:** `[src/org/jetbrains/java/decompiler/main/DecompilerContext.java:23-23]()`
*   **Usage:** Used throughout the codebase to access shared services without passing them through every function signature.

**Sources:** `[src/org/jetbrains/java/decompiler/main/ClassesProcessor.java]()`, `[src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java]()`, `[src/org/jetbrains/java/decompiler/main/DecompilerContext.java]()`