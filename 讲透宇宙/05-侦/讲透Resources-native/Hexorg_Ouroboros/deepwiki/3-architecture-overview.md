<!-- source: DeepWiki mcp.deepwiki.com · repo Hexorg/Ouroboros · page 3 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ir/mod.rs](src/ir/mod.rs)
- [src/main.rs](src/main.rs)
- [src/memory.rs](src/memory.rs)

</details>



This document provides a high-level view of the Ouroboros decompiler's system architecture, covering the main components, data flow pipeline, and how they interact. It focuses on the overall structure and relationships between major subsystems.

For detailed information about specific components, see [IR System](#4), [Memory Management System](#5), and [User Interface](#6). For implementation details and development guidance, see [Development Guide](#8).

## System Overview

Ouroboros follows a layered architecture with clear separation between data management, analysis, and presentation layers. The system centers around a central `Memory` repository that coordinates between different analysis stages.

### Core Architecture Components

```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer"]
        DecompilerApp["DecompilerApp<br/>Main GUI Controller"]
        TabSystem["Tab Management<br/>egui_dock::DockState"]
    end
    
    subgraph DataLayer["Central Data Repository"] 
        Memory["Memory Struct<br/>Central Coordinator"]
        LiteralMap["literal: NoditMap<br/>Machine Code Storage"]
        IRBlocks["ir: BlockStorage<br/>Basic Block Analysis"]
        Functions["functions: HashMap<br/>HighFunction Analysis"] 
        ASTMap["ast: HashMap<br/>AbstractSyntaxTree Results"]
        Symbols["symbols: SymbolTable<br/>Address→Name Resolution"]
    end
    
    subgraph AnalysisEngine["Analysis Pipeline"]
        LiftFunc["lift() Function<br/>Machine→IR Translation"]
        HighFunction["HighFunction::from_mem()<br/>Control Flow Analysis"]
        ASTBuild["build_ast()<br/>AST Generation"]
    end
    
    subgraph UILayer["Presentation Layer"]
        TabViewer["TabViewer<br/>View Orchestrator"]
        ASMView["TabKind::ASM<br/>Assembly Display"] 
        DecompView["TabKind::Decompiler<br/>High-level Code"]
        GraphView["TabKind::BlockGraph<br/>CFG Visualization"]
    end
    
    DecompilerApp --> TabSystem
    DecompilerApp --> Memory
    TabSystem --> TabViewer
    TabViewer --> ASMView
    TabViewer --> DecompView  
    TabViewer --> GraphView
    
    Memory --> LiteralMap
    Memory --> IRBlocks
    Memory --> Functions
    Memory --> ASTMap
    Memory --> Symbols
    
    LiftFunc --> IRBlocks
    HighFunction --> Functions
    ASTBuild --> ASTMap
    
    LiteralMap --> LiftFunc
    IRBlocks --> HighFunction
    Functions --> ASTBuild
    
    ASMView --> IRBlocks
    DecompView --> ASTMap
    GraphView --> Functions
```

Sources: [src/main.rs:24-30](), [src/memory.rs:41-51](), [src/ir/mod.rs:115]()

### Primary System Components

| Component | Type | Purpose | Key Methods |
|-----------|------|---------|-------------|
| `DecompilerApp` | Main Controller | GUI application coordination | `update()`, tab management |
| `Memory` | Data Repository | Central storage for all analysis results | Interval-based storage maps |
| `lift()` | Analysis Function | Convert x86 instructions to `BasicBlock`s | Instruction processing pipeline |
| `HighFunction` | Analysis Result | Control flow graph and function analysis | `from_mem()`, `build_ast()` |
| `TabViewer` | UI Controller | Coordinate multiple view types | Tab rendering and signals |

Sources: [src/main.rs:24-30](), [src/memory.rs:41-51](), [src/ir/mod.rs:115](), [src/ir/high_function.rs]()

## Data Flow Pipeline

The decompilation process follows a structured pipeline from binary input to high-level code representation:

### Binary Processing Pipeline

```mermaid
flowchart TD
    subgraph Input["Input Stage"]
        MachineCode["Machine Code Bytes<br/>test::EXAMPLE_CODE"]
        Decoder["iced_x86::Decoder<br/>Instruction Parsing"]
    end
    
    subgraph IRStage["IR Generation Stage"]  
        LiteralState["LiteralState<br/>Instruction Storage"]
        LiftFunction["lift() Function<br/>BasicBlock Generation"]
        BlockStorage["BlockStorage<br/>NoditMap Address Intervals"]
        BasicBlocks["BasicBlock Collection<br/>Symbolic Execution State"]
    end
    
    subgraph AnalysisStage["Analysis Stage"]
        ControlFlow["ControlFlowGraph<br/>petgraph::csr::Csr"]
        HighFunctionAnalysis["HighFunction::from_mem()<br/>Function-level Analysis"] 
        ProgramTree["ProgramTreeStructure<br/>SESE Region Analysis"]
        VariableScoping["Scope<br/>Variable Definition Tracking"]
    end
    
    subgraph OutputStage["Output Generation"]
        ASTGeneration["build_ast()<br/>AbstractSyntaxTree Creation"]
        DecompilerView["Decompiler Tab<br/>High-level Code Display"]
        AssemblyView["ASM Tab<br/>Block/Instructions View"]
        GraphVisualization["BlockGraph Tab<br/>CFG Visualization"]
    end
    
    MachineCode --> Decoder
    Decoder --> LiteralState
    LiteralState --> LiftFunction
    LiftFunction --> BlockStorage
    BlockStorage --> BasicBlocks
    
    BasicBlocks --> ControlFlow
    ControlFlow --> HighFunctionAnalysis
    HighFunctionAnalysis --> ProgramTree
    ProgramTree --> VariableScoping
    
    VariableScoping --> ASTGeneration
    ASTGeneration --> DecompilerView
    BasicBlocks --> AssemblyView
    ControlFlow --> GraphVisualization
```

Sources: [src/main.rs:39-46](), [src/ir/mod.rs:115-532](), [src/memory.rs:54-80]()

### Data Transformation Stages

1. **Machine Code Parsing**: `iced_x86::Decoder` converts raw bytes into `Instruction` objects
2. **IR Generation**: `lift()` function processes instructions to create `BasicBlock`s with symbolic state
3. **Control Flow Analysis**: `HighFunction::from_mem()` builds control flow graphs and dominance analysis  
4. **Structure Discovery**: Program tree structure identifies loops, conditionals, and function regions
5. **AST Generation**: `build_ast()` creates high-level abstract syntax tree representation
6. **UI Presentation**: Multiple tab views display different aspects of the analysis results

Sources: [src/main.rs:39-109](), [src/ir/mod.rs:1-11]()

## Component Interactions

### Memory-Centric Architecture

The `Memory` struct acts as the central coordination point between all system components:

```mermaid
graph TD
    subgraph CoreTypes["Core Data Types"]
        Address["Address<br/>Memory Location Wrapper"]
        Expression["Expression<br/>Symbolic Value Representation"]
        VariableSymbol["VariableSymbol<br/>Register/Ram/CallResult"]
        BasicBlock["BasicBlock<br/>Instruction Sequence + State"]
    end
    
    subgraph MemoryStructure["Memory Central Repository"]
        MemoryStruct["Memory Struct"]
        LiteralStorage["literal: NoditMap<br/>Address→LiteralState"]
        IRStorage["ir: BlockStorage<br/>Address→BasicBlock"] 
        FunctionStorage["functions: HashMap<br/>Address→HighFunction"]
        ASTStorage["ast: HashMap<br/>Address→AbstractSyntaxTree"]
        SymbolStorage["symbols: SymbolTable<br/>Address→Names"]
    end
    
    subgraph ProcessingComponents["Analysis Components"]
        LiftProcessor["lift() Function<br/>IR Generation"]
        HighFunctionProcessor["HighFunction Analysis<br/>CFG Construction"]
        ASTProcessor["AST Generation<br/>High-level Structure"]
        SymbolResolver["Symbol Resolution<br/>Name Mapping"]
    end
    
    Address --> BasicBlock
    Expression --> BasicBlock
    VariableSymbol --> Expression
    
    MemoryStruct --> LiteralStorage
    MemoryStruct --> IRStorage
    MemoryStruct --> FunctionStorage
    MemoryStruct --> ASTStorage
    MemoryStruct --> SymbolStorage
    
    LiteralStorage --> LiftProcessor
    LiftProcessor --> IRStorage
    IRStorage --> HighFunctionProcessor
    HighFunctionProcessor --> FunctionStorage
    FunctionStorage --> ASTProcessor
    ASTProcessor --> ASTStorage
    SymbolStorage --> SymbolResolver
    
    BasicBlock --> IRStorage
```

Sources: [src/memory.rs:41-51](), [src/ir/mod.rs:31-38](), [src/ir/address.rs](), [src/ir/expression.rs](), [src/ir/basic_block.rs]()

### Inter-Component Communication

| Source Component | Target Component | Interface | Data Flow |
|------------------|------------------|-----------|-----------|
| `DecompilerApp` | `Memory` | Direct reference | Read analysis results |
| `TabViewer` | `Memory` | Shared reference | Display data in tabs |
| `lift()` | `BlockStorage` | `NoditMap` insertion | Store `BasicBlock`s |
| `HighFunction` | `Memory` | Multiple maps | Store CFG and analysis |
| UI Tabs | `TabSignals` | Signal system | Position synchronization |

Sources: [src/main.rs:185-188](), [src/tab_viewer/mod.rs]()

## Key Architectural Patterns

### Interval-Based Storage
The system uses `NoditMap` for efficient interval-based storage of code regions, allowing overlapping queries and precise address mapping.

### Symbolic Execution State
Each `BasicBlock` maintains symbolic state of registers and memory locations using `Expression` trees, enabling precise data flow tracking.

### Multi-View Presentation  
The tab system provides synchronized views of the same underlying data through `TabSignals` communication.

### Incremental Analysis
Analysis results are stored in separate maps (`functions`, `ast`) allowing incremental processing and caching of expensive operations.

Sources: [src/ir/mod.rs:1-11](), [src/memory.rs:41-51](), [src/main.rs:24-30]()

---

