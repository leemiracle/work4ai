<!-- source: DeepWiki mcp.deepwiki.com · repo leibnitz27/cfr · page 3 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/Driver.java](src/org/benf/cfr/reader/Driver.java)
- [src/org/benf/cfr/reader/Main.java](src/org/benf/cfr/reader/Main.java)
- [src/org/benf/cfr/reader/PluginRunner.java](src/org/benf/cfr/reader/PluginRunner.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java](src/org/benf/cfr/reader/bytecode/CodeAnalyser.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)
- [src/org/benf/cfr/reader/state/ClassFileRelocator.java](src/org/benf/cfr/reader/state/ClassFileRelocator.java)
- [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java](src/org/benf/cfr/reader/state/ClassFileSourceImpl.java)
- [src/org/benf/cfr/reader/state/DCCommonState.java](src/org/benf/cfr/reader/state/DCCommonState.java)
- [src/org/benf/cfr/reader/util/DecompilerComment.java](src/org/benf/cfr/reader/util/DecompilerComment.java)
- [src/org/benf/cfr/reader/util/DecompilerComments.java](src/org/benf/cfr/reader/util/DecompilerComments.java)
- [src/org/benf/cfr/reader/util/MiscConstants.java](src/org/benf/cfr/reader/util/MiscConstants.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java](src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java)
- [src/org/benf/cfr/reader/util/getopt/MutableOptions.java](src/org/benf/cfr/reader/util/getopt/MutableOptions.java)
- [src/org/benf/cfr/reader/util/getopt/Options.java](src/org/benf/cfr/reader/util/getopt/Options.java)
- [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java](src/org/benf/cfr/reader/util/getopt/OptionsImpl.java)
- [src/org/benf/cfr/reader/util/output/DumperFactory.java](src/org/benf/cfr/reader/util/output/DumperFactory.java)

</details>





## Purpose and Scope

This document provides a high-level architectural overview of CFR (Class File Reader), a Java decompiler. It explains the major system components, their responsibilities, and how they interact to transform Java bytecode into readable Java source code. The architecture follows a classic compiler design with distinct phases: **loading**, **analysis**, **transformation**, and **code generation**.

For detailed information about specific subsystems:
- For the major subsystems and their roles, see [System Components](#3.1)
- For the end-to-end data flow and intermediate representations, see [Data Flow and Pipeline](#3.2)
- For the fundamental base classes and interfaces, see [Key Abstractions](#3.3)

---

## System Overview

CFR's architecture centers around a multi-stage transformation pipeline that progressively refines bytecode into structured Java code. The system is designed to be **recoverable** at each stage—if analysis fails, it attempts up to 10 different recovery strategies with progressively more aggressive options.

### System Component Diagram

```mermaid
graph TB
    subgraph "Entry Layer"
        Main["Main.main<br/>(CLI Entry)"]
        Plugin["PluginRunner<br/>(Programmatic API)"]
        GetOpt["GetOptParser"]
        Options["OptionsImpl"]
    end
    
    subgraph "State Management"
        Driver["Driver<br/>doClass/doJar"]
        DCState["DCCommonState"]
        ClassSource["ClassFileSourceImpl"]
        ClassCache["ClassCache"]
    end
    
    subgraph "Core Entity Layer"
        ClassFile["ClassFile"]
        Method["Method"]
        Field["ClassFileField"]
    end
    
    subgraph "Analysis Pipeline"
        CodeAnalyser["CodeAnalyser<br/>(Pipeline Orchestrator)"]
        Op01["Op01WithProcessedDataAndByteJumps<br/>(Raw Graph)"]
        Op02["Op02WithProcessedDataAndRefs<br/>(Stack Analysis)"]
        Op03["Op03SimpleStatement<br/>(SSA/Control Flow)"]
        Op04["Op04StructuredStatement<br/>(AST/Structure)"]
    end
    
    subgraph "Output Layer"
        Dumper["ClassFileDumper"]
        Factory["DumperFactory"]
    end
    
    Main --> GetOpt
    Plugin --> Options
    GetOpt --> Options
    Main --> Driver
    Plugin --> Driver
    
    Driver --> DCState
    DCState --> ClassSource
    DCState --> ClassCache
    
    ClassSource --> ClassFile
    ClassFile --> Method
    ClassFile --> Field
    
    Method --> CodeAnalyser
    
    CodeAnalyser --> Op01
    Op01 --> Op02
    Op02 --> Op03
    Op03 --> Op04
    
    Op04 --> Dumper
    Dumper --> Factory
```

**Sources:** [src/org/benf/cfr/reader/Main.java:26-56](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:81-97](), [src/org/benf/cfr/reader/entities/ClassFile.java:91-110]()

---

## Entry Points and Configuration

CFR provides two primary entry points for decompilation:

### Command-Line Interface

The `Main` class provides the CLI entry point. It uses `GetOptParser` to parse command-line arguments into an `Options` instance, then delegates to `Driver` for processing [src/org/benf/cfr/reader/Main.java:26-56]().

### Programmatic API

The `PluginRunner` class provides a programmatic API for embedding CFR in other applications. It allows passing options as a map and handles the interaction with the `CfrDriver` [src/org/benf/cfr/reader/Main.java:53-54]().

### Configuration System

Configuration is managed through `OptionsImpl`, which defines the available flags and their default values [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:15-16](). Options control everything from output formatting to recovery strategies, such as `RECOVER_TYPECLASHES` or `SUGAR_ASSERTS` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-103]().

---

## Class Loading and State Management

### DCCommonState: Central State Container

`DCCommonState` serves as the central coordinator for decompilation state. It manages the `ClassCache`, the `Options` instance, and the global analysis state [src/org/benf/cfr/reader/Main.java:5-9]().

### ClassFile Entity

The `ClassFile` class represents a parsed class file. It holds the `ConstantPool`, fields, methods, and attributes [src/org/benf/cfr/reader/entities/ClassFile.java:101-112](). It acts as the container for all metadata recovered from the bytecode before and during analysis.

**Sources:** [src/org/benf/cfr/reader/entities/ClassFile.java:91-121](), [src/org/benf/cfr/reader/entities/Method.java:90-104]()

---

## Core Analysis Pipeline

The **most critical system** in CFR is the bytecode transformation pipeline orchestrated by `CodeAnalyser` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:81](). It transforms bytecode through four intermediate representations (IR):

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Input"
        Bytecode["AttributeCode<br/>(Raw Bytecode)"]
    end
    
    subgraph "Stage 1: Op01"
        Op01["Op01WithProcessedDataAndByteJumps<br/>(JVMInstr + Offsets)"]
    end
    
    subgraph "Stage 2: Op02"
        Op02["Op02WithProcessedDataAndRefs"]
        Stack["StackSim<br/>(Stack Simulation)"]
        Except["ExceptionAggregator"]
    end
    
    subgraph "Stage 3: Op03"
        Op03["Op03SimpleStatement"]
        SSA["SSAIdentifiers"]
        Rewriters["Op03Rewriters<br/>(Loop/Switch/Cond)"]
    end
    
    subgraph "Stage 4: Op04"
        Op04["Op04StructuredStatement"]
        AST["StructuredStatement<br/>(Block/If/While)"]
    end
    
    Bytecode --> Op01
    Op01 --> Op02
    Op02 --> Stack
    Op02 --> Except
    Op02 --> Op03
    Op03 --> SSA
    Op03 --> Rewriters
    Rewriters --> Op04
    Op04 --> AST
```

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:6-10](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:21-24]()

### Recovery System

When analysis fails, `CodeAnalyser` uses a sophisticated recovery system with multiple `RecoveryOptions` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-110](). If a stage throws a `ConfusedCFRException`, the decompiler rolls back and tries again with more aggressive settings, often adding `DecompilerComment` warnings to the output [src/org/benf/cfr/reader/util/DecompilerComment.java:10-47]().

---

## Type System

CFR implements a sophisticated type system centered around `JavaTypeInstance`. It supports primitives (`RawJavaType`), reference types, and complex generics [src/org/benf/cfr/reader/entities/ClassFile.java:16-20]().

### Type Resolution

Types are often inferred using `InferredJavaType`. The system handles type clashes and generic binding through components like `GenericTypeBinder` [src/org/benf/cfr/reader/entities/ClassFile.java:14]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:68-73](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:25-26]()

---

## Data Flow Summary

The following diagram maps the transition from raw bytecode to structured Java code, associating internal system names with their code entities.

```mermaid
graph LR
    subgraph "Bytecode Space"
        BC["raw bytes"]
        CP["ConstantPool"]
        Instr["JVMInstr"]
    end

    subgraph "OpGraph Space"
        O1["Op01WithProcessedDataAndByteJumps"]
        O2["Op02WithProcessedDataAndRefs"]
        O3["Op03SimpleStatement"]
    end

    subgraph "Structured Space"
        O4["Op04StructuredStatement"]
        SS["StructuredStatement"]
        DUMP["Dumper"]
    end

    BC -->|ContiguousEntityFactory| CP
    CP -->|Op01 Factory| O1
    O1 -->|Stack Analysis| O2
    O2 -->|SSA Assignment| O3
    O3 -->|Control Flow Structuring| O4
    O4 -->|AST Transformation| SS
    SS -->|ClassFileDumper| DUMP
```

**Sources:** [src/org/benf/cfr/reader/entities/ClassFile.java:93-101](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:87-93](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:75-82]()

For details, see [Data Flow and Pipeline](#3.2).

---

