<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/GoReSym · page 4 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [README.md](README.md)
- [main.go](main.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



This page provides a high-level overview of GoReSym's architecture, explaining how major components are organized and how data flows through the system. This document focuses on the overall structure and interaction patterns between components.

For detailed information about specific subsystems, see:
- Binary format handling: [Binary Format Abstraction](#4.1)
- Extraction pipeline stages: [Metadata Extraction Pipeline](#4.2)
- Pattern matching implementation: [Pattern Matching System](#4.3)
- Runtime structure formats: [Runtime Structure Definitions](#8.1)

## System Layers

GoReSym is organized into distinct architectural layers that separate concerns and enable format-agnostic analysis of Go binaries. The system follows a pipeline architecture where binary data is progressively transformed into structured metadata.

```mermaid
graph TD
    CLI["main()<br/>main.go:419"]
    MainImpl["main_impl()<br/>main.go:87"]
    
    CLI --> MainImpl
    
    subgraph "Binary Format Layer"
        Open["objfile.Open()<br/>objfile.go:101"]
        RawFile["rawFile interface<br/>objfile.go:48-58"]
        PE["peFile<br/>pe.go"]
        ELF["elfFile<br/>elf.go"]
        Macho["machoFile<br/>macho.go"]
    end
    
    subgraph "Discovery Layer"
        PCLineTable["PCLineTable()<br/>objfile.go:213"]
        ModuleDataTable["ModuleDataTable()<br/>objfile.go:264"]
        PclnScan["pcln_scan()<br/>interface method"]
        ModuleScan["moduledata_scan()<br/>interface method"]
    end
    
    subgraph "Parsing Layer"
        ParseType["ParseType_impl()<br/>objfile.go:650"]
        ParseTypeLinks["ParseTypeLinks()<br/>objfile.go:1339"]
        ParseITabLinks["ParseITabLinks()<br/>objfile.go:1394"]
        GosymTable["gosym.NewTable()<br/>gosym/symtab.go"]
    end
    
    subgraph "Output Layer"
        ExtractMetadata["ExtractMetadata struct<br/>main.go:54"]
        DataToJson["DataToJson()<br/>main.go:405"]
        PrintForHuman["printForHuman()<br/>main.go:315"]
    end
    
    MainImpl --> Open
    Open --> RawFile
    RawFile -.->|implements| PE
    RawFile -.->|implements| ELF
    RawFile -.->|implements| Macho
    
    MainImpl --> PCLineTable
    PCLineTable --> PclnScan
    PclnScan --> GosymTable
    
    MainImpl --> ModuleDataTable
    ModuleDataTable --> ModuleScan
    
    MainImpl --> ParseTypeLinks
    MainImpl --> ParseITabLinks
    ParseTypeLinks --> ParseType
    ParseITabLinks --> ParseType
    
    ParseType --> ExtractMetadata
    GosymTable --> ExtractMetadata
    ModuleDataTable --> ExtractMetadata
    
    ExtractMetadata --> DataToJson
    ExtractMetadata --> PrintForHuman
```

**Sources:** [main.go:87-313](), [objfile/objfile.go:48-169]()

## Core Components

The following table describes the primary components and their responsibilities:

| Component | Location | Responsibility |
|-----------|----------|----------------|
| **CLI Orchestrator** | [main.go:419-463]() | Parse flags, invoke main_impl, format output |
| **File Opener** | [objfile/objfile.go:101-116]() | Detect binary format, instantiate appropriate parser |
| **rawFile Interface** | [objfile/objfile.go:48-58]() | Abstract binary format differences |
| **Format Parsers** | [objfile/pe.go](), [objfile/elf.go](), [objfile/macho.go]() | Implement format-specific reading and section access |
| **Pattern Matcher** | [objfile/patterns.go]() | YARA-style pattern compilation and binary regex |
| **Signature Scanner** | [objfile/scanner.go]() | Architecture-specific assembly signature matching |
| **pclntab Parser** | [debug/gosym/symtab.go]() | Parse Go PC-line table for function metadata |
| **Type Parser** | [objfile/objfile.go:650-1313]() | Recursive descent parser for Go type system |
| **IDA Integration** | [IDAPython/goresym_rename.py]() | Apply extracted metadata to IDA Pro database |

**Sources:** [main.go:1-464](), [objfile/objfile.go:1-1460]()

## Data Flow Architecture

The extraction process follows a multi-stage pipeline with bidirectional communication between certain stages (notably the two-pass parsing strategy).

```mermaid
graph TB
    Input["Go Binary File<br/>(PE/ELF/Mach-O)"]
    
    subgraph "Stage 1: Format Detection"
        OpenFile["objfile.Open()<br/>Try each opener"]
        DetectFormat["Format Detection<br/>PE/ELF/Mach-O"]
    end
    
    subgraph "Stage 2: Version & Metadata Discovery"
        BuildInfo["buildinfo.ReadFile()<br/>buildinfo package"]
        VersionDetect["Version Detection<br/>BuildInfo or byte scan"]
        ArchDetect["Architecture Detection<br/>file.GOARCH()"]
    end
    
    subgraph "Stage 3: pclntab Discovery (Multi-Strategy)"
        Strategy1["Section-based<br/>pcln() method"]
        Strategy2["Magic scan<br/>pcln_scan() method"]
        Strategy3["Signature scan<br/>Pattern matching"]
        ChannelPcln["PclntabCandidate<br/>channel"]
    end
    
    subgraph "Stage 4: pclntab Parsing"
        ParsePcln["gosym.NewTable()<br/>Create symbol table"]
        ValidatePcln{"Valid?"}
        ExtractFuncs["Extract Functions<br/>Funcs field"]
    end
    
    subgraph "Stage 5: moduledata Discovery"
        ModuleScan["moduledata_scan()<br/>Signature-based"]
        ValidateMod{"Valid for<br/>Go version?"}
        TwoPass{"First pass?"}
    end
    
    subgraph "Stage 6: Type Extraction"
        TypeLinks["ParseTypeLinks()<br/>Enumerate types"]
        ITabLinks["ParseITabLinks()<br/>Enumerate interfaces"]
        ParseTypes["ParseType_impl()<br/>Recursive descent"]
    end
    
    subgraph "Stage 7: Output Generation"
        Aggregate["ExtractMetadata<br/>struct aggregation"]
        JSON["JSON serialization<br/>DataToJson()"]
        Human["Human formatting<br/>printForHuman()"]
    end
    
    Input --> OpenFile
    OpenFile --> DetectFormat
    DetectFormat --> BuildInfo
    BuildInfo --> VersionDetect
    VersionDetect --> ArchDetect
    
    ArchDetect --> Strategy1
    ArchDetect --> Strategy2
    ArchDetect --> Strategy3
    
    Strategy1 --> ChannelPcln
    Strategy2 --> ChannelPcln
    Strategy3 --> ChannelPcln
    
    ChannelPcln --> ParsePcln
    ParsePcln --> ValidatePcln
    ValidatePcln -->|No| ChannelPcln
    ValidatePcln -->|Yes| ExtractFuncs
    
    ExtractFuncs --> ModuleScan
    ModuleScan --> ValidateMod
    ValidateMod -->|No| ModuleScan
    ValidateMod -->|Yes| TwoPass
    
    TwoPass -->|Yes, extract TextVA| Strategy1
    TwoPass -->|No, proceed| TypeLinks
    
    TypeLinks --> ParseTypes
    ITabLinks --> ParseTypes
    ParseTypes --> Aggregate
    ExtractFuncs --> Aggregate
    ModuleScan --> Aggregate
    
    Aggregate --> JSON
    Aggregate --> Human
```

**Sources:** [main.go:87-313](), [objfile/objfile.go:213-262](), [objfile/objfile.go:264-429]()

## Key Abstractions

### The rawFile Interface

The `rawFile` interface is the central abstraction that enables format-agnostic binary analysis. It defines 8 methods that all binary format parsers must implement:

```mermaid
graph LR
    subgraph "rawFile Interface Methods"
        Interface["rawFile<br/>objfile.go:48-58"]
        
        M1["symbols()<br/>Symbol table"]
        M2["pcln()<br/>Section-based pclntab"]
        M3["pcln_scan()<br/>Magic scan pclntab"]
        M4["moduledata_scan()<br/>Signature scan"]
        M5["read_memory()<br/>VA to data"]
        M6["text()<br/>Code section"]
        M7["goarch()<br/>Architecture string"]
        M8["dwarf()<br/>Debug info"]
        
        Interface --> M1
        Interface --> M2
        Interface --> M3
        Interface --> M4
        Interface --> M5
        Interface --> M6
        Interface --> M7
        Interface --> M8
    end
    
    subgraph "Implementations"
        PE["peFile<br/>pe.go:28"]
        ELF["elfFile<br/>elf.go:21"]
        Macho["machoFile<br/>macho.go:26"]
    end
    
    M1 -.->|implemented by| PE
    M2 -.->|implemented by| PE
    M3 -.->|implemented by| PE
    M4 -.->|implemented by| PE
    M5 -.->|implemented by| PE
    M6 -.->|implemented by| PE
    M7 -.->|implemented by| PE
    M8 -.->|implemented by| PE
    
    M1 -.->|implemented by| ELF
    M2 -.->|implemented by| ELF
    M3 -.->|implemented by| ELF
    M4 -.->|implemented by| ELF
    M5 -.->|implemented by| ELF
    M6 -.->|implemented by| ELF
    M7 -.->|implemented by| ELF
    M8 -.->|implemented by| ELF
    
    M1 -.->|implemented by| Macho
    M2 -.->|implemented by| Macho
    M3 -.->|implemented by| Macho
    M4 -.->|implemented by| Macho
    M5 -.->|implemented by| Macho
    M6 -.->|implemented by| Macho
    M7 -.->|implemented by| Macho
    M8 -.->|implemented by| Macho
```

**Sources:** [objfile/objfile.go:48-58](), [objfile/pe.go:28-35](), [objfile/elf.go:21-27](), [objfile/macho.go:26-32]()

### Container Structures

GoReSym uses a hierarchical container pattern to manage parsed binaries:

| Structure | File Location | Purpose |
|-----------|---------------|---------|
| `File` | [objfile/objfile.go:61-64]() | Top-level container, holds file handle and entries |
| `Entry` | [objfile/objfile.go:66-69]() | Wraps a `rawFile` implementation with name |
| `rawFile` (interface) | [objfile/objfile.go:48-58]() | Format-agnostic methods for binary access |
| `peFile`/`elfFile`/`machoFile` | Format-specific files | Concrete implementations wrapping stdlib parsers |

The `File` struct provides high-level convenience methods that delegate to its `Entry`, which in turn delegates to the underlying `rawFile` implementation. This indirection allows the main extraction logic in [main.go]() to remain completely agnostic to the binary format.

**Sources:** [objfile/objfile.go:61-169]()

## Candidate Channel Pattern

GoReSym uses Go channels extensively to handle multiple candidate discoveries in a streaming fashion. This pattern appears in two critical locations:

### pclntab Discovery

The `PCLineTable()` method returns a channel of `PclntabCandidate` structs:

```mermaid
graph LR
    Entry["Entry.PCLineTable()<br/>objfile.go:213"]
    
    RawPcln["raw.pcln()<br/>Section-based"]
    RawScan["raw.pcln_scan()<br/>Magic scan"]
    
    ChanIn["chan PclntabCandidate<br/>from rawFile"]
    ChanOut["chan PclntabCandidate<br/>to consumer"]
    
    Goroutine["Goroutine<br/>Parse & validate"]
    ValidCheck{"Valid<br/>pclntab?"}
    
    Consumer["main_impl()<br/>Iterate candidates"]
    
    Entry --> RawPcln
    Entry --> RawScan
    RawPcln --> ChanIn
    RawScan --> ChanIn
    
    ChanIn --> Goroutine
    Goroutine --> ValidCheck
    ValidCheck -->|No| Goroutine
    ValidCheck -->|Yes| ChanOut
    ChanOut --> Consumer
```

The `PclntabCandidate` struct contains:

```go
type PclntabCandidate struct {
    SecStart                uint64
    PclntabVA               uint64
    StompMagicCandidateMeta *StompMagicCandidate
    Pclntab                 []byte
    Symtab                  []byte
    ParsedPclntab           *gosym.Table
}
```

Each candidate is validated by attempting to parse it with `gosym.NewTable()`. Valid candidates flow through the channel to the consumer in [main.go:199-254]().

**Sources:** [objfile/objfile.go:27-46](), [objfile/objfile.go:213-262](), [main.go:192-254]()

## Module Metadata Structures

The extraction process populates several key metadata structures that are ultimately serialized to JSON:

```mermaid
graph TD
    EM["ExtractMetadata<br/>main.go:54-67"]
    
    TM["TabMeta<br/>PcLnTabMetadata"]
    MM["ModuleMeta<br/>ModuleData"]
    BI["BuildInfo<br/>debug.BuildInfo"]
    
    Types["Types []Type"]
    Interfaces["Interfaces []Type"]
    Files["Files []string"]
    UserFuncs["UserFunctions []FuncMetadata"]
    StdFuncs["StdFunctions []FuncMetadata"]
    
    EM --> TM
    EM --> MM
    EM --> BI
    EM --> Types
    EM --> Interfaces
    EM --> Files
    EM --> UserFuncs
    EM --> StdFuncs
    
    TM --> TMVA["VA: pclntab address"]
    TM --> TMVer["Version: 1.2/1.16/1.18/1.20"]
    TM --> TMEnd["Endianess: Little/Big"]
    TM --> TMPtr["PointerSize: 4/8"]
    
    MM --> MMVA["VA: moduledata address"]
    MM --> MMTypes["Types: type metadata base"]
    MM --> MMLinks["Typelinks: type offset array"]
    MM --> MMITab["ITablinks: interface array"]
    
    Types --> T1["Type struct"]
    T1 --> TStr["Str: Go name"]
    T1 --> TCStr["CStr: C-safe name"]
    T1 --> TRec["Reconstructed: Go definition"]
    T1 --> TCRec["CReconstructed: C definition"]
```

**Sources:** [main.go:38-67](), [objfile/objfile.go:27-46]()

## Error Handling Strategy

GoReSym employs a progressive fallback strategy where failures at one discovery stage trigger alternative approaches:

| Stage | Primary Method | Fallback 1 | Fallback 2 |
|-------|---------------|------------|------------|
| **pclntab Discovery** | Section lookup (`.gopclntab`) | Magic byte scan (0xFFFFFFFB/FA/F0/F1) | Signature scan via moduledata |
| **Version Detection** | BuildInfo parsing | Byte pattern search (`go1.x`) | User override flag (`-v`) |
| **moduledata Location** | Byte pattern for pclntab VA | Signature scan for init code | Retry with ignorelist |
| **Type Parsing** | Automatic (typelinks) | Manual address (`-m` flag) | Skip types entirely |

The system uses an **ignorelist** mechanism in moduledata scanning: when validation fails for a candidate at a specific VA, that address is added to an ignorelist for subsequent scan attempts. This prevents getting stuck on false positives. See [objfile/objfile.go:275-285]() for the retry loop implementation.

**Sources:** [objfile/objfile.go:264-429](), [main.go:87-313]()

## Version-Dependent Parsing

A critical aspect of GoReSym's architecture is handling the evolution of Go runtime structures across versions. The system uses version switches extensively:

```mermaid
graph TD
    Detect["Version Detection<br/>Magic bytes or BuildInfo"]
    
    Switch{"Go Version?"}
    
    Detect --> Switch
    
    Switch -->|1.5-1.6| Legacy["Legacy Structures<br/>Direct pointers<br/>LegacyTypes field"]
    Switch -->|1.7-1.15| Middle["Middle Structures<br/>nameOff/typeOff<br/>tflag introduced"]
    Switch -->|1.16-1.17| Modern["Modern Structures<br/>Simpler validation<br/>No textsectmap check"]
    Switch -->|1.18+| Latest["Latest Structures<br/>Full validation<br/>textsectmap required"]
    
    Legacy --> Parse["Version-Specific Parsing"]
    Middle --> Parse
    Modern --> Parse
    Latest --> Parse
    
    Parse --> Layout["getRtypeLayout()<br/>internals.go"]
    Parse --> ModLayout["getModuleDataLayout()<br/>internals.go"]
    
    Layout --> ParseRtype["parseRtypeGeneric()<br/>objfile.go"]
    ModLayout --> ParseMod["parseModuleDataGeneric()<br/>objfile.go"]
```

The version determines:
- Which runtime structure layout to use
- How to validate discovered structures
- How to decode type names (fixed-length vs varint)
- Which fields exist in ModuleData
- Whether pclntab uses 1-byte or 4-byte quantum

**Sources:** [objfile/objfile.go:289-424](), [objfile/internals.go]()

## Integration Points

### IDA Pro Integration

The IDA Python script implements a 5-phase import process:

```mermaid
graph TB
    JSON["GoReSym JSON Output"]
    
    Phase1["Phase 1: Import Primitives<br/>import_primitives()"]
    Phase2["Phase 2: Forward Declare<br/>forward_declare_structs()"]
    Phase3["Phase 3: Import Types<br/>idc_parse_types()"]
    Phase4["Phase 4: Define Functions<br/>add_func() + set_name()"]
    Phase5["Phase 5: Rename Runtime<br/>runtime_pclntab, runtime_firstmoduledata"]
    
    IDATypes["IDA Type Database"]
    IDAFuncs["IDA Function Database"]
    IDANames["IDA Name Database"]
    
    JSON --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Phase5
    
    Phase3 --> IDATypes
    Phase4 --> IDAFuncs
    Phase5 --> IDANames
```

The script processes types in **reverse dependency order** (line 129: `hints["Types"][::-1]`) to ensure base types are defined before types that reference them. Forward declarations prevent IDA from creating incorrect placeholder types.

**Sources:** [IDAPython/goresym_rename.py:95-168]()

## Key Design Decisions

### Why Channels for Candidates?

The use of channels for pclntab/moduledata candidates enables:
1. **Lazy evaluation**: Parsing stops as soon as a valid candidate is found
2. **Streaming processing**: Large binaries don't require buffering all candidates
3. **Concurrent discovery**: Multiple discovery strategies can run in parallel (though currently sequential)

### Why Two-Pass Parsing?

The two-pass strategy ([main.go:191-246]()) solves the chicken-and-egg problem:
- pclntab parsing needs the correct text base address
- moduledata contains the correct text base address
- Finding moduledata requires a valid pclntab

**Solution**: First pass uses section-based text address to find moduledata, extract real text base, then restart pclntab parsing with correct addressing.

### Why the rawFile Abstraction?

Rather than having format-specific code in the main extraction logic, the `rawFile` interface pushes all format differences down into the format layer. This enables:
- Single extraction pipeline in [main.go]()
- Easy addition of new formats (just implement 8 methods)
- Testability (can mock the interface)
- Separation of concerns

**Sources:** [objfile/objfile.go:48-58](), [main.go:87-313]()

---

