<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/decomp-toolkit · page 6 Binary Analysis · fetched 2026-11-16 -->

# Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/cfa.rs](src/analysis/cfa.rs)
- [src/analysis/pass.rs](src/analysis/pass.rs)
- [src/analysis/slices.rs](src/analysis/slices.rs)
- [src/analysis/tracker.rs](src/analysis/tracker.rs)

</details>



This document describes the Binary Analysis system within decomp-toolkit, which is responsible for analyzing GameCube/Wii executable files to discover and extract their structure. The Binary Analysis system powers many of the toolkit's key features, including function detection, relocation tracking, and data type inference. For information about specific applications of this analysis, see [Control Flow Analysis](#6.1) and [Relocation Tracking](#6.2).

## Overview

Binary Analysis in decomp-toolkit provides the core capabilities needed to understand the structure and behavior of compiled PowerPC code. It's responsible for:

- Discovering functions and their boundaries
- Tracking relocations for position-independent code
- Identifying data types and structures
- Detecting control flow constructs (branches, jumps, etc.)
- Finding special compiler-generated patterns

The analysis is primarily performed through static analysis and symbolic execution of PowerPC instructions, with specialized detection for GameCube/Wii code patterns.

**Architecture Overview Diagram**

```mermaid
flowchart TD
    ObjInfo["ObjInfo"] --> AnalyzerState["AnalyzerState"]
    
    AnalyzerState --> |"coordinates"| AnalysisComponents["Analysis Components"]
    
    subgraph AnalysisComponents
        Tracker["Tracker (Relocations)"]
        FunctionSlices["FunctionSlices (Control Flow)"]
        Passes["Analysis Passes"]
    end
    
    AnalyzerState --> |"tracks"| Functions["Functions Map"]
    AnalyzerState --> |"tracks"| JumpTables["Jump Tables Map"]
    AnalyzerState --> |"tracks"| KnownSymbols["Known Symbols"]
    
    Tracker --> |"finds"| Relocations["Relocations"]
    Tracker --> |"identifies"| DataTypes["Data Types"]
    
    FunctionSlices --> |"analyzes"| BlockStructure["Basic Blocks"]
    FunctionSlices --> |"detects"| PrologueEpilogue["Prologues/Epilogues"]
    FunctionSlices --> |"identifies"| TailCalls["Tail Calls"]
    
    Passes --> |"runs"| SpecialDetectors["Special Pattern Detectors"]
    
    AnalyzerState --> |"applies to"| ObjInfo
```

Sources: [src/analysis/cfa.rs:120-241](), [src/analysis/tracker.rs:67-111](), [src/analysis/slices.rs:21-35](), [src/analysis/pass.rs:14-16]()

## Core Components

The Binary Analysis system consists of several tightly integrated components:

### AnalyzerState

The `AnalyzerState` is the central coordinator for binary analysis. It maintains the global state of the analysis, including:

- Map of discovered functions and their properties
- Jump table locations and sizes
- Known symbols discovered during analysis
- Information about sections

The analyzer state provides methods to detect functions, process individual functions, and apply the results of the analysis back to the object file.

```
struct AnalyzerState {
    sda_bases: Option<(u32, u32)>,         // Small data area bases (r2, r13)
    functions: Map<SectionAddress, FunctionInfo>,  // Discovered functions
    jump_tables: Map<SectionAddress, u32>,  // Jump tables (address, size)
    known_symbols: Map<SectionAddress, Vec<ObjSymbol>>,  // Discovered symbols
    known_sections: Map<SectionIndex, String>,  // Section names
}
```

Sources: [src/analysis/cfa.rs:97-127]()

### SectionAddress

`SectionAddress` is a fundamental data structure that represents an address within a specific section. It allows the toolkit to reason about addresses when the absolute location in memory may not be known (especially for relocatable objects).

```
struct SectionAddress {
    section: SectionIndex,  // Index of the section
    address: u32,           // Offset within the section
}
```

Sources: [src/analysis/cfa.rs:25-95]()

### Function Analysis and Tracking

**Function Discovery Process Diagram**

```mermaid
flowchart TD
    Start["Start Analysis"] --> DetectKnown["Detect Known Functions"]
    DetectKnown --> ProcessEntry["Process Entry Point"]
    ProcessEntry --> ProcessFunction["Process Function"]
    
    ProcessFunction --> |"per function"| Analyze["Analyze Control Flow"]
    Analyze --> DetectPrologueEpilogue["Detect Prologue/Epilogue"]
    DetectPrologueEpilogue --> FindBranches["Find Branches & Function Calls"]
    FindBranches --> |"discover new"| NewFunctions["New Functions"]
    NewFunctions --> |"queue"| ProcessFunction
    
    FindBranches --> |"find"| JumpTables["Jump Tables"]
    FindBranches --> CheckTailCall["Check Tail Calls"]
    
    ProcessFunction --> Finalize["Finalize Functions"]
    Finalize --> ApplyResults["Apply Results to ObjInfo"]
    
    subgraph "Function Processing"
        Analyze
        DetectPrologueEpilogue
        FindBranches
        CheckTailCall
        JumpTables
    end
```

Sources: [src/analysis/cfa.rs:242-521](), [src/analysis/slices.rs:426-504]()

## Relocation Tracking

Relocation tracking is a critical part of the binary analysis system. It identifies how code references other code and data, which is essential for correctly splitting objects and generating relocatable code.

### Tracker

The `Tracker` class analyzes code to find all relocations (references to code or data) in the binary. It supports different PowerPC relocation types:

- Ha/Hi/Lo pairs (for 32-bit addressing)
- Small data area references (SDA21)
- Relative branches (Rel14, Rel24)
- Absolute references

```
struct Tracker {
    processed_functions: Set<SectionAddress>,
    sda2_base: Option<u32>,  // r2 register value
    sda_base: Option<u32>,   // r13 register value
    relocations: Map<SectionAddress, Relocation>,
    data_types: Map<SectionAddress, DataKind>,
    // ... other tracking state
}
```

**Relocation Detection Process Diagram**

```mermaid
flowchart TD
    Start["Start Tracking"] --> ProcessCode["Process Code Sections"]
    ProcessCode --> |"for each function"| ProcessFunction["Process Function"]
    
    ProcessFunction --> |"symbolic execution"| TrackInstructions["Track Instructions"]
    TrackInstructions --> |"check"| LoadStores["Load/Store Instructions"]
    TrackInstructions --> |"check"| Branches["Branch Instructions"]
    TrackInstructions --> |"check"| AddiOri["Addi/Ori Instructions"]
    
    LoadStores --> |"detect"| DataRelocations["Data Relocations"]
    Branches --> |"detect"| CodeRelocations["Code Relocations"]
    AddiOri --> |"detect"| AddressPairs["Hi/Lo Address Pairs"]
    
    ProcessCode --> ProcessData["Process Data Sections"]
    ProcessData --> |"find valid addresses"| DataAddresses["Data Address References"]
    
    DataRelocations --> CollectRelocations["Collect Relocations"]
    CodeRelocations --> CollectRelocations
    AddressPairs --> CollectRelocations
    DataAddresses --> CollectRelocations
    
    CollectRelocations --> ApplyRelocations["Apply Relocations to ObjInfo"]
```

Sources: [src/analysis/tracker.rs:85-503]()

### Data Type Inference

The Tracker also infers data types based on the instructions that access memory:

```
enum DataKind {
    Unknown = -1,
    Word,    // 32-bit integer
    Half,    // 16-bit integer
    Byte,    // 8-bit integer
    Float,   // Single-precision float
    Double,  // Double-precision float
}
```

The toolkit determines data types by analyzing load/store instructions. For example, when seeing `lfs` (load floating-point single), it infers the targeted data is a float.

Sources: [src/analysis/tracker.rs:55-65](), [src/analysis/tracker.rs:825-877]()

## Function Analysis

Function analysis is performed by the `FunctionSlices` class, which analyzes the structure of a function to identify:

- Basic blocks and their boundaries
- Branches between blocks
- Function calls (references to other functions)
- Prologue and epilogue sequences
- Tail calls and jump tables

### Basic Block Structure

```
struct FunctionSlices {
    blocks: Map<SectionAddress, Option<SectionAddress>>,  // Start -> End of block
    branches: Map<SectionAddress, Vec<SectionAddress>>,   // Branch source -> targets
    function_references: Set<SectionAddress>,             // Called functions
    jump_table_references: Map<SectionAddress, u32>,      // Jump tables
    prologue: Option<SectionAddress>,                     // Function prologue
    epilogue: Option<SectionAddress>,                     // Function epilogue
    // ... other state
}
```

**Function Structure Analysis Diagram**

```mermaid
flowchart TD
    Function["Function Entry Point"] --> |"analyze"| DetectBlocks["Detect Basic Blocks"]
    DetectBlocks --> DetectPrologue["Detect Prologue"]
    DetectBlocks --> DetectEpilogue["Detect Epilogue"]
    DetectBlocks --> TrackBranches["Track Branches"]
    
    TrackBranches --> |"follow"| BranchTargets["Branch Targets"]
    BranchTargets --> |"new blocks"| DetectBlocks
    
    TrackBranches --> |"detect"| JumpTables["Jump Tables"]
    JumpTables --> |"entries"| BranchTargets
    
    TrackBranches --> |"detect"| FunctionCalls["Function Calls"]
    TrackBranches --> |"analyze"| PossibleTailCalls["Possible Tail Calls"]
    
    PossibleTailCalls --> |"analyze"| TailCallCheck["Tail Call Checks"]
    TailCallCheck --> |"is tail call"| RecordFunctionRef["Record Function Reference"]
    TailCallCheck --> |"not tail call"| DetectBlocks
    
    DetectBlocks --> ConnectBlocks["Connect Block Graph"]
    ConnectBlocks --> FinalizeFunction["Finalize Function"]
```

Sources: [src/analysis/slices.rs:21-35](), [src/analysis/slices.rs:426-504]()

### Prologue and Epilogue Detection

The analysis identifies function prologues and epilogues by looking for specific instruction patterns:

**Prologue Pattern**:
- `stwu r1, -X(r1)` (store and update stack pointer)
- `mflr r0` (move from link register)

**Epilogue Pattern**:
- `mtlr r0` (move to link register)
- `addi r1, r1, X` (restore stack pointer)

This identification helps determine function boundaries and properly split code into functions.

Sources: [src/analysis/slices.rs:80-101](), [src/analysis/slices.rs:133-159](), [src/analysis/slices.rs:160-193]()

### Tail Call Analysis

Tail call detection is a sophisticated part of the function analysis. A tail call occurs when a function ends by jumping to another function rather than returning to its caller. The analysis uses several heuristics to determine if a branch is a tail call:

- If the branch target is before the function start
- If the target is in a different section
- If there's zeroed padding before the target address
- If a prologue pattern is found at the target

Sources: [src/analysis/slices.rs:597-713]()

## Analysis Passes

The Binary Analysis system includes several specialized analysis passes that detect specific patterns in the code:

### FindTRKInterruptVectorTable

Locates the TRK (Target Resident Kernel) interrupt vector table by searching for its characteristic header:
`"Metrowerks Target Resident Kernel for PowerPC"`.

Sources: [src/analysis/pass.rs:18-61]()

### FindSaveRestSleds

Identifies compiler-generated "sleds" for saving and restoring registers:
- `__save_fpr` / `__restore_fpr` (floating-point registers)
- `__save_gpr` / `__restore_gpr` (general-purpose registers)
- `_savevr` / `_restorevr` (vector registers)

Sources: [src/analysis/pass.rs:63-116]()

### FindRelCtorsDtors

Locates constructors and destructors sections (`.ctors` and `.dtors`) in relocatable objects. These sections contain function pointers that are called during program initialization and termination.

Sources: [src/analysis/pass.rs:118-262]()

### FindRelRodataData

Identifies read-only data (`.rodata`) and normal data (`.data`) sections in relocatable objects.

Sources: [src/analysis/pass.rs:264-303]()

## Integration with Other Systems

The Binary Analysis system is tightly integrated with other parts of the decomp-toolkit:

**Integration Diagram**

```mermaid
graph TD
    CLI["Command Line Interface"] --> |"commands"| ObjectProcessing["Object Processing"]
    ObjectProcessing --> |"uses"| BinaryAnalysis["Binary Analysis"]
    
    BinaryAnalysis --> |"outputs"| AnalysisResults["Analysis Results"]
    
    AnalysisResults --> |"informs"| ObjSplitting["Object Splitting"]
    AnalysisResults --> |"enables"| CodeGeneration["Code Generation"]
    AnalysisResults --> |"powers"| Diffing["Binary Diffing"]
    
    subgraph "Binary Analysis Components"
        AnalyzerState["AnalyzerState"]
        Tracker["Tracker"]
        FunctionSlices["FunctionSlices"]
        AnalysisPasses["Analysis Passes"]
    end
    
    BinaryAnalysis --> |"contains"| AnalyzerState
    BinaryAnalysis --> |"contains"| Tracker
    BinaryAnalysis --> |"contains"| FunctionSlices
    BinaryAnalysis --> |"contains"| AnalysisPasses
```

Sources: [src/analysis/cfa.rs:120-241](), [src/analysis/tracker.rs:67-111](), [src/analysis/slices.rs:21-35]()

## Summary

The Binary Analysis system is a critical component of the decomp-toolkit that enables the extraction and understanding of compiled GameCube/Wii code. Through its components:

- `AnalyzerState`: Coordinates the overall analysis
- `Tracker`: Identifies relocations and data types
- `FunctionSlices`: Analyzes function structure and control flow
- Analysis passes: Detect special patterns in the code

The system provides the foundation for many of the toolkit's key features, including object splitting, code generation, and binary diffing.

---

