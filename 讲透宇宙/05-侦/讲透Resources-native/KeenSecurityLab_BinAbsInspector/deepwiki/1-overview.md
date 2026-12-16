<!-- source: DeepWiki mcp.deepwiki.com · repo KeenSecurityLab/BinAbsInspector · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This document provides an introduction to BinAbsInspector, a static binary analysis tool designed for vulnerability detection in binary executables. For detailed technical information about specific components, please refer to other sections of this documentation.

## What is BinAbsInspector?

BinAbsInspector (Binary Abstract Inspector) is a static analyzer for automated reverse engineering and scanning vulnerabilities in binaries. It is built on abstract interpretation techniques and leverages Ghidra's intermediate representation (Pcode) to perform analysis. This approach allows BinAbsInspector to analyze binaries across multiple architectures without implementing architecture-specific analysis logic.

BinAbsInspector is a research project incubated at Keenlab. It currently supports analysis of binaries for x86, x64, ARMv7, and AArch64 architectures.

Sources: [README.md:1-3]()

## Key Features and Capabilities

BinAbsInspector provides the following core capabilities:

1. **Vulnerability Detection**: Automatically identifies common security weaknesses in binaries
2. **Abstract Interpretation**: Uses precise program analysis techniques to model program behavior
3. **Cross-Architecture Support**: Works on multiple CPU architectures through Ghidra's Pcode
4. **Multiple Usage Modes**: Can be used via command line, Ghidra GUI, or Docker container
5. **Extensible Framework**: Supports detection of multiple CWE vulnerability types

Sources: [README.md:3-4](), [README.md:26-64]()

### Supported Vulnerability Checkers

BinAbsInspector currently includes checkers for the following Common Weakness Enumeration (CWE) categories:

| CWE ID | Vulnerability Type |
|--------|-------------------|
| CWE78  | OS Command Injection |
| CWE119 | Buffer Overflow (generic case) |
| CWE125 | Buffer Overflow (Out-of-bounds Read) |
| CWE134 | Use of Externally-Controlled Format String |
| CWE190 | Integer Overflow or Wraparound |
| CWE367 | Time-of-check Time-of-use (TOCTOU) |
| CWE415 | Double Free |
| CWE416 | Use After Free |
| CWE426 | Untrusted Search Path |
| CWE467 | Use of sizeof() on a Pointer Type |
| CWE476 | NULL Pointer Dereference |
| CWE676 | Use of Potentially Dangerous Function |
| CWE787 | Buffer Overflow (Out-of-bounds Write) |

Sources: [README.md:66-82]()

## System Architecture

### High-Level Component Overview

BinAbsInspector consists of several core components that work together to analyze binaries and detect vulnerabilities:

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["Ghidra GUI Script (BinAbsInspector.java)"]
        CMD["Headless Command Line"]
        DOC["Docker Container"]
    end
    
    subgraph "BinAbsInspector Core"
        CORE["Analysis Engine"]
        GUI --> CORE
        CMD --> CORE
        DOC --> CORE
        
        CORE --> PCODE["PcodeVisitor"]
        CORE --> FUNCM["FunctionModelManager"]
        CORE --> CHECK["CheckerManager"]
        
        PCODE <--> CTX["Context"]
        PCODE --> ABS["Abstract Interpretation"]
        ABS <--> ENV["AbsEnv"]
        ENV <--> TAINT["TaintMap"]
        
        FUNCM --> EXT["ExternalFunctionBase"]
        FUNCM --> STD["C/C++ STL Models"]
        
        CHECK --> CWE["CWE Checkers"]
        
        TAINT --> CWE
        ENV --> CWE
    end
    
    subgraph "External Dependencies"
        GHIDRA["Ghidra"]
        Z3["Z3 Solver"]
        
        CORE --> GHIDRA
        ABS <--> Z3
    end
```

Sources: Project structure from [README.md:83-100]()

### Analysis Workflow

The typical workflow of BinAbsInspector follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Script as "BinAbsInspector.java"
    participant Engine as "Analysis Engine"
    participant Solver as "InterSolver"
    participant Visitor as "PcodeVisitor"
    participant FuncModel as "FunctionModelManager"
    participant Checker as "CheckerManager"
    
    User->>Script: Run on binary
    Script->>Script: prepareProgram()
    Script->>Engine: analyze()
    Engine->>Solver: run(entryFunction)
    
    loop until worklist empty
        Solver->>Visitor: visit(address)
        Visitor->>Visitor: Process P-code operations
        
        alt Function Call
            Visitor->>FuncModel: getExternalFunction(symbol)
            FuncModel-->>Visitor: Return function model
            Visitor->>FuncModel: invoke()
        end
        
        Visitor->>Visitor: Update abstract environment
    end
    
    Solver-->>Engine: Complete analysis
    Engine->>Checker: runAllCheckers()
    Checker-->>Engine: Return findings
    Engine-->>Script: Return results
    Script-->>User: Display vulnerability reports
```

Sources: System architecture diagrams provided in the prompt

## Core Components

### Analysis Engine

The analysis engine coordinates the abstract interpretation process, manages function models, and invokes vulnerability checkers. The engine works on Ghidra's Pcode, which is an intermediate representation that abstracts away the differences between CPU architectures.

### PcodeVisitor

The `PcodeVisitor` traverses the Pcode operations of a program and updates the abstract environment accordingly. It handles various Pcode operations such as `LOAD`, `STORE`, `CALL`, etc., and models their effects on the abstract state.

### Abstract Environment (`AbsEnv`)

The abstract environment (`AbsEnv`) maintains an approximation of the program's state during analysis. It tracks values, memory locations, and taint information. The environment uses abstract domains like `KSet` to represent possible values that variables can hold.

### Function Models

Function models provide abstract implementations of external functions (like standard library functions) that BinAbsInspector cannot directly analyze. These models are managed by the `FunctionModelManager` and capture the semantics of external functions in terms of their effects on the abstract environment, including both value transformations and taint propagation.

### Vulnerability Checkers

Vulnerability checkers use the information collected during abstract interpretation to identify potential security issues in the analyzed binary. Each checker focuses on a specific type of vulnerability (CWE) and has custom logic to detect patterns indicative of that vulnerability. The `CheckerManager` coordinates the execution of different checkers.

Sources: Project structure from [README.md:83-100]()

## Usage Modes

BinAbsInspector can be used in multiple ways:

1. **Ghidra GUI Mode**: As a Ghidra script within the Ghidra graphical user interface
2. **Headless Mode**: Via command line for automated or batch processing
3. **Docker Container**: Using a pre-configured Docker environment

For detailed information on installation and usage, see [User Guide](#3).

Sources: [README.md:25-64](), [Dockerfile:62-63]()

## Project Structure

The repository is organized into the following key directories:

```
├── main
│   ├── java
│   │   └── com
│   │       └── bai
│   │           ├── checkers                       checker implementation
│   │           ├── env
│   │           │   ├── funcs                      function modeling
│   │           │   │   ├── externalfuncs          external function modeling
│   │           │   │   └── stdfuncs               cpp std modeling
│   │           │   └── region                     memory modeling
│   │           ├── solver                         analyze core and graph module
│   │           └── util                           utilities
│   └── resources
└── test
```

Sources: [README.md:84-100]()

## Dependencies

BinAbsInspector has two primary dependencies:

1. **Ghidra**: Provides the foundation for binary analysis, including disassembly, decompilation, and the Pcode intermediate representation.
2. **Z3 Theorem Prover**: Used for constraint solving during the analysis process.

Sources: [README.md:5-13](), [Dockerfile:23-45]()

## Further Documentation

For more detailed information about BinAbsInspector, please refer to the following sections:

- [Architecture](#2): Detailed description of BinAbsInspector's components and their interactions
- [User Guide](#3): Instructions for installing and using BinAbsInspector
- [Developer Guide](#4): Information for developers who want to extend BinAbsInspector
- [Technical Details](#5): In-depth technical information about BinAbsInspector's implementation

---

