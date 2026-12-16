<!-- source: DeepWiki mcp.deepwiki.com · repo worawit/blutter · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [blutter.py](blutter.py)
- [blutter/CMakeLists.txt](blutter/CMakeLists.txt)
- [blutter/src/CodeAnalyzer.cpp](blutter/src/CodeAnalyzer.cpp)
- [blutter/src/main.cpp](blutter/src/main.cpp)

</details>



This page provides a comprehensive overview of the Blutter system architecture, detailing how various components work together to analyze Flutter applications. For information about installing and using Blutter, see [Installation and Setup](#1.1) and [Usage Guide](#1.2).

## Overview

Blutter is a reverse engineering tool designed to analyze Flutter applications by decompiling and transforming the ARM64 machine code in `libapp.so` into more human-readable formats. The system employs a multi-stage pipeline that extracts Dart types, disassembles code, generates an intermediate language representation, and produces various outputs for further analysis.

## High-Level Architecture

### Core System Components

```mermaid
graph TD
    blutter_py["blutter.py"] --> dartvm_fetch["dartvm_fetch_build.py"]
    blutter_py --> blutter_bin["blutter executable"]
    
    blutter_bin --> DartLoader["DartLoader"]
    blutter_bin --> DartApp["DartApp"]
    DartApp --> DartTypeDb["DartTypeDb"]
    DartApp --> ObjectPool["Object Pool"]
    
    DartApp --> CodeAnalyzer["CodeAnalyzer"]
    CodeAnalyzer --> Disassembler["Disassembler_arm64"]
    CodeAnalyzer --> IL["Intermediate Language"]
    
    DartApp --> DartDumper["DartDumper"]
    DartDumper --> FridaWriter["FridaWriter"]
    DartDumper --> IDA["IDA Pro Integration"]
    
    subgraph "Input"
        libapp["libapp.so"]
        libflutter["libflutter.so"]
    end
    
    subgraph "Output"
        asm["Assembly with symbols"]
        frida["Frida script"]
        ida_script["IDA Python script"]
        obj_dump["Object Pool dump"]
    end
    
    libapp --> blutter_py
    libflutter --> blutter_py
    
    DartDumper --> asm
    DartDumper --> obj_dump
    FridaWriter --> frida
    DartDumper --> ida_script
```

Sources:
- [blutter.py:1-46]()
- [blutter/src/CodeAnalyzer_arm64.cpp:1-34]()
- [blutter/src/DartDumper.cpp:1-15]()

Blutter consists of these key components:

1. **Python Frontend (`blutter.py`)**: Entry point script that:
   - Extracts libraries from APKs
   - Detects Dart version
   - Builds/uses the appropriate Blutter executable
   - Orchestrates the analysis process

2. **Build System (`dartvm_fetch_build.py`)**: Fetches and builds the appropriate Dart VM libraries needed for analysis.

3. **Core Analysis Engine**:
   - **DartLoader**: Loads Dart application code from the provided libraries
   - **DartApp**: Manages the application structure (classes, functions, types)
   - **DartTypeDb**: Handles Dart type information
   - **ObjectPool**: Manages shared objects used by the application
   - **CodeAnalyzer**: Analyzes code, performing disassembly and IL generation

4. **Output Generation**:
   - **DartDumper**: Generates various outputs
   - **FridaWriter**: Creates Frida scripts for dynamic analysis
   - **IDA Integration**: Produces IDA Pro scripts for static analysis

### Analysis Pipeline and Data Flow

```mermaid
flowchart TD
    Flutter["Flutter Application"] --> libapp["libapp.so"]
    libapp --> blutter_py["blutter.py"]
    
    subgraph "Build Process"
        blutter_py --> dartvm_fetch["dartvm_fetch_build.py"]
        dartvm_fetch --> dartvm_lib["Dart VM Library"]
        dartvm_lib --> build["Build Blutter Executable"]
    end
    
    subgraph "Analysis Process"
        build --> blutter_exe["blutter executable"]
        blutter_exe --> load["Load Dart Application"]
        load --> analyze["Analyze Code"]
        load --> dump["Generate Outputs"]
    end
    
    subgraph "Code Analysis Components"
        analyze --> disassemble["Disassemble ARM64"]
        disassemble --> pattern["Pattern Recognition"]
        pattern --> il_gen["IL Generation"]
        il_gen --> meta["Metadata Extraction"]
    end
    
    subgraph "Output Generation"
        dump --> asm["Assembly with Symbols"]
        dump --> frida["Frida Script"]
        dump --> ida["IDA Pro Scripts"]
        dump --> objects["Object Pool Dump"]
    end
```

Sources:
- [blutter.py:154-199]()
- [blutter/src/CodeAnalyzer_arm64.cpp:211-221]()
- [blutter/src/DartDumper.cpp:279-346]()

The pipeline follows these stages:

1. **Input Handling**: The Python frontend extracts and processes the `libapp.so` and `libflutter.so` files.

2. **Build Process**: 
   - Detects Dart version from the input files
   - Fetches and builds the appropriate Dart VM libraries
   - Builds the Blutter executable with the correct compile-time options

3. **Application Loading**: 
   - Loads Dart application code
   - Creates a representation of classes, functions, and types

4. **Code Analysis**:
   - Disassembles ARM64 machine code
   - Recognizes patterns corresponding to Dart language constructs
   - Generates intermediate language (IL) representation
   - Extracts metadata about functions, parameters, etc.

5. **Output Generation**:
   - Produces annotated assembly listings
   - Creates Frida scripts for dynamic analysis
   - Generates IDA Pro scripts for static analysis
   - Dumps the Object Pool contents

## Intermediate Language System

The Intermediate Language (IL) system provides a higher-level representation of ARM64 code, making it easier to understand the Dart semantics of the disassembled code.

```mermaid
classDiagram
    ILInstr <|-- ControlFlow
    ILInstr <|-- MemoryAccess
    ILInstr <|-- TypeOperations
    ILInstr <|-- StackOperations
    
    ControlFlow <|-- CallInstr
    ControlFlow <|-- ReturnInstr
    ControlFlow <|-- ClosureCallInstr
    ControlFlow <|-- GdtCallInstr
    ControlFlow <|-- BranchIfSmiInstr
    
    MemoryAccess <|-- LoadFieldInstr
    MemoryAccess <|-- StoreFieldInstr
    MemoryAccess <|-- LoadArrayElementInstr
    MemoryAccess <|-- StoreArrayElementInstr
    MemoryAccess <|-- LoadStaticFieldInstr
    MemoryAccess <|-- StoreStaticFieldInstr
    
    TypeOperations <|-- LoadClassIdInstr
    TypeOperations <|-- TestTypeInstr
    TypeOperations <|-- BoxInt64Instr
    TypeOperations <|-- AllocateObjectInstr
    
    StackOperations <|-- EnterFrameInstr
    StackOperations <|-- LeaveFrameInstr
    StackOperations <|-- AllocateStackInstr
    StackOperations <|-- CheckStackOverflowInstr
    
    class ILInstr {
        +Kind() ILKind
        +Start() uint64_t
        +End() uint64_t
        +Range() AddrRange
        +ToString() string
    }
```

Sources:
- [blutter/src/CodeAnalyzer_arm64.cpp:199-206]()
- [blutter/src/CodeAnalyzer_arm64.cpp:296-324]()

The IL system categorizes instructions into four main types:

1. **Control Flow Instructions**: Handle function calls, returns, and branches
   - `CallInstr`: Regular function calls
   - `ReturnInstr`: Function returns
   - `ClosureCallInstr`: Calls to closures
   - `GdtCallInstr`: Calls through dispatch tables
   - `BranchIfSmiInstr`: Conditional branches based on Smi checks

2. **Memory Access Instructions**: Handle field and array access
   - `LoadFieldInstr`/`StoreFieldInstr`: Instance field access
   - `LoadArrayElementInstr`/`StoreArrayElementInstr`: Array element access
   - `LoadStaticFieldInstr`/`StoreStaticFieldInstr`: Static field access

3. **Type Operations**: Handle type-related operations
   - `LoadClassIdInstr`: Loads class identifiers
   - `TestTypeInstr`: Type tests (instanceof)
   - `BoxInt64Instr`: Converts native integers to Dart integers
   - `AllocateObjectInstr`: Creates new objects

4. **Stack Operations**: Handle function frame management
   - `EnterFrameInstr`/`LeaveFrameInstr`: Function entry/exit
   - `AllocateStackInstr`: Stack space allocation
   - `CheckStackOverflowInstr`: Stack overflow checks

## Component Integration

```mermaid
graph TD
    subgraph "User Interface"
        blutter_py["blutter.py"]
    end
    
    subgraph "Native Components"
        CodeAnalyzer["CodeAnalyzer"]
        DartApp["DartApp"]
        DartDumper["DartDumper"]
        FridaWriter["FridaWriter"]
    end
    
    subgraph "External Dependencies"
        DartVM["Dart VM"]
        Capstone["Capstone Library"]
        ICU["ICU Library"]
    end
    
    blutter_py --> DartApp
    DartApp --> DartVM
    DartApp --> CodeAnalyzer
    DartApp --> DartDumper
    DartDumper --> FridaWriter
    
    CodeAnalyzer --> Capstone
    DartVM --> ICU
    
    DartApp --> DartTypeDb["DartTypeDb"]
    DartApp --> ObjectPool["Object Pool"]
    CodeAnalyzer --> ILSystem["IL System"]
```

Sources:
- [blutter.py:24-48]()
- [blutter/src/CodeAnalyzer_arm64.cpp:2-6]()
- [blutter/src/DartDumper.cpp:2-12]()

The integration follows this architecture:

1. **User Interface Layer**:
   - `blutter.py` provides the command-line interface
   - Handles input file processing and command dispatch

2. **Core Analysis Layer**:
   - `DartApp` is the central component that represents the application
   - `CodeAnalyzer` performs the disassembly and code analysis
   - `DartDumper` generates the various output formats

3. **Dependencies**:
   - **Dart VM**: Used to understand Dart types and object layout
   - **Capstone**: Used for ARM64 disassembly
   - **ICU**: Used for Unicode support

## Pattern Recognition System

A key aspect of Blutter is its pattern recognition system, which identifies common code patterns in the ARM64 assembly that correspond to Dart language constructs.

The `FunctionAnalyzer` class in `CodeAnalyzer_arm64.cpp` contains a series of pattern matchers that identify specific instruction sequences:

```
typedef std::unique_ptr<ILInstr>(FunctionAnalyzer::* AsmMatcherFn)(AsmIterator& insn);
static const AsmMatcherFn matcherFns[] = {
    (AsmMatcherFn) &FunctionAnalyzer::processEnterFrameInstr,
    (AsmMatcherFn) &FunctionAnalyzer::processLeaveFrameInstr,
    ...
    (AsmMatcherFn) &FunctionAnalyzer::processLoadStore,
};
```

Sources:
- [blutter/src/CodeAnalyzer_arm64.cpp:297-324]()
- [blutter/src/CodeAnalyzer_arm64.cpp:460-550]() (processEnterFrameInstr and processLeaveFrameInstr examples)

Each matcher:
1. Looks for a specific pattern of ARM64 instructions
2. Extracts relevant information from those instructions
3. Creates an IL instruction representing the high-level operation
4. Returns the IL instruction for further processing

This pattern recognition system is what allows Blutter to transform low-level ARM64 code into a more meaningful representation of Dart operations.

## Output Generation System

The `DartDumper` class generates multiple output formats to support different analysis workflows:

| Output Format | Purpose | Key Method |
|---------------|---------|------------|
| Assembly listings | Code review with symbols and annotations | `DumpCode()` |
| IDA Pro scripts | Static analysis in IDA Pro | `Dump4Ida()` |
| Frida scripts | Dynamic analysis and instrumentation | Via `FridaWriter` |
| Object Pool dumps | Examine shared objects | `DumpObjectPool()` |

Sources:
- [blutter/src/DartDumper.cpp:85-150]() (IDA Pro integration)
- [blutter/src/DartDumper.cpp:279-346]() (Code dumping)
- [blutter/src/DartDumper.cpp:826-845]() (Object Pool dumping)

The output generation system uses the analyzed information to:
1. Add meaningful symbols to the disassembly
2. Annotate code with type information and object references
3. Create structure definitions for Dart objects
4. Generate scripts for dynamic analysis tools

## System Workflow

When Blutter is invoked, the following workflow is executed:

1. The `blutter.py` script processes command-line arguments and input files.
2. It extracts libraries from APKs if needed, or processes them directly.
3. It determines the Dart version and configuration from the input files.
4. If necessary, it builds or uses an existing Blutter executable for that Dart version.
5. It executes the Blutter executable, which:
   - Loads the Dart application
   - Analyzes the code
   - Generates the requested outputs
6. The results are written to the specified output directory.

Sources:
- [blutter.py:211-238]() (Main workflow)
- [blutter.py:165-199]() (Build and run workflow)

## Summary

Blutter's architecture is designed around a pipeline that transforms low-level ARM64 assembly code into higher-level representations that make Flutter application reverse engineering more approachable. It combines:

1. A flexible Python frontend for handling various input formats and configurations
2. A powerful C++ analysis engine with pattern recognition capabilities
3. An intermediate language system that bridges the gap between assembly and semantics
4. Multiple output formats for different analysis needs

This architecture allows Blutter to adapt to different Dart versions and provide valuable insights into Flutter applications without requiring source code access.

For more detailed information about specific components, see:
- [Component Overview](#2.1)
- [Build System](#2.2)
- [Core Analysis System](#3)
- [Dart Runtime Integration](#4)
- [Output Generation](#5)

---

