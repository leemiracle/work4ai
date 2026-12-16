# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-btp/Cargo.toml](bias-btp/Cargo.toml)
- [bias-compat-fwhunt/src/group.rs](bias-compat-fwhunt/src/group.rs)
- [bias-core/Cargo.toml](bias-core/Cargo.toml)
- [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc](bias-core/cxx/decompiler/ghidra/decompile/emulate.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh](bias-core/cxx/decompiler/ghidra/decompile/emulate.hh)
- [bias-core/cxx/decompiler/ghidra/decompile/flow.cc](bias-core/cxx/decompiler/ghidra/decompile/flow.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/translate.cc](bias-core/cxx/decompiler/ghidra/decompile/translate.cc)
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



This document describes the overall architectural design of the VulHunt binary analysis and vulnerability detection platform. It covers the layered structure consisting of `bias-core`, `bias`, and `vulhunt` components, their relationships, and how data flows between subsystems. For details on specific subsystems, see [Binary Loading and Packaging](#3), [Ghidra Decompiler Engine](#4), [Rust Analysis Framework](#5), and [VulHunt Platform](#6).

## Architectural Overview

The VulHunt system implements a three-layer architecture where each layer builds upon the previous:

1. **Foundation Layer** (`bias-core`): Core analysis infrastructure including binary loading, decompilation, and control-flow recovery
2. **Application Layer** (`bias`): Analysis orchestration, artefact generation, and platform-specific support
3. **Domain Layer** (`vulhunt`): Vulnerability detection rules, pattern matching, and BTP platform integration

```mermaid
graph TB
    subgraph "Input Sources"
        BIN["Binary Files<br/>(ELF, PE, UEFI)"]
        BNDB["Binary Ninja DBs<br/>(.bndb)"]
        BA2["BA2 Archives<br/>(.ba2)"]
        FW["Firmware Images"]
    end
    
    subgraph "Layer 1: bias-core"
        LOADER["Loader<br/>bias-core/src/loader"]
        LIFTER["Lifter<br/>bias-core/src/lifter"]
        GHIDRA["Ghidra Decompiler<br/>bias-core/cxx/decompiler"]
        PROJECT["Project<br/>bias-core/src/project"]
        MEMORY["Memory/Region<br/>bias-core/src/region"]
        ICFG["ICFG<br/>bias-core/src/cfg/icfg.rs"]
        ANALYSES["Analyses<br/>bias-core/src/analyses"]
    end
    
    subgraph "Layer 2: bias"
        PIPELINE["Analysis Pipeline<br/>bias/src/pipeline"]
        ARTEFACTS["Artefact System<br/>bias/src/artefacts"]
        PLATFORMS["Platform Providers<br/>bias/src/platforms"]
        PACKAGES["Package Handling<br/>bias/src/package"]
    end
    
    subgraph "Layer 3: VulHunt"
        ENGINE["VulHunt Engine<br/>bias-vulhunt-engine"]
        MCP["MCP Server<br/>bias-vulhunt-mcp"]
        BTP["BTP Client<br/>bias-btp"]
    end
    
    subgraph "Output"
        REPORTS["Analysis Reports"]
        BA2OUT["BA2 Archives"]
        REGISTRY["OCI Registry"]
    end
    
    BIN --> LOADER
    BNDB --> LOADER
    BA2 --> PACKAGES
    FW --> PLATFORMS
    
    LOADER --> LIFTER
    LOADER --> MEMORY
    LIFTER --> GHIDRA
    GHIDRA --> PROJECT
    MEMORY --> PROJECT
    PROJECT --> ICFG
    ICFG --> ANALYSES
    
    ANALYSES --> PIPELINE
    PROJECT --> PIPELINE
    
    PIPELINE --> ARTEFACTS
    PLATFORMS --> PIPELINE
    
    ARTEFACTS --> ENGINE
    PIPELINE --> ENGINE
    
    ENGINE --> MCP
    MCP --> BTP
    
    ENGINE --> REPORTS
    ARTEFACTS --> BA2OUT
    BTP --> REGISTRY
```

**Sources:** [bias-core/Cargo.toml:1-105](), [bias/Cargo.toml:1-82](), [bias-vulhunt-mcp/Cargo.toml:1-43](), [bias-btp/Cargo.toml:1-46]()

## Foundation Layer: bias-core

The `bias-core` crate provides the foundational infrastructure for binary analysis. Its primary components are organized around the `Project` structure, which serves as the central container for all analysis state.

### Project Structure

```mermaid
graph LR
    PROJECT["Project<br/>bias-core/src/project/mod.rs"]
    
    LIFTER["Lifter<br/>IR translation"]
    ICFG["ICFG<br/>StableDiGraph"]
    ITABLE["InsnTermTable<br/>Instructions"]
    CBTABLE["CodeBlockTable<br/>Basic blocks"]
    FTABLE["FunctionTable<br/>Functions"]
    MEMORY["Memory<br/>Regions"]
    DATADB["DataTypeDB<br/>Data types"]
    TYPEDB["TypeDB<br/>C types"]
    MANAGER["AnalysisManager<br/>Analysis passes"]
    
    PROJECT --> LIFTER
    PROJECT --> ICFG
    PROJECT --> ITABLE
    PROJECT --> CBTABLE
    PROJECT --> FTABLE
    PROJECT --> MEMORY
    PROJECT --> DATADB
    PROJECT --> TYPEDB
    PROJECT --> MANAGER
```

The `Project` struct [bias-core/src/project/mod.rs:54-70]() aggregates all core analysis structures:

| Component | Type | Purpose |
|-----------|------|---------|
| `icfg` | `ICFG` | Interprocedural control-flow graph |
| `itable` | `InsnTermTable` | Machine instruction table |
| `cbtable` | `CodeBlockTable` | Basic block table |
| `ftable` | `FunctionTable` | Function boundary and metadata table |
| `fstable` | `FunctionSummaryTable` | Function summary information |
| `memory` | `Memory` | Memory region management |
| `lifter` | `Lifter` | Instruction lifting to IR |
| `datadb` | `DataTypeDB` | Data type inference database |
| `typedb` | `TypeDB` | C type information |
| `manager` | `AnalysisManager` | Analysis orchestration |

**Sources:** [bias-core/src/project/mod.rs:54-70]()

### Control Flow Graph (ICFG)

The `ICFG` type [bias-core/src/cfg/icfg.rs:53-57]() is a newtype wrapper around `StableDiGraph<CodeBlockId, FlowKind>`, representing the interprocedural control-flow graph where:

- **Nodes**: `CodeBlockId` references to basic blocks in `CodeBlockTable`
- **Edges**: `FlowKind` enum values indicating flow type (branch, fall-through, call, return, etc.)

```mermaid
graph TB
    ICFGBUILDER["ICFGBuilder<br/>bias-core/src/cfg/icfg.rs:374-382"]
    
    STAGE0["Stage 0: Disassembly<br/>processInstruction()"]
    STAGE1["Stage 1: Block Formation<br/>build_blocks()"]
    STAGE2["Stage 2: Edge Creation<br/>connect_blocks()"]
    STAGE3["Stage 3: Function Recovery<br/>recover_functions()"]
    STAGE4["Stage 4: Table Recovery<br/>TableRecovery"]
    
    CONFIG["Configuration<br/>use_loader_hints<br/>resolve_indirects<br/>scan_from_known_entry"]
    
    ICFGBUILDER --> STAGE0
    CONFIG --> ICFGBUILDER
    STAGE0 --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    STAGE3 --> STAGE4
```

The `ICFGBuilder` [bias-core/src/cfg/icfg.rs:374-382]() constructs the ICFG through multiple stages controlled by the `Configuration` struct [bias-core/src/cfg/icfg.rs:461-507]().

**Sources:** [bias-core/src/cfg/icfg.rs:53-372](), [bias-core/src/cfg/icfg.rs:461-507]()

### Memory Model

The memory subsystem uses an `IntervalMap<Address, Region>` structure [bias-core/src/region/mod.rs:350-377]():

```mermaid
graph LR
    MEMORY["Memory<br/>bias-core/src/region/mod.rs"]
    
    REGION1["Region<br/>name: .text<br/>code: true<br/>read_only: true"]
    REGION2["Region<br/>name: .data<br/>code: false<br/>read_only: false"]
    REGION3["Region<br/>name: stack<br/>virtual space"]
    
    MEMORY --> REGION1
    MEMORY --> REGION2
    MEMORY --> REGION3
```

Each `Region` [bias-core/src/region/mod.rs:20-31]() maintains:
- Address range bounds
- Raw byte content
- Endianness configuration
- Access properties (code/data, read-only)
- Optional uninitialized ranges

**Sources:** [bias-core/src/region/mod.rs:20-377]()

### Ghidra Integration

The Ghidra decompiler is integrated via C++ FFI, implementing a multi-stage pipeline from raw bytes to decompiled C code:

```mermaid
graph TB
    INPUT["Machine Code<br/>Raw bytes"]
    
    SLEIGH["Sleigh Decoder<br/>bias-core/cxx/decompiler/ghidra/decompile/sleigh.cc"]
    PCODE["P-code Generation<br/>Funcdata/PcodeOp"]
    SSA["SSA Construction<br/>Varnode/HighVariable"]
    TYPERECOV["Type Recovery<br/>TypeFactory/UnionResolve"]
    DECOMPILE["Decompilation<br/>PrintLanguage/EmitPrettyPrint"]
    
    OUTPUT["C Source Code"]
    
    INPUT --> SLEIGH
    SLEIGH --> PCODE
    PCODE --> SSA
    SSA --> TYPERECOV
    TYPERECOV --> DECOMPILE
    DECOMPILE --> OUTPUT
```

Key Ghidra components:
- `Funcdata`: P-code container for a single function [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc:16-1100]()
- `Varnode`: SSA variable representation in abstract locations
- `PcodeOp`: Individual p-code operation
- `Emulate`: P-code emulator for constant propagation [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc:16-461]()

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc:1-1100](), [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc:1-461](), [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:1-1400]()

## Application Layer: bias

The `bias` crate provides high-level analysis workflows and package handling built on `bias-core` primitives.

### Analysis Pipeline

The analysis pipeline orchestrates multiple analysis passes over components in a package:

```mermaid
graph TB
    LOADER["PackageLoader<br/>BA2/BNDB/Component"]
    QUEUE["PackageItemQueue<br/>Async component streaming"]
    VISITOR["PackageComponentVisitor<br/>Per-component analysis"]
    
    DISASM["Disassembly Generation"]
    DECOMPILE["Decompilation"]
    DATAFLOW["Dataflow Analysis"]
    ARTEFACTS["Artefact Creation"]
    
    LOADER --> QUEUE
    QUEUE --> VISITOR
    VISITOR --> DISASM
    VISITOR --> DECOMPILE
    VISITOR --> DATAFLOW
    DISASM --> ARTEFACTS
    DECOMPILE --> ARTEFACTS
    DATAFLOW --> ARTEFACTS
```

The pipeline processes components asynchronously, enabling parallel analysis of multiple binaries within firmware packages.

**Sources:** [bias/Cargo.toml:1-82]()

### Artefact System

Analysis results are packaged as typed artefacts:

| Artefact Type | Content | Purpose |
|---------------|---------|---------|
| `DisassemblyListing` | Machine instruction text | Human-readable disassembly |
| `IRListing` | P-code instruction text | Intermediate representation |
| `CodeListing` | Decompiled C source | High-level code |
| `RawData` | Binary data | Embedded data blobs |
| `StructuredData` | JSON/YAML | Metadata and annotations |

Artefacts include fingerprinting for content-based identification and support annotation attachment for metadata.

**Sources:** Inferred from architectural diagrams and package structure

### Platform Providers

Platform-specific loaders extract and analyze firmware components:

```mermaid
graph LR
    EFILOADER["EFIFirmwareLoader<br/>UEFI firmware parsing"]
    BA2LOADER["BA2Loader<br/>Archive extraction"]
    COMPLOADER["ComponentSource<br/>Individual binaries"]
    BNDBLOADER["BNDBSource<br/>Binary Ninja import"]
    
    METADATA["BA2ComponentMetadata<br/>Hashes, attributes"]
    
    EFILOADER --> METADATA
    BA2LOADER --> METADATA
    COMPLOADER --> METADATA
    BNDBLOADER --> METADATA
```

Each loader produces `BA2ComponentMetadata` containing:
- Content hashes (SHA-256, SHA-1, MD5)
- File attributes (size, timestamps, permissions)
- Component relationships (dependencies, containment)

**Sources:** Inferred from architectural diagrams and component relationships

## Domain Layer: VulHunt

The VulHunt layer implements vulnerability detection and BTP platform integration.

### VulHunt Engine

The `bias-vulhunt-engine` crate implements pattern matching against analysis results:

```mermaid
graph TB
    RULES["VulHunt Rules<br/>.vh files"]
    MODULES["VulHunt Modules<br/>.vhm files"]
    
    ENGINE["VulHunt Engine<br/>Pattern matching"]
    
    PROJECT["Project<br/>Analysis state"]
    DECOMPILED["Decompiled Code"]
    DATAFLOW["Dataflow Facts"]
    
    FINDINGS["Vulnerability Findings"]
    
    RULES --> ENGINE
    MODULES --> ENGINE
    PROJECT --> ENGINE
    DECOMPILED --> ENGINE
    DATAFLOW --> ENGINE
    
    ENGINE --> FINDINGS
```

The engine matches rules against:
- Decompiled C code patterns (via Weggli integration)
- Control-flow graph structures
- Dataflow analysis results
- Binary characteristics (architecture, compiler, libraries)

**Sources:** [bias-vulhunt-mcp/Cargo.toml:1-43]()

### MCP Server

The `bias-vulhunt-mcp` crate implements a Model Context Protocol server for analysis orchestration:

```mermaid
graph TB
    MCP["MCP Server<br/>bias-vulhunt-mcp"]
    
    LUA["Lua Scripting<br/>mlua integration"]
    GROUPS["PipelineAnalysisGroups<br/>Component filtering"]
    
    PACKAGES["Package Queue<br/>Async processing"]
    COMPONENTS["Component Queue<br/>Filtered items"]
    
    ANALYSIS["Analysis Execution"]
    
    MCP --> LUA
    MCP --> GROUPS
    GROUPS --> PACKAGES
    PACKAGES --> COMPONENTS
    COMPONENTS --> ANALYSIS
```

The MCP server enables:
- Lua-based analysis group configuration [bias-vulhunt-mcp/Cargo.toml:32]()
- Asynchronous package/component streaming
- Distributed analysis across multiple workers
- Rule pack management via OCI registry

**Sources:** [bias-vulhunt-mcp/Cargo.toml:1-43]()

### BTP Client

The `bias-btp` crate provides integration with the Binarly Transparency Platform:

```mermaid
graph LR
    CLIENT["BTPClient<br/>bias-btp"]
    
    PRODUCTS["Product Management<br/>create/list products"]
    IMAGES["Image Upload<br/>Firmware storage"]
    SCANS["Scan Management<br/>create/poll/get scans"]
    FINDINGS["Findings Reports<br/>Vulnerability results"]
    REGISTRY["OCI Registry<br/>Rule pack distribution"]
    
    CLIENT --> PRODUCTS
    CLIENT --> IMAGES
    CLIENT --> SCANS
    CLIENT --> FINDINGS
    CLIENT --> REGISTRY
```

Key BTP operations:
- Product/image lifecycle management [bias-btp/Cargo.toml:22-38]()
- Scan creation and status polling
- Findings retrieval as structured reports
- Rule pack pushing to OCI-compliant registries

**Sources:** [bias-btp/Cargo.toml:1-46]()

## Data Flow Architecture

The complete data flow from binary input to vulnerability findings follows this path:

```mermaid
graph TB
    INPUT["Binary Input"]
    
    LOAD["Load & Parse<br/>Loader::load_file()"]
    LIFT["Instruction Lifting<br/>Lifter::lift()"]
    CFG["CFG Construction<br/>ICFGBuilder::build()"]
    ANALYZE["Analysis Passes<br/>AnalysisManager"]
    DECOMPILE["Decompilation<br/>Ghidra integration"]
    
    ARTEFACT["Artefact Generation"]
    MATCH["Pattern Matching<br/>VulHunt Engine"]
    REPORT["Report Generation"]
    
    BTP["BTP Upload"]
    
    INPUT --> LOAD
    LOAD --> LIFT
    LIFT --> CFG
    CFG --> ANALYZE
    CFG --> DECOMPILE
    ANALYZE --> ARTEFACT
    DECOMPILE --> ARTEFACT
    ARTEFACT --> MATCH
    MATCH --> REPORT
    REPORT --> BTP
```

Each stage transforms the representation:

1. **Load**: Binary bytes → `Memory` regions + metadata
2. **Lift**: Machine code → `InsnTerm` IR statements
3. **CFG**: Instructions → `ICFG` graph structure
4. **Analyze**: Graph → dataflow facts (reaching definitions, liveness, etc.)
5. **Decompile**: P-code → C source text
6. **Artefact**: Analysis results → typed artefact objects
7. **Match**: Artefacts → vulnerability findings
8. **Report**: Findings → structured JSON/BA2 reports

**Sources:** [bias-core/src/project/mod.rs:176-227](), [bias-core/src/cfg/icfg.rs:374-1000]()

## Integration Points

### Rust-C++ Boundary

The Ghidra decompiler integration uses `cxx` for safe FFI [bias-core/Cargo.toml:82]():

```mermaid
graph LR
    RUST["Rust<br/>bias-core/src"]
    
    FFI["CXX Bridge<br/>Safe FFI layer"]
    
    CPP["C++<br/>bias-core/cxx/decompiler"]
    
    RUST -- "cxx::bridge" --> FFI
    FFI --> CPP
```

Key bridged types:
- `Address`: Rust `fugue::ir::Address` ↔ C++ `ghidra::Address`
- `VarnodeData`: Variable location descriptors
- `PcodeOpRaw`: P-code operation structures

**Sources:** [bias-core/Cargo.toml:82](), [bias-core/cxx/decompiler/ghidra/decompile/translate.cc:1-1000]()

### Analysis Extension Points

The `AnalysisManager` [bias-core/src/project/mod.rs:68]() provides an extension mechanism for custom analyses:

```mermaid
graph TB
    MANAGER["AnalysisManager"]
    
    ANALYSIS1["Analysis Trait<br/>Custom analysis pass"]
    ANALYSIS2["AnalysisContext<br/>Shared state access"]
    ANALYSIS3["AnalysisInfo<br/>Metadata & deps"]
    
    MANAGER --> ANALYSIS1
    MANAGER --> ANALYSIS2
    MANAGER --> ANALYSIS3
```

Custom analyses implement the `Analysis` trait with access to:
- Full `Project` state via `AnalysisContext`
- Dependency resolution for analysis ordering
- Result caching and invalidation

**Sources:** [bias-core/src/project/mod.rs:29]()

### Loader Extension

New binary formats are supported via the `Loader` trait:

```mermaid
graph LR
    TRAIT["Loader Trait<br/>load_file()"]
    
    ELF["ELF Loader<br/>goblin integration"]
    PE["PE Loader<br/>goblin integration"]
    UEFI["UEFI Loader<br/>bias-loader-uefi"]
    BNDB["BNDB Loader<br/>bias-loader-bndb"]
    
    TRAIT --> ELF
    TRAIT --> PE
    TRAIT --> UEFI
    TRAIT --> BNDB
```

Each loader produces:
- `Lifter`: Architecture-specific IR translator
- `LoadedBinary`: Memory regions and metadata

**Sources:** [bias-core/Cargo.toml:1-105](), [bias-loader-bndb optional dependency]

This architectural separation enables independent development of analysis infrastructure (`bias-core`), application workflows (`bias`), and domain-specific vulnerability detection (`vulhunt`) while maintaining clear interfaces between layers.

---

# Page: Binary Loading and Packaging

# Binary Loading and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-core/src/loader/efi.rs](bias-core/src/loader/efi.rs)
- [bias-core/src/loader/pe.rs](bias-core/src/loader/pe.rs)
- [bias-core/src/loader/te.rs](bias-core/src/loader/te.rs)
- [bias-loader-bndb/src/source.rs](bias-loader-bndb/src/source.rs)
- [bias/src/loader/meta/efi.rs](bias/src/loader/meta/efi.rs)
- [bias/src/loader/mod.rs](bias/src/loader/mod.rs)
- [bias/src/loader/platform/component.rs](bias/src/loader/platform/component.rs)
- [bias/src/loader/platform/efi.rs](bias/src/loader/platform/efi.rs)
- [bias/src/loader/platform/mod.rs](bias/src/loader/platform/mod.rs)
- [bias/src/pipeline/source.rs](bias/src/pipeline/source.rs)
- [bias/src/platform/efi/mod.rs](bias/src/platform/efi/mod.rs)

</details>



This document describes the binary loading and packaging system in VulHunt, which provides a unified interface for loading, storing, and identifying binary components from various sources. The system centers around the **BA2 archive format**, a compressed package format that stores binaries with rich metadata, and the **component identity system** that enables deduplication and tracking of components across packages.

For details on specific package loaders and streaming implementations, see [Package Loaders and Sources](#3.1). For platform-specific loading (EFI, POSIX, Windows), see [Platform Support](#3.2).

## Overview

The packaging system serves three primary functions:

1. **Standardized Storage**: BA2 archives provide a consistent container format for storing binaries with associated metadata, regardless of their original source (firmware images, individual files, Binary Ninja databases, etc.)

2. **Component Identity**: A deterministic identity system based on content hashing and structural properties enables deduplication and tracking of components across packages

3. **Lazy Loading**: Components are streamed and loaded on-demand through asynchronous interfaces, supporting efficient processing of large firmware images containing thousands of modules

**Sources:** [bias/src/loader/mod.rs:1-150](), [Diagram 3: Binary Loading and Analysis Pipeline]()

## BA2 Archive Format

### Archive Structure

BA2 archives are ZIP-based containers with a specific internal structure. Each archive contains a metadata manifest and compressed component data:

```mermaid
graph TB
    subgraph BA2["BA2 Archive (.ba2 file)"]
        MetaJSON["meta.json or meta.json.zstd<br/>Package + Component Metadata"]
        
        subgraph Components["Component Data (zstd compressed)"]
            Module["module/GUID-NAME.efi"]
            Firmware["firmware/NAME-HASH.bin"]
            RawSection["raw-section/GUID-NAME.bin"]
            Microcode["microcode/DATE-SIG.bin"]
            NVRAM["nvram/GUID-NAME.bin"]
        end
    end
    
    MetaJSON --> Module
    MetaJSON --> Firmware
    MetaJSON --> RawSection
    MetaJSON --> Microcode
    MetaJSON --> NVRAM
```

**Diagram: BA2 Archive Internal Structure**

The metadata file (`meta.json` or compressed `meta.json.zstd`) contains the `BA2Metadata` structure, which includes:
- Package identifier and hashes
- Array of component metadata (`BA2ComponentMetadata`)
- Dependency graph information
- Version information

Component data files are stored compressed with zstd and organized by type in subdirectories.

**Sources:** [bias/src/loader/mod.rs:66-79](), [bias/src/loader/mod.rs:194-229]()

### Loading and Unpacking

The `BA2Loader` class handles archive loading:

```mermaid
graph LR
    File["File/Bytes"] --> Open["ZipArchive::new()"]
    Open --> MetaLoad["Unpack meta.json"]
    MetaLoad --> Parse["BA2Metadata::from_reader()"]
    Parse --> DepGraph["Build PackageDependencyGraph"]
    DepGraph --> Identity["Compute Component Identities"]
    Identity --> Loader["BA2Loader"]
    
    Loader --> GetByUUID["get_by_uuid()"]
    Loader --> GetByPath["get_by_path()"]
    Loader --> Stream["stream_package_components()"]
```

**Diagram: BA2 Archive Loading Process**

The loader performs several initialization steps [bias/src/loader/mod.rs:250-534]():

1. **Archive Opening**: Opens the ZIP archive using `ZipArchive` from raw bytes or memory-mapped file
2. **Metadata Extraction**: Locates and decompresses `meta.json` or `meta.json.zstd`
3. **Dependency Graph Construction**: Builds `PackageDependencyGraph` from component relationships
4. **Identity Assignment**: Computes or validates global component identities for deduplication
5. **Version Upgrade**: Applies schema migrations for older metadata versions

Key methods:
- `BA2Loader::from_file()` / `from_bytes()` - Load archive from disk or memory [bias/src/loader/mod.rs:174-192]()
- `get_by_uuid()` - Fetch component by UUID, decompressing on-demand [bias/src/loader/mod.rs:566-611]()
- `read_by_uuid()` - Stream component data without full decompression [bias/src/loader/mod.rs:628-664]()

**Sources:** [bias/src/loader/mod.rs:151-534](), [bias/src/loader/mod.rs:566-664]()

### Metadata Schema

The `BA2Metadata` structure contains:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `Uuid` | Package unique identifier |
| `version` | `u32` | Metadata schema version (current: 3) |
| `components` | `Vec<BA2ComponentMetadata>` | Component metadata entries |
| `dependencies` | `Vec<(Uuid, Uuid, Kind)>` | Inter-component relationships |
| `environment` | `String` | Environment classification (firmware, application, etc.) |

Each `BA2ComponentMetadata` entry stores [bias/src/loader/meta/mod.rs:1-200]():

| Field | Type | Description |
|-------|------|-------------|
| `id` | `Uuid` | Component instance identifier |
| `name` | `String` | Display name |
| `path` | `String` | Virtual path in source |
| `container_path` | `Option<String>` | Path within BA2 archive |
| `hashes` | `BA2ComponentHashes` | MD5, SHA1, SHA256 |
| `attributes` | `BA2ComponentAttributes` | Platform-specific attributes |
| `global_component_id` | `Option<Uuid>` | Content-based identity |
| `primary_component_id` | `Option<Uuid>` | Reference to canonical instance |

**Sources:** [bias/src/loader/meta/mod.rs:1-200](), [bias/src/loader/mod.rs:520-527]()

## Component Identity System

### Identity Computation

The component identity system enables content-based deduplication across packages. Each component has two identifiers:

1. **Instance ID** (`id`): Unique per occurrence in a package
2. **Global Component ID** (`global_component_id`): Content-based identity shared by equivalent components

The `ComponentIdentityBuilder` computes deterministic global IDs:

```mermaid
graph TB
    Component["Component Data"] --> Builder["ComponentIdentityBuilder"]
    
    subgraph Inputs["Identity Inputs"]
        Bytes["Raw Bytes"]
        Platform["Platform Type"]
        Attrs["Platform Attributes"]
    end
    
    Bytes --> Hash["Blake3 Hash"]
    Platform --> Hash
    Attrs --> Hash
    
    Hash --> GlobalID["Global Component ID<br/>(UUIDv5)"]
    
    subgraph Deduplication["Deduplication"]
        GlobalID --> Compare["Compare Global IDs"]
        Compare --> Primary["Mark Primary Component"]
        Compare --> Duplicate["Link Duplicates<br/>(primary_component_id)"]
    end
```

**Diagram: Component Identity Computation and Deduplication**

The `PrimaryComponents` structure tracks canonical instances [bias/src/loader/platform/common.rs:1-100]():

```
PrimaryComponents::get_or_insert_full(id, component, platform)
  → (global_id: Uuid, primary_id: Uuid)
```

- **First occurrence**: `primary_id == id` (this is the primary)
- **Duplicate**: `primary_id != id` (points to the primary component)

This enables the system to:
- Store only one copy of duplicate binaries
- Track relationships between duplicate instances
- Report findings on canonical components

**Sources:** [bias/src/component/identity.rs:1-150](), [bias/src/loader/platform/common.rs:1-100](), [bias/src/loader/mod.rs:491-516]()

### Platform-Specific Attributes

The `BA2ComponentAttributes` enum contains platform-specific metadata:

| Variant | Description | Key Fields |
|---------|-------------|-----------|
| `EFIModulePE` / `EFIModuleTE` | EFI drivers and applications | GUID, module type, DEPEX, architecture |
| `EFIVariable` | NVRAM variables | Name, GUID, attributes, variable type |
| `EFIAmdMicrocode` / `EFIIntelMicrocode` | CPU microcode updates | CPU signature, date, revision |
| `PosixELF` | Linux/Unix binaries | Architecture, dynamic linking |
| `WindowsPE` | Windows executables | Architecture, subsystem |
| `JavaArchive` | JAR files | Manifest, entry points |
| `SourceC` / `SourcePython` / etc. | Source code | Language, encoding |

Each attribute type implements `HasComponentIdentity` to participate in identity computation with platform-specific properties.

**Sources:** [bias/src/loader/meta/attr.rs:1-500](), [bias/src/loader/meta/efi.rs:1-480]()

## Loading Sources

The system supports multiple input sources through the `BA2PackageLoader` trait:

```mermaid
graph TB
    subgraph Sources["Package Sources"]
        BA2File[".ba2 Archive<br/>BA2Loader"]
        BinFile["Individual Binary<br/>ComponentSource"]
        BNDB["Binary Ninja DB<br/>BNDBSource"]
        Firmware["Firmware Image<br/>EFIFirmwareSource"]
    end
    
    subgraph Trait["BA2PackageLoader Trait"]
        FromFile["from_file_and_config()"]
        ShouldAnalyse["should_analyse()"]
        GetByUUID["component_by_uuid()"]
        Components["components()"]
    end
    
    BA2File --> Trait
    BinFile --> Trait
    BNDB --> Trait
    Firmware --> Trait
    
    subgraph Output["Unified Output"]
        Package["Package"]
        CompData["PackageComponentData"]
        DepGraph["PackageDependencyGraph"]
    end
    
    Trait --> Output
```

**Diagram: Package Source Implementations**

### BA2Loader

Loads packaged BA2 archives with full metadata [bias/src/loader/mod.rs:151-534]():
- Reads pre-computed metadata and dependencies
- Streams components on-demand with zstd decompression
- Supports partitioned archives (multi-volume)

### ComponentSource

Wraps individual binary files as single-component packages [bias/src/loader/platform/component.rs:37-253]():
- Detects platform from file content (using `goblin` for binary parsing)
- Generates metadata on-the-fly
- Creates minimal package structure for compatibility

### BNDBSource

Integrates Binary Ninja databases [bias-loader-bndb/src/source.rs:35-418]():
- Extracts original binary from `.bndb` file
- Preserves Binary Ninja analysis information
- Uses `BNDBLoadedBinary` for guided analysis with pre-computed CFG

### EFIFirmwareSource

Parses firmware images and extracts all components [bias/src/loader/platform/efi.rs:71-523]():
- Uses `bias-loader-uefi` to parse UEFI firmware structure
- Extracts modules, NVRAM variables, microcode updates, raw sections
- Builds complete dependency graph (firmware contains modules)
- Optional deduplication of identical modules

**Sources:** [bias/src/loader/mod.rs:151-534](), [bias/src/loader/platform/component.rs:37-253](), [bias-loader-bndb/src/source.rs:35-418](), [bias/src/loader/platform/efi.rs:71-523]()

## Loading Pipeline

### File to LoadedComponent Flow

The complete loading pipeline transforms files into analyzable components:

```mermaid
graph TD
    Input["Input File"] --> Detect["Platform Detection<br/>should_analyse()"]
    
    Detect --> BA2["BA2Loader"]
    Detect --> Comp["ComponentSource"]
    Detect --> BNDB["BNDBSource"]
    Detect --> EFI["EFIFirmwareSource"]
    
    BA2 --> Stream["stream_package_components()"]
    Comp --> Stream
    BNDB --> Stream
    EFI --> Stream
    
    Stream --> Queue["PackageComponentItemQueue"]
    Queue --> Fetch["fetch_component_if()"]
    
    Fetch --> CompData["PackageComponentData<br/>{id, bytes, platform}"]
    
    CompData --> Load["ComponentLoader.load_with()"]
    
    Load --> BinLoader["PlatformComponentBinaryLoader"]
    BinLoader --> Lifter["Binary → IR<br/>EFILoader, ELFLoader, PELoader"]
    
    Lifter --> Loaded["LoadedComponent::Binary<br/>{lifter, loaded_binary}"]
    
    CompData --> DataLoader["PlatformComponentDataLoader"]
    DataLoader --> DataLoaded["LoadedComponent::Data<br/>{bytes, attributes}"]
```

**Diagram: Complete Loading Pipeline from File to LoadedComponent**

Key stages:

1. **Source Selection** [bias/src/loader/platform/mod.rs:73-92]():
   - `PlatformLoader::BA2` - For `.ba2` archives
   - `PlatformLoader::Component` - For individual binaries
   - `PlatformLoader::UEFI` - For firmware images

2. **Package Streaming** [bias/src/pipeline/source.rs:103-108]():
   - Async streaming of package metadata
   - Component filtering by analysis groups
   - Parallel component processing

3. **Component Fetching** [bias/src/pipeline/source.rs:83-94]():
   - Lazy loading of component bytes
   - Platform validation against analysis groups
   - Optional data-only mode (no binary analysis)

4. **Binary Loading** [bias/src/component/loader.rs:1-200]():
   - Platform-specific loaders (EFI, ELF, PE, TE)
   - Lifter creation for architecture
   - Memory region extraction

**Sources:** [bias/src/loader/platform/mod.rs:73-213](), [bias/src/pipeline/source.rs:82-123](), [bias/src/component/loader.rs:1-200]()

## Package Dependency Graph

The `PackageDependencyGraph` tracks relationships between components:

```mermaid
graph TB
    subgraph Graph["PackageDependencyGraph"]
        Nodes["Nodes: Uuid → PackageComponentMeta"]
        Edges["Edges: (Source, Target, Kind)"]
    end
    
    subgraph DependencyKinds["Dependency Kinds"]
        Contains["Contains<br/>metadata/relation/contains"]
        Duplicate["Duplicate<br/>metadata/relation/duplicate-of"]
    end
    
    subgraph Example["Example: Firmware Package"]
        FW["Firmware Image<br/>firmware-abc.bin"]
        M1["EFI Module 1<br/>driver.efi"]
        M2["EFI Module 2<br/>driver.efi (duplicate)"]
        M3["EFI Module 3<br/>app.efi"]
        
        FW -->|Contains| M1
        FW -->|Contains| M2
        FW -->|Contains| M3
        M2 -->|Duplicate| M1
    end
```

**Diagram: Package Dependency Graph Structure**

The graph enables:
- **Hierarchical organization**: Track which firmware contains which modules
- **Deduplication**: Link duplicate instances to primary components
- **Filtering**: Select components by platform for analysis
- **Reporting**: Associate findings with containing packages

Methods for graph manipulation [bias/src/pipeline/source.rs:373-532]():
- `add_entity()` / `add_entity_with()` - Register component with platform type
- `add_dependency()` - Create typed edge between components
- `entities()` - Iterate nodes with metadata
- `dependencies_of()` - Query outgoing edges

**Sources:** [bias/src/pipeline/source.rs:373-532](), [bias/src/loader/mod.rs:477-487]()

## Component Hashing

The `BA2ComponentHashes` structure stores multiple hash algorithms:

| Algorithm | Size | Usage |
|-----------|------|-------|
| MD5 | 128-bit | Legacy compatibility, quick comparison |
| SHA1 | 160-bit | Git-style content addressing |
| SHA256 | 256-bit | Primary content hash, security |

Hashes are computed during component extraction and stored in metadata [bias/src/loader/meta/hashes.rs:1-150]():

```rust
BA2ComponentHashes::new(bytes: &[u8])
  → BA2ComponentHashes { md5, sha1, sha256 }
```

These hashes serve distinct purposes:
- **Content verification**: Ensure component integrity during extraction/storage
- **Deduplication**: Quick comparison before computing full identity
- **Reporting**: Reference components by stable content hash in findings

**Sources:** [bias/src/loader/meta/hashes.rs:1-150](), [bias/src/package/mod.rs:1-200]()

## Platform Detection

Binary format detection occurs through multi-stage inspection:

```mermaid
graph LR
    Bytes["Raw Bytes"] --> Magic["Magic Number Check<br/>goblin::Object::parse()"]
    
    Magic --> PE["PE Header"]
    Magic --> ELF["ELF Header"]
    Magic --> TE["TE Header"]
    Magic --> Mach["Mach-O Header"]
    
    PE --> SubSys["Subsystem Check"]
    SubSys --> EFI["subsystem >= 10<br/>→ EFI Module"]
    SubSys --> Windows["subsystem < 10<br/>→ Windows Binary"]
    
    ELF --> POSIX["POSIX Binary"]
    TE --> EFTE["EFI PEI Module"]
    
    Attrs["Attributes<br/>(from context)"] --> Override["Override Detection"]
    Override --> Final["Final Platform"]
```

**Diagram: Platform Detection Process**

The detection process [bias/src/platform/efi/mod.rs:35-73]():

1. Parse binary with `goblin::Object`
2. Check PE subsystem field for EFI (10-12)
3. Identify TE format as EFI PEI modules
4. Apply attribute overrides if provided
5. Create appropriate platform type and attributes

Attributes can override detection [bias/src/loader/meta/mod.rs:1-300]():
```rust
BA2ComponentMetadata::from_bytes_and_attrs_with(
    bytes: &[u8],
    path: PathBuf,
    attrs: Option<PlatformAttributeMap>
)
```

This allows manual classification when automatic detection is insufficient (e.g., stripped binaries, non-standard formats).

**Sources:** [bias/src/platform/efi/mod.rs:35-73](), [bias-core/src/loader/efi.rs:535-577](), [bias/src/loader/meta/mod.rs:1-300]()

---

# Page: Package Loaders and Sources

# Package Loaders and Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-loader-bndb/src/source.rs](bias-loader-bndb/src/source.rs)
- [bias/src/loader/mod.rs](bias/src/loader/mod.rs)
- [bias/src/loader/platform/component.rs](bias/src/loader/platform/component.rs)
- [bias/src/loader/platform/mod.rs](bias/src/loader/platform/mod.rs)
- [bias/src/pipeline/source.rs](bias/src/pipeline/source.rs)

</details>



## Purpose and Scope

This document describes the package loading and source abstraction system in VulHunt/BIAS. Package loaders are responsible for reading binary packages and firmware images from various formats (BA2 archives, individual files, Binary Ninja databases, EFI firmware), extracting component metadata, and streaming components for analysis through asynchronous queues.

For information about platform-specific component extraction from firmware images, see [Platform Support](#3.2). For details on how loaded components are analyzed, see [Project and ICFG Construction](#5.1).

---

## Core Abstractions

### The Source Trait

The `Source` trait defines the fundamental interface for providing packages and components to the analysis pipeline. All package loaders implement this trait to enable uniform access to binary data regardless of the underlying storage format.

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `fetch_component_if` | Fetch a single component with optional filtering by analysis group |
| `fetch_package` | Retrieve package metadata and dependency graph |
| `stream_packages` | Asynchronously stream all packages to a queue |
| `stream_package_components` | Asynchronously stream components from a package to a queue |
| `load_component` | Load and prepare a component for analysis with the Ghidra lifter |

The trait is async and supports filtering components by platform type and analysis group membership. Components are fetched on-demand, allowing for efficient streaming of large package sets without loading everything into memory.

Sources: [bias/src/pipeline/source.rs:82-123]()

```mermaid
graph TB
    subgraph "Source Trait Interface"
        Source["Source Trait"]
        Source --> FetchComponent["fetch_component_if()"]
        Source --> FetchPackage["fetch_package()"]
        Source --> StreamPackages["stream_packages()"]
        Source --> StreamComponents["stream_package_components()"]
        Source --> LoadComponent["load_component()"]
    end
    
    subgraph "Implementors"
        BA2Loader["BA2Loader"]
        BNDBSource["BNDBSource"]
        ComponentSource["ComponentSource"]
        EFIFirmwareSource["EFIFirmwareSource"]
        DataSource["DataSource&lt;T&gt;"]
    end
    
    subgraph "Supporting Types"
        PackageItem["PackageItem<br/>UUID + location"]
        PackageComponentItem["PackageComponentItem<br/>UUID + platform"]
        PackageData["PackageData<br/>Package + dependencies"]
        PackageComponentData["PackageComponentData<br/>bytes + platform"]
    end
    
    BA2Loader -.implements.-> Source
    BNDBSource -.implements.-> Source
    ComponentSource -.implements.-> Source
    EFIFirmwareSource -.implements.-> Source
    DataSource -.wraps.-> Source
    
    FetchComponent --> PackageComponentData
    FetchPackage --> PackageData
    StreamComponents --> PackageComponentItem
    LoadComponent --> LoadedComponent["LoadedComponent"]
    
    style Source fill:#f9f9f9
    style BA2Loader fill:#e8f4f8
    style BNDBSource fill:#e8f4f8
    style ComponentSource fill:#e8f4f8
```

Sources: [bias/src/pipeline/source.rs:82-123](), [bias/src/loader/mod.rs:712-835]()

### The BA2PackageLoader Trait

The `BA2PackageLoader` trait extends `Source` with BA2-specific capabilities for direct UUID-based access and file type detection. This trait combines metadata access and package loading into a unified interface.

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `from_file_and_config` | Construct loader from file path with configuration |
| `should_analyse` | Check if a file path matches this loader's supported format |
| `package_by_uuid` | Direct access to package metadata by UUID |
| `component_by_uuid` | Direct access to component by package and component UUID |
| `components` | Iterate over all component UUIDs in a package |

The trait also requires implementing `BA2ComponentMetadataSource` for metadata queries, creating a complete package access interface.

Sources: [bias/src/loader/mod.rs:837-854]()

```mermaid
graph LR
    subgraph "Trait Hierarchy"
        BA2PackageLoader["BA2PackageLoader"]
        Source["Source"]
        BA2MetadataSource["BA2ComponentMetadataSource"]
        
        BA2PackageLoader --> Source
        BA2PackageLoader --> BA2MetadataSource
    end
    
    subgraph "Configuration"
        Config["BA2LoaderConfig"]
        Config --> IgnoreMissing["ignore_missing_components"]
        Config --> PackageID["package_identifier"]
        Config --> MarkPrimary["mark_primary_components"]
        Config --> LoadPartitioned["load_partitioned_archives"]
        Config --> Attributes["attributes: AttributeMap"]
    end
    
    subgraph "Detection Flow"
        FilePath["File Path"]
        ShouldAnalyse["should_analyse()"]
        FileExt["Check Extension"]
        
        FilePath --> ShouldAnalyse
        ShouldAnalyse --> FileExt
    end
    
    Config -.configures.-> BA2PackageLoader
    
    style BA2PackageLoader fill:#f9f9f9
    style Config fill:#fff8e8
```

Sources: [bias/src/loader/mod.rs:123-149](), [bias/src/loader/mod.rs:837-854]()

---

## Concrete Loader Implementations

### BA2Loader - Archive Package Loader

The `BA2Loader` is the primary loader for the BA2 archive format, which stores compressed firmware packages with metadata and dependency information. BA2 files are ZIP archives containing compressed components and a JSON metadata file.

**Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `config` | `BA2LoaderConfig` | Configuration options for loading behavior |
| `archive` | `BA2ArchiveReader` | ZIP archive reader with cursor |
| `package` | `Package` | Package metadata (ID, hashes, attributes) |
| `metadata` | `BA2Metadata` | Component metadata and relationships |
| `dependencies` | `PackageDependencyGraph` | Component dependency graph |

**Loading Process:**

1. **Archive Validation**: Check for `PK\x03\x04` magic bytes and presence of `meta.json` or `meta.json.zstd`
2. **Metadata Extraction**: Decompress and parse JSON metadata
3. **Dependency Graph Construction**: Build graph from metadata relationships, mapping component types to platform implementations
4. **Component Identity**: Compute or verify global component identifiers for deduplication
5. **Primary Component Marking**: Mark primary components in older metadata versions

The loader supports partitioned archives where components are split across multiple files, and can stream components on-demand without loading the entire archive into memory.

Sources: [bias/src/loader/mod.rs:151-534]()

```mermaid
graph TB
    subgraph "BA2Loader Lifecycle"
        Input["BA2 File Path"]
        Validate["Validate Archive<br/>check PK magic"]
        LoadMeta["Load Metadata<br/>meta.json.zstd"]
        BuildGraph["Build Dependency Graph<br/>map components to platforms"]
        ComputeIdentity["Compute Global IDs<br/>for deduplication"]
        Ready["Ready for Streaming"]
        
        Input --> Validate
        Validate --> LoadMeta
        LoadMeta --> BuildGraph
        BuildGraph --> ComputeIdentity
        ComputeIdentity --> Ready
    end
    
    subgraph "Component Access"
        Ready --> GetByPath["get_by_path()"]
        Ready --> GetByUUID["get_by_uuid()"]
        Ready --> ReadByUUID["read_by_uuid()"]
        Ready --> LoadByUUID["load_by_uuid()"]
        
        GetByPath --> Extract["Extract from ZIP"]
        GetByUUID --> Extract
        Extract --> Decompress["zstd decompress"]
        Decompress --> ComponentData["PackageComponentData"]
    end
    
    subgraph "Archive Structure"
        Archive["BA2 Archive (ZIP)"]
        Archive --> MetaFile["meta.json.zstd"]
        Archive --> Component1["component_1.bin.zstd"]
        Archive --> Component2["component_2.bin.zstd"]
        Archive --> ComponentN["component_N.bin.zstd"]
    end
    
    style BA2Loader fill:#e8f4f8
    style Archive fill:#fff8e8
```

Sources: [bias/src/loader/mod.rs:159-534](), [bias/src/loader/mod.rs:552-669]()

**Component Type Mapping:**

The loader maps BA2 component attributes to platform types during dependency graph construction. This mapping is extensive, covering binary formats, source code, cryptographic materials, and more:

```
EFIModulePE/TE → EFIModule
PosixELF → PosixBinary
WindowsPE → WindowsBinary
SourceC → SourceCode<C>
CryptoCertificateDer → Crypto<CertificateDer>
... (60+ mappings)
```

Sources: [bias/src/loader/mod.rs:262-475]()

### ComponentSource - Individual File Loader

The `ComponentSource` loads individual binary files as standalone packages. Each file is treated as a single-component package with metadata inferred from the file content and path.

**Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `package` | `Package` | Auto-generated package with file-based ID |
| `bytes` | `BytesOrMapping<'a>` | File content (borrowed or memory-mapped) |
| `metadata` | `BA2ComponentMetadata` | Inferred component metadata |
| `platform` | `Platform` | Detected platform type |
| `dependencies` | `PackageDependencyGraph` | Single-node graph |

**Metadata Inference:**

The `BA2ComponentMetadata::from_bytes_and_attrs_with` method analyzes the binary content to determine:
- Platform type (PE, ELF, TE, etc.)
- Architecture (x86, x64, ARM, etc.)
- Component attributes (machine type, subsystem, etc.)
- Cryptographic hashes (MD5, SHA1, SHA256)

The `should_analyse` method returns `true` for all files, making this loader a catch-all for unrecognized file types.

Sources: [bias/src/loader/platform/component.rs:37-118]()

```mermaid
graph TB
    subgraph "ComponentSource Flow"
        FilePath["File Path"]
        LoadBytes["Load Bytes<br/>BytesOrMapping::from_file()"]
        InferMeta["Infer Metadata<br/>BA2ComponentMetadata::from_bytes_and_attrs_with()"]
        DetectPlatform["Detect Platform<br/>parse binary format"]
        BuildPackage["Build Package<br/>UUID::now_v7()"]
        CreateGraph["Create Dependency Graph<br/>single node"]
        
        FilePath --> LoadBytes
        LoadBytes --> InferMeta
        InferMeta --> DetectPlatform
        DetectPlatform --> BuildPackage
        BuildPackage --> CreateGraph
    end
    
    subgraph "Platform Detection"
        BinaryBytes["Binary Bytes"]
        CheckPE["Check PE Magic<br/>MZ"]
        CheckELF["Check ELF Magic<br/>0x7F ELF"]
        CheckTE["Check TE Magic"]
        Platform["Platform Type"]
        
        BinaryBytes --> CheckPE
        BinaryBytes --> CheckELF
        BinaryBytes --> CheckTE
        CheckPE --> Platform
        CheckELF --> Platform
        CheckTE --> Platform
    end
    
    subgraph "Metadata Generation"
        Platform --> Attributes["Component Attributes"]
        BinaryBytes --> ComputeHashes["Compute Hashes<br/>MD5, SHA1, SHA256"]
        Attributes --> Metadata["BA2ComponentMetadata"]
        ComputeHashes --> Metadata
    end
    
    style ComponentSource fill:#e8f4f8
```

Sources: [bias/src/loader/platform/component.rs:45-118]()

### BNDBSource - Binary Ninja Database Loader

The `BNDBSource` loads Binary Ninja database files (`.bndb`), which contain pre-analyzed binaries with disassembly, control flow, and type information from Binary Ninja's analysis engine.

**Structure:**

The loader consists of two types:
- `BNDBData`: Manages Binary Ninja session and binary view
- `BNDBSource`: Wraps `BNDBData` and implements package loader interfaces

| BNDBData Field | Type | Purpose |
|----------------|------|---------|
| `attributes` | `BA2ComponentAttributes` | Inferred component attributes |
| `platform` | `Platform` | Detected platform from Binary Ninja view |
| `view` | `Ref<BinaryView>` | Binary Ninja's binary view |
| `buffer` | `DataBuffer` | Binary content buffer |
| `session` | `Session` | Binary Ninja headless session |

**BNDB Integration:**

The loader uses Binary Ninja's headless API to:
1. Open the `.bndb` file and load the binary view
2. Infer platform and architecture from Binary Ninja's analysis
3. Extract the original binary bytes
4. Create a `BNDBLoadedBinary` that integrates Binary Ninja's CFG with the Ghidra lifter

The `load_component` method creates a `LoadedBinaryComponent` with `BNDBLoadedBinary` as the guided loader, allowing the system to leverage Binary Ninja's control flow recovery while using Ghidra for decompilation.

**File Path Handling:**

The loader strips `.bndb` extensions from paths to reference the original binary name, and registers a `SourceFilePathAttribute` to track provenance.

Sources: [bias-loader-bndb/src/source.rs:35-190](), [bias-loader-bndb/src/source.rs:192-265]()

```mermaid
graph TB
    subgraph "BNDBSource Initialization"
        BNDBFile[".bndb File"]
        InitSession["Session::new()<br/>Binary Ninja headless"]
        LoadView["session.load()<br/>Open BNDB"]
        ExtractBytes["view_bytes()<br/>Get binary data"]
        InferPlatform["infer_platform()<br/>From BN analysis"]
        CreateBNDBData["BNDBData"]
        
        BNDBFile --> InitSession
        InitSession --> LoadView
        LoadView --> ExtractBytes
        ExtractBytes --> InferPlatform
        InferPlatform --> CreateBNDBData
    end
    
    subgraph "Component Loading"
        LoadRequest["load_component()"]
        BuildLifter["build_lifter_for_platform()<br/>Create Ghidra lifter"]
        CreateLoadedBinary["LoadedBinaryComponent::new()"]
        WrapBNDB["BNDBLoadedBinary::new()<br/>Wrap Binary Ninja view"]
        RegisterAttr["Register SourceFilePathAttribute"]
        
        LoadRequest --> BuildLifter
        BuildLifter --> CreateLoadedBinary
        CreateLoadedBinary --> WrapBNDB
        WrapBNDB --> RegisterAttr
    end
    
    subgraph "Guided Loading"
        BNDBLoadedBinary["BNDBLoadedBinary<br/>implements GuidedBinaryLoader"]
        BNView["Binary Ninja BinaryView"]
        GhidraLifter["Ghidra Lifter"]
        
        BNDBLoadedBinary --> BNView
        BNDBLoadedBinary --> GhidraLifter
    end
    
    CreateBNDBData --> LoadRequest
    RegisterAttr --> BNDBLoadedBinary
    
    style BNDBSource fill:#e8f4f8
    style BNView fill:#fff8e8
```

Sources: [bias-loader-bndb/src/source.rs:47-123]()

### EFIFirmwareSource - Firmware Image Loader

The `EFIFirmwareSource` (defined in [bias/src/loader/platform/efi.rs](), not provided) loads UEFI firmware images and extracts individual driver and application components. This loader is referenced in the platform loader dispatcher.

The loader parses firmware volume structures, extracts executable sections, and creates a multi-component package with dependency relationships representing the firmware's module hierarchy.

Sources: [bias/src/loader/platform/mod.rs:189](), [bias/src/loader/platform/mod.rs:208]()

---

## Package and Component Streaming

### Asynchronous Streaming Architecture

The system uses asynchronous queues to stream packages and components through the analysis pipeline. This enables parallel processing and efficient memory usage when analyzing large firmware collections.

**Queue Types:**

| Type | Purpose | Channel Type |
|------|---------|--------------|
| `PackageItemQueue` | Stream package identifiers | `flume::Sender<PackageItem>` |
| `PackageComponentItemQueue` | Stream component identifiers with event counting | `flume::Sender<PackageComponentItem>` + `AtomicUsize` |

**Streaming Flow:**

1. **Package Streaming**: `stream_packages` sends `PackageItem` to queue
2. **Component Streaming**: For each package, `stream_package_components` sends filtered `PackageComponentItem` to queue
3. **Component Fetching**: Consumer calls `fetch_component` with item to retrieve actual bytes and metadata
4. **Loading**: Consumer calls `load_component` to lift binary to IR and prepare for analysis

The `PackageComponentVisitor` coordinates this flow, spawning async tasks that stream packages while consumers fetch components on-demand.

Sources: [bias/src/pipeline/source.rs:62-80](), [bias/src/pipeline/source.rs:390-622]()

```mermaid
sequenceDiagram
    participant Source as Source Implementation
    participant PQueue as PackageItemQueue
    participant Visitor as PackageComponentVisitor
    participant CQueue as PackageComponentItemQueue
    participant Consumer as Analysis Consumer
    
    Note over Source,Consumer: Phase 1: Package Discovery
    Source->>PQueue: stream_packages()
    Source->>PQueue: send PackageItem(uuid1)
    Source->>PQueue: send PackageItem(uuid2)
    
    Note over Source,Consumer: Phase 2: Component Discovery
    Visitor->>PQueue: recv_async()
    PQueue-->>Visitor: PackageItem(uuid1)
    Visitor->>Source: fetch_package(uuid1)
    Source-->>Visitor: PackageData
    Visitor->>Source: stream_package_components(uuid1)
    Source->>CQueue: send PackageComponentItem(c1)
    Source->>CQueue: send PackageComponentItem(c2)
    
    Note over Source,Consumer: Phase 3: Component Fetching
    Consumer->>Visitor: fetch_next_component()
    Visitor->>CQueue: recv_async()
    CQueue-->>Visitor: PackageComponentItem(c1)
    Visitor->>Source: fetch_component_if(c1, filter)
    Source-->>Visitor: PackageComponentData
    Visitor-->>Consumer: PackageComponentData
    
    Note over Source,Consumer: Phase 4: Component Loading
    Consumer->>Source: load_component(loader, pid, cid, bytes, platform)
    Source-->>Consumer: LoadedComponent
```

Sources: [bias/src/pipeline/source.rs:396-622]()

### Analysis Group Filtering

Components are filtered during streaming based on `PipelineAnalysisGroups`, which map platform names to analysis groups. The `AnalysisGroupFilter` checks if a component's platform should be analyzed:

```rust
pub struct AnalysisGroupFilter<'b>(Option<&'b dyn AnalysisGroup>);

impl AnalysisGroupFilter<'b> {
    pub fn should_analyse(&self, platform: &Platform) -> bool {
        let Some(group) = self.0 else { return true };
        group.should_analyse(&platform.attributes())
    }
}
```

This enables selective analysis of firmware packages, processing only EFI modules while skipping configuration files, or analyzing only x86_64 binaries while ignoring ARM components.

Sources: [bias/src/pipeline/source.rs:48-60]()

---

## Metadata and Dependency Management

### BA2ComponentMetadata

Each component in a package has associated metadata stored in `BA2ComponentMetadata`, containing:

- **Identity**: UUID, global component ID for deduplication
- **Location**: Path within container, partition ID for split archives
- **Hashes**: MD5, SHA1, SHA256 for content verification
- **Platform Attributes**: Binary format, architecture, subsystem details
- **Relationships**: Primary component ID for duplicate tracking

The metadata is serialized in the BA2 archive's `meta.json` file and loaded by `BA2Metadata`.

Sources: [bias/src/loader/mod.rs:52-55]()

### PackageDependencyGraph

The `PackageDependencyGraph` represents relationships between components using a directed graph:

**Graph Structure:**
- **Nodes**: Component UUIDs with platform metadata
- **Edges**: Relationship types (Contains, Duplicate)

**Key Operations:**

| Method | Purpose |
|--------|---------|
| `add_entity<P: PlatformProvider>` | Add component with platform type |
| `add_dependency` | Add relationship between components |
| `parents` | Get parent components and relationship types |
| `children` | Get child components and relationship types |
| `merge` | Combine two dependency graphs |

**Relationship Types:**

```rust
pub enum PackageDependencyKind {
    Contains,  // Parent contains child (e.g., firmware contains driver)
    Duplicate, // Components are duplicates (same code, different location)
}
```

The graph is used to track firmware hierarchies (volumes contain modules), identify duplicate code across images, and coordinate multi-package analysis.

Sources: [bias/src/pipeline/source.rs:372-784]()

```mermaid
graph TB
    subgraph "Dependency Graph Structure"
        Graph["PackageDependencyGraph"]
        NodeMap["uuids: BTreeMap<br/>Uuid → PackageComponentMeta"]
        DiGraph["graph: DiGraph<br/>Uuid, PackageDependencyKind"]
        
        Graph --> NodeMap
        Graph --> DiGraph
    end
    
    subgraph "Example: Firmware Package"
        FirmwareImage["Firmware Image<br/>UUID: abc123"]
        Volume1["Volume 1<br/>UUID: def456"]
        Volume2["Volume 2<br/>UUID: ghi789"]
        Driver1["Driver A<br/>UUID: jkl012"]
        Driver2["Driver B<br/>UUID: mno345"]
        Driver3["Driver A (dup)<br/>UUID: pqr678"]
        
        FirmwareImage -->|Contains| Volume1
        FirmwareImage -->|Contains| Volume2
        Volume1 -->|Contains| Driver1
        Volume1 -->|Contains| Driver2
        Volume2 -->|Contains| Driver3
        Driver3 -.->|Duplicate| Driver1
    end
    
    subgraph "Operations"
        AddEntity["add_entity&lt;Platform&gt;(uuid)"]
        AddDep["add_dependency(from, to, kind)"]
        Parents["parents(uuid)"]
        Children["children(uuid)"]
        
        AddEntity --> NodeMap
        AddDep --> DiGraph
        Parents --> DiGraph
        Children --> DiGraph
    end
    
    style Graph fill:#f9f9f9
    style FirmwareImage fill:#fff8e8
```

Sources: [bias/src/pipeline/source.rs:680-784]()

---

## Platform Loader Dispatcher

### PlatformLoader Enum

The `PlatformLoader` enum provides a unified interface for selecting and instantiating appropriate loaders based on file type:

```rust
pub enum PlatformLoader {
    BA2,        // .ba2 archives
    Component,  // Individual files (catch-all)
    UEFI,       // Firmware images
}
```

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `should_analyse(path)` | Check if path matches loader type | Delegates to loader implementation |
| `source(path)` | Create source for fetching components | `Arc<dyn BA2CompatibleSource>` |
| `data_source(path)` | Create source that strips metadata | `Arc<dyn BA2CompatibleSource>` |

**Loader Dispatching:**

```rust
match self {
    Self::BA2 => self.loader::<BA2Loader>(input, config),
    Self::UEFI => self.loader::<EFIFirmwareSource>(input, config),
    Self::Component => self.loader::<ComponentSource>(input, config),
}
```

The `DataSource<T>` wrapper removes package/component metadata from results, providing just the binary bytes. This is useful when downstream code only needs the raw data without relationship information.

Sources: [bias/src/loader/platform/mod.rs:73-212]()

```mermaid
graph TB
    subgraph "PlatformLoader Selection"
        Input["Input File Path"]
        Detect["File Detection"]
        
        Input --> Detect
        Detect --> CheckBA2["Check Extension<br/>.ba2"]
        Detect --> CheckBNDB["Check Extension<br/>.bndb"]
        Detect --> FallbackComponent["Default: Component"]
        
        CheckBA2 -.yes.-> LoaderBA2["PlatformLoader::BA2"]
        CheckBNDB -.yes.-> LoaderBNDB["(handled separately)"]
        FallbackComponent --> LoaderComponent["PlatformLoader::Component"]
    end
    
    subgraph "Loader Instantiation"
        LoaderBA2 --> CreateBA2["BA2Loader::from_file_and_config()"]
        LoaderComponent --> CreateComponent["ComponentSource::from_file_and_config()"]
        UEFI["PlatformLoader::UEFI"] --> CreateEFI["EFIFirmwareSource::from_file_and_config()"]
        
        CreateBA2 --> SourceTrait["Arc&lt;dyn BA2CompatibleSource&gt;"]
        CreateComponent --> SourceTrait
        CreateEFI --> SourceTrait
    end
    
    subgraph "Data Source Variant"
        SourceTrait --> WrapData["DataSource&lt;T&gt;"]
        WrapData --> StripMeta["Strip metadata<br/>return only bytes"]
    end
    
    subgraph "Configuration"
        Config["BA2LoaderConfig"]
        Config --> CreateBA2
        Config --> CreateComponent
        Config --> CreateEFI
    end
    
    style PlatformLoader fill:#f9f9f9
    style SourceTrait fill:#e8f4f8
```

Sources: [bias/src/loader/platform/mod.rs:159-212]()

### BA2CompatibleSource Trait Alias

The `BA2CompatibleSource` trait alias combines source and metadata capabilities:

```rust
pub trait BA2CompatibleSource: BA2ComponentMetadataSource + Source {}
```

This trait is implemented by all package loaders and enables trait object creation for dynamic dispatch. The system can work with any loader through `Box<dyn BA2CompatibleSource>` or `Arc<dyn BA2CompatibleSource>`, allowing runtime selection of loader types.

Sources: [bias/src/loader/platform/mod.rs:93-157]()

---

## Integration Points

### ComponentLoader Integration

The `ComponentLoader` (from the component loading system) works with `Source` implementations to transform raw bytes into `LoadedComponent` objects ready for analysis:

1. Source provides `PackageComponentData` with bytes and platform
2. `load_component` method invokes `ComponentLoader::load_with`
3. ComponentLoader creates platform-specific loader (PE, ELF, TE loaders)
4. Result is `LoadedComponent` containing lifter and loaded binary

Sources: [bias/src/pipeline/source.rs:110-122]()

### Package Types

**PackageData:**
- `package`: Package metadata (ID, name, path, hashes)
- `dependencies`: Component dependency graph

**PackageComponentData:**
- `id`: Component UUID
- `component`: Component metadata and attributes
- `bytes`: Binary content (borrowed)
- `platform`: Platform type for loading

These types flow through the streaming pipeline and are consumed by analysis stages.

Sources: [bias/src/pipeline/source.rs:82-123]()

---

## Summary Table of Loaders

| Loader | File Type | Extension | Primary Use Case | Metadata Source |
|--------|-----------|-----------|------------------|-----------------|
| `BA2Loader` | ZIP archive | `.ba2` | Multi-component firmware packages | Embedded `meta.json` |
| `ComponentSource` | Any binary | Any | Single binary analysis | Inferred from bytes |
| `BNDBSource` | Binary Ninja DB | `.bndb` | Pre-analyzed binaries | Binary Ninja + inference |
| `EFIFirmwareSource` | Firmware image | Various | UEFI firmware extraction | Parsed from firmware structures |

Sources: [bias/src/loader/mod.rs:856-893](), [bias/src/loader/platform/component.rs:182-238](), [bias-loader-bndb/src/source.rs:344-417](), [bias/src/loader/platform/mod.rs:159-212]()

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-core/src/loader/efi.rs](bias-core/src/loader/efi.rs)
- [bias-core/src/loader/pe.rs](bias-core/src/loader/pe.rs)
- [bias-core/src/loader/te.rs](bias-core/src/loader/te.rs)
- [bias/src/loader/meta/android.rs](bias/src/loader/meta/android.rs)
- [bias/src/loader/meta/bytecode.rs](bias/src/loader/meta/bytecode.rs)
- [bias/src/loader/meta/crypto.rs](bias/src/loader/meta/crypto.rs)
- [bias/src/loader/meta/efi.rs](bias/src/loader/meta/efi.rs)
- [bias/src/loader/meta/java.rs](bias/src/loader/meta/java.rs)
- [bias/src/loader/meta/secrets.rs](bias/src/loader/meta/secrets.rs)
- [bias/src/loader/meta/source.rs](bias/src/loader/meta/source.rs)
- [bias/src/loader/platform/efi.rs](bias/src/loader/platform/efi.rs)
- [bias/src/platform/efi/mod.rs](bias/src/platform/efi/mod.rs)

</details>



## Purpose and Scope

This document describes the platform-specific loading and metadata systems in VulHunt. Platform support enables the analysis framework to handle diverse binary formats and firmware types by providing specialized loaders, component extractors, and metadata attribute systems for each platform.

The platform layer sits between the generic binary loading infrastructure ([3.1](#3.1)) and the analysis pipeline, translating platform-specific formats into a unified representation. This page focuses on the platform abstraction architecture and the EFI/UEFI firmware platform implementation as the primary example.

For information about the generic BA2 package loading system, see [Package Loaders and Sources](#3.1). For details on the analysis framework that consumes loaded components, see [Rust Analysis Framework](#5).

---

## Platform Provider Architecture

The platform system uses a trait-based architecture that allows each platform to define its own component types, attributes, and loading strategies.

```mermaid
graph TB
    subgraph "Platform Abstraction"
        PlatformProvider["PlatformProvider<br/>Platform definition trait"]
        PlatformComponentLoader["PlatformComponentLoader<br/>Enum: binary() or data()"]
        PlatformAttributeProvider["PlatformAttributeProvider<br/>Attribute application trait"]
        PlatformBuilder["PlatformBuilder&lt;P&gt;<br/>Attribute accumulator"]
    end
    
    subgraph "EFI Platform Implementation"
        EFIModule["EFIModule<br/>Platform marker type"]
        EFIModuleAttribute["EFIModuleAttribute<br/>Name, Arch, Kind, GUID, Depex"]
        EFIModuleLoader["EFIModuleLoader<br/>Binary loader"]
        
        EFIStandalone["EFIStandalone"]
        EFIVariable["EFIVariable"]
        EFIAmdMicrocode["EFIAmdMicrocode"]
        EFIIntelMicrocode["EFIIntelMicrocode"]
        EFIRawSection["EFIRawSection"]
        EFIFirmwareImage["EFIFirmwareImage"]
    end
    
    subgraph "Core Loading"
        EFILoader["EFILoader<br/>PE/TE binary loader"]
        EFIFirmwareLoader["EFIFirmwareLoader<br/>Firmware unpacker"]
        LoaderContainer["LoaderContainer<br/>Attribute storage"]
    end
    
    PlatformProvider -.implements.-> EFIModule
    PlatformProvider -.implements.-> EFIVariable
    PlatformProvider -.implements.-> EFIAmdMicrocode
    
    EFIModule -->|has| EFIModuleAttribute
    EFIModule -->|uses| EFIModuleLoader
    
    PlatformAttributeProvider -.implements.-> EFIModuleAttribute
    
    EFIModuleAttribute -->|applies_to| LoaderContainer
    EFIModuleLoader -->|uses| EFILoader
    EFIFirmwareLoader -->|produces| EFIModule
    
    PlatformBuilder -->|builds| PlatformAttributeProvider
```

**Sources:** [bias/src/platform/efi/mod.rs:1-1011](), [bias/src/platform/mod.rs]()

### Platform Provider Trait

The `PlatformProvider` trait ([bias/src/platform/efi/mod.rs:792-797]()) defines the interface each platform must implement:

| Field | Type | Purpose |
|-------|------|---------|
| `Attribute` | Associated type | Platform-specific attribute enum |
| `NAME` | `&'static str` | Human-readable platform name |
| `LOADER` | `PlatformComponentLoader` | Loading strategy (binary or data) |

The `PlatformComponentLoader` enum ([bias/src/platform/efi/mod.rs:796](), [bias/src/platform/efi/mod.rs:871]()) specifies whether components are executable binaries requiring lifting or raw data:

- `binary(loader)` - For executable modules (PE, TE, ELF)
- `data()` - For non-executable data (variables, microcode, raw sections)

**Sources:** [bias/src/platform/efi/mod.rs:792-1010]()

### Attribute Application

Attributes flow through the system via the `PlatformAttributeProvider` trait ([bias/src/platform/efi/mod.rs:799-825]()):

```mermaid
graph LR
    Builder["PlatformBuilder::push()"] --> Attributes["Attribute Enum"]
    Attributes --> Container["LoaderContainer"]
    Container --> TypedAttr["Typed Attributes<br/>EFIComponentName<br/>EFIComponentGuid<br/>EFIComponentDepex"]
    TypedAttr --> Analysis["Analysis Pipeline"]
```

Each platform attribute enum variant implements `apply_attribute()` ([bias/src/platform/efi/mod.rs:800-824]()), which sets typed attributes on the `LoaderContainer`. These typed attributes are defined with unique UUIDs for type-safe retrieval ([bias/src/platform/efi/mod.rs:512-590]()).

**Sources:** [bias/src/platform/efi/mod.rs:799-898]()

---

## EFI/UEFI Platform

The EFI platform provides comprehensive support for UEFI firmware analysis, including module extraction, NVRAM variable parsing, microcode extraction, and dependency expression (DEPEX) handling.

### Component Type Hierarchy

The EFI platform defines seven distinct component types:

```mermaid
graph TB
    subgraph "Executable Components"
        EFIModule["EFIModule<br/>PE/TE drivers<br/>PEI/DXE modules"]
        EFIStandalone["EFIStandalone<br/>Standalone executables"]
    end
    
    subgraph "Data Components"
        EFIVariable["EFIVariable<br/>NVRAM variables<br/>GUID + attributes"]
        EFIAmdMicrocode["EFIAmdMicrocode<br/>AMD CPU microcode<br/>signature + revision"]
        EFIIntelMicrocode["EFIIntelMicrocode<br/>Intel CPU microcode<br/>signature + flags"]
        EFIRawSection["EFIRawSection<br/>Raw firmware sections<br/>GUID-defined"]
        EFIFirmwareImage["EFIFirmwareImage<br/>Whole firmware image"]
    end
    
    EFIModule -.loads_as.-> PE["PE Binary"]
    EFIModule -.loads_as.-> TE["TE Binary"]
    EFIStandalone -.loads_as.-> PE2["PE Binary"]
```

**Sources:** [bias/src/platform/efi/mod.rs:31-333]()

### EFI Module Attributes

`EFIModuleAttribute` ([bias/src/platform/efi/mod.rs:335-374]()) encapsulates metadata for executable EFI modules:

| Attribute | Type | Description |
|-----------|------|-------------|
| `Name` | `String` | Module name |
| `Arch` | `ArchitectureDef` | x86, x86-64, or AArch64 |
| `Kind` | `EFIModuleType` | PeiModule, DxeDriver, etc. |
| `Guid` | `Uuid` | EFI GUID identifier |
| `Depex` | `Vec<DepExOpcode>` | Dependency expression |
| `LoaderMetadata` | `BinaryLoaderMetadata` | Binary format metadata |
| `CompilerInformation` | `Compilers` | Detected compiler info |

The dependency expression (DEPEX) is serialized using a custom format ([bias/src/platform/efi/mod.rs:76-213]()) that supports EFI GUID-based dependencies:

- Boolean operators: `And`, `Or`, `Not`, `Sor`
- Control flow: `End`, `True`, `False`
- GUID references: `Push(guid)`, `Before(guid)`, `After(guid)`

**Sources:** [bias/src/platform/efi/mod.rs:335-374](), [bias/src/platform/efi/mod.rs:76-213](), [bias/src/loader/meta/efi.rs:1-480]()

### Other EFI Component Attributes

Each component type has specialized attributes:

**EFIVariableAttribute** ([bias/src/platform/efi/mod.rs:459-483]()):
- `Name`, `Guid`, `Attrs` (EFI variable attributes), `VarType` (EFINvramVarType)

**EFI Microcode Attributes** ([bias/src/platform/efi/mod.rs:413-457]()):
- Intel: `CpuSignature`, `Date`, `UpdateRevision`, `ProcessorFlags`
- AMD: `CpuSignature`, `Date`, `UpdateRevision`

**EFIRawSectionAttribute** ([bias/src/platform/efi/mod.rs:485-499]()):
- `Name`, `Guid`

**EFIFirmwareAttribute** ([bias/src/platform/efi/mod.rs:501-510]()):
- `Name`

**Sources:** [bias/src/platform/efi/mod.rs:413-510]()

---

## EFI Firmware Loading Pipeline

The firmware loading process involves parsing, extraction, deduplication, and component registration.

```mermaid
graph TB
    Input["Firmware Binary<br/>Raw bytes or file"]
    
    subgraph "Unpacking"
        TryUnpack["try_unpack()<br/>Decompress if needed"]
        UefiMulti["UefiMulti::new()<br/>Parse firmware structure"]
    end
    
    subgraph "Component Extraction"
        IterFull["iter_full()<br/>Iterate images"]
        
        subgraph "Per-Image Processing"
            ForEach["for_each()"]
            ForEachVar["for_each_var()"]
            ForEachMicrocode["for_each_microcode()"]
            ForEachRaw["for_each_raw_section()"]
        end
    end
    
    subgraph "Identity and Deduplication"
        PrimaryComponents["PrimaryComponents<br/>SHA256-based dedup"]
        ModuleIdentity["ModuleIdentity<br/>bytes + GUID + depex"]
        ComponentID["ComponentIdentity<br/>Global + Primary IDs"]
    end
    
    subgraph "Metadata Construction"
        BuildMeta["BA2ComponentMetadataBuilder"]
        SetHashes["SHA256 hashing"]
        SetPath["Virtual path generation"]
        SetAttrs["Platform attributes"]
    end
    
    subgraph "Output"
        Modules["BTreeMap<Uuid, Module>"]
        Variables["BTreeMap<Uuid, Variable>"]
        Microcode["BTreeMap<Uuid, Microcode>"]
        RawSections["BTreeMap<Uuid, RawSection>"]
        DepGraph["PackageDependencyGraph"]
    end
    
    Input --> TryUnpack
    TryUnpack --> UefiMulti
    UefiMulti --> IterFull
    
    IterFull --> ForEach
    IterFull --> ForEachVar
    IterFull --> ForEachMicrocode
    IterFull --> ForEachRaw
    
    ForEach --> PrimaryComponents
    PrimaryComponents --> ModuleIdentity
    ModuleIdentity --> ComponentID
    
    ComponentID --> BuildMeta
    BuildMeta --> SetHashes
    BuildMeta --> SetPath
    BuildMeta --> SetAttrs
    
    SetAttrs --> Modules
    SetAttrs --> Variables
    SetAttrs --> Microcode
    SetAttrs --> RawSections
    SetAttrs --> DepGraph
```

**Sources:** [bias/src/loader/platform/efi.rs:121-494](), [bias-core/src/loader/efi.rs:264-501]()

### EFIFirmwareLoader

The `EFIFirmwareLoader` ([bias-core/src/loader/efi.rs:60-501]()) provides stateful firmware parsing:

**Initialization:**
```
EFIFirmwareLoader::new(ldb: LanguageDB)
  ├── modules: Vec<UefiModule>
  ├── variables: Vec<UefiNvramVar>
  ├── microcodes: Vec<MicrocodeInfo>
  ├── raw_sections: Vec<UefiData>
  └── guid_defined_sections: Vec<UefiSection>
```

**Loading Configuration** ([bias-core/src/loader/efi.rs:69-82]()):

| Option | Default | Purpose |
|--------|---------|---------|
| `unpack_firmware` | `true` | Decompress compressed firmware |
| `deduplicate` | `false` | Remove duplicate modules by hash |

**Sources:** [bias-core/src/loader/efi.rs:60-501]()

### EFIFirmwareSource

The `EFIFirmwareSource` ([bias/src/loader/platform/efi.rs:71-627]()) builds on `EFIFirmwareLoader` to create a complete package source:

**Component Filter Flags** ([bias/src/loader/platform/efi.rs:81-96]()):

```
EFIFirmwareSourceFilter:
  ├── MODULES           (0x0001)
  ├── MICROCODE         (0x0002)
  ├── RAW_SECTIONS      (0x0004)
  ├── NVRAM_VARIABLES   (0x0008)
  └── FIRMWARE_IMAGES   (0x0010)
```

When `FIRMWARE_IMAGES` is omitted, placeholder metadata is stored but firmware bytes are not retained ([bias/src/loader/platform/efi.rs:88-90]()).

**Deduplication Strategy** ([bias/src/loader/platform/efi.rs:318-347]()):

The deduplication hash includes:
- `SHA256(module.bytes() || module.guid() || module.depex_guids())`

This ensures that modules with identical code but different GUIDs or dependencies are treated as distinct.

**Sources:** [bias/src/loader/platform/efi.rs:71-627]()

### Module Type Detection

`EFIModule::object_kind()` ([bias/src/platform/efi/mod.rs:46-73]()) determines module type from PE subsystem:

| PE Subsystem | Module Type |
|--------------|-------------|
| 10-12 | `DxeDriver` |
| TE format | `PeiModule` |

Module type can also be explicitly provided via attributes ([bias/src/platform/efi/mod.rs:50-59]()).

**Sources:** [bias/src/platform/efi/mod.rs:34-73]()

---

## Binary Format Loaders

The platform system supports multiple binary formats through specialized loaders that integrate with the Ghidra decompiler and Fugue IR framework.

### EFI Binary Loader

The `EFILoader` ([bias-core/src/loader/efi.rs:503-596]()) handles PE and TE format binaries:

```mermaid
graph TB
    Input["Binary Bytes"]
    
    Parse["Object::parse()<br/>goblin parsing"]
    
    subgraph "Architecture Detection"
        DetectArch["Match COFF_MACHINE"]
        ARM64["ARM64 → AARCH64, 64-bit, v8A"]
        X86_64["X86_64 → x86, 64-bit, default"]
        X86["X86 → x86, 32-bit, default"]
    end
    
    subgraph "Translator Setup"
        LookupLang["LanguageDB::lookup()"]
        BuildLifter["LifterBuilder::build_or_cached()"]
        GetConvention["compiler_conventions().get('efi')"]
    end
    
    subgraph "Output"
        Lifter["Lifter<br/>IR translator + convention"]
        LoadedEFI["LoadedEFI<br/>Parsed binary + metadata"]
    end
    
    Input --> Parse
    Parse --> DetectArch
    
    DetectArch --> ARM64
    DetectArch --> X86_64
    DetectArch --> X86
    
    ARM64 --> LookupLang
    X86_64 --> LookupLang
    X86 --> LookupLang
    
    LookupLang --> BuildLifter
    BuildLifter --> GetConvention
    GetConvention --> Lifter
    
    Parse --> LoadedEFI
```

**Supported Architectures** ([bias-core/src/loader/efi.rs:543-548]()):

| COFF Machine | Processor | Bits | Variant |
|--------------|-----------|------|---------|
| `COFF_MACHINE_ARM64` | AARCH64 | 64 | v8A |
| `COFF_MACHINE_X86_64` | x86 | 64 | default |
| `COFF_MACHINE_X86` | x86 | 32 | default |

The loader requires the "efi" calling convention ([bias-core/src/loader/efi.rs:561-565]()) from the Ghidra translator's compiler conventions.

**Sources:** [bias-core/src/loader/efi.rs:503-596]()

### PE Loader

The standalone `PELoader` ([bias-core/src/loader/pe.rs:38-135]()) provides Windows PE support:

**Key Differences from EFI:**
- Configurable calling convention (default: "efi", can use "windows")
- Only supports x86/x86-64 architectures
- No TE format support

**Sources:** [bias-core/src/loader/pe.rs:1-275]()

### TE Loader

The `TELoader` ([bias-core/src/loader/te.rs:37-131]()) handles Terse Executable format:

**TE Format Characteristics:**
- Compact PE variant used in PEI phase
- Reduced headers for space efficiency
- Fixed "efi" calling convention
- Supports x86/x86-64 only

**Sources:** [bias-core/src/loader/te.rs:1-256]()

### Region and Relocation Handling

All loaders implement `LoadedBinary::for_each_region()` to expose memory regions with proper attributes:

**Region Processing** ([bias-core/src/loader/efi.rs:804-872]()):

```
For each section:
  ├── Check VirtualSize > 0
  ├── Validate bounds (no overflow)
  ├── Map raw bytes to virtual address
  ├── Pad with zeros if raw < virtual
  └── Apply relocations if present
```

**Relocation Types** ([bias-core/src/loader/efi.rs:890-961]()):

| Type | Operation | Size |
|------|-----------|------|
| `IMAGE_REL_BASED_ABSOLUTE` | No-op | - |
| `IMAGE_REL_BASED_HIGH` | Add rebase_shift >> 16 | 16-bit |
| `IMAGE_REL_BASED_LOW` | Add rebase_shift & 0xffff | 16-bit |
| `IMAGE_REL_BASED_HIGHLOW` | Add rebase_shift | 32-bit |
| `IMAGE_REL_BASED_DIR64` | Add rebase_shift | 64-bit |
| `IMAGE_REL_BASED_HIGHADJ` | Complex adjustment | 16-bit |

**Sources:** [bias-core/src/loader/efi.rs:798-1014]()

---

## Metadata Attribute System

The metadata attribute system provides extensible type-specific metadata for diverse component types beyond EFI.

### Generic Attribute Types

```mermaid
graph LR
    subgraph "Generic Attributes"
        Bytecode["BytecodeAttributes<br/>magic_string, extension"]
        Crypto["CryptoAttributes<br/>magic_string, extension"]
        Source["SourceCodeAttributes<br/>magic_string, extension"]
        Android["AndroidPackageAttributes<br/>magic_string, extension"]
        Java["JavaArchiveAttributes<br/>magic_string, extension"]
        Secret["SecretAttributes<br/>magic_string, extension"]
    end
    
    subgraph "Platform-Specific"
        EFIAttrs["EFI Attributes<br/>GUID, Depex, Architecture"]
    end
    
    subgraph "Common Metadata"
        BinaryMeta["BinaryLoaderMetadata<br/>Format, Entry point, Sections"]
        CompilerInfo["CompilerInformation<br/>Compiler detection"]
    end
```

**Sources:** [bias/src/loader/meta/bytecode.rs:1-27](), [bias/src/loader/meta/crypto.rs:1-27](), [bias/src/loader/meta/source.rs:1-27](), [bias/src/loader/meta/android.rs:1-27](), [bias/src/loader/meta/java.rs:1-27](), [bias/src/loader/meta/secrets.rs:1-27]()

### Attribute Construction Pattern

All generic attribute types follow a consistent pattern ([bias/src/loader/meta/bytecode.rs:3-26]()):

```
pub struct <Type>Attributes {
    magic_string: String,
    extension: String,
}

impl <Type>Attributes {
    pub fn new(magic_string, extension) -> Self
    pub fn magic_string(&self) -> &str
    pub fn extension(&self) -> &str
}
```

This pattern allows file type identification based on magic bytes and extension matching.

**Sources:** [bias/src/loader/meta/bytecode.rs:1-27]()

### EFI-Specific Metadata

EFI metadata is more complex due to firmware-specific requirements ([bias/src/loader/meta/efi.rs:16-212]()):

**EFIModuleAttributes Structure:**

| Field | Type | Serialization |
|-------|------|---------------|
| `guid` | `Uuid` | Standard UUID |
| `kind` | `EFIModuleType` | Enum string |
| `depex` | `Vec<DepExOpcode>` | Custom ([bias/src/loader/meta/efi.rs:354-479]()) |
| `architecture` | `Option<ArchitectureDef>` | Custom ([bias/src/loader/util.rs]()) |
| `loader_metadata` | `Option<BinaryLoaderMetadata>` | Nested struct |
| `compiler_information` | `Compilers` | Set of compiler info |

The DEPEX serialization ([bias/src/loader/meta/efi.rs:427-479]()) converts between:
- Simple opcodes → strings: `"And"`, `"Or"`, `"End"`
- GUID opcodes → maps: `{"Push": "12345678-..."}`, `{"Before": "..."}`, `{"After": "..."}`

**Sources:** [bias/src/loader/meta/efi.rs:1-480]()

### Attribute Application Flow

```mermaid
graph TB
    SourceAttrs["Source Attributes<br/>Platform-specific enums"]
    
    Builder["PlatformBuilder::push()"]
    
    LoaderContainer["LoaderContainer<br/>Type-erased storage"]
    
    TypedRetrieve["get_attr::<T>()<br/>UUID-based retrieval"]
    
    Pipeline["Analysis Pipeline"]
    
    SourceAttrs --> Builder
    Builder --> LoaderContainer
    LoaderContainer --> TypedRetrieve
    TypedRetrieve --> Pipeline
    
    UUIDs["Typed Attributes<br/>Each has unique UUID"]
    
    UUIDs -.defines.-> TypedRetrieve
```

Each typed attribute ([bias/src/platform/efi/mod.rs:512-790]()) is marked with `ProvidesStaticType` and assigned a unique UUID constant:

```
impl<'a> LoaderAttribute<'a> for EFIComponentGuid {
    const UUID: Uuid = uuid("A6EBEDF0-4C2A-4A59-9346-A4A5963664B4");
}
```

This enables type-safe retrieval without runtime type information.

**Sources:** [bias/src/platform/efi/mod.rs:512-790]()

---

## Typed Attribute Reference

### EFI Component Attributes

| Attribute Type | UUID | Data Type | Purpose |
|----------------|------|-----------|---------|
| `EFIComponentName` | `EEED4203-...` | `&str` | Module name |
| `EFIComponentKind` | `A973FADF-...` | `EFIModuleType` | Module type |
| `EFIComponentGuid` | `A6EBEDF0-...` | `Uuid` | EFI GUID |
| `EFIComponentDepex` | `CC9041B7-...` | `&[DepExOpcode]` | Dependencies |
| `EFIComponentArch` | `<varies>` | `&ArchitectureDef` | Architecture |

### EFI Microcode Attributes

| Attribute Type | UUID | Data Type | Purpose |
|----------------|------|-----------|---------|
| `EFIMicrocodeDate` | `72F802BA-...` | `&str` | Release date |
| `EFIMicrocodeCpuSignature` | `12299358-...` | `u32` | CPU model |
| `EFIMicrocodeUpdateRevision` | `2D843C3D-...` | `u32` | Patch version |
| `EFIMicrocodeProcessorFlags` | `3ADE1A47-...` | `u8` | Intel flags |

### EFI Variable Attributes

| Attribute Type | UUID | Data Type | Purpose |
|----------------|------|-----------|---------|
| `EFIVariableName` | `9ED1F742-...` | `&str` | Variable name |
| `EFIVariableGuid` | `407479F4-...` | `Uuid` | Namespace GUID |
| `EFIVariableAttrs` | `027EC9CE-...` | `u32` | EFI attributes |
| `EFIVariableVarType` | `89F18E6E-...` | `EFINvramVarType` | Variable type |

### EFI Raw Section Attributes

| Attribute Type | UUID | Data Type | Purpose |
|----------------|------|-----------|---------|
| `EFIRawSectionName` | `1AA70F15-...` | `&str` | Section name |
| `EFIRawSectionGuid` | `D0E83D0D-...` | `Uuid` | Section GUID |

**Sources:** [bias/src/platform/efi/mod.rs:512-790]()

---

# Page: Ghidra Decompiler Engine

# Ghidra Decompiler Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc](bias-core/cxx/decompiler/ghidra/decompile/emulate.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh](bias-core/cxx/decompiler/ghidra/decompile/emulate.hh)
- [bias-core/cxx/decompiler/ghidra/decompile/flow.cc](bias-core/cxx/decompiler/ghidra/decompile/flow.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_op.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_op.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/graph.cc](bias-core/cxx/decompiler/ghidra/decompile/graph.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/options.cc](bias-core/cxx/decompiler/ghidra/decompile/options.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/printjava.cc](bias-core/cxx/decompiler/ghidra/decompile/printjava.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/printlanguage.cc](bias-core/cxx/decompiler/ghidra/decompile/printlanguage.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc](bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/translate.cc](bias-core/cxx/decompiler/ghidra/decompile/translate.cc)

</details>



## Purpose and Scope

The Ghidra Decompiler Engine is a C++ implementation providing binary-to-source translation capabilities within the VulHunt analysis system. This engine translates machine instructions into P-code intermediate representation (IR), performs control-flow and data-flow analysis, and generates decompiled source code. The engine is embedded within the `bias-core` Rust framework (see [Project and ICFG Construction](#5.1)) and interfaces with higher-level analysis components.

This page covers the core decompilation engine implementation in C++. For information about the Rust analysis framework that uses this engine, see [Rust Analysis Framework](#5). For P-code IR semantics and transformations, see [P-code IR and Semantics](#4.1).

## Architecture Overview

The Ghidra decompiler implements a multi-stage pipeline that transforms binary instructions into structured high-level code:

```mermaid
graph TB
    subgraph Input["Input Layer"]
        Binary["Binary Instructions<br/>(Machine Code)"]
        Sleigh["Sleigh Specifications<br/>(.slaspec files)"]
    end
    
    subgraph Translation["Translation Layer"]
        Translate["Translate Class<br/>oneInstruction()"]
        Emitter["PcodeEmit<br/>IR Generation"]
    end
    
    subgraph IR["P-code IR Layer"]
        PcodeOpBank["PcodeOpBank<br/>Operation Storage"]
        VarnodeBank["VarnodeBank<br/>Variable Storage"]
        Funcdata["Funcdata<br/>Function Container"]
    end
    
    subgraph Analysis["Analysis Layer"]
        FlowInfo["FlowInfo<br/>Control Flow Tracing"]
        BlockGraph["BlockGraph<br/>CFG Structure"]
        Heritage["Heritage<br/>SSA Construction"]
    end
    
    subgraph Output["Output Layer"]
        PrintLanguage["PrintLanguage<br/>Code Formatting"]
        EmitPrettyPrint["EmitPrettyPrint<br/>Token Emission"]
        Decompiled["Decompiled Code"]
    end
    
    Binary --> Translate
    Sleigh --> Translate
    Translate --> Emitter
    Emitter --> PcodeOpBank
    Emitter --> VarnodeBank
    PcodeOpBank --> Funcdata
    VarnodeBank --> Funcdata
    Funcdata --> FlowInfo
    FlowInfo --> BlockGraph
    BlockGraph --> Heritage
    Heritage --> PrintLanguage
    PrintLanguage --> EmitPrettyPrint
    EmitPrettyPrint --> Decompiled
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/translate.cc:407-425](), [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:20-76](), [bias-core/cxx/decompiler/ghidra/decompile/funcdata_op.cc:1-50]()

## Core Data Structures

### Funcdata Container

The `Funcdata` class is the central container for all decompilation data for a single function. It owns and coordinates all analysis components:

```mermaid
graph TB
    Funcdata["Funcdata<br/>Main Function Container"]
    
    subgraph Storage["Storage Banks"]
        VarnodeBank["VarnodeBank<br/>vbank member"]
        PcodeOpBank["PcodeOpBank<br/>obank member"]
    end
    
    subgraph CFG["Control Flow"]
        BlockGraph["BlockGraph<br/>bblocks member"]
        JumpTables["vector&lt;JumpTable*&gt;<br/>jumpvec member"]
    end
    
    subgraph Symbols["Symbol Management"]
        ScopeLocal["ScopeLocal<br/>localmap member"]
        HighVariables["HighVariable Objects"]
    end
    
    subgraph Analysis["Analysis State"]
        Heritage["Heritage<br/>heritage member"]
        FuncCallSpecs["vector&lt;FuncCallSpecs*&gt;<br/>qlst member"]
    end
    
    Funcdata --> VarnodeBank
    Funcdata --> PcodeOpBank
    Funcdata --> BlockGraph
    Funcdata --> JumpTables
    Funcdata --> ScopeLocal
    Funcdata --> Heritage
    Funcdata --> FuncCallSpecs
    VarnodeBank --> HighVariables
```

**Key Methods:**

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `newVarnode()` | Allocate new Varnode | [funcdata_varnode.cc:148-169]() |
| `newOp()` | Allocate new PcodeOp | [funcdata_op.cc:297-301]() |
| `opSetOpcode()` | Set operation type | [funcdata_op.cc:25-33]() |
| `opSetInput()` | Connect Varnode to PcodeOp | [funcdata_op.cc:104-125]() |
| `opSetOutput()` | Set PcodeOp output | [funcdata_op.cc:70-87]() |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc:16-100](), [bias-core/cxx/decompiler/ghidra/decompile/funcdata_op.cc:20-100]()

### Varnode and PcodeOp

Varnodes represent SSA-form variables while PcodeOps represent operations on them:

```mermaid
graph LR
    subgraph VarnodeProperties["Varnode Properties"]
        Address["Address<br/>(space, offset)"]
        Size["size: int4"]
        Flags["flags: uint4<br/>input, written, etc."]
        Type["Datatype*"]
        Cover["Cover*<br/>liveness info"]
    end
    
    subgraph VarnodeLinks["Varnode Connections"]
        Def["def: PcodeOp*<br/>defining operation"]
        Descend["descend: list&lt;PcodeOp*&gt;<br/>uses of this varnode"]
        High["high: HighVariable*"]
    end
    
    subgraph PcodeOpProperties["PcodeOp Properties"]
        OpCode["opcode: OpCode<br/>CPUI_* operation"]
        SeqNum["start: SeqNum<br/>address + time"]
        Inputs["inrefs: vector&lt;Varnode*&gt;"]
        Output["output: Varnode*"]
        Parent["parent: BlockBasic*"]
    end
    
    Def --> PcodeOpProperties
    Descend --> PcodeOpProperties
    Output --> VarnodeProperties
    Inputs --> VarnodeProperties
```

**Varnode Creation Pattern:**

```
Funcdata::newVarnode(size, address, datatype)
  → VarnodeBank::create()
  → assignHigh() [if high-level analysis enabled]
  → queryProperties() [check for symbol mapping]
```

**PcodeOp Lifecycle:**

```
Funcdata::newOp(inputs, address)
  → PcodeOpBank::create()
  → opSetOpcode(op, CPUI_*)
  → opSetInput(op, vn, slot) [for each input]
  → opSetOutput(op, outvn)
  → opInsert(op, basicblock, position)
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc:25-169](), [bias-core/cxx/decompiler/ghidra/decompile/funcdata_op.cc:25-142]()

## Translation Pipeline

### Sleigh Processor Specification

The Sleigh language defines processor semantics through `.slaspec` files, which are parsed into symbol tables and semantic templates:

```mermaid
graph TB
    subgraph Input["Sleigh Input"]
        SlaSpec[".slaspec Files<br/>Processor Definitions"]
        XMLConfig["XML Configuration<br/>Architecture Specs"]
    end
    
    subgraph Parsing["Parsing Layer"]
        SleighBase["SleighBase<br/>Base Translation"]
        SymbolTable["SymbolTable<br/>Symbol Management"]
        TokenPattern["TokenPattern<br/>Instruction Matching"]
    end
    
    subgraph Symbols["Symbol Types"]
        VarnodeSymbol["VarnodeSymbol<br/>Register Definitions"]
        OperandSymbol["OperandSymbol<br/>Instruction Operands"]
        SubtableSymbol["SubtableSymbol<br/>Instruction Tables"]
        ValueSymbol["ValueSymbol<br/>Computed Values"]
    end
    
    subgraph Semantics["Semantic Templates"]
        ConstructTpl["ConstructTpl<br/>Constructor Templates"]
        OpTpl["OpTpl<br/>Operation Templates"]
        VarnodeTpl["VarnodeTpl<br/>Varnode Templates"]
    end
    
    SlaSpec --> SleighBase
    XMLConfig --> SleighBase
    SleighBase --> SymbolTable
    SymbolTable --> VarnodeSymbol
    SymbolTable --> OperandSymbol
    SymbolTable --> SubtableSymbol
    SymbolTable --> ValueSymbol
    SubtableSymbol --> ConstructTpl
    ConstructTpl --> OpTpl
    OpTpl --> VarnodeTpl
```

**Key Symbol Classes:**

| Symbol Type | Purpose | File Reference |
|-------------|---------|----------------|
| `VarnodeSymbol` | Defines registers and memory locations | [slghsymbol.cc:1020-1100]() |
| `OperandSymbol` | Defines instruction operands | [slghsymbol.cc:1102-1200]() |
| `SubtableSymbol` | Groups instruction variants | [slghsymbol.cc:1300-1400]() |
| `ValueSymbol` | Computed pattern values | [slghsymbol.cc:481-539]() |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc:24-630]()

### Instruction Translation Process

The `Translate` class and its derivatives convert machine instructions to P-code:

```mermaid
graph TB
    subgraph InstructionFlow["Translation Flow"]
        Start["oneInstruction(emit, addr)"]
        Decode["Decode Instruction Bytes"]
        Match["Match Constructor Pattern"]
        BuildPcode["Build P-code Template"]
        EmitOps["Emit P-code Operations"]
    end
    
    subgraph Emitters["PcodeEmit Types"]
        PcodeEmitCache["PcodeEmitCache<br/>Cache ops for emulation"]
        PcodeEmitFd["PcodeEmitFd<br/>Emit to Funcdata"]
    end
    
    subgraph Output["Generated P-code"]
        VarnodeData["VarnodeData<br/>(space, offset, size)"]
        PcodeOpRaw["PcodeOpRaw<br/>Operation + inputs"]
    end
    
    Start --> Decode
    Decode --> Match
    Match --> BuildPcode
    BuildPcode --> EmitOps
    EmitOps --> PcodeEmitCache
    EmitOps --> PcodeEmitFd
    PcodeEmitCache --> VarnodeData
    PcodeEmitCache --> PcodeOpRaw
    PcodeEmitFd --> VarnodeData
    PcodeEmitFd --> PcodeOpRaw
```

**Translation Methods:**

```
Translate::oneInstruction(emitter, address)
  1. Read instruction bytes from LoadImage
  2. Decode using Sleigh patterns
  3. Instantiate ConstructTpl with operand values
  4. Generate OpTpl list
  5. Call emitter.dump() for each operation
  → Returns instruction length
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/translate.cc:1-300]()

## Control Flow Analysis

### FlowInfo - Instruction Tracing

The `FlowInfo` class traces control flow through instructions to build the initial function structure:

```mermaid
graph TB
    subgraph FlowState["FlowInfo State"]
        AddressList["addrlist: list&lt;Address&gt;<br/>Addresses to process"]
        Visited["visited: map&lt;Address,VisitStat&gt;<br/>Already processed"]
        TableList["tablelist: vector&lt;PcodeOp*&gt;<br/>BRANCHIND ops"]
        InjectList["injectlist: vector&lt;PcodeOp*&gt;<br/>CALLOTHER injections"]
    end
    
    subgraph Processing["Flow Processing"]
        Fallthru["fallthru()<br/>Follow sequential flow"]
        ProcessInsn["processInstruction()<br/>Translate and analyze"]
        XrefControl["xrefControlFlow()<br/>Handle branches/calls"]
    end
    
    subgraph BranchTypes["Branch Handling"]
        BRANCH["CPUI_BRANCH<br/>Direct branch"]
        CBRANCH["CPUI_CBRANCH<br/>Conditional branch"]
        BRANCHIND["CPUI_BRANCHIND<br/>Indirect branch (switch)"]
        CALL["CPUI_CALL<br/>Function call"]
        RETURN["CPUI_RETURN<br/>Return from function"]
    end
    
    AddressList --> Fallthru
    Fallthru --> ProcessInsn
    ProcessInsn --> XrefControl
    XrefControl --> BRANCH
    XrefControl --> CBRANCH
    XrefControl --> BRANCHIND
    XrefControl --> CALL
    XrefControl --> RETURN
    BRANCH --> AddressList
    CBRANCH --> AddressList
    BRANCHIND --> TableList
```

**Flow Tracing Algorithm:**

```
FlowInfo::generateOps()
  while !addrlist.empty():
    1. Pop address from addrlist
    2. Check if already visited
    3. Find fallthru boundary
    4. Loop: processInstruction()
       - Translate instruction
       - xrefControlFlow() examines opcodes
       - BRANCH/CBRANCH → add target to addrlist
       - CALL → setupCallSpecs()
       - BRANCHIND → add to tablelist for later
    5. Continue until no fallthru or boundary hit
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:84-582]()

### BlockGraph - CFG Construction

After control flow is traced, the `BlockGraph` organizes PcodeOps into basic blocks:

```mermaid
graph TB
    subgraph BlockTypes["Block Types"]
        BlockBasic["BlockBasic<br/>Sequential ops"]
        BlockCopy["BlockCopy<br/>Entry/exit blocks"]
        BlockGoto["BlockGoto<br/>Unstructured jumps"]
        BlockList["BlockList<br/>Sequential composition"]
        BlockCondition["BlockCondition<br/>If-then-else"]
    end
    
    subgraph BlockStructure["Block Structure"]
        InEdges["intothis: vector&lt;FlowBlock*&gt;<br/>Incoming edges"]
        OutEdges["outofthis: vector&lt;FlowBlock*&gt;<br/>Outgoing edges"]
        OpList["list&lt;PcodeOp*&gt; op<br/>(BlockBasic only)"]
    end
    
    subgraph Analysis["CFG Analysis"]
        CalcDom["calcForwardDominator()<br/>Dominance tree"]
        StructLoops["structureLoops()<br/>Loop detection"]
        BuildCopy["buildCopy()<br/>Structured hierarchy"]
    end
    
    BlockBasic --> InEdges
    BlockBasic --> OutEdges
    BlockBasic --> OpList
    InEdges --> CalcDom
    OutEdges --> CalcDom
    CalcDom --> StructLoops
    StructLoops --> BuildCopy
```

**Block Creation Process:**

```
Funcdata::blockRemoveInternal() / opInsert() flow:
  1. PcodeOps marked with startbasic flag during flow tracing
  2. BlockGraph::buildCopy() creates BlockBasic for each run
  3. Edges added based on branch targets
  4. structureLoops() identifies loop structures
  5. calcForwardDominator() builds dominance tree
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:21-400]()

## Emulation Framework

The decompiler includes a P-code emulation engine for concrete execution:

```mermaid
graph TB
    subgraph EmulateBase["Emulate Base Classes"]
        Emulate["Emulate Interface<br/>executeCurrentOp()"]
        EmulateMemory["EmulateMemory<br/>Memory-based execution"]
        EmulatePcodeCache["EmulatePcodeCache<br/>Cached instruction execution"]
    end
    
    subgraph MemoryState["Memory State"]
        MemoryBank["MemoryBank<br/>Address space storage"]
        MemoryPageOverlay["MemoryPageOverlay<br/>Page-based storage"]
        LoadImage["LoadImage<br/>Read binary data"]
    end
    
    subgraph Execution["Execution Flow"]
        SetExecAddr["setExecuteAddress(addr)"]
        CreateInsn["createInstruction()<br/>Translate to p-code"]
        ExecuteOp["executeCurrentOp()<br/>Execute single op"]
        Fallthru["fallthruOp()<br/>Advance to next op"]
    end
    
    subgraph OpTypes["Operation Handlers"]
        ExecuteUnary["executeUnary()"]
        ExecuteBinary["executeBinary()"]
        ExecuteLoad["executeLoad()"]
        ExecuteStore["executeStore()"]
        ExecuteBranch["executeBranch()"]
    end
    
    Emulate --> EmulateMemory
    EmulateMemory --> EmulatePcodeCache
    EmulatePcodeCache --> MemoryState
    MemoryState --> MemoryBank
    MemoryState --> LoadImage
    
    SetExecAddr --> CreateInsn
    CreateInsn --> ExecuteOp
    ExecuteOp --> ExecuteUnary
    ExecuteOp --> ExecuteBinary
    ExecuteOp --> ExecuteLoad
    ExecuteOp --> ExecuteStore
    ExecuteOp --> ExecuteBranch
    ExecuteOp --> Fallthru
```

**Emulation Execution Loop:**

```
EmulatePcodeCache::executeInstruction()
  1. Check address breakpoints
  2. Loop until instruction complete:
     - executeCurrentOp() dispatches by opcode
     - For CPUI_BRANCH: executeBranch() updates PC
     - For CPUI_LOAD: executeLoad() reads memory
     - For CPUI_INT_ADD: executeBinary() performs add
     - fallthruOp() advances to next op
  3. Repeat for next instruction
```

**BreakTable Integration:**

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `BreakTable` | Base class for breakpoint management | [emulate.hh:39-67]() |
| `BreakTableCallBack` | Concrete breakpoint implementation | [emulate.hh:139-161]() |
| `BreakCallBack` | Individual breakpoint handler | [emulate.hh:79-88]() |
| `registerPcodeCallback()` | Register op-based breakpoint | [emulate.cc:25-38]() |
| `registerAddressCallback()` | Register address-based breakpoint | [emulate.cc:45-50]() |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc:1-460](), [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh:1-270]()

## Output Generation

### PrintLanguage Framework

The decompiler generates source code through a multi-stage printing pipeline:

```mermaid
graph TB
    subgraph PrintLanguage["PrintLanguage Base"]
        RPN["RPN Stack<br/>revpol: vector&lt;ReversePolish&gt;"]
        NodePending["nodepend: vector&lt;NodePending&gt;<br/>Varnodes to process"]
        OpTokens["OpToken definitions<br/>Operator precedence"]
    end
    
    subgraph Languages["Language Implementations"]
        PrintC["PrintC<br/>C language output"]
        PrintJava["PrintJava<br/>Java language output"]
    end
    
    subgraph EmitLayer["Emission Layer"]
        EmitPrettyPrint["EmitPrettyPrint<br/>Token formatting"]
        EmitMarkup["EmitMarkup<br/>Syntax highlighting"]
    end
    
    subgraph Methods["Key Methods"]
        PushOp["pushOp(token, op)"]
        PushVn["pushVn(varnode, op, mods)"]
        PushAtom["pushAtom(atom)"]
        Recurse["recurse()<br/>Process pending nodes"]
    end
    
    PrintLanguage --> PrintC
    PrintLanguage --> PrintJava
    PrintC --> EmitPrettyPrint
    PrintJava --> EmitPrettyPrint
    EmitPrettyPrint --> EmitMarkup
    
    PushOp --> RPN
    PushVn --> NodePending
    PushAtom --> RPN
    Recurse --> RPN
```

**RPN Printing Algorithm:**

```
PrintLanguage expression printing:
  1. pushVn(output_varnode) → adds to nodepend
  2. recurse() processes nodepend FIFO:
     - If varnode.isImplied():
       a. Get defining op
       b. pushOp(op.token) → adds to revpol stack
       c. For each input: pushVn(input)
     - Else:
       pushAtom(varnode_name)
  3. As atoms pushed, revpol stack unwinds
  4. emitOp() / emitAtom() send to EmitPrettyPrint
  5. EmitPrettyPrint handles:
     - Line breaking at maxLineWidth
     - Indentation
     - Parenthesis matching (id tracking)
```

**Token Precedence and Association:**

| OpToken Type | Usage | Example |
|--------------|-------|---------|
| `binary` | Infix operators | `+`, `-`, `*`, `/` |
| `unary_prefix` | Prefix operators | `!`, `~`, `-` |
| `postsurround` | Postfix with delimiter | `[]`, `()` (function call) |
| `presurround` | Prefix with delimiter | `(type)` (cast) |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/printlanguage.cc:21-600](), [bias-core/cxx/decompiler/ghidra/decompile/printjava.cc:1-350]()

## Integration with Rust Framework

The C++ decompiler engine is embedded within the Rust `bias-core` framework through FFI bindings:

```mermaid
graph TB
    subgraph RustLayer["Rust Layer (bias-core)"]
        Project["Project<br/>High-level analysis"]
        Lifter["Lifter<br/>Binary → IR translation"]
        ICFGBuilder["ICFGBuilder<br/>Graph construction"]
    end
    
    subgraph CXXBridge["C++ Bridge"]
        GhidraFFI["ghidra_ffi module<br/>Rust bindings"]
        CXXBindings["cxx crate<br/>Safe FFI"]
    end
    
    subgraph GhidraEngine["Ghidra C++ Engine"]
        Funcdata_CXX["Funcdata<br/>Function analysis"]
        Translate_CXX["Translate<br/>Instruction decode"]
        Architecture_CXX["Architecture<br/>Processor config"]
    end
    
    subgraph DataFlow["Data Flow"]
        BinaryBytes["Binary Bytes"]
        PcodeIR["P-code IR"]
        DecompiledC["Decompiled C Code"]
    end
    
    Project --> Lifter
    Lifter --> GhidraFFI
    GhidraFFI --> CXXBindings
    CXXBindings --> Funcdata_CXX
    CXXBindings --> Translate_CXX
    CXXBindings --> Architecture_CXX
    
    BinaryBytes --> Translate_CXX
    Translate_CXX --> PcodeIR
    Funcdata_CXX --> DecompiledC
    
    PcodeIR --> ICFGBuilder
```

**FFI Interaction Pattern:**

```
Rust Analysis Flow:
  1. Project::build_icfg() creates ICFG graph
  2. For each function:
     a. Lifter::lift_function() calls C++ via FFI
     b. C++ Translate::oneInstruction() generates p-code
     c. P-code operations returned to Rust
     d. ICFGBuilder builds Rust graph from p-code
  3. Rust analyses operate on graph:
     - ReachingStackDefs (see [Dataflow Analyses](#5.2))
     - TableRecovery for switch statements
```

**Key Configuration Classes:**

| Class | Purpose | Usage |
|-------|---------|-------|
| `Architecture` | Processor configuration | Loaded from `.sla` spec files |
| `ContextDatabase` | Processor context | Tracks register contexts |
| `LoadImage` | Binary data access | Reads instruction bytes |
| `OptionDatabase` | Analysis options | Configures decompiler behavior |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/options.cc:1-250](), [bias-core/cxx/decompiler/ghidra/decompile/translate.cc:200-550]()

## Address Space Management

The decompiler manages multiple address spaces for different types of storage:

```mermaid
graph TB
    subgraph AddrSpaceManager["AddrSpaceManager"]
        SpaceList["baselist: vector&lt;AddrSpace*&gt;"]
        NameIndex["name_tree: map"]
        ShortcutIndex["shortcut_tree: map"]
    end
    
    subgraph SpaceTypes["Address Space Types"]
        ProcessorSpace["IPTR_PROCESSOR<br/>RAM, ROM"]
        ConstantSpace["IPTR_CONSTANT<br/>Immediate values"]
        UniqueSpace["IPTR_UNIQUE<br/>Temporaries"]
        SpacebaseSpace["IPTR_SPACEBASE<br/>Stack, virtual"]
        JoinSpace["IPTR_JOIN<br/>Register pairs"]
        FspecSpace["IPTR_FSPEC<br/>Call specs"]
        IopSpace["IPTR_IOP<br/>PcodeOp refs"]
    end
    
    subgraph SpecialSpaces["Specialized Spaces"]
        StackSpace["Stack Space<br/>hasbaseregister=true"]
        OverlaySpace["OverlaySpace<br/>Alternate view"]
        OtherSpace["OtherSpace<br/>External"]
    end
    
    AddrSpaceManager --> SpaceList
    SpaceList --> ProcessorSpace
    SpaceList --> ConstantSpace
    SpaceList --> UniqueSpace
    SpaceList --> SpacebaseSpace
    SpaceList --> JoinSpace
    SpaceList --> FspecSpace
    SpaceList --> IopSpace
    
    SpacebaseSpace --> StackSpace
    ProcessorSpace --> OverlaySpace
    ProcessorSpace --> OtherSpace
```

**Space Characteristics:**

| Space Type | Addressable | Word Size | Truncation |
|------------|-------------|-----------|------------|
| Processor (RAM) | Yes | 1-8 bytes | Configurable |
| Constant | No | 1 byte | None |
| Unique | No | 1 byte | None |
| Spacebase (Stack) | Virtual | Matches base | Matches register |
| Join | No | 1 byte | None |

**Stack Space Configuration:**

```
SpacebaseSpace setup:
  1. Defined in .sla or .cspec as <space_base>
  2. setBaseRegister(register_data, truncSize, stackGrowth)
     - register_data: location of stack pointer
     - truncSize: effective address bits
     - stackGrowth: true if grows negatively
  3. Offsets relative to stack pointer value
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/translate.cc:47-260]()

---

# Page: P-code IR and Semantics

# P-code IR and Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc](bias-core/cxx/decompiler/ghidra/decompile/emulate.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh](bias-core/cxx/decompiler/ghidra/decompile/emulate.hh)
- [bias-core/cxx/decompiler/ghidra/decompile/flow.cc](bias-core/cxx/decompiler/ghidra/decompile/flow.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/merge.cc](bias-core/cxx/decompiler/ghidra/decompile/merge.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/prettyprint.cc](bias-core/cxx/decompiler/ghidra/decompile/prettyprint.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/semantics.cc](bias-core/cxx/decompiler/ghidra/decompile/semantics.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/semantics.hh](bias-core/cxx/decompiler/ghidra/decompile/semantics.hh)
- [bias-core/cxx/decompiler/ghidra/decompile/sleighbase.cc](bias-core/cxx/decompiler/ghidra/decompile/sleighbase.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/translate.cc](bias-core/cxx/decompiler/ghidra/decompile/translate.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/unionresolve.cc](bias-core/cxx/decompiler/ghidra/decompile/unionresolve.cc)

</details>



## Purpose and Scope

This document describes the P-code intermediate representation (IR) used throughout the Ghidra decompiler engine, focusing on the core data structures, semantic template system, and execution model. P-code is a processor-independent IR that machine instructions are translated into during analysis.

Topics covered include:
- **Funcdata**: The container managing all p-code operations and variables for a function
- **Varnodes**: SSA-form variables in the IR
- **PcodeOp**: Individual operations in the IR
- **Semantic Templates**: `ConstructTpl`, `OpTpl`, `VarnodeTpl` used to generate p-code from SLEIGH specifications
- **Emulation Framework**: Classes for executing p-code operations

For information about how SLEIGH specifications define processor semantics, see [Language Specifications and Parsers](#4.3). For control-flow transformations applied to p-code, see [Control Flow and Transformations](#4.4). For the Rust-based analysis framework that consumes this IR, see [Rust Analysis Framework](#5).

---

## P-code Intermediate Representation Overview

P-code is a register-transfer language (RTL) that serves as a processor-independent intermediate representation. Machine instructions are translated into sequences of p-code operations during the initial stages of analysis. Each p-code operation (`PcodeOp`) reads from and writes to temporary variables called `Varnodes`.

### Key Characteristics

| Property | Description |
|----------|-------------|
| **Form** | Static Single Assignment (SSA) |
| **Operations** | Fixed set of opcodes (CPUI_COPY, CPUI_INT_ADD, CPUI_LOAD, etc.) |
| **Variables** | Varnodes representing storage locations or temporary values |
| **Address Spaces** | Operations reference multiple address spaces (register, RAM, unique, constant) |
| **Semantics** | Defined by SLEIGH specifications for each processor |

Sources: [bias-core/cxx/decompiler/ghidra/decompile/opcodes.hh]()

### Common P-code Opcodes

The IR uses a fixed set of opcodes defined in the `OpCode` enumeration. Examples include:

- **Data Movement**: `CPUI_COPY`, `CPUI_LOAD`, `CPUI_STORE`
- **Arithmetic**: `CPUI_INT_ADD`, `CPUI_INT_SUB`, `CPUI_INT_MULT`, `CPUI_INT_DIV`
- **Logical**: `CPUI_INT_AND`, `CPUI_INT_OR`, `CPUI_INT_XOR`
- **Control Flow**: `CPUI_BRANCH`, `CPUI_CBRANCH`, `CPUI_BRANCHIND`, `CPUI_CALL`, `CPUI_RETURN`
- **SSA**: `CPUI_MULTIEQUAL`, `CPUI_INDIRECT`

Sources: [bias-core/cxx/decompiler/ghidra/decompile/op.hh]()

---

## Core IR Data Structures

### Component Relationships

```mermaid
graph TB
    Funcdata["Funcdata<br/>(IR Container)"]
    VarnodeBank["VarnodeBank<br/>(Varnode storage)"]
    PcodeOpBank["PcodeOpBank<br/>(PcodeOp storage)"]
    BlockGraph["BlockGraph<br/>(CFG)"]
    
    Varnode["Varnode<br/>(SSA variable)"]
    PcodeOp["PcodeOp<br/>(Operation)"]
    HighVariable["HighVariable<br/>(Merged Varnodes)"]
    BlockBasic["BlockBasic<br/>(Basic Block)"]
    
    Funcdata -->|"manages"| VarnodeBank
    Funcdata -->|"manages"| PcodeOpBank
    Funcdata -->|"manages"| BlockGraph
    
    VarnodeBank -->|"stores"| Varnode
    PcodeOpBank -->|"stores"| PcodeOp
    BlockGraph -->|"contains"| BlockBasic
    
    PcodeOp -->|"reads/writes"| Varnode
    BlockBasic -->|"contains"| PcodeOp
    Varnode -->|"grouped into"| HighVariable
    
    Varnode -->|"getDef()"| PcodeOp
    PcodeOp -->|"getOut()"| Varnode
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/funcdata.hh]()

### Funcdata: The IR Container

The `Funcdata` class is the central container for all p-code analysis of a single function. It manages:

- **Varnodes**: Stored in `VarnodeBank vbank`
- **P-code Operations**: Stored in `PcodeOpBank obank`
- **Control Flow Graph**: Stored in `BlockGraph bblocks`
- **Symbols**: Via `ScopeLocal *localmap`
- **Call Sites**: Via `vector<FuncCallSpecs *> qlst`

Key Methods:

| Method | Purpose |
|--------|---------|
| `newVarnode()` | Create a new unattached Varnode |
| `newConstant()` | Create a constant Varnode |
| `newUnique()` | Allocate temporary storage in unique space |
| `newVarnodeOut()` | Create Varnode as output of a PcodeOp |
| `newOp()` | Create a new PcodeOp |
| `opSetOpcode()` | Set the opcode of a PcodeOp |
| `opSetInput()` | Connect input Varnode to PcodeOp |

Sources: [bias-core/cxx/decompiler/ghidra/decompile/funcdata.hh](), [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc:66-95]()

### Varnode: SSA Variables

A `Varnode` represents a specific storage location at a specific point in the program. Each Varnode has:

| Property | Description |
|----------|-------------|
| `loc` | Address (space + offset) |
| `size` | Size in bytes |
| `def` | PcodeOp that defines this Varnode (or NULL for inputs) |
| `descend` | List of PcodeOps that read this Varnode |
| `high` | HighVariable grouping related Varnodes |
| `flags` | Property bits (input, written, constant, etc.) |

Varnode creation example from code:

```cpp
// Creating a constant Varnode (size 4, value 0x1000)
Varnode *vn = funcdata.newConstant(4, 0x1000);

// Creating a temporary in unique space
Varnode *temp = funcdata.newUnique(8);

// Creating a Varnode as output of an operation
PcodeOp *op = funcdata.newOp(2, addr);
Varnode *out = funcdata.newVarnodeOut(4, registerAddr, op);
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc:66-140]()

### PcodeOp: Operations

A `PcodeOp` represents a single operation in the IR. Structure:

| Field | Description |
|-------|-------------|
| `opcode` | OpCode enumeration value |
| `inrefs` | Array of input Varnodes |
| `output` | Output Varnode (may be NULL) |
| `parent` | BlockBasic containing this op |
| `start` | SeqNum identifying this op uniquely |

Sources: [bias-core/cxx/decompiler/ghidra/decompile/op.hh]()

---

## Varnode Management in Funcdata

The `Funcdata` class provides multiple factory methods for creating Varnodes with different properties and initialization states.

### Varnode Creation Methods

```mermaid
graph LR
    Funcdata["Funcdata"]
    
    newConstant["newConstant(size, val)<br/>→ Constant Varnode"]
    newUnique["newUnique(size)<br/>→ Temporary Varnode"]
    newVarnode["newVarnode(size, addr)<br/>→ Free Varnode"]
    newVarnodeOut["newVarnodeOut(size, addr, op)<br/>→ Defined Varnode"]
    newUniqueOut["newUniqueOut(size, op)<br/>→ Temp Output"]
    
    newVarnodeSpace["newVarnodeSpace(spc)<br/>→ Space ID"]
    newCodeRef["newCodeRef(addr)<br/>→ Code Reference"]
    newVarnodeIop["newVarnodeIop(op)<br/>→ IOP Annotation"]
    newVarnodeCallSpecs["newVarnodeCallSpecs(fc)<br/>→ Call Annotation"]
    
    Funcdata --> newConstant
    Funcdata --> newUnique
    Funcdata --> newVarnode
    Funcdata --> newVarnodeOut
    Funcdata --> newUniqueOut
    Funcdata --> newVarnodeSpace
    Funcdata --> newCodeRef
    Funcdata --> newVarnodeIop
    Funcdata --> newVarnodeCallSpecs
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc:66-218]()

### Varnode Properties and Symbol Mapping

When a Varnode is created, its properties are determined by querying the symbol table and setting appropriate flags:

```mermaid
graph TB
    CreateVarnode["Create Varnode"]
    QuerySymbol["localmap->queryProperties()"]
    SetProps["setVarnodeProperties()"]
    AssignHigh["assignHigh()"]
    
    Flags["Flags Set:<br/>- mapped<br/>- addrtied<br/>- addrforce<br/>- readonly<br/>- persist<br/>- volatil"]
    
    Symbol["SymbolEntry"]
    HighVar["HighVariable"]
    
    CreateVarnode --> SetProps
    SetProps --> QuerySymbol
    QuerySymbol --> Symbol
    QuerySymbol --> Flags
    
    CreateVarnode --> AssignHigh
    AssignHigh --> HighVar
```

The `setVarnodeProperties()` method (invoked during creation) queries the local symbol map to determine if the Varnode corresponds to a mapped symbol and sets flags accordingly:

```cpp
void Funcdata::setVarnodeProperties(Varnode *vn) const {
  if (!vn->isMapped()) {
    uint4 vflags = 0;
    SymbolEntry *entry = localmap->queryProperties(
        vn->getAddr(), vn->getSize(), vn->getUsePoint(*this), vflags);
    if (entry != NULL)
      vn->setSymbolProperties(entry);
    else
      vn->setFlags(vflags & ~Varnode::typelock);
  }
  
  if (vn->cover == NULL) {
    if (isHighOn())
      vn->calcCover();
  }
}
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc:25-42]()

### HighVariable Assignment

The `assignHigh()` method associates Varnodes with `HighVariable` objects, which represent merged SSA variables:

```cpp
HighVariable *Funcdata::assignHigh(Varnode *vn) {
  if ((flags & highlevel_on) != 0) {
    if (vn->hasCover())
      vn->calcCover();
    if (!vn->isAnnotation()) {
      return new HighVariable(vn);
    }
  }
  return NULL;
}
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc:48-59]()

---

## Semantic Templates: From SLEIGH to P-code

The semantic template system defines how machine instructions are translated into p-code. SLEIGH specifications are compiled into template objects that are instantiated at runtime based on specific instruction bytes.

### Template Class Hierarchy

```mermaid
graph TB
    ConstTpl["ConstTpl<br/>(Constant Template)"]
    VarnodeTpl["VarnodeTpl<br/>(Varnode Template)"]
    OpTpl["OpTpl<br/>(Operation Template)"]
    HandleTpl["HandleTpl<br/>(Handle Template)"]
    ConstructTpl["ConstructTpl<br/>(Construct Template)"]
    PcodeBuilder["PcodeBuilder<br/>(Builder Base)"]
    
    ConstTpl -->|"used in"| VarnodeTpl
    VarnodeTpl -->|"input/output of"| OpTpl
    VarnodeTpl -->|"defines"| HandleTpl
    OpTpl -->|"collected in"| ConstructTpl
    
    ConstructTpl -->|"built by"| PcodeBuilder
    
    ConstTpl_types["Types:<br/>- real (constant value)<br/>- handle (runtime value)<br/>- j_start (instruction addr)<br/>- j_next (next addr)<br/>- spaceid (address space)"]
    
    ConstTpl --> ConstTpl_types
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/semantics.hh:33-77]()

### ConstTpl: Constant Template

`ConstTpl` represents a value that may be constant or computed at translation time. The `const_type` enumeration defines different kinds:

| Type | Description |
|------|-------------|
| `real` | Actual constant value |
| `handle` | Index into runtime handle table |
| `j_start` | Starting address of instruction |
| `j_next` | Address of next instruction |
| `j_curspace` | Current address space |
| `spaceid` | Specific address space ID |
| `j_relative` | Relative offset |

```cpp
class ConstTpl {
  enum const_type { 
    real, handle, j_start, j_next, j_next2, 
    j_curspace, j_curspace_size, spaceid, 
    j_relative, j_flowref, j_flowref_size, 
    j_flowdest, j_flowdest_size 
  };
  
  const_type type;
  union {
    AddrSpace *spaceid;
    int4 handle_index;
  } value;
  uintb value_real;
  v_field select;  // Which part of handle (space, offset, size)
};
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/semantics.hh:33-77](), [bias-core/cxx/decompiler/ghidra/decompile/semantics.cc:21-59]()

### VarnodeTpl: Varnode Template

`VarnodeTpl` is a template for creating a Varnode during p-code generation. It contains three `ConstTpl` objects defining the space, offset, and size:

```cpp
class VarnodeTpl {
  ConstTpl space;   // Address space
  ConstTpl offset;  // Offset within space
  ConstTpl size;    // Size in bytes
  bool unnamed_flag; // Is this a temporary?
  
public:
  VarnodeTpl(const ConstTpl &sp, const ConstTpl &off, const ConstTpl &sz);
  bool isDynamic(const ParserWalker &walker) const;
};
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/semantics.hh:79-107]()

### OpTpl: Operation Template

`OpTpl` represents a single p-code operation template. It contains an opcode, output Varnode template, and input Varnode templates:

```cpp
class OpTpl {
  VarnodeTpl *output;
  OpCode opc;
  vector<VarnodeTpl *> input;
  
public:
  OpTpl(OpCode oc);
  void setOutput(VarnodeTpl *vt);
  void addInput(VarnodeTpl *vt);
};
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/semantics.hh:139-161]()

### ConstructTpl: Construct Template

`ConstructTpl` groups multiple `OpTpl` objects representing the p-code semantics of a SLEIGH constructor:

```cpp
class ConstructTpl {
protected:
  uint4 delayslot;      // Number of delay slots
  uint4 numlabels;      // Number of labels
  vector<OpTpl *> vec;  // P-code operations
  HandleTpl *result;    // Result handle
  
public:
  const vector<OpTpl *> &getOpvec() const { return vec; }
  bool addOp(OpTpl *ot);
};
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/semantics.hh:163-191]()

### P-code Generation Flow

```mermaid
graph TB
    InsnBytes["Machine Instruction Bytes"]
    Translate["Translate::oneInstruction()"]
    ParserContext["ParserContext<br/>(Matches SLEIGH patterns)"]
    Constructor["Constructor<br/>(Selected pattern)"]
    ConstructTpl_obj["ConstructTpl<br/>(Semantic template)"]
    PcodeBuilder_obj["PcodeBuilder::build()"]
    OpTpl_inst["OpTpl instances"]
    PcodeEmit["PcodeEmit::dump()"]
    PcodeOp_final["PcodeOp objects"]
    
    InsnBytes --> Translate
    Translate --> ParserContext
    ParserContext --> Constructor
    Constructor --> ConstructTpl_obj
    ConstructTpl_obj --> PcodeBuilder_obj
    PcodeBuilder_obj --> OpTpl_inst
    OpTpl_inst --> PcodeEmit
    PcodeEmit --> PcodeOp_final
    
    ParserWalker["ParserWalker<br/>(Runtime context)"]
    FixedHandle["FixedHandle<br/>(Resolved values)"]
    
    PcodeBuilder_obj --> ParserWalker
    ParserWalker --> FixedHandle
    FixedHandle --> PcodeEmit
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/sleigh.hh](), [bias-core/cxx/decompiler/ghidra/decompile/semantics.hh:194-211]()

### PcodeBuilder: Template Instantiation

The `PcodeBuilder` class processes `ConstructTpl` objects and generates actual p-code operations:

```cpp
class PcodeBuilder {
  uint4 labelbase;
  uint4 labelcount;
protected:
  ParserWalker *walker;
  virtual void dump(OpTpl *op) = 0;
  
public:
  void build(ConstructTpl *construct, int4 secnum);
  virtual void appendBuild(OpTpl *bld, int4 secnum) = 0;
  virtual void delaySlot(OpTpl *op) = 0;
  virtual void setLabel(OpTpl *op) = 0;
};
```

The `build()` method walks through the `OpTpl` vector and calls `dump()` for each, which subclasses override to emit concrete p-code.

Sources: [bias-core/cxx/decompiler/ghidra/decompile/semantics.hh:194-211]()

---

## P-code Emulation Framework

The emulation subsystem allows p-code operations to be executed, primarily for symbolic evaluation and testing. The framework is organized in a class hierarchy.

### Emulation Class Hierarchy

```mermaid
graph TB
    Emulate["Emulate<br/>(Base interface)"]
    EmulateMemory["EmulateMemory<br/>(Memory-backed emulator)"]
    EmulatePcodeCache["EmulatePcodeCache<br/>(SLEIGH-based emulator)"]
    
    MemoryState["MemoryState<br/>(Register and memory values)"]
    BreakTable["BreakTable<br/>(Breakpoint management)"]
    BreakCallBack["BreakCallBack<br/>(Breakpoint action)"]
    PcodeEmitCache["PcodeEmitCache<br/>(Cache p-code ops)"]
    
    Emulate -->|"implemented by"| EmulateMemory
    EmulateMemory -->|"extended by"| EmulatePcodeCache
    
    EmulateMemory -->|"uses"| MemoryState
    EmulatePcodeCache -->|"uses"| BreakTable
    EmulatePcodeCache -->|"uses"| PcodeEmitCache
    
    BreakTable -->|"invokes"| BreakCallBack
    
    OpBehavior["OpBehavior<br/>(Op semantics)"]
    EmulatePcodeCache -->|"uses"| OpBehavior
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh:163-316]()

### Emulate: Base Interface

The `Emulate` class defines the interface for executing p-code operations:

```cpp
class Emulate {
protected:
  bool emu_halted;
  OpBehavior *currentBehave;
  
  virtual void executeUnary(void) = 0;
  virtual void executeBinary(void) = 0;
  virtual void executeLoad(void) = 0;
  virtual void executeStore(void) = 0;
  virtual void executeBranch(void) = 0;
  virtual bool executeCbranch(void) = 0;
  
public:
  void executeCurrentOp(void);
  virtual void setExecuteAddress(const Address &addr) = 0;
  virtual Address getExecuteAddress(void) const = 0;
};
```

The `executeCurrentOp()` method dispatches to specific execution methods based on the current operation's type:

```cpp
void Emulate::executeCurrentOp(void) {
  if (currentBehave == NULL) {
    fallthruOp();
    return;
  }
  
  if (currentBehave->isSpecial()) {
    switch(currentBehave->getOpcode()) {
      case CPUI_LOAD:
        executeLoad();
        fallthruOp();
        break;
      case CPUI_STORE:
        executeStore();
        fallthruOp();
        break;
      case CPUI_BRANCH:
        executeBranch();
        break;
      // ... more cases
    }
  }
  else if (currentBehave->isUnary()) {
    executeUnary();
    fallthruOp();
  }
  else {
    executeBinary();
    fallthruOp();
  }
}
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc:143-216](), [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh:170-210]()

### EmulateMemory: Memory State Operations

`EmulateMemory` implements the `Emulate` interface using a `MemoryState` object to store register and memory values:

```cpp
class EmulateMemory : public Emulate {
protected:
  MemoryState *memstate;
  PcodeOpRaw *currentOp;
  
  virtual void executeUnary(void);
  virtual void executeBinary(void);
  virtual void executeLoad(void);
  virtual void executeStore(void);
  
public:
  EmulateMemory(MemoryState *mem) { 
    memstate = mem; 
    currentOp = NULL; 
  }
};
```

Example implementation of `executeBinary()`:

```cpp
void EmulateMemory::executeBinary(void) {
  uintb in1 = memstate->getValue(currentOp->getInput(0));
  uintb in2 = memstate->getValue(currentOp->getInput(1));
  uintb out = currentBehave->evaluateBinary(
      currentOp->getOutput()->size,
      currentOp->getInput(0)->size, in1, in2);
  memstate->setValue(currentOp->getOutput(), out);
}
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc:218-235](), [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh:245-268]()

### EmulatePcodeCache: SLEIGH-Based Emulation

`EmulatePcodeCache` extends `EmulateMemory` to cache p-code operations generated by the SLEIGH translator:

```cpp
class EmulatePcodeCache : public EmulateMemory {
  Translate *trans;
  vector<PcodeOpRaw *> opcache;     // Cached p-code ops
  vector<VarnodeData *> varcache;   // Cached varnodes
  vector<OpBehavior *> inst;        // Op behaviors
  BreakTable *breaktable;
  Address current_address;
  bool instruction_start;
  int4 current_op;
  int4 instruction_length;
  
  void createInstruction(const Address &addr);
  
public:
  void executeInstruction(void);  // Execute full instruction
};
```

The `executeInstruction()` method processes all p-code operations for one machine instruction:

```cpp
void EmulatePcodeCache::executeInstruction(void) {
  if (instruction_start) {
    if (breaktable->doAddressBreak(current_address))
      return;
  }
  do {
    executeCurrentOp();
  } while(!instruction_start);
}
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc:328-458](), [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh:298-329]()

### PcodeEmitCache: Caching Emitter

`PcodeEmitCache` implements the `PcodeEmit` interface to cache generated p-code operations:

```cpp
class PcodeEmitCache : public PcodeEmit {
  vector<PcodeOpRaw *> &opcache;
  vector<VarnodeData *> &varcache;
  const vector<OpBehavior *> &inst;
  uintm uniq;
  
  VarnodeData *createVarnode(const VarnodeData *var);
  
public:
  virtual void dump(const Address &addr, OpCode opc, 
                    VarnodeData *outvar, VarnodeData *vars, int4 isize);
};
```

The `dump()` method creates `PcodeOpRaw` objects and caches them:

```cpp
void PcodeEmitCache::dump(const Address &addr, OpCode opc, 
                          VarnodeData *outvar, VarnodeData *vars, int4 isize) {
  PcodeOpRaw *op = new PcodeOpRaw();
  op->setSeqNum(addr, uniq);
  opcache.push_back(op);
  op->setBehavior(inst[opc]);
  uniq += 1;
  
  if (outvar != NULL) {
    VarnodeData *outvn = createVarnode(outvar);
    op->setOutput(outvn);
  }
  for(int4 i = 0; i < isize; ++i) {
    VarnodeData *invn = createVarnode(vars + i);
    op->addInput(invn);
  }
}
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc:104-139](), [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh:280-290]()

---

## Control Flow and Code Generation

The `FlowInfo` class manages the translation of machine instructions to p-code while building the control-flow graph.

### FlowInfo Architecture

```mermaid
graph TB
    FlowInfo["FlowInfo<br/>(Control flow manager)"]
    Translate_obj["Translate<br/>(SLEIGH translator)"]
    PcodeOpBank_obj["PcodeOpBank<br/>(Op storage)"]
    BlockGraph_obj["BlockGraph<br/>(CFG)"]
    
    processInstruction["processInstruction()<br/>(Generate p-code for one insn)"]
    xrefControlFlow["xrefControlFlow()<br/>(Analyze control flow)"]
    newAddress["newAddress()<br/>(Add target to worklist)"]
    fallthru["fallthru()<br/>(Follow fallthru flow)"]
    
    FlowInfo --> processInstruction
    FlowInfo --> xrefControlFlow
    FlowInfo --> newAddress
    FlowInfo --> fallthru
    
    processInstruction --> Translate_obj
    xrefControlFlow --> PcodeOpBank_obj
    newAddress --> BlockGraph_obj
    
    addrlist["addrlist<br/>(Worklist of addresses)"]
    visited["visited<br/>(Map: Address → VisitStat)"]
    tablelist["tablelist<br/>(Indirect branches)"]
    
    FlowInfo -->|"uses"| addrlist
    FlowInfo -->|"uses"| visited
    FlowInfo -->|"uses"| tablelist
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/flow.hh]()

### Instruction Translation and Flow

The `processInstruction()` method translates one machine instruction to p-code and updates flow information:

```cpp
bool FlowInfo::processInstruction(const Address &curaddr, bool &startbasic) {
  bool isfallthru = true;
  list<PcodeOp *>::const_iterator oiter;
  int4 step;
  
  try {
    step = glb->translate->oneInstruction(emitter, curaddr);
  }
  catch(UnimplError &err) {
    // Handle unimplemented instruction
    step = 1;
    artificialHalt(curaddr, PcodeOp::unimplemented);
  }
  
  VisitStat &stat(visited[curaddr]);
  stat.size = step;
  
  if (curaddr < minaddr)
    minaddr = curaddr;
  if (maxaddr < curaddr + step)
    maxaddr = curaddr + step;
  
  if (oiter != obank.endDead()) {
    stat.seqnum = (*oiter)->getSeqNum();
    data.opMarkStartInstruction(*oiter);
    xrefControlFlow(oiter, startbasic, isfallthru, NULL);
  }
  
  if (isfallthru)
    addrlist.push_back(curaddr + step);
  
  return isfallthru;
}
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:362-483]()

### Control Flow Analysis in P-code

The `xrefControlFlow()` method walks through generated p-code operations and identifies control flow:

```cpp
PcodeOp *FlowInfo::xrefControlFlow(list<PcodeOp *>::const_iterator oiter,
                                   bool &startbasic, bool &isfallthru,
                                   FuncCallSpecs *fc) {
  PcodeOp *op = NULL;
  isfallthru = false;
  uintm maxtime = 0;
  
  while(oiter != obank.endDead()) {
    op = *oiter++;
    if (startbasic) {
      data.opMarkStartBasic(op);
      startbasic = false;
    }
    
    switch(op->code()) {
      case CPUI_CBRANCH:
        {
          const Address &destaddr(op->getIn(0)->getAddr());
          if (destaddr.isConstant()) {
            // Relative branch within instruction
            PcodeOp *destop = findRelTarget(op, fallThruAddr);
            if (destop != NULL) {
              data.opMarkStartBasic(destop);
              // ... track max time for internal branches
            }
          }
          else {
            newAddress(op, destaddr);
          }
          startbasic = true;
        }
        break;
        
      case CPUI_BRANCH:
        // Similar to CBRANCH but unconditional
        break;
        
      case CPUI_BRANCHIND:
        tablelist.push_back(op);
        startbasic = true;
        break;
        
      case CPUI_CALL:
        if (setupCallSpecs(op, fc))
          --oiter;
        break;
        
      // ... other cases
    }
  }
  
  return op;
}
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:237-360]()

### Address Target Resolution

The `target()` method resolves an address to its corresponding p-code operation:

```cpp
PcodeOp *FlowInfo::target(const Address &addr) const {
  map<Address, VisitStat>::const_iterator iter;
  
  iter = visited.find(addr);
  while(iter != visited.end()) {
    const SeqNum &seq((*iter).second.seqnum);
    if (!seq.getAddr().isInvalid()) {
      PcodeOp *retop = obank.findOp(seq);
      if (retop != NULL)
        return retop;
      break;
    }
    // Visit fall-thru address in case of no-op
    iter = visited.find((*iter).first + (*iter).second.size);
  }
  
  throw LowlevelError("Could not find op at target address");
}
```

Sources: [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:115-138]()

---

Sources for this entire document:
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata.hh]()
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc]()
- [bias-core/cxx/decompiler/ghidra/decompile/semantics.hh]()
- [bias-core/cxx/decompiler/ghidra/decompile/semantics.cc]()
- [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh]()
- [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc]()
- [bias-core/cxx/decompiler/ghidra/decompile/flow.cc]()
- [bias-core/cxx/decompiler/ghidra/decompile/op.hh]()

---

# Page: Symbol and Type Management

# Symbol and Type Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_op.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_op.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/graph.cc](bias-core/cxx/decompiler/ghidra/decompile/graph.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/merge.cc](bias-core/cxx/decompiler/ghidra/decompile/merge.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/options.cc](bias-core/cxx/decompiler/ghidra/decompile/options.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/prettyprint.cc](bias-core/cxx/decompiler/ghidra/decompile/prettyprint.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/printjava.cc](bias-core/cxx/decompiler/ghidra/decompile/printjava.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/printlanguage.cc](bias-core/cxx/decompiler/ghidra/decompile/printlanguage.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/semantics.cc](bias-core/cxx/decompiler/ghidra/decompile/semantics.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/semantics.hh](bias-core/cxx/decompiler/ghidra/decompile/semantics.hh)
- [bias-core/cxx/decompiler/ghidra/decompile/sleighbase.cc](bias-core/cxx/decompiler/ghidra/decompile/sleighbase.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc](bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/unionresolve.cc](bias-core/cxx/decompiler/ghidra/decompile/unionresolve.cc)

</details>



## Purpose and Scope

This document describes the symbol table system and type management infrastructure within the Ghidra decompiler engine. It covers how symbols are organized, stored, and resolved during the translation and analysis of processor instructions. The system manages multiple types of symbols including register names, user operations, context variables, and operands, as well as the data type system that tracks and resolves types through the analysis pipeline.

For information about P-code semantics and IR structures, see [P-code IR and Semantics](#4.1). For details on how processor specifications are parsed, see [Language Specifications and Parsers](#4.3).

## Symbol Table Architecture

The symbol table system is organized hierarchically through scopes, with each scope containing a tree of symbols that can be efficiently searched by name. The architecture supports nested scopes and provides mechanisms for symbol lookup across scope boundaries.

### Core Components

```mermaid
graph TB
    SymbolTable["SymbolTable<br/>Global manager"]
    GlobalScope["SymbolScope<br/>Global scope (id=0)"]
    LocalScope1["SymbolScope<br/>Local scope"]
    LocalScope2["SymbolScope<br/>Local scope"]
    
    SymbolTable -->|"table[0]"| GlobalScope
    SymbolTable -->|"table[1]"| LocalScope1
    SymbolTable -->|"table[2]"| LocalScope2
    SymbolTable -->|"symbollist[]"| SymbolList["Vector of all SleighSymbol*"]
    
    GlobalScope -->|parent| NULL["null"]
    LocalScope1 -->|parent| GlobalScope
    LocalScope2 -->|parent| GlobalScope
    
    GlobalScope -->|tree| SymTree1["SymbolTree<br/>set&lt;SleighSymbol*&gt;"]
    LocalScope1 -->|tree| SymTree2["SymbolTree"]
    LocalScope2 -->|tree| SymTree3["SymbolTree"]
    
    SymTree1 --> VarnodeSym["VarnodeSymbol"]
    SymTree1 --> UserOpSym["UserOpSymbol"]
    SymTree1 --> ContextSym["ContextSymbol"]
    SymTree2 --> OperandSym["OperandSymbol"]
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc:24-82]()

### SymbolScope

The `SymbolScope` class manages a single scope within the symbol table hierarchy. Each scope maintains:

| Field | Type | Purpose |
|-------|------|---------|
| `tree` | `SymbolTree` (set) | Ordered collection of symbols in this scope |
| `parent` | `SymbolScope*` | Parent scope for hierarchical lookup |
| `id` | `uint4` | Unique identifier for this scope |

Key operations:
- `addSymbol(SleighSymbol*)` - Inserts a symbol into the scope's tree, checking for duplicates
- `findSymbol(const string&)` - Searches for a symbol by name within this scope only
- `removeSymbol(SleighSymbol*)` - Removes a symbol from the tree

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc:24-45]()

### SymbolTable

The `SymbolTable` class coordinates all scopes and maintains the master list of all symbols. It provides:

```mermaid
graph LR
    Client["Client Code"]
    
    Client -->|"addSymbol()"| SymbolTable
    Client -->|"findSymbol(name)"| SymbolTable
    Client -->|"addScope()"| SymbolTable
    Client -->|"popScope()"| SymbolTable
    
    SymbolTable -->|1| AssignID["Assign unique ID"]
    SymbolTable -->|2| AddToList["Add to symbollist[]"]
    SymbolTable -->|3| AddToScope["Add to current scope"]
    
    SymbolTable -->|"search"| CurScope["curscope"]
    CurScope -->|"not found"| ParentScope["parent scope"]
    ParentScope -->|"not found"| GlobalScope["global scope"]
```

| Method | Description |
|--------|-------------|
| `addScope()` | Creates a new child scope under the current scope |
| `popScope()` | Returns to the parent scope |
| `addGlobalSymbol()` | Adds a symbol to the global scope |
| `addSymbol()` | Adds a symbol to the current scope |
| `findSymbol(name)` | Searches current scope and ancestors |
| `replaceSymbol()` | Replaces one symbol with another |
| `purge()` | Removes unsavable symbols (macros, temporary operands) |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc:47-142](), [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc:274-332]()

## Symbol Type Hierarchy

The decompiler uses multiple symbol types to represent different semantic concepts during instruction translation.

```mermaid
graph TB
    SleighSymbol["SleighSymbol<br/>Base class"]
    
    SleighSymbol --> FamilySymbol["FamilySymbol<br/>Has pattern"]
    SleighSymbol --> SpecificSymbol["SpecificSymbol<br/>Has specific value"]
    SleighSymbol --> PatternlessSymbol["PatternlessSymbol<br/>No pattern"]
    
    FamilySymbol --> ValueSymbol["ValueSymbol<br/>Runtime value"]
    FamilySymbol --> ValueMapSymbol["ValueMapSymbol<br/>Table lookup"]
    FamilySymbol --> NameSymbol["NameSymbol<br/>String table"]
    FamilySymbol --> VarnodeListSymbol["VarnodeListSymbol<br/>Register list"]
    FamilySymbol --> ContextSymbol["ContextSymbol<br/>Context field"]
    
    SpecificSymbol --> StartSymbol["StartSymbol<br/>Instr address"]
    SpecificSymbol --> EndSymbol["EndSymbol<br/>Next address"]
    SpecificSymbol --> Next2Symbol["Next2Symbol<br/>After next"]
    SpecificSymbol --> OperandSymbol["OperandSymbol<br/>Constructor param"]
    SpecificSymbol --> FlowDestSymbol["FlowDestSymbol"]
    SpecificSymbol --> FlowRefSymbol["FlowRefSymbol"]
    
    PatternlessSymbol --> EpsilonSymbol["EpsilonSymbol<br/>Zero constant"]
    PatternlessSymbol --> VarnodeSymbol["VarnodeSymbol<br/>Register/Memory"]
    
    SleighSymbol --> SubtableSymbol["SubtableSymbol<br/>Constructor table"]
    SleighSymbol --> UserOpSymbol["UserOpSymbol<br/>User operation"]
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc:413-1426]()

### Varnode Symbols

`VarnodeSymbol` represents a specific storage location (register or memory) with a fixed address and size:

```mermaid
graph LR
    VarnodeSymbol -->|"fix.space"| AddrSpace["AddrSpace*<br/>register/ram/etc"]
    VarnodeSymbol -->|"fix.offset"| Offset["uintb<br/>offset"]
    VarnodeSymbol -->|"fix.size"| Size["int4<br/>size in bytes"]
    VarnodeSymbol -->|"context_bits"| ContextFlag["bool<br/>is context variable"]
```

**Key methods:**
- `getFixedVarnode()` - Returns the `VarnodeData` structure containing space, offset, and size
- `getVarnode()` - Returns a `VarnodeTpl` template for P-code generation
- `collectLocalValues()` - For unique space varnodes, collects the offset value

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc:714-781]()

### Operand Symbols

`OperandSymbol` represents parameters to constructor tables in Sleigh specifications. These are placeholders that get resolved during instruction parsing:

| Field | Description |
|-------|-------------|
| `hand` | Index of the operand |
| `localexp` | Pattern expression for operand value |
| `defexp` | Defining expression (if constant) |
| `triple` | Symbol this operand resolves to |
| `reloffset` | Relative offset for display |
| `offsetbase` | Base for offset calculation |
| `minimumlength` | Minimum length of operand |

An operand can be defined as either:
1. A constant expression (`defexp` is set)
2. A reference to another symbol (`triple` is set)

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc:962-1134]()

### Context Symbols

`ContextSymbol` represents fields within the processor context register that affect instruction decoding. These track values like processor mode, endianness settings, or other state:

```mermaid
graph LR
    ContextSymbol -->|"vn"| VarnodeSymbol["VarnodeSymbol*<br/>Context register"]
    ContextSymbol -->|"low"| LowBit["uint4<br/>Low bit position"]
    ContextSymbol -->|"high"| HighBit["uint4<br/>High bit position"]
    ContextSymbol -->|"flow"| Flow["bool<br/>Flows to next instruction"]
    ContextSymbol -->|"patval"| ContextField["ContextField*<br/>Pattern value"]
```

The context system allows instruction decoding to be influenced by processor state, enabling support for variable-length instructions, mode switches, and other dynamic behaviors.

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc:783-843]()

## Type System Integration

The symbol table integrates with the type system through the `TypeFactory` and type resolution mechanisms. Symbols maintain references to `Datatype` objects that describe their memory layout and interpretation.

### Type Factory

The `TypeFactory` class manages all data types in the decompiler, including:

- Base types (int, uint, float, bool, void)
- Pointer types
- Array types
- Structure and union types
- Code (function pointer) types

Type objects are immutable and cached, ensuring that equivalent types share the same object instance.

**Sources:** References in [bias-core/cxx/decompiler/ghidra/decompile/unionresolve.cc:25-59]()

### Register Cross-Reference System

The symbol table maintains a cross-reference map from register addresses to their symbolic names:

```mermaid
graph TB
    BuildXrefs["buildXrefs()"]
    GlobalScope["Global Scope Symbols"]
    
    BuildXrefs --> IterateSymbols["Iterate all global symbols"]
    IterateSymbols -->|"varnode_symbol"| AddToXref["Add to varnode_xref map"]
    IterateSymbols -->|"userop_symbol"| AddToUserOps["Add to userop vector"]
    IterateSymbols -->|"context_symbol"| RegisterContext["registerContext()"]
    
    AddToXref --> VarnodeXref["varnode_xref<br/>map&lt;VarnodeData,string&gt;"]
    AddToUserOps --> UserOpVec["userop<br/>vector&lt;string&gt;"]
    RegisterContext --> ContextDB["Context Database"]
```

The `varnode_xref` map enables efficient lookup of register names given an address, which is critical for decompilation output. The `getRegisterName()` method handles partial register overlaps by finding the smallest containing register.

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/sleighbase.cc:75-107]()

## Union Resolution and Field Scoring

Union types present a challenge because the same memory can be interpreted as different types. The decompiler uses a sophisticated scoring system to determine which union field is most appropriate in each context.

### Resolution Process

```mermaid
graph TB
    ResolvedUnion["ResolvedUnion<br/>Initial state"]
    ScoreFields["ScoreUnionFields<br/>Scoring engine"]
    
    ResolvedUnion -->|"baseType"| UnionType["Union/Struct type"]
    ResolvedUnion -->|"fieldNum=-1"| NoResolution["Not yet resolved"]
    
    ScoreFields -->|"testCache"| UpdateCache["Update HighVariable cache"]
    ScoreFields -->|"visited"| TrackVisited["Track visited Varnodes"]
    ScoreFields -->|"trialNext"| QueueTrials["Queue of trials"]
    ScoreFields -->|"scores[]"| FieldScores["Score per field"]
    
    QueueTrials --> ProcessTrial["Process Trial"]
    ProcessTrial --> ScoreDown["scoreTrialDown()<br/>Score output usage"]
    ProcessTrial --> ScoreUp["scoreTrialUp()<br/>Score input producers"]
    
    ScoreDown --> NewTrials["Create new trials<br/>for descendants"]
    ScoreUp --> PropagateUp["Propagate up<br/>to producers"]
    
    NewTrials --> CheckLocked["Check type locks"]
    CheckLocked -->|"locked"| ScoreLocked["scoreLockedType()"]
    CheckLocked -->|"not locked"| Continue["Continue propagation"]
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/unionresolve.cc:79-269]()

### Scoring Methodology

The `ScoreUnionFields` class implements a trial-based scoring system that evaluates how well each union field fits the observed usage patterns:

| Scoring Method | Score Range | Purpose |
|----------------|-------------|---------|
| `scoreLockedType()` | -5 to +10 | Match against type-locked variables |
| `scoreParameter()` | -5 to +5 | Fit as function parameter |
| `scoreReturnType()` | -5 to +5 | Fit as function return value |
| `derefPointer()` | -10 to +10 | Pointer dereference compatibility |

**Score interpretation:**
- Positive scores indicate good fit
- Negative scores indicate poor fit
- Magnitude indicates confidence

The scoring process uses bidirectional type propagation:

1. **Forward (Down):** Starting from a union access, follow data flow to uses and score based on operations performed
2. **Backward (Up):** From a union access, trace back to producers and score based on how values are created

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/unionresolve.cc:144-640]()

### Trial Propagation

Each trial represents testing a specific field interpretation at a specific program point:

```mermaid
graph LR
    Trial["Trial"]
    
    Trial -->|"op"| PcodeOp["PcodeOp*<br/>Operation"]
    Trial -->|"inslot"| Slot["int4<br/>Input slot (-1=output)"]
    Trial -->|"fitType"| Datatype["Datatype*<br/>Type being tested"]
    Trial -->|"scoreIndex"| Index["int4<br/>Field index"]
    Trial -->|"array"| ArrayFlag["bool<br/>Pointer to array"]
    Trial -->|"direction"| Direction["fit_down/fit_up"]
```

Trials are processed in breadth-first order, accumulating scores as they propagate through the data flow graph. The system avoids infinite loops by tracking visited `(Varnode, fieldIndex)` pairs.

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/unionresolve.cc:248-296]()

### Operation-Specific Scoring

The scoring system provides specialized logic for common operations:

**CPUI_LOAD operations:**
- If trial type is pointer: extract pointed-to type and score against loaded value size
- Score +10 if sizes match exactly
- Score -10 if type is not a pointer

**CPUI_STORE operations:**
- Score pointer dereference on address input
- Propagate dereferenced type to value being stored
- Score +1 if value type is compatible

**Comparison operations (CPUI_INT_EQUAL, CPUI_INT_LESS, etc.):**
- Score -5 for struct/union/array/code types (unlikely to compare)
- Score +1 for scalar types
- Score +5 for appropriate signed/unsigned types

**Arithmetic operations (CPUI_INT_ADD, CPUI_INT_MULT, etc.):**
- Handle pointer arithmetic specially
- Score +5 for pointer + constant offset within struct
- Score -5 to -10 for inappropriate types

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/unionresolve.cc:306-640]()

## HighVariable and Symbol Merging

During decompilation, multiple `Varnode` instances may represent the same logical variable at different program points. The decompiler groups these into `HighVariable` objects, which can be associated with symbols.

### Merge Test Hierarchy

```mermaid
graph TB
    MergeTest["Merge Test Request"]
    
    MergeTest --> Required["mergeTestRequired()<br/>Basic compatibility"]
    Required -->|fail| Reject["Reject merge"]
    Required -->|pass| CheckContext["Check context"]
    
    CheckContext -->|"Adjacent (same op)"| Adjacent["mergeTestAdjacent()<br/>Same op tests"]
    CheckContext -->|"Speculative (different ops)"| Speculative["mergeTestSpeculative()<br/>Conservative tests"]
    CheckContext -->|"Must merge"| Must["mergeTestMust()<br/>Validate coverage"]
    
    Adjacent --> CheckTypeLock["Type locks match?"]
    Speculative --> CheckGlobal["Not global/input?"]
    Must --> CheckCover["Has coverage?"]
    
    CheckTypeLock -->|pass| CheckNameLock["Name locks compatible?"]
    CheckGlobal -->|pass| CheckAddrTied["Not address-tied?"]
    CheckCover -->|pass| AllowMerge["Allow merge"]
    
    CheckNameLock -->|pass| CheckIllegal["Not illegal input?"]
    CheckAddrTied -->|pass| CheckIsolated["Not isolated symbol?"]
    CheckIllegal -->|pass| AllowMerge
    CheckIsolated -->|pass| AllowMerge
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/merge.cc:92-265]()

### Required Merge Tests

All merge requests must pass these fundamental checks:

| Test | Reason for Rejection |
|------|---------------------|
| Type lock mismatch | Different locked types cannot merge |
| Different address ties | Address-tied to different locations |
| Input vs Persist | Inputs and persists are semantically different |
| Input vs non-tied addrtied | Would merge input with internal structure |
| Both proto-partial | Prototype partials must stay separate |
| Different symbol mapping | Map to different symbols or different offsets |
| Different variable groups | Members of different overlapping groups |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/merge.cc:102-166]()

### Adjacent Merge Tests

For variables connected by the same operation (input/output of same PcodeOp), additional tests apply:

- Both name-locked: Cannot merge if both have locked names (would lose information)
- Type equality: Types must match exactly (already compatible from 'required')
- Illegal input isolation: Don't speculatively merge illegal inputs (except indirect-only usage)
- Symbol isolation: Don't merge isolated symbols
- Separate overlapping collections: Variables in different VariablePiece groups cannot merge

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/merge.cc:175-211]()

### Speculative Merge Tests

For speculative merges (not adjacent in data flow), the most conservative tests apply:

```mermaid
graph LR
    Speculative["Speculative Merge"]
    
    Speculative -->|reject| Persist["isPersist()<br/>Global variables"]
    Speculative -->|reject| Input["isInput()<br/>Function parameters"]
    Speculative -->|reject| AddrTied["isAddrTied()<br/>Address-tied variables"]
    
    Speculative -->|"pass all"| Conservative["Allow merge<br/>(conservative)"]
```

These restrictions prevent speculative merges from incorrectly combining:
- Function parameters with local variables
- Global persistent storage with temporaries  
- Address-tied stack locations with other variables

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/merge.cc:220-235]()

## Symbol Serialization

The symbol table supports XML serialization for persistent storage and loading of language specifications:

```mermaid
graph TB
    SaveXml["saveXml()"]
    SymbolTable
    
    SaveXml --> WriteScopeInfo["Write scope structure"]
    SaveXml --> WriteHeaders["Write symbol headers<br/>(type, id, scope)"]
    SaveXml --> WriteContent["Write symbol content<br/>(in order by id)"]
    
    RestoreXml["restoreXml()"]
    
    RestoreXml --> ReadScopes["Read scope structure"]
    RestoreXml --> ReadHeaders["Read symbol headers<br/>(create shells)"]
    RestoreXml --> ReadContent["Read symbol content<br/>(fill in details)"]
    
    ReadHeaders --> RestoreHeader["restoreSymbolHeader()"]
    RestoreHeader --> CreateShell["Create appropriate<br/>symbol subclass"]
    CreateShell --> AddToTable["Add to symbollist[]<br/>and scope tree"]
```

The two-phase restoration (headers then content) allows symbols to reference each other during content restoration, supporting recursive symbol definitions.

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghsymbol.cc:143-272]()

---

# Page: Language Specifications and Parsers

# Language Specifications and Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-core/cxx/decompiler/ghidra/decompile/architecture.cc](bias-core/cxx/decompiler/ghidra/decompile/architecture.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/grammar.cc](bias-core/cxx/decompiler/ghidra/decompile/grammar.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/modelrules.cc](bias-core/cxx/decompiler/ghidra/decompile/modelrules.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/pcodeparse.cc](bias-core/cxx/decompiler/ghidra/decompile/pcodeparse.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/slghparse.cc](bias-core/cxx/decompiler/ghidra/decompile/slghparse.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/subflow.cc](bias-core/cxx/decompiler/ghidra/decompile/subflow.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/xml.cc](bias-core/cxx/decompiler/ghidra/decompile/xml.cc)

</details>



This page documents the language specification and parser infrastructure within the Ghidra decompiler engine. It covers the Sleigh processor specification language, Bison-generated parsers for XML/P-code/Sleigh grammars, and the ModelRules system for calling convention specifications. For details on P-code IR semantics and execution, see [P-code IR and Semantics](#4.1). For type system configuration, see [Symbol and Type Management](#4.2).

---

## Overview

The Ghidra decompiler relies on three domain-specific languages to configure processor-specific behavior:

- **Sleigh** (.slaspec files): Defines instruction encoding, disassembly, and semantic behavior
- **XML configurations**: Specifies processor and compiler settings (memory layout, registers, calling conventions)
- **P-code snippets**: Inline semantic specifications and user-defined operations

All three languages are parsed using Bison-generated LALR(1) parsers that build internal data structures consumed by the decompiler's core analysis engine.

```mermaid
graph TB
    subgraph "Input Specifications"
        SleighFile[".slaspec Files<br/>(Sleigh Language)"]
        ProcessorXML["processor_spec.xml<br/>(Processor Config)"]
        CompilerXML["compiler_spec.xml<br/>(Compiler Config)"]
        PcodeSnippets["P-code Snippets<br/>(Semantic Injections)"]
    end
    
    subgraph "Parser Layer"
        SleighParser["sleighparse()<br/>Bison LALR Parser"]
        XMLParser["xmlparse()<br/>Bison LALR Parser"]
        PcodeParser["pcodeparse()<br/>Bison LALR Parser"]
    end
    
    subgraph "Intermediate Structures"
        SleighCompile["SleighCompile<br/>Symbol Tables"]
        Architecture["Architecture<br/>Config Data"]
        ConstructTpl["ConstructTpl<br/>Semantic Templates"]
    end
    
    subgraph "Runtime Components"
        Translate["Translate<br/>Instruction Decoder"]
        ProtoModel["ProtoModel<br/>Calling Convention"]
        PcodeInjectLibrary["PcodeInjectLibrary<br/>Injection Manager"]
    end
    
    SleighFile --> SleighParser
    ProcessorXML --> XMLParser
    CompilerXML --> XMLParser
    PcodeSnippets --> PcodeParser
    
    SleighParser --> SleighCompile
    XMLParser --> Architecture
    PcodeParser --> ConstructTpl
    
    SleighCompile --> Translate
    Architecture --> ProtoModel
    ConstructTpl --> PcodeInjectLibrary
    
    style SleighParser fill:#e1f5ff
    style XMLParser fill:#e1f5ff
    style PcodeParser fill:#e1f5ff
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghparse.cc:1-100](), [bias-core/cxx/decompiler/ghidra/decompile/xml.cc:1-100](), [bias-core/cxx/decompiler/ghidra/decompile/pcodeparse.cc:1-100]()

---

## Sleigh Processor Specification Language

The **Sleigh language** is a domain-specific language for describing processor instruction sets. A .slaspec file contains:

1. **Space definitions**: Memory spaces, registers, temporary storage
2. **Token definitions**: Instruction bit field layouts
3. **Constructor tables**: Pattern matching rules mapping bit patterns to semantic actions
4. **Semantic sections**: P-code templates defining instruction behavior

### Sleigh Grammar Structure

The Sleigh parser is generated by Bison from a grammar specification. The parser builds a symbol table and constructor tree during compilation.

| Component | Purpose | Code Entity |
|-----------|---------|-------------|
| **Space Declaration** | Define address spaces (RAM, registers, unique) | `SPACE_KEY` token, `SpaceSymbol` |
| **Token Declaration** | Define instruction encoding fields | `TOKEN_KEY` token, `TokenSymbol` |
| **Constructor** | Pattern + semantic template for instructions | `Constructor`, `ConstructTpl` |
| **Pattern Expression** | Bit pattern matching constraints | `PatternExpression`, `PatternEquation` |
| **Semantic Action** | P-code operations for instruction behavior | `OpTpl`, `VarnodeTpl` |

### Parser Architecture

```mermaid
graph TB
    subgraph "Frontend: Parsing"
        SlaspecFile[".slaspec Source"]
        SleighLex["sleighlex()<br/>Token Scanner"]
        SleighParse["sleighparse()<br/>Grammar Parser"]
    end
    
    subgraph "Middle: Compilation"
        SleighCompile["SleighCompile<br/>Compiler State"]
        SymbolTable["Symbol Tables:<br/>SpaceSymbol<br/>TokenSymbol<br/>OperandSymbol"]
        ConsTree["Constructor Tree:<br/>SubtableSymbol<br/>DecisionNode"]
    end
    
    subgraph "Backend: Code Generation"
        SleighBase["SleighBase<br/>Runtime Decoder"]
        DecisionTree["Decision Tree<br/>for Pattern Matching"]
        SemanticDB["Semantic Templates<br/>ConstructTpl[]"]
    end
    
    SlaspecFile --> SleighLex
    SleighLex --> SleighParse
    SleighParse --> SleighCompile
    
    SleighCompile --> SymbolTable
    SleighCompile --> ConsTree
    
    SymbolTable --> SleighBase
    ConsTree --> DecisionTree
    ConsTree --> SemanticDB
    
    DecisionTree --> SleighBase
    SemanticDB --> SleighBase
    
    style SleighCompile fill:#ffe1e1
    style SleighBase fill:#e1ffe1
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghparse.cc:90-102]()

### Key Symbol Types

The Sleigh compiler maintains multiple symbol tables for different name scopes:

- **SpaceSymbol**: Address space definitions (registers, RAM, unique temps)
- **TokenSymbol**: Instruction token field definitions  
- **ValueSymbol**: Named constants and enumerations
- **OperandSymbol**: Constructor operand placeholders
- **SubtableSymbol**: Constructor tables for pattern matching
- **MacroSymbol**: Reusable semantic fragments

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghparse.cc:263-318]()

---

## XML Configuration Parsing

XML configuration files specify processor and compiler properties that cannot be derived from instruction semantics alone.

### Processor Specification (processor_spec.xml)

Defines hardware-level properties:

```mermaid
graph LR
    ProcSpec["&lt;processor_spec&gt;"]
    
    ProcSpec --> Properties["&lt;properties&gt;<br/>Endianness, Word Size"]
    ProcSpec --> ProgramCounter["&lt;programcounter&gt;<br/>PC Register"]
    ProcSpec --> Volatile["&lt;volatile&gt;<br/>Memory-mapped I/O"]
    ProcSpec --> Context["&lt;context_data&gt;<br/>Context Variables"]
    ProcSpec --> DataOrg["&lt;data_organization&gt;<br/>Type Sizes"]
    
    style ProcSpec fill:#e1f5ff
```

### Compiler Specification (compiler_spec.xml)

Defines calling conventions and ABI details:

```mermaid
graph LR
    CompSpec["&lt;compiler_spec&gt;"]
    
    CompSpec --> DefaultProto["&lt;default_proto&gt;<br/>Default Calling Convention"]
    CompSpec --> Prototypes["&lt;prototype&gt;<br/>Named ProtoModels"]
    CompSpec --> ModelRules["&lt;rule&gt;<br/>Parameter Assignment Rules"]
    CompSpec --> Global["&lt;global&gt;<br/>Global Address Ranges"]
    CompSpec --> StackPtr["&lt;stackpointer&gt;<br/>Stack Space Definition"]
    
    Prototypes --> ParamList["ParamListStandard"]
    ModelRules --> Filters["DatatypeFilter<br/>QualifierFilter"]
    ModelRules --> Actions["AssignAction<br/>GotoStack, Join"]
    
    style CompSpec fill:#e1f5ff
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/architecture.cc:624-644]()

### XML Parser Implementation

The XML parser is generated by Bison and builds a DOM-like structure:

| Parser Component | Implementation | Purpose |
|------------------|----------------|---------|
| **XmlScan** | Character scanner with UTF-8 support | Tokenizes XML byte stream |
| **xmlparse()** | Bison-generated parser | Validates XML structure |
| **ContentHandler** | Callback interface | Processes parsed elements |
| **Document/Element** | DOM representation | Stores parsed tree |

The parser operates in multiple scanning modes to handle different XML contexts:

- `CharDataMode`: Scanning text content
- `AttValueMode`: Scanning attribute values  
- `CommentMode`: Scanning comments
- `CDataMode`: Scanning CDATA sections
- `NameMode`: Scanning element/attribute names

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/xml.cc:112-178]()

---

## P-code Semantic Parsing

P-code snippets appear in two contexts:

1. **Sleigh semantic sections**: Define instruction behavior within .slaspec files
2. **Injection specifications**: Runtime semantic patches (e.g., for callother operations)

### P-code Grammar

The P-code parser handles a C-like expression language with special constructs for register access and address spaces:

| Construct | Example | Purpose |
|-----------|---------|---------|
| **Varnode reference** | `RSP:8` | Access register/memory with size |
| **Space prefix** | `ram[0x1000]:4` | Explicit address space access |
| **Constant** | `0x42:4` | Sized integer constant |
| **Unary operators** | `zext(AL)`, `sext(AX)` | Type conversions |
| **Binary operators** | `RAX + 8`, `RBX << 3` | Arithmetic/logical ops |
| **Control flow** | `goto [target]`, `if (cond) goto [label]` | Branches |
| **Assignment** | `temp = RSI` | Temporary variable definition |

### Parser Output Structure

```mermaid
graph TB
    PcodeSource["P-code Source Text"]
    
    PcodeSource --> PcodeParse["pcodeparse()<br/>Grammar Parser"]
    
    PcodeParse --> ConstructTpl["ConstructTpl<br/>Semantic Template"]
    
    ConstructTpl --> OpTplList["vector&lt;OpTpl*&gt;<br/>Operation Sequence"]
    ConstructTpl --> VarnodeTpl["VarnodeTpl<br/>Variable References"]
    
    OpTplList --> OpTpl1["OpTpl<br/>CPUI_COPY"]
    OpTplList --> OpTpl2["OpTpl<br/>CPUI_INT_ADD"]
    OpTplList --> OpTpl3["OpTpl<br/>CPUI_STORE"]
    
    VarnodeTpl --> ConstSpace["ConstTpl<br/>Space ID"]
    VarnodeTpl --> ConstOffset["ConstTpl<br/>Offset/Size"]
    
    style ConstructTpl fill:#ffe1e1
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/pcodeparse.cc:205-227]()

### Semantic Template Compilation

P-code templates are compiled into `ConstructTpl` objects containing:

- **OpTpl**: Template for a single P-code operation (opcode + input/output varnodes)
- **VarnodeTpl**: Template for a varnode (space + offset + size, potentially symbolic)
- **HandleTpl**: Template for constructor output values

These templates are instantiated at runtime with concrete addresses and sizes during instruction decoding.

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/pcodeparse.cc:94-102]()

---

## ModelRules and Calling Conventions

The **ModelRules** system specifies how function parameters and return values are assigned to storage locations (registers, stack). It provides a declarative framework for encoding calling conventions.

### Rule Evaluation Pipeline

```mermaid
graph TB
    Proto["PrototypePieces<br/>Function Signature"]
    
    Proto --> ParamList["ParamListStandard<br/>Rule Evaluator"]
    
    ParamList --> RuleSeq["ModelRule Sequence"]
    
    RuleSeq --> Rule1["ModelRule 1"]
    RuleSeq --> Rule2["ModelRule 2"]
    RuleSeq --> Rule3["ModelRule 3"]
    
    Rule1 --> Filter1["DatatypeFilter<br/>Type Constraint"]
    Rule1 --> Qualifier1["QualifierFilter<br/>Position/Context"]
    Rule1 --> Action1["AssignAction<br/>Storage Assignment"]
    
    Filter1 --> MetaCheck["MetaTypeFilter<br/>Check TYPE_INT, etc"]
    Filter1 --> SizeCheck["SizeRestrictedFilter<br/>Check Size Range"]
    Filter1 --> AggCheck["HomogeneousAggregate<br/>Check Float Arrays"]
    
    Action1 --> ConsumeAs["ConsumeAs<br/>Allocate Register"]
    Action1 --> MultiSlot["MultiSlotAssign<br/>Join Multiple Regs"]
    Action1 --> GotoStack["GotoStack<br/>Allocate Stack Slot"]
    Action1 --> ConvertPtr["ConvertToPointer<br/>Pass by Reference"]
    
    Action1 --> Storage["ParameterPieces<br/>Address + Flags"]
    
    style ParamList fill:#e1ffe1
    style Action1 fill:#ffe1e1
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/modelrules.cc:814-887]()

### Filter Types

Filters determine whether a rule applies to a specific parameter:

| Filter Class | Purpose | Example |
|--------------|---------|---------|
| **DatatypeFilter** | Match by type | `MetaTypeFilter(TYPE_FLOAT)` |
| **SizeRestrictedFilter** | Match by size range | `minSize=4, maxSize=8` |
| **HomogeneousAggregate** | Match arrays of primitives | `[float, float, float, float]` |
| **PositionMatchFilter** | Match by parameter index | `position=0` (first param) |
| **VarargsFilter** | Match variadic args | `pos >= firstVarArgSlot` |
| **DatatypeMatchFilter** | Match other parameter's type | `position=-1` (return type) |
| **AndFilter** | Combine multiple filters | Logical AND of sub-filters |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/modelrules.cc:100-334]()

### Action Types

Actions specify how storage is allocated when a rule matches:

| Action Class | Behavior | Use Case |
|--------------|----------|----------|
| **ConsumeAs** | Allocate from resource class | Standard register allocation |
| **GotoStack** | Allocate stack space | Overflow parameters |
| **MultiSlotAssign** | Join multiple registers | 128-bit values in 64-bit regs |
| **MultiMemberAssign** | Join per-primitive | Struct with multiple fields |
| **ConvertToPointer** | Pass by hidden pointer | Large struct return values |
| **HiddenReturnAssign** | Allocate hidden return slot | ABI-specific return handling |
| **ConsumeExtra** | Consume padding registers | Alignment requirements |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/modelrules.cc:343-812]()

### Resource Management

The `ParamListStandard` class manages storage resources through parallel arrays:

- **status[]**: Tracks allocation state per resource group (0=free, -1=consumed)
- **ParamEntry list**: Defines available registers/stack regions with type constraints
- **Resource groups**: Logical groupings (general purpose, floating point, vector)

When evaluating rules:
1. Iterate through `ModelRule` objects in priority order
2. For each parameter, evaluate filters against current prototype state
3. If filters pass, execute action to allocate storage
4. Update `status[]` array to mark consumed resources
5. Continue to next parameter

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/modelrules.cc:429-621]()

### Example: x86-64 System V ABI

```xml
<default_proto>
  <prototype name="__stdcall" extrapop="0">
    <input>
      <pentry maxsize="8" minsize="1">
        <register name="RDI"/>
      </pentry>
      <pentry maxsize="8" minsize="1">
        <register name="RSI"/>
      </pentry>
      <pentry maxsize="8" minsize="1">
        <register name="RDX"/>
      </pentry>
      <pentry maxsize="500" minsize="1">
        <addr space="stack" offset="0"/>
      </pentry>
    </input>
    <output>
      <pentry maxsize="8" minsize="1">
        <register name="RAX"/>
      </pentry>
    </output>
  </prototype>
</default_proto>
```

This configuration creates:
- First 3 integer params in RDI, RSI, RDX
- Remaining params on stack
- Integer return value in RAX

Complex rules can be added via `<rule>` elements to handle special cases like homogeneous float aggregates, variadic functions, or hidden return pointers.

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/modelrules.cc:891-918](), [bias-core/cxx/decompiler/ghidra/decompile/architecture.cc:741-806]()

---

## Parser Integration

The three parsers integrate into the architecture initialization sequence:

```mermaid
sequenceDiagram
    participant Main
    participant Arch as Architecture
    participant Trans as Translate
    participant SC as SleighCompile
    participant XML as XML Parser
    participant Pcode as P-code Parser
    
    Main->>Arch: Architecture()
    Main->>Arch: restoreFromSpec(store)
    
    Arch->>Trans: buildTranslator(store)
    Trans->>SC: SleighCompile()
    Trans->>SC: new SleighBase()
    
    SC->>SC: sleighparse()<br/>Parse .slaspec
    SC->>SC: Build symbol tables
    SC->>SC: Build constructor tree
    
    Arch->>XML: parseProcessorConfig(store)
    XML->>XML: xmlparse()<br/>Parse processor_spec.xml
    XML->>Arch: Set endianness, spaces
    
    Arch->>XML: parseCompilerConfig(store)
    XML->>XML: xmlparse()<br/>Parse compiler_spec.xml
    XML->>Arch: Create ProtoModels
    
    Arch->>Pcode: PcodeInjectLibrary::decode()
    Pcode->>Pcode: pcodeparse()<br/>Parse injections
    Pcode->>Arch: Register ConstructTpl
    
    Arch->>Main: Ready for analysis
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/architecture.cc:624-658]()

---

## Error Handling

All three parsers use similar error reporting mechanisms:

- **sleigherror()**: Reports Sleigh compilation errors with line numbers
- **xmlerror()**: Reports XML parsing errors with element context  
- **pcodeerror()**: Reports P-code semantic errors

Errors are collected during parsing and reported through exceptions (`LowlevelError`, `ParseError`). The compilers perform validation:

- **Type checking**: Varnode sizes, operator compatibility
- **Symbol resolution**: All references must resolve to defined symbols
- **Semantic validation**: P-code operations must be well-formed

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/slghparse.cc:98-102](), [bias-core/cxx/decompiler/ghidra/decompile/xml.cc:188-189](), [bias-core/cxx/decompiler/ghidra/decompile/pcodeparse.cc:98]()

---

# Page: Control Flow and Transformations

# Control Flow and Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-core/cxx/decompiler/ghidra/decompile/architecture.cc](bias-core/cxx/decompiler/ghidra/decompile/architecture.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/emulate.cc](bias-core/cxx/decompiler/ghidra/decompile/emulate.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/emulate.hh](bias-core/cxx/decompiler/ghidra/decompile/emulate.hh)
- [bias-core/cxx/decompiler/ghidra/decompile/flow.cc](bias-core/cxx/decompiler/ghidra/decompile/flow.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc](bias-core/cxx/decompiler/ghidra/decompile/funcdata_varnode.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/modelrules.cc](bias-core/cxx/decompiler/ghidra/decompile/modelrules.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/subflow.cc](bias-core/cxx/decompiler/ghidra/decompile/subflow.cc)
- [bias-core/cxx/decompiler/ghidra/decompile/translate.cc](bias-core/cxx/decompiler/ghidra/decompile/translate.cc)

</details>



## Purpose and Scope

This page describes how the Ghidra decompiler engine analyzes and manipulates control flow within functions. It covers control flow tracing through the `FlowInfo` class, basic block graph construction and manipulation, jump table recovery for switch statements, and p-code transformations that optimize or simplify the intermediate representation. 

For information about the p-code IR itself and semantic templates, see [P-code IR and Semantics](#4.1). For symbol and type systems, see [Symbol and Type Management](#4.2). For the overall Rust analysis framework built on top of Ghidra, see [Rust Analysis Framework](#5).

---

## FlowInfo: Control Flow Tracing

The `FlowInfo` class manages the discovery and tracing of control flow through machine instructions. It translates machine code into p-code operations while maintaining information about visited instructions, unprocessed addresses, and control flow relationships.

### Core Components

```mermaid
graph TB
    FlowInfo["FlowInfo"]
    Funcdata["Funcdata<br/>(Function Data)"]
    PcodeOpBank["PcodeOpBank<br/>(P-code Ops)"]
    BlockGraph["BlockGraph<br/>(Basic Blocks)"]
    Translate["Translate<br/>(SLEIGH)"]
    
    FlowInfo --> Funcdata
    FlowInfo --> PcodeOpBank
    FlowInfo --> BlockGraph
    FlowInfo --> Translate
    
    FlowInfo --> visited["visited<br/>map<Address,VisitStat>"]
    FlowInfo --> addrlist["addrlist<br/>vector<Address>"]
    FlowInfo --> unprocessed["unprocessed<br/>vector<Address>"]
    FlowInfo --> tablelist["tablelist<br/>vector<PcodeOp*>"]
    
    style FlowInfo fill:#f9f9f9
    style visited fill:#e8e8e8
    style addrlist fill:#e8e8e8
    style unprocessed fill:#e8e8e8
    style tablelist fill:#e8e8e8
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:20-76]()

### Instruction Processing Flow

The `FlowInfo::processInstruction()` method coordinates the translation of a single machine instruction and analysis of its control flow properties:

```mermaid
graph TD
    Start["processInstruction(curaddr)"]
    Translate["glb->translate->oneInstruction()"]
    Mark["Mark instruction visited<br/>visited[curaddr]"]
    XRef["xrefControlFlow()"]
    
    CheckFallthru{"Has<br/>fallthru?"}
    AddNext["addrlist.push_back(curaddr+step)"]
    End["Return isfallthru"]
    
    Start --> Translate
    Translate --> Mark
    Mark --> XRef
    XRef --> CheckFallthru
    CheckFallthru -->|Yes| AddNext
    CheckFallthru -->|No| End
    AddNext --> End
    
    XRef --> MarkBasic["Mark CPUI_BRANCH/CBRANCH<br/>targets as basic block starts"]
    XRef --> CollectCalls["Collect CPUI_CALL ops<br/>into qlst"]
    XRef --> CollectIndirect["Collect CPUI_BRANCHIND<br/>into tablelist"]
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:371-483]()

| Method | Purpose |
|--------|---------|
| `processInstruction()` | Translate one instruction and analyze control flow |
| `xrefControlFlow()` | Walk through p-code ops, identify branches, mark basic block starts |
| `fallthru()` | Process a sequence of fall-through instructions until branch |
| `setFallthruBound()` | Determine how far to follow fall-through flow before hitting visited code |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:241-359](), [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:486-581]()

### Control Flow Operations Handling

Different p-code operations require different control flow analysis:

| OpCode | Handling |
|--------|----------|
| `CPUI_BRANCH` | Absolute or relative branch; mark target as basic block start |
| `CPUI_CBRANCH` | Conditional branch; both target and fall-through are basic block starts |
| `CPUI_BRANCHIND` | Indirect branch; add to `tablelist` for jump table recovery |
| `CPUI_CALL` | Setup `FuncCallSpecs` via `setupCallSpecs()` |
| `CPUI_CALLIND` | Indirect call; setup specs via `setupCallindSpecs()` |
| `CPUI_RETURN` | End of control flow in this path |
| `CPUI_CALLOTHER` | User-defined op; may be injection point |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:263-340]()

---

## Block Graph Generation and Manipulation

The decompiler constructs a control flow graph of basic blocks from the traced p-code operations. The `BlockGraph` and associated `BlockBasic` classes manage this representation.

### Basic Block Construction

```mermaid
graph LR
    PcodeOps["P-code Ops<br/>(with startbasic marks)"]
    BlockBasic["BlockBasic<br/>Objects"]
    BlockGraph["BlockGraph"]
    
    PcodeOps -->|"Split on<br/>startbasic"| BlockBasic
    BlockBasic -->|"Add to"| BlockGraph
    
    BlockBasic --> OpList["list<PcodeOp*>"]
    BlockBasic --> InEdges["In Edges"]
    BlockBasic --> OutEdges["Out Edges"]
```

Each `BlockBasic` contains:
- A sequential list of `PcodeOp` operations
- Input edges from predecessor blocks
- Output edges to successor blocks
- Flags indicating properties (entry point, switch block, loop header, etc.)

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:1-39]()

### Block Removal and Edge Manipulation

The decompiler must maintain data-flow consistency when removing or modifying basic blocks:

```mermaid
graph TD
    RemoveBlock["blockRemoveInternal(bb)"]
    PushMulti["pushMultiequals(bb)<br/>Preserve data flow"]
    PatchEdges["Patch MULTIEQUAL ops<br/>in successor blocks"]
    RemoveOps["Delete all ops in block"]
    RemoveFromGraph["bblocks.removeBlock(bb)"]
    
    RemoveBlock --> PushMulti
    PushMulti --> PatchEdges
    PatchEdges --> RemoveOps
    RemoveOps --> RemoveFromGraph
    
    PushMulti --> CreateArtificial["Create artificial MULTIEQUAL<br/>in output block"]
    PatchEdges --> RemoveInput["opRemoveInput()<br/>from MULTIEQUAL"]
    PatchEdges --> ZeroMulti["opZeroMulti()<br/>Convert to COPY if needed"]
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:241-317]()

### Block Removal Methods

| Method | Purpose |
|--------|---------|
| `blockRemoveInternal()` | Remove block, patch MULTIEQUAL ops, delete ops |
| `pushMultiequals()` | Create artificial MULTIEQUALs to preserve data flow when removing block |
| `branchRemoveInternal()` | Remove a single outgoing edge, patch affected MULTIEQUALs |
| `removeUnreachableBlocks()` | Find and remove blocks not reachable from entry point |
| `opZeroMulti()` | Convert MULTIEQUAL with 0 or 1 inputs to COPY |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:84-213](), [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:318-390]()

---

## Jump Table Recovery

Jump tables implement switch statements by computing an index and branching indirectly. The decompiler recovers the structure of jump tables to properly represent switch statements in the output.

### Jump Table Analysis Pipeline

```mermaid
graph TD
    BRANCHIND["CPUI_BRANCHIND<br/>Detected"]
    Link["linkJumpTable(op)<br/>Check for override"]
    Recover["recoverJumpTable()<br/>Analyze or use override"]
    Stage["stageJumpTable()<br/>Build partial function"]
    Simplify["Simplify with<br/>'jumptable' action"]
    Extract["jt->recoverAddresses()<br/>Extract destinations"]
    Switch["switchOver()<br/>Map to basic blocks"]
    
    BRANCHIND --> Link
    Link -->|"No override"| Recover
    Link -->|"Has override"| Recover
    Recover --> Stage
    Stage --> Simplify
    Simplify --> Extract
    Extract --> Switch
    
    style BRANCHIND fill:#f9f9f9
    style Extract fill:#e8e8e8
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:423-671]()

### JumpTable Recovery Process

The `Funcdata::recoverJumpTable()` method coordinates jump table analysis:

1. **Check for existing table**: Call `linkJumpTable()` to see if a `JumpTable` object already exists for this op
2. **Create partial function**: Build a simplified copy of the function using `truncatedFlow()`
3. **Run simplification**: Execute the "jumptable" action sequence to simplify the partial function
4. **Recover addresses**: Invoke `JumpTable::recoverAddresses()` to extract destination addresses
5. **Map to blocks**: Call `JumpTable::switchOver()` to map addresses to basic block indices

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:475-545](), [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:628-671]()

### Multi-stage Recovery

```mermaid
graph LR
    Stage0["Initial Detection"]
    Stage1["First Stage Recovery<br/>jt->getStage()==1"]
    StageMulti["jt->recoverMultistage()"]
    Final["Complete Table"]
    
    Stage0 -->|"Override or<br/>partial info"| Stage1
    Stage0 -->|"Normal flow"| Final
    Stage1 --> StageMulti
    StageMulti --> Final
```

Some jump tables require multiple analysis passes. The `JumpTable::getStage()` method returns:
- **0**: Table is complete or standard recovery applies
- **1**: Incomplete table requiring multi-stage recovery via `recoverMultistage()`

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:459-473](), [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:530-533]()

### Early Failure Detection

The `earlyJumpTableFail()` method performs a quick backtrack from the BRANCHIND to detect cases where analysis will fail:

```mermaid
graph TD
    Start["earlyJumpTableFail(op)"]
    Backtrack["Backtrack from op->getIn(0)"]
    CheckCALLOTHER{"Found uninjected<br/>CALLOTHER?"}
    Fail["Return true<br/>(will fail)"]
    Continue["Return false<br/>(may succeed)"]
    
    Start --> Backtrack
    Backtrack --> CheckCALLOTHER
    CheckCALLOTHER -->|Yes| Fail
    CheckCALLOTHER -->|No| Continue
```

This prevents wasting analysis time on tables that form their address through uninjected user-defined operations.

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:548-626]()

---

## P-code Transformations

The decompiler applies various transformations to simplify and optimize the p-code representation. These transformations operate on data-flow patterns to recover higher-level constructs.

### SubvariableFlow: Logical Value Tracing

The `SubvariableFlow` class traces "logical" values that occupy only part of a larger storage location. For example, a 1-byte value stored in a 4-byte register, or a boolean flag in the least significant bit.

```mermaid
graph TD
    Input["Input Varnode<br/>(partial logical value)"]
    SetReplace["setReplacement(vn, mask)<br/>Create ReplaceVarnode"]
    Worklist["Add to worklist"]
    
    Trace["Trace forward/backward"]
    Forward["traceForward()<br/>Through descendants"]
    Backward["traceBackward()<br/>Through definitions"]
    
    Build["Build logical subgraph<br/>ReplaceOp nodes"]
    Apply["doReplacement()<br/>Transform actual p-code"]
    
    Input --> SetReplace
    SetReplace --> Worklist
    Worklist --> Trace
    Trace --> Forward
    Trace --> Backward
    Forward --> Build
    Backward --> Build
    Build --> Apply
    
    style Build fill:#e8e8e8
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/subflow.cc:54-150]()

### SubvariableFlow Core Data Structures

| Class | Purpose |
|-------|---------|
| `ReplaceVarnode` | Represents a node in the logical subgraph (maps to actual Varnode) |
| `ReplaceOp` | Represents an operation in the logical subgraph (maps to actual PcodeOp) |
| `PatchRecord` | Records a transformation to apply during replacement |

**Key Fields:**
- `ReplaceVarnode::mask` - Bitmask identifying which bits represent the logical value
- `ReplaceVarnode::replacement` - The new smaller Varnode to use after transformation
- `ReplaceOp::opc` - The operation to perform on the logical values

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/subflow.cc:158-196]()

### Forward Tracing Through Operations

The `traceForward()` method follows a logical value through its uses:

```mermaid
graph TD
    Start["traceForward(rvn)"]
    IterDesc["Iterate descendants"]
    
    CheckOp{"Op type?"}
    
    COPY["CPUI_COPY<br/>CPUI_MULTIEQUAL<br/>CPUI_INT_NEGATE<br/>Pass through mask"]
    
    AND["CPUI_INT_AND<br/>Check if mask cleared"]
    
    OR["CPUI_INT_OR<br/>Check if mask set"]
    
    SHIFT["CPUI_INT_LEFT<br/>CPUI_INT_RIGHT<br/>Adjust mask"]
    
    EXT["CPUI_INT_ZEXT<br/>CPUI_INT_SEXT<br/>Pass as COPY"]
    
    CALL["CPUI_CALL<br/>tryCallPull()"]
    
    CreateLink["createLink()<br/>Add to subgraph"]
    
    Start --> IterDesc
    IterDesc --> CheckOp
    CheckOp --> COPY
    CheckOp --> AND
    CheckOp --> OR
    CheckOp --> SHIFT
    CheckOp --> EXT
    CheckOp --> CALL
    
    COPY --> CreateLink
    AND --> CreateLink
    OR --> CreateLink
    SHIFT --> CreateLink
    EXT --> CreateLink
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/subflow.cc:333-591]()

### Backward Tracing Through Definitions

The `traceBackward()` method follows a logical value to its sources:

| Source Op | Handling |
|-----------|----------|
| `CPUI_COPY`, `CPUI_MULTIEQUAL` | Trace through to input(s) with same mask |
| `CPUI_INT_AND` | Trace if mask is preserved or extended by AND constant |
| `CPUI_INT_OR` | Trace if OR doesn't affect masked bits |
| `CPUI_INT_LEFT` | Adjust mask right to compensate for shift |
| `CPUI_INT_RIGHT` | Adjust mask left to compensate for shift |
| `CPUI_INT_ZEXT`, `CPUI_INT_SEXT` | Trace to input with appropriate mask |
| `CPUI_SUBPIECE` | Trace to input with shifted mask |
| `CPUI_PIECE` | Trace to appropriate piece input |

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/subflow.cc:638-912]()

### Patch Application

Once the logical subgraph is built, `doReplacement()` applies the transformations:

```mermaid
graph LR
    CreateNew["Create new smaller<br/>Varnodes/PcodeOps"]
    Replace["Replace original<br/>Varnodes in graph"]
    Destroy["Destroy old<br/>Varnodes/PcodeOps"]
    
    CreateNew --> Replace
    Replace --> Destroy
    
    CreateNew --> NewUnique["newUnique(flowsize)"]
    CreateNew --> NewOp["newOp(...)"]
    Replace --> opSetInput["opSetInput()"]
    Replace --> opSetOutput["opSetOutput()"]
    Destroy --> opDestroy["opDestroy()"]
```

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/subflow.cc:1359-1641]()

### SubvariableFlow Restrictions

The transformation has several modes controlled by flags:

| Flag | Meaning |
|------|---------|
| `sextrestrictions` | Only trace sign-extended values (stricter) |
| `aggressive` | More aggressive tracing, fewer restrictions |
| `returnsTraversed` | All return ops have been processed for consistency |

When `sextrestrictions` is enabled:
- Values must be properly sign-extended from `flowsize` to their actual size
- Type-locked values must match `flowsize`
- Input/persistent values must match `flowsize`

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/subflow.cc:97-127]()

### Other Transformations Overview

While `SubvariableFlow` is the most complex transformation, the decompiler includes several others:

| Transformation | Purpose | Key Classes/Methods |
|----------------|---------|---------------------|
| **SplitFlow** | Split data-flow through artificial constructs | Not directly visible in provided files |
| **SubfloatFlow** | Handle floating-point subpiece operations | Not directly visible in provided files |
| **LaneDivide** | Split SIMD/vector operations into lanes | Related to `LanedRegister` in architecture |

These transformations follow similar patterns:
1. Identify a data-flow pattern
2. Build a logical representation of the simplified operation
3. Replace the original p-code with simpler constructs

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/architecture.cc:285-318]() (LanedRegister support)

---

## Integration with Analysis Pipeline

Control flow and transformations integrate into the broader decompilation process:

```mermaid
graph TD
    Translate["Machine Code<br/>Translation"]
    Flow["FlowInfo<br/>Control Flow Tracing"]
    Blocks["BlockGraph<br/>Construction"]
    JumpTables["Jump Table<br/>Recovery"]
    Heritage["SSA Construction<br/>(Heritage)"]
    Transform["P-code<br/>Transformations"]
    Structure["Control Flow<br/>Structuring"]
    
    Translate --> Flow
    Flow --> Blocks
    Blocks --> JumpTables
    JumpTables --> Heritage
    Heritage --> Transform
    Transform --> Structure
    
    Flow -->|"Mark basic<br/>block starts"| Blocks
    JumpTables -->|"Resolve indirect<br/>branches"| Blocks
    Transform -->|"SubvariableFlow,<br/>etc."| Structure
```

The transformations are typically applied as part of the ActionDatabase rules after basic control flow and SSA form are established. The simplified p-code makes subsequent analysis and decompilation more effective.

**Sources:** [bias-core/cxx/decompiler/ghidra/decompile/flow.cc:1-76](), [bias-core/cxx/decompiler/ghidra/decompile/funcdata_block.cc:699-729]()

---

# Page: Rust Analysis Framework

# Rust Analysis Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-compat-fwhunt/src/group.rs](bias-compat-fwhunt/src/group.rs)
- [bias-core/src/analyses/dataflow/liveness.rs](bias-core/src/analyses/dataflow/liveness.rs)
- [bias-core/src/analyses/dataflow/reaching_constants.rs](bias-core/src/analyses/dataflow/reaching_constants.rs)
- [bias-core/src/analyses/dataflow/reaching_definitions.rs](bias-core/src/analyses/dataflow/reaching_definitions.rs)
- [bias-core/src/analyses/stack/aliases.rs](bias-core/src/analyses/stack/aliases.rs)
- [bias-core/src/analyses/stack/reaching_constants.rs](bias-core/src/analyses/stack/reaching_constants.rs)
- [bias-core/src/analyses/stack/reaching_definitions.rs](bias-core/src/analyses/stack/reaching_definitions.rs)
- [bias-core/src/analyses/stack/reaching_provenance.rs](bias-core/src/analyses/stack/reaching_provenance.rs)
- [bias-core/src/analyses/stack/reaching_uninit.rs](bias-core/src/analyses/stack/reaching_uninit.rs)
- [bias-core/src/cfg/context.rs](bias-core/src/cfg/context.rs)
- [bias-core/src/cfg/guided.rs](bias-core/src/cfg/guided.rs)
- [bias-core/src/cfg/icfg.rs](bias-core/src/cfg/icfg.rs)
- [bias-core/src/cfg/tables.rs](bias-core/src/cfg/tables.rs)
- [bias-core/src/project/mod.rs](bias-core/src/project/mod.rs)
- [bias-core/src/region/mod.rs](bias-core/src/region/mod.rs)

</details>



## Purpose and Scope

The Rust Analysis Framework provides the core analysis infrastructure in `bias-core` that orchestrates binary analysis workflows. This framework manages project state, constructs interprocedural control flow graphs (ICFGs), and performs dataflow analyses on lifted intermediate representation. It serves as the primary interface between the Ghidra decompiler engine and higher-level vulnerability detection tools.

For details on the underlying Ghidra C++ decompiler implementation, see [Ghidra Decompiler Engine](#4). For information on ICFG construction algorithms and table recovery, see [Project and ICFG Construction](#5.1). For specific dataflow analysis implementations, see [Dataflow Analyses](#5.2).

---

## Project: The Central Analysis Orchestrator

The `Project` struct [bias-core/src/project/mod.rs:54-70]() is the primary container for all analysis state and orchestrates the entire analysis pipeline. It maintains references to all critical analysis components and provides a unified interface for binary analysis operations.

### Project Structure and Components

```mermaid
graph TB
    Project["Project<br/>(mod.rs:54)"]
    
    subgraph "Binary Representation"
        Lifter["Lifter<br/>Architecture abstraction"]
        Memory["Memory<br/>Region management"]
        ICFG["ICFG<br/>StableDiGraph"]
    end
    
    subgraph "Instruction & Block Tables"
        InsnTable["InsnTermTable<br/>Instruction storage"]
        CodeBlockTable["CodeBlockTable<br/>Basic blocks"]
        FunctionTable["FunctionTable<br/>Function boundaries"]
    end
    
    subgraph "Analysis Results"
        DataTypeDB["DataTypeDB<br/>Recovered types"]
        TypeDB["TypeDB<br/>Type definitions"]
        AnalysisManager["AnalysisManager<br/>Pluggable analyses"]
    end
    
    subgraph "Metadata & Symbols"
        SymbolTable["SymbolTable<br/>Named entities"]
        InjectionManager["InjectionManager<br/>Fixups & overrides"]
        FunctionSummaryTable["FunctionSummaryTable<br/>Summary info"]
    end
    
    Project --> Lifter
    Project --> Memory
    Project --> ICFG
    Project --> InsnTable
    Project --> CodeBlockTable
    Project --> FunctionTable
    Project --> DataTypeDB
    Project --> TypeDB
    Project --> AnalysisManager
    Project --> SymbolTable
    Project --> InjectionManager
    Project --> FunctionSummaryTable
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `lifter` | `Lifter` | Architecture-specific IR translation and register mapping |
| `memory` | `Memory` | Memory region management with address-based indexing |
| `icfg` | `ICFG` | Interprocedural control flow graph (petgraph-based) |
| `itable` | `InsnTermTable` | Storage for lifted instruction terms |
| `cbtable` | `CodeBlockTable` | Basic block definitions and metadata |
| `ftable` | `FunctionTable` | Function boundaries and entry points |
| `datadb` | `DataTypeDB` | Recovered data type information |
| `typedb` | `TypeDB` | Type definition database |
| `manager` | `AnalysisManager` | Orchestrates pluggable analyses |
| `injections` | `InjectionManager` | Call fixups and register value overrides |

**Sources:** [bias-core/src/project/mod.rs:54-70]()

### Project Contexts

The framework provides immutable and mutable context views for safe concurrent access to project state:

```mermaid
graph LR
    Project["Project"]
    
    ProjectContext["ProjectContext&lt;'a, P&gt;<br/>(mod.rs:72-85)"]
    ProjectContextMut["ProjectContextMut&lt;'a&gt;<br/>(mod.rs:126-139)"]
    
    subgraph "Immutable References"
        PC_Lifter["&lifter"]
        PC_ICFG["&icfg"]
        PC_Tables["&itable, &cbtable,<br/>&ftable, etc."]
    end
    
    subgraph "Mutable References"
        PCM_ICFG["&mut icfg"]
        PCM_Tables["&mut itable,<br/>&mut cbtable, etc."]
    end
    
    Project -->|"tables()"| ProjectContext
    Project -->|"tables_mut()"| ProjectContextMut
    
    ProjectContext --> PC_Lifter
    ProjectContext --> PC_ICFG
    ProjectContext --> PC_Tables
    
    ProjectContextMut --> PCM_ICFG
    ProjectContextMut --> PCM_Tables
```

These context structs [bias-core/src/project/mod.rs:72-174]() enable analyses to access project state without holding direct references to the entire `Project`, facilitating modular analysis implementations.

**Sources:** [bias-core/src/project/mod.rs:54-174](), [bias-core/src/project/mod.rs:297-330]()

---

## Memory Representation and Region Management

The `Memory` struct [bias-core/src/region/mod.rs:350-352]() provides address-space management using interval maps. Binary segments are represented as `Region` objects with permissions, endianness, and byte content.

### Memory Architecture

```mermaid
graph TB
    Memory["Memory<br/>(region/mod.rs:350)"]
    IntervalMap["IntervalMap&lt;Address, Region&gt;<br/>iset crate"]
    
    Region1["Region<br/>'.text' segment"]
    Region2["Region<br/>'.data' segment"]
    Region3["Region<br/>Stack region"]
    
    subgraph "Region Properties"
        Name["name: Ustr"]
        Range["range: Range&lt;Address&gt;"]
        Bytes["bytes: Vec&lt;u8&gt;"]
        Endian["endian: Endian"]
        Flags["code, read_only,<br/>external flags"]
    end
    
    Memory --> IntervalMap
    IntervalMap -->|"intervals"| Region1
    IntervalMap -->|"intervals"| Region2
    IntervalMap -->|"intervals"| Region3
    
    Region1 --> Name
    Region1 --> Range
    Region1 --> Bytes
    Region1 --> Endian
    Region1 --> Flags
```

**Key Operations:**

| Method | Location | Purpose |
|--------|----------|---------|
| `find_region()` | [bias-core/src/region/mod.rs:404-416]() | Locate region containing an address |
| `view_bytes()` | [bias-core/src/region/mod.rs:436-446]() | Read byte slice at address |
| `read_value<T>()` | [bias-core/src/region/mod.rs:479-487]() | Read typed value with endianness |
| `read_pointer()` | [bias-core/src/region/mod.rs:489-498]() | Read pointer value of specified bit width |
| `free_regions()` | [bias-core/src/region/mod.rs:511-548]() | Compute unmapped address ranges |

The `Region` struct [bias-core/src/region/mod.rs:21-31]() encapsulates segment properties including name, address bounds, endianness, permissions (code/read-only/external), and raw bytes. Regions support read/write operations with automatic endianness conversion.

**Sources:** [bias-core/src/region/mod.rs:1-348](), [bias-core/src/region/mod.rs:350-573]()

---

## Control Flow Graph Construction

The ICFG (Interprocedural Control Flow Graph) construction is the core of the binary analysis pipeline. The `ICFG` type [bias-core/src/cfg/icfg.rs:53-71]() is a wrapper around `StableDiGraph<CodeBlockId, FlowKind>` from petgraph.

### ICFG Construction Pipeline

```mermaid
graph TB
    LoadedBinary["LoadedBinary<br/>Input binary"]
    ICFGBuilder["ICFGBuilder<br/>(icfg.rs:374)"]
    
    subgraph "Stage 1: Instruction Discovery"
        LinearSweep["Linear sweep<br/>from entry points"]
        InsnInfo["InsnInfo::new()<br/>(insn/mod.rs)"]
        InsnTable["InsnInfoTable<br/>Lifted instructions"]
    end
    
    subgraph "Stage 2: Block Formation"
        BlockBoundaries["Identify block<br/>boundaries"]
        CodeBlockTable["CodeBlockTable<br/>Basic blocks"]
        ICFGGraph["ICFG Graph<br/>Nodes & edges"]
    end
    
    subgraph "Stage 3: Function Recovery"
        FunctionStarts["Detect function<br/>entry points"]
        ExpandFunction["expand_function()<br/>(icfg.rs:390)"]
        FunctionTable["FunctionTable<br/>Function boundaries"]
    end
    
    subgraph "Stage 4: Refinement"
        TableRecovery["TableRecovery<br/>(tables.rs:88)"]
        SwitchResolution["Resolve indirect<br/>jumps & switches"]
        Fixups["Apply call fixups"]
    end
    
    LoadedBinary --> ICFGBuilder
    ICFGBuilder --> LinearSweep
    LinearSweep --> InsnInfo
    InsnInfo --> InsnTable
    
    InsnTable --> BlockBoundaries
    BlockBoundaries --> CodeBlockTable
    CodeBlockTable --> ICFGGraph
    
    ICFGGraph --> FunctionStarts
    FunctionStarts --> ExpandFunction
    ExpandFunction --> FunctionTable
    
    FunctionTable --> TableRecovery
    TableRecovery --> SwitchResolution
    SwitchResolution --> Fixups
```

**Sources:** [bias-core/src/cfg/icfg.rs:374-651](), [bias-core/src/cfg/icfg.rs:653-1466]()

### ICFG Edge Types

The `FlowKind` enum represents control flow edge types in the ICFG:

| Flow Kind | Description | Example |
|-----------|-------------|---------|
| `Fall` | Fall-through execution | Sequential instructions |
| `Branch` | Conditional/unconditional branch | `jmp`, `je` |
| `Call` | Function call | `call` instruction |
| `CallBranch` | Call that may not return | Call to `exit()` |
| `TailCallBranch` | Tail call optimization | Jump to another function |
| `Return` | Function return | `ret` instruction |
| `SwitchCase` | Switch table case | Computed jump with bounds |

**Sources:** [bias-core/src/cfg/flow.rs]()

### Configuration Options

The `Configuration` struct [bias-core/src/cfg/icfg.rs:461-507]() controls ICFG construction behavior:

```rust
// Key configuration options:
use_loader_hints: bool                    // Use loader-provided entry points
use_function_start_patterns: bool         // Pattern-based function detection
resolve_switch_tables_greedily: bool      // Aggressive switch resolution
scan_indirect_xrefs_for_code: bool       // Follow data references for code
mark_xrefs_as_taken: bool                // Mark cross-references as targets
propagate_invalidity: bool               // Propagate invalid instruction ranges
```

**Sources:** [bias-core/src/cfg/icfg.rs:461-507]()

---

## Dataflow Analysis Framework

The Rust analysis framework provides both general dataflow analyses and stack-specific analyses. These analyses operate on the lifted IR and ICFG to compute variable definitions, liveness, and constant propagation.

### Analysis Architecture

```mermaid
graph TB
    AnalysisManager["AnalysisManager<br/>(project/analysis.rs)"]
    
    subgraph "General Dataflow"
        ReachingDefs["ReachingDefs<br/>(dataflow/reaching_definitions.rs)"]
        Liveness["Liveness<br/>(dataflow/liveness.rs)"]
        ReachingConsts["ReachingConsts<br/>(dataflow/reaching_constants.rs)"]
    end
    
    subgraph "Stack-Oriented"
        StackRefs["StackRefs<br/>(stack/aliases.rs)"]
        ReachingStackDefs["ReachingStackDefs<br/>(stack/reaching_definitions.rs)"]
        ReachingStackConsts["ReachingStackConsts<br/>(stack/reaching_constants.rs)"]
        ReachingUninitValues["ReachingUninitValues<br/>(stack/reaching_uninit.rs)"]
        ReachingStackProv["ReachingStackProv<br/>(stack/reaching_provenance.rs)"]
    end
    
    subgraph "Analysis Pattern"
        FunctionAnalysis["Per-function<br/>analysis"]
        BlockAnalysis["Per-block<br/>state"]
        WorklistAlg["Worklist algorithm<br/>with fixed-point"]
    end
    
    AnalysisManager --> ReachingDefs
    AnalysisManager --> Liveness
    AnalysisManager --> ReachingConsts
    AnalysisManager --> StackRefs
    AnalysisManager --> ReachingStackDefs
    AnalysisManager --> ReachingStackConsts
    AnalysisManager --> ReachingUninitValues
    AnalysisManager --> ReachingStackProv
    
    ReachingDefs --> FunctionAnalysis
    StackRefs --> FunctionAnalysis
    FunctionAnalysis --> BlockAnalysis
    BlockAnalysis --> WorklistAlg
```

**Sources:** [bias-core/src/analyses/dataflow/reaching_definitions.rs:1-329](), [bias-core/src/analyses/stack/aliases.rs:1-1063]()

### Stack Analysis Pattern

Stack analyses use a common pattern with abstract interpretation over stack references and register values:

```mermaid
graph TB
    StackRefValue["StackRefValue<br/>(aliases.rs:14)"]
    
    Top["Top<br/>Unknown value"]
    Val["Val(BitVec)<br/>Concrete constant"]
    Var["Var(BitVec)<br/>Stack offset"]
    Bot["Bot<br/>Undefined"]
    
    StackRefVisitor["StackRefVisitor<br/>(aliases.rs:617)"]
    BlockStackRefs["BlockStackRefs<br/>(aliases.rs:884)"]
    FunctionStackRefs["FunctionStackRefs<br/>(aliases.rs:920)"]
    
    StackRefValue --> Top
    StackRefValue --> Val
    StackRefValue --> Var
    StackRefValue --> Bot
    
    StackRefVisitor -->|"eval_insn()"| BlockStackRefs
    BlockStackRefs -->|"Per-block state"| FunctionStackRefs
    
    subgraph "Lattice Operations"
        Join["join(other)<br/>Meet in lattice"]
        Lift["lift2_val(), lift2_any()<br/>Arithmetic operations"]
    end
    
    StackRefValue --> Join
    StackRefValue --> Lift
```

The `StackRefValue` enum [bias-core/src/analyses/stack/aliases.rs:14-19]() represents abstract values in the analysis lattice:
- `Top`: Value is unknown (could be anything)
- `Val(BitVec)`: Concrete constant value
- `Var(BitVec)`: Stack pointer relative offset
- `Bot`: Undefined/uninitialized value

**Sources:** [bias-core/src/analyses/stack/aliases.rs:14-214](), [bias-core/src/analyses/stack/aliases.rs:617-882]()

### Reaching Definitions Analysis

The `ReachingDefs` analysis [bias-core/src/analyses/dataflow/reaching_definitions.rs:145-165]() computes which definitions reach each program point. It uses a fixed-point worklist algorithm with gen/kill sets:

```mermaid
graph TB
    GKBuilder["GKBuilder<br/>Gen/kill set builder"]
    RDBuilder["RDBuilder<br/>Reaching def propagator"]
    
    subgraph "Gen/Kill Sets"
        GenSets["gen_sets:<br/>IndexMap&lt;Location, Var&gt;"]
        KillSets["kill_sets:<br/>Map&lt;Var, FixedBitSet&gt;"]
    end
    
    subgraph "Per-Block State"
        Incoming["incoming: FixedBitSet<br/>Defs reaching block entry"]
        Outgoing["outgoing: FixedBitSet<br/>Defs reaching block exit"]
    end
    
    subgraph "Worklist Algorithm"
        Initialize["Initialize all blocks"]
        Iterate["Iterate until<br/>fixed point"]
        Merge["Merge predecessor<br/>outgoing sets"]
    end
    
    GKBuilder --> GenSets
    GKBuilder --> KillSets
    
    GenSets --> RDBuilder
    KillSets --> RDBuilder
    
    RDBuilder --> Incoming
    RDBuilder --> Outgoing
    
    Initialize --> Iterate
    Iterate --> Merge
    Merge -->|"Did change?"| Iterate
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `visit_def_at()` | Records definition in gen set, initializes kill set |
| `visit_use()` | (No-op for reaching definitions) |
| `analyse_function()` | Runs worklist algorithm to fixed point |

**Sources:** [bias-core/src/analyses/dataflow/reaching_definitions.rs:98-329]()

### Stack Constant Propagation

The `ReachingStackConsts` analysis [bias-core/src/analyses/stack/reaching_constants.rs:556-677]() propagates constant values through stack locations and registers. It uses the `ConstValue` lattice [bias-core/src/analyses/stack/reaching_constants.rs:17-21]() similar to `StackRefValue`.

```mermaid
graph TB
    ConstValue["ConstValue"]
    
    Top_C["Top<br/>Non-constant"]
    Val_C["Val(BitVec)<br/>Constant value"]
    Bot_C["Bot<br/>Uninitialized"]
    
    Visitor["ReachingStackConstsVisitor<br/>(reaching_constants.rs:172)"]
    
    subgraph "Evaluation"
        EvalExpr["eval_expr()<br/>Abstract interpretation"]
        EvalStmt["eval_stmt()<br/>Statement evaluation"]
        Loads["Handle stack loads"]
        Stores["Handle stack stores"]
    end
    
    ConstValue --> Top_C
    ConstValue --> Val_C
    ConstValue --> Bot_C
    
    Visitor --> EvalExpr
    Visitor --> EvalStmt
    EvalExpr --> Loads
    EvalStmt --> Stores
```

This analysis is critical for resolving indirect jumps and calls that depend on constant values.

**Sources:** [bias-core/src/analyses/stack/reaching_constants.rs:172-677]()

---

## Analysis Integration and Execution

The `AnalysisManager` [bias-core/src/project/analysis.rs]() provides a pluggable framework for registering and executing analyses with dependency resolution.

### Analysis Registration Pattern

```mermaid
graph LR
    Analysis["Analysis trait<br/>(analysis.rs)"]
    AnalysisInfo["AnalysisInfo trait<br/>Metadata"]
    
    Register["register()<br/>or register_with()"]
    Manager["AnalysisManager"]
    
    Analyse["analyse()<br/>Execute all"]
    Context["AnalysisContext<br/>Execution state"]
    
    Analysis --> AnalysisInfo
    Analysis --> Register
    Register --> Manager
    Manager --> Analyse
    Analyse --> Context
```

**Analysis Trait Requirements:**

```rust
// Every analysis must implement:
trait Analysis {
    fn id(&self) -> &Uuid;
    fn analyse(&mut self, project: &mut Project) -> Result<(), AnalysisError>;
}

trait AnalysisInfo {
    const NAME: &'static str;
    const UUID: Uuid;
    const DEPENDENCIES: &'static [AnalysisSchedule];
}
```

**Sources:** [bias-core/src/project/analysis.rs]()

### Dependency Scheduling

Analyses declare dependencies using `AnalysisSchedule`:

| Schedule Type | Meaning |
|---------------|---------|
| `Before(uuid)` | Must run before the specified analysis |
| `After(uuid)` | Must run after the specified analysis |
| `PreferAfter(uuid)` | Should run after if analysis is registered |

The manager topologically sorts analyses based on these constraints before execution.

**Sources:** [bias-core/src/project/analysis.rs]()

---

## Integration with Ghidra Decompiler

The Rust framework integrates with the Ghidra C++ decompiler through the `Lifter` abstraction, which provides access to the Ghidra translation engine while maintaining Rust safety.

### Lifting Pipeline

```mermaid
graph TB
    RawBytes["Raw Binary Bytes<br/>(Memory regions)"]
    
    Lifter["Lifter<br/>(lifter.rs)"]
    Translator["Translator<br/>Ghidra C++ engine"]
    IRBuilderArena["IRBuilderArena<br/>Temporary IR storage"]
    
    InsnInfo["InsnInfo<br/>(insn/mod.rs)"]
    InsnTerm["InsnTerm<br/>Lifted instruction"]
    
    subgraph "Ghidra Components"
        SleighEngine["Sleigh engine<br/>Decoding"]
        PcodeGen["P-code generation<br/>Semantics"]
        FlowInfo["FlowInfo<br/>Control flow"]
    end
    
    RawBytes --> Lifter
    Lifter --> Translator
    Lifter --> IRBuilderArena
    
    Translator --> SleighEngine
    SleighEngine --> PcodeGen
    PcodeGen --> FlowInfo
    
    IRBuilderArena --> InsnInfo
    InsnInfo --> InsnTerm
```

The `InsnInfo` struct [bias-core/src/cfg/insn/mod.rs]() wraps Ghidra's instruction representation and provides Rust-safe access to:
- Decoded instruction bytes and mnemonics
- Lifted IR operations (P-code translated to Rust IR)
- Control flow properties (branches, calls, returns)
- Target addresses for control flow instructions

**Sources:** [bias-core/src/lifter.rs](), [bias-core/src/cfg/insn/mod.rs]()

---

## Summary: Analysis Workflow

The complete analysis workflow follows this sequence:

```mermaid
graph TB
    Binary["Binary Input"]
    Project_New["Project::new()<br/>or from_file()"]
    
    BuildICFG["build_icfg()<br/>ICFGBuilder"]
    
    subgraph "ICFG Construction"
        Sweep["Linear sweep"]
        Blocks["Form blocks"]
        Functions["Recover functions"]
        Tables["Resolve switch tables"]
    end
    
    RegisterAnalyses["register_analysis()<br/>Stack & dataflow"]
    
    subgraph "Analysis Execution"
        StackAnalysis["Stack analyses<br/>(refs, defs, consts)"]
        DataflowAnalysis["Dataflow analyses<br/>(reaching defs, liveness)"]
    end
    
    QueryResults["Query analysis results<br/>get_analysis()"]
    
    Binary --> Project_New
    Project_New --> BuildICFG
    
    BuildICFG --> Sweep
    Sweep --> Blocks
    Blocks --> Functions
    Functions --> Tables
    
    Tables --> RegisterAnalyses
    RegisterAnalyses --> StackAnalysis
    RegisterAnalyses --> DataflowAnalysis
    
    StackAnalysis --> QueryResults
    DataflowAnalysis --> QueryResults
```

1. **Binary Loading**: `Project::new()` or `Project::from_file()` loads the binary and creates memory regions
2. **ICFG Construction**: `ICFGBuilder::build()` performs instruction discovery, block formation, function recovery, and switch resolution
3. **Analysis Registration**: Analyses are registered with the `AnalysisManager` via `register_analysis()`
4. **Analysis Execution**: `Project::analyse()` executes all registered analyses in dependency order
5. **Result Queries**: Analyses results are retrieved via `get_analysis::<T>()` or `try_get_analysis::<T>()`

This modular architecture allows the framework to support both built-in analyses and user-defined custom analyses through the same interface.

**Sources:** [bias-core/src/project/mod.rs:176-227](), [bias-core/src/project/mod.rs:450-490](), [bias-core/src/cfg/icfg.rs:574-651]()

---

# Page: Project and ICFG Construction

# Project and ICFG Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-compat-fwhunt/src/group.rs](bias-compat-fwhunt/src/group.rs)
- [bias-core/src/cfg/context.rs](bias-core/src/cfg/context.rs)
- [bias-core/src/cfg/guided.rs](bias-core/src/cfg/guided.rs)
- [bias-core/src/cfg/icfg.rs](bias-core/src/cfg/icfg.rs)
- [bias-core/src/cfg/tables.rs](bias-core/src/cfg/tables.rs)
- [bias-core/src/project/mod.rs](bias-core/src/project/mod.rs)
- [bias-core/src/region/mod.rs](bias-core/src/region/mod.rs)

</details>



## Purpose and Scope

This document describes the construction of the `Project` data structure and its core component, the Interprocedural Control Flow Graph (ICFG). The `Project` encapsulates all analysis state for a binary, including memory layout, instruction tables, code blocks, functions, and the ICFG that connects them. ICFG construction is the foundational phase that transforms raw binary bytes into a structured control flow representation suitable for subsequent analyses.

For information about dataflow analyses that operate on the constructed ICFG, see [Dataflow Analyses](#5.2). For artefact generation from the ICFG, see [Result Artefacts and Annotations](#5.3).

---

## Core Data Structures

### Project Structure

The `Project` struct ([bias-core/src/project/mod.rs:54-70]()) serves as the central container for all analysis state:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `Uuid` | Unique identifier for the project |
| `icfg` | `ICFG` | Interprocedural control flow graph |
| `itable` | `InsnTermTable` | Table of lifted instructions |
| `cbtable` | `CodeBlockTable` | Table of code blocks |
| `ftable` | `FunctionTable` | Table of recovered functions |
| `fstable` | `FunctionSummaryTable` | Function summaries |
| `symtab` | `SymbolTable` | Symbol table for named entities |
| `memory` | `Memory` | Memory regions and segments |
| `datadb` | `DataTypeDB` | Data type database |
| `typedb` | `TypeDB` | Type information database |
| `lifter` | `Lifter` | Architecture-specific lifter |
| `manager` | `AnalysisManager` | Registered analyses |
| `injections` | `InjectionManager` | Function stubs and fixups |

The `Project` is constructed via `Project::new()` or `Project::new_with()` ([bias-core/src/project/mod.rs:177-227]()), which performs the following steps:

1. Map binary regions into `Memory`
2. Initialize empty tables and databases
3. Call `build_icfg()` to construct the control flow graph

**Project Creation Flow**

```mermaid
graph TB
    Binary["Binary (LoadedBinary)"]
    Lifter["Lifter"]
    
    Binary --> MapRegions["Map Regions to Memory"]
    Lifter --> InitProject["Initialize Project"]
    MapRegions --> InitProject
    
    InitProject --> BuildICFG["build_icfg()"]
    
    BuildICFG --> ICFGBuilder["ICFGBuilder::build_with()"]
    
    ICFGBuilder --> Explore["explore() - Linear Sweep"]
    Explore --> BlockTable["Populate cbtable"]
    Explore --> InsnTable["Populate itable"]
    Explore --> FunctionTable["Populate ftable"]
    Explore --> ICFGGraph["Construct ICFG graph"]
    
    BlockTable --> FinalProject["Complete Project"]
    InsnTable --> FinalProject
    FunctionTable --> FinalProject
    ICFGGraph --> FinalProject
```

**Sources:** [bias-core/src/project/mod.rs:177-227](), [bias-core/src/project/mod.rs:564-570]()

### ICFG Representation

The `ICFG` is a wrapper around `StableDiGraph<CodeBlockId, FlowKind>` ([bias-core/src/cfg/icfg.rs:53-71]()):

```mermaid
graph LR
    ICFG["ICFG"]
    StableDiGraph["StableDiGraph&lt;CodeBlockId, FlowKind&gt;"]
    
    ICFG --> StableDiGraph
    
    StableDiGraph --> Nodes["Nodes: CodeBlockId"]
    StableDiGraph --> Edges["Edges: FlowKind"]
    
    Edges --> Call["Call"]
    Edges --> Branch["Branch"]
    Edges --> Fall["Fall"]
    Edges --> ICall["ICall"]
    Edges --> IBranch["IBranch"]
    Edges --> SwitchBranch["SwitchBranch"]
    Edges --> SwitchCall["SwitchCall"]
    Edges --> TailCallBranch["TailCallBranch"]
```

Each node in the ICFG represents a `CodeBlockId` that indexes into the `CodeBlockTable`. Each edge is labeled with a `FlowKind` indicating the control flow relationship:

- **Call**: Direct function call
- **Branch**: Conditional or unconditional branch
- **Fall**: Fall-through to next instruction
- **ICall/IBranch**: Indirect call/branch (resolved)
- **SwitchBranch/SwitchCall**: Switch table targets
- **TailCallBranch**: Tail call (no return)

**Sources:** [bias-core/src/cfg/icfg.rs:53-71]()

### Memory and Regions

The `Memory` struct ([bias-core/src/region/mod.rs:350-376]()) manages an `IntervalMap` of `Region` objects, where each `Region` represents a mapped segment:

```mermaid
graph TB
    Memory["Memory"]
    IntervalMap["IntervalMap&lt;Address, Region&gt;"]
    
    Memory --> IntervalMap
    
    IntervalMap --> Region1["Region: .text"]
    IntervalMap --> Region2["Region: .data"]
    IntervalMap --> Region3["Region: .rodata"]
    IntervalMap --> RegionN["Region: extern"]
    
    Region1 --> Attrs1["name: .text<br/>code: true<br/>read_only: false<br/>bytes: Vec&lt;u8&gt;"]
    Region2 --> Attrs2["name: .data<br/>code: false<br/>read_only: false<br/>bytes: Vec&lt;u8&gt;"]
    Region3 --> Attrs3["name: .rodata<br/>code: false<br/>read_only: true<br/>bytes: Vec&lt;u8&gt;"]
    RegionN --> AttrsN["name: extern<br/>external: true<br/>bytes: Vec&lt;u8&gt;"]
```

Each `Region` ([bias-core/src/region/mod.rs:21-31]()) contains:
- `name`: Region identifier
- `range`: Address range (`Range<Address>`)
- `endian`: Byte order (`Endian`)
- `code`: Whether region contains executable code
- `read_only`: Write protection
- `external`: Indicates external/imported region
- `bytes`: Raw byte contents

**Sources:** [bias-core/src/region/mod.rs:21-99](), [bias-core/src/region/mod.rs:350-376]()

---

## ICFG Construction Process

### ICFGBuilder Overview

The primary ICFG construction is performed by `ICFGBuilder` ([bias-core/src/cfg/icfg.rs:374-652]()), which implements a linear sweep algorithm with recursive descent. The builder maintains:

| Field | Type | Purpose |
|-------|------|---------|
| `context` | `ICFGBuilderContext` | References to all project tables |
| `config` | `Configuration` | Construction configuration |
| `blocks` | `AHashMap<Address, (NodeIndex, CodeBlockId)>` | Block address to graph node mapping |
| `functions` | `AHashMap<Address, FunctionInfo>` | Candidate function starts |
| `invalids` | `AHashSet<Address>` | Addresses that failed to disassemble |
| `specifications` | `FunctionSpecManager` | Function signature specifications |
| `semantic_nops` | `BTreeMap<Address, InsnInfoId>` | Semantic NOP instructions |

**Sources:** [bias-core/src/cfg/icfg.rs:374-382]()

### Configuration Options

The `Configuration` struct ([bias-core/src/cfg/icfg.rs:461-507]()) controls ICFG construction behavior:

```rust
pub struct Configuration<'a> {
    pub use_loader_hints: bool,              // Use loader-provided function hints
    pub use_function_start_patterns: bool,   // Use arch-specific prologue patterns
    pub use_function_specifications: Cow<'a, [FunctionSpecs]>,
    pub platform: Option<&'a str>,           // Platform name (e.g., "UEFI")
    pub resolve_indirects: bool,             // Resolve indirect jumps/calls
    pub resolve_switch_tables_greedily: bool,
    pub scan_from_known_entry: bool,         // Start from binary entry point
    pub scan_indirect_xrefs_for_code: bool,  // Scan data xrefs for code pointers
    pub scan_call_target_segments: bool,     // Process segments with call targets
    pub mark_xrefs_as_taken: bool,           // Mark xref targets as blocks
    pub mark_xrefs_table_limit: usize,       // Max table size for xref scanning
    pub propagate_invalidity: bool,          // Propagate invalid addresses
    pub avoid_invalid_or_nonsense_ranges: bool,
    pub ir_allocator_reset_period: usize,    // Reset IR arena periodically
}
```

Default configuration ([bias-core/src/cfg/icfg.rs:487-506]()):
- Enables loader hints and function patterns
- Resolves indirects and switch tables
- Scans indirect xrefs for code
- Marks xrefs as taken (up to 512 entries)
- Resets IR allocator every 100,000 instructions

**Sources:** [bias-core/src/cfg/icfg.rs:461-507]()

### Linear Sweep Algorithm

The `ICFGBuilder::explore()` method ([bias-core/src/cfg/icfg.rs:785-1000]()) implements the core linear sweep:

**Linear Sweep Process**

```mermaid
graph TB
    Start["Start: explore()"]
    
    Start --> InitWorkList["Initialize worklist with segment starts"]
    
    InitWorkList --> AddEntry["Add binary entry point"]
    AddEntry --> AddPatterns["Add function start patterns"]
    AddPatterns --> AddLoaderHints["Add loader-provided functions"]
    
    AddLoaderHints --> Sweep["Linear Sweep Loop"]
    
    Sweep --> PopAddr["Pop address from worklist"]
    PopAddr --> CheckVisited{"Already visited?"}
    CheckVisited -->|Yes| Sweep
    CheckVisited -->|No| Disassemble["Disassemble instruction"]
    
    Disassemble --> Success{"Success?"}
    Success -->|No| MarkInvalid["Mark invalid"]
    MarkInvalid --> NextAddr["Try next address"]
    NextAddr --> Sweep
    
    Success -->|Yes| InsertInsn["Insert into InsnTermTable"]
    InsertInsn --> ProcessTargets["Process jump/call targets"]
    ProcessTargets --> AddToWorklist["Add targets to worklist"]
    AddToWorklist --> CheckFall{"Has fall-through?"}
    
    CheckFall -->|Yes| AddFall["Add fall address to worklist"]
    CheckFall -->|No| Sweep
    AddFall --> Sweep
    
    Sweep --> Empty{"Worklist empty?"}
    Empty -->|No| Sweep
    Empty -->|Yes| MarkXRefs["Mark xref targets"]
    
    MarkXRefs --> BuildBlocks["Build code blocks"]
    BuildBlocks --> BuildFunctions["Recover functions"]
    BuildFunctions --> End["End"]
```

**Key Steps:**

1. **Initialization** ([bias-core/src/cfg/icfg.rs:785-870]()): 
   - Initialize worklist with code segment starts
   - Add binary entry point if configured
   - Add function starts from patterns (via `Arch::for_each_function_by_pattern`)
   - Add loader-provided function hints

2. **Linear Sweep** ([bias-core/src/cfg/icfg.rs:871-978]()): For each address in worklist:
   - Attempt to disassemble instruction via `InsnInfo::new()`
   - On success: insert into `InsnInfoTable`, extract targets, add to worklist
   - On failure: mark address as invalid, try next address
   - Continue until fall-through ends or existing instruction encountered

3. **XRef Processing** ([bias-core/src/cfg/icfg.rs:1007-1085]()): If `mark_xrefs_as_taken`:
   - Scan all instructions for data cross-references
   - Mark xref targets as potential code blocks
   - If `scan_indirect_xrefs_for_code`, follow pointer chains in data regions

4. **Block Construction** ([bias-core/src/cfg/icfg.rs:1087-1139]()): 
   - Create `BlockInfo` for each block start address
   - Update blocks with instruction ranges and successors

5. **Function Recovery** ([bias-core/src/cfg/icfg.rs:1141-1475]()): 
   - Expand functions from entry blocks
   - Resolve function boundaries
   - Handle overlapping functions via merging

**Sources:** [bias-core/src/cfg/icfg.rs:785-1475]()

### Instruction Update Logic

The `ICFGBuilder::update()` method ([bias-core/src/cfg/icfg.rs:653-783]()) processes each instruction:

```mermaid
graph TB
    Update["update(address, bytes)"]
    
    Update --> Lift["InsnInfo::new() - Lift instruction"]
    
    Lift --> Success{"Lift success?"}
    Success -->|No| Invalid["Mark address invalid"]
    Invalid --> ReturnError["Return IRError"]
    
    Success -->|Yes| ProcessTargets["Process target addresses"]
    ProcessTargets --> AddCalls["Add call targets to functions map"]
    AddCalls --> AddJumps["Add jump targets to blocks map"]
    AddJumps --> MarkXRefs["Process xrefs if enabled"]
    
    MarkXRefs --> InsertTable["Insert InsnInfo into itable"]
    InsertTable --> CheckNOP{"Is semantic NOP?"}
    
    CheckNOP -->|Yes| MarkNOP["Record in semantic_nops"]
    CheckNOP -->|No| CheckFall{"Has fall-through?"}
    
    MarkNOP --> CheckFall
    CheckFall -->|Yes| MarkFlowBlock["Mark fall address as block"]
    CheckFall -->|No| ReturnOutside["Return FallKind::Outside"]
    
    MarkFlowBlock --> ReturnInside["Return FallKind::Inside"]
```

**Sources:** [bias-core/src/cfg/icfg.rs:653-783]()

---

## Guided ICFG Construction

`GuidedICFGBuilder` ([bias-core/src/cfg/guided.rs:96-691]()) provides a staged construction approach for more control over the ICFG building process. It operates in three stages: S0, S1, and S2.

### Stage 0: Instruction Lifting

`Stage0` (or `S0`) ([bias-core/src/cfg/guided.rs:41-56]()) performs controlled instruction lifting:

| Field | Type | Purpose |
|-------|------|---------|
| `ctx` | `ContextDatabase` | Sleigh context database |
| `irb` | `IRBuilderArena` | IR builder arena for instruction lifting |
| `cache` | `StmtCache` | Statement cache for IR generation |
| `itable` | `InsnTermTable` | Instruction table (mutable reference) |
| `blocks` | `AHashMap<Address, (NodeIndex, CodeBlockId)>` | Block mapping |
| `worklist` | `VecDeque<(Range<Address>, &[u8])>` | Scheduled address ranges |
| `block_contexts` | `BTreeMap<Address, ContextUpdates>` | Per-block context updates |

**Stage 0 Operations:**

1. **Scheduling blocks** ([bias-core/src/cfg/guided.rs:298-314]()): 
   ```rust
   builder.schedule_block(start..end, bytes);
   builder.schedule_block_with_context(start..end, bytes, context_updates);
   ```

2. **Setting context** ([bias-core/src/cfg/guided.rs:317-339]()):
   ```rust
   builder.set_context(address, "TMode", 1);  // Set Thumb mode
   builder.set_context_range(range, "ISA", 0);
   ```

3. **Execution** ([bias-core/src/cfg/guided.rs:342-408]()): The `execute()` method performs lifting:
   - Pop address range from worklist
   - Apply context updates for the block
   - Disassemble instructions in range
   - Insert into `InsnInfoTable`
   - Mark flow boundaries

**Stage 0 to Stage 1 Transition**

```mermaid
graph LR
    S0["Stage 0 (S0)"]
    
    S0 --> Schedule["schedule_block()"]
    S0 --> SetContext["set_context()"]
    
    Schedule --> Execute["execute()"]
    SetContext --> Execute
    
    Execute --> Lift["Lift instructions"]
    Lift --> InsertTable["Insert into itable"]
    
    InsertTable --> Finalize["finalise()"]
    
    Finalize --> S1["Stage 1 (S1)"]
    
    S1 --> State["State:<br/>ctx: ContextDatabase<br/>blocks: HashMap<br/>itable: InsnTermTable<br/>functions: BTreeMap"]
```

**Sources:** [bias-core/src/cfg/guided.rs:266-424]()

### Stage 1: Block and Function Marking

`Stage1` (or `S1`) ([bias-core/src/cfg/guided.rs:57-72]()) marks blocks and functions:

| Field | Type | Purpose |
|-------|------|---------|
| `ctx` | `ContextDatabase` | Sleigh context database |
| `itable` | `InsnTermTable` | Instruction table (mutable reference) |
| `blocks` | `AHashMap<Address, (NodeIndex, CodeBlockId)>` | Block mapping |
| `functions` | `BTreeMap<Address, GuidedFunctionEntry>` | Function entry metadata |

**Stage 1 Operations:**

1. **Marking blocks** ([bias-core/src/cfg/guided.rs:456-461]()):
   ```rust
   builder.mark_block(address);  // Mark as branch target
   ```

2. **Marking functions** ([bias-core/src/cfg/guided.rs:464-475]()):
   ```rust
   builder.mark_function(address);
   builder.mark_function_with(address, GuidedFunctionEntry::new(props, ctx));
   ```

3. **Finalization** ([bias-core/src/cfg/guided.rs:478-529]()): Creates block table and ICFG nodes
   - Create `BlockInfo` for each marked block
   - Add nodes to ICFG graph
   - Link blocks to graph via `NodeIndex`

**Sources:** [bias-core/src/cfg/guided.rs:454-530]()

### Stage 2: Flow Edges and Finalization

`Stage2` (or `S2`) ([bias-core/src/cfg/guided.rs:74-90]()) adds control flow edges and finalizes the ICFG:

| Field | Type | Purpose |
|-------|------|---------|
| `ctx` | `ContextDatabase` | Sleigh context database |
| `itable` | `InsnTermTable` | Instruction table |
| `block_ranges` | `IntervalMap<Address, NodeIndex>` | Block address ranges to nodes |
| `functions` | `BTreeMap<Address, GuidedFunctionEntry>` | Function metadata |
| `block_assoc` | `BTreeMap<Address, Address>` | Block to function associations |

**Stage 2 Operations:**

1. **Force block associations** ([bias-core/src/cfg/guided.rs:534-542]()):
   ```rust
   builder.force_block_assoc(function_addr, block_addr);
   ```

2. **Mark flow edges** ([bias-core/src/cfg/guided.rs:545-599]()):
   ```rust
   builder.mark_flow(from_addr, to_addr, FlowKind::Call);
   builder.mark_flow(from_addr, to_addr, FlowKind::Branch);
   ```

3. **Finalization** ([bias-core/src/cfg/guided.rs:602-680]()): 
   - Expand functions from entry blocks
   - Build function block sets
   - Unlink unreachable blocks
   - Remove orphan blocks from ICFG

**Stage 2 Finalization Flow**

```mermaid
graph TB
    S2Finalize["Stage 2 finalise()"]
    
    S2Finalize --> CollectFunctions["Collect function entry addresses"]
    
    CollectFunctions --> ExpandLoop["For each function entry"]
    
    ExpandLoop --> ExpandBlocks["expand_function_block()"]
    ExpandBlocks --> AddBlocks["Add reachable blocks to function"]
    AddBlocks --> CheckOverlap{"Overlaps existing<br/>function?"}
    
    CheckOverlap -->|Yes| MergeFunctions["Merge with existing function"]
    CheckOverlap -->|No| InsertFunction["Insert new function"]
    
    MergeFunctions --> UnlinkUnreachable["unlink_forward_unreachable_blocks()"]
    InsertFunction --> UnlinkUnreachable
    
    UnlinkUnreachable --> NextFunction{"More functions?"}
    NextFunction -->|Yes| ExpandLoop
    NextFunction -->|No| RemoveOrphans["Remove orphan blocks from ICFG"]
    
    RemoveOrphans --> Complete["Construction complete"]
```

**Sources:** [bias-core/src/cfg/guided.rs:602-680]()

### Guided vs. Standard Construction

| Aspect | `ICFGBuilder` | `GuidedICFGBuilder` |
|--------|---------------|---------------------|
| Control | Automatic linear sweep | Manual staged construction |
| Use Case | Standard binaries | Complex/obfuscated/non-standard code |
| Stages | Single phase | Three stages (S0, S1, S2) |
| Context | Automatic | Explicit context management |
| Block Discovery | Automatic | Manual marking |
| Function Discovery | Pattern + heuristics | Explicit marking |

**Sources:** [bias-core/src/cfg/icfg.rs:573-652](), [bias-core/src/cfg/guided.rs:266-680]()

---

## Switch Table Resolution

`TableRecovery` ([bias-core/src/cfg/tables.rs:88-103]()) resolves indirect jumps and switch tables through symbolic execution:

### TableRecovery Algorithm

**Switch Table Resolution Process**

```mermaid
graph TB
    Start["TableRecovery::find_edges_simplified()"]
    
    Start --> InitEval["Initialize IREvaluator with observers"]
    
    InitEval --> CandidateLoop["For each candidate block"]
    
    CandidateLoop --> CheckCall{"Is indirect call?"}
    CheckCall -->|Yes| ResolveCall["find_simple_indirect_call_target()"]
    ResolveCall --> AddCallEdge["Add ICall edge"]
    AddCallEdge --> NextCandidate
    
    CheckCall -->|No| InferBounds["incoming_assumptions()"]
    
    InferBounds --> FoundBounds{"Bounds found?"}
    FoundBounds -->|No| NextCandidate["Next candidate"]
    
    FoundBounds -->|Yes| ValueLoop["For each value in bounds"]
    
    ValueLoop --> SetValue["Set switch variable to value"]
    SetValue --> Evaluate["eval_full() from start to jump"]
    Evaluate --> GetDest["SwitchBranchObserver.destination()"]
    
    GetDest --> ValidDest{"Valid destination?"}
    ValidDest -->|Yes| MarkTarget["Mark as branch target"]
    MarkTarget --> CreateBlock["Create block if new"]
    CreateBlock --> AddEdge["Add SwitchBranch edge"]
    AddEdge --> NextValue
    
    ValidDest -->|No| NextValue["Next value"]
    
    NextValue --> MoreValues{"More values?"}
    MoreValues -->|Yes| ValueLoop
    MoreValues -->|No| Restore["eval.restore()"]
    
    Restore --> NextCandidate
    NextCandidate --> MoreCandidates{"More candidates?"}
    MoreCandidates -->|Yes| CandidateLoop
    MoreCandidates -->|No| End["End"]
```

**Key Components:**

1. **Bounds Inference** ([bias-core/src/cfg/tables.rs:151-330]()):
   - `incoming_assumptions_via_pred()`: Analyze predecessor blocks for conditions
   - `incoming_assumptions_via_self()`: Analyze conditions within the block itself
   - Uses `BlockAssumptions` to extract range constraints from comparison operations

2. **Symbolic Execution** ([bias-core/src/cfg/tables.rs:447-546]()):
   - Initialize `IREvaluator` with observers:
     - `CallObserver`: Tracks call targets
     - `SwitchBranchObserver`: Captures computed jump destinations
     - `OverrideLoadCond`: Overrides memory loads with symbolic values
   - For each value in inferred range:
     - Set switch variable to the value
     - Evaluate block to compute jump target
     - Add edge to ICFG if valid destination

3. **Edge Creation** ([bias-core/src/cfg/tables.rs:481-542]()):
   - Mark instruction as part of switch table
   - Create `BlockInfo` for new destinations
   - Add edges with `FlowKind::SwitchBranch` or `FlowKind::SwitchCall`

**Sources:** [bias-core/src/cfg/tables.rs:88-548]()

### Bounds Inference Examples

The algorithm recognizes common switch patterns:

```
// Pattern 1: Predecessor block with range check
cmp eax, 5
ja <default>      // Unsigned comparison: eax > 5 jumps to default
                  // Therefore: 0 <= eax <= 5 (6 cases)
jmp [table + eax*4]

// Pattern 2: Same-block condition (ARM)
CMP R4, #5        // Compare R4 with 5
ADDLS PC, PC, R4,LSL#2  // If R4 <= 5 (unsigned), compute jump
                        // Range: 0 <= R4 <= 5 (6 cases)
```

The `BlockAssumptions` analysis ([bias-core/src/cfg/tables.rs:152-244]()) translates these conditions into `BitVecInterval` ranges using pattern matching on comparison operations.

**Sources:** [bias-core/src/cfg/tables.rs:151-330]()

---

## Block and Function Recovery

### Block Construction

After instruction lifting, blocks are constructed via `BlockInfo::update_with()`:

1. **Find block bounds** ([bias-core/src/cfg/icfg.rs:1087-1139]()): 
   - Start address is the first instruction marked as block start
   - End address is the last instruction before:
     - Another block start
     - A flow instruction (jump/call/return)
     - End of region

2. **Link to ICFG** ([bias-core/src/cfg/icfg.rs:1117-1130]()): 
   - Create `NodeIndex` in ICFG graph
   - Map `CodeBlockId` to `NodeIndex`

3. **Add edges** ([bias-core/src/cfg/icfg.rs:1141-1196]()): 
   - Process instruction targets
   - Determine edge type (`Call`, `Branch`, `Fall`, etc.)
   - Handle indirect targets separately

### Function Expansion

Function recovery uses `expand_function()` ([bias-core/src/cfg/icfg.rs:390-409]()) and architecture-specific expansion logic:

**Function Expansion Algorithm**

```mermaid
graph TB
    Start["expand_function(entry_block)"]
    
    Start --> InitWorklist["worklist = [entry_block]"]
    
    InitWorklist --> Loop["While worklist not empty"]
    
    Loop --> PopBlock["Pop block from worklist"]
    PopBlock --> InFunction{"Already in<br/>function?"}
    
    InFunction -->|Yes| Loop
    InFunction -->|No| AddBlock["Add block to function"]
    
    AddBlock --> ProcessSucc["For each successor (non-call)"]
    ProcessSucc --> CheckBoundary{"Crosses function<br/>boundary?"}
    
    CheckBoundary -->|Yes| MarkOverlap["Mark overlap with other function"]
    CheckBoundary -->|No| AddSucc["Add successor to worklist"]
    
    MarkOverlap --> NextSucc["Next successor"]
    AddSucc --> NextSucc
    
    NextSucc --> MoreSucc{"More successors?"}
    MoreSucc -->|Yes| ProcessSucc
    MoreSucc -->|No| Loop
    
    Loop --> Empty{"Worklist empty?"}
    Empty -->|No| Loop
    Empty -->|Yes| CheckOverlap{"Function overlap<br/>detected?"}
    
    CheckOverlap -->|Yes| ReturnOverlap["Return overlapping function ID"]
    CheckOverlap -->|No| ReturnSuccess["Return success"]
```

**Overlap Handling:**

When functions overlap, the system merges them via `FunctionTable::merge_with()`:
- The older function absorbs blocks from the newer function
- Entry point is selected based on priority (called blocks preferred)
- Unreachable blocks are unlinked

**Sources:** [bias-core/src/cfg/icfg.rs:390-458](), [bias-core/src/cfg/guided.rs:128-223]()

### Function Properties

Architecture-specific function properties are computed via `Arch::compute_function_properties()`:
- Return type and calling convention
- Parameter count and types
- Stack frame information
- Non-returning status

**Sources:** [bias-core/src/cfg/icfg.rs:1141-1475]()

---

## Context Objects

The ICFG construction uses several context objects to access project state:

### ICFGBuilderContext

`ICFGBuilderContext` ([bias-core/src/cfg/icfg.rs:535-571]()) provides mutable access during ICFG construction:

```rust
pub struct ICFGBuilderContext<'a> {
    pub lifter: &'a Lifter,
    pub icfg: &'a mut ICFG,
    pub datadb: &'a mut DataTypeDB,
    pub itable: InsnInfoTable,
    pub cbtable: &'a mut CodeBlockTable,
    pub ftable: &'a mut FunctionTable,
    pub fstable: &'a mut FunctionSummaryTable,
    pub symtab: &'a mut SymbolTable,
    pub memory: &'a Memory,
    pub typedb: &'a TypeDB,
    pub analyses: &'a AnalysisManager,
    pub injections: &'a InjectionManager,
}
```

### ICFGProjectContext

`ICFGProjectContext` ([bias-core/src/cfg/context.rs:27-63]()) provides restricted mutable access during specific operations like table recovery:

```rust
pub struct ICFGProjectContext<'a, 'b, 'c> {
    pub lifter: &'a Lifter,
    pub icfg: &'c mut ICFG,         // Mutable ICFG
    pub datadb: &'a DataTypeDB,
    pub itable: &'b InsnInfoTable,  // Immutable instruction table
    pub cbtable: &'a CodeBlockTable,
    pub ftable: &'a FunctionTable,
    // ... other fields
}
```

### ICFGExtendedContext

`ICFGExtendedContext` ([bias-core/src/cfg/context.rs:65-159]()) provides additional context for advanced operations:

```rust
pub struct ICFGExtendedContext<'a, 'b, 'c, 'd, 'e> {
    // ... standard fields
    pub specifications: &'a FunctionSpecManager<'a>,
    pub block_table: &'d mut MPointTable<Address, BlockInfo<'b>>,
    pub block_map: &'e mut AHashMap<Address, (NodeIndex, CodeBlockId)>,
    pub non_returning_functions: &'c mut BTreeSet<Address>,
    pub tail_functions: &'c mut BTreeSet<Address>,
}
```

This context includes:
- `mark_non_returning_flows()`: Converts call edges to tail-call edges
- `get_caller_for()`: Finds unique caller for an address (e.g., GOT entries)

**Sources:** [bias-core/src/cfg/icfg.rs:535-571](), [bias-core/src/cfg/context.rs:27-159]()

---

# Page: Dataflow Analyses

# Dataflow Analyses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-core/src/analyses/dataflow/liveness.rs](bias-core/src/analyses/dataflow/liveness.rs)
- [bias-core/src/analyses/dataflow/reaching_constants.rs](bias-core/src/analyses/dataflow/reaching_constants.rs)
- [bias-core/src/analyses/dataflow/reaching_definitions.rs](bias-core/src/analyses/dataflow/reaching_definitions.rs)
- [bias-core/src/analyses/stack/aliases.rs](bias-core/src/analyses/stack/aliases.rs)
- [bias-core/src/analyses/stack/reaching_constants.rs](bias-core/src/analyses/stack/reaching_constants.rs)
- [bias-core/src/analyses/stack/reaching_definitions.rs](bias-core/src/analyses/stack/reaching_definitions.rs)
- [bias-core/src/analyses/stack/reaching_provenance.rs](bias-core/src/analyses/stack/reaching_provenance.rs)
- [bias-core/src/analyses/stack/reaching_uninit.rs](bias-core/src/analyses/stack/reaching_uninit.rs)

</details>



## Purpose and Scope

This document describes the dataflow analysis framework implemented in `bias-core`, which provides both stack-oriented and general interprocedural dataflow analyses operating on the ICFG (Interprocedural Control Flow Graph). These analyses track variable definitions, constant propagation, liveness information, and stack variable behavior across function boundaries.

For information about ICFG construction and project management, see [Project and ICFG Construction](#5.1). For information about analysis results and their packaging, see [Result Artefacts and Annotations](#5.3).

## Analysis Framework Overview

The dataflow analysis framework implements fixed-point iterative algorithms over the ICFG, using abstract interpretation to track variable states through program execution. All analyses share a common structure:

1. **Abstract Domain**: Each analysis defines a lattice of abstract values (e.g., constants, definitions, liveness)
2. **Transfer Functions**: Per-instruction transfer functions update abstract state
3. **Join Operations**: Merge abstract states at control flow join points
4. **Worklist Algorithm**: Iteratively process blocks until reaching a fixed point

**Sources:** [bias-core/src/analyses/dataflow/reaching_definitions.rs:1-329](), [bias-core/src/analyses/stack/aliases.rs:990-1062]()

## Stack-Oriented Analyses

Stack-oriented analyses track variables and values relative to the stack pointer, supporting both register variables and stack memory locations through the `StackVarDef` abstraction.

### Analysis Type Hierarchy

```mermaid
graph TB
    subgraph "Abstract Value Types"
        StackRefValue["StackRefValue<br/>Top | Val(BitVec) | Var(BitVec) | Bot"]
        ConstValue["ConstValue<br/>Top | Val(BitVec) | Bot"]
        UninitValue["UninitValue<br/>Top | Val{loc, def} | Bot"]
    end
    
    subgraph "Stack Variable Definitions"
        StackVarDef["StackVarDef<br/>Var(Var) | Stack(StackAccess)"]
        StackAccess["StackAccess<br/>{offset: i64, size: usize}"]
    end
    
    subgraph "Analysis Visitors"
        StackRefVisitor["StackRefVisitor<br/>rmapping: Map<Var, StackRefValue>"]
        StackAccessVisitor["StackAccessVisitor<br/>Collects stack loads/stores"]
        ReachingStackDefsVisitor["ReachingStackDefsVisitor<br/>rsmapping: Map<StackVarDef, Location>"]
        ReachingStackConstsVisitor["ReachingStackConstsVisitor<br/>rsmapping: Map<StackVarDef, ConstValue>"]
        ReachingUninitValuesVisitor["ReachingUninitValuesVisitor<br/>rsmapping: Map<StackVarDef, UninitValue>"]
        ReachingStackProvVisitor["ReachingStackProvVisitor<br/>mapping: Map<StackVarDef, Location>"]
    end
    
    StackVarDef --> StackAccess
    StackRefVisitor --> StackRefValue
    StackAccessVisitor --> StackAccess
    ReachingStackDefsVisitor --> StackVarDef
    ReachingStackConstsVisitor --> StackVarDef
    ReachingStackConstsVisitor --> ConstValue
    ReachingUninitValuesVisitor --> StackVarDef
    ReachingUninitValuesVisitor --> UninitValue
    ReachingStackProvVisitor --> StackVarDef
```

**Sources:** [bias-core/src/analyses/stack/aliases.rs:13-48](), [bias-core/src/analyses/stack/reaching_constants.rs:16-170](), [bias-core/src/analyses/stack/reaching_uninit.rs:14-90]()

### Stack References Analysis (StackRefs)

The `StackRefs` analysis computes abstract stack pointer offsets through the function, tracking how the stack pointer is modified by arithmetic operations. It identifies stack variable references using the `StackRefValue` lattice:

| Value | Meaning |
|-------|---------|
| `Top` | Unknown or conflicting value |
| `Val(BitVec)` | Concrete constant value |
| `Var(BitVec)` | Stack pointer + offset |
| `Bot` | Uninitialized/no information |

The analysis performs abstract interpretation of IR operations:

```mermaid
graph LR
    Input["Block Entry<br/>incoming: Map<Var, StackRefValue>"]
    Visitor["StackRefVisitor<br/>eval_insn, eval_stmt"]
    BinOp["Binary Operations<br/>ADD/SUB on stack pointer"]
    UnOp["Unary Operations<br/>NEG/NOT"]
    Output["Block Exit<br/>outgoing: Map<Var, StackRefValue>"]
    
    Input --> Visitor
    Visitor --> BinOp
    Visitor --> UnOp
    BinOp --> Output
    UnOp --> Output
```

The visitor evaluates expressions recursively [bias-core/src/analyses/stack/aliases.rs:688-793]():

- **Variables**: Lookup in register or temporary mappings
- **Constants**: Return `Val(BitVec)` 
- **Binary Operations**: Apply operations abstractly (e.g., `Var(sp+4) ADD Val(8)` → `Var(sp+12)`)
- **Loads**: Return `Top` if not from tracked location

**Sources:** [bias-core/src/analyses/stack/aliases.rs:954-1062](), [bias-core/src/analyses/stack/aliases.rs:664-882]()

### Stack Accesses Analysis

The `StackAccesses` analysis identifies all memory operations that access stack locations. It produces:

- `stack_loads`: Map from `Location` to set of `StackAccess` (offset, size)
- `stack_stores`: Map from `Location` to set of `StackAccess`
- `stack_call_state`: Stack pointer state at call sites
- `stack_call_fixups`: Function fixup overrides at call sites

This analysis is a prerequisite for other stack analyses, providing precise knowledge of which stack slots are accessed.

**Sources:** [bias-core/src/analyses/stack/aliases.rs:216-292](), [bias-core/src/analyses/stack/aliases.rs:294-614]()

### Reaching Stack Definitions

The `ReachingStackDefs` analysis tracks the most recent definition location for each stack variable, implementing a standard reaching definitions dataflow analysis with `StackVarDef` as the variable domain.

**Analysis Structure:**

```mermaid
graph TB
    subgraph "Per-Block State"
        Incoming["incoming: Map<StackVarDef, Option<Location>>"]
        Outgoing["outgoing: Map<StackVarDef, Option<Location>>"]
        CallState["call_state: Map<StackVarDef, Option<Location>><br/>Saved state at call sites"]
    end
    
    subgraph "Transfer Function"
        Assign["Stmt::Assign<br/>lvar → Some(location)"]
        Store["Stmt::Store<br/>stack slots → Some(location)"]
        Call["Stmt::Call<br/>Clobber killed registers"]
    end
    
    Incoming --> Assign
    Incoming --> Store
    Incoming --> Call
    Assign --> Outgoing
    Store --> Outgoing
    Call --> Outgoing
    Call --> CallState
```

Key features:
- Tracks both register and stack memory definitions
- Preserves call-site state for argument provenance tracking
- Supports function fixup overrides for known library functions
- Uses `None` to represent undefined or conflicting definitions

**Sources:** [bias-core/src/analyses/stack/reaching_definitions.rs:13-143](), [bias-core/src/analyses/stack/reaching_definitions.rs:376-485]()

### Reaching Stack Constants

The `ReachingStackConsts` analysis performs constant propagation through the function, computing which stack variables hold known constant values at each program point.

**Abstract Value Lattice:**

```mermaid
graph TB
    Top["Top (Unknown/Conflict)"]
    Val["Val(BitVec)"]
    Bot["Bot (Uninitialized)"]
    
    Bot --> Val
    Val --> Top
```

The analysis evaluates expressions to produce constant values [bias-core/src/analyses/stack/reaching_constants.rs:246-344]():

- **Arithmetic Operations**: Constant folding when both operands are constants
- **Loads from Stack**: Lookup constant value if stored previously
- **Loads from Unknown**: Return `Top`

**Transfer Functions:**

| Statement | Effect |
|-----------|--------|
| `x = c` (constant) | `x → Val(c)` |
| `x = y op z` (both constant) | `x → Val(y op z)` |
| `x = y op z` (not both constant) | `x → Top` |
| `store(stack+off, c)` | `stack[off] → Val(c)` |
| `call(...)` | Clobber killed registers to `Bot` |

The analysis also provides `incoming_stack()` and `outgoing_stack()` methods that convert the abstract state into concrete byte sequences for stack visualization [bias-core/src/analyses/stack/reaching_constants.rs:489-536]().

**Sources:** [bias-core/src/analyses/stack/reaching_constants.rs:172-447](), [bias-core/src/analyses/stack/reaching_constants.rs:570-677]()

### Reaching Uninitialized Values

The `ReachingUninitValues` analysis identifies uses of uninitialized variables, tracking the provenance of potentially uninitialized data through the function.

**UninitValue Lattice:**

| Value | Meaning |
|-------|---------|
| `Val{loc, def}` | Value originated from location `loc`, representing variable `def` |
| `Top` | Definitely initialized or conflicting sources |
| `Bot` | Unknown/no information |

The analysis tracks uninitialized data flow:

1. **Variable uses without prior definition**: Tagged with their first use location
2. **Propagation through operations**: Carries provenance through computations
3. **Joins at merge points**: Conflicting sources → `Top`, same source → keep tracking

**Widening Operator:**

To ensure termination in loops, the analysis implements widening [bias-core/src/analyses/stack/reaching_uninit.rs:305-346]():
- Different definitions for same variable → `Top`
- Same definition, different locations → Keep maximum location
- Prevents infinite iteration in cyclic control flow

The analysis provides methods to identify:
- `definitely_killed()`: Variables that are definitely overwritten before use
- `preserved_or_restored()`: Variables that retain their values or are restored

**Sources:** [bias-core/src/analyses/stack/reaching_uninit.rs:92-268](), [bias-core/src/analyses/stack/reaching_uninit.rs:464-614]()

### Reaching Stack Provenance

The `ReachingStackProv` analysis tracks assignment provenance, identifying which assignments feed into which uses through a chain of copy operations and stack spills/restores.

**Data Structures:**

```mermaid
graph LR
    subgraph "Provenance Tracking"
        VarMapping["mapping: Map<StackVarDef, Option<Location>><br/>Where variable was last assigned"]
        ProvMapping["prov_mapping: Map<AssignmentProv, Option<AssignmentProv>><br/>Tracks copy chains"]
        AssignmentProv["AssignmentProv<br/>{location: Location, variable: StackVarDef}"]
    end
    
    VarMapping --> AssignmentProv
    ProvMapping --> AssignmentProv
```

The analysis distinguishes between:
1. **Direct assignments** (`x = constant`): Creates new provenance root
2. **Copy assignments** (`x = y`): Propagates provenance from `y` to `x`
3. **Spill/restore** (`store stack, x` / `y = load stack`): Tracks through memory

Example provenance chain:
```
Location 1: x = 42           // AssignmentProv(L1, x) → Some(Self)
Location 2: y = x            // AssignmentProv(L2, y) → Some(AssignmentProv(L1, x))
Location 3: store [sp+0], y  // AssignmentProv(L3, stack[0]) → Some(AssignmentProv(L1, x))
Location 4: z = load [sp+0]  // AssignmentProv(L4, z) → Some(AssignmentProv(L1, x))
```

This enables precise tracking of value flow through register-register moves, register-stack spills, and stack-register restores.

**Sources:** [bias-core/src/analyses/stack/reaching_provenance.rs:12-85](), [bias-core/src/analyses/stack/reaching_provenance.rs:334-463]()

## General Dataflow Analyses

General dataflow analyses operate on the variable-level IR without stack-specific tracking, using the `Analysis` trait for integration into the analysis pipeline.

### Analysis Pipeline Integration

```mermaid
graph TB
    subgraph "Analysis Trait"
        AnalysisInfo["AnalysisInfo<br/>NAME, UUID, DEPENDENCIES"]
        Analysis["Analysis<br/>analyse(&mut Project)"]
    end
    
    subgraph "Implemented Analyses"
        ReachingDefs["ReachingDefs<br/>UUID: DATAFLOW_REACHING_DEFS"]
        Liveness["Liveness<br/>UUID: DATAFLOW_LIVENESS"]
        ReachingConsts["ReachingConsts<br/>UUID: DATAFLOW_REACHING_CONSTS"]
    end
    
    subgraph "Configuration"
        Config["Config<br/>starts: Set<Address><br/>assume_no_aliases: bool"]
    end
    
    AnalysisInfo --> Analysis
    Analysis --> ReachingDefs
    Analysis --> Liveness
    Analysis --> ReachingConsts
    Config --> ReachingDefs
    Config --> Liveness
    Config --> ReachingConsts
```

**Sources:** [bias-core/src/analyses/dataflow/reaching_definitions.rs:167-204](), [bias-core/src/analyses/dataflow/liveness.rs:191-227]()

### Reaching Definitions Analysis

The general `ReachingDefs` analysis computes reaching definitions using a bit-vector representation for efficiency.

**Data Structures:**

| Structure | Purpose |
|-----------|---------|
| `IndexMap<Location, Var>` | Maps definition sites to defined variables |
| `Map<Var, FixedBitSet>` | Kill sets: which definitions each variable kills |
| `FixedBitSet` | Incoming/outgoing reaching definition sets (bit per definition) |

**Algorithm:**

1. **Build Gen/Kill Sets** [bias-core/src/analyses/dataflow/reaching_definitions.rs:98-142]():
   - Visit all statements to collect definitions
   - Build kill sets: for each variable, all its definition sites

2. **Initialize Block States**:
   - `incoming = ∅`, `outgoing = Gen[block]`

3. **Fixed-Point Iteration**:
   - For each block: `incoming = ∪ outgoing[pred]`
   - `outgoing = (incoming - Kill[def]) ∪ Gen[def]` for each definition in block
   - Iterate until no changes

**Alias Analysis:**

When `assume_no_aliases` is enabled, the analysis builds alias mappings for:
- **Register aliases**: Sub-registers mapped to parent registers
- **Stack aliases**: Overlapping stack locations
- **Global aliases**: Overlapping global memory regions

This improves precision by treating aliased accesses as the same variable.

**Sources:** [bias-core/src/analyses/dataflow/reaching_definitions.rs:206-328](), [bias-core/src/analyses/dataflow/reaching_definitions.rs:78-96]()

### Liveness Analysis

The `Liveness` analysis computes live variable information using backward dataflow analysis.

**Transfer Functions:**

```
Gen[block]  = variables used before being defined
Kill[block] = variables defined
```

**Dataflow Equations:**

```
IN[block]  = (OUT[block] - Kill[block]) ∪ Gen[block]
OUT[block] = ∪ IN[succ]
```

**Algorithm Structure:**

```mermaid
graph TB
    subgraph "Initialization"
        CollectVars["Collect all variables<br/>IndexSet<Var>"]
        InitBlocks["For each block:<br/>incoming = Gen[block]<br/>outgoing = ∅"]
    end
    
    subgraph "Fixed-Point Iteration"
        ComputeOut["outgoing = ∪ incoming[succ]"]
        ComputeIn["incoming = (outgoing - Kill) ∪ Gen"]
        Check["Changed?"]
    end
    
    CollectVars --> InitBlocks
    InitBlocks --> ComputeOut
    ComputeOut --> ComputeIn
    ComputeIn --> Check
    Check -->|Yes| ComputeOut
    Check -->|No| Done["Converged"]
```

The visitor [bias-core/src/analyses/dataflow/liveness.rs:131-166]() processes blocks in **reverse**, computing:
- `visit_def`: Insert into kill set
- `visit_use`: Insert into gen set (if not killed)

**Sources:** [bias-core/src/analyses/dataflow/liveness.rs:229-349](), [bias-core/src/analyses/dataflow/liveness.rs:98-129]()

### Reaching Constants Analysis

The general `ReachingConsts` analysis tracks constant values through registers with support for function call fixups.

**Key Features:**

1. **Injection Support**: Respects global and per-function constant injections [bias-core/src/analyses/dataflow/reaching_constants.rs:192-221]()
2. **Function Fixups**: Processes known function side-effects via injection stubs [bias-core/src/analyses/dataflow/reaching_constants.rs:21-41]()
3. **Scalability Limit**: Skips functions with > 0x10000 blocks [bias-core/src/analyses/dataflow/reaching_constants.rs:252-259]()

**Transfer Function:**

The `GenKillBuilder` visitor [bias-core/src/analyses/dataflow/reaching_constants.rs:14-55]() updates constant state:
- **Constant assignment**: `var → Some(constant)`
- **Non-constant assignment**: `var → None` (top)
- **Call with fixup**: Apply fixup transfer function
- **Call without fixup**: Assume clobbers all

**Join Operation:**

At control flow merge points:
```rust
match (incoming[var], pred_outgoing[var]) {
    (Some(c1), Some(c2)) if c1 == c2 => Some(c1),  // Same constant
    (Some(_), Some(_)) => None,                     // Different constants → top
    (None, _) | (_, None) => None,                  // Already top
}
```

**Sources:** [bias-core/src/analyses/dataflow/reaching_constants.rs:189-320](), [bias-core/src/analyses/dataflow/reaching_constants.rs:57-102]()

## Abstract Value Lattices

All analyses use lattice-based abstract interpretation with join operations ensuring monotone convergence.

### Lattice Properties

```mermaid
graph TB
    subgraph "StackRefValue Lattice"
        SRTop["Top (unknown/conflict)"]
        SRVal["Val(c) - concrete value"]
        SRVar["Var(off) - stack reference"]
        SRBot["Bot (uninitialized)"]
        
        SRBot --> SRVal
        SRBot --> SRVar
        SRVal --> SRTop
        SRVar --> SRTop
    end
    
    subgraph "ConstValue Lattice"
        CTop["Top (unknown/conflict)"]
        CVal["Val(c) - constant"]
        CBot["Bot (uninitialized)"]
        
        CBot --> CVal
        CVal --> CTop
    end
    
    subgraph "UninitValue Lattice"
        UTop["Top (initialized/conflict)"]
        UVal["Val{loc, def} - provenance"]
        UBot["Bot (unknown)"]
        
        UBot --> UVal
        UVal --> UTop
    end
```

### Join Operations

Each lattice implements a `join` operation satisfying:
1. **Commutativity**: `a ⊔ b = b ⊔ a`
2. **Associativity**: `(a ⊔ b) ⊔ c = a ⊔ (b ⊔ c)`
3. **Idempotence**: `a ⊔ a = a`

Example `StackRefValue::join` [bias-core/src/analyses/stack/aliases.rs:88-111]():
```rust
match (&self, other) {
    (Top, _) | (_, Top) => Top,           // Top is absorbing
    (Bot, v) => v,                        // Bot is identity
    (Val(v1), Val(v2)) if v1 == v2 => v1, // Same value
    (Val(_), Val(_)) => Top,              // Different values
    (Var(v1), Var(v2)) if v1 == v2 => v1, // Same reference
    (Var(_), Var(_)) => Top,              // Different references
    _ => Top,                             // Different kinds
}
```

**Sources:** [bias-core/src/analyses/stack/aliases.rs:88-111](), [bias-core/src/analyses/stack/reaching_constants.rs:79-94](), [bias-core/src/analyses/stack/reaching_uninit.rs:65-90]()

## Analysis Execution Model

All dataflow analyses follow a common execution pattern based on the worklist algorithm with reverse postorder traversal.

### Worklist Algorithm

```mermaid
graph TB
    Start["Initialize<br/>All blocks in worklist"]
    Pop["Pop block from worklist"]
    Compute["Compute incoming state<br/>Join all predecessor outputs"]
    Transfer["Apply transfer function<br/>Process all instructions"]
    Compare["Compare with<br/>current state"]
    Update["Update block state"]
    AddSucc["Add successors to worklist"]
    Done["Fixed point reached"]
    
    Start --> Pop
    Pop --> Compute
    Compute --> Transfer
    Transfer --> Compare
    Compare -->|Changed| Update
    Compare -->|Unchanged| Pop
    Update --> AddSucc
    AddSucc --> Pop
    Pop -->|Empty| Done
```

**Reverse Postorder Optimization:**

Analyses use `f.rev_post_ordered_visitor()` to process blocks in reverse postorder, which:
- Reduces number of iterations for forward analyses (reaching definitions, constants)
- Provides good ordering for backward analyses (liveness) when iterated in reverse
- Typically converges in 2-3 iterations for reducible control flow

**Sources:** [bias-core/src/analyses/stack/reaching_constants.rs:618-673](), [bias-core/src/analyses/dataflow/reaching_definitions.rs:270-314]()

### Fixed-Point Convergence

Convergence is guaranteed by:

1. **Finite Lattice Height**: All lattices have finite height
2. **Monotone Transfer Functions**: Transfer functions never decrease in lattice order
3. **Monotone Join**: Join operation computes least upper bound

For analyses with potentially unbounded lattices (e.g., `UninitValue` with locations), **widening** operators ensure termination [bias-core/src/analyses/stack/reaching_uninit.rs:305-346]():

```rust
fn widen(current: &mut Map<K, V>, new: &Map<K, V>) -> bool {
    // Force to Top if oscillating between values
    if value_differs_from_previous(current, new) {
        current[k] = Top;
        return true;
    }
    false
}
```

**Sources:** [bias-core/src/analyses/stack/reaching_uninit.rs:598-602](), [bias-core/src/analyses/dataflow/liveness.rs:293-335]()

### Function Call Handling

Analyses handle function calls with special logic:

**1. Fixup Functions:**
Known library functions have fixup stubs injected [bias-core/src/analyses/stack/reaching_constants.rs:375-392]():
```rust
if let Some(fixup) = get_function_stub(target).fixup() {
    for stmt in fixup.operations() {
        eval_stmt(stmt);  // Apply known side effects
    }
    return;
}
```

**2. Default Conservative Handling:**
For unknown calls:
- **Clobber killed registers**: Mark all caller-saved registers as undefined/top
- **Preserve callee-saved**: Assume callee-saved registers unchanged
- **Stack adjustment**: Apply calling convention stack pointer adjustment

**3. Call State Preservation:**
Stack analyses preserve call-site state for argument provenance tracking [bias-core/src/analyses/stack/reaching_definitions.rs:91-96]():
```rust
self.call_rsmapping = Some(self.rsmapping.clone());
self.call_sp_shift = self.stack_accesses.call_state_at(&location);
```

**Sources:** [bias-core/src/analyses/stack/reaching_constants.rs:375-415](), [bias-core/src/analyses/stack/reaching_definitions.rs:90-124](), [bias-core/src/analyses/stack/aliases.rs:563-595]()

## Integration with Project Analysis

### Analysis Dependencies

Dataflow analyses declare dependencies through `AnalysisSchedule`:

```mermaid
graph LR
    ReachingConsts["ReachingConsts"]
    NonReturning["PROPAGATED_NON_RETURNING"]
    XRef["XREF_ANALYSIS"]
    FoldedXRef["FOLDED_XREF_ANALYSIS"]
    
    NonReturning -->|PreferAfter| ReachingConsts
    ReachingConsts -->|Before| XRef
    ReachingConsts -->|Before| FoldedXRef
```

This ensures:
- Non-returning function propagation runs before constant analysis (improves precision)
- Constant analysis runs before cross-reference analysis (enables constant folding)

**Sources:** [bias-core/src/analyses/dataflow/reaching_constants.rs:144-153]()

### Usage Patterns

**Pattern 1: Standalone Analysis**
```rust
let function_refs = StackRefs::analyse_function(project, function);
let (stack_refs, stack_accesses) = StackRefs::analyse_function_full(project, function);
```

**Pattern 2: Chained Analysis**
```rust
// First compute stack references
let stack_refs = StackRefs::analyse_function(project, f);
let (_, stack_accesses) = StackRefs::analyse_function_full(project, f);

// Then compute reaching constants using stack accesses
let reaching_consts = ReachingStackConsts::analyse_function_with(
    project, f, &stack_refs, Some(&stack_accesses)
);
```

**Pattern 3: Pipeline Analysis**
```rust
impl Analysis for ReachingConsts {
    fn analyse(&mut self, project: &mut Project) {
        for f in project.ftable.values() {
            let result = ReachingConstsVisitor::analyse_function(project, aliases, f);
            self.mapping.insert(f.id(), result);
        }
    }
}
```

**Sources:** [bias-core/src/analyses/stack/aliases.rs:969-988](), [bias-core/src/analyses/stack/reaching_constants.rs:570-616](), [bias-core/src/analyses/dataflow/reaching_constants.rs:155-187]()

---

# Page: Result Artefacts and Annotations

# Result Artefacts and Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias/src/types/artefact/code.rs](bias/src/types/artefact/code.rs)
- [bias/src/types/artefact/data.rs](bias/src/types/artefact/data.rs)
- [bias/src/types/artefact/disassembly.rs](bias/src/types/artefact/disassembly.rs)
- [bias/src/types/artefact/ir.rs](bias/src/types/artefact/ir.rs)
- [bias/src/types/artefact/structured.rs](bias/src/types/artefact/structured.rs)
- [bias/src/types/common.rs](bias/src/types/common.rs)
- [bias/src/types/property/annotation/mod.rs](bias/src/types/property/annotation/mod.rs)

</details>



## Purpose and Scope

This document describes the artefact type system in the `bias` analysis framework, which provides structured representations of analysis results. Artefacts represent different views of analyzed binary code—from machine-level disassembly to high-level decompiled code. The annotation framework allows metadata attachment to specific locations within artefacts, while the fingerprinting system enables content-based identification and deduplication of results.

For information about how artefacts are generated during analysis pipeline execution, see [Analysis Pipeline and MCP Server](#6.2). For details about the Project and ICFG construction that feeds into artefact generation, see [Project and ICFG Construction](#5.1).

## Artefact Type System

The artefact type system provides five distinct representations of binary analysis results, each serving different analysis and reporting needs. All artefacts support metadata attachment through an `AttributeMap` and content-based fingerprinting.

```mermaid
graph TB
    subgraph ArtefactTypes["Artefact Type Hierarchy"]
        DisassemblyListing["DisassemblyListing<br/>Machine Instructions"]
        IRListing["IRListing<br/>P-code Operations"]
        CodeListing["CodeListing<br/>Decompiled Code"]
        RawData["RawData<br/>Binary Content"]
        StructuredData["StructuredData<br/>JSON Data"]
    end
    
    subgraph Components["Common Components"]
        AttributeMap["AttributeMap<br/>BTreeMap&lt;Cow&lt;str&gt;, Value&gt;"]
        Fingerprint["Fingerprint<br/>[u8; 64] SHA-512"]
        Description["description: Option&lt;Cow&lt;str&gt;&gt;"]
        Source["source: Option&lt;String&gt;"]
        VariantOf["variant_of: Option&lt;usize&gt;"]
    end
    
    subgraph RangeTypes["Range Types"]
        AddressRange["AddressRange<br/>start/end: Address"]
        LocationRange["LocationRange<br/>start/end: Location"]
        CodeRange["CodeRange<br/>start/end: u64"]
        OffsetRange["OffsetRange<br/>start/end: u64"]
    end
    
    DisassemblyListing --> AttributeMap
    DisassemblyListing --> Description
    DisassemblyListing --> Source
    DisassemblyListing --> VariantOf
    DisassemblyListing --> AddressRange
    
    IRListing --> AttributeMap
    IRListing --> Description
    IRListing --> Source
    IRListing --> VariantOf
    IRListing --> LocationRange
    
    CodeListing --> AttributeMap
    CodeListing --> Description
    CodeListing --> Source
    CodeListing --> VariantOf
    CodeListing --> CodeRange
    
    RawData --> AttributeMap
    RawData --> Description
    RawData --> Source
    RawData --> VariantOf
    RawData --> OffsetRange
    
    StructuredData --> AttributeMap
    StructuredData --> Description
    
    AttributeMap --> Fingerprint
```

Sources: [bias/src/types/artefact/disassembly.rs:78-87](), [bias/src/types/artefact/ir.rs:76-85](), [bias/src/types/artefact/code.rs:10-17](), [bias/src/types/artefact/data.rs:10-18](), [bias/src/types/artefact/structured.rs:9-14]()

### DisassemblyListing

`DisassemblyListing` represents control flow graphs of disassembled machine instructions. It stores a collection of `DisassemblyBlock` nodes connected by `DisassemblyEdge` edges, forming the function's control flow structure.

| Field | Type | Description |
|-------|------|-------------|
| `root` | `u64` | Entry block identifier |
| `blocks` | `Vec<DisassemblyBlock>` | Basic blocks containing instructions |
| `edges` | `Vec<DisassemblyEdge>` | Control flow edges between blocks |
| `description` | `Option<Cow<'static, str>>` | Human-readable description |
| `source` | `Option<String>` | Source identifier |
| `variant_of` | `Option<usize>` | Reference to parent artefact index |
| `attributes` | `AttributeMap` | Metadata key-value pairs |

Each `DisassemblyBlock` contains a sequence of `Instruction` objects:

```rust
pub struct Instruction {
    address: Address,
    value: String,
}
```

**Construction**: The `DisassemblyListing::new()` method constructs a listing from a `Project` and `Function` by:
1. Extracting the function's CFG using `f.cfg(project.icfg(), project.code_blocks())`
2. Disassembling each instruction in each basic block using `Insn::disassemble()`
3. Building the block and edge collections with associated node IDs

Sources: [bias/src/types/artefact/disassembly.rs:78-121](), [bias/src/types/artefact/disassembly.rs:252-288]()

### IRListing

`IRListing` represents control flow graphs of P-code intermediate representation operations. It mirrors the structure of `DisassemblyListing` but operates at the IR level.

| Field | Type | Description |
|-------|------|-------------|
| `root` | `u64` | Entry block identifier |
| `blocks` | `Vec<IRBlock>` | Basic blocks containing IR operations |
| `edges` | `Vec<IREdge>` | Control flow edges between blocks |
| `description` | `Option<Cow<'static, str>>` | Human-readable description |
| `source` | `Option<String>` | Source identifier |
| `variant_of` | `Option<usize>` | Reference to parent artefact index |
| `attributes` | `AttributeMap` | Metadata key-value pairs |

Each `IRBlock` contains `IROperation` objects representing P-code operations:

```rust
pub struct IROperation {
    location: Location,
    value: String,
}
```

**Construction**: The `IRListing::new()` method:
1. Retrieves the function's instruction-level ICFG using `f.iicfg(project.icfg(), project.code_blocks())`
2. Iterates through `InsnChunks` to extract IR operations
3. Formats each operation using `op.display_with(Some(lifter.translator()))`

Sources: [bias/src/types/artefact/ir.rs:76-122](), [bias/src/types/artefact/ir.rs:254-288]()

### CodeListing

`CodeListing` stores high-level decompiled source code as a string. It represents the output of the Ghidra decompiler after all transformations and pretty-printing.

| Field | Type | Description |
|-------|------|-------------|
| `listing` | `String` | Decompiled source code text |
| `description` | `Option<Cow<'static, str>>` | Human-readable description |
| `source` | `Option<String>` | Source identifier |
| `variant_of` | `Option<usize>` | Reference to parent artefact index |
| `attributes` | `AttributeMap` | Metadata key-value pairs |

`CodeListing` implements `Index<CodeRange>` for range-based access to portions of the listing string. A `CodeRange` represents byte offsets into the text:

```rust
pub struct CodeRange {
    start: u64,
    end: u64,
}
```

Sources: [bias/src/types/artefact/code.rs:10-130](), [bias/src/types/artefact/code.rs:154-224]()

### RawData

`RawData` encapsulates raw binary data with metadata. This is used for storing binary segments, extracted resources, or other unprocessed content.

| Field | Type | Description |
|-------|------|-------------|
| `data` | `Vec<u8>` | Binary data content |
| `description` | `Option<Cow<'static, str>>` | Human-readable description |
| `source` | `Option<String>` | Source identifier |
| `variant_of` | `Option<usize>` | Reference to parent artefact index |
| `attributes` | `AttributeMap` | Metadata key-value pairs |

`RawData` implements `Index<OffsetRange>` for range-based access:

```rust
pub struct OffsetRange {
    start: u64,
    end: u64,
}
```

Sources: [bias/src/types/artefact/data.rs:10-131](), [bias/src/types/artefact/data.rs:155-225]()

### StructuredData

`StructuredData` stores arbitrary JSON-serializable data structures. This is the most flexible artefact type, used for complex analysis results that don't fit other categories.

| Field | Type | Description |
|-------|------|-------------|
| `data` | `Value` | JSON value (serde_json::Value) |
| `description` | `Option<Cow<'static, str>>` | Human-readable description |
| `attributes` | `AttributeMap` | Metadata key-value pairs |

The `data` field can be converted to/from typed Rust structures using `data_as<T>()` and `data_into<T>()` methods, which deserialize the JSON value.

Sources: [bias/src/types/artefact/structured.rs:9-123]()

## Annotation Framework

Annotations attach metadata and findings to specific locations within artefacts. The framework supports type-safe span-based annotations that reference particular ranges in the artefact content.

```mermaid
graph TB
    subgraph AnnotationStructure["Annotation Structure"]
        Annotation["Annotation"]
        AnnotationFields["annotation: String<br/>artefact_index: usize<br/>span: AnnotationSpan<br/>kind: AnnotationKind<br/>attributes: AttributeMap"]
    end
    
    subgraph SpanTypes["AnnotationSpan Variants"]
        SpanAll["All<br/>Entire artefact"]
        SpanOffset["OffsetRange<br/>RawData byte range"]
        SpanAddress["AddressRange<br/>DisassemblyListing range"]
        SpanLocation["LocationRange<br/>IRListing range"]
        SpanCode["CodeRange<br/>CodeListing range"]
    end
    
    subgraph KindTypes["AnnotationKind Variants"]
        KindBasic["Basic<br/>Simple annotation"]
        KindFunctionMeta["FunctionMetadata<br/>Function-specific data"]
    end
    
    subgraph FunctionMetadata["FunctionMetadata Fields"]
        FuncAnalysisLoc["analysis_location: FunctionAnalysisLocation"]
        FuncSourceLoc["source_location: Option&lt;FunctionSourceLocation&gt;"]
    end
    
    Annotation --> AnnotationFields
    AnnotationFields --> SpanTypes
    AnnotationFields --> KindTypes
    
    KindFunctionMeta --> FunctionMetadata
    
    SpanOffset -.matches.-> RawData["RawData artefacts"]
    SpanAddress -.matches.-> DisassemblyListing2["DisassemblyListing artefacts"]
    SpanLocation -.matches.-> IRListing2["IRListing artefacts"]
    SpanCode -.matches.-> CodeListing2["CodeListing artefacts"]
    SpanAll -.matches.-> AllArtefacts["All artefact types"]
```

Sources: [bias/src/types/property/annotation/mod.rs:18-83](), [bias/src/types/property/annotation/mod.rs:85-273]()

### Annotation Structure

The `Annotation` struct associates descriptive information with a location in an artefact:

| Field | Type | Description |
|-------|------|-------------|
| `annotation` | `String` | Human-readable annotation text |
| `artefact_index` | `usize` | Index of target artefact in collection |
| `span` | `AnnotationSpan` | Location within the artefact |
| `kind` | `AnnotationKind` | Type-specific annotation metadata |
| `attributes` | `AttributeMap` | Additional metadata |

**Validation**: The `is_valid_for()` method ensures span-artefact compatibility by matching span types to artefact types (e.g., `AddressRange` only valid for `DisassemblyListing`).

Sources: [bias/src/types/property/annotation/mod.rs:85-93](), [bias/src/types/property/annotation/mod.rs:146-157]()

### AnnotationSpan

`AnnotationSpan` is an enum that defines where an annotation applies within an artefact:

| Variant | Target Artefact | Description |
|---------|----------------|-------------|
| `All` | Any | Applies to entire artefact |
| `OffsetRange { value: OffsetRange }` | `RawData` | Byte offset range in binary data |
| `AddressRange { value: AddressRange }` | `DisassemblyListing` | Address range in disassembly |
| `LocationRange { value: LocationRange }` | `IRListing` | Location range in IR operations |
| `CodeRange { value: CodeRange }` | `CodeListing` | Character offset range in code text |

Each range type provides `start()` and `end()` accessors and implements `RangeBounds` for compatibility with Rust's range APIs.

Sources: [bias/src/types/property/annotation/mod.rs:18-73](), [bias/src/types/artefact/disassembly.rs:16-76](), [bias/src/types/artefact/ir.rs:15-74](), [bias/src/types/artefact/code.rs:154-224](), [bias/src/types/artefact/data.rs:155-225]()

### AnnotationKind

`AnnotationKind` provides typed annotation categories:

| Variant | Description |
|---------|-------------|
| `Basic` | Default annotation with no additional structure |
| `FunctionMetadata(FunctionMetadata)` | Function-specific metadata including analysis and source locations |

`FunctionMetadata` contains:
- `analysis_location: FunctionAnalysisLocation` - Location where function was found during analysis
- `source_location: Option<FunctionSourceLocation>` - Optional source code location if available

Sources: [bias/src/types/property/annotation/mod.rs:75-83](), [bias/src/types/property/annotation/function.rs]()

### Creating Annotations

Annotations can be created using constructor methods:

```rust
// Basic annotation
Annotation::new("finding description")

// With specific span and artefact index
Annotation::new_with("finding", 0, AddressRange::new(0x1000, 0x1020))

// Function metadata annotation
Annotation::new_function_metadata(
    "function analysis result",
    AddressRange::new(0x1000, 0x1100),
    FunctionMetadata { ... }
)
```

Sources: [bias/src/types/property/annotation/mod.rs:104-144]()

## Attribute System

All artefacts and annotations use a common `AttributeMap` for flexible metadata storage. This system supports arbitrary JSON-serializable values with type-safe getters and setters.

```mermaid
graph LR
    subgraph AttributeMapOps["AttributeMap Operations"]
        SetAttr["set_attr(name, value)<br/>Insert single attribute"]
        GetAttr["get_attr&lt;V&gt;(name)<br/>Retrieve typed attribute"]
        SetAttrs["set_attrs(values)<br/>Merge multiple attributes"]
        GetAttrs["get_attrs&lt;V&gt;()<br/>Retrieve all as typed struct"]
        RemoveAttr["remove_attr(name)<br/>Remove and return value"]
    end
    
    subgraph Storage["Internal Storage"]
        BTreeMap["BTreeMap&lt;Cow&lt;'static, str&gt;, Value&gt;"]
    end
    
    subgraph Serialization["Serialization"]
        JSON["serde_json::json!()"]
        FromValue["serde_json::from_value()"]
    end
    
    SetAttr --> JSON
    JSON --> BTreeMap
    BTreeMap --> GetAttr
    GetAttr --> FromValue
    
    SetAttrs --> JSON
    BTreeMap --> GetAttrs
    GetAttrs --> FromValue
```

Sources: [bias/src/types/common.rs:112](), [bias/src/types/artefact/disassembly.rs:140-179]()

### AttributeMap Definition

`AttributeMap` is a type alias for `BTreeMap<Cow<'static, str>, Value>`, where `Value` is `serde_json::Value`. The `BTreeMap` ensures deterministic iteration order for fingerprinting.

Sources: [bias/src/types/common.rs:112]()

### Common Attribute Operations

All artefact types implement a consistent attribute API:

| Method | Signature | Description |
|--------|-----------|-------------|
| `set_attr` | `&mut self, name: impl Into<Cow<'static, str>>, value: impl Serialize` | Set single attribute |
| `get_attr<V>` | `&self, name: impl AsRef<str>` → `Option<V>` | Get typed attribute |
| `set_attrs` | `&mut self, values: impl Serialize` | Merge JSON object into attributes |
| `get_attrs<V>` | `&self` → `Option<V>` | Deserialize all attributes to type |
| `remove_attr` | `&mut self, name: impl AsRef<str>` → `Option<Value>` | Remove attribute |
| `remove_attr_as<V>` | `&mut self, name: impl AsRef<str>` → `Option<V>` | Remove and deserialize |

Example usage patterns:

```rust
// Set individual attributes
listing.set_attr("severity", "high");
listing.set_attr("cve_id", "CVE-2024-1234");

// Set multiple attributes from struct
listing.set_attrs(json!({
    "detected": true,
    "confidence": 0.95
}));

// Retrieve typed attribute
let severity: String = listing.get_attr("severity")?;
let confidence: f64 = listing.get_attr("confidence")?;
```

Sources: [bias/src/types/artefact/disassembly.rs:140-179](), [bias/src/types/artefact/ir.rs:142-181](), [bias/src/types/artefact/code.rs:86-125](), [bias/src/types/artefact/data.rs:87-126]()

## Fingerprinting System

The fingerprinting system provides content-based identification of artefacts through cryptographic hashing. This enables deduplication of analysis results and stable identification across analysis runs.

```mermaid
graph TB
    subgraph Input["Input Data"]
        AttributeMap2["AttributeMap<br/>Key-value metadata"]
        StructuredDataValue["StructuredData.data<br/>JSON Value"]
    end
    
    subgraph Transform["Transformation Layer"]
        OrderedValue["OrderedValue<br/>Deterministic ordering"]
        Filters["OrderedValuePathFilter<br/>Field exclusions"]
    end
    
    subgraph Building["Fingerprint Construction"]
        FPBuilder["FingerprintBuilder"]
        Parts["parts: Vec&lt;[u8; 64]&gt;<br/>SHA-512 hashes"]
    end
    
    subgraph Output["Output"]
        Fingerprint2["Fingerprint<br/>[u8; 64]"]
        SHA512["Final SHA-512 hash"]
    end
    
    AttributeMap2 --> OrderedValue
    StructuredDataValue --> OrderedValue
    Filters --> OrderedValue
    
    OrderedValue --> FPBuilder
    FPBuilder --> Parts
    Parts --> Fingerprint2
    Fingerprint2 --> SHA512
```

Sources: [bias/src/types/common.rs:330-447](), [bias/src/types/artefact/structured.rs:113-122]()

### Fingerprint Structure

`Fingerprint` is a 64-byte (512-bit) hash represented as `[u8; 64]`. It is serialized as hexadecimal and implements `Display` for pretty-printing.

```rust
pub struct Fingerprint(#[serde(with = "hex::serde")] [u8; 64]);
```

Sources: [bias/src/types/common.rs:330-344]()

### FingerprintBuilder

`FingerprintBuilder` constructs fingerprints by accumulating SHA-512 hashes of individual data components:

| Method | Description |
|--------|-------------|
| `new()` | Create empty builder |
| `push(part: impl AsRef<[u8]>)` | Add raw bytes (hashed to SHA-512) |
| `push_field(field, value)` | Add named field (concatenate field+value, then hash) |
| `push_fingerprint(fingerprint)` | Add existing fingerprint hash |
| `push_fingerprint_field(id, fingerprint)` | Add named fingerprint field |
| `build()` | Compute final fingerprint by sorting and hashing all parts |

The builder ensures deterministic output by sorting all accumulated hashes before computing the final hash.

Sources: [bias/src/types/common.rs:400-447]()

### OrderedValue

`OrderedValue` transforms JSON values into a canonicalized, deterministically-ordered representation for fingerprinting:

```rust
pub enum OrderedValue<'a> {
    Null,
    Bool(bool),
    Number(OrderedNumber),
    String(&'a str),
    Array(Vec<OrderedValue<'a>>),
    Object(BTreeMap<&'a str, OrderedValue<'a>>),
}
```

Key properties:
- Arrays are sorted by content for deterministic ordering
- Objects use `BTreeMap` for deterministic key ordering
- Numbers are categorized as `PosInt`, `NegInt`, or `Float` for proper ordering

Sources: [bias/src/types/common.rs:152-328]()

### Filtering Non-Deterministic Fields

The `DEFAULT_FILTERS` list excludes fields that have non-deterministic content or contain symbol names (which vary across binaries):

```rust
pub static DEFAULT_FILTERS: Lazy<Vec<OrderedValuePathFilter>> = Lazy::new(|| {
    vec![
        OrderedValuePathFilter::new().field("fwhunt-rule"),
        OrderedValuePathFilter::new().field("functions").index().field("name"),
        OrderedValuePathFilter::new().field("found").index().field("name"),
        OrderedValuePathFilter::new().field("missing").index().field("name"),
        OrderedValuePathFilter::new().field("rendered"),
    ]
});
```

These filters ensure that:
- Function symbol names don't affect fingerprints
- Rendered decompiler output (which has non-determinism) is excluded
- FwHunt rules (which have field order issues) are excluded

Sources: [bias/src/types/common.rs:346-367]()

### Artefact Fingerprinting

Each artefact type implements a `fingerprint()` method:

| Artefact Type | Fingerprinting Approach |
|---------------|------------------------|
| `DisassemblyListing` | Attributes only |
| `IRListing` | Attributes only |
| `CodeListing` | Attributes only |
| `RawData` | Attributes only |
| `StructuredData` | Attributes + filtered data content |

**DisassemblyListing/IRListing/CodeListing/RawData**:
```rust
pub fn fingerprint(&self) -> Option<Fingerprint> {
    Some(Fingerprint::new_attrs(&self.attributes))
}
```

**StructuredData**:
```rust
pub fn fingerprint(&self) -> Option<Fingerprint> {
    let mut builder = FingerprintBuilder::new();
    builder.push_fingerprint(Fingerprint::new_attrs(&self.attributes));
    builder.push_fingerprint(
        OrderedValue::new_filtered(self.data(), DEFAULT_FILTERS.as_ref()).fingerprint(),
    );
    Some(builder.build())
}
```

Sources: [bias/src/types/artefact/disassembly.rs:431-434](), [bias/src/types/artefact/ir.rs:413-416](), [bias/src/types/artefact/code.rs:127-130](), [bias/src/types/artefact/data.rs:128-131](), [bias/src/types/artefact/structured.rs:113-122]()

### Fingerprint Construction Process

The complete fingerprinting process for attributes:

1. **Filter non-deterministic paths**: Check each attribute key against `DEFAULT_FILTERS` to exclude problematic fields
2. **Transform to OrderedValue**: Convert each JSON value to deterministically-ordered representation
3. **Build per-attribute fingerprints**: Create a `FingerprintBuilder` for each attribute, add the ordered value
4. **Combine attribute fingerprints**: Create a parent builder, add each attribute fingerprint with its key name
5. **Sort and hash**: Sort all accumulated hashes and compute final SHA-512 hash

This process is implemented in `Fingerprint::new_attrs()`:

Sources: [bias/src/types/common.rs:379-397]()

## Artefact Variant Relationships

Artefacts support variant relationships through the `variant_of` field, which references another artefact by index. This enables representing multiple perspectives or analysis results for the same code:

```mermaid
graph LR
    BaseArtefact["Base Artefact<br/>index: 0<br/>variant_of: None"]
    Variant1["Variant 1<br/>index: 1<br/>variant_of: Some(0)"]
    Variant2["Variant 2<br/>index: 2<br/>variant_of: Some(0)"]
    Variant3["Variant 3<br/>index: 3<br/>variant_of: Some(1)"]
    
    Variant1 --> BaseArtefact
    Variant2 --> BaseArtefact
    Variant3 --> Variant1
```

All artefact types except `StructuredData` include:
- `variant_of: Option<usize>` field
- `set_variant_of(&mut self, index: usize)` method
- `with_variant_of(self, index: usize)` builder method
- `variant_of(&self) -> Option<usize>` accessor

This enables hierarchical organization of related analysis results.

Sources: [bias/src/types/artefact/disassembly.rs:365-376](), [bias/src/types/artefact/ir.rs:347-358](), [bias/src/types/artefact/code.rs:73-84](), [bias/src/types/artefact/data.rs:74-85]()

---

# Page: VulHunt Platform

# VulHunt Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-btp/Cargo.toml](bias-btp/Cargo.toml)
- [bias-btp/src/client/deployments.rs](bias-btp/src/client/deployments.rs)
- [bias-btp/src/client/images.rs](bias-btp/src/client/images.rs)
- [bias-btp/src/client/orgs.rs](bias-btp/src/client/orgs.rs)
- [bias-btp/src/client/products.rs](bias-btp/src/client/products.rs)
- [bias-btp/src/client/scans.rs](bias-btp/src/client/scans.rs)
- [bias-btp/src/models/scan.rs](bias-btp/src/models/scan.rs)
- [bias-core/Cargo.toml](bias-core/Cargo.toml)
- [bias-lutil/Cargo.toml](bias-lutil/Cargo.toml)
- [bias-tutil/Cargo.toml](bias-tutil/Cargo.toml)
- [bias-vulhunt-mcp/Cargo.toml](bias-vulhunt-mcp/Cargo.toml)
- [bias-vulhunt/src/btp.rs](bias-vulhunt/src/btp.rs)
- [bias/Cargo.toml](bias/Cargo.toml)

</details>



## Purpose and Scope

The VulHunt Platform provides vulnerability detection capabilities for firmware and binary analysis, integrating the BIAS analysis framework with the Binarly Transparency Platform (BTP). This page describes the high-level architecture, component interactions, and data flow of the vulnerability hunting system.

For detailed information about the BTP client implementation and API operations, see [BTP Client and API](#6.1). For the analysis orchestration mechanism and MCP server architecture, see [Analysis Pipeline and MCP Server](#6.2).

---

## System Overview

The VulHunt Platform operates as the top layer of the VulHunt/BIAS system, building on the analysis capabilities provided by `bias-core` (see [Rust Analysis Framework](#5)) and `bias` (see [Binary Loading and Packaging](#3)). It provides:

- **Rule-based vulnerability detection** using pattern matching against decompiled code and analysis results
- **BTP integration** for product/image lifecycle management, scan orchestration, and findings reporting
- **MCP server** for analysis workflow orchestration with Lua scripting support
- **OCI registry integration** for rule pack distribution and deployment

The platform consists of three primary crates:

| Crate | Purpose | Key Dependencies |
|-------|---------|------------------|
| `bias-btp` | BTP client library for API communication | `reqwest`, `oci-client`, `tokio` |
| `bias-vulhunt` | CLI tools for BTP operations | `bias-btp`, `clap` |
| `bias-vulhunt-mcp` | MCP server for analysis orchestration | `bias`, `bias-vulhunt-engine`, `mlua`, `rust-mcp-sdk` |

**Sources:** [bias-btp/Cargo.toml:1-46](), [bias-vulhunt-mcp/Cargo.toml:1-43](), [bias-core/Cargo.toml:1-105](), [bias/Cargo.toml:1-82]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Rule Management"
        RulePack["Rule Packs<br/>.vh files"]
        Modules["Modules<br/>.vhm files"]
        BTPRulePackBuilder["BTPRulePackBuilder<br/>OCI artifact builder"]
    end
    
    subgraph "VulHunt Platform"
        CLI["bias-vulhunt CLI<br/>btp.rs commands"]
        BTPClient["BTPClient<br/>API client"]
        MCPServer["bias-vulhunt-mcp<br/>MCP server"]
    end
    
    subgraph "BTP Services"
        Products["Products API<br/>list/create"]
        Images["Images API<br/>upload/list"]
        Scans["Scans API<br/>create/poll/get"]
        Findings["Findings API<br/>get_findings_report"]
        Registry["OCI Registry<br/>rule pack storage"]
    end
    
    subgraph "Analysis Framework"
        BiasCore["bias-core<br/>Ghidra, ICFG, analyses"]
        Bias["bias<br/>loaders, pipeline, artefacts"]
        VulHuntEngine["bias-vulhunt-engine<br/>pattern matching"]
    end
    
    subgraph "Output"
        BA2["BA2 Archives<br/>analysis results"]
        JSONFindings["JSON Reports<br/>vulnerability findings"]
    end
    
    RulePack --> BTPRulePackBuilder
    Modules --> BTPRulePackBuilder
    BTPRulePackBuilder --> Registry
    
    CLI --> BTPClient
    MCPServer --> BTPClient
    
    BTPClient --> Products
    BTPClient --> Images
    BTPClient --> Scans
    BTPClient --> Findings
    BTPClient --> Registry
    
    MCPServer --> Bias
    Bias --> BiasCore
    BiasCore --> VulHuntEngine
    
    VulHuntEngine --> Findings
    Scans --> BA2
    Findings --> JSONFindings
```

**Workflow Description**

The VulHunt Platform orchestrates a complete vulnerability detection workflow:

1. **Rule Distribution**: Rule packs (`.vh` files) and modules (`.vhm` files) are packaged using `BTPRulePackBuilder` and pushed to the BTP OCI registry
2. **Product Management**: The `BTPClient` manages products, images, and scans through RESTful API endpoints
3. **Image Upload**: Firmware images are uploaded to BTP products, optionally triggering immediate scan creation
4. **Analysis Orchestration**: The MCP server coordinates binary analysis, applying rules from deployed rule packs
5. **Scan Execution**: Scans are created, polled for completion, and findings are retrieved
6. **Results Storage**: Analysis results are packaged as BA2 archives and findings reports are generated in JSON format

**Sources:** [bias-vulhunt/src/btp.rs:1-651](), [bias-btp/Cargo.toml:1-46](), [bias-vulhunt-mcp/Cargo.toml:1-43]()

---

## Core Components

### BTP Client (`bias-btp`)

The `BTPClient` provides a type-safe Rust interface to the Binarly Transparency Platform API. It handles authentication, request construction, and response parsing for all BTP operations.

**Component Structure**

```mermaid
graph LR
    BTPClient["BTPClient<br/>client/mod.rs"]
    
    subgraph "API Modules"
        Products["products.rs<br/>list/create products"]
        Images["images.rs<br/>upload/list images"]
        Scans["scans.rs<br/>create/poll/get scans"]
        Deployments["deployments.rs<br/>rule deployment"]
        Downloads["downloads.rs<br/>BA2 downloads"]
    end
    
    subgraph "Core Services"
        Auth["Authentication<br/>bearer token mgmt"]
        HTTP["HTTP Client<br/>reqwest"]
        OCI["OCI Client<br/>registry operations"]
    end
    
    BTPClient --> Products
    BTPClient --> Images
    BTPClient --> Scans
    BTPClient --> Deployments
    BTPClient --> Downloads
    
    BTPClient --> Auth
    BTPClient --> HTTP
    BTPClient --> OCI
```

**Key Operations**

| Operation | Module | Methods |
|-----------|--------|---------|
| Product Management | `products.rs` | `list_products`, `create_product` |
| Image Management | `images.rs` | `upload_image_by_id`, `upload_and_scan_image_by_id`, `list_images_by_id` |
| Scan Management | `scans.rs` | `create_scan`, `get_scan`, `poll_scan_until_complete`, `list_scans` |
| Findings Retrieval | `scans.rs` | `get_findings_report` |
| Rule Deployment | `deployments.rs` | `update_product_rules_deployment`, `update_org_rules_deployment` |
| BA2 Download | `downloads.rs` | `generate_download_url`, `download_ba2_to_file` |

**Sources:** [bias-btp/src/client/products.rs:1-39](), [bias-btp/src/client/images.rs:1-189](), [bias-btp/src/client/scans.rs:1-113](), [bias-btp/src/client/deployments.rs:1-55]()

### Rule Pack Builder

The `BTPRulePackBuilder` packages VulHunt rules and modules into OCI-compliant artifacts for distribution via BTP's registry.

```mermaid
graph TB
    Input["Rule Inputs"]
    Builder["BTPRulePackBuilder"]
    Output["OCI Artifact"]
    
    Input --> |"add_rules_from_directory"| Builder
    Input --> |"add_rule_from_file"| Builder
    Input --> |"add_modules_from_directory"| Builder
    
    Builder --> |"add_annotation"| Builder
    Builder --> |"push"| Output
    
    Output --> Registry["BTP OCI Registry"]
    Registry --> Deploy["Product/Org Deployment"]
```

**Rule Pack Structure**

Rules are organized by platform and packaged with metadata:

- **Platform-specific rules**: Stored in `posix/` or `uefi/` directories, or specified via `--platform` flag
- **Modules**: Shared `.vhm` files referenced by multiple rules
- **Annotations**: OCI image annotations including title, platform, and custom metadata
- **Deployment targets**: Optional automatic deployment to specific products or organizations

**Sources:** [bias-vulhunt/src/btp.rs:387-468]()

### CLI Interface

The `bias-vulhunt` CLI provides command-line access to all BTP operations through the `btp` subcommand.

**Command Categories**

| Category | Commands | Purpose |
|----------|----------|---------|
| Rules | `push-rules` | Build and push rule packs to BTP registry |
| Products | `list-products`, `create-product` | Manage product lifecycle |
| Images | `upload`, `list-images` | Upload and list firmware images |
| Scans | `create-scan`, `list-scans`, `get-scan` | Manage vulnerability scans |
| Findings | `get-findings` | Retrieve vulnerability findings reports |
| Downloads | `download-ba2` | Download BA2 archives from BTP |

All commands share common authentication arguments (`--username`, `--password`, `--instance-slug`) and return structured JSON responses using the `BTPResponse` envelope type.

**Sources:** [bias-vulhunt/src/btp.rs:70-385]()

---

## Data Flow: Image Upload to Scan Completion

```mermaid
sequenceDiagram
    participant CLI as "bias-vulhunt CLI"
    participant BTPClient as "BTPClient"
    participant TempAPI as "TempFiles API"
    participant ImagesAPI as "Images API"
    participant ScansAPI as "Scans API"
    participant FindingsAPI as "Findings API"
    
    CLI->>BTPClient: "upload --scan --product-id X"
    BTPClient->>TempAPI: "generate_temp_upload_url_by_id()"
    TempAPI-->>BTPClient: "TempFileResponse{id, upload_url}"
    
    BTPClient->>TempAPI: "PUT upload_url (binary stream)"
    TempAPI-->>BTPClient: "200 OK"
    
    BTPClient->>ImagesAPI: "POST /images:upload?tempFileId=X&createScan=true"
    ImagesAPI-->>BTPClient: "ImageUploadResponse{image, scan}"
    
    loop "Poll until complete"
        BTPClient->>ScansAPI: "GET /scans/{scan_id}"
        ScansAPI-->>BTPClient: "BTPScan{state_type}"
        alt "state_type == Done"
            BTPClient->>FindingsAPI: "POST /findingsReport:json"
            FindingsAPI-->>BTPClient: "BTPScanFindings (JSON)"
        else "state_type == Running/New"
            BTPClient->>BTPClient: "sleep(poll_interval)"
        end
    end
    
    BTPClient-->>CLI: "BTPResponse{status: ok, payload: {...}}"
```

**Upload Flow Details**

1. **Temporary File Upload** ([bias-btp/src/client/images.rs:153-168]()): The client requests a temporary upload URL from BTP, then streams the binary file content
2. **Image Creation** ([bias-btp/src/client/images.rs:97-151]()): Once uploaded, the temp file is converted to a permanent image with metadata (name, version, filename)
3. **Scan Creation** ([bias-btp/src/client/images.rs:120-128]()): If `createScan=true`, BTP automatically creates a scan for the newly uploaded image
4. **Scan Polling** ([bias-btp/src/client/scans.rs:63-91]()): The client polls the scan status until `state_type` transitions to `Done`, `Failed`, or `Cancelled`
5. **Findings Retrieval** ([bias-btp/src/client/scans.rs:93-112]()): Once complete, findings are retrieved as structured JSON

**Sources:** [bias-btp/src/client/images.rs:97-151](), [bias-btp/src/client/scans.rs:63-112](), [bias-vulhunt/src/btp.rs:512-552]()

---

## Rule Pack Deployment Workflow

```mermaid
graph TB
    LocalRules["Local Rules<br/>posix/*.vh, uefi/*.vh"]
    LocalModules["Local Modules<br/>*.vhm files"]
    
    Builder["BTPRulePackBuilder<br/>add_rules_from_directory<br/>add_modules_from_directory"]
    
    OCIArtifact["OCI Artifact<br/>repository:tag<br/>with annotations"]
    
    Registry["BTP OCI Registry<br/>manifest_url"]
    
    Deployment["Deployment API<br/>update_product_rules_deployment<br/>or update_org_rules_deployment"]
    
    Target["Deployment Target<br/>Product or Organization"]
    
    LocalRules --> Builder
    LocalModules --> Builder
    Builder --> |"push(client)"| OCIArtifact
    OCIArtifact --> Registry
    Registry --> Deployment
    Deployment --> |"enable ruleset"| Target
```

**Deployment Process**

1. **Rule Collection** ([bias-vulhunt/src/btp.rs:402-426]()): Rules are collected from directories (named `posix/` or `uefi/`) or individual `.vh` files
2. **Module Integration** ([bias-vulhunt/src/btp.rs:428-430]()): Shared modules from the specified directory are added to the pack
3. **OCI Push** ([bias-vulhunt/src/btp.rs:432]()): The builder constructs an OCI artifact and pushes it to the BTP registry
4. **Automatic Deployment** ([bias-vulhunt/src/btp.rs:442-454]()): If `--deploy-to-product` or `--deploy-to-org` is specified, the ruleset is immediately enabled for the target

**Sources:** [bias-vulhunt/src/btp.rs:387-468](), [bias-btp/src/client/deployments.rs:1-55]()

---

## Scan State Management

The BTP platform tracks scan execution through a finite state machine:

```mermaid
stateDiagram-v2
    [*] --> New: "create_scan()"
    New --> Running: "BTP starts analysis"
    Running --> Done: "analysis succeeds"
    Running --> Failed: "analysis fails"
    Running --> Cancelled: "user cancels"
    Done --> [*]
    Failed --> [*]
    Cancelled --> [*]
```

**State Types**

| State | Terminal? | Description |
|-------|-----------|-------------|
| `New` | No | Scan created but not yet started |
| `Running` | No | Analysis in progress |
| `Done` | Yes | Analysis completed successfully |
| `Failed` | Yes | Analysis encountered an error |
| `Cancelled` | Yes | Scan was cancelled by user |

The `BTPScanStateType` enum ([bias-btp/src/models/scan.rs:6-24]()) defines these states with helper methods `is_terminal()` and `is_success()` for polling logic.

The `poll_scan_until_complete` method ([bias-btp/src/client/scans.rs:63-91]()) repeatedly queries the scan status at a specified interval until reaching a terminal state, returning the final `BTPScan` object or an error.

**Sources:** [bias-btp/src/models/scan.rs:1-95](), [bias-btp/src/client/scans.rs:63-91]()

---

## Integration with BIAS Framework

The VulHunt Platform sits atop the BIAS analysis stack, consuming analysis results and coordinating vulnerability detection:

```mermaid
graph TB
    subgraph "Layer 3: VulHunt Platform"
        VH_MCP["bias-vulhunt-mcp<br/>MCP Server"]
        VH_Engine["bias-vulhunt-engine<br/>Rule Matching"]
        VH_BTP["BTPClient<br/>Platform Integration"]
    end
    
    subgraph "Layer 2: BIAS Application"
        B_Pipeline["Analysis Pipeline<br/>Package Processing"]
        B_Artefacts["Artefact System<br/>DisassemblyListing, CodeListing"]
        B_Loaders["Platform Loaders<br/>BA2, UEFI, Component"]
    end
    
    subgraph "Layer 1: BIAS Core"
        BC_Project["Project<br/>ICFG, Memory, Tables"]
        BC_Ghidra["Ghidra Decompiler<br/>C++ Engine"]
        BC_Analyses["Dataflow Analyses<br/>Stack, Reaching, Liveness"]
    end
    
    VH_MCP --> B_Pipeline
    B_Pipeline --> B_Artefacts
    B_Pipeline --> B_Loaders
    
    B_Artefacts --> VH_Engine
    B_Pipeline --> BC_Project
    
    BC_Project --> BC_Ghidra
    BC_Project --> BC_Analyses
    BC_Ghidra --> BC_Analyses
    
    BC_Analyses --> B_Artefacts
    VH_Engine --> VH_BTP
```

**Integration Points**

1. **MCP Server** ([bias-vulhunt-mcp/Cargo.toml:28-31]()): Depends on `bias` for pipeline orchestration and `bias-core` for decompilation
2. **Artefact Consumption**: VulHunt rules operate on artefacts produced by the BIAS pipeline (see [Result Artefacts and Annotations](#5.3))
3. **ICFG Analysis**: Pattern matching leverages control flow graphs constructed by `bias-core` (see [Project and ICFG Construction](#5.1))
4. **Decompiled Code**: Rules can match against C-like code produced by the Ghidra decompiler (see [Ghidra Decompiler Engine](#4))

**Sources:** [bias-vulhunt-mcp/Cargo.toml:1-43](), [bias-core/Cargo.toml:1-105](), [bias/Cargo.toml:1-82]()

---

## Response Format

All CLI operations return JSON-formatted responses using the `BTPResponse` envelope:

```rust
// Success response
{
  "status": "ok",
  "payload": { /* operation-specific data */ }
}

// Error response
{
  "status": "error",
  "message": "error description"
}
```

**Response Types by Operation**

| Operation | Payload Type | Key Fields |
|-----------|--------------|------------|
| `push-rules` | `PushRulesPayload` | `repository`, `tag`, `manifest_url`, `deployed_to_product`/`deployed_to_org` |
| `create-product` | `CreateProductPayload` | `id`, `name`, `description` |
| `upload` | `UploadImagePayload` | `image_id`, `name`, `version`, `scan_id` |
| `list-*` | Array of models | Array of `BTPProduct`, `BTPImage`, or `BTPScan` |
| `get-findings` | `BTPScanFindings` | Raw JSON findings report |
| `download-ba2` | `DownloadBA2Payload` | `path`, `size` |

**Sources:** [bias-vulhunt/src/btp.rs:8-69]()

---

## Configuration and Authentication

The BTP client requires three authentication parameters, configurable via command-line arguments or environment variables:

| Parameter | CLI Argument | Environment Variable | Description |
|-----------|--------------|---------------------|-------------|
| Username | `--username`, `-u` | `BTP_USERNAME` | BTP account username |
| Password | `--password`, `-p` | `BTP_PASSWORD` | BTP account password |
| Instance Slug | `--instance-slug`, `-s` | `BTP_INSTANCE_SLUG` | BTP instance identifier (e.g., `"your-org.prod"`) |

The `create_client` function ([bias-vulhunt/src/btp.rs:347-361]()) constructs a `BTPClient` instance and performs bearer token authentication using `BTPCredentials::new_user`. The token is managed internally and refreshed as needed for subsequent API calls.

**Sources:** [bias-vulhunt/src/btp.rs:70-95](), [bias-vulhunt/src/btp.rs:347-361]()

---

## Summary

The VulHunt Platform provides a complete vulnerability detection and management system by:

- **Abstracting BTP complexity** through a type-safe Rust client library
- **Orchestrating analysis workflows** via the MCP server with Lua scripting
- **Managing rule lifecycles** through OCI registry integration
- **Coordinating scan execution** with polling and state management
- **Delivering structured results** as JSON findings reports and BA2 archives

For implementation details on specific subsystems, see:
- [BTP Client and API](#6.1) for detailed API operation descriptions
- [Analysis Pipeline and MCP Server](#6.2) for MCP orchestration and rule execution

**Sources:** [bias-vulhunt/src/btp.rs:1-651](), [bias-btp/Cargo.toml:1-46](), [bias-vulhunt-mcp/Cargo.toml:1-43]()

---

# Page: BTP Client and API

# BTP Client and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-btp/src/client/deployments.rs](bias-btp/src/client/deployments.rs)
- [bias-btp/src/client/images.rs](bias-btp/src/client/images.rs)
- [bias-btp/src/client/orgs.rs](bias-btp/src/client/orgs.rs)
- [bias-btp/src/client/products.rs](bias-btp/src/client/products.rs)
- [bias-btp/src/client/scans.rs](bias-btp/src/client/scans.rs)
- [bias-btp/src/models/scan.rs](bias-btp/src/models/scan.rs)
- [bias-vulhunt/src/btp.rs](bias-vulhunt/src/btp.rs)

</details>



## Purpose and Scope

This document describes the BTP (Binarly Transparency Platform) client implementation and API integration layer. The BTP client provides programmatic access to the Binarly Transparency Platform for managing firmware analysis workflows, including product/image lifecycle management, scan orchestration, rule pack deployment, and vulnerability findings retrieval.

For information about the VulHunt vulnerability detection engine that uses BTP for storage and orchestration, see [VulHunt Platform](#6). For details about the MCP server that orchestrates analysis pipelines, see [Analysis Pipeline and MCP Server](#6.2).

---

## Client Architecture

The BTP client is implemented across two main modules: the `bias-btp` crate provides core client functionality, while `bias-vulhunt` provides a CLI wrapper for interactive use.

### Component Organization

```mermaid
graph TB
    subgraph "bias-vulhunt CLI"
        CLI["btp.rs<br/>Command Interface"]
        Commands["Subcommands<br/>push-rules, upload, etc."]
    end
    
    subgraph "bias-btp Client Core"
        BTPClient["BTPClient<br/>Main client struct"]
        Auth["Authentication<br/>BTPCredentials"]
        
        Products["products.rs<br/>Product management"]
        Images["images.rs<br/>Image upload/list"]
        Scans["scans.rs<br/>Scan lifecycle"]
        Orgs["orgs.rs<br/>Organization ops"]
        Deployments["deployments.rs<br/>Rule deployment"]
        
        RulePackBuilder["BTPRulePackBuilder<br/>OCI artifact builder"]
    end
    
    subgraph "BTP Platform API"
        ProductsAPI["Products API<br/>api/v4/products"]
        ImagesAPI["Images API<br/>api/v4/products/{id}/images"]
        ScansAPI["Scans API<br/>api/v4/products/{id}/images/{id}/scans"]
        FindingsAPI["Findings API<br/>api/v4/.../findingsReport:json"]
        DeployAPI["Deployment API<br/>api/v4/.../rulesetDeployments"]
    end
    
    subgraph "External Services"
        OCIAPI["OCI Registry<br/>registry.{instance}.binarly.io"]
        StorageAPI["Object Storage<br/>Temp upload URLs"]
    end
    
    CLI --> Commands
    Commands --> BTPClient
    
    BTPClient --> Auth
    BTPClient --> Products
    BTPClient --> Images
    BTPClient --> Scans
    BTPClient --> Orgs
    BTPClient --> Deployments
    BTPClient --> RulePackBuilder
    
    Products --> ProductsAPI
    Images --> ImagesAPI
    Images --> StorageAPI
    Scans --> ScansAPI
    Scans --> FindingsAPI
    Deployments --> DeployAPI
    RulePackBuilder --> OCIAPI
```

**Sources:** [bias-btp/src/client/products.rs](), [bias-btp/src/client/images.rs](), [bias-btp/src/client/scans.rs](), [bias-btp/src/client/orgs.rs](), [bias-btp/src/client/deployments.rs](), [bias-vulhunt/src/btp.rs]()

### Core Types and Models

The client uses strongly-typed models to represent BTP resources:

| Type | Purpose | Key Fields |
|------|---------|-----------|
| `BTPClient` | Main HTTP client with authentication | `base_url`, `http`, bearer token |
| `BTPCredentials` | Authentication credentials | username/password or API key |
| `BTPProduct` | Product container for images | `id: Ulid`, `name`, `description` |
| `BTPImage` | Uploaded firmware image | `id: Ulid`, `name`, `version` |
| `BTPScan` | Analysis scan instance | `id: Ulid`, `latest_scan_state` |
| `BTPScanState` | Scan execution state | `state_type`, `create_time` |
| `BTPScanFindings` | Vulnerability findings report | JSON structure |
| `BTPOrg` | Organization entity | `id: Ulid`, organization metadata |

All identifiers use `Ulid` (Universally Unique Lexicographically Sortable Identifier) for distributed ID generation.

**Sources:** [bias-btp/src/models/scan.rs:1-95]()

---

## Authentication and Client Initialization

### Client Creation

The `BTPClient` is initialized with an instance slug and requires authentication before use:

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant BTPClient
    participant BTPAuth["BTP Auth API"]
    
    User->>CLI: Provide credentials
    CLI->>BTPClient: new(instance_slug)
    BTPClient->>BTPClient: Parse base URL
    CLI->>BTPClient: authenticate(credentials)
    BTPClient->>BTPAuth: POST /auth/login
    BTPAuth-->>BTPClient: Bearer token
    BTPClient->>BTPClient: Store token
    BTPClient-->>CLI: Authenticated client
```

**Sources:** [bias-vulhunt/src/btp.rs:347-361]()

### Credential Management

Credentials can be provided via command-line arguments or environment variables:

| Argument | Environment Variable | Purpose |
|----------|---------------------|---------|
| `--username` / `-u` | `BTP_USERNAME` | BTP username |
| `--password` / `-p` | `BTP_PASSWORD` | BTP password |
| `--instance-slug` / `-s` | `BTP_INSTANCE_SLUG` | Instance identifier (e.g., "your-org.prod") |

The `create_client` helper function [bias-vulhunt/src/btp.rs:347-361]() handles credential extraction and authentication:

1. Extracts credentials from command-line arguments
2. Creates `BTPClient` with instance slug
3. Calls `authenticate()` with `BTPCredentials::new_user()`
4. Returns authenticated client ready for API calls

**Sources:** [bias-vulhunt/src/btp.rs:70-95](), [bias-vulhunt/src/btp.rs:347-361]()

---

## Product Management

Products serve as containers for firmware images and their analysis results. Each product represents a distinct firmware product line or vendor offering.

### Product Operations

```mermaid
graph LR
    ListProducts["list_products()<br/>GET api/v4/products"]
    CreateProduct["create_product(name, desc)<br/>POST api/v4/products"]
    
    ProductsResponse["ProductsResponse<br/>Deserialized list"]
    BTPProduct["BTPProduct<br/>Model object"]
    
    ListProducts --> ProductsResponse
    ProductsResponse --> BTPProduct
    CreateProduct --> BTPProduct
    
    BTPProduct --> ProductID["Product ULID<br/>Used for images/scans"]
```

**Sources:** [bias-btp/src/client/products.rs:1-39]()

### Implementation Details

The `list_products` method [bias-btp/src/client/products.rs:8-18]() performs:
1. Constructs URL: `{base_url}/api/v4/products`
2. Adds `Authorization` header with bearer token
3. Sends GET request with `Accept: application/json`
4. Deserializes `ProductsResponse` wrapper
5. Extracts and returns `Vec<BTPProduct>`

The `create_product` method [bias-btp/src/client/products.rs:20-37]() creates a new product:
1. Builds `CreateProductRequest` with name and optional description
2. Posts JSON body to `/api/v4/products`
3. Returns created `BTPProduct` with assigned `Ulid`

### CLI Commands

```bash
# List all products
bias-vulhunt btp list-products -u username -p password -s instance-slug

# Create new product
bias-vulhunt btp create-product \
  --name "Vendor XYZ UEFI Firmware" \
  --description "Firmware for XYZ mainboard series" \
  -u username -p password -s instance-slug
```

**Sources:** [bias-vulhunt/src/btp.rs:155-173](), [bias-vulhunt/src/btp.rs:482-510]()

---

## Image Upload and Management

Images represent individual firmware files or firmware packages uploaded to a product for analysis.

### Upload Flow

```mermaid
sequenceDiagram
    participant Client as BTPClient
    participant TempAPI as "Temp Files API"
    participant Storage as "Cloud Storage"
    participant UploadAPI as "Image Upload API"
    
    Client->>TempAPI: generate_temp_upload_url_by_id()
    TempAPI-->>Client: TempFileResponse(id, upload_url)
    
    Client->>Storage: PUT upload_url<br/>Body: file stream
    Storage-->>Client: 200 OK
    
    Client->>UploadAPI: POST images:upload<br/>?tempFileId={id}&imageName=...
    UploadAPI-->>Client: ImageUploadResponse
    
    Note over Client: Optional: createScan=true
    UploadAPI-->>Client: ImageUploadResponse + scan_id
```

**Sources:** [bias-btp/src/client/images.rs:97-151]()

### Image Upload Methods

The client provides multiple upload methods with different capabilities:

| Method | Creates Scan | Return Type | Use Case |
|--------|-------------|-------------|----------|
| `upload_image()` | No | `BTPImage` | Upload without immediate analysis |
| `upload_image_by_id()` | No | `BTPImage` | Upload by product ULID |
| `upload_and_scan_image()` | Yes | `(BTPImage, Ulid)` | Upload and immediately create scan |
| `upload_and_scan_image_by_id()` | Yes | `(BTPImage, Ulid)` | Upload+scan by product ULID |

All methods accept an `AsyncRead` stream, allowing efficient upload of large firmware files without loading into memory.

**Sources:** [bias-btp/src/client/images.rs:31-95]()

### Temporary Upload URL Pattern

The upload process uses a two-stage pattern [bias-btp/src/client/images.rs:97-151]():

1. **Generate temp URL**: Request temporary upload URL from BTP
2. **Stream to storage**: Upload file stream directly to cloud storage via PUT
3. **Finalize upload**: Call `images:upload` endpoint with temp file ID

This pattern enables:
- Direct-to-storage uploads without proxying through BTP
- Large file support via streaming
- Resume capability (not currently implemented)
- Reduced load on BTP API servers

**Sources:** [bias-btp/src/client/images.rs:153-187]()

### Listing Images

The `list_images_by_id` method [bias-btp/src/client/images.rs:17-29]() retrieves all images for a product:
- Endpoint: `GET api/v4/products/{product_id}/images`
- Returns: `Vec<BTPImage>` containing all uploaded images
- Includes image metadata: name, version, upload time, scan status

**Sources:** [bias-btp/src/client/images.rs:12-29]()

---

## Scan Management

Scans represent analysis jobs that process uploaded firmware images using deployed rule packs.

### Scan Lifecycle

```mermaid
stateDiagram-v2
    [*] --> New: create_scan()
    New --> Running: BTP processes
    Running --> Done: Analysis complete
    Running --> Failed: Analysis error
    Running --> Cancelled: User cancels
    Done --> [*]
    Failed --> [*]
    Cancelled --> [*]
    
    note right of Running
        Poll with get_scan()
        or poll_scan_until_complete()
    end note
```

**Sources:** [bias-btp/src/models/scan.rs:6-24]()

### Scan State Management

The `BTPScanStateType` enum [bias-btp/src/models/scan.rs:6-24]() defines scan states:

```rust
enum BTPScanStateType {
    New,        // Scan created, not yet running
    Running,    // Analysis in progress
    Failed,     // Analysis encountered error
    Done,       // Analysis completed successfully
    Cancelled,  // User cancelled scan
}
```

Terminal states (`Done`, `Failed`, `Cancelled`) indicate scan completion. Only `Done` represents successful analysis.

**Sources:** [bias-btp/src/models/scan.rs:6-24]()

### Scan Operations

| Operation | Method | Endpoint | Purpose |
|-----------|--------|----------|---------|
| Create scan | `create_scan()` | `POST .../images/{id}/scans` | Start new analysis |
| List scans | `list_scans()` | `GET .../images/{id}/scans` | Get all scans for image |
| Get scan details | `get_scan()` | `GET .../scans/{scan_id}` | Retrieve scan status |
| Poll until complete | `poll_scan_until_complete()` | GET (polling) | Block until terminal state |

**Sources:** [bias-btp/src/client/scans.rs:12-91]()

### Polling for Completion

The `poll_scan_until_complete` method [bias-btp/src/client/scans.rs:63-91]() provides blocking wait:

1. Calls `get_scan()` to retrieve current state
2. Checks `latest_scan_state.state_type`:
   - `Done`: Returns successful scan
   - `Failed`: Returns `BTPError::ScanFailed`
   - `Cancelled`: Returns `BTPError::ScanCancelled`
   - Other states: Sleep for `poll_interval` and retry
3. Continues polling until terminal state reached

This is useful for synchronous workflows where the caller needs to wait for analysis completion before proceeding.

**Sources:** [bias-btp/src/client/scans.rs:63-91]()

---

## Findings Retrieval

After a scan completes, findings reports provide detailed vulnerability detection results.

### Findings Report Structure

```mermaid
graph TB
    GetFindings["get_findings_report()<br/>POST findingsReport:json"]
    
    BTPScanFindings["BTPScanFindings<br/>type alias: serde_json::Value"]
    
    FindingsData["JSON Report Structure<br/>- Vulnerabilities<br/>- Components<br/>- Metadata"]
    
    GetFindings --> BTPScanFindings
    BTPScanFindings --> FindingsData
    
    Note1["Findings are product+image scoped<br/>Returns latest scan findings"]
```

**Sources:** [bias-btp/src/client/scans.rs:93-111](), [bias-btp/src/models/scan.rs:3]()

### Findings API

The `get_findings_report` method [bias-btp/src/client/scans.rs:93-111]():
- Endpoint: `POST api/v4/products/{product_id}/images/{image_id}/findingsReport:json`
- Parameters: Takes product and image ULIDs
- Request body: Empty JSON object `{}`
- Response: `BTPScanFindings` (alias for `serde_json::Value`)
- Content: Complete vulnerability report in JSON format

The findings report aggregates results from all rule packs deployed to the product or organization at scan time.

**Sources:** [bias-btp/src/client/scans.rs:93-111]()

### CLI Usage

```bash
# Get findings for an image
bias-vulhunt btp get-findings \
  --product-id 01HQXXX... \
  --image-id 01HQYYY... \
  -u username -p password -s instance-slug
```

Output format [bias-vulhunt/src/btp.rs:606-617]():
```json
{
  "status": "ok",
  "payload": {
    "vulnerabilities": [...],
    "components": [...],
    "metadata": {...}
  }
}
```

**Sources:** [bias-vulhunt/src/btp.rs:277-293](), [bias-vulhunt/src/btp.rs:606-617]()

---

## Rule Pack Distribution

Rule packs contain VulHunt detection rules and modules, distributed as OCI (Open Container Initiative) artifacts to BTP's container registry.

### Rule Pack Build Process

```mermaid
graph TB
    subgraph "Input Files"
        VHFiles["*.vh files<br/>Detection rules"]
        VHMFiles["*.vhm files<br/>Lua modules"]
        Dirs["posix/ or uefi/<br/>Platform directories"]
    end
    
    subgraph "BTPRulePackBuilder"
        Builder["BTPRulePackBuilder<br/>new(repo, tag)"]
        AddRules["add_rules_from_directory()<br/>add_rule_from_file()"]
        AddModules["add_modules_from_directory()"]
        AddAnnotations["add_annotation()<br/>OCI metadata"]
        
        Builder --> AddRules
        Builder --> AddModules
        Builder --> AddAnnotations
    end
    
    subgraph "OCI Artifact"
        Manifest["OCI Manifest<br/>mediaType, layers"]
        Layers["Layers<br/>Compressed rule/module blobs"]
        Config["Config<br/>Annotations, metadata"]
    end
    
    subgraph "BTP Registry"
        Push["push(client)<br/>Upload to registry"]
        ManifestURL["Manifest URL<br/>registry.{instance}.binarly.io"]
    end
    
    VHFiles --> AddRules
    VHMFiles --> AddModules
    Dirs --> AddRules
    
    AddRules --> Manifest
    AddModules --> Manifest
    AddAnnotations --> Config
    
    Manifest --> Layers
    Config --> Manifest
    
    Manifest --> Push
    Push --> ManifestURL
```

**Sources:** [bias-vulhunt/src/btp.rs:387-468]()

### Rule Pack Builder

The `BTPRulePackBuilder` provides a fluent API for constructing rule packs:

1. **Initialization** [bias-vulhunt/src/btp.rs:397](): Create builder with repository and tag
2. **Add rules** [bias-vulhunt/src/btp.rs:402-426]():
   - From directories named `posix/` or `uefi/` (platform inferred from name)
   - From individual `.vh` files (requires `--platform` flag)
3. **Add modules** [bias-vulhunt/src/btp.rs:428-430](): From directory containing `.vhm` files
4. **Add metadata** [bias-vulhunt/src/btp.rs:399-400](): OCI annotations (e.g., title)
5. **Push to registry** [bias-vulhunt/src/btp.rs:432](): Upload artifact and get manifest URL

**Sources:** [bias-vulhunt/src/btp.rs:387-468]()

### Platform Support

Rule packs support platform-specific rules via `BTPRulePlatform`:

| Platform | Purpose | File Organization |
|----------|---------|-------------------|
| `posix` | POSIX/Linux binary rules | `posix/` directory or `--platform posix` |
| `uefi` | UEFI firmware rules | `uefi/` directory or `--platform uefi` |

Rules are organized by platform in the OCI artifact, allowing BTP to apply only relevant rules during scanning.

**Sources:** [bias-vulhunt/src/btp.rs:129-133]()

### Deployment Management

After pushing a rule pack, it can be deployed to products or organizations:

```mermaid
graph LR
    RulePack["Rule Pack<br/>repo:tag in registry"]
    
    DeployProduct["update_product_rules_deployment()<br/>Enable for product"]
    DeployOrg["update_org_rules_deployment()<br/>Enable for organization"]
    
    ProductScans["Product Scans<br/>Use deployed rules"]
    OrgScans["All Org Scans<br/>Use deployed rules"]
    
    RulePack --> DeployProduct
    RulePack --> DeployOrg
    
    DeployProduct --> ProductScans
    DeployOrg --> OrgScans
```

Deployment methods [bias-btp/src/client/deployments.rs:9-53]():
- `update_product_rules_deployment()`: Deploy to specific product
- `update_org_rules_deployment()`: Deploy to all products in organization

Both methods take:
- Target ID (product or org ULID)
- Package name (repository)
- Artifact reference (tag)
- Enable/disable flag

**Sources:** [bias-btp/src/client/deployments.rs:1-55](), [bias-vulhunt/src/btp.rs:436-454]()

---

## BA2 Archive Download

BTP stores analysis results as BA2 (Binary Archive v2) packages, which can be downloaded for offline analysis or archival.

### Download Flow

```mermaid
sequenceDiagram
    participant Client
    participant BTP["BTP API"]
    participant Storage["Object Storage"]
    
    Client->>BTP: generate_download_url(product, image, scan?)
    BTP-->>Client: Pre-signed URL
    
    Client->>Storage: GET pre-signed URL
    Storage-->>Client: Stream BA2 file
    
    Client->>Client: Write to local file
    Client->>Client: Return (path, size)
```

**Sources:** [bias-vulhunt/src/btp.rs:619-650]()

### Download Parameters

| Parameter | Required | Purpose |
|-----------|----------|---------|
| `product-id` | Yes | Product ULID |
| `image-id` | Yes | Image ULID |
| `scan-id` | No | Specific scan ULID (defaults to latest) |
| `--output` / `-o` | No | Output file path (defaults to filename from URL) |

The download process:
1. Calls `generate_download_url()` to get pre-signed storage URL
2. Downloads from storage URL using HTTP GET
3. Streams to local file using `download_ba2_to_file()`
4. Extracts filename from URL if output path not specified
5. Returns path and size in response payload

**Sources:** [bias-vulhunt/src/btp.rs:295-327](), [bias-vulhunt/src/btp.rs:619-650]()

### BA2 Content

Downloaded BA2 archives contain:
- Original uploaded firmware file
- Analysis metadata and annotations
- Component extraction results
- Disassembly and decompilation artefacts
- Fingerprints and hashes

For details on BA2 format structure, see [Package Loaders and Sources](#3.1).

**Sources:** [bias-vulhunt/src/btp.rs:619-650]()

---

## CLI Command Reference

The BTP CLI provides a unified interface for all BTP operations. All commands support common authentication flags.

### Common Flags

All subcommands accept these flags [bias-vulhunt/src/btp.rs:70-95]():

| Flag | Short | Environment | Description |
|------|-------|-------------|-------------|
| `--username` | `-u` | `BTP_USERNAME` | BTP username |
| `--password` | `-p` | `BTP_PASSWORD` | BTP password |
| `--instance-slug` | `-s` | `BTP_INSTANCE_SLUG` | Instance identifier |

### Available Commands

```mermaid
graph TB
    BTP["bias-vulhunt btp"]
    
    PushRules["push-rules<br/>Upload rule pack"]
    ListProducts["list-products<br/>List products"]
    CreateProduct["create-product<br/>Create product"]
    Upload["upload<br/>Upload firmware image"]
    ListImages["list-images<br/>List images"]
    ListScans["list-scans<br/>List scans"]
    CreateScan["create-scan<br/>Create scan"]
    GetScan["get-scan<br/>Get scan details"]
    GetFindings["get-findings<br/>Get findings report"]
    DownloadBA2["download-ba2<br/>Download BA2 archive"]
    
    BTP --> PushRules
    BTP --> ListProducts
    BTP --> CreateProduct
    BTP --> Upload
    BTP --> ListImages
    BTP --> ListScans
    BTP --> CreateScan
    BTP --> GetScan
    BTP --> GetFindings
    BTP --> DownloadBA2
```

**Sources:** [bias-vulhunt/src/btp.rs:329-345]()

### Response Format

All CLI commands output JSON responses in a standardized format [bias-vulhunt/src/btp.rs:8-35]():

**Success:**
```json
{
  "status": "ok",
  "payload": { ... }
}
```

**Error:**
```json
{
  "status": "error",
  "message": "error description"
}
```

The `BTPResponse` enum wraps all command outputs, ensuring consistent error handling and JSON serialization.

**Sources:** [bias-vulhunt/src/btp.rs:8-35](), [bias-vulhunt/src/btp.rs:379-385]()

### Command Examples

**Push rules:**
```bash
bias-vulhunt btp push-rules \
  -r rulepacks/custom -t v1.0 \
  --deploy-to-product 01HQXXX... \
  --modules ./modules \
  ./posix ./uefi
```

**Upload and scan:**
```bash
bias-vulhunt btp upload \
  --product-id 01HQXXX... \
  --name "BIOS Update" \
  --version "1.2.3" \
  --scan \
  firmware.bin
```

**Monitor scan:**
```bash
bias-vulhunt btp get-scan \
  --product-id 01HQXXX... \
  --image-id 01HQYYY... \
  --scan-id 01HQZZZ...
```

**Sources:** [bias-vulhunt/src/btp.rs:97-327](), [bias-vulhunt/src/btp.rs:387-650]()

---

# Page: Analysis Pipeline and MCP Server

# Analysis Pipeline and MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-btp/Cargo.toml](bias-btp/Cargo.toml)
- [bias-btp/src/client/deployments.rs](bias-btp/src/client/deployments.rs)
- [bias-btp/src/client/images.rs](bias-btp/src/client/images.rs)
- [bias-btp/src/client/orgs.rs](bias-btp/src/client/orgs.rs)
- [bias-btp/src/client/products.rs](bias-btp/src/client/products.rs)
- [bias-btp/src/client/scans.rs](bias-btp/src/client/scans.rs)
- [bias-btp/src/models/scan.rs](bias-btp/src/models/scan.rs)
- [bias-core/Cargo.toml](bias-core/Cargo.toml)
- [bias-lutil/Cargo.toml](bias-lutil/Cargo.toml)
- [bias-tutil/Cargo.toml](bias-tutil/Cargo.toml)
- [bias-vulhunt-mcp/Cargo.toml](bias-vulhunt-mcp/Cargo.toml)
- [bias-vulhunt/src/btp.rs](bias-vulhunt/src/btp.rs)
- [bias/Cargo.toml](bias/Cargo.toml)

</details>



## Purpose and Scope

This document describes the **bias-vulhunt-mcp** server architecture and the analysis pipeline that orchestrates vulnerability detection across firmware packages. The MCP (Master Control Program) server provides a scriptable orchestration layer that manages component filtering, asynchronous streaming, and rule-based analysis workflows. It integrates with the VulHunt engine to apply vulnerability detection rules and communicates with the Binarly Transparency Platform (BTP) to report findings.

For information about BTP client operations (products, images, scans, findings), see [BTP Client and API](#6.1). For details on the underlying analysis capabilities (ICFG construction, dataflow analysis), see [Rust Analysis Framework](#5).

**Sources:** [bias-vulhunt-mcp/Cargo.toml:1-43]()

---

## MCP Server Architecture

The `bias-vulhunt-mcp` package implements a server that orchestrates the complete vulnerability analysis pipeline. It serves as the integration point between binary analysis infrastructure, vulnerability detection rules, and the BTP platform.

### Core Dependencies

| Dependency | Purpose |
|------------|---------|
| `mlua` | Lua scripting engine for custom analysis logic |
| `bias` | Analysis application framework and package handling |
| `bias-core` | Core analysis engine with decompiler support |
| `bias-vulhunt-engine` | Pattern matching and rule evaluation |
| `rust-mcp-sdk` | MCP protocol implementation |

The MCP server provides an asynchronous, event-driven architecture for processing large firmware packages with thousands of components. It supports optional Binary Ninja database (BNDB) integration through the `bndb` feature flag.

**Diagram: MCP Server Component Architecture**

```mermaid
graph TB
    subgraph "bias-vulhunt-mcp Server"
        MCP["rust-mcp-sdk<br/>MCP Protocol Handler"]
        LuaEngine["mlua<br/>Lua Scripting Engine"]
        AnalysisOrch["Analysis Orchestrator<br/>Component Filtering"]
        StreamMgr["Stream Manager<br/>Async Queues"]
    end
    
    subgraph "Analysis Infrastructure"
        BiasCore["bias-core<br/>Decompiler + Analysis"]
        BiasApp["bias<br/>Package Loading"]
        VHEngine["bias-vulhunt-engine<br/>Rule Matching"]
    end
    
    subgraph "External Integrations"
        BTPClient["BTP Client<br/>API Communication"]
        BNDB["bias-loader-bndb<br/>Binary Ninja (optional)"]
    end
    
    MCP --> LuaEngine
    MCP --> AnalysisOrch
    AnalysisOrch --> StreamMgr
    
    LuaEngine --> BiasApp
    StreamMgr --> BiasCore
    StreamMgr --> VHEngine
    
    VHEngine --> BTPClient
    BiasApp -.-> BNDB
    
    BiasCore --> BiasApp
```

**Sources:** [bias-vulhunt-mcp/Cargo.toml:25-39]()

---

## Lua Scripting Integration

The MCP server integrates the **mlua** library to provide Lua-based scripting capabilities. This allows users to define custom analysis logic, component filtering rules, and post-processing workflows without recompiling the server.

### Lua Runtime Configuration

The server uses LuaJIT with specific features enabled:
- `error-send`: Error types implement `Send` for cross-thread error propagation
- `luajit`: LuaJIT runtime for improved performance
- `send`: Lua context can be shared across threads

Lua scripts can access analysis results, configure filtering criteria, and implement custom vulnerability detection logic. The scripting layer acts as a flexible configuration mechanism for the analysis pipeline.

**Diagram: Lua Integration Flow**

```mermaid
graph LR
    LuaScript["Lua Script<br/>user-defined"]
    LuaEngine["mlua::Lua<br/>LuaJIT Runtime"]
    AnalysisCtx["Analysis Context<br/>Component Metadata"]
    FilterRules["Filtering Rules<br/>Component Selection"]
    CustomLogic["Custom Logic<br/>Post-processing"]
    
    LuaScript --> LuaEngine
    LuaEngine --> AnalysisCtx
    AnalysisCtx --> FilterRules
    AnalysisCtx --> CustomLogic
    
    FilterRules --> PipelineAnalysisGroups
    CustomLogic --> ResultsHandler["Results Handler"]
    
    PipelineAnalysisGroups["PipelineAnalysisGroups<br/>Component Filter"]
    ResultsHandler["Results Handler<br/>Findings Processing"]
```

**Sources:** [bias-vulhunt-mcp/Cargo.toml:32]()

---

## Analysis Groups and Component Filtering

The **PipelineAnalysisGroups** abstraction provides component-level filtering to control which firmware components undergo analysis. This is critical for large firmware images that may contain thousands of components, where selective analysis based on attributes (platform, type, hash) can dramatically reduce processing time.

### Component Selection Criteria

Analysis groups filter components based on:
- **Platform**: POSIX, UEFI, Windows, etc.
- **Component Type**: Drivers, applications, libraries
- **File Attributes**: Extensions, signatures, metadata
- **Content Hashing**: Deduplication based on content fingerprints
- **Dependency Relationships**: Components that depend on vulnerable modules

The filtering system integrates with the BA2 component identity system to ensure that duplicate components are analyzed only once, even if they appear in multiple packages or firmware images.

**Diagram: Component Filtering Pipeline**

```mermaid
graph TB
    Package["BA2 Package<br/>Firmware Archive"]
    DepGraph["PackageDependencyGraph<br/>Component Relationships"]
    Identity["Component Identity<br/>Deduplication"]
    
    Package --> DepGraph
    DepGraph --> Identity
    
    Identity --> Groups["PipelineAnalysisGroups<br/>Filter Configuration"]
    
    Groups --> PlatformFilter["Platform Filter<br/>UEFI/POSIX/Windows"]
    Groups --> TypeFilter["Type Filter<br/>Driver/App/Library"]
    Groups --> HashFilter["Hash Filter<br/>Deduplication"]
    
    PlatformFilter --> Selected["Selected Components"]
    TypeFilter --> Selected
    HashFilter --> Selected
    
    Selected --> Queue["PackageComponentItemQueue<br/>Filtered Stream"]
```

**Sources:** Inferred from Diagram 4 in provided architecture overview

---

## Asynchronous Package and Component Streaming

The MCP server implements an asynchronous streaming architecture to handle large-scale firmware analysis efficiently. Two primary queue types manage the flow of work:

### Queue Architecture

| Queue Type | Purpose | Granularity |
|------------|---------|-------------|
| `PackageItemQueue` | Top-level package streaming | Per-package (firmware image) |
| `PackageComponentItemQueue` | Component-level streaming | Per-component (binary file) |

The queues use Tokio's async runtime to enable concurrent processing of multiple components while maintaining ordered results. This streaming approach allows the server to begin analysis immediately as components are extracted, rather than waiting for complete package decompression.

**Diagram: Asynchronous Streaming Architecture**

```mermaid
graph TB
    subgraph "Package Input"
        BA2Archive["BA2 Archive<br/>Package Storage"]
        Firmware["Firmware Image<br/>EFI/UEFI Binary"]
    end
    
    subgraph "Streaming Layer"
        PackageQueue["PackageItemQueue<br/>async_trait"]
        ComponentQueue["PackageComponentItemQueue<br/>Filtered Components"]
        Visitor["PackageComponentVisitor<br/>async_trait Processor"]
    end
    
    subgraph "Analysis Workers"
        Worker1["Analysis Worker 1<br/>Tokio Task"]
        Worker2["Analysis Worker 2<br/>Tokio Task"]
        WorkerN["Analysis Worker N<br/>Tokio Task"]
    end
    
    subgraph "Results Aggregation"
        Results["Results Collector<br/>Findings + Metadata"]
    end
    
    BA2Archive --> PackageQueue
    Firmware --> PackageQueue
    
    PackageQueue --> ComponentQueue
    ComponentQueue --> Visitor
    
    Visitor --> Worker1
    Visitor --> Worker2
    Visitor --> WorkerN
    
    Worker1 --> Results
    Worker2 --> Results
    WorkerN --> Results
```

The streaming design enables:
- **Early Processing**: Analysis begins during extraction
- **Memory Efficiency**: Components are processed and discarded
- **Parallel Execution**: Multiple workers process components concurrently
- **Backpressure Handling**: Queue depth controls resource utilization

**Sources:** Inferred from Diagram 3 and Diagram 4 in provided architecture overview

---

## Component Processing with Visitor Pattern

The **PackageComponentVisitor** implements an async visitor pattern for processing individual components. This abstraction separates the traversal logic (iterating over components) from the processing logic (analyzing each component).

### Visitor Processing Flow

```mermaid
sequenceDiagram
    participant Queue as PackageComponentItemQueue
    participant Visitor as PackageComponentVisitor
    participant Lifter as Lifter (IR Translation)
    participant Project as Project::build_icfg
    participant Analyses as Stack/Dataflow Analyses
    participant Engine as VulHuntEngine
    
    Queue->>Visitor: next_component()
    Visitor->>Lifter: lift_to_ir(component)
    Lifter->>Project: build_icfg()
    Project->>Analyses: run_analyses()
    Analyses->>Engine: match_rules()
    Engine-->>Visitor: findings
    Visitor-->>Queue: continue | complete
```

The visitor pattern enables:
1. **Component Extraction**: Retrieve next component from filtered queue
2. **IR Translation**: Lift machine code to intermediate representation
3. **ICFG Construction**: Build interprocedural control flow graph
4. **Analysis Execution**: Run stack and dataflow analyses
5. **Rule Matching**: Apply VulHunt detection rules
6. **Results Collection**: Aggregate findings and metadata

Each step is asynchronous, allowing the runtime to context-switch to other components when waiting on I/O or long-running computations.

**Sources:** Inferred from Diagram 3 and Diagram 4 in provided architecture overview

---

## VulHunt Engine Integration

The MCP server integrates with **bias-vulhunt-engine** to perform rule-based vulnerability detection. The engine consumes analysis artifacts (decompiled code, dataflow results, type information) and applies pattern matching rules defined in VulHunt rule packs.

### Rule Application Workflow

```mermaid
graph TB
    subgraph "Analysis Artifacts"
        Disasm["Disassembly Listing<br/>Instructions"]
        IR["IR Listing<br/>P-code Operations"]
        Code["Code Listing<br/>Decompiled C"]
        Types["Type Information<br/>Union Resolution"]
    end
    
    subgraph "VulHunt Engine"
        RulePack["VulHunt Rule Pack<br/>.vh files"]
        Modules["VulHunt Modules<br/>.vhm files"]
        Matcher["Pattern Matcher<br/>AST/IR Matching"]
    end
    
    subgraph "Findings"
        VulnReport["Vulnerability Report<br/>Structured Findings"]
        Annotations["Annotations<br/>Metadata Attachments"]
    end
    
    Disasm --> Matcher
    IR --> Matcher
    Code --> Matcher
    Types --> Matcher
    
    RulePack --> Matcher
    Modules --> Matcher
    
    Matcher --> VulnReport
    Matcher --> Annotations
```

The engine matches rules against:
- **Disassembly patterns**: Direct instruction sequences
- **IR patterns**: Architecture-independent P-code operations
- **Code patterns**: AST-based matching on decompiled C code
- **Type patterns**: Specific type usage or layout vulnerabilities

**Sources:** Inferred from Diagram 4 in provided architecture overview, [bias-vulhunt-mcp/Cargo.toml:31]()

---

## BTP Command Interface

The MCP server exposes a command-line interface for interacting with the Binarly Transparency Platform. The `bias-vulhunt` binary (or similar) provides subcommands for the complete BTP workflow.

### Command Structure

The BTP interface is organized into subcommands that correspond to API operations:

**Diagram: BTP Command Workflow**

```mermaid
graph TB
    CLI["bias-vulhunt btp<br/>Command Interface"]
    
    subgraph "Product Management"
        ListProducts["list-products"]
        CreateProduct["create-product"]
    end
    
    subgraph "Image Management"
        Upload["upload"]
        ListImages["list-images"]
    end
    
    subgraph "Scan Management"
        CreateScan["create-scan"]
        ListScans["list-scans"]
        GetScan["get-scan"]
    end
    
    subgraph "Results"
        GetFindings["get-findings"]
        DownloadBA2["download-ba2"]
    end
    
    subgraph "Rule Management"
        PushRules["push-rules"]
    end
    
    CLI --> ListProducts
    CLI --> CreateProduct
    CLI --> Upload
    CLI --> ListImages
    CLI --> CreateScan
    CLI --> ListScans
    CLI --> GetScan
    CLI --> GetFindings
    CLI --> DownloadBA2
    CLI --> PushRules
```

### Key BTP Operations

| Command | Function | Purpose |
|---------|----------|---------|
| `push-rules` | `run_push_rules` | Upload VulHunt rule pack to OCI registry |
| `create-product` | `run_create_product` | Create new product in BTP |
| `upload` | `run_upload` | Upload firmware image (optionally create scan) |
| `create-scan` | `run_create_scan` | Initiate vulnerability scan |
| `get-scan` | `run_get_scan` | Poll scan status |
| `get-findings` | `run_get_findings` | Retrieve vulnerability report |
| `download-ba2` | `run_download_ba2` | Download analysis artifacts |

**Sources:** [bias-vulhunt/src/btp.rs:329-345](), [bias-vulhunt/src/btp.rs:363-385]()

### Common Arguments

All BTP commands require authentication and instance identification:

```
--username <USERNAME>     BTP username (env: BTP_USERNAME)
--password <PASSWORD>     BTP password (env: BTP_PASSWORD)
--instance-slug <SLUG>    Instance identifier (e.g., "org.prod")
```

**Sources:** [bias-vulhunt/src/btp.rs:70-95]()

### Response Format

All commands return structured JSON responses using the `BTPResponse` type:

```rust
// Success response
{
  "status": "ok",
  "payload": { ... }
}

// Error response
{
  "status": "error",
  "message": "error description"
}
```

**Sources:** [bias-vulhunt/src/btp.rs:8-35]()

---

## Rule Pack Management

The `push-rules` command builds and deploys VulHunt rule packs to the BTP instance. Rule packs are distributed as OCI artifacts through the BTP registry.

### Rule Pack Structure

Rule packs consist of:
- **Platform-specific rules**: `.vh` files organized by platform (posix/, uefi/)
- **Shared modules**: `.vhm` files with reusable logic
- **Metadata annotations**: OCI annotations including title, description

### Push Rules Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as push-rules Command
    participant Builder as BTPRulePackBuilder
    participant Client as BTPClient
    participant Registry as OCI Registry
    participant BTP as BTP Instance
    
    User->>CLI: push-rules --repository repo/name --tag latest
    CLI->>Builder: new(repository, tag)
    CLI->>Builder: add_rules_from_directory(platform, path)
    CLI->>Builder: add_modules_from_directory(path)
    Builder->>Builder: build OCI layers
    CLI->>Builder: push(client)
    Builder->>Client: authenticate()
    Client->>Registry: push manifest + layers
    Registry-->>Builder: manifest_url
    
    opt Deploy to Product/Org
        CLI->>Client: update_product_rules_deployment()
        Client->>BTP: POST /rulesetDeployments
        BTP-->>Client: success
    end
    
    CLI-->>User: {"status": "ok", "payload": {...}}
```

**Sources:** [bias-vulhunt/src/btp.rs:387-468]()

### Rule Pack Annotations

The builder adds OCI annotations for rule pack metadata:

```
org.opencontainers.image.title: <name>
```

Additional annotations can be added for versioning, authorship, or licensing information.

**Sources:** [bias-vulhunt/src/btp.rs:399-400]()

---

## Upload and Scan Workflow

The upload command demonstrates the integration between package upload and scan creation. Users can optionally trigger a scan immediately after upload.

### Upload Command

```bash
bias-vulhunt btp upload \
  --product-id <ULID> \
  --name "Firmware v1.2.3" \
  --version "1.2.3" \
  --scan \
  <firmware.bin>
```

### Upload Flow with Scan Creation

```mermaid
sequenceDiagram
    participant User
    participant CLI as upload Command
    participant Client as BTPClient
    participant BTP as BTP API
    
    User->>CLI: upload --scan firmware.bin
    CLI->>Client: upload_and_scan_image_by_id()
    
    Client->>BTP: POST /tempFiles:generateUploadUrl
    BTP-->>Client: temp_file_id, upload_url
    
    Client->>BTP: PUT upload_url (binary stream)
    BTP-->>Client: success
    
    Client->>BTP: POST /images:upload?tempFileId=...&createScan=true
    BTP-->>Client: image_id, scan_id
    
    CLI-->>User: {"status": "ok", "payload": {"image_id": "...", "scan_id": "..."}}
```

The upload process uses a temporary file mechanism to handle large firmware images efficiently:

1. **Generate Temp Upload URL**: Request pre-signed URL for upload
2. **Stream Binary Content**: Upload file content to temp URL
3. **Finalize Image Creation**: Convert temp file to permanent image
4. **Optional Scan Creation**: Automatically create scan if requested

**Sources:** [bias-vulhunt/src/btp.rs:512-551](), [bias-btp/src/client/images.rs:97-151]()

---

## Scan Status Polling

After creating a scan, clients must poll for completion. The BTP client provides both manual polling (`get-scan`) and automatic polling (`poll_scan_until_complete`).

### Scan State Machine

```mermaid
stateDiagram-v2
    [*] --> New: create_scan
    New --> Running: analysis starts
    Running --> Done: success
    Running --> Failed: error
    Running --> Cancelled: user cancellation
    
    Done --> [*]
    Failed --> [*]
    Cancelled --> [*]
```

### Scan State Types

| State | Terminal | Description |
|-------|----------|-------------|
| `New` | No | Scan created, not yet started |
| `Running` | No | Analysis in progress |
| `Done` | Yes | Scan completed successfully |
| `Failed` | Yes | Scan encountered error |
| `Cancelled` | Yes | Scan cancelled by user |

**Sources:** [bias-btp/src/models/scan.rs:6-24]()

### Polling Implementation

The client library provides automatic polling with configurable intervals:

```mermaid
graph TB
    Start["poll_scan_until_complete()"]
    GetScan["get_scan()"]
    CheckState["Check scan.state_type()"]
    
    Start --> GetScan
    GetScan --> CheckState
    
    CheckState -->|Done| ReturnSuccess["Return scan"]
    CheckState -->|Failed| ReturnError["Return error"]
    CheckState -->|Cancelled| ReturnCancelled["Return cancelled"]
    CheckState -->|New/Running| Sleep["tokio::time::sleep()"]
    
    Sleep --> GetScan
```

**Sources:** [bias-btp/src/client/scans.rs:63-91]()

---

## Findings Retrieval

Once a scan completes successfully, clients retrieve the vulnerability findings report. The report contains structured vulnerability data including affected components, severity, and remediation guidance.

### Findings Request

```bash
bias-vulhunt btp get-findings \
  --product-id <ULID> \
  --image-id <ULID>
```

The findings endpoint returns JSON with vulnerability details. The response format is defined by BTP and includes:
- **Vulnerability identifiers**: CVE numbers, internal IDs
- **Affected components**: Component hashes, paths
- **Severity ratings**: Critical, high, medium, low
- **Detection metadata**: Rule IDs, match locations
- **Remediation guidance**: Recommended actions

**Sources:** [bias-vulhunt/src/btp.rs:606-616](), [bias-btp/src/client/scans.rs:93-111]()

### Findings Response Type

The findings are returned as `BTPScanFindings`, which is an alias for `serde_json::Value`:

```rust
pub type BTPScanFindings = serde_json::Value;
```

This flexible type allows the BTP API to evolve the findings schema without breaking client compatibility.

**Sources:** [bias-btp/src/models/scan.rs:3]()

---

## BA2 Archive Download

The `download-ba2` command retrieves the complete analysis artifact archive for an image. This BA2 archive contains all analysis results, including disassembly listings, IR, decompiled code, and annotations.

### Download Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as download-ba2 Command
    participant Client as BTPClient
    participant BTP as BTP API
    participant Storage as Cloud Storage
    
    User->>CLI: download-ba2 --product-id X --image-id Y
    CLI->>Client: generate_download_url()
    Client->>BTP: GET /generate-download-url
    BTP-->>Client: presigned_url
    
    CLI->>Client: download_ba2_to_file(url, path)
    Client->>Storage: GET presigned_url (stream)
    Storage-->>Client: BA2 archive bytes
    Client->>Client: write to local file
    
    CLI-->>User: {"status": "ok", "payload": {"path": "...", "size": ...}}
```

The download uses presigned URLs for direct access to cloud storage, bypassing the BTP API for efficient large file transfers.

**Sources:** [bias-vulhunt/src/btp.rs:619-650]()

### Output Path Handling

If no output path is specified, the filename is extracted from the URL:

```rust
let path = match opts.get_one::<PathBuf>("OUTPUT") {
    Some(p) => p.clone(),
    None => BTPClient::extract_filename_from_url(&url)
        .unwrap_or_else(|| PathBuf::from("output.ba2")),
};
```

**Sources:** [bias-vulhunt/src/btp.rs:637-641]()

---

## Error Handling and Response Types

All BTP commands use a consistent error handling pattern with structured JSON responses. This enables programmatic consumption of command results and integration with CI/CD pipelines.

### Response Serialization

Success and error responses are serialized using the `BTPResponse` type:

```rust
#[derive(Serialize)]
#[serde(tag = "status")]
pub enum BTPResponse<T> where T: Serialize {
    #[serde(rename = "ok")]
    Ok { payload: T },
    #[serde(rename = "error")]
    Error { message: String },
}
```

The `#[serde(tag = "status")]` attribute creates a discriminated union where the `status` field determines the response type.

**Sources:** [bias-vulhunt/src/btp.rs:8-35]()

### Error Response Generation

When commands fail, errors are captured and converted to structured responses:

```rust
if let Err(e) = result {
    let response = BTPResponse::error(e.to_string());
    serde_json::to_writer(std::io::stdout(), &response)?;
}
```

This ensures that all output is valid JSON, even in error cases, making the tool suitable for automation and scripting.

**Sources:** [bias-vulhunt/src/btp.rs:379-382]()

---

## Summary

The Analysis Pipeline and MCP Server provide a complete orchestration layer for vulnerability detection at scale. Key architectural elements include:

1. **Async Streaming**: `PackageItemQueue` and `PackageComponentItemQueue` enable efficient processing of large firmware packages
2. **Component Filtering**: `PipelineAnalysisGroups` reduce analysis scope through selective component processing
3. **Lua Scripting**: `mlua` integration provides flexible configuration and custom logic
4. **Visitor Pattern**: `PackageComponentVisitor` separates traversal from processing logic
5. **VulHunt Integration**: `bias-vulhunt-engine` applies rule-based detection to analysis artifacts
6. **BTP Commands**: Comprehensive CLI for product/image/scan lifecycle management

The system leverages Tokio's async runtime for concurrent processing, enabling parallel analysis of multiple components while maintaining ordered results. The BTP integration provides cloud-based result storage, reporting, and collaboration capabilities.