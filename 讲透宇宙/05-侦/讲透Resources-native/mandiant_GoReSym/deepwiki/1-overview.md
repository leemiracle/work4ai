<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/GoReSym · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.go](main.go)

</details>



## Purpose and Scope

GoReSym is a cross-platform command-line tool that extracts metadata from Go binaries, including function names, type definitions, source file paths, and runtime structures. This metadata is embedded by the Go compiler for runtime reflection and debugging but is often difficult to extract from stripped, obfuscated, or malformed binaries. GoReSym addresses these challenges by parsing internal Go runtime structures directly, enabling reverse engineering and analysis of Go programs.

This page provides a high-level overview of GoReSym's purpose, architecture, and capabilities. For installation and usage instructions, see [Getting Started](#2). For integration with reverse engineering tools, see [IDA Pro Integration](#3). For implementation details of specific subsystems, see [Architecture Overview](#4) and subsequent sections.

**Sources:** [main.go:1-464](), [README.md:1-132]()

---

## Problem Statement

Go binaries present unique challenges for reverse engineering and analysis:

| Challenge | Description | Impact |
|-----------|-------------|---------|
| **Stripped Symbols** | Go binaries are often distributed without traditional symbol tables | Function names and types are lost |
| **Non-standard Metadata** | Go uses custom runtime structures (`pclntab`, `moduledata`) instead of DWARF exclusively | Standard analysis tools cannot extract metadata |
| **Version Fragmentation** | Runtime structure layouts have changed across 20+ Go versions | Parsers must adapt to multiple formats |
| **Obfuscation** | Tools like `garble` stomp magic bytes and strip section names | Section-based discovery fails |
| **Packed Binaries** | UPX and similar packers split data across sections or mangle addresses | Direct section parsing produces invalid results |

GoReSym solves these problems by implementing multi-strategy discovery mechanisms that locate runtime structures through signature scanning, magic byte scanning, and structural validation, working even when traditional markers are removed or corrupted.

**Sources:** [README.md:6-11](), [main.go:87-313]()

---

## Key Capabilities

GoReSym extracts seven categories of metadata from Go binaries:

```mermaid
graph LR
    Binary["Go Binary Input"]
    
    Binary --> BuildInfo["Build Information<br/>Version, BuildId, OS, Arch"]
    Binary --> PclntabInfo["pclntab Metadata<br/>VA, Version, Endianness<br/>CPU Quantum, Pointer Size"]
    Binary --> ModuleDataInfo["moduledata Location<br/>VA, TextVA, Types pointers"]
    Binary --> Functions["Function Metadata<br/>Start/End VA, Package<br/>Full Name"]
    Binary --> Types["Type Definitions<br/>Structs, Interfaces<br/>Reconstructed Go/C syntax"]
    Binary --> Files["Source File Paths<br/>Embedded in pclntab"]
    Binary --> Interfaces["Interface Definitions<br/>Method signatures"]
    
    BuildInfo --> Output["JSON or Human-Readable Output"]
    PclntabInfo --> Output
    ModuleDataInfo --> Output
    Functions --> Output
    Types --> Output
    Files --> Output
    Interfaces --> Output
```

Each category can be selectively extracted using command-line flags documented in [Command-Line Interface](#2.1). The extracted metadata is serialized to JSON for programmatic consumption or formatted as human-readable text for manual analysis.

**Sources:** [main.go:54-67](), [main.go:315-403]()

---

## System Architecture

GoReSym uses a layered architecture that separates format-specific parsing from format-agnostic metadata extraction:

```mermaid
graph TB
    subgraph "CLI Layer"
        MainFunc["main()<br/>main.go:419-463"]
        MainImpl["main_impl()<br/>main.go:87-313"]
    end
    
    subgraph "Binary Format Abstraction Layer"
        ObjfileOpen["objfile.Open()<br/>objfile/objfile.go"]
        RawFileInterface["rawFile interface<br/>8 methods"]
        
        PEParser["peFile struct<br/>objfile/pe.go"]
        ELFParser["elfFile struct<br/>objfile/elf.go"]
        MachoParser["machoFile struct<br/>objfile/macho.go"]
        
        ObjfileOpen --> RawFileInterface
        RawFileInterface -.->|implements| PEParser
        RawFileInterface -.->|implements| ELFParser
        RawFileInterface -.->|implements| MachoParser
    end
    
    subgraph "Discovery and Parsing Layer"
        PCLineTableMethod["PCLineTable()<br/>Multi-strategy discovery"]
        ModuleDataTableMethod["ModuleDataTable()<br/>Signature scanning"]
        TypeParser["ParseTypeLinks()<br/>ParseITabLinks()<br/>Recursive parsing"]
        
        ScannerModule["scanner.go<br/>Architecture signatures"]
        PatternsModule["patterns.go<br/>YARA-style regex"]
        
        ScannerModule --> ModuleDataTableMethod
        PatternsModule --> ScannerModule
    end
    
    subgraph "Metadata Aggregation Layer"
        ExtractMetadataStruct["ExtractMetadata struct<br/>main.go:54-67"]
    end
    
    subgraph "Output Layer"
        DataToJson["DataToJson()<br/>main.go:405-411"]
        PrintForHuman["printForHuman()<br/>main.go:315-403"]
    end
    
    MainFunc --> MainImpl
    MainImpl --> ObjfileOpen
    
    PEParser --> PCLineTableMethod
    ELFParser --> PCLineTableMethod
    MachoParser --> PCLineTableMethod
    
    PCLineTableMethod --> ModuleDataTableMethod
    ModuleDataTableMethod --> TypeParser
    
    TypeParser --> ExtractMetadataStruct
    PCLineTableMethod --> ExtractMetadataStruct
    ModuleDataTableMethod --> ExtractMetadataStruct
    
    ExtractMetadataStruct --> DataToJson
    ExtractMetadataStruct --> PrintForHuman
```

**Architecture Layers:**

1. **CLI Layer** ([main.go:419-463]()): Parses command-line flags and orchestrates the extraction process through `main_impl()`
2. **Binary Format Abstraction** ([objfile/objfile.go]()): Provides format-agnostic interface through `rawFile`, with implementations for PE, ELF, and Mach-O
3. **Discovery and Parsing** ([objfile/scanner.go](), [objfile/patterns.go]()): Locates runtime structures using multiple strategies and parses them
4. **Metadata Aggregation** ([main.go:54-67]()): Collects all extracted data into `ExtractMetadata` struct
5. **Output** ([main.go:405-411]()): Serializes to JSON or formats as human-readable text

**Sources:** [main.go:1-464](), [objfile/objfile.go](), [objfile/pe.go](), [objfile/elf.go](), [objfile/macho.go](), [objfile/scanner.go](), [objfile/patterns.go]()

---

## Data Flow Pipeline

The extraction process follows a multi-phase pipeline with iterative refinement:

```mermaid
graph TB
    Start["Binary File Path"]
    
    Start --> Phase1["Phase 1: Binary Loading<br/>objfile.Open()"]
    Phase1 --> FormatDetect{"Format Detection"}
    
    FormatDetect -->|PE| LoadPE["Load PE sections<br/>Parse DataDirectory"]
    FormatDetect -->|ELF| LoadELF["Load ELF sections<br/>Parse program headers"]
    FormatDetect -->|Mach-O| LoadMacho["Load Mach-O segments<br/>Parse load commands"]
    
    LoadPE --> Phase2
    LoadELF --> Phase2
    LoadMacho --> Phase2
    
    Phase2["Phase 2: Version Detection<br/>buildinfo.ReadFile()<br/>Magic byte scanning"]
    
    Phase2 --> Phase3["Phase 3: pclntab Discovery<br/>PCLineTable()<br/>3 strategies"]
    
    Phase3 --> Strategy1["Strategy 1: Section lookup<br/>.gopclntab/__gopclntab"]
    Phase3 --> Strategy2["Strategy 2: Magic scan<br/>0xFFFFFFFB/FA/F0/F1"]
    Phase3 --> Strategy3["Strategy 3: moduledata→pclntab"]
    
    Strategy1 --> ValidatePcln{"Validate pclntab"}
    Strategy2 --> ValidatePcln
    Strategy3 --> ValidatePcln
    
    ValidatePcln -->|Valid| Phase4["Phase 4: moduledata Location<br/>ModuleDataTable()"]
    ValidatePcln -->|Invalid| Strategy2
    
    Phase4 --> SigScan["Signature scan<br/>Architecture-specific patterns"]
    SigScan --> ValidateMod{"Validate moduledata<br/>Version-specific checks"}
    
    ValidateMod -->|Valid| CheckBase{"knownGoTextBase == 0?"}
    ValidateMod -->|Invalid| SigScan
    
    CheckBase -->|Yes| Restart["Extract TextVA<br/>Restart at Phase 3<br/>with correct base"]
    CheckBase -->|No| Phase5["Phase 5: Type Extraction<br/>ParseTypeLinks()<br/>ParseITabLinks()"]
    
    Restart --> Phase3
    
    Phase5 --> Phase6["Phase 6: Function Enumeration<br/>Parse pclntab.Funcs"]
    
    Phase6 --> Phase7["Phase 7: Aggregation<br/>Build ExtractMetadata"]
    
    Phase7 --> Output["Output JSON or Human"]
```

**Key Pipeline Features:**

- **Format-Agnostic Processing:** Phases 2-7 work identically regardless of input format (PE/ELF/Mach-O)
- **Multi-Strategy Discovery:** Three fallback strategies ensure pclntab is found even in obfuscated binaries
- **Two-Pass Parsing:** When `knownGoTextBase` is initially zero, moduledata is located first to extract the real text base address, then pclntab parsing restarts with correct addressing (see [Two-Pass Parsing Strategy](#6.3))
- **Version-Aware Validation:** Structure layouts are validated against Go version-specific expectations

**Sources:** [main.go:87-313](), [objfile/objfile.go]()

---

## Core Components Mapping

The following table maps high-level concepts to specific code entities:

| Concept | Primary Code Entity | Location | Purpose |
|---------|---------------------|----------|---------|
| **CLI Orchestrator** | `main()` function | [main.go:419-463]() | Parse flags, invoke extraction, format output |
| **Extraction Coordinator** | `main_impl()` function | [main.go:87-313]() | Coordinate multi-phase extraction pipeline |
| **Format Abstraction** | `rawFile` interface | [objfile/objfile.go]() | Define 8 methods all formats must implement |
| **PE Parser** | `peFile` struct | [objfile/pe.go]() | Implement `rawFile` for Windows executables |
| **ELF Parser** | `elfFile` struct | [objfile/elf.go]() | Implement `rawFile` for Linux executables |
| **Mach-O Parser** | `machoFile` struct | [objfile/macho.go]() | Implement `rawFile` for macOS executables |
| **Pattern Engine** | `RegexpPatternFromYaraPattern()` | [objfile/patterns.go]() | Translate YARA patterns to binary regex |
| **Signature Matcher** | `findModuleInitPCHeader()` | [objfile/scanner.go]() | Locate moduledata via architecture signatures |
| **pclntab Parser** | `PCLineTable()` method | [objfile/objfile.go]() | Extract PC-line table with multi-strategy discovery |
| **moduledata Scanner** | `ModuleDataTable()` method | [objfile/objfile.go]() | Locate and validate moduledata structure |
| **Type System Parser** | `ParseTypeLinks()`, `ParseITabLinks()` | [objfile/objfile.go]() | Recursively parse Go type definitions |
| **Runtime Structures** | Structs in `objfile/internals.go` | [objfile/internals.go]() | Binary layout definitions for Go runtime objects |
| **Metadata Container** | `ExtractMetadata` struct | [main.go:54-67]() | Aggregate all extracted metadata for output |
| **JSON Serializer** | `DataToJson()` function | [main.go:405-411]() | Convert metadata to JSON string |
| **Human Formatter** | `printForHuman()` function | [main.go:315-403]() | Format metadata as readable text |

**Sources:** [main.go:1-464](), [objfile/objfile.go](), [objfile/pe.go](), [objfile/elf.go](), [objfile/macho.go](), [objfile/patterns.go](), [objfile/scanner.go](), [objfile/internals.go]()

---

## Supported Platforms and Versions

### Binary Formats

GoReSym supports the three major executable formats used by Go:

```mermaid
graph LR
    GoReSym["GoReSym"]
    
    GoReSym -->|"objfile/pe.go"| PE["PE Format<br/>Windows .exe/.dll"]
    GoReSym -->|"objfile/elf.go"| ELF["ELF Format<br/>Linux binaries"]
    GoReSym -->|"objfile/macho.go"| Macho["Mach-O Format<br/>macOS binaries<br/>Universal/fat binaries"]
    
    PE --> Features1["Section-based parsing<br/>DataDirectory navigation<br/>Virtual address mapping"]
    ELF --> Features2["Program header segments<br/>.gopclntab section<br/>Multi-architecture"]
    Macho --> Features3["Segment addressing<br/>__gopclntab section<br/>Load commands"]
```

Each format implementation is documented in [Binary Format Support](#5) and its subsections.

### Go Version Support

GoReSym supports Go versions **1.2 through 1.24** with the following metadata availability:

| Go Version Range | pclntab | moduledata Location | Type Parsing | Notes |
|------------------|---------|---------------------|--------------|-------|
| **< 1.2** | ❌ | ❌ | ❌ | Pre-standard pclntab format |
| **1.2 - 1.4** | ✅ | ✅ | ❌ | No moduledata type tables |
| **1.5 - 1.15** | ✅ | ✅ | ✅ | Legacy type formats |
| **1.16 - 1.17** | ✅ | ✅ | ✅ | Simplified validation |
| **1.18 - 1.19** | ✅ | ✅ | ✅ | New pclntab magic 0xFFFFFFF0 |
| **1.20 - 1.24** | ✅ | ✅ | ✅ | ABIType format, magic 0xFFFFFFF1 |

The `pclntab` format has evolved through four major revisions (1.2, 1.16, 1.18, 1.20), each requiring different parsing logic. Version detection and handling is documented in [pclntab Format Evolution](#8.2) and [Version Detection](#9.2).

### Architecture Support

Supported architectures: **x86**, **x86-64**, **ARM**, **ARM64**, **PowerPC**, **MIPS**, **RISC-V**, **s390x**, **WebAssembly**

Each architecture requires specific signature patterns for moduledata location (see [Architecture-Specific Signatures](#10.2)).

**Sources:** [README.md:84-94](), [main.go:214-229]()

---

## Output Formats

### JSON Output (Default)

The default output is a JSON document containing all extracted metadata:

```json
{
    "Version": "1.20.3",
    "BuildId": "...",
    "Arch": "amd64",
    "OS": "linux",
    "TabMeta": {
        "VA": 5174784,
        "Version": "1.20",
        "Endianess": "LittleEndian",
        "CpuQuantum": 1,
        "PointerSize": 8
    },
    "ModuleMeta": {
        "VA": 5678816,
        "Types": 4845568,
        "Typelinks": {...},
        "ITablinks": {...}
    },
    "Types": [...],
    "Interfaces": [...],
    "Files": [...],
    "UserFunctions": [...],
    "StdFunctions": [...]
}
```

The `ExtractMetadata` struct ([main.go:54-67]()) defines this schema. Serialization is performed by `DataToJson()` ([main.go:405-411]()). For field descriptions, see [Understanding the Output](#2.2).

### Human-Readable Output (`--human` flag)

The `--human` flag produces flat text output with selective fields:

```
----GoReSym----
Version:             1.20.3
Arch:                amd64
OS:                  linux

-BUILD INFO-
GoVersion            go1.20.3
Path                 example.com/module

-TYPE STRUCTURES-
VA: 0x4a1000
type ExampleStruct struct {
    Field1 string
    Field2 int
}
```

This format omits some metadata for clarity and is implemented by `printForHuman()` ([main.go:315-403]()).

**Sources:** [main.go:54-67](), [main.go:315-403](), [main.go:405-411]()

---

## Integration with Reverse Engineering Tools

### IDA Pro Integration

GoReSym includes an IDAPython script that imports extracted metadata into IDA Pro's database:

```mermaid
graph TB
    GoReSym["GoReSym JSON Output"]
    
    GoReSym --> IDAScript["goresym_rename.py<br/>IDAPython/goresym_rename.py"]
    
    IDAScript --> Phase1["Phase 1: Import Primitives<br/>string, interface{}, complex64"]
    Phase1 --> Phase2["Phase 2: Forward Declare<br/>All struct types"]
    Phase2 --> Phase3["Phase 3: Parse Types<br/>idc_parse_types()"]
    Phase3 --> Phase4["Phase 4: Apply Types<br/>apply_tinfo() at VAs"]
    Phase4 --> Phase5["Phase 5: Define Functions<br/>add_func(), set_name()"]
    
    Phase5 --> IDADatabase["IDA Pro Database<br/>Enhanced with:<br/>- Type definitions<br/>- Function names<br/>- Structure labels"]
```

The 5-phase import process transforms stripped Go binaries into fully annotated databases with type information, function names, and structure definitions. This dramatically improves decompilation quality and analysis efficiency. For usage instructions, see [IDA Pro Integration](#3).

**Sources:** [README.md:81-82](), [IDAPython/goresym_rename.py]()

---

## Next Steps

- **Getting Started:** Install GoReSym and run your first extraction - see [Getting Started](#2)
- **Command-Line Reference:** Learn all available flags and options - see [Command-Line Interface](#2.1)
- **Understanding Output:** Interpret the extracted metadata - see [Understanding the Output](#2.2)
- **IDA Pro Integration:** Import metadata into IDA Pro - see [IDA Pro Integration](#3)
- **Architecture Deep-Dive:** Understand internal implementation - see [Architecture Overview](#4)
- **Format-Specific Details:** Learn about PE/ELF/Mach-O parsing - see [Binary Format Support](#5)
- **Runtime Structures:** Reference for Go internal structures - see [Go Runtime Internals](#8)
- **Version Compatibility:** Supported Go versions and limitations - see [Version Compatibility](#9)
- **Advanced Topics:** Obfuscation handling and signature scanning - see [Advanced Topics](#10)
- **Development:** Build, test, and contribute - see [Development Guide](#11)

**Sources:** [README.md:1-132](), [main.go:1-464]()

---

