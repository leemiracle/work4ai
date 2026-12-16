<!-- source: DeepWiki mcp.deepwiki.com · repo 0xgalz/Virtuailor · page 3 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.py](Main.py)
- [README.md](README.md)

</details>



This document provides a high-level view of Virtuailor's system architecture, explaining how its components work together to reconstruct C++ virtual function tables through static analysis and dynamic instrumentation. This page focuses on the overall system design and component relationships.

For detailed implementation of the static analysis workflow, see [Static Analysis Phase](#4). For dynamic analysis specifics, see [Dynamic Analysis Phase](#5). For getting started with basic usage, see [Getting Started](#2).

## Two-Phase Architecture

Virtuailor implements a dual-phase approach to vtable reconstruction:

1. **Static Analysis Phase**: Scans binary code to identify potential virtual function calls and instruments them with conditional breakpoints
2. **Dynamic Analysis Phase**: Executes the instrumented program to capture actual vtable information and reconstruct C++ object structures

### Static Analysis Phase Components

```mermaid
graph TD
    Main["Main.py<br/>Orchestrator"] --> GUI["GUI.py<br/>Address Range Selection"]
    Main --> vtableAddress["vtableAddress.py<br/>Virtual Call Analysis"]
    vtableAddress --> AddBP["AddBP.py<br/>Breakpoint Management"]
    
    Main --> |"Scans instructions"| VirtualCalls["Virtual Call Detection<br/>call/BLR instructions"]
    VirtualCalls --> |"Register-based calls"| vtableAddress
    vtableAddress --> |"Generates conditions"| BreakpointConditions["Architecture-specific<br/>Breakpoint Conditions"]
    BreakpointConditions --> AddBP
```

**Static Analysis Workflow**
- `Main.py` orchestrates the entire process and scans for virtual function calls
- `GUI.py` provides user interface for selecting analysis address ranges  
- `vtableAddress.py` analyzes potential virtual calls and generates breakpoint conditions
- `AddBP.py` manages the creation of conditional breakpoints in IDA Pro

Sources: [Main.py:29-38](), [README.md:7-9]()

### Dynamic Analysis Phase Components

```mermaid
graph TD
    Debugger["IDA Debugger<br/>Program Execution"] --> |"Breakpoint hits"| ArchHandlers["Architecture-specific<br/>Condition Handlers"]
    
    ArchHandlers --> BPCond["BPCond.py<br/>Intel 32-bit Handler"]
    ArchHandlers --> BPCond64["BPCond64.py<br/>Intel 64-bit Handler"] 
    ArchHandlers --> BPCondArm["BPCondAarch64.py<br/>ARM64 Handler"]
    
    BPCond --> DatabaseEnhancement["IDA Database<br/>Enhancement"]
    BPCond64 --> DatabaseEnhancement
    BPCondArm --> DatabaseEnhancement
    
    DatabaseEnhancement --> VtableStructures["Vtable Structure<br/>Creation"]
    DatabaseEnhancement --> FunctionRename["Function/Vtable<br/>Renaming"]
    DatabaseEnhancement --> CrossReferences["Cross-reference<br/>Addition"]
```

**Dynamic Analysis Workflow**
- Architecture-specific handlers (`BPCond.py`, `BPCond64.py`, `BPCondAarch64.py`) process breakpoint hits
- Handlers extract runtime information about vtables and virtual function calls
- IDA Pro database is enhanced with reconstructed structures, renamed functions, and cross-references

Sources: [README.md:11-16]()

## Core Component Relationships

The following diagram shows how the main components interact across both phases:

```mermaid
sequenceDiagram
    participant User
    participant Main as "Main.py"
    participant GUI as "GUI.py"
    participant vtAddr as "vtableAddress.py"
    participant AddBP as "AddBP.py"
    participant IDADebugger as "IDA Debugger"
    participant BPCondHandler as "BPCond*.py"
    participant IDADatabase as "IDA Database"
    
    Note over User, IDADatabase: Static Analysis Phase
    User->>Main: "Execute script"
    Main->>GUI: "Show address range dialog"
    User->>GUI: "Select analysis range"
    GUI-->>Main: "Return start/end addresses"
    
    loop "Scan address range"
        Main->>Main: "Detect virtual calls (call/BLR)"
        Main->>vtAddr: "write_vtable2file(cur_addr)"
        vtAddr-->>Main: "Return condition & bp_address"
        Main->>AddBP: "add(bp_address, condition)"
        AddBP->>IDADebugger: "Set conditional breakpoint"
    end
    
    Note over User, IDADatabase: Dynamic Analysis Phase
    User->>IDADebugger: "Start program execution"
    
    loop "During execution"
        IDADebugger->>BPCondHandler: "Trigger breakpoint condition"
        BPCondHandler->>BPCondHandler: "Extract vtable/function info"
        BPCondHandler->>IDADatabase: "Create vtable structures"
        BPCondHandler->>IDADatabase: "Rename functions & vtables"
        BPCondHandler->>IDADatabase: "Add cross-references"
    end
```

Sources: [Main.py:29-38](), [README.md:18-41]()

## Architecture-Specific Implementation

Virtuailor supports multiple CPU architectures through specialized breakpoint condition handlers:

| Architecture | Handler File | Key Features |
|--------------|--------------|--------------|
| Intel 32-bit | `BPCond.py` | 32-bit register handling, x86 calling conventions |
| Intel 64-bit | `BPCond64.py` | 64-bit register handling, x64 calling conventions |
| ARM64 | `BPCondAarch64.py` | ARM64 register handling, firmware-specific vtable fixes |

### Architecture Detection and Condition Generation

```mermaid
flowchart TD
    vtableAddress["vtableAddress.py<br/>Core Analysis Engine"] --> ArchDetect["Architecture Detection<br/>CPU type identification"]
    
    ArchDetect --> |"Intel 32-bit"| Template32["Generate 32-bit<br/>Breakpoint Template"]
    ArchDetect --> |"Intel 64-bit"| Template64["Generate 64-bit<br/>Breakpoint Template"] 
    ArchDetect --> |"ARM64"| TemplateArm["Generate ARM64<br/>Breakpoint Template"]
    
    Template32 --> BPCond["BPCond.py<br/>Runtime Handler"]
    Template64 --> BPCond64["BPCond64.py<br/>Runtime Handler"]
    TemplateArm --> BPCondArm["BPCondAarch64.py<br/>Runtime Handler + Fixes"]
    
    BPCond --> IDAStructures["IDA Structures<br/>& Cross-references"]
    BPCond64 --> IDAStructures
    BPCondArm --> IDAStructures
```

The `vtableAddress.py` module serves as the central analysis engine that:
- Detects the target architecture
- Analyzes virtual call patterns specific to each architecture
- Generates appropriate breakpoint conditions for runtime handlers

Sources: [Main.py:11](), [README.md:4]()

## Data Flow and Transformation Pipeline

The following diagram illustrates how data flows through Virtuailor's transformation pipeline:

```mermaid
flowchart LR
    subgraph Input["Input Data"]
        Binary["Target Binary<br/>C++ Virtual Calls"]
        AddressRange["User-Selected<br/>Address Range"]
    end
    
    subgraph StaticAnalysis["Static Analysis"]
        InstructionScan["Instruction Scanning<br/>call/BLR detection"]
        VirtualCallHeuristic["Virtual Call Heuristic<br/>Register-based detection"]
        VtableResolution["Vtable Address<br/>Resolution Logic"]
    end
    
    subgraph BreakpointSystem["Breakpoint System"]
        ConditionGeneration["Architecture-specific<br/>Condition Generation"]
        BreakpointPlacement["Conditional Breakpoint<br/>Placement in IDA"]
    end
    
    subgraph RuntimeAnalysis["Runtime Analysis"]
        RegisterExtraction["Register/Memory<br/>Value Extraction"]
        AddressResolution["Address Resolution<br/>vtable + function mapping"]
        NameGeneration["Name Generation<br/>vtable_X, vfunc_Y pattern"]
    end
    
    subgraph DatabaseEnhancement["Database Enhancement"]
        StructureCreation["Vtable Structure<br/>Creation"]
        FunctionRenaming["Function & Vtable<br/>Renaming"]
        CrossReferenceAddition["Cross-reference<br/>Addition"]
        CommentGeneration["Member Comments<br/>Call origin tracking"]
    end
    
    Binary --> InstructionScan
    AddressRange --> InstructionScan
    InstructionScan --> VirtualCallHeuristic
    VirtualCallHeuristic --> VtableResolution
    VtableResolution --> ConditionGeneration
    ConditionGeneration --> BreakpointPlacement
    
    BreakpointPlacement -.->|"Runtime Trigger"| RegisterExtraction
    RegisterExtraction --> AddressResolution
    AddressResolution --> NameGeneration
    NameGeneration --> StructureCreation
    NameGeneration --> FunctionRenaming
    StructureCreation --> CrossReferenceAddition
    FunctionRenaming --> CommentGeneration
```

**Key Data Transformations:**
1. **Binary Instructions** → **Virtual Call Candidates** via heuristic matching
2. **Virtual Call Addresses** → **Breakpoint Conditions** via architecture-specific templates  
3. **Runtime Register Values** → **Vtable/Function Addresses** via memory analysis
4. **Memory Addresses** → **Named Structures** via systematic naming conventions
5. **Function Calls** → **Cross-references** via call origin tracking

Sources: [Main.py:33-37](), [README.md:47-77]()

## Integration with IDA Pro

Virtuailor integrates deeply with IDA Pro through multiple API interfaces:

### IDA Pro API Usage
- **idc**: Basic IDA operations (instruction analysis, address navigation)
- **idaapi**: Advanced IDA operations (breakpoint management, database modification)
- **idautils**: Utility functions for iteration and cross-reference handling

### Database Modifications
- Creates vtable structures with member function pointers
- Renames functions using `vtable_` and `vfunc_` naming conventions
- Adds cross-references from call sites to virtual functions
- Enhances assembly with structure offset information

Sources: [Main.py:2-4](), [README.md:49-77]()

---

