<!-- source: DeepWiki mcp.deepwiki.com · repo Vineflower/vineflower · page 4 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/net/fabricmc/fernflower/api/IFabricResultSaver.java](src/net/fabricmc/fernflower/api/IFabricResultSaver.java)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/main/extern/IIdentifierRenamer.java](src/org/jetbrains/java/decompiler/main/extern/IIdentifierRenamer.java)
- [src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java](src/org/jetbrains/java/decompiler/main/extern/IResultSaver.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java](src/org/jetbrains/java/decompiler/modules/renamer/IdentifierConverter.java)
- [src/org/jetbrains/java/decompiler/struct/ContextUnit.java](src/org/jetbrains/java/decompiler/struct/ContextUnit.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructContext.java](src/org/jetbrains/java/decompiler/struct/StructContext.java)
- [src/org/jetbrains/java/decompiler/struct/StructField.java](src/org/jetbrains/java/decompiler/struct/StructField.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java](src/org/jetbrains/java/decompiler/struct/StructRecordComponent.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructCodeAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/attr/StructSourceFileAttribute.java](src/org/jetbrains/java/decompiler/struct/attr/StructSourceFileAttribute.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java](src/org/jetbrains/java/decompiler/struct/lazy/LazyLoader.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)

</details>



This document provides an overview of the core components that make up the Vineflower decompiler. It covers the foundational elements of the system that are critical to understanding how the decompilation process works, from bytecode intake to Java source output.

## Core Component Architecture

The following diagram shows the key components of Vineflower and their relationships, bridging the conceptual stages to the specific classes implementing them.

```mermaid
graph TD
    subgraph "Bytecode Loading Space"
        Input["Class Files/JARs"] --> ConsoleDecompiler["ConsoleDecompiler"]
        ConsoleDecompiler --> Fernflower["Fernflower"]
        Fernflower --> SC["StructContext"]
        SC --> CU["ContextUnit"]
        CU --> SCl["StructClass"]
        SCl --> SM["StructMethod"]
    end
    
    subgraph "Structural Analysis Space"
        SCl --> CP["ClassesProcessor"]
        CP --> CN["ClassNode"]
        CN --> CW["ClassWrapper"]
        SM --> MW["MethodWrapper"]
        MW --> MP["MethodProcessor.codeToJava()"]
    end
    
    subgraph "Transformation Space"
        MP --> CFG["ControlFlowGraph"]
        CFG --> DH["DomHelper"]
        DH --> ST["Statement Hierarchy"]
        ST --> EP["ExprProcessor"]
        EP --> EX["Exprent Tree"]
    end
    
    subgraph "Variable & Output Space"
        EX --> SVP["StackVarsProcessor"]
        SVP --> VP["VarProcessor"]
        VP --> VTP["VarTypeProcessor"]
        ST --> CWr["ClassWriter"]
        EX --> CWr
        CWr --> Output["Java Source Files"]
    end

    DecompilerContext["DecompilerContext"] -.-> Fernflower
    DecompilerContext -.-> CP
    DecompilerContext -.-> MP
```

Sources: [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](), [src/org/jetbrains/java/decompiler/main/Fernflower.java](), [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:44-48](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:52](), [src/org/jetbrains/java/decompiler/struct/StructContext.java:27](), [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:23]()

## Key Subsystems

### 1. Bytecode Structures (`struct/`)
The structure system represents the raw bytecode entities as parsed from class files.
- `StructContext`: The global container for all loaded classes, managing `ContextUnit` instances [src/org/jetbrains/java/decompiler/struct/StructContext.java:27-55]().
- `StructClass`: High-level representation of a class file, including its constant pool, fields, and methods [src/org/jetbrains/java/decompiler/struct/StructClass.java:53-109]().
- `StructMethod`: Contains the raw bytecode and exception tables for a method [src/org/jetbrains/java/decompiler/struct/StructMethod.java:36-59]().
- `StructGeneralAttribute`: The base for all class file attributes (e.g., `Code`, `Signature`, `InnerClasses`) [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java:20-45]().

For details, see [Bytecode Structures](#4.4).

### 2. Control Flow Analysis
This subsystem converts linear bytecode into a structured graph.
- `ControlFlowGraph`: A graph of `BasicBlock` objects representing the method's execution paths.
- `DomHelper`: Analyzes dominance and post-dominance to identify high-level control structures [src/org/jetbrains/java/decompiler/main/ClassWriter.java:103]().
- `DirectGraph`: A simplified graph used specifically for data flow analysis.

For details, see [Control Flow Analysis](#4.1).

### 3. Statement Transformation
The statement system transforms the control flow graph into a hierarchy of structured Java statements.
- `Statement`: The abstract base for constructs like `IfStatement`, `DoStatement`, and `SwitchStatement` [src/org/jetbrains/java/decompiler/main/ClassWriter.java:27]().
- `MergeHelper` & `IfHelper`: Utility classes used in `MethodProcessor.codeToJava` to refine and simplify statement structures [src/org/jetbrains/java/decompiler/main/ClassWriter.java:103]().

For details, see [Statement Transformation](#4.2).

### 4. Variable Processing
This system handles variable recovery, type inference, and naming.
- `VarProcessor`: Coordinates variable versioning and naming [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:12-13]().
- `VarTypeProcessor`: Performs type inference based on usage patterns.
- `SSAUConstructor`: Builds the Static Single Assignment form required for accurate data flow analysis.

For details, see [Variable Processing](#4.3).

## The Decompiler Context

`DecompilerContext` is a thread-local singleton that provides global access to the current decompilation state [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:64-66](). It acts as the primary registry for:
- **Options**: Accessing user preferences via `getOption(String)` [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:121-123]().
- **State**: Tracking the `CURRENT_CLASS`, `CURRENT_METHOD_WRAPPER`, and `CURRENT_VAR_PROCESSOR` [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:24-28]().
- **Services**: Providing access to the `StructContext`, `ClassesProcessor`, and `IFernflowerLogger` [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:138-148]().

## Output Generation (`ClassWriter`)

The `ClassWriter` class implements `StatementWriter` and serves as the final serialization stage [src/org/jetbrains/java/decompiler/main/ClassWriter.java:52](). It iterates through the `ClassNode` hierarchy, invoking late-stage processors like `InitializerProcessor` and `EnumProcessor` before writing the final source code to a `TextBuffer` [src/org/jetbrains/java/decompiler/main/ClassWriter.java:128-140]().

### Late-Stage Refinement
Even during writing, Vineflower performs final simplifications:
- `SwitchHelper.simplifySwitches`: Late-stage switch refinement [src/org/jetbrains/java/decompiler/main/ClassWriter.java:97]().
- `IfHelper.prettifyIfs`: Final conditional cleanup [src/org/jetbrains/java/decompiler/main/ClassWriter.java:103]().

Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:88-146](), [src/org/jetbrains/java/decompiler/main/DecompilerContext.java:71-103]()

---

