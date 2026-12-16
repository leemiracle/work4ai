<!-- source: DeepWiki mcp.deepwiki.com · repo vulhunt-re/vulhunt · page 2 System Architecture · fetched 2026-11-16 -->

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

