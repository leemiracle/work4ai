<!-- source: DeepWiki mcp.deepwiki.com · repo Hexorg/Ouroboros · page 1 Overview · fetched 2026-11-16 -->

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

