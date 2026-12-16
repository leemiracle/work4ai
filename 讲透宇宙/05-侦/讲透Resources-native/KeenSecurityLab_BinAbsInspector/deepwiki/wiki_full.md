# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [ghidra_scripts/BinAbsInspector.java](ghidra_scripts/BinAbsInspector.java)

</details>



This page provides an overview of BinAbsInspector's system architecture, explaining the major components and their interactions. It describes how the different parts of the system work together to perform binary vulnerability analysis using abstract interpretation techniques. For detailed information about specific components, see [Core Engine](#2.1), [Function Models](#2.2), [Vulnerability Checkers](#2.3), and [Utility Systems](#2.4).

## High-Level Architecture Overview

BinAbsInspector is organized into four primary subsystems that work together to analyze binaries and detect vulnerabilities:

```mermaid
graph TD
    subgraph "User Interface Layer"
        A["GhidraScript<br/>(BinAbsInspector.java)"] --> B["Config"]
        C["Headless CLI"] --> B
        D["Docker Container"] --> B
    end
    
    subgraph "Core Analysis Engine"
        B --> E["InterSolver"]
        E --> F["PcodeVisitor"]
        F <--> G["Context"]
        G <--> H["AbsEnv"]
        H <--> I["KSet"]
        F <--> J["Z3 Constraint Solver"]
    end
    
    subgraph "Function Models"
        K["FunctionModelManager"] --> L["External Functions"]
        K --> M["C++ STL Models"]
        L --> N["Memory Functions<br/>(malloc, free)"]
        L --> O["String Functions<br/>(strcpy, strlen)"]
        L --> P["I/O Functions<br/>(printf, read)"]
    end
    
    subgraph "Vulnerability Detection"
        Q["CheckerManager"] --> R["CWE119<br/>Buffer Overflow"]
        Q --> S["CWE190<br/>Integer Overflow"]
        Q --> T["CWE134<br/>Format String"]
        Q --> U["CWE416<br/>Use After Free"]
        Q --> V["Other CWE Checkers"]
    end
    
    E --> K
    E --> Q
    H <--> W["TaintMap"]
    W --> Q
```

Sources: [README.md:82-100](), [ghidra_scripts/BinAbsInspector.java:32-159]()

The architecture consists of:

1. **User Interface Layer**: Provides different ways to interact with BinAbsInspector, including Ghidra GUI script, headless CLI, and Docker container.

2. **Core Analysis Engine**: The heart of the system, responsible for executing abstract interpretation on the binary using Ghidra's PCode representation.

3. **Function Models**: Models external functions and C++ STL constructs to accurately represent their behavior during analysis.

4. **Vulnerability Detection**: Implements various checkers to detect common vulnerabilities in the analyzed binary.

## Analysis Workflow

```mermaid
sequenceDiagram
    participant User
    participant BinAbsInspector as "BinAbsInspector.java"
    participant Global as "GlobalState"
    participant FuncModel as "FunctionModelManager"
    participant Solver as "InterSolver"
    participant PcodeVisit as "PcodeVisitor"
    participant Checkers as "CheckerManager"
    
    User->>BinAbsInspector: Run script
    BinAbsInspector->>Global: Initialize config
    BinAbsInspector->>FuncModel: initAll()
    BinAbsInspector->>BinAbsInspector: prepareProgram()
    BinAbsInspector->>Global: Set architecture
    
    BinAbsInspector->>BinAbsInspector: analyze()
    Note over BinAbsInspector: Find entry point (main, specified address, or ELF entry)
    
    BinAbsInspector->>Solver: new InterSolver(entryFunction)
    BinAbsInspector->>Solver: run()
    
    loop Worklist processing
        Solver->>PcodeVisit: visit(address)
        PcodeVisit->>PcodeVisit: Process PCode operations
        
        opt Function Call
            PcodeVisit->>FuncModel: getExternalFunction()
            FuncModel-->>PcodeVisit: Return function model
        end
    end
    
    BinAbsInspector->>Checkers: runCheckers()
    Checkers-->>BinAbsInspector: Return CWE reports
    BinAbsInspector->>User: Display/output results
```

Sources: [ghidra_scripts/BinAbsInspector.java:32-160]()

The analysis process follows these steps:

1. **Initialization**: The script initializes configuration, function models, and prepares the program for analysis.

2. **Entry Point Selection**: Analysis begins from a specified entry point, which can be:
   - A user-specified address
   - The main function
   - The ELF entry point

3. **Abstract Interpretation**: The `InterSolver` drives the analysis by visiting PCode operations and building an abstract representation of program state.

4. **Vulnerability Detection**: After analysis completes, checkers are run to identify potential vulnerabilities.

5. **Result Reporting**: Findings are displayed in the GUI or output in text/JSON format.

## Core Components Detail

### Abstract Interpretation Engine

```mermaid
classDiagram
    class InterSolver {
        -Function function
        -boolean runOnCallee
        +run()
    }
    
    class PcodeVisitor {
        -Context context
        +visit(Address address)
        +visit(PcodeOp pcode, AbsEnv inOutEnv, AbsEnv tmpEnv)
        +visit_CALL(PcodeOp, AbsEnv, AbsEnv)
        +visit_STORE(PcodeOp, AbsEnv, AbsEnv)
        +visit_LOAD(PcodeOp, AbsEnv, AbsEnv)
    }
    
    class Context {
        -Function function
        -Map~Address, AbsEnv~ valueMap
        -Worklist worklist
        +getValueBefore(Address)
        +getValueAfter(Address)
        +loop()
    }
    
    class AbsEnv {
        -Map~ALoc, KSet~ envMap
        +get(ALoc)
        +set(ALoc, KSet, boolean)
    }
    
    class KSet {
        -Set~AbsVal~ set
        -int bits
        -Set~Object~ taints
        +join(KSet)
        +getTop()
    }
    
    InterSolver --> PcodeVisitor: uses
    PcodeVisitor --> Context: uses
    Context --> AbsEnv: manages
    AbsEnv --> KSet: contains
```

Sources: [README.md:37-40]()

The core of BinAbsInspector is its abstract interpretation engine, which consists of:

1. **InterSolver**: The entry point for analysis, responsible for analyzing a function and its callees.

2. **PcodeVisitor**: Processes Ghidra's PCode operations and models their effects on the abstract state.

3. **Context**: Manages the abstract environment at each program point and handles control flow.

4. **AbsEnv**: Represents the abstract environment, mapping abstract locations to abstract values.

5. **KSet**: Implements the K-set abstraction, which limits the number of concrete values tracked for each variable.

### Function Modeling System

```mermaid
graph TD
    subgraph "Function Model Hierarchy"
        A["FunctionModelManager"] --> B["ExternalFunctionBase"]
        
        B --> C["MemoryFunctions"]
        B --> D["StringFunctions"]
        B --> E["IOFunctions"]
        B --> F["VarArgsFunctionBase"]
        
        C --> G["MallocFunction"]
        C --> H["FreeFunction"]
        C --> I["CallocFunction"]
        
        D --> J["StrcpyFunction"]
        D --> K["StrlenFunction"]
        D --> L["StrcatFunction"]
        
        E --> M["ReadFunction"]
        E --> N["WriteFunction"]
        
        F --> O["PrintfFunction"]
        F --> P["ScanfFunction"]
        
        A --> Q["StdFuncBase"]
        Q --> R["VectorModel"]
        Q --> S["MapModel"]
        Q --> T["ListModel"]
    end
```

Sources: [README.md:92-94]()

BinAbsInspector models external functions to accurately represent their behavior during analysis:

1. **FunctionModelManager**: Central manager that maps function names to their models.

2. **External Function Models**: Models for standard C library functions:
   - Memory functions (malloc, free, calloc)
   - String functions (strcpy, strlen, strcat)
   - I/O functions (read, write)
   - Variable argument functions (printf, scanf)

3. **C++ STL Models**: Models for C++ Standard Template Library:
   - Vector
   - Map
   - List

### Vulnerability Checkers

```mermaid
graph TD
    subgraph "Checker System"
        A["CheckerManager"] --> B["AbstractChecker"]
        
        B --> C["BufferOverflowChecker<br/>(CWE119)"]
        B --> D["IntegerOverflowChecker<br/>(CWE190)"]
        B --> E["FormatStringChecker<br/>(CWE134)"]
        B --> F["UseAfterFreeChecker<br/>(CWE416)"]
        B --> G["DoubleFreeChecker<br/>(CWE415)"]
        B --> H["NullPointerChecker<br/>(CWE476)"]
        B --> I["OSCommandInjectionChecker<br/>(CWE78)"]
        B --> J["UntrustedSearchPathChecker<br/>(CWE426)"]
        B --> K["TOCTOUChecker<br/>(CWE367)"]
    end
```

Sources: [README.md:66-82](), [README.md:90-91]()

The vulnerability detection system consists of:

1. **CheckerManager**: Manages and runs all checkers against the analyzed program.

2. **AbstractChecker**: Base class for all checkers, providing common functionality.

3. **Specific Checkers**: Individual checkers targeting different vulnerability types:
   - Buffer overflow (CWE119, CWE125, CWE787)
   - Integer overflow (CWE190)
   - Format string vulnerabilities (CWE134)
   - Use after free (CWE416)
   - Double free (CWE415)
   - Null pointer dereference (CWE476)
   - And more as listed in the README

## Ghidra Integration

BinAbsInspector integrates with Ghidra through its script API and uses Ghidra's internal components:

| Ghidra Component | Usage in BinAbsInspector |
|------------------|--------------------------|
| PCode            | Core representation used for abstract interpretation |
| Program API      | Access to program structure and functions |
| Address Space    | Memory model representation |
| Function API     | Function entry points and call graphs |
| Ghidra Script    | User interface integration |

The integration allows BinAbsInspector to leverage Ghidra's powerful binary analysis capabilities while adding sophisticated abstract interpretation and vulnerability detection features.

Sources: [ghidra_scripts/BinAbsInspector.java:1-31]()

## Execution Modes

BinAbsInspector supports three execution modes:

```mermaid
graph TD
    A["BinAbsInspector"] --> B["GUI Mode"]
    A --> C["Headless Mode"]
    A --> D["Docker Mode"]
    
    B --> E["Ghidra GUI<br/>Script Manager"]
    C --> F["Command Line<br/>analyzeHeadless"]
    D --> G["Docker Container<br/>with Z3 and Ghidra"]
    
    E --> H["Interactive Results<br/>in Ghidra"]
    F --> I["JSON/Text Output"]
    G --> I
```

Sources: [README.md:25-64](), [Dockerfile:1-63]()

1. **GUI Mode**: Runs as a Ghidra script within the Ghidra GUI, allowing interactive exploration of results.

2. **Headless Mode**: Runs from the command line using Ghidra's headless analyzer, suitable for batch processing.

3. **Docker Mode**: Runs in a containerized environment with all dependencies pre-installed.

The architecture is designed to support all three modes while maintaining consistent analysis behavior regardless of the execution environment.

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/bai/env/Context.java](src/main/java/com/bai/env/Context.java)
- [src/main/java/com/bai/solver/PcodeVisitor.java](src/main/java/com/bai/solver/PcodeVisitor.java)
- [src/main/java/com/bai/util/Architecture.java](src/main/java/com/bai/util/Architecture.java)
- [src/main/java/com/bai/util/Config.java](src/main/java/com/bai/util/Config.java)

</details>



The Core Engine is the central analysis component of BinAbsInspector, providing abstract interpretation capabilities for binary vulnerability scanning. This page documents the engine's architecture, components, and how they work together to analyze binary code and detect vulnerabilities.

For information about function models used by the engine, see [Function Models](#2.2). For details on vulnerability detection mechanisms, see [Vulnerability Checkers](#2.3).

## Architecture Overview

The Core Engine implements a sophisticated abstract interpretation framework that analyzes binary programs by interpreting their P-code representations provided by Ghidra. The engine maintains abstract states throughout program execution paths, enabling precise tracking of values, memory regions, and taint information.

```mermaid
graph TD
    subgraph "Core Engine Components"
        PV["PcodeVisitor"] --> AE["AbsEnv (Abstract Environment)"]
        PV --> C["Context"]
        PV --> CS["ConstraintSolver"]
        
        C --> WL["Worklist"]
        C --> CFG["Control Flow Graph"]
        
        AE --> KS["KSet"]
        AE --> AL["ALoc"]
        
        KS --> AV["AbsVal"]
        KS --> TM["TaintMap"]
    end
    
    subgraph "External Systems"
        PV --> FM["Function Models"]
        PV --> VC["Vulnerability Checkers"]
        CS --> Z3["Z3 Solver"]
    end
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:44-97](). [src/main/java/com/bai/env/Context.java:33-70]().

## Abstract Interpretation Framework

The engine implements abstract interpretation by tracking program state through abstract domains that over-approximate concrete values. This approach enables static analysis to reason about all possible program behaviors without executing the code.

### Key Abstractions

The framework uses several key abstractions to represent program state:

- **Abstract Environment (AbsEnv)**: Maps abstract locations to abstract values
- **Abstract Location (ALoc)**: Represents memory locations, registers, or stack variables
- **Abstract Value (AbsVal)**: Represents possible values of variables or memory locations
- **KSet**: Set of abstract values with associated taint information

```mermaid
classDiagram
    class AbsEnv {
        -Map~ALoc, KSet~ envMap
        +get(ALoc)
        +set(ALoc, KSet, boolean)
        +join(AbsEnv)
    }
    
    class ALoc {
        -Region region
        -long begin
        -int len
        +getALoc(Region, long, int)
        +getALoc(Varnode)
        +isSP()
        +isPC()
    }
    
    class KSet {
        -Set~AbsVal~ set
        -int bits
        -Set~Object~ taints
        +insert(AbsVal)
        +join(KSet)
        +isTop()
        +isBot()
    }
    
    class AbsVal {
        -Region region
        -long value
        +getRegion()
        +getValue()
        +isBigVal()
    }
    
    AbsEnv --* ALoc : Maps
    AbsEnv --* KSet : Maps
    KSet --* AbsVal : Contains
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:310-348]().

## PcodeVisitor

The `PcodeVisitor` class is the core component that interprets Ghidra's P-code operations. P-code is a RISC-like intermediate representation that Ghidra uses to model processor instructions.

### Operation Processing

For each address in the worklist, the PcodeVisitor:

1. Retrieves the P-code operations for the instruction at that address
2. Interprets each P-code operation by calling the appropriate visit method
3. Updates the abstract environment based on the effects of the operation
4. Propagates updated environments to successor instructions

```mermaid
flowchart TB
    subgraph "PcodeVisitor Execution Flow"
        start["Visit Address"] --> getPcode["Get P-code Operations"]
        getPcode --> processOps["Process Each P-code Op"]
        processOps --> visitSpecific["Call Specific visit_XXX Method"]
        visitSpecific --> updateEnv["Update Abstract Environment"]
        updateEnv --> checkVulns["Perform Vulnerability Checks"]
        checkVulns --> processNext["Process Next Successors"]
        
        subgraph "P-code Operation Types"
            LOAD["LOAD"] 
            STORE["STORE"]
            CALL["CALL"]
            COPY["COPY"]
            BRANCH["BRANCH"]
            CBRANCH["CBRANCH"]
            RETURN["RETURN"]
            INT_ADD["INT_ADD"]
            INT_SUB["INT_SUB"]
            INT_EQUAL["INT_EQUAL"]
            dots["..."]
        end
        
        visitSpecific --> P-code Operation Types
    end
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:500-550](), [src/main/java/com/bai/solver/PcodeVisitor.java:553-595](), [src/main/java/com/bai/solver/PcodeVisitor.java:673-751]().

### Key Methods

The PcodeVisitor implements numerous methods for handling different P-code operations:

| Method | Purpose |
|--------|---------|
| `visit(Address)` | Entry point for processing instructions at a given address |
| `visit_COPY` | Transfers values between registers or memory locations |
| `visit_LOAD` | Loads values from memory into registers |
| `visit_STORE` | Stores values from registers into memory |
| `visit_CALL` | Handles function calls, context switching, and function models |
| `visit_RETURN` | Processes function returns and context restoration |
| `visit_BRANCH` | Processes unconditional jumps |
| `visit_CBRANCH` | Processes conditional branches |
| `visit_INT_ADD`, etc. | Handles various arithmetic and logical operations |

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:500-1152]().

### Memory Access and Vulnerability Detection

During memory operations, the PcodeVisitor automatically checks for potential vulnerabilities:

```mermaid
flowchart TB
    subgraph "Memory Operation Processing"
        op["Memory Operation\n(LOAD/STORE)"] --> getPtrVal["Get Pointer KSet"]
        getPtrVal --> checkNull["Check Null Pointer"]
        checkNull --> checkUAF["Check Use After Free"]
        checkUAF --> checkBounds["Check Out-of-Bounds"]
        checkBounds --> performOp["Perform Memory Operation"]
    end
```

For example, during LOAD operations [src/main/java/com/bai/solver/PcodeVisitor.java:509-551](), the visitor:
1. Retrieves the pointer value from the abstract environment
2. Checks for null pointer dereference (CWE476)
3. Checks for use after free (CWE416) if accessing heap memory
4. Checks for out-of-bounds reads (CWE125)
5. Performs the actual memory load operation

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:509-551](), [src/main/java/com/bai/solver/PcodeVisitor.java:553-595]().

## Context Management

The `Context` class manages the analysis state for each function, handling interprocedural analysis through a call-string approach.

### Context Structure

Each Context maintains:
- Reference to the current function
- Call string representing the call stack (with configurable depth K)
- Abstract environments before and after each instruction address
- A worklist of addresses to be processed
- Exit values for interprocedural analysis

```mermaid
classDiagram
    class Context {
        -Function function
        -long[] callstring
        -Map<Address, AbsEnv> inValues
        -Map<Address, AbsEnv> outValues
        -JImmutableTreeMap<ALoc, KSet> exitValue
        -Worklist worklist
        +getValueBefore(Address)
        +getValueAfter(Address)
        +setValueBefore(Address, AbsEnv)
        +setValueAfter(Address, AbsEnv)
        +initContext(AbsEnv, boolean)
        +loop()
    }
    
    class Worklist {
        -LinkedList<Address> worklist
        -Set<Address> inWorklist
        -CFG cfg
        +isEmpty()
        +push(Address)
        +pop()
    }
    
    Context --> Worklist : uses
    Context --> "Function" : analyzes
```

Sources: [src/main/java/com/bai/env/Context.java:33-97](), [src/main/java/com/bai/env/Context.java:146-161]().

### Interprocedural Analysis

BinAbsInspector implements interprocedural analysis using the call-string approach, where each context is identified by the analyzed function and its call string (sequence of call sites).

```mermaid
flowchart TD
    subgraph "Interprocedural Analysis"
        start["Start Analysis"] --> mainLoop["Context.mainLoop()"]
        mainLoop --> processContext["Current Context.loop()"]
        
        processContext --> |"Function Call"| createNewContext["Create New Context"]
        createNewContext --> pushActive["Push to Active Contexts"]
        
        processContext --> |"Function Return"| updateExitVal["Update Exit Value"]
        updateExitVal --> notifyCallers["Notify Caller Contexts"]
        
        processContext --> |"Completed"| popNext["Pop Next Context"]
        popNext --> |"More Contexts"| processContext
        popNext --> |"No More Contexts"| end["End Analysis"]
    end
```

When a function call is encountered [src/main/java/com/bai/solver/PcodeVisitor.java:673-751](), the system:
1. Creates a new context for the callee
2. Transfers the abstract environment to the new context
3. Pushes the current context to the pending stack
4. Processes the new context

When a function return is encountered [src/main/java/com/bai/solver/PcodeVisitor.java:897-951](), the system:
1. Updates the exit value of the current context
2. Notifies all caller contexts that may have called this function
3. Resumes processing of caller contexts

Sources: [src/main/java/com/bai/env/Context.java:268-294](), [src/main/java/com/bai/env/Context.java:459-489]().

## Constraint Solving

The Core Engine includes a constraint solving system that enhances the precision of path analysis by determining the feasibility of different execution paths.

### Z3 Integration

When analyzing conditional branches, the system can use the Z3 SMT solver to determine which paths are feasible:

```mermaid
flowchart TB
    subgraph "Constraint Solving Process"
        cbranch["Conditional Branch (CBRANCH)"] --> collectConstraints["Collect Path Constraints"]
        collectConstraints --> checkZ3["Check if Z3 Enabled"]
        checkZ3 --> |"Yes"| solveConstraints["Solve Constraints with Z3"]
        solveConstraints --> determineValidPaths["Determine Valid Paths"]
        checkZ3 --> |"No"| exploreAll["Explore All Paths"]
        determineValidPaths --> updateSuccessors["Update Successor Environments"]
        exploreAll --> updateSuccessors
    end
```

The system builds constraints based on the conditions encountered along execution paths and uses Z3 to evaluate whether certain paths are feasible. This helps reduce false positives by avoiding analysis of impossible execution paths.

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:159-247](), [src/main/java/com/bai/solver/PcodeVisitor.java:613-651]().

## Configuration Options

The Core Engine behavior can be customized through various configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| K | Maximum size for abstract value sets | 50 |
| callStringK | Maximum length of call strings | 3 |
| enableZ3 | Whether to use Z3 for constraint solving | true |
| Z3Timeout | Timeout for Z3 constraint solving (ms) | 1000 |
| preserveCalleeSavedReg | Whether to preserve callee-saved registers during function calls | false |

These options can be configured either through the GUI or via command-line arguments in headless mode.

Sources: [src/main/java/com/bai/util/Config.java:117-165]().

## Architecture Support

The Core Engine adapts to different architectures (x86, ARM, AArch64) through the `Architecture` class, which provides architecture-specific information:

```mermaid
classDiagram
    class Architecture {
        -String processor
        -boolean isLittleEndian
        -int wordBits
        -int defaultPointerSize
        -int pcIndex
        -int[] flagIndexes
        -int spIndex
        +isX86()
        +isArm32()
        +isAArch64()
        +getPcKSet(Address)
        +isCalleeSavedRegister(ALoc)
    }
```

The Architecture class handles differences in:
- Register layouts and conventions
- Stack pointer and program counter locations
- Calling conventions
- Endianness
- Word sizes and pointer sizes

Sources: [src/main/java/com/bai/util/Architecture.java:14-76](), [src/main/java/com/bai/util/Architecture.java:158-184]().

## Performance Considerations

The Core Engine balances precision and performance through:

1. **K-limiting**: Limiting the size of abstract value sets to prevent state explosion
2. **Configurable call string length**: Allowing users to trade precision for performance
3. **Timeout mechanisms**: Both for the overall analysis and for Z3 constraint solving
4. **Worklist algorithm**: Prioritizing certain paths for more efficient exploration

These mechanisms allow the engine to analyze large binaries while maintaining reasonable performance characteristics.

Sources: [src/main/java/com/bai/util/Config.java:117-126](), [src/main/java/com/bai/env/Context.java:474-489]().

---

# Page: Function Models

# Function Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/bai/env/funcs/FunctionModelManager.java](src/main/java/com/bai/env/funcs/FunctionModelManager.java)
- [src/main/java/com/bai/env/funcs/externalfuncs/InputFunctionBase.java](src/main/java/com/bai/env/funcs/externalfuncs/InputFunctionBase.java)
- [src/main/java/com/bai/env/funcs/externalfuncs/TopResultFunction.java](src/main/java/com/bai/env/funcs/externalfuncs/TopResultFunction.java)
- [src/main/java/com/bai/env/funcs/externalfuncs/VarArgsFunctionBase.java](src/main/java/com/bai/env/funcs/externalfuncs/VarArgsFunctionBase.java)

</details>



## Purpose and Scope

Function Models in BinAbsInspector provide abstract implementations of external functions and standard library components, allowing the analysis engine to understand their behavior without analyzing their binary code. This page details the architecture and implementation of the function model system, including the management of external C/C++ library functions and C++ STL containers.

For information about the core analysis engine that uses these models, see [Core Engine](#2.1). For details on how to add new function models, see [Adding Function Models](#4.2).

## Architecture Overview

Function Models are a critical component of BinAbsInspector's abstract interpretation engine, serving as replacements for external functions that are not directly analyzable in the binary.

```mermaid
classDiagram
    class "FunctionModelManager" {
        +getExternalFunction(symbol)
        +getStdModel(namespace)
        +initAll()
        +resetStdContainers()
    }
    
    class "ExternalFunctionBase" {
        +Set~String~ symbols
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)
        +getSymbols()
    }
    
    class "CppStdModelBase" {
        +getSymbols()
        +resetPool()
    }
    
    class "VarArgsFunctionBase" {
        +processVarArgsSignature()
    }
    
    class "InputFunctionBase" {
        +setTaintedBufParamIndex()
        +setReturnNewTaint()
    }
    
    class "TopResultFunction" {
        +invoke()
    }
    
    "FunctionModelManager" --> "ExternalFunctionBase" : manages
    "FunctionModelManager" --> "CppStdModelBase" : manages
    "ExternalFunctionBase" <|-- "VarArgsFunctionBase"
    "ExternalFunctionBase" <|-- "InputFunctionBase"
    "ExternalFunctionBase" <|-- "TopResultFunction"
    "VarArgsFunctionBase" <|-- "PrintfFunction"
    "VarArgsFunctionBase" <|-- "ScanfFunction"
    "InputFunctionBase" <|-- "ReadFunction"
    "InputFunctionBase" <|-- "GetenvFunction"
    "CppStdModelBase" <|-- "VectorModel"
    "CppStdModelBase" <|-- "ListModel"
    "CppStdModelBase" <|-- "MapModel"
```

Sources: [src/main/java/com/bai/env/funcs/FunctionModelManager.java:51-214](), [src/main/java/com/bai/env/funcs/externalfuncs/VarArgsFunctionBase.java:40-167](), [src/main/java/com/bai/env/funcs/externalfuncs/InputFunctionBase.java:23-89](), [src/main/java/com/bai/env/funcs/externalfuncs/TopResultFunction.java:17-37]()

## FunctionModelManager

The `FunctionModelManager` serves as the central registry for all function models in the system. It maintains mappings between function symbols and their corresponding models, and provides methods to retrieve models based on function symbols or namespaces.

### Key Responsibilities

1. Managing external function models
2. Managing C++ STL models
3. Mapping function addresses to symbols (for configuration)
4. Providing interfaces to access the registered function models

### Implementation

The `FunctionModelManager` contains several important collections:

```mermaid
graph TD
    subgraph "FunctionModelManager"
        A["EXTERNAL_FUNCTION_LIST"] --> B["symbol2ExternalFunctionMap"]
        C["STD_MODEL_LIST"] --> D["symbol2StdModelMap"]
        E["address2SymbolConfigMap"]
    end
    
    F["Function Call"] --> G["getExternalFunction()"]
    G --> B
    
    H["C++ STL Function"] --> I["getStdModel()"]
    I --> D
    
    J["Function Address"] --> K["mapAddress2Symbol()"]
    K --> E
```

Sources: [src/main/java/com/bai/env/funcs/FunctionModelManager.java:53-102]()

The manager initializes two main categories of models:

1. **External Function Models**: Standard C library functions like `malloc`, `printf`, `strcpy`
2. **C++ STL Models**: Standard Template Library containers like `vector`, `list`, `map`

```java
private static final List<ExternalFunctionBase> EXTERNAL_FUNCTION_LIST = List.of(
        new LibcStartMainFunction(),
        new TopResultFunction(),
        // Heap functions
        new MallocFunction(),
        new CallocFunction(),
        ...
        // String functions
        new StrcatFunction(),
        new StrlenFunction(),
        ...
```

Sources: [src/main/java/com/bai/env/funcs/FunctionModelManager.java:53-90]()

### Key Methods

| Method | Purpose |
|--------|---------|
| `getExternalFunction(String symbol)` | Retrieves a function model by its symbol name |
| `getStdModel(String nameSpaceString)` | Retrieves a C++ STL model by its namespace |
| `mapAddress2Symbol(Address address, String symbol)` | Maps an address to a symbol for configuration |
| `initAll()` | Initializes all function models |

Sources: [src/main/java/com/bai/env/funcs/FunctionModelManager.java:147-213]()

## External Function Models

External functions are implemented through a hierarchy of base classes that provide common functionality for different types of functions.

### Base Classes

#### ExternalFunctionBase

The abstract base class for all external function models, providing:
- Symbol management
- Basic parameter access
- Abstract method for function invocation

#### VarArgsFunctionBase

Handles functions with variable arguments like `printf` and `scanf`:

```mermaid
flowchart TD
    A["VarArgsFunctionBase"] --> B["processVarArgsSignature()"]
    B --> C["Analyze format string"]
    C --> D["Define function signature"]
    D --> E["Generate parameter definitions"]
    E --> F["Write signature to database"]
```

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/VarArgsFunctionBase.java:40-167]()

Key functions:
- `processVarArgsSignature`: Analyzes the format string to determine required arguments
- `defineVarArgsSignature`: Creates a function signature based on the format string
- `writeSignature`: Writes the signature to the database

#### InputFunctionBase

Base class for functions that serve as taint sources (e.g., input functions):

```mermaid
flowchart TD
    A["InputFunctionBase.invoke()"] --> B["Get return ALoc"]
    B --> C{"Is taintedBufParamIndex set?"}
    C -->|"Yes"| D["Get buffer parameter"]
    D --> E["Taint buffer with new taint values"]
    E --> F["Set return value"]
    C -->|"No"| G{"Return new taint?"}
    G -->|"Yes"| H["Set top return value with taint"]
    G -->|"No"| I["Do nothing"]
```

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/InputFunctionBase.java:23-89]()

Key features:
- `setTaintedBufParamIndex`: Specifies which parameter contains the buffer to taint
- `setReturnNewTaint`: Specifies whether the return value should be tainted

#### TopResultFunction

A simplified model for functions whose return values are not important for analysis:

```java
public void invoke(PcodeOp pcode, AbsEnv inOutEnv, AbsEnv tmpEnv, Context context, Function callFunc) {
    ALoc retALoc = getReturnALoc(callFunc, false);
    if (retALoc == null) {
        return;
    }
    inOutEnv.set(retALoc, KSet.getTop(), true);
}
```

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/TopResultFunction.java:26-36]()

This model is used for functions like `strcmp`, `strncmp`, and others where we want to analyze both branches of conditionals that depend on the return value.

### Categories of Function Models

The system defines models for various categories of external functions:

| Category | Examples | Purpose |
|----------|----------|---------|
| Memory Functions | `malloc`, `free`, `calloc` | Model memory allocation/deallocation |
| String Functions | `strcpy`, `strlen`, `strcat` | Model string manipulation |
| Input Functions | `read`, `recv`, `getenv` | Model taint sources |
| VarArgs Functions | `printf`, `scanf` | Model functions with variable arguments |
| Utility Functions | `atoi`, `puts` | Model miscellaneous utilities |

Sources: [src/main/java/com/bai/env/funcs/FunctionModelManager.java:53-90]()

## C++ STL Models

BinAbsInspector also models C++ Standard Template Library containers to enable analysis of C++ programs.

```mermaid
graph TD
    subgraph "STL Models"
        A["CppStdModelBase"] --> B["ListModel"]
        A --> C["MapModel"]
        A --> D["VectorModel"]
    end
    
    E["C++ Function"] --> F["isStd()"]
    F --> G["getStdModel()"]
    G --> H["Retrieve appropriate model"]
    H --> I["Apply model to function"]
```

Sources: [src/main/java/com/bai/env/funcs/FunctionModelManager.java:92-97](), [src/main/java/com/bai/env/funcs/FunctionModelManager.java:130-196]()

The STL models are registered in the `STD_MODEL_LIST` and include:
- `ListModel`: Models std::list
- `MapModel`: Models std::map
- `VectorModel`: Models std::vector

The system identifies C++ STL functions through namespace analysis and pattern matching on their names.

## Function Model Workflow

When the analysis engine encounters a call to an external function, the following workflow occurs:

```mermaid
sequenceDiagram
    participant Visitor as "PcodeVisitor"
    participant Manager as "FunctionModelManager"
    participant Model as "Function Model"
    participant Env as "Abstract Environment"
    
    Visitor->>Visitor: Encounter CALL PcodeOp
    Visitor->>Manager: getExternalFunction(symbol)
    Manager-->>Visitor: Return function model
    
    alt VarArgs Function
        Visitor->>Model: processVarArgsSignature()
        Model->>Model: Analyze format string
        Model->>Model: Define function signature
    end
    
    Visitor->>Model: invoke(pcode, inOutEnv, tmpEnv, context, function)
    Model->>Env: Modify abstract environment
    
    alt Input Function
        Model->>Env: Taint buffer parameter
        Model->>Env: Set return value (possibly tainted)
    else Memory Function
        Model->>Env: Track allocation/deallocation
    else String Function
        Model->>Env: Modify string buffers
    end
    
    Model-->>Visitor: Return control
    Visitor->>Visitor: Continue analysis
```

Sources: [src/main/java/com/bai/env/funcs/FunctionModelManager.java:147-165](), [src/main/java/com/bai/env/funcs/externalfuncs/VarArgsFunctionBase.java:111-138](), [src/main/java/com/bai/env/funcs/externalfuncs/InputFunctionBase.java:49-87]()

## Function Model Registry

BinAbsInspector contains a comprehensive registry of function models, initialized when the system starts up. The registry includes:

1. External Functions (C standard library):
   - Memory management: `malloc`, `calloc`, `realloc`, `free`, etc.
   - String manipulation: `strcpy`, `strcat`, `strlen`, etc.
   - Input/output: `printf`, `scanf`, `puts`, etc.
   - Taint sources: `read`, `recv`, `getenv`, etc.

2. C++ STL Models:
   - Container models: `list`, `vector`, `map`

Sources: [src/main/java/com/bai/env/funcs/FunctionModelManager.java:53-97]()

## Integration with Analysis Engine

Function models integrate with the core analysis engine by:

1. Providing abstract implementations of external functions
2. Updating the abstract environment during analysis
3. Handling taint propagation for security analysis
4. Enabling interprocedural analysis

For details on how the abstract interpretation engine uses these function models, see [Core Engine](#2.1) and [Abstract Interpretation](#5.1).

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/InputFunctionBase.java:49-87](), [src/main/java/com/bai/env/funcs/externalfuncs/VarArgsFunctionBase.java:141-148](), [src/main/java/com/bai/env/funcs/externalfuncs/TopResultFunction.java:26-36]()

---

# Page: Vulnerability Checkers

# Vulnerability Checkers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/bai/checkers/MemoryCorruption.java](src/main/java/com/bai/checkers/MemoryCorruption.java)
- [src/main/java/com/bai/env/TaintMap.java](src/main/java/com/bai/env/TaintMap.java)

</details>



## Purpose and Scope

This document details the vulnerability checking system within BinAbsInspector, explaining how it detects various types of software vulnerabilities in binary code through static analysis. The vulnerability checkers analyze the abstract environment created during abstract interpretation to identify potential security issues indexed by Common Weakness Enumeration (CWE) identifiers.

For information about how the abstract environment is constructed, see [Core Engine](#2.1). For details on function modeling that supports vulnerability detection, see [Function Models](#2.2).

## Checker Architecture

The vulnerability checking system operates as a collection of specialized checkers, each responsible for detecting specific types of vulnerabilities. These checkers leverage the abstract interpretation results to identify potentially unsafe operations.

```mermaid
flowchart TD
    subgraph "Vulnerability Checking System"
        A["CheckerManager"] --> B["MemoryCorruption"]
        A --> C["FormatString"]
        A --> D["IntegerOverflow"]
        A --> E["OtherCheckers"]
    end

    subgraph "Analysis Engine"
        F["PcodeVisitor"] --> G["AbstractEnvironment"]
        G --> H["TaintMap"]
    end

    G --> A
    H --> A
```

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java](), [src/main/java/com/bai/env/TaintMap.java]()

The architecture consists of:

1. **CheckerManager**: Coordinates and invokes individual vulnerability checkers
2. **Vulnerability Checkers**: Specialized components that implement detection logic for specific vulnerability types
3. **Integration with Abstract Environment**: Checkers analyze the abstract states (AbsEnv, KSet) to identify vulnerabilities
4. **TaintMap**: Provides taint analysis capabilities used by checkers to track untrusted data flows

## Supported CWEs

BinAbsInspector implements checkers for the following Common Weakness Enumerations:

| CWE ID | Vulnerability Type | Description |
|--------|-------------------|-------------|
| CWE-119 | Buffer Overflow | Generic case of improper restriction of operations within the bounds of a memory buffer |
| CWE-125 | Out-of-bounds Read | Reading data past the end of the intended buffer |
| CWE-134 | Format String | Uncontrolled format string allowing attackers to crash or run code |
| CWE-190 | Integer Overflow | Integer wrap-around leading to buffer overflows or resource allocation failures |
| CWE-415 | Double Free | Freeing the same memory allocation twice |
| CWE-416 | Use After Free | Referencing memory after it has been freed |
| CWE-476 | NULL Pointer Dereference | Dereferencing a pointer that was expected to be valid but is NULL |
| CWE-787 | Out-of-bounds Write | Writing data past the end of the intended buffer |

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:33-46]()

## Memory Corruption Checker

The memory corruption checker is one of the most comprehensive checkers in BinAbsInspector, handling several related CWEs. The checker is implemented in `MemoryCorruption.java` and detects various memory-related vulnerabilities.

```mermaid
classDiagram
    class MemoryCorruption {
        +TYPE_READ: int
        +TYPE_WRITE: int
        +TYPE_ARGS: int
        +CWE119: String
        +CWE125: String
        +CWE415: String
        +CWE416: String
        +CWE476: String
        +CWE787: String
        +VERSION: String
        +checkNullPointerDereference()
        +checkUseAfterFree()
        +checkDoubleFree()
        +checkOutOfBound()
        +checkExternalCallParameters()
    }
```

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:33-319]()

### Vulnerability Detection Flow

The MemoryCorruption checker implements the following detection methods:

1. **Null Pointer Dereference** (`checkNullPointerDereference`): Detects when code attempts to dereference a null pointer, either for reading, writing, or as an argument to a function.

2. **Use After Free** (`checkUseAfterFree`): Identifies when a program attempts to use memory that has been freed.

3. **Double Free** (`checkDoubleFree`): Detects when a program attempts to free memory that has already been freed.

4. **Out-of-bounds Access** (`checkOutOfBound`): Detects when a program attempts to access memory beyond the allocated bounds of a buffer, with specialized checking for both heap and stack allocations.

5. **External Function Parameter Checking** (`checkExternalCallParameters`): Performs vulnerability checks on arguments passed to external functions.

```mermaid
flowchart TD
    A["Memory Access"] --> B{"Access Type?"}
    B -->|"Read/Load"| C["Check NULL Pointer (CWE-476)"]
    B -->|"Write/Store"| D["Check NULL Pointer (CWE-476)"]
    B -->|"Function Call"| E["Check Call Parameters"]
    
    C --> F{"Is Heap Access?"}
    D --> F
    
    F -->|"Yes"| G{"Is Chunk Valid?"}
    G -->|"No"| H["Report Use After Free (CWE-416)"]
    G -->|"Yes"| I["Check Out-of-Bounds (CWE-125/787)"]
    
    F -->|"No"| J{"Is Stack Access?"}
    J -->|"Yes"| K["Check Stack Out-of-Bounds"]
    
    E --> L["Check each parameter"]
    L --> M{"Is Free() call?"}
    M -->|"Yes"| N["Check Double Free (CWE-415)"]
    L --> O["Check NULL Pointer for relevant args"]
    L --> P["Check Use After Free for heap args"]
    L --> Q["Check Out-of-Bounds for non-global args"]
```

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:74-318]()

### Checker Integration with PcodeVisitor

Memory corruption checks are integrated at various points during program analysis:

1. **LOAD operations**: When the program loads from memory (read access)
2. **STORE operations**: When the program writes to memory (write access)
3. **CALL operations**: When the program invokes functions with pointer arguments

The `PcodeVisitor` from the Core Engine calls the appropriate checker methods at these points to detect potential vulnerabilities.

## Taint Analysis for Vulnerability Detection

The `TaintMap` class provides taint tracking functionality that supports vulnerability checking. Taint analysis tracks untrusted data through the program to identify where it might impact security-sensitive operations.

```mermaid
classDiagram
    class TaintMap {
        -taintId: int
        -MAX_TAINT_CNT: int
        -taintSourceToIdMap: Map
        +reset()
        +getTaintId()
        +getTaintSourceList()
        +getTaints()
    }
    
    class Source {
        -callSite: Address
        -context: Context
        -function: Function
        +getCallSite()
        +getContext()
        +getFunction()
    }
    
    TaintMap -- Source
```

Sources: [src/main/java/com/bai/env/TaintMap.java:15-128]()

### Taint Tracking Mechanism

The taint tracking system works by:

1. **Assigning Taint IDs**: Each taint source (e.g., user input function) gets a unique taint ID
2. **Taint Propagation**: Taint is propagated through operations during abstract interpretation
3. **Taint Bitmap**: Uses a bitmap representation where each bit corresponds to a specific taint source
4. **Source Tracking**: Maintains a mapping between taint IDs and their sources (function, context, call site)

```mermaid
flowchart LR
    A["Input Function Call"] --> B["Create Taint Source"]
    B --> C["Assign Taint ID"]
    C --> D["Generate Taint Bitmap"]
    D --> E["Propagate through Abstract Interpretation"]
    E --> F["Check at Security-Sensitive Points"]
    
    subgraph "TaintMap Implementation"
        G["Source Object"] --> H["taintSourceToIdMap"]
        H --> I["Taint Bitmap (64-bit long)"]
    end
```

Sources: [src/main/java/com/bai/env/TaintMap.java:74-126]()

## Checker Result Reporting

When vulnerabilities are detected, they are reported through the `CWEReport` class. Each report includes:

1. The CWE identifier
2. Vulnerability description
3. Location in the binary (address)
4. Analysis context
5. Version information

For example, when a null pointer dereference is detected, the checker creates a report like this:

```
CWEReport report = new CWEReport(CWE476, VERSION, details)
        .setAddress(address)
        .setContext(context);
Logging.report(report);
```

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:106-109]()

## Integration with Analysis Workflow

The vulnerability checkers are integrated into the overall analysis workflow as shown below:

```mermaid
sequenceDiagram
    participant Binary as "Binary File"
    participant Engine as "Analysis Engine"
    participant Solver as "InterSolver"
    participant Visitor as "PcodeVisitor"
    participant AbsEnv as "Abstract Environment"
    participant Checker as "Checker"
    
    Binary->>Engine: Load for analysis
    Engine->>Solver: Begin abstract interpretation
    
    loop For each instruction
        Solver->>Visitor: Process P-code
        Visitor->>AbsEnv: Update abstract state
        
        alt Memory Access or Function Call
            Visitor->>Checker: Invoke relevant checks
            Checker->>AbsEnv: Examine abstract values
            Checker-->>Visitor: Report vulnerabilities if found
        end
    end
    
    Engine->>Checker: Run final post-analysis checks
    Checker-->>Engine: Return vulnerability reports
```

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java](), [src/main/java/com/bai/env/TaintMap.java]()

## Limitations and Considerations

When using the vulnerability checkers, be aware of these considerations:

1. **False Positives**: Static analysis may report vulnerabilities that cannot be triggered in practice
2. **Limited Taint Sources**: The current implementation supports up to 64 distinct taint sources due to bitmap implementation
3. **Analysis Precision**: The accuracy of vulnerability detection depends on the precision of the abstract interpretation
4. **Safe Units**: To reduce false positives, the system allows for a configurable "safe unit" count when checking stack buffer boundaries

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:49-51](), [src/main/java/com/bai/env/TaintMap.java:64]()

---

# Page: Utility Systems

# Utility Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/bai/util/StringUtils.java](src/main/java/com/bai/util/StringUtils.java)
- [src/main/java/com/bai/util/Utils.java](src/main/java/com/bai/util/Utils.java)

</details>



The BinAbsInspector framework includes several utility components that provide essential support functions for the core analysis engine, function models, and vulnerability checkers. These utilities handle common operations such as string manipulation, memory operations, and program analysis tasks that are used throughout the codebase.

## Overview of Utility Systems

The utility systems in BinAbsInspector primarily consist of two main classes:

1. **Utils** - General utility functions for program analysis and memory operations
2. **StringUtils** - Specialized utilities for string manipulation and format string analysis

These utilities serve as the foundation for many operations performed by the core analysis engine and vulnerability checkers.

```mermaid
graph TD
    subgraph "BinAbsInspector Utility Systems"
        A["Utils"] --> B["Function Management"]
        A --> C["Memory/Pointer Operations"]
        A --> D["Program Analysis"]
        
        E["StringUtils"] --> F["String Extraction"]
        E --> G["String Manipulation"]
        E --> H["Format String Analysis"]
    end

    subgraph "Dependent Systems"
        I["Core Engine"] --> A
        I --> E
        J["Function Models"] --> A
        K["Vulnerability Checkers"] --> A
        K --> E
    end
```

Sources: [src/main/java/com/bai/util/Utils.java](), [src/main/java/com/bai/util/StringUtils.java]()

## General Utilities (Utils)

The `Utils` class provides a variety of helper methods that support the main functionality of BinAbsInspector, organized into several categories.

### Function Management Utilities

These utilities help with function identification, naming, and signature definition:

```mermaid
classDiagram
    class Utils {
        +registerExternalFunctionsConfig(Program, Config)
        +loadCustomExternalFunctionFromLabelHistory(Program)
        +defineMainFunctionSignature(Function)
        +isLeafFunction(Function)
    }
    
    class FunctionModelManager {
        +mapAddress2Symbol(Address, String)
    }
    
    Utils --> FunctionModelManager : uses
```

Sources: [src/main/java/com/bai/util/Utils.java:56-104](), [src/main/java/com/bai/util/Utils.java:110-152](), [src/main/java/com/bai/util/Utils.java:299-301]()

Key function management utilities include:

- **`registerExternalFunctionsConfig()`** - Reads mappings from a JSON file and associates function addresses with their symbolic names. This is crucial for correctly identifying library functions during analysis.

- **`loadCustomExternalFunctionFromLabelHistory()`** - Extracts function names from Ghidra's label history to create mappings between function addresses and symbols. Useful in GUI mode where users may have manually renamed functions.

- **`defineMainFunctionSignature()`** - Sets up the standard signature for the main function with appropriate parameters (`argc`, `argv`, `envp`).

- **`isLeafFunction()`** - Determines if a function is a "leaf" (doesn't call any other functions), which is useful for optimization during analysis.

### Memory and Pointer Operations

These utilities handle operations related to memory locations, pointer manipulation, and taint analysis:

```mermaid
classDiagram
    class Utils {
        +adjustLocalAbsVal(AbsVal, Context, int)
        +computePtrTaints(KSet, AbsEnv)
        +taintBuf(AbsEnv, AbsVal, long, boolean)
        +taintBufWithTop(AbsEnv, AbsVal, long)
    }
    
    class AbsVal {
        -Region region
        -long value
        +getRegion()
        +getValue()
        +isBigVal()
    }
    
    class KSet {
        -Set~AbsVal~ set
        -long taints
        +getTaints()
        +setTaints(long)
    }
    
    class AbsEnv {
        -Map~ALoc, KSet~ envMap
        +getOverlapEntry(ALoc)
        +set(ALoc, KSet, boolean)
    }
    
    Utils --> AbsVal : manipulates
    Utils --> KSet : manipulates
    Utils --> AbsEnv : manipulates
```

Sources: [src/main/java/com/bai/util/Utils.java:154-196](), [src/main/java/com/bai/util/Utils.java:228-271]()

Key memory and pointer utilities include:

- **`adjustLocalAbsVal()`** - Adjusts local abstract values to properly handle stack-based arguments. This is particularly important for analyzing function parameters and local variables.

- **`computePtrTaints()`** - Calculates the combined taint value from a pointer KSet by examining all possible memory locations it might point to.

- **`taintBuf()`** and **`taintBufWithTop()`** - Apply taint values to buffers pointed to by abstract values. These functions are essential for taint analysis and vulnerability detection.

### Program Analysis Utilities

These utilities support program analysis tasks and integration with external tools:

```mermaid
flowchart TD
    subgraph "Program Analysis Utilities"
        A["getAddress()"] --> B["Converts PcodeOp to Address"]
        C["getReferences()"] --> D["Finds references to symbols"]
        E["getEntryFunction()"] --> F["Locates program entry point"]
        G["checkZ3Installation()"] --> H["Verifies Z3 solver availability"]
    end
```

Sources: [src/main/java/com/bai/util/Utils.java:200-202](), [src/main/java/com/bai/util/Utils.java:209-220](), [src/main/java/com/bai/util/Utils.java:308-319](), [src/main/java/com/bai/util/Utils.java:326-343](), [src/main/java/com/bai/util/Utils.java:349-384]()

Notable program analysis utilities include:

- **`getAddress()`** - Retrieves the address associated with a particular P-code operation.

- **`getOrdinal()`** - Converts numbers to their ordinal representation (1st, 2nd, 3rd, etc.), which is used for generating readable reports.

- **`checkZ3Installation()`** - Verifies that the Z3 theorem prover is properly installed and available, as it's used for constraint solving during analysis.

- **`getReferences()`** - Finds all references to functions with specific symbol names, useful for identifying function call sites.

- **`getEntryFunction()`** - Determines the entry point function for an ELF or PE executable by parsing the binary headers.

## String Utilities (StringUtils)

The `StringUtils` class provides specialized utilities for working with strings in binary analysis:

```mermaid
classDiagram
    class StringUtils {
        +getStringFromProgramData(Address)
        +getByteArray(AbsVal, int)
        +strlen(AbsVal, AbsEnv)
        +indexOf(AbsVal, char, AbsEnv)
        +getString(AbsVal, AbsEnv)
        +copyString(AbsVal, AbsVal, AbsEnv, int)
        +getFunctionSignature(String, Function)
    }
    
    class AbsVal {
        +toBigInteger(int, boolean)
    }
    
    class KSet {
        +isNormal()
        +isSingleton()
        +iterator()
    }
    
    StringUtils --> AbsVal : uses
    StringUtils --> KSet : uses
```

Sources: [src/main/java/com/bai/util/StringUtils.java:46-197](), [src/main/java/com/bai/util/StringUtils.java:278-415]()

### String Extraction and Manipulation

These utilities help extract and manipulate strings from the binary:

- **`getStringFromProgramData()`** - Uses Ghidra's API to extract strings from memory addresses. This is particularly useful for finding constant strings in the binary.

- **`getByteArray()`** - Converts an abstract value to a byte array, taking into account endianness of the architecture.

- **`strlen()`** - Calculates the length of a string pointed to by an abstract value, similar to the C standard library function.

- **`getString()`** - Extracts a complete string starting from a pointer, handling both global strings and strings in the abstract environment.

- **`copyString()`** - Copies a string from one location to another in the abstract environment, simulating functions like `strcpy()`.

### Format String Analysis

The `StringUtils` class includes utilities specifically for analyzing format strings, which is crucial for detecting format string vulnerabilities:

```mermaid
flowchart TD
    A["Format String"] --> B["FORMAT_PATTERN Regex"]
    B --> C["getFunctionSignature()"]
    C --> D["toDataType()"] 
    C --> E["getSpecifier()"]
    C --> F["toParameter()"]
    D --> G["Returns Data Type for Format Specifier"]
    G --> H["FunctionDefinition"]
```

Sources: [src/main/java/com/bai/util/StringUtils.java:51-53](), [src/main/java/com/bai/util/StringUtils.java:278-415]()

Key format string analysis utilities include:

- **`FORMAT_PATTERN`** - A regular expression that matches format specifiers in printf-style format strings.

- **`toDataType()`** - Converts format specifiers (like `%d`, `%s`) to appropriate Ghidra data types, which is essential for correctly modeling variadic functions.

- **`getFunctionSignature()`** - Creates a function signature based on a format string, allowing proper modeling of functions like `printf()` and `scanf()`.

## Integration with Core Systems

The utility systems integrate with the core components of BinAbsInspector in several ways:

```mermaid
graph TD
    subgraph "Utility Systems"
        A["Utils"]
        B["StringUtils"]
    end
    
    subgraph "Core Engine"
        C["PcodeVisitor"] --> A
        D["Context Management"] --> A
        E["Abstract Environment"] --> A
        E --> B
    end
    
    subgraph "Function Models"
        F["FunctionModelManager"] --> A
        G["String Functions"] --> B
        H["I/O Functions"] --> B
    end
    
    subgraph "Vulnerability Checkers"
        I["Format String Checker"] --> B
        J["Buffer Overflow Checker"] --> A
        J --> B
    end
```

Sources: [src/main/java/com/bai/util/Utils.java:90-91](), [src/main/java/com/bai/util/Utils.java:124-125]()

The utility systems support the main components of BinAbsInspector in the following ways:

1. **Core Engine Support**:
   - Memory operations utilities assist with managing the abstract environment
   - Pointer adjustment utilities help with context management during function calls

2. **Function Model Support**:
   - External function mapping utilities help identify library functions
   - String utilities support the modeling of string manipulation functions
   - Format string utilities enable proper modeling of variadic functions

3. **Vulnerability Checker Support**:
   - Taint propagation utilities assist vulnerability checkers in tracking potentially unsafe data
   - String utilities help identify string-related vulnerabilities like buffer overflows and format string issues

## Summary

The utility systems in BinAbsInspector provide essential support functions that enable the core engine, function models, and vulnerability checkers to perform their tasks effectively. These utilities handle common operations like string manipulation, memory operations, and program analysis tasks, serving as the foundation for many of the tool's capabilities.

For more information about how these utilities are used in the core engine, see [Core Engine](#2.1). For details on function models that leverage these utilities, see [Function Models](#2.2), and for information on vulnerability checkers, see [Vulnerability Checkers](#2.3).

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [ghidra_scripts/BinAbsInspector.java](ghidra_scripts/BinAbsInspector.java)

</details>



This guide provides comprehensive instructions for using BinAbsInspector, a static analyzer for automated reverse engineering and vulnerability scanning in binaries. It covers installation, configuration, and operation across different interfaces. For technical details about the internal workings, see [Technical Details](#5), and for development information, see [Developer Guide](#4).

## Installation

BinAbsInspector requires Ghidra and Z3 to be installed on your system. Follow these steps to set up the environment:

### Prerequisites

1. **Ghidra**: Install Ghidra according to the [Ghidra's documentation](https://github.com/NationalSecurityAgency/ghidra#install)
2. **Z3 Theorem Prover**: Install Z3 (tested version: 4.8.15)

### Platform-Specific Z3 Installation

#### Windows
- Download a pre-built Z3 package from the official releases
- Extract the zip file
- Add a PATH environment variable pointing to the bin directory

#### Linux
There are two recommended options:
1. Download a suitable pre-build package from official releases
   - Extract the zip file
   - Copy the .so files to `/usr/local/lib/`
2. Build Z3 from source
   - Follow the "Building Z3 using make and GCC/Clang" instructions

#### macOS
- Similar to Linux installation

### Installing the BinAbsInspector Extension

1. Download the extension zip file from the release page
2. Install according to Ghidra Extension Notes:
   - Start Ghidra
   - Select `File → Install Extension`
   - Navigate to the downloaded zip file and select it
   - Restart Ghidra to complete the installation

Sources: [README.md:5-15]()

## Usage Methods

BinAbsInspector can be used in three different ways:

```mermaid
flowchart TD
    A["Binary File"] --> B{"Choose Interface"}
    B -->|"Option 1"| C["Headless Mode"]
    B -->|"Option 2"| D["Ghidra GUI"]
    B -->|"Option 3"| E["Docker Container"]
    
    C --> F["analyzeHeadless Command"]
    D --> G["Script Manager"]
    E --> H["Docker Command"]
    
    F --> I["Analysis Results"]
    G --> I
    H --> I
    
    I --> J["CWE Reports"]
```

### Headless Mode

Running BinAbsInspector from the command line without the Ghidra GUI:

```
$GHIDRA_INSTALL_DIR/support/analyzeHeadless <projectPath> <projectName> -import <file> -postScript BinAbsInspector "@@<scriptParams>"
```

Parameters:
- `<projectPath>`: Path to Ghidra project
- `<projectName>`: Name of Ghidra project
- `<file>`: Binary file to analyze
- `<scriptParams>`: Configuration options for BinAbsInspector

Example:
```
/opt/ghidra/support/analyzeHeadless ~/projects TestProject -import ~/binaries/test.bin -postScript BinAbsInspector "@@-all -json"
```

Sources: [README.md:28-48]()

### Ghidra GUI Mode

To run BinAbsInspector from within Ghidra's graphical interface:

1. Run Ghidra and import the target binary into a project
2. Analyze the binary with default settings
3. When analysis is complete, open `Window → Script Manager`
4. Find and double-click on `BinAbsInspector.java`
5. Set parameters in the configuration window and click OK
6. View the CWE reports in the console window
7. Double-click addresses in the report to navigate to the corresponding location in the code

Sources: [README.md:50-55](), [ghidra_scripts/BinAbsInspector.java:115-160]()

### Docker Mode

For containerized analysis:

1. Build the Docker image:
   ```
   git clone https://github.com/KeenSecurityLab/BinAbsInspector.git
   cd BinAbsInspector
   docker build . -t bai
   ```

2. Run the container:
   ```
   docker run -v $(pwd):/data/workspace bai "@@<script parameters>" -import <file>
   ```

Example:
```
docker run -v $(pwd):/data/workspace bai "@@-all -json" -import /data/workspace/test.bin
```

Sources: [README.md:57-64](), [Dockerfile:1-63]()

## Configuration Parameters

BinAbsInspector provides numerous options to customize the analysis process. These parameters can be passed via command line in headless mode or set in the GUI configuration dialog.

```mermaid
classDiagram
    class "BinAbsInspector Config" {
        <<interface>>
        Analysis Configuration
        Output Configuration
        Checker Selection
    }
    
    class "Analysis Configuration" {
        -K element
        -Call string length
        -Z3 timeout
        -Analysis timeout
        -Entry point
        -External map
    }
    
    class "Output Configuration" {
        -JSON format
        -Debug logging
    }
    
    class "Checker Selection" {
        -All checkers
        -Specific CWEs
    }
    
    "BinAbsInspector Config" --> "Analysis Configuration"
    "BinAbsInspector Config" --> "Output Configuration"
    "BinAbsInspector Config" --> "Checker Selection"
```

### Analysis Configuration Parameters

| Parameter | Format | Description | Default |
|-----------|--------|-------------|---------|
| `-K <kElement>` | Integer | KSet size limit | 5 |
| `-callStringK <callStringMaxLen>` | Integer | Call string maximum length | 1 |
| `-Z3Timeout <timeout>` | Integer | Z3 solver timeout (milliseconds) | 1000 |
| `-timeout <timeout>` | Integer | Overall analysis timeout (seconds) | 300 |
| `-entry <address>` | Hex address | Entry address for analysis | Automatic |
| `-externalMap <file>` | Path | External function model configuration file | Built-in |
| `-disableZ3` | Flag | Disable Z3 constraint solver | Enabled |

### Output Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `-json` | Output in JSON format instead of plain text |
| `-debug` | Enable detailed debugging log output |

### Checker Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `-all` | Enable all vulnerability checkers |
| `-check "<cweNo1>[;<cweNo2>...]"` | Enable specific checkers by CWE number |

Sources: [README.md:34-48](), [ghidra_scripts/BinAbsInspector.java:117-130]()

## Analysis Process

BinAbsInspector follows a structured approach to analyze binaries and detect vulnerabilities.

```mermaid
sequenceDiagram
    participant User
    participant BinAbsInspector as "BinAbsInspector"
    participant PrepareProgram as "prepare\nProgram()"
    participant Analyze as "analyze()"
    participant InterSolver as "InterSolver"
    participant Checkers as "CheckerManager"
    
    User->>BinAbsInspector: Run with parameters
    BinAbsInspector->>BinAbsInspector: Parse configuration
    BinAbsInspector->>PrepareProgram: Setup environment
    PrepareProgram-->>BinAbsInspector: Program ready
    BinAbsInspector->>Analyze: Start analysis
    
    alt Entry address specified
        Analyze->>InterSolver: Analyze from specified address
    else Entry not specified
        Analyze->>InterSolver: Analyze from main()
        alt main() not found
            Analyze->>InterSolver: Analyze from entry point
        end
    end
    
    InterSolver-->>Analyze: Analysis complete
    BinAbsInspector->>Checkers: Run vulnerability checkers
    Checkers-->>BinAbsInspector: Return vulnerability reports
    BinAbsInspector->>User: Display/output results
```

The analysis follows these steps:

1. Parse and apply configuration settings
2. Prepare the program and load required function models
3. Determine the entry point for analysis:
   - Use specified entry address if provided
   - Otherwise try to use `main()` function
   - Fall back to ELF entry point if needed
4. Perform abstract interpretation-based analysis
5. Run vulnerability checkers on the analyzed program
6. Report findings (in console or JSON format)

Sources: [ghidra_scripts/BinAbsInspector.java:32-99](), [ghidra_scripts/BinAbsInspector.java:115-160]()

## Understanding Results

BinAbsInspector produces reports for detected vulnerabilities based on Common Weakness Enumeration (CWE) classification. Results include:

1. CWE number and description
2. Location information (address and function)
3. Detailed explanation of the issue
4. Severity level

In GUI mode, the tool:
- Highlights vulnerable locations with a red background color
- Adds comments to the code with vulnerability details
- Displays a summary in the console window

For JSON output (via the `-json` option), a structured report is generated with machine-readable details of all detected issues.

Sources: [ghidra_scripts/BinAbsInspector.java:101-113]()

## Supported Vulnerability Checkers

BinAbsInspector can detect multiple types of vulnerabilities, organized by CWE numbers:

| CWE | Description | Checker |
|-----|-------------|---------|
| CWE78 | OS Command Injection | Detects unsanitized command execution |
| CWE119 | Buffer Overflow (generic) | Identifies general memory boundary violations |
| CWE125 | Out-of-bounds Read | Detects reading beyond buffer boundaries |
| CWE134 | Format String Vulnerability | Identifies uncontrolled format strings |
| CWE190 | Integer Overflow | Detects arithmetic operations that may overflow |
| CWE367 | Time-of-check Time-of-use (TOCTOU) | Identifies race conditions |
| CWE415 | Double Free | Detects memory freed multiple times |
| CWE416 | Use After Free | Identifies use of already freed memory |
| CWE426 | Untrusted Search Path | Detects path traversal issues |
| CWE467 | Use of sizeof() on Pointer Type | Identifies potential size miscalculations |
| CWE476 | NULL Pointer Dereference | Detects dereferences of null pointers |
| CWE676 | Use of Dangerous Function | Identifies calls to unsafe functions |
| CWE787 | Out-of-bounds Write | Detects writing beyond buffer boundaries |

To enable specific checkers, use the `-check` parameter followed by a semicolon-separated list of CWE numbers. For example, to check only for buffer overflows and format string vulnerabilities:

```
... -postScript BinAbsInspector "@@-check \"119;134\""
```

Sources: [README.md:66-81]()

## Troubleshooting

### Common Issues

1. **Z3 Installation Problems**
   - Ensure Z3 is properly installed and accessible in the system path
   - Verify that Z3 version is compatible (tested with 4.8.15)
   - For Java binding issues, replace the provided libraries with your own package

2. **Analysis Timeouts**
   - Increase timeout values using `-Z3Timeout` and `-timeout` parameters
   - For complex binaries, consider analyzing specific functions instead of the entire program

3. **Memory Issues**
   - Adjust the KSet size limit with the `-K` parameter
   - Increase JVM memory allocation for Ghidra

4. **No Vulnerabilities Found**
   - Verify that appropriate checkers are enabled
   - Check that the binary is properly imported and analyzed in Ghidra
   - Ensure the entry point or analyzed function is correct

Sources: [README.md:7-13](), [ghidra_scripts/BinAbsInspector.java:135-154]()

## Advanced Usage

### Custom Function Models

BinAbsInspector uses function models to understand the behavior of external libraries and functions. You can provide custom function models through an external map file:

```
-externalMap path/to/model/file
```

The model file defines how external functions behave in terms of:
- Parameter handling
- Return values
- Memory effects
- Taint propagation

### Performance Tuning

To optimize the analysis performance:

1. Adjust the KSet size (`-K` parameter)
   - Smaller values improve performance but may reduce precision
   - Larger values provide better precision but increase analysis time

2. Modify call string length (`-callStringK` parameter)
   - Controls the context sensitivity of the analysis
   - Higher values provide more precise results but increase analysis time

3. Set appropriate timeouts
   - Z3 solver timeout controls time spent on complex constraints
   - Analysis timeout prevents excessive processing on large binaries

Sources: [README.md:36-42]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This document provides detailed instructions for installing BinAbsInspector and its dependencies. BinAbsInspector is a static analyzer for binary vulnerability detection that runs as an extension to Ghidra. For information about using BinAbsInspector after installation, see [Command Line Interface](#3.2), [Ghidra Integration](#3.3), or [Docker Usage](#3.4).

## Installation Overview

Installing BinAbsInspector requires three main components:

1. Ghidra - The reverse engineering platform on which BinAbsInspector runs
2. Z3 - A theorem prover used for constraint solving during analysis
3. BinAbsInspector extension - The analyzer itself

```mermaid
flowchart TD
    Ghidra["Ghidra Platform"] --> BAI["BinAbsInspector Extension"]
    Z3["Z3 Theorem Prover"] --> BAI
    BAI --> Analysis["Binary Analysis Capabilities"]
    
    subgraph "Analysis"
        VulnCheckers["Vulnerability Checkers"]
        AbsInterpret["Abstract Interpretation"]
        FuncModels["Function Models"]
    end
```

Sources: [README.md:5-15]()

## System Requirements

| Component | Requirement |
|-----------|-------------|
| Operating System | Windows, Linux, or macOS |
| Architecture | x86, x64, ARMv7, AArch64 (supported binary formats) |
| Ghidra | Compatible version (see release notes) |
| Z3 | Version 4.8.15 (tested version) |
| Java | Version required by Ghidra |
| Disk Space | ~1GB for Ghidra plus extensions |

Sources: [README.md:3-4](), [README.md:6-7]()

## Installing Dependencies

### Ghidra

Ghidra is the foundation platform for BinAbsInspector:

1. Install Ghidra according to [Ghidra's documentation](https://github.com/NationalSecurityAgency/ghidra#install)
2. Verify Ghidra is working properly before proceeding

Sources: [README.md:6]()

### Z3 Theorem Prover

BinAbsInspector uses Z3 for constraint solving. Installation steps vary by operating system:

```mermaid
flowchart TD
    Z3["Z3 Installation"] --> Components["Two Components"]
    Components --> JavaPkg["Java Package"]
    Components --> NativeLib["Native Library"]
    
    JavaPkg --> Included["Included in BinAbsInspector's /lib"]
    JavaPkg --> Replace["Consider replacing for version compatibility"]
    
    NativeLib --> Windows["Windows Installation"]
    NativeLib --> Linux["Linux Installation"]
    NativeLib --> MacOS["macOS Installation"]
    
    Windows --> WinPrebuilt["Download pre-built package\nAdd bin directory to PATH"]
    Linux --> LinuxOptions["Two options"]
    LinuxOptions --> LinPrebuilt["Download pre-built package\nCopy .so files to /usr/local/lib/"]
    LinuxOptions --> LinBuild["Build from source\nusing make and GCC/Clang"]
    MacOS --> MacProcess["Similar to Linux process"]
```

Sources: [README.md:7-13](), [Dockerfile:37-45]()

#### Windows Installation

1. Download a pre-built Z3 package from [Z3 releases](https://github.com/Z3Prover/z3/releases)
2. Extract the zip file
3. Add the extracted `z3-${version}-win/bin` directory to your PATH environment variable

#### Linux Installation

**Option 1: Using Pre-built Package** (Recommended)
1. Download a suitable pre-built package from [Z3 releases](https://github.com/Z3Prover/z3/releases)
2. Extract the zip file
3. Copy `z3-${version}-glibc-${version}/bin/*.so` files to `/usr/local/lib/`

**Option 2: Building from Source**
1. Follow the instructions for [Building Z3 using make and GCC/Clang](https://github.com/Z3Prover/z3#building-z3-using-make-and-gccclang)

#### macOS Installation

The process is similar to Linux. Either use a pre-built package or build from source.

#### Important Note About Java Package

The Java package for Z3 is already included in the BinAbsInspector's `/lib` directory. However, for better version compatibility, it's recommended to replace it with the Java package matching your installed Z3 native library version.

Sources: [README.md:8-13]()

## Installing BinAbsInspector Extension

Once Ghidra and Z3 are properly installed, you can install the BinAbsInspector extension:

1. Download the extension zip file from the [BinAbsInspector release page](https://github.com/KeenSecurityLab/BinAbsInspector/releases)
2. Install the extension according to [Ghidra's Extension Installation Guide](https://ghidra-sre.org/InstallationGuide.html#GhidraExtensionNotes):
   - Start Ghidra
   - Select File → Install Extensions
   - Click the "+" button
   - Navigate to and select the downloaded zip file
   - Restart Ghidra when prompted

Sources: [README.md:14-15]()

## Alternative Installation Methods

### Building from Source

If you need to modify BinAbsInspector or want to use the latest development version, you can build it from source:

1. Install Ghidra and Z3 as described above
2. Install [Gradle 7.x](https://gradle.org/releases/) (tested version: 7.4)
3. Clone the repository: `git clone https://github.com/KeenSecurityLab/BinAbsInspector.git`
4. Navigate to the repository root
5. Run `gradle buildExtension`
6. The extension will be generated at `dist/${GhidraVersion}_${date}_BinAbsInspector.zip`
7. Install this zip file as a Ghidra extension using the method described above

Sources: [README.md:17-23]()

### Docker Installation

BinAbsInspector can also be run using Docker, which eliminates the need for manual dependency installation:

```mermaid
flowchart TD
    Clone["Clone Repository"] --> Build["Build Docker Image"]
    Build --> Run["Run BinAbsInspector via Docker"]
    Run --> Mount["Mount directory with binaries"]
    Run --> Params["Specify analysis parameters"]
```

1. Clone the repository: `git clone git@github.com:KeenSecurityLab/BinAbsInspector.git`
2. Navigate to the repository directory: `cd BinAbsInspector`
3. Build the Docker image: `docker build . -t bai`
4. Run BinAbsInspector with Docker: 
   ```
   docker run -v $(pwd):/data/workspace bai "@@<script parameters>" -import <file>
   ```

Replace `<script parameters>` with your desired analysis parameters and `<file>` with the path to the binary you want to analyze.

Sources: [README.md:57-64](), [Dockerfile:1-63]()

## Installation Verification

To verify that BinAbsInspector is correctly installed:

1. Launch Ghidra
2. Open Script Manager (Window → Script Manager)
3. Search for "BinAbsInspector.java"
4. If found, the extension is successfully installed

Sources: [README.md:50-55]()

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| "java.lang.UnsatisfiedLinkError" | Z3 native library not found | Ensure Z3 is correctly installed and its libraries are in the system's library path |
| Version compatibility issues | Mismatched Z3 Java package and native library | Use matching versions for Z3 components |
| BinAbsInspector not appearing in Script Manager | Extension not installed correctly | Verify installation, restart Ghidra, check extension path |
| "Missing Z3" error when running | Z3 library not in path | Check Z3 installation, especially PATH settings |

### Z3 Installation Verification

You can verify your Z3 installation by running the following commands:

For Windows:
```
where z3.exe
z3 --version
```

For Linux/macOS:
```
which z3
z3 --version
```

The commands should return the path to the Z3 executable and its version number.

### Docker Troubleshooting

If you encounter issues with the Docker installation:

1. Ensure Docker is installed and running
2. Check if you have permission to run Docker commands
3. Verify that you're mounting the correct directory with your binary files
4. Check Docker logs for detailed error messages

Sources: [README.md:8-13](), [Dockerfile:37-45]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [ghidra_scripts/BinAbsInspector.java](ghidra_scripts/BinAbsInspector.java)

</details>



This page provides detailed information on using BinAbsInspector's command line interface for automated binary analysis. The command line interface provides a powerful way to integrate BinAbsInspector into automated workflows and batch processing systems. For information about using BinAbsInspector within Ghidra's graphical interface, see [Ghidra Integration](#3.3), or for Docker-based usage, see [Docker Usage](#3.4).

## Overview

BinAbsInspector can be run in headless mode using Ghidra's `analyzeHeadless` tool, which allows you to perform analyses without the Ghidra GUI. The command line interface provides access to all of BinAbsInspector's functionality, including:

- Selection of vulnerability checkers to run
- Configuration of analysis parameters
- Specification of entry points for analysis
- Control of output format

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["analyzeHeadless Tool"]
    B --> C["BinAbsInspector Script"]
    C --> D["Config Parser"]
    D --> E["Program Analysis"]
    E --> F["Vulnerability Checkers"]
    F --> G["Analysis Results"]
    G --> H["JSON/Console Output"]
```

Sources: [README.md:28-35](), [ghidra_scripts/BinAbsInspector.java:115-126]()

## Command Syntax

The basic syntax for running BinAbsInspector in headless mode is:

```
$GHIDRA_INSTALL_DIR/support/analyzeHeadless <projectPath> <projectName> -import <file> -postScript BinAbsInspector "@@<scriptParams>"
```

Where:
- `$GHIDRA_INSTALL_DIR` is the directory where Ghidra is installed
- `<projectPath>` is the path to the Ghidra project directory
- `<projectName>` is the name of the Ghidra project
- `<file>` is the binary file to analyze
- `<scriptParams>` are the parameters for BinAbsInspector

Sources: [README.md:28-34]()

## Script Parameters

BinAbsInspector accepts the following script parameters to configure the analysis:

| Parameter | Description |
|-----------|-------------|
| `-K <kElement>` | KSet size limit - controls precision of abstract interpretation |
| `-callStringK <callStringMaxLen>` | Call string maximum length - affects context sensitivity |
| `-Z3Timeout <timeout>` | Z3 solver timeout in milliseconds |
| `-timeout <timeout>` | Overall analysis timeout in seconds |
| `-entry <address>` | Specific entry address to start analysis from |
| `-externalMap <file>` | External function model configuration file |
| `-json` | Output results in JSON format |
| `-disableZ3` | Disable Z3 constraint solver |
| `-all` | Enable all vulnerability checkers |
| `-debug` | Enable debugging log output |
| `-check "<cweNo1>[;<cweNo2>...]"` | Enable specific checkers by CWE number |

Sources: [README.md:35-49](), [ghidra_scripts/BinAbsInspector.java:116-130]()

### Parameter Processing Flow

The command line arguments are processed by the BinAbsInspector script through the following flow:

```mermaid
sequenceDiagram
    participant "analyzeHeadless" as AH
    participant "BinAbsInspector.java" as BI
    participant "HeadlessParser" as HP
    participant "Config" as CF
    participant "InterSolver" as IS
    participant "CheckerManager" as CM

    AH->>BI: run() with script arguments
    BI->>HP: parseConfig(scriptArgs)
    HP->>CF: create Config object
    BI->>BI: prepareProgram()
    BI->>BI: analyze()
    BI->>IS: run() on entry function
    IS-->>BI: Analysis complete
    BI->>CM: runCheckers(config)
    CM-->>BI: Return vulnerability reports
    BI->>AH: Output results
```

Sources: [ghidra_scripts/BinAbsInspector.java:115-161]()

## Choosing Entry Points

BinAbsInspector can start analysis from different entry points:

1. User-specified address with `-entry <address>`
2. The `main` function (default if available)
3. The program's entry point from the ELF header

```mermaid
flowchart TD
    A["analyze()"] --> B{"Entry address\nspecified?"}
    B -->|"Yes"| C["analyzeFromAddress()"]
    B -->|"No"| D{"main() function\navailable?"}
    D -->|"Yes"| E["analyzeFromMain()"]
    D -->|"No"| F["Use ELF entry point"]
    C --> G["InterSolver.run()"]
    E --> G
    F --> G
```

Sources: [ghidra_scripts/BinAbsInspector.java:67-99]()

## Enabling Vulnerability Checkers

BinAbsInspector supports several vulnerability checkers that can be enabled individually or all at once:

- Use `-all` to enable all checkers
- Use `-check "CWE1;CWE2;..."` to enable specific checkers

Available checkers include:
- CWE78 (OS Command Injection)
- CWE119 (Buffer Overflow)
- CWE125 (Out-of-bounds Read)
- CWE134 (Format String)
- CWE190 (Integer Overflow)
- CWE367 (TOCTOU)
- CWE415 (Double Free)
- CWE416 (Use After Free)
- CWE426 (Untrusted Search Path)
- CWE467 (Use of sizeof() on Pointer)
- CWE476 (NULL Pointer Dereference)
- CWE676 (Dangerous Function)
- CWE787 (Out-of-bounds Write)

Sources: [README.md:66-82](), [ghidra_scripts/BinAbsInspector.java:156-157]()

## Output Formats

BinAbsInspector can output results in two formats:

1. **Console output (default)**: Human-readable text shown in the terminal
2. **JSON format**: Machine-readable output when `-json` parameter is specified

The JSON output is useful for integration with other tools and automation systems.

## Example Commands

### Basic Analysis

Analyze a binary with default settings:

```
$GHIDRA_INSTALL_DIR/support/analyzeHeadless ~/projects myproject -import /path/to/binary -postScript BinAbsInspector "@@"
```

### Enabling Specific Checkers

Analyze a binary for buffer overflows and format string vulnerabilities:

```
$GHIDRA_INSTALL_DIR/support/analyzeHeadless ~/projects myproject -import /path/to/binary -postScript BinAbsInspector "@@-check \"119;134\""
```

### Analysis with Custom Configuration

Analyze a binary with custom KSet limit, Z3 timeout, and JSON output:

```
$GHIDRA_INSTALL_DIR/support/analyzeHeadless ~/projects myproject -import /path/to/binary -postScript BinAbsInspector "@@-K 5 -Z3Timeout 5000 -json"
```

### Starting from a Specific Address

Analyze a binary starting from a specific function address:

```
$GHIDRA_INSTALL_DIR/support/analyzeHeadless ~/projects myproject -import /path/to/binary -postScript BinAbsInspector "@@-entry 0x4005a0"
```

Sources: [README.md:28-49]()

## Implementation Details

The command line processing is implemented in the `BinAbsInspector.java` script. When running in headless mode, the script parses the command line arguments using the `HeadlessParser.parseConfig()` method, which creates a `Config` object containing all the analysis parameters.

The script follows this general execution flow:
1. Parse command line arguments
2. Initialize logging
3. Initialize function models
4. Check Z3 installation if enabled
5. Prepare the program for analysis
6. Register external function configurations
7. Initialize architecture-specific settings
8. Run analysis starting from the appropriate entry point
9. Run enabled vulnerability checkers
10. Output results

Sources: [ghidra_scripts/BinAbsInspector.java:115-161]()

## Troubleshooting

### Z3 Installation Issues

If you encounter issues with Z3, make sure it's properly installed. BinAbsInspector checks for Z3 during startup with the `Utils.checkZ3Installation()` method. You can disable Z3 with the `-disableZ3` parameter if needed.

### Memory Issues

For large binaries, you may need to increase Java's heap size. This can be done by setting the `JAVA_HOME_MEMORY_MB` environment variable before running the `analyzeHeadless` command.

### Timeouts

If analysis takes too long, you can:
- Set a timeout with `-timeout <seconds>`
- Reduce precision with a smaller KSet limit (`-K <value>`)
- Reduce call string length (`-callStringK <value>`)

Sources: [ghidra_scripts/BinAbsInspector.java:135-137](), [README.md:7-13]()

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [ghidra_scripts/BinAbsInspector.java](ghidra_scripts/BinAbsInspector.java)

</details>



This document details how to use BinAbsInspector within the Ghidra graphical user interface (GUI). For information about using BinAbsInspector via command line, see [Command Line Interface](#3.2). For Docker-based usage, see [Docker Usage](#3.4).

## 1. Overview

BinAbsInspector integrates with Ghidra as a script extension, providing a graphical interface for configuring and running binary vulnerability analysis. The integration allows users to:

- Configure analysis parameters through a dialog interface
- Run vulnerability scans on imported binaries
- View highlighted results directly in Ghidra's code browser
- Navigate directly to vulnerability locations in the binary

## 2. Integration Architecture

The Ghidra integration is implemented as a standard Ghidra script that leverages the Ghidra Script API to interact with the Ghidra platform.

```mermaid
flowchart TD
    subgraph "Ghidra Platform"
        A["Ghidra Script Manager"] --> B["BinAbsInspector.java Script"]
        C["Ghidra Code Browser"] --> D["Program API"]
        E["Ghidra Analysis Engine"]
    end
    
    subgraph "BinAbsInspector Core"
        F["InterSolver"] --> G["PcodeVisitor"]
        H["CheckerManager"] --> I["CWE Checkers"]
        J["FunctionModelManager"] --> K["Function Models"]
    end
    
    B --> L["ConfigDialog"]
    B --> F
    B --> H
    D <--> B
    B --> M["Result Visualization"]
    M --> C
```

**Diagram: BinAbsInspector Ghidra Integration Architecture**

Sources: [ghidra_scripts/BinAbsInspector.java:1-161]()

## 3. Running BinAbsInspector in Ghidra GUI

### 3.1 Prerequisites

Before running BinAbsInspector in Ghidra GUI, ensure:

1. BinAbsInspector extension is properly installed in Ghidra
2. Z3 solver is installed and configured correctly
3. Target binary is imported and analyzed in Ghidra

### 3.2 Launch Process

```mermaid
sequenceDiagram
    participant User
    participant ScriptManager as "Ghidra Script Manager"
    participant BAI as "BinAbsInspector.java"
    participant ConfigDialog as "Configuration Dialog"
    participant CoreEngine as "Analysis Engine"
    participant UI as "Ghidra UI"
    
    User->>ScriptManager: Open Script Manager
    User->>ScriptManager: Find BinAbsInspector.java
    User->>BAI: Double-click to run
    BAI->>ConfigDialog: Create and display dialog
    User->>ConfigDialog: Configure analysis parameters
    User->>ConfigDialog: Click OK to run
    ConfigDialog->>BAI: Return configuration
    BAI->>CoreEngine: Initialize and run analysis
    CoreEngine->>BAI: Return results
    BAI->>UI: Highlight vulnerabilities
    BAI->>UI: Add EOL comments
    User->>UI: Navigate to highlighted issues
```

**Diagram: BinAbsInspector Execution Workflow in Ghidra GUI**

Sources: [ghidra_scripts/BinAbsInspector.java:115-160](), [README.md:50-55]()

### 3.3 Step-by-Step Instructions

1. Run Ghidra and import the target binary into a project
2. Analyze the binary with default Ghidra analysis settings
3. When the analysis is complete, open `Window -> Script Manager`
4. Find `BinAbsInspector.java` in the script list
5. Double-click on the `BinAbsInspector.java` entry
6. Configure analysis parameters in the displayed configuration dialog
7. Click OK to start the analysis
8. View CWE reports in the console window
9. Double-click addresses in the report to navigate to the corresponding location in the code

Sources: [README.md:50-55]()

## 4. Configuration Options

When running BinAbsInspector from the Ghidra GUI, a configuration dialog appears with the following options:

| Parameter           | Description                                     | Default Value |
|---------------------|-------------------------------------------------|--------------|
| K Element           | KSet size limit                                 | 5            |
| Call String K       | Call string maximum length                      | 3            |
| Z3 Timeout          | Timeout for Z3 solver (in seconds)              | 30           |
| Analysis Timeout    | Overall analysis timeout (in seconds)           | 3600         |
| Entry Address       | Optional specific entry address                 | (Auto-detect)|
| External Map        | External function model configuration file      | (Optional)   |
| Disable Z3          | Option to disable Z3 solver                     | False        |
| Enabled Checkers    | List of CWE checkers to enable                  | Varies       |

Sources: [README.md:36-48](), [ghidra_scripts/BinAbsInspector.java:115-130]()

## 5. Result Visualization

After analysis completion, BinAbsInspector integrates results directly into the Ghidra interface:

1. **Highlighting**: Vulnerable code locations are highlighted in red
2. **Comments**: End-of-line comments are added with vulnerability descriptions
3. **Console Output**: Detailed CWE reports are printed to the console
4. **Navigation**: Clicking on report addresses jumps to the corresponding location

```mermaid
classDiagram
    class BinAbsInspector {
        +run()
        -prepareProgram()
        -analyze()
        -guiProcessResult()
    }
    
    class GlobalState {
        +currentProgram: Program
        +config: Config
        +ghidraScript: GhidraScript
        +arch: Architecture
    }
    
    class CWEReport {
        +getAddress(): Address
        +toString(): String
    }
    
    BinAbsInspector --> GlobalState: uses
    BinAbsInspector --> CWEReport: processes
    
    note for BinAbsInspector "Entry point script for Ghidra integration"
    note for GlobalState "Maintains state across analysis"
    note for CWEReport "Stores vulnerability information"
```

**Diagram: BinAbsInspector Result Processing Classes**

Sources: [ghidra_scripts/BinAbsInspector.java:101-113]()

The `guiProcessResult()` method is responsible for processing the analysis results in GUI mode:

1. It displays a popup with the number of CWE warnings found
2. Each vulnerable address is highlighted in red in the Ghidra code browser
3. End-of-line comments are added at each vulnerable address with the CWE report details
4. The CWE reports are also printed to the console for reference

Sources: [ghidra_scripts/BinAbsInspector.java:101-113]()

## 6. Internal Processing Flow

When BinAbsInspector runs within Ghidra, it follows this processing sequence:

1. **Initialization**: Creates configuration and initializes logging
2. **Program Preparation**: Sets up GlobalState with the current Ghidra program 
3. **Entry Point Selection**: 
   - Uses specified entry address if provided
   - Otherwise tries to find the "main" function
   - Falls back to the ELF entry point if "main" is not found
4. **Analysis Execution**: Runs the InterSolver on the selected entry point
5. **Checker Execution**: Runs all enabled vulnerability checkers
6. **Result Processing**: Highlights and annotates the code with findings

Sources: [ghidra_scripts/BinAbsInspector.java:32-160]()

## 7. Troubleshooting

Common issues when running BinAbsInspector in Ghidra:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Z3 solver error | Z3 not properly installed or configured | Ensure Z3 is installed correctly and Java can find the native libraries |
| No entry point found | Binary format not supported or corrupted header | Try specifying an entry address manually in the configuration |
| Analysis timeout | Binary too complex or infinite loops | Increase the analysis timeout value or analyze specific functions |
| Script not found | Extension not properly installed | Reinstall the extension and restart Ghidra |

Sources: [ghidra_scripts/BinAbsInspector.java:135-154](), [README.md:5-15]()

## 8. Conclusion

The Ghidra integration for BinAbsInspector provides a user-friendly interface for performing complex binary vulnerability analysis. By leveraging Ghidra's code browser and visualization capabilities, users can easily configure, run, and interpret the results of vulnerability scans directly in their reverse engineering workflow.

---

# Page: Docker Usage

# Docker Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This document explains how to use BinAbsInspector within a Docker container. Docker provides a consistent and isolated environment for running BinAbsInspector without needing to manually install dependencies such as Ghidra, Z3, and other requirements. For other installation methods, see [Installation](#3.1) or [Ghidra Integration](#3.3).

## Contents
- [Overview of Docker Support](#overview-of-docker-support)
- [Prerequisites](#prerequisites)
- [Building the Docker Image](#building-the-docker-image) 
- [Running Analyses with Docker](#running-analyses-with-docker)
- [Docker Image Architecture](#docker-image-architecture)
- [Advanced Usage](#advanced-usage)
- [Troubleshooting](#troubleshooting)

## Overview of Docker Support

BinAbsInspector's Docker support wraps the headless analysis functionality in a self-contained environment with all dependencies pre-configured. This provides several advantages:

- No need to manually install Ghidra, Z3, or Java
- Consistent environment across different host systems
- Simplified usage for one-off analyses
- Easy integration into automated workflows and CI/CD pipelines

The Docker container executes BinAbsInspector in Ghidra's headless mode, providing the same functionality as the CLI version but with all dependencies bundled.

Sources: [README.md:57-64](), [Dockerfile:1-64]()

## Prerequisites

To use BinAbsInspector with Docker, you need:

1. Docker installed on your system
2. Basic familiarity with Docker commands
3. Binary files to analyze

No other dependencies are required as everything needed will be included in the Docker image.

Sources: [README.md:57-64]()

## Building the Docker Image

The following diagram illustrates the Docker image build process:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Build Docker Image"]
    B --> C["Docker Image Creation Process"]
    
    subgraph "Docker Image Creation Process"
        D["Base Image: gradle:7-jdk17"] --> E["Install System Dependencies"]
        E --> F["Install Ghidra"]
        F --> G["Install Z3 Solver"]
        G --> H["Copy BinAbsInspector Source"]
        H --> I["Build Extension"]
        I --> J["Install Extension in Ghidra"]
        J --> K["Configure Entrypoint"]
    end
    
    C --> L["Ready-to-use 'bai' Image"]
```

To build the Docker image:

1. Clone the BinAbsInspector repository:
   ```bash
   git clone git@github.com:KeenSecurityLab/BinAbsInspector.git
   ```

2. Navigate to the repository directory:
   ```bash
   cd BinAbsInspector
   ```

3. Build the Docker image:
   ```bash
   docker build . -t bai
   ```

The build process installs Ghidra, Z3, and compiles BinAbsInspector, creating a ready-to-use Docker image tagged as `bai`.

Sources: [README.md:59-62](), [Dockerfile:3-61]()

## Running Analyses with Docker

The Docker container uses Ghidra's headless analyzer with BinAbsInspector configured as a post-script. The container's entry point is set to automatically run the analysis on the provided binary.

```mermaid
sequenceDiagram
    participant User
    participant DockerContainer as "Docker Container"
    participant Ghidra as "Ghidra Headless Analyzer"
    participant BAI as "BinAbsInspector Script"
    participant Target as "Target Binary"
    
    User->>DockerContainer: Run container with mounted volume
    User->>DockerContainer: Specify binary & parameters
    DockerContainer->>Ghidra: Execute headless analysis
    Ghidra->>Target: Import binary
    Ghidra->>BAI: Execute as post-script
    BAI->>Target: Perform vulnerability analysis
    BAI->>DockerContainer: Generate results
    DockerContainer->>User: Return analysis output
```

To run an analysis on a binary file:

```bash
docker run -v $(pwd):/data/workspace bai "@@<script parameters>" -import <file>
```

Where:
- `-v $(pwd):/data/workspace` mounts the current directory to the container's workspace
- `<script parameters>` are BinAbsInspector's options (see below)
- `<file>` is the path to the binary file to analyze (relative to your current directory)

### Available Script Parameters

| Parameter | Description |
|-----------|-------------|
| `-K <kElement>` | KSet size limit |
| `-callStringK <callStringMaxLen>` | Call string maximum length |
| `-Z3Timeout <timeout>` | Z3 timeout |
| `-timeout <timeout>` | Analysis timeout |
| `-entry <address>` | Entry address |
| `-externalMap <file>` | External function model config |
| `-json` | Output in JSON format |
| `-disableZ3` | Disable Z3 |
| `-all` | Enable all checkers |
| `-debug` | Enable debugging log output |
| `-check "<cweNo1>[;<cweNo2>...]"` | Enable specific checkers |

### Example Usage

```bash
# Analyze a binary with default parameters
docker run -v $(pwd):/data/workspace bai -import ./binaries/target.bin

# Enable all checkers with JSON output
docker run -v $(pwd):/data/workspace bai "@@-all -json" -import ./binaries/target.bin

# Analyze specific CWEs
docker run -v $(pwd):/data/workspace bai "@@-check \"119;125;787\"" -import ./binaries/target.bin
```

Sources: [README.md:57-64](), [Dockerfile:63-64]()

## Docker Image Architecture

The Docker image for BinAbsInspector contains the following components:

```mermaid
flowchart TD
    A["Docker Container"] --> B["Ghidra Installation"]
    A --> C["Z3 Solver"]
    A --> D["Java Runtime Environment"]
    A --> E["BinAbsInspector Extension"]
    
    subgraph "Ghidra Components"
        B --> G["Ghidra Core"]
        B --> H["Headless Analyzer"]
    end
    
    subgraph "BinAbsInspector Components"
        E --> I["Core Engine"]
        E --> J["Function Models"]
        E --> K["Vulnerability Checkers"]
        E --> L["Analysis Utilities"]
    end
    
    M["Mounted Volume"] --> N["Input Binaries"]
    M --> O["Analysis Results"]
    A --> M
```

The container is configured with:

1. Ghidra 10.4 PUBLIC installed in `/opt/ghidra`
2. Z3 version 4.8.15 with Java bindings
3. Pre-built BinAbsInspector extension installed in Ghidra
4. Entry point configured to run Ghidra's headless analyzer

The Docker container creates a temporary project and executes the analysis on the provided binary, outputting results to the console.

Sources: [Dockerfile:24-64]()

## Advanced Usage

### Using Custom Function Maps

You can use custom external function mapping files by placing them in the mounted volume and referencing them in the script parameters:

```bash
docker run -v $(pwd):/data/workspace bai "@@-externalMap /data/workspace/my_function_map.json" -import ./target.bin
```

### Analyzing Multiple Binaries

To analyze multiple binaries in a batch process, you can create a shell script:

```bash
#!/bin/bash
for binary in ./binaries/*.bin; do
    echo "Analyzing $binary..."
    docker run -v $(pwd):/data/workspace bai "@@-all -json" -import "$binary" > "${binary}_results.json"
done
```

### Using Custom Timeout Values

For complex binaries that require longer analysis times:

```bash
docker run -v $(pwd):/data/workspace bai "@@-timeout 600 -Z3Timeout 30" -import ./complex_binary.bin
```

Sources: [README.md:30-48]()

## Troubleshooting

### Common Issues and Solutions

1. **Permission Issues with Mounted Volumes**
   
   If you encounter permission problems when accessing files in the mounted volume:
   ```bash
   docker run -v $(pwd):/data/workspace --user $(id -u):$(id -g) bai "@@<parameters>" -import <file>
   ```

2. **Container Runs Out of Memory**
   
   For large binaries, allocate more memory to the container:
   ```bash
   docker run --memory=8g -v $(pwd):/data/workspace bai "@@<parameters>" -import <file>
   ```

3. **Analysis Takes Too Long**
   
   Adjust timeout parameters:
   ```bash
   docker run -v $(pwd):/data/workspace bai "@@-timeout 300 -Z3Timeout 20" -import <file>
   ```

4. **Container Doesn't See Input Files**
   
   Make sure you're mounting the correct directory and using relative paths correctly:
   ```bash
   # If your binary is in ./binaries/target.bin and you're in the root directory:
   docker run -v $(pwd):/data/workspace bai -import ./binaries/target.bin
   ```

Sources: [Dockerfile:63-64](), [README.md:57-64]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [src/main/java/com/bai/solver/PcodeVisitor.java](src/main/java/com/bai/solver/PcodeVisitor.java)
- [src/main/java/com/bai/util/Architecture.java](src/main/java/com/bai/util/Architecture.java)
- [src/main/java/com/bai/util/Config.java](src/main/java/com/bai/util/Config.java)

</details>



This guide provides information for developers who want to extend or contribute to BinAbsInspector. It covers the development environment setup, extension points for adding new capabilities, and testing procedures. For user-oriented documentation, see [User Guide](#3), and for technical details about the underlying systems, see [Technical Details](#5).

## Development Environment Setup

### Prerequisites

Before developing BinAbsInspector, you'll need to install:

- JDK 11 or higher
- Ghidra (tested with versions 9.2.x through 10.4)
- Z3 Theorem Prover (version 4.8.15 recommended)
- Gradle 7.x (for building)

### Building from Source

1. Clone the repository
2. Configure the Z3 library correctly (see installation instructions in the README)
3. Build the extension using:

```bash
gradle buildExtension
```

The extension will be generated at `dist/${GhidraVersion}_${date}_BinAbsInspector.zip`.

Sources: [README.md:17-23](), [Dockerfile:55-56]()

## Architecture Overview

BinAbsInspector is built on Ghidra and consists of several major components that can be extended:

```mermaid
flowchart TB
    subgraph "Extension Points"
        direction TB
        EP1["Vulnerability Checkers"]
        EP2["Function Models"]
        EP3["Region Models"]
        EP4["Architecture Support"]
    end
    
    subgraph "Core Components"
        direction TB
        CC1["AbstractInterpretation Engine"]
        CC2["PcodeVisitor"]
        CC3["Context Management"]
        CC4["Constraint Solver"]
    end
    
    EP1 --> CC1
    EP2 --> CC1
    EP3 --> CC1
    EP4 --> CC1
    CC1 --> CC2
    CC2 --> CC3
    CC2 --> CC4
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:44-96](), [README.md:83-100]()

## Adding Checkers

Checkers detect specific vulnerability patterns in the analyzed binary. Each checker implements detection logic for a specific Common Weakness Enumeration (CWE).

### Checker Architecture

```mermaid
classDiagram
    class CheckerManager {
        +loadAllCheckers(Config)
        +hasChecker(String)
        +registerChecker(String, Checker)
        +runAllCheckers()
    }
    
    class Checker {
        <<interface>>
        +check(Context)
        +getCheckerName()
        +getCWEId()
    }
    
    class MemoryCorruption {
        +checkNullPointerDereference()
        +checkOutOfBound()
        +checkUseAfterFree()
    }
    
    class IntegerOverflowUnderflow {
        +checkTaint()
    }
    
    CheckerManager --> Checker : manages
    Checker <|-- MemoryCorruption : implements
    Checker <|-- IntegerOverflowUnderflow : implements
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:525-536](), [README.md:66-81]()

### Creating a New Checker

To create a new checker:

1. Create a new class in the `com.bai.checkers` package that implements the `Checker` interface
2. Implement the required methods:
   - `check(Context)`: The main checking logic
   - `getCheckerName()`: Returns the name of the checker
   - `getCWEId()`: Returns the CWE ID this checker targets

Example skeleton for a new checker:

```java
package com.bai.checkers;

import com.bai.env.Context;

public class MyNewChecker implements Checker {
    
    @Override
    public boolean check(Context context) {
        // Your vulnerability detection logic here
        return true; // Return true if checking was successful
    }
    
    @Override
    public String getCheckerName() {
        return "MyNewVulnerability";
    }
    
    @Override
    public String getCWEId() {
        return "CWE-XXX"; // Replace with actual CWE ID
    }
}
```

### Registering a New Checker

To register your new checker with the system:

1. Modify the `CheckerManager` class to add your checker:
   ```java
   CheckerManager.registerChecker("CWE-XXX", new MyNewChecker());
   ```

2. Add your checker to the command-line options in `Config.java` to make it available for users

Sources: [src/main/java/com/bai/util/Config.java:93-105]()

## Adding Function Models

Function models simulate the behavior of external functions and standard library functions without analyzing their implementation.

### Function Model Architecture

```mermaid
classDiagram
    class FunctionModelManager {
        +getExternalFunction(String)
        +getStdModel(String)
        +isFunctionAddressMapped(Address)
        +isStd(Function)
    }
    
    class ExternalFunctionBase {
        +defineDefaultSignature(Function)
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)
    }
    
    class VarArgsFunctionBase {
        +processVarArgsSignature(PcodeOp, AbsEnv, Function)
    }
    
    class CppStdModelBase {
        +defineDefaultSignature(Function)
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)
    }
    
    FunctionModelManager --> ExternalFunctionBase : manages
    FunctionModelManager --> CppStdModelBase : manages
    ExternalFunctionBase <|-- VarArgsFunctionBase : extends
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:412-471]()

### Creating a New Function Model

To create a new function model for an external function:

1. Create a new class in the `com.bai.env.funcs.externalfuncs` package that extends `ExternalFunctionBase`
2. Implement the required methods:
   - `defineDefaultSignature(Function)`: Define parameter types and return type
   - `invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)`: Implement the function's behavior

Example skeleton for a new function model:

```java
package com.bai.env.funcs.externalfuncs;

import com.bai.env.AbsEnv;
import com.bai.env.Context;
import ghidra.program.model.listing.Function;
import ghidra.program.model.pcode.PcodeOp;

public class MyNewFunction extends ExternalFunctionBase {
    
    @Override
    public void defineDefaultSignature(Function function) {
        // Define parameter types and return type
    }
    
    @Override
    public void invoke(PcodeOp pcode, AbsEnv inOutEnv, AbsEnv tmpEnv, Context context, Function function) {
        // Implement function behavior in terms of abstract values
    }
}
```

### Registering a New Function Model

To register your new function model:

1. Add your function model to the `FunctionModelManager`:
   ```java
   FunctionModelManager.registerExternalFunction("functionName", new MyNewFunction());
   ```

2. To handle functions with different names but similar behavior, you can use the external mapping configuration file specified by `-externalMap` option

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:435-451]()

## Architecture Support

BinAbsInspector supports different architectures (x86, x64, ARMv7, AArch64). The architecture-specific behavior is encapsulated in the `Architecture` class.

```mermaid
classDiagram
    class Architecture {
        -String processor
        -boolean isLittleEndian
        -int wordBits
        -int defaultPointerSize
        -int pcIndex
        -int[] flagIndexes
        -int spIndex
        +isX86()
        +isArm32()
        +isAArch64()
        +getPcKSet(Address)
        +isCalleeSavedRegister(ALoc)
    }
    
    class ALoc {
        +getRegion()
        +getBegin()
        +getLen()
        +isPC()
        +isSP()
    }
    
    Architecture -- ALoc : uses
```

To add support for a new architecture:

1. Modify the `Architecture` class to add constants and logic for the new architecture
2. Implement architecture-specific methods like register handling and memory mapping

Sources: [src/main/java/com/bai/util/Architecture.java:13-253]()

## Testing

BinAbsInspector includes a testing framework for verifying new functionality.

### Test Types

1. **Unit Tests**: Test individual components in isolation
2. **Integration Tests**: Test interactions between components
3. **CWE Test Cases**: Test detection of specific vulnerabilities

### Creating Tests

1. Create test binaries with known vulnerabilities
2. Write test cases that run BinAbsInspector on these binaries
3. Verify that the expected vulnerabilities are detected

### Running Tests

Run the tests using Gradle:

```bash
gradle test
```

## Debugging

For debugging your extensions:

1. Enable debug mode with the `-debug` flag, which provides detailed logs
2. Use the Ghidra GUI for interactive debugging and visualization
3. Set breakpoints at key points in the analysis flow

### Common Issues

1. **Z3 Solver Timeout**: Increase the Z3 timeout with `-Z3Timeout <milliseconds>`
2. **Memory Consumption**: Adjust the K parameter with `-K <kElement>` to control abstract domain precision vs. memory usage
3. **Context Switching Issues**: Check the call string length with `-callStringK <callStringMaxLen>`

Sources: [src/main/java/com/bai/util/Config.java:94-98](), [src/main/java/com/bai/util/Config.java:177-182]()

## Configuration Parameters

The analyzer behavior can be controlled through various configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| K | KSet size limit | 50 |
| callStringK | Call string maximum length | 3 |
| Z3Timeout | Z3 timeout (milliseconds) | 1000 |
| timeout | Analysis timeout (seconds) | -1 (unlimited) |
| preserveCalleeSavedReg | Preserve callee-saved registers | false |

Sources: [src/main/java/com/bai/util/Config.java:116-126](), [README.md:35-48]()

## Development Workflow

```mermaid
flowchart LR
    A["Identify Extension Point"] --> B["Implement Class"]
    B --> C["Register Component"]
    C --> D["Write Tests"]
    D --> E["Debug & Refine"]
    E --> F["Submit Pull Request"]
```

When developing for BinAbsInspector:

1. Identify the extension point you want to target (checker, function model, etc.)
2. Implement the necessary classes following the architecture
3. Register your components with the appropriate manager
4. Test your changes with both targeted test cases and existing tests
5. Submit a pull request with your changes

## Docker Development Environment

A Docker environment is provided for easier development:

```bash
docker build . -t bai
docker run -v $(pwd):/data/workspace bai "@@<script parameters>" -import <file>
```

This creates a consistent development environment with all dependencies installed.

Sources: [Dockerfile:1-64](), [README.md:57-64]()

---

# Page: Adding Checkers

# Adding Checkers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/bai/checkers/MemoryCorruption.java](src/main/java/com/bai/checkers/MemoryCorruption.java)
- [src/main/java/com/bai/env/TaintMap.java](src/main/java/com/bai/env/TaintMap.java)

</details>



## Purpose and Scope

This guide explains how to implement new vulnerability checkers in BinAbsInspector. Checkers are components that detect specific types of vulnerabilities in binary code by analyzing the abstract execution state of a program. For information about testing your checkers, see [Testing](#4.3), and for details on the abstract interpretation framework that powers these checkers, see [Abstract Interpretation](#5.1).

## Checker Architecture

In BinAbsInspector, vulnerability checkers leverage the abstract environment and taint analysis results to identify potential security vulnerabilities in binary code. The CheckerManager orchestrates these checkers, which examine the program's abstract state to detect specific Common Weakness Enumeration (CWE) instances.

```mermaid
flowchart TD
    subgraph "Analysis Engine"
        AE["Abstract Environment"]
        TM["TaintMap"]
    end
    
    subgraph "Checker System"
        CM["CheckerManager"]
        CM --> MC["MemoryCorruption"]
        CM --> IO["IntegerOverflow"]
        CM --> FS["FormatString"]
        CM --> UAF["UseAfterFree"]
        CM --> NewChecker["New Custom Checker"]
    end
    
    AE --> MC
    AE --> IO
    AE --> FS
    AE --> UAF
    AE --> NewChecker
    
    TM --> MC
    TM --> FS
    TM --> NewChecker
    
    MC --> Reports["CWE Reports"]
    IO --> Reports
    FS --> Reports
    UAF --> Reports
    NewChecker --> Reports
```

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:32-43]()

## Understanding the TaintMap

Before implementing a checker, it's important to understand how BinAbsInspector tracks potentially untrusted data. The `TaintMap` class maintains a mapping between taint sources and taint IDs, which allows checkers to determine if data from untrusted sources is used in sensitive operations.

```mermaid
classDiagram
    class TaintMap {
        +static int taintId
        +static final int MAX_TAINT_CNT
        +static final Map~Source, Integer~ taintSourceToIdMap
        +static reset() void
        +static getTaintId(Address, Context, Function) int
        +static getTaintSourceList(long) List~Source~
        +static getTaints(Address, Context, Function) long
        +static getTaints(int) long
    }
    
    class Source {
        -Address callSite
        -Context context
        -Function function
        +getCallSite() Address
        +getContext() Context
        +getFunction() Function
    }
    
    TaintMap --> Source : "uses"
```

Sources: [src/main/java/com/bai/env/TaintMap.java:15-117]()

## Implementing a New Checker

To create a new vulnerability checker, follow these steps:

1. **Define target vulnerabilities**: Determine which CWE(s) your checker will detect
2. **Create a checker class**: Implement the detection logic in a new class
3. **Integrate with BinAbsInspector**: Add your checker to the CheckerManager

### 1. Define Target Vulnerabilities

Each checker should clearly identify which CWE(s) it targets. Define string constants for each CWE ID, as shown in the MemoryCorruption checker:

```
public static final String CWE119 = "CWE119"; // Buffer Overflow
public static final String CWE125 = "CWE125"; // Out-of-bounds Read
```

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:39-44]()

### 2. Create a Checker Class

Implement methods to analyze the program state and detect specific vulnerabilities. These methods typically:

- Inspect the abstract environment (`AbsEnv`)
- Analyze abstract values (`AbsVal`) and value sets (`KSet`)
- Check for potentially vulnerable conditions
- Report findings using the `CWEReport` class

For example, the MemoryCorruption checker implements several methods to detect different memory-related vulnerabilities:

| Method | Purpose |
|--------|---------|
| `checkNullPointerDereference` | Detects null pointer dereferences (CWE-476) |
| `checkUseAfterFree` | Detects use-after-free vulnerabilities (CWE-416) |
| `checkDoubleFree` | Detects double free vulnerabilities (CWE-415) |
| `checkOutOfBound` | Detects buffer overflows (CWE-119, CWE-125, CWE-787) |
| `checkExternalCallParameters` | Checks for vulnerabilities in function call parameters |

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:84-318]()

### 3. Vulnerability Reporting

When a vulnerability is detected, generate a `CWEReport` with:

- The CWE identifier
- A version number
- Descriptive details about the vulnerability
- The address where the vulnerability was detected
- The context in which it occurred

```mermaid
sequenceDiagram
    participant Checker as "Custom Checker"
    participant Report as "CWEReport"
    participant Logging as "Logging Utility"
    
    Checker->>Checker: Detect vulnerability condition
    Checker->>Report: create(cweId, version, details)
    Report-->>Checker: new report
    Checker->>Report: setAddress(address)
    Checker->>Report: setContext(context)
    Checker->>Logging: report(cweReport)
    Logging-->>Checker: return
```

Example from MemoryCorruption:

```
CWEReport report = new CWEReport(CWE476, VERSION, details)
        .setAddress(address)
        .setContext(context);
Logging.report(report);
```

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:106-109]()

## Example: Anatomy of the MemoryCorruption Checker

The MemoryCorruption checker is a comprehensive example that detects multiple memory-related vulnerabilities. Its structure provides a good template for new checkers:

```mermaid
classDiagram
    class MemoryCorruption {
        +static final int TYPE_READ
        +static final int TYPE_WRITE
        +static final int TYPE_ARGS
        +static final String CWE119
        +static final String CWE125
        +static final String CWE415
        +static final String CWE416
        +static final String CWE476
        +static final String CWE787
        +static final String VERSION
        -static Map~String, List~Integer~~ nullPointerDeferenceCallWhiteListMap
        -static int getSafeUnitCnt()
        -static boolean shouldCheckNullPointerArg(String, int)
        +static boolean checkNullPointerDereference(KSet, Address, Context, Function, int, int)
        +static boolean checkUseAfterFree(AbsVal, Address, Context, Function, int)
        +static boolean checkDoubleFree(AbsVal, Address, Context)
        -static boolean checkHeapOutOfBound(AbsVal, Address, Context, Function, int)
        -static boolean checkStackOutOfBound(AbsVal, Address, Context, Function, int)
        +static boolean checkOutOfBound(AbsVal, Address, Context, Function, int)
        +static boolean checkExternalCallParameters(PcodeOp, AbsEnv, AbsEnv, Context, Function)
    }
```

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:33-319]()

The checker's methods analyze different aspects of the program state:

1. **Access type constants**: Define constants for different types of memory access (read, write, function args)
2. **Helper methods**: Implement utility functions like `shouldCheckNullPointerArg`
3. **Check methods**: Implement specialized methods for each vulnerability type
4. **Parameter validation**: Handle edge cases and validate inputs before analysis
5. **Report generation**: Create detailed reports when vulnerabilities are detected

## Best Practices for Checker Implementation

When implementing a new checker, consider these best practices:

1. **Focus on a specific CWE or related CWEs**: Each checker should have a clear scope
2. **Handle edge cases**: Consider when abstract values are non-singleton, top, or otherwise imprecise
3. **Provide detailed reports**: Include specific information about the vulnerability context
4. **Minimize false positives**: Use whitelist mechanisms or safe guards when necessary
5. **Maintain statelessness**: Checkers should generally be stateless and rely on the abstract environment

## Testing Your Checker

For information about testing your new checker implementation, see the [Testing](#4.3) section of this wiki.

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:33-319](), [src/main/java/com/bai/env/TaintMap.java:15-117]()

---

# Page: Adding Function Models

# Adding Function Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/bai/env/funcs/FunctionModelManager.java](src/main/java/com/bai/env/funcs/FunctionModelManager.java)
- [src/main/java/com/bai/env/funcs/externalfuncs/AtoiFunction.java](src/main/java/com/bai/env/funcs/externalfuncs/AtoiFunction.java)
- [src/main/java/com/bai/env/funcs/externalfuncs/MallocUsableSizeFunction.java](src/main/java/com/bai/env/funcs/externalfuncs/MallocUsableSizeFunction.java)
- [src/main/java/com/bai/env/funcs/externalfuncs/ReadFunction.java](src/main/java/com/bai/env/funcs/externalfuncs/ReadFunction.java)
- [src/main/java/com/bai/env/funcs/externalfuncs/VarArgsFunctionBase.java](src/main/java/com/bai/env/funcs/externalfuncs/VarArgsFunctionBase.java)

</details>



## Purpose and Scope

This document explains how to extend BinAbsInspector by adding new function models. Function models are abstractions that simulate the behavior of external functions (like standard C library functions) and C++ STL components during analysis. They are essential for accurate vulnerability detection as they define how external code affects program state, propagates taint, and manipulates memory.

For information about using existing function models in analysis, see [User Guide](#3). For details about the abstract interpretation engine that uses these models, see [Abstract Interpretation](#5.1).

## Function Models Overview

```mermaid
classDiagram
    class "FunctionModelManager" {
        +static List~ExternalFunctionBase~ EXTERNAL_FUNCTION_LIST
        +static List~CppStdModelBase~ STD_MODEL_LIST
        +static getExternalFunction(String symbol)
        +static getStdModel(String nameSpaceString)
        +static initAll()
    }
    
    class "ExternalFunctionBase" {
        #List~String~ symbols
        #List~ParameterDefinition~ defaultParams
        #DataType returnType
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)
        +getSymbols()
        #addDefaultParam(String, DataType)
        #setReturnType(DataType)
    }
    
    class "CppStdModelBase" {
        #List~String~ symbols
        +getSymbols()
        +resetPool()
    }
    
    class "VarArgsFunctionBase" {
        #ArrayList~ParameterDefinitionImpl~ defaultParameters
        #processVarArgsSignature(PcodeOp, AbsEnv, Function)
        #setFormatStringParamIndex(int)
    }
    
    class "InputFunctionBase" {
        #setTaintedBufParamIndex(int)
        #setReturnNewTaint(boolean)
    }
    
    class "TopResultFunction" {
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)
    }
    
    class "Specific Models" {
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)
        +static getStaticSymbols()
    }
    
    "FunctionModelManager" --> "ExternalFunctionBase" : manages
    "FunctionModelManager" --> "CppStdModelBase" : manages
    "ExternalFunctionBase" <|-- "VarArgsFunctionBase"
    "ExternalFunctionBase" <|-- "InputFunctionBase"
    "ExternalFunctionBase" <|-- "TopResultFunction"
    "VarArgsFunctionBase" <|-- "Specific Models"
    "InputFunctionBase" <|-- "Specific Models"
</mermaid>

BinAbsInspector provides two main categories of function models:

1. **External Function Models**: Represent C library functions and system calls (e.g., `malloc`, `strcpy`, `printf`)
2. **C++ STL Models**: Represent C++ Standard Template Library containers (e.g., `std::vector`, `std::list`, `std::map`)

The `FunctionModelManager` maintains registries of both types of models and handles their initialization, lookup, and management.

Sources: [src/main/java/com/bai/env/funcs/FunctionModelManager.java:51-214]()

## Creating an External Function Model

To add a new function model for an external function (like a C library function), follow these steps:

### 1. Choose the Appropriate Base Class

Select one of the following base classes depending on the function's characteristics:

- `ExternalFunctionBase`: General base class for most functions
- `VarArgsFunctionBase`: For functions with variable arguments (like `printf`)
- `InputFunctionBase`: For functions that provide input (taint sources)
- `TopResultFunction`: For functions that always return a "top" (unknown) value

### 2. Create a New Model Class

Create a new Java class in the `com.bai.env.funcs.externalfuncs` package and extend the appropriate base class.

Here's a template for a basic external function model:

```mermaid
classDiagram
    class "ExternalFunctionBase" {
        #List~String~ symbols
        #List~ParameterDefinition~ defaultParams
        #DataType returnType
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)
    }
    
    class "NewFunctionModel" {
        -static Set~String~ staticSymbols
        +NewFunctionModel()
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)
        +static getStaticSymbols()
    }
    
    "ExternalFunctionBase" <|-- "NewFunctionModel"
```

### 3. Define Function Symbols

Define a set of symbols (function names) that should be handled by your model:

```java
private static final Set<String> staticSymbols = Set.of("function_name", "alternative_name");

public static Set<String> getStaticSymbols() {
    return staticSymbols;
}
```

### 4. Define Parameters and Return Type

In the constructor, define the parameters and return type of the function:

```java
public NewFunctionModel() {
    super(staticSymbols);
    addDefaultParam("param1", IntegerDataType.dataType);
    addDefaultParam("param2", PointerDataType.dataType);
    setReturnType(IntegerDataType.dataType);
}
```

### 5. Implement the `invoke` Method

Implement the `invoke` method to define the function's behavior during analysis:

```java
@Override
public void invoke(PcodeOp pcode, AbsEnv inOutEnv, AbsEnv tmpEnv, Context context, Function callFunc) {
    // Get return ALoc
    ALoc retALoc = getReturnALoc(callFunc, false);
    
    // Get parameters
    KSet param1 = getParamKSet(callFunc, 0, inOutEnv);
    KSet param2 = getParamKSet(callFunc, 1, inOutEnv);
    
    // Implement function-specific logic
    // ...
    
    // Set return value
    inOutEnv.set(retALoc, resultKSet, true);
}
```

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/AtoiFunction.java:1-52](), [src/main/java/com/bai/env/funcs/externalfuncs/MallocUsableSizeFunction.java:1-58]()

## Example: Basic External Function Model

Here's an example of a simple function model for the `atoi` function, which converts a string to an integer:

```mermaid
sequenceDiagram
    participant "FunctionModelManager" as FMM
    participant "AtoiFunction" as Atoi
    participant "AbsEnv" as AbsEnv
    
    Note over Atoi: Constructor defines<br/>parameters and return type
    FMM->>Atoi: invoke(pcode, inOutEnv, tmpEnv, context, callFunc)
    Atoi->>Atoi: getReturnALoc(callFunc, false)
    Atoi->>Atoi: getParamKSet(callFunc, 0, inOutEnv)
    
    alt ptrKSet.isTop()
        Atoi->>AbsEnv: set(retALoc, ptrKSet, true)
    else
        Note over Atoi: Check if input string is tainted
        loop for each AbsVal in ptrKSet
            Atoi->>AbsEnv: getOverlapEntry(tmp)
            Note over Atoi: Collect taints
        end
        Atoi->>AbsEnv: set(retALoc, KSet.getTop(taints), true)
    end
```

The `AtoiFunction` model:
1. Gets the return address location (ALoc)
2. Gets the pointer parameter KSet
3. If the pointer is a "top" value (unknown), returns a top value
4. Otherwise, checks if the input string is tainted and propagates taint to the return value
5. Sets the return value with appropriate taints

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/AtoiFunction.java:21-51]()

## Special Function Model Types

### Variable Arguments Functions

For functions with variable arguments (like `printf` or `scanf`), extend the `VarArgsFunctionBase` class:

```mermaid
sequenceDiagram
    participant "Caller" as Caller
    participant "VarArgsFunctionBase" as VarArgs
    participant "Program" as Program
    
    Caller->>VarArgs: processVarArgsSignature(pcode, absEnv, calleeFunc)
    VarArgs->>VarArgs: getReturnALoc(calleeFunc, false)
    VarArgs->>VarArgs: getParamKSet(calleeFunc, formatStringParamIndex, absEnv)
    
    alt get format string
        VarArgs->>VarArgs: Extract format specifiers
        VarArgs->>VarArgs: getVarArgsSignature(address)
        
        alt signature exists
            VarArgs->>VarArgs: Use existing signature
        else need to define new signature
            VarArgs->>VarArgs: defineVarArgsSignature(calleeFunc, address, fmtString)
            VarArgs->>Program: startTransaction
            VarArgs->>VarArgs: getFunctionSignature(format, callee)
            VarArgs->>VarArgs: writeSignature(caller, address, functionDefinition)
            VarArgs->>Program: endTransaction
        end
    end
```

When implementing a variable arguments function model:

1. Extend `VarArgsFunctionBase`
2. Set the format string parameter index with `setFormatStringParamIndex(int idx)`
3. Parse the format string to determine the number and types of arguments
4. Define parameter signatures dynamically based on the format string

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/VarArgsFunctionBase.java:40-166]()

### Input Functions (Taint Sources)

For functions that provide input (taint sources like `read`, `gets`, etc.), extend the `InputFunctionBase` class:

```mermaid
classDiagram
    class "ExternalFunctionBase" {
        #List~String~ symbols
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)
    }
    
    class "InputFunctionBase" {
        #int taintedBufParamIndex
        #boolean returnNewTaint
        #setTaintedBufParamIndex(int)
        #setReturnNewTaint(boolean)
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)
    }
    
    class "ReadFunction" {
        -static Set~String~ staticSymbols
        +ReadFunction()
        +static getStaticSymbols()
    }
    
    "ExternalFunctionBase" <|-- "InputFunctionBase"
    "InputFunctionBase" <|-- "ReadFunction"
```

The `ReadFunction` example:
1. Defines symbols for the `read` function
2. Sets up parameters (file descriptor, buffer, count)
3. Specifies which parameter will receive tainted data (index 1, the buffer)
4. Sets the return type
5. Configures whether the return value should have a new taint marker

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/ReadFunction.java:1-27]()

## Registering Function Models

To make your function model available in BinAbsInspector, add it to the `EXTERNAL_FUNCTION_LIST` in `FunctionModelManager.java`:

```mermaid
flowchart TD
    A["New Function Model"] --> B["Add to EXTERNAL_FUNCTION_LIST<br/>in FunctionModelManager"]
    B --> C["FunctionModelManager.initAll()"]
    C --> D["initSymbol2ExternalFunctionMap()"]
    D --> E["Model available via<br/>getExternalFunction(symbol)"]
```

Steps to register a model:

1. Add your model to the `EXTERNAL_FUNCTION_LIST` in `FunctionModelManager.java`:
   ```java
   private static final List<ExternalFunctionBase> EXTERNAL_FUNCTION_LIST = List.of(
       // Existing models...
       new YourNewFunction(),
       // More models...
   );
   ```

2. The model's symbols will be registered in the `symbol2ExternalFunctionMap` when `initAll()` is called.

3. Your model will then be available through `getExternalFunction(String symbol)` when BinAbsInspector encounters a call to your modeled function.

Sources: [src/main/java/com/bai/env/funcs/FunctionModelManager.java:53-90](), [src/main/java/com/bai/env/funcs/FunctionModelManager.java:105-113]()

## Adding C++ STL Models

For C++ STL containers, the process is similar but uses the `CppStdModelBase` class:

1. Create a new class that extends `CppStdModelBase`
2. Define the symbols (container names) that your model handles
3. Implement container-specific logic
4. Add your model to the `STD_MODEL_LIST` in `FunctionModelManager.java`

```mermaid
flowchart TD
    A["New STL Model<br/>(extends CppStdModelBase)"] --> B["Add to STD_MODEL_LIST<br/>in FunctionModelManager"]
    B --> C["FunctionModelManager.initAll()"]
    C --> D["initSymbol2StdModelMap()"]
    D --> E["Model available via<br/>getStdModel(nameSpaceString)"]
```

Sources: [src/main/java/com/bai/env/funcs/FunctionModelManager.java:92-97](), [src/main/java/com/bai/env/funcs/FunctionModelManager.java:115-123]()

## Best Practices

1. **Handle Top Values**: Always check if input parameters are "top" values and handle them appropriately.

2. **Propagate Taint**: If your function transforms data, ensure that taint is properly propagated to the result.

3. **Memory Management**: For functions that allocate or free memory, update the heap model accordingly.

4. **Error Cases**: Consider how your function behaves in error cases and model those scenarios.

5. **Documentation**: Include clear comments explaining the function's behavior and any special cases.

6. **Testing**: Test your model with both normal and edge cases to ensure it behaves as expected.

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/AtoiFunction.java:32-51](), [src/main/java/com/bai/env/funcs/externalfuncs/MallocUsableSizeFunction.java:33-57]()

## Function Model Lifecycle

```mermaid
sequenceDiagram
    participant "BinAbsInspector" as BAI
    participant "PcodeVisitor" as Visitor
    participant "FunctionModelManager" as FMM
    participant "FunctionModel" as Model
    
    BAI->>FMM: initAll()
    Note over FMM: Registers all models
    
    BAI->>Visitor: visit(PcodeOp)
    
    alt is CALL instruction
        Visitor->>Visitor: visit_CALL(pcode, inOutEnv, tmpEnv)
        Visitor->>Visitor: Analyze call target
        
        alt is external function
            Visitor->>FMM: getExternalFunction(symbol)
            FMM-->>Visitor: Return function model
            
            alt model found
                Visitor->>Model: invoke(pcode, inOutEnv, tmpEnv, context, callFunc)
                Model->>Model: Process parameters
                Model->>Model: Apply function-specific logic
                Model->>Model: Set return value/state
            else no model
                Visitor->>Visitor: Handle unknown external call
            end
        end
    end
```

When BinAbsInspector analyzes a program:

1. `FunctionModelManager.initAll()` registers all function models
2. When a function call is encountered, `PcodeVisitor` looks up the function symbol
3. If a model is found, its `invoke()` method is called to simulate the function
4. The model updates the abstract environment to reflect the function's effects
5. Analysis continues with the updated state

Sources: [src/main/java/com/bai/env/funcs/FunctionModelManager.java:207-213]()

## Conclusion

Adding function models to BinAbsInspector allows you to expand its analysis capabilities by accurately modeling the behavior of external functions and C++ STL components. By following the patterns and practices outlined in this document, you can create models that help improve vulnerability detection in binary applications.

For related topics, see [Adding Checkers](#4.1) for implementing new vulnerability checkers and [Testing](#4.3) for testing your new models.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration_test.yml](.github/workflows/integration_test.yml)
- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [src/integration/java/IntegrationTestBase.java](src/integration/java/IntegrationTestBase.java)

</details>



This page provides a comprehensive overview of the testing infrastructure for BinAbsInspector. It explains how the testing system is organized, how to run existing tests, and how to write new tests for both unit and integration test suites. For information about implementing new vulnerability checkers or function models, see [Adding Checkers](#4.1) and [Adding Function Models](#4.2) respectively.

## Testing Architecture

BinAbsInspector implements a two-tiered testing approach consisting of unit tests and integration tests. Unit tests verify individual components in isolation, while integration tests validate the system's behavior on real binary files.

```mermaid
flowchart TD
    subgraph "BinAbsInspector Testing"
        A["Unit Tests"] --> C["Gradle Test Task"]
        B["Integration Tests"] --> D["Gradle IntegrationTest Task"]
        
        C --> E["GitHub Actions CI"]
        D --> E
    end
    
    subgraph "Test Dependencies"
        F["Ghidra API"]
        G["Z3 Solver"]
        H["Test Binary Files Repository"]
    end
    
    A --> F
    A --> G
    B --> F
    B --> G
    B --> H
```

Sources: [.github/workflows/unittest.yml:1-52](), [.github/workflows/integration_test.yml:1-57]()

## Unit Testing

Unit tests focus on testing individual components of the system in isolation. They validate the correctness of specific functions, classes, or modules without requiring a complete binary analysis workflow.

### Running Unit Tests

Unit tests can be run using Gradle:

```bash
./gradlew test
```

These tests are automatically run by GitHub Actions on every push and pull request to ensure code quality.

### Unit Test Structure

Unit tests are organized by component, with test classes typically following the naming convention `*Test.java`. Each test class contains multiple test methods that focus on specific functionality or edge cases.

```mermaid
classDiagram
    class AbstractUnitTest {
        +setUp()
        +tearDown()
    }
    
    class ComponentTest {
        +testSpecificFunctionality()
        +testEdgeCases()
        +testErrorHandling()
    }
    
    AbstractUnitTest <|-- ComponentTest
```

Sources: [.github/workflows/unittest.yml:1-52]()

## Integration Testing

Integration tests validate the end-to-end functionality of BinAbsInspector by analyzing real binary files and verifying the results. These tests ensure that all components work together correctly.

### Integration Test Base Class

The `IntegrationTestBase` class provides the foundation for all integration tests. It extends Ghidra's `AbstractGhidraHeadlessIntegrationTest` and provides utility methods for setting up and analyzing programs.

```mermaid
classDiagram
    class AbstractGhidraHeadlessIntegrationTest {
        +ghidraTestEnvironment
    }
    
    class IntegrationTestBase {
        +static initEnv()
        +prepareProgram(File file)
        +analyzeFromMain(Program program)
        +analyzeFromAddress(Program program, Address address)
        +getAllContexts()
    }
    
    class SpecificIntegrationTest {
        +testSpecificVulnerability()
        +validateResults()
    }
    
    AbstractGhidraHeadlessIntegrationTest <|-- IntegrationTestBase
    IntegrationTestBase <|-- SpecificIntegrationTest
```

Sources: [src/integration/java/IntegrationTestBase.java:1-71]()

### Integration Test Workflow

The integration test workflow involves:

1. Loading a binary file into Ghidra
2. Setting up the analysis environment
3. Running the analysis from a specified entry point
4. Validating the results against expected outcomes

```mermaid
flowchart TD
    A["Load Binary"] --> B["Initialize Environment"]
    B --> C["Set up Program"]
    C --> D["Choose Entry Point"]
    D --> E["Run Analysis"]
    E --> F["Validate Results"]
    
    D --> G["analyzeFromMain()"]
    D --> H["analyzeFromAddress()"]
    G --> E
    H --> E
```

Sources: [src/integration/java/IntegrationTestBase.java:34-65]()

### Running Integration Tests

Integration tests can be run using Gradle:

```bash
./gradlew integrationTest
```

These tests require access to the test binary files which are stored in a separate repository (`KeenSecurityLab/BinAbsInspector-binaries`).

Sources: [.github/workflows/integration_test.yml:47-51]()

## Writing New Tests

### Writing Unit Tests

To write a new unit test:

1. Create a new test class in the appropriate package under `src/test/java`
2. Extend the relevant base test class if applicable
3. Implement test methods using JUnit annotations
4. Mock dependencies where appropriate to isolate the component being tested

### Writing Integration Tests

To write a new integration test:

1. Create a new test class that extends `IntegrationTestBase`
2. Override the necessary methods to set up your specific test case
3. Implement test methods that:
   - Load the binary file
   - Run the analysis
   - Verify the expected results

Example structure for an integration test:

```java
public class VulnerabilityTest extends IntegrationTestBase {
    
    @Test
    public void testBufferOverflow() throws Exception {
        // Load program
        Program program = prepareProgram(new File("path/to/binary"));
        
        // Run analysis
        analyzeFromMain(program);
        
        // Verify results
        List<Context> contexts = getAllContexts();
        // Assert expected behavior
    }
}
```

Sources: [src/integration/java/IntegrationTestBase.java:24-71]()

## Continuous Integration

BinAbsInspector uses GitHub Actions for continuous integration. Both unit tests and integration tests are run automatically on:
- Every push to any branch
- Every pull request to the main branch

### CI Environment Setup

The CI environment sets up:
1. JDK 17
2. Ghidra 10.4
3. Z3 solver 4.8.15
4. Test binary files (for integration tests)

```mermaid
flowchart TD
    A["GitHub Push/PR"] --> B["GitHub Actions"]
    
    subgraph "CI Setup"
        B --> C["Setup JDK 17"]
        B --> D["Cache Dependencies"]
        B --> E["Setup Ghidra 10.4"]
        B --> F["Setup Z3 4.8.15"]
        B --> G["Checkout Test Binaries"]
    end
    
    subgraph "Test Execution"
        C --> H["Run Unit Tests"]
        D --> H
        E --> H
        F --> H
        
        C --> I["Run Integration Tests"]
        D --> I
        E --> I
        F --> I
        G --> I
    end
```

Sources: [.github/workflows/unittest.yml:9-51](), [.github/workflows/integration_test.yml:9-56]()

## Test Binary Files

Integration tests require real binaries to analyze. These are stored in a separate repository (`KeenSecurityLab/BinAbsInspector-binaries`) and are automatically checked out during CI execution.

For local development, you'll need to clone this repository into the correct location:

```bash
git clone https://github.com/KeenSecurityLab/BinAbsInspector-binaries.git src/integration/resources/binaries
```

This structure keeps the main repository lightweight while providing the necessary test files for comprehensive testing.

Sources: [.github/workflows/integration_test.yml:47-51]()

## Best Practices for Testing

1. **Test Coverage**: Aim for high test coverage, especially for critical components like vulnerability checkers and function models.

2. **Isolated Tests**: Unit tests should be isolated and not depend on external state or resources.

3. **Real-world Scenarios**: Integration tests should cover real-world vulnerabilities and edge cases.

4. **Performance**: Be mindful of test performance, especially for integration tests that analyze complex binaries.

5. **Clear Assertions**: Make assertions clear and specific to simplify debugging when tests fail.

---

# Page: Technical Details

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/bai/env/Context.java](src/main/java/com/bai/env/Context.java)
- [src/main/java/com/bai/solver/PcodeVisitor.java](src/main/java/com/bai/solver/PcodeVisitor.java)
- [src/main/java/com/bai/util/Architecture.java](src/main/java/com/bai/util/Architecture.java)
- [src/main/java/com/bai/util/Config.java](src/main/java/com/bai/util/Config.java)

</details>



This page provides an in-depth technical explanation of the internal workings of BinAbsInspector. It covers the core components that power the static analysis engine, focusing on the abstract interpretation framework, memory model, and how program states are represented and manipulated. For information about the overall architecture, see [Architecture](#2), and for vulnerability checkers see [Vulnerability Checkers](#2.3).

## Abstract Interpretation Framework

BinAbsInspector employs abstract interpretation to analyze binaries without executing them. This approach allows for sound analysis of program behavior by executing operations on abstract values representing sets of potential concrete values.

### Abstract Domain

The abstract domain in BinAbsInspector is primarily represented by the `KSet` class, which models abstract values in the analysis.

```mermaid
classDiagram
    class KSet {
        -Set~AbsVal~ set
        -int bits
        -Set~Object~ taints
        +insert(AbsVal) KSet
        +join(KSet) KSet
        +isTop() boolean
        +isBottom() boolean
        +isNormal() boolean
        +getBits() int
        +getTaints() Set
    }
    
    class AbsVal {
        -Region region
        -long value
        -BigInteger bigValue
        +getRegion() Region
        +getValue() long
        +isBigVal() boolean
        +toBigInteger() BigInteger
    }
    
    class TaintMap {
        -Map~Long, Set~ taintMap
        +getTaints(ALoc, Context, Function) long
        +addTaint(ALoc, Object) void
        +isTainted(KSet) boolean
    }
    
    KSet --> AbsVal : contains
    KSet --> TaintMap : uses for taint tracking
```

The abstract domain has several important elements:

- **KSet**: Represents a set of abstract values with a specific bit-width. It can be in one of three states:
  - Top (⊤): Represents any possible value (imprecise)
  - Bottom (⊥): Represents no values (unreachable code)
  - Normal: A finite set of specific abstract values

- **AbsVal**: Models a single abstract value, consisting of:
  - A memory region (e.g., stack, heap, global)
  - An offset within that region
  - Support for both 64-bit values and arbitrary-precision values

- **TaintMap**: Tracks the propagation of tainted inputs through the program

Sources: [src/main/java/com/bai/env/KSet.java](), [src/main/java/com/bai/env/AbsVal.java](), [src/main/java/com/bai/env/TaintMap.java]()

### Abstract Environment

The abstract environment (`AbsEnv`) maps abstract memory locations to their corresponding abstract values.

```mermaid
classDiagram
    class AbsEnv {
        -Map~ALoc, KSet~ envMap
        +get(ALoc) KSet
        +set(ALoc, KSet, boolean) void
        +join(AbsEnv) AbsEnv
        +getEnvMap() Map
    }
    
    class ALoc {
        -Region region
        -long begin
        -int len
        +getRegion() Region
        +getBegin() long
        +getLen() int
        +isReg() boolean
        +isSP() boolean
        +isPC() boolean
    }
    
    AbsEnv --> ALoc : maps to KSet
    ALoc --> KSet : represents value at
```

Key components:

- **AbsEnv**: Maps abstract memory locations to abstract values (KSets)
- **ALoc**: Represents an abstract memory location, defined by:
  - A memory region
  - A starting offset
  - A length in bytes

These components work together to model the state of memory and registers at each program point. The abstract environment uses weak updates (joining values) when a memory location might refer to multiple concrete locations, and strong updates when precise.

Sources: [src/main/java/com/bai/env/AbsEnv.java](), [src/main/java/com/bai/env/ALoc.java]()

### Context Management

BinAbsInspector uses a context-sensitive approach to interprocedural analysis through the `Context` class, which maintains program state during analysis.

```mermaid
classDiagram
    class Context {
        -Function function
        -long[] callstring
        -Map~Address, AbsEnv~ inValues
        -Map~Address, AbsEnv~ outValues
        -JImmutableTreeMap~ALoc, KSet~ exitValue
        -Worklist worklist
        +getValueBefore(Address) AbsEnv
        +getValueAfter(Address) AbsEnv
        +setValueBefore(Address, AbsEnv) void
        +setValueAfter(Address, AbsEnv) void
        +insertToWorklist(Address) void
        +loop() void
        +initContext(AbsEnv, boolean) boolean
    }
    
    class Worklist {
        -LinkedList~Address~ list
        +push(Address) void
        +pop() Address
        +isEmpty() boolean
    }
    
    class ContextTransitionTable {
        -Map transitions
        +add(Address, Context) void
        +get(Address, long[]) Set
    }
    
    Context --> Worklist : uses
    Context --> AbsEnv : maps addresses to
    Context o--> ContextTransitionTable : records transitions
```

The context system provides:

- **Context-sensitivity**: Using a k-callstring approach to distinguish different calling contexts
- **State tracking**: Mapping program addresses to abstract environments before and after execution
- **Worklist algorithm**: For efficient fixpoint computation of the analysis
- **Function returns**: Tracking and mapping return states back to call sites

The `Context.mainLoop()` method drives the interprocedural analysis, processing each context and switching between contexts as functions are called and return. This allows for precise analysis across function boundaries.

Sources: [src/main/java/com/bai/env/Context.java:33-490]()

## PcodeVisitor System

The `PcodeVisitor` is the heart of BinAbsInspector's analysis engine, traversing and interpreting the Ghidra P-code operations.

### P-code Processing Workflow

```mermaid
flowchart TD
    A["PcodeVisitor.visit(Address)"] --> B["Get instruction at address"]
    B --> C["Process each P-code operation"]
    C --> D{"Determine P-code type"}
    
    D -->|"CALL"| E["Process function call"]
    D -->|"LOAD"| F["Process memory load"]
    D -->|"STORE"| G["Process memory store"]
    D -->|"CBRANCH"| H["Process conditional branch"]
    D -->|"Other operations"| I["Process arithmetic/logical ops"]
    
    E --> J["Update abstract environment"]
    F --> J
    G --> J
    H --> J
    I --> J
    
    H --> K["Process path constraints"]
    
    J --> L["Process next instruction"]
```

The PcodeVisitor processes each P-code operation in an instruction and updates the abstract environment accordingly. It has specialized handlers for different types of operations, such as:

- Memory operations (`LOAD`, `STORE`)
- Function calls (`CALL`, `CALLIND`)
- Control flow operations (`BRANCH`, `CBRANCH`)
- Arithmetic and logical operations (`INT_ADD`, `INT_EQUAL`, etc.)

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:44-1153]()

### Path Exploration and Constraint Solving

For conditional branches, BinAbsInspector can use the Z3 constraint solver to determine feasible paths.

```mermaid
flowchart TD
    A["Encounter CBRANCH"] --> B["Extract condition"]
    B --> C{"Can determine\npath feasibility?"}
    
    C -->|"Yes"| D["Follow known path"]
    C -->|"No"| E["Use Z3 solver if enabled"]
    
    E --> F["Create constraint system"]
    F --> G["Solve constraints"]
    G --> H{"Solution found?"}
    
    H -->|"Yes"| I["Filter abstract values\nbased on constraints"]
    H -->|"No/Timeout"| J["Follow both paths"]
    
    I --> K["Process next address"]
    D --> K
    J --> K
```

The constraint solving process:

1. When encountering a conditional branch, attempts to determine path feasibility
2. If the condition is unknown, uses Z3 constraint solver (if enabled)
3. Creates a system of constraints from the basic block leading to the branch
4. Filters the abstract values based on the constraints for each path
5. Enables more precise analysis by avoiding infeasible paths

This approach improves precision when analyzing loops and complex control flow structures.

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:160-247]()

### Memory Model and Access Handling

BinAbsInspector models memory through different region types, each representing a different segment of program memory.

```mermaid
classDiagram
    class Region {
        <<interface>>
        +isGlobal() boolean
        +isLocal() boolean
        +isHeap() boolean
        +isReg() boolean
        +isUnique() boolean
    }
    
    class Global {
        +getInstance() Global
        +isGlobal() boolean
    }
    
    class Local {
        -Function function
        -long size
        +getLocal(Function) Local
        +isLocal() boolean
        +getFunction() Function
        +getSize() long
    }
    
    class Heap {
        -long base
        -long size
        -long allocSite
        +isHeap() boolean
        +getSize() long
        +getAllocSite() long
    }
    
    class Reg {
        +getInstance() Reg
        +isReg() boolean
    }
    
    Region <|-- Global
    Region <|-- Local
    Region <|-- Heap
    Region <|-- Reg
```

Key memory regions:

- **Global**: Represents the global memory space
- **Local**: Models function-specific stack frames
- **Heap**: Represents dynamically allocated memory regions
- **Reg**: Models CPU registers

Memory access operations (`LOAD` and `STORE`) are carefully handled to:

1. Check for potential memory corruption issues
2. Handle pointer arithmetic
3. Propagate taint information
4. Update the abstract environment

Sources: [src/main/java/com/bai/env/region/](), [src/main/java/com/bai/solver/PcodeVisitor.java:474-595]()

## Configuration and Architecture Support

### Configuration Parameters

BinAbsInspector has numerous configurable parameters that affect the analysis precision and performance.

```mermaid
classDiagram
    class Config {
        -int z3TimeOut
        -boolean isDebug
        -boolean isOutputJson
        -int K
        -int callStringK
        -List~String~ checkers
        -String entryAddress
        -int timeout
        -boolean isEnableZ3
        -String externalMapPath
        -boolean preserveCalleeSavedReg
        +getZ3TimeOut() int
        +getK() int
        +getCallStringK() int
        +isEnableZ3() boolean
        +getTimeout() int
        +getCheckers() List
    }
    
    class HeadlessParser {
        <<static>>
        +parseConfig(String) Config
    }
    
    HeadlessParser --> Config : creates
```

Key configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `z3TimeOut` | Timeout for Z3 constraint solver in milliseconds | 1000 |
| `K` | Size limit for abstract value sets | 50 |
| `callStringK` | Maximum length of call strings for context-sensitivity | 3 |
| `isEnableZ3` | Whether to use Z3 constraint solver | true |
| `timeout` | Overall analysis timeout in seconds | -1 (no timeout) |
| `preserveCalleeSavedReg` | Whether to preserve callee-saved registers in function calls | false |

These parameters allow tuning the analysis for different precision and performance requirements.

Sources: [src/main/java/com/bai/util/Config.java:15-391]()

### Architecture Support

BinAbsInspector supports multiple architectures through the `Architecture` class, which handles architecture-specific details.

```mermaid
classDiagram
    class Architecture {
        -String processor
        -boolean isLittleEndian
        -int wordBits
        -int defaultPointerSize
        -int pcIndex
        -int[] flagIndexes
        -int spIndex
        +isX86() boolean
        +isArm32() boolean
        +isAArch64() boolean
        +getDefaultPointerSize() int
        +getPcIndex() int
        +getSpIndex() int
        +getPcKSet(Address) KSet
        +isCalleeSavedRegister(ALoc) boolean
    }
    
    Architecture --> KSet : creates for PC
```

Supported architectures:

- **x86** (32-bit and 64-bit)
- **ARM** (32-bit)
- **AArch64** (64-bit)

Architecture-specific handling includes:

- Register conventions (calling conventions)
- Stack pointer and program counter operations
- Endianness considerations
- Callee-saved registers for function calls

The `Architecture` class provides methods for determining architecture properties and performing architecture-specific operations, such as creating appropriate program counter values or identifying callee-saved registers.

Sources: [src/main/java/com/bai/util/Architecture.java:14-253]()

## Abstract Execution Engine

The abstract execution engine is the core that drives the analysis. It processes instructions by interpreting their P-code operations and updating the abstract state accordingly.

```mermaid
sequenceDiagram
    participant Context
    participant PcodeVisitor
    participant AbsEnv
    participant ConSolver as "ConstraintSolver"
    participant FuncModel as "FunctionModelManager"
    
    Context->>PcodeVisitor: loop()
    loop While worklist not empty
        Context->>PcodeVisitor: visit(address)
        PcodeVisitor->>PcodeVisitor: Process each P-code
        
        alt LOAD operation
            PcodeVisitor->>AbsEnv: get(source ALoc)
            PcodeVisitor->>AbsEnv: set(destination ALoc, KSet)
        else STORE operation
            PcodeVisitor->>AbsEnv: get(source ALoc)
            PcodeVisitor->>AbsEnv: set(destination ALoc, KSet)
        else CALL operation
            PcodeVisitor->>FuncModel: getExternalFunction(name)
            alt External function
                FuncModel-->>PcodeVisitor: Return function model
                PcodeVisitor->>FuncModel: invoke()
            else Internal function
                PcodeVisitor->>Context: getContext(callSite, function)
                PcodeVisitor->>Context: initContext(environment)
                PcodeVisitor->>Context: pushActive(newContext)
            end
        else CBRANCH operation
            PcodeVisitor->>ConSolver: processConstraints(address, env)
            ConSolver-->>PcodeVisitor: Return constrained environments
            PcodeVisitor->>Context: Update worklist with next addresses
        end
        
        PcodeVisitor-->>Context: Return control or switch context
    end
```

The key components of the execution engine work together:

1. **Context** manages the analysis worklist and current state
2. **PcodeVisitor** processes P-code operations
3. **AbsEnv** stores and updates the abstract state
4. **FunctionModelManager** provides models for external functions
5. **ConstraintSolver** handles path constraints for branches

The analysis continues until the worklist is empty or a timeout is reached. Context switching occurs when:
- A function call is encountered
- A function returns
- The current context's worklist is exhausted

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:44-1153](), [src/main/java/com/bai/env/Context.java:300-490]()

## Memory Safety Checking

The abstract execution engine incorporates memory safety checking directly into the P-code processing. This allows detection of potential vulnerabilities during analysis.

```mermaid
flowchart TD
    A["Memory operation (LOAD/STORE)"] --> B["Extract pointer KSet"]
    B --> C{"Is pointer KSet TOP?"}
    
    C -->|"Yes"| D["Skip checks (imprecise)"]
    C -->|"No"| E["Check for NULL pointers"]
    
    E --> F["Check for Use-After-Free"]
    F --> G["Check for Out-of-Bounds"]
    
    G --> H{"Is pointer from heap?"}
    H -->|"Yes"| I["Check heap bounds"]
    
    G --> J{"Is pointer from stack?"}
    J -->|"Yes"| K["Check stack frame bounds"]
    
    I --> L["Adjust pointer if needed"]
    K --> L
    
    L --> M["Perform memory operation"]
    D --> M
```

Memory safety checks are integrated into memory operations:

- **NULL pointer dereference** (CWE-476): Checks if pointer could be NULL
- **Use-after-free** (CWE-416): Checks if accessed heap regions have been freed
- **Out-of-bounds read** (CWE-125): Checks if memory read exceeds allocated bounds
- **Out-of-bounds write** (CWE-787): Checks if memory write exceeds allocated bounds

These checks are performed in `visit_LOAD` and `visit_STORE` methods, ensuring that potential vulnerabilities are detected during the analysis phase.

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:510-594]()

---

# Page: Abstract Interpretation

# Abstract Interpretation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/bai/env/Context.java](src/main/java/com/bai/env/Context.java)
- [src/main/java/com/bai/solver/PcodeVisitor.java](src/main/java/com/bai/solver/PcodeVisitor.java)
- [src/main/java/com/bai/util/Architecture.java](src/main/java/com/bai/util/Architecture.java)
- [src/main/java/com/bai/util/Config.java](src/main/java/com/bai/util/Config.java)

</details>



Abstract interpretation is the core static analysis technique used in BinAbsInspector to approximate program behavior without execution. This page describes the abstract interpretation framework implementation in BinAbsInspector, explaining how it models program state, interprets instructions, and analyzes code paths to detect security vulnerabilities.

For taint tracking mechanisms that build on this foundation, see [Taint Analysis](#5.2). For specific memory modeling details, see [Memory Modeling](#5.3).

## 1. Overview of Abstract Interpretation in BinAbsInspector

BinAbsInspector implements abstract interpretation using a worklist-based fixed-point algorithm to analyze Ghidra's P-code representation of binary programs. P-code is Ghidra's intermediate language that normalizes different processor instructions into a simplified set of operations.

The analysis maintains an abstract representation of program state that approximates possible values and behaviors at each program point. This includes modeling registers, memory, and the relationships between values.

### Key Components

```mermaid
flowchart TD
    subgraph "Abstract Interpretation Engine"
        A["PcodeVisitor"] --> B["Abstract Environment"]
        A --> C["Context Management"]
        C --> B
        A --> D["Constraint Solver"]
        B --> E["Abstract Values"]
        B --> F["Memory Model"]
    end
    
    subgraph "Program Representation"
        G["Ghidra P-code"] --> A
    end
    
    subgraph "Results"
        A --> H["Vulnerability Detection"]
        A --> I["Control Flow Analysis"]
    end
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:44-54]()

## 2. Abstract Domain

The abstract domain defines how program values are approximated during analysis. BinAbsInspector uses several key abstractions:

### 2.1 Abstract Locations (ALoc)

ALocs represent memory locations, including registers, stack variables, heap objects, and global memory. Each ALoc is defined by:
- A memory region (register, global, local, heap)
- A base address within the region
- A size in bytes

### 2.2 Abstract Values (AbsVal)

AbsVals represent concrete values that may exist during program execution. Each AbsVal contains:
- A region reference (where the value is stored)
- A numerical value or offset
- Associated taint information (for tracking potentially dangerous inputs)

### 2.3 Value Sets (KSet)

KSets represent sets of possible values for a particular program location. They can be in one of three states:
- **TOP**: Represents any possible value (unknown)
- **BOTTOM**: Represents no possible values (unreachable)
- **Normal**: Contains a finite set of abstract values

```mermaid
classDiagram
    class ALoc {
        +Region region
        +long begin
        +int len
        +getALoc(Varnode) ALoc
        +isReg() boolean
        +isGlobal() boolean
        +isHeap() boolean
        +isLocal() boolean
    }
    
    class AbsVal {
        +Region region
        +long value
        +boolean isBigVal
        +getPtr(Region, long) AbsVal
    }
    
    class KSet {
        +Set~AbsVal~ set
        +int bits
        +Set~Object~ taints
        +isTop() boolean
        +isBot() boolean
        +isNormal() boolean
        +join(KSet) KSet
        +add(KSet) KSet
        +sub(KSet) KSet
    }
    
    class AbsEnv {
        +Map~ALoc, KSet~ envMap
        +get(ALoc) KSet
        +set(ALoc, KSet, boolean) void
        +join(AbsEnv) AbsEnv
    }
    
    KSet --* "many" AbsVal
    AbsEnv --* "many" KSet
    AbsEnv --o "many" ALoc
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:3-9]()

## 3. Abstract Interpretation Engine

The abstract interpretation engine is responsible for analyzing code and computing the abstract state at each program point.

### 3.1 PcodeVisitor

The `PcodeVisitor` class is the core of the abstract interpretation engine. It visits P-code operations, updates abstract environments, and manages control flow.

```mermaid
flowchart TD
    A["PcodeVisitor"] --> B["visit(Address)"]
    B --> C["visit_{OPCODE}(PcodeOp, AbsEnv, AbsEnv)"]
    C --> D["getKSet(Varnode, AbsEnv, AbsEnv)"]
    C --> E["setKSet(Varnode, KSet, AbsEnv, AbsEnv)"]
    C --> F["processNext(Address, AbsEnv)"]
    C --> G["processConstraints(Address, AbsEnv, Context)"]
    
    subgraph "Operation Handlers"
        H["visit_LOAD"]
        I["visit_STORE"]
        J["visit_CALL"]
        K["visit_INT_ADD"]
        L["...Other Operations"]
    end
    
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
```

The visitor implements handlers for each P-code operation type, including:

| P-code Operation | Handler Method | Purpose |
|------------------|----------------|---------|
| COPY | visit_COPY | Copy values between registers/memory |
| LOAD | visit_LOAD | Load values from memory |
| STORE | visit_STORE | Store values to memory |
| CALL | visit_CALL | Function calls |
| INT_ADD | visit_INT_ADD | Integer addition |
| INT_EQUAL | visit_INT_EQUAL | Integer equality comparison |
| CBRANCH | visit_CBRANCH | Conditional branching |

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:500-1153]()

### 3.2 Context Management

A `Context` represents the analysis state for a specific function under a particular call path. It maintains:
- The function being analyzed
- A call string (sequence of call sites to reach this function)
- Abstract environments before and after each instruction
- A worklist of addresses to process

```mermaid
classDiagram
    class Context {
        -Function function
        -long[] callstring
        -Map~Address, AbsEnv~ inValues
        -Map~Address, AbsEnv~ outValues
        -Worklist worklist
        +getValueBefore(Address) AbsEnv
        +getValueAfter(Address) AbsEnv
        +setValueBefore(Address, AbsEnv) void
        +setValueAfter(Address, AbsEnv) void
        +insertToWorklist(Address) void
        +loop() void
    }
    
    class Worklist {
        -Stack~Address~ stack
        +push(Address) void
        +pop() Address
        +isEmpty() boolean
    }
    
    Context --> Worklist
```

Sources: [src/main/java/com/bai/env/Context.java:33-262]()

### 3.3 Worklist Algorithm

The abstract interpretation engine uses a worklist algorithm to iteratively analyze a program until a fixed point is reached:

1. Initialize the worklist with the function entry point
2. While the worklist is not empty:
   a. Remove an address from the worklist
   b. Get the abstract environment before this address
   c. Visit the P-code operations at this address, updating the environment
   d. If any successor's environment changes, add it to the worklist
3. When the worklist is empty, a fixed point has been reached

```mermaid
flowchart TD
    A["Initialize worklist with entry point"] --> B["Worklist empty?"]
    B -->|"No"| C["Pop address from worklist"]
    C --> D["Visit P-code ops at address"]
    D --> E["Update abstract environment"]
    E --> F["Any successor environment changed?"]
    F -->|"Yes"| G["Add successors to worklist"]
    G --> B
    F -->|"No"| B
    B -->|"Yes"| H["Fixed point reached"]
```

Sources: [src/main/java/com/bai/env/Context.java:300-308]()

## 4. Memory and Value Modeling

### 4.1 Memory Regions

BinAbsInspector models memory using different region types:
- **Global**: Global variables and constants
- **Heap**: Dynamically allocated memory
- **Local**: Function-local stack variables
- **Register**: CPU registers

Memory operations are handled by the `visit_LOAD` and `visit_STORE` methods which perform abstract reads and writes.

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:509-595]()

### 4.2 Value Operations

The `KSet` class implements abstract operations on value sets, including:
- Arithmetic operations (add, subtract, multiply, etc.)
- Logical operations (and, or, xor, etc.)
- Comparison operations (equal, less than, etc.)

These operations approximate the actual behavior of instructions on concrete values.

### 4.3 Constraint Solving

For conditional branches, BinAbsInspector can use Z3 constraint solving to determine feasible paths:

```mermaid
flowchart TD
    A["Encounter conditional branch"] --> B["Extract condition constraints"]
    B --> C["Is Z3 enabled?"]
    C -->|"Yes"| D["Create Z3 solver instance"]
    D --> E["Solve constraints for each path"]
    E --> F["Filter abstract state based on solution"]
    F --> G["Process feasible successors only"]
    C -->|"No"| H["Process all successors"]
    H --> G
```

The `processConstraints` method in `PcodeVisitor` implements this functionality, improving precision of the analysis especially for loop conditions.

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:169-247]()

## 5. Inter-procedural Analysis

BinAbsInspector performs context-sensitive interprocedural analysis using the call-string approach.

### 5.1 Call String Approach

The call-string approach keeps track of function calls by maintaining a sequence of call sites (the "call string"):

```mermaid
flowchart LR
    A["main() at 0x1000"] --> B["foo() at 0x2000"] --> C["bar() at 0x3000"]
    
    subgraph "Call String for bar()"
        D["0x2000, 0x1000"]
    end
```

The length of call strings is limited by the `callStringK` configuration parameter to prevent combinatorial explosion while maintaining context sensitivity.

Sources: [src/main/java/com/bai/util/Config.java:244-254](), [src/main/java/com/bai/env/Context.java:44-47]()

### 5.2 Function Models

For standard library functions and other external functions, BinAbsInspector uses function models instead of analyzing their implementation:

```mermaid
flowchart TD
    A["visit_CALL encounters external function"] --> B["Lookup in FunctionModelManager"]
    B -->|"Model found"| C["Apply function model"]
    B -->|"No model"| D["Use conservative approximation"]
    C --> E["Update abstract environment"]
    D --> E
```

These models capture the essential behavior of external functions without analyzing their implementation.

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:434-471]()

## 6. Configuration Parameters

BinAbsInspector's abstract interpretation can be tuned with several configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| K | 50 | The maximum number of abstract values in a KSet |
| callStringK | 3 | The maximum length of call strings |
| Z3Timeout | 1000 ms | Timeout for Z3 constraint solving |
| EnableZ3 | true | Whether to use Z3 constraint solving |
| PreserveCalleeSavedReg | false | Whether to preserve callee-saved registers |

```mermaid
flowchart LR
    A["Configuration"] --> B["K = 50"]
    A --> C["callStringK = 3"]
    A --> D["Z3Timeout = 1000ms"]
    A --> E["EnableZ3 = true"]
    A --> F["PreserveCalleeSavedReg = false"]
```

Sources: [src/main/java/com/bai/util/Config.java:117-148]()

## 7. Integration with Vulnerability Detection

The abstract interpretation results are used by various vulnerability checkers to detect security issues:

### 7.1 Memory Corruption Checks

The abstract interpretation engine performs memory corruption checks during LOAD and STORE operations:

```mermaid
flowchart TD
    A["visit_LOAD/STORE"] --> B["Get pointer KSet"]
    B --> C["Is KSet TOP?"]
    C -->|"Yes"| D["Can't analyze precisely"]
    C -->|"No"| E["For each AbsVal in KSet"]
    E --> F["Check null pointer"]
    E --> G["Check use after free"]
    E --> H["Check out of bounds"]
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:525-537](), [src/main/java/com/bai/solver/PcodeVisitor.java:568-583]()

### 7.2 Integer Overflow Checks

Integer overflow checks are performed during arithmetic operations:

```mermaid
flowchart TD
    A["visit_INT_ADD"] --> B["Perform abstract addition"]
    B --> C["Check for tainted operands"]
    C --> D["IntegerOverflowUnderflow.checkTaint()"]
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:1049]()

## 8. Limitations and Trade-offs

Abstract interpretation in BinAbsInspector involves several trade-offs:

1. **Precision vs. Performance**: The `K` parameter limits the number of abstract values tracked, trading precision for performance.
2. **Context Sensitivity**: The `callStringK` parameter determines the level of context sensitivity, affecting both precision and memory usage.
3. **Loop Analysis**: Analyzing loops may require multiple iterations to reach a fixed point, or widening operations to ensure termination.
4. **External Functions**: Reliance on function models for external functions may introduce inaccuracies if the models don't precisely capture behavior.

Sources: [src/main/java/com/bai/util/Config.java:224-238]()

## 9. Summary

BinAbsInspector's abstract interpretation engine:
- Models program state using abstract locations and values
- Interprets P-code operations to update abstract environments
- Uses a worklist-based fixed-point algorithm for analysis
- Employs context-sensitive interprocedural analysis
- Integrates constraint solving for path-sensitive analysis
- Performs vulnerability checks during the analysis process

This approach enables static detection of security vulnerabilities without executing the analyzed binaries, making it suitable for automated security auditing tools.

---

# Page: Taint Analysis

# Taint Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/bai/env/TaintMap.java](src/main/java/com/bai/env/TaintMap.java)
- [src/main/java/com/bai/env/funcs/externalfuncs/AtoiFunction.java](src/main/java/com/bai/env/funcs/externalfuncs/AtoiFunction.java)
- [src/main/java/com/bai/env/funcs/externalfuncs/GetenvFunction.java](src/main/java/com/bai/env/funcs/externalfuncs/GetenvFunction.java)
- [src/main/java/com/bai/env/funcs/externalfuncs/RandFunction.java](src/main/java/com/bai/env/funcs/externalfuncs/RandFunction.java)
- [src/main/java/com/bai/env/funcs/externalfuncs/ReadFunction.java](src/main/java/com/bai/env/funcs/externalfuncs/ReadFunction.java)

</details>



## Purpose and Scope

This document describes the taint analysis system in BinAbsInspector, explaining how it tracks potentially malicious inputs through program execution. Taint analysis is a critical component that enables many of the vulnerability detection capabilities of the tool. For details on how this fits into the overall abstract interpretation framework, see [Abstract Interpretation](#5.1) and for specific memory modeling techniques, see [Memory Modeling](#5.3).

## Overview of Taint Analysis

Taint analysis identifies and tracks data from untrusted external sources (called "taint sources") through a program's execution path. BinAbsInspector implements a flow-sensitive, context-sensitive taint tracking system that serves as the foundation for identifying various vulnerabilities like buffer overflows, format string vulnerabilities, and other injection attacks.

```mermaid
graph TD
    subgraph "Taint Analysis System"
        A["Taint Sources"] --> B["Taint Tracking"]
        B --> C["Taint Propagation"]
        C --> D["Vulnerability Detection"]
        
        subgraph "Taint Sources"
            A1["System Inputs (read, getenv)"]
            A2["Random Functions (rand)"]
        end
        
        subgraph "Taint Tracking"
            B1["TaintMap"]
            B2["Bitmap Representation"]
        end
        
        subgraph "Taint Propagation"
            C1["Abstract Environment (AbsEnv)"]
            C2["Value Sets (KSet)"]
        end
        
        subgraph "Vulnerability Detection"
            D1["Checkers"]
            D2["Context Examination"]
        end
    end
```

Sources: [src/main/java/com/bai/env/TaintMap.java](), [src/main/java/com/bai/env/funcs/externalfuncs/GetenvFunction.java](), [src/main/java/com/bai/env/funcs/externalfuncs/RandFunction.java](), [src/main/java/com/bai/env/funcs/externalfuncs/ReadFunction.java]()

## Taint Representation

BinAbsInspector uses a bitmap-based approach to efficiently represent and track taint information. This implementation allows for up to 64 distinct taint sources to be tracked simultaneously.

### TaintMap Class

The core of the taint tracking system is the `TaintMap` class, which maintains the relationship between taint IDs and their corresponding sources. Each bit in a 64-bit long value represents a specific taint source.

```mermaid
classDiagram
    class TaintMap {
        +static int taintId
        +static final int MAX_TAINT_CNT
        +static Map~Source,Integer~ taintSourceToIdMap
        +static reset()
        +static getTaintId(Address, Context, Function)
        +static getTaintSourceList(long)
        +static getTaints(Address, Context, Function)
        +static getTaints(int)
    }
    
    class Source {
        -Address callSite
        -Context context
        -Function function
        +getCallSite()
        +getContext()
        +getFunction()
    }
    
    TaintMap -- Source
```

Key components of the `TaintMap` class:

- `taintId`: A static counter for assigning unique IDs to taint sources
- `MAX_TAINT_CNT`: The maximum number of supported taint sources (64)
- `taintSourceToIdMap`: Maps taint sources to their assigned IDs
- `getTaints()`: Creates a taint bitmap for a specific source
- `getTaintSourceList()`: Returns the sources corresponding to a taint bitmap

Sources: [src/main/java/com/bai/env/TaintMap.java:15-118]()

### Taint Bitmap Implementation

Taint information is represented as a bitmap where each bit corresponds to a specific taint source. This allows for efficient combination of taints and tracking through the program.

```
Taint Bitmap Example:
0000...0001 (bit 0 set): Source #0 only
0000...0010 (bit 1 set): Source #1 only
0000...0011 (bits 0,1 set): Both Source #0 and #1
```

When values with different taint sources combine, their taint bits are merged, allowing the system to track multiple possible sources of taint.

Sources: [src/main/java/com/bai/env/TaintMap.java:97-106](), [src/main/java/com/bai/env/TaintMap.java:115-126]()

## Taint Sources

Taint sources are functions that introduce untrusted data into the program. BinAbsInspector identifies several common types of taint sources:

### Input Functions

Functions that read data from external sources, such as the file system, network, or environment:

- `read`: Reads data from a file descriptor
- `getenv`: Retrieves environment variables
- `rand`: Generates random numbers (considered tainted as they are unpredictable)

```mermaid
graph TD
    subgraph "Taint Source Implementation"
        A["ExternalFunctionBase"]
        B["GetenvFunction"] --> A
        C["RandFunction"] --> A
        D["InputFunctionBase"] --> A
        E["ReadFunction"] --> D
        
        B --> F["invoke()"]
        C --> G["invoke()"]
        E --> H["Default Implementation"]
        
        F --> I["TaintMap.getTaints()"]
        G --> I
        H --> I
    end
```

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/GetenvFunction.java:1-43](), [src/main/java/com/bai/env/funcs/externalfuncs/RandFunction.java:1-43](), [src/main/java/com/bai/env/funcs/externalfuncs/ReadFunction.java:1-27]()

### Taint Source Implementation Examples

#### GetenvFunction

The `getenv` function marks its return value as tainted:

```java
public void invoke(PcodeOp pcode, AbsEnv inOutEnv, AbsEnv tmpEnv, Context context, Function callFunc) {
    ALoc retALoc = getReturnALoc(callFunc, false);
    if (retALoc == null) {
        return;
    }
    Address callAddress = getAddress(pcode);
    long taints = TaintMap.getTaints(callAddress, context, callFunc);
    inOutEnv.set(retALoc, KSet.getTop(taints), true);
}
```

This implementation:
1. Gets the abstract location (ALoc) for the return value
2. Gets a unique taint bitmap for this function call instance
3. Sets the return value to a "top" value (representing any possible value) with the taint bitmap attached

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/GetenvFunction.java:34-42]()

#### ReadFunction

The `ReadFunction` class extends `InputFunctionBase` and specifies which parameter will receive tainted data:

```java
public ReadFunction() {
    super(staticSymbols);
    addDefaultParam("fd", IntegerDataType.dataType);
    addDefaultParam("buf", PointerDataType.dataType);
    addDefaultParam("count", IntegerDataType.dataType);
    setTaintedBufParamIndex(1);
    setReturnType(IntegerDataType.dataType);
    setReturnNewTaint(false);
}
```

This tells the system that the buffer parameter (index 1) will be filled with tainted data.

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/ReadFunction.java:18-26]()

## Taint Propagation

Taint propagation is the process by which taint information flows through the program as tainted values are copied, combined, or transformed. In BinAbsInspector, this happens within the abstract interpretation engine.

### Core Mechanisms

When operations are performed on tainted values, the taint is propagated to the result. This occurs during the processing of P-code operations in the `PcodeVisitor` class, which is part of the abstract interpretation engine.

```mermaid
flowchart TD
    A["Tainted Input"] --> B["AbsEnv/KSet Storage"]
    B --> C["P-code Processing"]
    C --> D["Value Operations"]
    D --> E["Taint Propagation Rules"]
    E --> F["Updated AbsEnv with Propagated Taints"]
    
    subgraph "Abstract Domain"
        B
        F
    end
    
    subgraph "PcodeVisitor"
        C
        D
        E
    end
```

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/AtoiFunction.java:32-51]()

### Taint Propagation Example

The `AtoiFunction` implementation shows how taint is propagated from an input string to the function's return value:

```java
public void invoke(PcodeOp pcode, AbsEnv inOutEnv, AbsEnv tmpEnv, Context context, Function callFunc) {
    ALoc retALoc = getReturnALoc(callFunc, false);
    if (retALoc == null) {
        return;
    }
    KSet ptrKSet = getParamKSet(callFunc, 0, inOutEnv);
    if (ptrKSet.isTop()) {
        inOutEnv.set(retALoc, ptrKSet, true);
        return;
    }
    long taints = 0;
    for (AbsVal ptr: ptrKSet) {
        ALoc tmp = ALoc.getALoc(ptr.getRegion(), ptr.getValue(), 1);
        Entry<ALoc, KSet> entry = inOutEnv.getOverlapEntry(tmp);
        if (entry != null && entry.getValue().isTop() && entry.getValue().isTaint()) {
            taints |= entry.getValue().getTaints();
        }
    }
    inOutEnv.set(retALoc, KSet.getTop(taints), true);
}
```

In this example:
1. The function checks if the input string pointer (parameter 0) is tainted
2. If tainted, it combines all taints using the bitwise OR operation (`taints |= entry.getValue().getTaints()`)
3. The return value is then marked with the combined taint

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/AtoiFunction.java:32-51]()

## Integration with Vulnerability Detection

The taint analysis system is a foundational component that enables BinAbsInspector's vulnerability detection capabilities. Vulnerability checkers use taint information to identify potential security issues.

```mermaid
graph TD
    A["Tainted Data"] --> B["Abstract Environment (AbsEnv)"]
    B --> C["Checkers"]
    
    C --> D["CWE119: Buffer Overflow"]
    C --> E["CWE134: Format String"]
    C --> F["CWE190: Integer Overflow"]
    C --> G["Other CWE Checks"]
    
    subgraph "Taint Analysis Results"
        A
        B
    end
    
    subgraph "Vulnerability Detection"
        C
        D
        E
        F
        G
    end
```

When a vulnerability checker identifies that tainted data reaches a sensitive operation without proper validation, it can report a potential vulnerability. For example:

- **Buffer Overflow**: Tainted data controlling buffer sizes or indices
- **Format String**: Tainted data used as a format string
- **Command Injection**: Tainted data reaching command execution functions

Sources: [src/main/java/com/bai/env/TaintMap.java:97-106]()

## Limitations and Considerations

### Maximum Taint Sources

The current implementation limits the number of distinct taint sources to 64, which corresponds to the bits in a long value:

```java
private static final int MAX_TAINT_CNT = 64;
```

If the number of taint sources exceeds this limit, a warning is logged, and the IDs will wrap around:

```java
if (taintId >= MAX_TAINT_CNT) {
    Logging.error("Taint id number reach " + MAX_TAINT_CNT
            + "this may lead to false positive.");
    taintId = taintId % MAX_TAINT_CNT;
}
```

This limitation means that in complex programs with many input sources, there is a possibility of false positives due to taint source ID reuse.

Sources: [src/main/java/com/bai/env/TaintMap.java:64](), [src/main/java/com/bai/env/TaintMap.java:76-79]()

## Summary

The taint analysis system in BinAbsInspector is a powerful mechanism for tracking data from untrusted sources through a program's execution. By marking and propagating taint information through abstract interpretation, it enables the detection of a wide range of security vulnerabilities that involve malicious or unexpected inputs.

---

# Page: Memory Modeling

# Memory Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/bai/checkers/MemoryCorruption.java](src/main/java/com/bai/checkers/MemoryCorruption.java)
- [src/main/java/com/bai/env/funcs/externalfuncs/MallocUsableSizeFunction.java](src/main/java/com/bai/env/funcs/externalfuncs/MallocUsableSizeFunction.java)

</details>



Memory modeling is a critical component of BinAbsInspector's binary vulnerability detection system. This page explains how the tool represents and analyzes memory to detect various memory-related vulnerabilities such as buffer overflows, use-after-free, double-free, and null pointer dereferences. For information about how taint analysis interacts with memory modeling, see [Taint Analysis](#5.2).

## Memory Region Representation

BinAbsInspector models different memory regions to perform accurate vulnerability detection in binary programs. The system uses abstract memory regions to represent different parts of program memory.

```mermaid
classDiagram
    class Region {
        +isGlobal() boolean
        +isHeap() boolean
        +isLocal() boolean
        +getSize() long
    }
    
    class Heap {
        -long size
        -boolean valid
        -Address allocAddress
        +isValid() boolean
        +setInvalid() void
        +getAllocAddress() Address
    }
    
    class Local {
        -Function function
        -long stackSize
    }
    
    class Global {
        -String name
    }
    
    Region <|-- Heap
    Region <|-- Local
    Region <|-- Global
```

**Memory Region Types:**

1. **Heap Regions**: Represent dynamically allocated memory chunks
   - Track allocation size and address
   - Track validity state (allocated or freed)
   - Enable detection of heap-based vulnerabilities

2. **Stack Regions**: Represent function stack frames
   - Associated with specific functions
   - Track stack size for boundary checking
   - Important for detecting stack-based buffer overflows

3. **Global Regions**: Represent global variables and static memory
   - Identified by name
   - Used for tracking global memory accesses

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/MallocUsableSizeFunction.java:9-54](), [src/main/java/com/bai/checkers/MemoryCorruption.java:206-230]()

## Memory Access Abstractions

BinAbsInspector uses several abstractions to model memory accesses and detect unsafe operations.

```mermaid
classDiagram
    class AbsVal {
        -Region region
        -long offset
        +getRegion() Region
        +getOffset() long
        +isZero() boolean
    }
    
    class KSet {
        -Set~AbsVal~ set
        -int bits
        +isNormal() boolean
        +isSingleton() boolean
        +iterator() Iterator
    }
    
    class ALoc {
        -long len
        +getLen() long
    }
    
    class AbsEnv {
        -Map~ALoc, KSet~ envMap
        +get(ALoc) KSet
        +set(ALoc, KSet, boolean) void
    }
    
    AbsEnv --> "many" ALoc
    ALoc --> "1" KSet
    KSet --> "many" AbsVal
    AbsVal --> "1" Region
```

**Key Components:**

1. **AbsVal (Abstract Value)**: 
   - Represents a pointer to a memory location
   - Contains a region reference and an offset within that region
   - Used to check boundary violations and validity

2. **KSet (Knowledge Set)**:
   - Contains a set of possible abstract values
   - Represents possible memory locations a pointer might reference
   - Could represent normal values, top (unknown) values, or bottom (unreachable) values

3. **ALoc (Abstract Location)**:
   - Models a storage location of a specific length
   - Used to track memory access operations

4. **AbsEnv (Abstract Environment)**:
   - Maps abstract locations to their possible values (KSets)
   - Represents the program state at a particular point

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:84-113](), [src/main/java/com/bai/env/funcs/externalfuncs/MallocUsableSizeFunction.java:33-56]()

## Heap Memory Management

BinAbsInspector models heap memory management operations to detect memory-related vulnerabilities.

```mermaid
stateDiagram-v2
    direction LR
    
    [*] --> "Unallocated"
    "Unallocated" --> "Allocated" : malloc/calloc/realloc
    "Allocated" --> "Freed" : free
    "Freed" --> "Allocated" : malloc/calloc/realloc
    "Freed" --> [*] : Double Free Error
    "Freed" --> "Use After Free Error" : read/write
    "Allocated" --> "Heap OOB Error" : access outside bounds
```

**Heap Memory States:**

1. **Allocation**: 
   - Creates new heap regions with specific sizes
   - Tracked through modeling of functions like `malloc`, `calloc`, and `realloc`
   - Each allocation is associated with its allocation site (address)

2. **Deallocation**:
   - Marks heap regions as invalid (freed)
   - Enables detection of use-after-free and double-free vulnerabilities
   - Implemented through modeling of `free` function

3. **Size Tracking**:
   - Tracks allocated size for each heap region
   - Enables detection of heap-based buffer overflows
   - Supports functions like `malloc_usable_size`

4. **Valid/Invalid State**:
   - A boolean flag indicating whether a heap chunk is currently valid
   - Set to invalid when the chunk is freed
   - Used to detect use-after-free and double-free vulnerabilities

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/MallocUsableSizeFunction.java:32-57](), [src/main/java/com/bai/checkers/MemoryCorruption.java:124-153](), [src/main/java/com/bai/checkers/MemoryCorruption.java:162-173]()

## Memory Vulnerability Detection Workflow

The memory modeling system enables BinAbsInspector to detect various memory-related vulnerabilities by checking memory operations against the abstract memory model.

```mermaid
flowchart TD
    subgraph "Memory Access Operation"
        A["LOAD/STORE PcodeOp"] --> B["External Function Call"]
        B --> C["Memory Access Analysis"]
    end
    
    subgraph "Memory Corruption Checks"
        C --> D["Check Null Pointer Dereference"]
        C --> E["Check Use After Free"]
        C --> F["Check Out of Bounds"]
        C --> G["Check Double Free"]
        
        F --> F1["Check Heap Out of Bounds"]
        F --> F2["Check Stack Out of Bounds"]
    end
    
    subgraph "Report Generation"
        D --> R1["CWE-476 Report"]
        E --> R2["CWE-416 Report"]
        F1 --> R3["CWE-125/CWE-787 Report"]
        F2 --> R4["CWE-787 Report"]
        G --> R5["CWE-415 Report"]
    end
```

**Detection Process:**

1. **Memory Access Analysis**:
   - Intercepts memory access operations (LOAD/STORE) and function calls
   - Extracts pointer values and access types (read/write)
   - Analyzes pointers to detect potential vulnerabilities

2. **Vulnerability Checks**:
   - **Null Pointer Dereference** (CWE-476): Checks if a pointer is null before dereferencing
   - **Use After Free** (CWE-416): Detects access to freed heap memory
   - **Double Free** (CWE-415): Detects attempts to free already freed memory
   - **Out-of-Bounds Access**: 
     - **Read** (CWE-125): Detects reads beyond allocated memory
     - **Write** (CWE-787): Detects writes beyond allocated memory
   - **Buffer Overflow** (CWE-119): General case for buffer overflows

3. **Report Generation**:
   - Creates CWE reports with details about detected vulnerabilities
   - Includes information like allocation site, access address, and context

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:84-252](), [src/main/java/com/bai/checkers/MemoryCorruption.java:263-318]()

## Specific Vulnerability Detection Algorithms

### Null Pointer Dereference Detection

Null pointer dereference detection checks if a pointer value is zero (null) before it's used for memory access or passed to a function that expects a valid pointer.

```mermaid
flowchart TD
    A["Get KSet for pointer"] --> B{"Is KSet normal and\nsingle value?"}
    B -->|"Yes"| C{"Is pointer in global\nregion with offset 0?"}
    B -->|"No"| E["Return (safe)"]
    C -->|"Yes"| D["Generate CWE-476 Report"]
    C -->|"No"| E
    D --> F["Return (unsafe)"]
```

The implementation checks if a pointer is null (specifically, in the global region with offset 0) before it's used in memory access operations or passed to functions that expect valid pointers.

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:84-113]()

### Use-After-Free and Double-Free Detection

These checks leverage the heap region's validity state to detect invalid memory accesses or double-free attempts.

```mermaid
flowchart TD
    A["Get pointer AbsVal"] --> B{"Is heap region?"}
    B -->|"Yes"| C{"Is chunk valid?"}
    B -->|"No"| G["Return (safe)"]
    
    C -->|"No"| D{"Is free operation?"}
    C -->|"Yes"| G
    
    D -->|"Yes"| E["Generate CWE-415 Report\n(Double Free)"]
    D -->|"No"| F["Generate CWE-416 Report\n(Use After Free)"]
    
    E --> H["Return (unsafe)"]
    F --> H
```

The implementation tracks the state of heap chunks and detects:
- Access to freed memory (Use-After-Free)
- Attempts to free already freed memory (Double-Free)

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:124-173]()

### Out-of-Bounds Detection

The system detects out-of-bounds memory access by comparing the offset within a region to the region's size.

```mermaid
flowchart TD
    A["Get pointer AbsVal"] --> B{"Region type?"}
    
    B -->|"Heap"| C{"Is chunk valid?"}
    B -->|"Stack"| F{"Check stack bounds"}
    B -->|"Global"| J["Return (safe)"]
    
    C -->|"Yes"| D{"offset < 0 or\noffset >= size?"}
    C -->|"No"| J
    
    D -->|"Yes"| E["Generate CWE-125/CWE-787\nReport (Heap OOB)"]
    D -->|"No"| J
    
    F -->|"Out of bounds"| G["Generate CWE-787\nReport (Stack OOB)"]
    F -->|"Within bounds"| J
    
    E --> H["Return (unsafe)"]
    G --> H
```

The implementation distinguishes between:
- Heap out-of-bounds (checks against heap chunk size)
- Stack out-of-bounds (checks against function stack size)
- Different CWE reports for read vs. write operations

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:175-251]()

## Integration with External Function Models

BinAbsInspector models external functions to properly track memory operations performed by library functions.

```mermaid
classDiagram
    class ExternalFunctionBase {
        +getParamKSet(Function, int, AbsEnv) KSet
        +getReturnALoc(Function, boolean) ALoc
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function) void
    }
    
    class MallocUsableSizeFunction {
        -Set~String~ staticSymbols
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function) void
    }
    
    class FreeFunction {
        -Set~String~ staticSymbols
        +getStaticSymbols() Set~String~
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function) void
    }
    
    class MemoryCorruption {
        +checkExternalCallParameters(PcodeOp, AbsEnv, AbsEnv, Context, Function) boolean
        +checkNullPointerDereference(KSet, Address, Context, Function, int, int) boolean
        +checkUseAfterFree(AbsVal, Address, Context, Function, int) boolean
        +checkDoubleFree(AbsVal, Address, Context) boolean
        +checkOutOfBound(AbsVal, Address, Context, Function, int) boolean
    }
    
    ExternalFunctionBase <|-- MallocUsableSizeFunction
    ExternalFunctionBase <|-- FreeFunction
    MemoryCorruption ..> FreeFunction : uses
    MemoryCorruption ..> ExternalFunctionBase : calls
```

**Key Integration Points:**

1. **Memory Function Models**:
   - Models for memory allocation/deallocation functions (`malloc`, `free`, etc.)
   - Models for memory size query functions (`malloc_usable_size`)
   - Models track heap region creation, invalidation, and size information

2. **Parameter Checking**:
   - Analyzes function parameters for potential vulnerabilities
   - Identifies functions that expect pointer parameters
   - Performs memory safety checks on those parameters

3. **Vulnerability Detection in Library Calls**:
   - Detects null pointer arguments to library functions
   - Detects use-after-free in function arguments
   - Detects out-of-bounds memory access in function arguments

Sources: [src/main/java/com/bai/env/funcs/externalfuncs/MallocUsableSizeFunction.java:18-58](), [src/main/java/com/bai/checkers/MemoryCorruption.java:263-318]()

## Summary

BinAbsInspector's memory modeling system is a fundamental component of its vulnerability detection capabilities. By abstracting memory regions, tracking heap allocation states, and analyzing memory accesses, the system can detect a wide range of memory-related vulnerabilities in binary code. The memory model integrates with the abstract interpretation engine and external function models to provide comprehensive analysis of program behavior and identify potential security issues.

Sources: [src/main/java/com/bai/checkers/MemoryCorruption.java:33-319](), [src/main/java/com/bai/env/funcs/externalfuncs/MallocUsableSizeFunction.java:1-58]()