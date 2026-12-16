<!-- source: DeepWiki mcp.deepwiki.com · repo KeenSecurityLab/BinAbsInspector · page 2 Architecture · fetched 2026-11-16 -->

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

