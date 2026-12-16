<!-- source: DeepWiki mcp.deepwiki.com · repo JetBrains/fernflower · page 2 Core Decompilation Pipeline · fetched 2026-11-16 -->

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

