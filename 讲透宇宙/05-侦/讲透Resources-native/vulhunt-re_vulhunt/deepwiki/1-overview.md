<!-- source: DeepWiki mcp.deepwiki.com · repo vulhunt-re/vulhunt · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-btp/Cargo.toml](bias-btp/Cargo.toml)
- [bias-compat-fwhunt/src/group.rs](bias-compat-fwhunt/src/group.rs)
- [bias-core/Cargo.toml](bias-core/Cargo.toml)
- [bias-core/src/cfg/context.rs](bias-core/src/cfg/context.rs)
- [bias-core/src/cfg/guided.rs](bias-core/src/cfg/guided.rs)
- [bias-core/src/cfg/icfg.rs](bias-core/src/cfg/icfg.rs)
- [bias-core/src/cfg/tables.rs](bias-core/src/cfg/tables.rs)
- [bias-core/src/project/mod.rs](bias-core/src/project/mod.rs)
- [bias-core/src/region/mod.rs](bias-core/src/region/mod.rs)
- [bias-lutil/Cargo.toml](bias-lutil/Cargo.toml)
- [bias-tutil/Cargo.toml](bias-tutil/Cargo.toml)
- [bias-vulhunt-mcp/Cargo.toml](bias-vulhunt-mcp/Cargo.toml)
- [bias/Cargo.toml](bias/Cargo.toml)

</details>



## Purpose and Scope

VulHunt is a comprehensive binary analysis and vulnerability detection platform designed to analyze compiled binaries across multiple architectures and file formats. The system combines static analysis, decompilation, dataflow analysis, and pattern matching to identify security vulnerabilities in firmware and executable code.

This document provides a high-level overview of the VulHunt system architecture, its major components, and how data flows through the analysis pipeline. For detailed information about specific subsystems, see:
- Binary loading mechanisms: [Package Loaders and Sources](#3.1)
- Ghidra decompiler integration: [Ghidra Decompiler Engine](#4)
- Control flow analysis: [Project and ICFG Construction](#5.1)
- Vulnerability detection: [VulHunt Platform](#6)
- BTP integration: [BTP Client and API](#6.1)

**Sources:** [bias-core/Cargo.toml:1-105](), [bias/Cargo.toml:1-82](), [bias-vulhunt-mcp/Cargo.toml:1-43]()

---

## System Architecture

VulHunt implements a **three-tier layered architecture** that separates concerns between low-level binary analysis, high-level application orchestration, and vulnerability detection:

```mermaid
graph TB
    subgraph "Layer 3: Vulnerability Detection"
        VulHuntEngine["bias-vulhunt-engine<br/>Pattern Matching & Rule Engine"]
        VulHuntMCP["bias-vulhunt-mcp<br/>MCP Server (Lua Orchestration)"]
        BTPClient["bias-btp<br/>BTP Client (OCI/Registry)"]
    end
    
    subgraph "Layer 2: Analysis Application"
        BiasApp["bias<br/>Pipeline & Artefacts"]
        Loaders["BA2Loader<br/>ComponentSource<br/>EFIFirmwareLoader"]
        Platforms["Platform Providers<br/>EFI, POSIX, Windows"]
    end
    
    subgraph "Layer 1: Core Analysis Foundation"
        BiasCore["bias-core<br/>Project, ICFG, Analyses"]
        GhidraEngine["Ghidra Decompiler<br/>C++ Engine (libdecomp)"]
        LifterArch["Lifter & Arch<br/>x86, ARM, AARCH64"]
    end
    
    VulHuntEngine --> BiasApp
    VulHuntMCP --> VulHuntEngine
    BTPClient --> VulHuntMCP
    
    BiasApp --> Loaders
    BiasApp --> Platforms
    
    Loaders --> BiasCore
    Platforms --> BiasCore
    
    BiasCore --> GhidraEngine
    BiasCore --> LifterArch
    
    style VulHuntEngine fill:#f9f9f9
    style BiasCore fill:#f9f9f9
    style GhidraEngine fill:#f9f9f9
```

**Architecture Overview: VulHunt Layers**

The three layers provide clear separation of responsibilities:

1. **Layer 1 (bias-core)**: Provides foundational binary analysis capabilities including instruction lifting, control flow graph construction, dataflow analysis, and decompilation via Ghidra
2. **Layer 2 (bias)**: Implements high-level abstractions for package processing, component identity, and platform-specific loaders for EFI/UEFI firmware
3. **Layer 3 (vulhunt)**: Provides vulnerability detection through rule matching and integrates with Binarly Transparency Platform for reporting

**Sources:** [bias-core/Cargo.toml:1-25](), [bias/Cargo.toml:1-28](), [bias-vulhunt-mcp/Cargo.toml:1-20]()

---

## Core Components

### Project: The Analysis Container

The `Project` class serves as the central container for all analysis state and results. It maintains the control flow graph, instruction tables, function definitions, memory mappings, and analysis results.

```mermaid
graph LR
    Project["Project<br/>(UUID identifier)"]
    
    subgraph "Core Tables"
        ICFG["ICFG<br/>(StableDiGraph)"]
        InsnTable["InsnTermTable<br/>(Instruction storage)"]
        CodeBlockTable["CodeBlockTable<br/>(Basic blocks)"]
        FunctionTable["FunctionTable<br/>(Function definitions)"]
    end
    
    subgraph "Memory & Types"
        Memory["Memory<br/>(IntervalMap of Regions)"]
        DataTypeDB["DataTypeDB<br/>(Data type recovery)"]
        TypeDB["TypeDB<br/>(C type definitions)"]
    end
    
    subgraph "Analysis Infrastructure"
        Lifter["Lifter<br/>(Architecture-specific)"]
        AnalysisManager["AnalysisManager<br/>(Plugin system)"]
        SymbolTable["SymbolTable<br/>(Named symbols)"]
    end
    
    Project --> ICFG
    Project --> InsnTable
    Project --> CodeBlockTable
    Project --> FunctionTable
    Project --> Memory
    Project --> DataTypeDB
    Project --> TypeDB
    Project --> Lifter
    Project --> AnalysisManager
    Project --> SymbolTable
```

**Component Diagram: Project Structure**

The `Project` struct (defined in [bias-core/src/project/mod.rs:53-70]()) aggregates all analysis state. Key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `icfg` | `ICFG` | Interprocedural control flow graph (nodes = basic blocks, edges = flow types) |
| `itable` | `InsnTermTable` | Storage for all disassembled and lifted instructions |
| `cbtable` | `CodeBlockTable` | Basic block definitions with instruction ranges |
| `ftable` | `FunctionTable` | Function boundaries and properties |
| `memory` | `Memory` | Memory region mappings (segments, permissions, bytes) |
| `lifter` | `Lifter` | Architecture-specific instruction translation to IR |
| `datadb` | `DataTypeDB` | Runtime type inference results |
| `typedb` | `TypeDB` | C type definitions from headers |
| `manager` | `AnalysisManager` | Plugin-based analysis framework |

**Sources:** [bias-core/src/project/mod.rs:53-70](), [bias-core/src/project/mod.rs:176-227]()

---

### ICFG Construction Pipeline

Binary analysis begins by constructing an **Interprocedural Control Flow Graph (ICFG)** that represents the complete program structure. Two builders are available:

```mermaid
graph TB
    Binary["Binary Input<br/>(ELF, PE, UEFI, etc.)"]
    
    subgraph "Guided Mode"
        GuidedS0["GuidedICFGBuilder&lt;S0&gt;<br/>Schedule blocks with context"]
        GuidedS1["GuidedICFGBuilder&lt;S1&gt;<br/>Mark functions & flows"]
        GuidedS2["GuidedICFGBuilder&lt;S2&gt;<br/>Associate blocks to functions"]
        GuidedFinal["Finalized ICFG<br/>(Precise, controlled)"]
    end
    
    subgraph "Automatic Mode"
        ICFGBuilder["ICFGBuilder<br/>Explore segments"]
        LinearSweep["Linear Sweep<br/>(Pattern matching)"]
        TableRecovery["TableRecovery<br/>(Switch resolution)"]
        AutoFinal["Finalized ICFG<br/>(Complete, heuristic)"]
    end
    
    Binary --> GuidedS0
    Binary --> ICFGBuilder
    
    GuidedS0 --> GuidedS1
    GuidedS1 --> GuidedS2
    GuidedS2 --> GuidedFinal
    
    ICFGBuilder --> LinearSweep
    LinearSweep --> TableRecovery
    TableRecovery --> AutoFinal
    
    GuidedFinal --> Project
    AutoFinal --> Project
```

**ICFG Construction Modes**

**Automatic Mode** (`ICFGBuilder` in [bias-core/src/cfg/icfg.rs:374-1592]()):
- Performs **linear sweep** disassembly starting from entry points and code segments
- Uses **pattern matching** to identify function prologues (architecture-specific)
- Applies **TableRecovery** ([bias-core/src/cfg/tables.rs:88-860]()) to resolve indirect jumps via switch table analysis
- Suitable for complete binaries with standard calling conventions

**Guided Mode** (`GuidedICFGBuilder` in [bias-core/src/cfg/guided.rs:266-681]()):
- **Stage 0** (`S0`): Schedule specific address ranges with optional context updates
- **Stage 1** (`S1`): Mark known function entry points and block boundaries
- **Stage 2** (`S2`): Force block-to-function associations and mark control flow edges
- Suitable for firmware or partial binaries where entry points are known

**Sources:** [bias-core/src/cfg/icfg.rs:374-651](), [bias-core/src/cfg/guided.rs:266-681](), [bias-core/src/cfg/tables.rs:88-103]()

---

### Memory Model

The `Memory` subsystem provides unified access to binary segments with precise bounds checking and endianness handling:

```mermaid
graph LR
    Memory["Memory<br/>(IntervalMap&lt;Address, Region&gt;)"]
    
    Region1["Region: .text<br/>code=true<br/>read_only=true<br/>endian=LE"]
    Region2["Region: .data<br/>code=false<br/>read_only=false<br/>endian=LE"]
    Region3["Region: extern<br/>external=true"]
    
    Memory --> Region1
    Memory --> Region2
    Memory --> Region3
    
    Region1 --> Bytes1["Vec&lt;u8&gt;<br/>(instruction bytes)"]
    Region2 --> Bytes2["Vec&lt;u8&gt;<br/>(initialized data)"]
    Region3 --> Bytes3["Vec&lt;u8&gt;<br/>(stub mappings)"]
```

**Memory Organization**

The `Memory` struct ([bias-core/src/region/mod.rs:350-573]()) uses an `IntervalMap` to efficiently map address ranges to `Region` objects. Each `Region` ([bias-core/src/region/mod.rs:21-347]()) contains:

- **Address range**: Start and end addresses for the segment
- **Byte array**: Raw bytes from the binary file
- **Properties**: Code segment, read-only, external, endianness
- **I/O operations**: `read_value()`, `write_value()`, `read_pointer()` with endian-aware byte casting

**Sources:** [bias-core/src/region/mod.rs:350-573](), [bias-core/src/region/mod.rs:21-347]()

---

## Analysis Data Flow

The complete analysis pipeline transforms raw binary bytes through multiple stages to produce structured findings:

```mermaid
graph TB
    Input["Binary Files<br/>(raw bytes)"]
    
    subgraph "Stage 1: Loading"
        LoadedBinary["LoadedBinary trait<br/>(regions, entry, functions)"]
        Memory["Memory<br/>(mapped segments)"]
    end
    
    subgraph "Stage 2: Disassembly"
        IRBuilderArena["IRBuilderArena<br/>(temporary IR storage)"]
        InsnInfo["InsnInfo<br/>(lifted instructions)"]
        InsnTermTable["InsnTermTable<br/>(persistent storage)"]
    end
    
    subgraph "Stage 3: Control Flow"
        BlockInfo["BlockInfo<br/>(basic block construction)"]
        ICFGConstruction["ICFG Construction<br/>(graph building)"]
        TableRecovery["TableRecovery<br/>(switch resolution)"]
    end
    
    subgraph "Stage 4: Function Recovery"
        FunctionBuilder["FunctionBuilder<br/>(entry strategy)"]
        FunctionTable["FunctionTable<br/>(boundaries & properties)"]
    end
    
    subgraph "Stage 5: Advanced Analysis"
        DataflowAnalysis["Dataflow Analyses<br/>(reaching defs, liveness)"]
        TypeRecovery["Type Recovery<br/>(union resolution)"]
        Decompilation["Ghidra Decompiler<br/>(C code generation)"]
    end
    
    subgraph "Stage 6: Vulnerability Detection"
        VulHuntEngine["VulHunt Engine<br/>(pattern matching)"]
        Findings["Findings<br/>(vulnerability reports)"]
    end
    
    Input --> LoadedBinary
    LoadedBinary --> Memory
    
    Memory --> IRBuilderArena
    IRBuilderArena --> InsnInfo
    InsnInfo --> InsnTermTable
    
    InsnTermTable --> BlockInfo
    BlockInfo --> ICFGConstruction
    ICFGConstruction --> TableRecovery
    
    TableRecovery --> FunctionBuilder
    FunctionBuilder --> FunctionTable
    
    FunctionTable --> DataflowAnalysis
    FunctionTable --> TypeRecovery
    FunctionTable --> Decompilation
    
    DataflowAnalysis --> VulHuntEngine
    TypeRecovery --> VulHuntEngine
    Decompilation --> VulHuntEngine
    
    VulHuntEngine --> Findings
```

**Analysis Pipeline Stages**

Each stage builds upon the previous to produce increasingly sophisticated representations:

1. **Loading**: Parse binary format and map segments into `Memory` regions
2. **Disassembly**: Decode machine instructions and lift to architecture-independent IR
3. **Control Flow**: Identify basic blocks, construct ICFG, resolve indirect branches
4. **Function Recovery**: Determine function boundaries using calling conventions and flow analysis
5. **Advanced Analysis**: Perform dataflow analysis, type inference, and decompilation
6. **Vulnerability Detection**: Apply rule patterns to decompiled code and analysis results

**Sources:** [bias-core/src/cfg/icfg.rs:573-651](), [bias-core/src/cfg/guided.rs:266-295](), [bias-core/src/project/mod.rs:176-227]()

---

## Component Interaction Example

To illustrate how components interact, consider the process of analyzing a UEFI firmware image:

```mermaid
sequenceDiagram
    participant User
    participant EFIFirmwareLoader
    participant Project
    participant ICFGBuilder
    participant Lifter
    participant GhidraDecompiler
    participant VulHuntEngine
    participant BTPClient
    
    User->>EFIFirmwareLoader: load firmware.bin
    EFIFirmwareLoader->>EFIFirmwareLoader: extract PE/TE components
    EFIFirmwareLoader->>Project: new_with(binary, lifter, config)
    
    Project->>ICFGBuilder: build_with(project, binary, config)
    ICFGBuilder->>Lifter: disassemble instructions
    Lifter->>ICFGBuilder: InsnInfo objects
    ICFGBuilder->>ICFGBuilder: construct blocks & functions
    ICFGBuilder->>Project: populate ICFG, tables
    
    User->>Project: analyse()
    Project->>Project: run dataflow analyses
    
    User->>GhidraDecompiler: decompile_function(addr)
    GhidraDecompiler->>Project: read IR from ICFG
    GhidraDecompiler->>GhidraDecompiler: SSA transformation
    GhidraDecompiler->>GhidraDecompiler: type inference
    GhidraDecompiler->>User: C code listing
    
    User->>VulHuntEngine: apply_rules(project, ruleset)
    VulHuntEngine->>Project: query functions & code
    VulHuntEngine->>VulHuntEngine: pattern matching
    VulHuntEngine->>User: vulnerability findings
    
    User->>BTPClient: upload findings
    BTPClient->>BTPClient: create product/image
    BTPClient->>BTPClient: create scan
    BTPClient->>User: scan ID & results
```

**Typical Analysis Workflow**

This sequence demonstrates the typical flow through major system components for a complete analysis:

1. **Load**: Platform-specific loader extracts components from firmware
2. **Construct**: `ICFGBuilder` performs disassembly and builds control flow
3. **Analyze**: Execute registered dataflow analyses on the constructed graph
4. **Decompile**: Ghidra engine converts IR to readable C code
5. **Detect**: VulHunt engine applies vulnerability detection rules
6. **Report**: BTP client uploads findings to cloud platform

**Sources:** [bias-core/src/cfg/icfg.rs:573-651](), [bias-core/src/project/mod.rs:484-490]()

---

## Key Abstractions

### ProjectContext

Analysis components receive references to project state through `ProjectContext` ([bias-core/src/project/mod.rs:72-124]()), which provides immutable access to all tables and subsystems. This enables safe concurrent read access across analysis passes.

```rust
pub struct ProjectContext<'a, P: InsnTable + 'a = InsnTermTable> {
    pub lifter: &'a Lifter,
    pub icfg: &'a ICFG,
    pub datadb: &'a DataTypeDB,
    pub itable: &'a P,
    pub cbtable: &'a CodeBlockTable,
    pub ftable: &'a FunctionTable,
    // ... additional fields
}
```

### FlowKind

Edge types in the ICFG are represented by `FlowKind` ([bias-core/src/cfg/flow.rs]()), which precisely captures different control flow semantics:

- `Fall`: Sequential fallthrough to next instruction
- `Branch`: Conditional or unconditional jump
- `Call` / `ICall`: Direct or indirect function call
- `Return`: Return from function
- `SwitchBranch` / `SwitchCall`: Computed jump via switch table
- `TailCallBranch`: Tail call optimization

### LoadedBinary Trait

All binary loaders implement `LoadedBinary` ([bias-core/src/loader/mod.rs]()), providing uniform access to:
- `entry_point()`: Program entry address
- `for_each_region()`: Iterate memory segments
- `for_each_function()`: Enumerate known functions (from symbols/exports)

**Sources:** [bias-core/src/project/mod.rs:72-124](), [bias-core/src/cfg/icfg.rs:23-24]()

---

## Integration Points

### MCP Server

The `bias-vulhunt-mcp` server ([bias-vulhunt-mcp/Cargo.toml:1-43]()) implements the Model Context Protocol, exposing analysis capabilities to AI agents and external tools. It provides:

- **Lua scripting**: Custom analysis workflows via `mlua` integration
- **Async streaming**: Efficient processing of large firmware packages
- **Component filtering**: `PipelineAnalysisGroups` for selective analysis
- **Rule management**: Load and apply VulHunt rule packs

### BTP Client

The `bias-btp` library ([bias-btp/Cargo.toml:1-46]()) integrates with Binarly Transparency Platform:

- **Product management**: Create and list firmware products
- **Image upload**: Store firmware images with metadata
- **Scan orchestration**: Create scans, poll status, retrieve findings
- **OCI registry**: Push/pull VulHunt rule packs as OCI artifacts

**Sources:** [bias-vulhunt-mcp/Cargo.toml:1-43](), [bias-btp/Cargo.toml:1-46]()

---

## Technology Stack

| Layer | Technologies |
|-------|-------------|
| **Analysis Core** | Rust, C++ (Ghidra), Bison parsers, Sleigh specifications |
| **IR & Lifting** | Custom P-code IR, architecture plugins (x86, ARM, AArch64, eBPF) |
| **Graph Libraries** | `petgraph` (StableDiGraph), `iset` (IntervalMap/IntervalSet) |
| **Serialization** | `serde`, `bincode`, `postcard`, `rmp-serde` (MessagePack) |
| **Decompilation** | Ghidra decompiler engine (SSA, type inference, C emission) |
| **Async Runtime** | `tokio` for async I/O and streaming |
| **Scripting** | Lua via `mlua` for extensibility |
| **Cloud Integration** | OCI client, reqwest HTTP client, tar/gzip streaming |

**Sources:** [bias-core/Cargo.toml:26-94](), [bias/Cargo.toml:22-71](), [bias-vulhunt-mcp/Cargo.toml:25-39]()

---

## Development Structure

The codebase is organized into multiple Cargo workspace members:

```
vulhunt/
├── bias-core/          # Foundation: ICFG, analyses, decompiler
├── bias/               # Application: pipeline, artefacts, loaders
├── bias-vulhunt-engine/    # Vulnerability detection rules
├── bias-vulhunt-mcp/       # MCP server for orchestration
├── bias-btp/               # BTP platform client
├── bias-loader-uefi/       # UEFI/EFI firmware parsing
├── bias-loader-bndb/       # Binary Ninja database support (optional)
├── bias-compat-flirt/      # FLIRT signature matching
├── bias-compat-fwhunt/     # FwHunt rule compatibility
├── bias-lutil/             # Loader utility CLI
├── bias-tutil/             # Type database utility CLI
└── ... additional utilities and loaders
```

Each crate has clearly defined responsibilities and minimal cross-dependencies, enabling modular development and deployment.

**Sources:** [bias-core/Cargo.toml:1-5](), [bias/Cargo.toml:1-5](), [bias-vulhunt-mcp/Cargo.toml:1-5]()

---

