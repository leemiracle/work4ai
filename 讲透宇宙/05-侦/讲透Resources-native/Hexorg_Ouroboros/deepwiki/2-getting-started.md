<!-- source: DeepWiki mcp.deepwiki.com · repo Hexorg/Ouroboros · page 2 Getting Started · fetched 2026-11-16 -->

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

