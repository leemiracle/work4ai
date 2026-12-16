# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [src/main.rs](src/main.rs)

</details>



This document provides an introduction to the Ouroboros decompiler project, explaining its purpose, key features, and high-level system architecture. It serves as the entry point for understanding how the various components work together to transform binary executables into readable, structured code.

For detailed information about specific subsystems, see [Getting Started](#2) for build and usage instructions, [Architecture Overview](#3) for deeper architectural details, [IR System](#4) for the core analysis engine, and [User Interface](#6) for GUI components.

## What is Ouroboros

Ouroboros is a symbolic-execution decompiler written in Rust that recovers high-level program structure from binary executables. Unlike traditional decompilers that rely on single static assignment (SSA) IR models, Ouroboros emphasizes **constraint tracking**, **symbolic execution**, and **structural reconstruction** to produce cleaner, more readable decompiled output.

The decompiler transforms machine code through multiple analysis phases: lifting to intermediate representation (IR), control flow analysis, symbolic execution, and finally abstract syntax tree (AST) generation for high-level code presentation.

**Sources:** [README.md:1-59](), [src/main.rs:1-194]()

## Key Features

| Feature | Description |
|---------|-------------|
| **Symbolic Execution Core** | Tracks path constraints and symbolic values to recover call arguments, globals, and side effects |
| **Constraint-Tracking IR** | VEX-inspired intermediate representation with def-use chains and expression rewriting |
| **CFG + Structural Recovery** | Uses dominators, post-dominators, and SESE regions to form if/else, loops, and control structures |
| **Calling Convention Inference** | Heuristics and dataflow analysis to infer parameter and return value passing |
| **Multi-View Interface** | Simultaneous assembly, decompiled code, and control flow graph visualization |
| **Research-Friendly Architecture** | Modular design with explicit, testable analysis passes |

**Sources:** [README.md:13-35]()

## System Architecture

The following diagram shows the main application structure and how core components interact:

### Main Application Components

```mermaid
graph TB
    subgraph "DecompilerApp"
        APP["DecompilerApp<br/>(main.rs:24-30)"]
        MEMORY["Memory<br/>(memory.rs)"]
        SIGNALS["TabSignals<br/>(tab_viewer.rs)"]
        TREE["DockState&lt;TabKind&gt;<br/>(egui_dock)"]
        CURRENT_FUNC["current_function: Option&lt;Address&gt;"]
    end
    
    subgraph "Tab System"
        TABVIEWER["TabViewer<br/>(tab_viewer.rs)"]
        ASM_TAB["TabKind::ASM<br/>(BlockView)"]
        DECOMP_TAB["TabKind::Decompiler<br/>(Decompiler)"]
        GRAPH_TAB["TabKind::BlockGraph<br/>(BlockGraph)"]
    end
    
    subgraph "Core Data Structures"
        LITERAL_STATE["LiteralState<br/>(memory.rs)"]
        IR_BLOCKS["BlockStorage<br/>(ir.rs)"]
        HIGH_FUNCTION["HighFunction<br/>(ir.rs)"]
        AST["AbstractSyntaxTree<br/>(ir.rs)"]
        SYMBOL_TABLE["SymbolTable<br/>(symbol_resolver.rs)"]
    end
    
    APP --> MEMORY
    APP --> SIGNALS
    APP --> TREE
    APP --> CURRENT_FUNC
    TREE --> TABVIEWER
    TABVIEWER --> ASM_TAB
    TABVIEWER --> DECOMP_TAB  
    TABVIEWER --> GRAPH_TAB
    TABVIEWER --> SIGNALS
    
    MEMORY --> LITERAL_STATE
    MEMORY --> IR_BLOCKS
    MEMORY --> HIGH_FUNCTION
    MEMORY --> AST
    MEMORY --> SYMBOL_TABLE
    
    ASM_TAB --> MEMORY
    DECOMP_TAB --> MEMORY
    GRAPH_TAB --> MEMORY
```

**Sources:** [src/main.rs:24-30](), [src/main.rs:113-140](), [src/main.rs:147-194]()

## Data Processing Pipeline

The decompilation process follows a structured pipeline from binary input to high-level code output:

### Binary to AST Transformation

```mermaid
flowchart LR
    subgraph "Input Layer"
        MACHINE_CODE["test::EXAMPLE_CODE<br/>(machine code bytes)"]
        BITNESS["test::EXAMPLE_CODE_BITNESS<br/>(x86/x64 mode)"]
        RIP["test::EXAMPLE_CODE_RIP<br/>(entry point address)"]
    end
    
    subgraph "Literal Processing"
        LITERAL_STATE["LiteralState::from_machine_code()<br/>(memory.rs)"]
        INSTRUCTIONS["get_instructions()<br/>(iced-x86 disassembly)"]
    end
    
    subgraph "IR Generation" 
        LIFT_FUNC["lift() function<br/>(ir.rs)"]
        BLOCK_STORAGE["BlockStorage<br/>(NoditMap&lt;Address, BasicBlock&gt;)"]
    end
    
    subgraph "High-Level Analysis"
        HIGH_FUNC["HighFunction::from_mem()<br/>(ir.rs)"]
        BUILD_AST["build_ast() method<br/>(ir.rs)"]
        AST_FINAL["AbstractSyntaxTree<br/>(structured code)"]
    end
    
    subgraph "UI Presentation"
        ASM_VIEW["BlockView<br/>(assembly display)"]
        DECOMP_VIEW["Decompiler<br/>(high-level code)"]
        GRAPH_VIEW["BlockGraph<br/>(CFG visualization)"]
    end
    
    MACHINE_CODE --> LITERAL_STATE
    BITNESS --> LITERAL_STATE
    RIP --> LITERAL_STATE
    LITERAL_STATE --> INSTRUCTIONS
    INSTRUCTIONS --> LIFT_FUNC
    LIFT_FUNC --> BLOCK_STORAGE
    BLOCK_STORAGE --> HIGH_FUNC
    HIGH_FUNC --> BUILD_AST
    BUILD_AST --> AST_FINAL
    
    BLOCK_STORAGE --> ASM_VIEW
    AST_FINAL --> DECOMP_VIEW
    HIGH_FUNC --> GRAPH_VIEW
```

**Sources:** [src/main.rs:38-46](), [src/main.rs:84-109]()

## Core Component Overview

### Memory Management System

The `Memory` struct serves as the central data repository, managing different representations of the program at various analysis stages:

| Component | Type | Purpose |
|-----------|------|---------|
| `literal` | `NoditMap<Interval, LiteralState>` | Raw machine code storage with address intervals |
| `ir` | `BlockStorage` | Basic blocks containing lifted IR instructions |
| `functions` | `HashMap<Address, HighFunction>` | Function-level analysis results |
| `ast` | `HashMap<Address, AbstractSyntaxTree>` | High-level structured code representations |
| `symbols` | `SymbolTable` | Address-to-name mappings for variables and functions |

### User Interface Architecture

The GUI uses the `egui` framework with a dockable tab system managed by `egui_dock`. The `TabViewer` coordinates between different view types and handles inter-tab communication through `TabSignals`:

- **ASM Tab**: Displays disassembled instructions using `BlockView`
- **Decompiler Tab**: Shows high-level decompiled code with syntax highlighting
- **Block Graph Tab**: Renders control flow graphs using `egui_graphs`

**Sources:** [src/main.rs:118-127](), [Cargo.toml:7-18]()

## Technology Stack

### Core Dependencies

| Library | Version | Purpose |
|---------|---------|---------|
| `eframe`/`egui` | 0.32.1 | Cross-platform GUI framework and immediate mode UI |
| `iced-x86` | 1.21.0 | x86/x64 disassembler for machine code lifting |
| `petgraph` | 0.8.2 | Graph data structures for control flow analysis |
| `nodit` | 0.9.2 | Interval tree implementation for memory management |
| `egui_dock` | 0.17.0 | Dockable window system for tab management |
| `egui_graphs` | 0.28.0 | Graph visualization widgets for CFG display |

### Language and Build System

- **Rust 2021 Edition**: Provides memory safety and zero-cost abstractions
- **Cargo**: Package management and build system
- **Native compilation**: Produces fast, standalone executables

**Sources:** [Cargo.toml:1-19]()

## Project Structure

The codebase is organized into focused modules that handle specific aspects of the decompilation process:

- **`main.rs`**: Application entry point and GUI setup
- **`memory.rs`**: Central data repository and memory management
- **`ir.rs`**: Intermediate representation and analysis passes
- **`tab_viewer.rs`**: GUI tab system and view coordination  
- **`symbol_resolver.rs`**: Symbol table management and name resolution
- **`test.rs`**: Sample machine code for development and testing

This modular architecture enables independent development and testing of each analysis phase while maintaining clear data flow between components.

**Sources:** [src/main.rs:3-12]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



This document covers the basic setup, building, and initial usage of the Ouroboros decompiler. It provides step-by-step instructions for getting the application running and introduces the main user interface components.

For detailed information about the decompiler's architecture and internal systems, see [Architecture Overview](#3). For comprehensive documentation of the IR system that powers the decompiler, see [IR System](#4).

## Prerequisites

Before building and running Ouroboros, ensure you have the following installed:

### Build Environment

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Rust | Stable (latest) | Core language and toolchain |
| Cargo | Included with Rust | Build system and dependency management |

Install Rust via the official installer at https://rustup.rs/

### Optional Tools

For comparison and validation of decompilation results:
- `llvm-objdump` - For disassembly comparison
- `gdb` or other debuggers - For runtime analysis
- `objdump` - For binary inspection

## Building the Project

### Clone and Build

```mermaid
graph LR
    A["git clone"] --> B["cd Ouroboros"]
    B --> C["cargo build --release"]
    C --> D["target/release/bin_ast"]
    
    style D fill:#e8f5e8
```

**Basic Build Process**

1. Clone the repository:
   ```bash
   git clone https://github.com/Hexorg/Ouroboros.git
   cd Ouroboros
   ```

2. Build the release version:
   ```bash
   cargo build --release
   ```

3. The executable will be created at `target/release/bin_ast`

### Development Build

For development work with debug symbols:
```bash
cargo build
```
This creates `target/debug/bin_ast` with faster compilation but slower runtime.

**Sources:** [README.md:44-49](), [Cargo.toml:1-4]()

## Running the Application

### Starting Ouroboros

```bash
# Release build
./target/release/bin_ast

# Or development build  
./target/debug/bin_ast
```

The application will launch with the main GUI window powered by the `eframe` framework.

### Debug Configuration

For developers using VS Code, debug configurations are pre-configured:

```mermaid
graph TB
    A["VS Code Debug"] --> B["LLDB Debugger"]
    B --> C["Debug executable 'bin_ast'"]
    B --> D["Debug unit tests"]
    
    C --> E["cargo build --bin=bin_ast"]
    D --> F["cargo test --no-run --bin=bin_ast"]
```

**Sources:** [.vscode/launch.json:7-24](), [Cargo.toml:6-8]()

## Understanding the User Interface

### Main Application Architecture

```mermaid
graph TB
    subgraph "DecompilerApp"
        A["DecompilerApp"] --> B["egui_dock::DockState"]
        A --> C["TabSignals"]
    end
    
    subgraph "TabViewer System"
        D["TabViewer"] --> E["ASMTab"]
        D --> F["DecompilerTab"] 
        D --> G["BlockGraphTab"]
    end
    
    subgraph "Core Dependencies"
        H["eframe"] --> A
        I["egui"] --> D
        J["egui_graphs"] --> G
        K["egui_extras"] --> E
    end
    
    B --> D
    C --> E
    C --> F
    C --> G
```

**Core UI Components**

| Component | Purpose | Framework |
|-----------|---------|-----------|
| `DecompilerApp` | Main application window | `eframe` |
| `TabViewer` | Manages multiple analysis views | `egui_dock` |
| `ASMTab` | Assembly/disassembly view | `egui_extras` |
| `DecompilerTab` | High-level decompiled code | `egui` |
| `BlockGraphTab` | Control flow graph visualization | `egui_graphs` |

### Tab System Overview

The interface uses a dockable tab system where each tab provides a different view of the analyzed code:

```mermaid
graph LR
    A["Binary Input"] --> B["TabSignals"]
    B --> C["ASM View"]
    B --> D["Decompiler View"]
    B --> E["Graph View"]
    
    C --> F["InstructionsView"]
    C --> G["BlockView"] 
    D --> H["AbstractSyntaxTree"]
    E --> I["ControlFlowGraph"]
```

**Sources:** [Cargo.toml:9-11]()

## Basic Workflow

### Loading and Analyzing Code

1. **Start the Application**: Launch `bin_ast` to open the main window
2. **Load Binary**: Use the file menu to load an executable or binary file
3. **Automatic Analysis**: The decompiler will:
   - Parse the binary using `iced-x86` disassembler
   - Generate IR blocks in the `Memory` repository
   - Build control flow graphs using `petgraph`
   - Perform high-level analysis and AST generation

### Working with Views

**Assembly View (`ASMTab`)**
- Shows raw disassembled instructions
- Displays basic blocks and instruction sequences
- Provides low-level analysis view

**Decompiler View (`DecompilerTab`)**  
- Shows high-level reconstructed code
- Displays structured control flow (if/else, loops)
- Uses syntax highlighting via `CodeTheme`

**Graph View (`BlockGraphTab`)**
- Interactive control flow graph visualization
- Shows basic block relationships
- Powered by `egui_graphs` for graph rendering

### Inter-Tab Communication

The `TabSignals` system enables coordination between views:
- Position synchronization across tabs
- Shared navigation state
- Cross-reference highlighting

**Sources:** System architecture diagrams, [Cargo.toml:15-17]()

## Dependency Overview

### Core Dependencies

```mermaid
graph TB
    subgraph "GUI Framework"
        A["eframe"] --> B["egui"]
        C["egui_dock"] --> B
        D["egui_extras"] --> B
        E["egui_graphs"] --> B
    end
    
    subgraph "Analysis Engine"  
        F["iced-x86"] --> G["Disassembly"]
        H["petgraph"] --> I["Graph Analysis"]
        J["nodit"] --> K["Memory Management"]
    end
    
    subgraph "Utilities"
        L["rayon"] --> M["Parallel Processing"]
        N["enum-map"] --> O["Type-safe Enums"]
        P["enumset"] --> Q["Efficient Sets"]
    end
```

| Category | Dependencies | Purpose |
|----------|--------------|---------|
| GUI | `eframe`, `egui`, `egui_dock`, `egui_extras`, `egui_graphs` | User interface and visualization |
| Analysis | `iced-x86`, `petgraph`, `nodit` | Disassembly, graph algorithms, memory management |
| Performance | `rayon`, `enum-map`, `enumset` | Parallelization and efficient data structures |

**Sources:** [Cargo.toml:6-18]()

## Next Steps

After successfully building and running Ouroboros:

1. **Explore the Architecture**: Read [Architecture Overview](#3) for system design details
2. **Understand IR Processing**: Study [IR System](#4) for the core analysis engine
3. **Learn UI Components**: See [User Interface](#6) for detailed GUI documentation  
4. **Development Setup**: Check [Development Guide](#8) for contributing guidelines

The application is now ready for analyzing binary executables and exploring the decompilation process through its multi-view interface.

**Sources:** [README.md:38-49](), [Cargo.toml:1-18]()

---

# Page: Architecture Overview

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

# Page: IR System

# IR System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ir/address.rs](src/ir/address.rs)
- [src/ir/expression.rs](src/ir/expression.rs)
- [src/ir/mod.rs](src/ir/mod.rs)

</details>



The Intermediate Representation (IR) System serves as the core analysis engine of the Ouroboros decompiler, responsible for lifting machine code instructions into symbolic expressions and control flow structures. This system transforms raw x86 assembly into an analyzable intermediate form that enables higher-level decompilation processes.

The IR System handles the conversion from binary instructions to `BasicBlock` collections, tracks symbolic execution state through `Expression` trees, and manages memory locations via `Address` types. For information about how IR data is stored and managed across the application, see [Memory Management System](#5). For details about control flow analysis and program structure discovery, see [Control Flow Analysis](#4.2).

## Core Data Structures

The IR System is built around three fundamental data types that represent program state and operations:

```mermaid
graph TB
    subgraph "Core IR Types"
        ADDRESS["Address"]
        EXPR["Expression"]
        VARSYM["VariableSymbol"]
    end
    
    subgraph "Address Implementation"
        ADDR_VAL["Address(u64)"]
        ADDR_ITER["AddressIterator"]
        ADDR_OPS["Add/Sub Operations"]
    end
    
    subgraph "Expression Components"
        EXPR_VEC["Vec&lt;ExpressionOp&gt;"]
        EXPR_OP["ExpressionOp"]
        OP_IDX["OpIdx (usize)"]
    end
    
    subgraph "Variable Types"
        VAR_REG["VariableSymbol::Register"]
        VAR_CALL["VariableSymbol::CallResult"]
        VAR_RAM["VariableSymbol::Ram"]
    end
    
    ADDRESS --> ADDR_VAL
    ADDRESS --> ADDR_ITER
    ADDRESS --> ADDR_OPS
    
    EXPR --> EXPR_VEC
    EXPR --> EXPR_OP
    EXPR --> OP_IDX
    
    VARSYM --> VAR_REG
    VARSYM --> VAR_CALL
    VARSYM --> VAR_RAM
    
    EXPR_OP --> VARSYM
    VAR_CALL --> EXPR
    VAR_RAM --> EXPR
```

**Sources:** [src/ir/address.rs:1-113](), [src/ir/expression.rs:1-114](), [src/ir/expression.rs:965-986]()

### Address Type

The `Address` struct wraps a 64-bit unsigned integer representing memory locations throughout the program. It implements the `DiscreteFinite` trait from the `nodit` crate, enabling its use in interval maps for efficient range-based storage and lookup operations.

| Property | Implementation |
|----------|----------------|
| Core Type | `Address(u64)` |
| Display Format | Hexadecimal (e.g., `0x401000`) |
| Arithmetic | Add/Sub operations supported |
| Special Values | `Address::NULL` constant (0x0) |

**Sources:** [src/ir/address.rs:7-8](), [src/ir/address.rs:61-62](), [src/ir/address.rs:72-97]()

### Expression System

The `Expression` type represents symbolic computations using a postfix notation stored as `Vec<ExpressionOp>`. Each expression maintains operations in reverse execution order, with the entry point at the last element. The system implements intelligent algebraic simplification during construction.

```mermaid
graph LR
    subgraph "Expression Structure"
        EXPR_VEC["Vec&lt;ExpressionOp&gt;"]
        ENTRY["get_entry_point()"]
        OPS["ExpressionOp variants"]
    end
    
    subgraph "Operation Types"
        VAL["Value(i64)"]
        VAR["Variable(VariableSymbol)"]
        DEREF["Dereference(OpIdx)"]
        ASSIGN["Assign(OpIdx, OpIdx)"]
        ADD["Add(OpIdx, OpIdx)"]
        SUB["Sub(OpIdx, OpIdx)"]
        MUL["Multiply(OpIdx, OpIdx)"]
        CMP["Comparison Ops"]
        BITOPS["Bitwise Ops"]
    end
    
    EXPR_VEC --> ENTRY
    EXPR_VEC --> OPS
    
    OPS --> VAL
    OPS --> VAR
    OPS --> DEREF
    OPS --> ASSIGN
    OPS --> ADD
    OPS --> SUB
    OPS --> MUL
    OPS --> CMP
    OPS --> BITOPS
```

**Sources:** [src/ir/expression.rs:83-84](), [src/ir/expression.rs:965-986](), [src/ir/expression.rs:953-955]()

### VariableSymbol Types

The `VariableSymbol` enum represents different memory spaces and variable types within the decompiled program:

| Variant | Purpose | Example |
|---------|---------|---------|
| `Register(Register)` | CPU register state | `?EAX`, `?ESP` |
| `CallResult{call_from, call_to}` | Function return values | `call_0x401000_result` |
| `Ram(Expression)` | Memory locations | `[?ESP+4]`, `[0x408000]` |

**Sources:** [src/ir/expression.rs:12-20](), [src/ir/expression.rs:22-40]()

## Lifting Process

The `lift()` function in [src/ir/mod.rs:115-532]() performs the core transformation from `iced_x86::Instruction` arrays to `BlockStorage` collections. This process involves instruction-by-instruction analysis with symbolic state tracking.

```mermaid
flowchart TD
    INPUT["iced_x86::Instruction[]"]
    LIFT_START["lift() function"]
    CURRENT_BLOCK["current_block: BasicBlock"]
    INSTRUCTION_LOOP["Process each instruction"]
    
    subgraph "Instruction Processing"
        GET_IP["Extract instruction.ip()"]
        CHECK_EXISTING["Check if blocks.contains_point()"]
        MATCH_CODE["Match instruction.code()"]
        
        subgraph "Operation Handlers"
            MOV_HANDLER["MOV operations"]
            ARITH_HANDLER["ADD/SUB/MUL operations"] 
            STACK_HANDLER["PUSH/POP operations"]
            CONTROL_HANDLER["JMP/CALL/RET operations"]
        end
    end
    
    BLOCK_STORAGE["BlockStorage (NoditMap)"]
    
    INPUT --> LIFT_START
    LIFT_START --> CURRENT_BLOCK
    CURRENT_BLOCK --> INSTRUCTION_LOOP
    INSTRUCTION_LOOP --> GET_IP
    GET_IP --> CHECK_EXISTING
    CHECK_EXISTING --> MATCH_CODE
    
    MATCH_CODE --> MOV_HANDLER
    MATCH_CODE --> ARITH_HANDLER
    MATCH_CODE --> STACK_HANDLER
    MATCH_CODE --> CONTROL_HANDLER
    
    MOV_HANDLER --> BLOCK_STORAGE
    ARITH_HANDLER --> BLOCK_STORAGE
    STACK_HANDLER --> BLOCK_STORAGE
    CONTROL_HANDLER --> BLOCK_STORAGE
```

**Sources:** [src/ir/mod.rs:115-532](), [src/ir/mod.rs:42-102]()

### Instruction Translation

The `op_to_expression()` function handles operand conversion from `iced_x86` types to `Expression` objects:

| OpKind | Translation | Example |
|--------|-------------|---------|
| `Register` | Register state lookup | `EAX → current_block.get_register_state(EAX)` |
| `Memory` | Memory address calculation | `[EBP+8] → Expression with base+displacement` |
| `Immediate*` | Direct value conversion | `0x100 → Expression::from(256)` |

**Sources:** [src/ir/mod.rs:42-102]()

## Control Flow Handling

The IR System manages control flow through the `NextBlock` enumeration within `BasicBlock` structures:

```mermaid
graph TD
    subgraph "NextBlock Variants"
        UNCONDITIONAL["Unconditional(Address)"]
        CONDITIONAL["ConditionalJump{condition, true_branch, false_branch}"]
        CALL["Call{origin, destination, return_instruction}"]
        RETURN["Return"]
    end
    
    subgraph "Block Termination"
        JUMP_INSTR["Jump Instructions"]
        CALL_INSTR["Call Instructions"] 
        RET_INSTR["Return Instructions"]
        FALL_THROUGH["Fall-through"]
    end
    
    JUMP_INSTR --> UNCONDITIONAL
    JUMP_INSTR --> CONDITIONAL
    CALL_INSTR --> CALL
    RET_INSTR --> RETURN
    FALL_THROUGH --> UNCONDITIONAL
    
    CONDITIONAL --> EXPR_CONDITION["Expression-based condition"]
    CALL --> EXPR_DESTINATION["Expression-based call target"]
```

**Sources:** [src/ir/mod.rs:466-525](), [src/ir/mod.rs:441-465]()

## Symbolic State Management

Each `BasicBlock` maintains symbolic execution state through register and memory mappings. The system tracks how values flow through the program by maintaining `Expression` objects that represent the current state of each storage location.

### Register State Tracking

Register values are stored as `HashMap<Register, Expression>` within each `BasicBlock`. When instructions modify registers, the corresponding `Expression` is updated to reflect the new symbolic value.

### Memory State Management  

Memory locations use `Expression` objects as keys in a `HashMap<Expression, Expression>` mapping, where the key represents the memory address and the value represents the stored data. This approach enables symbolic memory analysis where addresses themselves may be computed values.

**Sources:** [src/ir/mod.rs:141-174](), [src/ir/mod.rs:196-227]()

## Integration Points

The IR System interfaces with several other components of the decompiler:

| Component | Interface | Purpose |
|-----------|-----------|----------|
| `iced_x86` | `Instruction` input | Raw instruction decoding |
| `BlockStorage` | `NoditMap<Address, BasicBlock>` | Efficient interval-based block storage |
| `ControlFlowGraph` | `BasicBlock` nodes | Graph construction for analysis |
| `SymbolTable` | `Address` resolution | Symbol name lookup |

The `BlockStorage` type alias defines the primary data structure used throughout the system: `NoditMap<Address, Interval<Address>, BasicBlock>`, providing efficient range-based access to basic blocks by address ranges.

**Sources:** [src/ir/mod.rs:40](), [src/ir/mod.rs:1-11]()

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ir/address.rs](src/ir/address.rs)
- [src/ir/basic_block.rs](src/ir/basic_block.rs)
- [src/ir/expression.rs](src/ir/expression.rs)

</details>



This document covers the fundamental data structures that form the foundation of Ouroboros's Intermediate Representation (IR) system. These structures represent machine code analysis results in a symbolic, architecture-independent format suitable for decompilation.

For information about how these structures are used in control flow analysis, see [Control Flow Analysis](#4.2). For details on higher-level analysis that builds upon these structures, see [High-Level Analysis](#4.3).

## Address System

The `Address` type provides a unified representation for memory locations throughout the decompiler. It wraps a 64-bit unsigned integer and implements traits required for interval-based data structures.

```mermaid
classDiagram
    class Address {
        +u64 address
        +NULL: Address
        +up() Option~Address~
        +down() Option~Address~
        +Add~Address~
        +Sub~Address~
    }
    
    class AddressIterator {
        +Address start
        +Address end
        +next() Option~Address~
    }
    
    Address --> AddressIterator : "creates"
```

**Key Features:**
- **Constant NULL**: `Address::NULL` represents uninitialized addresses
- **Arithmetic Operations**: Supports addition and subtraction for offset calculations  
- **Interval Support**: Implements `DiscreteFinite` trait for use with `nodit` interval trees
- **Display Formatting**: Shows addresses in hexadecimal format (e.g., `0x401000`)

Sources: [src/ir/address.rs:1-113]()

## Expression System

The expression system represents symbolic computations using a stack-based approach where operations reference earlier elements by index. This design enables efficient in-place optimizations during construction.

### Expression Structure

```mermaid
graph TD
    Expression["Expression(Vec&lt;ExpressionOp&gt;)"] --> ExpressionOp
    
    ExpressionOp --> Variable["Variable(VariableSymbol)"]
    ExpressionOp --> Value["Value(i64)"]
    ExpressionOp --> DestinationRegister["DestinationRegister(Register)"]
    ExpressionOp --> Add["Add(OpIdx, OpIdx)"]
    ExpressionOp --> Sub["Sub(OpIdx, OpIdx)"]
    ExpressionOp --> Multiply["Multiply(OpIdx, OpIdx)"]
    ExpressionOp --> Dereference["Dereference(OpIdx)"]
    ExpressionOp --> Assign["Assign(OpIdx, OpIdx)"]
    ExpressionOp --> Equals["Equals(OpIdx, OpIdx)"]
    ExpressionOp --> Less["Less(OpIdx, OpIdx)"]
```

**Core Operations:**
- **Stack-Based Design**: Operations stored as vector, entry point at last element
- **Index References**: Binary operations reference operands by vector index
- **Smart Optimization**: Automatically simplifies expressions like `ESP+4+4` → `ESP+8`
- **Variable Substitution**: `replace_variable_with()` enables symbolic execution

Sources: [src/ir/expression.rs:71-113](), [src/ir/expression.rs:965-986]()

### VariableSymbol Types

The `VariableSymbol` enum defines three distinct variable spaces used in symbolic execution:

| Symbol Type | Description | Example |
|-------------|-------------|---------|
| `Register(Register)` | CPU register state | `?EAX`, `?ESP` |
| `Ram(Expression)` | Memory location | `[ESP+4]`, `[0x401000]` |
| `CallResult{call_from, call_to}` | Function return value | `call_0x401000_result` |

```mermaid
graph LR
    VariableSymbol --> Register["Register(iced_x86::Register)"]
    VariableSymbol --> Ram["Ram(Expression)"]  
    VariableSymbol --> CallResult["CallResult{call_from: Address, call_to: Expression}"]
    
    Ram --> Expression2["Expression"]
    CallResult --> Address["Address"]
    CallResult --> Expression3["Expression"]
```

Sources: [src/ir/expression.rs:9-30]()

## BasicBlock Structure  

`BasicBlock` represents a sequence of instructions with single entry and exit points, maintaining symbolic state for registers and memory.

### BasicBlock Components

```mermaid
graph TB
    BasicBlock["BasicBlock"] --> address["address: Address"]
    BasicBlock --> end["end: Address"] 
    BasicBlock --> parent_function["parent_function: Address"]
    BasicBlock --> next["next: NextBlock"]
    BasicBlock --> registers["registers: HashMap&lt;Register, Expression&gt;"]
    BasicBlock --> memory["memory: HashMap&lt;Expression, Expression&gt;"]
    BasicBlock --> constraints["constraints: Vec&lt;Expression&gt;"]
    BasicBlock --> instruction_map["instruction_map: HashMap&lt;Address, Expression&gt;"]
```

**State Management:**
- **Register State**: Maps `Register` → `Expression` for symbolic register values
- **Memory State**: Maps memory addresses to symbolic values  
- **Constraints**: Conditions from conditional branches
- **Instruction Mapping**: Per-instruction IR effects

**Key Methods:**
- `get_register_state()` / `set_register_state()`: Access register values
- `get_memory_state()` / `set_memory_state()`: Access memory values
- `inherit_state_from()`: Propagate state between blocks
- `get_interval()`: Return address range as interval

Sources: [src/ir/basic_block.rs:35-94]()

### NextBlock Control Flow

The `NextBlock` enum specifies how execution continues after a basic block:

```mermaid
graph TB
    NextBlock --> ConditionalJump["ConditionalJump{condition, true_branch, false_branch}"]
    NextBlock --> Call["Call{origin, destination, return_instruction}"]
    NextBlock --> Return["Return"]
    NextBlock --> ReturnDifferentSite["ReturnDifferentSite(Expression)"]
    NextBlock --> Unconditional["Unconditional(Address)"]
```

| Variant | Purpose | Fields |
|---------|---------|---------|
| `ConditionalJump` | Branch based on condition | `condition: Expression`, `true_branch: Address`, `false_branch: Address` |
| `Call` | Function call | `origin: Address`, `destination: Expression`, `return_instruction: Address` |
| `Return` | Normal function return | None |
| `ReturnDifferentSite` | Return with computed address | `Expression` |
| `Unconditional` | Direct jump | `Address` |

Sources: [src/ir/basic_block.rs:11-32]()

## Data Structure Relationships

The core IR structures form a hierarchy where expressions can contain variables, blocks maintain expression-based state, and addresses provide the foundation for all memory references.

```mermaid
graph TB
    subgraph "Memory Location System"
        Address["Address"] 
    end
    
    subgraph "Symbolic Computation System"  
        Expression["Expression"]
        ExpressionOp["ExpressionOp"]
        VariableSymbol["VariableSymbol"]
        
        Expression --> ExpressionOp
        ExpressionOp --> VariableSymbol
        VariableSymbol --> Address
    end
    
    subgraph "Basic Block System"
        BasicBlock["BasicBlock"]
        NextBlock["NextBlock"]
        
        BasicBlock --> Address
        BasicBlock --> Expression
        BasicBlock --> NextBlock
        NextBlock --> Expression
        NextBlock --> Address
    end
```

**Integration Points:**
- `Address` values identify memory locations and block boundaries
- `Expression` trees represent symbolic computations and constraints
- `VariableSymbol` connects expressions to concrete memory/register locations  
- `BasicBlock` combines addresses with symbolic state and control flow
- `NextBlock` uses addresses and expressions for jump destinations

Sources: [src/ir/address.rs:1-113](), [src/ir/expression.rs:1-1008](), [src/ir/basic_block.rs:1-248]()

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ir/control_flow_graph.rs](src/ir/control_flow_graph.rs)
- [src/ir/program_tree_structure.rs](src/ir/program_tree_structure.rs)
- [src/ir/utils.rs](src/ir/utils.rs)

</details>



This document covers the control flow analysis system in Ouroboros, which constructs and analyzes control flow graphs (CFGs) from basic blocks to enable higher-level program structure discovery. The system performs dominance analysis, identifies single-entry single-exit (SESE) regions, and builds program tree structures for decompilation.

For information about the underlying basic block representation, see [Core Data Structures](#4.1). For details about how control flow analysis feeds into function analysis and AST generation, see [High-Level Analysis](#4.3).

## Core Data Structures

The control flow analysis system centers around the `ControlFlowGraph` struct, which encapsulates both the graph representation and computed analysis results.

### ControlFlowGraph Structure

```mermaid
classDiagram
    class ControlFlowGraph {
        +Address start
        +Vec~Address~ ends
        -HashMap~Address,DefaultIx~ graph_map
        -Graph forward_graph
        +HashMap~Address,u32~ distance_to_return
        +EnumSet~CFGProperties~ properties
        +Dominators~DefaultIx~ dom
        +Dominators~DefaultIx~ pdom
        +new(start: Address, blocks: BlockStorage) ControlFlowGraph
        +single_end() Address
        +get_node_idx(addr: Address) DefaultIx
    }
    
    class LinkKind {
        <<enumeration>>
        +Calls(Expression)
        +TrueBranch(Expression)
        +FalseBranch(Expression)
        +Unconditional
        +Return
    }
    
    class CFGProperties {
        <<enumeration>>
        +NeverReturns
        +MultipleReturns
    }
    
    class Graph {
        <<type alias>>
        petgraph::csr::Csr~Address,LinkKind~
    }
    
    ControlFlowGraph --> Graph : uses
    Graph --> LinkKind : edges
    ControlFlowGraph --> CFGProperties : properties
```

The `ControlFlowGraph` maintains both forward and backward graph representations for dominance analysis. The `graph_map` provides bidirectional mapping between `Address` values and petgraph node indices.

Sources: [src/ir/control_flow_graph.rs:48-62](), [src/ir/control_flow_graph.rs:25-32](), [src/ir/control_flow_graph.rs:17-22]()

### Link Types and Graph Properties

Edge types in the control flow graph are represented by the `LinkKind` enum, which captures different control flow semantics:

| LinkKind | Purpose | Expression Content |
|----------|---------|-------------------|
| `Calls(Expression)` | Function call edges | Call destination |
| `TrueBranch(Expression)` | Conditional branch (true) | Branch condition |
| `FalseBranch(Expression)` | Conditional branch (false) | Branch condition |
| `Unconditional` | Direct jumps | None |
| `Return` | Return edges | None |

The `CFGProperties` enum tracks special graph characteristics:
- `NeverReturns`: Function has no return paths
- `MultipleReturns`: Function has multiple return points, requiring artificial sink node

Sources: [src/ir/control_flow_graph.rs:25-44](), [src/ir/control_flow_graph.rs:17-22]()

## Control Flow Graph Construction

The CFG construction process transforms a collection of basic blocks into a structured graph representation with computed analysis results.

### Construction Algorithm

```mermaid
flowchart TD
    START["start: Address"] --> ITER["iter_function(blocks)"]
    ITER --> CREATE_NODES["Create graph nodes<br/>Update graph_map"]
    CREATE_NODES --> ANALYZE_BLOCK["Analyze block.next"]
    
    ANALYZE_BLOCK --> CALL_EDGE{NextBlock::Call}
    ANALYZE_BLOCK --> COND_EDGE{NextBlock::ConditionalJump}
    ANALYZE_BLOCK --> UNCOND_EDGE{NextBlock::Unconditional}
    ANALYZE_BLOCK --> RET_EDGE{NextBlock::Return}
    
    CALL_EDGE --> ADD_CALL["Add LinkKind::Calls edge"]
    COND_EDGE --> ADD_BRANCHES["Add TrueBranch/FalseBranch edges"]
    UNCOND_EDGE --> ADD_UNCOND["Add LinkKind::Unconditional edge"]
    RET_EDGE --> MARK_END["Mark as end block"]
    
    ADD_CALL --> MORE_BLOCKS{More blocks?}
    ADD_BRANCHES --> MORE_BLOCKS
    ADD_UNCOND --> MORE_BLOCKS
    MARK_END --> MORE_BLOCKS
    
    MORE_BLOCKS -->|Yes| ITER
    MORE_BLOCKS -->|No| HANDLE_RETURNS["Handle multiple returns"]
    
    HANDLE_RETURNS --> MULTI_RET{Multiple returns?}
    MULTI_RET -->|Yes| ARTIFICIAL_SINK["Create artificial sink at Address::NULL"]
    MULTI_RET -->|No| COMPUTE_DISTANCE["Compute distance_to_return"]
    ARTIFICIAL_SINK --> COMPUTE_DISTANCE
    
    COMPUTE_DISTANCE --> BUILD_DOM["Build dominators & post-dominators"]
    BUILD_DOM --> CFG_COMPLETE["ControlFlowGraph complete"]
```

The construction process iterates through all reachable blocks from the start address, creating nodes and edges based on the `NextBlock` variants. Special handling is required for functions with multiple return points, where an artificial sink node is created.

Sources: [src/ir/control_flow_graph.rs:187-262]()

### Distance Calculation

The system computes shortest paths to return points using Dijkstra's algorithm on the backward graph. Edge weights differentiate between control structures:

- Calls, Returns, Unconditional jumps: weight 0
- Conditional branches: weight 1

This weighting scheme prioritizes paths through straight-line code over branching constructs.

Sources: [src/ir/control_flow_graph.rs:238-246]()

## Dominance Analysis

Dominance analysis identifies control dependencies within the CFG using forward dominators and post-dominators (backward dominators).

### Dominator Concepts

```mermaid
graph TD
    subgraph "Forward Dominators"
        A["Node A dominates Node B<br/>if all paths from START to B<br/>pass through A"]
    end
    
    subgraph "Post-Dominators"  
        B["Node A post-dominates Node B<br/>if all paths from B to END<br/>pass through A"]
    end
    
    subgraph "Applications"
        C["SESE Region Identification"]
        D["Structured Programming Analysis"]
        E["Loop Detection"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
```

The system uses petgraph's `simple_fast` dominator algorithm to compute both forward and backward domination trees.

Sources: [src/ir/control_flow_graph.rs:249-250]()

### Dominator Tree Utilities

The control flow analysis provides several utility functions for working with dominator trees:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `is_ancestor` | Check domination relationship | start, find, dominators |
| `preorder` | Compute preorder traversal | dominators, root |
| `find_path` | Find domination path | target, root, dominators |
| `least_common_ancestor` | Find LCA in dominator tree | u, v, root, dominators |

These utilities enable efficient queries about control flow relationships and support higher-level analysis algorithms.

Sources: [src/ir/control_flow_graph.rs:95-168]()

## SESE Region Identification

Single-Entry Single-Exit (SESE) regions represent structured program segments that can be analyzed as atomic units.

### SESE Algorithm

```mermaid
flowchart LR
    START["Traverse CFG nodes"] --> CHECK_NEIGHBORS["For each neighbor pair"]
    CHECK_NEIGHBORS --> DOM_CHECK{"current dominates<br/>neighbor?"}
    DOM_CHECK -->|No| COMPUTE_LCA["Compute LCA in<br/>dom and pdom trees"]
    DOM_CHECK -->|Yes| SKIP["Skip trivial region"]
    
    COMPUTE_LCA --> CREATE_SESE["Create SESE(dom_lca, pdom_lca)"]
    CREATE_SESE --> MULTI_BRANCH{"Multiple<br/>neighbors?"}
    MULTI_BRANCH -->|Yes| CHECK_REACHABLE["All neighbors<br/>reachable?"]
    CHECK_REACHABLE -->|Yes| ADD_BRANCH_SESE["Add branching SESE"]
    
    SKIP --> NEXT_NODE["Next node"]
    ADD_BRANCH_SESE --> NEXT_NODE
    MULTI_BRANCH -->|No| NEXT_NODE
    CHECK_REACHABLE -->|No| NEXT_NODE
    
    NEXT_NODE --> MORE_NODES{More nodes?}
    MORE_NODES -->|Yes| CHECK_NEIGHBORS
    MORE_NODES -->|No| SORT_SESES["Sort by encompassing order"]
```

The algorithm identifies SESE regions by finding least common ancestors in both dominator and post-dominator trees for nodes that don't have trivial domination relationships.

Sources: [src/ir/program_tree_structure.rs:89-142]()

### SESE Region Properties

Each SESE region is represented by `SingleEntrySingleExit<Address>` containing entry and exit addresses. The regions are sorted by encompassing order using preorder traversal of dominator trees, ensuring larger regions appear before smaller nested regions.

Sources: [src/ir/program_tree_structure.rs:14-15](), [src/ir/program_tree_structure.rs:124-141]()

## Program Tree Structure

The `ProgramTreeStructure` organizes SESE regions into a hierarchical tree representing the program's structural organization.

### Tree Construction

```mermaid
graph TD
    subgraph "Input"
        SESE_LIST["Sorted SESE regions<br/>(encompassing-first)"]
    end
    
    subgraph "Stack-Based Algorithm"
        STACK["Region Stack"]
        CURRENT["Current SESE"]
        
        STACK --> DOM_CHECK{"Top dominates<br/>current?"}
        DOM_CHECK -->|Yes, Yes| CHILD["Current is child of top"]
        DOM_CHECK -->|No, No| POP["Pop unrelated regions"]
        DOM_CHECK -->|Mixed| IRREDUCIBLE["Handle irreducible case"]
        
        CHILD --> PUSH["Push current to stack"]
        POP --> DOM_CHECK
        IRREDUCIBLE --> ERROR["Error: Cross-over segment"]
    end
    
    subgraph "Output"
        TREE["Hierarchical tree<br/>HashMap<SESE, Vec<SESE>>"]
        LOOKUP["Address lookup table<br/>NoditMap<Address, SESE>"]
    end
    
    SESE_LIST --> STACK
    PUSH --> TREE
    TREE --> LOOKUP
```

The construction algorithm uses a stack to track the current nesting context, building parent-child relationships between SESE regions based on domination properties.

Sources: [src/ir/program_tree_structure.rs:150-190]()

### Address Range Computation

The system computes address ranges for each SESE region by analyzing the path structure within basic blocks:

```mermaid
flowchart TD
    START_SESE["SESE(entry, exit)"] --> PROCESS_PATH["Process linear path<br/>from entry"]
    PROCESS_PATH --> BRANCH_POINT{"Conditional<br/>branch?"}
    
    BRANCH_POINT -->|Yes| FIND_CHILD["Find child SESE<br/>at branch point"]
    BRANCH_POINT -->|No| CONTINUE_PATH["Continue linear path"]
    
    FIND_CHILD --> RECURSE_TRUE["Recurse on true branch"]
    FIND_CHILD --> RECURSE_FALSE["Recurse on false branch"]
    
    RECURSE_TRUE --> MERGE_POINT["Process merge point"]
    RECURSE_FALSE --> MERGE_POINT
    MERGE_POINT --> CONTINUE_PATH
    
    CONTINUE_PATH --> EXIT_CHECK{"Reached exit?"}
    EXIT_CHECK -->|No| BRANCH_POINT
    EXIT_CHECK -->|Yes| COMPLETE["SESE range complete"]
```

This recursive process builds a lookup table mapping addresses to their containing SESE regions, enabling efficient queries during decompilation.

Sources: [src/ir/program_tree_structure.rs:54-87]()

## Block Traversal Utilities

The control flow system provides specialized iterators for traversing basic block collections in different patterns.

### Iterator Types

| Iterator | Purpose | Traversal Pattern |
|----------|---------|-------------------|
| `BlockFunctionIterator` | Visit all reachable blocks | Depth-first with visited set |
| `BlockPathIterator` | Follow single linear path | Until branch or termination |
| `BlockNeighborsIterator` | Immediate successors | Based on NextBlock type |

These iterators abstract the complexity of different traversal patterns while maintaining efficiency through careful state management.

Sources: [src/ir/utils.rs:9-126]()

### Usage in CFG Construction

The `BlockFunctionIterator` is particularly important for CFG construction, as it ensures all reachable blocks within a function are included in the graph:

```mermaid
sequenceDiagram
    participant CFG as ControlFlowGraph::new
    participant Iter as BlockFunctionIterator
    participant Blocks as BlockStorage
    
    CFG->>Blocks: get_at_point(start)
    CFG->>Iter: iter_function(blocks)
    
    loop For each block
        Iter->>Blocks: iter_neighbors
        Iter->>CFG: Add node and edges
        CFG->>CFG: Update graph_map
    end
    
    CFG->>CFG: Build dominators
    CFG->>CFG: Compute distances
```

The iterator maintains a visited set to handle cycles and ensures complete function coverage.

Sources: [src/ir/utils.rs:15-39](), [src/ir/control_flow_graph.rs:193-217]()

---

# Page: High-Level Analysis

# High-Level Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ir/abstract_syntax_tree.rs](src/ir/abstract_syntax_tree.rs)
- [src/ir/high_function.rs](src/ir/high_function.rs)
- [src/ir/scope.rs](src/ir/scope.rs)

</details>



The High-Level Analysis component transforms control flow graphs and basic blocks into structured, decompiled code representations. This phase performs function-level analysis, variable scoping, and abstract syntax tree generation to produce human-readable code from the intermediate representation.

For information about the lower-level IR data structures and control flow analysis, see [Core Data Structures](#4.1) and [Control Flow Analysis](#4.2). For the memory management system that stores the results of high-level analysis, see [Memory Management System](#5).

## Function-Level Analysis

The `HighFunction` struct serves as the primary container for function-level analysis results, accumulating information about a complete function's behavior and structure.

### HighFunction Structure

```mermaid
graph TB
    subgraph "HighFunction Components"
        HF["HighFunction"]
        HF --> CC["calling_convention: CallingConvention"]
        HF --> CB["composed_blocks: BlockStorage"]
        HF --> UCR["used_call_results: HashSet<VariableSymbol>"]
        HF --> MR["memory_read: HashSet<Expression>"]
        HF --> MW["memory_written: HashSet<Expression>"]
        HF --> FC["function_calls: HashSet<Expression>"]
        HF --> CFG["cfg: ControlFlowGraph"]
        HF --> PTS["pts: ProgramTreeStructure"]
    end

    subgraph "Analysis Products"
        SCOPE["Scope"]
        AST["AbstractSyntaxTree"]
    end

    HF --> SCOPE
    HF --> AST
    PTS --> SCOPE
    CFG --> AST
    CB --> AST
```

The `HighFunction` maintains comprehensive information about function behavior:

| Component | Purpose | Data Type |
|-----------|---------|-----------|
| `calling_convention` | Function calling convention (Cdecl) | `CallingConvention` |
| `composed_blocks` | All basic blocks with inherited state | `BlockStorage` |
| `used_call_results` | Function call return values referenced | `HashSet<VariableSymbol>` |
| `memory_read` | All memory addresses read from | `HashSet<Expression>` |
| `memory_written` | All memory addresses written to | `HashSet<Expression>` |
| `function_calls` | All function calls made | `HashSet<Expression>` |
| `cfg` | Control flow graph structure | `ControlFlowGraph` |
| `pts` | Hierarchical program structure | `ProgramTreeStructure` |

Sources: [src/ir/high_function.rs:17-26]()

### State Composition Process

The function analysis process composes state across all reachable blocks, handling different execution paths and merging divergent states.

```mermaid
flowchart TD
    START["Function Entry Block"]
    
    subgraph "State Composition"
        VISIT["Visit Block"]
        INHERIT["Inherit State from Predecessors"]
        ANALYZE["Analyze Block Operations"]
        COMPOSE["Compose Final Block State"]
    end
    
    subgraph "State Merging"
        DIVERGE{"States Diverge?"}
        MERGE["Create MultiEquals Expression"]
        STORE["Store in composed_blocks"]
    end
    
    subgraph "Neighbor Processing"
        NEIGHBORS["Process All Neighbors"]
        CALL{"Call Block?"}
        CALLSTATE["Apply Call Result to EAX"]
        NORMALSTATE["Normal State Inheritance"]
    end
    
    START --> VISIT
    VISIT --> INHERIT
    INHERIT --> ANALYZE
    ANALYZE --> COMPOSE
    COMPOSE --> DIVERGE
    DIVERGE -->|Yes| MERGE
    DIVERGE -->|No| STORE
    MERGE --> STORE
    STORE --> NEIGHBORS
    NEIGHBORS --> CALL
    CALL -->|Yes| CALLSTATE
    CALL -->|No| NORMALSTATE
    CALLSTATE --> VISIT
    NORMALSTATE --> VISIT
```

Sources: [src/ir/high_function.rs:88-147]()

## Variable Scoping System

The `Scope` struct manages variable definitions across hierarchical program regions based on Single-Entry Single-Exit (SESE) structures.

### Scope Architecture

```mermaid
graph TB
    subgraph "Scope Structure"
        SCOPE["Scope"]
        SCOPE --> SCOPEMAP["map: HashMap<SESE, SymbolMap>"]
        SCOPE --> PARENTS["parents: HashMap<SESE, Vec<SESE>>"]
    end
    
    subgraph "Variable Definitions"
        SYMBOLMAP["SymbolMap"]
        SYMBOLMAP --> VARDEF["VariableDefinition"]
        VARDEF --> VARTYPE["VariableType"]
        VARDEF --> NAME["name: String"]
        VARDEF --> VARSYM["variable: VariableSymbol"]
    end
    
    subgraph "Symbol Resolution"
        LOOKUP["get_symbol()"]
        LOOKUP --> CURRENT["Check Current SESE"]
        CURRENT --> CHECKPARENT["Check Parent SESE"]
        CHECKPARENT --> FOUND["Return Definition"]
    end
    
    SCOPEMAP --> SYMBOLMAP
    SCOPE --> LOOKUP
```

The scoping system provides hierarchical variable resolution where variables defined in outer SESE regions are accessible from inner regions.

Sources: [src/ir/scope.rs:33-37](), [src/ir/scope.rs:68-83]()

### Variable Definition Process

Variable definitions are created during AST construction for different variable types:

| Variable Type | Definition Pattern | Example |
|---------------|-------------------|---------|
| Call Results | `{function_name}_result` | `MessageBoxA_result` |
| Memory Locations | `DAT_{address}` | `DAT_0x401000` |
| Registers | Auto-generated from usage | Various patterns |

Sources: [src/ir/abstract_syntax_tree.rs:95-115](), [src/ir/abstract_syntax_tree.rs:181-221]()

## Abstract Syntax Tree Generation

The `AbstractSyntaxTree` represents the final decompiled code structure, transforming control flow graphs into structured programming constructs.

### AST Statement Types

```mermaid
graph TB
    subgraph "AstStatement Variants"
        AST["AstStatement"]
        AST --> BLOCK["Block(Vec<AstStatement>)"]
        AST --> FUNCTION["Function{name, args, body}"]
        AST --> ASSIGNMENT["Assignment{sese, destination, value}"]
        AST --> CALL["Call{sese, destination, params, call_from}"]
        AST --> IF["If{sese, condition, true_statement, else_statement}"]
        AST --> LOOP["Loop{sese, condition, body, body_address}"]
        AST --> RETURN["Return{sese, result}"]
        AST --> COMMENT["Comment(String)"]
        AST --> NOP["Nop"]
    end
    
    subgraph "Control Flow Mapping"
        CFG_IF["Conditional Branch"]
        CFG_LOOP["Loop Structure"]
        CFG_CALL["Function Call"]
        CFG_RET["Return Block"]
    end
    
    CFG_IF --> IF
    CFG_LOOP --> LOOP
    CFG_CALL --> CALL
    CFG_RET --> RETURN
```

Each AST statement contains a `SingleEntrySingleExit<Address>` reference linking it back to the original control flow structure.

Sources: [src/ir/abstract_syntax_tree.rs:18-57]()

### AST Construction Process

The AST construction transforms control flow patterns into structured code:

```mermaid
flowchart TD
    subgraph "Construction Pipeline"
        HF["HighFunction"]
        SCOPE_INIT["Initialize Scope"]
        BUILD_BLOCK["build_block()"]
        ADD_ASSIGNS["add_assignments()"]
        ADD_PROGRAM["add_program_segment()"]
    end
    
    subgraph "Pattern Recognition"
        CONDITIONAL{"Conditional Branch?"}
        LOOP_CHECK{"Loop Pattern?"}
        IF_ELSE["If/Else Structure"]
        WHILE_LOOP["While Loop"]
        SIMPLE_IF["Simple If"]
    end
    
    subgraph "Statement Generation"
        IF_STMT["Generate If Statement"]
        LOOP_STMT["Generate Loop Statement"]
        ASSIGN_STMT["Generate Assignment"]
        CALL_STMT["Generate Call"]
        RETURN_STMT["Generate Return"]
    end
    
    HF --> SCOPE_INIT
    SCOPE_INIT --> BUILD_BLOCK
    BUILD_BLOCK --> ADD_ASSIGNS
    BUILD_BLOCK --> ADD_PROGRAM
    ADD_PROGRAM --> CONDITIONAL
    CONDITIONAL -->|Yes| LOOP_CHECK
    CONDITIONAL -->|No| ASSIGN_STMT
    LOOP_CHECK -->|Yes| WHILE_LOOP
    LOOP_CHECK -->|No| IF_ELSE
    IF_ELSE --> SIMPLE_IF
    WHILE_LOOP --> LOOP_STMT
    SIMPLE_IF --> IF_STMT
    ADD_ASSIGNS --> CALL_STMT
    ADD_ASSIGNS --> RETURN_STMT
```

Sources: [src/ir/abstract_syntax_tree.rs:89-149](), [src/ir/abstract_syntax_tree.rs:157-179]()

## Control Flow Pattern Recognition

The AST builder recognizes common control flow patterns and converts them to structured constructs:

### Branch Pattern Analysis

```mermaid
graph TB
    subgraph "Branch Analysis"
        BRANCH["ConditionalJump{condition, true_branch, false_branch}"]
        
        subgraph "Pattern Detection"
            CHECK1{"false_branch == sese.1?"}
            CHECK2{"true_branch == sese.1?"}
            CHECK3{"Both branches != sese.1?"}
        end
        
        subgraph "Structure Types"
            SIMPLE_IF["Simple If (no else)"]
            INVERTED_IF["Inverted If (negate condition)"]
            FULL_IF["Full If/Else"]
            WHILE_LOOP["While Loop (back-edge)"]
        end
    end
    
    BRANCH --> CHECK1
    CHECK1 -->|Yes| SIMPLE_IF
    CHECK1 -->|No| CHECK2
    CHECK2 -->|Yes| INVERTED_IF
    CHECK2 -->|No| CHECK3
    CHECK3 -->|Yes| FULL_IF
    
    SIMPLE_IF --> WHILE_LOOP
    INVERTED_IF --> WHILE_LOOP
```

The pattern recognition considers branch targets relative to the SESE region boundaries to determine the appropriate high-level construct.

Sources: [src/ir/abstract_syntax_tree.rs:224-311]()

## Integration with Memory System

High-level analysis results are stored in the central `Memory` repository for access by the user interface components:

| Storage Location | Content | Access Pattern |
|------------------|---------|----------------|
| `memory.functions` | `HighFunction` instances | By function address |
| `memory.ast` | `AbstractSyntaxTree` instances | By function address |
| Variable definitions | Embedded in `Scope` within AST | Hierarchical lookup |

The decompiler view and other UI components retrieve these high-level representations to display structured code to users.

Sources: [src/ir/high_function.rs:155-157]()

---

# Page: Memory Management System

# Memory Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memory.rs](src/memory.rs)
- [src/symbol_resolver.rs](src/symbol_resolver.rs)
- [src/test.rs](src/test.rs)

</details>



The Memory Management System serves as the central data repository for the Ouroboros decompiler, coordinating storage and access to all analysis artifacts from raw machine code through final decompiled output. This system manages the complete lifecycle of binary analysis data, including literal machine code, intermediate representation blocks, function analysis results, abstract syntax trees, and symbol tables.

For information about the IR data structures stored within this system, see [IR System](#4). For details on the user interface components that consume this data, see [User Interface](#6).

## Core Architecture

The `Memory` struct acts as the central hub connecting all analysis phases. It maintains separate storage domains for different analysis artifacts while providing unified access patterns.

```mermaid
graph TD
    subgraph "Memory Struct Fields"
        MEM[Memory]
        LITERAL["literal: NoditMap<Address, Interval<Address>, LiteralState>"]
        IR["ir: BlockStorage"]
        FUNCTIONS["functions: HashMap<Address, HighFunction>"]
        AST["ast: HashMap<Address, AbstractSyntaxTree>"]
        SYMBOLS["symbols: SymbolTable"]
    end
    
    subgraph "External Dependencies"
        NODIT["nodit crate<br/>Interval Maps"]
        ICED["iced-x86<br/>Disassembly"]
        STD["std::collections<br/>HashMap"]
    end
    
    MEM --> LITERAL
    MEM --> IR
    MEM --> FUNCTIONS
    MEM --> AST
    MEM --> SYMBOLS
    
    LITERAL --> NODIT
    LITERAL --> ICED
    FUNCTIONS --> STD
    AST --> STD
    SYMBOLS --> STD
```

**Sources:** [src/memory.rs:41-51]()

## Data Storage Components

### LiteralState Management

The `LiteralState` struct represents raw machine code or data at specific memory locations. It encapsulates the original bytes along with their decoded interpretation.

```mermaid
graph LR
    subgraph "LiteralState Components"
        LS[LiteralState]
        ADDR["addr: Address"]
        BYTES["bytes: &[u8]"]
        KIND["kind: LiteralKind"]
    end
    
    subgraph "LiteralKind Variants"
        DATA["Data(DataKind)"]
        INSTR["Instruction(Vec<Instruction>)"]
    end
    
    LS --> ADDR
    LS --> BYTES
    LS --> KIND
    KIND --> DATA
    KIND --> INSTR
    
    subgraph "Processing Methods"
        FROM_MC["from_machine_code()"]
        GET_INT["get_interval()"]
        GET_INST["get_instructions()"]
    end
    
    LS --> FROM_MC
    LS --> GET_INT
    LS --> GET_INST
```

The `from_machine_code` method performs instruction decoding using the iced-x86 library, creating a `LiteralState` with decoded instructions:

**Key Implementation Details:**
- Uses `Decoder::with_ip` for position-independent decoding
- Handles invalid instructions by terminating decode loop
- Calculates actual decoded byte range for precise interval mapping
- Stores both raw bytes and decoded instruction vector

**Sources:** [src/memory.rs:29-33](), [src/memory.rs:54-68]()

### Storage Architecture

The memory management system uses specialized data structures optimized for different access patterns:

| Storage Domain | Data Structure | Key Type | Value Type | Purpose |
|---------------|----------------|----------|------------|---------|
| `literal` | `NoditMap` | `Address` | `LiteralState` | Interval-based machine code storage |
| `ir` | `BlockStorage` | `Address` | `BasicBlock` | IR block lookup and iteration |
| `functions` | `HashMap` | `Address` | `HighFunction` | Function analysis results |
| `ast` | `HashMap` | `Address` | `AbstractSyntaxTree` | Decompiled code representations |
| `symbols` | `SymbolTable` | `u64` | `VariableDefinition` | Address-to-symbol resolution |

**Sources:** [src/memory.rs:43-50]()

## Integration with Analysis Pipeline

The Memory system facilitates data flow through the complete analysis pipeline from binary input to decompiled output.

```mermaid
flowchart TD
    subgraph "Input Processing"
        RAW["Raw Machine Code<br/>test::EXAMPLE_CODE"]
        DECODE["LiteralState::from_machine_code()"]
        LITERAL_MAP["literal: NoditMap"]
    end
    
    subgraph "IR Generation"
        IR_GEN["IR Generation<br/>lift() functions"]
        BLOCK_STORAGE["ir: BlockStorage"]
        BASIC_BLOCKS["BasicBlock instances"]
    end
    
    subgraph "Function Analysis"
        CFG_ANALYSIS["Control Flow Analysis"]
        HIGH_FUNC["HighFunction creation"]
        FUNC_MAP["functions: HashMap"]
    end
    
    subgraph "Decompilation"
        AST_GEN["AST Generation"]
        AST_MAP["ast: HashMap"]
        FINAL_CODE["Decompiled Code"]
    end
    
    subgraph "Symbol Resolution"
        SYMBOL_TABLE["symbols: SymbolTable"]
        VAR_DEFS["VariableDefinition entries"]
    end
    
    RAW --> DECODE
    DECODE --> LITERAL_MAP
    LITERAL_MAP --> IR_GEN
    IR_GEN --> BASIC_BLOCKS
    BASIC_BLOCKS --> BLOCK_STORAGE
    BLOCK_STORAGE --> CFG_ANALYSIS
    CFG_ANALYSIS --> HIGH_FUNC
    HIGH_FUNC --> FUNC_MAP
    FUNC_MAP --> AST_GEN
    AST_GEN --> AST_MAP
    AST_MAP --> FINAL_CODE
    
    SYMBOL_TABLE --> VAR_DEFS
    VAR_DEFS --> IR_GEN
    VAR_DEFS --> AST_GEN
```

**Sources:** [src/memory.rs:54-68](), [src/test.rs:2-6]()

## Symbol Management Integration

The `SymbolTable` component provides address-to-name resolution throughout the analysis process. It integrates with the iced-x86 disassembly formatter through the `RefSymbolTable` wrapper.

```mermaid
graph TD
    subgraph "Symbol Resolution Architecture"
        ST["SymbolTable"]
        MAP["map: HashMap<u64, VariableDefinition>"]
        REF_ST["RefSymbolTable"]
        ARC_ST["Arc<SymbolTable>"]
    end
    
    subgraph "iced-x86 Integration"
        RESOLVER["SymbolResolver trait"]
        FORMATTER["NasmFormatter"]
        SYMBOL_RESULT["SymbolResult"]
    end
    
    subgraph "Variable System"
        VAR_DEF["VariableDefinition"]
        VAR_TYPE["VariableType"]
        VAR_SYM["VariableSymbol"]
    end
    
    ST --> MAP
    ST --> REF_ST
    REF_ST --> ARC_ST
    REF_ST --> RESOLVER
    RESOLVER --> FORMATTER
    FORMATTER --> SYMBOL_RESULT
    
    MAP --> VAR_DEF
    VAR_DEF --> VAR_TYPE
    VAR_DEF --> VAR_SYM
```

The symbol resolution process provides formatted output during disassembly, replacing raw addresses with meaningful names in the decompiler's various views.

**Key Methods:**
- `add()` - Inserts address-to-symbol mappings
- `resolve()` - Retrieves symbol definitions by `VariableSymbol`
- `resolve_exp()` - Retrieves symbol definitions by `Expression`

**Sources:** [src/symbol_resolver.rs:7-9](), [src/symbol_resolver.rs:40-59]()

## Memory Initialization and Lifecycle

The `Memory` struct provides a straightforward initialization pattern through its `new()` method, creating empty storage containers for all analysis domains:

```rust
// Initialization creates empty storage containers
Memory {
    literal: NoditMap::new(),
    ir: NoditMap::new(), 
    functions: HashMap::new(),
    ast: HashMap::new(),
    symbols: SymbolTable::new(),
}
```

This design supports incremental population as analysis progresses, with each storage domain filled independently based on analysis phase requirements. The system maintains data consistency through address-keyed lookups across all storage domains.

**Sources:** [src/memory.rs:82-91]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.rs](src/main.rs)
- [src/tab_viewer/mod.rs](src/tab_viewer/mod.rs)
- [src/tab_viewer/theme.rs](src/tab_viewer/theme.rs)

</details>



This document covers the graphical user interface architecture of Ouroboros, built using the egui framework. It details the main application structure, tab management system, inter-tab communication mechanisms, and theming infrastructure. For specific information about individual tab implementations, see [Tab System](#6.1), [Assembly View](#6.2), [Decompiler View](#6.3), and [Block Graph View](#6.4).

## Application Architecture

The Ouroboros GUI is structured as a docking-based tabbed interface centered around the `DecompilerApp` struct, which serves as the main application controller and data coordinator.

### Main Application Structure

The `DecompilerApp` struct manages the core application state and coordinates between the memory system and user interface components:

```mermaid
graph TB
    subgraph "DecompilerApp"
        MEMORY["memory: Memory<'s>"]
        CURRENT_FUNC["current_function: Option<Address>"]
        SIGNALS["signals: TabSignals"]
        TREE["tree: DockState<TabKind>"]
        BUTTONS["buttons: [(&'static str, TabKind); 3]"]
    end
    
    subgraph "External Dependencies"
        EFRAME["eframe::App trait"]
        EGUI_DOCK["egui_dock::DockArea"]
        EGUI["egui::Context"]
    end
    
    subgraph "Tab Management"
        TAB_VIEWER["TabViewer"]
        TAB_KIND["TabKind enum"]
    end
    
    MEMORY --> TAB_VIEWER
    CURRENT_FUNC --> TAB_VIEWER
    SIGNALS --> TAB_VIEWER
    TREE --> EGUI_DOCK
    BUTTONS --> TREE
    
    EFRAME --> DecompilerApp
    EGUI_DOCK --> TAB_VIEWER
    EGUI --> DecompilerApp
    
    TAB_VIEWER --> TAB_KIND
```

The application follows the standard egui application pattern by implementing the `eframe::App` trait, with the main UI logic contained in the `update` method.

**Sources:** [src/main.rs:24-30](), [src/main.rs:147-193]()

### Layout Structure

The application uses a three-panel layout with menu bar, status bar, and central docking area:

**Menu System Architecture**
```mermaid
graph LR
    subgraph "TopBottomPanel::top"
        MENU_BAR["MenuBar"]
        FILE_MENU["File Menu"]
        WINDOWS_MENU["Windows Menu"]
    end
    
    subgraph "Central Area"
        DOCK_AREA["DockArea"]
        TAB_VIEWER["TabViewer"]
    end
    
    subgraph "TopBottomPanel::bottom"
        STATUS_BAR["Status Bar"]
    end
    
    MENU_BAR --> FILE_MENU
    MENU_BAR --> WINDOWS_MENU
    WINDOWS_MENU --> DOCK_AREA
    DOCK_AREA --> TAB_VIEWER
```

The Windows menu dynamically manages tab creation and activation through the `buttons` array, which contains predefined tab types with their display names.

**Sources:** [src/main.rs:149-181](), [src/main.rs:118-122](), [src/main.rs:163-175]()

## Tab Management System

The tab management system is built on top of `egui_dock`, providing a flexible docking interface for different views of the decompiler data.

### Tab Infrastructure

```mermaid
graph TB
    subgraph "Tab Management Core"
        DOCK_STATE["DockState<TabKind>"]
        TAB_VIEWER_IMPL["TabViewer<'m>"]
        TAB_KIND_ENUM["TabKind enum"]
    end
    
    subgraph "TabKind Variants"
        ASM_TAB["ASM(BlockView)"]
        DECOMPILER_TAB["Decompiler(Decompiler)"]
        BLOCKGRAPH_TAB["BlockGraph(BlockGraph)"]
    end
    
    subgraph "egui_dock Integration"
        DOCK_AREA["DockArea::new()"]
        TAB_VIEWER_TRAIT["egui_dock::TabViewer trait"]
    end
    
    DOCK_STATE --> DOCK_AREA
    TAB_VIEWER_IMPL --> TAB_VIEWER_TRAIT
    TAB_VIEWER_TRAIT --> DOCK_AREA
    
    TAB_KIND_ENUM --> ASM_TAB
    TAB_KIND_ENUM --> DECOMPILER_TAB
    TAB_KIND_ENUM --> BLOCKGRAPH_TAB
    
    TAB_VIEWER_IMPL --> TAB_KIND_ENUM
```

The `TabViewer` struct implements the `egui_dock::TabViewer` trait, providing the interface between the docking system and individual tab implementations. It carries references to the memory system and current function context, enabling tabs to access decompiler data.

**Sources:** [src/tab_viewer/mod.rs:55-59](), [src/tab_viewer/mod.rs:88-111](), [src/tab_viewer/mod.rs:61-67]()

### Tab Creation and Lifecycle

Tabs are created through two primary mechanisms:
1. **Initial Layout**: Predefined tabs created during application initialization
2. **Dynamic Creation**: New tabs created through the Windows menu

The initial layout creates an ASM tab and splits it with a Decompiler tab to the right:

**Sources:** [src/main.rs:125-127](), [src/main.rs:166-173]()

## Inter-tab Communication

The `TabSignals` system provides a mechanism for tabs to communicate with each other, primarily for coordinating position requests and navigation.

### Signal Architecture

```mermaid
graph TB
    subgraph "TabSignals Structure"
        NEW_SIGNALS["new_signals: Vec<SignalKind>"]
        SIGNALS["signals: Vec<SignalKind>"]
    end
    
    subgraph "SignalKind Variants"
        REQUEST_POS["RequestPos(Address)"]
        OTHER["Other"]
    end
    
    subgraph "Signal Lifecycle"
        NEW_FRAME["new_frame()"]
        REQUEST_POS_FUNC["request_pos(Address)"]
        IS_REQUESTED_POS["is_requested_pos() -> Option<Address>"]
    end
    
    NEW_SIGNALS --> NEW_FRAME
    SIGNALS --> NEW_FRAME
    REQUEST_POS_FUNC --> NEW_SIGNALS
    IS_REQUESTED_POS --> SIGNALS
    
    REQUEST_POS --> SignalKind
    OTHER --> SignalKind
```

The signal system uses a double-buffering approach where new signals are collected in `new_signals` and then swapped to `signals` at the beginning of each frame via `new_frame()`. This ensures signal consistency during a single frame's rendering.

**Sources:** [src/tab_viewer/mod.rs:19-22](), [src/tab_viewer/mod.rs:24-53]()

## Theme System

The `CodeTheme` system provides syntax highlighting capabilities for code display across different tabs.

### Theme Architecture

```mermaid
graph TB
    subgraph "CodeTheme Structure"
        DARK_MODE["dark_mode: bool"]
        FONT_ID["font_id: egui::FontId"]
        FORMATS["formats: EnumMap<TokenType, TokenStyle>"]
    end
    
    subgraph "TokenType Variants"
        COMMENT["Comment"]
        KEYWORD["Keyword"]
        SYMBOL["Symbol"]
        TYPE["Type"]
        STRING_LIT["StringLiteral"]
        NUM_LIT["NumericalLiteral"]
        PUNCT["Punctuation"]
        WHITESPACE["Whitespace"]
    end
    
    subgraph "TokenStyle Properties"
        COLOR["color: Color32"]
        STRONG["strong: bool"]
        UNDERLINED["underlined: bool"]
    end
    
    subgraph "Theme Creation"
        FROM_STYLE["from_style(&egui::Style)"]
        DARK_WITH_FONT["dark_with_font_id()"]
        LIGHT_WITH_FONT["light_with_font_id()"]
        MAKE_RICH["make_rich(TokenType, String) -> RichText"]
    end
    
    FORMATS --> TokenType
    TokenType --> COMMENT
    TokenType --> KEYWORD
    TokenType --> SYMBOL
    TokenType --> TYPE
    TokenType --> STRING_LIT
    TokenType --> NUM_LIT
    TokenType --> PUNCT
    TokenType --> WHITESPACE
    
    FROM_STYLE --> DARK_WITH_FONT
    FROM_STYLE --> LIGHT_WITH_FONT
    MAKE_RICH --> RichText
```

The theme system automatically detects dark/light mode from the egui style and applies appropriate color schemes. Each token type has configurable color, weight, and decoration properties.

**Sources:** [src/tab_viewer/theme.rs:3-13](), [src/tab_viewer/theme.rs:22-27](), [src/tab_viewer/theme.rs:28-40](), [src/tab_viewer/theme.rs:77-87]()

## Application Lifecycle

The application follows the standard egui lifecycle pattern with specific decompiler-related initialization and frame processing.

### Initialization Flow

```mermaid
flowchart TD
    MAIN["main()"] --> CREATE_MEMORY["Memory::new()"]
    CREATE_MEMORY --> LOAD_EXAMPLE["LiteralState::from_machine_code()"]
    LOAD_EXAMPLE --> LIFT_IR["lift(instructions)"]
    LIFT_IR --> CREATE_HIGH_FUNC["HighFunction::from_mem()"]
    CREATE_HIGH_FUNC --> BUILD_AST["build_ast()"]
    BUILD_AST --> POPULATE_VARS["Add variable definitions"]
    POPULATE_VARS --> CREATE_APP["DecompilerApp creation"]
    CREATE_APP --> RUN_NATIVE["eframe::run_native()"]
```

The initialization process demonstrates the tight integration between the memory system, IR analysis, and UI components, with the decompiler analysis being performed before the UI starts.

### Frame Processing

Each frame follows a consistent pattern:
1. **Signal Management**: `signals.new_frame()` swaps signal buffers
2. **TabViewer Creation**: New `TabViewer` instance with current state
3. **DockArea Rendering**: `DockArea::show()` renders the tabbed interface

**Sources:** [src/main.rs:32-140](), [src/main.rs:183-188]()

The UI architecture provides a clean separation between data management (Memory system), analysis (IR system), and presentation (Tab system), enabling flexible views of the same underlying decompiler data while maintaining consistent state management and inter-component communication.

---

# Page: Tab System

# Tab System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tab_viewer/mod.rs](src/tab_viewer/mod.rs)
- [src/tab_viewer/theme.rs](src/tab_viewer/theme.rs)

</details>



This document covers the tab management architecture in Ouroboros, which provides a multi-view interface for analyzing decompiled code. The tab system orchestrates different visualization modes (assembly, decompiled code, and control flow graphs) and manages inter-tab communication through a signal-based messaging system.

For information about the individual tab view implementations, see [Assembly View](#6.2), [Decompiler View](#6.3), and [Block Graph View](#6.4). For the broader UI architecture, see [User Interface](#6).

## Core Architecture

The tab system is built around three primary components: `TabViewer` as the orchestrator, `TabKind` as the tab type discriminator, and `TabSignals` for inter-tab communication.

### Tab System Component Relationships

```mermaid
graph TB
    subgraph "egui_dock Integration"
        DOCK["egui_dock::DockState"]
        TRAIT["egui_dock::TabViewer trait"]
    end
    
    subgraph "Tab System Core"
        VIEWER["TabViewer&lt;'m&gt;"]
        SIGNALS["TabSignals"]
        KIND["TabKind enum"]
    end
    
    subgraph "Tab Variants"
        ASM["TabKind::ASM(BlockView)"]
        DECOMP["TabKind::Decompiler(Decompiler)"]
        GRAPH["TabKind::BlockGraph(BlockGraph)"]
    end
    
    subgraph "Supporting Systems"
        MEMORY["Memory&lt;'m&gt;"]
        THEME["CodeTheme"]
        ADDRESS["Address"]
    end
    
    DOCK --> TRAIT
    VIEWER --> TRAIT
    VIEWER --> SIGNALS
    VIEWER --> KIND
    VIEWER --> MEMORY
    
    KIND --> ASM
    KIND --> DECOMP
    KIND --> GRAPH
    
    ASM --> THEME
    DECOMP --> THEME
    
    SIGNALS --> ADDRESS
    
    style VIEWER fill:#e3f2fd
    style KIND fill:#f3e5f5
    style SIGNALS fill:#fff3e0
```

Sources: [src/tab_viewer/mod.rs:55-86](), [src/tab_viewer/mod.rs:88-111]()

The `TabViewer` struct serves as the primary interface to the `egui_dock` framework, implementing the required `TabViewer` trait. It maintains references to the central `Memory` repository, the current function being analyzed, and the `TabSignals` communication system.

### TabViewer Structure

| Field | Type | Purpose |
|-------|------|---------|
| `memory` | `&'m Memory<'m>` | Reference to central data repository |
| `current_function` | `Option<Address>` | Currently selected function address |
| `signals` | `&'m mut TabSignals` | Inter-tab communication system |

Sources: [src/tab_viewer/mod.rs:55-59]()

## Tab Types

The `TabKind` enum defines three distinct tab variants, each providing a different perspective on the analyzed code:

### TabKind Variants

```mermaid
graph TB
    subgraph "TabKind Enum Variants"
        TABKIND["TabKind"]
        
        ASM_VAR["ASM(BlockView)"]
        DECOMP_VAR["Decompiler(Decompiler)"]
        GRAPH_VAR["BlockGraph(BlockGraph)"]
        
        TABKIND --> ASM_VAR
        TABKIND --> DECOMP_VAR
        TABKIND --> GRAPH_VAR
    end
    
    subgraph "View Components"
        BLOCKVIEW["BlockView"]
        DECOMPILER_COMP["Decompiler"]
        BLOCKGRAPH_COMP["BlockGraph"]
        
        ASM_VAR --> BLOCKVIEW
        DECOMP_VAR --> DECOMPILER_COMP
        GRAPH_VAR --> BLOCKGRAPH_COMP
    end
    
    subgraph "Tab Titles"
        LISTING["'Listing'"]
        DECOMP_TITLE["'Decompile: FUN_{:x}'"]
        GRAPH_TITLE["'Block graph: FUN_{:x}'"]
        
        BLOCKVIEW --> LISTING
        DECOMPILER_COMP --> DECOMP_TITLE
        BLOCKGRAPH_COMP --> GRAPH_TITLE
    end
```

Sources: [src/tab_viewer/mod.rs:61-67](), [src/tab_viewer/mod.rs:91-98]()

### Tab Type Definitions

| Tab Type | Component | Title Pattern | Purpose |
|----------|-----------|---------------|---------|
| `ASM` | `BlockView` | "Listing" | Assembly code view with instruction-level detail |
| `Decompiler` | `Decompiler` | "Decompile: FUN_{address:x}" | High-level decompiled code representation |
| `BlockGraph` | `BlockGraph` | "Block graph: FUN_{address:x}" | Control flow graph visualization |

The `TabKind` enum implements `PartialEq` and `Eq` for tab comparison, where tabs of the same variant are considered equal regardless of their internal state.

Sources: [src/tab_viewer/mod.rs:69-80]()

## Inter-Tab Communication

The `TabSignals` system provides a message-passing mechanism for coordinating between different tabs, particularly for position synchronization when users navigate between views.

### Signal Architecture

```mermaid
graph TB
    subgraph "TabSignals Structure"
        SIGNALS["TabSignals"]
        NEW_SIGNALS["new_signals: Vec&lt;SignalKind&gt;"]
        CURR_SIGNALS["signals: Vec&lt;SignalKind&gt;"]
        
        SIGNALS --> NEW_SIGNALS
        SIGNALS --> CURR_SIGNALS
    end
    
    subgraph "SignalKind Enum"
        SIGNAL_KIND["SignalKind"]
        REQUEST_POS["RequestPos(Address)"]
        OTHER["Other"]
        
        SIGNAL_KIND --> REQUEST_POS
        SIGNAL_KIND --> OTHER
    end
    
    subgraph "Signal Flow"
        FRAME_START["Frame Start"]
        REQUEST["request_pos()"]
        CHECK["is_requested_pos()"]
        FRAME_END["new_frame()"]
        
        FRAME_START --> REQUEST
        REQUEST --> NEW_SIGNALS
        CHECK --> CURR_SIGNALS
        FRAME_END --> NEW_SIGNALS
        FRAME_END --> CURR_SIGNALS
    end
    
    NEW_SIGNALS --> SIGNAL_KIND
    CURR_SIGNALS --> SIGNAL_KIND
```

Sources: [src/tab_viewer/mod.rs:19-27](), [src/tab_viewer/mod.rs:29-53]()

### Signal System Methods

| Method | Purpose | Usage |
|--------|---------|-------|
| `request_pos(addr: Address)` | Queue position navigation request | Called when tab wants to navigate to specific address |
| `is_requested_pos() -> Option<Address>` | Check for pending position request | Called by tabs to check if they should navigate |
| `new_frame()` | Rotate signal buffers between frames | Called once per UI frame to process signals |

The double-buffering approach (`new_signals` and `signals`) ensures that signals are processed consistently across a single frame cycle, preventing race conditions between tabs.

Sources: [src/tab_viewer/mod.rs:37-52]()

## Theme System

The `CodeTheme` system provides consistent syntax highlighting across all tab types that display code content.

### Token Type Classification

```mermaid
graph TB
    subgraph "TokenType Enum"
        TOKEN["TokenType"]
        
        COMMENT["Comment"]
        KEYWORD["Keyword"] 
        SYMBOL["Symbol"]
        TYPE_TOKEN["Type"]
        STRING["StringLiteral"]
        NUMERICAL["NumericalLiteral"]
        PUNCT["Punctuation"]
        WHITESPACE["Whitespace"]
        
        TOKEN --> COMMENT
        TOKEN --> KEYWORD
        TOKEN --> SYMBOL
        TOKEN --> TYPE_TOKEN
        TOKEN --> STRING
        TOKEN --> NUMERICAL
        TOKEN --> PUNCT
        TOKEN --> WHITESPACE
    end
    
    subgraph "TokenStyle Properties"
        STYLE["TokenStyle"]
        COLOR["color: Color32"]
        STRONG["strong: bool"]
        UNDERLINED["underlined: bool"]
        
        STYLE --> COLOR
        STYLE --> STRONG
        STYLE --> UNDERLINED
    end
    
    subgraph "CodeTheme Structure"
        THEME["CodeTheme"]
        DARK_MODE["dark_mode: bool"]
        FONT_ID["font_id: FontId"]
        FORMATS["formats: EnumMap&lt;TokenType, TokenStyle&gt;"]
        
        THEME --> DARK_MODE
        THEME --> FONT_ID
        THEME --> FORMATS
    end
    
    TOKEN --> FORMATS
    STYLE --> FORMATS
```

Sources: [src/tab_viewer/theme.rs:3-27]()

### Theme Configuration

The `CodeTheme` system automatically adapts to the current egui visual style, creating either a dark or light theme variant. It maintains consistent color schemes optimized for code readability:

| Theme Mode | Background | Keyword Color | Comment Color | String Color |
|------------|------------|---------------|---------------|---------------|
| Dark | Dark mode UI | RGB(255,100,100) | Gray(120) | RGB(109,226,147) |
| Light | Light mode UI | RGB(235,0,0) | Gray | RGB(37,203,105) |

The theme system generates `RichText` objects with appropriate formatting through the `make_rich()` method, which applies color, font, and style attributes based on token classification.

Sources: [src/tab_viewer/theme.rs:28-87]()

## Tab Rendering Integration

Each tab type implements its own rendering logic through a common interface pattern. The `TabViewer` trait implementation delegates to the appropriate component's `draw()` method:

### Rendering Dispatch

```mermaid
graph TB
    subgraph "egui_dock Integration"
        EGUI_DOCK["egui_dock framework"]
        UI_METHOD["ui() method"]
        TITLE_METHOD["title() method"]
    end
    
    subgraph "TabViewer Implementation"
        VIEWER_UI["TabViewer::ui()"]
        VIEWER_TITLE["TabViewer::title()"]
        MATCH_STMT["match tab pattern"]
    end
    
    subgraph "Component Draw Methods"
        ASM_DRAW["BlockView::draw()"]
        DECOMP_DRAW["Decompiler::draw()"]
        GRAPH_DRAW["BlockGraph::draw()"]
    end
    
    subgraph "Common Parameters"
        UI_PARAM["ui: &mut egui::Ui"]
        MEMORY_PARAM["memory: &Memory"]
        FUNCTION_PARAM["current_function: Option&lt;Address&gt;"]
        SIGNALS_PARAM["signals: &mut TabSignals"]
    end
    
    EGUI_DOCK --> UI_METHOD
    EGUI_DOCK --> TITLE_METHOD
    UI_METHOD --> VIEWER_UI
    TITLE_METHOD --> VIEWER_TITLE
    
    VIEWER_UI --> MATCH_STMT
    MATCH_STMT --> ASM_DRAW
    MATCH_STMT --> DECOMP_DRAW
    MATCH_STMT --> GRAPH_DRAW
    
    ASM_DRAW --> UI_PARAM
    ASM_DRAW --> MEMORY_PARAM
    ASM_DRAW --> SIGNALS_PARAM
    
    DECOMP_DRAW --> UI_PARAM
    DECOMP_DRAW --> MEMORY_PARAM
    DECOMP_DRAW --> FUNCTION_PARAM
    DECOMP_DRAW --> SIGNALS_PARAM
    
    GRAPH_DRAW --> UI_PARAM
    GRAPH_DRAW --> MEMORY_PARAM
    GRAPH_DRAW --> FUNCTION_PARAM
    GRAPH_DRAW --> SIGNALS_PARAM
```

Sources: [src/tab_viewer/mod.rs:88-111]()

The tab system maintains a consistent interface contract where each tab component receives the necessary context (UI handle, memory reference, current function, and signals) to render its content and participate in the inter-tab communication system.

Sources: [src/tab_viewer/mod.rs:100-110]()

---

# Page: Assembly View

# Assembly View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tab_viewer/instruction_view.rs](src/tab_viewer/instruction_view.rs)
- [src/tab_viewer/theme.rs](src/tab_viewer/theme.rs)

</details>



## Purpose and Scope

The Assembly View provides interactive display of disassembled machine code with syntax highlighting, IR expression annotations, and navigation capabilities. It consists of two main components: `InstructionsView` for displaying individual instruction sequences and `BlockView` for showing scrollable views of the entire program's disassembly.

For information about the broader tab system architecture, see [Tab System](#6.1). For details about control flow graph visualization, see [Block Graph View](#6.4).

## Core Components

The Assembly View system is built around two primary display components that work together to provide comprehensive disassembly visualization:

### Assembly View Component Architecture

```mermaid
graph TB
    subgraph "Assembly Display Components"
        IV["InstructionsView&lt;'t, T&gt;"]
        BV["BlockView"]
        EFO["EguiFormatterOutput&lt;'t&gt;"]
    end
    
    subgraph "Supporting Systems"
        CT["CodeTheme"]
        TS["TabSignals"]
        MEM["Memory"]
    end
    
    subgraph "External Dependencies"
        ICED["iced_x86::NasmFormatter"]
        EGUI["egui::Grid"]
        SCROLL["egui::ScrollArea"]
    end
    
    subgraph "IR Integration"
        BB["BasicBlock"]
        HF["HighFunction"]
        ADDR["Address"]
    end
    
    BV --> IV
    IV --> EFO
    IV --> CT
    BV --> CT
    BV --> TS
    IV --> MEM
    BV --> MEM
    
    EFO --> ICED
    IV --> EGUI
    BV --> SCROLL
    
    MEM --> BB
    MEM --> HF
    BB --> ADDR
    HF --> ADDR
```

Sources: [src/tab_viewer/instruction_view.rs:11-16](), [src/tab_viewer/instruction_view.rs:136-141](), [src/tab_viewer/instruction_view.rs:18-21]()

## Instruction Display System

### InstructionsView Component

The `InstructionsView` struct handles rendering of individual instruction sequences with syntax highlighting and IR annotations. It maintains references to theming, basic blocks, and high-level function analysis:

| Field | Type | Purpose |
|-------|------|---------|
| `salt` | `T` | Hash salt for egui widget identification |
| `theme` | `&'t CodeTheme` | Syntax highlighting theme |
| `block` | `Option<&'t BasicBlock>` | Current basic block context |
| `function` | `Option<&'t HighFunction>` | High-level function analysis |

Sources: [src/tab_viewer/instruction_view.rs:11-16]()

### Instruction Formatting Pipeline

```mermaid
flowchart LR
    subgraph "Input"
        INSTR["iced_x86::Instruction"]
        BASIC_IR["BasicBlock::instruction_map"]
        COMP_IR["HighFunction::composed_blocks"]
    end
    
    subgraph "Formatting"
        NASM["NasmFormatter"]
        EFO["EguiFormatterOutput"]
        DRAW["draw_line()"]
    end
    
    subgraph "Display Grid"
        ADDR_COL["Address Column"]
        MNEM_COL["Mnemonic Column"] 
        OPERAND_COL["Operands Column"]
        COMMENT_COL["IR Comment Column"]
    end
    
    INSTR --> NASM
    NASM --> EFO
    EFO --> DRAW
    BASIC_IR --> DRAW
    COMP_IR --> DRAW
    
    DRAW --> ADDR_COL
    DRAW --> MNEM_COL
    DRAW --> OPERAND_COL
    DRAW --> COMMENT_COL
```

Sources: [src/tab_viewer/instruction_view.rs:56-91](), [src/tab_viewer/instruction_view.rs:101-133]()

### EguiFormatterOutput Implementation

The `EguiFormatterOutput` struct implements `iced_x86::FormatterOutput` to provide syntax-highlighted assembly display. It maps `FormatterTextKind` variants to `TokenType` categories:

- **Keywords**: `Directive`, `Prefix`, `Mnemonic`, `Keyword` → `TokenType::Keyword`
- **Symbols**: `Number`, `FunctionAddress`, `Function` → `TokenType::Symbol`  
- **Punctuation**: `Punctuation`, `Register`, `Decorator`, `Data` → `TokenType::Punctuation`
- **Literals**: `Text`, `Operator`, `SelectorValue`, `LabelAddress`, `Label` → `TokenType::StringLiteral`

Sources: [src/tab_viewer/instruction_view.rs:23-45]()

## Block View System

### BlockView Component

The `BlockView` provides a scrollable view of the entire program's disassembly with address-to-row mapping for efficient navigation:

| Field | Type | Purpose |
|-------|------|---------|
| `theme` | `CodeTheme` | Syntax highlighting configuration |
| `addr_row_map` | `HashMap<Address, usize>` | Address to row number mapping |
| `row_addr_map` | `Vec<Address>` | Row number to address mapping |

Sources: [src/tab_viewer/instruction_view.rs:136-141]()

### Scrollable Display Architecture

```mermaid
graph TB
    subgraph "BlockView Display Pipeline"
        SA["ScrollArea::both()"]
        SIGNALS["TabSignals::is_requested_pos()"]
        ROWS["show_rows()"]
    end
    
    subgraph "Address Mapping"
        ARM["addr_row_map"]
        RAM["row_addr_map"]
        MAP_FN["map_addr()"]
    end
    
    subgraph "Row Rendering"
        LITERAL["Memory::literal"]
        CURR_BLOCK["current_block_span"]
        CURR_FUNC["current_function"]
        IV_RENDER["InstructionsView::draw()"]
    end
    
    subgraph "Interactive Features"
        HOVER["on_hover_ui()"]
        BB_DISPLAY["draw_bb()"]
        MEMORY_STATE["BasicBlock::memory"]
    end
    
    SIGNALS --> SA
    SA --> ROWS
    ARM --> ROWS
    RAM --> ROWS
    
    ROWS --> LITERAL
    LITERAL --> CURR_BLOCK
    LITERAL --> CURR_FUNC
    CURR_BLOCK --> IV_RENDER
    CURR_FUNC --> IV_RENDER
    
    IV_RENDER --> HOVER
    HOVER --> BB_DISPLAY
    BB_DISPLAY --> MEMORY_STATE
    
    MAP_FN --> ARM
    MAP_FN --> RAM
```

Sources: [src/tab_viewer/instruction_view.rs:170-222](), [src/tab_viewer/instruction_view.rs:225-242]()

### Address-to-Row Mapping

The `map_addr()` function creates bidirectional mappings between memory addresses and display rows by iterating through all `LiteralKind::Instruction` entries in the memory system:

```
Address(0x1000) → Row 0
Address(0x1004) → Row 1  
Address(0x1008) → Row 2
...
```

This enables efficient scrolling to specific addresses and row-based virtualization for large programs.

Sources: [src/tab_viewer/instruction_view.rs:225-242]()

## Syntax Highlighting System

### CodeTheme Integration

The Assembly View uses `CodeTheme` from the theming system to provide consistent syntax highlighting across dark and light modes. Token type mapping for assembly elements:

| Assembly Element | FormatterTextKind | TokenType | Visual Effect |
|------------------|-------------------|-----------|---------------|
| Instructions | `Mnemonic` | `Keyword` | Red/bold |
| Registers | `Register` | `Punctuation` | Light gray |
| Numbers | `Number` | `Symbol` | Yellow/beige |
| Addresses | `FunctionAddress` | `Symbol` | Yellow/beige |
| Comments | IR expressions | `Comment` | Gray |

Sources: [src/tab_viewer/instruction_view.rs:24-44](), [src/tab_viewer/theme.rs:77-87]()

### Theme Application Pipeline

```mermaid
flowchart LR
    subgraph "Theme Selection"
        STYLE["egui::Style"]
        DARK["dark_mode"]
        FONT["font_id"]
    end
    
    subgraph "Token Formatting"
        TOKEN["TokenType"]
        COLOR["Color32"]
        STRONG["strong"]
        UNDER["underlined"]
    end
    
    subgraph "Rich Text Output"
        RICH["RichText"]
        DISPLAY["UI Display"]
    end
    
    STYLE --> DARK
    STYLE --> FONT
    DARK --> TOKEN
    FONT --> RICH
    
    TOKEN --> COLOR
    TOKEN --> STRONG
    TOKEN --> UNDER
    
    COLOR --> RICH
    STRONG --> RICH
    UNDER --> RICH
    
    RICH --> DISPLAY
```

Sources: [src/tab_viewer/theme.rs:28-40](), [src/tab_viewer/theme.rs:77-87]()

## Integration with IR System

### IR Expression Display

The Assembly View displays both basic IR expressions from `BasicBlock::instruction_map` and composed IR expressions from `HighFunction::composed_blocks` as comments alongside assembly instructions:

```
0x401000  mov  eax, [rbp-4]  ; basic_expression or composed_expression
```

The display priority follows: composed expression > basic expression > instruction code enum.

Sources: [src/tab_viewer/instruction_view.rs:75-83](), [src/tab_viewer/instruction_view.rs:113-120]()

### Memory State Tooltips

When hovering over instructions, the view displays the known memory state at the end of the containing basic block through the `draw_bb()` function:

```
Known memory state at the end of this block:
Address(0x7fff1234) := Expression(...)
Address(0x7fff1238) := Expression(...)
```

Sources: [src/tab_viewer/instruction_view.rs:143-159](), [src/tab_viewer/instruction_view.rs:207-212]()

### Navigation Integration

The Assembly View integrates with `TabSignals` to support navigation requests from other views:

- Receives position requests via `TabSignals::is_requested_pos()`
- Automatically scrolls to requested addresses using the address-to-row mapping
- Maintains visual continuity across different tab views

Sources: [src/tab_viewer/instruction_view.rs:174-176]()

---

# Page: Decompiler View

# Decompiler View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tab_viewer/decompiler.rs](src/tab_viewer/decompiler.rs)
- [src/tab_viewer/theme.rs](src/tab_viewer/theme.rs)

</details>



The Decompiler View is responsible for rendering high-level decompiled code from Abstract Syntax Trees (AST) with syntax highlighting and interactive navigation capabilities. It transforms the structured AST representation generated by the IR system into a readable C-like pseudocode display within the GUI framework.

For information about the underlying AST generation process, see [High-Level Analysis](#4.3). For details about the tab management system that hosts this view, see [Tab System](#6.1). For the low-level assembly display, see [Assembly View](#6.2).

## Core Components

The Decompiler View is implemented through two primary components that work together to provide syntax-highlighted code rendering.

### Decompiler Struct

The `Decompiler` struct serves as the main rendering engine for decompiled code display, maintaining theming state and token caching for performance optimization.

```mermaid
classDiagram
    class Decompiler {
        +theme: CodeTheme
        +interned_tokens: HashMap~&str, RichText~
        +new(style: &Style) Decompiler
        +draw(ui: &Ui, mem: &Memory, current_function: Option~Address~, signals: &TabSignals)
        -draw_at_pos(ui: &Ui, signals: &TabSignals, mem: &Memory, hf: &HighFunction, stmt: &AstStatement, depth: u8)
        -draw_expression(ui: &Ui, signals: &TabSignals, mem: &Memory, hf: &HighFunction, e: &Expression, ip_block: SingleEntrySingleExit~Address~, pos: usize, is_call: bool)
        -draw_dereference(ui: &Ui, signals: &TabSignals, mem: &Memory, hf: &HighFunction, e: &Expression, ip_block: SingleEntrySingleExit~Address~, pos: usize)
        -mk_color(lbl: &str) RichText
    }
    class CodeTheme {
        +dark_mode: bool
        +font_id: egui::FontId
        +formats: EnumMap~TokenType, TokenStyle~
        +from_style(style: &egui::Style) Self
        +make_rich(token: TokenType, string: String) RichText
    }
    class TokenType {
        <<enumeration>>
        Comment
        Keyword
        Symbol
        Type
        StringLiteral
        NumericalLiteral
        Punctuation
        Whitespace
    }
    
    Decompiler --> CodeTheme
    CodeTheme --> TokenType
```

The `interned_tokens` HashMap caches commonly used UI elements like keywords (`if`, `while`, `return`) and punctuation to avoid repeated `RichText` creation during rendering.

Sources: [src/tab_viewer/decompiler.rs:19-58](), [src/tab_viewer/theme.rs:22-40]()

### Theme System Architecture

The syntax highlighting system provides consistent color schemes and formatting across different UI themes through a structured token classification approach.

```mermaid
graph TD
    Style["egui::Style"] --> CodeTheme["CodeTheme::from_style()"]
    CodeTheme --> TokenStyleMap["EnumMap<TokenType, TokenStyle>"]
    TokenStyleMap --> RichText["RichText Creation"]
    
    subgraph "TokenType Categories"
        Comment["Comment"] 
        Keyword["Keyword"]
        Symbol["Symbol"]
        Type["Type"]
        NumLit["NumericalLiteral"]
        StrLit["StringLiteral"]
        Punct["Punctuation"]
        White["Whitespace"]
    end
    
    TokenStyleMap --> Comment
    TokenStyleMap --> Keyword  
    TokenStyleMap --> Symbol
    TokenStyleMap --> Type
    TokenStyleMap --> NumLit
    TokenStyleMap --> StrLit
    TokenStyleMap --> Punct
    TokenStyleMap --> White
    
    RichText --> UIRendering["UI Rendering"]
```

Sources: [src/tab_viewer/theme.rs:3-88]()

## Rendering Pipeline

The decompiler view follows a recursive descent rendering pattern that traverses the AST structure and generates formatted UI elements with appropriate styling and interactive behaviors.

### AST Statement Processing Flow

```mermaid
flowchart TD
    Entry["draw()"] --> GetFunction["Get HighFunction from Memory"]
    GetFunction --> GetAST["Get AST entry from Memory"]
    GetAST --> RenderRoot["draw_at_pos() with depth=0"]
    
    RenderRoot --> MatchStatement["Match AstStatement type"]
    
    MatchStatement --> Block["AstStatement::Block"]
    MatchStatement --> If["AstStatement::If"]
    MatchStatement --> Loop["AstStatement::Loop"]
    MatchStatement --> Call["AstStatement::Call"]
    MatchStatement --> Assignment["AstStatement::Assignment"]
    MatchStatement --> Return["AstStatement::Return"]
    MatchStatement --> Function["AstStatement::Function"]
    MatchStatement --> Comment["AstStatement::Comment"]
    
    Block --> RecursiveRender["Recursive draw_at_pos() for each child"]
    If --> RenderCondition["Render condition expression"]
    Loop --> RenderLoopCondition["Render loop condition"]
    Call --> RenderCallExpression["Render call target and parameters"]
    Assignment --> RenderAssignmentExpression["Render destination and value"]
    Return --> RenderReturnExpression["Render return value"]
    
    RenderCondition --> RenderTrueBranch["Render true branch"]
    RenderTrueBranch --> RenderElseBranch["Render else branch (if exists)"]
    
    RenderCallExpression --> DrawExpression["draw_expression()"]
    RenderAssignmentExpression --> DrawExpression
    RenderReturnExpression --> DrawExpression
    RenderLoopCondition --> DrawExpression
```

The rendering system maintains proper indentation through a `depth` parameter that controls the number of leading spaces, and draws visual connection lines between matching braces for nested structures.

Sources: [src/tab_viewer/decompiler.rs:63-257]()

### Expression Rendering System

Complex expressions are rendered through recursive traversal of the expression tree, with different rendering behaviors based on context and expression type.

| Expression Type | Rendering Behavior | Interactive Features |
|---|---|---|
| `ExpressionOp::Value` | Numeric literal or symbol name (context-dependent) | Click navigation to address |
| `ExpressionOp::Variable` | Variable symbol name with type coloring | Hover tooltip |
| `ExpressionOp::Dereference` | Dereference operator with target | Address navigation |
| `ExpressionOp::Equals` | Left operand, `==`, right operand | Recursive sub-expression rendering |
| `ExpressionOp::Add` | Left operand, `+`, right operand | Recursive sub-expression rendering |
| Binary operators | Left operand, operator, right operand | Standard operator precedence |

Sources: [src/tab_viewer/decompiler.rs:295-382]()

## Interactive Navigation Features

The Decompiler View provides clickable navigation elements that communicate with other tabs through the `TabSignals` system, enabling cross-view synchronization and code exploration.

### Navigation Signal Types

```mermaid
sequenceDiagram
    participant User
    participant DecompilerView as "Decompiler View"
    participant TabSignals as "TabSignals"
    participant OtherTabs as "Other Tabs"
    
    User->>DecompilerView: Click on keyword (if/while)
    DecompilerView->>TabSignals: signals.request_pos(sese_address)
    TabSignals->>OtherTabs: Position change notification
    
    User->>DecompilerView: Click on brace {
    DecompilerView->>TabSignals: signals.request_pos(branch_address)  
    TabSignals->>OtherTabs: Position change notification
    
    User->>DecompilerView: Click on value/address
    DecompilerView->>TabSignals: signals.request_pos(Address(value))
    TabSignals->>OtherTabs: Position change notification
```

Interactive elements include:
- **Keywords**: `if`, `else`, `while` statements navigate to their corresponding control flow entry points
- **Braces**: Opening braces `{` navigate to branch start addresses  
- **Values**: Numeric values in call contexts navigate to their memory addresses
- **Variable Names**: Variables show hover tooltips with type information

Sources: [src/tab_viewer/decompiler.rs:92-137](), [src/tab_viewer/decompiler.rs:199-205](), [src/tab_viewer/decompiler.rs:312-319]()

## Symbol Resolution System

The decompiler integrates with the symbol resolution system to display meaningful variable names and type information instead of raw register names or memory addresses.

### Resolution Priority Chain

```mermaid
flowchart LR
    VariableSymbol["VariableSymbol"] --> GlobalSymbols["mem.symbols.resolve()"]
    GlobalSymbols --> LocalScope["ast.scope.get_symbol()"]
    LocalScope --> UnresolvedFallback["Create 'unresolved_' name"]
    
    GlobalSymbols -->|Found| VariableDefinition["VariableDefinition"]
    LocalScope -->|Found| VariableDefinition
    UnresolvedFallback --> VariableDefinition
    
    VariableDefinition --> TypeName["variable.kind.name"]
    VariableDefinition --> SymbolName["variable.name"]
    
    TypeName --> TypeColoring["Type token coloring"]  
    SymbolName --> SymbolColoring["Symbol token coloring"]
```

The `resolve_symbol()` function attempts resolution in this order:
1. Global symbol table (`mem.symbols.resolve()`)
2. Local function scope (`ast.scope.get_symbol()`)  
3. Fallback to generated name pattern (`unresolved_(symbol)`)

Sources: [src/tab_viewer/decompiler.rs:385-393]()

## Visual Structure Enhancements

The Decompiler View includes visual aids to improve code readability and structure comprehension through consistent indentation and connecting lines.

### Indentation and Visual Connections

For nested control structures, the renderer:
- Applies 2-space indentation per nesting level via the `depth` parameter
- Draws connecting lines between opening and closing braces using `ui.painter().line()`
- Highlights clickable elements on hover with cursor changes and visual feedback

The visual connection lines help users match control structure boundaries, particularly useful for deeply nested `if` statements and loops.

Sources: [src/tab_viewer/decompiler.rs:73-77](), [src/tab_viewer/decompiler.rs:117-118](), [src/tab_viewer/decompiler.rs:216-218]()

---

# Page: Block Graph View

# Block Graph View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tab_viewer/bb_graph.rs](src/tab_viewer/bb_graph.rs)
- [src/tab_viewer/theme.rs](src/tab_viewer/theme.rs)

</details>



The Block Graph View provides interactive visualization of Control Flow Graphs (CFGs) within the Ouroboros decompiler. This component renders function control flow as a navigable graph using the `egui_graphs` library, allowing users to visually explore the structure and relationships between basic blocks in analyzed functions.

For information about other tab types in the UI system, see [Tab System](#6.1). For details on the underlying control flow analysis, see [Control Flow Analysis](#4.2).

## Architecture Overview

The Block Graph View operates as one of three primary tab types in the TabViewer system, specializing in CFG visualization through the `egui_graphs` crate.

### Component Hierarchy

```mermaid
graph TB
    TabViewer["TabViewer"] --> BlockGraph["BlockGraph"]
    BlockGraph --> FunctGraphView["FunctGraphView<br/>(GraphView specialization)"]
    BlockGraph --> Memory["Memory<br/>(data source)"]
    BlockGraph --> TabSignals["TabSignals<br/>(inter-tab communication)"]
    
    FunctGraphView --> EguiGraphs["egui_graphs::GraphView"]
    FunctGraphView --> LayoutHierarchical["LayoutHierarchical"]
    FunctGraphView --> DefaultNodeShape["DefaultNodeShape"]
    FunctGraphView --> DefaultEdgeShape["DefaultEdgeShape"]
    
    Memory --> HighFunction["HighFunction"]
    HighFunction --> ControlFlowGraph["ControlFlowGraph"]
    ControlFlowGraph --> Graph["egui_graphs::Graph"]
```

Sources: [src/tab_viewer/bb_graph.rs:11-21](), [src/tab_viewer/bb_graph.rs:24-27]()

### Data Flow Architecture

```mermaid
flowchart LR
    subgraph "Input Data"
        CurrentFunction["current_function: Option<Address>"]
        Memory["Memory"]
    end
    
    subgraph "BlockGraph Processing"
        BlockGraphStruct["BlockGraph struct"]
        GraphOption["graph: Option<Graph>"]
    end
    
    subgraph "CFG Transformation"
        HighFunction["HighFunction"]
        CFG["ControlFlowGraph"]
        EguiGraph["egui_graphs::Graph"]
    end
    
    subgraph "Visualization"
        FunctGraphView["FunctGraphView"]
        SettingsNavigation["SettingsNavigation"]
        SettingsStyle["SettingsStyle"] 
        SettingsInteraction["SettingsInteraction"]
    end
    
    subgraph "User Interaction"
        TabSignals["TabSignals"]
        NodeClicking["node clicking"]
        PositionRequests["position requests"]
    end
    
    CurrentFunction --> BlockGraphStruct
    Memory --> BlockGraphStruct
    BlockGraphStruct --> GraphOption
    Memory --> HighFunction
    HighFunction --> CFG
    CFG --> EguiGraph
    EguiGraph --> GraphOption
    GraphOption --> FunctGraphView
    SettingsNavigation --> FunctGraphView
    SettingsStyle --> FunctGraphView
    SettingsInteraction --> FunctGraphView
    FunctGraphView --> NodeClicking
    NodeClicking --> TabSignals
    TabSignals --> PositionRequests
    PositionRequests --> BlockGraphStruct
```

Sources: [src/tab_viewer/bb_graph.rs:45-104]()

## Core Components

### BlockGraph Struct

The `BlockGraph` struct serves as the main container for graph visualization state, maintaining both the scene rectangle and the optional graph representation.

| Field | Type | Purpose |
|-------|------|---------|
| `scene_rect` | `Rect` | Defines the viewing area bounds |
| `graph` | `Option<Graph>` | Cached egui_graphs representation |

Sources: [src/tab_viewer/bb_graph.rs:23-27]()

### FunctGraphView Type Alias

```rust
pub type FunctGraphView<'a> = GraphView<
    'a,
    (),
    (),
    Directed,
    DefaultIx,
    DefaultNodeShape,
    DefaultEdgeShape,
    LayoutStateHierarchical,
    LayoutHierarchical,
>;
```

This type alias specializes the `egui_graphs::GraphView` for function control flow graphs, configuring directed graphs with hierarchical layout and default visual shapes.

Sources: [src/tab_viewer/bb_graph.rs:11-21]()

## Graph Visualization Process

### Graph Construction Pipeline

```mermaid
sequenceDiagram
    participant UI as "UI draw call"
    participant BG as "BlockGraph"
    participant M as "Memory"
    participant HF as "HighFunction"
    participant CFG as "ControlFlowGraph" 
    participant EG as "egui_graphs::Graph"
    
    UI->>BG: draw(mem, current_function, signals)
    BG->>BG: check if graph.is_none()
    alt graph not initialized
        BG->>M: functions.get(&addr)
        M->>HF: return HighFunction
        HF->>CFG: access cfg field
        CFG->>EG: convert via Into trait
        EG->>BG: store in graph field
    end
    BG->>BG: create FunctGraphView
    BG->>UI: render graph visualization
```

The graph construction follows these steps:

1. **Lazy Initialization**: Graph creation occurs only when needed [src/tab_viewer/bb_graph.rs:51-60]()
2. **CFG Conversion**: The `HighFunction`'s CFG is converted to an `egui_graphs::Graph` via the `Into` trait [src/tab_viewer/bb_graph.rs:52-54]()
3. **Fallback Handling**: Empty graphs are created when no function is selected [src/tab_viewer/bb_graph.rs:56-58]()

Sources: [src/tab_viewer/bb_graph.rs:51-60]()

### Visualization Settings Configuration

The `FunctGraphView` is configured with three primary setting categories:

| Setting Type | Configuration | Purpose |
|--------------|---------------|---------|
| `SettingsNavigation` | `fit_to_screen_enabled(false)`<br/>`zoom_and_pan_enabled(true)` | Controls zoom and pan behavior |
| `SettingsStyle` | `labels_always(true)` | Ensures node labels are always visible |
| `SettingsInteraction` | `dragging_enabled(true)`<br/>`node_clicking_enabled(true)`<br/>`edge_clicking_enabled(false)` | Defines user interaction capabilities |

Sources: [src/tab_viewer/bb_graph.rs:79-89]()

## User Interaction

### Position Navigation System

```mermaid
stateDiagram-v2
    [*] --> WaitingForSignal: TabSignals monitoring
    WaitingForSignal --> ProcessPositionRequest: signals.is_requested_pos()
    ProcessPositionRequest --> GetNodeIndex: hf.cfg.get_node_idx(pos)
    GetNodeIndex --> UpdateGraphBounds: g.set_bounds(Rect)
    UpdateGraphBounds --> WaitingForSignal
    
    WaitingForClick --> NodeClicked: ui.add(&mut vis).clicked()
    NodeClicked --> CheckHoveredNode: g.hovered_node()
    CheckHoveredNode --> RequestPosition: signals.request_pos(address)
    RequestPosition --> WaitingForClick
```

The Block Graph View supports bidirectional navigation:

**Incoming Position Requests**: When other tabs request navigation to a specific address, the graph:
1. Converts the address to a CFG node index [src/tab_viewer/bb_graph.rs:70]()
2. Updates the graph view bounds to center on that node [src/tab_viewer/bb_graph.rs:71-75]()

**Outgoing Position Requests**: When users click nodes:
1. Detects hovered nodes during click events [src/tab_viewer/bb_graph.rs:94]()
2. Converts the node index back to an address [src/tab_viewer/bb_graph.rs:97]()
3. Broadcasts the position request via `TabSignals` [src/tab_viewer/bb_graph.rs:97]()

Sources: [src/tab_viewer/bb_graph.rs:67-100]()

### Menu Bar Controls

The interface includes a simple menu bar with a "Reset view" button for returning to the default graph view state.

Sources: [src/tab_viewer/bb_graph.rs:46-49]()

## Integration with Other Systems

### Memory System Integration

The Block Graph View accesses function data through the centralized `Memory` repository:

```mermaid
graph LR
    BlockGraph["BlockGraph.draw()"] --> Memory["Memory.functions"]
    Memory --> HashMap["HashMap<Address, HighFunction>"]
    HashMap --> HighFunction["HighFunction.cfg"] 
    HighFunction --> ControlFlowGraph["ControlFlowGraph"]
    ControlFlowGraph --> EguiGraph["egui_graphs::Graph"]
```

The integration relies on the `current_function` address to retrieve the corresponding `HighFunction` and extract its control flow graph for visualization.

Sources: [src/tab_viewer/bb_graph.rs:53-54](), [src/tab_viewer/bb_graph.rs:68](), [src/tab_viewer/bb_graph.rs:96]()

### TabSignals Communication

Inter-tab communication occurs through the `TabSignals` system, enabling synchronized navigation across different views:

- **Position Requests**: Other tabs can request the graph to focus on specific addresses
- **Position Broadcasting**: Node clicks broadcast address changes to other tabs

This creates a coordinated user experience where selections in one view automatically update related views.

Sources: [src/tab_viewer/bb_graph.rs:67-77](), [src/tab_viewer/bb_graph.rs:93-100]()

### External Dependencies

The Block Graph View leverages several external crates:

| Crate | Purpose | Usage |
|-------|---------|-------|
| `egui_graphs` | Graph visualization | Primary rendering engine |
| `petgraph` | Graph data structures | Underlying CFG representation |
| `egui` | UI framework | Layout and interaction handling |

Sources: [src/tab_viewer/bb_graph.rs:3-8]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This document covers the external crates and libraries used by the Ouroboros decompiler, explaining their purposes, integration points, and how they support the system's core functionality. For information about the internal system architecture, see [Architecture Overview](#3). For details about the GUI components that use these dependencies, see [User Interface](#6).

## Overview

Ouroboros relies on a carefully selected set of external dependencies that enable its decompilation capabilities. The dependencies fall into four main categories: GUI framework components, disassembly engines, graph processing libraries, and utility crates for data structures and parallelization.

Sources: [Cargo.toml:1-19](), [Cargo.lock:1-3523]()

## GUI Framework Stack

The user interface is built on the `egui` ecosystem, providing immediate-mode GUI capabilities with specialized extensions for the decompiler's needs.

### Core GUI Dependencies

| Crate | Version | Purpose |
|-------|---------|---------|
| `eframe` | 0.32.1 | Application framework and window management |
| `egui` | 0.32.1 | Immediate-mode GUI library with accessibility and parallel rendering |
| `egui_dock` | 0.17.0 | Docking system for tabbed interface |
| `egui_extras` | 0.32.1 | Additional widgets and table components |
| `egui_graphs` | 0.28.0 | Interactive graph visualization |
| `emath` | 0.32.1 | Mathematical utilities and coordinate systems |

The `egui` crate is configured with `accesskit` and `rayon` features, enabling accessibility support and parallel rendering optimizations.

**Dependency Integration Diagram**

```mermaid
graph TB
    subgraph "Application Layer"
        DecompilerApp["DecompilerApp<br/>(eframe::App)"]
    end
    
    subgraph "GUI Framework Stack"
        eframe["eframe<br/>Application Framework"]
        egui["egui<br/>Immediate Mode GUI"]
        egui_dock["egui_dock<br/>Tab Management"]
        egui_extras["egui_extras<br/>Table Widgets"]
        egui_graphs["egui_graphs<br/>Graph Visualization"]
        emath["emath<br/>Math Utilities"]
    end
    
    subgraph "Tab System Components"
        TabViewer["TabViewer"]
        ASMTab["ASM Tab<br/>(InstructionsView)"]
        DecompTab["Decompiler Tab"]
        GraphTab["BlockGraph Tab"]
    end
    
    DecompilerApp --> eframe
    eframe --> egui
    TabViewer --> egui_dock
    ASMTab --> egui_extras
    GraphTab --> egui_graphs
    egui --> emath
    
    DecompilerApp --> TabViewer
    TabViewer --> ASMTab
    TabViewer --> DecompTab
    TabViewer --> GraphTab
```

Sources: [Cargo.toml:7-12]()

## Disassembly Engine

### iced-x86 Integration

The `iced-x86` crate (version 1.21.0) provides the core x86/x64 disassembly capabilities. This high-performance disassembler generates the raw instruction data that feeds into the IR system.

**Disassembly Pipeline**

```mermaid
flowchart LR
    subgraph "Input Processing"
        RawBytes["Raw Machine Code<br/>Bytes"]
        LiteralState["LiteralState<br/>Storage Container"]
    end
    
    subgraph "iced-x86 Processing"
        Decoder["iced_x86::Decoder<br/>Instruction Decoder"]
        Instruction["iced_x86::Instruction<br/>Decoded Instructions"]
        Formatter["iced_x86::Formatter<br/>Text Formatting"]
    end
    
    subgraph "IR Generation"
        lift_func["lift() Function<br/>IR Conversion"]
        BasicBlock["BasicBlock<br/>IR Representation"]
    end
    
    subgraph "UI Display"
        InstructionsView["InstructionsView<br/>ASM Display"]
    end
    
    RawBytes --> LiteralState
    LiteralState --> Decoder
    Decoder --> Instruction
    Instruction --> lift_func
    Instruction --> Formatter
    lift_func --> BasicBlock
    Formatter --> InstructionsView
```

The `iced-x86` library handles multiple x86 architectures and instruction sets, providing both disassembly and formatting capabilities required by the decompiler's analysis pipeline.

Sources: [Cargo.toml:15]()

## Graph Processing and Data Structures

### Core Data Structure Dependencies

| Crate | Version | Purpose |
|-------|---------|---------|
| `petgraph` | 0.8.2 | Graph algorithms and control flow analysis |
| `nodit` | 0.9.2 | Non-overlapping discrete interval trees for address mapping |
| `enum-map` | 2.7.3 | Efficient enum-keyed maps |
| `enumset` | 1.1.10 | Bit-packed enum sets |

### Graph Processing Architecture

```mermaid
graph TB
    subgraph "Memory Management"
        Memory["Memory Struct<br/>Central Repository"]
        BlockStorage["BlockStorage<br/>NoditMap&lt;BasicBlock&gt;"]
        NoditMap["nodit::NoditMap<br/>Interval Tree"]
    end
    
    subgraph "Control Flow Analysis"
        CFG["ControlFlowGraph<br/>petgraph::csr::Csr"]
        Dominators["Dominators<br/>Forward/Backward Analysis"]
        SESE["SingleEntrySingleExit<br/>Region Analysis"]
    end
    
    subgraph "Graph Visualization"
        BlockGraph["BlockGraph Tab"]
        GraphWidget["egui_graphs::Graph<br/>Interactive Display"]
        PetGraphAdapter["petgraph Integration<br/>Node/Edge Mapping"]
    end
    
    subgraph "Enum-based Optimizations"
        EnumMap["enum_map::EnumMap<br/>Fast Lookups"]
        EnumSet["enumset::EnumSet<br/>Bit Operations"]
    end
    
    Memory --> BlockStorage
    BlockStorage --> NoditMap
    BlockStorage --> CFG
    CFG --> Dominators
    Dominators --> SESE
    
    CFG --> BlockGraph
    BlockGraph --> GraphWidget
    GraphWidget --> PetGraphAdapter
    PetGraphAdapter --> CFG
    
    Memory --> EnumMap
    Memory --> EnumSet
```

The `petgraph` crate provides compressed sparse row (CSR) graph representation used by `ControlFlowGraph`, enabling efficient traversal and dominance analysis. The `nodit` crate implements interval trees for `BlockStorage` and `NoditMap`, allowing fast address-based lookups for basic blocks and literals.

Sources: [Cargo.toml:13-14,16-17]()

## Parallel Processing

### Rayon Integration

The `rayon` crate (version 1.10.0, pinned) provides data parallelism capabilities. It's integrated both directly and through `egui`'s parallel rendering feature.

**Parallel Processing Points**

```mermaid
graph LR
    subgraph "Parallel Operations"
        RayonDirect["rayon::par_iter()<br/>Direct Usage"]
        EguiParallel["egui rayon feature<br/>Parallel Rendering"]
        EpaintParallel["epaint::Tessellator<br/>Parallel Tessellation"]
    end
    
    subgraph "Computational Tasks"
        IRAnalysis["IR Analysis<br/>Batch Processing"]
        DominanceCalc["Dominance Calculation<br/>Graph Algorithms"]
        UIRender["UI Rendering<br/>Widget Tessellation"]
    end
    
    RayonDirect --> IRAnalysis
    RayonDirect --> DominanceCalc
    EguiParallel --> EpaintParallel
    EpaintParallel --> UIRender
```

The version is pinned at exactly 1.10.0 to ensure consistent parallel behavior across different build environments.

Sources: [Cargo.toml:18]()

## Utility and Helper Dependencies

### Enum-based Data Structures

The decompiler makes extensive use of enum-based optimizations through `enum-map` and `enumset`:

- **enum-map**: Provides `EnumMap<K, V>` for O(1) lookups using enum variants as keys
- **enumset**: Implements `EnumSet<T>` for space-efficient bit-packed sets of enum values

These are particularly useful for register mappings, instruction classifications, and state tracking throughout the analysis pipeline.

**Version Compatibility Matrix**

```mermaid
graph TB
    subgraph "egui Ecosystem v0.32.1"
        eframe_32["eframe 0.32.1"]
        egui_32["egui 0.32.1"]
        egui_extras_32["egui_extras 0.32.1"]
        emath_32["emath 0.32.1"]
    end
    
    subgraph "Third-party Extensions"
        egui_dock_17["egui_dock 0.17.0"]
        egui_graphs_28["egui_graphs 0.28.0"]
    end
    
    subgraph "Analysis Libraries"
        iced_x86_121["iced-x86 1.21.0"]
        petgraph_08["petgraph 0.8.2"]
        nodit_09["nodit 0.9.2"]
    end
    
    subgraph "Utilities"
        enum_map_27["enum-map 2.7.3"]
        enumset_11["enumset 1.1.10"]
        rayon_110["rayon 1.10.0 (pinned)"]
    end
    
    eframe_32 --> egui_32
    egui_32 --> emath_32
    egui_dock_17 --> egui_32
    egui_graphs_28 --> egui_32
    egui_32 --> rayon_110
```

All GUI components are synchronized to the 0.32.1 version family to ensure compatibility and consistent behavior across the user interface system.

Sources: [Cargo.toml:1-19](), [Cargo.lock:424-439]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [src/test.rs](src/test.rs)

</details>



This document provides comprehensive information for developers working on the Ouroboros decompiler. It covers project structure, development environment setup, debugging configuration, testing infrastructure, and contribution guidelines. 

For information about the runtime architecture and system components, see [Architecture Overview](#3). For details about individual subsystems, see [IR System](#4), [Memory Management System](#5), and [User Interface](#6).

## Development Environment Setup

### Prerequisites

The Ouroboros project is built with Rust and uses the Cargo build system. The following tools are required for development:

- Rust toolchain (latest stable)
- Cargo package manager
- Git version control
- VS Code (recommended) with Rust extensions

### Project Structure

```mermaid
graph TB
    subgraph "Root Directory"
        CARGO["Cargo.toml<br/>Package Configuration"]
        GITIGNORE[".gitignore<br/>VCS Ignore Rules"]
        
        subgraph ".vscode/"
            LAUNCH["launch.json<br/>Debug Configurations"]
        end
        
        subgraph "src/"
            MAIN["main.rs<br/>Application Entry Point"]
            LIB["lib.rs<br/>Library Root"]
            TEST["test.rs<br/>Test Data & Examples"]
            
            subgraph "Core Modules"
                MEMORY["memory.rs<br/>Memory Management"]
                IR["ir/<br/>IR System Modules"]
                UI["ui/<br/>User Interface"]
                APP["app/<br/>Application Logic"]
            end
        end
        
        subgraph "target/"
            DEBUG["debug/<br/>Development Builds"]
            RELEASE["release/<br/>Release Builds"]
        end
    end
    
    CARGO --> DEBUG
    CARGO --> RELEASE
    MAIN --> LIB
    LIB --> MEMORY
    LIB --> IR
    LIB --> UI
    LIB --> APP
    TEST --> MEMORY
    LAUNCH --> DEBUG
```

**Sources:** [.gitignore:1-2](), [.vscode/launch.json:1-45](), [src/test.rs:1-6]()

## Debugging Configuration

The project includes comprehensive VS Code debugging configurations for development workflows. The debug setup supports both executable debugging and unit test debugging.

### Debug Targets

```mermaid
graph LR
    subgraph "VS Code Debug Configurations"
        EXECUTABLE["Debug executable 'bin_ast'<br/>LLDB Debugger"]
        UNITTEST["Debug unit tests in executable 'bin_ast'<br/>LLDB Test Runner"]
    end
    
    subgraph "Cargo Build Process"
        BUILD_BIN["cargo build --bin=bin_ast<br/>Executable Build"]
        BUILD_TEST["cargo test --no-run --bin=bin_ast<br/>Test Build"]
    end
    
    subgraph "Target Filtering"
        FILTER_BIN["name: 'bin_ast'<br/>kind: 'bin'"]
        FILTER_TEST["name: 'bin_ast'<br/>kind: 'bin'"]
    end
    
    EXECUTABLE --> BUILD_BIN
    UNITTEST --> BUILD_TEST
    BUILD_BIN --> FILTER_BIN
    BUILD_TEST --> FILTER_TEST
```

### Debug Configuration Details

The debug configurations use LLDB as the debugging backend and are configured for the `bin_ast` executable target:

| Configuration | Type | Purpose | Cargo Args |
|---------------|------|---------|------------|
| `Debug executable 'bin_ast'` | lldb | Debug main executable | `build --bin=bin_ast --package=bin_ast` |
| `Debug unit tests in executable 'bin_ast'` | lldb | Debug unit tests | `test --no-run --bin=bin_ast --package=bin_ast` |

Both configurations use the workspace root directory as the working directory and support command-line arguments through the `args` array.

**Sources:** [.vscode/launch.json:7-24](), [.vscode/launch.json:25-43]()

## Testing Infrastructure

### Test Data Management

The project maintains a comprehensive test data system centered around the `test` module, which provides standardized binary samples for testing decompilation functionality.

```mermaid
graph TB
    subgraph "Test Data Constants"
        BITNESS["EXAMPLE_CODE_BITNESS: u32<br/>Value: 32"]
        RIP["EXAMPLE_CODE_RIP: u64<br/>Value: 0x4b14b0"]
        CODE["EXAMPLE_CODE: &[u8]<br/>Raw x86 Machine Code"]
    end
    
    subgraph "Test Data Usage"
        LITERAL["LiteralState<br/>Machine Code Storage"]
        DISASM["iced-x86 Disassembler<br/>Instruction Decoding"]
        IR_GEN["IR Generation<br/>lift() Functions"]
        DECOMPILE["Decompilation Pipeline<br/>End-to-End Testing"]
    end
    
    BITNESS --> DISASM
    RIP --> DISASM
    CODE --> LITERAL
    LITERAL --> DISASM
    DISASM --> IR_GEN
    IR_GEN --> DECOMPILE
```

### Test Data Specifications

The `EXAMPLE_CODE` constant contains a 774-byte sequence of x86-32 machine code that serves as the primary test input:

| Constant | Type | Value | Purpose |
|----------|------|-------|---------|
| `EXAMPLE_CODE_BITNESS` | `u32` | `32` | Specifies x86-32 architecture |
| `EXAMPLE_CODE_RIP` | `u64` | `0x4b14b0` | Initial instruction pointer |
| `EXAMPLE_CODE` | `&[u8]` | 774 bytes | Sample machine code for testing |

The test data represents a complete function with complex control flow, including conditional branches, loops, and function calls, making it suitable for testing all aspects of the decompilation pipeline.

**Sources:** [src/test.rs:2-3](), [src/test.rs:4-6]()

## Build System Integration

### Cargo Configuration

The project uses Cargo for dependency management and build orchestration. The build system integrates with multiple external crates for specialized functionality:

```mermaid
graph TB
    subgraph "Build Dependencies"
        CARGO_TOML["Cargo.toml<br/>Package Configuration"]
        
        subgraph "Core Dependencies"
            EGUI["egui<br/>GUI Framework"]
            EFRAME["eframe<br/>Application Framework"]
            ICED_X86["iced-x86<br/>x86 Disassembler"]
            PETGRAPH["petgraph<br/>Graph Data Structures"]
        end
        
        subgraph "Additional Dependencies"
            EGUI_DOCK["egui_dock<br/>Tab Management"]
            EGUI_GRAPHS["egui_graphs<br/>Graph Visualization"]
            EGUI_EXTRAS["egui_extras<br/>Extended Widgets"]
            NODIT["nodit<br/>Interval Trees"]
        end
    end
    
    subgraph "Build Targets"
        BIN_AST["bin_ast<br/>Main Executable"]
        LIB_TARGET["Library Crate<br/>Core Functionality"]
        TEST_TARGET["Test Suite<br/>Unit & Integration Tests"]
    end
    
    CARGO_TOML --> EGUI
    CARGO_TOML --> EFRAME
    CARGO_TOML --> ICED_X86
    CARGO_TOML --> PETGRAPH
    CARGO_TOML --> EGUI_DOCK
    CARGO_TOML --> EGUI_GRAPHS
    CARGO_TOML --> EGUI_EXTRAS
    CARGO_TOML --> NODIT
    
    EGUI --> BIN_AST
    EFRAME --> BIN_AST
    BIN_AST --> LIB_TARGET
    LIB_TARGET --> TEST_TARGET
```

### Build Output Management

The `.gitignore` configuration excludes build artifacts from version control:

- `/target` directory containing all Cargo build outputs
- Debug and release builds
- Intermediate compilation artifacts
- Test executables and dependencies

**Sources:** [.gitignore:1-2]()

## Development Workflow

### Local Development Process

1. **Environment Setup**: Install Rust toolchain and clone the repository
2. **Dependency Resolution**: Run `cargo build` to fetch and compile dependencies
3. **Development**: Use VS Code with the provided debug configurations
4. **Testing**: Execute unit tests using `cargo test` or the debug configuration
5. **Debugging**: Use LLDB integration for step-through debugging

### Code Organization Principles

The codebase follows a modular architecture with clear separation of concerns:

- **Core IR System**: Low-level analysis and representation (`ir/` modules)
- **Memory Management**: Central data repository (`memory.rs`)
- **User Interface**: GUI components and interaction (`ui/` modules)
- **Application Logic**: High-level application coordination (`app/` modules)

### Testing Strategy

Testing focuses on the decompilation pipeline using the provided test data:

1. **Unit Tests**: Individual component functionality
2. **Integration Tests**: End-to-end decompilation workflows  
3. **Debug Testing**: Interactive debugging of complex scenarios
4. **Performance Testing**: Memory usage and processing time validation

**Sources:** [.vscode/launch.json:1-45](), [src/test.rs:1-6]()

## Contributing Guidelines

### Code Standards

- Follow Rust naming conventions and style guidelines
- Use `cargo fmt` for consistent code formatting
- Run `cargo clippy` to identify potential issues
- Ensure all tests pass before submitting changes

### Development Best Practices

- Use the provided test data for consistent testing
- Leverage the VS Code debug configurations for development
- Document complex algorithms and data structures
- Maintain separation between UI and core analysis logic

### Submission Process

1. Create feature branches for new development
2. Use the debug configurations to validate functionality
3. Run the complete test suite to ensure compatibility
4. Submit pull requests with clear descriptions of changes

**Sources:** [.vscode/launch.json:1-45](), [.gitignore:1-2](), [src/test.rs:1-6]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)

</details>



This document provides licensing information for the Ouroboros decompiler project, including the dual-license structure and the terms that govern the use, modification, and distribution of the software.

## Dual License Structure

The Ouroboros project is released under a dual-license arrangement, allowing users to choose between two popular open-source licenses:

- **MIT License** - A permissive license with minimal restrictions
- **Apache License 2.0** - A permissive license with additional patent protections

This dual-licensing approach is common in Rust ecosystem projects and provides maximum flexibility for different use cases and legal requirements.

### License Application Diagram

```mermaid
graph TB
    subgraph "Ouroboros Codebase"
        SRC["Source Code"]
        DOCS["Documentation"]
        BUILD["Build Scripts"]
        TESTS["Test Files"]
    end
    
    subgraph "License Options"
        MIT["MIT License<br/>LICENSE-MIT"]
        APACHE["Apache 2.0<br/>LICENSE-APACHE"]
    end
    
    subgraph "Usage Scenarios"
        PERSONAL["Personal Use"]
        COMMERCIAL["Commercial Use"]
        DERIVATIVE["Derivative Works"]
        DISTRIBUTION["Distribution"]
    end
    
    SRC --> MIT
    SRC --> APACHE
    DOCS --> MIT
    DOCS --> APACHE
    BUILD --> MIT
    BUILD --> APACHE
    TESTS --> MIT
    TESTS --> APACHE
    
    MIT --> PERSONAL
    MIT --> COMMERCIAL
    MIT --> DERIVATIVE
    MIT --> DISTRIBUTION
    
    APACHE --> PERSONAL
    APACHE --> COMMERCIAL
    APACHE --> DERIVATIVE
    APACHE --> DISTRIBUTION
```

Sources: [LICENSE-MIT:1-20](), [LICENSE-APACHE:1-177]()

## MIT License

The MIT License is located in [LICENSE-MIT:1-20]() and provides a simple, permissive licensing approach. Key characteristics include:

- **Minimal Restrictions**: Allows use, modification, and distribution with minimal constraints
- **Attribution Requirement**: Requires inclusion of the copyright notice and license text
- **No Warranty**: Explicitly disclaims warranties and liability

### MIT License Terms Summary

| Permissions | Conditions | Limitations |
|-------------|------------|-------------|
| Commercial use | Include copyright | No liability |
| Distribution | Include license text | No warranty |
| Modification | | |
| Private use | | |

Sources: [LICENSE-MIT:1-20]()

## Apache License 2.0

The Apache License 2.0 is located in [LICENSE-APACHE:1-177]() and provides additional protections and terms beyond the MIT license:

### Key Apache License Features

```mermaid
graph LR
    subgraph "Apache License 2.0 Features"
        PATENT["Patent Grant<br/>Section 3"]
        CONTRIB["Contribution Terms<br/>Section 5"]
        REDISTRIB["Redistribution Rules<br/>Section 4"]
        TRADEMARK["Trademark Restrictions<br/>Section 6"]
        WARRANTY["Warranty Disclaimer<br/>Section 7"]
        LIABILITY["Liability Limitation<br/>Section 8"]
    end
    
    subgraph "Protection Mechanisms"
        DEFENSIVE["Defensive Patent<br/>Termination"]
        NOTICE["NOTICE File<br/>Requirements"]
        MODIFIED["Modified File<br/>Notifications"]
    end
    
    PATENT --> DEFENSIVE
    REDISTRIB --> NOTICE
    REDISTRIB --> MODIFIED
```

Sources: [LICENSE-APACHE:73-87](), [LICENSE-APACHE:89-128](), [LICENSE-APACHE:130-136]()

### Apache License Sections

| Section | Purpose | Key Requirements |
|---------|---------|------------------|
| Copyright License | Grant broad usage rights | Retain copyright notices |
| Patent License | Protection against patent claims | Terminate if patent litigation filed |
| Redistribution | Rules for sharing modified code | Include license, mark changes |
| Contributions | Terms for submitted code | Default to same license terms |

Sources: [LICENSE-APACHE:66-72](), [LICENSE-APACHE:73-87](), [LICENSE-APACHE:89-128](), [LICENSE-APACHE:130-136]()

## License Choice for Users

Users and organizations can choose either license based on their needs:

### When to Choose MIT
- Simpler license terms preferred
- Minimal legal complexity desired
- Standard attribution acceptable

### When to Choose Apache 2.0
- Patent protection important
- Corporate compliance requirements
- Contributing back to project
- Need explicit patent grants

### Contributor License Implications

```mermaid
graph TB
    subgraph "Contribution Process"
        CONTRIB["New Contribution"]
        SUBMIT["Submit to Project"]
    end
    
    subgraph "License Application"
        MIT_TERMS["MIT Terms Apply"]
        APACHE_TERMS["Apache Terms Apply"]
    end
    
    subgraph "Contributor Rights"
        RETAIN["Retain Copyright"]
        GRANT_MIT["Grant MIT Rights"]
        GRANT_APACHE["Grant Apache Rights"]
        PATENT_GRANT["Grant Patent License"]
    end
    
    CONTRIB --> SUBMIT
    SUBMIT --> MIT_TERMS
    SUBMIT --> APACHE_TERMS
    
    MIT_TERMS --> RETAIN
    MIT_TERMS --> GRANT_MIT
    
    APACHE_TERMS --> RETAIN
    APACHE_TERMS --> GRANT_APACHE
    APACHE_TERMS --> PATENT_GRANT
```

Sources: [LICENSE-MIT:3-8](), [LICENSE-APACHE:130-136](), [LICENSE-APACHE:73-87]()

## File Locations

The license files are located at the project root:

- `LICENSE-MIT` - Complete MIT License text
- `LICENSE-APACHE` - Complete Apache License 2.0 text

Both files should be included when redistributing the software, regardless of which license terms you choose to operate under.

## Legal Notice

The software is provided under both licenses simultaneously. Users may choose to operate under either license according to their needs and requirements. This documentation does not constitute legal advice; consult appropriate legal counsel for specific licensing questions.

Sources: [LICENSE-MIT:1-20](), [LICENSE-APACHE:1-177]()