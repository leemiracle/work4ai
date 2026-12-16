<!-- source: DeepWiki mcp.deepwiki.com · repo badamczewski/PowerUp · page 4 Decompilation System · fetched 2026-11-16 -->

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Core/Decompilation/DecompiledMethod.cs](src/PowerUp.Core/Decompilation/DecompiledMethod.cs)

</details>



## Overview

The PowerUp Decompilation System is a core component that transforms compiled code into human-readable formats for analysis and performance optimization. This system handles the conversion of compiled code from various languages into assembly language, Intermediate Language (IL), and lowered source code representations.

For information about language-specific support and customization options, see [Language Support](#3) and [Customization](#5).

```mermaid
graph TB
    subgraph "Decompilation System"
        DU["DecompilationUnit"]
        DM["DecompiledMethod"]
        AI["AssemblyInstruction"]
        IA["InstructionArg"]
        
        JD["JIT Decompilation"]
        ILP["IL Processing"]
        ASM["Assembly Output"]
        
        DU --> DM
        DM --> AI
        AI --> IA
        
        JD --> DU
        ILP --> DU
        JD & ILP --> ASM
    end
    
    subgraph "Input Sources"
        CS[".NET Assembly"]
        GO["GO IR"]
        RUST["Rust Assembly"]
        CPP["C++ Assembly"]
        FS["F# Assembly"]
    end
    
    subgraph "Output Formats"
        X86["x86 Assembly"]
        IL["IL Code"]
        SRC["Source Code"]
    end
    
    CS --> JD
    CS --> ILP
    GO & RUST & CPP & FS --> ASM
    
    ASM --> X86
    ILP --> IL
    JD & ILP --> SRC
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:1-189]()

## Decompilation Process

The PowerUp decompilation system processes compiled code through several stages, depending on the source language. For .NET languages (C#, F#), the system can process both Just-In-Time compiled code and Intermediate Language (IL). For other languages (GO, Rust, C++), the system primarily processes assembly output from their respective compilers.

```mermaid
flowchart TD
    subgraph "Input"
        DOTNET[".NET Assembly"]
        OTHER["Other Language\nCompiled Output"]
    end
    
    subgraph "Processing"
        JD["JIT Decompiler"]
        ILD["IL Decompiler"]
        AS["Assembly Parser"]
        
        DOTNET --> JD
        DOTNET --> ILD
        OTHER --> AS
    end
    
    subgraph "Data Model"
        DU["DecompilationUnit"]
        DM["DecompiledMethod[]"]
        TL["TypeLayout[]"]
        ILT["ILToken[]"]
        
        DU --- DM
        DU --- TL
        DU --- ILT
    end
    
    subgraph "Output"
        AW["AssemblyWriter"]
        ILW["ILWriter"]
        SDW["Source Decompiler Writer"]
        
        AW --> ASMOUT["Assembly Output"]
        ILW --> ILOUT["IL Output"]
        SDW --> SRCOUT["Source Output"]
    end
    
    JD --> DU
    ILD --> DU
    AS --> DU
    
    DU --> AW
    DU --> ILW
    DU --> SDW
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:10-28]()

## Core Data Model

The decompilation system uses a structured data model to represent decompiled code. The main components are:

| Class | Purpose |
|-------|---------|
| `DecompilationUnit` | Container for all decompiled data from a single compilation unit |
| `DecompiledMethod` | Representation of a single decompiled method with its instructions |
| `AssemblyInstruction` | Individual assembly instruction with opcodes, arguments, and metadata |
| `InstructionArg` | Arguments to assembly instructions with type information |
| `TypeLayout` | Representation of memory layout for types |
| `ILToken` | Tokens from IL decompilation |

### DecompilationUnit Class

The `DecompilationUnit` class serves as the container for all decompiled data:

```
DecompilationUnit
├── OutputSourceCode - Decompiled source code
├── InputSouceCode - Original source code used for compilation
├── Errors[] - Compilation or decompilation errors
├── DecompiledMethods[] - Collection of decompiled methods
├── TypeLayouts[] - Memory layouts for types
├── ILTokens[] - Tokens from IL decompilation
├── Messages[] - Informational messages
├── Options - Compilation options used
└── OutputLanguageVersion - Version information
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:10-28]()

### DecompiledMethod Class

The `DecompiledMethod` class extends `MethodSignature` and represents a decompiled method:

```
DecompiledMethod : MethodSignature
├── Instructions - List of assembly instructions
├── ILOffsetStart - Starting offset in IL
├── ILOffsetEnd - Ending offset in IL
├── IsVisible - Visibility flag
├── CodeSize - Size of the compiled code
├── CodeAddress - Memory address of the code
├── Messages - Method-specific messages
└── Calls - Methods called by this method
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:85-117]()

### AssemblyInstruction Class

The `AssemblyInstruction` class represents an individual assembly instruction:

```
AssemblyInstruction
├── OrdinalIndex - Sequential index in instruction stream
├── GuideBlocks - Guide blocks for visualization
├── RefAddress - Referenced address (for jumps)
├── Address - Instruction address
├── Instruction - Assembly instruction text
├── OpCode - Operation code
├── Arguments - Instruction arguments
├── jumpDirection - Direction of jump (if applicable)
├── JumpSize - Size of jump (if applicable)
├── JumpIndex - Index for jump visualization
└── Type - Instruction type (ASM, Code, RegMap)
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:119-155]()

## Decompilation Pipeline

The following diagram illustrates how code flows through the decompilation system:

```mermaid
sequenceDiagram
    participant SRC as "Source Code"
    participant COMP as "Compiler"
    participant BIN as "Compiled Binary"
    participant JD as "JIT Decompiler"
    participant ILD as "IL Decompiler"
    participant DU as "DecompilationUnit"
    participant ASM as "Assembly Writer"
    participant OUT as "Output"
    
    SRC->>COMP: Compile
    COMP->>BIN: Generate
    
    alt .NET Languages
        BIN->>JD: Decompile via JIT
        BIN->>ILD: Decompile IL
        JD->>DU: Populate methods
        ILD->>DU: Populate IL tokens
    else Other Languages
        BIN->>ASM: Parse assembly
        ASM->>DU: Populate methods
    end
    
    DU->>ASM: Format assembly
    ASM->>OUT: Write formatted output
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:1-189]()

## Features and Capabilities

The decompilation system provides several key features:

### 1. Assembly Code Decompilation

The system can decompile compiled code to x86 assembly, with visualization features including:

- Jump guides to visualize control flow
- Assembly documentation for instruction explanation
- Source code mapping to link assembly with source
- Short addresses for more readable output

### 2. IL Code Processing

For .NET languages, the system can process and format IL (Intermediate Language) code:

- Tokenization of IL code
- Formatting for readability
- Linking with source code

### 3. Type Layout Analysis

For .NET code, the system can analyze and display memory layouts of types:

- Field offsets and sizes
- Memory padding
- Alignment details

### 4. Differential Analysis

The system supports comparing different versions of compiled methods:

- Side-by-side comparison
- Highlighting of differences
- Performance impact analysis

## Visualization and Output Formatting

The decompilation system includes sophisticated formatting capabilities to make assembly and IL code more readable:

```mermaid
graph LR
    subgraph "Input"
        DU["DecompilationUnit"]
    end
    
    subgraph "Formatting Components"
        AW["AssemblyWriter"]
        ILW["ILWriter"]
        JG["Jump Guide Generator"]
        ASMD["ASM Documentation"]
        SCM["Source Code Mapper"]
    end
    
    subgraph "Visualization Features"
        JUMP["Jump Guides"]
        DOC["Instruction Documentation"]
        MAP["Source Code Mapping"]
        ADDR["Address Formatting"]
    end
    
    DU --> AW & ILW
    AW --> JG & ASMD & SCM
    
    JG --> JUMP
    ASMD --> DOC
    SCM --> MAP
    AW --> ADDR
```

Sources: [src/PowerUp.Core/Decompilation/DecompiledMethod.cs:119-155]()

## Usage and Integration

In the PowerUp architecture, the Decompilation System integrates with the language-specific Watchers:

```mermaid
graph TB
    subgraph "User Interface"
        CLI["Command Line Interface"]
    end
    
    subgraph "Language Watchers"
        CSW["CSharpWatcher"]
        FSW["FSharpWatcher"]
        GOW["GOWatcher"]
        RW["RustWatcher"]
        CPPW["CppWatcher"]
    end
    
    subgraph "Decompilation System"
        JD["JitCodeDecompiler"]
        ILD["ILDecompiler"]
        AW["AssemblyWriter"]
        ILW["ILWriter"]
    end
    
    CLI --> CSW & FSW & GOW & RW & CPPW
    
    CSW --> JD & ILD
    FSW --> JD & ILD
    GOW & RW & CPPW --> AW
    
    JD & ILD --> AW & ILW
```

Sources: [README.md:9-14]()

## Relationship with Other Systems

The Decompilation System acts as a bridge between the compilation systems and user-facing output:

```mermaid
graph TD
    subgraph "Input Systems"
        CS["C# Compilation"]
        FS["F# Compilation"]
        GO["GO Compilation"]
        RS["Rust Compilation"]
        CPP["C++ Compilation"]
        IL["IL Compilation"]
    end
    
    subgraph "Decompilation System"
        JD["JIT Decompilation"]
        ILP["IL Processing"]
        AP["Assembly Processing"]
    end
    
    subgraph "Output Systems"
        AW["Assembly Writer"]
        ILW["IL Writer"]
        XC["XConsole"]
    end
    
    CS --> JD & ILP
    FS --> JD & ILP
    GO & RS & CPP --> AP
    IL --> ILP
    
    JD & ILP & AP --> AW & ILW
    AW & ILW --> XC
```

For more detailed information about the JIT Decompilation process, see [JIT Decompilation](#4.1). For IL processing details, see [IL Processing](#4.2). For assembly output formatting, see [Assembly Output](#4.3).

Sources: [README.md:11-14](), [README.md:145-149]()

---

