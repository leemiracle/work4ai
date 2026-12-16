<!-- source: DeepWiki mcp.deepwiki.com · repo GaloisInc/grease · page 3 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/builtins.md](doc/builtins.md)
- [doc/io.md](doc/io.md)
- [doc/overrides.md](doc/overrides.md)
- [doc/scripts/get-overrides.sh](doc/scripts/get-overrides.sh)
- [doc/usage.md](doc/usage.md)
- [grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl](grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl)
- [grease/src/Grease/MustFail.hs](grease/src/Grease/MustFail.hs)
- [grease/src/Grease/Refine/Diagnostic.hs](grease/src/Grease/Refine/Diagnostic.hs)

</details>



This page provides a comprehensive guide for using GREASE effectively, covering all major features and use cases. It explains the core concepts, typical workflows, and how different components work together to perform automated binary analysis and symbolic execution.

For basic installation and quick start instructions, see [Getting Started](#2). For detailed technical architecture information, see [Architecture](#4). For development and contribution guidelines, see [Development](#5).

## Purpose and Scope

This guide covers the complete user experience of GREASE, from input specification through analysis results. It explains how to:

- Configure and run analysis on binaries and LLVM programs
- Specify function entrypoints and analysis parameters  
- Provide custom function models through overrides
- Work with symbolic I/O and filesystem modeling
- Understand and influence the refinement process
- Use GREASE through different interfaces (CLI, Ghidra)

## Core User Workflow

GREASE follows a general analysis workflow that applies regardless of input format or interface used:

### GREASE Analysis Pipeline

```mermaid
flowchart TD
    Input["Input Program<br/>(Binary/LLVM)"]
    Config["Analysis Configuration<br/>• Entrypoints<br/>• Path Strategy<br/>• Overrides"]
    Engine["GREASE Analysis Engine<br/>grease-cli"]
    
    subgraph "Analysis Process"
        Parse["Program Parsing<br/>• ELF/LLVM Detection<br/>• CFG Generation"]
        Setup["Initial Setup<br/>• Argument Shapes<br/>• Memory Layout"]
        Execute["Symbolic Execution<br/>• Crucible Simulator<br/>• Path Exploration"]
        Refine["Refinement Loop<br/>• Error Analysis<br/>• Heuristic Application"]
    end
    
    Results["Analysis Results<br/>• Bug Reports<br/>• Verification Results<br/>• Diagnostics"]
    
    Input --> Engine
    Config --> Engine
    Engine --> Parse
    Parse --> Setup
    Setup --> Execute
    Execute --> Refine
    Refine --> Execute
    Refine --> Results
    
    Execute --> Results
```

Sources: [doc/usage.md:1-85](), [grease/src/Grease/Refine/Diagnostic.hs:1-184]()

### Input Types and Detection

GREASE automatically detects input formats and architectures based on file extensions and headers:

| File Type | Extension | Architecture | Processing Method |
|-----------|-----------|--------------|-------------------|
| ELF Binary | `.elf` | Auto-detected | Macaw disassembly |
| LLVM Bitcode | `.bc` | LLVM | LLVM analysis |
| ARM Binary | `.armv7l.elf` | AArch32 | Macaw ARM |
| PowerPC Binary | `.ppc32.elf`, `.ppc64.elf` | PPC32/64 | Macaw PPC |
| x86 Binary | `.x64.elf` | x86_64 | Macaw x86 |
| Crucible CFG | `.*.cbl` | Various | Direct simulation |

Sources: [doc/usage.md:43-64]()

## Analysis Configuration

### Entrypoint Specification

Users must specify which functions to analyze using these CLI options:

```mermaid
graph TB
    EntryOptions["Entrypoint Options"]
    
    Symbol["--symbol<br/>Function by name"]
    Address["--address<br/>Function by address"] 
    CoreDump["--core-dump<br/>From crash location"]
    Startup["--*-startup-override<br/>With custom setup"]
    
    EntryOptions --> Symbol
    EntryOptions --> Address  
    EntryOptions --> CoreDump
    EntryOptions --> Startup
    
    Symbol --> SymExample["--symbol main"]
    Address --> AddrExample["--address 0x401000"]
    CoreDump --> CoreExample["--core-dump crash.core"]
    Startup --> StartupExample["--symbol-startup-override<br/>main:setup.cbl"]
```

Sources: [doc/usage.md:32-42](), [doc/overrides.md:213-286]()

### Path Exploration Strategies

GREASE supports different approaches to handling control flow branching:

- **SSE (Static Symbolic Execution)**: Merges paths at join points (default)
- **DFS (Depth-First Search)**: Explores each path independently

The strategy is controlled via `--path-strategy` and affects memory usage and analysis completeness.

Sources: [doc/usage.md:74-82](), [grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl:16-24]()

## Function Override System

### Override Architecture

```mermaid
graph TB
    subgraph "Override Sources"
        BuiltIn["Built-in Overrides<br/>• libc functions<br/>• LLVM intrinsics"]
        UserSExp["User S-Expression<br/>• Custom models<br/>• *.cbl files"]
        YAMLAddr["YAML Address<br/>• Address-based<br/>• Stripped binaries"]
    end
    
    subgraph "Override Resolution"
        Lookup["Function Lookup<br/>• Symbol resolution<br/>• Address matching"]
        Precedence["Precedence Rules<br/>1. YAML address<br/>2. User S-expr<br/>3. Built-in"]
        Dispatch["Override Dispatch<br/>• Crucible execution<br/>• State updates"]
    end
    
    subgraph "Execution Context"
        Simulator["Crucible Simulator"]
        Memory["Memory Model"]
        Registers["Register State"]
    end
    
    BuiltIn --> Lookup
    UserSExp --> Lookup
    YAMLAddr --> Lookup
    
    Lookup --> Precedence
    Precedence --> Dispatch
    
    Dispatch --> Simulator
    Simulator --> Memory
    Simulator --> Registers
```

Sources: [doc/overrides.md:1-287](), [doc/builtins.md:1-268]()

### Built-in Override Categories

GREASE provides extensive built-in function models:

| Category | Examples | Purpose |
|----------|----------|---------|
| Memory Management | `malloc`, `free`, `calloc` | Heap operations |
| String Operations | `strlen`, `memcpy`, `memset` | Buffer manipulation |
| I/O Operations | `printf`, `read`, `write` | Input/output |
| Math Functions | `sin`, `cos`, `sqrt`, `pow` | Mathematical operations |
| LLVM Intrinsics | `llvm.memcpy.*`, `llvm.lifetime.*` | Compiler intrinsics |

Sources: [doc/builtins.md:19-202]()

## Refinement Process

### Refinement Loop Architecture

```mermaid
flowchart TD
    Start["Initial Analysis<br/>• Default preconditions<br/>• Minimal shapes"]
    
    subgraph "Refinement Cycle"
        Exec["Symbolic Execution<br/>• Path exploration<br/>• Goal collection"]
        Check["Goal Analysis<br/>• Safety predicates<br/>• Memory errors"]
        
        Success{"All Goals<br/>Passed?"}
        
        HeuristicMatch["Heuristic Matching<br/>• Error classification<br/>• Shape updates"]
        ShapeRefine["Shape Refinement<br/>• Grow allocations<br/>• Initialize memory"]
        
        MaxIter{"Max Iterations<br/>Exceeded?"}
    end
    
    Complete["Analysis Complete<br/>• Final results<br/>• Bug reports"]
    Timeout["Analysis Timeout<br/>• Partial results<br/>• Diagnostics"]
    
    Start --> Exec
    Exec --> Check
    Check --> Success
    
    Success -->|Yes| Complete
    Success -->|No| HeuristicMatch
    
    HeuristicMatch --> ShapeRefine
    ShapeRefine --> MaxIter
    
    MaxIter -->|No| Exec
    MaxIter -->|Yes| Timeout
```

Sources: [grease/src/Grease/Refine/Diagnostic.hs:33-92](), [doc/usage.md:1-85]()

### Diagnostic Information

The refinement process provides detailed diagnostic information through the `Grease.Refine.Diagnostic` module:

| Diagnostic Type | Purpose | Severity |
|-----------------|---------|----------|
| `RefinementUsingPrecondition` | Shows current analysis setup | Debug |
| `SolverGoalFailed` | Reports safety violations | Debug |
| `RefinementLoopRetrying` | Indicates refinement progress | Debug |
| `RefinementFinalPrecondition` | Shows discovered preconditions | Debug |
| `RefinementLoopMaximumIterationsExceeded` | Timeout notification | Info |

Sources: [grease/src/Grease/Refine/Diagnostic.hs:33-184]()

## Memory and Shape Modeling

### Shape System Overview

GREASE uses a sophisticated shape system to model memory layouts and pointer relationships:

```mermaid
graph TB
    subgraph "Shape Input Sources"
        JSON["JSON Shape Files<br/>• User-defined layouts"]
        DWARF["DWARF Debug Info<br/>• Type information"]  
        CLI["CLI Simple Shapes<br/>• Basic allocations"]
        Default["Default Minimal<br/>• Refinement-driven"]
    end
    
    subgraph "Core Shape Types"
        Shape["Shape ext tag t<br/>• Core abstraction"]
        PtrShape["PtrShape<br/>• Pointer layouts"]
        MemShape["MemShape<br/>• Memory segments"]
        ArgShapes["ArgShapes<br/>• Function arguments"]
    end
    
    subgraph "Shape Operations"
        Parse["Shape Parsing<br/>• JSON → Objects"]
        Setup["Memory Setup<br/>• Symbolic state"]
        Concretize["Concretization<br/>• Values → Memory"]
        Refine["Shape Refinement<br/>• Growth/initialization"]
    end
    
    JSON --> Parse
    DWARF --> Parse
    CLI --> Shape
    Default --> Shape
    
    Parse --> Shape
    Shape --> PtrShape
    Shape --> MemShape
    Shape --> ArgShapes
    
    Shape --> Setup
    Shape --> Concretize
    ArgShapes --> Refine
```

Sources: [grease/src/Grease/Refine/Diagnostic.hs:52-78]()

## User Interfaces

### Command Line Interface

The primary interface is the `grease` CLI tool with comprehensive options:

```bash
# Basic analysis
grease binary.elf

# Specific entrypoint with overrides
grease --symbol main --overrides custom.llvm.cbl program.bc

# Raw binary analysis
grease --raw-binary --load-base 0x10000 --address 0x10100 firmware.bin

# Symbolic I/O with filesystem
grease --fs-root /path/to/symbolic/fs --sym-stdin 100 program.elf
```

Sources: [doc/usage.md:27-85]()

### Integration Points

GREASE provides multiple integration options:

| Interface | Use Case | Input Method |
|-----------|----------|--------------|
| Docker Container | Isolated execution | `docker run grease:latest` |
| Ghidra Plugin | Interactive analysis | GUI integration |
| CLI Tool | Automated workflows | Command line |
| Batch Processing | Large-scale analysis | Scripted execution |

Sources: [doc/usage.md:6-24](), [doc/SUMMARY.md:10-11]()

## Symbolic I/O and External Modeling

### I/O Override System

GREASE models external interactions through built-in I/O overrides:

```mermaid
graph LR
    subgraph "Standard Streams"
        stdin["stdin (fd 0)<br/>• Symbolic bytes<br/>• --sym-stdin N"]
        stdout["stdout (fd 1)<br/>• Output capture"]
        stderr["stderr (fd 2)<br/>• Error output"]
    end
    
    subgraph "File Operations" 
        open["open()<br/>• File descriptors"]
        read["read()<br/>• Symbolic content"]
        write["write()<br/>• Output tracking"]
        close["close()<br/>• Resource cleanup"]
    end
    
    subgraph "Filesystem Model"
        SymFS["Symbolic Filesystem<br/>• --fs-root path<br/>• Crucible SymIO"]
    end
    
    stdin --> read
    open --> read
    read --> SymFS
    write --> stdout
    write --> stderr
    write --> SymFS
```

Sources: [doc/io.md:1-33](), [doc/builtins.md:242-245]()

This user guide provides the foundation for understanding GREASE's capabilities. For detailed information on specific topics, refer to the specialized subsection pages linked at the beginning of this document.

---

